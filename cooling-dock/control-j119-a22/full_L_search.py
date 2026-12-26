"""Read-only A21 nominal J119 placement screen; all 290 existing footprints/copper otherwise fixed."""
import pcbnew as p, pathlib, json, math, sys, numpy as np
R=pathlib.Path(__file__).resolve().parent
D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import gap,dist,transform,rect,xy
B=p.LoadBoard(str(D/'control-j111-a21/DOCK-CENTRAL-J111-A21.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()}
P=json.loads((D/'control-j111-a21/parts.json').read_text());a={v['ref']:v for v in P}
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
courts=[];hp=[];hb=[];pad=[];tracks=[]
for r,f in F.items():
 if r=='J119':continue
 g=f.GetCourtyard(p.B_CrtYd if f.IsFlipped() else p.F_CrtYd)
 if not g.IsEmpty():
  if not f.IsFlipped():courts.append(rect(g.BBox()))
  if any(high(q.GetNetname())or(r=='U507' and q.GetNumber() in [str(x)for x in range(1,9)])for q in f.Pads()):hb.append(rect(g.BBox()))
 for q in f.Pads():
  if high(q.GetNetname())or(r=='U507' and q.GetNumber() in [str(x)for x in range(1,9)]):hp.append(rect(q.GetBoundingBox()))
  if q.IsOnLayer(p.F_Cu):pad.append(rect(q.GetBoundingBox()))
for t in B.GetTracks():
 if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
 elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
 else:continue
 q,u=xy(t.GetStart()),xy(t.GetEnd());tracks.append((q,u,rad))
B.BuildConnectivity();old=F['J119'];c=rect(old.GetCourtyard(p.F_CrtYd).BBox())
assert all(len([i for i in B.GetConnectivity().GetConnectedItems(q) if isinstance(i,p.PAD)])==1 for q in old.Pads() if q.GetNetCode())
oldsep=min(gap(c,v)for v in hb);oldpad=min(gap(rect(q.GetBoundingBox()),v)for q in old.Pads()for v in hp)
print('old high clearance',oldsep,oldpad,flush=True)
# conservative floor: A20 accepted 5.33 mm complete high body and 4.3625 mm high pad. Do not enter high island.
sensitivity='--existing-boundary' in sys.argv
family_arg='SH' if '--SH' in sys.argv else 'GH'
minbody=oldsep if sensitivity else max(5.33,oldsep);minpad=oldpad if sensitivity else max(4.3625,oldpad)
X,Y=np.meshgrid(np.arange(.5,106.25,.25),np.arange(.5,67.75,.25));X=X.ravel();Y=Y.ravel()
def mask_boxes(q,boxes,m,ok=None):
 ok=np.ones(len(X),bool) if ok is None else ok.copy()
 for r in boxes:
  i=np.flatnonzero(ok)
  if not len(i):break
  xx,yy=X[i],Y[i]
  v=np.hypot(np.maximum.reduce([r[0]-(xx+q[2]),xx+q[0]-r[2],np.zeros(len(i))]),np.maximum.reduce([r[1]-(yy+q[3]),yy+q[1]-r[3],np.zeros(len(i))]))
  ok[i]=v>=m-1e-9
 return ok
out={}
for family in (family_arg,):
 for typ in ('Horizontal','Vertical'):
  name=('JST_GH_'+('SM03B-GHS-TB' if typ=='Horizontal' else 'BM03B-GHS-TBT')+'_1x03-1MP_P1.25mm_'+typ) if family=='GH' else ('JST_SH_'+('SM03B-SRSS-TB' if typ=='Horizontal' else 'BM03B-SRSS-TB')+'_1x03-1MP_P1.00mm_'+typ)
  f=p.FootprintLoad('/usr/share/kicad/footprints/Connector_JST.pretty',name)
  f.SetPosition(p.VECTOR2I(0,0))
  for ang in (0,90,180,270):
   f.SetOrientationDegrees(ang);q=rect(f.GetCourtyard(p.F_CrtYd).BBox());pp=[rect(t.GetBoundingBox())for t in f.Pads()]
   ok=(X+q[0]>=.25)&(Y+q[1]>=.25)&(X+q[2]<=106.25)&(Y+q[3]<=67.75)&((X+q[0]>=70.25)|(Y+q[3]<=59.75))
   ok=mask_boxes(q,courts,.15,ok);ok=mask_boxes(q,hb,minbody,ok)
   for u in pp:
    ok=mask_boxes(u,pad,.2,ok);ok=mask_boxes(u,hp,minpad,ok)
   cand=[]
   for x,y in zip(X[ok],Y[ok]):
    ps=[(u[0]+x,u[1]+y,u[2]+x,u[3]+y)for u in pp]
    mind=min(dist(s,t,u)-rad for u in ps for s,t,rad in tracks)
    if mind<.2-1e-9:continue
    qq=(q[0]+x,q[1]+y,q[2]+x,q[3]+y)
    cand.append([float(x),float(y),ang,round(mind,6),round(min(gap(qq,v)for v in courts),6),round(min(gap(qq,v)for v in hb),6)])
   print(typ,ang,len(cand),flush=True)
   out[typ+str(ang)]=cand
(R/('full-L-'+family_arg+('-existing-boundary.json' if sensitivity else '-strict.json'))).write_text(json.dumps(dict(old_high_courtyard=oldsep,old_high_pad=oldpad,minbody=minbody,minpad=minpad,candidates=out),indent=2,sort_keys=True)+'\n')
