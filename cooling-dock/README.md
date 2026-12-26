# Storage Mini · 制冷供电底座

**[双主板布局复核](../placement-review/README.md)** · [A25 中央主控 PCB](control-placement-a25/DOCK-CENTRAL-PLACEMENT-A25.kicad_pcb) · [全部 290 件坐标](control-placement-a25/placement.csv) · [三维包络验证](../placement-review/dock-fit.json)。调整 37 个未布线器件，保留 A23 全部 911 个铜对象与接口。仍为全 DNP 研究板。

现行 G4 真轮廓 200 × 200 × 92 mm、3 mm 壁/顶底、无脚垫。左侧进风、右侧出风；两个按钮、AC 输入及 USB-C EPR 输出在左侧。左右均为40排Ø1.5 mm真局部法向交错圆孔（5348孔，内侧上下相切），底板封闭，另两立面保持实体。原100 mm底进/侧进版本见历史记录。


**[底座中央A24 五路传感器原生连通及外部参考](sensor-reference-a24/README.md)** · [真实板端连接与外部参考图](sensor-reference-a24/sensor-reference.png)。A23原生290封装933焊盘911铜完全不动；原6条I²C信号实际3/3、3/3、5/5端点簇，五座供电/回流30/29端点簇，独立复算3文件逐字相同。原厂SHT45/TMP117外部电路仅参考，100k名义上升时间通过/400k不通过（非测量）；65536温度码、96单比特错误、32组合离线通过且所有许可恒false。真实传感器、线束及OEM仍未证，JP301开路，WDI/CRST等仍隔离。未改变PCB、CAD、固件，未上电/制造/执行。

**[底座中央A23 WDO看门狗诊断输入布线](control-wdo-a23/README.md)** · [实际正反面铜线投影](control-wdo-a23/routing-overlay.png)。原U104.8/R121.2上拉簇只加入U101.16 PA5，J118.3/U105.3/U305.3仍各自孤立，其他旧电气簇完全保留。原903铜不动，新6轨2普通过孔共911、0区，原真实174网/839端/815赋网保持；实际物理DRC0/499未连。首次真实12物理违规及第二次0但高域5.204mm试排均拒；最终从原PA5真实焊盘内部起线，新铜高域端5.707/庭院5.338864mm仅名义0.008864mm余量，非量产绝缘。根实际重建及两拒绝试排重播、机械全93体新8铜包络0；DRC报告根有5对同一真实物理簇的近邻pad/track替代，物理簇与未连意义均相同，不称报告字节完全一致。TI WDO低有效开漏、VPOR以下失电未知、高不等安全；WDI/CRST仍孤立，不建立执行许可；未放行上电、烧录及制造，JP301开路。

**[底座中央A22 J119 严格位置负研究（不更换）](control-j119-a22/README.md)** · [实际PCB位置敏感性图](control-j119-a22/sensitivity-map.png)。在原70×60低压区以及106.5×68 L形真实板域做0.25mm有限网格，GH/SH侧顶插各四方向均无满足新高域5.33/4.3625mm筛选的候选。沿原J119最小间距敏感性仅88个名义候选，不代表连续全局无解。七真实93体名义代表试排中，边缘朝外GH侧插或边缘顶插+Y线弯部分机械可行但高域只有1.01/0.66mm，不采用；原真实F.Fab侧插U101满壳14.309820mm³/5mm追加14.113620mm³碰撞仍未解决。不同SH系列实际负载、锁扣、OEM线束未知，不替换。正式A21 PCB、903铜、原接口和电气网络完全不动；本项只增审计证据，无上电、制造或执行许可。

**[底座中央A21 J111 顶插配接优化](control-j111-a21/README.md)** · [实际PCB前后对照](control-j111-a21/connector-overlay.png)。J111由SM04改原厂BM04顶插，中心x60→56.2，角90°，四针中心/形状/UUID/net以及30/5/5/29旧物理簇均精确不动；原903铜对象全保，四原完全未走线试点有序移位。旧F.Fab真实侧插满壳3处、5mm轴线3处干涉，历史保守盒4/7分开记录；新顶插完整壳、5mm轴向、两名义弯折方向和原其他接口实际93 XBF包络均零体碰撞。7个5mm探针全0，−X名义弯折避免25mm附加探针干涉，TP335/339既有25mm压缩机障碍3.245102/9.139600mm³精确保留不恶化；不宣称装机完整可达或安规公差。原174网839端点815赋网及DRC0物理/499未连不变，未证真实供电、执行及制造资格，JP301开路。

