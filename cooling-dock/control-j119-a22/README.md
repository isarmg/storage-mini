# A22 J119 connector placement negative study — not an adopted board revision

Base: A21 official commit `93252ae1b3e3113208e2434aa286a3ae65221a8d`. No PCB, schematic,
BOM, enclosure, net, routing, or external connector changes. The released A21 903 copper objects,
290 footprints and J119 remain unchanged; all research is DNP, JP301 physically open,
no power application, manufacture, firmware, or compressor/host execution. J119's three
assigned nets are CTRL_3V3, CTRL_POWER_OK, GND, and actual KiCad connectivity identifies
each as a singleton. This is not a wiring contract or proof of external load/pinout.

## Manufacturer-backed alternatives and screening

- Existing SM03B-GHS-TB side entry and BM03B-GHS-TBT vertical entry, JST GH
  [catalogue pages 1–3](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf).
  The BM03 header is 7 mm wide, 4.25 mm deep and 4.05 mm high; mated total nominal
  7.3 mm. GHR-03 nominal width 5 mm, depth 4.15 mm, length 5.7 mm;
  the manufacturer's specified wire is AWG30–26 OD 0.76–1 mm.
- Separate alternative JST SH family, not a GH mate or approved substitute,
  [original JST catalogue pages 1–3](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf).
  BM03B-SRSS-TB top header actual width 5 mm, depth 2.9 mm, body height 4.25
  mm plus 0.05 mm seating figure; 6.3 mm nominal assembled height.
  SM03B-SRSS-TB side header 5 mm wide, 4.25 mm deep, 2.9 mm high plus seating
  figure, 6.25 mm nominal assembled side length. SH rated 1 A **with AWG28**,
  50 V, -25–85 C including current rise; SSH-003T-P0.2-H accepts AWG32–28,
  insulation OD 0.4–0.8. SH latch/retention, crimp mate, current/temperature
  derating, harness pinout and actual load are not validated against J119.
  No substitute or revised harness is adopted. Supplier STEP was not used.
- Real native KiCad standard footprint geometry, 0.25 mm grid over entire
  70×60 original low-control region (left part of actual 106.5×68 L-shaped board), four 90-degree directions each side/top, all other native
  front courtyard and pad geometry retained, 0.15 mm conservative rectangular
  courtyard separation, 0.2 mm pad/copper spacing from actual top tracks/vias.
  Complete high-domain pad/courtyard screening includes all assigned 48V,
  VBUS, FLOAT, isolated gate nets and U507 first-side pads, not merely one
  nearby component. Original J119 courtyard/copper-pad-box high-domain minima
  0.33/1.175 mm. Strict **new** placement research instead uses A20 precedent
  5.33/4.3625 mm minima. These are engineering screening values, not qualified
  creepage or dielectric spacing. GH and SH both yielded zero candidates
  at every orientation under these strict limits in the original low-control region.
- A separate strict scan extends to the full true 106.5×68 L-shaped PCB,
  excluding the missing lower-left 70×8 mm tail region and keeping 0.25 mm
  nominal board-edge margin; the square corner test is a superset of the true
  rounded-corner boundary, so a zero result cannot gain acceptance by the
  corner approximation. The full-board scan uses the same high-domain limits.
  GH and SH each return zero for all eight type/orientation combinations.
- Separate *sensitivity only* at original J119's minimum separations, without
  decreasing them, finds GH H0=21, H90=0, H180=30, H270=0, V0=23, V90=0,
  V180=14, V270=0, total 88. All lie in two limited regions (near original
  connector x31–32, y37.5–37.75 and near lower edge x10–11.5, y56–56.5),
  with best observed complete high-domain courtyard clearance only 1.33 mm.
  All fail the stricter 5.33 mm screen, so none is adopted even if an
  isolated mechanical test succeeded. These are sample-grid negatives,
  **not proof of continuous global infeasibility**; conservative courtyard
  rectangles may reject corner-only solutions. No old region or clearance
  has been relaxed on any native PCB.

Run from this folder (`/usr/bin/python3` KiCad 10 plus NumPy):
```sh
/usr/bin/python3 search_j119.py
/usr/bin/python3 search_sensitivity.py
/usr/bin/python3 search_sensitivity.py --existing-boundary
/usr/bin/python3 full_L_search.py
/usr/bin/python3 full_L_search.py --SH
/usr/bin/python3 plot.py
xz -dc ../cad/studies/studio-dock-g4-tangent-15mm-40rows-study.xbf.xz > /tmp/native-dock.xbf
python nominal_fit.py /tmp/native-dock.xbf
python side_bend.py /tmp/native-dock.xbf
```
The final script evaluates real 93-solid CAD intersections with nominal catalogue
envelopes. It is not manufacturing qualification, wire bend certification or an
assembled full probe sweep. Nominal 5 mm straight clearance and R5 ribbon are
screening values, not wire supplier bending limits. A21 J111 and prior nominal
connector/probe positions are unaltered.

## Actual XBF and branch decision

All 93 original native solids read valid; SHA-256 is embedded in both CAD reports.
Seven selected positions were tested, including the current J119 and representatives
of both sensitivity regions; 88 sensitivity centres were **not** all run through 3D.

| Candidate (PCB mm, deg) | Nominal real geometry outcome |
|---|---|
| current side (31,37.75,180) | Unseated housing intersects U101 14.309820 mm³; added axial 5 mm intersects U101 14.113620 mm³. These are revised F.Fab-based numbers, not the older conservative oversized envelope. |
| nearby side (32,37.5,180) | U101 intersections 18.220000 and 16.236620 mm³; fails and worsens current. |
| edge side outward (10.75,56.5,0) | Header, full housing, 5 mm additional axial and both nominal R5 turns after the full unseated housing: zero intersections against native, other-board and same-board solids. **Not adopted**, only 1.01 mm high-domain courtyard separation. |
| edge side inward (10.75,56.5,180) | Full housing intersects J106 52.344469 mm³; axial hits J106 37.455306 plus U103 18.823613 mm³. |
| nearby top (32,37.5,0) | Header/full shell alone zero; axial intersects QX19 63.065078 mm³; full unseated R5 turns −Y/+Y intersect QX19 36.250954/42.527984 mm³, respectively. |
| edge top (10.75,56.25,0) | Header, housing, axial clear, +Y nominal seated and unseated R5 clear; −Y seated/unseated QX19 intersections 0.729944/26.013570 mm³. **Not adopted**, only 0.66 mm high-domain courtyard separation. |
| edge top (10.75,56.25,180) | Header, housing, axial clear, +Y nominal seated and unseated R5 clear; −Y seated/unseated QX19 intersections 0.139647/23.779096 mm³. **Not adopted**, only 0.66 mm high-domain courtyard separation. |

Hence a connector path is geometrically possible at the sensitivity boundary,
but no placement met the strict new high-domain separation. Retain original J119
with explicit unresolved insertion interference, and do not move power/floating
parts or existing traces to force a result. Future work would need coordinated
domain layout and proven harness contract; this report does not authorize it.
The sensitivity map is an actual native board courtyard/track projection with
rounded-corner outline represented polygonally for display, not a 3D board render.
