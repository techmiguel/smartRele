# SmartRele firmware · rele-esp12f

Firmware v1.6.3 for the rele-esp12f board (ESP-12F / ESP8266). The relay is **controlled over Wi-Fi only**, from a built-in web interface (in Spanish) or through a JSON REST API:

- **Manual on / off**, with the time the output has been on in the current ON period.
- **State-change timer**: after a delay (1 s to 7 days) it turns the relay on, off or toggles it.
- **Cyclic ON/OFF routine**: on for one period and off for another, repeated indefinitely.
- **Weekly schedules**: up to 16 rules of the form "at HH:MM, on these days, turn on/off/toggle".

Push button SW1 does not control the relay in this version: it only erases the Wi-Fi settings.

## Hardware used

| GPIO | Function | Active level |
|---|---|---|
| GPIO5 | Relay K1 (through Q1) and red LED D2 | High |
| GPIO4 | Blue LED D3 (Wi-Fi status) | High |
| GPIO0 | Push button SW1 (R3 to 3.3 V) | Low |
| GPIO14 | Mains sensor U3 (EL817, R12 to 3.3 V), v3.2 boards only | Low on each positive half-cycle |

Pins checked against the schematic netlist. R7 (10 kΩ to GND) keeps the relay open while GPIO5 is high-impedance (reset, boot and flashing); the firmware also drives the pin low as its very first instruction.

## Build and flash

