"""Regroup only unassigned memory power, firmware/control and I/O bias candidates."""
import pcbnew as p
MOVES={
'L12':(-8.7,17.7),'U15':(5,17.7),'L7':(9.8,17.7),
'U13':(20,21.5),'C438':(19,21.5),'C439':(22,21.5),
'R332':(18,25.5),'R333':(21,25.5),
'Y1':(0,27),'C440':(0,27),
'R1':(-45,40),'R2':(-40,40),'R3':(-36,40),'R4':(-32,40),
'R5':(32,41),'R6':(35.6,39),'R7':(43,39),'R8':(46,39)
}
FLIPS={f"C{i}" for i in range(1,13)}
def apply(B,items):
 for q in items:
  if q['ref'] in FLIPS:
   f=B.FindFootprintByReference(q['ref'])
   assert all(not a.GetNetCode() for a in f.Pads()) and q['side']=='F'
   f.Flip(f.GetPosition(),True)
   f.SetOrientationDegrees(0)
   f.SetPosition(p.VECTOR2I(p.FromMM(75+q['x']),p.FromMM(75-30)))
   q['side']='B';q['y']=-30;q['rot']=0
   continue
  if q['ref'] not in MOVES:continue
  f=B.FindFootprintByReference(q['ref'])
  assert all(not a.GetNetCode() for a in f.Pads()),q['ref']
  x,y=MOVES[q['ref']]
  f.SetPosition(p.VECTOR2I(p.FromMM(75+x),p.FromMM(75+y)))
  q['x'],q['y']=x,y
 for t in B.GetDrawings():
  if isinstance(t,p.PCB_TEXT) and t.GetText()=='96 GB LPDDR5X':
   t.SetPosition(p.VECTOR2I(p.FromMM(75+9),p.FromMM(75+23)))
