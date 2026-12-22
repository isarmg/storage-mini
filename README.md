# Storage Mini · SM128-L50

**main 唯一主机平台：128 × 128 × 50 mm，2 mm 外壁，电池底置，平放主板，双层可更换硬盘板。** 硬盘板是同一主机的两种选项，不是两套主机架构。旧的 [104 mm 主机](https://github.com/isarmg/storage-mini/tree/archive/104-main-before-128) 与 [E1.S 旧支系](https://github.com/isarmg/storage-mini/tree/archive/e1s-main-before-104) 仍在归档分支。

| 硬盘板 | 目前确定的配置 | 未完成 |
|---|---|---|
| M.2 | 2280，每层 4 横＋1 个在平面内旋转 90°，共 10 块；每层 12 V→3.3 V | 母座插合、TIM、6 mm 高度、实板高速验证 |
| E1.S | 5.9 mm 薄型，平面每层可排 3 块，共 6 个候选位置；各槽原生 12 V | **尚未验证能装进 6 mm 层高**，硬盘板需要端部连接器布局、料号与公差复核 |

- [128 mm 外壳 CAD](mechanical/enclosure/README.md) · [双方案与机械剖面图](mechanical/layout.png) · [机械尺寸](mechanical/README.md)
- [硬盘板与 CPU 直连](storage/DRIVE-BOARDS.md)
- [电池、12 V 和两类盘板](electrical/POWER.md) · [工程选型](BOM.csv)
- [验证方法](verification/README.md) · [配置](design.json)

PCIE 不用交换芯片，走高速排线，两端 BTB；12 V 经独立电源线，不让高速信号线束承载整机供电。外壳两只 USB-C 竖放，中心距 76 mm。此提交为可复算布局及真实局部电路布线，非完整已布线 PCB 或量产放行；尚无当前平台已验证的 Gerber/STEP 装配或实测数据。

本地复核：`python -m unittest discover -s verification -v`。重画图：`python mechanical/draw.py`（Pillow + Noto Sans CJK 字体）。

## 独立轮廓与制冷底座

- [Mac Enclosure Profiles](mac-enclosure-profiles/README.md) 是 Mac mini / Studio 的基准轮廓：原始输入、G4/七次 Bézier 源码和[发布版 CAD](mac-enclosure-profiles/releases/v2.0.0-beta.2/CONTENTS.md)。
- [Mac Studio 尺寸制冷底座](cooling-dock/README.md)：200 × 200 × 100 mm，包含 QX19 与 Aspen H28 试装 STEP、风道和计算记录。底座是独立项目，现行 128 mm 主机与冷板尚未联合验证。

## 96 GB 主板

[KiCad 摆件板、正反面及斜视图](electrical/mainboard/README.md)。**现选 AMD Ryzen AI 9 HX 470（FP8）**，96 GB LPDDR5X、10 个可换 NVMe＋1 个板载系统 NVMe、无 PCIe switch 的目标不变。[选型和资料核验](electrical/mainboard/HX470.md)。现有 KiCad 摆件仍是 386H 迁移基线，不是 HX470 成图；机械规格与已验证通用电源部分保留。

[系统接口、DP/USB-C 与供电功能原理图](electrical/interfaces/DESIGN.md) · [接口放行检查](electrical/interfaces/acceptance.csv)
