# A25 · M.2 12V → 3.3V 降压及四路独立电源

**禁止投板、装机或上电。** 本轮真实完成原厂焊盘、完整局部功率网及四盘电源布线；并非系统供电、动态稳定性、EMI、额定或制造放行。128×128×50mm外壳、A24主板、A22的102×36mm G4短盘板、0.8mm PCB、三层4mm盘湾、完整122×122×2mm VC、三独立铜桥、SSD及三BTB/FPC机械坐标不变。E1.S A1未修改。

## 实板与原理图

- [实际PCB](SM128-M2.kicad_pcb) · [DNP真实正面](renders/A25-top.png) · [背面](renders/A25-bottom.png) · [候选装配预览](renders/A25-populated.png)（仅render复制件解除新件DNP；当前PCB仍DNP）
- [12V输入及DC/DC原理图](SM128-M2-A25-input-buck.kicad_sch) · [四盘电源原理图](SM128-M2-A25-branches.kicad_sch) · [逐引脚实际PCB网表](m2-a25-power-pins.csv)
- [原板逐对象回归](m2-a25-validation.json) · [实际DRC](m2-a25-drc.json) · [实际In4/B.Cu填铜](m2-a25-bus-plane.json) · [静态/动态与热筛选](m2-a25-power-budget.json)
- [真实三层组合STEP](../../mechanical/fpc/A25-122-VC-three-bridge-stack.step) · [CAD回读](../../mechanical/fpc/a25-stack-fit.json) · [组装俯视](../../mechanical/fpc/A25-assembled-top.png) · [实CAD同层叠加](../../mechanical/fpc/A25-same-layer-overlay.png)

A22原板33封装、697焊盘和286铜对象；A25实读83封装、911焊盘、742铜对象，所有原286铜对象逐坐标/网/层/宽/孔完全保留。仅U1、L1、U11–U14原六个占位换为真实器件，其余原27封装坐标和所有焊盘逐项一致。无新背面元件；原G4轮廓、零开槽、四盘母座、J11及120针BTB完全不动。KiCad 10实际0违规、0已赋网未连，未降低规则。真实原理图从当前PCB已赋网及原厂编号自动读回，仅电源部分（不代替高速信号原理图）；导出96个输入/降压实际已赋网针、180个分路实际已赋网针逐一核对全部一致。未取得系统完整控制逻辑。

## 功率拓扑及原厂器件

J11独立Molex 2053380002 / 12V → 原U3 TPS259474LRPWR保护 → M2_12V_PROT → U1 TPS56C215RNNR同步降压 → L1 XAL7020-122MEC → 两层并联3.3V公共母线 → U11/12/13/14独立保护 → S1/2/3/4_3V3 → 原九个M.2供电脚。四路负载网绝不彼此短接；eFuse内部背靠背FET具真实双向隔离和反流阻断。

