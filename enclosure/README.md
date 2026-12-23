# 3D-printable enclosure — rele-esp12f v3

Two-part enclosure: base and screwed lid. Designed in FreeCAD from the real 3D model of the assembled PCB.

<p align="center">
  <img src="img/enclosure_closed.png" alt="Closed enclosure" width="49%">
  <img src="img/enclosure_open_with_pcb.png" alt="Open enclosure with the PCB" width="49%">
</p>
<p align="center">
  <img src="img/enclosure_front.png" alt="Front view: cable entries and labels" width="49%">
  <img src="img/lid_inside.png" alt="Inside of the lid: hold-down posts and light pipes" width="49%">
</p>

## Files
| File | Contents |
|---|---|
| `stl/enclosure_base.stl` | Base, already oriented for printing (floor on the bed). |
| `stl/enclosure_lid.stl` | Lid, already flipped (top face on the bed). The same lid for both versions. |
| `stl/enclosure_base_230v.stl` | Base for the 230 VAC boards ([`eu-230v/`](../eu-230v/), [`eu-230v-irm03/`](../eu-230v-irm03/)): the same base with the front label "220-240 VAC / MAX 10 A". |
| `enclosure_rele-esp12f.FCStd` | FreeCAD document with the parts in assembly position and the reference PCB. |
| `enclosure_rele-esp12f_assembly.step` | Base and lid in assembly position, without the PCB. |
| `enclosure_rele-esp12f_230v.FCStd`, `enclosure_rele-esp12f_230v_assembly.step` | The same for the 230 VAC version, with the `eu-230v-irm03/` board as the reference PCB. |
| `rele-esp12f-230v-irm03_pcb.step` | Assembled `eu-230v-irm03/` board exported from KiCad, the reference PCB of the 230 VAC version. |
| `rele-esp12f_pcb.step` | Assembled PCB exported from KiCad. Used to check the fit. |
| `generate_enclosure.py` | Parametric script that generates all of the above. |
| `img/` | Renders: closed, open with PCB, front, top, bottom and lid inside. |

To regenerate, from the repository root:
```bash
kicad-cli pcb export step --subst-models --force --user-origin 100x156.5mm -o enclosure/rele-esp12f_pcb.step rele-esp12f.kicad_pcb
```
```bash
freecadcmd enclosure/generate_enclosure.py
```
For the 230 VAC version, export its board and set `ENCLOSURE_MAINS=230` (in PowerShell: `$env:ENCLOSURE_MAINS="230"` before the command, and `Remove-Item Env:ENCLOSURE_MAINS` afterwards):
```bash
kicad-cli pcb export step --subst-models --force --user-origin 100x156.5mm -o enclosure/rele-esp12f-230v-irm03_pcb.step eu-230v-irm03/rele-esp12f-230v-irm03.kicad_pcb
```
```bash
ENCLOSURE_MAINS=230 freecadcmd enclosure/generate_enclosure.py
```
It can also be run from the FreeCAD Python console (with the repository root as the working directory): `exec(open(r"enclosure/generate_enclosure.py", encoding="utf-8").read())`.

## Dimensions
- Outside: 77.5 × 74.5 × 28.5 mm (box only; 101.9 × 84.7 mm including the mounting tabs and the strain-relief apron).
- Inside: 67.1 × 64.1 mm, i.e. the PCB plus 0.3 mm of clearance per side. 2.4 mm walls, 2.0 mm floor and 2.5 mm lid.
- PCB 5 mm above the floor. The longest THT leads (PS1) protrude 3.3 mm below the board, leaving a 1.7 mm air gap.
- Ceiling 1.7 mm above relay K1, the tallest part (15.7 mm above the PCB).

