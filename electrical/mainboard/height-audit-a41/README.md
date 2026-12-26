# A41 · A40主板背面最大封装高度资格审计（仅研究，不改板）

**结论：目前真实已核包高未发现需要新的翻面或更换封装的证据。** A40仍为唯一现行无布线主板，板、器件型号、封装、全部21固定件、机械、网络均不改。这不是整机装配/电气或电池隔离合格认定。

## 1. 实板与几何基准

读取正式A40 `SM128-mainboard.kicad_pcb`（SHA256 b774c2085c29148a51eaac26093c5a955627e1a40066de5b94c43d250c40cdb7），用 KiCad 10 PCB API 核对真实位号、封装名、UUID、板面、DNP、实际焊盘。675封装/6003焊盘、98网/519已赋网、0走线/路由孔/铜区，背面460个位置。原A40实DRC0违规/415未连另有[校验记录](../a40-layout-validation.json)。

正式[机械Z堆叠](../../../mechanical/README.md)的电池名义Z2–21、隔离**预留**Z21–22、基板背面Z23.5、正面Z25.1；[原STEP验证](../a40-insulation-fit.json)实测主板基板Z23.5–25.1、VC1 Z30–32，原源不含电池包/MYlar真实实体。原实际基板和25实体保持，不增加假设电池实体。

对来源中的最大包高或最大T尺寸 h_max，仅计算未含装配公差的几何量：

- 元件最低Z = 23.5 − h_max
- 至隔离区上限余量 = 1.5 − h_max
- 至名义电池包络上限净距 = 2.5 − h_max

最大现有数值1.10mm对应隔离区之外0.40mm、距名义电池上限1.40mm；如果焊后增加高度、基板Z/厚度偏差、翘曲和隔离层压装误差的不利总值超过0.40mm，则不能维持该1mm预留。实际误差尚未取得，不能把0.40mm当验收余量，也不能把1mm预留当实际麦拉厚度。电池固定、支架、真实BMS、膨胀、片材绝缘耐磨/耐压与熱隔离另需确认。名义3D占位包括顶部标记，其几何尺寸不代替原厂最大包高。

## 2. 来源分类与覆盖

| 当前背面元数据名义高度 | 位置数 | A40已有包高证据 | A41新增数值证据 | 尚无原厂最大高 |
|---|---:|---:|---:|---:|
| 1.10 mm | 18 | 10 | 8 | 0 |
| 1.00 mm | 4 | 0 | 4 | 0（U42为条件包高） |
| 0.95 mm | 69 | 0 | 24 | 45 |
| 0.90 / 0.80 / 0.65 mm | 12 | 0 | 0 | 12 |
| 0.55 mm | 134 | 1 | 35 | 98 |
| 0.50 / 0.42 / 0 mm | 223 | 0 | 0 | 223 |
| 合计 | 460 | 11 | 71 | 378 |

71个新增数值证据中，62来自Murata原厂料表最大T（9种电气base PN、10种BOM字符串，D为候选字符串后缀，包装后缀未单独核定）；2个直接来自原厂具体器件图，5个TI同包编号交叉证据，1个原厂网页PDF视觉核实未取得原始PDF字节，1个U42原厂条件性包高。已有11来自A40，未重复申请料件。**82不是82个制造/封装完全合格位号**；其中存在条件、来源形式不同及DNP。378未知包含9个无模型的测试点；实际铜/阻焊/焊锡堆高亦未承诺为零。45个名义0.95未确认位号都是未锁料，不能拿常规0603高度代替。

### 关键原厂包图

