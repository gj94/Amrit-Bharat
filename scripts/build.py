"""Build the Amrit Bharat 2.0 vehicles and export glTF files for Godot.

Run:  blender --background --factory-startup --python scripts/build.py -- [WAP5 SL GS SLRD rake]
(no arguments = everything). Outputs go to export/ and amrit_bharat_2.blend.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, "export")
os.makedirs(EXPORT, exist_ok=True)

import bpy  # noqa: E402
import importlib  # noqa: E402
import ablib  # noqa: E402
import bogies  # noqa: E402
import coach  # noqa: E402
import loco  # noqa: E402
for mod in (ablib, bogies, coach, loco):
    importlib.reload(mod)

# master vehicles are laid side by side in the .blend (render.py uses the same offsets)
LAYOUT_X = {"WAP5": 10.0, "SLRD": 22.0, "GS": 34.0, "SL": 46.0}


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
        for b in list(blocks):
            blocks.remove(b)


def hierarchy(root):
    out = [root]
    for ch in root.children:
        out += hierarchy(ch)
    return out


def tri_count(root):
    n = 0
    for o in hierarchy(root):
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            for p in o.data.polygons:
                n += len(p.vertices) - 2
    return n


def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True,
        export_apply=True, export_yup=True, export_cameras=False,
        export_lights=False, export_extras=False)


def instance(root, prefix, target_coll, parent=None):
    cp = root.copy()
    cp.name = f"{prefix}_{root.name}"
    target_coll.objects.link(cp)
    cp.parent = parent
    for ch in root.children:
        instance(ch, prefix, target_coll, cp)
    return cp


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = set(argv) or {"WAP5", "SL", "GS", "SLRD", "rake"}
    if "rake" in want:
        want |= {"WAP5", "SL", "GS", "SLRD"}
    t0 = time.time()
    clear_scene()
    bpy.context.scene.unit_settings.system = 'METRIC'
    ablib.make_materials()
    vehicles = ablib.coll("AB2_Vehicles")
    roots = {}
    if "WAP5" in want:
        roots["WAP5"] = loco.build_loco(vehicles)
        print(f"WAP5 built {time.time() - t0:.1f}s")
    for kind in ("SL", "GS", "SLRD"):
        if kind in want:
            roots[kind] = coach.build_coach(kind, vehicles)
            print(f"{kind} built {time.time() - t0:.1f}s")
    bpy.context.view_layer.update()

    # every visible mesh needs UVs now that materials carry detail textures
    # (bogies, wheelsets and pantograph parts are built without them)
    for r in roots.values():
        for o in hierarchy(r):
            if o.type == 'MESH' and not o.name.endswith("-colonly") and not o.data.uv_layers:
                ablib.box_uv(o, 0.5)

    for key, r in roots.items():
        path = os.path.join(EXPORT, f"{r.name}.glb")
        export(hierarchy(r), path)
        print(f"exported {path}  tris={tri_count(r)}")

    if "rake" in want:
        rake = ablib.coll("AB2_Rake")
        rake_root = ablib.empty("AB2_Rake", (0, 0, 0), rake)
        order = ["SLRD"] + ["GS"] * 4 + ["SL"] * 12 + ["GS"] * 4 + ["SLRD"]
        instance(roots["WAP5"], "L1", rake, rake_root)
        y = -loco.COUPLER_FACE - 12.0
        for i, kind in enumerate(order):
            car = instance(roots[kind], f"C{i + 1:02d}", rake, rake_root)
            car.location = (0, y, 0)
            if kind == "SLRD" and i == 0:
                car.rotation_euler = (0, 0, 3.14159265)
            y -= 24.0
        lr = instance(roots["WAP5"], "L2", rake, rake_root)
        lr.location = (0, y + 12.0 - loco.COUPLER_FACE, 0)
        lr.rotation_euler = (0, 0, 3.14159265)
        bpy.context.view_layer.update()
        export(hierarchy(rake_root), os.path.join(EXPORT, "AB2_Rake.glb"))
        rake_root.location.x = -8.0
        print("rake exported")

    for key, r in roots.items():
        r.location.x = LAYOUT_X[key]
    name = "amrit_bharat_2.blend" if want >= {"WAP5", "SL", "GS", "SLRD"} else "amrit_bharat_2_partial.blend"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, name))
    print(f"all done in {time.time() - t0:.1f}s -> {name}")


main()
