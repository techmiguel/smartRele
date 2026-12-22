# rele-esp12f · 230 VAC variant (design only)

The v3.2 board in the repository root, adapted to **230 VAC 50 Hz** mains (220–240 VAC, designed for 253 V = 230 V + 10 %). It is a separate KiCad 10 project, so the 110–120 VAC design stays untouched.

> [!IMPORTANT]
> **Design only.** This variant has not been ordered, assembled or tested, and it is **not certified**. The clearances below are checked against public copies of the insulation tables, not against a test laboratory's assessment. The open points at the end of this page come before any order.

Schematic: [`schematic.pdf`](schematic.pdf). Firmware: the same as the 120 V board. Set the mains voltage to 230 V on the settings page (firmware 1.6.4 or later) so that the power shown is right; the mains-loss window already covers 50 Hz.

## What changes from v3.2 (110–120 VAC)

| Block | v3.2 (120 V) | 230 V variant | Why |
|---|---|---|---|
| RV1 varistor | 07D221K | **07D471K** (LCSC C28756, same 7 mm disc and 5 mm pitch) | 300 VAC continuous ≥ 253 V |
| Mains-loss sensor feed | R10 + R11, 2 × 47 kΩ 2512 | **R10 + R11 + R16**, 3 × 47 kΩ 2512 (same part, C95455) | Keeps each resistor well inside its 200 V rating and the U3 LED current at least as high as on the 120 V board |
| Top band | U3, D4, C11, R12 | Same parts moved right (U3 by 3.57 mm) to make room for R16 | — |
| Mains ↔ low voltage | 4 mm clearance; pours 4.5 mm | **5 mm clearance and 5 mm creepage** rules; pours **5.5 mm** | Reinforced insulation at 250 V (see below) |
| Line ↔ neutral | 2 mm rule | **2.5 mm rule**; J1 pads Ø2.54 mm (were Ø2.6 mm); N track on B.Cu turned away from PS1 pin 1; C10 moved 0.1 mm | Basic creepage at 250 V |
| U4 pad 11 (GND) | Thermal spokes from the pour | Short track and via to GND | With the pour 5.5 mm from mains, the zone reached it with one spoke only |
| Silkscreen | `DANGER: 110 VAC`, `v3.2` | `DANGER: 230 VAC`, `v3.2-230V` | — |
| Load | 10 A (1.2 kW) | 10 A (2.3 kW) | Same track limit |

Unchanged: HLK-PM01, G5RL-1A-E-HR, F1 (T1A 250 V), C10 (X2 310 VAC), J1, U3, U4, the board outline, the slots and the enclosure.

## Components at 230 V

