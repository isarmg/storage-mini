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

## 后续：RT 频率设定与 L5 修正

R217 54.9 kΩ ±1% 0402 接 U9 第 4 脚 RT 至局部 AGND，F.Cu 1.840 mm 输入段和 1.094 mm 回流段，1 颗 0.30 mm 钻孔 / 0.60 mm 外径接 In1.Cu。按 [TI §8.3.5 式 (4)](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=18) 名义频率为 396.3 kHz，约 ±1% 电阻容差对应 392.4–400.2 kHz（控制器自身频差、调制未计）。这是以 TI 12 V / 400 kHz 官方参考设计为出发点的初值，不是闭环仿真或整板功率认证。

以原厂焊盘替换 L5 不适用的 XAL1030 预留为 Bourns SRP1038AA-4R7M 候选，详见 [功率级复核](BUCK12-POWER.md)。PCB 回读 208 个摆位、668 焊盘对象、31 铜线段、9 过孔，In1 地铜 48.7228 mm²；全板仍为 21 错误/38 警告、已接网未连接项 0。仅 QB1 的原占位库缺失警告随其 1 mm 位移改变坐标，未新增违规类型或实例；不代表整板布线完成。CPU 仍是 Intel 386H 迁移基线，未冒充 HX470。

VOUT、ISNS、COMP、VIN 旁路、MOSFET、栅极功率线、SW 功率铜面、输入/输出滤波、限流、环路补偿和完整控制线仍待原厂选型与布线/仿真。尚无电气上电/负载测试。

## 12/22 15:44：VIN 100 V 局部旁路与全板摆位清除既有错误

[TI 引脚表](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=4)定义 12 为 VIN，10 为 PGND。依据 §9.4.1.3，应缩小控制器 VIN–旁路–PGND 回路。采用 [TI 参考 EVM BOM C1/C7](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=16) 的 Murata GCJ188R72A104KA01D 候选，100 nF、100 V、X7R、0603；[Murata 原厂目录](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en)列出该系列厚 0.9 mm，模型按 0.95 mm 预留。C217 移至 U9 邻近背面，避开前面 SW/HO/LO 与 L5 的密集空间：
- U9.12→VIN 专用通孔 (121.25,90.40) F.Cu 0.750 mm，B.Cu 0.552 mm→C217.2。
- C217.1 B.Cu 1.864 mm→GND 专用通孔 (119.55,89.15)，接原 In1 局部地（实际面积48.7228 mm²，连通至 U9 裸焊盘及 PGND）。
- 新通孔均为 0.30 mm 钻孔/0.60 mm 外径，新增的局部 VIN 网仅连接 U9 和旁路；母线功率输入、主滤波阵列及 MOSFET 仍未连接。通孔与地层回流的实际寄生参数和 EMI 尚未验证，不能以几何短线代替瞬态测试。

另重新排列 U19 两颗上拉、C201、C202、C210、CBS2、C36、C216、L4 及 U5 四颗局部电容，使原有 21 项铜距、庭院和阻焊桥错误均消失；U5 四颗到目标引脚中心距离仍小于 3 mm。保持边框、76 mm 接口、CPU/内存与原有走线坐标不变。对这块真实板执行同版本规则 `kicad-cli pcb drc --all-track-errors --format json`，逐项按类型、描述、对象及坐标（忽略对象顺序）对照上一版：59→33 项，21→0 错误、38→33 警告，移除26项且无新增。重新打开并执行 `verify.py`：209 个摆位、670 焊盘对象、36 铜线段、11 过孔；已命名网络无未连接项。剩余警告包括未定型器件库/丝印，并非通过整板电气或制造审查；CPU 仍是 386H 基线，HX470 尚未具备球位与并发端口约束。当前 [正面](renders/front.png)、[背面](renders/back.png)、[顶层铜](renders/top-copper.png)、[底层铜](renders/bottom-copper.png)均由实际 KiCad PCB 导出。

## 12/22 17:18：匹配差分感测输入滤波与 VIN 旁路阵列

实看 TI [LM5149 §8.3.13](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=21) 和 [EVM 图7-1、BOM](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=15)，U9.20 ISNS+ 与 U9.21 VOUT 之间是差分电流感测放大器；EVM 两条 Kelvin 输入各串49.9 Ω（R16/R17），在控制器一侧跨接 33 pF C0G（C34，GCM1555C1H330JA16D）。本轮选择同样的49.9 Ω ±1% 0402 两颗、33 pF 50 V C0G 0402 作为局部滤波起点，不把原 EVM 的功率级直接套用。原 R205 感测占位迁到背面，与新增 R218、C218 对称放置。

| 支路 | 实际 F.Cu | 实际 B.Cu 至 C218 | C218 至串阻内端 |
|---|---:|---:|---:|
| U9.20→ISNS_FILTERED | 0.9828 mm | 1.0124 mm | 1.1140 mm → R205.1 |
| U9.21→VOUT_FILTERED | 0.9828 mm | 1.0124 mm | 1.1140 mm → R218.1 |

两颗孔 0.30/0.60 mm，电阻外端 R205.2/R218.2 尚未连接最终电流感测分流器或母线。名义差分滤波时间常数 (49.9+49.9)×33 pF=3.293 ns，不能当实际寄生/噪声实测；未来须加入完整 B.Cu 参考地、Kelvin 至分流器的匹配线。In1 已填局部地铜47.3065 mm²，保留原 PGND/AGND 连通，对新感测过孔避让；不声称该地铜已覆盖完整背面线路。

另外精确复核 EVM C26（VIN 脚12局部旁路）实际是0.47 µF 50 V；上轮 C217 的100 nF 100 V 是参考 BOM C1/C7 的高频候选，C1/C7并非脚12同位器件。保留 C217，并行增加 [Murata GRM188D72A105KE01](https://www.murata.com/en-us/news/capacitor/ceramiccapacitor/2023/1121) 1 µF 100 V X7T 0603 C219，目录标称厚1 mm，模型预留1.10 mm；两端分别同网连接 C217.1/2，B.Cu 1.700 mm。标称1.1 µF不等于 48 V 实际有效容量，直流偏置/公差/温度后仍需验证，功率主滤波未接。按8mm高度，4.0mm最大正面＋1.6mm PCB＋1.10mm背面=6.70mm，名义剩1.30mm，尚不含装配和导热公差。

实际 KiCad 重新生成/重开：212位置、676焊盘对象、50段铜线13孔；同规则 DRC 为0错误33警告（无新增/消除，各对象、类型、描述和坐标逐一对得上，已定义网络未连0）。不代表完整电路；原CPU仍386H迁移基线。
