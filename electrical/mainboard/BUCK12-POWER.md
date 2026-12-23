# U9 通用 12 V 功率级：原厂器件与机械/电气门槛

HX470 平台目标不变；本页仅处理与 CPU 无关的储存盘 12 V 输入级。下文记录历史选型门槛。[P2](P2.md) 已为 QB1/QB2 试排 488AA 封装并调整周边位置，仍未接网或验证栅压，不可投板。设计预算取两层 M.2 共 10×7 W、盘板降压 92% 假设，即来自 12 V 的 6.34 A；8 A 是 TI 参考负载点而非本机整机满载。48 V×5 A 是外部合同输入上限，不是 12 V 支路负荷，也不宣称 100 W 电池可同时承担满盘和全部 CPU 负载。

## 频率和电感

- R217 已在真实 KiCad 连接 RT 到局部 AGND，54.9 kΩ ±1%，名义 396.3 kHz。按 [TI LM5149 §8.3.5](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=18)，f(kHz)=1e6/(53+45R(kΩ))。TI [12 V 参考 EVM](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=16) 为 400 kHz、8 A、6.8 µH，参考电感高 5.2 mm；本机仍需根据磁件、限流和环路调整。
- 原 L5 的 [Coilcraft XAL1030](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal1030/) 系列仅 0.16–1.0 µH，不能拿它当 6.8 µH 或按原 10.5×10.5 假定外形。以 48 V、12 V、396.3 kHz、1 µH 计算理想峰峰纹波约 22.7 A，远高于本支路预算。因此替换真实焊盘候选，而非保留错误料名。
- [Bourns SRP1038AA-4R7M 数据手册 p.1](https://www.bourns.com/docs/product-datasheets/srp1038aa.pdf#page=1) ：4.7 µH ±20%，DCR 最大 19 mΩ（25 ℃），典型 Isat15.2 A（降感30%）、Irms8.8 A（温升40 ℃），额定75 V。11.0±0.3 ×10.0±0.3 ×3.8±0.2 mm。在 48→12 V / 396.3 kHz，理想 CCM 纹波 4.83 A，按电感−20% 为 6.04 A；6.34 A 输出峰值9.36 A、RMS6.58 A；8 A 输出峰值11.02 A、RMS8.19 A。若额外按30%降感作筛选，则纹波8.63 A，8 A峰值12.32 A。25 ℃ DCR 导通损耗约0.82 W / 1.27 W，不含交流铁损、温度或实际板电流。热态铜损、饱和曲线、PWM瞬态、过流比较器和封闭冷板环境未验证，候选不能锁成产物。
- L5 按该图实际推荐焊盘宽 3.55 mm、高 3.50 mm、中心相对 X±4.475 mm（总外宽12.5、内距5.4），新建 SM128_Bourns.pretty 并按最大外形 11.3×10.3×4.0 建模型包络。L5 向右 0.4 mm，QB1 占位向右1 mm，保持原来其它全部摆件，8 mm区域扣 PCB1.6、正面最大4.0、背面0.5 后名义剩1.9 mm（不含安装/导热公差和旗形口）。不得因名义剩余宣称机械装配完成。L5 尚未连功率网。

## MOSFET/输入旁路不应草率放行

TI EVM Q1/Q2 分别为 [NVMFS6H858NLT1G](https://www.onsemi.com/download/data-sheet/pdf/nvmfs6h858nl-d.pdf) / [NVMFS6H848NLT1G](https://www.onsemi.com/download/data-sheet/pdf/nvmfs6h848nl-d.pdf)，80 V，4.5 V 栅压下最大Rds(on)分别25 / 11 mΩ（原厂表给定电流/室温）。LM5149 VCC 保证4.7–5.3 V，内部自举二极管在20 mA下正向压降最大0.8 V；若再留0.1–0.3 V CBOOT放电预算，高边约3.6–3.8 V的保守筛选值低于4.5 V电阻保证点。不能用室温4.5 V的 Rds(on)保证这个最坏组合，也不能把80 V额定当作48 V瞬态已合格。需与 VCCX 方案、HS 驱动压降、有效自举容量、实际栅极电荷/开关损耗及输入钳位一起定型。保留 QB1/QB2 外形占位，不做假功率网。
 
VIN 高频旁路候选 [Murata GCJ188R72A104KA01D](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en)（TI EVM 同类 100 nF、100 V X7R、0603）。初试 C217 在 U9 下左落位产生两处庭院和三处丝印冲突，未保留该布局、不掩盖 DRC；后续在确定 MOSFET 和高频输入电容阵列时联合重排。100 nF 并非输入母线主储能电容。

## 本次实际板检查

KiCad 10.0.8 生成、重新打开并运行 verify.py；208 位置、668 焊盘对象、31 铜线段和 9 过孔。独立 DRC 对旧生成板与新板逐项比较，21 错误、38 警告、未接已命名网络0；无新增实例，只有 QB1 原占位库警告坐标随其右移变化。3D 仍是包络/模型而非制造商 STEP；可见 [正面](renders/front.png)、[斜视](renders/iso.png)、[顶层铜](renders/top-copper.png)。

12/22 后续：已将 C217 控制器 100 V VIN 旁路放至背面，接入真实局部网络及两颗通孔，既有 In1 地仍连续；同时消除原板所有 21 项几何 DRC 错误。见 [实际布线和回读](BUCK12-CONTROL.md#1222-1544vin-100-v-局部旁路与全板摆位清除既有错误)。仍未接主功率网；没有以 100 nF 代替功率级储能或最终通过认证。

## 电流感测分流器仍须与真实功率级共同定型
[TI LM5149 规格](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=8)的峰值差分过流阈值最小49、名义60、最大73 mV。原参考 EVM 的5 mΩ ±1%（Susumu KRL2012E-M-R005-F-T5）给出理想峰值门槛最小9.70、名义12.0、最大14.75 A，尚不含检测时延、热态、温漂及纹波。新 L5 4.7µH在−20%容差时，6.34A设计负载峰9.36A，仅0.34A低限余量；8A试验点峰11.02A已不能保证不误限流。若叠加30%降感筛选，6.34A峰10.66A也高于低限。20%容差+30%降感是保守边界而非已证明同时发生；不因此冻结5mΩ或扩大限流，需选定磁件最坏热态、开关和分流器组合。实际PCB先形成与原厂参考相同的局部两颗49.9Ω和33pF差分输入，外端明确无网，未连接假分流器。[实际网络与长度](BUCK12-CONTROL.md)。
