#!/usr/bin/python3
"""Consolidate prior verified native DNP block layouts into new stepped PCB placement studies."""
import pcbnew as p,json,pathlib,re,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent
from outline_geometry import rounded,RADIUS
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
# global assembly x,y coordinates; 1.6mm board z=12, exact old block positions where possible.
groups={
 'CTRL':('control-pcb','parts.json','DOCK-CTRL-A1',100,35,80),
 'SPR':('spr5-study','parts.json','DOCK-SPR5-A1',200,105.5,80),
 'GATE':('spr5-study/vbus-gate','parts.json','DOCK-VBUS-GATE-A1',300,105.5,120),
 'AUX3':('pd-source-study','aux-parts.json','DOCK-AUX-3V3-A1',400,35,143),
 'AUX48':('aux48-study','parts.json','DOCK-AUX-48-12-A1',500,61,149),
 'HOLD':('spr5-study/pd-hold','parts.json','DOCK-PD-HOLD-A1',600,35,162),
 'REV':('pd-source-a2/guard','parts.json','DOCK-PD-GUARD-A1',700,101,149),
 'EFUSE':('spr5-study/pp5v-guard','parts.json','DOCK-PP5V-GUARD-A1',800,68,178)}
# fix reverse name according to checked actual files.
if not (D/groups['REV'][0]/(groups['REV'][2]+'.kicad_pcb')).exists():
 g=list(groups['REV']);g[2]=next((D/g[0]).glob('*.kicad_pcb')).stem;groups['REV']=tuple(g)
specs={
'central':('DOCK-CENTRAL-A2',35,80,[(35,80),(141.5,80),(141.5,148),(105,148),(105,140),(35,140)],['CTRL','SPR','GATE']),
'auxiliary':('DOCK-AUX-INTEGRATED-A2',35,143,[(35,143),(59.5,143),(59.5,149),(129,149),(129,195),(48,195),(48,190),(35,190)],['AUX3','AUX48','HOLD','REV','EFUSE'])}
contracts={'GND':'GND','3V3':'CTRL_3V3','AUX_12V':'AUX_12V','AUX_12V_IN':'AUX_12V','HOLD_12V':'HOLD_12V','HOLD_12V_PENDING':'HOLD_12V','PD_HOLD_3V3':'PD_HOLD_3V3','PD_HOLD_3V3_PENDING':'PD_HOLD_3V3','SOURCE_ALLOWED':'SOURCE_ALLOWED','SOURCE_ALLOWED_PENDING':'SOURCE_ALLOWED','5V_RAW':'5V_RAW','PP5V_PROTECTED':'PP5V_PROTECTED','SOURCE_ENABLE_PENDING':'SOURCE_ENABLE'}
def netname(group,n):return contracts.get(n,group+'_'+n)
def cleanref(ref,num):
 m=re.fullmatch(r'([A-Z]+)([0-9]+)',ref);assert m,ref
 return m[1]+str(int(m[2])+num)
