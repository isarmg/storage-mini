# M.2 A22 · 102×36 G4全正面顶贴盘板

**历史A22，仅机械/BTB基线；电源现行见[A25](M2-A25-POWER.md)。A22原候选：102×36，原A21的板框、M.2及电源铜不变；仅三个BTB升级120针。禁止投板/上电。** 128×128×50mm壳体、盘板及盘位不改；主板三BTB在A23上移至Y−55。三层每层四个纵向M.2 2280、共12盘，3×2mm VC和3×4mm盘湾保持。E1.S另一个旧独立盘板备选。

## 真实PCB及器件

[正面](renders/A22-top.png) · [背面](renders/A22-bottom.png) · [真实同层叠加](../../mechanical/fpc/A24-same-layer-overlay.png)。

102×36×0.8mm短板，Y−59.2～−23.2，四角沿原G4连续曲率函数的角段独立相似缩放，切线退距36×20/104=6.923mm，不拟合外壳形状。128段原生三次Bezier和四直段，源数学G4；KiCad三次Bezier为切向拟合近似，最大采样偏差0.0000032mm、最大切向差约0.0000012°、曲率跳0.000167/mm，不称原生三次数学精确G4。[原函数拟合验证](m2-a21-g4-fit.json)。实际壳净0.8843mm，无M.2开边窗口、BTB穿板槽或尾部接地孔。

