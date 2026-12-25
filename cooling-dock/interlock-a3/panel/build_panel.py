#!/usr/bin/python3
"""Actual panel replacement trial: retain port/board edge and replace FPC with direct solder lands."""
import pcbnew as p,pathlib,json,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent.parent;S=D/'pd-source-a2';B=p.LoadBoard(str(S/'DOCK-PD-PANEL-A2.kicad_pcb'));P=json.loads((S/'panel-parts.json').read_text());A={a['ref']:a for a in P};F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def net(n):
 if n not in N:N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
 return N[n]
def update(ref,m,val=None,src=None):
 a=A[ref];f=F[ref]
 for k,v in m.items():
  a['pins'][k]=v
  for pad in f.Pads():
   if pad.GetNumber()==k:pad.SetNet(net(v))
 if val:a['value']=val;f.SetValue(val)
 if src:a['source']=src
io=p.PCB_IO_KICAD_SEXPR();removed=[]
def make(ref,val,lib,x,y,w,d,h,m,src,side='F',ang=0):
 l,n=lib.split(':');f=io.FootprintLoad(str(R/'DOCK_LOCAL.pretty') if l=='DOCK_LOCAL' else '/usr/share/kicad/footprints/'+l+'.pretty',n);assert f,lib
 if not hasattr(f,'SetFPID'):f=p.Cast_to_FOOTPRINT(f)
 if ref in F:
  removed.append(F[ref]);B.Remove(F[ref]);a=A[ref];P.remove(a)
 f.SetFPID(p.LIB_ID(l,n));f.SetReference(ref);f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);f.SetPosition(V(x,y));f.SetOrientationDegrees(ang);f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
 if side=='B':f.Flip(V(x,y),False)
 for pad in f.Pads():
  if pad.GetNumber()in m:pad.SetNet(net(m[pad.GetNumber()]))
 a=dict(ref=ref,value=val,footprint=lib,x=x,y=y,w=w,d=d,h=h,height=h,angle=ang,side=side,dnp=True,pins=m,source=src);P.append(a);A[ref]=a;F[ref]=f
def rect(f):
 b=f.GetCourtyard(p.B_CrtYd if f.IsFlipped() else p.F_CrtYd).BBox()
 if b.GetWidth()<=0:b=f.GetBoundingBox(False,False)
 return tuple(p.ToMM(v) for v in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom()))
def ov(a,b,gap=.16):return not(a[2]+gap<=b[0]or a[0]-gap>=b[2]or a[3]+gap<=b[1]or a[1]-gap>=b[3])
t='https://www.ti.com/lit/ds/symlink/tps26750a.pdf';e='https://www.ti.com/lit/pdf/SLVUDL6';tpc='https://www.ti.com/lit/ds/symlink/tpd4s480.pdf'
# Confirmed direct strap, per RevA table7-2/7-6, 7/0 SafeMode. GPIO3 is EPR_EN per A-EVM.
update('U1',{'2':'PD_LDO_3V3','3':'PORT_GND','6':'FAULT_N','18':'EPR_EN','31':'PD_SOURCE_ROLE_VALID_PENDING','8':'PD_HOST_SDA','9':'PD_HOST_SCL','17':'BQ_I2CC_IRQ_PENDING'},src=t)
# Physical GPIO6 event73 EnableSource is a proposed configuration mapping; event33 active-low fault on GPIO1. No image loaded.
update('U2',{'16':'EPR_EN'},src=tpc)
make('U3','CAT24C512HU5IGT3 UDFN8 EP electrical state pending','DOCK_LOCAL:ON_517BU_UDFN8',21,5.4,2,3,.55,{'1':'PORT_GND','2':'PORT_GND','3':'PORT_GND','4':'PORT_GND','5':'CFG_SDA','6':'CFG_SCL','7':'PORT_GND','8':'PD_LDO_3V3'},'https://www.onsemi.com/pdf/datasheet/cat24c512-d.pdf','B')
# Source matching actual reference components; exact dc-bias not yet qualified.
for ref,xy,nn in [('C1',(1.9,1.2),'PD_LDO_3V3'),('C2',(4.7,1.2),'LDO_1V5'),('C3',(2,8.8),'PD_3V3_IN_PENDING')]:
 make(ref,'10uF 10V X5R (verify effective C)','Capacitor_SMD:C_0603_1608Metric',*xy,1.6,.8,.9,{'1':nn,'2':'PORT_GND'},e)
update('C4',{'1':'PD_LDO_3V3','2':'PORT_GND'},'100nF 16V EEPROM',e)
make('C8','10nF 100V X7R candidate','Capacitor_SMD:C_0603_1608Metric',24,8.8,1.6,.8,.9,{'1':'PORT_VBUS_ISOLATED','2':'PORT_GND'},e)
update('C9',{'1':'PD_CC1_PROTECTED','2':'PORT_GND'},'220pF 50V C0G',e);update('C12',{'1':'PD_CC2_PROTECTED','2':'PORT_GND'},'220pF 50V C0G',e)
# C10/C11 were unassigned DNP reserve sites, remove them only from new panel to reclaim space.
for n in ('C10','C11'):
 removed.append(F[n]);B.Remove(F.pop(n));P.remove(A.pop(n))
