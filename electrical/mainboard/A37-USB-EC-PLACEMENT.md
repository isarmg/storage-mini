# A37 · 右 USB-C/DP、EC 及参考时钟覆盖审计

从正式A36继续仅摆件，补充4颗有原厂依据的独立去耦候选（正面3、背面1），不是布线、电气实现或性能认证。旧649件、98网/519赋网焊盘、固定21件、非封装原生块及原外壳/电池/盘板全部保持。合计653封装（196正/457背），5959焊盘；0走线/0布线孔/0铜区。全部新件DNP、无网、排除生产BOM/坐标。实板DRC 0违规、415预期未连。

## 实际四颗

| 位号／侧 | 具体型号／用途 | 原厂要求、限制 |
|---|---|---|
| C860 F | Murata GRM188Z71A475KE15D 4.7uF/10V X7R 0603，U16 VDDD针43 | Infineon Table4 SID.PWR#8 标称4.7uF、X5R或更好。原旁路0402为TBD，不将其算为所需bulk。新位置距对应针投影1.801mm；偏压/温度/容差/老化后有效值未验证。 |
| C861 B | 同上，U12 VDD/VDDA针6 | ST DS13560 Figure6,15、AN5096 Figure1/2要求100nF +4.7uF。低件放背面，近原C440/C441；距针投影3.563mm，非走线长度。实际波形与地回路未核定。 |
| C862 F | TDK C1608X7R1H224K080AB 220nF/50V X7R，U17 IN针5 | TI §8.4.1至少100nF陶瓷本地输入去耦。较100nF标称留出偏压容差，实际有效≥100nF未验证。[^bias] |
| C863 F | Murata GRM188Z71C475KE21D 4.7uF/16V X7R，U17 OUT针6 | TI §8.4.1至少1uF本地输出去耦，5V实际偏压、系统容性负载、浪涌及保护时序未验证；非连接器端USB-PD电容规范证明。 |

