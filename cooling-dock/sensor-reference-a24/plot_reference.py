"""Readable reference wiring sheet from actual native-audit contract; not a physical PCB."""
import json,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent
j=json.loads((R/'native-audit.json').read_text());c=j['reference_only_contract']
I=Image.new('RGB',(1600,1080),'#f4f6fa');d=ImageDraw.Draw(I)
font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
d.text((40,24),'A24 | Existing sensor ports and remote reference circuits',font=font(35),fill='#172638')
d.text((40,74),'ACTUAL native A23 connector nets on blue • REFERENCE only remote circuitry on white',font=font(22),fill='#516579')
d.text((40,112),'No additional board or sensor constructed. No connection, powered bus, heater or control output.',font=font(20),fill='#ad4a24')
colors=['#ce514b','#3e7bc0','#278968','#626a77']
labels=['3V3','SCL','SDA','GND']
def card(ref,left,top,w=745,h=270):
 a=c[ref];air=a['bus'].startswith('AIR')
 d.rounded_rectangle((left,top,left+w,top+h),radius=12,fill='white',outline='#a4b7c8',width=2)
 d.rounded_rectangle((left+15,top+15,left+244,top+h-15),radius=9,fill='#d9e8f5',outline='#8aa8c4')
 d.text((left+30,top+25),ref+' | '+a['bus'],font=font(22),fill='#1e3a56')
 d.text((left+28,top+57),a['role'],font=font(17),fill='#315068')
 d.text((left+302,top+25),a['mpn']+'  ·  '+hex(a['address7']),font=font(22),fill='#223540')
 for i,(k,l,co) in enumerate(zip(('1','2','3','4'),labels,colors)):
  y=top+98+i*30
  d.text((left+40,y-10),k+'  '+l,font=font(18),fill=co)
  d.line((left+132,y,left+293,y),fill=co,width=3)
  d.text((left+303,y-10),a['connector_to_sensor_pins'][k],font=font(18),fill=co)
 # Bypass symbol across VDD/GND on side, not physically routed.
 x=left+w-115;y=top+112
 d.line((left+w-155,y,x,y),fill=colors[0],width=3)
 d.text((x-83,y-22),'VDD / V+',font=font(15),fill=colors[0])
 d.line((x,y,x,y+30),fill=colors[0],width=3)
 d.line((x-20,y+30,x+20,y+30),fill='#445363',width=3)
 d.line((x-20,y+43,x+20,y+43),fill='#445363',width=3)
 d.line((x,y+43,x,y+72),fill=colors[3],width=3)
 d.line((x,y+72,left+w-155,y+72),fill=colors[3],width=3)
 d.text((x-83,y+50),'GND',font=font(15),fill=colors[3])
 d.text((x-65,y+85),'100 nF local',font=font(16),fill='#445363')
 if air:
  text='No heater; no copper below die except pads.'
 else:text='ADD0 pin 4 → '+a['ADD0_pin4_strap']+'   |   ALERT pin 3 NC'
 d.text((left+300,top+h-37),text,font=font(17),fill='#243447')
card('J107',35,160);card('J108',820,160)
card('J109',35,450);card('J110',820,450)
card('J111',35,740)
d.rounded_rectangle((820,740,1565,1010),radius=12,fill='#fff3e5',outline='#d7a068',width=2)
d.text((850,770),'Reference boundaries',font=font(25),fill='#76411f')
for i,line in enumerate(['Existing central 4.7 kΩ pull-up pair per bus.','AIR1 and AIR2 independently retain address 0x44.','TMP117 uses three ADD0 straps on a shared bus.','No additional remote pull-ups assumed.','No hot-plug, temperature calibration or interlock proof.','Diagnostic code accepts no hardware or actuator control.']):
 d.text((850,817+i*28),line,font=font(18),fill='#6b4a32')
I.save(R/'sensor-reference.png')
