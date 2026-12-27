"""Builds the complete McCallister house shell: walls, slabs, roof, windows, doors, portico, stairs."""
import math
from . import config as C
from .kit import box, mbox, wall, slab, cylinder, extrude_poly, poly, torus, ellipsoid
from .mats import M


def P(n):
    return M[n]


# ------------------------------------------------------------------------------------------------
# exterior wall layers
# ------------------------------------------------------------------------------------------------
def _ext_layers():
    return {
        "front": {"axis": "X", "out": C.WY0, "s": 1, "brick_pos": C.WY0 + 0.13, "plaster_pos": C.WY0 + 0.33},
        "back": {"axis": "X", "out": C.WY1, "s": -1, "brick_pos": C.WY1 - 0.13, "plaster_pos": C.WY1 - 0.33},
        "left": {"axis": "Y", "out": C.WX0, "s": 1, "brick_pos": C.WX0 + 0.13, "plaster_pos": C.WX0 + 0.33},
        "right": {"axis": "Y", "out": C.WX1, "s": -1, "brick_pos": C.WX1 - 0.13, "plaster_pos": C.WX1 - 0.33},
    }


def _openings_for(facade):
    ops = []
    for w in C.WINDOWS:
        if w["facade"] == facade:
            ops.append((w["a0"], w["a1"], w["z0"], w["z1"]))
    for d in C.DOORS:
        if d["facade"] == facade:
            ops.append((d["a0"], d["a1"], d["z0"], d["z1"]))
    return ops


def _facade_range(facade):
    if facade in ("front", "back"):
        return C.WX0, C.WX1
    return C.WY0, C.WY1


def partition(axis, pos, a0, a1, z0, z1, mat_neg, mat_pos, openings=(), name="part"):
    """Interior wall, 0.16 thick, two 0.08 layers so each side can have its own finish."""
    wall(name + "_a", axis, pos - 0.04, a0, a1, z0, z1, 0.08, P(mat_neg), openings)
    wall(name + "_b", axis, pos + 0.04, a0, a1, z0, z1, 0.08, P(mat_pos), openings)