| PCB原位号 | 真实候选料号／PCB封装 | 原厂包高最大值（mm） | Z22之外几何余量（mm） | 证据与说明 |
|---|---|---:|---:|---|
| U47 U53 U64 U65 U66 | TPS3700DDCR / TSOT-23-6 | 1.10 | 0.40 | [TI commercial](https://www.ti.com/lit/ds/symlink/tps3700.pdf) PDF p.23明确DDC 6的真实订购料号；该下载版无包图，交叉使用[TI TPS3700-Q1](https://www.ti.com/lit/ds/symlink/tps3700-q1.pdf) PDF p.23 DDC0006A尺寸图，4214841/E。仅共享包编号，不替换成Q1 |
| U55 | SN74LVC2G17DCKR / TI_DCK0006A | 1.10 | 0.40 | [TI原厂](https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf) PDF p.31 DCK0006A，4214835/D |
| Q43 | PMF250XNE / SOT-323_SC-70 | 1.10 | 0.40 | [Nexperia原PDF](https://assets.nexperia.com/documents/data-sheet/PMF250XNE.pdf#page=10) 2024-02-02 p.10 图18，A最大1.10；官方网页PDF已逐图查看，直取文件及官方备用URL返回403，故无真实字节及哈希 |
| Q42 | NTS4172NT1G / NTS4172N_CASE419 | 1.016 | 0.484 | [onsemi](https://www.onsemi.com/pdf/datasheet/nts4172n-d.pdf) p.1 CASE419/PDF p.5 98ASB42819B Issue R 2022-10-11；公制A最大1.00，图说明控制单位inch，0.040 in=1.016mm保守采用 |
| U42 | TPS3430 / TI_DRC0010R | 1.00（条件） | 0.50 | [TI TPS3430](https://www.ti.com/lit/ds/symlink/tps3430.pdf) p.29商业订购号TPS3430WDRCR、p.34图DRC0010J；[TI TPS3430-Q1](https://www.ti.com/lit/ds/symlink/tps3430-q1.pdf) p.36图DRC0010R，均1.00。板上未冻订购后缀及图版对应，不把同高视为焊盘/工艺合格 |
| C219 | GRM188D72A105KE01D / C_0603_1608Metric | 1.00 | 0.50 | Murata原厂下表，名义模型1.1≠最大T |

### Murata原厂最大T

原厂 [Part Number List MLCC static 2608](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en-gb) 明示 T size (mm Max.)，不能把发布新闻中的典型厚度当最大高度。真实KiCad值字符串与该表电气base PN 精确匹配。电气DNP/包装后缀及实际采购未放行。

| Base PN | 位置数 | PDF页 | 最大T mm |
|---|---:|---:|---:|
| GCJ188R72A104KA01 | 4 | 7 | 0.90 |
| GRM188D72A105KE01 | 1 | 190 | 1.00 |
| GCM1555C1H330JA16 | 1 | 23 | 0.55 |
| GRM155R71A104KA01 | 18 | 171 | 0.55 |
| GRM155R71C104KA88 | 16 | 171 | 0.55 |
| GRM188R71A105KA61 | 8 | 190 | 0.90 |
| GRM188Z71A475ME15 | 4 | 191 | 0.95 |
| GRM188Z71A106KA73 | 9 | 191 | 1.00 |
| GRM188Z71A475KE15 | 1 | 191 | 0.95 |

## 3. 下一步与复现

本轮将所有名义1.10和1.00mm器件明确分为真实包高、交叉包编号或条件证据；对现有已核件仍有0.40mm名义误差预算，没有依据盲搬高件。优先将45个0.95mm未锁料根据所需电容/电压/负载有效容值、厂家工艺和真实最大T共同定料；不凭本轮审计替换CPU/DDR相关电容。后续再核其他低件、焊接后的样机最大高度、公差及电池绝缘片。

- [全460实际位号CSV](rear-height-audit.csv)，包含真实足印名/UUID、值、DNP、名义元数据、VRML包络、证据分类、来源页、计算高度和余量。未知留空。
- [汇总](summary.json) · [来源和逐PDF SHA](sources.json)。原厂七份下载PDF保存在独立私有项目检查点，公开仅来源链接、必要数值和SHA，不发布原PDF。
- `/usr/bin/python3 audit.py --board-dir .. --output /tmp/a41` 从现行A40板和原A40逐件审核生成相同CSV/JSON。若具有私有原PDF，另传 `--raw-dir <原PDF目录>` 可核SHA及料表行/文本包高；onsemi表为图形，视觉查看原PDF第5页；Nexperia源网页版图形没有下载原PDF可供哈希。默认运行不冒充重新读取原PDF。
- 保留A40[主板真实图](../A40-BATTERY-ISOLATION-PLACEMENT.md)、[原native DRC](../a40-native-drc.json)及[原机械验证](../a40-insulation-fit.json)。A41 **没有任何PCB、器件、网表、布线或机械修改，未投板、上电，不修改EPR电路，未宣布整机完成**。
