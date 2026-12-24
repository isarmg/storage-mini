"""A23 exact functional group revision; applied after original routed modules.
All moved pads deliberately unassigned; assert no electrically connected pad moves.
"""
import pcbnew as p
GROUPS={'CPU','MEM','CPU_VRM','PHASE_BYPASS','MEM_LOCAL','MEM_PWR'}
BTB={'J1','J2','J8'}
CLOCK_BACK={'C344','C345','C346','C347'}
LABELS={'SOC x2  /  SR','VDD  x3','96 GB LPDDR5X','FP8   /   XY TRIAL','LPDDR5X'}
def offset(item):
 r=item['ref']
 if r in BTB:return -9
 if r=='C421':return 11.7
 if item['group'] in GROUPS or item['group']=='PCIE' or r in CLOCK_BACK:return -8
 return 0
def apply(B,items):
 for q in items:
  dy=offset(q)
  if not dy:continue
  f=B.FindFootprintByReference(q['ref'])
  assert all(not a.GetNetCode() for a in f.Pads()),q['ref']
  f.SetPosition(f.GetPosition()+p.VECTOR2I(0,p.FromMM(dy)))
  q['y']=round(q['y']+dy,6)
 for t in B.GetDrawings():
  if isinstance(t,p.PCB_TEXT) and t.GetText() in LABELS:
   t.SetPosition(t.GetPosition()+p.VECTOR2I(0,-p.FromMM(8)))
