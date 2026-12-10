# Design intent

Read by the independent reviewer. Facts the schematic cannot show; keep it short.

- Purpose of the board: single-channel Wi-Fi relay (ESP-12F) that switches a mains load; since v3.2 sized for a refrigerator compressor (U3 mains-loss sensor feeds the firmware compressor guard).
- Supply input (voltage range, source, max current): 110–120 VAC 50/60 Hz mains on J1 (N, L_IN). On-board HLK-PM01 gives 5 V / 0.6 A max; AMS1117 gives 3.3 V for the ESP-12F. F1 (T500 mA) protects only the supply branch.
- Loads and their currents (motors, relays, LEDs, radios): K1 contacts switch up to 10 A resistive at 120 VAC (L_IN → L_OUT); K1 coil 5 V / ~80 mA; ESP-12F peaks ~400 mA during RF calibration; two indicator LEDs at a few mA.
- External connectors and what plugs into them: J1 = mains terminal block (N, switched OUT, L in). J3 = 2×3 programming header for a USB-serial adapter (5 V, GND, TX, RX, GPIO0, RST), used only with mains disconnected.
- Environment (temperature, humidity, mains, battery, enclosure): indoor, inside a 3D-printed insulating enclosure (enclosure/). No battery.
- Target fab/assembly house and process: JLCPCB, 2 layers 1.6 mm, full assembly on both sides: top SMD + THT (wave/selective solder), bottom 5 SMD parts of the v3.2 mains sensor. Supplier codes are LCSC numbers.
- Decisions that look wrong but are intentional: the items below (cut-out, footprint edits, custom clearance rules, mains sensor on the bottom side).
  - The board has a 7.6 × 18.7 mm cut-out in the top-right corner: the ESP-12F antenna overhangs it on purpose (Espressif guideline: no base-board FR-4 or copper under the PCB antenna).
  - Footprints differ from the KiCad library on purpose: J1 drill Ø1.5 mm and RV1 drill Ø1.0 mm (actual lead sizes), custom 3D models for F1, SW1/SW2 and K1. K1 uses the G2RL-1A-E footprint, whose hole pattern equals the G5RL-1A-E datasheet.
  - Mains ↔ low-voltage clearance is a 4 mm custom DRC rule (rele-esp12f.kicad_dru); GND pours are clipped by a polygon away from mains copper.
  - v3.2 mains sensor (U3, R10, R11, D4, R12) sits on the bottom side because the top side has no room for it with the 4 mm / 2 mm rules. A custom rule allows 0.5 mm between /OPTO_A and /N only: U3 pins 1-2 are 0.76 mm apart by package, and the LED plus D4 clamp that pair to <= 1.2 V.
  - v3.2 load snubber (N - R13 - SNUB - C10 - L_OUT): C10 (X2 film) is THT because JLCPCB stocks no SMD X2 capacitor; R13 and C10 sit on the top side next to the N track, L_OUT runs along y 138.5. The board grew 5 mm (66.5 x 54 mm); J1 moved with the bottom edge. Across the load, not the contact: no leakage to the load with the relay off.
  - C11 (10 nF) on MAINS_SENSE filters switching spikes; tau 100 us with R12, far below the mains pulse width.
  - v3.2 load current sensor U4 (ACS724, bottom under K1): primary in series with L (J1 L = /L_LINE -> U4 -> /L_IN -> K1). A custom rule allows 0.2 mm between /L_LINE and /L_IN only: both ends of the 0.85 mOhm primary, a few mV apart. Isolation primary-signal is inside the package (8.2 mm). Pins 9/16 left open per datasheet.
  - v3.2 isolation slots: three 1 mm routed slots on Edge.Cuts around the J1 OUT pin and between the K1 contact columns; a creepage rule requires >= 3 mm between /L_IN and /L_OUT. Silkscreen of J1 and K1 crossing the slots is clipped by the fab (silk_edge_clearance warnings).
  - Low-voltage pours keep 4.5 mm from mains (custom rule), 0.5 mm more than tracks, so etching tolerance never eats into the 4 mm.
  - No fiducials and no test points: coarse-pitch parts only (finest pad 0.6 mm); JLCPCB aligns on pads. Bring-up is done on the J3 pins.
  - J3 carries 5 V (not 3.3 V) so the adapter supplies the ESP-12F through the LDO.
  - U2 pins 9–14 (internal SPI flash) are left unconnected on purpose.
