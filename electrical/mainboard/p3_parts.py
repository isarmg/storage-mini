"""P3 candidate lands, in mm, top view. Sources and assumptions in P3.md.
No net inferred from ball names. All dimensions relative to existing origins.
"""
from pathlib import Path
import csv

LIB='SM128_P3'
DRAM='Micron_DV_LFBGA315_12.4x15_P0.8x0.7'
SSD='Samsung_PM971_BGA291_16x20_P0.8'
PWM='Renesas_L52.6x6W_52_EP4.7'
LEFT='GCT_USB4210_16P_trial'
RIGHT='Witarea_W0028_24_FM1_S1_trial'
PARTS={
    'U4':(PWM,'RAA229139GNP#HA0 / SVI3 controller trial, SPS compatibility open'),
    'U26':(SSD,'Samsung PM971 KUS040202M-B000TMV / Gen3 x2 trial, 3 rails required'),
    'J3':(LEFT,'GCT USB4210-GF-A / DNP: 1.20 mm PCB specified, 1.60 mm board'),
    'J4':(RIGHT,'Witarea 85.W0028-24-FM1-S1 / DNP: check edge and chamber'),
    **{f'U{i}':(DRAM,'MT62F6G32D8DV-020D:B target / DV 315 trial, SKU ballout pending')
       for i in range(21,25)}
}
PENDING={'U1':'缺 HX470 FP8 正式球位、封装朝向与支持资料',
         'U8':'PS8835 仅确认 104 球和外形，缺球阵与空位图',
         'J7':'WP12-S006VA1-R15000 待 SJ131128 加强脚和焊盘图'}
# Both port centres and the enclosure remain fixed. Two short PCB tongues
# support plated pegs. The right candidate uses an earlier PCB termination
# than the vendor reference. Its insertion path must be checked separately.
TABS=[(38,5,60.1),(-38,4.6,59.1)]

def io_outline(base):
    out=[]
    for a,b in zip(base,base[1:]+base[:1]):
        out.append(a)
        for cx,half,y in TABS:
            if min(a[1],b[1])<50 or a[0]<=b[0]:continue
            for x in (cx+half,cx-half):
                if not a[0]>x>=b[0]:continue
                yy=round(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]),5)
                s=1 if x>cx else -1
                corner=[(x,yy),(x,y-.7),(x-.7*s,y)]
                out.extend(corner if s>0 else corner[::-1])
    return [pt for pt in out if not any(abs(pt[0]-cx)<half and 50<pt[1]<y-.7
                                         for cx,half,y in TABS)]

class Footprint:
    def __init__(self,name,w,h,attr='smd'):
        self.name=name
        self.lines=[f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu")',
                    f'(descr "P3 unassigned land trial. Read P3.md before use.") (attr {attr})']
        self.rect(w,h,'F.Fab')
        self.rect(w+.5,h+.5,'F.CrtYd')
        self.lines.append(f'(fp_circle (center {-w/2+.18} {-h/2+.18}) (end {-w/2+.30} {-h/2+.18}) '
                          '(stroke (width 0.08) (type solid)) (fill none) (layer "F.Fab"))')

    def rect(self,w,h,layer):
        self.lines.append(f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) '
                          f'(stroke (width 0.05) (type solid)) (fill none) (layer "{layer}"))')

    def land(self,num,x,y,w,h,shape='rect',layers='"F.Cu" "F.Mask" "F.Paste"',extra=''):
        self.lines.append(f'(pad "{num}" smd {shape} (at {x:g} {y:g}) (size {w:g} {h:g}) '
                          f'(layers {layers}) {extra})')

    def hole(self,x,y,d):
        self.lines.append(f'(pad "" np_thru_hole circle (at {x:g} {y:g}) (size {d} {d}) '
                          f'(drill {d}) (layers "*.Cu" "*.Mask"))')

    def shield(self,x,y,w,h,d,l):
        self.lines.append(f'(pad "SH" thru_hole oval (at {x:g} {y:g}) (size {w} {h}) '
                          f'(drill oval {d} {l}) (layers "*.Cu" "*.Mask"))')

    def write(self,folder):
        (folder/(self.name+'.kicad_mod')).write_text('\n'.join(self.lines+[')'])+'\n',encoding='utf8')