def bygrp():
 for key,(name,ox,oy,poly,gs) in specs.items():
  out=R/key;B=p.BOARD();B.SetCopperLayerCount(6);B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6));N={};P=[]
  def NN(n):
   if n not in N:
    k=p.NETINFO_ITEM(B,n);B.Add(k);N[n]=k
   return N[n]
  def line(a,b):
   g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_SEGMENT);g.SetStart(V(a[0]-ox,a[1]-oy));g.SetEnd(V(b[0]-ox,b[1]-oy));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)
  corners=rounded(poly)
  for i,(a,m,b) in enumerate(corners):
   g=p.PCB_SHAPE();g.SetShape(p.SHAPE_T_ARC);g.SetArcGeometry(V(a[0]-ox,a[1]-oy),V(m[0]-ox,m[1]-oy),V(b[0]-ox,b[1]-oy));g.SetWidth(p.FromMM(.05));g.SetLayer(p.Edge_Cuts);B.Add(g)
   line(b,corners[(i+1)%len(corners)][0])
  def fp(a,folder,group,ref,names,gx,gy,ang):
   lib=a['footprint'];l,m=lib.split(':');path=(folder/(l+'.pretty')) if (folder/(l+'.pretty')).exists() else (D/'pd-source-study'/(l+'.pretty')) if (D/'pd-source-study'/(l+'.pretty')).exists() else pathlib.Path('/usr/share/kicad/footprints')/(l+'.pretty')
   f=p.FootprintLoad(str(path),m);assert f is not None,(l,m,path)
   f.SetFPID(p.LIB_ID(l,m));f.SetReference(ref);f.SetValue(a['value']);f.SetPosition(V(gx-ox,gy-oy));f.SetOrientationDegrees(ang);f.SetAttributes(f.GetAttributes()|p.FP_DNP)
   f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
   for pp in f.Pads():
    if pp.GetNumber() in names:pp.SetNet(NN(names[pp.GetNumber()]))
   assert set(names)<=set(pp.GetNumber() for pp in f.Pads()),(ref,names)
   bb=f.GetBoundingBox(False,False);w=p.ToMM(bb.GetWidth());d=p.ToMM(bb.GetHeight())
   if 'w'in a:
    w,d=a['w'],a['d']
    if ang%180==90:w,d=d,w
   h=a.get('h',a.get('height',0))
   P.append(dict(ref=ref,value=a['value'],footprint=lib,x=gx-ox,y=gy-oy,gx=gx,gy=gy,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=names,source=a.get('source',''),source_group=group,source_ref=a.get('ref','')))
  for group in gs:
   folder,part,name0,num,xx,yy=groups[group];folder=D/folder;parts=json.loads((folder/part).read_text())
   for a in parts:
    ref=a['ref'];gx,gy=xx+a['x'],yy+a['y'];ang=a['angle'];names={k:netname(group,v)for k,v in a['pins'].items()}
    if group=='HOLD' and ref in ('C1','C2'): # replaced by 6 verified same-family larger capacitors
     continue
    if group=='HOLD' and ref=='R1':
     a=a|{'value':'CRM2512-FX-33R0ELF 33R 2W charge pulse candidate','source':'https://www.bourns.com/docs/product-datasheets/crm.pdf'}
    if group=='HOLD' and ref in ('TP4','TP5','TP6'):
     gx,gy={'TP4':(64.5,181),'TP5':(64.5,185),'TP6':(61,172)}[ref]
    if group=='GATE' and ref in ('R1','R2','R3','R4'):
     a=a|{'value':'CRM2512-FX-1500ELF 150R 2W pulse candidate','source':'https://www.bourns.com/docs/product-datasheets/crm.pdf'}
    if group=='GATE' and ref=='R11':
     a=a|{'value':'22k default source nonpermit'}
    if group=='GATE' and ref=='U2':
     a=a|{'value':'SN74LVC1G11DCKR triple hardware enable','footprint':'Package_TO_SOT_SMD:SOT-363_SC-70-6','w':2.1,'d':2.1,'h':1.1,'source':'https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf'}
     names={'1':'SOURCE_ENABLE','2':'GND','3':'GATE_OV_UV_OK','4':'SOURCE_ALLOWED','5':'PD_HOLD_3V3','6':'HOLD_READY'}
    fp(a,folder,group,cleanref(ref,num),names,gx,gy,ang)
  def add(ref,val,lib,gx,gy,w,d,h,pins,src,ang=0):
   fp(dict(ref=ref,value=val,footprint=lib,w=w,d=d,h=h,source=src),D,'NEW',ref,pins,gx,gy,ang)
  if key=='central':
   t='https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf'
   add('U305','SN74LVC1G11DCKR host/watchdog/power permission','Package_TO_SOT_SMD:SOT-363_SC-70-6',137.5,91,2.1,2.1,1.1,{'1':'CTRL_PD_REQ','2':'GND','3':'CTRL_WD_OK','4':'SOURCE_ENABLE','5':'CTRL_3V3','6':'CTRL_POWER_OK'},t)
   add('C307','100nF 25V','Capacitor_SMD:C_0603_1608Metric',137.5,94.5,1.6,.8,.85,{'1':'CTRL_3V3','2':'GND'},t)
   add('R322','33k default HOLD_READY low','Resistor_SMD:R_0603_1608Metric',137.5,98,1.6,.8,.65,{'1':'HOLD_READY','2':'GND'},t)
   add('TP310','HOLD_READY interface land','TestPoint:TestPoint_Pad_D1.0mm',137.5,102,1,1,0,{'1':'HOLD_READY'},'')
  else:
   t='https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFT1E102UP'
   for i,(gx,gy) in enumerate([(41.5,182),(54.5,182),(103,173),(117,173),(103,187),(117,187)],1):
    add('C'+str(610+i),'EEEFT1E102UP 1000uF 25V','Capacitor_SMD:CP_Elec_10x10.5',gx,gy,10.5,10.5,10.5,{'1':'HOLD_12V','2':'GND'},t,90)
   t='https://www.ti.com/lit/ds/symlink/tps3700.pdf'
   for i,(gx,gy,n,top) in enumerate([(125.5,168,'HOLD_12V','263k'),(125.5,181,'AUX_12V','240k')],1):
    add('U'+str(610+i),'TPS3700DDCR independent undervoltage','Package_TO_SOT_SMD:SOT-23-6',gx,gy,2.9,2.8,1.1,{'1':'HOLD_READY','2':'GND','3':'HOLD_READY_SENSE'+str(i),'4':'GND','5':'PD_HOLD_3V3'},t)
    add('R'+str(610+2*i),top+' 0.1%','Resistor_SMD:R_0603_1608Metric',gx,gy+3.7,1.6,.8,.65,{'1':n,'2':'HOLD_READY_SENSE'+str(i)},t)
    add('R'+str(611+2*i),'10k 0.1%','Resistor_SMD:R_0603_1608Metric',gx,gy+6.2,1.6,.8,.65,{'1':'HOLD_READY_SENSE'+str(i),'2':'GND'},t)
    add('C'+str(620+i),'100nF 25V','Capacitor_SMD:C_0603_1608Metric',gx,gy+8.7,1.6,.8,.85,{'1':'PD_HOLD_3V3','2':'GND'},t)
   add('R616','10k held pullup','Resistor_SMD:R_0603_1608Metric',62,175.5,1.6,.8,.65,{'1':'PD_HOLD_3V3','2':'HOLD_READY'},t)
   add('TP610','HOLD_READY interface land','TestPoint:TestPoint_Pad_D1.0mm',63,190,1,1,0,{'1':'HOLD_READY'},'')
  p.SaveBoard(str(out/(name+'.kicad_pcb')),B);(out/'parts.json').write_text(json.dumps(P,indent=2)+'\n');(out/'outline.json').write_text(json.dumps(dict(origin=[ox,oy,12],polygon=poly,fillet_radius_mm=RADIUS,rounded_arcs=rounded(poly),prior_groups=gs),indent=2)+'\n')
if __name__=='__main__':bygrp()
