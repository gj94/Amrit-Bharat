"""Twin-cab electric locomotives built from a spec: WAP-4 and the standard-body WAP-5.

Layouts follow the photographs and drawings summarised in stock/RESEARCH.md. Dimensions marked
(official) come from published tables; (est.) values are estimated and listed in each README.
"""
import math
from mathutils import Vector
from ablib import (MB, UVQuads, coll, empty, set_parent, boolean_diff, assign_materials,
                   smooth_by_angle, side_text, front_text, rrect, plane_x, plane_y)
import stocklib as sl
import bogielib as bl
import bogies

SPECS = {
    "WAP4": dict(
        name="WAP4", number="22352", cls="WAP4", shed="BRC", zone="WR", shed_name="VADODARA",
        L=17.524,            # (est.) over headstocks = 18,794 over buffers (official) - 2 x 635 buffers
        LB=18.794,           # (official)
        W=3.055,             # (est.) body shell; 3,179 (official) is the overall width
        ZB=1.2, ZFL=1.72, ZC=3.72, ROOF=4.02,
        bogie_c=10.4,        # (est.)
        bogie="flexicoil", axles=(-2.16, 0.0, 1.735),     # (official) Flexicoil Mk-1 spacing, longer span inboard (est.)
        front=[(1.2, 0.03), (1.45, 0.0), (2.62, 0.0), (3.72, 0.2), (3.88, 0.36), (4.02, 0.8)],
        corner=0.22,
        wind=[(-0.68, 1.06, 3.02, 3.62), (0.68, 1.06, 3.02, 3.62)],
        cab_win=(7.82, 8.3, 2.98, 3.6), door=(7.08, 7.68), door_top=3.62, cab_back=6.9,
        side=[("win", -5.31 + 1.18 * k, 0.52, 3.34, 0.3) for k in range(10)] +
             [("louvre", -5.31 + 1.18 * k, 0.6, 2.78, 0.58) for k in range(10)],
        flutes=None,
        body="AB_LocoRed", roof="AB_PaintGrey", beam="AB_BufferRed",
        bands=[(1.2, 1.72, "AB_SkirtGrey"), (1.98, 2.3, "AB_LocoYellow")],
        text_m="AB_LocoYellow", num_m="AB_LocoRed", num_z=2.14, num_size=0.26,
        front_style="wap4", pantos=[(4.6, 1), (-4.6, -1)], roof_kit="dbr",
        docs=dict(
            title="WAP-4 passenger electric locomotive (Co-Co, 25 kV AC)",
            official=["Length over buffers 18,794 mm", "Width 3,179 mm (overall)", "Height 4,272 mm", "Wheel diameter 1,092 mm (new)",
                      "Flexicoil Mark-1 cast bogies, axle spacing 1,735 + 2,160 mm (3,895 mm wheelbase)",
                      "Weight 112.8 t, axle load 18.8 t", "Max speed 140 km/h", "Built by CLW 1994-2015"],
            estimated=["Length over headstocks 17,524 mm (official length minus two 635 mm buffers)", "Body shell width 3,055 mm",
                       "Roof height 4,020 mm, floor 1,720 mm", "Bogie centres 10,400 mm (no published figure found)",
                       "Which end of each bogie has the longer axle spacing",
                       "Cab, door, window, louvre and lamp positions (from photographs of 22352, 22607, 22596, 22917)"],
            sources=["https://www.irfca.org/faq/faq-loco2e.html", "https://www.loco-info.com/view.aspx?id=17085",
                     "https://ijmer.com/papers/Vol4_Issue4/Version-1/A044010114.pdf",
                     "https://en.wikipedia.org/wiki/Indian_locomotive_class_WAP-4",
                     "https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WAP4"],
            notes="Modelled on Vadodara (BRC) loco 22352 as photographed: red body with a yellow waist band and grey skirt, "
                  "roof-mounted twin headlamp (later-series shell), wire-mesh stone guards over the windscreens, an upper row of "
                  "small machine-room windows above a row of louvre panels, and ribbed rheostatic-brake resistor boxes on the roof.")),
    "WAP5": dict(
        name="WAP5", number="30022", cls="WAP-5", shed="GZB", zone="NR", shed_name="GHAZIABAD",
        L=16.88,             # (official) over headstocks
        LB=18.162,           # (official) over buffers
        W=3.142,             # (official) body width
        ZB=1.25, ZFL=1.75, ZC=3.68, ROOF=3.98,   # (est.); 4,237 (official) with pantograph locked down
        bogie_c=10.2,        # (official)
        bogie="flexifloat", axles=(-1.4, 1.4),   # (official) 2,800 mm
        front=[(1.25, 0.05), (1.55, 0.0), (2.55, 0.0), (3.5, 0.4), (3.68, 0.5), (3.86, 0.72), (3.98, 1.1)],
        corner=0.3,
        wind=[(-0.7, 1.14, 2.74, 3.44), (0.7, 1.14, 2.74, 3.44)],
        cab_win=(7.35, 7.9, 2.7, 3.38), door=(6.55, 7.15), door_top=3.5, cab_back=6.006,   # cab length 2,434 (official)
        side=[("tall", 4.1, 0.5, 2.62, 3.42), ("tall", -4.4, 0.5, 2.62, 3.42)],
        flutes=(1.52, 3.5, 0.094, 5.7),
        body="AB_LocoWhite", roof="AB_PaintGrey", beam="AB_SkirtGrey",
        bands=[(1.25, 1.5, "AB_SkirtGrey"), (1.6, 1.95, "AB_WapOrange"), (2.04, 2.46, "AB_WapOrange")],
        text_m="AB_PaintBlack", num_m="AB_LocoWhite", num_z=2.25, num_size=0.2,
        front_style="wap5", pantos=[(4.4, 1), (-4.4, -1)], roof_kit="ac",
        docs=dict(
            title="WAP-5 passenger electric locomotive, standard twin-cab body (Bo-Bo, 25 kV AC)",
            official=["Length over buffers 18,162 mm", "Length over headstocks 16,880 mm", "Body width 3,142 mm",
                      "Height with pantograph locked down 4,237 mm", "Bogie centres 10,200 mm", "Bogie wheelbase 2,800 mm",
                      "Wheel diameter 1,092 mm (new)", "Cab length 2,434 mm", "Weight 78 t, axle load 19.5 t",
                      "Henschel Flexifloat bogies, fully suspended motors, wheel-mounted disc brakes",
                      "Max speed 160 km/h", "Built by ABB/Adtranz and CLW from 1995"],
            estimated=["Roof height 3,980 mm, floor 1,750 mm", "Windscreen rake and nose profile",
                       "Door, cab-window, grille and lamp positions; extent and pitch of the fluted side panels "
                       "(from photographs of 30006, 30022, 30026, 30032, 30013)"],
            sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WAP-5", "https://www.irfca.org/faq/faq-loco2e.html",
                     "https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WAP5"],
            notes="Modelled on Ghaziabad (GZB) loco 30022 as photographed: white with two orange-red bands and a dark skirt, "
                  "fluted body sides, twin headlamp unit set into the upper band, mesh stone guards, two tall grilles per side. "
                  "The aerodynamic push-pull WAP-5 is the separate model in the repository root (export/AB2_WAP5.glb).")),
}


