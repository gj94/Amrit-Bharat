"""Class-specific bogies and vinyl-wrap pattern textures for the extra stock.

Axle spacings come from the callers (published figures where known):
  WAP-4   Flexicoil Mark-1    1,735 + 2,160 mm   (RDSO general arrangement, via IJMER 2014 paper)
  WDM-3A  Alco trimount       1,702 + 2,108 mm   (class specification)
  WDM-3D  HAHS                1,900 + 1,900 mm   (class specification)
  WDP-4*  EMD HTSC            2,083 + 2,134 mm   (RDSO WDP4D diagram book, read from the drawing)
  EMU etc ICF all-welded      2,896 mm           (SCR bogie notes)
"""
import math
import os
import bpy
from mathutils import Vector
import ablib
from ablib import MB, empty, set_parent, set_origin
import bogies

BOGIE_STYLES = {
    # cast frame with bolster; primary coils over the axleboxes, secondary nests between the axles
    "flexicoil": dict(equal=False, bolster=True, brake="clasp", fabricated=False, big=False),
    # cast frame with equaliser beams and springs seated on them
    "trimount": dict(equal=True, bolster=False, brake="clasp", fabricated=False, big=False),
    # fabricated box-section side frames
    "hahs": dict(equal=False, bolster=False, brake="clasp", fabricated=True, big=False),
    # cast bolsterless truck, tall coil springs, tread brake units
    "htsc": dict(equal=False, bolster=False, brake="tbu", fabricated=False, big=True),
}


