"""Inspect geometric-only U1, cross-reference both stencil observations."""
import csv
import math
from collections import Counter
import pcbnew as k


def check_p5(refs,meta,base):
    f=refs['U1']
    assert f.GetFPID().GetLibNickname()=='SM128_P5'
    excluded=k.FP_DNP|k.FP_EXCLUDE_FROM_BOM|k.FP_EXCLUDE_FROM_POS_FILES
    assert f.GetAttributes()&excluded==excluded
    assert f.GetLayer()==k.F_Cu and f.GetOrientationDegrees()==0
    assert meta['cpu_ballout_verified'] is False
    assert len(list(f.Pads()))==1270
    xy={}
    for p in f.Pads():
        assert p.GetNetCode()==0 and p.GetShape()==k.PAD_SHAPE_CIRCLE
        assert p.IsOnLayer(k.F_Cu) and p.IsOnLayer(k.F_Mask)
        assert not p.IsOnLayer(k.F_Paste) and not p.IsOnLayer(k.B_Cu)
        assert tuple(p.GetSize())==(350000,350000)
        assert p.GetLocalSolderMaskMargin()==50000
        assert p.GetNumber() not in xy
        xy[p.GetNumber()]=tuple(round(k.ToMM(v),6) for v in p.GetPosition()-f.GetPosition())
    centres=set(xy.values())
    assert len(centres)==1270
    assert centres=={(-x,y) for x,y in centres}=={(x,-y) for x,y in centres}
    assert max(abs(x) for x,y in centres)==18.8 and max(abs(y) for x,y in centres)==11.3
    counts=Counter(y for x,y in centres)
    assert len(counts)==69 and counts[0]==42 and counts[11.3]==35 and counts[8.5]==2
    assert (0,0) not in centres and (.5,0) in centres and (18.8,11.3) not in centres
    by_x=sorted(centres)
    distance=1
    for i,(x,y) in enumerate(by_x):
        for u,v in by_x[i+1:]:
            if u-x>distance:break
            distance=min(distance,math.hypot(u-x,v-y))
    assert abs(distance-math.sqrt(.41))<1e-6
    with (base/'FP8-study.csv').open(encoding='utf-8-sig') as stream:
        rows=list(csv.DictReader(stream))
    with (base/'fp8-observations.csv').open(encoding='utf-8-sig') as stream:
        observations=list(csv.DictReader(stream))
    assert len(rows)==len(observations)==1270
    for i,(row,obs) in enumerate(zip(rows,observations),1):
        name=f'TMP{i:04}'
        assert row['trial_id']==obs['trial_id']==name
        x,y=xy[name]
        assert (x,y)==(float(row['local_x_mm']),float(row['local_y_mm']))
        assert (x,y)==(float(obs['x_mm']),float(obs['y_mm']))
        assert (round(x-1.55,2),round(y-11,2))==(float(row['enclosure_x_mm']),float(row['enclosure_y_mm']))
        assert row['status']=='INFERRED_XY_ONLY_NO_PINOUT_DNP'
        for s in ('NBZip','XZZ'):
            err=math.hypot(x-float(obs[s+'_fit_x_mm']),y-float(obs[s+'_fit_y_mm']))
            assert err<.25 and abs(err-float(obs[s+'_residual_mm']))<.000002
    for s in ('NBZip','XZZ'):
        assert len({(o[s+'_px'],o[s+'_py']) for o in observations})==1270
    items={a['ref']:a for a in meta['components']}
    cpu=items['U1']
    for i in range(1,7):
        coil=items[f'LP{i}']
        assert abs(round(abs(coil['x']-cpu['x'])-(coil['w']+cpu['w'])/2,4)-.9)<1e-6
    for i in range(39,81):
        c=items[f'C{i}']
        assert c['side']=='B'
        assert abs(c['x']-cpu['x'])+c['w']/2<=20
        assert abs(c['y']-cpu['y'])+c['d']/2<=12.5
    print('P5 U1: 1270 temporary IDs, unconnected, DNP, no paste. Minimum centre spacing %.4f mm. 42 rear MLCC positions within projection.'%distance)
