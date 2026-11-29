"""Detailed bogies: LHB FIAT coach bogie and WAP-5 Bo-Bo flexicoil bogie.

Each bogie is an empty (curve pivot) holding a frame mesh and two wheelset
objects whose origins sit on the axle centre (spin about local X).
"""
import math
from mathutils import Vector
from ablib import MB, empty, set_origin, set_parent


def wheel_profile(R):
    return [(0.76, 0.09), (0.95, 0.09), (0.95, 0.135), (0.885, 0.15),
            (0.875, R - 0.077), (0.9325, R - 0.062),
            (0.9325, R - 0.006), (0.925, R - 0.002), (0.835, R + 0.002),
            (0.825, R + 0.0125), (0.815, R + 0.03), (0.80, R + 0.027),
            (0.7975, R + 0.0125), (0.7975, R - 0.062), (0.845, R - 0.077),
            (0.835, 0.15), (0.76, 0.135)]


WHEEL_MATS = (["AB_Wheel"] * 6 + ["AB_WheelTread"] * 6 + ["AB_Wheel"] * 5)


def helix(mb, m, c, r, wire, h, turns=5, axis='z', ppt=10):
    c = Vector(c)
    pts = []
    n = int(turns * ppt)
    for i in range(n + 1):
        a = 2 * math.pi * i / ppt
        t = h * i / n
        if axis == 'z':
            pts.append(c + Vector((r * math.cos(a), r * math.sin(a), t)))
    mb.tube(m, pts, wire, seg=6, caps=True)


def damper(mb, p0, p1, r=0.04):
    p0, p1 = Vector(p0), Vector(p1)
    mid = p0.lerp(p1, 0.55)
    mb.cyl("AB_Black", p0, mid, r, seg=10)
    mb.cyl("AB_SteelDark", mid, p1, r * 0.55, seg=8)
    for p in (p0, p1):
        mb.sphere("AB_Rubber", p, r * 1.1, seg=8, rings=4)


def _wheelset(name, coll, y, R, disc=None, axle_r=0.085, box_r=0.13, wheel_disc=False):
    mb = MB(name)
    z = R
    c = Vector((0, y, z))
    for s in (1, -1):
        prof = [(s * t, r) for t, r in wheel_profile(R)]
        mb.lathe("AB_Wheel", c, (1, 0, 0), prof, seg=48, mats=WHEEL_MATS)
        if wheel_disc:
            # wheel-mounted brake discs bolted to both faces of the web
            for t0, t1 in ((0.805, 0.835), (0.888, 0.918)):
                mb.lathe("AB_Steel", c, (1, 0, 0), [(s * t0, 0.2), (s * t1, 0.2), (s * t1, R - 0.08), (s * t0, R - 0.08)], seg=40)
            for k in range(10):
                a = 2 * math.pi * k / 10
                p = c + Vector((s * 0.92, math.cos(a) * 0.24, math.sin(a) * 0.24))
                mb.cyl("AB_SteelDark", p, p + Vector((s * 0.015, 0, 0)), 0.016, seg=6)
        if disc:
            t0, t1 = (0.33, 0.44)
            dp = [(s * t0, 0.17), (s * t1, 0.17), (s * t1, disc), (s * t0, disc)]
            mb.lathe("AB_Steel", c, (1, 0, 0), dp, seg=36)
            mb.lathe("AB_SteelDark", c, (1, 0, 0), [(s * 0.3, 0.09), (s * 0.47, 0.09), (s * 0.47, 0.17), (s * 0.3, 0.17)], seg=24)
        # journal / axle end inside the axle box
        mb.cyl("AB_SteelDark", (s * 0.95, y, z), (s * 1.12, y, z), axle_r * 0.85, seg=16)
    mb.cyl("AB_SteelDark", (-0.95, y, z), (0.95, y, z), axle_r, seg=20)
    o = mb.finish(coll, smooth_angle=35)
    set_origin(o, (0, y, z))
    return o


