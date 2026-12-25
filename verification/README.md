# 验证状态

A37只摆件。[覆盖审计与验证](../electrical/mainboard/A37-USB-EC-PLACEMENT.md)：653封装/5959焊盘，旧649件完整保留，0段/布线孔/区、DRC 0违规/415预期未连，4新候选STEP零相交。未验证USB4性能、EPR电气安全，禁止上电投板。

A36历史仅摆件。[完整EPR审计及验证](../electrical/mainboard/A36-EPR-PLACEMENT.md)：649封装/5951焊盘、原636件完整保留，0段/布线孔/区，DRC 0违规/415预期未连，STEP新候选零相交。禁止上电、投板。

A35历史仅摆件。 [历史主板验证](../electrical/mainboard/A35-SIDEBAND-PLACEMENT.md)：636件（旧592件及所有旧原生块保持），5925焊盘/原98网519赋网焊盘，0段/孔/区；`electrical/mainboard/verify.py` 当前校验0物理违规，415未连是清线后既有预期。A34之前的连铜及热结果仅历史。

A34主板按用户要求全清线、只布局。 [当前布局验收](../electrical/mainboard/A34-UNROUTED-LAYOUT.md)：当前 `electrical/mainboard/verify.py` 核验实际板0线段/0布线孔/0填铜区、保留旧物理焊盘与网络、几何/DRC。历史电路连通验证仅追溯；A34的415未连是预期，不能用过去连通通过结果证明当前电气。

`python -m unittest discover -s verification -v` 复算两类盘位的平面非重叠与圆角净空、电池占位、Z 高度、USB-C 坐标、供电算例和交付文件。E1.S 高度冲突作为显式验收门槛；测试通过不是实装通过。

发布下一阶段前：测量真盘、卡座插拔、板厚及 SSD 两面实物温度、压垫、上盖热路径；保护板/充电/逐节电压、熔断/短路、热传播、带载拔插和电池供电降额；测两套硬盘板的识别防错配置、逐盘启动和 SSD 电源波形；逐端口读回 PCIe 速率、宽度、错误和同时 I/O；FPC/BTB 过完整信号完整性与装配。未提交 KiCad 生产稿、Fabrication 输出或实测数据。

A25盘板真实DRC和电源网回归：[A25电源](../storage/pcb/M2-A25-POWER.md)。静态模型不是电气放行，动态及热实测仍为明确门槛。

A26主板三路供电：[实际局部PCB、原理图、DRC、源重建和名义功率通道](../electrical/mainboard/A26-HOST12.md)。仍无完整主板供电、EC许可、真实线束装配或电气放行。

A27主级局部：[真实DNP PCB、原对象与Kelvin回归、实际BTB30装配净空和保守分时模型](../electrical/mainboard/A27-MASTER12.md)。硬件不放行，EC逻辑单测不等于真实控制器连接。
