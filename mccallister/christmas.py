"""Christmas decorations: trees, wreaths, garlands, exterior light strings."""
import math
import random
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid, torus, mesh_obj, extrude_poly
from .mats import M

COL = "Christmas"
WARM = ["bulb_warm", "bulb_warm", "bulb_warm", "bulb_gold", "bulb_red", "bulb_green", "bulb_blue"]


def P(n):
    return M[n]


class Bulbs:
    """Collects small glowing cubes and flushes them into one mesh per material."""

    def __init__(self):
        self.buckets = {}

    def add(self, mat, x, y, z, size=0.05):
        h = size / 2.0
        self.buckets.setdefault(mat, []).append((x - h, x + h, y - h, y + h, z - h, z + h))

    def flush(self, prefix="bulbs"):
        for i, (mat, bnds) in enumerate(sorted(self.buckets.items())):
            mbox("%s_%s_%d" % (prefix, mat, i), bnds, P(mat), col=COL)


def string_line(bulbs, p0, p1, spacing=0.3, mats=None, size=0.055, sag=0.0, offset=0.0):
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(1, int(L / spacing))
    mats = mats or WARM
    for i in range(n + 1):
        t = i / n
        z = p0[2] + dz * t - sag * 4 * t * (1 - t)
        bulbs.add(mats[(i + int(offset)) % len(mats)], p0[0] + dx * t, p0[1] + dy * t, z, size)


def string_poly(bulbs, pts, spacing=0.3, mats=None, size=0.055, offset=0.0):
    for a, b in zip(pts[:-1], pts[1:]):
        string_line(bulbs, a, b, spacing, mats, size, offset=offset)
        offset += 1


def garland_along_rail(name, x, y0, z0, y1, z1):
    """Green garland with warm lights and red bows, following a sloped handrail."""
    rnd = random.Random(hash(name) & 0xffff)
    L = math.sqrt((y1 - y0) ** 2 + (z1 - z0) ** 2)
    n = int(L / 0.24)
    bulbs = Bulbs()
    for i in range(n + 1):
        t = i / n
        y = y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t - 0.06
        ellipsoid("%s_g%03d" % (name, i), x + rnd.uniform(-0.03, 0.03), y, z, 0.10, 0.17, 0.12, P("pine"), col=COL,
                  segs=10, rings=6)
        if i % 2 == 0:
            bulbs.add(WARM[i % len(WARM)], x + 0.10, y, z - 0.02, 0.045)
        if i % 6 == 3:
            ellipsoid("%s_bow%02d" % (name, i), x, y, z - 0.10, 0.09, 0.13, 0.08, P("toy_red"), col=COL, segs=10, rings=6)
    bulbs.flush(name + "_b")


def wreath(name, center, R=0.36, r=0.11, axis="Y", lights=True, bow=True):
    cx, cy, cz = center
    torus(name + "_ring", center, R, r, P("pine"), col=COL, axis=axis, segs=32, rsegs=10)
    rnd = random.Random(hash(name) & 0xffff)
    for i in range(10):
        a = 2 * math.pi * i / 10
        if axis == "Y":
            p = (cx + (R + rnd.uniform(-0.08, 0.08)) * math.cos(a), cy - 0.10, cz + (R + rnd.uniform(-0.08, 0.08)) * math.sin(a))
        else:
            p = (cx - 0.10, cy + (R + rnd.uniform(-0.08, 0.08)) * math.cos(a), cz + (R + rnd.uniform(-0.08, 0.08)) * math.sin(a))
        ellipsoid("%s_pine%02d" % (name, i), p[0], p[1], p[2], 0.09, 0.09, 0.09, P("pine"), col=COL, segs=10, rings=6)
    if lights:
        bulbs = Bulbs()
        for i in range(14):
            a = 2 * math.pi * i / 14 + 0.2
            if axis == "Y":
                bulbs.add(WARM[i % len(WARM)], cx + R * math.cos(a), cy - 0.13, cz + R * math.sin(a), 0.05)
            else:
                bulbs.add(WARM[i % len(WARM)], cx - 0.13, cy + R * math.cos(a), cz + R * math.sin(a), 0.05)
        bulbs.flush(name + "_b")
    if bow:
        if axis == "Y":
            ellipsoid(name + "_bow1", cx - 0.11, cy - 0.14, cz - R, 0.10, 0.06, 0.075, P("toy_red"), col=COL, segs=10, rings=6)
            ellipsoid(name + "_bow2", cx + 0.11, cy - 0.14, cz - R, 0.10, 0.06, 0.075, P("toy_red"), col=COL, segs=10, rings=6)
            ellipsoid(name + "_bow3", cx, cy - 0.15, cz - R, 0.05, 0.05, 0.05, P("toy_red"), col=COL, segs=10, rings=6)
        else:
            ellipsoid(name + "_bow1", cx - 0.14, cy - 0.11, cz - R, 0.06, 0.10, 0.075, P("toy_red"), col=COL, segs=10, rings=6)
            ellipsoid(name + "_bow2", cx - 0.14, cy + 0.11, cz - R, 0.06, 0.10, 0.075, P("toy_red"), col=COL, segs=10, rings=6)


