# Dock CTRL A1 / 制冷底座低压控制板设计意图（未布线、未放行）
**仅低压控制样板，不是可投板/上电版本。不包含市电或48V/5A供电级。** 当前主控尺寸70×60 mm，1.6 mm四层板，原生KiCad PCB、原理图和网表一一对应。世界坐标X35–105、Y80–140、Z12–13.6，元件上方保守包络到Z18。原底座93件XBF装配中，两者真实零相交；没有安装件和线束的公差/热/机械认证。原200×200×92 G4壳体、C14、左USB-C和两按钮不变。无需DP视频输出。

## 系统接口
- J1仅已调节3.3V辅助电源，不能接12/48V；LOP-600-48辅助12V需另建低功耗3.3V变换，推荐先依据TI TPSM365R6V3RDNR原厂RDN不对称端子及参考布局核对；目前无合格变换板与待机电源证明。
- 主机按钮仅发出独立短脉冲的隔离常开接点（AQY212GS候选）；后续要验证主机EC/power-button接点，不能用关PD模拟主机关机、电池主机也不能因此保证开机。
- 制冷按钮只提出请求，压缩机只能通过原厂ACRC-DC3010-01驱动/明确OEM许可接口；候选隔离常开接点不允许接48V母线、 motor phase或市电。缺实际驱动接口和电平、停机/急停证据，因此保持DNP；OEM最低重新启动间隔180s，已把参考模型120s改为180s并重新通过12项自动化单元测试；硬件重启时间仍未实测。
- U4 TPS3430监视心跳，U5/U6 SN74LVC1G11分别监管请求、watchdog、外部干燥状态与POWER_OK；低电压或未供电默认接点无驱动，候选仍须硬件锁存故障/独立复位、安全启动窗口、brownout实测验证。WDO是定时脉冲，不等同锁存故障；外部dry/power信号未经认证。MCU不拥有绕过联锁的接口。任何未知状态均不得授权压缩机。
- 两只SHT45因0x44相同地址使用独立软件I2C开漏；三只TMP117需要分别设址并真实放置冷板、主机盖及边缘最低温，不能板上测温替代。参考已有DEWPOINT-GUARD算法但尚未硬件资格化。安全探测包括湿度、三表面、漏水/凝露、三风扇反馈、主机状态。
- 三风扇连接器只传控制信号/逻辑地，2N7002开漏PWM候选，转速反馈须按最终真实电机电气属性确认电平及隔离；无48V电源通过这些JST GH低电流连接器。
- J14 PD请求/状态只是待对端确定的逻辑接口。USB-C EPR源板必须在另有受控功率路径且已协商电压后输出，不能在VBUS直接连接LOP固定48V。无DP视频功能。

## EPR供电级真实参考和安装障碍
TI PMP41115参考采用TPS26750、TPD4S480 48V端口保护、BQ25756、LM74502电源路径；官方文章证明电池输入OTG达48V/5A。但参考是电池侧双向而本机是LOP定压48V，必须重新确认source-only策略、VBUS OVP/反灌/限流、初始5V、USB-C EPR合格接口与e-marker电缆、5/9/15/20/28/36/48V和AVS、短路与热保护。未复制参考为可生产方案，未把48V直连USB-C。
- 官方PCB轮廓97.99×42.49mm，宣传总高约14mm。实测无脚壳CAD尝试位于压缩机上方有名义0干涉，但距压缩机主壳约0.15mm、内顶约0.5mm，热/隔振/覆铜/接插完全无足够裕量，不应安装。下方与胶脚真实相交14.12mm³。见mechanical-fit.json，五个位置只为可追溯筛查，并不证明不存在其他布局。原左USB-C与主控制板之间也有原压缩机支架，不能直接把PCB长到左接口。
- 压缩机名义48V×4.1A=196.8W，最大7.5A=360W；PD240W以94%效率假设约255.3W输入，三独立原风扇11.52W各仅为旧件参考，约34.6W；仅三项典型约487W、最大约650W，未计其它负载。额定600W不是当前风道的满载资格，最大工况不允许无条件240W与压缩机满负荷并开；需要总输入功率实测、PD动态能力约束、合适的负载优先级及硬件联锁。不能宣传200W制冷或已达到23CFM。
- 原C14、保护接地、AC保险/认证隔离由合规输入组件/PSU处理；本板不承载市电、PE不经MCU/信号地断开。未验证真实高低压净距、连接器或认证。

## 原厂资料
- TI [PMP41115](https://www.ti.com/tool/PMP41115)、[reference schematic](https://www.ti.com/lit/df/tidmdd3/tidmdd3.pdf)、[layer dimension p10](https://www.ti.com/lit/df/tidmdd4/tidmdd4.pdf#page=10)、[OTG 48V source description](https://www.ti.com/document-viewer/lit/html/SSZTD49A/GUID-60ACE381-58B4-4875-82CB-8A4DDA7CD044).
- TI [TPS3430](https://www.ti.com/lit/ds/symlink/tps3430.pdf#page=3), [SN74LVC1G11](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf), [TPSM365R6](https://www.ti.com/lit/ds/symlink/tpsm365r6.pdf), [TMP117](https://www.ti.com/product/TMP117).
- Rigid [48V QX1903VDL(H) manufacturer specification](https://rigidchill.com/wp-content/uploads/2022/10/48V-QX1903VDLH-Spec..pdf), p7 interval / p9 driver placement.
- ST [STM32G0B1CE datasheet](https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf); Panasonic [PhotoMOS AQY212GS](https://industry.panasonic.com/global/en/products/control/relay/photomos/number/aqy212gs); Nexperia [2N7002](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf); Sensirion [SHT45](https://sensirion.com/products/catalog/SHT45).

## Rebuild
KiCad10 and its standard libs: `/usr/bin/python3 place.py ; /usr/bin/python3 schematic.py ; kicad-cli sch export netlist -o DOCK-CTRL-A1.net DOCK-CTRL-A1.kicad_sch ; kicad-cli pcb drc --format json -o drc.json DOCK-CTRL-A1.kicad_pcb ; /usr/bin/python3 verify.py`。PCB零铜走线，DRC未连接属本次范围；原理图为项目本地passive型引脚设计意图图，不是已完成ERC的生产原理图。DNP是待核器件/接口，图中包络模型只展示概念实体尺寸，不是原厂STEP。正式电路须继续验证、选择电源、OEM pinout、固件、联锁、ESD、实际散热和线束。禁止使用该PCB上电/投产。
