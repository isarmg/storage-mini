from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import atan2,cos,sin
import json
j=json.loads(Path('base-layout.json').read_text())
jxy=j['xy']; delta=.8
for k in ['board','cpu']:
    jxy[k]=[jxy[k][0],jxy[k][1],jxy[k][2]+delta,jxy[k][3]+delta]
for i in range(14):
    jxy[f'port{i}'][3]+=delta
tail=jxy['drive0'][2]; yb=jxy['board'][2]; yo=-51.802875
new_gap=j['board_min_gap']-delta
assert .96<new_gap<.98
print('board minimum gap',new_gap,'socket nominal reach',yb-jxy['drive0'][3])
im=Image.new('RGB',(1500,1032),'#edf3f6');d=ImageDraw.Draw(im)
ink='#163747'; grey='#506d7f'; wall='#c6d6df'; edge='#90adbe'; pale='#f3f8fa'; drive='#24887b'; board='#38629c'; chip='#77548f'; copper='#c98756'; cable='#b25316'; white='white'; port='#2c4a60'
def T(x,y,s,n=22,b=False,c=ink,a='la'):
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=2)
 d.text((x,y),s,font=f,fill=c,anchor=a)
def panel(r):
 d.rounded_rectangle(r,18,fill=white,outline='#d2dfe6',width=2)
def arrow(p,q,c=grey):
 x,y=p; X,Y=q;a=atan2(Y-y,X-x);d.line((x,y,X,Y),fill=c,width=2)
 d.polygon([(X,Y),(X-10*cos(a)+4*sin(a),Y-10*sin(a)-4*cos(a)),(X-10*cos(a)-4*sin(a),Y-10*sin(a)+4*cos(a))],fill=c)
def dim(p,q,s,dy=-15,c=grey):
 arrow(p,q,c);arrow(q,p,c);T((p[0]+q[0])/2,(p[1]+q[1])/2+dy,s,21,True,c,'mm')
def rect(tp,a,b,c,e,color):
 d.rectangle((*tp(a,e),*tp(b,c)),fill=color)
def dash(p,q,col,w=4,n=28):
 x,y=p;X,Y=q
 for i in range(0,n,2):
  d.line((x+(X-x)*i/n,y+(Y-y)*i/n,x+(X-x)*(i+1)/n,y+(Y-y)*(i+1)/n),fill=col,width=w)
T(43,29,'Storage Mini｜短 USB‑C 移到盘尾侧',44,True)
T(46,95,'104 × 104 × 32 mm  ·  主板向后移 0.8 mm  ·  盘尾双口不变',24,False,grey)
for b in ((34,151,756,930),(777,151,1466,493),(777,512,1466,930)):panel(b)
T(61,175,'01  俯视｜上盖隐藏，排线画在盘组上方',27,True)
T(801,175,'02  盘尾外观｜两个竖直开孔',27,True)
T(801,537,'03  沿一个接口中心剖开',27,True)
def plan(x,y):return (397+5.75*x,565-5.75*y)
for key,color in [('outline_xy',wall),('inner_outline_xy',pale)]:
 pp=[plan(x,y) for x,y in j[key]];d.polygon(pp,fill=color);d.line(pp+[pp[0]],fill=edge,width=2)
for pp in j['side_fins_xy']:d.polygon([plan(x,y) for x,y in pp],fill=copper)
for i in range(14):
 a,b,c,e=jxy[f'drive{i}'];rect(plan,a,b,c,e,drive);T(*plan((a+b)/2,-3),str(i+1),15,True,white,'mm')
 if f'port{i}' in jxy:rect(plan,*jxy[f'port{i}'],port)
rect(plan,*jxy['board'],board);rect(plan,*jxy['cpu'],chip)
for x in (-32,32):
 rect(plan,x-1.845,x+1.845,yo,yo+6.2,port)
 rect(plan,x-3,x+3,yo+6.2,yo+7.0,board)
 dash(plan(x,yo+7.0),plan(x,yb),cable,5,n=48)
T(396,235,'后侧｜主板和 CPU 向上移 0.8 mm',22,True,board,'ma')
T(396,891,'盘尾侧｜双短母座，各用一块小板',22,True,board,'ma')
def face(x,z):return (1124+5.9*x,436-5.9*z)
d.rounded_rectangle((*face(-52,32),*face(52,0)),29,fill='#d8e4ec',outline=edge,width=2)
for x in (-32,32):
 d.rounded_rectangle((*face(x-2.1,20.75),*face(x+2.1,11.25)),11,fill=port)
 d.line((*face(x,12.5),*face(x,19.5)),fill='#aec3cf',width=2)
dim(face(-32,34.4),face(32,34.4),'64 mm',-12)
T(1123,456,'开孔 4.2 × 9.5 mm｜中心高度 16 mm',20,False,grey,'ma')
def sec(y,z):return (1123+5.6*y,809-5.6*z)
rect(sec,-52,52,0,32,wall);rect(sec,-50,50,2,30,pale)
rect(sec,tail,jxy['drive0'][3],5,27,drive)
rect(sec,yo,yo+6.2,11.5,20.5,port)
rect(sec,yo+6.2,yo+7.0,10,23,board)
rect(sec,jxy['drive0'][3],yb,11.5,20.5,port)
rect(sec,yb,jxy['board'][3],3,29,board)
T(1123,742,'M.2 与两侧散热片保持原位',21,True,white,'mm')
dash(sec(yo+7.0,22),sec(-44.5,28.6),cable,4,10)
dash(sec(-44.5,28.6),sec(yb,28.6),cable,4,46)
T(1102,602,'候选走线：沿盘顶上方约 3 mm 的夹层回主板',20,True,cable,'ma')
arrow((1103,631),sec(0,28.6),cable)
T(1106,843,'最窄 7.45 mm：母座目标 ≤6.2 mm＋小板 0.8 mm',20,True,ink,'ma')
T(1106,884,'上图画的是占位，短母座料号与排线折弯仍待验配。',19,False,grey,'ma')
for x,c,s in [(49,drive,'M.2'),(208,copper,'原侧散热片'),(421,board,'PCB'),(572,cable,'高速排线候选路线')]:
 d.rounded_rectangle((x,961,x+23,984),4,fill=c);T(x+36,956,s,21)
T(49,1000,'PCB 离后壳最窄约 0.97 mm；M.2 母座所需轴向占位 6.3 mm，尚待实件验配。',17,False,grey)
im.save('../drawings/layout.png')
