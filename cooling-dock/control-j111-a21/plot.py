"""Actual old/new native PCB pad projection, exact signal alignment and nominal mating envelopes."""
import pcbnew as p,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-fanout-a20/DOCK-CENTRAL-FANOUT-A20.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-J111-A21.kicad_pcb'))
I=Image.new('RGB',(1800,1080),(20,25,34));d=ImageDraw.Draw(I);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda x:ImageFont.truetype(F,x)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
d.text((35,20),'A21 | J111 top-entry alignment retains all four routed signal pads',font=font(31),fill='white')
d.text((35,65),'Actual native pads/copper • nominal JST housing and lead envelopes, not supplier STEP or operational test',font=font(20),fill='#acbfda')
def panel(left,board,new):
 s=31;ox=left+20;oy=150
 def cv(x,y):return(ox+(x-48)*s,oy+(y-10)*s)
 def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
 d.text((left+20,112),'NEW | BM04 top entry, shifted 3.8 mm'if new else'OLD | SM04 side entry, original F.Fab mouth',font=font(23),fill='white')
 for t in board.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if not all(48<=x<=75 and 10<=y<=24 for x,y in (a,b)):continue
  if t.GetClass()=='PCB_VIA':
   x,y=cv(*a);rad=5;d.ellipse((x-rad,y-rad,x+rad,y+rad),fill='#436187')
  else:d.line((cv(*a),cv(*b)),fill='#607d9d'if t.GetLayer()==p.F_Cu else'#335678',width=4)
 for f in board.GetFootprints():
  x,y=xy(f.GetPosition())
  if not(48<x<75 and 10<y<24):continue
  r=f.GetReference()
  q=rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())
  d.rectangle(rr(q),outline='#455167',width=1)
  for a in f.Pads():
   co='#ffcb68'if r=='J111' and a.GetNumber()!='MP'else('#58c9ad'if r in ('TP333','TP335','TP336','TP339')else'#75869e')
   d.rectangle(rr(rect(a.GetBoundingBox())),fill=co)
  if r in ('J111','TP333','TP335','TP336','TP339','U307','C1307','U308','U320','D361','C1327','R363','J110','R336'):
   d.text(cv(x-.3,y+.32),r,font=font(14),fill='white',stroke_width=2,stroke_fill='#121720')
 f=next(f for f in board.GetFootprints()if f.GetReference()=='J111')
 for pad in f.Pads():
  if pad.GetNumber()=='MP':continue
  x,y=xy(pad.GetPosition());d.text(cv(x+.65,y-.17),pad.GetNumber(),font=font(13),fill='#ffcb68',stroke_width=2,stroke_fill='#121720')
 if new:
  d.rectangle(rr((53.7,13.875,57.95,22.125)),outline='#64d6b4',width=3)
  d.rectangle(rr((53.5,13.875,58.15,22.125)),outline='#84c8fa',width=2)
  d.text(cv(49.5,22.7),'Top insertion +Z',font=font(15),fill='#88e4c2',stroke_width=2,stroke_fill='#121720')
 else:
  d.rectangle(rr((62.45,14.875,68.15,21.125)),outline='#ff807b',width=3)
  d.rectangle(rr((68.15,14.625,73.15,21.375)),outline='#e8a665',width=3)
  d.text(cv(63,14),'Full plug',font=font(14),fill='#ffa9a3',stroke_width=2,stroke_fill='#121720')
  d.text(cv(68.5,14),'5 mm wire',font=font(14),fill='#ffd4a0',stroke_width=2,stroke_fill='#121720')
 d.rectangle((left+8,145,left+870,595),outline='#52637a')
panel(10,A,False);panel(910,B,True)
d.text((35,640),'Exact native pin centres retained: x58.15 mm, y19.875 / 18.625 / 17.375 / 16.125 mm (pins 1–4).',font=font(21),fill='#ffd58a')
d.text((35,683),'Actual prior SM04 body mouth x62.45 PCB: nominal plug intersects U307 / C1307 / U308; wire meets three further parts.',font=font(19),fill='#ffb4ab')
d.text((35,725),'BM04 top insertion and 5 mm axial wire envelope: native 93-part fit zero intersections; exact 4-pin pattern and all routed pads.',font=font(19),fill='#91e8c9')
d.text((35,767),'Four original singleton harness/test lands relocated to the vacated strip; all 903 original copper objects exact.',font=font(19),fill='#c4d8f1')
d.text((35,809),'DRC 0 physical violations / 499 global unresolved. No wiring to enable or actual power; no manufacture or production fit certification.',font=font(19),fill='#ffce8a')
d.text((35,970),'Historical conservative obstruction boxes separately retained in mechanical-fit.json; supplier STEP, full harness access and tolerance unverified.',font=font(17),fill='#ffce8a')
I.save(R/'connector-overlay.png')
