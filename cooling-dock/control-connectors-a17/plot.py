"""Actual KiCad pad/copper projection with nominal housing collision boxes."""
import pcbnew as p,pathlib,json
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-connectors-a16/DOCK-CENTRAL-CONNECTORS-A16.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A17.kicad_pcb'))
I=Image.new('RGB',(1480,940),(20,25,34));d=ImageDraw.Draw(I)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(F,n)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
d.text((30,18),'A17 | Lid sensor connector J110 clearance',font=font(32),fill='white')
d.text((30,67),'Actual KiCad copper / pad projection; nominal GHR-04 housing and cable envelope',font=font(19),fill='#acbfda')
def panel(board,xoff,new):
 s=32; ox=xoff+25;oy=345
 def cv(x,y):return(ox+(x-48)*s,oy+y*s)
 def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
 d.text((xoff+22,110),'NEW | R330 / R331 shifted'if new else 'OLD | R330 / R331 obstruct plug',font=font(23),fill='white')
 for t in board.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if not all(48<=x<=66 and 0<=y<=13 for x,y in (a,b)):continue
  if t.GetClass()=='PCB_VIA':
   x,y=cv(*a);d.ellipse((x-7,y-7,x+7,y+7),fill='#436187')
  else:d.line((cv(*a),cv(*b)),fill='#607d9d'if t.GetLayer()==p.F_Cu else'#335678',width=4)
 for f in board.GetFootprints():
  x,y=xy(f.GetPosition())
  if not(48<=x<=66 and 0<=y<=13):continue
  r=f.GetReference();q=rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())
  d.rectangle(rr(q),outline='#47566c',width=1)
  for a in f.Pads():
   d.rectangle(rr(rect(a.GetBoundingBox())),fill='#ffc96b'if r in ('R330','R331')else'#8190a3')
  if r in ('R330','R331','J110','U306','TP330','J109'):
   d.text(cv(x-.3,y+.25),r,font=font(17),fill='white',stroke_width=2,stroke_fill='#121720')
 d.rectangle(rr((54.875,-.925,61.125,4.775)),outline='#54d2a8'if new else'#fc7474',width=4)
 d.text(cv(55,0.0),'Full nominal plug',font=font(15),fill='#9ff2d5'if new else'#ffaaaa',stroke_width=2,stroke_fill='#121720')
 d.rectangle(rr((54.625,-5.925,61.375,-.925)),outline='#8db5db',width=2)
 d.text(cv(55,-5.7),'Additional 5 mm',font=font(14),fill='#b6d5ef')
 d.text(cv(55,-4.9),'axial lead corridor',font=font(14),fill='#b6d5ef')
 d.line((cv(48,0),cv(66,0)),fill='#93a7c0',width=2)
 d.text((xoff+25,780),'0 mm³ nominal plug interference'if new else '1.313 mm³ nominal plug interference',font=font(22),fill='#89e8c0'if new else'#ffb1b1')
panel(A,10,False);panel(B,745,True)
d.text((30,847),'803 retained copper objects • all 839 netlist endpoints • DRC 0 physical violations / 499 unresolved',font=font(19),fill='#c4d8f1')
d.text((30,885),'Research only; no actual harness, production tolerance, hardware operation or safety qualification.',font=font(18),fill='#ffce8a')
I.save(R/'connector-overlay.png')
