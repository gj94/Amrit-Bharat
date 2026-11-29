"""Diesel hood-unit locomotives built from a spec: WDM-3A, WDM-3D (Alco/DLW), WDP-4, WDP-4B, WDP-4D (EMD/DLW).

A loco is a deck (frame + walkways) carrying sections laid out along Y: 'hood' (engine
doors), 'rad' (radiator with grilles and roof fans), 'nose' (short hood) and 'cab'.
+Y is the short-hood / No.1 cab end.
"""
import math
from mathutils import Vector
from ablib import (MB, UVQuads, coll, empty, set_parent, boolean_diff, assign_materials,
                   smooth_by_angle, side_text, front_text, rrect, plane_x, plane_y)
import stocklib as sl

EMD_DOCS = dict(
    official=["Length over buffer beams 19,964 mm", "Length overall 21,244 mm", "Width 3,127 mm", "Height 4,201 mm",
              "Wheel diameter 1,092 mm", "HTSC three-axle bogies", "EMD 16-710G3B engine", "Fuel 5,000-6,100 L"],
    estimated=["Bogie centres 13,300 mm", "Bogie axle spacing 1,850 + 1,850 mm", "Hood width 2,300 mm, cab width 3,100 mm",
               "Lengths of nose, cab, hood and radiator sections; door, grille and fan layout (from photographs)"],
    sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WDP-4",
             "https://ser.indianrailways.gov.in/cris/uploads/files/1458887185017-LocoParameter.htm"])


def emd(name, number, cls, title, notes, wide, dual, weight, speed):
    hl = 9.982
    secs = []
    if wide:
        secs += [dict(k="nose", y0=8.75, y1=9.62, w=2.5, top=2.9), dict(k="cab", y0=6.55, y1=8.75, w=3.1, top=4.12, front="wide")]
    else:
        secs += [dict(k="nose", y0=8.2, y1=9.62, w=2.2, top=3.3), dict(k="cab", y0=6.35, y1=8.2, w=3.0, top=4.12, front="flank")]
    y_cab = secs[-1]["y0"]
    y_end = -7.45 if dual else -9.62
    secs += [dict(k="hood", y0=y_end + 3.0, y1=y_cab, w=2.3, top=4.02, dbr=True),
             dict(k="rad", y0=y_end, y1=y_end + 3.0, w=2.3, top=4.02, flare=3.0, fans=3)]
    if dual:
        secs += [dict(k="cab", y0=-9.62, y1=-7.45, w=3.1, top=4.12, front="wide", rear=True)]
    return dict(name=name, number=number, cls=cls, L=19.964, LB=21.244, W=3.127, deck=1.62, bogie_c=13.3,
                axles_f=(-1.85, 0.0, 1.85), axles_r=(-1.85, 0.0, 1.85), sections=secs,
                body="AB_PaintBlue", band=(2.3, 2.9, "AB_PaintWhite"), lines="AB_LocoRed", roof="AB_PaintGrey",
                text_m="AB_LocoRed", tank=(2.5, 2.6),
                docs=dict(title=title, notes=notes, sources=EMD_DOCS["sources"], estimated=EMD_DOCS["estimated"],
                          official=EMD_DOCS["official"] + [f"Weight {weight}", f"Max speed {speed}"]))


