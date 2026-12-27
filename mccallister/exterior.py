"""Yard, horseshoe driveway, walk, hedges, trees, iron fence, gate pillars and street lamps."""
import math
import random
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid, poly, mesh_obj
from .mats import M

COL = "Exterior"


def P(n):
    return M[n]


def build_ground(mode):
    lawn = P("snow") if mode == "christmas" else P("grass")
    # lawn around the house footprint (not under it, so the basement stair shaft stays open)
    box("lawn", -70, -9.2, -70, 50, -0.40, -0.02, lawn, col=COL)
    box("lawn_east", 9.2, 70, -70, 50, -0.40, -0.02, lawn, col=COL)
    box("lawn_front", -9.2, 9.2, -70, -5.2, -0.40, -0.02, lawn, col=COL)
    box("lawn_back", -9.2, 9.2, 5.2, 50, -0.40, -0.02, lawn, col=COL)
    # street + sidewalk
    box("street", -70, 70, -52, -40, -0.03, -0.01, P("asphalt"), col=COL)
    box("sidewalk", -70, 70, -40, -38.2, -0.02, 0.02, P("concrete"), col=COL)


def _annulus(name, cx, cy, r0, r1, a_start_deg, a_end_deg, z0, z1, mat, segs=72):
    """Flat ring sector between angles (counter-clockwise)."""
    verts, faces = [], []
    n = segs
    for i in range(n + 1):
        a = math.radians(a_start_deg + (a_end_deg - a_start_deg) * i / n)
        ca, sa = math.cos(a), math.sin(a)
        verts += [(cx + r0 * ca, cy + r0 * sa, z0), (cx + r1 * ca, cy + r1 * sa, z0),
                  (cx + r1 * ca, cy + r1 * sa, z1), (cx + r0 * ca, cy + r0 * sa, z1)]
    for i in range(n):
        o = i * 4
        p = (i + 1) * 4
        faces += [(o + 2, o + 3, p + 3, p + 2), (o + 3, o, p, p + 3), (o + 1, o + 2, p + 2, p + 1)]
    return mesh_obj(name, verts, faces, mat, COL)


def build_driveway(mode):
    mat = P("asphalt")
    cx, cy = 0.0, -19.5
    r0, r1 = 8.5, 13.5
    # loop from 290 deg CCW to 250 deg (= 610 deg): leaves the street-side opening
    _annulus("drive_loop", cx, cy, r0, r1, 290, 610, -0.03, 0.012, mat)
    for tag, a in (("r", 290.0), ("l", 250.0)):
        ar = math.radians(a)
        ix, ox = cx + r0 * math.cos(ar), cx + r1 * math.cos(ar)
        iy, oy = cy + r0 * math.sin(ar), cy + r1 * math.sin(ar)
        verts = [(ix, iy, -0.03), (ox, oy, -0.03), (ox, -52, -0.03), (ix, -52, -0.03),
                 (ix, iy, 0.012), (ox, oy, 0.012), (ox, -52, 0.012), (ix, -52, 0.012)]
        faces = [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)]
        mesh_obj("drive_entry_" + tag, verts, faces, mat, COL)
    # front walk from the inner ring to the stoop steps
    slab_x0, slab_x1 = -0.95, 0.95
    r = r0
    # wall of the annulus faces the house between 250 and 290 deg -> the inner edge at 270 deg is y = cy - r
    walk_y0 = cy - r
    y = walk_y0
    i = 0
    while y < C.STOOP_Y0 - 0.02:
        y1 = min(y + 0.62, C.STOOP_Y0)
        box("walk_%02d" % i, slab_x0, slab_x1, y + 0.015, y1 - 0.015, -0.02, 0.02, P("paver"), col=COL)
        y = y1
        i += 1


def build_hedges(mode):
    hedge = P("hedge")
    top = P("hedge_snow") if mode == "christmas" else None
    rows = [
        ("hedge_front_l", -8.7, -2.5, -6.45, -5.75, 0.0, 0.95),
        ("hedge_front_r", 2.5, 8.7, -6.45, -5.75, 0.0, 0.95),
        ("hedge_side_l", -10.1, -9.45, -4.4, 4.4, 0.0, 0.85),
        ("hedge_side_r", 9.45, 10.1, -4.4, 4.4, 0.0, 0.85),
        ("hedge_loop_l", -11.9, -11.3, -10.5, -4.2, 0.0, 0.7),
        ("hedge_loop_r", 11.3, 11.9, -10.5, -4.2, 0.0, 0.7),
        ("hedge_back_l", -8.5, -1.2, 6.0, 6.6, 0.0, 0.8),
        ("hedge_back_r", 1.2, 8.5, 6.0, 6.6, 0.0, 0.8),
    ]
    for name, x0, x1, y0, y1, z0, z1 in rows:
        box(name, x0, x1, y0, y1, z0, z1, hedge, col=COL, bevel=0.16, seg=3)
        if top:
            box(name + "_snow", x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, z1 - 0.02, z1 + 0.10, top, col=COL,
                bevel=0.12, seg=3)


