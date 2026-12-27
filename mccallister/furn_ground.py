"""Ground floor furnishing: foyer, living room, dining room, kitchen, den, powder room, rear hall."""
import math
from . import config as C
from .kit import box, mbox, cylinder, ellipsoid, torus, poly, extrude_poly
from .mats import M
from . import furn_kit as K
from .christmas import christmas_tree, wreath, garland_along_rail, Bulbs, string_line, WARM

COL = "Furniture"
WALL_L, WALL_R = -2.60, 2.60   # foyer interior faces


def P(n):
    return M[n]


# ------------------------------------------------------------------------------------------------
def foyer(mode):
    F = "Furniture"
    K.set_z(0.0)
    # round rug
    K.round_rug("foyer_rug", 0.0, -3.25, 1.28, 0.032, "carpet_red")
    # console table on the left wall
    fr = K.table("foyer_console", -2.40, -1.15, 270, 1.25, 0.36, 0.84, "wood_walnut", "wood_walnut", inset=0.05, leg_size=0.05)
    ellipsoid("foyer_vase", -2.42, -1.55, 1.02, 0.10, 0.10, 0.17, P("china"), col=F, segs=20, rings=10)
    K.plant("foyer_flowers", -2.42, -1.55, 1.10, h=0.42, pot="pot_white", seed=3, pot_r=0.02)
    K.table_lamp("foyer_console_lamp", -2.40, -0.78, 0.84)
    K.mirror_box("foyer_mirror", "Y", -2.60, 1, -1.80, -0.55, 1.22, 2.55)
    K.sconce("foyer_sc1", "Y", -2.60, 1, 0.35, 2.05)
    K.sconce("foyer_sc2", "Y", 2.60, -1, 0.80, 2.05)
    # chandelier
    K.chandelier("foyer_chandelier", 0.0, -2.85, 3.30, 2.55, r=0.56, tiers=2, n_bulbs=10)
    # grandfather clock on the right wall
    box("clock_body", 2.22, 2.58, 0.09, 0.57, 0.0, 2.15, P("wood_walnut"), col=F, bevel=0.02)
    box("clock_hood", 2.16, 2.58, 0.04, 0.62, 2.15, 2.42, P("wood_walnut"), col=F, bevel=0.025)
    box("clock_base", 2.18, 2.58, 0.05, 0.61, 0.0, 0.32, P("wood_walnut"), col=F, bevel=0.02)
    cylinder("clock_dial", 2.20, 0.33, 2.54, 2.57, 0.15, P("china"), col=F, segs=24)
    cylinder("clock_dial_ring", 2.19, 0.33, 2.50, 2.56, 0.165, P("brass"), col=F, segs=24)
    box("clock_door", 2.20, 2.23, 0.22, 0.44, 0.42, 1.40, P("glass"), col=F)
    box("clock_weight1", 2.27, 2.31, 0.26, 0.30, 0.62, 0.92, P("brass"), col=F)
    box("clock_weight2", 2.27, 2.31, 0.36, 0.40, 0.55, 0.88, P("brass"), col=F)
    # potted palm by the stairs' left side and rear hall
    K.plant("foyer_palm", -2.22, 0.55, 0.03, h=1.70, pot="pot_white", leaf="plant_green", seed=5)
    # second palm on the front right corner
    K.plant("foyer_palm2", 2.26, 2.35, 0.03, h=1.45, pot="terracotta", leaf="plant_green", seed=9)
    # curtains on the two tall foyer windows
    K.curtains("foyer_curt_w", "X", C.IY0, 1, -2.72, -0.98, 3.05, "curtain_gold")
    K.curtains("foyer_curt_e", "X", C.IY0, 1, 0.98, 2.72, 3.05, "curtain_gold")
    # paintings
    K.painting("foyer_art1", "Y", 2.60, -1, 3.04, 3.66, 1.45, 2.45, "book_teal")
    K.painting("foyer_art2", "Y", 2.60, -1, -1.78, -0.96, 1.55, 2.35, "book_gold")
    K.painting("foyer_art3", "Y", -2.60, 1, 0.62, 1.10, 1.5, 2.3, "book_red")
    # rear hall bench + coat hooks
    box("rear_bench_seat", 2.02, 2.56, 3.70, 4.66, 0.40, 0.47, P("wood_walnut"), col=F, bevel=0.02)
    box("rear_bench_base", 2.08, 2.56, 3.76, 4.60, 0.0, 0.40, P("wood_walnut"), col=F)
    for i, yy in enumerate((3.82, 4.08, 4.34, 4.60)):
        box("coat_hook_%d" % i, 2.52, 2.60, yy - 0.03, yy + 0.03, 1.70, 1.80, P("brass"), col=F)
    for i, (yy, cm) in enumerate(((3.82, "sofa_navy"), (4.20, "sofa_forest"), (4.48, "sofa_burgundy"))):
        box("coat_%d" % i, 2.40, 2.56, yy - 0.17, yy + 0.17, 0.86, 1.72, P(cm), col=F, bevel=0.05)
    # door wreaths (Christmas) on the inside and outside of the front door
    if mode == "christmas":
        # big wreath on the arched portico pediment + one on the inside of the open right door leaf
        wreath("wreath_front_out", (0.0, -7.36, 4.42), R=0.36, r=0.11, axis="Y", lights=True)
        wreath("wreath_door_in", (0.90, -4.76, 1.92), R=0.28, r=0.09, axis="X", lights=True)
        wreath("wreath_back_out", (0.0, C.WY1 + 0.13, 1.75), R=0.30, r=0.10, axis="Y", lights=True)
        # poinsettia on the console
        for i in range(6):
            a = 2 * math.pi * i / 6
            ellipsoid("poinsettia_%d" % i, -2.42 + 0.13 * math.cos(a), -1.55 + 0.13 * math.sin(a), 1.42, 0.11, 0.07, 0.03,
                      P("toy_red"), col=F, segs=10, rings=6)
        # garland swag around the inside of the front door
        from .christmas import Bulbs as _B
        b = _B()
        string_line(b, (-0.95, C.IY0 + 0.06, 2.95), (-0.2, C.IY0 + 0.08, 2.72), 0.12, size=0.05, sag=0.10)
        string_line(b, (0.2, C.IY0 + 0.08, 2.72), (0.95, C.IY0 + 0.06, 2.95), 0.12, size=0.05, sag=0.10)
        b.flush("foyer_door_lights")


