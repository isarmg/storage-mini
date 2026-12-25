"""Read-only native XBF geometry and conditional passive flow screening; no fan P-Q assigned to the concept shell."""
from pathlib import Path
import argparse,json,math,hashlib
import cadquery as cq
from dock_g4 import profile_solid
from dock_full_face import box,cyl,overlap
from dock_g4_integrated_fan_shell import precise_bounds
from dock_g4_tangent_15mm_40rows import read_native
RHO=1.127; MU=1.92e-5; CP=1006.;CFM=.00047194745;T=0.02
SHA='ad28bc47b4deddec59758411d6c0c42c8fe876d0f183466528c4c83a1ee77d9a'

def area(q,objs):
 return (q.Volume()-sum(overlap(q,g) for g in objs)) / T

def geometry(native,layout):
 assert hashlib.sha256(native.read_bytes()).hexdigest()==SHA
 p=read_native(native);assert len(p)==93 and len(p['CASE_G4'].Solids())==1
 inner=profile_solid(3,11,97);occ={n:g for n,g in p.items() if n not in ['CASE_G4','LIFT_OFF_G4_FRAME','TOP_SSD_CONTACT']};bb={n:precise_bounds(g) for n,g in occ.items()};outer={}
 for n,g in occ.items():
  b=bb[n]
  outer[n]=cyl((b[3]-b[0])/2,b[4]-b[1],(b[0]+b[3])/2,b[1],(b[2]+b[5])/2,(0,1,0)) if 'STRAIGHT_TUBE_VISUAL' in n else g
 def section(x,Y0=3.,Y1=197.,Z0=11.,Z1=97.,hydraulic=False):
  q=box(x-T/2,Y0,Z0,x+T/2,Y1,Z1).intersect(inner)
  sel=[g for n,g in (outer if hydraulic else occ).items() if bb[n][0]<x+T/2 and bb[n][3]>x-T/2 and bb[n][1]<Y1 and bb[n][4]>Y0 and bb[n][2]<Z1 and bb[n][5]>Z0]
  return dict(inner_area_mm2=q.Volume()/T,free_area_mm2=area(q,sel),obstruction_count=len(sel))
 xs=[5.5,10,16,25,35,50,90,110,120,132,133.5,150,170.5,171.75,173,178,185,190.5,193,196]
 sections={str(x):section(x,hydraulic=True) for x in xs};lane_sections={}
 for x in [5.5,10,16,25,35,50,90,110,120,132]:
  y=61 if x<113 else 72;lane_sections[str(x)]={'PSU':section(x,3,y,hydraulic=True),'COND':section(x,y+2,197,hydraulic=True)}
 print('actual sections',sections,flush=True)
 fan=occ['ONE_PIECE_THREE_FAN_HOUSING_CONCEPT_NO_ROTORS'];fbb=bb['ONE_PIECE_THREE_FAN_HOUSING_CONCEPT_NO_ROTORS'];x=150
 fan_open=section(x,fbb[1],fbb[4],fbb[2],fbb[5],True)['free_area_mm2'];frame_outer=section(x,fbb[1],fbb[4],fbb[2],fbb[5],True)['inner_area_mm2'];total=sections[str(x)]['inner_area_mm2'];ext=total-frame_outer
 ret={'station_x_mm':x,'frame_bbox_mm':fbb,'inner_total_mm2':total,'frame_outer_projection_mm2':frame_outer,'three_empty_bore_area_mm2':fan_open,'outside_frame_return_geometric_area_mm2':ext,'lower_z11_to34_mm2':section(x,3,197,11,34,True)['free_area_mm2'],'upper_z94_to97_mm2':section(x,3,197,94,97,True)['free_area_mm2'],'side_y3_to14_and194_to197_mm2':section(x,3,14,34,94,True)['free_area_mm2']+section(x,194,197,34,94,True)['free_area_mm2']}
 assert abs(sum(ret[k] for k in ['lower_z11_to34_mm2','upper_z94_to97_mm2','side_y3_to14_and194_to197_mm2'])-ext)<.05
 ret['outside_frame_sampled_station_areas_mm2']={str(t):sections[str(t)]['inner_area_mm2']-section(t,fbb[1],fbb[4],fbb[2],fbb[5],True)['inner_area_mm2'] for t in [133.5,150,170.5]}
 ret['outside_frame_min_sampled_area_mm2']=min(ret['outside_frame_sampled_station_areas_mm2'].values())
 lanes={};gap_defs=[]
 for lane in ['PSU','COND']:
  names=sorted((n for n in occ if n.startswith(lane+'_COPPER_FIN')),key=lambda n:bb[n][1]);fins=[occ[n] for n in names];b=[bb[n] for n in names];major=sum(f.Area() for g in fins for f in g.Faces() if f.geomType()=='PLANE' and precise_bounds(f)[4]-precise_bounds(f)[1]<1e-5);gaps=[]
  for a,z in zip(b,b[1:]):
   y0,y1=a[4],z[1];z0,z1=max(a[2],z[2]),min(a[5],z[5]);gaps.append(dict(gap_mm=y1-y0,height_mm=z1-z0,y0=y0,y1=y1,z0=z0,z1=z1));gap_defs.append((lane,gaps[-1]))
  areas={str(x):sum(section(x,g['y0'],g['y1'],g['z0'],g['z1'],True)['free_area_mm2'] for g in gaps) for x in [173,178,185,190.5]}
  lanes[lane]={'actual_fin_count':len(fins),'actual_interplate_channel_count':len(gaps),'fin_major_air_side_faces_geometric_area_m2':major/1e6,'fin_total_surface_area_m2':sum(g.Area() for g in fins)/1e6,'fin_depth_mm':b[0][3]-b[0][0],'interplate_gap_mm_minmax':[min(g['gap_mm'] for g in gaps),max(g['gap_mm'] for g in gaps)],'channel_height_mm_counts':{str(round(h,4)):sum(abs(g['height_mm']-h)<1e-4 for g in gaps) for h in sorted(set(g['height_mm'] for g in gaps))},'channel_nominal_open_area_mm2':sum(g['gap_mm']*g['height_mm'] for g in gaps),'hydraulic_outer_tube_exclusion_channel_areas_mm2':areas,'gaps':gaps}
 print('fins measured', {k:{x:y for x,y in v.items() if x!='gaps'} for k,v in lanes.items()},flush=True)
 bypass={str(x):sections[str(x)]['free_area_mm2']-sum(q['hydraulic_outer_tube_exclusion_channel_areas_mm2'][str(x)] for q in lanes.values()) for x in [173,178,185,190.5]}
 a=bb['LOP60048_UPRIGHT_FULL_ENVELOPE'];nom=occ['LOP60048_UPRIGHT_FULL_ENVELOPE'];center=[(a[i]+a[i+3])/2 for i in range(3)];d=[128.,38.5,77.2];c=box(*(center[i]-d[i]/2 for i in range(3)),*(center[i]+d[i]/2 for i in range(3)));anchor=box(5,center[1]-d[1]/2,center[2]-d[2]/2,133,center[1]+d[1]/2,center[2]+d[2]/2)
 maxi={}
 for k,g in [('nominal',nom),('centered_max',c),('x5_anchored_max',anchor)]:
  b=precise_bounds(g);og=g.cut(inner);maxi[k]={'bbox_mm':b,'outside_true_inner_envelope_mm3':max(0,og.Volume(1e-8)),'outside_inner_reference_integral_difference_mm3':max(0,g.Volume()-overlap(g,inner)),'gap_to_fan_start_x133_mm':133-b[3],'gap_to_inside_top_z97_mm':97-b[5],'gap_to_inside_floor_z11_mm':b[2]-11,'gap_to_guide_mm':g.distance(occ['PSU_INLET_GUIDE_ENDS_AT_FAN_X133'])}
 inp=json.loads(layout.read_text())['accepted'];a={k:sum(1 for r in inp if r['side']==s and (r['lane']==k if s=='LEFT' else True))*math.pi*.75**2 for k,s in [('PSU','LEFT'),('COND','LEFT'),('SHARED','RIGHT')]};assert len(inp)==5348
 low=[r for r in inp if r['side']=='RIGHT' and r['center'][2]-.75<(42 if r['center'][1]<48 else 36 if r['center'][1]<72 else 34)]
 return dict(native_xbf_sha256=SHA,actual_sections_mm2=sections,pre_fan_lane_sections_mm2=lane_sections,fan_return_geometric_sections=ret,fin_geometric_channels=lanes,downstream_non_interplate_void_mm2=bypass,psu_tolerance_max_envelopes=maxi,side_open_area_mm2=a,right_low_pores=len(low),right_low_normal_area_mm2=len(low)*math.pi*.75**2,airflow_qualified=False,thermal_qualified=False,manufacturing_qualified=False)

