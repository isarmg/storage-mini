"""Vishay SiR606DP, PowerPAK SO-8 Single, source-linked land pattern 72599.
Copper dimensions use the inch-governing 72599 drawing (mm conversions
rounded to 0.0001 mm); independent segmented stencil, not vendor-qualified.
"""
from pathlib import Path
NAME='Vishay_SiR606DP_PowerPAK_SO8'
# In top view pins 1,2,3 S and 4 G on left. Pins 5–8 and exposed pad
# are physically one contiguous drain land. Number 5 denotes that common pad.
XLEFT=-3.302; XLEFT_IN=-2.032; XEP=-1.2192; XEP_R=2.5908; XRIGHT=3.302
YC=(-1.905,-.635,.635,1.905)
H=.6096; EP_H=3.9116; LEFT_L=1.27; RIGHT_L=1.016
# EP right extent is inside each tab, exact pad is polygon union.
# The top and bottom fingers extend slightly past the central pad.

def drain_polygon():
    pts=[(XEP,-EP_H/2),(XRIGHT-RIGHT_L,-EP_H/2),(XRIGHT-RIGHT_L,YC[0]-H/2),(XRIGHT,YC[0]-H/2)]
    for i,y in enumerate(YC):
        pts.append((XRIGHT,y+H/2))
        if i<len(YC)-1:
            pts.extend([(XEP_R,y+H/2),(XEP_R,YC[i+1]-H/2),(XRIGHT,YC[i+1]-H/2)])
    pts.extend([(XRIGHT-RIGHT_L,YC[-1]+H/2),(XRIGHT-RIGHT_L,EP_H/2),(XEP,EP_H/2)])
    return pts

def save(folder):
    folder=Path(folder);folder.mkdir(exist_ok=True)
    lines=[f'(footprint "{NAME}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)',
        '(descr "Vishay SiR606DP manufacturer drawing 72599 PowerPAK SO-8 Single; common drain 5–8" )',
        '(property "Reference" "REF**" (at 0 -3.2) (layer "F.SilkS") (effects (font (size .7 .7) (thickness .12))))',
        f'(property "Value" "{NAME}" (at 0 3.2) (layer "F.Fab") (effects (font (size .7 .7) (thickness .12))))',
        '(fp_rect (start -3.125 -2.63) (end 3.125 2.63) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center -2.54 -2.08) (end -2.40 -2.08) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -3.57 -2.90) (end 3.57 2.90) (stroke (width .05) (type solid)) (fill none) (layer "F.CrtYd"))']
    for n,y in enumerate(YC,1):
        lines.append(f'(pad "{n}" smd rect (at {(XLEFT+XLEFT_IN)/2:.4f} {y:.4f}) (size {LEFT_L:.4f} {H:.4f}) (layers "F.Cu" "F.Mask" "F.Paste") (solder_mask_margin .025) (solder_paste_margin -.025))')
    # The anchor is wholly under the central drain and its center is accessible
    # to the routing script. The polygon coordinates are relative to that anchor.
    xc=(XEP+XEP_R)/2
    pts=' '.join(f'(xy {x-xc:.4f} {y:.4f})' for x,y in drain_polygon())
    lines.append(f'(pad "5" smd custom (at {xc:.4f} 0) (size 1 1) (layers "F.Cu" "F.Mask") (solder_mask_margin .025) (options (clearance outline) (anchor rect)) (primitives (gr_poly (pts {pts}) (width 0) (fill yes))))')
    # 4 center windows, 4 outer terminal windows. 71.14% of drain copper area (proposal, not vendor-qualified).
    for x in (xc-.95,xc+.95):
        for y in (-.98,.98):
            lines.append(f'(pad "" smd rect (at {x:.4f} {y:.4f}) (size 1.65 1.65) (layers "F.Paste"))')
    for y in YC:
        lines.append(f'(pad "" smd rect (at 2.96 {y:.4f}) (size .55 .48) (layers "F.Paste"))')
    (folder/(NAME+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n')
