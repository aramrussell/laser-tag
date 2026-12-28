"""Preview images to cad/previews/, for checking by eye."""
import tempfile
from pathlib import Path
import pyvista as pv
from build123d import Pos, Rot, export_stl
import frame as f

OUT = Path(__file__).parent / "previews"
PRINTED, SMALL, REAL = "#e8eaed", "#ff8a3d", "#4a90d9"
TMP = tempfile.TemporaryDirectory()


def mesh(s):
    path = Path(TMP.name) / "m.stl"
    export_stl(s, str(path))
    return pv.read(path)


def shot(name, items, view, zoom=1.0, focus=None, up=(0, 0, 1)):
    p = pv.Plotter(off_screen=True, window_size=(1500, 1100))
    p.set_background("white")
    for m, color, opacity in items:
        p.add_mesh(m, color=color, opacity=opacity)
        p.add_mesh(m.extract_feature_edges(30), color="#333333", line_width=1)
    p.view_vector(view, up)
    if focus:
        p.set_focus(focus)
    p.camera.zoom(zoom)
    p.screenshot(OUT / f"{name}.png")
    p.close()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    plates = [(mesh(s), PRINTED, 1) for s in (f.breadboard_plate().part(), f.power_bay().part())]
    small = [(mesh(s), SMALL, 1) for s in f.small_parts().values()]
    led = {"strip_health": "#d33a3a", "strip_shield": "#3a4fd3", "strip_ammo": "#2fa84f",
           "strip_team_left": "#a05ad0", "strip_team_right": "#a05ad0", "strip_muzzle": "#f0c020"}
    real = [(mesh(s), led.get(n, REAL), 1) for n, s in f.stand_ins().items()]
    paths = [(mesh(s), "#dd3333", .25) for s in f.clear_paths().values()]
    shot("assembled", plates + small + real, (1, -1.1, 1.3), 1.25)
    shot("assembled_top", plates + small + real, (0, 0, 1), 1.25, up=(0, 1, 0))
    shot("empty", plates, (1, -1.1, 1.3), 1.25)
    shot("clear_paths", plates + small + real + paths, (1, 1, .9), 1.4)
    shot("bay", plates + small + real, (-1, -.9, 1), 2.6, (20, -240, 0))
    shot("beam_edge", plates + small + real, (1, .5, .7), 2.6, (100, -80, 10))
    shot("fit_test", [(mesh(f.fit_test()), PRINTED, 1)], (.3, -1, 1.6), 1.3)
