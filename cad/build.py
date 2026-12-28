"""Export STEP (Onshape) and STL (slicing), print-ready on the bed, to cad/exports/.

Everything except the fit test goes to exports/provisional/ until no size in params.py is an estimate.
"""
from pathlib import Path
from build123d import Pos, Rot, export_step, export_stl
import frame
from params import unconfirmed

OUT = Path(__file__).parent / "exports"


def flat(s, rot=(0, 0, 0)):
    s = Rot(*rot) * s
    b = s.bounding_box()
    return Pos(-b.min.X, -b.min.Y, -b.min.Z) * s


def printables():
    """Every distinct printed part, in its print orientation."""
    small = frame.small_parts()
    parts = {"fit_test": frame.fit_test(), "breadboard_plate": frame.breadboard_plate().part(),
             "power_bay": frame.power_bay().part()}
    parts.update({("clip" if k == "clip_1" else k): v for k, v in small.items() if not k.startswith("clip_") or k == "clip_1"})
    rot = {"laser_clamp": (0, 90, 0)}  # prints on its end
    return {k: flat(v, rot.get(k, (0, 0, 0))) for k, v in parts.items()}


if __name__ == "__main__":
    for name, s in printables().items():
        out = OUT / "provisional" if name != "fit_test" and unconfirmed() else OUT
        out.mkdir(parents=True, exist_ok=True)
        export_step(s, str(out / f"{name}.step"))
        export_stl(s, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.3)
        b = s.bounding_box().size
        print(f"{name:18} {b.X:6.1f} x {b.Y:6.1f} x {b.Z:5.1f}  solids {len(s.solids())}  valid {s.is_valid}")
