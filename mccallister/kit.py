"""Low-level mesh helpers. Everything is created in world coordinates (object origin at 0,0,0)."""
import bpy
import hashlib
import math

_cols = {}


def get_col(name):
    if name in _cols:
        return _cols[name]
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    _cols[name] = c
    return c


def reset_cols():
    _cols.clear()


def _link(ob, col):
    get_col(col).objects.link(ob)


INSTANCE_STATS = {"objects": 0, "unique": 0, "instanced": 0}
_MESH_CACHE = {}


def reset_instancing():
    """Clear the shared-mesh cache and counters (call once per scene build)."""
    _MESH_CACHE.clear()
    INSTANCE_STATS["objects"] = 0
    INSTANCE_STATS["unique"] = 0
    INSTANCE_STATS["instanced"] = 0


def mesh_obj(name, verts, faces, mat=None, col="Architecture", smooth=False):
    """Create a mesh object in a collection.

    Procedural instancing: the mesh is moved to a local origin (object location = its minimum
    corner). If an identical mesh (same local geometry, material and smooth flag) already exists,
    the new object links the existing mesh datablock instead of building a new one. Blender and
    Cycles then treat the repeats as instances: one mesh in memory, many objects.
    """
    key = None
    loc = (0.0, 0.0, 0.0)
    if verts:
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        zs = [v[2] for v in verts]
        mn = (min(xs), min(ys), min(zs))
        loc = (round(mn[0], 5), round(mn[1], 5), round(mn[2], 5))
        sig = [mat.name if mat is not None else "", smooth]
        for (x, y, z) in verts:
            sig.append(round(x - mn[0], 4))
            sig.append(round(y - mn[1], 4))
            sig.append(round(z - mn[2], 4))
        for f in faces:
            sig.append(f)
        key = hashlib.md5(repr(sig).encode("utf-8")).hexdigest()
    if key is not None and key in _MESH_CACHE:
        me = _MESH_CACHE[key]
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        _link(ob, col)
        INSTANCE_STATS["objects"] += 1
        INSTANCE_STATS["instanced"] += 1
        return ob
    me = bpy.data.meshes.new(name)
    if verts:
        lv = [(v[0] - loc[0], v[1] - loc[1], v[2] - loc[2]) for v in verts]
        me.from_pydata(lv, [], faces)
    else:
        me.from_pydata([], [], [])
    me.update()
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    _link(ob, col)
    INSTANCE_STATS["objects"] += 1
    INSTANCE_STATS["unique"] += 1
    if key is not None:
        _MESH_CACHE[key] = me
    return ob


_BOX_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _box_verts(x0, x1, y0, y1, z0, z1):
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]


def box(name, x0, x1, y0, y1, z0, z1, mat, col="Architecture", bevel=0.0, seg=2):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    if z1 < z0:
        z0, z1 = z1, z0
    ob = mesh_obj(name, _box_verts(x0, x1, y0, y1, z0, z1), _BOX_FACES, mat, col)
    if bevel > 0:
        m = ob.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = seg
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(40)
    return ob


def mbox(name, bounds, mat, col="Architecture", smooth=False):
    """Many axis-aligned boxes in one mesh. bounds: [(x0,x1,y0,y1,z0,z1), ...]"""
    verts, faces = [], []
    for (x0, x1, y0, y1, z0, z1) in bounds:
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if z1 < z0:
            z0, z1 = z1, z0
        if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
            continue
        o = len(verts)
        verts += _box_verts(x0, x1, y0, y1, z0, z1)
        faces += [tuple(i + o for i in f) for f in _BOX_FACES]
    return mesh_obj(name, verts, faces, mat, col, smooth=smooth)


def wall(name, axis, pos, a0, a1, z0, z1, t, mat, openings=(), col="Architecture"):
    """Wall with rectangular openings.
    axis 'X': runs along X at y=pos.  axis 'Y': runs along Y at x=pos.
    openings: (a0, a1, z0, z1) in the along-wall coordinate. Openings may overlap along the
    wall (a door with a window above it, for example): the wall is split into a grid of
    slabs so the solid parts around and between the openings stay correct.
    """
    ops = []
    for (oa, ob, oz0, oz1) in openings:
        oa, ob = max(a0, min(oa, ob)), min(a1, max(oa, ob))
        cz0, cz1 = max(z0, oz0), min(z1, oz1)
        if ob > oa + 1e-6 and cz1 > cz0 + 1e-6:
            ops.append((oa, ob, cz0, cz1))
    xs = sorted(set([a0, a1] + [v for o in ops for v in (o[0], o[1])]))
    h = t / 2.0
    spans = []
    for xa, xb in zip(xs, xs[1:]):
        if xb - xa < 1e-6:
            continue
        cuts = sorted((o[2], o[3]) for o in ops if o[0] <= xa + 1e-9 and o[1] >= xb - 1e-9)
        cur = z0
        for (cz0, cz1) in cuts:
            if cz0 > cur + 1e-6:
                spans.append((xa, xb, cur, cz0))
            cur = max(cur, cz1)
        if cur < z1 - 1e-6:
            spans.append((xa, xb, cur, z1))
    bnds = []
    for (xa, xb, bz0, bz1) in spans:
        if axis == "X":
            bnds.append((xa, xb, pos - h, pos + h, bz0, bz1))
        else:
            bnds.append((pos - h, pos + h, xa, xb, bz0, bz1))
    if not bnds:
        return None
    return mbox(name, bnds, mat, col)


