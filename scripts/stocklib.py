"""Shared generators for the extra Indian Railways stock in stock/<NAME>/.

Same conventions as ablib: metres, Z up, rail top Z = 0, length along Y, front = +Y.

Core idea: a body is the loft of its side silhouette across the width. Roof points
are lowered towards the cant rail away from the centre line (roof camber) and end
points are pulled in near the sides (plan corner radius), so one silhouette gives a
rounded-roof, round-cornered shell with planar raked fronts.
"""
import math
import random
import bmesh
from mathutils import Vector, Matrix
import ablib
from ablib import (MB, UVQuads, coll, empty, set_parent, set_origin, solidify, boolean_diff,
                   assign_materials, smooth_by_angle, side_text, front_text, rrect,
                   plane_x, plane_y, box_uv, _mk)
import bogies


def extra_materials():
    _mk("AB_LocoRed", "#A8201A", rough=0.5, coat=0.1, tex="paint_loco", nrm="paint_n")
    _mk("AB_Cream", "#E6DCB4", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintWhite", "#E9E9E4", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintBlue", "#1F4E8C", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintSky", "#5F9BD0", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintNavy", "#1B2D52", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintGreen", "#1F6B3A", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintYellow", "#E9B81E", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintMaroon", "#6E1F1C", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintGrey", "#8A8D8F", rough=0.5, tex="paint", nrm="paint_n")
    _mk("AB_PaintBlack", "#1B1C1D", rough=0.6, tex="grime")
    _mk("AB_BufferRed", "#C22A1E", rough=0.5, tex="paint")


# ---------------------------------------------------------------- silhouette loft
def sil_interp(prof, z):
    """prof: [(z, v)] ascending in z."""
    if z <= prof[0][0]:
        return prof[0][1]
    for (z0, v0), (z1, v1) in zip(prof, prof[1:]):
        if z <= z1:
            return v0 + (v1 - v0) * (z - z0) / (z1 - z0) if z1 > z0 else v1
    return prof[-1][1]


def loft_body(name, collection, sil, width, zc, corner_r=0.12, end_depth=0.9, nx=7, nse=2.6, t=0.04,
              round_ends=(True, True)):
    """Loft the side silhouette sil = [(y, z)] (closed, CCW seen from +X) across the width."""
    hw = width / 2
    ys = [p[0] for p in sil]
    y_min, y_max = min(ys), max(ys)
    xs = [hw * math.sin(math.radians(-90 + 180 * i / (2 * nx))) for i in range(2 * nx + 1)]
    rings = []
    for x in xs:
        ax = abs(x)
        g = max(0.0, 1 - (ax / hw) ** nse) ** (1 / nse)
        sh = 0.0
        if corner_r > 0 and ax > hw - corner_r:
            sh = corner_r - math.sqrt(max(0.0, corner_r ** 2 - (ax - (hw - corner_r)) ** 2))
        ring = []
        for y, z in sil:
            zz = zc + (z - zc) * g if z > zc else z
            yy = y
            if round_ends[0] and y > y_max - end_depth:
                yy = y - sh * min(1.0, (y - (y_max - end_depth)) / (end_depth * 0.5))
            elif round_ends[1] and y < y_min + end_depth:
                yy = y + sh * min(1.0, ((y_min + end_depth) - y) / (end_depth * 0.5))
            ring.append((x, yy, zz))
        rings.append(ring)
    mb = MB(name)
    mb.loft("AB_LocoMid", rings)
    bmesh.ops.recalc_face_normals(mb.bm, faces=mb.bm.faces[:])
    obj = mb.finish(collection, recalc=False)
    if t:
        solidify(obj, t)
    return obj


# ---------------------------------------------------------------- running gear
def loco_bogie_n(name, collection, yc, axles, parent=None, R=0.546, hx=1.04, tread_brakes=True, motors=True):
    """Generic cast/fabricated loco bogie with any number of axles (offsets from the pivot)."""
    root = empty(name, (0, yc, 1.1), collection)
    mb = MB(name + "_Frame")
    a0, a1 = min(axles) - 0.72, max(axles) + 0.72
    side = [(a0, 0.86)]
    for a in axles:
        side += [(a - 0.42, 0.74), (a - 0.3, 0.6), (a + 0.3, 0.6), (a + 0.42, 0.74)]
    side += [(a1, 0.86), (a1, 1.04), (a0, 1.04)]
    for s in (1, -1):
        x = s * hx
        mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.11, x + 0.11)
        mb.rbox("AB_Bogie", (x - 0.14, x + 0.14), (yc + a0, yc + a1), (1.0, 1.08), r=0.02)
        for a in axles:
            y = yc + a
            mb.cyl("AB_Bogie", (s * (hx - 0.08), y, R), (s * (hx + 0.14), y, R), 0.17, seg=20)
            mb.cyl("AB_SteelDark", (s * (hx + 0.14), y, R), (s * (hx + 0.18), y, R), 0.125, seg=20)
            for k in range(6):
                an = math.radians(60 * k)
                p = Vector((s * (hx + 0.18), y + 0.09 * math.cos(an), R + 0.09 * math.sin(an)))
                mb.cyl("AB_Black", p, p + Vector((s * 0.012, 0, 0)), 0.012, seg=6)
            mb.rbox("AB_Bogie", (x - 0.13, x + 0.13), (y - 0.36, y + 0.36), (R + 0.07, R + 0.15), r=0.02)
            for d in (-0.26, 0.26):
                bogies.helix(mb, "AB_Spring", (x, y + d, R + 0.15), 0.085, 0.02, 0.74 - R - 0.15, turns=3.5)
            bogies.damper(mb, (x + s * 0.17, y + 0.3, R - 0.02), (x + s * 0.17, y + 0.3, 0.98), r=0.035)
            if tread_brakes:
                for e in (1, -1):
                    yb = y + e * (R + 0.02)
                    mb.rbox("AB_Black", sorted((s * 0.78, s * 0.92)), sorted((yb, yb + e * 0.07)), (R - 0.16, R + 0.16), r=0.015)
                    mb.cyl("AB_SteelDark", (s * 0.85, yb + e * 0.07, R + 0.1), (s * 0.85, yb + e * 0.07, 0.86), 0.022, seg=6)
        # secondary springs between the axles, brake cylinders, sand boxes, life guards
        mids = [(p + q) / 2 for p, q in zip(axles, axles[1:])]
        for m in mids:
            for d in (-0.18, 0.18):
                bogies.helix(mb, "AB_Spring", (x, yc + m + d, 0.78), 0.12, 0.024, 0.34, turns=3.5, ppt=12)
            mb.cyl("AB_SteelDark", (s * (hx + 0.12), yc + m - 0.22, 0.9), (s * (hx + 0.12), yc + m + 0.22, 0.9), 0.085, seg=14)
            mb.cyl("AB_Steel", (s * (hx + 0.12), yc + m + 0.22, 0.9), (s * (hx + 0.12), yc + m + 0.36, 0.9), 0.02, seg=8)
        for e, ay in ((1, a1), (-1, a0)):
            mb.rbox("AB_Under", (x - 0.13, x + 0.13), sorted((yc + ay - e * 0.34, yc + ay - e * 0.04)), (0.62, 0.98), r=0.03)
            mb.tube("AB_Black", [(x, yc + ay - e * 0.2, 0.62), (x - s * 0.12, yc + ay - e * 0.3, 0.3), (x - s * 0.2, yc + ay - e * 0.36, 0.12)], 0.015, seg=6)
            mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((yc + ay, yc + ay + e * 0.1)), (0.12, 0.86), r=0.01)
        bogies.damper(mb, (s * (hx + 0.2), yc - 0.9, 1.0), (s * (hx + 0.2), yc + 0.5, 1.08), r=0.045)
    for e, ay in ((1, a1), (-1, a0)):
        mb.rbox("AB_Bogie", (-hx - 0.12, hx + 0.12), sorted((yc + ay - e * 0.18, yc + ay)), (0.78, 1.04), r=0.02)
    for m in [(p + q) / 2 for p, q in zip(axles, axles[1:])]:
        mb.rbox("AB_Bogie", (-hx, hx), (yc + m - 0.13, yc + m + 0.13), (0.72, 0.98), r=0.03)
    mb.cyl("AB_SteelDark", (0, yc, 0.9), (0, yc, 1.12), 0.2, seg=18)          # centre pivot
    if motors:
        for i, a in enumerate(axles):
            e = -1 if a > 0 or (a == 0 and i % 2) else 1
            y = yc + a + e * 0.62
            mb.cyl("AB_Under", (-0.7, y, R - 0.02), (0.58, y, R - 0.02), 0.36, seg=22)
            for k in range(6):
                xx = -0.6 + k * 0.21
                mb.rbox("AB_Under", (xx, xx + 0.06), (y - 0.38, y + 0.38), (R - 0.02, R + 0.34), r=0.01)
            mb.rbox("AB_Under", (0.58, 0.76), sorted((y - e * 0.1, yc + a + e * -0.05)), (0.2, 0.8), r=0.06)
    frame = mb.finish(collection, smooth_angle=35)
    set_origin(frame, (0, yc, 1.1))
    set_parent(frame, root)
    for i, a in enumerate(sorted(axles, reverse=True)):
        ws = bogies._wheelset(f"{name}_Wheelset{i + 1}", collection, yc + a, R, axle_r=0.105)
        set_parent(ws, root)
    if parent:
        set_parent(root, parent)
    return root


