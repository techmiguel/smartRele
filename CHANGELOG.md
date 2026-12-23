# Changelog

All notable hardware revisions are documented here, together with the engineering rationale behind each change.

## [v3.2-230V-IRM] — 2026-12-21

### VDE optocoupler (2026-12-23)
- **U3 is now the EL817S1(C)(TU)-FV** (LCSC C470884) instead of the EL817S1(C)(TU)-F (C2912100). U3 bridges the reinforced mains ↔ low-voltage barrier, and the `V` suffix is Everlight's VDE-approved option; lead form, CTR rank C, tape and lead frame are unchanged. Schematic, PCB fields, BOM, `schematic.pdf` and `verification/pcb/pins.yaml` updated; the Gerbers, drill files and CPL are unchanged (regenerated Gerbers match apart from their dates). ERC and DRC 0 errors, kicad-verify 0.9.0 `fab` gate passes. [`eu-230v/`](eu-230v/) keeps the EL817S1(C)(TU)-F.

### Enclosure lid post (2026-12-22)
- **Top-band hold-down post of the lid moved** from (39.0, 56.3), Ø2.6 mm, to (42.1, 57.4), Ø2.4 mm, between C11 and the ESP-12F (`enclosure/generate_enclosure.py`). The old post was 0.43 mm from the body of the IRM-03-5; the new one is 3.8 mm from it and at least 0.21 mm from every courtyard of the 120 V, `eu-230v/` and `eu-230v-irm03/` boards.
- **Left lid skirt cut along the IRM-03-5**: the module stands 0.41 mm from the PCB edge and its top (23.7 mm) reached 0.2 mm into the skirt, a collision found with the board's STEP in FreeCAD. Lid and base now have zero interference volume with the STEP of all three boards; the lid comes no closer than 0.47 mm to any part.
- **Labels in DejaVu Sans Bold**, kept in `enclosure/fonts/` with its licence, instead of Verdana Bold from the Windows fonts folder, so the enclosure builds the same on any computer; every label passes the script's printability check at its old size. The "@techmigue" label on the front is removed, and with it the drawn "@". STL files, assembly STEP and FreeCAD document regenerated with FreeCAD 1.0.2. The pictures in `enclosure/img/` still show the previous labels and post.
- **230 VAC version of the enclosure.** `ENCLOSURE_MAINS=230 freecadcmd enclosure/generate_enclosure.py` builds a base whose front reads "220-240 VAC" over "MAX 10 A" (`stl/enclosure_base_230v.stl`, with its own assembly STEP and FreeCAD document, and the `eu-230v-irm03/` board as the reference PCB); the lid is common. 10 A is the copper limit of the board (relay 16 A and J1 18 A at 250 VAC). The default build is unchanged: its STL files come out byte for byte the same. Zero interference volume with the STEP of all three boards.

### Edge creepage between the two sides (2026-12-22)
- **B.Cu GND pour pulled back from the top edge** over the top band (starts at y = 98.6 mm between x = 128 and 137 mm). U3 pin 1 sits 0.57 mm from the edge, and the surface path from it around the board edge to the bottom-side pour was 3.34 mm, under the 5 mm reinforced creepage; it is now 7.74 mm, and 7.24 mm is the shortest such path on the board (bottom edge). No mains copper overlaps low-voltage copper on the other side any more. DRC measures within one layer and could not see this path. Only the B.Cu zone outline, its fill and the B.Cu Gerber change; BOM and CPL are unchanged. ERC and DRC 0 errors, kicad-verify 0.9.0 `fab` gate passes. [`eu-230v/`](eu-230v/) has the same path (4.34 mm), listed as an open point there.

### Ready for fabrication (2026-12-21)
- **PS1 pin 5 treated as mains.** Mean Well documents it only as NC; its net is now in the MAINS netclass, so low-voltage copper keeps 5 mm and the pours 5.5 mm from it (measured 5.07 mm to C1 pin 2, 5.50 mm to the pour). C1, C3 and the +5V route moved; the 1 mm keep-out rule is gone.
- **C1 back to 220 µF**, now 10 V in a 5 × 11 mm can (Rubycon 10YXJ220M5X11, C428687, 4000 h at 105 °C): with an assumed 200 µs module response, a 0.4 A RF-calibration step leaves the 5 V rail at about 4.4 V, against about 3.8 V with 100 µF. Bench check described in the README.
- **PS1 drills 1.0 mm** (were 0.9 mm) for the 0.6 ± 0.1 mm pins; pad 5 Ø1.4 mm. Footprint checked against the dimensions in Mean Well's drawing.
- **Certificate and fuse:** TÜV Rheinland R 50442523 (IRM-03-XY, EN 62368-1:2014+A11) found valid on Certipedia. The module has no internal fuse, so F1 T1A stays as its protection. ERC and DRC 0 errors, kicad-verify `fab` gate passes. Open: Mean Well's answer on pin 5, the CB report to the current edition and any fuse condition; PS1 CPL rotation in JLCPCB's preview; the C1 bench check.

