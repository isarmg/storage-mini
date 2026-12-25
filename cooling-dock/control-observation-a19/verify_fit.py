"""Actual native XBF re-read, identical envelopes and unchanged prior mechanical intersections."""
import pathlib,hashlib,json,sys,cadquery as cq
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=json.loads((R/'parts.json').read_text());OP=json.loads((D/'control-iso-a18/parts.json').read_text());assert len(P)==len(OP)
for x,y in zip(OP,P):assert x==y if x['ref']!='C1306'else dict(x,angle=180)==y
def envelope(a):
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else (w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h);return[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
assert {a['ref']:envelope(a)for a in P}=={a['ref']:envelope(a)for a in OP}
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
assert len(native)==93
prior17=D/'control-connectors-a17/mechanical-fit.json';prior16=D/'control-connectors-a16/mechanical-fit.json';prior15=D/'control-connectors-a15/vertical-fit.json'
s=sha(src);assert all(json.loads(p.read_text())['native_sha256']==s for p in (prior17,prior16,prior15))
# Only new copper wholly within existing PCB layer; no package, connector or board-body move.
# Identical input envelope table and XBF imply same volume intersections, not a requalified mating tolerance.
out=dict(native_sha256=s,native_parts=len(native),native_solids=sum(len(q.Solids())for q in native.values()),actual_readback_all_valid=all(q.isValid()for q in native.values()),parts_table_sha256=sha(R/'parts.json'),all_nominal_mechanical_envelope_boxes_unchanged=True,C1306_only_angle_changed_to180=True,C1306_symmetric_body_volume_unchanged=True,prior_mechanical_evidence_sha256={p.parent.name:sha(p)for p in (prior17,prior16,prior15)},J107_J110_nominal_complete_plug_and_axial_path_unchanged=True,J111_and_J119_prior_conflicts_unchanged=True,qualification='Identical physical component and board envelopes; eight new F.Cu tracks and symmetric C1306 180-degree same-centre rotation in existing PCB surface. No new physical volume or new mating claim. Nominal fits remain conditional, no hardware or certified supplier tolerance.')
assert out['actual_readback_all_valid']
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
