"""LHB coach variants built on the Amrit Bharat coach generator (coach.py).

Shell dimensions are the standard LHB ones already used there: 23,540 mm body,
24,000 mm over couplers, 3,240 mm wide, 4,039 mm high, 14,900 mm bogie centres,
FIAT bogies with 915 mm wheels. Each variant sets a livery, a window type and an
interior layout.
"""
import math
from mathutils import Vector
import ablib
from ablib import MB, coll, empty, rrect, plane_x, side_text, front_text, _mk
import coach
import interiors as ints
from coach import W, WI, T, ZB, ZF, ZCANT, ZTOP, HALF, PITCH, Y0_BAYS, WIN_Z, roof_inner

LHB = ["Body length 23,540 mm", "Length over couplers 24,000 mm", "Width 3,240 mm", "Height 4,039 mm",
       "Bogie centres 14,900 mm", "FIAT bogies, wheelbase 2,560 mm, wheel diameter 915 mm", "Max speed 160 km/h (design)"]
SRC = ["https://en.wikipedia.org/wiki/LHB_coach", "https://rskr.irimee.in/sites/default/files/LHB%20SHELL.pdf"]
EST = ["Window size and spacing", "Door, toilet and equipment positions", "Interior fittings and seat/berth dimensions",
       "Exact livery band heights and colours (from photographs)"]

V = {
    "TEJAS_CC": dict(lay="CC", label="AC CHAIR CAR", label_hi="वातानुकूलित कुर्सी यान", code="C1", train="TEJAS EXPRESS", train_hi="तेजस एक्सप्रेस",
                     body="AB_TejasWrap", roof="AB_PaintGrey", bands=[], door="AB_TejasWrap", text="AB_PaintMaroon", seat="#1F4FA0",
                     frame="AB_Black", logo=("TEJAS", "AB_TejasGold"),
                     title="Tejas Express LHB AC chair car", notes="Livery after the Tejas vinyl wrap as photographed: yellow-orange all over "
                     "with fine wavy orange lines (a tiling texture; the sunburst and paisley motifs of the real wrap are not reproduced), "
                     "black window frames, grey roof. 3+2 seating, 78 seats, sealed windows, roof-mounted AC units."),
    "HUMSAFAR_3A": dict(lay="3A", label="AC 3 TIER", label_hi="वातानुकूलित 3 टियर", code="B1", train="HUMSAFAR EXPRESS", train_hi="हमसफर एक्सप्रेस",
                        body="AB_HumWrap", roof="AB_PaintGrey", bands=[(1.12, 1.36, "AB_TejasYellow"), (1.36, 1.46, "AB_TejasOrange")],
                        door="AB_HumWrap", text="AB_PaintNavy", seat="#27508C", frame="AB_Alu", logo=("हमसफर", "AB_PaintNavy"),
                        title="Humsafar Express LHB AC 3-tier coach", notes="Livery after the Humsafar vinyl wrap as photographed: turquoise with a "
                        "lighter damask pattern (a tiling texture standing in for the real motif), a yellow and orange band along the bottom "
                        "edge (straight here, wavy on the real coach), bright metal window frames. Ten bays, 80 berths."),
    "GARIBRATH_3A": dict(lay="3A", label="A.C. 3 TIER", label_hi="वातानुकूलित 3 टियर", code="G1", train="GARIB RATH", train_hi="गरीब रथ",
                         body="AB_PaintGreen", roof="AB_PaintGrey", bands=[(2.03, 3.05, "AB_PaintYellow")], door="AB_PaintGreen",
                         text="AB_PaintYellow", seat="#2A6E46", frame="AB_Rubber", big_label=True,
                         title="Garib Rath AC 3-tier coach on the LHB shell", notes="Livery as photographed on Garib Rath stock: green with a yellow "
                         "band at window level and large yellow class lettering above it. The photographs are of ICF-built coaches; the "
                         "scheme is applied here to the LHB shell. Ten bays, 80 berths."),
    "ANTYODAYA_GS": dict(lay="GS", label="SECOND CLASS", label_hi="द्वितीय श्रेणी", code="GS", train="ANTYODAYA EXPRESS", train_hi="अंत्योदय एक्सप्रेस",
                         body="AB_PaintMaroon", roof="AB_PaintGrey", bands=[(1.62, 1.92, "AB_PaintYellow")], door="AB_PaintMaroon",
                         text="AB_PaintYellow", seat="#B5301E", frame="AB_Rubber",
                         title="Antyodaya Express LHB unreserved (general) coach", notes="Livery: maroon-red with a yellow band, after the launch "
                         "scheme (the height of the band is estimated from a partial photograph). Non-AC: barred windows, ceiling fans and "
                         "roof ventilators; cushioned seats and luggage racks."),
    "VISTADOME": dict(lay="VISTA", label="VISTADOME", label_hi="विस्टाडोम", code="EV1", train="VISTADOME", train_hi="विस्टाडोम",
                      body="AB_VistaBlue", roof="AB_PaintGrey", bands=[(1.12, 1.4, "AB_TejasYellow")], door="AB_VistaBlue", text="AB_PaintWhite",
                      seat="#C2241E", frame="AB_Black",
                      title="LHB Vistadome coach", notes="Wide tall windows, glass roof panels and a glazed observation end; 44 seats in a 2+2 "
                      "layout. Livery: blue with a yellow lower band, after the South Western Railway coaches photographed."),
    "PANTRY": dict(lay="PANTRY", label="AC HOT BUFFET CAR", label_hi="वातानुकूलित रसोई यान", code="PC", train="RAJDHANI EXPRESS", train_hi="राजधानी एक्सप्रेस",
                   body="AB_RajRed", roof="AB_PaintGrey", bands=[(1.12, 1.95, "AB_PaintGrey")], door="AB_RajRed", text="AB_PaintBlack",
                   seat="#2A2E35", frame="AB_Alu", big_label=True,
                   title="LHB AC hot buffet (pantry) car", notes="Rajdhani-type LHB livery as photographed: red above a grey lower band, grey "
                   "roof, AC HOT BUFFET CAR lettered high on the side, very few windows on the kitchen side. Kitchen with counters, "
                   "ovens, sinks and stores along a side corridor."),
    "EOG": dict(lay="EOG", label="GENERATOR CAR", label_hi="जनरेटर यान", code="EOG", train="RAJDHANI EXPRESS", train_hi="राजधानी एक्सप्रेस",
                body="AB_RajRed", roof="AB_PaintGrey", bands=[(1.12, 1.95, "AB_PaintGrey")], door="AB_RajRed", text="AB_PaintBlack",
                seat="#2A2E35", frame="AB_Alu",
                title="LHB end-on-generation power car with luggage and guard compartments",
                notes="Rajdhani-type LHB livery: red above a grey lower band. Two diesel generator sets behind large louvred side panels "
                "with roof radiator fans and exhausts, a luggage room with sliding doors and a guard's compartment."),
}
CAMS = {"CC": (0.25, 8.3, -9), "VISTA": (0.0, 8.3, -9), "PANTRY": (-0.2, 8.9, -9), "EOG": (1.22, 8.2, -2), "3A": (0.68, 8.3, -9), "GS": (0.68, 8.3, -9)}
for k, v in V.items():
    v["cam"] = CAMS[v["lay"]]
    v["docs"] = dict(title=v["title"], official=LHB, estimated=EST, sources=SRC, notes=v["notes"])
