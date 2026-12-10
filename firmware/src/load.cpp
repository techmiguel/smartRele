#include "load.h"

#include <math.h>

namespace {
constexpr uint32_t PERIOD_MS = 2000;
constexpr int N = 400;               // one sample every 250 us: 100 ms
constexpr uint32_t STEP_US = 250;
// ADC full scale 1.0 V / 1023 counts, divider (47k + 10k) / 10k, sensor 100 mV/A at VCC = 5 V.
// shortcut: nominal scale (ADC gain +-5 %, sensor +-2.5 %); calibrate against a clamp meter on the bench and adjust.
constexpr float A_PER_COUNT = (1.0f / 1023) * (57.0f / 10) / 0.100f;
constexpr float NOISE_A = 0.15f;     // about 3 ADC counts RMS: below this the reading is noise
constexpr float VNOM = 120.0f;
// Zero current reads VCC/2 = 2.5 V -> 0.439 V -> ~449 counts; outside this window U4 is not there.
constexpr float MID_MIN = 300, MID_MAX = 600;

uint32_t last = 0;
bool first = true, present = false;
float irms = 0, energyWh = 0;
}  // namespace

namespace load {

void loop() {
  uint32_t now = millis();
  if (!first && now - last < PERIOD_MS) return;
  uint32_t sum = 0, sq = 0;  // 400 x 1023^2 fits in 32 bits
  uint32_t t0 = micros();
  for (int i = 0; i < N; i++) {
    uint32_t v = analogRead(A0);
    sum += v;
    sq += v * v;
    while (micros() - t0 < (uint32_t)(i + 1) * STEP_US) {
    }
  }
  float mean = float(sum) / N, var = float(sq) / N - mean * mean;
  present = mean > MID_MIN && mean < MID_MAX;
  float a = present && var > 0 ? sqrtf(var) * A_PER_COUNT : 0;
  if (!first) energyWh += VNOM * irms * float(now - last) / 3.6e6f;  // previous reading over the elapsed interval
  irms = a < NOISE_A ? 0 : a;
  last = now;
  first = false;
}

bool sensed() { return present; }
float amps() { return irms; }
float va() { return VNOM * irms; }
float wh() { return energyWh; }

}  // namespace load