Separate version of the 230 VAC variant in [`eu-230v-irm03/`](eu-230v-irm03/) with a certified supply; [`eu-230v/`](eu-230v/) keeps the HLK-PM01 and is unchanged. Design only: not ordered, not tested, not certified. Sources, measured distances and open points are in [`eu-230v-irm03/README.md`](eu-230v-irm03/README.md).

- **PS1 Mean Well IRM-03-5** (LCSC C6969425) instead of the HLK-PM01: same 5 V / 600 mA, TÜV-certified to EN 62368-1 (certificate R 50442523 per Mean Well's declaration), 4.2 kVAC input–output, no external parts required. 37 × 24 mm instead of 34 × 20 mm, turned 90° with its outputs at the top right; drills 0.9 mm; pin 5 (NC) unconnected with a 1 mm keep-out rule.
- To fit it: U3 and D4 up 1.0 mm, RV1 down 1.4 mm, F1 1.0 mm, C10 1.35 mm, R13 0.53 mm; L_F, N and +5V rerouted around the new pins.
- **C1 100 µF 16 V Ø5 mm** (Rubycon 16YXJ100M5X11, C108735) instead of 220 µF Ø6.3 mm: 5.5 mm are left between PS1 and K1, and Mean Well asks for no output capacitor.
- Measured: mains to low-voltage pours 5.50 mm, to low-voltage pads and tracks 5.07 mm (N track to PS1 +Vo), line to neutral 2.54 mm. ERC and DRC 0 errors with KiCad 10.0.9, schematic parity clean, kicad-verify 0.8.0 `fab` gate passes. About 2.2 USD more per board.

## [v3.2-230V] — 2026-12-21

### CE marking checklist (2026-12-21)
- [`eu-230v/COMPLIANCE.md`](eu-230v/COMPLIANCE.md): applicable EU legislation (RED with its cybersecurity requirements, RoHS, WEEE, GPSR, Cyber Resilience Act dates), conformity assessment route, candidate harmonised standards, laboratory tests, technical documentation, declaration and markings, each with its source. Not certified and not legal advice.
- Conflicts found: the HLK-PM01 has no certificate under a current standard and two different isolation figures (2500 VAC in its datasheet copy, 3 kV in the LCSC listing); in setup mode the firmware accepts ESP-NOW commands, and on reading the code also ESP-NOW firmware updates, without an admin password, which affects EN 18031-1; the printed enclosure is not flame-retardant and still engraves 110 VAC; no RED evidence for the ESP-12F module. No design or firmware change in this entry.

230 VAC 50 Hz variant of v3.2 in its own KiCad project, [`eu-230v/`](eu-230v/); the 110–120 VAC board is unchanged. Design only: not ordered, not tested, not certified. Sources, measured distances and open points are in [`eu-230v/README.md`](eu-230v/README.md).

- **RV1 07D471K** (300 VAC continuous, LCSC C28756) instead of the 07D221K; same 7 mm disc and 5 mm pitch.
- **Mains-sense feed: three 47 kΩ 2512 in series** (R10, R11 and the new R16, all C95455). At 253 V each sees 84 Vrms and 151 mW; the U3 LED current (1.47–1.79 mA RMS over 207–253 V) is at least that of the 120 V board. U3, D4, C11 and R12 moved right along the top band to make room.
- **Mains ↔ low voltage: 5 mm clearance and 5 mm creepage rules** (reinforced insulation at 250 V, pollution degree 2, material group III); low-voltage pours keep 5.5 mm. Measured: 5.50 mm to the pours, 5.54 mm to the nearest low-voltage pad.
- **Line ↔ neutral: 2.5 mm rule.** J1 pads Ø2.54 mm (were Ø2.6 mm), the N track on B.Cu turns away from PS1 pin 1, C10 moved 0.1 mm away from F1.
- U4 pad 11 (GND) gets a track and via: with the pour 5.5 mm from mains it reached the pad with one thermal spoke only.
- ERC and DRC 0 errors with KiCad 10.0.9, schematic parity clean, kicad-verify 0.8.0 `fab` gate passes. Open before any order: the HLK-PM01 is specified for 2500 VAC input–output, below the usual 3000 VAC for reinforced insulation at 230 V.

## [v3.2] — 2026-12-09

Changes needed to drive a refrigerator compressor, on top of the v3.1 board as manufactured. The clearance rules are unchanged; the board grows 5 mm to hold the load snubber, and the enclosure grows with it.

### Documentation fix (2026-12-21)
- Measured clearances corrected in the README and in the datasheet generator (KiCad 10.0.9 DRC with each limit raised): mains copper comes within 5.77 mm of low-voltage pads (U4 primary copper to U4 pin 10), not 6.55 mm, and within 0.50 mm of the board edge (U4 primary copper at the bottom edge), not 2.04 mm. Both date from the single-sided relayout; no copper changed. `docs/rele-esp12f_datasheet_user_guide.pdf` still shows the old values until it is regenerated.
- kicad-verify 0.8.0: `verification/pcb/approved_footprints.txt` lists the four footprints outside the KiCad library defaults (all from the fabricated v3.1 board), and U2's footprint outline over its pads is accepted. The `fab` gate passes again.

### Single-sided assembly (2026-12-12)
- **All parts on the top side.** The 11 bottom-side SMD parts (U3, D4, R10, R11, R12, C11, U4, C12, R14, R15, C13) move to the top, so JLCPCB assembles one side only: at the published Standard PCBA rates that saves the second-side setup and stencil (about 34 USD per order), and the order may now qualify for Economic PCBA (not confirmed: JLCPCB's comparison page is offline). The bare-board price does not change (still under 100 × 100 mm).
- **Board 66.5 × 63.5 mm** (was 54 mm): a 7 mm band along the top edge, above PS1 and the ESP-12F, holds the mains sensor (U3 straddles the mains / low-voltage boundary) and the ADC divider R14/R15/C13 next to the TOUT pin; GPIO14 and TOUT now reach their parts on F.Cu in a few millimetres. The bottom edge moved 2.5 mm down so that U4 fits under K1 on the top side; J1, its slots and the L_LINE copper moved with it.
- **U4 primary connected reversed** (pins 1-4 = L_IN on the K1 side, 5-8 = L_LINE on the J1 side): on the top side the package is mirrored, and this keeps the current path of the reviewed layout. The firmware uses the RMS of the AC current, so the sign of the reading does not matter.
- Same rules and margins: DRC 0 errors with schematic parity; mains to GND pours measured 4.50 mm minimum on both layers; U4 primary copper about 241 mm² (was 220). The enclosure is regenerated for the new size, and the lid post that sat above the new U4 position moved to a free spot. The bottom-side notes below describe the earlier layout.
- CPL rotations unchanged after an adversarial review. Matching each KiCad footprint against the EasyEDA footprint of its LCSC code asked to turn U4, and also U2, Q1, U1 and J3. The v3.1 boards came back correctly assembled with those four as they are, so that method does not hold for this board. Rule kept: CPL rotation = KiCad rotation, except K1. U4 (new) is to be confirmed in the viewer.
- **C1 is now a Nippon Chemi-Con KYA 220 µF 16 V** (EKYA160ETD221MF11D, C2972622; same Ø6.3 mm / 2.5 mm footprint, 11 mm tall): 5000 h at 105 °C per its datasheet (the JLCPCB listing says 10 000 h), about 110 000 h (12 years) at 60 °C inside the enclosure. The AISHI ERR1AM221E07OT was rated 2000 h: about 45 000 h (5 years), short of 10 years of continuous use. Still an aluminium electrolytic, as Hi-Link specifies for the HLK-PM01 output (a low-ESR polymer part was considered and dropped for that reason). Third adversarial review.
- Enclosure: the front inlet slots now go through the PCB ledge behind the wall; they stopped at the wall and were blind, so air could only leave. Still 1.5 mm wide, and moved 3 mm to the right so that none of them reaches under the L_LINE copper.
- Enclosure: the rear outlet slots moved to the low-voltage half of the top band (they sat behind the mains pads of R10, R11, D4 and U3), and one lid post moved 0.8 mm away from C5. README, design intent and review guide: board 63.5 mm, antenna cut-out 7.6 × 25.7 mm.

### Added
- **Mains-loss sensor**: U3 EL817 optocoupler fed from L_F through R10 + R11 (2 × 47 kΩ 2512, 1 W 200 V) to N, with D4 (1N4148W) antiparallel to its LED; the transistor pulls GPIO14 low once per positive half-cycle (R12 10 kΩ to 3.3 V). If no pulse arrives for 40 ms, the firmware drops the relay and restarts the 5 min start-up delay. This covers short cuts that the HLK-PM01 rides through without resetting the ESP-12F, after which the compressor would otherwise restart against head pressure and stall. About 2 mA peak and 93 mW per resistor at 132 VAC.
- The five parts sit on the **bottom side** under PS1: on the top side there is only a 4.75 mm band between F1/RV1 and L_OUT, which cannot hold them with the board's own rules. They keep all of them: 4 mm mains to low voltage (measured minimum 5.06 mm) and 2 mm between mains nets (2.81 mm). The only exception is a custom DRC rule for OPTO_A–N (U3 pins 1–2, 0.76 mm apart): the LED and D4 clamp that pair to 1.2 V or less. Assembly at JLCPCB becomes two-sided (extra cost for the second side); B.Paste is now part of the Gerber set.

### Pre-order review
- The low-voltage copper pours keep 4.5 mm from mains copper (new custom rule, pours only). KiCad had filled the B.Cu GND pour at exactly 4.00 mm from R11, so etching tolerance could take the gap below the 4 mm rule. Measured gap is now 4.40 mm; tracks and pads keep the 4 mm rule.
- R10 and R11 moved 0.5 mm in X (CPL updated). The L_F via moved 0.7 mm away from R10 pad 1: after that move its drill sat inside the pad opening, where solder would wick into the hole.
- CPL: bottom-side rotations converted with `(180 − KiCad angle) mod 360` (U3 0 → 180); to be confirmed in the JLCPCB viewer. U3 gets a pin-1 dot on B.SilkS.
- K1 footprint description synced with the schematic (parity check clean).
- Verification files: pin map for U3, D4 and GPIO14; the 4 mm mains barrier and the JLCPCB profile declared in `requirements.yaml`; the intentional choices (bottom-side sensor, OPTO_A–N rule, no fiducials or test points) recorded in `design_intent.md`. The kicad-verify gate passes with 0 failures.

- **RC snubber across the load** (N → R13 → SNUB → C10 → L_OUT): R13 100 Ω 2512 1 W (UNI-ROYAL 25121WF1000T4E, C35218; 200 V working, 500 V overload) and C10 100 nF X2 310 VAC film capacitor (KNSCHA MPX104K31B4KN20600, C489100, P 7.5 mm), both on the top side next to the N track. When the contact opens on the compressor's inductive current, that current keeps flowing into C10 instead of forcing an arc across the contact, which reduces contact erosion and the radiated noise. Across the load rather than across the contact: with the relay off there is no voltage on the snubber, so **nothing leaks to the load** and the isolation slots really separate the relay input from its output. JLCPCB has no X2 capacitor in SMD, so C10 is THT. Ratings at 120 VAC 60 Hz with the relay on: 4.5 mA through the snubber, 2 mW in R13; when the contact closes, C10 charges through R13 with about 1.7 A peak and 1.4 mJ. SNUB is in the MAINS netclass: measured >= 2.50 mm to the other mains nets and >= 4.5 mm to the low-voltage pours. L_OUT now runs from the K1 contact column along y 138.5 to J1, which frees the band next to the N track.
- **C11 10 nF on the optocoupler output** (MAINS_SENSE to GND, 0603 X7R, C57112, bottom side next to U3): with R12 10 kΩ it filters spikes coupled from relay and compressor switching (100 µs) without touching the mains pulses, which last milliseconds. A spurious edge during a real mains cut would otherwise delay the loss detection.
- **F1 now T1A** (Reomax MTS1100A, C2762403, same series and footprint, melting I²t 5.77 A²s), the external fuse Hi-Link recommends for the HLK-PM01 (1 A/250 VAC slow-blow); the 500 mA part sat below that recommendation. Previous check, against the MTS0500A (2.34 A²s): HLK-PM01 inrush <= 10 A. Assuming 2 ms (duration not stated by Hi-Link), the pulse is about 0.2 A²s, 8.5 % of the melting I²t. The compressor current does not flow through F1.
- **Isolation slots** (1 mm routed, on Edge.Cuts) separating the relay output from its input: on both sides of the J1 OUT pin (N | OUT and OUT | L) and between the K1 contact columns (NO = L_OUT, COM = L_IN). The surface path between L_IN and L_OUT grows from 2.25 mm to 3.0 mm, now enforced by a creepage DRC rule (>= 3 mm); the shortest remaining path runs above the K1 slot, where the L_IN feed to F1 crosses. Mains copper keeps >= 0.5 mm to the board edge and the slots (new rule). With the snubber across the load, nothing bridges the open contact.
- **EN/RST timing to the ESP8266 datasheet** (Table 5-2: EXT_RSTB and CHIP_EN rise in ≤ 2 ms, CHIP_EN high ≥ 0.1 ms after EXT_RSTB): C7 (EN) 100 nF → 47 nF (C1622) and C8 (RST) 100 nF → 10 nF (C57112). With 10 kΩ the 10-90 % rise was 2.2 ms on both pins and they rose together; now EN 1.0 ms and RST 0.22 ms, EN crossing mid-rail about 0.26 ms after RST.
- **C1 220 µF** (was 470 µF; AISHI ERR1AM221E07OT, C105293, same 6.3 mm footprint, 105 °C): Hi-Link recommends 100-220 µF on the HLK-PM01 output; more can upset its start-up and overload detection.
- **R9 100 Ω** (was 220 Ω, C22775 Basic): the blue LED D3 (GL0603UB01, Vf 2.6-2.9 V) got 2 mA or less from 3.3 V and could look very dim; now 4-7 mA, under the 12 mA GPIO limit.
- **Load current sensor** U4 ACS724KMATR-20AB-T (Allegro, C459326, SOIC-16W, bottom side under K1): a Hall sensor whose 0.85 mΩ primary is in series with L between J1 and K1 (new net L_LINE = J1 L to U4 IP+; L_IN = U4 IP- to K1 and F1). Drop 8.5 mV and 85 mW at 10 A; rated 60 A continuous, so the compressor start (35-55 A for a few hundred ms) only costs millivolts and a few watts for that time. Isolation inside the package: 4.8 kVrms, 8.2 mm creepage between the primary and the signal pins. Output 100 mV/A around 2.5 V (±20 A range): R14 47k / R15 10k scale it to the ESP8266 ADC (0-1 V), C13 10 nF filters it (1.9 kHz), C12 100 nF decouples VCC. The inrush peak saturates at 20 A, so it is not measured, only the running current. No voltage measurement: firmware reports apparent power at the nominal 120 V. Custom DRC rule: 0.2 mm between L_LINE and L_IN (the two ends of the 0.85 mΩ primary, mV apart; U4 pins 4-5 are 0.67 mm apart). Mains to low-voltage clearances unchanged (4 mm, pours 4.5 mm); enclosure interference with the 103 solids of the assembled PCB: 0 mm³.
- **U4 primary copper**: solid L_LINE and L_IN zones on both layers around U4 pins 1-8 (about 220 mm² in total, stitched with vias, solid pad connection) to spread the load current and the sensor's heat; Allegro's 60 A rating is measured on 1500 mm² of 4 oz copper.
- **BOM fix**: the 10 nF line had an unquoted comma in its comment, which would have shifted the columns in JLCPCB's importer and left C8, C11 and C13 unplaced. Found by the independent review.
- **Board 66.5 × 54 mm** (was 49 mm): the bottom edge moved 5 mm down and J1 moved with it, so the wire entry stays at the edge. N, L_OUT and L_IN reach J1 with the same track widths. Enclosure regenerated for the new size (interference with the 98 solids of the assembled PCB: 0 mm³).

## [firmware 1.6.4] — 2026-12-21

### Added
- **Nominal mains voltage setting, 120 or 230 V** (*Ajustes → Tensión de la red*, `mainsV` in `GET/POST /api/config`, saved in `/config.json`). It scales the displayed apparent power and energy (`load.va`, `load.wh`; `load.volts` in `GET /api/status` says which voltage was used). Default 120 V: installed boards and configs saved by earlier versions show the same figures as before. The web page now labels them VA and kVAh, which is what they always were (no voltage or power factor is measured).
- Native test `test_mains`: builds `src/mains.cpp` unchanged on a PC and feeds it optocoupler edges at 50 and 60 Hz. No false outage with ±2 ms edge jitter at any ticker phase; 40 and 60 ms cuts are always caught; a 30 ms cut is caught only when it removes two edges (one missing edge leaves a 33 or 40 ms gap, under `LOSS_MS`). The relay pin drops 41 to 50 ms after the last edge (`LOSS_MS` plus one 10 ms check), at most 49 ms after the cut starts.

### Not changed
- **Protections.** The compressor guard still receives the 120 V stand-in while U3 sees the mains and 0 V when it is lost (`GUARD_VOLTS` in `relay.cpp`), with its 90/95/135/140 V window untouched, whatever the setting says: a 230 V stand-in would sit above the 140 V overvoltage level and the relay would never close. Current levels, delays and the 40 ms mains-loss window are unchanged.
- **The hardware.** The setting does not make a v3.1 or v3.2 board fit for 230 VAC: RV1 (07D221K) and R10/R11 are sized for 110–120 VAC.

## [firmware 1.6.3] — 2026-12-16

### Security
- **The admin password is now required.** Without one the device is in setup mode: the page opens on *Ajustes* and asks for it, and only the status, the settings (to set the password), and the browser time answer. The relay, timers, routines, schedules, Wi-Fi, restart, factory reset and the `/update` page reply 403 until it is set, and ArduinoOTA does not start. Before, an empty password left all of them open.
- Not changed: the setup access point keeps the public password `smartrele`, and ESP-NOW from a LoadPilot master still works without a password. A password derived from the chip ID would not be secret (the ID is in the access point name), and a random one needs a printed label: left for a later board revision.
- LoadPilot masters that control the relay over HTTP need the relay password configured (they already send it with Digest when set).

## [firmware 1.6.2] — 2026-12-16

### Added
- Optional built-in admin password, used while none has been set: build with `PLATFORMIO_BUILD_FLAGS='-D SMARTRELE_ADMIN_PASS=\"...\"'`. Without the flag nothing changes. Never commit a real password.

## [firmware 1.6.1] — 2026-12-13

Fixes from the third adversarial review.

### Fixed
- **False welded-contact alarm** after most openings under load. The RMS window (2.3 s) that held the opening mixed on and off reads and kept the current above 1 A for up to 2.3 s, long enough for the guard's weld check (1 s + 2 s). Simulated: alarm on 44-67 % of the openings at 2-7 A. The window in progress is now dropped when the relay opens (`load::restart()`), and so are the next two reads (up to 69 ms), while the contact parts and the arc runs to the next zero crossing; otherwise one read of a 10 A load could still raise the alarm.
- **Cyclic routine with an OFF phase under 15 min never switched the compressor off.** The routine's OFF is automatic, so the guard waits up to 15 min for the compressor to stop drawing current; the next ON phase arrived first and cancelled it. Each phase now counts from the moment the contact actually reaches it.
- **A failed mains sensor (U3, R10/R11) kept the relay open forever.** The ESP8266 has no battery and cannot outlive a real outage, so silence longer than 2 s means the sensor failed: the firmware falls back to "sensor absent" (as on v3.1: boot delay, minimum off time and operation limit still apply) and reports `mains.failed` in `GET /api/status` (latched until reboot). Three new pulses re-enable the protection.

## [firmware 1.6.0] — 2026-12-09

### Added
- **Load current and power** (`src/load.*`, v3.2 boards with U4): the ADC is read once every 23 ms from an SDK timer and every 100 reads (2.3 s) the RMS of the AC part is taken (offset cancels, no zero calibration). No bursts and no blocking: frequent `analogRead()` calls disturb the ESP8266 Wi-Fi. 23 ms is not a multiple of the 16.7/20 ms mains period, so the reads sweep the whole cycle; simulated error within 3 % with 1 ms timer jitter. `GET /api/status` gets a `load` section (`sensed`, `amps`, `va` at 120 V, `wh` since boot) and the web page shows it under the timer. Nominal scale (±5 %), to be checked against a clamp meter. The current also feeds the compressor guard: stall trip above 14 A for 4 s (U4 clips at ±20 A, so a locked rotor reads about 15-19 A; the inrush is over well before 4 s), overload above 12 A for 60 s, welded-contact alarm (current with the relay open), and automatic OFF commands wait up to 15 min for the compressor to stop so the contact opens with no current. v3.1 boards (no U4) keep reading 0 A and behave as in 1.5.0.

## [firmware 1.5.0] — 2026-12-09

### Added
- **Compressor guard** (`lib/guard`, shared with the v5 firmware; native tests): every command goes through it. 5 min minimum off time, 5 min delay after boot or a mains cut, 2 min minimum on time for automatic commands, at most 6 starts per hour. A start is delayed, not lost.
- Mains-loss detection on GPIO14 (v3.2 boards): relay released within 40 ms from a 10 ms timer interrupt, independent of the main loop. On v3.1 boards the sensor stays "absent" and the rest of the guard still applies.
- `GET /api/status`: `relay.intent`, `relay.hold`, `relay.alarms`, `relay.operations` and a `mains` section. The web page shows why the relay is waiting.

### Changed
- Cyclic routine: each phase is at least 5 min (it was 5 s).
- GPIO14 uses the internal pull-up, so on v3.1 boards (no R12) a floating pin cannot fake mains pulses. The loss check reads the last-edge time once, so an edge arriving during the check cannot cause a false mains loss.
- `relay.on` is the contact state; the requested state is `relay.intent`.

## [firmware 1.4.1] — 2026-11-29

### Changed
- Shared ESP-NOW library synced with LoadPilot 0.3.1: SHA-256 table in flash (256 B less RAM). Same protocol and behaviour; installing it is optional.

## [firmware 1.4.0] — 2026-11-29

### Added
- **ESP-NOW link with a LoadPilot master**: on/off, cyclic routine and "on for a time" commands, and status, with or without a router. Packets are authenticated with the admin password (HMAC-SHA256 with one-time nonces, so recorded packets cannot be replayed), and a command repeated after a lost reply is not run twice. Pairing is automatic by host name, name or IP; the relay looks for the master on every channel when it stops hearing it. Protocol shared with LoadPilot in `firmware/lib/lplink/` (a checked copy).
- **Firmware updates from LoadPilot over ESP-NOW**, installed only if size, SHA-256, ESP8266 image header and the `SMARTRELE-FW:esp12f:<version>` mark match; otherwise the image is discarded.
- Short press on SW1 (1–3 s): access point open for 10 minutes.
- `GET /api/status`: `espnow` section and `wifi.retrying` / `wifi.channel`. The web page says when LoadPilot controls the relay.
- `pio test -e native`: tests of the shared protocol copy (including that it was not edited here).

### Changed
- Without the network for a minute, the station stops searching in a loop (it would deafen ESP-NOW): it listens on the router's channel once a minute and does a full attempt every 10 minutes.
- The access point opens only when nobody manages the relay (no network configured, or no network and no master heard for 5 minutes), and always on the current channel.
- Modem sleep stays off (ESP-NOW hears nothing while the modem sleeps).

## [enclosure] — 2026-11-15

### Fixed
- **Engraved labels were not printable** (reported by the print shop). Arial Bold at 1.7–2.6 mm left 0.1–0.2 mm of material between letters and inside them, below one extrusion line of a 0.4 mm nozzle, so the slicer drops it and the letters merge. All labels now use Verdana Bold (designed for small sizes) at 3.2–7 mm, kerned pairs are pushed apart to 0.85 mm, the "@" is drawn from primitives, and the generator checks every label (≥ 0.85 mm between letters, ≥ 0.45 mm inside them, strokes ≥ 0.45 mm, 0.55 mm on bed faces) and refuses to build otherwise. "OUT" moved one row up with a leader to its cable, and the rating is in capitals. Details in [`enclosure/README.md`](enclosure/README.md#labels-engraved-0506-mm-deep).
- **0.2 mm wall around the lid screw heads** (reported by the print shop, minimum 0.44 mm). The Ø6.2 mm head recess sat inside the Ø6.6 mm corner lobe; the lobe cannot grow because it is already 0.64 mm from the PCB corners. The recess is removed: the heads sit on the lobes (screws now M3×12). Both parts were then checked layer by layer: no wall or rib under 0.44 mm.

## [v3.1] — 2026-10-08

### Changed
- **Board cut-out under the ESP-12F antenna** (7.6 × 18.7 mm, top-right corner, 1 mm radii). The Espressif hardware design guidelines recommend placing the module's PCB antenna outside the base board or, failing that, cutting the board away below it. With FR-4 underneath, the extra dielectric (εr ≈ 4.4) lowers the antenna's resonant frequency and adds loss; the copper keep-out alone did not avoid that. The cut-out edge is 0.2 mm inside the antenna area so that the GPIO0 trace under the module keeps 0.475 mm to the edge (rule: 0.4 mm). Circuit, placement and routing are unchanged; the module is still held by its 22 pads.
- **Revision v3.1** on the silkscreen and in the schematic title block.

### Added
- **MPN and Manufacturer fields** on every part (taken from the JLCPCB/LCSC records of the existing LCSC codes), copied to the footprints so the schematic and the PCB have no field differences. Stock checked at JLCPCB on 2026-10-08: every part available (F1: 82, K1: 192).
- **3D models for C7, C8 and J3**, so the board STEP and the enclosure fit check include every part.
- **`verification/pcb/`**: configuration for the kicad-verify gate (pinout from the datasheets, mounting holes, design intent).

### Fixed
- **K1 rotation in the CPL: 270° → 180°.** JLCPCB places the part with the EasyEDA footprint of C113250, which at 0° has the coil pins (1, 8) on the left and the contacts 20/25 mm to the right. On this board the coil is on the right (low-voltage side) and the contacts on the left, so the part must be turned 180°. The KiCad footprint and 3D model were already correct: the G5RL hole pattern only fits one way.
- **F1 symbol on the 1.27 mm schematic grid** (it was 0.508 mm off, together with its two wires and labels), which removes the off-grid ERC warnings.
- **MH1/MH2 marked as board-only footprints**, so the parity check does not report them as extra footprints.

## [firmware 1.0.0] — 2026-10-04

### Added
- **First firmware for the board** in [`firmware/`](firmware/) (PlatformIO, Arduino core for ESP8266). The relay is controlled over Wi-Fi only: manual on/off, state-change timer, cyclic ON/OFF routine and up to 16 weekly schedules (NTP + POSIX time zone). Web interface, JSON REST API with Digest authentication, setup access point with captive portal, mDNS and OTA updates (ArduinoOTA and browser upload).
- **Hardware-aware defaults**: GPIO5 is driven low before anything else runs, the relay state is only written to flash when it changes (never during the cyclic routine), and each routine phase is at least 5 s.

## [v3] — 2026-10-03

### Changed
- **Omron G5RL-1A-E-HR DC5 relay** (SPST-NO, 16 A / 250 VAC, LCSC C113250) instead of the SRD-05VDC-SL-C. It uses the `Relay_SPST_Omron_G2RL-1A-E` footprint, which has the same 6-hole Ø1.3 mm pattern given in the G5RL-1A-E datasheet. As an "-E" high-capacity model, each contact comes out on two pins and the manufacturer requires both to be used; on the board each pair is joined by the power trace.
- **Coil and contacts 20 mm apart** (8 mm internal distance, reinforced insulation). The clearance exception required by the SRD relay is gone.
- **66.5 × 49 mm board** to fit the 29 × 12.7 mm relay.
- **J3 powered at 5 V** (pin 1 = GND, pin 2 = 5 V). Injecting 3.3 V into the AMS1117 output forward-biased its internal output→input diode and loaded the 5 V rail. Besides, the 3.3 V pin of a typical USB-serial adapter cannot supply the ESP8266 current peaks. The +3V3 branch to J3, which split the GND plane under the module, was removed.
- **Load current up to 10 A**: L_IN and L_OUT duplicated on both sides (2 × 2.5 mm). Per IPC-2221 (35 µm, external layer) they carry about 12 A with a 20 °C rise.
- **Mains copper moved away from the edge**: F1 and RV1 shifted by 2 mm and N and L_F re-routed. The minimum distance to the edge went from 1.3 to 2.0 mm.
- **Silkscreen and schematic labels in English** ("DANGER: 110 VAC", section titles, LED values). Schematic title block updated to revision v3.

### Added
- **C7 and C8 (100 nF)** on EN and RST: together with R1/R2 they form a ~1 ms RC delay at start-up, as recommended by Espressif.
- **C9 (10 µF X5R 0603, C19702)** next to the ESP-12F VCC pin, in parallel with C5 (100 nF), to cover the transmit current peaks.
- PDF datasheet and user guide, and a 3D-printable enclosure.

### Fixed
- **K1 design rule removed.** It reduced the clearance to 2 mm for any object inside the K1 courtyard and, being the last matching rule, overrode the 4 mm mains/low-voltage rule in that area.
- **Net-(D3-A) trace moved out of the MH1 washer area.** It ran 0.35 mm from the hole, under the hardware. No signal trace or pad now enters a Ø5 mm circle around MH1/MH2.
- **L_IN widened to 2.5 mm** (previously 2.0 mm), matching L_OUT.
- **Assembly attributes**: K1 and J3 marked as THT and C7/C8 as SMD, so they are exported correctly to the CPL.

## [v2] — 2026-09-30

### Changed
- **Board size reduced from 66 × 66 mm to 66.5 × 44 mm** (−33 % area), with all components on the top side.
- **New layout**: supply and ESP-12F in the top strip (antenna at the edge), mains zone at the bottom left and low voltage at the bottom right.
- **110 VAC nominal voltage** (07D221K varistor).
- **J3 as a 2×3 header**, 2.54 mm pitch (previously 1×6): half the size and ~10 mm away from the antenna.
- Board nets synchronized with the schematic. The MAINS and PWR net classes were extended to the new names.
- GND planes on both sides, only in the low-voltage zone and geometrically ≥ 4.5 mm away from mains copper.

### Manufacturing
- **Full assembly at JLCPCB**, including the THT parts: J1 (KANGNEX WJ500V-5.08-3P, C72334) and J3 (C65114).
- **F1 replaced with a Reomax MTS0500A** (T500mA 250 V, C2762401), because the Littelfuse 39505000440 was out of stock; same footprint.
- **CPL using the pad center** (JLCPCB convention). U2 and K1 previously used the body center and were offset by 3.8 and 1.4 mm.
- **Adjusted drill sizes**: J1 from Ø1.3 to Ø1.5 mm and RV1 from Ø0.6 to Ø1.0 mm, according to the manufacturers' lead dimensions. Copper pads are unchanged.
- STEP models for SW1/SW2, F1 and K1 in `3dmodels/`, referenced through `${KIPRJMOD}`.

### Fixed
- Silkscreen: 19 reference designators and the version text were repositioned; they overlapped, sat next to the wrong component or fell outside the board edge.

## [v1] — 2026-09-25

- Initial design: ESP-12F Wi-Fi relay module with HLK-PM01 supply, SRD-05VDC-SL-C relay and custom mains/low-voltage isolation rules.

[v3]: https://github.com/techmiguel/smartRele/releases/tag/v3
[v2]: https://github.com/techmiguel/smartRele/tree/v2
[v1]: https://github.com/techmiguel/smartRele/tree/v1