def loco_bogie(name, collection, yc, axles, style, parent=None, R=0.546, hx=1.04, motors=True):
    """Loco bogie in one of BOGIE_STYLES. axles = offsets from the pivot."""
    st = BOGIE_STYLES[style]
    root = empty(name, (0, yc, 1.1), collection)
    mb = MB(name + "_Frame")
    ax = sorted(axles)
    a0, a1 = ax[0] - 0.74, ax[-1] + 0.74
    zt, zb = 1.05, 0.8
    pairs = list(zip(ax, ax[1:]))
    for s in (1, -1):
        x = s * hx
        # ---- side frame
        if st["fabricated"]:
            side = [(a0, zb), (a1, zb), (a1 - 0.25, zt), (a0 + 0.25, zt)]
            mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.1, x + 0.1)
            for y in (a0 + 0.5, (a0 + a1) / 2, a1 - 0.5):
                mb.rbox("AB_Bogie", (x - 0.11, x + 0.11), (yc + y - 0.02, yc + y + 0.02), (zb, zt), r=0.004, seg=1)
        else:
            side = [(a0, 0.9)]
            for a in ax:
                side += [(a - 0.5, 0.78), (a - 0.34, 0.64), (a + 0.34, 0.64), (a + 0.5, 0.78)]
            side += [(a1, 0.9), (a1, zt - 0.02), (a1 - 0.3, zt), (a0 + 0.3, zt), (a0, zt - 0.02)]
            mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.11, x + 0.11)
            mb.rbox("AB_Bogie", (x - 0.15, x + 0.15), (yc + a0 + 0.2, yc + a1 - 0.2), (zt - 0.03, zt + 0.04), r=0.02)
            for (p, q) in pairs:
                m_ = (p + q) / 2
                mb.cyl("AB_Black", (s * (hx + 0.105), yc + m_, 0.9), (s * (hx + 0.112), yc + m_, 0.9), 0.07, seg=14)
        # ---- per axle: axlebox, pedestal jaws with binder, primary springs, brakes
        for a in ax:
            y = yc + a
            mb.cyl("AB_Bogie", (s * (hx - 0.08), y, R), (s * (hx + 0.15), y, R), 0.17, seg=22)
            mb.cyl("AB_SteelDark", (s * (hx + 0.15), y, R), (s * (hx + 0.19), y, R), 0.125, seg=22)
            for k in range(6):
                an = math.radians(60 * k)
                p = Vector((s * (hx + 0.19), y + 0.09 * math.cos(an), R + 0.09 * math.sin(an)))
                mb.cyl("AB_Black", p, p + Vector((s * 0.012, 0, 0)), 0.012, seg=6)
            for e in (1, -1):
                mb.rbox("AB_Bogie", (x - 0.12, x + 0.12), sorted((y + e * 0.2, y + e * 0.27)), (R - 0.24, 0.66), r=0.01, seg=1)
            mb.rbox("AB_SteelDark", (x - 0.1, x + 0.1), (y - 0.3, y + 0.3), (R - 0.27, R - 0.22), r=0.008, seg=1)
            if not st["equal"]:
                sr, wire = (0.115, 0.028) if st["big"] else (0.085, 0.02)
                top = zb - 0.02 if st["fabricated"] else 0.74
                off = 0.15 if st["big"] else 0.0
                for d in ((-0.33, 0.33) if st["big"] else (-0.3, 0.3)):
                    xs = s * (hx + off)
                    mb.rbox("AB_Bogie", sorted((s * (hx - 0.13), s * (hx + off + 0.13))), (y + d - 0.13, y + d + 0.13), (R + 0.06, R + 0.12), r=0.015, seg=1)
                    bogies.helix(mb, "AB_Spring", (xs, y + d, R + 0.12), sr, wire, top - R - 0.12, turns=3.5 if st["big"] else 4)
                    if st["big"]:
                        mb.cyl("AB_Rubber", (xs, y + d, top), (xs, y + d, top + 0.05), sr + 0.02, seg=16)
                        mb.rbox("AB_Bogie", sorted((s * (hx - 0.05), s * (hx + off + 0.15))), (y + d - 0.15, y + d + 0.15), (top + 0.05, top + 0.11), r=0.015, seg=1)
                bogies.damper(mb, (x + s * (0.2 + off), y, R + 0.02), (x + s * (0.2 + off), y, zt - 0.05), r=0.034)
            if st["brake"] == "clasp":
                for e in (1, -1):
                    yb = y + e * (R + 0.03)
                    mb.rbox("AB_Black", sorted((s * 0.76, s * 0.93)), sorted((yb, yb + e * 0.07)), (R - 0.17, R + 0.17), r=0.015)
                    mb.cyl("AB_SteelDark", (s * 0.845, yb + e * 0.075, R + 0.12), (s * 0.845, yb + e * 0.11, zb + 0.05), 0.022, seg=6)
                mb.tube("AB_SteelDark", [(s * 0.845, y - R - 0.1, R - 0.2), (s * 0.845, y + R + 0.1, R - 0.2)], 0.018, seg=6)
            else:
                e = 1 if a >= (ax[0] + ax[-1]) / 2 else -1
                yb = y + e * (R + 0.02)
                mb.rbox("AB_Black", sorted((s * 0.78, s * 0.92)), sorted((yb, yb + e * 0.06)), (R - 0.14, R + 0.14), r=0.015)
                mb.rbox("AB_SteelDark", sorted((s * 0.74, s * 0.98)), sorted((yb + e * 0.06, yb + e * 0.3)), (R - 0.12, R + 0.16), r=0.03)
                mb.cyl("AB_SteelDark", (s * 0.86, yb + e * 0.3, R + 0.02), (s * 0.86, yb + e * 0.42, R + 0.02), 0.085, seg=12)
        # ---- equaliser beams with springs seated on them (trimount)
        if st["equal"]:
            xe = s * (hx + 0.17)
            for p, q in pairs:
                pts = [(xe, yc + p, R + 0.2), (xe, yc + p + 0.32, R + 0.2), (xe, yc + p + 0.5, R + 0.0),
                       (xe, yc + q - 0.5, R + 0.0), (xe, yc + q - 0.32, R + 0.2), (xe, yc + q, R + 0.2)]
                for (u, v) in zip(pts, pts[1:]):
                    um, vm = Vector(u), Vector(v)
                    mb.tube("AB_Bogie", [um, vm], 0.045, seg=6)
                    mb.tube("AB_Bogie", [um + Vector((0, 0, 0.07)), vm + Vector((0, 0, 0.07))], 0.045, seg=6)
                for f in (0.36, 0.64):
                    ys_ = yc + p + (q - p) * f
                    mb.rbox("AB_Bogie", (xe - 0.11, xe + 0.11), (ys_ - 0.11, ys_ + 0.11), (R + 0.08, R + 0.13), r=0.012, seg=1)
                    bogies.helix(mb, "AB_Spring", (xe, ys_, R + 0.13), 0.085, 0.022, zb - R - 0.13 + 0.06, turns=4)
            mb.rbox("AB_Bogie", sorted((s * (hx + 0.05), s * (hx + 0.3))), (yc + ax[0] + 0.25, yc + ax[-1] - 0.25), (zb + 0.03, zb + 0.1), r=0.015, seg=1)
        # ---- secondary springs between the axles (bolster nests)
        if st["bolster"]:
            xs = s * (hx + 0.2)
            for p, q in pairs:
                m_ = yc + (p + q) / 2
                mb.rbox("AB_Bogie", (xs - 0.17, xs + 0.17), (m_ - 0.36, m_ + 0.36), (0.56, 0.62), r=0.02)
                for d in (-0.18, 0.18):
                    bogies.helix(mb, "AB_Spring", (xs, m_ + d, 0.62), 0.12, 0.026, 0.36, turns=3.5, ppt=12)
                    bogies.helix(mb, "AB_Spring", (xs, m_ + d, 0.62), 0.07, 0.018, 0.36, turns=4.5, ppt=10)
                mb.rbox("AB_Bogie", (xs - 0.17, xs + 0.17), (m_ - 0.36, m_ + 0.36), (0.98, 1.05), r=0.02)
                for d in (-0.4, 0.4):
                    mb.rbox("AB_SteelDark", (xs - 0.02, xs + 0.02), (m_ + d - 0.025, m_ + d + 0.025), (0.5, 1.02), r=0.006, seg=1)
        # ---- frame-mounted brake cylinders (clasp gear)
        if st["brake"] == "clasp":
            for i, a in enumerate(ax):
                yb_ = yc + a + (0.62 if i < len(ax) - 1 else -0.62)
                zc = zt + 0.13
                mb.cyl("AB_SteelDark", (s * (hx + 0.02), yb_ - 0.2, zc), (s * (hx + 0.02), yb_ + 0.16, zc), 0.085, seg=14)
                mb.cyl("AB_SteelDark", (s * (hx + 0.02), yb_ - 0.22, zc), (s * (hx + 0.02), yb_ - 0.2, zc), 0.105, seg=14)
                mb.cyl("AB_Steel", (s * (hx + 0.02), yb_ + 0.16, zc), (s * (hx + 0.02), yb_ + 0.3, zc), 0.02, seg=8)
        # ---- ends: sand boxes with delivery pipes, life guards
        for e, ay in ((1, a1), (-1, a0)):
            mb.rbox("AB_Under", (x - 0.14, x + 0.14), sorted((yc + ay - e * 0.36, yc + ay - e * 0.04)), (0.64, 1.0), r=0.03)
            mb.cyl("AB_SteelDark", (x, yc + ay - e * 0.2, 1.0), (x, yc + ay - e * 0.2, 1.03), 0.07, seg=10)
            mb.tube("AB_Black", [(x, yc + ay - e * 0.2, 0.64), (x - s * 0.12, yc + ay - e * 0.3, 0.3), (x - s * 0.2, yc + ay - e * 0.38, 0.1)], 0.015, seg=6)
            mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((yc + ay, yc + ay + e * 0.1)), (0.12, 0.88), r=0.01)
        if st["big"]:
            bogies.damper(mb, (s * (hx + 0.34), yc + ax[0] + 0.5, 0.98), (s * (hx + 0.34), yc + ax[0] + 1.9, 1.04), r=0.045)
    # ---- transoms, end beams, pivot, traction link, motors
    for e, ay in ((1, a1), (-1, a0)):
        mb.rbox("AB_Bogie", (-hx - 0.12, hx + 0.12), sorted((yc + ay - e * 0.18, yc + ay)), (0.8, zt), r=0.02)
    for p, q in pairs:
        m_ = yc + (p + q) / 2
        mb.rbox("AB_Bogie", (-hx, hx), (m_ - 0.14, m_ + 0.14), (0.72, 0.98), r=0.03)
    mb.cyl("AB_SteelDark", (0, yc, 0.9), (0, yc, 1.12), 0.22, seg=18)
    mb.cyl("AB_Bogie", (0, yc, 1.08), (0, yc, 1.14), 0.3, seg=18)
    if st["big"]:
        mb.tube("AB_SteelDark", [(0.35, yc + ax[0] + 0.3, 0.55), (0.35, yc + ax[-1] - 0.2, 0.62)], 0.035, seg=8)
    if motors:
        mid = (ax[0] + ax[-1]) / 2
        for i, a in enumerate(ax):
            e = -1 if a > mid + 0.3 else 1
            y = yc + a + e * 0.62
            mb.cyl("AB_Under", (-0.7, y, R - 0.02), (0.58, y, R - 0.02), 0.36, seg=22)
            for k in range(6):
                xx = -0.6 + k * 0.21
                mb.rbox("AB_Under", (xx, xx + 0.06), (y - 0.38, y + 0.38), (R - 0.02, R + 0.34), r=0.01)
            mb.rbox("AB_Under", (0.58, 0.76), sorted((y - e * 0.1, yc + a - e * 0.05)), (0.2, 0.8), r=0.06)
            mb.rbox("AB_Black", (-0.5, 0.4), (y - 0.2, y + 0.2), (R + 0.34, R + 0.4), r=0.02)
    frame = mb.finish(collection, smooth_angle=35)
    set_origin(frame, (0, yc, 1.1))
    set_parent(frame, root)
    for i, a in enumerate(sorted(ax, reverse=True)):
        ws = bogies._wheelset(f"{name}_Wheelset{i + 1}", collection, yc + a, R, axle_r=0.105)
        set_parent(ws, root)
    if parent:
        set_parent(root, parent)
    return root


