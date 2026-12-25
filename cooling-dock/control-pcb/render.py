#!/usr/bin/python3
"""Render the actual native PCB, with explicitly generic package-envelope models.
Do not claim actual supplier mechanical models. Source board remains unchanged.
"""
import pcbnew as p, pathlib,json,subprocess
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R/'DOCK-CTRL-A1.kicad_pcb'));ls={x['ref']:x for x in json.loads((R/'parts.json').read_text())}
models=R/'envelope-models';models.mkdir(exist_ok=True)
for f in B.GetFootprints():
 ref=f.GetReference();a=ls[ref];lib=a['footprint']
 if ref.startswith('H'):continue
 if ref.startswith('J'):
  n=int(lib.split('SM')[1][:2]);w=1.25*(n-1)+3.1;d=4.5;color='0.75 0.72 0.65'
 elif ref.startswith('R'):w,d=1,.5;color='0.15 0.13 0.12'
 elif ref.startswith('C'):w,d=(2,1.25) if '0805' in lib else (1,.5);color='0.65 0.51 0.35'
 elif ref.startswith('Q'):w,d=2.9,1.3;color='0.12 0.12 0.12'
 elif ref=='U1':w,d=7,7;color='0.10 0.10 0.11'
 elif ref in ('U2','U3'):w,d=3.8,4.1;color='0.10 0.10 0.11'
 elif ref=='U4':w,d=3,3;color='0.10 0.10 0.11'
 else:w,d=2,1.25;color='0.10 0.10 0.11'
 h=a['height'];name=f'{ref}.wrl';path=models/name
 scale=.3937007874
 path.write_text(f'#VRML V2.0 utf8\nTransform {{ translation 0 0 {h*scale/2} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry Box {{ size {w*scale} {d*scale} {h*scale} }} }} ] }}\n')
 m=p.FP_3DMODEL();m.m_Filename=str(path);f.Models().clear();f.Add3DModel(m);f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
temp=R/'render-only.kicad_pcb';p.SaveBoard(str(temp),B)
for name,side,rotate in [('front','top','0,0,0'),('iso','top','-35,0,22')]:
 subprocess.run(['kicad-cli','pcb','render','--output',str(R/('A1-'+name+'.png')),'--side',side,'--rotate',rotate,'--width','1400','--height','1100','--background','opaque',str(temp)],check=True)
temp.unlink()
