"""Actual A39 native placement density and unassigned function group audit. No electrical design claims."""
from pathlib import Path
from collections import Counter
import json, math, pcbnew as p
O=Path(__file__).resolve().parent
b=p.LoadBoard(str(O/'SM128-mainboard.kicad_pcb'));fs={x.GetReference():x for x in b.GetFootprints()};m=json.loads((O/'placement.json').read_text());cs={r['ref']:r for r in m['components']}
def pos(x):v=x.GetPosition();return p.ToMM(v.x),p.ToMM(v.y)
def box(f):
 q=f.GetCourtyard(f.GetLayer()).BBox()
 return (p.ToMM(q.GetX())-75,p.ToMM(q.GetY())-75,p.ToMM(q.GetRight())-75,p.ToMM(q.GetBottom())-75)
def area_union(rects):
 xs=sorted(set(v for r in rects for v in (r[0],r[2])));total=0
 for l,r in zip(xs,xs[1:]):
  ys=sorted((b[1],b[3]) for b in rects if b[0]<r and b[2]>l)
  merged=[]
  for a,c in ys:
   if not merged or a>merged[-1][1]:merged.append([a,c])
   else:merged[-1][1]=max(merged[-1][1],c)
  total+=(r-l)*sum(c-a for a,c in merged)
 return total
boxes={r:box(f) for r,f in fs.items() if f.GetCourtyard(f.GetLayer()).OutlineCount()>0}
res={}
for side in ('F','B'):
 tiles=[]
 for x in range(-40,40,20):
  for y in range(-40,40,20):
   rects=[];refs=[]
   for r,v in boxes.items():
    if cs[r]['side']!=side:continue
    l,b,rgt,top=max(v[0],x),max(v[1],y),min(v[2],x+20),min(v[3],y+20)
    if l<rgt and b<top:rects.append((l,b,rgt,top));refs.append(r)
   tiles.append({'window_relative_xy_mm':[x,y,x+20,y+20],'bounding_rect_union_fraction':round(area_union(rects)/400,6),'courtyards_intersecting_window':len(refs),'refs':sorted(refs)})
 res[side]=sorted(tiles,key=lambda x:-x['bounding_rect_union_fraction'])[:4]
groups={}
for k in sorted(set(r['group'] for r in cs.values())):
 f=[fs[r] for r,c in cs.items() if c['group']==k]
 groups[k]=dict(footprints=len(f),native_pad_objects=sum(x.GetPadCount() for x in f),assigned_pad_objects=sum(z.GetNetCode()>0 for x in f for z in x.Pads()),front=sum(x.GetLayerName()=='F.Cu' for x in f),rear=sum(x.GetLayerName()=='B.Cu' for x in f))
refs={}
for r in ['U1','U21','U22','U23','U24','U26','J1','J2','J8','U18','U51','U6','U7','D3','U8','U15','U36','U37','U49','U33','U34','U35']:
 f=fs[r];refs[r]={'native_value':f.GetValue(),'pads':f.GetPadCount(),'assigned':sum(x.GetNetCode()>0 for x in f.Pads()),'attrs':f.GetAttributes(),'side':f.GetLayerName()}
coverage=[]
for u,items in {'U16':{5:'C210',23:'C433',29:'C434',36:'C431',41:'C430',42:'C432',43:'C860'},'U12':{6:'C861'},'U17':{5:'C862',6:'C863'}}.items():
 for pin,r in items.items():
  t=next(q for q in fs[u].Pads() if q.GetNumber()==str(pin));f=fs[r]
  coverage.append({'target':u,'pin':pin,'placed_candidate':r,'side':f.GetLayerName(),'nominal_pin_projection_mm':round(math.dist(pos(t),pos(f)),5),'assigned':sum(x.GetNetCode()>0 for x in f.Pads())})
print(json.dumps(dict(scope='20x20 central tile exact union of native courtyard bounding rectangles (conservative projection, excludes outer rim; not routed congestion or physical overlap certification)',most_occupied_tiles=res,group_coverage=groups,named_blockers=refs,local_supply_candidate_coverage=coverage),indent=2,ensure_ascii=False))