# ------------------------------------------------------------------------------------------------
def build_shell(mode):
    ################################ exterior walls ################################
    for fac, f in _ext_layers().items():
        a0, a1 = _facade_range(fac)
        ops = _openings_for(fac)
        wall("ext_brick_" + fac, f["axis"], f["brick_pos"], a0, a1, C.G_FLOOR, C.EAVES, 0.26, P("brick"), ops)
        wall("ext_plaster_" + fac, f["axis"], f["plaster_pos"], a0, a1, C.G_FLOOR, C.EAVES, 0.14, P("plaster_cream"), ops)
    # basement concrete walls
    wall("base_front", "X", C.WY0 + 0.2, C.WX0, C.WX1, C.BASE_Z, 0.0, 0.4, P("basement_wall"))
    wall("base_back", "X", C.WY1 - 0.2, C.WX0, C.WX1, C.BASE_Z, 0.0, 0.4, P("basement_wall"))
    wall("base_left", "Y", C.WX0 + 0.2, C.WY0, C.WY1, C.BASE_Z, 0.0, 0.4, P("basement_wall"))
    wall("base_right", "Y", C.WX1 - 0.2, C.WY0, C.WY1, C.BASE_Z, 0.0, 0.4, P("basement_wall"))

    ################################ slabs ################################
    # basement floor
    box("floor_basement", C.IX0, C.IX1, C.IY0, C.IY1, C.BASE_Z - 0.05, C.BASE_Z, P("basement_floor"))
    # ground floor structure + finishes
    slab("slab_ground", C.WX0, C.WX1, C.WY0, C.WY1, -C.SLAB, 0.0, P("concrete"), holes=[C.BS_HOLE])
    slab("floor_ground_wood", C.IX0, C.IX1, C.IY0, C.IY1, 0.0, 0.02, P("wood_floor"), holes=[C.BS_HOLE])
    box("floor_foyer_marble", -2.60, 2.60, C.IY0, C.IY1, 0.02, 0.03, P("marble_checker"))
    slab("floor_kitchen_tile", 2.76, C.IX1, 0.46, C.IY1, 0.02, 0.03, P("kitchen_tile"), holes=[C.BS_HOLE])
    box("floor_powder_tile", -4.20, -2.76, 3.56, C.IY1, 0.02, 0.03, P("bath_tile_white"))
    # second floor structure + finishes
    slab("slab_f2", C.WX0, C.WX1, C.WY0, C.WY1, C.G_CEIL, C.F2, P("plaster_cream"), holes=[C.VOID])
    slab("floor_f2_wood", C.IX0, C.IX1, C.IY0, C.IY1, C.F2, C.F2 + 0.02, P("wood_oak"), holes=[C.VOID])
    box("floor_masterbath", C.IX0, -5.58, 0.46, 2.80, C.F2 + 0.02, C.F2 + 0.03, P("bath_tile_check"))
    box("floor_hallbath", -5.42, -2.76, 0.46, 2.80, C.F2 + 0.02, C.F2 + 0.03, P("bath_tile_white"))
    # second-floor ceiling / attic floor
    slab("slab_f3", C.WX0, C.WX1, C.WY0, C.WY1, C.F2_CEIL, C.ATTIC, P("plaster_cream"), holes=[C.ATTIC_HOLE])
    slab("floor_attic", C.ATT_X0, C.ATT_X1, C.ATT_Y0, C.ATT_Y1, C.ATTIC, C.ATTIC + 0.015, P("wood_floor_dark"),
         holes=[C.ATTIC_HOLE])

    ################################ ground floor partitions ################################
    partition("Y", -C.PX, C.IY0, 0.30, 0.0, C.G_CEIL, "wall_living", "wall_foyer",
              [(-3.90, -1.90, 0.0, 2.55)], "p_gz_left_a")
    partition("Y", -C.PX, 0.30, 4.80, 0.0, C.G_CEIL, "wall_den", "wall_foyer",
              [(1.20, 2.30, 0.0, 2.20), (3.90, 4.60, 0.0, 2.10)], "p_gz_left_b")
    partition("Y", C.PX, C.IY0, 0.30, 0.0, C.G_CEIL, "wall_foyer", "wall_dining",
              [(-3.90, -1.90, 0.0, 2.55)], "p_gz_right_a")
    partition("Y", C.PX, 0.30, 4.80, 0.0, C.G_CEIL, "wall_foyer", "wall_kitchen",
              [(0.90, 2.30, 0.0, 2.40)], "p_gz_right_b")
    # y = PY walls
    partition("X", C.PY, C.IX0, -2.60, 0.0, C.G_CEIL, "wall_living", "wall_den", [], "p_gz_mid_l")
    partition("X", C.PY, 2.60, C.IX1, 0.0, C.G_CEIL, "wall_dining", "wall_kitchen", [], "p_gz_mid_r")
    # powder room
    wall("p_powder_left", "Y", -4.28, 3.40, 4.80, 0.0, C.G_CEIL, 0.16, P("wall_den"))
    partition("X", 3.48, -4.36, -2.60, 0.0, C.G_CEIL, "wall_den", "wall_kitchen", [], "p_powder_bottom")
    # kitchen stairwell enclosure
    wall("p_stair_shaft_g", "Y", 7.90, 1.20, 4.80, 0.0, C.G_CEIL, 0.16, P("wall_kitchen"))
    wall("p_stair_shaft_b", "Y", 7.90, 1.20, 4.00, C.BASE_Z, 0.0, 0.16, P("basement_wall"))

    ################################ second floor partitions ################################
    partition("Y", -C.PX, C.IY0, 0.30, C.F2, C.F2_CEIL, "wall_master", "plaster_cream",
              [(-1.15, -0.15, C.F2, 5.90)], "p_f2_left_a")
    partition("Y", -C.PX, 0.30, 2.96, C.F2, C.F2_CEIL, "wall_bath", "plaster_cream",
              [(1.50, 2.30, C.F2, 5.80)], "p_f2_left_b")
    partition("Y", C.PX, C.IY0, 0.30, C.F2, C.F2_CEIL, "plaster_cream", "wall_bed2",
              [(-1.15, -0.15, C.F2, 5.90)], "p_f2_right_a")
    partition("Y", C.PX, 0.30, 2.96, C.F2, C.F2_CEIL, "plaster_cream", "wall_bed3",
              [(1.50, 2.30, C.F2, 5.80)], "p_f2_right_b")
    partition("X", C.PY, C.IX0, -2.60, C.F2, C.F2_CEIL, "wall_master", "wall_bath",
              [(-7.90, -7.10, C.F2, 5.80)], "p_f2_mid_l")
    partition("X", C.PY, 2.60, C.IX1, C.F2, C.F2_CEIL, "wall_bed2", "wall_bed3", [], "p_f2_mid_r")
    partition("X", C.PY2, C.IX0, -2.60, C.F2, C.F2_CEIL, "wall_bath", "plaster_cream", [], "p_f2_back_l")
    partition("X", C.PY2, 2.60, C.IX1, C.F2, C.F2_CEIL, "wall_bed3", "plaster_cream", [], "p_f2_back_r")
    wall("p_f2_baths", "Y", -5.50, 0.46, 2.80, C.F2, C.F2_CEIL, 0.16, P("wall_bath"))

    ################################ attic room ################################
    ax0, ax1 = C.ATT_X0, C.ATT_X1
    wz0, wz1 = C.ATTIC + 0.015, 11.0
    # knee walls
    box("attic_knee_l", ax0 - 0.12, ax0, C.ATT_Y0 - 0.1, C.ATT_Y1 + 0.1, wz0, 8.10, P("wall_attic"))
    box("attic_knee_r", ax1, ax1 + 0.12, C.ATT_Y0 - 0.1, C.ATT_Y1 + 0.1, wz0, 8.80, P("wall_attic"))
    # front / back walls
    dw = [(-2.62, -1.78, 8.35, 9.55), (1.78, 2.62, 8.35, 9.55)]
    wall("attic_wall_front", "X", -4.70, ax0, ax1, wz0, wz1, 0.20, P("wall_attic"), dw)
    wall("attic_wall_back", "X", 4.70, ax0, ax1, wz0, wz1, 0.20, P("wall_attic"), [])
    # ceiling planes
    y0, y1 = C.ATT_Y0, C.ATT_Y1
    zl, zf = 8.10, 10.80   # left knee height, flat height
    xs_l, xs_r, xf_l, xf_r = ax0, -3.0, 4.4, ax1
    zr = 8.80
    poly("attic_ceil_left", [(xs_l, y0, zl), (xs_l, y1, zl), (xf_l, y1, zf), (xf_l, y0, zf)], [(0, 1, 2, 3)],
         P("plaster_cream"))
    poly("attic_ceil_flat", [(xf_l, y0, zf), (xf_l, y1, zf), (xf_r, y1, zf), (xf_r, y0, zf)], [(0, 1, 2, 3)],
         P("plaster_cream"))
    poly("attic_ceil_right", [(xf_r, y0, zf), (xf_r, y1, zf), (xs_r, y1, zr), (xs_r, y0, zr)], [(0, 1, 2, 3)],
         P("plaster_cream"))
    # exposed rafters on the left slope
    for i in range(7):
        yy = -3.9 + i * 1.3
        extrude_poly("attic_rafter_%d" % i, [(-6.05, 8.04), (-2.95, 10.74), (-2.95, 10.86), (-6.05, 8.16)], "Y",
                     yy - 0.07, yy + 0.07, P("attic_wood"))
    # collar beam across the flat ceiling
    box("attic_collar", -2.95, 4.35, -0.12, 0.12, 10.62, 10.80, P("attic_wood"))

    ################################ roof ################################
    _build_roof(mode)
    return