# ------------------------------------------------------------------------------------------------
def living_room(mode):
    F = "Furniture"
    K.set_z(0.0)
    x0, x1, y0, y1 = -8.80, -2.76, -4.80, 0.30
    # rug
    K.rug("living_rug", -8.0, -4.1, -3.95, -0.45, 0.02, "rug_oriental")
    # fireplace on the left wall
    K.fireplace("living_fp", x0, -2.2, 0.02, width=1.75, height=1.35, fire=True, stockings=(mode == "christmas"))
    K.mirror_box("living_fp_mirror", "Y", x0, 1, -2.75, -1.65, 1.75, 2.85)
    K.painting("living_fp_art", "Y", x0, 1, -3.3, -2.9, 1.7, 2.5, "book_gold") if False else None
    # sofa facing the fireplace
    K.sofa("living_sofa", -4.95, -2.2, 270, 2.35, 0.98, "sofa_burgundy",
           pillow_mats=("pillow_cream", "pillow_red", "pillow_cream"), seats=3)
    # coffee table
    K.table("living_coffee", -6.45, -2.2, 0.0, 0.72, 1.30, 0.45, "wood_walnut", "wood_walnut", inset=0.06, leg_size=0.055)
    box("living_coffee_books", -6.75, -6.45, -2.45, -2.15, 0.45, 0.49, P("book_red"), col=F, bevel=0.01)
    box("living_coffee_books2", -6.70, -6.48, -2.42, -2.20, 0.49, 0.52, P("book_gold"), col=F, bevel=0.01)
    ellipsoid("living_coffee_bowl", -6.45, -1.85, 0.49, 0.14, 0.14, 0.07, P("china"), col=F, segs=20, rings=10)
    for i, (dx, dy) in enumerate(((0.04, 0.05), (-0.06, 0.02), (0.02, -0.06), (-0.02, 0.09))):
        ellipsoid("living_fruit_%d" % i, -6.45 + dx, -1.85 + dy, 0.55, 0.04, 0.04, 0.04,
                  P("toy_yellow" if i % 2 else "toy_red"), col=F, segs=10, rings=6)
    # armchairs flanking the coffee table
    K.armchair("living_ac1", -6.6, -4.15, 0, "sofa_burgundy", pillow=True, pillow_mat="pillow_cream")
    K.armchair("living_ac2", -6.6, -0.42, 180, "sofa_burgundy", pillow=True, pillow_mat="pillow_red")
    # side table + lamp on the right end of the sofa
    K.round_table("living_sidetable", -4.45, -0.85, 0.28, 0.60, "wood_walnut", "wood_walnut")
    K.table_lamp("living_tablelamp", -4.45, -0.85, 0.60)
    # floor lamp near the left armchair
    K.floor_lamp("living_floorlamp", -7.95, -0.95)
    # piano (front-left of the room, under the window) OR the Christmas tree in the corner
    if mode == "christmas":
        christmas_tree("living_tree", -7.55, -3.85, 0.03, h=2.65, radius=1.02, lights=True, star=True, skirt=True,
                       presents=True, seed=1)
        K.armchair("living_corner_chair", -7.7, -1.75, 90, "sofa_burgundy")
    else:
        K.armchair("living_corner_chair", -7.75, -3.75, 90, "sofa_burgundy", pillow=True, pillow_mat="pillow_cream")
        K.plant("living_corner_plant", -7.9, -4.35, 0.02, h=1.2, pot="pot_white", seed=11)
    # baby grand piano at the front-right of the room
    fr = K.Frame(-4.4, -3.95, 90)   # faces +X (keyboard on +X side)
    fr.b("piano_body", -0.62, 0.62, -0.78, 0.78, 0.62, 1.02, P("piano_black"), bevel=0.06)
    fr.b("piano_lid", -0.62, 0.62, -0.78, 0.78, 1.02, 1.06, P("piano_black"), bevel=0.01)
    fr.b("piano_lid_open", -0.62, 0.62, 0.22, 0.78, 1.06, 1.30, P("piano_black"), bevel=0.015)
    for a, b in ((-0.52, -0.66), (-0.52, 0.66), (0.52, 0.0)):
        fr.b("piano_leg_%d_%d" % (int(a * 100), int(b * 100)), a - 0.05, a + 0.05, b - 0.05, b + 0.05, 0.0, 0.62,
             P("piano_black"))
    fr.b("piano_keys", 0.60, 0.76, -0.56, 0.56, 0.78, 0.84, P("linen_white"))
    fr.b("piano_fallboard", 0.60, 0.76, -0.56, 0.56, 0.84, 1.02, P("piano_black"))
    bnds = []
    for i in range(10):
        yy = -3.95 - 0.50 + i * 0.11
        bnds.append((-4.4 + 0.34 - 0.03, -4.4 + 0.34 + 0.03, yy - 0.018, yy + 0.018, 0.845, 0.885))
    mbox("piano_blackkeys", bnds, P("black_plastic"), col=F)
    # bench + sheet music
    fr.b("piano_bench_top", 0.82, 1.26, -0.35, 0.35, 0.40, 0.47, P("leather_brown"), bevel=0.02)
    for a in (0.88, 1.20):
        for b in (-0.3, 0.3):
            fr.b("piano_bench_leg_%d_%d" % (int(a * 100), int(b * 100)), a - 0.025, a + 0.025, b - 0.025, b + 0.025, 0.0,
                 0.40, P("piano_black"))
    box("piano_music", -3.79, -3.74, -4.22, -3.68, 1.03, 1.30, P("paper"), col=F)
    # curtains
    K.curtains("living_curt_front", "X", C.IY0, 1, -5.25, -3.55, 3.05, "curtain_gold")
    K.curtains("living_curt_side", "Y", x0, 1, -3.30, -1.60, 3.05, "curtain_gold")
    # paintings around the room
    K.painting("living_art1", "X", y1, -1, -7.6, -6.2, 1.35, 2.35, "book_teal")
    K.painting("living_art2", "X", y1, -1, -5.0, -4.0, 1.45, 2.25, "book_gold")
    K.painting("living_art3", "Y", x1, -1, -1.35, -0.55, 1.45, 2.3, "book_red")
    # potted plant near the foyer opening
    K.plant("living_plant", -3.05, -0.45, 0.02, h=1.35, pot="terracotta", leaf="plant_green", seed=7)
    # sideboard / books on the back wall
    K.bookshelf("living_shelf", "X", y1, -1, -8.65, -7.85, 0.02, 2.2, depth=0.32, n_shelves=4, seed=21, fill=0.85)


