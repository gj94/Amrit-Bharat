"""Solve the camera of a reference photo from landmark correspondences and report
per-landmark reprojection errors against the current loco model.

blender -b --factory-startup -P scripts/pnp.py -- <landmarks.json> <out.json>
landmarks.json: {"image": [w, h], "f0": guess_px, "cam0": [x,y,z], "look0": [x,y,z],
                 "points": {name: {"px": [u, v], "xyz": [x, y, z]} or {"px":..., "expr": "python expr"}}}
"expr" is evaluated with the loco module's functions in scope (yf, front_surface_y, ...).
"""
import json
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loco  # noqa: E402


def rot_from_look(cam, look):
    f = np.array(look, float) - np.array(cam, float)
    f /= np.linalg.norm(f)
    up = np.array([0, 0, 1.0])
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    # camera axes: x right, y down, z forward
    return np.stack([r, -u, f])


def rodrigues(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def project(params, R0, P, cx, cy):
    w, t, f = params[:3], params[3:6], params[6]
    R = rodrigues(w) @ R0
    Pc = (P - t) @ R.T
    return np.stack([f * Pc[:, 0] / Pc[:, 2] + cx, f * Pc[:, 1] / Pc[:, 2] + cy], 1), Pc


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    spec = json.load(open(a[0]))
    W, H = spec["image"]
    cx, cy = W / 2, H / 2
    names, P, uv = [], [], []
    env = {k: getattr(loco, k) for k in dir(loco) if not k.startswith("_")}
    env["math"] = math
    for n, d in spec["points"].items():
        xyz = d["xyz"] if "xyz" in d else eval(d["expr"], env)
        names.append(n)
        P.append(xyz)
        uv.append(d["px"])
    P, uv = np.array(P, float), np.array(uv, float)
    R0 = rot_from_look(spec["cam0"], spec["look0"])
    x = np.array([0, 0, 0, *spec["cam0"], spec["f0"]], float)
    prior = spec.get("prior_cam_z")      # [z, sigma] -> soft constraint in "pixels"

    def resid(xx):
        pr_, _ = project(xx, R0, P, cx, cy)
        r_ = (pr_ - uv).ravel()
        if prior:
            r_ = np.append(r_, (xx[5] - prior[0]) / prior[1] * 10.0)
        return r_
    for it in range(200):
        r = resid(x)
        J = np.zeros((r.size, x.size))
        for k in range(x.size):
            dx = np.zeros_like(x)
            dx[k] = 1e-4 if k < 6 else 1.0
            J[:, k] = (resid(x + dx) - r) / dx[k]
        lam = 1e-3
        step = np.linalg.solve(J.T @ J + lam * np.eye(x.size), -J.T @ r)
        x = x + step
        if np.linalg.norm(step) < 1e-7:
            break
    pr, Pc = project(x, R0, P, cx, cy)
    err = pr - uv
    R = rodrigues(x[:3]) @ R0
    out = {"f": x[6], "cam": x[3:6].tolist(), "R": R.tolist(), "rms": float(np.sqrt((err ** 2).sum(1).mean())),
           "points": {n: {"px": uv[i].tolist(), "proj": pr[i].round(1).tolist(), "err": err[i].round(1).tolist(),
                          "xyz": P[i].round(3).tolist()} for i, n in enumerate(names)}}
    json.dump(out, open(a[1], "w"), indent=1)
    print("PNP f=%.1f cam=%s rms=%.2fpx" % (x[6], np.round(x[3:6], 3), out["rms"]))
    for n in names:
        e = out["points"][n]["err"]
        print("  %-14s err %6.1f %6.1f" % (n, e[0], e[1]))


if __name__ == "__main__":
    main()
