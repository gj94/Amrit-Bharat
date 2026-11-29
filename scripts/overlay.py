"""Render the loco from a fitted photo camera and blend it over the photo.

blender -b amrit_bharat_2_partial.blend -P scripts/overlay.py -- <photo> <fit.json> <out_prefix> [loco_x]
Writes <out_prefix>_render.png and <out_prefix>_overlay.png (50/50 blend + edge tint).
"""
import json
import math
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    return np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1][:, :, :3]


def save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("o", w, h)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = np.clip(arr, 0, 1)
    img.pixels[:] = rgba[::-1].ravel()
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    photo, fitp, prefix = a[:3]
    lx = float(a[3]) if len(a) > 3 else 10.0
    fit = json.load(open(fitp))
    ph = load(photo)
    H, W = ph.shape[:2]
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.name.endswith("-colonly"):
            o.hide_render = True
    rk = bpy.data.collections.get("AB2_Rake")
    if rk:
        rk.hide_render = True
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    cam = bpy.data.cameras.new("fitcam")
    cam.sensor_fit = 'HORIZONTAL'
    cam.sensor_width = 36.0
    cam.lens = fit["f"] * 36.0 / W
    pp = fit.get("pp", [W / 2, H / 2])
    cam.shift_x = (pp[0] - W / 2) / W
    cam.shift_y = -(pp[1] - H / 2) / W
    co = bpy.data.objects.new("fitcam", cam)
    sc.collection.objects.link(co)
    R = np.array(fit["R"])            # rows: camera x right, y down, z forward (world)
    m = Matrix(((R[0][0], -R[1][0], -R[2][0]),
                (R[0][1], -R[1][1], -R[2][1]),
                (R[0][2], -R[1][2], -R[2][2])))
    co.matrix_world = Matrix.Translation(Vector(fit["cam"]) + Vector((lx, 0, 0))) @ m.to_4x4()
    sc.camera = co
    sc.render.filepath = prefix + "_render.png"
    bpy.ops.render.render(write_still=True)
    rimg = bpy.data.images.load(prefix + "_render.png")
    rp = np.array(rimg.pixels[:], np.float32).reshape(H, W, 4)[::-1]
    alpha = rp[:, :, 3:4]
    rgb = rp[:, :, :3]
    # edges of the render silhouette / material boundaries in red
    g = rgb.mean(2)
    e = np.zeros_like(g)
    e[1:-1, 1:-1] = (np.abs(g[2:, 1:-1] - g[:-2, 1:-1]) + np.abs(g[1:-1, 2:] - g[1:-1, :-2]))
    ea = np.zeros_like(g)
    ea[1:-1, 1:-1] = np.abs(alpha[2:, 1:-1, 0] - alpha[:-2, 1:-1, 0]) + np.abs(alpha[1:-1, 2:, 0] - alpha[1:-1, :-2, 0])
    edge = np.clip((e > 0.12) * 1.0 + (ea > 0.5) * 1.0, 0, 1)[:, :, None]
    blend = ph * (1 - 0.5 * alpha) + rgb * 0.5 * alpha
    out = blend * (1 - edge) + np.array([1, 0, 0]) * edge
    save(out, prefix + "_overlay.png")
    print("OVERLAY written", prefix + "_overlay.png")


main()
