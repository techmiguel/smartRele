// Stand-in for the ESP8266 Ticker library (test_mains only): the test calls the callback itself.
#pragma once

#include <stdint.h>

namespace fake {
extern uint32_t tickMs;
extern void (*tickCb)();
}  // namespace fake

class Ticker {
 public:
  void attach_ms(uint32_t ms, void (*cb)()) {
    fake::tickMs = ms;
    fake::tickCb = cb;
  }
};
