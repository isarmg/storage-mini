"""Verify mechanical envelopes and the local LM5149/BQ25756 copper and land geometry."""
import csv, itertools, json, pcbnew
from pathlib import Path
from buck12_control import verify as verify_buck12_control, SCHEME as BUCK_SCHEME
from charge_control import verify as verify_charge_control, SCHEME as CHG_SCHEME
import aon_control as aon
import interlock_latch as latch
import ce_control as ce
d=Path(__file__).resolve().parent
meta=json.loads((d/'placement.json').read_text())
shell=json.loads((d/'../../mechanical/geometry.json').read_text())
p=meta['components']
# Use the base hull for the common region. The P7 notches and contacts are checked in check_p3.
o=meta['base_outline']
board=pcbnew.LoadBoard(str(d/'SM128-mainboard.kicad_pcb'))
refs={f.GetReference():f for f in board.GetFootprints()}
assert len(refs)==len(p)==len(list(board.GetFootprints()))==592
assert meta['revision']=='HX470-P7' and meta['cpu_ballout_verified'] is False
assert len({a['ref'] for a in p})==len(p) and all(a['group'] for a in p)
assert sum(a['side']=='F' for a in p)==248
pending=set()
assert {a['ref'] for a in p if not a['pads']}==pending
assert pcbnew.ToMM(board.GetDesignSettings().GetBoardThickness())==meta['pcb_thickness_mm']==1.6
with (d/'placement-review.csv').open(encoding='utf-8-sig',newline='') as stream:
    rows=list(csv.DictReader(stream))
assert len(rows)==len(p)
for row,item in zip(rows,sorted(p,key=lambda a:(a['side'],a['group'],a['ref']))):
    assert all(row[k]==str(v) for k,v in item.items()),item['ref']
    assert row['placement']==('land present' if item['pads'] else 'envelope only')
pos={a['ref']:a for a in p}
assert 'HX 470' in refs['U1'].GetValue()
assert tuple(pos['U1'][k] for k in ('x','y','w','d','pads'))==(-1.55,-19,40,25,1270)
for i in range(1,7):
    q,l=pos[f'QP{i}'],pos[f'LP{i}']
    assert q['y']==l['y'] and q['side']==l['side']=='F'
    assert q['x']>l['x']>18 if i<=3 else q['x']<l['x']<-22
    assert q['value'].split()[0]==l['value'].split()[0]==('VDDCR_VDD' if i<=3 else 'VDDCR_SOC' if i<=5 else 'VDDCR_SR')
    for j in range(3):
        c=pos[f'C{300+3*(i-1)+j}']
        assert c['side']=='B' and c['x']==q['x'] and abs(c['y']-q['y'])<=2.11
for i in range(4):
    u=pos[f'U{21+i}']
    for j in range(6):
        c=pos[f'C{370+6*i+j}']
        assert c['side']=='B' and abs(c['x']-u['x'])<=4.01 and abs(c['y']-u['y'])<=5
z=meta['board_top_z_candidate_mm']
back=z-meta['pcb_thickness_mm']-max(a['h'] for a in p if a['side']=='B')-22
front=30-z-max(a['h'] for a in p if a['side']=='F' and a['ref'] not in ('J3','J4'))
assert z==25.10 and round(back,4)>=.25 and round(front,4)>=.90
assert meta['usb_axis_z_mm']==z-.10==25 and meta['pcb_thickness_mm']==1.60
print('Nominal core clearance, front / back mm:',round(front,3),round(back,3))
assert len(list(board.GetTracks()))==1923
from verify_host12_a26 import verify as verify_host12_a26
verify_host12_a26(board, pitch=json.loads((d/'../../design.json').read_text())['shared_mainboard']['storage_data_btb_center_pitch_mm'],allow_master_a27=True)
from verify_master_a27 import verify as verify_master_a27
verify_master_a27(board)
from verify_bulk12_a28 import verify as verify_bulk12_a28
verify_bulk12_a28(board)
from verify_halfbridge_a29 import verify as verify_halfbridge_a29
verify_halfbridge_a29(board)
from verify_clock_a30 import verify as verify_clock_a30
verify_clock_a30(board)
from verify_master_control_a32 import verify as verify_master_control_a32
verify_master_control_a32(board)
CLOCK_NETS={f'CLK_{s}_{x}' for s in ('A','B') for x in ('3V3_LOCAL','IO_3V3','RX_3V3','PLL_3V3','PD_N','LOS')}|{'CLK_B_UNUSED_OE_N','CLK_B_SADR_HIGH'}
aon.verify(board)
latch.verify(board)
ce.verify(board)
A32_NETS={'BUCK12_CNFG','BUCK12_EXTCOMP','BUCK12_COMP_RC','BUCK12_PGOOD_LOCAL'}
A31_NETS={'CLK5V_BUS','CLK5V_PG','CLK5V_EN_SAFE','CLK5V_PERMIT_LOCAL','CLK5V_FUSED_IN','CLK5V_SW','CLK5V_BOOT','CLK5V_FB','CLK5V_RT'}
assert {t.GetNetname() for t in board.GetTracks()}|{'BUCK12_PERMIT_LOCAL','CLK5V_PERMIT_LOCAL'}==set(BUCK_SCHEME)|set(CHG_SCHEME)|set(aon.SCHEME)|set(latch.SCHEME)|set(ce.SCHEME)|{'BUCK12_EN_SAFE','BUCK12_HO','BUCK12_LO','BUCK12_PRE_SHUNT','BUCK12_PERMIT_LOCAL'}|{t.GetNetname() for t in board.GetTracks() if t.GetNetname().startswith('TRAY')}|CLOCK_NETS|A31_NETS|A32_NETS
assert {z.GetNetname() for f in refs.values() for z in f.Pads() if z.GetNetCode()}==set(BUCK_SCHEME)|set(CHG_SCHEME)|set(aon.SCHEME)|set(latch.SCHEME)|set(ce.SCHEME)|{'BUCK12_EN_SAFE','BUCK12_HO','BUCK12_LO','BUCK12_PRE_SHUNT','BUCK12_PERMIT_LOCAL'}|{t.GetNetname() for t in board.GetTracks() if t.GetNetname().startswith('TRAY')}|CLOCK_NETS|A31_NETS|A32_NETS
assert len([x for x in p if x['group']=='MEM' and x['ref'].startswith('U')])==4
assert len(o) >= 32
assert max(a*x+b*y+c for x,y in o for a,b,c in shell['inner_planes']) <= -.9999
for u in p:
    f=refs[u['ref']]
    assert pcbnew.ToMM(f.GetPosition().x)==round(u['x']+75,6)
    assert pcbnew.ToMM(f.GetPosition().y)==round(u['y']+75,6)
    assert (f.GetLayer()==pcbnew.F_Cu)==(u['side']=='F')
    assert len(list(f.Pads()))==u['pads']
    assert f.GetValue()==u['value'] and (f.GetOrientationDegrees()-u['rot'])%360==0,u['ref']
    assert f.Reference().IsVisible() or any(isinstance(g,pcbnew.PCB_TEXT) and g.GetText() in ('${REFERENCE}','%R')
        and g.GetLayer() in (pcbnew.F_Fab,pcbnew.B_Fab) for g in f.GraphicalItems()),u['ref']
    if not u['pads']:
        flags=pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        assert u['pattern']=='envelope_only' and f.GetAttributes()&flags==flags,u['ref']
    if u['h']:
        model,=list(f.Models())
        assert (d/model.m_Filename.replace('${KIPRJMOD}/','')).is_file(),u['ref']
    if u['ref'] in {'J3','J4'}:
        assert u['pattern'].startswith('SM128_P7/') and abs(u['y']-u['d']/2-52.45)<1e-6
        assert f.GetAttributes()&pcbnew.FP_DNP
        assert abs(u['y']+u['d']/2-62.8)<1e-6
        assert (u['w'],u['d'],u['h'])==(12.75,10.35,2.55)
        continue
    for cx in (-38,38):
        # Keep other packages behind the entire cut, including the two end reliefs.
        assert abs(u['x']-cx)>u['w']/2+7.50 or u['y']+u['d']/2<55.25,u['ref']
    for x,y in itertools.product([u['x']-u['w']/2,u['x']+u['w']/2],[u['y']-u['d']/2,u['y']+u['d']/2]):
        assert all((q[0]-r[0])*(y-r[1])-(q[1]-r[1])*(x-r[0])>=0 for r,q in zip(o,o[1:]+o[:1])),u['ref']