**[底座中央A20 三路隔离诊断真实扇出](control-fanout-a20/README.md)** · [原生KiCad正反面实际走线投影](control-fanout-a20/routing-overlay.png)。协调换走原次侧7段铜（逐UUID清单），保留剩余813旧铜与全部其他旧连接簇；C513同x微移，3对原完全未连TP/100k移至J107/J108之间。U507.14/.13/.12各至独立TP/100k，三负端只并原本地GND2，原VCC簇保留。新增77轨13孔，903总铜、0区、物理DRC0/499未连，原174网839端点/815赋网保留；根重建和搜索结果逐字一致。原探针25mm路径各与压缩机包络相交2.053976mm³，新名义路径全部为0；不等于完全装机可达。J107/108完整插壳与5mm线束保留零碰撞；真实供源、浮侧、许可和整机验证仍缺，JP301开路、DNP，不放行制造、上电或执行控制。

**[底座中央A19 U306去耦及观察输出逃线证据](control-observation-a19/README.md)** · [实际铜线投影](control-observation-a19/routing-overlay.png)。真实0.1µF C1306同中心旋180°，八段F.Cu连接5脚供电与2脚回流（外部供源及四信号端仍开放）；相较未旋试排环路11.796→7.875mm（−33.2%），非实测阻抗或许可。保留812旧铜及全部原生网/实际连接簇，根重建及真实XBF同；物理DRC0/499未连（6处簇内附近轨段/pad候选不同）。根真实复验12个U507源端逃线搜索和六局部TP均失败，原浮侧/三诊断输出/许可不强接。仍不可制造或上电。

**[底座中央A18 ISO7041次侧本地去耦布线](control-iso-a18/README.md)** · [实际铜线投影](control-iso-a18/routing-overlay.png)。新增9段F.Cu、0via，C513.1与U507.16、C513.2与U507.9/10/11/15真实连通，全部803原铜精确保留。EN2为刷新配置，浮高侧及三输出均不连接许可；真实辅助3.3V供源与外部回流尚未接，侧1未供电，不能称已运行。高域pad投影4.3625mm、其余55高域庭院6.5125mm，非绝缘认证；原机体/parts不动。根实际重建、连通/真实XBF同，0物理DRC/499未连（8处相同缺连pad附近轨选择不同），不放行。

**[底座中央A17 J110顶盖温度座净空](control-connectors-a17/README.md)** · [真实PCB前后对照](control-connectors-a17/connector-overlay.png)。J110铜锁固定，只移动两颗未走线100k R330/R331，原1.313mm³完整插壳干涉归零，额外5mm轴向线束与原93件实际XBF/其他板/同板全0碰撞；R331至壳名义0.225mm、H102庭院最小0.227mm，R330高域庭院间距22.778→21.422mm，安全域未变但不是绝缘认证。保留803原铜，全部原生网表/连接簇、根复算机械逐字一致，0物理DRC/499未连(2处同缺连pad附近轨段不同)。J111四处壳体与七处线束干涉保持，不删功率或安全器件。未放行制造或上电。

**[底座中央A16 J107配接净空](control-connectors-a16/README.md)** · [真实PCB前后对照](control-connectors-a16/connector-overlay.png)。仅旋转平移未布线C513，J107及803原铜、290封装933pad和实际赋网簇均不动。原插壳与C513干涉0.486mm³→0，真实93件XBF本体/完整插壳/额外5mm轴向线束均0，149高域pad间距6.10→6.15mm，完整56高域庭院0.230→0.280mm（U507自身跨域体），非隔离认证。根重建与机械逐字同，0物理DRC/499未连，7处邻近连接候选不同（Q102已连地簇pad与轨替代），仍未放行。

**[底座中央A15 J118顶插母座配接优化](control-connectors-a15/README.md)** · [真实PCB前后对照](control-connectors-a15/connector-overlay.png)。同中心换原厂BM07B-GHS-TBT顶插并旋180°，保持803原铜/290封装933pad UUID与针号网络、全部实际赋网簇，J118/J119信号端仍孤立。原侧插壳与U104/R121干涉16.480875/0.94545mm³；新已插、未插完整壳、5mm轴向线束及合并名义包络在93件真实XBF中均零碰撞，最小五点上方采样2.16mm；线束公差/手工装配未证，原厂STEP未取得。J119顶插额外线束仍与压缩机干涉，不替换。0物理DRC/499未连，未放行，JP301开路。

