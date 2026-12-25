#!/usr/bin/python3
"""Actual EPR-qualified-receptacle panel placement candidate, no high-power net."""
import pcbnew as p,json,pathlib
R=pathlib.Path(__file__).resolve().parent;B=p.BOARD();B.SetCopperLayerCount(4);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));parts=[]
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def f(ref,val,lib,x,y,w,d,h,source,ang=0,back=False):
 l,n=lib.split(':');path=R/'DOCK_PD.pretty' if l=='DOCK_PD' else pathlib.Path('/usr/share/kicad/footprints')/(l+'.pretty')
 g=p.FootprintLoad(str(path),n);assert g is not None,lib;g.SetFPID(p.LIB_ID(l,n));g.SetReference(ref);g.SetValue(val);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);g.Reference().SetVisible(False);g.Value().SetVisible(False);
 if back:pass
 B.Add(g)
 if back:g.Flip(V(x,y),False)
 parts.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,w=w,d=d,h=h,source=source,side='B' if back else 'F'))
def l(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)
for a,b in [((0,0),(26,0)),((26,0),(26,10.5)),((26,10.5),(0,10.5)),((0,10.5),(0,0))]:l(a,b)
f('J1','GCT USB4110-GF-A 48VDC 5A 240W','Connector_USB:USB_C_Receptacle_GCT_USB4110',13,7.425,8.94,7.35,3.26,'https://gct.co/connector/usb4110')
f('U1','TPS26750ASRSMR EPR source controller','DOCK_PD:TI_RSM0032B',3.2,5.4,4,4,.9,'https://www.ti.com/lit/ds/symlink/tps26750a.pdf')
f('U2','TPD4S480 RUK0020B EPR protector','Package_DFN_QFN:Texas_RUK0020B_WQFN-20-1EP_3x3mm_P0.4mm_EP1.7x1.7mm',22.6,5.4,3,3,.8,'https://www.ti.com/lit/ds/symlink/tpd4s480.pdf')
# Reference support placeholders only: actual source config and voltage monitor topology not yet approved.
for i,(x,y) in enumerate([(2,1.2),(4.5,1.2),(2,8.8),(4.5,8.8),(20.0,1.5),(23.5,1.5),(22,8.8),(24,8.8),(8,1.0),(11,1),(14,1),(17,1)],1):
 if i==5:f('C5','GRM188R71C105KA12D 1uF 16V','Capacitor_SMD:C_0603_1608Metric',x,y,1.6,.8,.9,'https://www.ti.com/lit/ds/symlink/tpd4s480.pdf')
 elif i==6:f('C6','TDK CGA4J2X7R2A104K125AA 100nF 100V','Capacitor_SMD:C_0805_2012Metric',x,y,2,1.25,1.35,'https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/cga4j2x7r2a104k125aa.pdf')
 else:f('C'+str(i),'reference bypass/filter candidate','Capacitor_SMD:C_0402_1005Metric',x,y,1,.5,.55,'https://www.ti.com/tool/PMP41115')
# Reference firmware configuration EEPROM, reverse-side to conserve the original port corridor.
f('U3','CAT24C512WI-GT3 512kbit EEPROM candidate','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',4.1,5.4,3.9,4.9,1.75,'https://www.ti.com/lit/pdf/TIDMDE0',back=True)
# Verified TPD4S480 Fig7-1 external SPR power bypass, source LV -> drain connector.
f('Q1','CSD18543Q3A 60V SPR bypass candidate','DOCK_PD:TI_DNH0008A_CSD18543Q3A',13,7.5,3.5,3.25,.9,'https://www.ti.com/lit/ds/symlink/csd18543q3a.pdf',back=True)
for i,x in [(13,10),(14,15)]:
 f('C'+str(i),'10uF 25V PP5V bypass candidate','Capacitor_SMD:C_0805_2012Metric',x,1.8,2,1.25,1.35,'https://www.ti.com/lit/ug/slvudl6/slvudl6.pdf',back=True)
f('C15','100nF 100V port bypass candidate','Capacitor_SMD:C_0805_2012Metric',19,5.5,2,1.25,1.35,'https://www.ti.com/lit/ds/symlink/tpd4s480.pdf',back=True)
f('R1','10k FLT pullup','Resistor_SMD:R_0603_1608Metric',21.5,2,1.6,.8,.6,'https://www.ti.com/lit/ds/symlink/tpd4s480.pdf',back=True)
for ref,x,y in [('TP1',9.4,8.5),('TP2',16.8,8.3),('TP3',22.6,8.3)]:
 f(ref,'Harness pad only, no amperage or connector qualification','TestPoint:TestPoint_Pad_D2.0mm',x,y,2,2,0,'',back=True)