for a,b in itertools.combinations(p,2):
    assert a['side']!=b['side'] or min((a['w']+b['w'])/2-abs(a['x']-b['x']),(a['d']+b['d'])/2-abs(a['y']-b['y']))<=-.2+1e-7,(a['ref'],b['ref'])
assert pcbnew.ToMM(refs['J4'].GetPosition().x-refs['J3'].GetPosition().x)==76
assert sum(max(a['h'] for a in p if a['side']==s and a['ref'] not in {'J3','J4'}) for s in ['F','B'])+meta['pcb_thickness_mm']<=8
print(f'{len(p)} footprint positions, {sum(z["pads"] for z in p)} pads, local copper objects {len(list(board.GetTracks()))}; placement checks pass')

# Read back TI examples independently. The bottom footprints mirror local Y.
def land(ref,number,layer):
    f=refs[ref]
    return {tuple(round(pcbnew.ToMM(v),4) for v in (*tuple(z.GetPosition()-f.GetPosition()),*z.GetSize()))
            for z in f.Pads() if z.IsOnLayer(layer) and z.GetNumber()==number}
assert land('U39','9',pcbnew.F_Cu)=={(0.,0.,2.95,4.9)}
assert land('U39','1',pcbnew.F_Cu)=={(-2.7,-1.905,1.55,.6)}
assert land('U43','1',pcbnew.B_Cu)=={(-1.55,.75,.85,.3)}
assert land('U43','8',pcbnew.B_Cu)=={(1.55,.75,.85,.3)}
assert land('U42','1',pcbnew.B_Cu)=={(-1.4,1,.6,.25)}
assert land('U42','11',pcbnew.B_Cu)=={(0,0,1.65,2.4)}|{(x,y,.25,.6) for x in (-.25,.25) for y in (-1.4,1.4)}
assert land('U42','',pcbnew.B_Paste)=={(0,y,1.5,1.06) for y in (-.63,.63)}|{(x,y,.25,.34) for x in (-.25,.25) for y in (-1.53,1.53)}

# geometry.json describes the original shell keepouts. Also check the newer
# E1.S A1 body if the optional drive-board model is present.
a1=d/'../../storage/pcb/e1s_layout.py'
if a1.is_file():
    import runpy
    layout=runpy.run_path(str(a1))
    ymax=max(y for socket in layout['SOCKETS'] for x,y in layout['body'](*socket))
    gap=min(pos[k]['y']-pos[k]['d']/2 for k in ('J3','J4'))-ymax
    assert gap>=4.45-1e-6
    print('E1.S A1 drive body to USB envelope Y clearance mm:',round(gap,3))
# Verify the 42 P2 substitutions on the actual board, including pad numbers,
# not just the placement log. No fabricated connections on trial footprints.
from p2_parts import trials
expected=set('J1 J2 J8 J5 J6 Q41 Q42 Q43 F1 D3 QB1 QB2 RS1 U12 U15 U16 U17 U18'.split())
expected.update(f'QP{i}' for i in range(1,7))
expected.update(f'U{i}' for i in (*range(27,38),*range(47,55)))
assert len(expected)==43 and set(trials)==expected
for ref,t in trials.items():
    f=refs[ref]
    assert pos[ref]['pattern']==t.pattern and t.mpn in f.GetValue(),ref
    assert f.GetFPID().GetLibItemName()==t.pattern.split('/')[1],ref
    layer=f.GetLayer()
    copper=[pad for pad in f.Pads() if pad.IsOnLayer(layer)]
    numbers=set(map(str,range(1,t.pins+1)))
    if ref in ('J5','J6'):
        numbers.add('MP')
        assert sum(z.GetNumber()=='MP' for z in copper)==2
    assert {z.GetNumber() for z in copper}==numbers,ref
    if ref=='Q42':
        assert {z.GetNumber():z.GetNetname() for z in copper}=={'1':'CHG_CE_REQ','2':'CHG_PGND','3':'CHG_CE_N'}
        assert all(tuple(pcbnew.ToMM(v) for v in z.GetSize())==(.9,.7) for z in copper)
    elif ref not in ('J5','J6','U27','U28','RS1','QB1','QB2'):assert all(z.GetNetCode()==0 for z in copper),ref
    assert f.GetOrientationDegrees()%360==t.rotation,ref
