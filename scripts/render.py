"""Render preview shots of the Amrit Bharat models with Cycles.

Run: blender --background amrit_bharat_2.blend --python scripts/render.py -- [shot names] [--fast]
Builds a simple broad-gauge track scene (rails, sleepers, ballast, platform,
sky) around the vehicles; nothing here is exported to Godot.
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders")
os.makedirs(OUT, exist_ok=True)

X = {"WAP5": 10.0, "SLRD": 22.0, "GS": 34.0, "SL": 46.0, "RAKE": -8.0}

SHOTS = {
    "hero": dict(loc=(X["RAKE"] + 7.5, 24, 1.9), target=(X["RAKE"] - 0.6, 2, 2.4), lens=32, hide_masters=True),
    "ig_match": dict(loc=(X["WAP5"] - 4.6, 22.5, 1.75), target=(X["WAP5"] - 0.2, 6.0, 2.35), lens=52),
    "photo_match": dict(loc=(X["WAP5"] - 7.5, 15.5, 2.9), target=(X["WAP5"] - 0.3, 3.0, 2.0), lens=30),
    "nose_close": dict(loc=(X["WAP5"] - 2.2, 13.0, 2.6), target=(X["WAP5"] - 0.1, 9.0, 2.3), lens=40),
    "loco_front": dict(loc=(X["WAP5"] + 6.5, 17.5, 2.6), target=(X["WAP5"], 6.5, 2.4), lens=35),
    "loco_head_on": dict(loc=(X["WAP5"] + 0.6, 22, 2.6), target=(X["WAP5"], 9, 2.4), lens=60),
    "loco_side": dict(loc=(X["WAP5"] + 9.5, 1.0, 2.2), target=(X["WAP5"], 0.5, 2.3), lens=24),
    "loco_rear": dict(loc=(X["WAP5"] - 5.5, -16, 2.6), target=(X["WAP5"], -7, 2.2), lens=35),
    "loco_roof": dict(loc=(X["WAP5"] + 5, 9, 8.5), target=(X["WAP5"], -1, 3.8), lens=30),
    "bogie": dict(loc=(X["WAP5"] + 3.2, 7.6, 0.75), target=(X["WAP5"], 5.15, 0.65), lens=35),
    "cab": dict(loc=(X["WAP5"] - 0.12, 7.4, 3.32), target=(X["WAP5"] - 0.1, 9.5, 2.5), lens=14, inside=True),
    "sl_side": dict(loc=(X["SL"] + 9, 3, 2.0), target=(X["SL"], 1.5, 2.2), lens=24),
    "sl_end": dict(loc=(X["SL"] + 5.5, 19, 3.0), target=(X["SL"], 10, 2.0), lens=30),
    "coach_bogie": dict(loc=(X["SL"] + 3.0, 9.6, 0.75), target=(X["SL"], 7.45, 0.6), lens=35),
    "sl_interior": dict(loc=(X["SL"] + 0.68, 8.0, 2.95), target=(X["SL"] - 0.2, -4, 2.3), lens=16, inside=True),
    "sl_bay": dict(loc=(X["SL"] + 0.75, 0.87, 2.9), target=(X["SL"] - 1.6, 0.87, 2.25), lens=14, inside=True),
    "gs_interior": dict(loc=(X["GS"] + 0.68, -8.0, 2.95), target=(X["GS"] - 0.2, 4, 2.3), lens=16, inside=True),
    "toilet": dict(loc=(X["SL"] + 0.0, 11.25, 3.0), target=(X["SL"] + 0.0, 9.5, 2.0), lens=14, inside=True),
    "slrd_side": dict(loc=(X["SLRD"] + 7, -22, 4.5), target=(X["SLRD"], -2, 2.0), lens=30),
    "slrd_interior": dict(loc=(X["SLRD"] + 0.0, 5.8, 2.9), target=(X["SLRD"], -6, 2.0), lens=18, inside=True),
    "rake": dict(loc=(X["RAKE"] + 30, 35, 20), target=(X["RAKE"], -70, 1), lens=35),
}


def mat(name, col, rough=0.8, metal=0.0, noise=None, bump=0.0, vary=0.35):
    """Scene material. noise = texture scale: breaks the colour up and (with bump)
    adds relief, so ballast, soil and concrete don't read as flat plastic."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise
        nz.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.inputs[6].default_value = (*[c * (1 - vary) for c in col], 1)
        mix.inputs[7].default_value = (*[min(1.0, c * (1 + vary)) for c in col], 1)
        nt.links.new(nz.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 1.0
            bp.inputs["Distance"].default_value = bump
            nt.links.new(nz.outputs[0], bp.inputs["Height"])
            nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def wire(bm, p0, p1, r=0.007, mi=0):
    """Thin square-section wire between two points."""
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    u = ax.cross(Vector((1, 0, 0))).normalized()
    w = ax.cross(u)
    ring = [u * r + w * r, -u * r + w * r, -u * r - w * r, u * r - w * r]
    a = [bm.verts.new(p0 + d) for d in ring]
    b = [bm.verts.new(p1 + d) for d in ring]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], a[j], b[j], b[i])).material_index = mi


