// Native game-logic tests: pio test -e native. Includes the review-gate fault cases (plan §9).
#include <string.h>
#include <unity.h>

#include "feedback.h"
#include "frame.h"
#include "game.h"
#include "testmode.h"

using namespace cfg;

struct Log : EventSink {
  Ev evs[64];
  int n = 0;
  void onEvent(const Event& e, const Game&) override { if (n < 64) evs[n++] = e.type; }
  int count(Ev t) const { int c = 0; for (int i = 0; i < n; ++i) c += evs[i] == t; return c; }
  bool has(Ev t) const { return count(t) > 0; }
};

static Log log_;
static Game g(&log_);
static uint32_t now;
static const Shot kEnemy{1, 3, kAssaultRifle};

static void press(Button b) { g.button(b, true, now); }
static void release(Button b) { g.button(b, false, now); }
static void tap(Button b) { press(b); release(b); }
static void advance(uint32_t ms, uint32_t step = 10) {
  for (uint32_t t = 0; t < ms; t += step) g.update(now += step);
}
static void join() {  // the return chord
  press(Button::Shield); press(Button::Mode); press(Button::Trigger);
  release(Button::Trigger); release(Button::Mode); release(Button::Shield);
}

void setUp() {
  log_ = Log();
  now = 1000;
  g.begin(now, 2, 0);
  join();
}
void tearDown() {}

// --- Frame ---
void test_frame_roundtrip_all() {
  for (uint8_t t = 0; t < kTeams; ++t)
    for (uint8_t p = 0; p < 8; ++p)
      for (uint8_t w = 0; w < kWeaponCount; ++w) {
        Shot s{t, p, w}, d{};
        frame::Pulse pulses[frame::kPulses];
        uint16_t bits;
        frame::toPulses(frame::encode(s), pulses);
        TEST_ASSERT_TRUE(frame::fromPulses(pulses, frame::kPulses, &bits));
        TEST_ASSERT_TRUE(frame::decode(bits, &d));
        TEST_ASSERT_TRUE(s == d);
      }
}

void test_frame_rejects_every_single_and_double_bit_error() {
  uint16_t good = frame::encode({2, 5, kMarksman});
  Shot d;
  for (int i = 0; i < 12; ++i) {
    TEST_ASSERT_FALSE(frame::decode(good ^ (1 << i), &d));
    for (int j = i + 1; j < 12; ++j) TEST_ASSERT_FALSE(frame::decode(good ^ (1 << i) ^ (1 << j), &d));
  }
}

void test_frame_rejects_team3_unknown_weapon_and_overlong() {
  Shot d;
  uint8_t team3 = 3 << 6, weapon7 = 7;
  TEST_ASSERT_FALSE(frame::decode(uint16_t(team3) << 4 | frame::crc4(team3), &d));
  TEST_ASSERT_FALSE(frame::decode(uint16_t(weapon7) << 4 | frame::crc4(weapon7), &d));
  TEST_ASSERT_FALSE(frame::decode(frame::encode(kEnemy) | 0x1000, &d));
}

void test_pulses_tolerance_and_garbage() {
  frame::Pulse p[frame::kPulses];
  uint16_t bits;
  frame::toPulses(frame::encode(kEnemy), p);
  for (auto& x : p) { x.markUs = x.markUs * 125 / 100; x.spaceUs = x.spaceUs * 80 / 100; }  // within 30%
  TEST_ASSERT_TRUE(frame::fromPulses(p, frame::kPulses, &bits));
  TEST_ASSERT_EQUAL_HEX16(frame::encode(kEnemy), bits);
  p[5].markUs = 900;  // between a 0 and a 1... still a 1 (840–1560)
  p[6].markUs = 800;  // in neither window
  TEST_ASSERT_FALSE(frame::fromPulses(p, frame::kPulses, &bits));
  TEST_ASSERT_FALSE(frame::fromPulses(p, 5, &bits));  // truncated
  frame::toPulses(frame::encode(kEnemy), p);
  p[0].markUs = 1200;  // no header
  TEST_ASSERT_FALSE(frame::fromPulses(p, frame::kPulses, &bits));
}

