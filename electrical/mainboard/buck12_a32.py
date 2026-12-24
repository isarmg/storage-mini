"""A32 single-phase LM5149 external compensation and PG monitor, DNP.
No upstream authorization; original shunt, feedback/gate/EN and power copper retained.
Laser microvias use existing design constraints; manufacturing process not qualified.
"""
import pcbnew as p,copy
from host12_a26 import xy,pos,pad
from host12_a26_route import Board
import route_host_a26 as rt
G='GND';COMP='BUCK12_EXTCOMP';RC='BUCK12_COMP_RC';CFG='BUCK12_CNFG';PG='BUCK12_PGOOD_LOCAL';VD='BUCK12_VDDA';GROUP='12V_MASTER_A32'

def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()};md={i['ref']:i for i in items}
 def add(base,r,value,x,y,rot=None,side=None,h=None):
  src=fs[base];q=copy.deepcopy(md[base]);f=p.Cast_to_FOOTPRINT(src.Duplicate(False));b.Add(f)
  for z in f.Pads():z.SetNetCode(0)
  f.SetReference(r);f.SetValue(value);f.SetPosition(xy(x,y));f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  if side and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),True)
  if rot is not None:f.SetOrientationDegrees(rot)
  f.Reference().SetVisible(False);f.Reference().SetPosition(f.GetPosition())
  q.update(ref=r,value=value,x=x,y=y,rot=f.GetOrientationDegrees()%360,side='F' if f.GetLayer()==p.F_Cu else 'B',group=GROUP,h=q['h'] if h is None else h)
  items.append(q);md[r]=q;fs[r]=f;return f
 def update(r,val):
  f=fs[r];assert all(not a.GetNetCode() for a in f.Pads());f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);md[r].update(value=val,group=GROUP)
 def pp(r,k):return pos(pad(fs[r],str(k)).GetPosition())
 def assign(r,mp):B.assign(fs[r],mp)
 def wire(n,pts,w=.2,l=p.F_Cu):B.path(n,pts,w,l)
 def conn(n,a,c,w=.2,l=p.In1_Cu,e=4):rt.connect(B,n,a,c,w,l,e)
 def via(n,q,w=.55):
  B.via(n,q,w,.3);v=next(v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetPosition()==xy(*q) and v.GetNetname()==n);v.SetFrontTentingMode(p.TENTING_MODE_TENTED);v.SetBackTentingMode(p.TENTING_MODE_TENTED)
 def micro(k,n):
  q=pp('U9',k);v=p.PCB_VIA(b);v.SetPosition(xy(*q));v.SetViaType(p.VIATYPE_MICROVIA);v.SetLayerPair(p.F_Cu,p.In1_Cu);v.SetWidth(p.FromMM(.3));v.SetDrill(p.FromMM(.1));v.SetNet(B.net(n));v.SetFillingMode(p.FILLING_MODE_FILLED);v.SetCappingMode(p.CAPPING_MODE_CAPPED);b.Add(v);return q
 update('R206','Panasonic ERJ2RKF1201X 1.20k 1% 0402 / LM5149 external RCOMP / DNP')
 update('C206','TDK C1005X7R1H473K050BB 47nF 50V X7R / CCOMP / DNP')
 for r,x,y in [('R206',42.7,7.15),('C206',42.7,8.50)]:
  f=fs[r];f.Flip(f.GetPosition(),True);f.SetPosition(xy(x,y));f.SetOrientationDegrees(0);f.Reference().SetPosition(f.GetPosition());md[r].update(x=x,y=y,side='B',rot=0);md[r]['h']=.55 if r=='C206' else md[r]['h']
 add('C206','C561','TDK C1005C0G1H101J050BA 100pF 50V C0G / CHF / DNP',44.6,5.7,0,'B',h=.55)
 add('R206','R547','Panasonic ERJ2RKF3012X 30.1k 1% 0402 / CNFG single phase, no DRSS, AEF low / DNP',42.0,8.2,0,'F')
 add('R206','R548','Panasonic ERJ2RKF1003X 100k 1% / master PG pullup to local analog bias / DNP',46.4,7.1,0,'B')
 add('R206','R549','Panasonic ERJ2RKF1004X 1M 1% / master PG default low if bias absent / DNP',49.0,7.1,0,'B')
 add('TP1','TP9','MASTER PGOOD monitor 5V domain only / not permission / DNP',49.2,5.2,0,'B',h=0)
 assign('U9',{'1':G,'3':CFG,'5':COMP,'17':PG,'24':G})
 assign('R206',{'1':RC,'2':COMP});assign('C206',{'1':RC,'2':G});assign('C561',{'1':G,'2':COMP});assign('R547',{'1':G,'2':CFG})
 assign('R548',{'1':VD,'2':PG});assign('R549',{'1':PG,'2':G});assign('TP9',{'1':PG})
 # Existing EP reference retained; AEF inactive/not supplied, INJ/SEN untouched.
 wire(G,[pp('U9',1),(46.25,10.1),(46.55,10.85)],.2)
 wire(G,[pp('U9',24),(47.75,10.1),(47.45,10.85)],.2)
 # Actual HDI first-layer escape from the fine-pitch pins; then through via
 # outside device area. Only new copper occurs, original F paths untouched.
 vcfg=(45.35,8.7);vc=(44.15,8.7);vpg=(50.45,12.55)
 for k,n,v in [(3,CFG,vcfg),(5,COMP,vc),(17,PG,vpg)]:
  a=micro(k,n);via(n,v);q=a
  wire(n,[a,q],.2,p.In1_Cu);conn(n,q,v,.2,p.In1_Cu,4)
 # Local external type-II series RC and separate HF capacitor.
 conn(COMP,vc,pp('R206',2),.2,p.B_Cu,3)
 conn(COMP,pp('R206',2),pp('C561',2),.2,p.B_Cu,3)
 wire(RC,[pp('R206',1),pp('C206',1)],.2,p.B_Cu)
 # Quiet return to original analog ground via, not SW/source power conduction.
 conn(G,pp('C206',2),(42.4,9.6),.2,p.B_Cu,4)
 conn(G,pp('C561',1),(42.4,9.6),.2,p.B_Cu,4)
 conn(CFG,vcfg,pp('R547',2),.2,p.F_Cu,3)
 conn(G,pp('R547',1),(42.4,9.6),.2,p.F_Cu,3)
 # PG is local 5V-domain health monitor only. No host EC or tray permission.
 conn(PG,vpg,pp('R548',2),.2,p.B_Cu,4)
 conn(PG,pp('R548',2),pp('R549',1),.2,p.B_Cu,4)
 conn(PG,pp('R549',1),pp('TP9',1),.2,p.B_Cu,4)
 conn(VD,(43.0,12.53),pp('R548',1),.2,p.B_Cu,4)
 vg=(50.4,6.6);wire(G,[pp('R549',2),vg],.2,p.B_Cu);via(G,vg);conn(G,vg,(47.45,10.85),.2,p.In3_Cu,4)
 # Adjacent explicit analog reference extension; old zone outline and priority unchanged.
 B.zone(G,p.In1_Cu,[(40.5,6.0),(50.8,6.0),(50.8,9.15),(40.5,9.15)])
 for z in b.Zones():
  if z.GetLayer()==p.In1_Cu and z.GetNetname()==G and pos(z.GetPosition())==(40.5,6.0):z.SetAssignedPriority(1)
 conn(G,vg,(42.4,9.6),.35,p.In1_Cu,4)
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import json,sys
 from pathlib import Path
 H=Path(__file__).resolve().parent;b=p.LoadBoard(sys.argv[1]);m=json.loads((H/'placement.json').read_text());apply(b,m['components']);p.SaveBoard(sys.argv[2],b)
