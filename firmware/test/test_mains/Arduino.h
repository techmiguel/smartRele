// Minimal stand-in for the Arduino core: just enough to build src/mains.cpp on a PC (test_mains only).
#pragma once

#include <stdint.h>

#define IRAM_ATTR
#define LOW 0
#define HIGH 1
#define INPUT_PULLUP 2
#define FALLING 2
#define digitalPinToInterrupt(p) (p)

namespace fake {
extern uint32_t nowMs;          // what millis() returns
extern int pinWrites[64];       // last value written to each pin, -1 = never
extern void (*isr)();           // handler given to attachInterrupt()
}  // namespace fake

inline uint32_t millis() { return fake::nowMs; }
inline void pinMode(uint8_t, uint8_t) {}
inline void digitalWrite(uint8_t pin, uint8_t v) { fake::pinWrites[pin] = v; }
inline void attachInterrupt(uint8_t, void (*f)(), int) { fake::isr = f; }
