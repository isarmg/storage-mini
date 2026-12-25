#!/usr/bin/python3
"""Non-release single-path central A4 placement; original A3 unchanged."""
import pathlib,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;D=R.parent;S=D/'interlock-a3/central'
B=p.LoadBoard(str(S/'DOCK-CENTRAL-A3.kicad_pcb'));P=json.loads((S/'parts.json').read_text());A={r['ref']:r for r in P};F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};O=json.loads((S/'outline.json').read_text());ox,oy,_=O['origin']
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def net(n):
 if n not in N:N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
 return N[n]
def update(ref,changes=None,value=None,source=None):
 f=F[ref];a=A[ref]
 for k,v in (changes or {}).items():
  if v:a['pins'][k]=v
  else:a['pins'].pop(k,None)
  for pad in f.Pads():
   if pad.GetNumber()==k:
    if v:pad.SetNet(net(v))
    else:pad.SetNetCode(0)
 if value:a['value']=value;f.SetValue(value)
 if source:a['source']=source
removed=[]
def rem(ref):
 f=F.pop(ref);removed.append(f);B.Remove(f);P.remove(A.pop(ref))
def rect(f):
 b=f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox()
 if b.GetWidth()<=0:b=f.GetBoundingBox(False,False)
 return tuple(p.ToMM(v)for v in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom()))
def ov(a,b,gap=.2):return not(a[2]+gap<=b[0]or a[0]-gap>=b[2]or a[1]-gap>=b[3]or a[3]+gap<=b[1])
def inside(a):
 x1,y1,x2,y2=a;x1+=ox;x2+=ox;y1+=oy;y2+=oy
 return x1>=35.45 and y1>=80.45 and x2<=141.05 and y2<=147.55 and (y2<=139.55 or x1>=105.45)
