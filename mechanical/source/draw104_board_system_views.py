from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from functools import lru_cache
import json,math
j=json.loads(Path('base-layout.json').read_text())
bg='#eaf1f6'; white='#ffffff'; ink='#172f42'; note='#4d687d'; navy='#21415a'; board='#284e67'; blue='#2f6098'; green='#157665'; pur='#714b8b'; orange='#a94f13'; pale='#e9f3fb'
@lru_cache(None)
def font(n,b): return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=2)
def start(title,sub,h):
 global im,d
 im=Image.new('RGB',(1540,h),bg);d=ImageDraw.Draw(im)
 t(48,26,title,44,1);t(50,91,sub,24,0,note)
def t(x,y,s,n=23,b=0,c=ink,a='la'):
 d.text((x,y),s,font=font(n,b),fill=c,anchor=a)
def box(r,fill=white,stroke='#cfdee7',rad=16,w=2):
 d.rounded_rectangle(r,rad,fill=fill,outline=stroke,width=w)
def arrow(p,q,c=note,w=3):
 x,y=p;X,Y=q;a=math.atan2(Y-y,X-x)
 d.line((x,y,X,Y),fill=c,width=w)
 d.polygon([(X,Y),(X-11*math.cos(a)+4*math.sin(a),Y-11*math.sin(a)-4*math.cos(a)),(X-11*math.cos(a)-4*math.sin(a),Y-11*math.sin(a)+4*math.cos(a))],fill=c)
def dim(p,q,s):
 arrow(p,q);arrow(q,p);t((p[0]+q[0])/2,(p[1]+q[1])/2-14,s,19,1,note,'mm')
def dot(x,y,r,c):
 d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def areas(x,y,heading,lines,c):
 t(x,y,heading,22,1,c)
 for i,s in enumerate(lines):t(x,y+34+i*30,s,20,0,note)
def front(x,z,ox,oy,s):return ox+s*x,oy-s*z
def part(x0,x1,z0,z1,ox,oy,s,color,out=None):
 d.rectangle((*front(x0,z1,ox,oy,s),*front(x1,z0,ox,oy,s)),fill=color,outline=out,width=2 if out else 0)
def block(r,title,cap,fill,stroke):
 box(r,fill,stroke,10)
 x=(r[0]+r[2])/2
 t(x,r[1]+22,title,22,1,stroke,'mm')
 t(x,r[1]+53,cap,17,0,note,'mm')
def lane(p,q,c):
 x,y=p;X,Y=q
 for i in range(0,40,2):
  d.line((x+(X-x)*i/40,y+(Y-y)*i/40,x+(X-x)*(i+1)/40,y+(Y-y)*(i+1)/40),fill=c,width=3)
start('Storage Mini｜主板正视图','104 × 104 × 32 mm  ·  14 块 M.2 2280  ·  主板后移 0.8 mm  ·  机械尺寸与电路分区',1205)
box((33,143,1507,695));box((33,712,1507,1160))
t(60,163,'01  朝后壳面｜CPU、内存与供电',28,1)
ox=622;oy=559;s=10
part(-44,44,3,29,ox,oy,s,board)
dim(front(-44,32,ox,oy,s),front(44,32,ox,oy,s),'88 mm')
part(-25,25,3.5,28.5,ox,oy,s,'#d5e7f2')
t(ox,378,'Intel Core Ultra 9 386H',31,1,ink,'mm')
t(ox,417,'50 × 25 mm 封装',21,0,note,'mm')
part(-42,-27,8.5,23.5,ox,oy,s,'#e5d9ed',pur)
t(277,385,'内存',24,1,pur,'mm');t(277,418,'LPDDR5X',18,0,pur,'mm')
part(26,42,6,26,ox,oy,s,'#f9e8d7',orange)
t(963,377,'电源区',24,1,orange,'mm');t(963,412,'约 16 × 20 mm',17,0,orange,'mm')
areas(1159,260,'中央', ['CPU 顶面接散热件','不叠副板'],blue)
areas(1159,357,'左侧占位',['一颗内存＋就近去耦','容量、走线待核对'],pur)
areas(1159,457,'右侧占位',['CPU VRM／时序管理','大功率前级尚未落位'],orange)
t(180,570,'主板 88 × 26 × 1.6 mm｜CPU 区贴冷板｜板角到后壳最窄约 0.97 mm',22,0,note)
t(180,616,'标出的是预留位置，不表示降压电感、MOSFET、内存及其布线都已排下。',20,0,note)
t(60,735,'02  朝盘组面｜14 个 M.2 母座与高速线路',28,1)
bx=622;by=1078;sc=10
part(-44,44,3,29,bx,by,sc,board)
for i in range(14):
 r=j['xy'][f'port{i}']; x=(r[0]+r[1])/2
 part(r[0],r[1],6,24,bx,by,sc,'#4f8b84' if i<12 else '#718391')
 t(*front(x,15,bx,by,sc),str(i+1),17,1,white,'mm')
for x in [-31,31]:
 xx,zz=front(x,27,bx,by,sc);dot(xx,zz,5,'#f4b480')
