#!/usr/bin/env python3
"""SM128 BTB30: steady thermal sheet finite-volume network with explicitly
parameterized contacts. No CFD, die temperature, vapor-chamber dry-out or
qualification claim. All heat allocations and unresolved contacts are assumptions.
"""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from matplotlib.path import Path as P
R=Path(__file__).resolve().parents[1]; H=Path(__file__).resolve().parent
B=H/'baseline'
for row in (B/'SHA256SUMS').read_text().splitlines():
    digest,name=row.split(None,1);assert hashlib.sha256((B/name.strip()).read_bytes()).hexdigest()==digest
D=json.loads((B/'design.json').read_text());G=json.loads((B/'geometry.json').read_text());C=json.loads((B/'btb30-stack-fit.json').read_text());M=json.loads((B/'placement.json').read_text());DG=json.loads((B/'m2-btb30-native-geometry.json').read_text());PW=json.loads((B/'a26-host12-power-budget.json').read_text())
assert D['outer_mm']==[128,128,50] and D['alternative_drive_boards']['m2']['layers']==3 and D['alternative_drive_boards']['m2']['slots_each']==4
assert C['plate_z_spans_mm']==[[30,32],[36,38],[42,44]]
PLANES=np.asarray(G['inner_planes']);PERIM=sum(math.dist(a,b) for a,b in zip(G['inner'],G['inner'][1:]+G['inner'][:1]))
F={a['ref']:a for a in M['components']}
PROFILES={
 'nominal_cold_pcm':dict(kvc=1500.,kvcz=50.,pcm=1.5e-4,kpad=3.,drive_r=5e-4,board_k=15.,ssd_k=12.,joint_h=500.,bat_top_r=.02,bat_bottom_r=.01),
 'activated_pcm':dict(kvc=1500.,kvcz=50.,pcm=3.2258e-5,kpad=3.,drive_r=5e-4,board_k=15.,ssd_k=12.,joint_h=500.,bat_top_r=.02,bat_bottom_r=.01),
 'weak_contacts':dict(kvc=500.,kvcz=20.,pcm=5e-4,kpad=1.5,drive_r=1.5e-3,board_k=8.,ssd_k=5.,joint_h=150.,bat_top_r=.025,bat_bottom_r=.025),
 'strong_contacts':dict(kvc=3000.,kvcz=100.,pcm=3.2258e-5,kpad=6.,drive_r=2.5e-4,board_k=25.,ssd_k=20.,joint_h=1000.,bat_top_r=.04,bat_bottom_r=.005),
}
class Network:
 def __init__(self):self.n=0;self.i=[];self.j=[];self.v=[];self.sources=[];self.bound=[];self.thermal_groups={}
 def nodes(self,n):a=np.arange(self.n,self.n+n);self.n+=n;return a
 def link(self,a,b,g):
  a,b,g=np.broadcast_arrays(a,b,g);a=a.ravel();b=b.ravel();g=g.ravel();assert np.all(g>0) and np.all(a>=0) and np.all(b>=0)
  self.i.extend([a,b,a,b]);self.j.extend([a,b,b,a]);self.v.extend([g,g,-g,-g])
 def fixed(self,a,g,t,name):
  a,g=np.broadcast_arrays(a,g);a=a.ravel();g=g.ravel();assert np.all(g>0);self.i.append(a);self.j.append(a);self.v.append(g);self.bound.append((a,g,t,name))
 def heat(self,a,w):
  a=np.asarray(a).ravel();assert len(a) and w>=0;self.sources.append((a,np.broadcast_to(w/len(a),a.shape)))
 def solve(self):
  K=coo_matrix((np.concatenate(self.v),(np.concatenate(self.i),np.concatenate(self.j))),shape=(self.n,self.n)).tocsc();q=np.zeros(self.n);h=np.zeros(self.n)
  for a,w in self.sources:np.add.at(h,a,w)
  q[:]=h
  for a,g,t,n in self.bound:np.add.at(q,a,g*t)
  t=spsolve(K,q);assert np.all(np.isfinite(t));res=float(np.max(abs(K@t-q)));assert res<1e-6
  flux={}
  for a,g,T,n in self.bound:flux[n]=flux.get(n,0)+float(np.sum(g*(t[a]-T)))
  bal=float(h.sum()-sum(flux.values()));assert abs(bal)<1e-5
  return t,flux,float(h.sum()),bal,res,len(K.data)

