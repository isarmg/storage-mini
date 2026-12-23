"""P4 alternative land trials. Dimensions in mm, component-side view.
See P4.md for the exact drawings, dimensional choices and release blockers.
"""
import csv
from p3_parts import Footprint

LIB = 'SM128_P4'
PARTS = {
    'J7': ('Molex_2166560109_6plus4P_15A_mode',
           'Molex 2166560109 / trial only, power groups unconnected'),
    'U8': ('Diodes_PI2DPX2020_FLA32_EP',
           'PI2DPX2020FLAEX / DNP: linear redriver option only, NOT PS8835'),
}
# Keep the P3 installation budgets for FPC bends and high-speed routing.
BODY = {'J7': (5,2.3,.67), 'U8': (2.85,4.5,.70)}
COPPER = '"F.Cu" "F.Mask"'
PASTE = '"F.Paste"'


def footprint(ref, w, d):
    f = Footprint(PARTS[ref][0],*BODY[ref][:2])
    f.lines[1] = ('(descr "P4 trial only. See P4.md before use.") '
                  '(attr smd exclude_from_pos_files exclude_from_bom'
                  + (' dnp' if ref=='U8' else '') + ')')
    # The connector is symmetric, with no published pin-one mark.
    if ref == 'J7':
        f.lines.pop()
    f.rect(w,d,'Dwgs.User')
    return f


def polygon(f, number, x, y, points, layers):
    """Single polygon with a contained anchor, not a stack of rectangles."""
    xy = ' '.join(f'(xy {a-x:g} {b-y:g})' for a,b in points)
    f.land(number,x,y,.1,.1,'custom',layers,
           '(options (clearance outline) (anchor rect)) '
           f'(primitives (gr_poly (pts {xy}) (width 0) (fill yes)))')


def battery():
    # 2166560100-SD, sheet 2, combined power terminal and fitting nail.
    f = footprint('J7',14,6)
    f.rect(4.2,1.6,'Cmts.User')  # No exposed solder inside this window.
    for sy, row in [(-1,'A'),(1,'B')]:
        for i in range(3):
            x = (i-1)*.4
            f.land(row+str(i+1), x, sy*1.035, .20, .47, layers=COPPER)
            f.land('',x,sy*1.03,.19,.44,layers=PASTE)
        for sx,terminal in [(-1,'PL'),(1,'PR')]:
            # Local names describe only physical groups. No assigned polarity.
            def corner(x,y,w,h,dx,dy,nail=False,paste=False):
                a,b=x-w/2,x+w/2
                c,d=y-h/2,y+h/2
                pts = ([(a,c),(b,c),(b,d),(a+dx,d),(a,d-dy)] if nail else
                       [(a,c),(b-dx,c),(b,c+dy),(b,d),(a,d)])
                polygon(f,'' if paste else terminal,sx*x,sy*y,
                        [(sx*u,sy*v) for u,v in pts],PASTE if paste else COPPER)
            corner(1.46,1.06,1.50,.42,.14,.15)
            corner(2.40,.525,.46,.71,.15,.17,nail=True)
            corner(1.45,1.065,1.46,.37,.13,.14,paste=True)
            corner(2.41,.52,.41,.64,.16,.19,nail=True,paste=True)
    return f


def redriver():
    # DS43506 Rev 5-2 pp 5 and 34. PD-2268 bottom view mirrored once.
    f = footprint('U8',5,6.5)
    for i in range(11):
        f.land(1+i,-1.225,(i-5)*.4,.25,.20)
        f.land(17+i,1.225,(5-i)*.4,.25,.20)
    for i in range(5):
        f.land(12+i,(i-2)*.4,2.025,.20,.30)
        f.land(28+i,(2-i)*.4,-2.025,.20,.30)
    polygon(f,'EP',0,0,[(-.775,-1.25),(-.425,-1.6),(.775,-1.6),
                        (.775,1.6),(-.775,1.6)],COPPER)
    for x in (-.325,.325):
        for y in (-.96,0,.96):
            f.land('',x,y,.52,.8,layers=PASTE)
    return f


def save(root):
    folder=root/(LIB+'.pretty')
    folder.mkdir(exist_ok=True)
    for part in (battery(),redriver()):
        part.write(folder)


def review(root,items):
    reasons = {'U1':'缺 HX470 FP8 正式封装图和球表，保持无焊盘',
               'U8':'禁装。线性重驱动器备选，与 PS8835 不兼容，须验证通道与固件',
               'J7':'两组功率端未接网，需核对配对排线、方向、并接、绝缘与温升'}
    rows={a['ref']:a for a in items}
    assert {r for r,a in rows.items() if not a['pads']}=={'U1'}
    with (root/'P4-changes.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['位号','本次处理','器件','封装','X (mm)','Y (mm)','状态'])
        for ref in ('J7','U8','U1'):
            a=rows[ref]
            out.writerow([ref,'焊盘试排' if a['pads'] else '机械占位',a['value'],
                          a['pattern'],a['x'],a['y'],reasons[ref]])
