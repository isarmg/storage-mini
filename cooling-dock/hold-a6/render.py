#!/usr/bin/python3
"""Native KiCad 3D render using labeled simplified body envelopes; not manufacturer STEP."""
import pcbnew as p,pathlib,json,subprocess,math
R=pathlib.Path(__file__).resolve().parent
for name,source in [('DOCK-AUX-HOLD-A6','parts.json')]:
 B=p.LoadBoard(str(R/(name+'.kicad_pcb')));P={a['ref']:a for a in json.loads((R/source).read_text())}
 D=R/'envelope-models'/name;D.mkdir(parents=True,exist_ok=True)
 for f in B.GetFootprints():
  a=P[f.GetReference()];w,d,h=a['w'],a['d'],a['h']
  if not h:continue
  if a.get('source_group')=='HOLD_A6':
   if a['ref'].startswith('C'):w=d=10.5
  elif a.get('angle',0)%180==90:w,d=d,w
  ref=a['ref'];c='0.12 0.12 0.13' if ref[0] in 'UQ' else '0.65 0.50 0.37' if ref[0]=='C' and h<5 else '0.60 0.62 0.64' if ref[0]=='C' or (ref=='J1' and 'PANEL' in name) else '0.77 0.74 0.66' if ref[0]=='J' else '0.28 0.28 0.29'
  S=.3937007874;fp=D/(ref+'.wrl')
  # Tall electrolytics use cylindrical body, exact bounding dimensions retained.
  if ref[0]=='C' and h>=5:
   n=36;pts=[(w*S/2*math.cos(2*math.pi*i/n),d*S/2*math.sin(2*math.pi*i/n),z) for z in (-h*S/2,h*S/2) for i in range(n)]
   faces=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[list(range(n-1,-1,-1)),list(range(n,2*n))]
   coords=', '.join(' '.join(f'{v:.8f}' for v in a) for a in pts);inds=', '.join(', '.join(map(str,a))+', -1' for a in faces)
   geo=f'IndexedFaceSet {{ coord Coordinate {{ point [ {coords} ] }} coordIndex [ {inds} ] solid FALSE }}'
  else:geo=f'Box {{ size {w*S} {d*S} {h*S} }}'
  fp.write_text(f'#VRML V2.0 utf8\nTransform {{ translation 0 0 {h*S/2} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c} }} }} geometry {geo} }} ] }}\n')
  m=p.FP_3DMODEL();m.m_Filename=str(fp);f.Models().clear();f.Add3DModel(m);f.SetAttributes(f.GetAttributes()&~p.FP_DNP)
 t=R/'render-only.kicad_pcb';p.SaveBoard(str(t),B)
 for suffix,rot in [('front','0,0,0'),('iso','-35,0,20')]:
  subprocess.run(['kicad-cli','pcb','render','--output',str(R/(name+'-'+suffix+'.png')),'--width','1500','--height','1100','--side','top','--rotate',rot,'--background','opaque',str(t)],check=True,stdout=subprocess.DEVNULL)
 t.unlink()
