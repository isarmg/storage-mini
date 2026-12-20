# Storage Mini 386H：无布线摆件与焊盘研究

打开 [可编辑 KiCad PCB](Storage-Mini-386H-placement.kicad_pcb)。`models/` 应和 PCB 放在同一目录，KiCad 3D 查看器才会加载相对路径模型。原机械板、原电源走线研究板和正式整机 STEP 不变。此板无网名、无铜线、无过孔和覆铜，不是投产或制板数据。

## CPU 位置

386H 封装中心从 (77, 93.5) 移至主板轮廓包围盒的中心 (90, 85) mm，旋转保持 0°。四处内存占位统一放到 CPU 下方，中心距 16 mm，封装体与 CPU 标称最近间隔 3 mm；SSD 和 USB-C 接口及上一版电气焊盘位置不变。此更新仅用于 PCB 摆件；正式整机 STEP 的冷板接触面和压紧结构仍需按新位置复核。

## 实际加入的器件

- 新增 [L1 复位分图](../PD6-L1-PERST.kicad_sch)的 12 个器件（U301–302、R321–326、C321–324），以及 [EPR 防反灌分图](../epr_front/reverse_block/PD6-EPR-Reverse-Block.kicad_sch)的 5 个器件（U401、Q401、C401–403）。新增 16 个有编号焊盘、1 个 MOSFET 机械预留；未把 L1 复位分图复制到其余盘位。主动器件焊盘依据 [TPS3890 DSE0006A](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=25)、[SN74LVC1G97 DBV0006A](https://www.ti.com/lit/ds/sces416o/sces416o.pdf#page=40) 与 [LM74700-Q1 DDF0008A](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf#page=31)。无源件的封装是布局候选，具体料号、额定值和工况余量待定。Q401 仍是台架候选，未画铜焊盘。电池保护板与独立采样验证板不在主板上；CPU/内存稳压器功率级和连接器引脚仍待确认。

- EPR PD 控制器 TPS26750A、TPD4S480 接口保护、TPS26630 输入后的电子保险丝及其参考分图无源件；BQ25756 充电控制器；LM5148 降压控制器；六个盘位独立电子保险丝候选，另在 L1 摆入原分图的无源件。其余 MOSFET、电感、时钟和 EC 的正式电路/料号未在本次定案。
- 铜焊盘以 [TPS26750A RSM0032B](https://www.ti.com/lit/ds/symlink/tps26750a.pdf#page=56)、[TPD4S480 RUK0020B](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf#page=26)、[BQ25756 RRV0036A](https://www.ti.com/lit/ds/symlink/bq25756.pdf#page=81)、[LM5148 RGY0024F](https://www.ti.com/lit/ds/symlink/lm5148.pdf#page=63)、[TPS25947 RPW0010A](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=73) 厂图及 KiCad 的 RGE0024H 库封装为据。部分电阻、电容采用 KiCad 标准封装作布局选型；最终 MPN、温升、额定值、助焊与焊膏开窗未冻结。RPW 的四个 L 形接点以同编号重叠铜矩形实现，暂不输出这些端子及散热焊盘的焊膏和热过孔。
- 386H 的文件为 **原厂尺寸重建的外包络 STEP，不是 Intel 原厂 STEP**。见 [Intel ARK](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html) 的 FCBGA2540、50 × 25 mm；[872188 Rev.002 表 12](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=36) H484 家族焊前锡球底至裸片顶面 1.176 ± 0.090 mm。简化实体高 1.176 mm 用于表现焊前整体厚度，不代表到装配后 PCB 的 Z 高度，也不是裸片/夹紧面。无核实球位，不生成近似球阵或 CPU 焊盘。
- 橙色 12 项为机械预留：4 颗内存、2 个后置竖向 USB-C 安装区域、左侧 3 个上排软板端、右侧 3 个下排直焊区域。三维块只是空间示意，非供应商外壳。内存未冻结封装；后置口在板上按 X 中心距 76.2 mm 保留，未解决实际接座对壳孔的中心高；不拿已知不合适的零件焊盘放进主板。下排直焊仍保留，候选尺寸及整机高度情形见 [卡高审计](../../host-assembly/LOWER-E1S-HEIGHT-AUDIT.md)，不修改冷板或既有主机 STEP。

## 整板分区摆件

见[整板封装核对表](PLACEMENT-COVERAGE.md)。本版补了板控、时钟、闪存、PD 配置 EEPROM、充电功率器件与 20 V／12 V 转换区。带焊盘的候选不等于已定型器件；橙色的电感和接口仍是安装占位。旧装配 STEP 没有被这版 PCB 覆盖。

## 本次验收

KiCad 10.0.8 保存后重新打开。101 个对象中 80 个有电气焊盘，共 608 个按器件计的焊盘编号、667 块铜形状（重复编号的 L 形铜和散热焊盘分形并非新增引脚）。另 21 个只做三维占位/外包络。原板轮廓 240 段完全保留，走线、过孔、敷铜均为 0。默认 DRC 0 错误，101 条库提示是项目内嵌样板封装与尚未登记的库比较警告；见 [摘要](drc-summary.json)。这不代替原理图一致性、完整生产封装、信号完整性或整机净空验证。

复算（PCB 与模型相对位置保持不变）：

```sh
python make_models.py
/usr/bin/python3 place.py
kicad-cli pcb drc --format json --output drc-raw.json Storage-Mini-386H-placement.kicad_pcb
kicad-cli pcb render --side top --rotate '-24,0,10' --zoom .81 --output board-3d.png Storage-Mini-386H-placement.kicad_pcb
```
