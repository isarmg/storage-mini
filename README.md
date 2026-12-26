# Storage Mini · SM128-L50

**[双主板布局复核](placement-review/README.md)** · [整体到局部分析](placement-review/analysis.md) · [交互对照图](placement-review/layout.html) · [Storage A43](electrical/mainboard/SM128-mainboard-A43.kicad_pcb) · [制冷底座 A25](cooling-dock/control-placement-a25/DOCK-CENTRAL-PLACEMENT-A25.kicad_pcb)。保留 A40 与 A23 原版。新版本分别平移 94 和 37 个器件，原板框、接口、布线和连接关系不变。仅供布局评审。

**[主机PD入口A25原厂额定与实板只读审计](electrical/pd-input-a25/README.md)**：现A39的J3/J4及被审计主电源保护器件全部未赋网，实际原生675件6003pad/0走线/孔/区不改变。原厂U7 TPD4S480有电0–51V推荐/63V绝对、失VPWR仅24V；D3 SMAJ54A最大87.1V钳位超界，候选Semtech摘要63V仍无正余量，JAE确切料号20/48V冲突，VBIAS新100V 68nF C0G仅比较、不同封装。原A27满盘筛查167.6W且主级限制，即使240W合同也不能证明全12盘可用。根实际原厂三PDF及原生JSON逐字复验；仅研究，不选型放行、不修改PCB或装机、制造、上电。

**[主机PCIe独立根端口及BTB逐层A26审计](electrical/pcie-topology-a26/README.md)**：AMD HX470仅已证16条PCIe lane，12块x1数据盘加Gen3 x2系统盘至少14 lane、13个独立根端口，尚无原厂矩阵证明。相关Strix公开参考源码仅描述12外部别名、参考板最多7个候选端口，不能当作HX470上限。真实三层BTB逐层36个单点，合计108个高速及边带未桥接实例；当前仍仅布局，0线路，不改任何板、不投板、不上电。

**主板A42只读12V旁路容量/电压资格审计：** [45个未锁0.95mm背件逐位号、原厂证据和采购门槛](electrical/mainboard/bypass-audit-a42/README.md)。真实仅6件1µF/25V/X7R已定义网且均DNP，39件仍TBD/无网。旧A26 Murata候选原厂最大T为0.90mm；TPS25947原厂瞬态OUT建议大于1µF，25V额定两倍筛选仅至实际Vin=12.5V；TDK同规格典型曲线12V约0.63µF，仅示例非Murata/最坏保证，不批准代换。原PCB、位置、BOM、机械与网全部不变，未投板、不上电。

**主板A41只读后件高度审计：** [真实PCB逐件与原厂最大高度证据](electrical/mainboard/height-audit-a41/README.md)，460个后件中原A40已有11、此次新增71个包高数值证据，378个未逐件确认；18个名义1.1mm均获高度证据，已核最大1.1、名义隔离区外余0.40mm但未计装配公差。U42条件、Q43网页原PDF未取得原始字节明确；主板、全部器件/固定位置、机械、网和0线路均不变，不投板、不上电、不宣称整机合格。

**最新主板A40：** [电池隔离余量优化、后件高度审计及原厂最大包高](electrical/mainboard/A40-BATTERY-ISOLATION-PLACEMENT.md) · [正面](electrical/mainboard/renders/A40-placement-front.png) · [背面](electrical/mainboard/renders/A40-placement-back.png) · [斜视](electrical/mainboard/renders/A40-placement-iso.png)。仅三个原U44/U45/U46高件由背移正；后件最高名义1.25→1.10mm，原机械源电池Z2–21，隔离预留Z21–22，名义额外余量0.25→0.40mm。实DRC 0/415、675/6003，0线路/孔/铜区，原机械不改。原STEP无电池/麦拉实体，449个后件未逐一核原厂最大高度，不能视作电池绝缘/整机资格。仍不投板、不上电。