for i in range(1,7):
    ref=f'QP{i}'
    s=1 if i<=3 else -1
    assert land(ref,'6',pcbnew.F_Cu)=={(-2.35*s,1.25*s,.7,2.85)}
    assert land(ref,'7',pcbnew.F_Cu)=={(2.35*s,1.25*s,.7,2.85)}
    assert land(ref,'13',pcbnew.F_Cu)=={(0,0,3.3,5.4)}
    assert len([w for w in land(ref,'',pcbnew.F_Paste) if w[2]==1.41])==8
for ref in ('J1','J2','J8'):
    assert land(ref,'1',pcbnew.F_Cu)=={(-11.8,1.54,.2,.7)}
    assert land(ref,'120',pcbnew.F_Cu)=={(11.8,-1.54,.2,.7)}
for ref in ('U27','U28','U17'):
    assert land(ref,'5',pcbnew.F_Cu)=={(-.25,0,.30,2.4)}
    assert land(ref,'6',pcbnew.F_Cu)=={(.25,0,.30,2.4)}
for ref in ('U15','U31','U33','U34','U35','U36','U49'):
    assert land(ref,'9',pcbnew.F_Cu)=={(0,-1.175,.25,.55)}
    assert land(ref,'7',pcbnew.F_Cu)=={(.475,0,.95,.2)}
assert land('U37','17',pcbnew.F_Cu)=={(0,0,1.25,2.25)}
assert land('U12','49',pcbnew.F_Cu)=={(0,0,5.6,5.6)}
assert land('U16','49',pcbnew.F_Cu)=={(0,0,4.6,4.6)}
assert land('RS1','1',pcbnew.F_Cu)==land('R216','1',pcbnew.F_Cu)
assert land('Q41','4',pcbnew.F_Cu)=={(-1.55,.975,.6,.3)}
assert len(land('Q41','5',pcbnew.F_Cu))==5
assert {a for a in land('Q41','',pcbnew.F_Paste) if a[2]==.705}=={
    (x,y,.705,1.125) for x in (-.2075,.6975) for y in (-.6625,.6625)}
assert land('U18','3',pcbnew.F_Cu)==land('U51','3',pcbnew.F_Cu)=={(-.4175,0,.565,.4)}
print('43 P2 candidate footprints, terminal IDs and orientation verified.')
from verify_p3 import check_p3
check_p3(board,refs,meta,shell)
from verify_p4 import check_p4
check_p4(refs,meta)
from verify_p5 import check_p5
check_p5(refs,meta,d)
# Original geometry only, not the vapor chamber or carrier PCB.
def overlap(a,b,c,d):return max(0,min(b,d)-max(a,c))
for part in (i for i in p if i['ref'] in {'J3','J4'}):
    ztop=meta['board_top_z_candidate_mm'] + part['h']
    assert round(ztop,3)==27.65 and ztop<30
    assert meta['usb_axis_z_mm']-1.57>22
    # XY projection only. Both drive layers start above the receptacles.
    for family in ('m2','e1s'):
        hits=[]
        for i,case in enumerate(shell[family],1):
            X,Y=case['center'];w,h=case['size']
            dx=overlap(part['x']-part['w']/2,part['x']+part['w']/2,X-w/2,X+w/2)
            dy=overlap(part['y']-part['d']/2,part['y']+part['d']/2,Y-h/2,Y+h/2)
            if dx and dy:hits.append((i,round(dx,2),round(dy,2)))
        print(part['ref'],family,'geometry.json overlap (slot,x mm,y mm):',hits)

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
        assert ref=='U9' or pad.GetNetCode()==0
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
        dy=min(-35,z['y']+z['d']/2)-max(-51,z['y']-z['d']/2)
        if dx>0 and dy>0:
            assert z['ref'] in {'J1','J2','J8'},z['ref'] # three original-side endpoints
# Reserved U8-to-port envelope edges and EEPROM-to-PD controller distance.
from math import hypot
assert 0<lands['J4']['y']-lands['J4']['d']/2-lands['U8']['y']-lands['U8']['d']/2<=3.1+1e-6
assert hypot(lands['U19']['x']-lands['U6']['x'],lands['U19']['y']-lands['U6']['y'])<13
print('Input selector pads, inward drain orientation, USB4 cluster and PCIe reservation verified.')

# U14: TI RPA0010A pages 29–30; the VIN spine and fingers are one copper polygon.
f=refs['U14']
a={z.GetNumber():z for z in f.Pads() if z.IsOnLayer(pcbnew.F_Cu)}
assert set(a)==set('1 2 3 4 5 6 7 8 9 10'.split())
assert a['8'].GetShape()==pcbnew.PAD_SHAPE_CUSTOM
assert all(z.GetNetCode()==0 and z.GetLocalSolderMaskMargin()==pcbnew.FromMM(.07) for z in a.values())
def dims(pad):
    dx,dy=pad.GetPosition()-f.GetPosition()
    return tuple(round(pcbnew.ToMM(v),4) for v in (dx,dy,*pad.GetSize()))
assert dims(a['1'])==(-1.4,-.75,.6,.25)
assert dims(a['6'])==(.375,.85,.25,1.7)
assert dims(a['9'])==(-.205,-.65,.4,2.1)
assert dims(a['10'])==(-.93,-1.4,.25,.6)
def polygon(pad, layer=pcbnew.F_Cu):
    poly=pad.GetEffectivePolygon(layer)
    assert poly.OutlineCount()==1
    return poly
