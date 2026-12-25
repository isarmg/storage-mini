#!/usr/bin/python3
"""Non-release isolated dual-gate central A5 diagnostic placement; original A4 unchanged."""
import pathlib,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;D=R.parent;S=D/'pp3-central-a4'
B=p.LoadBoard(str(S/'DOCK-CENTRAL-PP3-A4.kicad_pcb'));P=json.loads((S/'parts.json').read_text());A={r['ref']:r for r in P};F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};O=json.loads((S/'outline.json').read_text());ox,oy,_=O['origin']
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
occ={r:rect(f)for r,f in F.items() if not f.IsFlipped()}
io=p.PCB_IO_KICAD_SEXPR()
region=None
def add(ref,val,lib,gx,gy,w,d,h,pins,source,ang=0):
 l,n=lib.split(':');f=io.FootprintLoad(str(R/'DOCK_A5.pretty')if l=='DOCK_A5'else str(D/'pp3-central-a4/DOCK_PP3.pretty')if l=='DOCK_PP3'else '/usr/share/kicad/footprints/'+l+'.pretty',n);assert f,lib
 if not hasattr(f,'SetFPID'):f=p.Cast_to_FOOTPRINT(f)
 f.SetFPID(p.LIB_ID(l,n));f.SetReference(ref);f.SetValue(val);f.SetAttributes(f.GetAttributes()|p.FP_DNP);f.SetOrientationDegrees(ang);f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
 f.SetPosition(V(0,0));q=rect(f)
 def fit(x,y):
  k=tuple(v+(x-ox if i%2==0 else y-oy)for i,v in enumerate(q))
  return inside(k) and (region is None or (k[0]+ox>=region[0] and k[1]+oy>=region[1] and k[2]+ox<=region[2] and k[3]+oy<=region[3])) and all(not ov(k,v)for v in occ.values())
 candidates=sorted(((x-gx)**2+(y-gy)**2,x,y)for x in [ox+i*.25 for i in range(1,430)]for y in [oy+i*.25 for i in range(1,274)])
 pos=next(((x,y)for _,x,y in candidates if fit(x,y)),None);assert pos,ref
 gx,gy=pos;f.SetPosition(V(gx-ox,gy-oy));occ[ref]=rect(f)
 for pad in f.Pads():
  if pad.GetNumber()in pins:pad.SetNet(net(pins[pad.GetNumber()]))
 a=dict(ref=ref,value=val,footprint=lib,x=gx-ox,y=gy-oy,gx=gx,gy=gy,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=pins,source=source,source_group='PP3_GATE_A5')
 P.append(a);A[ref]=a;F[ref]=f
# Float both comparator grounds at the real common-source node, not system GND.
GS='GATE_COMMON_SOURCE';VS='GATE_MON_ISO5';HS='HGATE_MON_DIV';DS='DGATE_MON_DIV';LO='GATE_MON_VLOW_REF';HI='GATE_MON_VACTIVE_REF';PG='GATE_MON_ISO_OK'
UC='https://www.ti.com/lit/ds/symlink/ucc33020.pdf';CV='https://www.ti.com/lit/ds/symlink/tlv1852.pdf';ISO='https://www.ti.com/lit/ds/symlink/iso7041.pdf';SUP='https://www.ti.com/lit/ds/symlink/tps3808.pdf';AND='https://www.ti.com/lit/ds/symlink/sn74lvc2g08.pdf';RS='https://www.vishay.com/en/product/20035/'
def Rr(r,v,x,y,a,b,large=False):
 add(r,v,'Resistor_SMD:R_0603_1608Metric',x,y,1.6,.8,.75,{'1':a,'2':b},RS)
def Cc(r,v,x,y,a,b,f='0603_1608Metric',w=1.6,d=.8,h=.9):
 add(r,v,'Capacitor_SMD:C_'+f,x,y,w,d,h,{'1':a,'2':b},'https://www.murata.com/en-us/products/capacitor/mlcc')
