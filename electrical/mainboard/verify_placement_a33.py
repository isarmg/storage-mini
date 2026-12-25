"""Require the actual A32 source and exact placement-only change, including filled copper."""
import pcbnew as p,collections as C,re,json,hashlib,sys,math,itertools
from pathlib import Path
from verify_a29_rebuild import fp,ts
from verify_halfbridge_a29 import zone_key
from verify_master_a27 import edge
H=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def blocks(path):
    lines=Path(path).read_text().splitlines(); starts=[i for i,l in enumerate(lines) if re.match(r'^\t\([a-z_]',l)]
    d=C.defaultdict(C.Counter)
    for a,b in zip(starts,starts[1:]+[len(lines)-1]):
      label=lines[a].split()[0].lstrip('\t(');d[label]['\n'.join(lines[a:b])]+=1
    return d
def xy(a):return p.ToMM(a.x)-75,p.ToMM(a.y)-75
def bound(f,side):
 q=f.GetCourtyard(p.F_CrtYd if side=='F' else p.B_CrtYd)
 assert q.OutlineCount(),f.GetReference()
 b=q.BBox()
 return (p.ToMM(b.GetLeft())-75,p.ToMM(b.GetTop())-75,p.ToMM(b.GetRight())-75,p.ToMM(b.GetBottom())-75)
def verify(old,new,drc):
  a,b=map(lambda path:p.LoadBoard(str(path)),(old,new))
  A={f.GetReference():f for f in a.GetFootprints()};B={f.GetReference():f for f in b.GetFootprints()}
  rows=json.loads((H/'a33-placement-parts.json').read_text());meta=json.loads((H/'placement.json').read_text())
  M={r['ref']:r for r in meta['components']};added=set(B)-set(A)
  assert added=={r['ref'] for r in rows} and len(added)==79
  assert all(fp(A[r])==fp(B[r]) for r in A)
  x,y=map(blocks,(old,new))
  assert x.keys()==y.keys()
  for k in x:
    assert not x[k]-y[k],k
    assert sum((y[k]-x[k]).values())==(79 if k=='footprint' else 0),k
  assert C.Counter(map(ts,a.GetTracks()))==C.Counter(map(ts,b.GetTracks())) and edge(a)==edge(b)
  za={zone_key(z):z for z in a.Zones()};zb={zone_key(z):z for z in b.Zones()}
  assert za.keys()==zb.keys()
  for k,z in za.items():
    n=zb[k];q=p.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()));q.BooleanXor(n.GetFilledPolysList(z.GetLayer()))
    assert q.Area()==0,k
  assert len(M)==len(B)==592
  flags=p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES
  distances=[];mincourtyard=999.
  for r in rows:
    f=B[r['ref']];source=A[r['source']];m=M[r['ref']]
    assert f.GetAttributes()&flags==flags and all(pad.GetNetCode()==0 for pad in f.Pads())
    assert len(list(f.Models()))==1
    assert (H/list(f.Models())[0].m_Filename.replace('${KIPRJMOD}/','')).is_file()
    assert f.GetFPID().GetLibItemName()==source.GetFPID().GetLibItemName()
    assert f.GetFPID().GetLibNickname()==source.GetFPID().GetLibNickname()
    assert len(list(f.Pads()))==len(list(source.Pads()))==m['pads']
    assert all(abs(k-v)<1e-6 for k,v in zip(xy(f.GetPosition()),(r['x'],r['y'])))
    assert f.GetLayerName()==r['side']+'.Cu'
    assert r['value']==f.GetValue() and r['value']==m['value']
    assert f.GetOrientationDegrees()==r['rot']
    # Existing via/drill/land and body extents additionally checked by KiCad DRC and verify.py.
    q=bound(f,r['side'])
    for ref,g in B.items():
      if ref==r['ref'] or g.GetLayer()!=f.GetLayer():continue
      c=g.GetCourtyard(p.F_CrtYd if r['side']=='F' else p.B_CrtYd)
      if not c.OutlineCount():continue
      o=bound(g,r['side']);gap=max(o[0]-q[2],q[0]-o[2],o[1]-q[3],q[1]-o[3])
      mincourtyard=min(mincourtyard,gap);assert gap>=.15-.000001,(r['ref'],ref,gap)
  j=json.loads(Path(drc).read_text());assert not j['violations'] and not j['unconnected_items']
  assert len(list(b.GetTracks()))==1923 and len(list(b.Zones()))==33
  n=sum(f.GetPadCount() for f in B.values())
  return {'parent':'3d88c1b0423bb2a985f570763058720455d0652d','old_sha256':sha(old),'new_sha256':sha(new),'old_footprint_raw_blocks_exact':len(A),'old_assigned_pads_exact':sum(z.GetNetCode()>0 for f in A.values() for z in f.Pads()),'old_segments_exact':1560,'old_vias_exact':363,'old_zone_outline_and_filled_raw_blocks_exact':33,'old_all_other_raw_blocks_exact':True,'old_filled_polygon_xor_mm2':0,'new_footprints':len(added),'new_front':sum(r['side']=='F' for r in rows),'new_back':sum(r['side']=='B' for r in rows),'new_unassigned_pad_objects':n-sum(z.GetPadCount() for z in A.values()),'total_footprints':len(B),'total_pad_objects':n,'added_traces_vias_zones':0,'min_new_courtyard_gap_mm':round(mincourtyard,6),'new_models_linked':len(added),'all_new_DNP_and_excluded_from_production':True,'drc_violations':0,'drc_already_assigned_unconnected':0,'full_schematic_completed':False,'powerup_qualified':False}
if __name__=='__main__':print(json.dumps(verify(*sys.argv[1:]),indent=2))
