#!/usr/bin/python3
"""Conservative 0.25mm-grid placement screen, two unrouted resistors only."""
import pcbnew as p,pathlib,math,sys,json
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy,gap,transform,expand,ov
B=p.LoadBoard(str(D/'control-connectors-a16/DOCK-CENTRAL-CONNECTORS-A16.kicad_pcb'));F={f.GetReference():f for f in B.GetFootprints()}
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
refs=['R330','R331']
others={k:rect(f.GetCourtyard(p.F_CrtYd).BBox())for k,f in F.items()if not f.IsFlipped()and k not in refs}
pads=[rect(q.GetBoundingBox())for k,f in F.items()if k not in refs for q in f.Pads()if q.IsOnLayer(p.F_Cu)]
tr=[]
for t in B.GetTracks():
 if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
 elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
 else:continue
 tr.append((xy(t.GetStart()),xy(t.GetEnd()),rad))
highbody=[rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())for f in F.values()if any(high(q.GetNetname())for q in f.Pads())]
highpads=[rect(q.GetBoundingBox())for f in F.values()for q in f.Pads()if high(q.GetNetname())]
# J109, J110 full housing and conservative extra wire clearance, J111 pre-existing blocked corridor.
plugs=[(42.625,-5.925,49.375,4.775),(54.625,-5.925,61.375,4.775),(64.755,14.625,75.455,21.375)]
def search(ref):
 f=F[ref];ox,oy=xy(f.GetPosition());orig=rect(f.GetCourtyard(p.F_CrtYd).BBox());op=[rect(q.GetBoundingBox())for q in f.Pads()]
 # receiver pins must remain reasonably local; test point secondary.
 u=F['U306'];pin='3'if ref=='R330'else '6';uv=xy(next(q for q in u.Pads()if q.GetNumber()==pin).GetPosition())
 results=[]
 for i in range(191,271):
  x=i*.25
  for j in range(3,58):
   y=j*.25
   for ang in (0,90,180,270):
    q=transform(orig,ox,oy,0,x,y,ang)
    if q[1]<.25 or q[0]<.25:continue
    if any(gap(q,v)<.2-1e-8 for v in others.values()):continue
    # plug envelope clearance applies to courtyard too (conservative).
    if any(gap(q,v)<.2-1e-8 for v in plugs):continue
    rp=[transform(z,ox,oy,0,x,y,ang)for z in op]
    if any(gap(z,v)<.2-1e-8 for z in rp for v in pads):continue
    if any(dist(a,b,z)<rad+.2-1e-8 for z in rp for a,b,rad in tr):continue
    hb=min(gap(q,v)for v in highbody);hp=min(gap(z,v)for z in rp for v in highpads)
    pinpos=((rp[0][0]+rp[0][2])/2,(rp[0][1]+rp[0][3])/2)
    d=math.dist(pinpos,uv)
    results.append(dict(x=x,y=y,ang=ang,body=q,pads=rp,highbody=hb,highpad=hp,receiver=d,shift=math.hypot(x-ox,y-oy)))
 return results
A,B=map(search,refs);print('candidate counts',len(A),len(B),flush=True)
# preserve minimum per location, and also report relaxed absolute >15mm; no auto-adoption.
for mode,limits in [('preserve',[(22.77773,23.62594),(23.44232,24.27844)]),('absolute20',[(20,20),(20,20)]),('absolute18',[(18,18),(18,18)])]:
 pairs=[]
 for a in A:
  if a['highbody']<limits[0][0]-1e-5 or a['highpad']<limits[0][1]-1e-5:continue
  for b in B:
   if b['highbody']<limits[1][0]-1e-5 or b['highpad']<limits[1][1]-1e-5 or gap(a['body'],b['body'])<.2-1e-8:continue
   s=a['receiver']+b['receiver']+.2*(a['shift']+b['shift'])
   pairs.append((s,a,b))
 pairs.sort(key=lambda k:k[0])
 print(mode,'pairs',len(pairs),'best',json.dumps(pairs[:5]),flush=True)
