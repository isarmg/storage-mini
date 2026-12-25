"""Real native KiCad BM-series alternate footprint geometry: read-only feasibility screen."""
from search import *
from itertools import product
def top_rect(n):return (-6 if n==7 else -3.5,-2.5,6 if n==7 else 3.5,1.75)
def top_plug(n):return (-(5 if n==7 else 2.5),-2.45,5 if n==7 else 2.5,1.7)
def native_top(ref):
 n=7 if ref=='J118'else 3
 name=f'JST_GH_BM{n:02d}B-GHS-TBT_1x{n:02d}-1MP_P1.25mm_Vertical'
 f=p.FootprintLoad('/usr/share/kicad/footprints/Connector_JST.pretty',name);assert f
 return n,f,name
def scan(ref,fixed=None):
 a=part[ref];x0,y0,oa=a['x'],a['y'],a['angle'];n,f,name=native_top(ref)
 pads=[rect(a.GetBoundingBox())for a in f.Pads()]
 court=rect(f.GetCourtyard(p.F_CrtYd).BBox())
 other={k:v for k,v in body.items()if k!=ref and k not in ('J118','J119')}
 otherpads=[r for k,n,r in padrects if k not in ('J118','J119')]
 vals=[]
 for dx in range(-12,13):
  for dy in range(-12,13):
   x=x0+dx*.25;y=y0+dy*.25
   for ang in (0,90,180,270):
    b=transform(top_rect(n),0,0,0,x,y,ang);q=transform(court,0,0,0,x,y,ang)
    if q[0]<.5 or q[1]<.5 or q[2]>65.5 or q[3]>59.5:continue
    if any(ov(expand(b,.15),r)for r in other.values()):continue
    pp=[transform(r,0,0,0,x,y,ang)for r in pads]
    if any(ov(expand(q,.2),r)for q in pp for r in otherpads):continue
    if any(dist(t,u,q)<rad+.2-1e-9 for q in pp for t,u,rad in track):continue
    # physical body gap and retained copper pad gap
    cg=min(dist(t,u,q)-rad for q in pp for t,u,rad in track)
    vals.append((round(math.hypot(dx,dy)*.25,6),x,y,ang,round(cg,6),round(min(gap(b,r)for r in other.values()),5),name))
 vals.sort();print(ref,len(vals),vals[:20],flush=True);return vals
if __name__=='__main__':
 for r in ('J118','J119'):scan(r)
