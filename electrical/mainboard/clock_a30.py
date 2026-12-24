"""Real local 9DBL0853 clock power only. No CPU balls, output data path or live supply."""
import copy, math
from pathlib import Path
import pcbnew as p
from host12_a26 import xy,pos,pad
from host12_a26_route import Board
import route_host_a26 as rt
import ndg48p1 as nd
H=Path(__file__).resolve().parent
G='GND';GROUP='CLOCK_A30'
C100='Murata GRM155R71A104KA01D 100nF 10V X7R / DNP'
C1='Murata GRM188R71A105KA61D 1uF 10V X7R / DNP'
BEAD='Murata BLM15AG601SN1D 600R@100MHz / 0.52R max / DNP'
ESC={5:(-4.25,-.6),12:(-4.1,2.2),13:(-2.2,4.1),20:(.35,4.2),21:(1.55,3.9),
30:(4.2,.40),31:(3.95,-.78),38:(1.80,-4.10),39:(.95,-3.80),47:(-1.65,-3.95),48:(-2.75,-3.9),
37:(3.25,-4.0),43:(.10,-4.0),46:(-.78,-3.75),1:(-4.1,-2.2)}
def normal(n):
 return (-1,0) if n<=12 else (0,1) if n<=24 else (1,0) if n<=36 else (0,-1)
def add(a,b):return (round(a[0]+b[0],6),round(a[1]+b[1],6))
def mdist(a,b,c):
 dx=c[0]-b[0];dy=c[1]-b[1];dd=dx*dx+dy*dy
 t=max(0,min(1,((a[0]-b[0])*dx+(a[1]-b[1])*dy)/dd)) if dd else 0
 return math.dist(a,(b[0]+t*dx,b[1]+t*dy))
