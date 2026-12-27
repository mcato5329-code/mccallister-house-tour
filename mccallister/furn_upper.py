"""Second floor: master bedroom, master bathroom, hall bathroom, bedroom 2 (Buzz), bedroom 3 (girls)."""
import math
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid
from .mats import M
from . import furn_kit as K

COL = "Furniture"
Z2 = C.F2 + 0.02
ZB = C.F2 + 0.03   # bathroom tile top


def P(n):
    return M[n]


def toilet(name, x, y, ang=0, z0=Z2):
    """Toilet with its tank against the wall behind it; ang = direction the bowl faces."""
    a = math.radians(ang)
    du, dv = math.sin(a), math.cos(a)      # forward
    su, sv = math.cos(a), -math.sin(a)     # lateral

    def B(nm, u0, u1, v0, v1, za, zb, mat, bevel=0.0):
        pts = [(x + du * u + su * v, y + dv * u + sv * v) for u in (u0, u1) for v in (v0, v1)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        box(nm, min(xs), max(xs), min(ys), max(ys), za, zb, mat, col=COL, bevel=bevel)

    B(name + "_tank", -0.42, -0.20, -0.24, 0.24, z0 + 0.42, z0 + 0.82, P("porcelain"), 0.035)
    B(name + "_lid", -0.44, -0.19, -0.25, 0.25, z0 + 0.82, z0 + 0.855, P("porcelain"), 0.02)
    B(name + "_seat", -0.12, 0.30, -0.20, 0.20, z0 + 0.40, z0 + 0.45, P("linen_white"), 0.05)
    cx, cy = x + du * 0.08, y + dv * 0.08
    ellipsoid(name + "_bowl", cx, cy, z0 + 0.25, 0.20, 0.20, 0.22 if ang in (0, 180) else 0.20, P("porcelain"), col=COL,
              segs=22, rings=12)
    cylinder(name + "_foot", cx, cy, z0, z0 + 0.22, 0.13, P("porcelain"), col=COL, segs=20, r_top=0.17)
    B(name + "_flush", -0.32, -0.22, -0.07, 0.07, z0 + 0.86, z0 + 0.89, P("chrome"), 0.01)


# ------------------------------------------------------------------------------------------------
def master_bedroom(mode):
    F = "Furniture"
    z0 = Z2
    K.set_z(Z2)
    K.rug("master_rug", -7.7, -3.9, -3.75, -0.35, z0, "carpet_cream")
    K.bed("master_bed", -5.8, -0.85, 180, 1.95, 2.12, "wood_mahogany", "bed_blue", None, "linen_white", "curtain_gold",
          h_head=1.38)
    for tag, xx in (("l", -7.15), ("r", -4.45)):
        K.table("master_ns_" + tag, xx, 0.03, 180, 0.50, 0.42, 0.62, "wood_mahogany", "wood_mahogany", inset=0.05, leg_size=0.05)
        K.table_lamp("master_lamp_" + tag, xx, 0.03, z0 + 0.62)
        box("master_book_" + tag, xx - 0.12, xx + 0.10, -0.12, 0.02, z0 + 0.62, z0 + 0.65,
            P("book_red" if tag == "l" else "book_navy"), col=F, bevel=0.008)
    # bench at the foot of the bed
    K.sofa("master_bench", -5.8, -2.2, 180, 1.35, 0.44, "sofa_cream", seats=1, back_h=0.62, arm_h=0.5, seat_h=0.40) if False else None
    box("master_bench_seat", -6.48, -5.12, -2.42, -1.98, z0 + 0.36, z0 + 0.47, P("sofa_cream"), col=F, bevel=0.04)
    for xx in (-6.38, -5.22):
        for yy in (-2.36, -2.04):
            box("master_bench_leg_%d_%d" % (int(xx * 100), int(yy * 100)), xx - 0.03, xx + 0.03, yy - 0.03, yy + 0.03, z0,
                z0 + 0.36, P("wood_mahogany"), col=F)
    # dresser + mirror on the right wall
    box("master_dresser", -3.30, -2.80, -3.65, -2.25, z0, z0 + 0.92, P("wood_mahogany"), col=F, bevel=0.02)
    box("master_dresser_top", -3.34, -2.80, -3.69, -2.21, z0 + 0.92, z0 + 0.96, P("wood_mahogany"), col=F, bevel=0.012)
    for j in range(3):
        yy = -3.60 + j * 0.46
        box("master_drawer_%d" % j, -3.29, -3.27, yy, yy + 0.42, z0 + 0.12, z0 + 0.82, P("wood_mahogany"), col=F, bevel=0.012)
        cylinder("master_drawer_knob_%d" % j, -3.25, yy + 0.21, z0 + 0.47, z0 + 0.52, 0.022, P("brass"), col=F, segs=10)
    K.mirror_box("master_mirror", "Y", -2.76, -1, -3.55, -2.35, z0 + 1.08, z0 + 2.38)
    ellipsoid("master_jewel", -3.05, -2.45, z0 + 1.01, 0.10, 0.14, 0.06, P("brass"), col=F, segs=16, rings=8)
    # armchair by the window + round side table
    K.armchair("master_ac", -7.95, -3.75, 90, "sofa_navy", pillow=True, pillow_mat="pillow_cream")
    K.round_table("master_side", -7.95, -2.92, 0.26, 0.58, "wood_mahogany", "wood_mahogany")
    box("master_sidebook", -8.10, -7.86, -3.00, -2.82, z0 + 0.58, z0 + 0.61, P("book_gold"), col=F, bevel=0.008)
    K.floor_lamp("master_floorlamp", -8.42, -4.45)
    K.plant("master_plant", -3.15, -0.25, z0, h=1.15, pot="pot_white", seed=61)
    # curtains
    K.curtains("master_curt_f1", "X", C.IY0, 1, -5.60, -4.20, z0 + 2.92, "curtain_blue", z_bot=z0 + 0.06)
    K.curtains("master_curt_f2", "X", C.IY0, 1, -4.02, -2.78, z0 + 2.92, "curtain_blue", z_bot=z0 + 0.06, panel=0.26)
    K.curtains("master_curt_s", "Y", C.IX0, 1, -3.22, -1.58, z0 + 2.92, "curtain_blue", z_bot=z0 + 0.06)
    K.flush_light("master_light", -5.8, -2.2, C.F2_CEIL)
    K.painting("master_art1", "X", C.PY, -1, -8.3, -7.5, z0 + 1.6, z0 + 2.4, "book_teal")
    K.painting("master_art2", "X", C.PY, -1, -4.1, -3.3, z0 + 1.6, z0 + 2.4, "book_gold")
    # Christmas: tiny tabletop tree on the dresser
    if mode == "christmas":
        from .christmas import christmas_tree
        christmas_tree("master_mini_tree", -3.05, -3.35, z0 + 0.96, h=0.62, radius=0.24, lights=True, star=True, skirt=False,
                       presents=False, seed=5)


# ------------------------------------------------------------------------------------------------
def master_bath(mode):
    F = "Furniture"
    z0 = ZB
    K.set_z(ZB)
    # clawfoot tub along the left wall
    box("mb_tub", -8.66, -7.78, 1.02, 2.28, z0 + 0.14, z0 + 0.60, P("porcelain"), col=F, bevel=0.16, seg=4)
    box("mb_tub_inner", -8.56, -7.88, 1.14, 2.16, z0 + 0.56, z0 + 0.605, P("bed_blue"), col=F, bevel=0.08, seg=3)
    for xx in (-8.56, -7.88):
        for yy in (1.14, 2.16):
            cylinder("mb_tub_foot_%d_%d" % (int(xx * 100), int(yy * 100)), xx, yy, z0, z0 + 0.16, 0.05, P("brass"), col=F, segs=10)
    cylinder("mb_tub_faucet", -8.74, 1.65, z0 + 0.58, z0 + 0.86, 0.022, P("chrome"), col=F, segs=12)
    box("mb_tub_spout", -8.72, -8.48, 1.63, 1.67, z0 + 0.82, z0 + 0.86, P("chrome"), col=F, bevel=0.012)
    box("mb_towel", -8.18, -7.86, 1.42, 1.66, z0 + 0.58, z0 + 0.66, P("towel"), col=F, bevel=0.02)
    # double vanity on the back wall
    box("mb_vanity", -7.36, -5.62, 2.24, 2.78, z0, z0 + 0.82, P("wood_painted_cream"), col=F, bevel=0.015)
    box("mb_vanity_top", -7.38, -5.60, 2.19, 2.80, z0 + 0.82, z0 + 0.865, P("granite_light"), col=F, bevel=0.014)
    for j in range(3):
        xx = -7.30 + j * 0.56
        box("mb_vdoor_%d" % j, xx, xx + 0.52, 2.225, 2.245, z0 + 0.14, z0 + 0.76, P("wood_painted_cream"), col=F, bevel=0.012)
        cylinder("mb_vknob_%d" % j, xx + (0.08 if j % 2 == 0 else 0.44), 2.20, z0 + 0.58, z0 + 0.62, 0.018, P("brass"), col=F, segs=10)
    for i, xx in enumerate((-6.98, -6.02)):
        ellipsoid("mb_basin_%d" % i, xx, 2.50, z0 + 0.865, 0.20, 0.15, 0.055, P("porcelain"), col=F, segs=22, rings=10)
        cylinder("mb_faucet_%d" % i, xx, 2.72, z0 + 0.865, z0 + 1.05, 0.02, P("chrome"), col=F, segs=12)
        box("mb_spout_%d" % i, xx - 0.018, xx + 0.018, 2.52, 2.73, z0 + 1.02, z0 + 1.05, P("chrome"), col=F, bevel=0.01)
    K.mirror_box("mb_mirror", "X", 2.80, -1, -7.38, -5.64, z0 + 1.12, z0 + 2.22, "brass")
    K.sconce("mb_sc_l", "X", 2.80, -1, -7.48, z0 + 2.28)
    K.sconce("mb_sc_r", "X", 2.80, -1, -5.54, z0 + 2.28)
    # toilet
    toilet("mb_toilet", -6.05, 0.92, 0, z0)
    K.rug("mb_mat", -7.2, -6.5, 1.75, 2.15, z0, "carpet_blue", 0.012)
    K.plant("mb_plant", -5.75, 2.55, z0 + 0.865, h=0.45, pot="pot_white", seed=63, pot_r=0.06)
    # small window on the left wall: no curtain, frosted look is fine
    K.flush_light("mb_light", -7.2, 1.7, C.F2_CEIL)


# ------------------------------------------------------------------------------------------------
def hall_bath(mode):
    F = "Furniture"
    z0 = ZB
    K.set_z(ZB)
    # tub along the left wall with shower curtain
    box("hb_tub", -5.40, -4.76, 0.58, 2.28, z0, z0 + 0.52, P("porcelain"), col=F, bevel=0.05)
    box("hb_tub_inner", -5.32, -4.84, 0.66, 2.20, z0 + 0.42, z0 + 0.525, P("china"), col=F, bevel=0.04)
    cylinder("hb_faucet", -5.36, 0.72, z0 + 0.52, z0 + 0.74, 0.02, P("chrome"), col=F, segs=10)
    box("hb_spout", -5.34, -5.16, 0.70, 0.74, z0 + 0.70, z0 + 0.74, P("chrome"), col=F, bevel=0.01)
    box("hb_rod", -4.72, -4.70, 0.58, 2.28, z0 + 1.92, z0 + 1.96, P("chrome"), col=F)
    for i, (ya, yb) in enumerate(((0.60, 1.18), (1.86, 2.28))):
        box("hb_shower_curtain_%d" % i, -4.725, -4.70, ya, yb, z0 + 0.56, z0 + 1.90, P("linen_white"), col=F, bevel=0.01)
    cylinder("hb_shower_head", -5.05, 2.66, z0 + 1.86, z0 + 1.98, 0.07, P("chrome"), col=F, segs=14)
    box("hb_shower_pipe", -5.07, -5.03, 2.64, 2.80, z0 + 1.90, z0 + 1.94, P("chrome"), col=F)
    # toilet
    toilet("hb_toilet", -3.22, 0.92, 0, z0)
    # vanity on the right wall
    # vanity on the back wall (the east wall holds the door from the landing)
    box("hb_vanity", -4.35, -3.40, 2.24, 2.80, z0, z0 + 0.82, P("wood_painted_navy"), col=F, bevel=0.015)
    box("hb_vanity_top", -4.38, -3.38, 2.19, 2.80, z0 + 0.82, z0 + 0.865, P("granite_light"), col=F, bevel=0.014)
    for j in range(2):
        xa = -4.26 + j * 0.42
        box("hb_vdoor_%d" % j, xa, xa + 0.38, 2.225, 2.245, z0 + 0.14, z0 + 0.76, P("wood_painted_navy"), col=F, bevel=0.012)
        cylinder("hb_vknob_%d" % j, xa + (0.07 if j % 2 == 0 else 0.31), 2.20, z0 + 0.58, z0 + 0.62, 0.018, P("brass"), col=F, segs=10)
    ellipsoid("hb_basin", -3.88, 2.50, z0 + 0.865, 0.20, 0.15, 0.055, P("porcelain"), col=F, segs=22, rings=10)
    cylinder("hb_basin_faucet", -3.88, 2.72, z0 + 0.865, z0 + 1.05, 0.02, P("chrome"), col=F, segs=12)
    box("hb_basin_spout", -3.898, -3.862, 2.52, 2.73, z0 + 1.02, z0 + 1.05, P("chrome"), col=F, bevel=0.01)
    K.mirror_box("hb_mirror", "X", 2.80, -1, -4.40, -3.36, z0 + 1.15, z0 + 2.08, "chrome")
    K.sconce("hb_sconce", "X", 2.80, -1, -3.88, z0 + 2.22)
    # towel bar above the tub end
    box("hb_towelbar", -5.30, -4.45, 2.74, 2.76, z0 + 1.52, z0 + 1.55, P("chrome"), col=F)
    box("hb_towel1", -5.22, -4.88, 2.70, 2.73, z0 + 1.05, z0 + 1.54, P("towel"), col=F, bevel=0.015)
    box("hb_towel2", -4.82, -4.52, 2.70, 2.73, z0 + 1.12, z0 + 1.54, P("curtain_blue"), col=F, bevel=0.015)
    K.rug("hb_mat", -4.0, -3.2, 1.35, 1.80, z0, "carpet_cream", 0.012)
    K.flush_light("hb_light", -4.1, 1.65, C.F2_CEIL)


# ------------------------------------------------------------------------------------------------
def bedroom2(mode):
    F = "Furniture"
    z0 = Z2
    K.set_z(Z2)
    K.rug("b2_rug", 4.55, 7.05, -4.15, -0.85, z0, "carpet_blue")
    K.bed("b2_bed", 7.62, -2.30, 270, 1.55, 2.0, "wood_oak", "bed_green", None, "linen_white", "pillow_red", h_head=1.18)
    K.table("b2_nightstand", 8.45, -1.15, 270, 0.50, 0.42, 0.62, "wood_oak", "wood_oak", inset=0.05, leg_size=0.05)
    K.table_lamp("b2_lamp", 8.45, -1.15, z0 + 0.62)
    box("b2_alarm", 8.30, 8.46, -1.28, -1.14, z0 + 0.62, z0 + 0.70, P("black_plastic"), col=F, bevel=0.02)
    # desk against the interior wall
    K.table("b2_desk", 4.05, 0.08, 0, 1.60, 0.62, 0.77, "wood_oak", "wood_oak", inset=0.06, leg_size=0.06)
    K.chair("b2_desk_chair", 4.05, -0.58, 0, "wood_oak", "sofa_navy", w=0.50, d=0.50, back_h=1.05)
    K.table_lamp("b2_desk_lamp", 4.62, 0.10, z0 + 0.77)
    box("b2_radio", 3.45, 3.85, -0.02, 0.22, z0 + 0.77, z0 + 0.95, P("black_plastic"), col=F, bevel=0.02)
    cylinder("b2_radio_dial", 3.65, -0.03, z0 + 0.83, z0 + 0.90, 0.05, P("steel_brushed"), col=F, segs=16)
    for i in range(3):
        box("b2_deskbook%d" % i, 4.85, 5.20, -0.05 + i * 0.002, 0.22 - i * 0.01, z0 + 0.77 + i * 0.04, z0 + 0.80 + i * 0.04,
            P(("book_red", "book_navy", "book_teal")[i]), col=F)
    # trophy shelf on the foyer-side wall
    box("b2_trophy_shelf", 2.78, 3.08, -3.55, -2.05, z0 + 1.45, z0 + 1.49, P("wood_oak"), col=F, bevel=0.01)
    for i, yy in enumerate((-3.38, -2.98, -2.58, -2.22)):
        cylinder("b2_trophy_base_%d" % i, 2.93, yy, z0 + 1.49, z0 + 1.56, 0.05, P("black_plastic"), col=F, segs=14)
        cylinder("b2_trophy_stem_%d" % i, 2.93, yy, z0 + 1.56, z0 + 1.74, 0.02, P("brass"), col=F, segs=12)
        ellipsoid("b2_trophy_cup_%d" % i, 2.93, yy, z0 + 1.78, 0.06, 0.06, 0.075, P("brass"), col=F, segs=14, rings=8)
    # posters
    K.painting("b2_poster1", "X", C.PY, -1, 6.45, 7.55, z0 + 1.25, z0 + 2.40, "toy_red", "black_plastic")
    K.painting("b2_poster2", "Y", C.PX, 1, -2.62, -1.52, z0 + 1.35, z0 + 2.35, "toy_blue", "black_plastic")
    K.painting("b2_poster3", "Y", C.IX1, -1, -3.15, -2.05, z0 + 1.30, z0 + 2.35, "toy_yellow", "black_plastic")
    # dresser under the front window
    box("b2_dresser", 2.95, 4.45, -4.74, -4.25, z0, z0 + 0.86, P("wood_oak"), col=F, bevel=0.02)
    box("b2_dresser_top", 2.92, 4.48, -4.77, -4.23, z0 + 0.86, z0 + 0.90, P("wood_oak"), col=F, bevel=0.012)
    for j in range(3):
        xx = 3.00 + j * 0.48
        box("b2_drawer_%d" % j, xx, xx + 0.44, -4.255, -4.235, z0 + 0.12, z0 + 0.76, P("wood_oak"), col=F, bevel=0.012)
        cylinder("b2_drawer_knob_%d" % j, xx + 0.22, -4.21, z0 + 0.42, z0 + 0.47, 0.02, P("brass"), col=F, segs=10)
    ellipsoid("b2_ball", 4.20, -4.48, z0 + 1.02, 0.12, 0.12, 0.12, P("toy_yellow"), col=F, segs=18, rings=10)
    box("b2_helmet", 3.15, 3.50, -4.62, -4.30, z0 + 0.90, z0 + 1.14, P("toy_red"), col=F, bevel=0.06)
    # sports bag + bat on the floor
    box("b2_duffel", 5.45, 6.15, -4.62, -4.22, z0, z0 + 0.36, P("toy_blue"), col=F, bevel=0.09)
    box("b2_bat", 6.45, 6.50, -4.68, -3.85, z0, z0 + 0.05, P("wood_oak"), col=F, bevel=0.02)
    # curtains
    K.curtains("b2_curt_f", "X", C.IY0, 1, 2.78, 3.98, z0 + 2.92, "curtain_red", z_bot=z0 + 0.06, panel=0.28)
    K.curtains("b2_curt_s", "Y", C.IX1, -1, -3.22, -1.58, z0 + 2.92, "curtain_red", z_bot=z0 + 0.06)
    K.flush_light("b2_light", 5.8, -2.2, C.F2_CEIL)


# ------------------------------------------------------------------------------------------------
def bedroom3(mode):
    F = "Furniture"
    z0 = Z2
    K.set_z(Z2)
    K.rug("b3_rug", 3.65, 6.55, 0.95, 2.66, z0, "carpet_cream")
    K.bed("b3_bed_a", 7.72, 1.02, 270, 1.02, 2.0, "wood_painted_cream", "bed_rose", None, "linen_white", "curtain_gold",
          h_head=1.12, n_pillows=1)
    K.bed("b3_bed_b", 7.72, 2.26, 270, 1.02, 2.0, "wood_painted_cream", "bed_blue", None, "linen_white", "pillow_red",
          h_head=1.12, n_pillows=1)
    K.table("b3_nightstand", 8.45, 1.64, 270, 0.48, 0.40, 0.60, "wood_painted_cream", "wood_painted_cream", inset=0.05,
            leg_size=0.05)
    K.table_lamp("b3_lamp", 8.45, 1.64, z0 + 0.60)
    # dresser + mirror on the left wall
    box("b3_dresser", 2.80, 3.32, 0.56, 1.40, z0, z0 + 0.92, P("wood_painted_cream"), col=F, bevel=0.025)
    box("b3_dresser_top", 2.80, 3.36, 0.53, 1.43, z0 + 0.92, z0 + 0.96, P("wood_painted_cream"), col=F, bevel=0.012)
    for j in range(2):
        yy = 0.63 + j * 0.39
        box("b3_drawer_%d" % j, 3.32, 3.34, yy, yy + 0.35, z0 + 0.12, z0 + 0.82, P("wood_painted_cream"), col=F, bevel=0.015)
        ellipsoid("b3_drawer_knob_%d" % j, 3.36, yy + 0.175, z0 + 0.47, 0.025, 0.03, 0.03, P("toy_rose" if "toy_rose" in M else "bed_rose"),
                  col=F, segs=10, rings=6)
    K.mirror_box("b3_mirror", "Y", 2.76, 1, 0.62, 1.38, z0 + 1.08, z0 + 2.05, "wood_painted_cream")
    # dollhouse
    box("b3_dollhouse", 3.78, 4.50, 0.62, 1.06, z0, z0 + 0.62, P("toy_wood"), col=F, bevel=0.015)
    box("b3_dollhouse_roof", 3.70, 4.58, 0.56, 1.12, z0 + 0.62, z0 + 0.80, P("bed_rose"), col=F, bevel=0.05, seg=3)
    for i, (xx, zz) in enumerate(((3.88, 0.22), (4.22, 0.22), (4.05, 0.42))):
        box("b3_dh_window_%d" % i, xx, xx + 0.14, 0.60, 0.635, z0 + zz, z0 + zz + 0.16, P("toy_blue"), col=F)
    box("b3_dh_door", 4.08, 4.22, 0.60, 0.635, z0, z0 + 0.22, P("book_red"), col=F)
    # little table and chairs with a teddy bear
    K.table("b3_table", 5.55, 1.30, 0, 0.72, 0.72, 0.54, "wood_painted_cream", "wood_painted_cream", inset=0.05, leg_size=0.05)
    K.chair("b3_chair1", 5.55, 0.84, 0, "wood_painted_cream", "bed_rose", w=0.40, d=0.40, seat_h=0.36, back_h=0.74)
    K.chair("b3_chair2", 5.55, 1.76, 180, "wood_painted_cream", "bed_rose", w=0.40, d=0.40, seat_h=0.36, back_h=0.74)
    ellipsoid("b3_tea1", 5.42, 1.25, z0 + 0.57, 0.06, 0.06, 0.05, P("china"), col=F, segs=14, rings=8)
    ellipsoid("b3_tea2", 5.68, 1.36, z0 + 0.57, 0.06, 0.06, 0.05, P("china"), col=F, segs=14, rings=8)
    ellipsoid("b3_teddy_body", 6.15, 2.28, z0 + 0.20, 0.15, 0.13, 0.18, P("cardboard"), col=F, segs=16, rings=9)
    ellipsoid("b3_teddy_head", 6.15, 2.28, z0 + 0.44, 0.11, 0.11, 0.10, P("cardboard"), col=F, segs=16, rings=9)
    for sx in (-0.09, 0.09):
        ellipsoid("b3_teddy_ear_%d" % int(sx * 100), 6.15 + sx, 2.27, z0 + 0.54, 0.04, 0.035, 0.04, P("cardboard"), col=F,
                  segs=10, rings=6)
    # curtains on the side window
    K.curtains("b3_curt_s", "Y", C.IX1, -1, 0.42, 2.08, z0 + 2.92, "curtain_blue", z_bot=z0 + 0.06, panel=0.30)
    K.painting("b3_art1", "X", 0.46, 1, 6.80, 8.10, z0 + 1.45, z0 + 2.20, "bed_rose")
    K.painting("b3_art2", "X", 2.80, -1, 6.80, 8.10, z0 + 1.45, z0 + 2.20, "book_gold")
    K.flush_light("b3_light", 5.8, 1.7, C.F2_CEIL)
