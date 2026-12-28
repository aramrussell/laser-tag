"""Checks layout.py against the wiring tables and pin map. Run: python hardware/breadboard/check.py"""
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from layout import ESP, PARTS, node, xy

# Expected nets, transcribed from hardware/wiring/README.md (not from layout.py). "part.pin"; "2N/3N" GPIOs as "gpioN".
NETS = """
+5V: 5V E3.1 E8.1 L3.2 U1.14 D3c.1 D7 AMP.VIN P11
3V3: 3V3 R1.1 R5a.1 R6a.1 T1.2 PD.K
GND: GND E2.2 Q1.E E7.2 Q2.E L2.2 Q3.E R2.- RX1.GND R5b.- RX2.GND R6b.- RX3.GND T3 SW1.4 SW2.4 SW3.4 SW4.4 \
 U1.1 U1.4 U1.5 U1.7 U1.9 U1.10 U1.12 U1.13 D3c.2 D8 AMP.GND PD3.1 P12 S2.2 S3.2
beam in: gpio4 E1.1 | beam base: E1.2 E2.1 Q1.B | beam C: Q1.C LED1.K | beam A: LED1.A E3.2
prec in: gpio5 E6.1 | prec base: E6.2 E7.1 Q2.B | prec C: Q2.C LED2.K | prec A: LED2.A E8.2
laser in: gpio42 L1.1 | laser base: L1.2 L2.1 Q3.B | laser -: Q3.C L4 | laser +: L3.1 L3w
rx1 vs: R1.2 R2.+ RX1.VS | rx2 vs: R5a.2 R5b.+ RX2.VS | rx3 vs: R6a.2 R6b.+ RX3.VS
rx1: gpio6 RX1.OUT | rx2: gpio7 RX2.OUT | rx3: gpio15 RX3.OUT
trigger: gpio16 T1.1 T2 | shield: gpio17 SW1.1 | reload: gpio18 SW2.1 | mode: gpio8 SW3.1 | laser btn: gpio9 SW4.1
data in: gpio10 U1.2 | data 5V: U1.3 D6.1 | din: D6.2 D6w
bclk: gpio11 AMP.BCLK | lrc: gpio12 AMP.LRC | i2s: gpio13 AMP.DIN | sd: gpio14 AMP.SD
photo: gpio2 PD.A PD3.2 | pack: S1w S1.1 | sense: gpio1 S1.2 S2.1 S3.1
"""
SPAN = {"res": (4, 8), "cap": (2, 5), "ecap": (1, 1), "led": (1, 1), "pd": (2, 2)}  # lead spacing, 0.1 inch
RAIL_ROWS = {r for s in range(3, 58, 6) for r in range(s, s + 5)}
# Under the ESP32 (either width, antenna end included) or the amp board
COVERED = {f"L{c}{r}" for c in "ij" for r in range(1, 23)} | {f"R{c}{r}" for c in "ab" for r in range(1, 23)} \
    | {f"Ri{r}" for r in range(6, 13)} | {f"R{s}{r}" for s in "+-" for r in range(5, 14)} \
    | {f"M{s}{r}" for s in "+-" for r in range(1, 23)}

errors = []
root = {}


def find(n):
    while root.setdefault(n, n) != n:
        n = root[n]
    return n


# Holes: one lead each, and none hidden or off the board
used = Counter(h for p in PARTS for h in p["leads"].values())
for col in ("Rb", "Rc"):  # both possible ESP32 widths
    used_esp = used + Counter(f"{col}{r}" for r in range(1, 23)) + Counter(f"Lh{r}" for r in range(1, 23))
    errors += [f"{h}: {n} leads" for h, n in used_esp.items() if n > 1]
errors += [f"{h}: covered" for h in used if h in COVERED]
errors += [f"{h}: no such rail hole" for h in used if h[1] in "+-" and int(h[2:]) not in RAIL_ROWS]
errors += [f"{h}: no such row" for h in used if not 1 <= int(h[2:]) <= 63]

# Electrical: breadboard strips and wires join; every other part keeps its leads apart
terminals = defaultdict(set)
esp_nodes = Counter()
for label, pin_hole, wire_hole in ESP.values():
    assert node(wire_hole) == node(pin_hole)
    terminals[node(pin_hole)].add(f"gpio{label}" if label.isdigit() else label)
    esp_nodes[node(pin_hole)] = 0
for p in PARTS:
    for pin, h in p["leads"].items():
        if node(h) in esp_nodes:
            esp_nodes[node(h)] += 1
        if p["kind"] == "lead":
            terminals[node(h)].add(p["id"])
        elif p["kind"] != "wire":
            terminals[node(h)].add(f"{p['id']}.{pin}")
    if p["kind"] == "wire":
        a, b = map(node, p["leads"].values())
        root[find(a)] = find(b)
    elif p["kind"] in SPAN:
        d, (lo, hi) = math.dist(*map(xy, p["leads"].values())), SPAN[p["kind"]]
        if not lo <= d <= hi:
            errors.append(f"{p['id']}: leads {d:.1f} apart, want {lo}-{hi}")
errors += [f"ESP32 {n}: {c} wires" for n, c in esp_nodes.items() if c > 1]

actual = defaultdict(set)
for n, t in terminals.items():
    actual[find(n)] |= t
expected = [set(line.split(":", 1)[1].split()) for line in re.split(r"[|\n]", NETS.strip())]
actual = list(actual.values())
listed = set().union(*expected)
for want in expected:
    if want not in actual:
        got = [t for t in actual if t & want]
        errors.append(f"net {sorted(want)} built as {[sorted(t) for t in got]}")
errors += [f"unexpected join {sorted(t)}" for t in actual if len(t) > 1 and t not in expected and not t & listed]
idle = {t for net in actual if len(net) == 1 for t in net} - listed

# Pin map: each GPIO's header position agrees with specs.md
pinmap = (Path(__file__).parent.parent / "pinmap.md").read_text()
rows = re.findall(r"\| \*\*(\d+)\*\* \| (J[13]-\d+) \|", pinmap)
errors += [f"pin map: GPIO {g} at {h}, specs say {ESP[h][0]}" for g, h in rows if ESP[h][0] != g]

print(*errors, sep="\n")
print(f"{len(PARTS)} parts and wires, {sum(used.values())} holes, {len(expected)} nets, {len(rows)} pin map rows: "
      f"{len(errors)} errors\nUnconnected on purpose: {' '.join(sorted(idle))}")
if errors:
    raise SystemExit(1)
