"""The one breadboard layout, shared by every phase drawing, table and check.

Holes: board (L or R) + column a-j + row 1-63, e.g. "Rg36". Rails: "M+25" is the middle rail's
3V3 line beside row 25. Rails: L+ R+ = 5 V, M+ = 3V3, L- M- R- = GND.
IDs follow hardware/wiring/README.md; a "w" suffix is the wire that brings that ID's signal to its part.
"""
import re
from pathlib import Path

HEADER_TABLE = (Path(__file__).parent.parent / "specs.md").read_text()


def _esp():
    """ESP32 pins from the header table in specs.md. USB end at row 1, so header pin 1 is at row 22,
    J1 is on board R and J3 on board L. Second value: the hole its wire uses."""
    pins = {}
    for n, j1, j3 in re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \|$", HEADER_TABLE, re.M)[:22]:
        row = 23 - int(n)
        pins[f"J1-{n}"] = (j1.split()[0], f"Rb{row}", f"Re{row}")
        pins[f"J3-{n}"] = (j3.split()[0], f"Lh{row}", f"Lf{row}")
    return pins


ESP = _esp()
PARTS = []  # dicts: id, phase, kind, value, leads {pin: hole}, note, via, color


def add(phase, id, kind, value, leads, note="", via=(), color=None):
    PARTS.append(dict(id=id, phase=phase, kind=kind, value=value, leads=leads, note=note, via=via, color=color))


def wire(phase, id, a, b, color, note="", via=()):
    add(phase, id, "wire", color, {"1": a, "2": b}, note, via, color)


def two(phase, id, kind, value, a, b, note=""):
    add(phase, id, kind, value, {"1": a, "2": b}, note)


def lead(phase, id, hole, color, label, side, note="", via=()):
    """A wire that leaves the breadboard."""
    add(phase, id, "lead", label, {"1": hole}, note, via, color)
    PARTS[-1]["side"] = side


def gpio(phase, id, header, to, color, lane, right=False):
    """Long signal wire from an ESP32 pin, down the center gap of board R at x = lane."""
    a = ESP[header][2]
    y0, y1 = int(a[2:]), int(to[2:])
    via = [(lane, y0), (lane, y1)] if to[0] == "R" else [(lane, y0), (lane, y1 - .5), (12.2, y1 - .5), (12.2, y1)]
    wire(phase, id, a, to, color, f"GPIO {ESP[header][0]} ({header})", via)


def npn(phase, prefix, name, value, m, base_r, rail_10k, rail_e):
    """Low-side switch on board R, rows m to m+5: collector m, base m+1, emitter m+2, GPIO m+5."""
    add(phase, name, "npn", value, {"C": f"Rd{m}", "B": f"Rd{m+1}", "E": f"Rd{m+2}"}, "Flat side toward column e")
    two(phase, f"{prefix}1", "res", base_r, f"Rc{m+5}", f"Rc{m+1}", "Base resistor")
    two(phase, f"{prefix}2", "res", "10 kΩ", f"Rb{m+1}", f"M-{rail_10k}", "Pull-down")
    wire(phase, f"{prefix}5", f"Ra{m+2}", f"M-{rail_e}", "black", "Emitter to GND")


def emitter(phase, ids, q, led, m, value, header, color, lane, rails):
    """IR emitter. ids are the five wiring-table IDs' numbers, offset for the precision copy."""
    e = [f"E{i}" for i in ids]
    npn(phase, "E", q, "2N4401", m, "220 Ω", *rails)
    for p, new in zip(PARTS[-3:], (e[0], e[1], e[4])):
        p["id"] = new
    gpio(phase, e[0] + "w", header, f"Re{m+5}", color, lane)
    wire(phase, e[3], f"Re{m}", f"Rf{m}", "white", "Collector to LED cathode")
    add(phase, led, "led", "TSAL6100", {"K": f"Rj{m}", "A": f"Rj{m-1}"}, "Flat / short lead = K. Bend to point right")
    two(phase, e[2], "res", value, f"Rg{m-5}", f"Rg{m-1}", "Emitter current")
    wire(phase, e[2] + "w", f"Rj{m-5}", f"R+{m-4}", "red", "+5V to the resistor")


def receiver(phase, name, ids, n, header, color, lane, rail3):
    r1, r1w, r2, r3, r4 = ids
    add(phase, name, "tsop", "TSOP38256", {"VS": f"Rj{n}", "GND": f"Rj{n+1}", "OUT": f"Rj{n+2}"}, "Dome faces right")
    wire(phase, r1w, f"M+{rail3}", f"Ra{n}", "orange", "3V3 to the filter")
    two(phase, r1, "res", "100 Ω", f"Rc{n}", f"Rf{n}", "Supply filter")
    add(phase, r2, "ecap", "4.7 µF", {"+": f"Rh{n}", "-": f"Rh{n+1}"}, "Stripe = −")
    wire(phase, r3, f"Rg{n+1}", f"M-{n+1}", "black", "Receiver GND")
    gpio(phase, r4, header, f"Rg{n+2}", color, lane)


