// MAX98357A over I2S (core's ESP_I2S). Placeholder beeps until real clips exist. Mono samples go
// to both slots because SD high selects the left channel only (hardware/wiring). A small task
// plays queued sounds so the game loop never blocks.
#include <Arduino.h>
#include <ESP_I2S.h>

#include "../pins.h"
#include "hw.h"

namespace sound {
namespace {
constexpr uint32_t kRate = 16000;
constexpr int16_t kVolume = 6000;  // of 32767; tune at the speaker test
struct Beep { uint16_t hz, ms; };
// Indexed by feedback::Sound.
constexpr Beep kBeeps[] = {{0, 0},     {1800, 40}, {300, 30},  {500, 120}, {200, 600}, {1000, 200}, {1200, 80},
                           {900, 60},  {700, 100}, {1400, 100}, {1600, 60}, {400, 200}, {250, 400}};
static_assert(sizeof(kBeeps) / sizeof(kBeeps[0]) == int(feedback::Sound::LowBattery) + 1, "one beep per sound");

I2SClass i2s;
QueueHandle_t queue;

void play(const Beep& b) {
  int16_t frame[64 * 2];  // stereo: L = R
  uint32_t total = kRate * b.ms / 1000, half = kRate / (2 * b.hz), n = 0;
  digitalWrite(pins::kAmpSd, HIGH);
  while (n < total) {
    for (int i = 0; i < 64; ++i, ++n) frame[2 * i] = frame[2 * i + 1] = (n / half) & 1 ? kVolume : -kVolume;
    i2s.write(reinterpret_cast<uint8_t*>(frame), sizeof frame);
  }
  digitalWrite(pins::kAmpSd, LOW);
}

void task(void*) {
  feedback::Sound s;
  for (;;)
    if (xQueueReceive(queue, &s, portMAX_DELAY) == pdTRUE) play(kBeeps[int(s)]);
}
}  // namespace

void begin() {
  digitalWrite(pins::kAmpSd, LOW);
  pinMode(pins::kAmpSd, OUTPUT);
  i2s.setPins(pins::kI2sBclk, pins::kI2sLrc, pins::kI2sDout);
  i2s.begin(I2S_MODE_STD, kRate, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO);
  queue = xQueueCreate(8, sizeof(feedback::Sound));
  xTaskCreate(task, "sound", 3072, nullptr, 1, nullptr);
}

void play(feedback::Sound s) {
  if (s != feedback::Sound::None) xQueueSend(queue, &s, 0);  // drop if full
}

}  // namespace sound
