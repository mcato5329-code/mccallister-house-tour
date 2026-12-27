"""Reusable furniture builders (chairs, beds, sofas, lamps, curtains, shelves ...).

Every builder works in LOCAL floor height: the module variable ZOFF (set with set_z) is added to all
heights, so the same builders work on the ground floor (0.0), second floor (3.60), attic (6.875) and basement (-3.0).
Functions that take an explicit world z (lamps, pendants, rugs, curtains, paintings ...) convert it back first.
"""
import math
import random
from . import config as C
from .kit import box as _box, mbox as _mbox, cylinder as _cyl, ellipsoid as _ell, torus as _tor
from .mats import M

COL = "Furniture"
MODE = "day"
ZOFF = 0.0


def set_mode(m):
    global MODE
    MODE = m


def set_z(v):
    global ZOFF
    ZOFF = float(v)


def P(n):
    return M[n]


def box(name, x0, x1, y0, y1, z0, z1, mat, col=COL, bevel=0.0, seg=2):
    return _box(name, x0, x1, y0, y1, z0 + ZOFF, z1 + ZOFF, mat, col=col, bevel=bevel, seg=seg)


def mbox(name, bnds, mat, col=COL, smooth=False):
    return _mbox(name, [(a, b, c, d, e + ZOFF, f + ZOFF) for (a, b, c, d, e, f) in bnds], mat, col=col, smooth=smooth)


def cylinder(name, cx, cy, z0, z1, r, mat, col=COL, segs=24, r_top=None, smooth=False):
    return _cyl(name, cx, cy, z0 + ZOFF, z1 + ZOFF, r, mat, col=col, segs=segs, r_top=r_top, smooth=smooth)


def ellipsoid(name, cx, cy, cz, rx, ry, rz, mat, col=COL, segs=24, rings=12, smooth=True):
    return _ell(name, cx, cy, cz + ZOFF, rx, ry, rz, mat, col=col, segs=segs, rings=rings, smooth=smooth)


def torus(name, center, R, r, mat, col=COL, axis="Y", segs=36, rsegs=10):
    return _tor(name, (center[0], center[1], center[2] + ZOFF), R, r, mat, col=col, axis=axis, segs=segs, rsegs=rsegs)


