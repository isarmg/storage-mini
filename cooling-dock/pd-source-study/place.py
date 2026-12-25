#!/usr/bin/python3
"""Source-role PD power stage nominal placement, no nets/route and no production claims."""
import pathlib,pcbnew as p,json
R=pathlib.Path(__file__).resolve().parent; B=p.BOARD();B.SetCopperLayerCount(4);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
parts=[]
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def f(ref,val,lib,x,y,w,d,h,source,ang=0):
 a,b=lib.split(':');dpath=R/'DOCK_PD.pretty' if a=='DOCK_PD' else pathlib.Path('/usr/share/kicad/footprints')/(a+'.pretty')
 fp=p.FootprintLoad(str(dpath),b);assert fp is not None,lib
 fp.SetFPID(p.LIB_ID(a,b));fp.SetReference(ref);fp.SetValue(val);fp.Reference().SetVisible(False);fp.Value().SetVisible(False);fp.SetPosition(V(x,y));fp.SetOrientationDegrees(ang);fp.SetAttributes(fp.GetAttributes()|p.FP_DNP);B.Add(fp)
 parts.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,source=source))
def line(a,b):
 q=p.PCB_SHAPE();q.SetShape(p.SHAPE_T_SEGMENT);q.SetStart(V(*a));q.SetEnd(V(*b));q.SetWidth(p.FromMM(.05));q.SetLayer(p.Edge_Cuts);B.Add(q)
for a,b in [((0,0),(75,0)),((75,0),(75,55)),((75,55),(0,55)),((0,55),(0,0))]:line(a,b)
for i,(x,y) in enumerate([(3,3),(72,3),(3,52),(72,52)],1):f('H'+str(i),'M2 (mount pending)','MountingHole:MountingHole_2.2mm_M2',x,y,2.2,2.2,0,'')
ti='https://www.ti.com/tool/PMP41115';bom='https://www.ti.com/lit/pdf/TIDMDE0'
f('U1','BQ25756RRVR','Package_DFN_QFN:QFN-36-1EP_5x6mm_P0.5mm_EP3.6x4.6mm',37.5,12,5.1,6.1,1.0,'https://www.ti.com/lit/ds/symlink/bq25756.pdf')
f('L1','CMLB135T-100MS 10uH','DOCK_PD:Cyntec_CMLB135T',37.5,27.5,13.8,12.8,5.0,'https://www.cyntec.com/upfile/products/download/CMLB135T-000%20%28A7%29.pdf')
for i,(x,y) in enumerate([(24,21),(24,34),(51,21),(51,34)],1):
 f('Q'+str(i),'SiR880BDP-T1-RE3 80V','DOCK_PD:Vishay_SiR606DP_PowerPAK_SO8',x,y,6.15,5.15,1.2,'https://www.vishay.com/docs/63031/sir880bdp.pdf')
# Actual reference bulk cap part numbers. Tall group intentionally top/bottom, outside suction-tank Z39..69.
for i,(x,y) in enumerate([(10,10),(24,8),(49,47),(63,45)],1):f('C'+str(i),'PCR1J101MCL1GS 100uF 63V','Capacitor_SMD:CP_Elec_10x12.6',x,y,10.3,10.3,12.6,bom)
for i,(x,y) in enumerate([(10,45),(63,10)],5):f('C'+str(i),'EEHZC1J560P 56uF 63V','Capacitor_SMD:CP_Elec_10x10.5',x,y,10.0,10.0,10.5,'https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZC1J560P')
# Reference 100 V local ceramic network, mechanical placements not final topology.
for i,(x,y) in enumerate([(17,21),(17,25),(17,31),(17,35),(58,21),(58,25),(58,31),(58,35)],7):
 f('C'+str(i),'100V MLCC reference candidate','Capacitor_SMD:C_1210_3225Metric',x,y,3.2,2.5,2.5,bom)
for i,(x,y) in enumerate([(19,16),(29,16),(45,16),(55,16),(19,40),(28,40),(45,40),(55,40)],15):
 f('C'+str(i),'100V MLCC reference candidate','Capacitor_SMD:C_0805_2012Metric',x,y,2,1.25,1.25,bom)
for i,(x,y) in enumerate([(8,28),(67,28)],1):f('R'+str(i),'WSL25125L000FEA 5mOhm 1W','Resistor_SMD:R_2512_6332Metric',x,y,6.3,3.2,.7,bom)
for i,(x,y) in enumerate([(30,19),(30,37),(45,19),(45,37)],3):f('R'+str(i),'gate R candidate (value TBD)','Resistor_SMD:R_0603_1608Metric',x,y,1.6,.8,.65,bom)
for i,(x,y) in enumerate([(31,6),(35,6),(39,6),(43,6),(31,10),(31,13),(43,10),(43,13),(34,17),(38,17),(42,17),(34,37),(38,37),(42,37),(38,41),(42,41),(35,45),(39,45)],7):
 f('R'+str(i),'controller reference support (value TBD)','Resistor_SMD:R_0402_1005Metric',x,y,1.0,.5,.55,bom)
