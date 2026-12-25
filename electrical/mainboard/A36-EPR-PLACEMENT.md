# A36 · 左 48 V EPR 保护及 PD 去耦摆件

仅做真实PCB器件摆放（不是电路、布线或电源放行）；新增13件，10正、3背；旧636件及全部板框、固定21件、原98网519赋网焊盘原样保留。
新器件全部DNP、未赋网、排除生产BOM和位置文件。总649封装、5951焊盘对象，零线段/布线过孔/铜区。CPU/内存、电池及盘板不改。真实DRC 0违规、415预期未连。

| 位号 | 具体制造商候选 | 依据、未完成事项 |
|---|---|---|
| C850 | TDK CGA4J2X7R2A104K125AA | U7 VBIAS 100nF/100V X7R，TI要求有效40–140nF（额定≥63V，推荐100V）。[TDK偏压/温度曲线](https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/cga4j2x7r2a104k125aa.pdf) 50V约63nF@25°C、53nF@125°C（典型、图估），再乘0.9约47.7nF仅筛选；63–65V室温典型约52–54nF，最坏公差、老化、温度和实际偏压联合仍未验证，不能认为达标。 |
| C852 | Murata GCJ188R72A104KA01D | 100nF/100V X7R，原始VBUS高频旁路；实际有效值未测。 |
| C851 | Murata GRM188R71C105KA12D | 1uF/16V X7R，U7 VPWR要求有效≥0.3uF（2.7–4.5V），候选3.3V偏压有效值未验证。 |
| C853 | Murata GRM155R71H104KE14D | 100nF/50V X7R，U7缩放VBUS_LV，参考电路0.1uF而非4.7uF。 |
| C854 | TDK C3225X7S2A475K200AB | [4.7uF/100V X7S 1210](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C3225X7S2A475K200AB)，原始VBUS bulk；总输入电容、涌流、有效值和热拔插不合格前禁上电。 |
| R850/R851 | Panasonic [ERJ-2GE0R00X](https://industrial.panasonic.com/ww/products/pt/general-purpose-chip-resistors/models/ERJ2GE0R00X) | 背面0Ω候选，U7 RPD_G1/G2 到连接器C_CC1/2，冷电池链路，未连。 |
| R852 | Panasonic [ERJ-2RKF1002X](https://industrial.panasonic.com/ww/products/pt/general-purpose-chip-resistors/models/ERJ2RKF1002X) | 10k 1%，U7 FLT开漏上拉允许1.7k–300k；实际3.3V管理逻辑未定。 |
| C855/C856 | Murata GRM21BR71A106KA73K | 10uF/10V X7R，U6 VIN_3V3有效≥5uF、LDO_3V3有效5–25uF；3.3V偏压、老化和温度未验证。 |
| C857 | Murata GRM188Z71A106KA73D | 10uF/10V X7R，U6 LDO_1V5有效4.5–12uF，1.5V偏压未验证；低矮背面。 |
| C858/C859 | Murata GRM1555C1H331FA01D | C0G 330pF/50V ±1%各一，U6 CC外部总电容200–480pF，参考330pF。U7 típ74pF时筛选330+74=404pF；最高330×1.01+120=453.3pF，剩26.7pF给PCB寄生仅是粗略上界，不是完整SI测量。 |

原厂依据：[TI TPD4S480 §5.3/6.3.3/7.2](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf)、[TI TPS26750A Rev A §5.4 Fig8-11 p44](https://www.ti.com/lit/ds/symlink/tps26750a.pdf#page=44)、[TPS26750AEVM](https://www.ti.com/tool/TPS26750AEVM)、[PMP41115](https://www.ti.com/tool/PMP41115)、[Murata制造商目录](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en-us)、[Murata SimSurfing](https://ds.murata.com/simsurfing/mlcc.html)。

## 严禁上电：仍有安全缺口

- 左J3 EPR候选使用现有U7 TPD4S480（建议VBUS 0–51V，VPWR有效时VBUS绝对上限63V，VPWR=0时仅24V且低压输出直通原VBUS）；需确保VPWR有效后才升至48V，并验证启动、掉电、故障和拔插过程中不越界。典型缩放比0.42，48V→20.16V、50.4V→21.168V，U6建议4–22V；不能以典型值替代瞬态最坏值。20mA缩放电源限流、冷电池启动和实际状态机未完成。右J4的TPD6S300A仅SPR，禁止左EPR替用。
- 旧D3 SMAJ54A保持原位且不予放行：[Vishay原厂表](https://www.vishay.com/docs/88390/smaj50a.pdf#page=2) VWM54V，击穿60–66.3V，规定脉冲下4.6A对应最大钳位87.1V，超过U7 63V绝对极限。不代表每次脉冲一定达到87.1V，代表该候选无法据此保证保护；须实际进行瞬态、电源状态及钳位协调后重新选型确认，不在本轮移除或猜选替代。
- JAE [原厂MB-0362-5E产品资料](https://www.ttieurope.com/content/dam/tti-europe/manufacturers/jae/resources/MB-0362-5E_DX07_USB4_RECEPTACLE.pdf) 列DX07BD24JJ4 EPR 240W/48V/5A、具体DX07BD24JJ4R1100规格JACS-30353-36；[分销商网页](https://www.digikey.ca/en/products/detail/jae-electronics/DX07BD24JJ4R1100/17141433) 却列20V。必须取得精确料号的原厂签核规格、EPR认证和应用条件；保留机械母座，不认为已合格。
- 新高压候选的最小courtyard几何间隔0.58mm并非绝缘爬电/电气间隙认证；仍须实际叠层/铜层、污染等级、瞬态、EMI、SI和热压缩验证。CPU/DDR未公开ballmap、实际96GB支持未签核，不在本轮虚构器件或引脚。

## 实际验收

[正面](renders/A36-placement-front.png) · [背面](renders/A36-placement-back.png) · [斜视](renders/A36-placement-iso.png)；真实KiCad临时DNP可见视图，原生板仍保持DNP。三图已目检。新增包络最小courtyard间隔0.245mm；实际STEP 25机械实体，13新候选包络零相交，新正面至VC最小2.70mm、背面至电池名义0.50mm，均不含公差结论。[器件清单](a36-placement-bom.csv) · [原厂审计](a36-epr-audit.json) · [实际DRC](a36-layout-drc.json) · [实际几何](a36-layout-fit.json) · [严格保留校验](a36-layout-validation.json) · [逐字节源重建](a36-layout-rebuild.json)。现行 `place.py --output /tmp/a36-rebuild`；历史 `--a35-only`。不生成生产资料，不投板。
