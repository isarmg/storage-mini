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

# Compare populated copper coordinates to independent readings of the vendor drawings.
# Tuples: pad, x, y, width, height, in mm from the component origin.
vendor_copper = {
    'U6': (33, [('1', -1.925, -1.4, .55, .2), ('9', -1.4, 1.925, .2, .55),
               ('25', 1.4, -1.925, .2, .55), ('33', 0, 0, 2.8, 2.8)]),
    'U7': (21, [('1', -1.4, -.8, .6, .2), ('6', -.8, 1.4, .2, .6),
               ('16', .8, -1.4, .2, .6), ('21', 0, 0, 1.7, 1.7)]),
    'U9': (25, [('1', -.75, -2.65, .25, .6), ('2', -1.65, -2.25, .6, .25),
               ('12', -.75, 2.65, .25, .6), ('24', .75, -2.65, .25, .6),
               ('25', 0, 0, 2.1, 4.1)]),
}
for ref,(count,check) in vendor_copper.items():
    f=refs[ref]
    copper=[pad for pad in f.Pads() if pad.IsOnLayer(pcbnew.F_Cu)]
    by_no={pad.GetNumber():pad for pad in copper}
    assert len(copper)==count and set(by_no)==set(map(str,range(1,count+1))),ref
    shapes={}
    for n,pad in by_no.items():
        assert pad.GetNetCode()==0
        dx,dy=pad.GetPosition()-f.GetPosition()
        shapes[n]=tuple(round(pcbnew.ToMM(v),4) for v in (dx,dy,*pad.GetSize()))
    for n,*dims in check:
        assert shapes[n]==tuple(dims),(ref,n,shapes[n],dims)
    for a,b in itertools.combinations(shapes.values(),2):
        assert min((a[2]+b[2])/2-abs(a[0]-b[0]),(a[3]+b[3])/2-abs(a[1]-b[1]))<0,ref
    paste=[pad for pad in f.Pads() if not pad.IsOnLayer(pcbnew.F_Cu)]
    assert paste and all(pad.IsOnLayer(pcbnew.F_Paste) and not pad.GetNumber() for pad in paste)
assert sorted(pad.GetNumber() for pad in refs['U19'].Pads())==list(map(str,range(1,9)))
print('TI vendor copper, pin orientation, paste separation and EEPROM pad count verified.')

# Next placement pass: exact source selector pads and common-drain orientation.
lands={q['ref']:q for q in p}
for r in ('U20','U25'):
    f=refs[r]
    pads={k.GetNumber():k for k in f.Pads() if k.IsOnLayer(pcbnew.F_Cu)}
    assert set(pads)==set(map(str,range(1,14))),r
    for n,spec in {'1':(-1.39,-1.25,.62,.25),'6':(-1.39,1.25,.62,.25),
                   '7':(1.39,1.25,.62,.25),'12':(1.39,-1.25,.62,.25),
                   '13':(0,0,1.3,2.5)}.items():
        k=pads[n]; dx,dy=k.GetPosition()-f.GetPosition()
        assert tuple(round(pcbnew.ToMM(v),4) for v in (dx,dy,*k.GetSize()))==spec,(r,n)
for bank in ('P','B'):
    pair=[]
    for i in (1,2):
        f=refs[f'Q{bank}S{i}']
        pads={k.GetNumber():k for k in f.Pads() if k.IsOnLayer(pcbnew.F_Cu)}
        assert set(pads)=={'1','2','3','4','5'}
        assert pads['5'].GetShape()==pcbnew.PAD_SHAPE_CUSTOM
        assert abs(pcbnew.ToMM(pads['5'].GetBoundingBox().GetWidth())-4.95)<.001
        gate=pads['4'].GetPosition()-f.GetPosition()
        assert abs(abs(pcbnew.ToMM(gate.x))-2.7525)<.00001
        assert abs(abs(pcbnew.ToMM(gate.y))-1.9175)<.00001
        pair.append(pcbnew.ToMM(gate.x))
    assert pair[0]<0<pair[1] # source/gate sides face outwards, drain tongues face each other.
# No additions in the reserved PCB fanout zone (x −24…24, y −45…−27).
for z in p:
    if z['side']=='F':
        dx=min(24,z['x']+z['w']/2)-max(-24,z['x']-z['w']/2)
        dy=min(-27,z['y']+z['d']/2)-max(-45,z['y']-z['d']/2)
        if dx>0 and dy>0:
            assert z['ref'] in {'J1','J2'},z['ref'] # only the two existing endpoints
# Retimer-to-port body edges and EEPROM-to-PD controller distance.
from math import hypot
assert 0<lands['J4']['y']-lands['J4']['d']/2-lands['U8']['y']-lands['U8']['d']/2<=2.0
assert hypot(lands['U19']['x']-lands['U6']['x'],lands['U19']['y']-lands['U6']['y'])<13
print('Input selector pads, inward drain orientation, USB4 cluster and PCIe reservation verified.')
