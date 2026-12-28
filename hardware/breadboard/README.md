# Breadboard layouts

Hole-by-hole layouts for one gun, one drawing per hardware phase in [plan §10](../../docs/plan.md#10-stages). Both guns are wired the same. Circuits and IDs (E1, R4, B2) come from the [wiring tables](../wiring/README.md), pins from the [pin map](../pinmap.md). Nothing here has been built yet.

| Phase | Adds |
|---|---|
| [0](#phase-0-board-bring-up) | Nothing to wire |
| [1](#phase-1-ir-link) | Rails, beam emitter, gun receiver |
| [2](#phase-2-inputs-and-full-game) | Trigger, buttons, receivers 2 and 3 |
| [3](#phase-3-feedback) | LED strip buffer, amp, laser, photodiode |
| [4](#phase-4-battery-power) | 5 V from the buck, battery sense, 22 Ω emitter resistor |
| [5](#phase-5-optics-and-range) | Lens mount only |

## The unit
- **Boards:** two 830s of the same model, joined side by side by their tabs. Take one of the two touching power rails off, so one rail pair is left in the middle.
- **Orientation:** row 1 is the USB end, and rows count away from it. Hold the unit with row 1 at the top: board **L** is left, board **R** is right, and column a is leftmost on both.
- **Hole names:** `L-g28` is board L, column g, row 28. `M+ rail, row 25` is the hole beside row 25; any free hole in the same rail works too.
- **Rails:** L+ and R+ are 5 V, **M+ is 3V3**, and L−, M− and R− are ground. Follow the red and blue lines printed on your boards if their order differs from the drawing. Never bridge 5 V to 3V3.
- **ESP32:** pins in rows 1–22, USB ports off the row 1 end. Left pins go in L-h. Right pins go in R-b if the pin rows are 0.9″ apart, or R-c if 1.0″. Its wires always use L-f and R-e, one per pin, so both widths work.
- **Facing the other unit:** the IR parts point off the **right edge**. Turn the second unit 180° so the right edges face each other 20–50 cm apart, then slide it until row 37 of one unit is opposite row 61 of the other. Each emitter then faces the other unit's gun receiver, and the USB cables stay out of the beam.
- **Buttons and trigger** are on the left edge, at the USB end, away from the IR parts.
- **Reserved:** the pale outline (Q2, LED2, E6–E10, GPIO 5) is the precision emitter. Leave it empty until late in the MVP.

IDs ending in `w` are the wires that bring that ID's signal to its part. `V1`, `G1` and `G2` join the rails. `PD` is the bench-rig photodiode.

## Before phase 1
Do these before plugging anything in:
1. **ESP32 labels:** compare the printed pin names with the drawing, on both sides. If any differ, stop: every GPIO wire depends on them.
2. **ESP32 width:** check that it sits in L-h and R-b (or R-c) with L-f and R-e uncovered.
3. **Rails:** meter each rail from row 3 to row 61; expect under 1 Ω. If a rail is split in the middle, bridge row 31 to row 34 on that rail, on every rail that is split.
4. **Transistors:** confirm E-B-C on each one with the meter. Other makers differ from onsemi.

## Phase 0: board bring-up
No wiring. Run the bare boards on USB, not on the breadboard. Check the width and labels above while they're out.

## Phase 1: IR link
![Phase 1 layout](phase-1.svg)

<!-- table 1 -->
| ✓ | ID | From | To | Part or color | Note |
|---|---|---|---|---|---|
| ☐ | P13 | R-e2 | R+ rail, row 3 | red wire | ESP32 5V (J1-21) |
| ☐ | P14a | R-e1 | R− rail, row 3 | black wire | ESP32 GND (J1-22) |
| ☐ | P14b | L-f22 | M− rail, row 25 | black wire | ESP32 GND (J3-1) |
| ☐ | P15 | R-e22 | M+ rail, row 25 | orange wire | ESP32 3V3 (J1-1) |
| ☐ | V1 | R+ rail, row 61 | L+ rail, row 61 | red wire | 5 V to the left rail |
| ☐ | G1 | R− rail, row 61 | M− rail, row 59 | black wire | Join grounds |
| ☐ | G2 | M− rail, row 60 | L− rail, row 61 | black wire | Join grounds |
| ☐ | Q1 | C R-d37, B R-d38 | E R-d39 | 2N4401 | Flat side toward column e |
| ☐ | E1 | R-c42 | R-c38 | 220 Ω | Base resistor |
| ☐ | E2 | R-b38 | M− rail, row 37 | 10 kΩ | Pull-down |
| ☐ | E5 | R-a39 | M− rail, row 39 | black wire | Emitter to GND |
| ☐ | E1w | R-e19 | R-e42 | yellow wire | GPIO 4 (J1-4) |
| ☐ | E4 | R-e37 | R-f37 | white wire | Collector to LED cathode |
| ☐ | LED1 | K R-j37 | A R-j36 | TSAL6100 | Flat / short lead = K. Bend to point right |
| ☐ | E3 | R-g32 | R-g36 | 39 Ω | Emitter current |
| ☐ | E3w | R-j32 | R+ rail, row 33 | red wire | +5V to the resistor |
| ☐ | RX1 | VS R-j60, GND R-j61 | OUT R-j62 | TSOP38256 | Dome faces right |
| ☐ | R1w | M+ rail, row 60 | R-a60 | orange wire | 3V3 to the filter |
| ☐ | R1 | R-c60 | R-f60 | 100 Ω | Supply filter |
| ☐ | R2 | + R-h60 | - R-h61 | 4.7 µF | Stripe = − |
| ☐ | R3 | R-g61 | M− rail, row 61 | black wire | Receiver GND |
| ☐ | R4 | R-e17 | R-g62 | blue wire | GPIO 6 (J1-6) |
<!-- end -->

**Meter checks: USB unplugged, ESP32 out of the breadboard**

| Measure | Expect |
|---|---|
| R+ to L+; R− to M−; M− to L− | Under 1 Ω |
| R+ to R−; M+ to M−; R+ to M+ | No short (R2 charges, so M+ climbs) |
| R-g32 to R-g36 | 39 Ω |
| R-e19 to R-b38 | 220 Ω |
| R-b38 to M− | About 10 kΩ (lower if the meter turns the transistor on; swap the probes) |
| M+ to R-h60 | 100 Ω |
| R2 stripe | On row 61 |

Fit the ESP32 and plug in USB. R+ should read about 4.6–5.1 V and M+ 3.3 V. If R+ reads near 0 V, this clone doesn't pass USB 5 V to its 5V pin: stop and look for an "IN-OUT" solder jumper.

## Phase 2: inputs and full game
![Phase 2 layout](phase-2.svg)

<!-- table 2 -->
| ✓ | ID | From | To | Part or color | Note |
|---|---|---|---|---|---|
| ☐ | RX2 | VS R-j56, GND R-j57 | OUT R-j58 | TSOP38256 | Dome faces right |
| ☐ | R5w | M+ rail, row 55 | R-a56 | orange wire | 3V3 to the filter |
| ☐ | R5a | R-c56 | R-f56 | 100 Ω | Supply filter |
| ☐ | R5b | + R-h56 | - R-h57 | 4.7 µF | Stripe = − |
| ☐ | R5c | R-g57 | M− rail, row 57 | black wire | Receiver GND |
| ☐ | R5 | R-e16 | R-g58 | green wire | GPIO 7 (J1-7) |
| ☐ | RX3 | VS R-j52, GND R-j53 | OUT R-j54 | TSOP38256 | Dome faces right |
| ☐ | R6w | M+ rail, row 52 | R-a52 | orange wire | 3V3 to the filter |
| ☐ | R6a | R-c52 | R-f52 | 100 Ω | Supply filter |
| ☐ | R6b | + R-h52 | - R-h53 | 4.7 µF | Stripe = − |
| ☐ | R6c | R-g53 | M− rail, row 53 | black wire | Receiver GND |
| ☐ | R6 | R-e15 | R-g54 | purple wire | GPIO 15 (J1-8) |
| ☐ | T1 | L-h25 | M+ rail, row 27 | 1 kΩ | Trigger pull-up |
| ☐ | T1w | R-e14 | L-j25 | white wire | GPIO 16 (J1-9) |
| ☐ | T2 | Microswitch COM | L-f25 | white wire | GPIO 16 to COM |
| ☐ | T3 | Microswitch NO | L− rail, row 25 | black wire |  |
| ☐ | SW1 | 1 L-g28, 2 L-d28 | 3 L-g30, 4 L-d30 | Shield | 12 mm tactile. Legs 1 (signal) and 4 (GND) are used |
| ☐ | B1 | R-e13 | L-j28 | blue wire | GPIO 17 (J1-10) |
| ☐ | B1g | L-a30 | L− rail, row 30 | black wire | Shield button to GND |
| ☐ | SW2 | 1 L-g33, 2 L-d33 | 3 L-g35, 4 L-d35 | Reload | 12 mm tactile. Legs 1 (signal) and 4 (GND) are used |
| ☐ | B2 | R-e12 | L-j33 | yellow wire | GPIO 18 (J1-11) |
| ☐ | B2g | L-a35 | L− rail, row 35 | black wire | Reload button to GND |
| ☐ | SW3 | 1 L-g38, 2 L-d38 | 3 L-g40, 4 L-d40 | Mode | 12 mm tactile. Legs 1 (signal) and 4 (GND) are used |
| ☐ | B3 | R-e11 | L-j38 | green wire | GPIO 8 (J1-12) |
| ☐ | B3g | L-a40 | L− rail, row 40 | black wire | Mode button to GND |
| ☐ | SW4 | 1 L-g43, 2 L-d43 | 3 L-g45, 4 L-d45 | Laser | 12 mm tactile. Legs 1 (signal) and 4 (GND) are used |
| ☐ | B4 | R-e8 | L-j43 | purple wire | GPIO 9 (J1-15) |
| ☐ | B4g | L-a45 | L− rail, row 45 | black wire | Laser button to GND |
<!-- end -->

**Buttons:** legs 0.5″ apart straddle the center gap, legs 0.2″ apart run along the rows. Only two diagonal legs are wired, so it works whichever pair is joined inside.

**Meter checks: USB unplugged, ESP32 out**

| Measure | Expect |
|---|---|
| L-j28, L-j33, L-j38, L-j43 to L− | Open; under 1 Ω with that button pressed |
| L-j25 to M+ | 1 kΩ |
| L-j25 to L− | Open; under 1 Ω with the trigger pulled. If reversed, you're on the NC terminal |
| M+ to R-h52 and to R-h56 | 100 Ω each |
| R5b and R6b stripes | On rows 57 and 53 |
| R+ to R−; M+ to M−; R+ to M+ | No short |

## Phase 3: feedback
![Phase 3 layout](phase-3.svg)

<!-- table 3 -->
| ✓ | ID | From | To | Part or color | Note |
|---|---|---|---|---|---|
| ☐ | U1 | 1 L-f56, 2 L-f55, 3 L-f54, 4 L-f53, 5 L-f52, 6 L-f51, 7 L-f50 | 8 L-e50, 9 L-e51, 10 L-e52, 11 L-e53, 12 L-e54, 13 L-e55, 14 L-e56 | SN74HCT125N | Notch toward row 63 |
| ☐ | D1 | R-e7 | L-j55 | green wire | GPIO 10 (J1-16) |
| ☐ | D2 | L-j56 | M− rail, row 55 | black wire | Pin 1 (1OE) to GND |
| ☐ | D3 | L-b56 | L+ rail, row 58 | red wire | Pin 14 (VCC) to +5V |
| ☐ | D3c | L-a56 | L− rail, row 57 | 100 nF | Pin 14 to GND |
| ☐ | D4 | L-j50 | M− rail, row 49 | black wire | Pin 7 to GND |
| ☐ | D5-4 | L-j53 | M− rail, row 54 | black wire | Pin 4 (unused gate) to GND |
| ☐ | D5-5 | L-j52 | M− rail, row 52 | black wire | Pin 5 (unused gate) to GND |
| ☐ | D5-9 | L-a51 | L− rail, row 51 | black wire | Pin 9 (unused gate) to GND |
| ☐ | D5-10 | L-a52 | L− rail, row 52 | black wire | Pin 10 (unused gate) to GND |
| ☐ | D5-12 | L-a54 | L− rail, row 54 | black wire | Pin 12 (unused gate) to GND |
| ☐ | D5-13 | L-a55 | L− rail, row 55 | black wire | Pin 13 (unused gate) to GND |
| ☐ | D6 | L-h54 | L-h60 | 330 Ω | Pin 3 (1Y) to strip data |
| ☐ | D6w | Strip DIN | L-f60 | green wire | First LED, arrow end |
| ☐ | D7 | Strip +5V | L+ rail, row 59 | red wire | 1000 µF across the strip's own pads, + to +5V |
| ☐ | D8 | Strip GND | L− rail, row 59 | black wire |  |
| ☐ | AMP | LRC R-j6, BCLK R-j7, DIN R-j8, GAIN R-j9 | SD R-j10, GND R-j11, VIN R-j12 | MAX98357A | Speaker terminal to the right; GAIN open |
| ☐ | A1 | R-e6 | R-g7 | blue wire | GPIO 11 (J1-17) |
| ☐ | A2 | R-e5 | R-g6 | yellow wire | GPIO 12 (J1-18) |
| ☐ | A3 | R-e4 | R-g8 | purple wire | GPIO 13 (J1-19) |
| ☐ | A4 | R-e3 | R-g10 | white wire | GPIO 14 (J1-20) |
| ☐ | A5 | R-g12 | R+ rail, row 15 | red wire | Amp VIN |
| ☐ | A6 | R-h11 | R− rail, row 15 | black wire | Amp GND |
| ☐ | Q3 | C R-d25, B R-d26 | E R-d27 | 2N3904 | Flat side toward column e |
| ☐ | L1 | R-c30 | R-c26 | 1 kΩ | Base resistor |
| ☐ | L2 | R-b26 | M− rail, row 27 | 10 kΩ | Pull-down |
| ☐ | L5 | R-a27 | M− rail, row 28 | black wire | Emitter to GND |
| ☐ | L1w | L-f17 | R-a30 | yellow wire | GPIO 42 (J3-6) |
| ☐ | L3 | R-g27 | R+ rail, row 27 | 47 Ω | Laser dimming: raise to dim |
| ☐ | L3w | Laser red (+) | R-f27 | red wire |  |
| ☐ | L4 | Laser black/blue (−) | R-e25 | black wire | Collector |
| ☐ | PD | K R-j48 | A R-j50 | BPW34 | Sensitive face to the right. One unit only |
| ☐ | PD1 | R-i48 | M+ rail, row 49 | orange wire | Cathode to 3V3 |
| ☐ | PD2 | L-f18 | R-g50 | blue wire | GPIO 2 (J3-5) |
| ☐ | PD3 | R-c50 | R-f50 | 1 kΩ | Photodiode load |
| ☐ | PD3w | R-a50 | M− rail, row 51 | black wire | Load to GND |
<!-- end -->

- **Photodiode:** only one BPW34 was ordered. Fit PD, PD1, PD2, PD3 and PD3w on one unit only.
- **Off the breadboard:** the 1000 µF capacitor goes on the strip's own pads, + to +5V. The speaker goes to the amp's terminal (A8); never ground either speaker wire.
- **Laser:** fit 100 Ω as L3 first, measure the current, then step down toward 47 Ω. Never aim it at faces.
- **Amp:** solder its header so the board lies flat, with the speaker terminal off the right edge. It covers rows 6–12 of R-i and the right rails.
- **USB limit:** about 500 mA. Keep brightness and volume low.

**Meter checks: USB unplugged, ESP32 out**

| Measure | Expect |
|---|---|
| Amp labels | LRC at row 6 down to VIN at row 12. If yours differ, move A1–A6 to match the labels |
| U1 notch | Toward row 63, pin 1 at L-f56 |
| L-e56 to L+; L-f50 to M− | Under 1 Ω |
| L-f56, f53, f52 to M−; L-e51, e52, e54, e55 to L− | Under 1 Ω |
| L-f54 to L-f60 | 330 Ω |
| R-b26 to M− | About 10 kΩ, as in phase 1 |
| R-f27 to R+ | The L3 value |
| PD, diode test | Conducts with red on A (R-j50) and black on K (R-j48), not the other way |
| R+ to R−; M+ to M−; R+ to M+ | No short (capacitors make the reading climb) |

## Phase 4: battery power
![Phase 4 layout](phase-4.svg)

**Unplug USB first, and never have the battery and USB connected together.** The cells, BMS, charger, fuse, switch and buck stay off the breadboard, wired as in [wiring §1](../wiring/README.md#1-power-side-powersvg). The 470 µF and 100 nF (P11) go on the buck's output pads.

<!-- table 4 -->
| ✓ | ID | From | To | Part or color | Note |
|---|---|---|---|---|---|
| ☐ | E3 | R-g32 | R-g36 | 22 Ω ½ W | Emitter current |
| ☐ | P11 | Buck OUT+ | R+ rail, row 60 | red wire | Thin solid tail. Run flat off the row 63 end |
| ☐ | P12 | Buck OUT− | R− rail, row 60 | black wire | Thin solid tail. Run flat off the row 63 end |
| ☐ | S1w | Switched pack | L-a10 | red wire | From buck IN+. Up to 8.4 V: touches nothing else |
| ☐ | S1 | L-d10 | L-d16 | 100 kΩ | Divider top |
| ☐ | S2 | L-c16 | L− rail, row 15 | 33 kΩ | Divider bottom |
| ☐ | S3 | L-a16 | L− rail, row 17 | 100 nF | ADC filter |
| ☐ | S4 | L-f19 | L-e16 | yellow wire | GPIO 1 (J3-4) |
<!-- end -->

- **E3:** pull the 39 Ω and fit 22 Ω ½ W in the same holes.
- **P11 and P12:** the buck sits past the row 63 end ([plan §13](../../docs/plan.md#13-cad)). Run both wires flat toward it, below the receiver domes. 18 AWG wire is too thick for breadboard holes. Solder a short tail of 22 AWG solid wire or a header pin to each. The same goes for the strip's 20 AWG (D7, D8) if it's tight.

**Checks, in order**

| Step | Expect |
|---|---|
| Buck alone, not connected to the breadboard, switch on | 5.0 V, OUT+ positive |
| Switch off, cells out: R-g32 to R-g36 | 22 Ω |
| L-a10 to L-d16 | 100 kΩ |
| L-d16 to L− | About 33 kΩ, once S3 charges |
| R+ to R−; M+ to M−; R+ to M+ | No short |
| **ESP32 out, S4 not fitted**, cells in, switch on: L-d16 to L− | Pack voltage ÷ 4.03: 2.08 V at 8.4 V. Above 2.9 V, stop |
| R+ to R−, ESP32 still out, switch on | 5.0 V |
| Switch off, fit S4 and the ESP32, switch on | R+ 5.0 V, M+ 3.3 V |

## Phase 5: optics and range
No wiring changes. The beam lens mount goes in front of LED1, off the right edge at rows 36–37. If the mount holds the LED away from the board, extend its leads from R-j36 (A) and R-j37 (K) with a twisted pair. The precision LED sits only 0.6″ away, closer than the two lenses' radii added together, so at least one of the two will need extended leads.

## Depends on unverified parts

| Part | Assumed | If different |
|---|---|---|
| ESP32 header order | DevKitC-1 v1.0 | Every GPIO wire moves. Fix `specs.md` and `layout.py`, then redraw |
| ESP32 row spacing | 0.9″ or 1.0″ | Any other width needs a new layout |
| Middle spacing, L-j to R-a | 0.6″, estimated from a photo | Decides R-b or R-c for the ESP32's right pins |
| ESP32 antenna end | Clear of the parts from row 25 on | Lift the board on a header, or move P14b and P15 down their rails |
| Rail holes | Groups of five: rows 3–7, 9–13 … 57–61, unbroken | Use the nearest free hole; bridge splits as above |
| Amp pin order and size | Adafruit's: LRC, BCLK, DIN, GAIN, SD, GND, VIN; 0.7″ × 0.75″ | Move A1–A6 to the labels |
| Buttons | Legs 0.5″ × 0.2″, body 12 mm | Bend the legs, or put them on short wires |
| Microswitch | Terminals too big for a breadboard, has an NO contact | Solder leads to it. If it has only NC, use NC and change the firmware's saved trigger setting |
| BPW34 | Leads 0.2″ apart, bent so it faces right | Swap K and A if the diode test says so |
| 4.7 µF capacitors | Leads 0.1″ apart, body 5 mm or less | Bend the leads |

## Regenerating
[layout.py](layout.py) holds the one layout every phase shares. [check.py](check.py) stops on two leads in a hole, a hidden hole, a second wire on an ESP32 pin, bad lead spacing, or any net that differs from the wiring tables. [draw.py](draw.py) runs that check, then writes the drawings and the tables above.

```bash
python hardware/breadboard/draw.py
```
