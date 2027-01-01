# Part specs

Specs that matter to our design, one section per part in [plan §11](../docs/plan.md#11-parts). Compiled December 20, 2026.

**Confidence tags**
- `datasheet`: manufacturer datasheet (linked; PDFs are not committed).
- `listing`: AliExpress listing title or option text.
- `listing image`: read from the listing's Description section or product/option photos (December 20 re-check).
- `cross-checked`: two independent sources agree.
- `UNVERIFIED`: not confirmed; the test to run on arrival is given.

**Limits of this pass (read first)**
- Module specs were re-checked on December 20 by reading each listing's Description section and photos. Where a listing gave no figure, the value stays `UNVERIFIED` with a test.
- The ESP32 listing now shows "unavailable in your location", so its images, description and Q&A could not be read. Clone details are `UNVERIFIED`.
- `datasheet` values were recorded from the linked documents without a page-by-page re-read this session. Re-check each against the PDF at the schematic review gate (plan §9).

---

## ESP32-S3 board (clone "ESP32-S3-DevKitC-1", N16R8, "solderless")

Source docs: [DevKitC-1 user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html) · [ESP32-S3 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf) · [WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [listing](https://www.aliexpress.com/item/3256806551646045.html) (unreadable)

### Headers (official DevKitC-1 layout, 2 × 22 pins) — `datasheet`; clone match `UNVERIFIED`
| Pin | J1 (left) | J3 (right) |
|---|---|---|
| 1 | 3V3 | GND |
| 2 | 3V3 | 43 (U0TXD) |
| 3 | RST (EN) | 44 (U0RXD) |
| 4 | 4 | 1 |
| 5 | 5 | 2 |
| 6 | 6 | 42 |
| 7 | 7 | 41 |
| 8 | 15 | 40 |
| 9 | 16 | 39 |
| 10 | 17 | 38 |
| 11 | 18 | 37 ⛔ |
| 12 | 8 | 36 ⛔ |
| 13 | 3 ⛔ strap | 35 ⛔ |
| 14 | 46 ⛔ strap | 0 ⛔ strap / BOOT |
| 15 | 9 | 45 ⛔ strap |
| 16 | 10 | 48 (RGB LED, v1.0) |
| 17 | 11 | 47 |
| 18 | 12 | 21 |
| 19 | 13 | 20 ⛔ USB D+ |
| 20 | 14 | 19 ⛔ USB D− |
| 21 | 5V | GND |
| 22 | GND | GND |

### Pins to avoid — `datasheet`
| Pins | Why |
|---|---|
| 26–32 | SPI flash/PSRAM; not broken out |
| 33–37 | Octal flash/PSRAM on R8 modules (35–37 broken out, must stay unused). N8R2 (quad PSRAM) frees them, but the firmware must run on both, so never use |
| 0, 3, 45, 46 | Strapping (boot mode, JTAG source, VDD_SPI voltage, ROM log). 45 must be low at boot on 3.3 V-flash modules |
| 19, 20 | Native USB |
| 43, 44 | UART0 to the USB-UART chip; usable but shared with flashing/console |
| 48 or 38 | Onboard RGB LED (WS2812-type). Official v1.0 = 48, v1.1 = 38. Clones usually copy v1.0 (48): `UNVERIFIED — check silkscreen; blink both pins with a test sketch` |

- ADC: use ADC1 only (GPIO 1–10); ADC2 conflicts with Wi-Fi. Battery sense goes on ADC1. `datasheet`
- GPIO is 3.3 V only, not 5 V tolerant. `datasheet`

### Power and USB
| Item | Value | Tag |
|---|---|---|
| USB ports | Two USB-C: "USB" = native USB (GPIO 19/20); "UART"/"COM" = USB-UART bridge (CP2102N on official; clones often CH343P or CH340) | official `datasheet`; clone chip `UNVERIFIED — read the chip marking` |
| 5V pin | Tied to USB 5 V. Official board has diodes between each USB VBUS and the 5V rail; clones may omit them or bridge them with an "IN-OUT" solder jumper | `UNVERIFIED — with nothing plugged in, measure diode drop USB VBUS → 5V pin` |
| 3V3 LDO | Official: SGM2212-3.3 (800 mA). Clones commonly AMS1117-3.3 (1 A, ~1.1 V dropout) | `UNVERIFIED — read the regulator marking` |
| 3.3 V budget | ESP32-S3 Wi-Fi TX peaks ~350 mA; receivers ~1.5 mA total. Either LDO is fine | `datasheet` |
| Headers | "Solderless" = headers supplied loose; solder them | `listing` (option name) |

**Risk:** if the clone's 5V pin has no diode, feeding 5 V from the buck while USB is plugged in back-feeds the laptop port. Plan rule "unplug the battery whenever a dev board is on USB" covers it; keep it.

---

## MAX98357A I2S amp breakout

Source: [MAX98357A datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf) · [Adafruit breakout guide](https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp) · [listing](https://www.aliexpress.com/item/3256807442706139.html) Description text

| Item | Value | Tag |
|---|---|---|
| Pins | LRC, BCLK, DIN, GAIN, SD, GND, VCC (listing names them; same as Adafruit) | `listing image` + `datasheet` = `cross-checked` |
| Supply | 2.5–5.5 V (run from 5 V rail) | `cross-checked` (listing + datasheet) |
| Logic inputs | 3.3 V-compatible (VIH 1.3 V) | `datasheet` |
| Output | 3.2 W into 4 Ω, 1.8 W into 8 Ω, both at 10% THD; ~2.5 W at 1% THD | `cross-checked` (listing + datasheet) |
| Sample rate | 8–96 kHz; no MCLK needed | `cross-checked` |
| Supply current at full power | ≈ 0.75 A average, higher instantaneous peaks | derived (3.2 W / ~85% eff / 5 V) |
| GAIN pin | 3/6/9/12/15 dB selectable (listing). Datasheet: GND 12 dB · VIN 6 dB · open 9 dB (default) · 100 k to GND 15 dB · 100 k to VIN 3 dB | `cross-checked` |
| SD pin | Pull low = shutdown (listing). Datasheet: < 0.16 V off · 0.16–0.77 V (L+R)/2 · 0.77–1.4 V right · > 1.4 V left | `cross-checked`; clone's SD resistor value `UNVERIFIED — measure SD voltage with VIN = 5 V` |

Plan budget "speaker 0.8 A peak": OK at full volume; firmware volume cap is the fallback.

---

## IP2326 2S USB-C charger module

Source: [listing](https://www.aliexpress.com/item/3256806984628844.html), title "2S 3S Type-C USB BMS 15W 8.4V 12.6V 1.5A … Boost Module With Balanced Support", plus board photos (Description and option images). The listing has no spec table. Injoinic datasheet not read.

| Item | Value | Tag |
|---|---|---|
| Chip | IP2326 (marking visible in photos) | `listing image` |
| Topology | Boost (5 V USB-C → 8.4 V); 2.2 µH inductor ("2R2") | `listing` + `listing image` |
| Charge current / power | 1.5 A, 15 W | `listing` (title only) |
| Termination | 8.4 V (2S). Same board does 3S (12.6 V) when a resistor is removed and the pad shorted ("拆电阻,短接设置3串" silk); ships as 2S per the option photo | `listing image` |
| Input | 5 V USB-C, plus VIN/GND pads. Needs ~3 A from the source at full current (15 W / 5 V) | `listing image`; current `UNVERIFIED — USB meter` |
| Battery pads | Front edge: B+ … B− (with VSET, NTC between); back silk: **B−, BM, B+**. So a middle balance pad exists | `listing image` |
| Other pads | D (LED), NTC, G; back: LED, NTC, GND; RVV/ROV/ISET/VSET resistor sites | `listing image` |
| Balancing | "Balanced support" claimed; BM pad present; balance current not stated | `UNVERIFIED — charge a pair offset by ~0.1 V, watch the gap close` |
| NTC | Pad present; leave unconnected or fit 10 k per default (check board) | `UNVERIFIED` |

Charge time for a 4 Ah 40T pair at 1.5 A: about 3 h.

---

## 2S 20 A BMS, Balance version (HW-391)

Source: [listing](https://www.aliexpress.com/item/3256808264543263.html) Description text and photos.

| Item | Value | Tag |
|---|---|---|
| Board | "Balance" = **HW-391**, silk "20A 均衡充" (balanced charge), 48 × 20 × 3.4 mm. ("Standard" = HW-392, 45 × 15 mm) | `listing image` |
| Pads | **0V** (B−), **4.2V** (cell midpoint), **8.4V** (B+), and a separate **⊕ / ⊖** pair silked "充电/放电" (charge/discharge) = P+ / P− | `listing image` |
| Connection | "Connect 0V, 4.2V, 8.4V according to the diagram strictly"; first connection must be followed by a charge before output works | `listing image` |
| Discharge current | 20 A continuous (derate if poorly cooled) | `listing image` |
| Charge current | 10 A max | `listing image` |
| Charge voltage | 8.4–9.0 V | `listing image` |
| Balancing | Two "430" (43 Ω) bleed resistors; they heat while balancing during charge. ≈ 4.2 V / 43 Ω ≈ 0.1 A bleed | `listing image`; current derived |
| Overcharge / over-discharge cut | Not stated | `UNVERIFIED — bench supply on each cell, find trip points` |
| MOSFETs | 4 × P2003BDG-marked (NIKO-SEM) | `listing image` |

**Plan wiring check:** the board has ⊕/⊖ output pads, so plan §5's BMS P+ / P− wiring holds. ⊕ is probably the same node as 8.4V (low-side switching); confirm with a continuity check.

---

## Mini560 5 V buck

Source: [listing](https://www.aliexpress.com/item/3256806350819106.html) Description image (read by the owner, December 20) and option photos.

**We ordered "Mini560-5V 5pcs"**: the plain Mini560, not the PRO. The listing offers "Mini560PRO-5V" as a separate option, and the option photo shows the "4R7" inductor (plain Mini560). `listing image`

| Item | Mini560 (ours) | Mini560 PRO (not ours) | Tag |
|---|---|---|---|
| Input | 5.5–20 V, **≥ 2 V dropout → 5 V out needs ≥ 7 V in** | 7–32 V | `listing image` |
| Output current | < 5 A (4 A long-term with heat-sinking) | same | `listing image` |
| Switching / efficiency | 500 kHz synchronous; 99% max (claim) | 95% max | `listing image` |
| Efficiency, 5 V out, 12 V in | 91.76% at 1 A · 90.89% at 2 A · 88.50% at 3 A | — | `listing image` |
| Size | 29 × 18 × 5.4 mm | 33 × 18 × 5.4 mm | `listing image` |
| Pins | IN+ and IN− at one end, OUT+ and OUT− at the other. EN pad: high/open = on, low = off (open by default). Power LED unused unless its pad is shorted | same | `listing image` |

(The listing title's "6-30V" covers both variants; the variant table above governs.)

### Plan mismatch: low-battery sag (proposal, owner to decide)
The pack runs 6.0–8.4 V; plan §5 originally set the firmware soft cutoff at 6.4 V; **option A chosen December 20, 2026: soft cutoff 7.0 V.** With a 7 V minimum input, the 5 V rail sags below about **7.0 V pack (3.5 V per cell)**.

| Option | Effect | Cost |
|---|---|---|
| **A. Raise the soft cutoff to ~7.0 V (recommended start)** | Rail stays regulated for the whole run | Loses the 3.5 → 3.2 V/cell tail: roughly 8–12% of capacity at our 0.5–2 A pack current. Estimate from typical 21700 discharge curves; `UNVERIFIED` for 40T |
| B. Keep 6.4 V, accept sag | Rail drops toward ~4.4 V at 6.4 V pack (if dropout really is 2 V). ESP32 LDO and WS2812B mostly cope; MAX98357A runs to 2.5 V; IR emitter current falls (range drops) | Inconsistent shots and brightness late in a game |
| C. Swap to a buck-boost or lower-dropout buck | Regulated to 6 V | New part; V1 PCB decision |

Real dropout at our loads is probably below the 2 V "minimum" figure, so test before choosing. **Test on arrival:** bench supply into IN, sweep 8.4 → 6.0 V at 0.5 A and 2 A loads, log OUT. Set the cutoff at the pack voltage where OUT drops below ~4.75 V.

---

## WS2812B strip (1 m, 60/m, black PCB, IP30, 5 V)

Source: [WS2812B datasheet (classic)](https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf) · [listing](https://www.aliexpress.com/item/3256804103077154.html) Description ("WS2812 LED Strip" section)

| Item | Value | Tag |
|---|---|---|
| Supply | DC 5 V (listing); 3.5–5.3 V (datasheet) | `cross-checked` |
| Power | 18 W/m at 60 LEDs/m → 0.3 W per LED at full white → **60 mA per LED, 20 mA per color** | `listing image`; per-color derived. Matches plan's 20 mA budget |
| Chip | "Improved WS2812 IC" inside each 5050 LED (WS2812B), 1 IC per LED, every LED cuttable | `listing image` |
| Pitch / width | 16.6 mm, 10 mm FPC; pads +5V, Din/Do, GND | `listing image` |
| Data VIH | 0.7 × VDD = 3.5 V at 5 V (classic); newer V5 batches ~2.7 V. Batch unknown | `datasheet` (plan §5 already buffers with SN74HCT125N) |
| Idle current | ~0.5–1 mA per LED when dark (28 LEDs ≈ 15–30 mA always on) | common reports; `UNVERIFIED — measure` |

The listing's LED forward-voltage table (R 2.0–2.2 V, G/B 3.0–3.2 V) belongs to its WS2811 section, not ours.

---

## Red laser module (650 nm, 6 mm, 5 V)

Source: [listing](https://www.aliexpress.com/item/3256805779589745.html) Description text ("10pcs 5mW 650nm Red Laser Diode Module 5V").

| Item | Value | Tag |
|---|---|---|
| Supply | 5 V option ordered (3 V option also sold) | `listing` |
| Power / wavelength | 5 mW, 650 nm (Class 3R if true; never at faces) | `listing image` |
| Body | 6 mm copper tube, focus-adjustable sleeve (glued) | `listing image` |
| Leads | Red = +, black (blue in photos) = − | `listing image` |
| Built-in resistor | Not stated | `UNVERIFIED — look at the back` |
| Current | Not stated. Typically 20–30 mA at 5 V (plan assumes < 20 mA) | `UNVERIFIED — measure at 5 V` |

2N3904 with 1 kΩ base (≈ 2.5 mA base) saturates fine at 30 mA. Dim with the series resistor as planned.

---

## TSAL6100 IR LED (genuine, DigiKey)

Source: [Vishay TSAL6100](https://www.vishay.com/docs/81009/tsal6100.pdf)

| Item | Value | Tag |
|---|---|---|
| Wavelength / half-angle | 940 nm / ±10° | `datasheet` |
| IF continuous | 100 mA | `datasheet` |
| IFM peak | 200 mA (tp/T = 0.5, tp ≤ 100 µs) | `datasheet` |
| IFSM | 1.5 A (tp ≤ 100 µs) | `datasheet` |
| Vf | 1.35 V typ, 1.6 V max at 100 mA | `datasheet`, cross-checked with plan §5 |
| Pinout | Long lead anode; flat on the rim = cathode | `datasheet` |

Plan circuit check: (5 − 1.45 − 0.3) / 22 Ω ≈ 148 mA pulses, inside IFM. 22 Ω dissipates ≈ 0.24 W at 50% carrier duty: ½ W OK.

---

## TSOP38256 IR receiver (56 kHz)

Source: [Vishay TSOP382..](https://www.vishay.com/docs/82491/tsop382.pdf)

| Item | Value | Tag |
|---|---|---|
| Supply | 2.5–5.5 V (we use 3.3 V) | `datasheet` |
| Supply current | ≈ 0.35 mA | `datasheet` |
| Output | Active low, internal pull-up to VS (≈ 33 kΩ); 3.3 V safe for ESP32 | `datasheet` |
| Pinout (dome facing you, leads down) | 1 OUT · 2 GND · 3 VS | `datasheet` |
| Burst rules | Min burst ≥ 10 carrier cycles; gap after each burst ≥ 10–12 cycles; limited continuous burst time (AGC2 family) | `datasheet` — **firmware session must check frame timings against the datasheet's data-format table** |
| Supply filter | 33 Ω–1 kΩ + > 0.1 µF (plan uses 100 Ω + 4.7 µF) | `datasheet`, cross-checked with plan §5 |

---

## SN74HCT125N quad buffer

Source: [TI SN74HCT125](https://www.ti.com/lit/ds/symlink/sn74hct125.pdf)

| Item | Value | Tag |
|---|---|---|
| VCC | 4.5–5.5 V | `datasheet` |
| VIH / VIL | 2.0 V / 0.8 V (accepts 3.3 V logic) | `datasheet` |
| Output drive | ±6 mA at 4.5 V | `datasheet` |
| Pinout (DIP-14) | 1 1OE · 2 1A · 3 1Y · 4 2OE · 5 2A · 6 2Y · 7 GND · 8 3Y · 9 3A · 10 3OE · 11 4Y · 12 4A · 13 4OE · 14 VCC | `datasheet` |
| OE | Active low: tie used OE to GND. Tie unused A inputs to GND | `datasheet` |

---

## BPW34 photodiode (test rig)

Source: [Vishay BPW34](https://www.vishay.com/docs/81521/bpw34.pdf)

| Item | Value | Tag |
|---|---|---|
| Reverse voltage | 60 V max | `datasheet` |
| Active area | 7.5 mm² | `datasheet` |
| Spectral range / peak | 430–1100 nm / 900 nm | `datasheet` |
| Dark current | 2 nA typ at 10 V | `datasheet` |
| Capacitance | ~70 pF at 0 V, ~25 pF at 3 V | `datasheet` |
| Sensitivity at 650 nm | ~0.4 A/W | estimate (plan §15 assumption) |
| Pinout | Cathode marked on the package (check the mark, then confirm with the meter's diode test) | `datasheet` |

---

## Speaker (40 mm, 4 Ω, 3 W, "3W4R-4cm")

Source: [listing](https://www.aliexpress.com/item/3256807448645779.html) Description "Specifications" block and photos.

| Item | Value | Tag |
|---|---|---|
| Impedance / power | 4 Ω / 3 W (cone marked "4Ω 3W") | `listing image` |
| Diameter | 40 mm option ("4CM"); 50 mm also sold | `listing` |
| Sensitivity | "100 dB/W" (implausible for 40 mm; ignore) | `listing image`, low trust |
| Pack size | Price line reads "2 pcs, $1.00/pc": one unit = 2 speakers. The plan's "4 pcs" may mean 2 units or a 4-pc option | `UNVERIFIED — count on arrival` |

3 W rating ≈ amp's 3.2 W max: cap firmware volume slightly below full to protect the cone.

---

## Inline blade fuse holder

Source: [listing](https://www.aliexpress.com/item/3256802180051285.html) title and Description images.

| Item | Value | Tag |
|---|---|---|
| Rating | 32 V; waterproof cap | `listing` |
| Fuse size | "Standard" = ATC/ATO, 19 × 19 mm body, 5 mm blades | `listing image` |
| Wire | 16 AWG leads (option ordered) | `listing` |
| Fuse | 3 A standard blade, on hand | plan §11 |

---

## Lenses

| Lens | Spec | Tag |
|---|---|---|
| Beam: PMMA plano-convex 23 mm ([listing](https://www.aliexpress.com/item/3256803507484638.html)) | Focal ~24 mm (computed from drawing) | `UNVERIFIED — sun-focus test (plan §6)` |
| Precision: glass biconvex D40 F100 ([listing](https://www.aliexpress.com/item/3256804509504123.html)) | 40 mm, f = 100 mm | `listing`; measure |
| Sniper: glass plano-convex D50 F300 (same listing) | 50 mm, f = 300 mm | `listing`; measure |

---

## On-hand transistors

Sources: [onsemi 2N4401](https://www.onsemi.com/pdf/datasheet/2n4401-d.pdf) · [onsemi 2N3903/2N3904](https://www.onsemi.com/pdf/datasheet/2n3903-d.pdf)

| Spec | 2N4401 | 2N3904 |
|---|---|---|
| VCEO | 40 V | 40 V |
| IC max | 600 mA | 200 mA |
| hFE | 100–300 at 150 mA | 100–300 at 10 mA |
| VCE(sat) | 0.4 V at 150 mA / 15 mA; 0.75 V at 500 mA | 0.2 V at 10 mA; 0.3 V at 50 mA |
| PD | 625 mW | 625 mW |
| Pinout (TO-92 onsemi, flat face to you, leads down) | E B C | E B C |

**Emitter choice (January 1, 2027): 2N2222**, since the kits on hand hold no 2N4401. [Fairchild PN2222A](https://ee6131b.mit.edu/document/pn2222a.pdf): VCE(sat) 0.3 V max and hFE 100–300 at 150 mA, switch-off about 0.3 µs, E B C. S8050 is the backup (0.5 A or more; E B C in most datasheets). The P2N2222A variant is C B E. The kit parts are unbranded, so these ratings are an assumption.

All `datasheet`. On-hand parts may be other makers with different pinouts: **check each with the meter's hFE/diode test before soldering.**

Plan circuit check: 220 Ω from 3.3 V gives ≈ 11 mA base → forced β ≈ 13 at 148 mA: saturated (datasheet condition is β = 10). OK.

---

## Power budget check (plan §5)

| Load | Plan | From specs | Verdict |
|---|---|---|---|
| LEDs | 0.6 A | 28 × 1 color × 12–20 mA ≈ 0.34–0.56 A + idle | OK |
| Speaker | 0.8 A peak | ≈ 0.75 A at 3.2 W | OK |
| IR emitters | 0.15–0.3 A | 148 mA pulses, 50% duty | OK |
| ESP32 | 0.35 A | Wi-Fi TX peak ~0.35 A | OK |
| Laser | not listed | 20–30 mA | Add; negligible |
| **Total** | 2.5 A | ≈ 2.1–2.4 A | Within Mini560 3 A continuous |

Open risk: the Mini560 needs ≥ 7 V in (now listing-confirmed), not the current budget. See the Mini560 section for options.
