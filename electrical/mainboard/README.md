# A43 主板布局评审

[双主板布局复核](../../placement-review/README.md) · [A43 PCB](SM128-mainboard-A43.kicad_pcb) · [候选 BOM 与坐标](a43-placement-bom.csv) · [背面调整明细](../../placement-review/host-moves.csv)。保留 A40 输入板与原生成器。新版由 placement-review/build.py 独立生成，94 个背件平移，未布线。

## A40 无布线基线 · 电池隔离余量

[原厂包高、真实正背斜图、全板后件高度审计和STEP](A40-BATTERY-ISOLATION-PLACEMENT.md) · [完整候选BOM](a40-placement-bom.csv)。三件U44/U45/U46从背面移正面，最高名义后件1.25→1.10mm；真实堆叠的电池名义上限Z21、隔离预留Z21–22，元件至隔离区上边界名义额外余量0.25→0.40mm；不等于实际麦拉片厚或绝缘资格。675封装/6003焊盘及所有旧网保留，无线路/过孔/铜区，DRC 0/415。现行 `place.py --output /tmp/a40-rebuild` 和 `verify.py`，历史 `--a39-only`。仍禁止投板/上电。

# A39 历史无布线主板 · C432 VDDIO邻近摆位优化

[原厂依据、实际三图、功能阻塞与验证](A39-LOCAL-VDDIO-PLACEMENT.md) · [完整候选BOM](a39-placement-bom.csv)。只平移原无网C432背面位置，距U16针42几何投影7.813→1.051mm；675封装、6003焊盘、98网/519赋网保持，0走线/布线孔/铺铜，KiCad实DRC 0/415预期未连，原真实STEP25实体零交。现行 `place.py --output /tmp/a39-rebuild` 与 `verify.py`；A38历史仍逐字重建。无真实球图与完整电路，禁止投板/上电。

# A38 历史无布线主板 · 右辅助稳压参考配套

[详细原厂依据、真实三图与验证](A38-AUX-REGULATOR-PLACEMENT.md)。新增22件DNP无网，675封装/6003焊盘，0段/0孔/0区，实际DRC 0/415。A38历史复现 `place.py --a38-only`、`verify_a38_layout.py`；历史A37 `place.py --a37-only`。禁止制造/上电。

# A37 历史无布线主板 · USB/EC去耦和高速覆盖

[原厂审计、BOM、真实渲染和验证](A37-USB-EC-PLACEMENT.md)。4件DNP无网，旧649件逐字保留，653封装/5959焊盘、0段/孔/区，DRC 0/415；历史A36可用 `place.py --a36-only --output /tmp/a36-rebuild`；现行 `place.py --output /tmp/a37-rebuild` 和 `verify.py`。原ESD及EPR未放行，禁止上电投板。

# A36 历史无布线主板 · 左48V EPR审计与13候选

[审计、完整BOM、实际正反面斜视和验证](A36-EPR-PLACEMENT.md)。新增13 DNP无网，原636件逐字不变，649封装/5951焊盘、0走线/0布线孔/0铜区，DRC 0/415。历史复现 `place.py --a36-only --output /tmp/a36-rebuild`，历史 `verify_a36_layout.py`；旧A35可用 `place.py --a35-only --output /tmp/a35-rebuild`，旧D3及EPR保护未放行，禁止投板/上电。

# A35 历史无布线主板 · 三层复位/边带和USB保护候选

[完整说明和原厂出处](A35-SIDEBAND-PLACEMENT.md) · [正面](renders/A35-placement-front.png) · [背面](renders/A35-placement-back.png) · [斜视](renders/A35-placement-iso.png) · [完整BOM](a35-placement-bom.csv)。新增44件，全部DNP、未赋网且不进入生产输出；原592封装、所有旧网络/板框/接口位置和原生非封装块逐字不变。共636封装（183正/453背）、5925焊盘；0段/0布线孔/0铜区。真实DRC 0/415预期未连。历史复现 `place.py --a35-only --output /tmp/a35-rebuild`，历史校验 `verify_a35_layout.py`。历史A34源可用 `place.py --a34-only --output /tmp/a34-rebuild` 重建，A34校验结果保留为历史。