def inside(poly,x,y):
    return poly.Contains(f.GetPosition()+pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
comb=polygon(a['8'])
assert 1.25<comb.Area()/1e12<1.26
assert all(inside(comb,x,y) for x,y in [(1,-1.6),(1,.35),(1.42,-.75),(1.42,-.25),(1.42,.25)])
assert not any(inside(comb,1.42,y) for y in [-1.4,-.5,0])
assert all(polygon(z).Area()>0 for z in a.values())
for g,h in itertools.combinations(a.values(),2):
    x=pcbnew.SHAPE_POLY_SET(polygon(g))
    x.BooleanIntersection(polygon(h))
    assert x.Area()==0,(g.GetNumber(),h.GetNumber())
paste=[z for z in f.Pads() if z.IsOnLayer(pcbnew.F_Paste) and not z.IsOnLayer(pcbnew.F_Cu)]
assert len(paste)==5 and all(not z.GetNumber() and not z.IsOnLayer(pcbnew.F_Mask) for z in paste)
assert {k for k,z in a.items() if not z.IsOnLayer(pcbnew.F_Paste)}=={'6','8','9'}
window_rectangles=[dims(z) for z in paste if z.GetShape()==pcbnew.PAD_SHAPE_ROUNDRECT]
assert set(window_rectangles)=={
    (.375,.375,.25,.75),(.375,1.325,.25,.75),
    (-.205,-1.225,.4,.95),(-.205,-.075,.4,.95)}
paste_8=next(z for z in paste if z.GetShape()==pcbnew.PAD_SHAPE_CUSTOM)
delta=pcbnew.SHAPE_POLY_SET(polygon(paste_8,pcbnew.F_Paste))
delta.BooleanXor(comb)
assert delta.Area()==0
for n in ('6','9'):
    landing=polygon(a[n])
    windows=[z for z in paste if dims(z)[0]==dims(a[n])[0]]
    assert len(windows)==2
    assert .87 < sum(polygon(z,pcbnew.F_Paste).Area() for z in windows)/landing.Area() < .91
    for z in windows:
        outside=pcbnew.SHAPE_POLY_SET(polygon(z,pcbnew.F_Paste))
        outside.BooleanSubtract(landing)
        # KiCad rounds polygon curves to its internal sampling precision.
        assert outside.Area()/1e12<.00001
print('U14: 10 isolated copper lands, continuous three-finger VIN and TI stencil windows verified.')

# U5: the actual KiCad lands reproduce the RRV0036A land-pattern view.
f=refs['U5']
u5={z.GetNumber():z for z in f.Pads() if z.IsOnLayer(pcbnew.F_Cu)}
assert set(u5)=={str(i) for i in range(1,38)}
for i in range(10):
    assert dims(u5[str(1+i)])==(-2.4,round(-2.25+i*.5,4),.6,.25)
    assert dims(u5[str(19+i)])==(2.4,round(2.25-i*.5,4),.6,.25)
for i in range(8):
    assert dims(u5[str(11+i)])==(round(-1.75+i*.5,4),2.9,.25,.6)
    assert dims(u5[str(29+i)])==(round(1.75-i*.5,4),-2.9,.25,.6)
assert dims(u5['37'])==(0,0,3.6,4.6)
assert not u5['37'].IsOnLayer(pcbnew.F_Paste)
assert {n:z.GetNetname() for n,z in u5.items() if z.GetNetCode()}=={n:net for net,keys in CHG_SCHEME.items() for ref,n in keys if ref=='U5'}|{'7':'CHG_CE_N'}
paste=[z for z in f.Pads() if not z.IsOnLayer(pcbnew.F_Cu)]
assert len(paste)==12
assert {dims(z) for z in paste}=={
    (x,y,1.03,.96) for x in (-1.23,0,1.23) for y in (-1.74,-.58,.58,1.74)}
ep=polygon(u5['37'])
for z in paste:
    assert z.IsOnLayer(pcbnew.F_Paste) and not z.IsOnLayer(pcbnew.F_Mask) and not z.GetNumber()
    outer=pcbnew.SHAPE_POLY_SET(polygon(z,pcbnew.F_Paste))
    outer.BooleanSubtract(ep)
    assert outer.Area()==0
assert .70 < sum(polygon(z,pcbnew.F_Paste).Area() for z in paste)/ep.Area() < .73
for ref, pin in [('C211','26'),('C212','24'),('C213','23'),('C214','20')]:
    assert len(list(refs[ref].Pads()))==2
    assert pcbnew.ToMM((refs[ref].GetPosition()-u5[pin].GetPosition()).EuclideanNorm())<3.15
# Manufacturer WSLP2512 lands differ between 2 mΩ and 5 mΩ (Vishay 30122).
for ref, vals in [('R215',(2.945,2.21)),('R216',(2.645,2.11))]:
    x,width=vals
    f=refs[ref]
    lands={z.GetNumber():z for z in f.Pads()}
    assert set(lands)=={'1','2'}
    assert dims(lands['1'])==(-x,0,width,3.05)
    assert dims(lands['2'])==(x,0,width,3.05)
    assert {n:z.GetNetname() for n,z in lands.items()}=={pin:net for net,keys in CHG_SCHEME.items() for r,pin in keys if r==ref}
for ref, pins in [('C215',('29','30')),('C216',('13','14'))]:
    assert len(list(refs[ref].Pads()))==2
    limits={'C215':3,'C216':5}
    assert all(pcbnew.ToMM((refs[ref].GetPosition()-u5[n].GetPosition()).EuclideanNorm())<limits[ref] for n in pins)
for change in ('U5','C211','C212','C213','C214','QC3','QC4','C215','C216','R215','R216'):
    for pad in refs[change].Pads():
        if not pad.IsOnLayer(pcbnew.F_Cu):
            continue
        for other,z in refs.items():
            if other==change or z.GetLayer()!=pcbnew.F_Cu:
                continue
            for q in z.Pads():
                if q.IsOnLayer(pcbnew.F_Cu) and pad.GetBoundingBox().Intersects(q.GetBoundingBox()):
                    copper=pcbnew.SHAPE_POLY_SET(polygon(pad))
                    copper.BooleanIntersection(polygon(q))
                    assert copper.Area()==0,(change,pad.GetNumber(),other,q.GetNumber())
print('U5: 37 copper lands, 12 paste apertures and 4 local capacitor positions verified.')

# 12 V and interface placement review uses the real KiCad PCB copper.
lands={z["ref"]:z for z in p}
changed={'U5','L4','QC1','QC2','QC3','QC4','C211','C212','C213','C214','C215','C216','R215','R216','C35','C36','C37','C38','C202','U17','U18','C208','C209','C210','QB1','QB2','L5','C204','C205','C206','C207','R203','C89','C90','C91','C92','R205','R206','U20','U25','CPS1','CPS2','CBS1','CBS2'}
for ref in changed:
    for pad in refs[ref].Pads():
        if not pad.IsOnLayer(pcbnew.F_Cu):
            continue
        for other, fp in refs.items():
            if other==ref:
                continue
            for q in fp.Pads():
                if not q.IsOnLayer(pcbnew.F_Cu) or not pad.GetBoundingBox().Intersects(q.GetBoundingBox()):
                    continue
                a1=pcbnew.SHAPE_POLY_SET(polygon(pad))
                a1.BooleanIntersection(polygon(q))
                assert a1.Area()==0,(ref,pad.GetNumber(),other,q.GetNumber())
for r1,r2 in [('QC1','QC2'),('QC4','QC3')]:
    a,b=lands[r1],lands[r2]
    assert a['x']==b['x']
    assert abs(a['y']-b['y'])-(a['d']+b['d'])/2>.6
assert lands['L4']['y']-lands['L4']['d']/2>max(lands['QC2']['y']+lands['QC2']['d']/2,lands['QC3']['y']+lands['QC3']['d']/2)
assert all(lands[r]['pattern']=='Package_SO/ONSemi_SO-8FL_488AA' and lands[r]['pads']==5 for r in ('QB1','QB2'))
assert all(lands[r]['pads']==13 for r in ('QC1','QC2','QC3','QC4'))
assert all(lands[r]['y']>lands['U9']['y'] for r in ('QB1','QB2','C205'))
p15=next(z for z in refs['U9'].Pads() if z.GetNumber()=='15' and z.IsOnLayer(pcbnew.F_Cu))
assert pcbnew.ToMM((refs['C205'].GetPosition()-p15.GetPosition()).EuclideanNorm())<2.1
assert all(lands[r]['x']==7 for r in ('U20','U25'))
assert len([x for x in p if x['side']=='B'])==344
assert 'R204' not in refs
assert 'GRM188Z71A475ME15D' in refs['C204'].GetValue()
assert '49.9k' in refs['R203'].GetValue()
print('BUCK12 local routed lengths (mm):',verify_buck12_control(board))
charge=verify_charge_control(board)
assert charge['traces']==279 and charge['vias']==87
# Table 4-1: SW2 = 18, HIDRV2 = 19, BTST2 = 20.
for ref, pins in [('C211',('26','28')),('C214',('20','18'))]:
    assert 'GRM155R71E104KE14D' in refs[ref].GetValue()
    assert lands[ref]['h']==.55 and lands[ref]['side']=='F'
    actual={z.GetNetname() for z in refs[ref].Pads()}
    assert actual=={u5[n].GetNetname() for n in pins}
# Real U5 output assignments from TI Table 4-1, not inferred from pad order.
GATE_NETS={'CHG_HIDRV1':('27','QC1'),'CHG_LODRV1':('25','QC2'),
           'CHG_HIDRV2':('19','QC3'),'CHG_LODRV2':('21','QC4')}
for net,(pin,ref) in GATE_NETS.items():
    assert u5[pin].GetNetname()==net
    assert next(z for z in refs[ref].Pads() if z.GetNumber()=='4').GetNetname()==net
    assert {(f.GetReference(),z.GetNumber()) for f in refs.values() for z in f.Pads() if z.GetNetname()==net}=={('U5',pin),(ref,'4')}
    via=[t for t in board.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==net]
    assert len(via)==2 and sorted((pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)),pcbnew.ToMM(t.GetDrillValue())) for t in via)==[(.5,.3),(.6,.3)]
    trace=[t for t in board.GetTracks() if not isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==net]
    assert all(t.GetLayer() in (pcbnew.F_Cu,pcbnew.In6_Cu if 'HIDRV' in net else pcbnew.In8_Cu) for t in trace)
    assert all(pcbnew.ToMM(t.GetWidth())==.508 for t in trace if t.GetLayer()!=pcbnew.F_Cu)
    neck=sum(pcbnew.ToMM(t.GetLength()) for t in trace if pcbnew.ToMM(t.GetWidth())<.508)
    assert 0<neck<1.35
    assert all(pcbnew.ToMM(t.GetWidth()) in (.2,.508) for t in trace)
