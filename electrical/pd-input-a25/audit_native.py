"""Read-only A39/A40 electrical-placement and conditional power screening."""
import argparse, csv, hashlib, json
from pathlib import Path
import pcbnew
p=argparse.ArgumentParser()
p.add_argument('--board-dir', type=Path, default=Path(__file__).resolve().parents[1]/'mainboard')
a=p.parse_args()
board=a.board_dir/'SM128-mainboard.kicad_pcb'
bom=a.board_dir/'a39-placement-bom.csv'
b=pcbnew.LoadBoard(str(board))
refs={f.GetReference():f for f in b.GetFootprints()}
with bom.open(encoding='utf-8-sig') as f:
    rows={row['reference']:row for row in csv.DictReader(f)}
selected=['J3','J4','U6','U7','D3','QE1','QE2','U8','U16','U17','U18','U49','U51','U77','C430','C432','C841','C842',*[f'C{i}' for i in range(850,864)],'R850','R851','R852']
selected=[r for r in selected if r in rows]
def record(r):
    f=refs[r]; pads=list(f.Pads())
    return {'value':f.GetValue(),'footprint':str(f.GetFPID().GetLibNickname())+'/'+str(f.GetFPID().GetLibItemName()),
        'candidate':rows[r]['candidate_part_or_value'],'dnp':bool(f.GetAttributes() & pcbnew.FP_DNP),
        'pads':len(pads),'assigned':sum(bool(p.GetNetname()) for p in pads),
        'pad_names':sorted(p.GetNumber() for p in pads),'nets':sorted({p.GetNetname() for p in pads if p.GetNetname()})}
allpads=[p for f in refs.values() for p in f.Pads()]
tracks=list(b.GetTracks())
r={'board_sha256':hashlib.sha256(board.read_bytes()).hexdigest(),'bom_sha256':hashlib.sha256(bom.read_bytes()).hexdigest(),
   'footprints':len(refs),'pad_objects':len(allpads),'assigned_pad_objects':sum(bool(p.GetNetname()) for p in allpads),
   'assigned_nets':len({p.GetNetname() for p in allpads if p.GetNetname()}),
   'tracks':sum(not isinstance(t,pcbnew.PCB_VIA) for t in tracks),'routing_vias':sum(isinstance(t,pcbnew.PCB_VIA) for t in tracks),'zones':len(list(b.Zones())),
   'selected':{r:record(r) for r in selected}}
assert not any(r[x] for x in ('tracks','routing_vias','zones'))
assert all(x['assigned']==0 for x in r['selected'].values())
for j in ('J3','J4'):
    x=r['selected'][j]; names=x['pad_names']
    assert len(names)==34 and names.count('')==2 and names.count('SH')==8
    assert sorted(n for n in names if n not in ('','SH'))==sorted(f'{s}{i}' for s in 'AB' for i in range(1,13))
# numbers from the cited manufacturer table; positive values do not imply qualification.
r['tvs_screens']=[dict(part=n,vrwm=v,breakdown_max=br,clamp=cl,clamp_current_a=cur,
    vrwm_margin_from_50_9=round(v-50.9,3), powered_abs_margin_from_63=round(63-cl,3))
    for n,v,br,cl,cur in [('SMAJ48A',48,58.9,77.4,5.2),('SMAJ51A',51,62.7,82.4,4.9),('SMAJ54A',54,66.3,87.1,4.6),('SMAJ58A',58,71.2,93.6,4.3),('TDS5311P.C product-summary only',53,None,63,24)]]
r['voltage_state_screen']={'powered_recommended_max':51,'powered_abs_max':63,'unpowered_abs_max':24,'raw_48v_unpowered_abs_margin':24-48,'VBUS_LV_typ_48v':48*.42,'VBUS_LV_typ_50_4v':50.4*.42,'VBUS_LV_abs_max':24,'U6_VBUS_abs_max':28,'U6_VBUS_recommended_max':22,'VBUS_LV_max_current_a':.02}
# conservative full X7R temperature factor is only applied to the room-temperature typical sensitivity, NOT the joint-temperature data.
r['vbias_screen_nf']={'required_effective_min':40,'required_effective_max':140,
    'C850_typ_50v_hot_chart_old_A36':53,'C850_hot_x_0_9_initial_tol':53*.9,
    'C850_room_63v_example_52_x_0_9_x_0_85':52*.9*.85,
    'C850_nominal_high_10pct_and_15pct':100*1.1*1.15,
    'two_nominal_100nF':200,
    'C0G_68nF_min_initial_temp':68*.95*(1-.003),
    'C0G_68nF_max_initial_temp':68*1.05*(1+.003)}
r['pd_screens']=[dict(voltage=v,current=5,ideal_input_w=v*5,conditional_90pct_w=v*5*.9,
      ideal_cpu_ssd_only_margin_w=v*5-126,conditional_90pct_cpu_ssd_only_margin_w=v*5*.9-126,
      prior_A27_167_6w_input_budget_margin_w=round(v*5-167.6,3)) for v in (20,28,36,48)]
r['contact_screen']={'ideal_current_each_a':5/4,'per_contact_initial_max_ohm':.04,'ideal_equal_share_loop_ohm':2*.04/4,'ideal_equal_share_drop_v':5*2*.04/4,'ideal_equal_share_heat_w':5**2*2*.04/4}
r['cc_screen_pf']={'proposed_330pF_1pct_plus_TPD40pF':330*.99+40,'proposed_330pF_1pct_plus_TPD120pF':330*1.01+120,'remaining_to_controller_480pF':480-(330*1.01+120)}
print(json.dumps(r,indent=2,ensure_ascii=False))