class Frame:
    """Local frame: ang = direction the front of the object faces (0 = +Y, 90 = +X, 180 = -Y, 270 = -X).
    u runs forward/back, v runs left/right, z is local height above the floor."""

    def __init__(self, x, y, ang=0.0):
        a = math.radians(ang)
        self.f = (math.sin(a), math.cos(a))
        self.s = (math.cos(a), -math.sin(a))
        self.x, self.y = x, y

    def b(self, name, u0, u1, v0, v1, z0, z1, mat, bevel=0.0):
        pts = [(self.x + self.f[0] * u + self.s[0] * v, self.y + self.f[1] * u + self.s[1] * v)
               for u in (u0, u1) for v in (v0, v1)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return box(name, min(xs), max(xs), min(ys), max(ys), z0, z1, mat, col=COL, bevel=bevel)


# ------------------------------------------------------------------------------------------------
# seating
# ------------------------------------------------------------------------------------------------
def chair(name, x, y, ang, frame_mat, seat_mat, w=0.46, d=0.46, seat_h=0.46, back_h=1.0, legs_mat=None):
    fr = Frame(x, y, ang)
    lm = P(legs_mat or frame_mat)
    fm = P(frame_mat)
    for su in (-1, 1):
        for sv in (-1, 1):
            fr.b("%s_leg%d%d" % (name, su, sv), su * (d / 2 - 0.035) - 0.022, su * (d / 2 - 0.035) + 0.022,
                 sv * (w / 2 - 0.035) - 0.022, sv * (w / 2 - 0.035) + 0.022, 0.0, seat_h - 0.07, lm)
    fr.b(name + "_seat", -d / 2, d / 2, -w / 2, w / 2, seat_h - 0.075, seat_h, fm)
    fr.b(name + "_cush", -d / 2 + 0.03, d / 2 - 0.02, -w / 2 + 0.03, w / 2 - 0.03, seat_h, seat_h + 0.045, P(seat_mat),
         bevel=0.018)
    for sv in (-1, 1):
        fr.b("%s_bp%d" % (name, sv), -d / 2 - 0.02, -d / 2 + 0.03, sv * (w / 2 - 0.035) - 0.022, sv * (w / 2 - 0.035) + 0.022,
             seat_h, back_h, lm)
    fr.b(name + "_top", -d / 2 - 0.03, -d / 2 + 0.02, -w / 2, w / 2, back_h - 0.10, back_h, fm)
    fr.b(name + "_splat", -d / 2 - 0.012, -d / 2 + 0.012, -w / 2 + 0.05, w / 2 - 0.05, seat_h + 0.16, back_h - 0.12,
         fm, bevel=0.006)
    return fr


def stool(name, x, y, seat_mat="wood_oak", leg_mat="wood_walnut", h=0.68, r=0.17):
    cylinder(name + "_seat", x, y, h - 0.04, h, r, P(seat_mat), col=COL, segs=20)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        box("%s_leg%d" % (name, i), x + (r - 0.03) * math.cos(a) - 0.022, x + (r - 0.03) * math.cos(a) + 0.022,
            y + (r - 0.03) * math.sin(a) - 0.022, y + (r - 0.03) * math.sin(a) + 0.022, 0.0, h - 0.04, P(leg_mat), col=COL)
    torus(name + "_ring", (x, y, 0.24), r * 0.82, 0.014, P(leg_mat), col=COL, axis="Z", segs=20, rsegs=6)


def sofa(name, x, y, ang, width, depth, mat, pillow_mats=(), seats=3, back_h=0.92, arm_h=0.68, seat_h=0.44):
    fr = Frame(x, y, ang)
    m = P(mat)
    hw, hd = width / 2.0, depth / 2.0
    fr.b(name + "_base", -hd, hd, -hw, hw, 0.10, seat_h - 0.04, m, bevel=0.03)
    for su in (-1, 1):
        for sv in (-1, 1):
            fr.b("%s_leg%d%d" % (name, su, sv), su * (hd - 0.1) - 0.035, su * (hd - 0.1) + 0.035,
                 sv * (hw - 0.1) - 0.035, sv * (hw - 0.1) + 0.035, 0.0, 0.10, P("wood_walnut"))
    fr.b(name + "_back", -hd, -hd + 0.22, -hw, hw, seat_h - 0.04, back_h, m, bevel=0.05)
    for sv, tag in ((-1, "l"), (1, "r")):
        va, vb = (-hw, -hw + 0.20) if sv < 0 else (hw - 0.20, hw)
        fr.b("%s_arm_%s" % (name, tag), -hd + 0.02, hd, va, vb, seat_h - 0.04, arm_h, m, bevel=0.05)
    inner0, inner1 = -hd + 0.22, hd - 0.02
    span = (width - 0.4) / seats
    for i in range(seats):
        v0 = -hw + 0.2 + i * span
        fr.b("%s_cush%d" % (name, i), inner0 + 0.02, inner1, v0 + 0.01, v0 + span - 0.01, seat_h - 0.04, seat_h + 0.10, m,
             bevel=0.045)
        fr.b("%s_bcush%d" % (name, i), -hd + 0.22, -hd + 0.42, v0 + 0.03, v0 + span - 0.03, seat_h + 0.10, back_h + 0.06,
             m, bevel=0.06)
    for i, pm in enumerate(pillow_mats):
        vv = -hw + 0.42 + i * (width - 0.84) / max(1, len(pillow_mats) - 1) if len(pillow_mats) > 1 else 0.0
        fr.b("%s_pillow%d" % (name, i), -hd + 0.40, -hd + 0.56, vv - 0.19, vv + 0.19, seat_h + 0.08, seat_h + 0.44,
             P(pm), bevel=0.06)
    return fr


def armchair(name, x, y, ang, mat="sofa_burgundy", pillow=None, pillow_mat="pillow_cream"):
    pm = (pillow_mat,) if pillow else ()
    return sofa(name, x, y, ang, 0.95, 0.92, mat, pillow_mats=pm, seats=1, back_h=0.98, arm_h=0.66)


# ------------------------------------------------------------------------------------------------
# beds and tables
# ------------------------------------------------------------------------------------------------
def bed(name, x, y, ang, w, l, frame_mat="wood_walnut", bed_mat="bed_blue", head_mat=None, pillow_mat="linen_white",
        throw_mat="pillow_red", h_head=1.25, n_pillows=2, canopy=False):
    fr = Frame(x, y, ang)
    hm = P(head_mat or frame_mat)
    fm = P(frame_mat)
    for su in (-1, 1):
        for sv in (-1, 1):
            fr.b("%s_leg%d%d" % (name, su, sv), su * (l / 2 - 0.07) - 0.04, su * (l / 2 - 0.07) + 0.04,
                 sv * (w / 2 - 0.07) - 0.04, sv * (w / 2 - 0.07) + 0.04, 0.0, 0.16, fm)
    fr.b(name + "_frame", -l / 2, l / 2, -w / 2, w / 2, 0.16, 0.38, fm, bevel=0.02)
    fr.b(name + "_headboard", -l / 2 - 0.06, -l / 2 + 0.05, -w / 2 - 0.03, w / 2 + 0.03, 0.0, h_head, hm, bevel=0.03)
    fr.b(name + "_hb_panel", -l / 2 - 0.07, -l / 2 + 0.0, -w / 2 + 0.12, w / 2 - 0.12, 0.45, h_head - 0.16, P(bed_mat),
         bevel=0.03)
    fr.b(name + "_footboard", l / 2 - 0.05, l / 2 + 0.03, -w / 2 - 0.02, w / 2 + 0.02, 0.0, 0.58, hm, bevel=0.03)
    fr.b(name + "_mattress", -l / 2 + 0.06, l / 2 - 0.06, -w / 2 + 0.05, w / 2 - 0.05, 0.38, 0.60, P("linen_white"),
         bevel=0.05)
    fr.b(name + "_duvet", -l / 2 + 0.78, l / 2 - 0.03, -w / 2 - 0.02, w / 2 + 0.02, 0.52, 0.66, P(bed_mat), bevel=0.05)
    fr.b(name + "_throw", l / 2 - 0.72, l / 2 - 0.14, -w / 2 - 0.04, w / 2 + 0.04, 0.60, 0.685, P(throw_mat), bevel=0.03)
    for i in range(n_pillows):
        if n_pillows == 1:
            vv = 0.0
        else:
            vv = -w / 2 + 0.32 + i * (w - 0.64) / (n_pillows - 1)
        fr.b("%s_pillow%d" % (name, i), -l / 2 + 0.10, -l / 2 + 0.24, vv - 0.26, vv + 0.26, 0.64, 0.84,
             P(pillow_mat), bevel=0.06)
        fr.b("%s_pillowf%d" % (name, i), -l / 2 + 0.24, -l / 2 + 0.50, vv - 0.22, vv + 0.22, 0.62, 0.76,
             P(pillow_mat), bevel=0.07)
    if canopy:
        for sv in (-1, 1):
            fr.b("%s_cpost%d" % (name, sv), -l / 2 + 0.0, -l / 2 + 0.07, sv * (w / 2) - 0.035, sv * (w / 2) + 0.035,
                 0.0, 2.3, hm)
            fr.b("%s_cpostf%d" % (name, sv), l / 2 - 0.07, l / 2, sv * (w / 2) - 0.035, sv * (w / 2) + 0.035, 0.0, 2.2,
                 hm)
        fr.b(name + "_ctop", -l / 2, l / 2, -w / 2, w / 2, 2.26, 2.34, hm)
    return fr


def table(name, x, y, ang, w, l, h, top_mat="wood_walnut", leg_mat="wood_walnut", thick=0.05, leg_size=0.07,
          inset=0.08, apron=True):
    fr = Frame(x, y, ang)
    tm, lm = P(top_mat), P(leg_mat)
    fr.b(name + "_top", -l / 2, l / 2, -w / 2, w / 2, h - thick, h, tm, bevel=0.012)
    for su in (-1, 1):
        for sv in (-1, 1):
            cu = su * (l / 2 - inset)
            cv = sv * (w / 2 - inset)
            fr.b("%s_leg%d%d" % (name, su, sv), cu - leg_size / 2, cu + leg_size / 2, cv - leg_size / 2, cv + leg_size / 2,
                 0.0, h - thick, lm)
    if apron:
        fr.b(name + "_ap1", -l / 2 + inset, l / 2 - inset, -w / 2 + inset - 0.03, -w / 2 + inset + 0.01, h - thick - 0.09,
             h - thick, lm)
        fr.b(name + "_ap2", -l / 2 + inset, l / 2 - inset, w / 2 - inset - 0.01, w / 2 - inset + 0.03, h - thick - 0.09,
             h - thick, lm)
        fr.b(name + "_ap3", -l / 2 + inset - 0.03, -l / 2 + inset + 0.01, -w / 2 + inset, w / 2 - inset, h - thick - 0.09,
             h - thick, lm)
        fr.b(name + "_ap4", l / 2 - inset - 0.01, l / 2 - inset + 0.03, -w / 2 + inset, w / 2 - inset, h - thick - 0.09,
             h - thick, lm)
    return fr


def round_table(name, x, y, r, h, top_mat="wood_mahogany", leg_mat="wood_mahogany", pedestal=True):
    cylinder(name + "_top", x, y, h - 0.045, h, r, P(top_mat), col=COL, segs=32)
    if pedestal:
        cylinder(name + "_ped", x, y, 0.06, h - 0.045, 0.06, P(leg_mat), col=COL, segs=16, r_top=0.09)
        cylinder(name + "_foot", x, y, 0.0, 0.06, r * 0.55, P(leg_mat), col=COL, segs=24, r_top=0.07)
    else:
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            box("%s_leg%d" % (name, i), x + (r - 0.07) * math.cos(a) - 0.025, x + (r - 0.07) * math.cos(a) + 0.025,
                y + (r - 0.07) * math.sin(a) - 0.025, y + (r - 0.07) * math.sin(a) + 0.025, 0.0, h - 0.045, P(leg_mat),
                col=COL)


# ------------------------------------------------------------------------------------------------
# lighting fixtures (explicit WORLD z)
# ------------------------------------------------------------------------------------------------
def table_lamp(name, x, y, z, shade="lamp_shade"):
    z = z - ZOFF
    cylinder(name + "_base", x, y, z, z + 0.05, 0.085, P("brass"), col=COL, segs=20)
    cylinder(name + "_body", x, y, z + 0.05, z + 0.30, 0.035, P("brass"), col=COL, segs=14, r_top=0.025)
    cylinder(name + "_shade", x, y, z + 0.30, z + 0.56, 0.19, P(shade), col=COL, segs=24, r_top=0.115)
    ellipsoid(name + "_glow", x, y, z + 0.42, 0.05, 0.05, 0.07, P("bulb_warm"), col=COL, segs=10, rings=6)


def floor_lamp(name, x, y, shade="lamp_shade"):
    cylinder(name + "_base", x, y, 0.0, 0.04, 0.17, P("brass"), col=COL, segs=24, r_top=0.10)
    cylinder(name + "_pole", x, y, 0.04, 1.45, 0.018, P("brass"), col=COL, segs=12)
    cylinder(name + "_shade", x, y, 1.42, 1.74, 0.27, P(shade), col=COL, segs=28, r_top=0.17)


def pendant(name, x, y, z_ceil, shade="lamp_shade", r_bot=0.22, drop=0.95):
    z_ceil = z_ceil - ZOFF
    z = z_ceil - drop
    cylinder(name + "_cord", x, y, z + 0.20, z_ceil, 0.012, P("black_plastic"), col=COL, segs=8)
    cylinder(name + "_shade", x, y, z, z + 0.22, r_bot, P(shade), col=COL, segs=28, r_top=0.055)
    ellipsoid(name + "_bulb", x, y, z + 0.05, 0.05, 0.05, 0.07, P("bulb_warm"), col=COL, segs=10, rings=6)


def flush_light(name, x, y, z_ceil, drop=0.22):
    z_ceil = z_ceil - ZOFF
    cylinder(name + "_stem", x, y, z_ceil - drop, z_ceil, 0.02, P("brass"), col=COL, segs=10)
    cylinder(name + "_base", x, y, z_ceil - drop - 0.05, z_ceil - drop, 0.14, P("brass"), col=COL, segs=20, r_top=0.06)
    ellipsoid(name + "_dome", x, y, z_ceil - drop - 0.13, 0.17, 0.17, 0.14, P("lamp_shade"), col=COL, segs=22, rings=10)


def chandelier(name, x, y, z_ceil, body_z, r=0.5, tiers=2, n_bulbs=8):
    z_ceil = z_ceil - ZOFF
    body_z = body_z - ZOFF
    cylinder(name + "_rod", x, y, body_z, z_ceil, 0.02, P("brass"), col=COL, segs=12)
    ellipsoid(name + "_hub", x, y, body_z, 0.085, 0.085, 0.15, P("brass"), col=COL, segs=16, rings=10)
    cylinder(name + "_drop", x, y, body_z - 0.30, body_z - 0.12, 0.025, P("brass"), col=COL, segs=12, r_top=0.06)
    ellipsoid(name + "_finial", x, y, body_z - 0.34, 0.045, 0.045, 0.06, P("brass"), col=COL, segs=12, rings=8)
    for ti in range(tiers):
        rr = r * (1 - 0.42 * ti)
        zz = body_z - 0.02 + ti * 0.18
        torus("%s_ring%d" % (name, ti), (x, y, zz), rr, 0.022, P("brass"), col=COL, axis="Z", segs=32, rsegs=8)
        nb = max(4, n_bulbs - ti * 3)
        for i in range(nb):
            a = 2 * math.pi * i / nb + ti * 0.35
            px, py = x + rr * math.cos(a), y + rr * math.sin(a)
            cylinder("%s_c%d_%d" % (name, ti, i), px, py, zz + 0.02, zz + 0.13, 0.022, P("china"), col=COL, segs=10)
            ellipsoid("%s_f%d_%d" % (name, ti, i), px, py, zz + 0.18, 0.028, 0.028, 0.05, P("bulb_warm"), col=COL,
                      segs=10, rings=6)


def sconce(name, axis, wall_pos, inward, a, z):
    """Small wall lamp. axis 'X': wall along X (a = x), 'Y': wall along Y (a = y). z is the WORLD height."""
    z = z - ZOFF
    d0, d1 = wall_pos, wall_pos + inward * 0.10
    lo, hi = min(d0, d1), max(d0, d1)
    if axis == "X":
        box(name + "_plate", a - 0.06, a + 0.06, lo, hi, z - 0.10, z + 0.10, P("brass"), col=COL, bevel=0.01)
        box(name + "_arm", a - 0.015, a + 0.015, lo, hi, z - 0.02, z + 0.02, P("brass"), col=COL)
        box(name + "_shade", a - 0.075, a + 0.075, lo, hi, z + 0.02, z + 0.17, P("lamp_shade"), col=COL)
    else:
        box(name + "_plate", lo, hi, a - 0.06, a + 0.06, z - 0.10, z + 0.10, P("brass"), col=COL, bevel=0.01)
        box(name + "_arm", lo, hi, a - 0.015, a + 0.015, z - 0.02, z + 0.02, P("brass"), col=COL)
        box(name + "_shade", lo, hi, a - 0.075, a + 0.075, z + 0.02, z + 0.17, P("lamp_shade"), col=COL)


# ------------------------------------------------------------------------------------------------
# decor (explicit WORLD z where heights are given)
# ------------------------------------------------------------------------------------------------
def painting(name, axis, wall_pos, inward, a0, a1, z0, z1, art_mat="book_teal", frame_mat="brass"):
    z0 = z0 - ZOFF
    z1 = z1 - ZOFF
    d = wall_pos
    fd0, fd1 = sorted([d, d + inward * 0.045])
    ad0, ad1 = sorted([d + inward * 0.045, d + inward * 0.055])
    if axis == "X":
        box(name + "_frame", a0, a1, fd0, fd1, z0, z1, P(frame_mat), col=COL, bevel=0.012)
        box(name + "_art", a0 + 0.07, a1 - 0.07, ad0, ad1, z0 + 0.07, z1 - 0.07, P(art_mat), col=COL)
    else:
        box(name + "_frame", fd0, fd1, a0, a1, z0, z1, P(frame_mat), col=COL, bevel=0.012)
        box(name + "_art", ad0, ad1, a0 + 0.07, a1 - 0.07, z0 + 0.07, z1 - 0.07, P(art_mat), col=COL)


def mirror_box(name, axis, wall_pos, inward, a0, a1, z0, z1, frame_mat="brass"):
    z0 = z0 - ZOFF
    z1 = z1 - ZOFF
    d = wall_pos
    fd0, fd1 = sorted([d, d + inward * 0.05])
    ad0, ad1 = sorted([d + inward * 0.05, d + inward * 0.062])
    if axis == "X":
        box(name + "_frame", a0, a1, fd0, fd1, z0, z1, P(frame_mat), col=COL, bevel=0.012)
        box(name + "_glass", a0 + 0.06, a1 - 0.06, ad0, ad1, z0 + 0.06, z1 - 0.06, P("mirror"), col=COL)
    else:
        box(name + "_frame", fd0, fd1, a0, a1, z0, z1, P(frame_mat), col=COL, bevel=0.012)
        box(name + "_glass", ad0, ad1, a0 + 0.06, a1 - 0.06, z0 + 0.06, z1 - 0.06, P("mirror"), col=COL)


def curtains(name, axis, wall_pos, inward, a0, a1, z_top, mat, z_bot=0.06, panel=0.34):
    """Rod + two pleated panels on a wall. z_top / z_bot are WORLD heights."""
    z_top = z_top - ZOFF
    z_bot = z_bot - ZOFF
    if axis == "X":
        box(name + "_rod", a0 - 0.18, a1 + 0.18, wall_pos + inward * 0.06 - 0.018, wall_pos + inward * 0.06 + 0.018,
            z_top - 0.025, z_top + 0.025, P("brass"), col=COL)
        spans = [(a0, a0 + panel), (a1 - panel, a1)]
        for si, (s0, s1) in enumerate(spans):
            n = 5
            for k in range(n):
                x0 = s0 + (s1 - s0) * k / n
                x1 = s0 + (s1 - s0) * (k + 1) / n
                dd = 0.05 + 0.035 * (k % 2)
                y0, y1 = sorted([wall_pos + inward * 0.05, wall_pos + inward * (0.05 + dd)])
                box("%s_p%d_%d" % (name, si, k), x0, x1, y0, y1, z_bot, z_top - 0.02, P(mat), col=COL, bevel=0.012)
    else:
        box(name + "_rod", wall_pos + inward * 0.06 - 0.018, wall_pos + inward * 0.06 + 0.018, a0 - 0.18, a1 + 0.18,
            z_top - 0.025, z_top + 0.025, P("brass"), col=COL)
        spans = [(a0, a0 + panel), (a1 - panel, a1)]
        for si, (s0, s1) in enumerate(spans):
            n = 5
            for k in range(n):
                y0 = s0 + (s1 - s0) * k / n
                y1 = s0 + (s1 - s0) * (k + 1) / n
                dd = 0.05 + 0.035 * (k % 2)
                x0, x1 = sorted([wall_pos + inward * 0.05, wall_pos + inward * (0.05 + dd)])
                box("%s_p%d_%d" % (name, si, k), x0, x1, y0, y1, z_bot, z_top - 0.02, P(mat), col=COL, bevel=0.012)


BOOK_MATS = ["book_red", "book_green", "book_navy", "book_gold", "book_cream", "book_brown", "book_teal"]


def books(name, x0, x1, y0, y1, z0, h=0.28, axis="X", seed=0, fill=1.0):
    """z0 is LOCAL (relative to the shelf caller's local frame)."""
    rnd = random.Random(seed)
    buckets = {}
    pos = 0.0
    length = (x1 - x0) if axis == "X" else (y1 - y0)
    end = length * fill
    while pos < end - 0.03:
        w = rnd.uniform(0.024, 0.052)
        hh = h * rnd.uniform(0.72, 1.0)
        m = BOOK_MATS[rnd.randrange(len(BOOK_MATS))]
        if axis == "X":
            buckets.setdefault(m, []).append((x0 + pos, min(x1, x0 + pos + w - 0.003), y0, y1, z0, z0 + hh))
        else:
            buckets.setdefault(m, []).append((x0, x1, y0 + pos, min(y1, y0 + pos + w - 0.003), z0, z0 + hh))
        pos += w + 0.003
    for m, b in buckets.items():
        mbox(name + "_" + m, b, P(m), col=COL)


def rug(name, x0, x1, y0, y1, z, mat="rug_oriental", thick=0.014):
    z = z - ZOFF
    box(name, x0, x1, y0, y1, z, z + thick, P(mat), col=COL, bevel=0.004)


def round_rug(name, x, y, r, z, mat="carpet_red", thick=0.014):
    z = z - ZOFF
    cylinder(name, x, y, z, z + thick, r, P(mat), col=COL, segs=40)


def plant(name, x, y, z=0.0, h=1.1, pot="terracotta", leaf="plant_green", seed=0, pot_r=None):
    z = z - ZOFF
    rnd = random.Random(seed)
    pr = pot_r or h * 0.17
    cylinder(name + "_pot", x, y, z, z + h * 0.34, pr, P(pot), col=COL, segs=20, r_top=pr * 1.18)
    cylinder(name + "_soil", x, y, z + h * 0.30, z + h * 0.345, pr * 1.08, P("bark"), col=COL, segs=20)
    cylinder(name + "_stem", x, y, z + h * 0.32, z + h * 0.62, 0.02, P("bark"), col=COL, segs=8)
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.25, 0.25)
        rr = h * rnd.uniform(0.16, 0.30)
        zz = z + h * rnd.uniform(0.58, 0.98)
        ellipsoid("%s_leaf%d" % (name, i), x + rr * math.cos(a), y + rr * math.sin(a), zz,
                  0.10 + h * 0.05, 0.32 + h * 0.10, 0.10 + h * 0.03, P(leaf), col=COL, segs=12, rings=7)