# ------------------------------------------------------------------------------------------------
def dining_room(mode):
    F = "Furniture"
    K.set_z(0.0)
    x0, x1, y0, y1 = 2.76, 8.80, -4.80, 0.30
    K.rug("dining_rug", 3.85, 7.75, -4.45, -0.10, 0.02, "rug_oriental")
    # table
    fr = K.table("dining_table", 5.80, -2.2, 0.0, 1.18, 2.90, 0.77, "wood_mahogany", "wood_mahogany", thick=0.055,
                 leg_size=0.10, inset=0.16, apron=False)
    # two pedestal legs
    for yy in (-3.25, -1.15):
        box("dining_ped_%d" % int(yy * 10), 5.62, 5.98, yy - 0.10, yy + 0.10, 0.0, 0.715, P("wood_mahogany"), col=F, bevel=0.02)
        box("dining_ped_foot_%d" % int(yy * 10), 5.40, 6.20, yy - 0.16, yy + 0.16, 0.0, 0.07, P("wood_mahogany"), col=F, bevel=0.02)
    # runner
    box("dining_runner", 5.68, 5.92, -3.55, -0.85, 0.772, 0.780, P("runner_red"), col=F)
    # chairs
    K.chair("dining_ch_l1", 4.88, -3.10, 90, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_l2", 4.88, -2.20, 90, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_l3", 4.88, -1.30, 90, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_r1", 6.72, -3.10, 270, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_r2", 6.72, -2.20, 270, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_r3", 6.72, -1.30, 270, "wood_mahogany", "sofa_cream")
    K.chair("dining_ch_end1", 5.80, -3.92, 0, "wood_mahogany", "sofa_cream", back_h=1.12)
    K.chair("dining_ch_end2", 5.80, -0.52, 180, "wood_mahogany", "sofa_cream", back_h=1.12)
    # place settings
    places = [(5.42, -3.1), (5.42, -2.2), (5.42, -1.3), (6.18, -3.1), (6.18, -2.2), (6.18, -1.3), (5.80, -3.55), (5.80, -0.85)]
    for i, (px, py) in enumerate(places):
        cylinder("plate_%d" % i, px, py, 0.772, 0.786, 0.135, P("china"), col=F, segs=24)
        cylinder("plate_in_%d" % i, px, py, 0.786, 0.791, 0.095, P("china"), col=F, segs=24)
        cylinder("glass_%d" % i, px + (0.0 if abs(px - 5.80) > 0.2 else 0.16), py + 0.18, 0.772, 0.885, 0.036, P("glass"),
                 col=F, segs=14, r_top=0.030)
        cylinder("glass_stem_%d" % i, px + (0.0 if abs(px - 5.80) > 0.2 else 0.16), py + 0.18, 0.772, 0.80, 0.008, P("glass"),
                 col=F, segs=8)
    # centrepiece: candelabra + fruit bowl (+ Christmas greenery)
    cylinder("dining_candel_base", 5.80, -2.2, 0.772, 0.80, 0.10, P("brass"), col=F, segs=20)
    cylinder("dining_candel_stem", 5.80, -2.2, 0.80, 1.10, 0.025, P("brass"), col=F, segs=12)
    box("dining_candel_arm", 5.50, 6.10, -2.23, -2.17, 1.08, 1.12, P("brass"), col=F)
    for i, px in enumerate((5.52, 5.80, 6.08)):
        cylinder("dining_candel_cup_%d" % i, px, -2.2, 1.12, 1.16, 0.035, P("brass"), col=F, segs=12)
        cylinder("dining_candle_%d" % i, px, -2.2, 1.16, 1.40, 0.020, P("candle_wax"), col=F, segs=10)
        ellipsoid("dining_flame_%d" % i, px, -2.2, 1.44, 0.018, 0.018, 0.035, P("bulb_warm"), col=F, segs=8, rings=5)
    ellipsoid("dining_bowl", 5.80, -1.62, 0.84, 0.20, 0.20, 0.08, P("china"), col=F, segs=22, rings=10)
    for i, (dx, dy, cm) in enumerate(((0.06, 0.04, "toy_yellow"), (-0.07, 0.03, "toy_red"), (0.0, -0.07, "toy_green"),
                                      (-0.03, 0.09, "toy_yellow"), (0.09, -0.05, "toy_red"))):
        ellipsoid("dining_fruit_%d" % i, 5.80 + dx, -1.62 + dy, 0.92, 0.045, 0.045, 0.045, P(cm), col=F, segs=10, rings=6)
    if mode == "christmas":
        for i in range(6):
            a = 2 * math.pi * i / 6
            ellipsoid("dining_pine_%d" % i, 5.80 + 0.42 * math.cos(a), -2.78 + 0.16 * math.sin(a), 0.80, 0.13, 0.07, 0.05,
                      P("pine"), col=F, segs=10, rings=6)
            ellipsoid("dining_pine_b%d" % i, 5.80 + 0.42 * math.cos(a) + 0.08, -2.78 + 0.16 * math.sin(a), 0.84, 0.03, 0.03, 0.03,
                      P(WARM[i % len(WARM)]), col=F, segs=8, rings=5)
    # chandelier
    K.chandelier("dining_chandelier", 5.80, -2.2, 3.30, 2.42, r=0.58, tiers=2, n_bulbs=10)
    # china hutch on the right wall
    y_a, y_b = -3.35, -1.55
    box("hutch_lower", 8.38, 8.79, y_a, y_b, 0.02, 0.92, P("wood_mahogany"), col=F, bevel=0.02)
    box("hutch_top", 8.52, 8.79, y_a, y_b, 0.92, 2.30, P("wood_mahogany"), col=F)
    for k in range(3):
        zz = 1.05 + k * 0.40
        for j in range(2):
            yy = y_a + 0.12 + j * 0.78
            cylinder("hutch_plate_%d_%d" % (k, j), 8.50, yy + 0.33, zz, zz + 0.04, 0.17, P("china"), col=F, segs=22) if False else None
            box("hutch_platter_%d_%d" % (k, j), 8.44, 8.49, yy, yy + 0.66, zz, zz + 0.28, P("china"), col=F, bevel=0.04)
    for j in range(2):
        yy = y_a + 0.15 + j * 0.80
        box("hutch_door_%d" % j, 8.35, 8.39, yy, yy + 0.72, 0.10, 0.84, P("wood_mahogany"), col=F, bevel=0.012)
        cylinder("hutch_knob_%d" % j, 8.34, yy + 0.62, 0.45, 0.49, 0.02, P("brass"), col=F, segs=10)
    # sideboard on the back wall with two lamps
    box("sideboard", 6.85, 8.60, 0.0, 0.28, 0.0, 0.92, P("wood_mahogany"), col=F, bevel=0.02)
    box("sideboard_top", 6.80, 8.65, 0.0, 0.31, 0.92, 0.96, P("wood_mahogany"), col=F, bevel=0.015)
    for j in range(3):
        box("sideboard_door_%d" % j, 6.93 + j * 0.56, 7.41 + j * 0.56, 0.28, 0.30, 0.14, 0.80, P("wood_mahogany"), col=F, bevel=0.012)
    K.table_lamp("dining_sb_lamp_l", 7.15, 0.15, 0.96)
    K.table_lamp("dining_sb_lamp_r", 8.30, 0.15, 0.96)
    ellipsoid("dining_sb_bowl", 7.72, 0.15, 1.02, 0.17, 0.12, 0.08, P("steel"), col=F, segs=20, rings=10)
    K.painting("dining_art1", "X", 0.30, -1, 3.2, 4.4, 1.45, 2.35, "book_gold")
    K.painting("dining_art2", "Y", 2.76, -1, -0.85, 0.05, 1.4, 2.3, "book_green")
    K.painting("dining_art3", "Y", 8.80, 1, 0.9, 2.6, 0.95, 2.35, "book_teal") if False else None
    K.curtains("dining_curt_front", "X", C.IY0, 1, 3.55, 5.25, 3.05, "curtain_red")
    K.curtains("dining_curt_side", "Y", x1, 1, -3.30, -1.60, 3.05, "curtain_red")
    K.plant("dining_plant", 3.05, -0.15, 0.02, h=1.3, pot="pot_white", seed=13)
