# A30 — U10/U11 真实局部参考时钟电路（DNP）

以正式 A29 c09256b5 为基线，U10/U11中心不动；原455封装位置/朝向原样，445对象完全相同，另10原空件按真实电路赋网；原320已赋网焊盘、1268旧铜对象、25原有区轮廓及外形全部保持。新增30背面低矮件，最终485封装、5463焊盘、1678铜对象（320 via），29原生填铜区。两独立实际PCB（候选、源重建）DRC 0/0，规则不变。

## 原厂资料与接点
- Renesas [9DBL0853ANDGI 产品](https://www.renesas.com/en/products/9dbl0853/part-details/9dbl0853andgi)；[9DBL02x3/04x3/06x3/08x3 datasheet](https://www.renesas.com/en/document/dst/9dbl02x3-04x3-06x3-08x3-family-datasheet)，p4 pinout，p5–6 Table1，p12 Supply Current，p13 supply ratings，p14 control，p31 PSC-4212-01 Rev02 NDG48P1 land。6×6×0.9±0.1mm，.40 pitch，.55×.20周边焊盘，6.30/5.20外/内跨距，EP4.10。实际12个EP填孔封口过孔，单片6个，全部位于EP内；9分锡膏1.13×1.13mm，覆盖68.36%。生产via工艺待供应商。
- 每片六地针8/9/22/29/40/49接真实地，F实填22.950/22.950mm²、In1实填107.027/103.624mm²；原旁边12V输入/输出铜仍分开。U28/U56不做虚假跨网。
- 核心针12/20/38接独立本地3.3V，RX针5、PLL针30和VDDIO 13/21/39/47经各自磁珠滤波；每电源脚一个100nF，局部四组各1uF。
- Murata [MLCC厂家型号表](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-2608e.ashx) GRM155R71A104KA01D及GRM188R71A105KA61D；[磁珠厂家型号表](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-fb-s-2602e.ashx) BLM15AG601SN1D，600Ω@100MHz、300mA、0.52Ω最大直流。未来需确认偏压有效电容、滤波阻尼、热态和电源时钟噪声；实际源未连接。
- 每片CKPWRGD_PD# 48用4.7k 1%下拉，35µA最大内上拉筛查约0.165V，低于0.25×3.135V＝0.784V；默认禁用，无EC许可。LOS 31真实10k上拉至同片本地供电。模式针2内部三态中点选择bypass fanout，3/4真实DNC。U11未用OE5/6/7针37/43/46经1k上拉，三35µA下拉最大压差0.105V；SADR1经10k上拉地址高，U10内部下拉。管理未接。
- 每片保守3.3V额定最大10mA analog+32mA core+45mA IO＝87mA，双片174mA；3.465V约0.603W。IO磁珠0.52Ω ×45mA＝23.4mV，模拟10mA约5.2mV；3.3V±2%未来源的低端3.234V留有约75mV相对于3.135V最小值的静态筛查余量，**并非实际稳压或时钟SI合格**。
- 12 SSD+1 boot的8+5输出数只作接口资源预算；CPU真实参考时钟输出、时钟差分和输出终端、SMBus、真实系统许可、供电稳定性及PCIe SI仍未知。174个物理针逐一从KiCad导出的原生XML匹配，114已赋网，60未赋网，真正DNC只有3/4两片共4。不可制造或上电。本地GND仍真实，未编造未知CPU球位。

## 真实验证
- `place.py` 调用 `clock_a30.py`，`ndg48p1.py` 生成实际原厂land。候选严格检查 `verify_clock_a30.py`；完整独立源重建原对象相同，两片新增F.Cu地铜明确高于原电源区的优先级1（原有25区优先级不变），解决原先同优先级相邻边界分配，左TRAY12_SRC的剩余面积71.021459mm²，约保留原区96.38%。源重建余历史右前TRAY12_SRC角舍入0.056939924mm²；只允许该明确区域小于0.06mm²/0.08%；根新priority源码独立完整重建另仅历史F TRAY2_12V X31,Y−31.55角舍入0.011481516mm²/0.012635%，此区域限制0.012mm²/0.015%，同网锚定完全一致、单连续outline、异网实际填充交集0，两版DRC0/0。严格候选门槛不放宽。
- `verify.py` 全局原功能检查，`a30-refclk-validation.json` 既有所有区填铜面积与新增地实填；`a30-refclk-drc.json` 原规则0/0。原In5盘3铜保持97.37%，新增慢控制使用In7。
- `SM128-A30-refclk.kicad_sch` 原生局部原理图；`a30-refclk-pins.csv` 与 `a30-refclk-schematic-validation.json` 原生XML逐针比对。
- [全板正面候选](renders/A30-refclk-populated.png) · [背面候选](renders/A30-refclk-populated-back.png) · [局部实际铜读回](renders/A30-refclk-copper.png)（灰为未赋网，红/橙原有12V输入/输出区）。候选渲染仅临时显示DNP器件，真实PCB仍DNP。
- [名义机械碰撞核查](../../mechanical/fpc/a30-clock-fit.json)。主板正面平面25.1，VC下表面30，背面23.5，电池顶部22。新后件保守最大0.95mm，电池面余0.55mm。背面装配公差和绝缘仍须验证。本轮不改变现行壳体、统一铜桥和盘板。

## 填充次序审计
原A30候选同优先级和新源独立重建的差异记录 a30-refclk-equal-priority-audit.json；旧候选与新priority修正实际对照 a30-refclk-priority-delta.json，两套真实同网接触锚定不变、异网物理交叠0。重建检查 verify_clock_a30_zone_order.py 只允许两个已实际证实的历史TRAY12_SRC和TRAY2_12V明确区域极小角舍入，其他所有区必须XOR为0。两新F地铜在源 clock_a30_priority.py 明确设置优先级1。
