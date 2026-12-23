# rele-esp12f · 230 VAC variant with a Mean Well IRM-03-5 supply (design only)

The 230 VAC 50 Hz variant of [`eu-230v/`](../eu-230v/) with its Hi-Link HLK-PM01 supply replaced by a **Mean Well IRM-03-5**, a module certified to EN 62368-1. It is a separate KiCad 10 project; `eu-230v/` keeps the HLK-PM01 and is unchanged.

> [!IMPORTANT]
> **Design only.** This version has not been ordered, assembled or tested, and it is **not certified**. The module's certificate covers the module, not this board. The open points at the end of this page come before any order.

Schematic: [`schematic.pdf`](schematic.pdf). Firmware: the same as the 120 V board; set the mains voltage to 230 V on the settings page (firmware 1.6.4 or later). Everything that this page does not mention is as in [`eu-230v/README.md`](../eu-230v/README.md), including the CE marking checklist [`eu-230v/COMPLIANCE.md`](../eu-230v/COMPLIANCE.md), whose HLK-PM01 point this version addresses.

## Why the supply changes

The HLK-PM01 datasheet cites EN 60950, which was withdrawn in 2020, gives 2500 VAC input–output (the LCSC listing says 3 kV), and names no certification body. The IRM-03-5 has the same output (5 V, 600 mA, 3 W) and:

| | HLK-PM01 (`eu-230v/`) | IRM-03-5 (this version) |
|---|---|---|
| Safety standards | EN 60950 in the datasheet copy | IEC/UL 62368-1, TÜV BS EN/EN 62368-1, EN 60335-1, EN 61558-1/-2-16 |
| Certificate | none named | TÜV Rheinland R 50442523, type approval for IRM-03-XY to EN 62368-1:2014+A11, issued 2019-07-23, shown as valid on Certipedia (read 2026-12-21) |
| Input–output isolation | 2500 VAC (datasheet copy) | 4.2 kVAC (specification 2025-08-08; 3 kVAC in the 2022 edition) |
| Input range | 90–264 VAC | 85–305 VAC, OVC II up to 2000 m |
| External parts asked for | 0.5 A fuse (datasheet copy), 100–220 µF output capacitor | none |
| Body | 34 × 20 × 15 mm | 37 × 24 × 15 mm |
| LCSC / price | C209903, from 1.77 USD | C6969425 (JLCPCB extended part), from 3.94 USD |