def coach_bogie(name, coll, yc, parent=None):
    """LHB FIAT bogie: wheelbase 2.56 m, 915 mm wheels, axle-mounted disc brakes."""
    R = 0.4575
    root = empty(name, (0, yc, 0.95), coll)
    mb = MB(name + "_Frame")
    hb = 1.28
    side = [(-1.75, 0.70), (-1.5, 0.66), (-1.05, 0.66), (-0.85, 0.53), (0.85, 0.53),
            (1.05, 0.66), (1.5, 0.66), (1.75, 0.70), (1.75, 0.83), (1.05, 0.84),
            (0.8, 0.72), (-0.8, 0.72), (-1.05, 0.84), (-1.75, 0.83)]
    for s in (1, -1):
        x = s * 1.0
        mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.1, x + 0.1)
        for e in (1, -1):
            y = yc + e * hb
            # axle box with wings and cover
            mb.cyl("AB_Bogie", (s * 0.98, y, R), (s * 1.17, y, R), 0.13, seg=20)
            mb.cyl("AB_SteelDark", (s * 1.17, y, R), (s * 1.2, y, R), 0.1, seg=20)
            mb.cyl("AB_Black", (s * 1.2, y, R), (s * 1.24, y, R + 0.02), 0.025, seg=8)
            mb.rbox("AB_Bogie", (x - 0.11, x + 0.11), (y - 0.36, y + 0.36), (R + 0.04, R + 0.1), r=0.015)
            for d in (-0.27, 0.27):
                helix(mb, "AB_Spring", (x, y + d, R + 0.1), 0.075, 0.016, 0.56 - R + 0.1 - 0.03, turns=4.5)
                helix(mb, "AB_Spring", (x, y + d, R + 0.1), 0.045, 0.012, 0.56 - R + 0.1 - 0.03, turns=5.5)
            # primary vertical damper
            damper(mb, (x + s * 0.14, y - e * 0.42, R - 0.05), (x + s * 0.14, y - e * 0.42, 0.78), r=0.035)
            # control arm
            mb.rbox("AB_Bogie", (x - 0.05, x + 0.05), sorted((y - e * 0.1, y - e * 0.55)), (R - 0.12, R - 0.04), r=0.015)
        # secondary flexicoil springs (nested) on the lowered centre
        for d in (-0.34, 0.34):
            helix(mb, "AB_Spring", (x, yc + d, 0.72), 0.16, 0.024, 0.26, turns=3.5, ppt=14)
            helix(mb, "AB_Spring", (x, yc + d, 0.72), 0.1, 0.018, 0.26, turns=4.5, ppt=12)
            mb.cyl("AB_SteelDark", (x, yc + d, 0.98), (x, yc + d, 1.0), 0.19, seg=20)
        # secondary vertical + lateral + yaw dampers
        damper(mb, (s * 1.2, yc + 0.0, 0.62), (s * 1.2, yc + 0.0, 1.05), r=0.04)
        damper(mb, (s * 1.26, yc - 1.2, 0.86), (s * 1.26, yc + 0.5, 0.95), r=0.045)
    # tubular transoms, traction centre, anti-roll bar
    for d in (-0.38, 0.38):
        mb.cyl("AB_Bogie", (-0.95, yc + d, 0.62), (0.95, yc + d, 0.62), 0.085, seg=16)
    mb.rbox("AB_Bogie", (-0.3, 0.3), (yc - 0.3, yc + 0.3), (0.55, 0.68), r=0.02)
    mb.cyl("AB_SteelDark", (0, yc, 0.68), (0, yc, 0.95), 0.08, seg=14)
    mb.tube("AB_SteelDark", [(-0.85, yc + 0.6, 0.62), (-0.85, yc + 0.15, 0.62), (0.85, yc + 0.15, 0.62), (0.85, yc + 0.6, 0.62)], 0.025, seg=8)
    damper(mb, (-0.2, yc - 0.1, 0.62), (0.55, yc - 0.1, 0.92), r=0.035)
    # brake calipers on each disc
    for e in (1, -1):
        y = yc + e * hb
        for s in (1, -1):
            yy = y - e * 0.38
            mb.rbox("AB_Black", (s * 0.30, s * 0.47), sorted((yy, yy - e * 0.14)), (R + 0.12, R + 0.32), r=0.02)
            mb.cyl("AB_SteelDark", (s * 0.385, yy - e * 0.07, R + 0.32), (s * 0.385, y - e * 0.38 + e * 0.12, 0.62), 0.03, seg=8)
            mb.rbox("AB_SteelDark", (s * 0.28, s * 0.49), sorted((yy + e * 0.02, yy - e * 0.06)), (R + 0.05, R + 0.14), r=0.01)
    # brake pipes
    for s in (1, -1):
        mb.tube("AB_Black", [(s * 0.6, yc - 1.0, 0.7), (s * 0.6, yc, 0.75), (s * 0.6, yc + 1.0, 0.7)], 0.012, seg=6)
    frame = mb.finish(coll, smooth_angle=35)
    set_origin(frame, (0, yc, 0.95))
    set_parent(frame, root)
    for i, e in enumerate((1, -1)):
        ws = _wheelset(f"{name}_Wheelset{i + 1}", coll, yc + e * hb, R, disc=0.32)
        set_parent(ws, root)
    if parent:
        set_parent(root, parent)
    return root


