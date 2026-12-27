"""World, lighting rigs (day / Christmas), render settings and compositor."""
import math
import bpy
from . import config as C

LIGHT_COL = "Lights"


# ------------------------------------------------------------------------------------------------
# helpers
# ------------------------------------------------------------------------------------------------
def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    c = bpy.data.collections.get(LIGHT_COL)
    if c is None:
        c = bpy.data.collections.new(LIGHT_COL)
        bpy.context.scene.collection.children.link(c)
    c.objects.link(ob)
    bpy.context.scene.collection.objects.unlink(ob)


def add_light(name, kind, loc, color, power, size=1.0, size_y=None, rot=(0.0, 0.0, 0.0), spot_size=None,
              radius=0.1, spread=None):
    data = bpy.data.lights.new(name, kind)
    data.energy = power
    data.color = color[:3]
    if kind == "AREA":
        data.shape = "RECTANGLE" if size_y else "SQUARE"
        data.size = size
        if size_y:
            data.size_y = size_y
        if spread is not None and hasattr(data, "spread"):
            data.spread = spread
    elif kind in ("POINT", "SPOT"):
        data.shadow_soft_size = radius
    if kind == "SPOT" and spot_size:
        data.spot_size = spot_size
        data.spot_blend = 0.4
    if kind == "SUN":
        data.angle = 0.03
    ob = bpy.data.objects.new(name, data)
    _link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


