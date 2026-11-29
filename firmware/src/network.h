// Wi-Fi: station, access point, mDNS, OTA, blue LED and SW1 push button.
//
// Since v1.4 the relay can be controlled by a LoadPilot master over ESP-NOW (espnow_link.h), with or without a
// router. That changes two things:
//  - Without the router for a minute, the station stops retrying in a loop (each retry hops across every channel
//    and the relay would stop hearing the master). It listens on the router's last channel once a minute and does
//    a full attempt every 10 minutes (StaPolicy, shared with LoadPilot).
//  - The access point only opens when nobody manages the relay: no network configured, or no network and no
//    master heard for 5 minutes. A short press on SW1 (1-3 s) opens it for 10 minutes. It always uses the current
//    channel, so it does not move the radio away from the master.
#pragma once

#include <Arduino.h>

namespace network {

// WPA2 password of the "SmartRele-XXXXXX" setup access point.
constexpr const char* AP_PASSWORD = "smartrele";
// SW1 press time that erases the Wi-Fi settings.
constexpr uint32_t BUTTON_RESET_MS = 8000;
// Short press (released between these times): open the access point for AP_BUTTON_MS.
constexpr uint32_t BUTTON_AP_MIN_MS = 1000, BUTTON_AP_MAX_MS = 3000, AP_BUTTON_MS = 10UL * 60 * 1000;

void begin();
void loop();

const String& hostname();   // smartrele-xxxxxx (also the mDNS name)
const String& apSsid();     // SmartRele-XXXXXX
bool staConnected();
bool apActive();
bool captivePortal();       // true when requests must be redirected to the portal
bool staRetrying();         // router lost: spaced attempts instead of a constant search

// The radio channel is set by someone else right now (router connection or attempt, a phone on our access point):
// ESP-NOW must not change it.
bool channelFixed();
// ESP-NOW is sweeping channels: the access point is suspended meanwhile (only if nobody is connected to it).
void radioBusy(bool busy);

void requestRestart(uint32_t delayMs = 800);  // deferred restart (lets the web server reply)

}  // namespace network