def cbc(mb, y_mount, e, y_face, z=1.105):
    """Centre buffer coupler head on its shank (e = +1 front, -1 rear)."""
    mb.rbox("AB_SteelDark", (-0.12, 0.12), sorted((y_mount - e * 0.3, y_face - e * 0.22)), (z - 0.075, z + 0.075), r=0.02)
    yh = y_face - e * 0.22
    mb.rbox("AB_Under", (-0.21, 0.17), sorted((yh, y_face - e * 0.01)), (z - 0.125, z + 0.135), r=0.03, seg=2)
    mb.rbox("AB_Under", (0.04, 0.27), sorted((y_face - e * 0.14, y_face)), (z - 0.105, z + 0.105), r=0.03, seg=2)
    mb.rbox("AB_Under", (-0.25, -0.06), sorted((y_face - e * 0.12, y_face - e * 0.005)), (z - 0.095, z + 0.095), r=0.02, seg=2)
    mb.cyl("AB_SteelDark", (-0.17, yh + e * 0.05, z), (-0.33, yh + e * 0.05, z), 0.028, seg=8)


def side_buffers(mb, y_beam, e, y_face, z=1.105, x=0.978):
    """Two side buffers: stock, plunger and domed head. 1,956 mm centres (IR standard)."""
    for s in (1, -1):
        mb.rbox("AB_Under", (s * x - 0.16, s * x + 0.16), sorted((y_beam, y_beam + e * 0.04)), (z - 0.16, z + 0.16), r=0.02)
        mb.cyl("AB_Under", (s * x, y_beam + e * 0.04, z), (s * x, y_face - e * 0.22, z), 0.11, seg=18)
        mb.cyl("AB_SteelDark", (s * x, y_face - e * 0.22, z), (s * x, y_face - e * 0.07, z), 0.075, seg=16)
        mb.lathe("AB_SteelDark", (s * x, y_face - e * 0.07, z), (0, e, 0),
                 [(0.0, 0.0), (0.0, 0.225), (0.035, 0.225), (0.06, 0.16), (0.07, 0.0)], seg=24, closed=False)
        for k in range(4):
            an = math.radians(45 + 90 * k)
            p = Vector((s * x + 0.13 * math.cos(an), y_beam + e * 0.04, z + 0.13 * math.sin(an)))
            mb.cyl("AB_SteelDark", p, p + Vector((0, e * 0.012, 0)), 0.016, seg=6)


