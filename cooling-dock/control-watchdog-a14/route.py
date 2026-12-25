#!/usr/bin/python3
"""Native A14 candidate: local watchdog supply/configuration and isolated WDO, F/B-only routing, selected pad groups."""
import pcbnew as p,pathlib,uuid,json,math,heapq,numpy as np,sys
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R.parent/'control-fan-a13/DOCK-CENTRAL-FAN-A13.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
P=json.loads((R.parent/'control-fan-a13/parts.json').read_text());U=next(a for a in P if a['ref']=='U101')
for ref,dx in [('U104',.7),('C106',.5)]:
 f=F[ref];v=f.GetPosition();f.SetPosition(p.VECTOR2I(v.x+p.FromMM(dx),v.y))
 d=next(d for d in P if d['ref']==ref);d['x']=round(d['x']+dx,6);d['gx']=round(d['gx']+dx,6)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
def pos(ref,num):return tuple(p.ToMM(v)for v in next(a for a in F[ref].Pads()if a.GetNumber()==str(num)).GetPosition())
def V(pt):return p.VECTOR2I(*[p.FromMM(q)for q in pt])
ns=uuid.UUID('fe646d0e-2201-4bbc-bcfe-41f056a5f524');i=0;plan=[]
def identify(t):
 global i
 i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
def route(n,layer,*pts,w=.2):
 for a,b in zip(pts,pts[1:]):
  if a==b:continue
  t=p.PCB_TRACK(B);t.SetStart(V(a));t.SetEnd(V(b));t.SetWidth(p.FromMM(w));t.SetLayer(layer);t.SetNet(N[n]);identify(t)
def via(n,pt):
 t=p.PCB_VIA(B);t.SetPosition(V(pt));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[n]);identify(t)
FT=p.F_Cu;BK=p.B_Cu; L=(FT,BK)
def xy(v):return tuple(p.ToMM(q)for q in v)
def is_high(n):
 return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED'} or 'FLOAT' in n
step=.1;X=np.arange(.8,65.01,step);Y=np.arange(.8,59.01,step);H=len(Y);W=len(X)
def rectmask(m,r,e):
 x0,y0,x1,y1=r
 l=max(0,int(math.ceil((x0-e-.8)/step-1e-7)));h=min(W,int(math.floor((x1+e-.8)/step+1e-7))+1)
 b=max(0,int(math.ceil((y0-e-.8)/step-1e-7)));t=min(H,int(math.floor((y1+e-.8)/step+1e-7))+1)
 if h>l and t>b:m[b:t,l:h]=True
def linemask(m,a,b,e):
 x0,y0=min(a[0],b[0])-e,min(a[1],b[1])-e;x1,y1=max(a[0],b[0])+e,max(a[1],b[1])+e
 l=max(0,int(math.ceil((x0-.8)/step-1e-7)));h=min(W,int(math.floor((x1-.8)/step+1e-7))+1);q=max(0,int(math.ceil((y0-.8)/step-1e-7)));t=min(H,int(math.floor((y1-.8)/step+1e-7))+1)
 if h<=l or t<=q:return
 xx,yy=np.meshgrid(X[l:h],Y[q:t]);dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
 k=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/den,0,1)if den else 0
 m[q:t,l:h]|=(xx-a[0]-k*dx)**2+(yy-a[1]-k*dy)**2<=e*e+1e-10
allowed={
 'CTRL_3V3':{('J101','1'),('J102','1'),('C101','1'),('C102','1'),('C103','1'),('U101','4'),('U101','5'),('U101','6'),('R113','1'),('R114','1'),('R111','1'),('R112','1'),('J109','1'),('J110','1'),('J111','1'),('R107','1'),('R108','1'),('J107','1'),('R109','1'),('R110','1'),('J108','1'),('R104','1'),('R105','1'),('R106','1'),('U104','1'),('U104','3'),('U104','6'),('U104','10'),('C106','1'),('R121','1')},
 'GND':{('J101','2'),('J102','4'),('C101','2'),('C102','2'),('C103','2'),('U101','7'),('U101','49'),('C104','2'),('C105','2'),('C601','2'),('J103','2'),('J104','2'),('J109','4'),('J110','4'),('J111','4'),('J107','4'),('J108','4'),('J115','3'),('J116','3'),('J117','3'),('Q101','2'),('Q102','2'),('Q103','2'),('R101','2'),('R102','2'),('R103','2'),('U104','5'),('U104','11'),('C106','2')}}
