"""Manufacturer-parameter screening for the independent 5V + 2x3V3 system.
All dynamic/thermal quantities are engineering bounds/sensitivity, not qualification.
"""
import math,json
R1,R2=100e3,24.9e3
Vlo=.985*(1+(R1*.999)/(R2*1.001))
Vhi=1.015*(1+(R1*1.001)/(R2*.999))
V3lo=3.3*.9775;V3hi=3.3*1.015;I=.087;IO=.045;I5=2*(I+.0035)+.001
# Positive/static route drops are conditional on 18um copper and LDO branch topology.
# Actual route resistance is separately calculated from measured board traces.
screen=[]
for vin,biasfrac in ((8,.90),(15,.75),(25,.52),(48,.23),(60,.19)):
 l=33e-6*.8*.7; f=320e3
 ripple=Vhi*(1-Vhi/vin)/(l*f)
 rms=(I5**2+ripple**2/12)**.5
 ceff=2*4.7e-6*.9*.85*biasfrac
 d=Vhi/vin
 screen.append(dict(VIN_V=vin,bias_fraction_typical_graph_rounded_down=biasfrac,CIN_screen_F=ceff,inductor_ripple_pp_A=ripple,
  peak_A=I5+ripple/2,valley_A=I5-ripple/2,inductor_RMS_A=rms,inductor_copper_W_at_100C=rms**2*.091*(1+.00393*75),
  input_ripple_pp_V_ideal=I5*d*(1-d)/(ceff*f),input_average_A_if_eta70pct=Vhi*I5/(vin*.7),minimum_on_time_ns=d/400e3*1e9))
ldo_loss=(Vhi-V3lo)*I+Vhi*.0035
fuse_cap=2*4.7e-6;fuse_v=60
out=dict(sources=dict(buck='https://www.ti.com/lit/ds/symlink/lmr38010.pdf',ldo='https://www.ti.com/lit/ds/symlink/tps7a21-q1.pdf',magnetics='https://www.bourns.com/docs/product-datasheets/SRP1038AA.pdf',input_MLCC_typical_bias='https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/cga5l1x7r2a475k160ac.pdf',fuse='https://www.littelfuse.com/assetdocs/littelfuse-fuse-470-datasheet?assetguid=a59253e9-8e02-42b7-aee0-a18872a38843'),
 approved_source=False,hardware_powerup_qualified=False,system_12V_current_limit_unchanged_A=5.5,
 actual_current_per_clock_max_A=I,two_clock_current_max_A=2*I,assumed_5V_current_A=I5,
 output_FB_0p1pct_and_reference_1p5pct_V=[Vlo,Vhi],
 LDO_static_minus2p25_plus1p5pct_V=[V3lo,V3hi],LDO_max_drop_at_500mA_V=.265,
 lowest_PG_falling_threshold_screen_V=Vlo*.90,PG_upper_limit_screen_V=Vhi*1.14,
 LDO_headroom_if_PG_low_bound_and_70mV_drop_V=Vlo*.90-.070-V3hi-.265,
 LDO_min_clock_after_25mV_route_and_23p4mV_bead_V=V3lo-.025-IO*.52,
 actual_long_5V_route_R_ohm=.3617629224039771,conditional_5V_route_drop_at_182mA_V=.182*.3617629224039771,actual_max_LDO_output_route_drop_at_87mA_V=.018298753244913327,
 LDO_PSRR_typical_dB_at_100k_1M=[44,50],PSRR_400k_not_guaranteed=True,
 LDO_loss_W_each=ldo_loss,LDO_JEDEC_thetaJA_C_per_W=77.7,LDO_TJ_estimate_at_85C=85+ldo_loss*77.7,
 buckle_efficiency_assumed=.70,buck_loss_W=Vhi*I5*(1/.7-1),buck_JEDEC_thetaJA=42.9,
 inductance_screen_uH=33*.8*.7,oscillator_frequency_screen_kHz=320,magnetic_typ_30pct_drop_A=5.5,
 hot_magnetic_typical_derate_sensitivity_A=5.5*.7,internal_HS_limit_max_A=1.9,inductor_ripple_screen=screen,
 output_cap_nominal_uF=66,output_cap_nominal_plus_LDO_input_uF=66+9.4,
 output_effective_C_and_dynamic_loop_unqualified=True,
 fuse_rating_VDC=125,fuse_rating_A=1,fuse_max_interruption_A=50,fuse_nominal_I2t_A2s=.14785,
 input_cap_60V_energy_J=.5*fuse_cap*fuse_v**2,
 input_inrush_hypothetical_R_1p2ohm_peak_A=60/1.2,input_inrush_hypothetical_I2t_A2s=fuse_cap*fuse_v**2/(2*1.2),
 PG_100k_default_pulldown_and_47k_pullup_true=True,
 guardrails=['Actual BUCK12_VIN input is not yet connected to authorized protected upstream source; branch fuse cannot replace current limited precharge or fault isolation.',
  'EN remains isolated permit through 10k with 100k pulldown; internal UVLO only, no verified EC. External permission must confirm >=8V and <48V continuous, 60V transient screen.',
  'PG inhibits the two LDO EN; PG does not protect LDO VIN against a failed-short buck high side. Independent overvoltage cutoff and transient measurement required before power-up.',
  'Actual DC bias, high-side current-limit delay, thermal derating, long trace input LC damping, internal loop stability and low-noise clock SI all unqualified.',
  'A30 CKPWRGD# remains low and both clock inputs/outputs remain disconnected. No fake CPU balls or firmware.'])
print(json.dumps(out,indent=2))
