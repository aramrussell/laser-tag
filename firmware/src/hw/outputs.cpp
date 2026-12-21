// WS2812B strip (RMT), aim laser and battery sense: each a few lines, so they share a file.
#include <Arduino.h>

#include "../pins.h"
#include "hw.h"

namespace lights {
namespace {
// 10 MHz tick = 0.1 µs. WS2812B: 0 = 0.4 µs high + 0.85 low, 1 = 0.8 + 0.45 (±150 ns).
constexpr uint32_t kTickHz = 10000000;
rmt_data_t buf[cfg::kLedCount * 24];
rmt_data_t symbol(uint16_t high, uint16_t low) {
  rmt_data_t d;
  d.level0 = 1, d.duration0 = high, d.level1 = 0, d.duration1 = low;
  return d;
}
const rmt_data_t kZero = symbol(4, 8), kOne = symbol(8, 4);
}  // namespace

void begin() {
  rmtInit(pins::kLedData, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, kTickHz);
}

void show(const Rgb* leds) {
  rmt_data_t* p = buf;
  for (int i = 0; i < cfg::kLedCount; ++i) {
    uint32_t grb = uint32_t(leds[i].g) << 16 | uint32_t(leds[i].r) << 8 | leds[i].b;
    for (int bit = 23; bit >= 0; --bit) *p++ = (grb >> bit) & 1 ? kOne : kZero;
  }
  rmtWrite(pins::kLedData, buf, cfg::kLedCount * 24, 10);  // ~0.9 ms; the gap after it latches
}
}  // namespace lights

namespace laser {
void begin() {
  digitalWrite(pins::kLaser, LOW);
  pinMode(pins::kLaser, OUTPUT);
}
void set(bool on) { digitalWrite(pins::kLaser, on ? HIGH : LOW); }
}  // namespace laser

namespace battery {
void begin() { analogSetPinAttenuation(pins::kBattery, ADC_11db); }  // 0–~3.1 V
uint32_t packMv() {
  uint32_t sum = 0;
  for (int i = 0; i < 4; ++i) sum += analogReadMilliVolts(pins::kBattery);  // eFuse-calibrated
  return sum / 4 * cfg::kSenseRatioNum / cfg::kSenseRatioDen;
}
}  // namespace battery
