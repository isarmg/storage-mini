#!/usr/bin/python3
from pathlib import Path
R=Path(__file__).parent/'DOCK_SPR.pretty'
def make(name,body,ct,pads,description):
 w,d=body; cw,cd=ct
 (R/(name+'.kicad_mod')).write_text(f'''(footprint "{name}" (version 20241229) (generator "pcbnew") (layer "F.Cu") (attr smd)
(descr "{description}")
(fp_rect (start {-w/2} {-d/2}) (end {w/2} {d/2}) (stroke (width .1) (type default)) (fill none) (layer "F.Fab"))
(fp_rect (start {-cw/2} {-cd/2}) (end {cw/2} {cd/2}) (stroke (width .05) (type default)) (fill none) (layer "F.CrtYd"))
(fp_text reference "REF**" (at 0 {-cd/2-.5}) (layer "F.SilkS") (effects (font (size 1 1) (thickness .15))))
(fp_text value "{name}" (at 0 {cd/2+.5}) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
'''+ '\n'.join(pads)+')\n')
def pad(n,x,y,w,d,l='"F.Cu" "F.Mask" "F.Paste"',mask=''):
 return f'(pad "{n}" smd rect (at {x} {y}) (size {w} {d}) (layers {l}) {mask})'
ps=[]
# TI drawing 4228757/D p53, 0.6 x 0.25 nominal signal lands; separated rail die attach pads.
for n,y in enumerate([-2.25,-1.75,-1.25,-.25,.25,1.25,1.75,2.25],1):ps.append(pad(n,-2.9,y,.6,.25))
for n,x in enumerate([-2,-1.5,-1,0,.5,1,1.5,2],9):ps.append(pad(n,x,2.9,.25,.6))
for n,y in enumerate([1.75,1.25,.75,-.75,-1.25,-1.75],17):ps.append(pad(n,2.9,y,.6,.25))
for n,x in enumerate([2,1.5,1,.5,-1,-1.5,-2],23):ps.append(pad(n,x,-2.9,.25,.6))
# Land-pattern EPs: electrically distinct VIN, SW, PGND. No routing/thermal vias.
# Use mask-defined conservative central rectangle and same-net rectangular teeth to preserve isolation; not fab release.
for n,x,y,w,d in [(29,-1.4875,-1.642,1.725,2.316),(29,-2.4375,-2.084,.425,.916),(22,1.3375,-1.12,2.925,1.96),(22,2.65,-1.25,.5,1.75),(30,.037,1.308,3.125,1.584)]:
 ps.append(pad(n,x,y,w,d,'"F.Cu" "F.Mask"','(solder_mask_margin -.05)'))
for n,x,y,w,d in [('',-1.8,-1,.9,.85),('',-1.8,-2.2,.9,.85),('',-.9,-1,.6,.85),('',-.9,-2.2,.6,.85),('',.65,-1.12,1.2,1.5),('',2.05,-1.12,1.2,1.5),('',-.74,1.308,1.35,1.27),('',.81,1.308,1.35,1.27)]:ps.append(pad(n,x,y,w,d,'"F.Paste"'))
make('TI_RRX0029B_6x6_CANDIDATE',(6.1,6.1),(7,7),ps,'TI RRX0029B split VIN/SW/PGND land candidate; numerical rectangular decomposition; verify final mask/stencil with vendor; no production release.')
make('Coilcraft_XGL6060',(6.71,6.91),(7.3,7.5),[pad(1,-2.02,0,1.43,5.5),pad(2,2.02,0,1.43,5.5)],'Coilcraft XGL6060 document 1621-1, 4.04mm pad center spacing, 1.43x5.50mm pad.')
