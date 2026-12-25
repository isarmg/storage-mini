"""Use actual courtyard rectangles to resolve detailed placement around retained power bodies."""
import pcbnew as p, pathlib,json,math
R=pathlib.Path(__file__).resolve().parent;B=p.LoadBoard(str(R/'DOCK-PD-POWER-A2.kicad_pcb'))
data=json.loads((R/'parts.json').read_text());P={a['ref']:a for a in data}
fixed={'U1','L1','Q1','Q2','Q3','Q4','R1','R2','C1','C2','C3','C4','C5','C6','J1','J2','J3','J4','J5','H1','H2','H3','H4'}
bounds={}
for f in B.GetFootprints():
 ref=f.GetReference();pos=f.GetPosition();b=f.GetCourtyard(p.F_CrtYd).BBox();assert b.GetWidth()>0,(ref,b)
 bounds[ref]=tuple(p.ToMM(q) for q in [b.GetX()-pos.x,b.GetY()-pos.y,b.GetRight()-pos.x,b.GetBottom()-pos.y])
def rect(ref,x,y):
 a,b,c,d=bounds[ref];return (x+a,y+b,x+c,y+d)
occ={n:rect(n,P[n]['x'],P[n]['y'])for n in fixed}
def fits(b):
 return b[0]>=.35 and b[1]>=.35 and b[2]<=74.65 and b[3]<=54.65 and all(b[2]+.17<=q[0]or b[0]-.17>=q[2]or b[3]+.17<=q[1]or b[1]-.17>=q[3]for q in occ.values())
# ICs and local bias first; then power caps, diodes and remaining passives. Min displacement, actual courtyard.
priority={'U2':0,'U3':0,'U4':0,'C15':1,'C16':1,'C17':1,'C18':1,'D1':1,'D2':1,'C34':1,'C35':1,'C37':1,'C36':1,'C25':1,'C19':1,'C20':1,'C21':1,'C22':1,'C23':1,'C24':1,'R7':1,'R8':1,'R9':1,'R10':1,'R30':1,'R31':1,'C7':2,'C8':2,'C9':2,'C10':2,'C11':2,'C12':2,'C13':2,'C14':2}
todo=sorted((n for n in P if n not in fixed),key=lambda n:(priority.get(n,4 if n.startswith('TP')else 3),-((bounds[n][2]-bounds[n][0])*(bounds[n][3]-bounds[n][1])),n))
out={}
for n in todo:
 x,y=P[n]['x'],P[n]['y'];best=None
 # Search <=15mm preferred, broad fallback. Continuous body coordinates are grid-adjusted only if needed.
 if fits(rect(n,x,y)):best=(x,y)
 else:
  cand=[]
  for i in range(-60,61):
   for j in range(-60,61):
    xx=round(x+i*.25,3);yy=round(y+j*.25,3);dist=i*i+j*j
    if dist>3600:continue
    cand.append((dist,abs(j),abs(i),xx,yy))
  for _,_,_,xx,yy in sorted(cand):
   if fits(rect(n,xx,yy)):best=(xx,yy);break
  if best is None:raise RuntimeError(n)
 occ[n]=rect(n,*best)
 if best!=(x,y):out[n]=list(best)
(R/'placement-overrides.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
