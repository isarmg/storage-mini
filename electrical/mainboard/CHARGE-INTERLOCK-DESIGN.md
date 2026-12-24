# BQ25756 充电默认关断和独立硬件互锁设计候选
2026-12-23。原设计评审基于 a4cb962。HX470 P1 已为常供、驱动、隔离和监督链安排[候选位置](COMPONENT-REVIEW.md)。**完整互锁尚未接网，原理图、ERC 和样机验证未完成，禁止上电。** 最新局部监督与锁存已实布，见 [AON-LATCH.md](AON-LATCH.md)。 最新 AON 候选本地转换器已实布，见 [AON-CONVERTER.md](AON-CONVERTER.md)，输入/系统地/安全负载尚未接入。

## 1. 原厂证据
- TI [BQ25756 Rev.A](https://www.ti.com/lit/ds/symlink/bq25756.pdf)（SLUSEN5A）表4-1：CE pin7 低有效；EN_CHG=1 且 CE=0 才允许充电，CE不可悬空。§5.1 CE绝对极限 −0.3～6V；§5.5 CE VIH=1.3V min、VIL=0.4V max，3.3V上拉漏电最大1µA，开漏最大灌电流5mA。10k上拉3.3V是合理的静态候选；普通输出不得设为反向状态。
- §6.3.2 电池独供时SRN高于3V即可I²C，但REGN关闭；§6.3.3.2 REGN只有有效输入且充电启用，或电池侧高于3.8V且反向模式启用时才开启。**不使用 REGN/DRV_SUP 为 CE 提供默认上拉。**
- §6.3.3.2 外部DRV_SUP 4.5～12V，需至少50mA并按MOS总栅电荷计算；转换器停用时不得持续偏置DRV_SUP/BTST1/BTST2。REGN 5V LDO不应用来承担高压及大Qg栅极驱动损耗。
- §6.3.4.1 有效VAC、非HIZ、REGN有效、CE低/EN_CHG=1、无TS及安全定时故障才启动；寄存器 EN_CHG POR=1，DIS_CE_PIN POR=0，EN_CHG_BIT_RESET_BEHAVIOR POR=1（默认watchdog可恢复EN_CHG=1）。DIS_CE_PIN能够使CE失效，因此软件故障时CE高不能单独保障隔离。禁止开启EN_REV/自动反向；读取回验。
- 原厂应用电路含TPS26750 PD、TPS2663输入保护（BQ25756 Rev.A USB-PD EPR应用图），独立输入隔离并非用CE替代。

## 2. 物理电源路径与AON
建议以充电专用支路作独立切断，而不把整个电脑100W放电路径串过充电器。PD协商之前仍能产生必要低功率逻辑电源。
- 独立3V3_AON：由未经过充电支路隔离的受保护VBUS和已受BMS切断保护的PACK出口分别经反向隔离 OR，再降压。绝不从保护FET之前直接抽电；AON掉电视为必须关断。调试候选为STPS1H100A ×2 100V/1A肖特基二极管（[ST DS1228](https://www.st.com/resource/en/datasheet/stps1h100.pdf)），共同阴极至AON buck；其漏电随温度上升，不能作为唯一USB-C反灌保护。另实施端口逆流阻断，并验证电池供电时裸VBUS无回灌；如双源OR不能满足该条件，采用闭合时有监督的反向保护路径。
- TI [LM5165YDRCT](https://www.ti.com/product/LM5165/part-details/LM5165YDRCT) 固定3.3V、150mA、3～65V范围、3×3mm VSON10。[数据手册](https://www.ti.com/lit/ds/symlink/lm5165.pdf) §8.2.4 3.3V/150mA参考设计；需遵循引脚及电感/输出容量和纹波网络；在4.75V VBUS减二极管压降时验证3.3V有效。输入TVS及正常EPR最高电压/热插拔边界必须确保VIN不超额定。预算只供安全逻辑/监督和必要PD低功率电路；不担任EC/CPU系统电源。
- 独立输入隔离：TI [LM74800QDRRRQ1](https://www.ti.com/product/LM7480-Q1/part-details/LM74800QDRRRQ1) + 两只背靠背100V MOSFET候选 [CSD19538Q3A](https://www.ti.com/product/CSD19538Q3A)，参考[LM7480-Q1 Rev.C](https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf) §9.3.4。3～65V；EN/UVLO高阈值max1.267V，关断低阈值min0.3V；EN=0即两路栅驱动关闭，**充电器须在两只MOS之后**，共同漏极负载受体二极管导通并非物理切断。EN默认加10k下拉，双MOS均配栅源泄放，按原厂拓扑核对驱动电流/关断时间。CSD19538Q3A VDS100V、VGS20V、10V栅压RDS(on)最大61mΩ；两只在2.5A25℃下约0.76W，5A约3.05W；不可未经热/SOA验证用作整个主机的总输入FET，过流短路不能由理想二极管承担。充电支路允许电流由最小协商电压、有效功率预算及线路热限制决定。
- 更完整的充电支路保护候选 TI [TPS26633RGER](https://www.ti.com/product/TPS2663/part-details/TPS26633RGER)，4.5～60V、31mΩ典型集成FET、0.6～6A，短路、限流、软启动、UVLO/OVLO，配原厂§8.3规定外部反向阻断FET和快速栅极下拉，配置latch-off。[手册](https://www.ti.com/lit/ds/symlink/tps2663.pdf)。应优先评估它与项目PD拓扑的匹配；不能省略反向保护MOS，也不能将EN脉冲恢复当成安全锁存。选LM74800则另外需要硬件短路/熔断、限流和浪涌保护。
- 任何48V EPR功率路径都必须核对线缆协商、端口电压偏差、开关超调及保护动作；65/60V器件并非无需浪涌钳位。不得用只标称耐48V的MOS直接替换。

## 3. 许可逻辑与真实器件
|功能|候选器件|说明|
|---|---|---|
|AON监督|[TPS3808G33QDBVRQ1](https://www.ti.com/lit/ds/symlink/tps3808-q1.pdf)|3.07V名义阈值、开漏RESET，电源稳定后延时释放；AON失效复位|
|硬件独立看门狗|[TPS3430WQDRCRQ1](https://www.ti.com/product/TPS3430-Q1)|窗式，3×3mm；固定允许配置，不受主控随时禁用；WDO为脉冲故障，不能用释放高电平自动恢复|
|许可状态锁存|[SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf)|D=1，/PRE=1，/CLR=独立故障的开漏低态合并；ARM只允许主控自检读回完成后的新上升沿，Q为许可；故障消失时Q仍为0。|
|正逻辑组合|[SN74LVC1G11DBVR](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf)|1.65～5.5V、Ioff，输入/输出默认下拉，禁止悬空；实现多路许可，与BMS物理切断独立|
|CE下拉|[CSD13380F3](https://www.ti.com/lit/ds/symlink/csd13380f3.pdf)|12V MOS、2.5V栅压导通保证，RDS(on)最大92mΩ；G默认下拉，D接CE，S接PGND，CE经10k上拉到3.3V_AON；3.3V时0.33mA下拉，静态导通压降远低于0.4V|
|外部DRV_SUP|[LM5164](https://www.ti.com/lit/ds/symlink/lm5164.pdf)|6～100V/1A，高压充电支路转9V候选；支持EN/UVLO、PGOOD，9V 120mA只是初始预算，需真实MOS Qg×频率及纹波/效率测量。 |

逻辑要求：Q_ARM=1意味着监控已释放且主控发过一次新ARM边沿，不仅仅表示主控引脚为高。输入许可=Q_ARM AND AON_OK AND PD_VALID AND BMS_CHARGE_OK AND 温度独立许可 AND 非故障。硬件有效信号应正向、具下拉失联关断；不能用拔掉NTC/BTB时被上拉为正常的故障逻辑。BMS还必须在pack级直接切断充电FET；独立保护、短路、过流、熔断、温度与均衡不由本逻辑代替。AON监督、WDO及其他独立故障应能清锁存并钳住功率路径EN；对0～3.3V电源慢升慢降单独测量，逻辑Ioff仅保证VCC=0，并不涵盖全部棕断区间。

## 4. DRV_SUP 与顺序
DRV_SUP与AON不同：它是只在尝试充电和实际开关运行阶段存在的可关断电源。LM5164接隔离后充电支路，EN默认低，由安全许可控制；在5V/9V不满足9V buck裕度时不能开启9V支路，首版充电限定符合额定的15V以上PD档位并限制功率预算；具体档位由输入源和系统预算确定。LM5164 1.2V反馈参考，9V目标的Rtop/Rbot=6.5，例如130k/20k候选，须核对原厂COT纹波条件、开关频率、L、输入输出电容降额以及启动。PGOOD仅为欠压指示，不保证独立过压，应加入DRV窗口检测与掉电放电功能；注意高压瞬态和驱动电源短路。

时序：AON稳定、CE仍高、硬件隔离OFF；如有电池时BQ可经I²C预配置（EN_CHG=0，EN_REV=0，DIS_CE_PIN=0，watchdog行为设安全值，校验反馈/限流、TS、模式）。无电池时需要单独限定允许受保护控制偏置的阶段，不因缺失BMS允许而导通充电功率。之后PD有效+BMS允许+温度有效+自检ARM时才允许输入开、DRV供电请求；只有DRV实际有效才允许CE低和EN_CHG运行。应保证任何停充命令、故障、芯片watchdog、输入无效、充电完成后的禁用都关闭DRV_SUP。TI §6.3.3.2明确禁用转换器时不得持续外部偏置；因此CE和DRV电源的启动短暂先后、正常完成充电时监控、故障放电和关断残压须用示波器实测并向TI核实允许的过渡，不得设计成CE长时间高而DRV_SUP一直开启。POR/故障后需重新自检及新ARM边沿。

## 5. 安全状态真值（设计目标）
| AON稳定 | PD及硬件正常 | BMS&温度许可 | ARM/独立心跳 | DRV实际有效 | 输入隔离 | DRV请求 | CE |
|---|---|---|---|---|---|---|---|---|
|0|X|X|X|X|OFF|OFF|无电源时不保证高，物理隔离兜底|
|1|0|X|X|X|OFF|OFF|H|
|1|1|0|X|X|OFF|OFF|H|
|1|1|1|0|X|OFF|OFF|H|
|1|1|1|1|0|ON（短暂启动，超时断）|ON请求|H|
|1|1|1|1|1|ON|ON|L（仍须EN_CHG合法）|
|故障后恢复|1|1|旧ARM或无心跳|X|OFF|OFF|H|

必须验证：CE短地及DIS_CE_PIN=1故障时独立输入、DRV及BMS切断仍阻止充电。输入串联FET短路单故障时，独立BMS切断与熔断仍需有效；所有FET开路、栅极浮空、控制线开路、PD降档/电源拔插、BMS中断、热传感器开路/短路、看门狗过快过慢、主控停机、3.3V棕断/回升、DRV欠压/过压、输入与PACK同时失电、充电器反向模式误写均纳入故障注入。要求在任何禁止态实测充电电流为安全零值/漏电范围，并记录动作延迟和储能释放；低温、高温及电池温差须按电芯原厂数据和独立包级阈值验证。确认串联保护FET热耗与短路SOA、浪涌过压、输入限流、BMS每节电压限制和实际充电状态；不可把正常功能的软件监控当成失效安全验收。

## 6. 实施范围
本文件给出原厂依据、候选真实器件、电源路径及状态机。当前 P7 基线的局部 AON DC/DC 已接实际网与铜，详见独立实施页；CE供电、独立隔离、许可组合逻辑、看门狗、外部驱动电源及电池包保护尚未实现；AON局部监督与ARM锁存已实布，不声称仿真或测试通过。必须先完成原理图、实物参考设计核对和PCB实布，再用受限低能量测试源分阶段验收。

2026-12-24 实际CE局部偏置与Q42实现见 [CHARGE-CE.md](CHARGE-CE.md)；原表中的CSD13380F3是旧设计候选，PCB已改为NTS4172NT1G。独立输入隔离、共地架构、许可组合仍未实现。
