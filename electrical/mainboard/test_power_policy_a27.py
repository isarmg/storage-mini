import unittest
from dataclasses import replace
from power_policy_a27 import Inputs,storage_budget,admit_one
class TestStoragePolicy(unittest.TestCase):
 def setUp(self):self.ok=Inputs(True,True,True,True,False,100,45,10,11.4)
 def test_hardware_unqualified(self):
  self.assertEqual(storage_budget(replace(self.ok,hardware_power_qualified=False)),0)
 def test_fault_latched(self):
  self.assertFalse(admit_one(replace(self.ok,fault_latched=True),0,8.7,0,True))
 def test_missing_source_or_thermal(self):
  for field in ('source_verified','thermal_telemetry_valid','master_pgood'):
   self.assertEqual(storage_budget(replace(self.ok,**{field:False})),0)
 def test_source_reserve(self):
  self.assertAlmostEqual(storage_budget(self.ok),40.5)
  self.assertFalse(admit_one(self.ok,34.8,8.7,30,True))
  self.assertTrue(admit_one(self.ok,26.1,8.7,25,True))
 def test_master_bound(self):
  self.assertAlmostEqual(storage_budget(replace(self.ok,source_budget_W=240,reserved_cpu_and_system_W=70)),62.7)
  self.assertFalse(admit_one(replace(self.ok,source_budget_W=240),60.9,8.7,60,True))
 def test_no_parallel_start(self):
  self.assertFalse(admit_one(self.ok,0,8.7,0,False))
 def test_invalid_and_measured_wins(self):
  self.assertEqual(storage_budget(replace(self.ok,efficiency_floor=float('nan'))),0)
  self.assertFalse(admit_one(self.ok,20,8.7,35,True))
if __name__=='__main__':unittest.main()
