#!/usr/bin/python3
"""Native button input routes only; no actuator output or reset enable."""
import pcbnew as p,pathlib,uuid,json
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R.parent/'control-swd-a8/DOCK-CENTRAL-CTRL-A8.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
def pos(ref,num):
 a=next(a for a in F[ref].Pads()if a.GetNumber()==str(num));return tuple(p.ToMM(v)for v in a.GetPosition())
def V(pt):return p.VECTOR2I(*[p.FromMM(q)for q in pt])
# Move only pre-existing four button RC passives to dedicated low-volt edge strip.
moves={'R113':(2.5,19,0),'C104':(2.5,21,180),'R114':(2.5,27,0),'C105':(2.5,29,180)}
parts=json.loads((R.parent/'control-swd-a8/parts.json').read_text())
for a in parts:
 if a['ref'] not in moves:continue
 x,y,angle=moves[a['ref']];f=F[a['ref']];f.SetOrientationDegrees(angle);f.SetPosition(V((x,y)));a.update(x=x,y=y,gx=x+35,gy=y+80,angle=angle)
(R/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
ns=uuid.UUID('43377b8c-8938-4d88-85e9-70081d6c2a4a');i=0
def identify(item):
 global i
 i+=1;item.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(item)
def route(n,layer,*pts,w=.2):
 for a,b in zip(pts,pts[1:]):
  if a==b:continue
  t=p.PCB_TRACK(B);t.SetStart(V(a));t.SetEnd(V(b));t.SetWidth(p.FromMM(w));t.SetLayer(layer);t.SetNet(N[n]);identify(t)
def via(n,pt):
 t=p.PCB_VIA(B);t.SetPosition(V(pt));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[n]);identify(t)
FT=p.F_Cu;BK=p.B_Cu
# Host / PA0. Local switch pad and pullup, RC capacitor.
n='CTRL_HOST_SW';s=(5.5,19);e=(28.4,32.0)
route(n,FT,pos('R113',2),pos('C104',1));route(n,FT,pos('R113',2),s,(6.225,19),(7.375,20.15));via(n,s)
route(n,BK,s,(5.5,44),(6.5,45),(28.8,45),(29.8,44),(29.8,32.0),e);via(n,e)
route(n,FT,e,(30.0625,32))
# Dock / PA1. Separate switch signal path, routed below floating diagnostic bank.
n='CTRL_DOCK_SW';s=(6.6,27);e=(28.9,32.8)
route(n,FT,pos('R114',2),pos('C105',1));route(n,FT,pos('R114',2),s,(6.6,27.375),pos('J104',1));via(n,s)
route(n,BK,s,(6.6,43),(7.6,44),(27.4,44),(28.4,43),(28.4,33.3),e);via(n,e)
route(n,FT,e,(29.2,32.5),pos('U101',12))
# Existing 3.3V regulated group feeds both pullups. No new rail.
n='CTRL_3V3';s=(7.375,6.95)
route(n,BK,s,(5.8,6.95),(1.2,11.55),(1.2,25.8),(1.99,25.8))
for r,y in [('R113',17.8),('R114',25.8)]:
 v=(1.99,y)
 if y==17.8:route(n,BK,(1.2,y),v)
 via(n,v);route(n,FT,v,pos(r,1))
# Ground return along low voltage left corridor; branch to J103/J104 and local return.
n='GND';s=(3.8,13.2)
route(n,FT,pos('J101',2),(8.625,11.2),(6.625,13.2),s);via(n,s)
route(n,BK,s,(3.8,33.1))
for r,y,j,yy in [('C104',22.3,'J103',25.1),('C105',30.3,'J104',33.1)]:
 v=(2.02,y);route(n,BK,(3.8,y),v);via(n,v);route(n,FT,v,pos(r,2))
 v=(3.8,yy);via(n,v);route(n,FT,pos(j,2),(8.625,yy-1.9),(6.725,yy),v)
# ST DS13560 recommends local 100nF NRST protection. One real Murata part; no actuator route.
n='CTRL_NRST';N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
u=next(a for a in F['U101'].Pads() if a.GetNumber()=='10');assert not u.GetNetname();u.SetNet(N[n])
next(a for a in parts if a['ref']=='U101')['pins']['10']=n
lib='Capacitor_SMD:C_0402_1005Metric';io=p.PCB_IO_KICAD_SEXPR()
f=io.FootprintLoad('/usr/share/kicad/footprints/Capacitor_SMD.pretty','C_0402_1005Metric')
f.SetFPID(p.LIB_ID('Capacitor_SMD','C_0402_1005Metric'));f.SetReference('C601');f.SetValue('GRM155R71C104KA88D 100nF 16V X7R NRST');f.SetAttributes(f.GetAttributes()|p.FP_DNP);F['C601']=f;B.Add(f);f.SetPosition(V((29.6,30.7)));f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT);f.SetOrientationDegrees(90);f.Reference().SetVisible(False);f.Value().SetVisible(False)
for j,item in enumerate([f,*f.Pads(),*f.GraphicalItems(),*f.GetFields()]):item.SetUuid(p.KIID(str(uuid.uuid5(ns,'reset-footprint-'+str(j)))))

for a in f.Pads():a.SetNet(N[n if a.GetNumber()=='1' else 'GND'])
print('reset pads',pos('C601',1),pos('C601',2))
parts.append(dict(ref='C601',value=f.GetValue(),footprint=lib,x=29.6,y=30.7,gx=64.6,gy=110.7,angle=90,w=1.0,d=.5,h=.55,height=.55,dnp=True,side='B',pins={'1':n,'2':'GND'},source='https://www.murata.com/en-global/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=GRM155R71C104KA88%23',source_group='RESET_A9'))
(R/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
s=(28.5,31.0);route(n,FT,s,(29,31.5),pos('U101',10));via(n,s)
route(n,BK,s,(28.75,31.25),pos('C601',1))
route('GND',BK,(28.8,30.05),(29.1,30.05),pos('C601',2))
assert not len(B.Zones())
p.SaveBoard(str(R/'DOCK-CENTRAL-BUTTON-A9.kicad_pcb'),B)
(R/'DOCK-CENTRAL-BUTTON-A9.kicad_pro').write_bytes((R.parent/'control-swd-a8/DOCK-CENTRAL-CTRL-A8.kicad_pro').read_bytes())
