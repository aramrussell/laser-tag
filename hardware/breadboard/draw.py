"""Draws phase-1..4.svg and refreshes the checklist tables in README.md, all from layout.py.

Run: python hardware/breadboard/draw.py (standard library only)
"""
import math
import re
from html import escape
from pathlib import Path

from check import RAIL_ROWS  # importing runs the check first and stops on any error
from layout import ESP, PARTS, RESERVED, is_new, value, xy

OUT = Path(__file__).parent
S = 24  # pixels per 0.1 inch
X0, Y0 = 12, 5  # margins, in 0.1 inch
W, H = 52, 71.5
HEX = dict(red="#d92d20", black="#222", orange="#f08c00", yellow="#d4b106", blue="#1c6fd1",
           green="#2b9a3e", purple="#8e44c9", white="#fff")


def px(p):
    return (p[0] + X0) * S, (p[1] + Y0) * S


def line(points, color, width=3.4, dash=""):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in map(px, points))
    dash = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{dash}/>'


def text(p, s, size=11, color="#222", anchor="middle", halo=True, bold=False, rot=0):
    x, y = px(p)
    h = ' stroke="#fff" stroke-width="3" paint-order="stroke"' if halo else ""
    r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    b = ' font-weight="bold"' if bold else ""
    return f'<text x="{x:.1f}" y="{y + size * .35:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{h}{b}{r}>{escape(s)}</text>'


def box(cx, cy, w, h, fill, stroke="#333", r=3, extra=""):
    x, y = px((cx - w / 2, cy - h / 2))
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w * S:.1f}" height="{h * S:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'


def dot(p, r=3.6, fill="#444", stroke="#111"):
    x, y = px(p)
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}"/>'


def tag(p, s, color):
    """Wire ID on a small pill in the wire's color."""
    dark = color in ("white", "yellow", "orange")
    return box(*p, .33 * len(s) + .3, .62, HEX[color], "#222", 5) + \
        text(p, s, 11, "#111" if dark else "#fff", halo=False, bold=True)


# ---------- Board ----------
def board():
    o = []
    for x in (0, 17):  # the two 830s: strips and center gap
        o += [box(x + 5.5, 32, 13, 65, "#fbfaf6", "#bbb"), box(x + 5.5, 32, 1.6, 64, "#ece9df", "none")]
    for x, name in ((-3.5, "L−"), (-2.5, "L+"), (13.5, "M−"), (14.5, "M+"), (30.5, "R+"), (31.5, "R−")):
        pos = "+" in name
        color = "#222" if not pos else HEX["orange"] if name == "M+" else HEX["red"]
        o.append(box(x, 32, .9, 61, "#fff3dc" if name == "M+" else "#fdeaea" if pos else "#eceff3", "none"))
        o += [dot((x, r), 2.6, "#fff", "#999") for r in RAIL_ROWS]
        for y in ((63.4,) if name[0] == "M" else (.6, 63.4)):
            o.append(text((x, y), name, 12, color, bold=True, halo=False))
    for b in "LR":
        for c in "abcdefghij":
            x = xy(f"{b}{c}1")[0]
            o += [text((x, y), c, 12, "#555", halo=False) for y in (0, 64)]
            o += [dot((x, r), 2.6, "#fff", "#999") for r in range(1, 64)]
        for r in range(1, 64):
            big = r % 5 == 0 or r == 1
            for c, dx in (("a", -.75), ("j", .75)):
                o.append(text((xy(f"{b}{c}{r}")[0] + dx, r), str(r), 11 if big else 8, "#333" if big else "#999", halo=False))
        o.append(text((xy(f"{b}e1")[0] + 1.5, -1), f"BOARD {b}", 14, "#333", bold=True, halo=False))
    return "".join(o)


def esp32():
    o = [box(13.5, 12, 10.2, 25, "#2f3b4a", "#111", 6, 'fill-opacity=".93"'),
         box(13.5, 21.6, 7, 5.6, "#c9ced6", "#777"), text((13.5, 21.6), "antenna end", 11, halo=False),
         box(11.6, -.2, 3.2, 2.4, "#c9ced6", "#777"), box(15.4, -.2, 3.2, 2.4, "#c9ced6", "#777"),
         text((13.5, 10.6), "ESP32-S3", 17, "#fff", halo=False, bold=True),
         text((13.5, 11.9), "USB ports off the row 1 end", 11, "#fff", halo=False),
         text((13.5, 13.4), "pins in L-h and R-b", 11, "#fff", halo=False),
         text((13.5, 14.3), "(R-c if the board is 1.0″ wide)", 11, "#fff", halo=False)]
    for name, (label, pin, _) in ESP.items():
        x, y = xy(pin)
        left = pin[0] == "L"
        o += [dot((x, y), 3.6, "#ffd34d"),
              text((x + (.45 if left else -.45), y), label, 11, "#fff", "start" if left else "end", False, True)]
    return "".join(o)


