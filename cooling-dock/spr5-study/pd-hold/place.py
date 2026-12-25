#!/usr/bin/python3
"""12V held PD safety rail to 3.3V; no routing."""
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


for a,b in [((0,0),(24,0)),((24,0),(24,28)),((24,28),(0,28)),((0,28),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ds/symlink/tps62162.pdf'
f('D1','SS14-E3/61T 40V 1A Schottky','Diode_SMD:D_SMA',6,3,5.3,2.8,2.3,{'1':'HOLD_CHARGE','2':'AUX_12V_IN'},'https://www.vishay.com/docs/88746/ss12.pdf')
f('R1','33R pulse rated charging resistor candidate 1.5W','Resistor_SMD:R_2512_6332Metric',16,3,6.3,3.2,.8,{'1':'HOLD_CHARGE','2':'HOLD_12V'},'https://www.vishay.com/docs/20043/crcwhpe3.pdf')
for i,x in [(1,6.1),(2,17.5)]:
 f('C'+str(i),'EEEFT1E471AP 470uF 25V','Capacitor_SMD:CP_Elec_8x10.5',x,20,8.5,8.5,10.5,{'1':'HOLD_12V','2':'GND'},'https://industrial.panasonic.com/cdbs/www-data/pdf/RDE0000/RDE0000COL98.pdf',ang=90)
f('U1','TPS62162DSGR 3.3V buck','Package_DFN_QFN:DFN-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm',10,10.5,2.1,2.1,.8,{'1':'GND','2':'HOLD_12V','3':'HOLD_12V','4':'GND','5':'GND','6':'PD_HOLD_3V3','7':'SW','8':'PG_HOLD','9':'GND'},t)
f('L1','XAL4020-222MEC 2.2uH','Inductor_SMD:L_Coilcraft_XAL4020-XXX',15,10.5,4.2,4.2,2.1,{'1':'SW','2':'PD_HOLD_3V3'},'https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal40xx/xal4020-222/')
f('C3','10uF 25V X7R effective value TBD','Capacitor_SMD:C_1206_3216Metric',9.5,7,3.2,1.6,1.6,{'1':'HOLD_12V','2':'GND'},t)
f('C4','22uF 10V X5R effective value TBD','Capacitor_SMD:C_0805_2012Metric',19.5,10,2,1.25,1.3,{'1':'PD_HOLD_3V3','2':'GND'},t)
f('R2','100k PG pullup','Resistor_SMD:R_0402_1005Metric',10,13,1,.5,.55,{'1':'PD_HOLD_3V3','2':'PG_HOLD'},t)
for i,(x,y,n) in enumerate([(2,6.3,'AUX_12V_IN'),(2.5,9,'GND'),(21.5,7,'PD_HOLD_3V3'),(13,26,'HOLD_12V'),(21,26,'GND'),(21,14,'PG_HOLD')],1):
 f('TP'+str(i),'Test/harness land only','TestPoint:TestPoint_Pad_D1.5mm',x,y,1.5,1.5,0,{'1':n},'')
p.SaveBoard(str(R/'DOCK-PD-HOLD-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
