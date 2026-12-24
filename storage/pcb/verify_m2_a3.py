"""Read back formal A2 and trial A3 independently. No manufacturing qualification."""
import collections,json,math,pathlib,sys
import pcbnew as p
R=pathlib.Path(__file__).resolve().parent
old=p.LoadBoard(sys.argv[1])
# Usage: oldPCB oldDRC newDRC [newPCB]
new=p.LoadBoard(sys.argv[4] if len(sys.argv)>4 else str(R/'SM128-M2.kicad_pcb'))
def pt(q):return int(q.x),int(q.y)
def tr(t):
 if isinstance(t,p.PCB_VIA):return ('via',pt(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
def pad(a):return (a.GetNumber(),pt(a.GetPosition()),pt(a.GetSize()),pt(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),a.GetNetname(),a.GetLayerSet().FmtBin())
def fs(b):return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),sorted(map(pad,f.Pads()))) for f in b.GetFootprints()}
fo,fn=fs(old),fs(new);assert all(fn[k]==v for k,v in fo.items())
a,c=collections.Counter(map(tr,old.GetTracks())),collections.Counter(map(tr,new.GetTracks()));assert not a-c and sum(a.values())==195
added=c-a
assert all(k[-1] in {'GND','M2_12V_RAW','M2_12V_PROT','M2_12V_EN','M2_12V_OVLO','M2_12V_PG','M2_12V_PGTH','M2_12V_ILM','M2_12V_DVDT'} for k in added)
def v_sig(i):return i['type'],i['severity'],i['description'],tuple(sorted((j['description'],j['pos']['x'],j['pos']['y']) for j in i['items']))
def drc(pth):
 j=json.load(open(pth));return collections.Counter(map(v_sig,j['violations'])),len(j['unconnected_items'])
u,uc=drc(sys.argv[2]);v,vc=drc(sys.argv[3]);assert u==v and sum(v.values())==10 and uc==vc==0
assert set(k[0] for k in v)=={'copper_edge_clearance'}
def contours(b):
 z=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(z,False) and z.OutlineCount()==1 and z.HoleCount(0)==5
 def q(c):return sorted(pt(c.CPoint(i)) for i in range(c.PointCount()))
 return (q(z.Outline(0)),sorted(q(z.Hole(0,i)) for i in range(5))),z
co,po=contours(old);cn,pn=contours(new);assert co==cn
def zones(b):
 return [(z.GetNetname(),z.GetLayer(),z.GetFilledArea()/1e12) for z in b.Zones()]
z0,z1=zones(old),zones(new);assert len(z0)==len(z1)==1 and z0[0][:2]==z1[0][:2]==('GND',p.In1_Cu)
nf={f.GetReference():f for f in new.GetFootprints()};oldfs={f.GetReference():f for f in old.GetFootprints()}
ns={k for k in nf if k not in oldfs}
def box(f):
 q=f.GetBoundingBox(False,False)
 return [p.ToMM(i)-75 for i in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom())]
def distance(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
dists=[]
G=json.loads((R/'../../mechanical/geometry.json').read_text())
for k in ns:
 f=nf[k];bb=box(f);assert all(pn.Contains(p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))) for x in (bb[0],bb[2]) for y in (bb[1],bb[3]))
 for g in G['m2']:
  x,y=g['center'];w,h=g['size'];q=[x-w/2,y-h/2,x+w/2,y+h/2]
  d=distance(bb,q);assert d>0,(k,bb,q);dists.append((d,k,'nominal drive envelope'))
 for j,h in nf.items():
  if j==k or h.GetLayer()!=f.GetLayer():continue
  d=distance(bb,box(h));assert d>0,(k,j,bb,box(h));dists.append((d,k,j))
# Check exact reference-net pad assignment, including the absence of a host or buck connection.
nets={('U3',str(i)):n for i,n in enumerate(['','M2_12V_EN','M2_12V_OVLO','M2_12V_PG','M2_12V_PGTH','M2_12V_RAW','M2_12V_PROT','M2_12V_DVDT','GND','M2_12V_ILM','']) if i}
actual={(k,a.GetNumber()):a.GetNetname() for k in ns for a in nf[k].Pads() if a.GetNumber()}
assert all(actual[k]==v for k,v in nets.items())
assert {k for k,v in actual.items() if v=='M2_12V_EN'}=={('U3','1'),('R31','1')}
assert {k for k,v in actual.items() if v=='M2_12V_PG'}=={('U3','3'),('TP32','1')}
assert not nf['J11'].GetPadCount() and not nf['U1'].GetPadCount() and not nf['L1'].GetPadCount()
assert {k for k,v in actual.items() if v=='M2_12V_RAW'}=={('U3','5'),('C31','1'),('R32','1'),('TP33','1')}
assert {k for k,v in actual.items() if v=='M2_12V_PROT'}=={('U3','6'),('C32','1'),('R34','1'),('TP34','1')}
near=[]
for t in new.GetTracks():
 if not isinstance(t,p.PCB_VIA) or tr(t) not in added:continue
 x,y=map(p.ToMM,t.GetPosition());rad=p.ToMM(t.GetWidth(p.F_Cu))/2
 assert t.GetDrillValue()==300000 and t.GetWidth(p.F_Cu)==550000
 for f in new.GetFootprints():
  for a in f.Pads():
   if not (a.IsOnLayer(p.F_Cu) or a.IsOnLayer(p.B_Cu)):continue
   bb=a.GetBoundingBox();l,top=map(p.ToMM,bb.GetOrigin());w,h=map(p.ToMM,bb.GetSize())
   near.append((math.hypot(max(l-x,0,x-l-w),max(top-y,0,y-top-h))-rad,f.GetReference(),a.GetNumber()))
assert min(near)[0]>=.074
print(json.dumps({'base':'2426a20fecc03c4fea747f53b6c90c01eef7ee1f','old_tracks_vias_preserved':sum(map(int,collections.Counter(map(tr,old.GetTracks())).values())),
 'all_old_footprints_preserved':len(fo),'old_pads_preserved':sum(len(v[-1]) for v in fo.values()),'outer_and_five_windows_exact':True,
 'new_refs':sorted(ns),'total_footprints':len(fn),'total_pad_objects':sum(len(v[-1]) for v in fn.values()),
 'added_tracks':sum(v for k,v in added.items() if k[0]=='track'),'added_vias':sum(v for k,v in added.items() if k[0]=='via'),
 'ground_zone_before':z0,'ground_zone_after':z1,'exact_old_clearance_violations':sum(u.values()),'new_drc':0,'unconnected_items':vc,
 'min_nominal_planar_gap_mm':round(min(dists)[0],6),'closest_planar_pair':min(dists)[1:],
 'min_new_via_to_face_pad_bbox_clearance_mm':round(min(near)[0],6),'source_and_buck_unconnected':True,'enable_pulldown_only':True,'pg_no_pullup':True},indent=2,sort_keys=True))
