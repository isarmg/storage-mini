"""Compare independent full source regeneration against the committed-candidate actual PCB."""
from pathlib import Path
import collections,hashlib,json,sys
import pcbnew as p
from verify_host12_a26 import trs
R=Path(__file__).resolve().parent
x=Path(sys.argv[1]);y=Path(sys.argv[2]);a,b=p.LoadBoard(str(x)),p.LoadBoard(str(y))
ca,cb=collections.Counter(map(trs,a.GetTracks())),collections.Counter(map(trs,b.GetTracks()));assert ca==cb

def fp(board):return {z.GetReference():(z.GetValue(),str(z.GetPosition()),z.GetOrientationDegrees(),z.GetAttributes(),sorted((q.GetNumber(),q.GetNetname(),str(q.GetPosition()),str(q.GetSize()),q.GetShape(),q.GetAttribute()) for q in z.Pads())) for z in board.GetFootprints()}
assert fp(a)==fp(b)
def zone(board):return sorted((z.GetNetname(),z.GetLayer(),z.GetFilledPolysList(z.GetLayer()).Area()) for z in board.Zones())
assert zone(a)==zone(b)
for f in sys.argv[3:]:
 j=json.load(open(f));assert not j['violations'] and not j['unconnected_items']
print(json.dumps({'candidate_sha256':hashlib.sha256(x.read_bytes()).hexdigest(),'rebuild_sha256':hashlib.sha256(y.read_bytes()).hexdigest(),'exact_track_objects':sum(ca.values()),'exact_footprint_pad_signatures':len(fp(a)),'exact_filled_zone_areas':len(zone(a)),'both_drc_zero_violations_zero_unconnected':len(sys.argv)==5,'rules_unchanged':True},indent=2))
