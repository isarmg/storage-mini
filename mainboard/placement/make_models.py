"""Create lightweight dimensional STEP solids; no reconstructed CPU balls or tiles."""
from pathlib import Path
import cadquery as cq

HERE=Path(__file__).resolve().parent
MODELS=HERE/'models'
MODELS.mkdir(exist_ok=True)

def box(x,y,z,dx=0,dy=0,dz=0):
    return cq.Workplane('XY').box(x,y,z,centered=(True,True,False)).translate((dx,dy,dz))

def save(name,parts):
    a=cq.Assembly(name=name)
    for i,(shape,color) in enumerate(parts):
        a.add(shape,name=f'body_{i}',color=cq.Color(*color))
    a.export(str(MODELS/(name+'.step')))

black=(.12,.14,.15)
silver=(.66,.69,.71)
provisional=(.54,.36,.19)
save('386H-Intel-mechanical-envelope',[(box(50,25,1.176),(.23,.36,.32))])
for name,w,h,z in (
 ('TI_DSE0006A',1.5,1.5,.8),('TI_DBV0006A',1.6,2.9,1.45),('TI_DDF0008A',1.6,2.9,1.1),
 ('TI_RSM0032B',4,4,1.),('TI_RUK0020B',3,3,.8),('TI_RRV0036A',5,6,1.),
 ('TI_RGY0024F',3.5,5.5,1.),('TI_RPW0010A',2,2,1.),('TI_RGE0024H',4,4,1.)):
    save(name,[(box(w,h,z),black)])
for name,w,h,z in [('R0603',1.6,.8,.56),('C0603',1.6,.8,.8),('C0805',2.,1.25,1.0),('R1206',3.2,1.6,.7),('C1206',3.2,1.6,1.1)]:
    end=w*.17
    color=(.18,.21,.24) if name.startswith('R') else (.65,.47,.28)
    save(name,[(box(w-2*end,h,z),color),(box(end,h,z,-(w-end)/2),silver),
               (box(end,h,z,(w-end)/2),silver)])
# These envelope colors distinguish components intentionally lacking production footprints.
for name,w,h,z in [('memory-reserve',12.4,15.,1.6),
                   ('rear-USB-C-reserve',4.1,6.,3.0),
                   ('lower-EDSFF-reserve',3.1,15.,4.0),
                   ('upper-FPC-reserve',3.0,8.75,.6)]:
    save(name,[(box(w,h,z),provisional)])

save('EPR-FET-reserve',[(box(5.15,6.0,1.1),provisional)])

for name,w,h,z,color in [
 ('MEC1723_WFBGA_SZ',9,9,.9,black), ('TI_RSL0048G',6,6,1.,black),
 ('SOIC-wide',5.3,5.3,2.,black), ('SOIC-narrow',3.9,4.9,1.75,black),
 ('PowerPAK-SO8',6.15,5.15,1.1,black), ('R2512',6.3,3.2,.8,silver),
 ('Choke-reserve',13.45,12.8,5.,provisional), ('RDN-reserve',3.5,4.5,2.1,provisional),
 ('BAT-harness-reserve',10,5,3.,provisional), ('VRM-reserve',12,10,1.5,provisional),
]:
    save(name,[(box(w,h,z),color)])
