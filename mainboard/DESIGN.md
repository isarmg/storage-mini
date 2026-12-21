# 主板电路：SM104-M2-14

## 处理器与内存

U1：Core Ultra 9 386H FCBGA2540，50×25 mm。[Intel 公开规格](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html)能核包络与端口分组，不能用来推定 BGA 球位、供电电压/时序或给 DDR 网络命名。30 W 是稳定态设计目标，不以它代替瞬态/引导用的电源指标。CPU 核心、辅助电源、内存电源按正式平台资料和参考设计分域，去耦紧贴封装，电感及开关节点离 USB4 接收路径和 REFCLK 远离。

LPDDR5X：候选一颗 x64，由 4 个 x16 子通道组成，作为低容量样机配置方向，不把 96 GB 写成堆料目标。Panther Lake [coreboot 初始化代码](https://github.com/coreboot/coreboot/blob/main/src/soc/intel/pantherlake/meminit.c#L48-L66)公开了前四个子通道的半填充配置；不等于经测试的 386H 单料号引导实例。[Micron MT62F2G64D8EK-023 FAAT:C](https://in.micron.com/products/memory/lpddr-components/lpddr5x/part-catalog/part-detail/mt62f2g64d8ek-023-faat-c)为 16 GB x64 参考，14×14×1.1 mm；该料不放在原 USB‑C 外侧 9.9 mm 窄区，端口移走后使用原侧区做包络复算。球位/电源、DQS/DQ/CA 映射、SPD/固件支持和内存训练均为实板门槛。保留 SPI 固件、EC/时序、主板复位、晶振、测试点和恢复入口的接口分配，具体器件等待平台原理图。

## PCIe 端口分配

| 端口 | 386H 根端口来源（逻辑分组） | 下行宽度 |
|---|---|---|
| J01、J02 | Gen5 ×8 分 2×4 | 各 ×4 |
| J03、J04 | Gen5 ×4 分 2×2 | 各 ×2 |
| J05–J08 | 第一组 Gen4 ×4 分 4×1 | 各 ×1 |
| J09–J12 | 第二组 Gen4 ×4 分 4×1 | 各 ×1 |
| J13、J14 | 无；保留机械位置 | 不接数据，不装载为可用盘 |

**无 PCIe 交换芯片。** 386H 的公开分组最多 12 个独立根端口，不可能单凭走线把剩下的 lane 改成两个新的端口。当前在研主板与 14 个机械盘位分开计数，12 盘映射仍要固件和样机确认。若要求 14 个都直连，则必须找到符合体积/功率并提供至少 14 根端口的单适配平台；外挂 PCH 与交换芯片均不是本基线的替代写法。

数据对以 85 Ω 差分阻抗为目标，按实际层叠和板厂公差重算；保持连续回流平面、短支路、不越电源分割，过孔残桩、等长与连接器模型纳入端到端损耗。实际走线时按端点参考确定发端交流耦合，不重复串入。每个盘位留出 PERST#、CLKREQ# 与必要边带；REFCLK 优先共钟，候选 2×[Renesas 9DBL0853](https://www.renesas.com/en/products/9dbl0853) 需要核对输入振幅、抖动预算、L1SS 门控及输出端接。各盘确认 3.3 V 和时钟稳定后再释放 PERST#；失电时先拉复位并关闭对应供电。盘座 6.3 mm 是机械占位，不是已选料号。盘位验证不可跳过独立枚举、链路宽速读回、I/O 并发与 AER 错误测试。

## 直连 14 盘的平台检索

[AMD EPYC Embedded 3201 原厂规格](https://www.amd.com/content/dam/amd/en/documents/products/embedded/epyc/updated-3000-family-product-brief.pdf#page=4)为 30 W、32 条 Gen3。按 [congatec 原厂 SP4r2 拓扑图](https://www.congatec.com/fileadmin/user_upload/Documents/Manual/B7E3.pdf#page=30)，载板重做后可规划两组 8＋6 个独立 ×1，其中一组须设为 PCIe 而不是默认 Ethernet/SATA。模块默认布线不等同于 14 盘实测。其 DDR4、无 386H 的原生雷电、封装适配未通过，不能作为 104 mm 基线的直接替代。
