#include "button_logic.h"
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
static unsigned checks, events;
static button_report sample(button_state *s,uint32_t t,int pins,bool p,bool d,bool w){
 button_report r=button_step(s,t,(pins&1)==0,(pins&2)==0,p,d,w);
 assert(!r.host_contact_enable&&!r.compressor_enable);checks++;if(r.event!=BTN_NONE)events++;return r;
}
static unsigned run(button_state *s,uint32_t *t,unsigned n,int raw,button_event expected){
 unsigned seen=0;for(unsigned j=0;j<n;j++){button_report r=sample(s,++*t,raw,true,true,true);
 if(r.event!=BTN_NONE){assert(r.event==expected);seen++;}}
 return seen;
}
int main(void){
 button_state s;uint32_t t=0;button_init(&s,t);
 assert(run(&s,&t,100,1,BTN_NONE)==0); /* held during boot ignored */
 assert(run(&s,&t,26,0,BTN_NONE)==0);
 for(int j=0;j<20;j++)assert(run(&s,&t,1,j&1,BTN_NONE)==0); /* bounce */
 assert(run(&s,&t,26,1,BTN_HOST_INTENT)==1);assert(run(&s,&t,200,1,BTN_NONE)==0);
 assert(run(&s,&t,26,0,BTN_NONE)==0);
 assert(run(&s,&t,26,3,BTN_BOTH_REJECTED)==1);assert(run(&s,&t,50,2,BTN_NONE)==0);
 assert(run(&s,&t,26,0,BTN_NONE)==0);assert(run(&s,&t,26,2,BTN_DOCK_INTENT_LOCKED)==1);
 assert(run(&s,&t,26,0,BTN_NONE)==0);
 while(t<180005){assert(sample(&s,++t,0,true,true,true).event==BTN_NONE);}
 assert(run(&s,&t,26,2,BTN_DOCK_INTENT_ELIGIBLE)==1);
 assert(sample(&s,++t,2,true,false,true).event==BTN_NONE); /* dry fault cancels/rearms */
 assert(run(&s,&t,100,2,BTN_NONE)==0);assert(run(&s,&t,26,0,BTN_NONE)==0);
 assert(run(&s,&t,26,2,BTN_DOCK_INTENT_LOCKED)==1);
 t+=50;assert(sample(&s,t,1,true,true,true).event==BTN_NONE); /* stale sampling fails low */
 assert(run(&s,&t,50,1,BTN_NONE)==0);assert(run(&s,&t,26,0,BTN_NONE)==0);
 assert(run(&s,&t,26,1,BTN_HOST_INTENT)==1);
 /* wrap safe and all combinations of unknown fault flags return both outputs false */
 t=UINT32_MAX-12;button_init(&s,t);assert(run(&s,&t,26,0,BTN_NONE)==0);assert(run(&s,&t,26,1,BTN_HOST_INTENT)==1);
 for(int f=0;f<8;f++)for(int raw=0;raw<4;raw++)for(int j=0;j<32;j++)sample(&s,++t,raw,(f&1)!=0,(f&2)!=0,(f&4)!=0);
 printf("{\"samples_checked\":%u,\"diagnostic_events\":%u,\"actuator_outputs_never_enabled\":true,\"hardware_tested\":false}\n",checks,events);
}
