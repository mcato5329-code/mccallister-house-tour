"""Ground floor: kitchen, den/library, powder room."""
import math
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid, torus
from .mats import M
from . import furn_kit as K

COL = "Furniture"


def P(n):
    return M[n]


# ------------------------------------------------------------------------------------------------
def kitchen(mode):
    F = "Furniture"
    K.set_z(0.0)
    x0, x1, y0, y1 = 2.76, 7.82, 0.46, 4.80
    # ---------------- back wall run (under the two windows) ----------------
    box("k_back_base", 2.95, 7.00, 4.20, 4.79, 0.0, 0.88, P("wood_painted_cream"), col=F, bevel=0.012)
    box("k_back_kick", 2.95, 7.00, 4.32, 4.79, 0.0, 0.10, P("black_plastic"), col=F)
    box("k_back_top", 2.93, 7.02, 4.15, 4.80, 0.88, 0.925, P("granite"), col=F, bevel=0.012)
    for j in range(6):
        xa = 3.0 + j * 0.665
        box("k_back_door_%d" % j, xa, xa + 0.62, 4.185, 4.205, 0.13, 0.83, P("wood_painted_cream"), col=F, bevel=0.012)
        cylinder("k_back_knob_%d" % j, xa + (0.08 if j % 2 == 0 else 0.54), 4.165, 0.62, 0.66, 0.018, P("brass"), col=F, segs=10)
    # sink + faucet under the first back window
    box("k_sink_basin", 4.05, 4.85, 4.25, 4.70, 0.926, 0.932, P("steel_brushed"), col=F, bevel=0.02)
    box("k_sink_rim", 4.02, 4.88, 4.22, 4.73, 0.926, 0.94, P("steel_brushed"), col=F, bevel=0.012)
    cylinder("k_faucet", 4.45, 4.76, 0.94, 1.22, 0.022, P("chrome"), col=F, segs=12)
    box("k_faucet_spout", 4.43, 4.47, 4.55, 4.77, 1.19, 1.23, P("chrome"), col=F, bevel=0.012)
    cylinder("k_faucet_spout_down", 4.45, 4.57, 1.13, 1.20, 0.02, P("chrome"), col=F, segs=10)
    # backsplash
    box("k_backsplash", 5.25, 7.00, 4.775, 4.80, 0.925, 1.42, P("subway_tile"), col=F)
    box("k_backsplash2", 2.93, 3.58, 4.775, 4.80, 0.925, 1.42, P("subway_tile"), col=F)
    # ---------------- right wall run (base cabinets + range + hood + fridge) ----------------
    box("k_right_base", 7.22, 7.81, 1.35, 4.10, 0.0, 0.88, P("wood_painted_cream"), col=F, bevel=0.012)
    box("k_right_kick", 7.45, 7.81, 1.35, 4.10, 0.0, 0.10, P("black_plastic"), col=F)
    box("k_right_top", 7.16, 7.82, 1.32, 4.12, 0.88, 0.925, P("granite"), col=F, bevel=0.012)
    for j in range(4):
        ya = 1.40 + j * 0.675
        box("k_right_door_%d" % j, 7.195, 7.215, ya, ya + 0.63, 0.13, 0.83, P("wood_painted_cream"), col=F, bevel=0.012)
        cylinder("k_right_knob_%d" % j, 7.17, ya + (0.08 if j % 2 == 0 else 0.55), 0.62, 0.66, 0.018, P("brass"), col=F, segs=10)
    # range (stove/oven)
    box("k_range_body", 7.20, 7.80, 2.30, 3.06, 0.02, 0.90, P("range_black"), col=F, bevel=0.015)
    box("k_range_oven", 7.185, 7.21, 2.36, 3.00, 0.18, 0.68, P("black_glass"), col=F, bevel=0.02)
    box("k_range_handle", 7.12, 7.19, 2.38, 2.98, 0.70, 0.74, P("chrome"), col=F, bevel=0.012)
    for i, yy in enumerate((2.45, 2.68, 2.91)):
        for j, xx in enumerate((7.36, 7.62)):
            cylinder("k_burner_%d_%d" % (i, j), xx, yy, 0.90, 0.915, 0.085, P("black_plastic"), col=F, segs=18)
    # pot on the range
    cylinder("k_pot", 7.62, 2.68, 0.915, 1.03, 0.12, P("steel_brushed"), col=F, segs=20)
    cylinder("k_pot_lid", 7.62, 2.68, 1.03, 1.05, 0.125, P("steel_brushed"), col=F, segs=20, r_top=0.03)
    box("k_pot_handle", 7.34, 7.40, 2.65, 2.71, 0.96, 0.975, P("black_plastic"), col=F)
    # range hood
    box("k_hood", 7.20, 7.80, 2.26, 3.10, 1.78, 2.02, P("steel_brushed"), col=F, bevel=0.012)
    box("k_hood_stack", 7.36, 7.80, 2.46, 2.90, 2.02, 3.30, P("steel_brushed"), col=F)
    # upper cabinets either side of the hood
    for tag, ya, yb in (("a", 1.38, 2.20), ("b", 3.16, 4.08)):
        box("k_upper_%s" % tag, 7.46, 7.81, ya, yb, 1.48, 2.38, P("wood_painted_cream"), col=F, bevel=0.012)
        box("k_upper_panel_%s" % tag, 7.445, 7.46, ya + 0.06, yb - 0.06, 1.55, 2.31, P("wood_painted_sage"), col=F, bevel=0.02)
        cylinder("k_upper_knob_%s" % tag, 7.43, (yb - 0.1 if tag == "a" else ya + 0.1), 1.56, 1.60, 0.018, P("brass"), col=F, segs=10)
    # fridge in the back-right corner
    box("k_fridge", 7.02, 7.80, 4.14, 4.79, 0.0, 1.92, P("steel_brushed"), col=F, bevel=0.025)
    box("k_fridge_door", 7.00, 7.03, 4.17, 4.76, 0.86, 1.88, P("steel_brushed"), col=F, bevel=0.02)
    box("k_fridge_freezer", 7.00, 7.03, 4.17, 4.76, 0.10, 0.80, P("steel_brushed"), col=F, bevel=0.02)
    box("k_fridge_handle1", 6.95, 7.0, 4.22, 4.26, 0.95, 1.42, P("chrome"), col=F, bevel=0.012)
    box("k_fridge_handle2", 6.95, 7.0, 4.22, 4.26, 0.45, 0.76, P("chrome"), col=F, bevel=0.012)
    # wall shelf with jars on the right wall
    box("k_jar_shelf", 7.58, 7.81, 0.62, 1.28, 1.92, 1.96, P("wood_oak"), col=F)
    for i, (yy, cm) in enumerate(((0.72, "toy_red"), (0.88, "toy_yellow"), (1.04, "toy_green"), (1.18, "china"))):
        cylinder("k_jar_%d" % i, 7.70, yy, 1.96, 1.96 + 0.16 + 0.02 * i, 0.05, P(cm), col=F, segs=14)
    # ---------------- island + stools ----------------
    box("k_island_body", 4.52, 6.48, 2.14, 3.06, 0.0, 0.88, P("wood_painted_sage"), col=F, bevel=0.012)
    box("k_island_kick", 4.62, 6.38, 2.24, 2.96, 0.0, 0.10, P("black_plastic"), col=F)
    box("k_island_top", 4.44, 6.56, 2.02, 3.10, 0.88, 0.93, P("granite"), col=F, bevel=0.014)
    for j in range(3):
        xa = 4.60 + j * 0.63
        box("k_island_panel_%d" % j, xa, xa + 0.58, 3.055, 3.075, 0.14, 0.82, P("wood_painted_sage"), col=F, bevel=0.015)
        cylinder("k_island_knob_%d" % j, xa + 0.29, 3.09, 0.62, 0.66, 0.018, P("brass"), col=F, segs=10)
    for i, xx in enumerate((4.9, 5.5, 6.1)):
        K.stool("k_stool_%d" % i, xx, 1.82, "wood_oak", "wood_walnut")
    # island decor: fruit bowl, cutting board, stand mixer
    ellipsoid("k_bowl", 5.25, 2.55, 0.99, 0.19, 0.19, 0.075, P("pot_white"), col=F, segs=22, rings=10)
    for i, (dx, dy, cm) in enumerate(((0.06, 0.04, "toy_yellow"), (-0.07, 0.03, "toy_red"), (0.0, -0.07, "toy_green"),
                                      (-0.03, 0.09, "toy_yellow"), (0.08, -0.06, "toy_red"))):
        ellipsoid("k_fruit_%d" % i, 5.25 + dx, 2.55 + dy, 1.06, 0.045, 0.045, 0.045, P(cm), col=F, segs=10, rings=6)
    box("k_board", 5.70, 6.15, 2.35, 2.75, 0.93, 0.955, P("wood_oak"), col=F, bevel=0.012)
    box("k_board_bread", 5.82, 6.02, 2.46, 2.62, 0.955, 1.03, P("toy_wood"), col=F, bevel=0.035)
    # mixer
    box("k_mixer_base", 4.72, 4.94, 2.72, 2.92, 0.93, 0.96, P("black_plastic"), col=F, bevel=0.015)
    box("k_mixer_arm", 4.70, 4.82, 2.74, 2.90, 1.10, 1.28, P("toy_red"), col=F, bevel=0.04)
    box("k_mixer_head", 4.70, 4.98, 2.72, 2.92, 1.22, 1.34, P("toy_red"), col=F, bevel=0.05)
    cylinder("k_mixer_bowl", 4.84, 2.82, 0.96, 1.10, 0.085, P("steel_brushed"), col=F, segs=20, r_top=0.11)
    # pendants over the island
    for i, xx in enumerate((4.9, 5.5, 6.1)):
        K.pendant("k_pendant_%d" % i, xx, 2.56, 3.30, r_bot=0.21, drop=1.0)
    # ---------------- breakfast nook (round table by the left wall) ----------------
    K.round_table("k_nook_table", 3.55, 3.65, 0.52, 0.76, "wood_painted_cream", "wood_painted_cream")
    cylinder("k_nook_vase", 3.55, 3.65, 0.76, 0.94, 0.06, P("pot_white"), col=F, segs=18, r_top=0.035)
    K.plant("k_nook_plant", 3.55, 3.65, 0.92, h=0.42, pot="pot_white", leaf="plant_green", seed=31, pot_r=0.02)
    K.chair("k_nook_ch1", 3.55, 2.96, 0, "wood_painted_sage", "pillow_cream", w=0.44)
    K.chair("k_nook_ch2", 4.22, 3.65, 270, "wood_painted_sage", "pillow_cream", w=0.44)
    K.chair("k_nook_ch3", 3.55, 4.34, 180, "wood_painted_sage", "pillow_cream", w=0.44) if False else None
    # runner in front of the sink
    K.rug("k_runner", 4.30, 6.20, 3.46, 3.94, 0.032, "runner_red", 0.012)
    # dish towel on the range handle
    box("k_towel", 7.09, 7.12, 2.52, 2.72, 0.44, 0.72, P("towel"), col=F, bevel=0.01)
    # wall detail: clock and picture
    cylinder("k_clock", 7.60, 0.95, 2.42, 2.46, 0.17, P("brass"), col=F, segs=24) if False else None
    # stair rail at the top of the basement stairs (right end of the right wall)
    for xx in (7.86,):
        pass
    box("k_stair_newel", 7.80, 7.94, 1.08, 1.22, 0.0, 1.02, P("wood_walnut"), col=F, bevel=0.02)
    box("k_stair_rail", 7.84, 7.90, 1.15, 4.60, 0.86, 0.92, P("wood_walnut"), col=F)


