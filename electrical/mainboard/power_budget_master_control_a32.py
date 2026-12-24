"""A32 TI LM5149 external type-II component sizing sensitivity. Not Bode testing."""
import math,cmath,json,itertools
R=1200.;C=47e-9;HF=100e-12;V=12;REF=.8;RS=.005;GCS=10;GM=.0012;FS=396000.;RO=64e6
# Datasheet Eq. 29–33/46–48: peak-current stage local CCM approximation; no validated sampled-data/parasitic model.
def loop(f,cap,load,gm=GM,gcs=GCS,rs=RS,r=R,c=C,hf=HF):
 s=2j*math.pi*f;Z=1/(1/RO+1/(r+1/(s*c))+s*hf);Zout=1/(load/V+s*cap);return gm*(REF/V)*Z*Zout/(gcs*rs)
def cross(cap,load,gm=GM,gcs=GCS,rs=RS,r=R,c=C,hf=HF,fs=FS):
 lo,hi=1.,1e7
 for _ in range(100):
  mid=(lo*hi)**.5
  if abs(loop(mid,cap,load,gm,gcs,rs,r,c,hf))>1:lo=mid
  else:hi=mid
 f=(lo*hi)**.5;phase=cmath.phase(loop(f,cap,load,gm,gcs,rs,r,c,hf))*180/math.pi
 return dict(fc_Hz=f,ideal_continuous_phase_margin_deg=180+phase,sensitivity_one_switch_period_delay_margin_deg=180+phase-360*f/fs,fc_over_nominal_Fsw=f/fs)
rows=[]
for cap in [13.2e-6,26.4e-6,39.6e-6,52.8e-6,66e-6]:
 for load in [.5,2.75,5.5]:
  rows.append(dict(effective_C_assumed_uF=cap*1e6,load_A=load,typical=cross(cap,load),low_GM_high_GCS_sensitivity=cross(cap,load,.00102,10.8,.00505),high_GM_assumed_low_GCS_sensitivity=cross(cap,load,.00138,9,.00495)))
corners=[]
for r,c,cap,load,gm,gcs,rs,hf in itertools.product([R*.9775,R*1.0225],[C*.765,C*1.265],[13.2e-6,66e-6],[.5,5.5],[.00102,.00138],[9,10.8],[.00495,.00505],[HF*.95,HF*1.05]):
 corners.append(cross(cap,load,gm,gcs,rs,r,c,hf,340000.))
config_lo=30100*.99*(1-.0125);config_hi=30100*1.01*(1+.0125)
print(json.dumps(dict(source='https://www.ti.com/lit/ds/symlink/lm5149.pdf',hardware_powerup_qualified=False,master_current_policy_A=5.5,full_load_12x8W_not_admitted=True,comp_values=dict(R_ohm=R,C_F=C,CHF_F=HF),comp_zero_Hz=1/(2*math.pi*R*C),comp_HF_pole_Hz=1/(2*math.pi*R*HF),config_R_ohm=30100,config_1pct_100ppm_125C_delta_screen_ohm=[config_lo,config_hi],manufacturer_config_single_phase_no_DRSS_ohm_range=[28700,31000],PG_UV_falling_screen_V=[12*.9,12*.94],PG_OV_rising_screen_V=[12*1.08,12*1.12],PG_filter_typ_us=25,PG_open_collector_max_low_V_at_2mA=.8,PG_5V_domain_high_resistor_worst_V=4.75*(.99e6/(.99e6+101e3)),PG_no_bias_default_pulldown_ohm=1e6,PG_direct_EC_or_tray_enable=False,output_caps_nominal_uF=66,output_caps_effective_measured=False,ideal_loop_sensitivity=rows,additional_corner_sensitivity=dict(count=len(corners),assumed_Fsw_Hz=340000,min_one_period_delay_margin_deg=min(q['sensitivity_one_switch_period_delay_margin_deg'] for q in corners),max_fc_Hz=max(q['fc_Hz'] for q in corners)),guardrails=['The 13.2–66uF range is hypothetical, not a bound or measured capacitance. Source LC, peak-current sampling, parasitic pole, ESR, temperature, saturation, skip/startup and large-signal nonlinear dynamics excluded.','Worst-case GM upper bound not specified; high 1.38mS is sensitivity only. Need measured impedance, compensation loop analyzer and load transient qualification before powering.','AEF bias/injection/sensing left unconnected intentionally for disabled AEF candidate; no EMC authorization. PG is local health readback; no real protected upstream, no EC permission, no link to independent tray EN.','High-voltage clock fault isolation and upstream energy/current-limited protection remain open. RS1 and all power copper unchanged.']),indent=2))
