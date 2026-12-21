// Game rules (plan §2, §3). Pure C++: time comes in as milliseconds, effects go out as events.
// Real buttons and serial test commands both call button(); the IR receiver calls hit().
#pragma once
#include <stdint.h>

#include "frame.h"
#include "settings.h"

enum class Button : uint8_t { Trigger, Shield, Reload, Mode, Laser, Count };

enum class Ev : uint8_t {
  Boot, Shot, Dry, Hit, Ignored, Duplicate, Out, Return, Team, Weapon,
  ReloadStart, ReloadDone, ShieldUp, ShieldDown, ShieldEmpty, Laser, LowBattery,
};
const char* evName(Ev e);

struct Event {
  Ev type;
  Shot shot;  // Shot: what we sent. Hit/Ignored/Duplicate: what hit us.
};

class Game;
struct EventSink {
  virtual void onEvent(const Event& e, const Game& g) = 0;
};

class Game {
 public:
  explicit Game(EventSink* sink = nullptr) : sink_(sink) {}
  void begin(uint32_t now, uint8_t player, uint8_t team = 0);

  void button(Button b, bool down, uint32_t now);
  void hit(const Shot& s, uint32_t now);
  void battery(uint32_t packMv, uint32_t now);
  void update(uint32_t now);  // call every loop: timers, regen, drain, auto fire

  // State, in whole points (rounded up so a live player never shows 0).
  int32_t health() const { return up(health_); }
  int32_t shield() const { return up(shield_); }
  int32_t ammo() const { return ammo_; }
  uint8_t team() const { return team_; }
  uint8_t player() const { return player_; }
  const cfg::Weapon& weapon() const { return cfg::kWeapons[weaponId()]; }
  cfg::WeaponId weaponId() const { return cfg::kFitted[weaponSlot_]; }
  bool out() const { return out_; }
  bool reloading() const { return reloading_; }
  bool shieldActive() const { return held(Button::Shield) && !out_ && shield_ > 0; }
  bool laserOn() const { return laser_; }
  bool lowBattery() const { return lowBattery_; }
  uint32_t lastShotMs() const { return lastShot_; }

 private:
  static int32_t up(int32_t milli) { return (milli + cfg::kMilli - 1) / cfg::kMilli; }
  bool held(Button b) const { return held_[int(b)] && !suppressed_[int(b)]; }
  void emit(Ev t, Shot s = {}) const { if (sink_) sink_->onEvent({t, s}, *this); }
  void tryFire(uint32_t now, bool press);
  void goOut(uint32_t now);
  void outButtons(Button b, bool down, uint32_t now);
  static uint32_t since(uint32_t now, uint32_t from, uint32_t start);

  EventSink* sink_;
  uint8_t player_ = 0, team_ = 0, weaponSlot_ = 0;
  int32_t health_ = 0, shield_ = 0, ammo_ = 0;  // health/shield in milli-points
  bool out_ = true, laser_ = false, lowBattery_ = false, reloading_ = false;
  bool held_[int(Button::Count)] = {}, suppressed_[int(Button::Count)] = {};
  bool teamChord_ = false;    // shield+mode pressed while out, not yet cancelled
  uint32_t last_ = 0, returnAllowedAt_ = 0, lastHit_ = 0, shieldReleased_ = 0;
  uint32_t reloadEnd_ = 0, lastShot_ = 0, lowSince_ = 0;
  bool shotYet_ = false, hitYet_ = false, lowSeen_ = false;
  Shot lastHitShot_{};
};