def hoses(mb, y_beam, e, xs=((0.36, "AB_Red"), (-0.36, "AB_Yellow"), (0.6, "AB_Black"), (-0.6, "AB_Black")), z=1.0):
    for x, m in xs:
        mb.tube(m, [(x, y_beam, z), (x, y_beam + e * 0.26, z - 0.06), (x * 0.94, y_beam + e * 0.32, z - 0.3)], 0.026, seg=8)
        mb.cyl("AB_SteelDark", (x, y_beam - e * 0.02, z), (x, y_beam + e * 0.05, z), 0.04, seg=8)


def cowcatcher(mb, y_beam, e, hw=1.3, z0=0.2, z1=0.82, slats=9, m="AB_PaintBlack"):
    """Rail guard under the buffer beam: sloped frame with vertical slats."""
    yf = y_beam + e * 0.34
    for z, yy in ((z0, yf), (z1, y_beam + e * 0.05)):
        mb.tube(m, [(-hw, yy - e * 0.2, z), (-hw + 0.25, yy, z), (hw - 0.25, yy, z), (hw, yy - e * 0.2, z)], 0.03, seg=8)
    for k in range(slats):
        x = -hw + 0.3 + k * (2 * hw - 0.6) / (slats - 1)
        mb.rbox(m, (x - 0.035, x + 0.035), sorted((yf - e * 0.01, yf + e * 0.012)), (z0, z0 + 0.02), r=0.004, seg=1)
        mb.tube(m, [(x, yf, z0), (x, y_beam + e * 0.05, z1)], 0.022, seg=6)


