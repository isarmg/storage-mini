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
    if u['ref'] in {'J3','J4'}:
        assert u['pattern']=='envelope_only' and u['y']-u['d']/2<55.5
        continue # USB shell deliberately overhangs the board toward the I/O wall.
    for x,y in itertools.product([u['x']-u['w']/2,u['x']+u['w']/2],[u['y']-u['d']/2,u['y']+u['d']/2]):
        assert all((q[0]-r[0])*(y-r[1])-(q[1]-r[1])*(x-r[0])>=0 for r,q in zip(o,o[1:]+o[:1])),u['ref']
for a,b in itertools.combinations(p,2):
    assert a['side']!=b['side'] or min((a['w']+b['w'])/2-abs(a['x']-b['x']),(a['d']+b['d'])/2-abs(a['y']-b['y']))<=1e-7,(a['ref'],b['ref'])
assert pcbnew.ToMM(refs['J4'].GetPosition().x-refs['J3'].GetPosition().x)==76
assert sum(max(a['h'] for a in p if a['side']==s and a['ref'] not in {'J3','J4'}) for s in ['F','B'])+meta['pcb_thickness_mm']<=8
print(f'{len(p)} footprint positions, {sum(z["pads"] for z in p)} pads, 0 tracks; placement checks pass')

# Track conservative port volume vs. each unchanged SSD tray footprint.
def overlap(a,b,c,d):return max(0,min(b,d)-max(a,c))
for part in (i for i in p if i['ref'] in {'J3','J4'}):
    ztop=meta['board_top_z_candidate_mm'] + part['h']
    assert 33 < ztop < 35
    for family in ('m2','e1s'):
        hits=[]
        for i,case in enumerate(shell[family],1):
            X,Y=case['center'];w,h=case['size']
            dx=overlap(part['x']-part['w']/2,part['x']+part['w']/2,X-w/2,X+w/2)
            dy=overlap(part['y']-part['d']/2,part['y']+part['d']/2,Y-h/2,Y+h/2)
            if dx and dy:hits.append((i,round(dx,2),round(dy,2)))
        print(part['ref'],family,'conservative overlap (slot,x mm,y mm):',hits)
