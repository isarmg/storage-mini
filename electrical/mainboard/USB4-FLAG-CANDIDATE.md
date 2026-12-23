# 右侧旗形 USB4 母座候选

> 历史选型记录。当前 [P7](P7.md) 已改为两只 JAE DX07BD24JJ4R1100 横装沉板母座。

> [P3 图纸复核](P3.md)修正了板边基准。5.50 mm 指向前定位孔，孔心 Y = 57.90 mm。参考板边 Y = 61.90 mm，当前试排退至 60.10 mm。J4 已绘出焊盘和孔位，暂禁装。下文保留早期方案。

- Witarea 85.W0028-24-FM1-S1：[厂商产品页](https://www.witacon.com/USB4-Connector/USB4-TYPE-C-24P-Receptacle-Flag-mountSMTCH506-Solder-peg-17mm/) · [厂商尺寸/焊盘图](https://www.witacon.com/files/20250108/EN-W0028-24-FM1-S1-USB-4_0-TYPE-C-24PIN-RECEPTACLE--FLAG-MOUNT-DUAL-ROW-SMT-WITH-BRACKET-CH5_06MM-L14_3MM.pdf)。图纸标 40G，侧插旗形，24 针，双排 SMT，有加强脚。未找到该准确型号的 USB-IF 认证编号或实测 S 参数；不以厂商页面的最高速率替代实板验证。
- 壳体轴向总长 14.30±0.30 mm，接口中心距板面 5.06±0.25 mm，端面外伸约 5.50±0.20 mm。总高图样包含约 1.7 mm 加强脚；板面上方名义包络约 9.83 mm。当前 CAD 仅有摆件外形，不绑定这款的实际焊盘。
- 若仍把母座端面定在 Y=63.4 mm，图纸板边应在约 Y=57.9 mm；现有等距内收板框在 X=38 mm 处约 Y=55.8 mm，缺约 2.1 mm。整板方案可局部延长板边，或重新校核端口后缩及 2 mm 壳体的插头净空；尚未固定板边、壳体孔和冷板让位。
- 14.3 mm 深度没有消除 E1.S 盘板投影重叠。核实实际分段 Z 截面、均热板密封外边界、热态公差、端口拔插和整链路眼图后，再冻结器件和 PCB。
