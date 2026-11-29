"""Image measurement helpers (run inside Blender, numpy only).

blender -b -P scripts/imgtool.py -- info  <img>
blender -b -P scripts/imgtool.py -- crop  <img> <x0> <y0> <x1> <y1> <out.png> [zoom] [grid]
blender -b -P scripts/imgtool.py -- edges <img> <json spec> <out.json>
Coordinates are image pixels, origin top-left, y down.
Grid: thin cyan every <grid> px, magenta every 5*<grid> px; the crop's own
top-left corner is the first line on each axis that is a multiple of grid.
"""
import json
import sys
import bpy
import numpy as np


def load(path):
    img = bpy.data.images.load(path, check_existing=True)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    return px[:, :, :3]          # linear-ish floats 0..1, row 0 = top


def save(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=True)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = arr
    img.pixels[:] = rgba[::-1].ravel()
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()


def crop(args):
    path, x0, y0, x1, y1, out = args[:6]
    zoom = int(args[6]) if len(args) > 6 else 2
    grid = int(args[7]) if len(args) > 7 else 50
    gain = float(args[8]) if len(args) > 8 else 1.0
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    a = np.clip(load(path)[y0:y1, x0:x1] * gain, 0, 1)
    a = np.repeat(np.repeat(a, zoom, axis=0), zoom, axis=1)
    for gx in range((x0 // grid + 1) * grid, x1, grid):
        c = (1, 0, 1) if gx % (grid * 5) == 0 else (0, 1, 1)
        a[:, (gx - x0) * zoom] = c
    for gy in range((y0 // grid + 1) * grid, y1, grid):
        c = (1, 0, 1) if gy % (grid * 5) == 0 else (0, 1, 1)
        a[(gy - y0) * zoom, :] = c
    save(a, out)


def gray(a):
    return a[:, :, 0] * 0.3 + a[:, :, 1] * 0.59 + a[:, :, 2] * 0.11


def fit_line(path, p0, p1, half=12, n=40, mode="any"):
    """Refine a rough edge segment p0-p1: sample n perpendicular profiles,
    take the strongest intensity step on each, then least-squares a line."""
    a = gray(load(path))
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    t = d / L
    nrm = np.array([-t[1], t[0]])
    pts = []
    for i in range(n):
        c = p0 + d * (i + 0.5) / n
        offs = np.arange(-half, half + 1)
        xs = np.clip((c[0] + offs * nrm[0]).round().astype(int), 0, a.shape[1] - 1)
        ys = np.clip((c[1] + offs * nrm[1]).round().astype(int), 0, a.shape[0] - 1)
        prof = a[ys, xs]
        g = np.diff(prof)
        if mode == "dark_to_light":
            k = int(np.argmax(g))
        elif mode == "light_to_dark":
            k = int(np.argmin(g))
        else:
            k = int(np.argmax(np.abs(g)))
        pts.append(c + nrm * (offs[k] + 0.5))
    pts = np.array(pts)
    m = pts.mean(0)
    u, s, vt = np.linalg.svd(pts - m)
    dirv = vt[0]
    resid = np.abs((pts - m) @ np.array([-dirv[1], dirv[0]]))
    return {"point": m.tolist(), "dir": dirv.tolist(), "rms": float(np.sqrt((resid ** 2).mean())),
            "pts": pts.round(1).tolist()}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    cmd, args = argv[0], argv[1:]
    if cmd == "info":
        a = load(args[0])
        print("SIZE", a.shape[1], a.shape[0])
    elif cmd == "crop":
        crop(args)
    elif cmd == "edges":
        spec = json.load(open(args[1]))
        out = {}
        for name, s in spec.items():
            out[name] = fit_line(args[0], s["p0"], s["p1"], s.get("half", 12), s.get("n", 40), s.get("mode", "any"))
        json.dump(out, open(args[2], "w"), indent=1)
        for k, v in out.items():
            print("EDGE", k, [round(x, 2) for x in v["point"]], [round(x, 4) for x in v["dir"]], "rms", round(v["rms"], 2))


main()
