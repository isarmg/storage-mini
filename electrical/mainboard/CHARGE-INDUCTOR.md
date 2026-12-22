# BQ25756 U5 充电电感 L4：实际封装修正

## 设计边界
主机当前 8S 电池是未资格验证的候选。APR18650M1B 的单节额定 3.3 V / 1.2 Ah，推荐 1.5 A 及 3.6 V、厂商连续充电上限 4 A，充电环境 0–60°C；8S 对应 26.4 V / 31.68 Wh、28.8 V。4 A 不是本主机承诺或软件设定值。独立电池保护、温度以及载流 FPC 仍需验证。100 W 低 SOC 放电经独立 SYS_VIN 选路，并非经 U5 反向输出；本阶段预留禁用反向模式。48 V/5 A 输入只是 EPR 档位上限，不是可持续充电功率。

原 L4 XAL1030 系列只有 0.16–1.0 µH，不能满足 TI BQ25756 推荐 2.2–15 µH。TI EVM L1 是 Vishay IHLP6767GZER100M01（10 µH，约17mm级焊盘，默认250kHz/10A，不能直接移植其充电设定）。替换为 Bourns SRP1038AA-100M：10µH±20%，DCR 30mΩ 最大@25°C，典型 Irms 7.5 A（40°C 温升），典型 Isat 8.6 A（30%感量降低），本体最大11.3×10.3×4 mm，沿用同系列 lead-frame 原厂推荐焊盘 3.55×3.50mm、中心 X±4.475 mm。

## 解析筛选（理想连续导通，不是实物仿真）
名义 500kHz（FSW_SYNC 50kΩ，TI 数据表电气特性425–575kHz），该电感选型阶段尚未布线；后续见 [CHARGE-CONTROL](CHARGE-CONTROL.md)，先用 425kHz 与 L=8µH 做最差低频/容差筛选。降压纹波 ΔI=Vin·D·(1−D)/(fL)，D=Vbat/Vin。48V 输入、20–28.8V 内的峰值在 24V，名义2.4A p-p、低频低容差3.529A p-p；4A计算边界时峰5.765A，RMS4.128A；25°C 直流铜耗≤0.512W，不含AC损耗。进一步假设在此8µH上再降低30%，纹波5.042A、峰6.521A、RMS4.256A，铜耗≤0.543W。典型 Isat 不是全温保证，不能据此确认热和故障裕量。常用1.5A时会进入断续/PFM区，上述 CCM 公式不能预测实际电流波形。升压档受输入功率/5A上限约束，不能直接把4A当作全档可用电池充电电流。转换效率、CCM/DCM及四开关过渡、功率管的开关和电感AC损耗仍须模型/台架实测。

8mm 板层名义叠高 4mm 正面最大元件＋1.6mm PCB＋1.1mm 背面元件=6.7mm，余1.3mm，非实际装配公差。L4 相对原位置向 +Y 移动 1.05mm，避开 R216 铜面。实际 L4 PCB 中心 (32.71,102.00)mm（板中心75,75）。两端未赋网；该阶段 U5 采样和限流尚未连接；后续局部接网见 CHARGE-CONTROL。FET、软启动、热保护、母线及电压反馈仍未闭合。禁止生产。

本次最新状态：L4 两端已分别接入 CHG_SW1/CHG_SW2，功率铜线及四颗 MOSFET 原厂焊盘回读见 [CHARGE-POWER](CHARGE-POWER.md)。本段旧阶段未赋网描述仅供溯源；仍无完整栅驱或真实闭合功率电路。

## 原厂出处
- [BQ25756 Rev A, §7.2.1.2.4, FSW_SYNC and recommended component values](https://www.ti.com/lit/ds/symlink/bq25756.pdf)
- [BQ25756 EVM, p.6/15/23](https://www.ti.com/lit/ug/sluuct7d/sluuct7d.pdf)
- [Coilcraft XAL1030](https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xal/xal1030/)
- [Bourns SRP1038AA datasheet, p.1](https://www.bourns.com/docs/product-datasheets/srp1038aa.pdf)
- [Lithium Werks APR18650M1B](https://lithiumwerks.com/products/lithium-ion-18650-cells/).
