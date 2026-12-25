"""A36: candidate left EPR bypass, dead-battery links and local PD capacitors.
Native footprints only; all new candidates DNP, no copper routing or new nets."""
from pathlib import Path
import json,re
from placement_a35 import apply as apply_parts
H=Path(__file__).resolve().parent
def ceramic_model(w,d,h):
 def box(x,sx,col):
  z=h/2;v=lambda arr:' '.join(f'{a/2.54:.6f}' for a in arr)
  return f'Transform {{ translation {v((x,0,z))} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {col} shininess 0.35 }} }} geometry Box {{ size {v((sx,d,h))} }} }} ] }}'
 t=.5
 return '#VRML V2.0 utf8\n\n'+box(0,w-2*t,'0.74 0.59 0.4')+'\n'+box(-w/2+t/2,t,'0.68 0.7 0.72')+'\n'+box(w/2-t/2,t,'0.68 0.7 0.72')+'\n'
def prepare_libraries():
 folder=H/'SM128_A36.pretty';folder.mkdir(exist_ok=True)
 for n,new,m in [('C_0805_2012Metric','C0805_2012Metric_A36','cap_2_1.25_1.35.wrl'),('C_1210_3225Metric','C1210_3225Metric_A36','a36_cap_3.2_2.5_2.0.wrl')]:
  s=(Path('/usr/share/kicad/footprints/Capacitor_SMD.pretty')/(n+'.kicad_mod')).read_text()
  s=s.replace('(footprint "'+n+'"','(footprint "'+new+'"',1)
  s=re.sub(r'\(model "[^"]+"','(model "${KIPRJMOD}/models/'+m+'"',s)
  (folder/(new+'.kicad_mod')).write_text(s)
 (H/'models/a36_cap_3.2_2.5_2.0.wrl').write_text(ceramic_model(3.2,2.5,2.0))
def apply(board,items):
 rows=json.loads((H/'a36-placement-parts.json').read_text())
 return apply_parts(board,items,rows)
if __name__=='__main__':prepare_libraries()
