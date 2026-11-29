"""Diesel hood-unit locomotives built from a spec: WDM-3A, WDM-3D (Alco/DLW) and WDP-4, WDP-4B,
WDP-4D (EMD/DLW).

A loco is a deck (frame + walkways) carrying sections laid out along Y: 'nose' (short hood),
'cab', 'hood' (engine room doors) and 'rad' (radiator). +Y is the short-hood / No.1 cab end.
Layouts follow the photographs and the RDSO diagram book summarised in stock/RESEARCH.md.
"""
import math
from mathutils import Vector
from ablib import (MB, UVQuads, coll, empty, set_parent, boolean_diff, assign_materials,
                   smooth_by_angle, side_text, front_text, rrect, plane_x, plane_y)
import stocklib as sl
import bogielib as bl
import interiors as ints

HTSC = (1.686, -0.397, -2.531)        # axle offsets from the truck rotation centre, outward positive (RDSO drawing)
EMD_SRC = ["https://web.archive.org/web/20231108201920/https://rdso.indianrailways.gov.in/works/uploads/File/WDP4D%20(MP-Misc-316)%20(Rev-00)%20SEPT-2016%20(WDP4D%204500%20HP).pdf",
           "https://en.wikipedia.org/wiki/Indian_locomotive_class_WDP-4", "https://traintrackers.com/misc/wdp4.html",
           "https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WDP4"]


def emd(name, number, cls, cls_hi, shed, title, notes, variant, weight, speed):
    dual = variant == "4D"
    L = 21.792 if dual else 19.964
    LB = 23.002 if dual else 21.244
    hl = L / 2
    wide = variant != "4"
    cabw = 3.1 if wide else 2.95
    cab_body = "AB_LocoCream" if wide else None
    if variant == "4":
        stripes = [(2.25, 2.85, "AB_LocoCream")]
        cab_str = stripes
    else:
        stripes = [(2.3, 2.56, "AB_LocoYellow"), (2.56, 2.86, "AB_LocoWhite")]
        cab_str = [(1.72, 2.1, "AB_LocoBlue"), (2.36, 2.62, "AB_WapOrange")]
    secs = []
    if dual:
        y = hl - 0.3
        secs.append(dict(k="cab", y0=y - 2.377, y1=y, w=cabw, top=4.2, rake=0.42, front="end", body=cab_body, stripes=cab_str, lamp=True))
        y -= 2.377
    else:
        y = hl - 0.35
        secs.append(dict(k="nose", y0=y - 0.9, y1=y, w=2.5, top=2.98, emd=True, body=cab_body, stripes=cab_str))
        y -= 0.9
        secs.append(dict(k="cab", y0=y - 2.15, y1=y, w=cabw, top=4.2, rake=0.42, front="end", body=cab_body, stripes=cab_str, low_nose=2.98))
        y -= 2.15
    secs.append(dict(k="hood", y0=y - 2.6, y1=y, w=2.3, top=4.02, dbr=True, vlouvres=3))
    y -= 2.6
    y_rad1 = (-hl + 0.3 + 2.232 + 3.4) if dual else (-hl + 0.7 + 3.4)
    secs.append(dict(k="hood", y0=y_rad1, y1=y, w=2.3, top=4.02, letter=True))
    secs.append(dict(k="rad", y0=y_rad1 - 3.4, y1=y_rad1, w=2.3, top=4.02, flare=3.02, fans=2))
    if dual:
        secs.append(dict(k="cab", y0=-hl + 0.3, y1=-hl + 0.3 + 2.232, w=cabw, top=4.2, rake=0.42, front="end", rear=True,
                         body=cab_body, stripes=cab_str, lamp=True))
    off = ["Wheel diameter 1,092 mm (new)", "HTSC cast bolsterless bogies, axle spacing 2,083 + 2,134 mm (read from the RDSO drawing)",
           "EMD 16-710G3B engine", f"Weight {weight}", f"Max speed {speed}", "Fuel tank 5,000 L (WDP-4D diagram book)"]
    if dual:
        off = ["Length over buffers 23,002 mm", "Length over buffer beams 21,792 mm (read from drawing; = 23,002 - 2 x 605)",
               "Truck pivot centres 15,696 mm (pivot 3,048 mm from each buffer beam)", "Cab-1 2,377 mm long, Cab-2 2,232 mm long",
               "Width over cab about 3,050 mm (read from drawing)"] + off
        est = ["Deck height 1,720 mm, hood width 2,300 mm, hood top 4,020 mm, cab roof 4,200 mm",
               "Lengths of the dynamic-brake, engine-hood and radiator sections", "Door, grille, fan and lamp layout (from the drawing and photographs)"]
    else:
        off = ["Length over buffer beams 19,964 mm", "Length overall 21,244 mm", "Width 3,127 mm", "Height 4,201 mm"] + off
        est = ["Truck pivot centres 13,868 mm (derived: pivot 3,048 mm from each buffer beam, as on the WDP-4D drawing)",
               "Deck height 1,720 mm, hood width 2,300 mm", "Lengths of nose, cab, dynamic-brake, engine-hood and radiator sections",
               "Door, grille, fan and lamp layout (from photographs)"]
    return dict(name=name, number=number, cls=cls, cls_hi=cls_hi, shed=shed, L=L, LB=LB, W=3.127, deck=1.72,
                bogie_c=15.696 if dual else 13.868, bogie="htsc", axles=HTSC, sections=secs,
                body="AB_LocoBlue", stripes=stripes, roof="AB_PaintGrey", text_m="AB_LocoRed", rail_m="AB_Steel",
                letter="INDIAN RAILWAYS" if wide else "भारतीय रेल", letter_deva=not wide,
                tank=("cyl", 2.6, 0.62), guard="plate", beam="AB_SkirtGrey",
                docs=dict(title=title, notes=notes, sources=EMD_SRC, estimated=est, official=off))


def extra_shots(key, x):
    sp = SPECS[key]
    zd = sp["deck"]
    hood = max((c for c in sp["sections"] if c["k"] == "hood"), key=lambda c: c["y1"] - c["y0"])
    ym = (hood["y0"] + hood["y1"]) / 2
    out = {"engine": dict(loc=(x + 6.5, ym + 6.0, zd + 3.4), target=(x, ym - 0.5, zd + 0.9), lens=30,
                          hide=("_hood", "_dbr", "_rad", "_Exterior", "_Decals", "_Weathering"))}
    cab = next(c for c in sp["sections"] if c["k"] == "cab")
    if cab["front"] == "flank":          # Alco cab: stand behind the assistant's seat, looking at the control stand
        out["cab"] = dict(loc=(x + 0.75, cab["y0"] + 0.5, zd + 1.72), target=(x - 0.9, cab["y1"] - 0.3, zd + 0.95), lens=13, inside=True)
        out["cab_panel"] = dict(loc=(x - 0.2, cab["y1"] - 0.35, zd + 1.6), target=(x + 0.1, cab["y0"], zd + 1.1), lens=14, inside=True)
    return out


