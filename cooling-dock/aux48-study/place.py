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
 a,b=lib.split(':');g=p.FootprintLoad('/usr/share/kicad/footprints/'+a+'.pretty',b);assert g is not None
 g.SetFPID(p.LIB_ID(a,b));g.SetReference(ref);g.SetValue(val);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);g.Reference().SetVisible(False);g.Value().SetVisible(False);B.Add(g)
 for z in g.Pads():
  if z.GetNumber() in m:z.SetNet(NN(m[z.GetNumber()]))
 P.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=m,source=src))
def l(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)

for a,b in [((0,0),(36,0)),((36,0),(36,26)),((36,26),(0,26)),((0,26),(0,0))]:l(a,b)
t='https://www.ti.com/lit/ds/symlink/lm5164.pdf'
f('U1','LM5164DDAR','Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm',13,10,6.2,5.0,1.7,{'1':'GND','2':'VIN_FUSED','3':'VIN_FUSED','4':'RON','5':'FB','7':'BST','8':'SW','9':'GND'},t)
f('L1','MSS1246T-683MLC 68uH','Inductor_SMD:L_Coilcraft_MSS1246T-XXX',25,12,12.6,12.6,4.8,{'1':'SW','2':'AUX_12V'},'https://www.coilcraft.com/en-us/products/power/shielded-inductors/ferrite-drum/mss-mos/mss1246t/mss1246t-683/')
for i,y in [(1,7),(2,11)]:f('C'+str(i),'CGA6N3X7R2A225K230AB 2.2uF 100V','Capacitor_SMD:C_1210_3225Metric',7,y,3.6,2.8,2.6,{'1':'VIN_FUSED','2':'GND'},'https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6N3X7R2A225K230AB')
for i,x,y in [(3,27,22),(4,32,22)]:f('C'+str(i),'TMK325B7226KMHT 22uF 25V','Capacitor_SMD:C_1210_3225Metric',x,y,3.6,2.8,2.8,{'1':'AUX_12V','2':'GND'},t)
f('C5','GCM155R71H222KA37D 2.2nF 50V','Capacitor_SMD:C_0402_1005Metric',17.5,7,1.0,.5,.55,{'1':'BST','2':'SW'},t)
f('C6','CGA3E2X7R2A332K080AA 3.3nF 100V','Capacitor_SMD:C_0603_1608Metric',19,21,1.6,.8,.9,{'1':'RIPPLE','2':'AUX_12V'},t)
f('C7','C0603C560J5GACTU 56pF C0G 50V','Capacitor_SMD:C_0603_1608Metric',14.8,17.5,1.6,.8,.9,{'1':'RIPPLE','2':'FB'},t)
for ref,val,x,y,m in [('R1','RG1608P-1053-B-T5 100k',12,14.5,{'1':'RON','2':'GND'}),('R2','453k 1% 0603',17,15.2,{'1':'AUX_12V','2':'FB'}),('R3','RG1608P-4992-B-T5 49.9k',14,23,{'1':'FB','2':'GND'}),('R4','453k 1% 0603',16,20,{'1':'SW','2':'RIPPLE'})]:
 f(ref,val,'Resistor_SMD:R_0603_1608Metric',x,y,1.6,.8,.7,m,t)
f('F1','0453001.MR 1A 125VDC; DC interrupt gate','Fuse:Fuse_Littelfuse-NANO2-451_453',9,3.5,6.1,2.69,2.69,{'1':'BUS_48V_BRANCH','2':'VIN_FUSED'},'https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/surface-mount-fuses/nano-2-fuses/453/0453001')
# Input lands are not production-rated connection hardware. Qualified branch OVP/reverse-polarity/limited current required upstream.
for ref,x,y,n in [('TP1',2.5,3.5,'BUS_48V_BRANCH'),('TP2',2.5,10,'GND'),('TP3',33.5,4,'AUX_12V'),('TP4',33.5,9,'GND')]:
 f(ref,'Harness land only; no current rating','TestPoint:TestPoint_Pad_D2.5mm',x,y,2.5,2.5,0,{'1':n},'')
# Damping reserve: exact part to select with actual harness L/ESR; this is not assigned an approved MPN.
f('C8','EDH226M100S9MAA 22uF 100V DNP; damping not qualified','Capacitor_SMD:CP_Elec_8x10.5',7.5,20,8.5,8.5,10.5,{'1':'VIN_FUSED','2':'GND'},'https://search.kemet.com/component-documentation/download/specsheet/EDH226M100S9MAA')
p.SaveBoard(str(R/'DOCK-AUX-48-12-A1.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
