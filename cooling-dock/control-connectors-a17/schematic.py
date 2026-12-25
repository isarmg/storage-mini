#!/usr/bin/python3
"""Generate a native KiCad design-intent schematic using the explicit PCB net table.
Symbols are project-local graphical pinout views; not a qualified ERC library.
Each verified logical pin mapped; unused physical pins shown separately.
"""
import pathlib,json,uuid,pcbnew as p
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A17.kicad_pcb')); F={f.GetReference():f for f in B.GetFootprints()};P=json.loads((R/'parts.json').read_text())
def u(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'storage-mini/dock-control/'+s))
def q(s):return json.dumps(str(s),ensure_ascii=False)
def fx(h=False):return '(effects (font (size 1.0 1.0))'+(' (hide yes)' if h else '')+')'
def property(n,v,x,y,h=False):return f'(property {q(n)} {q(v)} (at {x} {y} 0) {fx(h)})'
def pin(n,x,y):
 return f'(pin passive line (at {x} {y} 0) (length 2.54) (name {q(n)} {fx()}) (number {q(n)} {fx()}))'
def txt(s,x,y):return f'(text {q(s)} (at {x} {y} 0) {fx()} (uuid {u(s)}))'
def lib(ref,pins):
 half=(len(pins)-1)*1.27; b=half+2.54
 return f'(symbol {q("DOCK:"+ref)} (pin_names (offset 0)) (exclude_from_sim no) (in_bom yes) (on_board yes) {property("Reference",ref[0],0,b+2.54)} {property("Value",ref,0,-b-2.54)} (symbol {q(ref+"_0_1")} (rectangle (start -2.54 {b}) (end 4.0 {-b}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol {q(ref+"_1_1")} '+''.join(pin(n,-5.08,half-i*2.54) for i,n in enumerate(pins))+'))'
sheet=u('sheet');libs=[];objs=[]
# Multi-column A1 raw schematic groups, no crossing wires. MCU actual official pins are recorded in parts table.
cols=[(55,36),(119,36),(183,36),(247,36),(311,36),(375,36),(439,36),(503,36),(567,36),(631,36),(695,36)]
idx=0; y=36;c=0
for a in P:
 ref=a['ref'];f=F[ref];padnames=sorted({z.GetNumber() for z in f.Pads() if z.GetNumber() and z.GetNumber()!='MP'},key=lambda n:(not n.isnumeric(),int(n) if n.isnumeric() else n))
 if not padnames:continue
 h=(len(padnames)-1)*1.27; height=2*h+13
 if y+height>790:c+=1;y=36
 x=cols[c][0];cy=y+h+4
 libs.append(lib(ref,padnames)); pins=''.join(f'(pin {q(n)} (uuid {u(ref+"_"+n)}))' for n in padnames)
 objs.append(f'(symbol (lib_id {q("DOCK:"+ref)}) (at {x} {cy} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {"yes" if a["dnp"] else "no"}) (uuid {u(ref)}) {property("Reference",ref,x+3,cy-h-4)} {property("Value",a["value"],x+5,cy+h+4)} {property("Footprint",a["footprint"],x,cy,True)} {pins} (instances (project "DOCK-CENTRAL-CONNECTORS-A17" (path "/{sheet}" (reference {q(ref)}) (unit 1)))))')
 for i,n in enumerate(padnames):
  px=x-5.08; py=cy-h+i*2.54
  if n in a['pins']:
   name=a['pins'][n];objs.append(f'(label {q(name)} (at {px} {py} 0) (effects (font (size 0.9 0.9)) (justify right bottom)) (uuid {u(ref+n+"label")}))')
  else:objs.append(f'(no_connect (at {px} {py}) (uuid {u(ref+n+"nc")}))')
 y+=height+5
s=f'(kicad_sch (version 20250114) (generator "dock_control_intent") (uuid {sheet}) (paper "A0") (title_block (title "Storage Mini dock A17 lid sensor nominal connector clearance") (rev "CONTROL-CONNECTORS-A17") (comment 1 "DNP partial low-voltage routing only; no manufacture; project-local pinout symbols")) (lib_symbols '+''.join(libs)+') '+''.join(objs)+')\n'
(R/'DOCK-CENTRAL-CONNECTORS-A17.kicad_sch').write_text(s)
