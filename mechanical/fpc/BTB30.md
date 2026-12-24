# BTB30 · 30 mm 三母座同步间距（现行机械/PCB）

用户要求适当加大三母座间距。以 A26 正式 `75a72fb3` 为机械/电气基线，不改变板框、CPU/内存、三VC、铜桥、12V分路、M.2模组位置或E1.S方案。

- 主板 J1/J8/J2 中心 X = −30/0/+30 mm，Y = −55 mm；硬盘板 J10/J12/J13 X 同步、Y = −55.5 mm。每层只装一只对应母座；三只全显示是临时机械装配预览。120针封装与DNP/无网状态不变。27mm级Courtyard约2.4mm净距；26.6mm实际名义本体间隙由1.4增至3.4mm。
- 主板实际452封装、965铜对象，盘板83封装、742铜对象；仅左右BTB各外移2mm，所有非BTB封装、已有铜、原生边界、填铜面积、相对焊盘和DNP完全保留。两板实际DRC均0违规/0已赋网未连。主板最近实体边3.495mm、最近焊盘3.476mm，盘板实体和焊盘分别2.10/1.81mm。均为名义几何，不是制造公差确认。 [实际回归](../../verification/btb30-regression.json)
- 全栈STEP重新生成、重开359有效实体。三条18mm颈/26mm端宽数据FPC随X同步，最小壳间隙 左/中/右0.319028/0.575/0.319028mm，板、VC、独立铜桥、现存器件、三排线之间查无名义实体重叠。既有三条A26功率柔板竖段与新数据FPC最小0.303171mm、九组相互零重叠；完整局部装配STEP重开53有效实体。[全栈](btb30-stack-fit.json) · [功率/数据局部配合](btb30-power-corridor-fit.json)
- [真实KiCad主板装配图](../../electrical/mainboard/renders/BTB30-populated.png) · [盘板三选位图](../../storage/pcb/renders/BTB30-alternates.png) · [实际全栈图](BTB30-assembled-3d.png)。
- [两套真实 STEP、原始 SHA256](BTB30-CAD.zip) 内含未经几何简化的完整 `BTB30-122-VC-three-bridge-stack.step` 及 `BTB30-front-power-corridors-partial.step`，下载解压即可打开；[校验](BTB30-STEP-SHA256SUMS) 。源码以 design.json 的 30mm 中心距为统一参数，实际验证见 `verification/verify_btb_pitch.py`；`verify_btb30_stack.py` 重建全栈，`check_btb30_power_corridor.py` 从已验证实体重建局部。前端水平电源端接、制造公差、真正 PCIe pinmap/信号完整性、上电均未放行。
