"""Sensitivity placement map from actual A21 KiCad courtyard/track geometry, no PCB modifications."""
import pathlib,json,pcbnew as p
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R.parent/'control-j111-a21/DOCK-CENTRAL-J111-A21.kicad_pcb'))
j=json.loads((R/'search-existing-boundary.json').read_text())
S=10;off=(80,90)
im=Image.new('RGB',(1250,940),'#f6f7f9');d=ImageDraw.Draw(im)
def pt(q):return (off[0]+S*p.ToMM(q.x),off[1]+S*p.ToMM(q.y))
def xy(x,y):return (off[0]+S*x,off[1]+S*y)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,18);big=ImageFont.truetype(font,29)
d.text((40,20),'A22 | J119 connector placement sensitivity only',font=big,fill='#182739')
d.polygon([xy(x,y) for x,y in [(1,0),(105.5,0),(106.5,1),(106.5,67),(105.5,68),(71,68),(70,67),(70,61),(69,60),(1,60),(0,59),(0,1)]],fill='#152f39',outline='#91a6a7',width=3)
for t in B.GetTracks():
 if t.GetLayer() == p.F_Cu or t.GetClass()=='PCB_VIA':
  width=p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth()
  if t.GetClass()=='PCB_VIA':
   x,y=pt(t.GetStart());r=S*p.ToMM(width)/2;d.ellipse((x-r,y-r,x+r,y+r),fill='#566777')
  else:d.line([pt(t.GetStart()),pt(t.GetEnd())],fill='#566777',width=max(1,round(S*p.ToMM(width))))
for a in B.GetFootprints():
 if a.IsFlipped():continue
 c=a.GetCourtyard(p.F_CrtYd)
 if c.IsEmpty():continue
 for k in range(c.OutlineCount()):
  q=c.COutline(k);pr=[pt(q.CPoint(i))for i in range(q.PointCount())]
  d.polygon(pr,fill='#31515b' if a.GetReference()!='J119'else '#d46c4e',outline='#76959a')
d.line([xy(70,0),xy(70,60)],fill='#afb67c',width=2)
for k,vals in j['candidates'].items():
 for x,y,ang,_,_,_ in vals:
  X,Y=xy(x,y);r=4;d.ellipse((X-r,Y-r,X+r,Y+r),fill='#ffc15a'if k.startswith('Horizontal')else'#8ce3c4')
d.text((80,800),'Orange: original side-entry J119. Gold: GH side-entry sensitivity. Green: GH top-entry sensitivity.',font=f,fill='#182739')
d.text((80,835),'All 88 candidate centres fail the stricter high-domain separation; no PCB change or adopted connector.',font=f,fill='#182739')
d.text((80,870),'0.25 mm sampled low-control region left of line; A21 footprints / F-Cu shown. Not proof of continuous infeasibility.',font=f,fill='#182739')
im.save(R/'sensitivity-map.png')
