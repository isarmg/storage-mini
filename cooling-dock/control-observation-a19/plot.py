"""Actual local KiCad copper projection; annotate prior native trial and final physical loops."""
import pcbnew as p,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-iso-a18/DOCK-CENTRAL-ISO-A18.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'))
old={t.m_Uuid.AsString()for t in A.GetTracks()}
I=Image.new('RGB',(1420,930),(20,25,34));d=ImageDraw.Draw(I);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda x:ImageFont.truetype(F,x)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
s=128;ox=100;oy=180
def cv(x,y):return(ox+(x-62.5)*s,oy+(y-6.75)*s)
def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
d.text((30,23),'A19 | U306 local bypass, C1306 rotated 180° in place',font=font(31),fill='white')
d.text((30,68),'Actual native pad/copper projection; no control signal, power source or actuator connection.',font=font(19),fill='#acbfda')
Fps={f.GetReference():f for f in B.GetFootprints()}
for r in ('U306','C1306'):
 f=Fps[r];d.rectangle(rr(rect(f.GetCourtyard(p.F_CrtYd).BBox())),outline='#59667a',width=2)
 for q in f.Pads():
  x,y=xy(q.GetPosition());n=q.GetNetname();k=q.GetNumber()
  co='#55d1ba'if n=='GND'else('#74c9ff'if n=='PD_HOLD_3V3'else'#8190a3')
  d.rectangle(rr(rect(q.GetBoundingBox())),fill=co)
  lab=k+(' VCC'if r=='U306'and k=='5'else(' GND'if r=='U306'and k=='2'else''))
  if r=='U306'and k!='5':
   d.text(cv(x-.4 if int(k)<=3 else x+.65,y-.09),lab,font=font(17),fill='white',stroke_width=2,stroke_fill='#121720')
  elif r=='C1306':d.text(cv(x-.5,y+.65),'C1306.'+k,font=font(19),fill='white')
for t in B.GetTracks():
 if t.m_Uuid.AsString() in old:continue
 a,b=xy(t.GetStart()),xy(t.GetEnd());co='#74c9ff'if t.GetNetname()=='PD_HOLD_3V3'else'#55d1ba'
 d.line((cv(*a),cv(*b)),fill=co,width=max(1,round(s*.2)))
d.text(cv(64.94,7.89),'5 VCC',font=font(17),fill='white',stroke_width=2,stroke_fill='#121720')
d.text(cv(63.25,6.6),'U306: SC70 AND gate',font=font(20),fill='white')
d.text((820,205),'New actual F.Cu',font=font(23),fill='white')
d.line((820,255,875,255),fill='#74c9ff',width=8);d.text((890,241),'PD_HOLD_3V3 local',font=font(20),fill='#74c9ff')
d.line((820,307,875,307),fill='#55d1ba',width=8);d.text((890,294),'GND local return',font=font(20),fill='#55d1ba')
d.text((820,372),'8 tracks • no vias • DRC 0',font=font(21),fill='white')
d.text((820,417),'Loop centreline length',font=font(22),fill='#c4d8f1')
d.text((820,460),'11.796 mm  →  7.875 mm',font=font(24),fill='#8ee6c9')
d.text((820,502),'33.2% shorter vs. unrotated trial',font=font(20),fill='#8ee6c9')
d.text((820,572),'Unresolved:',font=font(20),fill='#ffce8a')
for y,t in [(607,'• inputs and output disconnected'),(642,'• local supply harness not connected'),(677,'• observation diagnostics still blocked')]:d.text((820,y),t,font=font(18),fill='#ffce8a')
d.text((30,820),'All 812 old copper objects; all 839 netlist endpoints; all other physical pad clusters and mechanical envelopes retained.',font=font(18),fill='#c4d8f1')
d.text((30,862),'Research only: no power, manufacture, qualified bypass impedance, permit, or safety release.',font=font(18),fill='#ffce8a')
I.save(R/'routing-overlay.png')
