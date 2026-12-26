# A26 · HX470 的 PCIe 独立根端口可行性审计（未放行）

本轮仅研究真实官方资料、公开参考固件**源码文本**与当前三块KiCad PCB对象。没有改动主板/盘板、CAD、原理图、网表、固件或器件，没有执行硬件。主板仍按用户要求只摆元件，0走线/0路由过孔/0铜区；不得投板、通电、烧录。

## 结论首先看端口，而不仅是lane

[AMD HX470 原厂产品页](https://www.amd.com/en/products/processors/laptop/ryzen/ai-400-series/amd-ryzen-ai-9-hx-470.html) 和[AMD Ryzen AI 400产品图册 p7](https://www.amd.com/content/dam/amd/en/documents/partner-hub/ryzen/ryzen-ai-400-series-product-deck.pdf#page=7) 明确 Gorgon Point、FP8、PCIe Gen4共16原生可用lane；没有给出具体可拆分的独立根端口矩阵或封装球位。对点到点直连（无交换机），每个独立NVMe设备需独立可用的PCIe链路/根端口。通道宽度、实际接口数、固件实例数是不同概念。未取得适用于精确HX470型号的正式FP8球图、PCIe root-port/分叉矩阵及OEM平台BIOS许可，不能从16 lane推16个x1。

原真实U26为Samsung PM971 KUS040202M-B000TMV试排，[Samsung PM971原厂规格](https://www.samsung.com/semiconductor/global.semi.static/Samsung_PM971_BGA_NVMe_SSD_product_biref_170201-0.pdf#page=2) 明确Gen3 x2。它不是原先概念上的x4系统盘；仍是一个端口，使用两条lane（以原生x2可用为条件）。

| 现目标/假设 | 最低lane | 最低独立外部根端口 | 判断 |
|---|---:|---:|---|
|12 M.2各x1 + PM971 x2|14|13|通道数量算术可容，无根端口资格|
|12 M.2各x1 +另选x4系统盘|16|13|同样13端口，lane无余量；非现有PM971|
|12 M.2各x1 + PM971 x2 +另一独立x1|15|14|若14端口目标含额外设备|
|14数据盘各x1 + PM971 x2|16|15|若14为数据盘目标；非现行12盘结构|

额外独立PCIe网卡/WLAN、时钟、边带、USB4 tunneling等用途不能随意混入这些通道或伪作新增根端口。算术有余并不能证明lane映射/BIOS同时可落地。不能把Gen4 x1的物理宽度或Gen3 x2跨版本速度当作实际端口配置。

## 新证据一：公开 AMD 参考固件实际定义

从公开[coreboot 固定Git提交 8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210](https://github.com/coreboot/coreboot/tree/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210) 读取 Strix/Krackan2e Birman Plus平台（26.12时源码称Glinda，后更名Strix；并非2026 Gorgon Point HX470专用固件）。原厂AMD同一参考板族仅用于发现真实分叉例子，不把开源代码编译/烧录到用户主机。源文本和原始Git blob/SHA：
 
| 源文件、位置 | Git blob | SHA256 |
|---|---|---|
|[strix/chipset.cb](https://github.com/coreboot/coreboot/blob/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210/src/soc/amd/strix/chipset.cb#L11-L31)|648a7abe6ea77fe7f6bebc57e9ef1d8cf2645e20|6b50eaa18d75ba71ea8c3186a494a34a578a517bafcdeeeee73e3e566209e305|
|[birman_plus/port_descriptors_strix.c](https://github.com/coreboot/coreboot/blob/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210/src/mainboard/amd/birman_plus/port_descriptors_strix.c#L9-L105)|bba9dd8d9ee4958a60debd44ea496d5391f5e67a|853938f09407f5e39e5c4170c1ec9703ea050ae86e21d964153360e8e35646f5|
|[birman_plus/Kconfig](https://github.com/coreboot/coreboot/blob/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210/src/mainboard/amd/birman_plus/Kconfig)|1115449044bfa430009e9e3c5a52ee176041e4ec|bc1e7503e75e0a3a3aa800aca8b27b0bcc82fa5627567da181c6d30fca958be4|
|[birman/port_descriptors_strix.c](https://github.com/coreboot/coreboot/blob/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210/src/mainboard/amd/birman/port_descriptors_strix.c)|7420bd29fdefeac602eba1f161230c9bb04a0cb3|99fef59bae6e001bcbf0a2c4a65c1e31e7860533d7f90d57371b709770bbcaab|

在该固定Strix源码中，chipset.cb顶层domain0列出 **12个**外部GPP别名（02.1–02.6及03.1–03.6），01.1/01.2是独立USB4 bridge，08.x是内部GPU/USB/NPU等桥，不作为直接布线给SSD的外部根端口额外名额。该文件首行仍有TODO，别名均缺省off；别名个数不等于所有可同时启用个数，也不是正式硅片限制。相应[pci_devs.h](https://github.com/coreboot/coreboot/blob/8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210/src/soc/amd/strix/include/soc/pci_devs.h)同样有TODO，局部定义不完整；不能据此再压缩硬件端口上限。

Birman Plus 的实际参考源码定义以下可配置候选；lane号是该参考代码的 **logical lane**，不是HX470球号，不是连续0..15物理表：

| 参考用途 | logical lane | device.function | 条件 |
|---|---|---|---|
|MXM/Eval|0..7 或0..3|03.1|启用Eval；SSD1启用时缩x4|
|SSD1|4..7|03.2|独立x4，与之前x8占用冲突|
|SSD0|16..19|02.1|缺省存在，x4|
|WLAN|15 或14..15|02.3|x2时占SD取代|
|WWAN|12 或12..13|02.5|x2时占GbE取代|
|GbE|13|02.4|仅选择x1 WWAN/GbE时|
|SD|14|02.2|仅选择x1 WLAN/SD时|

真实Kconfig明确SSD1启用使x8槽变x4，两个独立选择分别限制WWAN x2/GbE及WLAN x2/SD并存。[离线解析和36种组合遍历](audit_reference.py)直接验证三个原Git blob，解析原宏的logical lane、device/function与clock request，按原Kconfig两布尔和两3项选择枚举。禁重叠lane和device/function；[结果](reference-screen.json)最大**源码描述**16 lane和7个同时候选端口（3个x4、4个x1）。不是BIOS实机运行验证。原代码还对Krackan2e另有限制，不能混用；本解析特意只做Strix分支。Birman非Plus旧代码前三端点另有TODO，也不能借其 x1 x1 x2 描述断言完整商业拓扑。

**判断：** 若HX470恰好沿用该相关平台12别名上限，13/14/15独立根端口目标将无法表示；但没有证据证明HX470确切外部根端口硬上限=12，亦不能把该参考板7个描述端口当作其最大硬件支持。新证据足以拒绝从16 lane直接推16个x1、且提示应在完成其它高速工作之前先核根端口矩阵。没有取得能证明12盘直连的正式资料。

## 新证据二：同一CPU商业机的厂商公开实例

[MINISFORUM AI X1 Pro-470](https://global.minisforum.com/products/minisforum-ai-x1-pro-470-mini-pc) 产品说明明确两组PCIe4 x4 M.2加一组PCIe4 x1 M.2；[同厂实际接口说明](https://global.minisforum.com/blogs/blog/deg2-egpu-setup) 明确其独立后部64Gbps OCuLink不占三个M.2槽。这是**确切HX470机型**的接口支持证据，而非厂商公开根端口表。按接口标称宽度2×4+1+4=13 lane接口预算，三个SSD槽和该OCuLink可同装；不能凭商品宣传证明内部没有交换结构，也无该机实际桥枚举、分叉BIOS设置或针脚。本机三个SSD槽有x1实例，并不支持跨推12个x1。此资料可用于后续与AMD正式设计指南核对，不作为重排PCB批准。

## 新证据三：当前主板至四盘板端点实证

从正式Storage Mini commit c35f7a2412018b8e3bb966c4e801e53746cf245e 实际提取原生文件；先对GitHub原生S表达式逐块解析，再由KiCad pcbnew 10.0.8读回核对。下表仅设计阶段真实状态（主板去走线/仅摆件是用户明确要求，不是已经完成的主板故障）。[脚本](audit_native.py) · [完整结果](native-endpoints.json)。

| 板 | 元件/焊盘 | 已赋网焊盘/网 | 轨/孔/区 |
|---|---:|---:|---:|
|现行主机|675 / 6003|519 / 98|0 / 0 / 0|
|现行M.2单层|83 / 911|312 / 74|555 / 187 / 3|
|历史E1.S A1|18 / 181|124 / 49|100 / 29 / 1|

主机FP8试排 U1 1270焊盘全部无网，U26 291全部无网；三组120针 BTB J1/J8/J2 每组120实际pad均无网，未定义任何一条数据lane、参考时钟、复位、时钟请求或边带到CPU的实际连接。U10/U11原参考时钟缓冲器各58个pad，其中17/21赋网主要为电源/地与部分偏置控制，不是BTB时钟通路。J5/J6/J9 向三盘板12V支路各保留实际电力网，不能因此推断高速映射或额定成立。现主板不增走线、未赋网设计保留。

盘板[现行原文档](../../storage/pcb/README.md) 为每层三位置J10/J12/J13择一装（对应三层数据位置），不是单层三组BTB同时连接或重复增加端口，均120针全部无网且DNP。J1–4为真实M.2座，每座71对象 / 32赋网。下列每盘九个网名实际**唯一**端点是该SSD座的一只pad；对于每一网，实际轨、路由孔和铜区均为0。其它已连接原局部3.3V/12V电路保持不变。

| 每盘逻辑网后缀（前缀 S1/S2/S3/S4） | 实际座pad |
|---|---:|
|PER0_N / P|41 / 43|
|PET0_N / P|47 / 49|
|REFCLK_N / P|53 / 55|
|PERST#|50|
|CLKREQ#|52|
|PEWAKE#|54|

原[BTB30真实名义机械配合清单](../../mechanical/fpc/btb30-stack-fit.json)（Git blob c61082e231d4122d730cb9a610e4e7db68dbc58b）实际给出对应关系：层1 主板J1→盘板J10/FPC 17.212389mm、层2 J8→J12/23.212389mm、层3 J2→J13/29.212389mm。各36单点网分别按L1/L2/L3命名空间列全108实例于实际审计JSON；只是物理位置对应，不是针脚连接或FPC信号质量证明。

原有逻辑命名不代表经过原厂M.2完整针表签核或主机侧TX/RX交接、时钟拓扑和控制接口已定。单层四盘共36个单点信号网，三个相同层就是12个未形成的高速链路、108个需要真实桥接的单点信号实例（不是108根端口）。四条数据导体对应每盘一个x1双向链路；另有2参考时钟导体/3边带。软件/控制边带、公共时钟策略与回流设计皆待真实验证。真实盘板555段/187孔/3区局部电气不应被误解为完整SSD高速通路；单点网的DRC可为零不等于BTB已通。历史E1.S A1是三座（不是12盘现行M.2），其J10仅机械且0 pad，保留历史未改。

## 实际下一关（阻塞，非走线实施）

1. 先取得合法适用于精确100-000001936 FP8 HX470的正式root-port/分叉模式矩阵（每种同时可启用的dev/function、宽度与物理lane分组、固件平台限制）、封装球图和平台硬件/BIOS许可。若只能证实≤12外部可用根端口，则12数据+独立系统盘13端口不能无交换机成立，应由用户决定数据盘数量或CPU平台目标。不能自行增PCIe交换机、改CPU/系统盘或硬盘数量。
2. 只有实际支持该组合后才可规划真实原厂针表、TX/RX方向、时钟源/路由许可、RESET/CLKREQ/WAKE、AC耦合归属、地回流/FPC连接及整条高速通道。120pin足以放若干物理候选不等于能枚举多个独立PCIe端点。
3. 当前用户指令仍是主机仅布局，所有这里的端点、源代码和预算仅只读报告，等待原厂证据；不更改走线、网表、BIOS或装机。

## 复算

在本项目正式树（或从正式基线导出的三块原生文件）执行：
`/usr/bin/python3 electrical/pcie-topology-a26/audit_native.py`
可用 `--host --m2 --e1s --stack-fit` 明确原PCB及原BTB30机械清单路径，输出中同时保留每份文件Git blob SHA1及SHA256。若后续A41仅改变高度/摆放，可指定本轮原文件避免SHA差异。参考固件请另在公开coreboot仓库锁定上述Git版本，传三个实际源码，不把其固件引入本项目：
`/usr/bin/python3 electrical/pcie-topology-a26/audit_reference.py --chipset <coreboot>/src/soc/amd/strix/chipset.cb --descriptors <coreboot>/src/mainboard/amd/birman_plus/port_descriptors_strix.c --kconfig <coreboot>/src/mainboard/amd/birman_plus/Kconfig`