# ------------------------------------------------------------------------------------------------
def den(mode):
    F = "Furniture"
    K.set_z(0.0)
    x0, x1, y0, y1 = -8.80, -2.76, 0.46, 3.40
    # built-in bookshelves along the left wall (and into the alcove)
    K.bookshelf("den_shelf_a", "Y", -8.80, 1, 0.62, 3.05, 0.02, 2.62, depth=0.36, n_shelves=5, seed=41, fill=0.9)
    K.bookshelf("den_shelf_b", "Y", -8.80, 1, 3.72, 4.66, 0.02, 2.62, depth=0.36, n_shelves=5, seed=53, fill=0.85)
    K.rug("den_rug", -7.9, -4.0, 1.1, 3.25, 0.02, "carpet_red")
    # leather sofa under the window wall
    K.sofa("den_sofa", -6.6, 0.98, 0, 2.20, 0.95, "leather_brown", pillow_mats=("pillow_cream", "pillow_red"), seats=2)
    # desk against the interior wall with chair and lamp
    K.table("den_desk", -6.55, 3.02, 0, 1.55, 0.68, 0.77, "wood_walnut", "wood_walnut", inset=0.06, leg_size=0.06)
    K.chair("den_desk_chair", -6.55, 2.42, 0, "wood_walnut", "leather_brown", w=0.52, d=0.52, back_h=1.08)
    K.table_lamp("den_desk_lamp", -7.15, 3.10, 0.77)
    box("den_desk_blotter", -6.95, -6.15, 2.86, 3.18, 0.772, 0.778, P("sofa_forest"), col=F)
    box("den_desk_paper", -6.75, -6.45, 2.92, 3.12, 0.778, 0.784, P("paper"), col=F)
    for i in range(3):
        box("den_desk_book%d" % i, -6.25, -6.10, 2.88 + i * 0.002, 3.14 - i * 0.01, 0.77 + i * 0.035, 0.80 + i * 0.035,
            P(("book_red", "book_navy", "book_gold")[i]), col=F)
    # armchair facing the TV + side table
    K.armchair("den_armchair", -4.85, 2.15, 90, "leather_brown", pillow=True, pillow_mat="pillow_cream")
    K.round_table("den_sidetable", -4.85, 1.42, 0.25, 0.58, "wood_walnut", "wood_walnut")
    K.table_lamp("den_sidelamp", -4.85, 1.42, 0.58)
    # 1990 CRT television on a walnut cabinet against the right wall
    box("den_tv_cabinet", -3.12, -2.78, 2.36, 3.36, 0.02, 0.56, P("wood_walnut"), col=F, bevel=0.02)
    box("den_tv", -3.10, -2.86, 2.56, 3.16, 0.56, 1.14, P("black_plastic"), col=F, bevel=0.03)
    box("den_tv_screen", -3.115, -3.10, 2.63, 3.09, 0.64, 1.06, P("tv_screen"), col=F, bevel=0.03)
    box("den_tv_speaker", -3.115, -3.105, 2.66, 3.06, 0.58, 0.62, P("steel_brushed"), col=F)
    box("den_vcr", -3.10, -2.84, 2.64, 3.08, 0.565, 0.64, P("black_plastic"), col=F, bevel=0.01)
    # floor lamp + plant in the alcove
    K.floor_lamp("den_floorlamp", -8.25, 0.92)
    K.plant("den_plant", -8.15, 4.42, 0.02, h=1.5, pot="terracotta", leaf="plant_green", seed=17)
    # curtains on the side window
    K.curtains("den_curt", "Y", x0, 1, 0.95, 2.85, 3.0, "curtain_green")
    K.painting("den_art1", "X", 3.48, -1, -4.28, -3.40, 1.55, 2.35, "book_gold")
    K.painting("den_art2", "X", 0.46, 1, -4.2, -3.2, 1.6, 2.35, "book_navy") if False else None
    # magazines + decanter on the side table
    box("den_magazine", -4.98, -4.72, 1.34, 1.52, 0.58, 0.60, P("book_gold"), col=F)


