"""Amphenol 10185344-M2RHLF Gen5 Key M, Rev B original drawing sheets 1/3.
Datum Y=peg row, +Y toward mating card. No straddle or mid-mount aperture."""
import lands as L
NAME='10185344-M2RHLF_M_Topmount'
def pin_x(n):return -9.25+(n-1)*.25
def lands():
    # sheet3: pin1 rear row, pin2 front row, pad widths .30mm, length1.55mm.
    pads=[L.smd(i,pin_x(i),-5.275 if i%2 else 2.275,.3,1.55) for i in range(1,76) if not 59<=i<=66]
    pads.extend((L.hole(-10,0,1.15),L.hole(10,0,1.65)))
    pads.extend(L.smd('MP'+str(i),s*10.35,-4.5,1.2,2.75) for i,s in enumerate((-1,1),1))
    shell=[L.box(0,-1.9,1.025,21.85,7.6,2.05),L.box(0,1.15,.28,20.15,2.6,.56)]
    shell += [L.box(s*10.35,-4.5,.18,1.1,2.6,.36,L.METAL) for s in (-1,1)]
    shell += [L.box(pin_x(i),-5.275 if i%2 else 2.275,.09,.14,1.25,.18,L.GOLD) for i in range(1,76) if not 59<=i<=66]
    L.save(NAME,(0,-1.5,22.1,9.1),pads,shell,'Amphenol 10185344 rev B p3 exact land pattern; 2.3H top SMT; nominal housing')