def loco_bogie(name, coll, yc, parent=None):
    """WAP-5 flexicoil bogie: wheelbase 2.8 m, 1092 mm wheels, nose-suspended motors."""
    R = 0.546
    root = empty(name, (0, yc, 1.1), coll)
    mb = MB(name + "_Frame")
    hb = 1.4
    side = [(-2.25, 0.82), (-1.9, 0.74), (-1.15, 0.74), (-0.9, 0.62), (0.9, 0.62),
            (1.15, 0.74), (1.9, 0.74), (2.25, 0.82), (2.25, 1.02), (-2.25, 1.02)]
    for s in (1, -1):
        x = s * 1.04
        mb.prism_yz("AB_Bogie", [(yc + y, z) for y, z in side], x - 0.12, x + 0.12)
        mb.rbox("AB_Bogie", (x - 0.14, x + 0.14), (yc - 2.2, yc + 2.2), (0.98, 1.06), r=0.02)
        for e in (1, -1):
            y = yc + e * hb
            mb.cyl("AB_Bogie", (s * 0.96, y, R), (s * 1.18, y, R), 0.16, seg=20)
            mb.cyl("AB_SteelDark", (s * 1.18, y, R), (s * 1.22, y, R), 0.12, seg=20)
            mb.rbox("AB_Bogie", (x - 0.13, x + 0.13), (y - 0.38, y + 0.38), (R + 0.06, R + 0.14), r=0.02)
            for d in (-0.28, 0.28):
                helix(mb, "AB_Spring", (x, y + d, R + 0.14), 0.09, 0.02, 0.74 - R - 0.14, turns=3.5)
            # axle box link
            mb.rbox("AB_Bogie", (x - 0.06, x + 0.06), sorted((y - e * 0.12, y - e * 0.62)), (R - 0.1, R), r=0.015)
            # sand box + pipe
            mb.rbox("AB_Under", (x - 0.12, x + 0.12), sorted((y + e * 0.5, y + e * 0.78)), (0.6, 0.95), r=0.03)
            mb.tube("AB_Black", [(x, y + e * 0.64, 0.6), (x - s * 0.1, y + e * 0.6, 0.25), (x - s * 0.2, y + e * 0.55, 0.12)], 0.015, seg=6)
            damper(mb, (x + s * 0.16, y - e * 0.5, R - 0.05), (x + s * 0.16, y - e * 0.5, 0.95), r=0.04)
        for d in (-0.5, 0.5):
            helix(mb, "AB_Spring", (x, yc + d, 0.62), 0.17, 0.028, 0.5, turns=4, ppt=14)
            helix(mb, "AB_Spring", (x, yc + d, 0.62), 0.1, 0.02, 0.5, turns=5, ppt=12)
        damper(mb, (s * 1.25, yc - 1.4, 1.0), (s * 1.25, yc + 0.2, 1.08), r=0.05)
        damper(mb, (s * 1.25, yc + 0.9, 0.7), (s * 1.25, yc + 0.9, 1.2), r=0.04)
        # life guards
        for e in (1, -1):
            mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((yc + e * 2.0, yc + e * 2.15)), (0.12, 0.8), r=0.01)
    for d in (-0.65, 0.0, 0.65):
        mb.rbox("AB_Bogie", (-1.04, 1.04), (yc + d - 0.12, yc + d + 0.12), (0.7, 0.95), r=0.03)
    for e in (1, -1):
        mb.rbox("AB_Bogie", (-1.16, 1.16), sorted((yc + e * 2.1, yc + e * 2.25)), (0.75, 1.02), r=0.02)
    # brake calipers gripping the wheel-mounted discs
    for e in (1, -1):
        for s in (1, -1):
            ya = yc + e * hb - e * 0.36
            mb.rbox("AB_Black", (s * 0.76, s * 0.95), sorted((ya, ya - e * 0.16)), (R + 0.12, R + 0.34), r=0.02)
            mb.cyl("AB_SteelDark", (s * 0.855, ya - e * 0.08, R + 0.34), (s * 0.855, ya - e * 0.2, 0.74), 0.03, seg=8)
    # traction motors + gear cases + brake units
    for e in (1, -1):
        y = yc + e * (hb - 0.64)
        mb.cyl("AB_Under", (-0.72, y, R - 0.02), (0.6, y, R - 0.02), 0.37, seg=24)
        mb.cyl("AB_SteelDark", (-0.74, y, R - 0.02), (-0.72, y, R - 0.02), 0.3, seg=24)
        for k in range(6):
            xx = -0.6 + k * 0.22
            mb.rbox("AB_Under", (xx, xx + 0.06), (y - 0.39, y + 0.39), (R - 0.02, R + 0.36), r=0.01)
        mb.rbox("AB_Under", (0.6, 0.78), sorted((y - e * 0.1, yc + e * hb + e * 0.05)), (0.2, 0.78), r=0.06)
        mb.rbox("AB_Black", (-0.55, 0.45), (y - 0.25, y + 0.25), (0.15, 0.22), r=0.02)
        for s in (1, -1):
            mb.cyl("AB_Black", (s * 0.75, yc + e * (hb + 0.62), 0.72), (s * 0.75, yc + e * (hb + 0.62), 0.92), 0.09, seg=12)
    frame = mb.finish(coll, smooth_angle=35)
    set_origin(frame, (0, yc, 1.1))
    set_parent(frame, root)
    for i, e in enumerate((1, -1)):
        ws = _wheelset(f"{name}_Wheelset{i + 1}", coll, yc + e * hb, R, axle_r=0.105, wheel_disc=True)
        set_parent(ws, root)
    if parent:
        set_parent(root, parent)
    return root
