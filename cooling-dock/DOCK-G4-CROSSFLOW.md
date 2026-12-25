# 200mm G4 左侧进风 / 右侧出风 · 电源竖置、压缩机横置

依用户最新布局指令，在已核的 [底部环孔版](DOCK-G4-RING-INTAKE.md) 基础上作新真实CAD试排。外部G4真样条曲线、200×200×100mm总体尺寸、壁厚3mm、右侧AC/USB-C/按钮、原三只60×60×38mm风扇及外侧铜翅片保留，不改主板。原环孔版保留为对比，不删除。新方案底部完全闭合3mm平底，脚由15降至8mm，总高度仍100mm，取消局部下沉托盘。内高86mm。**机械初步占位试排，不是完整压缩机、安规、压力系统、热性能或可制造验收。**

[原生装配STEP](cad/studies/studio-dock-g4-crossflow-study.step) · [左侧进风](figures/dock-g4-crossflow-inlet.png) · [右侧出风](figures/dock-g4-crossflow-outlet.png) · [带风向真实俯视](figures/dock-g4-crossflow-top-labeled.png) · [无遮挡俯视](figures/dock-g4-crossflow-top.png) · [局部去壁开盖斜视](figures/dock-g4-crossflow-internal.png) · [真实X75剖面](figures/dock-g4-crossflow-section-x75.png) · [封闭平底](figures/dock-g4-crossflow-bottom.png)。

## 实体尺寸及风道
- 左G4真曲面开18条7×78mm贯穿纵槽：全部穿过真实曲面而非假画图；电源5条2730mm²投影净开口、冷凝13条7098mm²，总9828mm²。2mm槽间筋。实际移除壳体积8359.605及21363.352mm³。右侧原排气窗和独立热交换器布局维持。其余立面无新开孔。开槽无独立过滤/防触网，安规、手指进入及结构强度未放行。
- [Mean Well LOP-600-48原厂规格](https://www.meanwell.com/Upload/PDF/LOP-600/LOP-600-spec.pdf#page=5)，竖置保守名义参考127(X)×37.5(Y)×76.2(Z)mm，X5–132、Y22–59.5、Z16–92.2；底5mm、顶4.8mm。制造最坏公差试验128×38.5×77.2mm（34.5±1mm加底面3mm），中心扩大与左G4壳交18.8156mm³；X5锚定向右扩大无体积冲突，却贴到X133风扇面，故正安装公差尚不成立。额定600W须23CFM及原厂50mm风扇距板参考与板法向方向；本试排未满足其引用布置，不可直接继承额定600W，原厂自然对流仅400W且温度降额也要实测。
- 蓝色独立隔板Z11–97贯通，一段Y61–63，X113–115转折，再Y72–74至右墙，真实单一实体。几何隔开电源和冷凝两路，但未验证现实缝隙泄漏。按X35/50/90/110/120/130切片，实际流道净横截面最小为2121.977mm²电源、8043.336mm²冷凝（仅所采样截面，不是全域最窄值）。与上一环孔版1408mm²电源截面相比改善；实际组件通流分布仍未知。
- 原全尺寸风扇框保留，非叶片几何。真实旧93件位置/体积保留。

## 压缩机横向定位
[RIGID QX1903VDL(H) 原厂规格 p5–6, p9](https://uploads.strikinglycdn.com/files/5e749b80-c6a2-4436-aa6b-0fa2a056aca9/48V%20QX1903VDL%28H%29%20Spec..pdf)明确水平安装。实际QX19-WX图尺寸：主壳Ø56.7×78.7±1；吸气罐Ø30、偏距58.5±1，轴高差范围67mm；另一侧排气末端偏55±1mm；安装PCD Ø74.2、三孔Ø9.7；原厂QX19-35胶垫Ø14.2+0.5×15mm。
- 水平主壳轴X24–103.7、中心Y120.5,Z54；保守吸气罐轴X46.7–113.7、中心Y180,Z54；三胶垫保守Ø14.7×15mm实际包络外侧Z14.52–93.48，均在内高11–97中。
- 厂图未给全管外径、端子和全部支架外形；相关实体明确为清空预留包络（Ø15/16管接空间、端子Ø34×10参考保留），不是管路设计或厂家STEP。新支架是按实际胶垫几何定出的概念定位件，不是已校准的减振安装。实际主壳、吸气罐、端子占位、三个胶垫外包络及支架均未超真内轮廓且无交叠。仍需取得完整横装机械图、控制器及实际管帽/支脚/弹性行程实测后验证。

## 相同风扇P-Q筛查
假设和环孔版相同48V全速曲线、换热片及风道K、PSU 90Pa@23CFM，侧槽Cd 0.55–0.75，额外1K按采样截面。未校验电源竖置板面来流、过滤、噪声、气密或热能力。

|槽Cd|PSU CFM|冷凝CFM|总CFM|相较环孔版|
|---:|---:|---:|---:|---:|
|0.55|20.27|46.78|67.05|+5.16%|
|0.65|20.43|47.14|67.56|+4.48%|
|0.75|20.53|47.36|67.89|+4.03%|

新侧进总风量估算比环孔版提升约4–5%；但PSU仍小于23CFM，甚至假定PSU器件无压损也只22.49CFM（Cd0.65）。因此未达到供电冷却放行，不能宣称制冷200W。该比较仍是经验阻力模型，不是实测或CFD。

[源模型实体审计](reports/studio-dock-g4-crossflow-audit.json) · [独立实际STEP回读](reports/studio-dock-g4-crossflow-readback.json) · [P-Q敏感性](reports/studio-dock-g4-crossflow-airflow.json)。110实体有效，全部两两实际体积干涉0，平底完全闭合。可复现（CadQuery2.7 / OCP）：
```
cd cooling-dock
python dock_g4_crossflow.py --out /tmp/dock-g4-crossflow
python verify_dock_g4_crossflow.py /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-study.step /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-audit.json /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-readback.json
python dock_g4_crossflow_air.py /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-audit.json reports/studio-dock-g4-ring-intake-airflow.json /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-airflow.json
python render_dock_g4_crossflow.py /tmp/dock-g4-crossflow/studio-dock-g4-crossflow-study.step /tmp/dock-g4-crossflow/figures
```