def pantograph(name, collection, root, yp, dirn, roof, head_z=5.5):
    """Single-arm pantograph as a 4-part hierarchy (Base > LowerArm > UpperArm > Head), modelled raised."""
    base = MB(name + "_Base")
    zb = roof + 0.17
    base.rbox("AB_SteelDark", (-0.6, 0.6), (yp - 0.5, yp + 0.5), (zb, zb + 0.05), r=0.015)
    base.rbox("AB_SteelDark", (-0.08, 0.08), (yp - 0.5, yp + 0.5), (zb + 0.02, zb + 0.07), r=0.01)
    base.rbox("AB_Black", (-0.22, 0.22), sorted((yp - dirn * 0.5, yp - dirn * 0.28)), (zb + 0.05, zb + 0.18), r=0.03)
    base.cyl("AB_SteelDark", (0, yp - dirn * 0.25, zb + 0.12), (0, yp + dirn * 0.38, zb + 0.12), 0.035, seg=10)
    for x in (-0.45, 0.45):
        for dd in (-0.42, 0.42):
            insulator(base, (x, yp + dd, roof + 0.02), 0.15, sheds=2)
    bo = base.finish(collection, smooth_angle=35)
    set_origin(bo, (0, yp, zb))
    hinge = Vector((0, yp - dirn * 0.38, zb + 0.13))
    knee = Vector((0, yp + dirn * 1.15, zb + 0.55))
    head = Vector((0, yp - dirn * 0.05, head_z))
    low = MB(name + "_LowerArm")
    low.cyl("AB_Steel", hinge, knee, 0.042, seg=12)
    low.cyl("AB_SteelDark", hinge + Vector((0.07, 0, 0.1)), knee + Vector((0.07, -dirn * 0.1, 0.0)), 0.013, seg=8)
    low.cyl("AB_SteelDark", (-0.12, hinge.y, hinge.z), (0.12, hinge.y, hinge.z), 0.05, seg=12)
    lo = low.finish(collection, smooth_angle=35)
    set_origin(lo, hinge)
    up = MB(name + "_UpperArm")
    for x in (-0.32, 0.32):
        up.cyl("AB_Steel", knee, head + Vector((x, 0, -0.06)), 0.02, seg=8)
    up.cyl("AB_SteelDark", knee + Vector((0, 0, 0.05)), head + Vector((0, 0, -0.06)), 0.01, seg=6)
    uo = up.finish(collection, smooth_angle=35)
    set_origin(uo, knee)
    hd = MB(name + "_Head")
    for d in (-0.15, 0.15):
        hd.rbox("AB_Steel", (-0.62, 0.62), (head.y + d - 0.03, head.y + d + 0.03), (head.z - 0.03, head.z + 0.02), r=0.008)
        hd.rbox("AB_Black", (-0.55, 0.55), (head.y + d - 0.018, head.y + d + 0.018), (head.z + 0.02, head.z + 0.045), r=0.006)
        for s in (1, -1):
            hd.tube("AB_Steel", [(s * 0.62, head.y + d, head.z - 0.005), (s * 0.78, head.y + d, head.z - 0.06), (s * 0.88, head.y + d, head.z - 0.2)], 0.015, seg=6)
    hd.rbox("AB_SteelDark", (-0.36, 0.36), (head.y - 0.18, head.y + 0.18), (head.z - 0.08, head.z - 0.05), r=0.01)
    ho = hd.finish(collection, smooth_angle=35)
    set_origin(ho, head)
    set_parent(bo, root)
    set_parent(lo, bo)
    set_parent(uo, lo)
    set_parent(ho, uo)


