#!/usr/bin/python3
"""Check merged native boards against all prior parts and explicitly enumerated replacements."""
import pcbnew as p,json,pathlib,re,collections
from build import groups,specs,netname,cleanref
from outline_geometry import rounded,RADIUS
R=pathlib.Path(__file__).resolve().parent;source=R.parent
out={}
for folder,(name,ox,oy,poly,gs) in specs.items():
 P=json.loads((R/folder/'parts.json').read_text());actual={x['ref']:x for x in P};assert len(actual)==len(P)
 B=p.LoadBoard(str(R/folder/(name+'.kicad_pcb')))
 seen=set();replacements=[];Moved=[]
 for g in gs:
  dr,fn,_,num,x,y=groups[g]
  for a in json.loads((source/dr/fn).read_text()):
   if g=='HOLD' and a['ref'] in ('C1','C2'):
    replacements.append(g+':'+a['ref']+' replaced by C611-C616');continue
   r=cleanref(a['ref'],num);b=actual[r];seen.add(r)
   assert b['source_ref']==a['ref'] and b['source_group']==g
   if g=='GATE' and a['ref']=='U2':
    assert b['pins']=={'1':'SOURCE_ENABLE','2':'GND','3':'GATE_OV_UV_OK','4':'SOURCE_ALLOWED','5':'PD_HOLD_3V3','6':'HOLD_READY'}
    replacements.append(g+':U2 became three-input gate')
   else:
    assert a['footprint']==b['footprint'];assert b['pins']=={k:netname(g,v)for k,v in a['pins'].items()},(g,a['ref'])
    if a['value']!=b['value']:replacements.append(f'{g}:{a["ref"]} {a["value"]} -> {b["value"]}')
   if a['x']+x!=b['gx'] or a['y']+y!=b['gy']:Moved.append(r)
 for a in P:
  if a['ref'] not in seen:assert a['source_group']=='NEW'
 segs=set();arcs=set()
 def xy(a):return (round(p.ToMM(a.x)+ox,4),round(p.ToMM(a.y)+oy,4))
 for d in B.GetDrawings():
  if d.GetLayer()!=p.Edge_Cuts:continue
  a=xy(d.GetStart());b=xy(d.GetEnd())
  if d.GetShape()==p.SHAPE_T_ARC:
   arcs.add((tuple(sorted((a,b))),xy(d.GetArcMid())))
   assert abs(p.ToMM(d.GetRadius())-RADIUS)<1e-4
  else:segs.add(tuple(sorted((a,b))))
 corners=rounded(poly)
 expsegs={tuple(sorted((tuple(b),tuple(corners[(i+1)%len(corners)][0]))))for i,(a,m,b) in enumerate(corners)}
 exparcs={(tuple(sorted((tuple(a),tuple(b)))),tuple(round(v,4)for v in m))for a,m,b in corners}
 assert segs==expsegs and arcs==exparcs,(segs,expsegs,arcs,exparcs)
 assert len(B.GetTracks())==len(B.Zones())==0 and all(f.GetAttributes()&p.FP_DNP for f in B.GetFootprints())
 out[folder]=dict(prior_parts_preserved_or_explicitly_replaced=len(seen),new_parts=len(P)-len(seen),prior_moves=Moved,explicit_replacements=replacements,actual_outline_segments_and_R1_arcs_match=True,zero_tracks_vias_zones=True,all_DNP=True)
# Logical cross-board names are intentional, not merely equal generic SW/FB symbols.
def names(folder):return {n for a in json.loads((R/folder/'parts.json').read_text()) for n in a['pins'].values()}
shared=names('central')&names('auxiliary')
assert shared=={'GND','CTRL_3V3','PD_HOLD_3V3','HOLD_12V','HOLD_READY','5V_RAW','SOURCE_ALLOWED'},shared
out['shared_harness_contracts']=sorted(shared)
(R/'integration-validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