# ---------- Phase 1: rails, beam emitter, gun receiver ----------
wire(1, "P13", "Re2", "R+3", "red", "ESP32 5V (J1-21)", [(30.5, 2)])
wire(1, "P14a", "Re1", "R-3", "black", "ESP32 GND (J1-22)", [(31.5, 1)])
wire(1, "P14b", "Lf22", "M-25", "black", "ESP32 GND (J3-1)", [(7, 23), (13.5, 23)])
wire(1, "P15", "Re22", "M+25", "orange", "ESP32 3V3 (J1-1)", [(21, 23), (14.5, 23)])
wire(1, "V1", "R+61", "L+61", "red", "5 V to the left rail", [(30.5, 64.4), (-2.5, 64.4)])
wire(1, "G1", "R-61", "M-59", "black", "Join grounds", [(31.5, 65.2), (12.9, 65.2), (12.9, 59)])
wire(1, "G2", "M-60", "L-61", "black", "Join grounds", [(12.3, 60), (12.3, 63.7), (-3.5, 63.7)])
emitter(1, (1, 2, 3, 4, 5), "Q1", "LED1", 37, "39 Ω", "J1-4", "yellow", 21.5, (37, 39))
receiver(1, "RX1", ("R1", "R1w", "R2", "R3", "R4"), 60, "J1-6", "blue", 21.9, 60)

# ---------- Phase 2: trigger, buttons, receivers 2 and 3 ----------
receiver(2, "RX2", ("R5a", "R5w", "R5b", "R5c", "R5"), 56, "J1-7", "green", 22.1, 55)
receiver(2, "RX3", ("R6a", "R6w", "R6b", "R6c", "R6"), 52, "J1-8", "purple", 22.3, 52)
two(2, "T1", "res", "1 kΩ", "Lh25", "M+27", "Trigger pull-up")
gpio(2, "T1w", "J1-9", "Lj25", "white", 22.5)
lead(2, "T2", "Lf25", "white", "Microswitch COM", "L", "GPIO 16 to COM", [(7, 24.4)])
lead(2, "T3", "L-25", "black", "Microswitch NO", "L")
for i, (name, hdr, col) in enumerate((("Shield", "J1-10", "blue"), ("Reload", "J1-11", "yellow"),
                                      ("Mode", "J1-12", "green"), ("Laser", "J1-15", "purple"))):
    r = 28 + 5 * i
    add(2, f"SW{i+1}", "button", name, {"1": f"Lg{r}", "2": f"Ld{r}", "3": f"Lg{r+2}", "4": f"Ld{r+2}"},
        "12 mm tactile. Legs 1 (signal) and 4 (GND) are used")
    gpio(2, f"B{i+1}", hdr, f"Lj{r}", col, 22.7 + .2 * i)
    wire(2, f"B{i+1}g", f"La{r+2}", f"L-{r+2}", "black", f"{name} button to GND")

# ---------- Phase 3: LED strip, amp, laser, photodiode ----------
U1 = dict(zip(map(str, range(1, 15)), [f"Lf{r}" for r in range(56, 49, -1)] + [f"Le{r}" for r in range(50, 57)]))
add(3, "U1", "dip", "SN74HCT125N", U1, "Notch toward row 63")
gpio(3, "D1", "J1-16", "Lj55", "green", 23.5)
wire(3, "D2", "Lj56", "M-55", "black", "Pin 1 (1OE) to GND")
wire(3, "D3", "Lb56", "L+58", "red", "Pin 14 (VCC) to +5V", [(1, 58)])
two(3, "D3c", "cap", "100 nF", "La56", "L-57", "Pin 14 to GND")
wire(3, "D4", "Lj50", "M-49", "black", "Pin 7 to GND")
for n, a, b in ((4, "Lj53", "M-54"), (5, "Lj52", "M-52"), (9, "La51", "L-51"), (10, "La52", "L-52"),
                (12, "La54", "L-54"), (13, "La55", "L-55")):
    wire(3, f"D5-{n}", a, b, "black", f"Pin {n} (unused gate) to GND")
