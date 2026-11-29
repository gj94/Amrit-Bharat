"""LHB-type Amrit Bharat 2.0 coaches (v2, high detail): SL, GS, SLRD.

Livery from photos (Banaras-Sealdah rake, ICF roll-out pictures): orange roof,
dark grey window band, a tall orange band from just under the windows down to a
grey skirt, orange doors, barred non-AC windows, red-framed emergency windows
with a red louvre shutter, orange slanted stripes and boards near the ends.
Interior: saffron leatherette berths on dark grey frames, pale panels.

Coach origin: rail top, centred between bogies. Front end = +Y.
Body 23.0 m, coupler face to coupler face 24.0 m, bogie centres 14.9 m.
"""
import math
from mathutils import Vector, Matrix
from ablib import (MB, coll, empty, set_parent, set_origin, solidify,
                   boolean_diff, assign_materials, smooth_by_angle, side_text,
                   front_text, clip_rect, superellipse, mirror_ring, rrect,
                   plane_x, plane_y, box_uv)
import bogies

W, T = 1.62, 0.05
WI = W - T
ZB, ZF = 1.12, 1.32
ZCANT, ZTOP = 3.28, 4.04
HALF = 11.5
BOGIE_Y = 7.45
NSE = 3.2
INNER_TOP = ZTOP - T - 0.03
WIN_Z = (2.13, 2.95)
STRIPE = (1.50, 2.03)     # tall orange band: about window height, grey skirt below
PITCH = 1.74
Y0_BAYS = -8.7


def outer_ring():
    right = [(0, ZB), (W - 0.22, ZB), (W - 0.1, ZB + 0.03), (W - 0.03, ZB + 0.1),
             (W, ZF), (W, STRIPE[0]), (W, STRIPE[1]), (W, ZCANT)]
    right += superellipse(0, ZCANT, W, ZTOP - ZCANT, NSE, 18)[1:]
    return mirror_ring(right)


def inner_poly():
    a = WI - 0.004
    right = [(0, ZF - 0.5), (a, ZF - 0.5), (a, ZCANT)]
    right += superellipse(0, ZCANT, a, INNER_TOP - ZCANT, NSE, 14)[1:]
    return mirror_ring(right)


INNER = inner_poly()


def roof_inner(x):
    a = WI - 0.004
    b = INNER_TOP - ZCANT
    x = min(abs(x), a)
    return ZCANT + b * max(0.0, 1 - (x / a) ** NSE) ** (1 / NSE)


def shell_material(c, n):
    ac = abs(c.y)
    if (abs(n.x) < 0.5 and W - T - 0.006 < abs(c.x) < W + 0.006
            and ZF - 0.01 < c.z < ZCANT and ac < HALF - 0.1):
        return "AB_Rubber"
    if ac > HALF - T - 0.004:
        if abs(n.y) < 0.5:
            return "AB_Rubber"
        return "AB_CoachGrey" if c.y * n.y > 0 else "AB_Wall"
    d = Vector((c.x, 0.0, c.z - 2.6))
    if n.dot(d) < 0:
        if n.z > 0.5 and c.z < ZF:
            return "AB_Floor"
        return "AB_Ceiling" if c.z > ZCANT else "AB_Wall"
    if n.z < -0.5 and c.z < ZB + 0.05:
        return "AB_Under"
    if c.z < STRIPE[0]:
        return "AB_CoachGrey"
    if c.z < STRIPE[1]:
        return "AB_Orange"
    if c.z < ZCANT + 0.001:
        return "AB_CoachGrey"
    return "AB_Orange"


def fan(mb, x, y, zc):
    """Non-AC ceiling fan with guard."""
    mb.cyl("AB_WallGrey", (x, y, zc), (x, y, zc - 0.22), 0.016, seg=8)
    mb.cyl("AB_WallGrey", (x, y, zc), (x, y, zc - 0.03), 0.06, seg=14)
    zh = zc - 0.28
    mb.lathe("AB_WallGrey", (x, y, zh), (0, 0, 1),
             [(-0.05, 0.0), (-0.05, 0.07), (0.0, 0.095), (0.05, 0.07), (0.05, 0.0)], seg=16, closed=False)
    for k in range(3):
        rot = Matrix.Rotation(math.radians(120 * k + 20), 4, 'Z') @ Matrix.Rotation(math.radians(8), 4, 'X')
        mtx = Matrix.Translation((x, y, zh)) @ rot
        mb.rbox("AB_WallGrey", (0.08, 0.36), (-0.045, 0.045), (-0.005, 0.005), r=0.004, seg=1, mtx=mtx)
    # guard: two rings + spokes
    for dz in (-0.04, 0.04):
        mb.lathe("AB_Steel", (x, y, zh + dz), (0, 0, 1), [(-0.005, 0.38), (0.005, 0.38), (0.005, 0.39), (-0.005, 0.39)], seg=32)
    for k in range(8):
        a = math.radians(45 * k)
        p = Vector((x + 0.385 * math.cos(a), y + 0.385 * math.sin(a), zh))
        mb.tube("AB_Steel", [(x, y, zh + 0.05), p + Vector((0, 0, 0.04))], 0.004, seg=4, caps=False)
        mb.tube("AB_Steel", [(x, y, zh - 0.05), p - Vector((0, 0, 0.04))], 0.004, seg=4, caps=False)


