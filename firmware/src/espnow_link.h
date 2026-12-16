// ESP-NOW link with a LoadPilot master (protocol v1, shared with LoadPilot in lib/lplink).
//
// The master reaches the relay over ESP-NOW whether or not either of them is on a Wi-Fi network: no router or
// access point is needed between them. Messages are authenticated with the admin password (the same one the REST
// API uses). The relay looks for the master when it stops hearing it: on the router's channel if it is connected,
// otherwise by trying channels 1-13. Firmware updates sent by the master are checked (size, SHA-256, ESP8266 image
// header and the SMARTRELE-FW mark for this board) before they are installed.
#pragma once

#include <Arduino.h>

namespace espnow {

constexpr uint32_t MANAGED_MS = 5UL * 60 * 1000;  // master heard this recently: the relay is "managed"

void begin();  // after network::begin() (needs the Wi-Fi radio on)
void loop();

bool managed();         // a master was heard in the last MANAGED_MS
bool searching();       // sweeping channels right now
bool otaActive();       // receiving firmware from the master
uint32_t lastHeardS();  // seconds since the master was last heard (UINT32_MAX = never)
String masterMac();     // "" if never heard
uint32_t invalidPackets();
void setName(const char* name);  // after the device name changes
// After a Wi-Fi mode change (access point opened or closed): ESP-NOW is set up again so it keeps working whatever
// the SDK does with it on a mode change. The master's address is kept.
void radioReset();

}  // namespace espnow
