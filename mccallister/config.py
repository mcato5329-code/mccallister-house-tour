"""Shared dimensions, room boxes, colours and timing for the McCallister house production."""

PROJECT = "The McCallister House - A Cinematic Christmas Tour"
FPS = 24

# ----------------------------------------------------------------------------------------------
# Exterior envelope (metres).  +X = right when looking at the front, +Y = back of the house, +Z = up.
# ----------------------------------------------------------------------------------------------
WX0, WX1 = -9.2, 9.2
WY0, WY1 = -5.2, 5.2
# interior clear faces
IX0, IX1, IY0, IY1 = -8.8, 8.8, -4.8, 4.8

# levels (top of finished floor)
BASE_Z = -3.00          # basement floor
G_FLOOR = 0.00          # ground floor
G_CEIL = 3.30           # underside of ground-floor ceiling / second-floor slab
F2 = 3.58               # second floor
F2_CEIL = 6.58          # underside of second-floor ceiling
ATTIC = 6.86            # attic floor
EAVES = 9.40            # top of exterior brick wall / roof edge
RIDGE = 13.60           # roof ridge
SLAB = 0.28
ROOF_OVER = 0.45        # eave overhang

# partition centrelines
PX = 2.68               # walls along Y at x = -PX and x = +PX (thickness 0.16)
PY = 0.38               # walls along X at y = +PY (thickness 0.16)
PY2 = 2.88              # second-floor back wall of rooms, corridor starts at 2.96
T_INT = 0.16

# ground-floor stairwell of the basement stair
BSS_X0, BSS_X1 = 7.98, 8.80
BSS_Y0, BSS_Y1 = 1.20, 4.40
# grand staircase
GS_X0, GS_X1 = -1.35, 1.35
GS_Y0, GS_Y1 = -1.50, 2.10
# second-floor void above the grand staircase
VOID = (GS_X0, GS_X1, GS_Y0, GS_Y1)
# attic stair
AS_X0, AS_X1 = 2.98, 6.10
AS_Y0, AS_Y1 = 3.70, 4.50
ATTIC_HOLE = (AS_X0, 6.10, AS_Y0, AS_Y1)
# basement stairwell hole in the ground slab
BS_HOLE = (BSS_X0, BSS_X1, BSS_Y0, BSS_Y1)

# roof interior (attic room)
ATT_X0, ATT_X1 = -6.1, 6.1
ATT_Y0, ATT_Y1 = -4.6, 4.6
ATT_KNEE = 8.10         # ceiling height at the left side wall
ATT_FLAT = 11.00        # upper bound of the attic walls
ATT_FLAT_HALF = 2.4

# ----------------------------------------------------------------------------------------------
# Exterior openings.  a0/a1: along the wall (x for front/back, y for left/right)
# kind: tall (ground French), std, wing, small, door
# ----------------------------------------------------------------------------------------------
def _win(facade, a0, a1, z0, z1, kind="std", shutters=True, name=""):
    return {"facade": facade, "a0": a0, "a1": a1, "z0": z0, "z1": z1, "kind": kind, "shutters": shutters, "name": name}


