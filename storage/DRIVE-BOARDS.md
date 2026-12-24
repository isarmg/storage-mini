# 两种盘板，共用同一主机

[KiCad 盘板与检查结果](pcb/README.md) · [四槽 M.2 A6](pcb/SM128-M2.kicad_pcb) · [三槽 E1.S A1](pcb/SM128-E1S.kicad_pcb)。已画候选母座、开槽和局部电源铜线。[M.2 A2](../mechanical/fpc/README.md)实际左角双柔板局部出口与80位置焊盘，旧前后2mm外侧热桥已被A6右侧铜桥替代；整条柔板、均热板专用开口及电气待定。M.2 固定脚边距和 E1.S 装配冲突尚未解决，禁止投板。

A6 M.2 三块同型更换，E1.S旧双层方案另作配置，不在一层混插两个协议脚位。两种都是 NVMe/PCIe，但母座、供电和边带不同。BTB 的最终针脚表必须包含足够地针、REFCLK、PERST# 与所需控制、在位与板型识别。主板保持电源默认关闭，识别正确的盘板后才选择对应电源/复位时序。最终互换性不以连接器外观判定。

## A：M.2 2280

每层4块，全部横着平放，三层共12块；97×122×0.8 mm 承载 PCB，右侧铜桥独立。裸盘可按 [SN850X 4/8 TB 的 3.88 mm](https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/product/internal-drives/wd-black-ssd/data-sheet-wd-black-sn850x-nvme-ssd.pdf#page=2)查验双面占位，[Amphenol MDT420M01001](https://www.amphenol-cs.com/product/mdt420m01001.html) 高 4.2 mm 为候选；以母座插合基准以及 PCB 下方净空决定实装 Z，而不是把 4.2 mm 加整个 SSD 厚度。每层给母座、盘体、承载板、固定及导热界面合计4 mm，须实测配合。

## B：薄型 E1.S

[A1 装配与端板细节](pcb/E1S-fit.png)。128 mm 外壳不变，盘距 32 mm，三个母座错位，两处座间伸出测压支臂。中槽已进入内壁，外两盘左端仍有干涉，夹板座尚未满足层高。

[SNIA SFF-TA-1006](https://members.snia.org/document/dl/28553#page=13) 的薄型盘为约 111.49×31.5×5.9 mm。三盘/层是平面验证，不是完成的 6 mm 层高装配。盘体下再叠 0.8 mm PCB 便至少为 6.7 mm，未计导热垫/公差；两层都这样放会比当前内高多至少 1.4 mm。优先尝试母座板仅放盘端、与盘体错开投影，不在盘身下铺整块板；即使采用端部板，裸盘和 6 mm 高度之间名义也只有 0.1 mm。9.5 mm 市售规格两层仅盘体就比当前预算多 7 mm，不能混用。E1.S 用 1C 端子，12 V 原生给盘，另做插拔/在位与辅助供电，依据 [SNIA SFF-TA-1009](https://members.snia.org/document/dl/26837) 的对应版本。

## CPU 直连逻辑

主板已选 AMD Ryzen AI 9 HX 470（16 条 Gen4），见 [平台资料](../electrical/mainboard/HX470.md)。12 个可换盘位和 U26 板载 NVMe 共要求13个独立CPU根端口，无交换芯片。目标按三层各4×Gen4 x1、系统盘 x4（共16 lane）；x2 亦可评估但不预判实际拆分或启动支持。第三组主板BTB位置、三层柔板端口映射和同时枚举均未核实。旧 Intel 386H 的 Gen5 x4 组合不作为现行要求，旧逻辑网表/FPC、时钟、复位与带宽均须逐项重审，不用被动分线替代根端口。E1.S 盘板复用其中三路，需验证盘的 x1 协商及机械高度。
