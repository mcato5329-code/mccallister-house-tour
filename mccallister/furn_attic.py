"""Kevin's attic bedroom (third floor)."""
import math
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid
from .mats import M
from . import furn_kit as K
from .christmas import christmas_tree, wreath, Bulbs, string_line, string_poly, WARM

COL = "Furniture"
Z3 = C.ATTIC + 0.015


def P(n):
    return M[n]


def attic(mode):
    F = "Furniture"
    z0 = Z3
    K.set_z(Z3)
    # rug
    K.rug("attic_rug", -3.05, -0.15, -1.95, 0.15, z0, "carpet_red")
    # Kevin's bed under the left dormer window
    K.bed("kevin_bed", -2.0, -3.30, 0, 1.10, 2.0, "wood_oak", "quilt_patch", None, "linen_white", "bed_green", h_head=1.15,
          n_pillows=1)
    # crate nightstand with an alarm clock
    box("kevin_crate", -0.95, -0.55, -4.35, -3.85, z0, z0 + 0.45, P("wood_oak"), col=F, bevel=0.02)
    cylinder("kevin_clock", -0.75, -4.08, z0 + 0.45, z0 + 0.57, 0.07, P("brass"), col=F, segs=20)
    cylinder("kevin_clock_face", -0.75, -4.05, z0 + 0.47, z0 + 0.565, 0.055, P("china"), col=F, segs=20)
    # toy chest
    box("kevin_toychest", -5.20, -4.20, -3.95, -3.35, z0, z0 + 0.48, P("wood_walnut"), col=F, bevel=0.02)
    box("kevin_toychest_lid", -5.24, -4.16, -3.99, -3.31, z0 + 0.48, z0 + 0.54, P("wood_walnut"), col=F, bevel=0.02)
    box("kevin_toy1", -5.05, -4.80, -3.80, -3.55, z0 + 0.54, z0 + 0.72, P("toy_red"), col=F, bevel=0.015)
    box("kevin_toy2", -4.72, -4.50, -3.75, -3.55, z0 + 0.54, z0 + 0.70, P("toy_blue"), col=F, bevel=0.015)
    ellipsoid("kevin_toyball", -4.38, -3.95, z0 + 0.65, 0.10, 0.10, 0.10, P("toy_yellow"), col=F, segs=16, rings=9)
    # old steamer trunk under the left slope
    box("kevin_trunk", -5.50, -4.40, 1.15, 1.78, z0, z0 + 0.50, P("wood_walnut"), col=F, bevel=0.03)
    box("kevin_trunk_lid", -5.52, -4.38, 1.13, 1.80, z0 + 0.50, z0 + 0.57, P("wood_walnut"), col=F, bevel=0.03)
    for i, xx in enumerate((-5.22, -4.68)):
        box("kevin_trunk_strap_%d" % i, xx - 0.035, xx + 0.035, 1.12, 1.81, z0 + 0.50, z0 + 0.585, P("brass"), col=F, bevel=0.008)
    # dresser against the right knee wall
    box("kevin_dresser", 5.56, 6.05, -0.60, 0.95, z0, z0 + 0.92, P("wood_oak"), col=F, bevel=0.02)
    box("kevin_dresser_top", 5.52, 6.05, -0.64, 0.99, z0 + 0.92, z0 + 0.96, P("wood_oak"), col=F, bevel=0.012)
    for j in range(3):
        yy = -0.52 + j * 0.50
        box("kevin_drawer_%d" % j, 5.545, 5.565, yy, yy + 0.46, z0 + 0.12, z0 + 0.82, P("wood_oak"), col=F, bevel=0.012)
        cylinder("kevin_knob_%d" % j, 5.52, yy + 0.23, z0 + 0.47, z0 + 0.52, 0.022, P("brass"), col=F, segs=10)
    K.table_lamp("kevin_dresser_lamp", 5.80, 0.55, z0 + 0.96)
    box("kevin_radio", 5.64, 5.98, -0.35, 0.02, z0 + 0.96, z0 + 1.14, P("black_plastic"), col=F, bevel=0.02)
    cylinder("kevin_radio_dial", 5.62, -0.16, z0 + 1.00, z0 + 1.10, 0.055, P("steel_brushed"), col=F, segs=16)
    # small table + chair near the right dormer window
    K.table("kevin_table", 2.0, -2.65, 0, 0.92, 0.60, 0.72, "wood_oak", "wood_oak", inset=0.05, leg_size=0.055)
    K.chair("kevin_chair", 2.0, -3.22, 0, "wood_oak", "sofa_burgundy", w=0.46, d=0.46, seat_h=0.45, back_h=0.98)
    box("kevin_table_book", 1.68, 2.02, -2.80, -2.50, z0 + 0.72, z0 + 0.76, P("book_red"), col=F, bevel=0.01)
    box("kevin_car1", 2.14, 2.36, -2.72, -2.56, z0 + 0.72, z0 + 0.79, P("toy_green"), col=F, bevel=0.015)
    box("kevin_car2", 2.22, 2.40, -2.58, -2.44, z0 + 0.72, z0 + 0.78, P("toy_red"), col=F, bevel=0.015)
    # toy blocks + teddy on the rug
    for i, (xx, yy, zz, cm, s) in enumerate(((-1.9, -0.9, 0.0, "toy_red", 0.11), (-1.74, -0.86, 0.0, "toy_blue", 0.10),
                                             (-1.83, -0.9, 0.11, "toy_yellow", 0.10), (-1.4, -0.55, 0.0, "toy_green", 0.11))):
        box("kevin_block_%d" % i, xx - s / 2, xx + s / 2, yy - s / 2, yy + s / 2, z0 + 0.014 + zz, z0 + 0.014 + zz + s,
            P(cm), col=F, bevel=0.012)
    ellipsoid("kevin_teddy_body", -0.8, -0.5, z0 + 0.18, 0.15, 0.13, 0.17, P("cardboard"), col=F, segs=16, rings=9)
    ellipsoid("kevin_teddy_head", -0.8, -0.5, z0 + 0.41, 0.11, 0.11, 0.10, P("cardboard"), col=F, segs=16, rings=9)
    for sx in (-0.09, 0.09):
        ellipsoid("kevin_teddy_ear_%d" % int(sx * 100), -0.8 + sx, -0.51, z0 + 0.51, 0.04, 0.035, 0.04, P("cardboard"), col=F,
                  segs=10, rings=6)
    # sled leaning on the left knee wall
    box("kevin_sled", -6.06, -5.96, -0.55, 0.45, z0, z0 + 1.05, P("toy_red"), col=F, bevel=0.03)
    for i, yy in enumerate((-0.5, 0.4)):
        box("kevin_sled_rail_%d" % i, -6.03, -5.99, yy, yy + 0.05, z0, z0 + 1.08, P("brass"), col=F)
    # stored boxes in the back corner
    box("kevin_box1", -5.75, -5.15, 3.25, 3.85, z0, z0 + 0.58, P("cardboard"), col=F, bevel=0.015)
    box("kevin_box2", -5.65, -5.15, 3.30, 3.80, z0 + 0.58, z0 + 1.02, P("cardboard"), col=F, bevel=0.015)
    box("kevin_box3", -5.10, -4.55, 3.45, 3.95, z0, z0 + 0.46, P("cardboard"), col=F, bevel=0.015)
    # Christmas decoration OR an extra toy corner
    if mode == "christmas":
        christmas_tree("kevin_tree", 0.55, 1.85, z0, h=2.05, radius=0.74, lights=True, star=True, skirt=True, presents=True,
                       seed=9)
        wreath("kevin_wreath", (2.6, 4.50, z0 + 1.55), R=0.26, r=0.09, axis="Y", lights=True)
        b = Bulbs()
        # fairy lights along the left rafters and the collar beam
        string_poly(b, [(-6.0, -3.6, 8.22), (-3.05, -3.6, 10.86)], 0.20, WARM, size=0.045)
        string_poly(b, [(-6.0, -1.2, 8.22), (-3.05, -1.2, 10.86)], 0.20, WARM, size=0.045, offset=2)
        string_poly(b, [(-6.0, 1.2, 8.22), (-3.05, 1.2, 10.86)], 0.20, WARM, size=0.045, offset=4)
        string_poly(b, [(-6.0, 3.6, 8.22), (-3.05, 3.6, 10.86)], 0.20, WARM, size=0.045, offset=1)
        string_line(b, (-2.9, -4.4, 10.72), (4.3, -4.4, 10.72), 0.22, WARM, size=0.045, offset=3)
        string_line(b, (-2.9, -4.4, 10.72), (-2.9, 4.4, 10.72), 0.22, ["bulb_gold", "bulb_warm"], size=0.045, offset=1)
        b.flush("attic_lights")
    else:
        box("kevin_rocking_horse", 0.25, 0.95, 1.60, 1.86, z0 + 0.30, z0 + 0.62, P("toy_wood"), col=F, bevel=0.08, seg=3)
        box("kevin_horse_head", 0.05, 0.28, 1.62, 1.84, z0 + 0.52, z0 + 0.86, P("toy_wood"), col=F, bevel=0.06, seg=3)
        for i, yy in enumerate((1.56, 1.88)):
            box("kevin_horse_rocker_%d" % i, 0.15, 1.05, yy, yy + 0.05, z0, z0 + 0.08, P("toy_red"), col=F, bevel=0.02)
    # little curtains on the two dormer windows
    K.curtains("kevin_curt_w", "X", C.ATT_Y0, 1, -2.82, -1.58, 9.66, "curtain_green", z_bot=8.38, panel=0.14)
    K.curtains("kevin_curt_e", "X", C.ATT_Y0, 1, 1.58, 2.82, 9.66, "curtain_green", z_bot=8.38, panel=0.14)
    # hanging bulb under the ridge
    K.pendant("attic_bulb", 0.5, 0.6, 10.6, drop=0.36, r_bot=0.16)
    # a few framed pictures pinned on the front wall between the windows
    K.painting("kevin_art1", "X", C.ATT_Y0, 1, -0.75, -0.05, z0 + 1.35, z0 + 2.05, "toy_blue", "wood_oak")
    K.painting("kevin_art2", "X", C.ATT_Y0, 1, 0.05, 0.75, z0 + 1.45, z0 + 2.0, "toy_red", "wood_oak")
