# Storage Mini

**main 唯一设计：104 × 104 × 32 mm，14 块竖装 M.2 2280，盘尾双 USB‑C。** 壁厚 2 mm；无电池；不放 PCIe 交换芯片。按 386H 暂定 12 盘直连、2 盘位机械预留；14 盘同时直连仍是平台选型门槛。CPU 暂按 Intel Core Ultra 9 386H；主板机械外形 88 × 26 × 1.6 mm。机内连线走盘组上方，左右侧板采用 FPC 两端 BTB、高电流另走独立线束。旧版及原工程留在 [归档分支](https://github.com/isarmg/storage-mini/tree/archive/e1s-main-before-104)，不在 main 并列维护。

| 内容 | 文件 |
|---|---|
| 整机三视及上侧高速排线 | [机械图](mechanical/drawings/layout.png) · [机械重建与关键间隙](mechanical/README.md) |
| 主板正反面 | [双面正视图](mechanical/drawings/mainboard.png) · [主板设计与端口表](mainboard/DESIGN.md) |
| 双 USB-C 副板 | [两块副板正视图](mechanical/drawings/usb-c.png) · [PD、电源及高速电路](io/DESIGN.md) |
| 元器件选择与缺口 | [BOM 工程候选](BOM.csv) · [验证矩阵](verification/README.md) |
| 主要约束 | [唯一配置](design.json) |

电路处于方案与选型阶段。已有外形、名义间隙复算、子系统电路结构及端口配置；尚无这套 104 mm 版的可生产 KiCad 网表、布线、PCB、Gerber 或实测报告。48 V / 5 A 是受电上限候选，不是连续整机额定；不应以图上器件外框作为验配或以料表作为采购清单。

```sh
python -m unittest discover -s verification -v
python verification/power_budget.py
cd mechanical/source
python draw104_front_c_board_back08.py
python draw104_board_system_views.py
```

图像再生另外需要 Python Pillow 和 Noto Sans CJK 字体；尺寸和功耗单测只需 Python 3.10+ 标准库。
