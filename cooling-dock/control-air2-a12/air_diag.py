"""Host-only diagnostic parser; not hardware control or installed firmware."""
import math,json,pathlib
def crc(v):
 c=255
 for b in v:
  c^=b
  for _ in range(8):c=((c<<1)^0x31 if c&0x80 else c<<1)&255
 return c
def frame(t,r):
 a=t.to_bytes(2,'big');b=r.to_bytes(2,'big');return a+bytes([crc(a)])+b+bytes([crc(b)])
def parse(data,*,ack,elapsed_ms,age_ms):
 if not ack or data is None or len(data)!=6 or elapsed_ms<8.3 or age_ms<0 or age_ms>2000:return None
 if crc(data[:2])!=data[2] or crc(data[3:5])!=data[5]:return None
 t=-45+175*int.from_bytes(data[:2],'big')/65535
 rh=-6+125*int.from_bytes(data[3:5],'big')/65535
 return dict(t_C=t,rh_display_percent=min(100,max(0,rh)),rh_raw_percent=rh)
def diagnose(a,b,s):
 # No actuator permission: both controller buses are routed; physical external sensors/harness unbuilt.
 return dict(air1_valid=a is not None,air2_valid=b is not None,surfaces_available=s is not None,compressor_enable=False,host_power_enable=False,hv_enable=False)
def main():
 assert crc(bytes.fromhex('beef'))==0x92
 d=frame(26214,34500);kw=dict(ack=True,elapsed_ms=10,age_ms=1000)
 assert parse(d,**kw) is not None
 for i in range(48):
  x=bytearray(d);x[i//8]^=1<<(i%8);assert parse(x,**kw) is None
 for v in [None,b'',d[:-1],d+b'\0']:assert parse(v,**kw) is None
 assert parse(d,ack=False,elapsed_ms=10,age_ms=1000) is None
 assert parse(d,ack=True,elapsed_ms=8,age_ms=1000) is None
 assert parse(d,ack=True,elapsed_ms=10,age_ms=2001) is None
 assert parse(frame(0,0),**kw)['rh_display_percent']==0
 assert parse(frame(65535,65535),**kw)['rh_display_percent']==100
 cases=0
 for a in (None,parse(d,**kw)):
  for b in (None,parse(d,**kw)):
   for s in (None,[10,11,12]):
    g=diagnose(a,b,s);assert not any(g[k]for k in ('compressor_enable','host_power_enable','hv_enable'));cases+=1
 r=4700;tol=.05;rm=r*(1+tol);rl=r*(1-tol)
 out=dict(checksum_reference='BEEF:92',all_single_bit_corruptions_rejected=48,invalid_lengths_rejected=4,nack_stale_early_rejected=3,humidity_display_clamps=True,synthetic_state_combinations_all_actuators_false=cases,
  sample=parse(d,**kw),bus_assumed_r_nom_ohm=r,bus_assumed_tolerance=tol,bus_Rmax_ohm=rm,standard_100k_Cmax_pf=1000e3/(math.log(7/3)*rm),fast_400k_Cmax_pf=300e3/(math.log(7/3)*rm),max_pullup_current_mA=3600/rl,one_sensor_measurement_current_max_mA=.5,heater_disabled=True,one_bus_plus_sensor_mA=2*3600/rl+.5,both_buses_plus_sensors_mA=2*(2*3600/rl+.5),illustrative_AIR2_longest_signal_trace_mm=137.32810032041408,illustrative_trace_cap_pf_per_m=200,illustrative_harness_length_m=.5,illustrative_harness_cap_pf_per_m=100,illustrative_pad_and_device_cap_pf=40)
 out['illustrative_longest_line_C_pf']=out['illustrative_AIR2_longest_signal_trace_mm']/1000*out['illustrative_trace_cap_pf_per_m']+out['illustrative_harness_length_m']*out['illustrative_harness_cap_pf_per_m']+out['illustrative_pad_and_device_cap_pf']
 out['illustrative_longest_line_rise_ns']=math.log(7/3)*rm*out['illustrative_longest_line_C_pf']/1000
 pathlib.Path(__file__).with_name('air-diagnostic.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