class Coach:
    def __init__(self, kind, parent_coll):
        self.kind = kind
        self.name = f"AB2_{kind}"
        self.c = coll(self.name, parent_coll)
        self.root = empty(self.name, (0, 0, 0), self.c)
        self.ext = MB(self.name + "_Exterior")
        self.dec = MB(self.name + "_Decals")
        self.inn = MB(self.name + "_Interior")
        self.glass = MB(self.name + "_Glass")
        self.col = MB(self.name + "_Collision-colonly")
        self.cut = MB(self.name + "_cutter")
        self.doors = []
        self.movers = []
        self.win_spans = {1: [], -1: []}

    # ------------------------------------------------------------ openings
    def window(self, s, yc, w, z0=WIN_Z[0], z1=WIN_Z[1], kind="barred"):
        """kind: barred | emergency | frosted | luggage"""
        h = z1 - z0
        zc = (z0 + z1) / 2
        P = plane_x(0)
        hole = rrect(w, h, 0.06, 5, yc, zc)
        self.cut.prism("AB_Black", hole, P, s * (W - T - 0.1), s * (W + 0.1))
        self.win_spans[s].append((yc - w / 2, yc + w / 2))
        # outer rubber + aluminium frame
        self.ext.frame("AB_Rubber", rrect(w + 0.07, h + 0.07, 0.095, 5, yc, zc), hole, P, s * W, s * (W + 0.008))
        # inner trim
        self.inn.frame("AB_Alu", hole, rrect(w - 0.05, h - 0.05, 0.04, 5, yc, zc), P, s * (WI - 0.012), s * WI)
        xg = s * (W - 0.018)
        if kind == "frosted":
            self.glass.face("AB_GlassFrost", [(xg, y, z) for y, z in hole])
            return
        if kind == "emergency":
            # bold red frame standing proud of the body, red louvre shutter over one
            # half, plain bars over the other (as on the Banaras-Sealdah rake)
            self.ext.frame("AB_ShutterRed", rrect(w + 0.13, h + 0.13, 0.11, 5, yc, zc),
                           rrect(w - 0.03, h - 0.03, 0.05, 5, yc, zc), P, s * W, s * (W + 0.016))
            self.ext.rbox("AB_ShutterRed", sorted((s * (W - 0.03), s * (W + 0.012))), (yc - 0.025, yc + 0.025),
                          (z0, z1), r=0.005, seg=1)
            ya, yb = (yc - w / 2 + 0.02, yc - 0.025) if s > 0 else (yc + 0.025, yc + w / 2 - 0.02)
            n = 12
            for k in range(n):
                z = z0 + 0.03 + k * (h - 0.06) / n
                self.ext.rbox("AB_ShutterRed", sorted((s * (W - 0.03), s * (W - 0.008))), (ya, yb),
                              (z, z + 0.05), r=0.004, seg=1)
            ya, yb = (yc + 0.025, yc + w / 2 - 0.02) if s > 0 else (yc - w / 2 + 0.02, yc - 0.025)
            for k in range(1, 9):
                z = z0 + h * k / 9
                self.ext.cyl("AB_Steel", (xg, ya, z), (xg, yb, z), 0.0075, seg=6, caps=False)
            xs = s * (WI + 0.012)
            self.glass.face("AB_Glass", [(xs, ya, zc + 0.02), (xs, yb, zc + 0.02), (xs, yb, z1 - 0.03), (xs, ya, z1 - 0.03)])
            # inside: red pull handle and instruction plate
            self.inn.rbox("AB_Red", sorted((s * (WI - 0.03), s * WI)), (yc - 0.09, yc + 0.09), (z1 + 0.05, z1 + 0.11), r=0.008, seg=1)
            self.inn.tube("AB_Red", [(s * (WI - 0.01), yc - 0.12, z0 + 0.1), (s * (WI - 0.06), yc - 0.12, z0 + 0.13),
                                     (s * (WI - 0.06), yc - 0.12, z0 + 0.27), (s * (WI - 0.01), yc - 0.12, z0 + 0.3)], 0.009, seg=6)
            return
        # barred window: horizontal round bars + two vertical flats
        nb = 8 if kind == "barred" else 5
        for k in range(1, nb + 1):
            z = z0 + h * k / (nb + 1)
            self.ext.cyl("AB_Steel", (xg, yc - w / 2 + 0.02, z), (xg, yc + w / 2 - 0.02, z), 0.0075, seg=6, caps=False)
        for dy in (-w / 6, w / 6):
            self.ext.rbox("AB_SteelDark", sorted((xg - 0.008, xg + 0.008)), (yc + dy - 0.012, yc + dy + 0.012), (z0 + 0.02, z1 - 0.02), r=0.003, seg=1)
        # parked glass shutter in the upper half + louvre frame
        xs = s * (WI + 0.012)
        self.glass.face("AB_Glass", [(xs, yc - w / 2 + 0.03, zc + 0.02), (xs, yc + w / 2 - 0.03, zc + 0.02),
                                     (xs, yc + w / 2 - 0.03, z1 - 0.03), (xs, yc - w / 2 + 0.03, z1 - 0.03)])
        self.inn.rbox("AB_Alu", sorted((xs - s * 0.004, xs + s * 0.012)), (yc - w / 2 + 0.03, yc + w / 2 - 0.03), (zc, zc + 0.025), r=0.004, seg=1)

    def side_door(self, s, yc, w, zt=3.2, kind="hinge"):
        self.cut.prism("AB_Black", rrect(w, zt - ZF - 0.02, 0.05, 4, yc, (ZF + 0.02 + zt) / 2), plane_x(0),
                       s * (W - T - 0.1), s * (W + 0.1))
        self.doors.append((s, yc, w, zt, kind))

    # ------------------------------------------------------------ interior walls
    def cross_wall(self, y, x0, x1, openings=(), m="AB_Wall", t=0.04, ztop=99.0, edge=True):
        cuts = sorted(openings)
        xa = x0
        segs = []
        for ox0, ox1, otop in cuts:
            if ox0 > xa:
                segs.append((xa, ox0))
            xa = ox1
            lint = clip_rect(INNER, ox0, ox1, otop, ztop)
            if lint:
                self.inn.prism_xz(m, lint, y - t / 2, y + t / 2)
                self.col.box("AB_Black", (ox0, ox1), (y - t / 2, y + t / 2), (otop, min(ztop, ZCANT)))
            if edge:
                # aluminium door frame
                for xx in (ox0, ox1):
                    self.inn.rbox("AB_Alu", (xx - 0.015, xx + 0.015), (y - t / 2 - 0.01, y + t / 2 + 0.01), (ZF, min(otop, ztop)), r=0.006, seg=1)
                self.inn.rbox("AB_Alu", (ox0 - 0.015, ox1 + 0.015), (y - t / 2 - 0.01, y + t / 2 + 0.01), (otop - 0.03, otop), r=0.006, seg=1)
        if x1 > xa:
            segs.append((xa, x1))
        for a, b in segs:
            poly = clip_rect(INNER, a, b, ZF, ztop)
            if poly:
                self.inn.prism_xz(m, poly, y - t / 2, y + t / 2)
                self.col.box("AB_Black", (a, b), (y - t / 2, y + t / 2), (ZF, min(ztop, ZCANT)))

    def partition(self, y, x0, x1, ztop, t=0.035):
        """Bay partition with an aluminium edge cap."""
        poly = clip_rect(INNER, x0, x1, ZF, ztop)
        if poly:
            self.inn.prism_xz("AB_Wall", poly, y - t / 2, y + t / 2)
        xe = x1 if abs(x1) < WI - 0.01 else x0
        zt = min(ztop, roof_inner(xe) - 0.01)
        self.inn.rbox("AB_Alu", (xe - 0.022, xe + 0.022), (y - t / 2 - 0.008, y + t / 2 + 0.008), (ZF, zt), r=0.01, seg=2)
        if ztop < roof_inner((x0 + x1) / 2) - 0.05:
            self.inn.rbox("AB_Alu", (x0 + 0.01, x1 - 0.01), (y - t / 2 - 0.008, y + t / 2 + 0.008), (ztop - 0.02, ztop + 0.01), r=0.008, seg=2)
        self.col.box("AB_Black", (x0, x1), (y - t / 2, y + t / 2), (ZF, min(ztop, ZCANT)))

    def long_wall(self, x, y0, y1, m="AB_SMC", t=0.04, ztop=None):
        zt = roof_inner(abs(x) + t / 2) - 0.005
        if ztop:
            zt = min(zt, ztop)
        self.inn.box(m, (x - t / 2, x + t / 2), (y0, y1), (ZF, zt))
        self.col.box("AB_Black", (x - t / 2, x + t / 2), (y0, y1), (ZF, min(zt, ZCANT)))

    # ------------------------------------------------------------ fittings
    def lamp_strip(self, x, y0, y1, w=0.08):
        zt = roof_inner(abs(x) + w / 2) - 0.003
        self.inn.rbox("AB_Alu", (x - w / 2 - 0.015, x + w / 2 + 0.015), (y0, y1), (zt - 0.03, zt), r=0.008, seg=1)
        self.inn.box("AB_Lamp", (x - w / 2, x + w / 2), (y0 + 0.01, y1 - 0.01), (zt - 0.034, zt - 0.03))

    def night_lamp(self, x, y):
        zt = roof_inner(x) - 0.003
        self.inn.cyl("AB_Alu", (x, y, zt), (x, y, zt - 0.015), 0.06, seg=16)
        self.inn.cyl("AB_NightLamp", (x, y, zt - 0.015), (x, y, zt - 0.02), 0.045, seg=16)

    def charge_panel(self, x, y, z, face):
        """USB-A + USB-C socket plate, mobile holder and bottle holder on a partition face."""
        mb = self.inn
        d = 0.012 * face
        mb.rbox("AB_WallGrey", (x - 0.07, x + 0.07), sorted((y, y + d)), (z - 0.045, z + 0.045), r=0.004, seg=1)
        for i, m in enumerate(("AB_Black", "AB_Black", "AB_LED")):
            xx = x - 0.04 + i * 0.035
            mb.box(m, (xx - 0.009, xx + 0.009), sorted((y + d, y + d * 1.25)), (z - 0.012, z + 0.006))
        mb.rbox("AB_Black", (x + 0.09, x + 0.2), sorted((y, y + face * 0.04)), (z - 0.09, z + 0.01), r=0.008, seg=1)
        mb.rbox("AB_Black", (x - 0.2, x - 0.1), sorted((y, y + face * 0.012)), (z - 0.14, z - 0.06), r=0.006, seg=1)
        mb.lathe("AB_Black", (x - 0.15, y + face * 0.06, z - 0.12), (0, 0, 1),
                 [(0, 0.04), (0.012, 0.04), (0.012, 0.048), (0, 0.048)], seg=12)

    def snack_table(self, x0, x1, yc, z, w=0.42):
        mb = self.inn
        mb.rbox("AB_WallGrey", sorted((x0, x1)), (yc - w / 2, yc + w / 2), (z - 0.025, z), r=0.01, seg=2)
        xa = min(x0, x1) if abs(min(x0, x1)) > abs(max(x0, x1)) else max(x0, x1)
        for dy in (-w / 2 + 0.05, w / 2 - 0.05):
            mb.tube("AB_Steel", [(xa, yc + dy, z - 0.2), ((x0 + x1) / 2, yc + dy, z - 0.03)], 0.008, seg=6)

    def berth(self, x0, x1, y0, y1, z, t=0.085, m="AB_Berth", rail=None, seams=3):
        mb = self.inn
        # saffron cushion on a dark grey base with a proud edge
        mb.rbox(m, (x0 + 0.006, x1 - 0.006), (y0 + 0.006, y1 - 0.006), (z - t * 0.6, z), r=0.022, seg=3)
        mb.rbox("AB_BerthTrim", (x0, x1), (y0, y1), (z - t, z - t * 0.5), r=0.012, seg=2)
        for k in range(1, seams + 1):
            x = x0 + (x1 - x0) * k / (seams + 1)
            mb.box("AB_BerthSeam", (x - 0.004, x + 0.004), (y0 + 0.02, y1 - 0.02), (z - 0.001, z + 0.001))
        mb.rbox("AB_SteelDark", (x0 + 0.03, x1 - 0.03), (y0 + 0.03, y1 - 0.03), (z - t - 0.03, z - t), r=0.008, seg=1)
        if rail == 'x1':
            ya, yb = y0 + 0.08, y1 - 0.08
            mb.tube("AB_Steel", [(x1 - 0.02, ya, z), (x1 - 0.02, ya, z + 0.17), (x1 - 0.02, yb, z + 0.17), (x1 - 0.02, yb, z)], 0.012, seg=8)
        if rail == 'y':
            xa, xb = x0 + 0.1, x1 - 0.1
            yr = y1 - 0.02
            mb.tube("AB_Steel", [(xa, yr, z), (xa, yr, z + 0.16), (xb, yr, z + 0.16), (xb, yr, z)], 0.012, seg=8)

    def ladder(self, x, yb, face, z_top):
        """Tubular step ladder fixed to a partition edge."""
        mb = self.inn
        for dy in (-0.14, 0.14):
            mb.tube("AB_Steel", [(x, yb + dy, ZF + 0.45), (x + 0.07, yb + dy, ZF + 0.55), (x + 0.07, yb + dy, z_top)], 0.014, seg=8)
        for z in (0.85, 1.25, 1.62):
            mb.tube("AB_Steel", [(x + 0.07, yb - 0.14, ZF + z), (x + 0.07, yb + 0.14, ZF + z)], 0.012, seg=8, caps=False)

    def toilet_door(self, name, yw, xa, xb, hinge_x):
        mb = MB(name)
        mb.rbox("AB_SMC", (xa + 0.006, xb - 0.006), (yw - 0.017, yw + 0.017), (ZF + 0.01, ZF + 1.94), r=0.008, seg=2)
        hx = xb - 0.08 if hinge_x == xa else xa + 0.08
        for s in (1, -1):
            mb.rbox("AB_Steel", (hx - 0.012, hx + 0.012), sorted((yw + s * 0.017, yw + s * 0.05)), (ZF + 0.85, ZF + 1.1), r=0.006)
        mb.box("AB_LEDRed", (hx - 0.02, hx + 0.02), (yw - 0.019, yw + 0.019), (ZF + 1.25, ZF + 1.28))
        o = mb.finish(self.c, smooth_angle=35)
        set_origin(o, (hinge_x, yw, ZF))
        self.movers.append(o)

    def western_wc(self, x, y, face):
        mb = self.inn
        mb.lathe("AB_Ceramic", (x, y, ZF), (0, 0, 1),
                 [(0.0, 0.0), (0.0, 0.15), (0.2, 0.13), (0.33, 0.19), (0.4, 0.21), (0.42, 0.19), (0.42, 0.0)], seg=20, closed=False)
        mb.rbox("AB_SMC", (x - 0.2, x + 0.2), (y - 0.2, y + 0.2), (ZF + 0.42, ZF + 0.44), r=0.015)
        mb.rbox("AB_SMC", (x - 0.22, x + 0.22), sorted((y - face * 0.2, y - face * 0.36)), (ZF + 0.4, ZF + 0.85), r=0.03, seg=2)
        mb.rbox("AB_Steel", (x - 0.03, x + 0.03), sorted((y - face * 0.36, y - face * 0.38)), (ZF + 0.9, ZF + 0.96), r=0.01)

    def indian_wc(self, x, y):
        mb = self.inn
        mb.rbox("AB_Ceramic", (x - 0.3, x + 0.3), (y - 0.33, y + 0.33), (ZF, ZF + 0.1), r=0.04, seg=3)
        mb.rbox("AB_Black", (x - 0.12, x + 0.12), (y - 0.18, y + 0.15), (ZF + 0.1, ZF + 0.101), r=0.05, seg=2)
        for dx in (-0.2, 0.2):
            mb.rbox("AB_Ceramic", (x + dx - 0.07, x + dx + 0.07), (y - 0.05, y + 0.25), (ZF + 0.1, ZF + 0.12), r=0.01)

    def basin(self, x, y, z, side):
        mb = self.inn
        mb.lathe("AB_Ceramic", (x, y, z - 0.14), (0, 0, 1),
                 [(0.0, 0.0), (0.0, 0.05), (0.1, 0.15), (0.14, 0.2), (0.15, 0.2), (0.15, 0.0)], seg=20, closed=False)
        mb.tube("AB_Steel", [(x + side * 0.25, y, z + 0.08), (x + side * 0.18, y, z + 0.12), (x + side * 0.08, y, z + 0.1)], 0.012, seg=8)

    def vestibule_end(self, e, door_w=0.8, toilets=True):
        yd = e * 10.9
        for s in (1, -1):
            self.side_door(s, yd, door_w)
            # inner grab handles beside the door
            for dy in (-1, 1):
                y = yd + dy * (door_w / 2 + 0.06)
                self.inn.tube("AB_Steel", [(s * (WI - 0.0), y, ZF + 0.6), (s * (WI - 0.06), y, ZF + 0.65), (s * (WI - 0.06), y, ZF + 1.6), (s * WI, y, ZF + 1.65)], 0.014, seg=8)
        if not toilets:
            return
        yw_p, yw_v = e * 9.1, e * 10.2
        self.cross_wall(yw_p, -WI, WI, [(-0.45, 0.45, ZF + 2.05)], m="AB_SMC")
        self.cross_wall(yw_v, -WI, WI, [(-1.15, -0.55, ZF + 1.95), (-0.45, 0.45, ZF + 2.05), (0.55, 1.15, ZF + 1.95)], m="AB_SMC")
        y0, y1 = sorted((yw_p, yw_v))
        for s in (1, -1):
            self.long_wall(s * 0.45, y0 + 0.02, y1 - 0.02)
            self.window(s, e * 9.65, 0.5, 2.55, 2.95, kind="frosted")
            xa, xb = (0.55, 1.15) if s > 0 else (-1.15, -0.55)
            self.toilet_door(f"{self.name}_Door_WC_{'F' if e > 0 else 'R'}{'L' if s < 0 else 'R'}",
                             yw_v, xa, xb, hinge_x=(xb if s > 0 else xa))
            # basin + mirror inside cubicle
            self.basin(s * (WI - 0.2), e * 9.35, ZF + 0.85, s)
            self.inn.rbox("AB_Mirror", sorted((s * (WI - 0.012), s * WI)), (e * 9.35 - 0.2, e * 9.35 + 0.2), (ZF + 1.05, ZF + 1.5), r=0.01)
            # toilet sign above the door (vestibule side) and a soap dispenser inside
            self.inn.rbox("AB_Sign", (min(xa, xb) + 0.12, max(xa, xb) - 0.12), sorted((yw_v + e * 0.021, yw_v + e * 0.026)), (ZF + 2.08, ZF + 2.2), r=0.008, seg=1)
            front_text(self.inn, "TOILET", 0.06, "AB_White", (xa + xb) / 2, yw_v + e * 0.027, ZF + 2.14, facing=e)
            self.inn.rbox("AB_SteelDark", sorted((s * (WI - 0.06), s * WI)), (e * 9.35 + 0.26, e * 9.35 + 0.34), (ZF + 1.0, ZF + 1.16), r=0.01)
            # grab bars
            self.inn.tube("AB_Steel", [(s * 0.48, e * 9.3, ZF + 0.8), (s * 0.48, e * 9.9, ZF + 0.8)], 0.016, seg=8)
            # indicator above door
            self.inn.box("AB_LED", (s * 0.75, s * 0.95), (yw_v + e * 0.02, yw_v + e * 0.03), (ZF + 2.0, ZF + 2.05))
        self.western_wc(-1.0, e * 9.55, e)
        self.indian_wc(1.0, e * 9.6)
        # vestibule: wash basins with mirrors, extinguisher, talk-back, PIS, dustbin
        for s in (1, -1):
            xb = s * 1.36
            self.inn.rbox("AB_SMC", sorted((s * (WI - 0.01), s * 1.15)), sorted((yw_v, yw_v + e * 0.3)), (ZF + 0.6, ZF + 0.85), r=0.02)
            self.basin(xb, yw_v + e * 0.15, ZF + 0.86, s)
            self.inn.rbox("AB_Mirror", sorted((s * 1.15, s * (WI - 0.01))), sorted((yw_v + e * 0.02, yw_v + e * 0.03)), (ZF + 1.05, ZF + 1.55), r=0.01)
        # CCTV dome and a green EXIT sign over the gangway door
        zc = roof_inner(0.0) - 0.004
        self.inn.cyl("AB_White", (0, e * 10.75, zc), (0, e * 10.75, zc - 0.015), 0.07, seg=16)
        self.inn.sphere("AB_BlackGloss", (0, e * 10.75, zc - 0.015), 0.05, seg=14, rings=6)
        yx = e * (HALF - T - 0.004)
        self.inn.rbox("AB_SignGreen", (-0.2, 0.2), sorted((yx, yx - e * 0.012)), (ZF + 2.08, ZF + 2.2), r=0.008, seg=1)
        front_text(self.inn, "EXIT", 0.07, "AB_White", 0.0, yx - e * 0.013, ZF + 2.14, facing=-e)
        ye = e * (HALF - T - 0.12)
        self.inn.lathe("AB_Red", (0.78, ye, ZF + 0.5), (0, 0, 1), [(0, 0.0), (0, 0.075), (0.45, 0.075), (0.5, 0.05), (0.55, 0.02), (0.55, 0.0)], seg=16, closed=False)
        self.inn.rbox("AB_Yellow", (-0.72, -0.52), sorted((e * (HALF - T - 0.03), e * (HALF - T))), (ZF + 1.25, ZF + 1.55), r=0.01)
        self.inn.cyl("AB_Red", (-0.62, e * (HALF - T - 0.03), ZF + 1.42), (-0.62, e * (HALF - T - 0.05), ZF + 1.42), 0.03, seg=12)
        self.inn.rbox("AB_Black", (-0.44, 0.44), sorted((yw_p - e * 0.05, yw_p - e * 0.02)), (ZF + 2.08, ZF + 2.24), r=0.01)
        self.inn.box("AB_LED", (-0.41, 0.41), sorted((yw_p - e * 0.051, yw_p - e * 0.052)), (ZF + 2.11, ZF + 2.21))
        self.inn.rbox("AB_SteelDark", (0.85, 1.15), sorted((e * (HALF - T - 0.02), e * (HALF - T - 0.28))), (ZF, ZF + 0.55), r=0.02)
        self.lamp_strip(0.0, min(e * 10.35, e * 11.3), max(e * 10.35, e * 11.3))
        self.lamp_strip(0.0, min(e * 9.3, e * 10.0), max(e * 9.3, e * 10.0))

    # ------------------------------------------------------------ bays
    def bays(self, kind, n=10):
        bounds = [Y0_BAYS + i * PITCH for i in range(n + 1)]
        for i, yb in enumerate(bounds):
            self.partition(yb, -WI, 0.33, ZF + 2.3)
            self.partition(yb, 1.0, WI, ZF + 2.05, t=0.03)
            if 0 < i < n:
                self.ladder(0.33, yb, 1, ZF + 1.95)
        for i in range(n):
            y0, y1 = bounds[i], bounds[i + 1]
            yc = (y0 + y1) / 2
            emerg = i in (2, 7)
            self.window(-1, yc, 1.15, kind="emergency" if emerg else "barred")
            self.window(1, yc, 1.05, kind="emergency" if i in (1, 6) else "barred")
            if kind == "SL":
                self.sleeper_bay(y0, y1, yc, first=i * 8 + 1)
            else:
                self.general_bay(y0, y1, yc)
            fan(self.inn, -0.65, yc, roof_inner(0.65))
            fan(self.inn, 1.12, yc + 0.25, roof_inner(1.12))
            self.night_lamp(-0.15, yc)
            self.snack_table(-WI + 0.005, -1.22, yc, ZF + 0.74)
            self.snack_table(WI - 0.005, 1.25, yc, ZF + 0.72, w=0.36)
        self.lamp_strip(0.68, Y0_BAYS, -Y0_BAYS, w=0.1)
        self.lamp_strip(-1.12, Y0_BAYS, -Y0_BAYS, w=0.06)

    def number_plate(self, text, x, y, z, face):
        """Small blue berth-number plate on a partition face."""
        self.inn.rbox("AB_Sign", (x - 0.055, x + 0.055), sorted((y, y + face * 0.004)), (z - 0.035, z + 0.035), r=0.006, seg=1)
        front_text(self.inn, text, 0.045, "AB_White", x, y + face * 0.0045, z, facing=face)

    def sleeper_bay(self, y0, y1, yc, first=1):
        for ya, yb, face in ((y0 + 0.025, y0 + 0.645, 1), (y1 - 0.645, y1 - 0.025, -1)):
            self.berth(-WI + 0.01, 0.3, ya, yb, ZF + 0.46)
            self.col.box("AB_Black", (-WI, 0.30), (ya, yb), (ZF, ZF + 0.46))
            yr = ya if face > 0 else yb
            yfr = yb if face > 0 else ya
            # legs and a luggage securing bar under the lower berth
            for x in (-0.75, 0.24):
                self.inn.cyl("AB_SteelDark", (x, yfr - face * 0.05, ZF), (x, yfr - face * 0.05, ZF + 0.37), 0.02, seg=8)
            self.inn.tube("AB_Steel", [(-WI + 0.08, yfr - face * 0.05, ZF + 0.12), (0.24, yfr - face * 0.05, ZF + 0.12)], 0.009, seg=6)
            # berth numbers (lower / middle / upper) and coat hooks on the partition
            n0 = first + (0 if face > 0 else 3)
            ypl = (y0 + 0.018) if face > 0 else (y1 - 0.018)
            for k, zz in enumerate((0.78, 1.32, 2.2)):
                self.number_plate(str(n0 + k), 0.16, ypl, ZF + zz, face)
            for x in (-0.55, -1.2):
                self.inn.tube("AB_Steel", [(x, ypl, ZF + 1.78), (x, ypl + face * 0.04, ZF + 1.78), (x, ypl + face * 0.05, ZF + 1.81)], 0.006, seg=6)
            # middle berth folded down as backrest + its chains
            self.inn.rbox("AB_Berth", (-WI + 0.02, 0.28), sorted((yr, yr + face * 0.085)), (ZF + 0.5, ZF + 1.12), r=0.025, seg=3)
            self.berth(-WI + 0.06, 0.3, ya, yb, ZF + 1.93, rail='x1')
            for x in (-1.2, -0.1):
                self.inn.cyl("AB_Steel", (x, yr + face * 0.04, ZF + 1.12), (x, yb - face * 0.06 if face > 0 else ya + 0.06, ZF + 1.85), 0.005, seg=4)
            yp = (y0 + 0.018) if face > 0 else (y1 - 0.018)
            for z in (0.62, 1.32, 2.04):
                self.charge_panel(-1.0, yp, ZF + z, face)
            self.inn.rbox("AB_Lamp", (-0.25, -0.08), sorted((yp, yp + face * 0.03)), (ZF + 2.16, ZF + 2.2), r=0.006, seg=1)
        # side berths: two day seats with backrest flaps + upper berth
        for ya, yb, face in ((y0 + 0.05, yc - 0.02, 1), (yc + 0.02, y1 - 0.05, -1)):
            self.berth(1.02, WI - 0.01, ya, yb, ZF + 0.46, seams=1)
            yr = ya if face > 0 else yb
            self.inn.rbox("AB_Berth", (1.04, WI - 0.02), sorted((yr, yr + face * 0.08)), (ZF + 0.5, ZF + 1.08), r=0.025, seg=3)
        self.col.box("AB_Black", (1.02, WI), (y0 + 0.05, y1 - 0.05), (ZF, ZF + 0.46))
        self.berth(1.02, WI - 0.08, y0 + 0.05, y1 - 0.05, ZF + 1.8, rail='x1' if False else None, seams=1)
        self.inn.tube("AB_Steel", [(1.04, y0 + 0.2, ZF + 1.8), (1.04, y0 + 0.2, ZF + 1.96), (1.04, y1 - 0.2, ZF + 1.96), (1.04, y1 - 0.2, ZF + 1.8)], 0.012, seg=8)
        self.charge_panel(1.3, y0 + 0.017, ZF + 0.62, 1)
        self.charge_panel(1.3, y0 + 0.017, ZF + 1.95, 1)
        self.number_plate(str(first + 6), 1.08, y0 + 0.016, ZF + 0.95, 1)
        self.number_plate(str(first + 7), 1.08, y0 + 0.016, ZF + 1.6, 1)
        # alarm chain: red handle on a short chain with its plate, above the main window
        xa = -(WI - 0.012)
        self.inn.rbox("AB_Red", (-WI, xa), (yc + 0.3, yc + 0.52), (ZF + 1.72, ZF + 1.8), r=0.006, seg=1)
        self.inn.cyl("AB_Steel", (xa - 0.01, yc + 0.41, ZF + 1.72), (xa - 0.01, yc + 0.41, ZF + 1.6), 0.004, seg=4)
        self.inn.tube("AB_Red", [(xa - 0.01, yc + 0.37, ZF + 1.6), (xa - 0.01, yc + 0.45, ZF + 1.6), (xa - 0.01, yc + 0.45, ZF + 1.55),
                                 (xa - 0.01, yc + 0.37, ZF + 1.55), (xa - 0.01, yc + 0.37, ZF + 1.6)], 0.008, seg=6)

    def general_bay(self, y0, y1, yc):
        for ya, face in ((y0 + 0.02, 1), (y1 - 0.02, -1)):
            yb = ya + face * 0.6
            lo, hi = sorted((ya + face * 0.1, yb))
            self.berth(-WI + 0.01, 0.3, lo, hi, ZF + 0.45, m="AB_Seat", seams=2)
            self.inn.rbox("AB_Seat", (-WI + 0.02, 0.28), sorted((ya, ya + face * 0.1)), (ZF + 0.36, ZF + 1.06), r=0.03, seg=3)
            for x in (-0.95, -0.35):
                self.inn.box("AB_BerthSeam", (x - 0.004, x + 0.004), sorted((ya + face * 0.1, ya + face * 0.101)), (ZF + 0.5, ZF + 1.0))
            self.col.box("AB_Black", (-WI, 0.30), sorted((ya, yb)), (ZF, ZF + 0.45))
            lo2, hi2 = sorted((ya, yb))
            self.berth(-WI + 0.05, 0.3, lo2, hi2, ZF + 1.5, m="AB_Seat", rail='x1', seams=2)
            # luggage rack (tube grid)
            for f in (0.12, 0.3, 0.48):
                yy = ya + face * f
                self.inn.tube("AB_Steel", [(-WI + 0.08, yy, ZF + 2.02), (0.28, yy, ZF + 2.02)], 0.011, seg=6)
            for x in (-1.3, -0.5, 0.2):
                self.inn.tube("AB_Steel", [(x, ya + face * 0.05, ZF + 2.02), (x, ya + face * 0.55, ZF + 2.02)], 0.011, seg=6)
            self.charge_panel(-1.0, ya - face * 0.002, ZF + 0.66, face)
            sy = sorted((ya + face * 0.08, ya + face * 0.55))
            self.berth(1.02, WI - 0.01, sy[0], sy[1], ZF + 0.45, m="AB_Seat", seams=1)
            self.inn.rbox("AB_Seat", (1.04, WI - 0.02), sorted((ya, ya + face * 0.08)), (ZF + 0.36, ZF + 1.0), r=0.03, seg=3)
            self.col.box("AB_Black", (1.02, WI), sorted((ya, ya + face * 0.55)), (ZF, ZF + 0.45))
        self.berth(1.02, WI - 0.08, y0 + 0.05, y1 - 0.05, ZF + 1.72, m="AB_Seat", seams=1)

    # ------------------------------------------------------------ SLRD
    def slrd_layout(self):
        self.vestibule_end(1, door_w=0.95, toilets=False)
        self.cross_wall(10.2, -WI, WI, [(-1.0, -0.1, ZF + 1.95), (0.4, WI - 0.05, ZF + 2.05)], m="AB_SMC")
        self.cross_wall(8.4, -WI, 0.35, m="AB_SMC")
        self.long_wall(0.35, 8.42, 10.18)
        self.toilet_door(f"{self.name}_Door_WC_Divyang", 10.2, -1.0, -0.1, hinge_x=-1.0)
        self.window(-1, 9.3, 0.5, 2.55, 2.95, kind="frosted")
        self.western_wc(-1.1, 8.85, 1)
        self.basin(-WI + 0.2, 9.65, ZF + 0.8, -1)
        for y in (8.55, 9.2):
            self.inn.tube("AB_Steel", [(-WI + 0.04, y, ZF + 0.85), (-WI + 0.1, y, ZF + 0.85), (-0.7, y, ZF + 0.85)], 0.017, seg=8)
        self.inn.tube("AB_Steel", [(0.3, 8.6, ZF + 0.3), (0.3, 8.6, ZF + 1.6)], 0.017, seg=8)
        self.cross_wall(6.5, -WI, WI, m="AB_Wall", edge=False)
        self.partition(8.4, 1.0, WI, ZF + 2.05, t=0.03)
        self.sleeper_bay(6.5, 8.4, 7.45)
        self.window(-1, 7.45, 1.15)
        self.window(1, 7.45, 1.05)
        fan(self.inn, -0.65, 7.45, roof_inner(0.65))
        self.lamp_strip(0.68, 6.6, 10.1, w=0.1)
        self.inn.box("AB_Yellow", (0.45, 0.95), (8.42, 8.44), (ZF + 0.2, ZF + 1.0))
        # luggage compartment
        self.cross_wall(-8.0, -WI, WI, [(-0.4, 0.4, ZF + 1.95)], m="AB_WallGrey")
        for s in (1, -1):
            for yd in (-4.0, 2.5):
                self.side_door(s, yd, 1.6, zt=3.10, kind="slide")
            for yw in (-6.6, -1.0, 4.8):
                self.window(s, yw, 0.6, 2.6, 2.95, kind="luggage")
            for a, b in ((-7.95, -4.85), (-3.15, 1.65), (3.35, 6.45)):
                for z in (0.35, 0.85, 1.35):
                    self.inn.rbox("AB_Alu", sorted((s * (WI - 0.03), s * WI)), (a, b), (ZF + z, ZF + z + 0.07), r=0.008, seg=1)
        for x in (-0.9, 0.0, 0.9):
            self.inn.rbox("AB_SteelDark", (x - 0.03, x + 0.03), (-7.9, 6.4), (ZF, ZF + 0.02), r=0.004, seg=1)
        self.lamp_strip(0.0, -7.8, 6.3, w=0.1)
        # guard cabin
        for s in (1, -1):
            self.side_door(s, -10.9, 0.8)
            self.window(s, -9.2, 0.8)
        self.inn.rbox("AB_WallGrey", (-WI + 0.01, -0.75), (-9.75, -8.7), (ZF + 0.72, ZF + 0.77), r=0.01)
        self.inn.rbox("AB_SteelDark", (-0.8, -0.76), (-9.7, -8.75), (ZF, ZF + 0.72), r=0.005)
        self.inn.rbox("AB_CabSeat", (-0.75, -0.3), (-9.45, -9.0), (ZF + 0.42, ZF + 0.52), r=0.03, seg=3)
        self.inn.rbox("AB_CabSeat", (-0.36, -0.28), (-9.45, -9.0), (ZF + 0.5, ZF + 1.05), r=0.03, seg=3)
        self.inn.cyl("AB_SteelDark", (-0.52, -9.22, ZF), (-0.52, -9.22, ZF + 0.42), 0.03, seg=10)
        self.inn.rbox("AB_WallGrey", (0.95, WI - 0.01), (-8.6, -8.05), (ZF, ZF + 1.9), r=0.01)
        self.col.box("AB_Black", (0.95, WI), (-8.6, -8.05), (ZF, ZF + 1.9))
        yh = -(HALF - T) + 0.05
        self.inn.lathe("AB_Red", (0.9, yh, ZF + 1.1), (0, 1, 0), [(0.0, 0.2), (0.04, 0.2), (0.04, 0.25), (0.0, 0.25)], seg=24)
        for k in range(4):
            a = math.radians(45 * k)
            self.inn.tube("AB_Red", [(0.9 - 0.21 * math.cos(a), yh + 0.02, ZF + 1.1 - 0.21 * math.sin(a)),
                                     (0.9 + 0.21 * math.cos(a), yh + 0.02, ZF + 1.1 + 0.21 * math.sin(a))], 0.01, seg=6)
        self.inn.cyl("AB_SteelDark", (0.9, yh, ZF + 1.1), (0.9, yh + 0.12, ZF + 1.1), 0.03, seg=10)
        self.inn.rbox("AB_White", (-1.2, -0.9), (yh - 0.03, yh), (ZF + 1.3, ZF + 1.55), r=0.01)
        self.inn.box("AB_Red", (-1.08, -1.02), (yh, yh + 0.003), (ZF + 1.36, ZF + 1.49))
        self.lamp_strip(0.0, -10.9, -8.5)
        self.lamp_strip(0.0, 9.3, 11.0)

    # ------------------------------------------------------------ exterior
    def exterior_common(self):
        mb = self.ext
        # solebars (C channel), cross bearers, centre sill
        for s in (1, -1):
            mb.rbox("AB_Under", (s * 1.3, s * 1.44), (-HALF + 0.1, HALF - 0.1), (0.92, ZB), r=0.01, seg=1)
            mb.rbox("AB_Under", (s * 1.2, s * 1.44), (-HALF + 0.1, HALF - 0.1), (0.92, 0.95), r=0.005, seg=1)
        mb.rbox("AB_Under", (-0.2, 0.2), (-HALF + 0.2, HALF - 0.2), (0.88, ZB), r=0.01, seg=1)
        for k in range(17):
            y = -8.0 + k * 1.0
            if abs(abs(y) - BOGIE_Y) < 1.9:
                continue
            mb.rbox("AB_Under", (-1.3, 1.3), (y - 0.05, y + 0.05), (0.98, ZB), r=0.005, seg=1)
        for e in (1, -1):
            mb.rbox("AB_Under", (-1.42, 1.42), sorted((e * (HALF - 0.28), e * (HALF - 0.05))), (0.86, ZB), r=0.02)
            # vacuum toilet retention tanks
            for s in (1, -1):
                mb.rbox("AB_SteelDark", sorted((s * 0.25, s * 1.05)), sorted((e * 9.05, e * 10.1)), (0.7, ZB), r=0.06, seg=2)
            # water tanks (rectangular stainless)
            mb.rbox("AB_SteelDark", (-1.15, 1.15), sorted((e * 3.6, e * 5.2)), (0.62, ZB - 0.02), r=0.08, seg=2)
            for k in range(4):
                y = e * (3.75 + k * 0.4)
                mb.rbox("AB_Under", (-1.17, 1.17), (y - 0.02, y + 0.02), (0.6, ZB - 0.02), r=0.005, seg=1)
        mb.rbox("AB_Under", (0.3, 1.25), (-0.7, 0.7), (0.55, ZB), r=0.04, seg=2)          # battery box
        for k in range(3):
            mb.rbox("AB_SteelDark", (1.24, 1.26), (-0.6 + k * 0.42, -0.25 + k * 0.42), (0.65, 0.98), r=0.005, seg=1)
        mb.rbox("AB_Under", (-1.25, -0.45), (1.1, 2.5), (0.62, ZB), r=0.04, seg=2)         # brake panel
        for x in (-0.95, -0.55):
            mb.cyl("AB_SteelDark", (x, -3.0, 0.82), (x, -1.0, 0.82), 0.18, seg=20)
            mb.sphere("AB_SteelDark", (x, -3.0, 0.82), 0.18, seg=20, rings=8)
            mb.sphere("AB_SteelDark", (x, -1.0, 0.82), 0.18, seg=20, rings=8)
        for x in (-0.08, 0.08, 0.5):
            mb.tube("AB_Black", [(x, -HALF + 0.3, 0.95), (x, -2.0, 0.92), (x, 2.0, 0.92), (x, HALF - 0.3, 0.95)], 0.018, seg=6)
        # gangways (sealed bellows + face plate) and semi-automatic couplers
        for e in (1, -1):
            y0 = e * HALF
            for k in range(6):
                ya, yb = y0 + e * k * 0.0417, y0 + e * (k + 1) * 0.0417
                o = 0.035 if k % 2 else 0.0
                ox, zl, zh = 0.74 + o, 1.24 - o, 3.52 + o
                ix, il, ih = 0.5, ZF + 0.02, ZF + 2.04
                for xr, zr in (((-ox, -ix), (zl, zh)), ((ix, ox), (zl, zh)), ((-ix, ix), (ih, zh)), ((-ix, ix), (zl, il))):
                    mb.rbox("AB_Rubber", xr, sorted((ya, yb)), zr, r=0.012, seg=2)
            yf = e * (HALF + 0.25)
            mb.frame("AB_SteelDark", rrect(1.52, 2.32, 0.12, 4, 0, 2.38), rrect(1.0, 2.0, 0.08, 4, 0, ZF + 1.02), plane_y(0),
                     yf - e * 0.03, yf)
            mb.rbox("AB_Steel", (-0.5, 0.5), sorted((y0, yf)), (ZF, ZF + 0.02), r=0.004, seg=1)
            # coupler: shank, head, knuckle, draft gear
            mb.rbox("AB_SteelDark", (-0.13, 0.13), sorted((y0 - e * 0.3, y0 + e * 0.36)), (1.03, 1.18), r=0.02)
            yh = y0 + e * 0.36
            mb.rbox("AB_Under", (-0.21, 0.19), sorted((yh, e * 11.92)), (0.97, 1.25), r=0.03, seg=2)
            mb.rbox("AB_Under", (0.04, 0.26), sorted((e * 11.8, e * 12.0)), (0.99, 1.21), r=0.03, seg=2)
            mb.rbox("AB_Under", (-0.24, -0.06), sorted((e * 11.85, e * 11.98)), (1.0, 1.2), r=0.02, seg=2)
            for x, m in ((0.34, "AB_Red"), (-0.34, "AB_Yellow")):
                mb.tube(m, [(x, y0 + e * 0.02, 1.0), (x, y0 + e * 0.3, 0.95), (x * 0.95, y0 + e * 0.42, 0.78)], 0.026, seg=8)
            # end wall: tail lamp brackets, steps, handrails
            for s in (1, -1):
                mb.rbox("AB_Under", (s * 1.05, s * 1.3), sorted((y0, y0 + e * 0.06)), (2.1, 2.3), r=0.015)
                mb.tube("AB_Steel", [(s * 0.95, y0 + e * 0.002, 1.6), (s * 0.95, y0 + e * 0.07, 1.65), (s * 0.95, y0 + e * 0.07, 3.0), (s * 0.95, y0 + e * 0.002, 3.05)], 0.014, seg=8)
        # roof: rain gutters, ventilators, end caps
        for s in (1, -1):
            mb.rbox(self.gutter_m, (s * (W - 0.03), s * (W + 0.025)), (-HALF, HALF), (ZCANT + 0.01, ZCANT + 0.05), r=0.008, seg=1)
        self.roof_extra()
        for i in range(10 if self.roof_vents else 0):
            y = Y0_BAYS + PITCH * (i + 0.5)
            # mushroom roof ventilator
            mb.cyl("AB_RoofDark", (0, y, ZTOP - 0.02), (0, y, ZTOP + 0.08), 0.12, seg=16)
            mb.lathe(self.gutter_m, (0, y, ZTOP + 0.08), (0, 0, 1),
                     [(0.0, 0.0), (0.0, 0.24), (0.03, 0.24), (0.06, 0.18), (0.075, 0.0)], seg=24, closed=False)
        # door handrails and steps
        for s, yc, w, zt, kind in self.doors:
            if kind == "hinge":
                for dy in (-1, 1):
                    y = yc + dy * (w / 2 + 0.075)
                    mb.tube("AB_Steel", [(s * W, y, 1.42), (s * (W + 0.06), y, 1.47), (s * (W + 0.06), y, 2.95), (s * W, y, 3.0)], 0.017, seg=8)
                for z, d in ((0.98, 0.0), (0.66, 0.06)):
                    mb.rbox("AB_SteelDark", sorted((s * (1.36 - d), s * (W + 0.05))), (yc - w / 2, yc + w / 2), (z - 0.035, z), r=0.006, seg=1)
                    # yellow anti-slip nosing
                    mb.box("AB_Yellow", sorted((s * (W + 0.015), s * (W + 0.052))), (yc - w / 2 + 0.005, yc + w / 2 - 0.005), (z - 0.036, z + 0.003))
                    for k in range(5):
                        y = yc - w / 2 + 0.08 + k * (w - 0.16) / 4
                        mb.box("AB_Black", sorted((s * (1.38 - d), s * (W + 0.04))), (y - 0.01, y + 0.01), (z, z + 0.004))
                for dy in (-1, 1):
                    mb.rbox("AB_Under", sorted((s * 1.36, s * (W + 0.06))), (yc + dy * w / 2 - 0.02, yc + dy * w / 2 + 0.02), (0.6, ZB), r=0.004, seg=1)
            else:
                mb.rbox("AB_Steel", sorted((s * W, s * (W + 0.07))), (yc - w - 0.1, yc + w + 0.1), (zt + 0.06, zt + 0.1), r=0.008, seg=1)
                mb.rbox("AB_Steel", sorted((s * W, s * (W + 0.07))), (yc - w - 0.1, yc + w + 0.1), (ZF - 0.04, ZF - 0.01), r=0.008, seg=1)

    def decals_and_text(self):
        d = self.dec
        for s in (1, -1):
            P = plane_x(s * (W + 0.0015))

            def poly(pts, m):
                pts = list(pts)
                if s < 0:
                    pts.reverse()
                d.decal(m, pts, P, 0.0)
            for e in (1, -1):
                # orange slanted end stripes above the toilet window
                for k in range(5):
                    y = e * (9.35 + k * 0.13)
                    poly([(y, 3.0), (y + 0.07, 3.0), (y + 0.13, 3.22), (y + 0.06, 3.22)], "AB_Orange")
                # coach code board near the door
                yb = e * 9.15
                self.ext.rbox("AB_Black", sorted((s * W, s * (W + 0.012))), (yb - 0.2, yb + 0.2), (3.02, 3.2), r=0.01)
                # national flag and a louvred vent beside the door
                yfl = e * 10.22
                for m, za, zb2 in (("AB_FlagGreen", 2.84, 2.885), ("AB_White", 2.885, 2.93), ("AB_FlagSaffron", 2.93, 2.975)):
                    poly([(yfl - 0.1, za), (yfl + 0.1, za), (yfl + 0.1, zb2), (yfl - 0.1, zb2)], m)
                self.ext.cyl("AB_FlagNavy", (s * (W + 0.0015), yfl, 2.9075), (s * (W + 0.003), yfl, 2.9075), 0.017, seg=12)
                self.ext.frame("AB_Rubber", rrect(0.26, 0.36, 0.03, 3, yfl, 2.5), rrect(0.2, 0.3, 0.015, 3, yfl, 2.5),
                               plane_x(0), s * W, s * (W + 0.01))
                self.ext.box("AB_Black", sorted((s * (W + 0.0005), s * (W + 0.002))), (yfl - 0.1, yfl + 0.1), (2.35, 2.65))
                for k in range(7):
                    z = 2.365 + k * 0.04
                    self.ext.rbox("AB_CoachGrey", sorted((s * (W + 0.002), s * (W + 0.012))), (yfl - 0.098, yfl + 0.098), (z, z + 0.024), r=0.004, seg=1)
            # panel joints along the body side (thin dark lines)
            for k in range(-5, 6):
                yj = k * PITCH
                spans = self.win_spans[s] + [(dy - dw / 2, dy + dw / 2) for ds, dy, dw, _, _ in self.doors if ds == s]
                if any(a - 0.05 < yj < b + 0.05 for a, b in spans):
                    continue
                self.ext.box("AB_Black", sorted((s * (W - 0.001), s * (W + 0.0012))), (yj - 0.003, yj + 0.003), (ZF + 0.02, ZCANT - 0.02))
            label = {"SL": "SLEEPER CLASS", "GS": "SECOND CLASS", "SLRD": "SLRD  DIVYANG"}[self.kind]
            code = {"SL": "S1", "GS": "GS", "SLRD": "SLRD"}[self.kind]
            for e in (1, -1):
                side_text(self.ext, code, 0.11, "AB_Yellow", s * (W + 0.013), e * 9.15, 3.11, s)
            side_text(self.ext, label, 0.15, "AB_Orange", s * (W + 0.002), s * 3.6, 3.12, s)
            # destination board
            yb = -s * 2.0
            self.ext.rbox("AB_Black", sorted((s * W, s * (W + 0.015))), (yb - 0.75, yb + 0.75), (3.03, 3.21), r=0.012)
            self.ext.rbox("AB_Orange", sorted((s * (W + 0.015), s * (W + 0.017))), (yb - 0.72, yb - 0.52), (3.05, 3.19), r=0.005, seg=1)
            side_text(self.ext, "AMRIT BHARAT EXPRESS", 0.08, "AB_White", s * (W + 0.018), yb + 0.08, 3.12, s)
            # lettering on the orange band is dark grey (photos), plus the English name
            zband = (STRIPE[0] + STRIPE[1]) / 2
            y_hi, y_en = (5.6, -6.9) if self.kind == "SLRD" else (-s * 4.2, s * 4.4)   # clear of the luggage doors
            side_text(self.ext, "भारतीय रेल", 0.2, "AB_LocoPanel", s * (W + 0.002), y_hi, zband, s, deva=True)
            side_text(self.ext, "INDIAN RAILWAYS", 0.14, "AB_LocoPanel", s * (W + 0.002), y_en, zband, s)
            side_text(self.ext, "अमृत भारत", 0.16, "AB_Orange", s * (W + 0.002), -s * 6.3, 3.12, s, deva=True)
            # IR logo roundel on the orange band
            for e in (1, -1):
                c = Vector((s * (W + 0.003), e * 8.95, zband))
                self.ext.cyl("AB_White", c, c + Vector((s * 0.003, 0, 0)), 0.11, seg=24)
                self.ext.cyl("AB_FlagNavy", c + Vector((s * 0.003, 0, 0)), c + Vector((s * 0.005, 0, 0)), 0.085, seg=24)
                self.ext.cyl("AB_Yellow", c + Vector((s * 0.005, 0, 0)), c + Vector((s * 0.006, 0, 0)), 0.04, seg=16)

    # ------------------------------------------------------------ build
    # hooks used by the livery / AC variants in coachvar.py
    roof_vents = True
    gutter_m = "AB_Orange"
    stripe_m = "AB_Orange"
    door_m = "AB_Orange"

    def layout(self):
        if self.kind == "SLRD":
            self.slrd_layout()
        else:
            self.vestibule_end(1)
            self.vestibule_end(-1)
            self.bays(self.kind)

    def roof_extra(self):
        pass

    def build(self):
        self.layout()
        for e in (1, -1):
            self.cut.box("AB_Black", (-0.45, 0.45), sorted((e * (HALF - T - 0.1), e * (HALF + 0.1))), (ZF + 0.02, ZF + 2.02))
        self.interior_common()
        self.exterior_common()
        self.decals_and_text()

        shell = MB(self.name + "_Shell")
        shell.prism_xz("AB_CoachGrey", outer_ring(), -HALF, HALF)
        shell_obj = shell.finish(self.c)
        solidify(shell_obj, T)
        boolean_diff(shell_obj, self.cut.finish(self.c))
        assign_materials(shell_obj, shell_material)
        smooth_by_angle(shell_obj, 30)

        objs = [shell_obj,
                self.ext.finish(self.c, smooth_angle=35),
                self.dec.finish(self.c, recalc=False),
                self.inn.finish(self.c, smooth_angle=35),
                self.glass.finish(self.c, recalc=False)]
        col = self.col.finish(self.c)
        col.display_type = 'WIRE'
        col.hide_render = True
        for s, yc, w, zt, kind in self.doors:
            objs.append(self.make_side_door(s, yc, w, zt, kind))
        objs += self.movers
        for o in objs:
            box_uv(o, 0.5)
        objs.append(col)
        for o in objs:
            set_parent(o, self.root)
        for yb in (BOGIE_Y, -BOGIE_Y):
            bogies.coach_bogie(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, parent=self.root)
        return self.root

    def interior_common(self):
        self.inn.box("AB_Floor", (-WI, WI), (-HALF + T, HALF - T), (ZB + T, ZF))
        self.inn.box("AB_FloorAisle", (0.38, 0.98), (Y0_BAYS, -Y0_BAYS), (ZF, ZF + 0.002))
        # yellow threshold strips at the side doors and gangways, skirting along the walls
        for s, yc, w, zt, kind in self.doors:
            self.inn.box("AB_Yellow", sorted((s * (WI - 0.09), s * (WI - 0.01))), (yc - w / 2, yc + w / 2), (ZF, ZF + 0.003))
        for e in (1, -1):
            self.inn.box("AB_Yellow", (-0.45, 0.45), sorted((e * (HALF - T - 0.1), e * (HALF - T - 0.02))), (ZF, ZF + 0.003))
        c = self.col
        c.box("AB_Black", (-W, W), (-HALF - 0.25, HALF + 0.25), (ZF - 0.12, ZF))
        c.box("AB_Black", (-W, W), (-HALF, HALF), (ZCANT + 0.05, ZTOP))
        c.box("AB_Black", (-1.5, 1.5), (-HALF, HALF), (0.3, ZF - 0.12))
        for s in (1, -1):
            spans = sorted((yc - w / 2, yc + w / 2) for ds, yc, w, zt, k in self.doors if ds == s)
            ya = -HALF
            for a, b in spans:
                c.box("AB_Black", (s * WI, s * W), (ya, a), (ZF, ZCANT + 0.05))
                ya = b
            c.box("AB_Black", (s * WI, s * W), (ya, HALF), (ZF, ZCANT + 0.05))
        for e in (1, -1):
            yr = sorted((e * (HALF - T), e * HALF))
            c.box("AB_Black", (-W, -0.45), yr, (ZF, ZCANT + 0.05))
            c.box("AB_Black", (0.45, W), yr, (ZF, ZCANT + 0.05))
            c.box("AB_Black", (-0.45, 0.45), yr, (ZF + 2.02, ZCANT + 0.05))
            g = sorted((e * HALF, e * (HALF + 0.25)))
            c.box("AB_Black", (-0.74, -0.5), g, (ZF, ZF + 2.2))
            c.box("AB_Black", (0.5, 0.74), g, (ZF, ZF + 2.2))
            c.box("AB_Black", (-0.74, 0.74), g, (ZF + 2.04, ZF + 2.2))

    def make_side_door(self, s, yc, w, zt, kind):
        side = "L" if s < 0 else "R"
        name = f"{self.name}_Door_{side}_{'F' if yc > 0 else 'R'}{'' if kind == 'hinge' else '_Slide'}"
        if kind == "slide" and abs(yc) < 3.5:
            name += "2" if yc > 0 else "1"
        mb = MB(name)
        P = plane_x(0)
        if kind == "hinge":
            xo, xi = s * (W - 0.006), s * (W - 0.042)
            h = zt - ZF - 0.03
            zc = ZF + 0.025 + h / 2
            outer = rrect(w - 0.012, h, 0.045, 5, yc, zc)
            win = rrect(w - 0.2, 0.62, 0.05, 5, yc, 2.62)
            mb.frame(self.door_m, outer, _resample(win, len(outer)), P, xi, xo)   # doors are orange all over
            mb.face("AB_Glass", [(s * (W - 0.024), y, z) for y, z in win])
            # pressed panel line and kick plate
            mb.rbox("AB_SteelDark", sorted((xo, xo + s * 0.004)), (yc - w / 2 + 0.05, yc + w / 2 - 0.05), (ZF + 0.05, ZF + 0.28), r=0.003, seg=1)
            mb.box("AB_BerthSeam", sorted((xo, xo + s * 0.002)), (yc - w / 2 + 0.05, yc + w / 2 - 0.05), (2.18, 2.19))
            for k in range(1, 5):
                z = 2.3 + 0.64 * k / 5
                mb.cyl("AB_Steel", (s * (W - 0.03), yc - w / 2 + 0.11, z), (s * (W - 0.03), yc + w / 2 - 0.11, z), 0.006, seg=6, caps=False)
            mb.frame("AB_Rubber", win, rrect(w - 0.24, 0.58, 0.035, 5, yc, 2.62), P, xo, xo + s * 0.006, back=False)
            # inner face colour
            hy = yc - w / 2 + 0.09 if yc > 0 else yc + w / 2 - 0.09
            mb.rbox("AB_Steel", sorted((xo, xo + s * 0.035)), (hy - 0.018, hy + 0.018), (2.05, 2.3), r=0.008)
            mb.rbox("AB_Steel", sorted((xi, xi - s * 0.05)), (hy - 0.018, hy + 0.018), (2.1, 2.25), r=0.008)
            o = mb.finish(self.c, smooth_angle=35)
            hinge_y = yc + w / 2 - 0.006 if yc > 0 else yc - w / 2 + 0.006
            set_origin(o, (xi, hinge_y, ZF + 0.025))
            return o
        xr = sorted((s * (W + 0.006), s * (W + 0.05)))
        ya, yb = yc - w / 2 - 0.05, yc + w / 2 + 0.05
        fm = {('+x' if s > 0 else '-x'): "AB_CoachGrey", ('-x' if s > 0 else '+x'): "AB_WallGrey"}
        mb.box("AB_SteelDark", xr, (ya, yb), (ZF - 0.01, STRIPE[0]), fm=fm)
        mb.box("AB_SteelDark", xr, (ya, yb), (STRIPE[0], STRIPE[1]), fm={**fm, ('+x' if s > 0 else '-x'): self.stripe_m})
        mb.box("AB_SteelDark", xr, (ya, yb), (STRIPE[1], zt + 0.04), fm=fm)
        for k in range(6):
            y = ya + 0.1 + k * (yb - ya - 0.2) / 5
            mb.rbox("AB_CoachGrey", sorted((xr[1] if s > 0 else xr[0], (xr[1] if s > 0 else xr[0]) + s * 0.008)), (y - 0.02, y + 0.02), (ZF + 0.1, zt - 0.1), r=0.005, seg=1)
        for yy in (ya + 0.12, yb - 0.12):
            mb.rbox("AB_Steel", sorted((s * (W + 0.05), s * (W + 0.08))), (yy - 0.02, yy + 0.02), (1.9, 2.45), r=0.01)
        o = mb.finish(self.c, smooth_angle=35)
        set_origin(o, (s * (W + 0.006), yc, ZF))
        return o


def _resample(poly, n):
    pts = [Vector(p) for p in poly]
    L = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        L.append(L[-1] + (b - a).length)
    total = L[-1]
    out = []
    for i in range(n):
        t = total * i / n
        k = max(j for j in range(len(L) - 1) if L[j] <= t)
        a, b = pts[k], pts[(k + 1) % len(pts)]
        seglen = L[k + 1] - L[k]
        p = a.lerp(b, (t - L[k]) / seglen if seglen > 0 else 0)
        out.append((p.x, p.y))
    return out


def build_coach(kind, parent_coll):
    return Coach(kind, parent_coll).build()
