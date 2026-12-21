#include "frame.h"

#include "settings.h"

namespace frame {

uint8_t crc4(uint8_t data) {
  uint8_t crc = 0;
  for (int i = 7; i >= 0; --i) {
    bool top = ((crc >> 3) ^ (data >> i)) & 1;
    crc = (crc << 1) & 0xF;
    if (top) crc ^= 0x3;
  }
  return crc;
}

uint16_t encode(const Shot& s) {
  uint8_t data = (s.team & 3) << 6 | (s.player & 7) << 3 | (s.weapon & 7);
  return uint16_t(data) << 4 | crc4(data);
}

bool decode(uint16_t bits, Shot* out) {
  uint8_t data = (bits >> 4) & 0xFF;
  if (bits >> kBits || crc4(data) != (bits & 0xF)) return false;
  Shot s{uint8_t(data >> 6), uint8_t((data >> 3) & 7), uint8_t(data & 7)};
  if (s.team >= cfg::kTeams || s.weapon >= cfg::kWeaponCount) return false;
  *out = s;
  return true;
}

void toPulses(uint16_t bits, Pulse out[kPulses]) {
  out[0] = {cfg::kHeaderMarkUs, cfg::kSpaceUs};
  for (int i = 0; i < kBits; ++i) {
    bool one = (bits >> (kBits - 1 - i)) & 1;
    out[1 + i] = {one ? cfg::kOneMarkUs : cfg::kZeroMarkUs, cfg::kSpaceUs};
  }
}

static bool near(uint16_t measured, uint16_t nominal) {
  uint32_t tol = uint32_t(nominal) * cfg::kTolerancePercent / 100;
  return measured + tol >= nominal && measured <= nominal + tol;
}

bool fromPulses(const Pulse* in, size_t n, uint16_t* bits) {
  if (n < kPulses || !near(in[0].markUs, cfg::kHeaderMarkUs)) return false;
  uint16_t v = 0;
  for (int i = 1; i <= kBits; ++i) {
    // Check the space before each bit; the last space merges with idle.
    if (!near(in[i - 1].spaceUs, cfg::kSpaceUs)) return false;
    if (near(in[i].markUs, cfg::kOneMarkUs)) v = v << 1 | 1;
    else if (near(in[i].markUs, cfg::kZeroMarkUs)) v = v << 1;
    else return false;
  }
  *bits = v;
  return true;
}

}  // namespace frame