# Existing board original geometry and power stages retained. Obsolete dual-path inverter and connector removed only in alternative.
for r in ('U314','C1314','TP334','R335','U301','U311','C311','R349','R350','R351','R352','R353','R354','R355','R321'):rem(r)
# Physical release remains deliberately OPEN: TP333 is verifier/commissioning input, no cable or jumper.
update('JP301',{'1':'PP3_PANEL_PROOF_PENDING','2':'PP3_COMMISSION_RELEASE'},'OPEN DNP single-path physical commissioning release')
update('TP333',{'1':'PP3_PANEL_PROOF_PENDING'});update('R370',{'1':'PP3_PANEL_PROOF_PENDING'});update('R333',{'1':'PP3_COMMISSION_RELEASE'})
update('U101',{'43':'PP3_PROFILE_ARM_PENDING','44':'PP1_DISABLED_READBACK_PENDING'});update('TP332',{'1':'PP3_PROFILE_ARM_PENDING'});update('R332',{'1':'PP3_PROFILE_ARM_PENDING'});update('R373',{'1':'PP1_DISABLED_READBACK_PENDING'})
update('U324',{'1':'PP3_COMMISSION_RELEASE','2':'PP1_DISABLED_READBACK_PENDING','4':'PP3_CONFIG_PHYSICAL_READY'})
# Reverse arm starts converter at initial 5V before port gate command; user/fault/hold protection remains upstream.
update('U307',{'1':'SOURCE_ALLOWED','3':'PP3_PROFILE_ARM_PENDING','6':'PP3_CONFIG_PHYSICAL_READY'})
update('U308',{'1':'REVERSE_ARM','2':'BQ_BROAD_READY','4':'PP3_POWER_VALID'})
update('U309',{'1':'BQ_BROAD_READY','6':'BQ_BROAD_READY'},'TPS3700DDCR 4.6–49.64V broad converter monitor')
update('R340',value='105k 0.1% BQ broad UV');update('R345',{'2':'BQ_BROAD_READY'})
# Dedicated startup 5V window on existing TPS3700 footprint.
update('U310',{'3':'BQ_START_UV_SENSE','4':'BQ_START_OV_SENSE','1':'BQ_START_5V_READY','6':'BQ_START_5V_READY'},'TPS3700DDCR 4.76–5.24V startup only')
update('R348',{'2':'BQ_START_5V_READY'})
update('R346',{'2':'PORT_SAFE0_DIV'},'191k 0.1% port vSafe0 divider');update('R347',{'1':'PORT_SAFE0_DIV'})
# Independent safe0 and delayed, live start prerequisites. No direct gate drive from RC.
update('U312',{'1':'BOTH_GATES_LOW_PENDING','2':'PORT_SAFE0_RAW','4':'START_SAFE_RAW'});update('U313',{'2':'START_SAFE_RC','4':'START_SAFE_DELAY'});update('U320',{'1':'START_SAFE_RAW','2':'START_SAFE_DELAY','4':'START_SAFE_LIVE'})
for r,k,v in [('R360','1','START_SAFE_RAW'),('R360','2','START_SAFE_RC'),('C360','1','START_SAFE_RC'),('R362','1','START_SAFE_RC'),('R362','2','START_SAFE_RC_D'),('D360','1','START_SAFE_RAW'),('D360','2','START_SAFE_RC_D')]:update(r,{k:v})
update('U315',{'1':'PP3_POWER_VALID','3':'GATE_PP_EN_BUFFERED','4':'RUN_PERMIT','6':'PP3_CONFIG_PHYSICAL_READY'})
update('U317',{'1':'START_SAFE_LIVE','2':'BQ_START_5V_READY','4':'START_PREPARED'})
update('U318',{'2':'RUN_PERMIT_RC','4':'RUN_DELAY_READY'})
for r,k,v in [('R361','1','RUN_PERMIT'),('R361','2','RUN_PERMIT_RC'),('C361','1','RUN_PERMIT_RC'),('R363','1','RUN_PERMIT_RC'),('R363','2','RUN_PERMIT_RC_D'),('D361','1','RUN_PERMIT'),('D361','2','RUN_PERMIT_RC_D')]:update(r,{k:v})
update('U321',{'1':'START_PREPARED','2':'RUN_DELAY_READY','4':'ATTACH_CLOCK'})
update('U316',{'2':'BOTH_GATES_LOW_PENDING','4':'HV_GATE_NOT_CONFIRMED'})
# Fault or loss of RUN_PERMIT directly removes power. Discharge inhibit persists while gate is not low.
update('U319',{'1':'ATTACH_LATCHED','2':'HV_GATE_NOT_CONFIRMED','4':'ACTIVE_PATH'})
update('U303',{'1':'DISCH_OFF_PERMIT','2':'RUN_PERMIT'},'SN74LVC1G08DBVR final live permission')
# Free placement uses conservative geometry from prior central A3 and same-side courtyards.
occ={r:rect(f)for r,f in F.items() if not f.IsFlipped()}
io=p.PCB_IO_KICAD_SEXPR()
def add(ref,val,lib,gx,gy,w,d,h,pins,source,ang=0):
 l,n=lib.split(':');f=io.FootprintLoad(str(R/'DOCK_PP3.pretty')if l=='DOCK_PP3'else '/usr/share/kicad/footprints/'+l+'.pretty',n);assert f,lib
 if not hasattr(f,'SetFPID'):f=p.Cast_to_FOOTPRINT(f)
 f.SetFPID(p.LIB_ID(l,n));f.SetReference(ref);f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);f.SetOrientationDegrees(ang);f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
 f.SetPosition(V(0,0));q=rect(f)
 def fit(x,y):
  k=tuple(v+(x-ox if i%2==0 else y-oy)for i,v in enumerate(q))
  return inside(k) and all(not ov(k,v)for v in occ.values())
 candidates=sorted(((x-gx)**2+(y-gy)**2,x,y)for x in [ox+i*.5 for i in range(1,215)]for y in [oy+i*.5 for i in range(1,137)])
 pos=next(((x,y)for _,x,y in candidates if fit(x,y)),None);assert pos,ref
 gx,gy=pos;f.SetPosition(V(gx-ox,gy-oy));occ[ref]=rect(f)
 for pad in f.Pads():
  if pad.GetNumber()in pins:pad.SetNet(net(pins[pad.GetNumber()]))
 a=dict(ref=ref,value=val,footprint=lib,x=gx-ox,y=gy-oy,gx=gx,gy=gy,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=pins,source=source,source_group='PP3_A4')
 P.append(a);A[ref]=a;F[ref]=f
