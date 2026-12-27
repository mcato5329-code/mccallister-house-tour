"""Build the complete McCallister house scene and save it as a .blend file.

Usage:
    blender -b --factory-startup -P build_scene.py -- --mode day --save scene_day.blend
    blender -b --factory-startup -P build_scene.py -- --mode christmas --save scene_christmas.blend --quality final --gpu
"""
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from mccallister import mats, architecture, exterior, christmas, lighting, furn_kit, volumes, kit  # noqa: E402
from mccallister import furn_ground, furn_ground2, furn_upper, furn_attic, furn_basement, cameras  # noqa: E402
from mccallister import config as C  # noqa: E402


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    out = {"mode": "day", "save": None, "quality": "final", "gpu": False, "fps": C.FPS, "no_cameras": False, "volumes": True}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--mode":
            out["mode"] = argv[i + 1]; i += 2
        elif a == "--save":
            out["save"] = argv[i + 1]; i += 2
        elif a == "--quality":
            out["quality"] = argv[i + 1]; i += 2
        elif a == "--gpu":
            out["gpu"] = True; i += 1
        elif a == "--no-cameras":
            out["no_cameras"] = True; i += 1
        elif a == "--no-volumes":
            out["volumes"] = False; i += 1
        else:
            i += 1
    return out


def build(mode="day", quality="final", gpu=False, fps=C.FPS, with_cameras=True, with_volumes=True):
    t0 = time.time()
    volumes.VOLUMETRICS = bool(with_volumes)
    kit.reset_instancing()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "McCallister_" + mode
    scene.unit_settings.system = "METRIC"
    mats.build_materials()
    furn_kit.set_mode(mode)
    # shell + exterior
    architecture.build_shell(mode)
    architecture.build_openings(mode)
    architecture.build_stairs(mode)
    exterior.build_exterior(mode)
    if mode == "christmas":
        christmas.build_exterior_lights()
    # furniture
    furn_ground.foyer(mode)
    furn_ground.living_room(mode)
    furn_ground.dining_room(mode)
    furn_ground2.kitchen(mode)
    furn_ground2.den(mode)
    furn_ground2.powder_room(mode)
    furn_upper.master_bedroom(mode)
    furn_upper.master_bath(mode)
    furn_upper.hall_bath(mode)
    furn_upper.bedroom2(mode)
    furn_upper.bedroom3(mode)
    furn_attic.attic(mode)
    furn_basement.basement(mode)
    # volumetrics (dust / haze) + planar reflection probes
    vinfo = volumes.build_volumes(mode)
    # light + render presets + cameras
    lighting.setup_world(mode)
    lighting.build_lights(mode)
    lighting.setup_render(mode, quality, gpu=gpu, fps=fps)
    if with_cameras:
        cameras.create_cameras(fps)
    st = kit.INSTANCE_STATS
    print("[build] mode=%s objects=%d materials=%d lights=%d meshes=%d instanced_objects=%d volumes=%d probes=%d time=%.1fs" % (
        mode, len(bpy.data.objects), len(bpy.data.materials), len(bpy.data.lights), len(bpy.data.meshes),
        st["instanced"], vinfo["volumes"], vinfo["probes"], time.time() - t0))
    return scene


def main():
    a = parse_args()
    build(a["mode"], a["quality"], a["gpu"], a["fps"], not a["no_cameras"], a["volumes"])
    if a["save"]:
        path = a["save"] if os.path.isabs(a["save"]) else os.path.join(HERE, a["save"])
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
        print("[build] saved", path)


if __name__ == "__main__":
    main()
