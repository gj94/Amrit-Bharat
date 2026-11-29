"""Overlay an orthographic side elevation of the loco on a side-on photo crop.

blender -b amrit_bharat_2_partial.blend -P scripts/side_compare.py -- <photo> <out.png>
    <crop x0 y0 x1 y1> <px_per_m> <img_x_of_rear_end> <img_y_of_rail> [side +1/-1] [loco_x]
"""
import sys
import bpy
import numpy as np
from mathutils import Euler


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    return np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    photo, out = a[0], a[1]
    x0, y0, x1, y1 = map(int, a[2:6])
    ppm_s, xr, yrail = a[6], float(a[7]), float(a[8])
    ppmx, ppmy = (float(v) for v in ppm_s.split(",")) if "," in ppm_s else (float(ppm_s),) * 2
    side = int(a[9]) if len(a) > 9 else 1
    lx = float(a[10]) if len(a) > 10 else 10.0
    zoom = 2
    W, H = (x1 - x0) * zoom, (y1 - y0) * zoom
    # world extents of the crop (separate x / y scales undo a squashed photo)
    ya = -8.44 + (x0 - xr) / ppmx * side
    yb = -8.44 + (x1 - xr) / ppmx * side
    zt = (yrail - y0) / ppmy
    zb = (yrail - y1) / ppmy
    Hr = int(round((zt - zb) * ppmx * zoom))
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.name.endswith("-colonly"):
            o.hide_render = True
    for cn in ("AB2_Rake",):
        c = bpy.data.collections.get(cn)
        if c:
            c.hide_render = True
    # only the loco
    for cn in ("AB2_SL", "AB2_GS", "AB2_SLRD"):
        c = bpy.data.collections.get(cn)
        if c:
            c.hide_render = True
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'
    sc.display.shading.color_type = 'MATERIAL'
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = W, Hr
    sc.render.resolution_percentage = 100
    cam = bpy.data.cameras.new("ortho")
    cam.type = 'ORTHO'
    cam.ortho_scale = abs(yb - ya)
    cam.sensor_fit = 'HORIZONTAL'
    co = bpy.data.objects.new("ortho", cam)
    sc.collection.objects.link(co)
    co.location = (lx + side * 40.0, (ya + yb) / 2, (zt + zb) / 2)
    co.rotation_euler = Euler((1.5707963, 0, 1.5707963 if side > 0 else -1.5707963))
    sc.camera = co
    tmp = out.replace(".png", "_model.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    r = load(tmp)
    rows = np.clip((np.arange(H) * Hr / H).astype(int), 0, Hr - 1)
    r = r[rows]
    ph = load(photo)[y0:y1, x0:x1]
    ph = np.repeat(np.repeat(ph, zoom, 0), zoom, 1)
    al = r[:, :, 3:4]
    g = r[:, :, :3].mean(2)
    e = np.zeros_like(g)
    e[1:-1, 1:-1] = np.abs(g[2:, 1:-1] - g[:-2, 1:-1]) + np.abs(g[1:-1, 2:] - g[1:-1, :-2])
    ea = np.zeros_like(g)
    ea[1:-1, 1:-1] = np.abs(al[2:, 1:-1, 0] - al[:-2, 1:-1, 0]) + np.abs(al[1:-1, 2:, 0] - al[1:-1, :-2, 0])
    edge = np.clip((e > 0.1) + (ea > 0.5), 0, 1)[:, :, None].astype(np.float32)
    rgb = ph[:, :, :3] * (1 - 0.45 * al) + r[:, :, :3] * 0.45 * al
    rgb = rgb * (1 - edge) + np.array([1.0, 0.0, 0.0]) * edge
    top = np.concatenate([ph[:, :, :3], np.ones((8, W, 3), np.float32), rgb], 0)
    img = bpy.data.images.new("cmp", W, top.shape[0])
    rgba = np.ones((top.shape[0], W, 4), np.float32)
    rgba[:, :, :3] = top
    img.pixels[:] = rgba[::-1].ravel()
    img.filepath_raw = out
    img.file_format = 'PNG'
    img.save()
    print("SIDE written", out)


main()
