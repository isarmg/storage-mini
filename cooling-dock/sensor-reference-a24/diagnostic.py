"""Offline synthetic record decoder. No I2C/GPIO/serial imports, no hardware or actuator."""
import json,pathlib,math,itertools
R=pathlib.Path(__file__).resolve().parent
AIR={'AIR1':('J107',0x44),'AIR2':('J108',0x44)}
SURF={'coldplate':('J109',0x48),'lid':('J110',0x49),'coldest_edge':('J111',0x4A)}
def crc8(data):
 c=255
 for b in data:
  c^=b
  for _ in range(8):c=((c<<1)^0x31 if c&128 else c<<1)&255
 return c
def words(data):
 if not isinstance(data,bytes)or len(data)!=6:return None
 if crc8(data[:2])!=data[2]or crc8(data[3:5])!=data[5]:return None
 return int.from_bytes(data[:2],'big'),int.from_bytes(data[3:5],'big')
def frame(a,b):
 x,y=a.to_bytes(2,'big'),b.to_bytes(2,'big')
 return x+bytes([crc8(x)])+y+bytes([crc8(y)])
def valid_num(v):return type(v)in(int,float) and math.isfinite(v)
def fresh(v):return valid_num(v)and 0<=v<=2000 # explicit host-only diagnostic age policy
def serial_number(raw,*,ack,command):
 if ack is not True or command!=0x89:return None
 v=words(raw)
 return (v[0]<<16)|v[1] if v is not None else None
def air_parse(rec):
 role=rec.get('role')
 if role not in AIR or (rec.get('connector'),rec.get('addr'))!=AIR[role] or rec.get('command')!=0xFD:return None
 if rec.get('ack')is not True or not fresh(rec.get('age_ms')) or not valid_num(rec.get('elapsed_ms'))or rec['elapsed_ms']<8.3:return None
 serial=serial_number(rec.get('serial_frame'),ack=rec.get('serial_ack'),command=rec.get('serial_command'))
 w=words(rec.get('frame'))
 if serial is None or w is None:return None
 t=-45+175*w[0]/65535;rh=-6+125*w[1]/65535
 if not -40<=t<=125:return None # sensor operating range, not guaranteed precision
 return dict(role=role,connector=rec['connector'],address7=rec['addr'],serial=serial,t_C=t,rh_raw_pct=rh,rh_display_pct=max(0,min(100,rh)),sequence=rec.get('sequence'))
def reg16(v):return int.from_bytes(v,'big')if isinstance(v,bytes)and len(v)==2 else None
def temp_code(v):
 q=reg16(v)
 if q is None or q==0x8000:return None
 t=(q-65536 if q&0x8000 else q)/128
 return t if -55<=t<=150 else None
def tmp_parse(rec):
 role=rec.get('role')
 if role not in SURF or(rec.get('connector'),rec.get('addr'))!=SURF[role] or rec.get('ack')is not True:return None
 if not fresh(rec.get('age_ms')) or not valid_num(rec.get('config_read_ms'))or not valid_num(rec.get('temp_read_ms'))or not 0<=rec['temp_read_ms']-rec['config_read_ms']<=100:return None
 # The configuration sample must precede the temperature sample; read clears Data_Ready.
 # The stated times/sequence are acquisition-log metadata, not device proof.
 if rec.get('registers')!=(0x0F,0x01,0x00):return None
 did,conf=reg16(rec.get('id')),reg16(rec.get('config'))
 if did is None or did&0xfff!=0x117 or conf is None or not conf&0x2000 or conf&0x1000:return None
 t=temp_code(rec.get('temp'))
 if t is None:return None
 return dict(role=role,connector=rec['connector'],address7=rec['addr'],device_revision=did>>12,t_C=t,sequence=rec.get('sequence'))
def all_diag(air_rows,surf_rows,*,last_sequences=None):
 last_sequences=last_sequences or {}
 def collect(rows,decoder,roles):
  out={}
  for r in rows:
   v=decoder(r)
   if v is None or v['role']in out or type(v['sequence'])is not int or v['sequence']<=last_sequences.get(v['role'],-1):return None
   out[v['role']]=v
  return out if set(out)==set(roles)else None
 a=collect(air_rows,air_parse,AIR);s=collect(surf_rows,tmp_parse,SURF)
 if a is not None and len({v['serial']for v in a.values()})!=2:a=None # duplicate capture/identity not proof of electrical independence
 return dict(air_synthetic_records_complete=a is not None,surface_synthetic_records_complete=s is not None,surface_min_C=min(v['t_C']for v in s.values())if s else None,
   actual_measurements_verified=False,dewpoint_interlock_qualified=False,compressor_enable=False,host_enable=False,hv_enable=False,hardware_transactions_emitted=0)
