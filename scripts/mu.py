"""Driving cars of Indian Railways multiple units: suburban EMU, MEMU and DEMU.

One cab-ended car per type (the driving motor / power car). +Y is the cab end.
"""
import math
from mathutils import Vector
from ablib import (MB, UVQuads, coll, empty, set_parent, boolean_diff, assign_materials, smooth_by_angle,
                   side_text, front_text, rrect, plane_x, plane_y)
import stocklib as sl
import bogielib as bl
import interiors as ints
import bogies
import coach

MEMU_SRC = ["https://rcf.indianrailways.gov.in/uploads/ECORMEMU3PBFEB2302.PDF", "https://en.wikipedia.org/wiki/MEMU"]
SPECS = {
    "EMU": dict(
        name="EMU_DMC", L=20.726, LB=21.6, W=3.66, ZB=1.0, ZF=1.22, ZC=3.22, ROOF=3.83, bogie_c=14.63,
        front=[(1.0, 0.04), (1.3, 0.0), (2.0, 0.0), (3.0, 0.22), (3.22, 0.3), (3.6, 0.5), (3.83, 0.9)],
        doors=[5.2, -0.5, -6.2], door_w=1.5, open_doors=True, engine=None, panto=6.4,
        body="AB_PaintWhite", bands=[(1.3, 1.85, "AB_EmuPurple"), (2.98, 3.2, "AB_EmuPurple")], front_m="AB_PaintYellow", roof="AB_PaintGrey",
        text="AB_EmuPurple", label="MUMBAI SUBURBAN", dest="CHURCHGATE",
        docs=dict(title="Suburban EMU driving motor coach (25 kV AC, 12 ft wide body)",
                  official=["Broad gauge 1,676 mm", "Wheel diameter 915-952 mm class (modelled 915 mm)"],
                  estimated=["Body length 20,726 mm and width 3,660 mm (the long-standing figures for 12 ft wide suburban stock; "
                             "not confirmed against a published table; the IRFCA rolling-stock FAQ says only that BG EMU coaches are "
                             "'slightly shorter' than the 70 ft / 21.3 m main-line stock, and quotes 66 ft)", "Height 3,830 mm, floor 1,220 mm",
                             "Bogie centres 14,630 mm", "Door, window and equipment layout, cab shape (from photographs)"],
                  sources=["https://en.wikipedia.org/wiki/Mumbai_Suburban_Railway", "https://www.irfca.org/faq/faq-stock.html"],
                  notes="Livery: white with purple bands and a yellow cab front, after the current Mumbai suburban scheme. "
                        "Three open doorways per side with centre poles, transverse benches, stanchions and hanging grab handles. "
                        "ICF-type all-welded motor bogies (2,896 mm wheelbase).")),
    "MEMU": dict(
        name="MEMU_DMC", L=21.337, LB=22.297, W=3.245, ZB=1.02, ZF=1.25, ZC=3.25, ROOF=3.86, bogie_c=14.9,
        front=[(1.02, 0.05), (1.35, 0.0), (2.1, 0.0), (3.05, 0.3), (3.25, 0.4), (3.62, 0.62), (3.86, 1.05)],
        doors=[5.3, -6.4], door_w=1.3, open_doors=False, engine=None, panto=6.6,
        body="AB_MemuGrey", bands=[(1.02, 1.72, "AB_PaintBlue"), (3.08, 3.22, "AB_PaintBlue")], front_m="AB_PaintBlue", surround="AB_MuOrange", buffers=True, roof="AB_PaintGrey",
        text="AB_PaintWhite", label="MEMU", dest="MEMU",
        docs=dict(title="Three-phase MEMU driving motor coach (25 kV AC)",
                  official=["Length over body 21,337 mm", "Length over buffers 22,297 mm", "Width over body 3,245 mm", "Broad gauge 1,676 mm"],
                  estimated=["Height 3,860 mm, floor 1,250 mm", "Bogie centres 14,900 mm", "Door, window and equipment layout, cab shape (from photographs)"],
                  sources=MEMU_SRC,
                  notes="Livery after photographs of three-phase MEMU rakes: light grey with a blue lower band and cant-rail stripe, an orange surround to the windscreens, side buffers as on RCF-built units; MEMU schemes vary by builder "
                        "and zone. Two sliding doors per side, transverse seating. ICF-type all-welded motor bogies (2,896 mm wheelbase).")),
    "DEMU": dict(
        name="DEMU_DPC", L=21.337, LB=22.297, W=3.245, ZB=1.02, ZF=1.25, ZC=3.25, ROOF=3.86, bogie_c=14.9,
        front=[(1.02, 0.03), (1.4, 0.0), (2.2, 0.0), (3.1, 0.16), (3.25, 0.22), (3.65, 0.42), (3.86, 0.8)],
        doors=[1.6, -6.4], door_w=1.2, open_doors=False, engine=(3.0, 8.4), panto=None,
        body="AB_DemuBlue", bands=[(1.02, 1.32, "AB_LocoRed"), (1.32, 1.44, "AB_Cream"), (3.0, 3.22, "AB_LocoRed")], front_m="AB_PaintYellow", roof="AB_PaintGrey",
        text="AB_PaintWhite", label="DEMU", dest="DEMU",
        docs=dict(title="DEMU driving power car (diesel-electric multiple unit)",
                  official=["Broad gauge 1,676 mm"],
                  estimated=["Body 21,337 x 3,245 mm, taken from the published MEMU shell dimensions (no DEMU table was found)",
                             "Height 3,860 mm, floor 1,250 mm", "Bogie centres 14,900 mm", "Engine-room length, louvre, fan and door layout (from photographs)"],
                  sources=MEMU_SRC,
                  notes="Livery after South Central Railway DEMUs as photographed: dark blue with red bands at the cant rail and the bottom, a cream stripe and a yellow lower cab front; DEMU schemes vary widely. Engine room behind the cab with "
                        "louvred sides, roof radiator fans and exhaust; passenger saloon behind it.")),
}


