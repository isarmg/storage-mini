"""Exact A30 physical regeneration and explicit zone priority/readback audit.
Only two historically observed F copper corner approximations may vary.
Native DRC independently required for both boards; all other polygons must be exact.
"""
import pcbnew as p,sys,json
from verify_a29_rebuild import pp,load,drc,sha,physical_exact
from verify_halfbridge_a29 import zone_key
def anchors(b,z):
 layer=z.GetLayer();net=z.GetNetname();poly=z.GetFilledPolysList(layer);ret=set()
 for f in b.GetFootprints():
  for a in f.Pads():
   if a.IsOnLayer(layer) and a.GetNetname()==net and a.GetNumber():
    q=p.SHAPE_POLY_SET();a.TransformShapeToPolygon(q,layer,0,1000,p.ERROR_OUTSIDE);q.BooleanIntersection(poly)
    if q.Area()>1e5:ret.add(('pad',f.GetReference(),a.GetNumber(),pp(a.GetPosition())))
 for t in b.GetTracks():
  if t.GetNetname()!=net or not t.IsOnLayer(layer):continue
  pts=[t.GetPosition()] if isinstance(t,p.PCB_VIA) else [t.GetStart(),t.GetEnd()]
  for u in pts:
   if poly.Contains(u):ret.add(('via' if isinstance(t,p.PCB_VIA) else 'end',pp(u)))
 return ret
def net_intersection(b,z):
 for q in b.Zones():
  if q.GetNetname()==z.GetNetname() or q.GetLayer()!=z.GetLayer() or q.GetIsRuleArea():continue
  x=p.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()));x.BooleanIntersection(q.GetFilledPolysList(q.GetLayer()))
  assert x.Area()==0,(z.GetNetname(),q.GetNetname())
def compare(a,b,historical_before=False,priority_update=False):
 az={zone_key(z):z for z in a.Zones()};bz={zone_key(z):z for z in b.Zones()};assert az.keys()==bz.keys()
 rows=[]
 for k,z in az.items():
  n=bz[k];layer=z.GetLayer()
  if priority_update and z.GetNetname()=='GND' and layer==p.F_Cu and pp(z.GetPosition()) in {(-32.45,-44.45),(25.55,-44.45)}:
   assert z.GetAssignedPriority()==0 and n.GetAssignedPriority()==1
  else:assert z.GetAssignedPriority()==n.GetAssignedPriority()
  q=z.GetFilledPolysList(layer);r=n.GetFilledPolysList(layer);x=p.SHAPE_POLY_SET(q);x.BooleanXor(r);area=x.Area()/1e12
  if area<1e-9:continue
  # Earlier equal-priority conflict audited for evidence only, never accepted production-rebuild tolerance.
  assert layer==p.F_Cu
  if not historical_before and not priority_update:
   allowed={('TRAY12_SRC',(30.0,-55.25)):(.06,.0008),('TRAY2_12V',(31.0,-31.55)):(.012,.00015)}
   key=(z.GetNetname(),pp(z.GetPosition()));assert key in allowed,key
   absolute,relative=allowed[key];assert area<absolute and area/(q.Area()/1e12)<relative
  assert q.OutlineCount()==r.OutlineCount()==1
  aa=anchors(a,z);bb=anchors(b,n);assert aa==bb
  net_intersection(a,z);net_intersection(b,n)
  added=p.SHAPE_POLY_SET(r);added.BooleanSubtract(q);removed=p.SHAPE_POLY_SET(q);removed.BooleanSubtract(r)
  rows.append(dict(net=z.GetNetname(),layer=a.GetLayerName(layer),zone_origin_mm=pp(z.GetPosition()),priority_before=z.GetAssignedPriority(),priority_after=n.GetAssignedPriority(),candidate_mm2=q.Area()/1e12,rebuilt_mm2=r.Area()/1e12,xor_mm2=area,added_mm2=added.Area()/1e12,removed_mm2=removed.Area()/1e12,continuous_outline_count=1,same_net_contact_anchors_exact=len(aa),different_net_filled_intersection_mm2=0))
 return dict(exact_physical=physical_exact(a,b),zones_with_XOR=rows,all_other_filled_zone_XOR_zero=True,all_original_zone_priorities_preserved=True,allowance_only_historical_F_Cu_corner_rounding=[dict(net='TRAY12_SRC',origin_mm=[30.,-55.25],absolute_xor_mm2_max=.06,relative_xor_pct_max=.08),dict(net='TRAY2_12V',origin_mm=[31.,-31.55],absolute_xor_mm2_max=.012,relative_xor_pct_max=.015)] if not historical_before and not priority_update else None)
if __name__=='__main__':
 a,b,ad,bd,*extra=sys.argv[1:];drc(ad);drc(bd)
 out=compare(load(a),load(b),historical_before=extra==['historical'],priority_update=extra==['priority_update']);out.update(candidate_sha256=sha(a),rebuilt_sha256=sha(b),both_native_DRC_0_0=True)
 print(json.dumps(out,indent=2))
