"""Wiring schematics for one gun, the power side and the bench rig.

Regenerate the SVGs after any change (schemdraw is not in environment.yml):
    pip install schemdraw==0.23
    python hardware/wiring/draw.py
Values come from docs/plan.md §5; GPIOs from hardware/pinmap.md.
"""
from pathlib import Path

import schemdraw
import schemdraw.elements as elm

OUT = Path(__file__).parent
schemdraw.config(unit=2.5, fontsize=11)


def save(d, name):
    d.save(str(OUT / f"{name}.svg"))


def pin_tag(label, theta=180):
    """GPIO / net flag at the current position."""
    return elm.Tag(theta=theta, width=0.4 + 0.17 * len(label)).label(label, fontsize=10)


def npn_switch(d, gpio, rbase, load, transistor, x=0):
    """Low-side NPN: 5V -> load elements (top to bottom) -> collector.
    Base resistor from the GPIO, 10 k pull-down base to emitter."""
    elm.Vdd().at((x, 0)).label("5V")
    for make in load:
        make()
    q = elm.BjtNpn(circle=True).right().anchor("collector").label(transistor, "right")
    elm.Ground().at(q.emitter)
    elm.Line().left().at(q.base).length(1)
    b = d.here
    elm.Dot()
    elm.Resistor().left().label(rbase)
    pin_tag(gpio)
    elm.Resistor().down().at(b).label("10k", loc="bottom")
    elm.Ground()
    return q


def emitter_load(r, note):
    return [
        lambda: elm.Resistor().down().label(r, loc="bottom").label(note, loc="top", fontsize=9),
        lambda: elm.LED().down().label("TSAL6100", loc="bottom").label("long lead = A", loc="top", fontsize=9),
    ]


# ---------- Gun: transistor drives ----------
def gun_drives():
    with schemdraw.Drawing(show=False) as d:
        elm.Label().at((0, 1.6)).label("IR beam emitter (GPIO 4)", fontsize=12)
        npn_switch(d, "GPIO 4", "220Ω", emitter_load("22Ω ½W", ""), "2N4401", x=0)
        elm.Label().at((9, 1.6)).label("Precision emitter (GPIO 5, MVP late)", fontsize=12)
        npn_switch(d, "GPIO 5", "220Ω", emitter_load("22Ω ½W", ""), "2N4401", x=9)
        elm.Label().at((18, 1.6)).label("Aim laser (GPIO 42)", fontsize=12)
        npn_switch(d, "GPIO 42", "1k", [
            lambda: elm.Resistor().down().label("47Ω+", loc="bottom").label("dimming", loc="top", fontsize=9),
            lambda: elm.Lamp().down().label("laser 5V", loc="bottom").label("red +", loc="top", fontsize=9),
        ], "2N3904", x=18)
        save(d, "gun-drives")


# ---------- Gun: LED strip buffer ----------
def gun_strip():
    with schemdraw.Drawing(show=False) as d:
        ic = elm.Ic(
            pins=[
                elm.IcPin(name="GND", pin="7", side="left"),
                elm.IcPin(name="1A", pin="2", side="left"),
                elm.IcPin(name="1OE", pin="1", side="left"),
                elm.IcPin(name="OE", pin="4,10,13", side="bottom", anchorname="uOE"),
                elm.IcPin(name="A", pin="5,9,12", side="bottom", anchorname="uA"),
                elm.IcPin(name="VCC", pin="14", side="right"),
                elm.IcPin(name="1Y", pin="3", side="right"),
            ],
            size=(4, 4), pinspacing=1.2,
        ).right().label("SN74HCT125N", "bottom", ofst=1.6)
        elm.Line().left().at(ic["1A"]).length(1.5)
        pin_tag("GPIO 10")
        elm.Line().left().at(ic["1OE"]).length(0.8)
        elm.Ground()
        elm.Line().left().at(ic.GND).length(0.8)
        elm.Ground()
        elm.Line().down().at(ic.uOE).length(0.8)
        elm.Ground()
        elm.Line().down().at(ic.uA).length(0.8)
        elm.Ground()
        elm.Label().at((ic.uOE[0] - 0.5, ic.uOE[1] - 2.2)).label("unused 2–4: OE and A to GND", fontsize=9, loc="right", halign="left")
        elm.Line().right().at(ic.VCC).length(1)
        v = d.here
        elm.Dot()
        elm.Capacitor().down().at(v).label("100nF at pin 14", loc="bottom")
        elm.Ground()
        elm.Line().right().at(v).length(1)
        pin_tag("5V", theta=0)
        elm.Line().right().at(ic["1Y"]).length(2.5)
        elm.Resistor().right().label("330Ω")
        pin_tag("strip DIN (first LED)", theta=0)
        # strip supply
        elm.Vdd().at((16, 1)).label("5V")
        elm.Line().down().length(0.5)
        elm.Dot()
        p = d.here
        elm.Capacitor(polar=True).down().label("1000µF 10V", loc="bottom")
        elm.Ground()
        elm.Line().right().at(p).length(1.5)
        pin_tag("strip +5V", theta=0)
        elm.Label().at((16, -4)).label("Cap at the strip's input pads.\nStrip GND to the same ground.", fontsize=9)
        save(d, "gun-strip")