def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()};meta={i['ref']:i for i in items}
 nd.save(H/(nd.LIB+'.pretty'))
 def pp(r,n):return pos(pad(fs[r],str(n)).GetPosition())
 def vadd(n,a,w=.55,dr=.3):
  B.via(n,a,w,dr)
  v=next(z for z in b.GetTracks() if isinstance(z,p.PCB_VIA) and z.GetPosition()==xy(*a))
  v.SetFrontTentingMode(p.TENTING_MODE_TENTED);v.SetBackTentingMode(p.TENTING_MODE_TENTED);return v
 def mark(r,val,grp=GROUP):
  f=fs[r];f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);meta[r].update(value=val,group=grp)
 def replace(r):
  f=fs[r];assert all(not z.GetNetCode() for z in f.Pads());c=pos(f.GetPosition());assert f.GetOrientationDegrees()==0
  for a in f.Pads():
   if not a.GetNumber():continue
   n=int(a.GetNumber());x,y=nd.center(n)
   a.SetPosition(xy(c[0]+x,c[1]+y));w,h=(4.1,4.1) if n==49 else (.55,.20) if n<=12 or 25<=n<=36 else (.20,.55)
   a.SetSize(p.VECTOR2I(round(w*1e6),round(h*1e6)))
  f.SetFPID(p.LIB_ID(nd.LIB,nd.NAME));f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  model=list(f.Models())[0];model.m_Scale.z=1/.9;f.Models().clear();f.Models().append(model)
  meta[r].update(pattern=nd.LIB+'/'+nd.NAME,h=1.0,group=GROUP,pads=len(list(f.Pads())))
 def pin_nets(r,s):
  base=lambda x:f'CLK_{s}_{x}'
  result={str(n):G for n in nd.GND}
  for n in nd.CORE:result[str(n)]=base('3V3_LOCAL')
  for n in nd.IO:result[str(n)]=base('IO_3V3')
  result.update({'5':base('RX_3V3'),'30':base('PLL_3V3'),'48':base('PD_N'),'31':base('LOS')})
  if s=='B':
   for n in (37,43,46):result[str(n)]=base('UNUSED_OE_N')
   result['1']=base('SADR_HIGH')
  return result
 def safe_pad(a,radius,layer=p.B_Cu):
  # Conservative pad/copper collision screen prior to adding any part.
  for f in b.GetFootprints():
   for q in f.Pads():
    if not q.IsOnLayer(layer):continue
    c=pos(q.GetPosition());w,h=[p.ToMM(v) for v in q.GetSize()]
    if math.dist(a,c)<radius+max(w,h)/2+.30:return False
  for t in b.GetTracks():
   if isinstance(t,p.PCB_VIA):
    if math.dist(a,pos(t.GetPosition()))<radius+p.ToMM(t.GetWidth(layer))/2+.22:return False
   elif t.GetLayer()==layer and mdist(a,pos(t.GetStart()),pos(t.GetEnd()))<radius+p.ToMM(t.GetWidth())/2+.22:return False
  return True
 def place(base,ref,val,w,d,h,target,axis=None,near=None):
  # Deterministic bounded rear-side placement around the measured land escapes.
  q=copy.deepcopy(meta[base]);f=p.Cast_to_FOOTPRINT(fs[base].Duplicate(False));f.SetReference(ref);f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  for z in f.Pads():z.SetNetCode(0)
  assert f.GetLayer()==p.B_Cu
  dirs=(0,90,180,270)
  candidates=[(target[0]+x/4,target[1]+y/4) for x in range(-16,17) for y in range(-16,17)]
  candidates.sort(key=lambda a:math.dist(a,target))
  for x,y in candidates:
   for rot in dirs:
    ww,dd=(w,d) if rot%180==0 else (d,w)
    if any(c['side']=='B' and min((ww+c['w'])/2-abs(x-c['x']),(dd+c['d'])/2-abs(y-c['y']))>-.56 for c in items):continue
    f.SetPosition(xy(x,y));f.SetOrientationDegrees(rot);f.BuildCourtyardCaches()
    box=f.GetCourtyard(p.B_Cu).BBox()
    if any(z.GetLayer()==p.B_Cu and z.GetCourtyard(p.B_Cu).OutlineCount() and box.Intersects(z.GetCourtyard(p.B_Cu).BBox()) for z in b.GetFootprints()):continue
    if near is not None and math.dist(pos(pad(f,'1').GetPosition()),near)>math.dist(pos(pad(f,'2').GetPosition()),near):continue
    if not all(safe_pad(pos(a.GetPosition()),max(p.ToMM(t) for t in a.GetSize())/2) for a in f.Pads()):continue
    b.Add(f);fs[ref]=f;q.update(ref=ref,x=round(x,6),y=round(y,6),rot=f.GetOrientationDegrees()%360,w=ww,d=dd,h=h,value=val,group=GROUP)
    items.append(q);meta[ref]=q
    return f
  raise RuntimeError(('no safe rear placement',ref,target))
 def connect(n,a,c,w=.2,layer=p.B_Cu,margin=4):
  return rt.connect(B,n,a,c,w,layer,margin)
 def cap_local(r,n,via,normal_ref,ref):
  nor=normal(normal_ref)
  target=add(via,(nor[0]*1.40,nor[1]*1.40))
  f=place('C218',ref,C100,1,.5,.55,target,near=via)
  B.assign(f,{'1':n,'2':G});connect(n,pp(ref,1),via,.20,p.B_Cu,3)
  return f
 def endpoint_via(n,a,preferred=None):
  # Physically place an off-land via, scanning all-layer foreign clearances.
  # Only the intended pad/track net is exempt from the spacing screen.
  def safe(c):
   for f in b.GetFootprints():
    for q in f.Pads():
     if q.GetNetname()==n or not(q.IsOnLayer(p.F_Cu) or q.IsOnLayer(p.B_Cu)):continue
     if math.dist(c,pos(q.GetPosition()))<.275+max(p.ToMM(t) for t in q.GetSize())/2+.23:return False
   for t in b.GetTracks():
    if isinstance(t,p.PCB_VIA) and math.dist(c,pos(t.GetPosition()))<.275+p.ToMM(t.GetWidth(p.F_Cu))/2+.23:return False
    if t.GetNetname()==n:continue
    if isinstance(t,p.PCB_VIA):
     if math.dist(c,pos(t.GetPosition()))<.275+p.ToMM(t.GetWidth(p.F_Cu))/2+.23:return False
    elif mdist(c,pos(t.GetStart()),pos(t.GetEnd()))<.275+p.ToMM(t.GetWidth())/2+.23:return False
   return True
  cs=[add(a,(i/4,j/4)) for i in range(-6,7) for j in range(-6,7) if 9<=i*i+j*j<=36]
  cs.sort(key=lambda c:(math.dist(c,preferred) if preferred is not None else math.dist(c,a),math.dist(c,a)))
  for c in cs:
   if not safe(c):continue
   # Router does not need target via to exist before route; exact geometry DRC later.
   try:connect(n,a,c,.20,p.B_Cu,2)
   except RuntimeError:continue
   vadd(n,c);return c
  raise RuntimeError(('no via',n,a))
 for r,s in [('U10','A'),('U11','B')]:
  replace(r);f=fs[r];c=pos(f.GetPosition());q=lambda x,y:add(c,(x,y))
  mp=pin_nets(r,s);B.assign(f,mp);nets={}
  # EP via array and true close thermal/reference branches.
  for dx in (-1,0,1):
   for dy in (-1.2,1.2):
    v=vadd(G,q(dx,dy));v.SetFillingMode(p.FILLING_MODE_FILLED);v.SetCappingMode(p.CAPPING_MODE_CAPPED)
  for n in nd.GND:
   if n==49:continue
   a=nd.center(n);v=normal(n);B.path(G,[pp(r,n),q(a[0]-v[0]*1.2,a[1]-v[1]*1.2)],.20)
  # All local reference planes are actual GND and have native via returns.
  B.zone(G,p.In1_Cu,[q(-5.5,-5.5),q(5.5,-5.5),q(5.5,5.5),q(-5.5,5.5)])
  B.zone(G,p.F_Cu,[q(-3.45,-3.45),q(3.45,-3.45),q(3.45,3.45),q(-3.45,3.45)])
  for k,n in mp.items():
   n0=int(k)
   if n==G:continue
   a=nd.center(n0);nor=normal(n0);v=ESC[n0]
   if s=='B' and n0==47:v=(-1.80,-4.25)
   # Straight pad escape, then staggered fanout.
   b0=q(a[0]+nor[0]*(.5),a[1]+nor[1]*(.5));end=q(*v)
   B.path(n,[pp(r,n0),b0,end],.20);vadd(n,end);nets[n0]=end
  # Reuse both front control resistor footprints. Establish ALL vias before rear parts
  # so the placement screen sees both sides' copper holes.
  er='R10' if s=='A' else 'R11';los='R9' if s=='A' else 'R12'
  mark(er,'4.7k 1% / refclk CKPWRGD_PD default low / DNP')
  B.assign(fs[er],{'1':mp['48'],'2':G})
  mark(los,'10k 1% / refclk LOS local pull-up / DNP')
  base=f'CLK_{s}_3V3_LOCAL'
  B.assign(fs[los],{'1':mp['31'],'2':base})
  rv={'A':((-31.4,-46.),(-28.6,-46.),(-26.9,-47.),(-24.55,-46.)),
      'B':((24.6,-46.),(27.2,-46.),(29.0,-47.),(31.4,-46.))}[s]
  for rr,k,nn,v in [(er,1,mp['48'],rv[0]),(er,2,G,rv[1]),(los,1,mp['31'],rv[2]),(los,2,base,rv[3])]:
   B.path(nn,[pp(rr,k),v],.20);vadd(nn,v)
  connect(mp['48'],rv[0],nets[48],.20,p.In7_Cu,5)
  connect(mp['31'],rv[2],nets[31],.20,p.In7_Cu,6)
  # Already present rear bypass capacitors, used on filtered receiver/PLL.
  for n0,ref in ((5,'C345' if s=='A' else 'C346'),(30,'C344' if s=='A' else 'C347')):
   n=mp[str(n0)];mark(ref,C100);B.assign(fs[ref],{'1':n,'2':G});connect(n,pp(ref,1),nets[n0],.20,p.B_Cu,4)
  # Remaining 7 supply pins each get a local 100nF bypass.
  for ix,n0 in enumerate((*nd.CORE,*nd.IO)):
   cap_local(r,mp[str(n0)],nets[n0],n0,f'C{510+(0 if s=="A" else 20)+ix}')
  # Actual input core node and local reservoir, no connection to a guessed source.
  base=f'CLK_{s}_3V3_LOCAL'
  reservoir=place('C217',f'C{517+(0 if s=="A" else 20)}',C1,1.6,.8,.95,q(-3.5,-5.6))
  B.assign(reservoir,{'1':base,'2':G})
  master=endpoint_via(base,pp(reservoir.GetReference(),1))
  mains=[master]
  for n0 in nd.CORE:mains.append(nets[n0])
  # Three ferrite-isolated rails, 1uF local filtered bulk each.
  for j,(lab,ns,target) in enumerate([('RX_3V3',[5],(-3,-2.0)),('PLL_3V3',[30],(3,2.0)),('IO_3V3',list(nd.IO),(0,5.5))]):
   n=f'CLK_{s}_{lab}';f=place('R205',f'FB{20+(0 if s=="A" else 3)+j}',BEAD,1,.5,.55,q(*target))
   B.assign(f,{'1':base,'2':n});a=endpoint_via(base,pp(f.GetReference(),1));mains.append(a)
   c2=place('C217',f'C{518+(0 if s=="A" else 20)+j}',C1,1.6,.8,.95,q(target[0]+1.8,target[1]+1.5),near=pp(f.GetReference(),2))
   B.assign(c2,{'1':n,'2':G});connect(n,pp(f.GetReference(),2),pp(c2.GetReference(),1),.20,p.B_Cu,7)
   connect(n,pp(c2.GetReference(),1),nets[ns[0]],.20,p.B_Cu,7)
   pts=[nets[n0] for n0 in ns]
   for a,z in zip(pts,pts[1:]):connect(n,a,z,.3,p.In3_Cu,5)
  for a,z in zip(mains,mains[1:]):connect(base,a,z,.3,p.In2_Cu,6)
  connect(base,rv[3],master,.20,p.In7_Cu,8)
  if s=='B':
   # Unused outputs 5/6/7 collectively disabled with a strong 1k pull-up,
   # 3×35uA worst internal pulldowns give only 0.105V drop.
   for j,(lab,ps,val,target) in enumerate([('UNUSED_OE_N',[37,43,46],'1k 1% / unused OE pins high / DNP',(0,-6.2)),('SADR_HIGH',[1],'10k 1% / SMBus address high / DNP',(-4.9,-3.2))]):
    n=f'CLK_{s}_{lab}';f=place('R205',f'R{520+j}',val,1,.5,.5,q(*target))
    B.assign(f,{'1':base,'2':n});a=endpoint_via(base,pp(f.GetReference(),1));connect(base,a,master,.20,p.In2_Cu,6)
    v=endpoint_via(n,pp(f.GetReference(),2))
    pts=[v]+[nets[k] for k in ps]
    for a,z in zip(pts,pts[1:]):connect(n,a,z,.20,p.In7_Cu,6)
 # Actual C531 rear return formed a small isolated B.Cu GND lobe after
 # final fill; place an off-pad stitching via inside that lobe and In8 GND.
 assert pp('C531',2)==(28.87,-35.4)
 B.path(G,[pp('C531',2),(28.9,-36.0)],.20,p.B_Cu)
 vadd(G,(28.9,-36.0))
 from clock_a30_priority import apply as set_clock_zone_priority
 set_clock_zone_priority(b,refill=True)
if __name__=='__main__':
 import sys,json
 b=p.LoadBoard(sys.argv[1]);m=json.load(open(H/'placement.json'));apply(b,m['components']);p.SaveBoard(sys.argv[2],b)
