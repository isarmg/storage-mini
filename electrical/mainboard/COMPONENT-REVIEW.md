# 主板器件摆放复核 · HX470 P2

> [P5 复核](P5.md)试排 U1 的 FP8 几何阵列。禁装，TMP 编号不代表 AMD 引脚。
>
> [P4 复核](P4.md)试排 J7 电池座和 U8 线性重驱动器备选。U8 禁装，原 PS8835 缺球位图。
>
> [P3 复核](P3.md)又为 8 个位置补入候选封装，未定项仅余 U1、U8、J7。以下保留 P2 基线。

当前按 [P2 逐项复核](P2.md)和 [53 项变更表](P2-changes.csv)核对。原有 53 个占位已替换 42 个，11 个仍无焊盘。以下记录 P1 初始状态。

## P1 历史摆放

[完整坐标和封装类型](placement-review.csv)包含全部 423 个位置。带焊盘的候选件仍需核定料号、参数、引脚和电路。标为 `envelope only` 的 53 个位置无焊盘。

| 功能区 | 已落位 | 未决事项 |
|---|---|---|
| APU 与内存 | U1、U21–U24、U4、QP1–6 与 LP1–6，六相背面 30 个旁路位，内存背面共 32 个去耦位 | [HX470](HX470.md) 球位、SVI 与供电设计、四颗 24 GB 内存训练和扇出 |
| 启动和盘板 | U26、U31/U32、L8、U10/U11、J1/J2 和 J5/J6、U27–U30 | BGA 盘、连接器和保护器选型，PCIe 并发、阻抗、供电压降和复位时序 |
| 辅助电源 | U33–U37、L9–L13、U14/L6、U15/L7 | 电源树、电流、电感和输入输出电容定值，核对上电顺序 |
| 充电 | U5、QC1–4、L4 的局部铜面、门极、反馈与采样保留，C420–423 补充储能位置 | 参考[功率级](CHARGE-POWER.md)和[储能验证](CHARGE-CAPS.md)，补齐整机回路、热设计与保护 |
| 常供和互锁 | D1/D2、U38–U40、L14/L15，背面 U41–U47、Q42/Q43、U53/U54 及监测偏置 | [局部常供候选](AON-CONVERTER.md)已接网；[互锁候选](CHARGE-INTERLOCK-DESIGN.md)其余未接网，需验证默认关断、驱动电源泄放和失效模式 |
| EPR 和 12 V | QE1/QE2 采用 CSD19531Q5A 试排，U20/U25 和选路管保留，U9/L5 和 RS1、C424–427 已定位 | [QB1/QB2](BUCK12-POWER.md)仍为外形，输入保护、分流器、载流端子及电池侧联锁待定 |
| 接口和管理 | U8、U16–U18、U48–U51、U12/U13、U52、TP1–TP8 | 直焊 USB-C 高度和实际端子，ESD、PD、时钟和 EC 网络 |

## 新增封装依据

- U38 使用 KiCad DRC0010J，参照 [LM5165 第 46 页](https://www.ti.com/lit/ds/symlink/lm5165.pdf#page=46)。U40 使用 RGE0024H，参照 [TPS2663 第 53–54 页](https://www.ti.com/lit/ds/symlink/tps2663.pdf#page=53)。
- [生成脚本](supervision_lands.py)按 [LM5164 第 29–30 页](https://www.ti.com/lit/ds/symlink/lm5164.pdf#page=29)绘制 U39 的 DDA0008B，铜面和开窗分开。U42 采用 [TPS3430-Q1 第 37–38 页](https://www.ti.com/lit/ds/symlink/tps3430-q1.pdf#page=37)的 DRC0010R，11 号焊盘四个延伸片沿 Y 轴对称。U43 采用 [SN74LVC1G74 第 23 页](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf#page=23)的 DCU0008A。三款均为试排，散热过孔和钢网工艺尚未放行。