// --- Start, teams, return ---
void test_power_on_out_then_team_change_on_release() {
  g.begin(now, 2, 0);
  TEST_ASSERT_TRUE(g.out());
  press(Button::Shield); press(Button::Mode);
  TEST_ASSERT_EQUAL(0, g.team());  // not yet: changes on release
  release(Button::Mode);
  TEST_ASSERT_EQUAL(0, g.team());
  release(Button::Shield);
  TEST_ASSERT_EQUAL(1, g.team());
  // All three pressed never changes team (and returns, since boot allows joining at once).
  press(Button::Shield); press(Button::Mode); press(Button::Trigger);
  release(Button::Shield); release(Button::Mode); release(Button::Trigger);
  TEST_ASSERT_EQUAL(1, g.team());
  TEST_ASSERT_FALSE(g.out());
}

void test_held_chord_buttons_dont_act_after_return() {
  g.begin(now, 2, 0);
  press(Button::Shield); press(Button::Mode); press(Button::Trigger);
  TEST_ASSERT_FALSE(g.out());
  int shots = log_.count(Ev::Shot);
  advance(1000);
  TEST_ASSERT_FALSE(g.shieldActive());
  TEST_ASSERT_EQUAL(shots, log_.count(Ev::Shot));
  TEST_ASSERT_EQUAL(kMaxShield, g.shield());
  release(Button::Trigger); release(Button::Shield); release(Button::Mode);
  press(Button::Shield);
  TEST_ASSERT_TRUE(g.shieldActive());
}

// --- Firing, ammo, reload ---
void test_auto_fire_rate_and_ammo() {
  press(Button::Trigger);
  advance(1000 - 10);  // shots at 0, 200, ..., 800 ms
  release(Button::Trigger);
  TEST_ASSERT_EQUAL(5, log_.count(Ev::Shot));
  TEST_ASSERT_EQUAL(kMagazine - 5 * 2, g.ammo());
}

void test_semi_auto_one_shot_per_press() {
  tap(Button::Mode);  // marksman
  TEST_ASSERT_EQUAL(kMarksman, g.weaponId());
  press(Button::Trigger);
  advance(5000);
  TEST_ASSERT_EQUAL(1, log_.count(Ev::Shot));
  release(Button::Trigger);
  tap(Button::Trigger);
  TEST_ASSERT_EQUAL(2, log_.count(Ev::Shot));
  now += 100;
  tap(Button::Trigger);  // inside the 2 s interval
  TEST_ASSERT_EQUAL(2, log_.count(Ev::Shot));
}

void test_empty_mag_dry_fire_and_reload() {
  press(Button::Trigger);
  advance(20000);
  release(Button::Trigger);
  TEST_ASSERT_EQUAL(0, g.ammo());
  TEST_ASSERT_EQUAL(50, log_.count(Ev::Shot));
  now += 300;
  tap(Button::Trigger);
  TEST_ASSERT_TRUE(log_.has(Ev::Dry));
  advance(10000);
  TEST_ASSERT_EQUAL(0, g.ammo());  // no auto-reload
  tap(Button::Reload);
  advance(kReloadMs - 20);
  TEST_ASSERT_TRUE(g.reloading());
  tap(Button::Trigger);
  TEST_ASSERT_EQUAL(50, log_.count(Ev::Shot));  // can't fire while reloading
  advance(20);
  TEST_ASSERT_FALSE(g.reloading());
  TEST_ASSERT_EQUAL(kMagazine, g.ammo());
}

void test_reload_interrupted_by_out() {
  tap(Button::Trigger);
  tap(Button::Reload);
  TEST_ASSERT_TRUE(g.reloading());
  for (int i = 0; i < 10; ++i) g.hit(kEnemy, now += 150);
  TEST_ASSERT_TRUE(g.out());
  TEST_ASSERT_FALSE(g.reloading());
  advance(kReloadMs + 100);
  TEST_ASSERT_FALSE(log_.has(Ev::ReloadDone));
  advance(kReturnDelayMs);
  join();
  TEST_ASSERT_EQUAL(kMagazine, g.ammo());
  TEST_ASSERT_FALSE(g.reloading());
}

// --- Hits, shield, regen ---
void test_own_team_and_out_ignored() {
  g.hit({0, 4, kSniper}, now);
  TEST_ASSERT_EQUAL(kMaxHealth, g.health());
  TEST_ASSERT_TRUE(log_.has(Ev::Ignored));
}

void test_simultaneous_hits() {
  // Two players in the same millisecond: both count.
  g.hit({1, 3, kSniper}, now);
  g.hit({2, 6, kSniper}, now);
  TEST_ASSERT_TRUE(g.out());
  // A third in the same ms after going out is ignored, health stays 0.
  g.hit({1, 4, kSniper}, now);
  TEST_ASSERT_EQUAL(0, g.health());
  TEST_ASSERT_EQUAL(1, log_.count(Ev::Out));
}