# ------------------------------------------------------------------------------------------------
def powder_room(mode):
    F = "Furniture"
    K.set_z(0.0)
    x0, x1, y0, y1 = -4.20, -2.76, 3.56, 4.80
    # toilet against the back wall
    box("pw_tank", -4.05, -3.55, 4.56, 4.78, 0.42, 0.80, P("porcelain"), col=F, bevel=0.04)
    ellipsoid("pw_bowl", -3.80, 4.28, 0.24, 0.21, 0.27, 0.22, P("porcelain"), col=F, segs=22, rings=12)
    cylinder("pw_bowl_base", -3.80, 4.33, 0.0, 0.22, 0.14, P("porcelain"), col=F, segs=20, r_top=0.19)
    box("pw_seat", -4.02, -3.58, 4.06, 4.56, 0.44, 0.48, P("linen_white"), col=F, bevel=0.04)
    box("pw_flush", -3.85, -3.75, 4.545, 4.56, 0.70, 0.74, P("chrome"), col=F)
    # pedestal sink on the back wall
    cylinder("pw_pedestal", -3.15, 4.58, 0.0, 0.68, 0.075, P("porcelain"), col=F, segs=18, r_top=0.09)
    ellipsoid("pw_basin", -3.15, 4.56, 0.74, 0.25, 0.20, 0.10, P("porcelain"), col=F, segs=22, rings=12)
    cylinder("pw_faucet", -3.15, 4.72, 0.82, 0.98, 0.018, P("chrome"), col=F, segs=10)
    box("pw_faucet_spout", -3.17, -3.13, 4.60, 4.73, 0.96, 0.99, P("chrome"), col=F, bevel=0.01)
    K.mirror_box("pw_mirror", "X", 4.80, -1, -3.45, -2.88, 1.18, 2.02, "chrome")
    K.sconce("pw_sconce", "X", 4.80, -1, -3.72, 1.95)
    cylinder("pw_tp", -3.78, 4.50, 0.60, 0.72, 0.055, P("towel"), col=F, segs=14)
    box("pw_tp_holder", -3.70, -3.69, 4.46, 4.50, 0.64, 0.68, P("chrome"), col=F)
    K.rug("pw_mat", -3.85, -3.05, 3.95, 4.25, 33 * 0.0 + 0.033, "carpet_blue", 0.012)
