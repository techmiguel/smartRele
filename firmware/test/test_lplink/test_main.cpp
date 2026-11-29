// The ESP-NOW library copied from LoadPilot (lib/lplink): it builds on a PC, answers a master, rejects forged or
// replayed packets, and is byte-for-byte the copy listed in lib/lplink/SOURCE.
#include <unity.h>

#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "RelayEndpoint.h"
#include "StaPolicy.h"

void setUp() {}
void tearDown() {}

namespace {
struct Fake : RelayEndpoint::Hooks {
  uint32_t now = 1000, rnd = 1;
  uint8_t ch = 6;
  std::vector<std::vector<uint8_t>> sent;
  rp::Mode mode = rp::Mode::Off;
  int applies = 0;
  bool send(const uint8_t*, const uint8_t* d, size_t n) override {
    sent.emplace_back(d, d + n);
    return true;
  }
  void addPeer(const uint8_t*) override {}
  uint32_t random32() override { return rnd = rnd * 1103515245u + 12345u; }
  uint32_t nowMs() override { return now; }
  void state(rp::Status& s) override {
    s.mode = mode;
    s.on = mode != rp::Mode::Off;
  }
  bool apply(rp::Mode m, uint32_t, uint32_t) override {
    mode = m;
    applies++;
    return true;
  }
  bool otaBegin(uint32_t) override { return true; }
  bool otaWrite(const uint8_t*, size_t) override { return true; }
  bool otaFinish(bool) override { return true; }
  void restart() override {}
  bool channelFixed() override { return true; }
  uint8_t channel() override { return ch; }
  void setChannel(uint8_t c) override { ch = c; }
};
const uint8_t MASTER[6] = {2, 0, 0, 0, 0, 1};

template <typename M>
std::vector<uint8_t> packet(const char* pass, const M& m) {
  rp::Key k;
  rp::deriveKey(pass, k);
  uint8_t buf[rp::MAX_PACKET];
  size_t n = rp::encode(k, m, buf);
  return std::vector<uint8_t>(buf, buf + n);
}

bool lastStatus(Fake& f, rp::Status& s) {
  rp::Key k;
  rp::deriveKey("secret123", k);
  rp::Type t;
  const auto& p = f.sent.back();
  return rp::verify(k, p.data(), p.size(), t) && rp::decode(p.data(), p.size(), s);
}
}  // namespace

void test_answers_status_and_commands_and_rejects_replays() {
  Fake f;
  RelayEndpoint ep(f);
  ep.begin("secret123", 0xABCDEF, "1.4.0", "smartrele-abcdef", "esp12f");
  rp::StatusReq q;
  q.mnonce = 77;
  auto pq = packet("secret123", q);
  ep.receive(MASTER, pq.data(), pq.size());
  rp::Status s;
  TEST_ASSERT_TRUE(lastStatus(f, s));
  TEST_ASSERT_EQUAL_UINT32(77, s.mnonce);
  TEST_ASSERT_EQUAL_STRING("1.4.0", s.fw);
  TEST_ASSERT_TRUE(ep.masterSeen(1000));

  rp::Command c;
  c.rnonce = s.rnonce;
  c.mnonce = 5;
  c.mode = rp::Mode::On;
  auto pc = packet("secret123", c);
  ep.receive(MASTER, pc.data(), pc.size());
  TEST_ASSERT_EQUAL(1, f.applies);
  TEST_ASSERT_TRUE(lastStatus(f, s));
  TEST_ASSERT_EQUAL(int(rp::Result::Ok), int(s.result));

  c.mnonce = 6;  // same (now used) rnonce, new command: a replay
  c.mode = rp::Mode::Off;
  auto pr = packet("secret123", c);
  ep.receive(MASTER, pr.data(), pr.size());
  TEST_ASSERT_EQUAL(1, f.applies);
  TEST_ASSERT_TRUE(lastStatus(f, s));
  TEST_ASSERT_EQUAL(int(rp::Result::BadNonce), int(s.result));

  size_t before = f.sent.size();
  auto forged = packet("wrong-password", q);
  ep.receive(MASTER, forged.data(), forged.size());
  TEST_ASSERT_EQUAL(before, f.sent.size());  // no answer at all
  TEST_ASSERT_EQUAL_UINT32(1, ep.invalid());
}

void test_spaced_router_retries() {
  StaPolicy p;
  p.tick(0, true, true, 6);
  p.tick(1000, true, false, 6);
  TEST_ASSERT_EQUAL(int(StaPolicy::Do::Disconnect), int(p.tick(61000, true, false, 6)));
}

// Every file of lib/lplink matches the hash LoadPilot's sync script recorded: edits belong in LoadPilot.
void test_copy_is_unmodified() {
  FILE* f = fopen("lib/lplink/SOURCE", "r");
  TEST_ASSERT_NOT_NULL_MESSAGE(f, "run from the firmware/ folder");
  char line[200];
  int checked = 0;
  while (fgets(line, sizeof line, f)) {
    char hash[65], name[64];
    if (sscanf(line, "%64[0-9a-f]  %63s", hash, name) != 2) continue;
    std::string path = std::string("lib/lplink/") + name;
    FILE* g = fopen(path.c_str(), "rb");
    TEST_ASSERT_NOT_NULL_MESSAGE(g, path.c_str());
    Sha256 s;
    uint8_t buf[512];
    size_t n;
    while ((n = fread(buf, 1, sizeof buf, g)) > 0) s.update(buf, n);
    fclose(g);
    uint8_t h[32];
    s.finish(h);
    char hex[65];
    for (int i = 0; i < 32; i++) snprintf(hex + 2 * i, 3, "%02x", h[i]);
    TEST_ASSERT_EQUAL_STRING_MESSAGE(hash, hex, path.c_str());
    checked++;
  }
  fclose(f);
  TEST_ASSERT_TRUE(checked >= 10);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_answers_status_and_commands_and_rejects_replays);
  RUN_TEST(test_spaced_router_retries);
  RUN_TEST(test_copy_is_unmodified);
  return UNITY_END();
}
