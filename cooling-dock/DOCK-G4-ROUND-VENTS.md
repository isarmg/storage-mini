# G4 200mm · 两侧 Ø2mm 连续圆孔 + 左侧接口

继承 [左进右出、电源竖置、压缩机横置真实试排](DOCK-G4-CROSSFLOW.md)，落实用户最新要求：两侧改为Mac Studio风格的独立圆孔、交错六角阵、截止真G4两角45°法向分界，孔径2mm、孔缘最短距离至少1mm；右侧下方AC、USB-C、双按钮搬至左进风侧。非Apple原装孔径/数量复制。200×200×100mm总体、真G4曲线、3mm名义壳壁、8mm脚、封闭平底、原三风扇及右侧铜翅、PSU和QX19主要位置维持。历史版、主板和其他项目文件不变。

**未放行：** 原项目PSU实际23CFM不足、最大尺寸公差安装裕量不足；压缩机真实完整组装件、控制器、管线、装配/振动空间、安规、热性能未通过。左侧AC服务与冷凝区共处还需实际高低压/市电隔离验证，当前没有线路。真实CAD只做机械占位，禁止据此制造或通电。

## 真实建模
- G4源曲线四个45°节点坐标(9.071,9.071)、(9.071,190.929)、(190.929,9.071)、(190.929,190.929)mm。每孔使用当地G4真曲线法线为圆柱轴；外表面与圆柱相交，而非曲面贴圆或统一X轴拉长。真内表面弧长3.15mm名义节距、纵向2.728mm、相邻行错半距，外表面曲率处自动增距以保持内侧孔筋。密孔壳分区布尔后实际融合为单一壳体。
- 左侧下沿C14实体仍19×28×18mm，X8–27/Y152–180/Z13.5–31.5；USB-C实体仍13×10×9.8mm，X3–16/Y120–130/Z13.5–23.3；两Ø5.9×8mm按钮Y141.5/148.2、Z17.5。在左真正平直USB-C区域保持正向插入服务包络，避免在45°深凹角部。轴向孔通道几何检查通过不等于完整商品插头、连接器、接线或EMI/绝缘放行。右边旧四开口完整封闭，仅圆孔排气。
- 原压缩机支架概念末端由Y153缩至151、为USB服务局部开避让；三个原胶垫有效接触保持各145.9584mm²，实际支架单实体。未经机械工程/减振验证，不作制造依据。两路原隔板按X133拆成电源入口专用导向件（止于风扇入口）和独立下游隔离件，原体积不变、无串风通道新增。原出风肩导流挡片移到翅片上游，以避免遮挡新孔且维持原防旁通。实际设备位置不变。
- 此版本较前版大开口的风量会下降；局部真实被电源/接口影响的不通透孔候选直接剔除，不造装饰假孔。

## 独立原生STEP复验

111个原生有效实体，真实总外界200×200×100mm、全部组件体积交叠为0；100个旧部件几何原样保留。实际每个圆柱孔轴逐一对比独立未钻壳交截参考，真实2586孔轴、最大精确圆柱表面积偏差0.000193748mm²；全部内侧0.65mm出口探针不被其他实体挡住。7269组实际相邻钻孔截取实体逐对OCC最短距离，最小**1.149316189mm**，满足≥1mm；664个最外孔与两45°实体平面精确距离测试，最小**0.6496272867mm**，孔完整不越分界。高精度OCP壳体去料积分1e-6/1e-8分别24373.16738389/24373.19101663mm³，独立每孔求和24373.17682413mm³，最大差0.0142mm³，曲面数值积分收敛；默认积分残差0.523mm³仅0.00215%，高精度结果已证实无重孔。三个胶垫支承接触面积均145.9583947mm²原样，4个接口实际轴向零阻拦，电源导向止于X133且下游隔墙保持原体积。仍未验证完整插头、结构应力、安规及散热。

[逐孔完整审计JSON](reports/studio-dock-g4-round-vents-audit.json) · [孔阵全部坐标和被剔除候选](reports/round-vent-layout-initial.json) · [P-Q压力筛查JSON](reports/studio-dock-g4-round-vents-airflow.json)。

## 孔数和压力筛查

实际布孔：左电源422、左冷凝1045、右电源363、右冷凝756，合计2586孔。Ø2mm圆孔法向净面积电源左1325.752/右1140.398mm²、冷凝左3282.964/右2375.044mm²，合计左4608.716、右3515.442mm²。32候选被原电源/接口服务实体挡住，已剔除。接口的开孔面积不计进/出风。

同上一版风扇及原翅片假设，新增左右两端圆孔压力损失，Cd 0.55/0.65/0.75均作敏感性。实际净孔面积、上一版通道截面和额外双侧孔阻力只用于P-Q筛查；未实测新接口附近局部压损、流动均匀性、密封、噪声和风扇实际性能。

| 圆孔Cd | PSU CFM | 冷凝CFM | 总CFM |
|---:|---:|---:|---:|
| 0.55 | 16.87 | 37.68 | 54.56 |
| 0.65 | 17.73 | 39.69 | 57.42 |
| 0.75 | 18.35 | 41.26 | 59.61 |

中值相较前版同Cd 67.56CFM下降约15.0%。电源支路更不满足23CFM厂家要求，不能称散热或制冷功率达标。所有数据均为假设压力损失模型而非CFD或实测。

## 真实CAD文件与复算

[单文件无损XZ STEP](cad/studies/studio-dock-g4-round-vents-study.step.xz) · [左进风斜视](figures/dock-g4-round-vents-inlet.png) · [左正视](figures/dock-g4-round-vents-left.png) · [右正视](figures/dock-g4-round-vents-right.png) · [右出风斜视](figures/dock-g4-round-vents-outlet.png) · [开盖内部](figures/dock-g4-round-vents-internal.png) · [方向俯图](figures/dock-g4-round-vents-top-labeled.png) · [剖面](figures/dock-g4-round-vents-section-x75.png) · [封闭底板](figures/dock-g4-round-vents-bottom.png)。图片由实际STEP曲面网格生成。

原生STEP为64,435,751字节；仅为GitHub传输进行无损XZ压缩，压缩包10,114,764字节，SHA256 `3e796dc8e0a14663d761af5cd72aefd3e15ffa5503d95285a769c32a2af5c0e0`；解压后原始STEP SHA256 `ca90f936bd8f6d8cf33dfe048b4a2d7d2438f47966f75fa239647db3140c1c98`，与独立Library原文件逐字节一致。XZ是存储方式，不是三维文件格式转换。

```bash
cd cooling-dock
xz -dc cad/studies/studio-dock-g4-round-vents-study.step.xz > /tmp/studio-dock-g4-round-vents-study.step
sha256sum /tmp/studio-dock-g4-round-vents-study.step
python verify_dock_g4_round_vents.py /tmp/studio-dock-g4-round-vents-study.step reports/round-vent-layout-initial.json /tmp/round-vent-audit.json
python dock_g4_round_vents_air.py /tmp/round-vent-audit.json reports/studio-dock-g4-crossflow-audit.json reports/studio-dock-g4-crossflow-airflow.json /tmp/round-vent-airflow.json
python render_dock_g4_round_vents.py /tmp/studio-dock-g4-round-vents-study.step /tmp/round-vent-figures
# Rebuild with original crossflow STEP parent and exact G4 source; can take minutes:
python dock_g4_round_vents.py --out /tmp/round-vent-build
```