SPECS = {
    "WDM3A": dict(
        name="WDM3A", number="14077", cls="WDM 3A", L=15.862, LB=17.132, W=2.9, deck=1.6, bogie_c=10.516,
        axles_f=(-2.108, 0.0, 1.702), axles_r=(-1.702, 0.0, 2.108),
        sections=[dict(k="nose", y0=5.75, y1=7.5, w=2.0, top=3.86), dict(k="cab", y0=3.85, y1=5.75, w=2.9, top=4.06, front="flank"),
                  dict(k="hood", y0=-5.6, y1=3.85, w=2.0, top=3.92), dict(k="rad", y0=-7.5, y1=-5.6, w=2.0, top=3.92, fans=1)],
        body="AB_LocoRed", band=(2.25, 2.75, "AB_PaintYellow"), lines="AB_Cream", roof="AB_RoofDark", text_m="AB_LocoRed", tank=(1.9, 2.3),
        docs=dict(title="WDM-3A mixed-traffic diesel locomotive (Alco 251, Co-Co)",
                  official=["Length over couplers 17,132 mm", "Length over buffer beams 15,862 mm", "Width 2,900 mm", "Height 4,185 mm",
                            "Bogie pivot centres 10,516 mm", "Asymmetric trimount bogie, axle spacing 1,702 + 2,108 mm",
                            "Wheel diameter 1,092 mm", "Weight 112.8 t, axle load 18.8 t", "Fuel 5,000 L", "Max speed 120 km/h",
                            "Built or rebuilt by BLW/PLW 1994-2015"],
                  estimated=["Hood width 2,000 mm", "Lengths of short hood, cab, long hood and radiator",
                             "Engine door, grille, handrail and lamp layout (from photographs)"],
                  sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WDM-3A"],
                  notes="Livery: red with a yellow band and cream lining, one of several shed schemes this class carries. "
                        "Square short hood, as on most of the class. 14077 is within the WDM-3A number range.")),
    "WDM3D": dict(
        name="WDM3D", number="11210", cls="WDM 3D", L=17.35, LB=18.632, W=2.95, deck=1.62, bogie_c=11.45,
        axles_f=(-1.9, 0.0, 1.9), axles_r=(-1.9, 0.0, 1.9),
        sections=[dict(k="nose", y0=6.35, y1=8.25, w=2.1, top=4.0), dict(k="cab", y0=4.35, y1=6.35, w=2.95, top=4.22, front="flank"),
                  dict(k="hood", y0=-6.2, y1=4.35, w=2.1, top=4.08), dict(k="rad", y0=-8.25, y1=-6.2, w=2.1, top=4.08, fans=1)],
        body="AB_Orange", band=(2.3, 2.8, "AB_Cream"), lines="AB_PaintNavy", roof="AB_RoofDark", text_m="AB_PaintNavy", tank=(2.4, 2.4),
        docs=dict(title="WDM-3D mixed-traffic diesel locomotive (Alco 251, Co-Co)",
                  official=["Length over couplers 18,632 mm", "Length over buffer beams 17,350 mm", "Width 2,950 mm", "Height 4,340 mm",
                            "Bogie pivot centres 11,450 mm", "HAHS bogie, axle spacing 1,900 mm", "Wheel diameter 1,092 mm",
                            "Weight 117 t, axle load 19.5 t", "Fuel 6,000 L", "Max speed 120 km/h", "Built by BLW/PLW 2003-2016"],
                  estimated=["Hood width 2,100 mm", "Lengths of short hood, cab, long hood and radiator",
                             "Engine door, grille, handrail and lamp layout (from photographs)"],
                  sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WDM-3D"],
                  notes="Livery: orange with a cream band and dark blue lining, one of several schemes seen on the class. "
                        "11210 is within the WDM-3D number range.")),
    "WDP4": emd("WDP4", "20033", "WDP 4", "WDP-4 passenger diesel locomotive (EMD GT46PAC, original narrow cab)",
                "Original single-cab body with the narrow EMD cab and short hood; these run long hood leading. "
                "Livery: blue with a white band and red lining. The first units are Bo1-1Bo; the model has six powered-looking axles.",
                False, False, "115.8 t", "160 km/h"),
    "WDP4B": emd("WDP4B", "40042", "WDP 4B", "WDP-4B passenger diesel locomotive (EMD GT46PACe, wide cab)",
                 "Single wide 'piggy-face' cab. Livery: blue with a white band and red lining.", True, False, "117 t", "130 km/h"),
    "WDP4D": emd("WDP4D", "40106", "WDP 4D", "WDP-4D passenger diesel locomotive (EMD JT46PACe, dual cab)",
                 "Dual-cab body: a second, flat-fronted cab at the radiator end. Livery: blue with a white band and red lining. "
                 "No separate published length was found for the dual-cab body, so the WDP-4 frame length is used.",
                 True, True, "123 t", "135 km/h"),
}


