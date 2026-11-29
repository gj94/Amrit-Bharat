"""Build one or more of the extra vehicles into stock/<NAME>/ (glb + blend + renders).

blender --background --factory-startup --python scripts/build_stock.py -- WAP4 [WAP5 ...] [--render] [--fast]
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import ablib  # noqa: E402
import stocklib  # noqa: E402
import bogielib  # noqa: E402

# name -> (module, key, kind)
REG = {
    "WAP4": ("eloco", "WAP4", "loco"),
    "WAP5": ("eloco", "WAP5", "loco"),
    "WDM3A": ("dloco", "WDM3A", "loco"),
    "WDM3D": ("dloco", "WDM3D", "loco"),
    "WDP4": ("dloco", "WDP4", "loco"),
    "WDP4B": ("dloco", "WDP4B", "loco"),
    "WDP4D": ("dloco", "WDP4D", "loco"),
    "TEJAS_CC": ("coachvar", "TEJAS_CC", "coach"),
    "HUMSAFAR_3A": ("coachvar", "HUMSAFAR_3A", "coach"),
    "GARIBRATH_3A": ("coachvar", "GARIBRATH_3A", "coach"),
    "ANTYODAYA_GS": ("coachvar", "ANTYODAYA_GS", "coach"),
    "VISTADOME": ("coachvar", "VISTADOME", "coach"),
    "PANTRY": ("coachvar", "PANTRY", "coach"),
    "EOG": ("coachvar", "EOG", "coach"),
    "DOUBLEDECKER": ("ddeck", "DOUBLEDECKER", "coach"),
    "EMU": ("mu", "EMU", "mu"),
    "MEMU": ("mu", "MEMU", "mu"),
    "DEMU": ("mu", "DEMU", "mu"),
}
try:
    import stock_registry  # optional extra entries
    REG.update(stock_registry.REG)
except ImportError:
    pass


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for b in list(blocks):
            blocks.remove(b)


def hierarchy(root):
    out = [root]
    for ch in root.children:
        out += hierarchy(ch)
    return out


INTERIOR = {
    "WAP4": "Both cabs (desk with speed display, status display, gauges, brake valve handles, switch rows, seats, hand brake wheel, fan), "
            "and the machine room between them: two side corridors round a central block of lettered equipment - BA panels, rectifier "
            "blocks RSI-1/2, smoothing reactors, the transformer with tap changer behind mesh screens, MVRH and MVMT blowers, compressor "
            "and Arno converter. Equipment order is representative.",
    "WAP5": "Both cabs, and the machine room with side corridors round lettered cubicles: SB-1/2, traction converters SR-1/2, auxiliary "
            "converter BUR, oil cooling unit, compressor and filter block. Equipment order is representative.",
    "WDM3A": "Cab with an AAR-type control stand on the left (gauge panel, throttle, reverser and dynamic-brake handles), brake valve "
             "pedestal, two seats, hand brake wheel, and the electrical control cabinet on the long-hood wall. Inside the hoods: a V-type "
             "engine with main generator, turbocharger and exhaust, radiator cores, fan drive and compressor (hide the *_hood and *_rad "
             "objects to see them; `renders/engine.png` is such a cutaway).",
    "WDM3D": "As the WDM-3A: control-stand cab, electrical control cabinet, engine and generator in the hood, radiator compartment.",
    "WDP4": "Desk-type cab (displays, gauges, brake handles, switch rows, seats), electrical cabinets in the dynamic-brake section, the "
            "V-16 engine and alternator in the hood, radiator cores and compressor at the rear.",
    "WDP4B": "As the WDP-4, with the wide cab.",
    "WDP4D": "Both cabs with desk-type consoles, electrical cabinets, the V-16 engine and alternator in the hood, radiator compartment.",
    "TEJAS_CC": "78 reclining seats 3+2 in blue with yellow lumbar insets, seat-back screens, fold-down trays and magazine nets, blue "
                "window blinds, overhead racks with reading-light strips, lowered AC duct with diffusers and LED strips, glass sliding "
                "doors at the saloon ends, displays on the bulkheads, vestibules with four toilets and wash basins.",
    "HUMSAFAR_3A": "Ten bays of AC 3-tier berths with numbered plates, charging points, ladders, curtains, bedding on the upper berths, "
                   "reading lamps, window blinds, AC duct; vestibules with four toilets and wash basins.",
    "GARIBRATH_3A": "As the Humsafar coach: ten AC 3-tier bays with bedding, curtains and charging points, toilets and vestibules.",
    "ANTYODAYA_GS": "Ten bays of cushioned bench seats with upper seat-berths, luggage racks, ceiling fans, charging points, toilets.",
    "VISTADOME": "44 red seats 2+2 with white headrest covers under glass roof panels, overhead displays, a luggage rack and a mini "
                 "pantry (fridge, oven, coffee machine) at the entrance end, and an observation lounge with a rail at the glazed end.",
    "PANTRY": "Kitchen along one side: stainless counters, ovens, sinks with water boilers, burners with pots under extraction "
              "canopies, overhead cupboards, fridges, stacked crates, serving hatches and a menu board on the corridor partition.",
    "EOG": "Two diesel generator sets (engine, radiator, alternator, exhaust), a generator control board with meters and lamps, a fuel "
           "day tank, the luggage room with shelves and sliding doors, and the guard's compartment with seat, desk, hand brake and gauge.",
    "DOUBLEDECKER": "Two decks of 3+2 seats between the bogies, stairs up and down at each end with a glass balustrade, end sections "
                    "with seats, a toilet cubicle, luggage shelves and a cupboard, parcel shelves on both decks.",
    "EMU": "Driving cab, a high-tension equipment compartment behind it (cubicles behind a mesh screen), and the passenger saloon: "
           "facing bench seats, stanchions, grab rails with hanging handles, stainless luggage racks, doorway screens, ceiling fans.",
    "MEMU": "As the EMU: cab, equipment compartment, saloon with benches, racks, grab rails and fans.",
    "DEMU": "Driving cab, an engine room behind it (engine and alternator, radiator, control board) and the passenger saloon.",
}


def write_readme(out, name, root, mod, key, kind, tris, L, H, objs):
    d = getattr(mod, "SPECS", {}).get(key, {}).get("docs")
    if not d:
        return
    nodes = sorted({o.name for o in objs if o.parent == root})
    lines = [f"# {d['title']}", "",
             f"Generated by `scripts/{mod.__name__}.py` (`build_stock.py -- {name}`). Metres, rail top at Y = 0 in Godot, "
             "front faces Godot -Z, origin midway between the bogie centres.", "",
             f"| File | |", "|---|---|", f"| `{root.name}.glb` | glTF for Godot, about {tris // 1000}k triangles, textures embedded |",
             f"| `{root.name}.blend` | Blender source of the same build |", "| `renders/*.png` | Cycles previews of this model |", "",
             f"Model as built: {L * 1000:,.0f} mm long over buffers/couplers, {H * 1000:,.0f} mm to the highest point "
             "(raised pantograph or roof fittings).", "",
             "## Dimensions used", "", "**From the published specification:**", ""]
    lines += [f"- {x}" for x in d["official"]]
    lines += ["", "**Estimated (not found in a published table; taken from photographs or derived):**", ""]
    lines += [f"- {x}" for x in d["estimated"]]
    lines += ["", "## Notes", "", d["notes"], ""]
    if name in INTERIOR:
        lines += ["## Interior", "", INTERIOR[name], ""]
    lines += ["## Sources", ""]
    lines += [f"- {x}" for x in d["sources"]]
    lines += ["", "## Top-level nodes", "", "```"] + nodes + ["```", "",
              "Doors have their origin on the hinge; bogies are pivots holding a frame and wheelsets (spin about X); "
              "pantographs are Base > LowerArm > UpperArm > Head. `*_Weathering` is an optional alpha-blended dirt layer.", ""]
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write(chr(10).join(lines))


def build_one(name, do_render, fast):
    mod_name, key, kind = REG[name]
    t0 = time.time()
    clear_scene()
    bpy.context.scene.unit_settings.system = 'METRIC'
    ablib.make_materials()
    stocklib.extra_materials()
    bogielib.extra_materials()
    mod = __import__(mod_name)
    root = mod.build(key, ablib.coll("Stock"))
    bpy.context.view_layer.update()
    objs = hierarchy(root)
    tris = 0
    ys, zs = [], []
    for o in objs:
        if o.type != 'MESH':
            continue
        if not o.name.endswith("-colonly"):
            if not o.data.uv_layers:
                ablib.box_uv(o, 0.5)
            tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                ys.append(w.y)
                zs.append(w.z)
    out = os.path.join(ROOT, "stock", name)
    os.makedirs(os.path.join(out, "renders"), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, f"{root.name}.glb"), export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_extras=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{root.name}.blend"), compress=True)
    L = max(ys) - min(ys)
    write_readme(out, name, root, mod, key, kind, tris, L, max(zs), objs)
    print(f"STOCK {name}: tris={tris} length={L:.3f} height={max(zs):.3f} built in {time.time() - t0:.1f}s")
    if do_render:
        import render
        render.OUT = os.path.join(out, "renders")
        x = 10.0
        root.location.x = x
        co = render.setup(fast)
        bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 1280, 720
        if not fast:
            bpy.context.scene.cycles.samples = 64
        hl = L / 2
        d = L / 1.45 + 2.5
        tops = [max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in objs if o.type == 'MESH' and 'Shell' in o.name]
        shell_top = max(tops) if tops else max(zs)
        shots = {
            "front": dict(loc=(x + 6.5, hl + 8.5, 2.7), target=(x, hl - 3.5, 2.3), lens=35),
            "side": dict(loc=(x + d, 0.3, 2.3), target=(x, 0.0, 2.2), lens=24),
            "rear": dict(loc=(x - 6.0, -hl - 8.0, 3.4), target=(x, -hl + 3.5, 2.1), lens=35),
            "detail": dict(loc=(x + 3.4, hl - 1.0, 1.5), target=(x, hl - 4.2, 1.2), lens=32),
        }
        secs = getattr(mod, "SPECS", {}).get(key, {}).get("sections")
        if secs:
            cab = next(c for c in secs if c["k"] == "cab")
            zd = mod.SPECS[key]["deck"]
            shots["cab"] = dict(loc=(x - 0.1, cab["y0"] + 0.25, zd + 1.75), target=(x - 0.1, cab["y1"] + 2.0, zd + 1.0), lens=14, inside=True)
        elif kind == "loco":
            shots["cab"] = dict(loc=(x - 0.1, hl - 2.25, 3.2), target=(x - 0.1, hl + 1.0, 2.5), lens=14, inside=True)
        elif kind == "mu":
            shots["cab"] = dict(loc=(x - 0.1, hl - 1.72, 2.82), target=(x - 0.1, hl + 0.6, 1.9), lens=11, inside=True)
            shots["interior"] = dict(loc=(x + 0.0, -hl + 1.0, 2.9), target=(x, hl, 2.2), lens=16, inside=True)
        elif kind == "coach":
            cam = getattr(mod, "SPECS", {}).get(key, {}).get("cam", (0.68, 8.3, -9))
            cx, cy, ty = cam[:3]
            cz = cam[3] if len(cam) > 3 else 2.95
            shots["interior"] = dict(loc=(x + cx, cy, cz), target=(x + cx * 0.6, ty, cz - 0.7), lens=16, inside=True)
            shots["detail"] = dict(loc=(x + 4.2, hl - 0.5, 2.3), target=(x, hl - 4.5, 2.1), lens=30)
        if hasattr(mod, "extra_shots"):
            shots.update(mod.extra_shots(key, x))
        if kind == "coach":
            cam = getattr(mod, "SPECS", {}).get(key, {}).get("cam", (0.68, 8.3, -9))
            cz2 = cam[3] if len(cam) > 3 else 2.95
            if key == "EOG":
                shots["interior_rev"] = dict(loc=(x - cam[0] * 0.5, -cam[1] + 1.0, cz2 - 0.1), target=(x + cam[0] * 0.3, 9.0, cz2 - 0.9), lens=16, inside=True)
            else:      # same aisle, seen from the other end
                shots["interior_rev"] = dict(loc=(x + cam[0], -cam[1], cz2), target=(x + cam[0] * 0.6, 9.0, cz2 - 0.7), lens=16, inside=True)
        for sn, kw in shots.items():
            if ONLY and sn not in ONLY:
                continue
            hide = kw.pop("hide", ())
            light_z = kw.pop("light_z", None)
            hidden = [o for o in objs if any(h in o.name for h in hide) and not o.hide_render]
            for o in hidden:
                o.hide_render = True
            lx, ly, lz = kw["loc"]
            dy = 1 if kw["target"][1] > ly else -1
            if sn == "cab":
                render.STOCK_SPOTS = [((lx, ly + dy * (0.45 if kind != "mu" else 0.05), min(lz + 0.42, shell_top - 0.12)), 40 if kind != "mu" else 22, (0.4, 0.4))]
            else:
                zc = light_z or min(lz + 0.8, shell_top - 0.2)
                ys_ = [ly + dy * (k * 2.3 - 0.6) for k in range(10)]
                render.STOCK_SPOTS = [((x, yy, zc), 55, (0.2, 1.2)) for yy in ys_ if abs(yy) < hl - 0.4]
            render.shot(co, sn, **kw)
            for o in hidden:
                o.hide_render = False


ONLY = []


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in argv:
        if a.startswith("--shots="):
            ONLY.extend(a[8:].split(","))
    names = [a for a in argv if not a.startswith("--")]
    for n in names:
        build_one(n, "--render" in argv, "--fast" in argv)


main()
