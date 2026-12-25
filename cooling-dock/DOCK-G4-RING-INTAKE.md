# 200 mm Studio G4 · Mac Studio式底部环孔进风试排

继承 [200×200×100mm真实G4壳体](DOCK-G4-200MM.md)，保持三只60×60×38mm轴流风扇、右侧出风/AC/EPR/按钮、独立电源和冷凝空气分区，不改主机。参考Apple [公开设计说明](https://www.apple.com/newsroom/2022/03/apple-unveils-all-new-mac-studio-and-studio-display/) 与 [底盖维修实图](https://support.apple.com/en-euro/100649) 的中央凸起支座、周围密孔进风、可拆底盖原理。孔数和尺寸为本项目独立设计，不是苹果零件测量值。完整压缩机吸气包络冲突仍未解决，绝非制造或上电图纸。

**实际资料：** [STEP装配](cad/studies/studio-dock-g4-ring-intake-study.step) · [底视](figures/dock-g4-ring-bottom.png) · [底部斜视](figures/dock-g4-ring-underside.png) · [整机](figures/dock-g4-ring-closed.png) · [内部](figures/dock-g4-ring-internal.png) · [真实Y75剖切](figures/dock-g4-ring-section-y75.png) · [实际实体审计](reports/studio-dock-g4-ring-intake-audit.json) · [STEP回读审计](reports/studio-dock-g4-ring-intake-readback.json) · [压力筛查](reports/studio-dock-g4-ring-intake-airflow.json)。

## 实体结构
- 原精确G4壳和100mm总高保留；新的3mm内G4穿孔底盖为独立单一实体，有4个实际Ø3.4圆孔及壳体内4个带Ø2.5导孔的整体肋台。螺钉、螺纹、材料和制造公差尚未定。拆脚、中央圈和名义密封件后，3mm盖板向下位移1/3/6/12/18mm的保守整板包络与保留件均不相交；不是完整装配拆卸工艺验证。
- 412个实际贯穿孔，孔径5mm、名义节距6.2mm、最小孔筋1.2mm、中央实区半径44mm。电源侧214孔、净4201.88mm²；冷凝侧198孔、净3887.72mm²；总净8089.60mm²。另有4机械孔，不计进风。实际体积差与气孔、盘切口和机械孔面积对应；从桌面到Z18.05轴向空气截面无实体阻挡。
- 中央支座外径86、内径70、15mm高，为避开原深盘留开口的C形环；非苹果完整圆形实脚。名义承托接触1445.73mm²，四脚各201.06mm²完整保留，强度/防滑/压缩变形未验证。底盖桌面间隙15mm，深盘最低仅3mm，深盘切口外有0.5mm名义间隙及独立密封件外形。不能声称底面完全平整或密封达标。
- 真实周长745.32mm×15mm=11179.83mm²，扣除四脚投影后周边粗略入流面积10219.83mm²；此为周边截面上限，不是各区域局部最窄流道。中央支座/深盘干扰已在机械孔布置中避让，流场/吸风非均匀性需测量。
- 新电源底部11mm高回折通道，实际Y75截面1408mm²、Z30后部转弯开口1510.4mm²；既有隔板维持，前部下层进风不直接短路到风扇，需经后部转弯再穿过电源上侧。同冷凝气路分区保持几何隔离，不等同于实测密封。
- 源模型115实体有效；保留108个原零件包络不变。压缩机仍然只是已公开厂家主壳参考，不包含尚冲突的完整吸气侧及实际驱动、管路、减振件。

## 相同风扇的压力筛查（不是实测、CFD或热放行）
旧矩形开口PSU3388、冷凝7449mm²；假设原有效率65%，对应2202和4842mm²。新的净孔面积是旧假设有效面积的191%和80.3%；两组流量仍不能由面积比例直接推导。维持48V全速原厂P-Q图、原换热器和风阻假设，电源压损假定90Pa@23CFM；新孔Cd采用0.55/0.65/0.75，周边入口和下层转弯添加局部损失。

|净孔Cd|电源CFM|冷凝双扇CFM|合计CFM|相对原合计|
|---:|---:|---:|---:|---:|
|原矩形|20.65|46.86|67.52|—|
|0.55|19.69|44.07|63.76|-5.56%|
|0.65|19.75|44.92|64.67|-4.22%|
|0.75|19.78|45.48|65.26|-3.33%|

LOP-600-48 原厂通风需求23CFM；本模型电源流量不足，原矩形估算也不足，需降低电源路径压损或选独立更高静压风机，不能宣布200W制冷验证成功。未做离心风机替换。实际孔压损、风扇近场、噪音、温度、泄漏、过滤网、安规尚未验证。

## 复现
```
cd cooling-dock
python dock_g4_ring_intake.py --out /tmp/dock-g4-ring
python verify_dock_g4_ring_intake.py /tmp/dock-g4-ring/studio-dock-g4-ring-intake-study.step /tmp/dock-g4-ring/studio-dock-g4-ring-intake-audit.json /tmp/dock-g4-ring/studio-dock-g4-ring-intake-readback.json
python dock_g4_ring_air.py /tmp/dock-g4-ring/studio-dock-g4-ring-intake-audit.json /tmp/dock-g4-ring/studio-dock-g4-ring-intake-airflow.json
python render_dock_g4_ring_intake.py /tmp/dock-g4-ring/studio-dock-g4-ring-intake-study.step /tmp/dock-g4-ring/figures
```
原矩形底进风模型保留为对比。CadQuery 2.7 / OCP，STEP时间戳可变，几何审计须一致。