t(1147,783,'高速与控制',22,1,blue)
t(1147,824,'USB4／雷电：独立上侧排线',20,0,note)
t(1147,856,'PCIe：12 盘直连＋2 位预留',20,0,note)
t(1147,888,'不装交换芯片；预留位不接数据',20,0,note)
t(1147,928,'REFCLK／PERST#／CLKREQ#',19,0,note)
t(1147,960,'需按端口实现；图中未布线',20,0,note)
t(182,1080,'已连接盘位独立 3.3 V 开关、限流／软启动；分组错峰上电。',21,0,note)
t(182,1118,'母座轴向占位 6.3 mm；不能用这张图替代实际插合检查或信号完整性验证。',20,0,note)
t(48,1174,'实色方块为尺寸已知或名义边界；浅色分区、端口位置与高速方案仍属工程占位。',17,0,note)
im.save('../drawings/mainboard.png')
start('Storage Mini｜两块 USB‑C 副板正视图','从盘尾外侧看  ·  图示左边供电、右边高速数据  ·  两口竖直，中心距 64 mm',1325)
box((34,143,1505,368))
t(60,161,'01  外壳与母座定位',28,1)
box((407,216,1133,321),'#d9e6ed','#9eb6c4',24)
for xp in (547,993):
 box((xp-12,237,xp+12,299),port:='#28485e',port,11)
 d.line((xp,246,xp,289),fill='#b5cbd8',width=2)
dim((547,228),(993,228),'64 mm')
t(395,266,'电源口',22,1,orange,'rm');t(1147,266,'数据口',22,1,blue,'lm')
t(770,341,'开孔目标 4.2 × 9.5 mm｜Z16 居中｜母座轴向目标 ≤6.2 mm、PCB 0.8 mm',20,0,note,'mm')
box((34,385,760,856));box((778,385,1505,856))
t(61,407,'02  电源副板｜面向壳内',28,1,orange)
t(804,407,'03  高速数据副板｜面向壳内',28,1,blue)
for x0,ty,cap,col in [(61,'USB‑C 电源母座','EPR 受电口；短母座未选定',orange),(804,'USB‑C 数据母座','原生 USB4／雷电路由候选',blue)]:
    block((x0,468,x0+666,541),ty,cap,'#f5f8fb',col)
    arrow((x0+333,543),(x0+333,559),col)
block((61,564,727,635),'CC／PD 协商＋端口保护','TPS26750＋外部 EPR 保护是候选参考', '#fcf1e6',orange)
block((804,564,1470,635),'CC／方向检测＋低电容 ESD','检测正反插，机壳屏蔽就近回地', '#e9f2fb',blue)
arrow((394,637),(394,651),orange);arrow((1137,637),(1137,651),blue)
block((61,656,727,731),'VBUS 保护与通断','外部功率开关、过压／过流、反灌、浪涌、放电','#fcf1e6',orange)
block((804,656,1470,731),'高速差分线＋USB 2.0／边带','短受控阻抗 FPC 或微同轴；按需配复用／重定时','#e9f2fb',blue)
arrow((394,733),(394,750),orange);arrow((1137,733),(1137,750),blue)
t(394,770,'独立 VBUS/GND 线束 → 主板降压区',22,1,orange,'mm')
t(1137,770,'沿硬盘上方夹层 → 主板 USB4 控制器',22,1,blue,'mm')
t(394,813,'未协商足够功率前，默认不启动整机负载。',19,0,note,'mm')
t(1137,813,'外设 VBUS 单独限流；DP 视频走数据口，待确认。',19,0,note,'mm')
box((34,874,1505,1090))
t(59,893,'04  副板摆位草案｜器件与出线沿母座侧边排开',27,1)
for left,col,one,two,link in [(75,orange,'PD／CC 保护','VBUS 功率开关','独立电源线束'),(810,blue,'低电容 ESD','方向检测／复用','高速排线')]:
    box((left,940,left+645,1043),'#f4f7fb',col,14,2)
    box((left+23,957,left+48,1022),port,port,10)
    t(left+62,970,'短母座',19,1,ink)
    t(left+184,968,one,21,1,col)
    t(left+184,1004,two,19,0,note)
    d.line((left+358,991,left+401,991),fill=col,width=2)
    arrow((left+387,991),(left+412,991),col)
    t(left+427,982,link,19,1,col)
t(770,1064,'实际板框待定；此处横向展开，不代表已通过圆角和散热件干涉检查。',18,0,note,'mm')
box((34,1102,1505,1298))
t(59,1124,'05  电源链路｜含 48 V 输入的候选架构',27,1)
t(60,1168,'PD 受电 → 保护后 VBUS → 48→12 V 前级 → CPU VRM、LPDDR5X 电源、SSD 3.3 V、系统待机电源',22,1,orange)
t(60,1220,'两块副板的电路块不按物理比例；母座后方余量极小，芯片和功率器件不能默认堆在母座背后。',20,0,note)
t(60,1260,'尚未确认：短母座的 USB4／EPR 额定、前级降压散热、排线折弯与带宽。',20,0,note)
im.save('../drawings/usb-c.png')
