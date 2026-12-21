#!/usr/bin/python3
"""Generate SM128-L50 placement-only KiCad board; PCB coordinates use a (75, 75) datum."""
import json
from pathlib import Path
import pcbnew as p
here=Path(__file__).resolve().parent
geo=json.loads((here/'../../mechanical/geometry.json').read_text())
path=Path('/usr/share/kicad/footprints')
models=here/'models'; models.mkdir(exist_ok=True)
B=p.BOARD(); B.SetCopperLayerCount(10)
B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
items=[]
def v(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(x,y): return v(x+75,y+75)
def seg(owner,a,b,layer,width=.12):
    s=p.PCB_SHAPE(B) if owner==B else p.PCB_SHAPE(owner)
    s.SetShape(p.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(p.FromMM(width))
    s.SetStart(v(*a)); s.SetEnd(v(*b)); owner.Add(s)
# 112x108 placement outline with chamfered corners, verified against shell halfplanes.
outline=[(-43,-54),(43,-54),(56,-41),(56,41),(43,54),(-43,54),(-56,41),(-56,-41)]
assert max(a*x+b*y+c for x,y in outline for a,b,c in geo['inner_planes']) < -2
for a,b in zip(outline,outline[1:]+outline[:1]):seg(B,(a[0]+75,a[1]+75),(b[0]+75,b[1]+75),p.Edge_Cuts,.05)
colors=dict(cpu=(.24,.38,.20),dram=(.10,.10,.12),ic=(.13,.13,.15),coil=(.34,.34,.36),cap=(.74,.59,.40),res=(.17,.18,.19),metal=(.67,.70,.72),btb=(.12,.14,.17),power=(.7,.68,.62))
def body_model(w,d,h,kind):
    n=f'{kind}_{w:g}_{d:g}_{h:g}.wrl'
    q=models/n
    if q.exists(): return n
    text=['#VRML V2.0 utf8\n']
    def cube(x,y,z,w,d,h,c):
        color=' '.join(map(str,c)); fmt=lambda *a:' '.join(f'{i/2.54:.6f}' for i in a)
        text.append(f'Transform {{ translation {fmt(x,y,z)} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} shininess 0.35 }} }} geometry Box {{ size {fmt(w,d,h)} }} }} ] }}')
    c=colors[kind]
    if kind=='cpu':
        cube(0,0,.26,w,d,.52,c)
        for x,y,ww,dd in [(0,0,38,17)]:
            cube(x,y,(h+.52)/2,ww,dd,h-.52,(.35,.39,.43))
        for x in range(-21,22,3):
            for y in (-10,10): cube(x,y,.57,.8,.42,.1,(.70,.56,.35))
    elif kind=='btb':
        cube(0,0,h*.22,w,d,h*.44,c)
        for y in [-d*.36,d*.36]:cube(0,y,h*.65,w,d*.25,h*.7,c)
        for x in [-w*.46,w*.46]:cube(x,0,h*.58,w*.07,d*.60,h*.84,c)
        for i in range(max(6,int(w))):
            x=(w*.82)*(i/(max(6,int(w))-1)-.5)
            for y in [-d*.21,d*.21]:cube(x,y,h*.54,.16,d*.11,h*.27,(.76,.62,.37))
    elif kind in ('cap','res'):
        cube(0,0,h/2,w*.74,d,h,c)
        for x in [-w*.43,w*.43]:cube(x,0,h/2,w*.15,d,h,(.68,.70,.72))
    else:
        cube(0,0,h/2,w,d,h,c)
        if kind in ('ic','dram'):
            cube(-w*.39,d*.35,h+.005,min(.4,w*.1),min(.4,d*.1),.01,(.62,.62,.60))
    q.write_text('\n'.join(text)+'\n');return n
def add(ref,val,x,y,w,d,h,kind='ic',lib=None,side='F',rot=0,group=''):
    if lib:
        L,N=lib.split('/')
        f=p.FootprintLoad(str(path/(L+'.pretty')),N)
        if not f: raise ValueError(lib)
        f.Models().clear()
    else:
        f=p.FOOTPRINT(B)
        f.SetFPID(p.LIB_ID('SM128_Mechanical',ref+'_Envelope_NO_PADS'))
        pts=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        for a,b in zip(pts,pts[1:]+pts[:1]):seg(f,a,b,p.F_Fab)
    f.SetReference(ref);f.SetValue(val);f.SetPosition(xy(x,y))
    B.Add(f)
    if side=='B':f.Flip(f.GetPosition(),True)
    f.SetOrientationDegrees(rot)
    if h:
        m=p.FP_3DMODEL();m.m_Filename='${KIPRJMOD}/models/'+body_model(w,d,h,kind);f.Add3DModel(m)
    f.Value().SetVisible(False); f.Reference().SetVisible(False)
    B.Add(f)
    items.append(dict(ref=ref,value=val,x=x,y=y,w=w,d=d,h=h,side=side,rot=rot,group=group,pattern=lib or 'envelope_only',pads=len(list(f.Pads()))))
def label(msg,x,y,side='F',size=1.1):
    z=p.PCB_TEXT(B); z.SetText(msg);z.SetTextSize(v(size,size));z.SetTextThickness(p.FromMM(.16))
    z.SetLayer(p.F_SilkS if side=='F' else p.B_SilkS);z.SetMirrored(side=='B');z.SetPosition(xy(x,y));B.Add(z)
P='Package_DFN_QFN/'
cap=lambda code:'Capacitor_SMD/C_'+code
res=lambda code:'Resistor_SMD/R_'+code
add('U1','Intel Core Ultra 9 386H - OEM package envelope, not ball map',0,-3,50,25,1.8,'cpu',group='CPU')
for j,x in enumerate((-25,-8.3,8.3,25),21):
    add(f'U{j}','Micron MT62F6G32D8DV-020D:B - 24GB x32 target envelope',x,20,12.4,15,1.5,'dram',group='MEM')
for j,x in enumerate((-13,0,13),1):
    add('QP'+str(j),'CPU VRM power stage reservation',x,-21,5,5,1.1,group='CPU_VRM')
    add('LP'+str(j),'Coilcraft XAL5030 candidate',x,-29,5.3,5.5,3.1,'coil','Inductor_SMD/L_Coilcraft_XAL5030-XXX',group='CPU_VRM')
add('U4','CPU multiphase PWM controller reservation',0,-37,6,6,1,group='CPU_VRM')
add('U5','TI BQ25756RRVR',-42,16,5,6,1,lib=P+'QFN-36-1EP_5x6mm_P0.5mm_EP3.6x4.1mm',group='CHARGE')
add('L4','Coilcraft XAL1030 10mm class - charge',-43,25,10.5,10.5,3.1,'coil','Inductor_SMD/L_Coilcraft_XAL1030-XXX',group='CHARGE')
for j,(x,y) in enumerate([(-50,12),(-51,17.5),(-35,12),(-35,18)],1):
    add('QC'+str(j),'Charger MOSFET 5x6 class',x,y,4.8,5.5,1,group='CHARGE')
add('U6','TI TPS26750 EPR controller candidate',-38,34,7,7,1,group='EPR')
add('U7','TI TPD4S480 EPR protection candidate',-48,38,4,4,.8,group='EPR')
add('U8','USB4 / DP path and protection reservation',39,34,7,7,1,group='USB4_DP')
add('U9','TI LM5149 80 V 12 V buck controller candidate',43,8,3.5,5.5,1,group='12V')
add('L5','Coilcraft XAL1030 10mm class - 12V rail',44,-2,10.5,10.5,3.1,'coil','Inductor_SMD/L_Coilcraft_XAL1030-XXX',group='12V')
for j,x in enumerate((37,46),1): add('QB'+str(j),'12V converter MOSFET 5x6 class',x,-12,4.8,5.5,1,group='12V')
for j,(x,y) in enumerate([(-29,-33),(29,-33)],10):
    add('U'+str(j),'Renesas 9DBL0853ANDGI - refclk',x,y,6,6,.9,lib=P+'QFN-48-1EP_6x6mm_P0.4mm_EP4.2x4.2mm',group='PCIE')
add('U12','EC / sequencing reservation',0,36,7,7,1,group='CONTROL')
add('U13','SPI NOR WSON candidate',23,34,6,5,.8,lib='Package_SON/WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm',group='CONTROL')
add('U14','TI TPS56637, standby 5V candidate',-43,-9,3,3,.8,group='STBY')
add('U15','LPDDR5X supply reservation',8,33,3,3,.9,group='MEM_PWR')
add('L6','Coilcraft XAL4020 standby',-43,-17,4,4,2.1,'coil','Inductor_SMD/L_Coilcraft_XAL4020-XXX',group='STBY')
add('L7','Coilcraft XAL4020 memory supply',9,39,4,4,2.1,'coil','Inductor_SMD/L_Coilcraft_XAL4020-XXX',group='MEM_PWR')
add('Y1','Reference oscillator 3225 candidate',15,32,3.2,2.5,.8,'metal','Crystal/Crystal_SMD_3225-4Pin_3.2x2.5mm',group='CONTROL')
for ref,val,x,y,w,d,h,group in [
 ('J1','Bay A PCIe BTB + flex envelope',-28,-46,27,6,2.2,'PCIE'),('J2','Bay B PCIe BTB + flex envelope',28,-46,27,6,2.2,'PCIE'),
 ('J3','Vertical USB-C PD daughterboard host BTB',-38,46,13,5,1.9,'EPR'),('J4','Vertical USB-C USB4/DP daughterboard host BTB',38,46,13,5,1.9,'USB4_DP'),
 ('J5','SSD A dedicated 12V harness',-48,-32,8,5,2.5,'12V_OUT'),('J6','SSD B dedicated 12V harness',48,-32,8,5,2.5,'12V_OUT'),
 ('J7','Protected battery power + separate sense',0,46,14,6,2.5,'BATT')]:
    add(ref,val,x,y,w,d,h,'btb' if ref in ['J1','J2','J3','J4'] else 'power',group=group)
# Physical decoupling reservations, actual standard land patterns, no assigned nets.
c=1
for xs,y,code,side,group in [
    ([-22,-18,-14,-10,-6,-2,2,6,10,14,18,22],-17.5,'0402_1005Metric','F','CPU'),
    ([-22,-18,-14,-10,-6,-2,2,6,10,14,18,22],11.2,'0402_1005Metric','F','CPU'),
    ([-24,-21,-18,-15,-12,12,15,18,21,24],28.7,'0402_1005Metric','F','MEM'),
    ([-52,-47,-42,-37],3,'1206_3216Metric','F','CHARGE'),
    ([34,39,44,49,54],17,'1206_3216Metric','F','12V'),
    ([-26,-22,-18,-14,-10,-6,-2,2,6,10,14,18,22,26],-10,'0402_1005Metric','B','CPU'),
    ([-26,-22,-18,-14,-10,-6,-2,2,6,10,14,18,22,26],-6,'0402_1005Metric','B','CPU'),
    ([-26,-22,-18,-14,-10,-6,-2,2,6,10,14,18,22,26],-2,'0402_1005Metric','B','CPU'),
    ([-24,-20,-16,-12,12,16,20,24],19,'0402_1005Metric','B','MEM')]:
    w,d,h=(1,.5,.5) if code.startswith('04') else (3.2,1.6,1.5)
    for x in xs:add(f'C{c}','MLCC land / value TBD',x,y,w,d,h,'cap',cap(code),side=side,group=group);c+=1
for j,(x,y) in enumerate([(-44,39),(-40,39),(-36,39),(-32,39),(34,40),(38,40),(42,40),(46,40),(-26,-38),(-30,-38),(26,-38),(30,-38),(-5,31),(5,31)],1):
    add(f'R{j}','Resistor land / value TBD',x,y,1,.5,.42,'res',res('0402_1005Metric'))
for j,x in enumerate(range(-14,15,4),1):
    add(f'TP{j}','Test / debug pad - nets TBD',x,35,1,1,0,'metal','TestPoint/TestPoint_Pad_D1.0mm',side='B',group='CONTROL')
for j,(x,y) in enumerate([(-46,-47),(46,-47),(-47,43),(47,43)],1):
    add(f'H{j}','2.2mm reference mounting hole',x,y,4,4,0,'metal','MountingHole/MountingHole_2.2mm_M2',group='MECH')
for msg,x,y in [('STORAGE A',-28,-51),('STORAGE B',28,-51),('CPU 386H',0,1),('96 GB LPDDR5X',0,30.5),('EPR',-38,50),('USB4 / DP',38,50),('SM128-L50  PLACEMENT',0,51),('12V BUCK',44,20),('CHARGE',-46,5),('CPU VRM',0,-43)]:
    label(msg,x,y)
for msg,x,y in [('SM128-L50  BACK',0,43),('CPU DECOUPLING',0,5),('LPDDR5X DECOUPLING',0,26)]: label(msg,x,y,'B')
p.SaveBoard(str(here/'SM128-mainboard.kicad_pcb'),B)
(here/'placement.json').write_text(json.dumps(dict(outline=outline,pcb_thickness_mm=1.6,components=items),indent=2)+'\n')
assert len(list(B.GetTracks()))==0
print(len(items),'footprints',sum(i['pads'] for i in items),'pads',len(list(B.GetTracks())),'tracks')
