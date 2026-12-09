#include "mains.h"

#include <Ticker.h>

#include "board.h"

namespace {
volatile uint32_t lastEdgeMs = 0;
volatile uint16_t edges = 0;
volatile bool lost = false;
volatile uint32_t lossCount = 0;
Ticker tick;

IRAM_ATTR void onEdge() {
  lastEdgeMs = millis();
  if (edges < 1000) edges = edges + 1;
}

void check() {
  if (edges < 3) return;  // not sensed yet (or a v3.1 board)
  uint32_t last = lastEdgeMs;  // read once: the edge interrupt can update it at any time
  bool gone = (int32_t)(millis() - last) > (int32_t)mains::LOSS_MS;
  if (gone && !lost) {
    digitalWrite(PIN_RELAY, LOW);  // the guard sees it on the next loop(); do not wait for it
    lossCount = lossCount + 1;
  }
  lost = gone;
}
}  // namespace

namespace mains {

void begin() {
  pinMode(PIN_MAINS, INPUT_PULLUP);  // R12 10 kΩ on v3.2; the internal pull-up keeps GPIO14 quiet on v3.1 boards
  attachInterrupt(digitalPinToInterrupt(PIN_MAINS), onEdge, FALLING);
  tick.attach_ms(10, check);
}

bool sensed() { return edges >= 3; }
bool present() { return !sensed() || !lost; }
uint32_t losses() { return lossCount; }

}  // namespace mains
