# A25 · 主机USB-C供电/保护真实选型独立审计（未放行）

这不是原理图、替换物料、布线、控制固件或生产方案。仅从正式A39实际主机PCB及原厂文档审读，不修改主机、底座、电池、CAD、网表或既有器件。用户要求主机仅布局。**现可授权上电和SSD启动均为零**。A40另行研究机械，不重复。

## 真实基线、端点而不是已连接的拓扑

[原生审计脚本](audit_native.py) 用系统KiCad pcbnew实际读取PCB，核对[原A39 BOM](../mainboard/a39-placement-bom.csv)；[完整机器可读结果](native-screen.json)。A39板675件、6003原生焊盘、98赋网网络/519赋网焊盘，0轨/0路由孔/0铜区。J3/J4各34对象（24 A/B电气接点、8 SH焊片对象、2 NPTH），不是34个信号接点，全部无网。U6、U7、D3、QE1/2、所有本次审计的电容/ESD和右电源控制也均无网；一些旧候选没有DNP属性，但均未通过资格，不可因原DNP布尔值false而采购/装机。未实现连接、VBUS源路或反灌阻挡，不存在可测试实机。

实际左母座J3/JAE DX07BD24JJ4R1100，SM128_P7/JAE_DX07BD24JJ4R1100_mid；U6 TPS26750ASRSMR / RSM32，U7 TPD4S480RUKR / RUK20，D3 Vishay SMAJ54A-E3/61 / SMA、QE1/2 CSD19531Q5A。以下全部为**厂商应用依据和原候选映射，而非实际走线关系**。不能从底座真实导出过的source-only GUI配置推断主机sink配置或允许EPR接入。

## P0：48V DC、安全启动与掉电是不同边界

TI TPD4S480 SLVSH00 §5.1、5.3、5.5、6.4 原PDF已实际取得：
- U7的raw VBUS正常推荐0–51V；VPWR>2.7V时绝对上限63V；VPWR=0V时绝对上限**24V**。48V留在输入而VPWR丢失时名义已越24V。不能用有电63V代替失电24V，也不能把绝对额定作为安全工作值。
- 表6-3失电状态VBUS_LV回到VBUS、门输出禁用；VBUS_LV绝对仅24V。TPS26750A SLVSJE4A §5.1/5.3 控制器U6 VBUS绝对28V（不是24V），推荐4–22V。raw 48V在失电时可能同时越两个芯片极限；原厂模式表只适用于绝对额定内，不能推定超限时仍有正常功能。冷电池情况下USB-C初始协商态和保持VPWR、任何单故障后的残余VBUS、主机电池断开时实际状态必须独立厘清。
- U7 VBUS_LV的0.42比例是典型值、仅给出26.6–50.4V和0–20mA条件。48V典型20.16V，50.4V典型21.168V；没有最坏公差保证，50.9V转变边界不在该比例特性区间。最大20mA，是感测/低压启动支路，不承载240W或5A。U6内部PP5V电流路径不等同EPR功率路径。若未来源或双角色配置实际采用PP5V源功率路径，§5.4另规定直接挂≥120µF有效值；本机sink配置、是否需该电源和VCONN策略未证，不从底座source-only照抄、更不在USB口盲增加120µF。
- U7内部CC/SBU保护适用于其指定实验条件，§7.2.2.1关于48V短接振铃估计96V及内部约63V限制并**不是raw VBUS能承受96V的证据**。§5.2 IEC CC/SBU ESD/surge也不证明原VBUS瞬态合格。VPWR供电、EPR EN与EPR_BLK_G、dead-battery RPD_G1/G2及FLT必须根据原厂确定真实角色和时序，无任一硬件已核可。

