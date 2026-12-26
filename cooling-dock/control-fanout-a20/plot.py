"""Actual KiCad F/B projection of coordinated diagnostic layout; no simulation or manufacturing claim."""
import pcbnew as p,pathlib,json
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-observation-a19/DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-FANOUT-A20.kicad_pcb'))
old={t.m_Uuid.AsString()for t in A.GetTracks()}
I=Image.new('RGB',(1800,1050),(20,25,34));d=ImageDraw.Draw(I);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda x:ImageFont.truetype(F,x)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
colors={'PD_HOLD_3V3':'#74c9ff','GND':'#55d1ba','HGATE_LOW_OBS':'#f8bb55','DGATE_LOW_OBS':'#d5a4ff','HGATE_ACTIVE_OBS':'#ff8792'}
scale=39;oy=195
d.text((35,22),'A20 | Three diagnostic observations: true coordinated local routing',font=font(31),fill='white')
d.text((35,67),'Native KiCad front/back identical coordinate directions • existing test pads and 100k terminations moved, no new parts',font=font(20),fill='#acbfda')
def panel(left,layer,title):
 ox=left+25
 def cv(x,y):return (ox+(x-13)*scale,oy+(y+.5)*scale)
 def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
 d.text((left+30,140),title,font=font(25),fill='white')
 d.rectangle((left+5,oy,left+855,oy+13*scale),outline='#59667a',width=2)
 d.line((cv(13,0),cv(34,0)),fill='#a6b8d0',width=2)
 # actual pads and courtyards, cropped to region
 for f in B.GetFootprints():
  x,y=xy(f.GetPosition());r=f.GetReference()
  if r not in ('U507','C513','J107','J108','TP501','TP502','TP503','R511','R512','R513') and not(13<x<34 and 0<y<12):continue
  if not f.IsFlipped():
   q=rect(f.GetCourtyard(p.F_CrtYd).BBox())
   crop=(max(13,q[0]),max(-.5,q[1]),min(34,q[2]),min(12.5,q[3]))
   if crop[0]<crop[2] and crop[1]<crop[3]:d.rectangle(rr(crop),outline='#455167',width=1)
  for q in f.Pads():
   if not q.IsOnLayer(layer):continue
   s=rect(q.GetBoundingBox())
   if 13<s[0]<34 and 0<s[1]<12.5:d.rectangle(rr(s),fill=colors.get(q.GetNetname(),'#657287') if r in ('U507','C513','TP501','TP502','TP503','R511','R512','R513')else '#52637a')
 # old copper dim and new actual layer copper color
 for t in B.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if not(13<=a[0]<=34 and 13<=b[0]<=34 and -.5<=a[1]<=12.5 and -.5<=b[1]<=12.5):continue
  retained=t.m_Uuid.AsString()in old;co='#425b78'if retained else colors.get(t.GetNetname(),'#a4b3c5')
  if t.GetClass()=='PCB_VIA':
   x,y=cv(*a);rad=scale*p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2;d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=co,outline='#121720',width=2)
  elif t.GetLayer()==layer:d.line((cv(*a),cv(*b)),fill=co,width=max(2,round(scale*p.ToMM(t.GetWidth()))))
 for f in B.GetFootprints():
  r=f.GetReference();x,y=xy(f.GetPosition())
  if r not in ('U507','C513','J107','J108','TP501','TP502','TP503','R511','R512','R513'):continue
  if r=='J108':x=33.2
  d.text(cv(x-.55,y+.32),r,font=font(15),fill='white',stroke_width=2,stroke_fill='#121720')
 if layer==p.F_Cu:
  for c in (22,34):
   v=(c-3.125,-.925,c+3.125,4.775);v=(max(13,v[0]),max(-.5,v[1]),min(34,v[2]),v[3])
   d.rectangle(rr(v),outline='#8098ba',width=2)
  d.text(cv(20,1.2),'Nominal plug',font=font(14),fill='#a9bad0')
panel(20,p.F_Cu,'F.Cu | secondary-side source and test lands')
panel(900,p.B_Cu,'B.Cu | through-via escape and low-voltage return')
xx=40
for n,c in colors.items():
 d.line((xx,755,xx+48,755),fill=c,width=8);d.text((xx+60,742),n,font=font(17),fill=c);xx+=340
d.text((40,805),'3 separate source → relocated original TP → original 100k input clusters; all three returns share only local GND2.',font=font(20),fill='#c4d8f1')
d.text((40,845),'820 original objects: 7 specified A18 tracks replaced, 813 exact retained; +77 tracks / +13 vias, 903 total.',font=font(20),fill='#c4d8f1')
d.text((40,885),'DRC 0 physical violations / 499 global unresolved. No external held supply, no actuation permission, no energized hardware.',font=font(20),fill='#ffce8a')
d.text((40,965),'Research-only nominal geometry; not production insulation, stackup, connector fixture, or electrical signal qualification.',font=font(18),fill='#ffce8a')
I.save(R/'routing-overlay.png')
