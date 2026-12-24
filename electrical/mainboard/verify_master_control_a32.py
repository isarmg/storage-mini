"""Exact A31 old-copper preservation and A32 actual LM5149 local control.
Rebuild-only XOR allowances remain the historical named F.Cu corners.
"""
import pcbnew as p,collections as C,json,sys
from verify_a29_rebuild import load,sha,drc,fp,ps,ts,pp,physical_exact
from verify_halfbridge_a29 import zone_key
from verify_master_a27 import edge
from verify_clock_a30_zone_order import anchors,net_intersection
from host12_a26 import xy,pos
from buck12_a32 import G,COMP,RC,CFG,PG,VD
NEW={'C561','R547','R548','R549','TP9'};CHANGED={'U9','R206','C206'}
PINS={'U9':{'1':G,'3':CFG,'5':COMP,'17':PG,'24':G},'R206':{'1':RC,'2':COMP},'C206':{'1':RC,'2':G},'C561':{'1':G,'2':COMP},'R547':{'1':G,'2':CFG},'R548':{'1':VD,'2':PG},'R549':{'1':PG,'2':G},'TP9':{'1':PG}}
def pinmap(f):return {q.GetNumber():q.GetNetname() for q in f.Pads() if q.GetNumber()}
def verify(b):
 f={z.GetReference():z for z in b.GetFootprints()}
 for r,ns in PINS.items():
  assert f[r].GetAttributes()&p.FP_DNP
  got=pinmap(f[r]);assert all(got.get(k)==v for k,v in ns.items()),(r,got,ns)
  if r!='U9':assert got==ns
 for r,v in [('R206','ERJ2RKF1201X'),('R547','ERJ2RKF3012X'),('R548','ERJ2RKF1003X'),('R549','ERJ2RKF1004X'),('C206','C1005X7R1H473K050BB'),('C561','C1005C0G1H101J050BA')]:assert v in f[r].GetValue()
 assert all(f[r].GetLayer()==p.B_Cu for r in NEW|{'R206','C206'} if r!='R547');assert f['R547'].GetLayer()==p.F_Cu
 assert all(pinmap(f['U9'])[str(i)]=='' for i in (2,22,23))
 assert pinmap(f['U9'])['19']=='BUCK12_EN_SAFE' and pinmap(f['RS1'])=={'1':'BUCK12_PRE_SHUNT','2':'TRAY12_SRC'} and '5mOhm' in f['RS1'].GetValue()
 assert {r for r,z in f.items() if PG in pinmap(z).values()}=={'U9','R548','R549','TP9'}
 assert {r for r,z in f.items() if 'BUCK12_PERMIT_LOCAL' in pinmap(z).values()}=={'R502'}
 for i,n in [(3,CFG),(5,COMP),(17,PG)]:
  q,=[a for a in f['U9'].Pads() if a.GetNumber()==str(i)];v,=[z for z in b.GetTracks() if isinstance(z,p.PCB_VIA) and z.GetPosition()==q.GetPosition()]
  assert v.GetNetname()==n and v.GetViaType()==p.VIATYPE_MICROVIA and v.TopLayer()==p.F_Cu and v.BottomLayer()==p.In1_Cu
  assert p.ToMM(v.GetWidth(p.F_Cu))==.3 and p.ToMM(v.GetDrillValue())==.1 and v.GetFillingMode()==p.FILLING_MODE_FILLED and v.GetCappingMode()==p.CAPPING_MODE_CAPPED
  # Native geometry requires at least 0.2mm edge clearance to all unlike nearby F pads.
  poly=p.SHAPE_POLY_SET();v.TransformShapeToPolygon(poly,p.F_Cu,0,1000,p.ERROR_OUTSIDE)
  for a in f['U9'].Pads():
   if a.GetNumber()==str(i):continue
   other=p.SHAPE_POLY_SET();a.TransformShapeToPolygon(other,p.F_Cu,0,1000,p.ERROR_OUTSIDE);cut=p.SHAPE_POLY_SET(poly);cut.BooleanIntersection(other);assert cut.Area()==0
 assert len([v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetViaType()==p.VIATYPE_MICROVIA])==3
 return f