def slab(name, x0, x1, y0, y1, z0, z1, mat, holes=(), col="Architecture"):
    """Horizontal slab with rectangular holes (x0,x1,y0,y1)."""
    xs = sorted(set([x0, x1] + [min(max(h[0], x0), x1) for h in holes] + [min(max(h[1], x0), x1) for h in holes]))
    ys = sorted(set([y0, y1] + [min(max(h[2], y0), y1) for h in holes] + [min(max(h[3], y0), y1) for h in holes]))
    bnds = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx0, cx1, cy0, cy1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if cx1 - cx0 < 1e-6 or cy1 - cy0 < 1e-6:
                continue
            inside = False
            for h in holes:
                if cx0 >= h[0] - 1e-6 and cx1 <= h[1] + 1e-6 and cy0 >= h[2] - 1e-6 and cy1 <= h[3] + 1e-6:
                    inside = True
                    break
            if not inside:
                bnds.append((cx0, cx1, cy0, cy1, z0, z1))
    return mbox(name, bnds, mat, col)


def cylinder(name, cx, cy, z0, z1, r, mat, col="Furniture", segs=24, r_top=None, smooth=False):
    if r_top is None:
        r_top = r
    verts, faces = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
        verts.append((cx + r_top * math.cos(a), cy + r_top * math.sin(a), z1))
    for i in range(segs):
        a = 2 * i
        b = 2 * ((i + 1) % segs)
        faces.append((a, b, b + 1, a + 1))
    faces.append(tuple(2 * i for i in range(segs))[::-1])
    faces.append(tuple(2 * i + 1 for i in range(segs)))
    return mesh_obj(name, verts, faces, mat, col, smooth=smooth)


def ellipsoid(name, cx, cy, cz, rx, ry, rz, mat, col="Furniture", segs=24, rings=12, smooth=True):
    verts, faces = [], []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((cx + rx * math.sin(phi) * math.cos(th),
                          cy + ry * math.sin(phi) * math.sin(th),
                          cz + rz * math.cos(phi)))
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            c = (j + 1) * segs + (i + 1) % segs
            d = (j + 1) * segs + i
            if j == 0:
                faces.append((a, c, d))
            elif j == rings - 1:
                faces.append((a, b, d))
            else:
                faces.append((a, b, c, d))
    return mesh_obj(name, verts, faces, mat, col, smooth=smooth)


def torus(name, center, R, r, mat, col="Furniture", axis="Y", segs=36, rsegs=10):
    cx, cy, cz = center
    verts, faces = [], []
    for i in range(segs):
        u = 2 * math.pi * i / segs
        for j in range(rsegs):
            v = 2 * math.pi * j / rsegs
            rr = R + r * math.cos(v)
            if axis == "Y":
                verts.append((cx + rr * math.cos(u), cy + r * math.sin(v), cz + rr * math.sin(u)))
            elif axis == "X":
                verts.append((cx + r * math.sin(v), cy + rr * math.cos(u), cz + rr * math.sin(u)))
            else:
                verts.append((cx + rr * math.cos(u), cy + rr * math.sin(u), cz + r * math.sin(v)))
    for i in range(segs):
        for j in range(rsegs):
            a = i * rsegs + j
            b = i * rsegs + (j + 1) % rsegs
            c = ((i + 1) % segs) * rsegs + (j + 1) % rsegs
            d = ((i + 1) % segs) * rsegs + j
            faces.append((a, b, c, d))
    return mesh_obj(name, verts, faces, mat, col, smooth=True)


def extrude_poly(name, pts, axis, a0, a1, mat, col="Architecture"):
    """Extrude a convex 2D polygon.
    axis 'Y': pts are (x, z), extruded from y=a0 to y=a1
    axis 'X': pts are (y, z), extruded from x=a0 to x=a1
    axis 'Z': pts are (x, y), extruded from z=a0 to z=a1"""
    n = len(pts)
    verts = []

    def P(p, a):
        if axis == "Y":
            return (p[0], a, p[1])
        if axis == "X":
            return (a, p[0], p[1])
        return (p[0], p[1], a)

    for p in pts:
        verts.append(P(p, a0))
    for p in pts:
        verts.append(P(p, a1))
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    return mesh_obj(name, verts, faces, mat, col)


def poly(name, verts, faces, mat, col="Architecture", smooth=False):
    return mesh_obj(name, verts, faces, mat, col, smooth=smooth)


def parent_to_child_cleanup():
    pass
