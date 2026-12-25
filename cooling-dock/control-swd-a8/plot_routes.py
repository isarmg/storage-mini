"""Orthographic overlay from native KiCad track geometry, not a photoreal rendering."""
import pcbnew as p,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;B=p.LoadBoard(str(R/'DOCK-CENTRAL-CTRL-A8.kicad_pcb'))
im=Image.new('RGB',(1680,1420),(18,23,32));d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title=ImageFont.truetype(font,35);small=ImageFont.truetype(font,19);label=ImageFont.truetype(font,17)
scale=35;ox=50;oy=140
def cv(x,y):return (ox+(x-3)*scale,oy+(y-1)*scale)
def pv(v):return cv(*[p.ToMM(i)for i in v])
d.text((50,25),'A8 | Actual KiCad low-voltage routing overlay',font=title,fill='white')
d.text((50,75),'Front copper = coral   •   Rear copper = cyan   •   Vias = white   •   Floating/high pads = amber',font=small,fill='#becfe6')
# Actual pad bounding boxes plus selected courtyard borders; net classes shown as an explanatory overlay.
for f in B.GetFootprints():
 x,y=[p.ToMM(i)for i in f.GetPosition()]
 if not(3<=x<=47 and 1<=y<=36):continue
 r=f.GetReference();q=f.GetCourtyard(p.F_CrtYd).BBox();bb=tuple(p.ToMM(i)for i in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
 d.rectangle((cv(bb[0],bb[1]),cv(bb[2],bb[3])),outline='#394459',width=1)
 for a in f.Pads():
  q=a.GetBoundingBox();b=tuple(p.ToMM(i)for i in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()));n=a.GetNetname()
  fl='FLOAT' in n or n.startswith(('GATE_MON_ISO','GATE_MON_V','GATE_COMMON','HGATE_MON','DGATE_MON','GATE_GATE_'))
  low=n in {'CTRL_3V3','GND','CTRL_SWDIO','CTRL_SWCLK'}
  d.rectangle((cv(b[0],b[1]),cv(b[2],b[3])),fill='#a6782c' if fl else '#536171' if not low else '#8295a7')
 if r in {'J101','J102','U101','C101','C102','C103','U501','U502','U503','U504','C508','C506','C507','J119','U507','C512'}:
  d.text(cv(x,y+.45),(r),font=label,fill='#ffffff',stroke_width=2,stroke_fill='#121720')
for t in B.GetTracks():
 if t.GetClass()=='PCB_VIA':continue
 color='#ff786f' if t.GetLayer()==p.F_Cu else '#42d8ed'
 d.line((pv(t.GetStart()),pv(t.GetEnd())),fill=color,width=max(2,round(p.ToMM(t.GetWidth())*scale)))
for t in B.GetTracks():
 if t.GetClass()!='PCB_VIA':continue
 x,y=pv(t.GetStart());r=10.5;d.ellipse((x-r,y-r,x+r,y+r),fill='#ffffff',outline='#122433',width=2);d.ellipse((x-4,y-4,x+4,y+4),fill='#172a3d')
d.text((50,1355),'Native PCB geometry; pad boxes for clearance visualization. Research only — no energization.',font=small,fill='#aac4df')
im.save(R/'routing-overlay.png')
