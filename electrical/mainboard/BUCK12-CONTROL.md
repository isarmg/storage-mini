# U9 12 V 降压：局部偏置、反馈和接地

按 [LM5149 引脚表](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=4)、[表 8-1](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=20)、§9.4.1 和 [TI EVM 图 7-1](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=15)，在真实 KiCad PCB 上完成以下局部连接：

| 位号 | 连接 | 实际布线路径中心线长度 |
|---|---|---|
| C205，100 nF；TDK CGA2B3X7R1H104K050BB | U9 15 CBOOT → C205.2；U9 14 SW → C205.1 | F.Cu，分别 1.445 / 1.445 mm，SW 不接地 |
| C204，4.7 µF 10 V X7R；Murata GRM188Z71A475ME15D | U9 9 VCC → C204.2；U9 10 PGND → C204.1 | F.Cu，3.975 / 3.560 mm |
| C207，100 nF；同 C205 | U9 8 VDDA → C207.1；C207.2 → U9 7 AGND | F.Cu，1.741 / 1.932 mm |
| R203，49.9 kΩ ±1% 0402 | U9 6 FB → R203.1；R203.2 → C207.1（VDDA） | FB 3.234 mm，F.Cu；偏置跨越走线 0.732 + 2.542 + 0.700 mm，含两个 0.30 mm 孔的过孔，In2.Cu 段在 In1.Cu 地铜之下 |

C204、C207、C206、R203、R206 四周重新排布，避免不同网络交叉；两条旁路回路保持在 F.Cu。C204 的回路相较上一阶段有所延长，后续需结合实际 MOSFET 栅极电流、瞬态与 EMC 继续复核，不能以 DRC 代替实测。49.9 kΩ 为原厂表 8-1 的固定 12 V 设定，已非 EVM 默认外部分压；C204 使用 [EVM C25 原厂料号](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=16)。

依 [TI §9.4.1.5–6](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=59)，U9 7、10 在裸露散热焊盘 25 处通过顶层铜汇接（各 0.850 mm）；焊盘内 2×3 个 0.30 mm 钻孔、0.60 mm 外径的通孔接 In1.Cu 局部 GND 实心铜，实际填充面积 48.723 mm²，并避开 R203 的两个信号过孔。散热焊盘内过孔须按填铜/填孔封帽的制造能力及钢网适配来定型；板厂工艺尚未验收。该局部地铜不是整板系统地或完成的电源叠层，后续须扩展至功率级主地并核热、回流与 EMI。

## 实测文件检查（非上电测试）

- KiCad 10.0.8 重新打开实际 PCB：207 个摆位、666 焊盘对象、6 已命名网络、26 铜线段（F.Cu 24、In2.Cu 2）、8 个过孔。校验所有线段起终坐标/网络/层/宽度及过孔坐标、工艺尺寸、地铜包含关系；主板边框、USB-C、CPU、内存、背面摆位不变。
- 执行 `python3 electrical/mainboard/verify.py` 和 `kicad-cli pcb drc --all-track-errors --format json -o drc.json electrical/mainboard/SM128-mainboard.kicad_pcb`。本次局部无新增 DRC；全板 59 条已有违规（21 错误、38 警告），按类型、描述和坐标与上版完全一致。已定义网络的未连接项由 6 降至 0，仅指已命名网络；大量未命名焊盘与外形占位仍未接网，**不可以投板**。
- [现行正面渲染](renders/front.png) · [实际 F.Cu 铜层绘图](renders/top-copper.png)。3D 视图不直接展示阻焊下的铜。

VOUT、ISNS、COMP、VIN 旁路、MOSFET、栅极功率线、SW 功率铜面、输入/输出滤波、限流、环路补偿和完整控制线仍待原厂选型与布线/仿真。尚无电气上电/负载测试。
