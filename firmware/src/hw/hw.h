// Thin hardware interfaces. Game rules never see these; main.cpp wires them to the Game.
// ESP32 implementations live in the matching .cpp files. Untested on hardware until boards arrive.
#pragma once
#include <stdint.h>

#include "feedback.h"
#include "frame.h"
#include "game.h"

namespace ir {
void begin();
void send(const Shot& s, cfg::Emitter e);  // non-blocking
// Polls every receiver. Returns true and fills *s for a valid frame; counts bad ones in *bad.
bool receive(Shot* s, uint32_t* bad);
}  // namespace ir

namespace inputs {
void begin(bool triggerNc);
bool held(Button b);                        // raw level, for power-on combinations
// Debounced edges. Returns true once per change.
bool poll(uint32_t now, Button* b, bool* down);
}  // namespace inputs

namespace lights {
void begin();
void show(const Rgb* leds);  // cfg::kLedCount colors
}  // namespace lights

namespace sound {
void begin();
void play(feedback::Sound s);  // queued, non-blocking
}  // namespace sound

namespace laser {
void begin();  // drives the pin low first thing
void set(bool on);
}  // namespace laser

namespace battery {
void begin();
uint32_t packMv();
}  // namespace battery
