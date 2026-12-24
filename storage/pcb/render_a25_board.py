from pathlib import Path
import pcbnew as p,subprocess,shutil
H=Path(__file__).resolve().parent
src=H/'SM128-M2.kicad_pcb';preview=H/'_A25-render-only.kicad_pcb'
def render(file,out,side='top'):
 subprocess.run(['kicad-cli','pcb','render','-w','1800','-h','900','--zoom','1.75','--background','opaque','--side',side,'-o',str(H/'renders'/out),str(file)],check=True)
render(src,'A25-top.png');render(src,'A25-bottom.png','bottom')
b=p.LoadBoard(str(src))
for f in b.GetFootprints():
 if f.GetAttributes()&p.FP_DNP and f.GetReference() not in ('J12','J13'):
  f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
p.SaveBoard(str(preview),b)
try:
 render(preview,'A25-populated.png')
 shutil.copyfile(H/'renders/A25-populated.png',H/'M2.png')
finally:
 preview.unlink(missing_ok=True)
 preview.with_suffix('.kicad_pro').unlink(missing_ok=True)
