"""Independent *rebuild-only* verifier. Does not relax strict A29 candidate check.
Usage: verify_a29_rebuild.py OLD OFFICIAL_CANDIDATE REBUILT REBUILT_DRC [A28_REBUILT A28_REBUILT_DRC]
"""
import collections as C,hashlib,json,sys
from pathlib import Path
import pcbnew as p
from verify_host12_a26 import trs,pp
from verify_master_a27 import pad_sig,edge
from verify_halfbridge_a29 import zone_key,verify
def sha(x):return hashlib.sha256(Path(x).read_bytes()).hexdigest()
def load(x):return p.LoadBoard(str(x))
def drc(x):
 j=json.load(open(x));assert not j['violations'] and not j['unconnected_items']
def poly_sig(q):
 return tuple(tuple(pp(q.COutline(i).CPoint(k)) for k in range(q.COutline(i).PointCount())) for i in range(q.OutlineCount()))
def ps(q):
 geom=pad_sig(q);poly=()
 if q.GetShape()==p.PAD_SHAPE_CUSTOM:
  poly=poly_sig(q.GetEffectivePolygon(p.F_Cu if q.IsOnLayer(p.F_Cu) else p.B_Cu))
 return (geom,q.GetNetname(),q.GetOrientationDegrees(),q.GetRoundRectCornerRadius(),poly)
def fp(f):
 return (pp(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer(),f.GetValue(),f.GetAttributes(),
 f.GetFPID().GetLibNickname(),f.GetFPID().GetLibItemName(),C.Counter(map(ps,f.Pads())))
def ts(t):
 base=trs(t)
 if isinstance(t,p.PCB_VIA):return base+(t.GetFillingMode(),t.GetCappingMode(),t.GetFrontTentingMode(),t.GetBackTentingMode())
 return base
def physical_exact(a,b):
 af={f.GetReference():fp(f) for f in a.GetFootprints()};bf={f.GetReference():fp(f) for f in b.GetFootprints()}
 assert af==bf
 assert C.Counter(map(ts,a.GetTracks()))==C.Counter(map(ts,b.GetTracks()))
 assert edge(a)==edge(b)
 assert C.Counter(map(zone_key,a.Zones()))==C.Counter(map(zone_key,b.Zones()))
 return dict(footprints=len(af),pad_objects=sum(f.GetPadCount() for f in a.GetFootprints()),tracks=len(a.GetTracks()),via_flags_exact=True,zone_outlines=len(a.Zones()),native_edges_exact=True)
def filled_xor(a,b,predecessor=False):
 az={zone_key(z):z for z in a.Zones()};bz={zone_key(z):z for z in b.Zones()};assert az.keys()==bz.keys()
 rows=[]
 for k,z in az.items():
  n=bz[k];layer=z.GetLayer()
  x=p.SHAPE_POLY_SET(z.GetFilledPolysList(layer));x.BooleanXor(n.GetFilledPolysList(layer))
  diff=x.Area()/1e12
  if diff>1e-9:
   area=z.GetFilledPolysList(layer).Area()/1e12
   row=dict(net=z.GetNetname(),layer=a.GetLayerName(layer),old_area_mm2=round(area,12),new_area_mm2=round(n.GetFilledPolysList(layer).Area()/1e12,12),xor_mm2=round(diff,12),relative_xor_pct=round(diff/area*100,8))
   assert row['layer']=='F.Cu' and row['net'] in ({'TRAY12_SRC','TRAY1_12V','TRAY2_12V','TRAY3_12V'} if predecessor else {'TRAY12_SRC','TRAY1_12V','TRAY2_12V'}),row
   assert diff<(.06 if predecessor else .02) and diff/area<(.0008 if predecessor else .0003),row
   rows.append(row)
 return sorted(rows,key=lambda r:(r['net'],r['old_area_mm2']))
def main():
 old,ca,re,rd,*more=sys.argv[1:]
 a,b,c=map(load,(old,ca,re));drc(rd);verify(b);verify(c)
 exact=physical_exact(b,c);old_t=C.Counter(map(ts,a.GetTracks()));assert not old_t-C.Counter(map(ts,b.GetTracks())) and not old_t-C.Counter(map(ts,c.GetTracks()))
 diff=filled_xor(b,c)
 out=dict(status='rebuild-only bounded zone-fill order variation; strict candidate regression remains required independently',baseline_sha256=sha(old),candidate_sha256=sha(ca),rebuilt_sha256=sha(re),exact_candidate_rebuild_physical=exact,old_copper_exact=len(a.GetTracks()),new_track_delta_exact=True,DRC_violations=0,DRC_unconnected=0,filled_polygon_xor_per_zone=diff,other_zone_filled_polygon_xor_zero=True,allowance_mm2_per_zone=.02,relative_allowance_pct=.03)
 if more:
  x,y=more;d=load(x);drc(y);out['a28_predecessor_source_rebuild']={'official_sha256':sha(old),'rebuilt_sha256':sha(x),'physical_exact':physical_exact(a,d),'filled_polygon_xor_per_zone':filled_xor(a,d,predecessor=True),'drc_0_0':True,'observed_predecessor_only_allowance_mm2':.06,'relative_allowance_pct':.08}
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