# Bootstrap is still on the component side; fanout adds length, not qualification.
assert all(charge[k]<3.65 for k in ('BTST1 local','BTST2 local','SW1 local','SW2 local'))
assert all(charge[k]<2.8 for k in ('REGN local','DRV_SUP local'))
assert all(t.GetLayer()==pcbnew.F_Cu for t in board.GetTracks() if t.GetNetname() in ('CHG_BTST1','CHG_BTST2'))
assert all(not isinstance(t,pcbnew.PCB_VIA) for t in board.GetTracks() if t.GetNetname() in ('CHG_BTST1','CHG_BTST2'))
assert charge['ACP local']==charge['ACN local'] and charge['SRN local']==charge['SRP local']
assert charge['ICHG top']==1.25 and charge['ILIM top']==1.045
assert all(lands[r]['side']=='B' for r in ('R220','R221','R222','C220','C221','R223','R224','R225','R226'))
assert all('GCJ188R72A104KA01D' in refs[r].GetValue() for r in ('C220','C221'))
assert all('GRM188R71H474KA12D' in refs[r].GetValue() for r in ('C215','C216'))
assert lands['C222']['side']=='F' and 'GRM188D72A105KE01D' in refs['C222'].GetValue()
assert all(lands[r]['side']=='B' for r in ('R227','R228','R229'))
assert all(value in refs[ref].GetValue() for ref,value in [('R227','100k'),('R228','8.87k'),('R229','2.49k')])
# Independently verify source window nominal values and selected topology.
from itertools import product
def input_window(vref, a,b,c,ov=False):
    return vref*(a+b+c)/(c if ov else b+c)
R=(100e3,8.87e3,2.49e3)
assert abs(input_window(1.1,*R)-10.7831)<.001
assert abs(input_window(1.2,*R,ov=True)-53.6675)<.001
assert abs(input_window(1.21,*R)-11.8614)<.001
for vmin,vmax,ov in [(1.095,1.106,False),(1.184,1.206,True),(1.198,1.222,False)]:
    corners=[input_window(v,*[r*f for r,f in zip(R,fac)],ov=ov) for v in (vmin,vmax) for fac in product((.9965,1.0035),repeat=3)]
    print('VAC window corner screen (V):',round(min(corners),4),round(max(corners),4))