# Connection pads deliberately leave part/harness undecided. No power path implemented.
for i,(x,y) in enumerate([(9,36),(66,19)],1):
 f('TP'+str(i),'Power harness land occupancy only - not connector','TestPoint:TestPoint_Pad_D3.0mm',x,y,3,3,0,'')
for i,(x,y) in enumerate([(20,48),(49,6)],3):f('TP'+str(i),'Return harness land occupancy only','TestPoint:TestPoint_Pad_D3.0mm',x,y,3,3,0,'')
f('J1','LV I2C/enable interface candidate only','Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal',37.5,50,7.1,4.5,4.25,'https://www.jst-mfg.com/product/detail_e.php?series=105')
# Source disconnect candidates modeled separately from the 4 converter switches.
# LM74502 reference supports reverse polarity/OVP, not a complete bidirectional 48V port gate.
for i,y in [(5,45),(6,51.5)]:f('Q'+str(i),'SiR880BDP 80V back-to-back disconnect candidate','DOCK_PD:Vishay_SiR606DP_PowerPAK_SO8',26.5,y,6.15,5.15,1.2,'https://www.vishay.com/docs/63031/sir880bdp.pdf')
f('U2','LM74502HDDF 65V path controller candidate','DOCK_PD:TI_DDF0008A',32.5,40,2.95,1.65,1.1,'https://www.ti.com/product/LM74502H')
# Datasheet-verified topology only; all DNP. No connection to external LOP or Type-C.
# Undefined compensation, protection, VBUS path, external switching and supply pins remain deliberately unassigned.
M={'U1':{'1':'I2C_SCL_INTENT','2':'I2C_SDA_INTENT','17':'PGND','18':'SW2','19':'HIDRV2','20':'BTST2','21':'LODRV2','22':'PGND','23':'DRV_SUP_PENDING','24':'REGN','25':'LODRV1','26':'BTST1','27':'HIDRV1','28':'SW1','37':'PGND'},
'L1':{'1':'SW1','2':'SW2'},
'Q1':{'1':'SW1','2':'SW1','3':'SW1','4':'GATE_Q1','5':'PORT_STAGE_ISOLATED'},
'Q2':{'1':'PGND','2':'PGND','3':'PGND','4':'GATE_Q2','5':'SW1'},
'Q3':{'1':'SW2','2':'SW2','3':'SW2','4':'GATE_Q3','5':'DC_STAGE_ISOLATED'},
'Q4':{'1':'PGND','2':'PGND','3':'PGND','4':'GATE_Q4','5':'SW2'},
'R3':{'1':'HIDRV1','2':'GATE_Q1'},'R4':{'1':'LODRV1','2':'GATE_Q2'},'R5':{'1':'HIDRV2','2':'GATE_Q3'},'R6':{'1':'LODRV2','2':'GATE_Q4'}}
for i in [1,2,5,7,8,9,10]:M['C'+str(i)]={'1':'PORT_STAGE_ISOLATED','2':'PGND'}
for i in [3,4,6,11,12,13,14]:M['C'+str(i)]={'1':'DC_STAGE_ISOLATED','2':'PGND'}
# True IC gate-supply and bootstrap capacitors, reference values/voltage to be finalized by TI design tool.
M['C15']={'1':'BTST1','2':'SW1'};M['C16']={'1':'BTST2','2':'SW2'};M['C17']={'1':'REGN','2':'PGND'};M['C18']={'1':'DRV_SUP_PENDING','2':'PGND'}
CVAL={'C15':'Bootstrap cap - exact value pending','C16':'Bootstrap cap - exact value pending','C17':'4.7uF REGN bypass - candidate','C18':'4.7uF DRV_SUP bypass - candidate'}
N={}
for a in parts:
 a['dnp']=True;a['height']=a['h'];a['pins']=M.get(a['ref'],{})
 if a['ref'] in CVAL:a['value']=CVAL[a['ref']]
 g=next(x for x in B.GetFootprints() if x.GetReference()==a['ref']);g.SetValue(a['value'])
 for pad in g.Pads():
  if pad.GetNumber() not in a['pins']:continue
  k=a['pins'][pad.GetNumber()]
  if k not in N:N[k]=p.NETINFO_ITEM(B,k);B.Add(N[k])
  pad.SetNet(N[k])
p.SaveBoard(str(R/'DOCK-PD-POWER-A1.kicad_pcb'),B)
(R/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
