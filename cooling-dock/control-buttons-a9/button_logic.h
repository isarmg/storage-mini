#ifndef DOCK_BUTTON_LOGIC_H
#define DOCK_BUTTON_LOGIC_H
#include <stdbool.h>
#include <stdint.h>
/* Diagnostic-only event stream; never an actuator permission. Inputs are logical sample values. */
typedef enum { BTN_NONE, BTN_HOST_INTENT, BTN_DOCK_INTENT_LOCKED, BTN_DOCK_INTENT_ELIGIBLE, BTN_BOTH_REJECTED } button_event;
typedef struct {
  bool initialized, armed;
  uint8_t candidate, stable;
  uint32_t last_sample, candidate_since, inhibit_since;
} button_state;
typedef struct {
  button_event event;
  bool host_contact_enable;
  bool compressor_enable;
} button_report;
void button_init(button_state *s, uint32_t ms);
button_report button_step(button_state *s, uint32_t ms, bool pa0_high, bool pa1_high,
                          bool power_ok, bool dry_ok, bool watchdog_ok);
#endif
