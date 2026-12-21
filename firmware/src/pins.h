// GPIO numbers, copied by hand from hardware/pinmap.md. The pin map wins: change it there
// first, then here. Never use 0, 3, 45, 46 (strapping), 19, 20 (USB), 26–37 (flash, PSRAM),
// 43, 44 (UART0 console), or 38/48 (onboard RGB LED, until checked).
#pragma once

namespace pins {
constexpr int kBattery = 1;        // ADC1_CH0, 100k/33k divider
constexpr int kPhotodiode = 2;     // ADC1_CH1, bench rig only
constexpr int kIrTxBeam = 4;       // RMT TX, 2N4401
constexpr int kIrTxPrecision = 5;  // RMT TX, MVP late
constexpr int kIrRx[] = {6, 7, 15};  // RMT RX: gun, vest front, vest back
constexpr int kTrigger = 16;       // external 1 kΩ pull-up, NO or NC (saved setting)
constexpr int kShield = 17;        // internal pull-up
constexpr int kReload = 18;
constexpr int kMode = 8;
constexpr int kLaserButton = 9;
constexpr int kLedData = 10;       // RMT TX → SN74HCT125N
constexpr int kI2sBclk = 11;
constexpr int kI2sLrc = 12;
constexpr int kI2sDout = 13;
constexpr int kAmpSd = 14;         // high = on (left channel), low = shutdown
constexpr int kLaser = 42;         // 2N3904, 10 k pull-down
// V1 (unused for now): vibration 41, ST7789 SCK 40, MOSI 39, DC 47, backlight 21.
}  // namespace pins
