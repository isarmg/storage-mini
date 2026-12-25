# Dock power path A3 / SPR 5 V protection study

**DNP, unrouted, engineering study only. Never energize or fabricate.** The external G4 200 × 200 × 92 mm housing, 40-row Ø1.5 openings, C14, two buttons and USB-C aperture are unchanged. Mainboard A38 remains untouched. A2 panel replaces A1 panel; other prior boards remain. This study advances from c945c31; it does not release PD firmware, full system harness, a production PCB, isolation, safety or thermals.

## Actual KiCad boards

| Candidate | Footprint | Logical connection | Position X,Y,Z mm in existing assembly |
|---|---|---|---|
| SPR5 A1 | 28×38 mm 6-layer | Separate 48V→5V_RAW, 3A operating target | 105.5,80,12 |
| VBUS GATE A1 | 36×28 mm | Back-to-back disconnect, port OV + hold UV, separate switched discharge | 105.5,120,12 |
| PD HOLD A1 | 24×28 mm | Isolated charge storage on AUX12, held12 and independent3.3 | 35,162,12 |
| PP5V GUARD A1 | 28×17 mm | Dedicated 5V rail source eFuse/RCB | 68,178,12 |

Actual PCB/schematic/netlist/parts/DRC and board-by-board verification outputs are included. Reference bodies in KiCad rendering are nominal envelope models (not vendor STEP). No power routing exists. TP lands are only harness contracts, **not** connectors with validated current rating. Combined mechanical boxes cover the boards and component maxima in the fixed original 93-body native XBF; mounts, cables, bend radii, vibration, safety spacing, temperatures and production tolerances remain unverified.

## 48 V independent 5 V / 15 W