def save(root):
    folder=root/(LIB+'.pretty')
    folder.mkdir(exist_ok=True)
    # Micron DV package, Fig.7 bottom view reflected once for board top.
    f=Footprint(DRAM,12.4,15)
    rows=list('ABCDEFGHJKLMNPRTUVWY')+['AA']
    for j,row in enumerate(rows):
        for col in range(1,16):
            f.land(row+str(col),(col-8)*.8,(j-10)*.7,.38,.38,'circle',
                   extra='(solder_mask_margin 0.05)')
    f.write(folder)

    # PM971 rev 1.01 Fig.2 (top), including DNU/NC balls. No K6.
    f=Footprint(SSD,16,20)
    rows+=['AB','AC']
    for j,row in enumerate(rows):
        if row in ('A','B','AB','AC'):
            cols=(1,2,4,6,8,11,13,15,17,18)
        elif row in ('C','E','W','AA'):
            cols=range(1,19)
        elif row in ('D','Y'):
            cols=range(4,16)
        elif row=='F':
            cols=(4,5,6,14,15)
        elif row=='V':
            cols=(4,5,14,15)
        elif row in ('G','J','L','N','R','U'):
            cols=[i for i in range(1,19) if i not in (6,13)]
        else:
            assert row in ('H','K','M','P','T')
            cols=(4,5,7,8,9,10,11,12,14,15)
        for col in cols:
            f.land(row+str(col),(col-9.5)*.8,(j-11)*.8,.35,.35,'circle',
                   extra='(solder_mask_margin 0.05)')
    f.write(folder)

    # Renesas L52.6x6W QV0052AC rev 02. 6.30 mm outer, 5.20 inner.
    f=Footprint(PWM,6,6)
    for i in range(13):
        a=(i-6)*.4
        # Radius 0.10 on corner leads to maintain 0.20 PCB clearance.
        curve=dict(shape='roundrect',extra='(roundrect_rratio 0.5)') if i in (0,12) else {}
        f.land(i+1,-2.875,a,.55,.20,**curve)
        f.land(i+14,a,2.875,.20,.55,**curve)
        f.land(i+27,2.875,-a,.55,.20,**curve)
        f.land(i+40,-a,-2.875,.20,.55,**curve)
    f.land(53,0,0,4.7,4.7,layers='"F.Cu" "F.Mask"')
    for x in (-1.5,0,1.5):
        for y in (-1.5,0,1.5):
            f.land('',x,y,1.2,1.2,layers='"F.Paste"')
    f.write(folder)

    # Left flag port. Pinout viewed from component side, mouth facing +Y.
    # Front dowel at 63.4 - 6.30. Forward shell slot 0.70 behind it.
    f=Footprint(LEFT,6,14,'through_hole')
    nose=7-6.3
    for x in (-2.03,2.03):
        for y in (nose-.70,nose-6.80):
            f.shield(x,y,.9,1.5,.6,1.2)
    for y in (nose,nose-7.15):
        f.hole(0,y,.80)
    pins=(1,4,5,6,7,8,9,12)
    for i,pin in enumerate(pins):
        y=nose-.7-.28-5.2+(0,.8,1.55,2.25,2.95,3.65,4.4,5.2)[i]
        for side,x,n in [('A',.875,pin),('B',-.875,pins[7-i])]:
            # Shorten A12/B1 by .03 at the shield end only. This yields
            # .21 instead of .18 at the forward slot. Trial only, no fab.
            if i==7:x=.86 if x>0 else -.86
            f.land(side+str(n),x,y,1.02 if i==7 else 1.05,.45 if pin in (1,4,9,12) else .35,
                   'roundrect',extra='(roundrect_rratio 0.25)')
    f.write(folder)

    # Right flag port. Slots are centred 0.25 beyond the locator centres.
    f=Footprint(RIGHT,7.1,14.3,'through_hole')
    nose=7.15-5.5
    f.hole(0,nose,1.0)
    f.hole(0,nose-7.6,1.10)
    for x in (-3,3):
        for y in (nose+.25,nose-7.85):
            f.shield(x,y,1.0,2.05,.6,1.65)
    for i in range(12):
        y=nose-1.025-5.50+.5*i
        for s,x,n in [('A',1.1375,1+i),('B',-1.1375,12-i)]:
            f.land(s+str(n),x,y,1.625,.25)
    f.write(folder)

def review(root,items):
    lookup={a['ref']:a for a in items}
    assert {a['ref'] for a in items if not a['pads']}==set(PENDING)
    why={'U4':'待核实与功率级的 PWM、电流反馈和固件配置',
         'U26':'PM971 试排，需三路独立电源。不得直接换回 FerriSSD',
         'J3':'禁装。推荐板厚 1.20 mm，位置与孔型试排',
         'J4':'禁装。板边、均热板、插头路径和 USB4 通道待验证'}
    with (root/'P3-changes.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['位号','本次处理','器件','封装','X (mm)','Y (mm)','状态'])
        for ref in sorted(set(PARTS)|set(PENDING),key=lambda r:(r[0],int(r[1:]))):
            a=lookup[ref]
            out.writerow([ref,'机械占位' if ref in PENDING else '焊盘试排',
                          a['value'],a['pattern'],a['x'],a['y'],
                          PENDING.get(ref,why.get(ref,'DV 球阵已绘，待 24 GB 版本电气球表'))])
