"""A31 independent low-noise clock supplies. No upstream power-up permission."""
import copy,math,re
from pathlib import Path
import pcbnew as p
from host12_a26 import xy,pos,pad
from host12_a26_route import Board
import route_host_a26 as rt
H=Path(__file__).resolve().parent
G='GND';V5='CLK5V_BUS';PG='CLK5V_PG';ENABLE='CLK5V_EN_SAFE';PERMIT='CLK5V_PERMIT_LOCAL'
GROUP='CLK_POWER_A31'
VINPUT='CLK5V_FUSED_IN';SW='CLK5V_SW';BOOT='CLK5V_BOOT';FB='CLK5V_FB';RT='CLK5V_RT'
DDA='DDA0008B_HSOIC8';IND='SRP1038AA_33uH';FUSE='LF470_1206'
DSG='DSG0008B_WSON8';LDO='TI TPS7A2133PQWDSGRQ1 3.3V 500mA low noise / DNP'
CAP='Murata GRM188Z71A475ME15D 4.7uF 10V X7R / DNP'
def dsg_lib():
 stock='Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm'
 t=(Path('/usr/share/kicad/footprints/Package_SON.pretty')/(stock+'.kicad_mod')).read_text()
 t=t.replace('(footprint "'+stock+'"','(footprint "'+DSG+'"')
 t=re.sub(r'\(descr "[^"]*"\)','(descr "TI DSG0008B exact 0.5x0.25 outer lands, 1.9mm span and 0.9x1.6 EP")',t,count=1)
 def pd(m):
  n=int(m.group(1));q=m.group(0)
  if n==9:return q
  return re.sub(r'\(size [^)]+\)','(size 0.5 0.25)',q,count=1)
 t=re.sub(r'\(pad "(\d+)"[\s\S]*?\n\t\)',pd,t)
 (H/'SM128_TI.pretty'/(DSG+'.kicad_mod')).write_text(t)
def front_end_lib():
 stock='SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm'
 t=(Path('/usr/share/kicad/footprints/Package_SO.pretty')/(stock+'.kicad_mod')).read_text()
 t=t.replace('(footprint "'+stock+'"','(footprint "'+DDA+'"')
 t=re.sub(r'\(descr "[^"]*"\)','(descr "TI DDA0008B 1.55x0.6, 5.4mm span, 2.95x4.9 copper 2.71x3.4 mask")',t,count=1)
 def pd(m):
  n=int(m.group(1));q=m.group(0)
  if n==9:return q
  x=-2.7 if n<=4 else 2.7;y={1:-1.905,2:-.635,3:.635,4:1.905,5:1.905,6:.635,7:-.635,8:-1.905}[n]
  q=re.sub(r'\(at [^)]+\)',f'(at {x:g} {y:g})',q,count=1);q=re.sub(r'\(size [^)]+\)','(size 1.55 0.6)',q,count=1);q=q.replace('(roundrect_rratio 0.25)','(roundrect_rratio 0.0833333)');return q
 t=re.sub(r'\(pad "(\d+)"[\s\S]*?\n\t\)',pd,t)
 (H/'SM128_TI.pretty'/(DDA+'.kicad_mod')).write_text(t)
 # 12.5mm outer span, 5.4mm inside and 3.5mm high, vendor lead-frame land.
 t=f'''(footprint "{IND}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)
 (descr "Bourns SRP1038AA lead frame type land: outer span 12.5, gap 5.4, height 3.5")
 (property "Reference" "REF**" (at 0 -5.6 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness .15))))
 (property "Value" "{IND}" (at 0 5.6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
 (fp_rect (start -5.65 -5.15) (end 5.65 5.15) (stroke (width .1) (type default)) (fill none) (layer "F.Fab"))
 (fp_rect (start -6.55 -5.45) (end 6.55 5.45) (stroke (width .05) (type default)) (fill none) (layer "F.CrtYd"))
 (fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
 (pad "1" smd roundrect (at -4.475 0) (size 3.55 3.5) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio .05))
 (pad "2" smd roundrect (at 4.475 0) (size 3.55 3.5) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio .05))
)'''
 (H/'SM128_Bourns.pretty'/(IND+'.kicad_mod')).write_text(t)
