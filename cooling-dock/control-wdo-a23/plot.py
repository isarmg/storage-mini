"""Native KiCad F/B geometry; bright lines newly adopted diagnostic-only path."""
import pathlib,pcbnew as p
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-j111-a21/DOCK-CENTRAL-J111-A21.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-WDO-A23.kicad_pcb'))
old={t.m_Uuid.AsString()for t in A.GetTracks()};I=Image.new('RGB',(1700,960),'#151c27');d=ImageDraw.Draw(I)
font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
d.text((30,20),'A23 | Watchdog observation added; no safety actuation',font=font(32),fill='white')
d.text((30,66),'Native KiCad geometry • identical coordinate axes • bright orange = new CTRL_WD_OK route',font=font(20),fill='#afc7db')
S=34;xmin,xmax,ymin,ymax=27,50,23,38.5
def panel(left,layer,title):
 ox,oy=left+15,160
 def cv(x,y):return(ox+(x-xmin)*S,oy+(y-ymin)*S)
 def rr(r):return(cv(r[0],r[1]),cv(r[2],r[3]))
 d.text((left+20,112),title,font=font(25),fill='white')
 d.rectangle(rr((xmin,ymin,xmax,ymax)),outline='#51647d',width=2)
 for f in B.GetFootprints():
  b=rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())
  r=max(xmin,b[0]),max(ymin,b[1]),min(xmax,b[2]),min(ymax,b[3])
  if r[0]<r[2] and r[1]<r[3] and (layer==p.B_Cu)==f.IsFlipped():d.rectangle(rr(r),outline='#52667f')
  for q in f.Pads():
   if not q.IsOnLayer(layer):continue
   b=rect(q.GetBoundingBox());r=max(xmin,b[0]),max(ymin,b[1]),min(xmax,b[2]),min(ymax,b[3])
   if r[0]<r[2]and r[1]<r[3]:d.rectangle(rr(r),fill='#f4cd75' if q.GetNetname()=='CTRL_WD_OK' and (f.GetReference(),q.GetNumber())in [('U101','16'),('R121','2'),('U104','8')] else '#58677e')
 for t in sorted(B.GetTracks(),key=lambda t:t.m_Uuid.AsString() not in old):
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if not(xmin<=a[0]<=xmax and xmin<=b[0]<=xmax and ymin<=a[1]<=ymax and ymin<=b[1]<=ymax):continue
  new=t.m_Uuid.AsString() not in old;col='#ffb951'if new else '#536e8f'
  if t.GetClass()=='PCB_VIA':
   x,y=cv(*a);r=S*p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
   d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='#1b202b',width=2)
  elif t.GetLayer()==layer:d.line((cv(*a),cv(*b)),fill=col,width=max(2,round(S*p.ToMM(t.GetWidth()))))
 for label,x,y in [('U101 PA5',30.5,32.25),('via 1',30.35,34.6),('via 2',42.4,28.55),('R121 WDO pull-up',40.1,25.9),('U104 WDO',46.5,26.0)]:
  d.text(cv(x,y),label,font=font(16),fill='white',stroke_width=2,stroke_fill='#151c27')
panel(15,p.F_Cu,'F.Cu | PA5 pad and watchdog')
panel(850,p.B_Cu,'B.Cu | diagnostic-only return to WDO')
d.line((40,735,95,735),fill='#ffb951',width=9);d.text((108,722),'new 6 tracks / 2 standard through vias',font=font(20),fill='white')
d.line((650,735,704,735),fill='#536e8f',width=9);d.text((718,722),'903 old copper objects preserved',font=font(20),fill='white')
d.text((40,778),'Three connected pads: U101.16 / R121.2 / U104.8. J118.3, U105.3 and U305.3 stay isolated.',font=font(21),fill='#cfdeef')
d.text((40,820),'Actual DRC 0 physical / 499 global unconnected. High-domain courtyard edge 5.338864 mm (nominal).',font=font(21),fill='#cfdeef')
d.text((40,866),'All DNP • VPOR/power-up/wiring and firmware unvalidated • no JP301, host, compressor or source enable.',font=font(20),fill='#ffcc8b')
I.save(R/'routing-overlay.png')
