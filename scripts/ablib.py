"""Shared helpers for the Amrit Bharat 2.0 build scripts (v2, high detail).

Conventions (Blender side):
  * metres, Z up, rail top at Z = 0, track centre at X = 0
  * vehicle length runs along Y, the vehicle's "front" points to +Y
    (the glTF exporter turns Blender +Y into -Z, which is Godot's forward)
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- materials
MATS = {}


def srgb(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _mk(name, hexcol, metal=0.0, rough=0.5, emit=None, strength=0.0,
        alpha=1.0, double=False, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    col = srgb(hexcol)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if coat:
        try:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = 0.15
        except KeyError:
            pass
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*srgb(emit), 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    m.use_backface_culling = not double
    m.diffuse_color = (*col, 1.0)
    MATS[name] = m
    return m


def make_materials():
    # exterior paint (from reference photos)
    _mk("AB_Orange", "#F08A1C", rough=0.32, coat=0.3)
    _mk("AB_LocoGrey", "#8E9194", rough=0.35, coat=0.3)     # light panels
    _mk("AB_LocoMid", "#6C6F72", rough=0.35, coat=0.3)      # base body grey
    _mk("AB_LocoPanel", "#46494C", rough=0.35, coat=0.3)    # dark panels
    _mk("AB_CoachGrey", "#5F6265", rough=0.38, coat=0.2)
    _mk("AB_RoofDark", "#3B3D40", rough=0.55)
    _mk("AB_White", "#F2F2EE", rough=0.35)
    _mk("AB_Black", "#111214", rough=0.45)
    _mk("AB_BlackGloss", "#0A0B0C", rough=0.12)
    _mk("AB_Rubber", "#1A1A1A", rough=0.85)
    _mk("AB_Steel", "#BFC3C7", metal=1.0, rough=0.28)
    _mk("AB_SteelDark", "#6E7276", metal=1.0, rough=0.45)
    _mk("AB_Alu", "#A9ADB1", metal=1.0, rough=0.35)
    _mk("AB_Under", "#232528", rough=0.7)
    _mk("AB_Bogie", "#26292C", metal=0.2, rough=0.6)
    _mk("AB_Wheel", "#55585B", metal=0.95, rough=0.32)
    _mk("AB_WheelTread", "#9EA2A6", metal=1.0, rough=0.2)
    _mk("AB_Spring", "#2E3134", metal=0.4, rough=0.5)
    _mk("AB_Yellow", "#E8B820", rough=0.45)
    _mk("AB_Red", "#C0261E", rough=0.4)
    _mk("AB_ShutterRed", "#D8322A", rough=0.4)
    _mk("AB_FlagSaffron", "#FF9933", rough=0.5)
    _mk("AB_FlagGreen", "#138808", rough=0.5)
    _mk("AB_FlagNavy", "#000080", rough=0.5)
    _mk("AB_Glass", "#1E2A30", rough=0.03, alpha=0.25, double=True)
    _mk("AB_GlassTint", "#0E1418", rough=0.03, alpha=0.55, double=True)
    _mk("AB_GlassFrost", "#C9D3D7", rough=0.35, alpha=0.8, double=True)
    # interior
    _mk("AB_Wall", "#ECEBE6", rough=0.45)
    _mk("AB_WallGrey", "#C4C7C9", rough=0.45)
    _mk("AB_Ceiling", "#F4F4F1", rough=0.5)
    _mk("AB_Floor", "#5D6164", rough=0.75)
    _mk("AB_FloorAisle", "#3F4245", rough=0.7)
    _mk("AB_Berth", "#24272C", rough=0.68)
    _mk("AB_BerthSeam", "#141518", rough=0.7)
    _mk("AB_Seat", "#2A2E35", rough=0.68)
    _mk("AB_Ceramic", "#F6F6F4", rough=0.12)
    _mk("AB_SMC", "#E2E4E6", rough=0.3)
    _mk("AB_Console", "#3E444B", rough=0.55)
    _mk("AB_CabSeat", "#1E2226", rough=0.75)
    _mk("AB_CabWall", "#D8D9D4", rough=0.5)
    # emissive
    _mk("AB_Lamp", "#FFFFFF", emit="#FFF8EC", strength=5.0, double=True)
    _mk("AB_NightLamp", "#203A80", emit="#2E5BFF", strength=3.0)
    _mk("AB_Headlamp", "#FFFFFF", emit="#FFFFFF", strength=15.0)
    _mk("AB_RedLamp", "#FF2010", emit="#FF2010", strength=6.0)
    _mk("AB_Screen", "#0A1A28", emit="#3A8FD0", strength=1.6)
    _mk("AB_ScreenB", "#0A1A10", emit="#40C070", strength=1.2)
    _mk("AB_LED", "#100804", emit="#FF8A10", strength=3.0)
    _mk("AB_LEDRed", "#100404", emit="#FF2A10", strength=3.0)


def M(name):
    return MATS[name]


# ---------------------------------------------------------------- scene
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def empty(name, loc, collection, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.location = loc
    collection.objects.link(e)
    if parent:
        set_parent(e, parent)
    return e


def set_parent(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_world = mw


def set_origin(obj, pivot):
    pivot = Vector(pivot)
    obj.data.transform(Matrix.Translation(-pivot))
    obj.location = pivot


# ---------------------------------------------------------------- 2D helpers
def rrect(w, h, r, seg=4, cx=0.0, cy=0.0):
    """Rounded rectangle (counter-clockwise) centred on (cx, cy)."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    pts = []
    corners = ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
               (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270))
    for ccx, ccy, a0 in corners:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + ccx + r * math.cos(a), cy + ccy + r * math.sin(a)))
    return pts


