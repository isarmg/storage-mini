#!/usr/bin/python3
import pathlib,tempfile,shutil,subprocess,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent
def sem(a):
 b=p.LoadBoard(str(a));return sorted((f.GetReference(),f.GetValue(),str(f.GetFPID().GetLibItemName()),int(f.GetLayer()),tuple(f.GetPosition()),round(f.GetOrientationDegrees(),5),f.GetAttributes(),sorted((pad.GetNumber(),pad.GetNetname(),tuple(pad.GetPosition()),tuple(pad.GetSize()),round(pad.GetOrientationDegrees(),5))for pad in f.Pads())) for f in b.GetFootprints())
out={}
with tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp)
 shutil.copytree(R/'DOCK_PD.pretty',t/'DOCK_PD.pretty')
 for script,name in [('place.py','DOCK-PD-POWER-A1.kicad_pcb'),('panel.py','DOCK-PD-PANEL-A1.kicad_pcb'),('auxiliary.py','DOCK-AUX-3V3-A1.kicad_pcb')]:
  shutil.copy(R/script,t/script);subprocess.run(['/usr/bin/python3',str(t/script)],check=True)
  aa,bb=sem(R/name),sem(t/name);assert aa==bb,name
  out[name]={'native_semantic_footprint_pad_geometry_and_net_rebuild_exact':True,'footprints':len(aa),'note':'KiCad creates new UUIDs; no raw-byte claim.'}
(R/'rebuild.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
