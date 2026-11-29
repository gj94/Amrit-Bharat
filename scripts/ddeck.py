"""LHB AC double-decker chair car (Uday / Double Decker Express type).

Published: height about 4.37 m and width about 3.05 m (LHB coach article), on the
standard 24.0 m LHB length; 120 seats. The lower deck sits in a well between the bogies.
"""
import math
from mathutils import Vector
from ablib import (MB, UVQuads, coll, empty, boolean_diff, assign_materials, smooth_by_angle,
                   side_text, rrect, plane_x, plane_y, _mk)
import stocklib as sl
import bogies
import interiors as ints

L, HL, W, HW, T = 23.54, 11.77, 3.05, 1.525, 0.045
ZB, ZW, ZC, ZT = 1.12, 0.42, 3.72, 4.366          # end underside, well underside, cant rail, roof top
ZF_END, ZF_LOW, ZF_UP = 1.32, 0.56, 2.46          # floor levels
WELL = 5.9
BOGIE_C = 14.9
SPECS = {"DOUBLEDECKER": dict(docs=dict(
    title="LHB AC double-decker chair car",
    official=["Height about 4,370 mm (4,366 mm modelled)", "Width about 3,050 mm", "Length over couplers 24,000 mm (standard LHB)",
              "Bogie centres 14,900 mm (standard LHB)", "120 seats"],
    estimated=["Deck floor heights (lower 560 mm, upper 2,460 mm, end platforms 1,320 mm)", "Length of the lowered well between the bogies",
               "Window, door, stair and seat layout; roof and underframe equipment (from photographs)"],
    sources=["https://en.wikipedia.org/wiki/LHB_coach", "https://www.irfca.org/faq/faq-stock.html"],
    notes="Livery after photographs of the Double Decker Express: yellow with a red band between the window rows that opens through a chevron into red end sections. Two decks of 3+2 seats between "
          "the bogies with stairs at each end, single-level end sections with the doors. IRFCA notes the overall height is only "
          "about 4.5 inches more than a normal coach."), cam=(0.2, 5.2, -9, 3.95))}


def extra_shots(key, x):
    return {"lower_deck": dict(loc=(x + 0.2, 5.0, ZF_LOW + 1.5), target=(x, -9.0, ZF_LOW + 1.0), lens=16, inside=True, light_z=ZF_UP - 0.12),
            "stairs": dict(loc=(x + 0.95, 9.3, ZF_END + 1.6), target=(x - 0.3, 5.0, ZF_END + 1.1), lens=13, inside=True, light_z=ZC + 0.3)}


