from pathlib import Path
R=Path(__file__).parent/'DOCK_PD.pretty'
def pad(n,x,y,w,d,l='"F.Cu" "F.Mask" "F.Paste"'):
 return f'(pad "{n}" smd rect (at {x} {y}) (size {w} {d}) (layers {l}))'
def make(name,w,d,cw,cd,pads,desc):
 (R/(name+'.kicad_mod')).write_text(f'''(footprint "{name}" (version 20241229) (generator "pcbnew") (layer "F.Cu") (attr smd)
(descr "{desc}")
(fp_rect (start {-w/2} {-d/2}) (end {w/2} {d/2}) (stroke (width .1) (type default)) (fill none) (layer "F.Fab"))
(fp_rect (start {-cw/2} {-cd/2}) (end {cw/2} {cd/2}) (stroke (width .05) (type default)) (fill none) (layer "F.CrtYd"))
(fp_text reference "REF**" (at 0 {-cd/2-.5}) (layer "F.SilkS") (effects (font (size 1 1) (thickness .15))))
(fp_text value "{name}" (at 0 {cd/2+.5}) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
'''+ '\n'.join(pads)+')\n')
ps=[]
# TI RRV0036A drawing p80: 0.60x0.25, 4.8/5.8 centers, EP3.6x4.6, paste72%.
for n in range(1,11):ps.append(pad(n,-2.4,-2.25+.5*(n-1),.6,.25))
for n in range(11,19):ps.append(pad(n,-1.75+.5*(n-11),2.9,.25,.6))
for n in range(19,29):ps.append(pad(n,2.4,2.25-.5*(n-19),.6,.25))
for n in range(29,37):ps.append(pad(n,1.75-.5*(n-29),-2.9,.25,.6))
ps.append(pad(37,0,0,3.6,4.6,'"F.Cu" "F.Mask"'))
for x in (-1.16,0,1.16):
 for y in (-1.845,-.615,.615,1.845):ps.append(pad('',x,y,1.03,.96,'"F.Paste"'))
make('TI_RRV0036A',5.1,6.1,5.9,6.9,ps,'TI RRV0036A land pattern numerical p80, 0.60x0.25 and 3.6x4.6 exposed pad, segmented 72 percent paste; thermal vias absent in unrouted study.')
ps=[]
for i,y in enumerate([-.975,-.325,.325,.975],1):ps.append(pad(i,-1.4,y,.6,.31))
for i,y in enumerate([.975,.325,-.325,-.975],5):ps.append(pad(i,1.4,y,.6,.31))
ps.append(pad(9,0,0,1.5,1.75,'"F.Cu" "F.Mask"'))
# Conservative central solderable EP; thermal fingers per drawing (same net, no vias) in candidate.
for x in (-.325,.325):
 for y in (-1.2875,1.2875):ps.append(pad(9,x,y,.23,.825,'"F.Cu" "F.Mask"'))
for x in (-.36,.36):ps.append(pad('',x,0,.67,1.55,'"F.Paste"'))
make('TI_DRB0008A',3.1,3.1,4,4,ps,'TI DRB0008A p36 numeric land; EP1.5x1.75 and same-net thermal fingers; verify stencil.')