# A34 历史无布线主板元器件布局

[完整说明](A34-UNROUTED-LAYOUT.md) · [完整正面](renders/A34-placement-front.png) · [完整背面](renders/A34-placement-back.png) · [完整斜视](renders/A34-placement-iso.png) · [全板BOM](a34-placement-bom.csv) · [变更坐标](a34-placement-delta.csv) · [实际验证](a34-layout-validation.json)。共592封装（179正/413背），5751焊盘，原98网、519赋网焊盘及UUID全部保留。删除1560线段、363布线过孔、33填铜区。现主板为0线段/0布线孔/0填铜区，物理DRC 0、415未连是预期。仅主板摆件，不投板不通电。历史所有布线说明不是当前状态。

# A33 历史主板元器件布局（铜已被A34清除）

[布局说明](A33-PLACEMENT.md) · [完整正面](renders/A33-placement-front.png) · [完整背面](renders/A33-placement-back.png) · [完整斜视](renders/A33-placement-iso.png) · [候选BOM](a33-placement-bom.csv)。592封装（248正/344背），5751焊盘对象。原A32铜、过孔、铺铜、原器件与机械边界保持；新增79件都未接网、DNP。

# A30 历史主板状态
[原厂49针REFCLK实际局部电路](A30-REFCLK.md) · [完整正面候选](renders/A30-refclk-populated.png) · [完整背面候选](renders/A30-refclk-populated-back.png) · [U10/U11实际铜层](renders/A30-refclk-copper.png)。485封装、5,463焊盘对象、1,678铜对象；U10/U11仍默认禁用DNP，未接真实时钟输入输出或EC。

# SM128-L50 共用主板 · HX470 P7

**历史热面优化（A34已清除主板铜）：** [三路保护器实际铜面、过孔与热仿真](../../thermal/tray-heatspread/README.md)。

**现行 BTB30：** 三母座中心距 30 mm，主板与盘板/三条FPC同步，详见[真实布局、CAD、验证](../../mechanical/fpc/BTB30.md)。旧 A25/A26 的 28mm 数据位置为历史；局部网络定义保留，现主板连铜已清除。

[A27 主12V局部实际PCB、磁件及安全准入](A27-MASTER12.md)。

[A26三路独立12V保护实际PCB与原理图](A26-HOST12.md)（第三母座、三路局部功率铜已完成；主级及线束未放行）。

[A24正反面优化及USB齐平内移](A24-LAYOUT.md) · [A23三组BTB及CPU/内存组整体前移](A23-LAYOUT.md)：BTB Y−55，CPU/LPDDR及相关器件前移8mm；[BTB120原三位置](BTB120-HOST.md)为历史。

[P7 接口及板框](P7.md) · [两口试装预览](renders/ports-fitted.png) · [KiCad 10 主板](SM128-mainboard.kicad_pcb) · [候选装配正面](renders/A27-master12-populated.png) · [DNP正面](renders/A27-master12-top.png) · [背面](renders/A27-master12-bottom.png) · [P7历史正面铜层](renders/top-copper.png) · [P7历史斜视](renders/iso.png) · [接口侧](renders/io-face.png) · [坐标清单](placement-review.csv) · [FP8 依据与偏差](P5.md) · [试排坐标](FP8-study.csv)

**以下为历史A26布局统计，仅供溯源，禁止制板或上电。** 全板454个位置，正面205、背面249。所有位置均带焊盘或孔，含 4 个安装孔和 8 个测试点。5,401 个焊盘对象含锡膏开窗等辅助图形。请保留同目录模型、封装库和 `fp-lib-table`。在 F.Fab / B.Fab 层查看位号。

[P2](P2.md) 完成 42 项，[P3](P3.md) 增加 8 项，[P4](P4.md) 增加 2 项，[P5](P5.md) 为最后一项 U1 增加 1,270 个候选焊盘，原 53 项均有试排图形。**U1 依据两份钢网图推算，无正式球号、无网络、无锡膏、禁装。** TMP 编号仅供位置核对，CPU 仍未通过封装验证。J7 改用 Molex 2166560109 候选。U8 试排 PI2DPX2020 线性重驱动器，无法直接替代 PS8835。两项均未接网并排除出 BOM 和贴片坐标。J3、J4 和 U8 均标为 DNP。

