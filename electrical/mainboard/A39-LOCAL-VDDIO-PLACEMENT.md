# A39 主板独立候选：右USB-C U16 VDDIO邻近摆位优化（未合并）

主机原A38源基线：isarmg/storage-mini 93252ae1b3e3113208e2434aa286a3ae65221a8d（后续制冷底座文档提交不改变主机输入）；实际A38板Git blob 5e53dd4d0924c4c69defa6ea2f6b074a4d708fa4。通过读取原板、原主板候选BOM、原项目规则、各82个项目专有封装库及真实旧壳/统一铜桥STEP进行验收。保持主机与制冷底座独立，**没有新走线、布线过孔、铺铜、电池结构或外壳变更，不投板、不通电。**

## 本轮具体优化

A37文档曾明确右PD控制器 U16 CYPD8125-48LDXI 的 VDDIO针42候选C432约8mm远，后续应改善。本次直接移动原来未赋网的背面C432，而不是增加重复电容或修改未知电气网络。

Infineon [CCG8S Rev.G原厂资料](https://www.infineon.com/assets/row/public/documents/30/49/infineon-ez-pd-tm-ccg8-usb-type-c-port-controller-datasheet-en.pdf) Table 2给出QFN-48针23/42为VDDIO，GPIO供电并规定板级VDDD/VDDIO连接；Table 4 SID.PWR#9列V5V、VSYS、VDDIO、VDDA电源1µF去耦参考。具体候选[TDK C1005X5R1V105K050BC](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1005X5R1V105K050BC)，EIA0402，1µF±10%、35VDC、X5R（±15%，−55至85°C），长1.00±0.05、宽0.50±0.05、高0.50±0.05mm。现有C432原封装C_0402_1005Metric、现有原值“USB supply bypass TBD”，原2焊盘均无网，既有非DNP属性不改，不将候选变成生产料号。实际焊盘0.56×0.62mm，内间距0.40mm；TDK给出PA/PB/PC推荐范围，仍需按原尺寸图逐项核对装配工艺及偏压后的有效容量、全温容差，不能声称当前焊盘已签核。绝不把1µF标称直接等同于有效容量。

| 项目 | A38 | A39 |
|---|---:|---:|
| C432 PCB坐标（相对于75,75原点，mm） | (39.00,34.00) | (31.25,32.50) |
| KiCad绝对坐标（mm） | (114,109) | (106.25,107.5) |
| U16针42投影坐标（绝对mm） | (106.2,108.55) | 不变 |
| C432中心至针42几何投影距离 | 7.813mm | 1.051mm |
| C432板面、角度、高度 | 背面0°、0.55mm | 不变 |
| 最近同面native courtyard外包矩形间距 | — | 0.49mm至C430 |
| C432与电池平面名义间隙 | 0.95mm | 0.95mm |
| 新增零件 | 0 | 0 |

几何中心距离缩短86.55%，**不是实际走线长度、过孔路径、去耦阻抗或回路面积**。C432背置符合低件优先背面的设计方向；未完成供电连接、回流、叠层、去耦有效值、上电时序。现有C430 (VCCD) 0.75mm、C431 (VSYS) 1.092mm、C433 (VDDIO23) 2.311mm、C434 (V5V) 1.235mm、C210 (VDDA) 2.610mm、C860 (VDDD, 正面4.7µ候选) 1.801mm，仅为既有预留与对应针投影的几何位置；其他原器件未移动。

## 实际物理和源文件检查

- 原KiCad板文字只有C432的全局(at)行发生修改；其余674个原封装完整逐字不变，所有其它原生块（边界、规则、网络、层）逐字不变。反向恢复其(at)值可恢复原板完整内容。675封装UUID及6003焊盘UUID、全部属性、焊盘号、焊盘尺寸/层及网络完全保留。C432两个无网焊盘仅作刚体平移。
- 前212/背463，10层、1.6mm板厚。仍98个有赋网网络、519个已赋网焊盘，其余不是接通；0 track/0 routing via/0 zone。A38、A39原生KiCad 10.0.8 DRC各0违规/415未连，未连项的对象UUID集合逐项一致；DRC遇未连的CLI退出码5是预期而非电路合格。原项目自定义规则及全部原封装库均用于两次实际检查。未修改原有USB B排等专用0.30mm名义边缘规则。
- 盘板三BTB J1/J8/J2，既有中心X−30/0/+30，Y−55，相邻30mm；USB J3/J4中心距76mm，保持完全一致。名义PCB基准轮廓122×122、外壳128×128×50，保留原USB局部边伸至Y61.9mm；native完整板边包络约122.05×122.95mm（含实际边轮廓线宽），不是把板框改大。
- 采用原真实统一铜桥全栈STEP（SHA e82a2a69...）及原P7壳STEP（SHA 34c309b5...），共25个实体，前后位置均使用较TDK最大外形更保守1.2×0.7×0.55mm名义盒体。C432位于Z22.95–23.50mm，所有可能相交实际STEP实体的精确布尔交体积为0。该位置未改高度；距名义Z22电池平面0.95mm。背面全板最高件1.25mm，对该平面的保守最小名义间隙0.25mm，正面最高件4mm距名义Z30均热板余0.9mm。**无论局部/全板均不等于1mm麦拉绝缘、实际公差/电池热膨胀或装配压缩已验证。** 如果按零件表面要求足额1mm麦拉物理间距，现存高度局部可能不足，应由堆叠实体及绝缘材料厚度、公差复核；本轮不改变旧壳体、板厚或均热件。
- Native courtyard bounding rectangle与全部同面其他元件及四个原安装孔做保守包络检查，最近0.49mm，且矩形四角在真实基准边界内。不是最终SMT工艺可制造性结论。

## 其它实质缺件/拥挤区域（不为图更满添加假器件）

实际主板U1候选1270临时pad、四颗LPDDR每颗315候选pad、PM971 291候选pad、三BTB各120pad均为**零赋网**。原实际BOM及几何不仅经过文档查看，还逐元件读取。按风险/阻塞排序：

| 优先级 | 位置/功能 | 原板事实与当前缺口 | 下一步 |
|---|---|---|---|
| P0 安全 | J3/U6/U7/D3 左EPR输入 | 原板D3 SMAJ54A，Vishay指定54V反向关断、额定脉冲最大钳位87.1V（并非每次脉冲实测值）；TI TPD4S480 VPWR有效时VBUS绝对上限63V，冷供电时范围更严。保护配合未证实。精确JAE母座EPR额定、上电/掉电许可和浪涌也未签核 | 不通电；补齐有依据的具体保护方案与真实瞬态/状态机验证，在未确定前不更换D3、不凭空补并联钳位 |
| P0 绝缘/堆叠 | 后面电池及高件 | 后面U44/45/46名义1.25mm等，按现行Z平面全板最小余0.25mm，不能保证1mm麦拉与公差。PCB轮廓、USB局部边及热体均现存 | 在不改当前主板方案前提下核定最终电池外形、绝缘片实际厚度及压缩，逐位置高度、装配和公差 |
| P1 CPU | U1 FP8、VDDCR核心/SoC/SR及辅助供电 | 真原板1270 TMP位置，零赋网，禁装；CPU、CPU_VRM、APU_AUX组分别67/17/12件，合计1823原生pad均0赋网。[AMD HX470原厂](https://www.amd.com/en/products/processors/laptop/ryzen/ai-400-series/amd-ryzen-ai-9-hx-470.html)仅公开FP8、16条Gen4、28W默认/15–54W cTDP、2通道内存等产品级信息，不能推导球位或分叉 | 取得正当的正式FP8 ballmap、SVI/时序/电流与机械资料，再确定真实功率级/电感/去耦数量、禁布与电源分配；不取用未授权NDA数据 |
| P1 96GB内存 | U21..24、U15/U36/U37等 | 4×315试排球均无网；MEM 22件1296pad、MEM_LOCAL 24件48pad、MEM_PWR 6件57pad均零赋网；96GB(4×24GB)候选并非可训练验证。原器件U33/U34/U35新配置仍未证明对AMD适用 | 完整颗粒球图、AMD组织/AVL与训练、VDD/VDDQ/VDD2及偏压/容量/时序，之后按真实拓扑定量确定去耦，杜绝随机补足 |
| P1 12盘直连/板载系统盘 | J1/J8/J2+U26 | 三BTB120每个0赋网，无高速pair map、参考时钟/边带。当前目标12盘各x1、系统盘x4是16 lane与至少13独立根端口，AMD公开16条lane不证明13端口同时可用。**实际U26为Samsung PM971 Gen3×2试排，并非x4**，[Samsung PM971原厂简表](https://www.samsung.com/semiconductor/global.semi.static/Samsung_PM971_BGA_NVMe_SSD_product_biref_170201-0.pdf)确认20×16×1.5mm、Gen3×2；既有CAD名义16×20×2mm含余量 | 明确系统盘x2是否接受（12×1+x2=14 lane仍须13端口）；若必须x4另找可验证BGA而非假换同封装。取得CPU分叉/固件拓扑、真实U26球图/三电源、BTB pinout与FPC Gen4通道后再决策 |
| P1 右USB4/DP | U18/U51/U8/U49 | 两颗原TPD4E02B04每件10pad全无网；[TI原厂](https://www.ti.com/product/TPD4E02B04)标示每通道10Gbps，不能认定USB4 20Gbps/lane可用。[TI TPD1E0B04候选](https://www.ti.com/product/TPD1E0B04)只是可进一步研究的低电容单通道方案；U8 PI2DPX2020为线性重驱动器候选非retimer，U49旧0.9V不可误供U8 | 取得CPU PHY/DP ALT、通道S参数、回流/连接器规范后选择单一种ESD拓扑；禁止将未验证替代器件重复并联于旧件 |
| P2 右PD/EC与限流 | U16、U12、U17、本轮C432 | 原件确有物理候选，但仍0赋网。VCCD有效电容限制、VDDD与VDDIO板级约束、EC复位/RTC/SWD/VREF、U17 ILM/OVLO/dVdt/ITIMER及状态机待确认 | 先做清晰的物理局部关系，待实际应用电源/逻辑及可靠性输入，再选择实际配套；不得为增加器件数量补电容 |
| P2 供电/时钟/盘复位 | 充电、12V、参考时钟及三层盘 | 原A38保留历史局部电气候选及已赋网焊盘，本板无走线；A35三路端口边带各12件/44原生pad均0赋网，不能把摆放当作连接认证 | 严格按实际支路电流、安全时序与时钟/重置控制完成原理图和网络映射；当前用户只允许摆件，不在本轮布线 |

实际拥挤度（只按中心80×80mm范围的20×20mm窗口、各原生courtyard外接矩形并集，不代表实际走线容量/制造碰撞）：正面X−20…0/Y−20…0约81.34%、X0…20/Y−20…0约81.10%，CPU附近是最密区域；正面X−40…−20/Y−20…0约70.13%。背面X−20…0/Y20…40约28.95%（32个courtyard与窗口相交）、X−40…−20/Y20…40约28.50%（34个），说明背面器件数量不少但小件包络占用低。原图“空位”不是无条件可用：有10层高速扇出、热/绝缘、固定孔、主芯片/内存与板边空间约束尚未验证。此次移动C432把局部物理储备靠近真实针脚，无强行填满空白。

## Canonical源生成及历史复现

默认 `place.py` 已在原A34模板→A35→A36→A37→A38源链末端调用 `placement_a39.apply`，只修改原C432全局位置及同一候选记录。新增 `--a38-only`，历史A38 PCB及placement.json从头重建逐字与原正式文件相同（PCB SHA256 8690ef3e178fc87ffe78978cabd840c2a883e4543be4539665ea45ee3187d6b0）。原A38 `verify.py`已保留为 `verify_a38_layout.py`，重建A37/A38并以实际DRC历史检查复验，生成的历史验证JSON与原A38结果逐字一致。

默认A39从A34原模板完整独立重建两次，PCB、placement.json、placement-review.csv、A39 BOM四项均逐字相同且与本候选提交文件一致。新PCB SHA256 cce89a4c3ccac0f2cef1b950bdd1e486af34388f96317d73bb85f3fbaf3069b1（与手控单行平移候选完全一致）。Canonical BOM从既有A38候选清单生成，仅C432单行状态与位置更新，没有改真实用量/料号/生产资格。新 `verify.py` 调用 `verify_a39_layout.py`，实际再生成历史A38和两次A39，独立跑本机KiCad DRC，验证原始板一处平移、全部UUID/网络及原属性、坐标表和原真实轮廓。

- 当前[KiCad原生正面](renders/A39-placement-front.png)、[背面](renders/A39-placement-back.png)、[斜视](renders/A39-placement-iso.png)。原仓库104个已有模型原样保留，实际KiCad从候选板渲染，临时显示DNP，原板属性未改。3D是项目现有尺寸化候选包络，不是厂家实物模型或装配照片。
- [移动前原生2D局部](renders/A38-C432-native-detail.png) / [移动后原生2D局部](renders/A39-C432-native-detail.png)。红色几何标记只是针脚投影、候选位置注释，非实际铜和连线。

## 文件与复算

- `SM128-mainboard.kicad_pcb`、`placement.json`、`a39-placement-bom.csv`：独立候选文件，原机制默认A39输出；只移动C432，保留原A38历史生成入口。
- `a39-layout-validation.json`、`a39-layout-drc.json`、`a39-layout-fit.json`、`a39-function-and-density-audit.json`：实际检查结果。原A38历史DRC及所有原源完整保留。
- 基线输入固定SHA。从主板目录运行 `/usr/bin/python3 place.py --output /tmp/a39-rebuild`、`/usr/bin/python3 verify.py`、`/usr/bin/python3 audit_a39_groups.py`，原仓库根目录运行 `python mechanical/fpc/verify_a39_placement_fit.py`，渲染 `/usr/bin/python3 render_placement_a39.py`。历史A38 `/usr/bin/python3 place.py --a38-only --output /tmp/a38-rebuild` 和 `/usr/bin/python3 verify_a38_layout.py`。本候选脚本不自动运行生产导出或制造。
