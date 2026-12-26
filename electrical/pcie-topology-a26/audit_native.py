"""Read-only current host/tray native PCIe endpoint audit; no generated PCB."""
import argparse, hashlib, json
from pathlib import Path
from collections import defaultdict
import pcbnew

p=argparse.ArgumentParser()
root=Path(__file__).resolve().parents[2]
p.add_argument('--host', type=Path,default=root/'electrical/mainboard/SM128-mainboard.kicad_pcb')
p.add_argument('--m2', type=Path,default=root/'storage/pcb/SM128-M2.kicad_pcb')
p.add_argument('--e1s', type=Path,default=root/'storage/pcb/SM128-E1S.kicad_pcb')
p.add_argument('--stack-fit',type=Path,default=root/'mechanical/fpc/btb30-stack-fit.json')
a=p.parse_args()
def inspect(path):
    data=path.read_bytes()
    b=pcbnew.LoadBoard(str(path))
    fps={f.GetReference():f for f in b.GetFootprints()}
    eps=defaultdict(list)
    for r,f in fps.items():
        for pad in f.Pads():
            if pad.GetNetname():
                eps[pad.GetNetname()].append(f'{r}.{pad.GetNumber()}')
    for es in eps.values():
        es.sort()
    copper=defaultdict(lambda: {'tracks':0,'vias':0,'zones':0})
    for t in b.GetTracks():
        copper[t.GetNetname()]['vias' if isinstance(t,pcbnew.PCB_VIA) else 'tracks']+=1
    for z in b.Zones():
        copper[z.GetNetname()]['zones']+=1
    allpads=[pad for f in fps.values() for pad in f.Pads()]
    info=dict(git_blob_sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),
        sha256=hashlib.sha256(data).hexdigest(),footprints=len(fps),pad_objects=len(allpads),
        assigned_pad_objects=sum(bool(pad.GetNetname()) for pad in allpads),assigned_net_count=len(eps),
        tracks=sum(c['tracks'] for c in copper.values()),routing_vias=sum(c['vias'] for c in copper.values()),zones=sum(c['zones'] for c in copper.values()))
    def record(r):
        f=fps[r]; pads=list(f.Pads())
        return dict(value=f.GetValue(),pad_objects=len(pads),assigned=sum(bool(pad.GetNetname()) for pad in pads),
            dnp=bool(f.GetAttributes() & pcbnew.FP_DNP),pad_names=sorted(pad.GetNumber() for pad in pads),
            assigned_map=sorted([dict(pin=pad.GetNumber(),net=pad.GetNetname()) for pad in pads if pad.GetNetname()],key=lambda x:(x['pin'],x['net'])))
    return info,eps,copper,record

h,he,hc,hr=inspect(a.host)
h['selected']={r:hr(r) for r in ('U1','U26','J1','J8','J2','U10','U11','J5','J6','J9')}
assert h['tracks']==h['routing_vias']==h['zones']==0
assert all(h['selected'][r]['assigned']==0 for r in ('U1','U26','J1','J8','J2'))
assert all(h['selected'][r]['pad_objects']==120 for r in ('J1','J8','J2'))
m,me,mc,mr=inspect(a.m2)
m['selected']={r:mr(r) for r in ('J1','J2','J3','J4','J10','J12','J13','J11')}
assert all(m['selected'][r]['pad_objects']==120 and m['selected'][r]['assigned']==0 for r in ('J10','J12','J13'))
assert all(m['selected'][r]['dnp'] for r in ('J10','J12','J13'))
assert all(m['selected'][r]['pad_objects']==71 and m['selected'][r]['assigned']==32 for r in ('J1','J2','J3','J4'))
pinmap={'PER0_N':'41','PER0_P':'43','PET0_N':'47','PET0_P':'49','PERST#':'50','CLKREQ#':'52','REFCLK_N':'53','PEWAKE#':'54','REFCLK_P':'55'}
m['signal_endpoints']={}
for i in range(1,5):
    for name,pin in pinmap.items():
        net=f'S{i}_{name}'
        expect=[f'J{i}.{pin}']
        assert me[net]==expect,(net,me[net],expect)
        assert not any(mc[net].values()),(net,mc[net])
        m['signal_endpoints'][net]={'pads':me[net],'copper':mc[net]}
m['per_tray_singleton_signal_count']=len(m['signal_endpoints'])
m['three_tray_aggregate_unbridged_signal_count']=3*len(m['signal_endpoints'])
# Read the established mechanical carrier mapping; this is not electrical pin assignment.
stack=a.stack_fit.read_bytes()
sm=json.loads(stack)
m['mechanical_mapping_source']={'git_blob_sha1':hashlib.sha1(b'blob '+str(len(stack)).encode()+b'\0'+stack).hexdigest(),
    'sha256':hashlib.sha256(stack).hexdigest(),'status':sm['status']}
assert m['mechanical_mapping_source']['git_blob_sha1']=='c61082e231d4122d730cb9a610e4e7db68dbc58b'
lmap=sm['FPC_nominal_checks']
assert [(r['layer'],r['host_ref'],r['disk_ref']) for r in lmap]==[(1,'J1','J10'),(2,'J8','J12'),(3,'J2','J13')]
m['layer_instances']=[]
for row in lmap:
    layer=row['layer']; hostref=row['host_ref']; diskref=row['disk_ref']
    assert h['selected'][hostref]['assigned']==m['selected'][diskref]['assigned']==0
    m['layer_instances'].append({'layer':layer,'host_ref':hostref,'tray_ref':diskref,
        'nominal_fpc_length_mm':row['nominal_length_centerline_mm'],
        'host_assigned':0,'tray_btb_assigned':0,'unbridged_signal_instances':[
            {'identity':f'L{layer}:{n}','sole_assigned_pad':v['pads'][0]} for n,v in m['signal_endpoints'].items()]})
assert sum(len(r['unbridged_signal_instances']) for r in m['layer_instances'])==108

e,ee,ec,er=inspect(a.e1s)
e['selected']={r:er(r) for r in ('J1','J2','J3','J10','J11')}
assert e['selected']['J10']['pad_objects']==0
# Logical counts only; don't infer physical silicon/root-port capacity.
plan=[]
for name,trays,drives,boot_lanes,other_x1 in [
    ('12 data x1 + PM971 x2',3,4,2,0),
    ('12 data x1 + alternative boot x4',3,4,4,0),
    ('12 data x1 + PM971 x2 + independent other x1',3,4,2,1),
    ('14 data x1 + PM971 x2',1,14,2,0)]:
    ports=trays*drives+1+other_x1
    lanes=trays*drives+boot_lanes+other_x1
    plan.append(dict(scenario=name,minimum_external_ports=ports,minimum_lanes=lanes,
        arithmetic_lanes_within_16=lanes<=16,representable_by_12_alias_reference=ports<=12))
print(json.dumps(dict(host=h,m2=m,e1s_historical=e,arithmetic_only=plan),ensure_ascii=False,indent=2))
