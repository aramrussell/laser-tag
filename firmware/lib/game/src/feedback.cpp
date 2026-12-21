#include "feedback.h"

using namespace cfg;

namespace feedback {

uint8_t barLit(int32_t value, int32_t max) {
  if (value <= 0) return 0;
  if (value >= max) return kBarLeds;
  return uint8_t((value * kBarLeds + max - 1) / max);
}

static void fill(Rgb* out, uint8_t first, uint8_t n, Rgb c) {
  for (uint8_t i = 0; i < n; ++i) out[first + i] = c;
}

static void bar(Rgb* out, uint8_t first, int32_t value, int32_t max, Rgb c, bool flashOff) {
  bool low = value * 100 <= max * kLowPercent;
  fill(out, first, (low && flashOff) ? 0 : barLit(value, max), c);
}

void render(const Game& g, uint32_t now, Rgb out[kLedCount]) {
  constexpr uint8_t B = kBrightness;
  static constexpr Rgb kTeam[kTeams] = {{B, 0, 0}, {0, B, 0}, {0, 0, B}};
  bool flashOff = (now / (kFlashPeriodMs / 2)) & 1;
  fill(out, 0, kLedCount, {0, 0, 0});
  if (!(g.out() && flashOff)) {
    bar(out, kHealthFirst, g.health(), kMaxHealth, {B, 0, 0}, flashOff);
    bar(out, kShieldFirst, g.shield(), kMaxShield, {0, 0, B}, flashOff);
    bar(out, kAmmoFirst, g.ammo(), kMagazine, {0, B, 0}, flashOff);
    fill(out, kTeamFirst, kTeamLeds, kTeam[g.team()]);
  }
  if (g.lastShotMs() && now - g.lastShotMs() < kMuzzleFlashMs) fill(out, kMuzzleFirst, kMuzzleLeds, {B, 0, 0});
}

Sound soundFor(Ev e) {
  switch (e) {
    case Ev::Shot: return Sound::Shot;
    case Ev::Dry: return Sound::Dry;
    case Ev::Hit: return Sound::Hit;
    case Ev::Out: return Sound::Out;
    case Ev::Return: return Sound::Return;
    case Ev::Team: return Sound::Team;
    case Ev::Weapon: return Sound::Weapon;
    case Ev::ReloadStart: return Sound::Reload;
    case Ev::ReloadDone: return Sound::ReloadDone;
    case Ev::ShieldUp: return Sound::Shield;
    case Ev::ShieldEmpty: return Sound::ShieldEmpty;
    case Ev::LowBattery: return Sound::LowBattery;
    default: return Sound::None;
  }
}

const char* soundName(Sound s) {
  static const char* const names[] = {"", "shot", "dry", "hit", "out", "return", "team", "weapon",
                                      "reload", "reload_done", "shield", "shield_empty", "low_battery"};
  return names[int(s)];
}

}  // namespace feedback
