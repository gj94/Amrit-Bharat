"""Interior fittings for the extra stock: locomotive machine rooms and engine rooms, the Alco
control-stand cab, and per-type coach and multiple-unit furnishings.

Everything goes into the vehicle's *_Interior mesh. Layouts follow the interior photographs
noted in stock/RESEARCH.md; equipment positions inside locomotives are representative.
"""
import math
from mathutils import Vector, Matrix
from ablib import MB, rrect, plane_x, plane_y, front_text, side_text, _mk
import bogies


def materials():
    _mk("AB_EngineGreen", "#2F7F78", rough=0.55, tex="grime")
    _mk("AB_EquipGrey", "#9AA0A4", rough=0.5, tex="panel")
    _mk("AB_EquipBlue", "#7FA3B8", rough=0.5, tex="panel")
    _mk("AB_CabGreen", "#8FB3A6", rough=0.55, tex="panel")
    _mk("AB_Copper", "#B66A3C", metal=1.0, rough=0.4)
    _mk("AB_Stainless", "#C9CCCE", metal=1.0, rough=0.32, tex="brushed")
    _mk("AB_Crate", "#2456B8", rough=0.6)
    _mk("AB_SeatBlue", "#1F4FA0", rough=0.6, tex="leather")
    _mk("AB_SeatInset", "#F0A81C", rough=0.6, tex="leather")
    _mk("AB_SeatRed", "#C2241E", rough=0.6, tex="leather")
    _mk("AB_SeatGreen", "#2E8C6A", rough=0.6, tex="leather")
    _mk("AB_Linen", "#F1F0EA", rough=0.8)
    _mk("AB_Blanket", "#7A5A3C", rough=0.9, tex="leather")
    _mk("AB_BlindBlue", "#3FA7D6", rough=0.7)
    _mk("AB_Tv", "#0A1420", emit="#2E6FB0", strength=1.4)


def plate_y(mb, text, x, y, z, facing, size=0.05, m="AB_Yellow", tm="AB_Black"):
    """Small lettered plate on a wall facing +Y / -Y."""
    w = len(text) * size * 0.66 + 0.05
    mb.box(m, (x - w / 2, x + w / 2), sorted((y, y + facing * 0.004)), (z - size * 0.85, z + size * 0.85))
    front_text(mb, text, size, tm, x, y + facing * 0.0045, z, facing=facing)


def plate_x(mb, text, x, y, z, side, size=0.05, m="AB_Yellow", tm="AB_Black"):
    """Small lettered plate on a wall facing +X / -X."""
    w = len(text) * size * 0.66 + 0.05
    mb.box(m, sorted((x, x + side * 0.004)), (y - w / 2, y + w / 2), (z - size * 0.85, z + size * 0.85))
    side_text(mb, text, size, tm, x + side * 0.0045, y, z, side)


def meter(mb, x, y, z, facing, r=0.045, square=False):
    """Panel meter on a wall facing +Y / -Y: bezel, white dial, needle."""
    d = facing
    if square:
        mb.rbox("AB_Black", (x - r, x + r), sorted((y, y + d * 0.012)), (z - r, z + r), r=0.006, seg=1)
        mb.box("AB_White", (x - r * 0.8, x + r * 0.8), sorted((y + d * 0.012, y + d * 0.014)), (z - r * 0.8, z + r * 0.55))
    else:
        mb.cyl("AB_Black", (x, y, z), (x, y + d * 0.012, z), r, seg=16)
        mb.cyl("AB_White", (x, y + d * 0.012, z), (x, y + d * 0.014, z), r * 0.82, seg=16)
    mb.tube("AB_Red", [(x, y + d * 0.016, z - r * 0.3), (x + r * 0.45, y + d * 0.016, z + r * 0.35)], 0.003, seg=3)


# ---------------------------------------------------------------- electric loco machine room
WAP4_ROOM = [("BA-1", 0.9, "cubicle"), ("MVRH", 0.7, "blower"), ("RSI-1", 1.1, "rect"), ("SL-1", 0.8, "reactor"),
             ("TFP / GR", 2.3, "tank"), ("SL-2", 0.8, "reactor"), ("RSI-2", 1.1, "rect"), ("MVMT", 0.9, "blower"),
             ("MCP", 1.1, "compressor"), ("ARNO", 0.9, "machine"), ("BA-2", 0.9, "cubicle")]
WAP5_ROOM = [("SB-1", 0.9, "cubicle"), ("SR-1", 1.9, "converter"), ("BUR", 1.1, "cubicle"), ("OCU", 1.1, "blower"),
             ("MCP", 1.0, "compressor"), ("FB", 0.9, "reactor"), ("SR-2", 1.9, "converter"), ("SB-2", 0.9, "cubicle")]