TI [LM70880-Q1](https://www.ti.com/lit/ds/symlink/lm70880.pdf) and [LM70880QEVM](https://www.ti.com/lit/ug/snvu872a/snvu872a.pdf), EVM Fig4-1/BOM, are actual 5V/8A reference; 8–72V reference input, vendor 48V conditions. Selected LM70880QRRXRQ1 (80V) and EVM 3.3µH XGL6060-332MEC, four 100V 4.7µF input capacitors and four 47µF/10V output capacitors, 4mΩ sense resistor, reference fixed feedback, frequency, external compensation and 0Ω bootstrap series. Input bulk EEE-TG2A330P 33µF100V and UVLO candidate. Four 47µF nominal are not effective DC-biased capacitance; recheck stability, current limit at target and DC bias using TI calculator and actual vendor curves. The RRX0029B numerical pad drawing is reproduced as a **candidate** with segmented power-pad areas, not approved paste/thermal land. The AGND/PGND connection is a logical GND in schematic; controlled actual single-point return and power loop layout are mandatory. At 15W this is not a validated derated power supply; 48V transient proper branch protection is open.

## PP5V 5V-only source guard

[TPS2663 datasheet](https://www.ti.com/lit/ds/symlink/tps2663.pdf), §8.3, §9.2 Fig9-2, RGE0024H drawing: TPS26630 4.5–60V operating, nominal 31mΩ, with external 100V FDMS86101 candidate and BSS138 reference pull-down, source of external FET at 5V_RAW and drain at EFUSE_IN. 34k/10k 0.1% nominal 5.28V OVP, 5.11k ILIM ≈3.52A nominal (tolerance and thermal limit to qualify), floating MODE latching overload, 10k default-low SHDN, 22nF dVdT, 29.4k/10k PGTH nominal ≈4.73V. FLT and PGOOD pull up to held3.3. The guard belongs to 5V-only branch, **not** to main VBUS or 48V. Continuous max 60V eFuse rating does not cover the PSU's full possible 62.4V OVP envelope; independent upstream hard branch protection remains necessary even if regulator fails high. No fault-transient guarantee. At 3A a nominal 39mΩ total gives about 0.117V drop excluding external FET gate dependence, actual PCB, internal PD switch and cable; 4.75V at port is not proven. Source permit cannot override raw5V invalid or latched fault. External FET gate-charge and reverse dynamic performance not yet proven.

## VBUS gate / discharge

[LM74502H](https://www.ti.com/lit/ds/symlink/lm74502h.pdf) / [EVM](https://www.ti.com/lit/ug/slvudl6/slvudl6.pdf) use common-source back-to-back device architecture. Two 80V [SiR880BDP](https://www.vishay.com/docs/63031/sir880bdp.pdf) are package-compatible candidates, not EVM FETs, gate driving and thermal SOA require qualification. VS_OR is diode OR from either side; C1 across VCAP–VS. Broad LM74502 OV top100k/bottom2.26k does not itself enforce 51V. [TPS26750A](https://www.ti.com/lit/ds/symlink/tps26750a.pdf) POWER_PATH_EN is gate output, not digital GPIO; two NMOS buffer candidate from TI Fig8-11. Two SN74LVC1G08 AND gates condition enable on both PD request and independent OVP/UV comparator. [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf): 63.4k/10k held3.3UV, nominal falling ~2.86V; 2×499k/8.06k port OV nominal ~49.93V (tolerance/window and 51V limit must both be confirmed). No guaranteed transient cutoff, no tested no-bounce or fault latch on main disconnect. SOURCE_ENABLE_PENDING pulled low absent controller permission; default DRV_EN pulled low. Firmware and asynchronous source selection still need hard validation. The independent reverse guard previously installed remains necessary but is not a bidirectional disconnect.

Discharge BSS123LT1G 100V + four 255Ω series 1.5W pulse-rated candidates, gate nominal 12V held through divider, pulled down by source permit; 100nF gate capacitor nominal ramp. For unforced RC discharge from 51V, 1020Ω nominal and 10Ω conservative conducting MOSFET plus resistance tolerance. See timing-budget.json. Initial resistor power ≈0.638W each. No guarantee for foreign source still connected, no proof of MOSFET SOA or resistor pulse under all loads. Interlocked switching between SPR and converter and discharge mandatory; no command merely inferred from software accepted as a hardware latch.

## Held auxiliary safety rail

AUX48→12 is prior LM5164 reference, independent from PSU CN2. Here diode, charge resistor 33Ω, 2×470µF 25V Panasonic EEEFT1E471AP; 12V reservoir feeds dedicated TPS62162 3.3V (not whole controller). Charge initial ideal 0.36A/4.36W: actual pulse capability and simultaneous start must be established. Loss of held3.3 is detected before TPD4S480 VPWR 2.7V, but rail decay must be measured. For 100µF VBUS, 51→0.8V requires ~0.432s; at min initial capacitance, 10.5V initial and held input load 0.1W the energy model is only ~0.313s. Therefore system is not released. Sensitivity includes 60% capacitance and 0.03–0.2W total held input load; ESR, temperature, aging, regulator loss and dynamic gate demand unmeasured. Hold-rail 5.2V model supports gate >=4.5V through 10k/100k divider; below this no discharge guarantee. No claim of USB-PD timing compliance.

## Integration boundary / sequence (contracts, not wired system)

- LOP 48V → qualified DC protection/branch fusing (open) → AUX48 LM5164 → 12V AUX, existing 3.3V A1; same AUX12 charges separate hold board; existing power guard on its separate prior converter input. No CN2 dependency and no 48V on PP5V.
- HOLD_12V → VBUS gate HOLD_12V_PENDING; PD_HOLD_3V3 → gate/PP5V guard held3.3 and A2 VPWR/VIN_3V3 **after approved system harness and load measurement**. Do not tie to separate A1 3.3V rail.
- LOP protected 48V branch → SPR5 converter → 5V_RAW → PP5V guard → PP5V_PROTECTED → A2 TPS26750A pins28/29 only; actual qualified current path and voltage measurements open.
- A2 POWER_PATH_EN pin20 → VBUS gate PD_GATE_ENABLE_PENDING; A2 controller LDO → PD_LDO_3V3_PENDING; LV control approved source command → SOURCE_ENABLE_PENDING; gate SOURCE_ALLOWED → PP5V SHDN and converter inhibit path. No connected harness presently. FLT/PGOOD return to controller after test. 
- High-power PD BQ converter intermediate VBUS → VBUS gate CONVERTER_VBUS_ISOLATED → common-source FETs → PORT_VBUS_ISOLATED → A2 high VBUS lands with TPD external SPR bypass. Independent high-voltage physically safe connector, current rating, primary fault protection and converter inhibition remain open. Never parallel two sources indiscriminately.
- Bring up held supplies and measure valid state, validate raw5V source and default disabled HV, provide authorized SPR path only when attached/required, negotiate higher power via verified firmware before enabling HV. On fault remove permit, inhibit both sources, inhibit gate, discharge only safely isolated port while hold remains and confirm vSafe0. Unknown exact TPS26750/BQ programming, timing, latch, PD firmware and all electrical interlock validations remain release blockers.
- LOP-600 400W no forced airflow verified; 600W only with verified 23CFM and temperature conditions. Compressor and PD 240W cannot blindly run together. C14 AC, earthing/protection, OEM compressor driver, both low-voltage buttons retained; no AC direct switching by low-voltage board.

No manufacture/power-on. Original electrical studies and the housing geometry are preserved, and candidate studies are additive except panel A2 is the intended replacement of A1. 
