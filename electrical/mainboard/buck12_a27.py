"""A27 local DNP master enable/drive/sense candidate. No upstream input authorization."""
import copy, json, math
from pathlib import Path
import pcbnew as p
from host12_a26_route import Board
from host12_a26 import xy,pos,pad
import route_host_a26 as rt
H=Path(__file__).resolve().parent
G='GND'
EN='BUCK12_EN_SAFE'
PERMIT='BUCK12_PERMIT_LOCAL'
PG='BUCK12_PGOOD_LOCAL'
HO='BUCK12_HO'
LO='BUCK12_LO'
PRE='BUCK12_PRE_SHUNT'
BUS='TRAY12_SRC'
def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()};orig={i['ref']:i for i in items}
 def clone(base,r,x,y,value):
  q=copy.deepcopy(orig[base]);f=p.Cast_to_FOOTPRINT(fs[base].Duplicate(False))
  f.SetReference(r);f.SetValue(value);f.SetPosition(xy(x,y));f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  for z in f.Pads():z.SetNetCode(0)
  b.Add(f);fs[r]=f;q.update(ref=r,x=x,y=y,value=value,group='12V_MASTER_A27')
  items.append(q);return f
 # Larger low-profile 6.8uH high-current manufacturer land, only unassigned local parts move.
 for r,x,y in [('R206',39.6,11.7),('C91',50,37.5),('C92',42.0,31.5),('C89',55,36.5)]:
  f=fs[r];assert all(not z.GetNetCode() for z in f.Pads());f.SetPosition(xy(x,y));orig[r].update(x=x,y=y)
 old=fs['L5'];assert all(not z.GetNetCode() for z in old.Pads())
 oldmodel=list(old.Models())[0];b.Remove(old)
 f=p.FootprintLoad(str(H/'SM128_Bourns.pretty'),'SRP1238A');f.SetFPID(p.LIB_ID('SM128_Bourns','SRP1238A'))
 f.SetReference('L5');f.SetValue('Bourns SRP1238A-6R8M / 6.8uH / DNP')
 f.SetPosition(xy(37.8,23.0));f.SetAttributes(f.GetAttributes()|p.FP_DNP)
 oldmodel.m_Filename='${KIPRJMOD}/models/coil_14_14_3.5.wrl';f.Models().append(oldmodel)
 f.Reference().SetPosition(xy(37.8,23.0-5.7));f.Reference().SetVisible(False)
 b.Add(f);fs['L5']=f;orig['L5'].update(x=37.8,y=23.0,w=14,d=14,h=3.5,pattern='SM128_Bourns/SRP1238A',value=f.GetValue())
 def pp(r,n):return pos(pad(fs[r],n).GetPosition())
 def assign(r,mp):B.assign(fs[r],mp)
 # Default-off isolated permission. No EC GPIO number inferred; isolated local input land.
 clone('R205','R501',50.3,15.4,'10k 1% / U9 EN default OFF / DNP')
 clone('R205','R502',52.4,15.4,'1k 1% / isolated permit input / DNP')
 for r in ('U9','QB1','QB2','L5','RS1'):
  fs[r].SetAttributes(fs[r].GetAttributes()|p.FP_DNP)
 assign('U9',{'19':EN,'13':HO,'11':LO,'18':G,'16':G})
 # No external SYNC or bias; default FPWM candidate, no reverse-current qualification.
 B.path(G,[pp('U9',18),(47.9,12.25)],.20)
 B.path(G,[pp('U9',16),(47.9,13.25)],.20)
 assign('R501',{'1':EN,'2':G});assign('R502',{'1':EN,'2':PERMIT})
 # No direct connection to upstream or controller GPIO.
 B.path(EN,[pp('U9',19),(49.0,11.765),(49.43,12.15),(49.48,12.65)],.20)
 v=(49.48,12.65);B.via(EN,v,.55,.3)
 rt.connect(B,EN,v,pp('R501',1),.20,p.B_Cu,3)
 rt.connect(B,EN,pp('R501',1),pp('R502',1),.20,p.B_Cu,3)
 # Gate outputs connected to exact original 488AA G terminal (4).
 assign('QB1',{'4':HO});assign('QB2',{'4':LO})
 B.path(HO,[pp('U9',13),(47.75,15.35),(47.045,16.055),pp('QB1',4)],.20)
 B.path(LO,[pp('U9',11),(45.35,14.63),(45.15,14.85)],.20)
 v1=(45.15,14.85);B.via(LO,v1,.55,.3)
 a=pp('QB2',4);v2=(45.85,23.9);B.path(LO,[a,v2],.20);B.via(LO,v2,.55,.3)
 rt.connect(B,LO,v1,v2,.20,p.In2_Cu,3)
 rt.connect(B,G,pp('R501',2),(44.55,14.15),.20,p.B_Cu,4)
 # Kelvin land connection only, power train remains DNP.
 assign('RS1',{'1':PRE});assign('R205',{'2':PRE});assign('R218',{'2':BUS})
 vi1=(53.5,11.9);vi2=(53.5,10.1)
 B.path(PRE,[pp('R205',2),vi1],.20,p.B_Cu);B.via(PRE,vi1,.55,.3)
 B.path(BUS,[pp('R218',2),vi2],.20,p.B_Cu);B.via(BUS,vi2,.55,.3)
 vo1=(47.25,32.55);vo2=(49.5,32.55)
 B.path(PRE,[pp('RS1',1),vo1],.20);B.via(PRE,vo1,.55,.3)
 B.path(BUS,[pp('RS1',2),vo2],.20);B.via(BUS,vo2,.55,.3)
 # Output power path from inductor cold-side to shunt upstream. Switch-side left open.
 assign('L5',{'1':PRE})
 ip=pp('L5',1);op=pp('RS1',1)
 il=[(30.15,21.7),(30.15,22.9),(30.15,24.1)];ol=[(45.2,34.65),(46.2,34.65),(47.2,34.65)]
 for q in il:B.path(PRE,[ip,q],1.0);B.via(PRE,q,.8,.4)
 for q in ol:B.path(PRE,[op,q],1.0);B.via(PRE,q,.8,.4)
 for layer in (p.In3_Cu,p.In5_Cu):
  B.zone(PRE,layer,[(29.6,19),(35,19),(35,26),(47.8,32.8),(47.8,35.4),(44,35.4),(29.6,25.0)])
 # Same-net power pours must not short the Kelvin trace before the shunt pad.
 # Add true per-layer copper-pour exclusion around downstream Kelvin vias.
 for q in (vi2,vo2):
  for l in (p.In4_Cu,p.In6_Cu):
   z=p.ZONE(b);z.SetLayer(l);z.SetIsRuleArea(True);z.SetDoNotAllowZoneFills(True)
   z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False)
   a=z.Outline();a.NewOutline()
   for dx,dy in [(-.7,-.7),(.7,-.7),(.7,.7),(-.7,.7)]:a.Append(xy(q[0]+dx,q[1]+dy))
   b.Add(z)
 # Long middle sections are parallel and 0.55mm apart, not independently wandering.
 B.path(PRE,[vi1,(52.9,13.2),(48.0,30.7),vo1],.20,p.In7_Cu)
 B.path(BUS,[vi2,(54.35,11.7),(53.45,13.2),(48.55,30.7),vo2],.20,p.In7_Cu)
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import sys
 src=Path(sys.argv[1]);meta=json.loads((H/'placement.json').read_text());b=p.LoadBoard(str(src));apply(b,meta['components']);p.SaveBoard(sys.argv[2],b)
