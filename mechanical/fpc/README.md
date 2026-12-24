# SM128-L50 / M.2 柔板及局部装配验证

**现行层间统一铜框：** [真实CAD与验证](unified-bridge/README.md)；BTB30信号/供电位置保持不变，原独立铜桥为历史。

**现行 BTB30：** 三母座中心距 30 mm，主板与盘板/三条FPC同步，详见[真实布局、CAD、验证](BTB30.md)。旧 A25/A26 的 28mm 数据位置为历史；局部电气成果保留。

**当前A24主板与A22盘板：** [G4前短板、顶贴抬0.2、三独立铜桥及无凹槽VC](../../storage/pcb/M2-A22-G4-SMT-THREE-BRIDGES.md)，主板BTB Y−55；三层FPC/12V电气端接和供应商制造未资格确认。下方均为历史。

**历史 A6：** [97×122三层四盘、2mm均热板外铜桥](../../storage/pcb/M2-A6-THREE-LAYER.md) · [A6真实局部STEP](A6-three-layer-stack.step)。A6不再使用贯穿板孔，三个4mm硬盘层、第三根FPC仍待设计。

**历史 A5：** [122×122真实曲线及独立铜桥](../../storage/pcb/M2-A5-CURVE-BRIDGE.md) · [A5局部STEP](A5-local-bridge.step)。原两侧铜桥由于A5变宽发生干涉，已经从A5局部总装中替换为右下穿板铜桥。

**历史 A4 后缘更新：** [实际新盘板与局部STEP](../../storage/pcb/M2-A4-REAR-EDGE.md)，下文为 A2 左前柔板出口的历史验证。

128×128×50、两层五盘、两块3mm均热板、2mm外壳与USB-C修正版保持。A2 **实改盘板板框和J10的80个DNP铜焊盘**，不是整条电气柔板完工。原基线 6d824c455651feb8e1434bbc972d72077ab58a20。

![实际PCB与局部剖面](A2-route-views.png)
![STEP实体回读局部](A2-route-step.png)

## 1. 连接器原厂依据及焊盘

