# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""image_light.py — how much of the picture the pinhole lights, traced through the real solids: the open shutter, adapter, gasket, plates, carrier
countersink, shim, ring and ring screws, then every fixed part of the camera and the film frame itself.

    python image_light.py                       # every pose; fails if any lights less of the picture than LIT records
    python image_light.py --csk 120 --no-screws  # with another countersink angle, or no ring screws in the way
    python image_light.py --keep                # after a design change: also store what generate_image_coverage.py draws
"""
import argparse
import math
import os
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
LIT = {"square, racked back": (0, 0, 0), "square, Yd 1850": (0, 0, 0), "square, Yd 1400": (0, 0, 0), "square, mid-rail": (0, 4.3, 0), "square, fully forward": (83.3, 88.7, 0.1),
       "swing 12°": (8.9, 14.9, 0.1), "swing -12°": (8.9, 14.9, 0), "swing 28°": (19.5, 22.9, 0.1), "swing -28°": (19.5, 22.9, 0), "tilt 20°": (2.6, 9.5, 0), "tilt 40°": (8.7, 15.5, 0), "tilt -40°": (8.7, 15.5, 0.1),
       "tilt 40°, swing 17°": (10.5, 16.8, 0.1)}         # as designed, % of the picture: no light past the holder, less than full past it, and lit by the holder but shaded by the camera's fixed parts
KEPT = os.path.join(os.path.dirname(t.__file__), "image_coverage.npz")
ROLLED = [(10, 0), (20, 0), (30, 0), (t.MAX_TILT_DEG, 0), (0, 5), (0, 12), (0, 20), (0, t.MAX_SWING_DEG), (10, 10), (20, 10), (t.MAX_TILT_DEG, t.MAX_SWING_AT_FULL_TILT)]
STOP_SHORT = 50                                                             # mm short of its rack-back stop the first skate halts (operating manual, 1.9)
SLACK = 0.5
NX, NZ = 133, 63
THETA, PHI = np.arange(0, 74.1, 0.5), np.arange(-90, 90.1, 5)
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


def _reach(q, b):
    """The slopes off the axis, lowest and highest, at which a ray in the plane at angle `b` can meet each triangle: its corners give them, unless it stands level with the pinhole."""
    y = q[..., 1] - (D.CAR1 + t.PDH_SHIM_T / 2)
    level = (y.min(1) * y.max(1) <= 0) | (np.abs(y).min(1) < 1)
    y = np.where(level[:, None], 1, y)
    slope, room = (q[..., 0] * math.cos(b) + q[..., 2] * math.sin(b)) / y, t.PH_D / np.abs(y).min(1)
    return np.where(level, -np.inf, slope.min(1) - room), np.where(level, np.inf, slope.max(1) + room)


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
        blocked[k] = np.zeros((len(d), n), bool)
        lo, hi = _reach(q, b)
        for i in range(0, len(d), 4):
            rays, slope = slice(i * n, (i + 4) * n), np.tan(a[i:i + 4])
            near = q[(lo < slope[-1]) & (hi > slope[0])]
            if len(near):
                blocked[k][i:i + 4] = (struck(near, o[rays], v[rays]) | struck(near, o[rays], -v[rays])).reshape(-1, n)
    return 1 - np.any(list(blocked.values()), axis=0).mean(1), {k: b.mean(1) for k, b in blocked.items()}


def holder_map(csk=None, screws=True, n=240):
    """→ (share of the pinhole seen [theta, phi], the same shut off by each solid). The holder is alike left and right, so the half turn from straight down to straight up is enough."""
    if csk:
        t.PDH_CARRIER_CSK, t.PDH_CARRIER_CSK_D = csk, t.PDH_CARRIER_BORE + 2 * t.PDH_DISC_T * math.tan(math.radians(csk / 2))
    P, J = D.build(lift=None)
    tri = {p.name: triangles(p.solid, 0.002 if p.key in ("shim", "carrier") else 0.05) for p in P}
    tri["Ring screws"] = np.concatenate([triangles(j.solid, 0.05) for j in J if j.name == "Ring screw"])
    if not screws:
        del tri["Ring screws"]
    with ProcessPoolExecutor(8) as ex:
        got = list(ex.map(_through, [(a, tri, n) for a in PHI]))
    return np.array([g[0] for g in got]).T, {k: np.array([g[1][k] for g in got]).T for k in tri}


def seen(share, d):
    """`share` read off for directions d [..., 3]."""
    th = np.degrees(np.arctan2(np.hypot(d[..., 0], d[..., 2]), d[..., 1]))
    ph = np.degrees(np.arctan2(d[..., 2], np.abs(d[..., 0])))
    i, j = np.clip(th / (THETA[1] - THETA[0]), 0, len(THETA) - 1.001), np.clip((ph - PHI[0]) / (PHI[1] - PHI[0]), 0, len(PHI) - 1.001)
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


def lit(share, bare, tilt, swing, yd):
    """→ (% of the picture with no light, % with less than full), the holder alone."""
    d = picture(tilt, swing, yd)[0] - EYE
    r = seen(share, d) / np.maximum(seen(bare, d), 1e-9)
    return 100 * (r < 0.005).mean(), 100 * (r < 0.99).mean()


def depths(share, bare):
    """→ (nearest square Yd with full light all over, nearest with no black corner), [(tilt, swing, center Yd rolled back)], the holder alone."""
    near = [next(y for y in range(int(MID) - 300, t.FP_Y, 5) if lit(share, bare, 0, 0, y)[k] <= 0.01) for k in (1, 0)]
    return near, [(tilt, swing, t.FP_Y - STOP_SHORT - max(d[1] for d in F.pose(tilt, swing)[3].values())) for tilt, swing in ROLLED]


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
    on, dark = T >= 0.005 * np.maximum(T0, 1e-9), np.zeros(T.shape, bool)              # only what the holder lights can be shaded by anything else
    dark[on], who = shaded(pts[on], REST + film)
    who = {k: v * on.mean() for k, v in who.items()}
    return name, T, T0, fall, dark, who


REST = []


def _load(path, names):
    global REST
    REST = [(n, b, K.bounds(b)) for n, b in zip(names, K.load(path)) if n]


def fixed():
    """The camera's fixed parts by name, less the holder itself, the film's own parts and what the models draw as light."""
    path, rows = A.stored()
    return path, [None if tag in ("Optical Cone", "Image Cone") or own in ("film_def", "disc_def") or NOT_A_PART.search(name) or film_reach.LAID_BY.search(name) else name for tag, name, _, _, own in rows]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csk", type=float)
    ap.add_argument("--no-screws", action="store_true", help="as if the ring screws stood clear of the light")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    share, by = holder_map(a.csk, not a.no_screws)
    bare = 1 - by["Pinhole shim"]                                       # what the shim's own hole passes: the part no carrier can better
    rel = share / np.maximum(bare, 1e-9)
    diag = np.searchsorted(PHI, 45)
    edge = lambda g, x: THETA[np.argmax(g[:, diag] < x)] if (g[:, diag] < x).any() else THETA[-1]
    print(f"holder, along a diagonal through a ring screw: full light to {edge(rel, .99) - .5:.1f}°, half at {edge(rel, .5):.1f}°, none past {edge(rel, .005):.1f}°")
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
            if any(got > had + SLACK for got, had in zip((black, less, lost), LIT[name])):
                worse.append(name)
            print(f"{name:24s} {black:6.1f}%  {less:6.1f}%   {e[r >= .005].min():8.3f}   {lost:5.1f}%  " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in sorted(who.items(), key=lambda q: -q[1])[:5]))
        near, back = depths(share, bare)
        rolled = []
        for pose, (_, T, T0, _, dark, who) in zip(back, ex.map(_pose, [("", v, share, bare) for v in back])):
            r = np.where(dark, 0, T / np.maximum(T0, 1e-9))
            rolled.append((*pose, 100 * (r < 0.005).mean(), 100 * ((r >= 0.005) & (r < 0.99)).mean()))
        for yd in (t.FP_LIT_FULL_YD, t.FP_LIT_CORNER_YD):
            dark, who = next(ex.map(_pose, [("", (0, 0, yd), share, bare)]))[4:]
            if dark.any():
                worse.append(f"square at Yd {yd}, shaded by " + ", ".join(who))
    print(f"square: full light all over from Yd {near[0]}, no black corner from Yd {near[1]}")
    for tilt, swing, back, black, dim in rolled:
        print(f"tilt {tilt:g}°, swing {swing:g}°, rolled back to Yd {back:.0f}: {black:.1f}% no light, {dim:.1f}% dimmed")
    if not a.csk and not a.no_screws:
        if near[0] > t.FP_LIT_FULL_YD or near[1] > t.FP_LIT_CORNER_YD:
            worse.append("the depths in tbs_constants (FP_LIT_FULL_YD, FP_LIT_CORNER_YD)")
        now = {k: np.round(100 * np.where(m[1] > 0, 0, m[0])).clip(0, 100).astype(np.uint8) for k, m in maps.items()}
        if a.keep:
            np.savez_compressed(KEPT, rolled=np.array(rolled), corner=np.array([m[2].min() for m in maps.values()]), limit=np.array([THETA[np.nonzero(share[:, j] > .005)[0].max()] for j in range(len(PHI))]), phi=PHI, **now)
        else:
            old = np.load(KEPT)
            if any(k not in old or np.abs(old[k].astype(int) - now[k]).mean() > SLACK for k in now):
                worse.append("the stored maps are out of date: run with --keep, then generate_image_coverage.py")
    if worse:
        raise SystemExit("less of the picture lit than recorded: " + "; ".join(worse))
    print("no pose lights less of the picture than recorded")


if __name__ == "__main__":
    main()
