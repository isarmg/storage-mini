# Storage Mini 整板摆件核对
状态：无布线机械及焊盘核对版。总计 101 个位置，其中 80 个有焊盘；21 个不带焊盘。物理封装与电气选型分别验收。

| 分区 | 已摆与依据 | 冻结前缺什么 |
|---|---|---|
| CPU | 386H 居板中，外形按 Intel 50 × 25 mm | 对应 FCBGA2540 工作簿、准确贴装高度、供电域、时序和 BIOS 平台包；另按新位置复核冷板安装 |
| 96 GB LPDDR5X | 下方四颗，横向 16 mm 中距；[Micron 目录](https://www.micron.com/products/memory/lpddr-components/lpddr5/part-catalog)的 MT62F6G32D8DV-020D:B 192 Gb ×32 为可继续核验的料号 | 正式封装球图、ODP 排列、Intel MRC 支持；现有包络并非该颗粒的精确外形 |
| 板控和闪存 | MEC1723N-B0-I/SZ 按 [DS00003583F 表 2-1 和 §2.6.2](https://ww1.microchip.com/downloads/aemDocuments/documents/CPG/ProductDocuments/DataSheets/MEC172x-Data-Sheet-DS00003583F.pdf#page=63)的 144 个球标和 [AN3759 图 1-5](https://ww1.microchip.com/downloads/en/Appnotes/AN3759-Application-Note-DS00003759A.pdf#page=8)的 Ø0.25/0.35 mm 铜/阻焊，间距 0.65 mm；有 9 个去耦位置及 EC/主机 SPI 闪存候选 | eSPI 电压、上电域和烧录、主机 SPI 料号与 BIOS 容量；补晶振及负载、看门狗/复位与完整原理图。没有组装可启动的 EC/BIOS |
| PCIe 参考时钟 | [CDCDB800RSLR](https://www.ti.com/lit/ds/symlink/cdcdb800.pdf#page=32) RSL0048G 实际 48 脚与中心第 49 焊盘，及 6 个旁路位置 | 原始 REFCLK 来源、六路引脚映射、模式与端接、SSC/抖动；没有 100 MHz 独立时钟源被默认为已落实 |
| 48 V 输入 | PD 控制和保护、PD 配置 EEPROM、电子熔丝与防反灌分图位置 | EPR 接座和固件、48 V 隔离开关热预算及故障验证 |
| 4S2P 电池充电/助供 | BQ25756、[PMP41115](https://www.ti.com/tool/PMP41115)的四只 [SiR880BDP](https://www.vishay.com/docs/63031/sir880bdp.pdf) 与两只 WSL25125L000FEA 候选，电感与电池线束占位 | 原参考设计非本机 4S2P；须按电芯实件重算限压、限流、热和分流，核电感高度/封装、充放互锁和助供；电池保护板是独立设计 |
| 48→20 V 与 20→12 V | 两组 LM5148 与各自的两只示例 MOSFET 落位，旁置磁件空间，12 V 区面向六盘 | [LM5148](https://www.ti.com/product/LM5148)是控制器，不是本机额定工作证据；SYS 225 W 策略与 12 V 150 W 满载均需重新计算过冲、温升、磁件、电容阵列、限流和补偿；没有移植参考方案的额定功率 |
| 常供与 CPU/内存 VRM | TPSM365R6 及 CPU／内存电源区空间；当前不把 20 V 母线直接接芯片 | 矩阵供电域、芯片静态与瞬态需求、精确磁件及 CPU/内存稳压器料号 |
| 六路 E1.S | 六盘位置和保护芯片保留；仅 L1 有已复核的电源保护/复位分图 | 其余五盘原理图、上排板加软排线的物理映射、下排直焊座的最终料号/卡高。Hirose BK35 机械和基本速率有官方目录，整条软板通道未验证；不把钢壳固定脚、屏蔽和信号脚靠猜测写入 PCB |
| 双后置 USB‑C | 壳孔中心距 76.2 mm、竖装包络保留 | 装板中心高度与壳孔一致、左 USB4、右 48 V EPR 的实件；保持端口和壳体原设计，不用不合高的料号占焊盘 |

复核以 PCB 文件为准；当前无网名、无走线、无过孔、无覆铜。不以此版送制板、装配验证或通电。
