"""Non-production FP8 occupancy study. No pin assignments; see P5.md."""
import csv
from p3_parts import Footprint

LIB = 'SM128_P5'
NAME = 'FP8_1270_STUDY_NO_PINOUT_NO_PASTE'
PARTS = {'U1': (NAME,'AMD Ryzen AI 9 HX 470 / FP8 1270 trial - DNP, provisional XY, NO PINOUT')}


def candidate():
    # Geometric layout reconstructed in tenths of a millimetre, +Y down.
    xy=set()
    def line(y,*positions):
        for u in positions:
            for x in (u if isinstance(u,range) else [u]):
                for sx in (-1,1):
                    for sy in (-1,1):
                        xy.add((sx*x,sy*y))
    for y in range(0,33,8):
        line(y,range(5,106,10))
    for y,end in zip([40,48,56,64,72,80,87,94,101,105,109,113],
                     [110,120,120,130,140,150,150,160,165,160,155,150]):
        line(y,range(end%10,end+1,10))
    for i,start in enumerate((115,115,115,115,123,131,139,155,162,169)):
        if start<=155:line(10*i,range(start,156,8))
        if start<=162:line(10*i,162)
        line(10*i,169)
        if i<9:line(10*i,180,188)
        if i<8:line(10*i+5,176,184)
    line(85,176)
    line(93,188)
    line(103,178,188)
    line(113,168,178)
    return sorted(xy,key=lambda p:(p[1],p[0]))


def geometry():
    coords=candidate()
    if len(coords)!=1270:
        raise ValueError('Unexpected number of candidate land centres')
    return [(f'TMP{i:04}',x/10,y/10) for i,(x,y) in enumerate(coords,1)]


def save(root):
    folder=root/(LIB+'.pretty')
    folder.mkdir(exist_ok=True)
    f=Footprint(NAME,40,25)
    # Omit the generic pin-one marker. Neither keying nor signal order is known.
    f.lines.pop()
    f.lines[1]=('(descr "FP8 inferred stencil geometry. Temporary IDs only. '
                'No A1, no netlist, no paste. DO NOT FABRICATE.") '
                '(attr smd exclude_from_pos_files exclude_from_bom dnp)')
    for tmp,x,y in geometry():
        f.land(tmp,x,y,.35,.35,'circle','"F.Cu" "F.Mask"',
               '(solder_mask_margin 0.05)')
    f.write(folder)


def review(root,items):
    u,=[q for q in items if q['ref']=='U1']
    assert all(q['pads'] for q in items)
    assert u['rot']==0 and u['side']=='F'
    with (root/'FP8-study.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['trial_id','local_x_mm','local_y_mm','enclosure_x_mm',
                      'enclosure_y_mm','status'])
        for tmp,x,y in geometry():
            out.writerow([tmp,x,y,round(u['x']+x,2),round(u['y']+y,2),
                          'INFERRED_XY_ONLY_NO_PINOUT_DNP'])
    with (root/'P5-changes.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['位号','本次处理','器件','封装','X (mm)','Y (mm)','状态'])
        out.writerow(['U1','焊盘试排',u['value'],u['pattern'],u['x'],u['y'],
                      '禁装。钢网反推的 1270 个几何位置，未确认 A1、焊盘规格和电气球表，无锡膏。'])