def run(dx,profile,cpu,ssd=7.,amb=25.,pad_override=None,cpu_pcm_count=None,cpu_pcm_areal=None,gel_mm=None,gel_k=3.5,placement_override=None,extra_wire_loss_W=0.,pcb_patch=False,pcb_spread=None,pcb_copper_contact=None,unified_frame_fractions=None):
 cfg=dict(PROFILES[profile]);M=globals()['M'] if placement_override is None else placement_override;F={a['ref']:a for a in M['components']};n=Network();x=np.arange(-64+dx/2,64,dx);X,Y=np.meshgrid(x,x,indexing='xy');xy=np.stack([X.ravel(),Y.ravel()],axis=1);A=(dx/1000)**2
 # Actual inner G4 chord approximation; each unit normal offset by 1 mm gives VC 122 envelope.
 inward=np.ones(X.size,dtype=bool)
 for a,b,c in PLANES:inward &= (a*xy[:,0]+b*xy[:,1]+c<=-1+1e-8)
 vc_mask=inward.reshape(X.shape);shell_bottom=P(np.asarray(G['inner'])).contains_points(xy).reshape(X.shape)
 hostmask=P(np.asarray(M['base_outline'])).contains_points(xy).reshape(X.shape)
 carriermask=P(np.asarray(DG['flattened_KiCad_contours']['outer'])).contains_points(xy).reshape(X.shape)
 def box(cx,cy,w,h):return (abs(X-cx)<=w/2)&(abs(Y-cy)<=h/2)
 def area_weights(cx,cy,w,h):
  wx=np.maximum(0,np.minimum(X+dx/2,cx+w/2)-np.maximum(X-dx/2,cx-w/2));wy=np.maximum(0,np.minimum(Y+dx/2,cy+h/2)-np.maximum(Y-dx/2,cy-h/2));return wx*wy*1e-6
 def to_node_area(i,arr,weights,rpp):
  ok=(arr>=0)&(weights>0);assert ok.any();n.link(i,arr[ok],weights[ok]/rpp)
 def join_area(l,r,weights,rpp):
  ok=(l>=0)&(r>=0)&(weights>0)
  if ok.any():n.link(l[ok],r[ok],weights[ok]/rpp)
 def sheet(mask,k,t,extra=None):
  ix=np.full(mask.shape,-1,dtype=int);ix[mask]=n.nodes(int(mask.sum()));
  for axis in (0,1):
   a=np.take(ix,np.arange(ix.shape[axis]-1),axis);b=np.take(ix,np.arange(1,ix.shape[axis]),axis);ok=(a>=0)&(b>=0)
   if extra is None: n.link(a[ok],b[ok],k*t/1000)
   else:
    assert extra.shape==mask.shape and np.all(extra>=0)
    aa=np.take(extra,np.arange(ix.shape[axis]-1),axis);bb=np.take(extra,np.arange(1,ix.shape[axis]),axis)
    # Homogenized sheet upper-bound with continuous filled copper fraction.
    n.link(a[ok],b[ok],k*t/1000+np.minimum(aa,bb)[ok])
  return ix
 def join(l,r,m,rpp):
  ok=m&(l>=0)&(r>=0);assert ok.any();n.link(l[ok],r[ok],A/rpp)
 def to_node(i,arr,mask,rpp):
  ids=arr[mask&(arr>=0)];assert len(ids);n.link(i,ids,A/rpp)
 def heat_map(arr,mask,W):n.heat(arr[mask&(arr>=0)],W)
 vc=[sheet(vc_mask,cfg['kvc'],2) for _ in range(3)];pcb=sheet(hostmask,cfg['board_k'],1.6,pcb_spread);bot=sheet(shell_bottom,160,2)
 car=[sheet(carriermask,10,0.8) for _ in range(3)]
 # Shell ring reduced vertical columns (actual perimeter, 2mm wall) with convection.
 zc=np.array([1,6,14,22,28,33,39,45,48.5]);sz=n.nodes(len(zc));h=8.;wall_area=PERIM*2*1e-6
 for i in range(len(zc)-1):n.link(sz[i],sz[i+1],160*wall_area/((zc[i+1]-zc[i])*1e-3))
 ze=np.array([0,3.5,10,18,25,30.5,36,42,47,50]);
 for i in range(len(zc)):n.fixed(sz[i],h*PERIM*(ze[i+1]-ze[i])*1e-6,amb,'room')
 n.fixed(sz[-1],cfg['joint_h']*wall_area,10.,'lid10')
 n.fixed(bot[bot>=0],h*A,amb,'room')
 def boundary(arr):
  m=arr>=0;return m&(~np.roll(m,1,0)|~np.roll(m,-1,0)|~np.roll(m,1,1)|~np.roll(m,-1,1))
 def side_link(arr,node,coef,thick):
  a=arr[boundary(arr)];n.link(a,node,coef*PERIM*thick*1e-6/len(a))
 side_link(bot,sz[0],2e4,2);side_link(pcb,sz[3],30,1.6)
 for i,s in enumerate(vc):side_link(s,sz[5+i],30,2)
 # exact 3 stepped copper bridge section areas from verified CAD volume, not uniform thick wings.
 zmid=[31,34,37,40,43,46];length=[2,4,2,4,2,4]
 seam_len=46-2*(.65*20/104);seam_area=seam_len*2*1e-6
 bridge=[]
 frame_nodes=[]
 if unified_frame_fractions is None:
  for b in range(3):
   ids=n.nodes(6);bridge.append(ids);areas=[C['per_bridge_section_area_mm2'][b] if i%2==0 else C['per_bridge_bay_area_mm2'][b] for i in range(6)]
   for i in range(5):Rth=(length[i]/2*1e-3)/(390*areas[i]*1e-6)+(length[i+1]/2*1e-3)/(390*areas[i+1]*1e-6);n.link(ids[i],ids[i+1],1/Rth)
   n.fixed(ids[-1],1/((length[-1]/2*1e-3)/(390*areas[-1]*1e-6)+1e-4/(areas[-1]*1e-6)),10.,'lid10')
   # PCM area based on 2mm vertical seam of each 0.65mm rounded spine. Equal edge-face width cells.
   for i,s in enumerate(vc):
    if b==0:edge=(X<-61+dx+.01)&(abs(Y)<=23)
    elif b==1:edge=(X>61-dx-.01)&(abs(Y)<=23)
    else:edge=(Y>61-dx-.01)&(abs(X)<=23)
    ix=s[edge&(s>=0)];assert len(ix)>0
    # Temperature at VC midplane in-plane first half cell to edge + PCM measured/assumed areal R.
    link=seam_area/(cfg['pcm']+dx/2e3/cfg['kvc']);n.link(ix,ids[2*i],link/len(ix))
   # copper external face sees small enclosed air gap to wall, not direct bond.
   for i,q in enumerate(ids):
    width=46 if i%2==0 else (75 if b<2 else 73);gap=C['bridge_to_shell_gap_mm'][b]*1e-3;g=(.026/gap+4)*width*length[i]*1e-6
    n.link(q,sz[np.argmin(abs(zc-zmid[i]))],g)
 else:
  # Each bay has one planar copper frame with PCM on both broad faces.
  # Separate sheet nodes retain lateral heat spreading; only actual projected
  # fractional area couples VC to copper and top copper to the 10 C lid.
  assert len(unified_frame_fractions)==3
  for i,frac in enumerate(unified_frame_fractions):
   assert frac.shape==X.shape and np.all((frac>=0)&(frac<=1))
   mask=(frac>.05)&vc_mask
   fr=sheet(mask,390,3.8);frame_nodes.append(fr)
   # Half VC thickness + PCM + half Cu thickness.
   rpp=.001/cfg['kvcz']+cfg['pcm']+.0019/390
   join_area(vc[i],fr,frac*A,rpp)
   if i<2:join_area(fr,vc[i+1],frac*A,rpp)
   else:
    ok=(fr>=0)&(frac>0)
    n.fixed(fr[ok],frac[ok]*A/(cfg['pcm']+.0019/390),10.,'lid10')
 # 3 SSD composite finite-volume sheets, 4 independent drives per layer.
 drives=[];controllers=[]
 for lev in range(3):
  row=[];ctrl=[]
  for j,m in enumerate(G['m2']):
   cx,cy=m['center'];s=sheet(box(cx,cy,22,80),cfg['ssd_k'],2.5);row.append(s)
   patches=[box(cx,-16,10,10),box(cx,9,14,14),box(cx,34,14,14)]
   ctrl.append(s[patches[0]&(s>=0)]);heat_map(s,patches[0],ssd*.55);heat_map(s,patches[1],ssd*.225);heat_map(s,patches[2],ssd*.225)
   contact=patches[0]|patches[1]|patches[2];rpp=cfg['drive_r']+(.001/cfg['kvcz']);join(s,vc[lev],contact,rpp)
   if lev<2:join(s,vc[lev+1],contact,rpp)
   else:n.fixed(s[contact&(s>=0)],A/cfg['drive_r'],10.,'lid10')
  drives.append(row);controllers.append(ctrl)
 # each carrier PCB 3.41 W based on actual A26 load-at-buck-input & 4x7W; scale with SSD load.
 if ssd==7.:
  # Historical A26 exact benchmark, preserved for byte-level reproduction.
  layer_loss=[a['load_W_at_buck_input']-28 for a in PW['supply_power_screen'][0]['layers']]
  wire_loss=PW['supply_power_screen'][0]['total_12V_source_W']-sum(a['load_W_at_buck_input'] for a in PW['supply_power_screen'][0]['layers'])
  loss_scale=1.
 else:
  # 3.135V lower screening voltage, each 45mohm hot eFuse; 92% drive buck.
  Pstage=(4*ssd+4*.045*(ssd/3.135)**2)/.92
  curr=[(12-math.sqrt(12**2-4*a['assumed_series_ohm']*Pstage))/(2*a['assumed_series_ohm']) for a in PW['supply_power_screen'][0]['layers']]
  layer_loss=[Pstage-4*ssd]*3
  wire_loss=sum(a['assumed_series_ohm']*i*i for a,i in zip(PW['supply_power_screen'][0]['layers'],curr))+extra_wire_loss_W
  oldwire=PW['supply_power_screen'][0]['total_12V_source_W']-sum(a['load_W_at_buck_input'] for a in PW['supply_power_screen'][0]['layers']);loss_scale=wire_loss/oldwire
 for lev,s in enumerate(car):
  for cx,w in [(-30,.45),(8,.55)]:heat_map(s,box(cx,-42,12,9),layer_loss[lev]*w)
  join(s,vc[lev],s>=0,.0008+.001/cfg['kvcz'])
 # CPU equivalent package node: actual nominal z-top 26.9 -> lower VC z30; no assumed CPU copper shim.
 cpu_node=int(n.nodes(1)[0]);cf=F['U1'];cm=box(cf['x'],cf['y'],cf['w'],cf['d']);cpu_gap=30-(M['board_top_z_candidate_mm']+cf['h']);assert abs(cpu_gap-3.1)<1e-8
 cpu_r=(cpu_gap*1e-3/(cfg['kpad'] if pad_override is None else pad_override))+.00007+.001/cfg['kvcz']
 if cpu_pcm_count is not None:
  assert pad_override==390 and cpu_pcm_count in (1,2) and cpu_pcm_areal>0
  # A 0.05mm compressed PCM bondline is only a geometrical screen. Its measured/assumed R'' includes bondline/interface.
  cpu_r=(cpu_gap-.05*cpu_pcm_count)*1e-3/390+cpu_pcm_count*cpu_pcm_areal+.001/cfg['kvcz']
 to_node(cpu_node,vc[0],cm,cpu_r);to_node(cpu_node,pcb,cm,.0015);n.heat([cpu_node],cpu)
 # Local package nodes and explicit optional pad contact to VC (requires actual compression).
 parts={};gelstack=[]
 def component(ref,W,w=None,d=None):
  a=F[ref];cx,cy=a['x'],a['y'];w=w or a['w'];d=d or a['d'];m=box(cx,cy,w,d);z=int(n.nodes(1)[0]);g=max(.3,30-M['board_top_z_candidate_mm']-a['h'])
  if gel_mm is None:
   to_node(z,pcb,m,.0007);to_node(z,vc[0],m,g*1e-3/cfg['kpad']+.0001+.001/cfg['kvcz'])
  else:
   # Uniform 1mm target requires stepped thermally bonded metal extension for low parts.
   # Area-weighted fine contacts prevent small packages vanishing/puffing up with grid pitch.
   ar=area_weights(cx,cy,w,d);actual_gel=min(g,gel_mm);cu=max(0,g-actual_gel)
   r=(actual_gel*1e-3/gel_k+cu*1e-3/390+.000075+.001/cfg['kvcz'])
   to_node_area(z,pcb,ar,.0007);to_node_area(z,vc[0],ar,r)
   gelstack.append(dict(ref=ref,actual_direct_gap_mm=g,gel_mm=actual_gel,nominal_metal_extension_mm=cu,contact_area_mm2=w*d,areal_R=r,power_W=W))
  n.heat([z],W);parts[ref]=z
 for ref in ('U21','U22','U23','U24'):component(ref,1.5)
 component('U26',4)
 for ref in ('QP1','QP2','QP3','QP4','QP5','QP6'):component(ref,1.0)
 # Remaining 3 W I/O plus 12 W conversion overhead plus line loss approximated at measured layout groups.
 # Controller U9 is a gate driver, not the whole 12 W converter. Allocate
 # candidate loss by component class (not measured): 5.1 W VRM loss, 6.9 W other stages.
 for ref,w in [('U9',.2),('L5',1.8),('QB1',1.4),('QB2',1.4),('RS1',.5),('QPS1',.8),('QPS2',.8)]:component(ref,w)
 for ref in ('LP1','LP2','LP3','LP4','LP5','LP6'):component(ref,5.1/6)
 heat_map(pcb,box(17,49,30,12),3.0)
 # The A26 series loss includes wire/contact/input protection; split candidate dissipation
 # 0.4 W per host eFuse (max 45mohm x approaching 3 A), 1 W per host interface,
 # remaining distributed along front wiring and carrier input, not concentrated on a tiny IC.
 for ref in ('U27','U28','U56'):component(ref,.4*loss_scale)
 for ref in ('J5','J6','J9'):
  f=F[ref];heat_map(pcb,box(f['x'],f['y'],f['w'],f['d']),1.0*loss_scale)
 remaining=wire_loss-4.2*loss_scale;assert remaining>=0
 heat_map(pcb,box(0,-48,74,7),remaining*.6)
 for s in car:heat_map(s,box(-20,-44,10,12),remaining*.4/3)
 # All other front populated solid components (no connector/CPU/mechanical openings) provide
 # tentative passive PCB-to-VC thermal links via package effective vertical conductivity.
 # Not a CAD-approved spreader; passive contacts are a sensitivity, not measured paths.
 passive=[]
 if gel_mm is not None:
  for a in M['components']:
   ref=a['ref'];h=a['h'];w=a['w'];d=a['d']
   if a['side']!='F' or ref=='U1' or ref in parts or ref.startswith(('J','H','TP','MH')) or h<=0 or w<=0 or d<=0:continue
   g=30-M['board_top_z_candidate_mm']-h
   if g<=0:continue
   gm=min(g,gel_mm);cu=max(0,g-gm);ar=area_weights(a['x'],a['y'],w,d)
   r=h*1e-3/1.5+gm*1e-3/gel_k+cu*1e-3/390+.00015+.001/cfg['kvcz']
   join_area(pcb,vc[0],ar,r);passive.append(dict(ref=ref,actual_direct_gap_mm=g,gel_mm=gm,nominal_metal_extension_mm=cu,contact_area_mm2=w*d))
 # Optional additional electrically insulated contact to available PCB around 12V protectors.
 pcb_patch_area=0.;pcb_patch_masks=[]
 if pcb_patch:
  # Excludes component envelopes plus 0.5mm margin (connector wider); not actual PCB soldermask or HV keepout qualification.
  vacant=hostmask.copy()
  for a in M['components']:
   if a['side']=='F':
    margin=1.5 if a['ref'].startswith('J') else .5
    vacant &= ~box(a['x'],a['y'],a['w']+2*margin,a['d']+2*margin)
  mask=np.zeros(X.shape,dtype=bool)
  for ref in ('U27','U28','U56'):
   a=F[ref];m=box(a['x'],a['y'],18,14)&vacant&vc_mask&(~mask)
   mask|=m;pcb_patch_masks.append({'ref':ref,'nominal_unoccupied_cell_area_mm2':float(m.sum()*dx*dx)})
  pcb_patch_area=float(mask.sum()*dx*dx)
  join(pcb,vc[0],mask,.001/gel_k+.00012+.000075+.001/cfg['kvcz']+3.9e-3/390)
 if pcb_copper_contact is not None:
  assert pcb_copper_contact.shape==X.shape and np.all((pcb_copper_contact>=0)&(pcb_copper_contact<=1))
  join_area(pcb,vc[0],pcb_copper_contact*A,.001/gel_k+.00012+.000075+.001/cfg['kvcz']+3.9e-3/390)
 # Gap between bare PCB and VC: enclosed air conduction + radiation as an effective h=10 W/m²K.
 join(pcb,vc[0],hostmask,0.10)
 # Battery pack 8 candidate cells; No charge, small passive pack heat only.
 battery=[]
 for q in G['battery']:
  cx,cy=q['center'];w,d=q['size'];m=box(cx,cy,w,d);b=int(n.nodes(1)[0]);battery.append(b);to_node(b,pcb,m,cfg['bat_top_r']);to_node(b,bot,m,cfg['bat_bottom_r']);n.heat([b],.25/8)
 # No omitted sources: compute conservation and all node extrema.
 T,flux,total,balance,res,nnz=n.solve()
 def vals(arr):return T[arr[arr>=0]]
 def stat(a):a=np.asarray(a);return {'min_C':float(a.min()),'mean_C':float(a.mean()),'max_C':float(a.max())}
 ds=[[{'whole':stat(vals(s)),'controller':stat(T[controllers[i][j]])} for j,s in enumerate(row)] for i,row in enumerate(drives)]
 q=dict(profile=profile,grid_mm=dx,ambient_C=amb,lid_C=10.,CPU_W=cpu,SSD_W_each=ssd,inputs=cfg,cpu_gap_mm=cpu_gap,assumed_cpu_gap_pad_r_areal=cpu_r,layer_power_loss_W=layer_loss,host_wire_and_protection_heat_W=wire_loss,assumed_conversion_loss_W=12.,total_heat_W=total,lid_heat_W=flux.get('lid10',0),room_heat_W=flux.get('room',0),energy_balance_W=balance,linear_residual_W=res,nodes=n.n,matrix_nnz=nnz,cpu_case_C=float(T[cpu_node]),cpu_estimated_junction_C=float(T[cpu_node]+.25*cpu),chip_package_C={k:float(T[j]) for k,j in parts.items()},vc=[stat(vals(a)) for a in vc],ssd=ds,carrier=[stat(vals(a)) for a in car],mainboard=stat(vals(pcb)),battery=stat(T[battery]),battery_cells_C=T[battery].tolist(),shell_C=T[sz].tolist(),bridge_C=[T[a].tolist() for a in bridge],pcm_seam_mm2=seam_area*1e6,vc_area_grid_mm2=float(vc_mask.sum()*dx**2),model_not_qualified=True)
 if unified_frame_fractions is not None:q.update(unified_frame_actual_grid_areas_mm2=[float((f*vc_mask*(f>.05)).sum()*dx**2) for f in unified_frame_fractions],unified_frame_temperatures_C=[stat(vals(f)) for f in frame_nodes],unified_frame_pcm_areal_R_m2K_W=cfg['pcm'])
 if gel_mm is not None:q.update(gel_target_mm=gel_mm,gel_k_W_mK=gel_k,active_contact_geometry=gelstack,passive_contact_geometry=passive,extra_wire_loss_W=extra_wire_loss_W)
 if pcb_spread is not None:q.update(copper_spread_sheet_max_W_K=float(pcb_spread.max()),copper_spread_assumption='35um per actual new filled zone; homogenized added sheet conductance, upper bound ignoring existing overlap and vertical resistance')
 if pcb_copper_contact is not None:q.update(copper_contact_candidate_area_mm2=float(pcb_copper_contact.sum()*dx**2),copper_contact_qualified=False)
 if pcb_patch:q.update(pcb_patch_nominal_area_mm2=pcb_patch_area,pcb_patch_regions=pcb_patch_masks)
 arrays={}
 def arr(s):out=np.full(s.shape,np.nan);out[s>=0]=T[s[s>=0]];return out
 for i,s in enumerate(vc):arrays[f'VC{i+1}']=arr(s)
 arrays['主板']=arr(pcb)
 for i,s in enumerate(frame_nodes):arrays[f'铜框{i+1}']=arr(s)
 for i,row in enumerate(drives):
  z=np.full(X.shape,np.nan)
  for s in row:z[s>=0]=T[s[s>=0]]
  arrays[f'SSD层{i+1}']=z
 return q,arrays

