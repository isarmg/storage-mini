"""Independently read back A27 actual pin/copper changes, all original assigned networks and board edges."""
import collections as C,hashlib,json,sys
from pathlib import Path
import pcbnew as p
from verify_host12_a26 import pp,trs,net
G='GND';EN='BUCK12_EN_SAFE';PERMIT='BUCK12_PERMIT_LOCAL';PRE='BUCK12_PRE_SHUNT';BUS='TRAY12_SRC'
PINS={'U9':{'19':EN,'18':G,'16':G,'13':'BUCK12_HO','11':'BUCK12_LO'},'R501':{'1':EN,'2':G},'R502':{'1':EN,'2':PERMIT},'QB1':{'4':'BUCK12_HO'},'QB2':{'4':'BUCK12_LO'},'RS1':{'1':PRE,'2':BUS},'R205':{'2':PRE},'R218':{'2':BUS},'L5':{'1':PRE}}
def pad_sig(q):return(q.GetNumber(),pp(q.GetPosition()),tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetLayerSet().FmtBin())
def edge(board):
 r=[]
 for z in board.GetDrawings():
  if z.GetLayer()!=p.Edge_Cuts:continue
  k=z.GetShape();q=[pp(z.GetStart()),pp(z.GetEnd())]
  if k==p.SHAPE_T_ARC:q.append(pp(z.GetArcMid()))
  if k==p.SHAPE_T_BEZIER:q.extend([pp(z.GetBezierC1()),pp(z.GetBezierC2())])
  r.append((k,tuple(q)))
 return C.Counter(r)
def xy(x,y):return p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))
def verify(b):
 f={x.GetReference():x for x in b.GetFootprints()}
 for ref,ps in PINS.items():
  for n,v in ps.items():assert net(f[ref],n)=={v},(ref,n,v,net(f[ref],n))
 for ref in ('R501','R502','U9','QB1','QB2','L5','RS1'):
  assert f[ref].GetAttributes()&p.FP_DNP
 if 'C503' in f:
  from verify_halfbridge_a29 import verify as verify_halfbridge
  verify_halfbridge(b)
 else:
  assert net(f['L5'],2)=={''}
  for ref in ('QB1','QB2'):
   assert all(net(f[ref],n)=={''} for n in ('1','2','3','5'))
 if 'R547' in f:
  assert net(f['U9'],3)=={'BUCK12_CNFG'} and net(f['U9'],17)=={'BUCK12_PGOOD_LOCAL'}
 else:assert net(f['U9'],3)=={''} and net(f['U9'],17)=={''}
 for n,refs in [(PERMIT,{'R502'}),(EN,{'U9','R501','R502'})]:
  assert {r for r,z in f.items() if any(a.GetNetname()==n for a in z.Pads())}==refs
 assert 'SRP1238A-6R8M' in f['L5'].GetValue()
 assert len([z for z in f['L5'].Pads() if z.IsOnLayer(p.F_Cu)])==2
 assert {z.GetNumber():tuple(round(p.ToMM(q),5) for q in (*tuple(z.GetPosition()-f['L5'].GetPosition()),*z.GetSize())) for z in f['L5'].Pads()}=={'1':(-5.55,0,3.1,5.0),'2':(5.55,0,3.1,5.0)}
 reg={}
 for z in b.Zones():
  if z.GetNetname()==PRE:
   assert z.GetLayer() in (p.In3_Cu,p.In5_Cu) and z.IsFilled()
   q=z.GetFilledPolysList(z.GetLayer())
   assert all(q.Contains(xy(*v)) for v in [(30.15,21.7),(30.15,22.9),(30.15,24.1),(45.2,34.65),(46.2,34.65),(47.2,34.65)])
   assert q.OutlineCount()==1;reg[str(z.GetLayer())]=q.Area()/1e12
  if z.GetNetname()==BUS and not z.GetIsRuleArea() and z.GetLayer() in (p.In4_Cu,p.In6_Cu):
   q=z.GetFilledPolysList(z.GetLayer());assert not any(q.Contains(xy(*v)) for v in [(53.5,10.1),(49.5,32.55)])
 assert len(reg)==2
 assert sum(z.GetIsRuleArea() and z.GetDoNotAllowZoneFills() for z in b.Zones())==4
 return reg
if __name__=='__main__':
 o=Path(sys.argv[1]);n=Path(sys.argv[2]);b=p.LoadBoard(str(n));old=p.LoadBoard(str(o));areas=verify(b)
 assert edge(old)==edge(b)
 assert not(C.Counter(map(trs,old.GetTracks()))-C.Counter(map(trs,b.GetTracks())))
 f={x.GetReference():x for x in b.GetFootprints()};of={x.GetReference():x for x in old.GetFootprints()}
 allowed={'L5','R206','C89','C91','C92'};changed=[];num=0
 for r,a in of.items():
  z=f[r]
  assert a.GetLayer()==z.GetLayer() and a.GetOrientationDegrees()==z.GetOrientationDegrees()
  if a.GetPosition()!=z.GetPosition() or sorted(map(pad_sig,a.Pads()))!=sorted(map(pad_sig,z.Pads())):
   assert r in allowed;changed.append(r)
  for q in a.Pads():
   if q.GetNetCode():
    assert any(pad_sig(v)==pad_sig(q) and v.GetNetname()==q.GetNetname() for v in z.Pads()),(r,q.GetNumber());num+=1
 assert set(changed)==allowed
 assert set(f)-set(of)=={'R501','R502'}
 j=json.load(open(sys.argv[3]));assert not j['violations'] and not j['unconnected_items']
 print(json.dumps(dict(parent='30ee31217cca735b1e18fcd25aa5bf8a7c9f4c34',old_pcb_sha256=hashlib.sha256(o.read_bytes()).hexdigest(),new_pcb_sha256=hashlib.sha256(n.read_bytes()).hexdigest(),original_copper_exact=len(old.GetTracks()),original_assigned_pads_exact=num,original_unchanged_footprints_geometry=len(of)-len(changed),locally_changed_unassigned_geometry=sorted(changed),new_refs=sorted(set(f)-set(of)),footprints=len(f),pad_objects=sum(z.GetPadCount() for z in f.values()),copper_objects=len(b.GetTracks()),via_objects=sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),native_edges_exact=True,pre_shunt_plane_areas_mm2=areas,kelvin_vias_isolated_from_source_pours=True,DRC_violations=0,DRC_unconnected=0,master_not_powerup_qualified=True),indent=2))