# ------------------------------------------------------------------------------------------------
# trees
# ------------------------------------------------------------------------------------------------
def tree_deciduous(name, x, y, s=1.0, seed=0):
    rnd = random.Random(seed)
    cylinder(name + "_trunk", x, y, -0.02, 3.3 * s, 0.34 * s, P("bark"), col=COL, segs=14, r_top=0.20 * s)
    blobs = [(0.0, 0.0, 4.9, 2.0, 1.9, 1.6), (1.5, 0.3, 4.3, 1.5, 1.4, 1.2), (-1.5, -0.3, 4.4, 1.4, 1.4, 1.2),
             (0.4, 1.4, 4.2, 1.3, 1.3, 1.1), (-0.5, -1.4, 4.5, 1.4, 1.3, 1.1), (0.3, 0.2, 6.0, 1.35, 1.35, 1.1),
             (-1.0, 0.9, 5.4, 1.2, 1.2, 1.0), (1.1, -1.0, 5.3, 1.2, 1.2, 1.0)]
    for i, (dx, dy, dz, rx, ry, rz) in enumerate(blobs):
        ellipsoid("%s_c%d" % (name, i), x + dx * s + rnd.uniform(-0.15, 0.15) * s, y + dy * s + rnd.uniform(-0.15, 0.15) * s,
                  dz * s, rx * s, ry * s, rz * s, P("leaf_green"), col=COL, segs=16, rings=9)


def tree_pine(name, x, y, h=9.0, snow=False, lights=False):
    cylinder(name + "_trunk", x, y, -0.02, h * 0.3, 0.26 * h / 9.0, P("bark"), col=COL, segs=12, r_top=0.16 * h / 9.0)
    tiers = 5
    for k in range(tiers):
        z0 = h * (0.16 + 0.155 * k)
        z1 = z0 + h * 0.36
        r = h * 0.27 * (1.0 - 0.14 * k)
        cylinder("%s_tier%d" % (name, k), x, y, z0, z1, r, P("pine"), col=COL, segs=18, r_top=0.03)
        if snow:
            cylinder("%s_snow%d" % (name, k), x, y, z0 + (z1 - z0) * 0.18, z1 + 0.05, r * 0.93, P("pine_snow"), col=COL,
                     segs=18, r_top=0.03)
        if lights:
            rnd = random.Random(hash(name) + k)
            cols = ["bulb_warm", "bulb_warm", "bulb_warm", "bulb_red", "bulb_gold", "bulb_green", "bulb_blue"]
            n = 14
            for i in range(n):
                a = 2 * math.pi * i / n + k * 0.4
                t = 0.35 + 0.55 * ((i * 7 + k * 3) % 5) / 4.0
                rr = r * (1 - t) + 0.04
                box("%s_b%d_%d" % (name, k, i), x + rr * math.cos(a) - 0.04, x + rr * math.cos(a) + 0.04,
                    y + rr * math.sin(a) - 0.04, y + rr * math.sin(a) + 0.04, z0 + (z1 - z0) * t - 0.05,
                    z0 + (z1 - z0) * t + 0.05, P(cols[(i + k) % len(cols)]), col="Christmas")


def build_trees(mode):
    xs = mode == "christmas"
    # large trees at the lot edge
    pines = [(-18.5, -15.0, 9.0), (19.0, -15.5, 8.5), (-22.0, 3.0, 10.0), (22.5, 5.0, 9.5),
             (-17.0, 18.0, 10.0), (17.5, 19.0, 10.0), (-29.0, -29.0, 9.0), (29.0, -28.0, 9.0)]
    for i, (x, y, h) in enumerate(pines):
        tree_pine("pine_%d" % i, x, y, h, snow=xs, lights=xs)
    # smaller pines in the back garden
    for i, (x, y, h) in enumerate([(-11.5, 11.5, 6.0), (10.5, 12.0, 5.5), (0.0, 14.5, 6.5)]):
        tree_pine("gpine_%d" % i, x, y, h, snow=xs, lights=xs)
    # yard trees
    if not xs:
        for i, (x, y, s) in enumerate([(-13.5, -8.5, 1.0), (13.5, -8.0, 0.95), (-14.0, -32.0, 1.15), (15.0, -31.0, 1.05)]):
            tree_deciduous("oak_%d" % i, x, y, s, seed=i)
    else:
        tree_pine("front_pine_l", -5.6, -13.6, 5.4, snow=True, lights=True)
        tree_pine("front_pine_r", 5.6, -13.6, 5.0, snow=True, lights=True)


