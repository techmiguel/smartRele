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
| Certificate | none named | TÜV R 50442523 (Mean Well UK declaration, 2021) |
| Input–output isolation | 2500 VAC (datasheet copy) | 4.2 kVAC (specification 2025-08-08; 3 kVAC in the 2022 edition) |
| Input range | 90–264 VAC | 85–305 VAC, OVC II up to 2000 m |
| External parts asked for | 0.5 A fuse (datasheet copy), 100–220 µF output capacitor | none |
| Body | 34 × 20 × 15 mm | 37 × 24 × 15 mm |
| LCSC / price | C209903, from 1.77 USD | C6969425 (JLCPCB extended part), from 3.94 USD |

Sources: [IRM-03 specification](https://www.meanwell.com/Upload/PDF/IRM-03/IRM-03-SPEC.PDF) (file dated 2025-08-08; the [2022 edition](https://static.rapidonline.com/pdf/05-0926_v1.pdf) gives 3 kVAC), [Mean Well UK declaration of conformity for the IRM-03](https://www.mouser.com/catalog/additional/MEAN_WELL_IRM_03_UK_dec.pdf) (certificate number), [LCSC C6969425](https://www.lcsc.com/product-detail/C6969425.html) and [LCSC C209903](https://www.lcsc.com/product-detail/C209903.html) (prices and stock read on 2026-12-21), [HLK-PM01 datasheet copy](https://cdn.hackaday.io/files/1813827760247488/Datasheet-HLK-PM01.pdf). The TÜV certificate itself was **not** looked up in TÜV's database.

Also considered: the Mornsun LD03-23B05R2 (4 kVAC, but it needs a 1 A fuse, a 12 Ω 3 W wire-wound resistor and an output capacitor, and its datasheet names no certification body) and the Mean Well IRM-02-5 (2 W, 400 mA, short of the ~0.5 A peak budget). No certified module with the HLK-PM01 pinout and size was found.

## What changes from `eu-230v/`

| Item | `eu-230v/` | This version | Why |
|---|---|---|---|
| PS1 | HLK-PM01, Hi-Link footprint, origin (104.4, 109.5) | **IRM-03-5**, KiCad `Converter_ACDC_MeanWell_IRM-03-xx_THT` turned 90°, origin (103.67, 121.78): AC pins at the bottom left, outputs at the top right | Certified supply |
| PS1 pads | — | All drills 0.9 mm (pins 0.6 ± 0.1 mm); pads 1 and 3 Ø1.8 mm, pads 5, 14 and 16 Ø1.6 mm; pin 5 (NC) unconnected, with a 1 mm keep-out rule | Keeps the +Vo pad 5 mm from the top-band mains pads |
| U3, D4 | — | Moved up 1.0 mm (pads 0.59 mm from the edge line's centre) | Same |
| RV1, F1, C10, R13 | — | Moved down 1.4, 1.0, 1.35 and 0.53 mm | Room for the 24 mm module body; C10 and R13 keep 2.5 mm from line copper |
| C1 | 220 µF 16 V, Ø6.3 mm (Nippon Chemi-Con EKYA160ETD221MF11D, C2972622) | **100 µF 16 V, Ø5 mm** (Rubycon 16YXJ100M5X11, C108735, 5000 h at 105 °C) | Only 5.5 mm are left between PS1 and K1. The 220 µF was Hi-Link's recommendation; Mean Well asks for no output capacitor |
| Routing | — | L_F trunk at x = 113.2 mm; the N link from PS1 pin 3 to RV1 on B.Cu; N from its via to D4 at 0.3 mm width; +5V from PS1 pin 16 down to C1 | New pin positions |
| Silkscreen | `v3.2-230V` | `v3.2-230V-IRM` | — |
| F1 | T1A 250 V | Unchanged | Mean Well names no external fuse; see the open points |

Unchanged: the board outline, slots and mounting holes (the enclosure fits as for `eu-230v/`), all design rules, RV1 07D471K, the mains-sense resistors, K1, U4, J1 and the firmware.

## Components at 230 V

As in [`eu-230v/README.md`](../eu-230v/README.md#components-at-230-v), with these rows changed:

| Part | Check at 230 V (253 V worst case) | Source |
|---|---|---|
| PS1 IRM-03-5 | Input 85–305 VAC; I/P–O/P 4.2 kVAC; Class II; leakage < 0.25 mA at 277 VAC; inrush 20 A typical at 230 VAC (cold start); 600 mA against the ~0.5 A peak budget (K1 coil 80 mA, ESP-12F ~400 mA during RF calibration) | IRM-03 specification 2025-08-08 |
| C1 16YXJ100M5X11 | 100 µF 16 V on the 5 V rail; 250 mA ripple at 100 kHz; 5000 h at 105 °C | [LCSC C108735](https://www.lcsc.com/product-detail/C108735.html) |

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
| Mains copper ↔ low-voltage tracks and pads | **5.07 mm** (F.Cu), 5.75 mm (B.Cu) | 5.54 mm | F.Cu: N track (via to D4) ↔ PS1 pin 16 (+5V). B.Cu: N via ↔ PS1 pin 16 |
| PS1 pin 14 (GND) ↔ mains | 6.50 mm | — | U3 pin 2 (N) |
| PS1 pin 5 (NC) ↔ mains | 11.65 mm | — | L_IN track (B.Cu); other copper ≥ 1.00 mm (GND pour) |
| Line ↔ neutral | **2.54 mm** (J1 pads); 2.54 mm L_OUT ↔ SNUB (R13); 2.55 mm L_F (RV1) ↔ SNUB (R13) | 2.49 mm | KiCad's 2.5 mm rule passes |
| PS1 pin 1 (L) ↔ pin 3 (N) | 3.28 mm | — | Module pins, 5.08 mm pitch |

The other rows of the `eu-230v/` table (relay contacts, U3 across its body, U4, board edge) are unchanged; DRC checks them with the same rules.

## Verification

KiCad 10.0.9 (`kicad/kicad:10.0` image) and kicad-verify 0.8.0:

| Check | Errors | Warnings | Notes |
|---|:-:|:-:|---|
| ERC | **0** | 7 | Embedded symbols that differ from the KiCad 10 library (now including IRM-03-5, whose NC pin has its own length), as on `eu-230v/` |
| DRC with schematic parity | **0** | 33 | 22 footprints modified from the library, 11 silkscreen items clipped by the edge or the slots (two more than `eu-230v/`: C10 now reaches the slot by J1) |
| Schematic ↔ PCB parity | **0** | 0 | |
| Unconnected pads | **0** | — | |
| kicad-verify `fab` gate | **PASS** | — | 34 requirements verified, 0 failed; both isolation barriers met on both layers |

```bash
kicad-cli sch erc --severity-all eu-230v-irm03/rele-esp12f-230v-irm03.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones eu-230v-irm03/rele-esp12f-230v-irm03.kicad_pcb
kicadverify verify eu-230v-irm03 --gate fab
```

Production files are regenerated with the commands of the root README, with `eu-230v-irm03/fabrication/gerbers/` as the output folder and `eu-230v-irm03/rele-esp12f-230v-irm03.kicad_pcb` as the board. BOM and CPL are those of `eu-230v/` with PS1 and C1 changed and F1, RV1, C10, R13, U3 and D4 moved; CPL rotations follow the root README's rule (KiCad rotation, except K1), so PS1 is at 90°.

## Open points before an order

- **PS1 pin 5.** Mean Well's pin table says "others NC"; the layout treats pin 5 as unconnected inside the module. It sits 25.4 mm from the AC pins and 11.65 mm from any mains copper; a design rule keeps other copper 1 mm away, and the GND pour (1.00 mm) and the +5V track (1.23 mm) are the nearest. If Mean Well ties it to the primary side, this layout is wrong. Ask Mean Well before ordering.
- **Fuse.** Mean Well's specification names no external fuse. F1 stays a T1A time-lag; the module's 20 A typical inrush should stay well below F1's 5.77 A²s melting I²t, but the inrush duration is not given and nothing was measured. The TÜV certificate's conditions of use (fuse, enclosure, pollution degree) were not read.
- **Certificate.** TÜV R 50442523 comes from Mean Well's own declaration; it was not checked in TÜV's database, and the certificate covers the module, not this board.
- **PS1 footprint and placement.** KiCad's library footprint with larger drills, checked against the Mean Well drawing but never fabricated; the CPL rotation (90°) is to be confirmed in JLCPCB's viewer. Its courtyard ends 0.11 mm from the left board edge and 0.01 mm from the courtyards of C9 and C1, so the module body has no margin beyond its ±0.5 mm tolerance there.
- **C1.** 100 µF instead of 220 µF on the 5 V rail; the ESP-12F and relay switching are to be checked on the bench.
- **Cost.** About 2.2 USD more per board than the HLK-PM01, plus the extended-part fee at JLCPCB.
- The open points of [`eu-230v/README.md`](../eu-230v/README.md#open-points-before-an-order) other than the HLK-PM01 still apply (resistor overload rating, CTR at low current, not built, no renders).