def icf_bogie(name, collection, yc, parent=None, R=0.476, wb=2.896, motors=False):
    """ICF all-welded bogie as used under EMU / MEMU / DEMU stock: coil primary springs with
    dashpots on the axlebox wings, bolster on coil springs carried by a spring plank hung from
    swing links, clasp brakes."""
    root = empty(name, (0, yc, 0.95), collection)
    mb = MB(name + "_Frame")
    hb = wb / 2
    side = [(-hb - 0.5, 0.66), (hb + 0.5, 0.66), (hb + 0.5, 0.8), (0.8, 0.8), (0.62, 0.9), (-0.62, 0.9), (-0.8, 0.8), (-hb - 0.5, 0.8)]
    for s in (1, -1):
        x = s * 1.08
        mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.075, x + 0.075)
        for e in (1, -1):
            y = yc + e * hb
            mb.cyl("AB_Bogie", (s * 1.0, y, R), (s * 1.2, y, R), 0.15, seg=20)
            mb.cyl("AB_SteelDark", (s * 1.2, y, R), (s * 1.235, y, R), 0.11, seg=20)
            mb.rbox("AB_Bogie", (x - 0.11, x + 0.11), (y - 0.38, y + 0.38), (R - 0.05, R + 0.04), r=0.015)
            for d in (-0.27, 0.27):
                mb.cyl("AB_SteelDark", (x, y + d, R + 0.04), (x, y + d, 0.6), 0.045, seg=10)
                bogies.helix(mb, "AB_Spring", (x, y + d, R + 0.04), 0.085, 0.018, 0.66 - R - 0.04, turns=4.5)
            for d in (-1, 1):
                yb = y + d * (R + 0.03)
                mb.rbox("AB_Black", sorted((s * 0.74, s * 0.88)), sorted((yb, yb + d * 0.06)), (R - 0.15, R + 0.15), r=0.012)
                mb.cyl("AB_SteelDark", (s * 0.81, yb + d * 0.07, R + 0.1), (s * 0.81, yb + d * 0.1, 0.68), 0.018, seg=6)
        for d in (-0.2, 0.2):
            bogies.helix(mb, "AB_Spring", (s * 0.98, yc + d, 0.34), 0.11, 0.024, 0.3, turns=3.5, ppt=12)
        for d in (-0.44, 0.44):
            mb.rbox("AB_SteelDark", (s * 1.16 - 0.018, s * 1.16 + 0.018), (yc + d - 0.03, yc + d + 0.03), (0.3, 0.84), r=0.006, seg=1)
        bogies.damper(mb, (s * 1.2, yc, 0.36), (s * 1.2, yc, 0.86), r=0.035)
        mb.rbox("AB_Bogie", sorted((s * 0.82, s * 1.22)), (yc - 0.32, yc + 0.32), (0.64, 0.82), r=0.03)
    mb.rbox("AB_Bogie", (-1.2, 1.2), (yc - 0.34, yc + 0.34), (0.27, 0.34), r=0.015)
    mb.rbox("AB_Bogie", (-1.0, 1.0), (yc - 0.24, yc + 0.24), (0.66, 0.8), r=0.03)
    mb.cyl("AB_SteelDark", (0, yc, 0.8), (0, yc, 0.96), 0.16, seg=16)
    for e in (1, -1):
        mb.rbox("AB_Bogie", (-1.15, 1.15), sorted((yc + e * (hb + 0.38), yc + e * (hb + 0.5))), (0.66, 0.8), r=0.02)
        mb.rbox("AB_Bogie", (-1.0, 1.0), sorted((yc + e * 0.5, yc + e * 0.62)), (0.66, 0.8), r=0.02)
        mb.cyl("AB_SteelDark", (0.45, yc + e * 0.62, 0.72), (0.45, yc + e * 0.98, 0.72), 0.085, seg=12)
        mb.tube("AB_SteelDark", [(-0.82, yc + e * (hb - 0.52), R), (0.82, yc + e * (hb - 0.52), R)], 0.025, seg=6)
        if motors:
            y = yc + e * (hb - 0.58)
            mb.cyl("AB_Under", (-0.62, y, R), (0.5, y, R), 0.31, seg=20)
            mb.rbox("AB_Under", (0.5, 0.66), sorted((y - e * 0.1, yc + e * hb + e * 0.05)), (0.16, 0.72), r=0.05)
    frame = mb.finish(collection, smooth_angle=35)
    set_origin(frame, (0, yc, 0.95))
    set_parent(frame, root)
    for i, e in enumerate((1, -1)):
        ws = bogies._wheelset(f"{name}_Wheelset{i + 1}", collection, yc + e * hb, R)
        set_parent(ws, root)
    if parent:
        set_parent(root, parent)
    return root


