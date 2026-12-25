#!/usr/bin/python3
"""5V source-only current and reverse protection; no routing."""
import pcbnew as p,pathlib,json
R=pathlib.Path(__file__).resolve().parent; B=p.BOARD();B.SetCopperLayerCount(4);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));nets={};P=[]
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def NN(s):
 if s not in nets:
  n=p.NETINFO_ITEM(B,s);B.Add(n);nets[s]=n
 return nets[s]
def f(ref,val,lib,x,y,w,d,h,m,src='',ang=0):
 a,b=lib.split(':');g=p.FootprintLoad('/usr/share/kicad/footprints/'+a+'.pretty',b);assert g is not None
 g.SetFPID(p.LIB_ID(a,b));g.SetReference(ref);g.SetValue(val);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);g.Reference().SetVisible(False);g.Value().SetVisible(False);B.Add(g)
 for z in g.Pads():
  if z.GetNumber() in m:z.SetNet(NN(m[z.GetNumber()]))
 P.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=m,source=src))
def l(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)


for a,b in [((0,0),(28,0)),((28,0),(28,17)),((28,17),(0,17)),((0,17),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ds/symlink/tps2663.pdf'
f('U1','TPS26630RGET 60V eFuse','Package_DFN_QFN:Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm',14,8.2,4.1,4.1,1,{'1':'EFUSE_IN','2':'EFUSE_IN','3':'B_GATE','4':'DRV','5':'5V_RAW','6':'GND','7':'OVP','8':'GND','9':'DV_DT','10':'ILIM','12':'SOURCE_ALLOWED_PENDING','14':'FLT','15':'PGTH','16':'PGOOD','17':'PP5V_PROTECTED','18':'PP5V_PROTECTED','25':'GND'},t)
f('Q1','FDMS86101 100V RCB candidate','Package_SO:ONSemi_SO-8FL_488AA',6.5,6.5,6.3,5.2,1.2,{'1':'5V_RAW','2':'5V_RAW','3':'5V_RAW','4':'B_GATE','5':'EFUSE_IN'},'https://www.onsemi.com/pdf/datasheet/fdms86101-d.pdf')
f('Q2','BSS138 50V gate discharge','Package_TO_SOT_SMD:SOT-23',5.5,12.2,2.9,2.8,1.1,{'1':'DRV','2':'5V_RAW','3':'B_GATE'},t)
for ref,val,x,y,m in [
('R1','34k 0.1% OVP top',10.5,2.5,{'1':'5V_RAW','2':'OVP'}),('R2','10k 0.1% OVP bottom',9.8,11.6,{'1':'OVP','2':'GND'}),
('R3','5.11k ILIM 3.52A nominal',17.8,12,{'1':'ILIM','2':'GND'}),('R4','10k default shutdown',15.5,14.8,{'1':'SOURCE_ALLOWED_PENDING','2':'GND'}),
('R5','29.4k PG top candidate',21,8,{'1':'PP5V_PROTECTED','2':'PGTH'}),('R6','10k PG bottom',21,10,{'1':'PGTH','2':'GND'}),
('R7','10k FLT pullup',21,12,{'1':'PD_HOLD_3V3_PENDING','2':'FLT'}),('R8','10k PGOOD pullup',21,14,{'1':'PD_HOLD_3V3_PENDING','2':'PGOOD'})]:
 f(ref,val,'Resistor_SMD:R_0603_1608Metric',x,y,1.6,.8,.65,m,t)
for ref,val,x,y,lib,w,d,h,n in [
('C1','100nF 100V X7R',3,1.7,'C_0805_2012Metric',2,1.25,1.35,'EFUSE_IN'),('C2','1uF 100V X7R',16,2.5,'C_1210_3225Metric',3.2,2.5,2.5,'EFUSE_IN'),('C3','22nF 50V dVdT',10.2,14,'C_0603_1608Metric',1.6,.8,.85,'DV_DT'),('C4','10uF 10V X7R',22.5,4,'C_1206_3216Metric',3.2,1.6,1.6,'PP5V_PROTECTED')]:
 f(ref,val,'Capacitor_SMD:'+lib,x,y,w,d,h,{'1':n,'2':'GND'},t)
for i,(x,y,n) in enumerate([(1.3,8,'5V_RAW'),(1.5,14,'GND'),(26.3,3,'PP5V_PROTECTED'),(26,8,'PGOOD'),(26,11,'FLT'),(26,14,'PD_HOLD_3V3_PENDING'),(1.3,4.5,'SOURCE_ALLOWED_PENDING')],1):
 f('TP'+str(i),'Test/interface land only','TestPoint:TestPoint_Pad_D1.0mm',x,y,1,1,0,{'1':n},'')
p.SaveBoard(str(R/'DOCK-PP5V-GUARD-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
