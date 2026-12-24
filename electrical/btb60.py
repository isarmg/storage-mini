"""Hirose DF40TC-60DS 1.5mm mated and matching -60DP. DNP location IDs only.

Manufacturer catalog DF40T pp.9,11. No logical pin assignment or paste.
Carrier uses 60DS; its FPC end uses 60DP. Host retained 120DS, opposite FPC end 120DP. Nominal generic envelope.
"""
from pathlib import Path
NAME='Hirose_DF40TC_60DS_P0p4_DNP'
PLUG='Hirose_DF40TC_60DP_P0p4_DNP'
LIB='SM128_BTB'
HOST120=(('J1',-28,-46,0),('J2',28,-46,0),('J8',0,-46,0))
DRIVES=(('J10',-28,-55.5,0),('J12',0,-55.5,0),('J13',28,-55.5,0))
def make(root,lib=LIB):
    root=Path(root); folder=root/(lib+'.pretty');folder.mkdir(exist_ok=True)
    (root/'models').mkdir(exist_ok=True)
    for name,w,d,h,wy,pw,ph in [(NAME,14.6,3.38,1.45,1.54,.20,.70),(PLUG,13.52,2.97,1.14,1.355,.23,.66)]:
        # DP PCB pattern 3.37 total and 2.05 inner gap: row center 1.355.
        text=[f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu")',
        '(descr "Hirose DF40T catalog physical trial; DNP; no paste or net")','(attr smd)',
        f'(fp_rect (start {-w/2} {-d/2}) (end {w/2} {d/2}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
        '(property "Reference" "REF**" (at 0 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))',
        '(property "Value" "DF40T" (at 0 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))']
        for row,y in [('A',wy),('B',-wy)]:
            for i in range(30):text.append(f'(pad "{row}{i+1:02}" smd rect (at {-5.8+.4*i:.3f} {y}) (size {pw} {ph}) (layers "F.Cu" "F.Mask"))')
        text.append(f'(model "${{KIPRJMOD}}/models/{name}.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        (folder/f'{name}.kicad_mod').write_text('\n'.join(text+[')'])+'\n')
        def box(x,y,z,w,d,h,rgb):
            t=' '.join(f'{v/2.54:.6f}' for v in (x,-y,z)); size=' '.join(f'{v/2.54:.6f}' for v in (w,d,h))
            return f'Transform {{ translation {t} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} }} }} geometry Box {{ size {size} }} }} ] }}'
        dark='0.075 0.09 0.12';gold='0.88 0.64 0.24'
        models=[box(0,0,.20,w,d,.4,dark)]
        for y in (-d/2+.35,d/2-.35):models.append(box(0,y,(h+.4)/2,w,.7,h-.4,dark))
        for x in (-w/2+.4,w/2-.4):models.append(box(x,0,(h+.4)/2,.8,d,h-.4,dark))
        for i in range(30):
            for y in (-wy,wy):models.append(box(-5.8+.4*i,y,.12,.16,.6,.24,gold))
        (root/'models'/f'{name}.wrl').write_text('#VRML V2.0 utf8\n'+'\n'.join(models)+'\n')
