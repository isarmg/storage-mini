# A24: Existing temperature/humidity sensor interfaces, remote reference, offline diagnostic evidence

This study uses the real A23 PCB, SHA-256
`d0283f3b3e14b32882f3e6ce8dce011a05a262d2fdcb4d45377026dd840129a6`.
**No PCB, parts, assigned net, copper, connector, outline, mechanical geometry
or firmware altered.** No fifth board or new physical sensor assembly. Existing
four-board architecture preserved. The remote circuit mapping is a manufacturer-
based **reference** for the already specified five external sensing locations,
not an as-built harness. No actual measurements, bus access, heater command,
power-up, manufacture, flash, OEM or safety/execution permission. JP301 remains
open. A23 WDO observation stays only its three-pad diagnostic cluster.

## Native evidence, no arbitrary new wiring

KiCad reads the exact original 290 footprints / 933 pads, 911 copper objects /
0 zones, all DNP. Native connectivity checks each intended endpoint (not merely
shared logical labels):

| Bus | MCU pins | Existing pullups | Existing connector(s) | Actual physical pads per SCL/SDA |
|---|---|---|---|---|
| AIR1 | 19/PB0 SCL; 20/PB1 SDA | R107/R108 4.7k nominal | J107 | 3/3 |
| AIR2 | 48/PB9 SCL; 47/PB8 SDA | R109/R110 4.7k nominal | J108 | 3/3 |
| SURF | 24/PB12 SCL; 23/PB11 SDA | R111/R112 4.7k nominal | J109, J110, J111 | 5/5 |

[STM32G0B1CEU6 official DS13560 Rev 6, UFQFPN48 pinout p39 and
pin table pp49–50](https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf).
The two independent soft I²C buses and one native I²C2 AF6 bus are hardware
intent, not programmed/operating firmware. All five connector pin1 / pin4
physical supply/return clusters contain 30/29 existing pads respectively;
every actual signal also has its one original pullup second pad. J107–J111
connector pin 1=CTRL_3V3,2=SCL,3=SDA,4=GND. Exact native pad positions in JSON.

**Rejected further low-voltage wiring**: U104.WDI7, U101.15 PA4 and J118.2
remain separate physical singletons; WDI active switching would not be a
passive observation. U104.CRST4 and C107.1/C107.2 remain separate; C107
value TBD and connection would alter reset behavior. A14 original NC reference
170–230ms remains untouched. J112 moisture, J113 host sense, J114 PD side
have no proven external model/harness/output voltage, so their original
assigned pads all remain singleton. J118.3/U105.3/U305.3 and all safety
permissions likewise left alone. No PCB changes are claimed.

## Remote reference (not built or adopted procurement)

### SHT45 on J107 / J108, two physically independent buses

[Sensirion SHT4x Datasheet D1 v7.3, June 2026, pp3, 9–13, 16–18,
22](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf).
Actual orderable reference `SHT45-AD1B-R2` (order no. 3.000.645), DFN
1.5×1.5, address 0x44 per independent bus, VDD 1.08–3.6V. Existing
nominal 3.3V, external peak rail must remain <=3.6V; no assumed margin at
maximum. Pin1 SDA←J.3; pin2 SCL←J.2; pin3 VDD←J.1; pin4 VSS←J.4.
One 100nF local bypass between pins3/4, not the controller's existing
decoupler; retain one central pullup pair per bus, no duplicate remote
pullups. Center pad not soldered; no copper beneath other than the four
pin pads, as the original vendor recommends. On-package membrane
`SHT45-AD1F-R2` (3.000.886) is a genuine alternative, not selected,
does not qualify entire system for liquid ingress. Heating is explicitly
disabled in this study, no heater or reset command issued. Sensor
operating range -40–125°C and RH 0–100%, highlighted accuracy is not a
guarantee across all temperature/humidity/condensation conditions. Sensor
humidity/temperature response, enclosure thermal gradient and actual
mount placement require physical proof.

Datasheet max high repeatability measurement 8.3ms; its illustrative 10ms
wait is a useful capture reference, not a live transaction. Measurement
frame has two 16-bit words and individual CRC-8 per word; reference
0x89 serial frame also two CRC-protected words, unique factory serial.
Offline decoder rejects duplicate synthetic serials between AIR1/AIR2,
but sample metadata and uniqueness cannot prove physical bus independence.
Uncropped RH retained, display clipped; deliberately no dewpoint permission.

### TMP117 on J109 coldplate, J110 lid, J111 coldest edge

