# Mac Enclosure Profiles

Mac mini / Mac Studio 的基准外形、曲线源文件和已验收 CAD。这里不放 Storage Mini 主机、主板、硬盘装配或制冷底座。

| 要找的内容 | 入口 |
| --- | --- |
| 直接下载 CAD（STEP / Rhino / SolidWorks） | [Mac mini · 127 mm](releases/v2.0.0-beta.2/mac-mini/) · [Mac Studio · 197 mm](releases/v2.0.0-beta.2/mac-studio/) |
| 8K 对比图及完整交付说明 | [图片](releases/v2.0.0-beta.2/current/) · [发布目录和清单](releases/v2.0.0-beta.2/CONTENTS.md) |
| 原始外观输入 | [Mac mini USDZ](source/data/input/mac-mini-silver.usdz) · [Mac Studio USDZ](source/data/input/mac-studio.usdz) |
| G4、七次 Bézier 推导 | [曲线文档](source/docs/profiles/) |
| 重新生成或修改模型 | [源码说明和运行方式](source/README.md) · [生成入口](source/project.py) |

两款外形各有 G4 / 七次 Bézier 两种表示；每种都有 1 mm 薄片、全高实心体、2 mm 与 3 mm 壁厚空壳。共 16 套几何、48 个 CAD 文件。原始源码 32 个文件保留原目录关系和内容；发布目录保留原有 73 个发布文件与一份索引，以便原样回读。独立上游仓库 [isarmg/mac-mini-studio-house](https://github.com/isarmg/mac-mini-studio-house) 名称不变。

你自己的 128 mm 主机外壳在 [mechanical/enclosure](../mechanical/enclosure/)，压缩机制冷底座在 [cooling-dock](../cooling-dock/)。