**历史主板A39：** [右PD控制器C432邻近摆位](electrical/mainboard/A39-LOCAL-VDDIO-PLACEMENT.md) · [正面](electrical/mainboard/renders/A39-placement-front.png) · [背面](electrical/mainboard/renders/A39-placement-back.png) · [斜视](electrical/mainboard/renders/A39-placement-iso.png)。原C432背面移动，至U16针42几何投影7.813→1.051 mm；675封装/6003焊盘/98网/519赋网保持，0走线/路由孔/铜区、实际DRC 0/415预期未连；源生成可逐字复现A39与历史A38。仍仅布局，不投板、不上电。

**历史主板A38：** [三路辅助稳压本地电容及设置候选布局](electrical/mainboard/A38-AUX-REGULATOR-PLACEMENT.md) · [正面](electrical/mainboard/renders/A38-placement-front.png) · [背面](electrical/mainboard/renders/A38-placement-back.png) · [斜视](electrical/mainboard/renders/A38-placement-iso.png)。675封装/6003焊盘，旧653件及98网/519赋网焊盘原样保留，新22件均DNP；0走线/路由孔/铜区、DRC 0物理/415预期未连。仅元件布局，未验证实际CPU电源要求、PD/EPR及USB4，不投板/上电。

**历史主板A37：** [右USB-C/DP与EC四个本地去耦候选及覆盖审计](electrical/mainboard/A37-USB-EC-PLACEMENT.md) · [正面](electrical/mainboard/renders/A37-placement-front.png) · [背面](electrical/mainboard/renders/A37-placement-back.png) · [斜视](electrical/mainboard/renders/A37-placement-iso.png)。653封装/5959焊盘，原649件完整不变、0线/孔/区，实板DRC 0/415预期未连；原高速ESD仅10Gbps，USB4及EPR安全未验证，禁止上电投板。

**历史主板A36：** [左48V EPR安全审计与13个DNP候选](electrical/mainboard/A36-EPR-PLACEMENT.md) · [正面](electrical/mainboard/renders/A36-placement-front.png) · [背面](electrical/mainboard/renders/A36-placement-back.png) · [斜视](electrical/mainboard/renders/A36-placement-iso.png)。649封装/5951焊盘，原636件完整不变、0线/孔/区，实板DRC 0/415预期未连。旧D3钳位、EPR上电时序与母座确切额定尚未通过，严禁上电和投板。

**历史主板A35：** [补齐三层盘板复位/管理边带、右USB-C端口保护候选布局](electrical/mainboard/A35-SIDEBAND-PLACEMENT.md) · [正面](electrical/mainboard/renders/A35-placement-front.png) · [背面](electrical/mainboard/renders/A35-placement-back.png) · [斜视](electrical/mainboard/renders/A35-placement-iso.png) · [完整器件清单](electrical/mainboard/a35-placement-bom.csv)。新增44个物理候选（8芯片/9电容/27电阻；正4背40），共636封装/5925焊盘、原592件及98网/519赋网焊盘不变，0走线/0布线孔/0铜区；实板DRC 0违规/415预期未连，装配名义无干涉。仅摆件，不可投板/通电。

**历史主板A34：** [清除所有主板布线、全面优化摆件](electrical/mainboard/A34-UNROUTED-LAYOUT.md) · [完整正面](electrical/mainboard/renders/A34-placement-front.png) · [完整背面](electrical/mainboard/renders/A34-placement-back.png) · [完整斜视](electrical/mainboard/renders/A34-placement-iso.png) · [全板器件清单](electrical/mainboard/a34-placement-bom.csv)。删除1560线段、363布线过孔及33填铜区，现均为0；393个元件位置/角度/板面调整，69个低器件转背面。592封装/5751焊盘与既有98网519赋网焊盘原样保留。物理DRC为0违规，415未连为预期。主板仅布局，不可上电、不投板；盘板及机械不变。

**历史主板A33：** [仅器件布局，正反面新增79件](electrical/mainboard/A33-PLACEMENT.md) · [完整正面](electrical/mainboard/renders/A33-placement-front.png) · [完整背面](electrical/mainboard/renders/A33-placement-back.png) · [完整斜视](electrical/mainboard/renders/A33-placement-iso.png)。592封装；原1923铜对象、33区及513旧封装保持原样。DNP摆件视图不是实装或电气完成。

