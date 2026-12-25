#include "button_logic.h"
enum { DEBOUNCE_MS=25, MAX_SAMPLE_GAP_MS=5, LOCKOUT_MS=180000 };
void button_init(button_state *s,uint32_t ms){
  *s=(button_state){.initialized=false,.armed=false,.candidate=0xff,.stable=0xff,
    .last_sample=ms,.candidate_since=ms,.inhibit_since=ms};
}
button_report button_step(button_state *s,uint32_t ms,bool pa0_high,bool pa1_high,
                          bool power_ok,bool dry_ok,bool watchdog_ok){
  /* No host/OEM pin binding exists. These values deliberately stay false regardless of inputs. */
  button_report out={BTN_NONE,false,false};
  uint8_t raw=(uint8_t)((pa0_high?0:1)|(pa1_high?0:2));
  if(!power_ok||!dry_ok||!watchdog_ok || (s->initialized&&(uint32_t)(ms-s->last_sample)>MAX_SAMPLE_GAP_MS)){
    button_init(s,ms);return out;
  }
  if(!s->initialized){s->initialized=true;s->candidate=raw;s->candidate_since=ms;s->last_sample=ms;return out;}
  s->last_sample=ms;
  if(raw!=s->candidate){s->candidate=raw;s->candidate_since=ms;return out;}
  if((uint32_t)(ms-s->candidate_since)<DEBOUNCE_MS || s->stable==raw)return out;
  s->stable=raw;
  if(raw==0){s->armed=true;return out;}
  if(!s->armed)return out;
  s->armed=false;  /* One event until both switches have been stably released. */
  if(raw==3){out.event=BTN_BOTH_REJECTED;return out;}
  if(raw==1){out.event=BTN_HOST_INTENT;return out;}
  if(raw==2){out.event=(uint32_t)(ms-s->inhibit_since)<LOCKOUT_MS?BTN_DOCK_INTENT_LOCKED:BTN_DOCK_INTENT_ELIGIBLE;return out;}
  return out;
}