class DieselLoco:
    def __init__(self, sp, parent_coll):
        self.sp = sp
        n = self.name = "IR_" + sp["name"]
        self.c = coll(n, parent_coll)
        self.root = empty(n, (0, 0, 0), self.c)
        self.ext, self.dec, self.inn = MB(n + "_Exterior"), MB(n + "_Decals"), MB(n + "_Interior")
        self.glass, self.col = MB(n + "_Glass"), MB(n + "_Collision-colonly")
        self.weather = UVQuads(n + "_Weathering")
        self.hl, self.hw, self.zd = sp["L"] / 2, sp["W"] / 2, sp["deck"]
        self.shells = []

    def band_m(self, z):
        b0, b1, m = self.sp["band"]
        if b0 <= z < b1:
            return m
        if b0 - 0.1 <= z < b0 - 0.05 or b1 + 0.05 <= z < b1 + 0.1:
            return self.sp["lines"]
        return self.sp["body"]

    def zlevels(self, top):
        b0, b1, _ = self.sp["band"]
        return [z for z in (self.zd, b0 - 0.1, b0 - 0.05, b0, b1, b1 + 0.05, b1 + 0.1, top - 0.28, top) if z <= top]

    def box_shell(self, sec, t=0.0, name=""):
        """Section body: silhouette with vertices at the livery levels, lofted across its width."""
        zs = self.zlevels(sec["top"])
        sil = [(sec["y0"], z) for z in zs] + [(sec["y1"], z) for z in reversed(zs)]
        o = sl.loft_body(f"{self.name}_{name or sec['k']}{len(self.shells)}", self.c, sil, sec["w"], sec["top"] - 0.28,
                         corner_r=0.06, end_depth=0.3, nx=5, nse=2.2, t=t)
        return o

    def paint(self, o, sec, inside=False):
        top, y0, y1 = sec["top"], sec["y0"], sec["y1"]
        sp = self.sp

        def mat(c, n):
            if inside:
                d = Vector((c.x, (c.y - (y0 + y1) / 2) * 1.2, c.z - 2.9))
                if abs(n.x) < 0.5 and abs(n.y) < 0.5 and abs(n.z) < 0.5:
                    return "AB_Black"
                if n.dot(d) < 0:
                    return "AB_CabWall"
            if n.z > 0.45 and c.z > top - 0.3:
                return sp["roof"]
            if n.z < -0.9:
                return "AB_Under"
            if abs(n.x) > 0.9:
                return sp["body"]          # each flat side is one face: its bands are decals (below)
            return self.band_m(c.z)
        assign_materials(o, mat)
        smooth_by_angle(o, 32)
        b0, b1, bm = sp["band"]
        for s in (1, -1):
            P = plane_x(s * (sec["w"] / 2 + 0.002))
            for z0, z1, m in ((b0, b1, bm), (b0 - 0.1, b0 - 0.05, sp["lines"]), (b1 + 0.05, b1 + 0.1, sp["lines"])):
                if z1 < top - 0.25:
                    pts = [(y0 + 0.06, z0), (y1 - 0.06, z0), (y1 - 0.06, z1), (y0 + 0.06, z1)]
                    self.dec.decal(m, pts if s > 0 else pts[::-1], P, 0.0)

    # ------------------------------------------------------------ sections
    def hood(self, sec):
        ext, zd = self.ext, self.zd
        o = self.box_shell(sec)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        n = max(1, int((y1 - y0) / 0.78))
        dw = (y1 - y0 - 0.2) / n
        for s in (1, -1):
            for k in range(n):
                a = y0 + 0.1 + k * dw
                # engine-room door: raised panel, hinges, latch; alternate doors carry a louvre
                for z0, z1 in ((zd + 0.12, 2.2), (2.95, top - 0.42)):
                    ext.frame(self.band_m((z0 + z1) / 2), rrect(dw - 0.05, z1 - z0, 0.03, 3, a + dw / 2, (z0 + z1) / 2),
                              rrect(dw - 0.11, z1 - z0 - 0.06, 0.02, 3, a + dw / 2, (z0 + z1) / 2), plane_x(0), s * hw, s * (hw + 0.008))
                ext.box("AB_Black", sorted((s * (hw - 0.001), s * (hw + 0.0015))), (a - 0.003, a + 0.003), (zd + 0.1, top - 0.4))
                for zz in (zd + 0.35, 2.05, 3.3):
                    ext.rbox("AB_SteelDark", sorted((s * hw, s * (hw + 0.016))), (a + 0.03, a + 0.075), (zz, zz + 0.1), r=0.004, seg=1)
                ext.rbox("AB_Steel", sorted((s * hw, s * (hw + 0.03))), (a + dw - 0.12, a + dw - 0.09), (1.95, 2.15), r=0.006, seg=1)
                if k % 2 == 0:
                    sl.louvre(ext, s, hw, a + dw / 2, dw - 0.18, 3.25, 0.4, frame_m="AB_SteelDark", proud=0.014)
            sl.bolt_row(ext, s, hw, y0 + 0.1, y1 - 0.1, top - 0.36, step=0.2, m="AB_SteelDark")
            sl.weather_side(self.weather, s, hw, y0 + 0.08, y1 - 0.08, zd + 0.02, top - 0.4, seed=int(abs(y0) * 7), n=10, band=0.55)
        # roof: hatches, exhaust stack, lifting lugs
        for k in range(int((y1 - y0) / 1.6)):
            a = y0 + 0.3 + k * 1.6
            ext.rbox("AB_RoofDark", (-hw + 0.25, hw - 0.25), (a, a + 1.2), (top - 0.01, top + 0.035), r=0.02)
            for x in (-hw + 0.32, hw - 0.4):
                ext.rbox("AB_SteelDark", (x, x + 0.08), (a + 0.5, a + 0.7), (top + 0.035, top + 0.06), r=0.006, seg=1)
        ym = (y0 + y1) / 2
        ext.rbox("AB_Under", (-0.28, 0.28), (ym - 0.45, ym + 0.45), (top, top + 0.2), r=0.04)
        ext.box("AB_Black", (-0.2, 0.2), (ym - 0.37, ym + 0.37), (top + 0.2, top + 0.202))
        if sec.get("dbr"):
            # dynamic-brake grid blister behind the cab, with side intakes and a roof fan
            ya = y1 - 2.2
            ext.rbox(self.sp["roof"], (-hw - 0.05, hw + 0.05), (ya, y1 - 0.15), (top - 0.5, top + 0.1), r=0.06, seg=2)
            for s in (1, -1):
                sl.louvre(ext, s, hw + 0.05, (ya + y1 - 0.15) / 2, 1.7, top - 0.2, 0.42, frame_m="AB_SteelDark", pitch=0.045)
            self.fan(0.0, (ya + y1 - 0.15) / 2, top + 0.1, 0.55)

    def fan(self, x, y, z, r):
        ext = self.ext
        ext.lathe("AB_SteelDark", (x, y, z), (0, 0, 1), [(0.0, r), (0.07, r), (0.07, r + 0.035), (0.0, r + 0.035)], seg=28)
        ext.cyl("AB_Black", (x, y, z), (x, y, z + 0.005), r, seg=28)
        ext.cyl("AB_SteelDark", (x, y, z), (x, y, z + 0.06), r * 0.22, seg=12)
        for k in range(8):
            a = math.radians(45 * k)
            ext.tube("AB_Under", [(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a), z + 0.035),
                                  (x + r * 0.95 * math.cos(a + 0.5), y + r * 0.95 * math.sin(a + 0.5), z + 0.035)], 0.035, seg=4)
        for k in range(4):
            a = math.radians(45 * k)
            ext.tube("AB_Steel", [(x - r * math.cos(a), y - r * math.sin(a), z + 0.075), (x + r * math.cos(a), y + r * math.sin(a), z + 0.075)], 0.006, seg=4, caps=False)

    def rad(self, sec):
        ext, zd = self.ext, self.zd
        o = self.box_shell(sec)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        L = y1 - y0
        fl = sec.get("flare")
        if fl:
            # EMD radiator: wider upper section overhanging the walkways, intake grilles on both sides
            f = dict(sec, w=fl, top=top + 0.12)
            sil = [(y0, top - 0.75), (y0, top + 0.12), (y1, top + 0.12), (y1, top - 0.75), (y1 - 0.35, top - 1.0), (y0 + 0.2, top - 1.0)]
            fo = sl.loft_body(f"{self.name}_radtop{len(self.shells)}", self.c, sil, fl, top - 0.16, corner_r=0.05, end_depth=0.2, nx=4, t=0.0)
            assign_materials(fo, lambda c, n: self.sp["roof"] if n.z > 0.5 else self.sp["body"])
            smooth_by_angle(fo, 32)
            self.shells.append(fo)
            for s in (1, -1):
                sl.louvre(ext, s, fl / 2, (y0 + y1) / 2, L - 0.4, top - 0.3, 0.62, frame_m="AB_SteelDark", pitch=0.04)
            top += 0.12
        for s in (1, -1):
            sl.louvre(ext, s, hw, (y0 + y1) / 2, L - 0.3, 2.75 if not fl else 2.35, 1.5 if not fl else 1.0, frame_m="AB_SteelDark", pitch=0.05)
            for k in range(1, 4):
                yy = y0 + 0.15 + k * (L - 0.3) / 4
                ext.rbox("AB_SteelDark", sorted((s * hw, s * (hw + 0.022))), (yy - 0.012, yy + 0.012), (1.98 if not fl else 1.85, 3.52 if not fl else 2.85), r=0.004, seg=1)
        nf = sec.get("fans", 1)
        r = min(0.62, (L / nf - 0.12) / 2, sec.get("flare", sec["w"]) / 2 - 0.2)
        for k in range(nf):
            self.fan(0.0, y0 + L * (k + 0.5) / nf, top, r)

    def nose(self, sec):
        ext, zd = self.ext, self.zd
        o = self.box_shell(sec)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        for s in (1, -1):
            for k in range(2):
                a = y0 + 0.08 + k * (y1 - y0 - 0.16) / 2
                w = (y1 - y0 - 0.16) / 2
                ext.frame(self.sp["body"], rrect(w - 0.05, top - zd - 0.5, 0.03, 3, a + w / 2, (zd + top) / 2 - 0.05),
                          rrect(w - 0.11, top - zd - 0.56, 0.02, 3, a + w / 2, (zd + top) / 2 - 0.05), plane_x(0), s * hw, s * (hw + 0.008))
                ext.rbox("AB_Steel", sorted((s * hw, s * (hw + 0.03))), (a + w - 0.12, a + w - 0.09), (zd + 0.75, zd + 0.95), r=0.006, seg=1)
        # sand filler lids and a front access door with a number board above
        ext.frame(self.sp["body"], rrect(0.7, top - zd - 0.45, 0.04, 3, 0, (zd + top) / 2 - 0.08), rrect(0.64, top - zd - 0.51, 0.03, 3, 0, (zd + top) / 2 - 0.08),
                  plane_y(0), y1 - 0.062, y1 - 0.05)
        for s in (1, -1):
            ext.cyl("AB_SteelDark", (s * (hw - 0.25), y1 - 0.4, top), (s * (hw - 0.25), y1 - 0.4, top + 0.03), 0.08, seg=14)

    def cab(self, sec):
        sp, ext, zd, T = self.sp, self.ext, self.zd, 0.04
        e = -1 if sec.get("rear") else 1
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        o = self.box_shell(sec, t=T, name="CabShell")
        cut = MB(self.name + "_cut")
        yf = y1 if e > 0 else y0          # the driving end wall
        yb = y0 if e > 0 else y1
        wide = sec["front"] == "wide"
        hood_hw = 1.18
        panes = [(-0.72, 1.2, 2.98, 3.72), (0.72, 1.2, 2.98, 3.72)] if wide else \
                [(-(hood_hw + (hw - hood_hw) / 2) - 0.05, hw - hood_hw - 0.12, 2.9, 3.7), ((hood_hw + (hw - hood_hw) / 2) + 0.05, hw - hood_hw - 0.12, 2.9, 3.7)]
        rear_p = [(-(hood_hw + (hw - hood_hw) / 2) - 0.05, hw - hood_hw - 0.12, 2.9, 3.7), ((hood_hw + (hw - hood_hw) / 2) + 0.05, hw - hood_hw - 0.12, 2.9, 3.7)]
        for yw, pl in ((yf, panes), (yb, rear_p)):
            for xc, w, z0, z1 in pl:
                r = rrect(w, z1 - z0, 0.06, 4, xc, (z0 + z1) / 2)
                cut.prism("AB_Black", r, plane_y(0), yw - 0.15, yw + 0.15)
                ys = yw - (0.02 if yw > (y0 + y1) / 2 else -0.02)
                self.glass.face("AB_GlassCab", [(x, ys, z) for x, z in r])
                d = 1 if yw > (y0 + y1) / 2 else -1
                ext.frame("AB_Rubber", rrect(w + 0.08, z1 - z0 + 0.08, 0.09, 4, xc, (z0 + z1) / 2), r, plane_y(0), yw - d * 0.002, yw + d * 0.012)
                if yw == yf:
                    ext.tube("AB_Black", [(xc - 0.2, yw + d * 0.02, z0 + 0.04), (xc + 0.12, yw + d * 0.02, z1 - 0.1)], 0.009, seg=6)
        ym = (y0 + y1) / 2
        for s in (1, -1):
            r = rrect(1.0, 0.7, 0.06, 4, ym, 3.3)
            cut.prism("AB_Black", r, plane_x(0), s * (hw - T - 0.1), s * (hw + 0.1))
            self.glass.face("AB_GlassCab", [(s * (hw - T / 2), y, z) for y, z in r])
            ext.frame("AB_Alu", rrect(1.08, 0.78, 0.09, 4, ym, 3.3), r, plane_x(0), s * hw, s * (hw + 0.014))
            ext.box("AB_Alu", sorted((s * (hw - 0.02), s * (hw + 0.012))), (ym - 0.015, ym + 0.015), (2.95, 3.65))
            # armrest, number and class under the window
            ext.rbox("AB_Black", sorted((s * hw, s * (hw + 0.05))), (ym - 0.45, ym + 0.45), (2.9, 2.94), r=0.01, seg=1)
            side_text(ext, sp["number"], 0.2, sp["text_m"], s * (hw + 0.003), ym, 2.6, s)
            side_text(ext, sp["cls"], 0.12, sp["text_m"], s * (hw + 0.003), ym, 2.4, s)
        boolean_diff(o, cut.finish(self.c))
        self.paint(o, sec, inside=True)
        self.shells.append(o)
        # doors onto the walkways (drawn panels with a window), grab rails
        for yw in ((yb,) if wide else (yf, yb)):
            d = 1 if yw > ym else -1
            for s in (1, -1):
                xc = s * (hw - 0.42)
                if not wide or True:
                    ext.frame(sp["body"], rrect(0.62, 1.95, 0.04, 3, xc, zd + 1.02), rrect(0.56, 1.89, 0.03, 3, xc, zd + 1.02), plane_y(0), yw - d * 0.002, yw + d * 0.012)
                    ext.rbox("AB_Steel", (xc - s * 0.22 - 0.012, xc - s * 0.22 + 0.012), sorted((yw, yw + d * 0.04)), (zd + 0.9, zd + 1.1), r=0.006, seg=1)
        if wide:
            # wide-cab front: lower face carries the band, a nose door and the ditch lights
            for s in (1, -1):
                ext.rbox("AB_BlackGloss", (s * 0.95 - 0.1, s * 0.95 + 0.1), sorted((yf, yf + e * 0.05)), (2.1, 2.3), r=0.02)
                ext.cyl("AB_Headlamp", (s * 0.95, yf + e * 0.05, 2.2), (s * 0.95, yf + e * 0.056, 2.2), 0.06, seg=14)
        # roof: headlamp box, horns, AC unit, antenna
        ext.rbox("AB_BlackGloss", (-0.27, 0.27), sorted((yf - e * 0.25, yf + e * 0.04)), (top - 0.12, top + 0.1), r=0.04, seg=2)
        for x in (-0.11, 0.11):
            ext.lathe("AB_Steel", (x, yf + e * 0.04, top - 0.01), (0, e, 0), [(0.0, 0.03), (0.012, 0.06), (0.02, 0.08)], seg=18, closed=False)
            ext.cyl("AB_Headlamp", (x, yf + e * 0.042, top - 0.01), (x, yf + e * 0.046, top - 0.01), 0.035, seg=14)
        ext.rbox(sp["roof"], (-0.6, 0.6), (ym - 0.45, ym + 0.45), (top, top + 0.16), r=0.03, seg=2)
        for x in (-0.75, 0.75):
            ext.cyl("AB_Black", (x, ym, top + 0.08), (x, ym + e * 0.4, top + 0.1), 0.03, seg=10, r1=0.08)
        front_text(ext, sp["number"], 0.16, "AB_White", 0.0, yf + e * 0.045, top - 0.01 - 0.0, facing=e) if False else None
        # interior
        sl.cab_fittings(self.inn, self.col, e, yf - e * 0.02, yb + e * 0.03, zd, hw, top - T, desk_w=hw - 0.5)

    # ------------------------------------------------------------ deck, ends, underframe
    def deck_and_ends(self):
        sp, ext, hl, hw, zd = self.sp, self.ext, self.hl, self.hw, self.zd
        ext.rbox("AB_Under", (-hw, hw), (-hl, hl), (zd - 0.2, zd), r=0.015, seg=1)
        ext.box("AB_SteelDark", (-hw + 0.02, hw - 0.02), (-hl + 0.02, hl - 0.02), (zd, zd + 0.004))
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * (hw - 0.22), s * hw)), (-hl, hl), (zd - 0.42, zd - 0.2), r=0.02)
            ext.box(sp["band"][2], sorted((s * hw, s * (hw + 0.002))), (-hl + 0.05, hl - 0.05), (zd - 0.16, zd - 0.05))
            sl.bolt_row(ext, s, hw, -hl + 0.3, hl - 0.3, zd - 0.3, m="AB_SteelDark")
            # walkway handrail: stanchions with a top rail, broken at the cabs
            cabs = [(c["y0"] - 0.05, c["y1"] + 0.05) for c in sp["sections"] if c["k"] == "cab"]
            y = -hl + 0.12
            run = []
            while y <= hl - 0.1:
                if any(a < y < b for a, b in cabs):
                    if len(run) > 1:
                        ext.tube("AB_PaintYellow" if False else "AB_Steel", [(s * (hw - 0.04), p, zd + 1.0) for p in (run[0], run[-1])], 0.016, seg=8)
                    run = []
                else:
                    ext.cyl("AB_Steel", (s * (hw - 0.04), y, zd), (s * (hw - 0.04), y, zd + 1.0), 0.014, seg=8)
                    run.append(y)
                y += 1.1
            if len(run) > 1:
                ext.tube("AB_Steel", [(s * (hw - 0.04), p, zd + 1.0) for p in (run[0], run[-1])], 0.016, seg=8)
        for e in (1, -1):
            yb = e * hl
            ext.rbox("AB_BufferRed", (-hw, hw), sorted((yb - e * 0.02, yb + e * 0.14)), (0.9, zd - 0.2), r=0.02)
            sl.cbc(ext, yb + e * 0.14, e, e * (sp["LB"] / 2 - 0.02))
            sl.side_buffers(ext, yb + e * 0.14, e, e * sp["LB"] / 2)
            sl.hoses(ext, yb + e * 0.14, e)
            sl.cowcatcher(ext, yb + e * 0.1, e, hw=hw - 0.15)
            # end railing, steps at the four corners, uncoupling levers
            ext.tube("AB_Steel", [(-hw + 0.04, yb - e * 0.05, zd), (-hw + 0.04, yb - e * 0.05, zd + 1.0), (-0.45, yb - e * 0.05, zd + 1.0), (-0.45, yb - e * 0.05, zd)], 0.016, seg=8)
            ext.tube("AB_Steel", [(hw - 0.04, yb - e * 0.05, zd), (hw - 0.04, yb - e * 0.05, zd + 1.0), (0.45, yb - e * 0.05, zd + 1.0), (0.45, yb - e * 0.05, zd)], 0.016, seg=8)
            for s in (1, -1):
                for z in (0.5, 0.86, 1.22):
                    ext.rbox("AB_SteelDark", sorted((s * (hw - 0.02), s * (hw - 0.4))), sorted((yb - e * 0.75, yb - e * 0.25)), (z - 0.03, z), r=0.006, seg=1)
                for yy in (yb - e * 0.75, yb - e * 0.25):
                    ext.rbox("AB_Under", sorted((s * (hw - 0.02), s * (hw - 0.05))), (yy - 0.015, yy + 0.015), (0.44, zd - 0.2), r=0.004, seg=1)
                ext.tube("AB_Steel", [(s * 1.25, yb + e * 0.15, 1.2), (s * 0.4, yb + e * 0.2, 1.22), (s * 0.3, yb + e * 0.26, 1.12)], 0.012, seg=6)
            ext.rbox("AB_Black", (-0.42, 0.42), sorted((yb + e * 0.14, yb + e * 0.15)), (1.3, 1.44), r=0.005, seg=1)
            front_text(ext, sp["number"], 0.1, "AB_White", 0.0, yb + e * 0.152, 1.37, facing=e)
        # fuel tank, air reservoirs, battery boxes between the bogies
        tl, tw = sp["tank"]
        ext.rbox("AB_Under", (-tw / 2, tw / 2), (-tl, tl), (0.42, 1.12), r=0.12, seg=3)
        for s in (1, -1):
            ext.rbox("AB_SteelDark", sorted((s * (tw / 2 - 0.01), s * (tw / 2 + 0.012))), (-0.25, 0.25), (0.6, 1.0), r=0.01, seg=1)
            ext.cyl("AB_Yellow", (s * (tw / 2 - 0.2), tl - 0.4, 1.12), (s * (tw / 2 - 0.2), tl - 0.4, 1.2), 0.06, seg=12)
            for e in (1, -1):
                ya, yb2 = sorted((e * (tl + 0.15), e * (tl + 1.0)))
                ext.cyl("AB_SteelDark", (s * (hw - 0.45), ya, 1.16), (s * (hw - 0.45), yb2, 1.16), 0.17, seg=18)
                ext.sphere("AB_SteelDark", (s * (hw - 0.45), ya, 1.16), 0.17, seg=18, rings=6)
                ext.sphere("AB_SteelDark", (s * (hw - 0.45), yb2, 1.16), 0.17, seg=18, rings=6)
            for zz, rr in ((1.3, 0.018), (1.24, 0.012)):
                ext.tube("AB_Black", [(s * (hw - 0.26), -self.hl + 0.4, zz), (s * (hw - 0.26), self.hl - 0.4, zz)], rr, seg=6)
        c = self.col
        c.box("AB_Black", (-hw, hw), (-hl, hl), (zd - 0.2, zd))
        c.box("AB_Black", (-1.4, 1.4), (-hl, hl), (0.3, zd - 0.2))
        for sec in sp["sections"]:
            if sec["k"] != "cab":
                c.box("AB_Black", (-sec["w"] / 2, sec["w"] / 2), (sec["y0"], sec["y1"]), (zd, sec["top"]))
            else:
                for s in (1, -1):
                    c.box("AB_Black", sorted((s * (sec["w"] / 2 - 0.04), s * sec["w"] / 2)), (sec["y0"], sec["y1"]), (zd, sec["top"]))
                c.box("AB_Black", (-sec["w"] / 2, sec["w"] / 2), (sec["y0"], sec["y1"]), (sec["top"] - 0.2, sec["top"]))

    def lettering(self):
        sp, ext = self.sp, self.ext
        hood = max((s for s in sp["sections"] if s["k"] == "hood"), key=lambda s: s["y1"] - s["y0"])
        b0, b1, _ = sp["band"]
        ym = (hood["y0"] + hood["y1"]) / 2
        for s in (1, -1):
            x = s * (hood["w"] / 2 + 0.017)
            side_text(ext, "INDIAN RAILWAYS", (b1 - b0) * 0.55, sp["text_m"], x, ym + s * 1.9, (b0 + b1) / 2, s)
            side_text(ext, "भारतीय रेल", (b1 - b0) * 0.7, sp["text_m"], x, ym - s * 2.6, (b0 + b1) / 2, s, deva=True)

    def build(self):
        sp = self.sp
        for sec in sp["sections"]:
            getattr(self, sec["k"])(sec)
        self.deck_and_ends()
        self.lettering()
        sl.finish_vehicle(self.root, self.c, self.shells[0], [self.ext, self.dec, self.inn, self.glass], self.weather, self.col, self.shells[1:])
        for yb, ax in ((sp["bogie_c"] / 2, sp["axles_f"]), (-sp["bogie_c"] / 2, sp["axles_r"])):
            sl.loco_bogie_n(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, ax, parent=self.root)
        return self.root


def build(name, parent_coll):
    return DieselLoco(SPECS[name], parent_coll).build()
