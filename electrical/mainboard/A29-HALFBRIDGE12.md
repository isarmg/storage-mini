# A29 · 主12V 半桥和局部高频回路（DNP）
正式父 1288c70415e63a557ebc8a774085db27e8343eb7。此前A27、A28局部图纸是历史阶段，当前新增实际功率网；没有取消任何前级/各层独立保护，没有改变RS1=5mΩ、原6.8µH电感、30mm BTB、主板轮廓、机壳、铜桥、VC。所有这段DNP，不制板、不接电源。

## 当前物理连接
- QB1 (onsemi NVMFS6H858NLT1G) pins 1/2/3 S→BUCK12_SW, 4 G→HO, 5 D→BUCK12_VIN. QB2 (NVMFS6H848NLT1G) pins 1/2/3 S→GND, 4 G→LO, 5 D→BUCK12_SW. 原厂 488AA SO8-FL真实土地和原位置保留；L5 pad2→SW，pad1仍为独立RS1 upstream。U9 pin14/C205-1 SW bootstrap return实际在高侧source指端接入。原输入/输出电容组A28不移。
- 19只新增via-in-pad，每个环铜完整落在原厂实际焊盘多边形内，0.55/0.30mm source 5只，0.8/0.4mm drain/L5 14只，填孔铜帽在KiCad实际标志为filled/capped，供应商填孔/镀铜平整度、焊膏与X-ray未验。不用单纯阻焊代替填孔。
- VIN F面实际0.8mm接C424，In2/In3各0.9mm并行至C424/C425实际输入vias；GND F面0.8mm接C426真实返回，In8 0.9mm接相同局部返回。SW F面1.3mm从L5到QB2漏极，In3/In5各0.9–1mm实际三角分支及低漏到高源独立路径，保留原In7 Kelvin差分网和两端独立电压采样。无巨大SW铺铜面。现有铜和区轮廓逐个签名保持。新增过孔实际避让使In4/In6公共TRAY12填铜各从3383.387到3360.225mm²（−0.685%），In8 GND从3562.452到3541.035mm²（−0.601%），其余所有铺铜面积一致，DRC不能替代电流/热/电磁资格。
- 新 C503，Murata [GCJ188R72A104KA01D](https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GCJ188R72A104KA01-02B.pdf) 100nF±10% / 100V / X7R; 原厂L1.6±.2、W0.8±.1、T0.8±.1mm。背面(49.45,22.4) 90°，占位0.8×1.6×0.95保留。实际后板0.35mm铜到QB1漏极VIN via仅0.742mm，到QB2源极GND via仅0.759mm。和原5×1uF 100V构成独立局部旁路；这是高频旁路，不承担全部输入交流电流。B面名义z22.55–23.50，电池最高平面22，保守器件高度后0.55mm净，绝缘和装配公差/点胶未验；实际当前统一铜框和原壳CAD复核见[机械报告](../../mechanical/fpc/a29-halfbridge-fit.json)；当前STEP全部25个检测对象无干涉，最小VC净6.5mm、外壳净12.1mm。

## 电流、热和保护边界
原 [LM5149](https://www.ti.com/lit/ds/symlink/lm5149.pdf) 49–73mV电流比较器、5mΩ原shunt与A27温度/误差保守低限9.23A不变。A27 5.5A screening peak约8.43A、磁件RMS约5.75A、额定典型9A/40°C（并非封闭壳保证）。用户真实负载12×8W，11.4V母线10.864A且48V输入峰约13.8A，超过低保护阈值、磁件长期电流和原始满载规划。不得以软件强制绕过或降shunt。
- [QB1](https://www.onsemi.com/download/data-sheet/pdf/nvmfs6h858nl-d.pdf) / [QB2](https://www.onsemi.com/pdf/datasheet/nvmfs6h848nl-d.pdf) 是80V，4.5V、25°C指定测试电流下25mΩ与11mΩ最大导通阻；LM5149 真实最差自举/gate可能低至3.6–3.8V，**尚不能保证4.5V参数**。48V输入加尖峰必须验证低于额定并有实测安全裕量。无在此阶段认定门极足够、反灌/死区/温升合格。以4.5V/25°C条件、5.75A rms、D=.25估算导通损耗约0.207W/0.273W；不是热态上限或开关损耗。60V瞬态、关断反灌、bootstrap最低Vgs、实际开关振铃与箝位另验。
- 铜截面筛选：假定内层18µm、外层35µm、100°C铜ρ=2.18e−8Ωm（真实叠层/镀铜尚待厂方确认）。单条0.9mm×约12mm直通SW路径约16mΩ，双层并联约8mΩ；此为特定路径的上界式静态筛选，真实网络有并联分支/F面，不能直接视作全电感的串阻或额定电流。0.3mm孔、1.6mm板、25µm铜镀假定约1.48mΩ/via，两个低侧return约0.74mΩ并联；孔填料不计导电。温升/铜电流分配、回路电感须实际叠层及测试。直接SW源到漏路径仍实测12.254mm，必须另做EMI/振铃/布局优化，不宣称理想hot-loop。
- 上游BUCK12_VIN仅局部储能与实际FET漏极，未接真实PD/电池源；U9外部EC许可仍断开且EN 10k DNP，CNFG、EXTCOMP、PG/SYNCOUT未完成；三层电源EN独立低，12V线束尾部也未放行。用户要求30W CPU/每盘8W，整机当前真实许可仍为0。禁止实际通电试验。
- LM5149原厂也提供双相参考（§9.2.4），但当前PCB只有一相；第二相磁件、真分流、均流和匹配功率FET不得猜焊盘。A28 LM70880 16A双相筛选仍在限制区，不装作已经采用。后续优先真正更高功率双相或分层独立降压架构，保证每相热态过流/纹波余量；不可把额定和估算用作资格。

## 可复验文件
`place.py` → `halfbridge_a29.py` → `verify.py`；`verify_halfbridge_a29.py OLD_PCB NEW_PCB DRC_JSON`；`schematic_master_a29.py` + kicad-cli XML 导出与 `verify_schematic_master_a27.py`；`render_master_a29.py`。原始布局、机械STEP只读，后级电压/热/EC尚未放行。
