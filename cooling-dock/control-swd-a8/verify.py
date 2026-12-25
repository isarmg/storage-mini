#!/usr/bin/python3
"""Verify native physical continuity, not just matching net labels."""
import pcbnew as p,pathlib,json,math,collections
R=pathlib.Path(__file__).resolve().parent
A=p.LoadBoard(str(R.parent/'pp3-gate-a5/DOCK-CENTRAL-PP3-GATE-A5.kicad_pcb'))
B=p.LoadBoard(str(R/'DOCK-CENTRAL-CTRL-A8.kicad_pcb')); B.BuildConnectivity();C=B.GetConnectivity()
def allf(b):return {f.GetReference():f for f in b.GetFootprints()}
def padkey(a):return (a.GetParentFootprint().GetReference(),a.GetNumber())
def coords(v):return tuple(p.ToMM(i) for i in v)
def pads(f):return sorted((a.m_Uuid.AsString(),a.GetNumber(),a.GetNetname(),coords(a.GetSize()), a.GetOrientationDegrees()) for a in f.Pads())
fa,fb=allf(A),allf(B);assert set(fa)==set(fb)
moved={}
for r,f in fa.items():
 g=fb[r];assert f.m_Uuid.AsString()==g.m_Uuid.AsString() and pads(f)==pads(g)
 assert f.GetValue()==g.GetValue() and f.GetOrientationDegrees()==g.GetOrientationDegrees() and f.GetAttributes()&p.FP_DNP and g.GetAttributes()&p.FP_DNP
 if f.GetPosition()!=g.GetPosition():moved[r]=[round(p.ToMM(a-b),6)for a,b in zip(g.GetPosition(),f.GetPosition())]
assert moved=={'U101':[1.5,.75],'J119':[0,.75]}
def outline(b):
 return sorted((v.m_Uuid.AsString(),v.GetShape(),coords(v.GetStart()),coords(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
P=json.loads((R/'parts.json').read_text());pm={v['ref']:v for v in P};assert len(P)==len(fb)
for ref,f in fb.items():
 a=pm[ref];assert max(abs(x-y)for x,y in zip(coords(f.GetPosition()),(a['x'],a['y'])))<1e-6
 assert {q.GetNumber():q.GetNetname() for q in f.Pads() if q.GetNetname()}==a['pins']
def cluster(ref,num):
 a=next(a for a in fb[ref].Pads()if a.GetNumber()==str(num))
 return sorted(set(padkey(i) for i in C.GetConnectedItems(a) if isinstance(i,p.PAD)))
expected={
 'J102.1':sorted([('J101','1'),('J102','1'),('C101','1'),('C102','1'),('C103','1'),('U101','4'),('U101','5'),('U101','6')]),
 'J102.2':[('J102','2'),('U101','35')],
 'J102.3':[('J102','3'),('U101','36')],
 'J102.4':sorted([('J101','2'),('J102','4'),('C101','2'),('C102','2'),('C103','2'),('U101','7'),('U101','49')])}
got={k:cluster(*k.split('.'))for k in expected};assert got==expected,got
# all new tracks limited to exact four low-voltage nets.
tracks=list(B.GetTracks());ns=collections.Counter(t.GetNetname()for t in tracks);assert set(ns)=={'CTRL_3V3','GND','CTRL_SWDIO','CTRL_SWCLK'} and not len(B.Zones())
# Conservative x-y projections to bounding boxes of every high-side/floating assigned pad.
# Actual cross-layer electrical clearance needs dielectric/creepage design; projections merely guard routing corridor.
def ptseg(q,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy)))if a!=b else 0
 return math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)
def inrect(q,rect):return rect[0]<=q[0]<=rect[2] and rect[1]<=q[1]<=rect[3]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def inter(a,b,c,d):
 return max(min(a[0],b[0]),min(c[0],d[0]))<=min(max(a[0],b[0]),max(c[0],d[0])) and max(min(a[1],b[1]),min(c[1],d[1]))<=min(max(a[1],b[1]),max(c[1],d[1])) and cross(a,b,c)*cross(a,b,d)<=0 and cross(c,d,a)*cross(c,d,b)<=0
def dist(a,b,r):
 if inrect(a,r)or inrect(b,r):return 0
 q=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]
 ans=1e6
 for c,d in zip(q,q[1:]+q[:1]):
  if inter(a,b,c,d):return 0
  ans=min(ans,ptseg(c,a,b),ptseg(d,a,b),ptseg(a,c,d),ptseg(b,c,d))
 return ans
def is_high(n):
 return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED'} or 'FLOAT' in n
hp=[]
for f in B.GetFootprints():
 for a in f.Pads():
  if is_high(a.GetNetname()):
   box=a.GetBoundingBox();rect=tuple(p.ToMM(i)for i in (box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()))
   hp.append((f.GetReference(),a.GetNumber(),a.GetNetname(),rect))
near=[]
for t in tracks:
 a,b=coords(t.GetStart()),coords(t.GetEnd());radius=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu) if t.GetClass()=="PCB_VIA" else t.GetWidth())/2
 for f,k,n,r in hp:
  d=dist(a,b,r)-radius
  near.append((d,t.GetNetname(),t.GetLayerName(),a,b,f,k,n))
near.sort();print('Closest projected floating/high pads:',near[:4],flush=True)
assert near[0][0]>0,near[0]
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
old=json.loads((R.parent/'pp3-gate-a5/drc.json').read_text())
def pairs(d):
 return {tuple(sorted(i['description']for i in x['items'])) for x in d['unconnected_items']}
oldp,newp=pairs(old),pairs(drc)
result=dict(footprints=len(fb),pads=sum(len(f.Pads())for f in fb.values()),all_original_uuids_and_pads_nets_preserved=True,outline_exact=True,moves_mm=moved,all_DNP=True,tracks=sum(t.GetClass()=='PCB_TRACK'for t in tracks),vias=sum(t.GetClass()=='PCB_VIA'for t in tracks),zones=len(B.Zones()),copper_object_counts_by_net=dict(ns),native_connected_groups=got,physical_drc_violations=len(drc['violations']),unconnected_before=len(old['unconnected_items']),unconnected_after=len(drc['unconnected_items']),missing_pair_descriptions_removed_count=len(oldp-newp),missing_pair_descriptions_added_count=len(newp-oldp),minimum_projected_high_pad_edge_clearance_mm=near[0],high_pad_projected_screen_count=len(hp),maximum_screen_note='Geometric x-y projection against listed floating/high pad bounding boxes, not board isolation qualification or full voltage-domain audit.')
(R/'validation.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,indent=2))