| Part | Check at 230 V (253 V worst case) | Source |
|---|---|---|
| RV1 07D471K | Maximum continuous 300 VAC; varistor voltage 423–517 V; clamping 775 V; 1.2 kA peak | [JLCPCB part page C28756](https://jlcpcb.com/partdetail/29508-07D471K/C28756) |
| R10, R11, R16 (47 kΩ 2512, 1 W) | 141 kΩ in total. At 253 V: 84 Vrms (119 V peak) and 151 mW per resistor, against 200 V and 1 W. On the varistor's 775 V clamp, 258 V each, against the 400 V overload rating that 2512 parts of this class usually have (not shown on the LCSC page) | [LCSC C95455](https://www.lcsc.com/product-detail/C95455.html) (UNI-ROYAL 25121WF4702T4E: 47 kΩ, 1 W, 200 V) |
| U3 EL817S1(C) | LED current 1.47 mA RMS at 207 V and 1.79 mA at 253 V; the 120 V board runs at 1.15–1.40 mA over 108–132 V, so the firmware's pulse detection keeps its margin. Rank C: CTR 200–400 % at 5 mA. Input–output isolation 5000 Vrms. The datasheet gives no CTR at 1–2 mA, so the low-current margin is not confirmed from it | [Everlight EL817 datasheet](https://www.mouser.com/datasheet/2/143/EL817M_EL817S-1165962.pdf) |
| C10 + R13 snubber | 100 nF at 50 Hz is 31.8 kΩ: 7.2 mA at 230 V and 8.0 mA at 253 V, 6 mW in R13. C10 is rated X2 310 VAC | BOM (KNSCHA MPX, C489100) |
| PS1 HLK-PM01 | Input 90–264 VAC. Input–output insulation **2500 VAC**. See the open points | [Hi-Link HLK-PM01 datasheet](https://cdn.hackaday.io/files/1813827760247488/Datasheet-HLK-PM01.pdf) |
| K1 G5RL-1A-E-HR | 16 A at 250 VAC; coil–contacts reinforced, 8 mm clearance and creepage, 6000 VAC for 1 min, 10 kV impulse; VDE (EN 61810-1) with 250 V rated insulation voltage, overvoltage category III, pollution degree 3 | [Omron G5RL datasheet, K132-E1-10](https://static.rapidonline.com/pdf/05-6570_v1.pdf), pages 2, 3 and 6 |
| U4 ACS724KMA | Reinforced isolation working voltage 565 Vrms; 4800 Vrms dielectric test; primary to signal leads 8.2 mm creepage and 7.5 mm clearance | [Allegro ACS724 datasheet](https://datasheet.chipsmall.com/ACS724KMATR-20AB-T/563544.pdf), page 3 |
| F1 MTS T1A | 250 V, 35 A breaking capacity at 250 VAC | BOM and `verification/pcb/design_intent.md` of the 120 V board |
| J1 terminal block | Kangnex WJ500V-5.08-3P: 250 V, 18 A | [LCSC C72334](https://lcsc.com/product-detail/Terminal-Blocks_WJ500V-5-08-3P_C72334.html) |

## Insulation targets

Working voltage 250 V (230 V systems), overvoltage category II (mains transient 2500 V), pollution degree 2 inside the enclosure, material group III (JLCPCB does not state the CTI of its FR-4, so the worst group is assumed).

| Barrier | Kind | Creepage | Clearance | Rule used |
|---|---|---|---|---|
| Mains ↔ low voltage | Reinforced | 2 × 2.5 mm = **5.0 mm** | 3.0 mm (IEC 60664-1 Table F.2, one step above 2500 V); 4.0 mm in the older IEC 60950-1 Table 2K | 5 mm clearance and 5 mm creepage; pours 5.5 mm |
| Line ↔ neutral | Functional | 2.5 mm (basic value) | 1.5 mm | 2.5 mm |

Where the figures come from: the creepage row for 250 V (pollution degree 2: 1.25 / 1.8 / 2.5 mm for material groups I / II / III; the PDF text of that table is garbled, and these values match IEC 60664-1 Table F.4 as usually quoted) and the rule that reinforced creepage is twice the basic value are in ECMA-287 Table 3.10 and clause 3.6.3.2, which reproduces the IEC 60950-1 tables ([ECMA-287, 2nd edition](https://www.ecma-international.org/wp-content/uploads/ECMA-287_2nd_edition_december_2002.pdf)). The same table gives 4.0 mm reinforced clearance for a 2500 V withstand (Table 3.9). The IEC 60664-1 values (Table F.2: 1.5 mm basic at 2500 V, reinforced one step up; Table F.4: reinforced creepage twice the basic value) are as quoted in [TI's isolation seminar, SLUP421](https://www.ti.com/lit/pdf/SLUP421). IEC 62368-1, which replaced IEC 60950-1, uses the same creepage table (Table 17); it is not public and was **not** read line by line for this design. The 5 mm rule satisfies every one of these figures.

Line ↔ neutral is functional insulation: IEC 62368-1 also accepts less than the table value if a short-circuit fault test passes. The layout meets the table value anyway.

## Measured distances

Copper geometry exported with KiCad 10.0.9 (all zones refilled, outlines approximated to 2 µm) and measured with Shapely on both layers; values truncated to 0.01 mm. Board edge distances are to the centre of the 0.05 mm Edge.Cuts line.

| Pair | 230 V variant | 120 V v3.2 | Where |
|---|---|---|---|
| Mains copper ↔ low-voltage pours | **5.50 mm** | 4.50 mm | L_IN track ↔ GND pour, F.Cu and B.Cu |
| Mains copper ↔ low-voltage tracks and pads | **5.54 mm** (F.Cu), 7.55 mm (B.Cu) | 5.77 mm | 230 V: U3 pin 2 (N) ↔ PS1 pin 3 (GND). 120 V: U4 primary copper ↔ U4 pin 10 (+5V) |
| Mains copper ↔ unconnected U4 pin 9 | 5.77 mm | 5.77 mm | U4 primary copper |
| Across U3 (mains pads ↔ low-voltage pads) | 7.53 mm | 7.53 mm | Footprint |
| Line ↔ neutral | **2.49 mm** (KiCad's exact check of the 2.5 mm rule passes) | 2.33 mm | L_F ↔ SNUB (R13/C10 side, at N potential); J1 pads 2.54 mm; L_F ↔ N 3.00 mm |
| Relay input ↔ output (open contact) | 2.12 mm clearance; creepage ≥ 3 mm (slots, DRC creepage rule) | Same | L_IN primary copper ↔ L_OUT track |
| OPTO_A ↔ N (≤ 1.2 V) | 0.75 mm | 0.76 mm | U3 pins 1–2 |
| L_LINE ↔ L_IN (U4 primary, a few mV) | 0.20 mm | 0.20 mm | U4 pins 4–5 |
| Mains copper ↔ board edge and slots | 0.50 mm | 0.50 mm | U4 primary copper at the bottom edge (DRC minimum) |

The mains ↔ low-voltage creepage equals the clearance here, because no slot or cut-out lies between the two sides; the KiCad creepage rule at 5 mm passes.

## Verification

KiCad 10.0.9 (`kicad/kicad:10.0` image) and kicad-verify 0.8.0:

| Check | Errors | Warnings | Notes |
|---|:-:|:-:|---|
| ERC | **0** | 7 | Embedded symbols that differ from the KiCad 10 library, as on the 120 V board |
| DRC with schematic parity | **0** | 32 | 23 footprints modified from the library, 9 silkscreen items clipped by the edge, as on the 120 V board |
| Schematic ↔ PCB parity | **0** | 0 | |
| Unconnected pads | **0** | — | |
| kicad-verify `fab` gate | **PASS** | — | 34 requirements verified, 0 failed; both isolation barriers met on both layers |

```bash
kicad-cli sch erc --severity-all eu-230v/rele-esp12f-230v.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones eu-230v/rele-esp12f-230v.kicad_pcb
kicadverify verify eu-230v --gate fab
```

Production files are regenerated with the commands of the root README, with `eu-230v/fabrication/gerbers/` as the output folder and `eu-230v/rele-esp12f-230v.kicad_pcb` as the board. BOM and CPL are the 120 V ones with the changed rows (RV1, R16 added, R11, R12, D4, U3, C11 and C10 moved); CPL rotations follow the root README's rule (KiCad rotation, except K1).

## Open points before an order

- **HLK-PM01 insulation.** Its datasheet gives 2500 VAC input–output, while reinforced insulation for 230 V mains is normally tested at 3000 VAC. The module is the weak link of the mains ↔ low-voltage barrier at 230 V; a supply module with EN 62368-1 certification and 3000 VAC (or more) input–output would close it. Not changed here, since another module means a different footprint; the separate version in [`eu-230v-irm03/`](../eu-230v-irm03/) uses a Mean Well IRM-03-5 instead.
- **Input fuse.** The HLK-PM01 datasheet copy cited above recommends a 0.5 A fuse; the board uses the T1A that the 120 V design notes attribute to Hi-Link. Check against Hi-Link's current datasheet.
- **Resistor overload rating.** The surge share per resistor (258 V on a 775 V clamp) assumes the usual 400 V overload rating of a 200 V 2512 part; the LCSC page does not show it.
- **CTR at low current.** U3 runs at 1.5–1.8 mA RMS; the EL817 datasheet only characterises CTR at 5 mA.
- **Edge path between the two sides.** U3 pin 1 is 1.57 mm from the top edge and the B.Cu GND pour starts 1.17 mm from it, so the surface path around the board edge is 4.34 mm, under the 5 mm reinforced creepage. DRC measures within one layer and does not see it. Fixed in [`eu-230v-irm03/`](../eu-230v-irm03/README.md#edge-path-between-the-two-sides) by pulling the pour back; not changed here.
- **Not built.** Bring-up, the compressor test and the thermal test of the root README apply unchanged.
- **Not certified.** What CE marking would involve (directives, candidate standards, tests, documentation) and where this design falls short is in [`COMPLIANCE.md`](COMPLIANCE.md).
- **No renders** in this folder: the KiCad image used for the checks lacks the library 3D models.
