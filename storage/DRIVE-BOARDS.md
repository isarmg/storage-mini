# 两种盘板，共用同一主机

每种盘板成对更换，不在一层混插两个协议脚位。两种都是 NVMe/PCIe，但母座、供电和边带不同。BTB 的最终针脚表必须包含足够地针、REFCLK、PERST# 与所需控制、在位与板型识别。主板保持电源默认关闭，识别正确的盘板后才选择对应电源/复位时序。最终互换性不以连接器外观判定。

## A：M.2 2280

每层 5 块，四横一旋 90°，全部平放；0.8 mm 承载 PCB。裸盘可按 [SN850X 4/8 TB 的 3.88 mm](https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/product/internal-drives/wd-black-ssd/data-sheet-wd-black-sn850x-nvme-ssd.pdf#page=2)查验双面占位，[Amphenol MDT420M01001](https://www.amphenol-cs.com/product/mdt420m01001.html) 高 4.2 mm 为候选；以母座插合基准以及 PCB 下方净空决定实装 Z，而不是把 4.2 mm 加整个 SSD 厚度。每层给母座、盘体、承载板、固定及导热界面合计 6 mm，须实测配合。

## B：薄型 E1.S

[SNIA SFF-TA-1006](https://members.snia.org/document/dl/28553#page=13) 的薄型盘为约 111.49×31.5×5.9 mm。三盘/层是平面验证，不是完成的 6 mm 层高装配。盘体下再叠 0.8 mm PCB 便至少为 6.7 mm，未计导热垫/公差；两层都这样放会比当前内高多至少 1.4 mm。优先尝试母座板仅放盘端、与盘体错开投影，不在盘身下铺整块板；即使采用端部板，裸盘和 6 mm 高度之间名义也只有 0.1 mm。9.5 mm 市售规格两层仅盘体就比当前预算多 7 mm，不能混用。E1.S 用 1C 端子，12 V 原生给盘，另做插拔/在位与辅助供电，依据 [SNIA SFF-TA-1009](https://members.snia.org/document/dl/26837) 的对应版本。

## CPU 直连逻辑

主板优先 386H，Intel [公开分组](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html)列出各控制器拆分组合，包含两组 Gen4 各 4×x1 及两组可配 Gen5 x4 的控制器。盘位必须分别接独立根端口，不能用一条 PCIe x4 被动分五。主平台预留十个根端口；以压缩线束为优先时，每层可先规划 1×x4＋4×x1，合计 10 盘、16 条 lane，不用交换芯片；E1.S 版可复用每层其中三路，且可能降宽，须用实际盘确认向下协商。高速 FPC/微同轴、BTB、时钟方案和启动固件同样需在实际布线和弯折后做端到端验证。[CPU 原厂球位已核](../electrical/mainboard/ballout/README.md)，但 Intel 表 76 写 H484 最大 9 个设备。先验十盘同时枚举，再锁电气拓扑；机械仍保持每层 5 位。