def bookshelf(name, axis, wall_pos, inward, a0, a1, z0, z1, depth=0.36, mat="wood_walnut", n_shelves=5, seed=0, fill=0.9):
    """Built-in bookcase against a wall. z0/z1 are WORLD heights."""
    z0 = z0 - ZOFF
    z1 = z1 - ZOFF
    d0 = wall_pos + inward * 0.02
    d1 = wall_pos + inward * (0.02 + depth)
    fd0, fd1 = sorted([d0, d1])
    n = n_shelves
    if axis == "X":
        box(name + "_body", a0, a1, fd0, fd1, z0, z1, P(mat), col=COL)
        for i in range(n):
            zz = z0 + 0.10 + (z1 - z0 - 0.2) * i / n
            hh = (z1 - z0 - 0.25) / n
            lo, hi = sorted([d1, d1 + inward * 0.02])
            box("%s_lip%d" % (name, i), a0, a1, lo, hi, zz - 0.03, zz, P(mat), col=COL)
            by0, by1 = sorted([d1, d1 - inward * 0.30])
            books("%s_books%d" % (name, i), a0 + 0.05, a1 - 0.05, by0, by1, zz, h=hh * 0.95, axis="X", seed=seed + i * 7, fill=fill)
    else:
        box(name + "_body", fd0, fd1, a0, a1, z0, z1, P(mat), col=COL)
        for i in range(n):
            zz = z0 + 0.10 + (z1 - z0 - 0.2) * i / n
            hh = (z1 - z0 - 0.25) / n
            lo, hi = sorted([d1, d1 + inward * 0.02])
            box("%s_lip%d" % (name, i), lo, hi, a0, a1, zz - 0.03, zz, P(mat), col=COL)
            bx0, bx1 = sorted([d1, d1 - inward * 0.30])
            books("%s_books%d" % (name, i), bx0, bx1, a0 + 0.05, a1 - 0.05, zz, h=hh * 0.95, axis="Y", seed=seed + i * 7, fill=fill)


