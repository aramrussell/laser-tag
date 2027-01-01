# Wiring diagrams

One gun on the breadboard, its power side, and the bench-rig variant. Drawn December 20, 2026 from [pinmap.md](../pinmap.md), [specs.md](../specs.md) and [plan §5](../../docs/plan.md#5-electronics). Firmware pin names go in `pins.h`; this file is the physical side.

**Format.** Schematics are generated from code ([draw.py](draw.py), schemdraw → SVG) so a change is a reviewable diff and the drawings can't drift from a hand-edited copy. The tables below are the build sheet: one row per wire, ticked off on the breadboard. If a drawing and a table disagree, the table is wrong until checked against the pin map. Regenerate with `pip install schemdraw==0.23 && python hardware/wiring/draw.py` (schemdraw is not in `environment.yml`; it's only needed to redraw).

| Drawing | Contents |
|---|---|
| [power.svg](power.svg) | Cells → HW-391 → IP2326 → fuse → KCD1 → Mini560, battery sense |
| [gun-drives.svg](gun-drives.svg) | Beam emitter, precision emitter, aim laser |
| [gun-strip.svg](gun-strip.svg) | SN74HCT125N level shifter and WS2812B strip |
| [gun-inputs.svg](gun-inputs.svg) | Three TSOP38256 receivers, trigger, four buttons |
| [gun-audio.svg](gun-audio.svg) | MAX98357A and speaker |
| [rig.svg](rig.svg) | Bench rig: 39 Ω emitter, BPW34 photodiode |