原厂[TPD4S480](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf) §5.1–5.5/6.4/7.2.2；[TPS26750A](https://www.ti.com/lit/ds/symlink/tps26750a.pdf) Rev.A §5.1/5.3/5.4及图8-11（EPR参考）。原文只引用工程数据，不转载PDF。

## P0：D3现1000µs SMAJ系列均不提供所需钳位保证

Vishay 88390 Rev2024-01-09 pp.1–2，为10/1000µs非重复脉冲、额定温度降额条件。以USB-PD EPR正常最高50.4V/电压过渡50.9V（TI §7.2.2.4）与U7有电绝对63V作**仅初筛**：

| 候选 | VRWM V | VBR最大 V | 钳位V（该测试电流） | 63V-钳位 | 结论 |
|---|---:|---:|---:|---:|---|
| SMAJ48A |48|58.9|77.4 @5.2A|-14.4|连正常最高50.9V都不覆盖|
| SMAJ51A |51|62.7|82.4 @4.9A|-19.4|VRWM余0.1V但钳位失败|
| 现D3 SMAJ54A |54|66.3|87.1 @4.6A|-24.1|1mA击穿上界已超过63V，失败|
| SMAJ58A |58|71.2|93.6 @4.3A|-30.6|失败|
| Semtech TDS5311P.C（产品介绍） |53|未取得完整表|63 @24A 8/20µs|0|不保证余量，非SMA替代|

Semtech官方2026产品介绍宣称57V最小击穿、63V钳位/24A 8/20µs、31mΩ动态阻抗、DFN6 2×2×0.75mm。完整规格链接未能读取（网站输入页）；未知全温最大值/焊盘/具体脉冲资格。不同波形/电流的数值不能直接比较器件抗能量。其报告值恰等于绝对最大，仍不给正裕量；不能据此替换D3、更不能解决失电仅24V。保守必要预算为63V减去实际最大钳位、寄生Ldi/dt、地回流偏移和模型不确定性，哪怕额外1V也超63V。实际电缆、源限制、PCB寄生、故障包络全未知，不计算假概率或许诺新的保护方案。现QE1/2为原100V功率MOS候选，额定VDS并不保护U7，且实际SOA、VGS、关断方向、门驱和回路完全未接。

来源：[Vishay原SMAJ](https://www.vishay.com/docs/88390/smaj50a.pdf#page=2) p2；[Semtech TDS5311P](https://www.semtech.com/products/circuit-protection/tvs-diodes/tds5311p)、[厂商产品说明](https://blog.semtech.com/advancing-vbus-protection-for-48v-usb-power-delivery-with-surgeswitch-technology-1)（仅产品摘要，不作为全规格）；[TI CSD19531Q5A](https://www.ti.com/product/CSD19531Q5A)。

## P0：母座JAE精确料号额定冲突不可用系列名称解决

实际J3/J4相同料号 DX07BD24JJ4R1100。JAE厂商署名产品资料MB-0362-5（2022-10，第三方托管的厂商PDF/索引）p1–4给出USB4 40Gbps、240W 48V/5A EPR、五安培VBUS四触点合计、6.25A GND四触点合计、初始接触电阻40mΩ最大、48Vrms额定、100Vrms 1min耐压；报告基础型号DX07BD24JJ4对应TID5362、精确R1100参考图SJ122944/SJ122945、产品规格JACS-30353-36，处理文件JAHL-30353-7。产品资料参考值与采购技术条件不是同一层级；直接原厂PDF未成功下载，不能称完整签字规格已取得。JAE当前原厂系列页列20V和48V两类；精确R1100页面未显示足够详细额定。与此同时DigiKey精确料号库存页仍列20V/5A。**20V与48V具体版本冲突未解决**，不能把耐压100VAC/1min或48Vrms分类当成48VDC持续带载、或把USB4速度证书当EPR电气证书；TID未独立查询到USB-IF本身的认证范围。

若四路精确平均，5A/4=1.25A/接点；采用初始40mΩ/接点为条件，双边等效20mΩ、0.10V、0.50W。实际热态电阻、不均流、插拔污染、铜/焊料与温升均未知，不能把0.50W当保证上限，且无一个接点独立断路仍允许5A的证据。真实板上A4/A9/B4/B9、A1/A12/B1/B12和SH均无网，未形成四路并流。下一关是按采购精确料号、修订及批次取得厂商原始JACS-30353-36与EPR证据，审计线缆EPR 5A电子标记、接点温升/插拔及过渡包络。未联系厂商。

来源：[JAE官方DX07系列](https://products.jae.com/gl/en/connectors/category/io/dx07-receptacle/)；JAE署名[MB-0362-5E原资料托管](https://www.ttieurope.com/content/dam/tti-europe/manufacturers/jae/resources/MB-0362-5E_DX07_USB4_RECEPTACLE.pdf)（索引/原厂参考资料, 非取得签署规格）；[DigiKey精确料号属性](https://www.digikey.ca/en/products/detail/jae-electronics/DX07BD24JJ4R1100/17141433)（第三方冲突证据，不据此作为工程标准）。

## P1：真实VBIAS候选及有效容量

U7 §5.3要求**有效40–140nF**、额定≥63V，推荐100V；不是任意100nF/100V即可。既有 C850 TDK CGA4J2X7R2A104K125AA，0805 100nF X7R ±10%，A36已记原厂图典型估计50V、125°C约53nF，乘0.9=47.7nF，不重复温度降额；63V附近室温图约52nF，若作为独立温度−15%、公差−10%敏感情景，52×0.85×0.9=39.78nF（不是联合偏压曲线的真实最坏保证，且未计老化）。低偏压上界初筛100×1.1×1.15=126.5nF；盲并两颗标称变200nF也超140nF。原件保持。

新**比较对象** TDK C3225C0G2A683J230AE 原厂明确68nF±5%、100VDC、C0G(0±30ppm/°C)、−55..125°C，1210长3.2(+0.5/−0.4)、高2.3(+0.3/−0.2) mm。仅按25°C基准和100°C最大差，初始公差+温度系数的计算区间64.406–71.614nF，离40–140边界较远。尚需其工作电压下电容、脉冲/ESL/ESR、实际板寄生、TI推荐X7R的保护电路实效，且1210非既有0805封装，机械净空与实际land pattern均未批准，**不加入BOM，不换件，不宣称合格**。本候选只提供有依据的下一步电气比较，另有原厂汽车版CGA6N2C0G2A683J230AE。

C851 VPWR 1µF有效需≥0.3µF；C852 raw VBUS 100nF和C854 4.7µF的参考值不能说明实际端口总容性负载/浪涌；C853 100nF是缩放VBUS_LV按TI Fig8-11 EPR专门例，区别于控制器常规VBUS 1–10µF，不能擅加并联；C855/856/857供电/LDO分别需≥5、5–25、4.5–12µF有效值，料号及DNP/无网已实读，但未证偏压、回流、时序。C858/859各330pF±1%，U7 CC导通电容40–120pF，简单外部电容预算366.7–453.3pF，离U6 480最大剩26.7pF（包括所有其他外部节点，不代表实测；不是把USB规范另一侧独立预算重复相加）。R850/851 dead-battery 0Ω及R852 FLT 10k只是预留，无连接。

来源：[C850原厂曲线](https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/cga4j2x7r2a104k125aa.pdf)，本轮未下载、图估值明确沿用[A36](../mainboard/A36-EPR-PLACEMENT.md)；[新C0G真实料号](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C3225C0G2A683J230AE)；[汽车等效候选](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6N2C0G2A683J230AE)；TI两原PDF。

## P1：右USB4/DP不是第二个48V口

U77 TPD6S300ARUKR CC/SBU/USB2保护仅SPR；原厂§外件规格VBIAS≥100nF有效、≥35V额定，建议50V，原C842 220nF/50V X7R仍待实际偏压/全温有效值。U17 TPS259470LRPWR原厂推荐2.7–23V，28V绝对上限（仍有IN/OUT联立限制），原J4只5V架构，不能代替左48V件。C862 220nF需有效≥100nF，C863 4.7µF需有效≥1µF；实际ILM/OVLO/dVdt/ITIMER与物理电源/方向均无网。右U16 CCG8S VCCD有效80–120nF、C432 VDDIO候选已A39局部修订，容量和时序未完成，不以几何距离当回路完成。

右高速U18/U51 TPD4E02B04DQAR厂商10Gbps、0.25pF，不证明Gen3 USB4 20Gbps/lane。TPD1E0B04DPLT官方0.13pF/3.6V/±8kV接触、宣称最高60Gbps，仅另选一种ESD方案的候选，不并联叠加，不等同整个USB4通道认证，需全通道偏压范围、连续阻抗/S参数、双向USB4/DP模式及极性、眼图和系统ESD。U8 PI2DPX2020线性redriver候选、非retimer，额定1.8V，旧U49 0.9V不可供电；CPU真实PHY/ballmap、AUX/SBU角色及PD mux仍未证。两USB口均无网，没有实际高速性能。

参考：[TI TPD6S300A](https://www.ti.com/lit/ds/symlink/tpd6s300a.pdf)；[TPD4E02B04](https://www.ti.com/product/TPD4E02B04)；[TPD1E0B04](https://www.ti.com/product/TPD1E0B04)；[TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf)；[Infineon CCG8S Rev.G](https://www.infineon.com/assets/row/public/documents/30/49/infineon-ez-pd-tm-ccg8-usb-type-c-port-controller-datasheet-en.pdf)；[原厂PI2DPX2020](https://www.diodes.com/part/view/PI2DPX2020?BackID=237)；[A37](../mainboard/A37-USB-EC-PLACEMENT.md)、[A39](../mainboard/A39-LOCAL-VDDIO-PLACEMENT.md)。

## 用户实际需要的供电能力：功率合同不是系统可用功率

主机12盘×8W+CPU30W仅裸负荷126W，不含损耗、其他器件、电池充电或瞬态。以5A名义固定档及**仅理想比较**的90%综合效率：
| 档位 | 输入W | 90%条件输出W | 裸126W余W | 按原A27保守167.6W输入预算差 |
|---|---:|---:|---:|---:|
|20V SPR|100|90|-36|-67.6|
|28V EPR|140|126|0|-27.6|
|36V EPR|180|162|36|+12.4|
|48V EPR|240|216|90|+72.4|

原真实[A27 CPU30W/每盘8W](../mainboard/A27-8W-30W-BUDGET.md)用盘板/开关/铜损筛选、11.4V灵敏度，三层满负荷123.844W、90%主级效率输入137.60W，再加CPU30W为167.60W且仍不含CPU转换损耗/其他。实际主级工程帽5.5A、每层3A及盘限流未通过；原保守模型即便240W EPR合同也最多6盘（2+2+2）条件预算，**实际批准0盘**，不能用240W源自动解锁12盘。100W电池同理不能满载，需独立功率管理。底座源板另有400W/600W、压缩机负荷、散热限定和默认禁止状态，不可把其GUI真实能力当作主机功率资格。

**下一步门槛**：先取得精确连接器签署额定、原厂/应用可证的有/失电保护协调与有限实测计划，再决定原D3或C850是否值得更换；确认端口实际电容、真实sink协商和线缆能力及主电源转换。之后才是具体原理图/可路由拓扑及实际测试；此研究不授权任何装机、测试上电、制造或烧录。没有原厂证据可保证48V/5A，建议先保留现布局与明确禁用，而非增加假器件。

## 证据与复算

本机实际取得私有原档（不在repo复制）：
- TI TPD4S480 SLVSH00 2024-11: SHA256 `6b897e10130fde6174a2439db4b9eecc245f4c1b2bc6818355b734f742688809`
- TI TPS26750A SLVSJE4A 2026-07: SHA256 `f9519d96aec3c9cdbb59d9e4aa3d82da725f7d1064de01b8aeafa07e7346dc13`
- Vishay 88390 2024-01-09: SHA256 `b8617e715805bb3293892c4636279eac57c1ef18e8c87a481cec1b802731b72d`

其余如明确标注为原厂公开网页/厂商图估继承/第三方冲突属性；没有将未取得文档伪成原档或哈希。本轮未修改任何源板。原A39复现：`/usr/bin/python3 electrical/pd-input-a25/audit_native.py`。结果含原版SHA；若A40独立修改其它机械布局，请以原A39 PCB及对应BOM重放本审计，使用 `--board-dir` 指定，不把A40几何变更误当电气变化。