# ---------- Gun: inputs (receivers, trigger, buttons) ----------
def gun_inputs():
    with schemdraw.Drawing(show=False) as d:
        x = 0
        for gpio, use in (("GPIO 6", "gun"), ("GPIO 7", "vest front, MVP"), ("GPIO 15", "vest back, MVP")):
            elm.Label().at((x + 1, 1.6)).label(f"TSOP38256 ({use})", fontsize=11)
            elm.Vdd().at((x, 0)).label("3V3")
            elm.Resistor().down().label("100Ω", loc="bottom")
            elm.Dot()
            n = d.here
            elm.Capacitor(polar=True).down().label("4.7µF", loc="bottom")
            elm.Ground()
            elm.Line().right().at(n).length(2)
            ic = elm.Ic(
                pins=[elm.IcPin(name="VS", pin="3", side="top"),
                      elm.IcPin(name="GND", pin="2", side="bottom"),
                      elm.IcPin(name="OUT", pin="1", side="right")],
                size=(1.6, 1.4),
            ).right().anchor("VS")
            elm.Ground().at(ic.GND)
            elm.Line().right().at(ic.OUT).length(0.8)
            pin_tag(gpio, theta=0)
            x += 9
        # trigger
        elm.Label().at((1, -7.5)).label("Trigger (microswitch)", fontsize=11)
        elm.Vdd().at((0, -8.5)).label("3V3")
        elm.Resistor().down().label("1k", loc="bottom")
        elm.Dot()
        n = d.here
        elm.Switch().down().label("trigger", loc="bottom")
        elm.Ground()
        elm.Line().right().at(n).length(1.5)
        pin_tag("GPIO 16", theta=0)
        # buttons with internal pull-ups
        elm.Label().at((12, -6.3)).label("Buttons (internal pull-ups, active low)", fontsize=11)
        for i, (gpio, name) in enumerate((("GPIO 17", "shield"), ("GPIO 18", "reload"),
                                          ("GPIO 8", "mode"), ("GPIO 9", "laser"))):
            bx = 8 + i * 3.6
            pin_tag(gpio, theta=90).at((bx, -8.5))
            elm.Button().down().at((bx, -8.5)).label(name, loc="bottom")
            elm.Ground()
        save(d, "gun-inputs")