def machine_room(mb, col, items, cb, zfl, hw, top):
    """Central equipment block between two side corridors, from -cb to +cb. Each item is a
    recognisable piece of traction equipment with its code lettered on both corridor sides."""
    total = sum(i[1] for i in items)
    room = 2 * cb - 0.9
    gap = 0.14
    k = (room - gap * (len(items) - 1)) / total
    y = cb - 0.45
    xw = 0.8
    for name, ln, kind in items:
        ln *= k
        a, b = y - ln, y
        ym = (a + b) / 2
        h = 1.85
        if kind in ("cubicle", "converter"):
            m = "AB_EquipGrey" if kind == "cubicle" else "AB_EquipBlue"
            mb.rbox(m, (-xw, xw), (a, b), (zfl, zfl + h), r=0.02)
            n = max(1, int(ln / 0.6))
            for s in (1, -1):
                for j in range(n):
                    p = a + ln * j / n
                    mb.rbox(m, sorted((s * xw, s * (xw + 0.012))), (p + 0.04, p + ln / n - 0.04), (zfl + 0.08, zfl + h - 0.1), r=0.004, seg=1)
                    mb.rbox("AB_Steel", sorted((s * (xw + 0.012), s * (xw + 0.03))), (p + ln / n - 0.14, p + ln / n - 0.1), (zfl + 0.85, zfl + 1.08), r=0.006, seg=1)
                    if kind == "converter":       # ventilation grille and status lamps
                        for q in range(6):
                            mb.box("AB_Under", sorted((s * (xw + 0.012), s * (xw + 0.016))), (p + 0.1, p + ln / n - 0.22), (zfl + 0.25 + q * 0.07, zfl + 0.28 + q * 0.07))
                        mb.box("AB_ScreenGreen", sorted((s * (xw + 0.012), s * (xw + 0.016))), (p + 0.12, p + 0.16), (zfl + 1.5, zfl + 1.54))
                        mb.box("AB_LEDRed", sorted((s * (xw + 0.012), s * (xw + 0.016))), (p + 0.2, p + 0.24), (zfl + 1.5, zfl + 1.54))
        elif kind == "tank":
            # main transformer with tap changer on top, conservator and finned coolers, behind a mesh screen
            mb.rbox("AB_EquipGrey", (-0.68, 0.68), (a + 0.1, b - 0.1), (zfl, zfl + 1.25), r=0.06, seg=2)
            mb.cyl("AB_EquipGrey", (0.0, a + 0.3, zfl + 1.62), (0.0, b - 0.9, zfl + 1.62), 0.2, seg=16)
            mb.rbox("AB_SteelDark", (-0.4, 0.4), (b - 0.85, b - 0.2), (zfl + 1.25, zfl + 1.85), r=0.04)
            for s in (1, -1):
                for j in range(int((ln - 0.4) / 0.11)):
                    p = a + 0.2 + j * 0.11
                    mb.box("AB_SteelDark", sorted((s * 0.68, s * 0.76)), (p, p + 0.035), (zfl + 0.15, zfl + 1.15))
            for j in range(3):
                bogies_ins(mb, (-0.3 + j * 0.3, a + 0.45, zfl + 1.25), 0.28)
        elif kind == "rect":
            # silicon rectifier block: finned heat-sink stacks in an open frame
            mb.rbox("AB_SteelDark", (-xw + 0.05, xw - 0.05), (a + 0.05, b - 0.05), (zfl, zfl + 0.25), r=0.02)
            for j in range(int((ln - 0.2) / 0.16)):
                p = a + 0.12 + j * 0.16
                mb.box("AB_Alu", (-0.6, 0.6), (p, p + 0.09), (zfl + 0.3, zfl + 1.6))
                mb.box("AB_Copper", (-0.63, 0.63), (p + 0.03, p + 0.06), (zfl + 0.9, zfl + 0.96))
            for x in (-0.68, 0.68):
                mb.box("AB_SteelDark", (x - 0.03, x + 0.03), (a + 0.05, a + 0.11), (zfl, zfl + 1.75))
                mb.box("AB_SteelDark", (x - 0.03, x + 0.03), (b - 0.11, b - 0.05), (zfl, zfl + 1.75))
            mb.box("AB_SteelDark", (-0.7, 0.7), (a + 0.05, b - 0.05), (zfl + 1.7, zfl + 1.76))
        elif kind == "reactor":
            # smoothing reactor / filter: a banded coil on a base
            mb.rbox("AB_SteelDark", (-0.6, 0.6), (a + 0.05, b - 0.05), (zfl, zfl + 0.2), r=0.02)
            r = min(0.55, ln / 2 - 0.08)
            mb.cyl("AB_Copper", (0, ym, zfl + 0.2), (0, ym, zfl + 1.45), r, seg=24)
            for q in range(5):
                mb.lathe("AB_SteelDark", (0, ym, zfl + 0.3 + q * 0.26), (0, 0, 1), [(0.0, r), (0.05, r), (0.05, r + 0.02), (0.0, r + 0.02)], seg=24)
            mb.cyl("AB_SteelDark", (0, ym, zfl + 1.45), (0, ym, zfl + 1.55), r * 0.5, seg=16)
        elif kind == "blower":
            # centrifugal blower: scroll housing, motor, duct up to the roof
            r = min(0.5, ln / 2 - 0.06)
            mb.rbox("AB_SteelDark", (-0.6, 0.6), (a + 0.05, b - 0.05), (zfl, zfl + 0.15), r=0.02)
            mb.cyl("AB_EquipBlue", (-0.3, ym, zfl + 0.15 + r), (0.3, ym, zfl + 0.15 + r), r, seg=24)
            mb.cyl("AB_Black", (0.3, ym, zfl + 0.15 + r), (0.32, ym, zfl + 0.15 + r), r * 0.45, seg=16)
            mb.cyl("AB_EngineGreen", (-0.72, ym, zfl + 0.15 + r), (-0.3, ym, zfl + 0.15 + r), r * 0.5, seg=16)
            mb.rbox("AB_EquipBlue", (-0.28, 0.28), (ym - r * 0.55, ym + r * 0.55), (zfl + 0.15 + r, top - 0.05), r=0.03)
        elif kind == "compressor":
            mb.rbox("AB_SteelDark", (-0.65, 0.65), (a + 0.05, b - 0.05), (zfl, zfl + 0.15), r=0.02)
            mb.cyl("AB_EngineGreen", (-0.6, ym, zfl + 0.5), (-0.05, ym, zfl + 0.5), 0.28, seg=18)
            mb.rbox("AB_EquipGrey", (0.0, 0.6), (ym - 0.3, ym + 0.3), (zfl + 0.15, zfl + 0.75), r=0.05)
            for dy in (-0.16, 0.16):
                mb.cyl("AB_EquipGrey", (0.3, ym + dy, zfl + 0.75), (0.3, ym + dy, zfl + 1.2), 0.13, seg=14)
                for q in range(5):
                    mb.cyl("AB_SteelDark", (0.3, ym + dy, zfl + 0.82 + q * 0.07), (0.3, ym + dy, zfl + 0.84 + q * 0.07), 0.16, seg=14)
            mb.tube("AB_Copper", [(0.3, ym - 0.16, zfl + 1.2), (0.3, ym - 0.16, zfl + 1.4), (0.3, ym + 0.16, zfl + 1.4), (0.3, ym + 0.16, zfl + 1.2)], 0.025, seg=6)
        else:   # rotating machine (Arno converter): motor-generator on a bed
            mb.rbox("AB_SteelDark", (-0.6, 0.6), (a + 0.05, b - 0.05), (zfl, zfl + 0.2), r=0.02)
            mb.cyl("AB_EngineGreen", (-0.55, ym, zfl + 0.6), (0.55, ym, zfl + 0.6), 0.36, seg=20)
            for x in (-0.3, 0.0, 0.3):
                mb.lathe("AB_SteelDark", (x, ym, zfl + 0.6), (1, 0, 0), [(0.0, 0.36), (0.04, 0.36), (0.04, 0.39), (0.0, 0.39)], seg=20)
            mb.rbox("AB_EquipGrey", (-0.2, 0.2), (ym - 0.15, ym + 0.15), (zfl + 0.96, zfl + 1.2), r=0.02)
        if kind not in ("cubicle", "converter"):
            # open equipment stands behind a mesh screen with a yellow frame (HT compartment style)
            for s in (1, -1):
                x = s * xw
                for (ya, yb) in ((a + 0.02, a + 0.06), (b - 0.06, b - 0.02)):
                    mb.box("AB_Yellow", sorted((x - s * 0.02, x + s * 0.02)), (ya, yb), (zfl, zfl + h))
                mb.box("AB_Yellow", sorted((x - s * 0.02, x + s * 0.02)), (a + 0.02, b - 0.02), (zfl + h - 0.04, zfl + h))
                nv = max(2, int(ln / 0.11))
                for j in range(1, nv):
                    p = a + ln * j / nv
                    mb.tube("AB_Mesh", [(x, p, zfl + 0.04), (x, p, zfl + h - 0.04)], 0.004, seg=3, caps=False)
                for j in range(1, 16):
                    mb.tube("AB_Mesh", [(x, a + 0.05, zfl + h * j / 16), (x, b - 0.05, zfl + h * j / 16)], 0.004, seg=3, caps=False)
        for s in (1, -1):
            plate_x(mb, name, s * (xw + 0.03), ym, zfl + 1.72, s, size=0.055)
        col.box("AB_Black", (-xw, xw), (a, b), (zfl, zfl + h))
        y = a - gap
    # corridor fittings: chequer strips, cable trunking under the roof, lamps, extinguishers
    for s in (1, -1):
        mb.rbox("AB_SteelDark", sorted((s * (xw + 0.04), s * (hw - 0.06))), (-cb, cb), (zfl, zfl + 0.012), r=0.003, seg=1)
        mb.rbox("AB_EquipGrey", sorted((s * (hw - 0.22), s * (hw - 0.05))), (-cb + 0.2, cb - 0.2), (top - 0.42, top - 0.3), r=0.01, seg=1)
        mb.rbox("AB_Lamp", sorted((s * 1.1, s * 1.2)), (-cb + 0.3, cb - 0.3), (top - 0.3, top - 0.27), r=0.01)
        for e in (1, -1):
            yy = e * (cb - 0.25)
            mb.cyl("AB_Red", (s * (hw - 0.16), yy, zfl + 0.3), (s * (hw - 0.16), yy, zfl + 0.75), 0.065, seg=12)
            mb.sphere("AB_Red", (s * (hw - 0.16), yy, zfl + 0.75), 0.065, seg=12, rings=5)


