# SmartRele · rele-esp12f

**Single-channel Wi-Fi relay module based on the ESP-12F (ESP8266) for 110–120 VAC mains.**

![KiCad](https://img.shields.io/badge/KiCad-10-314CB0?logo=kicad&logoColor=white)
![MCU](https://img.shields.io/badge/MCU-ESP8266%20%C2%B7%20ESP--12F-E7352C)
![Mains](https://img.shields.io/badge/mains-110%E2%80%93120%20VAC-orange)
![Load](https://img.shields.io/badge/load-%E2%89%A4%2010%20A-orange)
![Assembly](https://img.shields.io/badge/assembly-JLCPCB%20full%20PCBA-success)
![DRC](https://img.shields.io/badge/DRC%20%2F%20ERC-0%20errors-brightgreen)
![License](https://img.shields.io/badge/license-CERN--OHL--W--2.0-blue)

<p align="center">
  <img src="docs/pcb_top.png" alt="PCB render, top side" width="49%">
  <img src="docs/pcb_bottom.png" alt="PCB render, bottom side" width="49%">
</p>

A 2-layer, **66.5 × 63.5 mm** board that switches a mains load of up to **10 A** from an ESP-12F. It is powered directly from the mains through an isolated HLK-PM01 supply and integrates input protection (time-lag fuse and varistor), a 16 A Omron G5RL power relay, status indicators and a programming header. Since v3.2 it can drive a **refrigerator compressor**: an optocoupler tells the firmware within 50 ms that the mains has dropped, and the firmware never restarts the compressor before 5 minutes. All components sit on the top side (single-sided assembly), and the board is ready to be ordered **fully assembled from JLCPCB** (SMD and THT), with no hand soldering.

> [!NOTE]
> **Status.** **v3.1** has been manufactured and assembled by JLCPCB and tested on the bench. **v3.2**, described on this page (mains-loss sensor, current sensor, load snubber and single-sided assembly for refrigerator compressors), is designed and verified in KiCad but **not yet ordered**. Firmware on `main`: 1.6.4 (not yet tested on a board). Designed for **110–120 VAC**; a **230 VAC** variant (design only, not certified; CE marking checklist in [`eu-230v/COMPLIANCE.md`](eu-230v/COMPLIANCE.md)) is in [`eu-230v/`](eu-230v/), and a version of it with a certified Mean Well IRM-03-5 supply in [`eu-230v-irm03/`](eu-230v-irm03/).

> [!WARNING]
> This design operates at **mains voltage**. Assembly, testing and installation must be carried out by qualified people. Read the [Safety](#safety) section before connecting the board.

---

## Table of contents
- [Features](#features)
- [Specifications](#specifications)
- [Architecture](#architecture)
- [Connectors and pinout](#connectors-and-pinout)
- [Repository layout](#repository-layout)
- [Manufacturing and assembly](#manufacturing-and-assembly)
- [Firmware](#firmware)
- [First firmware flashing](#first-firmware-flashing)
- [Enclosure](#enclosure)
- [Design verification](#design-verification)
- [Safety](#safety)
- [Documentation](#documentation)
- [License](#license)

## Features
- **ESP-12F** with its PCB antenna overhanging a cut-out in the top-right corner: no copper and no FR-4 below it, as the Espressif hardware design guidelines recommend.
- **Omron G5RL-1A-E-HR relay** (SPST-NO, 16 A / 250 VAC) with 8 mm coil-to-contact separation (reinforced insulation per the manufacturer).
- **Strict mains / low-voltage zoning** enforced by custom design rules: 4 mm between mains and low voltage, 2 mm between mains nets. Measured minimum clearance: 4.50 mm (pours), 5.77 mm (tracks and pads).
- **Duplicated power path** on both sides (2 × 2.5 mm, 35 µm), sized for 10 A with a ~12 °C temperature rise (IPC-2221).
- **Input protection**: T1A time-lag fuse (protects the supply) and 07D221K varistor.
- **Robust start-up**: RC delay on EN and RST, 10 µF + 100 nF decoupling next to the module, and the relay held open during reset.
- **Compressor protection (v3.2)**: U3 (EL817) detects every mains cut; the firmware opens the relay within 50 ms (after 40 ms without a mains pulse, checked every 10 ms) and keeps the compressor off for 5 minutes after any stop or power return, with at most 6 starts per hour. U4 (ACS724, Hall, 0.85 mΩ, in series with L) measures the load current, and the firmware shows amps and apparent power on the web page (at the nominal 120 V, or 230 V if set in the settings; no voltage is measured). All on the top side, with the same 4 mm / 2 mm rules. An RC snubber across the load (R13 100 Ω + C10 100 nF X2, L_OUT–N) reduces the contact arc when the compressor is switched off, with no leakage to the load when the relay is off, and 1 mm routed isolation slots separate the relay output (J1 OUT, K1 NO) from its input: ≥ 3 mm creepage between L_IN and L_OUT.
- **Indicators** for relay (red) and Wi-Fi (blue); user/boot (GPIO0) and reset push buttons.
- **Programming** through a 2×3 header powered at 5 V; OTA updates afterwards.
- **Complete manufacturing package**: Gerbers, drill files, BOM and CPL ready for JLCPCB, with 3D models for every part.
- **3D-printable enclosure**, parametric and checked against the 3D model of the assembled board.

## Specifications

| Parameter | Value |
|---|---|
| Input voltage | 110–120 VAC, 50/60 Hz |
| Maximum load | 10 A resistive (trace limit; relay 16 A, terminal block 18 A) |
| Contact | SPST-NO, switches the line (L) |
| On-board supply | HLK-PM01, 5 V / 600 mA, isolated |
| Regulator | AMS1117-3.3 |
| Microcontroller | ESP8266 (ESP-12F module), Wi-Fi 802.11 b/g/n |
| Protection | F1 T1A 250 V (supply branch) · RV1 07D221K · U3 mains-loss sensor (v3.2) |
| Measurement | U4 ACS724 Hall current sensor, ±20 A, 4.8 kVrms isolated (v3.2) |
| PCB | 66.5 × 63.5 × 1.6 mm, 2 layers, 35 µm copper; 7.6 × 25.7 mm cut-out under the antenna; 3 isolation slots (1 mm, routed) |
| Assembly | Single-sided: every component on the top side (SMD and THT); all factory-assembled |
| Mounting holes | 2 × M2 (MH1, MH2), in the low-voltage zone |

The full datasheet, with test conditions and the source of each value, is in [`docs/rele-esp12f_datasheet_user_guide.pdf`](docs/rele-esp12f_datasheet_user_guide.pdf).

## Architecture

```
 Power      J1:L ── U4 (current sensor) ──► K1 contact (COM → NO) ──► J1:OUT ──► load
                                                    R13 + C10 snubber between J1:OUT and N

 Supply     L_IN ── F1 ── L_F ──► PS1 HLK-PM01 ──► +5 V ── U1 AMS1117 ──► +3.3 V ──► U2 ESP-12F
                          RV1 between L_F and N; R10 + R11 ──► U3 (EL817) ──► GPIO14 (mains sense)

 Control    +5 V ── K1 coil (D1 flyback diode) ── Q1 SS8050 ── GND
                                                   ▲
                                        GPIO5 (U2) ── R6 1 kΩ
```

- **Mains zone** (bottom left and the left of the top band): J1, U4 primary, F1, RV1, R13/C10, K1 contacts, the PS1 input, R10/R11/D4 and the U3 input.
- **Low-voltage zone** (right): U1 and its capacitors, relay driver, LEDs, push buttons, J3 and mounting holes. GND planes on both sides, restricted to this zone.
- **Top strip**: PS1 on the left and the ESP-12F with its antenna over the corner cut-out on the right edge.

The full schematic is in [`docs/schematic.pdf`](docs/schematic.pdf).

## Connectors and pinout

### J1 — Mains terminal block (3 poles, 5.08 mm pitch)
| Pin | Signal | Function |
|:-:|---|---|
| 1 | N | Neutral |
| 2 | OUT | Switched output to the load |
| 3 | L | Line input |

### J3 — Programming (2×3 header, 2.54 mm pitch)
```
 IO0   TX   GND(1)
 RST   RX   5V
```
Pin 1 (square pad) = GND; pin 2 = 5 V. Labeled on the silkscreen.

### ESP-12F
| GPIO | Function |
|---|---|
| GPIO5 | Relay (SS8050, R6 1 kΩ, R7 10 kΩ to GND) and relay LED (D2) |
| GPIO4 | Wi-Fi LED (D3) |
| GPIO0 | Push button SW1 (flashing mode / application use), 10 kΩ to 3.3 V |
| GPIO2 | 10 kΩ to 3.3 V (boot strap) |
| GPIO15 | 10 kΩ to GND (boot strap) |
| GPIO14 | Mains sensor U3 (EL817), 10 kΩ to 3.3 V: low once per positive half-cycle |
| ADC (TOUT) | Load current from U4 (ACS724) through the R14/R15 divider (0–1.0 V) |
| EN, RST | 10 kΩ to 3.3 V + 47 nF (EN) / 10 nF (RST) to GND; RST also to SW2 |

## Repository layout

```
.
├── rele-esp12f.kicad_pro      KiCad 10 project
├── rele-esp12f.kicad_sch      Schematic
├── rele-esp12f.kicad_pcb      PCB layout
├── rele-esp12f.kicad_dru      Custom design rules (mains isolation)
├── 3dmodels/                  STEP models missing from the KiCad library (K1, F1, SW1/SW2)
├── eu-230v/                   230 VAC variant (design only): KiCad project, rules, production files
├── eu-230v-irm03/             230 VAC variant with a Mean Well IRM-03-5 supply (design only)
├── fabrication/               Production package for JLCPCB
│   ├── gerbers/               Gerbers and drill files (Excellon)
│   ├── gerbers_JLCPCB.zip     Gerbers + drill files + CPL, ready to upload
│   ├── BOM_JLCPCB.csv         Bill of materials with LCSC part numbers
│   └── CPL_JLCPCB.csv         Component placement list
├── docs/
│   ├── schematic.pdf
│   ├── rele-esp12f_datasheet_user_guide.pdf
│   └── pcb_top.png · pcb_bottom.png
├── firmware/                  ESP8266 firmware (PlatformIO, Arduino core)
├── enclosure/                 3D-printable enclosure (FreeCAD, STEP, STL)
├── scripts/                   PDF datasheet generator
├── CHANGELOG.md
└── LICENSE
```

The custom 3D models are referenced through `${KIPRJMOD}/3dmodels/`, so the project opens without any extra path configuration.

## Manufacturing and assembly

1. Upload [`fabrication/gerbers_JLCPCB.zip`](fabrication/gerbers_JLCPCB.zip) to JLCPCB (2 layers, 1.6 mm).
2. Enable **PCB Assembly** (**top side** only: there are no parts on the bottom) and upload [`BOM_JLCPCB.csv`](fabrication/BOM_JLCPCB.csv) and [`CPL_JLCPCB.csv`](fabrication/CPL_JLCPCB.csv).
3. Before paying, check in the JLCPCB viewer that:
   - U2 and K1 sit on their pads;
   - the J1 wire entry faces the board edge;
   - J3 pin 1 lands on the square pad (GND);
   - every BOM line has a part selected;
   - in the top band, U3 pin 1 (dot) is on the pad next to D4, and D4's cathode band is on the pad towards U3 pin 1 (top);
   - U4 pin 1 (package mark) is at the top left, next to K1 (new part: its rotation has not been through an order yet).
   Also tick **Confirm Parts Placement** so a JLCPCB engineer checks it before production.

No parts sit on the bottom side, so the THT soldering does not have to protect any bottom-side SMD part. The CPL uses the **pad center** (JLCPCB convention), not the body center; for U2 and K1 they differ. CPL rotation = KiCad rotation for every part except K1 (KiCad 270°, CPL 180°, fixed in the viewer for v3.1): the v3.1 boards came back correctly assembled with that rule. The drill holes of J1 (Ø1.5 mm) and RV1 (Ø1.0 mm) are matched to the actual parts. The three isolation slots are drawn on Edge.Cuts as 1 mm routed cut-outs.

### Power and THT components

| Ref. | Part | LCSC | Notes |
|---|---|---|---|
| PS1 | Hi-Link HLK-PM01 | C209903 | Isolated 5 V supply |
| K1 | Omron G5RL-1A-E-HR DC5 | C113250 | SPST-NO 16 A; 5 V coil, 80 mA |
| F1 | Reomax MTS1100A, T1A 250 V | C2762403 | Time-lag, 1 A as Hi-Link recommends for the HLK-PM01 |
| RV1 | Varistor 07D221K | C49072913 | For 110–120 VAC |
| C1 | 220 µF 16 V (Nippon Chemi-Con EKYA160ETD221MF11D) | C2972622 | Inside the 100-220 µF aluminium electrolytic Hi-Link recommends for the HLK-PM01 output; 5000 h at 105 °C |
| C10 | KNSCHA 100 nF X2 310 VAC, P 7.5 mm | C489100 | Snubber across the load (L_OUT–N), with R13 (100 Ω 2512, C35218). No leakage to the load with the relay off |
| J1 | KANGNEX WJ500V-5.08-3P | C72334 | 250 V / 18 A |
| J3 | 2×3 header, 2.54 mm | C65114 | Only used for the first flashing |

The full list is in the [BOM](fabrication/BOM_JLCPCB.csv).

### Regenerating the production files

With `kicad-cli` (KiCad 10), from the repository root:

```bash
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Paste,B.Paste,Edge.Cuts -o fabrication/gerbers/ rele-esp12f.kicad_pcb
```

```bash
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --excellon-zeros-format decimal -o fabrication/gerbers/ rele-esp12f.kicad_pcb
```

```bash
kicad-cli pcb render --side top -w 1592 -h 904 --background opaque --quality basic --zoom 0.9954 -o docs/pcb_top.png rele-esp12f.kicad_pcb
```

```bash
kicad-cli pcb render --side bottom -w 1592 -h 904 --background opaque --quality basic --zoom 0.9954 -o docs/pcb_bottom.png rele-esp12f.kicad_pcb
```

These explicit options are needed because the plot settings stored in the board produce `.gbr` extensions. B.Paste is exported but empty (no bottom-side parts). The ZIP contains the 12 files in `fabrication/gerbers/` plus `CPL_JLCPCB.csv`.

## Firmware

The [`firmware/`](firmware/) folder holds the board's own firmware (PlatformIO, Arduino core for ESP8266). The relay is controlled over Wi-Fi, from a built-in web page or a JSON REST API, and since v1.4 also by a [LoadPilot](https://github.com/techmiguel/loadpilot) master over ESP-NOW (no router needed, firmware updates included):

- manual on / off;
- state-change timer (turn on, off or toggle after 1 s – 7 days);
- cyclic ON/OFF routine (on for one period, off for another, repeated);
- up to 16 weekly schedules synchronised over NTP, with a configurable time zone.

On first boot it opens the `SmartRele-XXXXXX` setup access point; holding SW1 for 8 s erases the Wi-Fi settings. Setup, behaviour, API and security notes are in [`firmware/README.md`](firmware/README.md).

## First firmware flashing

1. **Disconnect the board from mains.**
2. Connect a USB-serial adapter with **3.3 V logic** to J3: TX↔RX, RX↔TX, GND, and its **5 V (VBUS)** output to the 5V pin.
3. Hold SW1 (GPIO0) while pressing and releasing SW2 (RST) to enter flashing mode.
4. Flash the firmware (`pio run -e esp12f -t upload` from `firmware/`). Later updates are done over the air (OTA).

J3 is powered at 5 V rather than 3.3 V for two reasons. The internal output-to-input diode of the AMS1117 would make the adapter also feed the 5 V rail. In addition, the 3.3 V pin of a typical adapter cannot supply the current peaks the ESP8266 draws while calibrating its radio.

Third-party firmware (Tasmota, ESPHome) runs on the board with the pin map above, but it has none of the compressor protection: do not use it to drive a compressor.

## Enclosure

The [`enclosure/`](enclosure/) folder contains a two-part enclosure (base and screwed lid) for 3D printing in PETG or ASA/ABS. It is generated by a parametric FreeCAD script, and its interference with the 3D model of the assembled board is zero. Design, printing and assembly details are in [`enclosure/README.md`](enclosure/README.md).

<p align="center">
  <img src="enclosure/img/enclosure_closed.png" alt="Closed enclosure" width="49%">
  <img src="enclosure/img/enclosure_open_with_pcb.png" alt="Open enclosure with the board" width="49%">
</p>

## Design verification

Results with `kicad-cli` 10.0.5, with all zones refilled (the same with 10.0.9, 2026-12-21):

| Check | Errors | Warnings | Warning details |
|---|:-:|:-:|---|
| DRC | **0** | 32 | 23 footprints modified from the library (J1/RV1 drills and custom 3D models; pads otherwise identical); 9 silkscreen items clipped by the edge (PS1/J1 at the rounded corners, U2 outline over the antenna cut-out) |
| Schematic ↔ PCB parity | **0** | 0 | |
| ERC | **0** | 7 | Embedded symbols that differ from the KiCad 10 library (pinout checked against the datasheets) |
| Unconnected pads | **0** | — | |

None of the warnings affects manufacturing. The [kicad-verify](https://github.com/techmiguel/kicad-verify) gate (`verification/pcb/`) also checks the pinout of U1, U2, Q1, PS1, K1 and D1 against their datasheets, the mounting holes against the enclosure, and the consistency of the Gerbers, drill files, BOM and CPL with the board. Measured clearances (KiCad DRC with each limit raised, 10.0.9): mains copper ↔ low-voltage pours ≥ 4.50 mm on both sides; ↔ low-voltage tracks and pads ≥ 5.77 mm (U4 primary copper ↔ U4 pin 10; 5.97 mm outside the U4 primary zones); between mains nets ≥ 2.13 mm; L_IN ↔ L_OUT creepage ≥ 3.02 mm; mains copper ↔ board edge and slots ≥ 0.50 mm (U4 primary copper at the bottom edge, the 0.5 mm rule). With kicad-verify 0.8.0 the gate also checks that every footprint outside the KiCad library defaults is approved (`verification/pcb/approved_footprints.txt`) and that no silkscreen covers a pad (U2's footprint outline is accepted, as on the v3.1 board).

## Safety

- **110–120 VAC mains.** The 07D221K varistor is rated for that voltage. Do not connect this board to 230 VAC: the [`eu-230v/`](eu-230v/) variant changes the varistor, the mains-sense resistors and the isolation distances for it. F1 is suitable for both voltages.
- **The load current does not flow through F1**, which only protects the supply. Install a circuit breaker or fuse of **≤ 10 A** upstream, dedicated to this output. For a compressor it must ride through the 35-55 A start: a C-curve breaker (a B curve can trip at 30-50 A) or a North American thermal-magnetic breaker. The same breaker also backs up F1, whose breaking capacity is 35 A, if the supply branch fails short. An on-board fuse would not have enough breaking capacity for a mains short circuit.
- **Never connect J3 while the board is connected to mains.**
- **Protective earth does not pass through the board or the enclosure.** If the appliance has an earth conductor (a refrigerator is class I), join it straight from the supply to the appliance, outside the enclosure (for example with a lever connector in the junction box).
- Mount the board in an **insulating enclosure**: mains copper comes within 0.5 mm of the board edge (U4 primary copper at the bottom edge).
- Use only **MH1 and MH2** (low-voltage zone) for metal hardware: M2 screws with a head or washer of Ø ≤ 5 mm.
- The printed enclosure provides mechanical and contact protection, but it is **not certified**. For a permanent installation, print it in a flame-retardant material or place it inside an approved electrical junction box.

## Documentation

| Document | Contents |
|---|---|
| [Datasheet and user guide](docs/rele-esp12f_datasheet_user_guide.pdf) | Specifications, operation, installation and design rationale |
| [Schematic](docs/schematic.pdf) | Full schematic in PDF |
| Datasheets (manufacturer links) | [Omron G5RL](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5rl.pdf) · [AMS1117](http://www.advanced-monolithic.com/pdf/ds1117.pdf) · [ESP8266EX](https://www.espressif.com/sites/default/files/documentation/0a-esp8266ex_datasheet_en.pdf) · [ESP-WROOM-02](https://www.espressif.com/sites/default/files/documentation/0c-esp-wroom-02_datasheet_en.pdf) · [ESP8266 hardware design guidelines](https://www.espressif.com/sites/default/files/documentation/esp8266_hardware_design_guidelines_en.pdf) · [Allegro ACS724](https://www.allegromicro.com/-/media/files/datasheets/acs724kma-datasheet.pdf) · by LCSC code: HLK-PM01 (C209903), EL817 (C2912100), Reomax MTS (C2762401), KNSCHA MPX (C489100), NCC KYA (C2972622) |
| [Changelog](CHANGELOG.md) | Hardware revisions and the rationale behind each change |
| [Enclosure](enclosure/README.md) | Enclosure design, printing and assembly |

The datasheet is regenerated with `python scripts/generate_datasheet.py` (requires ReportLab, PyMuPDF, Pillow and `kicad-cli`).

## License

Hardware released under the **CERN Open Hardware Licence v2 – Weakly Reciprocal** ([CERN-OHL-W-2.0](LICENSE)).

Inspired by [aman983/ESP-01S_Relay_Module](https://github.com/aman983/ESP-01S_Relay_Module). This is a new design and contains no files from the original.

---

© 2026 [@techmiguel](https://github.com/techmiguel)
