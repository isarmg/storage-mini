"""JAE SJ122944 rev.1, mounting-side view, mm. +Y towards connectors."""
import csv,json
from pathlib import Path
from p3_parts import Footprint

LIB='SM128_P7'
NAME='JAE_DX07BD24JJ4R1100_mid'
SETBACK=1.0
USB=json.loads((Path(__file__).resolve().parents[2]/"design.json").read_text())["usb_c"]
DATUM=USB["datum_y_mm"]
MOUTH=USB["trial_mouth_y_mm"]
TOP=25.10
CENTER=25.00
OPENING=tuple(USB["through_opening_mm"][k] for k in ("width","height","radius"))
CY=round(MOUTH-5.175,5)
PARTS={'J3':(NAME,'JAE DX07BD24JJ4R1100 / EPR 48V 5A input trial'),
       'J4':(NAME,'JAE DX07BD24JJ4R1100 / USB4 DP 40G trial 5V only')}

def save(root):
    folder=root/(LIB+'.pretty')
    folder.mkdir(exist_ok=True)
    f=Footprint(NAME,12.75,10.35,'smd')
    f.lines[1]='(descr "SJ122944 rev 1. Board cut defined in P7 layout. DNP") (attr smd exclude_from_pos_files exclude_from_bom dnp)'
    f.lines.pop()
    def y(v):return round(DATUM+v-CY,5)
    f.lines.append('(fp_circle (center -2.625 -5.55) (end -2.495 -5.55) (stroke (width 0.08) (type solid)) (fill none) (layer "F.Fab"))')
    for i in range(12):
        f.land(f'A{i+1}',-2.625+i*.5,y(-1.25),.27,.9)
        f.land(f'B{12-i}',-2.875+i*.5,y(.35),.27,.8)
    f.hole(-4.25,y(0),.85)
    f.lines.append(f'(pad "" np_thru_hole oval (at 4.25 {y(0)}) (size 1.15 0.85) (drill oval 1.15 0.85) (layers "*.Cu" "*.Mask"))')
    for s in (-1,1):
        f.shield(s*4.4,y(-1.625),2.1,1.35,1.5,.75)
        for dy,length in [(.1,1.5),(3.15,1.7),(5.85,1.7)]:
            f.shield(s*6.25,y(dy),1.35,round(length+.6,2),.75,length)
    f.write(folder)

def route(base):
    # Clockwise on F.Cu. Datum Y+1.05 is the cut back. Two R0.5 tool reliefs.
    out=[]; arcs=[]
    def top_y(x):
        return round(max(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(base,base[1:]+base[:1]) if a[0]!=b[0] and min(a[0],b[0])<=x<=max(a[0],b[0])),4)
    for a,b in zip(base,base[1:]+base[:1]):
        if a[1]<50 or a[0]<=b[0]:
            out.append(a)
            continue
        if not any(abs(a[0]-cx)<=7.50 for cx in (-38,38)):
            out.append(a)
        for cx in (38,-38):
            if a[0]>cx+7.50>=b[0]:
                if cx<0:out.append((-29.55,60.975))
                out.append((cx+7.5,top_y(cx+7.5)))
                for dx,dy in [(7.50,7.5),(4.7,7.5),(4.7,2.05),(4.7,1.05),
                              (-4.7,1.05),(-4.7,2.05),(-4.7,7.5),(-7.50,7.5)]:
                    pt=(round(cx+dx,4),round(61.9 if dy==7.5 else DATUM+dy,4))
                    if (dx,dy) in [(4.7,1.05),(-4.7,2.05)]:
                        arcs.append((out[-1],(round(cx+dx*5.2/4.7,4),round(DATUM+1.55,4)),pt))
                    out.append(pt)
                out.append((cx-7.5,top_y(cx-7.5)))
                if cx>0:out.append((29.55,60.975))
    assert len(arcs)==4
    # A24: fill the old central recess between the two mounting-ear ends.
    # Preserve both connector cutouts and their four native arcs exactly.
    i=out.index((30.5,61.9));j=out.index((-30.5,61.9))
    assert i<j and all(abs(x)<=30.5 for x,y in out[i:j+1])
    out=out[:i+1]+out[j:]
    return out,arcs

def review(root,items):
    with (root/'P7-ports.csv').open('w',encoding='utf-8-sig',newline='') as s:
        out=csv.writer(s,lineterminator='\n')
        out.writerow(['位号','型号','口面中心 X','口面 Y','轴线 Z','安装面 Z','定位孔基准 Y','通孔宽','通孔高','通孔 R','状态'])
        for q in sorted((i for i in items if i['ref'] in PARTS),key=lambda a:a['ref']):
            out.writerow([q['ref'],'DX07BD24JJ4R1100',q['x'],MOUTH,CENTER,TOP,DATUM,*OPENING,'横装沉板，禁装，未接网'])
