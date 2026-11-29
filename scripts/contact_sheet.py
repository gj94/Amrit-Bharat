"""Contact sheet of PNG renders (so a whole set can be reviewed at a glance).
blender -b --factory-startup -P scripts/contact_sheet.py -- <out.jpg> <cols> <img> [<img> ...]"""
import sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
out, cols, files = a[0], int(a[1]), a[2:]
TW, TH = 640, 360
rows = (len(files) + cols - 1) // cols
sheet = np.zeros((TH * rows, TW * cols, 4), np.float32)
sheet[..., 3] = 1
for i, f in enumerate(files):
    im = bpy.data.images.load(f)
    w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    ys = (np.arange(TH) * h / TH).astype(int)
    xs = (np.arange(TW) * w / TW).astype(int)
    th = px[ys][:, xs]
    r, c = i // cols, i % cols
    y0 = (rows - 1 - r) * TH
    sheet[y0:y0 + TH, c * TW:(c + 1) * TW] = th
img = bpy.data.images.new("sheet", TW * cols, TH * rows)
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = out
img.file_format = 'JPEG'
bpy.context.scene.render.image_settings.quality = 85
img.save()
print("sheet", out, len(files))