def insulator(mb, p0, h, r=0.05, sheds=4, m="AB_White"):
    prof = [(0, 0.0), (0, r * 0.6)]
    for k in range(sheds):
        tt = 0.05 + k * (h - 0.08) / sheds
        prof += [(tt, r * 0.6), (tt + 0.01, r * 1.7), (tt + 0.026, r * 0.6)]
    prof += [(h, r * 0.6), (h, 0.0)]
    mb.lathe(m, p0, (0, 0, 1), prof, seg=16, closed=False)


def louvre(mb, s, hw, yc, w, zc, h, frame_m="AB_LocoPanel", slat_m="AB_Under", pitch=0.06, proud=0.018):
    """Louvred vent panel on a side wall (surface-mounted, no hole needed)."""
    xr = lambda a, b: sorted((s * (hw + a), s * (hw + b)))
    mb.frame(frame_m, rrect(w + 0.08, h + 0.08, 0.03, 3, yc, zc), rrect(w, h, 0.015, 3, yc, zc), plane_x(0), s * hw, s * (hw + proud))
    mb.box("AB_Black", xr(-0.001, 0.003), (yc - w / 2, yc + w / 2), (zc - h / 2, zc + h / 2))
    for k in range(int(h / pitch)):
        z = zc - h / 2 + 0.012 + k * pitch
        mb.box(slat_m, xr(0.003, proud - 0.004), (yc - w / 2 + 0.01, yc + w / 2 - 0.01), (z, z + pitch * 0.55))


def bolt_row(mb, s, hw, y0, y1, z, step=0.24, r=0.01, m="AB_LocoPanel"):
    y = y0
    while y <= y1:
        mb.cyl(m, (s * (hw - 0.001), y, z), (s * (hw + 0.007), y, z), r, seg=6)
        y += step


def weather_side(wq, s, hw, y0, y1, z_bot, z_top, seed=1, n=18, band=0.7):
    """Dirt overlays for a flat side: splash band at the bottom, run-down streaks from the top."""
    rnd = random.Random(seed + (0 if s > 0 else 100))
    xw = s * (hw + 0.0052)
    y = y0
    while y < y1 - 0.01:
        y2 = min(y + 2.3, y1)
        wq.quad("AB_DirtBand", [(xw, y, z_bot), (xw, y2, z_bot), (xw, y2, z_bot + band), (xw, y, z_bot + band)])
        y = y2
    for _ in range(n):
        yc = rnd.uniform(y0 + 0.2, y1 - 0.2)
        w = rnd.uniform(0.1, 0.32)
        L = rnd.uniform(0.5, min(1.8, z_top - z_bot - 0.2))
        wq.quad("AB_DirtStreak", [(xw, yc - w / 2, z_top - L), (xw, yc + w / 2, z_top - L), (xw, yc + w / 2, z_top), (xw, yc - w / 2, z_top)])