四座[Amphenol 10185344-M2RHLF](https://www.amphenol-cs.com/product/10185344m2rhlf.html)是真正普通顶贴Gen5 Key M 2.3H、67针，使用[原厂10185344 Rev B第1、3页](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10185344.pdf)焊盘尺寸。0.3×1.55mm信号焊盘、1.2×2.75mm板锁、1.15/1.65mm定位孔。座中心X±36.75/±12.25、Y−27.45，卡插入参考平面沿Y偏−1.75，22×80盘体中心Y10.8、尾固定中心Y50.8不变。普通顶贴与旧沉板接触方向不同，真实重布4槽3.3V接触到各TP、GND及过孔；无高速线路。

33封装、697焊盘正面，0背面器件。原背面R32–35、TP32、TP34全翻至正面，其中R32/33移位避开VIN/EN；保留B面线路并经新的短逃线/过孔连回保护岛。L1选[Coilcraft XGL6020-681MEC](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xgl/xgl6020/xgl6020-681/)0.68µH、2.1mm最大高，原厂物理图推荐焊盘1.43×5.50mm、中心距4.04mm，真实DNP无网无锡膏。12→3.3V、28W/层、1MHz试算8.48A、纹波3.52A、峰10.24A，25℃20%感量降电流11.6A、40℃温升Irms19A；热态降额、容差、环路、开关/磁芯损失、真实器件供电未验证。U1和各盘开关仍无焊盘占位，降压电路未完成。

[正式main直接网络回归](m2-a21-formal-regression.json) · [A21→A22逐对象](m2-a22-validation.json) · [A14→A15真实重布](m2-a15-validation.json) · [原生实板几何](m2-a22-native-geometry.json)。正式8304d20的保留封装所有已赋网和针号逐项保持，234旧铜中72经此前布局变换后原样保留，162因真SMT和全正面eFuse重布而更换，新版286铜（206段/80孔）；A21至A22仅换三个BTB的180个旧位置焊盘为360个120针真实焊盘；其它337个焊盘及全部286铜精确保留，In1 GND实填3476.931mm²。旧8个沉板固定脚边距实际消除，0 DRC/0已赋网未连，未降低规则。

## 无下沉的Z、三层及FPC

原厂2.3H卡PCB下表面对宿主焊接面参考0.40mm；原盘卡下表面Z32+1.4，故承载0.8mm PCB需要抬0.2mm绝缘垫：0.2+0.8+0.40=1.40mm。VC不挖凹、不切槽。理想SSD包络底面贴VC，卡上参考0.8PCB+1.5颗粒，高3.7，距下一VC或盖0.3mm；真实SSD双面尺寸、导热垫压缩、元件公差、插入角与热阻必须认证。最高J11名义2.65mm+PCB顶1.0mm=3.65mm，留0.35；座本体2.05±0.20mm、系列2.3H留0.7；L1最大2.1mm留0.9。VC尾柱是工厂定制实心表面安装区，绝缘与紧固待验证，无钻蒸气腔。

| 层 | VC Z | 盘板底Z | SSD卡下表面Z | 盘板BTB | 原主板BTB |
|---|---|---:|---:|---|---|
| 下 |30–32|32.2|33.4|J10(-28,-55.5)|J1(-28,-55)|
| 中 |36–38|38.2|39.4|J12(0,-55.5)|J8(0,-55)|
| 上 |42–44|44.2|45.4|J13(28,-55.5)|J2(28,-55)|

## 120针连接器与高速容量预算

盘板三个位置同款 [Hirose DF40C-120DS-0.4V(51)](https://www.hirose.com/en/product/p/CL0684-4108-1-51)，匹配[DF40C-120DP-0.4V(51)](https://www.hirose.com/en/product/p/CL0684-4107-9-51)，主板原三组120DS无需换件。原厂目录DS 26.6×3.2×1.45mm、DP 25.52mm、1.5mm插合；数据率20Gbps，并非Gen5 32GT/s通道认证。每块盘板仅装左、中、右候选之一，其余两个无锡膏、无网、DNP。三个母座中心与原A21同X/Y/Z；实板0.2×0.7mm焊盘、0.4节距、Y±1.54，逐针与正式主板J1库几何完全一致，端头实际机械配对及信号方向仍需正式针表。实读完整bbox 27.65×5.14mm，邻座间0.35mm，前缘0.785mm，实际焊盘离板边1.81mm。只有一座装配，非三座同时操作。

| 每层四个SSD | TX/RX信号针 | 四路REFCLK | PERST/CLKREQ/WAKE | 管理/ID预留 | 余参考地或保留 |
|---|---:|---:|---:|---:|---:|
| 4×x1 |16|8|12|4|80|
| 4×x2 |32|8|12|4|64|
| 4×x4 |64|8|12|4|32|

仅容量计数，并非分配完成；实际阻抗、串扰、差分对回流针邻接/镜像、供电独立端接及AMD根端口尚未验证。HX470总16 PCIe lanes，并不保证12独立根端口或48 lanes。连接器不能创造CPU通道，本轮不宣称x4直连。

3路FPC前边外绕，不穿PCB或VC。两端均120DP，端宽26mm、直段颈18mm、0.15mm名义厚、0.5mm补强、R1.5，转弯中心Y−61.35。真实STEP重开209有效实体，三根FPC与所有PCB、VC、桥、壳、其它已建模器件、彼此零体积交叠；壳净空0.4435/0.575/0.4435mm，名义长度17.212/23.212/29.212mm。扇收只为几何试装，非实际铜层/焊盘/阻抗设计；多层高密柔板厚度和弯曲半径如需更大将重新验证。12V J11宿主端插头及全线束未确定，禁止投板或上电。

## 三独立铜桥、散热与装配边界

三片2mm均热板均为122×122原G4内偏置轮廓，无凹、无槽。左右铜桥各75×10.15mm、后部73×6.35mm，独立普通圆角矩形，R1.952/R1.221；翼在各4mm盘湾，0.65×46mm薄脊从Z30到48连接各自三翼，三桥互不连接，不侵占PCB前方。经独立几何积分总实铜约217.5g；各桥纵向脊29.887mm²，三桥理论并联轴向热阻约0.188K/W，不包含接触热阻、VC内部结构、真实TIM或散热实测。三片VC名义几何接触分别2109/3944/3944mm²。桥到壳最小净空0.274mm、桥到PCB名义最小0.500mm（CAD数值0.499999），不是制造公差放行。[几何积分](../../mechanical/fpc/a21-bridge-fit.json) · [CAD名义检查](../../mechanical/fpc/a24-stack-fit.json) · [STEP](../../mechanical/fpc/A24-122-VC-three-bridge-stack.step) · [完整俯视](../../mechanical/fpc/A24-assembled-top.png) · [完整3D](../../mechanical/fpc/A24-assembled-3d.png)。

## 重建/回归

从正式432ec03200f673492ccdb71be74d59d69f644e02（A21）取原M2板、项目及原规则DRC；运行 `/usr/bin/python3 storage/pcb/build.py --only M2`、`/usr/bin/python3 storage/pcb/verify.py`、KiCad CLI `pcb drc --format json`，以A21正式PCB、A21 DRC、A22 DRC作为 `verify_a22.py` 参数；A16旧源回归只作历史参考；法线几何JSON由该脚本读回。运行 `/usr/bin/python3 storage/pcb/measure_a21_g4.py`；再用含CadQuery、OCP、NumPy、matplotlib、Pillow的Python运行 `mechanical/fpc/verify_a24_stack.py`、`mechanical/fpc/measure_a21_bridge.py`、`mechanical/fpc/render_a24_stack.py`、`mechanical/draw.py`。未完成部分不能据本候选宣称量产。
