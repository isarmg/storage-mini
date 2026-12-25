#!/usr/bin/python3
"""48V to 12V first-stage auxiliary layout, TI LM5164 Fig 7-1; no routing."""
import pcbnew as p,pathlib,json
R=pathlib.Path(__file__).resolve().parent; B=p.BOARD();B.SetCopperLayerCount(4);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));nets={};P=[]
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def NN(s):
 if s not in nets:
  n=p.NETINFO_ITEM(B,s);B.Add(n);nets[s]=n
 return nets[s]
def f(ref,val,lib,x,y,w,d,h,m,src='',ang=0):
 a,b=lib.split(':');g=p.FootprintLoad(str(R/'DOCK_PD.pretty') if a=='DOCK_PD' else '/usr/share/kicad/footprints/'+a+'.pretty',b);assert g is not None
 g.SetFPID(p.LIB_ID(a,b));g.SetReference(ref);g.SetValue(val);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);g.Reference().SetVisible(False);g.Value().SetVisible(False);B.Add(g)
 for z in g.Pads():
  if z.GetNumber() in m:z.SetNet(NN(m[z.GetNumber()]))
 P.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=m,source=src))
def l(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)


for a,b in [((0,0),(36,0)),((36,0),(36,28)),((36,28),(0,28)),((0,28),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ug/slvudl6/slvudl6.pdf#page=10'
s='https://www.ti.com/lit/ds/symlink/lm74502h.pdf'
f('U1','LM74502HDDFR','DOCK_PD:TI_DDF0008A',15.5,9,2.95,1.65,1.1,{'1':'DRV_EN','2':'GND','4':'VCAP','5':'VS_OR','6':'GATE','7':'OV_BROAD','8':'COMMON_SOURCE'},s)
for ref,x,n in [('Q1',7,'CONVERTER_VBUS_ISOLATED'),('Q2',25,'PORT_VBUS_ISOLATED')]:
 f(ref,'SiR880BDP-T1-RE3 80V','DOCK_PD:Vishay_SiR606DP_PowerPAK_SO8',x,4.8,6.15,5.15,1.2,{'1':'COMMON_SOURCE','2':'COMMON_SOURCE','3':'COMMON_SOURCE','4':'GATE_'+ref,'5':n},'https://www.vishay.com/docs/63031/sir880bdp.pdf')
for ref,x,n in [('D1',10,'CONVERTER_VBUS_ISOLATED'),('D2',22,'PORT_VBUS_ISOLATED')]:
 f(ref,'1N4148W-7-F 100V','Diode_SMD:D_SOD-123',x,10,3.9,1.8,1.35,{'1':'VS_OR','2':n},t)
f('C1','220nF 50V VCAP EVM','Capacitor_SMD:C_0603_1608Metric',15.5,6.3,1.6,.8,.85,{'1':'VCAP','2':'VS_OR'},t)
# Q3/Q4 exact noninverting buffer topology per SLVSJE4A Fig8-11.
for ref,x,y,m in [('Q3',4.5,16,{'1':'PD_GATE_ENABLE_PENDING','2':'GND','3':'PD_INV'}),('Q4',9,16,{'1':'PD_INV','2':'GND','3':'PP_EN_BUFFERED'}),('Q5',22,20,{'1':'SOURCE_ALLOWED','2':'GND','3':'DISCH_GATE'})]:
 f(ref,'2N7002K-7 60V logic FET','Package_TO_SOT_SMD:SOT-23',x,y,2.9,2.8,1.1,m,'https://www.diodes.com/part/view/2N7002K')
f('U2','SN74LVC1G08DBVR','Package_TO_SOT_SMD:SOT-23-5',13,16,2.9,2.8,1.1,{'1':'SOURCE_ENABLE_PENDING','2':'OV_UV_OK','3':'GND','4':'SOURCE_ALLOWED','5':'PD_HOLD_3V3_PENDING'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf')
f('U3','SN74LVC1G08DBVR','Package_TO_SOT_SMD:SOT-23-5',17.5,16,2.9,2.8,1.1,{'1':'SOURCE_ALLOWED','2':'PP_EN_BUFFERED','3':'GND','4':'DRV_EN','5':'PD_HOLD_3V3_PENDING'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf')
f('U4','TPS3700DDCR OVP/hold UV','Package_TO_SOT_SMD:SOT-23-6',29,12.5,2.9,2.8,1.1,{'1':'OV_UV_OK','2':'GND','3':'HOLD_UV_SENSE','4':'PORT_OV_SENSE','5':'PD_HOLD_3V3_PENDING','6':'OV_UV_OK'},'https://www.ti.com/lit/ds/symlink/tps3700.pdf')
for i,(x,y) in enumerate([(4.5,21.3),(13,21.3),(4.5,25.3),(13,25.3)],1):
 n1='PORT_VBUS_ISOLATED' if i==1 else 'DSEG'+str(i-1);n2='DISCH_DRAIN' if i==4 else 'DSEG'+str(i)
 f('R'+str(i),'CRCW2512255RFKEAHP 255R 1.5W pulse candidate','Resistor_SMD:R_2512_6332Metric',x,y,6.3,3.2,.8,{'1':n1,'2':n2},'https://www.vishay.com/docs/20043/crcwhpe3.pdf')
f('Q6','BSS123LT1G 100V discharge FET','Package_TO_SOT_SMD:SOT-23',20,24.5,2.9,2.8,1.1,{'1':'DISCH_GATE','2':'GND','3':'DISCH_DRAIN'},'https://www.onsemi.com/pdf/datasheet/bss123lt1-d.pdf')
# 1.02k total discharge, 12V held rail pullup, 100nF ramp, default-on only when hold rail present.
M=[
('R5','0R gate candidate',12.3,4.8,{'1':'GATE','2':'GATE_Q1'}),
('R6','0R gate candidate',19.5,7.3,{'1':'GATE','2':'GATE_Q2'}),
('R7','100k broad OV (reference)',16.5,11.7,{'1':'COMMON_SOURCE','2':'OV_BROAD'}),
('R8','2.26k broad OV (reference)',16.5,13.4,{'1':'OV_BROAD','2':'GND'}),
('R9','100k inverted pullup',4.5,12.5,{'1':'PD_LDO_3V3_PENDING','2':'PD_INV'}),
('R10','100k PP_EN pullup',7.5,12.5,{'1':'PD_LDO_3V3_PENDING','2':'PP_EN_BUFFERED'}),
('R11','100k default source nonpermit',12,12.5,{'1':'SOURCE_ENABLE_PENDING','2':'GND'}),
('R12','10k default driver off',20.5,13.5,{'1':'DRV_EN','2':'GND'}),
('R13','10k open-drain comparator pullup',33,14.5,{'1':'PD_HOLD_3V3_PENDING','2':'OV_UV_OK'}),
('R14','63.4k 0.1% UV',28,16.8,{'1':'PD_HOLD_3V3_PENDING','2':'HOLD_UV_SENSE'}),
('R15','10k 0.1% UV',31,16.8,{'1':'HOLD_UV_SENSE','2':'GND'}),
('R16','499k 0.1% port OV top',33.5,7.5,{'1':'PORT_VBUS_ISOLATED','2':'OV_SPLIT'}),
('R17','499k 0.1% port OV top',33.5,9.5,{'1':'OV_SPLIT','2':'PORT_OV_SENSE'}),
('R18','8.06k 0.1% port OV bottom',33.5,11.5,{'1':'PORT_OV_SENSE','2':'GND'}),
('R19','10k held 12V discharge pullup',26,20,{'1':'HOLD_12V_PENDING','2':'DISCH_GATE'}),
('R20','100k discharge gate pulldown',26,22,{'1':'DISCH_GATE','2':'GND'}),
('R21','1M gate-source bleed candidate',15.5,3,{'1':'GATE','2':'COMMON_SOURCE'})]
for ref,val,x,y,m in M:
 f(ref,val,'Resistor_SMD:R_0603_1608Metric',x,y,1.6,.8,.65,m,'https://www.ti.com/lit/ds/symlink/lm74502h.pdf')
for ref,x,y,n in [('C2',7.5,18.5,'PD_HOLD_3V3_PENDING'),('C3',22,16.5,'PD_HOLD_3V3_PENDING'),('C4',31,18.5,'PD_HOLD_3V3_PENDING'),('C5',26,24,'DISCH_GATE')]:
 f(ref,'100nF 25V','Capacitor_SMD:C_0603_1608Metric',x,y,1.6,.8,.85,{'1':n,'2':'GND'},s)
# Interface lands are isolated candidate signal contracts only, no connector/ampacity claim.
for i,(x,y,n) in enumerate([(2,5,'CONVERTER_VBUS_ISOLATED'),(34,4.8,'PORT_VBUS_ISOLATED'),(2,10,'GND'),(1.3,18.3,'PD_GATE_ENABLE_PENDING'),(13,3,'PD_LDO_3V3_PENDING'),(18.5,3,'PD_HOLD_3V3_PENDING'),(23.5,26,'HOLD_12V_PENDING'),(33,22,'SOURCE_ENABLE_PENDING'),(33,26,'SOURCE_ALLOWED')],1):
 f('TP'+str(i),'Test/interface land only','TestPoint:TestPoint_Pad_D1.0mm',x,y,1,1,0,{'1':n},'')
p.SaveBoard(str(R/'DOCK-VBUS-GATE-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
