#include "game.h"

using namespace cfg;

const char* evName(Ev e) {
  static const char* const names[] = {
      "boot", "shot", "dry", "hit", "ignored", "duplicate", "out", "return", "team", "weapon",
      "reload_start", "reload_done", "shield_up", "shield_down", "shield_empty", "laser", "low_battery"};
  return names[int(e)];
}

void Game::begin(uint32_t now, uint8_t player, uint8_t team) {
  *this = Game(sink_);
  player_ = player & 7;
  team_ = team % kTeams;
  health_ = kMaxHealth * kMilli;
  shield_ = kMaxShield * kMilli;
  ammo_ = kMagazine;
  last_ = returnAllowedAt_ = now;  // power-on: out, but free to join at once (plan §2)
  emit(Ev::Boot);
}

// Milliseconds of [prev, now] that fall after `start` (for rates that begin after a delay).
uint32_t Game::since(uint32_t now, uint32_t start, uint32_t prev) {
  if (int32_t(now - start) <= 0) return 0;
  return int32_t(prev - start) > 0 ? now - prev : now - start;
}

void Game::update(uint32_t now) {
  uint32_t prev = last_, dt = now - prev;
  last_ = now;
  if (out_) return;

  if (reloading_ && int32_t(now - reloadEnd_) >= 0) {
    reloading_ = false;
    ammo_ = kMagazine;
    emit(Ev::ReloadDone);
  }

  if (shieldActive()) {
    shield_ -= int32_t(kShieldDrainPerSec * dt);  // per-second rate × ms = milli-points
    if (shield_ <= 0) {
      shield_ = 0;
      emit(Ev::ShieldEmpty);
    }
  } else if (!held(Button::Shield) && shield_ < kMaxShield * kMilli) {
    shield_ += int32_t(kShieldRechargePerSec * since(now, shieldReleased_ + kShieldRechargeDelayMs, prev));
    if (shield_ > kMaxShield * kMilli) shield_ = kMaxShield * kMilli;
  }

  if (hitYet_ && health_ < kMaxHealth * kMilli) {
    health_ += int32_t(kRegenPerSec * since(now, lastHit_ + kRegenDelayMs, prev));
    if (health_ > kMaxHealth * kMilli) health_ = kMaxHealth * kMilli;
  }

  if (held(Button::Trigger)) tryFire(now, false);
}

void Game::tryFire(uint32_t now, bool press) {
  const Weapon& w = weapon();
  if (out_ || shieldActive() || reloading() || (!press && !w.automatic)) return;
  if (shotYet_ && now - lastShot_ < w.shotIntervalMs) return;
  if (ammo_ < w.ammoPerShot) {
    if (press) emit(Ev::Dry);
    return;
  }
  ammo_ -= w.ammoPerShot;
  lastShot_ = now;
  shotYet_ = true;
  emit(Ev::Shot, {team_, player_, uint8_t(weaponId())});
}

void Game::button(Button b, bool down, uint32_t now) {
  held_[int(b)] = down;
  if (!down) suppressed_[int(b)] = false;
  if (b == Button::Laser) {  // works at any time
    if (down) {
      laser_ = !laser_;
      emit(Ev::Laser);
    }
    return;
  }
  if (lowBattery_) return;
  if (out_) return outButtons(b, down, now);

  switch (b) {
    case Button::Trigger:
      if (down) tryFire(now, true);
      break;
    case Button::Shield:
      if (down && shield_ > 0) emit(Ev::ShieldUp);
      if (!down) {
        shieldReleased_ = now;
        emit(Ev::ShieldDown);
      }
      break;
    case Button::Reload:
      if (down && ammo_ < kMagazine && !reloading()) {
        reloading_ = true;
        reloadEnd_ = now + kReloadMs;
        emit(Ev::ReloadStart);
      }
      break;
    case Button::Mode:
      if (down) {
        weaponSlot_ = (weaponSlot_ + 1) % kFittedCount;
        emit(Ev::Weapon);
      }
      break;
    default:
      break;
  }
}

// While out (plan §3): shield+mode then release changes team; shield+mode+trigger returns.
void Game::outButtons(Button b, bool down, uint32_t now) {
  bool chord = held_[int(Button::Shield)] && held_[int(Button::Mode)];
  bool chordKey = b == Button::Shield || b == Button::Mode;

  if (b == Button::Trigger && down && chord) {
    teamChord_ = false;  // all three pressed: never a team change
    if (int32_t(now - returnAllowedAt_) < 0) return;
    out_ = false;
    health_ = kMaxHealth * kMilli;
    shield_ = kMaxShield * kMilli;
    ammo_ = kMagazine;
    hitYet_ = false;
    reloading_ = false;
    // Buttons still held from the chord must be released before they act.
    for (int i = 0; i < int(Button::Count); ++i) suppressed_[i] = held_[i];
    emit(Ev::Return);
  } else if (chordKey && down && chord && !held_[int(Button::Trigger)]) {
    teamChord_ = true;
  } else if (chordKey && !down && teamChord_ && !held_[int(Button::Shield)] && !held_[int(Button::Mode)]) {
    teamChord_ = false;
    team_ = (team_ + 1) % kTeams;
    emit(Ev::Team);
  }
}

void Game::goOut(uint32_t now) {
  out_ = true;
  health_ = 0;
  reloading_ = false;
  teamChord_ = false;
  returnAllowedAt_ = now + kReturnDelayMs;
  emit(Ev::Out);
}

void Game::hit(const Shot& s, uint32_t now) {
  if (out_ || s.team == team_ || s.weapon >= kWeaponCount) return emit(Ev::Ignored, s);
  if (hitYet_ && s == lastHitShot_ && now - lastHit_ < kDuplicateHitMs) return emit(Ev::Duplicate, s);

  int32_t dmg = kWeapons[s.weapon].damage * kMilli;
  bool shielded = shieldActive();
  if (shielded) {  // shield absorbs what it can; the rest reaches health
    int32_t absorbed = dmg < shield_ ? dmg : shield_;
    shield_ -= absorbed;
    dmg -= absorbed;
  }
  health_ -= dmg;
  lastHit_ = now;
  hitYet_ = true;
  lastHitShot_ = s;
  emit(Ev::Hit, s);
  if (shielded && shield_ == 0) emit(Ev::ShieldEmpty);
  if (health_ <= 0) goOut(now);
}

void Game::battery(uint32_t packMv, uint32_t now) {
  if (lowBattery_) return;
  if (packMv < kNoBatteryBelowMv || packMv >= kLowBatteryMv) {
    lowSeen_ = false;
    return;
  }
  if (!lowSeen_) {
    lowSeen_ = true;
    lowSince_ = now;
  }
  if (now - lowSince_ < kLowBatteryHoldMs) return;
  lowBattery_ = true;
  if (!out_) goOut(now);
  emit(Ev::LowBattery);
}