def _roof_faces(ex0, ex1, ey0, ey1, ez, ridge_z, rx):
    """Hip roof: eaves rectangle at height ez, ridge along X from -rx..rx at ridge_z."""
    v = [(ex0, ey0, ez), (ex1, ey0, ez), (ex1, ey1, ez), (ex0, ey1, ez),
         (-rx, 0.0, ridge_z), (rx, 0.0, ridge_z)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    return v, f


def _build_roof(mode):
    o = C.ROOF_OVER
    ex0, ex1, ey0, ey1 = C.WX0 - o, C.WX1 + o, C.WY0 - o, C.WY1 + o
    v, f = _roof_faces(ex0, ex1, ey0, ey1, C.EAVES, C.RIDGE, 4.3)
    poly("roof", v, f, P("roof_slate"))
    # white cornice band around the brick
    zt, zb = C.EAVES - 0.14, C.EAVES - 0.48
    m = 0.14
    box("cornice_f", C.WX0 - m, C.WX1 + m, C.WY0 - m, C.WY0 + 0.02, zb, zt, P("trim_white"), bevel=0.02)
    box("cornice_b", C.WX0 - m, C.WX1 + m, C.WY1 - 0.02, C.WY1 + m, zb, zt, P("trim_white"), bevel=0.02)
    box("cornice_l", C.WX0 - m, C.WX0 + 0.02, C.WY0 - m, C.WY1 + m, zb, zt, P("trim_white"), bevel=0.02)
    box("cornice_r", C.WX1 - 0.02, C.WX1 + m, C.WY0 - m, C.WY1 + m, zb, zt, P("trim_white"), bevel=0.02)
    # a second, thinner band
    box("cornice2_f", C.WX0 - 0.08, C.WX1 + 0.08, C.WY0 - 0.08, C.WY0 + 0.02, C.EAVES - 0.66, C.EAVES - 0.56,
        P("trim_white"))
    box("cornice2_b", C.WX0 - 0.08, C.WX1 + 0.08, C.WY1 - 0.02, C.WY1 + 0.08, C.EAVES - 0.66, C.EAVES - 0.56,
        P("trim_white"))
    box("cornice2_l", C.WX0 - 0.08, C.WX0 + 0.02, C.WY0 - 0.08, C.WY1 + 0.08, C.EAVES - 0.66, C.EAVES - 0.56,
        P("trim_white"))
    box("cornice2_r", C.WX1 - 0.02, C.WX1 + 0.08, C.WY0 - 0.08, C.WY1 + 0.08, C.EAVES - 0.66, C.EAVES - 0.56,
        P("trim_white"))
    # fascia under the eaves
    box("fascia_f", ex0, ex1, ey0, ey0 + 0.10, C.EAVES - 0.16, C.EAVES + 0.03, P("trim_white"))
    box("fascia_b", ex0, ex1, ey1 - 0.10, ey1, C.EAVES - 0.16, C.EAVES + 0.03, P("trim_white"))
    box("fascia_l", ex0, ex0 + 0.10, ey0, ey1, C.EAVES - 0.16, C.EAVES + 0.03, P("trim_white"))
    box("fascia_r", ex1 - 0.10, ex1, ey0, ey1, C.EAVES - 0.16, C.EAVES + 0.03, P("trim_white"))
    # snow layer on the roof (Christmas version)
    if mode == "christmas":
        sv, sf = _roof_faces(ex0 + 0.42, ex1 - 0.42, ey0 + 0.42, ey1 - 0.42, C.EAVES + 0.10, C.RIDGE + 0.12, 4.3)
        poly("roof_snow", sv, sf, P("roof_snow"))
    # chimneys
    for sx in (-6.55, 6.55):
        box("chimney_%s" % ("l" if sx < 0 else "r"), sx - 0.42, sx + 0.42, -0.48, 0.48, 11.2, 14.9, P("brick"))
        box("chimney_cap_%d" % (sx * 10), sx - 0.52, sx + 0.52, -0.58, 0.58, 14.9, 15.08, P("stone_step"))
        for dy in (-0.22, 0.22):
            cylinder("chimney_pot_%d_%d" % (sx * 10, dy * 100), sx, dy, 15.08, 15.62, 0.13, P("terracotta"), segs=16,
                     r_top=0.10)
        if mode == "christmas":
            box("chimney_snow_%d" % (sx * 10), sx - 0.52, sx + 0.52, -0.58, 0.58, 15.08, 15.16, P("roof_snow"))


# ------------------------------------------------------------------------------------------------
# windows and doors
# ------------------------------------------------------------------------------------------------
def _fb(facade):
    if facade == "front":
        out, s = C.WY0, 1
    elif facade == "back":
        out, s = C.WY1, -1
    elif facade == "left":
        out, s = C.WX0, 1
    elif facade == "right":
        out, s = C.WX1, -1
    else:
        raise ValueError(facade)

    def fn(name, u0, u1, d0, d1, z0, z1, mat, col="Architecture", bevel=0.0):
        if facade in ("front", "back"):
            return box(name, u0, u1, d0, d1, z0, z1, mat, col=col, bevel=bevel)
        return box(name, d0, d1, u0, u1, z0, z1, mat, col=col, bevel=bevel)

    return fn, out, s


def add_window(facade, w, tag, out=None, s=None, depth=0.40, shutters=None):
    fn, fo, fs = _fb(facade)
    if out is not None:
        fo = out
    if s is not None:
        fs = s
    a0, a1, z0, z1 = w["a0"], w["a1"], w["z0"], w["z1"]
    dc = fo + fs * (depth / 2.0)
    din = fo + fs * depth
    fw = 0.075
    W = P("trim_white")
    G = P("glass")
    # frame
    fn("win_%s_ft" % tag, a0, a1, dc - 0.11, dc + 0.11, z1 - fw, z1, W)
    fn("win_%s_fb" % tag, a0, a1, dc - 0.11, dc + 0.11, z0, z0 + fw, W)
    fn("win_%s_fl" % tag, a0, a0 + fw, dc - 0.11, dc + 0.11, z0 + fw, z1 - fw, W)
    fn("win_%s_fr" % tag, a1 - fw, a1, dc - 0.11, dc + 0.11, z0 + fw, z1 - fw, W)
    # glass
    fn("win_%s_glass" % tag, a0 + fw, a1 - fw, dc - 0.012, dc + 0.012, z0 + fw, z1 - fw, G)
    # muntins (6 lights: 2 x 3)
    uc = (a0 + a1) / 2.0
    fn("win_%s_mv" % tag, uc - 0.018, uc + 0.018, dc - 0.03, dc + 0.03, z0 + fw, z1 - fw, W)
    for k in (1, 2):
        zz = z0 + fw + (z1 - z0 - 2 * fw) * k / 3.0
        fn("win_%s_mh%d" % (tag, k), a0 + fw, a1 - fw, dc - 0.03, dc + 0.03, zz - 0.018, zz + 0.018, W)
    # outer sill
    fn("win_%s_sill" % tag, a0 - 0.10, a1 + 0.10, fo - fs * 0.07, fo + fs * 0.16, z0 - 0.08, z0, W)
    # interior casing + stool
    fn("win_%s_cas_t" % tag, a0 - 0.10, a1 + 0.10, din - fs * 0.025, din + fs * 0.005, z1, z1 + 0.10, W)
    fn("win_%s_cas_b" % tag, a0 - 0.14, a1 + 0.14, din - fs * 0.05, din + fs * 0.005, z0 - 0.09, z0, W)
    fn("win_%s_cas_l" % tag, a0 - 0.10, a0, din - fs * 0.025, din + fs * 0.005, z0, z1, W)
    fn("win_%s_cas_r" % tag, a1, a1 + 0.10, din - fs * 0.025, din + fs * 0.005, z0, z1, W)
    # shutters
    sh = w.get("shutters", False) if shutters is None else shutters
    if sh:
        sw = (a1 - a0) * 0.40
        B = P("shutter_black")
        for side, (p0, p1) in (("l", (a0 - sw - 0.02, a0 - 0.02)), ("r", (a1 + 0.02, a1 + sw + 0.02))):
            fn("win_%s_sh_%s" % (tag, side), p0, p1, fo - fs * 0.06, fo - fs * 0.015, z0 - 0.02, z1 + 0.02, B)
            # two raised rails
            for k, zz in enumerate((z0 + 0.10, z1 - 0.22)):
                fn("win_%s_sh_%s_r%d" % (tag, side, k), p0 + 0.04, p1 - 0.04, fo - fs * 0.075, fo - fs * 0.055, zz,
                   zz + 0.08, B)


def _front_door():
    fn, out, s = _fb("front")
    d = [x for x in C.DOORS if x["kind"] == "front"][0]
    a0, a1, z0, z1 = d["a0"], d["a1"], d["z0"], d["z1"]
    dc = out + s * 0.20
    din = out + s * 0.40
    W = P("trim_white")
    D = P("door_dark")
    bt = C.STOOP_TOP
    # casing
    fn("door_cas_t", a0 - 0.12, a1 + 0.12, dc - 0.13, dc + 0.13, z1, z1 + 0.12, W)
    fn("door_cas_l", a0 - 0.12, a0, dc - 0.13, dc + 0.13, bt, z1, W)
    fn("door_cas_r", a1, a1 + 0.12, dc - 0.13, dc + 0.13, bt, z1, W)
    # two leaves, swung open inward (90 degrees) so the camera can glide through the doorway
    for side, sgn in (("l", -1), ("r", 1)):
        xh = sgn * 0.78          # hinge x
        xa, xb = sorted([xh, xh + sgn * 0.06])
        y0, y1 = -5.14, -4.38
        fn("door_leaf_" + side, xa, xb, y0, y1, bt + 0.02, z1 - 0.04, D)
        for k, (zz0, zz1) in enumerate(((bt + 0.25, bt + 1.0), (bt + 1.15, z1 - 0.25))):
            fn("door_pan_%s%d" % (side, k), xa - 0.015, xb + 0.015, y0 + 0.12, y1 - 0.12, zz0, zz1, D, bevel=0.012)
        fn("door_light_" + side, xa - 0.02, xb + 0.02, y0 + 0.22, y1 - 0.22, bt + 1.45, bt + 2.0, P("glass"))
        kn = y1 - 0.12
        fn("door_knob_" + side, xa - 0.04, xb + 0.04, kn - 0.045, kn + 0.045, bt + 0.98, bt + 1.12, P("brass"))
        fn("door_hinge_" + side, xa - 0.015, xb + 0.015, y0 - 0.02, y0 + 0.03, bt + 0.02, z1 - 0.04, P("brass"))
    # door jamb liners
    fn("door_jamb_l", a0, a0 + 0.04, out + 0.04, din, bt + 0.02, z1, W)
    fn("door_jamb_r", a1 - 0.04, a1, out + 0.04, din, bt + 0.02, z1, W)
    fn("door_jamb_t", a0, a1, out + 0.04, din, z1 - 0.04, z1, W)
    # threshold
    fn("door_thresh", a0, a1, out - 0.04, din, bt - 0.02, bt + 0.03, P("brass"))


def _back_door():
    fn, out, s = _fb("back")
    d = [x for x in C.DOORS if x["kind"] == "back"][0]
    a0, a1, z0, z1 = d["a0"], d["a1"], d["z0"], d["z1"]
    dc = out + s * 0.20
    W = P("trim_white")
    G = P("door_green")
    fn("bdoor_cas_t", a0 - 0.10, a1 + 0.10, dc - 0.13, dc + 0.13, z1, z1 + 0.10, W)
    fn("bdoor_cas_l", a0 - 0.10, a0, dc - 0.13, dc + 0.13, z0, z1, W)
    fn("bdoor_cas_r", a1, a1 + 0.10, dc - 0.13, dc + 0.13, z0, z1, W)
    fn("bdoor_leaf", a0 + 0.03, a1 - 0.03, dc - 0.04, dc + 0.04, z0 + 0.02, z1 - 0.03, G)
    fn("bdoor_glass", a0 + 0.18, a1 - 0.18, dc - 0.06, dc + 0.06, z0 + 1.15, z1 - 0.22, P("glass"))
    fn("bdoor_knob", a1 - 0.16, a1 - 0.08, dc - 0.09, dc + 0.09, z0 + 0.95, z0 + 1.05, P("brass"))


def build_portico_stoop(mode):
    fn, out, s = _fb("front")
    W = P("trim_white")
    top = C.STOOP_TOP
    # steps + landing
    box("stoop_s1", -1.75, 1.75, C.STOOP_Y0, C.STOOP_Y0 + 0.32, 0.0, 0.15, P("stone_step"))
    box("stoop_s2", -1.66, 1.66, C.STOOP_Y0 + 0.32, C.STOOP_Y0 + 0.62, 0.0, 0.30, P("stone_step"))
    box("stoop_top", -1.85, 1.85, C.STOOP_Y0 + 0.62, C.WY0, 0.0, top, P("stone_step"))
    # columns
    for sx in (-C.PORTICO_X, C.PORTICO_X):
        n = "col_%s" % ("l" if sx < 0 else "r")
        box(n + "_plinth", sx - 0.21, sx + 0.21, C.PORTICO_Y - 0.21, C.PORTICO_Y + 0.21, top, top + 0.22, W, bevel=0.02)
        cylinder(n + "_base", sx, C.PORTICO_Y, top + 0.22, top + 0.34, 0.20, W, segs=28)
        cylinder(n + "_shaft", sx, C.PORTICO_Y, top + 0.34, top + 2.86, 0.155, W, segs=28, r_top=0.135)
        cylinder(n + "_neck", sx, C.PORTICO_Y, top + 2.86, top + 2.94, 0.17, W, segs=28)
        box(n + "_cap", sx - 0.22, sx + 0.22, C.PORTICO_Y - 0.22, C.PORTICO_Y + 0.22, top + 2.94, top + 3.12, W, bevel=0.02)
    ent_z0 = top + 3.12          # 3.57
    # entablature
    box("portico_architrave", -2.05, 2.05, -7.50, C.WY0 + 0.04, ent_z0, ent_z0 + 0.26, W, bevel=0.02)
    box("portico_frieze", -2.15, 2.15, -7.60, C.WY0 + 0.08, ent_z0 + 0.26, ent_z0 + 0.40, W, bevel=0.02)
    # arched pediment (half ellipse)
    rx, rz = 1.80, 0.90
    pts = [(rx * math.cos(math.pi * k / 24.0), ent_z0 + 0.40 + rz * math.sin(math.pi * k / 24.0)) for k in range(25)]
    pts = [(-rx, ent_z0 + 0.40)] + [(rx * math.cos(math.pi * k / 24.0), ent_z0 + 0.40 + rz * math.sin(math.pi * k / 24.0)) for k in range(25)]
    extrude_poly("portico_pediment", pts, "Y", -7.30, -5.62, W)
    extrude_poly("portico_pediment_inner", [(0.85 * x, ent_z0 + 0.40 + 0.68 * (z - ent_z0 - 0.40)) for x, z in pts], "Y",
                 -7.36, -7.30, P("trim_white"))
    # keystone
    box("portico_key", -0.10, 0.10, -7.40, -7.28, ent_z0 + 1.12, ent_z0 + 1.40, W)
    # porch ceiling + lanterns
    for sx in (-0.95, 0.95):
        box("portico_lantern_%d" % (sx * 10), sx - 0.09, sx + 0.09, -6.90, -6.72, ent_z0 - 0.30, ent_z0 - 0.06, P("black_plastic"))
        box("portico_lantern_glass_%d" % (sx * 10), sx - 0.07, sx + 0.07, -6.88, -6.74, ent_z0 - 0.42, ent_z0 - 0.30,
            P("bulb_warm" if mode == "christmas" else "lamp_shade_soft"))


def build_dormers(mode):
    fn, out, s = _fb("front")
    W = P("trim_white")
    for c in (-2.2, 2.2):
        tag = "w" if c < 0 else "e"
        fy = -4.95
        # open-front dormer: two side walls + front wall with a window opening
        for sx, tg in ((c - 0.68, "l"), (c + 0.68, "r")):
            box("dormer_%s_side_%s" % (tag, tg), sx - 0.10, sx + 0.10, fy, -3.30, 9.55, 11.80, W)
        wall("dormer_%s_front" % tag, "X", fy, c - 0.78, c + 0.78, 9.55, 11.80, 0.12, W,
             [(c - 0.40, c + 0.40, 10.20, 11.42)])
        box("dormer_%s_back" % tag, c - 0.78, c + 0.78, -3.40, -3.30, 9.90, 11.80, W)
        # front window
        fw = 0.06
        box("dor_%s_ft" % tag, c - 0.40, c + 0.40, fy - 0.05, fy + 0.06, 11.36, 11.42, W)
        box("dor_%s_fb" % tag, c - 0.40, c + 0.40, fy - 0.05, fy + 0.06, 10.20, 10.26, W)
        box("dor_%s_fl" % tag, c - 0.40, c - 0.34, fy - 0.05, fy + 0.06, 10.26, 11.36, W)
        box("dor_%s_fr" % tag, c + 0.34, c + 0.40, fy - 0.05, fy + 0.06, 10.26, 11.36, W)
        box("dor_%s_g" % tag, c - 0.34, c + 0.34, fy - 0.015, fy + 0.015, 10.26, 11.36, P("glass"))
        box("dor_%s_mv" % tag, c - 0.018, c + 0.018, fy - 0.03, fy + 0.03, 10.26, 11.36, W)
        box("dor_%s_mh" % tag, c - 0.34, c + 0.34, fy - 0.03, fy + 0.03, 10.79, 10.83, W)
        # little gable roof
        extrude_poly("dormer_%s_roof" % tag, [(c - 0.90, 11.78), (c + 0.90, 11.78), (c, 12.22)], "Y", -5.20, -3.20,
                     P("roof_slate"))
        extrude_poly("dormer_%s_trim" % tag, [(c - 0.86, 11.72), (c + 0.86, 11.72), (c, 12.14)], "Y", -5.22, -5.16, W)
        if mode == "christmas":
            extrude_poly("dormer_%s_snow" % tag, [(c - 0.84, 11.90), (c + 0.84, 11.90), (c, 12.30)], "Y", -5.22, -3.22,
                         P("roof_snow"))


def _attic_window_interior():
    for c, tag in ((-2.2, "w"), (2.2, "e")):
        w = {"a0": c - 0.42, "a1": c + 0.42, "z0": 8.35, "z1": 9.55, "shutters": False}
        add_window("front", w, "attic_" + tag, out=-4.86, s=1, depth=0.30, shutters=False)


def build_openings(mode):
    for i, w in enumerate(C.WINDOWS):
        add_window(w["facade"], w, "%s_%d" % (w["name"], i))
    _front_door()
    _back_door()
    build_portico_stoop(mode)
    build_dormers(mode)
    _attic_window_interior()


# ------------------------------------------------------------------------------------------------
# stairs and balustrades
# ------------------------------------------------------------------------------------------------
def _baluster_row(name, x0, x1, y0, y1, z0, z1, mat, spacing=0.12, size=0.028):
    """Row of thin balusters along a line (axis aligned)."""
    bnds = []
    if abs(y1 - y0) < 1e-6:      # along X
        n = max(1, int((x1 - x0) / spacing))
        for i in range(n):
            cx = x0 + (i + 0.5) * (x1 - x0) / n
            bnds.append((cx - size / 2, cx + size / 2, y0 - size / 2, y0 + size / 2, z0, z1))
    else:                         # along Y
        n = max(1, int((y1 - y0) / spacing))
        for i in range(n):
            cy = y0 + (i + 0.5) * (y1 - y0) / n
            bnds.append((x0 - size / 2, x0 + size / 2, cy - size / 2, cy + size / 2, z0, z1))
    return mbox(name, bnds, mat, col="Architecture")


def build_grand_stair(mode):
    r = C.F2 / 17.0
    t = (C.GS_Y1 - C.GS_Y0) / 17.0
    walnuts = P("wood_walnut")
    white = P("trim_white")
    # steps
    for i in range(17):
        zt = (i + 1) * r
        y0 = C.GS_Y0 + i * t
        box("gs_tread_%02d" % i, C.GS_X0, C.GS_X1, y0 - 0.03, y0 + t, zt - 0.04, zt, walnuts, bevel=0.008)
        box("gs_riser_%02d" % i, C.GS_X0 + 0.08, C.GS_X1 - 0.08, y0 - 0.02, y0 + 0.02, zt - r, zt - 0.035, white)
        box("gs_runner_%02d" % i, -0.58, 0.58, y0 - 0.025, y0 + t - 0.01, zt, zt + 0.012, P("runner_red"))
    # sloped soffit under the stairs
    extrude_poly("gs_soffit", [(C.GS_Y0, 0.0), (C.GS_Y1, C.F2 - r), (C.GS_Y1, C.F2 - r - 0.18), (C.GS_Y0, -0.18)], "X",
                 C.GS_X0, C.GS_X1, P("plaster_white"))
    # side stringers
    for sx, tag in ((C.GS_X0 - 0.04, "l"), (C.GS_X1 + 0.04, "r")):
        extrude_poly("gs_stringer_" + tag,
                     [(C.GS_Y0, -0.05), (C.GS_Y1, C.F2 - 0.02), (C.GS_Y1, C.F2 - 0.48), (C.GS_Y0, -0.42)], "X",
                     sx - 0.05, sx + 0.05, white)
    # handrails and balusters
    for sx, tag in ((C.GS_X0 + 0.03, "l"), (C.GS_X1 - 0.03, "r")):
        extrude_poly("gs_rail_" + tag, [(C.GS_Y0, 0.98), (C.GS_Y1, C.F2 + 0.96), (C.GS_Y1, C.F2 + 1.06), (C.GS_Y0, 1.08)],
                     "X", sx - 0.045, sx + 0.045, walnuts)
        # newel post
        box("gs_newel_" + tag, sx - 0.09, sx + 0.09, C.GS_Y0 - 0.10, C.GS_Y0 + 0.08, 0.0, 1.30, walnuts, bevel=0.02)
        ellipsoid("gs_newel_cap_" + tag, sx, C.GS_Y0 - 0.01, 1.38, 0.10, 0.10, 0.10, walnuts, col="Architecture")
        bnds = []
        for i in range(17):
            yy = C.GS_Y0 + (i + 0.5) * t
            z0 = (i + 1) * r
            z1 = z0 + 0.98 + (yy - C.GS_Y0) * 0.0   # rail height above this step
            bnds.append((sx - 0.017, sx + 0.017, yy - 0.017, yy + 0.017, z0, z0 + 0.945))
        mbox("gs_balusters_" + tag, bnds, white, col="Architecture")
    # hanging garland on the rails (Christmas)
    if mode == "christmas":
        from .christmas import garland_along_rail
        garland_along_rail("gs_garland_l", C.GS_X0 + 0.03, C.GS_Y0 + 0.1, 1.02, C.GS_Y1 - 0.15, C.F2 + 0.96)
        garland_along_rail("gs_garland_r", C.GS_X1 - 0.03, C.GS_Y0 + 0.1, 1.02, C.GS_Y1 - 0.15, C.F2 + 0.96)
    # balustrade across the front edge of the void (second floor)
    yb = C.GS_Y0
    box("void_rail_front", C.GS_X0 - 0.08, C.GS_X1 + 0.08, yb - 0.05, yb + 0.05, C.F2 + 0.92, C.F2 + 1.00, walnuts)
    _baluster_row("void_bal_front", C.GS_X0 + 0.06, C.GS_X1 - 0.06, yb, yb, C.F2 + 0.02, C.F2 + 0.92, white)


def build_basement_stair(mode):
    n = 16
    r = 3.0 / n
    t = (C.BSS_Y1 - C.BSS_Y0) / (n - 1)
    for i in range(n - 1):
        zt = -(i + 1) * r
        y0 = C.BSS_Y0 + i * t
        box("bs_tread_%02d" % i, C.BSS_X0, C.BSS_X1, y0 - 0.02, y0 + t, zt - 0.04, zt, P("wood_oak"))
        box("bs_riser_%02d" % i, C.BSS_X0, C.BSS_X1, y0 - 0.02, y0 + 0.02, zt - r, zt - 0.035, P("wood_painted_cream"))
    # last riser down to the basement floor
    box("bs_riser_last", C.BSS_X0, C.BSS_X1, C.BSS_Y1 - 0.02, C.BSS_Y1 + 0.02, -3.0, -3.0 + 0.0 + r - 0.04,
        P("wood_painted_cream"))


def build_attic_stair(mode):
    n = 17
    r = (C.ATTIC - C.F2) / n
    t = (C.AS_X1 - C.AS_X0) / n
    w = P("wood_oak")
    wi = P("trim_white")
    for i in range(n):
        zt = C.F2 + (i + 1) * r
        x0 = C.AS_X0 + i * t
        box("as_tread_%02d" % i, x0 - 0.02, x0 + t, C.AS_Y0, C.AS_Y1, zt - 0.035, zt, w)
        box("as_riser_%02d" % i, x0 - 0.015, x0 + 0.015, C.AS_Y0, C.AS_Y1, zt - r, zt - 0.03, wi)
    # sloped soffit
    extrude_poly("as_soffit", [(C.AS_X0, C.F2 - 0.05), (C.AS_X1, C.ATTIC - 0.05), (C.AS_X1, C.ATTIC - 0.25),
                               (C.AS_X0, C.F2 - 0.25)], "Y", C.AS_Y0, C.AS_Y1, P("plaster_white"))
    # handrail on the corridor side (y = AS_Y0)
    yr = C.AS_Y0 - 0.02
    extrude_poly("as_rail", [(C.AS_X0, C.F2 + 0.86), (C.AS_X1, C.ATTIC + 0.90), (C.AS_X1, C.ATTIC + 1.00),
                             (C.AS_X0, C.F2 + 0.96)], "Y", yr - 0.04, yr + 0.04, P("wood_walnut"))
    bnds = []
    for i in range(n):
        xx = C.AS_X0 + (i + 0.5) * t
        z0 = C.F2 + (i + 1) * r
        bnds.append((xx - 0.015, xx + 0.015, yr - 0.015, yr + 0.015, z0, z0 + 0.86))
    mbox("as_balusters", bnds, wi, col="Architecture")
    # balustrade around the attic floor opening
    az = C.ATTIC + 0.015
    wz = P("wood_walnut")
    top = az + 0.94
    box("as_hole_rail_front", C.AS_X0, C.AS_X1 + 0.06, C.AS_Y0 - 0.09, C.AS_Y0 - 0.01, top - 0.07, top, wz)
    box("as_hole_rail_back", C.AS_X0, C.AS_X1 + 0.06, C.AS_Y1 + 0.01, C.AS_Y1 + 0.09, top - 0.07, top, wz)
    box("as_hole_rail_end", C.AS_X0 - 0.09, C.AS_X0 - 0.01, C.AS_Y0 - 0.01, C.AS_Y1 + 0.01, top - 0.07, top, wz)
    _baluster_row("as_hole_bal_f", C.AS_X0, C.AS_X1, C.AS_Y0 - 0.05, C.AS_Y0 - 0.05, az, top - 0.07, wi, 0.14)
    _baluster_row("as_hole_bal_b", C.AS_X0, C.AS_X1, C.AS_Y1 + 0.05, C.AS_Y1 + 0.05, az, top - 0.07, wi, 0.14)
    _baluster_row("as_hole_bal_e", C.AS_X0 - 0.05, C.AS_X0 - 0.05, C.AS_Y0, C.AS_Y1, az, top - 0.07, wi, 0.14)


def build_stairs(mode):
    build_grand_stair(mode)
    build_basement_stair(mode)
    build_attic_stair(mode)
