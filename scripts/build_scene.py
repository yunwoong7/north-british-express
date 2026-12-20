"""Assemble the 32-second release from the packed base scene."""
import os
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from photography import photography, retime


def build():
    base = Path(os.environ.get("NBR_BASE_BLEND", ROOT / "scenes" / "forth-bridge-base.blend"))
    output = Path(os.environ.get("NBR_BLEND", ROOT / "scenes" / "north-british-express.blend"))
    bpy.ops.wm.open_mainfile(filepath=str(base.resolve()))
    scene = bpy.context.scene
    retime(scene)
    if os.environ.get("NBR_LAYOUT") != "1":
        from forth.ironwork import build_ironwork
        from forth.landscape import refine_distant_banks
        from train.archive_profile import refine_engine_profile
        from train.coaches import refine_coaches
        from train.engine import build_engine
        from train.life import build_life
        from train.patina import build_patina

        # The surface atlas binds to the original jacket before the front fittings are rebuilt.
        build_life(scene)
        build_patina(scene)
        build_engine(scene)
        refine_engine_profile(scene)
        build_ironwork(scene)
        refine_coaches(scene)
        refine_distant_banks(scene)
    photography(scene)
    scene.name = "North British Express · The Forth Bridge"
    scene["Reel"] = "Thirty-two seconds · 24 fps · ten cuts"
    scene["Archive"] = "Locomotive proportions and fittings interpreted from Historic Environment Scotland DP 108475. Colour and weather interpreted."
    scene["Train travel"] = "Positive X, 0.48 m per frame. Driving rods and exhaust are keyed to the same wheel phase."
    scene["Editorial"] = "Master colour, stereo and end typography in scripts/assemble.py."
    scene.frame_set(274)
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True)
    print(f"Packed {len(scene.objects)} scene objects in {output}", flush=True)


if __name__ == "__main__":
    build()
