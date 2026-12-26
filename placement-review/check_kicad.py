"""Run both DRC checks, compare A23 with the same libraries and verify endpoints."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from build import ROOT, PAIRS, A23, A25, DOCK, DOCK_NEW, read, write, dump

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cli",default="kicad-cli")
    args=parser.parse_args()
    def run(*cmd):
        subprocess.run([str(part) for part in cmd],check=True)
    def drc(pcb,report):
        run(args.cli,"pcb","drc","--format","json","-o",report,pcb)
    with tempfile.TemporaryDirectory() as td:
        temp=Path(td)
        for name,(_,dst) in PAIRS.items():
            drc(dst.with_suffix(".kicad_pcb"),ROOT/(name+"-drc.json"))
        # Compare the unedited A23 using the same resolved libraries in a disposable project.
        for p in A23.glob("*.kicad_*"):
            shutil.copyfile(p,temp/p.name)
        libs=read(A25/"fp-lib-table").replace("$"+"{KIPRJMOD}/../",A25.parent.as_posix()+"/")
        write(temp/"fp-lib-table",libs)
        drc(temp/(DOCK+".kicad_pcb"),temp/"before.json")
        run(args.cli,"sch","export","netlist","--format","kicadsexpr","-o",temp/"output.net",A25/(DOCK_NEW+".kicad_sch"))
        run(sys.executable,"-B",ROOT/"verify.py",temp/"output.net",temp/"before.json")
        data=json.loads(read(temp/"before.json"))
        dump(ROOT/"dock-a23-control.json",dict(version=data["kicad_version"],source=data["source"],
             violations=data["violations"],unconnected=len(data["unconnected_items"])))
        run(sys.executable,"-B",ROOT/"render.py")

if __name__=="__main__":
    main()