- [Hirose DF40TC-80DP-0.4V(51)](https://www.hirose.com/en/product/p/CL0684-4289-0-51)，插头80触点，0.4mm节距，17.52×1.85mm，2mm插合高度，原厂标PCIe4.0 16Gbps、0.3A/触点。
- [匹配候选 DF40TC(2.0)-80DS-0.4V(51)](https://www.hirose.com/en/product/p/CL0684-4310-0-51)。[官方系列目录](https://www.hirose.com/product/series/DF40T) 及公开索引的 DF40T/GT/F 2026-01-16 目录 p.12 给出18.6×3.38mm receptacle、1.95mm本体高；2×40触点、B=15.6mm、0.4mm节距、3.78mm焊盘区外跨、2.38mm内跨及0.20mm焊盘宽，所以每个0.20×0.70mm、排中心Y=±1.54mm。与已安装KiCad DF40C(2.0)-80DS通用库几何独立对照一致。具体80DS和80DP的独立2D官方下载端返回403，未绕开，无法核定确切针号顺序、厂家模型和钢网。A01…A40/B01…B40 **只是物理位置编号**；本候选80焊盘无电气网和锡膏层，J10明确DNP，非最终针脚和可制造板。目录标称并非整段柔板通道合格。
- [DF40系列原厂装配指南 ETAD-H1015-00](https://www.hirose.com/en/product/document?clcode=CL0684-4249-0-58&documentid=0001442210&documenttype=Guideline&lang=en&productname=DF40TC-50DS-0.4V%2858%29&series=DF40T) §§1.1.1–1.1.5：>60针建议0.5mm或以上玻纤补强，防冲击压持、独立柔板避免多刚性并联插合。
- 主板J1/J2现实际120触点 Hirose DF40C-120DS 旧P2候选（均未赋网），不能插入80针插头。需单独定制120/80两端插头、每端实际针表镜像、未用针映射及机械防误插，主板J1/J2位置本轮不改。每层5个x1直连目标、10组TX/RX差分+单路参考时钟扇出候选，5独立reset、5 CLKREQ、5 WAKE、管理/识别等；参考接地及有效针位须按厂家通道模型确认，不冻结实际网表。独立12V仍用J11电源路径而不是信号触点。

## 2. 实际盘板局部改版

J10从(-23,-54)移到(-44,-52.55)，左前角实际PCB边界新增局部开口 x=-51…-36.5，内边Y=-55.2，两内角R0.5。80个实尺寸位置铜焊盘完整保留0.5mm板边规则。原15个有焊盘封装、365个原焊盘、140段铜线、55过孔、5热窗原物理签名全同，原10个固定脚边距违规逐项完全相同（未隐藏或降规则）；0新 DRC 违规，445个总焊盘对象，0已赋网未连不等于全板连通。In1.GND区域4458.872→4410.335mm²，回流需后续重新核验。E1.S及主板均不改。两前后中央70×2铜热桥每侧可用2.3405mm，剩余0.3405mm名义间隙保持。

## 3. 三维名义局部检查

[All Flex原厂指南](https://www.allflexinc.com/wp-content/uploads/2024/03/Minimum-Bend-Radius-Considerations-in-Flexible-Circuits.pdf#page=1) 提供静态多层12倍厚起点；[其2025案例](https://www.allflexinc.com/wp-content/uploads/2025/03/All-Flex-Case-Study-Design-Strategies-to-Improve-Flex-Bend-Radius-Part-I.pdf#page=3)给多层更保守20倍。采用**0.15mm厚、12mm颈宽、R2.0/R2.7**进行局部两独立柔板机械试算，补强19.5×3.2×0.5mm；颈宽末端距弯曲0.8mm。双层信号+参考地柔性结构可能；若需四铜层，20×0.15=3mm，这两个半径都不满足保守筛选，需另行设计。不能以厚度假设取消材料、铜箔、叠层、通道或实际弯曲要求。

实际KiCad读回板框和5窗口建立两块0.8mm实体，同时与原A1板框做布尔相交。旧板3次相交（1.4023、1.005、1.0325mm³），A2两个柔板对两块PCB、两条铜桥、柔板之间均零体积相交。下/上柔板对壳内轮廓最小法向净空1.199/0.579mm，两直段最小间隔0.55mm；在壳侧预留0.5mm之后上柔板只余0.079mm。**不是公差通过**；正式公差、绝缘、防磨、夹持和安装路径均未资格认证。柔板真实弯曲体、PCB实际读回、铜桥和连接器目录包络可从STEP重新打开，共10有效实体；深灰插合包络并非原厂STEP。

未切任何真实均热板。现有工程只有厚度/区域预算而无供应商正式腔体轮廓。若在此处保留完整片，两条柔板与原名义局部均热板包络相交分别5.4mm³（上柔板贯穿两层）。必须在供应商设计及封边时预留一个x=-51…-36.5、y=-59…-55.2的14.5×3.8mm局部开口；另由其确认开口边缘密封/毛细结构、剩余热阻和真实接触面。禁止铣开已有密封均热板。紫色是要求的净空参考，非附加实体零件。

两柔板暂到Z29.8、未连接主板120针端；同一左角转下后，主板J1/J2实际分别(-28,-46)/(28,-46)，必须完成两条不同长度的主板侧走线、补强、压持及跨通道检验，不以局部出口宣称整机连通。12V电源出口、E1.S另一方案、CPU根端口与10盘完整链路仍未完成。不得投板、上电或承诺Gen4。

## 4. 复算

从基线Git取原M2 PCB及同版项目规则，原/新运行 KiCad CLI DRC JSON（不改变规则）；再：

```sh
cd storage/pcb
/usr/bin/python3 build.py --only M2
/usr/bin/python3 verify.py
/usr/bin/python3 verify_m2_a2.py /path/A1.kicad_pcb /path/A1-drc.json /path/A2-drc.json > m2-a2-validation.json
cd ../..
python mechanical/fpc/route_gate.py
python mechanical/fpc/plot_route.py
```

[实际 PCB 回归](../../storage/pcb/m2-a2-validation.json)、[板框及包络](../../storage/pcb/m2-a2-geometry.json)、[局部 STEP 二次读取与干涉](route-gate.json)、[热桥读回](../../cooling-dock/sm128-bridge-fit-a2.json)。