# ---------- Parts ----------
def two_lead(p, val):
    (x1, y1), (x2, y2) = pts = [xy(h) for h in p["leads"].values()]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    vertical = abs(y2 - y1) > abs(x2 - x1)
    if (x1, x2) == (19, 24):  # keep the body clear of the wires in the center gap
        mx = 20.45
    o = line(pts, "#888", 2.6)
    if p["kind"] == "cap":
        o += box(mx, my, 1.1, .7, "#e8a33d", r=8)
        return o + text((mx, my + .8), f"{p['id']} {val}", 11, bold=True)
    x, y = px((mx, my))
    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
    o += f'<rect x="{x - 1.25 * S:.1f}" y="{y - 7:.1f}" width="{2.5 * S}" height="14" rx="5" fill="#ecd9b0" stroke="#7a5c1e" transform="rotate({angle:.1f} {x:.1f} {y:.1f})"/>'
    if vertical:
        return o + text((mx + .02, my), f"{p['id']} {val}", 11 if len(val) < 7 else 9, bold=True, rot=-90, halo=False)
    return o + text((mx, my), f"{p['id']} {val}", 10, bold=True, halo=False)


def part(p, val):
    k, at = p["kind"], {pin: xy(h) for pin, h in p["leads"].items()}
    pins = "".join(dot(q) for q in at.values())
    if k in ("res", "cap"):
        return two_lead(p, val) + pins
    first = next(iter(at.values()))
    x, y = first
    if k == "npn":
        o = box(x, y + 1, 1.3, 2.7, "#3a3a3a", "#000", 10) + line([(x + .65, y - .2), (x + .65, y + 2.2)], "#ffd34d", 3)
        o += "".join(text((q[0], q[1]), n, 11, "#fff", halo=False, bold=True) for n, q in at.items())
        return o + text((x - 1.1, y - .75), f"{p['id']} {val}", 11, bold=True)
    if k == "led":
        y -= .5
        o = box(x + 1.6, y, 2.2, 1.9, "#a9c7f5", "#1c4f9c", 9) + line([(x + .6, y - .95), (x + .6, y + .95)], "#1c4f9c", 5)
        o += text((x - .75, at["K"][1]), "K", 11, bold=True) + text((x - .75, at["A"][1]), "A", 11, bold=True)
        return o + pins + line([(x + 2.9, y), (x + 9, y)], "#c2185b", 2, "7 5") + \
            text((x + 9.3, y - .5), f"{p['id']} {val}", 12, anchor="end", bold=True) + \
            text((x + 9.3, y + .6), "beam → right", 11, "#c2185b", "end")
    if k == "tsop":
        o = box(x + .5, y + 1, 1.1, 2.5, "#333", "#000") + box(x + 1.4, y + 1, .8, 1.5, "#555", "#000", 9)
        o += "".join(text((x - .3, q[1]), n, 10, "#222", "end", bold=True) for n, q in at.items())
        return o + pins + text((x + 5, y + .5), f"{p['id']} {val}", 12, anchor="start", bold=True) + \
            text((x + 5, y + 1.5), "dome faces right", 11, "#c2185b", "start")
    if k == "ecap":
        cx, cy = px((x, y + .5))
        return f'<circle cx="{cx}" cy="{cy}" r="{.95 * S}" fill="#5b86c4" fill-opacity=".85" stroke="#234"/>' + pins + \
            text((x + .45, y), "+", 14, "#fff", halo=False, bold=True) + text((x + .45, y + 1), "−", 14, "#fff", halo=False, bold=True) + \
            text((x, y + .5), p["id"], 10, "#fff", halo=False, bold=True)
    if k == "dip":
        ex, ey = at["8"]
        o = box((x + ex) / 2, (y + ey) / 2, 2.4, 7, "#333", "#000") + \
            f'<circle cx="{px(((x + ex) / 2, 0))[0]}" cy="{px((0, y + .4))[1]}" r="8" fill="#fbfaf6"/>'
        o += "".join(text((q[0] + (-.55 if q[0] > ex else .55), q[1]), n, 10, "#fff", halo=False, bold=n == "1") for n, q in at.items())
        o += pins + dot(at["1"], 6, "#ffd34d")
        return o + text(((x + ex) / 2, (y + ey) / 2), f"{p['id']} {val}", 11, "#fff", halo=False, bold=True, rot=-90)
    if k == "button":
        cx, cy = (at["1"][0] + at["2"][0]) / 2, y + 1
        c = px((cx, cy))
        return box(cx, cy, 4.7, 4.7, "#d8dbe0", "#444", 5, 'fill-opacity=".9"') + \
            f'<circle cx="{c[0]}" cy="{c[1]}" r="{1.35 * S}" fill="#b9bfc9" stroke="#444"/>' + pins + \
            text((cx, cy - .3), p["id"], 13, bold=True, halo=False) + text((cx, cy + .6), val, 12, halo=False)
    if k == "amp":
        o = box(x + 2.75, y + 3, 7.5, 7, "#6a3fa0", "#2d1650", 4, 'fill-opacity=".9"') + box(x + 5.6, y + 3, 1.8, 3.2, "#3f9d57", "#134")
        o += "".join(text((x + .4, q[1]), n, 11, "#fff", "start", False, True) for n, q in at.items())
        return o + pins + text((x + 3.4, y + .4), f"{p['id']} {val}", 11, "#fff", halo=False, bold=True) + \
            text((x + 6.8, y + 2.4), "Speaker", 12, anchor="start", bold=True) + text((x + 6.8, y + 3.4), "A8: + and −", 11, anchor="start")
    if k == "pd":
        o = box(x + .3, y + 1, .7, 2.2, "#222", "#000") + box(x + .75, y + 1, .25, 1.6, "#7a1f1f", "#000", 1)
        o += text((x - .5, y), "K", 11, bold=True) + text((x - .5, y + 2), "A", 11, bold=True)
        return o + pins + text((x + 5, y + .5), f"{p['id']} {val}", 12, anchor="start", bold=True) + \
            text((x + 5, y + 1.5), "faces right; one unit only", 11, "#c2185b", "start")
    raise ValueError(k)


