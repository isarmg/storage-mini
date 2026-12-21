import json
from pathlib import Path
import tempfile
import unittest

from audit import audit, PORTS, WORKBOOK_SHA

class PublicBalloutAuditTests(unittest.TestCase):
    def test_record_is_consistent(self):
        r = json.loads((Path(__file__).parent/'audit.json').read_text())
        self.assertEqual(r['workbook_sha256'],WORKBOOK_SHA)
        self.assertEqual(r['verified_identifiers'],r['distinct_centers'])
        self.assertEqual(r['pin_name_exact_matches']+len(r['annotation_only_differences']),2540)
        self.assertEqual(r['minimum_pitch_mm'],.62)
        self.assertEqual(r['physical_pcie_lane_groups'],PORTS)
        self.assertEqual(sum(PORTS.values()),20)

    def test_unverified_input_never_reaches_parser(self):
        with tempfile.TemporaryDirectory() as d:
            x=Path(d)/'spoof.xlsx'
            x.write_bytes(b'an unrelated file')
            with self.assertRaisesRegex(ValueError,'Unverified workbook revision'):
                audit(x)