**历史主板A32：** [实际LM5149主12V配置、外补偿及PG健康读回](electrical/mainboard/A32-MASTER-CONTROL.md)。[正面](electrical/mainboard/renders/A32-master-control-populated.png) · [背面](electrical/mainboard/renders/A32-master-control-populated-back.png) · [局部F/In1/B真实铜](electrical/mainboard/renders/A32-master-control-copper.png)。原5.5A策略、DNP和默认禁用保持，不可上电。

**历史主板A31：** [真实独立5V和两路低噪声3.3V时钟供电候选](electrical/mainboard/A31-CLOCK-POWER.md)。[正面](electrical/mainboard/renders/A31-clock-power-populated.png) · [背面](electrical/mainboard/renders/A31-clock-power-populated-back.png) · [真实局部铜](electrical/mainboard/renders/A31-clock-power-copper.png)。维持DNP默认禁用，未接保护上游/EC许可，不可上电。

**历史主板A30：** [U10/U11原厂49针真实局部时钟供电、地铜和去耦](electrical/mainboard/A30-REFCLK.md)。[当前正面](electrical/mainboard/renders/A30-refclk-populated.png) · [背面](electrical/mainboard/renders/A30-refclk-populated-back.png) · [实际局部铜层](electrical/mainboard/renders/A30-refclk-copper.png)。仍DNP，不可上电。

**现行层间铜桥：** [每层一个最大连通面积一体式铜框，真实STEP及热仿真](mechanical/fpc/unified-bridge/README.md)，替代原三独立纵向窄铜桥；三片122mm均热板及硬盘、BTB坐标不变。

**历史已删除主板散热铜面（旧热仿真不适用于现行A34）：** [U27/U28/U56真实填铜、24过孔、复算温度](thermal/tray-heatspread/README.md)。

**现行设计功率：CPU30W、每盘8W共12盘、顶盖10°C。** [历史热仿真（A34无主板铜，需重验证）](thermal/TARGET30-8.md) · [新电气预算及未放行条件](electrical/mainboard/A27-8W-30W-BUDGET.md)。CPU铜板+相变片、铜桥/VC相变片。

**现行 BTB30：** 三母座中心距 30 mm，主板与盘板/三条FPC同步，详见[真实布局、CAD、验证](mechanical/fpc/BTB30.md)。旧 A25/A26 的 28mm 数据位置为历史；局部电气网络定义保留，A34所有主板连铜已删除。

