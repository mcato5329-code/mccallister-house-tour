"""Volumetric light (dust / haze) and planar reflection probes.

build_volumes(mode) adds:
  * low-density volume-scatter boxes in the tall / single-storey rooms and in the attic, so
    window light, chandeliers, tree lights and the fireplace throw soft shafts (volumetric light);
  * a thin outdoor haze box in the Christmas version, so the facade washes, lamp posts and strings
    glow in the air;
  * EEVEE planar reflection probes on the polished floors (foyer, living, dining, upper hall).
    In Cycles the floor reflections come from the polished floor materials (see mats.py _POLISH).
"""
import bpy

from . import config as C
from .kit import mesh_obj, _box_verts, _BOX_FACES, _link

VOL_COL = "Volumes"
PROBE_COL = "Probes"

# global switch (set to False before build_scene for a render without any volumes)
VOLUMETRICS = True


def _vol_mat(name, density, aniso=0.55, color=(1.0, 1.0, 1.0)):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    sc = nt.nodes.new("ShaderNodeVolumeScatter")
    sc.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    sc.inputs["Density"].default_value = density
    sc.inputs["Anisotropy"].default_value = aniso
    nt.links.new(sc.outputs[0], out.inputs["Volume"])
    return m


def _vol_box(name, x0, x1, y0, y1, z0, z1, mat):
    ob = mesh_obj(name, _box_verts(x0, x1, y0, y1, z0, z1), _BOX_FACES, mat, col=VOL_COL)
    ob.display_type = "WIRE"
    return ob


def _plane_probe(name, loc, size_x=6.0, size_y=5.0):
    try:
        lp = bpy.data.lightprobes.new(name, "PLANE")
    except Exception:
        return None
    try:
        lp.size_x = size_x
        lp.size_y = size_y
        lp.influence_distance = 0.25
        lp.falloff = 0.2
        lp.use_data_display = False
    except Exception:
        pass
    col = bpy.data.collections.get(PROBE_COL)
    if col is None:
        col = bpy.data.collections.new(PROBE_COL)
        bpy.context.scene.collection.children.link(col)
    ob = bpy.data.objects.new(name, lp)
    ob.location = loc
    col.objects.link(ob)
    return ob


def build_volumes(mode):
    """Add volumetric light boxes and planar reflection probes. Returns a small info dict."""
    if not VOLUMETRICS:
        return {"volumes": 0, "probes": 0}
    x = mode == "christmas"
    # name, (x0, x1, y0, y1, z0, z1), density day, density christmas
    rooms = [
        ("vol_foyer", (-2.55, 2.55, C.IY0 + 0.02, 2.86, 0.05, 6.50), 0.006, 0.013),       # two-storey foyer + stair void
        ("vol_living", (-8.74, -2.76, C.IY0 + 0.02, 0.32, 0.05, 3.28), 0.008, 0.016),     # fireplace + tree
        ("vol_dining", (2.76, 8.74, C.IY0 + 0.02, 0.32, 0.05, 3.28), 0.008, 0.016),       # chandelier + tree
        ("vol_hall2", (-2.55, 2.55, 2.94, 4.76, 3.62, 6.55), 0.006, 0.012),               # upper landing under the roof light
        ("vol_attic", (C.ATT_X0 + 0.05, C.ATT_X1 - 0.05, C.ATT_Y0 + 0.05, C.ATT_Y1 - 0.05, C.ATTIC + 0.06, 10.4),
         0.007, 0.011),                                                                   # rafters + fairy lights
    ]
    n = 0
    for name, (x0, x1, y0, y1, z0, z1), d_day, d_xmas in rooms:
        dens = d_xmas if x else d_day
        mat = _vol_mat("vol_" + name, dens, aniso=0.55, color=(1.0, 0.99, 0.97) if x else (1.0, 1.0, 1.0))
        _vol_box(name, x0, x1, y0, y1, z0, z1, mat)
        n += 1
    if x:
        # outdoor night haze: makes the facade wash, lamp posts and the roof strings glow
        mat = _vol_mat("vol_outside", 0.0022, aniso=0.6, color=(0.92, 0.95, 1.0))
        _vol_box("vol_outside", -18.0, 18.0, -22.0, 10.0, -0.05, 16.0, mat)
        n += 1
    # planar reflection probes for the polished floors
    p = 0
    for nm, loc, sx, sy in (("probe_foyer", (0.0, -2.85, 0.035), 5.2, 4.8),
                            ("probe_living", (-5.8, -2.2, 0.035), 6.0, 5.0),
                            ("probe_dining", (5.8, -2.2, 0.035), 6.0, 5.0),
                            ("probe_hall2", (0.0, 3.9, 3.615), 5.2, 1.9)):
        if _plane_probe(nm, loc, sx, sy) is not None:
            p += 1
    return {"volumes": n, "probes": p}