# ---------------------------------------------------------------- pattern textures (vinyl wraps)
def pattern_textures(n=512):
    """Tileable RGB patterns multiplied onto a base colour: Tejas wavy lines, Humsafar damask."""
    import numpy as np
    u = (np.arange(n) + 0.5) / n
    U, Vv = np.meshgrid(u, u)
    out = {}
    phase = Vv * 36 + 0.55 * np.sin(2 * np.pi * U * 3) + 0.2 * np.sin(2 * np.pi * U * 7)
    line = (0.5 + 0.5 * np.cos(2 * np.pi * phase)) ** 3
    rgb = np.ones((n, n, 4), np.float32)
    rgb[..., 1] = 1 - 0.26 * line
    rgb[..., 2] = 1 - 0.6 * line
    out["tejas"] = rgb

    def motif(cu, cv):
        du, dv = ((U * 2 - cu + 0.5) % 1 - 0.5), ((Vv * 2 - cv + 0.5) % 1 - 0.5)
        r = np.sqrt(du * du + dv * dv)
        th = np.arctan2(dv, du)
        petal = 0.105 * (0.55 + 0.45 * np.abs(np.cos(2 * th))) + 0.02 * np.cos(8 * th)
        ring = np.abs(r - 0.17) < 0.012
        return (r < petal) | ring | (r < 0.03)
    mask = np.zeros((n, n), bool)
    for cu, cv in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75), (0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)):
        mask |= motif(cu, cv)
    g = np.where(mask, 1.0, 0.8).astype(np.float32)
    rgb = np.ones((n, n, 4), np.float32)
    rgb[..., 0] = rgb[..., 1] = rgb[..., 2] = g
    out["damask"] = rgb
    for key, px in out.items():
        name = f"AB_tex_{key}"
        img = bpy.data.images.get(name) or bpy.data.images.new(name, n, n, alpha=True)
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw = os.path.join(ablib.TEX_DIR, f"{key}.png")
        img.file_format = 'PNG'
        img.save()
        img.pack()
        ablib.TEX[key] = img


