"""A25 reproducible electrical screening, not a measured or qualified stack.
Sheet solve uses actual filled In4.Cu copper from KiCad at two resolutions.
Ideal via voltage sources/sinks; copper thickness assumed, no thermal model.
"""
import json,math
from pathlib import Path
import numpy as np
from matplotlib.path import Path as Polygon
from scipy import sparse,ndimage
from scipy.sparse.linalg import spsolve
R=Path(__file__).resolve().parent
geo=json.loads((R/'m2-a25-bus-plane.json').read_text())
v=json.loads((R/'m2-a25-validation.json').read_text())
rho=.017241*(1+.00393*60)/1000 # ohm-mm at 80C
t=.018
sources=[(x,-44.3) for x in (11.8,12.6,13.4,14.2,18.2,19.0,23.2,24.0)]
loads=[(cx-1.45,cy-2.25) for cx,cy in [(-45,-39.5),(-17,-38.1),(30.5,-38.2),(44,-39.5)]]
I=7/3.135 # constant power worst allowed supply, more conservative than 7/3.3
def plane(cell):
 x=np.arange(-49.4+cell/2,49.4,cell);y=np.arange(-51+cell/2,-34,cell)
 X,Y=np.meshgrid(x,y,indexing='ij');q=np.column_stack((X.ravel(),Y.ravel()))
 grids=[];offset=0
 for layer,thickness in [('10',.018),('2',.035)]:
  mask=np.zeros(len(q),bool)
  for outer in geo[layer]:
   inside=Polygon(outer['outer']).contains_points(q)
   for h in outer['holes']:inside &= ~Polygon(h).contains_points(q)
   mask|=inside
  mask=mask.reshape(X.shape)
  ids=np.full(mask.shape,-1,int);ids[mask]=np.arange(mask.sum())+offset
  grids.append((mask,ids,thickness));offset+=int(mask.sum())
 def nodes(xy,layer,r=.28):
  mask,ids,_=grids[layer]
  return ids[mask & (np.hypot(X-xy[0],Y-xy[1])<=r)]
 source=set(np.concatenate([nodes(q,0) for q in sources]))
 sinks=[np.unique(np.concatenate([nodes(q,0),nodes((q[0],q[1]-.8),0)])) for q in loads]
 assert all(len(x) for x in sinks)
 rows=[];cols=[];vals=[]
 for mask,ids,t in grids:
  g=t/rho
  for a,b in zip(*np.where(mask)):
   i=ids[a,b]
   for da,db in ((1,0),(0,1)):
    u,w=a+da,b+db
    if u>=len(x) or w>=len(y) or not mask[u,w]:continue
    j=ids[u,w];rows.extend([i,j]);cols.extend([j,i]);vals.extend([g,g])
 # Finite 1 milliohm lumped via between nearest copper cells; assumption,
 # not a fabrication stackup claim. Each physical bus via contributes once.
 for xy in geo['bus_vias']:
  a,b=nodes(xy,0),nodes(xy,1)
  if len(a) and len(b):
   i,j=int(a[len(a)//2]),int(b[len(b)//2]);rows.extend([i,j]);cols.extend([j,i]);vals.extend([1000.,1000.])
 adjacency=sparse.csr_matrix((vals,(rows,cols)),shape=(offset,offset))
 nc,lab=sparse.csgraph.connected_components(adjacency,directed=False)
 good=np.isin(lab,np.unique(lab[list(source)]))
 assert all(good[s].all() for s in sinks),'sink disconnected at raster resolution'
 rhs=np.zeros(offset)
 for sink in sinks:rhs[sink]-=I/len(sink)
 L=sparse.diags(np.asarray(adjacency.sum(axis=1)).ravel())-adjacency
 keep=good.copy();keep[list(source)]=False
 volt=np.zeros(offset);volt[keep]=spsolve(L[keep,:][:,keep],rhs[keep])
 assert np.isfinite(volt).all()
 return {'mesh_mm':cell,'cells':int(offset),'raster_cells_disconnected_and_discarded':int((~good).sum()),'estimated_drop_V':[float(-np.mean(volt[s])) for s in sinks],'max_abs_plane_drop_V':float(-volt.min()),'all_four_loads_A_each':I}
q=[plane(.25),plane(.125)]
# Feedback divider 0.1%; Vref specified 0.594..0.606.
nom=.6*(1+45.3/9.88);vmin=.594*(1+45.3*.999/(9.88*1.001));vmax=.606*(1+45.3*1.001/(9.88*.999))
drops=[]
for k,branch in enumerate(v['branch_trace_DC_drop_study']):
 trace=branch['parallel_trace_resistance_ohm']*I;sw=.045*I;pd=q[1]['estimated_drop_V'][k]
 # Additional engineering allowance, not a measured bound: input/output escape,
 # via barrels, connector lands and contacts, regulation sense location.
 extra=.025
 drops.append({'disk':k+1,'load_A_at_7W_3p135V':I,'actual_parallel_route_drop_V':trace,'hot_efuse_max_Ron_drop_V':sw,'estimated_plane_drop_V':pd,'other_drop_allowance_V':extra,'screened_low_socket_V':vmin-trace-sw-pd-extra})
# Rated / effective distinction, DC bias nonlinear and no raw manufacturer curve
# was obtained. These are minimum required DC retention ratios, not predictions.
caps=[dict(refs='C51-C56',part='GRM31C81E226KE11L',nominal_each_uF=22,qty=6,tol=.10,temp=.22,aging=.10,required=40,voltage=12),dict(refs='C57-C62',part='GRM31CR61C476ME44L',nominal_each_uF=47,qty=6,tol=.20,temp=.15,aging=.10,required=88,voltage=nom),dict(refs='C65',part='GRM21BR61C106KE15L',nominal_each_uF=10,qty=1,tol=.10,temp=.15,aging=.10,required=4.7,voltage=4.7)]
for c in caps:
 c['minimum_DC_bias_retention_fraction_needed']=c['required']/(c['nominal_each_uF']*c['qty']*(1-c['tol'])*(1-c['temp'])*(1-c['aging']))
 c['manufacturer_curve_at_operating_condition_verified']=False
ripple=nom*(1-nom/12)/(1.2e-6*1.2e6)
Irms=4*I
DCR80=.0128*(1+.00393*60)
out={'status':'engineering_screen_not_qualified','feedback_nominal_V':nom,'feedback_dc_min_V':vmin,'feedback_dc_max_V':vmax,'plane_thickness_assumed_mm':{'In4':.018,'B':.035},'plane_temperature_assumed_C':80,'plane_mesh_convergence':q,'branch_screen':drops,'drive_3V3_min_assumed_3p135_V':3.135,'worst_screen_passes':all(a['screened_low_socket_V']>=3.135 for a in drops),'caps':caps,'inductor_nominal_ripple_A_pp_12V':ripple,'inductor_worst_L_minus20_percent_ripple_A_pp_12V':ripple/.8,'inductor_DC_load_A_4x7W_at_min_voltage':Irms,'inductor_DCRmax_80C_ohm':DCR80,'inductor_copper_loss_W_80C_only':DCR80*(Irms**2+(ripple/.8)**2/12),'inductor_40C_rise_reference_A':10,'inductor_20C_rise_reference_A':7,'per_branch_eFuse_hot_loss_W':.045*I*I,'input_current_A_4x7W_12V_92percent_excluding_protection':28/(12*.92),'three_layer_input_current_A_same_assumption':3*28/(12*.92),'input_eFuse_typical_threshold_A_before_tolerance':3334/750,'branch_eFuse_typical_threshold_A':3334/1240,'branch_threshold_screen_min_A_assuming_15percent_and_1percent_R':3334/1240*.85/1.01,'branch_threshold_screen_max_A_assuming_15percent_and_1percent_R':3334/1240*1.15/.99,'hot_assembly_and_BMS_available_power_qualified':False,'supplier_copper_stack_and_WC_capacitance_verified':False}
margin=min(d['screened_low_socket_V'] for d in drops)-3.135
cycle_s=1/1.2e6
out['static_low_voltage_margin_V_assumed']=margin
out['static_high_voltage_margin_V_to_3p465']=3.465-vmax
out['branch_OVLO_nominal_V']=1.2*(1+19.1/10)
out['branch_OVLO_min_max_V_ref_and_0p1pct_dividers']=[1.183*(1+19.1*.999/(10*1.001)),1.223*(1+19.1*1.001/(10*.999))]
out['OVLO_is_secondary_not_SSD_absmax_guarantee']=True
out['single_switching_cycle_no_control_response_cap_bound_uF']={'single_7W_disk_step':I*cycle_s/margin*1e6,'simultaneous_four_disk_step':4*I*cycle_s/margin*1e6,'assumes_ideal_ESR_and_zero_local_SSD_capacitance':True}
out['ideal_88uF_single_cycle_droop_mV']={'single_disk':I*cycle_s/88e-6*1000,'four_disks':4*I*cycle_s/88e-6*1000}
out['minimum_required_hot_Ron_max_ohm_if_only_switch_improves']={'30mV_dynamic_margin_target':.045-(.030-margin)/I,'50mV_dynamic_margin_target':.045-(.050-margin)/I}
out['dynamic_min_max_and_OSC_validation_qualified']=False
out['three_layer_input_W_incl_hot_branch_switch_loss_92pct_assumption']=3*(28+4*.045*I*I)/.92
out['three_layer_input_W_basis_excludes_input_efuse_wire_buck_standby_and_CPU']=True
print(json.dumps(out,indent=2))
