#!/usr/bin/python3
"""Placement-only revision of existing central/auxiliary boards; preserve old outline/coordinates.
Actual hardware monitors and interlock, not firmware or manufacture release."""
import pathlib,json,pcbnew as p,math,sys,collections
R=pathlib.Path(__file__).resolve().parent;D=R.parent;S=D/'integrated-power-study'
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def rect(f):
 b=f.GetCourtyard(p.B_CrtYd if f.IsFlipped() else p.F_CrtYd).BBox()
 if b.GetWidth()<=0:b=f.GetBoundingBox(False,False)
 return tuple(p.ToMM(v) for v in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom()))
def overlap(a,b,gap=.2):return not (a[2]+gap<=b[0] or a[0]-gap>=b[2] or a[3]+gap<=b[1] or a[1]-gap>=b[3])
tps='https://www.ti.com/lit/ds/symlink/tps3700.pdf';tlv='https://www.ti.com/lit/ds/symlink/tlv1702.pdf'
and3='https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf';and2='https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf';inv='https://www.ti.com/lit/ds/symlink/sn74lvc1g04.pdf';schmitt='https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf';org='https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf';Rsrc='https://www.yageogroup.com/content/Resource%20Library/Product%20Spec/YAGEO/PYu-RT_1-to-0.01_RoHS_L_15.pdf'
for group,oldname,newname in [('central','DOCK-CENTRAL-A2','DOCK-CENTRAL-A3'),('auxiliary','DOCK-AUX-INTEGRATED-A2','DOCK-AUX-INTEGRATED-A3')]:
 O=R/group;O.mkdir(exist_ok=True);B=p.LoadBoard(str(S/group/(oldname+'.kicad_pcb')));P=json.loads((S/group/'parts.json').read_text());A={a['ref']:a for a in P};Oline=json.loads((S/group/'outline.json').read_text());ox,oy,_=Oline['origin'];N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};F={f.GetReference():f for f in B.GetFootprints()}
 def net(n):
  if n not in N:N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
  return N[n]
 def update(ref,changes,value=None):
  a=A[ref];f=F[ref]
  for k,v in changes.items():
   a['pins'][k]=v
   for pad in f.Pads():
    if pad.GetNumber()==k:pad.SetNet(net(v))
  if value:a['value']=value;f.SetValue(value)
 def inside(a):
  x1,y1,x2,y2=a; x1+=ox;y1+=oy;x2+=ox;y2+=oy
  if group=='central':return x1>=35.45 and y1>=80.45 and x2<=141.05 and y2<=147.55 and (y2<=139.55 or x1>=105.45)
  # exact rounded polygon margin conservative; regions union
  return x1>=35.45 and y1>=143.45 and x2<=128.55 and y2<=194.55 and (x2<=59 or y1>=149.45) and (y2<=189.55 or x1>=48.45)
 occ={r:rect(f) for r,f in F.items() if not f.IsFlipped()}
 def add(ref,val,lib,gx,gy,w,d,h,pins,source,ang=0):
  l,n=lib.split(':');f=p.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',n);assert f,lib
  f.SetFPID(p.LIB_ID(l,n));f.SetReference(ref);f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);f.SetOrientationDegrees(ang);f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
  f.SetPosition(V(0,0));q=rect(f)
  def fit(x,y):
   k=tuple(v+(x-ox if i%2==0 else y-oy)for i,v in enumerate(q))
   return inside(k) and all(not overlap(k,v) for v in occ.values())
  candidates=[(0,gx,gy)]
  for i in range(-60,61):
   for j in range(-60,61):
    if i*i+j*j<=3600:candidates.append((i*i+j*j,round(gx+i*.5,3),round(gy+j*.5,3)))
  pos=next(((x,y)for _,x,y in sorted(candidates)if fit(x,y)),None)
  if not pos:
   allc=sorted(((x-gx)**2+(y-gy)**2,x,y) for x in [ox+i*.5 for i in range(1,215)] for y in [oy+i*.5 for i in range(1,137)]);pos=next(((x,y)for _,x,y in allc if fit(x,y)),None)
  assert pos,(ref,gx,gy)
  gx,gy=pos;f.SetPosition(V(gx-ox,gy-oy));occ[ref]=rect(f)
  for pad in f.Pads():
   if pad.GetNumber() in pins:pad.SetNet(net(pins[pad.GetNumber()]))
  assert set(pins)<=set(a.GetNumber()for a in f.Pads()),ref
  a=dict(ref=ref,value=val,footprint=lib,x=gx-ox,y=gy-oy,gx=gx,gy=gy,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=pins,source=source,source_group='INTERLOCK_A3')
  P.append(a);A[ref]=a;F[ref]=f
 def addR(ref,val,x,y,a,b,size='0603'):
  sizes={'0603':('0603_1608Metric',1.6,.8,.65),'0805':('0805_2012Metric',2,1.25,.7),'1206':('1206_3216Metric',3.2,1.6,.75)}
  z,w,d,h=sizes[size];add(ref,val,'Resistor_SMD:R_'+z,x,y,w,d,h,{'1':a,'2':b},Rsrc)
 def addC(ref,val,x,y,a,b='GND',size='0603'):
  z,w,d,h=('0603_1608Metric',1.6,.8,.9) if size=='0603' else ('0805_2012Metric',2,1.25,1.25);add(ref,val,'Capacitor_SMD:C_'+z,x,y,w,d,h,{'1':a,'2':b},'https://www.murata.com/en-us/products/capacitor/mlcc')
 def logic(ref,typ,x,y,a,b,yout,c=None):
  if typ=='AND3':lib='SOT-363_SC-70-6';w=2.1;pin={'1':a,'2':'GND','3':b,'4':yout,'5':'PD_HOLD_3V3','6':c};val='SN74LVC1G11DCKR';src=and3
  elif typ in ('AND2','OR2'):lib='SOT-23-5';w=2.9;pin={'1':a,'2':b,'3':'GND','4':yout,'5':'PD_HOLD_3V3'};val='SN74LVC1G08DBVR' if typ=='AND2' else 'SN74LVC1G32DBVR';src=and2 if typ=='AND2' else org
  else:lib='SOT-23-5';w=2.9;pin={'2':a,'3':'GND','4':yout,'5':'PD_HOLD_3V3'};val='SN74LVC1G17DBVR' if typ=='BUF' else 'SN74LVC1G04DBVR';src=schmitt if typ=='BUF' else inv
  add(ref,val,'Package_TO_SOT_SMD:'+lib,x,y,w,2.8 if w>2.5 else 2.1,1.1,pin,src)
  addC('C'+str(1000+int(ref[1:])),'100nF 25V X7R',x,y+2.7,'PD_HOLD_3V3')
 def cmp(ref,x,y,ina,inb,oa,ob):
  pins={'2':'GND','3':ina,'4':inb,'5':'PD_HOLD_3V3'}
  if oa:pins['1']=oa
  if ob:pins['6']=ob
  add(ref,'TPS3700DDCR window comparator','Package_TO_SOT_SMD:SOT-363_SC-70-6' if False else 'Package_TO_SOT_SMD:SOT-23-6',x,y,2.9,2.8,1.1,pins,tps)
  addC('C'+str(1000+int(ref[1:])),'100nF 25V X7R',x,y+2.7,'PD_HOLD_3V3')
 def tp(ref,n,x,y):
  add(ref,'Harness solder landing (signal only)','TestPoint:TestPoint_Pad_D1.5mm',x,y,1.5,1.5,0,{'1':n},'')
 if group=='central':
  # Original positions, power MOS and old comparator preserved.
  update('U302',{'1':'SOURCE_ENABLE_READY'})
  # STM32G0B1CEU6 UFQFPN48 physical pins per ST table: PB4 43, PB5 44, PB6 I2C1_SCL 45, PB7 I2C1_SDA 46.
  update('U101',{'43':'HV_REQUEST_PENDING','44':'SPR_PP1_OFF_READBACK','45':'CTRL_PD_SCL','46':'CTRL_PD_SDA'})
  update('U303',{'1':'HV_POWER_READY'})
  update('Q305',{'1':'ACTIVE_PATH'},'2N7002K-7 path active inhibits discharge')
  logic('U306','AND3',96,88,'SOURCE_ENABLE','TPD_FAULT_OK_PENDING','SOURCE_ENABLE_SAFE','PD_SOURCE_ROLE_VALID_PENDING')
  logic('U307','AND3',96,94,'SOURCE_ALLOWED','HV_REQUEST_PENDING','REVERSE_ARM','SPR_OFF_VERIFIED')
  logic('U308','AND2',96,100,'REVERSE_ARM','BQ_OUTPUT_READY','HV_POWER_READY')
  cmp('U309',104,103,'BQ_UV_SENSE','BQ_OV_SENSE','BQ_OUTPUT_READY','BQ_OUTPUT_READY')
  cmp('U310',132,112,'GND','PORT_SAFE_SENSE',None,'PORT_LT5V')
  # Comparator from actual MOS gate and common-source node, divider ratio matched.
  add('U311','TLV1701DBVR high-side gate difference comparator','Package_TO_SOT_SMD:SOT-23-5',126,114,2.9,2.8,1.1,{'1':'HV_SOURCE_OFFSET','2':'GND','3':'HV_GATE_SENSE','4':'HV_GATE_LOW_OK','5':'HOLD_12V'},tlv)
  addC('C311','100nF 25V X7R',126,117,'HOLD_12V')
  logic('U312','AND2',134,106,'HV_GATE_LOW_OK','PORT_LT5V','HV_OFF_RAW')
  logic('U313','BUF',134,100,'HV_OFF_RC',None,'HV_OFF_SAFE')
  logic('U314','INV',134,95,'HV_REQUEST_PENDING',None,'SPR_REQUEST')
  logic('U315','AND3',127,94,'SOURCE_ALLOWED','SPR_REQUEST','SPR_ENABLE','HV_OFF_SAFE')
  logic('U316','INV',126,88,'SPR_ENABLE',None,'SPR_DISABLED')
  logic('U317','AND2',126,83,'SPR_DISABLED','SPR_VBUS_OFF_VERIFIED_PENDING','SPR_OFF_RAW')
  logic('U318','BUF',117,83,'SPR_OFF_RC',None,'SPR_OFF_VERIFIED')
  logic('U319','OR2',110,83,'SPR_ENABLE','GATE_DRV_EN','ACTIVE_PATH')
  logic('U322','AND2',94,108,'SOURCE_ENABLE_SAFE','PP5V_READY','SOURCE_ENABLE_READY')
  logic('U323','AND3',91,115,'SOURCE_ENABLE','HOLD_READY','PD_PP5V_ENABLE','TPD_FAULT_OK_PENDING')
  # Deliberate release-open land isolates the not-yet-proven independent physical SPR VBUS feedback.
  add('JP301','OPEN DNP independent SPR physical off feedback release','Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm',95,117,2.3,1.5,0,{'1':'SPR_PATH_OFF_FEEDBACK_PENDING','2':'SPR_VBUS_OFF_VERIFIED_PENDING'},'')
  addR('R370','100k fail-low raw feedback',92,119,'SPR_PATH_OFF_FEEDBACK_PENDING','GND')
  addR('R371','100k fail-low PP5V ready harness',91,112,'PP5V_READY','GND')
  addR('R372','100k fail-low PP5V enable',89,116,'PD_PP5V_ENABLE','GND')
  # Fail-low receiver inputs/outputs, and raw gate driver input.
  for i,(n,x,y) in enumerate([('TPD_FAULT_OK_PENDING',96,84),('PD_SOURCE_ROLE_VALID_PENDING',92,84),('HV_REQUEST_PENDING',135,84),('SPR_VBUS_OFF_VERIFIED_PENDING',124,79.8),('GATE_PD_GATE_ENABLE_PENDING',109,134),('SPR_ENABLE',129,92),('REVERSE_ARM',95,91),('ACTIVE_PATH',109,85)],330):addR('R'+str(i),'100k fail-low receiver/output',x,y,n,'GND')
  # BQ hardware window nominal 7.16..49.64V, independent of PD negotiated setpoint.
  for i,(val,x,y,a,b,size) in enumerate([('169k 0.1%',100,106,'GATE_CONVERTER_VBUS_ISOLATED','BQ_UV_SENSE','1206'),('10k 0.1%',103,108,'BQ_UV_SENSE','GND','0603'),('619k 0.1%',101,111,'GATE_CONVERTER_VBUS_ISOLATED','BQ_OV_SPLIT','1206'),('612k 0.1%',103,114,'BQ_OV_SPLIT','BQ_OV_SENSE','1206'),('10k 0.1%',104,117,'BQ_OV_SENSE','GND','0603'),('10k pull-up',107,106,'PD_HOLD_3V3','BQ_OUTPUT_READY','0603'),('124k 0.1%',134,115,'GATE_PORT_VBUS_ISOLATED','PORT_SAFE_SENSE','1206'),('10k 0.1%',135,118,'PORT_SAFE_SENSE','GND','0603'),('10k pull-up',136,113,'PD_HOLD_3V3','PORT_LT5V','0603'),
   ('191k 0.1%',122,110,'GATE_GATE','HV_GATE_SENSE','1206'),('10k 0.1%',122,113,'HV_GATE_SENSE','GND','0603'),('191k 0.1%',127,110,'GATE_COMMON_SOURCE','HV_SOURCE_OFFSET','1206'),('10k 0.1%',128,114,'HV_SOURCE_OFFSET','HV_SOURCE_BOT','0603'),('51.1R 0.1%',128,117,'HV_SOURCE_BOT','GND','0603'),('1.91M 0.1%',130,110,'PD_HOLD_3V3','HV_SOURCE_OFFSET','1206'),('10k pull-up',130,114,'PD_HOLD_3V3','HV_GATE_LOW_OK','0603')],340):addR('R'+str(i),val,x,y,a,b,size)
  # Rising qualification RC, immediate-low AND condition additionally required at final stages.
  for i,(raw,rc,x,y) in enumerate([('HV_OFF_RAW','HV_OFF_RC',137,104),('SPR_OFF_RAW','SPR_OFF_RC',120,87)],360):
   addR('R'+str(i),'100k 1% delay charge',x,y,raw,rc)
   addC('C'+str(i),'100nF 25V X7R ±10%',x,y+2.3,rc)
   addR('R'+str(i+2),'1k fast-reset limit',x-3,y+2,rc,rc+'_D')
   add('D'+str(i),'BAT54WS-7-F Schottky fast reset','Diode_SMD:D_SOD-323',x-3,y-.3,1.7,1.25,.9,{'1':raw,'2':rc+'_D'},'https://www.diodes.com/assets/Datasheets/ds30064.pdf')
  # Make transient fail-low independent of RC low propagation by gating delayed outputs with present raw monitor.
  logic('U320','AND2',117,90,'HV_OFF_RAW','HV_OFF_SAFE','HV_OFF_SAFE_LIVE')
  logic('U321','AND2',116,95,'SPR_OFF_RAW','SPR_OFF_VERIFIED','SPR_OFF_VERIFIED_LIVE')
  update('U315',{'6':'HV_OFF_SAFE_LIVE'})
  update('U307',{'6':'SPR_OFF_FINAL'})
  logic('U324','AND2',92,122,'SPR_OFF_VERIFIED_LIVE','SPR_PP1_OFF_READBACK','SPR_OFF_FINAL')
  addR('R373','100k fail-low actual host PP1 readback proposal',91,125,'SPR_PP1_OFF_READBACK','GND')
  # Both TCA9517A reference supplies use the same held rail (VCCA<=VCCB exactly); A pullups host rail, B pullups held rail.
  add('U325','TCA9517ADR I2C repeater powered-off high-Z','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',92,130,3.9,4.9,1.75,{'1':'PD_HOLD_3V3','2':'CTRL_PD_SCL','3':'CTRL_PD_SDA','4':'GND','5':'CTRL_3V3','6':'PD_HOST_SDA','7':'PD_HOST_SCL','8':'PD_HOLD_3V3'},'https://www.ti.com/lit/ds/symlink/tca9517a.pdf')
  addC('C1325','100nF 25V X7R',92,133,'PD_HOLD_3V3')
  for i,(n,v,x,y) in enumerate([('CTRL_PD_SCL','CTRL_3V3',86,130),('CTRL_PD_SDA','CTRL_3V3',86,132),('PD_HOST_SCL','PD_HOLD_3V3',96,130),('PD_HOST_SDA','PD_HOLD_3V3',96,132)],374):addR('R'+str(i),'4.7k I2C pullup 100kHz pending harness C',x,y,v,n)
  tp('TP342','PD_HOST_SCL',91,135);tp('TP343','PD_HOST_SDA',94,135)
  # Harness actual solder-interface pads; not high-current paths.
  for i,(n,x,y) in enumerate([('TPD_FAULT_OK_PENDING',92,82),('PD_SOURCE_ROLE_VALID_PENDING',95,82),('HV_REQUEST_PENDING',98,82),('SPR_PATH_OFF_FEEDBACK_PENDING',101,82),('SPR_ENABLE',104,82),('REVERSE_ARM',107,82),('PD_HOLD_3V3',110,82),('GND',113,82),('PD_PP5V_ENABLE',116,82),('PP5V_READY',119,82)],330):tp('TP'+str(i),n,x,y)
 else:
  # Keep PP5V supply independent from the internal VBUS 5V power switch. PP5V feeds VCONN.
  update('U801',{'12':'PD_PP5V_ENABLE'});update('R804',{'1':'PD_PP5V_ENABLE'},'10k hardware default shutdown');update('TP807',{'1':'PD_PP5V_ENABLE'})
  add('C835','Panasonic 16SVPK220M 220uF 16V OS-CON bulk candidate','Capacitor_SMD:CP_Elec_6.3x5.9',97,166,6.5,6.5,5.9,{'1':'PP5V_PROTECTED','2':'GND'},'https://industrial.panasonic.com/ww/products/pt/os-con/models/16SVPK220M')
  cmp('U813',98,190,'PP5V_UV_SENSE','PP5V_OV_SENSE','PP5V_READY','PP5V_READY')
  addR('R830','110k 0.1% PP5V UV screen',97,185,'PP5V_PROTECTED','PP5V_UV_SENSE','1206')
  addR('R831','10k 0.1% PP5V UV screen',99,187,'PP5V_UV_SENSE','GND')
  addR('R832','124k 0.1% PP5V OV screen',98,182,'PP5V_PROTECTED','PP5V_OV_SENSE','1206')
  addR('R833','10k 0.1% PP5V OV screen',96,180,'PP5V_OV_SENSE','GND')
  addR('R834','10k pull-up',100,190,'PD_HOLD_3V3','PP5V_READY')
  tp('TP830','PP5V_READY',99,193);tp('TP831','PD_PP5V_ENABLE',96,193);tp('TP832','GND',93,193)
 # Keep original project and physical outline; source-only zero routes/zone.
 assert not B.GetTracks() and not B.Zones()
 p.SaveBoard(str(O/(newname+'.kicad_pcb')),B);(O/'parts.json').write_text(json.dumps(P,indent=2)+'\n');(O/'outline.json').write_text(json.dumps(Oline,indent=2)+'\n')
 print(group,len(P),len(P)-len(F)+len(F),flush=True)