def bogies_ins(mb, p0, h, r=0.045):
    """Small porcelain bushing."""
    prof = [(0, 0.0), (0, r * 0.6)]
    for k in range(3):
        t = 0.04 + k * (h - 0.06) / 3
        prof += [(t, r * 0.6), (t + 0.01, r * 1.6), (t + 0.024, r * 0.6)]
    prof += [(h, r * 0.6), (h, 0.0)]
    mb.lathe("AB_White", p0, (0, 0, 1), prof, seg=12, closed=False)


# ---------------------------------------------------------------- diesel engine rooms
def diesel_engine(mb, y0, y1, zd, m="AB_EngineGreen", gen_at_y1=True):
    """V-type diesel engine with the main alternator at one end and the turbocharger at the other.
    Built with the alternator at y0, then mirrored when it belongs at the y1 (cab) end."""
    n0 = len(mb.bm.verts)
    L = y1 - y0
    ye = y0 + min(1.9, L * 0.3)
    mb.rbox("AB_Under", (-0.6, 0.6), (y0 + 0.1, y1 - 0.1), (zd, zd + 0.16), r=0.02)                # bed
    mb.rbox(m, (-0.46, 0.46), (ye, y1 - 0.45), (zd + 0.16, zd + 0.95), r=0.05, seg=2)             # crankcase
    for s in (1, -1):
        n = max(3, int((y1 - 0.5 - ye) / 0.44))
        pitch = (y1 - 0.55 - ye) / n
        for k in range(n):
            yc = ye + 0.1 + (k + 0.5) * pitch
            mtx = Matrix.Translation((s * 0.2, yc, zd + 0.82)) @ Matrix.Rotation(math.radians(s * 22.5), 4, 'Y')
            mb.rbox(m, (-0.17, 0.17), (-pitch * 0.42, pitch * 0.42), (0.0, 0.5), r=0.02, seg=1, mtx=mtx)        # cylinder
            mb.rbox("AB_SteelDark", (-0.19, 0.19), (-pitch * 0.44, pitch * 0.44), (0.5, 0.6), r=0.03, seg=2, mtx=mtx)   # rocker cover
            mb.cyl("AB_Copper", mtx @ Vector((s * 0.2, 0, 0.3)), mtx @ Vector((s * 0.34, 0, 0.36)), 0.02, seg=6)     # injector pipe
        mb.tube("AB_Copper", [(s * 0.62, ye + 0.2, zd + 1.05), (s * 0.62, y1 - 0.7, zd + 1.05)], 0.03, seg=6)          # fuel rail
        mb.rbox("AB_SteelDark", sorted((s * 0.46, s * 0.56)), (ye + 0.3, y1 - 0.9), (zd + 0.3, zd + 0.55), r=0.02)    # crankcase doors
    mb.cyl("AB_Under", (0, ye + 0.25, zd + 1.5), (0, y1 - 0.75, zd + 1.5), 0.13, seg=14)                             # exhaust manifold
    mb.cyl("AB_SteelDark", (0, y1 - 0.75, zd + 1.5), (0, y1 - 0.2, zd + 1.5), 0.3, seg=20)                           # turbocharger
    mb.cyl("AB_Alu", (0, y1 - 0.2, zd + 1.5), (0, y1 - 0.08, zd + 1.5), 0.22, seg=18)
    mb.cyl("AB_Under", (0, y1 - 0.5, zd + 1.75), (0, y1 - 0.5, zd + 2.2), 0.16, seg=14)                              # exhaust stack
    mb.rbox("AB_EquipGrey", (-0.42, 0.42), (y1 - 0.42, y1 - 0.12), (zd + 0.2, zd + 1.0), r=0.04)                    # aftercooler / pumps
    mb.cyl("AB_EquipGrey", (0.58, ye - 0.2, zd + 0.55), (0.58, ye + 0.5, zd + 0.55), 0.13, seg=12)                  # lube oil filter
    # main alternator / generator, exciter, blower duct
    mb.cyl("AB_EquipGrey", (0, y0 + 0.5, zd + 0.78), (0, ye - 0.02, zd + 0.78), 0.62, seg=28)
    for yy in (y0 + 0.7, (y0 + ye) / 2 + 0.2, ye - 0.2):
        mb.lathe("AB_SteelDark", (0, yy, zd + 0.78), (0, 1, 0), [(0.0, 0.62), (0.06, 0.62), (0.06, 0.66), (0.0, 0.66)], seg=28)
    mb.cyl("AB_SteelDark", (0, y0 + 0.18, zd + 0.78), (0, y0 + 0.5, zd + 0.78), 0.36, seg=20)
    mb.rbox("AB_EquipGrey", (-0.3, 0.3), (y0 + 0.5, y0 + 1.0), (zd + 1.38, zd + 1.9), r=0.04)
    if gen_at_y1:
        for v in list(mb.bm.verts)[n0:]:
            v.co.y = y0 + y1 - v.co.y


