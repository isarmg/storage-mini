"""Read-only conservative search of internal connector positions against retained A14 native PCB."""
import pcbnew as p, pathlib,json,math,sys
R=pathlib.Path(__file__).resolve().parent;D=R.parent
P=json.loads((D/'control-watchdog-a14/parts.json').read_text());B=p.LoadBoard(str(D/'control-watchdog-a14/DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};part={a['ref']:a for a in P}
def xy(v):return tuple(p.ToMM(q)for q in v)
def rect(bb):return tuple(p.ToMM(q)for q in (bb.GetX(),bb.GetY(),bb.GetRight(),bb.GetBottom()))
def boxes(a,x=None,y=None,ang=None):
 x=a['x']if x is None else x;y=a['y']if y is None else y;ang=a['angle']if ang is None else ang
 w,d=a['w'],a['d'];w,d=(d,w)if ang%180 else(w,d)
 return (x-w/2,y-d/2,x+w/2,y+d/2)
def expand(r,e):return (r[0]-e,r[1]-e,r[2]+e,r[3]+e)
def ov(a,b):return a[0]<b[2]-1e-9 and a[2]>b[0]+1e-9 and a[1]<b[3]-1e-9 and a[3]>b[1]+1e-9
def gap(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def rotate(x,y,ang):
 return [(x,y),(y,-x),(-x,-y),(-y,x)][(ang//90)%4]
def transform(r,oldx,oldy,oldang,x,y,ang):
 q=[rotate(i-oldx,j-oldy,(ang-oldang)%360)for i,j in ((r[0],r[1]),(r[0],r[3]),(r[2],r[1]),(r[2],r[3]))]
 return (min(i for i,j in q)+x,min(j for i,j in q)+y,max(i for i,j in q)+x,max(j for i,j in q)+y)
def mating(ref,x,y,ang,length=5.7):
 a=part[ref];w=10 if ref=='J118'else 5
 raw=(-w/2,a['d']/2,w/2,a['d']/2+length)
 return transform(raw,0,0,0,x,y,ang)
body={a['ref']:boxes(a)for a in P if a['h'] and a.get('side','F')!='B'}
padrects=[(f.GetReference(),a.GetNumber(),rect(a.GetBoundingBox()))for f in B.GetFootprints()for a in f.Pads() if a.IsOnLayer(p.F_Cu)]
track=[]
for t in B.GetTracks():
 if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
 elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
 else:continue
 a,b=xy(t.GetStart()),xy(t.GetEnd());track.append((a,b,rad))
def ptseg(q,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];d=dx*dx+dy*dy;u=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/d))if d else 0
 return math.hypot(q[0]-a[0]-u*dx,q[1]-a[1]-u*dy)
def inside(q,r):return r[0]<=q[0]<=r[2]and r[1]<=q[1]<=r[3]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def inter(a,b,c,d):
 return max(min(a[0],b[0]),min(c[0],d[0]))<=min(max(a[0],b[0]),max(c[0],d[0])) and max(min(a[1],b[1]),min(c[1],d[1]))<=min(max(a[1],b[1]),max(c[1],d[1])) and cross(a,b,c)*cross(a,b,d)<=0 and cross(c,d,a)*cross(c,d,b)<=0
def dist(a,b,r):
 if inside(a,r)or inside(b,r):return 0.
 q=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]
 ans=1e6
 for c,d in zip(q,q[1:]+q[:1]):
  if inter(a,b,c,d):return 0.
  ans=min(ans,ptseg(c,a,b),ptseg(d,a,b),ptseg(a,c,d),ptseg(b,c,d))
 return ans
# conservative pre-engagement housing and extra 5mm axial exit corridor. No arbitrary movement of any other component.
def search(ref,fixed=None,extra=5.0,grid=.5):
 a=part[ref];ox,oy,oa=a['x'],a['y'],a['angle'];fixed=fixed or {};other={k:v for k,v in body.items()if k!=ref and k not in ('J118','J119')}
 for k,(x,y,ang) in fixed.items():other[k]=boxes(part[k],x,y,ang)
 rr=[r for k,n,r in padrects if k==ref];otherpads=[r for k,n,r in padrects if k!=ref and k not in ('J118','J119')]
 for k,(x,y,ang) in fixed.items():
  c=part[k];otherpads.extend(transform(r,c['x'],c['y'],c['angle'],x,y,ang)for q,n,r in padrects if q==k)
 results=[];count=[0,0,0]
 for x2 in range(round(4/grid),round(63/grid)):
  x=x2*grid
  for y2 in range(round(4/grid),round(56.5/grid)):
   y=y2*grid
   for ang in (0,90,180,270):
    q=boxes(a,x,y,ang);m=mating(ref,x,y,ang,5.7+extra);plug=mating(ref,x,y,ang)
    if q[0]<.5 or q[1]<.5 or q[2]>65.5 or q[3]>59.5:continue
    # Conservative low-control section only; full cable path can go outward into space but not high-power zone.
    if m[0]<-1.0 or m[1]<-1.0 or m[2]>67 or m[3]>61:continue
    if any(ov(expand(q,.15),r)or ov(expand(m,.25),r)for r in other.values()):continue
    if any(ov(expand(m,.25),mating(k,*v,5.7+extra))or ov(expand(q,.15),mating(k,*v,5.7+extra))for k,v in fixed.items()):continue
    count[0]+=1
    pads=[transform(r,ox,oy,oa,x,y,ang)for r in rr]
    if any(ov(expand(q,.2),r)for q in pads for r in otherpads):continue
    count[1]+=1
    if any(dist(t,u,q)<rad+.2-1e-9 for q in pads for t,u,rad in track):continue
    count[2]+=1
    sc=math.hypot(x-ox,y-oy)+.7*(ang!=oa)
    clear=min(gap(q,r)for r in other.values());pg=min(gap(m,r)for r in other.values())
    results.append((round(sc,5),x,y,ang,round(clear,4),round(pg,4)))
 results.sort();print(ref,'counts',count,'closest',results[:25],flush=True);return results
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'wire'
 extra=0.0 if mode=='plug' else 5.0
 grid=.25 if 'fine' in sys.argv else .5
 a=search('J118',extra=extra,grid=grid);b=search('J119',extra=extra,grid=grid)
 print('pairs',flush=True)
 for c in a[:30]:
  d=search('J119',{'J118':tuple(c[1:4])},extra=extra,grid=grid)
  if d: print('FIRST_PAIR',c,d[0],flush=True);break