SPECS = V


def materials(lv):
    ints.materials()
    _mk("AB_TejasYellow", "#E8A318", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_TejasOrange", "#D8541A", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_WinBand", "#2E3033", rough=0.42, coat=0.15, tex="paint", nrm="paint_n")
    _mk("AB_HumTeal", "#2AA39C", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_TejasWrap", "#F0A21C", rough=0.42, coat=0.2, tex="tejas", nrm="paint_n", nstr=0.5)
    _mk("AB_TejasGold", "#B8791A", metal=0.6, rough=0.4)
    _mk("AB_HumWrap", "#48BDB6", rough=0.42, coat=0.2, tex="damask", nrm="paint_n", nstr=0.5)
    _mk("AB_VistaBlue", "#2C6FB5", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_RajRed", "#B3261E", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_BoardCream", "#E9E2C4", rough=0.5)
    _mk("AB_Berth", lv["seat"], rough=0.6, tex="leather")
    _mk("AB_Seat", lv["seat"], rough=0.6, tex="leather")
    _mk("AB_BerthSeam", "#15171A", rough=0.7)
    _mk("AB_Carpet", "#3B4654", rough=0.9, tex="leather")


def extra_shots(key, x):
    lay = V[key]["lay"]
    out = {}
    if lay in ("CC", "3A", "GS", "VISTA"):
        out["vestibule"] = dict(loc=(x + 0.0, 11.25, 3.0), target=(x, 9.5, 2.0), lens=14, inside=True)
    if lay == "3A":
        out["bay"] = dict(loc=(x + 0.75, 0.87, 2.9), target=(x - 1.6, 0.87, 2.25), lens=14, inside=True)
    if lay == "EOG":
        out["guard"] = dict(loc=(x + 0.3, -8.0, 2.95), target=(x - 0.2, -11.5, 2.2), lens=14, inside=True)
        out["luggage"] = dict(loc=(x + 0.9, -2.4, 2.95), target=(x - 0.4, -7.6, 2.0), lens=14, inside=True)
    if lay == "PANTRY":
        out["corridor"] = dict(loc=(x + 1.12, 9.0, 2.95), target=(x + 1.05, -9.0, 2.3), lens=14, inside=True)
    if lay == "VISTA":
        out["lounge"] = dict(loc=(x + 0.0, -7.6, 2.95), target=(x, -11.5, 2.3), lens=14, inside=True)
    return out


class Variant(coach.Coach):
    def __init__(self, key, parent_coll):
        lv = self.lv = V[key]
        self.kind = {"GS": "GS", "3A": "SL"}.get(lv["lay"], "SL")
        self.name = "IR_LHB_" + key
        self.c = coll(self.name, parent_coll)
        self.root = empty(self.name, (0, 0, 0), self.c)
        n = self.name
        self.ext, self.dec, self.inn = MB(n + "_Exterior"), MB(n + "_Decals"), MB(n + "_Interior")
        self.glass, self.col, self.cut = MB(n + "_Glass"), MB(n + "_Collision-colonly"), MB(n + "_cutter")
        self.doors, self.movers, self.win_spans = [], [], {1: [], -1: []}
        self.roof_vents = lv["lay"] == "GS"
        self.gutter_m = lv["roof"]
        self.door_m = lv["door"]
        self.stripe_m = lv["bands"][0][2] if lv["bands"] else lv["body"]
        # patch the generator's shell profile and livery for this build
        # (band edges at or below the floor line are coloured by height; they must not add ring points there)
        levels = sorted({z for a, b, _ in lv["bands"] for z in (a, b) if ZF + 0.02 < z < ZCANT - 0.02})

        def outer_ring():
            right = [(0, ZB), (W - 0.22, ZB), (W - 0.1, ZB + 0.03), (W - 0.03, ZB + 0.1), (W, ZF)] + [(W, z) for z in levels] + [(W, ZCANT)]
            right += coach.superellipse(0, ZCANT, W, ZTOP - ZCANT, coach.NSE, 18)[1:]
            return coach.mirror_ring(right)

        def shell_material(c, n):
            ac = abs(c.y)
            if abs(n.x) < 0.5 and W - T - 0.006 < abs(c.x) < W + 0.006 and ZF - 0.01 < c.z < ZCANT and ac < HALF - 0.1:
                return "AB_Rubber"
            if ac > HALF - T - 0.004:
                if abs(n.y) < 0.5:
                    return "AB_Rubber"
                return lv["body"] if c.y * n.y > 0 else "AB_Wall"
            d = Vector((c.x, 0.0, c.z - 2.6))
            if n.dot(d) < 0:
                if n.z > 0.5 and c.z < ZF:
                    return "AB_Floor"
                return "AB_Ceiling" if c.z > ZCANT else "AB_Wall"
            if n.z < -0.5 and c.z < ZB + 0.05:
                return "AB_Under"
            if c.z > ZCANT + 0.001:
                return lv["roof"]
            for a, b, m in lv["bands"]:
                if a <= c.z < b:
                    return m
            return lv["body"]
        coach.outer_ring = outer_ring
        coach.shell_material = shell_material
        coach.STRIPE = lv["bands"][0][:2] if lv["bands"] else (1.5, 2.03)

    # ------------------------------------------------------------ windows
    def window(self, s, yc, w, z0=WIN_Z[0], z1=WIN_Z[1], kind="barred"):
        if kind != "sealed":
            return super().window(s, yc, w, z0, z1, kind)
        h, zc = z1 - z0, (z0 + z1) / 2
        P = plane_x(0)
        hole = rrect(w, h, 0.1, 6, yc, zc)
        self.cut.prism("AB_Black", hole, P, s * (W - T - 0.1), s * (W + 0.1))
        self.win_spans[s].append((yc - w / 2, yc + w / 2))
        self.ext.frame(self.lv.get("frame", "AB_Rubber"), rrect(w + 0.09, h + 0.09, 0.145, 6, yc, zc), hole, P, s * W, s * (W + 0.009))
        self.inn.frame("AB_WallGrey", rrect(w + 0.1, h + 0.1, 0.14, 6, yc, zc), rrect(w - 0.03, h - 0.03, 0.09, 6, yc, zc), P, s * (WI - 0.014), s * WI)
        self.glass.face("AB_GlassTint", [(s * (W - 0.012), y, z) for y, z in hole])
        self.glass.face("AB_Glass", [(s * (WI + 0.006), y, z) for y, z in hole])
        if self.lv["lay"] in ("CC", "3A"):
            self.inn.box("AB_BlindBlue" if self.lv["lay"] == "CC" else "AB_Linen", sorted((s * (WI - 0.02), s * (WI - 0.012))),
                         (yc - w / 2 + 0.02, yc + w / 2 - 0.02), (z1 - 0.26, z1 - 0.02))
        # roller blind housing
        self.inn.rbox("AB_WallGrey", sorted((s * (WI - 0.045), s * WI)), (yc - w / 2 - 0.03, yc + w / 2 + 0.03), (z1 + 0.04, z1 + 0.1), r=0.012, seg=1)

    # ------------------------------------------------------------ layouts
    def layout(self):
        lay = self.lv["lay"]
        if lay in ("GS",):
            self.vestibule_end(1)
            self.vestibule_end(-1)
            self.bays("GS")
        elif lay == "3A":
            self.vestibule_end(1)
            self.vestibule_end(-1)
            self.bays_ac()
        elif lay == "CC":
            self.vestibule_end(1)
            self.vestibule_end(-1)
            self.saloon(rows=16, pitch=1.05, left=3, right=2)
        elif lay == "VISTA":
            self.vestibule_end(1)
            self.saloon(rows=11, pitch=1.3, left=2, right=2, vista=True)
        elif lay == "PANTRY":
            self.pantry()
        elif lay == "EOG":
            self.eog()

    def bays_ac(self, n=10):
        bounds = [Y0_BAYS + i * PITCH for i in range(n + 1)]
        for i, yb in enumerate(bounds):
            self.partition(yb, -WI, 0.33, ZF + 2.3)
            self.partition(yb, 1.0, WI, ZF + 2.05, t=0.03)
            if 0 < i < n:
                self.ladder(0.33, yb, 1, ZF + 1.95)
        for i in range(n):
            y0, y1 = bounds[i], bounds[i + 1]
            yc = (y0 + y1) / 2
            self.window(-1, yc, 1.2, 2.2, 2.92, kind="sealed")
            self.window(1, yc, 1.2, 2.2, 2.92, kind="sealed")
            self.sleeper_bay(y0, y1, yc, first=i * 8 + 1)
            for ya_, yb_ in ((y0 + 0.025, y0 + 0.645), (y1 - 0.645, y1 - 0.025)):
                ints.bedding(self.inn, -WI + 0.06, 0.3, ya_, yb_, ZF + 1.93)
                self.inn.rbox("AB_Lamp", (-WI + 0.03, -WI + 0.06), (ya_ + 0.2, ya_ + 0.32), (ZF + 1.2, ZF + 1.26), r=0.006, seg=1)
            self.night_lamp(-0.15, yc)
            self.snack_table(-WI + 0.005, -1.22, yc, ZF + 0.74)
            # curtain rail with a gathered curtain at each bay opening
            self.inn.tube("AB_Steel", [(0.34, y0 + 0.03, ZF + 2.0), (0.34, y1 - 0.03, ZF + 2.0)], 0.008, seg=6)
            for yy in (y0 + 0.07, y1 - 0.07):
                self.inn.rbox("AB_Carpet", (0.31, 0.37), (yy - 0.05, yy + 0.05), (ZF + 0.5, ZF + 2.0), r=0.02, seg=2)
        self.ac_ceiling(Y0_BAYS, -Y0_BAYS)

    def ac_ceiling(self, y0, y1):
        """Lowered AC duct with diffuser grilles and continuous LED strips."""
        zc = roof_inner(0.0) - 0.004
        self.inn.rbox("AB_Ceiling", (-0.55, 0.55), (y0, y1), (zc - 0.09, zc), r=0.02, seg=1)
        k = y0 + 0.5
        while k < y1 - 0.5:
            self.inn.box("AB_SteelDark", (-0.2, 0.2), (k, k + 0.6), (zc - 0.093, zc - 0.09))
            for j in range(6):
                self.inn.box("AB_WallGrey", (-0.19, 0.19), (k + 0.03 + j * 0.095, k + 0.07 + j * 0.095), (zc - 0.097, zc - 0.093))
            k += 1.74
        for x in (-0.68, 0.68):
            self.inn.box("AB_Lamp", (x - 0.04, x + 0.04), (y0 + 0.05, y1 - 0.05), (zc - 0.035, zc - 0.03))

    def seat(self, x, y, face, w=0.47, rec=0.1):
        mb = self.inn
        mb.rbox("AB_SteelDark", (x - w / 2 + 0.06, x + w / 2 - 0.06), (y - 0.18, y + 0.18), (ZF, ZF + 0.3), r=0.01, seg=1)
        mb.rbox("AB_Seat", (x - w / 2 + 0.02, x + w / 2 - 0.02), (y - 0.24, y + 0.24), (ZF + 0.3, ZF + 0.44), r=0.04, seg=3)
        yb = y - face * 0.24
        mtx = None
        pts = [(yb, ZF + 0.4), (yb - face * 0.1, ZF + 0.4), (yb - face * (0.1 + rec), ZF + 1.2), (yb - face * rec, ZF + 1.22)]
        if face < 0:
            pts.reverse()
        mb.prism_yz("AB_Seat", pts, x - w / 2 + 0.03, x + w / 2 - 0.03)
        mb.rbox("AB_White", (x - 0.13, x + 0.13), sorted((yb - face * (rec - 0.012), yb - face * (rec + 0.02))), (ZF + 0.98, ZF + 1.2), r=0.01, seg=1)
        for dx in (-w / 2, w / 2):
            mb.rbox("AB_Console", (x + dx - 0.02, x + dx + 0.02), sorted((y - face * 0.2, y + face * 0.2)), (ZF + 0.56, ZF + 0.6), r=0.012, seg=1)
        # fold-down tray on the seat back (for the passenger behind)
        mb.rbox("AB_WallGrey", (x - 0.16, x + 0.16), sorted((yb - face * (rec * 0.6 + 0.1), yb - face * (rec * 0.6 + 0.12))), (ZF + 0.66, ZF + 0.9), r=0.008, seg=1)
        if self.lv["lay"] == "CC":
            # lumbar inset on the front of the backrest, entertainment screen and magazine net on its back
            for za, zb_ in ((0.52, 0.72), (0.72, 0.95)):
                ya_ = yb - face * rec * (za - 0.4) / 0.82 + face * 0.006
                yb2 = yb - face * rec * (zb_ - 0.4) / 0.82 + face * 0.006
                mb.face("AB_SeatInset", [(x - 0.09, ya_, ZF + za), (x + 0.09, ya_, ZF + za), (x + 0.09, yb2, ZF + zb_), (x - 0.09, yb2, ZF + zb_)])
            ys_ = yb - face * (0.1 + rec * 0.8)
            mb.rbox("AB_WallGrey", (x - 0.15, x + 0.15), sorted((ys_, ys_ - face * 0.035)), (ZF + 0.94, ZF + 1.17), r=0.012, seg=1)
            mb.box("AB_Tv", (x - 0.12, x + 0.12), sorted((ys_ - face * 0.035, ys_ - face * 0.037)), (ZF + 0.97, ZF + 1.14))
            mb.box("AB_Black", (x - 0.14, x + 0.14), sorted((yb - face * 0.105, yb - face * 0.115)), (ZF + 0.46, ZF + 0.62))

    def saloon(self, rows, pitch, left, right, vista=False):
        """Open saloon with rows of reclining seats, overhead racks and sealed windows."""
        ya, yb = (Y0_BAYS, -Y0_BAYS) if not vista else (-HALF + 1.2, -Y0_BAYS)
        n_win = 10 if not vista else 7
        wp = (yb - ya) / n_win
        for i in range(n_win):
            yc = ya + (i + 0.5) * wp
            for s in (1, -1):
                if vista:
                    self.window(s, yc, wp - 0.3, 2.06, 3.15, kind="sealed")   # (clear of the band edge at 2.0)
                else:
                    self.window(s, yc, 1.25, 2.15, 2.95, kind="sealed")
        seat_w = 0.47
        xl = [-WI + 0.06 + seat_w * (k + 0.5) for k in range(left)]
        xr = [WI - 0.06 - seat_w * (k + 0.5) for k in range(right)]
        y0 = (ya + yb) / 2 - (rows - 1) * pitch / 2
        for r in range(rows):
            y = y0 + r * pitch
            face = 1 if r >= rows // 2 or vista else -1
            for x in xl + xr:
                self.seat(x, y, face, seat_w)
        self.col.box("AB_Black", (-WI, xl[-1] + seat_w / 2), (y0 - 0.3, y0 + (rows - 1) * pitch + 0.3), (ZF, ZF + 0.45))
        self.col.box("AB_Black", (xr[-1] - seat_w / 2, WI), (y0 - 0.3, y0 + (rows - 1) * pitch + 0.3), (ZF, ZF + 0.45))
        self.inn.box("AB_Carpet", (xl[-1] + seat_w / 2 + 0.02, xr[-1] - seat_w / 2 - 0.02), (ya, yb), (ZF, ZF + 0.003))
        if not vista:
            for s in (1, -1):       # overhead luggage racks
                self.inn.rbox("AB_WallGrey", sorted((s * (WI - 0.5), s * (WI - 0.01))), (ya + 0.1, yb - 0.1), (ZF + 1.85, ZF + 1.88), r=0.01, seg=1)
                self.inn.tube("AB_Steel", [(s * (WI - 0.5), ya + 0.1, ZF + 1.9), (s * (WI - 0.5), yb - 0.1, ZF + 1.9)], 0.012, seg=6)
                k = ya + 0.4
                while k < yb:
                    self.inn.tube("AB_Steel", [(s * (WI - 0.5), k, ZF + 1.9), (s * (WI - 0.02), k, ZF + 2.15)], 0.008, seg=5)
                    k += 1.2
            self.ac_ceiling(ya, yb)
            for e in (1, -1):
                ints.glass_door(self.inn, self.glass, e * 9.1 - e * 0.04, -0.45, 0.45, ZF, ZF + 2.03)
                for sx in (1, -1):         # reading-light / call-button strip under each rack
                    self.inn.box("AB_WallGrey", sorted((sx * (WI - 0.5), sx * (WI - 0.2))), (ya + 0.2, yb - 0.2), (ZF + 1.82, ZF + 1.85))
            for e in (1, -1):       # bulkhead display at each end of the saloon
                yy = e * (-Y0_BAYS + 0.37)
                self.inn.rbox("AB_Black", (-0.4, 0.4), sorted((yy, yy - e * 0.03)), (ZF + 2.05, ZF + 2.25), r=0.01)
                self.inn.box("AB_LED", (-0.37, 0.37), sorted((yy - e * 0.03, yy - e * 0.032)), (ZF + 2.08, ZF + 2.22))
        else:
            # entrance end: luggage rack and mini pantry; overhead displays; lounge rail
            mb_ = self.inn
            for z in (0.45, 0.95, 1.45):
                mb_.rbox("AB_Stainless", (-WI + 0.02, -WI + 0.62), (6.5, 8.5), (ZF + z, ZF + z + 0.03), r=0.008, seg=1)
            for yy in (6.5, 7.5, 8.5):
                mb_.tube("AB_Stainless", [(-WI + 0.6, yy, ZF), (-WI + 0.6, yy, ZF + 1.5)], 0.014, seg=6)
            mb_.rbox("AB_Stainless", (WI - 0.62, WI - 0.02), (6.5, 8.5), (ZF, ZF + 0.9), r=0.01, seg=1)
            mb_.rbox("AB_Stainless", (WI - 0.6, WI - 0.02), (6.55, 7.25), (ZF + 0.9, ZF + 1.75), r=0.01, seg=1)      # fridge
            mb_.rbox("AB_Black", (WI - 0.55, WI - 0.05), (7.45, 7.95), (ZF + 0.9, ZF + 1.2), r=0.015)                # oven
            mb_.rbox("AB_Black", (WI - 0.4, WI - 0.1), (8.1, 8.4), (ZF + 0.9, ZF + 1.3), r=0.02)                   # coffee machine
            self.col.box("AB_Black", (WI - 0.62, WI), (6.5, 8.5), (ZF, ZF + 0.9))
            for yy in (5.9, 1.0, -3.9):
                for sx in (-0.75, 0.75):
                    ints.tv(mb_, sx, yy, ZF + 2.05, -1, w=0.6)
            mb_.tube("AB_Stainless", [(-WI + 0.1, -HALF + 0.3, ZF + 1.0), (-0.5, -HALF + 0.3, ZF + 1.0)], 0.018, seg=8)
            mb_.tube("AB_Stainless", [(0.5, -HALF + 0.3, ZF + 1.0), (WI - 0.1, -HALF + 0.3, ZF + 1.0)], 0.018, seg=8)
            for sx in (-WI + 0.1, -0.5, 0.5, WI - 0.1):
                mb_.cyl("AB_Stainless", (sx, -HALF + 0.3, ZF), (sx, -HALF + 0.3, ZF + 1.0), 0.016, seg=8)
            # glass roof panels between ribs, and a fully glazed observation end with a lounge
            for i in range(n_win):
                yc = ya + (i + 0.5) * wp
                for s in (1, -1):
                    xa, xb = sorted((s * 0.35, s * 1.18))      # keep the cutter's winding the same on both sides
                    r = [(xa, yc - wp / 2 + 0.18), (xb, yc - wp / 2 + 0.18), (xb, yc + wp / 2 - 0.18), (xa, yc + wp / 2 - 0.18)]
                    self.cut.prism("AB_Black", r, ablib.plane_z(0), 3.3, 4.2)
                    zz = lambda x: coach.ZCANT + (ZTOP - ZCANT) * max(0.0, 1 - (abs(x) / W) ** coach.NSE) ** (1 / coach.NSE) - 0.012
                    self.glass.face("AB_GlassTint", [(x, y, zz(x)) for x, y in r])
            ye = -HALF
            for xc in (-0.98, 0.98):          # either side of the gangway; cutters must not overlap each other
                r = rrect(0.92, 1.35, 0.1, 5, xc, 2.45)
                self.cut.prism("AB_Black", r, ablib.plane_y(0), ye - 0.2, ye + 0.2)
                self.glass.face("AB_GlassTint", [(x, ye + 0.02, z) for x, z in r])
                self.ext.frame("AB_Rubber", rrect(1.0, 1.43, 0.14, 5, xc, 2.45), r, ablib.plane_y(0), ye, ye - 0.01)
            self.inn.box("AB_Carpet", (-WI, WI), (-HALF + T, ya + 0.6), (ZF, ZF + 0.003))
            for s in (1, -1):
                self.inn.rbox("AB_Seat", sorted((s * 0.5, s * (WI - 0.05))), (-HALF + 0.45, -HALF + 0.95), (ZF + 0.25, ZF + 0.45), r=0.05, seg=3)
            for x in (-0.68, 0.68):
                zc = roof_inner(x) - 0.004
                self.inn.box("AB_Lamp", (x - 0.04 if abs(x) > 2 else -0.04, 0.04), (ya, yb), (roof_inner(0) - 0.01, roof_inner(0) - 0.005))

    def pantry(self):
        self.vestibule_end(1, toilets=False)
        self.vestibule_end(-1, toilets=False)
        xk = 0.62                                  # kitchen | corridor partition
        self.long_wall(xk, -9.6, 9.6, m="AB_SMC")
        self.cross_wall(9.6, -WI, xk, m="AB_SMC")
        self.cross_wall(-9.6, -WI, xk, m="AB_SMC")
        for i in range(8):
            yc = -7.7 + i * 2.2
            self.window(1, yc, 1.2, 2.2, 2.92, kind="sealed")
            if i in (1, 4, 6):
                self.window(-1, yc, 0.8, 2.45, 2.92, kind="sealed")
        mb = self.inn
        # counters with ovens / sinks along the body side, storage and fridges on the corridor side
        mb.rbox("AB_Alu", (-WI + 0.01, -WI + 0.72), (-9.3, 9.3), (ZF, ZF + 0.88), r=0.01, seg=1)
        mb.box("AB_Steel", (-WI + 0.0, -WI + 0.74), (-9.32, 9.32), (ZF + 0.88, ZF + 0.9))
        for k in range(12):
            y = -9.0 + k * 1.52
            mb.box("AB_Black", (-WI + 0.722, -WI + 0.724), (y, y + 0.004), (ZF + 0.05, ZF + 0.85))
            mb.rbox("AB_Steel", (-WI + 0.722, -WI + 0.74), (y + 0.6, y + 0.9), (ZF + 0.7, ZF + 0.72), r=0.004, seg=1)
            if k % 3 == 0:
                mb.rbox("AB_SteelDark", (-WI + 0.1, -WI + 0.62), (y + 0.2, y + 1.1), (ZF + 0.9, ZF + 1.35), r=0.02)
                mb.box("AB_BlackGloss", (-WI + 0.62, -WI + 0.622), (y + 0.3, y + 1.0), (ZF + 0.98, ZF + 1.28))
            elif k % 3 == 1:
                mb.rbox("AB_Steel", (-WI + 0.15, -WI + 0.6), (y + 0.3, y + 1.0), (ZF + 0.78, ZF + 0.885), r=0.03)
                mb.tube("AB_Steel", [(-WI + 0.1, y + 0.65, ZF + 0.9), (-WI + 0.1, y + 0.65, ZF + 1.15), (-WI + 0.3, y + 0.65, ZF + 1.12)], 0.012, seg=6)
            else:
                for j in range(2):
                    mb.cyl("AB_Black", (-WI + 0.25 + j * 0.25, y + 0.6, ZF + 0.9), (-WI + 0.25 + j * 0.25, y + 0.6, ZF + 0.92), 0.1, seg=16)
        mb.rbox("AB_Alu", (-WI + 0.01, -WI + 0.4), (-9.3, 9.3), (ZF + 1.65, ZF + 2.15), r=0.01, seg=1)
        for k in range(12):
            y = -9.0 + k * 1.52
            mb.box("AB_Black", (-WI + 0.402, -WI + 0.404), (y, y + 0.004), (ZF + 1.67, ZF + 2.13))
        for a, b in ((-8.8, -6.9), (-2.2, 0.2), (5.0, 7.4)):
            mb.rbox("AB_Steel", (xk - 0.62, xk - 0.03), (a, b), (ZF, ZF + 1.95), r=0.01, seg=1)
            mb.box("AB_Black", (xk - 0.622, xk - 0.62), ((a + b) / 2, (a + b) / 2 + 0.004), (ZF + 0.05, ZF + 1.9))
        self.col.box("AB_Black", (-WI, -WI + 0.74), (-9.3, 9.3), (ZF, ZF + 0.9))
        for k in range(12):
            y = -9.0 + k * 1.52
            mb.box("AB_SteelDark", (-WI + 0.001, -WI + 0.004), (y - 0.004, y + 0.004), (ZF + 0.9, ZF + 1.65))      # stainless wall panel joints
            if k % 3 == 2:      # pots on the burners under an extraction canopy
                for j in range(2):
                    mb.cyl("AB_Stainless", (-WI + 0.25 + j * 0.25, y + 0.6, ZF + 0.92), (-WI + 0.25 + j * 0.25, y + 0.6, ZF + 1.08), 0.1, seg=16)
                mb.rbox("AB_Stainless", (-WI + 0.02, -WI + 0.76), (y + 0.1, y + 1.1), (ZF + 1.5, ZF + 1.64), r=0.02)
            if k % 3 == 1:      # water boiler beside the sink
                mb.cyl("AB_Stainless", (-WI + 0.2, y + 1.25, ZF + 0.9), (-WI + 0.2, y + 1.25, ZF + 1.4), 0.12, seg=16)
        for yy in (-9.1, -8.45, 8.45, 9.1):
            ints.crate_stack(mb, 0.36, yy, ZF, n=5)
        for yy in (-4.6, 2.6):   # serving hatches in the corridor partition, menu board
            mb.frame("AB_Stainless", rrect(1.0, 0.6, 0.03, 3, yy, ZF + 1.25), rrect(0.9, 0.5, 0.02, 3, yy, ZF + 1.25), plane_x(0), xk + 0.02, xk + 0.035)
            mb.box("AB_SteelDark", (xk + 0.02, xk + 0.022), (yy - 0.45, yy + 0.45), (ZF + 1.0, ZF + 1.5))
            mb.rbox("AB_Stainless", (xk + 0.02, xk + 0.2), (yy - 0.5, yy + 0.5), (ZF + 0.95, ZF + 0.98), r=0.006, seg=1)
        mb.box("AB_PaintNavy", (xk + 0.02, xk + 0.024), (-0.9, 0.7), (ZF + 1.1, ZF + 1.9))
        ints.plate_x(mb, "MENU", xk + 0.024, -0.1, ZF + 1.8, 1, size=0.08, m="AB_PaintNavy", tm="AB_White")
        for r_ in range(8):
            mb.box("AB_White", (xk + 0.024, xk + 0.026), (-0.75, -0.75 + 0.6 + 0.08 * ((r_ * 5) % 7)), (ZF + 1.66 - r_ * 0.07, ZF + 1.685 - r_ * 0.07))
        for yy in (-9.45, 9.45):
            mb.cyl("AB_Red", (WI - 0.14, yy, ZF + 0.3), (WI - 0.14, yy, ZF + 0.75), 0.065, seg=12)
        self.inn.box("AB_FloorAisle", (-WI + 0.74, xk - 0.02), (-9.5, 9.5), (ZF, ZF + 0.003))
        self.lamp_strip(-0.3, -9.4, 9.4, w=0.1)
        self.lamp_strip(1.15, -9.4, 9.4, w=0.08)
        # roof exhaust cowls over the cooking range
        for y in (-6.0, -1.5, 3.0):
            self.ext.rbox(self.lv["roof"], (-0.9, -0.3), (y, y + 0.9), (ZTOP - 0.15, ZTOP + 0.12), r=0.04, seg=2)

    def eog(self):
        self.vestibule_end(1, toilets=False)
        mb, ext = self.inn, self.ext
        self.cross_wall(8.6, -WI, WI, [(-0.4, 0.4, ZF + 1.95)], m="AB_WallGrey")
        self.cross_wall(-2.0, -WI, WI, [(-0.4, 0.4, ZF + 1.95)], m="AB_WallGrey")
        self.cross_wall(-7.6, -WI, WI, [(-0.4, 0.4, ZF + 1.95)], m="AB_WallGrey")
        # generator room: two DG sets, louvred body sides, roof radiator fans and exhausts
        for yg in (0.9, 5.6):
            ints.dg_set(mb, self.col, yg, ZF, roof_inner(0.0), e=1 if yg < 3 else -1)
            for s in (1, -1):
                for dy in (-0.8, 0.8):
                    self.louvre_panel(s, yg + dy, 1.35, 2.35, 1.5)
            for dy in (-0.65, 0.65):
                self.roof_fan(0.0, yg + dy, 0.55)
            ext.cyl("AB_Under", (0.3, yg + 1.5, ZTOP - 0.1), (0.3, yg + 1.5, ZTOP + 0.22), 0.1, seg=14)
        mb.rbox("AB_WallGrey", (-WI + 0.02, -WI + 0.5), (-1.7, 8.3), (ZF, ZF + 0.02), r=0.004, seg=1)
        ints.control_board(mb, WI - 0.36, 2.55, 3.95, ZF, -1)
        mb.rbox("AB_EquipGrey", (-WI + 0.02, -WI + 0.45), (2.7, 3.8), (ZF, ZF + 1.1), r=0.03)                 # fuel day tank
        mb.tube("AB_Copper", [(-WI + 0.25, 2.7, ZF + 0.9), (-WI + 0.25, 2.4, ZF + 0.9), (-0.5, 2.3, ZF + 0.6)], 0.02, seg=6)
        ints.plate_x(mb, "HSD", -WI + 0.452, 3.25, ZF + 0.8, 1)
        # guard's compartment: hand brake wheel, brake pipe gauge, emergency valve
        yg_ = -(HALF - T) + 0.06
        mb.lathe("AB_Red", (0.9, yg_ + 0.08, ZF + 1.1), (0, 1, 0), [(0.0, 0.2), (0.03, 0.2), (0.03, 0.23), (0.0, 0.23)], seg=22)
        mb.cyl("AB_SteelDark", (0.9, yg_, ZF + 1.1), (0.9, yg_ + 0.1, ZF + 1.1), 0.03, seg=10)
        ints.meter(mb, -0.9, yg_, ZF + 1.5, 1, r=0.08)
        mb.tube("AB_Red", [(-1.2, yg_ + 0.04, ZF + 1.35), (-1.2, yg_ + 0.04, ZF + 1.1), (-1.1, yg_ + 0.1, ZF + 1.05)], 0.014, seg=6)
        self.lamp_strip(0.0, -1.8, 8.4, w=0.1)
        # luggage room with sliding doors, then the guard's compartment at the far end
        for s in (1, -1):
            self.side_door(s, -4.8, 1.6, zt=3.10, kind="slide")
            self.window(s, -6.9, 0.6, 2.6, 2.95, kind="luggage")
            self.side_door(s, -10.9, 0.8)
            self.window(s, -9.0, 0.9, 2.2, 2.92, kind="sealed")
            for z in (0.35, 0.85, 1.35):
                mb.rbox("AB_Alu", sorted((s * (WI - 0.03), s * WI)), (-7.5, -5.8), (ZF + z, ZF + z + 0.07), r=0.008, seg=1)
        self.lamp_strip(0.0, -7.5, -2.1, w=0.1)
        mb.rbox("AB_WallGrey", (-WI + 0.01, -0.75), (-9.6, -8.5), (ZF + 0.72, ZF + 0.77), r=0.01)
        mb.rbox("AB_CabSeat", (-0.75, -0.3), (-9.3, -8.85), (ZF + 0.42, ZF + 0.52), r=0.03, seg=3)
        mb.rbox("AB_CabSeat", (-0.36, -0.28), (-9.3, -8.85), (ZF + 0.5, ZF + 1.05), r=0.03, seg=3)
        self.lamp_strip(0.0, -10.9, -7.8)
        # under-slung fuel tanks
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * 0.25, s * 1.25)), (-3.2, -0.9), (0.5, ZB - 0.02), r=0.08, seg=2)

    def louvre_panel(self, s, yc, w, zc, h):
        ext = self.ext
        ext.frame("AB_SteelDark", rrect(w + 0.08, h + 0.08, 0.04, 3, yc, zc), rrect(w, h, 0.02, 3, yc, zc), plane_x(0), s * W, s * (W + 0.02))
        ext.box("AB_Black", sorted((s * (W - 0.001), s * (W + 0.003))), (yc - w / 2, yc + w / 2), (zc - h / 2, zc + h / 2))
        for k in range(int(h / 0.06)):
            z = zc - h / 2 + 0.012 + k * 0.06
            ext.box("AB_Under", sorted((s * (W + 0.003), s * (W + 0.016))), (yc - w / 2 + 0.01, yc + w / 2 - 0.01), (z, z + 0.034))
        self.win_spans[s].append((yc - w / 2, yc + w / 2))

    def roof_fan(self, x, y, r):
        ext = self.ext
        ext.lathe("AB_SteelDark", (x, y, ZTOP - 0.02), (0, 0, 1), [(0.0, r), (0.1, r), (0.1, r + 0.04), (0.0, r + 0.04)], seg=28)
        ext.cyl("AB_Black", (x, y, ZTOP - 0.02), (x, y, ZTOP - 0.0), r, seg=28)
        for k in range(4):
            a = math.radians(45 * k)
            ext.tube("AB_Steel", [(x - r * math.cos(a), y - r * math.sin(a), ZTOP + 0.085), (x + r * math.cos(a), y + r * math.sin(a), ZTOP + 0.085)], 0.007, seg=4, caps=False)

    # ------------------------------------------------------------ exterior extras, lettering
    def roof_extra(self):
        if self.lv["lay"] in ("GS", "EOG"):
            return
        ext = self.ext
        for e in (1, -1):                  # roof-mounted AC package units
            yc = e * 8.6
            ext.rbox("AB_PaintGrey", (-1.0, 1.0), (yc - 1.1, yc + 1.1), (ZTOP - 0.1, ZTOP + 0.2), r=0.05, seg=2)
            for s in (1, -1):
                for k in range(8):
                    y = yc - 0.9 + k * 0.23
                    ext.box("AB_Under", sorted((s * 1.0, s * 1.004)), (y, y + 0.14), (ZTOP + 0.0, ZTOP + 0.16))
            for dy in (-0.5, 0.5):
                ext.cyl("AB_Black", (0, yc + dy, ZTOP + 0.2), (0, yc + dy, ZTOP + 0.205), 0.36, seg=24)
                ext.lathe("AB_SteelDark", (0, yc + dy, ZTOP + 0.2), (0, 0, 1), [(0.0, 0.36), (0.02, 0.36), (0.02, 0.39), (0.0, 0.39)], seg=24)
        # under-slung inverter / battery / water-raising equipment boxes
        for s in (1, -1):
            ext.rbox("AB_Under", sorted((s * 0.35, s * 1.3)), (5.6, 6.9), (0.55, ZB), r=0.04, seg=2)
            ext.rbox("AB_SteelDark", sorted((s * 1.29, s * 1.31)), (5.75, 6.75), (0.65, 1.0), r=0.005, seg=1)

    def decals_and_text(self):
        lv = self.lv
        tm = lv["text"]
        ext = self.ext
        for s in (1, -1):
            P = plane_x(s * (W + 0.0015))
            spans = self.win_spans[s] + [(dy - dw / 2, dy + dw / 2) for ds, dy, dw, _, _ in self.doors if ds == s]
            # coach number plates near the doors
            for e in (1, -1):
                yb = e * 9.15
                ext.rbox("AB_White", sorted((s * W, s * (W + 0.012))), (yb - 0.17, yb + 0.17), (3.08, 3.26), r=0.01)
                side_text(ext, lv["code"], 0.11, "AB_LocoRed", s * (W + 0.013), yb, 3.17, s)
                # yellow strip up the body end (CBC-fitted stock)
                pts = [(e * (HALF - 0.16), ZF + 0.05), (e * (HALF - 0.04), ZF + 0.05), (e * (HALF - 0.04), ZCANT - 0.05), (e * (HALF - 0.16), ZCANT - 0.05)]
                self.dec.decal("AB_PaintYellow", pts if s * e > 0 else pts[::-1], P, 0.0)
            # three destination boards above the windows: Hindi name, English name, route
            for k, (txt, deva) in enumerate(((lv["train_hi"], True), (lv["train"], False), (lv["label"], False))):
                yb = (k - 1) * 1.75 * s
                ext.rbox("AB_Alu", sorted((s * W, s * (W + 0.012))), (yb - 0.8, yb + 0.8), (3.1, 3.27), r=0.01)
                ext.box("AB_BoardCream", sorted((s * (W + 0.012), s * (W + 0.014))), (yb - 0.77, yb + 0.77), (3.115, 3.255))
                side_text(ext, txt, 0.085, "AB_LocoRed" if k != 1 else "AB_PaintNavy", s * (W + 0.015), yb, 3.185, s, deva=deva)
            if lv.get("big_label"):
                side_text(ext, lv["label_hi"], 0.2, tm, s * (W + 0.002), s * 6.4, 3.19, s, deva=True)
                side_text(ext, lv["label"], 0.17, tm, s * (W + 0.002), -s * 6.2, 3.19, s)
            zb = 1.78 if lv["lay"] != "VISTA" else 1.72
            if lv.get("logo"):
                side_text(ext, lv["logo"][0], 0.3, lv["logo"][1], s * (W + 0.003), 0.0, zb, s, deva=not lv["logo"][0].isascii())
            side_text(ext, "भारतीय रेल", 0.15, tm, s * (W + 0.002), -s * 5.2, zb, s, deva=True)
            side_text(ext, "INDIAN RAILWAYS", 0.11, tm, s * (W + 0.002), s * 5.4, zb, s)
            for e in (1, -1):
                c = Vector((s * (W + 0.003), e * 8.95, zb))
                ext.cyl("AB_White", c, c + Vector((s * 0.003, 0, 0)), 0.11, seg=24)
                ext.cyl("AB_FlagNavy", c + Vector((s * 0.003, 0, 0)), c + Vector((s * 0.005, 0, 0)), 0.085, seg=24)
                ext.cyl("AB_Yellow", c + Vector((s * 0.005, 0, 0)), c + Vector((s * 0.006, 0, 0)), 0.04, seg=16)
            for k in range(-5, 6):
                yj = k * PITCH
                if not any(a - 0.05 < yj < b + 0.05 for a, b in spans):
                    ext.box("AB_Black", sorted((s * (W - 0.001), s * (W + 0.0012))), (yj - 0.003, yj + 0.003), (ZF + 0.02, ZCANT - 0.02))
            # stencils low on the body
            side_text(ext, "SIDE FILLING", 0.035, "AB_White", s * (W + 0.002), s * 8.2, ZF + 0.12, s)
            side_text(ext, "BRAKE SYSTEM", 0.035, "AB_White", s * (W + 0.002), -s * 2.4, ZF + 0.12, s)
        # longitudinal roof corrugations, as on the stainless LHB roof
        for k in range(1, 8):
            for s in (1, -1):
                x = s * (W * k / 8.2)
                z = ZCANT + (ZTOP - ZCANT) * max(0.0, 1 - (abs(x) / W) ** coach.NSE) ** (1 / coach.NSE)
                self.ext.rbox(lv["roof"], (x - 0.022, x + 0.022), (-HALF + 0.12, HALF - 0.12), (z - 0.012, z + 0.012), r=0.008, seg=1)


def build(key, parent_coll):
    import bogielib
    bogielib.extra_materials()
    materials(V[key])
    return Variant(key, parent_coll).build()
