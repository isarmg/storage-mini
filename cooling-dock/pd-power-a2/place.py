#!/usr/bin/python3
"""BQ25756 source-only reverse converter A2 study; real reference circuits, no routing."""
import pathlib,pcbnew as p,json,sys
R=pathlib.Path(__file__).resolve().parent;B=p.BOARD();B.SetCopperLayerCount(6);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));parts=[];N={};OVERRIDES=json.loads((R/'placement-overrides.json').read_text()) if (R/'placement-overrides.json').exists() and '--base' not in sys.argv else {}
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
t='https://www.ti.com/lit/ds/symlink/bq25756.pdf'
sch='https://www.ti.com/lit/pdf/tidmdd3#page=4';bom='https://www.ti.com/lit/pdf/TIDMDE0'
def f(ref,val,lib,x,y,w,d,h,m,source='',ang=0,origin_offset=(0,0)):
 if ref in OVERRIDES:x,y=OVERRIDES[ref]
 a,b=lib.split(':');path=R/'DOCK_PD.pretty' if a=='DOCK_PD' else pathlib.Path('/usr/share/kicad/footprints')/(a+'.pretty')
 g=p.FootprintLoad(str(path),b);assert g is not None,lib
 g.SetFPID(p.LIB_ID(a,b));g.SetReference(ref);g.SetValue(val);g.Reference().SetVisible(False);g.Value().SetVisible(False);g.SetPosition(V(x,y));g.SetOrientationDegrees(ang);g.SetAttributes(g.GetAttributes()|p.FP_DNP);B.Add(g)
 for q in g.Pads():
  if q.GetNumber() not in m:continue
  n=m[q.GetNumber()]
  if n not in N:N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
  q.SetNet(N[n])
 assert set(m)<=set(q.GetNumber()for q in g.Pads()),(ref,m)
 parts.append(dict(ref=ref,value=val,footprint=lib,x=x,y=y,w=w,d=d,h=h,height=h,angle=ang,pins=m,dnp=True,source=source,origin_offset=origin_offset))
def line(a,b):
 g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(*a));g.SetEnd(V(*b));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)
for a,b in [((0,0),(75,0)),((75,0),(75,55)),((75,55),(0,55)),((0,55),(0,0))]:line(a,b)
for i,(x,y)in enumerate([(3,3),(72,3),(3,52),(72,52)],1):f('H'+str(i),'M2 mounting hole pending support','MountingHole:MountingHole_2.2mm_M2',x,y,2.2,2.2,0,{})
m={'1':'SCL','2':'SDA','3':'INT_N','4':'STAT1','5':'STAT2','6':'PG_N','7':'CE_DISABLE','8':'TS','9':'ICHG','10':'ILIM_HIZ','11':'FBG','12':'FB','13':'SRN','14':'SRP','17':'PGND','18':'SW2','19':'HIDRV2','20':'BTST2','21':'LODRV2','22':'PGND','23':'DRV_SUP','24':'REGN','25':'LODRV1','26':'BTST1','27':'HIDRV1','28':'SW1','29':'ACN','30':'ACP','32':'PPHV_ISOLATED','33':'PPHV_ISOLATED','34':'ACUV','35':'ACOV','36':'FSW_SYNC','37':'PGND'}
f('U1','BQ25756RRVR Rev A pin17 PGND (lot verify)','DOCK_PD:TI_RRV0036A',37.5,12,5.1,6.1,1,m,t)
f('L1','CMLB135T-100MS 10uH','DOCK_PD:Cyntec_CMLB135T',37.5,27.5,13.8,12.8,5,{'1':'SW1','2':'SW2'},'https://www.cyntec.com/upfile/products/download/CMLB135T-000%20%28A7%29.pdf')
for ref,x,y,s,d,g in [('Q1',24,21,'SW1','VSYS','GATE_Q1'),('Q2',24,34,'PGND','SW1','GATE_Q2'),('Q3',51,21,'SW2','P_OUT','GATE_Q3'),('Q4',51,34,'PGND','SW2','GATE_Q4')]:
 f(ref,'SiR880BDP-T1-RE3 80V','DOCK_PD:Vishay_SiR606DP_PowerPAK_SO8',x,y,6.15,5.15,1.2,{'1':s,'2':s,'3':s,'4':g,'5':d},'https://www.vishay.com/docs/63031/sir880bdp.pdf')
# Old high bulk positions retained except C3/C4 shifted to reserve connector access.
for i,(x,y,net)in enumerate([(10,10,'PPHV_ISOLATED'),(24,8,'VSYS'),(46,47,'P_OUT'),(66.5,35,'BAT_48V_GUARDED')],1):
 f('C'+str(i),'PCR1J101MCL1GS 100uF 63V DNP policy','Capacitor_SMD:CP_Elec_10x12.6',x,y,10.3,10.3,12.6,{'1':net,'2':'PGND'},bom)
