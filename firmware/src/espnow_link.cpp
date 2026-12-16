#include "espnow_link.h"

#include <ESP8266WiFi.h>
#include <Updater.h>
#include <espnow.h>

#include "RelayEndpoint.h"
#include "network.h"
#include "relay.h"
#include "settings.h"

extern "C" {
#include <user_interface.h>
}

#ifndef FW_VERSION
#define FW_VERSION "dev"
#endif
#ifndef FW_BOARD
#define FW_BOARD "esp12f"
#endif

namespace {

// Received packets are queued by the Wi-Fi callback and handled in loop(): flash writes and relay changes must not
// run inside the SDK callback.
struct Slot {
  uint8_t mac[6];
  uint8_t len;
  uint8_t data[rp::MAX_PACKET];
};
constexpr uint8_t QUEUE = 4;
Slot queue[QUEUE];
volatile uint8_t qHead = 0, qCount = 0;
uint32_t dropped = 0;

void onRecv(uint8_t* mac, uint8_t* data, uint8_t len) {
  if (len > rp::MAX_PACKET) return;
  if (qCount == QUEUE) {
    dropped++;
    return;
  }
  Slot& s = queue[(qHead + qCount) % QUEUE];
  memcpy(s.mac, mac, 6);
  memcpy(s.data, data, len);
  s.len = len;
  qCount++;
}

class Hooks : public RelayEndpoint::Hooks {
 public:
  bool send(const uint8_t mac[6], const uint8_t* d, size_t n) override {
    return esp_now_send(const_cast<uint8_t*>(mac), const_cast<uint8_t*>(d), n) == 0;
  }
  void addPeer(const uint8_t mac[6]) override {
    uint8_t* m = const_cast<uint8_t*>(mac);
    if (!esp_now_is_peer_exist(m)) esp_now_add_peer(m, ESP_NOW_ROLE_COMBO, 0, nullptr, 0);
  }
  uint32_t random32() override { return RANDOM_REG32; }
  uint32_t nowMs() override { return millis(); }

  void state(rp::Status& s) override {
    s.on = relay::isOn();
    if (relay::cycleActive()) {
      s.mode = rp::Mode::Cycle;
      s.onS = settings.cycle.onSec;
      s.offS = settings.cycle.offSec;
      s.leftS = relay::cyclePhaseRemaining();
    } else if (s.on && relay::timerActive() && relay::timerAction() == RelayAction::Off) {
      s.mode = rp::Mode::OnFor;  // "on for T": the time left, as the REST API reports it
      s.onS = s.leftS = relay::timerRemaining();
    } else {
      s.mode = s.on ? rp::Mode::On : rp::Mode::Off;
    }
  }

  // Same meaning as LoadPilot's HTTP driver, so the master sees the same thing over either link.
  bool apply(rp::Mode m, uint32_t onS, uint32_t offS) override {
    switch (m) {
      case rp::Mode::Off:
      case rp::Mode::On:
        relay::apply(m == rp::Mode::On ? RelayAction::On : RelayAction::Off, "loadpilot");
        relay::cancelTimer();
        return true;
      case rp::Mode::Cycle:
        return relay::startCycle(onS, offS);
      case rp::Mode::OnFor:
        if (!onS || onS > relay::TIMER_MAX_SEC) return false;
        relay::apply(RelayAction::On, "loadpilot");
        return relay::startTimer(onS, RelayAction::Off);
    }
    return false;
  }

  bool otaBegin(uint32_t size) override {
    uint32_t room = (ESP.getFreeSketchSpace() - 0x1000) & 0xFFFFF000;
    if (size > room) return false;
    Serial.printf("[espnow] firmware update: %u bytes\n", size);
    return Update.begin(size);
  }
  bool otaWrite(const uint8_t* d, size_t n) override { return Update.write(const_cast<uint8_t*>(d), n) == n; }
  bool otaFinish(bool commit) override {
    if (!commit) {
      // The Updater cannot abort: an impossible MD5 makes end() reject and discard the image.
      Update.setMD5("00000000000000000000000000000000");
      Update.end();
      Serial.println(F("[espnow] firmware update discarded"));
      return true;
    }
    bool ok = Update.end();
    Serial.printf("[espnow] firmware update %s\n", ok ? "installed, restarting" : "REJECTED");
    return ok;
  }
  void restart() override {
    Serial.flush();
    ESP.restart();
  }

  bool channelFixed() override { return network::channelFixed(); }
  uint8_t channel() override { return wifi_get_channel(); }
  void setChannel(uint8_t ch) override { wifi_set_channel(ch); }
  void searching(bool active) override { network::radioBusy(active); }
  void found(uint8_t ch) override { Serial.printf("[espnow] master %s on channel %u\n", espnow::masterMac().c_str(), ch); }
};

Hooks hooks;
RelayEndpoint endpoint(hooks);
bool started = false;

// Marks this image as SmartRele firmware for this board: LoadPilot only offers it to relays, and a relay only
// installs images that carry it (with this exact board).
const char FW_MARKER[] = "SMARTRELE-FW:" FW_BOARD ":" FW_VERSION;

bool initRadio() {
  if (esp_now_init() != 0) return false;
  esp_now_set_self_role(ESP_NOW_ROLE_COMBO);
  esp_now_register_recv_cb(onRecv);
  uint8_t bcast[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
  esp_now_add_peer(bcast, ESP_NOW_ROLE_COMBO, 0, nullptr, 0);
  return true;
}

}  // namespace

namespace espnow {

void radioReset() {
  if (!started) return;
  esp_now_deinit();
  if (!initRadio()) return void(Serial.println(F("[espnow] re-init FAILED")));
  if (endpoint.masterAgeMs() != UINT32_MAX) hooks.addPeer(endpoint.master());
}

void begin() {
  Serial.printf("[espnow] %s\n", FW_MARKER);  // also keeps the mark in the image
  if (!initRadio()) {
    Serial.println(F("[espnow] init FAILED"));
    return;
  }
  endpoint.begin(settings.adminPass, ESP.getChipId(), FW_VERSION, network::hostname().c_str(), FW_BOARD);
  endpoint.setName(settings.deviceName);
  started = true;
}

void loop() {
  if (!started) return;
  endpoint.setIp(WiFi.isConnected() ? uint32_t(WiFi.localIP()) : 0);
  for (uint8_t k = 0; k < QUEUE && qCount; k++) {
    Slot s;
    noInterrupts();
    s = queue[qHead];
    qHead = (qHead + 1) % QUEUE;
    qCount--;
    interrupts();
    endpoint.receive(s.mac, s.data, s.len);
  }
  endpoint.loop();
}

bool managed() { return started && endpoint.masterSeen(MANAGED_MS); }
bool searching() { return started && endpoint.sweeping(); }
bool otaActive() { return started && endpoint.otaActive(); }

uint32_t lastHeardS() {
  uint32_t age = started ? endpoint.masterAgeMs() : UINT32_MAX;
  return age == UINT32_MAX ? UINT32_MAX : age / 1000;
}

String masterMac() {
  if (!started || endpoint.masterAgeMs() == UINT32_MAX) return String();
  const uint8_t* m = endpoint.master();
  char buf[18];
  snprintf(buf, sizeof buf, "%02X:%02X:%02X:%02X:%02X:%02X", m[0], m[1], m[2], m[3], m[4], m[5]);
  return buf;
}

uint32_t invalidPackets() { return started ? endpoint.invalid() + dropped : 0; }
void setName(const char* name) {
  if (started) endpoint.setName(name);
}

}  // namespace espnow
