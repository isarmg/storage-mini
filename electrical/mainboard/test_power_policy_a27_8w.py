from dataclasses import replace
import unittest
from power_policy_a27 import Inputs
from power_policy_a27_8w import admit_8w,branch_current
class TestSSD8W(unittest.TestCase):
 def setUp(self):
  self.i=Inputs(True,True,True,True,False,100,40,10,11.4)
  self.empty={1:(),2:(),3:()}; self.zero={1:0.,2:0.,3:0.}
 def yes(self,i,active,req,m=None):
  return admit_8w(i,active,req,self.zero if m is None else m,True,True,True,True)
 def test_current_hardware_fail_closed(self):
  self.assertFalse(admit_8w(self.i,self.empty,(1,1),self.zero,True))
  self.assertFalse(self.yes(replace(self.i,hardware_power_qualified=False),self.empty,(1,1)))
 def test_four_same_layer_forbidden(self):
  self.assertGreater(branch_current(11.4,1,(1,2,3,4)),3.235)
  self.assertFalse(self.yes(self.i,{1:(1,2,3),2:(),3:()},(1,4)))
 def test_four_distributed_possible_only_if_qualified(self):
  self.assertTrue(self.yes(self.i,{1:(1,2),2:(1,),3:()},(3,1)))
  self.assertFalse(self.yes(self.i,{1:(1,2),2:(1,),3:(1,)},(2,2)))
 def test_epr_six_not_seven(self):
  ac=replace(self.i,source_budget_W=240)
  self.assertTrue(self.yes(ac,{1:(1,2),2:(1,2),3:(1,)},(3,2)))
  self.assertFalse(self.yes(ac,{1:(1,2),2:(1,2),3:(1,2)},(3,3)))
 def test_telemetry_and_reserves(self):
  self.assertFalse(self.yes(replace(self.i,reserved_cpu_and_system_W=29),self.empty,(1,1)))
  self.assertFalse(self.yes(self.i,self.empty,(1,1),{1:2.8,2:0.,3:0.}))
  self.assertFalse(self.yes(replace(self.i,fault_latched=True),self.empty,(1,1)))
 def test_no_parallel_or_duplicate(self):
  self.assertFalse(admit_8w(self.i,self.empty,(1,1),self.zero,False,True,True,True))
  self.assertFalse(self.yes(self.i,{1:(1,),2:(),3:()},(1,1)))
 def test_outside_screen_range(self):
  self.assertFalse(self.yes(replace(self.i,storage_source_V=12.5),self.empty,(1,1)))
if __name__=='__main__':unittest.main()
