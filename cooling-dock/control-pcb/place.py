#!/usr/bin/python3
"""Low-voltage control layout, not a manufacturing release. No 48V or mains on the PCB."""
import pcbnew as p, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
B=p.BOARD(); B.SetCopperLayerCount(4); B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
NETS={}
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def net(name):
 if name not in NETS:
  q=p.NETINFO_ITEM(B,name);B.Add(q);NETS[name]=q
 return NETS[name]
def fp(ref,val,lib,x,y,ang=0,pads=None,height=1.0,dnp=False,source=''):
 a,b=lib.split(':');f=p.FootprintLoad('/usr/share/kicad/footprints/'+a+'.pretty',b)
 if f is None:raise ValueError(lib)
 f.SetFPID(p.LIB_ID(a,b));f.SetReference(ref);f.SetValue(val);f.SetPosition(V(x,y));f.SetOrientationDegrees(ang); f.SetAttributes(f.GetAttributes() | (p.FP_DNP if dnp else 0))
 f.Reference().SetTextSize(V(1,1));f.Reference().SetVisible(False);f.Value().SetVisible(False)
 B.Add(f)
 pd={}
 for pad in f.Pads():
  k=pad.GetNumber()
  if pads and k in pads:pad.SetNet(net(pads[k]));pd[k]=pads[k]
 parts.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,angle=ang,height=height,dnp=dnp,pins=pd,source=source))
 return f
def line(a,b):
 s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*b));s.SetWidth(p.FromMM(.05));s.SetLayer(p.Edge_Cuts);B.Add(s)
def res(ref,val,x,y,a,b):return fp(ref,val,'Resistor_SMD:R_0402_1005Metric',x,y,0,{'1':a,'2':b},.5)
def cap(ref,val,x,y,a='3V3',b='GND',big=False):return fp(ref,val,'Capacitor_SMD:'+('C_0805_2012Metric' if big else 'C_0402_1005Metric'),x,y,0,{'1':a,'2':b},1.3 if big else .55)
def j(ref,val,x,y,n,names,ang=0,dnp=True):return fp(ref,val,f'Connector_JST:JST_GH_SM{n:02d}B-GHS-TB_1x{n:02d}-1MP_P1.25mm_Horizontal',x,y,ang,{str(i+1):s for i,s in enumerate(names)},4.25,dnp,'https://www.jst-mfg.com/product/detail_e.php?series=105')
parts=[]
for a,b in [((0,0),(70,0)),((70,0),(70,60)),((70,60),(0,60)),((0,60),(0,0))]:line(a,b)
for i,(x,y) in enumerate([(3,3),(67,3),(3,57),(67,57)],1):fp('H'+str(i),'M2 mounting hole (support pending)','MountingHole:MountingHole_2.2mm_M2',x,y,height=0)
# Explicitly planned ordinary GPIO, I2C on software/open-drain, no undocumented AF dependency.
m={'4':'3V3','5':'3V3','6':'3V3','7':'GND','49':'GND','35':'SWDIO','36':'SWCLK','11':'HOST_SW','12':'DOCK_SW','13':'HOST_REQ','14':'COMP_REQ','15':'WD_TICK','16':'WD_OK','17':'DRY_OK','18':'POWER_OK','19':'AIR1_SCL','20':'AIR1_SDA','21':'AIR2_SCL','22':'AIR2_SDA','23':'SURF_SCL','24':'SURF_SDA','25':'FAN1_TACH','26':'FAN2_TACH','27':'FAN3_TACH','28':'FAN1_PWM','30':'FAN2_PWM','31':'FAN3_PWM','37':'PD_ALERT','38':'PD_REQ','39':'PD_STATUS','40':'MOISTURE','41':'HOST_STATUS'}
fp('U1','STM32G0B1CEU6','Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm',32,29,0,m,.8,False,'https://www.st.com/resource/en/datasheet/stm32g0b1ce.pdf')
cap('C1','100nF',26.1,24.0);cap('C2','4.7uF',26.1,21.9,big=True);cap('C3','100nF VREF+',26.1,26.1)
j('J1','3.3V regulated auxiliary input',8,10,2,['3V3','GND'])
j('J2','SWD',16,16,4,['3V3','SWDIO','SWCLK','GND'])
j('J3','Host button',8,22,2,['HOST_SW','GND'])
j('J4','Dock button',8,30,2,['DOCK_SW','GND'])
j('J5','Host isolated contact REQUIRES verified host header',8,40,2,['HOST_COM','HOST_NO'])
j('J6','OEM enable permission REQUIRES interface confirmation',8,49,2,['COMP_COM','COMP_NO'])
j('J7','SHT45 ambient',22,8,4,['3V3','AIR1_SCL','AIR1_SDA','GND'],180)
j('J8','SHT45 interface',34,8,4,['3V3','AIR2_SCL','AIR2_SDA','GND'],180)
j('J9','TMP117 coldplate',46,8,4,['3V3','SURF_SCL','SURF_SDA','GND'],180)
j('J10','TMP117 lid',58,8,4,['3V3','SURF_SCL','SURF_SDA','GND'],180)
j('J11','TMP117 edge',60,18,4,['3V3','SURF_SCL','SURF_SDA','GND'],90)
j('J12','Moisture sensor',60,29,3,['3V3','MOISTURE','GND'],90)
j('J13','Host sense isolated interface',60,38,3,['3V3','HOST_STATUS','GND'],90)
j('J14','PD control/status stage interface TBD',57,49,6,['3V3','PD_REQ','PD_ALERT','PD_STATUS','POWER_OK','GND'],90)
j('J15','Fan 1 control only',20,52,3,['FAN1_PWM_OD','FAN1_TACH','GND'])
j('J16','Fan 2 control only',32,52,3,['FAN2_PWM_OD','FAN2_TACH','GND'])
j('J17','Fan 3 control only',44,52,3,['FAN3_PWM_OD','FAN3_TACH','GND'])
# Actual 2N7002 SOT23 pinout: 1 gate, 2 source, 3 drain. Interface qualification pending.
for i,x in enumerate([24,34,44],1):
 fp(f'Q{i}','2N7002', 'Package_TO_SOT_SMD:SOT-23',x,43,0,{'1':f'FAN{i}_PWM','2':'GND','3':f'FAN{i}_PWM_OD'},1.1,True,'https://assets.nexperia.com/documents/data-sheet/2N7002.pdf')
 res(f'R{i}', '100k gate pulldown',x,46,f'FAN{i}_PWM','GND')
 res(f'R{i+3}','10k tach pullup',x+3.6,43,'3V3',f'FAN{i}_TACH')
