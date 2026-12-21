import json
import sys
import unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'verification'))
from power_budget import budget

m=json.loads((P/'design.json').read_text())
g=json.loads((P/'mechanical/source/base-layout.json').read_text())
def intersections(p, h, axis):
    hs=[a[1-axis]+(h-a[axis])*(b[1-axis]-a[1-axis])/(b[axis]-a[axis])
        for a,b in zip(p,p[1:]+p[:1]) if min(a[axis],b[axis])<=h<=max(a[axis],b[axis]) and abs(b[axis]-a[axis])>1e-10]
    return min(hs),max(hs)
class TestBaseline(unittest.TestCase):
    def test_disk_count_and_fins(self):
        self.assertEqual(g['count'],14)
        self.assertEqual(len(g['side_fins_xy']),15)
        self.assertFalse(g['tail_crossbar'] or g['top_plate'] or g['bottom_plate'])
        self.assertAlmostEqual(g['width'],91.6)
    def test_direct_endpoints(self):
        self.assertEqual(m['pcie_endpoints'],{'direct':12,'mechanical_reserve':2,'switch':0})
        self.assertEqual(2+2+4+4,12)
    def test_board_clearance_and_socket(self):
        self.assertAlmostEqual(g['board_min_gap']-.8,.969240033214,places=8)
        self.assertAlmostEqual(g['xy']['board'][2]+.8-g['xy']['drive0'][3],6.3)
    def test_front_port_depth(self):
        p=g['outline_xy']
        tail=g['xy']['drive0'][2]
        outer=min(tail-intersections(p,x,0)[0] for x in (32-1.845,32+1.845))
        self.assertAlmostEqual(outer,7.4465935,places=5)
        self.assertGreater(outer-6.2-.8,.44)
    def test_side_boards_envelope(self):
        p=g['inner_outline_xy']
        self.assertGreater(min(intersections(p,y,1)[1] for y in (-30,30))-49.3,.60)
        self.assertAlmostEqual(46.2-g['width']/2,.4)
        self.assertAlmostEqual(49.3-46.2,3.1)
    def test_power_budget(self):
        self.assertAlmostEqual(budget(12,7).inlet_w,150.3238,places=3)
        self.assertGreater(budget(14,10).inlet_w,210)
        self.assertLess(budget(14,10).inlet_w,220)
        self.assertGreater(budget(14,10).bank33_a,21)
    def test_image_sources_and_outputs(self):
        for f in ('layout.png','mainboard.png','usb-c.png'):
            self.assertTrue((P/'mechanical/drawings'/f).read_bytes().startswith(bytes.fromhex('89504e470d0a1a0a')))
if __name__=='__main__': unittest.main()
