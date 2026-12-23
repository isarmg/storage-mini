"""TI example board layouts. Dimensions mm, top view. Thermal vias deferred."""
def save(folder):
    for name,n,pitch,span,length,width,outline in [
        ('DCU0008A',8,.5,3.1,.85,.30,(4.4,2.8)),   # SN74LVC1G74 p.23
        ('DDA0008B',8,1.27,5.4,1.55,.60,(7.5,5.5)), # LM5164 pp.29-30
        ('DRV0006A',6,.65,1.95,.45,.30,(2.7,2.35)), # TPS3808 DRV0006A drawing 4222173/D
        ('DCK0006A',6,.65,2.2,.90,.40,(3.4,2.5)), # SN74LVC2G17 DCK0006A drawing 4214835/D
        ('DRC0010R',10,.5,2.8,.60,.25,(3.9,3.55)), # TPS3430-Q1 pp.37-38
    ]:
        key = 'TI_'+name
        w,h = outline
        lines = [f'(footprint "{key}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)',
                 f'(fp_rect (start {-w/2} {-h/2}) (end {w/2} {h/2}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
                 f'(fp_circle (center {-w/2+.27} {-h/2+.27}) (end {-w/2+.37} {-h/2+.27}) (stroke (width 0.08) (type solid)) (fill none) (layer "F.Fab"))']
        def pad(idx,x,y,a,b,layers):
            lines.append(f'(pad "{idx}" smd roundrect (at {x:g} {y:g}) (size {a:g} {b:g}) '
                         f'(layers {layers}) (roundrect_rratio {.05/min(a,b):.8f}))')
        for i in range(n//2):
            y = (i-(n//2-1)/2)*pitch
            for j,x in [(1+i,-span/2),(n-i,span/2)]:
                pad(j,x,y,length,width,'"F.Cu" "F.Paste" "F.Mask"')
        if name=='DRV0006A':
            pad(7,0,0,1,1.6,'"F.Cu" "F.Mask"')
            for y in (-.45,.45):
                pad('',0,y,1,.7,'"F.Paste"')
        if name=='DDA0008B':
            pad(9,0,0,2.95,4.9,'"F.Cu"')
            pad('',0,0,2.71,3.4,'"F.Mask" "F.Paste"')
        if name=='DRC0010R':
            pad(11,0,0,1.65,2.4,'"F.Cu" "F.Mask"')
            for s in (-1,1):
                pad('',0,s*.63,1.5,1.06,'"F.Paste"')
                for t in (-1,1):
                    # Four tabs are continuous with the exposed copper pad.
                    pad(11,t*.25,s*1.4,.25,.60,'"F.Cu" "F.Mask"')
                    pad('',t*.25,s*1.53,.25,.34,'"F.Paste"')
        (folder/f'{key}.kicad_mod').write_text('\n'.join(lines+[')'])+'\n')