for i,(x,y,net)in enumerate([(8,27.5,'PPHV_ISOLATED'),(63,10,'P_OUT')],5):
 f('C'+str(i),'EEHZC1J560P 56uF 63V','Capacitor_SMD:CP_Elec_10x10.5',x,y,10,10,10.5,{'1':net,'2':'PGND'},'https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZC1J560P')
def c(i,val,lib,x,y,a,b='PGND',h=None):
 w,d,h0={'0603':(1.6,.8,.85),'0805':(2,1.25,1.3),'1210':(3.2,2.5,2.5),'1206':(3.2,1.6,1.6),'0402':(1,.5,.55)}[lib]
 f('C'+str(i),val,'Capacitor_SMD:C_'+{'0603':'0603_1608Metric','0805':'0805_2012Metric','1210':'1210_3225Metric','1206':'1206_3216Metric','0402':'0402_1005Metric'}[lib],x,y,w,d,h or h0,{'1':a,'2':b},bom)
# Local power caps per actual reference; effective C and ripple must be established.
for i,(x,y,n,val)in enumerate([(17,21,'VSYS','C3225X7R2A106K250AC 10uF 100V'),(17,25,'VSYS','GCJ32DC72A475KE01L 4.7uF 100V'),(17,31,'PPHV_ISOLATED','GCJ32DC72A475KE01L 4.7uF 100V'),(17,35,'PPHV_ISOLATED','GCJ32DC72A475KE01L 4.7uF 100V'),(58,21,'P_OUT','C3225X7R2A106K250AC 10uF 100V'),(58,25,'P_OUT','GCJ32DC72A475KE01L 4.7uF 100V'),(58,31,'BAT_48V_GUARDED','GCJ32DC72A475KE01L 4.7uF 100V'),(58,35,'BAT_48V_GUARDED','GCJ32DC72A475KE01L 4.7uF 100V')],7):c(i,val,'1210',x,y,n)
for i,x,y,a,b,val,lib in [
(15,43.5,8,'BTST1','SW1','06033C104KAT2A 100nF 25V','0603'),(16,43.5,14,'BTST2','SW2','06033C104KAT2A 100nF 25V','0603'),
(17,43.5,10.2,'REGN','PGND','CGA4J1X7R1E475K125AE 4.7uF 25V','0805'),(18,43.5,12.6,'DRV_SUP','PGND','CGA4J1X7R1E475K125AE 4.7uF 25V','0805'),
(19,39,7,'ACP','ACN','C0603C474K4RACTU 470nF 16V','0603'),(20,38,5,'ACP','PGND','HMK107B7104KAHT 100nF 100V','0603'),(21,36,5,'ACN','PGND','HMK107B7104KAHT 100nF 100V','0603'),
(22,37.5,17,'SRP','SRN','C0603C474K4RACTU 470nF 16V','0603'),(23,34,17,'SRP','PGND','HMK107B7104KAHT 100nF 100V','0603'),(24,41,17,'SRN','PGND','HMK107B7104KAHT 100nF 100V','0603'),
(25,34,6,'PPHV_ISOLATED','PGND','08051C105K4Z2A 1uF 100V','0805'),(26,39,4,'PPHV_ISOLATED','PGND','HMK107B7104KAHT 100nF 100V','0603'),
(27,31.5,16,'ACUV','PGND','HMK107B7104KAHT 100nF 100V','0603'),(28,34.5,17,'ACOV','PGND','HMK107B7104KAHT 100nF 100V','0603'),
(29,42,17,'FB_FEED','FB','100pF 100V C0G reference','0603'),(30,19,16,'VSYS','PGND','08051C105K4Z2A 1uF 100V','0805'),(31,55,16,'P_OUT','PGND','08051C105K4Z2A 1uF 100V','0805'),
(32,19,40,'PPHV_ISOLATED','PGND','08051C105K4Z2A 1uF 100V','0805'),(33,55,40,'BAT_48V_GUARDED','PGND','08051C105K4Z2A 1uF 100V','0805'),
(34,27,40,'AUX_12V','PGND','10uF 25V X7R','1206'),(35,27,49,'DRV7_RAW','PGND','10uF 25V X7R','1206'),(36,29,45,'LDO_NR','PGND','10nF 25V','0603'),(37,34,43,'DRV7_RAW','PGND','1uF 25V','0805'),
(38,43,42,'PD_HOLD_3V3','PGND','100nF 25V','0603'),(39,45,45,'PD_HOLD_3V3','PGND','100nF 25V','0603')]:c(i,val,lib,x,y,a,b)
# Two actual 5mΩ shunts; port sense current positive from connector to converter in charge mode.
f('R1','WSL25125L000FEA 5mOhm 1W','Resistor_SMD:R_2512_6332Metric',18.5,28,6.3,3.2,.7,{'1':'PPHV_ISOLATED','2':'VSYS'},bom)
f('R2','WSL25125L000FEA 5mOhm 1W','Resistor_SMD:R_2512_6332Metric',67,26.5,6.3,3.2,.7,{'1':'P_OUT','2':'BAT_48V_GUARDED'},bom)
def r(i,val,x,y,a,b,sz='0603',source=bom,ang=0):
 w,d,h={'0603':(1.6,.8,.65),'0805':(2,1.25,.8),'0402':(1,.5,.55)}[sz]
 f('R'+str(i),val,'Resistor_SMD:R_'+{'0603':'0603_1608Metric','0805':'0805_2012Metric','0402':'0402_1005Metric'}[sz],x,y,w,d,h,{'1':a,'2':b},source,ang)
