# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""image_light.py — how much of the picture the pinhole lights, traced through the real solids: the wall cut, adapter, gasket, plates, carrier
countersink, shim, ring and star knobs, then every fixed part of the camera and the film frame itself.

    python image_light.py                       # every pose; fails if any lights less of the picture than LIT records
    python image_light.py --csk 120 --no-knobs  # with another countersink angle, or no star knobs in the way
    python image_light.py --out maps.npz        # keep the maps for a picture
"""
import argparse
import math
import re
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import container_all as A
import disc_def as D
import film_def as F
import film_reach
import kernel as K
import tbs_constants as t

MID = (t.FP_Y + t.FP_Y_MIN) / 2
POSES = {"square, racked back": (0, 0, t.FP_Y), "square, Yd 1850": (0, 0, 1850), "square, Yd 1400": (0, 0, 1400), "square, mid-rail": (0, 0, MID), "square, fully forward": (0, 0, t.FP_FLAT_MIN),
         "swing 12°": (0, 12, MID), "swing -12°": (0, -12, MID), "swing 28°": (0, t.MAX_SWING_DEG, MID), "swing -28°": (0, -t.MAX_SWING_DEG, MID), "tilt 20°": (20, 0, MID), "tilt 40°": (t.MAX_TILT_DEG, 0, MID),
         "tilt -40°": (-t.MAX_TILT_DEG, 0, MID), "tilt 40°, swing 17°": (t.MAX_TILT_DEG, t.MAX_SWING_AT_FULL_TILT, MID)}
EYE = np.array([t.PH_X, t.PH_INBOARD, t.PH_H])
FRONT = -F.LT - t.DIBOND_T - t.MAG_TAPE_T - t.MUSLIN_T       # the muslin's face, from the frame's back
LIT = {"square, racked back": (0, 0), "square, Yd 1850": (0, 0), "square, Yd 1400": (0, 18.5), "square, mid-rail": (10.2, 33.3), "square, fully forward": (90.4, 94.1),
       "swing 12°": (17.2, 26.2), "swing -12°": (17.2, 26.2), "swing 28°": (24.7, 28.5), "swing -28°": (24.7, 28.5), "tilt 20°": (13.2, 33.1), "tilt 40°": (18.4, 32.1), "tilt -40°": (18.4, 32.1),
       "tilt 40°, swing 17°": (19.9, 32.2)}              # % of the picture with no light, and with less than full, as designed: decision 108
SLACK = 0.5
NX, NZ = 133, 63
THETA, PHI = np.arange(0, 74.1, 0.5), np.arange(0, 90.1, 5)
NOT_A_PART = re.compile(r"Cone|arrow|label", re.I)


def triangles(body, tol=0.02, ang=0.05):
    v, tri = K.mesh(body, tol, ang)
    v = np.array(v, float)
    return v[np.array(tri)]


def struck(tri, o, d, far=np.inf, chunk=400_000):
    """Which rays o + s·d, 0 < s < far, meet a triangle."""
    a, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    out, step = np.zeros(len(d), bool), max(1, chunk // len(tri))
    far = np.broadcast_to(far, len(d))
    for i in range(0, len(d), step):
        O, V, L = o[i:i + step, None], d[i:i + step, None], far[i:i + step, None]
        p = np.cross(V, e2)
        det = (p * e1).sum(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f, s = 1 / det, O - a
            u = f * (s * p).sum(-1)
            q = np.cross(s, e1)
            v, w = f * (V * q).sum(-1), f * (q * e2).sum(-1)
            out[i:i + step] = ((np.abs(det) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (w > 1e-6) & (w < L)).any(1)
    return out


def disc(n):
    """Points spread evenly over the pinhole, at the middle of the shim's thickness."""
    k = np.arange(n) + 0.5
    r, a = t.PH_D / 2 * np.sqrt(k / n), k * math.pi * (3 - math.sqrt(5))
    return np.stack([r * np.cos(a), np.full(n, D.CAR1 + t.PDH_SHIM_T / 2), r * np.sin(a)], 1)