# ---------- Gun: audio ----------
def gun_audio():
    with schemdraw.Drawing(show=False) as d:
        ic = elm.Ic(
            pins=[elm.IcPin(name="BCLK", side="left"), elm.IcPin(name="LRC", side="left"),
                  elm.IcPin(name="DIN", side="left"), elm.IcPin(name="SD", side="left"),
                  elm.IcPin(name="GAIN", side="left"),
                  elm.IcPin(name="−", side="right", anchorname="spk_n"),
                  elm.IcPin(name="+", side="right", anchorname="spk_p"),
                  elm.IcPin(name="GND", side="right"), elm.IcPin(name="VIN", side="right")],
            pinspacing=1.2, size=(3, 6.5),
        ).right().label("MAX98357A breakout", "bottom", ofst=0.4)
        for p, g in (("BCLK", "GPIO 11"), ("LRC", "GPIO 12"), ("DIN", "GPIO 13"), ("SD", "GPIO 14")):
            elm.Line().left().at(ic[p]).length(1.2)
            pin_tag(g)
        elm.Line().left().at(ic.GAIN).length(1.2)
        elm.Label().label("open = 9 dB", loc="left", fontsize=9)
        elm.Line().right().at(ic.VIN).length(1.2)
        pin_tag("5V", theta=0)
        elm.Line().right().at(ic.GND).length(1.2)
        pin_tag("GND", theta=0)
        elm.Line().right().at(ic.spk_p).length(2.5)
        sp = elm.Speaker().right().anchor("in1").label("4Ω 3W", loc="right")
        elm.Wire("-|").at(ic.spk_n).to(sp.in2)
        save(d, "gun-audio")