def mesh_guard(mb, P, uc, vc, w, h, nu=11, nv=7, m="AB_Mesh", stand=0.05):
    """Wire-mesh stone guard in front of a windscreen. P(u, v, d) maps onto the (possibly raked)
    front face; the guard stands `stand` proud of it on a frame."""
    t = 0.006
    for k in range(nu + 1):
        u = uc - w / 2 + w * k / nu
        mb.tube(m, [P(u, vc - h / 2, stand), P(u, vc + h / 2, stand)], t if 0 < k < nu else 0.011, seg=4, caps=False)
    for k in range(nv + 1):
        v = vc - h / 2 + h * k / nv
        mb.tube(m, [P(uc - w / 2, v, stand), P(uc + w / 2, v, stand)], t if 0 < k < nv else 0.011, seg=4, caps=False)
    for du in (-1, 1):
        for dv in (-1, 1):
            mb.tube(m, [P(uc + du * w / 2, vc + dv * h / 2, 0.0), P(uc + du * w / 2, vc + dv * h / 2, stand)], 0.009, seg=4)


def mesh_cowcatcher(mb, y_beam, e, hw=1.3, z0=0.22, z1=0.84, m="AB_Under"):
    """Indian-pattern cattle guard: a slightly raked frame filled with a square bar grid."""
    yb, yf = y_beam + e * 0.04, y_beam + e * 0.3
    fr = [(-hw, yb, z1), (-hw, yf, z0), (hw, yf, z0), (hw, yb, z1)]
    mb.tube(m, fr + [fr[0]], 0.03, seg=6)
    for k in range(1, 13):
        x = -hw + 2 * hw * k / 13
        mb.tube(m, [(x, yb, z1), (x, yf, z0)], 0.014, seg=4, caps=False)
    for k in range(1, 5):
        f = k / 5
        mb.tube(m, [(-hw, yb + (yf - yb) * f, z1 + (z0 - z1) * f), (hw, yb + (yf - yb) * f, z1 + (z0 - z1) * f)], 0.014, seg=4, caps=False)
    mb.rbox(m, (-hw - 0.03, hw + 0.03), sorted((yf - e * 0.02, yf + e * 0.03)), (z0 - 0.06, z0 + 0.03), r=0.01, seg=1)
    for s in (1, -1):
        mb.tube(m, [(s * hw, yb, z1), (s * hw, y_beam - e * 0.35, z1 - 0.05)], 0.028, seg=6)
        mb.tube(m, [(s * hw, yf, z0), (s * hw, y_beam - e * 0.35, z0 + 0.25)], 0.028, seg=6)


