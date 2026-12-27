"""Camera clearance check.

Runs inside Blender on a built scene and samples every camera setup along its keyframes.
It reports the distance to the nearest surface around the camera (clearance, must stay above 0.20 m so the lens never clips a wall or a prop) and the distance to the first object hit
along the view direction (must stay above 0.45 m so the frame is not blocked).

Volume-scatter domains (collection "Volumes") are air, not geometry, and are ignored.

    blender -b scenes/scene_christmas.blend -P tools/check_cameras.py

Exit code 0 when every sample passes, 1 when at least one sample is too close or blocked.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from mccallister import shots as S  # noqa: E402

DIRS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                            (1, 1, 0.5), (-1, 1, 0.5), (1, -1, 0.5), (-1, -1, 0.5))]


def key_at(keys, t):
    ks = sorted(keys, key=lambda k: k[0])
    if t <= ks[0][0]:
        return Vector(ks[0][1]), Vector(ks[0][2])
    for a, b in zip(ks, ks[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return Vector(a[1]).lerp(Vector(b[1]), f), Vector(a[2]).lerp(Vector(b[2]), f)
    return Vector(ks[-1][1]), Vector(ks[-1][2])


def main():
    sc = bpy.context.scene
    # volume-scatter domains (collection "Volumes") are air, not geometry: hide them from the ray cast
    vc = bpy.data.collections.get("Volumes")
    if vc is not None:
        for ob in vc.objects:
            ob.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bad = 0
    total = 0
    print("%-6s %5s  %-28s %8s %8s  %s" % ("shot", "t", "camera xyz", "clear", "view", "note"))
    for s in S.SHOTS:
        for gi, keys in enumerate(s["segments"]):
            sid = s["id"] if len(s["segments"]) == 1 else "%s_%d" % (s["id"], gi + 1)
            t0, t1 = keys[0][0], keys[-1][0]
            for k in range(9):
                t = t0 + (t1 - t0) * k / 8.0
                c, l = key_at(keys, t)
                clear = 99.0
                for d in DIRS:
                    hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, c, d.normalized(), distance=5.0)
                    if hit:
                        clear = min(clear, (loc - c).length)
                vd = (l - c).normalized()
                hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, c, vd, distance=60.0)
                view = (loc - c).length if hit else 60.0
                note = ""
                if clear < 0.20:
                    note += "CLIP "
                if view < 0.45:
                    note += "BLOCKED(%s) " % (obj.name if hit else "?")
                total += 1
                if note:
                    bad += 1
                print("%-6s %5.1f  (%6.2f,%6.2f,%6.2f)      %8.2f %8.2f  %s" % (
                    sid, t, c.x, c.y, c.z, clear, view, note))
    print("cameras checked: %d samples, %d flagged" % (total, bad))
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()
