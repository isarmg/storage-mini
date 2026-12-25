#!/usr/bin/python3
"""12V regulated auxiliary board, datasheet Figure 35 circuit candidate; no routes."""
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
for a,b in [((0,0),(24,0)),((24,0),(24,16)),((24,16),(0,16)),((0,16),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ds/symlink/tps62162.pdf'
f('U1','TPS62162DSGR 3.3V buck','Package_DFN_QFN:DFN-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm',10.5,7,2.1,2.1,.8,{'1':'GND','2':'AUX_12V','3':'AUX_12V','4':'GND','5':'GND','6':'3V3','7':'SW','8':'PG','9':'GND'},t)
f('L1','XAL4020-222MEC 2.2uH','Inductor_SMD:L_Coilcraft_XAL4020-XXX',15,5.5,4.2,4.2,2.1,{'1':'SW','2':'3V3'},'https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal40xx/xal4020-222/')
f('C1','10uF 25V X7R min effective C TBD','Capacitor_SMD:C_1206_3216Metric',9.5,3.0,3.2,1.6,1.6,{'1':'AUX_12V','2':'GND'},t)
f('C2','22uF 10V X5R min effective C TBD','Capacitor_SMD:C_0805_2012Metric',19.5,2.4,2,1.25,1.3,{'1':'3V3','2':'GND'},t)
f('R1','100k PG pullup to locally generated rail','Resistor_SMD:R_0402_1005Metric',10.5,10,1,.5,.55,{'1':'3V3','2':'PG'},t)
f('J1','Qualified LOP auxiliary 12V ONLY','Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal',4,7.5,4.5,4.5,4.25,{'1':'AUX_12V','2':'GND'},ang=-90)
f('J2','3V3 low voltage and PG','Connector_JST:JST_GH_SM03B-GHS-TB_1x03-1MP_P1.25mm_Horizontal',19.7,12,5.7,4.5,4.25,{'1':'3V3','2':'GND','3':'PG'},ang=180)
p.SaveBoard(str(R/'DOCK-AUX-3V3-A1.kicad_pcb'),B);(R/'aux-parts.json').write_text(json.dumps(P,indent=2)+'\n')
