// Compressor guard: the only path to the relay (CMP-2..9, CMP-13..15, COM-3/4). Pure C++, no Arduino:
// the caller passes now_ms (millis()) and the latest measurement, then drives the relay from relayOn().
//
// Rules (docs/v5/requirements_v5.md section 2):
//  - Opening is immediate (urgent OFF, any trip); closing is deferred, never lost: the last intent is kept and
//    the relay closes as soon as every condition holds (COM-4).
//  - Close only if: no lockout; voltage inside the window for >= 10 s; powerOnDelay elapsed since boot or the last
//    supply loss (CMP-3/14); minOff elapsed since the last opening (CMP-2); fewer than maxOpsPerHour closes in the
//    last hour (CMP-5); a valid measurement.
//  - Automatic OFF waits for minOn (CMP-4). A non-urgent OFF then waits up to softOffMaxMs for I < zeroCurrentA
//    and opens with no current (CMP-13). Urgent OFF and trips open at once.
//  - Trips: voltage window with hysteresis (CMP-7), stall > stallA for stallMs (CMP-6), overload > ocA1 for ocMs1
//    or > ocA2 for ocMs2 (CMP-8), supply loss > 100 ms (CMP-14, reported by the caller), measurement lost while on.
//    Three stall/overload trips within one hour latch the relay open until manualReset() (CMP-6).
//  - Welded contact: > weldA flowing 1 s after opening, for 2 s => latched alarm (CMP-9); it does not move the relay.
//  - Every start: peak current and I2t over the first startWindowMs are recorded (CMP-15).
#pragma once

#include <stdint.h>

namespace guard {

struct Config {
  uint32_t minOffMs = 300000;        // CMP-2
  uint32_t minOnMs = 120000;         // CMP-4
  uint32_t powerOnDelayMs = 300000;  // CMP-3, >= minOffMs (enforced)
  uint32_t vSettleMs = 10000;        // CMP-3: voltage inside the window this long before closing
  uint8_t maxOpsPerHour = 6;         // CMP-5
  uint32_t opsWarn = 5000;           // CMP-5
  float uvOpen = 90, uvClose = 95, ovOpen = 140, ovClose = 135;  // CMP-7, 120 V profile
  float stallA = 30;                 // CMP-6
  uint32_t stallMs = 500;
  uint8_t faultsToLock = 3;
  float ocA1 = 12, ocA2 = 20;        // CMP-8
  uint32_t ocMs1 = 60000, ocMs2 = 10000;
  float zeroCurrentA = 0.5;          // CMP-13
  uint32_t softOffMaxMs = 900000;
  float weldA = 1.0;                 // CMP-9 (snubber leakage <= 10 mA)
  uint32_t measTimeoutMs = 5000;     // no valid measurement for this long while on => open
  uint32_t startWindowMs = 5000;     // CMP-15
  float startWarnA2s = 520;
};

enum class Hold : uint8_t { None, Lockout, Meter, Voltage, PowerOnDelay, MinOff, OpsLimit, MinOn, SoftOff };
enum Alarm : uint16_t {
  A_UNDERVOLT = 1, A_OVERVOLT = 2, A_STALL = 4, A_OVERLOAD = 8, A_WELDED = 16, A_LOCKOUT = 32,
  A_METER = 64, A_SUPPLY_LOSS = 128, A_START_I2T = 256, A_OPS_WARN = 512
};

struct Meas {
  bool valid;
  float volts, amps;  // amps: the larger of the RMS and fast RMS readings
};

struct Start {
  float peakA, i2t;
  uint32_t durationMs;
};

class Guard {
 public:
  explicit Guard(uint32_t now, const Config& c = Config());

  // on: requested state. automatic: from a rule or the master (minOn applies). urgent: open at once.
  void command(uint32_t now, bool on, bool automatic, bool urgent);
  void update(uint32_t now, const Meas& m);
  void supplyLoss(uint32_t now);  // caller detected an outage > 100 ms
  void manualReset();              // clears the lockout and the latched alarms

  bool relayOn() const { return on_; }
  bool intent() const { return intent_; }
  Hold hold() const { return hold_; }
  uint16_t alarms() const { return alarms_; }
  uint32_t operations() const { return ops_; }
  const Start& lastStart() const { return start_; }
  void setOperations(uint32_t n) { ops_ = n; }  // restored from flash

 private:
  void open(uint32_t now);
  void close(uint32_t now);
  void fault(uint32_t now, uint16_t alarm);
  Hold closeHold(uint32_t now) const;
  int closesLastHour(uint32_t now) const;

  Config c_;
  bool on_ = false, intent_ = false, offAuto_ = false, offPending_ = false;
  uint32_t offSince_ = 0;
  // timers with "done" latches so a millis() wrap never re-arms an expired timer
  uint32_t lastOpen_ = 0, lastClose_ = 0, delayStart_ = 0, vOkSince_ = 0, lastMeas_ = 0;
  bool minOffDone_ = true, delayDone_ = false, settleDone_ = false, minOnDone_ = false;
  bool vOk_ = false, measOk_ = false, lockout_ = false;
  uint32_t stallSince_ = 0, oc1Since_ = 0, oc2Since_ = 0, weldSince_ = 0;
  bool stallRun_ = false, oc1Run_ = false, oc2Run_ = false, weldRun_ = false;
  static constexpr int MAX_RING = 16;
  uint32_t closes_[MAX_RING] = {};
  bool closeValid_[MAX_RING] = {};
  int ringPos_ = 0;
  uint32_t faults_[4] = {};
  bool faultValid_[4] = {};
  int faultPos_ = 0;
  bool capturing_ = false;
  uint32_t capLast_ = 0;
  Start start_ = {0, 0, 0}, cap_ = {0, 0, 0};
  uint16_t alarms_ = 0;
  uint32_t ops_ = 0;
  Hold hold_ = Hold::PowerOnDelay;
};

}  // namespace guard