def fuse_lib():
 root=H/'SM128_Littelfuse.pretty';root.mkdir(exist_ok=True)
 t=(Path('/usr/share/kicad/footprints/Fuse.pretty')/'Fuse_1206_3216Metric.kicad_mod').read_text()
 t=t.replace('(footprint "Fuse_1206_3216Metric"','(footprint "'+FUSE+'"')
 t=re.sub(r'\(descr "[^"]*"\)','(descr "Littelfuse 470 exact 3.65 outer, 1.28 gap, pads 1.185x2.05")',t,count=1)
 def pd(m):
  n=int(m.group(1));q=m.group(0);x=-1.2325 if n==1 else 1.2325
  q=re.sub(r'\(at [^)]+\)',f'(at {x:g} 0)',q,count=1);q=re.sub(r'\(size [^)]+\)','(size 1.185 2.05)',q,count=1);return q
 t=re.sub(r'\(pad "(\d+)"[\s\S]*?\n\t\)',pd,t)
 t=t.replace('(start -2.28 -1.13)','(start -2.28 -1.30)').replace('(end 2.28 1.13)','(end 2.28 1.30)')
 (root/(FUSE+'.kicad_mod')).write_text(t)
def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()};meta={i['ref']:i for i in items}
 dsg_lib();front_end_lib();fuse_lib()
 def add(base,ref,val,x,y,rot=0,pattern=None,w=None,d=None,h=None,model_file=None,side=None):
  src=fs[base];rec=copy.deepcopy(meta[base])
  if pattern:
   lib,n=pattern.split('/');root=H if lib.startswith('SM128_') else Path('/usr/share/kicad/footprints')
   f=p.FootprintLoad(str(root/(lib+'.pretty')),n);assert f is not None;f.SetFPID(p.LIB_ID(lib,n));f.Models().clear()
   model=list(src.Models())[0];model.m_Filename=model_file or model.m_Filename;f.Models().append(model)
  else:f=p.Cast_to_FOOTPRINT(src.Duplicate(False))
  for q in f.Pads():q.SetNetCode(0)
  b.Add(f);f.SetReference(ref);f.SetValue(val);f.SetPosition(xy(x,y))
  if side is not None and (f.GetLayer()==p.F_Cu)!=(side=='F'):f.Flip(f.GetPosition(),True)
  f.SetOrientationDegrees(rot)
  f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  f.Reference().SetVisible(False);f.Reference().SetPosition(f.GetPosition())
  fs[ref]=f
  rec.update(ref=ref,value=val,x=x,y=y,rot=rot,side='F' if f.GetLayer()==p.F_Cu else 'B',group=GROUP,pattern=pattern or rec['pattern'],w=w or rec['w'],d=d or rec['d'],h=h or rec['h'],pads=len(list(f.Pads())))
  items.append(rec);meta[ref]=rec
  if ref in ('U57','U58'):
   md=list(f.Models())[0];md.m_Scale.x=2.1/3.1;md.m_Scale.y=2.1/3.1;md.m_Scale.z=.8/1.45;f.Models().clear();f.Models().append(md)
  if ref=='L17':
   md=list(f.Models())[0];md.m_Scale.x=11.3/14;md.m_Scale.y=10.3/14;md.m_Scale.z=4.0/3.5;f.Models().clear();f.Models().append(md)
  return f
 def pp(r,n):return pos(pad(fs[r],str(n)).GetPosition())
 def wire(n,pts,width=.2,layer=p.F_Cu):B.path(n,pts,width,layer)
 def via(n,q,w=.6,dr=.3):
  B.via(n,q,w,dr)
  v=next(z for z in b.GetTracks() if isinstance(z,p.PCB_VIA) and z.GetPosition()==xy(*q) and z.GetNetname()==n)
  v.SetFrontTentingMode(p.TENTING_MODE_TENTED);v.SetBackTentingMode(p.TENTING_MODE_TENTED);return v
 def conn(n,a,c,w=.2,layer=p.In7_Cu,extra=4):rt.connect(B,n,a,c,w,layer,extra)
 def esc(ref,k,n,direction,delta=1.25,w=.2):
  a=pp(ref,k);q=(round(a[0]+direction[0]*delta,6),round(a[1]+direction[1]*delta,6));wire(n,[a,q],w);via(n,q);return q
 def gd(ref,k,q):
  wire(G,[pp(ref,k),q],.25);via(G,q)
 vs={}
 for i,(r,x,rot,sgn,loc,anchor) in enumerate([('U57',-17.,0,-1,'CLK_A_3V3_LOCAL',(-24.55,-46.0)),('U58',17.,180,1,'CLK_B_3V3_LOCAL',(22.84,-44.2))]):
  add('U48',r,LDO,x,-42,rot,'SM128_TI/'+DSG,2.1,2.1,.8,side='B')
  # Non-C DSG0008B manufacturer pins; 3/6 NC are grounded as recommended.
  B.assign(fs[r],{'1':loc,'2':loc,'3':G,'4':G,'5':PG,'6':G,'7':V5,'8':V5,'9':G})
  for dy in (-.45,.45):
   v=via(G,(x,-42+dy),.55,.3);v.SetFillingMode(p.FILLING_MODE_FILLED);v.SetCappingMode(p.CAPPING_MODE_CAPPED)
  for k in (3,4,6):
   u=pp(r,k);wire(G,[u,(x,u[1])],.20,p.B_Cu)
  def pair(k1,k2,n,sd):
   a,b0=pp(r,k1),pp(r,k2);q=(round(x+sd*2.1,6),round((a[1]+b0[1])/2,6))
   wire(n,[a,q],.20,p.B_Cu);wire(n,[b0,q],.20,p.B_Cu);via(n,q)
   return q
  a=pair(7,8,V5,-sgn);o=pair(1,2,loc,sgn)
  u=pp(r,5);e=(round(x-sgn*2.1,6),u[1]);wire(PG,[u,e],.20,p.B_Cu);via(PG,e)
  cin=f'C{550+i*2}';cout=f'C{551+i*2}'
  y=-39.6 if i==0 else -44.4
  add('C215',cin,CAP,x-sgn*4.7,y,0 if sgn<0 else 180,h=.95,side='B')
  add('C215',cout,CAP,(x+sgn*4.7) if i==0 else 20.8,y if i==0 else -45.6,180 if sgn<0 else 0,h=.95,side='B')
  B.assign(fs[cin],{'1':V5,'2':G});B.assign(fs[cout],{'1':loc,'2':G})
  for cap,n,src in [(cin,V5,a),(cout,loc,o)]:
   # Direct local back copper from regulator to capacitor, not extra via loop.
   conn(n,src,pp(cap,1),.25,p.B_Cu,3)
  conn(loc,o,anchor,.3,p.In2_Cu,5)
  vs[r]=(a,e)
 conn(V5,vs['U57'][0],vs['U58'][0],.5,p.In7_Cu,4)
 conn(PG,vs['U57'][1],vs['U58'][1],.2,p.In3_Cu,4)
 # 5V independent front end. High components on F, short switching loop.
 add('U48','U59','TI LMR38010FDDAR 80V 1A FPWM / 5V 400kHz / DNP',25,27,180,'SM128_TI/'+DDA,6.95,5.0,1.7,model_file='${KIPRJMOD}/models/ic_6.2_5_1.75.wrl')
 add('L5','L17','Bourns SRP1038AA-330M 33uH 75V / DNP',13.35,31.5,0,'SM128_Bourns/'+IND,12.5,10.3,4.0)
 B.assign(fs['U59'],{'1':G,'2':ENABLE,'3':VINPUT,'4':RT,'5':FB,'6':PG,'7':BOOT,'8':SW,'9':G})
 B.assign(fs['L17'],{'1':V5,'2':SW})
 # Input series fuse branches from existing BUCK12_VIN off-pad via. The system
 # source remains physically unpowered and upstream precharge/authorization absent.
 add('C90','F2','Littelfuse 470001 1A 125VDC / branch fuse DNP',53.2,8.6,180,'SM128_Littelfuse/'+FUSE,3.35,1.6,1.2)
 B.assign(fs['F2'],{'1':'BUCK12_VIN','2':VINPUT})
 # Input high-frequency 100nF 100V ceramic across VIN/GND locally.
 add('C215','C554','Murata GCJ188R72A104KA01D 100nF 100V X7R / DNP',29.6,27.635,90)
 B.assign(fs['C554'],{'1':G,'2':VINPUT})
 add('C205','C555','TDK CGA2B3X7R1H104K050BB 100nF 50V X7R bootstrap / DNP',20.65,28.27,90,w=.5,d=1.0,h=.55)
 B.assign(fs['C555'],{'1':SW,'2':BOOT})
 for j,y in enumerate((32.5,35.4)):
  ref=f'C{556+j}';add('C90',ref,'TDK CGA5L1X7R2A475K160AC 4.7uF 100V X7R / DNP',24.0,y,180,h=1.9)
  B.assign(fs[ref],{'1':VINPUT,'2':G})
 # 66uF nominal output reservoir near cold inductor terminal.
 for j,(x,y) in enumerate(((5.0,21.7),(10.0,21.7),(10.0,24.3))):
  ref=f'C{558+j}';add('C90',ref,'Murata GRM31CC71E226ME15L 22uF 25V X7S / DNP',x,y,0,h=2.0)
  B.assign(fs[ref],{'1':G,'2':V5})
 # Compact backside feedback, timing and enable components. All nets explicitly assigned.
 for r,val,x,y,mp in [
   ('R540','100k 0.1% / FB top / DNP',23.3,22.7,{'1':V5,'2':FB}),
   ('R541','24.9k 0.1% / FB bottom / DNP',25.3,22.7,{'1':FB,'2':G}),
   ('R542','64.9k 1% / RT 400kHz / DNP',27.4,23.3,{'1':RT,'2':G}),
   ('R543','100k 1% / default disabled / DNP',27.0,27.5,{'1':ENABLE,'2':G}),
   ('R544','10k 1% / isolated authorized enable input / DNP',27.0,29.5,{'1':ENABLE,'2':PERMIT}),
   ('R545','47k 1% / PG pullup from 5V / DNP',17.5,24.0,{'1':V5,'2':PG}),
   ('R546','100k 1% / PG defined low / DNP',15.6,24.0,{'1':PG,'2':G})]:
  add('R205',r,val,x,y,0);B.assign(fs[r],mp)
 # Actual manufacturer EP stubs with four filled and capped vias,
 # plus direct pin1 to EP and decoupling return.
 for dx in (-.65,.65):
  for dy in (-.9,.9):
   v=via(G,(25+dx,27+dy));v.SetFillingMode(p.FILLING_MODE_FILLED);v.SetCappingMode(p.CAPPING_MODE_CAPPED)
 wire(G,[pp('U59',1),(26.0,28.7),(25.6,27.9)],.35)
 wire(G,[pp('U59',1),pp('C554',1)],.35);gd('C554',1,(29.6,29.4))
 wire(VINPUT,[pp('U59',3),pp('C554',2)],.35);iv=(29.6,26.0);wire(VINPUT,[pp('C554',2),iv],.35);via(VINPUT,iv)
 wire(BOOT,[pp('U59',7),pp('C555',2)],.25)
 wire(SW,[pp('U59',8),pp('C555',1),pp('L17',2)],.45)
 cv5=(7.6,31.5);wire(V5,[pp('L17',1),cv5],.65);via(V5,cv5,.7,.35)
 # The high-speed SW node is confined to this F.Cu loop only.
 ve=esc('U59',2,ENABLE,(1,0),.9,.20);vr=(28.45,24.4);wire(RT,[pp('U59',4),vr],.2);via(RT,vr)
 vf=(21.0,24.3);wire(FB,[pp('U59',5),vf],.2);via(FB,vf);vp=esc('U59',6,PG,(-1,0),1.1,.20)
 # All rear resistors route to explicitly named vias; no live EC permission.
 conn(FB,vf,pp('R540',2),.20,p.B_Cu)
 conn(FB,pp('R540',2),pp('R541',1),.20,p.B_Cu)
 conn(RT,vr,pp('R542',1),.20,p.B_Cu)
 conn(ENABLE,ve,pp('R543',1),.20,p.B_Cu)
 conn(ENABLE,pp('R543',1),pp('R544',1),.20,p.B_Cu)
 conn(PG,vp,pp('R545',2),.20,p.B_Cu)
 conn(PG,pp('R545',2),pp('R546',1),.20,p.B_Cu)
 # Ground pads use actual backside ground fill; other voltage/PG branches
 # explicitly escape to through vias and connect separate inner-layer rails.
 def bvia(r,k,n,q):
  wire(n,[pp(r,k),q],.2,p.B_Cu);via(n,q);return q
 fbp=(24.2,21.7);via(V5,fbp);conn(V5,pp('R540',1),fbp,.2,p.B_Cu,3);pg5=bvia('R545',1,V5,(16.6,24.9))
 pgp=bvia('R546',1,PG,(14.9,24.9))
 # 5V input branch physical fuse and dedicated inner distribution.
 fu1=pp('F2',1);fu2=pp('F2',2)
 fu=(55.6,8.6);wire('BUCK12_VIN',[fu1,fu],.5);via('BUCK12_VIN',fu,.7,.35)
 conn('BUCK12_VIN',(51.825,14.2),fu,.5,p.In2_Cu,4)
 fv=(50.8,8.6);wire(VINPUT,[fu2,fv],.4);via(VINPUT,fv)
 # VIN bulk pads and their ground vias.
 ins=[iv]
 for j in range(2):
  r=f'C{556+j}';a0=pp(r,1);g0=pp(r,2);a=(a0[0]+.9,a0[1]);q=(g0[0]-.9,g0[1])
  wire(VINPUT,[a0,a],.4);via(VINPUT,a,.65,.3);gd(r,2,q);ins.append(a)
 for a,q in zip(ins,ins[1:]+[fv]):conn(VINPUT,a,q,.5,p.In2_Cu,5)
 # Output reservoirs are tied to the actual cold side and real ground.
 outs=[cv5]
 for j in range(3):
  r=f'C{558+j}';a0=pp(r,2);g0=pp(r,1);a=(a0[0],round(a0[1]+.95,6));q=(g0[0],round(g0[1]+.95,6))
  wire(V5,[a0,a],.45);via(V5,a,.65,.3);gd(r,1,q);outs.append(a)
 for a,q in zip(outs,outs[1:]):conn(V5,a,q,.50,p.In7_Cu,4)
 conn(V5,cv5,fbp,.35,p.In7_Cu,5);conn(V5,fbp,pg5,.35,p.In7_Cu,4)
 # Keep long 5V distribution out of the CPU body projection as much as possible:
 # deliberate corridor x20.5 beyond CPU package right edge18.45.
 through=(20.5,-30.2);conn(V5,pg5,through,.5,p.In7_Cu,6);conn(V5,through,vs['U58'][0],.5,p.In7_Cu,5)
 conn(PG,pgp,(20.9,-30.2),.2,p.In3_Cu,6);conn(PG,(20.9,-30.2),vs['U58'][1],.2,p.In3_Cu,5)
 # Move only the existing non-electrical LPDDR silkscreen label, preserving
 # all board edges and copper. Same memory designation, new clear location.
 for z in b.GetDrawings():
  if isinstance(z,p.PCB_TEXT) and z.GetText()=='96 GB LPDDR5X' and z.GetLayer()==p.F_SilkS:z.SetPosition(xy(-9.8,22.5))
 # New local reference planes: In8 return directly below the long In7 5V
 # distribution, plus continuous local B and In1 return. Original zones untouched.
 B.zone(G,p.B_Cu,[(2.0,21.0),(30.5,21.0),(30.5,37.5),(2.0,37.5)])
 B.zone(G,p.In1_Cu,[(22.0,24.0),(30.5,24.0),(30.5,35.8),(22.0,35.8)])
 B.zone(G,p.In8_Cu,[(2.0,21.0),(15.5,21.0),(15.5,-25.15),(23.4,-25.15),(23.4,21.0),(30.5,21.0),(30.5,37.5),(2.0,37.5)])
 # New In8 overlaps the old same-net zone by only 0.15mm; explicitly
 # resolve fill ownership, retaining the pre-existing priority and outline.
 for z in b.Zones():
  if z.GetLayer()==p.In8_Cu and z.GetNetname()==G and pos(z.GetPosition())==(2.0,21.0):z.SetAssignedPriority(1)
 # Direct ground return to already assigned master bias GND; not a live source authorization.
 conn(G,(25.65,27.9),(43.475,30.0),.65,p.In1_Cu,6)
 # Local GND connects through filled B.Cu and In8; this is not upstream permission.
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
 return vs
if __name__=='__main__':
 import sys,json
 b=p.LoadBoard(sys.argv[1]);m=json.load(open(H/'placement.json'));apply(b,m['components']);p.SaveBoard(sys.argv[2],b)
