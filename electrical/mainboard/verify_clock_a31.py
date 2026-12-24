"""Exact old physical and assigned-net preservation; actual A31 supply readback."""
import pcbnew as p,math,collections as C,heapq,json,sys
from pathlib import Path
from verify_a29_rebuild import load,sha,drc,fp,ps,ts,pp,physical_exact
from verify_halfbridge_a29 import zone_key
from verify_master_a27 import edge
from verify_clock_a30_zone_order import anchors,net_intersection
from host12_a26 import xy,pos
from clock_a31 import G,V5,PG,ENABLE,PERMIT,VINPUT,SW,BOOT,FB,RT,DSG,DDA,IND,FUSE
REFS={'U57','U58','U59','F2','L17'}|{f'C{i}' for i in range(550,561)}|{f'R{i}' for i in range(540,547)}
def verify(b):
 f={x.GetReference():x for x in b.GetFootprints()}
 def pins(r):return {a.GetNumber():a.GetNetname() for a in f[r].Pads() if a.GetNumber()}
 expected={'U57':{'1':'CLK_A_3V3_LOCAL','2':'CLK_A_3V3_LOCAL','3':G,'4':G,'5':PG,'6':G,'7':V5,'8':V5,'9':G},'U58':{'1':'CLK_B_3V3_LOCAL','2':'CLK_B_3V3_LOCAL','3':G,'4':G,'5':PG,'6':G,'7':V5,'8':V5,'9':G},
 'U59':{'1':G,'2':ENABLE,'3':VINPUT,'4':RT,'5':FB,'6':PG,'7':BOOT,'8':SW,'9':G},
 'F2':{'1':'BUCK12_VIN','2':VINPUT},'L17':{'1':V5,'2':SW},
 'R540':{'1':V5,'2':FB},'R541':{'1':FB,'2':G},'R542':{'1':RT,'2':G},'R543':{'1':ENABLE,'2':G},'R544':{'1':ENABLE,'2':PERMIT},'R545':{'1':V5,'2':PG},'R546':{'1':PG,'2':G},
 'C550':{'1':V5,'2':G},'C551':{'1':'CLK_A_3V3_LOCAL','2':G},'C552':{'1':V5,'2':G},'C553':{'1':'CLK_B_3V3_LOCAL','2':G},'C554':{'1':G,'2':VINPUT},'C555':{'1':SW,'2':BOOT}}
 for r in ('C556','C557'):expected[r]={'1':VINPUT,'2':G}
 for r in ('C558','C559','C560'):expected[r]={'1':G,'2':V5}
 assert set(expected)==REFS
 for r,ns in expected.items():
  assert pins(r)==ns,(r,pins(r),ns);assert f[r].GetAttributes()&p.FP_DNP
 for r in ('U57','U58'):assert f[r].GetFPID().GetLibItemName()==DSG and 'TPS7A2133PQWDSGRQ1' in f[r].GetValue()
 assert f['U59'].GetFPID().GetLibItemName()==DDA and 'LMR38010FDDAR' in f['U59'].GetValue()
 assert f['L17'].GetFPID().GetLibItemName()==IND and 'SRP1038AA-330M' in f['L17'].GetValue()
 assert f['F2'].GetFPID().GetLibItemName()==FUSE and '470001' in f['F2'].GetValue()
 assert all(v in f[r].GetValue() for r,v in [('R540','100k'),('R541','24.9k'),('R542','64.9k'),('R543','100k'),('R544','10k'),('R545','47k'),('R546','100k')])
 assert [(r,n) for r in f for n,v in pins(r).items() if v==PERMIT]==[('R544','2')]
 assert not any(t.GetNetname()==PERMIT for t in b.GetTracks())
 for r,n in [('U10','48'),('U11','48')]:assert pins(r)[n].endswith('PD_N')
 assert not any(t.GetNetname()==SW and (isinstance(t,p.PCB_VIA) or t.GetLayer()!=p.F_Cu) for t in b.GetTracks())
 for dx in (-.65,.65):
  for dy in (-.9,.9):
   v,=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetPosition()==xy(25+dx,27+dy)]
   assert v.GetNetname()==G and v.GetFillingMode()==p.FILLING_MODE_FILLED and v.GetCappingMode()==p.CAPPING_MODE_CAPPED
 for r in ('U57','U58'):
  assert f[r].GetLayer()==p.B_Cu
  x,y=pos(f[r].GetPosition())
  for dy in (-.45,.45):
   v,=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetPosition()==xy(x,y+dy)]
   assert v.GetNetname()==G and v.GetFillingMode()==p.FILLING_MODE_FILLED and v.GetCappingMode()==p.CAPPING_MODE_CAPPED
  for a in f[r].Pads():
   if a.GetNumber() and a.GetNumber()!='9':
    w,h=(p.ToMM(a.GetSize().x),p.ToMM(a.GetSize().y));assert abs(w-.5)<1e-6 and abs(h-.25)<1e-6
 for a in f['U59'].Pads():
  if a.GetNumber() and a.GetNumber()!='9':assert abs(p.ToMM(a.GetSize().x)-1.55)<1e-6 and abs(p.ToMM(a.GetSize().y)-.6)<1e-6
 return f
