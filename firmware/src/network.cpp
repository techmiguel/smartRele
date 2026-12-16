#include "network.h"

#include <ArduinoOTA.h>
#include <DNSServer.h>
#include <ESP8266WiFi.h>
#include <ESP8266mDNS.h>

#include "StaPolicy.h"
#include "board.h"
#include "espnow_link.h"
#include "settings.h"

extern "C" {
#include <user_interface.h>
}

namespace {
String host;
String ap;
DNSServer dns;
bool apOn = false;
bool otaStarted = false;
bool busy = false;  // ESP-NOW channel sweep in progress
uint32_t restartAt = 0;
uint32_t buttonDownAt = 0;
uint32_t apButtonUntil = 0;
uint8_t bssid[6] = {};
bool bssidKnown = false;
StaPolicy sta;
WiFiEventHandler onGotIp;

bool hasNetwork() { return settings.wifiSsid[0] != 0; }

void startAp() {
  if (apOn) return;
  uint8_t ch = wifi_get_channel();  // the current one: do not drag the radio away from the master
  if (ch < 1 || ch > 13) ch = 1;
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAPConfig(IPAddress(192, 168, 4, 1), IPAddress(192, 168, 4, 1), IPAddress(255, 255, 255, 0));
  WiFi.softAP(ap.c_str(), settings.apPass[0] ? settings.apPass : network::AP_PASSWORD, ch);
  dns.setErrorReplyCode(DNSReplyCode::NoError);
  dns.start(53, "*", WiFi.softAPIP());
  apOn = true;
  espnow::radioReset();
  Serial.printf("[wifi] AP \"%s\" up at %s, channel %u\n", ap.c_str(), WiFi.softAPIP().toString().c_str(), ch);
}

void stopAp() {
  if (!apOn) return;
  dns.stop();
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_STA);
  apOn = false;
  espnow::radioReset();
  Serial.println(F("[wifi] AP stopped"));
}

// Who needs the access point right now.
bool wantAp() {
  if (apButtonUntil && static_cast<int32_t>(millis() - apButtonUntil) < 0) return true;
  if (espnow::managed()) return false;  // the master controls it: nothing to set up
  if (!hasNetwork()) return true;       // setup
  return !WiFi.isConnected() && sta.windowed();  // rescue: network lost for over a minute
}

void startOta() {
  if (otaStarted || !settings.adminPass[0]) return;  // no ArduinoOTA without an admin password
  ArduinoOTA.setHostname(host.c_str());
  ArduinoOTA.setPassword(settings.adminPass);
  ArduinoOTA.onStart([] { Serial.println(F("[ota] start")); });
  ArduinoOTA.onEnd([] { Serial.println(F("[ota] end")); });
  ArduinoOTA.onError([](ota_error_t e) { Serial.printf("[ota] error %u\n", e); });
  ArduinoOTA.begin(false);  // mDNS is handled by this module
  otaStarted = true;
}

// Blue LED: steady = connected to the router or managed by a LoadPilot master; fast blink = access point open;
// short flash every second = looking for the network or the master; very fast blink = SW1 about to erase.
void updateLed() {
  uint32_t t = millis();
  bool on;
  if (buttonDownAt && t - buttonDownAt > 3000) on = (t / 60) & 1;
  else if (WiFi.isConnected() || espnow::managed()) on = true;
  else if (apOn) on = (t / 250) & 1;
  else on = (t % 1000) < 80;
  digitalWrite(PIN_WIFI_LED, on ? HIGH : LOW);
}

void handleButton() {
  bool pressed = digitalRead(PIN_BUTTON) == LOW;
  if (pressed && !buttonDownAt) buttonDownAt = millis() | 1;
  if (!pressed && buttonDownAt) {
    uint32_t held = millis() - buttonDownAt;
    if (held >= network::BUTTON_AP_MIN_MS && held <= network::BUTTON_AP_MAX_MS) {
      apButtonUntil = (millis() + network::AP_BUTTON_MS) | 1;
      Serial.println(F("[btn] access point open for 10 min"));
    }
    buttonDownAt = 0;
  }
  if (buttonDownAt && millis() - buttonDownAt > network::BUTTON_RESET_MS) {
    Serial.println(F("[btn] erasing Wi-Fi settings"));
    settings.wifiSsid[0] = 0;
    settings.wifiPass[0] = 0;
    settings.apSsid[0] = 0;  // back to the default AP, in case its custom password was forgotten
    settings.apPass[0] = 0;
    store::save();
    buttonDownAt = 0;
    network::requestRestart(100);
  }
}