def route(p):
    pts = [xy(h) for h in p["leads"].values()]
    if p["kind"] == "lead":
        start = p["via"][0] if p["via"] else pts[0]
        edge = -5.8 if p["side"] == "L" else 33.8
        return [(edge, start[1]), *p["via"], pts[0]]
    return [pts[0], *p["via"], pts[1]]


def draw_wire(p):
    pts, c = route(p), p["color"]
    o = line(pts, "#fff", 6.5) + line(pts, "#222", 4.6) + line(pts, HEX[c], 3)
    o += dot(pts[-1], 4, HEX[c]) + (dot(pts[0], 4, HEX[c]) if p["kind"] == "wire" else "")
    if p["kind"] == "lead":
        x, y = pts[0]
        left = p["side"] == "L"
        o += text((x + (-.2 if left else .2), y), p["value"], 12, anchor="end" if left else "start", bold=True)
    return o


def wire_tag(p):
    """The ID, on the last long horizontal run (near the target); for off-board wires, at the outer end."""
    pts = route(p)
    segs = [(a, b, math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    a, b, length = next((s for s in reversed(segs) if s[2] > 1.8 and s[0][1] == s[1][1]), max(segs, key=lambda s: s[2]))
    n = .8 / length if p["kind"] == "lead" else .5
    return tag((a[0] + (b[0] - a[0]) * n, a[1] + (b[1] - a[1]) * n), p["id"], p["color"])


def drawing(phase):
    show = [p for p in PARTS if p["phase"] <= phase]
    old, new = ([p for p in show if is_new(p, phase) == f] for f in (False, True))
    is_wire = lambda p: p["kind"] in ("wire", "lead")
    layer = lambda ps: "".join(part(p, value(p, phase)) for p in ps if not is_wire(p)) + \
        "".join(draw_wire(p) for p in ps if is_wire(p))
    ghost = "".join(part(p, p["value"]) for p in PARTS if p["phase"] == RESERVED and not is_wire(p))
    body = [board(), esp32(), f'<g opacity=".13">{ghost}</g>', f'<g opacity=".3">{layer(old)}</g>', layer(new),
            "".join(wire_tag(p) for p in new if is_wire(p)),
            text((14, -3.9), f"Phase {phase}: new parts in full color, earlier phases dimmed", 20, bold=True, halo=False),
            text((14, -2.6), "Seen from above. Row 1 = USB end. Left edge = you; right edge = the other unit.", 14, halo=False),
            text((39.8, 44.3), "reserved: LED2, Q2 (MVP)", 11, "#888", "end")]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W * S:.0f} {H * S:.0f}" font-family="Helvetica, Arial, sans-serif">' \
        f'<rect width="100%" height="100%" fill="#fff"/>{"".join(body)}</svg>\n'


# ---------- Checklist tables ----------
def name(hole):
    if hole[1] in "+-":
        return f"{hole[:2].replace('-', '−')} rail, row {hole[2:]}"
    return f"{hole[0]}-{hole[1:]}"


def table(phase):
    rows = ["| ✓ | ID | From | To | Part or color | Note |", "|---|---|---|---|---|---|"]
    for p in PARTS:
        if not is_new(p, phase):
            continue
        holes = [name(h) for h in p["leads"].values()]
        what = f"{p['value']} wire" if p["kind"] == "wire" else value(p, phase)
        if p["kind"] == "lead":
            frm, to, what = p["value"], holes[0], f"{p['color']} wire"
        elif p["kind"] in ("wire", "res", "cap"):
            frm, to = holes
        else:
            pins = [f"{pin} {h}" for pin, h in zip(p["leads"], holes)]
            half = (len(pins) + 1) // 2
            frm, to = ", ".join(pins[:half]), ", ".join(pins[half:])
        rows.append(f"| ☐ | {p['id']} | {frm} | {to} | {what} | {p['note']} |")
    return "\n".join(rows)


if __name__ == "__main__":
    readme = OUT / "README.md"
    s = readme.read_text() if readme.exists() else ""
    for phase in (1, 2, 3, 4):
        (OUT / f"phase-{phase}.svg").write_text(drawing(phase))
        s = re.sub(rf"(<!-- table {phase} -->\n).*?(<!-- end -->)", lambda m: m[1] + table(phase) + "\n" + m[2], s, flags=re.S)
    if s:
        readme.write_text(s)