Sources: [IRM-03 specification](https://www.meanwell.com/Upload/PDF/IRM-03/IRM-03-SPEC.PDF) (file dated 2025-08-08; the [2022 edition](https://static.rapidonline.com/pdf/05-0926_v1.pdf) gives 3 kVAC), [Mean Well UK declaration of conformity for the IRM-03](https://www.mouser.com/catalog/additional/MEAN_WELL_IRM_03_UK_dec.pdf) (certificate number), [LCSC C6969425](https://www.lcsc.com/product-detail/C6969425.html) and [LCSC C209903](https://www.lcsc.com/product-detail/C209903.html) (prices and stock read on 2026-12-21), [HLK-PM01 datasheet copy](https://cdn.hackaday.io/files/1813827760247488/Datasheet-HLK-PM01.pdf). The certificate was looked up on [TÜV Rheinland Certipedia](https://www.certipedia.com/certificates/50442523): holder MEAN WELL Enterprises, "built-in switching power supply", models IRM-03-XY, valid. It cites the 2014 edition of EN 62368-1, whose date of withdrawal was extended to 2026-01-07 ([TÜV SÜD notice](https://www.tuvsud.com/zh-tw/press-and-media/2024/may/en-62368-1-2014-or-en-62368-1-2014-a11-2017-extends-standard-validity-to-2026-01-07)); the CB report to the current edition is part of the request to Mean Well below.

Also considered: the Mornsun LD03-23B05R2 (4 kVAC, but it needs a 1 A fuse, a 12 Ω 3 W wire-wound resistor and an output capacitor, and its datasheet names no certification body) and the Mean Well IRM-02-5 (2 W, 400 mA, short of the ~0.5 A peak budget). No certified module with the HLK-PM01 pinout and size was found.

## What changes from `eu-230v/`

| Item | `eu-230v/` | This version | Why |
|---|---|---|---|
| PS1 | HLK-PM01, Hi-Link footprint, origin (104.4, 109.5) | **IRM-03-5**, KiCad `Converter_ACDC_MeanWell_IRM-03-xx_THT` turned 90°, origin (103.67, 121.78): AC pins at the bottom left, outputs at the top right | Certified supply |
| PS1 pads | — | All drills 1.0 mm (pins 0.6 ± 0.1 mm); pads 1 and 3 Ø1.8 mm, pads 14 and 16 Ø1.6 mm, pad 5 Ø1.4 mm; pin 5 (NC) treated as mains (netclass MAINS) | Keeps the +Vo pad 5 mm from the top-band mains pads, and low-voltage copper 5 mm from pin 5 |
| U3, D4 | — | Moved up 1.0 mm (pads 0.59 mm from the edge line's centre) | Same |
| RV1, F1, C10, R13 | — | Moved down 1.4, 1.0, 1.35 and 0.53 mm | Room for the 24 mm module body; C10 and R13 keep 2.5 mm from line copper |
| C1 | 220 µF 16 V, Ø6.3 mm (Nippon Chemi-Con EKYA160ETD221MF11D, C2972622) | **220 µF 10 V, Ø5 mm** (Rubycon 10YXJ220M5X11, C428687, 4000 h at 105 °C), pad 1 at (130.0, 127.99) | Only 5.5 mm are left between PS1 and K1, and it must stay 5 mm from PS1 pin 5. 10 V is twice the rail voltage; see the C1 check below |
| Routing | — | L_F trunk at x = 113.2 mm; the N link from PS1 pin 3 to RV1 on B.Cu; N from its via to D4 at 0.3 mm width; +5V from PS1 pin 16 down to C1 | New pin positions |
| C3, +5V | — | C3 at (138.0, 129.9), turned to 0°; +5V from PS1 pin 16 runs down at x = 127.9 mm to C1, then on B.Cu to the old trunk and through a via to U1; three GND vias removed and two added | Keeps the +5V copper 5 mm from PS1 pin 5 |
| Silkscreen | `v3.2-230V` | `v3.2-230V-IRM` | — |
| F1 | T1A 250 V | Unchanged | The IRM-03 has no internal fuse (its block diagram starts with the EMI filter), so the board's fuse is needed; see the fuse check below |
| B.Cu GND pour | Reaches 1.2 mm from the top edge, under U3 pins 1–2 and next to D4 | **Starts at y = 98.6 mm between x = 128 and 137 mm** (5.6 mm from the top edge) | The surface path from U3 pin 1 (0.57 mm from the edge) around the board edge to the bottom-side pour was 3.34 mm, under the 5 mm reinforced creepage; see the edge path below |
| U3 | EL817S1(C)(TU)-F (C2912100) | **EL817S1(C)(TU)-FV** (Everlight, LCSC C470884) | U3 bridges the reinforced mains ↔ low-voltage barrier. The `V` suffix is Everlight's VDE-approved option (approval No. 132249 in the EL817 datasheet, which does not name the standard); lead form S1, CTR rank C, tape TU and lead frame (`F`) are the same, so the footprint, the layout and the Gerbers do not change |

Unchanged: the board outline, slots and mounting holes, all design rules, RV1 07D471K, the mains-sense resistors, K1, U4, J1 and the firmware.

## Components at 230 V

As in [`eu-230v/README.md`](../eu-230v/README.md#components-at-230-v), with these rows changed:

| Part | Check at 230 V (253 V worst case) | Source |
|---|---|---|
| PS1 IRM-03-5 | Input 85–305 VAC; I/P–O/P 4.2 kVAC; Class II; leakage < 0.25 mA at 277 VAC; inrush 20 A typical at 230 VAC (cold start); 600 mA against the ~0.5 A peak budget (K1 coil 80 mA, ESP-12F ~400 mA during RF calibration) | IRM-03 specification 2025-08-08 |
| C1 10YXJ220M5X11 | 220 µF 10 V on the 5 V rail; ESR 400 mΩ and 250 mA ripple at 100 kHz; 4000 h at 105 °C, about 90 000 h (10 years) at 60 °C with the usual doubling every 10 °C | [LCSC C428687](https://www.lcsc.com/product-detail/C428687.html) |

## Insulation targets

Working voltage 250 V (230 V systems), overvoltage category II (mains transient 2500 V), pollution degree 2 inside the enclosure, material group III (JLCPCB does not state the CTI of its FR-4, so the worst group is assumed).

| Barrier | Kind | Creepage | Clearance | Rule used |
|---|---|---|---|---|
| Mains ↔ low voltage | Reinforced | 2 × 2.5 mm = **5.0 mm** | 3.0 mm (IEC 60664-1 Table F.2, one step above 2500 V); 4.0 mm in the older IEC 60950-1 Table 2K | 5 mm clearance and 5 mm creepage; pours 5.5 mm |
| Line ↔ neutral | Functional | 2.5 mm (basic value) | 1.5 mm | 2.5 mm |

Where the figures come from: the creepage row for 250 V (pollution degree 2: 1.25 / 1.8 / 2.5 mm for material groups I / II / III; the PDF text of that table is garbled, and these values match IEC 60664-1 Table F.4 as usually quoted) and the rule that reinforced creepage is twice the basic value are in ECMA-287 Table 3.10 and clause 3.6.3.2, which reproduces the IEC 60950-1 tables ([ECMA-287, 2nd edition](https://www.ecma-international.org/wp-content/uploads/ECMA-287_2nd_edition_december_2002.pdf)). The same table gives 4.0 mm reinforced clearance for a 2500 V withstand (Table 3.9). The IEC 60664-1 values (Table F.2: 1.5 mm basic at 2500 V, reinforced one step up; Table F.4: reinforced creepage twice the basic value) are as quoted in [TI's isolation seminar, SLUP421](https://www.ti.com/lit/pdf/SLUP421). IEC 62368-1, which replaced IEC 60950-1, uses the same creepage table (Table 17); it is not public and was **not** read line by line for this design. The 5 mm rule satisfies every one of these figures.

Line ↔ neutral is functional insulation: IEC 62368-1 also accepts less than the table value if a short-circuit fault test passes. The layout meets the table value anyway.

## Measured distances

Copper geometry exported with KiCad 10.0.9 (all zones refilled, outlines approximated to 2 µm) and measured with Shapely on both layers; values truncated to 0.01 mm.

| Pair | This version | `eu-230v/` | Where |
|---|---|---|---|
| Mains copper ↔ low-voltage pours | **5.50 mm** | 5.50 mm | F.Cu: U3 pin 1 ↔ GND pour. B.Cu: L_IN track ↔ GND pour |
| Mains copper ↔ low-voltage tracks and pads | **5.07 mm** (both layers) | 5.54 mm | PS1 pin 5 ↔ C1 pin 2 (GND); next: F.Cu N track ↔ PS1 pin 16 (+5V) 5.07 mm, U1 pin 1 5.24 mm |
| PS1 pin 14 (GND) ↔ mains | 6.50 mm | — | U3 pin 2 (N) |
| PS1 pin 5 (NC, treated as mains) ↔ low voltage | 5.07 mm to pads and tracks, 5.50 mm to the GND pour | — | C1 pin 2, U1 pin 1, +5V track |
| Mains copper ↔ low-voltage copper on the other side, around the board edge | **7.24 mm** (was 3.34 mm) | 4.34 mm | Bottom edge: L_LINE copper ↔ B.Cu GND pour. Top band: 7.74 mm, U3 pin 1 ↔ B.Cu GND pour (was 3.34 mm; D4 3.98 mm) |
| Mains copper on one side over low-voltage copper on the other | **none** (was 6.1 mm²) | under U3 pins 1–2 | Only the 1.5 mm laminate separated them |
| Line ↔ neutral | **2.54 mm** (J1 pads); 2.54 mm L_OUT ↔ SNUB (R13); 2.55 mm L_F (RV1) ↔ SNUB (R13) | 2.49 mm | KiCad's 2.5 mm rule passes |
| PS1 pin 1 (L) ↔ pin 3 (N) | 3.28 mm | — | Module pins, 5.08 mm pitch |

The other rows of the `eu-230v/` table (relay contacts, U3 across its body, U4, board edge) are unchanged; DRC checks them with the same rules.

### Enclosure

The board outline and mounting holes are those of `eu-230v/`, so the same enclosure is used, but the 37 × 24 mm module is larger than the HLK-PM01. Checked in plan view against the module body (37 × 24 × 15 mm, from Mean Well's drawing) and the courtyards of every part: the lid's top-band hold-down post was 0.43 mm from the module body and now sits between C11 and the ESP-12F, 3.8 mm from it (see [`enclosure/README.md`](../enclosure/README.md)). The module also stands 0.41 mm from the left PCB edge with its top at 23.7 mm, 0.2 mm above the lower edge of the lid skirt; the left skirt is now cut along the module. With both changes the lid and the base have zero interference volume with this board's STEP (KiCad 10.0.9 with the library models, FreeCAD 1.0.2), as with the 120 V and `eu-230v/` boards; the lid stop above PS1 leaves 0.51 mm over the module. Print the 230 VAC base, [`enclosure/stl/enclosure_base_230v.stl`](../enclosure/stl/enclosure_base_230v.stl), whose front reads "220-240 VAC / MAX 10 A", with the common lid.

### Edge path between the two sides

KiCad's DRC and kicad-verify measure clearance and creepage within one copper layer, so they do not see a surface path that starts at top-side mains copper, runs over the board edge (1.6 mm) and ends at bottom-side low-voltage copper. On this board the top band puts mains parts close to the edge: U3 pin 1 (OPTO_A) is 0.57 mm and D4 1.04 mm from it. Until this revision the B.Cu GND pour started 1.2 mm from the same edge, so the path was 0.57 + 1.6 + 1.17 = **3.34 mm**, under the 5.0 mm reinforced creepage that the rest of the layout keeps. The pour now starts 5.6 mm from the edge over the top band, which gives 7.74 mm there; the shortest such path on the board is now 7.24 mm, at the bottom edge next to U4. Measured with Shapely on the copper exported from KiCad 10.0.9, along every outer edge and slot. [`eu-230v/`](../eu-230v/) has the same geometry (4.34 mm, with U3 1 mm lower) and is not changed here.

## Verification

KiCad 10.0.9 (`kicad/kicad:10.0` image) and kicad-verify 0.9.0:

| Check | Errors | Warnings | Notes |
|---|:-:|:-:|---|
| ERC | **0** | 7 | Embedded symbols that differ from the KiCad 10 library (now including IRM-03-5, whose NC pin has its own length), as on `eu-230v/` |
| DRC with schematic parity | **0** | 33 | 22 footprints modified from the library, 11 silkscreen items clipped by the edge or the slots (two more than `eu-230v/`: C10 now reaches the slot by J1) |
| Schematic ↔ PCB parity | **0** | 0 | |
| Unconnected pads | **0** | — | |
| kicad-verify `fab` gate | **PASS** | — | 36 requirements verified; both isolation barriers met within each layer (the edge path between the two sides is measured separately, above). PCB-GNDREF-001, new in 0.9.0, reports the mains nets as lacking a ground return: they are not signal nets, and the gate still passes |

```bash
kicad-cli sch erc --severity-all eu-230v-irm03/rele-esp12f-230v-irm03.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones eu-230v-irm03/rele-esp12f-230v-irm03.kicad_pcb
kicadverify verify eu-230v-irm03 --gate fab
```

Production files are regenerated with the commands of the root README, with `eu-230v-irm03/fabrication/gerbers/` as the output folder and `eu-230v-irm03/rele-esp12f-230v-irm03.kicad_pcb` as the board. BOM and CPL are those of `eu-230v/` with PS1 and C1 changed and F1, RV1, C10, R13, U3, D4 and C3 moved; CPL rotations follow the root README's rule (KiCad rotation, except K1), so PS1 is at 90°.

## Checks before an order

### PS1 pin 5

Mean Well's pin table says "others NC" and the 2025 drawing labels the pin NC, but nothing published says whether it is tied to anything inside the module. The layout now treats it as mains: its net is in the MAINS netclass, so the 5 mm and 5.5 mm rules hold around it (5.07 mm to C1 pin 2, 5.50 mm to the pour), whatever Mean Well answers. Mean Well's answer can only relax this.

### Footprint

KiCad's `Converter_ACDC_MeanWell_IRM-03-xx_THT`, compared with the text of the drawing in IRM-03-SPEC 2025-08-08: rows 17.78 mm apart and 3.11 mm from the long sides (24 = 3.11 + 17.78 + 3.11), pin 1 3.26 mm from the end, pins at 0 / 5.08 / 25.4 / 30.48 mm (37 − 2 × 3.26 = 30.48), 2.54 mm grid, pins 0.6 ± 0.1 mm. Drills are 1.0 mm, 0.3 mm over the largest pin (0.9 mm in the merged version left too little room for the plating tolerance). The LCSC listing calls the part DIP-5, which matches five pins. The EasyEDA footprint and JLCPCB's placement viewer could not be opened from here, so PS1's CPL rotation (90°, KiCad's rotation) is to be checked in JLCPCB's preview when the order is placed, as for every THT part.

### Fuse

The IRM-03 has no fuse of its own: its block diagram starts with the EMI filter, and neither the specification nor Mean Well's PCB-type installation manual names an external fuse. F1 (T1A time-lag, 250 V, 35 A breaking capacity) therefore protects the module. At 230 VAC the module draws a few tens of mA, so 1 A leaves wide margin. Mean Well gives the cold-start inrush (20 A typical at 230 VAC) but not its duration; for the fuse to open on it, the pulse would need about 14 ms at 20 A (5.77 A²s), far longer than the charging of a 3 W module's input capacitor. F1 stays T1A; the request to Mean Well asks whether the certificate's conditions of acceptability name a fuse.

### C1

Peak load on the 5 V rail: K1 coil 80 mA, ESP-12F up to about 400 mA during RF calibration (through the AMS1117), LEDs and U4 about 20 mA: about 0.5 A against the IRM-03-5's 600 mA. C1 covers the time it takes the module to answer a load step, which Mean Well does not specify. Assuming 200 µs and a 0.4 A step, 220 µF (176 µF at −20 %) sags 0.45 V plus 0.16 V across its 0.4 Ω ESR: about 4.4 V at worst, just enough for the AMS1117 (about 1.1 V dropout at 0.4 A) to hold 3.3 V. With 100 µF (80 µF at −20 %) the same step would sag 1.0 V before ESR, to about 3.8 V, so the value went back to 220 µF, at 10 V instead of 16 V to fit a 5 mm can. C2 (22 µF ceramic) sits on the same rail near K1. The 200 µs is an assumption, so the bench check below decides.

### Bench check (first board, before a series)

With 230 VAC applied through an isolation transformer and the enclosure open, and a scope probe on C1 (ground on C1 pin 2) and a second probe on the 3.3 V rail (C4):
1. Power up from cold, let the ESP-12F join Wi-Fi (RF calibration), and switch K1 on and off 20 times from the web page.
2. Pass: the 5 V rail never goes below 4.5 V and the 3.3 V rail never below 3.0 V; no ESP-12F reset in the serial log.
3. If it fails: C1 is the first change (a lower-ESR 220 µF 10 V 5 × 11 mm part, such as the Rubycon 10ZLQ220MEFC5X11, LCSC C694058, 210 mΩ, at the cost of 3000 h life).

## Open points before an order

- **Mean Well's answer** on pin 5, the CB report to the current edition of IEC 62368-1 and any fuse condition. The layout does not depend on the answer.
- **CPL rotation of PS1**, checked in JLCPCB's preview when ordering.
- **Bench check of C1** on the first board.
- **Cost.** About 2.2 USD more per board than the HLK-PM01, plus the extended-part fee at JLCPCB.
- **U3 stock.** LCSC listed 1,340 EL817S1(C)(TU)-FV (C470884, page copy of 2026-11-04) and JLCPCB offers it for SMT assembly; whether JLCPCB counts it as a basic or an extended part was not shown. Check both when ordering.
- The open points of [`eu-230v/README.md`](../eu-230v/README.md#open-points-before-an-order) other than the HLK-PM01 still apply (resistor overload rating, CTR at low current, not built, no renders).
