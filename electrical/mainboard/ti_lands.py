"""Copper land patterns from TI's Example Board Layout pages, in PCB top view.

Center paste is segmented; thermal vias are intentionally deferred to stackup.
Pin order is explicit; LM5149 has pin 1 on the top side, not on the left.
"""
from pathlib import Path

# body W/H, pad pitch, left/right count, top/bottom count,
# horizontal/vertical land center span, land length/width, EP size, first left pin.
SPECS = {
    'TI_RSM0032B': (4, 4, .4, 8, 8, 3.85, 3.85, .55, .2, 2.8, 2.8, 1),
    'TI_RUK0020B': (3, 3, .4, 5, 5, 2.8, 2.8, .6, .2, 1.7, 1.7, 1),
    'TI_RGY0024F': (3.5, 5.5, .5, 10, 2, 3.3, 5.3, .6, .25, 2.1, 4.1, 2),
}

def copper(name):
    _, _, pitch, ns, nt, sx, sy, length, width, ex, ey, left = SPECS[name]
    cx, cy = sx/2, sy/2
    steps = lambda n: [(k-(n-1)/2)*pitch for k in range(n)]
    across = [-.75,.75] if name=="TI_RGY0024F" else steps(nt)
    num = 2*(ns+nt)
    sequence = [(x,y,w,h) for positions in (
        [(-cx,y,length,width) for y in steps(ns)],
        [(x,cy,width,length) for x in across],
        [(cx,y,length,width) for y in reversed(steps(ns))],
        [(x,-cy,width,length) for x in reversed(across)],
    ) for x,y,w,h in positions]
    return {**{str((i+left-1)%num+1):(x,y,w,h)
               for i,(x,y,w,h) in enumerate(sequence)},
            str(num+1):(0,0,ex,ey)}

def save(folder):
    folder=Path(folder); folder.mkdir(exist_ok=True)
    for name,spec in SPECS.items():
        w,h=spec[:2]; lands=copper(name)
        ep=str(len(lands))
        lines=[f'(footprint "{name}" (version 20241229) (generator pcbnew)',
               '(layer "F.Cu") (attr smd)',
               '(property "Reference" "REF**" (at 0 -3.8) (layer "F.SilkS") (effects (font (size 0.7 0.7) (thickness 0.12))))',
               f'(property "Value" "{name}" (at 0 3.8) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))',
               f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
               f'(fp_circle (center {-w/2+.35} {-h/2+.35}) (end {-w/2+.45} {-h/2+.35}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))']
        for number,(x,y,pw,ph) in lands.items():
            paste='' if number==ep else ' "F.Paste"'
            lines.append(f'(pad "{number}" smd roundrect (at {x:.4f} {y:.4f}) (size {pw} {ph}) (layers "F.Cu" "F.Mask"{paste}) (roundrect_rratio 0.18))')
        _,_,pw,ph=lands[ep]; nx=2 if pw>=2.5 else 1; ny=3 if ph>3 else (2 if ph>=2.5 else 1)
        for ix in range(nx):
            for iy in range(ny):
                x=(ix-(nx-1)/2)*pw/nx; y=(iy-(ny-1)/2)*ph/ny
                lines.append(f'(pad "" smd rect (at {x:.4f} {y:.4f}) (size {pw/nx*.8:.4f} {ph/ny*.8:.4f}) (layers "F.Paste"))')
        (folder/(name+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n')
