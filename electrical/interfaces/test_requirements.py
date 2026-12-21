import csv, itertools, json, unittest
from dataclasses import replace
from pathlib import Path
from power_policy import Sample, Source, evaluate
here=Path(__file__).parent
class Policy(unittest.TestCase):
 def setUp(self):
  self.case=Sample(20,5,True,True,'M2','M2',80,25,True,True)
 def test_pd_gets_priority(self):
  r=evaluate(self.case,Source.PD);self.assertEqual(r.source,Source.PD);self.assertTrue(r.tray_power_enable)
  self.assertAlmostEqual(r.budget_w,90)
  self.assertLessEqual(r.charge_input_limit_w+80/.9,100)
 def test_usb_default_or_9v_does_not_enable_12v(self):
  for v in [0,5,9]:
   r=evaluate(replace(self.case,pd_voltage=v,battery_valid=False))
   self.assertEqual(r.source,Source.OFF);self.assertFalse(r.rail_enable)
 def test_low_watt_valid_contract_is_insufficient(self):
  self.assertEqual(evaluate(replace(self.case,pd_voltage=15,pd_current=1,battery_valid=False)).source,Source.OFF)
 def test_transfer_breaks_first(self):
  self.assertEqual(evaluate(self.case,Source.BAT).source,Source.OFF)
  self.assertFalse(evaluate(self.case,Source.OFF,False).rail_enable)
  self.assertEqual(evaluate(self.case,Source.OFF,True).source,Source.PD)
 def test_no_mixed_bays_or_no_pgood(self):
  for f in ['','E1S','none']:
   self.assertFalse(evaluate(replace(self.case,family_b=f)).tray_power_enable)
  self.assertFalse(evaluate(replace(self.case,pgood12=False)).tray_power_enable)
  self.assertTrue(evaluate(replace(self.case,family_a='E1S',family_b='E1S')).tray_power_enable)
 def test_battery_hard_target(self):
  r=evaluate(replace(self.case,pd_contract_valid=False,watts_requested=103))
  self.assertEqual(r.source,Source.BAT);self.assertEqual(r.budget_w,100)
  self.assertFalse(r.tray_power_enable);self.assertEqual(r.charge_input_limit_w,0)
 def test_charger_never_consumes_when_overload(self):
  r=evaluate(replace(self.case, watts_requested=94))
  self.assertEqual(r.charge_input_limit_w,0);self.assertFalse(r.tray_power_enable)
 def test_mutual_exclusion(self):
  for v,a,b,p in itertools.product((5,9,15,20,48),(1,5),(True,False),Source):
   r=evaluate(replace(self.case,pd_voltage=v,pd_current=a,battery_valid=b),p)
   self.assertFalse(r.pd_fet_enable and r.battery_fet_enable)
   self.assertEqual(r.pd_fet_enable or r.battery_fet_enable, r.source != Source.OFF)
 def test_ten_independent_ports(self):
  rows=list(csv.DictReader((here/'NVMe-logical-net-assignments.csv').read_text().splitlines()))
  self.assertEqual(len({r['logical_net'] for r in rows}),len(rows))
  for bay in 'AB':
   a=[r for r in rows if r['tray']==bay and r['signal']=='HOST_TX']
   self.assertEqual([sum(r['slot']==str(i) for r in a) for i in range(5)],[4,1,1,1,1])
   self.assertEqual(sum(r['tray']==bay and r['signal']=='HOST_RX' for r in rows),8)
 def test_dp_right_no_raw_epr(self):
  doc=json.loads((here/'functional-nets.json').read_text())['01-USB-C-DP']
  right=doc[:6]
  assert all(not any('EPR' in net or net=='VBUS_RAW' for net in ins+outs) for _,_,ins,outs in right)
  assert any(title=='J4 direct flag USB-C data' and 'PORT_SBU' in ins and 'PORT_HS4' in ins for _,title,ins,_ in right)
 def test_single_shared_pcb(self):
  port=json.loads((here/'../../design.json').read_text())['usb_c']
  self.assertFalse(port['io_daughterboard'])
  self.assertEqual(port['pitch_mm'],76)
  names=' '.join(str(x) for x in json.loads((here/'functional-nets.json').read_text())['01-USB-C-DP'])
  self.assertNotIn('FLEX_',names)
  self.assertIn('J3 direct flag',names)
  self.assertIn('J4 direct flag',names)
if __name__=='__main__':unittest.main()
