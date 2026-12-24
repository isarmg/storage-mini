"""Verify actual local REFCLK supply and exact predecessor copper/geometry."""
import pcbnew as p, collections as C, json,sys,math
from verify_a29_rebuild import sha,load,drc,fp,ts,ps,physical_exact
from verify_halfbridge_a29 import zone_key
from verify_master_a27 import edge
import ndg48p1 as nd
from host12_a26 import xy,pos
from verify_a29_rebuild import pp
def verify(b):
 f={x.GetReference():x for x in b.GetFootprints()}
 for r,s in [('U10','A'),('U11','B')]:
  q=f[r];assert q.GetAttributes()&p.FP_DNP and q.GetFPID().GetLibItemName()==nd.NAME
  expected={str(i):'GND' for i in nd.GND}
  base=lambda x:f'CLK_{s}_{x}'
  expected.update({str(i):base('3V3_LOCAL') for i in nd.CORE})
  expected.update({str(i):base('IO_3V3') for i in nd.IO})
  expected.update({'5':base('RX_3V3'),'30':base('PLL_3V3'),'48':base('PD_N'),'31':base('LOS')})
  if s=='B':expected.update({'37':base('UNUSED_OE_N'),'43':base('UNUSED_OE_N'),'46':base('UNUSED_OE_N'),'1':base('SADR_HIGH')})
  assert len(list(q.Pads()))==58
  c=pos(q.GetPosition())
  for a in q.Pads():
   if not a.GetNumber():assert not a.GetNetCode();continue
   n=int(a.GetNumber());assert a.GetNetname()==expected.get(str(n),''),(r,n,a.GetNetname())
   dx,dy=nd.center(n);px,py=pos(a.GetPosition());assert abs(px-c[0]-dx)<1e-5 and abs(py-c[1]-dy)<1e-5
   wh=(4.1,4.1) if n==49 else (.55,.2) if n<=12 or 25<=n<=36 else (.2,.55)
   assert tuple(round(p.ToMM(v),6) for v in (a.GetSize().x,a.GetSize().y))==wh
  for dx in (-1,0,1):
   for dy in (-1.2,1.2):
    v,=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetPosition()==xy(c[0]+dx,c[1]+dy)]
    assert v.GetNetname()=='GND' and v.GetFillingMode()==p.FILLING_MODE_FILLED and v.GetCappingMode()==p.CAPPING_MODE_CAPPED
  rpd,rlos=('R10','R9') if s=='A' else ('R11','R12')
  def pins(r):return {a.GetNumber():a.GetNetname() for a in f[r].Pads() if a.GetNumber()}
  assert pins(rpd)=={'1':base('PD_N'),'2':'GND'} and pins(rlos)=={'1':base('LOS'),'2':base('3V3_LOCAL')}
  assert '4.7k' in f[rpd].GetValue() and '10k' in f[rlos].GetValue()
  offset=0 if s=='A' else 20
  for i,n in enumerate((*nd.CORE,*nd.IO)):
   ref=f'C{510+offset+i}';assert pins(ref)=={'1':expected[str(n)],'2':'GND'} and 'GRM155R71A104KA01D' in f[ref].GetValue()
  assert pins(f'C{517+offset}')=={'1':base('3V3_LOCAL'),'2':'GND'}
  for j,lab in enumerate(['RX_3V3','PLL_3V3','IO_3V3']):
   ref=f'FB{20+(0 if s=="A" else 3)+j}'
   assert pins(ref)=={'1':base('3V3_LOCAL'),'2':base(lab)} and 'BLM15AG601SN1D' in f[ref].GetValue()
   assert pins(f'C{518+offset+j}')=={'1':base(lab),'2':'GND'}
  assert pins('C345' if s=='A' else 'C346')=={'1':base('RX_3V3'),'2':'GND'}
  assert pins('C344' if s=='A' else 'C347')=={'1':base('PLL_3V3'),'2':'GND'}
 from clock_a30_priority import LOCAL
 for z in b.Zones():
  if z.GetLayer()==p.F_Cu and z.GetNetname()=='GND':
   assert pos(z.GetPosition()) in LOCAL and z.GetAssignedPriority()==1
 assert pins('R520')=={'1':'CLK_B_3V3_LOCAL','2':'CLK_B_UNUSED_OE_N'}
 assert pins('R521')=={'1':'CLK_B_3V3_LOCAL','2':'CLK_B_SADR_HIGH'}
 return f
def main():
 old,new,report,*extra=sys.argv[1:];a,b=map(load,(old,new));drc(report);f=verify(b);af={f.GetReference():f for f in a.GetFootprints()}
 changed={'U10','U11','C344','C345','C346','C347','R9','R10','R11','R12'}
 oldpads=0
 for r,z in af.items():
  q=f[r]
  assert z.GetPosition()==q.GetPosition() and z.GetOrientationDegrees()==q.GetOrientationDegrees() and z.GetLayer()==q.GetLayer()
  if r not in changed:assert fp(z)==fp(q),r
  for x in z.Pads():
   if x.GetNetCode():assert ps(x) in [ps(y) for y in q.Pads()];oldpads+=1
 assert len(set(f)-set(af))==30
 assert all(f[r].GetAttributes()&p.FP_DNP for r in (set(f)-set(af))|changed)
 at=C.Counter(map(ts,a.GetTracks()));bt=C.Counter(map(ts,b.GetTracks()));assert not at-bt
 assert edge(a)==edge(b)
 oldz={zone_key(z):z for z in a.Zones()};newz={zone_key(z):z for z in b.Zones()}
 assert oldz.keys()<=newz.keys() and len(newz)-len(oldz)==4
 assert all(newz[k].GetAssignedPriority()==z.GetAssignedPriority() for k,z in oldz.items())
 rows=[]
 for k,z in oldz.items():
  if z.GetIsRuleArea():continue
  aa=z.GetFilledArea()/1e12;bb=newz[k].GetFilledArea()/1e12
  if aa==0:continue
  rows.append(dict(net=z.GetNetname(),layer=a.GetLayerName(z.GetLayer()),old_mm2=aa,new_mm2=bb,preservation_pct=100*bb/aa))
  assert bb/aa>.94,(z.GetNetname(),aa,bb)
 locals=[]
 for k in newz.keys()-oldz.keys():
  z=newz[k];assert z.GetNetname()=='GND' and z.IsFilled()
  locals.append(dict(layer=b.GetLayerName(z.GetLayer()),area_mm2=z.GetFilledArea()/1e12,center=pos(z.GetPosition())))
 out=dict(parent='c09256b5ec4905be9f87af2770ad2a55d3ec1960',old_sha256=sha(old),new_sha256=sha(new),old_footprints=len(af),old_untouched_footprint_exact=len(af)-len(changed),old_assigned_pads_exact=oldpads,old_copper_exact=sum(at.values()),new_footprint_count=len(f),new_pad_count=sum(z.GetPadCount() for z in f.values()),copper_count=sum(bt.values()),new_copper_added=sum((bt-at).values()),vias=sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),old_zone_outlines_exact=True,new_GND_local=sorted(locals,key=lambda z:(z['layer'],z['center'])),existing_zone_fill=rows,DRC_violations=0,DRC_unconnected=0,live_regulator=False,actual_CPU_clock_source=False,qualified_powerup=False)
 if extra:
  c=load(extra[0]);drc(extra[1]);verify(c);out['source_rebuild_exact']=physical_exact(b,c)
  from verify_clock_a30_zone_order import compare
  out['source_rebuild_zone_order_audit']=compare(b,c)
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