def fireplace(name, x_wall, y_wall, z0=0.0, width=1.7, height=1.3, fire=True, stockings=False):
    """Fireplace on a wall along Y at x = x_wall; the room is at x > x_wall. z0 is the WORLD floor height."""
    z0 = z0 - ZOFF
    xw = x_wall
    hw = width / 2
    marble = P("marble_white")
    box(name + "_hearth", xw, xw + 0.70, y_wall - hw - 0.15, y_wall + hw + 0.15, z0, z0 + 0.04, marble, col=COL, bevel=0.01)
    for sv, tag in ((-1, "l"), (1, "r")):
        ya, yb = (y_wall - hw, y_wall - hw + 0.30) if sv < 0 else (y_wall + hw - 0.30, y_wall + hw)
        box("%s_leg_%s" % (name, tag), xw, xw + 0.30, ya, yb, z0, z0 + height - 0.28, marble, col=COL, bevel=0.02)
    box(name + "_lintel", xw, xw + 0.30, y_wall - hw, y_wall + hw, z0 + height - 0.28, z0 + height, marble, col=COL, bevel=0.02)
    box(name + "_mantel", xw, xw + 0.42, y_wall - hw - 0.12, y_wall + hw + 0.12, z0 + height, z0 + height + 0.11,
        P("wood_walnut"), col=COL, bevel=0.02)
    box(name + "_firebox", xw, xw + 0.05, y_wall - hw + 0.30, y_wall + hw - 0.30, z0 + 0.04, z0 + height - 0.28,
        P("black_plastic"), col=COL)
    box(name + "_fireback", xw, xw + 0.22, y_wall - hw + 0.30, y_wall + hw - 0.30, z0 + 1.0, z0 + height - 0.28,
        marble, col=COL)
    if fire:
        for i, (yy, zz, rr) in enumerate(((y_wall - 0.18, 0.17, 0.07), (y_wall + 0.14, 0.17, 0.07), (y_wall - 0.02, 0.27, 0.065))):
            box("%s_log%d" % (name, i), xw + 0.12, xw + 0.56, yy - 0.16, yy + 0.16, z0 + zz - rr, z0 + zz + rr, P("bark"),
                col=COL, bevel=0.02)
        for i, (yy, zz) in enumerate(((y_wall - 0.12, 0.42), (y_wall + 0.10, 0.46), (y_wall, 0.58))):
            ellipsoid("%s_flame%d" % (name, i), xw + 0.28, yy, z0 + zz, 0.09, 0.13, 0.20, P("fire_glow"), col=COL,
                      segs=12, rings=8)
        box(name + "_embers", xw + 0.10, xw + 0.55, y_wall - 0.32, y_wall + 0.32, z0 + 0.04, z0 + 0.12, P("fire_ember"), col=COL)
    cylinder(name + "_clk", xw + 0.20, y_wall, z0 + height + 0.11, z0 + height + 0.36, 0.11, P("brass"), col=COL, segs=20)
    cylinder(name + "_clkf", xw + 0.19, y_wall, z0 + height + 0.22, z0 + height + 0.34, 0.075, P("china"), col=COL, segs=20)
    for i, yy in enumerate((y_wall - hw + 0.12, y_wall + hw - 0.12)):
        cylinder("%s_cand%d" % (name, i), xw + 0.20, yy, z0 + height + 0.11, z0 + height + 0.25, 0.035, P("brass"), col=COL, segs=12)
        cylinder("%s_candle%d" % (name, i), xw + 0.20, yy, z0 + height + 0.25, z0 + height + 0.52, 0.022, P("candle_wax"),
                 col=COL, segs=10)
        ellipsoid("%s_fl%d" % (name, i), xw + 0.20, yy, z0 + height + 0.56, 0.018, 0.018, 0.035, P("bulb_warm"), col=COL,
                  segs=8, rings=5)
    if stockings:
        for i, yy in enumerate((y_wall - 0.52, y_wall - 0.18, y_wall + 0.18, y_wall + 0.52)):
            cm = "toy_red" if i % 2 == 0 else "toy_green"
            box("%s_stock%d" % (name, i), xw + 0.31, xw + 0.40, yy - 0.09, yy + 0.09, z0 + height - 0.45, z0 + height - 0.02,
                P(cm), col=COL, bevel=0.02)
            box("%s_stock_cuff%d" % (name, i), xw + 0.30, xw + 0.41, yy - 0.10, yy + 0.10, z0 + height - 0.16, z0 + height - 0.02,
                P("linen_white"), col=COL, bevel=0.015)
