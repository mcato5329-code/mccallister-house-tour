"""Basement: furnace, water heater, laundry room, storage."""
import math
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid, torus
from .mats import M
from . import furn_kit as K
from .christmas import wreath, Bulbs, string_line, WARM

COL = "Furniture"
ZB = C.BASE_Z


def P(n):
    return M[n]


def basement(mode):
    F = "Furniture"
    z0 = ZB
    K.set_z(ZB)
    # ---------------- furnace (the old octopus) in the back-right corner ----------------
    cylinder("furnace_body", 6.45, 4.12, z0, z0 + 1.65, 0.48, P("furnace_metal"), col=F, segs=26)
    cylinder("furnace_top", 6.45, 4.12, z0 + 1.65, z0 + 1.95, 0.48, P("furnace_metal"), col=F, segs=26, r_top=0.22)
    box("furnace_door_frame", 5.94, 6.00, 3.85, 4.35, z0 + 0.82, z0 + 1.42, P("furnace_metal"), col=F, bevel=0.015)
    box("furnace_door", 5.93, 5.96, 3.89, 4.31, z0 + 0.86, z0 + 1.38, P("black_plastic"), col=F)
    box("furnace_flame", 5.915, 5.94, 3.95, 4.25, z0 + 0.94, z0 + 1.28, P("furnace_flame"), col=F)
    for i in range(4):
        box("furnace_door_bar_%d" % i, 5.90, 5.93, 3.91, 4.29, z0 + 0.90 + i * 0.115, z0 + 0.92 + i * 0.115, P("iron_black"), col=F)
    box("furnace_badge", 5.92, 5.94, 3.99, 4.21, z0 + 1.46, z0 + 1.54, P("brass"), col=F)
    # main duct + branch ducts to the ceiling
    cylinder("furnace_duct_main", 6.45, 4.12, z0 + 1.95, z0 + 2.72, 0.21, P("duct_metal"), col=F, segs=22)
    box("furnace_duct_1", 4.80, 6.46, 4.01, 4.23, z0 + 2.42, z0 + 2.70, P("duct_metal"), col=F, bevel=0.02)
    box("furnace_duct_2", 6.34, 6.56, 2.10, 4.12, z0 + 2.42, z0 + 2.70, P("duct_metal"), col=F, bevel=0.02)
    box("furnace_duct_3", 4.20, 4.42, 2.10, 2.32, z0 + 2.42, z0 + 2.70, P("duct_metal"), col=F, bevel=0.02)
    for i, xx in enumerate((5.30, 5.75, 6.20)):
        box("furnace_vent_%d" % i, xx - 0.14, xx + 0.14, 4.00, 4.04, z0 + 2.46, z0 + 2.66, P("iron_black"), col=F)
    # pipes
    for i, (xx, yy, r, mat) in enumerate(((6.12, 3.72, 0.030, "copper"), (6.78, 3.76, 0.026, "copper"), (6.86, 4.30, 0.035, "iron_black"))):
        cylinder("furnace_pipe_%d" % i, xx, yy, z0 + 1.95, z0 + 2.72, r, P(mat), col=F, segs=12)
    box("pipe_run_1", 2.0, 6.6, 1.00, 1.05, z0 + 2.52, z0 + 2.57, P("copper"), col=F)
    box("pipe_run_2", 2.0, 5.6, 1.12, 1.17, z0 + 2.44, z0 + 2.49, P("iron_black"), col=F)
    box("pipe_run_3", 2.0, 5.2, 0.82, 0.86, z0 + 2.60, z0 + 2.64, P("copper"), col=F)

    # ---------------- water heater ----------------
    cylinder("waterheater_body", 5.55, 4.42, z0, z0 + 1.56, 0.31, P("appliance_white"), col=F, segs=26)
    cylinder("waterheater_top", 5.55, 4.42, z0 + 1.56, z0 + 1.70, 0.31, P("steel_brushed"), col=F, segs=26, r_top=0.09)
    cylinder("waterheater_pipe", 5.55, 4.42, z0 + 1.70, z0 + 2.72, 0.028, P("copper"), col=F, segs=12)
    box("waterheater_label", 5.23, 5.25, 4.32, 4.52, z0 + 0.95, z0 + 1.25, P("toy_yellow"), col=F)
    box("waterheater_valve", 5.19, 5.25, 4.50, 4.56, z0 + 0.30, z0 + 0.38, P("toy_red"), col=F)

    # ---------------- washer + dryer ----------------
    for name, xx, cm in (("washer", 4.18, "appliance_white"), ("dryer", 3.30, "appliance_white")):
        box("bs_%s_body" % name, xx, xx + 0.78, 4.20, 4.79, z0, z0 + 0.98, P(cm), col=F, bevel=0.025)
        ellipsoid("bs_%s_door" % name, xx + 0.39, 4.19, z0 + 0.42, 0.25, 0.035, 0.25, P("black_glass"), col=F, segs=24, rings=10)
        torus("bs_%s_rim" % name, (xx + 0.39, 4.17, z0 + 0.42), 0.27, 0.028, P("chrome"), col=F, axis="Y", segs=28, rsegs=8)
        box("bs_%s_panel" % name, xx + 0.02, xx + 0.76, 4.185, 4.20, z0 + 0.80, z0 + 0.95, P("steel_brushed"), col=F, bevel=0.01)
        cylinder("bs_%s_dial" % name, xx + 0.62, 4.17, z0 + 0.84, z0 + 0.93, 0.045, P("black_plastic"), col=F, segs=14)
        box("bs_%s_handle" % name, xx + 0.10, xx + 0.68, 4.18, 4.20, z0 + 0.90, z0 + 0.93, P("chrome"), col=F, bevel=0.008)
    # laundry sink + shelf above the machines
    box("bs_sink", 2.42, 3.04, 4.18, 4.80, z0, z0 + 0.62, P("concrete"), col=F, bevel=0.03)
    box("bs_sink_basin", 2.48, 2.98, 4.24, 4.74, z0 + 0.50, z0 + 0.63, P("appliance_white"), col=F, bevel=0.04)
    cylinder("bs_sink_faucet", 2.73, 4.74, z0 + 0.63, z0 + 0.92, 0.022, P("chrome"), col=F, segs=12)
    box("bs_sink_spout", 2.71, 2.75, 4.50, 4.76, z0 + 0.88, z0 + 0.92, P("chrome"), col=F, bevel=0.012)
    box("bs_shelf", 2.40, 5.02, 4.46, 4.80, z0 + 1.48, z0 + 1.52, P("wood_oak"), col=F, bevel=0.01)
    for xx in (2.50, 4.90):
        box("bs_shelf_bracket_%d" % int(xx * 100), xx, xx + 0.05, 4.46, 4.80, z0 + 1.36, z0 + 1.48, P("wood_oak"), col=F)
    for i, (xx, cm, hh) in enumerate(((2.62, "cardboard", 0.34), (3.00, "toy_blue", 0.30), (3.38, "toy_yellow", 0.28),
                                      (3.80, "cardboard", 0.32), (4.24, "china", 0.26))):
        box("bs_detergent_%d" % i, xx, xx + 0.28, 4.50, 4.76, z0 + 1.52, z0 + 1.52 + hh, P(cm), col=F, bevel=0.02)
    for i, (xx, cm) in enumerate(((4.70, "toy_red"), (4.84, "toy_green"))):
        cylinder("bs_jar_%d" % i, xx, 4.62, z0 + 1.52, z0 + 1.74, 0.055, P(cm), col=F, segs=14)

    # ---------------- shelving on the left wall with paint cans and boxes ----------------
    for sx in (1.62, 2.00):
        for sy in (0.92, 2.92):
            box("bs_shelf_post_%d_%d" % (int(sx * 100), int(sy * 100)), sx - 0.025, sx + 0.025, sy - 0.025, sy + 0.025, z0, z0 + 2.25,
                P("wood_oak"), col=F)
    for i in range(4):
        zz = z0 + 0.12 + i * 0.58
        box("bs_shelf_board_%d" % i, 1.60, 2.02, 0.90, 2.94, zz, zz + 0.04, P("wood_oak"), col=F, bevel=0.008)
    cans = [(0, 1.08, "china"), (0, 1.34, "toy_red"), (0, 1.60, "toy_blue"), (1, 1.10, "toy_green"), (1, 1.38, "china"),
            (1, 1.64, "toy_yellow"), (2, 1.12, "toy_red"), (2, 1.40, "toy_blue"), (3, 1.15, "china")]
    for i, (lvl, yy, cm) in enumerate(cans):
        zz = z0 + 0.16 + lvl * 0.58
        cylinder("bs_paintcan_%d" % i, 1.81, yy, zz, zz + 0.19, 0.095, P(cm), col=F, segs=20)
        cylinder("bs_paintcan_lid_%d" % i, 1.81, yy, zz + 0.19, zz + 0.205, 0.10, P("steel_brushed"), col=F, segs=20)
    box("bs_box_a", 1.66, 1.98, 2.05, 2.60, z0 + 0.16, z0 + 0.42, P("cardboard"), col=F, bevel=0.015)
    box("bs_box_b", 1.66, 1.98, 2.00, 2.55, z0 + 0.74, z0 + 1.05, P("cardboard"), col=F, bevel=0.015)
    box("bs_box_c", 1.66, 1.98, 2.05, 2.70, z0 + 1.32, z0 + 1.62, P("cardboard"), col=F, bevel=0.015)

    # ---------------- clotheslines with hanging laundry ----------------
    for i, zz in enumerate((z0 + 1.56, z0 + 1.26)):
        box("clothesline_%d" % i, 2.25, 6.20, 3.14, 3.17, zz - 0.012, zz + 0.012, P("wood_oak"), col=F)
    for xx in (2.25, 6.20):
        box("clothesline_post_%d" % int(xx * 100), xx - 0.03, xx + 0.03, 3.12, 3.20, z0, z0 + 2.72, P("wood_oak"), col=F)
    line1 = [(2.50, "towel", 0.34, 0.58), (2.95, "toy_blue", 0.42, 0.72), (3.50, "towel", 0.30, 0.48), (3.95, "bed_rose", 0.40, 0.62),
             (4.50, "towel", 0.32, 0.56), (5.00, "toy_yellow", 0.26, 0.42), (5.40, "curtain_blue", 0.50, 0.80)]
    for i, (xx, cm, w, hh) in enumerate(line1):
        box("laundry_1_%d" % i, xx, xx + w, 3.135, 3.175, z0 + 1.56 - hh, z0 + 1.56, P(cm), col=F, bevel=0.015)
        box("laundry_1_peg_%d" % i, xx + w * 0.45, xx + w * 0.55, 3.12, 3.19, z0 + 1.525, z0 + 1.60, P("wood_oak"), col=F)
    line2 = [(3.20, "towel", 0.36, 0.50), (3.80, "towel", 0.34, 0.52), (4.45, "linen_white", 0.40, 0.66), (5.10, "towel", 0.30, 0.44)]
    for i, (xx, cm, w, hh) in enumerate(line2):
        box("laundry_2_%d" % i, xx, xx + w, 3.135, 3.175, z0 + 1.26 - hh, z0 + 1.26, P(cm), col=F, bevel=0.015)
        box("laundry_2_peg_%d" % i, xx + w * 0.45, xx + w * 0.55, 3.12, 3.19, z0 + 1.225, z0 + 1.30, P("wood_oak"), col=F)

    # ---------------- stored trunk + junk ----------------
    box("bs_trunk", 2.35, 3.40, 0.95, 1.50, z0, z0 + 0.50, P("wood_walnut"), col=F, bevel=0.03)
    box("bs_trunk_lid", 2.33, 3.42, 0.93, 1.52, z0 + 0.50, z0 + 0.57, P("wood_walnut"), col=F, bevel=0.03)
    for xx in (2.60, 3.15):
        box("bs_trunk_strap_%d" % int(xx * 100), xx - 0.035, xx + 0.035, 0.92, 1.53, z0 + 0.50, z0 + 0.585, P("brass"), col=F, bevel=0.008)
    box("bs_box_big", 4.20, 5.10, 0.95, 1.60, z0, z0 + 0.62, P("cardboard"), col=F, bevel=0.02)
    box("bs_box_small", 4.35, 4.90, 1.05, 1.50, z0 + 0.62, z0 + 0.95, P("cardboard"), col=F, bevel=0.02)
    # drain on the floor
    cylinder("bs_drain", 5.6, 1.9, z0, z0 + 0.008, 0.09, P("iron_black"), col=F, segs=18)
    # bare bulb fixtures
    K.pendant("bs_bulb_1", 5.2, 2.40, z0 + 2.72, drop=0.22, r_bot=0.07)
    K.pendant("bs_bulb_2", 3.1, 1.95, z0 + 2.72, drop=0.24, r_bot=0.07)
    K.pendant("bs_bulb_3", 5.2, 1.85, z0 + 2.72, drop=0.20, r_bot=0.07)
    # basement stair stringer rail (wooden banister on the open side of the basement stair)
    if mode == "christmas":
        wreath("bs_wreath", (7.80, 2.95, z0 + 1.45), R=0.24, r=0.085, axis="Y", lights=True)
        b = Bulbs()
        string_line(b, (2.30, 3.16, z0 + 2.68), (6.15, 3.16, z0 + 2.68), 0.22, WARM, size=0.045, sag=0.10)
        b.flush("bs_lights")
