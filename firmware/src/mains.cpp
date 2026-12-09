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
  bool gone = millis() - lastEdgeMs > mains::LOSS_MS;
  if (gone && !lost) {
    digitalWrite(PIN_RELAY, LOW);  // the guard sees it on the next loop(); do not wait for it
    lossCount = lossCount + 1;
  }
  lost = gone;
}
}  // namespace

namespace mains {

void begin() {
  pinMode(PIN_MAINS, INPUT);  // R12 10 kΩ pull-up on the board (v3.2)
  attachInterrupt(digitalPinToInterrupt(PIN_MAINS), onEdge, FALLING);
  tick.attach_ms(10, check);
}

bool sensed() { return edges >= 3; }
bool present() { return !sensed() || !lost; }
uint32_t losses() { return lossCount; }

}  // namespace mains