void test_one_shot_on_two_receivers_counts_once() {
  g.hit(kEnemy, now);
  g.hit(kEnemy, now + 3);
  TEST_ASSERT_EQUAL(kMaxHealth - 10, g.health());
  TEST_ASSERT_TRUE(log_.has(Ev::Duplicate));
  g.hit(kEnemy, now + 200);  // the next shot from the same gun
  TEST_ASSERT_EQUAL(kMaxHealth - 20, g.health());
}

void test_shield_drains_continuously_and_absorbs() {
  press(Button::Shield);
  advance(1000);
  TEST_ASSERT_EQUAL(kMaxShield - 5, g.shield());
  advance(100);  // 0.5 point: shows 95 (rounded up), not a whole-second step
  TEST_ASSERT_EQUAL(kMaxShield - 5, g.shield());
  g.hit({1, 1, kSniper}, now);
  TEST_ASSERT_EQUAL(kMaxHealth, g.health());
  TEST_ASSERT_EQUAL(45, g.shield());  // 94.5 - 50, rounded up
  press(Button::Trigger);
  TEST_ASSERT_FALSE(log_.has(Ev::Shot));  // no shooting while shielded
}

void test_shield_exactly_zero() {
  press(Button::Shield);
  g.hit({1, 1, kSniper}, now);
  g.hit({2, 1, kSniper}, now);  // exactly 100: shield 0, health untouched
  TEST_ASSERT_EQUAL(0, g.shield());
  TEST_ASSERT_EQUAL(kMaxHealth, g.health());
  TEST_ASSERT_TRUE(log_.has(Ev::ShieldEmpty));
  TEST_ASSERT_FALSE(g.shieldActive());
  g.hit({1, 2, kAssaultRifle}, now);  // shield at 0 protects nothing
  TEST_ASSERT_EQUAL(kMaxHealth - 10, g.health());
  advance(10000);
  TEST_ASSERT_EQUAL(0, g.shield());  // no recharge while still held
  tap(Button::Trigger);
  TEST_ASSERT_TRUE(log_.has(Ev::Shot));  // empty shield doesn't block firing
}

void test_shield_overflow_reaches_health() {
  press(Button::Shield);
  advance(19000);  // 100 - 95 = 5 left
  g.hit({1, 1, kAssaultRifle}, now);
  TEST_ASSERT_EQUAL(0, g.shield());
  TEST_ASSERT_EQUAL(kMaxHealth - 5, g.health());
}

void test_shield_recharge_after_delay() {
  press(Button::Shield);
  advance(2000);
  release(Button::Shield);
  advance(kShieldRechargeDelayMs);
  TEST_ASSERT_EQUAL(90, g.shield());
  advance(1000);
  TEST_ASSERT_EQUAL(95, g.shield());
  advance(5000);
  TEST_ASSERT_EQUAL(kMaxShield, g.shield());
}

void test_health_regen_after_5s() {
  g.hit({1, 1, kMarksman}, now);
  advance(kRegenDelayMs);
  TEST_ASSERT_EQUAL(65, g.health());
  advance(1000);
  TEST_ASSERT_EQUAL(67, g.health());
  g.hit({1, 1, kAssaultRifle}, now);  // a hit restarts the delay
  advance(4000);
  TEST_ASSERT_EQUAL(57, g.health());
  advance(60000);
  TEST_ASSERT_EQUAL(kMaxHealth, g.health());
}

void test_out_timing_and_return() {
  for (int i = 0; i < 2; ++i) g.hit({1, 1, kSniper}, now += 200);
  TEST_ASSERT_TRUE(g.out());
  tap(Button::Trigger);
  TEST_ASSERT_FALSE(log_.has(Ev::Shot));
  advance(kReturnDelayMs - 10);
  join();
  TEST_ASSERT_TRUE(g.out());  // too early
  advance(10);
  join();
  TEST_ASSERT_FALSE(g.out());
  TEST_ASSERT_EQUAL(kMaxHealth, g.health());
}

// --- Battery ---
void test_low_battery_cutoff() {
  g.battery(6900, now);
  advance(kLowBatteryHoldMs - 10);
  g.battery(7100, now);  // recovered (sag on a flash)
  advance(100);
  g.battery(6900, now);
  TEST_ASSERT_FALSE(g.lowBattery());
  advance(kLowBatteryHoldMs);
  g.battery(6900, now);
  TEST_ASSERT_TRUE(g.lowBattery());
  TEST_ASSERT_TRUE(g.out());
  advance(kReturnDelayMs);
  join();
  TEST_ASSERT_TRUE(g.out());  // no return on a flat pack
}

