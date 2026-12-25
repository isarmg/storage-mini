# PD source A1 / 制冷底座PD供电源端三板实际设计研究（未放行）
**所有器件DNP，未布线，不投板/上电。** 原主板A38、底座A1低压控制板、原200×200×92壳、C14和两按钮、USB-C开口、93件已有XBF实体均不变。只完成现有几何中三个候选板的真实KiCad元件布局、独立原理图及确定连接的网表。没有DP视频/高速数据。原理图未连接端口标记只是待补设计意图，不能解释为经确认应悬空。

## 1. 75×55mm竖置四开关功率板
实际PCB [DOCK-PD-POWER-A1.kicad_pcb](DOCK-PD-POWER-A1.kicad_pcb)，原理图[DOCK-PD-POWER-A1.kicad_sch](DOCK-PD-POWER-A1.kicad_sch)及[网表](DOCK-PD-POWER-A1.net)。
采用TI [PMP41115](https://www.ti.com/tool/PMP41115)参考的重要具名组件：BQ25756RRVR，四只80V Vishay SiR880BDP，Cyntec CMLB135T-100MS 10µH（13.8×12.8×5mm最大外形，原厂[尺寸/land pattern](https://www.cyntec.com/upfile/products/download/CMLB135T-000%20%28A7%29.pdf)），可追溯参考的Nichicon四只PCR1J101MCL1GS 100µF/63V（10.3×10.3×12.6mm）和Panasonic两只EEHZC1J560P 56µF/63V（φ10×10.2；按10.5mm包络），局部100V陶瓷电容、5mΩ 2512检测电阻候选。另有真实LM74502HDDFR与两个80V FET占位作为受控隔断候选。依据TI [BOM 1](https://www.ti.com/lit/pdf/TIDMDE0)、[BOM 2](https://www.ti.com/lit/pdf/TIDMDE1)、[BQ25756原厂数据表§4/§6.3.6](https://www.ti.com/lit/ds/symlink/bq25756.pdf)、[LM74502H精确DDF0008A焊盘](https://www.ti.com/lit/ds/symlink/lm74502h.pdf)、[Vishay 80V器件](https://www.vishay.com/docs/63031/sir880bdp.pdf)。实际板只确认了SW1/SW2四开关节点及电感、栅驱子网、母线本地电容、控制器明确pin功能；转换器两端均未接外部48V与USB。5mΩ Kelvin滤波、FB/OVP/UVP、门极阻尼/自举/稳压电容精确型号、DRV_SUP、CE硬禁充电、隔断实际连线、滤波/浪涌保护及温控、环路/发热/铜厚及实际源角色电源配置仍待完成。
TI参考是双向电池充电/OTG，不是固定48V单向电源已验证。BQ25756反向工作由EN_REV、VAC_REV、IAC_REV、IBAT_REV控制，原厂明确SRN、DRV_SUP、TS均须有效；必须设计硬件阻断向LOP反灌/正向充电，禁止未验证固件开关。TPS26750AEVM确实支持source-only/DRP/sink的48V/5A合同，但需要合格外置电源转换与配置。初始vSafe5V、SPR与EPR/AVS、异常时低压安全放电、在重启/掉电时保持隔断、温度/电流约束，以及5V/3A启动路径仍未完整。
现有竖放位置X56..131/Y150..151.6/Z23..78，最大包络Y164.2（12.6mm高电容+1.6mm PCB）。实际原生XBF93件中包络零碰撞，且全部元件包络在已检范围内。名义与QX压缩机本体1.15mm、吸气罐0.8mm、风扇2mm，仍无公差/振动/冷凝/热/连接器弯折裕量保证；压缩机和吸气连接本来也只是原厂尺寸研究，未做实测。必须继续验证，不能以零碰撞表示可以安装。

## 2. 26×10.5mm原口EPR面板
使用有原厂48VDC/5A/240W明确规格的[GCT USB4110-GF-A](https://gct.co/connector/usb4110)，16接点USB2.0足够PD供电，无DP视频数据需求；原厂3.26mm高度、7.35mm体长。标准KiCad真实封装。TPS26750ASRSMR及TPD4S480RUKR、背面原参考512kbit CAT24C512 EEPROM。CC1/CC2经TPD4S480隔离连接TPS26750A，受保护VBUS_LV仅检测节点，不是5A出路；源端电力路径与5V要求仍待具体设计。原厂TPD4S480未供VPWR时VBUS绝对极限仅24V，供电后63V绝对极限/51V推荐，因此必须保证电源状态和48V掉电隔断放电，不能用普通SPR保护器件。VBUS铜焊盘只有同名原生接点，不连接48V。原厂100V VBIAS候选TDK CGA4J2X7R2A104K125AA依据已有A36筛查，50V偏压典型值约53nF@125°C尚不等于最坏有效40–140nF的保证。其他真实电容/配置和CC过滤待核。EEPROM地址/写保护、TPS ADCIN、GPIO EPR_EN、配置固件、电压监测和开关控制尚未完整。
板位X3.5..14/Y112..138/Z15.07..16.67，接口保守外形X2.9..10.25/Y120.53..129.47/Z16.67..19.93进入原左侧Y120..130、Z16..20.6的开口；原PD_SERVICE_VOLUME概念体本是此处服务占位，真实检查排除此占位，其他原件无碰撞。未验证插拔伸入/固定与20N插入力、线束、接口绝缘等。PCB DRC保留四条标准封装NPTH到GND焊盘距离实测0.1944mm，小于KiCad默认0.25mm；没有删除焊盘、改孔或放宽规则，须厂商/PCB制造商确认后才允许设计发布。不能称整板零DRC。
原厂[TPS26750A](https://www.ti.com/product/TPS26750A)、[TPD4S480](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf)、[TPS26750AEVM source-only](https://www.ti.com/tool/TPS26750AEVM)；[TI 240W OTG参考](https://www.ti.com/document-viewer/lit/html/SSZTD49A/GUID-60ACE381-58B4-4875-82CB-8A4DDA7CD044)。

## 3. 24×16mm辅助12→3.3V板
真正按TI [TPS62162数据表图35](https://www.ti.com/lit/ds/symlink/tps62162.pdf#page=23)的3.3V/1A基本拓扑分配到实际封装：TPS62162DSGR (3–17V建议，20V绝对最大)，2.2µH [XAL4020-222MEC](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal40xx/xal4020-222/)，10µF输入，22µF输出，100kΩ PG上拉，实际pin1/4/5/9接地、2/3输入、6反馈输出、7开关节点、8PG。输入+12V专用，不允许48V或市电。电容有效值、输入浪涌、实际布局环路/稳定性、反灌、PG失供电行为仍须验证。
已有LOP-600-48 PSU原厂[规格第2/4/5页](https://www.meanwell.com/Upload/PDF/LOP-600/LOP-600-spec.pdf)确有CN2辅助12V独立绕组，风扇0.5A，非风扇0.2A，±15%在主输出20%负载定义；现CAD含PSU概念整体但没有真实CN2线束，**不能保证空载启动或待机**。本板只能在实际CN2合格且供方允许低压逻辑后采用；没有合格48→12V独立前级，如不能使用CN2则须另开发合规48→低压前级。禁止把PD启动电力、压缩机或48V风扇接本板。世界X35..59/Y143..159/Z12..18整个保守包络无碰撞；仍无线束/支架设计。

## 并发功率边界
从现有压缩机供方额定4.1A、最大7.5A，48V约196.8与360W。假设PD转换效率90%、辅助/风扇共35W、20W功率余量，400W自然对流没有合格23CFM风量，360+35+20=415W，禁止最坏峰值压缩机启动；240/0.9+196.8+35+20≈518.5W，不允许400W档同时运行。只有600W档实测满足23CFM和温度等原厂降额后，600−360−35−20=185W，最大PD并发理论166.5W。已有240W合同不可擅自切断或压缩机启动，先经协议协商并实际确认较低合同再许可；未知/未经认证当前实际机默认0W PD许可、禁止压缩机。4个模型单元测试实际通过；不是嵌入式硬件或性能认证。不得使用假设600W声称量产或200W制冷。