# ------------------------------------------------------------------------------------------------
# world
# ------------------------------------------------------------------------------------------------
def _gradient_world(name, stops, strength):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = -0.25
    rng.inputs["From Max"].default_value = 1.0
    rng.inputs["To Min"].default_value = 0.0
    rng.inputs["To Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    el = ramp.color_ramp.elements
    el[0].position = stops[0][0]
    el[0].color = stops[0][1]
    el[1].position = stops[-1][0]
    el[1].color = stops[-1][1]
    for pos, colr in stops[1:-1]:
        e = el.new(pos)
        e.color = colr
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def _hex(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1.0)


def setup_world(mode):
    sc = bpy.context.scene
    if mode == "day":
        w = _gradient_world("World_Day", [
            (0.00, _hex("#8a8f96")),
            (0.30, _hex("#c9d4e2")),
            (0.42, _hex("#b9cbe6")),
            (0.58, _hex("#7ea5dd")),
            (0.80, _hex("#4a7cc6")),
            (1.00, _hex("#2f5aa8")),
        ], 1.15)
    else:
        w = _gradient_world("World_Christmas", [
            (0.00, _hex("#0a0f1c")),
            (0.30, _hex("#16233f")),
            (0.42, _hex("#1d2c4a")),
            (0.60, _hex("#0e1730")),
            (0.85, _hex("#070c1c")),
            (1.00, _hex("#03060f")),
        ], 1.05)
    sc.world = w


# ------------------------------------------------------------------------------------------------
# lights
# ------------------------------------------------------------------------------------------------
# name, (x, y, z), size_x, size_y, day_W, xmas_W
ROOM_LIGHTS = [
    ("foyer", (0.0, -2.8, 3.10), 1.2, 1.2, 150, 230),
    ("foyer_rear", (0.0, 3.9, 3.05), 0.8, 0.8, 70, 110),
    ("living", (-5.8, -2.2, 3.10), 2.2, 1.8, 180, 260),
    ("dining", (5.8, -2.2, 3.10), 2.2, 1.8, 180, 270),
    ("kitchen", (5.3, 2.6, 3.10), 2.2, 1.8, 180, 250),
    ("den", (-6.2, 2.2, 3.10), 2.2, 1.8, 160, 230),
    ("powder", (-3.5, 4.2, 3.10), 0.5, 0.5, 35, 45),
    ("master", (-5.8, -2.2, 6.36), 2.2, 1.8, 150, 220),
    ("masterbath", (-7.2, 1.7, 6.36), 1.2, 1.2, 90, 130),
    ("hallbath", (-4.1, 1.7, 6.36), 1.0, 1.0, 80, 110),
    ("bed2", (5.8, -2.2, 6.36), 2.2, 1.8, 150, 220),
    ("bed3", (5.8, 1.7, 6.36), 2.2, 1.6, 150, 220),
    ("hall", (0.0, 3.9, 6.36), 1.2, 1.0, 90, 140),
    ("hall_left", (-5.8, 3.9, 6.36), 1.6, 0.8, 70, 100),
    ("hall_front", (0.0, -3.3, 6.36), 1.2, 1.2, 60, 90),
    ("attic_main", (-0.8, 0.0, 10.45), 2.2, 2.2, 420, 420),
    ("attic_back", (2.2, 3.0, 10.35), 1.4, 1.4, 180, 180),
    ("attic_front", (-1.6, -2.8, 9.60), 1.6, 1.6, 220, 200),
    ("stair_shaft", (8.41, 2.6, 0.9), 0.5, 1.8, 60, 60),
    ("stair_shaft_low", (8.41, 3.4, -1.3), 0.5, 1.2, 45, 45),
    ("furnace", (5.2, 2.6, -0.42), 1.5, 1.5, 70, 80),
    ("utility", (-3.0, 0.0, -0.42), 2.0, 2.0, 60, 60),
]

# Christmas-only accent points: name, loc, kelvin, watts, radius
XMAS_POINTS = [
    ("x_fire_living", (-8.35, -2.4, 0.55), 1900, 160, 0.25),
    ("x_tree_living", (-7.7, -3.95, 1.7), 2400, 90, 0.3),
    ("x_chandelier_foyer", (0.0, -2.8, 3.9), 2500, 110, 0.3),
    ("x_chandelier_dining", (5.8, -2.2, 2.85), 2500, 100, 0.3),
    ("x_pendant_kitchen_1", (4.9, 2.6, 2.15), 2600, 35, 0.12),
    ("x_pendant_kitchen_2", (6.1, 2.6, 2.15), 2600, 35, 0.12),
    ("x_lamp_master_l", (-7.15, 0.02, 4.62), 2600, 45, 0.12),
    ("x_lamp_master_r", (-4.45, 0.02, 4.62), 2600, 45, 0.12),
    ("x_lamp_bed2", (8.1, -1.25, 4.72), 2600, 45, 0.12),
    ("x_lamp_bed3", (4.25, 0.95, 4.72), 2600, 40, 0.12),
    ("x_lamp_den", (-8.1, 3.0, 1.42), 2600, 45, 0.12),
    ("x_lamp_living", (-3.35, -4.3, 1.48), 2600, 45, 0.12),
    ("x_lamp_dining_sideboard", (8.3, 0.05, 1.38), 2600, 40, 0.12),
    ("x_attic_tree", (-1.0, 2.4, 7.65), 2400, 55, 0.25),
    ("x_attic_bulb", (0.5, 0.6, 10.3), 2500, 60, 0.15),
    ("x_furnace_flame", (5.70, 4.12, -1.85), 1800, 35, 0.15),
    ("x_porch", (0.0, -6.6, 2.95), 2500, 160, 0.25),
    ("x_porch_2", (0.0, -8.6, 1.6), 2600, 60, 0.2),
    ("x_tree_front_l", (-4.1, -12.6, 3.6), 2700, 70, 0.4),
    ("x_tree_front_r", (4.2, -12.2, 3.2), 2700, 60, 0.4),
]

LAMPS = [(-2.35, -25.0), (2.35, -25.0), (-2.35, -15.0), (2.35, -15.0), (-10.6, -9.4), (10.6, -9.4)]


def build_lights(mode):
    if mode == "day":
        # low winter sun from the front-right
        add_light("sun", "SUN", (0, 0, 30), (1.0, 0.90, 0.78), 4.2, rot=(math.radians(64), 0.0, math.radians(34)))
        c = C.light_color(5600)
        for name, loc, sx, sy, dw, xw in ROOM_LIGHTS:
            add_light("day_" + name, "AREA", loc, c, dw, size=sx, size_y=sy)
        # soft bounce in the attic so the rafters and the roof slope read
        add_light("day_attic_bounce", "POINT", (-0.5, -1.0, 8.9), c, 55, radius=0.3)
        # soft sky bounce on the garden side so the back facade is not flat
        add_light("day_skylight", "AREA", (0, 0, 22), (0.85, 0.92, 1.0), 900, size=30, size_y=30)
    else:
        c_sun = (0.50, 0.62, 1.0)
        add_light("moon", "SUN", (0, 0, 30), c_sun, 0.10, rot=(math.radians(52), 0.0, math.radians(-42)))
        c_room = C.light_color(3100)
        for name, loc, sx, sy, dw, xw in ROOM_LIGHTS:
            add_light("x_" + name, "AREA", loc, c_room, xw * 0.42, size=sx, size_y=sy)
        add_light("x_attic_bounce", "POINT", (-0.5, -1.0, 8.9), c_room, 70, radius=0.3)
        for name, loc, kelvin, watts, rad in XMAS_POINTS:
            add_light(name, "POINT", loc, C.light_color(kelvin), watts * 0.75, radius=rad)
        for i, (x, y) in enumerate(LAMPS):
            add_light("x_lamp_post_%d" % i, "POINT", (x, y, 2.72 if abs(x) > 3 else 2.42), C.light_color(2600), 55, radius=0.18)
        # warm washes on the front facade
        for i, x in enumerate((-6.2, -2.2, 2.2, 6.2)):
            add_light("x_facade_wash_%d" % i, "AREA", (x, -10.2, 1.2), C.light_color(2900), 240,
                      size=3.2, size_y=1.2, rot=(math.radians(96), 0.0, 0.0))
        # glow on the back facade
        add_light("x_back_wash", "AREA", (0.0, 10.0, 3.0), C.light_color(2900), 260, size=12, size_y=3.0,
                  rot=(math.radians(96), 0.0, math.radians(180)))


# ------------------------------------------------------------------------------------------------
# render settings
# ------------------------------------------------------------------------------------------------
QUALITY = {
    "tiny": {"res": (640, 360), "samples": 16, "adaptive": 0.04},
    "preview": {"res": (960, 540), "samples": 32, "adaptive": 0.03},
    "draft": {"res": (1920, 1080), "samples": 64, "adaptive": 0.02},
    "final": {"res": (3840, 2160), "samples": 192, "adaptive": 0.01},
}


def enable_gpu():
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return None
    for dev in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = dev
            prefs.get_devices()
            devices = [d for d in prefs.devices if d.type == dev]
            if devices:
                for d in prefs.devices:
                    d.use = (d.type == dev)
                return dev
        except Exception:
            continue
    return None


def setup_render(mode, quality="preview", gpu=False, fps=None):
    sc = bpy.context.scene
    q = QUALITY[quality]
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    if gpu:
        if enable_gpu():
            cy.device = "GPU"
    cy.samples = q["samples"]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = q["adaptive"]
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    cy.max_bounces = 8
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 4
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 16
    cy.volume_bounces = 0
    try:
        cy.volume_step_rate = 2.0
        cy.volume_max_steps = 64
    except Exception:
        pass
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 8.0
    cy.sample_clamp_direct = 0.0
    cy.use_light_tree = True
    sc.render.resolution_x, sc.render.resolution_y = q["res"]
    sc.render.resolution_percentage = 100
    sc.render.fps = fps or C.FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 20
    sc.render.film_transparent = False
    sc.render.use_persistent_data = True
    sc.render.threads_mode = "AUTO"
    sc.render.use_motion_blur = False
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "AgX - Base Contrast"):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            continue
    sc.view_settings.exposure = 0.25 if mode == "day" else 0.22
    sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = "sRGB"
    _compositor(mode)


