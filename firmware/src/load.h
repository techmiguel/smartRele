// Load current from the U4 ACS724 Hall sensor (v3.2 board): 100 mV/A around VCC/2, scaled by R14/R15 (47k/10k)
// into the ESP8266 ADC (0-1 V). One read every 23 ms from a timer (no bursts, the main loop never blocks); every
// 100 reads (2.3 s) the RMS of the AC part is taken: the sensor offset and its drift cancel out, no zero calibration.
//
// No voltage measurement on this board: power is the apparent power at the nominal mains voltage set in the
// settings (120 or 230 V, settings.mainsVolts), in VA. For a compressor the real power is lower by its power factor
// (about 0.7-0.9).
//
// v3.1 boards have no U4: the ADC pin then floats or reads near 0, the mean falls outside the sensor's mid-scale
// window and the sensor is reported as absent.
#pragma once

#include <Arduino.h>

namespace load {

void loop();
void restart();  // drop the window in progress (relay just opened)
bool sensed();  // U4 answers (ADC mean near VCC/2)
float amps();   // RMS current of the load, A (0 below the noise floor)
float volts();  // nominal mains voltage used for va() and wh() (settings.mainsVolts)
float va();     // apparent power at the nominal voltage, VA
float wh();     // apparent energy since boot, Wh

}  // namespace load