def resample(poly, n):
    pts = [Vector(p) for p in poly]
    L = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        L.append(L[-1] + (b - a).length)
    out = []
    for i in range(n):
        tt = L[-1] * i / n
        k = max(j for j in range(len(L) - 1) if L[j] <= tt)
        a, b = pts[k], pts[(k + 1) % len(pts)]
        sl = L[k + 1] - L[k]
        p = a.lerp(b, (tt - L[k]) / sl if sl > 0 else 0)
        out.append((p.x, p.y))
    return out


def hinged_door(name, collection, s, hw, t, y0, y1, z0, z1, m, win=(0.62, 0.85), glass="AB_GlassCab"):
    """Inset side door with a window; origin on the hinge (rotate about Z in Blender)."""
    mb = MB(name)
    P = plane_x(0)
    xo, xi = s * (hw - 0.012), s * (hw - t + 0.004)
    yc, h = (y0 + y1) / 2, z1 - z0 - 0.03
    outer = rrect(y1 - y0 - 0.012, h, 0.05, 5, yc, z0 + 0.025 + h / 2)
    wz = z0 + h * win[1]
    w = rrect(y1 - y0 - 0.2, h * (1 - win[0]) * 0.8, 0.05, 5, yc, wz - h * 0.08)
    mb.frame(m, outer, resample(w, len(outer)), P, xi, xo)
    mb.face(glass, [(s * (hw - t / 2), y, z) for y, z in w])
    mb.frame("AB_Rubber", w, [(yc + (y - yc) * 0.94, wz - h * 0.08 + (z - (wz - h * 0.08)) * 0.94) for y, z in w], P, xo, xo + s * 0.006, back=False)
    hy = y0 + 0.1 if y0 > 0 else y1 - 0.1
    mb.rbox("AB_Steel", sorted((xo, xo + s * 0.04)), (hy - 0.02, hy + 0.02), (z0 + h * 0.3, z0 + h * 0.45), r=0.01)
    hy0 = (y1 - 0.06) if y0 > 0 else (y0 + 0.015)
    for f in (0.12, 0.5, 0.86):
        mb.rbox("AB_SteelDark", sorted((xo, xo + s * 0.016)), (hy0, hy0 + 0.045), (z0 + h * f, z0 + h * f + 0.12), r=0.005, seg=1)
    o = mb.finish(collection, smooth_angle=35)
    set_origin(o, (xi, y1 if y0 > 0 else y0, z0))
    return o