def _set_node(node, names, value, attrs=()):
    """Set a compositor node parameter, trying inputs first and then attributes (API differs by version)."""
    for nm in names:
        if nm in node.inputs:
            try:
                node.inputs[nm].default_value = value
                return True
            except Exception:
                pass
    for at in attrs:
        try:
            setattr(node, at, value)
            return True
        except Exception:
            pass
    return False


# colour grading of the compositor output: lift / gamma / gain (linear light)
GRADES = {
    "day": {"lift": (0.985, 0.995, 1.015, 1.0), "gamma": (1.01, 1.0, 0.99, 1.0), "gain": (1.03, 1.01, 0.985, 1.0)},
    "christmas": {"lift": (0.975, 0.99, 1.03, 1.0), "gamma": (1.02, 1.0, 0.97, 1.0), "gain": (1.06, 1.01, 0.95, 1.0)},
}


def _compositor(mode):
    """Render layers -> Fog Glow -> Bloom (emissive bloom) -> Color Balance (grading) -> Composite."""
    sc = bpy.context.scene
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    glow = nt.nodes.new("CompositorNodeGlare")
    bloom = nt.nodes.new("CompositorNodeGlare")
    grade = nt.nodes.new("CompositorNodeColorBalance")
    comp = nt.nodes.new("CompositorNodeComposite")

    # 1) soft wide glow around every bright / emissive area (Fog Glow)
    for gt in ("FOG_GLOW", "BLOOM"):
        try:
            glow.glare_type = gt
            break
        except Exception:
            continue
    _set_node(glow, ("Threshold",), 1.0 if mode == "day" else 0.85, ("threshold",))
    _set_node(glow, ("Strength",), 0.30 if mode == "day" else 0.55, ("mix",))
    _set_node(glow, ("Size",), 0.55 if mode == "day" else 0.62, ("size",))
    _set_node(glow, ("Saturation",), 1.0)
    _set_node(glow, ("Smoothness",), 0.2)
    try:
        glow.quality = "HIGH"
    except Exception:
        pass

    # 2) tight bloom on emissive sources (bulbs, tree lights, candles, windows, furnace flame)
    for gt in ("BLOOM", "FOG_GLOW"):
        try:
            bloom.glare_type = gt
            break
        except Exception:
            continue
    _set_node(bloom, ("Threshold",), 1.6 if mode == "day" else 1.1, ("threshold",))
    _set_node(bloom, ("Strength",), 0.35 if mode == "day" else 0.65, ("mix",))
    _set_node(bloom, ("Size",), 0.35 if mode == "day" else 0.42, ("size",))
    _set_node(bloom, ("Saturation",), 1.0)
    _set_node(bloom, ("Smoothness",), 0.3)
    try:
        bloom.quality = "HIGH"
    except Exception:
        pass

    # 3) colour grading (AgX output passes through a split-tone lift/gamma/gain balance)
    g = GRADES.get(mode, GRADES["day"])
    try:
        grade.correction_method = "LIFT_GAMMA_GAIN"
    except Exception:
        pass
    for key in ("lift", "gamma", "gain"):
        val = g[key]
        ok = _set_node(grade, (key.capitalize(), key.upper(), key), val)
        if not ok:
            try:
                setattr(grade, key, val)
            except Exception:
                pass

    nt.links.new(rl.outputs["Image"], glow.inputs["Image"])
    nt.links.new(glow.outputs["Image"], bloom.inputs["Image"])
    nt.links.new(bloom.outputs["Image"], grade.inputs["Image"])
    nt.links.new(grade.outputs["Image"], comp.inputs["Image"])
