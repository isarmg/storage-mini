# M.2 A21 · 102×36 G4全正面顶贴盘板

**现行唯一M.2主机盘板布局候选：102×36，A16原元件及铜不变；不采用35mm A19实验板。禁止投板/上电。** 128×128×50mm壳体、主板及主板三组BTB原坐标不改。三层每层四个纵向M.2 2280、共12盘，3×2mm VC和3×4mm盘湾保持。E1.S另一个旧独立盘板备选。

## 真实PCB及器件

[正面](renders/A21-top.png) · [背面](renders/A21-bottom.png) · [真实同层叠加](../../mechanical/fpc/A21-same-layer-overlay.png)。

102×36×0.8mm短板，Y−59.2～−23.2，四角沿原G4连续曲率函数的角段独立相似缩放，切线退距36×20/104=6.923mm，不拟合外壳形状。128段原生三次Bezier和四直段，源数学G4；KiCad三次Bezier为切向拟合近似，最大采样偏差0.0000032mm、最大切向差约0.0000012°、曲率跳0.000167/mm，不称原生三次数学精确G4。[原函数拟合验证](m2-a21-g4-fit.json)。实际壳净0.8843mm，无M.2开边窗口、BTB穿板槽或尾部接地孔。

四座[Amphenol 10185344-M2RHLF](https://www.amphenol-cs.com/product/10185344m2rhlf.html)是真正普通顶贴Gen5 Key M 2.3H、67针，使用[原厂10185344 Rev B第1、3页](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10185344.pdf)焊盘尺寸。0.3×1.55mm信号焊盘、1.2×2.75mm板锁、1.15/1.65mm定位孔。座中心X±36.75/±12.25、Y−27.45，卡插入参考平面沿Y偏−1.75，22×80盘体中心Y10.8、尾固定中心Y50.8不变。普通顶贴与旧沉板接触方向不同，真实重布4槽3.3V接触到各TP、GND及过孔；无高速线路。

33封装、517焊盘正面，0背面器件。原背面R32–35、TP32、TP34全翻至正面，其中R32/33移位避开VIN/EN；保留B面线路并经新的短逃线/过孔连回保护岛。L1选[Coilcraft XGL6020-681MEC](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xgl/xgl6020/xgl6020-681/)0.68µH、2.1mm最大高，原厂物理图推荐焊盘1.43×5.50mm、中心距4.04mm，真实DNP无网无锡膏。12→3.3V、28W/层、1MHz试算8.48A、纹波3.52A、峰10.24A，25℃20%感量降电流11.6A、40℃温升Irms19A；热态降额、容差、环路、开关/磁芯损失、真实器件供电未验证。U1和各盘开关仍无焊盘占位，降压电路未完成。

[正式main直接网络回归](m2-a21-formal-regression.json) · [A16→A21逐对象](m2-a21-validation.json) · [A14→A15真实重布](m2-a15-validation.json) · [原生实板几何](m2-a21-native-geometry.json)。正式8304d20的保留封装所有已赋网和针号逐项保持，234旧铜中72经此前布局变换后原样保留，162因真SMT和全正面eFuse重布而更换，新版286铜（206段/80孔）；A16至A21边框修订完全保留全部286铜与517焊盘，In1 GND实填3476.931mm²。旧8个沉板固定脚边距实际消除，0 DRC/0已赋网未连，未降低规则。

## 无下沉的Z、三层及FPC

原厂2.3H卡PCB下表面对宿主焊接面参考0.40mm；原盘卡下表面Z32+1.4，故承载0.8mm PCB需要抬0.2mm绝缘垫：0.2+0.8+0.40=1.40mm。VC不挖凹、不切槽。理想SSD包络底面贴VC，卡上参考0.8PCB+1.5颗粒，高3.7，距下一VC或盖0.3mm；真实SSD双面尺寸、导热垫压缩、元件公差、插入角与热阻必须认证。最高J11名义2.65mm+PCB顶1.0mm=3.65mm，留0.35；座本体2.05±0.20mm、系列2.3H留0.7；L1最大2.1mm留0.9。VC尾柱是工厂定制实心表面安装区，绝缘与紧固待验证，无钻蒸气腔。

| 层 | VC Z | 盘板底Z | SSD卡下表面Z | 盘板BTB | 原主板BTB |
|---|---|---:|---:|---|---|
| 下 |30–32|32.2|33.4|J10(-28,-55.5)|J1(-28,-46)|
| 中 |36–38|38.2|39.4|J12(0,-55.5)|J8(0,-46)|
| 上 |42–44|44.2|45.4|J13(28,-55.5)|J2(28,-46)|

三层各选一只60DS，其余位置DNP，柔板两端为60DP及120DP分别匹配现有主板120DS，不直接混插。3路FPC前边外绕中心Y−61.4、厚0.15宽12、R1.5；回读209有效实体，三路与PCB、桥、VC、壳和彼此零交叠；壳最小0.48732mm，24×88预留盘包络与桥最小0.500mm。实际柔板材料/阻抗/屏蔽、插接余量、控制及PCIe pin map未核定。12V J11宿主端插头及全线束未确定，不能声称已上电。

## 三独立铜桥、散热与装配边界

三片2mm均热板均为122×122原G4内偏置轮廓，无凹、无槽。左右铜桥各75×10.15mm、后部73×6.35mm，独立普通圆角矩形，R1.952/R1.221；翼在各4mm盘湾，0.65×46mm薄脊从Z30到48连接各自三翼，三桥互不连接，不侵占PCB前方。经独立几何积分总实铜约217.5g；各桥纵向脊29.887mm²，三桥理论并联轴向热阻约0.188K/W，不包含接触热阻、VC内部结构、真实TIM或散热实测。三片VC名义几何接触分别2109/3944/3944mm²。桥到壳最小净空0.274mm、桥到PCB名义最小0.500mm（CAD数值0.499999），不是制造公差放行。[几何积分](../../mechanical/fpc/a21-bridge-fit.json) · [CAD名义检查](../../mechanical/fpc/a21-stack-fit.json) · [STEP](../../mechanical/fpc/A21-122-VC-three-bridge-stack.step) · [完整俯视](../../mechanical/fpc/A21-assembled-top.png) · [完整3D](../../mechanical/fpc/A21-assembled-3d.png)。

## 重建/回归

从正式8304d20取原M2板、项目及原规则DRC；运行 `/usr/bin/python3 storage/pcb/build.py --only M2`、`/usr/bin/python3 storage/pcb/verify.py`、KiCad CLI `pcb drc --format json`，以原正式PCB、原DRC、新DRC作为 `/usr/bin/python3 storage/pcb/verify_a16_formal.py BASE_PCB BASE_DRC A21_DRC` 参数。A16历史候选的逐铜对象对照以A16 PCB及其DRC、A21 DRC作为 `verify_a21.py` 参数；法线几何JSON由该脚本读回。运行 `/usr/bin/python3 storage/pcb/measure_a21_g4.py`；再用含CadQuery、OCP、NumPy、matplotlib、Pillow的Python运行 `mechanical/fpc/verify_a21_stack.py`、`mechanical/fpc/measure_a21_bridge.py`、`mechanical/fpc/render_a21_stack.py`、`mechanical/draw.py`。未完成部分不能据本候选宣称量产。
