# A27 · 12 V 主降压局部电源、实际限流回路和默认停机

**现行设计负载30W CPU、12×8W SSD**：[新版电气预算与限制](A27-8W-30W-BUDGET.md)，[30W/8W热仿真](../../thermal/TARGET30-8.md)。下方7W基准保留对照。

**禁止制板、接电池或上电。** 本批是 A26 三路实际盘板电源的上游局部工程候选，不是完成的 12 V 主级或电气放行。已按用户BTB30 30mm中心距正式合并，在父30ee3121上独立真实验证，主板和硬盘板母座/三数据FPC位置均保留。10°C 恒温顶盖与 PCM 热仿真只能作为边界条件筛选，不使电路功耗或热态合格。

## 实际新增电路和位置

- U9 LM5149RGYR 原厂 19号 EN 接背面 R501=10kΩ 下拉及 R502=1kΩ 串联许可端；R502 外端为独立局部 `BUCK12_PERMIT_LOCAL`，没有连接未经核定的 EC 引脚，没有擅自授权。实际 U9、R501/502、QB1/2、L5、RS1 全部 DNP。下拉装上而许可端断开时为默认低；不能把 DNP 本身当作真实电气下拉。
- 18号 PFM/SYNC 与16号 VCCX 均真实接地，默认 FPWM、无外部同步/偏置，避免把浮置同步端当成许可。FPWM 暂为默认可复核候选；低负荷效率与反向电流需重新验证，三路盘板 True-RCB 保持。
- HO(13)、LO(11) 实际连接到原 onsemi 488AA QB1/QB2 的4号 Gate。**Gate 已接网不是开关功率回路完成**：QB1/2 的 S/D 及 L5 SW 端仍未接网；U9 CNFG、PG/SYNCOUT、EXTCOMP 等未完整定型，电源回路、电源许可信号和故障监测尚未放行。
- 原 RS1=5mΩ±1% 保留，1号上游对 R205 外端、2号下游对 R218 外端真实接网；两条 In7 Kelvin 线路长中段平行约0.55mm中心距、0.2mm铜宽，后级两个 Kelvin 过孔在 In4/In6 各有真实禁止铺铜区域，避免同网过孔提前接到大电流公共母线。两端分开引至分流器铜，旧49.9Ω/33pF差分滤波原路径保持。此为真实双端器件 Kelvin 布局，不等同四端器件或最终噪声准确度。
- L5 换 [Bourns SRP1238A-6R8M](https://www.bourns.com/docs/product-datasheets/srp1238a.pdf)，6.8µH±20%、25°C DCR最大24mΩ、典型9A（40°C温升）及18A（电感下降20%）。原厂焊盘总宽14.2mm、内距8mm、焊盘5.0mm高，实际每焊盘3.1×5.0、中心±5.55。14×14×3.5mm 保守包络位于(37.8,23.0)，不把系列名称“1238”误认为高度；VC下名义净空1.4mm。原 C89/C91/C92/R206 四个无网预留仅为容纳新原厂磁件做局部避让，功能、已铺铜、其它器件未动。L5 与 U16 USB4/DP 最短体间距2.95mm（低于历史布局4.3mm预留，非DRC规则；热耦合和真实屏蔽需验，不虚称无影响）；与内存仍≥3.8mm，其他12V器件保留旧USB区间要求。
- L5 冷端1号→RS1上游1号已有实际双 In3/In5 填铜及两端各3个0.8/0.4mm过孔；不做假SW铜。第二端和三路电源连接已有A26真实路径。

[真实PCB](SM128-mainboard.kicad_pcb) · [候选装配正面](renders/A27-master12-populated.png)（临时显示DNP与3组BTB，不代表实装） · [实际DNP正面](renders/A27-master12-top.png) · [背面](renders/A27-master12-bottom.png) · [物理引脚原理图](SM128-A27-master12.kicad_sch) · [逐针表](a27-master12-power-pins.csv)。

## 电流、磁件、MOS 与动态限制

[实际铜与最坏参数筛选](a27-master-power-budget.json) 使用标称396.3kHz，RT+1%并加10%频率筛选裕量约353kHz（不是原厂在此RT的保证），6.8µH ×0.8容差×0.8额外下降=4.352µH。保留原5mΩ，不通过降阻扩大电流。依据 [TI LM5149 6.5/7.5、8.3.8–8.3.10](https://www.ti.com/lit/ds/symlink/lm5149.pdf) 49–73mV阈值、65ns典型传播；依据 [Vishay WSLP2512](https://www.vishay.com/docs/30122/wslp.pdf) 5mΩ级±110ppm/°C，100°C情景及±2mV检测误差筛选，峰值门槛约9.23–15.28A。65ns只是典型值，短路最大过冲未验证。48→12V的5.5A筛选峰8.43A、相对最坏低门槛约0.80A；L5 RMS约5.75A、100°C铜损约1.03W，未计AC损耗及封闭壳热态。A26三层满盘约103–104W、不含CPU与主降压；新磁件后低母线满盘峰仍约12.08A，不能用9.23A最低门槛保证，更不能认为100W电池能够满载12盘。磁件18A典型20%降感与最高阈值、短路过冲需实际温度数据；9A温升是原厂规定测试条件而非装机持续额定。

现保留的 [QB1 NVMFS6H858NL](https://www.onsemi.com/download/data-sheet/pdf/nvmfs6h858nl-d.pdf)/[QB2 NVMFS6H848NL](https://www.onsemi.com/pdf/datasheet/nvmfs6h848nl-d.pdf) 为80V参考MOS；25/11mΩ分别是在4.5V特定电流、室温脉冲条件的最大值，内部VCC/自举保守可低至3.6–3.8V，**不满足4.5V保证条件**。功率筛选中的 4.5V /25°C 损耗、20ns开关时间仅条件情景，非最坏热；不锁型号为已合格生产件。不应仅以逻辑阈值推导导通阻值。后续考虑 [ADI LTC3895](https://www.analog.com/en/products/ltc3895.html)（140V工作、5–10V可编程驱动并保留精密电流采样）或 [TI LM5116](https://www.ti.com/product/LM5116)（100V电流模式、不同采样拓扑和驱动），需要独立原理图/新PCB，不直接代换本 U9。LM5149 当前保留真实控制和采样局部。

输入端交流RMS电流、稳压环路与瞬时负载、原厂电容直流偏置和有效总容量待验。本次 C89/C91/C92 是原占位，**不是输入/输出储能组已连接**。TI的48→12V/8A EVM 四个4.7µF输入、四个22µF输出不能用原有两三个1206占位冒替。真实高侧S、低侧D、L5 SW、低侧地、近处高频电容要重新组合形成低面积开关环路，当前不为了连通图而拉长大面积SW铜。输入EMI/瞬态钳位、CNFG/补偿、PG/故障及各盘板 EC 实际接口也仍是明确阻塞。

## 分时逻辑（非EC固件，不上电）

`power_policy_a27.py` 只计算将来许可边界：硬件未合格、源合同未确认、温度无效、PG不成立或已有锁存故障，预算立即为0。若将来全部资格完成，初始模拟电流上限5.5A（11.4V母线62.7W）；100W电池情景、CPU及其他系统预留45W、额外安全预留10W、主级假设90%效率时，仅剩40.5W盘板母线预算，即约一层4盘7W峰值情景，不是电池模式整机合格。逐个盘位启动、前一盘稳定且功率/热余量已确认之后才考虑下一个；正常关机先结束I/O并刷新再关断；真实硬件过温/过流切断不等待软件，故障须独立重新确认而非自动无限尝试。不能以软件预算替代独立保护。当前硬件不合格时准入为0W。七条模型单测只证明边界逻辑，不证明 EC 端或固件存在。

## 独立复查

- [原对象、真实新铜与DRC](a27-master-validation.json) · [DRC](a27-master-drc.json) · [实际原理图XML一致性](a27-master-schematic-validation.json)。
- [当前30mm BTB实际装配STEP碰撞检查](../../mechanical/fpc/a27-master-fit.json) 使用正式BTB30真实STEP及7个变更件包络。保持原机壳、盘板VC及三数据FPC，不声明两端功率柔板已完成。
- `/usr/bin/python3 electrical/mainboard/place.py`；`kicad-cli pcb drc --format json ...`；`/usr/bin/python3 electrical/mainboard/verify.py`；`verify_master_a27.py OLD_PCB NEW_PCB DRC_JSON`；`schematic_master_a27.py` + KiCad XML export + `verify_schematic_master_a27.py`；`power_budget_master_a27.py`；`python mechanical/fpc/verify_a27_master_fit.py BTB30_REPO A27_PLACEMENT`；`render_master_a27.py`。
