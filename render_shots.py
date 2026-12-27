"""Render stills or animation frame sequences for any shot of the film.

Run inside Blender on a saved scene:
    blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots S02,S07 --quality final --gpu --anim
    blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots all --quality preview --stills
    blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --time 126 --quality preview

Outputs:
    renders/<mode>/stills/<shot>_<time>.png
    renders/<mode>/frames/<shot>/f_#####.png      (resumable: existing frames are skipped)
"""
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from mccallister import shots as S  # noqa: E402
from mccallister import lighting  # noqa: E402
from mccallister import config as C  # noqa: E402


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    out = {"mode": "day", "shots": "all", "quality": "final", "gpu": False, "stills": False, "anim": False,
           "time": None, "res": None, "samples": None, "frac": 0.55, "fps": None, "out": None, "every": 1}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--mode":
            out["mode"] = argv[i + 1]; i += 2
        elif a == "--shots":
            out["shots"] = argv[i + 1]; i += 2
        elif a == "--quality":
            out["quality"] = argv[i + 1]; i += 2
        elif a == "--time":
            out["time"] = float(argv[i + 1]); i += 2
        elif a == "--res":
            out["res"] = argv[i + 1]; i += 2
        elif a == "--samples":
            out["samples"] = int(argv[i + 1]); i += 2
        elif a == "--frac":
            out["frac"] = float(argv[i + 1]); i += 2
        elif a == "--fps":
            out["fps"] = int(argv[i + 1]); i += 2
        elif a == "--out":
            out["out"] = argv[i + 1]; i += 2
        elif a == "--every":
            out["every"] = int(argv[i + 1]); i += 2
        elif a == "--gpu":
            out["gpu"] = True; i += 1
        elif a == "--stills":
            out["stills"] = True; i += 1
        elif a == "--anim":
            out["anim"] = True; i += 1
        elif a == "--list":
            out["list"] = True; i += 1
        else:
            i += 1
    return out


def _selected(spec):
    if spec.strip().lower() == "all":
        return None
    return set(x.strip().upper() for x in spec.split(",") if x.strip())


def _find_camera(shot, gi):
    name = "Cam_" + shot["id"] + ("" if len(shot["segments"]) == 1 else "_%d" % (gi + 1))
    cam = bpy.data.objects.get(name)
    if cam is None:
        # fall back: find by custom props
        for ob in bpy.data.objects:
            if ob.type == "CAMERA" and ob.get("shot_id") == shot["id"]:
                cam = ob
                break
    return cam


def main():
    a = parse_args()
    sc = bpy.context.scene
    if a.get("list"):
        for s in S.SHOTS:
            print("%-5s %6.1f-%6.1f  %s" % (s["id"], s["start"], s["end"], s["title"]))
        return
    fps = a["fps"] or C.FPS
    lighting.setup_render(a["mode"], a["quality"], gpu=a["gpu"], fps=fps)
    if a["res"]:
        rx, ry = a["res"].lower().split("x")
        sc.render.resolution_x, sc.render.resolution_y = int(rx), int(ry)
    if a["samples"]:
        sc.cycles.samples = a["samples"]
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    outroot = a["out"] or os.path.join(HERE, "renders", a["mode"])
    sel = _selected(a["shots"])
    segs = S.all_segments()

    if a["time"] is not None:
        # single still at an absolute time: pick the segment that contains it
        t = a["time"]
        for (si, gi, t0, t1, lens, keys) in segs:
            if t0 <= t < t1 or (abs(t - S.TOTAL) < 1e-6 and abs(t1 - S.TOTAL) < 1e-6):
                shot = S.SHOTS[si]
                cam = _find_camera(shot, gi)
                sc.camera = cam
                f = int(round(t * fps)) + 1
                sc.frame_set(f)
                d = os.path.join(outroot, "stills")
                os.makedirs(d, exist_ok=True)
                sc.render.filepath = os.path.join(d, "%s_t%05.1f.png" % (shot["id"], t))
                t_start = time.time()
                bpy.ops.render.render(write_still=True)
                print("[render] still %s t=%.1f frame=%d in %.1fs -> %s" % (shot["id"], t, f, time.time() - t_start, sc.render.filepath))
                return
        print("[render] no shot at t=%.2f" % t)
        return

    for (si, gi, t0, t1, lens, keys) in segs:
        shot = S.SHOTS[si]
        sid = shot["id"] if len(shot["segments"]) == 1 else shot["id"] + "_%d" % (gi + 1)
        if sel is not None and shot["id"] not in sel and sid not in sel:
            continue
        cam = _find_camera(shot, gi)
        if cam is None:
            print("[render] camera missing for", sid)
            continue
        sc.camera = cam
        f0 = int(round(t0 * fps)) + 1
        f1 = int(round(t1 * fps))
        if a["stills"] or not a["anim"]:
            f = int(round((t0 + (t1 - t0) * a["frac"]) * fps)) + 1
            sc.frame_set(f)
            d = os.path.join(outroot, "stills")
            os.makedirs(d, exist_ok=True)
            sc.render.filepath = os.path.join(d, "%s_t%05.1f.png" % (sid, f / fps - 1.0 / fps))
            ts = time.time()
            bpy.ops.render.render(write_still=True)
            print("[render] still %s frame=%d in %.1fs -> %s" % (sid, f, time.time() - ts, sc.render.filepath))
        else:
            d = os.path.join(outroot, "frames", sid)
            os.makedirs(d, exist_ok=True)
            frames = list(range(f0, f1 + 1, max(1, a["every"])))
            done = 0
            for f in frames:
                fp = os.path.join(d, "f_%05d.png" % f)
                if os.path.exists(fp) and os.path.getsize(fp) > 1000:
                    continue
                sc.frame_set(f)
                sc.render.filepath = fp
                ts = time.time()
                bpy.ops.render.render(write_still=True)
                done += 1
                print("[render] %s frame %d/%d in %.1fs" % (sid, f, f1, time.time() - ts))
                sys.stdout.flush()
            print("[render] shot %s complete (%d new frames)" % (sid, done))


if __name__ == "__main__":
    main()
