# ESP32-S3 pin map

One map for breadboard, MVP and V1, so pins don't move when the PCB comes. Built December 20, 2026 from [specs.md](specs.md) (DevKitC-1 headers, pins to avoid) and [plan §3–5](../docs/plan.md#5-electronics). Must run on N16R8 and N8R2 boards.

**Confidence**
- Header positions: official DevKitC-1 v1.0 layout (`datasheet`). Clone match `UNVERIFIED`: check the silkscreen on arrival.
- Chip and module facts: `datasheet`, checked December 20 against the [ESP32-S3 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf) v2.2 ("DS") and the [ESP32-S3-WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) v1.8 ("WROOM"). Page numbers are the PDFs' printed pages.
- SPI clock limit through the GPIO matrix: from the Technical Reference Manual, recalled, not checked.

## Datasheet checks

| Fact | Result | Source |
|---|---|---|
| RMT channels | 4 TX + 4 RX; DMA for RX on channel 7 | DS §4.2.1.11, p58 |
| ADC1 = GPIO 1–10 | Yes: ADC1_CH0 = GPIO1 … ADC1_CH9 = GPIO10; GPIO 11–20 are ADC2 | DS Table 2-8, p24; WROOM Table 3-1 |
| ADC2 with Wi-Fi | ADC2 can't be used while Wi-Fi runs | DS §4.2.2 note, p59 |
| Strapping pins | GPIO 0, 3, 45, 46 | DS §3, Table 3-1, p32 |
| GPIO 39–42 (MTCK, MTDO, MTDI, MTMS) | Plain GPIO by default: JTAG defaults to the USB Serial/JTAG controller (all three JTAG eFuses 0), so pad JTAG is off. Nothing needed to use them | DS Table 3-5, p35 |
| GPIO 39 at reset | **Weak pull-up on** (while EFUSE_DIS_PAD_JTAG = 0, the default). Only GPIO 39 has this note; 40–42 have none | DS Table 2-1 note 7, pp17–18 |
| GPIO 47/48 voltage | VDD_SPI domain. 1.8 V only on R16V chips (N16R16V modules); 3.3 V on N16R8 and N8R2 | DS Table 2-1 note, p18; WROOM Table 3-1 note c, p12 |
| GPIO 35–37 | Wired to the octal PSRAM on R8/R16V modules (our N16R8): unusable. Free on quad-PSRAM N8R2. Never used, so one map fits both | WROOM Table 3-1 note b, p12 |
| Reset state of our outputs | 4, 5, 10, 14: no pull, input off or IE only. 41, 42: IE only, no pull. 21: no pull. None is driven high or pulled up at reset | DS Table 2-1, pp16–17 |
| Power-up glitches | GPIO 1–14 and 17: low-level glitch, ~60 µs (harmless: low = off for every drive). **GPIO 18: low then high-level glitch, ~60 µs** (it's the reload button input, so harmless). 21, 39–42, 47: none listed | DS Table 2-2, pp18–19 |
| Drive strength | 20 mA default (GPIO 17/18: 10 mA) | DS p18 |

## Assignments

| Function | GPIO | Header | Dir | Peripheral | Why this pin | From |
|---|---|---|---|---|---|---|
| Battery sense (100 k / 33 k + 100 nF) | **1** | J3-4 | ADC | ADC1_CH0 | ADC1 works with Wi-Fi on | MVP |
| BPW34 photodiode (test rig, 1 k load) | **2** | J3-5 | ADC | ADC1_CH1 | ADC1; next to battery sense. On the gun PCB it can be a spare ADC pin | Breadboard rig |
| IR TX, beam emitter (2N4401 base, 220 Ω) | **4** | J1-4 | Out | RMT TX ch0 | Plain GPIO, top of J1 | Breadboard |
| IR TX, precision emitter | **5** | J1-5 | Out | RMT TX ch1 | Next to the beam emitter | MVP (late) |
| IR RX, gun receiver (TSOP38256) | **6** | J1-6 | In | RMT RX ch4 | Plain GPIO | Breadboard |
| IR RX, vest front | **7** | J1-7 | In | RMT RX ch5 | MVP: second receiver on the gun | MVP → V1 vest |
| IR RX, vest back | **15** | J1-8 | In | RMT RX ch6 | MVP: third receiver on the gun | MVP → V1 vest |
| Trigger (microswitch, 1 kΩ pull-up) | **16** | J1-9 | In | GPIO | Plain GPIO | Breadboard |
| Shield button | **17** | J1-10 | In, pull-up | GPIO | Buttons in one block | Breadboard |
| Reload button | **18** | J1-11 | In, pull-up | GPIO | | Breadboard |
| Mode button | **8** | J1-12 | In, pull-up | GPIO | | Breadboard |
| Laser button | **9** | J1-15 | In, pull-up | GPIO | Skips J1-13/14 (GPIO 3, 46: strapping) | Breadboard |
| WS2812B data (to SN74HCT125N 1A) | **10** | J1-16 | Out | RMT TX ch2 | Third TX channel; core's LED drivers use RMT | Breadboard |
| I2S BCLK (MAX98357A) | **11** | J1-17 | Out | I2S0 | I2S in one block | MVP |
| I2S LRC (WS) | **12** | J1-18 | Out | I2S0 | | MVP |
| I2S DIN (DOUT from ESP32) | **13** | J1-19 | Out | I2S0 | | MVP |
| Amp SD (shutdown) | **14** | J1-20 | Out | GPIO | Low = amp off between sounds (no hiss, less idle current) | MVP |
| Aim laser (2N3904 base, 1 kΩ) | **42** | J3-6 | Out | GPIO | Plain GPIO by default (MTMS only if pad JTAG is chosen by eFuse); no pull or glitch at reset | Breadboard |
| Vibration motor (driver base/gate) | **41** | J3-7 | Out | LEDC PWM | PWM sets strength | V1 |
| ST7789 SCK | **40** | J3-8 | Out | SPI2 (FSPI) via matrix | Screen pins together on J3 | V1 |
| ST7789 MOSI (SDA) | **39** | J3-9 | Out | SPI2 | Weak pull-up at reset is harmless on a data line with CS tied low (screen ignores data before init) | V1 |
| ST7789 DC | **47** | J3-17 | Out | GPIO | | V1 |
| ST7789 backlight | **21** | J3-18 | Out | LEDC PWM | Dimming; drive through a transistor if the module's BL pin draws > ~20 mA | V1 |
| ST7789 CS | — | — | — | — | Tie to GND: only device on the bus | V1 |
| ST7789 RST | — | — | — | — | Tie to EN through the board reset, or RC (10 k + 1 µF) to 3V3. Software reset (SWRESET) at init | V1 |

ST7789 MISO isn't needed (write-only display).

## Reserved and avoided

| GPIO | Status | Why |
|---|---|---|
| 38, 48 | **Reserved** | Onboard RGB LED is on 48 (v1.0) or 38 (v1.1). Clone `UNVERIFIED`: blink both on arrival. The one without the LED becomes the first spare |
| 43, 44 | Reserved | UART0 to the USB-UART chip: flashing, console and the bench tests' serial link |
| 0, 3, 45, 46 | ⛔ Never | Strapping |
| 19, 20 | ⛔ Never | Native USB |
| 26–32 | ⛔ Not broken out | Flash/PSRAM |
| 33–37 | ⛔ Never | Octal PSRAM on N16R8 (35–37 on the header) |

## Spare pins

**None until the LED pin is checked.** All 23 free header GPIOs are used. After arrival:
- The one of 38/48 without the LED: 1 spare (digital only).
- GPIO 2 on the gun PCB (photodiode is rig-only): 1 spare ADC1 pin.
- 43/44 if the console moves to native USB CDC: 2 more, but the bench tests would then use the "USB" port. Not planned.

To free more if V2 needs them: share one RX pin between the two vest receivers (wired-AND; loses which side was hit), or put the buttons on an I2C expander.

## Peripheral choices

| Peripheral | Use | Notes |
|---|---|---|
| RMT (4 TX ch0–3, 4 RX ch4–7) | 2 IR TX + WS2812B on TX (3 of 4); 3 IR RX (3 of 4) | 1 TX and 1 RX left. 56 kHz carrier generated by RMT TX; RX demodulated by the TSOP, RMT measures pulses |
| I2S0 | MAX98357A, 16-bit, no MCLK | I2S1 free |
| SPI2 (FSPI) | ST7789 through the GPIO matrix, not the IO MUX pins | Matrix limits SPI to about 40 MHz (TRM, recalled, not checked); fine for 240×320. The IO MUX FSPI pins (10–13) are taken by the LED strip and I2S, so don't move the screen for speed. SPI3 free |
| ADC1 | Battery, photodiode | ADC2 (GPIO 11–20) can't be read while Wi-Fi is on; none of our analog pins use it. 11–20 are used only as digital |
| LEDC | Vibration, backlight | |

Every peripheral reaches its pin through the GPIO matrix, so swaps cost a firmware change, not a rewire. Keep pin numbers in one firmware header (`pins.h`).

## Rules for the wiring and schematic
- **Pull-down (10 kΩ base to emitter) on every transistor drive**: both emitters, the laser and the vibration driver. Keep them even though the datasheet shows no pull-up or high glitch on 4, 5, 41 or 42: the pins float (input or no pull) from reset until firmware sets them, and the laser must never flash on at boot.
- GPIO is 3.3 V only. TSOP outputs pull up to their own 3.3 V supply: safe.
- GPIO 47/48 sit on the VDD_SPI domain: 3.3 V on N16R8 and N8R2, 1.8 V only on R16V modules, which we don't use. Don't fit an N16R16V board. `datasheet`
- Firmware: don't enable `ARDUINO_USB_CDC_ON_BOOT` unless the console moves to native USB.

## Checks done
- Every assigned pin is on the DevKitC-1 v1.0 header list in specs.md, and none is in the avoid list.
- Same pins on N16R8 and N8R2: nothing uses 33–37, and nothing depends on PSRAM type.
- Analog pins on ADC1. RMT channel use within 4 TX + 4 RX.
- Datasheet check (December 20): **no assignment changes.** No chosen output is pulled up or glitches high at power-up.
- Count: 23 header GPIOs assigned (1, 2, 4–18, 21, 39–42, 47), plus CS and RST tied off, cover every V1 need.

## On arrival (add to plan §15)
1. Silkscreen GPIO labels match the table above (clone header order).
2. RGB LED on 38 or 48: blink both. Free the other.
3. Scope the laser and emitter drives through power-up and a flash to confirm no pulse (datasheet says none; the pull-downs cover it).
