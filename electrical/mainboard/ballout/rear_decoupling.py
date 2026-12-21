"""Orientation-independent review of existing Storage Mini rear-side reservations."""
import argparse
from collections import Counter
import json
from math import hypot
from pathlib import Path
from audit import audit

AXIS_SIGNS = ((1,1),(1,-1),(-1,1),(-1,-1))
DATA_TABLE = "Intel 872188 rev. 002, Tables 42, 43, 51, 52, 55"
MAIN_RAILS = ("VCC_CORE","VCC_LP_ECORE","VCCGT","VCCSA","VCCPRIM_VNNAON",
              "VCCPRIM_IO","VDDQ","VDD2")

def report(workbook, layout):
    source,pins = audit(workbook)
    power = [(name,x/1000,y/1000) for name,interface,x,y in pins.values()
             if interface=="Power" and not name.endswith("_SENSE")]
    counts = Counter(name for name,*_ in power)
    caps = [o for o in layout["components"] if o["side"]=="B"
            and o.get("pattern","").startswith("Capacitor_SMD/")]
    cpu_caps = [o for o in caps if o["group"]=="CPU"]
    mem_caps = [o for o in caps if o["group"]=="MEM"]
    assert len(cpu_caps)==42 and len(mem_caps)==8
    cpu = next(o for o in layout["components"] if o["ref"]=="U1")
    assert cpu["rot"]==0 and (cpu["w"],cpu["d"])==(50,25)
    # Relative coordinates in the existing mechanical model; no orientation selected.
    cpos = [(o["x"]-cpu["x"],o["y"]-cpu["y"]) for o in cpu_caps]
    ddr = set(("U21","U22","U23","U24"))
    dram = [o for o in layout["components"] if o["ref"] in ddr]
    assert {o["ref"] for o in dram}==ddr and all(o["rot"]==0 for o in dram)
    mem_inside = {o["ref"]:sorted(c["ref"] for c in mem_caps
                   if abs(c["x"]-o["x"])+c["w"]/2<=o["w"]/2
                   and abs(c["y"]-o["y"])+c["d"]/2<=o["d"]/2) for o in dram}
    proximity = {}
    for rail in MAIN_RAILS:
        points = [(x,y) for n,x,y in power if n==rail]
        cases = []
        for sx,sy in AXIS_SIGNS:
            # Distance of each rail-ball center to the nearest currently reserved CPU MLCC center.
            # This is plan-view distance only, not a current return path or a via feasibility test.
            dd = [min(hypot(sx*x-u,sy*y-v) for u,v in cpos) for x,y in points]
            cases.append({"x_sign":sx,"y_sign":sy,"within_2mm":sum(d<=2 for d in dd),
                          "max_center_distance_mm":round(max(dd),3)})
        proximity[rail] = cases
    testpoints = [o for o in layout["components"] if o["side"]=="B" and o["ref"].startswith("TP")]
    return {"scope":"Mechanical proximity review. No copper, electrical assignment, or orientation chosen.",
      "source":source["official_pdf"],"workbook_sha256":source["workbook_sha256"],
      "datasheet_basis":DATA_TABLE,"power_and_ground_non_sense_ball_counts":dict(sorted(counts.items())),
      "sense_balls_excluded":sum(1 for n,i,*_ in pins.values() if i=="Power" and n.endswith("_SENSE")),
      "rear_cpu_reserved_0402_count":len(cpu_caps),"rear_dram_reserved_0402_count":len(mem_caps),
      "rear_testpoint_count":len(testpoints),"memory_package_envelope_contains_these_capacitor_bodies":mem_inside,
      "dram_reservations_not_under_package_envelope":sorted({i["ref"] for i in mem_caps}
                            -{ref for values in mem_inside.values() for ref in values}),
      "orientation_sweep_rail_proximity":proximity,
      "threshold_note":"2 mm probe is a comparative reporting threshold; not a design threshold."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook",type=Path)
    p.add_argument("placement",type=Path)
    a=p.parse_args()
    print(json.dumps(report(a.workbook,json.loads(a.placement.read_text())),indent=2,sort_keys=True))

