"""Camera storyboard: 19 shots, 798 s (13 min 18 s) at 24 fps.

Each shot has one or more segments. A segment is one camera with keyframes:
    (t_seconds, (camera x, y, z), (look-at x, y, z))
Times are absolute seconds from the start of the film.
"""

TOTAL = 798.0

SHOTS = [
    {
        "id": "S01", "title": "Aerial approach", "start": 0.0, "end": 42.0, "lens": 28, "fstop": 5.6,
        "room": "Exterior / sky", "time_of_day": "both",
        "description": "High establishing flight over the snowy street and bare trees toward the red-brick mansion.",
        "segments": [[
            (0.0, (30.0, -64.0, 27.0), (0.0, -5.0, 7.0)),
            (14.0, (17.0, -47.0, 16.5), (0.0, -5.0, 6.5)),
            (28.0, (8.5, -33.0, 8.8), (0.0, -5.0, 5.6)),
            (42.0, (5.0, -24.5, 5.0), (0.0, -4.5, 5.2)),
        ]],
        "transition": "dissolve", "motion": "descending crane / dolly forward",
    },
    {
        "id": "S02", "title": "Front exterior reveal", "start": 42.0, "end": 78.0, "lens": 30, "fstop": 5.6,
        "room": "Exterior / front facade", "time_of_day": "both",
        "description": "Symmetrical establishing pan of the whole facade: five upper windows, arched portico, dormers, chimneys.",
        "segments": [[
            (42.0, (8.0, -27.0, 2.5), (0.0, -5.0, 5.0)),
            (60.0, (0.0, -29.0, 3.1), (0.0, -5.0, 5.3)),
            (78.0, (-8.5, -26.0, 2.7), (0.0, -5.0, 5.0)),
        ]],
        "transition": "dissolve", "motion": "slow lateral dolly right to left",
    },
    {
        "id": "S03", "title": "Approach to the front door", "start": 78.0, "end": 108.0, "lens": 24, "fstop": 4.0,
        "room": "Exterior / walk, stoop, portico", "time_of_day": "both",
        "description": "Glide up the front walk between the hedges, climb the brick steps under the portico, toward the open front door.",
        "segments": [[
            (78.0, (-0.5, -21.5, 1.72), (0.0, -6.2, 2.3)),
            (93.0, (0.0, -14.0, 1.66), (0.0, -5.6, 2.05)),
            (108.0, (0.0, -9.2, 1.64), (0.0, -5.2, 2.0)),
        ]],
        "transition": "cut", "motion": "stabilised dolly forward, slight climb on the steps",
    },
    {
        "id": "S04", "title": "Entering the house", "start": 108.0, "end": 126.0, "lens": 20, "fstop": 2.8,
        "room": "Portico -> foyer", "time_of_day": "both",
        "description": "The camera passes through the open doorway, steps down onto the marble checkerboard floor and the foyer opens up.",
        "segments": [[
            (108.0, (0.0, -6.4, 2.02), (0.0, 0.0, 1.95)),
            (112.0, (0.0, -5.6, 1.70), (0.0, 0.0, 1.95)),
            (118.0, (0.0, -4.3, 1.66), (0.0, 1.5, 2.15)),
            (126.0, (0.22, -3.4, 1.62), (0.0, 2.6, 2.5)),
        ]],
        "transition": "cut", "motion": "dolly forward through the door",
    },
    {
        "id": "S05", "title": "Grand foyer reveal", "start": 126.0, "end": 168.0, "lens": 18, "fstop": 4.0,
        "room": "Foyer", "time_of_day": "both",
        "description": "Low wide reveal of the marble foyer: round rug, console and mirror, grandfather clock, two-tier chandelier and the grand staircase beyond.",
        "segments": [[
            (126.0, (0.9, -3.9, 1.5), (-2.6, -2.8, 1.9)),
            (138.0, (0.5, -3.75, 1.62), (-2.6, -0.9, 1.8)),
            (150.0, (0.0, -3.6, 1.95), (-0.9, 1.2, 2.45)),
            (160.0, (0.3, -3.55, 1.85), (0.0, 1.6, 2.3)),
            (168.0, (0.5, -3.6, 1.6), (0.6, 1.2, 1.9)),
        ]],
        "transition": "dissolve", "motion": "gentle crane up then settle, slow pan",
    },
    {
        "id": "S06", "title": "Staircase showcase", "start": 168.0, "end": 204.0, "lens": 22, "fstop": 4.0,
        "room": "Foyer / grand staircase", "time_of_day": "both",
        "description": "Slow push toward the foot of the staircase and a rising tilt along the carpet runner, balusters and handrail to the upper landing.",
        "segments": [[
            (168.0, (0.0, -4.1, 1.5), (0.0, 1.0, 1.9)),
            (178.0, (0.0, -2.9, 1.62), (0.0, 0.2, 2.3)),
            (190.0, (0.0, -1.9, 2.2), (0.0, 1.6, 3.0)),
            (204.0, (0.0, -0.2, 2.55), (0.0, 2.0, 3.65)),
        ]],
        "transition": "dissolve", "motion": "dolly forward + tilt up",
    },
    {
        "id": "S07", "title": "Living room", "start": 204.0, "end": 258.0, "lens": 18, "fstop": 2.8,
        "room": "Living room (piano room)", "time_of_day": "both",
        "description": "Enter through the wide cased opening. Pan across the marble fireplace, the sofa and armchairs, the baby grand piano and the corner with the Christmas tree (evening version).",
        "segments": [[
            (204.0, (-1.9, -2.85, 1.6), (-6.5, -2.4, 1.5)),
            (216.0, (-3.0, -2.8, 1.6), (-8.0, -2.45, 1.25)),
            (230.0, (-3.25, -3.05, 1.58), (-7.5, -1.0, 1.3)),
            (244.0, (-3.85, -3.08, 1.6), (-6.0, -4.0, 1.2)),
            (258.0, (-3.8, -3.05, 1.68), (-3.2, -0.25, 1.5)),
        ]],
        "transition": "dissolve", "motion": "slow dolly in, three gentle pans",
    },
    {
        "id": "S08", "title": "Dining room", "start": 258.0, "end": 306.0, "lens": 18, "fstop": 2.8,
        "room": "Dining room", "time_of_day": "both",
        "description": "Enter the formal dining room: long mahogany table set for eight, candelabra, china hutch, sideboard lamps and brass chandelier. The camera arcs around the table.",
        "segments": [[
            (258.0, (2.2, -2.9, 1.6), (6.0, -2.2, 1.2)),
            (270.0, (3.5, -3.0, 1.6), (5.8, -2.2, 1.15)),
            (284.0, (4.15, -3.3, 1.56), (6.8, -1.5, 1.1)),
            (296.0, (4.0, -2.6, 1.66), (5.6, -1.2, 1.05)),
            (306.0, (3.7, -1.6, 1.6), (5.8, -3.6, 1.1)),
        ]],
        "transition": "dissolve", "motion": "arc around the table, slow pans",
    },
    {
        "id": "S09", "title": "Kitchen", "start": 306.0, "end": 354.0, "lens": 18, "fstop": 2.8,
        "room": "Kitchen & breakfast nook", "time_of_day": "both",
        "description": "Through the foyer opening into the kitchen: island with three stools and pendants, range and hood, farm sink under the windows, round breakfast table, then a look down the basement stair.",
        "segments": [[
            (306.0, (2.2, 1.6, 1.6), (5.6, 2.7, 1.1)),
            (318.0, (3.5, 1.4, 1.6), (5.5, 2.6, 1.0)),
            (330.0, (4.3, 1.35, 1.55), (7.5, 2.55, 1.15)),
            (342.0, (5.7, 1.35, 1.6), (4.0, 4.3, 1.1)),
            (354.0, (6.55, 1.35, 1.6), (8.38, 3.2, -0.9)),
        ]],
        "transition": "dissolve", "motion": "dolly in, slow pan right to left, tilt down the stair",
    },
    {
        "id": "S10", "title": "Library, powder room and rear hall", "start": 354.0, "end": 396.0, "lens": 18, "fstop": 2.8,
        "room": "Den / powder room / rear hall", "time_of_day": "both",
        "description": "The green library with its built-in bookcases, leather sofa, desk lamp and 1990 television; a glance through the powder-room door; the rear hall with bench, coats and the back door.",
        "segments": [[
            (354.0, (-1.7, 1.70, 1.6), (-6.4, 2.2, 1.25)),
            (362.0, (-2.95, 1.70, 1.6), (-7.8, 2.3, 1.3)),
            (371.0, (-3.9, 1.75, 1.6), (-8.2, 3.0, 1.5)),
            (378.0, (-2.95, 1.78, 1.6), (-1.2, 4.0, 1.45)),
            (382.0, (-1.55, 2.0, 1.58), (-1.2, 4.0, 1.45)),
            (387.0, (-1.75, 4.1, 1.55), (-3.7, 4.25, 1.0)),
            (396.0, (-0.5, 3.95, 1.55), (-0.1, 5.2, 1.6)),
        ]],
        "transition": "dissolve", "motion": "dolly and pan, through the den door and along the rear hall",
    },
    {
        "id": "S11", "title": "Ascending the staircase", "start": 396.0, "end": 432.0, "lens": 20, "fstop": 4.0,
        "room": "Foyer -> upper hall", "time_of_day": "both",
        "description": "From the foyer floor the camera climbs the grand staircase at walking pace and arrives on the second-floor landing.",
        "segments": [[
            (396.0, (0.0, -3.6, 1.6), (0.0, 0.5, 2.0)),
            (404.0, (0.0, -2.3, 1.6), (0.0, 1.5, 2.4)),
            (412.0, (0.0, -1.0, 1.9), (0.0, 1.8, 2.9)),
            (421.0, (0.0, 0.6, 3.5), (0.0, 3.6, 4.3)),
            (432.0, (0.0, 2.5, 5.13), (0.0, 5.0, 5.3)),
        ]],
        "transition": "dissolve", "motion": "steady climb (gimbal walk)",
    },
    {
        "id": "S12", "title": "Second-floor hallway", "start": 432.0, "end": 468.0, "lens": 18, "fstop": 4.0,
        "room": "Upper hall / balcony", "time_of_day": "both",
        "description": "Arrive on the landing: the rear corridor with the landing window, the balcony balustrade over the foyer void, doors to the bedrooms and bath.",
        "segments": [[
            (432.0, (0.0, 2.5, 5.15), (0.0, 4.9, 5.2)),
            (441.0, (-0.5, 3.4, 5.15), (-2.4, 0.5, 4.9)),
            (452.0, (-0.9, 2.6, 5.15), (-1.25, -3.0, 4.9)),
            (468.0, (0.0, 3.2, 5.15), (2.3, 1.0, 4.85)),
        ]],
        "transition": "dissolve", "motion": "slow pan left to right, drift forward",
    },
    {
        "id": "S13A", "title": "Master bedroom", "start": 468.0, "end": 494.0, "lens": 20, "fstop": 2.8,
        "room": "Master bedroom", "time_of_day": "both",
        "description": "Through the door into the master bedroom: king sleigh bed with blue bedding, flanking lamps, window seat by the tall windows, dresser and mirror.",
        "segments": [[
            (468.0, (-2.15, -0.65, 5.15), (-5.2, -1.2, 4.85)),
            (476.0, (-3.7, -0.9, 5.15), (-5.9, -1.3, 4.75)),
            (484.0, (-4.3, -2.7, 5.15), (-5.8, -1.2, 4.75)),
            (494.0, (-5.15, -3.55, 5.18), (-3.4, -0.6, 4.9)),
        ]],
        "transition": "dissolve", "motion": "dolly in, slow pan",
    },
    {
        "id": "S13B", "title": "Master bathroom", "start": 494.0, "end": 516.0, "lens": 18, "fstop": 2.8,
        "room": "Master bathroom", "time_of_day": "both",
        "description": "Clawfoot tub, double vanity with brass mirrors and sconces, checkerboard tile.",
        "segments": [[
            (494.0, (-7.45, 0.78, 5.15), (-8.3, 1.8, 4.75)),
            (503.0, (-7.05, 1.35, 5.15), (-8.35, 1.65, 4.8)),
            (510.0, (-6.85, 1.75, 5.15), (-6.4, 2.75, 4.95)),
            (516.0, (-6.3, 1.92, 5.12), (-7.6, 2.2, 4.8)),
        ]],
        "transition": "dissolve", "motion": "slow pan across tub and vanity",
    },
    {
        "id": "S13C", "title": "Bedroom 2", "start": 516.0, "end": 542.0, "lens": 20, "fstop": 2.8,
        "room": "Bedroom 2 (Buzz's room)", "time_of_day": "both",
        "description": "Green bed by the side window, desk with radio and lamp, trophy shelf, posters, dresser with a football helmet.",
        "segments": [[
            (516.0, (2.1, -0.62, 5.15), (6.0, -1.7, 4.8)),
            (525.0, (3.6, -1.0, 5.15), (7.3, -2.3, 4.65)),
            (533.0, (4.0, -2.8, 5.15), (7.4, -2.3, 4.6)),
            (542.0, (3.5, -3.55, 5.15), (3.6, -0.4, 4.7)),
        ]],
        "transition": "dissolve", "motion": "dolly in, pan to the desk",
    },
    {
        "id": "S13D", "title": "Bedroom 3", "start": 542.0, "end": 566.0, "lens": 20, "fstop": 2.8,
        "room": "Bedroom 3 (girls' room)", "time_of_day": "both",
        "description": "Pink and blue twin beds, dollhouse, little tea table with two chairs and a teddy bear.",
        "segments": [[
            (542.0, (2.15, 1.9, 5.15), (6.2, 1.7, 4.8)),
            (552.0, (3.6, 1.6, 5.15), (7.3, 1.45, 4.6)),
            (566.0, (4.4, 2.3, 5.15), (6.6, 1.2, 4.55)),
        ]],
        "transition": "dissolve", "motion": "dolly in, slow pan",
    },
    {
        "id": "S13E", "title": "Hall bathroom", "start": 566.0, "end": 588.0, "lens": 18, "fstop": 2.8,
        "room": "Hall bathroom", "time_of_day": "both",
        "description": "Tub with shower curtain, navy vanity, chrome mirror and folded towels.",
        "segments": [[
            (566.0, (-2.15, 1.9, 5.15), (-5.2, 1.5, 4.7)),
            (577.0, (-2.95, 1.72, 5.14), (-4.6, 2.45, 4.75)),
            (588.0, (-3.05, 1.45, 5.12), (-4.9, 1.7, 4.75)),
        ]],
        "transition": "dissolve", "motion": "slow pan",
    },
    {
        "id": "S14", "title": "Kevin's attic bedroom", "start": 588.0, "end": 630.0, "lens": 18, "fstop": 2.8,
        "room": "Attic (third floor)", "time_of_day": "both",
        "description": "The top of the attic stair opens into Kevin's room under the slopes: bed under the dormer window, toy chest, trunks, old radio, fairy lights, the little tree with the star.",
        "segments": [[
            (588.0, (5.0, 4.02, 8.45), (-1.0, 0.0, 7.9)),
            (599.0, (3.6, 2.4, 8.35), (-1.5, -2.2, 7.75)),
            (610.0, (2.2, 0.9, 8.3), (-1.95, -3.25, 7.7)),
            (620.0, (1.4, 0.2, 8.35), (0.6, 2.0, 7.75)),
            (630.0, (2.4, 0.35, 8.4), (-4.6, 2.2, 7.85)),
        ]],
        "transition": "dissolve", "motion": "slow glide and pan under the rafters",
    },
    {
        "id": "S15", "title": "Descending to the basement", "start": 630.0, "end": 660.0, "lens": 18, "fstop": 2.8,
        "room": "Kitchen -> basement stair", "time_of_day": "both",
        "description": "Past the stair rail, turn and go down the back stairs under the house, arriving in the basement beside the furnace.",
        "segments": [[
            (630.0, (6.55, 1.30, 1.6), (8.3, 1.02, 1.3)),
            (637.0, (8.3, 0.98, 1.62), (8.38, 3.5, -0.4)),
            (641.0, (8.38, 1.45, 1.25), (8.38, 4.0, -0.8)),
            (648.0, (8.38, 2.6, 0.17), (8.38, 4.4, -1.3)),
            (655.0, (8.38, 4.10, -1.25), (8.5, 4.6, -1.5)),
            (660.0, (7.45, 4.42, -1.45), (5.4, 2.4, -1.6)),
        ]],
        "transition": "dissolve", "motion": "walk down the stairs, turn into the furnace room",
    },
    {
        "id": "S16", "title": "Furnace and laundry room", "start": 660.0, "end": 696.0, "lens": 18, "fstop": 2.8,
        "room": "Basement / furnace & laundry", "time_of_day": "both",
        "description": "The old octopus furnace with its blue flame door, ductwork, water heater, washer and dryer, concrete laundry sink, shelves of paint cans and a clothesline.",
        "segments": [[
            (660.0, (7.45, 4.42, -1.45), (5.4, 2.4, -1.6)),
            (667.0, (7.15, 3.0, -1.45), (6.45, 4.12, -1.75)),
            (675.0, (6.35, 1.55, -1.5), (3.3, 4.35, -1.9)),
            (683.0, (4.9, 1.95, -1.5), (2.2, 2.3, -1.65)),
            (690.0, (4.0, 2.2, -1.5), (5.4, 3.15, -1.2)),
            (696.0, (3.6, 2.35, -1.5), (7.6, 3.8, -1.75)),
        ]],
        "transition": "dissolve", "motion": "slow pan around the room",
    },
    {
        "id": "S17", "title": "Back up to the kitchen", "start": 696.0, "end": 720.0, "lens": 18, "fstop": 2.8,
        "room": "Basement stair -> kitchen", "time_of_day": "both",
        "description": "Climb the back stairs again, surface in the warm kitchen and look back across the island.",
        "segments": [[
            (696.0, (3.6, 2.35, -1.5), (7.6, 3.8, -1.75)),
            (702.0, (6.75, 3.05, -1.45), (8.3, 4.2, -1.2)),
            (706.0, (7.5, 4.42, -1.45), (8.38, 2.2, 0.4)),
            (709.0, (8.38, 4.15, -1.3), (8.38, 1.5, 0.6)),
            (713.0, (8.38, 2.4, 0.36), (8.38, 1.0, 1.3)),
            (716.0, (8.38, 1.15, 1.5), (8.38, 0.6, 1.5)),
            (720.0, (8.2, 0.85, 1.62), (5.4, 1.35, 1.45)),
        ]],
        "transition": "dissolve", "motion": "climb stairs, turn back into the kitchen",
    },
    {
        "id": "S18", "title": "Exit through the front entrance", "start": 720.0, "end": 744.0, "lens": 20, "fstop": 4.0,
        "room": "Foyer -> portico -> front yard", "time_of_day": "both",
        "description": "Glide back through the foyer, out of the open front door, down the steps under the portico and onto the walk.",
        "segments": [[
            (720.0, (0.4, -1.6, 1.6), (0.0, -5.0, 1.9)),
            (727.0, (0.0, -3.6, 1.6), (0.0, -6.0, 1.75)),
            (732.0, (0.0, -5.4, 1.62), (0.0, -9.0, 1.8)),
            (738.0, (0.0, -7.2, 1.55), (1.5, -12.0, 2.4)),
            (744.0, (0.9, -9.6, 1.6), (2.0, -14.0, 3.2)),
        ]],
        "transition": "dissolve", "motion": "dolly backward-to-forward exit walk, gentle pan right",
    },
    {
        "id": "S19", "title": "Final aerial - the whole property", "start": 744.0, "end": 798.0, "lens": 24, "fstop": 5.6,
        "room": "Exterior / aerial", "time_of_day": "both",
        "description": "Pull back and up from the front lawn: the house, the horseshoe driveway, trees, hedges, iron fence and glowing windows, ending high over the street.",
        "segments": [[
            (744.0, (2.6, -13.5, 2.0), (0.0, -5.0, 4.0)),
            (756.0, (6.0, -24.0, 12.0), (0.0, -4.0, 6.0)),
            (771.0, (-4.0, -36.0, 24.0), (0.0, -2.0, 5.0)),
            (786.0, (10.0, -46.0, 34.0), (0.0, 4.0, 4.0)),
            (798.0, (16.0, -50.0, 40.0), (0.0, 4.0, 4.0)),
        ]],
        "transition": "fade to black (1.5 s)", "motion": "crane up + pull back + arc",
    },
]


def all_segments():
    """Flattened list: (shot_index, seg_index, t0, t1, lens, keys)."""
    out = []
    for si, s in enumerate(SHOTS):
        for gi, keys in enumerate(s["segments"]):
            out.append((si, gi, keys[0][0], keys[-1][0], s["lens"], keys))
    return out


def shot_by_id(sid):
    for s in SHOTS:
        if s["id"] == sid:
            return s
    return None