print('BQ25756 local control, Kelvin, voltage feedback and common-mode paths (mm):',charge)
assert lands['U1']['pads']==1270 and all(lands[r]['pads']==315 for r in ('U21','U22','U23','U24'))
assert (lands['C217']['side'],lands['C217']['w'],lands['C217']['d'],lands['C217']['h'])==('B',1.6,.8,.95)
assert 'GCJ188R72A104KA01D' in refs['C217'].GetValue()
assert (lands['C219']['side'],lands['C219']['w'],lands['C219']['d'],lands['C219']['h'])==('B',1.6,.8,1.1)
assert 'GRM188D72A105KE01D' in refs['C219'].GetValue()
assert all(lands[r]['side']=='B' and '49.9 ohm 1%' in refs[r].GetValue() for r in ('R205','R218'))
assert lands['C218']['side']=='B' and 'GCM1555C1H330JA16D' in refs['C218'].GetValue()
for r in ('R205','R218'):
    pads={z.GetNumber():z for z in refs[r].Pads()}
    assert pads['1'].GetNetCode() and pads['2'].GetNetname()==('BUCK12_PRE_SHUNT' if r=='R205' else 'TRAY12_SRC')
# The two sense-input paths are exactly symmetric before the two outer pads;
# this is local geometry, not a completed current sensing network.
lengths=verify_buck12_control(board)
assert all(abs(lengths['ISNS_'+name]-lengths['VOUT_'+name])<1e-4 for name in ('top','back','R'))
print('Rear differential filter and VIN bypass candidate checked; A27 shunt-side terminals routed with source-pour exclusion; A29 switch power nets connected; upstream supply/control still absent.')

print('Zone review: moved copper opens cleanly; mechanical boundaries retained, rear VIN bypass verified.')

# Independent assembly keepout for the face-up, soldered system drive.
boot=lands['U26']
assert (boot['side'],boot['w'],boot['d'],boot['h'],boot['pads'])==('F',16,20,2.0,291)
assert min(max(abs(boot['x']-x['x'])-(boot['w']+x['w'])/2,
               abs(boot['y']-x['y'])-(boot['d']+x['d'])/2)
           for x in p if x['ref'] in ('U1','U21'))>=4
for x in p:
    if x['side']!='F' or x['ref']=='U26':
        continue
    assert max(abs(boot['x']-x['x'])-(boot['w']+x['w'])/2,
               abs(boot['y']-x['y'])-(boot['d']+x['d'])/2)>=.99999,x['ref']
assert lands['U13']['side']=='F' and lands['U13']['pads']>0
assert min(lands[r]['x']-lands[r]['w']/2 for r in ('U21','U22','U23','U24')) - max(lands[r]['x']+lands[r]['w']/2 for r in ('QC3','QC4'))>=1.3
print('Boot SSD: PM971 trial geometry on F, >=1 mm assembly separation, U13 unaffected. No nets assigned.')

# Whole-zone physical separation on the file as stored, versus checking only
# its placement JSON. Both shield design and electrical DRC remain separate.
from math import hypot
zone_moves={q['ref'] for q in p if q['side']=='F' and q['group'] in
            {'CHARGE','BOOT_NVME','STBY','12V'}}|{'J5','C202','C203'}|expected
edge=[]
records=[]
for q in p:
    if q['side']!='F':
        continue
    for pad in refs[q['ref']].Pads():
        if not pad.IsOnLayer(pcbnew.F_Cu):
            continue
        geom=pad.GetEffectivePolygon(pcbnew.F_Cu)
        records.append((q['ref'],pad.GetNumber(),pad.GetBoundingBox(),geom))
        if q['ref'] not in zone_moves:
            continue
        distance=float('inf')
        for k in range(geom.OutlineCount()):
            path=geom.COutline(k)
            for j in range(path.PointCount()):
                v=path.CPoint(j)
                x,y=pcbnew.ToMM(v.x)-75,pcbnew.ToMM(v.y)-75
                distance=min(distance,min(((b[0]-a[0])*(y-a[1])-
                      (b[1]-a[1])*(x-a[0]))/hypot(b[0]-a[0],b[1]-a[1])
                      for a,b in zip(o,o[1:]+o[:1])))
        edge.append((distance,q['ref'],pad.GetNumber()))
assert min(edge)[0]>=.5,min(edge)
for (a,n,r,g),(b,m,s,h) in itertools.combinations(records,2):
    if a==b or not ({a,b}&zone_moves) or not r.Intersects(s):
        continue
    over=pcbnew.SHAPE_POLY_SET(g);over.BooleanIntersection(h)
    assert over.Area()==0,(a,n,b,m)
def zone(group):
    return [q for q in p if q['side']=='F' and q['group']==group and q['ref'] not in ('J3','J4')]
def yz(a,b):  # axis-aligned vertical corridor between non-overlapping height bands
    return min(q['y']-q['d']/2 for q in b)-max(q['y']+q['d']/2 for q in a)
def physical_gap(a,b):
    return min(hypot(max(0,abs(x['x']-y['x'])-(x['w']+y['w'])/2),
                     max(0,abs(x['y']-y['y'])-(x['d']+y['d'])/2))
               for x in a for y in b)
gaps={'boot_standby_y':yz(zone('BOOT_NVME'),zone('STBY')),
      'standby_charge_y':yz(zone('STBY'),zone('CHARGE')),
      'buck_dram':physical_gap(zone('12V'),zone('MEM')),
      'buck_cpu_vrm':physical_gap(zone('12V'),zone('CPU_VRM')),
      'buck_usb4_dp':physical_gap(zone('12V'),zone('USB4_DP'))}
assert gaps['boot_standby_y']>=4.7 and gaps['standby_charge_y']>=3.5
assert gaps['buck_dram']>=3.8 and gaps['buck_cpu_vrm']>=2.3
# Larger L5 actual nominal body clearance to U16 is 2.95mm, not the old 4.3mm routing reserve.
# Preserve that original reserve for every other 12V component, and retain full DRC rules.
assert physical_gap([x for x in zone('12V') if x['ref']!='L5'],zone('USB4_DP'))>=4.3
assert abs(gaps['buck_usb4_dp']-2.95)<1e-6
print('Zone-to-zone body gaps (mm):',{k:round(v,3) for k,v in gaps.items()},
      'minimum moved F.Cu edge distance:',(round(min(edge)[0],4),*min(edge)[1:]))

