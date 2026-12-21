// Every tunable value in one place (plan §2, §5). Pure C++: no Arduino headers.
#pragma once
#include <stdint.h>

namespace cfg {

// Health, shield and regen are kept in milli-points so continuous rates stay integer.
constexpr int32_t kMilli = 1000;

// --- Player (plan §2) ---
constexpr int32_t kMaxHealth = 100;
constexpr int32_t kMaxShield = 100;
constexpr int32_t kMagazine = 100;
constexpr int32_t kLowPercent = 20;             // bars flash at or below this
constexpr uint32_t kReloadMs = 3000;
constexpr int32_t kRegenPerSec = 2;
constexpr uint32_t kRegenDelayMs = 5000;        // after the last hit
constexpr int32_t kShieldDrainPerSec = 5;       // while active, continuous
constexpr int32_t kShieldRechargePerSec = 5;
constexpr uint32_t kShieldRechargeDelayMs = 3000;  // after release
constexpr uint32_t kReturnDelayMs = 10000;      // out → return chord allowed
constexpr uint32_t kDuplicateHitMs = 100;       // same frame on two receivers = one hit
constexpr uint8_t kTeams = 3;                   // 0 red, 1 green, 2 blue; code 3 invalid

// --- Weapons (plan §2). Ammo per shot = damage / 5. ---
enum WeaponId : uint8_t { kAssaultRifle = 0, kMarksman = 1, kBlaster = 2, kSniper = 3, kWeaponCount };
enum Emitter : uint8_t { kBeam = 0, kPrecision = 1 };

struct Weapon {
  const char* name;
  uint8_t damage;
  uint16_t shotIntervalMs;  // 1000 / shots per second
  uint8_t ammoPerShot;
  bool automatic;           // fire while held, else one shot per press
  Emitter emitter;
};

constexpr Weapon kWeapons[kWeaponCount] = {
    {"assault", 10, 200, 2, true, kBeam},
    {"marksman", 35, 2000, 7, false, kPrecision},
    {"blaster", 25, 500, 5, false, kBeam},      // V2: own LED array; beam until then
    {"sniper", 50, 5000, 10, false, kPrecision},  // V2
};
// Mode cycles through these. Grow the list as emitters are fitted.
constexpr WeaponId kFitted[] = {kAssaultRifle, kMarksman};
constexpr uint8_t kFittedCount = sizeof(kFitted) / sizeof(kFitted[0]);

// --- Battery (plan §5): Mini560 needs >= 7 V in ---
constexpr uint32_t kLowBatteryMv = 7000;
constexpr uint32_t kLowBatteryHoldMs = 2000;    // must stay low this long (ignores sag on a flash)
constexpr uint32_t kNoBatteryBelowMv = 4000;    // USB-powered bench rig: ADC reads ~0, ignore
constexpr uint32_t kSenseRatioNum = 133, kSenseRatioDen = 33;  // 100k/33k divider

// --- IR timing (Sony SIRC-style pulse width, MSB first, 12 bits) ---
constexpr uint32_t kCarrierHz = 56000;
constexpr float kCarrierDuty = 0.5f;            // fraction (core 3+ API), about 9 µs on
constexpr uint16_t kHeaderMarkUs = 2400, kOneMarkUs = 1200, kZeroMarkUs = 600, kSpaceUs = 600;
constexpr uint8_t kTolerancePercent = 30;       // TSOP stretches/shrinks marks

// --- LEDs (plan §5): 28 on one chain. Offsets follow the chain from DIN. ---
constexpr uint8_t kBarLeds = 5;
constexpr uint8_t kHealthFirst = 0, kShieldFirst = 5, kAmmoFirst = 10;
constexpr uint8_t kTeamFirst = 15, kTeamLeds = 8;
constexpr uint8_t kMuzzleFirst = 23, kMuzzleLeds = 5;
constexpr uint8_t kLedCount = 28;
constexpr uint8_t kBrightness = 64;             // 0–255 per channel; tune at the strip test
constexpr uint32_t kFlashPeriodMs = 500;
constexpr uint32_t kMuzzleFlashMs = 60;

// --- Inputs ---
constexpr uint32_t kDebounceMs = 20;

}  // namespace cfg
