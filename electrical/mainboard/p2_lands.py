"""HX470 P2. TI land-pattern examples, top view in mm. See P2.md.
Electrically common compound regions use overlapping, same-number primitives.
No thermal vias are implied by these unassigned footprints.
"""
def save(folder):
    def start(code,w,h):
        nonlocal name,lines
        name='TI_'+code
        lines=[f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)',
               f'(descr "TI {code} - unqualified placement trial, see P2.md")',
               f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
               f'(fp_circle (center {-w/2+.15} {-h/2+.15}) (end {-w/2+.24} {-h/2+.15}) (stroke (width 0.06) (type solid)) (fill none) (layer "F.Fab"))']
        a,b={'CSD95490Q5MC':(5,6),'DNH0008A':(3.3,3.3),'RQY0009A':(1.5,2.5),
             'RPW0010A':(2,2),'RXS0016A':(2.55,3.55),'DQA0010A':(1,2.5)}[code]
        lines.append(f'(fp_rect (start {-a/2} {-b/2}) (end {a/2} {b/2}) '
                     '(stroke (width 0.075) (type solid)) (fill none) (layer "F.Fab"))')
    def pad(num,x,y,w,h,lay='Cu Mask Paste'):
        ll=' '.join('"F.'+s+'"' for s in lay.split())
        lines.append(f'(pad "{num}" smd roundrect (at {x:g} {y:g}) (size {w:g} {h:g}) '
                     f'(layers {ll}) (roundrect_rratio {.05/min(w,h):.8f}))')
    def finish():
        (folder/(name+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n',encoding='utf8')
    name=lines=None
    # CSD95490Q5MC, SLPS669A pp.8-9. SW=6, VIN=7. Mask defines combs.
    start('CSD95490Q5MC',5.9,6.6)
    for sign in (-1,1):
        x=sign*2.35
        for i in range(5):
            pad(i+1 if sign<0 else 12-i,x,-2.5+.5*i,.7,.25)
        pad(6 if sign<0 else 7,x,1.25,.7,2.85,'Cu')
        for layer in ('Mask','Paste'):
            pad('',2.545*sign,1.25,.31,2.75,layer)
            for i in range(6):
                pad('',x,.5*i,.7,.25,layer)
    pad(13,0,0,3.3,5.4,'Cu Mask')
    for x in (-.8,.8):
        for y in (-1.98,-.66,.66,1.98):
            pad('',x,y,1.41,1.12,'Paste')
    finish()

    # CSD19538Q3A DNH0008A. Drain 5..8 and exposed metal 9 are
    # physically one copper island. Use terminal 5 for this shared drain.
    start('DNH0008A',4.2,3.9)
    pad(5,.3275,0,1.775,2.45,'Cu Mask')
    for i in range(4):
        y=(i-1.5)*.65
        pad(i+1,-1.55,y,.6,.3)
        pad(5,1.5075,y,.685,.3,'Cu Mask')
        pad('',1.55,y,.6,.3,'Paste')
    # First aperture centre is 0.208 mm left of the package axis (p.12).
    for x in (-.2075,.6975):
        for y in (-.6625,.6625):
            pad('',x,y,.705,1.125,'Paste')
    finish()

    # TPS62867, RQY0009A.
    start('RQY0009A',2.45,3.4)
    for i in range(3):
        pad((1,9,8)[i],(i-1)*.5,-1.175,.25,.55)
        pad(4+i,(i-1)*.5,1.175,.25,.55)
    for i,x,y in [(2,-.475,-.4),(3,-.475,.4),(7,.475,0)]:
        pad(i,x,y,.95,.2)
    finish()

    # TPS25947, RPW0010A. Split paste on the two central power lands.
    start('RPW0010A',2.95,2.95)
    for s in (-1,1):
        for i,y in enumerate((-.7,-.225,.225,.7)):
            pin=i+1 if s<0 else 10-i
            pad(pin,.9*s,y,.6,.3 if i in (0,3) else .25,'Cu Mask')
            if i in (0,3):
                pad(pin,.725*s,.875*(-1 if i==0 else 1),.25,.65,'Cu Mask')
            pad('',.9*s,y,.6,.275 if i in (0,3) else .25,'Paste')
            if i in (0,3):
                pad('',.7125*s,.875*(-1 if i==0 else 1),.225,.63,'Paste')
        pad(5 if s<0 else 6,.25*s,0,.3,2.4,'Cu Mask')
        for y in (-.65,.65):
            pad('',.25*s,y,.28,1.06,'Paste')
    finish()

    # TPS62870 low-voltage rail. RXS0016A, FCRLF, 16+EP.
    start('RXS0016A',3.55,4.55)
    for s in (-1,1):
        pin=1 if s<0 else 13
        pad(pin,s,-1.675,.25,.6)
        pad(pin,s*1.175,-1.5,.6,.25)
        for i in range(4):
            pad(2+i if s<0 else 12-i,1.175*s,-1+.5*i,.6,.25)
        pin=6 if s<0 else 8
        pad(pin,1.175*s,1.25,.6,.75,'Cu')
        pad(pin,s,1.65,.25,.65,'Cu')
        pad('',s,1.425,.25,1.10,'Mask Paste')
        for y in (1,1.5):
            pad('',1.175*s,y,.6,.25,'Mask Paste')
    for n in (14,15,16):
        pad(n,(15-n)*.5,-1.675,.25,.6)
    pad(7,0,1.675,1.25,.6,'Cu')
    pad('',0,1.5,1.25,.25,'Mask Paste')
    for x in (-.5,0,.5):
        pad('',x,1.675,.25,.6,'Mask Paste')
    pad(17,0,0,1.25,2.25,'Cu Mask')
    for y in (-.6,.6):
        pad('',0,y,1.2,1,'Paste')
    finish()

    # TPD4E02B04 DQA0010A, ESD on two pairs per package.
    start('DQA0010A',1.95,3.05)
    for i in range(5):
        for num,x in ((i+1,-.4175),(10-i,.4175)):
            pad(num,x,.5*(i-2),.565,.4 if i==2 else .2)
    finish()
