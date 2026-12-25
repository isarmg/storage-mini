#!/usr/bin/env python3
"""Original verifier for two private user-authorized TI GUI exports.
No licensed binary, JSON or VIF content is distributed by this repository.
Run with directory holding the six private DO-NOT-FLASH research artifacts.
"""
import pathlib,sys,json,hashlib,xml.etree.ElementTree as E
P=pathlib.Path(sys.argv[1]);R=pathlib.Path(__file__).resolve().parent
def file(n):return P/n
def meta(f):return {'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def read_profile(prefix,low):
 j=file(prefix+'-NOT-QUALIFIED-TI-GUI.json');b=file(prefix+'-DO-NOT-FLASH.bin');v=file(prefix+'-NOT-CERTIFIED-VIF.xml')
 m=json.load(open(j));q=m['questionnaire'];assert q['device']=='TPS26750A' and q['toolBuildVersion']=='2.0.2'
 regs={a['register']:int.from_bytes(bytes(a['data']),'little') for a in m['configuration']['data']['selected_ace']}
 bit=lambda r,o,w:(regs[r]>>o)&((1<<w)-1)
 f={'VCONN_0x27_bit0':bit(0x27,0,1),'PP1_0x27_10_8':bit(0x27,8,3),'PP3_0x27_18_16':bit(0x27,16,3),'EPR_src':bit(0x27,45,1),'EPR_snk':bit(0x27,46,1),
 'TypeC_role_0x28_1_0':bit(0x28,0,2),'USB_comm_capable_0x28_bit11':bit(0x28,11,1),'TypeC_current_0x29_1_0':bit(0x29,0,2),'PR_swap_0x29_7_4':bit(0x29,4,4),'DR_swap_0x29_15_12':bit(0x29,12,4),
 'SPR_src_count_0x32_2_0':bit(0x32,0,3),'EPR_src_count_0x32_5_3':bit(0x32,3,3),'PDO1_path_0x32_9_8':bit(0x32,8,2),'PDO1_current_A':bit(0x32,24,10)*.01,'PDO1_voltage_V':bit(0x32,34,10)*.05,
 'SPR_snk_count':bit(0x33,0,3),'EPR_snk_count':bit(0x33,3,3),'Source_PDP_W_0x77':bit(0x77,104,7),'Source_EPR_PDP_W_0x77':bit(0x77,112,8),'Source_Max_PDP_W_0x78':bit(0x78,16,8),'Source_Max_PDP_0p5W_units_0x78':bit(0x78,41,9)}
 fixed={'VCONN_0x27_bit0':1,'PP1_0x27_10_8':0,'PP3_0x27_18_16':1,'EPR_snk':0,'TypeC_role_0x28_1_0':1,'USB_comm_capable_0x28_bit11':0,'PR_swap_0x29_7_4':0,'DR_swap_0x29_15_12':0,'PDO1_path_0x32_9_8':2,'PDO1_voltage_V':5.,'SPR_snk_count':0,'EPR_snk_count':0}
 assert all(f[k]==x for k,x in fixed.items()),f
 variable={'EPR_src':0 if low else 1,'TypeC_current_0x29_1_0':0 if low else 2,'SPR_src_count_0x32_2_0':1 if low else 5,'EPR_src_count_0x32_5_3':0 if low else 4,'PDO1_current_A':1. if low else 3.,'Source_PDP_W_0x77':5 if low else 100,'Source_EPR_PDP_W_0x77':0 if low else 240,'Source_Max_PDP_W_0x78':5 if low else 240,'Source_Max_PDP_0p5W_units_0x78':10 if low else 0}
 assert all(f[k]==x for k,x in variable.items()),f
 root=E.parse(v).getroot();D={}
 for e in root.iter():
  k=e.tag.split('}')[-1];D.setdefault(k,[]).append(e.attrib.get('value',e.text))
 expected={'PD_Port_Type':['3'],'Type_C_State_Machine':['0'],'Type_C_Sources_VCONN':['true'],'PD_Power_As_Source':['5000' if low else '240000'],'EPR_Supported_As_Src':['false' if low else 'true'],'EPR_Supported_As_Snk':['false'],'Num_Src_PDOs':['1' if low else '5'],'Num_Snk_PDOs':['0'],'PD_Power_As_Sink':['0']}
 for k,x in expected.items(): assert D[k]==x,(k,D[k],x)
 for k in ('Accepts_PR_Swap_As_Src','Accepts_PR_Swap_As_Snk','Requests_PR_Swap_As_Src','Requests_PR_Swap_As_Snk','DR_Swap_To_DFP_Supported','DR_Swap_To_UFP_Supported'):assert D[k]==['false']
 assert D['USB_VID_SOP']==['1105'] and D['PID_SOP']==['0']
 vv=[int(x)*.05 for x in D['Src_PDO_Voltage']];ii=[int(x)*.01 for x in D['Src_PDO_Max_Current']]
 assert vv==([5.] if low else [5.,9.,15.,20.,28.,36.,48.])
 assert ii==([1.] if low else [3.,3.,3.,5.,5.,5.,5.])
 return {'private_artifacts':{'JSON':meta(j),'FullFlash_BIN_not_parsed_not_executed':meta(b),'VIF':meta(v)},'decoded_register_fields':f,'VIF_verified_role':'Provider Only / SRC','VIF_VCONN':True,'VIF_max_W':float(D['PD_Power_As_Source'][0])/1000,'VIF_fixed_PDOs_V_A':list(zip(vv,ii)),'VIF_SPR_AVS_present':not low,'VIF_EPR_AVS_present':not low,'VIF_vendor_placeholder':'TI 0x0451 / PID 0: not our certification','questionnaire_answers_still_default_not_release':True,'hardware_flash_or_power_on':False}
r={'tool_version':'2.0.2','device':'TPS26750A','base_firmware_screen':'TPS2X7XXXA_FB09.17.03_RC2.bin','profiles':{'full_capability_240W_research':read_profile('PP3-source-only-240W',False),'low_5V_1A_research':read_profile('PP3-source-only-5V-1A',True)},'screen_only_power_budget_W':{'PD240_compressor196p8_other55_90pct':240/.9+196.8+55,'PD5_compressor196p8_other55_90pct':5/.9+196.8+55,'compressor360_other55':360+55,'PSU_unqualified_airflow_limit':400},'converter_to_port_drop_budget_mOhm_at_3A':50,'converter_to_port_drop_budget_mOhm_at_1A':150,'actual_GUI_verify_button_invoked_no_hardware':True,'GUI_export_success_seen':True,'license':'User explicitly accepted both tool and separate firmware license; private originals only. No TI code or configuration exports redistributed.','release':False}
(R/'verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
