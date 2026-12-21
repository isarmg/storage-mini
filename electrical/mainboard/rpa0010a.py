"""TI TPS56637 RPA0010A nominal land and 0.10 mm stencil example.

Top view, pin 1 at the upper left of the left bank; units mm.
The example drawing's parenthesized dimensions are references, not tolerances.
"""
from math import atan2, cos, pi, sin
from pathlib import Path

REGULAR = {
    '1':(-1.4,-.75,.6,.25),'2':(-1.4,-.25,.6,.25),
    '3':(-1.4,.25,.6,.25),'4':(-1.4,.75,.6,.25),
    '5':(-.93,1.4,.25,.6),'7':(.87,1.4,.25,.6),
    '10':(-.93,-1.4,.25,.6),
}
EP = {'6':(.375,.85,.25,1.7),'9':(-.205,-.65,.4,2.1)}
WINDOWS = {
    '6':[(.375,.375,.25,.75),(.375,1.325,.25,.75)],
    '9':[(-.205,-1.225,.4,.95),(-.205,-.075,.4,.95)],
}
# Page 29/30 drawing vectors resolve the reference rounding at x=.945/1.705
# (labels .95 and .56), and y=.375 (label .38). Pin 8 paste follows its copper.
COMB = [(.745,-1.7),(1.145,-1.7),(1.145,-.875),(1.705,-.875),
        (1.705,-.625),(1.145,-.625),(1.145,-.375),(1.705,-.375),
        (1.705,-.125),(1.145,-.125),(1.145,.125),(1.705,.125),
        (1.705,.375),(1.145,.375),(1.145,.4),(.745,.4)]
# Only these corners are rounded in TI's vector. Others deliberately stay sharp.
ROUNDED = {0,1,2,3,4,7,8,11,12,15}


def comb_points():
    """Approximate specified R.05 quarter circles to <0.00025 mm sagitta."""
    result=[]
    for i,(x,y) in enumerate(COMB):
        if i not in ROUNDED:
            result.append((x,y))
            continue
        def offset(neighbor):
            u,v=COMB[neighbor % len(COMB)]
            return ((0 if u==x else (.05 if u>x else -.05)),
                    (0 if v==y else (.05 if v>y else -.05)))
        dx,dy=offset(i-1)
        ex,ey=offset(i+1)
        cx,cy=x+dx+ex,y+dy+ey
        a,b=atan2(-ey,-ex),atan2(-dy,-dx)
        travel=(b-a+pi)%(2*pi)-pi
        result.extend((cx+.05*cos(a+travel*j/8),cy+.05*sin(a+travel*j/8))
                      for j in range(9))
    return result


def save(folder):
    name='TI_RPA0010A'
    lines=[f'(footprint "{name}" (version 20241229) (generator pcbnew)',
           '(layer "F.Cu") (attr smd)',
           '(property "Reference" "REF**" (at 0 -2.6) (layer "F.SilkS") (effects (font (size .7 .7) (thickness .12))))',
           f'(property "Value" "{name}" (at 0 2.6) (layer "F.Fab") (effects (font (size .7 .7) (thickness .12))))',
           '(fp_rect (start -1.5 -1.5) (end 1.5 1.5) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))',
           '(fp_circle (center -1.15 -1.15) (end -1.05 -1.15) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))']
    def rr(number, dimensions, layers, mask=''):
        x,y,w,h=dimensions
        return (f'(pad "{number}" smd roundrect (at {x} {y}) (size {w} {h})'
                f' (layers {layers}) (roundrect_rratio {.05/min(w,h)}){mask})')
    for n, dims in REGULAR.items():
        lines.append(rr(n,dims,'"F.Cu" "F.Mask" "F.Paste"',' (solder_mask_margin 0.07)'))
    for n,dims in EP.items():
        lines.append(rr(n,dims,'"F.Cu" "F.Mask"',' (solder_mask_margin 0.07)'))
        lines.extend(rr('',window,'"F.Paste"') for window in WINDOWS[n])
    points=' '.join(f'(xy {x-.945:.6f} {y:.6f})' for x,y in comb_points())
    for n,layers,mask in [('8','"F.Cu" "F.Mask"',' (solder_mask_margin 0.07)'),('','"F.Paste"','')]:
        lines.append(f'(pad "{n}" smd custom (at .945 0) (size .12 .12) (layers {layers}){mask}'
                     f' (options (clearance outline) (anchor rect)) (primitives (gr_poly (pts {points}) (width 0) (fill yes))))')
    (Path(folder)/(name+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n')
