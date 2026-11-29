"""WAP-5 in Amrit Bharat push-pull configuration (v3, photo + spec matched).

Dimensions (WAP-5 specification table, Wikipedia citing IRFCA / IRICEN):
  length over headstocks 16,880 mm, over buffers 18,162 mm, body width 3,142 mm,
  height with pantograph locked down 4,237 mm, cab length 2,434 mm,
  bogie centres 10,200 mm, bogie wheelbase 2,800 mm, wheels 1,092 mm, CBC couplers,
  wheel-mounted disc brakes. Aerodynamic cab one end, conventional (WAM-4 type)
  cab at the other (IRFCA, loco 35030).
Shape / livery: photos of 35028 at SMVT Bengaluru (Wikimedia Commons).

Origin: rail top, between bogies. Streamlined cab = +Y, blunt cab = -Y.
"""
import math
import bmesh
from mathutils import Vector, Matrix
from ablib import (MB, UVQuads, coll, empty, set_parent, set_origin, solidify,
                   boolean_diff, assign_materials, smooth_by_angle, side_text,
                   front_text, clip_rect, rrect, plane_x, plane_y, mirror_ring, box_uv)
import bogies

HW = 1.571                # half of 3,142 mm body width
T = 0.04
ROOF = 3.98               # roof top (pantograph locked-down height 4.237)
ZBODY = 1.25              # body bottom edge
ZFL = 1.75                # cab / machine-room floor
HEADSTOCK = 8.44          # 16,880 / 2
COUPLER_FACE = 9.081      # 18,162 / 2
CAB_BACK = 7.2            # aerodynamic cab back wall
RCAB_BACK = -6.15             # blunt cab back wall (ref_ig_02 side view, 78.6 px/m)
BOGIE_Y = 5.1             # 10,200 / 2
STRIPE = (1.98, 2.38)     # orange mid stripe
TOPBAND = 3.72            # orange roof-edge band starts (measured 3.74)
DOOR_TOP = 3.7
WS = (2.75, 3.52)         # windshield glass bottom / top (measured, ref_ig_01)
UG = (3.58, 3.82)         # upper glass band with the roof headlamp behind it
SURROUND = (2.63, 3.88)   # dark-grey windshield surround
LOW_ORANGE = 1.78         # lower edge of the orange nose band at the centre line
LEAN = 0.5                # rearward lean of the side panels over their height
FDOOR = (7.3, 7.95)
RDOOR = (-6.82, -6.25)

ZS = [1.25, 1.32, 1.4, 1.5, 1.6, 1.7, 1.78, 1.86, 1.94, 1.98, 2.1, 2.2, 2.38, 2.5, 2.63,
      2.75, 2.95, 3.15, 3.35, 3.52, 3.58, 3.68, 3.75, 3.82, 3.88, 3.93, 3.96, 3.98]
# side profile of the nose at the centre line (y of the front face)
FRONT = [(1.25, 8.8), (1.32, 8.9), (1.4, 8.98), (1.5, 9.06), (1.6, 9.12), (1.78, 9.2),
         (1.98, 9.25), (2.2, 9.27), (2.38, 9.27), (2.5, 9.26), (2.63, 9.24), (2.75, 9.2),
         (2.95, 9.05), (3.15, 8.9), (3.35, 8.73), (3.52, 8.58), (3.58, 8.54), (3.68, 8.5),
         (3.75, 8.45), (3.82, 8.4), (3.88, 8.34), (3.93, 8.25), (3.96, 8.14), (3.98, 8.0)]
# plan shape: flat front half-width, chamfer depth (front corner to side);
# raked glass + deep chamfers give the cone (fitted to ref_ig_01, see fit_nose.py)
FLAT = [(1.25, 1.05), (1.6, 1.1), (2.2, 1.12), (2.75, 1.1), (3.52, 1.04), (3.88, 1.0), (3.98, 0.95)]
CHAMF = [(1.25, 0.42), (2.2, 0.48), (2.75, 0.52), (3.52, 0.6), (3.98, 0.68)]
GLASS_HW = [(2.75, 0.93), (3.52, 0.95)]
UG_HW = 0.86
SURROUND_HW = [(2.63, 1.16), (3.88, 1.07)]
REAR = [(1.02, -8.4), (1.12, -8.43), (1.25, -8.44), (3.62, -8.44), (3.68, -8.43),
        (3.78, -8.4), (3.86, -8.35), (3.92, -8.27), (3.96, -8.16), (3.98, -8.02)]


def interp(tab, z):
    if z <= tab[0][0]:
        return tab[0][1]
    for (z0, v0), (z1, v1) in zip(tab, tab[1:]):
        if z <= z1:
            return v0 + (v1 - v0) * (z - z0) / (z1 - z0)
    return tab[-1][1]


def hw(z):
    if z < ZBODY:
        return HW - (ZBODY - z) * 0.35
    if z <= 3.68:
        return HW
    return HW - 0.3 + math.sqrt(max(0.0, 0.09 - (z - 3.68) ** 2))


def yf(z):
    return interp(FRONT, z)


def rf(z):
    """Depth from the front face back to where the flat side starts."""
    return interp(CHAMF, z)


def flat_hw(z):
    return min(interp(FLAT, z), hw(z) - 0.25)


def yr(z):
    return interp(REAR, z)


RR = 0.2
NF, NB1, NCH, NB2, NS, NRA, NRF = 12, 8, 10, 8, 64, 6, 7
R_FRONT, R_SIDE = 0.11, 0.22   # fillets on the two chamfer edges


def _bez(p0, p1, p2, n):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def front_outline(z):
    """Right half of the nose in plan, from the centre line to the start of the flat side:
    flat front -> rounded edge -> straight chamfer facet -> rounded edge."""
    h, f, c, a = hw(z), yf(z), rf(z), flat_hw(z)
    B = Vector((a, f))
    C = Vector((h, f - c))
    u1 = Vector((1, 0))
    u2 = (C - B).normalized()
    u3 = Vector((0, -1))
    t1 = R_FRONT * math.tan(math.acos(max(-1, min(1, u1.dot(u2)))) / 2)
    t2 = R_SIDE * math.tan(math.acos(max(-1, min(1, u2.dot(u3)))) / 2)
    T1, T2 = B - u1 * t1, B + u2 * t1
    T3, T4 = C - u2 * t2, C + u3 * t2
    pts = [(T1.x * i / NF, f) for i in range(NF)]
    pts += _bez(T1, B, T2, NB1)
    for i in range(1, NCH):
        p = T2.lerp(T3, i / NCH)
        pts.append((p.x, p.y))
    pts += _bez(T3, C, T4, NB2)
    return pts


def outline(z):
    h, f, r, b = hw(z), yf(z), rf(z), yr(z)
    pts = front_outline(z)
    y0, y1 = pts[-1][1], b + RR
    for i in range(1, NS + 1):
        pts.append((h, y0 + (y1 - y0) * i / (NS + 1)))
    cx, cy = h - RR, b + RR
    for i in range(NRA + 1):
        a = math.radians(90 * i / NRA)
        pts.append((cx + RR * math.cos(a), cy - RR * math.sin(a)))
    for i in range(1, NRF + 1):
        pts.append(((h - RR) * (1 - i / NRF), b))
    return pts


def front_surface_y(x, z):
    pts = front_outline(z)
    ax = abs(x)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= ax <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (ax - x0) / (x1 - x0)
    return pts[-1][1]


def corner_angle(x, z):
    """Plan-view angle of the surface normal at lateral position x (0 = straight ahead)."""
    pts = front_outline(z)
    ax = abs(x)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= ax <= x1 and x1 > x0:
            return math.atan2(y0 - y1, x1 - x0)
    return math.pi / 2


def side_start(z):
    return yf(z) - rf(z)


_EDGE = {}
_SURR = {}


def surround_x(z):
    """Half-width of the dark windshield surround: it ends where the front-corner
    fillet ends, i.e. on a mesh column, so its edge is a clean line (no stair-steps)."""
    k = round(z, 4)
    if k not in _SURR:
        _SURR[k] = front_outline(z)[NF + NB1][0]
    return _SURR[k]


def side_edge(z):
    """y where the corner fillet ends and the flat side begins (last outline point).
    Livery tests use this so the colour boundary follows a mesh column exactly."""
    k = round(z, 4)
    if k not in _EDGE:
        _EDGE[k] = front_outline(z)[-1][1]
    return _EDGE[k]


def wrap_edge(z):
    """Rear edge of the orange cab wrap on the side, leaning back like the windshield."""
    return side_start(z) - 0.25 - (z - STRIPE[1]) * 0.42


def front_grey_limit(c):
    """Height below which the nose is grey: low at the centre, rising round the facets."""
    ax = abs(c.x)
    if c.y > side_start(c.z) - 0.01:
        t = ax / HW
    else:
        t = 1.0
    t = max(0.0, min(1.0, t)) ** 1.6
    s = t * t * (3 - 2 * t)
    return LOW_ORANGE + (STRIPE[0] - LOW_ORANGE) * s


def side_panel_edge(y_bottom, z):
    return y_bottom - LEAN * (z - ZBODY) / (TOPBAND - ZBODY)


