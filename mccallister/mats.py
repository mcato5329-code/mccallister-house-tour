"""Procedural PBR materials. No external textures: every material is built from Blender shader nodes."""
import bpy

M = {}


def hex2lin(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1.0)


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    return m, nt, b


def _setb(b, **kw):
    names = {"rough": "Roughness", "metal": "Metallic", "spec": "Specular IOR Level", "coat": "Coat Weight",
             "trans": "Transmission Weight", "emit": "Emission Strength", "alpha": "Alpha", "ior": "IOR",
             "sheen": "Sheen Weight", "aniso": "Anisotropic"}
    for k, v in kw.items():
        key = names.get(k, k)
        if key in b.inputs:
            b.inputs[key].default_value = v


def _node(nt, typ, **props):
    n = nt.nodes.new(typ)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def _link(nt, a, b):
    nt.links.new(a, b)


def simple(name, color, rough=0.5, metal=0.0, **kw):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = hex2lin(color) if isinstance(color, str) else color
    _setb(b, rough=rough, metal=metal, **kw)
    M[name] = m
    return m


def emission(name, color, strength=10.0, base="#000000"):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = hex2lin(base)
    b.inputs["Emission Color"].default_value = hex2lin(color)
    b.inputs["Emission Strength"].default_value = strength
    _setb(b, rough=0.4)
    M[name] = m
    return m


