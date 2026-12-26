"""Native A23 connectivity and reference-only sensor interface contract. No hardware I/O."""
import pathlib,json,pcbnew as p,hashlib,math,collections
R=pathlib.Path(__file__).resolve().parent;A=R.parent/'control-wdo-a23'
pcb=A/'DOCK-CENTRAL-WDO-A23.kicad_pcb';B=p.LoadBoard(str(pcb));B.BuildConnectivity();F={f.GetReference():f for f in B.GetFootprints()}
P={a['ref']:a for a in json.loads((A/'parts.json').read_text())}
def pad(r,n):return next(q for q in F[r].Pads()if q.GetNumber()==str(n))
def group(r,n):return sorted(set((q.GetParentFootprint().GetReference(),q.GetNumber())for q in B.GetConnectivity().GetConnectedItems(pad(r,n))if isinstance(q,p.PAD)))
def xyz(r,n):return tuple(p.ToMM(q)for q in pad(r,n).GetPosition())
def prove(ends,net):
 target=sorted(set(ends))
 for r,n in target:
  assert pad(r,n).GetNetname()==net and group(r,n)==target,(r,n,net,group(r,n))
 return dict(net=net,physical_cluster=target,positions_mm={r+'.'+n:xyz(r,n)for r,n in target})
signals={
 'CTRL_AIR1_SCL':[('U101','19'),('R107','2'),('J107','2')],
 'CTRL_AIR1_SDA':[('U101','20'),('R108','2'),('J107','3')],
 'CTRL_AIR2_SCL':[('U101','48'),('R109','2'),('J108','2')],
 'CTRL_AIR2_SDA':[('U101','47'),('R110','2'),('J108','3')],
 'CTRL_SURF_SCL':[('U101','24'),('R111','2'),('J109','2'),('J110','2'),('J111','2')],
 'CTRL_SURF_SDA':[('U101','23'),('R112','2'),('J109','3'),('J110','3'),('J111','3')]}
clusters={n:prove(e,n)for n,e in signals.items()}
supply=group('U101','6');ground=group('U101','7');assert len(supply)==30 and len(ground)==29
for r in ('J107','J108','J109','J110','J111'):
 assert P[r]['pins']['1']=='CTRL_3V3' and P[r]['pins']['4']=='GND' and group(r,'1')==supply and group(r,'4')==ground
for r in ('R107','R108','R109','R110','R111','R112'):
 assert P[r]['value'].startswith('4.7k')and group(r,'1')==supply
for r,n in [('U101','15'),('U104','7'),('J118','2'),('U104','4'),('C107','1'),('C107','2'),('J118','3'),('U105','3'),('U305','3')]+[(r,n)for r in ('J112','J113','J114')for n in P[r]['pins']]:
 assert group(r,n)==[(r,n)]
assert group('U101','16')==[('R121','2'),('U101','16'),('U104','8')]
tl=collections.defaultdict(float);vias=collections.Counter()
for t in B.GetTracks():
 if t.GetClass()=='PCB_VIA':vias[t.GetNetname()]+=1
 else:tl[t.GetNetname()]+=p.ToMM(t.GetLength())
for n,z in clusters.items():z.update(total_routed_trace_length_mm=round(tl[n],6),vias=vias[n])
# Existing one pair of 4.7k pullups per line. No new remote pullups, no heater.
r=4700;tol=.05;rmax=r*(1+tol);rmin=r*(1-tol);k=math.log(7/3)
caplim=1000e3/(k*rmax);fastlim=300e3/(k*rmax)
# Prior explicit illustrative parasitics; now independently replace track sum by actual native length.
# Track/cable pF are not measurements. Air single 0.5m run; surface three 0.2m.
screens={}
for n,z in clusters.items():
 wire_m=.6 if 'SURF'in n else .5
 # include original A10 board+master assumption40pF; surface three TMP input typical4pF each.
 device_pf=12 if 'SURF'in n else 0 # air sensor/board/MCU lumped 40pF illustrative, not zero physical sensor cap
 c=40+device_pf+z['total_routed_trace_length_mm']/1000*200+wire_m*100
 screens[n]=dict(assumed_total_cable_length_m=wire_m,assumed_total_C_pF=round(c,6),conditional_rise_ns=round(k*rmax*c/1000,6),conditional_100k_pass=k*rmax*c/1000<=1000,conditional_400k_pass=k*rmax*c/1000<=300)
contract={
 'J107':dict(role='ambient air',bus='AIR1',address7=0x44,mpn='SHT45-AD1B-R2',connector_to_sensor_pins={'1':'3 VDD','2':'2 SCL','3':'1 SDA','4':'4 VSS'},local_cap_between=[3,4],local_cap_nF=100),
 'J108':dict(role='interface air',bus='AIR2',address7=0x44,mpn='SHT45-AD1B-R2',connector_to_sensor_pins={'1':'3 VDD','2':'2 SCL','3':'1 SDA','4':'4 VSS'},local_cap_between=[3,4],local_cap_nF=100),
}
for r,role,addr,strap in [('J109','coldplate',0x48,'2 GND'),('J110','lid',0x49,'5 V+'),('J111','coldest edge',0x4A,'6 SDA')]:
 contract[r]=dict(role=role,bus='SURF',address7=addr,mpn='TMP117AIDRVR',connector_to_sensor_pins={'1':'5 V+','2':'1 SCL','3':'6 SDA','4':'2 GND'},local_cap_between=[5,2],local_cap_nF=100,ADD0_pin4_strap=strap,ALERT_pin3='NC diagnostic polled',thermal_pad='not soldered (rigid PCB accuracy reference); flex option floating/ground only')
out=dict(native_board_sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(),native_footprints=len(F),native_pads=sum(len(f.Pads())for f in F.values()),native_copper_objects=len(B.GetTracks()),native_zones=len(B.Zones()),all_DNP=all(f.GetAttributes()&p.FP_DNP for f in F.values()),signals=clusters,supply_cluster=supply,ground_cluster=ground,watchdog_WDI_CRST_and_unknown_J112_J114_still_singleton=True,WDO_diagnostic_only=True,
 reference_only_contract=contract,external_sensors_harness_modules_actual_built=False,remote_power_hotplug_qualified=False,central_pullup_nominal_ohm=r,assumed_tolerance=tol,pullup_max_ohm=rmax,conditional_standard_mode_Cmax_pF=caplim,conditional_fast_mode_Cmax_pF=fastlim,conditional_one_line_max_sink_mA=3600/rmin,native_trace_and_assumed_cable_sensitivity=screens,heater_enabled=False,any_hardware_or_actuator_enabled=False)
(R/'native-audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
