"""Breadboard frame, fit test and stand-ins for the real parts. Sizes come from params.py.

Origin: hole L-a1, z = 0 on the table. +x points at the other unit; rows run toward -y.
"""
from build123d import *
from params import P, col_x, row_y

C, WALL, BASE, PAD = P["clear"], P["rim_t"], P["base_t"], P["pad_z"]
XR, XL = P["right_x"], P["left_x"]
SEAM = P["seam_y"]
BB_X1 = col_x(31.5) + P["bb_right_edge"]
BB_X0 = BB_X1 - P["bb_width"]
BB_Y1 = P["bb_row1_edge"]
BB_Y0 = BB_Y1 - P["bb_length"]
BB_Z = BASE + P["bb_lift"]
BB_TOP = BB_Z + P["bb_height"]
AXIS_Z = BB_TOP + P["led_axis_h"]
RX_Z = BB_TOP + P["rx_axis_h"]
BEAM_Y, PREC_Y = row_y(P["beam_row"]), row_y(P["prec_row"])

# Positions of the off-board parts
# LED segments: center x, y, LED count, direction. Three bars side by side, team colors on opposite sides
_BAR_Y = 11 - 2.5 * P["strip_pitch"]
STRIPS = {"health": (-48.2, _BAR_Y, 5, "y"), "shield": (-35.6, _BAR_Y, 5, "y"), "ammo": (-23, _BAR_Y, 5, "y"),
          "team_left": (-23, -130, 4, "y"), "team_right": (126, -140, 4, "x"), "muzzle": (152.8, _BAR_Y, 5, "y")}
SPK = (120, -20)
SPK_ANGLES = (90, 210, 330)
SPK_Z = P["speaker_depth"] + 1  # rim seat; the magnet passes through the plate
LASER_Y = -61
LASER_X0 = 92
MSW = (XL + P["msw_w"] / 2 + 3, -91)  # below the bars
BMS = (28, -198)
BUCK = (79, -198)
CHG = (XL + WALL + C + P["chg_l"] / 2, -200)  # front wall flush with the edge
KCD_Y = -236
HOLDER = (46, -247)  # flat end toward the fuse
HOLDER_X0 = HOLDER[0] - P["holder_l"] / 2
FUSE = (136, -245)  # lies along y
CLIPS = [(-10, BB_Y1 + C + 4.4, 0, -1), (80, BB_Y1 + C + 4.4, 0, -1),
         (-13, BB_Y0 - C - 4.4, 0, 1), (BB_X1 + C + 4.4, -158, -1, 0)]  # screw x, y, direction to the board