for i,(x,y,a,b)in enumerate([(30,19,'HIDRV1','GATE_Q1'),(30,37,'LODRV1','GATE_Q2'),(45,19,'HIDRV2','GATE_Q3'),(45,37,'LODRV2','GATE_Q4')],3):r(i,'CRCW06030000Z0EA 0R',x,y,a,b)
for a in [
(7,'CRCW060310R0FKEB 10R',40,5,'PPHV_ISOLATED','ACP'),(8,'CRCW060310R0FKEB 10R',42,5,'VSYS','ACN'),
(9,'CRCW060310R0FKEB 10R',36,18.2,'P_OUT','SRP'),(10,'CRCW060310R0FKEB 10R',39,18.2,'BAT_48V_GUARDED','SRN'),
(11,'CRCW08051M00FKEAC 1M 1%',31.5,11,'PPHV_ISOLATED','ACUV','0805'),(12,'RT0603BRD07383KL 383k 0.1%',31.5,13.5,'ACUV','ACOV'),(13,'RT0603BRD0731K2L 31.2k 0.1%',38.5,6,'ACOV','PGND'),
(14,'RC0603FR-075K23L 5.23k',34,37,'REGN','TS'),(15,'RC0603FR-0730K1L 30.1k',38,37,'TS','PGND'),
(16,'ERJ-PB6B2493V 249k 0.1%',42,37,'BAT_48V_GUARDED','FB','0805'),(17,'7.87k 0.1% target FB50.1V',38,41,'FB','FBG'),(18,'CRCW06031R10JNEA 1.1R',42,41,'BAT_48V_GUARDED','FB_FEED'),
(19,'RC0603FR-07100KL 100k reference fSW',34,17,'FSW_SYNC','PGND','0402'),(20,'RG1608P-822-B-T5 8.2k',36.5,17,'ICHG','PGND','0402'),(21,'RC0603FR-073K6L 3.6k',39,17,'ILIM_HIZ','PGND','0402'),
(22,'10k I2C pullup candidate',34,7.5,'PD_I2C_3V3_PENDING','SCL','0402'),(23,'10k I2C pullup candidate',36,7,'PD_I2C_3V3_PENDING','SDA','0402'),(24,'10k status pullup',38,7,'PD_I2C_3V3_PENDING','INT_N','0402'),
(25,'10k status pullup',40,7,'PD_I2C_3V3_PENDING','STAT1','0402'),(26,'10k status pullup',42,6,'PD_I2C_3V3_PENDING','STAT2','0402'),(27,'10k status pullup',45,17,'PD_I2C_3V3_PENDING','PG_N','0402'),
(28,'22k CE disable pullup',31,21,'CE_OR','CE_DISABLE'),(29,'100k CE defined low only when both supplies absent',33,21,'CE_DISABLE','PGND'),
(30,'CRCW06030000Z0EA 0R bootstrap1',47,11,'BOOT1_D','BTST1'),(31,'CRCW06030000Z0EA 0R bootstrap2',49,11,'BOOT2_D','BTST2'),
(32,'487k 0.1% LDO top',23,45,'DRV7_RAW','LDO_FB'),(33,'100k 0.1% LDO bottom',23,47,'LDO_FB','PGND'),
(34,'1k DRV_SUP fallback discharge',34,47,'DRV_SUP','PGND'),(35,'22k DRV_PERMIT fail-low',37,42,'DRV_PERMIT','PGND'),(36,'22k source allowed fail-low',37,44,'SOURCE_ALLOWED','PGND'),(37,'22k reverse arm fail-low',37,46,'REVERSE_ARM_PENDING','PGND'),
(38,'100k AUX12 bleed candidate',23,41,'AUX_12V','PGND')]:
 if a[0] not in (22,23,38):r(*a)