def route_r(b,f,net,start,end):
 # Conditional 18um Cu, 100C, 25um via plating, actual route topology.
 # Same-plane parallel copper is ignored conservatively; computed shortest route only.
 rho=1.724e-8*(1+.00393*80); graph=C.defaultdict(list);layers=[p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.In7_Cu,p.In8_Cu,p.B_Cu]
 def e(a,c,v):graph[a].append((c,v));graph[c].append((a,v))
 def key(q,l):return (q.x,q.y,l)
 for t in b.GetTracks():
  if t.GetNetname()!=net:continue
  if isinstance(t,p.PCB_VIA):
   v=t.GetPosition();rr=rho*.0016/(math.pi*p.ToMM(t.GetDrillValue())*.001*25e-6)
   for l in layers:
    if l!=p.F_Cu:e(key(v,p.F_Cu),key(v,l),rr)
  else:
   rr=rho*(p.ToMM(t.GetLength())/1000)/(p.ToMM(t.GetWidth())/1000*18e-6)
   e(key(t.GetStart(),t.GetLayer()),key(t.GetEnd(),t.GetLayer()),rr)
 def node(r,n):
  q,=[a for a in f[r].Pads() if a.GetNumber()==str(n)]
  return key(q.GetPosition(),f[r].GetLayer())
 a=node(*start);z=node(*end);best={a:0};queue=[(0,a)]
 while queue:
  c,u=heapq.heappop(queue)
  if u==z:return c
  if c>best[u]:continue
  for v,r in graph[u]:
   d=c+r
   if d<best.get(v,math.inf):best[v]=d;heapq.heappush(queue,(d,v))
 return None