def extra_shots(key, x):
    sp = SPECS[key]
    hl = sp["L"] / 2
    if sp["engine"]:
        a, b = sp["engine"]
        return {"engine_room": dict(loc=(x + 1.2, a + 0.2, sp["ZF"] + 1.75), target=(x - 0.1, b - 1.0, sp["ZF"] + 0.8), lens=12, inside=True)}
    return {"equipment": dict(loc=(x + 0.0, hl - 4.6, sp["ZF"] + 1.65), target=(x + 0.3, hl - 2.5, sp["ZF"] + 1.2), lens=14, inside=True)}


class MUCar:
    def __init__(self, sp, parent_coll):
        self.sp = sp
        n = self.name = "IR_" + sp["name"]
        self.c = coll(n, parent_coll)
        self.root = empty(n, (0, 0, 0), self.c)
        self.ext, self.dec, self.inn = MB(n + "_Exterior"), MB(n + "_Decals"), MB(n + "_Interior")
        self.glass, self.col, self.cut = MB(n + "_Glass"), MB(n + "_Collision-colonly"), MB(n + "_cutter")
        self.weather = UVQuads(n + "_Weathering")
        self.hl, self.hw, self.T = sp["L"] / 2, sp["W"] / 2, 0.045
        zs = sorted({z for z, _ in sp["front"]} | {z for a, b, _ in sp["bands"] for z in (a, b)} | {2.0})
        self.front = [(z, sl.sil_interp(sp["front"], z)) for z in zs]
        self.cab_back = self.hl - 1.75

    def fy(self, z):
        return self.hl - sl.sil_interp(self.front, z)

    def band_at(self, z):
        for a, b, m in self.sp["bands"]:
            if a <= z < b:
                return m
        return self.sp["body"]

    def build(self):
        sp, hl, hw, T = self.sp, self.hl, self.hw, self.T
        ext, inn, P = self.ext, self.inn, plane_x(0)
        zf, zc = sp["ZF"], sp["ZC"]
        ztop = max(z for z, _ in self.front)
        sil = [(-hl, z) for z, _ in self.front] + [(hl - sb, z) for z, sb in reversed(self.front)]
        shell = sl.loft_body(self.name + "_Shell", self.c, sil, sp["W"], zc, corner_r=0.3, end_depth=1.2, t=T, round_ends=(True, False))
        # cab front: two windshields, destination display, lamps
        for xc in (-0.72, 0.72):
            r = rrect(1.15, 0.85, 0.07, 5, xc, 2.62)
            self.cut.prism("AB_Black", r, plane_y(0), hl - 1.3, hl + 0.3)
            self.glass.face("AB_GlassCab", [(x, self.fy(z) - 0.02, z) for x, z in r])
            Pr = lambda u, v, d=0.0: Vector((u, self.fy(v) + d, v))
            ext.frame("AB_Rubber", rrect(1.24, 0.94, 0.1, 5, xc, 2.62), r, Pr, -0.002, 0.014)
            ext.tube("AB_Black", [(xc - 0.3, self.fy(2.24) + 0.03, 2.24), (xc + 0.1, self.fy(2.95) + 0.03, 2.95)], 0.009, seg=6)
        if sp.get("surround"):
            Pr = lambda u, v, d=0.0: Vector((u, self.fy(v) + d, v))
            ext.frame(sp["surround"], rrect(3.0, 1.32, 0.22, 6, 0, 2.62), rrect(2.7, 0.99, 0.12, 6, 0, 2.62), Pr, -0.002, 0.008)
        ydp = self.fy(3.38)
        ext.rbox("AB_Black", (-0.75, 0.75), (ydp - 0.03, ydp + 0.02), (3.26, 3.5), r=0.02)
        front_text(ext, sp["dest"], 0.13, "AB_LED", 0.0, ydp + 0.022, 3.38, facing=1)
        for s in (1, -1):
            ym = self.fy(1.75)
            ext.rbox("AB_BlackGloss", (s * 1.1 - 0.17, s * 1.1 + 0.17), (ym - 0.03, ym + 0.03), (1.66, 1.84), r=0.03)
            ext.cyl("AB_Headlamp", (s * 1.1 - 0.07, ym + 0.03, 1.75), (s * 1.1 - 0.07, ym + 0.036, 1.75), 0.06, seg=14)
            ext.cyl("AB_RedLamp", (s * 1.1 + 0.08, ym + 0.03, 1.75), (s * 1.1 + 0.08, ym + 0.036, 1.75), 0.045, seg=14)
        yh = self.fy(3.62)
        ext.rbox("AB_BlackGloss", (-0.24, 0.24), (yh - 0.2, yh + 0.04), (3.56, 3.74), r=0.04, seg=2)
        for x in (-0.1, 0.1):
            ext.cyl("AB_Headlamp", (x, yh + 0.04, 3.65), (x, yh + 0.046, 3.65), 0.055, seg=14)
        front_text(ext, "भारतीय रेल", 0.14, sp["text"] if sp["front_m"] != "AB_PaintYellow" else "AB_PaintNavy", 0.0, self.fy(1.45) + 0.004, 1.45, facing=1)
        # cab side window and door
        for s in (1, -1):
            r = rrect(0.6, 0.75, 0.06, 4, hl - 0.75, 2.6)
            self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
            self.glass.face("AB_GlassCab", [(s * (hw - T / 2), y, z) for y, z in r])
            ext.frame("AB_Alu", rrect(0.68, 0.83, 0.09, 4, hl - 0.75, 2.6), r, P, s * hw, s * (hw + 0.012))
            ya, yb = hl - 1.7, hl - 1.15
            ext.frame(sp["body"], rrect(yb - ya, 2.0, 0.04, 3, (ya + yb) / 2, zf + 1.02), rrect(yb - ya - 0.06, 1.94, 0.03, 3, (ya + yb) / 2, zf + 1.02), P, s * hw, s * (hw + 0.01))
            for yy in (ya - 0.07, yb + 0.07):
                ext.tube("AB_Steel", [(s * hw, yy, zf + 0.2), (s * (hw + 0.06), yy, zf + 0.26), (s * (hw + 0.06), yy, zf + 1.7), (s * hw, yy, zf + 1.76)], 0.014, seg=8)
        # passenger doors and windows
        dw = sp["door_w"]
        eng = sp["engine"]
        spans = sorted((y - dw / 2, y + dw / 2) for y in sp["doors"])
        for s in (1, -1):
            for a, b in spans:
                self.cut.prism("AB_Black", rrect(b - a, 1.98, 0.04, 4, (a + b) / 2, zf + 1.0), P, s * (hw - T - 0.1), s * (hw + 0.1))
                ext.rbox("AB_Yellow", sorted((s * (hw - 0.02), s * (hw + 0.03))), (a, b), (zf - 0.04, zf + 0.005), r=0.004, seg=1)
                ext.rbox("AB_SteelDark", sorted((s * hw, s * (hw + 0.05))), (a - 0.05, b + 0.05), (zf + 2.0, zf + 2.06), r=0.006, seg=1)
                if sp["open_doors"]:
                    inn.cyl("AB_Steel", (s * (hw - 0.12), (a + b) / 2, zf), (s * (hw - 0.12), (a + b) / 2, zf + 2.0), 0.02, seg=10)
                else:
                    for k, (p, q) in enumerate(((a, (a + b) / 2), ((a + b) / 2, b))):
                        ext.rbox(sp["bands"][-1][2], sorted((s * (hw - 0.03), s * (hw - 0.005))), (p + 0.01, q - 0.01), (zf + 0.02, zf + 1.96), r=0.01, seg=1)
                        self.glass.face("AB_GlassTint", [(s * (hw - 0.004), p + 0.1, zf + 1.05), (s * (hw - 0.004), q - 0.1, zf + 1.05), (s * (hw - 0.004), q - 0.1, zf + 1.75), (s * (hw - 0.004), p + 0.1, zf + 1.75)])
            # windows between the doors (skipping the engine room, which gets louvres)
            edges = [-hl + 0.5] + [v for sp_ in spans for v in sp_] + [self.cab_back - 0.1]
            wins = []
            for a, b in zip(edges[0::2], edges[1::2]):
                if eng and a >= eng[0] - 1.0:
                    n = max(1, int((b - a) / 1.5))
                    for k in range(n):
                        yc = a + (b - a) * (k + 0.5) / n
                        sl.louvre(ext, s, hw, yc, (b - a) / n - 0.3, 2.45, 1.3, frame_m="AB_SteelDark")
                    continue
                n = int((b - a - 0.3) / 1.15)
                for k in range(n):
                    yc = (a + b) / 2 + (k - (n - 1) / 2) * 1.15
                    r = rrect(0.9, 0.78, 0.06, 4, yc, 2.36)
                    wins.append((yc - 0.5, yc + 0.5))
                    self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
                    ext.frame("AB_Alu", rrect(0.98, 0.86, 0.09, 4, yc, 2.36), r, P, s * hw, s * (hw + 0.01))
                    for j in range(1, 5):
                        z = 1.97 + 0.78 * j / 5
                        ext.cyl("AB_Steel", (s * (hw - 0.02), yc - 0.43, z), (s * (hw - 0.02), yc + 0.43, z), 0.007, seg=6, caps=False)
                    self.glass.face("AB_Glass", [(s * (hw - T + 0.008), yc - 0.42, 2.38), (s * (hw - T + 0.008), yc + 0.42, 2.38), (s * (hw - T + 0.008), yc + 0.42, 2.73), (s * (hw - T + 0.008), yc - 0.42, 2.73)])
            # livery bands as decals on the flat sides
            Pd = plane_x(s * (hw + 0.002))
            for z0, z1, m in sp["bands"]:
                ya = -hl + 0.02
                for a, b in spans + [(hl - 0.28, hl)]:
                    if a - ya > 0.05:
                        # a band that crosses the window line is laid in pieces around each window
                        cuts = [w for w in sorted(wins) if ya < w[0] and w[1] < a] if (z0 < 2.8 and z1 > 1.95) else []
                        pieces, yy = [], ya
                        for w0, w1 in cuts:
                            pieces.append((yy, w0, z0, z1))
                            pieces += [(w0, w1, z0, min(z1, 1.93)), (w0, w1, max(z0, 2.8), z1)]
                            yy = w1
                        pieces.append((yy, a - 0.02, z0, z1))
                        for p0, p1, q0, q1 in pieces:
                            if p1 - p0 > 0.01 and q1 - q0 > 0.01:
                                pts = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)]
                                self.dec.decal(m, pts if s > 0 else pts[::-1], Pd, 0.0)
                    ya = b + 0.02
            side_text(ext, sp["label"], 0.13, sp["text"], s * (hw + 0.0035), s * 2.6 if not eng else -s * 2.5 - 2.0, (sp["bands"][0][0] + sp["bands"][0][1]) / 2, s)
            sl.bolt_row(ext, s, hw, -hl + 0.3, hl - 0.6, sp["ZB"] + 0.05, m="AB_SteelDark")
            ext.rbox(sp["roof"], sorted((s * (hw - 0.002), s * (hw + 0.024))), (-hl, hl - 0.3), (zc - 0.02, zc + 0.012), r=0.006, seg=1)
            sl.weather_side(self.weather, s, hw, -hl + 0.05, hl - 0.35, sp["ZB"], zc - 0.03, seed=len(sp["name"]), n=12, band=0.5)
        # rear gangway opening
        self.cut.box("AB_Black", (-0.42, 0.42), (-hl - 0.2, -hl + 0.2), (zf + 0.02, zf + 1.95))
        boolean_diff(shell, self.cut.finish(self.c))

        def mat(c, n):
            yy = c.y - max(-hl + 0.6, min(hl - 0.6, c.y))
            d = Vector((c.x, yy * 2.0, c.z - 2.4))
            if abs(n.x) < 0.5 and abs(n.y) < 0.5 and abs(n.z) < 0.5:
                return "AB_Rubber"
            if n.dot(d) < 0:
                return "AB_Wall" if c.z < zc else "AB_Ceiling"
            if n.z < -0.9:
                return "AB_Under"
            if c.z > zc + 0.03 and n.z > 0.3:
                return sp["roof"]
            if c.y > hl - 0.75 and n.y > 0.25:
                return sp["front_m"] if c.z < 2.0 else self.band_at(c.z)
            if c.y > hl - 0.75:
                return self.band_at(c.z)
            return sp["body"]
        assign_materials(shell, mat)
        smooth_by_angle(shell, 32)
        self.interior(spans)
        self.under_roof()
        sl.finish_vehicle(self.root, self.c, shell, [self.ext, self.dec, self.inn, self.glass], self.weather, self.col)
        if sp["panto"]:
            sl.pantograph(self.name + "_Panto", self.c, self.root, sp["panto"] - 2.2, 1, ztop + 0.1)
        for yb in (sp["bogie_c"] / 2, -sp["bogie_c"] / 2):
            bl.icf_bogie(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, parent=self.root, motors=True)
        return self.root

    def interior(self, spans):
        sp, hl, hw, T = self.sp, self.hl, self.hw, self.T
        inn, col = self.inn, self.col
        zf, top = sp["ZF"], sp["ROOF"] - T - 0.03
        inn.box("AB_Floor", (-hw + T, hw - T), (-hl + T, hl - 0.2), (zf - 0.05, zf))
        sl.cab_fittings(inn, col, 1, hl - 0.25, self.cab_back, zf, hw, top)
        bl.cab_extras(inn, 1, hl - 0.25, self.cab_back, zf, hw, top, hw - 0.25)
        eng = sp["engine"]
        if eng:
            inn.box("AB_WallGrey", (-hw + T, hw - T), (eng[0] - 0.02, eng[0] + 0.02), (zf, top))
            ints.diesel_engine(inn, eng[0] + 0.4, eng[1] - 0.9, zf)
            ints.radiator_room(inn, eng[1] - 1.1, eng[1] - 0.05, zf, top, sp["W"] - 0.3)
            ints.control_board(inn, -(hw - T - 0.36), eng[0] + 0.3, eng[0] + 1.5, zf, 1)
            col.box("AB_Black", (-hw, hw), (eng[0] - 0.02, self.cab_back), (zf, top))
        y_hi = (eng[0] - 0.05) if eng else (self.cab_back - 0.05)
        if not eng:
            # high-tension / equipment compartment behind the cab: cubicles behind a mesh partition
            yh = self.cab_back - 1.25
            for sx in (1, -1):
                inn.rbox("AB_EquipGrey", sorted((sx * 0.5, sx * (hw - T - 0.02))), (yh + 0.08, self.cab_back - 0.05), (zf, zf + 1.9), r=0.02)
                inn.box("AB_Yellow", sorted((sx * 0.46, sx * 0.5)), (yh, yh + 0.04), (zf, zf + 1.95))
                for j in range(1, 14):
                    inn.tube("AB_Mesh", [(sx * 0.5, yh + 0.02, zf + j * 0.14), (sx * (hw - T - 0.02), yh + 0.02, zf + j * 0.14)], 0.004, seg=3, caps=False)
                for j in range(1, 10):
                    xx = sx * (0.5 + j * (hw - T - 0.52) / 10)
                    inn.tube("AB_Mesh", [(xx, yh + 0.02, zf + 0.04), (xx, yh + 0.02, zf + 1.92)], 0.004, seg=3, caps=False)
                ints.plate_y(inn, "25 kV  DANGER", sx * 0.95, yh - 0.004, zf + 1.6, -1, size=0.05, m="AB_Red", tm="AB_White")
            col.box("AB_Black", (0.5, hw), (yh, self.cab_back), (zf, zf + 1.95))
            col.box("AB_Black", (-hw, -0.5), (yh, self.cab_back), (zf, zf + 1.95))
            y_hi = yh - 0.05
        edges = [-hl + 0.35] + [v for a, b in spans if b < y_hi for v in (a, b)] + [y_hi]
        hx = hw - T
        for a, b in zip(edges[0::2], edges[1::2]):
            n = int((b - a - 0.2) / 1.5)
            for k in range(n):
                yc = (a + b) / 2 + (k - (n - 1) / 2) * 1.5
                for s in (1, -1):
                    for f in (1, -1):         # facing pairs of bench seats
                        y0 = yc + f * 0.12
                        inn.rbox("AB_Seat", sorted((s * (hx - 0.01), s * (hx - 1.32))), sorted((y0, y0 + f * 0.42)), (zf + 0.38, zf + 0.45), r=0.02, seg=2)
                        inn.rbox("AB_Seat", sorted((s * (hx - 0.01), s * (hx - 1.32))), sorted((y0 - f * 0.0, y0 - f * 0.06 + f * 0.06 - f * 0.05)), (zf + 0.45, zf + 0.95), r=0.015, seg=2)
                        inn.rbox("AB_SteelDark", sorted((s * (hx - 1.26), s * (hx - 1.32))), sorted((y0 + f * 0.05, y0 + f * 0.4)), (zf, zf + 0.38), r=0.006, seg=1)
                    inn.cyl("AB_Steel", (s * (hx - 1.34), yc, zf), (s * (hx - 1.34), yc, top - 0.25), 0.018, seg=10)
                    col.box("AB_Black", sorted((s * hx, s * (hx - 1.34))), (yc - 0.55, yc + 0.55), (zf, zf + 0.95))
        # stainless luggage racks along both sides, partitions beside the doorways, passenger display
        for a, b in zip(edges[0::2], edges[1::2]):
            for sx in (1, -1):
                ints.grab_rack(inn, sx, hx, a + 0.15, b - 0.15, zf + 1.85)
                for yy in (a + 0.03, b - 0.03):
                    if abs(yy - edges[0]) < 0.1 or abs(yy - edges[-1]) < 0.1:
                        continue
                    inn.tube("AB_Stainless", [(sx * hx, yy, zf + 1.1), (sx * (hx - 0.5), yy, zf + 1.1), (sx * (hx - 0.5), yy, zf)], 0.016, seg=6)
                    inn.box("AB_Stainless", sorted((sx * (hx - 0.48), sx * (hx - 0.02))), (yy - 0.006, yy + 0.006), (zf + 0.2, zf + 1.05))
        inn.rbox("AB_Black", (-0.4, 0.4), (y_hi - 0.06, y_hi - 0.02), (top - 0.42, top - 0.26), r=0.01)
        inn.box("AB_LED", (-0.37, 0.37), (y_hi - 0.062, y_hi - 0.06), (top - 0.4, top - 0.28))
        # ceiling: grab rails with hanging handles, fans, light strips
        for x in (-0.5, 0.5):
            inn.tube("AB_Steel", [(x, -hl + 0.5, top - 0.28), (x, y_hi - 0.2, top - 0.28)], 0.016, seg=8)
            y = -hl + 0.8
            while y < y_hi - 0.3:
                inn.tube("AB_Steel", [(x, y, top - 0.28), (x, y, top - 0.02)], 0.008, seg=5)
                inn.tube("AB_Black", [(x, y + 0.3, top - 0.29), (x, y + 0.3, top - 0.45)], 0.006, seg=4)
                inn.lathe("AB_WallGrey", (x, y + 0.3, top - 0.5), (1, 0, 0), [(-0.008, 0.045), (0.008, 0.045), (0.008, 0.06), (-0.008, 0.06)], seg=12)
                y += 0.75
        y = -hl + 1.5
        while y < y_hi - 0.5:
            coach.fan(inn, 0.0, y, top)
            y += 2.6
        for x in (-1.0, 1.0):
            inn.box("AB_Lamp", (x - 0.04, x + 0.04), (-hl + 0.4, y_hi - 0.2), (top - 0.008, top - 0.003))
        col.box("AB_Black", (-hw, hw), (-hl, hl), (zf - 0.12, zf))
        col.box("AB_Black", (-hw, hw), (-hl, hl), (sp["ZC"] + 0.1, sp["ROOF"]))
        for s in (1, -1):
            ya = -hl
            for a, b in spans:
                col.box("AB_Black", sorted((s * (hw - T), s * hw)), (ya, a), (zf, sp["ZC"] + 0.1))
                ya = b
            col.box("AB_Black", sorted((s * (hw - T), s * hw)), (ya, hl), (zf, sp["ZC"] + 0.1))

    def under_roof(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext = self.ext
        top = sp["ROOF"]
        zb = sp["ZB"]
        # headstocks, couplers, rail guard, rear gangway
        ext.rbox("AB_PaintBlack", (-1.45, 1.45), (hl - 0.3, hl + 0.02), (0.78, zb + 0.02), r=0.03)
        sl.cbc(ext, hl, 1, sp["LB"] / 2)
        if sp.get("buffers"):
            sl.side_buffers(ext, hl, 1, sp["LB"] / 2, z=1.105)
        sl.cowcatcher(ext, hl - 0.15, 1, hw=1.25, z0=0.2, z1=0.74, slats=8)
        sl.hoses(ext, hl, 1, xs=((0.45, "AB_Black"), (-0.45, "AB_Black")), z=0.92)
        ext.rbox("AB_Under", (-1.42, 1.42), (-hl - 0.02, -hl + 0.25), (0.82, zb), r=0.02)
        sl.cbc(ext, -hl, -1, -sp["LB"] / 2)
        ext.frame("AB_Rubber", rrect(1.25, 2.3, 0.1, 4, 0, sp["ZF"] + 1.05), rrect(0.84, 1.93, 0.06, 4, 0, sp["ZF"] + 0.985), plane_y(0), -hl - 0.2, -hl)
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * 1.3, s * 1.46)), (-hl + 0.1, hl - 0.3), (zb - 0.2, zb), r=0.01, seg=1)
            # under-slung equipment cases with lids, air reservoirs
            for a, b in ((-4.2, -2.2), (-1.8, 0.4), (0.9, 3.4)):
                ext.rbox("AB_Under", sorted((s * 0.4, s * 1.36)), (a, b), (0.42, zb - 0.02), r=0.04, seg=2)
                ext.rbox("AB_SteelDark", sorted((s * 1.355, s * 1.375)), (a + 0.12, b - 0.12), (0.52, zb - 0.14), r=0.006, seg=1)
                ext.rbox("AB_Steel", sorted((s * 1.375, s * 1.395)), ((a + b) / 2 - 0.06, (a + b) / 2 + 0.06), (0.7, 0.74), r=0.004, seg=1)
            ext.tube("AB_Black", [(s * 1.2, -hl + 0.3, zb - 0.08), (s * 1.2, hl - 0.5, zb - 0.08)], 0.018, seg=6)
        # roof
        if sp["panto"]:
            for y in (sp["panto"] - 4.2, sp["panto"] - 5.0, sp["panto"] - 5.8):
                sl.insulator(ext, (0, y, top + 0.02), 0.26)
            ext.rbox("AB_SteelDark", (-0.35, 0.35), (sp["panto"] - 7.6, sp["panto"] - 6.4), (top, top + 0.34), r=0.04)
            ext.tube("AB_Steel", [(0, sp["panto"] - 2.2, top + 0.3), (0, sp["panto"] - 6.4, top + 0.3)], 0.02, seg=8)
        if sp["engine"]:
            a, b = sp["engine"]
            for k in range(2):
                yc = a + 1.2 + k * 1.5
                ext.lathe("AB_SteelDark", (0, yc, top - 0.02), (0, 0, 1), [(0.0, 0.6), (0.1, 0.6), (0.1, 0.64), (0.0, 0.64)], seg=28)
                ext.cyl("AB_Black", (0, yc, top - 0.02), (0, yc, top), 0.6, seg=28)
            ext.cyl("AB_Under", (0.4, b - 0.9, top - 0.1), (0.4, b - 0.9, top + 0.25), 0.11, seg=14)
        y = -hl + 1.2
        while y < (sp["engine"][0] if sp["engine"] else (sp["panto"] - 8.0 if sp["panto"] else hl - 3)):
            ext.cyl("AB_RoofDark", (0, y, top - 0.03), (0, y, top + 0.07), 0.12, seg=14)
            ext.lathe(sp["roof"], (0, y, top + 0.07), (0, 0, 1), [(0.0, 0.0), (0.0, 0.24), (0.03, 0.24), (0.06, 0.18), (0.075, 0.0)], seg=20, closed=False)
            y += 1.9


def materials():
    from ablib import _mk
    _mk("AB_EmuPurple", "#5B2A86", rough=0.48, coat=0.1, tex="paint", nrm="paint_n")
    _mk("AB_MemuGrey", "#C6C9CB", rough=0.48, coat=0.1, tex="paint", nrm="paint_n")
    _mk("AB_MuOrange", "#E0641A", rough=0.48, coat=0.1, tex="paint", nrm="paint_n")
    _mk("AB_DemuBlue", "#24347C", rough=0.48, coat=0.1, tex="paint", nrm="paint_n")
    _mk("AB_Seat", "#3F6A8C", rough=0.6, tex="leather")


def build(key, parent_coll):
    bl.extra_materials()
    ints.materials()
    materials()
    return MUCar(SPECS[key], parent_coll).build()