**Rules that apply everywhere**
- **Unplug the battery whenever the ESP32 is on USB** (the clone's 5V pin may have no diode, so the buck would back-feed the laptop).
- One ground: P−, buck OUT−, ESP32 GND and every circuit's return on the same breadboard rail.
- Check every transistor's pinout with the meter before fitting (onsemi TO-92 is E-B-C, flat face toward you, leads down; other makers differ).
- Breadboard rails: outer pairs = +5V / GND, middle pair = 3V3 / GND. Never bridge 5V to 3V3. Hole-by-hole layouts: [breadboard/](../breadboard/README.md).

## 1. Power side ([power.svg](power.svg))

Wire everything with the cells out, check with the meter, then connect the cells in order ①②③.

| # | From | To | Wire | Note |
|---|---|---|---|---|
| P1 | Cell 1 − | BMS **0V** | 18 AWG | ① first |
| P2 | Cell 1 + / Cell 2 − (midpoint) | BMS **4.2V** | 26 AWG | ② second. Cells in series: Cell 1 + joins Cell 2 − |
| P3 | Cell 2 + | BMS **8.4V** | 18 AWG | ③ last. Then charge once to wake the BMS (listing) |
| P4 | Cell midpoint (BMS 4.2V pad) | Charger **BM** | 26 AWG | Balance sense; same node as P2 |
| P5 | BMS **⊕ (P+)** | Charger **B+** | 20 AWG | Charges through the BMS |
| P6 | BMS **⊖ (P−)** | Charger **B−** | 20 AWG | |
| P7 | BMS ⊕ (P+) | Fuse holder in | 18 AWG | Holder has 16 AWG leads; 3 A blade |
| P8 | Fuse holder out | KCD1 terminal 1 | 18 AWG | |
| P9 | KCD1 terminal 2 | Mini560 **IN+** | 18 AWG | Switched pack, 6.0–8.4 V |
| P10 | BMS ⊖ (P−) | Mini560 **IN−** | 18 AWG | |
| P11 | Mini560 **OUT+** | +5V rail | 18 AWG | 470 µF 10 V (+ to rail) and 100 nF across the rail at the buck |
| P12 | Mini560 **OUT−** | GND rail | 18 AWG | |
| P13 | +5V rail | ESP32 **5V** (J1-21) | 26 AWG | |
| P14 | GND rail | ESP32 **GND** (J1-22, J3-1) | 26 AWG | |
| P15 | ESP32 **3V3** (J1-1) | 3V3 rail | 26 AWG | Receivers and trigger only (from the board's LDO) |
| S1 | Mini560 IN+ (switched pack) | 100 kΩ → sense node | 26 AWG | After the switch, so the divider draws nothing when off |
| S2 | Sense node | 33 kΩ → GND | | |
| S3 | Sense node | 100 nF → GND | | At the ADC pin |
| S4 | Sense node | **GPIO 1** (J3-4) | 26 AWG | 8.4 V → 2.08 V; 7.0 V cutoff → 1.74 V |

## 2. One gun on the breadboard

### Emitters and laser ([gun-drives.svg](gun-drives.svg))
Each is a low-side NPN switch: load from +5V into the collector, emitter to GND, base resistor from the GPIO, 10 kΩ from base to GND (no flash at boot).

| # | From | To | Part | Note |
|---|---|---|---|---|
| E1 | **GPIO 4** (J1-4) | Q1 base | 220 Ω | Beam emitter, Q1 = 2N4401. Backup 2N2222 or S8050: meter the pins first: P2N2222A has C and E swapped |
| E2 | Q1 base | GND | 10 kΩ | Pull-down |
| E3 | +5V | TSAL6100 anode (long lead) | 22 Ω ½ W | ≈ 148 mA pulses |
| E4 | TSAL6100 cathode (flat) | Q1 collector | wire | |
| E5 | Q1 emitter | GND | wire | |
| E6–E10 | **GPIO 5** (J1-5) | Q2 … | same as E1–E5 | Precision emitter, MVP late; leave unfitted at first |
| L1 | **GPIO 42** (J3-6) | Q3 base | 1 kΩ | Laser, Q3 = 2N3904 |
| L2 | Q3 base | GND | 10 kΩ | Pull-down |
| L3 | +5V | Laser red (+) | 47 Ω, raise to dim | Dim here, never in firmware |
| L4 | Laser black/blue (−) | Q3 collector | wire | |
| L5 | Q3 emitter | GND | wire | |

### LED strip ([gun-strip.svg](gun-strip.svg))
| # | From | To | Part | Note |
|---|---|---|---|---|
| D1 | **GPIO 10** (J1-16) | U1 pin 2 (1A) | wire | U1 = SN74HCT125N, notch up, pin 1 top left |
| D2 | U1 pin 1 (1OE) | GND | wire | Active low: enabled |
| D3 | U1 pin 14 (VCC) | +5V | wire | 100 nF pin 14 → GND (common practice, not in plan §5 until now) |
| D4 | U1 pin 7 | GND | wire | |
| D5 | U1 pins 4, 5, 9, 10, 12, 13 | GND | wire | Unused gates: inputs and OEs tied low (datasheet: no floating inputs) |
| D6 | U1 pin 3 (1Y) | Strip **DIN** (first LED, arrow end) | 330 Ω | Resistor near the strip |
| D7 | +5V | Strip **+5V** | 20 AWG | 1000 µF 10 V across strip +5V/GND at its pads, + to +5V |
| D8 | GND | Strip **GND** | 20 AWG | |

### Receivers, trigger, buttons ([gun-inputs.svg](gun-inputs.svg))
TSOP38256 pins, dome toward you, leads down: 1 OUT, 2 GND, 3 VS.

| # | From | To | Part | Note |
|---|---|---|---|---|
| R1 | 3V3 | Receiver VS (pin 3) | 100 Ω | One resistor per receiver |
| R2 | VS (pin 3) | GND | 4.7 µF | + to VS; next to the receiver |
| R3 | Pin 2 | GND | wire | |
| R4 | Pin 1 (OUT) | **GPIO 6** (J1-6) | wire | Gun receiver |
| R5 | 2nd receiver, same R1–R3 | **GPIO 7** (J1-7) | | Vest front (MVP: on the gun) |
| R6 | 3rd receiver, same R1–R3 | **GPIO 15** (J1-8) | | Vest back (MVP: on the gun) |
| T1 | 3V3 | **GPIO 16** (J1-9) | 1 kΩ | Trigger pull-up |
| T2 | GPIO 16 | Microswitch COM | wire | Use COM + NO |
| T3 | Microswitch NO | GND | wire | Active low |
| B1 | **GPIO 17** (J1-10) | Shield button → GND | wire | Internal pull-up |
| B2 | **GPIO 18** (J1-11) | Reload button → GND | wire | |
| B3 | **GPIO 8** (J1-12) | Mode button → GND | wire | |
| B4 | **GPIO 9** (J1-15) | Laser button → GND | wire | Skip J1-13/14 (GPIO 3, 46: strapping) |

### Audio ([gun-audio.svg](gun-audio.svg))
| # | From | To | Note |
|---|---|---|---|
| A1 | **GPIO 11** (J1-17) | BCLK | |
| A2 | **GPIO 12** (J1-18) | LRC | |
| A3 | **GPIO 13** (J1-19) | DIN | |
| A4 | **GPIO 14** (J1-20) | SD | Low = off. High (3.3 V > 1.4 V) = **left channel**: firmware must send mono on both channels or on left |
| A5 | +5V | VIN | 20 AWG |
| A6 | GND | GND | |
| A7 | GAIN | — | Open = 9 dB |
| A8 | Speaker +/− | Amp +/− | Bridged output: never ground either speaker wire |

## 3. Bench rig ([rig.svg](rig.svg))
Two of these face each other 20–50 cm apart, each on its own USB cable (plan §8). Same breadboard as section 2 with these changes:

| Change | Detail |
|---|---|
| No power side | No cells, BMS, charger, fuse, switch or buck. +5V rail fed from the ESP32 **5V** pin (USB 5 V out, through the board's diode if it has one). No battery sense wiring (GPIO 1 floats; firmware ignores it in test mode) |
| Emitter | E3 resistor **39 Ω** instead of 22 Ω: ≈ 77–85 mA pulses at 4.7–5.0 V |
| Photodiode | BPW34 cathode → 3V3; anode → **GPIO 2** (J3-5) and 1 kΩ → GND |
| Keep current low | USB gives ≈ 500 mA: strip at low brightness or unplugged, amp volume low, precision emitter off |

## Checks done (December 20)
- **Pins:** every GPIO above matches [pinmap.md](../pinmap.md) (1, 2, 4–18, 42 and the J1/J3 header positions). None of 0, 3, 19, 20, 35–37, 45, 46 is used; 38/48 and 43/44 are left free. V1-only pins (21, 39, 40, 41, 47) aren't wired yet.
- **Values:** all plan §5 values present: emitter NPN + 220 Ω + 22 Ω ½ W, 10 k pull-downs on every transistor drive (both emitters and the laser), 2N3904 + 1 k laser, 100 Ω + 4.7 µF per receiver, HCT125 + 330 Ω + 1000 µF, 1 kΩ trigger pull-up, 100 k / 33 k + 100 nF sense, 470 µF + 100 nF buck output, 39 Ω and BPW34 + 1 k on the rig.
- **Arithmetic:** sense 8.4 × 33/133 = 2.08 V (< 2.9 V ADC limit at 12 dB); emitter (5 − 1.45 − 0.3)/22 = 148 mA (TSAL6100 peak 200 mA); rig (4.7…5.0 − 1.4 − 0.3)/39 = 77–85 mA (< 100 mA continuous); laser base 2.6 mA for ≤ 30 mA load (β ≈ 12, saturated); TSOP output pulls up to its own filtered 3.3 V (safe for GPIO).
- **Datasheet pinouts used:** TSOP38256, SN74HCT125N, TSAL6100, 2N4401/2N3904 (onsemi) from [specs.md](../specs.md).

## Depends on unverified parts (check on arrival)
| Item | Risk | Check |
|---|---|---|
| Clone ESP32 header order | Every J1/J3 position above assumes the official DevKitC-1 v1.0 layout | Compare silkscreen to specs.md before wiring |
| Clone 5V pin diode | Back-feed to USB; rig relies on USB 5 V reaching the 5V pin | Diode test VBUS → 5V pin, nothing plugged in |
| BMS cutoffs | Over-discharge trip may be above or below the 7.0 V soft cutoff | Bench supply per cell, find trip points |
| BMS ⊕ = 8.4V pad | Assumed low-side switching | Continuity ⊕ ↔ 8.4V |
| Charger BM referenced to P− | The charger's B− sits on P− (after the BMS FETs) while BM goes straight to the cells. Fine while the BMS conducts; if the BMS trips during a charge, B− floats and the BM input sees an odd voltage. Plan §5 wiring; never confirmed with an IP2326 datasheet | Read the IP2326 datasheet or board schematic; test the offset-cell charge (specs.md) and a charge with the BMS tripped, at low current |
| Charger NTC pad | Unknown whether open is allowed or the board expects 10 k | Look for a fitted 10 k on the board; if charge won't start with NTC open, fit 10 k to GND |
| Laser current and internal resistor | 47 Ω may be far off; no resistor in the module would overdrive it at 5 V | Measure current at 5 V through 100 Ω first, then step down |
| MAX98357A clone SD resistor | Amp may be on (hiss) from reset until GPIO 14 is driven | Measure SD voltage with VIN = 5 V |
| Mini560 dropout | 7 V cutoff assumes ≥ 2 V dropout | Buck sweep test (specs.md) |
| WS2812B data threshold | Buffer kept because the batch is unknown | None needed |
