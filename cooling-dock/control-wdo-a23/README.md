# A23 — WDO diagnostic input research (DNP, no actuation)

A21 PCB is unchanged by A22. This independent revision retains all its 290
footprints, 933 pads, 903 existing copper items, outline and all net assignments.
Only an existing low-voltage diagnostic net CTRL_WD_OK is routed from its
existing WDO/R121 pull-up physical island to its existing original MCU input.
No additional parts, power-stage work, safety logic, OEM wiring, enclosure,
external connector, or firmware execution. JP301 remains physically open.
No hardware operation, manufacture, power-up or flashing.

## Original manufacturer's pin and electrical evidence

- [ST DS13560 Rev 6, p.39 UFQFPN48 pinout and p.49 Table 12](https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf):
  STM32G0B1CEU6 physical pin 16 PA5, TT_ea GPIO (3.6V tolerant, analog switch
  capabilities). This is an existing diagnostic input, not new output or
  alternate function. The digital input must be configured without output
  driver, internal pull-down or alternate analog function; no firmware
  is produced/flashed here. [Table 55 pp.93–94](https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf#page=93)
  gives production CMOS VIL≤0.3VDDIO and VIH≥0.7VDDIO; at nominal 3.3V
  thresholds 0.99V/2.31V. At VIN≤VDDIO the TT_a pad leakage design limit
  ±150nA, typical input capacitance 5pF; total product leakage retains
  the additional documented allowance. No tolerance or powered rail test.
- [TI TPS3430 Rev A p.3 table 5-1, pp.4–6 electrical/operating timing,
  p.15 functional modes and p.22 open-drain example](https://www.ti.com/lit/ds/symlink/tps3430.pdf):
  WDO pin 8 active-low open-drain; 1–100k pull-up range, recommended current
  ≤10mA. Existing R121 10k to the shared native CTRL_3V3 makes nominal
  ~0.33mA, not a measured current. The electrical table VOL max 0.4V
  is specified at VDD=5V, 3mA; leakage max 1µA is specified at VDD=1.6V,
  WDO=6.5V. These test conditions do not constitute independent 3.3V
  PVT qualification. TI application recommendation uses 0.4V design
  bound; actual rail ramp, noise, I/O level, leakage, reset pulse capture
  and wiring are unmeasured. Below VPOR output undefined; above VPOR
  but below operating VDD, WDO can read high and WDI is ignored. During
  startup and when watchdog disabled high is not a permission. Timeout
  WDO low is a pulse, not inherently latched. MCU and watchdog supply
  and return are physically joined in old PCB, but upstream supply
  qualification and ground plane/stackup are not established.
- A14 original input WDI (U104.7) remains physically unconnected, U104.4
  CRST remains isolated, no new watchdog input toggles or execution
  functions. J118.3 / U105.3 / U305.3 are each physically isolated, despite
  shared logical label. None is connected by A23.

## Actual route and qualification boundaries

Initial A* transplant had stale line-mask origin; actual KiCad rejected it
(12 physical violations including crossings and shorts). Retained original
probe and DRC JSON as an **unadopted** audit. A corrected centre-origin path
(7 tracks/2 vias, 0 DRC) still had forbidden nominal high-domain courtyard
distance 5.204082mm at the original PA5 pad centre; rejected and saved.
A strict centre-origin screen also rejects its start. Final route uses the
original rounded PA5 pad at (32.30,33.60) inside its native actual shape
rather than the centre (32.25,33.1875). No pad movement or net reassignment.
Euclidean high-domain rectangle distance is used for search, not square
expansion; whole-segment clearance is then independently measured, subtracting
the actual 0.1 mm trace / 0.3 mm via annulus radii. Pad shape containment and
native cluster connections are independently checked with KiCad.

Final **6 F/B copper tracks / 2 standard 0.6/0.3mm through vias**, no zones,
no inner layers and no via-in-pad. High-domain original body minimum 5.338864mm
for the new routed copper, just 0.008864mm above the 5.33mm research screen;
the original unmoved pad environment itself is closer. High-domain pad min
5.706999mm; new via annulus to every original pad min 0.525 mm. These are
nominal geometric values; **no production insulation or fabrication margin**.
There are no existing routed high-domain copper objects in this native PCB;
its high/floating component and pad geometries are still explicitly excluded.
No plane or impedance qualification. WDO is low bandwidth but noise may
distort edge/pulse capture; actual EMC and input behaviour require separate
approved bench verification.

Physical cluster: originally U104.8 plus R121.2 and isolated U101.16,
now exactly these three connected. Every other assigned pad's physical
cluster is identical; J118.3/U105.3/U305.3 remain singleton. All original 903
copper UUID/geometry/net, 290 footprints and 933 pad full geometry/UUID/net
preserved. 839 schematic endpoints including 815 assigned. KiCad DRC
0 physical violations / 499 global unconnected (not a released PCB). The
DRC candidate pair list changes 14 removed/14 added, including one actual
resolved WDO pin and alternative neighboring objects on unresolved groups;
full difference is recorded rather than claiming identical KiCad report.
The direct native connectivity regression, not the aggregate count, proves
only the intended cluster changed.
No claim of real watchdog functionality from connected copper.

Full real 93-solid native XBF geometry is re-read. The unchanged body,
connector, board outlines and prior probe operands use A21's exact geometry
report by byte/physical-identity; only new nominal 35µm surface copper and
via envelope intersection checked. 35µm is a mechanical sensitivity
assumption, not a certified stackup. Old J119 physical fit remains unresolved.
Nothing has been enabled.

Reproduce from this directory:
```sh
/usr/bin/python3 probe.py
/usr/bin/python3 route.py
/usr/bin/python3 schematic.py
kicad-cli sch export netlist --format kicadsexpr -o DOCK-CENTRAL-WDO-A23.net DOCK-CENTRAL-WDO-A23.kicad_sch
kicad-cli pcb drc --format json --output drc.json DOCK-CENTRAL-WDO-A23.kicad_pcb
/usr/bin/python3 verify.py
/usr/bin/python3 plot.py
/usr/bin/python3 replay_rejected.py
python verify_fit.py /path/to/native-dock.xbf
```
