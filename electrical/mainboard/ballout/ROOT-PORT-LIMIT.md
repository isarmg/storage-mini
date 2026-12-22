# SM128-L50：386H PCIe 根端口预算复核

核验日期：2026-12-22。未改变主板、机械盘口或 CPU；不引入 PCIe 交换芯片。

## 原厂依据

- [Intel 872188 Rev.002，2026 年 5 月，§1.10.2 H484 / 图 4，第 30 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=30)：最多 20 条 PCIe lane；关闭 GbE 时同时最多启用 9 个根端口，开启 GbE 时为 8 个。实际下载 PDF SHA-256 `eba0afaa427100244877b0242ec33f284d45fbb4a526d9d21d3b89aaa09d6166`。
- [同资料表 76，第 182 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=182)明确列 H484 9 个设备、20 条 lane，并注明启用 GbE 耗一个设备名额。表与前述文字相互印证。[图 21，第 184 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=184)列出各控制器拆分与根端口编号，不能据此跨组超出全局上限。
- [Intel 最新公开规格更新 869992-010，2026 年 12 月](https://cdrdv2-public.intel.com/869992/869992_010.pdf)（[官方目录](https://www.intel.com/content/www/us/en/content-details/869992/intel-core-ultra-series-3-and-intel-arc-g3-processors-specification-update.html)实际链接为 010）已检查修订历史、勘误与规格说明，未发现放宽 H484 根端口上限的修订。PDF SHA-256 `3acc3a0f03a8aa83910ef164fc70d9f01cc1444f6a931d5629f57d9945286e0b`。该文档图 2 有 H484 封装顶部标识参考，但不是焊盘制造图。
- [Intel 公开 Panther Lake FSP IoT 头文件](https://github.com/intel/FSP/blob/34c82aefe8486aa60b7fa0fb892430db77b95099/PantherLakeFspBinPkg/IoT/PantherLake/Include/FspmUpd.h) 定义 `PcieRpEnableMask`（偏移 0x05FC，32 位）。按位设置端口状态的字段长度不代表物理实现、SKU 可用端口或其同时启用数量，也没有足够证据认定它能绕过上限。不是 386H 本项目实际 BIOS 配置或硬件枚举记录。

## 端口预算（有关 PCIe 其它端点均为零的理论上限）

| 配置 | 关闭 GbE | 开启 GbE |
|---|---:|---:|
| 仅可换盘 | 9 | 8 |
| 可换盘 + 1 个板载 NVMe 系统盘 | 8 + 1 | 7 + 1 |
| 10 个可换盘 + 板载 NVMe | 需要 11，超过 2 | 需要 11，超过 3 |

每增加一个其它独立 PCIe 端点，还要占一个根端口。PCIe 设备在每条独立链路下分别枚举；不能直接把两个 NVMe 并接在一个端口。

在不改 5+5 机械盘口的情况下，可讨论 **4+4 可换盘 + U26** 的电气方案：A/B 各以四路 x1 模式预选 3 路启用，C 预选一个 x4，D 预选两个 x4（其中一组用于 BGA x2 端点，协商宽度、连接和固件均待核）。这样计数为 3+3+1+2=9；两个 SSD 层各为 3×Gen4 x1 + 1×Gen5 x4。此为待确认候选，不代表固件已经启用或上述连接已经布线。若坚持 10 个可换盘与板载系统盘同时直连，另找有至少 11 个可同时启用的根端口的平台；不靠交换芯片，不将 USB4 隧道端口算作物理直连。

放行前核对精确 386H 的板级固件配置、BDF、独立总线拓扑、同时连接并枚举所有盘、实际链路宽度/速率，验证冷启动、重启与睡眠恢复。没有实机或原厂允许的精确固件测试记录，不能宣称候选配置已通过。