**main 唯一主机平台：128 × 128 × 50 mm，2 mm 外壁，电池底置，平放主板，三层可更换 M.2 硬盘板（每层4块、4 mm盘层、2 mm均热板）。** 硬盘板是同一主机的两种选项，不是两套主机架构。旧的 [104 mm 主机](https://github.com/isarmg/storage-mini/tree/archive/104-main-before-128) 与 [E1.S 旧支系](https://github.com/isarmg/storage-mini/tree/archive/e1s-main-before-104) 仍在归档分支。

| 硬盘板 | 目前确定的配置 | 未完成 |
|---|---|---|
| M.2 | 2280，每层4纵，共12块；每层 12 V→3.3 V | 母座插合、TIM、4 mm层高、实板高速验证 |
| E1.S | 5.9 mm 薄型，保留旧双层、6mm层高独立待验证方案，平面每层3块；各槽原生 12 V | **尚未验证能装进 6 mm 层高**，硬盘板需要端部连接器布局、料号与公差复核 |

- [A27 主12V局部电路：真实磁件、Kelvin与默认停机](electrical/mainboard/A27-MASTER12.md)
- [A26 主板三路独立12V供电实布、局部原理图及线束边界](electrical/mainboard/A26-HOST12.md)
- [A25 真实12V→3.3V及四盘独立保护](storage/pcb/M2-A25-POWER.md) · [真实局部STEP](mechanical/fpc/A25-122-VC-three-bridge-stack.step)
- [128 mm 外壳 CAD](mechanical/enclosure/README.md) · [双方案与机械剖面图](mechanical/layout.png) · [机械尺寸](mechanical/README.md)
- [硬盘板与 CPU 直连](storage/DRIVE-BOARDS.md)
- [M.2 与 E1.S 盘板 KiCad 初稿](storage/pcb/README.md) · [装配投影与干涉位置](storage/pcb/fit.png)
- [电池、12 V 和两类盘板](electrical/POWER.md) · [工程选型](BOM.csv)
- [验证方法](verification/README.md) · [配置](design.json)

PCIE 不用交换芯片，走高速排线，两端 BTB；12 V 经独立电源线，不让高速信号线束承载整机供电。外壳两只 USB-C 横装沉板，中心距 76 mm，均在 Z 25.00 mm。A34为可复算的无布线主板布局，非完整电气或量产放行；已有A25硬盘板与A26主板三层102mm G4正面SMT短盘板、一体式铜框与三路FPC名义检查；整机装配、完整Gerber及实测数据仍未验证。

本地复核：`python -m unittest discover -s verification -v`。重画图：`python mechanical/draw.py`（CadQuery、matplotlib、Pillow + Noto Sans CJK 字体）。

## 独立轮廓与制冷底座

- [Mac Enclosure Profiles](mac-enclosure-profiles/README.md) 是 Mac mini / Studio 的基准轮廓：原始输入、G4/七次 Bézier 源码和[发布版 CAD](mac-enclosure-profiles/releases/v2.0.0-beta.2/CONTENTS.md)。
- [Mac Studio G4 制冷底座](cooling-dock/README.md)：现行200 × 200 × 92 mm，无脚垫、左进右出，左右40排Ø1.5 mm孔阵，横置QX19/竖置电源和精确原生XBF；历史100 mm及Aspen H28试装另见记录。底座是独立项目，现行128 mm主机与冷板尚未联合验证。

## 96 GB 主板

[KiCad 摆件板、正反面及斜视图](electrical/mainboard/README.md) · [A24 正反面优化及USB齐平](electrical/mainboard/A24-LAYOUT.md)。**现选 AMD Ryzen AI 9 HX 470（FP8）**，96 GB LPDDR5X、12 个可换 NVMe＋1 个板载系统 NVMe、无 PCIe switch 的新目标（13个独立根端口、第三组BTB已试排DNP，未赋网）。[选型和资料核验](electrical/mainboard/HX470.md)。HX470 P5 已为原 53 个机械占位全部试排候选封装。[U1 的 1,270 个焊盘](electrical/mainboard/P5.md)按同封装钢网反推，未取得 HX 470 正式电气球表，禁装。J7 试用 Molex 电池座，U8 为禁装的线性重驱动器备选，原 PS8835 仍缺球图。[P7 双横口](electrical/mainboard/P7.md)采用居中 122 × 122 mm 主体板框、两个沉板缺口；A24底边齐平、母座内移0.2mm，接口禁装。[侧壁双横向通孔](mechanical/enclosure/P7/SM128-P7-enclosure.step)采用 10.00 × 4.20 mm / R1.20 紧凑开孔，保留外壁原曲面。[坐标与封装清单](electrical/mainboard/placement-review.csv)可供核对。历史主板局部布线已按要求全部清除，只保留焊盘与网络定义，禁止投板。

[系统接口、DP/USB-C 与供电功能原理图](electrical/interfaces/DESIGN.md) · [接口放行检查](electrical/interfaces/acceptance.csv)

### A28 局部主12V电容组（DNP）
[原厂选型、实际PCB回路、容量/分流计算及未放行事项](electrical/mainboard/A28-BULK12.md)；[实际物理焊盘原理图](electrical/mainboard/SM128-A28-master12.kicad_sch)，[旧版回归](electrical/mainboard/a28-bulk-validation.json)。5颗100V输入、3颗25V输出实际连铜，保留三层独立保护及30mm BTB。非完整开关功率级、不放行通电；此前机械/热桥不变。

### A29 主12V半桥实际功率网（DNP）
[真实焊盘、SW/输入/返回铜、限流与未放行条件](electrical/mainboard/A29-HALFBRIDGE12.md)；[主级物理原理图](electrical/mainboard/SM128-A29-master12.kicad_sch)；[原PCB对象回归](electrical/mainboard/a29-halfbridge-validation.json)。QB1/QB2与L5实际连接新增C503、19只填孔铜帽过孔；主板原BTB和机械不变。局部半桥连铜不等于上电、电源完成或12盘满载资格。