- [TI TPS56C215原厂SLVSD05H](https://www.ti.com/lit/ds/symlink/tps56c215.pdf) §4、表6-2/6-3、§7.2及RNN0018A 4222688/E。3.5×3.5mm HotRod QFN，1mm max；原厂18针、分割锡膏窗口真实建库，具有VIN、PGND、SW、BOOT、EN、SS、FB、VREG5、MODE/PG实际网和连接。1.2MHz DCM ILIM-1选62k/51k，反馈45.3k/9.88k 0.1%，标称3.351V用于线损补偿，稳态参考电压及分压公差计算上界3.390V/下界3.312V。EN物理10k下拉、SS 100nF约10ms软启动，PG上拉VREG5但未接系统控制器。原厂3.3V条件推荐1.2µH、88–500µF有效输出电容及40µF有效输入电容；须验证控制环、瞬态和配置。
- [Coilcraft XAL7020-122MEC](https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xal/xal7020/xal7020-122/) 与[原厂871-3图](https://www.coilcraft.com/getmedia/0197e98c-67f7-4375-9e38-14d7376a46f3/xal7020.pdf)，1.2µH ±20%，8×8最大平面、2.0mm最大高；真实1.47×6.5mm焊盘，间隙1.78mm，标记侧接SW。25℃的Isat 17.6A（原厂30% L降额定义，见原图）、7A/20℃温升、10A/40℃温升是参考而非封闭三层实装资格。
- [TI TPS25947 SLVSFC9C](https://www.ti.com/lit/ds/symlink/tps25947.pdf) §5/6，§7.3/§8以及RPW0010A原厂铜/锡图：原U3及每盘TPS259474LRPWR，2×2mm QFN，最大1mm。四路独立1.24k 1%设2.689A典型切断阈值。以±15%器件筛选及1%电阻估算2.263～3.123A，实际任意2.69A料号的保证范围须原厂确认。单盘7W在3.135V下2.233A，低端距阈值仅30mA，峰值/浪涌未放行。ITIMER按原厂可开路获得最短稳态过流断路延时；PG/PGTH本轮开路，不冒充已连接监督。EN各自10k硬件下拉，DVDT各6.8nF候选，OVLO各19.1k/10k 0.1%，标称3.492V，含原厂阈值公差3.438–3.564V；它仅是次级切断，不能保证SSD绝对最大电压。暴露控制、独立使能与主机互锁/监测未实现，全部DNP。
- C51–56：Murata GRM31C81E226KE11L ×6，22µF 25V X6S；C57–62：GRM31CR61C476ME44L ×6，47µF 16V X5R；C65：GRM21BR61C106KE15L 10µF 16V X5R。实际候选焊盘/网与最大高度模型，有效电容不是铭牌总和。按公差、温度和10%老化假设，计算DC偏置留存下界；输出要≥51.0%且总88–500µF，VREG5要≥68.3%且≥4.7µF，[原厂Murata曲线工具](https://ds.murata.com/simsurfing/mlcc.html)原始工作点数值未取得，需原厂数据及板上实测。X5R输出上限85℃，工程目标温度须更低。阻容辅助件其余以规格定义、精确订货后缀和回路测试未放行。

## 铜与电压筛选

公共母线F.Cu 2.8mm、In4.Cu实填1558.136mm²及B.Cu 1171.249mm²，后者仅电路带且避开SW/电感区域，八个来源过孔与每路双过孔、每盘0.8mm In3+1.0mm B.Cu及母座三层原0.35mm走廊并联。In1原GND完整保留。没有实选板厂铜厚/层压结构；80℃、内层18µm、外层35µm、每个真实过孔1mΩ只是筛选假设。依据实填铜二维片电阻、0.25/0.125mm栅格计算，3.3V公共母线最大13.66/13.39mV。模型以理想源端、每盘7W且3.135V时的2.233A恒定负荷为输入；既非实测也非严谨上界，源、回流、via/接触及附加压降仅25mV工程余量。真实模型与每段铜线电阻、并联组合见JSON。各座最差静态筛选3.147/3.152/3.145/3.156V，距3.135V下限最少10.24mV；最高空载3.390V距3.465V上限74.9mV。

**动态明确未放行**：1.2MHz开关一个周期未响应、理想零ESR及不计SSD内部电容时，88µF有效电容对单盘2.233A步阶约21.1mV下降，四盘同跳约84.6mV；仅靠本次最差10.24mV静态余量，需要理想有效181.8µF或727µF，后者已经超过厂商500µF建议上限。此算例不是实际环路瞬态，不通过电子负载低温/高温/启动/断电/故障/四盘同跳验证不得释放。若只降低开关导通电阻，至少需热态Rds(on)≤36.15mΩ获得30mV动态余量或≤27.19mΩ获得50mV；仍须True-RCB及独立精密限流。TPS25981标6mΩ但外置FET只支持OFF反流阻断，TPS25982热态4.5mΩ但非始终反向隔离，不能以低阻取代本轮保护；可后续独立验证真正低阻背靠背MOSFET及判断器，保留原器件方案直到证据完成。

## 三层热、供电与实物门槛

8.93A每层恒功率最差电流、1.68A名义峰峰纹波（−20%感量未含热态偏移为2.10A）；电感80℃最大DCR估算0.01582Ω及铜损1.27W，不包含磁芯和开关损耗。每盘eFuse热态45mΩ最大值时约0.224W，四路约0.897W。三层28W/层加eFuse损耗、假定92%效率时约94.23W 12V输入，尚未含原U3、线束、待机、CPU；100W电池模式明显不能与全盘峰值和CPU峰值叠加。要求系统功率限制、逐盘顺序启动、逐层电感/开关/MLCC/BTB热点及铜厚温升、12V线束、隔离绝缘和真实SSD在位功率实测。原U3 EN仍默认低且与宿主安全互锁未连接；禁止绕过。

实体CAD使用实际PCB读回边与83封装XY、制造商或保守器件包络（非每个器件真实厂商STEP），三层重开359有效实体，PCB与三铜桥/VC、FPC及其他已建模结构均0体积交叠，服务区最高件仍J11名义只余0.35mm；新增最高电感2mm名义留1mm，实际温升、焊接公差及TIM均未认证。主板/壳/原机械接口均不改。所有A22历史数据仅用于回归，不再作现行电源描述。

## 重建和核对

以正式A24父 b8345f69b083294506d650f37d27336dc1741c4c 的A22盘板为基线（PCB SHA256 0fd6c384f4ce94a7a5c972aa6df206f06c975755ef8de347f9767a20c8f946c0）。KiCad 10.0.6系统Python需numpy：
`/usr/bin/python3 storage/pcb/build.py --only M2`；
`kicad-cli pcb drc --format json -o /tmp/A25.json storage/pcb/SM128-M2.kicad_pcb`；
`/usr/bin/python3 storage/pcb/verify_a25.py OLD_A22_PCB /tmp/A25.json`；
`/usr/bin/python3 storage/pcb/verify.py`；
`/usr/bin/python3 storage/pcb/schematic_a25.py`，导出两份KiCad XML网表并经verify_schematic_a25.py；
默认Python含NumPy、SciPy、matplotlib、CadQuery：
`python storage/pcb/power_budget_a25.py`、`python mechanical/fpc/verify_a25_stack.py`、`python mechanical/fpc/render_a25_stack.py`、`python mechanical/fpc/render_a25_overlay.py`。板读回结果及FPC名义装配不是量产资格。