def shell_material(c, n):
    z = c.z
    yy = c.y - max(-6.0, min(6.3, c.y))
    d = Vector((c.x, yy * 2.0, z - 2.6))
    reveal = (abs(n.x) < 0.5 and HW - T - 0.006 < abs(c.x) < HW + 0.006 and ZFL - 0.1 < z < 3.62
              and -8.3 < c.y < 8.3)
    if reveal:
        return "AB_Black"
    if c.y < -HEADSTOCK + 0.06 and abs(n.y) < 0.5 and 2.5 < z < 3.5:
        return "AB_Black"
    if n.dot(d) < 0:
        return "AB_CabWall"
    if n.z < -0.9:
        return "AB_Under"
    if n.z > 0.9 and z > ROOF - 0.02:
        return "AB_Orange" if (c.y > 6.3 or c.y < RCAB_BACK) else "AB_RoofDark"
    front = c.y > side_edge(z) - 0.01
    if z >= TOPBAND and not front:
        return "AB_Orange"
    if front:
        if SURROUND[0] <= z <= SURROUND[1] and abs(c.x) < surround_x(z) - 0.002:
            return "AB_LocoPanel"          # dark-grey windshield surround
        if z >= SURROUND[1]:
            return "AB_Orange"
        return "AB_Orange" if z >= front_grey_limit(c) - 0.004 else "AB_LocoMid"
    if c.y < -8.2 and z < TOPBAND:
        return "AB_LocoPanel"          # blunt cab end is dark grey (ref_ig_02); stripe stops at the diagonal
    if STRIPE[0] <= z < STRIPE[1]:
        return "AB_Orange"
    return "AB_LocoMid"


INNER_HW = HW - T - 0.005


def inner_poly():
    pts = [(0, ZFL - 0.4), (INNER_HW, ZFL - 0.4), (INNER_HW, 3.68)]
    for i in range(1, 9):
        a = math.radians(90 * i / 8)
        pts.append((INNER_HW - 0.3 + 0.3 * math.cos(a), 3.68 + (0.3 - T) * math.sin(a)))
    pts.append((0, ROOF - T - 0.005))
    return mirror_ring(pts)


INNER = inner_poly()


def insulator(mb, p0, h, r=0.05, sheds=4, m="AB_White"):
    prof = [(0, 0.0), (0, r * 0.6)]
    for k in range(sheds):
        t = 0.05 + k * (h - 0.08) / sheds
        prof += [(t, r * 0.6), (t + 0.01, r * 1.7), (t + 0.026, r * 0.6)]
    prof += [(h, r * 0.6), (h, 0.0)]
    mb.lathe(m, p0, (0, 0, 1), prof, seg=16, closed=False)


