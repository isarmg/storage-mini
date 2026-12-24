"""Full outline, display-only assembly with the three data positions visible. No PCB writes."""
from pathlib import Path
import pcbnew as p,subprocess
R=Path(__file__).resolve().parents[1]
for name,refs,size,zoom,out in [('electrical/mainboard/SM128-mainboard.kicad_pcb',{'J1','J2','J8','J5','J6','J9','U27','U28','U56','C340','C341','C342','C343','R302','R305','RS1','C472','C482','C490','C491','C492','R472','R473','R474','R482','R483','R484','R491','R492','R493','R494'},(1800,1800),.84,'BTB30-populated.png'),('storage/pcb/SM128-M2.kicad_pcb',{'J10','J12','J13'},(1800,900),1.65,'BTB30-alternates.png')]:
    src=R/name;b=p.LoadBoard(str(src));dst=src.parent/'renders'/out;tmp=src.with_name('_btb30-preview.kicad_pcb')
    for f in b.GetFootprints():
        if f.GetReference() in refs:f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
    p.SaveBoard(str(tmp),b)
    try:subprocess.run(['kicad-cli','pcb','render','-w',str(size[0]),'-h',str(size[1]),'--zoom',str(zoom),'--background','opaque','--side','top','-o',str(dst),str(tmp)],check=True)
    finally:tmp.unlink(missing_ok=True);tmp.with_suffix('.kicad_pro').unlink(missing_ok=True)