def _through(job):
    """Every angle off the axis in the one plane at `phi`: only triangles within the pinhole's own width of that plane can matter."""
    phi, tri, n = job
    a, b = np.radians(THETA), math.radians(phi)
    d = np.stack([np.sin(a) * math.cos(b), np.cos(a), np.sin(a) * math.sin(b)], 1)
    o, v = np.tile(disc(n), (len(d), 1)), np.repeat(d, n, 0)
    blocked = {}
    for k, q in tri.items():
        off = q @ np.array([-math.sin(b), 0, math.cos(b)])
        q = q[(off.min(1) < t.PH_D) & (off.max(1) > -t.PH_D)]
        blocked[k] = (struck(q, o, v) | struck(q, o, -v)).reshape(len(d), n) if len(q) else np.zeros((len(d), n), bool)
    return 1 - np.any(list(blocked.values()), axis=0).mean(1), {k: b.mean(1) for k, b in blocked.items()}


def holder_map(csk=None, knobs=True, n=240):
    """→ (share of the pinhole seen [theta, phi], the same shut off by each solid). Star knobs stand at 45°, so a quarter turn is enough."""
    if csk:
        t.PDH_CARRIER_CSK, t.PDH_CARRIER_CSK_D = csk, t.PDH_CARRIER_BORE + 2 * t.PDH_DISC_T * math.tan(math.radians(csk / 2))
    P, J = D.build()
    tri = {p.name: triangles(p.solid, 0.002 if p.key in ("shim", "carrier") else 0.05) for p in P}
    tri["Star knobs"] = np.concatenate([triangles(j.solid, 0.05) for j in J if j.name == "Star knob"])
    if not knobs:
        del tri["Star knobs"]
    with ProcessPoolExecutor(8) as ex:
        got = list(ex.map(_through, [(a, tri, n) for a in PHI]))
    return np.array([g[0] for g in got]).T, {k: np.array([g[1][k] for g in got]).T for k in tri}


def seen(share, d):
    """`share` read off for directions d [..., 3]."""
    th = np.degrees(np.arctan2(np.hypot(d[..., 0], d[..., 2]), d[..., 1]))
    ph = np.degrees(np.arctan2(np.abs(d[..., 2]), np.abs(d[..., 0])))
    i, j = np.clip(th / (THETA[1] - THETA[0]), 0, len(THETA) - 1.001), np.clip(ph / (PHI[1] - PHI[0]), 0, len(PHI) - 1.001)
    i0, j0 = i.astype(int), j.astype(int)
    a, b = i - i0, j - j0
    return np.where(th > THETA[-1], 0, (1 - a) * (1 - b) * share[i0, j0] + a * (1 - b) * share[i0 + 1, j0] + (1 - a) * b * share[i0, j0 + 1] + a * b * share[i0 + 1, j0 + 1])


def picture(tilt, swing, yd):
    """→ (points of the picture [NZ, NX, 3], the film's normal) in container coordinates."""
    M, p, q, _ = F.pose(tilt, swing)
    cx, cz = (t.FP_FRAME_X_L + t.FP_FRAME_X_R) / 2, (t.FP_FRAME_Z0 + t.FP_FRAME_Z1) / 2
    u, w = np.meshgrid(((np.arange(NX) + 0.5) / NX - 0.5) * t.FP_IMAGE_W, ((np.arange(NZ) + 0.5) / NZ - 0.5) * t.FP_IMAGE_H)
    M = np.array(M)
    return np.stack([u, 0 * u + FRONT, w], -1) @ M.T + np.array([cx + p, yd, cz + q]), M @ np.array([0, 1, 0])


def shaded(pts, bodies):
    """Points whose line to the pinhole a body crosses, stopping 3mm short of the picture → (mask, {name: share of the picture})."""
    d = pts.reshape(-1, 3) - EYE
    r = np.linalg.norm(d, axis=1)
    d = d / r[:, None]
    o, out, who = np.broadcast_to(EYE, d.shape), np.zeros(len(d), bool), {}
    with np.errstate(divide="ignore"):
        inv = 1 / np.where(d == 0, 1e-12, d)
    for name, body, box in bodies:
        a, b = (np.array(box[0]) - EYE) * inv, (np.array(box[1]) - EYE) * inv
        near, far = np.minimum(a, b).max(1), np.maximum(a, b).min(1)
        k = np.nonzero((far > np.maximum(near, 0)) & (near < r - 3))[0]
        if not len(k):
            continue
        if name not in _TRI or _TRI[name][0] is not body:
            _TRI[name] = body, triangles(body, 0.3, 0.3)
        hit = struck(_TRI[name][1], o[k], d[k], r[k] - 3)
        if hit.any():
            out[k[hit]] = True
            who[name] = who.get(name, 0) + hit.mean() * len(k) / len(d)
    return out.reshape(pts.shape[:-1]), who