def cab_fittings(mb, col, f, y_front, y_back, zfl, hw, roof, desk_w=None):
    """Driving cab: desk with gauges and screens, two seats, back wall with doorway, lamp."""
    desk_w = desk_w or hw - 0.25
    y0 = y_front - f * 0.25
    y1 = y_front - f * 0.95
    prof = [(y0, zfl), (y1, zfl), (y1, zfl + 0.78), (y1 + f * 0.3, zfl + 0.92), (y0, zfl + 1.0)]
    if f < 0:
        prof.reverse()
    mb.prism_yz("AB_Console", prof, -desk_w, desk_w)
    col.box("AB_Black", (-desk_w, desk_w), sorted((y0, y1)), (zfl, zfl + 0.95))
    for xg in (-0.75, -0.55, -0.35, 0.3, 0.5):
        yg = y1 + f * 0.31
        mb.cyl("AB_Black", (xg, yg, zfl + 0.93), (xg, yg - f * 0.02, zfl + 0.95), 0.07, seg=20)
        mb.cyl("AB_White", (xg, yg - f * 0.02, zfl + 0.95), (xg, yg - f * 0.022, zfl + 0.952), 0.058, seg=20)
        mb.tube("AB_Red", [(xg, yg - f * 0.024, zfl + 0.953), (xg + 0.03, yg - f * 0.05, zfl + 0.94)], 0.003, seg=4)
    mb.rbox("AB_Black", (-0.2, 0.2), sorted((y1 + f * 0.24, y1 + f * 0.3)), (zfl + 0.92, zfl + 1.2), r=0.01)
    mb.box("AB_Screen", (-0.17, 0.17), sorted((y1 + f * 0.238, y1 + f * 0.24)), (zfl + 0.95, zfl + 1.17))
    for x in (-0.95, -0.85):
        mb.cyl("AB_SteelDark", (x, y1 + f * 0.1, zfl + 0.8), (x, y1 + f * 0.02, zfl + 0.96), 0.015, seg=8)
        mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((y1 - f * 0.01, y1 + f * 0.05)), (zfl + 0.95, zfl + 1.0), r=0.008)
    mb.cyl("AB_SteelDark", (0.8, y1 + f * 0.1, zfl + 0.8), (0.8, y1 + f * 0.1, zfl + 0.95), 0.02, seg=8)
    mb.sphere("AB_Red", (0.8, y1 + f * 0.1, zfl + 0.97), 0.035, seg=10, rings=5)
    for i in range(8):
        x = -0.2 + i * 0.06
        mb.rbox(("AB_LED", "AB_ScreenB", "AB_LEDRed")[i % 3], (x, x + 0.035), sorted((y1 + f * 0.06, y1 + f * 0.1)), (zfl + 0.79, zfl + 0.805), r=0.004)
    for x in (-0.62, 0.62):
        ys = y1 - f * 0.55
        mb.cyl("AB_SteelDark", (x, ys, zfl), (x, ys, zfl + 0.38), 0.04, seg=12)
        mb.rbox("AB_CabSeat", (x - 0.24, x + 0.24), (ys - 0.23, ys + 0.23), (zfl + 0.38, zfl + 0.5), r=0.04, seg=3)
        yb = ys - f * 0.25
        mb.rbox("AB_CabSeat", (x - 0.23, x + 0.23), sorted((yb, yb - f * 0.1)), (zfl + 0.5, zfl + 1.2), r=0.04, seg=3)
        col.box("AB_Black", (x - 0.25, x + 0.25), (ys - 0.25, ys + 0.25), (zfl, zfl + 0.5))
    mb.box("AB_CabWall", (-hw + 0.045, -0.36), (y_back - 0.025, y_back + 0.025), (zfl, roof - 0.08))
    mb.box("AB_CabWall", (0.36, hw - 0.045), (y_back - 0.025, y_back + 0.025), (zfl, roof - 0.08))
    mb.box("AB_CabWall", (-0.36, 0.36), (y_back - 0.025, y_back + 0.025), (zfl + 1.95, roof - 0.08))
    mb.rbox("AB_WallGrey", (-0.355, 0.355), (y_back - 0.018, y_back + 0.018), (zfl + 0.01, zfl + 1.94), r=0.006)
    col.box("AB_Black", (-hw, hw), (y_back - 0.025, y_back + 0.025), (zfl, roof))
    mb.rbox("AB_Lamp", (-0.3, 0.3), sorted((y1 - f * 0.9, y1 - f * 0.4)), (roof - 0.12, roof - 0.09), r=0.01)
    mb.box("AB_FloorAisle", (-hw + 0.05, hw - 0.05), sorted((y_back, y_front - f * 0.2)), (zfl - 0.04, zfl))


def finish_vehicle(root, collection, shell, parts, weather=None, colmesh=None, extra=()):
    """box-UV the built meshes, parent everything under the root."""
    objs = [shell] + [p.finish(collection, smooth_angle=35) if isinstance(p, MB) else p for p in parts]
    objs += list(extra)
    for o in objs:
        box_uv(o, 0.5)
    if weather is not None:
        objs.append(weather.finish(collection))
    if colmesh is not None:
        co = colmesh.finish(collection)
        co.display_type = 'WIRE'
        co.hide_render = True
        objs.append(co)
    for o in objs:
        set_parent(o, root)
    return root
