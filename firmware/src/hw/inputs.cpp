// Buttons: active low on internal pull-ups. Trigger: external 1 kΩ pull-up; NO reads low when
// pressed, NC reads high when pressed (saved setting).
#include <Arduino.h>

#include "../pins.h"
#include "hw.h"

namespace inputs {
namespace {
constexpr int kPin[] = {pins::kTrigger, pins::kShield, pins::kReload, pins::kMode, pins::kLaserButton};
constexpr int kCount = int(Button::Count);
bool triggerNc = false;
bool stable[kCount], last[kCount];
uint32_t changedAt[kCount];
}  // namespace

bool held(Button b) {
  bool low = digitalRead(kPin[int(b)]) == LOW;
  return (b == Button::Trigger && triggerNc) ? !low : low;
}

void begin(bool nc) {
  triggerNc = nc;
  pinMode(pins::kTrigger, INPUT);
  for (int i = 1; i < kCount; ++i) pinMode(kPin[i], INPUT_PULLUP);
  for (int i = 0; i < kCount; ++i) stable[i] = last[i] = held(Button(i));
}

bool poll(uint32_t now, Button* b, bool* down) {
  for (int i = 0; i < kCount; ++i) {
    bool v = held(Button(i));
    if (v != last[i]) last[i] = v, changedAt[i] = now;
    if (v != stable[i] && now - changedAt[i] >= cfg::kDebounceMs) {
      stable[i] = v;
      *b = Button(i), *down = v;
      return true;
    }
  }
  return false;
}

}  // namespace inputs