FLANGES = ((-5, 17), (40, 56), (117, 145))
FLANGE_TOP = 16
BOLT_Z = 11


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(x, y, z0, z1, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cyl_x(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def cyl_y(x, y0, y1, z, r):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def plate(x0, x1, y0, y1):
    b = box(x0, x1, y0, y1, 0, BASE)
    return fillet(b.edges().filter_by(Axis.Z), 4)


class Build:
    """Collects solids to add and to cut, plus every insert, so check.py can test the plastic around it."""

    def __init__(self):
        self.add, self.cut, self.inserts = [], [], []

    def boss(self, x, y, top=PAD, r=None):
        self.add.append(cyl(x, y, 0, top, r or P["boss_r"]))
        self.insert(x, y, top)

    def insert(self, x, y, top):
        self.cut.append(cyl(x, y, top - P["insert_depth"], top + 1, P["insert_d"] / 2))
        self.inserts.append(((x, y, top), (0, 0, -1)))

    def pocket(self, x, y, lx, ly, wall_h=3):
        """Shallow rim around a board lying on the plate."""
        a, b = lx / 2 + C, ly / 2 + C
        self.add.append(box(x-a-WALL, x+a+WALL, y-b-WALL, y+b+WALL, BASE, BASE + wall_h)
                        - box(x-a, x+a, y-b, y+b, BASE, BASE + wall_h))

    def bar_bosses(self, x, y, across, t):
        """Two bosses either side of a board. Returns their half spacing and top."""
        d, top = across / 2 + C + 4.4, max(PAD, BASE + t + C)
        return d, top

    def ties(self, x, y, gap=8, along="x"):
        """Zip-tie slot pair."""
        for s in (-1, 1):
            sx, sy = (5, 2) if along == "x" else (2, 5)
            cx, cy = (x, y + s * gap / 2) if along == "x" else (x + s * gap / 2, y)
            self.cut.append(box(cx - sx/2, cx + sx/2, cy - sy/2, cy + sy/2, -1, BASE + 1))

    def strips(self):
        """A channel per LED segment, open at both ends for the jumper wires."""
        w = P["strip_w"] / 2 + C
        for x, y, n, axis in STRIPS.values():
            h = n * P["strip_pitch"] / 2
            for s in (-1, 1):
                a, b = sorted((s * w, s * (w + 1.5)))
                self.add.append(box(x + a, x + b, y - h, y + h, BASE, BASE + 2) if axis == "y"
                                else box(x - h, x + h, y + a, y + b, BASE, BASE + 2))

    def part(self):
        body = self.add[0]
        body = body + self.add[1:]
        return body - self.cut


def breadboard_plate():
    b = Build()
    b.add.append(plate(XL, XR, SEAM, P["top_y"]))
    # Breadboard pocket: rim, and ribs that lift the boards
    x0, x1, y0, y1 = BB_X0 - C, BB_X1 + C, BB_Y0 - C, BB_Y1 + C
    b.add.append(box(x0-WALL, x1+WALL, y0-WALL, y1+WALL, BASE, BB_Z + 4) - box(x0, x1, y0, y1, BASE, BB_Z + 4))
    tube = P["beam_tube_d"] / 2 + 1
    b.cut.append(box(x1 - .01, x1 + WALL + 1, BEAM_Y - tube, BEAM_Y + tube, PAD - .5, BB_Z + 5))  # lens tube passes here
    for i in range(6):
        y = y0 + 8 + i * (y1 - y0 - 16) / 5
        b.add.append(box(x0, x1, y - 3, y + 3, BASE, BB_Z))
    for x, y, _, _ in CLIPS:
        b.boss(x, y, BB_TOP + C)
    # Lens interfaces
    for lx, ly in ((P["beam_lens_x"], BEAM_Y), (P["prec_lens_x"], PREC_Y)):
        for dx in (0, P["lens_dx"]):
            for s in (-.5, .5):
                b.boss(lx + dx, ly + s * P["lens_dy"])
    # Laser clamp: its one screw also lets it turn for aiming
    b.boss(LASER_X0 + 7, LASER_Y + 9)
    # Speaker cup with a rim seat, side vents and three bosses for the ring
    r = P["speaker_d"] / 2 + C
    sx, sy = SPK
    b.add.append(cyl(sx, sy, 0, SPK_Z + 2, r + WALL))
    for a in SPK_ANGLES:
        p = Vector(r + 4.4, 0).rotate(Axis.Z, a)
        b.boss(sx + p.X, sy + p.Y, SPK_Z + 2)
    b.cut += [cyl(sx, sy, SPK_Z, SPK_Z + 5, r), cyl(sx, sy, -1, SPK_Z + 1, r - P["speaker_rim"])]
    for a in (30, 150, 270):
        b.cut.append(Pos(sx, sy, BASE + 7) * Rot(0, 0, a) * Pos(r, 0, 0) * Rot(45, 0, 0) * Box(12, 8, 8))  # diamond: prints without a bridge
    # Microswitch pad
    mx, my = MSW
    w, l = P["msw_w"], P["msw_l"]
    b.add.append(box(mx - w/2 - 3, mx + w/2 + 3, my - l/2 - 3, my + l/2 + 3, BASE, PAD))
    for s in (-.5, .5):
        b.insert(mx + s * P["msw_hole_dy"], my + s * P["msw_hole_dx"], PAD)
    b.strips()
    # Seam flanges: inserts pressed in from the seam face
    for f0, f1 in FLANGES:
        b.add.append(box(f0, f1, SEAM, SEAM + 8, 0, FLANGE_TOP))
        for x in (f0 + 5, f1 - 5):
            b.cut.append(cyl_y(x, SEAM - 1, SEAM + P["insert_depth"], BOLT_Z, P["insert_d"] / 2))
            b.inserts.append(((x, SEAM, BOLT_Z), (0, 1, 0)))
    # Alignment notches: facing frames line up beam to receiver
    for y in (BEAM_Y, row_y(61)):
        b.cut.append(Pos(XR, y, BASE / 2) * Rot(0, 0, 45) * Box(3, 3, BASE + 2))
    for x, y, along in ((99, -155, "x"), (128, -55, "x"), (-44, -118, "x"), (-44, -160, "x"), (-14, -168.5, "y"), (72, -169, "y"), (90, -169, "y")):
        b.ties(x, y, along=along)
    return b


def bars():
    """Screwed bars: name -> (center x, y, half spacing, screw plane z, axis)."""
    out = {}
    for name, (x, y), across, t, axis in (("bms", BMS, P["bms_w"], P["bms_t"], "y"),
                                          ("buck", BUCK, P["buck_w"], P["buck_t"], "x"),
                                          ("charger", (XL + 9, CHG[1]), P["chg_w"], P["chg_t"], "y")):
        out[name] = (x, y, across / 2 + C + 4.4, max(PAD, BASE + t + C), axis)
    return out


def power_bay():
    b = Build()
    y1 = SEAM
    b.add.append(plate(XL, XR, P["bay_y"], y1))
    for f0, f1 in FLANGES:
        b.add.append(box(f0, f1, y1 - 5, y1, 0, FLANGE_TOP))
        for x in (f0 + 5, f1 - 5):
            b.cut.append(cyl_y(x, y1 - 6, y1 + 1, BOLT_Z, P["m3_clear"] / 2))
    b.pocket(*BMS, P["bms_l"], P["bms_w"])
    b.pocket(*BUCK, P["buck_w"], P["buck_l"])
    b.pocket(*CHG, P["chg_l"], P["chg_w"])
    # USB-C opens through the left edge; pads and wires leave through the pocket ends
    b.cut.append(box(XL - 1, XL + WALL + .1, CHG[1] - 7, CHG[1] + 7, BASE, BASE + 9))
    for x, y in ((BMS[0] - 26, BMS[1]), (BMS[0] + 26, BMS[1]), (CHG[0] + 16, CHG[1])):
        b.cut.append(box(x - 3, x + 3, y - 7, y + 7, BASE, BASE + 9))
    for s in (-1, 1):
        b.cut.append(box(BUCK[0] - 7, BUCK[0] + 7, *sorted((BUCK[1] + s*13.5, BUCK[1] + s*19)), BASE, BASE + 9))
    for x, y, d, top, axis in bars().values():
        for s in (-1, 1):
            b.boss(x + (s * d if axis == "x" else 0), y + (s * d if axis == "y" else 0), top)
    # Cell holder on cross ribs, one per row of screw holes, plus slots for a strap over the cells
    hx, hy = HOLDER
    half = P["holder_w"] / 2
    for x in {x for x, _ in P["holder_holes"]}:
        b.add.append(box(HOLDER_X0 + x - 6, HOLDER_X0 + x + 6, hy - half - 1, hy + half + 1, BASE, PAD))
    for x, y in P["holder_holes"]:
        b.insert(HOLDER_X0 + x, hy + y, PAD)
    for s in (-1, 1):
        y = hy + s * (half + 3)
        b.cut.append(box(hx - 10, hx + 10, y - 1.5, y + 1.5, -1, BASE + 1))
    # KCD1 panel, long side upright, with two gussets
    kl, kw = P["kcd1_cut_l"], P["kcd1_cut_w"]
    b.add.append(box(XL, XL + 2, KCD_Y - 12, KCD_Y + 12, 0, BASE + 4 + kl + 5))
    b.cut.append(box(XL - 1, XL + 3, KCD_Y - kw/2, KCD_Y + kw/2, BASE + 4, BASE + 4 + kl))
    for y in (KCD_Y - 12, KCD_Y + 9.5):
        tri = make_face(Polyline((XL, BASE), (XL + 14, BASE), (XL, BASE + 4 + kl + 5), (XL, BASE)))
        b.add.append(Pos(0, y, 0) * extrude(Plane.XZ * tri, -2.5))
    for y in (FUSE[1] - 10, FUSE[1] + 10):
        b.ties(FUSE[0], y, P["fuse_w"] + 5, "y")
    for x, y, along in ((110, -210, "x"), (-12, -232, "x"), (-12, -262, "x"), (-34, -262, "x")):
        b.ties(x, y, along=along)
    return b


def small_parts():
    """Clips, bars, speaker ring and laser clamp, in place."""
    out = {}
    t, hole = 3, P["m3_clear"] / 2
    for i, (x, y, dx, dy) in enumerate(CLIPS):
        z, reach = BB_TOP + C, 4.4 + C + 3
        ex, ey = sorted((x - 4*(dx or 1), x + (reach*dx or 4))), sorted((y - 4*(dy or 1), y + (reach*dy or 4)))
        out[f"clip_{i+1}"] = box(*ex, *ey, z, z + t) - cyl(x, y, z - 1, z + t + 1, hole)
    for name, (x, y, d, z, axis) in bars().items():
        a, b = (d + 4, 4) if axis == "x" else (4, d + 4)
        s = box(x - a, x + a, y - b, y + b, z, z + t)
        for k in (-1, 1):
            s -= cyl(x + (k*d if axis == "x" else 0), y + (k*d if axis == "y" else 0), z - 1, z + t + 1, hole)
        out[f"bar_{name}"] = s
    r, (sx, sy), z = P["speaker_d"] / 2 + C, SPK, SPK_Z + 2
    ring = cyl(sx, sy, z, z + 2.5, r + WALL)
    for a in SPK_ANGLES:
        p = Vector(r + 4.4, 0).rotate(Axis.Z, a)
        ring += cyl(sx + p.X, sy + p.Y, z, z + 2.5, 4)
    ring -= cyl(sx, sy, z - 1, z + 4, r - P["speaker_rim"])
    for a in SPK_ANGLES:
        p = Vector(r + 4.4, 0).rotate(Axis.Z, a)
        ring -= cyl(sx + p.X, sy + p.Y, z - 1, z + 4, hole)
    out["speaker_ring"] = ring
    # Split clamp: the slit is open on the screw side, so one screw grips the laser and the plate
    x0, x1, y = LASER_X0, LASER_X0 + 14, LASER_Y
    c = box(x0, x1, y - 5.5, y + 13.5, PAD, AXIS_Z + 6)
    c -= [cyl_x(x0 - 1, x1 + 1, y, AXIS_Z, P["laser_d"] / 2 + 0.1),
          box(x0 - 1, x1 + 1, y, y + 14, AXIS_Z - .75, AXIS_Z + .75), cyl(x0 + 7, y + 9, 0, 60, hole)]
    out["laser_clamp"] = c
    return out


def stand_ins():
    """Real parts as simple solids."""
    mx, my = MSW
    kx = XL + 2
    s = {
        "breadboards": box(BB_X0, BB_X1, BB_Y0, BB_Y1, BB_Z, BB_TOP),
        "esp32": box(col_x(8), col_x(19), row_y(23.5), row_y(0) + 1, BB_TOP + 2.5, BB_TOP + 12),
        "amp": box(col_x(27.5), P["amp_x1"], row_y(12.5), row_y(5.5), BB_TOP, BB_TOP + 11),
        "laser": cyl_x(LASER_X0, LASER_X0 + P["laser_len"], LASER_Y, AXIS_Z, P["laser_d"] / 2),
        "microswitch": box(mx - P["msw_w"]/2, mx + P["msw_w"]/2, my - P["msw_l"]/2, my + P["msw_l"]/2, PAD, PAD + P["msw_t"]),
        "speaker": cyl(*SPK, SPK_Z, SPK_Z + 2, P["speaker_d"]/2) + cyl(*SPK, 1, SPK_Z, P["speaker_d"]/2 - P["speaker_rim"] - .5),
        "bms": box(BMS[0]-P["bms_l"]/2, BMS[0]+P["bms_l"]/2, BMS[1]-P["bms_w"]/2, BMS[1]+P["bms_w"]/2, BASE, BASE+P["bms_t"]),
        "buck": box(BUCK[0]-P["buck_w"]/2, BUCK[0]+P["buck_w"]/2, BUCK[1]-P["buck_l"]/2, BUCK[1]+P["buck_l"]/2, BASE, BASE+P["buck_t"]),
        "charger": box(CHG[0]-P["chg_l"]/2, CHG[0]+P["chg_l"]/2, CHG[1]-P["chg_w"]/2, CHG[1]+P["chg_w"]/2, BASE, BASE+P["chg_t"]),
        "fuse": box(FUSE[0]-P["fuse_w"]/2, FUSE[0]+P["fuse_w"]/2, FUSE[1]-P["fuse_l"]/2, FUSE[1]+P["fuse_l"]/2, BASE, BASE+20),
        "kcd1": box(kx, XL+P["kcd1_depth"], KCD_Y-P["kcd1_cut_w"]/2, KCD_Y+P["kcd1_cut_w"]/2, BASE+4, BASE+4+P["kcd1_cut_l"]),
    }
    s["cells"] = box(HOLDER_X0, HOLDER_X0 + P["holder_l"], HOLDER[1] - P["holder_w"]/2, HOLDER[1] + P["holder_w"]/2, PAD, PAD + P["holder_h"])
    for name, (x, y, n, axis) in STRIPS.items():
        a, b = P["strip_w"] / 2, n * P["strip_pitch"] / 2
        a, b = (a, b) if axis == "y" else (b, a)
        s[f"strip_{name}"] = box(x - a, x + a, y - b, y + b, BASE, BASE + 2.5)
    for i, row in enumerate((61, 57, 53)):
        s[f"receiver_{i+1}"] = box(68, 76, row_y(row)-3, row_y(row)+3, BB_TOP, RX_Z+4) + cyl_x(76, 78, row_y(row), RX_Z, 2.5)
    return s


def clear_paths():
    """Space that must stay empty, and the parts allowed inside it."""
    def cone(x0, y, z, r, angle, length=80):
        return Pos(x0, y, z) * Rot(0, 90, 0) * Pos(0, 0, length/2) * Cone(r, r + length * angle, length)
    tube = P["beam_tube_x"]
    out = {
        "beam lens tube": cyl_x(BB_X1 + 1, tube, BEAM_Y, AXIS_Z, P["beam_tube_d"] / 2),
        # 3.7 mm source / 24 mm focal length: half angle about 0.077
        "beam": cone(tube, BEAM_Y, AXIS_Z, P["beam_lens_d"] / 2, 0.077),
        "laser beam": cyl_x(LASER_X0 + P["laser_len"], 200, LASER_Y, AXIS_Z, 2),
        "charger USB-C plug": box(XL - 40, XL, CHG[1] - 6, CHG[1] + 6, BASE, BASE + 8),
        "air over buck": box(BUCK[0]-9, BUCK[0]+9, BUCK[1]-14, BUCK[1]-5, BASE+6, 60),
        "air over BMS": box(BMS[0]-24, BMS[0]-6, BMS[1]-10, BMS[1]+10, BASE+5, 60),
        "live cell terminals": box(HOLDER_X0 + P["holder_l"], HOLDER_X0 + P["holder_l"] + P["holder_tip"], HOLDER[1] - 20,
                                   HOLDER[1] + 20, PAD + P["holder_axis_z"] - 8, PAD + P["holder_h"]),
        "holder's sliding blocks": box(HOLDER_X0 + P["holder_slide"][0], HOLDER_X0 + P["holder_slide"][1], HOLDER[1] - 20,
                                       HOLDER[1] + 20, BASE + 1, PAD),
        "switch rocker": box(XL - 15, XL, KCD_Y - 7, KCD_Y + 7, BASE + 4, BASE + 24),
        "buck wires": box(76, 82, BUCK[1] + 15, BB_Y0 - 3, BB_Z + 4.5, BB_TOP + 4),
    }
    out["amp speaker wires"] = box(P["amp_x1"], P["amp_x1"] + 5, -26, -14, BB_TOP - 2, 60)
    for f0, f1 in FLANGES:
        for x in (f0 + 5, f1 - 5):
            out[f"driver for seam bolt at x = {x}"] = cyl_y(x, SEAM - 45, SEAM - 5, BOLT_Z, 2.9)
    for i, row in enumerate((61, 57, 53)):
        out[f"receiver {i+1} view"] = cone(78.5, row_y(row), RX_Z, 2.5, 0.18)  # about 10 degrees each way
    for name, c in (("left", 11), ("right", 16)):
        out[f"USB plug, {name}"] = box(col_x(c) - 6, col_x(c) + 6, row_y(0) + 1.5, 60, BB_TOP + 1, BB_TOP + 9)
    for n, row in (("Shield", 29), ("Reload", 34), ("Mode", 39), ("Laser", 44)):
        out[f"{n} press"] = cyl(col_x(5.5), row_y(row), BB_TOP + 8, 100, 9)
    return out


def fit_test():
    """One quick print: insert holes, both KCD1 cutout sizes, and a buck pocket at three gaps."""
    t = 2
    body = plate(0, 112, 0, 62)
    body = split(body, Plane.XY.offset(t), keep=Keep.BOTTOM)
    cuts, labels = [], []

    def label(txt, x, y, z):
        labels.append(Pos(x, y, z) * extrude(Text(txt, 4.5, font_style=FontStyle.BOLD), .6))
    body += box(4, 46, 47, 58, 0, PAD)
    for i, d in enumerate((4.0, 4.1, 4.2)):
        x = 11 + 14 * i
        cuts.append(cyl(x, 52.5, PAD - P["insert_depth"], PAD + 1, d / 2))
        label(f"{d}", x, 43, t)
    for i, g in enumerate((.2, .3, .4)):
        x, a, b = 14 + 25 * i, P["buck_w"] / 2 + g, P["buck_l"] / 2 + g
        body += box(x-a-1.6, x+a+1.6, 20-b-1.6, 20+b+1.6, t, t + 3) - box(x-a, x+a, 20-b, 20+b, t, t + 3)
        label(f"{g}", x, 20, t)
    for w, h, x, y in ((19.2, 13.0, 64, 51), (19.6, 13.4, 93, 51)):
        cuts.append(box(x - w/2, x + w/2, y - h/2, y + h/2, -1, t + 1))
        label(f"{w}", x, 40.5, t)
    for w, h, y in ((8.5, 13.5, 25), (8.8, 13.8, 6.5 + 2)):
        cuts.append(box(94 - h/2, 94 + h/2, y - w/2, y + w/2, -1, t + 1))
        label(f"{h}", 94, y + 8 if y > 20 else y + 7.4, t)
    return body - cuts + labels