def overhead(cx, y0, y1, m_steel, m_wire, span=54.0, masts=None):
    """25 kV overhead line: masts, cantilevers, catenary, droppers and contact wire."""
    bm = bmesh.new()
    xm = cx + 2.9
    n = max(1, int((y1 - y0) / span))
    ys = masts or [y0 + (y1 - y0) * (i + 0.5) / n for i in range(n)]
    ZC, ZM = 5.52, 6.9
    for y in ys:
        box(bm, xm - 0.1, xm + 0.1, y - 0.1, y + 0.1, -0.62, 8.2, 0)
        box(bm, xm - 0.35, xm + 0.35, y - 0.35, y + 0.35, -0.62, -0.2, 0)
        wire(bm, (xm, y, 7.3), (cx, y, ZM), 0.025, 0)
        wire(bm, (xm, y, 6.1), (cx + 0.2, y, ZC + 0.25), 0.025, 0)
        wire(bm, (cx + 0.2, y, ZC + 0.25), (cx, y, ZM), 0.02, 0)
        wire(bm, (cx + 0.2, y, ZC + 0.25), (cx - 0.25, y, ZC + 0.03), 0.012, 0)
        box(bm, xm - 0.16, xm - 0.04, y - 0.05, y + 0.05, 5.9, 6.3, 2)
        box(bm, xm - 0.16, xm - 0.04, y - 0.05, y + 0.05, 7.1, 7.5, 2)
    ends = [y0] + ys + [y1]
    for a, b in zip(ends, ends[1:]):
        k = max(2, int((b - a) / 4.5))
        prev = None
        for i in range(k + 1):
            t = i / k
            y = a + (b - a) * t
            sag = 0.9 * 4 * t * (1 - t) if (a in ys and b in ys) else 0.0
            p = (cx, y, ZM - sag)
            if prev:
                wire(bm, prev, p, 0.007, 1)
            if 0 < i < k and i % 2 == 0:
                wire(bm, p, (cx, y, ZC), 0.004, 1)
            prev = p
    wire(bm, (cx, y0, ZC), (cx, y1, ZC), 0.008, 1)
    return obj_from_bm("ohe", bm, [m_steel, m_wire, mat("insulator", (0.45, 0.2, 0.12), 0.3)])


