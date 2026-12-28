"""Every dimension of the breadboard frame, in mm. Change numbers here, never in the models.

Each entry is (value, confidence, note):
  measured  owner's caliper reading
  listing   from the part's listing or a datasheet
  estimate  typical size or geometry worked out from other numbers: do not print a final plate on it
  design    our own choice
"""
PITCH = 2.54

DIMS = {
    # Printer
    "bed_x": (250, "listing", "MK4 bed"),
    "bed_y": (210, "listing", "MK4 bed"),
    # Two joined 830s, one touching rail removed
    "bb_width": (98, "estimate", "across both boards; rail holes span 88.9 plus edges"),
    "bb_length": (165, "estimate", "row 1 edge to row 63 edge"),
    "bb_height": (8.5, "estimate", "base to top face, without foam"),
    "bb_row1_edge": (3.8, "estimate", "row 1 hole center to the row 1 end"),
    "bb_right_edge": (4.4, "estimate", "R- rail hole center to the right edge"),
    # Heights above the breadboard's top face
    "led_axis_h": (6, "estimate", "TSAL6100 axis once bent to point right"),
    "rx_axis_h": (12, "estimate", "TSOP38256 dome center"),
    # Off-board parts
    "speaker_d": (40, "listing", "outer diameter"),
    "speaker_depth": (20, "estimate", "rim to back of magnet"),
    "speaker_rim": (2, "estimate", "flat rim width a ring may press on"),
    "amp_x1": (90, "estimate", "amp's terminal end, past the breadboard edge; Adafruit size"),
    "laser_d": (6, "listing", "module body"),
    "laser_len": (14, "estimate", "module body"),
    "msw_l": (27.8, "estimate", "microswitch body; standard V3 size"),
    "msw_w": (15.9, "estimate", "microswitch body, without lever"),
    "msw_t": (10.3, "estimate", "microswitch thickness"),
    "msw_hole_dx": (22.2, "estimate", "hole spacing along the length"),
    "msw_hole_dy": (10.3, "estimate", "hole spacing across"),
    "kcd1_cut_l": (19.2, "estimate", "panel cutout, long side; a mini version is about 13.5"),
    "kcd1_cut_w": (13.0, "estimate", "panel cutout, short side; a mini version is about 8.5"),
    "kcd1_depth": (25, "estimate", "panel face to terminal tips, wires excluded"),
    "strip_w": (10, "listing", "LED strip"),
    "strip_pitch": (16.6, "listing", "LED spacing"),
    "bms_l": (48, "listing", "HW-391"),
    "bms_w": (20, "listing", "HW-391"),
    "bms_t": (3.4, "listing", "HW-391"),
    "buck_l": (29, "listing", "plain Mini560"),
    "buck_w": (18, "listing", "plain Mini560"),
    "buck_t": (5.4, "listing", "plain Mini560"),
    "chg_l": (30, "estimate", "IP2326 board, USB-C end to back"),
    "chg_w": (20, "estimate", "IP2326 board"),
    "chg_t": (6, "estimate", "IP2326 board with its tallest part"),
    # One cell per holder, two holders per gun; read from the owner's 21700 holder STL
    "holder_l": (96, "measured", "along the cell"),
    "holder_w": (25.2, "measured", "across the cell"),
    "holder_h": (25, "estimate", "base to the top of the cell; the holder alone is 20.4"),
    "holder_gap": (1, "design", "between the two holders"),
    "holder_hole_1": (3.5, "measured", "round countersunk hole, from the rounded end"),
    "holder_hole_2": (29.5, "measured", "center of the 14 x 5 slot in the sliding block"),
    "holder_hole_3": (78.5, "measured", "center of the 5.2 x 3.2 countersunk slot"),
    "fuse_l": (40, "estimate", "inline fuse holder body"),
    "fuse_w": (20, "estimate", "inline fuse holder body"),
    # Beam emitter and lens stand-ins, for the clearance checks
    "beam_lens_d": (23, "listing", "acrylic lens"),
    "beam_tube_d": (29, "design", "envelope kept free for the lens tube"),
    "beam_tube_x": (105, "estimate", "tube end; the LED chip is near x = 78"),
    # Frame
    "base_t": (4, "design", "plate thickness"),
    "bb_lift": (4, "design", "ribs lift the boards, so the beam clears the plate"),
    "rim_t": (2.4, "design", "pocket walls"),
    "pad_z": (8, "design", "top of the raised insert pads, above the table"),
    "boss_r": (4, "design", "insert boss radius"),
    "right_x": (161, "design", "right edge"),
    "left_x": (-55.5, "design", "left edge"),
    "top_y": (13.5, "design", "edge past row 1"),
    "seam_y": (-173, "design", "where the two plates meet"),
    "bay_y": (-282, "design", "far edge of the bay"),
    # Lens interface: 4 inserts, spacing across the beam x along the beam
    "lens_dy": (35, "design", "insert spacing across the beam"),
    "lens_dx": (20, "design", "insert spacing along the beam"),
    "beam_lens_x": (92, "design", "first insert pair, beam lens"),
    "beam_row": (36.5, "design", "row the beam lens centers on"),
    "prec_lens_x": (118, "design", "first insert pair, precision lens"),
    "prec_row": (42.5, "design", "row the precision lens centers on"),
    # Screws and inserts
    "m3_clear": (3.4, "design", "M3 clearance hole"),
    "insert_d": (4.0, "estimate", "hole for the heat-set insert; the fit test decides"),
    "insert_depth": (6.7, "estimate", "5.7 mm insert plus 1 mm"),
    "insert_wall": (2.0, "design", "least plastic around an insert hole"),
    "clear": (0.3, "estimate", "gap per side in pockets; the fit test decides"),
}
P = {k: v[0] for k, v in DIMS.items()}


def unconfirmed():
    return [k for k, v in DIMS.items() if v[1] == "estimate"]


def row_y(row):
    """Origin: hole L-a1. +x points right, at the other unit. Rows run toward -y."""
    return -(row - 1) * PITCH


def col_x(u):
    """u is hardware/breadboard/layout.py's xy() column, in 0.1 inch units."""
    return u * PITCH


if __name__ == "__main__":
    print("Still estimates:", ", ".join(unconfirmed()))