two(3, "D6", "res", "330 Ω", "Lh54", "Lh60", "Pin 3 (1Y) to strip data")
lead(3, "D6w", "Lf60", "green", "Strip DIN", "L", "First LED, arrow end")
lead(3, "D7", "L+59", "red", "Strip +5V", "L", "1000 µF across the strip's own pads, + to +5V", [(-2.5, 58.6)])
lead(3, "D8", "L-59", "black", "Strip GND", "L", "", [(-3.5, 59.3)])
add(3, "AMP", "amp", "MAX98357A", dict(zip(("LRC", "BCLK", "DIN", "GAIN", "SD", "GND", "VIN"),
                                         [f"Rj{r}" for r in range(6, 13)])), "Speaker terminal to the right; GAIN open")
for id, hdr, r, col, lane in (("A1", "J1-17", 7, "blue", 21.9), ("A2", "J1-18", 6, "yellow", 22.3),
                              ("A3", "J1-19", 8, "purple", 22.7), ("A4", "J1-20", 10, "white", 23.1)):
    gpio(3, id, hdr, f"Rg{r}", col, lane)
wire(3, "A5", "Rg12", "R+15", "red", "Amp VIN", [(25, 14), (30.5, 14)])
wire(3, "A6", "Rh11", "R-15", "black", "Amp GND", [(26, 13.2), (31.5, 13.2)])
npn(3, "L", "Q3", "2N3904", 25, "1 kΩ", 27, 28)
wire(3, "L1w", ESP["J3-6"][2], "Ra30", "yellow", "GPIO 42 (J3-6)", [(6.3, 17), (6.3, 23.6), (12.6, 23.6), (12.6, 30)])
two(3, "L3", "res", "47 Ω", "Rg27", "R+27", "Laser dimming: raise to dim")
lead(3, "L3w", "Rf27", "red", "Laser red (+)", "R", "", [(24, 28.4)])
lead(3, "L4", "Re25", "black", "Laser black/blue (−)", "R", "Collector", [(21, 24.3)])
add(3, "PD", "pd", "BPW34", {"K": "Rj48", "A": "Rj50"}, "Sensitive face to the right. One unit only")
wire(3, "PD1", "Ri48", "M+49", "orange", "Cathode to 3V3", [(27, 48.8), (14.5, 48.8)])
wire(3, "PD2", ESP["J3-5"][2], "Rg50", "blue", "GPIO 2 (J3-5)", [(5.7, 18), (5.7, 24.1), (12.9, 24.1), (12.9, 49.4), (25, 49.4)])
two(3, "PD3", "res", "1 kΩ", "Rc50", "Rf50", "Photodiode load")
wire(3, "PD3w", "Ra50", "M-51", "black", "Load to GND")

# ---------- Phase 4: 5 V from the buck, battery sense ----------
lead(4, "P11", "R+60", "red", "Buck OUT+", "R", "Thin solid tail. Run flat off the row 63 end", [(30.5, 58.6)])
lead(4, "P12", "R-60", "black", "Buck OUT−", "R", "Thin solid tail. Run flat off the row 63 end", [(31.5, 59.4)])
lead(4, "S1w", "La10", "red", "Switched pack", "L", "From buck IN+. Up to 8.4 V: touches nothing else")
two(4, "S1", "res", "100 kΩ", "Ld10", "Ld16", "Divider top")
two(4, "S2", "res", "33 kΩ", "Lc16", "L-15", "Divider bottom")
two(4, "S3", "cap", "100 nF", "La16", "L-17", "ADC filter")
wire(4, "S4", ESP["J3-4"][2], "Le16", "yellow", "GPIO 1 (J3-4)", [(5, 19), (5, 16)])

# ---------- Reserved: precision emitter (MVP, late). Drawn as an outline ----------
RESERVED = 9
emitter(RESERVED, (6, 7, 8, 9, 10), "Q2", "LED2", 43, "22 Ω ½ W", "J1-5", "yellow", 21.7, (43, 45))

SWAPS = {4: {"E3": "22 Ω ½ W"}}  # same holes, new value


def value(part, phase):
    for ph, swaps in SWAPS.items():
        if phase >= ph and part["id"] in swaps:
            return swaps[part["id"]]
    return part["value"]


def is_new(part, phase):
    return part["phase"] == phase or part["id"] in SWAPS.get(phase, {})


def xy(hole):
    """Position in 0.1 inch units. Nominal 830 geometry; the 0.6 inch across the middle rail is estimated."""
    if hole[1] in "+-":
        return {"L-": -3.5, "L+": -2.5, "M-": 13.5, "M+": 14.5, "R+": 30.5, "R-": 31.5}[hole[:2]], int(hole[2:])
    c = "abcdefghij".index(hole[1])
    return (0 if hole[0] == "L" else 17) + c + (2 if c > 4 else 0), int(hole[2:])


def node(hole):
    """Holes joined inside the breadboard share a node."""
    if hole[1] in "+-":
        return hole[:2]
    return hole[0] + ("a-e" if hole[1] in "abcde" else "f-j") + hole[2:]
