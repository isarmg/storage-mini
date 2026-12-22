# 386H 原厂球位核验

[Intel 公开资料库 872188](https://www.intel.com/content/www/us/en/content-details/872188/intel-core-ultra-series-3-processor-datasheet-volume-1-of-2.html) → [PDF Rev. 002，§1.6 第 25 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=25) → 附件 `872188-001_Ballout.xlsx`。PDF 是 Rev. 002，附件沿用 001 文件名。原文件不重复入库，完整 SHA-256 在 [audit.json](audit.json)。

[球位图](ball-centers.png) 按原表 X/Y 坐标绘制。Pinlist 与 Ballmap 的 **2,540 个球位标签全部相符**，2,538 个信号名逐字相符，另两个只是 Pinlist 多了 H484 专用时钟请求脚的注释。最外球中心跨度为 **48.88 × 23.88 mm**，最小中心距 **0.62 mm**，与 [Intel 386H 的 50 × 25 mm FCBGA2540](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html) 以及 PDF 表 12 相符。工作簿前言却写 37.5 × 30.2 mm BGA2114，与两个数据页及 PDF 冲突，不能拿前言尺寸生成封装。

## 能直接用于设计的结论

- 20 条 PCIe lane 的成对 TX/RX 球位按 A/B/C/D 分为 4/4/4/8，球位存在不等于物理接口在固件中已启用。原 10 盘设想曾按 **A 组 4×Gen4 x1 + C 组 1×Gen5 x4** 给一层、**B 组 4×Gen4 x1 + D 的一个 Gen5 x4** 给另一层；这只是各组的名义模式，合计 10 个根端口超过原厂同时启用上限，不能签发为布线方案。A1 作为 SSD 使用时不启用复用 GbE。
- **同时枚举上限已在原厂公开文字中确认**：Rev.002 [§1.10.2 第 30 页](https://cdrdv2-public.intel.com/872188/872188-002.pdf#page=30) 的 H484 段明确规定关闭 GbE 时同时最多 9 个 PCIe 根端口，开启时 8 个；与第 182 页表 76 一致。图 21 和 ARK 的分组拆分与 RP 编号不是并发能力保证。没有证据支持 10 盘直接同时启用；加上板载 PCIe 系统盘 U26 更需 11 端口。保持 5+5 机械盘位；原 386H 不带交换芯片的受支持目标至多 8 个可换盘 + 1 个板载盘（GbE 关闭，未验证其它 PCIe 端点占用、具体 BIOS）。见 [端口预算与核查](ROOT-PORT-LIMIT.md)。
- 实机放行须用 386H 对应 BIOS 下的 PCIe 配置表，按不超过原厂上限的候选配置确认所有目标端点同时枚举；记录实际 BDF、端口号、协商速率和宽度。冷启动、温重启和唤醒均验证，不把编号或单独测试各控制器当作全盘通过。
- 球位中心和上下或左右的装配视图是两个问题。芯片的标记方位、板视图镜像、焊盘直径/阻焊/钢网及 BGA 扇出叠层仍待原厂工程图或规范。U1 当前只保留外形；本图点径只是显示，不是制造焊盘。96 GB 的 Micron 球位、内存等长、训练与电源时序仍需独立核验。

## 复算

```bash
pdfdetach -save 1 -o 872188-001_Ballout.xlsx 872188-002.pdf
python audit.py 872188-001_Ballout.xlsx --report audit.json --image ball-centers.png
```

用 Python 的 openpyxl 打开两工作表；生成图片时另需 Pillow 和 Noto Sans CJK 字体。校验器拒绝其它文件哈希，不继承未经核验的新版坐标。
