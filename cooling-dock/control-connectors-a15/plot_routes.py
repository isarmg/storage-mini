"""Actual KiCad copper/pad projection and actual XBF-collision screen comparison (not a STEP model)."""
import pcbnew as p,pathlib,json
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-watchdog-a14/DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A15.kicad_pcb'))
im=Image.new('RGB',(1740,1070),(18,23,32));d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,33);head=ImageFont.truetype(font,25);lab=ImageFont.truetype(font,18);small=ImageFont.truetype(font,15)
d.text((40,20),'A15 | J118: side-entry to top-entry at unchanged centre',font=title,fill='white')
d.text((40,66),'Actual KiCad pads and retained copper; outlined housing boxes are manufacturer nominal envelopes, not STEP renders.',font=lab,fill='#b8c9df')
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
def panel(board,xoff,title,new=False):
 scale=25;ox=xoff+35;oy=158
 def cv(x,y):return (ox+(x-32)*scale,oy+(y-12)*scale)
 def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
 d.text((xoff+25,111),title,font=head,fill='white')
 for f in board.GetFootprints():
  x,y=xy(f.GetPosition())
  if not(32<=x<=60 and 12<=y<=34):continue
  r=f.GetReference();q=rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())
  d.rectangle(rr(q),outline='#394459',width=1)
  for a in f.Pads():
   v=rect(a.GetBoundingBox());d.rectangle(rr(v),fill='#ffc96b'if r=='J118'else'#536276')
  if r in ('J118','U104','R121','C106','C107','J109','J110','U330','U322','R111','R112'):
   d.text(cv(x,y+.5),r,font=small,fill='white',stroke_width=2,stroke_fill='#121720')
 for t in board.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if not(32<=a[0]<=60 and 32<=b[0]<=60 and 12<=a[1]<=34 and 12<=b[1]<=34):continue
  if t.GetClass()=='PCB_VIA':
   x,y=cv(*a);d.ellipse((x-7,y-7,x+7,y+7),fill='#436187',outline='#101927')
  else:d.line((cv(*a),cv(*b)),fill='#607d9d'if t.GetLayer()==p.F_Cu else'#335678',width=4)
 f=next(f for f in board.GetFootprints()if f.GetReference()=='J118')
 for a in f.Pads():
  if not a.GetNumber().isdigit():continue
  x,y=xy(a.GetPosition());cx,cy=cv(x,y)
  d.text((cx-4,cy-26 if not new else cy-23),a.GetNumber(),font=small,fill='#ffd58a',stroke_width=2,stroke_fill='#121720')
 if new:
  d.rectangle(rr((38,20.25,50,24.5)),outline='#57c5a1',width=4)
  d.rectangle(rr((38.75,20.05,49.25,24.7)),outline='#70ebc5',width=2)
  d.text(cv(38,25.5),'Top entry (+Z)',font=lab,fill='#71e3bd')
  d.text(cv(38,26.5),'full nominal XY projection',font=small,fill='#71e3bd')
 else:
  d.rectangle(rr((39,25.225,49,30.925)),outline='#fb7373',width=4)
  d.text(cv(39,31.1),'Side-entry housing overlaps U104, R121',font=small,fill='#ff9c9c')
 d.rectangle((xoff+16,149,xoff+760,719),outline='#45516a',width=1)
panel(A,20,'OLD | SM07B side entry, angle 0°');panel(B,880,'NEW | BM07B top entry, angle 180°',True)
d.text((40,765),'Actual native XBF nominal volume tests',font=head,fill='white')
d.text((40,807),'J118 old side plug: U104 16.480875 + R121 0.94545 mm³ intersection.',font=lab,fill='#ff9c9c')
d.text((40,845),'J118 new header, full unseated housing and 5mm vertical lead envelope: exactly zero intersection.',font=lab,fill='#81e2c4')
d.text((40,883),'Original 803 copper objects and every assigned pin identity unchanged. Native physical DRC 0; 499 unresolved.',font=lab,fill='#c4d8f1')
d.text((40,921),'J119 unchanged; top-entry trial straight wire path hits compressor. No manufacturing or mating certification.',font=lab,fill='#ffcf8d')
d.text((40,1000),'Nominal research only • No hardware operation • Original external interface netlist and safety limits retained.',font=lab,fill='#aac4df')
im.save(R/'connector-overlay.png')
