#include "load.h"

#include <Ticker.h>
#include <math.h>

namespace {
// One ADC read every 23 ms from an SDK timer, never a burst: frequent analogRead() calls on the ESP8266 disturb
// Wi-Fi. 23 ms is not a multiple of the mains period (16.7 ms at 60 Hz, 20 ms at 50 Hz), so successive reads land
// on 50 (60 Hz) or 20 (50 Hz) evenly spaced phases of the cycle: their RMS is the RMS of the wave (equivalent-time
// sampling). Simulated with clipping, 10-bit quantisation and 1 ms timer jitter: within 3 % (sensor scale +-5 %).
constexpr uint32_t STEP_MS = 23;
constexpr int N = 100;  // 2.3 s window. Kept under 3 s: the guard's weld check (1 s + 2 s) must not see a stale reading
// ADC full scale 1.0 V / 1023 counts, divider (47k + 10k) / 10k, sensor 100 mV/A at VCC = 5 V.
// shortcut: nominal scale (ADC gain +-5 %, sensor +-2.5 %); calibrate against a clamp meter on the bench and adjust.
constexpr float A_PER_COUNT = (1.0f / 1023) * (57.0f / 10) / 0.100f;
constexpr float NOISE_A = 0.15f;  // about 3 ADC counts RMS: below this the reading is noise
constexpr float VNOM = 120.0f;
// Zero current reads VCC/2 = 2.5 V -> 0.439 V -> ~449 counts; outside this window U4 is not there.
constexpr float MID_MIN = 300, MID_MAX = 600;

Ticker tick;
uint32_t accSum = 0, accSq = 0;  // timer side; 100 x 1023^2 fits in 32 bits
int accN = 0;
volatile bool ready = false;  // a full window waits in winSum/winSq for loop()
uint32_t winSum = 0, winSq = 0;

void sample() {
  uint32_t v = analogRead(A0);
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
  energyWh += VNOM * irms * float(now - last) / 3.6e6f;  // this window's current over its own duration
  last = now;
}

bool sensed() { return present; }
float amps() { return irms; }
float va() { return VNOM * irms; }
float wh() { return energyWh; }

}  // namespace load
