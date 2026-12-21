# 386H 原厂球位核验

[Intel 公开资料库 872188](https://www.intel.com/content/www/us/en/content-details/872188/intel-core-ultra-series-3-processor-datasheet-volume-1-of-2.html) → [PDF Rev. 002，§1.6 第 25 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=25) → 附件 `872188-001_Ballout.xlsx`。PDF 是 Rev. 002，附件沿用 001 文件名。原文件不重复入库，完整 SHA-256 在 [audit.json](audit.json)。

[球位图](ball-centers.png) 按原表 X/Y 坐标绘制。Pinlist 与 Ballmap 的 **2,540 个球位标签全部相符**，2,538 个信号名逐字相符，另两个只是 Pinlist 多了 H484 专用时钟请求脚的注释。最外球中心跨度为 **48.88 × 23.88 mm**，最小中心距 **0.62 mm**，与 [Intel 386H 的 50 × 25 mm FCBGA2540](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html) 以及 PDF 表 12 相符。工作簿前言却写 37.5 × 30.2 mm BGA2114，与两个数据页及 PDF 冲突，不能拿前言尺寸生成封装。

## 能直接用于设计的结论

- 20 条 PCIe lane 的成对 TX/RX 球位按 A/B/C/D 分为 4/4/4/8，球位存在不等于物理接口在固件中已启用。建议原 10 盘构型保留 **A 组 4×Gen4 x1 + C 组 1×Gen5 x4** 给一层、**B 组 4×Gen4 x1 + D 的一个 Gen5 x4** 给另一层；完整通道分配仍需依固件配置核对，A1 作为 SSD 使用时不启用复用 GbE。
- **先核同时枚举上限**：PDF 表 76（第 182 页）H484 的设备数写 **9**。图 21（第 184 页）及 386H ARK 展示各组拆分，图中列出 RP1–RP12，但编号列表不足以证明可同时启用 10 个 NVMe。原每层 5 盘的机械构型保留；10 盘直连作为待验目标，不据图布最终板。若确认上限为 9，现有构型只能考虑 5+4 的装盘/启用方案，或另议平台；不改成带交换芯片。
- 实机放行须用 386H 对应 BIOS 下的 PCIe 配置表，逐一确认两组四路 x1 和两组 x4 是否能同时枚举；记录实际 BDF、端口号、协商速率和宽度。冷启动、温重启和唤醒均验证，不把编号或单独测试各控制器当作全盘通过。
- 球位中心和上下或左右的装配视图是两个问题。芯片的标记方位、板视图镜像、焊盘直径/阻焊/钢网及 BGA 扇出叠层仍待原厂工程图或规范。U1 当前只保留外形；本图点径只是显示，不是制造焊盘。96 GB 的 Micron 球位、内存等长、训练与电源时序仍需独立核验。

## 复算

```bash
pdfdetach -save 1 -o 872188-001_Ballout.xlsx 872188-002.pdf
python audit.py 872188-001_Ballout.xlsx --report audit.json --image ball-centers.png
```

用 Python 的 openpyxl 打开两工作表；生成图片时另需 Pillow 和 Noto Sans CJK 字体。校验器拒绝其它文件哈希，不继承未经核验的新版坐标。
