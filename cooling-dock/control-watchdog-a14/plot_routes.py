"""Actual KiCad trace and pad projection; previous copper muted, new front/rear distinct."""
import pcbnew as p,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;B=p.LoadBoard(str(R/'DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'));A=p.LoadBoard(str(R.parent/'control-fan-a13/DOCK-CENTRAL-FAN-A13.kicad_pcb'))
old={t.m_Uuid.AsString()for t in A.GetTracks()}
im=Image.new('RGB',(1650,1610),(18,23,32));d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,35);small=ImageFont.truetype(font,18);label=ImageFont.truetype(font,17)
scale=24;ox=40;oy=120
def cv(x,y):return (ox+x*scale,oy+(y-1)*scale)
def pv(v):return cv(*[p.ToMM(i)for i in v])
d.text((50,23),'A14 | Local watchdog supply and WDO diagnostic',font=title,fill='white')
d.text((50,73),'New front = coral • New rear = cyan • New via = white • A13 retained = muted blue • Floating pads = amber',font=small,fill='#becfe6')
for f in B.GetFootprints():
 x,y=[p.ToMM(q)for q in f.GetPosition()]
 if not(0<=x<=66 and 1<=y<=59):continue
 r=f.GetReference();q=f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox();bb=tuple(p.ToMM(i)for i in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
 d.rectangle((cv(bb[0],bb[1]),cv(bb[2],bb[3])),outline='#394459',width=1)
 for a in f.Pads():
  q=a.GetBoundingBox();b=tuple(p.ToMM(i)for i in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()));n=a.GetNetname()
  fl='FLOAT' in n or n.startswith(('GATE_MON_ISO','GATE_MON_V','GATE_COMMON','HGATE_MON','DGATE_MON','GATE_GATE_'))
  color='#a6782c' if fl else '#899daf' if n in {'CTRL_3V3','GND','CTRL_HOST_SW','CTRL_DOCK_SW','CTRL_NRST'} else '#475566'
  d.rectangle((cv(b[0],b[1]),cv(b[2],b[3])),fill=color)
 if r in {'U104','R121','C106','J118','J115','J116','J117','Q101','Q102','Q103','R101','R102','R103','R104','R105','R106','J101','J102','J109','J110','J111','R111','R112','J103','J104','U101','C104','C105','R113','R114','U501','U502','U503','U504','U505','U506','U507','C601','J119'}:
  d.text(cv(x,y+.45),r,font=label,fill='#fff',stroke_width=2,stroke_fill='#121720')
for t in sorted(B.GetTracks(),key=lambda t:t.m_Uuid.AsString()not in old):
 isold=t.m_Uuid.AsString()in old
 if t.GetClass()!='PCB_VIA':
  color='#405e82' if isold else '#ff786f' if t.GetLayer()==p.F_Cu else '#42d8ed'
  d.line((pv(t.GetStart()),pv(t.GetEnd())),fill=color,width=max(2,round(p.ToMM(t.GetWidth())*scale)))
 else:
  x,y=pv(t.GetStart());r=9;d.ellipse((x-r,y-r,x+r,y+r),fill='#45658c' if isold else '#ffffff',outline='#122433',width=2);d.ellipse((x-3,y-3,x+3,y+3),fill='#172a3d')
d.text((50,1560),'Watchdog WDI and all permission endpoints physically open; no actuator capability.',font=small,fill='#aac4df')
im.save(R/'routing-overlay.png')