# Move six existing low-profile safe0/start-monitor passives only to release two comparator courts.
moves=['C104','R114','R113','C105']
for r in moves:del occ[r]
# Contiguous 12×12mm floating analog island, away from MCU, no dispersed high-impedance nodes.
region=(47,101,59,113)
add('U502','TLV1852DGKR independent HGATE low and active threshold','DOCK_A5:TI_DGK0008A',50.5,103.0,5.1,3.1,1.1,{'1':'HGATE_LOW_FLOAT','2':HS,'3':LO,'4':GS,'5':HS,'6':HI,'7':'HGATE_ACTIVE_FLOAT','8':VS},CV)
add('U503','TLV1852DGKR independent DGATE low threshold','DOCK_A5:TI_DGK0008A',50.5,107.25,5.1,3.1,1.1,{'1':'DGATE_LOW_FLOAT','2':DS,'3':LO,'4':GS,'5':GS,'6':LO,'8':VS},CV)
# Same-source, direct gate-sense high value resistors. Common-source direct-reference avoids 65V common mode.
for ref,val,x,y,a,b in [
 ('R502','4.70M 1% 100ppm/K',56.5,102.25,'GATE_GATE_Q1',HS),('R503','1.00M 1% 100ppm/K',56.5,104.25,HS,GS),
 ('R504','4.70M 1% 100ppm/K',56.5,106.25,'GATE_GATE_Q2',DS),('R505','1.00M 1% 100ppm/K',56.5,108.25,DS,GS),
 ('R506','1.80M 1% low ref',50.1,110.0,VS,LO),('R507','10k 1% low ref',50.1,112.0,LO,GS),
 ('R508','470k 1% active ref',56.5,110.25,VS,HI),('R509','10k 1% active ref',56.5,112.0,HI,GS)]:Rr(ref,val,x,y,a,b,large=ref in ('R502','R503','R504','R505','R506','R508'))
region=None
Cc('C502','100nF 25V X7R',50.5,100.0,VS,GS);Cc('C503','100nF 25V X7R',50.5,110.5,VS,GS)
region=None
# Compact independent isolated bias and low-power digital return. All primary/secondary pads assigned.
add('U501','UCC33020RAQR 3.3V to floating 5V','DOCK_A5:TI_RAQ0012C',65.0,99.0,5.1,4.1,1.05,
 {'1':'GATE_MON_BIAS_EN_FLT','2':'PD_HOLD_3V3','3':'GND','4':'GND','5':'GND','6':'GND','7':VS,'8':VS,'9':GS,'10':GS,'11':GS,'12':GS},UC)
Rr('R501','22k 1% EN/FLT pull-up',60.5,100.25,'PD_HOLD_3V3','GATE_MON_BIAS_EN_FLT')
Cc('C504','15nF 25V X7R input HF',60.5,98.5,'PD_HOLD_3V3','GND')
Cc('C505','10uF 16V X7R input effective C pending',60.5,96.0,'PD_HOLD_3V3','GND','0805_2012Metric',2,1.25,1.25)
Cc('C506','15nF 25V X7R floating HF',69.5,98.5,VS,GS)
Cc('C507','22uF 16V X7R output effective C pending',69.5,101.0,VS,GS,'1206_3216Metric',3.2,1.6,1.8)
# ISO7041F has three forward channels; its side1 is the floating 5V domain, side2 system logic.
add('U507','ISO7041FDBQR three low-default gate diagnostic returns','Package_SO:QSOP-16_3.9x4.9mm_P0.635mm',48.25,83.75,6.2,5.0,1.75,
 {'1':VS,'2':GS,'3':'HGATE_LOW_FLOAT_VALID','4':'DGATE_LOW_FLOAT_VALID','5':'HGATE_ACTIVE_FLOAT_VALID','7':GS,'8':GS,'9':'GND','10':'GND','11':'GND','12':'HGATE_ACTIVE_OBS','13':'DGATE_LOW_OBS','14':'HGATE_LOW_OBS','15':'GND','16':'PD_HOLD_3V3'},ISO)
