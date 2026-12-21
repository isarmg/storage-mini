# SM128-L50 96 GB 共用主板摆件

- [KiCad 10 主板文件](SM128-mainboard.kicad_pcb) · [正面渲染](renders/front.png) · [背面渲染](renders/back.png) · [三维斜视](renders/iso.png) · [接口侧正视](renders/io-face.png)
- 同时下载 `models/`，与板文件保持相对位置；编辑本项目自带的 TI 封装也请保留 `fp-lib-table` 与 `SM128_TI.pretty/`，即可在 KiCad 3D 查看器中查看外形。几何和关键位置可在 `placement.json` 中读出。
- 此文件是摆件板：包含真实板框、通用焊盘、几何占位及正反面，未布线，未授予制板用途。[CPU 原厂球位已核对](ballout/README.md)；U1 板级封装、内存及部分电源与 BTB 仍是摆件。3D 模型是按已有外形信息或标注的预留包络制作，不是器件厂商 STEP 或实物照片。

## 摆放

- 板框沿 G4 外壳内轮廓等距内收 6 mm，最大包络 112×112 mm，1.6 mm PCB 放入整机既定 8 mm 主板区。核心区元件外形名义最高 3.1 mm（正面）、0.5 mm（背面），模型包络为 5.2 mm；边缘直焊旗形 USB-C 高约 9.9 mm，不计入核心区且需另验避让。以上不含冷板接触台、支撑、实际 BTB 叠高和公差。四个定位孔为参考位置，未锁定壳体结构。
- U1 向两组硬盘 BTB 偏移（相对板框中心 X−2 mm、Y−11 mm），50×25 mm [Intel 386H 外形](https://www.intel.com/content/www/us/en/products/sku/245529/intel-core-ultra-9-processor-386h-18m-cache-up-to-4-90-ghz/specifications.html)；CPU 核心供电在右侧，上边留 PCIe 扇出通道，四颗同向内存在下边。正面左侧为 EPR 与充电，右侧为 USB4/DP 与 12 V 降压。背面为 CPU、内存去耦及测试点，靠电池一侧保留既定麦拉隔离。
- 内存目标为 **96 GB LPDDR5X**，U21–U24 各 24 GB、x32、192 Gibit ODP，合计八个 x16 子通道。[Intel 数据手册表 60](https://cdrdv2-public.intel.com/872188/872188-001.pdf#page=157)列出这一档；[Micron MT62F6G32D8DV-020D:B](https://www.micron.com/products/memory/lpddr-components/lpddr5/part-catalog)为密度/总线候选。按每颗 12.4×15×1.5 mm 预留机械空间；Z 为摆件暂定上限，量产封装图、球位、训练及稳定速率继续确认。
- J1/J2 为两硬盘层顶部走线的高速 BTB 位；独立 12 V 线束 J5/J6 不经普通信号排线。J3/J4 为同一主板上的两个侧插直焊旗形 USB-C，中心距 76 mm，不再使用接口副板或 USB 高速排线；设定机械端面 Y=63.4 mm，Z 开孔待确认。左边为 GCT USB4210 包络候选，右边为 24 针旗形目标包络（当前不承诺供应商已认证 40 Gb/s）。J7 在充电侧，用独立载流型 BTB＋厚铜 FPC 接电池包保护板，排线绕板边到电池仓。不新增 PCIe switch。
- CPU/供电/接口绝大多数盘位是几何预留。普通 0402/1206、标准电感、晶振及测试焊盘已在 KiCad 中实体化。BQ25756、时钟和 SPI 的通用封装需与各制造商的精确焊盘图复核。

## 当前验收范围

看的是摆件模型，不是电气 DRC 或可生产性。校验板框在参考外壳内、元件外形在板内、同面实体无重叠、四颗内存、76 mm 接口节距和 8 mm 名义包络。下一步核 CPU 封装装配视图、焊盘和十盘同时枚举，确认内存、硬盘与 USB 连接器图纸，以及冷板接触和安装叠高，再布线。

## 第一批正式铜焊盘与周边摆位

- U6 TPS26750ASRSMR / RSM0032B、U7 TPD4S480RUKR / RUK0020B、U9 LM5149RGYR / RGY0024F：按各自的 TI 铜焊盘图生成封装，明确周边编号与散热焊盘。几何依据：[TPS26750A p.56](https://www.ti.com/lit/ds/symlink/tps26750a.pdf#page=56)、[TPD4S480 p.26](https://www.ti.com/lit/ds/symlink/tpd4s480.pdf#page=26)、[LM5149 p.66](https://www.ti.com/lit/ds/symlink/lm5149.pdf#page=66)。LM5149 顶边和底边焊盘位于 X±0.75 mm，不能按侧边 0.5 mm 节距套用。钢网分窗是初稿；阻焊与散热过孔按制造规则及叠层完善。
- U19 [AT24C256C-SSHL-T](https://www.microchip.com/en-us/product/at24c256c) 是新增的 EPR 配置 EEPROM，32 KiB，标准 SOIC-8，I2Cc 目标地址 0x50；镜像、地址脚及电源接线待转入正式原理图。
- C201–C210、R201–R206 为新增的 16 个实际 0402 摆位：EEPROM、电源与 USB4 去耦，以及 LM5149 自举、反馈、补偿与电流采样滤波。它们还没分配网络，环路取值未定，右侧三个去耦位待按 PS8835、CCG8S 供电分区确认。
- 验证入口：`/usr/bin/python3 electrical/mainboard/verify.py`。除原有机械检查外，读取真实 KiCad 板核对三款 TI 封装的关键坐标、编号、面内铜不重叠、铜与锡膏分离及 EEPROM 8 个焊盘。保留 CPU 到硬盘 BTB 的走线区。此批未改 USB-C 开孔、外壳、盘组选项或电池区。

## 双输入选路与第二轮布局

- USB-C 外电和受保护电池各有独立 LM74800（U20/U25）与一组 100 V 共漏背靠背 MOSFET（QPS1/2 与 QBS1/2）。这是在 USB-C EPR 专用隔离和电池包保护板之后的 **SYS_VIN 选路**，不把两级保护合并，也不改变独立充电回路。按 [LM74800 DRR0012E 铜图](https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf#page=44) 和 [CSD19531Q5A §7.2](https://www.ti.com/lit/ds/symlink/csd19531q5a.pdf#page=10) 制作封装，后者实做同网共漏的带齿铜面；PCB 封装 5 代表封装并联漏极 5–8。
- 新增两组电荷泵/旁路、使能/欠压与过压分压位置。CAP 槽以直流偏置下的有效容量至少 100 nF 为前提。仍需为 48 V 档验证瞬态钳位后不超 LM74800 65 V 工作范围，按功率管 SOA 验浪涌、温升和带载切换；互锁、截止门槛、铜厚、保险和瞬态保护还没有生产定值。不能按 100 V 管额定值推断整个输入支路耐压。
- EEPROM 到 PD 控制器的摆件中心距由约 24.0 mm 减到 12.2 mm；USB4 重定时器到母座的相对纵向距离缩短 2.6 mm，两者外形之间当前名义前后间隔 1.75 mm。重定时器去耦、接口 ESD、CCG8S 去耦和 12 V 反馈滤波一并挪近对应位置；这些是机械间距，不是布线长或信号完整性结果。母座仍保留前版未定边界。
- CPU 到硬盘 BTB 的中央扇出带保持完整，增加自动禁占检查。正反、斜视、接口图仍由同一实际 KiCad 文件重新渲染。现阶段只有摆件、铜焊盘和局部验证，不做量产放行。

[背面去耦实查](ballout/REAR-DECOUPLING.md)以原厂球位和当前摆件同时检查四种未锁定的装配轴向。位置与实际电源球接近程度随轴向变化；板上焊盘数量及位置暂不变。

U14 TPS56637 的 RPA0010A 铜焊盘、阻焊和钢网按 [TI 原厂参考图第 29–30 页](https://www.ti.com/lit/ds/symlink/tps56637.pdf#page=29)生成。8 号 VIN 是一体三齿铜面，6、9 号各用双开窗；读回十个独立铜焊盘。该器件 VIN 工作上限 28 V，只能用在降压后的供电轨，不能接 48 V 原始输入。目前仍未接网或布线。可对照 [正面裸板焊盘](renders/top-copper.png)。

## 充电封装与缺件

U5 BQ25756 按 TI RRV0036A 的铜与钢网实装封装，并摆放 C211–C214；[按功能核对的缺件与占位](COMPONENT-REVIEW.md)。上方整板图为上一批位置图。
U5 电流采样 R215/R216 和差分滤波 C215/C216 已摆盘，尚未布线。

[实机拆解对照：主板双面贴装与屏蔽净空](DOUBLE-SIDED-LAYOUT.md)。当前背面净空以板位和电池分隔的实算为准。
