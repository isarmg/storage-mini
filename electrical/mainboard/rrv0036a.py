"""TI BQ25756 RRV0036A nominal top-view lands (drawing 4226422/A)."""
from pathlib import Path

def save(folder):
    name = 'TI_RRV0036A'
    lines = [
        f'(footprint "{name}" (version 20241229) (generator pcbnew)',
        '(layer "F.Cu") (attr smd)',
        '(property "Reference" "REF**" (at 0 -3.8) (layer "F.SilkS") (effects (font (size .7 .7) (thickness .12))))',
        f'(property "Value" "{name}" (at 0 3.8) (layer "F.Fab") (effects (font (size .7 .7) (thickness .12))))',
        '(fp_rect (start -2.5 -3) (end 2.5 3) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center -2 -2.65) (end -1.9 -2.65) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))',
    ]

    def pad(number, x, y, w, h, layers, mask=''):
        lines.append(f'(pad "{number}" smd roundrect (at {x:g} {y:g}) (size {w:g} {h:g})'
                     f' (layers {layers}) (roundrect_rratio {.05/min(w,h):g}){mask})')

    terminal_layers = '"F.Cu" "F.Mask" "F.Paste"'
    mask = ' (solder_mask_margin .05)'
    for i in range(10):
        pad(1+i, -2.4, -2.25+i*.5, .6, .25, terminal_layers, mask)
        pad(19+i, 2.4, 2.25-i*.5, .6, .25, terminal_layers, mask)
    for i in range(8):
        pad(11+i, -1.75+i*.5, 2.9, .25, .6, terminal_layers, mask)
        pad(29+i, 1.75-i*.5, -2.9, .25, .6, terminal_layers, mask)
    pad(37, 0, 0, 3.6, 4.6, '"F.Cu" "F.Mask"', mask)
    for x in (-1.23, 0, 1.23):
        for y in (-1.74, -.58, .58, 1.74):
            pad('', x, y, 1.03, .96, '"F.Paste"')
    (Path(folder)/(name+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n')
