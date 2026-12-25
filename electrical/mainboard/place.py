#!/usr/bin/python3
"""Generate SM128-L50 KiCad placement and the routed 12 V and charging subcircuits; PCB coordinates use a (75, 75) datum."""
import json, os, sys
from hx_placement import power_train, peripherals, envelope, inventory
from pathlib import Path
import pcbnew as p
from ti_lands import save as save_ti_lands, save_q5a
from rpa0010a import save as save_rpa0010a
from rrv0036a import save as save_rrv0036a
from buck12_control import apply as apply_buck12_control
from charge_control import apply as apply_charge_control
from vishay_so8 import NAME as VISHAY_FET, save as save_vishay_so8
here=Path(__file__).resolve().parent
geo=json.loads((here/'../../mechanical/geometry.json').read_text())
default_root = Path(sys.executable).resolve().parents[1]/'share/kicad/footprints' if os.name=='nt' else Path('/usr/share/kicad/footprints')
path=Path(os.environ.get('KICAD10_FOOTPRINT_DIR',default_root))
if not path.is_dir():
    raise FileNotFoundError('Set KICAD10_FOOTPRINT_DIR to the KiCad 10 footprint library root')
vendor=here/'SM128_TI.pretty'; save_ti_lands(vendor); save_q5a(vendor); save_rpa0010a(vendor); save_rrv0036a(vendor)
from supervision_lands import save as save_supervision
save_supervision(vendor)
from ce_lands import save as save_ce_lands
save_ce_lands(here/"SM128_Onsemi.pretty")
import p2_parts, p2_lands, p3_parts, p4_parts, p5_parts, p7_ports
p3_parts.save(here)
p4_parts.save(here)
p5_parts.save(here)
p7_ports.save(here)
p2_lands.save(vendor)
save_vishay_so8(here/'SM128_Vishay.pretty')
models=here/'models'; models.mkdir(exist_ok=True)
B=p.BOARD(); B.SetCopperLayerCount(10)
B.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
items=[]
def v(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(x,y): return p.VECTOR2I(round((x+75)*1_000_000),round((y+75)*1_000_000))
def seg(owner,a,b,layer,width=.12):
    s=p.PCB_SHAPE(B) if owner==B else p.PCB_SHAPE(owner)
    s.SetShape(p.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(p.FromMM(width))
    s.SetStart(v(*a)); s.SetEnd(v(*b)); owner.Add(s)
# Erode the inherited convex G4 shell inner profile by a constant setback.
# Chord error below 0.025 mm; this is not a four-arc or chamfered approximation.
def inset_outline(planes, gap=p7_ports.SETBACK):
    poly=[(-80.,-80.),(80.,-80.),(80.,80.),(-80.,80.)]
    for a,b,c in planes:
        out=[]
        for start,end in zip(poly, poly[1:]+poly[:1]):
            u=a*start[0]+b*start[1]+c+gap
            v=a*end[0]+b*end[1]+c+gap
            if u<=0:out.append(start)
            if (u>0)!=(v>0):
                t=u/(u-v)
                out.append(tuple(x+(y-x)*t for x,y in zip(start,end)))
        poly=out
    from math import hypot
    def thin(seq):
        x1,y1=seq[0]; x2,y2=seq[-1]
        n=hypot(x2-x1,y2-y1)
        if len(seq)<=2 or n<1e-9:return [seq[0],seq[-1]]
        err,j=max((abs((x2-x1)*(y1-y)-(y2-y1)*(x1-x))/n,j) for j,(x,y) in enumerate(seq[1:-1],1))
        return thin(seq[:j+1])[:-1]+thin(seq[j:]) if err>.025 else [seq[0],seq[-1]]
    k=len(poly)//2
    return [(round(x,4),round(y,4)) for x,y in thin(poly[:k+1])[:-1]+thin(poly[k:]+[poly[0]])[:-1]]
base_outline=inset_outline(geo['inner_planes'])
outline,usb_arcs=p7_ports.route(base_outline)
assert max(a*x+b*y+c for x,y in base_outline for a,b,c in geo['inner_planes']) <= -p7_ports.SETBACK+1e-4
assert max(y for x,y in outline)<= 61.9+1e-4
for a,b in zip(outline,outline[1:]+outline[:1]):
    mid=next((m for i,m,j in usb_arcs if i==a and j==b),None)
    if mid:
        arc=p.PCB_SHAPE(B)
        arc.SetShape(p.SHAPE_T_ARC);arc.SetLayer(p.Edge_Cuts);arc.SetWidth(p.FromMM(.05))
        arc.SetArcGeometry(*[v(x+75,y+75) for x,y in (a,mid,b)])
        B.Add(arc)
    else:seg(B,(a[0]+75,a[1]+75),(b[0]+75,b[1]+75),p.Edge_Cuts,.05)
colors=dict(cpu=(.24,.38,.20),dram=(.10,.10,.12),ic=(.13,.13,.15),coil=(.34,.34,.36),cap=(.74,.59,.40),res=(.17,.18,.19),metal=(.67,.70,.72),btb=(.12,.14,.17),power=(.7,.68,.62))
def body_model(w,d,h,kind):
    n=f'{kind}_{w:g}_{d:g}_{h:g}.wrl'
    q=models/n
    if q.exists(): return n
    text=['#VRML V2.0 utf8\n']
    def cube(x,y,z,w,d,h,c):
        color=' '.join(map(str,c)); fmt=lambda *a:' '.join(f'{i/2.54:.6f}' for i in a)
        text.append(f'Transform {{ translation {fmt(x,y,z)} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} shininess 0.35 }} }} geometry Box {{ size {fmt(w,d,h)} }} }} ] }}')
    c=colors.get(kind, colors["metal"])
    if kind=='cpu':
        cube(0,0,.26,w,d,.52,c)
        # A two-tone volume only. No inferred exposed die or nearby passives.
        cube(0,0,(h+.52)/2,w-3,d-3,h-.52,(.40,.45,.47))
        cube(-w/2+1,d/2-1,.53,.65,.65,.02,(.93,.77,.26))
    elif kind=='jaemid':
        metal=(.72,.74,.78)
        cube(0,3.025,.87,10.2,4.3,1.65,(.14,.15,.17))
        cube(0,1.3,2.36,9.75,5.8,.38,metal)
        for x in (-4.37,4.37):
            cube(x,-1.4,-.10,.20,7.55,2.98,metal)
        for z in (-1.595,1.395):
            cube(0,-1.4,z,8.8,7.55,.15,metal)
        cube(0,-1.45,-.10,6.69,6.55,.58,(.10,.11,.12))
        for sign in (-1,1):
            cube(sign*5.61,.5,.24,1.5,7.4,.45,metal)
            for y in (3.325,.275,-2.425):
                cube(sign*6.25,y,-.4,.25,1.15,.8,metal)
            for i in range(12):
                cube(-2.75+i*.5,-2.52,-.1+sign*.30,.19,3.6,.06,(.88,.67,.22))
    elif kind=='flag':
        # L-envelope placeholder: flange at board side, vertical shell mouth toward +Y on PCB.
        cube(0,0,.52,w,d,1.04,(.43,.46,.50))
        yc=-(d-8.5)/2
        for x in (-1.48,1.48):
            cube(x,yc,5.30,.26,8.5,8.95,(.72,.74,.77))
        for z in (1.15,h-.17):
            cube(0,yc,z,3.22,8.5,.34,(.72,.74,.77))
        cube(0,yc+3.9,5.30,3.0,.55,8.1,(.08,.09,.11))
        cube(0,yc-.3,5.30,.48,6.3,6.65,(.17,.18,.20))
        for j in range(12):
            for x in (-.25,.25):
                cube(x,yc-.5,2.45+j*.50,.05,4.2,.13,(.72,.56,.29))
    elif kind=='btb':
        cube(0,0,h*.22,w,d,h*.44,c)
        for y in [-d*.36,d*.36]:cube(0,y,h*.65,w,d*.25,h*.7,c)
        for x in [-w*.46,w*.46]:cube(x,0,h*.58,w*.07,d*.60,h*.84,c)
        for i in range(max(6,int(w))):
            x=(w*.82)*(i/(max(6,int(w))-1)-.5)
            for y in [-d*.21,d*.21]:cube(x,y,h*.54,.16,d*.11,h*.27,(.76,.62,.37))
    elif kind=='mosfet':
        # PowerPAK SO-8 nominal dimensions; molded body plus plated terminals.
        cube(0,0,.57,5.89,4.9,.94,(.12,.12,.14))
        cube(.55,0,.06,3.78,3.76,.12,(.64,.66,.69))
        for y in (-1.905,-.635,.635,1.905):
            cube(-2.76,y,.10,.63,.41,.20,(.66,.68,.70))
            cube(2.76,y,.10,.63,.41,.20,(.66,.68,.70))
        cube(-2.35,-1.95,1.045,.30,.30,.01,(.65,.65,.62))
    elif kind in ('cap','res'):
        cube(0,0,h/2,w*.74,d,h,c)
        for x in [-w*.43,w*.43]:cube(x,0,h/2,w*.15,d,h,(.68,.70,.72))
    else:
        cube(0,0,h/2,w,d,h,c)
        if kind in ('ic','dram'):
            cube(-w*.39,d*.35,h+.005,min(.4,w*.1),min(.4,d*.1),.01,(.62,.62,.60))
    q.write_text('\n'.join(text)+'\n');return n
# SM128-L50 placement review: adjustments are local to each functional zone.
# Keep the board edge, hole coordinates, PORT_MOUTH_Y, PCIe corridor and
# LPDDR5X row fixed. U9 and U5 local subcircuits are net-assigned.
POSITION_REVIEW={
    # U5 between aligned half bridges, then inductor; two distinct shunt ends.
    'U5':(-44.4,15.3), 'L4':(-40.95,26.7),
    'QC1':(-51.2,10.3), 'QC2':(-51.2,17.6),
    'QC3':(-35.6,17.6), 'QC4':(-35.6,10.3),
    'C211':(-40.55,11.55), 'C212':(-39.6,14.10),
    'C213':(-39.6,17.21), 'C214':(-40.3,19.65),
    'C215':(-42.9,10.25), 'C216':(-44.9,19.85),
    'R215':(-50.3,5.05), 'R216':(-51.3,23.9),
    'C35':(-51.5,2.15), 'C36':(-46.7,2.15),
    'C37':(-51.3,27.5), 'C38':(-51.3,30.1), 'C202':(-39,33),
    # Place VBUS switch/ESD near the I/O end, keep retimer-to-port position.
    'U17':(46.4,47.9), 'U18':(43.1,48.25),
    'C208':(34.5,45.05), 'C209':(34.5,49.7), 'C210':(26.2,37.8),
    # 12 V: place the switch pair on the gate-drive bank of fixed U9.
    'QB1':(47.7,23), 'QB2':(53,23), 'L5':(36.4,25.8),
    'C204':(41.8,18), 'C205':(50,19), 'C207':(43.7,17.05), 'C206':(39.9,17.85), 'R203':(42,15.8), 'C89':(48.5,27.12), 'C90':(53.3,17.9),
    'C91':(38,33.25), 'C92':(42.85,33.25), 'R206':(38.2,21.5),
    # Keep the common drains facing; reclaim gate-drive distance without
    # moving either of the 100 V selector pairs or the I/O connector.
    'U20':(7,51),'U25':(7,43),'CPS1':(10.5,51),'CPS2':(10.5,49),
    'CBS1':(10.5,43),'CBS2':(13,38.5),
    # Move standby out of the independent boot SSD assembly/escape area.
    'U14':(-43,-4.4),'L6':(-50,-4.5),
}
ZONE_OFFSETS={
    'CHARGE':(-1.6,-.75), 'STBY':(0,-.5),
    'BOOT_NVME':(0,-3.4), '12V':(0,-5),
}
ZONE_OVERRIDES={
    'J5':(0,-5.3),'R216':(-.4,-.75),'R215':(-1.04,-.75),
    'C202':(0,0),'C203':(0,1),'L5':(2.3,-5),
    'L4':(-1.34,.30),'R206':(1.6,-7.4),
}
templates = {}
def add(ref,val,x,y,w,d,h,kind='ic',lib=None,side='F',rot=0,group=''):
    x,y=POSITION_REVIEW.get(ref,(x,y))
    if side=='F':
        # Move blocks rather than redraw individual clusters. Exceptions
        # retain the edge margin and open the 12 V/CPU corridor.
        dx,dy=ZONE_OVERRIDES.get(ref,ZONE_OFFSETS.get(group,(0,0)))
        x,y=round(x+dx,5),round(y+dy,5)
    val,x,y,w,d,h,kind,lib,rot=p2_parts.apply(ref,val,x,y,w,d,h,kind,lib,rot)
    if ref=='D3':
        x=-46.2  # clear the 24-position J3 mounting bracket
    if ref in p3_parts.PARTS:
        assert not lib
        model,val=p3_parts.PARTS[ref]
        lib=p3_parts.LIB+'/'+model
        if ref in p7_ports.PARTS:
            model,val=p7_ports.PARTS[ref][:2]
            lib=p7_ports.LIB+'/'+model
    if ref in p4_parts.PARTS:
        assert not lib
        model,val=p4_parts.PARTS[ref]
        lib=p4_parts.LIB+'/'+model
    if ref in p5_parts.PARTS:
        assert not lib
        model,val=p5_parts.PARTS[ref]
        lib=p5_parts.LIB+'/'+model
    if lib:
        L,N=lib.split('/')
        if lib not in templates:
            root=here if L.startswith('SM128_') else path
            templates[lib]=p.FootprintLoad(str(root/(L+'.pretty')),N)
            if not templates[lib]: raise ValueError(lib)
        f=p.Cast_to_FOOTPRINT(templates[lib].Duplicate(False))
        if L.startswith('SM128_'): f.SetFPID(p.LIB_ID(L,N))
        f.Models().clear()
    else:
        f=envelope(here,p,ref,w,d,h,kind)
    if ref in p3_parts.PARTS:
        flags=p.FP_EXCLUDE_FROM_POS_FILES|p.FP_EXCLUDE_FROM_BOM
        if ref in ('J3','J4'):
            flags|=p.FP_DNP
        f.SetAttributes(f.GetAttributes()|flags)
    if ref=='J8':f.SetAttributes(f.GetAttributes()|p.FP_DNP)
    if ref=="R455":f.SetAttributes(f.GetAttributes()|p.FP_DNP)
    f.SetReference(ref);f.SetValue(val);f.SetPosition(xy(x,y))
    B.Add(f)
    if side=='B':f.Flip(f.GetPosition(),True)
    f.SetOrientationDegrees(rot)
    if h:
        model_w,model_d=(d,w) if rot % 180 == 90 else (w,d)
        mw,md,mh=p4_parts.BODY.get(ref,(model_w,model_d,h))
        m=p.FP_3DMODEL();m.m_Filename='${KIPRJMOD}/models/'+body_model(mw,md,mh,kind);f.Add3DModel(m)
    # Preserve the library's existing Fab reference when supplied. Otherwise
    # place the field on Fab at the body centre, never on a solderable land.
    f.Value().SetVisible(False)
    has_id = any(isinstance(z,p.PCB_TEXT) and z.GetText() in ('${REFERENCE}','%R')
                 and z.GetLayer() in (p.F_Fab,p.B_Fab) for z in f.GraphicalItems())
    tag=f.Reference()
    tag.SetVisible(not has_id)
    if not has_id:
        size=min(1.1,min(w,d)*.55,max(w,d)*.84/len(ref))
        tag.SetLayer(p.F_Fab if side=='F' else p.B_Fab)
        tag.SetPosition(f.GetPosition())
        tag.SetTextAngleDegrees(90 if d>w*1.8 else 0)
        tag.SetMirrored(side=='B')
        tag.SetTextSize(v(size,size))
        tag.SetTextThickness(p.FromMM(size*.14))
    x,y=round(x,6),round(y,6)
    items.append(dict(ref=ref,value=val,x=x,y=y,w=w,d=d,h=h,side=side,rot=rot,group=group,pattern=lib or 'envelope_only',pads=len(list(f.Pads()))))
def label(msg,x,y,side='F',size=1.1):
    z=p.PCB_TEXT(B); z.SetText(msg);z.SetTextSize(v(size,size));z.SetTextThickness(p.FromMM(.16))
    z.SetLayer(p.F_SilkS if side=='F' else p.B_SilkS);z.SetMirrored(side=='B');z.SetPosition(xy(x,y));B.Add(z)
P='Package_DFN_QFN/'
cap=lambda code:'Capacitor_SMD/C_'+code
res=lambda code:'Resistor_SMD/R_'+code
add('U1',p5_parts.PARTS['U1'][1],-1.55,-11,40,25,1.8,'cpu',group='CPU')
for j,x in enumerate((-27,-10.3,6.3,23),21):
    add(f'U{j}','Micron MT62F6G32D8DV-020D:B - 24GB x32 target envelope',x,13,12.4,15,1.5,'dram',group='MEM')
power_train(add)
add('U5','TI BQ25756RRVR',-42.5,16,5,6,1,lib='SM128_TI/TI_RRV0036A',group='CHARGE')
add('L4','Bourns SRP1038AA-100M - 10uH charge qualification pending',-43,25,11.3,10.3,4.0,'coil','SM128_Bourns/SRP1038AA',group='CHARGE')
for j,(x,y) in enumerate([(-50,12),(-51,17.5),(-35.95,10.8),(-35.95,16.6)],1):
    add('QC'+str(j),'Vishay SiR606DP-T1-GE3 - 100V switch candidate, 6V min gate qualification',x,y,5.26,6.25,1.12,'mosfet','SM128_Vishay/'+VISHAY_FET,rot=90 if j<=2 else 270,group='CHARGE')
# U5 pin-side passive cluster. Local values follow TI's charger reference;
# exact voltage rating / effective capacitance and actual nets remain to be released.
for ref, value, y, size in [
    ('C211','Murata GRM155R71E104KE14D - 100nF 25V X7R BTST1-SW1',12.35,'0402'),
    ('C212','Murata GRM188Z71C475ME21 - 4.7uF 16V X7R REGN',14.55,'0603'),
    ('C213','Murata GRM188Z71C475ME21 - 4.7uF 16V X7R DRV_SUP',17.15,'0603'),
    ('C214','Murata GRM155R71E104KE14D - 100nF 25V X7R BTST2-SW2',19.25,'0402'),
]:
    w,d,h,code=(.8,1.6,1.0,'0603_1608Metric') if size=='0603' else (.5,1,.55,'0402_1005Metric')
    rot={'C211':90,'C212':90,'C213':90,'C214':90}[ref]
    add(ref,value,-39.05,y,w,d,h,'cap',cap(code),rot=rot,group='CHARGE')
# BQ25756 SRN/SRP and ACN/ACP differential capacitors; preserve Kelvin pickup.
add('C215','Murata GRM188R71H474KA12D - 0.47uF 50V X7R ACN/ACP',-41.9,11.6,1.6,.8,.95,'cap',cap('0603_1608Metric'),group='CHARGE')
add('C216','Murata GRM188R71H474KA12D - 0.47uF 50V X7R SRN/SRP',-46.5,19,1.6,.8,.95,'cap',cap('0603_1608Metric'),group='CHARGE')
# Vishay datasheet 30122 specifies different pad lengths and gaps for these two values.
add('R215','Vishay WSLP2512 2mOhm 1% RAC_SNS',-49,6.7,6.35,3.18,.89,'res','SM128_Vishay/WSLP2512_R002',group='CHARGE')
add('R216','Vishay WSLP2512 5mOhm 1% RBAT_SNS',-52.4,23.2,6.35,3.18,.89,'res','SM128_Vishay/WSLP2512_R005',group='CHARGE')
# Backside quiet controller resistors, separate from the switch loop.
add('R220','49.9k 1% - U5 FSW_SYNC 500kHz nominal',-49.2,12.0,1,.5,.42,'res',res('0402_1005Metric'),side='B',rot=180,group='CHARGE_CONTROL')
add('R221','36.0k 1% - U5 ICHG provisional hardware ceiling',-48.4,15.95,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')
add('R222','11.0k 1% - U5 ILIM_HIZ provisional adapter branch ceiling',-48.4,17.15,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')
add('C220','Murata GCJ188R72A104KA01D - 100nF 100V X7R ACP common mode',-46.8,8.4,1.6,.8,.95,'cap',cap('0603_1608Metric'),side='B',group='CHARGE_CONTROL')
add('C221','Murata GCJ188R72A104KA01D - 100nF 100V X7R SRP common mode',-44.2,20.2,1.6,.8,.95,'cap',cap('0603_1608Metric'),side='B',group='CHARGE_CONTROL')

# Tight-tolerance pack CV divider, behind the quiet feedback pins.
add('R223','Vishay TNPW0603 14.7k 0.1% 25ppm/K - FB return',-49.05,19.45,1.6,.8,.42,'res',res('0603_1608Metric'),side='B',group='CHARGE_CONTROL')
add('R224','Vishay TNPW0603 249k 0.1% 25ppm/K - battery CV sense',-52.1,19.9,1.6,.8,.42,'res',res('0603_1608Metric'),side='B',group='CHARGE_CONTROL')

add('R225','Vishay TNPW0402 5.23k 0.1% - TS pull-up from REGN',-48.4,13.5,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')
add('R226','Vishay TNPW0402 30.1k 0.1% - TS pull-down to PGND',-48.4,14.70,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')
# Controller bias at VAC pins and three-resistor adapter protection window.
add('C223','Murata GRM188D72A105KE01D - 1uF 100V X7T ACN local HF',-45.5,4.3,.9,1.7,1.1,'cap',cap('0603_1608Metric'),rot=90,group='CHARGE_CONTROL')
add('C224','Murata GRM188D72A105KE01D - 1uF 100V X7T SRP local HF',-49.8,27.9,.9,1.7,1.1,'cap',cap('0603_1608Metric'),rot=90,group='CHARGE_CONTROL')
add('C222','Murata GRM188D72A105KE01D - 1uF 100V X7T VAC bypass',-46.95,9.0,.8,1.6,1.1,'cap',cap('0603_1608Metric'),rot=90,group='CHARGE_CONTROL')
add('R227','Vishay TNPW0603 100k 0.1% 25ppm/K - VAC window top',-51.5,8.0,1.6,.8,.42,'res',res('0603_1608Metric'),side='B',group='CHARGE_CONTROL')
add('R228','Vishay TNPW0402 8.87k 0.1% 25ppm/K - ACUV to ACOV',-51.5,9.3,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')
add('R229','Vishay TNPW0402 2.49k 0.1% 25ppm/K - ACOV return',-49.6,10.6,1,.5,.42,'res',res('0402_1005Metric'),side='B',group='CHARGE_CONTROL')



add('U6','TI TPS26750ASRSMR',-39,36,4,4,1,lib='SM128_TI/TI_RSM0032B',group='EPR')
add('U7','TI TPD4S480RUKR',-42,43,3,3,.8,lib='SM128_TI/TI_RUK0020B',group='EPR')
for r,x,angle in [('QE1',-30,180),('QE2',-22.45,0)]:
    add(r,'TI CSD19531Q5A EPR isolation land trial / SOA TBD',x,37,6.31,5,1.1,
        lib='SM128_TI/TI_CSD19531Q5A',rot=angle,group='EPR')
add('U8','Parade PS8835 USB4 / DP candidate',38,46.3,5,6.5,1,group='USB4_DP')
add('U16','Infineon CYPD8125 CCG8S right-port PD candidate',31,36,6.2,6.2,1,group='USB4_DP')
add('U17','Right VBUS 5V reverse-block switch',48,35,3,3,1,group='USB4_DP')
add('U18','Right Type-C signal ESD candidate',43,48,2.2,2.2,0.6,group='USB4_DP')
add('U9','TI LM5149RGYR',47,17,3.5,5.5,1,lib='SM128_TI/TI_RGY0024F',group='12V')
add('L5','Bourns SRP1038AA-4R7M - 4.7uH thermal qualification pending',48,25,11.3,10.3,4.0,'coil','SM128_Bourns/SRP1038AA',group='12V')
for j,x in enumerate((42,49),1): add('QB'+str(j),'12V converter MOSFET 5x6 class',x,9,4.8,5.5,1,group='12V')
for j,(x,y) in enumerate([(-29,-33),(29,-33)],10):
    add('U'+str(j),'Renesas 9DBL0853ANDGI - refclk',x,y,6,6,.9,lib=P+'QFN-48-1EP_6x6mm_P0.4mm_EP4.2x4.2mm',group='PCIE')
add('U12','EC / sequencing reservation',0,36,7,7,1,group='CONTROL')
add('U13','SPI NOR WSON candidate',23,34,6,5,.8,lib='Package_SON/WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm',group='CONTROL')
add('U14','TI TPS56637, standby 5V candidate',-43,-9,3,3,1.0,lib="SM128_TI/TI_RPA0010A",group='STBY')
add('U15','LPDDR5X supply reservation',8,33,3,3,.9,group='MEM_PWR')
add('L6','Coilcraft XAL4020 standby',-43,-17,4,4,2.1,'coil','Inductor_SMD/L_Coilcraft_XAL4020-XXX',group='STBY')
add('L7','Coilcraft XAL4020 memory supply',9,39,4,4,2.1,'coil','Inductor_SMD/L_Coilcraft_XAL4020-XXX',group='MEM_PWR')
# Discrete soldered NVMe system disk, not BIOS flash and not a removable M.2.
# Ax product brief confirms 16 x 20 outline; 2.0 mm is our Z reserve, not a
# manufacturer's thickness. Ball map and actual PCIe root are not frozen.
add('U26','FerriSSD SM681Gx-Ax PCIe Gen3 x2 boot SSD - package reserve',
    -41,-18.4,16,20,2.0,group='BOOT_NVME')
add('Y1','Reference oscillator 3225 candidate',15,32,3.2,2.5,.8,'metal','Crystal/Crystal_SMD_3225-4Pin_3.2x2.5mm',group='CONTROL')
for ref,val,x,y,w,d,h,group in [
 ('J1','Bay A PCIe BTB + flex envelope',-28,-46,27,6,2.2,'PCIE'),('J2','Bay B PCIe BTB + flex envelope',28,-46,27,6,2.2,'PCIE'),
 ('J8','Bay C PCIe BTB + flex envelope',0,-46,27,6,2.2,'PCIE'),
 ('J5','SSD A dedicated 12V harness',-48,-32,8,5,2.5,'12V_OUT'),('J6','SSD B dedicated 12V harness',48,-32,8,5,2.5,'12V_OUT'),
 ('J7','Protected battery - current-rated BTB and heavy-copper FPC',-17,46,14,6,2.5,'BATT')]:
    add(ref,val,x,y,w,d,h,'btb' if ref in ['J1','J2','J8','J7'] else 'power',group=group)
# Direct side-entry flag receptacles: footprint anchor is on this PCB; body may overhang.
# The 122 mm centered G4 board has no local extensions. Nominal port centres at X +/-38 mm.
PORT_MOUTH_Y=p7_ports.MOUTH
add('J3',p7_ports.PARTS['J3'][1],-38,p7_ports.CY,12.75,10.35,2.55,'jaemid',group='EPR')
add('J4',p7_ports.PARTS['J4'][1],38,p7_ports.CY,12.75,10.35,2.55,'jaemid',group='USB4_DP')
# Physical decoupling reservations, actual standard land patterns, no assigned nets.
c=1
for xs,y,code,side,group in [
    ([-20,-16.75,-13.5,-10.25,-7,-3.75,-.25,3,6.25,9.5,12.75,16],-25.7,'0402_1005Metric','F','CPU'),
    ([-20,-16.75,-13.5,-10.25,-7,-3.75,-.25,3,6.25,9.5,12.75,16],3,'0402_1005Metric','F','CPU'),
    ([-24,-21,-18,-15,-12,12,15,18,21,24],22,'0402_1005Metric','F','MEM'),
    ([-52,-47,-42,-37],3,'1206_3216Metric','F','CHARGE'),
    ([-20.2+2.8*k for k in range(14)],-18,'0402_1005Metric','B','CPU'),
    ([-20.2+2.8*k for k in range(14)],-14,'0402_1005Metric','B','CPU'),
    ([-20.2+2.8*k for k in range(14)],-10,'0402_1005Metric','B','CPU'),
    ([-30,-24,-13.3,-7.3,3.3,9.3,20,26],13,'0402_1005Metric','B','MEM')]:
    w,d,h=(1,.5,.5) if code.startswith('04') else (3.2,1.6,1.5)
    for x in xs:
        value='MLCC land / value TBD'
        if 35<=c<=38:
            value='TDK C3216X7S2A225K160AB - 2.2uF 100V X7S local ceramic';w,d,h=3.4,1.8,1.8
        add(f'C{c}',value,x,y,w,d,h,'cap',cap(code),side=side,group=group);c+=1
for y in (-12,-7,-2,3):
    add(f'C{c}','12V MLCC land / value TBD',49,y,3.2,1.6,1.5,'cap',cap('1206_3216Metric'),group='12V');c+=1
# 32 KiB configuration store (TPS26750A I2Cc, unique target 0x50).
add('U19','Microchip AT24C256C-SSHL-T - EPR configuration',-29,29,6.2,5,1.75,
    lib='Package_SO/SOIC-8_3.9x4.9mm_P1.27mm',group='EPR')
# Separate protected-input selectors. The TPS26750A EPR isolation pair
# remains a distinct stage; the PACK pair is downstream of pack protection.
for bank, y in [('P',51),('B',43)]:
    group='SOURCE_'+bank
    add('U20' if bank=='P' else 'U25',
        'TI LM74800QDRRRQ1 - '+('PD input' if bank=='P' else 'battery input'),
        9,y,3,3,.8,lib='SM128_TI/TI_DRR0012E',group=group)
    for i,x in enumerate((-6.4,1.6),1):
        add('Q'+bank+'S'+str(i),'TI CSD19531Q5A - common-drain pair',x,y,6.31,5,1.1,
            lib='SM128_TI/TI_CSD19531Q5A',rot=180 if i==1 else 0,group=group)
    add('C'+bank+'S1','CAP-VS effective capacitance >=100nF; part pending',
        12.5,y,1.6,.8,.65,'cap',cap('0603_1608Metric'),group=group)
    add('C'+bank+'S2','VS bypass; voltage and capacitance pending',
        12.5,y-2,1.6,.8,.65,'cap',cap('0603_1608Metric'),group=group)
    for i,(x,dy,role) in enumerate([(16,-2,'EN/UVLO top'),(16,0,'EN/UVLO bottom'),
                                   (19,-2,'OV top'),(19,0,'OV bottom')],1):
        add('R'+bank+'S'+str(i),role+'; value pending',x,y+dy,1.6,.8,.55,'res',
            res('0603_1608Metric'),group=group)
for ref,val,x,y,group in [
    ('C201','U19 VCC 100nF',-34.0,29,'EPR'),
    ('C202','U6 LDO_3V3 bypass; value pending',-39,31,'EPR'),
    ('C203','U6 LDO_1V5 bypass; value pending',-35,32,'EPR'),
    ('C206','U9 compensation capacitor; value pending',41.65,19,'12V'),
    ('C207','100nF 50V X7R - TDK CGA2B3X7R1H104K050BB, VDDA bypass',43.2,17.9,'12V'),
    ('C208','USB4 retimer local bypass reservation',34.5,43,'USB4_DP'),
    ('C209','USB4 retimer local bypass reservation',34.5,45,'USB4_DP'),
    ('C210','CCG8S local bypass reservation',26.5,36,'USB4_DP'),
]:
    add(ref,val,x,y,.5 if ref=='C207' else 1,1 if ref=='C207' else .5,.5,'cap',cap('0402_1005Metric'),rot=90 if ref=='C207' else 0,group=group)
# C204/C205 use the same local pin-face fanout as the verified board nets.
add('C204','4.7uF 10V X7R - Murata GRM188Z71A475ME15D, VCC bypass',44,16,.8,1.6,.95,
    'cap',cap('0603_1608Metric'),rot=90,group='12V')
add('C205','100nF 50V X7R - TDK CGA2B3X7R1H104K050BB',44,13,.5,1,.55,
    'cap',cap('0402_1005Metric'),rot=90,group='12V')
# Controller VIN decoupling on back, close to pin 12 with dedicated vias.
add('C217','100nF 100V X7R - Murata GCJ188R72A104KA01D, controller VIN bypass',
    45.6,15.9,1.6,.8,.95,'cap',cap('0603_1608Metric'),side='B',group='12V')
# Parallel higher-capacitance VIN decoupling; DC bias must be qualified.
add('C219','1uF 100V X7T - Murata GRM188D72A105KE01D, VIN bypass candidate',
    45.6,17.6,1.6,.8,1.10,'cap',cap('0603_1608Metric'),side='B',group='12V')
# TI EVM differential Kelvin input filter; outer resistor pads remain
# unassigned until shunt and power copper are qualified.
add('R205','49.9 ohm 1% 0402 - U9 ISNS+ series filter',52,11.9,1,.5,.42,
    'res',res('0402_1005Metric'),side='B',group='12V')
add('R218','49.9 ohm 1% 0402 - U9 VOUT series filter',52,10.1,1,.5,.42,
    'res',res('0402_1005Metric'),side='B',group='12V')
add('C218','33pF 50V C0G - Murata GCM1555C1H330JA16D, differential sense filter',
    50.55,11,.5,1,.55,'cap',cap('0402_1005Metric'),side='B',rot=90,group='12V')
for ref,val,x,y,group in [
    ('R217','54.9k 1% 0402 - U9 RT, 396kHz nominal target',43.9,14.85,'12V'),
    ('R201','I2Cc SDA pull-up; value pending',-24,27,'EPR'),
    ('R202','I2Cc SCL pull-up; value pending',-24,31,'EPR'),
    ('R203','49.9k 1% 0402 - FB to VDDA, fixed 12V',41,15,'12V'),
    ('R206','U9 compensation resistor; value pending',41,22,'12V'),
]:
    add(ref,val,x,y,1,.5,.42,'res',res('0402_1005Metric'),rot=180 if ref=='R203' else 0,group=group)
for j,(x,y) in enumerate([(-45,37),(-40,40),(-36,41),(-32,41),(32,41),(35.6,37),(43,39),(46,40),(-26,-38),(-30,-38),(26,-38),(30,-38),(-5,31),(5,31)],1):
    group,role = (('PD_BIAS','EPR control') if j<=4 else ('USB_BIAS','USB4 / PD') if j<=8
                  else ('PCIE','Reference clock') if j<=12 else ('CONTROL','EC'))
    add(f'R{j}',role+' bias reserve / value TBD',x,y,1,.5,.42,'res',res('0402_1005Metric'),group=group)
for j,x in enumerate(range(-14,15,4),1):
    add(f'TP{j}','Test / debug pad - nets TBD',x,51,1,1,0,'metal','TestPoint/TestPoint_Pad_D1.0mm',side='B',group='CONTROL')
for j,(x,y) in enumerate([(-46,-47),(46,-47),(-47,43),(47,43)],1):
    add(f'H{j}','2.2mm reference mounting hole',x,y,4,4,0,'metal','MountingHole/MountingHole_2.2mm_M2',group='MECH')
peripherals(add)
for msg,x,y in [('STORAGE A',-28,-51),('STORAGE B',28,-51),('STORAGE C',0,-42.2),('96 GB LPDDR5X',14,25.5),('PD IN',-29,50.5),('USB4 / DP',26.5,49),('BAT BTB',-17,51),('SM128   HX470   P7',0,-52),('12V BUCK',47.4,5.2),('BOOT NVME',-38.2,-33.5),('CHARGE',-47.6,-1.5),('VDD  x3',34,-26),('PACK PATH',17,46.5),('PD PATH',-2,55)]:
    label(msg,x,y)
for msg,x,y in [('SM128-L50  BACK',0,43),('FP8   /   XY TRIAL',-2,-4),('LPDDR5X',0,21.5)]: label(msg,x,y,'B')
label('SOC x2  /  SR',-26,-26,size=.8)
label('PLACEMENT ONLY   -   NO FAB',0,-49,'B')
apply_buck12_control(B)
apply_charge_control(B)
from aon_control import apply as apply_aon_control
apply_aon_control(B)
from interlock_latch import apply as apply_interlock_latch
apply_interlock_latch(B)
from ce_control import apply as apply_ce_control
apply_ce_control(B)
from move_layout_a23 import apply as apply_a23
apply_a23(B,items)
from move_layout_a24 import apply as apply_a24
apply_a24(B,items)
from host12_a26 import apply as apply_host12_a26
apply_host12_a26(B,items)
from buck12_a27 import apply as apply_buck12_a27
apply_buck12_a27(B,items)
from move_btb_pitch import apply as apply_btb_pitch
apply_btb_pitch(B,items)
from tray_heatspread import apply as apply_tray_heatspread
apply_tray_heatspread(B)
from bulk12_a28 import apply as apply_bulk12_a28
apply_bulk12_a28(B,items)
from halfbridge_a29 import apply as apply_halfbridge_a29
apply_halfbridge_a29(B,items)
from clock_a30 import apply as apply_clock_a30
apply_clock_a30(B,items)
from clock_a31 import apply as apply_clock_a31
apply_clock_a31(B,items)
from buck12_a32 import apply as apply_buck12_a32
apply_buck12_a32(B,items)
from placement_a33 import apply as apply_placement_a33
apply_placement_a33(B,items)
p.SaveBoard(str(here/'SM128-mainboard.kicad_pcb'),B)
(here/'placement.json').write_text(json.dumps(dict(outline=outline,base_outline=base_outline,base_setback_mm=p7_ports.SETBACK,usb_tabs=[],usb_flush_lower_edge_y_mm=61.9,pcb_thickness_mm=1.6,board_top_z_candidate_mm=p7_ports.TOP,usb_axis_z_mm=p7_ports.CENTER,usb_arcs=usb_arcs,revision="HX470-P7",cpu_ballout_verified=False,cpu_geometry="FP8 stencil inference; TMP labels; no paste; DNP",port_mouth_y_mm=PORT_MOUTH_Y,components=items),indent=2)+'\n')

inventory(here,items)
p5_parts.review(here,items)
p7_ports.review(here,items)
print(len(items),'footprints',sum(i['pads'] for i in items),'pads',len(list(B.GetTracks())),'tracks')