def trees(m_leaf, m_trunk, seed=3):
    """A loose line of trees and scrub beyond the yard, so the horizon isn't bare."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    for side, x0, x1 in ((-1, -95.0, -34.0), (1, 64.0, 130.0)):
        for i in range(170):
            x = rnd.uniform(x0, x1)
            y = rnd.uniform(-420.0, 90.0)
            h = rnd.uniform(5.0, 13.0)
            r = h * rnd.uniform(0.32, 0.5)
            box(bm, x - 0.18, x + 0.18, y - 0.18, y + 0.18, -0.62, h * 0.55, 1)
            for k in range(rnd.randint(2, 4)):
                res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * rnd.uniform(0.6, 1.0))
                off = Vector((x + rnd.uniform(-r, r) * 0.5, y + rnd.uniform(-r, r) * 0.5, h * rnd.uniform(0.6, 0.95)))
                for v in res["verts"]:
                    v.co = Vector((v.co.x, v.co.y, v.co.z * 0.8)) + off
    o = obj_from_bm("trees", bm, [m_leaf, m_trunk])
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def obj_from_bm(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def box(bm, x0, x1, y0, y1, z0, z1, mi=0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
        v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mi


def prism(bm, pts_xz, y0, y1, mi=0):
    a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i])).material_index = mi
    bm.faces.new(list(reversed(a))).material_index = mi
    bm.faces.new(b).material_index = mi


RAIL = [(-0.075, -0.172), (0.075, -0.172), (0.075, -0.16), (0.012, -0.145), (0.009, -0.05),
        (0.036, -0.04), (0.036, -0.004), (0.03, 0.0), (-0.03, 0.0), (-0.036, -0.004),
        (-0.036, -0.04), (-0.009, -0.05), (-0.012, -0.145), (-0.075, -0.16)]


def track(cx, y0, y1, m_rail, m_sleeper, m_ballast):
    bm = bmesh.new()
    for s in (1, -1):
        prism(bm, [(cx + s * 0.874 + x, z) for x, z in RAIL], y0, y1, 0)
    n = int((y1 - y0) / 0.6)
    for i in range(n):
        y = y0 + 0.3 + i * 0.6
        box(bm, cx - 1.375, cx + 1.375, y - 0.125, y + 0.125, -0.38, -0.172, 1)
    prism(bm, [(cx - 3.2, -0.62), (cx + 3.2, -0.62), (cx + 1.85, -0.3), (cx - 1.85, -0.3)], y0, y1, 2)
    o = obj_from_bm("track", bm, [m_rail, m_sleeper, m_ballast])
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def setup(fast=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons["cycles"].preferences
    gpu = False
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                gpu = True
                break
        except TypeError:
            continue
    sc.cycles.device = 'GPU' if gpu else 'CPU'
    print("render device:", sc.cycles.device)
    sc.cycles.samples = 48 if fast else 160
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 60 if fast else 100
    try:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
    except TypeError:
        pass
    world = sc.world or bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
            try:
                sky.sky_type = t
                break
            except TypeError:
                continue
        try:
            sky.sun_elevation = math.radians(32)
            sky.sun_rotation = math.radians(215)
            sky.sun_disc = False              # the Sun lamp below casts the shadows
            sky.aerosol_density = 0.6         # clearer air: bluer sky, less white horizon
            sky.ozone_density = 1.5
        except AttributeError:
            pass
        nt.links.new(sky.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 0.25
    except Exception as e:  # noqa: BLE001
        print("sky fallback", e)
        bg.inputs[0].default_value = (0.55, 0.65, 0.8, 1)
    sun = bpy.data.lights.new("Sun", 'SUN')
    sun.energy = 4.0
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(58), 0, math.radians(215 - 180 + 90))
    sc.collection.objects.link(so)
    # ground, track, platform
    m_rail = mat("rail", (0.3, 0.2, 0.14), 0.5, 0.8, noise=40.0, vary=0.25)
    m_sl = mat("sleeper", (0.42, 0.41, 0.38), 0.9, noise=25.0, bump=0.004, vary=0.15)
    m_bal = mat("ballast", (0.24, 0.215, 0.19), 0.95, noise=38.0, bump=0.03, vary=0.5)
    m_gr = mat("ground", (0.2, 0.165, 0.11), 0.95, noise=0.35, bump=0.02, vary=0.4)
    m_pf = mat("platform", (0.45, 0.43, 0.4), 0.8, noise=6.0, bump=0.002, vary=0.12)
    m_edge = mat("edge", (0.9, 0.75, 0.1), 0.6)
    m_mast = mat("mast", (0.5, 0.52, 0.53), 0.5, 0.9, noise=30.0, vary=0.15)
    m_wire = mat("wire", (0.45, 0.3, 0.2), 0.4, 1.0)
    bm = bmesh.new()
    box(bm, -400, 400, -800, 200, -0.7, -0.62)
    obj_from_bm("ground", bm, [m_gr])
    for key, x in X.items():
        if key == "RAKE":
            track(x, -600, 60, m_rail, m_sl, m_bal)
            overhead(x, -600, 60, m_mast, m_wire)
        else:
            # display tracks: masts stand well beyond the vehicle, clear of every camera
            track(x, -48, 48, m_rail, m_sl, m_bal)
            overhead(x, -48, 48, m_mast, m_wire, masts=[-36.0, 36.0])
    trees(mat("leaf", (0.07, 0.13, 0.04), 0.9, noise=1.2, bump=0.25, vary=0.5), mat("trunk", (0.12, 0.09, 0.06), 0.9))
    bm = bmesh.new()
    box(bm, X["RAKE"] - 7.5, X["RAKE"] - 1.8, -300, 30, -0.62, 0.84, 0)
    box(bm, X["RAKE"] - 1.8, X["RAKE"] - 1.7, -300, 30, 0.835, 0.845, 1)
    obj_from_bm("platform", bm, [m_pf, m_edge])
    for o in bpy.data.objects:
        if o.name.endswith("-colonly"):
            o.hide_render = True
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    return co


EXTRA_SPOTS = []          # extra interior light positions (set by build_stock.py per shot)
STOCK_SPOTS = None        # when set: [(position, watts, (size_x, size_y))] used instead of the defaults


def interior_lights(cam_x):
    if STOCK_SPOTS is not None:
        made = []
        for p, watts, size in STOCK_SPOTS:
            ld = bpy.data.lights.new("il", 'AREA')
            ld.shape = 'RECTANGLE'
            ld.size, ld.size_y = size
            ld.energy = watts
            ld.color = (1.0, 0.97, 0.92)
            lo = bpy.data.objects.new("il", ld)
            lo.location = p
            bpy.context.scene.collection.objects.link(lo)
            made.append(lo)
        return made
    """Area lights standing in for the ceiling LED strips (render only)."""
    key = min((k for k in X if k != "RAKE"), key=lambda k: abs(X[k] - cam_x))
    x = X[key]
    out = []
    if key == "WAP5":
        spots = [(x, 7.9, 3.86), (x, -7.4, 3.86), (x + 1.1, 0, 3.8), (x - 1.1, 0, 3.8)]
        size = (0.6, 0.6)
    else:
        spots = [(x + 0.68, y * 0.87, 3.9) for y in range(-12, 13, 2)] + [(x - 1.1, y * 0.87, 3.6) for y in range(-10, 11, 2)]
        size = (0.15, 1.4)
    for p in spots + EXTRA_SPOTS:
        ld = bpy.data.lights.new("il", 'AREA')
        ld.shape = 'RECTANGLE'
        ld.size, ld.size_y = size
        ld.energy = 140 if key != "WAP5" else 220
        ld.color = (1.0, 0.97, 0.92)
        lo = bpy.data.objects.new("il", ld)
        lo.location = p
        bpy.context.scene.collection.objects.link(lo)
        out.append(lo)
    return out


def shot(co, name, loc, target, lens, inside=False, hide_masters=False):
    sc = bpy.context.scene
    vc = bpy.data.collections.get("AB2_Vehicles")
    if vc:
        vc.hide_render = hide_masters
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    co.data.lens = lens
    co.data.clip_start = 0.03
    co.data.clip_end = 3000
    sc.cycles.max_bounces = 10 if inside else 6
    sc.view_settings.exposure = -1.9
    lights = interior_lights(loc[0]) if inside else []
    sc.render.filepath = os.path.join(OUT, name + ".png")
    for attempt in range(4):
        try:                       # the output file is sometimes briefly locked (sync / antivirus)
            bpy.ops.render.render(write_still=True)
            break
        except RuntimeError as err:
            print("render retry", name, attempt, err)
            import time
            time.sleep(5)
    for o in lights:
        bpy.data.objects.remove(o, do_unlink=True)
    print("rendered", name)


def fitted_shot(co, fit_path, photo, out_name, loco_x=10.0):
    """Render from a camera solved by fit_nose.py and save it beside the photo."""
    import json
    import numpy as np
    from mathutils import Matrix
    fit = json.load(open(fit_path))
    ph_img = bpy.data.images.load(photo)
    W, H = ph_img.size
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    co.data.sensor_fit = 'HORIZONTAL'
    co.data.sensor_width = 36.0
    co.data.lens = fit["f"] * 36.0 / W
    R = fit["R"]
    m = Matrix(((R[0][0], -R[1][0], -R[2][0]), (R[0][1], -R[1][1], -R[2][1]), (R[0][2], -R[1][2], -R[2][2])))
    co.matrix_world = Matrix.Translation(Vector(fit["cam"]) + Vector((loco_x, 0, 0))) @ m.to_4x4()
    co.data.clip_start = 0.05
    sc.view_settings.exposure = -2.1
    path = os.path.join(OUT, out_name + "_render.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    r_img = bpy.data.images.load(path)
    ph = np.array(ph_img.pixels[:], np.float32).reshape(H, W, 4)
    rr = np.array(r_img.pixels[:], np.float32).reshape(H, W, 4)
    gap = np.ones((H, 24, 4), np.float32)
    both = np.concatenate([ph, gap, rr], 1)
    out = bpy.data.images.new("sbs", both.shape[1], H)
    out.pixels[:] = both.ravel()
    out.filepath_raw = os.path.join(OUT, out_name + "_compare.png")
    out.file_format = 'PNG'
    out.save()
    print("rendered", out_name)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    fast = "--fast" in argv
    fit_args = [a[6:] for a in argv if a.startswith("--fit=")]
    names = [a for a in argv if not a.startswith("--")]
    co = setup(fast)
    if fit_args:
        fit_path, photo, out_name = fit_args[0].split("|")
        vc = bpy.data.collections.get("AB2_Rake")
        if vc:
            vc.hide_render = True
        fitted_shot(co, fit_path, photo, out_name)
        return
    for name, kw in SHOTS.items():
        if names and name not in names:
            continue
        shot(co, name, **kw)


if __name__ == "__main__":
    main()
