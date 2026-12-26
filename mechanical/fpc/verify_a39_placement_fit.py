"""Actual unchanged STEP shell/stack clearance, nominal and conservative body for C432 only."""
import pathlib,hashlib,json,zipfile,tempfile,subprocess,sys
import cadquery as cq
R=pathlib.Path(__file__).resolve().parents[2];H=R/'electrical/mainboard'
B=R/'mechanical/fpc/unified-bridge';O=H
shell_path=R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step'
hist_tmp=tempfile.TemporaryDirectory(prefix='a39-fit-history-')
hist=pathlib.Path(hist_tmp.name)
subprocess.run(['/usr/bin/python3',str(H/'place.py'),'--a38-only','--output',str(hist)],check=True,stdout=sys.stderr)
assert hashlib.sha256((hist/'placement.json').read_bytes()).hexdigest()=='3d89c0b1340cefe22bbc78233535a8831b9341bcec76d1c6ba205cc683f474b6'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
N='unified-copper-frames-full-stack.step'
with tempfile.TemporaryDirectory(prefix='a39-fit-') as td:
 with zipfile.ZipFile(B/'unified-bridge-CAD.zip') as z:
  assert z.testzip() is None
  f=pathlib.Path(td)/N;f.write_bytes(z.read(N))
  raw=z.read('STEP-SHA256SUMS').decode();expected={n:d for d,n in (x.split() for x in raw.splitlines())}
 assert sha(f)==expected[N]=='e82a2a69ce2dbd0f5a9ac98a8a118a49e6b3a26554d11d430ed1ed4ea231fa90'
 assembly=cq.Assembly.importStep(str(f));shell=cq.importers.importStep(str(shell_path)).solids().vals()[0]
 assert sha(shell_path)=='34c309b5cd0dacdd60dc4ef716f17e9652982f366cb75511cd9d1c4ea011c527'
 solids={'P7_shell_full':shell}
 for k,v in assembly.objects.items():
  if k.startswith(('unified_copper_frame','VC_nominal','PCM_bay','data_FPC','power_vertical','carrier_')) and v.obj is not None:solids[k]=v.obj.moved(v.loc)
 assert len(solids)==25
 boxes={k:v.BoundingBox() for k,v in solids.items()}
 def intersect(a,b):return all(getattr(a,i+'max')>=getattr(b,i+'min') and getattr(b,i+'max')>=getattr(a,i+'min') for i in 'xyz')
 results={}
 for label,p in [('A38',hist/'placement.json'),('A39',O/'placement.json')]:
  m=json.loads(p.read_text());c=next(x for x in m['components'] if x['ref']=='C432')
  assert (c['w'],c['d'],c['h'],c['side'])==(1,.5,.55,'B')
  front=m['board_top_z_candidate_mm'];back=front-m['pcb_thickness_mm'];x,y=c['x'],c['y'];h=c['h']
  # Candidate manufacturer max L/W 1.05/0.55 and H 0.55; same +0.2 mm XY envelope convention as A38.
  w,d=1.2,.7;zz=back-h
  q=cq.Solid.makeBox(w,d,h,cq.Vector(x-w/2,y-d/2,zz));qb=q.BoundingBox()
  hits={k:round(q.intersect(s).Volume(),8) for k,s in solids.items() if intersect(qb,boxes[k])}
  assert not any(hits.values())
  results[label]={'center_xy_mm':[x,y],'conservative_xyz_mm':[w,d,h],'z_span_mm':[zz,back],'nominal_battery_plane_z_mm':22,'nominal_rear_clearance_mm':round(zz-22,6),'AABB_possible_exact_STEP_intersection_mm3':hits}
print(json.dumps(dict(status='actual unchanged STEP collision check, not assembly tolerance/insulation verification',stack_sha256=expected[N],shell_sha256=sha(shell_path),actual_objects=len(solids),C432=results,manufacturing_qualified=False),indent=2))