## Design criteria
- **Measured fit, not estimated.** Every dimension comes from the STEP exported by KiCad. The script checks the intersection of each part with the 103 solids of the assembled PCB (v3.2 board): the interference volume is **0**. J3 has no 3D model in the library, so it was checked by hand: its pins reach about 17 mm and the lid starts at 23.5 mm (skirt).
- **PCB retention.** The board only has two mounting holes (MH1 and MH2), both in the bottom-right corner. With only two screws the board could rotate or lift on the mains side. Therefore:
  - Below, it rests on a 1.5 mm perimeter ledge (supporting 1.2 mm of the board edge), on the M2 standoffs of MH1/MH2 and on two pillars located right under SW1 and SW2, so the board does not flex when they are pressed with the lid removed.
  - Above, four lid posts come down to 0.2 mm from the PCB in component-free areas: left edge between J1 and PS1, top band between C11 and the ESP-12F, bottom edge right of U4 and right edge next to SW1. The top-band post (Ø2.4 mm) was moved there from between C5 and C11 so that it also clears the larger Mean Well IRM-03-5 of [`eu-230v-irm03/`](../eu-230v-irm03/) (3.8 mm from its body; it was 0.43 mm); it keeps at least 0.21 mm from every courtyard of the three boards. The IRM-03-5 also stands 0.41 mm from the left PCB edge with its top 0.2 mm above the lower edge of the lid skirt, so the left skirt is cut along the module (26 mm); the other three sides still centre the lid. With these two changes the lid and the base have zero interference volume with the STEP of each board (120 V, `eu-230v/`, `eu-230v-irm03/`, exported with KiCad 10.0.9 and the library models, checked in FreeCAD 1.0.2); the closest the lid comes to any part is 0.47 mm, and 0.51 mm above the IRM-03-5. Two more stops sit 0.5 mm above PS1 and K1. Even if the screws loosen, the board cannot move more than 0.2 mm.
  - Metal screws only go through MH1/MH2. These holes are in the low-voltage zone, as required by the PCB README.
- **Screwed lid (4 × M3), not snap-fit.** On mains equipment, opening the enclosure must require a tool. The screw bosses are outside the PCB outline, 0.64 mm from its rounded corners. A 2.5 mm skirt centers the lid on the base. The screw heads sit on top of the Ø6.6 mm corner lobes: a head recess (Ø6.2 mm) would leave a 0.2 mm wall, thinner than a 0.44 mm nozzle can print.
- **Mains entry.** Three Ø3.8 mm holes with an outer countersink, aligned with the J1 wire entries. They were measured on the 3D model: center 5.1 mm above the PCB bottom face and 5.08 mm pitch. They are labeled N · OUT · L, matching the terminal block. In front there is an apron with two slots for a cable tie that provides strain relief: pulling the cable must never reach the terminal block.
- **No buttons on the lid.** SW1 (GPIO0) and SW2 (RST) are for debugging only: they stay inside and are pressed with the lid removed. Every hole and moving part removed from a mains enclosure is one less entry path for dust or objects. If the firmware used SW1 to toggle the relay by hand, a guide and a plunger above SW1 would have to be added to the lid.
- **LEDs.** D2 and D3 are 0603 SMD parts, 1.1 mm above the PCB. Ø2.6 mm light pipes come down from the lid to 1.5 mm above each LED, so the light of one LED is not visible through the other's hole. The holes stay above the LEDs, which are placed diagonally (7.3 mm in X and 20.3 mm in Y). To keep the marking tidy without moving them, the same module is repeated for each LED:
  - an engraved ring concentric with the hole, from Ø4.2 to Ø5.6 mm;
  - the label (RELAY / WiFi), same size (5 mm), right-aligned at the same distance from the ring and vertically centered on the hole.
  For better visibility, the pipe can be filled with a drop of clear resin or a piece of clear 1.75 mm filament.