rs='https://www.yageogroup.com/content/Resource%20Library/Product%20Spec/YAGEO/PYu-RT_1-to-0.01_RoHS_L_15.pdf'
def addR(ref,value,x,y,a,b,large=False):
 add(ref,value,'Resistor_SMD:R_1206_3216Metric'if large else'Resistor_SMD:R_0603_1608Metric',x,y,3.2 if large else 1.6,1.6 if large else .8,.75,{'1':a,'2':b},rs)
def addC(ref,x,y,n='PD_HOLD_3V3'):
 add(ref,'100nF 25V X7R','Capacitor_SMD:C_0603_1608Metric',x,y,1.6,.8,.9,{'1':n,'2':'GND'},'https://www.murata.com/en-us/products/capacitor/mlcc')
def and2(ref,x,y,a,b,out):
 add(ref,'SN74LVC1G08DBVR','Package_TO_SOT_SMD:SOT-23-5',x,y,2.9,2.8,1.1,{'1':a,'2':b,'3':'GND','4':out,'5':'PD_HOLD_3V3'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf');addC('C'+str(1000+int(ref[1:])),x,y+2.7)
def cmp(ref,x,y,a,b,out):
 add(ref,'TLV1701DBVR 36V open-drain independent monitor','Package_TO_SOT_SMD:SOT-23-5',x,y,2.9,2.8,1.1,{'1':a,'2':'GND','3':b,'4':out,'5':'HOLD_12V'},'https://www.ti.com/lit/ds/symlink/tlv1701.pdf');addC('C'+str(1000+int(ref[1:])),x,y+2.7,'HOLD_12V')
# TI LM74800 independent common-source gates, Fig 10-25. Separate high-side monitor
# remains unqualified: its min 39uA source current precludes A3's 191k divider.
ti='https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf'
add('U301','LM74800QDRRRQ1 independent common-source gates','DOCK_PP3:TI_DRR0012E',121,129,3.1,3.1,.8,{'1':'GATE_DGATE','2':'GATE_COMMON_SOURCE','3':'GATE_VS_OR','4':'GATE_VS_OR','5':'GATE_OV_BROAD','6':'GATE_DRV_EN','7':'GND','8':'GATE_HGATE','9':'GATE_COMMON_SOURCE','10':'GATE_VS_OR','11':'GATE_VCAP','12':'GATE_PORT_VBUS_ISOLATED'},ti)
update('R305',{'1':'GATE_HGATE'});update('R306',{'1':'GATE_DGATE'});update('R307',{'1':'GATE_CONVERTER_VBUS_ISOLATED'},'100k 0.1% upstream OV cut-off');update('R308',value='2.26k 0.1% OV divider')
update('C301',value='220nF 50V X7R CAP-VS (bias-qualified target >=100nF)')
add('D303','1N4148W-7-F 100V source-to-VS OR diode','Diode_SMD:D_SOD-123',124,132,3.7,1.8,1.35,{'1':'GATE_VS_OR','2':'GATE_COMMON_SOURCE'},'https://www.diodes.com/assets/Datasheets/1N4148W.pdf')
add('C399','1uF 100V X7R CVS candidate effective capacity pending','Capacitor_SMD:C_1206_3216Metric',119,131,3.2,1.6,1.8,{'1':'GATE_VS_OR','2':'GND'},'https://www.murata.com/en-us/products/capacitor/mlcc')
for ref,x,y,n in [('R393',128,112,'BOTH_GATES_LOW_PENDING'),('R394',130,113,'HGATE_ACTIVE_PENDING')]:addR(ref,'100k 1% open-monitor fail-low',x,y,n,'GND')
# Independent vSafe0 voltage window: 191k/10k attenuator and positive reference ~25mV,
# gate/discharge monitor uses same reference but separate physical divider and comparator.
cmp('U326',132,110,'SAFE0_REF','PORT_SAFE0_DIV','PORT_SAFE0_RAW')
for ref,v,x,y,a,b,large in [('R380','1.30M 0.1%',131,111,'PD_HOLD_3V3','SAFE0_REF',True),('R381','10k 0.1%',135,111,'SAFE0_REF','GND',False),('R382','10k pull-up',136,111,'PD_HOLD_3V3','PORT_SAFE0_RAW',False),('R383','109k 0.1%',104,105,'GATE_CONVERTER_VBUS_ISOLATED','BQ_START_UV_SENSE',True),('R384','10k 0.1%',105,109,'BQ_START_UV_SENSE','GND',False),('R385','121k 0.1%',105,112,'GATE_CONVERTER_VBUS_ISOLATED','BQ_START_OV_SENSE',True),('R386','10k 0.1%',105,115,'BQ_START_OV_SENSE','GND',False),('R387','191k 0.1%',126,142,'GATE_DISCH_GATE','DISCH_GATE_DIV',True),('R388','10k 0.1%',128,142,'DISCH_GATE_DIV','GND',False),('R389','10k pull-up',130,141,'PD_HOLD_3V3','DISCH_GATE_LOW_OK',False)]:addR(ref,v,x,y,a,b,large)
add('U327','SN74LVC1G74DCTR positive-edge attach latch; asynchronous permit clear','DOCK_PP3:TI_DCT0008A',119,91,4.25,3.1,1.3,{'1':'ATTACH_CLOCK','2':'PD_HOLD_3V3','4':'GND','5':'ATTACH_LATCHED','6':'RUN_PERMIT','7':'PD_HOLD_3V3','8':'PD_HOLD_3V3'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf')
addC('C1327',119,94)
cmp('U328',126,145,'SAFE0_REF','DISCH_GATE_DIV','DISCH_GATE_LOW_OK')
# Require port low until actual HV gate begins switching; once gate is above off monitor, permit remains
# subject to live RUN. Any safety gap from comparator tolerance is explicitly unqualified.
add('U330','SN74LVC1G32DBVR preconnect port-safe or observed gate active','Package_TO_SOT_SMD:SOT-23-5',131,113,2.9,2.8,1.1,{'1':'PORT_SAFE0_RAW','2':'HGATE_ACTIVE_PENDING','3':'GND','4':'START_OR_GATE_LIVE','5':'PD_HOLD_3V3'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf');addC('C1330',131,116)
add('U331','SN74LVC1G11DCKR latch/discharge/port tri-permit','Package_TO_SOT_SMD:SOT-363_SC-70-6',124,138,2.1,2.1,1.1,{'1':'ATTACH_LATCHED','2':'GND','3':'DISCH_GATE_LOW_OK','4':'DISCH_OFF_PERMIT','5':'PD_HOLD_3V3','6':'START_OR_GATE_LIVE'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf');addC('C1331',124,140)
# Fail-low gates at actual output/power switching boundary.
for r,x,y,n in [('R390',118,93,'RUN_PERMIT'),('R391',118,95,'ATTACH_LATCHED'),('R392',128,139,'DISCH_OFF_PERMIT')]:addR(r,'100k 1% fail-low',x,y,n,'GND')
# Update part source metadata, remove only now-unused net definitions. Native original remains untouched.
used={a.GetNetname()for f in B.GetFootprints()for a in f.Pads()if a.GetNetname()}
for name,n in list(N.items()):
 if name and name not in used:B.Remove(n)
assert len(B.GetTracks())==0 and len(B.Zones())==0
p.SaveBoard(str(R/'DOCK-CENTRAL-PP3-A4.kicad_pcb'),B)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n');(R/'outline.json').write_text(json.dumps(O,indent=2)+'\n')
print('parts',len(P),'nets',len(used),'new',sum(a['source_group']=='PP3_A4'for a in P))