def christmas_tree(name, x, y, base_z, h=2.6, radius=1.0, lights=True, star=True, skirt=True, presents=True, seed=0):
    rnd = random.Random(seed + 17)
    # stand / skirt
    cylinder(name + "_pot", x, y, base_z, base_z + 0.22, radius * 0.28, P("brass"), col=COL, segs=20, r_top=radius * 0.22)
    if skirt:
        cylinder(name + "_skirt", x, y, base_z + 0.0, base_z + 0.03, radius * 0.55, P("runner_red"), col=COL, segs=28)
    tiers = 6
    orn_cols = ["toy_red", "toy_blue", "toy_yellow", "brass", "china", "toy_green"]
    bulbs = Bulbs()
    for k in range(tiers):
        z0 = base_z + 0.18 + h * 0.135 * k
        z1 = z0 + h * 0.34
        r = radius * (1.0 - 0.13 * k)
        cylinder("%s_tier%d" % (name, k), x, y, z0, z1, r, P("pine"), col=COL, segs=24, r_top=0.03)
        # ornaments + lights on the visible cone surface
        for i in range(10):
            a = 2 * math.pi * i / 10 + k * 0.55 + rnd.uniform(-0.12, 0.12)
            tt = 0.25 + 0.55 * ((i * 3 + k) % 5) / 4.0
            rr = r * (1 - tt) * 0.93 + 0.035
            zz = z0 + (z1 - z0) * tt
            if i % 2 == 0:
                ellipsoid("%s_orn%d_%d" % (name, k, i), x + rr * math.cos(a), y + rr * math.sin(a), zz,
                          0.075, 0.075, 0.085, P(orn_cols[(i + k) % len(orn_cols)]), col=COL, segs=12, rings=8)
            if lights:
                for j in range(2):
                    a2 = a + 0.3 + j * 0.25
                    tt2 = 0.12 + 0.35 * j + 0.3 * ((i + k) % 3) / 2.0
                    rr2 = r * (1 - tt2) * 0.95 + 0.03
                    bulbs.add(WARM[(i + k + j) % len(WARM)], x + rr2 * math.cos(a2), y + rr2 * math.sin(a2),
                              z0 + (z1 - z0) * tt2, 0.045)
    top_z = base_z + 0.18 + h * 0.135 * (tiers - 1) + h * 0.34
    if star:
        ellipsoid(name + "_star", x, y, top_z + 0.16, 0.11, 0.11, 0.15, P("star_gold"), col=COL, segs=14, rings=8)
        ellipsoid(name + "_star_h", x, y, top_z + 0.16, 0.20, 0.03, 0.045, P("star_gold"), col=COL, segs=10, rings=6)
        ellipsoid(name + "_star_v", x, y, top_z + 0.16, 0.03, 0.20, 0.045, P("star_gold"), col=COL, segs=10, rings=6)
    bulbs.flush(name + "_b")
    if presents:
        cols = ["toy_red", "toy_green", "toy_blue", "toy_gold" if "toy_gold" in M else "brass", "toy_yellow"]
        for i in range(5):
            a = 2 * math.pi * i / 5 + 0.3
            d = radius * 0.72 + rnd.uniform(-0.05, 0.12)
            px, py = x + d * math.cos(a), y + d * math.sin(a)
            sx, sy = rnd.uniform(0.28, 0.42), rnd.uniform(0.26, 0.36)
            hh = rnd.uniform(0.18, 0.34)
            box("%s_gift%d" % (name, i), px - sx / 2, px + sx / 2, py - sy / 2, py + sy / 2, base_z, base_z + hh,
                P(cols[i % len(cols)]), col=COL, bevel=0.01)
            box("%s_gift%d_rib" % (name, i), px - 0.035, px + 0.035, py - sy / 2 - 0.005, py + sy / 2 + 0.005, base_z,
                base_z + hh + 0.012, P("brass"), col=COL)
            box("%s_gift%d_rib2" % (name, i), px - sx / 2 - 0.005, px + sx / 2 + 0.005, py - 0.035, py + 0.035, base_z,
                base_z + hh + 0.012, P("brass"), col=COL)