_TRI = {}


def _pose(job):
    name, (tilt, swing, yd), share, bare = job
    pts, normal = picture(tilt, swing, yd)
    d = pts - EYE
    r = np.linalg.norm(d, axis=-1)
    e = d / r[..., None]
    fall = e[..., 1] * np.abs(e @ normal) / r ** 2
    T, T0 = seen(share, d), seen(bare, d)
    P, J = F.build(muslin=False)
    F.posed(P, J, tilt, swing, yd)
    film = [(f"film: {q.name}", q.solid, K.bounds(q.solid)) for q in P if q.moves and "ACM" not in q.name]
    dark, who = shaded(pts, REST + film)
    return name, T, T0, fall, dark, who


REST = []


def _load(path, names):
    global REST
    REST = [(n, b, K.bounds(b)) for n, b in zip(names, K.load(path)) if n]


def fixed():
    """The camera's fixed parts by name, less the holder itself, the film's own parts and what the models draw as light."""
    path, rows = A.stored()
    return path, [None if tag in ("Optical Cone", "Image Cone") or own in ("film_motion", "film_def", "disc_def") or NOT_A_PART.search(name) or film_reach.LAID_BY.search(name) else name for tag, name, _, _, own in rows]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csk", type=float)
    ap.add_argument("--no-knobs", action="store_true", help="as if the star knobs stood clear of the light")
    ap.add_argument("--out")
    a = ap.parse_args()
    share, by = holder_map(a.csk, not a.no_knobs)
    carrier = by["ICP-02 Pinhole carrier"]
    bare = 1 - by["Pinhole shim"]                                       # what the shim's own hole passes: the part no carrier can better
    rel = share / np.maximum(bare, 1e-9)
    edge = lambda g, x: THETA[np.argmax(g[:, 9] < x)] if (g[:, 9] < x).any() else THETA[-1]
    print(f"holder, along a diagonal through a knob: full light to {edge(rel, .99) - .5:.1f}°, half at {edge(rel, .5):.1f}°, none past {edge(rel, .005):.1f}°")
    for k, b in sorted(by.items(), key=lambda q: -q[1].sum()):
        if (b > 0.01).any():
            i = np.argmax((b > 0.01).any(1))
            print(f"    {k:32s} first takes light at {THETA[i]:.1f}°, all of it at {THETA[np.argmax((b > .99).any(1))] if (b > .99).any() else 'never'}")
    path, names = fixed()
    maps, worse = {}, []
    print(f"{'':24s} no light   dimmed   darkest lit corner   shaded by parts")
    with ProcessPoolExecutor(6, initializer=_load, initargs=(path, names)) as ex:
        for name, T, T0, fall, dark, who in ex.map(_pose, [(k, v, share, bare) for k, v in POSES.items()]):
            r = T / np.maximum(T0, 1e-9)
            black, less = 100 * (r < 0.005).mean(), 100 * (r < 0.99).mean()
            e = fall * T / (fall * T).max()
            maps[name] = np.stack([r, dark, e])
            lost = 100 * (dark & (r >= .005)).mean()
            if black > LIT[name][0] + SLACK or less > LIT[name][1] + SLACK or lost > SLACK:
                worse.append(name)
            print(f"{name:24s} {black:6.1f}%  {less:6.1f}%   {e[r >= .005].min():8.3f}   {lost:5.1f}%  " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in sorted(who.items(), key=lambda q: -q[1])[:5]))
    if a.out:
        np.savez(a.out, share=share, theta=THETA, carrier=carrier, **maps)
    if worse:
        raise SystemExit("less of the picture lit than recorded: " + "; ".join(worse))
    print("no pose lights less of the picture than recorded")


if __name__ == "__main__":
    main()