def glass_arch(name="glass"):
    """Glass that lets shadow rays pass, so daylight enters the rooms."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = _node(nt, "ShaderNodeOutputMaterial")
    mix = _node(nt, "ShaderNodeMixShader")
    lp = _node(nt, "ShaderNodeLightPath")
    tr = _node(nt, "ShaderNodeBsdfTransparent")
    gl = _node(nt, "ShaderNodeBsdfGlass")
    gl.inputs["Color"].default_value = (0.88, 0.93, 0.95, 1)
    gl.inputs["Roughness"].default_value = 0.0
    gl.inputs["IOR"].default_value = 1.45
    _link(nt, lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    _link(nt, gl.outputs[0], mix.inputs[1])
    _link(nt, tr.outputs[0], mix.inputs[2])
    _link(nt, mix.outputs[0], out.inputs["Surface"])
    M[name] = m
    return m


def brick(name, c1, c2, mortar, rough=0.88, bw=0.235, rh=0.078, ms=0.009):
    m, nt, b = _new(name)
    tc = _node(nt, "ShaderNodeTexCoord")
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    _link(nt, tc.outputs["Object"], sep.inputs["Vector"])
    add = _node(nt, "ShaderNodeMath")
    add.operation = "ADD"
    _link(nt, sep.outputs["X"], add.inputs[0])
    _link(nt, sep.outputs["Y"], add.inputs[1])
    comb = _node(nt, "ShaderNodeCombineXYZ")
    _link(nt, add.outputs[0], comb.inputs["X"])
    _link(nt, sep.outputs["Z"], comb.inputs["Y"])
    br = _node(nt, "ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = hex2lin(c1)
    br.inputs["Color2"].default_value = hex2lin(c2)
    br.inputs["Mortar"].default_value = hex2lin(mortar)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Mortar Size"].default_value = ms
    br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Bias"].default_value = 0.0
    _link(nt, comb.outputs[0], br.inputs["Vector"])
    nz = _node(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 5.0
    _link(nt, comb.outputs[0], nz.inputs["Vector"])
    ramp = _node(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.55, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    _link(nt, nz.outputs["Fac"], ramp.inputs["Fac"])
    mix = _node(nt, "ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs["Fac"].default_value = 1.0
    _link(nt, br.outputs["Color"], mix.inputs["Color1"])
    _link(nt, ramp.outputs["Color"], mix.inputs["Color2"])
    _link(nt, mix.outputs["Color"], b.inputs["Base Color"])
    inv = _node(nt, "ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    _link(nt, br.outputs["Fac"], inv.inputs[1])
    bump = _node(nt, "ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.012
    _link(nt, inv.outputs[0], bump.inputs["Height"])
    _link(nt, bump.outputs["Normal"], b.inputs["Normal"])
    _setb(b, rough=rough)
    M[name] = m
    return m


def noisy(name, c1, c2, rough=0.6, scale=8.0, detail=5.0, bump=0.0, bump_scale=40.0, stretch=(1, 1, 1),
          distortion=0.0, coat=0.0, metal=0.0, ramp_lo=0.35, ramp_hi=0.7):
    m, nt, b = _new(name)
    tc = _node(nt, "ShaderNodeTexCoord")
    mp = _node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    _link(nt, tc.outputs["Object"], mp.inputs["Vector"])
    nz = _node(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Distortion"].default_value = distortion
    _link(nt, mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = _node(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = ramp_lo
    ramp.color_ramp.elements[0].color = hex2lin(c1)
    ramp.color_ramp.elements[1].position = ramp_hi
    ramp.color_ramp.elements[1].color = hex2lin(c2)
    _link(nt, nz.outputs["Fac"], ramp.inputs["Fac"])
    _link(nt, ramp.outputs["Color"], b.inputs["Base Color"])
    if bump > 0:
        nz2 = _node(nt, "ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = bump_scale
        nz2.inputs["Detail"].default_value = 4.0
        _link(nt, tc.outputs["Object"], nz2.inputs["Vector"])
        bp = _node(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        _link(nt, nz2.outputs["Fac"], bp.inputs["Height"])
        _link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    _setb(b, rough=rough, metal=metal, coat=coat)
    M[name] = m
    return m


def tiles(name, c1, c2, grout, bw=0.3, rh=0.3, rough=0.25, mortar=0.006):
    """Square tiles, optionally checkerboard (c1, c2 as hex)."""
    m, nt, b = _new(name)
    tc = _node(nt, "ShaderNodeTexCoord")
    br = _node(nt, "ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = hex2lin(c1)
    br.inputs["Color2"].default_value = hex2lin(c2)
    br.inputs["Mortar"].default_value = hex2lin(grout)
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Mortar Size"].default_value = mortar
    _link(nt, tc.outputs["Object"], br.inputs["Vector"])
    _link(nt, br.outputs["Color"], b.inputs["Base Color"])
    bp = _node(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.005
    inv = _node(nt, "ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    _link(nt, br.outputs["Fac"], inv.inputs[1])
    _link(nt, inv.outputs[0], bp.inputs["Height"])
    _link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    _setb(b, rough=rough)
    M[name] = m
    return m


def stripes(name, c1, c2, width=0.11, rough=0.85, axis="X"):
    """Wallpaper stripes running vertically (axis = direction across the stripes)."""
    m, nt, b = _new(name)
    tc = _node(nt, "ShaderNodeTexCoord")
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    _link(nt, tc.outputs["Object"], sep.inputs["Vector"])
    add = _node(nt, "ShaderNodeMath")
    add.operation = "ADD"
    _link(nt, sep.outputs["X"], add.inputs[0])
    _link(nt, sep.outputs["Y"], add.inputs[1])
    comb = _node(nt, "ShaderNodeCombineXYZ")
    _link(nt, add.outputs[0], comb.inputs["X"])
    _link(nt, sep.outputs["Z"], comb.inputs["Y"])
    mp = _node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / width, 1.0, 1.0)
    _link(nt, comb.outputs[0], mp.inputs["Vector"])
    wv = _node(nt, "ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.wave_profile = "SIN"
    wv.inputs["Scale"].default_value = 0.5
    wv.inputs["Distortion"].default_value = 0.0
    _link(nt, mp.outputs["Vector"], wv.inputs["Vector"])
    ramp = _node(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = hex2lin(c1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = hex2lin(c2)
    _link(nt, wv.outputs["Fac"], ramp.inputs["Fac"])
    _link(nt, ramp.outputs["Color"], b.inputs["Base Color"])
    _setb(b, rough=rough)
    M[name] = m
    return m


def marble(name, c1="#f1efe9", c2="#b9b3aa", rough=0.12, scale=2.2, distortion=1.6, coat=0.4):
    return noisy(name, c1, c2, rough=rough, scale=scale, detail=8.0, distortion=distortion, coat=coat,
                 ramp_lo=0.45, ramp_hi=0.62)


def build_materials():
    M.clear()
    # ---------- exterior ----------
    brick("brick", "#8f4030", "#73301f", "#c8bca8")
    brick("brick_dark", "#5f2a20", "#4a2018", "#9d9488")
    simple("trim_white", "#f1ede2", rough=0.45)
    simple("shutter_black", "#15181c", rough=0.5)
    simple("door_dark", "#2b1512", rough=0.35, coat=0.2)
    simple("door_green", "#233a2b", rough=0.4, coat=0.2)
    noisy("roof_slate", "#3e4247", "#565b61", rough=0.75, scale=25.0, bump=0.4, bump_scale=30.0)
    noisy("roof_snow", "#e8edf2", "#ffffff", rough=0.55, scale=6.0, bump=0.25, bump_scale=14.0)
    noisy("snow", "#dfe6ee", "#ffffff", rough=0.6, scale=2.5, detail=6.0, bump=0.35, bump_scale=45.0)
    noisy("grass", "#3c5a2b", "#5f7d3a", rough=0.95, scale=3.0, detail=6.0, bump=0.6, bump_scale=90.0)
    noisy("lawn_winter", "#8d9486", "#b9bfae", rough=0.95, scale=3.0, bump=0.5, bump_scale=90.0)
    noisy("hedge", "#1f3a20", "#355a2e", rough=0.95, scale=9.0, detail=6.0, bump=0.9, bump_scale=70.0)
    noisy("hedge_snow", "#dfe8e0", "#ffffff", rough=0.7, scale=8.0, bump=0.7, bump_scale=60.0)
    noisy("bark", "#3a2c22", "#5b4636", rough=0.95, scale=14.0, bump=1.0, bump_scale=30.0, stretch=(4, 4, 0.5))
    noisy("leaf_green", "#2e4a24", "#5a7a35", rough=0.9, scale=10.0, detail=4.0, bump=0.5, bump_scale=40.0)
    noisy("pine", "#16301c", "#2b5230", rough=0.9, scale=16.0, bump=0.8, bump_scale=50.0)
    noisy("pine_snow", "#cfd9d2", "#ffffff", rough=0.8, scale=10.0, bump=0.6)
    noisy("asphalt", "#2b2d30", "#3d4044", rough=0.9, scale=12.0, bump=0.3, bump_scale=120.0)
    noisy("paver", "#6c675e", "#8d877c", rough=0.85, scale=7.0, bump=0.4, bump_scale=60.0)
    noisy("stone_step", "#9a958a", "#c0bbae", rough=0.8, scale=6.0, bump=0.3)
    noisy("concrete", "#6f6e6a", "#8e8d88", rough=0.9, scale=4.0, detail=6.0, bump=0.35, bump_scale=30.0)
    simple("iron_black", "#15161a", rough=0.45, metal=0.8)
    simple("brass", "#c9a24a", rough=0.28, metal=1.0)
    simple("bronze", "#6e5634", rough=0.4, metal=0.9)
    simple("steel", "#b8bcc0", rough=0.3, metal=1.0)
    simple("copper", "#b06a3e", rough=0.35, metal=1.0)
    simple("porcelain", "#f3f4f2", rough=0.12, coat=0.5)
    # ---------- glass ----------
    glass_arch("glass")
    simple("mirror", "#d9dde0", rough=0.03, metal=1.0)
    # ---------- floors ----------
    noisy("wood_floor", "#7a4d28", "#a06a3a", rough=0.42, scale=5.0, detail=8.0, stretch=(14, 1.5, 1), bump=0.12,
          bump_scale=120.0)
    noisy("wood_floor_dark", "#4a2c17", "#6e4424", rough=0.45, scale=5.0, detail=8.0, stretch=(14, 1.5, 1), bump=0.12,
          bump_scale=120.0)
    tiles("marble_checker", "#efede7", "#2f3134", "#b9b6ae", bw=0.62, rh=0.62, rough=0.14, mortar=0.004)
    tiles("kitchen_tile", "#d9d2c3", "#c9c1b0", "#a79f8f", bw=0.38, rh=0.38, rough=0.35)
    tiles("bath_tile_white", "#f0f1ee", "#e6e8e4", "#c2c5c0", bw=0.2, rh=0.2, rough=0.2)
    tiles("subway_tile", "#ecebe4", "#e2e0d8", "#b9b6ad", bw=0.15, rh=0.075, rough=0.18, mortar=0.004)
    tiles("bath_tile_check", "#f1f1ee", "#3a4a58", "#c5c5c0", bw=0.2, rh=0.2, rough=0.2)
    noisy("carpet_red", "#6e1f22", "#8a2b2c", rough=1.0, scale=30.0, bump=0.5, bump_scale=220.0)
    noisy("carpet_blue", "#26364f", "#34496a", rough=1.0, scale=30.0, bump=0.5, bump_scale=220.0)
    noisy("carpet_cream", "#c9b99a", "#e0d3b8", rough=1.0, scale=30.0, detail=8.0, bump=0.5, bump_scale=220.0)
    noisy("runner_red", "#7c2023", "#a13636", rough=1.0, scale=30.0, bump=0.5, bump_scale=200.0)
    noisy("rug_oriental", "#7a2420", "#c9a35a", rough=1.0, scale=5.0, detail=10.0, distortion=1.0, bump=0.4,
          bump_scale=220.0, ramp_lo=0.42, ramp_hi=0.58)
    # ---------- walls ----------
    simple("plaster_cream", "#e8dfcc", rough=0.9)
    simple("plaster_white", "#f3f0e8", rough=0.9)
    simple("plaster_sage", "#b9c2ae", rough=0.9)
    stripes("wall_living", "#cdb98f", "#dccba6", width=0.16, rough=0.85)
    stripes("wall_dining", "#7b2528", "#94353a", width=0.13, rough=0.85)
    stripes("wall_master", "#9aafc1", "#b3c5d3", width=0.14, rough=0.85)
    stripes("wall_bed2", "#27354c", "#31425e", width=0.16, rough=0.85)
    stripes("wall_bed3", "#d6a9ad", "#ebc9c8", width=0.14, rough=0.85)
    stripes("wall_den", "#3f5a3e", "#4a6847", width=0.15, rough=0.85)
    simple("wall_kitchen", "#ece4cf", rough=0.85)
    stripes("wall_foyer", "#d8cfb6", "#e6dec8", width=0.22, rough=0.85)
    stripes("wall_attic", "#d9c7a2", "#e6d7b8", width=0.18, rough=0.9)
    noisy("attic_wood", "#8a6238", "#ad8250", rough=0.6, scale=5.0, stretch=(1.5, 12, 1), bump=0.2)
    simple("wall_bath", "#e9ebe6", rough=0.5)
    noisy("basement_wall", "#7c7a74", "#9a978f", rough=0.92, scale=2.5, detail=7.0, bump=0.4, bump_scale=22.0)
    noisy("basement_floor", "#5d5c58", "#7a7974", rough=0.85, scale=2.2, detail=7.0, bump=0.25, bump_scale=30.0)
    # ---------- wood / furniture ----------
    noisy("wood_walnut", "#4e3220", "#6f4a2c", rough=0.35, scale=6.0, detail=7.0, stretch=(1.2, 12, 1.2), bump=0.08,
          coat=0.15)
    noisy("wood_mahogany", "#3d1c14", "#5e2c1e", rough=0.3, scale=6.0, detail=7.0, stretch=(12, 1.2, 1.2), bump=0.08,
          coat=0.2)
    noisy("wood_oak", "#9a6c3c", "#bb8a52", rough=0.45, scale=6.0, detail=6.0, stretch=(1.2, 12, 1.2), bump=0.08)
    noisy("wood_painted_cream", "#e3d9c1", "#efe7d3", rough=0.5, scale=8.0, detail=4.0, bump=0.05)
    noisy("wood_painted_sage", "#93a48d", "#a9b8a2", rough=0.5, scale=8.0, detail=4.0, bump=0.05)
    noisy("wood_painted_navy", "#2c3e57", "#3a4f6c", rough=0.5, scale=8.0, detail=4.0, bump=0.05)
    simple("black_glass", "#0c0d0f", rough=0.08, coat=0.5)
    simple("tv_screen", "#1d232a", rough=0.1, coat=0.4)
    simple("piano_black", "#0b0b0d", rough=0.06, coat=1.0, spec=0.6)
    # ---------- metals / appliances ----------
    simple("steel_brushed", "#aeb2b5", rough=0.38, metal=1.0)
    simple("appliance_white", "#ecece8", rough=0.3, coat=0.3)
    simple("range_black", "#1a1b1d", rough=0.35)
    simple("chrome", "#d4d8dc", rough=0.08, metal=1.0)
    # ---------- fabrics ----------
    simple("sofa_burgundy", "#6d2226", rough=0.92)
    simple("sofa_forest", "#294a35", rough=0.92)
    simple("sofa_cream", "#d6c7a8", rough=0.92)
    simple("sofa_navy", "#25344d", rough=0.92)
    simple("leather_brown", "#5a3520", rough=0.45)
    simple("linen_white", "#f1ece0", rough=0.95)
    simple("curtain_gold", "#b48c47", rough=0.9)
    simple("curtain_red", "#7c2427", rough=0.9)
    simple("curtain_blue", "#4a6485", rough=0.9)
    simple("curtain_green", "#44614a", rough=0.9)
    simple("bed_blue", "#3a5a84", rough=0.95)
    simple("bed_rose", "#c78d96", rough=0.95)
    simple("bed_green", "#56705a", rough=0.95)
    simple("quilt_patch", "#b0613a", rough=0.95)
    simple("pillow_cream", "#e8dcc4", rough=0.95)
    simple("pillow_red", "#8d2a2b", rough=0.95)
    simple("towel", "#e9e4d8", rough=0.98)
    # ---------- decor / misc ----------
    granite("granite", "#4a4a4c", "#8f8a84")
    granite("granite_light", "#b8b3aa", "#e4e0d8")
    marble("marble_white", "#f3f1ec", "#c3bdb2")
    simple("paper", "#efe7d2", rough=0.8)
    simple("book_red", "#7c2a26", rough=0.7)
    simple("book_green", "#2f5238", rough=0.7)
    simple("book_navy", "#23375a", rough=0.7)
    simple("book_gold", "#a5813f", rough=0.7)
    simple("book_cream", "#d8c9a5", rough=0.7)
    simple("book_brown", "#5b3a26", rough=0.7)
    simple("book_teal", "#2e5e63", rough=0.7)
    simple("plant_green", "#2f5a30", rough=0.8)
    simple("terracotta", "#a35a3a", rough=0.8)
    simple("pot_white", "#e9e6dd", rough=0.4)
    simple("toy_red", "#b23a32", rough=0.5)
    simple("toy_blue", "#2f5a9a", rough=0.5)
    simple("toy_yellow", "#d6a83a", rough=0.5)
    simple("toy_green", "#3f8a4a", rough=0.5)
    simple("toy_wood", "#c79a5c", rough=0.6)
    simple("china", "#f4f1e8", rough=0.12, coat=0.4)
    simple("candle_wax", "#f0e6c8", rough=0.5)
    simple("wax_red", "#a3282a", rough=0.5)
    simple("cardboard", "#b08a5c", rough=0.9)
    # ---------- emissive ----------
    emission("bulb_warm", "#ffb45e", 30.0, base="#ffd9a0")
    emission("bulb_amber", "#ff9a3c", 20.0, base="#ffc070")
    emission("bulb_white", "#fff1dc", 18.0, base="#fff1dc")
    emission("bulb_cool", "#dfe8ff", 10.0, base="#dfe8ff")
    emission("bulb_red", "#ff3a2a", 14.0, base="#ff5040")
    emission("bulb_green", "#3aff6a", 12.0, base="#40ff70")
    emission("bulb_blue", "#3a7aff", 14.0, base="#4080ff")
    emission("bulb_gold", "#ffd27a", 22.0, base="#ffd27a")
    emission("lamp_shade", "#ffd9a8", 3.0, base="#f0e0c0")
    emission("lamp_shade_soft", "#fff0d8", 2.0, base="#f0e6d0")
    emission("fire_glow", "#ff7a2a", 18.0, base="#3a1a0a")
    emission("fire_ember", "#ff4a1a", 6.0, base="#2a0e06")
    emission("star_gold", "#ffd36a", 12.0, base="#ffd36a")
    emission("sky_glow_window", "#ffcf8a", 5.0, base="#ffcf8a")
    emission("furnace_flame", "#4a9aff", 14.0, base="#1a3a6a")
    simple("furnace_metal", "#8a8f94", rough=0.45, metal=0.6)
    simple("duct_metal", "#a8adb2", rough=0.4, metal=0.7)
    simple("black_plastic", "#121316", rough=0.5)
    simple("hose_yellow", "#c9a13a", rough=0.6)
    add_pbr_detail()
    return M


# ------------------------------------------------------------------------------------------------
# procedural PBR detail pass + polished (reflective) floors
# ------------------------------------------------------------------------------------------------
_FINE_BUMP = {
    # kind: (material names, noise scale, bump strength, bump distance, roughness variation, sheen)
    "plaster": (["plaster_cream", "trim_white", "wall_kitchen", "wall_bath", "wood_painted_cream",
                 "wood_painted_sage", "wood_painted_navy"], 26.0, 0.06, 0.008, 0.05, 0.0),
    "wallpaper": (["wall_living", "wall_dining", "wall_master", "wall_bed2", "wall_bed3", "wall_den",
                   "wall_foyer", "wall_attic"], 45.0, 0.05, 0.006, 0.04, 0.0),
    "fabric": (["sofa_burgundy", "sofa_forest", "sofa_cream", "sofa_navy", "linen_white", "curtain_gold",
                "curtain_red", "curtain_blue", "curtain_green", "bed_blue", "bed_rose", "bed_green",
                "quilt_patch", "pillow_cream", "pillow_red", "towel"], 160.0, 0.35, 0.004, 0.05, 0.25),
    "leather": (["leather_brown"], 90.0, 0.25, 0.006, 0.08, 0.0),
    "timber": (["attic_wood", "wood_walnut", "wood_mahogany", "wood_oak", "wood_floor", "wood_floor_dark"],
               70.0, 0.10, 0.006, 0.06, 0.0),
    "metal": (["steel_brushed", "chrome", "duct_metal", "furnace_metal"], 220.0, 0.05, 0.003, 0.05, 0.0),
}

# floors and counters get a low-roughness coat so they mirror the room (planar reflections in Cycles)
_POLISH = {
    "marble_checker": (0.045, 0.70), "kitchen_tile": (0.10, 0.45), "bath_tile_white": (0.08, 0.50),
    "bath_tile_check": (0.08, 0.50), "subway_tile": (0.07, 0.50), "wood_floor": (0.17, 0.40),
    "wood_floor_dark": (0.18, 0.40), "granite": (0.14, 0.40), "granite_light": (0.14, 0.40),
    "piano_black": (0.04, 1.0), "china": (0.08, 0.55),
}


def _add_fine_bump(nt, b, scale, strength, distance, rough_var, sheen):
    tc = None
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeTexCoord":
            tc = n
            break
    if tc is None:
        tc = _node(nt, "ShaderNodeTexCoord")
    nz = _node(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    _link(nt, tc.outputs["Object"], nz.inputs["Vector"])
    if not b.inputs["Normal"].is_linked:
        bp = _node(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        bp.inputs["Distance"].default_value = distance
        _link(nt, nz.outputs["Fac"], bp.inputs["Height"])
        _link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    if rough_var > 0 and not b.inputs["Roughness"].is_linked:
        base = b.inputs["Roughness"].default_value
        mr = _node(nt, "ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.0, base - rough_var)
        mr.inputs["To Max"].default_value = min(1.0, base + rough_var)
        _link(nt, nz.outputs["Fac"], mr.inputs["Value"])
        _link(nt, mr.outputs["Result"], b.inputs["Roughness"])
    if sheen > 0 and "Sheen Weight" in b.inputs and not b.inputs["Sheen Weight"].is_linked:
        b.inputs["Sheen Weight"].default_value = sheen


def add_pbr_detail():
    """Second procedural PBR layer: micro bump, roughness break-up, fabric sheen and polished floors."""
    done = 0
    for names, scale, strength, distance, rvar, sheen in _FINE_BUMP.values():
        for nm in names:
            mat = M.get(nm)
            if mat is None or not mat.use_nodes:
                continue
            nt = mat.node_tree
            b = nt.nodes.get("Principled BSDF")
            if b is None:
                continue
            _add_fine_bump(nt, b, scale, strength, distance, rvar, sheen)
            done += 1
    for nm, (rough, coat) in _POLISH.items():
        mat = M.get(nm)
        if mat is None or not mat.use_nodes:
            continue
        b = mat.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        _setb(b, rough=rough, coat=coat)
        done += 1
    return done


def granite(name, c1, c2):
    return noisy(name, c1, c2, rough=0.22, scale=70.0, detail=3.0, ramp_lo=0.42, ramp_hi=0.6, bump=0.05,
                 bump_scale=200.0, coat=0.2)