**[底座中央A14 TPS3430看门狗本地诊断](control-watchdog-a14/README.md)** · [真实铜线投影](control-watchdog-a14/routing-overlay.png)。仅U104/C106向右0.7/0.5mm，现有100nF旁路使用，供电/两SET/地真实接入，WDO仅接10k上拉，WDI/MCU/控制许可仍开放；新增70段8孔保留725旧铜对象，根独立原生重建、174网表组、真实XBF及72态诊断逐字一致，物理DRC 0/499未连，1处同缺连R119的附近轨段选择不同。三风扇隔离逃线100/50µm实探均仅同一个via，不改MCU USB针或层叠。J118保守插配冲突仍存在；不得制造/上电，JP301开路。

**[底座中央A13三风扇本地信号接口](control-fan-a13/README.md)** · [实际铜线投影](control-fan-a13/routing-overlay.png)。3路TACH各自10k上拉、MOSFET gate各100k下拉与源极逻辑地、漏极至各PWM_OD插座均真实连接；MCU六端点仍孤立，不能驱动或读转速。158新段8孔保留559旧铜对象，根独立重建PCB/原理图/诊断/真实XBF机械验证字节相同，174网表组一致；0物理DRC/499未连，7处附近连接候选不同（2处已连GND簇内Q102/Q103 pad替代轨段，未闭端点不变）。三个名义插壳零碰撞，电机电源、实际风扇参数、3.3V驱动资格未证，JP301保持开路。

**[底座中央A12第二独立SHT45实线](control-air2-a12/README.md)** · [实际铜线投影](control-air2-a12/routing-overlay.png)。AIR2重新分配至真实GPIO PB9/PB8，双SHT45同址保持独立，新增135段26孔保留398旧铜对象，290件933焊盘815实际赋网端点；根独立重建PCB/原理图/诊断/机械校核字节相同，174网表组一致。0物理DRC/499未连，根重复1条附近段选择不同、缺连pad集合相同。远端传感器和真实线束未完成，J107配接仍存在冲突，JP301保持OPEN，禁止上电/烧录/制造。

**[底座中央A11空气温湿度AIR1独立实线](control-air-a11/README.md)** · [实际铜线投影](control-air-a11/routing-overlay.png)。新增99段16孔，保留A10全283铜对象和全部290原件，SHT45 AIR1四线实际连通，AIR2仍未布线且同址不得合并。0物理DRC/499未连，CRC和故障诊断本地测试全通过但不使能硬件。J107保守插配冲突、远端传感器和线束未完成，仍不得制造/上电。

**[底座中央A10三表面温度I²C2真实布线](control-surface-a10/README.md)** · [实际铜线投影](control-surface-a10/routing-overlay.png)。原厂核正PB11 SDA/PB12 SCL原两未布线pin，仅这两端点变；三母座温度总线实际连接，新增113段28孔且保留A9全142铜对象。0物理DRC/499未连，根重复DRC有6同缺连pad所选附近段差异、缺连pad集合完全相同。温度传感器实体、配接和完整露点联锁均未验证，J110/J111保守配接碰撞，仍未放行。

**[底座中央A9双机械按键与复位真实布线](control-buttons-a9/README.md)** · [实际铜线投影](control-buttons-a9/routing-overlay.png)。两个按键输入/去抖及NRST 100nF实际连通，新50段12孔保留A8全80铜对象；290封装933pad，原理图/PCB 815赋网端点、物理DRC 0/499仍未闭。背部复位电容含焊点余量到内底名义0.35mm，真实BRep零碰撞。181363次本机C逻辑测试仅诊断事件，实际执行输出始终false，JP301仍OPEN，禁止上电/烧录/制造。

**[底座中央A8局部SWD与MCU电源实际走线](control-swd-a8/README.md)** · [真实铜线投影](control-swd-a8/routing-overlay.png)。66段14孔，四网原生连通；原289封装931焊盘及网络保留，零物理DRC、499未连。根独立KiCad重建字节同、连通结果同；未连报告2条同网同缺连pad的候选线段选择不同，不是未连清零。旧/新J119配接保守包络皆有冲突，主机A38仍不布线，JP301开路，未放行。

**[EPR关断A7端口电容与保持边界](epr-shutdown-a7/README.md)** · 实际原厂USB PD 3.2 R1.2与原有PCB网络审计：源开关前67.5µF，直接端口0.11µF；若实际总端口≤110µF且供电路径完全隔离，现A6模型在0.35W有1.58×保持裕量。真实隔离、低VGS放电、TPD掉电及固件事件映射均未验证，不改任何器件/板、JP301维持开路。