class DoubleDecker:
    def __init__(self, parent_coll):
        n = self.name = "IR_LHB_DOUBLEDECKER"
        self.c = coll(n, parent_coll)
        self.root = empty(n, (0, 0, 0), self.c)
        self.ext, self.dec, self.inn = MB(n + "_Exterior"), MB(n + "_Decals"), MB(n + "_Interior")
        self.glass, self.col, self.cut = MB(n + "_Glass"), MB(n + "_Collision-colonly"), MB(n + "_cutter")
        self.weather = UVQuads(n + "_Weathering")

    def seat(self, x, y, zf, face, w=0.45):
        mb = self.inn
        mb.rbox("AB_SteelDark", (x - w / 2 + 0.06, x + w / 2 - 0.06), (y - 0.16, y + 0.16), (zf, zf + 0.28), r=0.01, seg=1)
        mb.rbox("AB_Seat", (x - w / 2 + 0.02, x + w / 2 - 0.02), (y - 0.22, y + 0.22), (zf + 0.28, zf + 0.42), r=0.04, seg=2)
        yb = y - face * 0.22
        pts = [(yb, zf + 0.38), (yb - face * 0.09, zf + 0.38), (yb - face * 0.17, zf + 1.1), (yb - face * 0.08, zf + 1.12)]
        mb.prism_yz("AB_Seat", pts if face > 0 else pts[::-1], x - w / 2 + 0.03, x + w / 2 - 0.03)
        mb.rbox("AB_White", (x - 0.12, x + 0.12), sorted((yb - face * 0.07, yb - face * 0.1)), (zf + 0.9, zf + 1.1), r=0.01, seg=1)

    def build(self):
        ext, inn, col, P = self.ext, self.inn, self.col, plane_x(0)
        zs_end = [ZB, 1.45, 1.95, 2.0, ZC, ZT]
        sil = ([(-HL, z) for z in zs_end] + [(HL, z) for z in reversed(zs_end)] +
               [(WELL + 0.6, ZB), (WELL, ZW), (-WELL, ZW), (-WELL - 0.6, ZB)])
        shell = sl.loft_body(self.name + "_Shell", self.c, sil, W, ZC, corner_r=0.08, end_depth=0.4, nse=3.0, t=T)
        spans = {1: [], -1: []}

        def win(s, yc, w, z0, z1):
            r = rrect(w, z1 - z0, 0.09, 5, yc, (z0 + z1) / 2)
            self.cut.prism("AB_Black", r, P, s * (HW - T - 0.1), s * (HW + 0.1))
            ext.frame("AB_Rubber", rrect(w + 0.08, z1 - z0 + 0.08, 0.13, 5, yc, (z0 + z1) / 2), r, P, s * HW, s * (HW + 0.008))
            self.glass.face("AB_GlassTint", [(s * (HW - 0.012), y, z) for y, z in r])
            spans[s].append((yc - w / 2, yc + w / 2, z0, z1))
        n = 8
        pitch = (2 * WELL - 0.4) / n
        for s in (1, -1):
            for k in range(n):
                yc = -WELL + 0.2 + (k + 0.5) * pitch
                win(s, yc, pitch - 0.28, 1.22, 1.88)          # lower deck
                win(s, yc, pitch - 0.28, 3.02, 3.62)          # upper deck
            for e in (1, -1):
                win(s, e * 8.3, 1.1, 2.2, 2.9)                # end saloon
                ya, yb = sorted((e * 10.5, e * 11.3))         # door
                self.cut.prism("AB_Black", rrect(yb - ya, 1.9, 0.05, 4, (ya + yb) / 2, ZF_END + 0.97), P, s * (HW - T - 0.1), s * (HW + 0.1))
                ext.rbox("AB_TejasYellow", sorted((s * (HW - 0.04), s * (HW - 0.008))), (ya + 0.01, yb - 0.01), (ZF_END + 0.02, ZF_END + 1.9), r=0.01, seg=1)
                self.glass.face("AB_GlassTint", [(s * (HW - 0.006), ya + 0.15, 2.4), (s * (HW - 0.006), yb - 0.15, 2.4), (s * (HW - 0.006), yb - 0.15, 3.0), (s * (HW - 0.006), ya + 0.15, 3.0)])
                for yy in (ya - 0.07, yb + 0.07):
                    ext.tube("AB_Steel", [(s * HW, yy, 1.45), (s * (HW + 0.06), yy, 1.5), (s * (HW + 0.06), yy, 2.9), (s * HW, yy, 2.95)], 0.015, seg=8)
                for z in (0.98, 0.66):
                    ext.rbox("AB_SteelDark", sorted((s * 1.3, s * (HW + 0.05))), (ya, yb), (z - 0.035, z), r=0.006, seg=1)
                    ext.box("AB_Yellow", sorted((s * (HW + 0.015), s * (HW + 0.052))), (ya, yb), (z - 0.036, z + 0.003))
            # livery (Double Decker Express photographs): yellow, a red band between the two window rows
            # that opens out through a chevron into fully red end sections
            Pd = plane_x(s * (HW + 0.002))

            def red(pts):
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
                if (area > 0) != (s > 0):
                    pts = pts[::-1]
                self.dec.decal("AB_UdayRed", pts, Pd, 0.0)
            ya = WELL + 0.25
            red([(-ya, 2.06), (ya, 2.06), (ya, 2.86), (-ya, 2.86)])
            for e in (1, -1):
                yk = e * (WELL + 1.3)
                red([(e * ya, 2.06), (yk, ZB + 0.02), (yk, ZC - 0.03), (e * ya, 2.86)])
                for a, b, z0, z1 in ((7.2, 7.72, ZB + 0.02, ZC - 0.03), (7.72, 8.88, ZB + 0.02, 2.15), (7.72, 8.88, 2.95, ZC - 0.03),
                                     (8.88, 10.47, ZB + 0.02, ZC - 0.03), (10.47, 11.33, ZB + 0.02, ZF_END), (10.47, 11.33, ZF_END + 1.93, ZC - 0.03),
                                     (11.33, HL - 0.03, ZB + 0.02, ZC - 0.03)):
                    red([(e * a, z0), (e * b, z0), (e * b, z1), (e * a, z1)])
                side_text(ext, "DOUBLE DECKER", 0.12, "AB_TejasYellow", s * (HW + 0.004), e * 9.68, 1.8, s)
                ext.rbox("AB_White", sorted((s * HW, s * (HW + 0.012))), (e * 9.68 - 0.17, e * 9.68 + 0.17), (3.2, 3.38), r=0.01)
                side_text(ext, "C2", 0.11, "AB_LocoRed", s * (HW + 0.013), e * 9.68, 3.29, s)
            for k, (txt, deva) in enumerate((("डबल डेकर एक्सप्रेस", True), ("DOUBLE DECKER EXPRESS", False), ("AC CHAIR CAR", False))):
                yb_ = (k - 1) * 1.9 * s
                ext.rbox("AB_Alu", sorted((s * HW, s * (HW + 0.012))), (yb_ - 0.85, yb_ + 0.85), (2.55, 2.72), r=0.01)
                ext.box("AB_BoardCream", sorted((s * (HW + 0.012), s * (HW + 0.014))), (yb_ - 0.82, yb_ + 0.82), (2.565, 2.705))
                side_text(ext, txt, 0.085, "AB_LocoRed" if k != 1 else "AB_PaintNavy", s * (HW + 0.015), yb_, 2.635, s, deva=deva)
            side_text(ext, "भारतीय रेल", 0.14, "AB_TejasYellow", s * (HW + 0.004), -s * 3.6, 2.3, s, deva=True)
            side_text(ext, "INDIAN RAILWAYS", 0.11, "AB_TejasYellow", s * (HW + 0.004), s * 3.6, 2.3, s)
            sl.weather_side(self.weather, s, HW, -HL + 0.1, HL - 0.1, ZB, ZC - 0.03, seed=5, n=12, band=0.4)
        for e in (1, -1):
            self.cut.box("AB_Black", (-0.45, 0.45), sorted((e * (HL - 0.15), e * (HL + 0.15))), (ZF_END + 0.02, ZF_END + 2.0))
        boolean_diff(shell, self.cut.finish(self.c))

        def mat(c, n):
            yy = c.y - max(-HL + 0.5, min(HL - 0.5, c.y))
            d = Vector((c.x, yy * 2.0, c.z - 2.4))
            if abs(n.x) < 0.5 and abs(n.y) < 0.5 and abs(n.z) < 0.5:
                return "AB_Rubber"
            if n.dot(d) < 0:
                return "AB_Wall" if c.z < ZC else "AB_Ceiling"
            if n.z < -0.6:
                return "AB_Under"
            if c.z > ZC + 0.03 and n.z > 0.3:
                return "AB_PaintGrey"
            if abs(n.y) > 0.5 and abs(c.y) > HL - 0.6:
                return "AB_UdayRed"
            return "AB_TejasYellow"
        assign_materials(shell, mat)
        smooth_by_angle(shell, 32)
        # floors, stairs, partitions
        hx = HW - T
        inn.box("AB_Carpet", (-hx, hx), (-WELL + 0.1, WELL - 0.1), (ZF_LOW - 0.04, ZF_LOW))
        inn.box("AB_Floor", (-hx, hx), (-WELL - 0.3, WELL + 0.3), (ZF_UP - 0.08, ZF_UP))       # the upper deck stops where the stairs start
        col.box("AB_Black", (-hx, hx), (-WELL - 0.3, WELL + 0.3), (ZF_UP - 0.08, ZF_UP))
        col.box("AB_Black", (-hx, hx), (-WELL, WELL), (ZW, ZF_LOW))
        for e in (1, -1):
            inn.box("AB_Floor", (-hx, hx), sorted((e * (WELL + 0.5), e * (HL - T))), (ZF_END - 0.05, ZF_END))
            col.box("AB_Black", (-hx, hx), sorted((e * (WELL + 0.5), e * HL)), (ZF_END - 0.12, ZF_END))
            # stairs: down to the lower deck on one side, up to the upper deck on the other
            for k in range(4):
                y0 = e * (WELL + 0.5 - k * 0.28)
                inn.box("AB_FloorAisle", (0.05, hx), sorted((y0, y0 - e * 0.28)), (ZF_LOW, ZF_END - (k + 1) * (ZF_END - ZF_LOW) / 5))
            for k in range(6):
                y0 = e * (WELL + 1.9 - k * 0.27)
                zz = ZF_END + (k + 1) * (ZF_UP - ZF_END) / 6
                inn.box("AB_FloorAisle", (-hx, -0.05), sorted((y0, y0 - e * 0.27)), (zz - 0.04, zz))
            inn.tube("AB_Steel", [(-0.05, e * (WELL + 1.9), ZF_END + 0.95), (-0.05, e * (WELL + 0.3), ZF_UP + 0.95)], 0.016, seg=8)
            inn.tube("AB_Steel", [(0.05, e * (WELL + 0.5), ZF_END + 0.95), (0.05, e * (WELL - 0.6), ZF_LOW + 0.95)], 0.016, seg=8)
            inn.box("AB_Wall", (-hx, hx), sorted((e * 9.6, e * 9.64)), (ZF_END + 2.0, ZC + 0.2))
            # stairwell: glass balustrade along the upper-deck edge, divider between the two flights, chequer nosings
            ye = e * (WELL + 0.3)
            for xx in (0.06, hx - 0.03):
                inn.cyl("AB_Stainless", (xx, ye, ZF_UP), (xx, ye, ZF_UP + 1.0), 0.018, seg=8)
            inn.tube("AB_Stainless", [(0.06, ye, ZF_UP + 1.0), (hx - 0.03, ye, ZF_UP + 1.0)], 0.018, seg=8)
            self.glass.face("AB_Glass", [(0.08, ye, ZF_UP + 0.08), (hx - 0.05, ye, ZF_UP + 0.08), (hx - 0.05, ye, ZF_UP + 0.94), (0.08, ye, ZF_UP + 0.94)])
            inn.box("AB_Wall", (-0.03, 0.03), sorted((e * (WELL + 0.3), e * (WELL + 1.95))), (ZF_END, ZF_END + 1.0))
            inn.tube("AB_Stainless", [(0.0, e * (WELL + 0.3), ZF_UP + 1.0), (0.0, e * (WELL + 1.95), ZF_END + 1.02)], 0.018, seg=8)
            # toilet cubicle on one side of the end section, luggage shelves and a cupboard on the other
            ya_, yb_ = sorted((e * 9.15, e * 10.4))
            inn.box("AB_SMC", (-0.54, -0.5), (ya_, yb_), (ZF_END, ZF_END + 2.0))
            inn.box("AB_SMC", (-hx, -0.5), (ya_ - 0.02, ya_ + 0.02) if e > 0 else (yb_ - 0.02, yb_ + 0.02), (ZF_END, ZF_END + 2.0))
            yd_ = yb_ if e > 0 else ya_
            inn.rbox("AB_SMC", (-hx + 0.02, -0.56), (yd_ - 0.017, yd_ + 0.017), (ZF_END + 0.01, ZF_END + 1.94), r=0.008)
            inn.rbox("AB_Steel", (-0.7, -0.66), sorted((yd_, yd_ + e * 0.04)), (ZF_END + 0.9, ZF_END + 1.1), r=0.006, seg=1)
            inn.box("AB_LEDRed", (-0.95, -0.75), sorted((yd_ + e * 0.018, yd_ + e * 0.02)), (ZF_END + 1.8, ZF_END + 1.84))
            inn.lathe("AB_Ceramic", (-1.0, e * 9.7, ZF_END), (0, 0, 1), [(0.0, 0.0), (0.0, 0.15), (0.2, 0.13), (0.33, 0.19), (0.4, 0.21), (0.42, 0.19), (0.42, 0.0)], seg=18, closed=False)
            inn.lathe("AB_Ceramic", (-hx + 0.2, e * 10.15, ZF_END + 0.72), (0, 0, 1), [(0.0, 0.0), (0.0, 0.05), (0.1, 0.14), (0.14, 0.18), (0.15, 0.18), (0.15, 0.0)], seg=16, closed=False)
            inn.rbox("AB_Mirror", (-hx, -hx + 0.012), sorted((e * 9.95, e * 10.35)), (ZF_END + 1.05, ZF_END + 1.5), r=0.01)
            col.box("AB_Black", (-hx, -0.5), (ya_, yb_), (ZF_END, ZF_END + 2.0))
            for z in (0.4, 0.9, 1.4):
                inn.rbox("AB_Stainless", (0.6, hx - 0.02), (ya_ + 0.05, yb_ - 0.45), (ZF_END + z, ZF_END + z + 0.03), r=0.008, seg=1)
            inn.rbox("AB_WallGrey", (0.75, hx - 0.02), (yb_ - 0.4 if e > 0 else ya_, yb_ if e > 0 else ya_ + 0.4), (ZF_END, ZF_END + 1.9), r=0.01)
            for dk, zf_ in ((0, ZF_LOW), (1, ZF_UP)):
                for sx in (1, -1):       # overhead parcel shelf on each deck
                    inn.rbox("AB_WallGrey", sorted((sx * (hx - 0.3), sx * (hx - 0.01))), sorted((e * 0.2, e * (WELL - 0.3))), (zf_ + 1.55, zf_ + 1.58), r=0.008, seg=1)
            for s in (1, -1):          # end saloon: a few seats beside the windows
                for k in range(2):
                    self.seat(s * (hx - 0.3), e * (7.9 + k * 0.9), ZF_END, -e)
                    self.seat(s * (hx - 0.76), e * (7.9 + k * 0.9), ZF_END, -e)
        rows = int((2 * WELL - 1.2) / 0.92)
        for zf, lo in ((ZF_LOW, True), (ZF_UP, False)):
            y0 = -(rows - 1) * 0.92 / 2
            for r in range(rows):
                y = y0 + r * 0.92
                face = 1 if r >= rows // 2 else -1
                for x in (-hx + 0.28, -hx + 0.73, -hx + 1.18, hx - 0.28, hx - 0.73):
                    self.seat(x, y, zf, face)
            for x in (-0.9, 0.9):
                zl = (ZF_UP - 0.09) if lo else (ZT - T - 0.12)
                inn.box("AB_Lamp", (x - 0.04, x + 0.04), (-WELL + 0.2, WELL - 0.2), (zl - 0.008, zl - 0.003))
        # ends, roof AC units, underframe
        for e in (1, -1):
            y0 = e * HL
            ext.frame("AB_Rubber", rrect(1.5, 2.3, 0.12, 4, 0, ZF_END + 1.08), rrect(0.92, 2.0, 0.08, 4, 0, ZF_END + 1.02), plane_y(0), y0, y0 + e * 0.25)
            ext.rbox("AB_Under", (-1.42, 1.42), sorted((y0 - e * 0.28, y0 - e * 0.02)), (0.86, ZB), r=0.02)
            sl.cbc(ext, y0, e, e * 12.0)
            sl.hoses(ext, y0, e, xs=((0.36, "AB_Red"), (-0.36, "AB_Yellow")))
            yc = e * 9.0
            ext.rbox("AB_PaintGrey", (-0.95, 0.95), (yc - 1.2, yc + 1.2), (ZT - 0.12, ZT + 0.16), r=0.05, seg=2)
            for dy in (-0.55, 0.55):
                ext.cyl("AB_Black", (0, yc + dy, ZT + 0.16), (0, yc + dy, ZT + 0.165), 0.36, seg=24)
        for s in (1, -1):
            ext.rbox("AB_PaintGrey", sorted((s * (HW - 0.002), s * (HW + 0.024))), (-HL, HL), (ZC - 0.02, ZC + 0.012), r=0.006, seg=1)
            for e in (1, -1):
                ext.rbox("AB_Under", sorted((s * 0.3, s * 1.25)), sorted((e * 9.6, e * 10.6)), (0.62, ZB), r=0.05, seg=2)
        sl.finish_vehicle(self.root, self.c, shell, [self.ext, self.dec, self.inn, self.glass], self.weather, self.col)
        for yb in (BOGIE_C / 2, -BOGIE_C / 2):
            bogies.coach_bogie(f"{self.name}_Bogie{'F' if yb > 0 else 'R'}", self.c, yb, parent=self.root)
        return self.root


def build(key, parent_coll):
    _mk("AB_TejasYellow", "#F2C218", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_TejasOrange", "#E0641A", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_UdayRed", "#C8281E", rough=0.46, coat=0.12, tex="paint", nrm="paint_n")
    _mk("AB_BoardCream", "#E9E2C4", rough=0.5)
    _mk("AB_Seat", "#2E8C6A", rough=0.6, tex="leather")
    ints.materials()
    _mk("AB_Carpet", "#3B4654", rough=0.9, tex="leather")
    return DoubleDecker(parent_coll).build()