# Bootstrap external diode exactly reference, cathode to bootstrap node.
for ref,x,y,n in [('D1',47,8,'BOOT1_D'),('D2',49,14,'BOOT2_D')]:
 f(ref,'V1FM10-M3/H 100V 1A','Diode_SMD:D_SMF',x,y,3.7,1.8,1.1,{'1':n,'2':'DRV_SUP'},'https://www.vishay.com/docs/88942/v1fmx.pdf')
# CE hardware pullup OR from held3.3 and REGN; no firmware pull-down.
for ref,x,y,n in [('D3',31,24,'PD_HOLD_3V3'),('D4',31,27,'REGN')]:
 f(ref,'BAT54WS Schottky 30V','Diode_SMD:D_SOD-323',x,y,2.5,1.25,1,{'1':'CE_OR','2':n},'https://www.diodes.com/part/view/BAT54WS')
# External 7V gate rail from AUX12 only, with explicit off/discharge. LDO is not original reference module.
f('U2','TPS7A4901DRBR 7.0V 150mA LDO','DOCK_PD:TI_DRB0008A',27,45,3.1,3.1,1,{'1':'DRV7_RAW','2':'LDO_FB','4':'PGND','5':'AUX_12V','6':'LDO_NR','8':'AUX_12V','9':'PGND'},'https://www.ti.com/lit/ds/symlink/tps7a49.pdf')
f('U3','TPS22810DBVR 18V load switch with QOD','Package_TO_SOT_SMD:SOT-23-6',33,45,2.9,2.8,1.1,{'1':'DRV7_RAW','2':'PGND','3':'DRV_PERMIT','5':'DRV_SUP','6':'DRV_SUP'},'https://www.ti.com/lit/ds/symlink/tps22810.pdf')
f('U4','SN74LVC1G08DBVR hardware gate','Package_TO_SOT_SMD:SOT-23-5',43,45,2.9,2.8,1.1,{'1':'SOURCE_ALLOWED','2':'REVERSE_ARM_PENDING','3':'PGND','4':'DRV_PERMIT','5':'PD_HOLD_3V3'},'https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf')
# Real physical control and NTC harness contracts. J1 8pin for independent PD controller and actual gate arm.
f('J1','JST GH 8pin control interface candidate','Connector_JST:JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal',32,51,12.1,4.5,4.25,{'1':'PGND','2':'PD_HOLD_3V3','3':'PD_I2C_3V3_PENDING','4':'SCL','5':'SDA','6':'INT_N','7':'SOURCE_ALLOWED','8':'REVERSE_ARM_PENDING'},'https://www.jst-mfg.com/product/detail_e.php?series=105')
f('J2','JST GH 2pin external Semitec 103AT-2 NTC','Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal',7.5,37.5,4.6,4.5,4.25,{'1':'TS','2':'PGND'},'https://www.semitec-global.com/products/thermistor_at/')
f('J3','Molex Micro-Fit 43650-0212 port power candidate','Connector_Molex:Molex_Micro-Fit_3.0_43650-0212_1x02-1MP_P3.00mm_Horizontal',16.5,48,9.65,9.9,7.5,{'1':'PPHV_ISOLATED','2':'PGND'},'https://www.molex.com/en-us/products/part-detail/0436500212',180,(0,0))
f('J4','Molex Micro-Fit 43650-0212 protected 48V candidate','Connector_Molex:Molex_Micro-Fit_3.0_43650-0212_1x02-1MP_P3.00mm_Horizontal',61.5,48,9.65,9.9,7.5,{'1':'BAT_48V_GUARDED','2':'PGND'},'https://www.molex.com/en-us/products/part-detail/0436500212',180,(0,0))
f('J5','JST GH 2pin independent AUX12','Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal',52,5.5,4.6,4.5,4.25,{'1':'AUX_12V','2':'PGND'},'https://www.jst-mfg.com/product/detail_e.php?series=105')
for i,(x,y,n)in enumerate([(9,37.8,'PPHV_ISOLATED'),(67,19,'BAT_48V_GUARDED'),(20,44,'PGND'),(49,6,'PGND'),(40,39,'DRV_SUP'),(46,37,'PG_N'),(48,39,'STAT1'),(50,39,'STAT2'),(44,40,'CE_DISABLE')],1):f('TP'+str(i),'Test only','TestPoint:TestPoint_Pad_D1.0mm',x,y,1,1,0,{'1':n})
p.SaveBoard(str(R/'DOCK-PD-POWER-A2.kicad_pcb'),B);(R/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
