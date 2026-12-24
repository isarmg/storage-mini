# AON 电源监控、施密特输入和 ARM 锁存：局部真实布线

后续 [CHARGE-CE.md](CHARGE-CE.md) 已实际布线CE本地偏置；本页记录此前锁存基线，许可/地参考及独立输入隔离未完成。

2026-12-24，基线 6d824c455651feb8e1434bbc972d72077ab58a20。**仅独立常供电域的局部监督／锁存逻辑已接实际铜。禁止制板、接入电芯或上电。U5.7 CE、Q42、R310/R311、独立输入隔离、BMS、DRV_SUP、独立看门狗及许可组合仍未接网。** 本次没有把浮置的 AON_GND 与 CHG_PGND 随意并接或把 ARM 输出当成安全充电许可。

## 原厂资料和实际器件

- TI [TPS3808G33DRVR](https://www.ti.com/product/TPS3808/part-details/TPS3808G33DRVR) / [SBVS050N Rev.N](https://www.ti.com/lit/ds/symlink/tps3808.pdf)，原 PDF SHA256 `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83`。原 P1 SOT-23 DBV0006A 最大 1.45 mm 超出背面 1.25 mm 限值，改选 2×2 mm、0.8 mm 最大高的 DRV 商用品（不是 Q1 型号）。Table 5-1 WSON 实际 1=VDD、2=SENSE、3=CT、4=MR、5=GND、6=RESET、7=EP；采用原厂 DRV0006A 铜面 6×0.45×0.30 mm，中心列距1.95、纵向0.65；EP1.00×1.60，独立浆料两窗1×0.70、中心±0.45，覆盖87.5%。不使用原图可选0.2 mm热孔（当前工艺最小0.3）；低功耗EP已真实短连脚5。
- TI [SN74LVC2G17DCKR](https://www.ti.com/product/SN74LVC2G17/part-details/SN74LVC2G17DCKR) / [SCES381O Rev.O](https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf)，SHA256 `84c73b7b93df5604133b04189d2e1a88b27508630be10daea51508ae2d438cc5`。双非反相施密特，Fig4-1、Table4-1 名称/编号和功能图一致（新版表的 2A/GND 描述文字互换，采用图形、名称及编号）；1=1A、2=GND、3=2A、4=2Y、5=VCC、6=1Y。DCK0006A 最大高1.1，原厂铜面6×0.90×0.40、列距2.2、纵向0.65。加入两个施密特通道的原因：10k 上拉 RESET 的 RC 边沿不能直接保证后级 LVC1G74 输入10 ns/V规格；独立通道也整形将来的ARM。
- TI [SN74LVC1G74DCUR](https://www.ti.com/product/SN74LVC1G74) / [SCES794G Rev.G](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf)，SHA256 `e46a5a867fec742290000dca5ed3b291535f3c4418ef2ae267acc4ab51b26d8a`。已保留原厂 DCU0008A land，1 CLK、2 D、3 /Q、4 GND、5 Q、6 /CLR、7 /PRE、8 VCC。
- C400/C402/C453 [Murata GRM155R71C104KA88D](https://www.murata.com/en-global/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=GRM155R71C104KA88%23)，100nF 16V X7R 0402 0.55mm候选，R312/R313/R454 为10kΩ 0402 1% 候选，具体电阻订货后缀及电容实效容量待生产审核。供电/回流已靠各自器件配置实际旁路，不以 nominal C 代替实测负荷边沿及电源完整性；局部路由长度与环路仍需进一步优化和测试。

## 实际网络

| 网 | 此次新增真实焊盘 |
|--|--|
| AON_3V3 | U41.1/.2、U43.2/.7/.8、U55.5、C400.2、C402.1、C453.1、R313.1 |
| AON_GND | U41.5/.7、U43.4、U55.2、C400.1、C402.2、C453.2、R312.2、R454.2 |
| AON_PGOOD | U41.4 |
| AON_RESET_RAW | U41.6、R313.2、U55.1 |
| AON_RESET_N | U55.6、U43.6 |
| AON_ARM_REQ | R312.1、U55.3 |
| AON_ARM_CLK | U55.4、U43.1 |
| AON_ARMED | U43.5、R454.1 |

U41.3 CT 悬空是原厂固定延时配置；U43.3 仅为互补输出未用。D=1、/PRE=1；/CLR 被施密特整形的低有效 RESET 钳位。只要监督器使 RESET 保持低，ARM 信号高低均不能置位；当 RESET 释放，须新有效上升沿，已持高的ARM不会在故障恢复后自动使 Q=1。R312 将未驱动的请求拉低，R454 将未驱动的输出拉低。两端均只是局部网络，未接 EC 或实际功率使能。未来仅在 PD、BMS、独立温度、看门狗、DRV窗口及硬件输入切断全部确认后，才能把此状态送给多输入许可组合逻辑；需要另有故障清锁存，**此处不构成完整互锁。**

### 参数审查（理论筛查，不是硬件仿真）
- TPS3808G33 的3.07V下降阈值按±1.5%是 3.024–3.116V。加固定版最大2.5%滞回，保守最大释放约3.194V；CT开路原厂12–28ms，典型20ms。AON欠压无法维持3.194V时不应允许ARM；将来在输出纹波和最低输入下需测真实极限。MR低阈值0.3VDD，LM5165 PGOOD为开漏（LM5165 §7.3.8），已有10k上拉，原厂RPGOOD max200Ω于表6.5规定条件；连TPS3808内部MR上拉70k最小，名义3.3V下最坏静态估算约0.073V，非实际时序证明。
- RESET开漏10k上拉在3.3V最大约0.33mA，符合TPS3808低电平1mA条件。LVC2G17在VCC=3V的负向阈值最小0.8V、高向最大2.0V，逻辑筛查有余量；本地电压扫描与更低棕断仍待实测。LVC1G74 3.3V±0.3V的输入边沿限制10ns/V；施密特输入可慢变、输出仍需核真实负载及走线的上升/下降时间、恢复时间、振铃和抗扰。
- 3.3V及10k拉低/上拉每支约0.33mA，单支耗1.09mW；不把静态偏置推定为整个AON 150mA额定。LVC Ioff 只保证 VCC=0 的部分掉电条件，不保证0–1.65V的棕断逻辑；TPS3808电源未达到有效范围时 RESET 也不是保证状态。因此必须保留独立硬件隔离及BMS保护，不以软件/逻辑上拉取代。
- CE pin7 为低有效且不能悬空，**当前仍未接**（原 CHG_TS 相邻扇出密集，须后来统一局部重新布置；且 AON_GND 至 CHG_PGND 尚未定义安全单点共同参考）。不可仅把AON_3V3拉到CE就声称默认安全，无AON电源时仍需硬件隔离，独立DRV及BMS必须能失效关断。

## 真实 PCB 证据

`interlock_latch.py`与`latch-routes.json`是本功能组真实网表及冻结布线路径；生成入口`place.py`，`verify.py`核整板及新网，`verify_latch_revision.py BASE_PCB`独立复核真实旧板。一共433器件、5211焊盘对象、621铜对象；新增93段0.20mm线、14个0.55/0.30mm穿孔。原514铜对象全部精确保留，旧PGND/GND两覆铜、129个板框对象完全不变；AON地保留轮廓、经重填214.041→203.589mm²。新增14孔全与任意正背面焊盘包络不重叠，最小名义净0.075mm，仍需加工厂确认焊膜、间距、层叠、EMI与绝缘要求。实际KiCad DRC=0违规、0已赋网未连接，整板verify通过；几何不是电气安全验收。背面和正面名义净空分别0.25/0.90mm没有变小。实际图在 renders/；新地网回流/信号配对也尚需完整电源完整性复核。

独立比较 [latch-revision-validation.json](latch-revision-validation.json)。全部未改 USB-C P7 STEP、E1.S/M2盘板、机械和制冷底座。
