# 上排 E1.S 平转 90°：三只高座直接焊主板
这是一份独立结构验配，不覆盖现行完整装配或 KiCad PCB。上排三盘整体沿 Z 轴转 +90°，插座移到后置 USB-C 对面。上排小板与三条 FPC 从此方案移除；下排盘和下排母座、原主板与外壳的几何保持不变。

| 项目 | 机械假设 |
|---|---|
| 卡边中心 | Z45.60 mm；主板顶面 Z26.80 mm，差 18.80 mm |
| 三只高座 | 中心 X = −32.3、0、+32.3 mm，中距 32.3 mm；直接落板的柱身投影假设为每只 20 × 3.55 mm |
| 上排两侧铜填充 | 随盘位转到左右两侧；两块均热板边缘分别留出高座通道 |
| 均热板 | 新制外形空间方案，不对封口的成品均热板切割；密封边、支撑、接触与实际温升另验 |

## 已复核
- 基线 [50 实体正放 STEP](https://github.com/isarmg/storage-mini/blob/6ddeafdae2b42309797294c5f5cb0b49bd3fecb2/host-assembly/cad/assemblies/storage-mini-upright.stp)。生成的 50 实体 STEP 独立重开；驻留比较中三只高座与壳、上下盘与新铜/罩、现有 KiCad 元器件包络均未出现正体积交叠。高座投影与主板差异小于 0.001 mm²；不是制造边距或锚点批准。
- 外侧两盘在壳内水平退 1.5 mm 的采样点无干涉，2 mm 时撞圆角；中盘退到 3 mm 的采样点无干涉，4 mm 时撞壳。不能以此承诺原壳内水平换盘。
- 推荐壳外把盘与主板总成预先插合，再开盖从上装入：对 0、2、5、10、15、20、25、30 mm 八个 Z 位置检查，主板及其上方随动件对外壳均无交叠。这是离散几何路径，不是连续装配或工具可达性验证。
- 高座是带插口的结构包络；尚无电气端子、真实受力锚点、焊盘、公差、插拔额定行程、Gen5 仿真或冷热循环结论。不要用渲染中的外形下单。

[几何结果 JSON](reports/upper-90-direct-fit.json) · [CadQuery 源码](source/upper_90_direct_fit.py)

```sh
python host-assembly/source/upper_90_direct_fit.py \
  host-assembly/cad/assemblies/storage-mini-upright.stp \
  mainboard/placement/placement-audit.json --out /tmp/storage-mini-90
```
