#!/usr/bin/python3
"""Main 48V bus reverse current hardware guard from ADI Figure 15; no routing."""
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


for a,b in [((0,0),(28,0)),((28,0),(28,16)),((28,16),(0,16)),((0,16),(0,0))]:l(a,b)
t='https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4359.pdf'
f('U1','LTC4359IMS8#PBF','Package_SO:MSOP-8_3x3mm_P0.65mm',12,10,5.1,3.2,1.1,{'1':'GATE','2':'LOP_BUS_INPUT','4':'LOP_BUS_INPUT','5':'LOP_BUS_INPUT','6':'VSS','8':'DCDC_BATT_ISOLATED'},t)
f('Q1','FDMS86101 100V Power56','Package_SO:ONSemi_SO-8FL_488AA',14,4.5,6.3,5.2,1.2,{'1':'LOP_BUS_INPUT','2':'LOP_BUS_INPUT','3':'LOP_BUS_INPUT','4':'GATE','5':'DCDC_BATT_ISOLATED'},'https://www.onsemi.com/pdf/datasheet/fdms86101-d.pdf')
f('D1','SMAT70A reference transient clamp, availability/energy TBD','Diode_SMD:D_SMA',4.5,8.5,5.3,2.8,2.3,{'1':'LOP_BUS_INPUT','2':'VSS'},t)
f('D2','DDZ9699T-7 12V gate clamp','Diode_SMD:D_SOD-523',17,9,1.65,.85,.8,{'1':'GATE','2':'LOP_BUS_INPUT'},'https://www.diodes.com/part/view/DDZ9699T')
f('D3','SMAT70A reference differential clamp, availability/energy TBD','Diode_SMD:D_SMA',22,4.5,5.3,2.8,2.3,{'1':'DCDC_BATT_ISOLATED','2':'LOP_BUS_INPUT'},t)
f('R1','1k VSS reference protection resistor','Resistor_SMD:R_1206_3216Metric',12,13.5,3.2,1.6,.8,{'1':'VSS','2':'GND'},t)
f('C1','47nF 100V C0G/X7R candidate','Capacitor_SMD:C_0805_2012Metric',20.5,10,2,1.25,1.25,{'1':'DCDC_BATT_ISOLATED','2':'VSS'},t)
for ref,x,y,n in [('TP1',4,3.5,'LOP_BUS_INPUT'),('TP2',24,12.5,'DCDC_BATT_ISOLATED'),('TP3',4,13.5,'GND')]:
 f(ref,'Harness land occupancy only: full-load ampacity TBD','TestPoint:TestPoint_Pad_D2.5mm',x,y,2.5,2.5,0,{'1':n},'')
p.SaveBoard(str(R/'DOCK-PD-REVERSE-GUARD-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