def build_treehouse():
    x, y = -14.0, 13.5
    box("th_platform", x - 1.6, x + 1.6, y - 1.6, y + 1.6, 2.9, 3.05, P("wood_oak"), col=COL)
    for dx, dy in ((-1.4, -1.4), (1.4, -1.4), (1.4, 1.4), (-1.4, 1.4)):
        box("th_post_%d_%d" % (dx * 10, dy * 10), x + dx - 0.07, x + dx + 0.07, y + dy - 0.07, y + dy + 0.07, 0.0, 2.9,
            P("wood_oak"), col=COL)
    box("th_floor_walls", x - 1.3, x + 1.3, y - 1.3, y + 1.3, 3.05, 4.7, P("wood_oak"), col=COL)
    poly("th_roof", [(x - 1.8, y - 1.8, 4.7), (x + 1.8, y - 1.8, 4.7), (x + 1.8, y + 1.8, 4.7), (x - 1.8, y + 1.8, 4.7),
                     (x, y, 5.9), (x, y, 5.9), (x, y, 5.9), (x, y, 5.9)],
         [(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)], P("roof_slate"), COL)
    cylinder("th_tree_trunk", x + 1.6, y + 0.6, 0.0, 7.5, 0.35, P("bark"), col=COL, segs=12, r_top=0.22)
    ellipsoid("th_tree_canopy", x + 1.6, y + 0.6, 8.0, 2.6, 2.5, 1.8, P("pine"), col=COL, segs=16, rings=9)


# ------------------------------------------------------------------------------------------------
# fence, pillars, lamps
# ------------------------------------------------------------------------------------------------
def build_fence(mode):
    y = -38.2
    iron = P("iron_black")
    base = P("stone_step")
    spans = [(-40.0, -7.2), (7.2, 40.0)]
    for si, (x0, x1) in enumerate(spans):
        box("fence_base_%d" % si, x0, x1, y - 0.12, y + 0.12, -0.02, 0.22, base, col=COL)
        # rails
        box("fence_rail_top_%d" % si, x0, x1, y - 0.03, y + 0.03, 1.42, 1.48, iron, col=COL)
        box("fence_rail_bot_%d" % si, x0, x1, y - 0.03, y + 0.03, 0.36, 0.42, iron, col=COL)
        # bars
        bnds = []
        n = int((x1 - x0) / 0.16)
        for i in range(n + 1):
            cx = x0 + 0.04 + i * (x1 - x0 - 0.08) / n
            bnds.append((cx - 0.015, cx + 0.015, y - 0.015, y + 0.015, 0.22, 1.62))
            bnds.append((cx - 0.045, cx + 0.045, y - 0.02, y + 0.02, 1.60, 1.66))
        mbox("fence_bars_%d" % si, bnds, iron, col=COL)


def _pillar(name, x, y, h=2.6, w=0.75, mode="day"):
    box(name, x - w / 2, x + w / 2, y - w / 2, y + w / 2, -0.02, h, P("brick"), col=COL)
    box(name + "_cap", x - w / 2 - 0.09, x + w / 2 + 0.09, y - w / 2 - 0.09, y + w / 2 + 0.09, h, h + 0.14,
        P("stone_step"), col=COL)
    if mode == "christmas":
        box(name + "_snow", x - w / 2 - 0.09, x + w / 2 + 0.09, y - w / 2 - 0.09, y + w / 2 + 0.09, h + 0.14, h + 0.22,
            P("roof_snow"), col=COL)


def _lamp(name, x, y, h=2.6, mode="day"):
    box(name + "_plinth", x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.0, 0.35, P("iron_black"), col=COL)
    cylinder(name + "_post", x, y, 0.35, h, 0.055, P("iron_black"), col=COL, segs=12)
    box(name + "_lantern", x - 0.14, x + 0.14, y - 0.14, y + 0.14, h, h + 0.38, P("black_plastic"), col=COL)
    box(name + "_glass", x - 0.11, x + 0.11, y - 0.11, y + 0.11, h + 0.03, h + 0.34,
        P("bulb_warm" if mode == "christmas" else "lamp_shade_soft"), col=COL)
    cylinder(name + "_top", x, y, h + 0.38, h + 0.52, 0.19, P("iron_black"), col=COL, segs=4, r_top=0.02)


def build_hardscape(mode):
    # gate pillars at the driveway entries
    for sx in (-1, 1):
        _pillar("gate_pillar_%d" % sx, 7.0 * sx, -38.2, mode=mode)
        _pillar("walk_pillar_%d" % sx, 3.6 * sx, -38.2, mode=mode)
        _pillar("walk_pillar_in_%d" % sx, 1.9 * sx, -30.2, h=1.9, w=0.6, mode=mode)
    # lamp posts along the walk and in the yard
    lamps = [(-2.35, -25.0), (2.35, -25.0), (-2.35, -15.0), (2.35, -15.0), (-10.6, -9.4), (10.6, -9.4)]
    for i, (x, y) in enumerate(lamps):
        _lamp("lamp_%d" % i, x, y, 2.5 if abs(x) > 3 else 2.2, mode)


def build_exterior(mode):
    build_ground(mode)
    build_driveway(mode)
    build_hedges(mode)
    build_trees(mode)
    build_treehouse()
    build_fence(mode)
    build_hardscape(mode)