**[辅助电源A6独立储能与OR供电研究](hold-a6/README.md)** · [实际KiCad布局](hold-a6/DOCK-AUX-HOLD-A6-iso.png)。七颗1200µF/25V共8.4mF，正常负载绕过33Ω充电支路；101件、0物理DRC/195未连，12体名义0碰撞，中央A5不改。56%有效/0.27W模型0.572s仍不足10%裕量，最坏充电终值可低于许可阈，保持JP301开路，不放行。

**[PP3中央A5双门极隔离诊断研究](pp3-gate-a5/README.md)** · [实际KiCad布局](pp3-gate-a5/DOCK-CENTRAL-PP3-GATE-A5-iso.png)。289件、物理DRC 0/499未连，保留全255旧器件及UUID/焊盘/网络，仅移4低压被动、添加34诊断件。35新/移体名义0碰撞，模型15V门驱加载2.816µA、隔离诊断只接测试点，JP301仍开。6mF已有保持模型0.555s不足0.563s放电；门极阈值/漏电、失电和实际布线未验证，不放行。

**[TI官方PD配置实际导出验证](ti-gui-pp3-a1/README.md)** · 两个独立研究档（240W能力和5V/1A），均原厂GUI实际导出；根核六个原始文件哈希及配置/VIF字段，原件仅私有，仓库仅自有核验摘要及脚本。未验证固定48V供电、硬件互锁或设备执行，禁止烧录和上电。

**[PP3中央 A4 单路径供电互锁候选](pp3-central-a4/README.md)** · [原生KiCad布局斜视](pp3-central-a4/DOCK-CENTRAL-PP3-A4-iso.png)。255件、物理DRC 0、499未连接，28新增体名义装配零碰撞；LM74800-Q1双独立门驱反流候选，5V窄窗口及端口断开逻辑。双门真实物理反馈、TI配置、供电动态和布线未完成，JP301开路且两反馈无有效驱动，不能启动，不得制造/上电。四板架构与旧A3保留。

**[接口 A5 封装修正及 PP3 单源候选](spr-isolation-a4/README.md)** · [接口A5正面](spr-isolation-a4/panel/DOCK-PD-PANEL-A5-front.png) · [背面](spr-isolation-a4/panel/DOCK-PD-PANEL-A5-back.png)。实际EEPROM原厂焊盘修正使物理DRC从7降至4，37件名义装配零碰撞；PP3备选仅删除Q1，不增加板数，未完成中央互锁、实际TI配置/固件与固定48V输入验证。两者均未布线、全部DNP，JP301仍物理开路，不允许制造或上电。

**[四板互锁 A3 / 接口 A4 研究](interlock-a3/README.md)** · [中央板](interlock-a3/central/DOCK-CENTRAL-A3-iso.png) · [辅助板](interlock-a3/auxiliary/DOCK-AUX-INTEGRATED-A3-iso.png) · [接口A4背面](interlock-a3/panel/DOCK-PD-PANEL-A4-back.png)。真实中央/辅助候选、PP5V持续供VCONN及断开反馈默认禁止高压；接口A4有7条制造限制，未生产放行，原A2可作历史参考。BQ立板A2保留，四板不重复装配。未完成独立SPR物理反馈/控制、线束及PD固件，JP301物理开路，禁止高压、制造或上电。

**[当前四板集成候选 A2](integrated-power-study/README.md)** · [中央控制板](integrated-power-study/central/DOCK-CENTRAL-A2-iso.png) · [辅助电源板](integrated-power-study/auxiliary/DOCK-AUX-INTEGRATED-A2-iso.png) · [整机占位图](integrated-power-study/integrated-dock-iso.png) · [R1基板 STEP](integrated-power-study/integrated-substrate-envelopes.step)。将前八个功能模块合成两块236件的PCB，另保留PD竖功率板位置与USB-C面板A2，四板名义装配零碰撞。6mF保持方案在限定模型下有裕量；真实保护、接口、布线、生产与上电仍未放行。下列独立模块保留作为历史和参考，不能重复装配。

**[EPR 竖功率板 A2（当前替代候选）](pd-power-a2/README.md)** · [实际KiCad渲染](pd-power-a2/DOCK-PD-POWER-A2-iso.png)。105件、75×55mm保留原竖置位置，按BQ25756当前Rev A和原厂参考补充检测、驱动及禁充逻辑；插头朝上名义装配通过。不增加第五板；接口A2保留，A3拥挤试排不发布。硬件互锁及实际线束、源端固件未完成，禁止投板/上电。