class Loco:
    def __init__(self, parent_coll, name="AB2_WAP5"):
        self.name = name
        self.c = coll(name, parent_coll)
        self.root = empty(name, (0, 0, 0), self.c)
        self.ext = MB(name + "_Exterior")
        self.dec = MB(name + "_Decals")
        self.inn = MB(name + "_Interior")
        self.glass = MB(name + "_Glass")
        self.col = MB(name + "_Collision-colonly")
        self.cut = MB(name + "_cutter")
        self.weather = UVQuads(name + "_Weathering")
        self.doors = []
        self.extra = []

    # ------------------------------------------------------------ shell
    def build_shell(self):
        # rows: fixed heights, except in the lower nose where one row follows the
        # orange/grey boundary exactly (so the livery edge is a clean curve)
        ncol = len(outline(1.6))
        bnd = []
        for i in range(ncol):
            x, y = outline(1.6)[i]
            bnd.append(min(1.95, front_grey_limit(Vector((x, y, 1.6)))))
        row_fns = [lambda i, z=z: z for z in (1.02, 1.12, 1.25)]
        for f in (0.25, 0.5, 0.75):
            row_fns.append(lambda i, f=f: 1.25 + (bnd[i] - 1.25) * f)
        row_fns.append(lambda i: bnd[i])
        for f in (0.4, 0.75):
            row_fns.append(lambda i, f=f: bnd[i] + (STRIPE[0] - bnd[i]) * f)
        row_fns += [lambda i, z=z: z for z in ZS if z >= STRIPE[0]]
        rings = []
        for fn in row_fns:
            right = []
            for i in range(ncol):
                z = fn(i)
                x, y = outline(z)[i]
                right.append((x, y, z))
            left = [(-x, y, z) for x, y, z in reversed(right[1:-1])]
            rings.append(right + left)
        sh = MB(self.name + "_Shell")
        sh.loft("AB_LocoMid", rings)
        bm = sh.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        ws = []
        for f in bm.faces:
            cc = f.calc_center_median()
            if cc.y < side_start(cc.z) - 0.02 or f.normal.y < 0.25:
                continue
            if WS[0] < cc.z < WS[1] and abs(cc.x) < interp(GLASS_HW, cc.z):
                ws.append(f)
            elif UG[0] < cc.z < UG[1] and abs(cc.x) < UG_HW:
                ws.append(f)
        for f in ws:
            self.glass.face("AB_GlassCab", [v.co.copy() for v in f.verts])
        bmesh.ops.delete(bm, geom=ws, context='FACES')
        obj = sh.finish(self.c, recalc=False)
        solidify(obj, T)

        P = plane_x(0)
        for s in (1, -1):
            for y0, y1 in (FDOOR, RDOOR):
                self.cut.prism("AB_Black", rrect(y1 - y0, DOOR_TOP - ZFL - 0.02, 0.06, 6, (y0 + y1) / 2, (ZFL + 0.02 + DOOR_TOP) / 2),
                               P, s * (HW - T - 0.1), s * (HW + 0.1))
                self.doors.append((s, y0, y1))
            # aerodynamic cab: trapezoid side window following the windshield rake
            trap = ((8.04, 2.6), (8.5, 2.6), (8.12, 3.38), (8.04, 3.38))
            # aero cab trapezoid window (rubber frame); blunt cab window with a light frame
            # (blunt-cab window measured from ref_ig_02: y -7.65..-7.08, z 2.85..3.55)
            rect = rrect(0.57, 0.7, 0.08, 4, -7.36, 3.2)
            for poly, fm in ((trap, "AB_Rubber"), (rect, "AB_LocoGrey")):
                self.cut.prism("AB_Black", list(poly), P, s * (HW - T - 0.1), s * (HW + 0.1))
                self.glass.face("AB_GlassCab", [(s * (HW - T * 0.5), y, z) for y, z in poly])
                self.ext.frame(fm, self._grow(poly, 0.04), list(poly), P, s * HW, s * (HW + 0.014))
            # machine-room grille windows (measured, they differ between the two sides)
            wins = [(5.05, 0.36, 1), (-2.14, 0.64, 2)] if s > 0 else [(5.05, 0.36, 1), (-5.26, 1.28, 2)]
            for yc, w, cols in wins:
                self.grille_window(s, yc, w, 1.0, 3.1, cols)
        # blunt cab windshields (two panes)
        for xc in (-0.68, 0.68):
            r = rrect(1.0, 0.75, 0.07, 5, xc, 2.95)
            self.cut.prism("AB_Black", r, plane_y(0), -HEADSTOCK - 0.2, -HEADSTOCK + 0.15)
            self.glass.face("AB_GlassCab", [(x, -HEADSTOCK + 0.02, z) for x, z in r])
            self.ext.frame("AB_Rubber", rrect(1.07, 0.82, 0.1, 5, xc, 2.95), r, plane_y(0), -HEADSTOCK, -HEADSTOCK - 0.012)
        boolean_diff(obj, self.cut.finish(self.c))
        assign_materials(obj, shell_material)
        smooth_by_angle(obj, 32)
        return obj

    def grille_window(self, s, yc, w, h, zc, cols):
        """Machine-room window: frame, mullions and horizontal louvres behind."""
        P = plane_x(0)
        r = rrect(w, h, 0.04, 4, yc, zc)
        self.cut.prism("AB_Black", r, P, s * (HW - T - 0.1), s * (HW + 0.1))
        self.ext.frame("AB_LocoPanel", rrect(w + 0.1, h + 0.1, 0.07, 4, yc, zc), r, P, s * HW, s * (HW + 0.02))
        for c in range(1, cols):
            y = yc - w / 2 + w * c / cols
            self.ext.rbox("AB_LocoPanel", sorted((s * (HW - 0.03), s * (HW + 0.01))), (y - 0.025, y + 0.025), (zc - h / 2, zc + h / 2), r=0.006, seg=1)
        if cols > 1 and w > 1.0:
            self.ext.rbox("AB_LocoPanel", sorted((s * (HW - 0.03), s * (HW + 0.01))), (yc - w / 2, yc + w / 2), (zc - 0.025, zc + 0.025), r=0.006, seg=1)
        for k in range(int(h / 0.065)):
            z = zc - h / 2 + 0.04 + k * 0.065
            self.ext.rbox("AB_Under", sorted((s * (HW - 0.035), s * (HW - 0.012))), (yc - w / 2 + 0.02, yc + w / 2 - 0.02), (z, z + 0.032), r=0.004, seg=1)

    @staticmethod
    def _grow(poly, d):
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        out = []
        for x, y in poly:
            v = Vector((x - cx, y - cy))
            l = v.length
            out.append((cx + v.x * (l + d) / l, cy + v.y * (l + d) / l))
        return out

    # ------------------------------------------------------------ livery decals
    def decals(self):
        d = self.dec
        zb, zt = STRIPE[1], TOPBAND
        for s in (1, -1):
            P = plane_x(s * (HW + 0.002))

            def quad(pts, m):
                pts = list(pts)
                if s < 0:
                    pts.reverse()
                d.decal(m, pts, P, 0.0)
            # orange cab wrap on the flat side, ending in a raked edge
            zs = [zb + (zt - zb) * k / 12 for k in range(13)]
            wrap = [(wrap_edge(zb), zb)] + [(side_edge(z) + 0.004, z) for z in zs] + [(wrap_edge(zt), zt)]
            quad(wrap, "AB_Orange")
            # cab side dark panel: from the orange wrap edge back to the door
            quad([(FDOOR[1], zb), (wrap_edge(zb), zb), (wrap_edge(zt), zt), (FDOOR[1], zt)], "AB_LocoPanel")
            # behind the door: dark (upper), light parallelogram (upper), dark band (full height)
            e1, e2, e3 = 6.2, 5.3, 4.3
            E = side_panel_edge
            quad([(E(e1, zb), zb), (FDOOR[0], zb), (FDOOR[0], zt), (E(e1, zt), zt)], "AB_LocoPanel")
            quad([(E(e2, zb), zb), (E(e1, zb), zb), (E(e1, zt), zt), (E(e2, zt), zt)], "AB_LocoGrey")
            for z0, z1 in ((ZBODY, STRIPE[0]), (zb, zt)):
                quad([(E(e3, z0), z0), (E(e2, z0), z0), (E(e2, z1), z1), (E(e3, z1), z1)], "AB_LocoPanel")
            # blunt-cab end (ref_ig_02 side view): dark panel from the end back to a raked
            # diagonal where the orange stripe starts, plus an orange slash at the lower corner
            def rd(z):
                return -4.81 + (z - 1.36) * (-1.34 / 2.56)
            quad([(-8.24, ZBODY), (rd(ZBODY), ZBODY), (rd(zt), zt), (-8.24, zt)], "AB_LocoPanel")
            P2 = plane_x(s * (HW + 0.003))
            slash = [(-7.99, 1.36), (-7.55, 1.36), (-8.1, 2.28), (-8.24, 2.28)]
            d.decal("AB_Orange", slash if s > 0 else list(reversed(slash)), P2, 0.0)
            # IIII marks: four slanted orange bars on a dark band under the roof edge
            band = [(-4.5, 3.4), (-2.59, 3.4), (-2.59, 3.71), (-4.32, 3.71)]
            quad(band, "AB_LocoPanel")
            for k in range(4):
                y0 = -3.83 + k * 0.31
                bar = [(y0, 3.43), (y0 + 0.18, 3.43), (y0 + 0.26, 3.68), (y0 + 0.08, 3.68)]
                d.decal("AB_Orange", bar if s > 0 else list(reversed(bar)), P2, 0.0)
            side_text(self.ext, "35028", 0.1, "AB_Black", s * (HW + 0.001), 6.85, 2.24, s)
            side_text(self.ext, "WAP5", 0.1, "AB_Black", s * (HW + 0.001), 6.85, 2.1, s)
            side_text(self.ext, "PILOT TRAIN MANAGER", 0.055, "AB_Black", s * (HW + 0.001), 8.35, 2.16, s)
            if s < 0:
                side_text(self.ext, "भारतीय रेल", 0.58, "AB_Orange", s * (HW + 0.004), -1.06, 3.1, s, deva=True)
            else:
                side_text(self.ext, "INDIAN RAILWAYS", 0.42, "AB_Orange", s * (HW + 0.004), 1.2, 3.1, s)
            side_text(self.ext, "CLW", 0.06, "AB_Orange", s * (HW + 0.001), 7.0, 1.4, s)
        # cab front lettering on the lower orange band (as on 35028)
        # (large black characters, as on the real locos: class, works, number)
        zt = 1.98
        front_text(self.ext, "35028", 0.17, "AB_Black", 0.68, front_surface_y(0.68, zt) + 0.004, zt)
        front_text(self.ext, "WAP 5", 0.17, "AB_Black", -0.68, front_surface_y(0.68, zt) + 0.004, zt)
        front_text(self.ext, "CLW", 0.1, "AB_Black", 0.0, front_surface_y(0.0, zt) + 0.004, zt)

    # ------------------------------------------------------------ cab front
    def cab_front(self):
        mb = self.ext
        # raised bonnet panel under the windshield (z 2.18-2.62, +-0.70 m), carrying the flag
        yb = yf(2.4)
        prof = [(yb - 0.06, 2.18), (yb + 0.05, 2.18), (yb + 0.09, 2.235), (yb + 0.12, 2.48),
                (yb + 0.112, 2.55), (yb + 0.078, 2.6), (yb + 0.025, 2.622), (yb - 0.06, 2.622)]
        mb.prism_yz("AB_Orange", prof, -0.72, 0.72)
        for s in (1, -1):
            # rounded side cheeks of the bonnet
            for k, (x0, x1, sh) in enumerate(((0.72, 0.748, 0.006), (0.748, 0.763, 0.02))):
                mb.prism_yz("AB_Orange", [(y - sh, z + (sh if z > 2.4 else -0.0)) for y, z in prof],
                            s * x0, s * x1)
        for x in (-0.45, -0.15, 0.15, 0.45):
            mb.box("AB_Black", (x - 0.022, x + 0.022), (yb + 0.045, yb + 0.055), (2.18, 2.205))

        def on_bonnet(z):
            return yb + 0.09 + (z - 2.235) * (0.03 / 0.245) + 0.003
        for m, z0, z1 in (("AB_FlagGreen", 2.3, 2.37), ("AB_White", 2.37, 2.44), ("AB_FlagSaffron", 2.44, 2.51)):
            pts = [(-0.17, on_bonnet(z0), z0), (0.17, on_bonnet(z0), z0), (0.17, on_bonnet(z1), z1), (-0.17, on_bonnet(z1), z1)]
            mb.face(m, pts)
        # Ashoka chakra: rim, hub and spokes (not a solid dot)
        yc_, zc_ = on_bonnet(2.405) + 0.001, 2.405
        mb.lathe("AB_FlagNavy", (0, yc_, zc_), (0, 1, 0), [(0.0, 0.023), (0.002, 0.023), (0.002, 0.029), (0.0, 0.029)], seg=24)
        mb.cyl("AB_FlagNavy", (0, yc_, zc_), (0, yc_ + 0.002, zc_), 0.006, seg=10)
        for k in range(12):
            a = math.radians(15 * k)
            dx, dz = 0.026 * math.cos(a), 0.026 * math.sin(a)
            mb.tube("AB_FlagNavy", [(-dx, yc_ + 0.001, zc_ - dz), (dx, yc_ + 0.001, zc_ + dz)], 0.0012, seg=3, caps=False)
        # handrail under the windshield and lamp irons on the nose corners
        zr = 2.69
        mb.tube("AB_Steel", [(x, front_surface_y(x, zr) + (0.0 if abs(x) > 0.89 else 0.05), zr) for x in (-0.9, -0.84, -0.4, 0.0, 0.4, 0.84, 0.9)], 0.012, seg=8)
        for s in (1, -1):
            xl = s * 0.62
            mb.rbox("AB_SteelDark", (xl - 0.015, xl + 0.015), (front_surface_y(xl, 1.72), front_surface_y(xl, 1.72) + 0.05), (1.68, 1.76), r=0.004, seg=1)
            # red tail / marker lamps low on the nose
            xm = s * 1.02
            ym = front_surface_y(xm, 1.84)
            mb.cyl("AB_BlackGloss", (xm, ym - 0.01, 1.84), (xm, ym + 0.012, 1.84), 0.05, seg=16)
            mb.cyl("AB_RedLamp", (xm, ym + 0.012, 1.84), (xm, ym + 0.016, 1.84), 0.036, seg=16)
        # square recessed lamp pods beside the bonnet (centres +-0.93 m, z 2.03-2.47)
        for s in (1, -1):
            x, z = s * 1.0, 2.25
            y = front_surface_y(x, z)
            mb.rbox("AB_BlackGloss", (x - 0.14, x + 0.14), (y - 0.06, y + 0.012), (2.03, 2.47), r=0.025, seg=2)
            mb.rbox("AB_LocoPanel", (x - 0.115, x + 0.115), (y + 0.005, y + 0.014), (2.05, 2.45), r=0.015, seg=1)
            for zz in (2.355, 2.145):
                # dished reflector with a small bright source, as a real lamp unit
                mb.lathe("AB_Steel", (x, y + 0.002, zz), (0, 1, 0), [(0.0, 0.03), (0.012, 0.055), (0.02, 0.08), (0.022, 0.088)], seg=24, closed=False)
                mb.cyl("AB_BlackGloss", (x, y + 0.0, zz), (x, y + 0.004, zz), 0.088, seg=24)
                mb.cyl("AB_Headlamp", (x, y + 0.004, zz), (x, y + 0.008, zz), 0.034, seg=16)
            # tinted cover glass over the whole pod, held by a bolted bezel
            self.glass.face("AB_GlassCab", [(x - 0.112, y + 0.027, 2.055), (x + 0.112, y + 0.027, 2.055), (x + 0.112, y + 0.027, 2.445), (x - 0.112, y + 0.027, 2.445)])
            mb.frame("AB_BlackGloss", rrect(0.27, 0.43, 0.03, 3, x, 2.25), rrect(0.225, 0.39, 0.018, 3, x, 2.25), plane_y(0), y + 0.012, y + 0.03)
            for bx_ in (-0.124, 0.124):
                for bz_ in (2.07, 2.25, 2.43):
                    mb.cyl("AB_Steel", (x + bx_, y + 0.03, bz_), (x + bx_, y + 0.034, bz_), 0.007, seg=6)
        # pantograph wipers parked in a V on the windshield
        for px, ang in ((0.3, 62), (-0.1, 118)):
            pv = Vector((px, 0, 2.82))
            dvec = Vector((math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))))

            def on_glass(t, off=0.0):
                q = pv + dvec * t
                return Vector((q.x + off, front_surface_y(q.x + off, q.z) + 0.03, q.z))
            for off in (0.0, 0.045):
                mb.tube("AB_Black", [on_glass(0.0, off), on_glass(0.5, off)], 0.008, seg=6)
            mb.tube("AB_Black", [on_glass(t, 0.022) for t in (0.08, 0.35, 0.62, 0.8)], 0.012, seg=6)
            mb.cyl("AB_Black", on_glass(0) - Vector((0, 0.03, 0)), on_glass(0) + Vector((0, 0.012, 0)), 0.032, seg=12)
        # twin roof headlamp behind the upper glass band
        zc = 3.7
        yl = front_surface_y(0, zc) - 0.07
        mb.rbox("AB_BlackGloss", (-0.24, 0.24), (yl - 0.08, yl), (zc - 0.08, zc + 0.08), r=0.06, seg=3)
        for x in (-0.11, 0.11):
            mb.cyl("AB_Steel", (x, yl, zc), (x, yl + 0.01, zc), 0.07, seg=20)
            mb.cyl("AB_Headlamp", (x, yl + 0.01, zc), (x, yl + 0.016, zc), 0.056, seg=20)
        # sun visor / roller blind behind the windshield
        mb.rbox("AB_Black", (-0.95, 0.95), (yf(3.45) - 0.12, yf(3.45) - 0.08), (3.38, 3.5), r=0.01)
        # roof: raised hatch behind the cab front, horn cluster on the left
        mb.rbox("AB_LocoMid", (-0.72, 0.72), (7.55, 8.15), (ROOF - 0.02, ROOF + 0.13), r=0.04, seg=2)
        for k, x in enumerate((0.62, 0.86)):
            mb.cyl("AB_Black", (x, 7.95, ROOF + 0.2), (x, 8.3, ROOF + 0.21), 0.03, seg=12, r1=0.085)
            mb.cyl("AB_Black", (x, 7.85, ROOF + 0.2), (x, 7.95, ROOF + 0.2), 0.045, seg=12)
        mb.rbox("AB_LocoMid", (0.55, 0.95), (7.75, 7.95), (ROOF - 0.02, ROOF + 0.18), r=0.02)
        mb.cyl("AB_Orange", (0.0, 7.4, ROOF), (0.0, 7.4, ROOF + 0.3), 0.04, seg=10)

    # ------------------------------------------------------------ underframe / nose gear
    def undergear(self):
        mb = self.ext
        for s in (1, -1):
            mb.rbox("AB_Under", (s * 1.3, s * 1.5), (-HEADSTOCK, 8.3), (0.98, ZBODY), r=0.02)
            mb.rbox("AB_LocoPanel", (s * 1.45, s * (HW - 0.01)), (-HEADSTOCK, 8.3), (1.16, ZBODY), r=0.01)
        # full-width front skirt (z 0.16-1.38, +-1.37 m) with chamfered corners and a V plow
        def ring(z, yfront, hwid, ch, plow=0.0):
            return [(0.0, yfront + plow, z), (hwid - ch, yfront, z), (hwid, yfront - 0.3, z), (hwid, 8.25, z),
                    (-hwid, 8.25, z), (-hwid, yfront - 0.3, z), (-(hwid - ch), yfront, z)]
        rings = [ring(0.16, 8.95, 1.22, 0.55, 0.3), ring(0.42, 9.08, 1.35, 0.38, 0.04),
                 ring(0.48, 9.1, 1.37, 0.37), ring(1.3, 9.08, 1.37, 0.37), ring(1.38, 9.04, 1.34, 0.36)]
        mb.loft("AB_LocoMid", rings)
        # coupler pocket with CBC, hoses and fittings
        yp = 9.1
        mb.rbox("AB_Under", (-0.55, 0.55), (yp - 0.25, yp + 0.004), (0.66, 1.3), r=0.03)
        self._coupler(mb, yp - 0.2, 1, 9.42)
        for x, m, z_end in ((0.32, "AB_Black", 0.56), (-0.34, "AB_Black", 0.58), (0.58, "AB_Black", 0.62)):
            mb.tube(m, [(x, yp, 1.0), (x * 1.05, yp + 0.12, 0.85), (x * 1.15, yp + 0.08, z_end + 0.08), (x * 1.25, yp + 0.02, z_end)], 0.024, seg=8)
            mb.cyl("AB_Yellow", (x * 1.25, yp + 0.02, z_end), (x * 1.25, yp + 0.02, z_end - 0.06), 0.032, seg=8)
        for x in (0.75, -0.8):
            mb.rbox("AB_SteelDark", (x - 0.13, x + 0.13), (yp - 0.02, yp + 0.04), (1.0, 1.12), r=0.01)
            mb.cyl("AB_SteelDark", (x, yp + 0.04, 1.06), (x, yp + 0.12, 1.06), 0.025, seg=8)
        # main frame equipment between the bogies
        mb.rbox("AB_Under", (-1.08, 1.08), (-2.6, 2.6), (0.5, 1.02), r=0.06, seg=2)        # transformer tank
        for k in range(11):
            y = -2.5 + k * 0.5
            mb.rbox("AB_SteelDark", (-1.14, 1.14), (y, y + 0.05), (0.56, 0.98), r=0.01, seg=1)
        for s in (1, -1):
            mb.cyl("AB_LocoPanel", (s * 1.25, -2.55, 0.8), (s * 1.25, -0.5, 0.8), 0.19, seg=24)
            mb.sphere("AB_LocoPanel", (s * 1.25, -2.55, 0.8), 0.19, seg=24, rings=8)
            mb.sphere("AB_LocoPanel", (s * 1.25, -0.5, 0.8), 0.19, seg=24, rings=8)
            mb.rbox("AB_Under", (s * 1.02, s * 1.45), (0.4, 2.5), (0.6, 1.02), r=0.03)
            for k in range(4):
                y = 0.55 + k * 0.5
                mb.rbox("AB_SteelDark", (s * 1.44, s * 1.46), (y, y + 0.36), (0.68, 0.94), r=0.005, seg=1)
                mb.box("AB_Yellow", (s * 1.46, s * 1.462), (y + 0.15, y + 0.2), (0.88, 0.91))
            mb.tube("AB_Black", [(s * 0.92, -HEADSTOCK + 0.1, 0.95), (s * 0.92, -3.0, 0.92), (s * 0.92, 3.0, 0.92), (s * 0.92, 8.3, 0.95)], 0.02, seg=6)
            mb.tube("AB_SteelDark", [(s * 1.12, -2.7, 1.0), (s * 1.12, 2.7, 1.0)], 0.03, seg=8)
        # rear (blunt) headstock, CBC, hoses
        mb.rbox("AB_LocoPanel", (-1.5, 1.5), (-HEADSTOCK - 0.16, -HEADSTOCK + 0.02), (0.82, ZBODY), r=0.03)
        mb.rbox("AB_Yellow", (-1.5, 1.5), (-HEADSTOCK - 0.17, -HEADSTOCK - 0.15), (0.82, 0.88), r=0.005, seg=1)
        self._coupler(mb, -HEADSTOCK - 0.16, -1, -COUPLER_FACE)
        for x, m in ((-0.38, "AB_Red"), (0.38, "AB_Yellow"), (-0.6, "AB_Black"), (0.6, "AB_Black")):
            mb.tube(m, [(x, -HEADSTOCK - 0.15, 1.0), (x, -HEADSTOCK - 0.42, 0.95), (x * 0.92, -HEADSTOCK - 0.48, 0.74)], 0.027, seg=8)
        for s in (1, -1):
            mb.rbox("AB_SteelDark", sorted((s * 0.9, s * 1.35)), (-HEADSTOCK - 0.3, -HEADSTOCK - 0.16), (0.2, 0.82), r=0.02)

    def _coupler(self, mb, y_mount, e, y_face):
        mb.rbox("AB_SteelDark", (-0.12, 0.12), sorted((y_mount - e * 0.3, y_face - e * 0.22)), (1.03, 1.18), r=0.02)
        yh = y_face - e * 0.22
        mb.rbox("AB_LocoPanel", (-0.21, 0.17), sorted((yh, y_face - e * 0.01)), (0.98, 1.24), r=0.03, seg=2)
        mb.rbox("AB_LocoPanel", (0.04, 0.27), sorted((y_face - e * 0.14, y_face)), (1.0, 1.21), r=0.03, seg=2)
        mb.rbox("AB_LocoPanel", (-0.25, -0.06), sorted((y_face - e * 0.12, y_face - e * 0.005)), (1.01, 1.2), r=0.02, seg=2)
        mb.cyl("AB_SteelDark", (-0.17, yh + e * 0.05, 1.105), (-0.33, yh + e * 0.05, 1.105), 0.028, seg=8)

    # ------------------------------------------------------------ sides, rear cab, roof
    def sides_and_roof(self):
        mb = self.ext
        for s in (1, -1):
            for y0, y1 in (FDOOR, RDOOR):
                yc = (y0 + y1) / 2
                for dd in (-1, 1):
                    y = yc + dd * ((y1 - y0) / 2 + 0.085)
                    mb.tube("AB_Steel", [(s * HW, y, 0.6), (s * (HW + 0.07), y, 0.66), (s * (HW + 0.07), y, 3.2), (s * HW, y, 3.26)], 0.016, seg=8)
                for z in (0.5, 0.92, 1.34):
                    mb.rbox("AB_SteelDark", (s * 1.3, s * (HW - 0.01)), (y0 + 0.02, y1 - 0.02), (z - 0.03, z), r=0.006, seg=1)
                    for k in range(4):
                        yy = y0 + 0.1 + k * (y1 - y0 - 0.2) / 3
                        mb.box("AB_Black", (s * 1.32, s * (HW - 0.02)), (yy - 0.01, yy + 0.01), (z, z + 0.004))
                for yy in (y0 - 0.01, y1 - 0.02):
                    mb.rbox("AB_Under", (s * 1.3, s * (HW - 0.01)), (yy, yy + 0.03), (0.44, ZBODY), r=0.005, seg=1)
                # recessed door frame
                mb.frame("AB_LocoPanel", rrect(y1 - y0 + 0.07, DOOR_TOP - ZFL + 0.05, 0.09, 6, yc, (ZFL + DOOR_TOP) / 2),
                         rrect(y1 - y0, 3.5 - ZFL - 0.02, 0.06, 6, yc, (ZFL + 0.02 + 3.5) / 2), plane_x(0), s * HW, s * (HW + 0.008))
            # orange roof-band seams and lifting lugs
            for y in (-4.6, -1.2, 2.2, 5.6):
                mb.box("AB_Black", (s * (HW - 0.005), s * (HW + 0.003)), (y - 0.004, y + 0.004), (TOPBAND + 0.02, 3.66))
            for y in (-6.6, 6.6):
                mb.rbox("AB_SteelDark", sorted((s * HW, s * (HW + 0.03))), (y - 0.06, y + 0.06), (3.48, 3.56), r=0.01)
        # blunt (WAM-4 type) cab front details
        ye = -HEADSTOCK
        for s in (1, -1):
            mb.rbox("AB_BlackGloss", sorted((s * 0.95, s * 1.3)), (ye - 0.06, ye), (2.0, 2.24), r=0.02)
            mb.cyl("AB_Headlamp", (s * 1.05, ye - 0.06, 2.12), (s * 1.05, ye - 0.07, 2.12), 0.07, seg=16)
            mb.cyl("AB_RedLamp", (s * 1.22, ye - 0.06, 2.12), (s * 1.22, ye - 0.07, 2.12), 0.045, seg=12)
            mb.tube("AB_Steel", [(s * 1.4, ye, 1.5), (s * 1.4, ye - 0.07, 1.55), (s * 1.4, ye - 0.07, 3.3), (s * 1.4, ye, 3.35)], 0.015, seg=8)
            # wipers
            mb.tube("AB_Black", [(s * 0.68, ye - 0.02, 2.62), (s * 0.4, ye - 0.02, 3.15)], 0.01, seg=6)
            mb.tube("AB_Black", [(s * 0.45, ye - 0.035, 2.78), (s * 0.3, ye - 0.035, 3.25)], 0.012, seg=6)
        yt = yr(3.92)
        mb.rbox("AB_BlackGloss", (-0.3, 0.3), (yt + 0.06, yt + 0.4), (3.9, 4.08), r=0.05)
        for x in (-0.14, 0.14):
            mb.cyl("AB_Headlamp", (x, yt + 0.06, 3.99), (x, yt + 0.04, 3.99), 0.055, seg=16)
        for s in (1, -1):
            mb.cyl("AB_Black", (s * 0.42, -7.7, ROOF + 0.09), (s * 0.42, -8.05, ROOF + 0.11), 0.03, seg=10, r1=0.075)
        mb.rbox("AB_LocoPanel", (-0.4, 0.4), (ye - 0.02, ye), (1.45, 1.75), r=0.01)
        side_dummy = None  # noqa: F841
        # roof: hatches, equipment, insulators, bus bar, VCB, arresters
        top = ROOF
        for y0, y1 in ((-5.7, -2.9), (-2.5, 0.9), (1.3, 5.8)):
            mb.rbox("AB_RoofDark", (-1.15, 1.15), (y0, y1), (top - 0.02, top + 0.035), r=0.02)
            for k in range(int((y1 - y0) / 0.25)):
                y = y0 + 0.12 + k * 0.25
                for xr in ((-1.0, -0.55), (0.55, 1.0)):
                    mb.rbox("AB_Under", xr, (y, y + 0.1), (top + 0.035, top + 0.045), r=0.003, seg=1)
        for yp in (3.5, -4.0):
            for x in (-0.45, 0.45):
                for dd in (-0.42, 0.42):
                    insulator(mb, (x, yp + dd, top + 0.03), 0.14, sheds=2)
        for y in (-1.8, 0.0, 1.6):
            insulator(mb, (0, y, top + 0.03), 0.26)
        mb.tube("AB_Steel", [(0, -4.0, top + 0.27), (0, 3.5, top + 0.27)], 0.02, seg=8)
        mb.rbox("AB_SteelDark", (-0.3, 0.3), (-0.7, 0.7), (top + 0.03, top + 0.38), r=0.04)
        insulator(mb, (0, 0.0, top + 0.38), 0.18, r=0.055)
        for y in (2.2, -2.6):
            for k in range(3):
                insulator(mb, (0.75, y + k * 0.2, top + 0.03), 0.22 - k * 0.03, r=0.04, sheds=3, m="AB_Under")
        mb.rbox("AB_RoofDark", (-0.9, -0.5), (1.5, 2.6), (top + 0.03, top + 0.2), r=0.03)
        mb.rbox("AB_RoofDark", (0.5, 0.9), (-2.0, -0.9), (top + 0.03, top + 0.2), r=0.03)

    # ------------------------------------------------------------ surface detail + weathering
    def surface_detail(self):
        """Everything that stops the body reading as a smooth shell: panel joints, bolt
        rows, gutter, access hatches, sand fillers, stencils, underframe piping, nose
        fittings, extra roof equipment, and alpha-blended dirt (the *_Weathering mesh)."""
        import random
        rnd = random.Random(11)
        mb = self.ext
        wq = self.weather
        for s in (1, -1):
            grilles = [(5.05, 0.36), (-2.14, 0.64)] if s > 0 else [(5.05, 0.36), (-5.26, 1.28)]
            busy = [(FDOOR[0] - 0.15, FDOOR[1] + 0.15), (RDOOR[0] - 0.15, RDOOR[1] + 0.15)]
            busy += [(yc - w / 2 - 0.1, yc + w / 2 + 0.1) for yc, w in grilles]
            busy += [(7.95, 8.6), (-7.75, -6.95)]          # cab side windows

            def clear(y, pad=0.0):
                return not any(a - pad < y < b + pad for a, b in busy)

            def sbox(m, y0, y1, z0, z1, out, r=0.0):
                xr = sorted((s * (HW - 0.002), s * (HW + out)))
                if r:
                    mb.rbox(m, xr, (y0, y1), (z0, z1), r=r, seg=1)
                else:
                    mb.box(m, xr, (y0, y1), (z0, z1))

            def bolt(y, z, base=0.0, r=0.011):
                mb.cyl("AB_LocoPanel", (s * (HW + base - 0.001), y, z), (s * (HW + base + 0.007), y, z), r, seg=6)

            # vertical panel joints, the joint above the sole bar, rain gutter under the roof band
            for k in range(14):
                y = -7.6 + 1.14 * k
                if y < 7.2:
                    if clear(y):
                        sbox("AB_Black", y - 0.0025, y + 0.0025, ZBODY + 0.03, TOPBAND - 0.03, 0.0012)
                    else:
                        sbox("AB_Black", y - 0.0025, y + 0.0025, ZBODY + 0.03, ZFL - 0.05, 0.0012)
            sbox("AB_Black", -8.2, 7.6, 1.398, 1.402, 0.0012)
            sbox("AB_Orange", -8.25, 7.55, TOPBAND - 0.014, TOPBAND + 0.018, 0.024, r=0.006)
            # bolt rows along the sole bar and under the gutter
            y = -8.1
            while y < 7.5:
                bolt(y, ZBODY + 0.055)
                bolt(y, TOPBAND - 0.07, r=0.009)
                y += 0.24
            # bolts round the grille frames
            for yc, w in grilles:
                for a in (-1, 1):
                    for t in (-0.42, -0.14, 0.14, 0.42):
                        bolt(yc + a * (w / 2 + 0.025), 3.1 + t, base=0.02, r=0.009)
                    nb = max(2, int(w / 0.22))
                    for i in range(nb + 1):
                        bolt(yc - w / 2 + w * i / nb, 3.1 + a * 0.525, base=0.02, r=0.009)
            # access hatches low on the body, with latches
            for yh in (-3.4, -1.3, 0.9, 3.0):
                mb.frame("AB_LocoPanel", rrect(0.76, 0.42, 0.035, 3, yh, 1.66), rrect(0.72, 0.38, 0.02, 3, yh, 1.66),
                         plane_x(0), s * HW, s * (HW + 0.005))
                for dy in (-0.24, 0.24):
                    sbox("AB_SteelDark", yh + dy - 0.022, yh + dy + 0.022, 1.455, 1.49, 0.014, r=0.004)
                for dy in (-0.3, 0.3):
                    sbox("AB_SteelDark", yh + dy - 0.03, yh + dy + 0.03, 1.855, 1.875, 0.012, r=0.003)
            # sand filler lids over the bogies
            for ys in (6.55, 3.75, -3.75, -7.35):
                mb.cyl("AB_LocoPanel", (s * (HW - 0.002), ys, 1.56), (s * (HW + 0.014), ys, 1.56), 0.075, seg=18)
                mb.cyl("AB_Yellow", (s * (HW + 0.014), ys, 1.56), (s * (HW + 0.016), ys, 1.56), 0.03, seg=12)
                sbox("AB_SteelDark", ys - 0.012, ys + 0.012, 1.63, 1.66, 0.02, r=0.004)
            # stencils (as on the real locos)
            xt = s * (HW + 0.0016)
            for yl in (6.35, -5.75):
                side_text(self.ext, "LIFT", 0.05, "AB_White", xt, yl, 1.33, s)
                pts = [(yl - 0.03, 1.39), (yl + 0.03, 1.39), (yl, 1.45)]
                self.dec.decal("AB_White", pts if s > 0 else pts[::-1], plane_x(s * (HW + 0.0016)), 0.0)
            side_text(self.ext, "D OUT    BC 1    D IN", 0.035, "AB_White", xt, 5.05, 1.31, s)
            side_text(self.ext, "D OUT    BC 2    D IN", 0.035, "AB_White", xt, -4.0, 1.31, s)
            # piping and cable runs along the sole bar, with clamps
            for zz, rr, m in ((1.1, 0.019, "AB_SteelDark"), (1.04, 0.013, "AB_Black"), (0.99, 0.016, "AB_SteelDark")):
                mb.tube(m, [(s * 1.52, -8.2, zz), (s * 1.52, 8.15, zz)], rr, seg=6)
            for k in range(13):
                yk = -7.8 + k * 1.3
                mb.rbox("AB_Under", sorted((s * 1.49, s * 1.555)), (yk - 0.025, yk + 0.025), (0.96, 1.13), r=0.004, seg=1)
            # weathering: splash band along the bottom, run-down streaks from the gutter,
            # heavier streaks under the grilles
            xw = s * (HW + 0.0052)
            y = -8.2
            while y < 7.5:
                y2 = min(y + 2.3, 7.6)
                wq.quad("AB_DirtBand", [(xw, y, ZBODY), (xw, y2, ZBODY), (xw, y2, ZBODY + 0.75), (xw, y, ZBODY + 0.75)])
                y = y2
            for _ in range(22):
                yc = rnd.uniform(-8.0, 7.3)
                w = rnd.uniform(0.1, 0.34)
                L = rnd.uniform(0.5, 1.9)
                zt = TOPBAND - 0.02
                wq.quad("AB_DirtStreak", [(xw, yc - w / 2, zt - L), (xw, yc + w / 2, zt - L), (xw, yc + w / 2, zt), (xw, yc - w / 2, zt)])
            for yc, w in grilles:
                for i in range(4):
                    ys = yc - w / 2 + w * (i + 0.5) / 4 + rnd.uniform(-0.04, 0.04)
                    ww = rnd.uniform(0.12, 0.22)
                    L = rnd.uniform(0.7, 1.3)
                    xg = s * (HW + 0.0056)
                    wq.quad("AB_DirtStreak", [(xg, ys - ww / 2, 2.56 - L), (xg, ys + ww / 2, 2.56 - L), (xg, ys + ww / 2, 2.56), (xg, ys - ww / 2, 2.56)])
        # nose apron: seam, bolts, push-pull jumper sockets, tow hooks, grime
        yp = 9.1
        for s in (1, -1):
            mb.box("AB_Black", sorted((s * 0.57, s * 1.0)), (yp - 0.001, yp + 0.0015), (0.898, 0.902))
            for zz in (0.56, 1.24):
                for k in range(4):
                    xb = s * (0.63 + k * 0.115)
                    mb.cyl("AB_LocoPanel", (xb, yp - 0.001, zz), (xb, yp + 0.008, zz), 0.012, seg=6)
            xj = s * 0.86
            mb.cyl("AB_BlackGloss", (xj, yp - 0.01, 0.76), (xj, yp + 0.075, 0.76), 0.062, seg=16)
            mb.cyl("AB_Yellow" if s > 0 else "AB_Red", (xj, yp + 0.075, 0.76), (xj, yp + 0.09, 0.76), 0.05, seg=16)
            mb.rbox("AB_SteelDark", (xj - 0.05, xj + 0.05), (yp, yp + 0.03), (0.83, 0.86), r=0.005, seg=1)
            mb.rbox("AB_SteelDark", sorted((s * 0.62, s * 0.7)), (yp - 0.01, yp + 0.09), (0.58, 0.64), r=0.012, seg=2)
            mb.cyl("AB_Black", (s * 0.66, yp + 0.06, 0.585), (s * 0.66, yp + 0.06, 0.635), 0.018, seg=8)
            wq.quad("AB_DirtBand", [(s * 0.56, yp + 0.004, 0.48), (s * 1.0, yp + 0.004, 0.48), (s * 1.0, yp + 0.004, 1.3), (s * 0.56, yp + 0.004, 1.3)])
        # roof: cable ducts along both edges, resistor boxes with louvres, cab air-conditioner
        top = ROOF
        for s in (1, -1):
            mb.rbox("AB_RoofDark", sorted((s * 1.19, s * 1.26)), (-6.0, 6.2), (top - 0.01, top + 0.055), r=0.01, seg=1)
            for k in range(9):
                yk = -5.6 + k * 1.4
                mb.rbox("AB_Under", sorted((s * 1.18, s * 1.27)), (yk - 0.03, yk + 0.03), (top, top + 0.062), r=0.004, seg=1)
        for y0, y1 in ((4.75, 5.85), (-5.95, -5.25)):
            mb.rbox("AB_RoofDark", (-0.85, 0.85), (y0, y1), (top + 0.03, top + 0.24), r=0.025, seg=2)
            nsl = int((y1 - y0 - 0.1) / 0.085)
            for k in range(nsl):
                yk = y0 + 0.06 + k * 0.085
                for xr in ((-0.78, -0.08), (0.08, 0.78)):
                    mb.rbox("AB_Under", xr, (yk, yk + 0.045), (top + 0.24, top + 0.252), r=0.003, seg=1)
        mb.rbox("AB_LocoMid", (-0.6, 0.6), (7.6, 8.1), (top + 0.12, top + 0.22), r=0.03, seg=2)
        for k in range(7):
            xk = -0.5 + k * 0.155
            mb.rbox("AB_Under", (xk, xk + 0.09), (8.1, 8.106), (top + 0.14, top + 0.2), r=0.003, seg=1)
        for xk, yk in ((-0.9, -1.0), (0.3, 3.0), (-0.3, -3.2)):
            mb.tube("AB_Black", [(xk, yk, top + 0.04), (xk + 0.25, yk + 0.5, top + 0.06), (xk + 0.1, yk + 1.1, top + 0.04)], 0.018, seg=6)

    # ------------------------------------------------------------ cabs
    def cross_wall(self, y, openings=(), m="AB_CabWall", t=0.05):
        xa = -INNER_HW
        for ox0, ox1, otop in sorted(openings):
            poly = clip_rect(INNER, xa, ox0, ZFL, 99)
            if poly:
                self.inn.prism_xz(m, poly, y - t / 2, y + t / 2)
                self.col.box("AB_Black", (xa, ox0), (y - t / 2, y + t / 2), (ZFL, 3.7))
            lint = clip_rect(INNER, ox0, ox1, otop, 99)
            if lint:
                self.inn.prism_xz(m, lint, y - t / 2, y + t / 2)
            xa = ox1
        poly = clip_rect(INNER, xa, INNER_HW, ZFL, 99)
        if poly:
            self.inn.prism_xz(m, poly, y - t / 2, y + t / 2)
            self.col.box("AB_Black", (xa, INNER_HW), (y - t / 2, y + t / 2), (ZFL, 3.7))

    def cab(self, f, y_back, y_desk0, y_desk1, desk_hw, desk_front_z):
        mb = self.inn

        def Y(u):
            return y_desk0 + f * u
        D = abs(y_desk1 - y_desk0)
        prof = [(Y(0), ZFL), (Y(D), ZFL), (Y(D), desk_front_z), (Y(0.38), desk_front_z + 0.12),
                (Y(0.08), ZFL + 0.86), (Y(0), ZFL + 0.8)]
        if f < 0:
            prof.reverse()
        mb.prism_yz("AB_Console", prof, -desk_hw, desk_hw)
        self.col.box("AB_Black", (-desk_hw, desk_hw), sorted((Y(0), Y(D))), (ZFL, ZFL + 0.9))
        ang = math.radians(-35 * f)
        for xc, w, mat in ((-0.82, 0.42, "AB_Screen"), (-0.34, 0.42, "AB_ScreenB"), (0.62, 0.4, "AB_Screen")):
            mtx = Matrix.Translation((xc, Y(0.3), ZFL + 1.02)) @ Matrix.Rotation(ang, 4, 'X')
            mb.rbox("AB_Black", (-w / 2 - 0.025, w / 2 + 0.025), (-0.03, 0.03), (-0.17, 0.17), r=0.01, mtx=mtx)
            mb.box(mat, (-w / 2, w / 2), (-f * 0.031, -f * 0.034), (-0.14, 0.14), mtx=mtx)
            # screen content (emissive marks just proud of the panel)
            yl = (-f * 0.0342, -f * 0.0356)
            mb.box("AB_ScreenLine", (-w / 2 + 0.015, w / 2 - 0.015), yl, (0.118, 0.122), mtx=mtx)
            if mat == "AB_ScreenB":            # fault / status text rows
                for r in range(7):
                    ln = w * (0.3 + 0.055 * ((r * 7) % 10))
                    mb.box("AB_ScreenAmber" if r in (2, 5) else "AB_ScreenGreen", (-w / 2 + 0.03, -w / 2 + 0.03 + ln), yl,
                           (0.085 - r * 0.031, 0.097 - r * 0.031), mtx=mtx)
            elif xc < 0:                       # speedometer dial with needle and a bar gauge
                for k in range(13):
                    a = math.radians(215 - k * 20.8)
                    cx, cz = -0.075 + 0.085 * math.cos(a), -0.02 + 0.085 * math.sin(a)
                    d = 0.007 if k % 3 == 0 else 0.004
                    mb.box("AB_ScreenLine", (cx - d, cx + d), yl, (cz - d, cz + d), mtx=mtx)
                for k in range(1, 8):
                    a = math.radians(120)
                    cx, cz = -0.075 + 0.0095 * k * math.cos(a), -0.02 + 0.0095 * k * math.sin(a)
                    mb.box("AB_ScreenAmber", (cx - 0.004, cx + 0.004), yl, (cz - 0.004, cz + 0.004), mtx=mtx)
                for k in range(5):
                    mb.box("AB_ScreenGreen" if k < 3 else "AB_ScreenAmber", (0.07, 0.17), yl, (-0.1 + k * 0.038, -0.076 + k * 0.038), mtx=mtx)
            else:                              # brake pressures as vertical bars
                for k in range(6):
                    hgt = 0.06 + 0.035 * ((k * 5) % 4)
                    mb.box("AB_ScreenAmber" if k == 3 else "AB_ScreenLine", (-0.16 + k * 0.055, -0.125 + k * 0.055), yl, (-0.11, -0.11 + hgt), mtx=mtx)
        # instrument binnacle with two air-pressure gauges
        mb.rbox("AB_Console", (0.0, 0.36), sorted((Y(0.16), Y(0.36))), (ZFL + 0.84, ZFL + 1.1), r=0.02)
        for xg in (0.09, 0.27):
            yg = Y(0.16)
            mb.cyl("AB_Black", (xg, yg, ZFL + 0.99), (xg, yg - f * 0.012, ZFL + 0.99), 0.068, seg=24)
            mb.cyl("AB_White", (xg, yg - f * 0.012, ZFL + 0.99), (xg, yg - f * 0.014, ZFL + 0.99), 0.058, seg=24)
            mb.tube("AB_Red", [(xg, yg - f * 0.016, ZFL + 0.99), (xg + 0.03, yg - f * 0.016, ZFL + 1.03)], 0.003, seg=4)
            mb.tube("AB_Black", [(xg, yg - f * 0.016, ZFL + 0.99), (xg - 0.035, yg - f * 0.016, ZFL + 1.015)], 0.003, seg=4)
            mb.cyl("AB_Black", (xg, yg - f * 0.014, ZFL + 0.99), (xg, yg - f * 0.019, ZFL + 0.99), 0.008, seg=8)
        # footrest, handset, emergency stop, light desk inlay and a rubber floor mat
        mb.tube("AB_Steel", [(-0.95, Y(-0.1), ZFL + 0.16), (0.95, Y(-0.1), ZFL + 0.16)], 0.016, seg=8)
        mb.rbox("AB_Black", (0.88, 0.95), sorted((Y(0.0), Y(0.2))), (ZFL + 0.84, ZFL + 0.885), r=0.012)
        mb.tube("AB_Black", [(0.915, Y(0.0), ZFL + 0.85), (0.93, Y(-0.06), ZFL + 0.7), (0.9, Y(-0.02), ZFL + 0.55)], 0.006, seg=5)
        mb.cyl("AB_Yellow", (0.62, Y(0.08), ZFL + 0.84), (0.62, Y(0.08), ZFL + 0.86), 0.045, seg=14)
        mb.cyl("AB_Red", (0.62, Y(0.08), ZFL + 0.86), (0.62, Y(0.08), ZFL + 0.895), 0.03, seg=14)
        mb.box("AB_ConsoleLight", (0.42, 0.84), sorted((Y(-0.01), Y(0.2))), (ZFL + 0.8, ZFL + 0.842))
        mb.box("AB_FloorAisle", (-1.2, 1.2), sorted((Y(-1.05), Y(-0.02))), (ZFL, ZFL + 0.004))
        # cab fan on a bracket (standard on Indian locos)
        xf, yfan, zf = 1.02, Y(-0.25), ROOF - T - 0.3
        mb.tube("AB_SteelDark", [(xf, yfan, ROOF - T - 0.02), (xf, yfan, zf + 0.02), (xf, yfan - f * 0.06, zf)], 0.012, seg=6)
        mb.cyl("AB_SteelDark", (xf, yfan - f * 0.03, zf), (xf, yfan - f * 0.12, zf), 0.04, seg=12)
        for yy in (-f * 0.1, -f * 0.16):
            mb.lathe("AB_Steel", (xf, yfan + yy, zf), (0, 1, 0), [(-0.003, 0.13), (0.003, 0.13), (0.003, 0.136), (-0.003, 0.136)], seg=24)
        for k in range(3):
            a = math.radians(120 * k)
            mb.tube("AB_WallGrey", [(xf, yfan - f * 0.13, zf), (xf + 0.11 * math.cos(a), yfan - f * 0.13, zf + 0.11 * math.sin(a))], 0.02, seg=4)
        mb.rbox("AB_Console", (-1.12, -0.05), sorted((Y(-0.02), Y(0.22))), (ZFL + 0.72, ZFL + 0.84), r=0.02)
        mb.cyl("AB_SteelDark", (-0.3, Y(0.1), ZFL + 0.84), (-0.3, Y(0.1), ZFL + 0.98), 0.02, seg=8)
        mb.sphere("AB_Red", (-0.3, Y(0.1), ZFL + 1.0), 0.035, seg=12, rings=6)
        for x in (-0.95, -1.06):
            mb.cyl("AB_SteelDark", (x, Y(0.08), ZFL + 0.84), (x, Y(0.02), ZFL + 0.98), 0.015, seg=8)
            mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((Y(0.0), Y(0.05))), (ZFL + 0.97, ZFL + 1.02), r=0.008)
        for row in range(2):
            for i in range(9):
                x = -0.75 + i * 0.06
                mb.rbox(("AB_LED", "AB_ScreenB", "AB_LEDRed")[(i + row) % 3], (x, x + 0.035), sorted((Y(0.04 + row * 0.07), Y(0.08 + row * 0.07))), (ZFL + 0.84, ZFL + 0.855), r=0.004)
        for x in (-0.62, 0.7):
            yc = Y(-0.55)
            mb.cyl("AB_SteelDark", (x, yc, ZFL), (x, yc, ZFL + 0.38), 0.04, seg=12)
            mb.cyl("AB_SteelDark", (x, yc, ZFL + 0.02), (x, yc, ZFL + 0.05), 0.22, seg=16)
            mb.rbox("AB_CabSeat", (x - 0.25, x + 0.25), (yc - 0.24, yc + 0.24), (ZFL + 0.38, ZFL + 0.5), r=0.04, seg=3)
            yb = Y(-0.8)
            mb.rbox("AB_CabSeat", (x - 0.24, x + 0.24), sorted((yb, yb - f * 0.1)), (ZFL + 0.5, ZFL + 1.18), r=0.04, seg=3)
            mb.rbox("AB_CabSeat", (x - 0.13, x + 0.13), sorted((yb, yb - f * 0.09)), (ZFL + 1.2, ZFL + 1.38), r=0.03, seg=3)
            for s in (-1, 1):
                mb.rbox("AB_CabSeat", (x + s * 0.27 - 0.03, x + s * 0.27 + 0.03), sorted((yc - 0.2, yc + 0.18)), (ZFL + 0.68, ZFL + 0.73), r=0.015)
            self.col.box("AB_Black", (x - 0.25, x + 0.25), (yc - 0.25, yc + 0.25), (ZFL, ZFL + 0.5))
        self.cross_wall(y_back, [(-0.36, 0.36, ZFL + 1.95)])
        self.extra.append(self.inner_door(f"{self.name}_Door_Cab{'F' if f > 0 else 'R'}_Inner", y_back))
        mb.rbox("AB_Lamp", (-0.35, 0.35), sorted((Y(-1.0), Y(-0.5))), (ROOF - T - 0.05, ROOF - T - 0.02), r=0.01)
        mb.cyl("AB_Red", (1.2, y_back + f * 0.15, ZFL), (1.2, y_back + f * 0.15, ZFL + 0.5), 0.075, seg=14)
        mb.sphere("AB_Red", (1.2, y_back + f * 0.15, ZFL + 0.5), 0.075, seg=14, rings=6)
        mb.rbox("AB_WallGrey", (-1.45, -1.05), sorted((y_back + f * 0.05, y_back + f * 0.5)), (ZFL, ZFL + 1.7), r=0.02)
        self.col.box("AB_Black", (-1.45, -1.05), sorted((y_back + f * 0.05, y_back + f * 0.5)), (ZFL, ZFL + 1.7))

    def inner_door(self, name, y):
        mb = MB(name)
        mb.rbox("AB_WallGrey", (-0.355, 0.355), (y - 0.018, y + 0.018), (ZFL + 0.01, ZFL + 1.94), r=0.006)
        mb.box("AB_GlassTint", (-0.15, 0.15), (y - 0.02, y + 0.02), (ZFL + 1.3, ZFL + 1.72))
        for s in (1, -1):
            mb.rbox("AB_Steel", (0.22, 0.3), (y + s * 0.02, y + s * 0.05), (ZFL + 0.95, ZFL + 0.98), r=0.006)
        o = mb.finish(self.c, smooth_angle=35)
        set_origin(o, (-0.355, y, ZFL))
        return o

    def machine_room(self):
        mb = self.inn
        for a, b in ((-5.9, -3.6), (-3.3, -0.4), (-0.1, 2.7), (3.0, 6.1)):
            mb.rbox("AB_WallGrey", (-0.8, 0.8), (a, b), (ZFL, ZFL + 1.85), r=0.02)
            self.col.box("AB_Black", (-0.8, 0.8), (a, b), (ZFL, ZFL + 1.85))
            for s in (1, -1):
                for k in range(int((b - a) / 0.72)):
                    y = a + 0.08 + k * 0.72
                    mb.rbox("AB_WallGrey", (s * 0.8, s * 0.812), (y, y + 0.62), (ZFL + 0.08, ZFL + 1.75), r=0.004)
                    mb.rbox("AB_Steel", (s * 0.812, s * 0.83), (y + 0.52, y + 0.56), (ZFL + 0.85, ZFL + 1.1), r=0.006)
                    for j in range(6):
                        z = ZFL + 1.25 + j * 0.07
                        mb.box("AB_Under", (s * 0.812, s * 0.816), (y + 0.08, y + 0.4), (z, z + 0.03))
            mb.rbox("AB_Yellow", (-0.82, 0.82), (a - 0.01, b + 0.01), (ZFL + 1.85, ZFL + 1.88), r=0.005)
        for x in (-1.15, 1.15):
            mb.rbox("AB_Lamp", (x - 0.05, x + 0.05), (-5.7, 6.1), (ROOF - 0.32, ROOF - 0.29), r=0.01)
        for s in (1, -1):
            mb.rbox("AB_SteelDark", (s * 0.82, s * (INNER_HW - 0.01)), (RCAB_BACK, CAB_BACK), (ZFL, ZFL + 0.012), r=0.003)

    def collision(self):
        c = self.col
        c.box("AB_Black", (-HW, HW), (-HEADSTOCK, 8.6), (ZFL - 0.1, ZFL))
        c.box("AB_Black", (-HW, HW), (-HEADSTOCK, 8.6), (3.75, ROOF))
        c.box("AB_Black", (-1.45, 1.45), (-HEADSTOCK, 9.1), (0.3, ZFL - 0.1))
        spans = sorted({(y0, y1) for s, y0, y1 in self.doors})
        for s in (1, -1):
            ya = -HEADSTOCK
            for a, b in spans:
                c.box("AB_Black", (s * (HW - T), s * HW), (ya, a), (ZFL, 3.75))
                ya = b
            c.box("AB_Black", (s * (HW - T), s * HW), (ya, 8.6), (ZFL, 3.75))
        c.box("AB_Black", (-1.45, 1.45), (-HEADSTOCK, -HEADSTOCK + T), (ZFL, 3.75))
        c.prism_yz("AB_Black", [(8.85, ZFL), (9.2, ZFL), (9.2, 2.75), (8.6, 3.75), (8.85, 3.75)], -1.45, 1.45)

    def make_door(self, s, y0, y1):
        side = "L" if s < 0 else "R"
        end = "F" if y0 > 0 else "R"
        mb = MB(f"{self.name}_Door_{side}_{end}")
        P = plane_x(0)
        xo, xi = s * (HW - 0.012), s * (HW - T + 0.004)
        h = DOOR_TOP - ZFL - 0.03
        outer = rrect(y1 - y0 - 0.012, h, 0.055, 6, (y0 + y1) / 2, ZFL + 0.025 + h / 2)
        win = rrect(y1 - y0 - 0.2, 0.78, 0.06, 6, (y0 + y1) / 2, 2.98)
        mb.frame("AB_Orange", outer, _resample(win, len(outer)), P, xi, xo)
        mb.face("AB_GlassCab", [(s * (HW - T / 2), y, z) for y, z in win])
        mb.frame("AB_Rubber", win, rrect(y1 - y0 - 0.23, 0.75, 0.045, 6, (y0 + y1) / 2, 2.98), P, xo, xo + s * 0.006, back=False)
        hy = y0 + 0.1 if y0 > 0 else y1 - 0.1
        mb.rbox("AB_Steel", sorted((xo, xo + s * 0.04)), (hy - 0.02, hy + 0.02), (2.25, 2.55), r=0.01)
        mb.rbox("AB_Steel", sorted((xi, xi - s * 0.05)), (hy - 0.02, hy + 0.02), (2.3, 2.5), r=0.01)
        mb.rbox("AB_SteelDark", sorted((xo, xo + s * 0.01)), ((y0 + y1) / 2 - 0.05, (y0 + y1) / 2 + 0.05), (2.15, 2.2), r=0.005)
        hy0 = (y1 - 0.06) if y0 > 0 else (y0 + 0.015)
        for zh in (1.95, 2.7, 3.4):
            mb.rbox("AB_SteelDark", sorted((xo, xo + s * 0.016)), (hy0, hy0 + 0.045), (zh, zh + 0.13), r=0.005, seg=1)
        mb.rbox("AB_SteelDark", sorted((xo, xo + s * 0.004)), (y0 + 0.05, y1 - 0.05), (ZFL + 0.06, ZFL + 0.3), r=0.003, seg=1)
        o = mb.finish(self.c, smooth_angle=35)
        hinge_y = y1 if y0 > 0 else y0
        set_origin(o, (xi, hinge_y, ZFL))
        return o

    def pantograph(self, name, yp, dirn):
        base = MB(name + "_Base")
        zb = ROOF + 0.17
        base.rbox("AB_SteelDark", (-0.6, 0.6), (yp - 0.5, yp + 0.5), (zb, zb + 0.05), r=0.015)
        base.rbox("AB_SteelDark", (-0.08, 0.08), (yp - 0.5, yp + 0.5), (zb + 0.02, zb + 0.07), r=0.01)
        base.rbox("AB_Black", (-0.22, 0.22), sorted((yp - dirn * 0.5, yp - dirn * 0.28)), (zb + 0.05, zb + 0.18), r=0.03)
        base.cyl("AB_SteelDark", (0, yp - dirn * 0.25, zb + 0.12), (0, yp + dirn * 0.38, zb + 0.12), 0.035, seg=10)
        base.cyl("AB_Black", (0.3, yp - dirn * 0.4, zb + 0.06), (0.3, yp - dirn * 0.4, zb + 0.15), 0.05, seg=12)
        bo = base.finish(self.c, smooth_angle=35)
        set_origin(bo, (0, yp, zb))
        hinge = Vector((0, yp - dirn * 0.38, zb + 0.13))
        knee = Vector((0, yp + dirn * 1.15, zb + 0.55))
        head = Vector((0, yp - dirn * 0.05, 5.5))
        low = MB(name + "_LowerArm")
        low.cyl("AB_Steel", hinge, knee, 0.042, seg=12)
        low.cyl("AB_SteelDark", hinge + Vector((0.07, 0, 0.1)), knee + Vector((0.07, -dirn * 0.1, 0.0)), 0.013, seg=8)
        low.cyl("AB_SteelDark", (-0.12, hinge.y, hinge.z), (0.12, hinge.y, hinge.z), 0.05, seg=12)
        lo = low.finish(self.c, smooth_angle=35)
        set_origin(lo, hinge)
        up = MB(name + "_UpperArm")
        for x in (-0.32, 0.32):
            up.cyl("AB_Steel", knee, head + Vector((x, 0, -0.06)), 0.02, seg=8)
        up.cyl("AB_SteelDark", knee + Vector((0, 0, 0.05)), head + Vector((0, 0, -0.06)), 0.01, seg=6)
        up.cyl("AB_SteelDark", (-0.06, knee.y, knee.z), (0.06, knee.y, knee.z), 0.045, seg=12)
        uo = up.finish(self.c, smooth_angle=35)
        set_origin(uo, knee)
        hd = MB(name + "_Head")
        for d in (-0.15, 0.15):
            hd.rbox("AB_Steel", (-0.62, 0.62), (head.y + d - 0.03, head.y + d + 0.03), (head.z - 0.03, head.z + 0.02), r=0.008)
            hd.rbox("AB_Black", (-0.55, 0.55), (head.y + d - 0.018, head.y + d + 0.018), (head.z + 0.02, head.z + 0.045), r=0.006)
            for s in (1, -1):
                hd.tube("AB_Steel", [(s * 0.62, head.y + d, head.z - 0.005), (s * 0.78, head.y + d, head.z - 0.06), (s * 0.88, head.y + d, head.z - 0.2)], 0.015, seg=6)
        hd.rbox("AB_SteelDark", (-0.36, 0.36), (head.y - 0.18, head.y + 0.18), (head.z - 0.08, head.z - 0.05), r=0.01)
        for x in (-0.3, 0.3):
            hd.cyl("AB_Spring", (x, head.y, head.z - 0.08), (x, head.y, head.z - 0.03), 0.025, seg=8)
        ho = hd.finish(self.c, smooth_angle=35)
        set_origin(ho, head)
        set_parent(bo, self.root)
        set_parent(lo, bo)
        set_parent(uo, lo)
        set_parent(ho, uo)

    def build(self):
        shell = self.build_shell()
        self.cab(1, CAB_BACK, 8.3, 9.05, 1.15, 2.66)
        self.cab(-1, RCAB_BACK, -7.78, -8.36, 1.36, 2.5)
        self.inn.prism_xy("AB_Floor", [(-INNER_HW, -HEADSTOCK + T), (INNER_HW, -HEADSTOCK + T), (INNER_HW, 8.1),
                                       (1.25, 8.95), (-1.25, 8.95), (-INNER_HW, 8.1)], ZFL - 0.08, ZFL)
        self.machine_room()
        self.cab_front()
        self.undergear()
        self.sides_and_roof()
        self.decals()
        self.surface_detail()
        self.collision()
        objs = [shell, self.ext.finish(self.c, smooth_angle=35), self.dec.finish(self.c, recalc=False),
                self.inn.finish(self.c, smooth_angle=35), self.glass.finish(self.c, recalc=False)]
        col = self.col.finish(self.c)
        col.display_type = 'WIRE'
        col.hide_render = True
        for s, y0, y1 in self.doors:
            objs.append(self.make_door(s, y0, y1))
        objs += self.extra
        for o in objs:
            box_uv(o, 0.5)
        objs.append(self.weather.finish(self.c))      # keeps its own 0..1 UVs
        objs.append(col)
        for o in objs:
            set_parent(o, self.root)
        self.pantograph(self.name + "_PantoF", 3.5, 1)
        self.pantograph(self.name + "_PantoR", -4.0, -1)
        for yb in (BOGIE_Y, -BOGIE_Y):
            bogies.loco_bogie(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, parent=self.root)
        return self.root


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


def build_loco(parent_coll):
    return Loco(parent_coll).build()
