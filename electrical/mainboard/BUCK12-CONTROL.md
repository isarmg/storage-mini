# U9 12 V 降压：已布的自举与驱动旁路

这是 SM128-L50 主板上第一批实际连接的铜线。按 [LM5149 引脚表](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=4) 与 [TI EVM 图 7-1](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=15) 对照之后，在同一块 KiCad PCB 上完成：

| 位号 | 连接 | 实际布线状态 |
|---|---|---|
| C205，100 nF；TDK CGA2B3X7R1H104K050BB | U9 15 CBOOT → C205.2；U9 14 SW → C205.1 | 两段功能连接，F.Cu，分别 1.445 mm。SW 不接地。 |
| C204，4.7 µF 10 V X7R；Murata GRM188Z71A475ME15D | U9 9 VCC → C204.2；U9 10 PGND → C204.1 | 0603，F.Cu，分别 2.275 / 1.860 mm。 |
| C207，100 nF；同 C205 | U9 8 VDDA → C207.1；C207.2 接 GND | 已加网络，铜线未布。 |
| R203，49.9 kΩ ±1%，0402 | U9 6 FB 经 R203 至 VDDA | 已加网络，铜线未布。用[数据手册表 8-1](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=20)的固定 12 V 模式；移除原来外部分压的下臂 R204。固定模式不是 EVM 默认装配的外部分压。 |

每个已完成连接由三段 0.22 mm 顶层铜组成，共 12 段，没有跳层。U9 7 AGND、10 PGND 和 25 散热焊盘分配 GND，回流和散热铜尚未成形；定版需按 TI 建议在芯片下方处理模拟/功率地。VOUT 检测、MOSFET、SW 功率铜面、输入/输出滤波、限流、环路补偿和控制线不是本次完成项。C204 使用 EVM C25 的料号；有效容量、瞬态和实际启动仍要测。[原厂 BOM](https://www.ti.com/lit/ug/snvu820/snvu820.pdf#page=16)

## 实测文件检查（非上电测试）

- KiCad 10.0.8 重新打开 PCB：207 个摆位、666 个焊盘对象、6 个已定义局部网络、12 个铜线对象。脚本验证连接的起终焊盘、网络、层、线宽、连续性，并检查芯片脚号及装配边界。主板边框、USB-C、CPU、内存和电池夹层位置不变。
- 运行 `python3 electrical/mainboard/verify.py`，再执行 `kicad-cli pcb drc --all-track-errors --format json -o drc.json electrical/mainboard/SM128-mainboard.kicad_pcb`。U9 与本批搬动的 12 V 区器件，局部没有间距、短路、焊罩或丝印违规；整板仍有 59 条既有 DRC 报告项（21 错误/38 警告）和此处 6 条有意未布的连接，**不能投板**。
- [新版 KiCad 正面渲染](renders/front.png)。布线以 PCB 的 F.Cu 层为准，3D 正视图不直接显示阻焊下面的铜。
