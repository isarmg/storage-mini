# A35 · 三层盘组边带逻辑及右口 USB 保护候选摆件

基于官方 A34 `4f904a6eab04e464f9f821d79f1d340a900e37bf`。依用户要求继续只作元器件布局、不布线。主板增加44件实际有焊盘和机械模型的 DNP 候选（8芯片、9电容、27电阻）。不为增加密度补虚设器件，不做高速网络/电源连线，不承诺电气功能已实现。

## 功能差距与真实器件依据

| 功能 | 旧板观察 | A35新增候选 | 边界 |
|---|---|---|---|
| 每层四盘独立 PERST# 资格 | U29/U30 是A/B公共复位资格门，C缺同类公共门；三层每盘独立资格门未摆件 | U70 TI SN74LVC1G08DCKR 补C公共门；U71–U73 TI SN74LVC08ABQAR，每层四独立AND；每颗近端100nF、电源/许可及各输出默认低偏置预留 | 单纯门逻辑候选，保留已有U29/U30；不会创造CPU根端口。最终输入电平、极性、掉电顺序及整盘独立复位须根据AMD/盘端协议核实 |
| 三层管理边带故障隔离 | 尚无三套独立管理分支隔离器；不应把共享管理线断言为每个盘独占 | U74–U76 TI TCA4307DGKR，单独EN、READY及各分支SDA/SCL上拉位置，100nF近端去耦 | 2.3–5.5V、400kHz管理边带候选，不用于PCIe、USB4、REFCLK或高速差分；若同地址设备共享上游，必须分支互斥使能；主机上游上拉另待逻辑/电容核验，支路上拉不重复装 |
| J4 右侧USB-C低速边带防护 | U18/U51为高速差分ESD候选，不能代替CC/SBU及USB2的独立保护 | U77 TI TPD6S300ARUKR，CC1/CC2/SBU1/SBU2 四路OVP、CC/SBU与D+/D−六路ESD；1uF/16V VPWR、220nF/50V VBIAS、10k FLT上拉 | 仅右侧J4 SPR/5V本机端口，24V级短路容忍不能用于左侧48V EPR；USB2两线使用D1/D2 ESD而不是USB2 OVP；3.3V供电、DRP/DFP、dead-battery接法、FLT接法、实际钳位和DP Alt Mode须独立确认 |

原厂依据（真实器件几何/工作条件而不是臆造针脚）：

- [TI SN74LVC1G08，DCK五针、Ioff](https://www.ti.com/product/SN74LVC1G08)。[TI SN74LVC08ABQAR](https://www.ti.com/product/SN74LVC08A/part-details/SN74LVC08ABQAR)，[BQA0014A 实际焊盘图](https://www.ti.com/lit/ds/symlink/sn74lvc08a.pdf#page=31)：封装名义2.5×3 mm、高0.8mm，14周边焊盘0.6×0.25mm、0.5mm节距，中心裸焊盘1×1.5mm及1处0.95×1.38mm锡膏图形。不新增裸焊盘过孔。
- [TI TCA4307DGKR](https://www.ti.com/product/TCA4307/part-details/TCA4307DGKR) · [DGK0008A 焊盘与布局](https://www.ti.com/lit/ds/symlink/tca4307.pdf#page=23)：3×3mm主体、1.1mm最大高度，8焊盘1.4×0.45mm，两列中心距4.4mm、0.65mm节距；图样为候选铜焊盘，VRML为原厂尺寸简化本体/引脚，不冒称实测模型。
- [TI TPD6S300ARUKR](https://www.ti.com/product/TPD6S300A/part-details/TPD6S300ARUKR) · [RUK0020B 焊盘/钢网](https://www.ti.com/lit/ds/symlink/tpd6s300a.pdf#page=34)：3×3mm主体、0.8mm最大高度，20周边焊盘0.6×0.2mm、0.4mm节距、中心焊盘1.7mm方形，4×0.75mm锡膏窗口。无布线过孔。
- [Murata 0402 100nF 16V X7R](https://www.murata.com/en-global/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=GRM155R71C104KA88%23)及[0603 1uF 16V X7R](https://ds.murata.com/simsurfing/mlcc.html?partnumbers=%5B%22GRM188R71C105KA12%22%5D)，[TDK C1608X7R1H224K080AB 220nF 50V X7R](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1608X7R1H224K080AB)。VBIAS原厂要求电容额定电压至少35V、有效容量至少100nF，选50V/220nF物理候选以便验证降容；未证明实际工作偏压下达到最低值。电阻100k/10k/4.7k只是待核偏置候选，须按泄漏、总线RC/负载及上电诊断实测再锁定，不声称是原厂唯一参数。

## 实际物理布局和验收

- 保留原592封装/5751焊盘原生块与所有原生非封装块；固定21件（CPU、4内存、板载盘、各接口/固定孔、3保护器）及122×122mm主体边框、USB中心76mm、BTB中心距30mm均不动，机壳128×128×50mm，主板8mm预留不改；盘板及电池板不改。
- 3组背面规则阵列：A、C、B分区并按原固定孔及BTB背面专门逃线带避让，每组12件，另C公共资格4件；右USB保护4件正面近J4。该候选保留CPU到BTB主要高速走廊，不依据匿名球位假定DDR/PCIe拓扑，不额外加retimer或PCIe交换芯片。
- 实板636封装（183正/453背），5925焊盘对象；新增174焊盘全部未赋网，原98网/519赋网焊盘UUID及几何逐对象保留。44新封装全部DNP、排除BOM/贴装输出，候选清单仍完整列出。0线段/0布线孔/0填铜区；实际DRC零违规，415未连为预期；新增同面保守实体/原生courtyard最小间隔0.24mm。
- [真实原板验证](a35-layout-validation.json) · [实际DRC](a35-layout-drc.json) · [实际STEP检查](a35-layout-fit.json) · [源重建](a35-layout-rebuild.json) · [实际坐标/候选BOM](a35-placement-bom.csv)。44新增件与25个真实原装配SOLID的保守体积交集为0，新增前面到VC最低名义3.95mm、背面距电池名义平面0.40mm；不含制造公差和实际压垫。
- [正面原板渲染](renders/A35-placement-front.png) · [背面原板渲染](renders/A35-placement-back.png) · [斜视原板渲染](renders/A35-placement-iso.png)；仅为候选DNP组装显示临时开启模型。不代表实装照片。已目检右口保护与背面三组矩阵。
- 源复现：`/usr/bin/python3 electrical/mainboard/place.py --output /tmp/a35-rebuild`，两次独立生成 PCB/元数据/CSV字节一致；A34恢复专用选项 `--a34-only`。 `/usr/bin/python3 electrical/mainboard/verify.py` 当前检查实际PCB并独立重构A34基准；`python mechanical/fpc/verify_a35_placement_fit.py` 重做装配检查。真实图由 `render_placement_a35.py` 生成。旧布线脚本仅历史，严禁在当前摆件入口调用。
- **未锁定且不虚构**：AMD HX470正式球图/SVI、96 GB四颗LPDDR5X实际封装与训练、13根独立PCIe端口、各盘高速排线、USB4 PHY/DP切换能力及生产EMI/SI/PI、屏蔽罩高度等。待真实AMD资料或样机验证再决定是否补充对应去耦、信号器件以及屏蔽。主板仍未布线、不可投板或上电，旧依赖真实铜面的热结果仍历史。
