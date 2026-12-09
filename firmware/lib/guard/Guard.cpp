#include "Guard.h"

namespace guard {

static uint32_t since(uint32_t now, uint32_t t) { return now - t; }  // wrap-safe
static constexpr uint32_t HOUR_MS = 3600000UL;

Guard::Guard(uint32_t now, const Config& c) : c_(c) {
  if (c_.powerOnDelayMs < c_.minOffMs) c_.powerOnDelayMs = c_.minOffMs;
  if (c_.maxOpsPerHour > MAX_RING) c_.maxOpsPerHour = MAX_RING;
  if (c_.faultsToLock > 4) c_.faultsToLock = 4;
  delayStart_ = now;
  lastMeas_ = now;
}

void Guard::command(uint32_t now, bool on, bool automatic, bool urgent) {
  if (on) {
    intent_ = true;
    offPending_ = false;
    return;
  }
  intent_ = false;
  if (!on_) return;
  if (urgent) {
    open(now);
  } else if (!offPending_) {
    offPending_ = true;
    offAuto_ = automatic;
    offSince_ = now;
  }
}

void Guard::supplyLoss(uint32_t now) {
  open(now);
  alarms_ |= A_SUPPLY_LOSS;
  delayStart_ = now;
  delayDone_ = false;
  vOk_ = false;
  settleDone_ = false;
}

void Guard::manualReset() {
  lockout_ = false;
  for (bool& v : faultValid_) v = false;
  alarms_ &= ~(A_WELDED | A_LOCKOUT | A_STALL | A_OVERLOAD | A_START_I2T);
}

void Guard::open(uint32_t now) {
  if (capturing_) {
    start_ = cap_;
    capturing_ = false;
  }
  stallRun_ = oc1Run_ = oc2Run_ = false;
  offPending_ = false;
  if (!on_) return;
  on_ = false;
  lastOpen_ = now;
  minOffDone_ = false;
  weldRun_ = false;
}

void Guard::close(uint32_t now) {
  on_ = true;
  lastClose_ = now;
  minOnDone_ = false;
  closes_[ringPos_] = now;
  closeValid_[ringPos_] = true;
  ringPos_ = (ringPos_ + 1) % MAX_RING;
  if (++ops_ >= c_.opsWarn) alarms_ |= A_OPS_WARN;
  capturing_ = true;
  capLast_ = now;
  cap_ = {0, 0, 0};
}

void Guard::fault(uint32_t now, uint16_t alarm) {
  open(now);
  alarms_ |= alarm;
  faults_[faultPos_] = now;
  faultValid_[faultPos_] = true;
  faultPos_ = (faultPos_ + 1) % 4;
  int n = 0;
  for (int k = 0; k < 4; ++k) n += faultValid_[k];
  if (n >= c_.faultsToLock) {
    lockout_ = true;
    alarms_ |= A_LOCKOUT;
  }
}

int Guard::closesLastHour(uint32_t) const {
  int n = 0;
  for (int k = 0; k < MAX_RING; ++k) n += closeValid_[k];
  return n;
}

Hold Guard::closeHold(uint32_t now) const {
  if (lockout_) return Hold::Lockout;
  if (!measOk_) return Hold::Meter;
  if (!vOk_ || !settleDone_) return Hold::Voltage;
  if (!delayDone_) return Hold::PowerOnDelay;
  if (!minOffDone_) return Hold::MinOff;
  if (closesLastHour(now) >= c_.maxOpsPerHour) return Hold::OpsLimit;
  return Hold::None;
}

void Guard::update(uint32_t now, const Meas& m) {
  // measurement freshness
  if (m.valid) {
    lastMeas_ = now;
    measOk_ = true;
    alarms_ &= ~A_METER;
  } else if (since(now, lastMeas_) >= c_.measTimeoutMs) {
    measOk_ = false;
  }
  // expire timers (latched, so a millis() wrap cannot re-arm them)
  if (!minOffDone_ && since(now, lastOpen_) >= c_.minOffMs) minOffDone_ = true;
  if (!delayDone_ && since(now, delayStart_) >= c_.powerOnDelayMs) {
    delayDone_ = true;
    alarms_ &= ~A_SUPPLY_LOSS;
  }
  if (on_ && !minOnDone_ && since(now, lastClose_) >= c_.minOnMs) minOnDone_ = true;
  for (int k = 0; k < MAX_RING; ++k)
    if (closeValid_[k] && since(now, closes_[k]) >= HOUR_MS) closeValid_[k] = false;
  for (int k = 0; k < 4; ++k)
    if (faultValid_[k] && since(now, faults_[k]) >= HOUR_MS) faultValid_[k] = false;

  if (on_ && !measOk_) {
    alarms_ |= A_METER;
    open(now);
  }

  if (m.valid) {
    // voltage window with hysteresis (CMP-7)
    if (vOk_) {
      if (m.volts < c_.uvOpen || m.volts > c_.ovOpen) {
        vOk_ = false;
        settleDone_ = false;
        alarms_ |= (m.volts < c_.uvOpen) ? A_UNDERVOLT : A_OVERVOLT;
        open(now);
      }
    } else if (m.volts >= c_.uvClose && m.volts <= c_.ovClose) {
      vOk_ = true;
      vOkSince_ = now;
      alarms_ &= ~(A_UNDERVOLT | A_OVERVOLT);
    }
    if (vOk_ && !settleDone_ && since(now, vOkSince_) >= c_.vSettleMs) settleDone_ = true;

    if (on_) {
      // start capture (CMP-15): while the current stays above the overload level, capped at startWindowMs
      if (capturing_) {
        const float dt = since(now, capLast_) / 1000.0f;
        capLast_ = now;
        if (m.amps > cap_.peakA) cap_.peakA = m.amps;
        if (m.amps > c_.ocA1) {
          cap_.i2t += m.amps * m.amps * dt;
          cap_.durationMs = since(now, lastClose_);
        }
        if (m.amps <= c_.ocA1 || since(now, lastClose_) >= c_.startWindowMs) {
          start_ = cap_;
          capturing_ = false;
          if (start_.i2t > c_.startWarnA2s) alarms_ |= A_START_I2T;
        }
      }
      // stall and overload trips (CMP-6, CMP-8)
      struct Trip { float a; uint32_t ms; uint32_t& t; bool& run; uint16_t alarm; };
      Trip trips[] = {{c_.stallA, c_.stallMs, stallSince_, stallRun_, A_STALL},
                      {c_.ocA2, c_.ocMs2, oc2Since_, oc2Run_, A_OVERLOAD},
                      {c_.ocA1, c_.ocMs1, oc1Since_, oc1Run_, A_OVERLOAD}};
      for (Trip& t : trips) {
        if (!on_) break;
        if (m.amps > t.a) {
          if (!t.run) {
            t.run = true;
            t.t = now;
          } else if (since(now, t.t) >= t.ms) {
            fault(now, t.alarm);
          }
        } else {
          t.run = false;
        }
      }
      // deferred OFF: minOn for automatic commands, then wait for zero current (CMP-4, CMP-13)
      if (on_ && offPending_) {
        if (offAuto_ && !minOnDone_) {
          offSince_ = now;  // the soft-off window starts once minOn is over
        } else if (m.amps < c_.zeroCurrentA || since(now, offSince_) >= c_.softOffMaxMs) {
          open(now);
        }
      }
    } else if (since(now, lastOpen_) >= 1000 || minOffDone_) {
      // welded contact (CMP-9): current while open
      if (m.amps > c_.weldA) {
        if (!weldRun_) {
          weldRun_ = true;
          weldSince_ = now;
        } else if (since(now, weldSince_) >= 2000) {
          alarms_ |= A_WELDED;
        }
      } else {
        weldRun_ = false;
      }
    }
  }

  if (!on_ && intent_) {
    hold_ = closeHold(now);
    if (hold_ == Hold::None) close(now);
  } else if (on_ && offPending_) {
    hold_ = (offAuto_ && !minOnDone_) ? Hold::MinOn : Hold::SoftOff;
  } else {
    hold_ = Hold::None;
  }
}

}  // namespace guard