void test_no_battery_on_usb_ignored() {
  g.battery(0, now);
  advance(10000);
  g.battery(0, now);
  TEST_ASSERT_FALSE(g.lowBattery());
}

// --- Feedback and test mode ---
void test_bars_and_flash() {
  TEST_ASSERT_EQUAL(5, feedback::barLit(100, 100));
  TEST_ASSERT_EQUAL(1, feedback::barLit(1, 100));
  TEST_ASSERT_EQUAL(0, feedback::barLit(0, 100));
  TEST_ASSERT_EQUAL(4, feedback::barLit(61, 100));
  Rgb leds[kLedCount];
  feedback::render(g, 0, leds);
  TEST_ASSERT_EQUAL(kBrightness, leds[kHealthFirst + 4].r);
  TEST_ASSERT_EQUAL(kBrightness, leds[kTeamFirst].r);  // red team
  for (int i = 0; i < 9; ++i) g.hit({1, 1, kAssaultRifle}, now += 200);  // health 10: low
  feedback::render(g, kFlashPeriodMs / 2, leds);
  TEST_ASSERT_EQUAL(0, leds[kHealthFirst].r);
  feedback::render(g, kFlashPeriodMs, leds);
  TEST_ASSERT_EQUAL(kBrightness, leds[kHealthFirst].r);
}

void test_commands_drive_the_same_paths() {
  using testmode::Command;
  TEST_ASSERT_EQUAL(Command::Invalid, testmode::parse("down banana").kind);
  TEST_ASSERT_EQUAL(Command::Invalid, testmode::parse("hit 1 2").kind);
  TEST_ASSERT_EQUAL(Command::Invalid, testmode::parse("").kind);
  Command raw = testmode::parse("raw 0x5A3");
  TEST_ASSERT_EQUAL(Command::Raw, raw.kind);
  TEST_ASSERT_EQUAL(0x5A3, raw.value);
  TEST_ASSERT_TRUE(testmode::apply(testmode::parse("tap trigger"), g, now));
  TEST_ASSERT_EQUAL(1, log_.count(Ev::Shot));
  TEST_ASSERT_TRUE(testmode::apply(testmode::parse("  hit 1 3 3"), g, now));
  TEST_ASSERT_EQUAL(50, g.health());
  TEST_ASSERT_FALSE(testmode::apply(testmode::parse("status"), g, now));
}

void test_json_line() {
  char buf[384];
  Event e{Ev::Hit, {1, 3, 0}};
  int n = testmode::format(buf, sizeof buf, evName(e.type), &e, g, 1234);
  TEST_ASSERT_EQUAL(int(strlen(buf)), n);
  TEST_ASSERT_NOT_NULL(strstr(buf, "{\"ev\":\"hit\",\"t\":1234,"));
  TEST_ASSERT_NOT_NULL(strstr(buf, "\"from\":[1,3,0],\"sound\":\"hit\"}"));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_frame_roundtrip_all);
  RUN_TEST(test_frame_rejects_every_single_and_double_bit_error);
  RUN_TEST(test_frame_rejects_team3_unknown_weapon_and_overlong);
  RUN_TEST(test_pulses_tolerance_and_garbage);
  RUN_TEST(test_power_on_out_then_team_change_on_release);
  RUN_TEST(test_held_chord_buttons_dont_act_after_return);
  RUN_TEST(test_auto_fire_rate_and_ammo);
  RUN_TEST(test_semi_auto_one_shot_per_press);
  RUN_TEST(test_empty_mag_dry_fire_and_reload);
  RUN_TEST(test_reload_interrupted_by_out);
  RUN_TEST(test_own_team_and_out_ignored);
  RUN_TEST(test_simultaneous_hits);
  RUN_TEST(test_one_shot_on_two_receivers_counts_once);
  RUN_TEST(test_shield_drains_continuously_and_absorbs);
  RUN_TEST(test_shield_exactly_zero);
  RUN_TEST(test_shield_overflow_reaches_health);
  RUN_TEST(test_shield_recharge_after_delay);
  RUN_TEST(test_health_regen_after_5s);
  RUN_TEST(test_out_timing_and_return);
  RUN_TEST(test_low_battery_cutoff);
  RUN_TEST(test_no_battery_on_usb_ignored);
  RUN_TEST(test_bars_and_flash);
  RUN_TEST(test_commands_drive_the_same_paths);
  RUN_TEST(test_json_line);
  return UNITY_END();
}