void runStation() {
  bool connected = WiFi.isConnected();
  if (connected) {
    memcpy(bssid, WiFi.BSSID(), 6);
    bssidKnown = true;
  }
  switch (sta.tick(millis(), hasNetwork(), connected, wifi_get_channel(), busy || espnow::otaActive())) {
    case StaPolicy::Do::Disconnect:
      Serial.println(F("[wifi] network lost: spaced attempts (keeps ESP-NOW on its channel)"));
      WiFi.setAutoReconnect(false);
      WiFi.disconnect();
      break;
    case StaPolicy::Do::ProbeChannel:
      WiFi.scanDelete();
      WiFi.scanNetworks(true, false, sta.knownChannel());  // async, only the router's channel
      break;
    case StaPolicy::Do::ConnectFast:
      Serial.printf("[wifi] \"%s\" is back on channel %u\n", settings.wifiSsid, sta.knownChannel());
      WiFi.begin(settings.wifiSsid, settings.wifiPass, sta.knownChannel(), bssidKnown ? bssid : nullptr);
      break;
    case StaPolicy::Do::Connect:
      WiFi.begin(settings.wifiSsid, settings.wifiPass);
      break;
    case StaPolicy::Do::Restore:
      WiFi.setAutoReconnect(true);
      break;
    case StaPolicy::Do::Nothing:
      break;
  }
  int8_t n = WiFi.scanComplete();  // result of a ProbeChannel
  if (n >= 0) {
    bool found = false;
    for (int8_t i = 0; i < n; i++) found |= WiFi.SSID(i) == settings.wifiSsid;
    WiFi.scanDelete();
    sta.probeResult(found);
  }
}
}  // namespace

namespace network {

const String& hostname() { return host; }
const String& apSsid() { return ap; }
bool staConnected() { return WiFi.isConnected(); }
bool apActive() { return apOn; }
bool captivePortal() { return apOn && !WiFi.isConnected(); }
bool staRetrying() { return sta.windowed(); }

bool channelFixed() { return WiFi.isConnected() || sta.trying() || (apOn && WiFi.softAPgetStationNum() > 0); }

void radioBusy(bool b) {
  busy = b;
  if (b && apOn && WiFi.softAPgetStationNum() == 0) stopAp();  // reopened by loop() on the channel found
}

void requestRestart(uint32_t delayMs) { restartAt = (millis() + delayMs) | 1; }

void begin() {
  pinMode(PIN_WIFI_LED, OUTPUT);
  digitalWrite(PIN_WIFI_LED, LOW);
  pinMode(PIN_BUTTON, INPUT);  // external R3 to 3.3 V

  char buf[24];
  snprintf(buf, sizeof(buf), "smartrele-%06x", ESP.getChipId());
  host = buf;
  snprintf(buf, sizeof(buf), "SmartRele-%06X", ESP.getChipId());
  ap = settings.apSsid[0] ? settings.apSsid : buf;
  if (!settings.deviceName[0]) strlcpy(settings.deviceName, host.c_str(), sizeof(settings.deviceName));

  WiFi.persistent(false);  // credentials live in config.json, not in the SDK flash area
  WiFi.setAutoReconnect(true);
  WiFi.hostname(host);
  WiFi.setSleepMode(WIFI_NONE_SLEEP);  // low latency, and ESP-NOW does not hear anything while the modem sleeps

  onGotIp = WiFi.onStationModeGotIP([](const WiFiEventStationModeGotIP& e) {
    Serial.printf("[wifi] connected to \"%s\", IP %s, channel %u\n", settings.wifiSsid, e.ip.toString().c_str(),
                  wifi_get_channel());
  });

  WiFi.mode(WIFI_STA);
  if (hasNetwork()) {
    WiFi.begin(settings.wifiSsid, settings.wifiPass);
    Serial.printf("[wifi] connecting to \"%s\"\n", settings.wifiSsid);
  } else {
    startAp();
  }

  MDNS.begin(host.c_str());
  MDNS.addService("http", "tcp", 80);
  startOta();
}

void loop() {
  if (apOn) dns.processNextRequest();
  MDNS.update();
  ArduinoOTA.handle();
  handleButton();
  updateLed();
  runStation();

  bool want = wantAp();
  if (want && !apOn && !busy) startAp();
  // Close it when nobody needs it, unless someone is using it right now.
  if (!want && apOn && WiFi.softAPgetStationNum() == 0) stopAp();

  if (restartAt && static_cast<int32_t>(millis() - restartAt) >= 0) {
    Serial.println(F("[sys] restarting"));
    Serial.flush();
    ESP.restart();
  }
}

}  // namespace network
