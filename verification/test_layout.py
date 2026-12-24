import json,unittest
from itertools import combinations
from pathlib import Path
P=Path(__file__).resolve().parents[1]
D=json.loads((P/'design.json').read_text())
G=json.loads((P/'mechanical/geometry.json').read_text())
def gap(a,b):
    return max(abs(a['center'][i]-b['center'][i])-(a['size'][i]+b['size'][i])/2 for i in (0,1))
def enclosure(a):
    X,Y=a['center'];w,h=a['size']
    return -max(x*X+y*Y+c+abs(x)*w/2+abs(y)*h/2 for x,y,c in G['inner_planes'])
class Layout(unittest.TestCase):
    def test_height(self):
        self.assertEqual(50-2*D['shell_wall_mm'],46)
        self.assertAlmostEqual(sum(D['stack_bottom_to_top_mm'].values()),46)
        self.assertEqual(D['stack_bottom_to_top_mm']['lower_vapor_chamber'],2)
        self.assertEqual(D['stack_bottom_to_top_mm']['upper_vapor_chamber'],2)
    def test_connector_locations(self):
        a,b=D['usb_c']['x_mm']
        self.assertEqual((a+b,b-a,D['usb_c']['orientation']),(0,76,'horizontal'))
        ports=D['usb_c']
        self.assertEqual(ports['trial_center_z_mm'],[D['outer_mm'][2]/2]*2)
        self.assertFalse(ports['through_opening_mm']['recess'])
        self.assertAlmostEqual(D['shared_mainboard']['pcb_top_z_candidate_mm']-.1,25)
        self.assertEqual(D['shared_mainboard']['pcb_nominal_size_mm'],[122,122])
        self.assertFalse(D['shared_mainboard']['pcb_port_tabs'])
        self.assertEqual(D['shared_mainboard']['pcb_flush_lower_edge_y_mm'],61.9)
        self.assertEqual(D['shared_mainboard']['pcb_local_max_y_mm'],61.9)
        self.assertEqual(ports['through_opening_mm'],{'width':10.0,'height':4.2,'radius':1.2,'recess':False})
        self.assertEqual(ports['trial_mouth_y_mm'],62.8)
        self.assertGreater(ports['internal_relief_mm']['end_y'],61.9)
    def test_m2(self):
        p=G['m2'];self.assertEqual(len(p),4)
        self.assertEqual(sum(x['size'][0]<x['size'][1] for x in p),4)
        self.assertGreaterEqual(min(gap(a,b) for a,b in combinations(p,2)),.5)
        self.assertGreater(min(map(enclosure,p)),3.7)
        self.assertEqual(D['alternative_drive_boards']['m2']['layers'],3)
        self.assertEqual(D['alternative_drive_boards']['m2']['carrier_outline']['rear_edge_y_mm'],-23.2)
        self.assertEqual(D['alternative_drive_boards']['m2']['carrier_outline']['maximum_width_mm'],102)
        self.assertAlmostEqual(D['alternative_drive_boards']['m2']['carrier_outline']['G4_corner_tangent_setback_mm'],36*20/104)
        self.assertEqual(D['alternative_drive_boards']['m2']['carrier_bottom_z_mm'],[32.2,38.2,44.2])
        self.assertEqual(D['alternative_drive_boards']['m2']['independent_copper_bridges']['count'],3)
        self.assertEqual(D['shared_mainboard']['required_external_root_ports'],13)
        pitch=D['shared_mainboard']['storage_data_btb_center_pitch_mm']
        a=D['alternative_drive_boards']['m2']['three_data_btb_alternative_population']
        self.assertEqual((pitch,a['center_pitch_mm'],a['left_J10'],a['middle_J12'],a['right_J13']),(30,30,-30,0,30))
    def test_e1s_planar_and_z_gate(self):
        p=G['e1s'];self.assertEqual(len(p),3)
        self.assertGreaterEqual(min(gap(a,b) for a,b in combinations(p,2)),1)
        self.assertGreater(min(map(enclosure,p)),.45)
        self.assertGreater(5.9+.8,D['alternative_drive_boards']['e1s']['nominal_drive_bay_mm'])
        self.assertFalse(D['alternative_drive_boards']['e1s']['full_stack_validated'])
    def test_battery_plan_only(self):
        p=G['battery'];self.assertEqual(len(p),8)
        self.assertGreaterEqual(min(gap(a,b) for a,b in combinations(p,2)),.5)
        self.assertGreater(min(map(enclosure,p)),3.68)
        self.assertFalse(D['battery']['qualified'])
    def test_power_and_routes(self):
        self.assertAlmostEqual(4*7/(12*.92),2.53623,places=4)
        self.assertEqual(D['alternative_drive_boards']['e1s']['native_drive_voltage'],12)
        self.assertFalse(D['shared_mainboard']['pcie_switch'])
    def test_release_files(self):
        self.assertTrue((P/'mechanical/layout.png').read_bytes().startswith(bytes.fromhex('89504e470d0a1a0a')))
        for f in ('BOM.csv','storage/DRIVE-BOARDS.md','electrical/POWER.md','mechanical/README.md'):
            self.assertTrue((P/f).is_file())
if __name__=='__main__': unittest.main()
