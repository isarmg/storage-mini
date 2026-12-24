# A31 — 独立时钟电源真实局部电路（仍DNP）

基于正式 A30 `173dfd495d6a00ffb9f45aa1cc9df7a137ce3b04`；保留全部原485封装、5463焊盘、1678原铜对象、外形/机械统一铜桥及现有30mm BTB。不占原CPU正面高速扇出区。实际新增23封装、76焊盘、170铜对象（36过孔）、3个接地填铜区。原A30两条3.3V本地轨/去耦/PD#默认低继续保留，不连接未知CPU时钟球位。

## 电路与来源
- `F2` Littelfuse [470001](https://www.littelfuse.com/assetdocs/littelfuse-fuse-470-datasheet?assetguid=a59253e9-8e02-42b7-aee0-a18872a38843) 1A、125VDC、50A最高直流分断能力，实际从现有且尚未接受保护上游的 `BUCK12_VIN` 分支，不使用盘12V或弱AON。尚需上游独立限流/预充及故障停机，不可用保险丝替代这些措施。
- `U59` TI [LMR38010FDDAR](https://www.ti.com/lit/ds/symlink/lmr38010.pdf) 80V候选、1A固定PWM，RT 64.9k、400kHz、反馈100k/24.9k，原厂DDA0008B lands与四颗填孔盖铜EP GND via。EN 100k下拉、经10k连接独立未连接 `CLK5V_PERMIT_LOCAL`；PG开漏由47k上拉至5V另有100k下拉。PG分别门控两LDO，但不能替代前级高侧短路时的独立过压保护。连续工作8–48V与60V瞬态仅设计筛查，原上游及EC尚未形成实际许可。
- `L17` Bourns [SRP1038AA-330M](https://www.bourns.com/docs/product-datasheets/SRP1038AA.pdf) 33µH、75V、h4mm max。5.5A饱和定义为典型25°C电感下降30%；4.4A典型40°C温升，热数据不可当额定极限。100V陶瓷C556/557在60V实际DC bias图典型仅约19%，乘容差及温度敏感性总有效1.37µF，而非9.4µF；需实测上游阻尼、纹波、启动和稳态环路。66µF输出亦为名义容量，偏置有效容量和动态环路未验证。
- `U57/U58` TI [TPS7A2133PQWDSGRQ1](https://www.ti.com/lit/ds/symlink/tps7a21-q1.pdf) 3.3V、500mA，非C版DSG0008B，0.8mm max WSON。表1原厂明确NC3/6可接地提升散热。引脚1/2输出，4及EP地，5 EN，7/8输入；原厂0.5×0.25mm外围焊盘、0.9×1.6mm EP。全后面低矮布置，两个4.7µF 10V陶瓷分别接近每片IN/OUT，每片EP两颗填孔盖铜接地via。正面高速逃线保持；实际两路输出接原A30滤波器前的各自独立电源，不合并两个3.3V轨。最大负载3.3V容差−2.25%/+1.5%（全温），265mV压差界限@500mA，实际每时钟87mA设计上界。PSRR原厂44/50dB在100k/1MHz、500mA/1V压差条件典型，并非400kHz保证。每片约0.18W条件热功耗，DSG JEDEC θJA77.7°C/W不是封闭机箱热实测。

## 证据与限制
- `clock_a31.py` 实际源，`SM128-A31-clock-power.kicad_sch` 原生逐针网图，`a31-clock-power-pins.csv` / `a31-clock-schematic-validation.json` 独立原生XML逐针比对。
- `a31-clock-drc.json` 实际DRC；`verify_clock_a31.py` 旧原生封装/焊盘/铜/区域轮廓优先级、逐区原接点和异网无重叠核查；`a31-clock-validation.json` 为实际读回，重建审计单列；`power_budget_clock_a31.py` 及预算JSON为厂商参数筛查，不是电气放行。
- [实板正面](renders/A31-clock-power-populated.png) · [实板背面](renders/A31-clock-power-populated-back.png) · [实际局部铜](renders/A31-clock-power-copper.png)。渲染仅暂时显示DNP外壳；真实PCB仍DNP。现有统一铜桥/壳STEP精准回读参见机械 `verify_a31_clock_fit.py`，纸面名义间隔不等于制造公差批准。
- 实际单层PCB仍无power-up资格；既有主12V 5.5A政策不变，未完整支持满负荷12×8W SSD、30W CPU。无真实上游保护/EC许可或时钟源与CPU实际根端口球位、不投板或通电。