WINDOWS = [
    # ---------------- front (y = WY0) ----------------
    # foyer: tall windows flanking the front door
    _win("front", -2.45, -1.25, 0.55, 2.95, "tall", True, "FoyerW"),
    _win("front", 1.25, 2.45, 0.55, 2.95, "tall", True, "FoyerE"),
    # living room / dining room
    _win("front", -5.05, -3.75, 0.55, 2.95, "tall", True, "LivingW"),
    _win("front", 3.75, 5.05, 0.55, 2.95, "tall", True, "DiningE"),
    # second floor: centre window over the stair hall + two pairs
    _win("front", -5.375, -4.425, 4.05, 6.15, "std", True, "F2a"),
    _win("front", -3.775, -2.825, 4.05, 6.15, "std", True, "F2b"),
    _win("front", -0.475, 0.475, 4.05, 6.15, "std", True, "F2c"),
    _win("front", 2.825, 3.775, 4.05, 6.15, "std", True, "F2d"),
    _win("front", 4.425, 5.375, 4.05, 6.15, "std", True, "F2e"),
    _win("front", -8.55, -7.65, 0.75, 2.65, "wing", False, "WingW1"),
    _win("front", -7.15, -6.25, 0.75, 2.65, "wing", False, "WingW2"),
    _win("front", 6.25, 7.15, 0.75, 2.65, "wing", False, "WingE1"),
    _win("front", 7.65, 8.55, 0.75, 2.65, "wing", False, "WingE2"),
    _win("front", -8.55, -7.65, 4.15, 6.05, "wing", False, "WingW3"),
    _win("front", -7.15, -6.25, 4.15, 6.05, "wing", False, "WingW4"),
    _win("front", 6.25, 7.15, 4.15, 6.05, "wing", False, "WingE3"),
    _win("front", 7.65, 8.55, 4.15, 6.05, "wing", False, "WingE4"),
    # ---------------- back (y = WY1) ----------------
    _win("back", -7.00, -5.60, 0.75, 2.65, "std", False, "DenBack"),
    _win("back", -3.85, -3.15, 1.55, 2.35, "small", False, "PowderBack"),
    _win("back", 3.60, 5.20, 1.05, 2.55, "std", False, "KitchenBack1"),
    _win("back", 5.60, 7.20, 1.05, 2.55, "std", False, "KitchenBack2"),
    _win("back", -6.60, -5.50, 4.15, 6.05, "std", False, "HallBack1"),
    _win("back", -0.75, 0.75, 4.15, 6.20, "tall", False, "Landing"),
    _win("back", 6.00, 7.10, 4.15, 6.05, "std", False, "HallBack2"),
    # ---------------- left (x = WX0) ----------------
    _win("left", -3.10, -1.80, 0.55, 2.95, "std", True, "LivingSide"),
    _win("left", 1.20, 2.60, 0.75, 2.65, "std", True, "DenSide"),
    _win("left", -3.00, -1.80, 4.05, 6.05, "std", True, "MasterSide"),
    _win("left", 1.30, 2.50, 4.50, 5.90, "small", False, "MasterBathSide"),
    # ---------------- right (x = WX1) ----------------
    _win("right", -3.10, -1.80, 0.55, 2.95, "std", True, "DiningSide"),
    _win("right", 2.60, 3.90, 1.05, 2.55, "std", False, "KitchenSide"),
    _win("right", -3.00, -1.80, 4.05, 6.05, "std", True, "Bed2Side"),
    _win("right", 0.60, 1.90, 4.15, 6.05, "std", True, "Bed3Side"),
]

DOORS = [
    # front door (top of stoop is z = 0.45)
    {"facade": "front", "a0": -0.80, "a1": 0.80, "z0": 0.45, "z1": 2.95, "kind": "front", "name": "FrontDoor"},
    # back door from the rear hall
    {"facade": "back", "a0": -0.55, "a1": 0.55, "z0": 0.10, "z1": 2.40, "kind": "back", "name": "BackDoor"},
]

# exterior stoop / portico
STOOP_TOP = 0.45
PORTICO_X = 1.55           # column centrelines at +-PORTICO_X
PORTICO_Y = -7.05          # column centre line
STOOP_Y0 = -8.05           # bottom step front edge

# ----------------------------------------------------------------------------------------------
# Rooms: name -> dict(title, box=(x0,x1,y0,y1), level, floor_z, ceil_z, wall material)
# ----------------------------------------------------------------------------------------------
LEVELS = {"basement": BASE_Z, "ground": G_FLOOR, "second": F2, "attic": ATTIC}

# ----------------------------------------------------------------------------------------------
# Shot list.  Times are absolute seconds from the start of the film.
# keys: (t, cam_pos, look_at)   lens in mm (36 mm sensor)
# ----------------------------------------------------------------------------------------------
FILM = {}


def shot(sid, title, subtitle, start, end, lens, keys, room="", notes="", transition="dissolve", fstop=4.0):
    return {"id": sid, "title": title, "subtitle": subtitle, "start": start, "end": end, "lens": lens,
            "keys": keys, "room": room, "notes": notes, "transition": transition, "fstop": fstop}


# (populated in shots.py to keep this file readable)


def light_color(temp):
    """Approximate black-body colour (0-1 linear RGB) for a colour temperature in kelvin."""
    t = temp / 100.0
    if t <= 66:
        r = 255
        g = 99.4708025861 * _log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * _log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * ((t - 60) ** -0.1332047592)
        g = 288.1221695283 * ((t - 60) ** -0.0755148492)
        b = 255
    vals = []
    for c in (r, g, b):
        c = max(0.0, min(255.0, c)) / 255.0
        vals.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(vals)


def _log(x):
    import math
    return math.log(max(x, 1e-6))
