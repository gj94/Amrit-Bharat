"""Twin-cab electric locomotives built from a spec (WAP-4, standard WAP-5).

Dimensions marked (official) come from the class specification tables; (est.) values
are estimated from photographs and are listed in each vehicle's README.
"""
import math
from mathutils import Vector
import bmesh
from ablib import (MB, UVQuads, coll, empty, set_parent, boolean_diff, assign_materials,
                   smooth_by_angle, side_text, front_text, rrect, plane_x, plane_y)
import stocklib as sl

SPECS = {
    "WAP4": dict(
        name="WAP4", number="22717", cls="WAP 4",
        L=17.524,            # (est.) over headstocks = 18.794 over buffers (official) - 2 x 0.635 buffers
        LB=18.794,           # (official) length
        W=3.055,             # (est.) body shell; 3.179 (official) is the overall width over fittings
        ZB=1.2, ZFL=1.72, ZC=3.6, ROOF=3.9,   # (est.); 4.272 (official) is the height with pantograph locked
        bogie_c=10.4,        # (est.) from photographs
        axles=(-1.9, 0.0, 1.9),               # (est.) Flexicoil Co-Co
        front=[(1.2, 0.03), (1.45, 0.0), (2.5, 0.0), (3.32, 0.13), (3.6, 0.2), (3.78, 0.36), (3.9, 0.72)],
        corner=0.28,
        wind=[(-0.66, 1.04, 2.62, 3.3), (0.66, 1.04, 2.62, 3.3)],
        cab_win=(7.5, 8.28, 2.56, 3.26), door=(6.72, 7.36), door_top=3.5, cab_back=6.55,
        louvres=[(-5.4 + 1.2 * k, 0.92, 3.2, 0.5) for k in range(10)],
        side_win=[],
        body="AB_LocoRed", roof="AB_RoofDark", beam="AB_BufferRed",
        bands=[(1.84, 1.88, "AB_Cream"), (1.95, 2.35, "AB_PaintYellow"), (2.42, 2.46, "AB_Cream")],
        text_m="AB_PaintYellow", flutes=None, pantos=[(5.0, 1), (-5.0, -1)], coupler="buffers",
        headlamp_z=3.62, markers=[(1.12, 1.62)],
        docs=dict(
            title="WAP-4 passenger electric locomotive (Co-Co, 25 kV AC)",
            official=["Length 18,794 mm", "Width 3,179 mm (overall)", "Height 4,272 mm", "Wheel diameter 1,092 mm (new)",
                      "Co-Co, Flexicoil Mark I bogies", "Weight 116 t (some sources 112 t), axle load 18.8 t", "Max speed 140 km/h",
                      "Built by CLW 1993-2015, 778 units"],
            estimated=["Length over headstocks 17,524 mm (official length minus two 635 mm buffers)", "Body shell width 3,055 mm",
                       "Roof height 3,900 mm", "Bogie centres 10,400 mm", "Bogie axle spacing 1,900 + 1,900 mm",
                       "Cab, door, louvre and lamp positions (from photographs)"],
            sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WAP-4", "https://www.irfca.org/faq/faq-loco2e.html"],
            notes="Livery: red with a yellow band and cream lining, as carried by many Howrah, Ghaziabad and Erode locos. "
                  "Later units (from 22573) have the headlamp on the cab roof, as modelled. The road number 22717 is a real "
                  "WAP-4 number range; shed markings are not modelled."),
    ),
    "WAP5": dict(
        name="WAP5", number="30013", cls="WAP 5",
        L=16.88,             # (official) over headstocks
        LB=18.162,           # (official) over buffers
        W=3.142,             # (official) body width
        ZB=1.25, ZFL=1.75, ZC=3.68, ROOF=3.98,   # (est.); 4.237 (official) with pantograph locked down
        bogie_c=10.2,        # (official)
        axles=(-1.4, 1.4),   # (official) 2,800 mm bogie wheelbase
        front=[(1.25, 0.05), (1.55, 0.0), (2.52, 0.0), (3.45, 0.4), (3.68, 0.52), (3.86, 0.74), (3.98, 1.1)],
        corner=0.34,
        wind=[(-0.7, 1.16, 2.66, 3.4), (0.7, 1.16, 2.66, 3.4)],
        cab_win=(6.9, 7.8, 2.62, 3.3), door=(6.1, 6.72), door_top=3.55, cab_back=6.006,   # cab length 2,434 (official)
        louvres=[(-4.5 + 1.8 * k, 1.3, 3.3, 0.42) for k in range(6)],
        side_win=[],
        body="AB_PaintWhite", roof="AB_PaintGrey", beam="AB_BufferRed",
        bands=[(1.73, 1.78, "AB_LocoRed"), (1.86, 2.28, "AB_LocoRed"), (2.36, 2.41, "AB_LocoRed")],
        text_m="AB_LocoRed", flutes=(1.42, 2.98, 0.092), pantos=[(4.6, 1), (-4.6, -1)], coupler="buffers",
        headlamp_z=3.66, markers=[(1.14, 1.6)],
        docs=dict(
            title="WAP-5 passenger electric locomotive, standard twin-cab body (Bo-Bo, 25 kV AC)",
            official=["Length over buffers 18,162 mm", "Length over headstocks 16,880 mm", "Body width 3,142 mm",
                      "Height with pantograph locked down 4,237 mm", "Bogie centres 10,200 mm", "Bogie wheelbase 2,800 mm",
                      "Wheel diameter 1,092 mm (new)", "Cab length 2,434 mm", "Weight 78 t, axle load 19.5 t",
                      "Max speed 160 km/h (WAP-5A 200 km/h)", "Built by ABB/Adtranz and CLW 1995-2024, 249 units"],
            estimated=["Roof height 3,980 mm", "Windshield rake and nose profile", "Door, cab-window, louvre and lamp positions",
                       "Extent and pitch of the fluted side panels (from photographs)"],
            sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WAP-5"],
            notes="Livery: white with a red waist band and red lining, the Ghaziabad scheme. 30013 is a real Ghaziabad road "
                  "number. The aerodynamic push-pull WAP-5 is the separate model in the repository root (export/AB2_WAP5.glb)."),
    ),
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
        # front profile with vertices at every livery band edge, so front colours split cleanly
        zs = sorted({z for z, _ in sp["front"]} | {z for a, b, _ in sp["bands"] for z in (a, b)})
        self.front = [(z, sl.sil_interp(sp["front"], z)) for z in zs]

    def fy(self, z, e=1):
        return e * (self.hl - sl.sil_interp(self.front, z))

    def band_at(self, z):
        for a, b, m in self.sp["bands"]:
            if a <= z < b:
                return m
        return self.sp["body"]

    # ------------------------------------------------------------ shell
    def shell(self):
        sp, hl, hw, T = self.sp, self.hl, self.hw, self.T
        sil = [(-hl + sb, z) for z, sb in self.front] + [(hl - sb, z) for z, sb in reversed(self.front)]
        obj = sl.loft_body(self.name + "_Shell", self.c, sil, sp["W"], sp["ZC"], corner_r=sp["corner"], end_depth=1.2, t=T)
        P = plane_x(0)
        zfl = sp["ZFL"]
        for e in (1, -1):
            for xc, w, z0, z1 in sp["wind"]:
                r = rrect(w, z1 - z0, 0.07, 5, xc, (z0 + z1) / 2)
                self.cut.prism("AB_Black", r, plane_y(0), e * (hl - 1.3), e * (hl + 0.3))
                self.glass.face("AB_GlassCab", [(x, self.fy(z, e) - e * 0.02, z) for x, z in r])
                Pr = lambda u, v, d=0.0, e=e: Vector((u, self.fy(v, e) + e * d, v))
                self.ext.frame("AB_Rubber", rrect(w + 0.09, z1 - z0 + 0.09, 0.1, 5, xc, (z0 + z1) / 2), r, Pr, -0.002, 0.014)
                # wiper
                self.ext.tube("AB_Black", [(xc - 0.25, self.fy(z0 + 0.03, e) + e * 0.03, z0 + 0.03), (xc + 0.12, self.fy(z1 - 0.12, e) + e * 0.03, z1 - 0.12)], 0.009, seg=6)
                self.ext.tube("AB_Black", [(xc + 0.0, self.fy(z0 + 0.25, e) + e * 0.035, z0 + 0.25), (xc + 0.2, self.fy(z1 - 0.06, e) + e * 0.035, z1 - 0.06)], 0.012, seg=6)
            y0, y1, z0, z1 = sp["cab_win"]
            d0, d1 = sp["door"]
            for s in (1, -1):
                r = rrect(y1 - y0, z1 - z0, 0.07, 4, e * (y0 + y1) / 2, (z0 + z1) / 2)
                self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
                self.glass.face("AB_GlassCab", [(s * (hw - T / 2), y, z) for y, z in r])
                self.ext.frame("AB_Alu", rrect(y1 - y0 + 0.08, z1 - z0 + 0.08, 0.1, 4, e * (y0 + y1) / 2, (z0 + z1) / 2), r, P, s * hw, s * (hw + 0.014))
                self.ext.box("AB_Alu", sorted((s * (hw - 0.02), s * (hw + 0.012))), (e * (y0 + y1) / 2 - 0.015, e * (y0 + y1) / 2 + 0.015), (z0, z1))
                ya, yb = sorted((e * d0, e * d1))
                self.cut.prism("AB_Black", rrect(yb - ya, sp["door_top"] - zfl - 0.02, 0.06, 5, (ya + yb) / 2, (zfl + 0.02 + sp["door_top"]) / 2), P, s * (hw - T - 0.1), s * (hw + 0.1))
                self.doors.append((s, ya, yb))
        for s in (1, -1):
            for yc, w, zc, h in sp["side_win"]:
                r = rrect(w, h, 0.06, 4, yc, zc)
                self.cut.prism("AB_Black", r, P, s * (hw - T - 0.1), s * (hw + 0.1))
                self.glass.face("AB_GlassTint", [(s * (hw - T / 2), y, z) for y, z in r])
                self.ext.frame("AB_Rubber", rrect(w + 0.07, h + 0.07, 0.09, 4, yc, zc), r, P, s * hw, s * (hw + 0.012))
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

    # ------------------------------------------------------------ livery, lettering, side detail
    def sides(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext, dec = self.ext, self.dec
        r = sp["corner"]
        zfl = sp["ZFL"]
        for s in (1, -1):
            P = plane_x(s * (hw + 0.002))
            busy = [(a - 0.12, b + 0.12) for ds, a, b in self.doors if ds == s]

            def segs(y0, y1):
                out, ya = [], y0
                for a, b in sorted(busy):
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
            # fluted (corrugated) side panels between the cabs
            if sp["flutes"]:
                f0, f1, pitch = sp["flutes"]
                ya, yb = -sp["door"][0] + 1.5, sp["door"][0] - 1.5
                z = f0
                while z < f1:
                    ext.rbox(self.band_at(z + 0.02), sorted((s * (hw - 0.004), s * (hw + 0.013))), (ya, yb), (z, z + pitch * 0.48), r=0.011, seg=2)
                    z += pitch
            for yc, w, zc, h in sp["louvres"]:
                sl.louvre(ext, s, hw, yc, w, zc, h, frame_m="AB_SteelDark")
            # panel joints, bolt rows, gutter
            k = -hl + 1.0
            while k < hl - 1.0:
                if all(not (a < k < b) for a, b in busy) and not sp["flutes"]:
                    ext.box("AB_Black", sorted((s * (hw - 0.002), s * (hw + 0.0012))), (k - 0.0025, k + 0.0025), (sp["ZB"] + 0.03, sp["ZC"] - 0.03))
                k += 1.17
            sl.bolt_row(ext, s, hw, -hl + 0.5, hl - 0.5, sp["ZB"] + 0.05, m="AB_SteelDark")
            ext.rbox(sp["body"], sorted((s * (hw - 0.002), s * (hw + 0.024))), (-hl + r, hl - r), (sp["ZC"] - 0.02, sp["ZC"] + 0.012), r=0.006, seg=1)
            # cab door handrails, steps
            for ds, a, b in self.doors:
                if ds != s:
                    continue
                for yy in (a - 0.09, b + 0.09):
                    ext.tube("AB_Steel", [(s * hw, yy, 1.0), (s * (hw + 0.07), yy, 1.06), (s * (hw + 0.07), yy, 3.1), (s * hw, yy, 3.16)], 0.016, seg=8)
                for z in (0.5, 0.9, 1.3):
                    ext.rbox("AB_SteelDark", sorted((s * 1.3, s * (hw - 0.01))), (a + 0.02, b - 0.02), (z - 0.03, z), r=0.006, seg=1)
                for yy in (a - 0.01, b - 0.02):
                    ext.rbox("AB_Under", sorted((s * 1.3, s * (hw - 0.01))), (yy, yy + 0.03), (0.44, sp["ZB"]), r=0.005, seg=1)
            # lettering
            xt = s * (hw + 0.0035)
            xf = s * (hw + (0.015 if sp["flutes"] else 0.0035))      # lettering sits on top of the flutes
            zt = (sp["bands"][-1][1] + sp["louvres"][0][2] - sp["louvres"][0][3] / 2) / 2
            side_text(ext, "भारतीय रेल", 0.3, sp["text_m"], xf, -s * 2.4, zt, s, deva=True)
            side_text(ext, "INDIAN RAILWAYS", 0.21, sp["text_m"], xf, s * 2.6, zt, s)
            for e in (1, -1):
                yn = e * (sp["door"][0] - 0.72)
                side_text(ext, sp["number"], 0.17, sp["text_m"], xt, yn, sp["bands"][0][0] - 0.22, s)
                side_text(ext, sp["cls"], 0.12, sp["text_m"], xt, yn, sp["bands"][0][0] - 0.42, s)
                side_text(ext, "LIFT", 0.045, "AB_White", xt, e * (sp["bogie_c"] / 2 + 1.9), sp["ZB"] + 0.1, s)
            sl.weather_side(self.weather, s, hw, -hl + r, hl - r, sp["ZB"], sp["ZC"] - 0.03, seed=len(sp["name"]))

    # ------------------------------------------------------------ ends
    def ends(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext = self.ext
        for e in (1, -1):
            yb = e * hl
            # buffer beam, coupler, buffers, hoses, rail guard
            ext.rbox(sp["beam"], (-1.5, 1.5), sorted((yb - e * 0.02, yb + e * 0.14)), (0.86, sp["ZB"] + 0.02), r=0.02)
            ext.rbox("AB_PaintBlack", (-1.5, 1.5), sorted((yb + e * 0.14, yb + e * 0.15)), (0.86, 0.92), r=0.004, seg=1)
            sl.cbc(ext, yb + e * 0.14, e, e * (sp["LB"] / 2 - 0.02))
            sl.side_buffers(ext, yb + e * 0.14, e, e * sp["LB"] / 2)
            sl.hoses(ext, yb + e * 0.14, e)
            sl.cowcatcher(ext, yb + e * 0.1, e)
            for k in range(9):
                x = -1.2 + k * 0.3
                ext.cyl("AB_SteelDark", (x, yb + e * 0.14, 1.16), (x, yb + e * 0.15, 1.16), 0.014, seg=6)
            # headlamp housing on the cab roof front
            zh = sp["headlamp_z"]
            yh = self.fy(zh, e)
            ext.rbox("AB_BlackGloss", (-0.26, 0.26), sorted((yh - e * 0.28, yh + e * 0.05)), (zh - 0.02, zh + 0.2), r=0.05, seg=2)
            for x in (-0.11, 0.11):
                ext.lathe("AB_Steel", (x, yh + e * 0.05, zh + 0.09), (0, e, 0), [(0.0, 0.03), (0.012, 0.06), (0.02, 0.08)], seg=20, closed=False)
                ext.cyl("AB_Headlamp", (x, yh + e * 0.052, zh + 0.09), (x, yh + e * 0.056, zh + 0.09), 0.035, seg=14)
            self.glass.face("AB_GlassCab", [(-0.22, yh + e * 0.072, zh + 0.0), (0.22, yh + e * 0.072, zh + 0.0), (0.22, yh + e * 0.072, zh + 0.18), (-0.22, yh + e * 0.072, zh + 0.18)])
            # marker / tail lamp clusters, number plate, handrail, lamp irons
            for mx, mz in sp["markers"]:
                for s in (1, -1):
                    ym = self.fy(mz, e)
                    ext.rbox("AB_BlackGloss", (s * mx - 0.14, s * mx + 0.14), sorted((ym - e * 0.03, ym + e * 0.03)), (mz - 0.08, mz + 0.08), r=0.02)
                    ext.cyl("AB_Headlamp", (s * mx - 0.06, ym + e * 0.03, mz), (s * mx - 0.06, ym + e * 0.036, mz), 0.045, seg=14)
                    ext.cyl("AB_RedLamp", (s * mx + 0.06, ym + e * 0.03, mz), (s * mx + 0.06, ym + e * 0.036, mz), 0.045, seg=14)
            zn = sp["bands"][-1][1] + 0.14
            front_text(ext, sp["number"], 0.14, sp["text_m"], 0.0, self.fy(zn, e) + e * 0.004, zn, facing=e)
            front_text(ext, sp["cls"], 0.1, sp["text_m"], 0.0, self.fy(sp["bands"][0][0] - 0.14, e) + e * 0.004, sp["bands"][0][0] - 0.14, facing=e)
            zr = sp["wind"][0][2] - 0.1
            ext.tube("AB_Steel", [(x, self.fy(zr, e) + e * (0.05 if abs(x) < 1.0 else 0.0), zr) for x in (-1.05, -0.98, 0.0, 0.98, 1.05)], 0.012, seg=8)
            for s in (1, -1):
                ext.tube("AB_Steel", [(s * 1.3, yb + e * 0.14, 1.25), (s * 1.3, yb + e * 0.2, 1.3), (s * 1.3, yb + e * 0.2, 2.2), (s * 1.3, self.fy(2.25, e), 2.25)], 0.014, seg=8)
                ext.rbox("AB_SteelDark", sorted((s * 0.7, s * 1.25)), sorted((yb + e * 0.14, yb + e * 0.36)), (1.2, 1.23), r=0.004, seg=1)
            # sun visors over the windshields
            for xc, w, z0, z1 in sp["wind"]:
                yv = self.fy(z1 + 0.04, e)
                ext.rbox("AB_Black", (xc - w / 2 - 0.03, xc + w / 2 + 0.03), sorted((yv, yv + e * 0.14)), (z1 + 0.03, z1 + 0.05), r=0.006, seg=1)
            # horns
            for x in (-0.6, 0.6):
                ext.cyl("AB_Black", (x, e * (hl - 1.6), sp["ROOF"] + 0.1), (x, e * (hl - 1.25), sp["ROOF"] + 0.12), 0.03, seg=10, r1=0.075)
            wq = self.weather
            wq.quad("AB_DirtBand", [(-1.2, yb + e * 0.003 + e * 0.0, sp["ZB"]), (1.2, yb + e * 0.003, sp["ZB"]), (1.2, self.fy(sp["ZB"] + 0.7, e) + e * 0.004, sp["ZB"] + 0.7), (-1.2, self.fy(sp["ZB"] + 0.7, e) + e * 0.004, sp["ZB"] + 0.7)])

    # ------------------------------------------------------------ roof and underframe
    def roof_under(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        ext = self.ext
        top = sp["ROOF"]
        cb = sp["cab_back"]
        for y0, y1 in ((-cb + 0.4, -1.9), (-1.5, 1.5), (1.9, cb - 0.4)):
            ext.rbox("AB_RoofDark", (-1.1, 1.1), (y0, y1), (top - 0.02, top + 0.035), r=0.02)
            for k in range(int((y1 - y0) / 0.3)):
                y = y0 + 0.14 + k * 0.3
                for xr in ((-0.95, -0.5), (0.5, 0.95)):
                    ext.rbox("AB_Under", xr, (y, y + 0.1), (top + 0.035, top + 0.045), r=0.003, seg=1)
        for y in (-2.6, -1.0, 0.0, 1.0, 2.6):
            sl.insulator(ext, (0, y, top + 0.03), 0.26)
        yp = [p[0] for p in sp["pantos"]]
        ext.tube("AB_Steel", [(0, min(yp), top + 0.27), (0, max(yp), top + 0.27)], 0.02, seg=8)
        ext.rbox("AB_SteelDark", (-0.3, 0.3), (-0.6, 0.6), (top + 0.03, top + 0.36), r=0.04)
        sl.insulator(ext, (0, 0.0, top + 0.36), 0.18, r=0.055)
        for y in (2.0, -2.4):
            for k in range(3):
                sl.insulator(ext, (0.72, y + k * 0.2, top + 0.03), 0.22 - k * 0.03, r=0.04, sheds=3, m="AB_Under")
        for s in (1, -1):
            ext.rbox("AB_RoofDark", sorted((s * 1.14, s * 1.2)), (-cb + 0.3, cb - 0.3), (top - 0.03, top + 0.04), r=0.01, seg=1)
        # underframe: sole bars, transformer, reservoirs, battery and equipment boxes, piping
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * 1.3, s * 1.5)), (-hl, hl), (0.96, sp["ZB"]), r=0.02)
            for zz, rr, m in ((1.08, 0.019, "AB_SteelDark"), (1.02, 0.013, "AB_Black")):
                ext.tube(m, [(s * 1.52, -hl + 0.2, zz), (s * 1.52, hl - 0.2, zz)], rr, seg=6)
            ext.cyl("AB_SteelDark", (s * 1.2, -2.3, 0.78), (s * 1.2, -0.6, 0.78), 0.19, seg=22)
            ext.sphere("AB_SteelDark", (s * 1.2, -2.3, 0.78), 0.19, seg=22, rings=8)
            ext.sphere("AB_SteelDark", (s * 1.2, -0.6, 0.78), 0.19, seg=22, rings=8)
            ext.rbox("AB_Under", sorted((s * 0.98, s * 1.44)), (0.3, 2.3), (0.58, 0.98), r=0.03)
            for k in range(4):
                y = 0.42 + k * 0.48
                ext.rbox("AB_SteelDark", sorted((s * 1.435, s * 1.455)), (y, y + 0.36), (0.66, 0.92), r=0.005, seg=1)
        gap = sp["bogie_c"] / 2 - max(sp["axles"]) - 1.0
        ext.rbox("AB_Under", (-1.05, 1.05), (-gap, gap), (0.48, 1.0), r=0.06, seg=2)
        for k in range(int(gap * 4)):
            y = -gap + 0.1 + k * 0.5
            ext.rbox("AB_SteelDark", (-1.1, 1.1), (y, y + 0.05), (0.54, 0.96), r=0.01, seg=1)

    def interior(self):
        sp, hl, hw = self.sp, self.hl, self.hw
        zfl, top = sp["ZFL"], sp["ROOF"] - self.T
        for e in (1, -1):
            sl.cab_fittings(self.inn, self.col, e, e * (hl - 0.05), e * sp["cab_back"], zfl, hw, top)
        cb = sp["cab_back"]
        self.inn.box("AB_Floor", (-hw + 0.045, hw - 0.045), (-cb, cb), (zfl - 0.04, zfl))
        n = int((2 * cb - 0.8) / 3.0)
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
        self.doors = []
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
        for i, (yp, d) in enumerate(sp["pantos"]):
            sl.pantograph(f"{self.name}_Panto{'F' if yp > 0 else 'R'}", self.c, self.root, yp, d, sp["ROOF"])
        for yb in (sp["bogie_c"] / 2, -sp["bogie_c"] / 2):
            sl.loco_bogie_n(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, sp["axles"], parent=self.root)
        return self.root


def build(name, parent_coll):
    return ElecLoco(SPECS[name], parent_coll).build()
