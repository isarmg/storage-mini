# A34 · 删除主板全部走线；实际正反面布局

按最新指令，主板从 A33 (`be15ea5f6a7123d0a76aa970320e1149fc392731`) 清线后重新布局。本轮不添加走线、布线过孔或铜区；保留封装真实焊盘、原有网络定义和所有原始焊盘的网络分配、固定机械件。仅改变主板；硬盘/电池PCB、外壳和装配STEP均不变。

## 实际 PCB 与布局

- 主板 122 × 122 mm名义主体、整机128 × 128 × 50 mm，8 mm主板包络、电池下方；两只USB-C间距76 mm，三个BTB中心距30 mm。CPU、四颗内存、系统盘、三路导热保护器、接口及四个固定孔等21件原几何不变。
- 592封装、5751原始焊盘对象（含辅助焊盘）、原98网/519赋网焊盘；所有封装与焊盘 UUID、既有赋网和模型不变。删除1560线段、363布线孔、33区域，当前三项均0。
- 393个器件改变位置、角度或板面；69个低高度器件由正面转背面，18个旋转改变；正179件、背413件。按功能重排PD/ EPR、充电、主12V、保护、时钟、EC、辅助稳压及去耦；核心 VRM/CPU/LPDDR热接触与走线预留不作无故迁移。三个启动电源行与四个APU辅助电源行按统一方向排布，F1/F2分别靠近对应充电/时钟保护。
- [正面](renders/A34-placement-front.png) · [背面](renders/A34-placement-back.png) · [斜视](renders/A34-placement-iso.png)。真实KiCad PCB候选装配视图，DNP模型仅为评审可见，不代表实装或电气确认。[全板BOM/坐标](a34-placement-bom.csv) · [变更逐件坐标](a34-placement-delta.csv)。

## 验收

- [实际PCB验收](a34-layout-validation.json)：0物理DRC违规、415未连（清线预期）；同面器件名义实体框最小0.325 mm，新调整件courtyard最小0.18 mm。4组不规则旧courtyard的矩形外包围盒重叠而实际多边形交集为0。
- [实际DRC](a34-layout-drc.json)；[STEP名义检查](a34-layout-fit.json)：393个调整件与25个真实原装配SOLID保守实体盒检查，真实相交0；移动件正面VC名义最小1.27 mm、背面电池名义平面最小0.25 mm，不含制造公差。全板正/背名义平面余量0.9/0.25 mm。
- [源重建](a34-layout-rebuild.json)：`/usr/bin/python3 electrical/mainboard/place.py --output /tmp/a34-rebuild` 以本次原生无铜模板、逐件位置和元数据重建，板与清单逐字节一致，无旧自动布线入口。 `/usr/bin/python3 electrical/mainboard/verify.py` 读回当前实际板；旧 `route_*`、原理图、热图是历史，不代表当前PCB已连接或热放行。完整电气和制造验证未完成。
- 主板保留AMD Ryzen AI 9 HX 470 FP8候选机械模型及DNP焊盘；正式ballmap、96 GB四颗LPDDR5X兼容性、13独立根端口/高速总线等仍未得到真实验证。没有伪造针脚或新的料号。BOM为候选摆放库存，不能采购下板。旧主板铜依赖的热仿真不可作为A34当前热结果。