def radiator_room(mb, y0, y1, zd, top, w):
    """Radiator compartment: core banks on both sides, fan drive under the roof fan, compressor."""
    hw = w / 2
    for s in (1, -1):
        mb.box("AB_Alu", sorted((s * (hw - 0.14), s * (hw - 0.04))), (y0 + 0.25, y1 - 0.25), (zd + 0.5, top - 0.3))
        k = y0 + 0.3
        while k < y1 - 0.3:
            mb.box("AB_SteelDark", sorted((s * (hw - 0.16), s * (hw - 0.14))), (k, k + 0.02), (zd + 0.5, top - 0.3))
            k += 0.12
        mb.tube("AB_SteelDark", [(s * (hw - 0.25), y0 + 0.3, top - 0.25), (s * (hw - 0.25), y1 - 0.3, top - 0.25)], 0.05, seg=8)
    ym = (y0 + y1) / 2
    mb.cyl("AB_EquipGrey", (0, ym, top - 0.75), (0, ym, top - 0.12), 0.3, seg=18)             # fan drive / clutch
    mb.rbox("AB_SteelDark", (-0.5, 0.5), (ym - 0.5, ym + 0.5), (top - 0.82, top - 0.75), r=0.02)
    mb.rbox("AB_EquipGrey", (-0.45, 0.45), (y1 - 1.3, y1 - 0.3), (zd, zd + 0.7), r=0.05)       # compressor
    for dy in (-0.25, 0.25):
        mb.cyl("AB_EquipGrey", (0.0, y1 - 0.8 + dy, zd + 0.7), (0.0, y1 - 0.8 + dy, zd + 1.15), 0.14, seg=14)
        for q in range(5):
            mb.cyl("AB_SteelDark", (0.0, y1 - 0.8 + dy, zd + 0.77 + q * 0.07), (0.0, y1 - 0.8 + dy, zd + 0.79 + q * 0.07), 0.17, seg=14)


