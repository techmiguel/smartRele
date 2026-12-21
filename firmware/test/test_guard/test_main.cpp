// Guard tests on a PC: pio test -e native
#include <unity.h>

#include "Guard.h"

using namespace guard;

static const Meas OK120 = {true, 120.0f, 0.0f};
static Meas amps(float a) { return {true, 120.0f, a}; }

// Steps the guard every 100 ms from t to t + ms with the same measurement; returns the new time.
static uint32_t run(Guard& g, uint32_t t, uint32_t ms, Meas m = OK120) {
  for (uint32_t e = 0; e < ms; e += 100) g.update(t += 100, m);
  return t;
}

// Boots, waits out powerOnDelay and closes the relay with an automatic ON.
static uint32_t boot_on(Guard& g, uint32_t t0 = 0) {
  g.command(t0, true, true, false);
  uint32_t t = run(g, t0, 300000);
  TEST_ASSERT_TRUE(g.relayOn());
  return t;
}

void setUp() {}
void tearDown() {}

void test_power_on_delay_and_settle() {
  Guard g(0);
  g.command(0, true, true, false);
  uint32_t t = run(g, 0, 299000);
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::PowerOnDelay), int(g.hold()));
  t = run(g, t, 1100);
  TEST_ASSERT_TRUE(g.relayOn());
}

void test_voltage_must_settle_10s() {
  Guard g(0);
  g.command(0, true, true, false);
  uint32_t t = run(g, 0, 400000, {true, 80.0f, 0.0f});  // below the window
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::Voltage), int(g.hold()));
  t = run(g, t, 9500);
  TEST_ASSERT_FALSE(g.relayOn());
  run(g, t, 700);
  TEST_ASSERT_TRUE(g.relayOn());
}

void test_min_off_defers_not_loses() {
  Guard g(0);
  uint32_t t = boot_on(g);
  g.command(t, false, false, true);  // urgent OFF: immediate
  g.update(t += 100, OK120);
  TEST_ASSERT_FALSE(g.relayOn());
  g.command(t, true, false, false);  // ON 0.1 s later: deferred
  t = run(g, t, 299000);
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::MinOff), int(g.hold()));
  run(g, t, 1200);
  TEST_ASSERT_TRUE(g.relayOn());
}

void test_min_on_and_soft_off() {
  Guard g(0);
  uint32_t t = boot_on(g);
  t = run(g, t, 10000, amps(5));
  g.command(t, false, true, false);  // automatic, non-urgent
  t = run(g, t, 100000, amps(5));    // minOn not over (110 s on)
  TEST_ASSERT_TRUE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::MinOn), int(g.hold()));
  t = run(g, t, 60000, amps(5));     // minOn over, compressor still running: wait
  TEST_ASSERT_TRUE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::SoftOff), int(g.hold()));
  run(g, t, 200, amps(0.2f));        // thermostat stopped it: open with no current
  TEST_ASSERT_FALSE(g.relayOn());
}

void test_soft_off_gives_up_after_15_min() {
  Guard g(0);
  uint32_t t = boot_on(g);
  g.command(t, false, false, false);  // manual non-urgent: no minOn
  t = run(g, t, 899000, amps(5));
  TEST_ASSERT_TRUE(g.relayOn());
  run(g, t, 1200, amps(5));
  TEST_ASSERT_FALSE(g.relayOn());
}

void test_ops_per_hour_limit() {
  Config c;
  c.minOffMs = 1000;
  c.powerOnDelayMs = 1000;
  c.vSettleMs = 0;
  Guard g(0, c);
  uint32_t t = 0;
  for (int k = 0; k < 6; ++k) {
    g.command(t, true, false, false);
    t = run(g, t, 1500);
    TEST_ASSERT_TRUE(g.relayOn());
    g.command(t, false, false, true);
    t = run(g, t, 200);
  }
  g.command(t, true, false, false);
  t = run(g, t, 60000);
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::OpsLimit), int(g.hold()));
  run(g, t, 3600000);  // the first close leaves the 1 h window
  TEST_ASSERT_TRUE(g.relayOn());
  TEST_ASSERT_EQUAL_UINT32(7, g.operations());
}

void test_undervoltage_hysteresis() {
  Guard g(0);
  uint32_t t = boot_on(g);
  t = run(g, t, 200, {true, 89.0f, 0.0f});
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_TRUE(g.alarms() & A_UNDERVOLT);
  t = run(g, t, 400000, {true, 93.0f, 0.0f});  // inside the hysteresis band: still out
  TEST_ASSERT_FALSE(g.relayOn());
  t = run(g, t, 10500, {true, 96.0f, 0.0f});  // back in the window, settled, minOff long over
  TEST_ASSERT_TRUE(g.relayOn());
  TEST_ASSERT_FALSE(g.alarms() & A_UNDERVOLT);
}

// relay.cpp feeds the guard a 120 V stand-in (GUARD_VOLTS), never the 230 V display setting: with the default
// 120 V window a 230 V reading is an overvoltage and the relay would never close.
void test_230v_reading_never_closes_with_120v_window() {
  Guard g(0);
  g.command(0, true, true, false);
  run(g, 0, 400000, {true, 230.0f, 0.0f});
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_EQUAL(int(Hold::Voltage), int(g.hold()));
}