def main():
 a=argparse.ArgumentParser();a.add_argument('--output',default=str(H/'sm128-10C-results.json'));a.add_argument('--maps',default=str(H/'sm128-10C-maps.npz'));args=a.parse_args();results=[];maps=None
 for dx,prof,cpu,override in [(2,'nominal_cold_pcm',54,None),(1,'nominal_cold_pcm',54,None),(2,'nominal_cold_pcm',28,None),(2,'activated_pcm',54,None),(2,'weak_contacts',54,None),(2,'strong_contacts',54,None),(2,'nominal_cold_pcm',54,390),(2,'activated_pcm',54,390)]:
  q,a=run(dx,prof,cpu,pad_override=override);q['cpu_gap_fill_assumed_k_W_mK']=override if override is not None else PROFILES[prof]['kpad'];results.append(q);print(dx,prof,cpu,'heat',q['total_heat_W'],'lid',q['lid_heat_W'],'CPU',q['cpu_case_C'],'SSD',[max(x['controller']['max_C'] for x in l) for l in q['ssd']],'battery',q['battery']['max_C'],flush=True)
  if dx==1:maps=a
 Path(args.output).write_text(json.dumps({'baseline':'7349392d3d7e731a17f5cec6c48876f76dddadfe','profiles':results},indent=2)+'\n');np.savez_compressed(args.maps,**maps)
if __name__=='__main__':main()