**[制冷底座低压控制板 A1（未布线）](control-pcb/README.md)** · [正面](control-pcb/A1-front.png) · [斜视](control-pcb/A1-iso.png)。70×60 mm，64封装/41网，主机和压缩机独立低压开关、风扇与温湿度检测、安全联锁；EPR PD 功率级与低压供电已有下列布局研究，仍待实际电源路径、OEM接口及布线验证。没有市电通过本板，禁止投板/上电。

**[PD EPR 供电输出 A1 三板布局（未放行）](pd-source-study/README.md)** · [75×55 功率板](pd-source-study/DOCK-PD-POWER-A1-iso.png) · [26×10.5 USB-C 面板](pd-source-study/DOCK-PD-PANEL-A1-iso.png) · [24×16 辅助电源](pd-source-study/DOCK-AUX-3V3-A1-iso.png)。保留原开口和92mm壳体；最大240W为目标，三板均未布线、全部DNP，功率路径未闭合。600W档须实证风量及温度；禁止未经验证的并发及上电。

**[独立48→12V辅助电源](aux48-study/README.md)** · [PCB渲染](aux48-study/DOCK-AUX-48-12-A1-iso.png)；**[PD A2启动及单向反灌阻断研究](pd-source-a2/README.md)** · [接口板背面](pd-source-a2/DOCK-PD-PANEL-A2-back.png) · [单向防反灌板](pd-source-a2/guard/DOCK-PD-REVERSE-GUARD-A1-iso.png)。不再依赖CN2的候选辅助链路，增加SPR旁路及独立方向保护；仍缺实际5V/3A来源、VBUS双向断开与放电，未布线、禁止投板上电。

**[PD A3 独立5V/3A启动、VBUS断开和保持电源](spr5-study/README.md)** · [整机PCB包络俯视](spr5-study/dock-board-integration-top.png) · [装配斜视](spr5-study/dock-board-integration-iso.png) · [只显示PCB](spr5-study/dock-board-integration-board-only.png)。新增四板的已确认局部电路、实际网表和全板共同名义装配验证；持供时间不足、接口与硬件时序未放行，全部DNP，禁止投板/上电。后续优先整合板卡与解决保持裕量。

**[现行 200×200×92mm G4 · Ø1.5 / 40排 · 内侧相切无脚垫](DOCK-G4-92MM-15MM-40-ROWS.md)** · [原生精确CAD XBF.xz](cad/studies/studio-dock-g4-tangent-15mm-40rows-study.xbf.xz)。实际5348孔、93有效实体；相切STEP交换限制及未放行事项见报告。

**[现行共享气路几何与条件阻力复核](DOCK-G4-92MM-SHARED-AIRFLOW-REVIEW.md)** · [原生几何/条件压力JSON](reports/studio-dock-g4-shared-airflow-geometry.json)。真实框外旁路、铜翅格间面积、PSU原厂23CFM方向/公差；不改原生CAD、不报告虚构工作点。

**[历史对比 200mm Studio G4 右面全高2mm圆孔 / 无槽三孔一体风扇壳试排](DOCK-G4-FULL-HEIGHT-OUTLET.md)** · [STEP.xz](cad/studies/studio-dock-g4-full-height-outlet-study.step.xz) · [全高出风](figures/dock-g4-full-height-outlet-right.png) · [真内部](figures/dock-g4-full-height-outlet-internal.png)。右1653几何通孔，左原1467孔保留；真实共享下游流道、低位旁通及设备验证仍未放行。

**[前版 200mm Studio G4 取消风扇后罩和隔墙的共享风道试排](DOCK-G4-OPEN-FAN-BANK.md)** · [STEP.xz](cad/studies/studio-dock-g4-open-fan-bank-study.step.xz) · [真实内部](figures/dock-g4-open-fan-bank-internal.png) · [真实俯视](figures/dock-g4-open-fan-bank-top.png)。99实体，原2586孔及接口保留，先前独立支路风量模型不再适用、回流与旁通需新验证。

**[前版 200mm Studio G4 两侧Ø2mm真法线交错圆孔 / 左侧接口试排](DOCK-G4-ROUND-VENTS.md)** · [无损STEP.xz](cad/studies/studio-dock-g4-round-vents-study.step.xz) · [进风](figures/dock-g4-round-vents-inlet.png) · [出风](figures/dock-g4-round-vents-outlet.png) · [内部](figures/dock-g4-round-vents-internal.png)。111实体真实试排，额定通风、安规、完整压缩机和PSU公差未放行。

