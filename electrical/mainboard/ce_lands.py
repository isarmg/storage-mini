"""NTS4172N, onsemi CASE419 Issue R (98ASB42819B), soldering land pattern."""
def save(folder):
    folder.mkdir(exist_ok=True)
    name='NTS4172N_CASE419'
    lines=[f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)',
           '(descr "Onsemi CASE 419 Issue R drawing 98ASB42819B; pin style 8")',
           '(fp_rect (start -1.65 -1.25) (end 1.65 1.25) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
           '(fp_rect (start -.675 -1.1) (end .675 1.1) (stroke (width 0.08) (type solid)) (fill none) (layer "F.Fab"))',
           '(fp_circle (center -.44 -.88) (end -.34 -.88) (stroke (width .08) (type solid)) (fill none) (layer "F.Fab"))']
    for n,x,y in [(1,-.95,-.65),(2,-.95,.65),(3,.95,0)]:
        lines.append(f'(pad "{n}" smd rect (at {x:g} {y:g}) (size .90 .70) (layers "F.Cu" "F.Mask" "F.Paste"))')
    (folder/f'{name}.kicad_mod').write_text('\n'.join(lines+[')'])+'\n')
