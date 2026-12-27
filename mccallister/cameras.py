"""Creates one camera per shot segment, animates it along its keyframes and binds it to timeline markers."""
import bpy
from . import config as C
from . import shots as S

CAM_COL = "Cameras"


def _col():
    c = bpy.data.collections.get(CAM_COL)
    if c is None:
        c = bpy.data.collections.new(CAM_COL)
        bpy.context.scene.collection.children.link(c)
    return c


def _iter_fcurves(act):
    out = []
    try:
        out = list(act.fcurves)
    except Exception:
        out = []
    if out:
        return out
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
    except Exception:
        pass
    return out


def _smooth(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    for fc in _iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def _safe_name(s):
    return s.replace(" ", "_").replace("'", "").replace("/", "_").replace("(", "").replace(")", "").replace("&", "and")


def make_camera(name, lens, keys, fps):
    col = _col()
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    cam = bpy.data.objects.new(name, cd)
    col.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_target", None)
    tgt.empty_display_size = 0.3
    col.objects.link(tgt)
    for (t, pos, look) in keys:
        f = int(round(t * fps)) + 1
        cam.location = pos
        cam.keyframe_insert("location", frame=f)
        tgt.location = look
        tgt.keyframe_insert("location", frame=f)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    _smooth(cam)
    _smooth(tgt)
    return cam, tgt


def create_cameras(fps=None):
    fps = fps or C.FPS
    sc = bpy.context.scene
    sc.render.fps = fps
    # remove old markers / cameras if re-run
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    cams = {}
    for (si, gi, t0, t1, lens, keys) in S.all_segments():
        shot = S.SHOTS[si]
        name = "Cam_" + shot["id"] + ("" if len(shot["segments"]) == 1 else "_%d" % (gi + 1))
        cam, tgt = make_camera(name, lens, keys, fps)
        cam["shot_id"] = shot["id"]
        cam["t_start"] = t0
        cam["t_end"] = t1
        f0 = int(round(t0 * fps)) + 1
        mk = sc.timeline_markers.new(shot["id"] + "_" + shot["title"][:18], frame=f0)
        mk.camera = cam
        cams[shot["id"] if len(shot["segments"]) == 1 else shot["id"] + "_%d" % (gi + 1)] = cam
    sc.frame_start = 1
    sc.frame_end = int(round(S.TOTAL * fps))
    # set the first camera as active
    first = next(iter(cams.values()))
    sc.camera = first
    return cams