SPECS = {
    "WDM3A": dict(
        name="WDM3A", number="16447", cls="WDM3A", cls_hi="", shed="GY", L=15.862, LB=17.132, W=2.9, deck=1.72, bogie_c=10.516,
        bogie="trimount", axles=(1.9, -0.208, -1.91),
        sections=[dict(k="nose", y0=6.13, y1=7.58, w=2.0, top=3.9, alco=True, lamp=1, grid=True),
                  dict(k="cab", y0=3.83, y1=6.13, w=2.9, top=4.08, rake=0.0, front="flank"),
                  dict(k="hood", y0=-4.37, y1=3.83, w=2.0, top=3.94, wing=True, door_louvres=True),
                  dict(k="rad", y0=-7.57, y1=-4.37, w=2.0, top=3.94, fans=1, full=True, lamp=-1)],
        body="AB_OxideRed", stripes=[], roof="AB_OxideRed", text_m="AB_LocoYellow", rail_m="AB_HandrailYellow",
        letter=None, tank=("cyl", 1.25, 0.42), guard="mesh", beam="AB_OxideRed",
        docs=dict(title="WDM-3A mixed-traffic diesel locomotive (Alco 251, Co-Co)",
                  official=["Length over couplers 17,132 mm", "Length over buffer beams 15,862 mm", "Width 2,900 mm", "Height 4,185 mm",
                            "Bogie pivot centres 10,516 mm", "Alco cast trimount bogies, axle spacing 1,702 + 2,108 mm",
                            "Wheel diameter 1,092 mm", "Weight 112.8 t, axle load 18.8 t", "Fuel 5,000 L", "Max speed 120 km/h",
                            "Built or rebuilt by BLW/PLW 1994-2015"],
                  estimated=["Deck height 1,720 mm, hood width 2,000 mm", "Short hood 1.45 m, cab 2.3 m, long hood 8.2 m, radiator 3.2 m "
                             "(scaled from a side-on photograph of 16447)", "Position of the pivot within the bogie wheelbase",
                             "Door, grille, handrail and lamp layout (from photographs)"],
                  sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WDM-3A",
                           "https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WDM-3A"],
                  notes="Modelled on Gooty (GY) loco 16447 as photographed side-on: red oxide all over, the number inside a white "
                        "wing outline on the hood and in yellow on the cab side, yellow walkway handrails, full-height radiator grille, "
                        "cylindrical fuel tank, Alco trimount bogies with equaliser beams.")),
    "WDM3D": dict(
        name="WDM3D", number="11466", cls="WDM3D", cls_hi="", shed="MLDT", L=17.35, LB=18.632, W=2.95, deck=1.72, bogie_c=11.45,
        bogie="hahs", axles=(1.9, 0.0, -1.9),
        sections=[dict(k="nose", y0=6.38, y1=8.28, w=2.1, top=4.05, alco=True, lamp=1, grid=True, vlouvres=True),
                  dict(k="cab", y0=4.18, y1=6.38, w=2.95, top=4.24, rake=0.0, front="flank"),
                  dict(k="hood", y0=-5.07, y1=4.18, w=2.1, top=4.08, letter=True, grille=(2.3, 0.0)),
                  dict(k="rad", y0=-8.27, y1=-5.07, w=2.1, top=4.08, fans=1, full=True, lamp=-1)],
        body="AB_LocoBlue", stripes=[(2.36, 2.88, "AB_LocoWhite")], roof="AB_LocoBlue", text_m="AB_LocoYellow", rail_m="AB_Steel",
        letter="INDIAN RAILWAYS", letter_deva=False, tank=("box", 2.3, 2.3), guard="plate", beam="AB_BufferRed",
        docs=dict(title="WDM-3D mixed-traffic diesel locomotive (Alco 251, Co-Co)",
                  official=["Length over couplers 18,632 mm", "Length over buffer beams 17,350 mm", "Width 2,950 mm", "Height 4,340 mm",
                            "Bogie pivot centres 11,450 mm", "HAHS fabricated bogies, axle spacing 1,900 mm", "Wheel diameter 1,092 mm",
                            "Weight 117 t, axle load 19.5 t", "Fuel 6,000 L", "Max speed 120 km/h", "Built by BLW/PLW 2003-2016"],
                  estimated=["Deck height 1,720 mm, hood width 2,100 mm", "Lengths of short hood, cab, long hood and radiator",
                             "Door, grille, handrail and lamp layout (from photographs of 11466)"],
                  sources=["https://en.wikipedia.org/wiki/Indian_locomotive_class_WDM-3D",
                           "https://commons.wikimedia.org/wiki/Category:Indian_locomotive_class_WDM3D"],
                  notes="Modelled on Malda (MLDT) loco 11466 as photographed: blue with a broad white band, red buffer beams, twin "
                        "headlamp set into the top of the short hood, vertical louvre groups on the short hood, a large intake grille "
                        "behind the cab, rectangular fuel tank, fabricated high-adhesion bogies, plate cattle guard.")),
    "WDP4": emd("WDP4", "20094", "WDP4", "डब्ल्यू डी पी 4", "SGUJ", "WDP-4 passenger diesel locomotive (EMD GT46PAC, original cab)",
                "Modelled on Siliguri (SGUJ) loco 20094 as photographed: blue with a broad cream band, cab at the very end behind a "
                "short low nose carrying the twin headlamp, the dynamic-brake section with flared top grilles and three tall louvre "
                "panels behind the cab, long cylindrical fuel tank, HTSC bogies. The first units are Bo1-1Bo; all six axles are modelled alike.",
                "4", "115.8 t", "160 km/h"),
    "WDP4B": emd("WDP4B", "40017", "WDP4B", "डब्ल्यू डी पी 4बी", "KJM", "WDP-4B passenger diesel locomotive (EMD GT46PACe, wide cab)",
                 "Modelled on Krishnarajapuram (KJM) loco 40017 as photographed: wide cream cab with an orange band carrying the "
                 "number, blue body with a white band over a yellow band and INDIAN RAILWAYS in red.", "4B", "117 t", "130 km/h"),
    "WDP4D": emd("WDP4D", "40109", "WDP4D", "डब्ल्यू डी पी 4डी", "TKD", "WDP-4D passenger diesel locomotive (EMD JT46PACe, dual cab)",
                 "Modelled on Tughlakabad (TKD) loco 40109 as photographed, with the layout of RDSO drawing EK.DL-4686: a cab at each "
                 "end (2,377 and 2,232 mm), mesh stone guards, twin headlamp below the windscreens, marker lamp pairs on an orange band, "
                 "plate cattle guards, blue body with white and yellow bands.", "4D", "123 t", "135 km/h"),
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

    # ------------------------------------------------------------ colour helpers
    def stripes(self, sec):
        return sec.get("stripes") if sec.get("stripes") is not None else self.sp["stripes"]

    def body(self, sec):
        return sec.get("body") or self.sp["body"]

    def colour(self, sec, z):
        for a, b, m in self.stripes(sec):
            if a <= z < b:
                return m
        return self.body(sec)

    def shell(self, sec, sil, zc, t=0.0, name="", nx=5):
        o = sl.loft_body(f"{self.name}_{name or sec['k']}{len(self.shells)}", self.c, sil, sec["w"], zc,
                         corner_r=0.06, end_depth=0.3, nx=nx, nse=2.2, t=t)
        return o

    def paint(self, o, sec, inside=False, roof=None):
        top, y0, y1 = sec["top"], sec["y0"], sec["y1"]
        sp = self.sp
        roof = roof or (sp["roof"] if not sec.get("body") else "AB_LocoWhite")

        def mat(c, n):
            if inside:
                d = Vector((c.x, (c.y - (y0 + y1) / 2) * 1.2, c.z - 2.9))
                if abs(n.x) < 0.5 and abs(n.y) < 0.5 and abs(n.z) < 0.5:
                    return "AB_Black"
                if n.dot(d) < 0:
                    return "AB_CabWall"
            if n.z > 0.45 and c.z > top - 0.3:
                return roof
            if n.z < -0.9:
                return "AB_Under"
            if abs(n.x) > 0.9:
                return self.body(sec)
            return self.colour(sec, c.z)
        assign_materials(o, mat)
        smooth_by_angle(o, 32)
        for s in (1, -1):
            P = plane_x(s * (sec["w"] / 2 + 0.002))
            for z0, z1, m in self.stripes(sec):
                if z1 < top - 0.2:
                    pts = [(y0 + 0.06, z0), (y1 - 0.06, z0), (y1 - 0.06, z1), (y0 + 0.06, z1)]
                    self.dec.decal(m, pts if s > 0 else pts[::-1], P, 0.0)

    def zlevels(self, sec, extra=()):
        zs = {self.zd, sec["top"] - 0.28, sec["top"]}
        for a, b, _ in self.stripes(sec):
            zs |= {a, b}
        zs |= set(extra)
        return sorted(z for z in zs if self.zd <= z <= sec["top"])

    def box_sil(self, sec):
        zs = self.zlevels(sec)
        return [(sec["y0"], z) for z in zs] + [(sec["y1"], z) for z in reversed(zs)]

    # ------------------------------------------------------------ shared fittings
    def end_lamp(self, sec, e):
        """Twin sealed-beam headlamp in an oval housing set into the top of a hood end, with number board."""
        ext, sp = self.ext, self.sp
        y = sec["y1"] if e > 0 else sec["y0"]
        z = sec["top"] - 0.42
        ext.rbox("AB_BlackGloss", (-0.3, 0.3), sorted((y - e * 0.06, y + e * 0.03)), (z - 0.15, z + 0.15), r=0.12, seg=4)
        for x in (-0.13, 0.13):
            ext.lathe("AB_Steel", (x, y + e * 0.03, z), (0, e, 0), [(0.0, 0.04), (0.012, 0.075), (0.02, 0.1)], seg=22, closed=False)
            ext.cyl("AB_Headlamp", (x, y + e * 0.032, z), (x, y + e * 0.036, z), 0.045, seg=14)
        self.glass.face("AB_GlassCab", [(-0.26, y + e * 0.052, z - 0.11), (0.26, y + e * 0.052, z - 0.11), (0.26, y + e * 0.052, z + 0.11), (-0.26, y + e * 0.052, z + 0.11)])
        hw = sec["w"] / 2
        ext.cyl("AB_BlackGloss", (-hw + 0.3, y - e * 0.02, z), (-hw + 0.3, y + e * 0.05, z), 0.1, seg=16)      # marker / flasher
        ext.cyl("AB_RedLamp", (-hw + 0.3, y + e * 0.05, z), (-hw + 0.3, y + e * 0.056, z), 0.06, seg=14)
        zt = z - 0.75
        ext.tube("AB_Steel", [(-hw + 0.15, y + e * 0.06, zt + 0.28), (hw - 0.15, y + e * 0.06, zt + 0.28)], 0.012, seg=6)
        for x in (-hw + 0.15, 0.0, hw - 0.15):
            ext.cyl("AB_Steel", (x, y, zt + 0.28), (x, y + e * 0.06, zt + 0.28), 0.009, seg=5)
        front_text(ext, sp["number"], 0.2, "AB_LocoWhite", -0.42, y + e * 0.004, zt, facing=e)
        front_text(ext, sp["cls"], 0.17, "AB_LocoWhite", 0.5, y + e * 0.004, zt, facing=e)
        for x in (-0.45, 0.45):                     # horns on top
            ext.cyl("AB_Black", (x, y - e * 0.55, sec["top"] + 0.1), (x, y - e * 0.2, sec["top"] + 0.12), 0.03, seg=10, r1=0.09)
            ext.cyl("AB_Black", (x, y - e * 0.66, sec["top"] + 0.1), (x, y - e * 0.55, sec["top"] + 0.1), 0.045, seg=10)
            ext.cyl("AB_Black", (x, y - e * 0.6, sec["top"] - 0.02), (x, y - e * 0.6, sec["top"] + 0.1), 0.025, seg=8)

    def fan(self, x, y, z, r):
        ext = self.ext
        ext.lathe("AB_SteelDark", (x, y, z), (0, 0, 1), [(0.0, r), (0.07, r), (0.07, r + 0.035), (0.0, r + 0.035)], seg=28)
        ext.cyl("AB_Black", (x, y, z), (x, y, z + 0.005), r, seg=28)
        ext.cyl("AB_SteelDark", (x, y, z), (x, y, z + 0.06), r * 0.22, seg=12)
        for k in range(8):
            a = math.radians(45 * k)
            ext.tube("AB_Under", [(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a), z + 0.035),
                                  (x + r * 0.95 * math.cos(a + 0.5), y + r * 0.95 * math.sin(a + 0.5), z + 0.035)], 0.035, seg=4)
        for k in range(6):
            a = math.radians(30 * k)
            ext.tube("AB_Steel", [(x - r * math.cos(a), y - r * math.sin(a), z + 0.075), (x + r * math.cos(a), y + r * math.sin(a), z + 0.075)], 0.006, seg=4, caps=False)

    def doors(self, sec, y0, y1, z_lo, z_hi, louvres=False):
        """A row of engine-room doors on both sides of a hood: panel, hinges, latch, joint lines."""
        ext, zd = self.ext, self.zd
        hw = sec["w"] / 2
        n = max(1, round((y1 - y0) / 0.7))
        dw = (y1 - y0) / n
        for s in (1, -1):
            for k in range(n):
                a = y0 + k * dw
                zm = (z_lo + z_hi) / 2
                ext.frame(self.colour(sec, zm + 0.5), rrect(dw - 0.05, z_hi - z_lo, 0.03, 3, a + dw / 2, zm),
                          rrect(dw - 0.12, z_hi - z_lo - 0.07, 0.02, 3, a + dw / 2, zm), plane_x(0), s * hw, s * (hw + 0.007))
                ext.box("AB_Black", sorted((s * (hw - 0.001), s * (hw + 0.0015))), (a - 0.003, a + 0.003), (z_lo - 0.02, z_hi + 0.02))
                for f in (0.12, 0.5, 0.88):
                    zz = z_lo + (z_hi - z_lo) * f
                    ext.rbox("AB_SteelDark", sorted((s * hw, s * (hw + 0.016))), (a + 0.03, a + 0.075), (zz - 0.05, zz + 0.05), r=0.004, seg=1)
                ext.rbox("AB_Steel", sorted((s * hw, s * (hw + 0.03))), (a + dw - 0.12, a + dw - 0.09), (zm - 0.2, zm - 0.02), r=0.006, seg=1)
                if louvres and k % 3 == 1:
                    sl.louvre(ext, s, hw, a + dw / 2, dw - 0.2, z_hi - 0.3, 0.36, frame_m="AB_SteelDark", slat_m=self.body(sec), proud=0.014)

    # ------------------------------------------------------------ sections
    def hood(self, sec):
        ext, zd, sp = self.ext, self.zd, self.sp
        o = self.shell(sec, self.box_sil(sec), sec["top"] - 0.28)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        ya, yb = y0 + 0.08, y1 - 0.08
        if y1 - y0 > 6:                             # the engine and alternator inside the main hood
            ints.diesel_engine(self.inn, y0 + 0.25, y1 - 0.25, zd)
        elif sec.get("vlouvres"):                   # electrical cabinets in the dynamic-brake section
            self.inn.rbox("AB_EquipGrey", (-0.75, 0.75), (y0 + 0.2, y1 - 0.2), (zd, zd + 1.5), r=0.03)
            ints.plate_x(self.inn, "ECC", 0.752, (y0 + y1) / 2, zd + 1.3, 1)
            ints.plate_x(self.inn, "ECC", -0.752, (y0 + y1) / 2, zd + 1.3, -1)
        if sec.get("grille"):                       # big intake grille just behind the cab
            gl = sec["grille"][0]
            for s in (1, -1):
                sl.louvre(ext, s, hw, y1 - 0.15 - gl / 2, gl, 3.3, 0.72, frame_m="AB_SteelDark", pitch=0.045, proud=0.02)
            self.doors(sec, ya, y1 - 0.25 - gl, zd + 0.12, top - 0.42)
            self.doors(sec, y1 - 0.2 - gl, yb, zd + 0.12, 2.85)
        elif sec.get("vlouvres"):                   # EMD dynamic-brake section: tall vertical louvre panels
            n = sec["vlouvres"]
            w = (yb - ya) / n
            for s in (1, -1):
                for k in range(n):
                    yc = ya + (k + 0.5) * w
                    ext.frame("AB_SteelDark", rrect(w - 0.14, 1.42, 0.03, 3, yc, zd + 0.98), rrect(w - 0.22, 1.34, 0.02, 3, yc, zd + 0.98), plane_x(0), s * hw, s * (hw + 0.02))
                    ext.box("AB_Black", sorted((s * (hw - 0.001), s * (hw + 0.003))), (yc - w / 2 + 0.11, yc + w / 2 - 0.11), (zd + 0.31, zd + 1.65))
                    j = yc - w / 2 + 0.13
                    while j < yc + w / 2 - 0.13:
                        ext.box(self.body(sec), sorted((s * (hw + 0.003), s * (hw + 0.016))), (j, j + 0.028), (zd + 0.32, zd + 1.64))
                        j += 0.05
        else:
            self.doors(sec, ya, yb, zd + 0.12, top - 0.42, louvres=sec.get("door_louvres", False))
        for s in (1, -1):
            sl.bolt_row(ext, s, hw, y0 + 0.1, y1 - 0.1, top - 0.36, step=0.2, m="AB_SteelDark")
            sl.weather_side(self.weather, s, hw, y0 + 0.08, y1 - 0.08, zd + 0.02, top - 0.4, seed=int(abs(y0) * 7), n=max(4, int((y1 - y0) * 1.2)), band=0.5)
        # roof: hatches with lifting eyes, exhaust stack
        k = y0 + 0.3
        while k + 1.2 < y1:
            ext.rbox("AB_RoofDark", (-hw + 0.25, hw - 0.25), (k, k + 1.2), (top - 0.01, top + 0.035), r=0.02)
            for x in (-hw + 0.32, hw - 0.4):
                ext.rbox("AB_SteelDark", (x, x + 0.08), (k + 0.5, k + 0.7), (top + 0.035, top + 0.06), r=0.006, seg=1)
            k += 1.6
        if sec.get("dbr"):
            # flared dynamic-brake blister with grille openings along both top edges and a roof fan
            fl = 2.95
            sil = [(y0 + 0.05, top - 0.72), (y0 + 0.05, top + 0.1), (y1 - 0.05, top + 0.1), (y1 - 0.05, top - 0.72), (y1 - 0.3, top - 0.95), (y0 + 0.3, top - 0.95)]
            fo = sl.loft_body(f"{self.name}_dbr{len(self.shells)}", self.c, sil, fl, top - 0.14, corner_r=0.05, end_depth=0.2, nx=4, t=0.0)
            assign_materials(fo, lambda c, n: sp["roof"] if n.z > 0.5 else sp["body"])
            smooth_by_angle(fo, 32)
            self.shells.append(fo)
            for s in (1, -1):
                sl.louvre(ext, s, fl / 2, (y0 + y1) / 2, y1 - y0 - 0.5, top - 0.3, 0.52, frame_m="AB_SteelDark", pitch=0.04)
            self.fan(0.0, (y0 + y1) / 2, top + 0.1, 0.6)
        elif y1 - y0 > 4:
            ym = (y0 + y1) / 2
            ext.rbox("AB_Under", (-0.28, 0.28), (ym - 0.45, ym + 0.45), (top, top + 0.22), r=0.04)
            ext.box("AB_Black", (-0.2, 0.2), (ym - 0.37, ym + 0.37), (top + 0.22, top + 0.222))
        # lettering
        ym = (y0 + y1) / 2
        st = self.stripes(sec)
        if sec.get("letter") and sp.get("letter") and st:
            b0, b1 = st[-1][0], st[-1][1]
            for s in (1, -1):
                side_text(ext, sp["letter"], (b1 - b0) * 0.78, sp.get("letter_m", "AB_LocoRed"), s * (hw + 0.009), ym, (b0 + b1) / 2, s, deva=sp.get("letter_deva", False))
        if sec.get("wing"):
            # number inside a white wing outline, as on Gooty locos
            for s in (1, -1):
                x = s * (hw + 0.009)
                side_text(ext, sp["number"], 0.34, "AB_LocoWhite", x, ym + s * 0.6, 3.0, s)
                P = plane_x(s * (hw + 0.0085))
                yc = ym + s * 0.6

                def strip(pts):
                    for (a, b) in zip(pts, pts[1:]):
                        va, vb = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
                        dn = (vb - va).normalized()
                        nn = Vector((-dn.y, dn.x, 0)) * 0.017
                        q = [(va.x + nn.x, va.y + nn.y), (vb.x + nn.x, vb.y + nn.y), (vb.x - nn.x, vb.y - nn.y), (va.x - nn.x, va.y - nn.y)]
                        self.dec.decal("AB_LocoWhite", q, P, 0.0)
                        self.dec.decal("AB_LocoWhite", q[::-1], P, 0.0)
                oct_ = [(yc - 0.72, 2.8), (yc + 0.72, 2.8), (yc + 0.86, 3.0), (yc + 0.72, 3.2), (yc - 0.72, 3.2), (yc - 0.86, 3.0), (yc - 0.72, 2.8)]
                strip(oct_)
                for d in (1, -1):
                    strip([(yc + d * 0.86, 3.0), (yc + d * 1.02, 3.0), (yc + d * 1.14, 3.16), (yc + d * 1.4, 3.16)])
                    strip([(yc + d * 0.95, 2.92), (yc + d * 1.1, 2.92), (yc + d * 1.2, 3.04)])

    def rad(self, sec):
        ext, zd, sp = self.ext, self.zd, self.sp
        o = self.shell(sec, self.box_sil(sec), sec["top"] - 0.28)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        L = y1 - y0
        fl = sec.get("flare")
        ints.radiator_room(self.inn, y0, y1, zd, top, sec["w"])
        rear_free = not any(c["k"] == "cab" and c.get("rear") for c in sp["sections"])
        if fl:
            # EMD radiator: wider top overhanging the walkways, inclined intake grilles on both sides
            sil = [(y0, top - 0.8), (y0, top + 0.12), (y1, top + 0.12), (y1, top - 0.8), (y1 - 0.4, top - 1.05), (y0 + 0.25, top - 1.05)]
            fo = sl.loft_body(f"{self.name}_radtop{len(self.shells)}", self.c, sil, fl, top - 0.14, corner_r=0.05, end_depth=0.2, nx=4, t=0.0)
            assign_materials(fo, lambda c, n: sp["roof"] if n.z > 0.5 else sp["body"])
            smooth_by_angle(fo, 32)
            self.shells.append(fo)
            for s in (1, -1):
                sl.louvre(ext, s, fl / 2, (y0 + y1) / 2, L - 0.4, top - 0.33, 0.66, frame_m="AB_SteelDark", pitch=0.04)
                for k in range(1, 4):
                    yy = y0 + 0.2 + k * (L - 0.4) / 4
                    ext.box("AB_SteelDark", sorted((s * (fl / 2 + 0.016), s * (fl / 2 + 0.026))), (yy - 0.012, yy + 0.012), (top - 0.66, top))
            self.doors(sec, y0 + 0.1, y1 - 0.1, zd + 0.12, top - 1.15)
            top += 0.12
        else:
            # Alco radiator compartment: full-height grille with vertical dividers on both sides
            z0, z1 = 2.05, top - 0.22
            for s in (1, -1):
                sl.louvre(ext, s, hw, (y0 + y1) / 2 - 0.1, L - 0.75, (z0 + z1) / 2, z1 - z0, frame_m="AB_SteelDark", slat_m="AB_Under", pitch=0.04, proud=0.022)
                for k in range(1, 4):
                    yy = y0 + 0.275 + k * (L - 0.75) / 4
                    ext.rbox("AB_SteelDark", sorted((s * hw, s * (hw + 0.03))), (yy - 0.014, yy + 0.014), (z0, z1), r=0.004, seg=1)
                ext.tube(sp["rail_m"], [(s * (hw + 0.09), y0 + 0.5, zd + 0.05), (s * (hw + 0.09), y0 + 0.5, zd + 1.0), (s * (hw + 0.09), y1 - 0.4, zd + 1.0), (s * (hw + 0.09), y1 - 0.4, zd + 0.05)], 0.014, seg=6)
            self.doors(sec, y0 + 0.1, y1 - 0.1, zd + 0.12, 1.98)
        nf = sec.get("fans", 1)
        r = min(0.66, (L / nf - 0.14) / 2, (fl or sec["w"]) / 2 - 0.2)
        for k in range(nf):
            self.fan(0.0, y0 + L * (k + 0.5) / nf, top, r)
        if sec.get("lamp"):
            self.end_lamp(sec, sec["lamp"])
        elif fl and rear_free:
            # plain rear end of a single-cab EMD: twin lamp, number, steps
            self.end_lamp(sec, -1)

    def nose(self, sec):
        ext, zd, sp = self.ext, self.zd, self.sp
        o = self.shell(sec, self.box_sil(sec), sec["top"] - 0.28)
        self.paint(o, sec)
        self.shells.append(o)
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        if sec.get("alco"):
            self.doors(sec, y0 + 0.06, y1 - 0.06, zd + 0.12, top - 0.85 if sec.get("grid") else top - 0.42)
            for s in (1, -1):
                if sec.get("grid"):                 # dynamic-brake grid opening along the top of the short hood
                    sl.louvre(ext, s, hw, (y0 + y1) / 2, y1 - y0 - 0.25, top - 0.5, 0.42, frame_m="AB_SteelDark", slat_m="AB_Under", pitch=0.04)
                if sec.get("vlouvres"):             # groups of vertical louvres on the band
                    for yc in (y0 + 0.45, y1 - 0.5):
                        j = yc - 0.2
                        while j < yc + 0.2:
                            ext.rbox("AB_LocoWhite", sorted((s * hw, s * (hw + 0.014))), (j, j + 0.03), (2.2, 2.95), r=0.004, seg=1)
                            j += 0.062
            self.end_lamp(sec, 1)
            for s in (1, -1):
                ext.cyl("AB_SteelDark", (s * (hw - 0.25), y1 - 0.4, top), (s * (hw - 0.25), y1 - 0.4, top + 0.03), 0.08, seg=14)
        else:
            # EMD low nose: twin headlamp on the sloping top front, sand filler, door on the walkway side
            ext.rbox("AB_BlackGloss", (-0.32, 0.32), (y1 - 0.02, y1 + 0.035), (top - 0.42, top - 0.14), r=0.04)
            for x in (-0.14, 0.14):
                ext.lathe("AB_Steel", (x, y1 + 0.035, top - 0.28), (0, 1, 0), [(0.0, 0.04), (0.012, 0.075), (0.02, 0.1)], seg=22, closed=False)
                ext.cyl("AB_Headlamp", (x, y1 + 0.037, top - 0.28), (x, y1 + 0.041, top - 0.28), 0.045, seg=14)
            self.glass.face("AB_GlassCab", [(-0.29, y1 + 0.056, top - 0.39), (0.29, y1 + 0.056, top - 0.39), (0.29, y1 + 0.056, top - 0.17), (-0.29, y1 + 0.056, top - 0.17)])
            for s in (1, -1):
                ext.rbox("AB_BlackGloss", (s * 0.85 - 0.17, s * 0.85 + 0.17), (y1 - 0.02, y1 + 0.03), (2.42, 2.62), r=0.02)
                front_text(ext, sp["cls"] if s < 0 else sp["number"], 0.11, "AB_LocoRed", s * 0.85, y1 + 0.0, 2.25, facing=1)
                ext.cyl("AB_Headlamp", (s * 0.78, y1 + 0.03, 2.52), (s * 0.78, y1 + 0.036, 2.52), 0.045, seg=12)
                ext.cyl("AB_RedLamp", (s * 0.93, y1 + 0.03, 2.52), (s * 0.93, y1 + 0.036, 2.52), 0.045, seg=12)
                ext.cyl("AB_SteelDark", (s * (hw - 0.3), y1 - 0.3, top), (s * (hw - 0.3), y1 - 0.3, top + 0.03), 0.08, seg=14)

    def cab(self, sec):
        sp, ext, zd, T = self.sp, self.ext, self.zd, 0.04
        e = -1 if sec.get("rear") else 1
        hw, top, y0, y1 = sec["w"] / 2, sec["top"], sec["y0"], sec["y1"]
        yf, yb = (y1, y0) if e > 0 else (y0, y1)      # driving end wall, back wall
        rake = sec.get("rake", 0.0)
        zs0 = 2.98                                     # windscreen sill
        z_roof = top - 0.2

        def fyc(z):
            if z <= zs0 or not rake:
                return yf
            return yf - e * rake * min(1.0, (z - zs0) / (z_roof - zs0))
        zl = [z for z in self.zlevels(sec, extra=(zs0, z_roof)) if z < top]
        front = [(fyc(z), z) for z in zl] + [(yf - e * (rake + 0.25), top)]
        back = [(yb, z) for z in zl] + [(yb, top)]
        sil = (back + front[::-1]) if e > 0 else (front + back[::-1])
        o = self.shell(sec, sil, z_roof, t=T, name="CabShell")
        cut = MB(self.name + "_cut")
        Pf = lambda u, v, d=0.0: Vector((u, fyc(v) + e * d, v))
        ym = (y0 + y1) / 2
        hood_hw = 1.2
        if sec["front"] == "end":
            fw = hw - 0.16
            panes = [(-fw / 2 - 0.02, fw - 0.12, zs0 + 0.08, z_roof - 0.1), (fw / 2 + 0.02, fw - 0.12, zs0 + 0.08, z_roof - 0.1)]
        else:
            pw = hw - hood_hw - 0.14
            xc = hood_hw + (hw - hood_hw) / 2 + 0.02
            panes = [(-xc, pw, 3.0, 3.72), (xc, pw, 3.0, 3.72)]
        pw = hw - hood_hw - 0.14
        xc = hood_hw + (hw - hood_hw) / 2 + 0.02
        rear_panes = [(-xc, pw, 3.0, 3.72), (xc, pw, 3.0, 3.72)]
        for xc_, w, z0, z1 in panes:
            r = rrect(w, z1 - z0, 0.07, 4, xc_, (z0 + z1) / 2)
            cut.prism("AB_Black", r, plane_y(0), yf - 0.6, yf + 0.25)
            self.glass.face("AB_GlassCab", [Pf(x, z, -0.02) for x, z in r])
            ext.frame("AB_Rubber", rrect(w + 0.08, z1 - z0 + 0.08, 0.1, 4, xc_, (z0 + z1) / 2), r, Pf, -0.002, 0.012)
            ext.tube("AB_Black", [Pf(xc_ - 0.2, z0 + 0.04, 0.02), Pf(xc_ + 0.12, z1 - 0.1, 0.02)], 0.009, seg=6)
            if sec.get("lamp"):
                bl.mesh_guard(ext, Pf, xc_, (z0 + z1) / 2, w + 0.1, z1 - z0 + 0.08, nu=10, nv=6)
        for xc_, w, z0, z1 in rear_panes:
            r = rrect(w, z1 - z0, 0.06, 4, xc_, (z0 + z1) / 2)
            cut.prism("AB_Black", r, plane_y(0), yb - 0.15, yb + 0.15)
            self.glass.face("AB_GlassCab", [(x, yb + e * 0.02, z) for x, z in r])
            ext.frame("AB_Rubber", rrect(w + 0.08, z1 - z0 + 0.08, 0.09, 4, xc_, (z0 + z1) / 2), r, plane_y(0), yb + e * 0.002, yb - e * 0.012)
        for s in (1, -1):
            wl = min(1.05, y1 - y0 - 0.9)
            yw = ym - e * 0.12
            r = rrect(wl, 0.72, 0.06, 4, yw, 3.34)
            cut.prism("AB_Black", r, plane_x(0), s * (hw - T - 0.1), s * (hw + 0.1))
            self.glass.face("AB_GlassCab", [(s * (hw - T / 2), y, z) for y, z in r])
            ext.frame("AB_Alu", rrect(wl + 0.08, 0.8, 0.09, 4, yw, 3.34), r, plane_x(0), s * hw, s * (hw + 0.014))
            ext.box("AB_Alu", sorted((s * (hw - 0.02), s * (hw + 0.012))), (yw - 0.015, yw + 0.015), (2.98, 3.7))
            ext.rbox("AB_Black", sorted((s * hw, s * (hw + 0.05))), (yw - wl / 2, yw + wl / 2), (2.92, 2.96), r=0.01, seg=1)      # armrest
            ext.rbox("AB_Black", sorted((s * (hw + 0.1), s * (hw + 0.13))), sorted((yw + e * (wl / 2 + 0.05), yw + e * (wl / 2 + 0.17))), (3.1, 3.55), r=0.01, seg=1)   # mirror
            ext.tube("AB_Black", [(s * hw, yw + e * (wl / 2 + 0.11), 3.3), (s * (hw + 0.1), yw + e * (wl / 2 + 0.11), 3.3)], 0.008, seg=5)
            xt = s * (hw + 0.004)
            st = self.stripes(sec)
            zt = (st[-1][0] + st[-1][1]) / 2 if st else 2.55
            col = sp["text_m"] if not sec.get("body") else "AB_LocoRed"
            side_text(ext, sp["number"], 0.22, col, xt, yw, zt if st else 2.6, s)
            side_text(ext, sp["cls"], 0.1, col, xt, yw - s * e * 0.0, (zt if st else 2.6) - 0.26, s)
            side_text(ext, sp["shed"], 0.09, col, xt, yw + 0.45 * s, (zt if st else 2.6) - 0.26, s)
            # cab side door behind the window (drawn panel), handrails, steps down to the walkway level
            yd = yb + e * 0.36
            ext.frame(self.body(sec), rrect(0.56, 1.95, 0.04, 3, yd, zd + 1.02), rrect(0.5, 1.89, 0.03, 3, yd, zd + 1.02), plane_x(0), s * hw, s * (hw + 0.008))
        boolean_diff(o, cut.finish(self.c))
        self.paint(o, sec, inside=True, roof="AB_LocoWhite" if sec.get("body") else sp["roof"])
        self.shells.append(o)
        # doors from the cab onto the walkways
        for yw in ((yb,) if sec["front"] == "end" else (yf, yb)):
            d = 1 if yw > ym else -1
            for s in (1, -1):
                xd = s * (hw - 0.4)
                ext.frame(self.body(sec), rrect(0.6, 1.95, 0.04, 3, xd, zd + 1.02), rrect(0.54, 1.89, 0.03, 3, xd, zd + 1.02), plane_y(0), yw - d * 0.002, yw + d * 0.012)
                ext.rbox("AB_Steel", (xd - s * 0.2 - 0.012, xd - s * 0.2 + 0.012), sorted((yw, yw + d * 0.04)), (zd + 0.9, zd + 1.1), r=0.006, seg=1)
        if sec.get("lamp"):
            # cab-end front: twin headlamp under the windscreens, marker pairs, class and number, top marker
            zc = 2.74
            ext.rbox("AB_BlackGloss", (-0.3, 0.3), sorted((yf - e * 0.03, yf + e * 0.035)), (zc - 0.14, zc + 0.14), r=0.03)
            for x in (-0.13, 0.13):
                ext.lathe("AB_Steel", (x, yf + e * 0.035, zc), (0, e, 0), [(0.0, 0.04), (0.012, 0.07), (0.02, 0.095)], seg=22, closed=False)
                ext.cyl("AB_Headlamp", (x, yf + e * 0.037, zc), (x, yf + e * 0.041, zc), 0.045, seg=14)
            self.glass.face("AB_GlassCab", [(-0.27, yf + e * 0.056, zc - 0.11), (0.27, yf + e * 0.056, zc - 0.11), (0.27, yf + e * 0.056, zc + 0.11), (-0.27, yf + e * 0.056, zc + 0.11)])
            for s in (1, -1):
                ext.rbox("AB_BlackGloss", (s * 1.02 - 0.17, s * 1.02 + 0.17), sorted((yf - e * 0.02, yf + e * 0.03)), (2.4, 2.58), r=0.02)
                ext.cyl("AB_Headlamp", (s * 0.95, yf + e * 0.03, 2.49), (s * 0.95, yf + e * 0.036, 2.49), 0.045, seg=12)
                ext.cyl("AB_RedLamp", (s * 1.1, yf + e * 0.03, 2.49), (s * 1.1, yf + e * 0.036, 2.49), 0.045, seg=12)
            front_text(ext, sp["cls_hi"] or sp["cls"], 0.13, "AB_LocoRed", -0.5, yf + e * 0.004, 2.22, facing=e, ) if False else None
            front_text(ext, sp["cls"], 0.15, "AB_LocoRed", -0.55, yf + e * 0.004, 2.2, facing=e)
            front_text(ext, sp["number"], 0.17, "AB_LocoRed", 0.6, yf + e * 0.004, 2.2, facing=e)
            front_text(ext, sp["shed"], 0.1, "AB_LocoRed", 0.0, yf + e * 0.004, 2.42, facing=e)
            ext.cyl("AB_SteelDark", Pf(0.0, z_roof - 0.02, -0.02), Pf(0.0, z_roof - 0.02, 0.05), 0.06, seg=12)
            ext.cyl("AB_LED", Pf(0.0, z_roof - 0.02, 0.05), Pf(0.0, z_roof - 0.02, 0.056), 0.045, seg=12)
            ext.tube("AB_Steel", [(x, yf + e * (0.05 if abs(x) < 1.2 else 0.0), 2.9) for x in (-1.3, -1.2, 0.0, 1.2, 1.3)], 0.012, seg=6)
        # roof: horns, AC unit, antenna
        ext.rbox(sp["roof"] if not sec.get("body") else "AB_LocoWhite", (-0.6, 0.6), (ym - 0.45, ym + 0.35), (top - 0.02, top + 0.14), r=0.03, seg=2)
        for x in (-0.8, 0.8):
            ext.cyl("AB_Black", (x, ym, top + 0.06), (x, ym + e * 0.4, top + 0.08), 0.03, seg=10, r1=0.085)
            ext.cyl("AB_Black", (x, ym - e * 0.12, top + 0.06), (x, ym, top + 0.06), 0.045, seg=10)
        ext.cyl("AB_Steel", (0.9, ym - e * 0.5, top - 0.02), (0.9, ym - e * 0.5, top + 0.3), 0.008, seg=5)
        if sec["front"] == "flank":
            ints.alco_cab(self.inn, self.col, e, yf, yb, zd, hw, top - T)
        else:
            sl.cab_fittings(self.inn, self.col, e, yf - e * (0.02 + (0.1 if rake else 0)), yb + e * 0.03, zd, hw, top - T, desk_w=hw - 0.5)
            bl.cab_extras(self.inn, e, yf - e * (0.02 + (0.1 if rake else 0)), yb + e * 0.03, zd, hw, top - T, hw - 0.5)

    # ------------------------------------------------------------ deck, ends, underframe
    def deck_and_ends(self):
        sp, ext, hl, hw, zd = self.sp, self.ext, self.hl, self.hw, self.zd
        rail = sp["rail_m"]
        ext.rbox("AB_Under", (-hw, hw), (-hl, hl), (zd - 0.2, zd), r=0.015, seg=1)
        ext.box("AB_SteelDark", (-hw + 0.02, hw - 0.02), (-hl + 0.02, hl - 0.02), (zd, zd + 0.004))
        cabs = [(c["y0"] - 0.05, c["y1"] + 0.05) for c in sp["sections"] if c["k"] == "cab"]
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * (hw - 0.22), s * hw)), (-hl, hl), (zd - 0.42, zd - 0.2), r=0.02)
            if sp["stripes"]:
                ext.box(sp["stripes"][-1][2], sorted((s * hw, s * (hw + 0.002))), (-hl + 0.05, hl - 0.05), (zd - 0.15, zd - 0.06))
            sl.bolt_row(ext, s, hw, -hl + 0.3, hl - 0.3, zd - 0.3, m="AB_SteelDark")
            # walkway handrail: stanchions with a top rail, broken at the cabs
            y, run = -hl + 0.12, []

            def flush():
                if len(run) > 1:
                    ext.tube(rail, [(s * (hw - 0.04), run[0], zd + 1.0), (s * (hw - 0.04), run[-1], zd + 1.0)], 0.016, seg=8)
                    ext.tube(rail, [(s * (hw - 0.04), run[0], zd + 0.52), (s * (hw - 0.04), run[-1], zd + 0.52)], 0.011, seg=6)
            while y <= hl - 0.1:
                if any(a < y < b for a, b in cabs):
                    flush()
                    run = []
                else:
                    ext.cyl(rail, (s * (hw - 0.04), y, zd), (s * (hw - 0.04), y, zd + 1.0), 0.014, seg=8)
                    run.append(y)
                y += 1.05
            flush()
        for e in (1, -1):
            yb = e * hl
            ext.rbox(sp["beam"], (-hw, hw), sorted((yb - e * 0.02, yb + e * 0.14)), (0.9, zd - 0.2), r=0.02)
            sl.cbc(ext, yb + e * 0.14, e, e * (sp["LB"] / 2 - 0.02))
            sl.side_buffers(ext, yb + e * 0.14, e, e * sp["LB"] / 2)
            sl.hoses(ext, yb + e * 0.14, e)
            if sp["guard"] == "mesh":
                bl.mesh_cowcatcher(ext, yb + e * 0.1, e, hw=hw - 0.15)
            else:
                bl.plate_cowcatcher(ext, yb + e * 0.1, e, hw=hw - 0.1)
            cab_end = any(c["k"] == "cab" and ((c["y1"] > hl - 0.5) if e > 0 else (c["y0"] < -hl + 0.5)) for c in sp["sections"])
            if not cab_end:
                ext.tube(rail, [(-hw + 0.04, yb - e * 0.05, zd), (-hw + 0.04, yb - e * 0.05, zd + 1.0), (-0.45, yb - e * 0.05, zd + 1.0), (-0.45, yb - e * 0.05, zd)], 0.016, seg=8)
                ext.tube(rail, [(hw - 0.04, yb - e * 0.05, zd), (hw - 0.04, yb - e * 0.05, zd + 1.0), (0.45, yb - e * 0.05, zd + 1.0), (0.45, yb - e * 0.05, zd)], 0.016, seg=8)
            for s in (1, -1):
                for z in (0.5, 0.9, 1.3):
                    ext.rbox("AB_SteelDark", sorted((s * (hw - 0.02), s * (hw - 0.42))), sorted((yb - e * 0.72, yb - e * 0.22)), (z - 0.03, z), r=0.006, seg=1)
                for yy in (yb - e * 0.72, yb - e * 0.22):
                    ext.rbox("AB_Under", sorted((s * (hw - 0.02), s * (hw - 0.05))), (yy - 0.015, yy + 0.015), (0.44, zd - 0.2), r=0.004, seg=1)
                    ext.tube(rail, [(s * (hw - 0.03), yy, zd), (s * (hw - 0.03), yy, zd + 1.0)], 0.014, seg=6)
                ext.tube("AB_Steel", [(s * 1.25, yb + e * 0.15, 1.25), (s * 0.4, yb + e * 0.2, 1.27), (s * 0.3, yb + e * 0.26, 1.15)], 0.012, seg=6)
                ext.cyl("AB_SteelDark", (s * 0.75, yb + e * 0.14, 1.36), (s * 0.75, yb + e * 0.2, 1.36), 0.06, seg=12)       # MU receptacle
        # fuel tank, air reservoirs, battery boxes between the bogies
        kind, tl, tw = sp["tank"]
        if kind == "cyl":
            for s in (1, -1):
                pass
            ext.cyl("AB_Under", (0, -tl, 0.42 + tw), (0, tl, 0.42 + tw), tw, seg=28)
            ext.sphere("AB_Under", (0, -tl, 0.42 + tw), tw, seg=28, rings=8, scale=(1, 1, 1))
            ext.sphere("AB_Under", (0, tl, 0.42 + tw), tw, seg=28, rings=8, scale=(1, 1, 1))
            for yy in (-tl * 0.6, tl * 0.6):
                ext.rbox("AB_SteelDark", (-tw - 0.02, tw + 0.02), (yy - 0.04, yy + 0.04), (0.42 + tw, zd - 0.2), r=0.01, seg=1)
            ext.cyl("AB_Yellow", (tw * 0.7, tl * 0.5, 0.42 + tw * 1.7), (tw * 0.95, tl * 0.5, 0.42 + tw * 1.9), 0.05, seg=10)
            xr = max(tw + 0.28, 0.9)
        else:
            ext.rbox("AB_Under", (-tw / 2, tw / 2), (-tl, tl), (0.42, 1.2), r=0.12, seg=3)
            for s in (1, -1):
                ext.rbox("AB_SteelDark", sorted((s * (tw / 2 - 0.01), s * (tw / 2 + 0.012))), (-0.3, 0.3), (0.62, 1.05), r=0.01, seg=1)
                ext.cyl("AB_Yellow", (s * (tw / 2 - 0.2), tl - 0.4, 1.2), (s * (tw / 2 - 0.2), tl - 0.4, 1.28), 0.06, seg=12)
            xr = None
        for s in (1, -1):
            if xr:
                ext.cyl("AB_SteelDark", (s * xr, -tl * 0.9, 1.22), (s * xr, tl * 0.9, 1.22), 0.2, seg=20)
                ext.sphere("AB_SteelDark", (s * xr, -tl * 0.9, 1.22), 0.2, seg=20, rings=6)
                ext.sphere("AB_SteelDark", (s * xr, tl * 0.9, 1.22), 0.2, seg=20, rings=6)
            for e in (1, -1):
                ya, yb2 = sorted((e * (tl + 0.25), e * (tl + 1.25)))
                ext.rbox("AB_Under", sorted((s * 0.75, s * (hw - 0.2))), (ya, yb2), (0.7, zd - 0.22), r=0.03)
                ext.rbox("AB_SteelDark", sorted((s * (hw - 0.205), s * (hw - 0.185))), (ya + 0.08, yb2 - 0.08), (0.78, zd - 0.32), r=0.005, seg=1)
            for zz, rr in ((1.38, 0.018), (1.32, 0.012)):
                ext.tube("AB_Black", [(s * (hw - 0.26), -self.hl + 0.4, zz), (s * (hw - 0.26), self.hl - 0.4, zz)], rr, seg=6)
            for k in range(4):                      # jacking pads
                yy = (-1 if k < 2 else 1) * (sp["bogie_c"] / 2 + (1.9 if k % 2 else -2.9))
                ext.rbox("AB_Yellow", sorted((s * (hw - 0.2), s * (hw + 0.004))), (yy - 0.12, yy + 0.12), (zd - 0.42, zd - 0.34), r=0.006, seg=1)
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

    def build(self):
        sp = self.sp
        for sec in sp["sections"]:
            getattr(self, sec["k"])(sec)
        self.deck_and_ends()
        sl.finish_vehicle(self.root, self.c, self.shells[0], [self.ext, self.dec, self.inn, self.glass], self.weather, self.col, self.shells[1:])
        for yb in (sp["bogie_c"] / 2, -sp["bogie_c"] / 2):
            ax = sp["axles"] if yb > 0 else tuple(-a for a in sp["axles"])
            bl.loco_bogie(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, ax, sp["bogie"], parent=self.root)
        return self.root


def build(name, parent_coll):
    bl.extra_materials()
    ints.materials()
    return DieselLoco(SPECS[name], parent_coll).build()
