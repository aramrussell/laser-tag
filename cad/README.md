# Breadboard frame

Two flat plates that bolt together, plus clips, bars, a speaker ring and a laser clamp. Both guns use the same parts. Placement is in [plan §13](../docs/plan.md#13-cad).

> **Print only `exports/fit_test.stl` for now.** Everything in `exports/provisional/` still rests on estimated sizes.

![Assembled](previews/assembled.png)

Gray is printed, orange is the small printed parts, blue is stand-ins for the real parts. LED segments: red health, blue shield, green ammo, purple team, yellow muzzle.

## Fit test
One flat piece, 112 × 62 × 8 mm, about 15 g, no supports. Use the filament and profile you'll use for the frame.

| Try | Report |
|---|---|
| Press an M3 insert into each hole (4.0, 4.1, 4.2) | Which goes in straight, sits flush and holds a tightened screw; any bulge or crack |
| Snap a KCD1 into the cutout that matches its size (19.2 / 19.6, or 13.5 / 13.8) | Which size your switches are, and which cutout clicks in without wobble |
| Drop a Mini560 buck into each pocket, when it arrives (0.2, 0.3, 0.4 mm gap per side) | Which one it drops into without force or rattle |

## Measuring list
Calipers, in mm, one decimal. Send what you have; parts still in the mail can wait.

| # | Part | Measure |
|---|---|---|
| 1 | Two joined 830s, touching rail removed | Overall width and length; height without foam; row 1 hole center to the row 1 end; right rail hole center to the right edge |
| 2 | KCD1 switch | Body width and length just behind the bezel (the cutout); bezel size; depth to the terminal tips; panel thickness the clips allow |
| 3 | Microswitch | Length, width, thickness; hole diameter; hole spacing both ways; how far the lever sticks out |
| 4 | M3 inserts | Outer diameter at both ends; length |
| 5 | ~~Cell holder~~ | Done: read from its STL |
| 6 | Speaker | Outer diameter; depth; width of the flat rim |
| 7 | Charger (IP2326) | Length from the USB-C end; width; tallest part; how far the USB-C sticks out |
| 8 | BMS and buck | Length, width, tallest part |
| 9 | Laser module | Body diameter and length |
| 10 | LED and receiver, bent in a breadboard | Height of the LED's center and the dome's center above the breadboard; how far each sits from the right edge |

## Screws (provisional)
| Where | Screw | Count per frame |
|---|---|---|
| Breadboard clips, bars, speaker ring | M3 × 8 | 4 + 6 + 3 |
| Plate to plate, into the seam | M3 × 10 | 6 |
| Microswitch | M3 × 16 | 2 |
| Laser clamp | M3 × 25 | 1 |
| Cell holder, four side holes | M3 × 6 socket cap | 4 |
| Cell holder, shared middle hole | M3 × 8 socket cap | 1 |

35 inserts per frame, 8 of them for the two lens patterns. **Cell holder:** the four side screws hold only 1 mm of plastic under their heads, so tighten them gently. Nothing goes in the long slots: they belong to the sliding spring blocks. The bolt tips at the flat end are live and stick out about 7 mm, so insulate them.

Bolt the plates together before fitting the cells: they block the screwdriver.

## Files
- [params.py](params.py): every size, marked `measured`, `listing`, `estimate` or `design`. Change numbers only here.
- [frame.py](frame.py): the printed parts, stand-ins for real parts, and the spaces that must stay clear.
- [check.py](check.py): bed fit, overlaps, plastic around inserts, clear paths, and two frames facing each other. It can only check against the sizes in `params.py`.
- [build.py](build.py) writes `exports/`; [render.py](render.py) writes `previews/`.

```bash
python cad/check.py && python cad/build.py && python cad/render.py
```
