# G4 200mm · 右面全高圆孔 + 无槽三孔一体风扇概念外壳

落实用户最新两项：三只并排风扇外壳直接一体，无原6mm间距槽；右侧全部改成和左侧同高的Ø2mm交错独立圆孔，不保留原出风下半部的接口留白。继承 [开放风扇组共享气路](DOCK-G4-OPEN-FAN-BANK.md)，此前共框试排未纳入正式版本。真G4外壳200×200×100mm、3mm名义壳壁、8mm脚、平底、原左1467孔及C14/USB-C/双按钮、横压缩机、竖PSU、铜翅及入口短罩保持。父模型没有独立指示灯实体，本版本不凭空添加；如未来新增指示灯，应与其他接口同在左侧，右侧无指示灯/接口。

## 一体风扇外壳
- 单一有效黑色概念BRep，外界180(Y)×60(Z)×38(X)mm，X133–171/Y14–194/Z34–94；三个Ø55mm轴向贯穿孔中心Y44/104/164、Z64mm，中心距60mm。原第一风扇中心从38→44mm向+Y6mm，原第二/第三位置不变，完全消除原6mm槽。只剩整体外壳的三个独立旋转体通孔，**不是原厂9GA真实整合产品、不可直接把三个商业风扇裁壳或声称其原厂认证继承**。实际叶轮、电机、绕组、轴承、供电、安装、振动、强度等不建模、不放行。
- 原PSU入口罩仍止于X133，第一孔Y16.5–71.5与入口隔板Y72边缘名义间隙0.5mm。第一PSU翅区Y15–70，原第一风扇孔Y10.5–65.5，沿Y投影重合50.5mm；新第一孔重合53.5mm。这仅是尺寸投影改善，不是热流/风量提高或合格声明。原第二、第三中心不移，铜翅不移。后方不恢复任何隔墙、导风罩或青色共框。

## 右面全高圆孔
- 原左方实际STEP壳BRep保留到X170；仅重建右方，最后全壳融合为一个真实实体。右孔法线沿G4真样条局部法向，真内弧长3.15mm，纵向2.72798mm，交错半距，孔Ø2mm。29排、57孔/排，理论1653孔，经局部出口探针筛查0遮堵；以独立最终实体核验为准。圆孔中心Z14.5–90.883mm（同原左孔网格），端部仍为角部真45°法向分界；无右面接口或上下旧留白，也不设置电源/冷凝中部视觉隔条。
- 左1467孔净圆柱面积4608.716mm²；右1653孔面积5193.053mm²（相较旧3515.442mm²增加47.72%）；其中500孔/1570.796mm²至少部分在旧翅片下缘以下，先按实际几何通孔，**全部不代表对换热器等效通流孔**。旧共用出风腔无隔墙，新右下孔可能产生低位旁通和局部回流，降低通过翅片空气比例。实际换热有效孔、风量分配、PSU 23CFM、温度与200W目标均未测得，之前独立支路P-Q模型仍不适用；不能从面积扩大直接断言散热增强。未做压力或电气设计，非制造/上电图。

[无损XZ原生STEP](cad/studies/studio-dock-g4-full-height-outlet-study.step.xz) · [右面全高圆孔](figures/dock-g4-full-height-outlet-right.png) · [仅右壳隐藏内件](figures/dock-g4-full-height-outlet-right-wall-only.png) · [原左进气及接口](figures/dock-g4-full-height-outlet-left.png) · [封闭出风斜视](figures/dock-g4-full-height-outlet-iso.png) · [实际内部](figures/dock-g4-full-height-outlet-internal.png) · [三孔一体外壳正视](figures/dock-g4-integrated-fan-shell-front.png) · [一体壳斜视](figures/dock-g4-integrated-fan-shell-assembly.png) · [一体壳顶部](figures/dock-g4-integrated-fan-shell-top.png)。

XZ仅用于GitHub仓库存储传输：压缩12,264,800字节，SHA256 `e29a55cc46098c1a736c72c34b2a1da989391bdf1242ab6e08bdfd4433416dff`；解压原STEP 76,995,869字节，SHA256 `df76581630890a9a7fe0ba5907917b21402b34e69b35384b38f82f98fe1373a1`，与原生Library文件逐字节相同。

```bash
cd cooling-dock
xz -dc cad/studies/studio-dock-g4-full-height-outlet-study.step.xz > /tmp/studio-dock-g4-full-height-outlet-study.step
sha256sum /tmp/studio-dock-g4-full-height-outlet-study.step
python verify_dock_g4_full_height_outlet.py /tmp/studio-dock-g4-full-height-outlet-study.step reports/full-height-outlet-layout.json /tmp/full-height-audit.json
python dock_g4_full_height_outlet.py --out /tmp/dock-g4-full-height-outlet
```

## 实际STEP独立复验

97个真实原生实体、95个其余原零件严格非网格化包络与体积一致、全部组件体积干涉0。左1467圆柱轴与实际侧壁面积保持，面积最大变化6.03e−12mm²；右1653个几何圆孔逐一匹配实际圆柱面及局部出口探针（最大侧壁面积差0.0001343mm²，0堵塞）。4788邻孔由右面竖直平移同型几何严格归为338类真OCC距离计算（覆盖全部非抽样），实际最小孔筋**1.149318951mm**。406个45°边端面检查由同型平移归为28类，真实最小孔边到分界面距离**0.649630153mm**。右孔参考体积和15579.61476743mm³，高精度实际壳体差15579.66310776mm³，数值差0.04834mm³（约0.00031%），不影响实际边界和孔筋合法性。

[完整独立实际审计](reports/studio-dock-g4-full-height-outlet-audit.json) · [全部右孔坐标和原左保留孔](reports/full-height-outlet-layout.json)。额定通风/有效换热、商业三孔一体风机生产和安规仍不放行。