# ---------------------------------------------------------------- Alco control-stand cab
def alco_cab(mb, col, f, yf, yb, zd, hw, top):
    """Cab of an Alco hood unit between the short-hood wall yf and the long-hood wall yb.
    Loco pilot on the left with an AAR-type control stand; assistant on the right."""
    sx = -f                                     # left-hand side when facing the driving direction
    wall = "AB_CabGreen"
    # control stand: upright box with a sloping gauge panel facing the seat
    x0, x1 = sorted((sx * (hw - 0.12), sx * (hw - 0.72)))
    ya, yb_ = yf - f * 0.2, yf - f * 0.75
    prof = [(ya, zd), (yb_, zd), (yb_, zd + 0.95), (yb_ + f * 0.22, zd + 1.38), (ya, zd + 1.38)]
    mb.prism_yz(wall, prof if f > 0 else prof[::-1], x0, x1)
    col.box("AB_Black", (x0, x1), sorted((ya, yb_)), (zd, zd + 1.38))
    xm = (x0 + x1) / 2

    def panel(u, v, d=0.0):                     # point on the sloping gauge panel
        t = v
        return Vector((xm + u, yb_ + f * 0.22 * t - f * d * 0.9, zd + 0.95 + 0.43 * t + d * 0.45))
    for i, u in enumerate((-0.2, -0.07, 0.07, 0.2)):
        c = panel(u, 0.7)
        mb.cyl("AB_Black", c, panel(u, 0.7, 0.012), 0.055, seg=16)
        mb.cyl("AB_White", panel(u, 0.7, 0.012), panel(u, 0.7, 0.014), 0.046, seg=16)
        mb.tube("AB_Red", [panel(u, 0.7, 0.016), panel(u + 0.03, 0.78, 0.016)], 0.003, seg=3)
    for i, u in enumerate((-0.2, -0.1, 0.0, 0.1, 0.2)):
        c = panel(u, 0.28)
        mb.cyl("AB_Black", c, panel(u, 0.28, 0.01), 0.036, seg=12)
        mb.cyl("AB_White", panel(u, 0.28, 0.01), panel(u, 0.28, 0.012), 0.029, seg=12)
    for i, u in enumerate((-0.22, -0.15, -0.08, 0.08, 0.15, 0.22)):
        mb.box(("AB_LED", "AB_ScreenGreen", "AB_LEDRed")[i % 3], (xm + u - 0.012, xm + u + 0.012), sorted((yb_ + f * 0.01, yb_ - f * 0.004)), (zd + 0.86, zd + 0.89))
    # throttle, reverser and dynamic-brake handles on the stand face toward the pilot
    for z, m, ln in ((0.78, "AB_Red", 0.26), (0.62, "AB_Black", 0.2), (0.46, "AB_Yellow", 0.22)):
        mb.rbox("AB_SteelDark", (xm - 0.2, xm + 0.2), sorted((yb_, yb_ - f * 0.03)), (zd + z - 0.03, zd + z + 0.03), r=0.008, seg=1)
        mb.tube(m, [(xm - 0.05, yb_ - f * 0.03, zd + z), (xm - 0.05 - sx * 0.02, yb_ - f * ln, zd + z + 0.04)], 0.013, seg=6)
        mb.sphere("AB_Black", (xm - 0.05 - sx * 0.02, yb_ - f * ln, zd + z + 0.04), 0.025, seg=8, rings=4)
    # brake valve pedestal (A9 automatic, SA9 independent) inboard of the stand
    xp = sx * (hw - 0.9)
    mb.rbox(wall, (xp - 0.11, xp + 0.11), sorted((yf - f * 0.5, yf - f * 0.74)), (zd, zd + 0.92), r=0.02)
    for i, dy in enumerate((0.56, 0.68)):
        mb.cyl("AB_SteelDark", (xp, yf - f * dy, zd + 0.92), (xp, yf - f * dy, zd + 1.02), 0.05, seg=12)
        mb.tube("AB_Red" if i == 0 else "AB_Yellow", [(xp, yf - f * dy, zd + 1.02), (xp - sx * 0.04, yf - f * (dy + 0.2), zd + 1.05)], 0.013, seg=6)
    # seats: pilot behind the stand, assistant on the other side
    for x, yy in ((sx * (hw - 0.45), yf - f * 1.3), (-sx * (hw - 0.45), yf - f * 1.05)):
        mb.cyl("AB_SteelDark", (x, yy, zd), (x, yy, zd + 0.4), 0.04, seg=12)
        mb.cyl("AB_SteelDark", (x, yy, zd), (x, yy, zd + 0.03), 0.2, seg=14)
        mb.rbox("AB_CabSeat", (x - 0.24, x + 0.24), (yy - 0.23, yy + 0.23), (zd + 0.4, zd + 0.52), r=0.04, seg=3)
        ybk = yy - f * 0.25
        mb.rbox("AB_CabSeat", (x - 0.23, x + 0.23), sorted((ybk, ybk - f * 0.1)), (zd + 0.52, zd + 1.2), r=0.04, seg=3)
        col.box("AB_Black", (x - 0.25, x + 0.25), (yy - 0.25, yy + 0.25), (zd, zd + 0.52))
    # assistant's shelf with handset, and the speed recorder on the short-hood wall
    xa = -sx * (hw - 0.3)
    mb.rbox(wall, (xa - 0.25, xa + 0.25), sorted((yf - f * 0.06, yf - f * 0.4)), (zd + 0.82, zd + 0.86), r=0.01)
    mb.rbox("AB_Black", (xa - 0.2, xa - 0.05), sorted((yf - f * 0.1, yf - f * 0.3)), (zd + 0.86, zd + 0.92), r=0.012)
    mb.rbox("AB_Black", (xa - 0.05, xa + 0.2), sorted((yf - f * 0.05, yf - f * 0.2)), (zd + 0.86, zd + 1.1), r=0.015)
    meter(mb, xa + 0.08, yf - f * 0.2, zd + 0.98, -f, r=0.08)
    # short-hood wall: central door, hand brake wheel
    mb.frame(wall, rrect(0.62, 1.9, 0.04, 3, 0, zd + 0.98), rrect(0.56, 1.84, 0.03, 3, 0, zd + 0.98), plane_y(0), yf - f * 0.045, yf - f * 0.06)
    xb = -sx * 0.62
    mb.lathe("AB_Red", (xb, yf - f * 0.12, zd + 1.1), (0, 1, 0), [(0.0, 0.2), (0.03, 0.2), (0.03, 0.23), (0.0, 0.23)], seg=22)
    for k in range(3):
        a = math.radians(60 * k)
        mb.tube("AB_Red", [(xb - 0.21 * math.cos(a), yf - f * 0.105, zd + 1.1 - 0.21 * math.sin(a)), (xb + 0.21 * math.cos(a), yf - f * 0.105, zd + 1.1 + 0.21 * math.sin(a))], 0.009, seg=5)
    mb.cyl("AB_SteelDark", (xb, yf - f * 0.04, zd + 1.1), (xb, yf - f * 0.12, zd + 1.1), 0.03, seg=10)
    # long-hood wall: electrical control cabinet with meters, breaker rows and indicator lamps
    yc = yb + f * 0.05
    mb.rbox("AB_EquipGrey", (-0.62, 0.62), sorted((yc, yc + f * 0.3)), (zd, zd + 1.95), r=0.02)
    col.box("AB_Black", (-0.62, 0.62), sorted((yc, yc + f * 0.3)), (zd, zd + 1.95))
    yfc = yc + f * 0.3
    for i, x in enumerate((-0.42, -0.14, 0.14, 0.42)):
        meter(mb, x, yfc, zd + 1.62, f, r=0.07, square=True)
    for r in range(3):
        for c in range(10):
            x = -0.5 + c * 0.11
            mb.rbox("AB_Black", (x - 0.03, x + 0.03), sorted((yfc, yfc + f * 0.03)), (zd + 1.05 + r * 0.14, zd + 1.15 + r * 0.14), r=0.006, seg=1)
            mb.box("AB_White", (x - 0.012, x + 0.012), sorted((yfc + f * 0.03, yfc + f * 0.045)), (zd + 1.08 + r * 0.14, zd + 1.12 + r * 0.14))
    for c in range(8):
        mb.cyl(("AB_LED", "AB_ScreenGreen", "AB_LEDRed", "AB_Lamp")[c % 4], (-0.42 + c * 0.12, yfc, zd + 0.9), (-0.42 + c * 0.12, yfc + f * 0.012, zd + 0.9), 0.02, seg=8)
    mb.frame("AB_EquipGrey", rrect(1.1, 0.7, 0.03, 3, 0, zd + 0.42), rrect(1.02, 0.62, 0.02, 3, 0, zd + 0.42), plane_y(0), yfc, yfc + f * 0.012)
    plate_y(mb, "CONTROL PANEL", 0.0, yfc, zd + 1.85, f, size=0.05)
    # ceiling lamp and two cab fans, extinguisher, floor mat
    mb.rbox("AB_Lamp", (-0.25, 0.25), sorted((yf - f * 1.3, yf - f * 0.9)), (top - 0.1, top - 0.07), r=0.01)
    for x in (sx * (hw - 0.5), -sx * (hw - 0.5)):
        yq = yf - f * 0.5
        mb.tube("AB_SteelDark", [(x, yq, top - 0.06), (x, yq, top - 0.24)], 0.012, seg=6)
        for d in (0.0, 0.07):
            mb.lathe("AB_Steel", (x, yq - f * d, top - 0.3), (0, 1, 0), [(-0.003, 0.13), (0.003, 0.13), (0.003, 0.136), (-0.003, 0.136)], seg=22)
        mb.cyl("AB_SteelDark", (x, yq + f * 0.06, top - 0.3), (x, yq - f * 0.04, top - 0.3), 0.04, seg=12)
    mb.cyl("AB_Red", (-sx * (hw - 0.2), yb + f * 0.5, zd + 0.05), (-sx * (hw - 0.2), yb + f * 0.5, zd + 0.5), 0.07, seg=14)
    mb.box("AB_FloorAisle", (-hw + 0.05, hw - 0.05), sorted((yb + f * 0.04, yf - f * 0.04)), (zd, zd + 0.005))


