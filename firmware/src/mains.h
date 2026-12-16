// Mains presence from the U3 optocoupler (v3.2 board). Its LED conducts on the positive half-cycles, so GPIO14
// falls once per mains cycle. No falling edge for LOSS_MS => mains lost: the relay pin is released at once from a
// 10 ms ticker (does not wait for loop()), and the guard applies the start-up delay when the mains returns, so the
// compressor never restarts against pressure after a short cut that did not reset the ESP8266.
//
// v3.1 boards have no optocoupler: GPIO14 never toggles, the sensor stays "absent" and the guard still applies the
// boot delay, the minimum off time and the operation limit.
#pragma once

#include <Arduino.h>

namespace mains {

constexpr uint32_t LOSS_MS = 40;  // 2.4 cycles at 60 Hz, 2 at 50 Hz: shorter cuts are ignored (CMP-14)
// No battery: the ESP8266 cannot outlive a real outage this long, so a longer silence is a failed sensor
// (U3, R10/R11 open). It then falls back to "absent" (as on v3.1) instead of holding the relay open forever.
constexpr uint32_t FAIL_MS = 2000;

void begin();
bool sensed();   // pulses have been seen since boot (v3.2 board with U3 fitted)
bool present();  // mains present (true when not sensed)
uint32_t losses();  // outages counted since boot
bool failed();      // the sensor went silent while the ESP stayed powered (latched until reboot)

}  // namespace mains
