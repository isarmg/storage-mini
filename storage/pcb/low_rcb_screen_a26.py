"""A26 screened independent 3.3V protection alternatives; A25 PCB unchanged."""
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent
j=json.loads((R/'m2-a25-power-budget.json').read_text());g=json.loads((R/'m2-a25-native-geometry.json').read_text());i=7/3.135;old=j['static_low_voltage_margin_V_assumed'];a=[]
for name,diode,reason in [('TPS259814L + LTC4352HDD + CSD17577Q3A',.040,'LTC4352 2.9V minimum and 40mV maximum forward regulation, additional actual route and hot MOSFET still unqualified'),('TPS259814L + LTC4372HDD + CSD17577Q3A',.045,'LTC4372 min2.5V and 45mV threshold; pulsed control and gate recharge require hot transient evaluation')]:
 v=.0084*i+diode;eq=v/i;newmargin=old+.045*i-v
 a.append({'candidate':name,'efuse_3A_max_Ron_ohm':.0084,'diode_controller_forward_max_screen_V':diode,'combined_voltage_drop_V':v,'equivalent_Ron_ohm':eq,'max_mosfet_Ron_ohm_to_stay_within_diode_threshold':diode/i,'screened_socket_static_margin_V_before_new_copper':newmargin,'extra_drop_allowed_for_30mV_target_V':newmargin-.03,'extra_drop_allowed_for_50mV_target_V':newmargin-.05,'not_qualified':True,'why':reason})
regions=[]
for k,(x,y) in enumerate([(-45,-39.5),(-17,-38.1),(30.5,-38.2),(44,-39.5)],1):
 refs=[f'U{10+k}']+[f'C{70+10*k+r}' for r in range(3)]+[f'R{70+10*k+r}' for r in range(4)]
 boxes=[g['components'][r]['bbox'] for r in refs];l=min(z[0] for z in boxes);t=min(z[1] for z in boxes);u=max(z[2] for z in boxes);v=max(z[3] for z in boxes)
 regions.append({'slot':k,'existing_real_branch_bbox_mm':[l,t,u,v],'bbox_area_mm2':(u-l)*(v-t),'existing_actual_total_footprint_bbox_area_mm2':sum((z[2]-z[0])*(z[3]-z[1]) for z in boxes),'new_3IC_minimum_BODY_area_only_mm2':2*2+3*3+3.3*3.3,'additional_passives_and_clearance_not_included':True})
res={'status':'A25 remains the sole actual board; no A26 low-RCB circuit is placed or qualified','old_A25_static_margin_V':old,'drive_current_A':i,'candidate_comparison':a,'other_rejections':{'TPS25948':'3.5V minimum input exceeds rail','TPS25981_only':'external FET figure only blocks when OFF; no always true RCB','SLG59M1714':'off-state only RCB','LTC4412':'32mV reverse OFF threshold and slow gate, PFET 3.3V gate headroom','LM74700D':'3.9V startup exceeds 3.3V','LM74800':'vendor ideal-only schematic powers VS on cathode; body-diode startup at minimum 3.312V and 2.85V max POR not established'},'A25_actual_regions':regions,'TPS25981_R2212_reference_threshold_A_at_12V':[2.64,2.98,3.32],'candidate_R2430_1percent_scaled_screen_A':[2.64*2212/(2430*1.01),3.32*2212/(2430*.99)],'candidate_FET_cold_Ron_max_4p5V_ohm':.0064,'FET_hot_Ron_assumed_1p6_times_not_guaranteed_ohm':.0064*1.6,'reverse_transient_DUT_not_qualified':True,'A25_no_changes':True}
print(json.dumps(res,indent=2))