def build_exterior_lights():
    b = Bulbs()
    # front eave
    string_line(b, (-9.6, C.WY0 - 0.52, C.EAVES - 0.06), (9.6, C.WY0 - 0.52, C.EAVES - 0.06), 0.30, offset=0)
    # back eave
    string_line(b, (9.6, C.WY1 + 0.52, C.EAVES - 0.06), (-9.6, C.WY1 + 0.52, C.EAVES - 0.06), 0.34, offset=2)
    # hips
    string_line(b, (-9.62, C.WY0 - 0.50, C.EAVES - 0.04), (-4.35, 0.0, C.RIDGE + 0.08), 0.33, offset=1)
    string_line(b, (9.62, C.WY0 - 0.50, C.EAVES - 0.04), (4.35, 0.0, C.RIDGE + 0.08), 0.33, offset=3)
    string_line(b, (-9.62, C.WY1 + 0.50, C.EAVES - 0.04), (-4.35, 0.0, C.RIDGE + 0.08), 0.36, offset=4)
    string_line(b, (9.62, C.WY1 + 0.50, C.EAVES - 0.04), (4.35, 0.0, C.RIDGE + 0.08), 0.36, offset=5)
    # porch columns
    for sx in (-C.PORTICO_X, C.PORTICO_X):
        string_line(b, (sx + 0.22, C.PORTICO_Y - 0.1, C.STOOP_TOP + 0.4), (sx + 0.22, C.PORTICO_Y - 0.1, C.STOOP_TOP + 3.05),
                    0.24, offset=1)
    # pediment arch
    ez = C.STOOP_TOP + 3.12 + 0.40
    rx, rz = 1.86, 0.95
    pts = [(rx * math.cos(math.pi * k / 14.0), -7.36, ez + rz * math.sin(math.pi * k / 14.0)) for k in range(1, 14)]
    string_poly(b, pts, 0.26, offset=2)
    # dormer gable outlines
    for c in (-2.2, 2.2):
        string_poly(b, [(c - 0.9, -5.24, 11.82), (c, -5.24, 12.26), (c + 0.9, -5.24, 11.82)], 0.24, offset=1)
    # second-floor front windows: outline with warm white
    for w in C.WINDOWS:
        if w["facade"] == "front" and w["z0"] > 3.9 and w["kind"] == "std":
            a0, a1, z0, z1 = w["a0"] - 0.04, w["a1"] + 0.04, w["z0"] - 0.04, w["z1"] + 0.04
            y = C.WY0 - 0.08
            string_poly(b, [(a0, y, z0), (a1, y, z0), (a1, y, z1), (a0, y, z1), (a0, y, z0)], 0.22, ["bulb_gold", "bulb_warm"],
                        offset=1)
        if w["facade"] == "front" and w["kind"] == "tall":
            a0, a1, z0, z1 = w["a0"] - 0.04, w["a1"] + 0.04, w["z0"] - 0.04, w["z1"] + 0.04
            y = C.WY0 - 0.08
            string_poly(b, [(a0, y, z0), (a1, y, z0), (a1, y, z1), (a0, y, z1), (a0, y, z0)], 0.24, ["bulb_gold", "bulb_warm"],
                        offset=2)
    # hedge tops
    rnd = random.Random(7)
    for (x0, x1, y0, y1, zt) in [(-8.7, -2.5, -6.45, -5.75, 0.98), (2.5, 8.7, -6.45, -5.75, 0.98)]:
        n = int((x1 - x0) / 0.26)
        for i in range(n + 1):
            b.add(WARM[i % len(WARM)], x0 + i * (x1 - x0) / n, (y0 + y1) / 2 + rnd.uniform(-0.08, 0.08), zt, 0.055)
    # gate pillars
    for sx in (-7.0, 7.0, -3.6, 3.6):
        string_line(b, (sx - 0.42, -38.2 - 0.42, 0.4), (sx - 0.42, -38.2 - 0.42, 2.55), 0.24, offset=2)
    b.flush("ext_lights")