def plate_cowcatcher(mb, y_beam, e, hw=1.35, z0=0.2, z1=0.86, m="AB_Under"):
    """Solid plate cattle guard (EMD / newer Alco locos): an angled plate with a V toe."""
    yb, yf = y_beam + e * 0.03, y_beam + e * 0.38
    rings = [[(-hw, yb, z1), (hw, yb, z1), (hw, yb - e * 0.04, z1), (-hw, yb - e * 0.04, z1)],
             [(-hw + 0.12, yf, z0), (hw - 0.12, yf, z0), (hw - 0.12, yf - e * 0.04, z0), (-hw + 0.12, yf - e * 0.04, z0)]]
    mb.loft(m, rings)
    for x in (-hw * 0.5, 0.0, hw * 0.5):
        mb.rbox(m, (x - 0.02, x + 0.02), sorted((yb - e * 0.3, yb)), (z0 + 0.25, z1), r=0.005, seg=1)


def cab_extras(mb, f, y_front, y_back, zfl, hw, roof, desk_w):
    """Extra driving-desk and cab fittings on top of stocklib.cab_fittings (same arguments):
    brake valve handles, switch rows, a second display with text rows, footrest, hand brake wheel,
    extinguisher, cab fan, sun visors, cabinet on the back wall."""
    y1 = y_front - f * 0.95                     # crew-side edge of the desk

    def top(d):                                 # desk-top height d metres in from the crew-side edge
        return zfl + 0.78 + min(d, 0.3) * 0.14 / 0.3 + max(0.0, d - 0.3) * 0.08 / 0.4
    # automatic (A9) and independent (SA9) brake valves on a pedestal at the left
    mb.rbox("AB_Console", (-desk_w - 0.02, -desk_w + 0.42), sorted((y1 - f * 0.02, y1 + f * 0.32)), (zfl + 0.6, top(0.1) + 0.03), r=0.02)
    for i, x in enumerate((-desk_w + 0.1, -desk_w + 0.3)):
        yy = y1 + f * 0.16
        mb.cyl("AB_SteelDark", (x, yy, top(0.16)), (x, yy, top(0.16) + 0.14), 0.05, seg=12)
        mb.tube("AB_Red" if i == 0 else "AB_Yellow", [(x, yy, top(0.16) + 0.14), (x + 0.03, yy - f * 0.16, top(0.16) + 0.17)], 0.014, seg=6)
        mb.sphere("AB_Black", (x + 0.03, yy - f * 0.16, top(0.16) + 0.17), 0.024, seg=8, rings=4)
    # rows of rotary / toggle switches with indicator lamps on the right
    for r in range(3):
        for c in range(9):
            x = 0.34 + c * 0.065
            d = 0.07 + r * 0.075
            yy = y1 + f * d
            mb.cyl("AB_Black", (x, yy, top(d)), (x, yy, top(d) + 0.018), 0.016, seg=8)
            if r == 2:
                mb.box(("AB_LED", "AB_ScreenGreen", "AB_LEDRed")[c % 3], (x - 0.012, x + 0.012), sorted((yy + f * 0.03, yy + f * 0.05)), (top(d + 0.04), top(d + 0.04) + 0.006))
    # second display with status rows, in a hooded housing
    xs, yd = 0.72, y1 + f * 0.27
    mb.rbox("AB_Black", (xs - 0.19, xs + 0.19), sorted((yd, yd + f * 0.07)), (zfl + 0.92, zfl + 1.2), r=0.012)
    mb.box("AB_ScreenB", (xs - 0.16, xs + 0.16), sorted((yd - f * 0.002, yd)), (zfl + 0.95, zfl + 1.17))
    for r in range(6):
        ln = 0.1 + 0.03 * ((r * 5) % 6)
        mb.box("AB_ScreenAmber" if r in (1, 4) else "AB_ScreenGreen", (xs - 0.14, xs - 0.14 + ln), sorted((yd - f * 0.004, yd - f * 0.002)), (zfl + 1.13 - r * 0.031, zfl + 1.142 - r * 0.031))
    # speed dial markings on the main display
    for k in range(13):
        a = math.radians(215 - k * 20.8)
        cx, cz = 0.085 * math.cos(a), zfl + 1.05 + 0.085 * math.sin(a)
        dd = 0.007 if k % 3 == 0 else 0.004
        mb.box("AB_ScreenLine", (cx - dd, cx + dd), sorted((y1 + f * 0.234, y1 + f * 0.238)), (cz - dd, cz + dd))
    mb.tube("AB_ScreenAmber", [(0.0, y1 + f * 0.236, zfl + 1.05), (-0.04, y1 + f * 0.236, zfl + 1.115)], 0.004, seg=4)
    # footrest, pedals
    mb.tube("AB_Steel", [(-desk_w + 0.1, y1 - f * 0.12, zfl + 0.14), (desk_w - 0.1, y1 - f * 0.12, zfl + 0.14)], 0.016, seg=8)
    for x in (-0.72, -0.5):
        mb.rbox("AB_Black", (x - 0.05, x + 0.05), sorted((y1 - f * 0.18, y1 - f * 0.02)), (zfl + 0.03, zfl + 0.06), r=0.01, seg=1)
    # back wall: hand brake wheel, extinguisher, equipment cabinet, coat hooks
    yb = y_back + f * 0.04
    xw = -hw + 0.42
    mb.lathe("AB_Red", (xw, yb + f * 0.1, zfl + 1.1), (0, 1, 0), [(0.0, 0.2), (0.03, 0.2), (0.03, 0.23), (0.0, 0.23)], seg=22)
    for k in range(3):
        a = math.radians(60 * k)
        mb.tube("AB_Red", [(xw - 0.21 * math.cos(a), yb + f * 0.115, zfl + 1.1 - 0.21 * math.sin(a)), (xw + 0.21 * math.cos(a), yb + f * 0.115, zfl + 1.1 + 0.21 * math.sin(a))], 0.009, seg=5)
    mb.cyl("AB_SteelDark", (xw, yb, zfl + 1.1), (xw, yb + f * 0.12, zfl + 1.1), 0.03, seg=10)
    xe = hw - 0.3
    mb.cyl("AB_Red", (xe, yb + f * 0.1, zfl + 0.05), (xe, yb + f * 0.1, zfl + 0.5), 0.07, seg=14)
    mb.sphere("AB_Red", (xe, yb + f * 0.1, zfl + 0.5), 0.07, seg=14, rings=6)
    mb.cyl("AB_Black", (xe, yb + f * 0.1, zfl + 0.55), (xe, yb + f * 0.1, zfl + 0.62), 0.02, seg=8)
    mb.rbox("AB_WallGrey", sorted((hw - 0.75, hw - 0.48)), sorted((yb, yb + f * 0.22)), (zfl + 0.9, zfl + 1.75), r=0.015)
    for k in range(4):
        mb.box("AB_Black", (hw - 0.72 + k * 0.06, hw - 0.69 + k * 0.06), sorted((yb + f * 0.22, yb + f * 0.224)), (zfl + 1.5, zfl + 1.62))
    # ceiling: cab fan on a bracket, sun visors, grab handle
    zc = roof - 0.06
    xf, yf = hw - 0.5, y1 - f * 0.1
    mb.tube("AB_SteelDark", [(xf, yf, zc), (xf, yf, zc - 0.2), (xf, yf + f * 0.06, zc - 0.24)], 0.012, seg=6)
    mb.cyl("AB_SteelDark", (xf, yf + f * 0.03, zc - 0.24), (xf, yf + f * 0.12, zc - 0.24), 0.04, seg=12)
    for yy in (0.1, 0.16):
        mb.lathe("AB_Steel", (xf, yf + f * yy, zc - 0.24), (0, 1, 0), [(-0.003, 0.13), (0.003, 0.13), (0.003, 0.136), (-0.003, 0.136)], seg=22)
    for k in range(3):
        a = math.radians(120 * k)
        mb.tube("AB_WallGrey", [(xf, yf + f * 0.13, zc - 0.24), (xf + 0.11 * math.cos(a), yf + f * 0.13, zc - 0.24 + 0.11 * math.sin(a))], 0.02, seg=4)


def extra_materials():
    from ablib import _mk
    pattern_textures()
    _mk("AB_OxideRed", "#9C3324", rough=0.6, tex="paint_loco", nrm="paint_n")
    _mk("AB_WapOrange", "#D2462A", rough=0.5, coat=0.1, tex="paint_loco", nrm="paint_n")
    _mk("AB_LocoBlue", "#2458A6", rough=0.55, tex="paint_loco", nrm="paint_n")
    _mk("AB_LocoCream", "#E4DDC6", rough=0.55, tex="paint_loco", nrm="paint_n")
    _mk("AB_LocoWhite", "#E7E6E0", rough=0.55, tex="paint_loco", nrm="paint_n")
    _mk("AB_LocoYellow", "#E8B424", rough=0.55, tex="paint_loco", nrm="paint_n")
    _mk("AB_SkirtGrey", "#55585C", rough=0.6, tex="paint_loco", nrm="paint_n")
    _mk("AB_HandrailYellow", "#E2B21C", rough=0.5)
    _mk("AB_Mesh", "#2A2C2E", metal=0.6, rough=0.5)