class ElecLoco:
    def __init__(self, sp, parent_coll):
        self.sp = sp
        n = self.name = "IR_" + sp["name"]
        self.c = coll(n, parent_coll)
        self.root = empty(n, (0, 0, 0), self.c)
        self.ext, self.dec, self.inn = MB(n + "_Exterior"), MB(n + "_Decals"), MB(n + "_Interior")
        self.glass, self.col, self.cut = MB(n + "_Glass"), MB(n + "_Collision-colonly"), MB(n + "_cutter")
        self.weather = UVQuads(n + "_Weathering")
        self.hl, self.hw = sp["L"] / 2, sp["W"] / 2
        self.T = 0.04
        self.doors = []
        zs = sorted({z for z, _ in sp["front"]} | {z for a, b, _ in sp["bands"] for z in (a, b)})
        self.front = [(z, sl.sil_interp(sp["front"], z)) for z in zs]

    def fy(self, z, e=1):
        return e * (self.hl - sl.sil_interp(self.front, z))

    def band_at(self, z):
        for a, b, m in self.sp["bands"]:
            if a <= z < b:
                return m
        return self.sp["body"]

    def front_plane(self, e):
        """(u = x, v = z, d = outward) on the possibly raked front face."""
        return lambda u, v, d=0.0: Vector((u, self.fy(v, e) + e * d, v))

    # ------------------------------------------------------------ shell
    def shell(self):
        sp, hl, hw, T = self.sp, self.hl, self.hw, self.T
        sil = [(-hl + sb, z) for z, sb in self.front] + [(hl - sb, z) for z, sb in reversed(self.front)]
        obj = sl.loft_body(self.name + "_Shell", self.c, sil, sp["W"], sp["ZC"], corner_r=sp["corner"], end_depth=1.2, t=T)
        P = plane_x(0)
        zfl = sp["ZFL"]
        for e in (1, -1):
            Pf = self.front_plane(e)
            for xc, w, z0, z1 in sp["wind"]:
                r = rrect(w, z1 - z0, 0.08, 5, xc, (z0 + z1) / 2)
                self.cut.prism("AB_Black", r, plane_y(0), e * (hl - 1.4), e * (hl + 0.3))
                self.glass.face("AB_GlassCab", [Pf(x, z, -0.02) for x, z in r])
                self.ext.frame("AB_Rubber", rrect(w + 0.09, z1 - z0 + 0.09, 0.11, 5, xc, (z0 + z1) / 2), r, Pf, -0.002, 0.014)
                bl.mesh_guard(self.ext, Pf, xc, (z0 + z1) / 2, w + 0.12, z1 - z0 + 0.1)
                self.ext.tube("AB_Black", [Pf(xc - 0.28, z0 + 0.03, 0.025), Pf(xc + 0.1, z1 - 0.12, 0.025)], 0.009, seg=6)
                self.ext.cyl("AB_Black", Pf(xc - 0.28, z0 - 0.02, 0.0), Pf(xc - 0.28, z0 - 0.02, 0.04), 0.025, seg=8)
            y0, y1, z0, z1 = sp["cab_win"]
            d0, d1 = sp["door"]
            for s in (1, -1):
                r = rrect(y1 - y0, z1 - z0, 0.07, 4, e * (y0 + y1) / 2, (z0 + z1) / 2)
                self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
                self.glass.face("AB_GlassCab", [(s * (hw - T / 2), y, z) for y, z in r])
                self.ext.frame("AB_Alu", rrect(y1 - y0 + 0.08, z1 - z0 + 0.08, 0.1, 4, e * (y0 + y1) / 2, (z0 + z1) / 2), r, P, s * hw, s * (hw + 0.014))
                ym = e * (y1 + 0.06)
                self.ext.tube("AB_Black", [(s * hw, ym, z1 - 0.1), (s * (hw + 0.16), ym + e * 0.03, z1 - 0.12)], 0.008, seg=5)
                self.ext.rbox("AB_Black", sorted((s * (hw + 0.14), s * (hw + 0.17))), sorted((ym, ym + e * 0.1)), (z1 - 0.32, z1 - 0.04), r=0.01, seg=1)
                ya, yb = sorted((e * d0, e * d1))
                self.cut.prism("AB_Black", rrect(yb - ya, sp["door_top"] - zfl - 0.02, 0.06, 5, (ya + yb) / 2, (zfl + 0.02 + sp["door_top"]) / 2), P, s * (hw - T - 0.1), s * (hw + 0.1))
                self.doors.append((s, ya, yb))
        for s in (1, -1):
            for f in sp["side"]:
                if f[0] == "win":
                    _, yc, w, zc, h = f
                    r = rrect(w, h, 0.09, 4, yc, zc)
                    self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
                    self.glass.face("AB_GlassTint", [(s * (hw - T / 2), y, z) for y, z in r])
                    self.ext.frame("AB_Rubber", rrect(w + 0.07, h + 0.07, 0.12, 4, yc, zc), r, P, s * hw, s * (hw + 0.012))
        boolean_diff(obj, self.cut.finish(self.c))
        zc = sp["ZC"]

        def mat(c, n):
            yy = c.y - max(-hl + 0.6, min(hl - 0.6, c.y))
            d = Vector((c.x, yy * 2.0, c.z - 2.6))
            if abs(n.x) < 0.5 and abs(n.y) < 0.5 and abs(n.z) < 0.5:
                return "AB_Black"
            if n.dot(d) < 0:
                return "AB_CabWall"
            if n.z < -0.9:
                return "AB_Under"
            if c.z > zc + 0.03 and n.z > 0.3:
                return sp["roof"]
            if abs(n.y) > 0.25 or abs(c.y) > hl - 0.6:
                return self.band_at(c.z)
            return sp["body"]
        assign_materials(obj, mat)
        smooth_by_angle(obj, 32)
        return obj

    # ------------------------------------------------------------ sides
    def sides(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext, dec = self.ext, self.dec
        r = sp["corner"]
        fl = sp["flutes"]
        light = "AB_LocoYellow" if sp["body"] == "AB_LocoRed" else "AB_LocoCream"
        for s in (1, -1):
            P = plane_x(s * (hw + 0.002))
            busy = [(a - 0.12, b + 0.12) for ds, a, b in self.doors if ds == s]
            fspan = (-fl[3], fl[3]) if fl else None

            def segs(y0, y1):
                out, ya = [], y0
                for a, b in sorted(busy):          # bands run under the flutes too, so the grooves take the band colour
                    if a > ya:
                        out.append((ya, min(a, y1)))
                    ya = max(ya, b)
                if ya < y1:
                    out.append((ya, y1))
                return out
            for z0, z1, m in sp["bands"]:
                for ya, yb in segs(-hl + r * 0.9, hl - r * 0.9):
                    pts = [(ya, z0), (yb, z0), (yb, z1), (ya, z1)]
                    dec.decal(m, pts if s > 0 else pts[::-1], P, 0.0)
            tall = [f for f in sp["side"] if f[0] == "tall"]
            if fl:
                f0, f1, pitch, fy_ = fl
                z = f0
                while z < f1:
                    spans, ya = [], -fy_
                    for _, yc, w, za, zb_ in sorted(tall, key=lambda t: t[1]):
                        if za - 0.08 < z + pitch * 0.5 < zb_ + 0.08:
                            spans.append((ya, yc - w / 2 - 0.09))
                            ya = yc + w / 2 + 0.09
                    spans.append((ya, fy_))
                    for a, b in spans:
                        ext.rbox(self.band_at(z + pitch * 0.25), sorted((s * (hw - 0.004), s * (hw + 0.013))), (a, b), (z, z + pitch * 0.5), r=0.011, seg=2)
                    z += pitch
                for e in (1, -1):
                    ext.rbox(sp["body"], sorted((s * (hw - 0.002), s * (hw + 0.016))), sorted((e * fy_, e * (fy_ + 0.05))), (f0 - 0.03, f1 + 0.02), r=0.006, seg=1)
            for f in sp["side"]:
                if f[0] == "louvre":
                    sl.louvre(ext, s, hw, f[1], f[2], f[3], f[4], frame_m=sp["body"], slat_m=sp["body"], pitch=0.05)
                elif f[0] == "tall":
                    _, yc, w, za, zb_ = f
                    sl.louvre(ext, s, hw, yc, w, (za + zb_) / 2, zb_ - za, frame_m="AB_SkirtGrey", pitch=0.045, proud=0.022)
                    for k in range(1, 3):
                        yy = yc - w / 2 + w * k / 3
                        ext.box("AB_SkirtGrey", sorted((s * (hw + 0.016), s * (hw + 0.024))), (yy - 0.008, yy + 0.008), (za, zb_))
            if not fl:
                k = -sp["cab_back"] + 0.3
                while k < sp["cab_back"]:
                    ext.box("AB_Black", sorted((s * (hw - 0.002), s * (hw + 0.0012))), (k - 0.0025, k + 0.0025), (sp["ZB"] + 0.03, sp["ZC"] - 0.03))
                    k += 1.18
            sl.bolt_row(ext, s, hw, -hl + 0.5, hl - 0.5, sp["ZB"] + 0.05, m="AB_SteelDark")
            ext.rbox(sp["roof"], sorted((s * (hw - 0.002), s * (hw + 0.026))), (-hl + r, hl - r), (sp["ZC"] - 0.02, sp["ZC"] + 0.014), r=0.006, seg=1)
            for ds, a, b in self.doors:
                if ds != s:
                    continue
                for yy in (a - 0.09, b + 0.09):
                    ext.tube("AB_Steel", [(s * hw, yy, 0.72), (s * (hw + 0.07), yy, 0.78), (s * (hw + 0.07), yy, 3.2), (s * hw, yy, 3.26)], 0.016, seg=8)
                for z in (0.46, 0.84, 1.22):
                    ext.rbox("AB_SteelDark", sorted((s * 1.3, s * (hw - 0.01))), (a + 0.02, b - 0.02), (z - 0.03, z), r=0.006, seg=1)
                    for k in range(4):
                        yy = a + 0.1 + k * (b - a - 0.2) / 3
                        ext.box("AB_Black", sorted((s * 1.32, s * (hw - 0.02))), (yy - 0.01, yy + 0.01), (z, z + 0.004))
                for yy in (a - 0.01, b - 0.02):
                    ext.rbox("AB_Under", sorted((s * 1.3, s * (hw - 0.01))), (yy, yy + 0.03), (0.4, sp["ZB"]), r=0.005, seg=1)
            xt = s * (hw + (0.016 if fl else 0.0035))
            ext_x = s * (hw + 0.0035)
            side_text(ext, sp["number"], sp["num_size"], sp["num_m"], xt, 0.0 if not fl else s * 0.3, sp["num_z"], s)
            if fl:
                if s > 0:
                    side_text(ext, "भारतीय रेल", 0.5, sp["text_m"], xt, 0.0, 2.98, s, deva=True)
                else:
                    side_text(ext, "INDIAN RAILWAYS", 0.34, sp["text_m"], xt, 0.0, 2.98, s)
            for e in (1, -1):
                yn = e * (sp["door"][0] - 0.75)
                side_text(ext, "CAB-%d" % (1 if e > 0 else 2), 0.07, "AB_White", ext_x, yn, sp["ZB"] + 0.34, s)
                side_text(ext, "LIFT", 0.045, "AB_White", ext_x, e * (sp["bogie_c"] / 2 + 1.9), sp["ZB"] + 0.1, s)
            side_text(ext, sp["shed_name"], 0.16, light, ext_x, s * 3.0, sp["ZB"] + 0.28, s)
            side_text(ext, sp["cls"], 0.11, light, ext_x, -s * 1.5, sp["ZB"] + 0.28, s)
            sl.weather_side(self.weather, s, hw, -hl + r, hl - r, sp["ZB"], sp["ZC"] - 0.03, seed=len(sp["name"]), n=16)

    # ------------------------------------------------------------ ends
    def ends(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext = self.ext
        style = sp["front_style"]
        for e in (1, -1):
            yb = e * hl
            Pf = self.front_plane(e)
            ext.rbox(sp["beam"], (-1.5, 1.5), sorted((yb - e * 0.02, yb + e * 0.14)), (0.84, sp["ZB"] + 0.02), r=0.02)
            sl.cbc(ext, yb + e * 0.14, e, e * (sp["LB"] / 2 - 0.02))
            sl.side_buffers(ext, yb + e * 0.14, e, e * sp["LB"] / 2)
            sl.hoses(ext, yb + e * 0.14, e)
            bl.mesh_cowcatcher(ext, yb + e * 0.1, e)
            for k in range(9):
                x = -1.2 + k * 0.3
                ext.cyl("AB_SteelDark", (x, yb + e * 0.14, 1.16), (x, yb + e * 0.15, 1.16), 0.014, seg=6)
            zr = sp["wind"][0][2] - 0.14
            ext.tube("AB_Steel", [Pf(x, zr, 0.05 if abs(x) < 1.1 else 0.0) for x in (-1.16, -1.1, 0.0, 1.1, 1.16)], 0.012, seg=8)
            for s in (1, -1):
                ext.tube("AB_Steel", [(s * 1.34, yb + e * 0.14, 1.25), (s * 1.34, yb + e * 0.2, 1.3), (s * 1.34, yb + e * 0.2, 2.25), Pf(s * 1.34, 2.3, 0.0)], 0.014, seg=8)
                ext.rbox("AB_SteelDark", sorted((s * 0.72, s * 1.28)), sorted((yb + e * 0.14, yb + e * 0.38)), (1.2, 1.23), r=0.004, seg=1)
            for x in (-0.5, 0.5):
                ya, yb2 = sorted((e * (hl - 1.5), e * (hl - 1.15)))
                ext.cyl("AB_Black", (x, e * (hl - 1.5), sp["ROOF"] + 0.1), (x, e * (hl - 1.15), sp["ROOF"] + 0.12), 0.03, seg=10, r1=0.08)
                ext.cyl("AB_Black", (x, e * (hl - 1.62), sp["ROOF"] + 0.1), (x, e * (hl - 1.5), sp["ROOF"] + 0.1), 0.045, seg=10)
            ext.cyl("AB_SteelDark", (0.85, e * (hl - 1.35), sp["ROOF"] - 0.02), (0.85, e * (hl - 1.35), sp["ROOF"] + 0.1), 0.05, seg=10)
            ext.cyl("AB_LED", (0.85, e * (hl - 1.35), sp["ROOF"] + 0.1), (0.85, e * (hl - 1.35), sp["ROOF"] + 0.16), 0.042, seg=10)
            if style == "wap4":
                zh = sp["ROOF"] - 0.3
                yh = self.fy(zh + 0.1, e)
                ext.rbox(sp["body"], (-0.3, 0.3), sorted((yh - e * 0.35, yh + e * 0.06)), (zh, zh + 0.26), r=0.05, seg=2)
                for x in (-0.12, 0.12):
                    ext.lathe("AB_Steel", (x, yh + e * 0.06, zh + 0.13), (0, e, 0), [(0.0, 0.04), (0.014, 0.075), (0.022, 0.1)], seg=22, closed=False)
                    ext.cyl("AB_Headlamp", (x, yh + e * 0.062, zh + 0.13), (x, yh + e * 0.066, zh + 0.13), 0.045, seg=14)
                    self.glass.face("AB_GlassCab", [(x - 0.1, yh + e * 0.084, zh + 0.03), (x + 0.1, yh + e * 0.084, zh + 0.03), (x + 0.1, yh + e * 0.084, zh + 0.23), (x - 0.1, yh + e * 0.084, zh + 0.23)])
                zt = sp["wind"][0][2] - 0.36
                front_text(ext, sp["cls"] + " " + sp["number"], 0.2, sp["text_m"], 0.0, self.fy(zt, e) + e * 0.004, zt, facing=e)
                front_text(ext, sp["zone"], 0.14, sp["text_m"], -0.95, self.fy(1.5, e) + e * 0.004, 1.5, facing=e)
                front_text(ext, sp["shed"], 0.14, sp["text_m"], 0.95, self.fy(1.5, e) + e * 0.004, 1.5, facing=e)
                zm = sp["bands"][-1][1] + 0.12
                for s in (1, -1):
                    ym = self.fy(zm, e)
                    ext.rbox("AB_BlackGloss", (s * 1.12 - 0.07, s * 1.12 + 0.07), sorted((ym - e * 0.03, ym + e * 0.035)), (zm - 0.13, zm + 0.13), r=0.02)
                    ext.cyl("AB_Headlamp", (s * 1.12, ym + e * 0.035, zm + 0.06), (s * 1.12, ym + e * 0.041, zm + 0.06), 0.04, seg=14)
                    ext.cyl("AB_RedLamp", (s * 1.12, ym + e * 0.035, zm - 0.06), (s * 1.12, ym + e * 0.041, zm - 0.06), 0.04, seg=14)
                    ext.cyl("AB_SteelDark", (s * 0.42, ym, zm + 0.02), (s * 0.42, ym + e * 0.09, zm + 0.0), 0.05, seg=10)
                    ext.cyl("AB_Black", (s * 0.42, ym + e * 0.09, zm + 0.0), (s * 0.42, ym + e * 0.094, zm + 0.0), 0.04, seg=10)
            else:
                b0, b1 = sp["bands"][-1][0], sp["bands"][-1][1]
                zc = (b0 + b1) / 2
                ym = self.fy(zc, e)
                ext.rbox("AB_BlackGloss", (-0.3, 0.3), sorted((ym - e * 0.04, ym + e * 0.03)), (zc - 0.15, zc + 0.15), r=0.03)
                for x in (-0.13, 0.13):
                    ext.lathe("AB_Steel", (x, ym + e * 0.03, zc), (0, e, 0), [(0.0, 0.04), (0.012, 0.07), (0.02, 0.095)], seg=22, closed=False)
                    ext.cyl("AB_Headlamp", (x, ym + e * 0.032, zc), (x, ym + e * 0.036, zc), 0.045, seg=14)
                self.glass.face("AB_GlassCab", [(-0.27, ym + e * 0.052, zc - 0.12), (0.27, ym + e * 0.052, zc - 0.12), (0.27, ym + e * 0.052, zc + 0.12), (-0.27, ym + e * 0.052, zc + 0.12)])
                front_text(ext, sp["cls"], 0.19, "AB_LocoWhite", -0.78, ym + e * 0.004, zc, facing=e)
                front_text(ext, sp["number"], 0.19, "AB_LocoWhite", 0.8, ym + e * 0.004, zc, facing=e)
                zl = (sp["bands"][1][0] + sp["bands"][1][1]) / 2
                yl = self.fy(zl, e)
                for s in (1, -1):
                    ext.rbox("AB_BlackGloss", (s * 1.3 - 0.07, s * 1.3 + 0.07), sorted((ym - e * 0.03, ym + e * 0.035)), (zc - 0.17, zc + 0.17), r=0.02)
                    ext.cyl("AB_Headlamp", (s * 1.3, ym + e * 0.035, zc + 0.08), (s * 1.3, ym + e * 0.041, zc + 0.08), 0.045, seg=14)
                    ext.cyl("AB_RedLamp", (s * 1.3, ym + e * 0.035, zc - 0.08), (s * 1.3, ym + e * 0.041, zc - 0.08), 0.045, seg=14)
                    ext.rbox("AB_SteelDark", (s * 0.62 - 0.06, s * 0.62 + 0.06), sorted((yl, yl + e * 0.05)), (zl - 0.1, zl + 0.1), r=0.015)
                    ext.cyl("AB_Black", (s * 0.62, yl + e * 0.05, zl), (s * 0.62, yl + e * 0.09, zl), 0.04, seg=10)
                zs = (sp["bands"][0][0] + sp["bands"][0][1]) / 2
                front_text(ext, sp["shed_name"], 0.13, "AB_LocoWhite", 0.0, self.fy(zs, e) + e * 0.004, zs, facing=e)
            self.weather.quad("AB_DirtBand", [(-1.2, yb + e * 0.004, sp["ZB"]), (1.2, yb + e * 0.004, sp["ZB"]),
                                              (1.2, self.fy(sp["ZB"] + 0.7, e) + e * 0.004, sp["ZB"] + 0.7), (-1.2, self.fy(sp["ZB"] + 0.7, e) + e * 0.004, sp["ZB"] + 0.7)])

    # ------------------------------------------------------------ roof and underframe
    def roof_under(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext = self.ext
        top = sp["ROOF"]
        cb = sp["cab_back"]
        yp = sorted(p[0] for p in sp["pantos"])
        for y0, y1 in ((-cb + 0.4, -2.2), (-1.9, 1.9), (2.2, cb - 0.4)):
            ext.rbox("AB_RoofDark", (-1.1, 1.1), (y0, y1), (top - 0.02, top + 0.035), r=0.02)
            k = y0 + 0.2
            while k < y1 - 0.2:
                for x in (-1.02, 0.94):
                    ext.rbox("AB_SteelDark", (x, x + 0.08), (k, k + 0.14), (top + 0.035, top + 0.06), r=0.006, seg=1)
                k += 0.9
        if sp["roof_kit"] == "dbr":
            for yc in (-2.9, -1.0, 1.0, 2.9):
                ext.rbox("AB_Under", (-0.72, 0.72), (yc - 0.72, yc + 0.72), (top + 0.03, top + 0.4), r=0.03, seg=2)
                for k in range(11):
                    y = yc - 0.66 + k * 0.132
                    ext.rbox("AB_Black", (-0.75, 0.75), (y, y + 0.06), (top + 0.08, top + 0.42), r=0.008, seg=1)
        else:
            ext.rbox("AB_PaintGrey", (-0.55, 0.55), (cb - 1.5, cb - 0.5), (top + 0.02, top + 0.34), r=0.04, seg=2)
            for k in range(7):
                ext.rbox("AB_Under", (-0.5 + k * 0.15, -0.42 + k * 0.15), (cb - 0.5, cb - 0.494), (top + 0.08, top + 0.28), r=0.003, seg=1)
            ext.rbox("AB_Under", (-0.6, 0.6), (-1.0, 0.6), (top + 0.03, top + 0.3), r=0.03, seg=2)
            for k in range(10):
                ext.rbox("AB_Black", (-0.63, 0.63), (-0.95 + k * 0.155, -0.89 + k * 0.155), (top + 0.07, top + 0.32), r=0.006, seg=1)
        for y in (yp[0] + 1.2, yp[0] + 2.2, yp[1] - 2.2, yp[1] - 1.2):
            sl.insulator(ext, (0.92, y, top + 0.03), 0.3)
        ext.tube("AB_Steel", [(0.92, yp[0] + 0.6, top + 0.34), (0.92, yp[1] - 0.6, top + 0.34)], 0.02, seg=8)
        ext.rbox("AB_SteelDark", (-1.0, -0.82), (1.6, 2.5), (top + 0.03, top + 0.3), r=0.04)
        sl.insulator(ext, (-0.92, 2.05, top + 0.3), 0.22, r=0.05)
        for k in range(3):
            sl.insulator(ext, (-0.92, -2.4 + k * 0.22, top + 0.03), 0.34 - k * 0.04, r=0.045, sheds=5, m="AB_Under")
        for s in (1, -1):
            ext.rbox("AB_RoofDark", sorted((s * 1.16, s * 1.22)), (-cb + 0.3, cb - 0.3), (top - 0.04, top + 0.03), r=0.01, seg=1)
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * 1.3, s * 1.5)), (-hl, hl), (0.96, sp["ZB"]), r=0.02)
            for zz, rr, m in ((1.08, 0.019, "AB_SteelDark"), (1.02, 0.013, "AB_Black")):
                ext.tube(m, [(s * 1.52, -hl + 0.2, zz), (s * 1.52, hl - 0.2, zz)], rr, seg=6)
            for k in range(11):
                yk = -hl + 0.8 + k * (2 * hl - 1.6) / 10
                ext.rbox("AB_Under", sorted((s * 1.49, s * 1.555)), (yk - 0.025, yk + 0.025), (0.98, 1.12), r=0.004, seg=1)
        inner = min(abs(a) for a in sp["axles"]) if len(sp["axles"]) == 2 else 2.16
        gap = sp["bogie_c"] / 2 - (max(abs(a) for a in sp["axles"]) if len(sp["axles"]) == 2 else 2.16) - 0.95
        ext.rbox("AB_Under", (-1.05, 1.05), (-gap * 0.55, gap * 0.55), (0.42, 1.0), r=0.06, seg=2)
        k = -gap * 0.55 + 0.1
        while k < gap * 0.55 - 0.1:
            ext.rbox("AB_SteelDark", (-1.1, 1.1), (k, k + 0.05), (0.48, 0.96), r=0.01, seg=1)
            k += 0.42
        for s in (1, -1):
            for e in (1, -1):
                ya, yb = sorted((e * (gap * 0.55 + 0.15), e * gap))
                if yb - ya < 0.5:
                    continue
                if s * e > 0:
                    ext.cyl("AB_SteelDark", (s * 1.16, ya + 0.19, 0.76), (s * 1.16, yb - 0.19, 0.76), 0.19, seg=22)
                    ext.sphere("AB_SteelDark", (s * 1.16, ya + 0.19, 0.76), 0.19, seg=22, rings=8)
                    ext.sphere("AB_SteelDark", (s * 1.16, yb - 0.19, 0.76), 0.19, seg=22, rings=8)
                else:
                    ext.rbox("AB_Under", sorted((s * 0.85, s * 1.44)), (ya, yb), (0.52, 0.98), r=0.03)
                    n = max(1, int((yb - ya) / 0.5))
                    for j in range(n):
                        y = ya + 0.06 + j * (yb - ya - 0.06) / n
                        ext.rbox("AB_SteelDark", sorted((s * 1.435, s * 1.455)), (y, y + (yb - ya) / n - 0.1), (0.6, 0.92), r=0.005, seg=1)
                        ext.box("AB_Yellow", sorted((s * 1.455, s * 1.458)), (y + 0.1, y + 0.16), (0.86, 0.89))

    def interior(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        zfl, top = sp["ZFL"], sp["ROOF"] - self.T
        for e in (1, -1):
            sl.cab_fittings(self.inn, self.col, e, e * (hl - 0.08), e * sp["cab_back"], zfl, hw, top, desk_w=hw - 0.2)
        cb = sp["cab_back"]
        self.inn.box("AB_Floor", (-hw + 0.045, hw - 0.045), (-cb, cb), (zfl - 0.04, zfl))
        n = max(2, int((2 * cb - 0.8) / 3.0))
        for k in range(n):
            a = -cb + 0.4 + k * (2 * cb - 0.8) / n
            b = a + (2 * cb - 0.8) / n - 0.3
            self.inn.rbox("AB_WallGrey", (-0.8, 0.8), (a, b), (zfl, zfl + 1.85), r=0.02)
            self.col.box("AB_Black", (-0.8, 0.8), (a, b), (zfl, zfl + 1.85))
            for s in (1, -1):
                for j in range(int((b - a) / 0.72)):
                    y = a + 0.08 + j * 0.72
                    self.inn.rbox("AB_WallGrey", sorted((s * 0.8, s * 0.812)), (y, y + 0.62), (zfl + 0.08, zfl + 1.75), r=0.004)
                    self.inn.rbox("AB_Steel", sorted((s * 0.812, s * 0.83)), (y + 0.52, y + 0.56), (zfl + 0.85, zfl + 1.1), r=0.006)
        for x in (-1.15, 1.15):
            self.inn.rbox("AB_Lamp", (x - 0.05, x + 0.05), (-cb + 0.3, cb - 0.3), (top - 0.3, top - 0.27), r=0.01)
        c = self.col
        c.box("AB_Black", (-hw, hw), (-hl, hl), (zfl - 0.1, zfl))
        c.box("AB_Black", (-hw, hw), (-hl, hl), (sp["ZC"] + 0.1, sp["ROOF"]))
        c.box("AB_Black", (-1.45, 1.45), (-hl, hl), (0.3, zfl - 0.1))
        for s in (1, -1):
            ya = -hl
            for ds, a, b in sorted(d for d in self.doors if d[0] == s):
                c.box("AB_Black", sorted((s * (hw - self.T), s * hw)), (ya, a), (zfl, sp["ZC"] + 0.1))
                ya = b
            c.box("AB_Black", sorted((s * (hw - self.T), s * hw)), (ya, hl), (zfl, sp["ZC"] + 0.1))
        for e in (1, -1):
            c.box("AB_Black", (-hw, hw), sorted((e * (hl - 0.3), e * hl)), (zfl, sp["ZC"] + 0.1))

    def build(self):
        sp = self.sp
        shell = self.shell()
        self.sides()
        self.ends()
        self.roof_under()
        self.interior()
        doors = []
        for s, a, b in self.doors:
            nm = f"{self.name}_Door_{'L' if s < 0 else 'R'}_{'F' if a > 0 else 'R'}"
            doors.append(sl.hinged_door(nm, self.c, s, self.hw, self.T, a, b, sp["ZFL"], sp["door_top"], sp["body"]))
        sl.finish_vehicle(self.root, self.c, shell, [self.ext, self.dec, self.inn, self.glass], self.weather, self.col, doors)
        for yp, d in sp["pantos"]:
            sl.pantograph(f"{self.name}_Panto{'F' if yp > 0 else 'R'}", self.c, self.root, yp, d, sp["ROOF"])
        for yb in (sp["bogie_c"] / 2, -sp["bogie_c"] / 2):
            nm = f"{self.name}_Bogie{'F' if yb > 0 else 'R'}"
            if sp["bogie"] == "flexifloat":
                bogies.loco_bogie(nm, self.c, yb, parent=self.root)       # the Flexifloat bogie built for the push-pull WAP-5
            else:
                ax = sp["axles"] if yb > 0 else tuple(-a for a in reversed(sp["axles"]))
                bl.loco_bogie(nm, self.c, yb, ax, sp["bogie"], parent=self.root)
        return self.root


def build(name, parent_coll):
    bl.extra_materials()
    return ElecLoco(SPECS[name], parent_coll).build()