# ---------------------------------------------------------------- coach details
def bedding(mb, x0, x1, y0, y1, z):
    """Pillow and folded blanket on a berth (window end at x0)."""
    yc = (y0 + y1) / 2
    d = 1 if x1 > x0 else -1
    mb.rbox("AB_Linen", sorted((x0 + d * 0.06, x0 + d * 0.42)), (yc - 0.22, yc + 0.22), (z, z + 0.09), r=0.04, seg=2)
    mb.rbox("AB_Blanket", sorted((x0 + d * 0.5, x0 + d * 0.95)), (yc - 0.24, yc + 0.24), (z, z + 0.07), r=0.025, seg=2)
    mb.rbox("AB_Linen", sorted((x0 + d * 0.52, x0 + d * 0.93)), (yc - 0.22, yc + 0.22), (z + 0.07, z + 0.1), r=0.015, seg=1)


def glass_door(mb, glass, y, x0, x1, z0, z1, open_frac=0.6):
    """Framed glass sliding door in a partition opening, shown part open."""
    w = x1 - x0
    xa = x0 - w * open_frac
    for (a, b) in ((xa, xa + 0.04), (xa + w - 0.04, xa + w)):
        mb.box("AB_Stainless", (a, b), (y - 0.012, y + 0.012), (z0, z1))
    mb.box("AB_Stainless", (xa, xa + w), (y - 0.012, y + 0.012), (z1 - 0.05, z1))
    mb.box("AB_Stainless", (xa, xa + w), (y - 0.012, y + 0.012), (z0, z0 + 0.08))
    glass.face("AB_Glass", [(xa + 0.04, y, z0 + 0.08), (xa + w - 0.04, y, z0 + 0.08), (xa + w - 0.04, y, z1 - 0.05), (xa + 0.04, y, z1 - 0.05)])
    mb.rbox("AB_Stainless", (xa + w - 0.1, xa + w - 0.07), (y - 0.04, y + 0.04), (z0 + 0.9, z0 + 1.2), r=0.008, seg=1)


