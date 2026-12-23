# Storage Mini · SM128-L50 外壳文件包

> [P7 开孔底壳](P7/SM128-P7-lower-housing.step) · [P7 合盖](P7/SM128-P7-enclosure.step) · [开孔参数与验证](../../electrical/mainboard/P7.md)。P7 最新外孔 10.00×4.20 mm、R1.20，内侧局部避让；以下则是原始未开孔壳体与顶板。

主机外形仍是 **128 × 128 × 50 mm**。单片铝顶板按 **外壳 G4 内轮廓**制作，外缘四周各收 2 mm，最大外形 **124 × 124 × 2 mm**。装配时顶板在 Z48–50，顶面与壳沿齐平；底壳侧壁延伸到 Z50，内高仍为 46 mm。独立零件以其底面 Z0 为基准。

这是名义几何：顶板轮廓与内壁相合，当前未定义实际配合间隙，未加台阶、紧固件和接口孔。不把此图直接当作投料加工图。

| 文件 | 用途 |
|---|---|
| [SM128-L50-enclosure.FCStd](SM128-L50-enclosure.FCStd) | FreeCAD 原生工程，有底壳挤出、腔体切除和独立顶盖。高度、底厚和盖厚可在 Envelope 调整；宽度和侧壁偏置改生成参数及基线后重新生成曲线。 |
| [SM128-L50-enclosure.step](SM128-L50-enclosure.step) | 装配位置的通用实体，两件独立，顶盖 Z48–50。 |
| [下壳体 STEP](SM128-L50-lower-housing.step) · [顶盖 STEP](SM128-L50-top-lid.step) | 单件 STEP，两个文件单独打开均以各自底面 Z0 为基准；顶板为 124 mm 内轮廓。 |
| [顶板单独 DXF](SM128-L50-top-lid.dxf) · [内外轮廓 DXF](SM128-L50-profiles.dxf) | 毫米，顶板文件只含内轮廓。每圈 8 条七次样条＋4 直段。 |
| [尺寸图 SVG](SM128-L50-dimensions.svg) · [尺寸图 PNG](SM128-L50-dimensions.png) · [爆炸图](SM128-L50-exploded.jpg) | 俯视、中心剖面及按实体网格渲染的外观。爆炸图间距仅用于展示。 |
| [下壳体 STL](SM128-L50-lower-housing.stl) · [顶盖 STL](SM128-L50-top-lid.stl) | 两个封闭网格，适合预览或外形打样；工程几何以 STEP 为准。 |
| [生成源码](source/) · [核验数据](validation.json) · [SHA-256 文件清单](SHA256SUMS) | 可复算来源和导出验收。 |

## 复算和核验

基线：Storage Mini 提交 f2e53be9eff51ef8f0c1caab0fa8dd30565bfa4e 的 `design.json`、`mechanical/geometry.json` 和 `mac-enclosure-profiles/source/print_models/`。ZIP 中包含相同的基线输入和轮廓算法；仓库版脚本直接使用已有文件。运行 `python source/build_shell.py OUT`（FreeCAD 1.0 Python 模块、NumPy、SciPy），再运行 `python source/draw_profiles.py OUT`（ezdxf、NumPy、SciPy）；用 Blender 4.3 `blender -b --python source/render_preview.py -- OUT`生成爆炸图。SVG 可用 Inkscape 导出 PNG。

原生文件重新打开；内嵌版原生文件重新打开校验，核对内轮廓和两个部件的 G4 曲线。三份 STEP 用 FreeCAD 和 CadQuery 各自回读均为有效实体，装配两个实体无体积干涉。原基线 956 个外轮廓点、956 个内轮廓点分别逐点对 CAD 检查；最大偏差约 0.000044 mm，是模型拟合误差，不是制造公差。侧壁 396 点核对为 2 mm 法向偏置。DXF 已重新打开，验证两个闭环、毫米单位和七次样条。STL 是封闭网格。
