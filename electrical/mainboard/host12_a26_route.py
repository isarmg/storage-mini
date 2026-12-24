"""Actual host local power branches. No connection to the unfinished master 12V buck or EC enable."""
import pcbnew as p,math
from host12_a26 import xy,pos,pad,G,BUS
import route_host_a26 as router
class Board:
 def __init__(self,b):self.b=b
 def net(self,n):
  z=self.b.FindNet(n)
  if z is None:z=p.NETINFO_ITEM(self.b,n);self.b.Add(z)
  return z
 def track(self,n,a,b,w=.2,layer=p.F_Cu):
  if a==b:return
  t=p.PCB_TRACK(self.b);t.SetLayer(layer);t.SetNet(self.net(n));t.SetWidth(p.FromMM(w));t.SetStart(xy(*a));t.SetEnd(xy(*b));self.b.Add(t)
 def path(self,n,q,w=.2,layer=p.F_Cu):
  for a,b in zip(q,q[1:]):self.track(n,a,b,w,layer)
 def via(self,n,q,w=.6,dr=.3):
  v=p.PCB_VIA(self.b);v.SetPosition(xy(*q));v.SetViaType(p.VIATYPE_THROUGH);v.SetWidth(p.FromMM(w));v.SetDrill(p.FromMM(dr));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(self.net(n));self.b.Add(v)
 def assign(self,f,mp):
  for q in f.Pads():
   if q.GetNumber() in mp and (q.IsOnLayer(p.F_Cu) or q.IsOnLayer(p.B_Cu)):
    assert not q.GetNetCode(),(f.GetReference(),q.GetNumber());q.SetNet(self.net(mp[q.GetNumber()]))
 def zone(self,n,layer,pts):
  z=p.ZONE(self.b);z.SetLayer(layer);z.SetNet(self.net(n));z.SetLocalClearance(p.FromMM(.25));z.SetMinThickness(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
  f=p.SHAPE_LINE_CHAIN()
  for q in pts:f.Append(xy(*q))
  f.SetClosed(True);z.AddPolygon(f);self.b.Add(z)

def route(b,fs,configs):
 B=Board(b);gpts=[];ipts=[];opts=[];backjobs=[]
 for i,j,u,cx,cy,cf,er,ovh,ovl,ri,cd in configs:
  P=f'TRAY{i}_';O=P+'12V';en=P+'EN';ov=P+'OVLO';ilm=P+'ILM';dv=P+'DVDT'
  U=fs[u];J=fs[j];B.assign(U,{'1':en,'2':ov,'5':BUS,'6':O,'7':dv,'8':G,'9':ilm});B.assign(J,{'1':O,'2':G})
  for f,mp in [(cf[0],{'1':BUS,'2':G}),(cf[1],{'1':O,'2':G}),(er,{'1':en,'2':G}),(ovh,{'1':BUS,'2':ov}),(ovl,{'1':ov,'2':G}),(ri,{'1':ilm,'2':G}),(cd,{'1':dv,'2':G})]:B.assign(f,mp)
  def q(x,y):return round(cx+x,6),round(cy+y,6)
  def pp(f,s):return pos(pad(f,s).GetPosition())
  # Explicit escape paths from actual RPW0010A manufacturer lands.
  vj={}
  for n,num,pts,w in [(en,1,[(-1.5,-.7),(-2,-1.4)],.2),(ov,2,[(-1.5,-.225),(-2.35,-.225)],.2),(BUS,5,[(-.25,-1.15),(-.25,-2.0)],.28),(O,6,[(.25,1.15),(.25,2.0)],.28),(dv,7,[(1.5,.7),(2.0,2.5 if i==1 else 1.4)],.2),(G,8,[(1.5,.225),(2.4,.225)],.2),(ilm,9,[(1.5,-.225),(1.7,-2.8),(1.7,-4.1)] if i==1 else [(1.5,-.225),(2.1,-1.0)],.2)]:
   a=[pp(U,num)]+[q(*z) for z in pts];B.path(n,a,w);B.via(n,a[-1]);vj[n]=a[-1]
  # Second via for the branch supply and load current, within verified nominal neck.
  for n,via1,dy in [(BUS,vj[BUS],-.8),(O,vj[O],1)]:
   a=(via1[0],round(via1[1]+dy,6));B.track(n,via1,a,.5);B.via(n,a);(ipts if n==BUS else opts).append((i,a))
  ipts.append((i,vj[BUS]));opts.append((i,vj[O]));gpts.append(vj[G])
  # All connector pins have actual copper and two current vias each.
  s=1 if j in ('J5','J9') else -1
  for pin,n in [('2',G),('1',O)]:
   a=pp(J,pin)
   if j=='J9' and pin=='1':
    v=(35.2,-37.5);w=(36.2,-37.5);B.path(n,[a,(35.2,-39.3),v,w],.7)
   else:
    v=(round(a[0]+s*1.5,6),a[1]);w=(round(a[0]+s*2.4,6),a[1]);B.path(n,[a,v,w],.7)
   B.via(n,v);B.via(n,w)
   if n==G:gpts.extend([v,w])
   else:
    for layer in (p.In3_Cu,p.In5_Cu):router.connect(B,n,vj[O],v,1.2,layer,3)
    for layer in (p.In3_Cu,p.In5_Cu):router.connect(B,n,opts[-2][1],w,.8,layer,2.5)
  # B-side auxiliary parts. Local routes checked using actual backside pads.
  jobs=[(en,vj[en],pp(er,1)),(ov,vj[ov],pp(ovh,2)),(ov,pp(ovh,2),pp(ovl,1)),(ilm,vj[ilm],pp(ri,1)),(dv,vj[dv],pp(cd,1)),(BUS,vj[BUS],pp(cf[0],1)),(O,vj[O],pp(cf[1],1)),(BUS,vj[BUS],pp(ovh,1))]
  # Backside return pads are connected by a local B.Cu GND pour, not narrow winding traces.
  def safevia(n,q):
   # Conservative through-via clearance to every foreign pad and copper object.
   for f in b.GetFootprints():
    for a in f.Pads():
     if a.GetNetname()==n or not (a.IsOnLayer(p.F_Cu) or a.IsOnLayer(p.B_Cu)):continue
     x,y=pos(a.GetPosition());w,h=[p.ToMM(v) for v in a.GetSize()]
     if math.hypot(q[0]-x,q[1]-y)<max(w,h)/2+.57:return False
   for t in b.GetTracks():
    if t.GetNetname()==n:continue
    if isinstance(t,p.PCB_VIA):
     if math.dist(q,pos(t.GetPosition()))<p.ToMM(t.GetWidth(p.F_Cu))/2+.57:return False
    else:
     a,c=pos(t.GetStart()),pos(t.GetEnd());dx,dy=c[0]-a[0],c[1]-a[1];dd=dx*dx+dy*dy
     v=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/dd)) if dd else 0
     if math.dist(q,(a[0]+dx*v,a[1]+dy*v))<p.ToMM(t.GetWidth())/2+.57:return False
   return True
  for n,a,z in jobs:
   try:router.connect(B,n,a,z,.2,p.B_Cu,4);continue
   except RuntimeError:pass
   done=False
   for dx,dy in sorted([(x/4,y/4) for x in range(-10,11) for y in range(-10,11) if 12<=x*x+y*y<=100],key=lambda a:math.hypot(*a)):
    q=(round(z[0]+dx,6),round(z[1]+dy,6))
    if not safevia(n,q):continue
    try:router.connect(B,n,z,q,.2,p.B_Cu,2)
    except RuntimeError:continue
    B.via(n,q)
    if n not in (G,BUS):router.connect(B,n,a,q,.2,p.In2_Cu,4)
    done=True;break
   if not done:raise RuntimeError(('no backside fanout',n,a,z))
 # Existing, still unpopulated 5mΩ RS1 shunt downstream physical pad is
 # the only source terminal of this new distribution. Its input pad 1
 # and U9 master power stage remain unassigned/unqualified.
 rs=fs['RS1'];B.assign(rs,{'2':BUS});rs.SetAttributes(rs.GetAttributes()|p.FP_DNP)
 a=pos(pad(rs,'2').GetPosition());B.track(BUS,a,(51.1,34.5),1.5)
 for u in [(50.5,34.7),(51.5,34.7),(52.5,34.7),(53.5,34.7)]:
  B.track(BUS,(51.1,34.5),u,1.0);B.via(BUS,u,.7,.35)
 # Two wide source planes along non-CPU edge corridor. Still no source from U9.
 for l in (p.In6_Cu,p.In4_Cu):
  B.zone(BUS,l,[(-42,-53),(55,-53),(55,35.5),(40,35.5),(40,-27),(-42,-27)])
 # Broad return corridor connects to existing U9 ground vias, not a new isolated
 # ground label. In8 is a provisional power return layer only, not PCIe stack qualification.
 B.zone(G,p.In8_Cu,[(-49,-53),(53,-53),(53,35.5),(40,35.5),(40,-25),(-49,-25)])
 B.zone(G,p.B_Cu,[(-49,-53),(53,-53),(53,-25),(-49,-25)])
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
 # Stitch only real disconnected B.Cu copper islands (not estimated envelope).
 z=next(z for z in b.Zones() if z.GetNetname()==G and z.GetLayer()==p.B_Cu)
 q=z.GetFilledPolysList(p.B_Cu)
 for k in range(q.OutlineCount()):
  line=q.COutline(k);a=[pos(line.CPoint(t)) for t in range(line.PointCount())]
  if max(x for x,y in a)-min(x for x,y in a)>20:continue
  cand=[]
  for ix in range(math.ceil(min(x for x,y in a)*10),math.floor(max(x for x,y in a)*10)+1):
   for iy in range(math.ceil(min(y for x,y in a)*10),math.floor(max(y for x,y in a)*10)+1):
    u=(ix/10,iy/10)
    if line.PointInside(xy(*u)) and all(not q.CHole(k,h).PointInside(xy(*u)) for h in range(q.HoleCount(k))):cand.append(u)
  # Largest clearance to real pad bounding boxes; avoid via-in-pad even on GND.
  def free(u):
   if not safevia(G,u):return False
   for ff in b.GetFootprints():
    for aa in ff.Pads():
     if aa.GetNetname()!=G or not(aa.IsOnLayer(p.F_Cu) or aa.IsOnLayer(p.B_Cu)):continue
     x,y=pos(aa.GetPosition());w,h=[p.ToMM(t) for t in aa.GetSize()]
     if math.hypot(u[0]-x,u[1]-y)<max(w,h)/2+.32:return False
   return True
  found=False
  for u in cand:
   if free(u):B.via(G,u);found=True;print('actual GND fill island stitch',k,u);break
  if not found:print('unstitched GND fill island',k,len(cand))
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
