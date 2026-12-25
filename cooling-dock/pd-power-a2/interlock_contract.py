#!/usr/bin/env python3
"""Pure Boolean concept audit; explicitly not implementation or firmware release."""
import itertools,json,pathlib
inputs=['source_allowed','pp_en_buffered','hv_request','hv_off_safe','bq_output_ready','spr_off_verified']
rows=[]
for bits in itertools.product([False,True],repeat=len(inputs)):
 a,p,h,off,bq,spr_off=bits
 spr=a and not h and off
 hv=a and p and h and bq and spr_off
 assert not (spr and hv)
 if not a: assert not spr and not hv
 rows.append(dict(zip(inputs,bits))|{'spr_enable':spr,'hv_enable':hv})
R=pathlib.Path(__file__).resolve().parent
(R/'interlock-contract.json').write_text(json.dumps({'status':'Boolean design proposal only; central/aux schematic not yet updated', 'cases':len(rows),'simultaneous_enable_cases':0,'truth_table':rows},indent=2)+'\n')
