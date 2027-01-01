# Laser tag: Claude instructions

DIY ESP32-S3 IR laser tag, 2 guns, then 4. Stages: breadboard → MVP (carrier PCB with plug-in modules, printed toy gun) → V1 (PCB with chips, vest, screen) → V2 (attachments).
**[docs/plan.md](docs/plan.md) is the single source of truth**: rules, circuits, parts, tests, decisions. Read the relevant section before working. Record decisions, measurements and test results there, not here.
Everything in the plan is a starting point, not a contract. Adapt it as we learn limits, needs and new ideas. Propose changes when something better turns up, and record what changed. Settled choices (plan §14) still need a reason to revisit.

## Working with the owner
- Be concise. Lead with the answer; use short lists and tables.
- The owner is strong at electronics, soldering, CAD (Onshape) and 3D printing; newer to PCB design. Lean in on PCB work and review it hard.
- Challenge your own output before the owner builds on it. Report what you checked, what failed, and what is unverified.
- Research: cite sources, cross-check across independent sources, and say when a verdict rests on one source or an assumption.
- Shopping: rank by popularity (orders, reviews), use price to judge value, prefer free shipping. If a site shows a verification check, stop and ask the owner to clear it.

## Key decisions (don't revisit without new information; full list in plan §14)
- ESP32-S3; the firmware must run on N16R8 and N8R2. Never use GPIO 35–37, strapping pins 0/3/45/46, USB pins 19/20 or flash pins.
- IR shots: 56 kHz via RMT. Frame: team 2 bits, player 3, weapon 3, checksum 4. Own-team hits ignored.
- Power: 2S 21700 → BMS → 3 A fuse → KCD1 → Mini560 5 V. Receivers on 3.3 V. IP2326 charger per gun.
- **Unplug the battery whenever a dev board is on USB.** Never aim the laser at faces; dim it with a resistor, never in firmware.
- MVP is iterative: basics first (beam emitter, Assault Rifle); the precision emitter and Marksman Rifle come last, before the V1 PCB. No perfboard: the carrier PCB is ordered only after breadboard phases 0–5 pass.
- **Privacy:** treat the repo as public. No personal names, locations, emails, account links or local paths in files or commits.

## Sessions
- One task per session, filed in the sidebar section "laser-tag". Coordinator is the hub for planning, questions and handoffs.
- Start: the first message names the task. Read plan §0 (status, next steps, Sessions table).
- Mid-task: if an unrelated topic comes up, offer to split it into its own session.
- Wrap-up: commit, update plan §0 (status, next steps, this session's row), and add any lasting rule here. Then suggest the next session's title and first message.

## Code
- Modular, clear, streamlined. Design ahead, use functions instead of duplication, and question helper code that rivals the core logic in size.
- Firmware: PlatformIO + Arduino framework in `firmware/`. Game logic is pure C++ with no Arduino headers, so it builds and tests on the computer.
- Real buttons and serial test commands call the same code.
- Test mode: a saved setting. On: one JSON line per event, and serial inputs accepted. Off: silent, serial ignored. One check per event.
- Keep only the checks that matter in the repo. Put throwaway scripts in the scratchpad, not the codebase.

## Commands
```bash
conda activate laser-tag                  # setup: conda env create -f environment.yml
cd firmware && pio run -e esp32s3         # build for the boards
pio run -e esp32s3 -t upload -t monitor   # flash and watch serial
pio test -e native                        # game-logic unit tests, no board
pytest test/                              # bench tests (two boards on USB), from the repo root
```

## Testing rules
- Run the native tests before every firmware commit.
- Test firmware alone: two boards on USB facing each other 20–50 cm apart, driven by `test/` over serial. Iterate unattended until something physical needs the owner.
- Hands-on tests (plan §12) are the owner's; record results in the plan.

## Review gates (plan §9)
No stage closes until Claude has tried to break its own work. The gates:
- **Breadboard and MVP:** fault cases (corrupt frames, simultaneous shots, resets, low battery).
- **Schematic:** electrical rules check, pin-by-pin datasheet audit, power budget, boot and USB pins.
- **Layout:** design rules check, trace widths, footprints checked at 1:1.
- **Before ordering a PCB:** a fresh-agent review, an outside human review, and the owner's sign-off.
- **First board:** current-limited bring-up.

## Layout
`firmware/` PlatformIO project (`test/` inside it holds the native unit tests) · `test/` Python bench tests · `hardware/` pin map, wiring, later KiCad · `cad/` CadQuery/build123d sources and exports · `docs/` plan and records
