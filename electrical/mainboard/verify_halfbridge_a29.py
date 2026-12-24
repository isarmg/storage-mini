"""Actual manufacturer pad geometry, filled/capped vias, exact predecessor regression."""
import pcbnew as p
from halfbridge_a29 import S,V,G,VIP
from host12_a26 import xy,pos
from verify_host12_a26 import pp,trs,net
from verify_master_a27 import pad_sig,edge
import math,collections as C,hashlib,json,sys
from pathlib import Path
PINS={'QB1':{'1':S,'2':S,'3':S,'4':'BUCK12_HO','5':V},'QB2':{'1':G,'2':G,'3':G,'4':'BUCK12_LO','5':S},
'L5':{'1':'BUCK12_PRE_SHUNT','2':S},'C503':{'1':G,'2':V}}
def verify(b):
 f={x.GetReference():x for x in b.GetFootprints()}
 for r,ps in PINS.items():
  assert f[r].GetAttributes()&p.FP_DNP
  for k,n in ps.items():assert net(f[r],k)=={n},(r,k,n,net(f[r],k))
 for r,ns in VIP.items():
  for n,pts in ns.items():
   poly=p.SHAPE_POLY_SET()
   for a in f[r].Pads():
    if a.GetNetname()==n:
     z=p.SHAPE_POLY_SET();a.TransformShapeToPolygon(z,p.F_Cu,0,1000,p.ERROR_OUTSIDE);poly.BooleanAdd(z)
   for x,y in pts:
    v,=[z for z in b.GetTracks() if isinstance(z,p.PCB_VIA) and z.GetPosition()==xy(x,y)]
    assert v.GetNetname()==n and v.GetFillingMode()==p.FILLING_MODE_FILLED and v.GetCappingMode()==p.CAPPING_MODE_CAPPED
    rr=p.ToMM(v.GetWidth(p.F_Cu))/2
    assert all(poly.Contains(xy(x+rr*math.cos(i*math.pi/32),y+rr*math.sin(i*math.pi/32))) for i in range(64)),(r,n,x,y)
 assert f['C503'].GetLayer()==p.B_Cu and pos(f['C503'].GetPosition())==(49.45,22.4)
 assert 'GCJ188R72A104KA01D' in f['C503'].GetValue()
 if 'R547' in f:
  assert net(f['U9'],3)=={'BUCK12_CNFG'} and net(f['U9'],5)=={'BUCK12_EXTCOMP'} and net(f['U9'],17)=={'BUCK12_PGOOD_LOCAL'}
 else:assert net(f['U9'],3)=={''} and net(f['U9'],5)=={''} and net(f['U9'],17)=={''}
 assert net(f['RS1'],1)=={'BUCK12_PRE_SHUNT'} and net(f['RS1'],2)=={'TRAY12_SRC'}
 return f
def zone_key(z):
 q=z.Outline();return (z.GetNetname(),z.GetLayer(),z.GetIsRuleArea(),tuple(tuple(pp(q.COutline(i).CPoint(k)) for k in range(q.COutline(i).PointCount())) for i in range(q.OutlineCount())))
def main(old,new,drc):
 old,new=map(Path,(old,new));a=p.LoadBoard(str(old));b=p.LoadBoard(str(new));f=verify(b);af={x.GetReference():x for x in a.GetFootprints()}
 assert set(f)-set(af)=={'C503'} and set(af)<=set(f)
 assigned=0;changes=[]
 for r,z in af.items():
  q=f[r];assert z.GetPosition()==q.GetPosition() and z.GetOrientationDegrees()==q.GetOrientationDegrees() and z.GetLayer()==q.GetLayer() and z.GetAttributes()==q.GetAttributes() and z.GetValue()==q.GetValue()
  assert sorted(map(pad_sig,z.Pads()))==sorted(map(pad_sig,q.Pads()))
  for k in z.Pads():
   if k.GetNetCode():
    assert any(pad_sig(x)==pad_sig(k) and x.GetNetname()==k.GetNetname() for x in q.Pads());assigned+=1
  if {x.GetNetname() for x in q.Pads()}!={x.GetNetname() for x in z.Pads()}:changes.append(r)
 assert set(changes)=={'QB1','QB2','L5'}
 at=C.Counter(map(trs,a.GetTracks()));bt=C.Counter(map(trs,b.GetTracks()))
 assert not at-bt and {t[-1] for t in bt-at}=={V,S,G}
 assert edge(a)==edge(b) and C.Counter(map(zone_key,a.Zones()))==C.Counter(map(zone_key,b.Zones()))
 j=json.load(open(drc));assert not j['violations'] and not j['unconnected_items']
 oldzones={zone_key(z):z for z in a.Zones()};fill_changes={}
 for z in b.Zones():
  prev=oldzones[zone_key(z)];oa=prev.GetFilledArea()/1e12;na=z.GetFilledArea()/1e12
  if abs(oa-na)>1e-6:
   key=z.GetNetname()+' '+b.GetLayerName(z.GetLayer())
   assert key in {'TRAY12_SRC In4.Cu','TRAY12_SRC In6.Cu','GND In8.Cu'} and na/oa>.99
   fill_changes[key]={'old_mm2':round(oa,6),'new_mm2':round(na,6),'change_pct':round((na/oa-1)*100,6)}
 assert len(fill_changes)==3
 # Exact new copper per layer; a via is separately counted, not assumed length.
 lengths=C.defaultdict(float);via=C.Counter()
 for t in b.GetTracks():
  k=trs(t)
  if at[k]:at[k]-=1;continue
  if isinstance(t,p.PCB_VIA):via[t.GetNetname()]+=1
  else:lengths[t.GetNetname()+' '+b.GetLayerName(t.GetLayer())]+=p.ToMM(t.GetLength())
 # Actual C503 rear leads to exact power via centres.
 cap={z.GetNumber():pos(z.GetPosition()) for z in f['C503'].Pads()}
 leads={'VIN':math.dist(cap['2'],(49.85,21.0)),'GND':math.dist(cap['1'],(49.235,23.90275))}
 print(json.dumps(dict(parent='1288c70415e63a557ebc8a774085db27e8343eb7',old_pcb_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),new_pcb_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),old_footprints_geometry_exact=len(af),old_assigned_pads_exact=assigned,old_copper_exact=len(a.GetTracks()),new_footprints=len(f),new_pads=sum(z.GetPadCount() for z in f.values()),new_copper_total=len(b.GetTracks()),new_copper_added=sum((bt-C.Counter(map(trs,a.GetTracks()))).values()),new_vias=via,new_track_lengths_mm={k:round(v,6) for k,v in lengths.items()},changed_existing_empty_pad_refs=sorted(changes),new_ref='C503',new_cap_local_rear_leads_mm={k:round(v,6) for k,v in leads.items()},all_19_via_annuli_inside_actual_pad_polygon_and_filled_capped=True,old_zone_outlines_exact=True,actual_zone_fill_changes=fill_changes,all_other_filled_areas_exact=True,old_edges_exact=True,DRC_violations=0,DRC_unconnected=0,powerup_qualified=False),indent=2))
if __name__=='__main__':main(*sys.argv[1:])