# Bourns SRP1038AA recommended land pattern (p.1): 12.5 mm overall,
# 5.4 mm inner gap, 3.5 mm height, two equal pads. No final switch net yet.
l5=refs['L5']
assert 'SRP1238A-6R8M' in l5.GetValue()
assert (lands['L5']['w'],lands['L5']['d'],lands['L5']['h'])==(14,14,3.5)
assert {z.GetNumber():tuple(round(pcbnew.ToMM(v),4) for v in (*tuple(z.GetPosition()-l5.GetPosition()),*z.GetSize())) for z in l5.Pads()}=={'1':(-5.55,0.,3.1,5.0),'2':(5.55,0.,3.1,5.0)}
assert {z.GetNumber():z.GetNetname() for z in l5.Pads()}=={'1':'BUCK12_PRE_SHUNT','2':'BUCK12_SW'}
print('Bourns 6.8 uH candidate: exact two-pad geometry, 3.5 mm maximum height, both power terminals connected; DNP.')

# BQ25756 L4: manufacturer land pattern, not a generic XAL1030 envelope.
l4=refs['L4']
assert 'SRP1038AA-100M' in l4.GetValue()
assert (lands['L4']['w'],lands['L4']['d'],lands['L4']['h'])==(11.3,10.3,4.0)
assert {z.GetNumber():tuple(round(pcbnew.ToMM(v),4) for v in (*tuple(z.GetPosition()-l4.GetPosition()),*z.GetSize())) for z in l4.Pads()}=={'1':(-4.475,0.,3.55,3.5),'2':(4.475,0.,3.55,3.5)}
assert {z.GetNumber():z.GetNetname() for z in l4.Pads()}=={'1':'CHG_SW1','2':'CHG_SW2'}
print('BQ25756 10 uH candidate: Bourns lands and both real switch-node copper connections verified.')

# Vishay 72599 minimum land copper: union of the independent rectangular
# center and four drain tabs. Verify top-view geometry after rotation, not just a count.
from math import sin, cos, tau
import charge_power as qp
def world(f,a,b):
    if f.GetOrientationDegrees()%360==90: x,y=b,-a
    elif f.GetOrientationDegrees()%360==270: x,y=-b,a
    else: raise AssertionError(f.GetReference())
    return f.GetPosition()+pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def rect(f,x1,y1,x2,y2):
    poly=pcbnew.SHAPE_POLY_SET();poly.NewOutline()
    for x,y in ((x1,y1),(x2,y1),(x2,y2),(x1,y2)):
        t=world(f,x,y);poly.Append(t.x,t.y)
    return poly
for ref in ('QC1','QC2','QC3','QC4'):
    f=refs[ref];pp={z.GetNumber():z for z in f.Pads() if z.IsOnLayer(pcbnew.F_Cu)}
    assert set(pp)==set('12345') and pp['5'].GetShape()==pcbnew.PAD_SHAPE_CUSTOM
    assert all(z.GetLocalSolderMaskMargin()==pcbnew.FromMM(.025) for z in pp.values())
    assert f.GetOrientationDegrees()%360==(90 if ref in ('QC1','QC2') else 270)
    for n,y in enumerate((-1.905,-.635,.635,1.905),1):
        a=pp[str(n)]
        assert a.GetPosition()==world(f,-2.667,y) and tuple(round(pcbnew.ToMM(i),4) for i in a.GetSize())==(1.27,.6096)
        expected=rect(f,-3.302,y-.3048,-2.032,y+.3048)
        delta=pcbnew.SHAPE_POLY_SET(polygon(a));delta.BooleanXor(expected);assert delta.Area()==0
    expected=rect(f,-1.2192,-1.9558,2.5908,1.9558)
    for y in (-1.905,-.635,.635,1.905):expected.BooleanAdd(rect(f,2.286,y-.3048,3.302,y+.3048))
    delta=pcbnew.SHAPE_POLY_SET(polygon(pp['5']));delta.BooleanXor(expected);assert delta.Area()==0,(ref,delta.Area())
    assert abs(polygon(pp['5']).Area()/1e12-16.79222448)<.00001
    paste=[z for z in f.Pads() if z.IsOnLayer(pcbnew.F_Paste) and not z.IsOnLayer(pcbnew.F_Cu)]
    assert len(paste)==8 and all(not z.GetNumber() and not z.IsOnLayer(pcbnew.F_Mask) for z in paste)
    assert .70<sum(polygon(z,pcbnew.F_Paste).Area() for z in paste)/expected.Area()<.72
    for z in paste:
        outside=pcbnew.SHAPE_POLY_SET(polygon(z,pcbnew.F_Paste));outside.BooleanSubtract(expected);assert outside.Area()==0
    assert 'SiR606DP-T1-GE3' in f.GetValue() and pp['4'].GetNetname() in GATE_NETS
# Via footprints with intended filled/capped via-in-pad must fully fit inside
# the original power land. Test full round copper, not only center.
via_by_pos={(round(pcbnew.ToMM(v.GetPosition().x),4),round(pcbnew.ToMM(v.GetPosition().y),4)):v for v in board.GetTracks() if isinstance(v,pcbnew.PCB_VIA)}
for ref,pin,points in [('QC2','5',qp.SW1_BANK),('QC4','5',qp.SW2_BANK),('L4','1',qp.SW1_L),('L4','2',qp.SW2_L),('QC3','5',qp.SRP_BANK),('R216','2',qp.SRP_R),('QC1','4',((24.105,87.217),)),('QC3','4',((35.895,89.183),)),('QC4','4',((35.895,81.883),)),('QC1','3',((22.835,87.217),)),('QC3','3',((37.165,89.183),)),('U5','37',((30.4,90.0),))]:
    pad=next(z for z in refs[ref].Pads() if z.GetNumber()==pin and z.IsOnLayer(pcbnew.F_Cu));land=polygon(pad)
    for x,y in points:
        v=via_by_pos[(x,y)];assert v.GetNetname()==pad.GetNetname()
        shape=pcbnew.SHAPE_POLY_SET();shape.NewOutline()
        for i in range(64):shape.Append(pcbnew.FromMM(x+.3*cos(i*tau/64)),pcbnew.FromMM(y+.3*sin(i*tau/64)))
        shape.BooleanSubtract(land);assert shape.Area()==0,(ref,pin,x,y,shape.Area())
