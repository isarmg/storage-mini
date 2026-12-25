#!/usr/bin/python3
"""48V to 12V first-stage auxiliary layout, TI LM5164 Fig 7-1; no routing."""
import pcbnew as p,pathlib,json
R=pathlib.Path(__file__).resolve().parent; B=p.BOARD();B.SetCopperLayerCount(6);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));nets={};P=[]
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def NN(s):
 if s not in nets:
  n=p.NETINFO_ITEM(B,s);B.Add(n);nets[s]=n
 return nets[s]
def f(ref,val,lib,x,y,w,d,h,m,src='',ang=0):
 a,b=lib.split(':');g=p.FootprintLoad(str(R/'DOCK_SPR.pretty') if a=='DOCK_SPR' else '/usr/share/kicad/footprints/'+a+'.pretty',b);assert g is not None
 g.SetFPID(p.LIB_ID(a,b));g.SetReference(ref);g.SetValue(val);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);g.Reference().SetVisible(False);g.Value().SetVisible(False);B.Add(g)
 for z in g.Pads():
  if z.GetNumber() in m:z.SetNet(NN(m[z.GetNumber()]))
 P.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=m,source=src))
def l(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)


for a,b in [((0,0),(28,0)),((28,0),(28,38)),((28,38),(0,38)),((0,38),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ug/snvu872a/snvu872a.pdf'
s='https://www.ti.com/lit/ds/symlink/lm70880.pdf'
M={str(i):'VIN_PROTECTED' for i in (1,2,3,27,28,29)}
M.update({str(i):'SW' for i in (5,20,21,22)})
M.update({str(i):'GND' for i in (17,23,24,25,26,30)})
M.update({'4':'CBOOT','6':'GND','7':'PG5','8':'VDDA','9':'EN_UV','11':'ISNS','12':'5V_RAW','13':'CONFIG','14':'RT','15':'COMP','16':'FB','18':'VDDA','19':'VCC'})
f('U1','LM70880QRRXRQ1','DOCK_SPR:TI_RRX0029B_6x6_CANDIDATE',14,14,6.1,6.1,1.0,M,s)
f('L1','XGL6060-332MEC 3.3uH','DOCK_SPR:Coilcraft_XGL6060',23,14,6.71,6.91,6.1,{'1':'SW','2':'L_OUT'},'https://www.coilcraft.com/getmedia/329fe97c-7311-4726-9bf3-37718f42b168/xgl6060.pdf')
f('R1','KRL2012E-M-R004-F-T5 4mOhm 1W','Resistor_SMD:R_0508_1220Metric',23,20,1.25,2.0,.8,{'1':'L_OUT','2':'5V_RAW'},t)
for i,x,y in [(1,6,11),(2,6,15),(3,13.5,7),(4,18.5,7)]:
 f('C'+str(i),'GCM32DC72A475KE02L 4.7uF 100V','Capacitor_SMD:C_1210_3225Metric',x,y,3.6,2.8,2.5,{'1':'VIN_PROTECTED','2':'GND'},t)
for i,x,y in [(5,18,24),(6,23,24),(7,18,28),(8,23,28)]:
 f('C'+str(i),'GRM32ER71A476KE15L 47uF 10V','Capacitor_SMD:C_1210_3225Metric',x,y,3.6,2.8,2.5,{'1':'5V_RAW','2':'GND'},t)
f('C9','GCJ188R72A104KA01D 100nF 100V','Capacitor_SMD:C_0603_1608Metric',10,9.5,1.6,.8,.85,{'1':'VIN_PROTECTED','2':'GND'},t)
f('C10','C0402C104K8RACAUTO 100nF 10V','Capacitor_SMD:C_0402_1005Metric',9.5,17.8,1,.5,.6,{'1':'VDDA','2':'GND'},t)
f('C11','GRM188Z71A475ME15D 4.7uF 10V','Capacitor_SMD:C_0603_1608Metric',8.3,19.2,1.6,.8,.85,{'1':'VCC','2':'GND'},t)
f('C12','100nF 25V X7R 0402 EVM bootstrap','Capacitor_SMD:C_0402_1005Metric',18,10,1,.5,.6,{'1':'CBOOT','2':'BOOT_LINK'},t)
f('R2','0R bootstrap EVM link','Resistor_SMD:R_0402_1005Metric',22,8.5,1,.5,.6,{'1':'BOOT_LINK','2':'SW'},t)
f('C13','GCM1555C1H330JA16D 33pF','Capacitor_SMD:C_0402_1005Metric',20,20,1,.5,.6,{'1':'ISNS','2':'5V_RAW'},t)
f('R3','49.9R current sense EVM','Resistor_SMD:R_0402_1005Metric',20,18.5,1,.5,.6,{'1':'ISNS','2':'L_OUT'},t)
for ref,val,x,y,m in [('R4','100k VIN UVLO',8,7,{'1':'VIN_PROTECTED','2':'EN_UV'}),('R5','20.5k EN UVLO',10,7,{'1':'EN_UV','2':'GND'}),('R6','100k PG pullup',12,18.5,{'1':'VDDA','2':'PG5'}),('R7','54.9k RT 400kHz',14,18.5,{'1':'RT','2':'GND'}),('R8','30.1k config EVM',16,18.5,{'1':'CONFIG','2':'GND'}),('R9','24.9k FB fixed 5V',13.5,20.3,{'1':'VDDA','2':'FB'}),('R10','5.76k EVM external COMP',16,20.3,{'1':'COMP','2':'COMP_C'})]:
 f(ref,val,'Resistor_SMD:R_0402_1005Metric',x,y,1,.5,.6,m,t)
f('C14','CGA2B2X7R1H682K050BA 6.8nF','Capacitor_SMD:C_0402_1005Metric',14,23,1,.5,.6,{'1':'COMP_C','2':'GND'},t)
f('C15','CGA2B2C0G1H470J050BA 47pF','Capacitor_SMD:C_0402_1005Metric',14,22,1,.5,.6,{'1':'COMP','2':'GND'},t)
f('C16','CGA3E2X7R1H104K080AA 100nF 50V','Capacitor_SMD:C_0603_1608Metric',18,31.5,1.6,.8,.85,{'1':'5V_RAW','2':'GND'},t)
f('C17','EEETG2A330P 33uF 100V EVM damping','Capacitor_SMD:CP_Elec_10x10.5',7.5,30.5,10.5,10.5,10.5,{'1':'VIN_PROTECTED','2':'GND'},'https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEETG2A330P',ang=90)
for ref,x,y,n in [('TP1',3,3,'VIN_PROTECTED'),('TP2',8,3,'GND'),('TP3',25,35,'5V_RAW'),('TP4',19.5,35,'GND'),('TP5',15.5,35,'PG5')]:
 f(ref,'Harness/test land only, not qualified connector','TestPoint:TestPoint_Pad_D2.0mm',x,y,2,2,0,{'1':n},'')
p.SaveBoard(str(R/'DOCK-SPR5-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
