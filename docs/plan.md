# DIY laser tag — project plan

The single source of truth for the project. Record decisions, measurements and test results here. Everything in it is a starting point: adapt it as the project develops.

## 0. Now

**Status (December 20, 2026):** stage 0 done; parts ordered December 18 (arriving December 23 to January 6). Repo, plan, CLAUDE.md and toolchain set up.

### Next: before the parts arrive (now to about January 3)
**Claude (design):**
1. ~~ESP32 pin map~~ done: [`hardware/pinmap.md`](../hardware/pinmap.md), checked against the ESP32-S3 datasheet. Avoid:
   - GPIO 35–37 (the N16R8's octal PSRAM)
   - strapping pins 0, 3, 45 and 46
   - USB pins 19 and 20
   - flash pins

   The firmware must also run on N8R2 boards.
2. Wiring diagrams: one gun on the breadboard, and the power side (cells, BMS, charger, fuse, switch, buck).
3. Firmware skeleton: modules for IR, game state, inputs, lights, sound, laser and test mode, plus serial test commands. Game logic tested on the computer.
4. CAD: lens mounts first (focal lengths drive frame length), then the breadboard frame.
5. Check the power budget against the ordered parts' listings and datasheets.

**Owner (prep):**
- Gather the on-hand parts (section 11).
- Confirm you have a multimeter, solder and hookup wire (about 26 AWG for signals, 18–20 AWG for power).
- Measure the cells: pairs within about 0.05 V, none below about 3.0 V.
- Phone camera IR check: point a TV remote at the camera. If the LED flashes on screen, that camera can show the IR beam for focusing.
- M3 brass heat-set inserts and screws: on hand, so confirm the quantity.

After the parts arrive, follow the stage checklists (section 10) and hardware tests (section 12).

### Sessions
One Claude Code session per task, all in the sidebar section "laser-tag". Coordinator is the hub: planning, questions, handoffs. Each session updates its own row when it wraps up. Laptop first (flashing and bench tests need it); phone sessions for small planning, docs or CAD changes.

| Session | Purpose | Status | Outcome / handoff |
|---|---|---|---|
| Coordinator | Repo setup; planning hub | Ongoing | Repo, plan, CLAUDE.md, toolchain done Dec 20 |
| Part specs | `hardware/specs.md`: specs, pinouts, sources, confidence per part | Done, archived Dec 20 | Listings' specs are images; ESP32 listing unreadable (region-blocked). Re-checked from listing images Dec 20: Mini560 needs ≥ 7 V in, so soft cutoff raised to 7.0 V; BMS is HW-391 with P+/P− pads. Test list in §15 |
| Pin map | `hardware/pinmap.md` checked against the ESP32-S3 datasheet and `hardware/specs.md` | Done, archived Dec 20 | All 23 free header GPIOs used (V1 included); ST7789 CS/RST tied off. 38/48 reserved until the LED check. 10 k pull-downs on every transistor drive. Datasheet re-check Dec 20 (ESP32-S3 v2.2, WROOM-1 v1.8): all facts confirmed with page refs, no pin changes; GPIO 39 has a reset pull-up (screen MOSI, harmless). Next: wiring diagrams |
| Wiring diagrams | Breadboard wiring for one gun and the power side, from `hardware/pinmap.md` and §5 | In progress | — |

---

## 1. Goal and key decisions

Build two breadboard guns that can shoot each other, then take them through these stages:
1. MVP: perfboard inside a printed toy-gun enclosure.
2. V1: custom PCB, wired vest and color screen.
3. V2: specialized guns and attachments.

Scale to four players after a working V1.

| Decision | Plan |
|---|---|
| Controller | ESP32-S3 (N16R8 boards; firmware must also run on N8R2). Wireless is available for V2 |
| Shots | IR LEDs behind lenses on a 56 kHz carrier. Beam emitter first; precision emitter added late in the MVP, before the V1 PCB. No IR laser, for eye safety |
| Aiming | Cheap 650 nm red laser, dimmed with a resistor and calibrated. Red dot sight deferred |
| Power | Two matched 21700 cells in series per gun → 5 V 3 A buck |
| Charging | IP2326 2S balance charger with its own USB-C port in each gun, from the MVP on |
| Teams | Red, green or blue; friendly fire off |
| Safety look | Bright housings that are obviously toys; play on private property |
| Budget | No hard cap. Buy the cheapest reasonable option with a high purchase count. Parts within 2–4 weeks: AliExpress and DigiKey, plus Taobao for the second set of guns |

## 2. Game design

Starting values, to be tuned after playtests. They all live in one firmware settings file, and every idea here can be changed.

| Rule | Starting value | From |
|---|---|---|
| Health | 100; red bar flashes at 20 or below. Regenerates 2/s, starting 5 s after the last hit (hypothesis) | MVP |
| Magazine | 100; green bar flashes at 20 or below | MVP |
| Reload | 3 s, by button at any time. No auto-reload when empty (hypothesis) | MVP |
| Shield | 100; blue bar flashes at 20 or below. Active while the button is held. Drains 5/s while active, continuously (not in whole-second steps). Hits from every weapon drain the shield instead of health (hypothesis) | MVP |
| Shield recharge | 5/s, starting 3 s after release | MVP |
| Shooting while shielded | Not allowed | MVP |
| Out of play | Health reaches 0. Every indicator on the gun flashes; no shooting or taking hits | MVP |
| Return to game | Chord (see Controls) after 10 s out; refills health, ammo and shield. No automatic return (hypothesis) | MVP |
| Power-on | Starts in the out state: pick a team, then join | MVP |

### Weapons (Mode button cycles; the speaker announces each one)

One weapon per emitter, so each plays differently because of its optics: easy-to-hit beams do less damage per hit. Ammo per shot = damage ÷ 5, so every full magazine holds about 500 damage. Close-range weapons kill fastest; long-range weapons pay for reach with fire rate.

| Weapon | Emitter / optics | Spot, sun range (model) | Damage | Shots/s | Ammo/shot | Shots/mag | Hits to take out | DPS | From |
|---|---|---|---|---|---|---|---|---|---|
| Assault Rifle | Beam, 23 mm / ~24 mm lens | 1.5 m at 10 m; ~18 m | 10 | 5 (full auto) | 2 | 50 | 10 (2 s) | 50 | MVP, from the start |
| Marksman Rifle | Precision, 40 mm / 100 mm lens | 0.8 m at 20 m; ~57 m | 35 | 0.5 | 7 | 14 | 3 | 17.5 | MVP, last step |
| Blaster (shotgun role) | No-lens IR LED array | Very wide; ~7 m | 25 | 2 | 5 | 20 | 4 (1.5 s) | 50 | V2 |
| Sniper Rifle | Precision, 50 mm / 300 mm lens | 0.3 m at 20 m; ~84 m | 50 | 0.2 | 10 | 10 | 2 | 10 | V2 |

- Values are hypotheses: retune after the range test (section 12) and the first playtest. A full shield doubles the hits needed.
- Mode switches between the emitters fitted; V2 attachments add or replace one.
- Later variants (late MVP or beyond): burst rifle, SMG, machine gun (beam, about 5 damage at 10 shots/s, smaller magazine).
- Shots carry a weapon code, not a damage value, so receivers know the weapon (scoreboard, sounds, healing and other special effects). The weapon code (3 bits) allows 8 weapons; 4 are used. Widening it is a firmware-session decision.

### Future ideas (not scheduled)
- **Scoreboard:** damage and kills per player, plus team kills.
- **Capture the flag:** a flag (a microcontroller with an IR receiver) needs 1,000 damage from the other team. To damage the flag, a player enters a mode where they can't hit other players and take extra damage (for example 2×).
- **Grenade:** a planted object. It deals damage to everyone near it when one team triggers it remotely, or when anyone shoots it.
- **Stations:** a reload station and a health/spawn station, replacing in-gun reload and the wait-to-return.
- **Classes:**
  - Medic: more shield and health. Heals teammates and brings them back into the game by shooting them; otherwise the return wait is long. Restricted weapons.
  - Marksman: the only class with the marksman and sniper rifles.
- **Regen mode** (after the MVP at the earliest): faster health regeneration, but no shield and no firing, extra damage taken, and a cooldown after leaving it so players can't flick in and out.
- **Ranks:** staying alive longer raises rank, from lieutenant to colonel, and unlocks weapons.

## 3. Controls

| Control | Part | Job |
|---|---|---|
| Power | KCD1 rocker | Cuts battery power |
| Fire | Microswitch behind a printed trigger (1 kΩ pull-up; NO or NC handled in firmware) | Shoot |
| Shield | Momentary, hold | Raise the shield |
| Reload | Momentary | Reload |
| Mode | Momentary | Cycle weapons |
| Laser | Momentary | Toggle the aim laser, at any time |

Button chords work only while out:
- **Shield + Mode, then release:** change team. The team changes on release, so pressing all three buttons never changes it by accident.
- **Shield + Mode + Trigger together:** return to game, once 10 s have passed.

All buttons except power are momentary and debounced in firmware. Better-quality switches are welcome.

## 4. Architecture

The gun holds all the logic and power. From V1 the vest only carries sensors.

```
GUN
  Inputs  ── trigger, shield, reload, mode, laser ─────────┐
  Sensing ── IR receivers ×3 (MVP: on the gun) ────────────┤
          ── battery sense (100k/33k divider) ─────────────┤
                                                           ▼
                                                       ESP32-S3
                                                           │
     ┌─────────────────┬──────────────────┬────────────────┼───────────────────┬──────────────────┐
     ▼                 ▼                  ▼                ▼                   ▼                  ▼
  Beam IR emitter  Precision IR      WS2812B strip     MAX98357A +         Aim laser        V1: vibration,
  (2N4401, MVP)    emitter (MVP)     via SN74HCT125N   4 Ω speaker         (2N3904)         ST7789 screen

  Power:  USB-C ─► IP2326 charger ─► BMS P+/P− ◄─ BMS ◄─ 2× 21700 (2S)
          BMS P+ ─► 3 A fuse ─► KCD1 switch ─► Mini560 5 V ─► 5 V loads + ESP32 5V pin
          ESP32 board 3.3 V ─► IR receivers

VEST (V1)
  1 receiver front + 1 receiver back ── breakaway cable (power + signals) ──► gun
```

V1 hypothesis: 1 receiver on the gun, plus the 2 on the vest.

## 5. Electronics

### Shot protocol
- 56 kHz carrier, sent and decoded with the ESP32-S3 RMT peripheral.
- Frame: team (2 bits), player (3 bits), weapon (3 bits) and a 4-bit checksum.
- The receiver looks up damage from the weapon code and ignores its own team.

### Power
- Pack: two 21700 cells in series, 6.0–8.4 V. Use cells of the same model and age, charged to the same level.
- Chain: cells → 2S BMS → 3 A blade fuse → KCD1 switch → Mini560 5 V 3 A buck.
  - The buck feeds the LEDs, emitters, amp, laser and the ESP32 5 V pin.
  - The receivers run on 3.3 V.
  - The regulated 5 V rail keeps lights at full brightness as the cells drain. It also means the IR emitters need only a transistor and a series resistor.
- Charging:
  - IP2326 2S charger in each gun, with its own USB-C port through the frame wall.
  - Charge with the gun switched off.
  - The ESP32's USB port cannot charge a 2S pack.
  - **Unplug the battery whenever a dev board is on USB.**
  - V1 may move a charger chip onto the PCB.
- Wiring:
  ```
  Cell 1 (−) ── BMS B−
  Cell 1 (+) ─┬─ Cell 2 (−) ── BMS BM ── charger middle (balance) pad
  Cell 2 (+) ── BMS B+

  BMS P+ ─┬─ charger B+
          └─ fuse ── power switch ── buck IN+
  BMS P− ─┬─ charger B−
          └─────────────────────────── buck IN−
  ```
  - The charger charges through the BMS (P+ and P−), so the BMS backs up overcharge protection.
  - The balance wire goes straight to the cell midpoint in thin wire (about 26 AWG). Main power uses 18–20 AWG.
  - Connect the cells last, usually B−, then BM, then B+. Check the listing.
- Roles:
  - IP2326: charging (CC/CV to 8.4 V), balancing during charge only.
  - BMS: over-discharge, short circuit, overcurrent, and backup overcharge.
  - Neither balances during use; matched cells don't need it.
- Firmware soft cutoff: shut down at about 7.0 V (3.5 V per cell), where the Mini560 still regulates (needs 7 V or more in) and before the BMS hard cutoff. Costs roughly 8–12% of capacity (estimate). Retune after the buck sweep test (section 15).
- Power budget, worst case on the 5 V side. **Unverified:** these are example values, still to be checked against the datasheets and listings of the parts actually ordered.

  | Load | Current at 5 V |
  |---|---|
  | LEDs | 0.6 A |
  | Speaker | 0.8 A peak |
  | IR emitters | About 0.15–0.3 A average while firing |
  | ESP32 | 0.35 A |
  | **Total** | **About 2.5 A** |

  - From the pack: about 2.4 A at 6 V, 1.7 A at 8.4 V. Normal play stays under 1 A.
  - The 3 A fuse is for shorts; 40T cells can deliver 35 A or more.
  - If the fuse blows on loud, bright moments at low battery, cut volume or brightness in firmware before moving to a 5 A fuse.

### Circuit values (checked against datasheets December 15)
| Circuit | Parts | Notes |
|---|---|---|
| IR emitter (each of 2) | 2N4401 or PN2222, 220 Ω base, 22 Ω ½ W series from the regulated 5 V | About 130–160 mA pulses. TSAL6100: 100 mA continuous, 200 mA peak at 50% duty with pulses ≤100 µs (ours are about 9 µs); Vf 1.35 V typ, 1.6 V max at 100 mA. 2N4401: 600 mA, Vce(sat) 0.4 V max at 150 mA. The 2N3904 (200 mA) is too close to its limit; common TO-92 MOSFETs don't fully turn on from 3.3 V |
| Bench rig emitter | Same transistor, 39 Ω | Lower current, for short range |
| Laser | 2N3904, 1 kΩ base, plus a series dimming resistor (start at 47 Ω, go up) | Module draws under 20 mA. Dim with the fixed resistor, never in firmware |
| IR receivers | 100 Ω + 4.7 µF on each receiver's supply | Vishay: 33 Ω–1 kΩ and >0.1 µF; filters buck switching noise |
| LED strip | One chained data line through an SN74HCT125N to 5 V, 330 Ω data resistor, 1000 µF 10 V across strip power | Classic WS2812B needs data at 0.7×VDD (3.5 V), newer batches 2.7 V. Our batch is unknown, so keep the buffer (TTL inputs, VIH 2 V, accept 3.3 V) |
| Battery sense | 100 k / 33 k divider + 100 nF at the ADC pin | A full 8.4 V pack reads 2.1 V; the ESP32-S3 ADC covers about 0–2.9 V at 12 dB |
| Triggers | Microswitch with 1 kΩ pull-up | Power-rated contacts are unreliable at tiny currents |
| Buttons | Internal pull-ups | |
| Photodiode (test rig) | BPW34 reverse-biased from 3.3 V, 1 kΩ load into an ADC pin | About 0.4 V per mW at 650 nm; 10 kΩ would saturate |
| Speaker amp | The breakout already has its supply capacitor | |
| Buck output | 470 µF 10 V + 100 nF | |

Common practice rather than datasheet values: the 330 Ω strip data resistor, the 1000 µF strip capacitor, and BPW34 sensitivity at 650 nm.

### LED layout: 28 per gun on one chained strip (2 of 30 spare)
| Segment | LEDs | Full brightness, one color |
|---|---|---|
| Health bar (red) | 5 | 100 mA |
| Shield bar (blue) | 5 | 100 mA |
| Ammo bar (green) | 5 | 100 mA |
| Team color, 4 per side, kept well apart from the bars | 8 | 160 mA |
| Muzzle ring (red flash on every shot) | 5 | 100 mA, flash only |
| **Total** | **28** | **460 mA steady (2.3 W), 560 mA during a flash (2.8 W)** |

- 20 mA per LED is a conservative upper bound; current WS2812B datasheets say 12 mA per color.
- Each LED's chip sets its own current, so full brightness is always in spec.
- Nothing shows white, which would triple the draw.
- Budget 0.6 A for LEDs. Measure the real figure when the strip arrives (section 12).

### Other outputs
| Item | Job | From |
|---|---|---|
| Speaker (MAX98357A I2S + 40 mm 4 Ω 3 W cone) | Shot, hit, reload, shield, out and weapon announcements | MVP |
| Aim laser (650 nm, 5 V module, 2N3904) | Aim point only; IR receivers can't register it. Calibrated with the photodiode and a reference pen laser. Never aim at faces | MVP |
| Vibration motor | Feel shots and hits | V1 |
| ST7789 2.0" 240×320 screen | Purpose to be decided (health, shield, ammo, team status) | V1, after the gun works without it |

### Perfboard rules (MVP)
- Socket everything so parts move to the PCB later: female header strips and round-pin sockets.
- Battery and speaker: screw terminals, or solder them to jumpers.
- Hot glue or zip ties against bumps.

## 6. Optics

### Model (verify before relying on new numbers)
- Spot size at distance L ≈ lens width + 3.7 mm × L / focal length. The 3.7 mm is the TSAL6100's virtual source diameter.
- On-axis intensity = source radiance × the filled lens area. Light caught comes from integrating the LED's beam profile (Gaussian, ±10° half-intensity) over the lens.
- TSAL6100 intensity scaled to 145 mA: 116 mW/sr minimum, 189 typical.
- TSOP382 threshold: 0.12 typical, 0.25 mW/m² max. The worst case is used.
- Sun range assumes bright sun makes receivers 10× less sensitive. This is an estimate, not a datasheet figure, and the weakest number in the model.
- Lens transmission: 90%.
- Sanity check: with no lens the model gives 22–27 m in the dark. That's consistent with Vishay's 45 m test distance using a TSAL6200 at 250 mA.

### Lenses (worst-case parts)
| Use | Lens (ordered) | Sun range | Spot |
|---|---|---|---|
| Beam emitter | Acrylic 23 mm, about 24 mm focal length (computed from the listing drawing; measure) | About 18 m | 0.3 m at 2 m, 1.5 m at 10 m, 3 m at 20 m |
| Precision emitter (MVP, late) | Glass biconvex 40 mm, 100 mm focal length | About 57 m | 0.8 m at 20 m, 1.9 m at 50 m |
| Sniper test (V2) | Glass plano-convex 50 mm, 300 mm focal length | About 84 m | 0.3 m at 20 m, 0.7 m at 50 m |

- Minimum useful lens width ≈ 0.35 × focal length (catches about 50%); about 0.7 × focal length catches about 90%.
- Range grows with the square root of brightness.
- A receiver registers hits outside the spot when the beam has range to spare, so close shots are easier than the spot size suggests.
- Barrel length ≈ focal length.

### Decided against
- **IR laser:** eye safety.
- **Red laser for hits:** receivers can't detect it.
- **Extra lenses at the same exit width** (condenser, condenser + longer end lens, beam expander): no range gain. Width × beam angle can't decrease (étendue), and a single lens is already at the limit for its width and spot size.
- **Several LEDs behind one lens:** separate spots side by side, no extra range.
- **Several LEDs, each with its own lens, aimed parallel:** about 1.7× range for 3 LEDs, same spot. Kept as a possible future option for a stronger beam.
- **What does add range at a given width:**
  - A brighter emitter. Possible V2 experiment: Osram SFH 4725AS, 1×1 mm chip, needs about 1 A pulses and an eye-safety calculation.
  - A wider exit, or a second barrel.
  - A telephoto pair (convex + concave) shortens a long tube; worth it only for the sniper.
- **No-lens emitter:** about 7 m in sun. Too short outdoors; fine indoors.

### Focusing
1. Measure each lens's real focal length by focusing sunlight to the smallest dot. Cheap lenses are often 5–10% off, which is more than the focus tolerance.
2. Focus tolerance (spot grows about 30%): about 1.3 mm for the beam lens, 2.8 mm for the 100 mm lens, 6.6 mm for the 300 mm lens.
3. The LED's light comes from inside the dome, a few mm behind the tip. Find that offset once with a short adjustable test mount; all TSAL6100s are the same. Alternatively, print fixed mounts with the LED about 2 mm short, plus 0.5 mm and 1 mm shims.
4. In a dim room, watch the spot on a wall 10 m away through an IR-sensitive phone camera and adjust for the smallest, sharpest spot. Then move the LED about 1 mm toward the lens for long-range focus (100 mm lens; less for shorter lenses).
5. Confirm with the BPW34 at 10 m: the focused position gives the highest reading.
6. Pass: spot within 20% of 0.4 m (100 mm lens) or 1.5 m (beam lens) at 10 m.

Alignment: a 0.5 mm sideways LED offset moves the 100 mm beam about 25 cm at 50 m. Make the aim-laser mount adjustable and align it to the measured IR spot.

## 7. Firmware

- One codebase for every gun. A weapon table sets damage, fire rate, ammo per shot and emitter.
- Modules (can change): IR link, game state, inputs, lights, sound, laser, test mode; vibration in V1.
- Game logic is pure and host-testable: it builds and runs its tests on the computer with no board.
- Real buttons and serial commands call the same code.
- **Test mode:** one firmware for bench and play, controlled by a saved setting. Change it over serial or with a button combination at power-on.
  - On: plays normally, prints one JSON line per event (hit, reload, shield and so on, with health, ammo, shield, team, light-bar values and the sound played), and accepts serial-simulated inputs (fire, reload, shield, mode, laser, team and return chords).
  - Off: ignores serial commands and prints nothing.
  - Cost: one check per event, not per loop.
- Low-battery soft cutoff at about 7.0 V (section 5).
- **Toolchain:** PlatformIO with the Arduino framework (`firmware/platformio.ini`).
  - `esp32s3` builds for the boards. It uses the default `esp32-s3-devkitc-1` config, which runs on both N16R8 and N8R2.
  - `native` runs the game-logic unit tests on the computer.
  - Pinned: platform `espressif32@9.0.0`, which brings Arduino-ESP32 core 4.0.0 (released November 2026). That core is new, so check that each library we add (LED strip, I2S audio) supports it. If they lag, fall back to an older platform pin.
  - Python tools are pinned in `environment.yml` (conda env `laser-tag`).

## 8. Automated bench testing

Claude Code, on the computer, flashes both boards over USB, runs the tests, reads serial output and fixes the firmware unattended, until something physical needs testing.

- **Rig:** two breadboard units facing each other, 20–50 cm apart, each on its own USB cable. No batteries. The IR LEDs run from USB 5 V through the 2N4401 with 39 Ω.
- **Simulated inputs:** serial commands for fire, reload, shield, mode, laser, and the team and return chords.
- **Tests:**
  - Host-side unit tests for game logic (`firmware/test/`, PlatformIO `native`).
  - A Python bench script (`test/`, pytest + pyserial) drives both boards and checks hits, damage, friendly fire, reload timing and respawn from their JSON output.

Checked by hand: buttons, visible LEDs, sound, range and sunlight.

## 9. Review gates

No stage closes until Claude has tried to break its own work and reported what it checked, what failed and what remains unverified.

| Stage | Checks before moving on |
|---|---|
| Spec and parts | Voltages, currents and pinouts against datasheets |
| Breadboard and MVP | Automated tests, plus fault cases: corrupt frames, simultaneous shots, resets, low battery |
| Schematic | Electrical rules check, pin-by-pin datasheet audit, power budget, boot and USB pins |
| Board layout | Design rules check, trace widths, footprints printed at 1:1 and checked against real parts |
| Before ordering | A second review by a fresh agent that did not do the design; the owner's sign-off |
| First board | Power rails checked on a current-limited supply before fitting a cell |

For the PCB, also get one outside human review, such as an electronics forum.

## 10. Stages

Each stage ends with an exit test that must pass before the next begins. Dates are targets. The stage 1 and 2 dates were set before the order went in (AliExpress arrives December 23 to January 4), so reset them when the parts arrive.

### 0. Spec and parts: done December 18, 2026
- [x] Confirm game rules and shot protocol
- [x] Check whether the 21700s are protected (they're unprotected, so a BMS is needed)
- [x] Order stage 1 parts (section 11)

### 1. Breadboard (original target Dec 27, 2026; to reset)
- [ ] Quick-test each part on arrival; measure every lens's real focal length with sunlight and update the CAD
- [ ] Build the bench rig and serial test script before adding game features
- [ ] Print a flat breadboard frame: a plate holding the breadboard, battery holder, buck, speaker and lens mounts, with the IR emitters and receivers at fixed heights so two rigs face each other
- [ ] Send and decode shots between two units
- [ ] Add health, ammo, shield, reload, return to game and team select
- [ ] Print standalone lens mounts (tube, lens seat, adjustable LED sled, bolt-on base), focus each lens and check LED current (section 12)

Exit test: 20 m hits outdoors in shade, with no false hits over 200 shots.

### 2. MVP (original target Jan 10, 2027; to reset)
Iterative: get the basic functions working first, then add lenses, more emitters and the remaining features. Everything below must be done before switching to the V1 PCB.

- [ ] Move to perfboard with sockets: modules and reusable parts plug in, wires use connectors
- [ ] Add the speaker, sound effects and the Assault Rifle on the beam emitter
- [ ] Add the aim laser and calibrate it (section 12)
- [ ] CAD and print a simple toy-gun enclosure: moving trigger on the microswitch, holes for all buttons, power switch and USB-C, light-bar windows, battery bay, lens-mount interface, and a cover held with M3 screws into brass heat-set inserts. A fit-test print comes first
- [ ] Power: BMS, charger, fuse, buck; full-load, charging and low-battery cutoff tests
- [ ] Play a match and log problems
- [ ] Last: add the precision emitter (40 mm, 100 mm lens) and the Marksman Rifle; check precision hits at 50 m

Exit test: 30 minutes of play without a reset or loose wire.

### 3. V1 (target Mar 14, 2027)
- [ ] Prototype the vibration motor and vest on modules
- [ ] Draw schematic and layout in KiCad, then review together (section 9 gates)
- [ ] Order five boards, bring up one, then assemble the rest
- [ ] Print the V1 frame with a sprung trigger
- [ ] Build vests (1 receiver front, 1 back; plus 1 on the gun) with a locking, breakaway cable
- [ ] Reserve a display connector on the PCB (SPI, power, backlight control) and frame space for the 2" screen
- [ ] Once the gun works without it, add the screen and check readability in sunlight

Exit test: a full match on both guns, including precision hits at 50 m. Then build two more sets.

### 4. V2 (after V1 playtests)
| Class | Emitter | Main new work |
|---|---|---|
| Sniper | 50 mm, 300 mm lens, about 30 cm barrel | Removable attachment, adjustable aim-laser mount (ideally a scope), weapon table entry |
| Blaster | IR LED array, no lens | Removable attachment, driver current |
| Anti-aircraft | Wide LED panel | High-current driver, heat and battery drain |
| Grenadier | LEDs around a soft shell | Small padded battery, impact survival, wireless trigger |

All attachments bolt to the same lens-mount interface used from the breadboard stage.

## 11. Parts

Everything the project needs, in three groups. Prices are per listing line as ordered on December 18, 2026; links go to the public listings. Spent so far: $82.83 (AliExpress $61.32 + DigiKey $21.51), against the earlier estimate of about $83.

### AliExpress (13 orders, $61.32 total incl. tax and shipping; arriving about December 23 to January 6)

| Part | Option ordered | Qty | Price | Link |
|---|---|---|---|---|
| ESP32-S3-DevKitC-1 board (MT Technology) | N16R8, "solderless" (headers likely unsoldered: solder them on) | 2 | $5.07 each ($10.78 order) | [listing](https://www.aliexpress.com/item/3256806551646045.html) |
| MAX98357A I2S 3 W amp breakout | 5 pcs | 1 pack | $4.36 | [listing](https://www.aliexpress.com/item/3256807442706139.html) |
| Mini560 5 V step-down buck | 5 pcs | 1 pack | $3.50 | [listing](https://www.aliexpress.com/item/3256806350819106.html) |
| 2S 20 A BMS protection board | Balance, 5 pcs | 1 pack | $2.99 | [listing](https://www.aliexpress.com/item/3256808264543263.html) |
| IP2326 2S USB-C charger, balance support | 2S | 2 | $1.87 each | [listing](https://www.aliexpress.com/item/3256806984628844.html) |
| Inline blade fuse holder | Standard, 16 AWG, no fuse | 2 | $2.10 each | [listing](https://www.aliexpress.com/item/3256802180051285.html) |
| Pin headers, 1×40, male and female | 10 pairs (20 pcs) | 1 pack | $1.87 | [listing](https://www.aliexpress.com/item/2255800687544049.html) |
| Round-hole female header, 2.54 mm, 1×40 | 5 pcs | 1 pack | $3.29 | [listing](https://www.aliexpress.com/item/2255800936061543.html) |
| Red laser module, 650 nm, 6 mm | 5 V, 10 pcs | 1 pack | $1.98 | [listing](https://www.aliexpress.com/item/3256805779589745.html) |
| WS2812B strip | Black PCB, 1 m, 60/m, IP30, 5 V | 1 m | $4.19 | [listing](https://www.aliexpress.com/item/3256804103077154.html) |
| 40 mm speaker, 4 Ω 3 W | 3W4R-4cm, 4 pcs | 1 pack | $3.89 | [listing](https://www.aliexpress.com/item/3256807448645779.html) |
| Acrylic plano-convex lens (beam) | 23 mm, 5 pcs | 1 pack | $4.12 | [listing](https://www.aliexpress.com/item/3256803507484638.html) |
| Glass lens (precision) | Biconvex D40 F100 | 2 | $1.13 each | [listing](https://www.aliexpress.com/item/3256804509504123.html) |
| Glass lens (sniper, V2) | Plano-convex D50 F300 | 1 | $1.28 | same listing ($8.78 order with the D40s) |

Not ordered, optional: TP4056 for charging spare single cells; a second 2" screen for V1 ([listing](https://www.aliexpress.com/item/3256806137110175.html)).

### DigiKey (order of December 18, 2026, shipped; $21.51 total incl. $4.99 USPS Ground Advantage and $1.15 estimated tariff)

| Part | DigiKey # | Qty | Unit price | Line | Link |
|---|---|---|---|---|---|
| Vishay TSOP38256 IR receiver, 56 kHz | TSOP38256-ND | 10 | $0.734 | $7.34 | [product](https://www.digikey.com/en/products/detail/vishay-semiconductor-opto-division/TSOP38256/4073520) |
| Vishay TSAL6100 IR LED, 940 nm, ±10° | 751-1203-ND | 6 | $0.50 | $3.00 | [product](https://www.digikey.com/en/products/detail/vishay-semiconductor-opto-division/TSAL6100/1681338) |
| TI SN74HCT125N quad buffer, DIP-14 | 296-8386-5-ND | 2 | $0.92 | $1.84 | [product](https://www.digikey.com/en/products/detail/texas-instruments/SN74HCT125N/376860) |
| Vishay BPW34 photodiode | 751-1015-ND | 1 | $1.37 | $1.37 | [product](https://www.digikey.com/en/products/detail/vishay-semiconductor-opto-division/BPW34/1681149) |

The SN74HCT125N replaced the planned SN74AHCT125N (out of stock); same pinout and job.

### On hand

**Tools**
| Item | Qty / notes |
|---|---|
| Prusa MK4 3D printer | 1; PLA and PETG, including matte black PLA for lens mounts |
| Soldering iron | 1 |
| Solder | plenty |
| Multimeter | 1 |
| Hookup wire | about 26 AWG (signals), 18–20 AWG (power), others; plenty |

**Hardware**
| Item | Qty / notes |
|---|---|
| M3 brass heat-set inserts | plenty |
| M3 bolts, various lengths | plenty, various lengths |
| M3 nuts | plenty |
| 21700 holders | print from [this design](https://www.printables.com/model/289705-high-current-1865021700-holders-with-integrated-sp); check length against the cells |
| Breadboards, jumpers, perfboard | several |
| USB-C cables | 2 |

**Electronics**
| Item | Qty / notes |
|---|---|
| Samsung 40T 21700 cells | 20; bought January 2023; unprotected |
| Microwave interlock microswitches (triggers) | 4; NO or NC unknown |
| Momentary tactile buttons, 12×12 mm | 10 |
| KCD1 rocker switches (6 A 125 VAC / 3 A 250 VAC) | 8 |
| Six-pin slide switches | 2 |
| 3 A blade fuses, standard size | plenty |
| ST7789 2.0" 240×320 TFT (V1) | 1 |
| Transistors: PN2222, PN2907, 2N3055, 2N3904, 2N3906, 2N5457, 2N4401, 2N4403 | assorted |
| Resistors and capacitors | assume all needed values, incl. 39 Ω (bench rig), 22 Ω ½ W, 1000 µF and 470 µF 10 V |

### Per-gun bill of materials (MVP)
| Part | Per gun |
|---|---|
| ESP32-S3 board | 1 |
| TSOP38256 receivers | 3 |
| TSAL6100 + 2N4401 + 220 Ω + 22 Ω ½ W | 2 (beam, then precision late in the MVP) |
| Laser module + 2N3904 + 1 kΩ + dimming resistor | 1 |
| SN74HCT125N + 330 Ω + 1000 µF | 1 |
| WS2812B LEDs | 28 |
| MAX98357A + 4 Ω speaker | 1 |
| Mini560 + 470 µF + 100 nF | 1 |
| BMS, IP2326, fuse holder + 3 A fuse, KCD1 | 1 each |
| Microswitch trigger + 4 momentary buttons | 1 set |
| 21700 cells (matched pair) | 2 |
| Battery divider 100 k / 33 k + 100 nF | 1 |
| Receiver filters 100 Ω + 4.7 µF | 3 |

### Where to order
| Source | Buy there | Typical delivery |
|---|---|---|
| DigiKey | Genuine semiconductors (receivers, IR LEDs, logic, photodiodes) | About a week; $4.99 USPS Ground Advantage |
| AliExpress (Choice or US warehouse) | Modules and everything else | About 5–12 days |
| Taobao | Second set of guns (less urgent) | Longer |
| JLCPCB and LCSC | V1 boards and board parts | Confirm at order time |

Import duties on goods from China change often, so check the total at checkout. A carrier may bill duty after delivery.

## 12. Hardware tests

Hands-on measurements the automated tests can't make. Record results in the last column.

| Test | When | How | Pass | Result |
|---|---|---|---|---|
| LED current | Strip arrives | 10 LEDs full red, meter in series with strip power, divide by 10; repeat for green and blue | Recorded; LED budget updated | |
| IR emitter current | Breadboard | Fire continuously; voltage across 22 Ω ÷ 22. The meter reads the average, about half the pulse current | Pulse 130–180 mA | |
| Laser calibration | MVP | BPW34 with 1 kΩ load, dot fully on the photodiode at 10 cm; series resistors from 47 Ω up; check every module and a reference pen laser | 0.3 V or lower (about 0.7 mW, leaving margin for the sensitivity estimate) | |
| Battery reading | Breadboard | ESP32 value vs multimeter at three pack voltages | Within 0.1 V, or a correction saved | |
| Full-load power | MVP | All LEDs on, speaker loud, both emitters firing, low battery; measure pack current | Under 2.5 A; buck output above 4.75 V | |
| Charger balance | MVP | Charge a deliberately unbalanced pair | Cells within 0.05 V, neither above 4.2 V | |
| Range and sunlight | Breadboard, then MVP | 20 m outdoors in shade, then sun; count hits and false hits | 20 m in shade, no false hits in 200 shots | |
| Test mode | Breadboard | Toggle by serial and by button combination | No output and no serial control when off | |
| Lens focus | Breadboard | Section 6, Focusing | Spot within 20% of calculated | |
| Lens focal lengths | Parts arrive | Sunlight to the smallest dot | Recorded; CAD updated | |
| Cells | Before use | Voltage of each cell | Pairs within 0.05 V, none below 3.0 V | |
| Microswitches | Before wiring | Multimeter | NO or NC recorded | |

## 13. CAD

- **Tools:** Claude models parts in code (CadQuery or build123d) and exports STEP for Onshape and STL for slicing. It checks dimensions in code and renders previews when it needs the owner's input. The owner edits harder objects in Onshape.
- **Fit tests:** print small test pieces first; the owner reports measurements or photos. A tolerance test sets the clearances used everywhere.
- **Parts, in order:**
  1. **Lens mounts:** a tube about one focal length long, with a lens seat and retaining ring, matte black inside. LED seat: fixed with shims, or a one-off adjustable test mount. Bolt-on base with a standard hole pattern; V2 attachments use the same interface.
  2. **Breadboard frame:** a flat plate holding the breadboard, battery holder, buck, speaker and lens mounts. Emitters and receivers sit at fixed heights so two rigs face each other.
  3. **MVP enclosure** (after the perfboard layout is fixed):
     - Simple toy-gun shape with a pivoting trigger on the microswitch.
     - Holes for 4 buttons, the power switch and USB-C.
     - Light-bar windows, battery bay, lens-mount interface.
     - Cover held with M3 screws into brass heat-set inserts.
- **V2 attachments** (removable, same interface):
  - Sniper: 50 mm, 300 mm lens, about 30 cm barrel, adjustable aim-laser mount, ideally a scope.
  - Short-range blast: IR LED array, no lens.

## 14. Earlier decisions

Settled; don't revisit without new information.
- ESP32-S3 over the C3, which fits the MVP's roughly 13 pins but not V1's roughly 20. Also chosen over I/O expanders or shift registers.
- LED bars kept for health, ammo and shield. The color screen comes in V1, after the gun works; its job is still to be decided.
- Charger: IP2326 in each gun, not an external charger or a bare 4.2 V adapter.
- Fuse: 3 A to start; 5 A only if more current is needed.
- DigiKey over Mouser: cheaper shipping ($4.99 vs about $10).
- Speaker: 4 Ω, the loudest option from the MAX98357A at 5 V (about 3 W vs 1.8 W at 8 Ω; 32 Ω is too quiet). Cone over ultra-thin, for loudness.
- N16R8 vs N8R2: either works. Avoid GPIO 35–37 so both run the firmware.
- Laser: cheap modules often exceed their 1 mW label. Dim with a fixed series resistor and calibrate with the photodiode. Never aim at faces.
- Red dot sight: deferred.
- Precision emitter and Marksman Rifle: in the MVP, added last; ready before the V1 PCB. The MVP starts with the Assault Rifle on the beam emitter.
- Muzzle ring: 5 LEDs, 28 per gun.
- Firmware toolchain: PlatformIO with the Arduino framework.

## 15. Open questions, assumptions and risks

### Verify when parts arrive
- **IP2326:** does it have three battery pads (B+, middle, B−)? Without the middle pad it charges without balancing. Plan to wire it (decided); the BMS watches each cell either way.
- **BMS:** the ordered "Balance" version should balance during charge on its own; confirm from the board.
- **BMS:** confirm the pad labels and connection order from the listing, and that it handles at least 5 A continuous (listed 20 A).
- **Acrylic beam lens:** the focal length (about 24 mm) was computed from the listing drawing, assuming standard acrylic and a spherical surface. Measure it.
- **LED emission point:** measure the offset behind the dome tip once.
- **WS2812B current per color:** measure.
- **Microswitches:** NO or NC? Check with a multimeter.
- **Cells:** 40T from 2023. Check voltage and pairing before use.
- **Power budget:** check against the ordered parts' datasheets and listings.

### Unverified: test on arrival (from `hardware/specs.md`)
- Pin map: clone silkscreen matches; RGB LED on 38 or 48; scope the laser and emitter drives at power-up (`hardware/pinmap.md`, On arrival).
- **ESP32 clone:** RGB LED pin (48 or 38), USB-UART chip, 3V3 regulator marking, diode between USB VBUS and the 5V pin (diode test, unpowered), header layout matches DevKitC-1.
- **Mini560:** listing confirms ≥ 7 V input for 5 V out (plain Mini560, our option). Sweep 8.4 → 6.0 V at 0.5 A and 2 A; set the soft cutoff where OUT drops below ~4.75 V. **Owner decision pending:** raise the 6.4 V cutoff to about 7.0 V (costs roughly 8–12% capacity, estimate) or accept sag; see `hardware/specs.md`.
- **BMS (HW-391):** pads 0V / 4.2V / 8.4V plus ⊕/⊖ output (listing-confirmed). Still to test: over/under-voltage trip points, ⊕ = 8.4V continuity.
- **IP2326:** B−/BM/B+ pads listing-confirmed. Still to test: charge current (USB meter), balancing (offset pair test).
- **MAX98357A clone:** silkscreen pinout, SD resistor (mono default).
- **Laser module:** current at 5 V (plan assumes < 20 mA; typical 20–30), built-in resistor.
- **WS2812B:** current per color and idle current per LED.
- **Speaker:** pack count (listing price is per 2 pcs).
- **On-hand transistors:** pinout by meter (maker varies).

### Assumptions (weakest first)
- Sunlight makes receivers 10× less sensitive. The outdoor test decides.
- BPW34 sensitivity at 650 nm is about 0.4 A/W. That's why the laser pass mark has margin.
- 330 Ω strip data resistor and 1000 µF strip capacitor: common practice.

### Game design hypotheses
Working hypotheses, to revisit after playtests:
- Ammo per shot: damage ÷ 5 (proposal, section 2)
- Reload: button only, no auto-reload
- Shield blocks all shot types
- No automatic return; button chord only
- V1 sensors: 1 on the gun, 2 on the vest (front and back)
- Health regenerates 2/s, starting 5 s after the last hit

### Risks
| Risk | Response |
|---|---|
| Sunlight cuts range | Test outdoors in stage 1; add lens hoods |
| Noise on the vest cable causes false hits | Filter power at each sensor; test with the full cable length |
| First PCB has errors | Breadboard every circuit first; add test points; review gates |
| PCB delays around Lunar New Year (early February 2027) | Order boards by mid-January or allow extra weeks |
| Cable snags while running | Breakaway connector |
| Gun mistaken for a weapon | Bright colors; play on private property |
| Dev board on USB with the battery connected | Unplug the battery first, always |
| Arduino core 4.0 is brand new; libraries may not support it yet | Check each library on adoption; fall back to an older platform pin if needed |
