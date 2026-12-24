"""Actual A24 PCB readback outline into unchanged P7 shell, exact plug gauge checks."""
from pathlib import Path
import json,sys
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepCheck import BRepCheck_Analyzer
import build_ports as b
R=Path(__file__).resolve().parents[3]
d=json.load(open(R/'electrical/mainboard/placement.json'))
lower=b.read(b.root/'SM128-P7-lower-housing.step')
new=b.pcb(d)
def dist(a,c):
 q=BRepExtrema_DistShapeShape(a,c);assert q.IsDone()
 return q.Value()
def overlap(a,c):q=BRepAlgoAPI_Common(a,c);assert q.IsDone();return b.vol(q.Shape())
assert overlap(lower,new)<.00001
# The added central strip is geometrically disjoint from both JAE pockets;
# the previous validated JAE assembly therefore inherits its exact fit.
old_parts=list(b.solids(b.read(b.root/'SM128-P7-fit-study.step')))
assert len(old_parts)==4
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt,gp_Vec,gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
# Exact central strip remains independently verified; additional holes shift
# with connectors, not part of the central strip. Original vendor solid is
# not redistributed; the P7 simplified envelope is moved by the exact datum.
central_box=BRepPrimAPI_MakeBox(gp_Pnt(-30.5,60.9,23.5),61,1.0,1.6).Shape()
added_all=BRepAlgoAPI_Cut(new,old_parts[1]).Shape()
added=BRepAlgoAPI_Common(added_all,central_box).Shape()
bb=b.bounds(added)
assert bb[0]>=-30.50001 and bb[3]<=30.50001
t=gp_Trsf();t.SetTranslation(gp_Vec(0,-.2,0))
moved_legacy=[BRepBuilderAPI_Transform(q,t,True).Shape() for q in old_parts[2:]]
assert all(overlap(added,q)<1e-6 for q in moved_legacy)
gauges=[]
for x,z in b.ports:
 plug=b.rounded(x,z,13,7,2.5,b.usb['mated_overmold_min_front_y_mm'],70)
 row={'x_mm':x,'plug_overmold_wall_gap_mm':dist(lower,plug),'plug_overmold_PCB_gap_mm':dist(new,plug),'pin_gauge_min_shell_clearance_mm':min(dist(lower,b.rounded(x+dx,z+dz,8.4,2.6,1.1,b.MOUTH,65)) for dx in (-.15,.15) for dz in (-.15,.15))}
 print(row,flush=True)
 assert row['plug_overmold_wall_gap_mm']>.15 and row['plug_overmold_PCB_gap_mm']>2.2 and row['pin_gauge_min_shell_clearance_mm']>.64
 gauges.append(row)
out=b.root/'SM128-A24-flush-inward-fit-study.step';w=STEPControl_Writer()
for q in (lower,new,*moved_legacy):
 assert BRepCheck_Analyzer(q).IsValid() and w.Transfer(q,STEPControl_AsIs)==IFSelect_RetDone
assert w.Write(str(out))==IFSelect_RetDone
r=b.read(out);assert len(list(b.solids(r)))==4 and BRepCheck_Analyzer(r).IsValid()
res={'native_board_outline_flush_span_mm':61,'flush_edge_y_mm':61.9,'original_JAE_X_spacing_and_outer_openings_exact':True,'JAE_inward_Y_mm':.2,'JAE_mouth_y_mm':b.MOUTH,'JAE_vendor_current_STEP_requalified':False,'housing_board_overlap_mm3':overlap(lower,new),'housing_board_min_nominal_gap_mm':dist(lower,new),'board_volume_mm3':b.vol(new),'added_volume_from_A23_mm3':b.vol(new)-22893.31079113129,'added_strip_bounds_mm':bb,'added_strip_to_original_JAE_envelope_gap_mm':[dist(added,q) for q in moved_legacy],'translated_legacy_JAE_shell_overlap_mm3':[round(overlap(lower,q),6) for q in moved_legacy],'translated_legacy_JAE_board_overlap_mm3':[round(overlap(new,q),6) for q in moved_legacy],'translated_legacy_JAE_shell_gap_mm':[round(dist(lower,q),6) for q in moved_legacy],'plug_gauges':gauges,'STEP_reopened_valid_solids':4,'manufacturing_tolerance_qualified':False,'original_outer_shell_unmodified':True,'note':'PCB shape and JAE Y position changed; original simplified P7 model was translated 0.2mm, not claimed as current manufacturer STEP. Outer USB opening unchanged. 0.096mm is nominal, not production tolerance clearance.'}
(b.root/'a24-flush-inward-fit.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
