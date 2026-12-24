"""Reopen exact updated full assembly and prior A26 corridor, cross-check new data vs old power geometry.
Power endpoints are still partial, not full manufactured cables.
"""
from pathlib import Path
import cadquery as cq,json
H=Path(__file__).resolve().parent
s=cq.Assembly.importStep(str(H/'BTB30-122-VC-three-bridge-stack.step'));o=cq.Assembly.importStep(str(H/'A26-front-power-corridors-partial.step'))
def geom(a,n):q=a.objects[n];return q.obj.moved(q.loc)
def vol(a,b):return round(a.intersect(b).Volume(),6)
def gap(a,b):return round(a.distance(b),6)
d=[geom(s,f'data_FPC_{i}') for i in (1,2,3)];p=[geom(o,f'power_vertical_and_bends_only_{i}') for i in (1,2,3)]
q=[[{'power':i+1,'data':j+1,'overlap_mm3':vol(a,b),'gap_mm':gap(a,b)} for j,b in enumerate(d)] for i,a in enumerate(p)];assert all(a['overlap_mm3']==0 and a['gap_mm']>0 for line in q for a in line)
h=[geom(s,'host_'+i) for i in ['J1','J8','J2']];sh=geom(s,'P7_open_section');host=[{'ref':r,'shell_gap_mm':gap(z,sh),'shell_overlap_mm3':vol(z,sh),'power_overlaps_mm3':[vol(z,a) for a in p]} for r,z in zip(('J1','J8','J2'),h)];assert all(a['shell_overlap_mm3']==0 and a['shell_gap_mm']>0 and not any(a['power_overlaps_mm3']) for a in host)
A=cq.Assembly(name='BTB30 A26 nominal front corridor; incomplete power flex ends')
for n,obj in o.objects.items():
 if obj.obj is None:continue
 a=s if n.startswith('data_FPC_') else o
 A.add(geom(a,n),name=n,color=obj.color)
path=H/'BTB30-front-power-corridors-partial.step';A.save(str(path))
r=cq.importers.importStep(str(path)).solids().vals();assert len(r)==53 and all(x.isValid() for x in r)
res={'updated_data_vs_original_power':q,'host_BTB_shell_and_power':host,'reopened_SOLIDs':len(r),'power_flex_end_transition_qualified':False,'manufacturing_tolerance_qualified':False}
(H/'btb30-power-corridor-fit.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