def offset_poly(pts, d):
    """Offset a convex CCW polygon inward by d (simple vertex normal method)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e0 = (p1 - p0).normalized()
        e1 = (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x))
        n1 = Vector((-e1.y, e1.x))
        nm = (n0 + n1)
        if nm.length < 1e-6:
            nm = n0
        nm.normalize()
        s = d / max(0.2, nm.dot(n0))
        q = p1 + nm * s
        out.append((q.x, q.y))
    return out


def clip_poly(poly, axis, value, keep_greater):
    out = []
    n = len(poly)
    for i in range(n):
        cur, nxt = poly[i], poly[(i + 1) % n]
        cin = (cur[axis] >= value) if keep_greater else (cur[axis] <= value)
        nin = (nxt[axis] >= value) if keep_greater else (nxt[axis] <= value)
        if cin:
            out.append(cur)
        if cin != nin:
            t = (value - cur[axis]) / (nxt[axis] - cur[axis])
            out.append((cur[0] + (nxt[0] - cur[0]) * t, cur[1] + (nxt[1] - cur[1]) * t))
    clean = []
    for p in out:
        if not clean or (abs(p[0] - clean[-1][0]) > 1e-5 or abs(p[1] - clean[-1][1]) > 1e-5):
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) < 1e-5 and abs(clean[0][1] - clean[-1][1]) < 1e-5:
        clean.pop()
    return clean


def clip_rect(poly, x0, x1, z0, z1):
    p = clip_poly(poly, 0, x0, True)
    if len(p) >= 3:
        p = clip_poly(p, 0, x1, False)
    if len(p) >= 3:
        p = clip_poly(p, 1, z0, True)
    if len(p) >= 3:
        p = clip_poly(p, 1, z1, False)
    return p if len(p) >= 3 else None


def superellipse(cx, cz, a, b, n=3.0, steps=8):
    pts = []
    for i in range(steps + 1):
        t = (math.pi / 2) * i / steps
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + a * (abs(c) ** (2.0 / n)), cz + b * (abs(s) ** (2.0 / n))))
    return pts


def mirror_ring(right_half):
    left = [(-x, z) for x, z in reversed(right_half[1:-1])]
    return list(right_half) + left


# ---------------------------------------------------------------- planes
def plane_x(x):
    """(u, v, d) -> world for a wall at X = x: u along Y, v along Z, d along +X."""
    return lambda u, v, d=0.0: Vector((x + d, u, v))


def plane_y(y):
    """u along X, v along Z, d along +Y."""
    return lambda u, v, d=0.0: Vector((u, y + d, v))


def plane_z(z):
    """u along X, v along Y, d along +Z."""
    return lambda u, v, d=0.0: Vector((u, v, z + d))


# ---------------------------------------------------------------- mesh builder
FACE_KEYS = ('-x', '+x', '-y', '+y', '-z', '+z')
_BOX_FACES = (
    ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
    ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)),
    ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
    ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)),
)


class MB:
    """Accumulates geometry with per-face materials, then becomes one object."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def mi(self, m):
        if isinstance(m, str):
            m = M(m)
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, m, pts, smooth=False):
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(m)
        f.smooth = smooth
        return f

    # -------------------------------------------------- boxes
    def box(self, m, xr, yr, zr, fm=None, mtx=None, bevel=0.0, seg=2):
        xs, ys, zs = (sorted(xr), sorted(yr), sorted(zr))
        dx, dy, dz = xs[1] - xs[0], ys[1] - ys[0], zs[1] - zs[0]
        if dx < 1e-6 or dy < 1e-6 or dz < 1e-6:
            return
        cache = {}

        def v(i, j, k):
            key = (i, j, k)
            if key not in cache:
                p = Vector((xs[i], ys[j], zs[k]))
                if mtx:
                    p = mtx @ p
                cache[key] = self.bm.verts.new(p)
            return cache[key]
        faces = []
        for key, fc in zip(FACE_KEYS, _BOX_FACES):
            f = self.bm.faces.new([v(*c) for c in fc])
            f.material_index = self.mi((fm or {}).get(key, m))
            faces.append(f)
        if bevel > 0:
            b = min(bevel, dx * 0.45, dy * 0.45, dz * 0.45)
            verts = list(cache.values())
            edges = list({e for vv in verts for e in vv.link_edges})
            bmesh.ops.bevel(self.bm, geom=verts + edges, offset=b, segments=seg,
                            profile=0.5, affect='EDGES', clamp_overlap=True)
            if seg > 1:
                for vv in verts:
                    pass
        return faces

    def rbox(self, m, xr, yr, zr, r=0.01, seg=2, fm=None, mtx=None):
        return self.box(m, xr, yr, zr, fm=fm, mtx=mtx, bevel=r, seg=seg)

    def boxc(self, m, c, s, fm=None, mtx=None, bevel=0.0, seg=2):
        c = Vector(c)
        return self.box(m, (c.x - s[0] / 2, c.x + s[0] / 2), (c.y - s[1] / 2, c.y + s[1] / 2),
                        (c.z - s[2] / 2, c.z + s[2] / 2), fm, mtx, bevel, seg)

    # -------------------------------------------------- round things
    def _basis(self, ax):
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(ref).normalized()
        w = ax.cross(u).normalized()
        return u, w

    def cyl(self, m, p0, p1, r, seg=12, caps=True, r1=None, cap_m=None):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0)
        if ax.length < 1e-6:
            return
        ax.normalize()
        u, w = self._basis(ax)
        r1 = r if r1 is None else r1
        ring0, ring1 = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            d = u * math.cos(a) + w * math.sin(a)
            ring0.append(self.bm.verts.new(p0 + d * r))
            ring1.append(self.bm.verts.new(p1 + d * r1))
        mi = self.mi(m)
        for i in range(seg):
            j = (i + 1) % seg
            f = self.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.material_index = mi
            f.smooth = True
        if caps:
            cm = self.mi(cap_m or m)
            self.bm.faces.new(list(reversed(ring0))).material_index = cm
            self.bm.faces.new(ring1).material_index = cm

    def lathe(self, m, p0, axis, prof, seg=32, closed=True, mats=None):
        """Revolve a profile [(axial, radius), ...] about the axis through p0.
        closed=True treats the profile as a closed section (solid ring)."""
        p0 = Vector(p0)
        ax = Vector(axis).normalized()
        u, w = self._basis(ax)
        rings = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            d = u * math.cos(a) + w * math.sin(a)
            rings.append([self.bm.verts.new(p0 + ax * t + d * r) for t, r in prof])
        n = len(prof)
        lim = n if closed else n - 1
        for i in range(seg):
            a, b = rings[i], rings[(i + 1) % seg]
            for j in range(lim):
                k = (j + 1) % n
                try:
                    f = self.bm.faces.new((a[j], a[k], b[k], b[j]))
                except ValueError:
                    continue
                f.material_index = self.mi(mats[j] if mats else m)
                f.smooth = True

    def tube(self, m, pts, r, seg=8, caps=True):
        """Sweep a circle along a polyline."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        if n < 2:
            return
        dirs = []
        for i in range(n):
            if i == 0:
                d = pts[1] - pts[0]
            elif i == n - 1:
                d = pts[-1] - pts[-2]
            else:
                d = (pts[i + 1] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()
            dirs.append(d.normalized())
        u, w = self._basis(dirs[0])
        rings = []
        for i in range(n):
            ax = dirs[i]
            u = (u - ax * u.dot(ax)).normalized()
            w = ax.cross(u).normalized()
            scale = 1.0
            if 0 < i < n - 1:
                cosh = max(0.5, (pts[i + 1] - pts[i]).normalized().dot(ax))
                scale = 1.0 / cosh
            rings.append([self.bm.verts.new(pts[i] + (u * math.cos(2 * math.pi * k / seg)
                                                       + w * math.sin(2 * math.pi * k / seg)) * r * scale)
                          for k in range(seg)])
        mi = self.mi(m)
        for a, b in zip(rings, rings[1:]):
            for k in range(seg):
                kk = (k + 1) % seg
                f = self.bm.faces.new((a[k], a[kk], b[kk], b[k]))
                f.material_index = mi
                f.smooth = True
        if caps:
            self.bm.faces.new(list(reversed(rings[0]))).material_index = mi
            self.bm.faces.new(rings[-1]).material_index = mi

    def sphere(self, m, c, r, seg=12, rings=6, scale=(1, 1, 1)):
        c = Vector(c)
        prof = []
        for i in range(rings + 1):
            a = math.pi * i / rings - math.pi / 2
            prof.append((math.sin(a) * r * scale[2], math.cos(a) * r))
        self.lathe(m, c, (0, 0, 1), prof, seg=seg, closed=False)

    # -------------------------------------------------- lofts / prisms
    def loft(self, m, rings, cap0=True, cap1=True, smooth=False):
        vr = [[self.bm.verts.new(Vector(p)) for p in ring] for ring in rings]
        n = len(vr[0])
        mi = self.mi(m)
        faces = []
        for a, b in zip(vr, vr[1:]):
            for i in range(n):
                j = (i + 1) % n
                try:
                    f = self.bm.faces.new((a[i], a[j], b[j], b[i]))
                except ValueError:
                    continue
                f.material_index = mi
                f.smooth = smooth
                faces.append(f)
        if cap0:
            f = self.bm.faces.new(list(reversed(vr[0])))
            f.material_index = mi
            faces.append(f)
        if cap1:
            f = self.bm.faces.new(vr[-1])
            f.material_index = mi
            faces.append(f)
        return faces

    def prism(self, m, pts2d, P, d0, d1, **kw):
        """Extrude a 2D polygon drawn in a plane mapping P(u, v, d) from d0 to d1."""
        r0 = [P(u, v, d0) for u, v in pts2d]
        r1 = [P(u, v, d1) for u, v in pts2d]
        return self.loft(m, [r0, r1], **kw)

    def prism_xz(self, m, pts_xz, y0, y1, **kw):
        return self.prism(m, pts_xz, plane_y(0), y0, y1, **kw)

    def prism_yz(self, m, pts_yz, x0, x1, **kw):
        return self.prism(m, pts_yz, plane_x(0), x0, x1, **kw)

    def prism_xy(self, m, pts_xy, z0, z1, **kw):
        return self.prism(m, pts_xy, plane_z(0), z0, z1, **kw)

    def frame(self, m, outer, inner, P, d0, d1, back=True):
        """A flat ring (window frame) between two equal-count polygons."""
        n = len(outer)
        assert n == len(inner)
        o0 = [self.bm.verts.new(P(u, v, d0)) for u, v in outer]
        o1 = [self.bm.verts.new(P(u, v, d1)) for u, v in outer]
        i0 = [self.bm.verts.new(P(u, v, d0)) for u, v in inner]
        i1 = [self.bm.verts.new(P(u, v, d1)) for u, v in inner]
        mi = self.mi(m)
        for k in range(n):
            kk = (k + 1) % n
            quads = [(o1[k], o1[kk], i1[kk], i1[k]),          # front
                     (o0[k], o1[k], o1[kk], o0[kk]),          # outer side
                     (i0[k], i0[kk], i1[kk], i1[k])]          # inner side
            if back:
                quads.append((o0[k], o0[kk], i0[kk], i0[k]))
            for q in quads:
                f = self.bm.faces.new(q)
                f.material_index = mi

    def decal(self, m, pts2d, P, d):
        return self.face(m, [P(u, v, d) for u, v in pts2d])

    def add_mesh(self, me, mtx, m):
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(mtx)
        mi = self.mi(m)
        vmap = {v: self.bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = mi
            except ValueError:
                pass
        tmp.free()

    def finish(self, collection, recalc=True, smooth_angle=None):
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        collection.objects.link(obj)
        if smooth_angle is not None:
            smooth_by_angle(obj, smooth_angle)
        return obj


def smooth_by_angle(obj, deg):
    me = obj.data
    try:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(deg))
    except AttributeError:
        for p in me.polygons:
            p.use_smooth = True


# ---------------------------------------------------------------- modifiers
def bake(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = obj.data
    obj.modifiers.clear()
    obj.data = me
    me.name = obj.name
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return obj


def solidify(obj, t, offset=-1.0):
    md = obj.modifiers.new("solid", 'SOLIDIFY')
    md.thickness = t
    md.offset = offset
    md.use_rim = True
    md.use_even_offset = True
    bake(obj)


def boolean_diff(obj, cutter):
    md = obj.modifiers.new("cut", 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.solver = 'EXACT'
    md.object = cutter
    cutter.hide_render = True
    bake(obj)
    bpy.data.objects.remove(cutter, do_unlink=True)


def assign_materials(obj, fn):
    me = obj.data
    me.materials.clear()
    order, idx = [], {}
    for p in me.polygons:
        name = fn(p.center, p.normal)
        if name not in idx:
            idx[name] = len(order)
            order.append(name)
        p.material_index = idx[name]
    for n in order:
        me.materials.append(M(n))


def box_uv(obj, scale=1.0):
    """Simple box-projected UVs so textures / lightmaps have something to use."""
    me = obj.data
    uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                uv.data[li].uv = (co.y * scale, co.z * scale)
            elif ax == 1:
                uv.data[li].uv = (co.x * scale, co.z * scale)
            else:
                uv.data[li].uv = (co.x * scale, co.y * scale)


# ---------------------------------------------------------------- text
FONT_LATIN = None
FONT_DEVA = None


def _fonts():
    global FONT_LATIN, FONT_DEVA
    if FONT_LATIN is None:
        for path in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
            if os.path.exists(path):
                FONT_LATIN = bpy.data.fonts.load(path, check_existing=True)
                break
        for path in (r"C:\Windows\Fonts\NirmalaB.ttf", r"C:\Windows\Fonts\Nirmala.ttf",
                     r"C:\Windows\Fonts\mangal.ttf"):
            if os.path.exists(path):
                FONT_DEVA = bpy.data.fonts.load(path, check_existing=True)
                break
    return FONT_LATIN, FONT_DEVA


def text_mesh(body, size, depth=0.002, deva=False, align='CENTER'):
    lat, dev = _fonts()
    cu = bpy.data.curves.new("txt", 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = depth
    cu.resolution_u = 3
    cu.align_x = align
    cu.align_y = 'CENTER'
    f = dev if deva else lat
    if f:
        cu.font = f
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    return me


def side_text(mb, body, size, m, x, y, z, side, deva=False, align='CENTER'):
    """Text on a side wall facing +X (side=+1) or -X (side=-1)."""
    me = text_mesh(body, size, deva=deva, align=align)
    if side > 0:
        rot = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4()
    else:
        rot = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()
    mb.add_mesh(me, Matrix.Translation((x, y, z)) @ rot, m)
    bpy.data.meshes.remove(me)


def front_text(mb, body, size, m, x, y, z, facing=1, align='CENTER'):
    """Text on a wall facing +Y (facing=+1) or -Y (facing=-1)."""
    me = text_mesh(body, size, align=align)
    if facing > 0:
        rot = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
    else:
        rot = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()
    mb.add_mesh(me, Matrix.Translation((x, y, z)) @ rot, m)
    bpy.data.meshes.remove(me)
