"""P6 side-entry upright connectors. Millimetres looking down on F.Cu.
Front opening at +Y. See P6.md for drawings and remaining fit checks.
"""
import csv
from p3_parts import Footprint

LIB='SM128_P6'
SETBACK=1.0
MOUTH=63.4
# model, value, rear dowel drill, front dowel to first contact centre, centre height
PARTS={
    'J3':('GCT_USB4200-03-A_flag','GCT USB4200-03-A / PD EPR 48V 5A input trial',1.20,1.025,5.05),
    'J4':('GSwitch_GT-USB-7092A_flag','G-Switch GT-USB-7092A / USB4 DP 40G signal trial, 5V only',1.10,1.055,5.06),
}


def save(root):
    folder=root/(LIB+'.pretty')
    folder.mkdir(exist_ok=True)
    for ref,(name,val,rear,offset,ch) in PARTS.items():
        f=Footprint(name,7.10,14.30,'through_hole')
        f.lines[1]=('(descr "P6 side entry flag trial; see P6.md. Not qualified.") '
                    '(attr through_hole exclude_from_pos_files exclude_from_bom dnp)')
        f.lines.pop()  # Replace default marker. A1 is at rear right.
        f.lines.append('(fp_circle (center 2.25 -5.1) (end 2.37 -5.1) '
                       '(stroke (width 0.08) (type solid)) (fill none) (layer "F.Fab"))')
        nose=7.15-5.50
        f.hole(0,nose,1.00)
        f.hole(0,nose-7.60,rear)
        for x in (-3,3):
            for y in (nose+.25,nose-7.85):
                f.shield(x,y,1,2.05,.6,1.65)
        for i in range(12):
            y=nose-offset-i*.50
            f.land(f'A{12-i}',1.1375,y,1.625,.25)
            f.land(f'B{i+1}',-1.1375,y,1.625,.25)
        f.write(folder)


def review(root,items,outline):
    with (root/'P6-ports.csv').open('w',encoding='utf-8-sig',newline='') as s:
        out=csv.writer(s,lineterminator='\n')
        out.writerow(['位号','选用候选','中心 X','中心 Y','口面 Y','轴高 Z','板边 Y','板边至端面','后定位孔直径','状态'])
        for q in sorted((i for i in items if i['ref'] in PARTS),key=lambda a:a['ref']):
            name,val,drill,ofs,height=PARTS[q['ref']]
            x=q['x']
            edge=max(y+(v-y)*(x-u)/(w-u) for (u,y),(w,v) in zip(outline,outline[1:]+outline[:1])
                     if min(u,w)<=x<=max(u,w) and u!=w)
            out.writerow([q['ref'],val,x,q['y'],MOUTH,round(25.05+height,3),round(edge,4),
                          round(MOUTH-edge,4),drill,'直焊竖口，禁装，未接网'])
