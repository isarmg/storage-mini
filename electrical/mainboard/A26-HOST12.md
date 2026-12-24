# A26 · 主板三路独立受保护12V盘板供电（局部电源网）

**禁止投板、连接电池或上电。** A25盘PCB、外壳、三VC/铜桥、三数据BTB、CPU/内存及USB-C完全不改。仅完善三层M.2宿主侧三个12V接口及电源分路：先前仅有两路未接网的母座，不能代表三层电源已完成。

## 真实主板和局部原理图

- [真实KiCad主板](SM128-mainboard.kicad_pcb) · [正面](renders/A26-host12-top.png) · [背面](renders/A26-host12-bottom.png) · [候选装配预览](renders/A26-host12-populated.png) · [实际引脚原理图](SM128-A26-host12.kicad_sch) · [PCB逐针表](a26-host12-power-pins.csv)
- [A24回归](a26-host12-validation.json) · [DRC](a26-host12-drc.json) · [电压电流筛选](a26-host12-power-budget.json) · [实际铜面坐标](a26-host12-plane-geometry.json)。

主板J5和J6（−48,−37.65）、（48,−32）原位置及角度完全保留；新增J9（38,−41）朝右、U56（38,−48.75）。J5/J6/J9均真实Molex 2053380002（两针SMT），3路同原厂TPS259470LRPWR（U27/U28/U56）。A24原435封装坐标、面、角度及焊盘几何逐项保留，202个原赋网焊盘、666原铜对象完全保留；实际452封装、5397焊盘、965铜对象，0违规/0已赋网未连，规则不变。三路12V分支独立连接至各自J端1号焊盘；2号为真实共地。每路EN独立10k硬件下拉，无外源、DNP。OVLO 100k/10k 0.1%，约13.2V，含原厂阈值和电阻公差约13.00–13.48V；909Ω 1%按数据表750Ω端点比例初筛约3.24–4.03A，必须验证实际值/瞬态。DVDT 6.8nF候选；原厂AUXOFF/FLT/ITIMER本轮未接，ITIMER开路按原厂最短空白；真正满足独立EC使能、故障检测和恢复互锁尚未实现。所有接口、局部新件和RS1均DNP。原理图实际XML与70个已赋网物理针完全匹配，未赋网引脚明确NC。

[TI TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) 表5-1、6.5及§7.3：470L与盘板474L共原厂RPW0010A，470L主动限流及热/故障锁断、始终反灌阻断。热态45mΩ上限按3A和原厂温度范围；精确909Ω电流阈值和封闭舱热测试未放行。1µF 25V0603 X7R候选 [Murata GRM188R71E105KA12D](https://ds.murata.com/simsurfing/mlcc.html?partnumbers=%5B%22GRM188R71E105KA12%22%5D) 0.95mm最大高度及±10%铭牌公差，实际直流偏置有效容量、12V开路瞬态钳位与端子热未合格。保护阻容仍需逐订货后缀、DC偏置和故障波形确认。

主板公共12V源网 `TRAY12_SRC` 实接现有RS1下游2号焊盘（RS1仍DNP，1号和U9未完成主功率级绝不连接）。两个真实In4/In6填铜面沿右侧及前区，每面3409.919mm²；三组独立分路为In3、In5并行铜，In8及B.Cu真实GND与原U9地通过过孔连通。真实接地不是新孤立名称。未锁整板层压/阻抗与铜厚，本轮电源分区不能当作PCIe参考层资格。

## 线束及供电上限

[Molex Pico-Lock 2053380002](https://www.molex.com/en-us/products/part-detail/2053380002) 配[2053410202](https://www.molex.com/en-us/products/part-detail/2053410202)及[2053425028](https://www.molex.com/zh-cn/products/part-detail/2053425028) AWG22，依据[原厂2053410000-PS第4页](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/205/205341/2053410000-PS-000.pdf) 两针AWG22额定5A（6.5A是AWG20条件），环境与温升合计不得超过105℃。30次插拔为原厂上限，禁止带电插拔。端子绝缘线径1.2–1.5mm，不可能直接穿过122mm VC、铜桥与壳的约0.274mm狭缝。前侧另设低轮廓功率柔板兼容候选，3路竖直通道及1.5mm名义弯折，4mm宽、0.2mm总厚、双独立1.65mm×70µm铜，端部过渡/应力释放/实际拔插及热电资格尚未完成。见[真实局部CAD](../../mechanical/fpc/A26-front-power-corridors-partial.step)及[实验证据](../../mechanical/fpc/a26-host12-power-fit.json)，不是完整线束。

使用实际填铜二维片电阻网格、80℃铜电阻率及假设外层35µm/内层18µm，计算各层3A供电和回流压降；真实电源/负载面、有限假设过孔电阻而非测量。计入两级45mΩ eFuse、两端四个40mΩ老化接触筛选值、AWG22及功率柔板、25mΩ附加工程裕量，结合A25每层4×7W及92%降压假设，三层满SSD源功率约103.17W（12V）或104.36W（11.4V），即使不含CPU和主降压损耗，也不能用于100W电池峰值并发。必须按系统实际输入合同/电池功率限制、逐层逐盘启动、独立电流与温度监督以及SSD功耗限额做调度；不得假定CPU功率可叠加。

主板U9 LM5149原L5 4.7µH−20%在48→12V/396.3kHz纹波约6.04A，原RS1 5mΩ±1%按49mV最小比较门槛仅9.70A峰值；当三层最差供电需求约9A以上，电感峰值约12.17A，原主级不够。不能直接降低分流电阻掩盖磁件、MOSFET和峰值限制的设计矛盾；应独立确认实际电流、限流范围、SOA、热、环路和电池工作点后再重定主级。当前只接RS1下游节点，不闭合主级或使能。

盘板A25 True-RCB仍保持，后续低阻组合选型见[M2-A26筛选](../../storage/pcb/M2-A26-LOW-RCB-SCREEN.md)。

[前部功率柔板局部真实CAD视图](../../mechanical/fpc/A26-front-power-corridors.png)。