Cc('C512','100nF 25V X7R',44.25,85.0,VS,GS);Cc('C513','100nF 25V X7R',52.25,85.0,'PD_HOLD_3V3','GND')
# Monitor valid floating supply; CT open 20ms typ, reset supervisor returns low below threshold.
add('U504','TPS3808G50DBVR floating-supply supervision','Package_TO_SOT_SMD:SOT-23-6',64.0,106,3.1,3.0,1.45,
 {'1':PG,'2':GS,'3':VS,'5':VS,'6':VS},SUP)
Rr('R510','22k 1% RESET pull-up',60.5,111.0,VS,PG);Cc('C508','100nF 25V X7R',60.5,106.5,VS,GS)
# Every diagnostic result is gated with local supply-valid. No connection to pending A4 enable nets.
for ref,x,y,aa,bb,cc,dd in [
 ('U505',60.0,110.0,'HGATE_LOW_FLOAT','HGATE_LOW_FLOAT_VALID','DGATE_LOW_FLOAT','DGATE_LOW_FLOAT_VALID'),
 ('U506',60.0,113.0,'HGATE_ACTIVE_FLOAT','HGATE_ACTIVE_FLOAT_VALID',GS,None)]:
 pins={'1':aa,'2':PG,'7':bb,'5':cc,'6':PG,'4':GS,'8':VS}
 if dd:pins['3']=dd
 add(ref,'SN74LVC2G08DCTR floating supply-qualified diagnosis','DOCK_PP3:TI_DCT0008A',x,y,4.25,3.1,1.3,pins,AND)
 Cc('C'+str(int(ref[1:])+5),'100nF 25V X7R',x,y+1,VS,GS)
for r,tp,n,x,y in [('R511','TP501','HGATE_LOW_OBS',69,99),('R512','TP502','DGATE_LOW_OBS',71,99),('R513','TP503','HGATE_ACTIVE_OBS',73,99)]:
 Rr(r,'100k 1% diagnostic fail-low',x,y,n,'GND')
 add(tp,'DNP diagnostic test land only','TestPoint:TestPoint_Pad_D1.0mm',x,y+1,1.0,1.0,0,{'1':n},ISO)
# Relocate original passive nodes to nearest valid positions, retaining all UUID/pin assignments.
for r in moves:
 a=A[r];f=F[r];old=(a['gx'],a['gy']);q=rect(f);qx,qy=a['x'],a['y'];q=(q[0]-qx,q[1]-qy,q[2]-qx,q[3]-qy)
 spaces=sorted(((x-old[0])**2+(y-old[1])**2,x,y) for x in [ox+i*.5 for i in range(1,215)] for y in [oy+i*.5 for i in range(1,137)])
 def fit(x,y):
  z=tuple(v+(x-ox if i%2==0 else y-oy) for i,v in enumerate(q))
  return inside(z) and all(not ov(z,k) for k in occ.values())
 x,y=next((x,y) for _,x,y in spaces if fit(x,y));f.SetPosition(V(x-ox,y-oy));occ[r]=rect(f);a.update(gx=x,gy=y,x=x-ox,y=y-oy,gate_a5_moved_from=list(old))

assert len(B.GetTracks())==0 and len(B.Zones())==0
p.SaveBoard(str(R/'DOCK-CENTRAL-PP3-GATE-A5.kicad_pcb'),B)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n');(R/'outline.json').write_text(json.dumps(O,indent=2)+'\n')
print('parts',len(P),'new',sum(a['source_group']=='PP3_GATE_A5'for a in P),'moved',[(r,A[r]['gate_a5_moved_from'],(A[r]['gx'],A[r]['gy']))for r in moves],flush=True)
