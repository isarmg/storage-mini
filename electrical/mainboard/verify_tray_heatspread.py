"""Read back actual filled native copper and ensure old nets/placement preserved."""
import collections as C,hashlib,json,sys
from pathlib import Path
import pcbnew as p
from verify_host12_a26 import pp,trs
from verify_master_a27 import pad_sig,edge,verify
from tray_heatspread import VIAS,REGIONS,xy
def verify_change(old,b):
 assert edge(old)==edge(b)
 a=C.Counter(map(trs,old.GetTracks()));c=C.Counter(map(trs,b.GetTracks()))
 assert not a-c and sum((c-a).values())==len(VIAS)
 f={x.GetReference():x for x in b.GetFootprints()};of={x.GetReference():x for x in old.GetFootprints()}
 assert set(f)==set(of)
 for r,g in of.items():
  h=f[r]
  assert (g.GetPosition(),g.GetLayer(),g.GetOrientationDegrees(),g.GetAttributes(),g.GetValue())==(h.GetPosition(),h.GetLayer(),h.GetOrientationDegrees(),h.GetAttributes(),h.GetValue()),r
  assert C.Counter((pad_sig(q),q.GetNetname()) for q in g.Pads())==C.Counter((pad_sig(q),q.GetNetname()) for q in h.Pads()),r
 verify(b)
 for n,x,y in VIAS:
  v=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetPosition()==xy(x,y)]
  assert len(v)==1 and v[0].GetNetname()==n and v[0].IsTented(p.F_Cu) and v[0].IsTented(p.B_Cu),(n,x,y)
 def zonekey(z):
  return (z.GetNetname(),z.GetLayer(),str(z.Outline().Format()))
 orig=C.Counter(zonekey(z) for z in old.Zones());new=C.Counter(zonekey(z) for z in b.Zones())
 assert not orig-new
 sel=[z for z in b.Zones() if zonekey(z) not in orig]
 assert len(sel)==12
 def points(line):
  return [[p.ToMM(line.CPoint(i).x)-75,p.ToMM(line.CPoint(i).y)-75] for i in range(line.PointCount())]
 out=[]
 for z in sel:
  q=z.GetFilledPolysList(z.GetLayer());assert q.OutlineCount()==1 and q.Area()>30e12
  out.append(dict(net=z.GetNetname(),layer=b.GetLayerName(z.GetLayer()),area_mm2=q.Area()/1e12,polygons=[dict(outer=points(q.COutline(k)),holes=[points(q.CHole(k,h)) for h in range(q.HoleCount(k))]) for k in range(q.OutlineCount())]))
 exposed=[]
 for r,g in f.items():
  for pad in g.Pads():
   if not pad.IsOnLayer(p.F_Mask):continue
   q=pad.GetBoundingBox();x,y,w,h=[p.ToMM(v) for v in (q.GetX(),q.GetY(),q.GetWidth(),q.GetHeight())];x-=75;y-=75
   if any(x+w>=cx-9 and x<=cx+9 and y+h>=cy-7 and y<=cy+7 for _,cx,cy,_ in REGIONS):
    exposed.append(dict(ref=r,pin=pad.GetNumber(),net=pad.GetNetname(),bbox_mm=[x,y,w,h]))
 return dict(exposed_front_land_boxes_mm=exposed,original_copper_exact=sum(a.values()),added_vias=len(VIAS),power_vias=len(VIAS)-1,ground_stitch_vias=1,original_footprints_exact=len(f),original_pad_objects_exact=sum(z.GetPadCount() for z in f.values()),original_zone_outlines_exact=sum(orig.values()),added_zones=len(sel),front_area_mm2=sum(z['area_mm2'] for z in out if z['layer']=='F.Cu'),inner_area_mm2=sum(z['area_mm2'] for z in out if z['layer']!='F.Cu'),zones=out,native_edges_exact=True)
if __name__=='__main__':
 old,new,drc=sys.argv[1:4]
 b=p.LoadBoard(new);a=p.LoadBoard(old);d=verify_change(a,b)
 j=json.load(open(drc));assert not j['violations'] and not j['unconnected_items']
 d.update(baseline_sha256=hashlib.sha256(Path(old).read_bytes()).hexdigest(),actual_pcb_sha256=hashlib.sha256(Path(new).read_bytes()).hexdigest(),DRC_violations=0,DRC_unconnected=0,powerup_qualified=False)
 print(json.dumps(d,indent=2))
