#!/usr/bin/python3
"""Placement-only JST dual signal harness screen using actual A5 KiCad courtyards.
No current/creepage/cable routing approval."""
import pathlib,pcbnew as p,json,itertools,math
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R/'panel/DOCK-PD-PANEL-A5.kicad_pcb'))
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def bb(q):return tuple(p.ToMM(z)for z in (q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
def rect(f):
 a=f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox()
 return bb(a if a.GetWidth()>0 else f.GetBoundingBox(False,False))
def ov(a,b,gap=.16):return not(a[2]+gap<=b[0]or a[0]-gap>=b[2]or a[3]+gap<=b[1]or a[1]-gap>=b[3])
remove={f'TP{i}'for i in range(4,15)};F={f.GetReference():f for f in B.GetFootprints()}
occ={s:[rect(f)for n,f in F.items() if n not in remove and f.IsFlipped()==(s=='B')]for s in ['F','B']}
holes=[bb(a.GetBoundingBox())for a in F['J1'].Pads()if a.GetAttribute()in(p.PAD_ATTRIB_NPTH,p.PAD_ATTRIB_PTH)]
io=p.PCB_IO_KICAD_SEXPR();fits={};temp=p.BOARD()
for n in (5,6):
 lib=f'JST_SH_SM0{n}B-SRSS-TB_1x0{n}-1MP_P1.00mm_Horizontal'
 for s,angle in itertools.product(['F','B'],[0,90,180,270]):
  f=io.FootprintLoad('/usr/share/kicad/footprints/Connector_JST.pretty',lib);f.SetPosition(V(0,0));f.SetOrientationDegrees(angle);temp.Add(f)
  if s=='B':f.Flip(V(0,0),False)
  b=rect(f);valid=[]
  for i,j in itertools.product(range(1,104),range(1,42)):
   x,y=i*.25,j*.25;q=(b[0]+x,b[1]+y,b[2]+x,b[3]+y)
   if q[0]>=.28 and q[1]>=.28 and q[2]<=25.72 and q[3]<=10.22 and not any(ov(q,a)for a in occ[s]+holes):valid.append((x,y,q))
  fits[f'{n}-{s}-{angle}']=valid
pair=0
for k,a in fits.items():
 if not k.startswith('5'):continue
 for m,b in fits.items():
  if not m.startswith('6'):continue
  for x,y,q in a:
   for x1,y1,r in b:
    if k[2]!=m[2]or not ov(q,r):pair+=1
# Conservatively estimate exposed HV land bbox distance from other different-net backside copper.
def gap(a,b):return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))
hv=next(a for a in F['TP3'].Pads());v=bb(hv.GetBoundingBox());others=[]
for name,f in F.items():
 for a in f.Pads():
  if not a.IsOnLayer(p.B_Cu)or a.GetNetname()==hv.GetNetname()or not a.GetNetname():continue
  others.append((gap(v,bb(a.GetBoundingBox())),name,a.GetNumber(),a.GetNetname()))
others.sort()
d={'source':'https://www.jst-mfg.com/product/pdf/eng/eSH.pdf','parts':['SM05B-SRSS-TB','SM06B-SRSS-TB'],'same_side_fixed_A5_footprints_excluding_11_signal_lands':True,'board_edge_margin_mm':.28,'courtyard_margin_mm':.16,'grid_mm':.25,'individual_locations':{k:len(v)for k,v in fits.items()},'two_connector_pairs_ignoring_mating_envelope':pair,'HV_TP3_nearest_different_net_copper_bbox_lower_bounds_mm':others[:6],'wire_under_board_available_mm':15.07-11,'gap_under_polymer_mm':15.07-1.9-11,'gap_under_TSSOP_mm':15.07-1.2-11,'note':'JST SH 1A AWG28, 50V; signal only, not 5A VBUS or PP5V. Grid screen fixed A5 placement, not global optimum or connector compatibility. Side-entry mating body 2.9mm height and full housing plus conductor insertion/bend must be independently checked. A5 direct-wire solder-land screening is not a verified wiring harness. Copper bbox gaps are conservative geometrical lower bounds, not creepage/clearance approval.'}
(R/'connector-screen.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
