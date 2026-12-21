from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
import json
p=Path(__file__).parent
j=json.loads((p/'geometry.json').read_text());cfg=json.loads((p.parent/'design.json').read_text())
im=Image.new('RGB',(1500,1260),'#edf3f6');d=ImageDraw.Draw(im)
ink='#17394a';gray='#4e6c7d';wall='#bfd2dd';edge='#92adbc';pale='#f6fafa';green='#197f73';blue='#365f95';purple='#835aa0';amber='#b77546'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=2)
def t(x,y,s,n=23,b=0,c=ink,a='la'):
 d.text((x,y),s,font=font(n,b),fill=c,anchor=a)
def panel(r):
 d.rounded_rectangle(r,18,fill='white',outline='#d1e0e7',width=2)
def P(x,y,O):return O[0]+4.0*x,O[1]-4.0*y
def card(x,y,w,h,O):return (*P(x-w/2,y+h/2,O),*P(x+w/2,y-h/2,O))
def outline(O):
 for k,c in [('outer',wall),('inner',pale)]:
  pp=[P(x,y,O) for x,y in j[k]]
  d.polygon(pp,fill=c);d.line(pp+[pp[0]],fill=edge,width=2)
def diagram(group,O,body,col):
 outline(O)
 for i,item in enumerate(j[group],1):
  x,y=item['center'];w,h=item['size']
  d.rounded_rectangle(card(x,y,w,h,O),4,fill='#d9eceb',outline='#9bbcbf',width=1)
  a,b=body if w>=h else body[::-1]
  if group=='m2':
   if w>=h: dx,dy=x+2,y; conn=card(x-w/2+3.5,y,7,22,O)
   else: dx,dy=x,y-2; conn=card(x,y+h/2-3.5,22,7,O)
  else:
   dx,dy=x-(w-a)/2,y
   conn=card(x+w/2-1.5-9.25/2,y,9.25,24.03,O)
   d.rectangle(card(x+w/2-.75,y,1.5,26,O),fill='#556f90')
  d.rounded_rectangle(card(dx,dy,a,b,O),4,fill=col)
  d.rectangle(conn,fill='#e0a444',outline='#8d5b1b',width=1)
  t(*P(dx,dy,O),str(i),23,1,'white','mm')
def bolt(k,r,txt):
 x,y=r
 d.rectangle((x,y,x+20,y+20),fill=k)
 t(x+30,y-3,txt,20,1)
t(45,28,'Storage Mini｜两种硬盘板排布',46,1)
t(47,94,'同一个 128 × 128 × 50 mm 主机平台  ·  双层平放  ·  每次选一种硬盘板',25,0,gray)
for r in ((34,145,737,811),(761,145,1466,811),(34,833,1466,1208)):panel(r)
t(63,164,'A  M.2 2280｜每层 5 块，共 10 块',28,1,green)
t(790,164,'B  E1.S 5.9 mm｜每层平面 3 块，共 6 位',26,1,blue)
a=(383,460);b=(1113,460)
diagram('m2',a,(80,22),green);diagram('e1s',b,(111.49,31.5),blue)
t(384,744,'四横的母座在左端；旋转盘的母座在上端',21,1,green,'mm')
t(384,778,'88 × 24 mm／槽；安费诺 1.88 mm 下沉座候选',20,0,gray,'mm')
t(1115,744,'1C 母座在右端，橙色为插合位置占位',21,1,blue,'mm')
t(1115,778,'端部夹板式 1C 候选；Z 向仍须核对',20,0,gray,'mm')
t(63,850,'共用侧剖｜底置电池，双 3 mm 均热板',28,1)
z=0; f=1171;s=5.0
layers=[(2,wall,'底壳'),(19,purple,'电池层 19 mm'),(1,'#a8bac6','麦拉片分隔 1 mm'),(8,blue,'主板区 8 mm'),(3,amber,'下均热板 3 mm'),(6,green,'下硬盘层 6 mm'),(3,amber,'上均热板 3 mm'),(6,green,'上硬盘层 6 mm'),(2,wall,'顶壳')]
assert sum(h for h,_,__ in layers)==50
for h,c,txt in layers:
 y=f-(z+h)*s;d.rectangle((78,y,708,f-z*s),fill=c)
 if h>=6:t(392,f-(z+h/2)*s,txt,21,1,'white','mm')
 z+=h
for x in (78,702):d.rectangle((x,f-50*s,x+6,f),fill=wall)
for x,k,l in [(741,0,50),(865,2,48)]:
 d.line((x,f-l*s,x,f-k*s),fill=gray,width=2)
 for y in (f-l*s,f-k*s):d.line((x-6,y,x+6,y),fill=gray,width=2)
 t(x+11,(f-l*s+f-k*s)/2,'50 mm' if x==741 else '46 mm 内高',19,1,gray,'lm')
bolt(amber,(1020,928),'均热板两片，各 3 mm')
bolt('#a8bac6',(1020,967),'主板与电池之间 1 mm（含麦拉片）')
t(1020,1015,'46 mm 内高已全部分配，无额外余量。',20,1,ink)
t(1020,1060,'下层 SSD 两面接两块均热板。',20,0,gray)
t(1020,1096,'上层底面接均热板，顶面接壳盖。',20,0,gray)
t(1020,1132,'导热垫、PCB 开窗均计入层高。',20,0,gray)
t(45,1219,'橙色为母座。E1.S 的 116.5 mm 盘位包络须通过实物插合复核；母座区不能沿用 M.2 的 6 mm 净高。',18,0,gray)
im.quantize(colors=112,dither=Image.Dither.NONE).save(p/'layout.png',optimize=True)