void test_stall_trip_and_lockout() {
  Guard g(0);
  uint32_t t = boot_on(g);
  t = run(g, t, 400, amps(45));  // a normal start: < 0.5 s
  TEST_ASSERT_TRUE(g.relayOn());
  t = run(g, t, 1000, amps(5));
  for (int k = 0; k < 3; ++k) {
    t = run(g, t, 700, amps(45));
    TEST_ASSERT_FALSE(g.relayOn());
    TEST_ASSERT_TRUE(g.alarms() & A_STALL);
    t = run(g, t, 311000);  // minOff + settle
    if (k < 2) TEST_ASSERT_TRUE(g.relayOn());
  }
  TEST_ASSERT_TRUE(g.alarms() & A_LOCKOUT);
  TEST_ASSERT_EQUAL(int(Hold::Lockout), int(g.hold()));
  g.manualReset();
  run(g, t, 200);
  TEST_ASSERT_TRUE(g.relayOn());
}

void test_overload_levels() {
  Guard g(0);
  uint32_t t = boot_on(g);
  t = run(g, t, 59000, amps(13));
  TEST_ASSERT_TRUE(g.relayOn());
  t = run(g, t, 1200, amps(13));
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_TRUE(g.alarms() & A_OVERLOAD);
  t = run(g, t, 311000);
  TEST_ASSERT_TRUE(g.relayOn());
  t = run(g, t, 9800, amps(22));
  TEST_ASSERT_TRUE(g.relayOn());
  run(g, t, 400, amps(22));
  TEST_ASSERT_FALSE(g.relayOn());
}

void test_welded_contact_alarm() {
  Guard g(0);
  uint32_t t = boot_on(g);
  g.command(t, false, false, true);
  t = run(g, t, 1000, amps(0.01f));  // snubber leakage: no alarm
  TEST_ASSERT_FALSE(g.alarms() & A_WELDED);
  run(g, t, 2500, amps(6));
  TEST_ASSERT_TRUE(g.alarms() & A_WELDED);
  TEST_ASSERT_FALSE(g.relayOn());
}

void test_supply_loss_restarts_delay() {
  Guard g(0);
  uint32_t t = boot_on(g);
  g.supplyLoss(t);
  TEST_ASSERT_FALSE(g.relayOn());
  t = run(g, t, 299000);
  TEST_ASSERT_EQUAL(int(Hold::PowerOnDelay), int(g.hold()));
  run(g, t, 1200);
  TEST_ASSERT_TRUE(g.relayOn());  // last intent kept (COM-4)
}

void test_meter_loss_opens() {
  Guard g(0);
  uint32_t t = boot_on(g);
  t = run(g, t, 4800, {false, 0, 0});
  TEST_ASSERT_TRUE(g.relayOn());
  run(g, t, 400, {false, 0, 0});
  TEST_ASSERT_FALSE(g.relayOn());
  TEST_ASSERT_TRUE(g.alarms() & A_METER);
}

void test_start_capture() {
  Guard g(0);
  uint32_t t = boot_on(g);  // closes at the last step of boot_on
  t = run(g, t, 300, amps(40));
  run(g, t, 500, amps(6));
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 40.0f, g.lastStart().peakA);
  TEST_ASSERT_FLOAT_WITHIN(1.0f, 40.0f * 40.0f * 0.3f, g.lastStart().i2t);
  TEST_ASSERT_FALSE(g.alarms() & A_START_I2T);
}

void test_millis_wrap() {
  const uint32_t t0 = 0xFFFFFFFFu - 100000;  // power-on delay runs across the wrap
  Guard g(t0);
  g.command(t0, true, true, false);
  uint32_t t = run(g, t0, 299000);
  TEST_ASSERT_FALSE(g.relayOn());
  t = run(g, t, 1200);
  TEST_ASSERT_TRUE(g.relayOn());
  g.command(t, false, false, true);
  t = run(g, t, 200);
  g.command(t, true, false, false);
  t = run(g, t, 299000);
  TEST_ASSERT_FALSE(g.relayOn());
  run(g, t, 1200);
  TEST_ASSERT_TRUE(g.relayOn());
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_power_on_delay_and_settle);
  RUN_TEST(test_voltage_must_settle_10s);
  RUN_TEST(test_min_off_defers_not_loses);
  RUN_TEST(test_min_on_and_soft_off);
  RUN_TEST(test_soft_off_gives_up_after_15_min);
  RUN_TEST(test_ops_per_hour_limit);
  RUN_TEST(test_undervoltage_hysteresis);
  RUN_TEST(test_230v_reading_never_closes_with_120v_window);
  RUN_TEST(test_stall_trip_and_lockout);
  RUN_TEST(test_overload_levels);
  RUN_TEST(test_welded_contact_alarm);
  RUN_TEST(test_supply_loss_restarts_delay);
  RUN_TEST(test_meter_loss_opens);
  RUN_TEST(test_start_capture);
  RUN_TEST(test_millis_wrap);
  return UNITY_END();
}
