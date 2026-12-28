"""Try to break the frame: bed fit, overlaps, screws, clear paths, facing alignment. Exits 1 on a failure."""
import sys
from itertools import combinations
from build123d import Pos, Rot, Vector
import frame as f
from build import printables
from params import P, row_y, unconfirmed

fails = []


def check(ok, text):
    print("ok  " if ok else "FAIL", text)
    if not ok:
        fails.append(text)


def boxes_touch(a, b):
    a, b = a.bounding_box(), b.bounding_box()
    return all(getattr(a.min, k) < getattr(b.max, k) and getattr(b.min, k) < getattr(a.max, k) for k in "XYZ")


def overlap(a, b):
    if not boxes_touch(a, b):
        return 0
    r = a & b
    return sum(s.volume for s in r.solids()) if r else 0


bplate, bay = f.breadboard_plate(), f.power_bay()
plates = {"breadboard plate": bplate.part(), "power bay": bay.part()}
small, parts, paths = f.small_parts(), f.stand_ins(), f.clear_paths()

for name, s in printables().items():
    b = s.bounding_box().size
    check(s.is_valid and len(s.solids()) == 1, f"{name}: one valid solid")
    check(b.X <= P["bed_x"] - 5 and b.Y <= P["bed_y"] - 5, f"{name}: {b.X:.0f} x {b.Y:.0f} fits the bed, 5 mm spare")

everything = plates | small | parts
hits = [(a, b, v) for (a, x), (b, y) in combinations(everything.items(), 2) if (v := overlap(x, y)) > .01]
check(not hits, f"no overlaps among {len(everything)} parts {[(a, b, round(v, 1)) for a, b, v in hits]}")

for name in f.STRIPS:
    b = parts[f"strip_{name}"].bounding_box()
    check(b.min.Y > f.SEAM and b.max.Y < P["top_y"] and b.min.X > f.XL and b.max.X < f.XR,
          f"LED segment {name} is wholly on the breadboard plate")
for name, p in paths.items():
    bad = [n for n, s in everything.items() if overlap(p, s) > .01]
    check(not bad, f"clear: {name} {bad}")

# Plastic around each insert: a sleeve of insert_wall around the hole must be solid all the way down
for name, b in (("breadboard plate", bplate), ("power bay", bay)):
    worst = 1
    for (x, y, z), (dx, dy, dz) in b.inserts:
        r, h = P["insert_d"] / 2, P["insert_depth"]
        if dz:
            sleeve = f.cyl(x, y, z - h, z, r + P["insert_wall"] - .02) - f.cyl(x, y, z - h - 1, z + 1, r)
        else:
            sleeve = f.cyl_y(x, y, y + h, z, r + P["insert_wall"] - .02) - f.cyl_y(x, y - 1, y + h + 1, z, r)
        share = overlap(sleeve, plates[name]) / sleeve.volume
        if share < .99:
            print(f"     insert at {x:.0f}, {y:.0f}: {share:.0%} of its wall")
        worst = min(worst, share)
    check(worst >= .99, f"{name}: {len(b.inserts)} inserts have {P['insert_wall']} mm of plastic around them")

# Second frame turned 180 degrees, 300 mm between right edges
beam, rx = f.BEAM_Y, row_y(61)
turn = Pos(2 * P["right_x"] + 300, beam + rx, 0) * Rot(0, 0, 180)
led2 = turn * Pos(0, beam, f.AXIS_Z)
rx2 = turn * Pos(0, rx, f.RX_Z)
check(abs(led2.position.Y - rx) < .01 and abs(rx2.position.Y - beam) < .01,
      f"facing frames: each beam lines up with the other's gun receiver; receiver sits {f.RX_Z - f.AXIS_Z:.0f} mm above the beam axis")
print(f"     slide the second frame so its row 1 end sits {abs(beam + rx - P['top_y'] - P['bay_y']):.0f} mm past the first frame's bay end")
print("Provisional:", len(unconfirmed()), "sizes are still estimates")
sys.exit(bool(fails))