def masks(n):
 m=np.zeros((2,H,W),bool);v=np.zeros((H,W),bool)
 # Conservative local watchdog routing corridor; entire implicated high/floating bodies excluded.
 for j in range(2):m[j]|=(X[None,:]<37)|(X[None,:]>62)|(Y[:,None]<5)|(Y[:,None]>35)
 v|=(X[None,:]<37)|(X[None,:]>62)|(Y[:,None]<5)|(Y[:,None]>35)
 for f in B.GetFootprints():
  if any(is_high(a.GetNetname()) or '48V' in a.GetNetname() or 'VBUS' in a.GetNetname() or a.GetNetname()in {'CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'} for a in f.Pads()):
   q=f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox();r=tuple(p.ToMM(q)for q in(q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()))
   for j in range(2):rectmask(m[j],r,1.15)
   rectmask(v,r,1.35)
 for f in B.GetFootprints():
  for a in f.Pads():
   x=a.GetBoundingBox();r=tuple(p.ToMM(q)for q in(x.GetX(),x.GetY(),x.GetRight(),x.GetBottom()));an=a.GetNetname()
   if is_high(an):
    for j in range(2):rectmask(m[j],r,1.15)
    rectmask(v,r,1.35);continue
   rectmask(v,r,.35 if an==n else .515)
   if an==n and (n not in allowed or (f.GetReference(),a.GetNumber())in allowed[n]):continue
   for j,layer in enumerate(L):
    if a.IsOnLayer(layer):rectmask(m[j],r,.315)
   if a.GetDrillSize().x>0:rectmask(v,r,.515)
 for t in B.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd());tn=t.GetNetname()
  if t.GetClass()=='PCB_VIA':
   q=p.Cast_to_PCB_VIA(t);r=p.ToMM(q.GetWidth(FT))/2
   linemask(v,a,b,.62 if tn==n else r+.515)
   if tn!=n:
    for j in range(2):linemask(m[j],a,b,r+.315)
  else:
   r=p.ToMM(t.GetWidth())/2
   if tn!=n:
    linemask(v,a,b,r+.515)
    if t.GetLayer()in L:linemask(m[L.index(t.GetLayer())],a,b,r+.315)
 return m,v
def grid(pt,layer):
 x=pt[0]
 if pt==pos('U101','47'):x=31.3
 if pt==pos('U101','48'):x=30.7
 if pt in [pos('U101',str(k)) for k in (19,20,21,22)]:x=math.floor(x*10)/10
 return (layer,int(round((pt[1]-.8)/step)),int(round((x-.8)/step)))
def pt(k):return (round(.8+k[2]*step,6),round(.8+k[1]*step,6))
dirs=((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1))
def search(n,frompt,topt,sl,tl):
 m,v=masks(n);s=grid(frompt,sl);goal=grid(topt,tl)
 if m[s]or m[goal]:raise RuntimeError(('blocked own pin grid',n,s,goal,bool(m[s]),bool(m[goal])))
 def h(k):
  dy,dx=abs(k[1]-goal[1]),abs(k[2]-goal[2]);return max(dx,dy)+.41421356237*min(dx,dy)+(35 if k[0]!=goal[0]else 0)
 cost={s:0.};prev={s:None};direction={s:-1};heap=[(h(s),0.,s)]
 while heap:
  _,g,k=heapq.heappop(heap)
  if g!=cost[k]:continue
  if k==goal:break
  l,y,x=k
  for di,(dy,dx) in enumerate(dirs):
   yy,xx=y+dy,x+dx
   if not(0<=yy<H and 0<=xx<W)or m[l,yy,xx]:continue
   if dy and dx and (m[l,y,xx]or m[l,yy,x]):continue
   K=(l,yy,xx);ng=g+(1.41421356237 if dy and dx else 1)+(.08 if direction[k] not in (-1,di) else 0)
   if ng<cost.get(K,1e12):cost[K]=ng;prev[K]=k;direction[K]=di;heapq.heappush(heap,(ng+h(K),ng,K))
  if not v[y,x]and not m[1-l,y,x]:
   K=(1-l,y,x);ng=g+35
   if ng<cost.get(K,1e12):cost[K]=ng;prev[K]=k;direction[K]=-1;heapq.heappush(heap,(ng+h(K),ng,K))
 else:raise RuntimeError(('no route',n,frompt,topt))
 cur=goal;path=[]
 while cur is not None:path.append(cur);cur=prev[cur]
 path.reverse();return path
