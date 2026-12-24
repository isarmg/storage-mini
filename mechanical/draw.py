"""Current A6 M.2 layout, actual KiCad contour + nominal stack configuration."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
P=Path(__file__).resolve().parent
G=json.loads((P/'geometry.json').read_text());D=json.loads((P.parent/'design.json').read_text())
A=json.loads((P.parent/'storage/pcb/m2-a6-native-geometry.json').read_text())['flattened_KiCad_contours']
im=Image.new('RGB',(1600,1000),'#eef3f5');d=ImageDraw.Draw(im)
ink='#193746';sub='#4f6673';green='#267960';orange='#c97930';light='#c2d5df';blue='#426c9e';purple='#825da7'
font=lambda n,b=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=2)
def text(x,y,s,n=23,b=False,c=ink,a='la'):d.text((x,y),s,font=font(n,b),fill=c,anchor=a)
def panel(q):d.rounded_rectangle(q,20,fill='white',outline='#d0dfe4',width=2)
text(44,28,'Storage Mini  ·  A6 三层四盘布局',43,True)
text(46,90,'128 × 128 × 50 mm  /  12 块 M.2  /  PCB 97 × 122 mm',26,False,sub)
panel((28,142,802,943));panel((820,142,1572,943))
text(58,165,'单层俯视（实际PCB轮廓）',30,True)
O=(406,533);S=4.95
def pt(x,y):return (O[0]+x*S,O[1]+y*S)
def poly(q,c):d.polygon([pt(*x) for x in q],fill=c)
def rect(x0,y0,x1,y1,c):d.rectangle((*pt(x0,y0),*pt(x1,y1)),fill=c)
poly(G['outer'],light);poly(G['inner'],'#f8fafb');poly(A['outer'],green)
for h in A['holes']:poly(h,'#f8fafb')
for i,g in enumerate(G['m2'],1):
 x,y=g['center'];w,h=g['size']
 d.rounded_rectangle((*pt(x-w/2,y-h/2),*pt(x+w/2,y+h/2)),radius=4,outline='#1b5251',width=2)
 rect(-54.5,-11+y,-46,y+11,'#d6aa45')
 text(*pt(-10,y),f'M.2 {i}',24,True,ink,'mm')
rect(37,45,53,54.5,orange)
text(*pt(45,49.5),'铜桥',16,True,'white','mm')
text(57,887,'右侧缩窄，铜桥不穿 PCB。',22,True,sub)
text(850,165,'机壳侧剖（尺寸预算）',30,True)
layers=[('底壳',2,light),('电池',19,purple),('隔离 / 麦拉',1,'#aabfc9'),('主板区',8,blue),('均热板 1',2,orange),('SSD 第 1 层',4,green),('均热板 2',2,orange),('SSD 第 2 层',4,green),('均热板 3',2,orange),('SSD 第 3 层',4,green),('顶盖',2,light)]
assert sum(h for _,h,_ in layers)==50
z=0;Y=876;scale=12.1;left=863;right=1200
for name,h,c in layers:
 top=Y-(z+h)*scale;bot=Y-z*scale
 d.rectangle((left,top,right,bot),fill=c,outline='white',width=1)
 if h>=4:text((left+right)//2,(top+bot)//2,name,20,True,'white','mm')
 # stagger short layer dimension labels if needed
 text(right+30,(top+bot)//2,f'{h} mm',18,True,ink,'lm')
 z+=h
x=1330;d.line((x,Y-50*scale,x,Y),fill=ink,width=3)
for q in (Y-50*scale,Y):d.line((x-9,q,x+9,q),fill=ink,width=3)
text(x+24,Y-25*scale,'50 mm',23,True,ink,'lm')
# Copper bridge between z32 and z48 is outside the green PCB
d.rounded_rectangle((right+4,Y-48*scale,right+21,Y-32*scale),3,fill=orange)
text(853,214,'铜桥沿板外，从 Z32 到 Z48',21,False,sub)
text(850,895,'4 mm 为每层总空间，全部名义高度已分配。',18,True,sub)
text(45,959,'三层实际连接、导热垫压缩、定制均热板接口仍待验证。',20,False,sub)
im.save(P/'layout.png',optimize=True)
