// Mains-loss window on a PC: pio test -e native
//
// Builds the production src/mains.cpp unchanged against the stand-ins in this folder (Arduino.h, Ticker.h) and feeds
// it optocoupler edges at 50 and 60 Hz, one per mains cycle as on the board, with mains cuts of 30, 40 and 60 ms.
// The 10 ms ticker and the edge interrupt run on a 1 ms simulated clock; when both fall in the same millisecond the
// ticker runs first, which is the worse order for a false loss.
#include <unity.h>

#include <stdio.h>

#include "../../src/mains.cpp"

namespace fake {
uint32_t nowMs = 0;
int pinWrites[64];
void (*isr)() = nullptr;
uint32_t tickMs = 0;
void (*tickCb)() = nullptr;
}  // namespace fake

namespace {

uint32_t tickPhase = 0;   // shifts the 10 ms ticker against the mains edges
uint32_t relayLowAt = 0;  // first time the relay pin was written LOW since arm(), 0 = not yet

void advanceTo(uint32_t t) {
  while (fake::nowMs < t) {
    fake::nowMs++;
    if ((fake::nowMs + tickPhase) % fake::tickMs == 0) {
      fake::tickCb();
      if (!relayLowAt && fake::pinWrites[PIN_RELAY] == LOW) relayLowAt = fake::nowMs;
    }
  }
}

void edgeAt(uint32_t t) {
  advanceTo(t);
  fake::isr();
}

void arm() {
  fake::pinWrites[PIN_RELAY] = HIGH;
  relayLowAt = 0;
}

// Silence longer than FAIL_MS puts the sensor back to "absent", so every scenario starts from the same state.
void reset(uint32_t phase) {
  advanceTo(fake::nowMs + mains::FAIL_MS + 100);
  TEST_ASSERT_FALSE(mains::sensed());
  fake::pinWrites[PIN_RELAY] = -1;  // the silence itself dropped the pin: not part of the next scenario
  relayLowAt = 0;
  tickPhase = phase;
}

uint32_t rng = 12345;
int jitter(int maxMs) {  // deterministic, -maxMs..+maxMs
  rng = rng * 1103515245u + 12345u;
  return maxMs ? int((rng >> 16) % uint32_t(2 * maxMs + 1)) - maxMs : 0;
}

struct Outcome {
  uint32_t losses;        // outages counted during the cut
  bool falseLoss;         // an outage counted, or the relay pin written LOW, while the edges kept coming
  uint32_t gapMs;         // longest time between two edges across the cut
  int32_t detectAfterGap;   // relay pin LOW, ms after the last edge before the cut (-1 = never)
  int32_t detectAfterCut;   // same, ms after the start of the cut
};

// One edge per cycle at hz (each moved by up to +-jitterMs); 1 s of mains, then a cut that removes every edge in
// [cutAt, cutAt + cutMs), then 400 ms of mains. cutMs = 0: no cut.
Outcome scenario(double hz, uint32_t cutOffsetMs, uint32_t cutMs, uint32_t phase, int jitterMs) {
  reset(phase);
  const double period = 1000.0 / hz;
  const uint32_t base = fake::nowMs + 5;
  const uint32_t cutAt = base + 1000 + cutOffsetMs;
  const uint32_t end = cutAt + cutMs + 400;
  Outcome o = {0, false, 0, -1, -1};
  uint32_t before = mains::losses(), lastEdge = 0, lastBeforeCut = 0;
  bool armed = false;
  for (int k = 0;; k++) {
    uint32_t t = base + uint32_t(k * period) + jitterMs + jitter(jitterMs);  // +jitterMs keeps it after base
    if (t >= end) break;
    if (!armed && t >= cutAt) {
      advanceTo(cutAt - 1);
      if (mains::losses() != before || relayLowAt) o.falseLoss = true;
      before = mains::losses();
      arm();
      armed = true;
      lastBeforeCut = lastEdge;
    }
    if (cutMs && t >= cutAt && t < cutAt + cutMs) continue;  // cut: no edge
    if (lastEdge && t - lastEdge > o.gapMs) o.gapMs = t - lastEdge;
    edgeAt(t);
    lastEdge = t;
    if (!armed && mains::sensed() && !mains::present()) o.falseLoss = true;
  }
  advanceTo(end);
  o.losses = mains::losses() - before;
  if (relayLowAt) {
    o.detectAfterGap = int32_t(relayLowAt - lastBeforeCut);
    o.detectAfterCut = int32_t(relayLowAt - cutAt);
  }
  TEST_ASSERT_TRUE_MESSAGE(mains::present(), "mains back after the cut");
  return o;
}

const double FREQS[] = {50.0, 60.0};

void test_begin() {
  TEST_ASSERT_NOT_NULL(fake::isr);
  TEST_ASSERT_EQUAL_UINT32(10, fake::tickMs);  // the detection bounds below assume a 10 ms check
  TEST_ASSERT_FALSE(mains::sensed());
  TEST_ASSERT_TRUE(mains::present());
}

// No cut: never an outage, whatever the phase of the ticker and with +-2 ms on every edge.
void test_no_false_loss() {
  for (double hz : FREQS)
    for (uint32_t ph = 0; ph < 10; ph++)
      for (int j = 0; j <= 2; j++) {
        Outcome o = scenario(hz, 0, 0, ph, j);
        TEST_ASSERT_FALSE(o.falseLoss);
        TEST_ASSERT_EQUAL_UINT32(0, o.losses);
        TEST_ASSERT_EQUAL(-1, o.detectAfterGap);
      }
}

// Every cut, at every position within a cycle and every ticker phase: an outage is counted (once) exactly when no
// edge came for more than LOSS_MS, and the relay pin drops 41 to 50 ms after the last edge (LOSS_MS + one tick).
void checkCut(uint32_t cutMs, int jitterMs, int& seen, int& missed, int& worstAfterCut) {
  for (double hz : FREQS) {
    uint32_t period = uint32_t(1000.0 / hz) + 1;
    for (uint32_t off = 0; off < period; off++)
      for (uint32_t ph = 0; ph < 10; ph++) {
        Outcome o = scenario(hz, off, cutMs, ph, jitterMs);
        char msg[96];
        snprintf(msg, sizeof msg, "%.0f Hz, cut %u ms at +%u, tick phase %u, gap %u ms", hz, (unsigned)cutMs,
                 (unsigned)off, (unsigned)ph, (unsigned)o.gapMs);
        TEST_ASSERT_FALSE_MESSAGE(o.falseLoss, msg);
        TEST_ASSERT_TRUE_MESSAGE(o.losses <= 1, msg);
        if (o.gapMs <= mains::LOSS_MS) TEST_ASSERT_EQUAL_UINT32_MESSAGE(0, o.losses, msg);
        if (o.gapMs >= mains::LOSS_MS + fake::tickMs) TEST_ASSERT_EQUAL_UINT32_MESSAGE(1, o.losses, msg);
        if (o.losses) {
          TEST_ASSERT_TRUE_MESSAGE(o.detectAfterGap > int32_t(mains::LOSS_MS), msg);
          TEST_ASSERT_TRUE_MESSAGE(o.detectAfterGap <= int32_t(mains::LOSS_MS + fake::tickMs), msg);
          if (o.detectAfterCut > worstAfterCut) worstAfterCut = o.detectAfterCut;
          seen++;
        } else {
          missed++;
        }
      }
  }
}

void report(const char* what, int seen, int missed, int worst) {
  char msg[128];
  snprintf(msg, sizeof msg, "%s: detected %d of %d, relay pin low at most %d ms after the cut started", what, seen,
           seen + missed, worst);
  TEST_MESSAGE(msg);
}

// 60 ms: two or more cycles at either frequency, always caught.
void test_cut_60ms_always_detected() {
  for (int j = 0; j <= 1; j++) {
    int seen = 0, missed = 0, worst = 0;
    checkCut(60, j, seen, missed, worst);
    TEST_ASSERT_EQUAL(0, missed);
    if (!j) report("60 ms cut", seen, missed, worst);
  }
}

// 40 ms: removes two edges at 50 Hz (60 ms gap) and two or three at 60 Hz (50-67 ms gap), always caught. With edge
// jitter a cut can remove only one edge; the gap rule in checkCut() still holds.
void test_cut_40ms_detected() {
  int seen = 0, missed = 0, worst = 0;
  checkCut(40, 0, seen, missed, worst);
  TEST_ASSERT_EQUAL(0, missed);
  report("40 ms cut", seen, missed, worst);
  seen = missed = worst = 0;
  checkCut(40, 1, seen, missed, worst);
}

// 30 ms: caught only when it removes two edges (gap 60 ms at 50 Hz, 50 ms at 60 Hz); a cut that removes one edge
// leaves a 40 or 33 ms gap and is ignored by design (LOSS_MS). Both cases must occur at both frequencies.
void test_cut_30ms_depends_on_phase() {
  for (int j = 0; j <= 1; j++) {
    int seen = 0, missed = 0, worst = 0;
    checkCut(30, j, seen, missed, worst);
    TEST_ASSERT_TRUE(seen > 0);
    TEST_ASSERT_TRUE(missed > 0);
    if (!j) report("30 ms cut", seen, missed, worst);
  }
}

}  // namespace

void setUp() {}
void tearDown() {}

int main() {
  for (int& p : fake::pinWrites) p = -1;
  mains::begin();
  UNITY_BEGIN();
  RUN_TEST(test_begin);
  RUN_TEST(test_no_false_loss);
  RUN_TEST(test_cut_60ms_always_detected);
  RUN_TEST(test_cut_40ms_detected);
  RUN_TEST(test_cut_30ms_depends_on_phase);
  return UNITY_END();
}