def run(old,new,dr,*args):
 a,b=map(load,(old,new));drc(dr);f=verify(b);af={x.GetReference():x for x in a.GetFootprints()}
 assert set(f)-set(af)==NEW
 assert all(fp(f[r])==fp(z) for r,z in af.items() if r not in CHANGED)
 # U9 absolute physical pad geometry unchanged; old nets preserved; only 5 vacant pins assigned.
 assert fp(af['U9'])[:-1]==fp(f['U9'])[:-1]
 oldpads={q.GetNumber():q for q in af['U9'].Pads()};npads={q.GetNumber():q for q in f['U9'].Pads()}
 assert oldpads.keys()==npads.keys()
 for k,o in oldpads.items():
  n=npads[k];x,y=ps(o),ps(n);assert x[:1]+x[2:]==y[:1]+y[2:]
  assert n.GetNetname()==(PINS['U9'][k] if k in PINS['U9'] else o.GetNetname())
  if k in PINS['U9']:assert not o.GetNetname()
 for r in ('R206','C206'):
  o,n=af[r],f[r];assert o.GetFPID().GetLibItemName()==n.GetFPID().GetLibItemName() and all(not q.GetNetname() for q in o.Pads())
  def lands(z):return C.Counter((q.GetNumber(),tuple(q.GetSize()),q.GetShape(),q.GetAttribute()) for q in z.Pads())
  assert lands(o)==lands(n)
 at,bt=map(lambda z:C.Counter(map(ts,z.GetTracks())),(a,b));assert not at-bt and edge(a)==edge(b)
 az={zone_key(z):z for z in a.Zones()};bz={zone_key(z):z for z in b.Zones()};assert az.keys()<=bz.keys() and len(bz)-len(az)==1
 rows=[]
 for k,z in az.items():
  n=bz[k];assert z.GetAssignedPriority()==n.GetAssignedPriority()
  if z.GetIsRuleArea():continue
  o,ne=anchors(a,z),anchors(b,n);assert o<=ne,(z.GetNetname(),o-ne);net_intersection(b,n)
  oa,na=z.GetFilledArea()/1e12,n.GetFilledArea()/1e12
  u=z.GetNetname()=='GND' and z.GetLayer()==p.In1_Cu and pos(z.GetPosition())==(40.5,9.15)
  if u:assert 41.5<na<43 and n.GetFilledPolysList(p.In1_Cu).OutlineCount()==1
  elif oa:assert na/oa>.998,(z.GetNetname(),oa,na)
  rows.append(dict(net=z.GetNetname(),layer=a.GetLayerName(z.GetLayer()),origin=pos(z.GetPosition()),old_mm2=oa,new_mm2=na,old_anchors=len(o),new_anchor_additions=len(ne-o),priority=z.GetAssignedPriority()))
 newzone,=[bz[k] for k in bz.keys()-az.keys()];assert newzone.GetNetname()==G and newzone.GetLayer()==p.In1_Cu and newzone.GetAssignedPriority()==1 and newzone.GetFilledPolysList(p.In1_Cu).OutlineCount()==1
 area=newzone.GetFilledArea()/1e12;assert 29.5<area<31;net_intersection(b,newzone)
 oldrow=next(q for q in rows if q['net']==G and q['layer']=='In1.Cu' and q['origin']==(40.5,9.15));assert oldrow['new_mm2']+area>71
 # A real track bridge from both specified grounded through-via positions.
 for pt in ((50.4,6.6),(42.4,9.6)):
  q=xy(*pt);assert any(t.GetNetname()==G and not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.In1_Cu and q in (t.GetStart(),t.GetEnd()) and p.ToMM(t.GetWidth())==.35 for t in b.GetTracks())
 out=dict(parent='bf852fcb10a3a08eed61cec275018cfc8adde830',old_sha256=sha(old),new_sha256=sha(new),old_footprints_exact=len(af)-len(CHANGED),intentional_changed_footprints=sorted(CHANGED),old_U9_populated_pins_exact=True,old_assigned_pad_objects_preserved=sum(bool(q.GetNetCode()) for z in af.values() for q in z.Pads()),old_copper_exact=sum(at.values()),old_copper_removed=0,old_outline_and_zone_priorities_exact=True,new_footprints=len(f),new_pads=sum(z.GetPadCount() for z in f.values()),new_copper=sum(bt.values()),microvias=3,zone_readback=rows,new_ground_mm2=area,new_ground_anchors=len(anchors(b,newzone)),total_connected_analog_reference_mm2=oldrow['new_mm2']+area,DRC_0_0=True,hardware_powerup_qualified=False)
 if args:
  c=load(args[0]);drc(args[1]);verify(c);out['source_rebuild_physical_exact']=physical_exact(b,c)
  cz={zone_key(z):z for z in c.Zones()};delta=[]
  allowed={('TRAY12_SRC',(30.,-55.25)):(.06,.0008),('TRAY2_12V',(31.,-31.55)):(.012,.00015)}
  for k,z in bz.items():
   n=cz[k];assert z.GetAssignedPriority()==n.GetAssignedPriority();x=p.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()));x.BooleanXor(n.GetFilledPolysList(n.GetLayer()));mm=x.Area()/1e12
   if mm<1e-9:continue
   ka=(z.GetNetname(),pos(z.GetPosition()));assert z.GetLayer()==p.F_Cu and ka in allowed,(ka,mm,b.GetLayerName(z.GetLayer()))
   ab,re=allowed[ka];assert mm<ab and mm/(z.GetFilledArea()/1e12)<re
   assert anchors(b,z)==anchors(c,n);net_intersection(b,z);net_intersection(c,n);assert z.GetFilledPolysList(z.GetLayer()).OutlineCount()==n.GetFilledPolysList(n.GetLayer()).OutlineCount()==1
   delta.append(dict(net=z.GetNetname(),origin=pos(z.GetPosition()),xor_mm2=mm,anchors_exact=len(anchors(b,z))))
  out['source_rebuild_XOR']=delta
 return out
if __name__=='__main__':print(json.dumps(run(*sys.argv[1:]),indent=2))
