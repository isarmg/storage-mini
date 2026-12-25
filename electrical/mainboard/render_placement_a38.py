"""Generate placement-review images from the actual KiCad board. DNP display only."""
from pathlib import Path
import tempfile,os,subprocess,hashlib
import pcbnew as p
H=Path(__file__).resolve().parent;src=H/'SM128-mainboard.kicad_pcb'
digest=hashlib.sha256(src.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='a38-render-') as td:
    root=Path(td)
    for k in ('config','cache','data'):
        (root/k).mkdir();os.environ['XDG_'+k.upper()+'_HOME']=str(root/k)
    temp=H/'_A38-placement-display-only.kicad_pcb'
    board=p.LoadBoard(str(src))
    for f in board.GetFootprints():f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
    p.SaveBoard(str(temp),board)
    try:
        for filename,side,rotate,zoom in [('A38-placement-front.png','top',None,'.84'),('A38-placement-back.png','bottom',None,'.84'),('A38-placement-iso.png','top','-38,0,25','.75')]:
            command=['kicad-cli','pcb','render','-w','1800','-h','1800','--zoom',zoom,'--background','opaque','--side',side,'--output',str(H/'renders'/filename)]
            if rotate:command+=['--rotate',rotate]
            subprocess.run(command+[str(temp)],check=True)
    finally:
        temp.unlink(missing_ok=True);temp.with_suffix('.kicad_pro').unlink(missing_ok=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==digest