def main():
 old,new,dr,*args=sys.argv[1:];a,b=map(load,(old,new));drc(dr);f=verify(b)
 af={z.GetReference():z for z in a.GetFootprints()};assert set(f)-set(af)==REFS
 assert all(fp(z)==fp(f[r]) for r,z in af.items())
 at=C.Counter(map(ts,a.GetTracks()));bt=C.Counter(map(ts,b.GetTracks()));assert not at-bt and edge(a)==edge(b)
 az={zone_key(z):z for z in a.Zones()};bz={zone_key(z):z for z in b.Zones()};assert az.keys()<=bz.keys() and len(bz)-len(az)==3
 oldplanes=[]
 for k,z in az.items():
  n=bz[k];assert z.GetAssignedPriority()==n.GetAssignedPriority()
  if z.GetIsRuleArea():continue
  aa=z.GetFilledArea()/1e12;bb=n.GetFilledArea()/1e12
  oa=anchors(a,z);na=anchors(b,n);assert oa<=na,(z.GetNetname(),oa-na)
  net_intersection(b,n)
  if aa:assert bb/aa>.99,(z.GetNetname(),aa,bb)
  oldplanes.append(dict(net=z.GetNetname(),layer=a.GetLayerName(z.GetLayer()),origin=pp(z.GetPosition()),old_mm2=aa,new_mm2=bb,old_contact_anchors_preserved=len(oa),new_anchor_additions=len(na-oa),priority=z.GetAssignedPriority()))
 newplanes=[]
 for k in bz.keys()-az.keys():
  z=bz[k];assert z.GetNetname()==G and z.IsFilled() and z.GetFilledPolysList(z.GetLayer()).OutlineCount()==1;net_intersection(b,z)
  newplanes.append(dict(net=G,layer=b.GetLayerName(z.GetLayer()),origin=pp(z.GetPosition()),area_mm2=z.GetFilledArea()/1e12,contact_anchors=len(anchors(b,z)),priority=z.GetAssignedPriority()))
 assert {q['layer']:q['priority'] for q in newplanes}=={'In8.Cu':1,'In1.Cu':0,'B.Cu':0}
 routes={}
 for net,start,end,i in [(V5,('L17',1),('U57',7),.175),(V5,('L17',1),('U58',7),.175),('CLK_A_3V3_LOCAL',('U57',1),('U10',38),.087),('CLK_B_3V3_LOCAL',('U58',1),('U11',38),.087)]:
  r=route_r(b,f,net,start,end)
  routes[str(start)+'→'+str(end)]=dict(net=net,conditional_18um_100C_copper_route_R_ohm=r,conditional_drop_V=r*i if r is not None else None)
 out=dict(parent='173dfd495d6a00ffb9f45aa1cc9df7a137ce3b04',old_sha256=sha(old),new_sha256=sha(new),old_footprints_exact=len(af),old_assigned_pad_objects_exact=sum(bool(q.GetNetCode()) for f0 in af.values() for q in f0.Pads()),old_copper_exact=sum(at.values()),new_footprints=len(f),new_pads=sum(q.GetPadCount() for q in f.values()),new_copper_count=sum(bt.values()),new_copper_delta=sum((bt-at).values()),vias=sum(isinstance(x,p.PCB_VIA) for x in b.GetTracks()),old_zone_outlines_and_priority_exact=True,old_planes=oldplanes,new_ground_planes=sorted(newplanes,key=lambda x:x['layer']),conditional_route_voltage_loss=routes,all_actual_cross_net_zone_intersections_zero=True,DRC_violations=0,DRC_unconnected=0,hardware_powerup_qualified=False)
 if args:
  c=load(args[0]);drc(args[1]);verify(c)
  out['source_rebuild_physical_exact']=physical_exact(b,c)
  # Fill-order differences are a separate audit, not a candidate DRC relaxation.
  cz={zone_key(z):z for z in c.Zones()};delta=[]
  allowed={('TRAY12_SRC',(30.,-55.25)):(.06,.0008),('TRAY2_12V',(31.,-31.55)):(.012,.00015)}
  for k,z in bz.items():
   n=cz[k];assert z.GetAssignedPriority()==n.GetAssignedPriority();x=p.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()));x.BooleanXor(n.GetFilledPolysList(z.GetLayer()));mm=x.Area()/1e12
   if mm<1e-9:continue
   ka=(z.GetNetname(),pp(z.GetPosition()))
   assert z.GetLayer()==p.F_Cu and ka in allowed,(ka,mm,b.GetLayerName(z.GetLayer()))
   ab,re=allowed[ka];assert mm<ab and mm/(z.GetFilledArea()/1e12)<re
   assert anchors(b,z)==anchors(c,n);net_intersection(b,z);net_intersection(c,n)
   assert z.GetFilledPolysList(z.GetLayer()).OutlineCount()==n.GetFilledPolysList(n.GetLayer()).OutlineCount()==1
   delta.append(dict(net=z.GetNetname(),origin=pp(z.GetPosition()),xor_mm2=mm,same_net_anchors_exact=len(anchors(b,z))))
  out['source_rebuild_XOR']=delta
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
