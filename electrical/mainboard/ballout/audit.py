"""Audit Intel's public Panther Lake package workbook, never generate PCB copper."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import islice
from math import hypot
import json
from pathlib import Path
import re

from openpyxl import load_workbook

WORKBOOK_SHA = '7daf8479628d3a2142a572b6c1c4c6b0c12781d69cf5ff0d016f2a4f1714adea'
PDF_SHA = 'eba0afaa427100244877b0242ec33f284d45fbb4a526d9d21d3b89aaa09d6166'
SOURCE = 'https://cdrdv2-public.intel.com/872188/872188-002.pdf'
EXCEPTIONS = {'B7': '7', 'E5': '8'}
PORTS = {'A': 4, 'B': 4, 'C': 4, 'D': 8}

def require(condition, msg):
    if not condition:
        raise ValueError(msg)

def audit(path):
    require(sha256(path.read_bytes()).hexdigest() == WORKBOOK_SHA, 'Unverified workbook revision')
    w = load_workbook(path, read_only=True, data_only=True)
    try:
        raw = iter(w['Pinlist'].values)
        header = next(raw)
        require(tuple(header[:6]) == ('Ball #', 'Ball Name', 'Default IO Type', 'Interface', 'X Coordinate', 'Y Coordinate'), 'Pinlist heading')
        pins = {}
        for ball,name,io,interface,x,y,*_ in raw:
            if not isinstance(x,(float,int)) and not isinstance(y,(float,int)):
                continue
            require(isinstance(x,(float,int)) and isinstance(y,(float,int)) and isinstance(ball,str)
                    and re.fullmatch(r'[A-Z]{1,2}[1-9][0-9]?',ball) and ball not in pins, 'Invalid or duplicate pin')
            pins[ball] = (name,interface,float(x),float(y))
        hdr,*rows=islice(w['Ballmap'].values,57)
        names={f'{col}{r[0]}':name for r in rows for col,name in zip(hdr[1:],r[1:])
               if isinstance(col,str) and isinstance(name,str) and name.strip()}
        intro=w['Legal Disclaimer']['A7'].value
    finally:
        w.close()

    require(len(pins)==len(names)==2540 and set(pins)==set(names),'Pinlist vs Ballmap identifiers')
    require('BGA2114' in intro,'Workbook cover discrepancy changed; inspect source again')
    differences={k for k,name in names.items() if name!=pins[k][0]}
    require(differences==set(EXCEPTIONS),'Unreviewed aliases between sheets')
    for k,i in EXCEPTIONS.items():
        require(pins[k][0] == names[k]+f' (SRCCLKREQ{i}# supported on H484 only)', f'Unexpected note: {k}')
    points=sorted((r[2],r[3]) for r in pins.values())
    require(len(set(points)) == 2540, 'Duplicate coordinate')
    xs,ys=zip(*points)
    require((min(xs),max(xs),min(ys),max(ys))==(-24440,24440,-11940,11940),'Package spans do not match reference')
    pitch=1000
    for i,(x,y) in enumerate(points):
        for j in range(i+1,len(points)):
            rx,ry=points[j]
            if rx-x>=pitch:break
            if abs(ry-y)<pitch:pitch=min(pitch,hypot(rx-x,ry-y))
    require(pitch==620,'Minimum pitch differs from Intel Table 12')
    matrix=defaultdict(set)
    for name,interface,x,y in pins.values():
        lane=re.fullmatch(r'PCIE_([A-Z])([1-8])_(TX|RX)_([PN])(?:/.*)?',name or '')
        if not lane:continue
        g,i,d,p=lane.groups(); matrix[g,int(i)].add(d+'_'+p)
    require(set(matrix)=={(g,i) for g,n in PORTS.items() for i in range(1,n+1)}
            and all(p=={'TX_P','TX_N','RX_P','RX_N'} for p in matrix.values()),'PCIe pair completeness')
    summary={
        'official_pdf': SOURCE,
        'pdf_sha256': PDF_SHA,
        'workbook_sha256': WORKBOOK_SHA,
        'package_crosscheck': '50 × 25 mm, FCBGA2540, H-series; verify assembly-view handedness and PCB land dimensions separately',
        'cover_conflict': 'The introduction says 37.5 × 30.2 mm BGA2114. Actual sheets cross-check BGA2540 on both count and measured dimensions/pitch.',
        'verified_identifiers':len(pins),
        'distinct_centers':len(set(points)),
        'pin_name_exact_matches':len(pins)-len(differences),
        'annotation_only_differences':sorted(differences),
        'minimum_pitch_mm':pitch/1000,
        'center_span_mm':[(max(xs)-min(xs))/1000,(max(ys)-min(ys))/1000],
        'physical_pcie_lane_groups':PORTS,
        'root_port_limit_open':'H484 Figure 21 maps RP1 through RP12 by controller; Table 76 says max 9 devices. Do not assume the 10-target simultaneous topology is qualified.',
    }
    return summary,pins

def plot(path,pins):
    from PIL import Image, ImageDraw, ImageFont
    # This is workbook Cartesian orientation, NOT a top-view assembly conversion.
    preferred=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    f=lambda s:ImageFont.truetype(str(preferred),s)
    im=Image.new('RGB',(1460,900),'#f3f7fa')
    d=ImageDraw.Draw(im)
    d.text((108,50),'Intel 386H｜2,540 个原厂球位中心',font=f(43),fill='#132737')
    d.text((110,114),'872188-002 内嵌球位表 · 表格坐标视图',font=f(25),fill='#42626f')
    scale=24
    at=lambda x,y:(730+x*scale/1000,493-y*scale/1000)
    ls=at(-25000,12500);rs=at(25000,-12500)
    d.rounded_rectangle((*ls,*rs),radius=11,fill='#172734',outline='#4d697c',width=3)
    classes={'PCIe':'#56d4fb','DDR':'#f1a952','Power':'#788a9e','Other':'#e2eff3'}
    for name,inter,x,y in pins.values():
        group = 'PCIe' if (inter or '').startswith('PCIe') else ('DDR' if inter=='DDR Interface' else ('Power' if inter=='Power' else 'Other'))
        px,py=at(x,y); r=5.1 if group in ('DDR','PCIe') else 3.6
        d.ellipse((px-r,py-r,px+r,py+r),fill=classes[group])
    for x,group,label in ((112,'PCIe','PCIe'),(306,'DDR','DDR'),(499,'Power','电源 / 地'),(730,'Other','其他球位')):
        d.ellipse((x,827,x+15,842),fill=classes[group],outline='#42626f')
        d.text((x+24,817),label,font=f(24),fill='#162f43')
    d.text((958,818),'点径仅供查看，不是焊盘尺寸',font=f(22),fill='#42626f')
    im.save(path,optimize=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workbook',type=Path)
    p.add_argument('--image',type=Path)
    p.add_argument('--report',type=Path,required=True)
    a=p.parse_args()
    res,pins=audit(a.workbook)
    a.report.write_text(json.dumps(res,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    if a.image:plot(a.image,pins)