Requires [PlatformIO](https://platformio.org/) (CLI or the VS Code extension). From this folder:

```bash
pio run -e esp12f
```

First flashing through header J3 (see the [main README](../README.md#first-firmware-flashing): board **disconnected from the mains**, 3.3 V USB-serial adapter, J3 powered at 5 V, hold SW1 while releasing SW2):

```bash
pio run -e esp12f -t upload
```

### Flashing with an ESP32-S3 DevKitC-1 as USB-serial bridge

Any ESP32-S3 DevKitC-1 (or clone) with two USB ports, "USB" and "UART", can replace the USB-serial adapter. The S3 is held **in reset** (EN tied to GND), which leaves its GPIO43/44 in high impedance so that its on-board USB-UART chip (CP2102N or CH343) talks directly to the ESP-12F. Nothing is flashed on the S3.

| ESP32-S3 DevKitC-1 | J3 (relay board) | Net | ESP-12F pad |
|---|---|---|---|
| EN → GND of the S3 itself | — | — | — |
| GND | J3-1 (square pad) | GND | 15 |
| 5V | J3-2 | +5V | — (through U1) |
| TX (GPIO43) | J3-3 | TXD | 22 (TXD0) |
| RX (GPIO44) | J3-4 | RXD | 21 (RXD0) |
| — | J3-5, J3-6 (GPIO0, RST) | — | use SW1 / SW2 |

- **TX goes to TX and RX to RX.** The DevKit labels name the S3 pins, not the bridge chip pins. The bridge transmits into the S3 RX (GPIO44) and receives from the S3 TX (GPIO43), so the crossover is already done on the DevKit.
- Plug the cable into the **"UART"** port. The DevKit 5V pin (USB VBUS) powers the board; do not use its 3V3 pin.
- Check the bridge first: with EN tied to GND, short TX to RX on the S3, open `pio device monitor -p COMx` and confirm that typed characters echo back.
- DTR/RTS are not wired to J3, so enter flashing mode by hand: hold SW1, press and release SW2, release SW1. Do this before each command:

```bash
pio run -e esp12f -t erase --upload-port COMx
```

```bash
pio run -e esp12f -t upload --upload-port COMx
```

- Then press SW2 to start the firmware. If the upload fails at 460800 baud, set `upload_speed = 115200` temporarily.
- The web interface is embedded in the firmware, so `uploadfs` is not needed.

Serial monitor (115200 baud), useful to see the IP address and relay events:

```bash
pio device monitor
```

### Over-the-air updates (OTA)

Once the device is on the network there are two options, both protected by the admin password:

- **Browser**: *Ajustes → Actualizar firmware* (`http://<device>/update`) and upload `.pio/build/esp12f/firmware.bin`.
- **PlatformIO** (ArduinoOTA): set the environment variable `SMARTRELE_PASS` to the admin password and run:

```bash
pio run -e esp12f_ota -t upload --upload-port smartrele-xxxxxx.local
```

- **LoadPilot** (v1.4 or later already installed): send the `.bin` to the LoadPilot Telegram bot and pick the relay. It travels over ESP-NOW and is checked by the relay before it is installed (see [LoadPilot master over ESP-NOW](#loadpilot-master-over-esp-now-v14)).

### Prebuilt binaries

Each firmware release on GitHub (*SmartRele firmware X.Y.Z*, tag `fw-vX.Y.Z`) carries `smartrele-X.Y.Z-esp12f.bin` and its SHA-256, built by CI from that tag. Any of the three options above takes this file in place of `.pio/build/esp12f/firmware.bin`. To publish one, set `FW_VERSION` in `platformio.ini`, add a `## [firmware X.Y.Z]` section to `CHANGELOG.md`, then tag the commit and push the tag (`git tag fw-vX.Y.Z && git push origin fw-vX.Y.Z`): the workflow stops without publishing if the tag, `FW_VERSION` and the changelog disagree, or if a test or the build fails. Hardware releases keep their `vX` tags.

The relay keeps its state while the update is written. The restart that follows briefly releases it, and then the *state at power-up* setting (or the cyclic routine, if it was active) is applied.

## Getting started

1. With no network configured, the device creates the access point **`SmartRele-XXXXXX`** (password `smartrele`). The blue LED blinks fast.
2. Join it from a phone. The setup page opens by itself; if it does not, browse to `http://192.168.4.1`.
3. The main page shows the device name, a large remote-control style button and the time spent in the current state.
   - The button shows the action it will perform: **ON** with a green ring while the output is off, **OFF** with a red ring while it is on.
   - Three buttons at the bottom open simple panels:
     - **Temporizador**: hour/minute/second wheels and an ENCENDER/APAGAR toggle.
     - **Rutina**: ON and OFF times of the cyclic routine.
     - **Ajustes**: name, state at power-up, admin password, name and password of the device's own access point, Wi-Fi, firmware update and restart.
   - The first time, the page opens on *Ajustes* and asks for an **admin password** (user `admin`, 8–32 characters). Until it is set, the relay, Wi-Fi and updates do not respond; saving it restarts the device, and from then on the browser asks for it.
4. Under *Ajustes → Red Wi-Fi*, pick the network, enter its password and press *Conectar*.
5. The device joins the network (blue LED steady) and is reachable at `http://smartrele-xxxxxx.local/` (mDNS) or at the IP address the router assigns (shown on the serial monitor and in the router).

`XXXXXX` is the chip ID in hexadecimal, different on every board. The access point name (1–32 characters) and password (8–63 characters) can be changed under *Ajustes → Wi-Fi propia del relé*; the device restarts to apply them.

If the network is unavailable for a minute and no LoadPilot master is managing the relay, the access point opens again so the settings can be changed. It closes as soon as the network (or a master) is back and nobody is connected to it. A **short press on SW1 (1–3 s)** opens it for 10 minutes at any time.

Without the network for a minute, the device stops searching for it in a loop (each search hops across every channel and would deafen ESP-NOW): it listens on the router's last channel once a minute and reconnects as soon as it is back, with a full attempt every 10 minutes in case the router changed channel.

**Erasing the Wi-Fi network**: hold SW1 for **8 s** (from 3 s on, the blue LED blinks very fast). The device restarts in access point mode, with the default name and password `smartrele`. Schedules and the admin password are kept; to erase everything use `POST /api/factory-reset`.

### Blue LED (D3)

| Pattern | Meaning |
|---|---|
| Steady | Connected to the Wi-Fi network, or managed by a LoadPilot master over ESP-NOW |
| Short flash every second | Looking for the network or the master |
| Fast blink (2 Hz) | Setup access point active |
| Very fast blink | SW1 held: at 8 s the network is erased |

The red LED (D2) is wired in parallel with the relay driver: lit = relay closed.

## Behaviour

### Compressor protection (v1.5)

Every command goes through a compressor guard (`lib/guard`, tested with `pio test -e native`). It can delay a start, never skip a protection, and it keeps the last request: the relay closes as soon as every condition holds.

| Rule | Value |
|---|---|
| Minimum off time after any stop | 5 min |
| Delay after boot or after a mains cut | 5 min |
| Minimum on time (automatic commands: timer, routine, schedules, LoadPilot) | 2 min |
| Starts per hour | 6 at most |
| Mains cut (v3.2 board) | relay released within 50 ms (40 ms without a pulse, checked every 10 ms), then the 5 min delay restarts |
| Locked rotor (v3.2, U4) | > 14 A for 4 s: open |
| Repeated trips (v3.2, U4) | 3 locked-rotor or overload trips in 1 h lock the relay open until the board restarts (*Ajustes* → restart, `POST /api/reboot` or a power cycle) |
| Overload (v3.2, U4) | > 12 A for 60 s: open |
| Welded contact (v3.2, U4) | > 1 A flowing from 1 s after opening, for 2 s: alarm, kept until the board restarts |
| Automatic OFF (v3.2, U4) | waits up to 15 min for the current to drop below 0.5 A (the thermostat stopped the compressor), so the contact opens with no arc |

Manual commands from the web page or the API open the relay at once; switching on still waits for the rules above. The web page shows "Esperando · …" with the reason while a start is pending, and `GET /api/status` reports it in `relay.intent` (requested state), `relay.on` (contact), `relay.hold`, `relay.alarms` and `relay.operations`, plus `mains.sensed`, `mains.present` and `mains.losses`, and `load.sensed`, `load.amps`, `load.volts` (nominal voltage from the settings, not measured), `load.va` (apparent power at that voltage) and `load.wh` (since boot).

The current comes from U4 (ACS724, ±20 A): the ADC is read once every 23 ms from an SDK timer (never in bursts: frequent `analogRead()` calls disturb the ESP8266 Wi-Fi) and every 100 reads (2.3 s) the RMS of the AC part is taken, so the sensor offset cancels. 23 ms is not a multiple of the mains period, so the reads sweep the whole cycle (equivalent-time sampling); simulated error within 3 % with 1 ms timer jitter. The scale is nominal (±5 %): check it against a clamp meter. The sensor clips at 20 A, so a locked rotor reads about 15-19 A and the stall level is 14 A. No voltage is measured: power is apparent, at the nominal voltage chosen in *Ajustes* (*Tensión de la red*, `mainsV` in the API): 120 V by default, or 230 V. That setting only scales the displayed power and energy; no protection reads it. It does **not** make a v3.1 or v3.2 board fit for 230 VAC: those boards are for 110–120 VAC only (RV1 and R10/R11 are sized for it).

The mains sensor exists only on v3.2 boards. On a v3.1 board GPIO14 never toggles, `mains.sensed` stays `false` and the cut detection is off: a cut that resets the ESP still gets the 5 min boot delay, but a short cut that the HLK-PM01 rides through restarts the compressor at once. A v3.1 board has no current sensor (`load.sensed` is `false`, 0 A), so stall, overload and welded-contact protection are not available there.


### Priorities between automations

| Command | Cyclic routine | Timer |
|---|---|---|
| Manual (web/API) | Stops it | Keeps running |
| Weekly schedule | Stops it | Keeps running |
| Start timer | Stops it | — |
| Start cyclic routine | — | Cancels it |

The timer and the cyclic routine cannot be active at the same time. When the timer expires it runs its action once.

### Time and schedules

- The time comes from **NTP** (`pool.ntp.org` by default) and is converted to local time with the configured **POSIX time zone** (`tz` field of `POST /api/config`). The default is UTC. Since v1.2.0 the web interface does not show the weekly schedules or the time zone: they are managed through the REST API.
- Without Internet access (for example, using only the access point) the web page sends the browser time when it opens. NTP time always takes precedence.
- Schedules do not run until the time is valid; the timer and the cyclic routine do, because they only use the internal clock.
- Each schedule runs once in its minute. After a restart it only runs if the device boots within the first 10 s of that minute. Schedules missed during a power cut are not caught up.
- When daylight saving time ends, a schedule inside the repeated hour may run twice.

### After a power cut

| Situation when power returns | Behaviour |
|---|---|
| Cyclic routine active | Resumes, starting with the ON phase |
| *State at power-up* = Off (default) | Relay open |
| = On | Relay closed |
| = Last state | State before the power cut |

The timer does **not** survive a restart. Schedules, the cyclic routine and the settings are stored in flash (LittleFS). The last relay state is only written when it changes, and never during the cyclic routine, to avoid wearing out the flash.

### Limits

| Parameter | Range |
|---|---|
| Timer | 1 s – 7 days |
| Cyclic routine phase | 5 min – 24 h (compressor minimum off time) |
| Schedules | 16 |

The 5 min minimum per phase protects the compressor (before v1.5 it was 5 s). The relay also wears: the Omron datasheet guarantees **50,000–100,000 electrical operations** at rated load (depending on the model). A 5 min ON / 5 min OFF routine makes 6 operations per hour and would use up 50,000 in about a year; a 10 min ON / 50 min OFF routine would take more than five years. Choose phases as long as the application allows.

## LoadPilot master over ESP-NOW (v1.4)

A [LoadPilot](https://github.com/techmiguel/loadpilot) master can control the relay over **ESP-NOW**, with or without a router: no access point is needed between them.

- **Pairing**: nothing to configure. The relay announces itself with its host name (`smartrele-xxxxxx`), its name and its IP, and the master matches it with its own configuration. The **admin password** of the relay must be the "relay password" set in LoadPilot: every packet is authenticated with it (HMAC-SHA256, one-time nonces, so recorded packets cannot be replayed). A relay without a password accepts any master, as the REST API does.
- **Channel**: the master's (that is, the router's when it is connected). When the relay stops hearing the master for 75 s it looks for it: on its own channel if it is connected to a router, otherwise by trying channels 1–13 (about 2 s).
- **Commands**: the same ones LoadPilot sends over HTTP (off, on, cyclic routine, on for a time), with the same meaning. A command repeated because its reply was lost is not run twice. Changes made from the web interface still work; LoadPilot sees them as manual changes.
- **Firmware updates from the master**: LoadPilot sends the image in 200-byte pieces. The relay installs it only if the size and SHA-256 match, it is an ESP8266 image and it carries the `SMARTRELE-FW:esp12f:<version>` mark; otherwise it is discarded, and so it is if the master stops sending for 20 s. Then the relay restarts and announces the new version.
- `GET /api/status` has an `espnow` section: `managed` (a master was heard in the last 5 minutes), `master` (its address), `ago` (seconds since), `searching`, `ota` and `invalid` (packets rejected, for example signed with another password).

The protocol code is shared with LoadPilot and lives in `lib/lplink/`: it is edited only in LoadPilot and copied here with its `scripts/sync_lplink.py`. `pio test -e native` checks that the copy matches `lib/lplink/SOURCE`.

## REST API

All routes take and return JSON. When an admin password is set, **HTTP Digest** authentication is used with user `admin`. Examples with `curl`:

```bash
curl --digest -u admin:PASSWORD http://smartrele-xxxxxx.local/api/status
```

```bash
curl --digest -u admin:PASSWORD -X POST -H "Content-Type: application/json" -d '{"action":"on"}' http://smartrele-xxxxxx.local/api/relay
```

| Method and route | Body | Function |
|---|---|---|
| `GET /api/status` | — | Full status: relay, timer, routine, schedules, next event, time, Wi-Fi and system |
| `POST /api/relay` | `{"action":"on"\|"off"\|"toggle"}` | Direct command |
| `POST /api/timer` | `{"seconds":1800,"action":"off"}` | Starts the timer (`action` defaults to `off`) |
| `DELETE /api/timer` | — | Cancels the timer |
| `POST /api/cycle` | `{"on":600,"off":3000}` | Starts the cyclic routine (seconds) |
| `DELETE /api/cycle` | — | Stops the cyclic routine |
| `GET /api/schedules` | — | List of schedules |
| `POST /api/schedules` | `{"time":"07:30","days":62,"action":"on","enabled":true}` | Adds a schedule |
| `PUT /api/schedules?id=N` | Any field of the above | Modifies schedule N (0-based index) |
| `DELETE /api/schedules?id=N` | — | Deletes schedule N |
| `GET /api/config` | — | Settings (without passwords) |
| `POST /api/config` | `{"name","tz","ntp","powerOn":0\|1\|2,"mainsV":120\|230,"adminPass","apSsid","apPass"}` | Changes settings; every field is optional |
| `POST /api/time` | `{"epoch":1767225600}` | Sets the clock when there is no NTP |
| `GET /api/wifi/scan` | — | Scans for networks (replies 202 while scanning) |
| `POST /api/wifi` | `{"ssid":"...","pass":"..."}` | Stores the network and restarts |
| `POST /api/reboot` | — | Restarts |
| `POST /api/factory-reset` | — | Erases all settings and restarts |

`days` is a bit mask with Sunday in bit 0: Monday to Friday = 62, weekends = 65, every day = 127.

Changing the admin password or the access point name or password restarts the device, because ArduinoOTA, `/update` and the access point read them at boot.

## Security

- **The admin password is required.** Without one the device stays in setup mode: only the status and the page to set the password answer, and ArduinoOTA and `/update` are off. The setup access point password (`smartrele`) is public, so set the admin password as soon as you join it.
- The web interface uses plain HTTP. Digest authentication does not send the password in clear text, but the rest of the traffic is unencrypted: use it only on your local network and do not expose it to the Internet by forwarding ports on the router.
- Passwords are stored unencrypted in the module flash. Anyone with physical access to the board can read them.
- ESP-NOW packets are authenticated with the admin password but not encrypted: someone nearby can see the relay state, not change it. Without an admin password, any LoadPilot master in range can control the relay.
- **Never connect the serial adapter to J3 while the board is connected to the mains.**

## Layout

```
firmware/
├── platformio.ini     esp12f (serial), esp12f_ota (network) and native (tests) environments
├── lib/lplink/        ESP-NOW protocol shared with LoadPilot (copy, do not edit here)
├── test/              tests of that copy on a PC
└── src/
    ├── main.cpp       Start-up and main loop
    ├── board.h        Pin assignment
    ├── settings.*     Persistent settings (LittleFS, JSON)
    ├── relay.*        Relay, timer and cyclic routine
    ├── scheduler.*    Time (NTP / time zone) and weekly schedules
    ├── network.*      Wi-Fi, access point, captive portal, mDNS, OTA, LED and SW1
    ├── espnow_link.*  ESP-NOW link with a LoadPilot master (commands and firmware updates)
    ├── web.*          HTTP server and REST API
    └── web_ui.h       Embedded web interface
```

Dependencies: Arduino core for ESP8266 (PlatformIO `espressif8266` platform) and [ArduinoJson](https://arduinojson.org/) 7, which PlatformIO downloads automatically.
