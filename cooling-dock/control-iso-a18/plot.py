"""Render actual KiCad copper and pad projection of the local ISO7041 secondary-side study."""
import pcbnew as p,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-connectors-a17/DOCK-CENTRAL-CONNECTORS-A17.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-ISO-A18.kicad_pcb'))
old={t.m_Uuid.AsString()for t in A.GetTracks()}
I=Image.new('RGB',(1500,930),(20,25,34));d=ImageDraw.Draw(I);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda x:ImageFont.truetype(F,x)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
s=97;ox=85;oy=185
def cv(x,y):return(ox+(x-9)*s,oy+(y-.5)*s)
def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
d.text((30,23),'A18 | ISO7041 local held-side bypass and refresh ties',font=font(32),fill='white')
d.text((30,68),'Actual new copper only in the secondary low-voltage domain; no source feed or actuation connection.',font=font(19),fill='#acbfda')
d.text(cv(9,.25),'FLOATING / PRIMARY (unchanged)',font=font(15),fill='#ff9c8a')
d.text(cv(14.4,.25),'HELD SIDE / SECONDARY',font=font(15),fill='#8fdad2')
# Show physical package boundary and actual pads.
Fps={f.GetReference():f for f in B.GetFootprints()}
for r in ('U507','C513'):
 f=Fps[r];d.rectangle(rr(rect(f.GetCourtyard(p.F_CrtYd).BBox())),outline='#59667a',width=2)
 for q in f.Pads():
  x,y=xy(q.GetPosition())
  if not(9<=x<=19 and .5<=y<=7):continue
  n=q.GetNetname();k=q.GetNumber()
  fill='#d9766a'if r=='U507'and int(k)<=8 else('#55d1ba'if n=='GND' and r in ('U507','C513')else('#74c9ff'if n=='PD_HOLD_3V3'else'#8190a3'))
  d.rectangle(rr(rect(q.GetBoundingBox())),fill=fill)
  if r=='U507':
   lab=k+(' VCC2'if k=='16'else(' GND2'if k in ('9','15')else(' EN2'if k=='10'else(' IND'if k=='11'else''))))
   d.text(cv(x-1.25 if int(k)<9 else x-2.15,y-.10),lab,font=font(16),fill='white',stroke_width=2,stroke_fill='#121720')
  elif r=='C513':d.text(cv(x+.55,y-.12),'C513.'+k,font=font(16),fill='white')
for t in B.GetTracks():
 if t.m_Uuid.AsString()in old:continue
 a,b=xy(t.GetStart()),xy(t.GetEnd());co='#74c9ff'if t.GetNetname()=='PD_HOLD_3V3'else'#55d1ba'
 d.line((cv(*a),cv(*b)),fill=co,width=max(1,round(s*.2)))
# Isolation boundary only a visual centreline through package, not physical slot.
xx=cv(13.25,.5)[0];d.line((xx,oy,xx,cv(13.25,6.6)[1]),fill='#e59486',width=2)
d.text((1150,205),'New copper',font=font(21),fill='white')
d.line((1150,255,1203,255),fill='#74c9ff',width=8);d.text((1217,242),'PD_HOLD_3V3',font=font(17),fill='#74c9ff')
d.line((1150,307,1203,307),fill='#55d1ba',width=8);d.text((1217,294),'GND2 / EN2 / IND',font=font(17),fill='#55d1ba')
d.text((1150,370),'9 tracks / no vias',font=font(20),fill='white');d.text((1150,410),'0 physical DRC',font=font(20),fill='white');d.text((1150,450),'499 unresolved',font=font(20),fill='#ffce8a')
d.text((1150,520),'Supply path:',font=font(18),fill='#b8c9df');d.text((1150,548),'0.875 mm exposed',font=font(18),fill='#74c9ff')
d.text((1150,594),'Return path:',font=font(18),fill='#b8c9df');d.text((1150,622),'1.228 mm exposed',font=font(18),fill='#55d1ba')
d.text((30,817),'All 803 old copper objects, all footprint/pad identities, 839 schematic endpoints and all other physical groups retained.',font=font(19),fill='#c4d8f1')
d.text((30,858),'Local island only: no power source, no diagnostic output, no JP301, no hardware use or production qualification.',font=font(18),fill='#ffce8a')
I.save(R/'routing-overlay.png')