- **Convection cooling.** Air enters through low slots at the front (below the PCB, next to the relay) and leaves through high slots at the back (above the low-voltage half of the top band, clear of the mains sensor) and on the right side. All slots are **1.5 mm** wide, so a 2.5 mm probe cannot pass (IP3X in that respect; not tested).
- **Antenna.** Only plastic covers the ESP-12F antenna; there are no screws or metal parts in that area. The mounting tabs are at both ends: the right-hand hole is 11.7 mm from the PCB edge, at mid-height of the board.

## Labels (engraved 0.5–0.6 mm deep)
- Lid: only RELAY and WiFi, next to their LEDs.
- Front: N and L just above their cables; OUT one row higher, with an engraved leader down to the middle cable (at a printable size it does not fit in the 5.08 mm pitch between N and L). To the right, "110 VAC  MAX 10 A" on the 110–120 VAC version, and "220-240 VAC" over "MAX 10 A" on the 230 VAC version. 10 A is the load limit of the board's copper on both (relay 16 A and J1 18 A at 250 VAC).
- Bottom: "Smart Rele" (product name), readable when the enclosure is turned over sideways.

Every label is sized for a 0.4 mm nozzle, and the script refuses to build if any of them breaks these rules:

| Rule | Minimum | Why |
|---|---|---|
| Material between adjacent letters | 0.85 mm | Two extrusion lines. Kerned pairs (LA, AY, VA) are pushed apart only as far as needed. |
| Material inside a letter (counters, the gap of the "e", the dot of the "i") | 0.45 mm | One extrusion line; anything thinner is skipped by the slicer and the letter fills in. |
| Engraved stroke width | 0.45 mm (walls), 0.55 mm (faces printed on the bed) | Elephant's foot narrows the first layers. |

The font is DejaVu Sans Bold, kept in [`fonts/`](fonts/) with its licence ([`fonts/LICENSE-DejaVu.txt`](fonts/LICENSE-DejaVu.txt)) so that the script builds the same labels on any computer. The rating is in capitals because the bowl of a lowercase "a" is thinner than 0.45 mm at any size that fits.

## Printing
- **Material: PETG or ASA/ABS.** Not PLA: inside the enclosure, PS1 and the relay coil (~0.5 W) produce heat, and PLA deforms from about 55 °C.
- 0.2 mm layers, 4 perimeters (the 2.4 mm walls come out solid), 25–30 % gyroid infill. **No supports needed**: all overhangs are bridges of ≤ 3.8 mm or 45° chamfers.
- The STL meshes were verified to be closed, with no non-manifold edges and no self-intersections.
- Minimum feature width checked layer by layer (every 0.2 mm, as a slicer cuts it): no wall or rib is thinner than 0.44 mm. The only narrower spots are the sharp inner corners of the engraved letters (W, A, V, N), which the slicer simply rounds.

## Assembly
Hardware: 4 × M3×12 self-tapping, pan head Ø ≤ 6 mm (lid; 9.5 mm of thread in the 12 mm pilot hole), 2 × M2×6 self-tapping (PCB), 2 × M4 to mount the enclosure and 1 × 3.6 mm cable tie.
1. Screw the PCB to the base through MH1 and MH2 (M2×6, do not overtighten: it is plastic).
2. Pass the cables through the front holes and tighten them in J1 (N · OUT · L, left to right seen from the front). Secure them to the apron with the cable tie.
3. Close the lid and fit the 4 M3 screws.

## Safety notes (read)
- Common filaments (PETG, ASA, ABS) are **not self-extinguishing** (not UL94 V-0). For a permanent mains installation, the correct practice is one of:
  - printing in a flame-retardant material (PC-FR, ABS-FR or PETG V0);
  - placing this enclosure inside an approved electrical junction box.
  This enclosure provides mechanical and contact protection, but it is not certified.
- **Do not connect the USB-serial adapter (J3) while the board is connected to mains.** J3 is deliberately left inside the enclosure: it is only used with the lid removed and mains disconnected.
- Overcurrent protection for the load must still be installed upstream: a circuit breaker or fuse of ≤ 10 A (see the project README).