for i,(x,y,a) in enumerate([(23,13,'AIR1_SCL'),(27,13,'AIR1_SDA'),(32,13,'AIR2_SCL'),(36,13,'AIR2_SDA'),(42,13,'SURF_SCL'),(46,13,'SURF_SDA')],7):res(f'R{i}','4.7k candidate I2C pullup',x,y,'3V3',a)
res('R13','10k',14,22,'3V3','HOST_SW');res('R14','10k',14,30,'3V3','DOCK_SW')
cap('C4','100nF',17,22,'HOST_SW','GND');cap('C5','100nF',17,30,'DOCK_SW','GND')
# isolated normally open contact candidates, output load and external interface not qualified; DNP.
for i,y,req,com,no in [(2,36,'HOST_REQ','HOST_COM','HOST_NO'),(3,45,'COMP_SAFE_PERMIT','COMP_COM','COMP_NO')]:
 fp('U'+str(i),'Panasonic AQY212GS PhotoMOS candidate', 'Package_SO:SOP-4_3.8x4.1mm_P2.54mm',15,y,0,{'1':f'PHOTO{i}_A','2':'GND','3':com,'4':no},2.1,True,'https://industry.panasonic.com/global/en/products/control/relay/photomos/number/aqy212gs')
 res('R'+str(i+13),'330R LED candidate',21,y,req,f'PHOTO{i}_A')
# Safety functions external provisional header until hardware qualification; default no compressor permission.
j('J18','External watchdog + hard interlock candidate',44,22,7,['3V3','WD_TICK','WD_OK','DRY_OK','COMP_REQ','GND','GND'],0)
res('R17','100k',39,32,'COMP_REQ','GND');res('R18','100k',39,35,'COMP_SAFE_PERMIT','GND');res('R19','100k',24,34,'HOST_REQ','GND');res('R20','100k',43,33,'PD_REQ','GND')
# DNP independent 3.3V auxiliary provision has no pin map until converter approved.
j('J19','External safety power/status',31,37,3,['3V3','POWER_OK','GND'],180)
# Actual TI watchdog and two 3-input gates: gating concept, DNP until timing/latch tests.
fp('U4','TPS3430DRCR watchdog DNP','Package_DFN_QFN:DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm',46,27,0,{'1':'3V3','3':'3V3','4':'WD_CRST','5':'GND','6':'3V3','7':'WD_TICK','8':'WD_OK','10':'3V3','11':'GND'},1.0,True,'https://www.ti.com/lit/ds/symlink/tps3430.pdf')
cap('C6','100nF',50,27)
cap('C7','CRST delay C TBD',50,29.5,'WD_CRST','GND')
res('R21','10k watchdog pullup',41.5,27,'3V3','WD_OK')
fp('U5','SN74LVC1G11DCKR interlock candidate','Package_TO_SOT_SMD:SOT-363_SC-70-6',46,36,0,{'1':'COMP_REQ','2':'GND','3':'WD_OK','4':'COMP_GATE1','5':'3V3','6':'DRY_OK'},1.1,True,'https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf')
fp('U6','SN74LVC1G11DCKR power interlock candidate','Package_TO_SOT_SMD:SOT-363_SC-70-6',50,39,0,{'1':'COMP_GATE1','2':'GND','3':'POWER_OK','4':'COMP_SAFE_PERMIT','5':'3V3','6':'3V3'},1.1,True,'https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf')
res('R22','100k dry input pulldown',44,39,'DRY_OK','GND')
res('R23','100k power input pulldown',52,43,'POWER_OK','GND')
cap('C8','100nF',49,35);cap('C9','100nF',53,39)
# reserve isolated OEM and host outputs no direct 48V contact; route none at this stage.
for name,x,y in [('LV CTRL A1 - STUDY',35,57.2)]:
 t=p.PCB_TEXT(B);t.SetText(name);t.SetPosition(V(x,y));t.SetTextSize(V(1,1));t.SetTextThickness(p.FromMM(.11));t.SetLayer(p.F_SilkS);B.Add(t)
p.SaveBoard(str(ROOT/'DOCK-CTRL-A1.kicad_pcb'),B)
(ROOT/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