## 布局

- 122 × 122 mm 居中主体板框，两个沉板缺口和局部固定脚支撑耳，主体沿壳内轮廓内收 1 mm。四孔位置不动，外壳仍为 128 × 128 × 50 mm。上侧三组盘板BTB位置已设，原两组时钟保留，A26三路12V保护及母座已实布，三路数据针表/EC管理及主级仍未完成，中间保留高速扇出空间。左上 U26 为独立系统盘。
- U1 依照 [HX470 选型依据](HX470.md)和 [Framework FP8 参考机](https://github.com/FrameworkComputer/Framework-Laptop-13/blob/main/Mainboard/Mainboard_Interfaces_Schematic_AMD_Ryzen_AI_300_Series.pdf)暂用 40 × 25 mm 外形，中心 (−1.55, −19) mm。左右布置 2 相 SOC、1 相 SR 和 3 相 VDD。每相电感靠近 APU，背面留出本地旁路。U21–U24 为 4 × 24 GB LPDDR5X 目标，实装支持和球图待确认。原 [386H 球位核验](ballout/README.md)只供历史参考。
- 左侧排列充电、驱动和 EPR 保护，右侧排列辅助电源、12 V 降压、USB4/DP，下侧布置双输入选路、EC 和电池接口。背面安排 CPU、内存和电源去耦、充电互锁逻辑与测试点。
- [P7 高度预算](P7.md)采用 PCB 顶面 Z=25.10 mm。两只横装沉板母座中心距 76 mm，轴高 25.00 mm，端面 Y=63.00 mm；外孔 10.00 × 4.20 mm / R1.20。请将同名 .kicad_pro 和 .kicad_dru 与板文件一起打开。

## 验收与复现

`placement.json` 与 CSV 坐标以机壳中心为原点，X 向右，Y 向接口侧，单位 mm。两面统一沿正面坐标，KiCad 原点偏移 (+75,+75) mm。CSV 供评审，不能直接下发贴装。3D 模型表达占用空间，未纳入公差。

A34复现入口：用含 pcbnew 的 KiCad 10 Python 运行 `place.py --output /tmp/a34-rebuild`（原生无铜模板、固定位置清单、原元件元数据）。生成板与提交板逐字节一致。使用 `verify.py` 验证当前实际板；运行 `kicad-cli pcb drc --format json SM128-mainboard.kicad_pcb`，不要求未连为0、不执行覆铜。实际评审渲染入口 `render_placement_a34.py`。此前布线和生成脚本仅历史，不能作为当前复现入口。

历史阶段曾沿用 [充电](CHARGE-CONTROL.md)和 [12 V 控制](BUCK12-CONTROL.md)两处原局部铜线与 [AON 常供候选电路](AON-CONVERTER.md)，392 段、122 孔、3 处覆铜。按现有工程设置检查为 0 违规、已赋网 0 未连。未建立的网络不在检查范围内。尚缺处理器与内存球图、PCIe 拆分验证、接口定型、完整原理图和整板布线。

## 历史阶段（供溯源，当前状态以上方及最新章节为准）

### 第一批正式铜焊盘与周边摆位

- U6 TPS26750ASRSMR / RSM0032B、U7 TPD4S480RUKR / RUK0020B、U9 LM5149RGYR / RGY0024F：按各自的 TI 铜焊盘图生成封装，明确周边编号与散热焊盘。几何依据：[TPS26750A p.56](https://www.ti.com/lit/ds/symlink/tps26750a.pdf#page=56)、[TPD4S480 p.26](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf#page=26)、[LM5149 p.66](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=66)。LM5149 顶边和底边焊盘位于 X±0.75 mm，不能按侧边 0.5 mm 节距套用。钢网分窗是初稿；阻焊与散热过孔按制造规则及叠层完善。
- U19 [AT24C256C-SSHL-T](https://www.microchip.com/en-us/product/at24c256c) 是新增的 EPR 配置 EEPROM，32 KiB，标准 SOIC-8，I2Cc 目标地址 0x50；镜像、地址脚及电源接线待转入正式原理图。
- C201–C210、R201–R206 为新增的 16 个实际 0402 摆位：EEPROM、电源与 USB4 去耦，以及 LM5149 自举、反馈、补偿与电流采样滤波。它们还没分配网络，环路取值未定，右侧三个去耦位待按 PS8835、CCG8S 供电分区确认。
- 验证入口：`/usr/bin/python3 electrical/mainboard/verify.py`。除原有机械检查外，读取真实 KiCad 板核对三款 TI 封装的关键坐标、编号、面内铜不重叠、铜与锡膏分离及 EEPROM 8 个焊盘。保留 CPU 到硬盘 BTB 的走线区。此批未改 USB-C 开孔、外壳、盘组选项或电池区。

## 双输入选路与第二轮布局

- USB-C 外电和受保护电池各有独立 LM74800（U20/U25）与一组 100 V 共漏背靠背 MOSFET（QPS1/2 与 QBS1/2）。这是在 USB-C EPR 专用隔离和电池包保护板之后的 **SYS_VIN 选路**，不把两级保护合并，也不改变独立充电回路。按 [LM74800 DRR0012E 铜图](https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf#page=44) 和 [CSD19531Q5A §7.2](https://www.ti.com/lit/ds/symlink/csd19531q5a.pdf#page=10) 制作封装，后者实做同网共漏的带齿铜面；PCB 封装 5 代表封装并联漏极 5–8。
- 新增两组电荷泵/旁路、使能/欠压与过压分压位置。CAP 槽以直流偏置下的有效容量至少 100 nF 为前提。仍需为 48 V 档验证瞬态钳位后不超 LM74800 65 V 工作范围，按功率管 SOA 验浪涌、温升和带载切换；互锁、截止门槛、铜厚、保险和瞬态保护还没有生产定值。不能按 100 V 管额定值推断整个输入支路耐压。
- EEPROM 到 PD 控制器的摆件中心距由约 24.0 mm 减到 12.2 mm；P7 中 U8 与 J4 外形之间的名义前后间隔为 3.10 mm。重定时器去耦、接口 ESD、CCG8S 去耦和 12 V 反馈滤波一并挪近对应位置；这些是机械间距，不是布线长或信号完整性结果。母座最新边界见 [P7](P7.md)。
- CPU 到硬盘 BTB 的中央扇出带保持完整，增加自动禁占检查。正反、斜视、接口图仍由同一实际 KiCad 文件重新渲染。现阶段只有摆件、铜焊盘和局部验证，不做量产放行。

[背面去耦实查](ballout/REAR-DECOUPLING.md)以原厂球位和当前摆件同时检查四种未锁定的装配轴向。位置与实际电源球接近程度随轴向变化；板上焊盘数量及位置暂不变。

U14 TPS56637 的 RPA0010A 铜焊盘、阻焊和钢网按 [TI 原厂参考图第 29–30 页](https://www.ti.com/lit/ds/symlink/tps56637.pdf#page=29)生成。8 号 VIN 是一体三齿铜面，6、9 号各用双开窗；读回十个独立铜焊盘。该器件 VIN 工作上限 28 V，只能用在降压后的供电轨，不能接 48 V 原始输入。目前仍未接网或布线。可对照 [正面裸板焊盘](renders/top-copper.png)。

## 充电封装与缺件

U5 BQ25756 按 TI RRV0036A 的铜与钢网实装封装，并摆放 C211–C214；[按功能核对的缺件与占位](COMPONENT-REVIEW.md)。旧阶段背面和斜视图曾保留为参考；现均由当前PCB重渲。
U5 电流采样 R215/R216 和差分滤波 C215/C216 现已做真实局部Kelvin网络，见下方 CHARGE-CONTROL。

[实机拆解对照：主板双面贴装与屏蔽净空](DOUBLE-SIDED-LAYOUT.md)。当前背面净空以板位和电池分隔的实算为准。

## 整板功能分区复排

保留单板、原板框/USB-C 孔位参考与 CPU、内存和中央存储高速预留，根据实际 KiCad 焊盘重排 40 个位置：

- **充电**：U5 居两组对齐的半桥预留之间，电感脱离芯片旁的拥挤区域；把输入采样与电池端采样分开，分出两端的电容区。四个功率管仍为待定包络；去掉与充电件重叠的丝印。
- **12 V**：U9 不动，把两颗功率管预留移到驱动引脚这一侧；自举电容 C205 到 CBOOT 焊盘中心约 1.9 mm（摆位距离，不是走线长度）。将输入候选电容 C89/C90 与输出候选 C91/C92 分开。
- **双路电源输入**：两颗 LM74800 各向各自 MOSFET 对靠近 2 mm；共漏相向，电荷泵/旁路位置一起调整。
- **USB4/DP**：保持重定时器靠母座，调整 5 V 开关、ESD 和三颗低压旁路。母座与均热板之间已记录的机械限制不因本次摆位解除。
- **背面**：当前板位必须保留电池绝缘分隔；不在仅 0.2 mm 名义剩余里硬塞罩子。参考[用户给的 M4 Mac mini 拆机](https://www.chongdiantou.com/archives/1773398879729.html)，后续用实装电路与地回流划屏蔽分区，见[双面与屏蔽净空](DOUBLE-SIDED-LAYOUT.md)。

四区复排阶段仍有 30 处只有外形，0 条线；以 KiCad 回读检查同面碰撞、搬动的真实铜不交叠和已有通道预留。电气布线、功率回路和装配验证另做，不把摆位距离写成电气或 EMC 结果。

## 板载系统盘与局部净空

[U26 正面焊接 BGA 系统盘](BOOT-NVME.md)沿用一块主板，预留 16 × 20 mm 独立区域；原 BIOS SPI NOR U13 保留。充电功率管预留与内存之间的最小外形间隔从 0.30 mm 增至 1.35 mm，12 V 输出电容和电感分开。背面位置不改。此版为 208 个位置、31 处仅外形、0 条走线；新增 U26 未落实球位。

## 功能区净空复核

把左侧系统盘、待机电源和充电区分开，再将右侧 12 V 功率区整体与内存、CPU VRM 和 USB4/DP 分开。按本版实体外形，系统盘与待机的纵向空隙为 4.8 mm，待机与充电为 3.6 mm；12 V 与内存、CPU VRM、USB4/DP 的最近实体间距分别约为 3.85、2.30、4.34 mm。搬动的实际 KiCad 正面铜离板边至少 0.598 mm，并无与其他正面铜面相交。此为摆件外形和焊盘实核，不是布线距离、屏蔽罩装配或制造 DRC。背面及 76 mm 接口保持不变。

## 12 V 局部接网与首批走线

[U9 偏置、固定反馈和局部接地](BUCK12-CONTROL.md)给出已走通的局部网络和剩余电源阶段。上文“0 条线”描述各旧版摆位阶段；该阶段为 207 个摆位、31 处仅外形、26 段局部铜线、8 个过孔和一片 In1.Cu 地铜。现行 R217/L5 修正版为 208 个摆位、31 处仅外形、31 段局部铜线、9 个过孔和同一 In1.Cu 地铜。正面、斜视和裸铜图已更新。

12/22 后续：新增背面 VIN 局部旁路 C217 和两颗通孔；重新排布充电控制、EEPROM、USB4 及供电附近冲突件。真实板 209 摆位、670 焊盘、36 局部铜线段、11 过孔，DRC 59→33（错误 21→0，警告 38→33，无新增）。[原始验证与边界](BUCK12-CONTROL.md)。无完整原理图、无完整 netlist，不能将 0 个 DRC 错误当作可制造或 HX470 已迁移。

12/22 17:18 后续：实际新增匹配差分感测输入滤波与 1µF/100V VIN 并联候选，212位置、676焊盘对象、50段铜线13孔，0错误33警告保持原规则。感测串阻外端待真实分流器，不冒充功率级完成。[原厂依据与回读](BUCK12-CONTROL.md)。

12/22 后续：[8S LFP 充电 L4 选型与实装焊盘](CHARGE-INDUCTOR.md)：以真实 10µH/4mm 候选替换不符合 BQ25756 电感范围的 XAL1030，移开采样分流器焊盘；两端仍无网，电池充电与保护限值待硬件验证。

12/22 后续：[U5 充电限流、频率、Kelvin采样与共模滤波](CHARGE-CONTROL.md)：实际新增47段铜线/19孔，共217摆件、686焊盘、97段/32孔，原33警告无新增、0错误；CE的常供电与输入安全互锁、四开关功率级、电池温度和独立保护尚待完成。现有PCB仍为386H迁移基线。

12/22 后续：[U5 8S LFP 恒压反馈](CHARGE-CONTROL.md#1222-2150-8s-lfp-恒压反馈实布未放行上电)：R223/R224已按原厂FB/FBG网络实际接入；默认名义27.496V，新增15段/2孔，共219摆位、690焊盘、112段/34孔、DRC零错误/33旧警告。未连接电池温度与CE保护互锁，不能通电。

12/22 后续：[REGN、DRV_SUP 旁路与温度分压](CHARGE-CONTROL.md#1222本地-regndrv_sup-旁路及-ts-分压实布)：C212/C213及新增R225/R226实接U5，221摆位、694焊盘、132段/39孔，0错误/33条原警告；NTC、电池BTB、CE默认关断、外置驱动电源和独立保护尚未完成，MOSFET候选未实装。当前CPU仍386H迁移基线。正反面与斜视由本次实板重渲。

12/23 后续：[VAC旁路及硬件输入电压窗口](CHARGE-CONTROL.md#1223输入偏置及-acuvacov-窗口实布)：充电输入欠压/过压三电阻网络及100V旁路真实接网；225摆位、702焊盘、174段/46孔。DRC零错误、33条旧警告；输入隔离、功率级、BMS及实际温度探头仍待完成。

12/23 后续：[双高侧自举实布及驱动区布局](CHARGE-CONTROL.md#1223两组高侧自举旁路与驱动区重排)：C211/C214 100nF/25V 同面四个局部网络，重排旁路及功率管预留。225摆位、702焊盘、188实铜段/46孔，DRC零错误/33原警告（两占位库警告坐标更新），0已赋网未连接。完整功率回路和安全互锁仍未放行。

12/23 前一阶段：[QC1–QC4 原厂 PowerPAK 单管焊盘和两组半桥功率铜](CHARGE-POWER.md)：SW1/SW2、L4、ACN/SRP及PGND局部连接；四颗栅极未赋网，未完成独立驱动偏置、保护或输入输出去耦。225摆位、754焊盘对象、280实铜段/83孔，DRC零错误/29条既有警告。

12/23 前一阶段：[U5 四栅极及成对参考回流实布](CHARGE-GATE.md)：U5 四个驱动脚分别连接 QC1–QC4 pin4，新增内部成对参考；225封装、754焊盘对象、316铜段/94孔，DRC 0错误、29旧警告。仍需完成安全互锁、独立驱动电源与保护；未放行上电。

12/23 最新：[输入/输出局部陶瓷去耦实布](CHARGE-CAPS.md)：四个1206确切料号及新增两个0603，两个电源轨真实连接、六个PGND过孔，227封装/758焊盘对象/327铜段/100孔，零DRC错误、29条旧警告；[独立安全互锁设计候选](CHARGE-INTERLOCK-DESIGN.md)已核原厂资料但未实布。大容量去耦和保护仍未完成，不得上电。

### 2026-12-24 AON 局部监督锁存

[AON-LATCH.md](AON-LATCH.md) 记录新增独立欠压监督、双施密特输入及ARM故障清锁存的真实 PCB 布线；不接实际CE、输入隔离或BMS，禁止制板、连接电池或上电。

[CHARGE-CE.md](CHARGE-CE.md)：实际 U5 CE 下拉与AON局部偏置、原厂Q42焊盘及默认DNP两域信号参考。许可、独立输入隔离和实际BMS仍未接，禁止投板或上电。
