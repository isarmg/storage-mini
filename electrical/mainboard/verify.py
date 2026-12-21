"""Check the placement CAD's mechanical envelopes and that it remains unrouted."""
import itertools, json, pcbnew
from pathlib import Path
d=Path(__file__).resolve().parent
meta=json.loads((d/'placement.json').read_text())
shell=json.loads((d/'../../mechanical/geometry.json').read_text())
p=meta['components']
o=meta['outline']
board=pcbnew.LoadBoard(str(d/'SM128-mainboard.kicad_pcb'))
refs={f.GetReference():f for f in board.GetFootprints()}
assert len(refs)==len(p)
assert len(list(board.GetTracks()))==0
assert len([x for x in p if x['group']=='MEM' and x['ref'].startswith('U')])==4
assert len(o) >= 32
assert max(a*x+b*y+c for x,y in o for a,b,c in shell['inner_planes']) < -5.99
for u in p:
    f=refs[u['ref']]
    assert pcbnew.ToMM(f.GetPosition().x)==round(u['x']+75,6)
    assert pcbnew.ToMM(f.GetPosition().y)==round(u['y']+75,6)
    assert (f.GetLayer()==pcbnew.F_Cu)==(u['side']=='F')
    assert len(list(f.Pads()))==u['pads']
    for x,y in itertools.product([u['x']-u['w']/2,u['x']+u['w']/2],[u['y']-u['d']/2,u['y']+u['d']/2]):
        assert all((q[0]-r[0])*(y-r[1])-(q[1]-r[1])*(x-r[0])>=0 for r,q in zip(o,o[1:]+o[:1])),u['ref']
for a,b in itertools.combinations(p,2):
    assert a['side']!=b['side'] or min((a['w']+b['w'])/2-abs(a['x']-b['x']),(a['d']+b['d'])/2-abs(a['y']-b['y']))<=1e-7,(a['ref'],b['ref'])
assert pcbnew.ToMM(refs['J4'].GetPosition().x-refs['J3'].GetPosition().x)==76
assert sum(max(a['h'] for a in p if a['side']==s) for s in ['F','B'])+meta['pcb_thickness_mm']<=8
print(f'{len(p)} footprint positions, {sum(z["pads"] for z in p)} pads, 0 tracks; placement checks pass')
