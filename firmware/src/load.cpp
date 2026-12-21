#include "load.h"

#include <Ticker.h>
#include <math.h>

#include "settings.h"

namespace {
// One ADC read every 23 ms from an SDK timer, never a burst: frequent analogRead() calls on the ESP8266 disturb
// Wi-Fi. 23 ms is not a multiple of the mains period (16.7 ms at 60 Hz, 20 ms at 50 Hz), so successive reads land
// on 50 (60 Hz) or 20 (50 Hz) evenly spaced phases of the cycle: their RMS is the RMS of the wave (equivalent-time
// sampling). Simulated with clipping, 10-bit quantisation and 1 ms timer jitter: within 3 % (sensor scale +-5 %).
constexpr uint32_t STEP_MS = 23;
constexpr int N = 100;  // 2.3 s window; restart() drops it when the relay opens, so the weld check sees off-state reads only
// ADC full scale 1.0 V / 1023 counts, divider (47k + 10k) / 10k, sensor 100 mV/A at VCC = 5 V.
// shortcut: nominal scale (ADC gain +-5 %, sensor +-2.5 %); calibrate against a clamp meter on the bench and adjust.
constexpr float A_PER_COUNT = (1.0f / 1023) * (57.0f / 10) / 0.100f;
constexpr float NOISE_A = 0.15f;  // about 3 ADC counts RMS: below this the reading is noise
// Zero current reads VCC/2 = 2.5 V -> 0.439 V -> ~449 counts; outside this window U4 is not there.
constexpr float MID_MIN = 300, MID_MAX = 600;

Ticker tick;
uint32_t accSum = 0, accSq = 0;  // timer side; 100 x 1023^2 fits in 32 bits
int accN = 0;
int skip = 0;  // reads still to drop after restart()
volatile bool ready = false;  // a full window waits in winSum/winSq for loop()
uint32_t winSum = 0, winSq = 0;

void sample() {
  uint32_t v = analogRead(A0);
  if (skip > 0) {
    --skip;
    return;
  }
  accSum += v;
  accSq += v * v;
  if (++accN < N) return;
  if (!ready) {  // loop() has taken the previous window; otherwise this one is dropped
    winSum = accSum;
    winSq = accSq;
    ready = true;
  }
  accSum = accSq = 0;
  accN = 0;
}

uint32_t last = 0;
bool started = false, present = false;
float irms = 0, energyWh = 0;
}  // namespace

namespace load {

void loop() {
  if (!started) {
    started = true;
    last = millis();
    tick.attach_ms(STEP_MS, sample);
  }
  if (!ready) return;
  float mean = float(winSum) / N, var = float(winSq) / N - mean * mean;
  ready = false;
  uint32_t now = millis();
  present = mean > MID_MIN && mean < MID_MAX;
  float a = present && var > 0 ? sqrtf(var) * A_PER_COUNT : 0;
  irms = a < NOISE_A ? 0 : a;
  energyWh += load::volts() * irms * float(now - last) / 3.6e6f;  // this window's current over its own duration
  last = now;
}

// A window that straddles an opening mixes on and off reads (> 1 A for up to 2.3 s): the guard's weld check would
// raise a false alarm. The timer runs between loop() passes (SDK task), never inside one, so no race here.
void restart() {
  accSum = accSq = 0;
  accN = 0;
  skip = 2;  // first kept read 46-69 ms after opening: the contact takes up to 20 ms to part and can arc to the next zero crossing (8.3 ms)
  ready = false;
  irms = 0;
}

bool sensed() { return present; }
float amps() { return irms; }
float volts() { return float(settings.mainsVolts); }
float va() { return volts() * irms; }
float wh() { return energyWh; }

}  // namespace load
