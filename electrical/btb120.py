"""Hirose DF40C-120DS 1.5mm mated and matching -120DP. DNP location IDs only.

Manufacturer catalog DF40, DF40C 120DS page 8 and 120DP page 14. No logical pin assignment or paste.
Carrier uses 120DS; its FPC end uses 120DP. Host retained 120DS, opposite FPC end 120DP. Nominal generic envelope.
"""
from pathlib import Path
import json
NAME='Hirose_DF40C_120DS_P0p4_DNP'
PLUG='Hirose_DF40C_120DP_P0p4_DNP'
LIB='SM128_BTB'
_design=json.loads((Path(__file__).resolve().parent.parent/'design.json').read_text())
PITCH=_design['shared_mainboard']['storage_data_btb_center_pitch_mm']
HOST120=(('J1',-PITCH,-55,0),('J2',PITCH,-55,0),('J8',0,-55,0))
DRIVES=(('J10',-PITCH,-55.5,0),('J12',0,-55.5,0),('J13',PITCH,-55.5,0))
assert _design['alternative_drive_boards']['m2']['three_data_btb_alternative_population']['center_pitch_mm']==PITCH
def make(root,lib=LIB):
    root=Path(root)
    folder=root/(lib+'.pretty')
    assert (folder/(NAME+'.kicad_mod')).is_file()
    (root/'models').mkdir(exist_ok=True)
    def box(x,y,z,w,d,h,rgb):
        t=' '.join(f'{v/2.54:.6f}' for v in (x,-y,z)); size=' '.join(f'{v/2.54:.6f}' for v in (w,d,h))
        return f'Transform {{ translation {t} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} }} }} geometry Box {{ size {size} }} }} ] }}'
    w,d,h=26.6,3.2,1.45
    dark='0.075 0.09 0.12';gold='0.88 0.64 0.24'
    models=[box(0,0,.20,w,d,.4,dark)]
    for y in (-d/2+.35,d/2-.35):models.append(box(0,y,(h+.4)/2,w,.7,h-.4,dark))
    for x in (-w/2+.4,w/2-.4):models.append(box(x,0,(h+.4)/2,.8,d,h-.4,dark))
    for i in range(60):
        for y in (-1.54,1.54):models.append(box(-11.8+.4*i,y,.12,.16,.6,.24,gold))
    (root/'models'/f'{NAME}.wrl').write_text('#VRML V2.0 utf8\n'+'\n'.join(models)+'\n')