# ---------- Power side ----------
def power():
    with schemdraw.Drawing(show=False) as d:
        # cells, bottom to top: Cell 1 (−) at the bottom
        c1 = elm.Battery().up().at((0, 0)).reverse()
        elm.Dot()
        mid = d.here
        c2 = elm.Battery().up().reverse()
        elm.Label().at((-0.6, 1.25)).label("Cell 1\n21700", loc="left", halign="right")
        elm.Label().at((-0.6, 3.75)).label("Cell 2\n21700", loc="left", halign="right")
        for y in (0.1, 2.6):
            elm.Label().at((0.5, y + 2.2)).label("+", fontsize=12)
        bms = elm.Ic(
            pins=[elm.IcPin(name="0V (B−)", pin="①", side="left"),
                  elm.IcPin(name="4.2V (BM)", pin="②", side="left"),
                  elm.IcPin(name="8.4V (B+)", pin="③", side="left"),
                  elm.IcPin(name="⊖ P−", side="right"),
                  elm.IcPin(name="⊕ P+", side="right")],
            pinspacing=2.5, edgepadH=0.6, size=(3, 7.5),
        ).right().at((5, 0)).anchor("0V (B−)").label("HW-391 BMS", "top", ofst=0.4)
        elm.Line().right().at(c1.start).to(bms["0V (B−)"]).label("①", fontsize=10)
        elm.Line().right().at(mid).to(bms["4.2V (BM)"]).label("②", fontsize=10)
        elm.Line().right().at(c2.end).to(bms["8.4V (B+)"]).label("③", fontsize=10)
        # charger above
        ch = elm.Ic(
            pins=[elm.IcPin(name="B−", side="left"), elm.IcPin(name="BM", side="left"),
                  elm.IcPin(name="B+", side="left"), elm.IcPin(name="NTC", side="right"),
                  elm.IcPin(name="USB-C", side="right")],
            pinspacing=1.5, size=(3, 5),
        ).right().at((14, 10)).anchor("B−").label("IP2326 charger", "top", ofst=0.3)
        elm.Line().right().at(ch.NTC).length(0.8)
        elm.Label().label("see note: NTC", loc="right", fontsize=9)
        elm.Line().right().at(ch["USB-C"]).length(0.8)
        elm.Label().label("port in frame wall", loc="right", fontsize=9)
        # P+ and P− nodes
        elm.Line().right().at(bms["⊕ P+"]).length(2.5)
        pp = d.here
        elm.Dot()
        elm.Line().right().at(bms["⊖ P−"]).length(1.5)
        pm = d.here
        elm.Dot()
        elm.Wire("|-").at(pp).to(ch["B+"])
        elm.Wire("|-").at(pm).to(ch["B−"])
        # balance wire: own route down to the cell midpoint row
        elm.Wire("-|").at(ch.BM).to((2.8, mid[1]))
        elm.Dot()
        elm.Label().at((3.0, mid[1] + 3)).label("charger BM\n→ cell midpoint", loc="right", fontsize=9, halign="left")
        # main path
        elm.Line().right().at(pp).length(1.5)
        elm.Fuse().right().label("3A blade", loc="top")
        elm.Switch().right().label("KCD1", loc="top")
        elm.Line().right().length(1)
        elm.Dot()
        sw = d.here
        bk = elm.Ic(
            pins=[elm.IcPin(name="IN−", side="left"), elm.IcPin(name="IN+", side="left"),
                  elm.IcPin(name="OUT−", side="right"), elm.IcPin(name="OUT+", side="right")],
            pinspacing=1.5, size=(2.5, 3),
        ).right().anchor("IN+").label("Mini560 5V", "top", ofst=0.3)
        elm.Wire("|-").at(pm).to(bk["IN−"])
        elm.Line().right().at(bk["OUT+"]).length(1.5)
        o = d.here
        elm.Dot()
        elm.Capacitor(polar=True).down().length(3).label("470µF\n10V", loc="bottom")
        g = d.here
        elm.Line().right().at(o).length(2.5)
        elm.Dot()
        o2 = d.here
        elm.Capacitor().down().length(3).label("100nF", loc="bottom")
        elm.Wire("-|").at(bk["OUT−"]).to(g)
        elm.Line().right().at(g).to((o2[0], g[1]))
        elm.Dot()
        elm.Line().right().at(o2).length(1.5)
        pin_tag("+5V rail", theta=0)
        elm.Line().right().at((o2[0], g[1])).length(1.5)
        pin_tag("GND", theta=0)
        # battery sense from the switched pack
        elm.Line().down().at(sw).length(2.5)
        elm.Resistor().down().label("100k", loc="bottom")
        elm.Dot()
        s = d.here
        elm.Resistor().down().label("33k", loc="bottom")
        elm.Ground()
        elm.Line().left().at(s).length(2)
        elm.Dot()
        s2 = d.here
        elm.Capacitor().down().label("100nF", loc="bottom")
        elm.Ground()
        elm.Line().left().at(s2).length(1)
        pin_tag("GPIO 1 (J3-4)")
        elm.Label().at((sw[0] + 1.5, s[1] - 1.5)).label(
            "8.4 V → 2.08 V\n7.0 V → 1.74 V\n63 µA, only when on", fontsize=9, loc="right", halign="left")
        notes = (
            "Gauge: cells, BMS, fuse, switch and buck links 18 AWG (fuse holder leads 16 AWG); charger B+/B− 20 AWG; BM and sense 26 AWG.",
            "+5V rail → ESP32 5V (J1-21), strip, emitters, amp, laser.  GND → ESP32 GND (J1-22) and every return.",
            "3V3 for the receivers comes from the ESP32's LDO (J1-1/2): see gun-inputs.svg.",
            "Connect the cells last: ① 0V, ② 4.2V, ③ 8.4V. Then charge once to wake the BMS.",
        )
        for i, t in enumerate(notes):
            elm.Label().at((-3, -2.5 - 0.6 * i)).label(t, fontsize=10, loc="right", halign="left")
        save(d, "power")


# ---------- Bench rig ----------
def rig():
    with schemdraw.Drawing(show=False) as d:
        elm.Label().at((0, 1.6)).label("Rig emitter (GPIO 4), 5V from USB", fontsize=12)
        npn_switch(d, "GPIO 4", "220Ω", emitter_load("39Ω", ""), "2N4401", x=0)
        elm.Label().at((10, 1.6)).label("BPW34 photodiode (GPIO 2)", fontsize=12)
        elm.Vdd().at((10, 0)).label("3V3")
        elm.Photodiode().down().reverse().label("BPW34", loc="bottom").label("cathode up", loc="top", fontsize=9)
        elm.Dot()
        n = d.here
        elm.Resistor().down().label("1k", loc="bottom")
        elm.Ground()
        elm.Line().right().at(n).length(1.5)
        pin_tag("GPIO 2 (J3-5)", theta=0)
        save(d, "rig")


if __name__ == "__main__":
    for f in (gun_drives, gun_strip, gun_inputs, gun_audio, power, rig):
        f()