def main():
 assert crc8(bytes.fromhex('beef'))==0x92
 def air(role,serial):
  h,l=serial>>16,serial&0xffff
  return dict(role=role,connector=AIR[role][0],addr=0x44,command=0xfd,ack=True,elapsed_ms=10,age_ms=10,frame=frame(26214,34500),serial_frame=frame(h,l),serial_ack=True,serial_command=0x89,sequence=1)
 def tmp(role,t):
  return dict(role=role,connector=SURF[role][0],addr=SURF[role][1],ack=True,age_ms=10,config_read_ms=100,temp_read_ms=101,registers=(0x0f,0x01,0),id=bytes.fromhex('2117'),config=bytes.fromhex('2220'),temp=int(round(t*128)&0xffff).to_bytes(2,'big'),sequence=1)
 airs=[air('AIR1',0x12345678),air('AIR2',0x12345679)]
 surfaces=[tmp('coldplate',10),tmp('lid',11.5),tmp('coldest_edge',-0.125)]
 for raw,t in [('f380',-25),('fff0',-.125),('ffff',-1/128),('0000',0),('0001',1/128),('0010',.125),('0080',1),('0c80',25),('3200',100)]:assert temp_code(bytes.fromhex(raw))==t
 # Exhaustive signed code decode within sensor operating limits, rejects reset sentinel/out-of-range.
 ok=reject=0
 for q in range(65536):
  ref=(q-65536 if q&0x8000 else q)/128
  v=temp_code(q.to_bytes(2,'big'))
  if -55<=ref<=150:assert v==ref;ok+=1
  else:assert v is None;reject+=1
 assert ok+reject==65536
 bitfaults=0
 for field in ('frame','serial_frame'):
  for i in range(48):
   b=bytearray(airs[0][field]);b[i//8]^=1<<(i%8)
   assert air_parse(dict(airs[0],**{field:bytes(b)}))is None;bitfaults+=1
 air_faults=[
  dict(connector='J108'),dict(addr=0x45),dict(command=0x39),dict(ack=False),dict(elapsed_ms=8),dict(age_ms=2001),dict(age_ms=float('nan')),dict(frame=b''),dict(serial_ack=False),dict(serial_command=0xfd),dict(frame=frame(0,0)),dict(frame=frame(65535,65535))]
 for d in air_faults:assert air_parse(dict(airs[0],**d))is None
 tmp_faults=[
  dict(connector='J110'),dict(addr=0x49),dict(ack=False),dict(age_ms=2001),dict(age_ms=-1),dict(age_ms=float('nan')),dict(config_read_ms=102),dict(temp_read_ms=201),dict(registers=(0x0f,0,1)),dict(id=bytes.fromhex('0116')),dict(id=b''),dict(config=bytes.fromhex('0220')),dict(config=bytes.fromhex('3220')),dict(temp=bytes.fromhex('8000')),dict(temp=bytes.fromhex('7fff')),dict(temp=b'\0')]
 for d in tmp_faults:assert tmp_parse(dict(surfaces[0],**d))is None
 # A register transport with no CRC cannot identify every corruption; this valid wrong code is deliberately accepted as syntactic.
 altered=tmp_parse(dict(surfaces[0],temp=bytes.fromhex('0501')));assert altered['t_C']!=10
 # Duplicate serial in synthetic air records is rejected. Device_ID revision not individual serial.
 dup=[airs[0],dict(airs[1],serial_frame=airs[0]['serial_frame'])]
 assert not all_diag(dup,surfaces)['air_synthetic_records_complete']
 assert not all_diag(airs,surfaces+[surfaces[0]])['surface_synthetic_records_complete']
 assert not all_diag(airs,surfaces,last_sequences={'coldplate':1})['surface_synthetic_records_complete']
 assert not all_diag(airs,surfaces,last_sequences={'AIR2':1})['air_synthetic_records_complete']
 cases=0
 for aa in itertools.product((False,True),repeat=2):
  for ss in itertools.product((False,True),repeat=3):
   d=all_diag([v for v,b in zip(airs,aa)if b],[v for v,b in zip(surfaces,ss)if b])
   assert d['air_synthetic_records_complete']==all(aa) and d['surface_synthetic_records_complete']==all(ss)
   assert not any(d[k]for k in ('actual_measurements_verified','dewpoint_interlock_qualified','compressor_enable','host_enable','hv_enable','hardware_transactions_emitted'));cases+=1
 report=dict(exhaustive_TMP117_16bit_codes_checked=65536,operating_range_codes_accepted=ok,reset_or_range_codes_rejected=reject,SHT45_single_bit_corruptions_rejected=bitfaults,air_invalid_records_rejected=len(air_faults),surface_invalid_records_rejected=len(tmp_faults),duplicate_serial_and_duplicate_role_rejected=True,stale_sequence_rejected=True,synthetic_valid_corrupted_TMP117_word_not_detectable_without_transport_integrity=True,synthetic_presence_combinations_no_permissions=cases,freshness_policy_ms=2000,maximum_config_to_temperature_policy_ms=100,surface_device_id_mask='0x0fff == 0x0117 (not individual identity)',surface_temperature_LSB_C=.0078125,SHT45_serial_command_reference='0x89 (no actual command emitted)',SHT45_heater_disabled=True,example=all_diag(airs,surfaces),actual_hardware_operations=0)
 (R/'diagnostic-results.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
