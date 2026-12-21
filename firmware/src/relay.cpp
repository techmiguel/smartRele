#include "relay.h"

#include "Guard.h"
#include "board.h"
#include "load.h"
#include "mains.h"

namespace {
// The board measures no voltage. The guard gets a stand-in: 120 V (inside its 90-140 V window, Guard.h CMP-7) while
// U3 sees the mains, 0 when the mains is lost. It stays 120 whatever settings.mainsVolts says: 230 would sit above
// the 140 V overvoltage level and the relay would never close. settings.mainsVolts only scales the displayed power.
constexpr float GUARD_VOLTS = 120.0f;

guard::Guard* g = nullptr;  // the only path to the pin: it may defer a close, never skip a protection
bool state = false;         // requested state (the guard decides the contact)
bool pin = false;
uint32_t seenLosses = 0;
const char* source = "boot";
uint32_t changedAt = 0;

bool timerOn = false;
uint32_t timerDeadline = 0;
RelayAction timerAct = RelayAction::Off;

bool cycleOn = false;
uint32_t cycleDeadline = 0;

// Comparison that survives the millis() rollover (every ~49.7 days).
bool reached(uint32_t deadline) { return static_cast<int32_t>(millis() - deadline) >= 0; }

uint32_t remainingSec(uint32_t deadline) {
  int32_t ms = static_cast<int32_t>(deadline - millis());
  return ms <= 0 ? 0 : (static_cast<uint32_t>(ms) + 999) / 1000;
}

// Manual commands (web) are urgent; the rest (timer, routine, schedules, LoadPilot, boot) are automatic.
bool automaticSource(const char* src) { return strcmp(src, "manual") != 0; }

void write(bool on, const char* src) {
  if (on != state) {
    state = on;
    Serial.printf("[relay] request %s (%s)\n", on ? "ON" : "OFF", src);
  }
  g->command(millis(), on, automaticSource(src), !automaticSource(src));
  source = src;
  // The state is not saved during the cyclic routine: it would switch every few seconds and
  // wear out the flash; after a power loss the routine resumes from the ON phase.
  if (settings.powerOn == PowerOnMode::Last && !cycleOn) store::saveRelayState(state);
}

void setCycleEnabled(bool en) {
  if (settings.cycle.enabled == en) return;
  settings.cycle.enabled = en;
  store::save();
}

void beginPhase(bool on) {
  write(on, "cycle");
  cycleDeadline = millis() + (on ? settings.cycle.onSec : settings.cycle.offSec) * 1000UL;
}
}  // namespace

namespace relay {

void begin() {
  digitalWrite(PIN_RELAY, LOW);
  pinMode(PIN_RELAY, OUTPUT);
  changedAt = millis();
  // U4 (ACS724, +-20 A) clips the locked-rotor current: a stalled compressor (35-55 A) reads about 15-19 A RMS.
  // The stall trip is set below that and above the 12 A overload level; the inrush lasts well under 4 s. The
  // 20 A / 10 s overload level is out of the sensor's reach; 12 A / 60 s still applies.
  guard::Config cfg;
  cfg.stallA = 14;
  cfg.stallMs = 4000;
  static guard::Guard instance(millis(), cfg);
  g = &instance;
  mains::begin();

  if (settings.cycle.enabled && settings.cycle.onSec >= CYCLE_MIN_SEC &&
      settings.cycle.offSec >= CYCLE_MIN_SEC) {
    cycleOn = true;
    beginPhase(true);
    return;
  }
  settings.cycle.enabled = false;

  bool on = false;
  switch (settings.powerOn) {
    case PowerOnMode::On: on = true; break;
    case PowerOnMode::Last: on = store::loadRelayState(); break;
    default: break;
  }
  write(on, "boot");
}

void loop() {
  const uint32_t now = millis();
  if (mains::losses() != seenLosses) {  // even if it is already back: the compressor stopped
    seenLosses = mains::losses();
    g->supplyLoss(now);
    Serial.println(F("[relay] mains lost: open, start-up delay restarted"));
  }
  // Amps from U4 (v3.2 boards; 0 on v3.1, where the stall, overload and weld checks never fire and a soft off
  // opens at once). Volts: GUARD_VOLTS while the mains is present, 0 when lost (opens and holds via the window).
  g->update(now, guard::Meas{true, mains::present() ? GUARD_VOLTS : 0.0f, load::amps()});
  if (g->relayOn() != pin) {
    pin = g->relayOn();
    digitalWrite(PIN_RELAY, pin ? HIGH : LOW);
    if (!pin) load::restart();
    changedAt = now;
    Serial.printf("[relay] contact %s\n", pin ? "CLOSED" : "OPEN");
  }
  if (timerOn && reached(timerDeadline)) {
    timerOn = false;
    bool target = timerAct == RelayAction::Toggle ? !state : timerAct == RelayAction::On;
    write(target, "timer");
  }
  // A phase counts from when the contact reaches it: an OFF may wait up to 15 min for the compressor to stop
  // (soft off), and a shorter OFF phase would end before the relay ever opened.
  if (cycleOn && pin != state)
    cycleDeadline = now + (state ? settings.cycle.onSec : settings.cycle.offSec) * 1000UL;
  if (cycleOn && reached(cycleDeadline)) beginPhase(!state);
}

bool isOn() { return pin; }
bool intent() { return state; }
const guard::Guard& guardState() { return *g; }
const char* lastSource() { return source; }
uint32_t secondsSinceChange() { return (millis() - changedAt) / 1000; }

void apply(RelayAction a, const char* src) {
  stopCycle();
  bool target = a == RelayAction::Toggle ? !state : a == RelayAction::On;
  write(target, src);
}

bool startTimer(uint32_t seconds, RelayAction a) {
  if (seconds == 0 || seconds > TIMER_MAX_SEC) return false;
  stopCycle();
  timerAct = a;
  timerDeadline = millis() + seconds * 1000UL;
  timerOn = true;
  Serial.printf("[relay] timer: %s in %lu s\n", store::actionName(a), (unsigned long)seconds);
  return true;
}

void cancelTimer() { timerOn = false; }
bool timerActive() { return timerOn; }
uint32_t timerRemaining() { return timerOn ? remainingSec(timerDeadline) : 0; }
RelayAction timerAction() { return timerAct; }

bool startCycle(uint32_t onSec, uint32_t offSec) {
  if (onSec < CYCLE_MIN_SEC || offSec < CYCLE_MIN_SEC || onSec > CYCLE_MAX_SEC ||
      offSec > CYCLE_MAX_SEC)
    return false;
  cancelTimer();
  settings.cycle.onSec = onSec;
  settings.cycle.offSec = offSec;
  settings.cycle.enabled = false;  // forces setCycleEnabled to save
  setCycleEnabled(true);
  cycleOn = true;
  beginPhase(true);
  return true;
}

void stopCycle() {
  if (!cycleOn) return;
  cycleOn = false;
  setCycleEnabled(false);
  if (settings.powerOn == PowerOnMode::Last) store::saveRelayState(state);
}

bool cycleActive() { return cycleOn; }
uint32_t cyclePhaseRemaining() { return cycleOn ? remainingSec(cycleDeadline) : 0; }

}  // namespace relay
