"""Jointly fit the photo camera and the nose dimensions to landmark pixels.

blender -b --factory-startup -P scripts/fit_nose.py -- refs/ref_ig_01_landmarks.json
Prints the fitted nose parameters and per-landmark residuals.
"""
import json
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnp import rot_from_look, rodrigues  # noqa: E402  (pnp.main is guarded below)

SHAPE = [  # name, start, prior sigma (m) -- keeps the fit from wandering
    ("g_top", 0.90, 0.3), ("g_bot", 1.02, 0.3), ("ug_hw", 0.80, 0.3), ("rake", 0.39, 0.3),
    ("ug_depth", 0.25, 0.2), ("b_hw", 0.70, 0.3), ("pod_x", 0.93, 0.3), ("door_y", 7.1, 0.2),
    ("y_front", 9.2, 0.15)]
HW = 1.571


def points(s):
    g_top, g_bot, ug_hw, rake, ugd, b_hw, pod_x, door_y, yfr = s
    ywb = yfr                      # front face y at the windshield bottom (z 2.75)
    ywt = ywb - rake               # windshield top (z 3.52)
    yub = ywt - 0.04
    yut = yub - ugd
    yb = ywb + 0.07                # bonnet base sits slightly proud of the windshield bottom
    return {
        "glass_tl": (g_top, ywt, 3.52), "glass_tr": (-g_top, ywt, 3.52),
        "glass_bl": (g_bot, ywb, 2.75), "glass_br": (-g_bot, ywb, 2.75),
        "ug_tl": (ug_hw, yut, 3.82), "ug_tr": (-ug_hw, yut, 3.82),
        "ug_bl": (ug_hw, yub, 3.58), "ug_br": (-ug_hw, yub, 3.58),
        "bonnet_tl": (b_hw, yb + 0.025, 2.622), "bonnet_tr": (-b_hw, yb + 0.025, 2.622),
        "bonnet_bl": (b_hw, yb + 0.05, 2.18), "bonnet_br": (-b_hw, yb + 0.05, 2.18),
        "pod_l": (pod_x, yb, 2.25), "pod_r": (-pod_x, yb, 2.25),
        "coupler": (0.0, yb + 0.13, 1.105),
        "door_top": (-HW, door_y, 3.48), "door_bot": (-HW, door_y, 1.78),
        "wheel_rail": (-0.85, 6.5, 0.0)}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    spec = json.load(open(a[0]))
    W, H = spec["image"]
    names = list(spec["points"].keys())
    uv = np.array([spec["points"][n]["px"] for n in names], float)
    R0 = rot_from_look(spec["cam0"], spec["look0"])
    s0 = np.array([v for _, v, _ in SHAPE])
    sig = np.array([v for _, _, v in SHAPE])
    # params: rot(3) cam(3) f cx cy shape(9)
    x = np.concatenate([[0, 0, 0], spec["cam0"], [spec["f0"], W / 2, H / 2], s0])

    def resid(xx):
        R = rodrigues(xx[:3]) @ R0
        t, f, cx, cy = xx[3:6], xx[6], xx[7], xx[8]
        pts = points(xx[9:])
        P = np.array([pts[n] for n in names])
        Pc = (P - t) @ R.T
        pr = np.stack([f * Pc[:, 0] / Pc[:, 2] + cx, f * Pc[:, 1] / Pc[:, 2] + cy], 1)
        r = list((pr - uv).ravel())
        # straight 3D lines (e.g. stripe edges along the side) must pass through their pixels
        for ln in spec.get("lines", []):
            A = np.array([ln["p0"], np.add(ln["p0"], np.multiply(ln["dir"], 4.0))], float)
            Ac = (A - t) @ R.T
            a2 = np.stack([f * Ac[:, 0] / Ac[:, 2] + cx, f * Ac[:, 1] / Ac[:, 2] + cy], 1)
            d = a2[1] - a2[0]
            nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            for q in ln["pts"]:
                r.append(float((np.array(q) - a2[0]) @ nrm))
        r.append((xx[5] - 1.6) / 0.3 * 10)                     # eye height prior
        r += list((xx[7:9] - np.array([W / 2, H / 2])) / 20.0 * 10)   # principal point at centre
        r += list((xx[9:] - s0) / sig * 3)                    # weak shape priors
        return np.array(r), pr
    for it in range(300):
        r, _ = resid(x)
        J = np.zeros((r.size, x.size))
        for k in range(x.size):
            dx = np.zeros_like(x)
            dx[k] = 1e-4 if (k < 6 or k >= 9) else 0.5
            J[:, k] = (resid(x + dx)[0] - r) / dx[k]
        step = np.linalg.solve(J.T @ J + 1e-2 * np.eye(x.size), -J.T @ r)
        x = x + step * 0.7
        if np.linalg.norm(step) < 1e-8:
            break
    r, pr = resid(x)
    err = pr - uv
    print("FIT f=%.0f cam=%s pp=(%.0f,%.0f) rms=%.2fpx" % (x[6], np.round(x[3:6], 2), x[7], x[8],
                                                           np.sqrt((err ** 2).sum(1).mean())))
    for (n, v0, _), v in zip(SHAPE, x[9:]):
        print("  SHAPE %-9s %.3f  (was %.3f)" % (n, v, v0))
    for i, n in enumerate(names):
        print("  %-12s err %6.1f %6.1f" % (n, err[i, 0], err[i, 1]))
    json.dump({"f": x[6], "cam": x[3:6].tolist(), "R": (rodrigues(x[:3]) @ R0).tolist(),
               "pp": x[7:9].tolist(), "shape": dict(zip([s[0] for s in SHAPE], x[9:].tolist()))},
              open(a[1] if len(a) > 1 else "fit.json", "w"), indent=1)


if __name__ == "__main__":
    main()