def q_orifice(p,A,cd):return cd*A*1e-6*math.sqrt(2*p/RHO)/CFM

def pressure(g):
 a=g['side_open_area_mm2'];Ai=a['PSU']+a['COND'];Ao=a['SHARED'];Ab=g['fan_return_geometric_sections']['outside_frame_min_sampled_area_mm2'];out=[]
 for p in [25,50,100,200,300]:
  for cd in [.4,.55,.75]:
   fresh=math.sqrt(2*p/RHO)/math.sqrt((1/(cd*Ai*1e-6))**2+(1/(cd*Ao*1e-6))**2)/CFM
   out.append(dict(conditional_fan_static_rise_Pa=p,bore_Cd_assumed=cd,upper_shell_only_fresh_CFM=fresh,return_CFM_by_effective_Cd={str(c):q_orifice(p,Ab,c) for c in [.1,.25,.5]},reference_gross_required_at_shell_only_flow_CFM={str(c):fresh+q_orifice(p,Ab,c) for c in [.1,.25,.5]}))
 # Equivalent parallel branch screen for a common pressure drop ACROSS fin bank only.
 # Using min real interplate hydraulic area and representative minimum height/hydraulic diameter; not an actual pressure prediction.
 def finflow(dp,Q,K):
  gs=Q['gaps'];A=min(Q['hydraulic_outer_tube_exclusion_channel_areas_mm2'].values())*1e-6;gap=min(v['gap_mm'] for v in gs)*1e-3;h=min(v['height_mm'] for v in gs)*1e-3;Dh=2*gap*h/(gap+h);L=Q['fin_depth_mm']/1000
  def loss(q):
   v=q*CFM/A;Re=max(RHO*v*Dh/MU,1e-9);f=max(96/Re,.3164*Re**-.25);return .5*RHO*v*v*(K+f*L/Dh)
  l,r=0,500
  for _ in range(60):
   m=(l+r)/2
   if loss(m)>dp:r=m
   else:l=m
  return (l+r)/2
 branch=[];bypass=min(g['downstream_non_interplate_void_mm2'].values())
 for dp in [10,25,50,100]:
  for K in [2,5,11]:
   fin={k:finflow(dp,v,K) for k,v in g['fin_geometric_channels'].items()}
   for cd in [.1,.25,.5]:
    bypassflow=q_orifice(dp,bypass,cd);t=bypassflow+sum(fin.values());branch.append(dict(assumed_core_drop_Pa=dp,assumed_fin_minor_loss_K=K,assumed_effective_bypass_Cd=cd,conditional_interplate_CFM=fin,conditional_non_interplate_CFM=bypassflow,conditional_interplate_flow_fraction=sum(fin.values())/t))
 losses={str(P):{str(eta):P*(1/eta-1) for eta in [.92,.95]} for P in [200,400,600]};cap={str(q):{str(dt):RHO*CP*q*CFM*dt for dt in [5,10,20,30]} for q in [10,23,30,50,70]}
 psu23={str(cd):.5*RHO*(23*CFM/(cd*a['PSU']*1e-6))**2 for cd in [.4,.55,.75]}
 return dict(PSU_23CFM_required_left_designated_hole_drop_only_Pa_by_assumed_Cd=psu23,conditional_shell_only_pressure_bounds=out,conditional_parallel_core_branches=branch,psu_output_heat_loss_W_by_efficiency=losses,bulk_air_sensible_heat_capacity_W=cap,reference_standalone_fan_only={'part':'9GA0648P1K03','url':'https://products.sanyodenki.com/en/sanace/dc/dc-fan/9GA0648P1K03/','free_delivery_CFM':53.,'shutoff_Pa':600.,'rated_input_W':11.52,'three_free_delivery_arithmetic_only_CFM':159.,'not_validated_for_concept_common_housing':True},warning='No operating point solved; all pressures and coefficients are assumptions, not measured or CFD. Fresh shell-only bound excludes device losses; bypass return closure/weather cannot be inferred. No duty factor, net heat rejection, PSU 23CFM qualification or rating assigned.')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('native',type=Path);ap.add_argument('layout',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();g=geometry(a.native,a.layout);g['conditional_pressure_screen']=pressure(g);a.out.write_text(json.dumps(g,indent=2)+'\n');print('wrote',a.out,flush=True)
