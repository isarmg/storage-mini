"""Candidate lands in the top views of the Amphenol drawings, dimensions in mm.
10181068 sheet 2: peg line at y=0. CME100561340131X sheet 2: GH at y=0.
Slots and thermal openings are routed in the board, not duplicated in the library.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE / "SM128_Drive.pretty"
M2 = "10181068-002RLF_M_Reverse"
E1 = "ME1005613401311_1C_Straddle"
DATA80 = "DF40TC_2p0_80DS_trial"
GOLD = (.88, .64, .24)
BLACK = (.075, .09, .12)
METAL = (.61, .65, .69)
M2_GND = (1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75)
M2_PWR = (2, 4, 12, 14, 16, 18, 70, 72, 74)


def pin_x(n):
    return 9.5 - n * .25


def smd(pin, x, y, w, h, side='F', paste=True):
    layers = ' '.join(f'"{side}.{k}"' for k in (['Cu', 'Mask', 'Paste'] if paste else ['Cu', 'Mask']))
    return f'(pad "{pin}" smd rect (at {x:g} {y:g}) (size {w:g} {h:g}) (layers {layers}))'


def hole(x, y, d):
    return f'(pad "" np_thru_hole circle (at {x} {y}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask"))'


def box(x, y, z, w, h, d, color=BLACK):
    # Local PCB y increases down, VRML y increases up.
    def coord(*v):
        return ' '.join(f'{i/2.54:.6f}' for i in v)
    rgb = ' '.join(map(str, color))
    return (f'Transform {{ translation {coord(x,-y,z)} children [ Shape {{ appearance Appearance {{ '
            f'material Material {{ diffuseColor {rgb} shininess 0.32 }} }} geometry Box {{ '
            f'size {coord(w,h,d)} }} }} ] }}')


def save(name, rect, pads, models=(), desc=''):
    x, y, w, h = rect
    lines = [f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu")',
             f'(descr "{desc}")', '(attr smd)' if pads else '(attr exclude_from_pos_files exclude_from_bom)',
             f'(fp_rect (start {x-w/2:g} {y-h/2:g}) (end {x+w/2:g} {y+h/2:g}) '
             '(stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))']
    for field, text, dy in [('Reference', 'REF**', -1), ('Value', name, 1)]:
        lines.append(f'(property "{field}" "{text}" (at 0 {dy*(h/2+1)}) (layer "F.Fab") '
                     '(effects (font (size 0.75 0.75) (thickness 0.12))))')
    if models:
        (HERE/'models'/f'{name}.wrl').write_text('#VRML V2.0 utf8\n' + '\n'.join(models)+'\n')
        lines.append(f'(model "${{KIPRJMOD}}/models/{name}.wrl" (offset (xyz 0 0 0)) '
                     '(scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
    (LIB/f'{name}.kicad_mod').write_text('\n'.join(lines+list(pads)+[')'])+'\n')


# Envelope sizes only. These parts have no inferred pin numbers or copper.
BLOCKS = {
    'BTB': (27, 6, 2.2), '12V': (8, 5, 2.5), 'BUCK': (7, 6, 1.5),
    'IND': (7, 7, 3), 'CLK': (5, 5, 1), 'ID': (3, 2, 1),
    'SW': (3, 3, 1), 'AUX': (6, 5, 2),
}


def data80():
    # Catalog DF40T 2.0mm receptacle, p12: 2x40, pitch 0.4,
    # pad width 0.20, overall row extent 3.78 / inner gap 2.38.
    # Physical pad IDs are location IDs only: no verified exact part
    # numbering, paste, net, or release to manufacture.
    pads = [smd(f'{row}{i+1:02}', -7.8+.4*i, y, .2, .7, paste=False)
            for row,y in [('A',1.54),('B',-1.54)] for i in range(40)]
    body = [box(0,0,.975,18.6,3.38,1.95)]
    body += [box(-7.8+.4*i,y,.1,.16,.62,.2,GOLD)
             for y in (-1.54,1.54) for i in range(40)]
    save(DATA80,(0,0,18.6,3.38),pads,body,
         "DF40TC(2.0)-80DS catalog geometry trial; contact position IDs only, DNP no paste")


def generate():
    LIB.mkdir(exist_ok=True)
    (HERE/'models').mkdir(exist_ok=True)
    pads = [smd(i, pin_x(i), .35 if i%2 else -2.05, .3, 1.1)
            for i in range(1, 76) if i not in range(59, 67)]
    pads += [hole(-11, 0, 1.2), hole(11, 0, 1.7)]
    pads += [smd('MP'+str(i), s*11.385, 4.97, 1.2, 2.75) for i,s in enumerate((-1,1),1)]
    # Simplified housing with a visible card mouth and two metal retainers.
    shell = [box(0, 1.7, .93, 23.8, 5.5, 1.86), box(0, 5.85, 1.57, 21, 3.68, .62),
             box(0, 4.8, -.44, 21, 5.78, .72)]
    shell += [box(s*11.38, 4.97, .54, .86, 2.5, 1.08, METAL) for s in (-1,1)]
    shell += [box(pin_x(i), -1.68, .12, .16, 1.4, .24, GOLD) for i in range(2,75,2) if not 59<=i<=66]
    save(M2, (0, 3.315, 23.8, 8.75), pads, shell, "10181068 p2 | peg datum | see PCB for aperture")
    save('Anchor_2280', (0,0,6.5,6.5),
         ['(pad "1" thru_hole circle (at 0 0) (size 6.5 6.5) (drill 4.2) (layers "*.Cu" "*.Mask"))'],
         desc="2280 end ring | plating and fastener TBD")
    pads = [smd(row+str(i), (i-14.5)*.6, 2.21, .35, 1.5, side)
            for row,side in [('B','F'), ('A','B')] for i in range(1,29)]
    pads += [hole(s*11.43,3.23,2.4) for s in (-1,1)]
    # 9 mm nominal envelope. Assume the mating plane is 0.30 below host mid-plane.
    mid = -1.93/2 - .3
    shell = [box(0,-4.46,mid+z,22.18,8.92,1.85) for z in (2.075,-2.075)]
    shell += [box(0,-1.7,mid,22.18,3.4,3)]
    for s in (-1,1):
        for z,d in [(2.3675,4.735),(-3.0975,2.335)]:
            shell.append(box(s*11.6,1.1,z,5.9,10.35,d))
    shell += [box((i-14.5)*.6,1.42,.15,.24,2.84,.3,GOLD) for i in range(1,29)]
    save(E1, (0,-1.32,29.1,15.2), pads, shell, "CME100561340131X X1 | B top | GH edge | board slots required")
    for kind,(w,h,z) in BLOCKS.items():
        color = {'IND': (.29,.32,.35), '12V': (.79,.79,.73)}.get(kind, BLACK)
        parts = [box(0,0,z/2,w,h,z,color)]
        if kind == 'BTB':
            parts += [box(0,0,z+.02,25,3.4,.04,METAL),box(0,0,z+.05,24,2.4,.04,BLACK)]
        save('TBD_'+kind,(0,0,w,h),[],parts,'SPACE ONLY - NO PINOUT')
    data80()
    save('Probe_1mm',(0,0,1,1),[smd(1,0,0,1,1,paste=False)])