**[前版 200mm Studio G4左进右出 / 电源竖置压缩机横置试排](DOCK-G4-CROSSFLOW.md)** · [STEP](cad/studies/studio-dock-g4-crossflow-study.step) · [带风向俯视](figures/dock-g4-crossflow-top-labeled.png) · [开盖](figures/dock-g4-crossflow-internal.png)。110实体初步占位零相交，但最大PSU公差/23CFM、完整厂商压缩机与安规未放行。

**[前版 200mm Studio G4环孔底进风试排](DOCK-G4-RING-INTAKE.md)** · [STEP](cad/studies/studio-dock-g4-ring-intake-study.step) · [底部](figures/dock-g4-ring-bottom.png) · [底部斜视](figures/dock-g4-ring-underside.png)。真实412进风孔 / 115实体试排，电源气路估算不足23CFM，完整吸气侧仍有碰撞，尚未放行。

**[前版 200mm Studio G4真轮廓整机](DOCK-G4-200MM.md)** · [STEP](cad/studies/studio-dock-g4-200x200x100-study.step) · [外观](figures/dock-g4-closed.png) · [真实内部](figures/dock-g4-fan-intake.png)。实际112实体回读零交叠，3个完整风扇框；完整压缩机吸气侧另有真实碰撞见证，当前不得制造、通电或宣称热性能通过。

- **[露点安全联锁参考逻辑及瞬态筛查](DEWPOINT-GUARD.md)** · [合成瞬态图](figures/dewpoint-guard-scenarios.png)
- **[M.2 A6 板外铜桥及三层堆叠](../storage/pcb/M2-A6-THREE-LAYER.md)** · [A6 STEP](../mechanical/fpc/A6-three-layer-stack.step)；旧热网络为双层历史计算，需重建三层模型，不能继承旧热结论。
- **历史 [M.2 A5 右下贯通铜桥](../storage/pcb/M2-A5-CURVE-BRIDGE.md)** · [新局部STEP](../mechanical/fpc/A5-local-bridge.step)。旧两侧铜桥已被替代。
- **历史 [M.2 A2 双柔板局部出口与热桥几何](../mechanical/fpc/README.md)** · [实际STEP](../mechanical/fpc/A2-local-flex.step)
- **[M.2 A1 实际前后热桥走廊预留](../storage/pcb/M2-A1-THERMAL-CORRIDOR.md)** · [改版净空图](figures/sm128-bridge-clearance-a1.png)
- **[现行十盘 SM128-L50 热模型与侧边热桥净空校核](SM128-CURRENT-THERMAL.md)** · [实板净空图](figures/sm128-bridge-clearance.png)
- [历史六盘风道联合模拟与主机电源档热工况](DOCK-HOST-COUPLED-SIM.md)
- [右侧风扇厂家曲线和压力预算](RIGHT-DUCT-FAN-CURVE.md)
- [右侧风道和占位](DOCK-RIGHT-SERVICE.md) · [可复算 STEP 源码](dock_right_service.py)
- [200 W 冷凝器筛选与装壳验证](H28-CONDENSER-BUDGET.md)
- [200 W 冷量核算](PD6-VC-200W.md) · [试装时配套的 48 V 供电参考](https://github.com/isarmg/storage-mini/blob/936c3957396dacc62f3f5ea0e951ef0b22b8fa6e/mainboard/PD6-EPR-240W-QUALIFICATION.md)

- [100 mm 外壳的两套机械试排和验证](DOCK-MECHANICAL-FIT.md) · [H28 布局 STEP](cad/studies/studio-dock-h28-repack-100-study.stp) · [QX19 布局 STEP](cad/studies/studio-dock-qx19-100-fit-gate.stp)

- [100 mm 外高的后续选型条件](DOCK-100MM-NEXT-GATES.md)

- [历史直角方盒右侧全宽铜管翅片风道试排](DOCK-FULL-FACE.md) · [整机 STEP](cad/studies/studio-dock-full-face-step-study.stp) · [剖切 STEP](cad/studies/studio-dock-full-face-section.stp)

底座独立维护；联合模拟所用主机是对应历史工况，不代表现行 SM128-L50 与冷板已完成装配核验。200 W 是目标；冷量、实际风量和市电安全仍待实物验证。
