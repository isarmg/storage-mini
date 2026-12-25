import unittest
from power_budget import *
class PowerBudget(unittest.TestCase):
 def test_unqualified_no_power(self):
  self.assertEqual(decide(Config(),0,True)['allowed_pd_ceiling_w'],0)
  self.assertFalse(decide(Config(),0,True)['authorize_compressor'])
 def test_contract_intact(self):
  c=Config(600,.9,35,20,360,True,True)
  self.assertFalse(decide(c,240,True)['authorize_compressor'])
  self.assertTrue(decide(c,140,True)['authorize_compressor'])
  self.assertEqual(decide(c,140,True)['concurrent_peak_pd_ceiling_w'],166.5)
 def test_psu_inadequate(self):
  c=Config(400,.9,35,20,360,True,True)
  self.assertFalse(decide(c,0,True)['authorize_compressor'])
 def test_faulty_values(self):
  c=Config(600,1.1,35,20,360,True,True)
  self.assertFalse(decide(c,140,True)['authorize_compressor'])
  c=Config(600,.9,35,20,360,False,True)
  self.assertFalse(decide(c,140,True)['authorize_compressor'])
if __name__=='__main__':unittest.main()
