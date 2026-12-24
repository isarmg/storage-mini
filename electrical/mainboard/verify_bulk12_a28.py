"""Read actual A28 board and exact official predecessor, not a guessed layout."""
import collections as C, hashlib,json,sys
from pathlib import Path
import pcbnew as p
from verify_host12_a26 import pp,trs,net
from verify_master_a27 import pad_sig,edge
from bulk12_a28 import INPUT,OUTPUT,PARTS,V,O,G,P
def verify(b):
 f={x.GetReference():x for x in b.GetFootprints()}
 for r in PARTS:
  assert f[r].GetAttributes()&p.FP_DNP
  assert f[r].GetValue()==PARTS[r][0]
  n=V if r in INPUT else O
  assert net(f[r],1)=={n} and net(f[r],2)=={G}
  for pos,name in zip(P[r],(n,G)):
   v,=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and pp(t.GetPosition())==pos]
   assert v.GetNetname()==name and v.GetWidth(p.F_Cu)==700000 and v.GetDrillValue()==350000
 assert net(f['RS1'],1)=={'BUCK12_PRE_SHUNT'} and net(f['RS1'],2)=={O}
 assert net(f['L5'],2)==({'BUCK12_SW'} if 'C503' in f else {''})
 if 'R547' in f:
  assert net(f['U9'],3)=={'BUCK12_CNFG'} and net(f['U9'],17)=={'BUCK12_PGOOD_LOCAL'}
 else:assert net(f['U9'],3)=={''} and net(f['U9'],17)=={''}
 return f
def main(old,new,drc):
 old,new=map(Path,(old,new));a=p.LoadBoard(str(old));b=p.LoadBoard(str(new));f=verify(b)
 af={x.GetReference():x for x in a.GetFootprints()}
 assert set(af)==set(f)
 cnt=0;changed=[]
 for r,z in af.items():
  q=f[r];assert z.GetPosition()==q.GetPosition() and z.GetOrientationDegrees()==q.GetOrientationDegrees() and z.GetLayer()==q.GetLayer()
  assert sorted(map(pad_sig,z.Pads()))==sorted(map(pad_sig,q.Pads()))
  for pad in z.Pads():
   if pad.GetNetCode():
    assert any(pad_sig(x)==pad_sig(pad) and x.GetNetname()==pad.GetNetname() for x in q.Pads());cnt+=1
  if z.GetValue()!=q.GetValue():changed.append(r)
  if r not in PARTS:assert z.GetAttributes()==q.GetAttributes()
 assert set(changed)==set(PARTS) and edge(a)==edge(b)
 at=C.Counter(map(trs,a.GetTracks()));bt=C.Counter(map(trs,b.GetTracks()))
 assert not (at-bt)
 assert {t[-1] for t in (bt-at)}=={V,O,G}
 j=json.load(open(drc));assert not j['violations'] and not j['unconnected_items']
 def zones(board):
  return C.Counter((z.GetNetname(),z.GetLayer(),str(z.Outline().COutline(0).Format()),z.GetIsRuleArea()) for z in board.Zones())
 # Format unavailable in some KiCad builds; polygon vertex signatures.
 def zone_key(z):
  q=z.Outline();return (z.GetNetname(),z.GetLayer(),z.GetIsRuleArea(),tuple(tuple(pp(q.COutline(i).CPoint(k)) for k in range(q.COutline(i).PointCount())) for i in range(q.OutlineCount())))
 assert C.Counter(map(zone_key,a.Zones()))==C.Counter(map(zone_key,b.Zones()))
 print(json.dumps(dict(parent='4910cf48f4877c4cdd610438079c7b4ba6953599',old_pcb_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),new_pcb_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),original_footprints_exact_geometry=len(af),original_assigned_pads_exact=cnt,original_copper_exact=len(a.GetTracks()),new_copper_total=len(b.GetTracks()),new_copper_added=sum((bt-at).values()),new_vias=sum(t[0]=='via' for t in (bt-at).elements()),original_zone_outlines_exact=True,original_edges_exact=True,changed_existing_empty_land_refs=sorted(changed),input_capacitance_nominal_uF=5,output_capacitance_nominal_uF=66,PCB_top_z_mm=25.1,upper_VC_z_mm=30,input_max_height_mm=1.8,output_conservative_height_mm=2.0,min_nominal_vertical_gap_mm=2.9,DRC_violations=0,DRC_unconnected=0,qualified_for_powerup=False),indent=2))
if __name__=='__main__':main(*sys.argv[1:])
