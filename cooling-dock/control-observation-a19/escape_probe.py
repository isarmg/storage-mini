#!/usr/bin/python3
"""Read-only conservative native bank escape screen; no source remap, via-in-pad or isolation crossing."""
import pcbnew as p,pathlib,numpy as np,collections,json,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-iso-a18/DOCK-CENTRAL-ISO-A18.kicad_pcb'));F={f.GetReference():f for f in B.GetFootprints()}
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(q):return tuple(p.ToMM(v)for v in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
primary=max(rect(q.GetBoundingBox())[2]for q in F['U507'].Pads()if int(q.GetNumber())<=8)
def search(pin,step,sep):
 src=next(q for q in F['U507'].Pads()if q.GetNumber()==pin);net=src.GetNetname()
 # right-side bank local boundary is larger than all possible escapes from pad enclosure
 X=np.arange(14.5,20.500001,step);Y=np.arange(.5,7.500001,step);xx,yy=np.meshgrid(X,Y)
 block=(xx<primary+sep+.1-1e-9);via=(xx<primary+sep+.3-1e-9)
 def rmask(m,r,e):
  x,y,X,Y=r;m|=(xx>=x-e-1e-9)&(xx<=X+e+1e-9)&(yy>=y-e-1e-9)&(yy<=Y+e+1e-9)
 def lmask(m,a,b,e):
  dx,dy=b[0]-a[0],b[1]-a[1];de=dx*dx+dy*dy
  t=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/de,0,1)if de else 0
  m|=(xx-a[0]-t*dx)**2+(yy-a[1]-t*dy)**2<e*e+1e-12
 for f in F.values():
  for q in f.Pads():
   if q.m_Uuid.AsString()!=src.m_Uuid.AsString() and q.IsOnLayer(p.F_Cu):rmask(block,rect(q.GetBoundingBox()),.3)
   # no via in any pad, including source; full 0.2 drill/annulus escape margin
   rmask(via,rect(q.GetBoundingBox()),.5)
 for t in B.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd())
  if t.GetClass()=='PCB_VIA':
   r=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
   lmask(block,a,b,r+.3);lmask(via,a,b,r+.5)
  else:
   r=p.ToMM(t.GetWidth())/2
   if t.GetLayer()==p.F_Cu:lmask(block,a,b,r+.3)
   lmask(via,a,b,r+.5)
 a,b=xy(src.GetPosition());start=(int(round((b-Y[0])/step)),int(round((a-X[0])/step)))
 assert not block[start]
 seen={start};q=collections.deque([start]);exits=[];vpos=[]
 while q:
  y,x=q.popleft()
  if not via[y,x]:vpos.append((round(X[x],6),round(Y[y],6)))
  if y in (0,len(Y)-1)or x in (0,len(X)-1):exits.append((round(X[x],6),round(Y[y],6)))
  for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
   v=y+dy,x+dx
   if not(0<=v[0]<len(Y)and 0<=v[1]<len(X))or v in seen or block[v]:continue
   if dy and dx and(block[y,v[1]]or block[v[0],x]):continue
   seen.add(v);q.append(v)
 return dict(pin=pin,net=net,grid_mm=step,primary_pad_bbox_right_mm=primary,screen_primary_edge_mm=sep,track_width_mm=.2,via_diameter_mm=.6,via_drill_mm=.3,other_copper_margin_mm=.2,reachable_grid_nodes=len(seen),reachable_extent=[min(round(X[x],6)for y,x in seen),min(round(Y[y],6)for y,x in seen),max(round(X[x],6)for y,x in seen),max(round(Y[y],6)for y,x in seen)],reachable_local_boundary_count=len(exits),reachable_viable_via_centres=len(vpos),via_centres=vpos)
out=[search(pin,step,sep)for sep in (4.,3.7)for step in (.05,.025)for pin in ('12','13','14')]
print(json.dumps(out,indent=2));(R/'escape-results.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