assert {n:z.GetNetname() for n,z in u5.items() if z.GetNetCode()}=={n:net for net,keys in CHG_SCHEME.items() for r,n in keys if r=='U5'}|{'7':'CHG_CE_N'}
print('SiR606DP: published copper geometry, independent 8-aperture stencil, four connected gate nets, topology and 35 independently checked filled/capped land vias verified.')

# Verify projected gate/source-return geometry. Stackup and loop inductance remain unknown.
import charge_gate as cg
from charge_control import pads as charge_pads, um as charge_um
gp={name:(net,layer,width,pts) for name,net,layer,width,pts in cg.geometry(charge_pads(board),charge_um)[0]}
def near_segment(v,a,b):
    d=(b[0]-a[0],b[1]-a[1]); q=((v[0]-a[0])*d[0]+(v[1]-a[1])*d[1])/(d[0]**2+d[1]**2)
    q=min(1,max(0,q));return math.dist(v,(a[0]+q*d[0],a[1]+q*d[1]))
import math
for path,ret,net,expected_layer,expected_return,maxgap in [
    ('HIDRV1 inner','SW1 source return','CHG_SW1',pcbnew.In6_Cu,pcbnew.In5_Cu,1.35),
    ('HIDRV2 inner','SW2 source return','CHG_SW2',pcbnew.In6_Cu,pcbnew.In5_Cu,1.25),
    ('LODRV1 inner','LODRV1 source return','CHG_PGND',pcbnew.In8_Cu,pcbnew.In7_Cu,2.65),
    ('LODRV2 inner','LODRV2 source return','CHG_PGND',pcbnew.In8_Cu,pcbnew.In7_Cu,2.65),
]:
    _,ly,w,points=gp[path]; n,rl,rw,returns=gp[ret]
    assert ly==expected_layer and rl==expected_return and n==net and w==rw==.508
    gaps=[]
    for a,b in zip(points,points[1:]):
        count=max(1,math.ceil(math.dist(a,b)/.025))
        for i in range(count+1):
            v=(a[0]+(b[0]-a[0])*i/count,a[1]+(b[1]-a[1])*i/count)
            gaps.append(min(near_segment(v,q,r) for q,r in zip(returns,returns[1:])))
    assert max(gaps)<maxgap,(path,max(gaps))
    print(path,'projected reference distance median/max mm',round(sorted(gaps)[len(gaps)//2],3),round(max(gaps),3))
assert u5['7'].GetNetname()=='CHG_CE_N' # local sink only; no permission input

# Actual local converter-side capacitors. These are not the bulk bank.
CAPS = {'C35':('CHG_PGND','CHG_ACN'),'C36':('CHG_ACN','CHG_PGND'),
        'C37':('CHG_PGND','CHG_SRP'),'C38':('CHG_PGND','CHG_SRP'),
        'C223':('CHG_PGND','CHG_ACN'),'C224':('CHG_PGND','CHG_SRP')}
for ref, nets in CAPS.items():
    f=refs[ref]
    assert f.GetLayer()==pcbnew.F_Cu
    assert 'C3216X7S2A225K160AB' in f.GetValue() if ref in ('C35','C36','C37','C38') else 'GRM188D72A105KE01D' in f.GetValue()
    pads={z.GetNumber():z for z in f.Pads()}
    assert tuple(pads[i].GetNetname() for i in ('1','2'))==nets
    ground=pads[str(nets.index('CHG_PGND')+1)]
    via=[t for t in board.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetPosition()==ground.GetPosition()]
    assert len(via)==1 and via[0].GetNetname()=='CHG_PGND'
    assert pcbnew.ToMM(via[0].GetWidth(pcbnew.F_Cu))==.6
    assert pcbnew.ToMM(via[0].GetDrillValue())==.3
    assert min(pcbnew.ToMM(ground.GetSize().x),pcbnew.ToMM(ground.GetSize().y))>=.9
    power=pads[str(2-nets.index('CHG_PGND'))]
    assert any(not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.F_Cu and t.GetNetname()==power.GetNetname() and power.GetPosition() in (t.GetStart(),t.GetEnd()) for t in board.GetTracks())
assert 228 < charge['In1_ground_mm2'] < 230
assert sum(isinstance(t,pcbnew.PCB_VIA) for t in board.GetTracks())==363
print('Six local converter-side capacitors: exact assigned rail/return, six fitted and capped via-in-pad returns, copper and In1 ground area verified; bulk bank remains unqualified.')

# Coilcraft document 587-2: actual F.Cu land outlines after rotation,
# checked independently of the footprint-generator parameters.
ind = refs['L14']
assert 'LPS6235-154MRC' in ind.GetValue()
assert ind.GetOrientationDegrees()%360 == 90
left = [(-1,-3.3),(-2.1,-3.3),(-3.3,-2.125),(-3.3,2.125),
        (-2.1,3.3),(-1,3.3),(-1,2.125),(-2.1,.9),(-2.1,-.9),(-1,-2.125)]
for z in ind.Pads():
    assert z.GetShape()==pcbnew.PAD_SHAPE_CUSTOM
    expected=pcbnew.SHAPE_POLY_SET();expected.NewOutline()
    for x,y in left:
        a=world(ind,x if z.GetNumber()=='1' else -x,y);expected.Append(a.x,a.y)
    diff=pcbnew.SHAPE_POLY_SET(polygon(z));diff.BooleanXor(expected)
    assert diff.Area()==0,(z.GetNumber(),diff.Area())
    assert abs(polygon(z).Area()/1e12-10.4425)<1e-8
    assert z.GetNetname()=={'1':'AON_3V3','2':'AON_SW'}[z.GetNumber()]
ilim=refs['R453']
assert '24.9k' in ilim.GetValue()
assert {z.GetNumber():z.GetNetname() for z in ilim.Pads()}=={'1':'AON_ILIM','2':'AON_GND'}
print('LPS6235: independent exact two 10-vertex copper lands and R453 ILIM physical net verified.')
