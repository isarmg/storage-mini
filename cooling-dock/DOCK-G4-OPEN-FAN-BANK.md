# G4 200mm · 三风扇开放出风腔试排

继承 [2586真2mm交错圆孔及左接口版本](DOCK-G4-ROUND-VENTS.md)。按用户最新要求，删除风扇后方导风罩和独立隔墙，三风扇间不再有额外分隔。电源进口侧青色导风件保留并止于风扇入口X133。原G4壳、2586孔、左接口、底板、8mm脚、横置压缩机、竖置电源、三只60×60×38风扇框、铜翅片和已存主体概念支撑不移动、不缩减、不重新画壳。

删除11个此前命名为导风/隔离件的实体：后段独立隔墙、全宽顶罩、三下阶罩、左右边密封罩、旧出风侧服务隔墙两件、旧翅片端部肩导流两件。保留原真实设备安装包络，所删均为历史概念空气导向件而非有工程认证的结构承载件。

**重要边界：** 风扇的上游电源罩仍存在，但三个风扇出口成为公开连通的公共风道。原独立PSU/冷凝支路P-Q筛查不再适用，不继承先前17.73+39.69CFM结果。无出风罩也可能增加过翅片旁通、风扇近场回流、局部温度升高及各风扇相互干扰；无法从本几何试排保证23CFM电源通风或200W制冷、安规、机械承载和振动。需3D CFD及实物流量/压差/温度测定；本版没有制造放行。

[真实开盖俯视](figures/dock-g4-open-fan-bank-top.png) · [实际内部](figures/dock-g4-open-fan-bank-internal.png) · [实际出风侧](figures/dock-g4-open-fan-bank-outlet-side.png)。原完整外观与孔阵不变，因此上一版的外壳图仍可参考。本次实际模型仅删除上述导向件；图中剖去壳壁为观察内部，不是新外壳制造造型。

[从出风侧隐藏壳体及翅片的实际风扇视图](figures/dock-g4-open-fan-bank-visible-frames.png) · [仅显示三个真实保留风扇框](figures/dock-g4-open-fan-bank-frames-only.png)。这些仅是显示开关，不表示从正式三维实体删除壳/翅片/冷凝件。青色入口罩投影可能在风扇间可见，但实际只到X133的风扇前平面，不延伸于三个风扇间或之后。

[原生STEP无损XZ压缩](cad/studies/studio-dock-g4-open-fan-bank-study.step.xz)；XZ仅为存储，解压原STEP文件64,167,342字节。压缩文件10,233,292字节、SHA256 `093075884f2675e8e02eeea9a4edee5d66648b57151222b4d3d0fe7e3232160e`；解压原STEP SHA256 `4ca2e33c80e5b5ebe7dcd18dcf12e78172764ac0141aedd12ae32d8ca7607178`。可复现：

```bash
cd cooling-dock
xz -dc cad/studies/studio-dock-g4-open-fan-bank-study.step.xz > /tmp/studio-dock-g4-open-fan-bank-study.step
sha256sum /tmp/studio-dock-g4-open-fan-bank-study.step
python verify_dock_g4_open_fan_bank.py /tmp/studio-dock-g4-open-fan-bank-study.step /tmp/open-fan-bank-audit.json
python dock_g4_open_fan_bank.py --out /tmp/dock-g4-open-fan-bank
```

原110命名件/111原生实体，删除11个命名件即12个原生实体；新模型99命名件/99原生实体。原设备和壳孔保留，轮廓外界保持200×200×100mm。

[实际STEP独立读回审计](reports/studio-dock-g4-open-fan-bank-audit.json)：99有效原生实体，全部保留几何比对、2586孔圆柱面与原一致，实际碰撞零。
