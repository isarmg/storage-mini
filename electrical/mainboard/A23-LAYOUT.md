# A23 · 真实主板功能组前移
现行主板版面，基线 b8c84076cb1fdc8d44dec35aeb2606141cfb262c。硬盘板A22、主机128×128×50、原P7外壳/USB/板边/孔位不改。

![同尺度前后对照](renders/A23-before-after.png)

[实际实板正面](renders/A23-top.png) · [背面](renders/A23-bottom.png) · [预览显示CPU和J8实体](renders/A23-envelope-top.png)（只改变渲染副本DNP显示；实际板仍DNP）。

- 三组同型号120DS J1/J8/J2 从 Y−46 前移到 −55，X−28/0/+28与朝向保持；最小已移F.Cu焊盘到板边3.7379mm。Y−52/−53/−54分别34/63/29项均为原丝印重叠；−55无这些问题。
- HX470 CPU中心−1.55,−11→−1.55,−19，四颗LPDDR5X Y13→5，CPU_VRM及关联背面去耦/内存电源/参考时钟组一同前移8mm；C421避让内存调整为Y15；靠J6的APU_AUX保持。内存后边Y20.5→12.5mm，释放8mm高度、横向约62.4mm的名义带（约499mm²，不等于全部无器件空间）。
- 180个位置调整，均无已赋网焊盘。其余位置不动，真实435封装/5333焊盘的相对几何/针号/网属性不变，666铜对象签名及原生Edge.Cuts完全保留；原有充电、供电、电池与USB局部铜未断、未删。
- DRC 0/0，原总板验证通过，源重建的全部非位置签名与移动向量也独立核对一致。详见[逐对象回归](a23-layout-validation.json)。
- 连接器120针容量不等于CPU根端口能力；无PCIe retimer新增、无预留stub，U10/U11为参考时钟扇出器，保留；直连通道SI/真实球表均未核定。原未完成项不因摆位而放行。
- 匹配[三层FPC局部CAD](../../mechanical/fpc/A23-122-VC-three-bridge-stack.step)及[几何检查](../../mechanical/fpc/a23-stack-fit.json)；宽端26/颈18，0.15厚、0.5补强、R1.5名义弯；重开209有效实体，三路名义长度17.212/23.212/29.212mm，全部零交叠，壳净0.4435/0.575/0.4435mm；无真实线序或供应商叠层，禁止投板和上电。

复建：/usr/bin/python3 electrical/mainboard/place.py，/usr/bin/python3 electrical/mainboard/verify.py；verify_a23_layout.py OLD_PCB OLD_DRC NEW_DRC 以正式父提交板和DRC作对照。完整机械入口 python mechanical/fpc/verify_a23_stack.py。
