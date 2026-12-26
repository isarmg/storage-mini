#!/usr/bin/python3
import pcbnew as p,pathlib,uuid,json,math,heapq,numpy as np,sys
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R/'_probe-original.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};oldids={t.m_Uuid.AsString()for t in B.GetTracks()}
allow_vias=True
def pos(ref,num):return tuple(p.ToMM(v)for v in next(a for a in F[ref].Pads()if a.GetNumber()==str(num)).GetPosition())
def V(pt):return p.VECTOR2I(*[p.FromMM(q)for q in pt])
ns=uuid.UUID('225095b7-3b13-4a1c-b949-39b2ac14f021');i=0;plan=[]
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
step=.05;X=np.arange(19,47.001,step);Y=np.arange(.5,21.001,step);H=len(Y);W=len(X)
def rectmask(m,r,e):
 x0,y0,x1,y1=r
 l=max(0,int(math.ceil((x0-e-19)/step-1e-7)));h=min(W,int(math.floor((x1+e-19)/step+1e-7))+1)
 b=max(0,int(math.ceil((y0-e-.5)/step-1e-7)));t=min(H,int(math.floor((y1+e-.5)/step+1e-7))+1)
 if h>l and t>b:m[b:t,l:h]=True
def linemask(m,a,b,e):
 x0,y0=min(a[0],b[0])-e,min(a[1],b[1])-e;x1,y1=max(a[0],b[0])+e,max(a[1],b[1])+e
 l=max(0,int(math.ceil((x0-19)/step-1e-7)));h=min(W,int(math.floor((x1-19)/step+1e-7))+1);q=max(0,int(math.ceil((y0-.5)/step-1e-7)));t=min(H,int(math.floor((y1-.5)/step+1e-7))+1)
 if h<=l or t<=q:return
 xx,yy=np.meshgrid(X[l:h],Y[q:t]);dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
 k=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/den,0,1)if den else 0
 m[q:t,l:h]|=(xx-a[0]-k*dx)**2+(yy-a[1]-k*dy)**2<=e*e+1e-10
allowed={
 'HGATE_LOW_OBS':{('R511','1'),('TP501','1')},
 'DGATE_LOW_OBS':{('R512','1'),('TP502','1')},
 'HGATE_ACTIVE_OBS':{('R513','1'),('TP503','1')},
 'GND':{('R511','2'),('R512','2'),('R513','2')}}
def masks(n):
 m=np.zeros((2,H,W),bool);v=np.zeros((H,W),bool)
 # Conservative local watchdog routing corridor; entire implicated high/floating bodies excluded.
 for j in range(2):m[j]|=(X[None,:]<19)|(X[None,:]>47)|(Y[:,None]<.5)|(Y[:,None]>21)
 v|=(X[None,:]<19)|(X[None,:]>47)|(Y[:,None]<.5)|(Y[:,None]>21)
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
   rectmask(v,r,.515)
   if an==n and (f.GetReference(),a.GetNumber())in allowed[n]:continue
   for j,layer in enumerate(L):
    if a.IsOnLayer(layer):rectmask(m[j],r,.315)
   if a.GetDrillSize().x>0:rectmask(v,r,.515)
 for t in B.GetTracks():
  a,b=xy(t.GetStart()),xy(t.GetEnd());tn=t.GetNetname()
  if t.GetClass()=='PCB_VIA':
   q=p.Cast_to_PCB_VIA(t);r=p.ToMM(q.GetWidth(FT))/2
   linemask(v,a,b,r+.515)
   if tn!=n:
    for j in range(2):linemask(m[j],a,b,r+.315)
  else:
   r=p.ToMM(t.GetWidth())/2
   if tn!=n:
    linemask(v,a,b,r+.515)
    if t.GetLayer()in L:linemask(m[L.index(t.GetLayer())],a,b,r+.315)
 return m,v
def grid(pt,layer):return (layer,int(round((pt[1]-.5)/step)),int(round((pt[0]-19)/step)))
def pt(k):return (round(19+k[2]*step,6),round(.5+k[1]*step,6))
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
  if allow_vias and not v[y,x]and not m[1-l,y,x]:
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

def connect(n,a,b,sl,tl):
 path=search(n,a,b,sl,tl);parts=[];vias=[];chunk=[path[0]]
 for q,z in zip(path,path[1:]):
  if q[0]!=z[0]:parts.append((q[0],[pt(k)for k in compress(chunk)]));vias.append(pt(q));chunk=[z]
  else:chunk.append(z)
 parts.append((path[-1][0],[pt(k)for k in compress(chunk)]))
 parts[0][1].insert(0,a);parts[-1][1].append(b)
 for layer,pts in parts:route(n,L[layer],*pts)
 for q in vias:via(n,q)
 return dict(net=n,segments=[('F.Cu'if l==0 else 'B.Cu',pts)for l,pts in parts],vias=vias)
sources={'HGATE_LOW_OBS':((20.25,3.125),'TP501','R511'),'DGATE_LOW_OBS':((20.25,3.55),'TP502','R512'),'HGATE_ACTIVE_OBS':((20.25,4.2675),'TP503','R513')}
order=sys.argv[1:] or list(sources);logs=[];plan=[]
for n in order:
 a,tp,r=sources[n];ok=False
 for tgt in (tp,r):
  t=pos(tgt,'1')
  if tgt=='R511':t=(t[0]+.3,t[1]-.35)
  try:
   z=connect(n,a,t,1,0);plan.append(z);logs.append(dict(net=n,target=tgt,status='routed',segments=len(z['segments']),vias=len(z['vias'])));print(logs[-1],flush=True);first=tgt;ok=True;break
  except RuntimeError as e:logs.append(dict(net=n,target=tgt,status='blocked',reason=str(e)));print(logs[-1],flush=True)
 if not ok:continue
 # only attempt actual intended other existing diagnostic endpoint; failure remains explicit.
 tgt=r if first==tp else tp;a2=pos(first,'1');b2=pos(tgt,'1')
 if first=='R511':a2=(a2[0]+.3,a2[1]-.35)
 if tgt=='R511':b2=(b2[0]+.3,b2[1]-.35)
 try:
  z=connect(n,a2,b2,0,0);plan.append(z);logs.append(dict(net=n,target=tgt,status='routed',segments=len(z['segments']),vias=len(z['vias'])));print(logs[-1],flush=True)
 except RuntimeError as e:logs.append(dict(net=n,target=tgt,status='blocked',reason=str(e)));print(logs[-1],flush=True)
assert not plan # actual original-position probe found no route
(R/'original-endpoint-results.json').write_text(json.dumps(dict(order=order,grid_mm=step,region=[19,.5,47,21],high_courtyard_center_margin_mm=1.15,via_margin_mm=1.35,attempts=logs),sort_keys=True,indent=2)+'\n')