# Standard Type-C pin pairs that the official footprint physically merges.
# Net names describe the connector-side port, NOT a connected source power path.
M={'J1':{'A1':'PORT_GND','A12':'PORT_GND','B1':'PORT_GND','B12':'PORT_GND','A4':'PORT_VBUS_ISOLATED','A9':'PORT_VBUS_ISOLATED','B4':'PORT_VBUS_ISOLATED','B9':'PORT_VBUS_ISOLATED','A5':'PORT_CC1','B5':'PORT_CC2'},
'U1':{'1':'PD_LDO_3V3','4':'LDO_1V5','11':'PORT_GND','12':'PORT_GND','14':'PORT_GND','19':'PORT_GND','24':'PD_CC1_PROTECTED','25':'PD_CC2_PROTECTED','26':'VBUS_DIVIDED','27':'VBUS_DIVIDED','32':'PD_3V3_IN_PENDING','33':'PORT_GND','15':'CFG_SDA','16':'CFG_SCL'},
'U2':{'3':'VBIAS','4':'PORT_CC1','5':'PORT_CC2','6':'PORT_GND','7':'PORT_GND','8':'PORT_GND','10':'PD_LDO_3V3','11':'PD_CC2_PROTECTED','12':'PD_CC1_PROTECTED','13':'PORT_GND','18':'PORT_GND','19':'VBUS_DIVIDED','20':'PORT_VBUS_ISOLATED','21':'PORT_GND'},
'U3':{'4':'PORT_GND','5':'CFG_SDA','6':'CFG_SCL','8':'PD_LDO_3V3'},
'C5':{'1':'PD_LDO_3V3','2':'PORT_GND'},'C6':{'1':'VBIAS','2':'PORT_GND'},'C7':{'1':'VBUS_DIVIDED','2':'PORT_GND'}}
M['U1'].update({'28':'PP5V_PENDING','29':'PP5V_PENDING','20':'POWER_PATH_EN_PENDING'})
M['U2'].update({'9':'FAULT_N','17':'SPR_BYPASS_GATE'})
M['Q1']={'1':'VBUS_DIVIDED','2':'VBUS_DIVIDED','3':'VBUS_DIVIDED','4':'SPR_BYPASS_GATE','5':'PORT_VBUS_ISOLATED','6':'PORT_VBUS_ISOLATED','7':'PORT_VBUS_ISOLATED','8':'PORT_VBUS_ISOLATED','9':'PORT_VBUS_ISOLATED'}
for ref in ['C13','C14']:M[ref]={'1':'PP5V_PENDING','2':'PORT_GND'}
M['C15']={'1':'PORT_VBUS_ISOLATED','2':'PORT_GND'}
M['R1']={'1':'PD_LDO_3V3','2':'FAULT_N'}
M['TP1']={'1':'PP5V_PENDING'};M['TP2']={'1':'PORT_GND'};M['TP3']={'1':'PORT_VBUS_ISOLATED'}
# Exact VBIAS source cap requires 63V minimum; use 100V rated C in final design; not supplied here.
CVAL={'C5':'GRM188R71C105KA12D 1uF 16V VPWR','C6':'TDK CGA4J2X7R2A104K125AA 100nF 100V VBIAS, effective 40–140nF verify','C7':'100nF 50V VBUS_LV - candidate'}
N={}
for a in parts:
 a['pins']=M.get(a['ref'],{});a['height']=a['h'];a['dnp']=True
 g=next(x for x in B.GetFootprints() if x.GetReference()==a['ref'])
 if a['ref'] in CVAL:a['value']=CVAL[a['ref']];g.SetValue(a['value'])
 for pad in g.Pads():
  if pad.GetNumber() not in a['pins']:continue
  k=a['pins'][pad.GetNumber()]
  if k not in N:N[k]=p.NETINFO_ITEM(B,k);B.Add(N[k])
  pad.SetNet(N[k])
p.SaveBoard(str(R/'DOCK-PD-PANEL-A2.kicad_pcb'),B)
(R/'panel-parts.json').write_text(json.dumps(parts,indent=2)+'\n')