def compress(points):
 ans=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  if (b[1]-a[1],b[2]-a[2]) !=(c[1]-b[1],c[2]-b[2]):ans.append(b)
 if len(points)>1:ans.append(points[-1])
 return ans
active={'CTRL_WD_OK':set()}
active['CTRL_3V3']=allowed['CTRL_3V3']-{('U104','1'),('U104','3'),('U104','6'),('U104','10'),('C106','1'),('R121','1')}
active['GND']=allowed['GND']-{('U104','5'),('U104','11'),('C106','2')}
fanouts={}
def endpoint(z):
 if z in fanouts:return fanouts[z],1
 if z==('J102','1'):return (14.125,12.55),1
 if z==('J102','4'):return (17.875,15.75),1
 return pos(*z),0
def connect(n,source,target):
 topt,tl=endpoint(target);choices=[source]+[q for q in sorted(active[n],key=lambda z:(math.dist(endpoint(z)[0],topt),z))if q!=source]
 for a in choices:
  try:q,sl=endpoint(a);path=search(n,q,topt,sl,tl);source=a;break
  except RuntimeError as err:print('branch alternate',n,a,target,err,flush=True)
 else:raise RuntimeError(('unable all sources',n,target))
 frompt,sl=endpoint(source);active[n].update({source,target})
 parts=[];vias=[];chunk=[path[0]]
 for a,b in zip(path,path[1:]):
  if a[0]!=b[0]:parts.append((a[0],[pt(k)for k in compress(chunk)]));vias.append(pt(a));chunk=[b]
  else:chunk.append(b)
 parts.append((path[-1][0],[pt(k)for k in compress(chunk)]))
 parts[0][1].insert(0,frompt);parts[-1][1].append(topt)
 for layer,pts in parts:route(n,L[layer],*pts)
 for q in vias:via(n,q)
 plan.append(dict(net=n,source=source,target=target,segments=parts,vias=vias))
 print('connected',n,source,target,'tracks',sum(len(x[1])-1 for x in parts),'vias',len(vias),flush=True)
jobs=[('GND',('U104','5'),('U104','11')),('GND',('J109','4'),('U104','5')),('GND',('U104','5'),('C106','2')),
 ('CTRL_WD_OK',('U104','8'),('R121','2')),
 ('CTRL_3V3',('U104','1'),('U104','10')),('CTRL_3V3',('U104','1'),('U104','3')),('CTRL_3V3',('U104','10'),('U104','6')),
 ('CTRL_3V3',('C106','1'),('U104','10')),('CTRL_3V3',('J109','1'),('C106','1')),('CTRL_3V3',('U104','1'),('R121','1'))]
jobs=[jobs[5],jobs[3],jobs[6],jobs[0],jobs[1],jobs[2],jobs[4],jobs[7],jobs[8],jobs[9]]
if '--replay' in sys.argv:
 plan=json.loads((R/'route-plan.json').read_text())
 for e in plan:
  for layer,pts in e['segments']:route(e['net'],L[layer],*[tuple(q)for q in pts])
  for q in e['vias']:via(e['net'],tuple(q))
else:
 for (r,k),q in fanouts.items():
  n=next(a.GetNetname()for a in F[r].Pads()if a.GetNumber()==k);a=pos(r,k);route(n,FT,a,q);via(n,q);plan.append(dict(net=n,source=[r,k],target='external pad escape',segments=[(0,[a,q])],vias=[q]))
 for n,a,b in jobs:connect(n,a,b)
 (R/'route-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
assert not B.Zones()
p.SaveBoard(str(R/'DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'),B)
(R/'DOCK-CENTRAL-WATCHDOG-A14.kicad_pro').write_bytes((R.parent/'control-fan-a13/DOCK-CENTRAL-FAN-A13.kicad_pro').read_bytes())