[^bias]: [TDK C1608X7R1H224K080AB](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1608X7R1H224K080AB) 与[偏压曲线](https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c1608x7r1h224k080ab.pdf)给出标称、典型模型；典型不能作全温有效容量保证。[Murata 10V候选](https://ds.murata.com/simsurfing/mlcc.html?oripartnumbers=%5B%22GRM188Z71A475KE15D%22%5D&partnumbers=%5B%22GRM188Z71A475KE15%22%5D)、[16V候选制造商目录](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en-us#page=191)。本轮没有生产资格验证。

## 现有TBD位置可复用而不重复添加

下表仅是原厂针表所需位置的覆盖计划，不改变旧封装value、网络、UUID，也不认定其已连通。0402拟选[TDK C1005X5R1V105K050BC](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1005X5R1V105K050BC) 1uF/35V X5R，及[TDK C1005X7R1H104K050BB](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1005X7R1H104K050BB) 100nF/50V X7R。均待偏压与温度确认，X5R只允许其温度范围。

| 模块 | 现有位置筛选 | 未完成 |
|---|---|---|
| U16 CCG8S CYPD8125-48LDXI | C210→VDDA5，C433→VDDIO23，C434→V5V29，C431→VSYS36，C432→VDDIO42（约8mm，后续需要更局部的位置），C430→VCCD41 | Table4对VCCD1.8V输出规定有效80–120nF（不可作为负载电源）；100nF±10% X7R仅初选，±15%温漂乘公差即76.5–126.5nF，必须实测/选更紧器件，不重复并联而推高上限。VDDD4.7uF新增；V5V、VSYS、VDDIO、VDDA标称1uF已有候选land，不等于布局合理性全部通过。VDDD/VDDA/VDDIO板级关系、VCONN、I2C、SWD、EC/SoC接口时序及控制固件未完成。 |
| U12 STM32G0B1CEU6（GP非N版） | C440→VDD高频100nF，C441→VREF+高频100nF，C437→VREF+1uF（原TBD）；C861独立bulk；其余EC去耦/bias保留 | GP 48-pin VDD/VDDA6、VREF+5、VSS/VSSA7，31为PC7，**不是**N版VDDIO2。VBAT/RTC、VREF配置、NRST、BOOT0及SWD/内部外部晶振策略确认后才能完成原理图。旧Y1振荡器不能未经核验视为已完成时钟。 |
| U17 TPS259470LRPWR（右5V） | 已有USB_BIAS R5–R8及USB按功能预留电容，不为密度随意补数值；新增IN/OUT本地电容 | ILM、OVLO、dVdt、ITIMER、FLT/AUXOFF的源/负载范围、默认关断、时序及瞬态保护未签核；U17不能用于左48V EPR。电流限制及门控电阻/电容选值未冻，不认为已有保留焊盘已满足所有物理局部配套。 |
| U10/U11 9DBL0853ANDGI | 旧9颗100nF及4颗1uF/片的电源旁路与独立磁珠、控制偏置均已有历史审计和物理件；沿用[A30](A30-REFCLK.md)与[A31](A31-CLOCK-POWER.md)，不再重复添加 | 原局部走线已删除；3.3V噪声、时钟架构、源和PCIe SI仍未完成。支持85Ω传输线直接输出，不增无依据的标准终端电阻。 |

## 高速接口安全及兼容性门槛

- 原U18/U51 **TPD4E02B04DQAR制造商仅标10Gbps**，0.25pF；不能认为适合USB4 Gen3 每lane 20Gbps、双lane 40Gbps。原件保留不改、不新增并联ESD。待替代候选TI TPD1E0B04DPLT：0.13pF、3.6V VRWM、±8kV IEC接触、厂商标最高60Gbps、DPL 0.6×0.3mm。8条高速导线用8单通道纯名义器件本体面积1.44mm²，较原两个2.5×1mm的5mm²小；**不是焊盘/通道/布局面积或认证**。须选择一次仅一组ESD架构，逐通道工作电压、S参数、钳位、走线阻抗/回流、系统ESD与眼图验证；此候选仅评估，不在板上放额外8颗。
- 原U8 PI2DPX2020FLAEX 是1.8V、20Gbps线性ReDriver候选，不是retimer。U49旧0.9V预留不得误接它；U35现有1.8V支路是APU候选，是否能独立供电未确认；目前不擅自重用或加电源。原厂具体应用资料需授权获取，尚不冻结USB4/DP mux、AC耦合、AUX和HPD位置、共模滤波或供电控制；CCG8S自身亦有AUX/SBU mux，不能假定两套mux串联。
- 右USB4/DP能力未验证；没有CPU正式ballmap、高速端口/PHY、通道模型和验证，不宣称40G或DP2.1通过，不新增盲目的共模电感/EMI罩或焊盘。
- [A36 左EPR](A36-EPR-PLACEMENT.md) D3最大87.1V钳位超过U7 63V极限、母座精确EPR额定及启动/失电时序仍未批准。禁止上电、制造。

原厂：[Infineon CCG8 Rev G，Tables 2/4](https://www.infineon.com/assets/row/public/documents/30/49/infineon-ez-pd-tm-ccg8-usb-type-c-port-controller-datasheet-en.pdf#page=26)；[ST DS13560](https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf#page=39)、[AN5096](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-mcus-hardware-development-stmicroelectronics.pdf#page=3)；[TI TPS25947 §8.4](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=62)；[TI TPD4E02B04](https://www.ti.com/product/TPD4E02B04)；[TI TPD1E0B04DPLT](https://www.ti.com/product/TPD1E0B04/part-details/TPD1E0B04DPLT)；[Diodes Incorporated PI2DPX2020](https://www.diodes.com/part/view/PI2DPX2020?BackID=237)；[Renesas 9DBL0853](https://www.renesas.com/en/products/9dbl0853?partno=9DBL0853ANDGI)。

## 实际验收

[真实正面](renders/A37-placement-front.png) · [背面](renders/A37-placement-back.png) · [斜视](renders/A37-placement-iso.png)；KiCad临时DNP可视化；三图目检。新器件最小native courtyard余0.27mm，实际STEP 25个机械实体，四新候选保守包络零相交，正面VC余3.90mm、背面电池名义0.50mm，量产公差/机械绝缘不放行。
[全板BOM](a37-placement-bom.csv) · [覆盖结构化记录](a37-coverage-audit.json) · [实际DRC](a37-layout-drc.json) · [STEP](a37-layout-fit.json) · [严格校验](a37-layout-validation.json) · [源复现](a37-layout-rebuild.json)。
现行 `place.py --output /tmp/a37-rebuild`，历史A36 `--a36-only`；现行 `verify.py`。不投板、不通电。