[TI TMP117 SNOSD82D Rev D, pp4, 13, 21, 25–27, 32, 35–37](https://www.ti.com/lit/ds/symlink/tmp117.pdf);
[orderable reference TMP117AIDRVR](https://www.ti.com/product/TMP117/part-details/TMP117AIDRVR).
DRV 2×2mm six-pin WSON. Pin1 SCL←J.2, pin2 GND←J.4, pin5 V+←J.1,
pin6 SDA←J.3. Pin4 ADD0 selects original planned addresses: J109
to GND(0x48), J110 to V+(0x49), J111 to SDA(0x4A). ALERT pin3 NC
because reference is polled and the existing connector has no fifth signal.
No bridge between sensor addresses. Local 100nF between V+ and GND and
near those pins as specified. Independent remote cap values are nominal
reference, not a BOM release or measured capacitance. Manufacturer's
precision rigid PCB guidance is **do not solder thermal pad**; for flexible
PCB soldered pad may be floating or ground, and strain/mounting affects
accuracy. For solid surface temperature vendor recommends thin PCB,
prevent bending, bottom copper plane as thermally appropriate; electrical
insulation from metal, interface contact, adhesive pressure, condensation
and physical coldest position remain unverified. Do not treat chip
temperature as guaranteed surface temperature. No new sensor module is
added now.

Temperature result 0x00 signed two's complement, LSB 1/128°C; reset raw
8000h sentinel prior to first conversion rejected. Device_ID 0x0F lower
12 bits 0x117 (upper four revision) verifies family, not individual identity.
Configuration 0x01 Data_Ready bit13 is read-to-clear (configuration OR
temperature read), EEPROM_Busy bit12 must be low. Offline records require
a preceding Data_Ready capture and following temp sample; 100ms pairing
and 2000ms age are conservative **host record policies**, not vendor
conversion-time bounds or real transaction control. No EEPROM writes, no
calibration offset writes, no physical read, and no device serial fabricated.
Same-address duplicate physical TMP117 responders may be undetectable;
an offline duplicate role/sequence check cannot establish physical straps.

## Electrical reference bounds and tests

Manufacturer SHT4x absolute maximum pin voltage VDD+0.3V means a bus
pulled high with remote supply absent is not accepted; no hot plug or
assumed unpowered high tolerance. Both families require validated rail
and harness; source and actual connections not yet qualified. All
physical cable routes/length, cap/ESD, voltage drop, ground return,
actual rise time and sensor temperature contact remain unknown.

Existing 4.7k nominal, assumed ±5% (not procurement or tolerance verified)
gives Rmax4935Ω, conditional 30–70% rise using RC \(ln(7/3)RC\),
100k limit1000ns →239.1535pF; 400k limit300ns →71.7460pF; nominal assumed
3.6V worst pullup sink ≤0.80627mA per line, no additional remote resistors.
[Official I²C specification NXP UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf).
Native actual copper-length sum (all branches, not necessarily longest
end-to-end path) 53.95–137.33mm. For sensitivity only use 200pF/m track,
100pF/m cable, AIR single 0.5m / SURF three 0.2m, 40pF lumped board/master
and AIR input, plus 3×4pF TMP117 typical input. Estimated 103.31–124.25pF,
431.99–519.56ns for six lines; all conditional 100k pass, all conditional
400k fail. No actual impedance/capacitance measurement or EMC guarantee.
Do not enable heater or high-speed bus on this basis.

Offline test code exhaustively checks all 65,536 TMP117 code words:
26,241 inside the specified -55–150°C operating range, 39,295 reset or
out-of-range rejected. It uses actual vendor example signed conversions.
Both 6-byte SHT measurement and serial payloads undergo every single-bit
corruption (96 rejected), plus 12 AIR and 16 surface invalid records,
duplicate role/serial and stale sequence tests. All 32 synthetic presence
combinations keep compressor, host, HV, actual measurements and interlock
qualification false. **TMP117 register data has no equivalent payload
CRC; a valid but corrupted word can pass syntax**, explicitly tested.
No active firmware or device APIs in the code. No tests on physical hardware.

![Native existing port / external reference](sensor-reference.png)

## Reproduction (offline)

From this directory:
```sh
/usr/bin/python3 audit_native.py
python diagnostic.py
python plot_reference.py
```
The native audit opens only the A23 KiCad PCB; code creates JSON and a
reference drawing, not a board. No hardware or network commands run.