for n in ('C13','C14'):
 update(n,{'1':'PP5V_PENDING','2':'PORT_GND'},'TDK C2012X5R1V226M125AC 22uF 35V X5R','https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c2012x5r1v226m125ac_20190710.pdf')
 A[n].update(w=2.2,d=1.45,h=1.45,height=1.45)
# Real directly tied PP5V local cap, KEMET V case exact library geometry, max 7.6/4.6/1.9.
make('C16','KEMET T520V227M010ATE025 220uF 10V polymer','Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V',4.5,5.4,7.6,4.6,1.9,{'1':'PP5V_PENDING','2':'PORT_GND'},'https://search.kemet.com/download/specsheet/T520V227M010ATE025','B')
# Three existing power sites become rectangular hand-solder lands; 3.9mm² copper > old 2mm circle 3.14mm², not amperage qualification.
for ref,n,x,y,ang in [('TP1','PP5V_PENDING',2.5,1.5,0),('TP2','PORT_GND',6.0,1.5,0),('TP3','PORT_VBUS_ISOLATED',24.0,4.5,90)]:
 make(ref,'Direct hand-solder power land 3×1.3mm (current and strain pending)','DOCK_LOCAL:DIRECT_WIRE_PAD_3x1.3',x,y,3,1.3,0,{'1':n},'','B',ang)
# Direct low voltage solder lands. No new connector or board; wire insulation/strain relief not qualified.
for i,(n,x,y)in enumerate([('PD_3V3_IN_PENDING',9,1),('PD_LDO_3V3',11,1),('POWER_PATH_EN_PENDING',13,1),('FAULT_N',15,1),('PD_SOURCE_ROLE_VALID_PENDING',17,1),('PD_HOST_SCL',19,1),('PD_HOST_SDA',21,1),('CFG_SCL',15,9),('CFG_SDA',17,9),('BQ_I2CC_IRQ_PENDING',19,9),('PORT_GND',4,9)],4):
 make('TP'+str(i),'Direct insulated wire solder land (signal only)','DOCK_LOCAL:DIRECT_SIGNAL_PAD_1.1x0.8',x,y,1.1,.8,0,{'1':n},'','B')
for ref,x,y,a,b,val in [('R2',7,1,'PD_LDO_3V3','CFG_SCL','2.2k I2Cc SCL pullup'),('R3',7,9,'PD_LDO_3V3','CFG_SDA','2.2k I2Cc SDA pullup'),('R4',23,2.5,'EPR_EN','PORT_GND','100k EPR_EN fail-low')]:
 make(ref,val,'Resistor_SMD:R_0402_1005Metric',x,y,1,.5,.55,{'1':a,'2':b},e,'F')
# Move original EEPROM to other side of the same rear area; all nonfixed small parts can be optimized.
A['U3']['x']=21.25;A['U3']['y']=5.4
fixed={'J1','U1','U2'}
# Actual mechanical through-hole bodies apply to both sides.
through=[]
for pad in F['J1'].Pads():
 if pad.GetAttribute()in(p.PAD_ATTRIB_NPTH,p.PAD_ATTRIB_PTH):
  b=pad.GetBoundingBox();through.append(tuple(p.ToMM(v) for v in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom())))
occ={'F':{},'B':{}}
for n in fixed:
 f=F[n];occ['B' if f.IsFlipped()else'F'][n]=rect(f)
prior={'C16':0,'U3':1,'Q1':2,'C13':3,'C14':3,'C1':3,'C2':3,'C3':3,'C5':3,'C6':3,'C8':3,'C15':3,'TP1':2,'TP2':2,'TP3':2}
for n in sorted((a for a in A if a not in fixed),key=lambda n:(prior.get(n,5 if n.startswith('C') else 6 if n.startswith('R') else 7),-A[n]['w']*A[n]['d'],n)):
 f=F[n];a=A[n];side=a['side'];x0,y0=a['x'],a['y'];pos=f.GetPosition();bb=rect(f);q=(bb[0]-p.ToMM(pos.x),bb[1]-p.ToMM(pos.y),bb[2]-p.ToMM(pos.x),bb[3]-p.ToMM(pos.y))
 def fits(x,y):
  b=(x+q[0],y+q[1],x+q[2],y+q[3]);return b[0]>=.28 and b[1]>=.28 and b[2]<=25.72 and b[3]<=10.22 and all(not ov(b,v)for v in list(occ[side].values())+through)
 cand=[(0,x0,y0)]+sorted(((x-x0)**2+(y-y0)**2,x,y)for x in [i*.25 for i in range(1,104)]for y in [i*.25 for i in range(1,42)])
 xy=next(((x,y)for _,x,y in cand if fits(x,y)),None)
 if not xy:print('FAILED',n,side,occ,through,flush=True)
 assert xy,(n,side)
 a['x'],a['y']=xy;f.SetPosition(V(*xy));occ[side][n]=rect(f)
print([(a['ref'],a['x'],a['y'],a['side'])for a in P],flush=True)
p.SaveBoard(str(R/'DOCK-PD-PANEL-A4.kicad_pcb'),B);(R/'panel-parts.json').write_text(json.dumps(P,indent=2)+'\n')
