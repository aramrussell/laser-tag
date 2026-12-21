// What the player sees and hears for a given game state or event. Pure, so the light bars and
// sound choice are testable and reported in test mode exactly as the hardware shows them.
#pragma once
#include <stdint.h>

#include "game.h"

struct Rgb { uint8_t r, g, b; };

namespace feedback {
uint8_t barLit(int32_t value, int32_t max);  // 0..kBarLeds, rounded up (any value > 0 lights one)
// Full 28-LED frame (plan §5 layout). Low bars flash; everything flashes while out.
void render(const Game& g, uint32_t now, Rgb out[cfg::kLedCount]);

enum class Sound : uint8_t { None, Shot, Dry, Hit, Out, Return, Team, Weapon, Reload, ReloadDone, Shield, ShieldEmpty, LowBattery };
Sound soundFor(Ev e);
const char* soundName(Sound s);
}  // namespace feedback
