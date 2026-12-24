"""Real KiCad render; populated view clears only A29 DNP flags on a temporary copy."""
from pathlib import Path
import pcbnew as p,subprocess
H=Path(__file__).resolve().parent
src=H/'SM128-mainboard.kicad_pcb';tmp=H/'_A29-render-only.kicad_pcb'
def render(path,name,side):
 subprocess.run(['kicad-cli','pcb','render','-w','1800','-h','1800','--zoom','0.84','--background','opaque','--side',side,'-o',str(H/'renders'/name),str(path)],check=True)
render(src,'A29-master12-top.png','top');render(src,'A29-master12-bottom.png','bottom')
b=p.LoadBoard(str(src));refs={'C503','C89','C90','C91','C92','C424','C425','C426','C427','J1','J2','J8','U9','QB1','QB2','L5','R501','R502','J5','J6','J9','U27','U28','U56','C340','C341','C342','C343','R302','R305','RS1','C472','C482','C490','C491','C492','R472','R473','R474','R482','R483','R484','R491','R492','R493','R494'}
for f in b.GetFootprints():
 if f.GetReference() in refs:f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
p.SaveBoard(str(tmp),b)
try:
 render(tmp,'A29-master12-populated.png','top');render(tmp,'A29-master12-populated-back.png','bottom')
finally:tmp.unlink(missing_ok=True);tmp.with_suffix('.kicad_pro').unlink(missing_ok=True)