def tv(mb, x, y, z, facing, w=0.62):
    """Ceiling-hung display facing +Y / -Y."""
    mb.rbox("AB_Black", (x - w / 2, x + w / 2), sorted((y, y - facing * 0.05)), (z - 0.2, z + 0.2), r=0.012)
    mb.box("AB_Tv", (x - w / 2 + 0.03, x + w / 2 - 0.03), sorted((y, y + facing * 0.003)), (z - 0.17, z + 0.17))
    mb.cyl("AB_SteelDark", (x, y - facing * 0.025, z + 0.2), (x, y - facing * 0.025, z + 0.34), 0.015, seg=6)


def crate_stack(mb, x, y, z, n=4):
    for k in range(n):
        mb.rbox("AB_Crate", (x - 0.2, x + 0.2), (y - 0.29, y + 0.29), (z + k * 0.2, z + k * 0.2 + 0.18), r=0.012, seg=1)
        mb.box("AB_Black", (x - 0.205, x + 0.205), (y - 0.1, y + 0.1), (z + k * 0.2 + 0.12, z + k * 0.2 + 0.15))


def dg_set(mb, col, yc, zf, top, e=1):
    """Diesel generator set on a skid: radiator, engine, alternator, control box, exhaust."""
    a, b = yc - 1.45, yc + 1.45
    mb.rbox("AB_Under", (-0.7, 0.7), (a, b), (zf, zf + 0.16), r=0.02)
    yr = yc + e * 1.25
    mb.rbox("AB_SteelDark", (-0.62, 0.62), sorted((yr, yr + e * 0.18)), (zf + 0.16, zf + 1.55), r=0.02)           # radiator
    k = -0.56
    while k < 0.56:
        mb.box("AB_Alu", (k, k + 0.03), sorted((yr + e * 0.18, yr + e * 0.19)), (zf + 0.22, zf + 1.5))
        k += 0.07
    mb.lathe("AB_Black", (0, yr - e * 0.02, zf + 0.85), (0, e, 0), [(0.0, 0.52), (0.03, 0.52), (0.03, 0.55), (0.0, 0.55)], seg=24)   # fan shroud
    ye0, ye1 = sorted((yc + e * 1.2, yc - e * 0.35))
    mb.rbox("AB_EngineGreen", (-0.4, 0.4), (ye0, ye1), (zf + 0.16, zf + 0.85), r=0.05, seg=2)                     # crankcase
    n = 6
    for s in (1, -1):
        for j in range(n):
            y = ye0 + (ye1 - ye0) * (j + 0.5) / n
            mtx = Matrix.Translation((s * 0.17, y, zf + 0.75)) @ Matrix.Rotation(math.radians(s * 22.5), 4, 'Y')
            mb.rbox("AB_EngineGreen", (-0.13, 0.13), (-0.1, 0.1), (0.0, 0.4), r=0.02, seg=1, mtx=mtx)
            mb.rbox("AB_SteelDark", (-0.14, 0.14), (-0.11, 0.11), (0.4, 0.47), r=0.02, seg=1, mtx=mtx)
    mb.cyl("AB_Under", (0, ye0 + 0.15, zf + 1.3), (0, ye1 - 0.1, zf + 1.3), 0.09, seg=12)
    mb.cyl("AB_SteelDark", (0.0, ye1 - 0.3 if e > 0 else ye0 + 0.3, zf + 1.3), (0.0, ye1 - 0.3 if e > 0 else ye0 + 0.3, top - 0.02), 0.1, seg=14)   # exhaust riser
    mb.cyl("AB_SteelDark", (0.45, yc, zf + 1.05), (0.45, yc + e * 0.5, zf + 1.05), 0.14, seg=14)                    # air cleaner
    ya0, ya1 = sorted((yc - e * 0.4, yc - e * 1.35))
    mb.cyl("AB_EquipGrey", (0, ya0, zf + 0.62), (0, ya1, zf + 0.62), 0.42, seg=24)                                  # alternator
    for y in (ya0 + 0.2, ya1 - 0.2):
        mb.lathe("AB_SteelDark", (0, y, zf + 0.62), (0, 1, 0), [(0.0, 0.42), (0.05, 0.42), (0.05, 0.45), (0.0, 0.45)], seg=24)
    mb.rbox("AB_EquipGrey", (-0.25, 0.25), (ya0 + 0.25, ya1 - 0.25), (zf + 1.04, zf + 1.4), r=0.02)                # terminal / control box
    col.box("AB_Black", (-0.7, 0.7), (a, b), (zf, zf + 1.55))


def control_board(mb, x, y0, y1, zf, side):
    """Generator control panel on a side wall facing `side` (+X / -X): meters, lamps, switches."""
    xf = x
    mb.rbox("AB_EquipGrey", sorted((x - side * 0.35, x)), (y0, y1), (zf, zf + 1.95), r=0.02)
    n = max(2, int((y1 - y0) / 0.45))
    for j in range(n):
        yc = y0 + (y1 - y0) * (j + 0.5) / n
        mb.box("AB_Black", sorted((xf, xf + side * 0.002)), (yc - 0.003 - (y1 - y0) / n / 2, yc + 0.003 - (y1 - y0) / n / 2), (zf + 0.05, zf + 1.9))
        for r in range(2):
            for c in range(2):
                yy, zz = yc - 0.08 + c * 0.16, zf + 1.45 + r * 0.2
                mb.rbox("AB_Black", sorted((xf, xf + side * 0.012)), (yy - 0.055, yy + 0.055), (zz - 0.055, zz + 0.055), r=0.006, seg=1)
                mb.box("AB_White", sorted((xf + side * 0.012, xf + side * 0.014)), (yy - 0.044, yy + 0.044), (zz - 0.044, zz + 0.03))
        for c in range(4):
            mb.cyl(("AB_ScreenGreen", "AB_LEDRed", "AB_LED", "AB_ScreenGreen")[c], (xf, yc - 0.15 + c * 0.1, zf + 1.22), (xf + side * 0.012, yc - 0.15 + c * 0.1, zf + 1.22), 0.02, seg=8)
        for c in range(3):
            mb.cyl("AB_Black", (xf, yc - 0.1 + c * 0.1, zf + 1.02), (xf + side * 0.03, yc - 0.1 + c * 0.1, zf + 1.02), 0.025, seg=8)
        mb.box("AB_Screen", sorted((xf, xf + side * 0.003)), (yc - 0.12, yc + 0.12), (zf + 0.68, zf + 0.86))
    plate_x(mb, "DG CONTROL PANEL", xf + side * 0.002, (y0 + y1) / 2, zf + 1.86, side, size=0.045)


def grab_rack(mb, s, hx, y0, y1, z, depth=0.38):
    """Stainless luggage rack of rods on brackets along a side wall (suburban stock)."""
    for d in (0.06, depth * 0.4, depth * 0.7, depth):
        mb.tube("AB_Stainless", [(s * (hx - d), y0, z), (s * (hx - d), y1, z)], 0.009, seg=5)
    y = y0
    while y <= y1 + 0.01:
        mb.tube("AB_Stainless", [(s * hx, y, z + 0.22), (s * (hx - depth), y, z), (s * (hx - 0.02), y, z)], 0.008, seg=5)
        y += 0.8
