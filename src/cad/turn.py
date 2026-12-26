#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""turn.py — the drum's full turn in its housing, on the defined parts, with no angle step.

Over a full turn every point of the drum passes every angle, so the closest two parts ever come is the distance
between their outlines in radius and height alone.  Each triangle of a part's surface fills a known range of radius and
height; the gap between those ranges is a distance the parts can never come under ("never under").  Triangles near the other part are halved
until that bound is within TIGHT of the closest corners.  Pairs within NEAR are then measured on the solids themselves,
with the drum turned to the angle where the two closest points line up.
A drum part wholly inside a solid ring would not show here; clash.py finds that at rest.

    python turn.py --out DIR [--jobs 4] [--control]     # --control: add a block 2mm into the shell and one 1mm off it, which must be reported
"""
import argparse
import csv
import math
import multiprocessing as mp
import os
import time

import numpy as np
from scipy.spatial import cKDTree

import container_all  # noqa: F401 — first: it sets the paths to the constants and the old scripts
import check_interference as I
import clash
import sweep

NEAR = 5.0                       # mm: pairs further apart than this in (r, z) are clear and not measured on the solids
SAG = 0.02                       # mm: mesh against true surface
TIGHT = 0.25                     # mm: cut finer until the bound and the closest corners agree to this
MOST = 400_000                   # triangles: stop here all the same, with the bound reached so far
MEANT = [(r"stub shaft|retaining ring|End-retainer plate", r"^SKF 6215", "the shaft in its bearing: they turn with its inner ring")]
MOV, FIX, SKIN = [], [], {}


def load(control=False):
    import drum_def as D
    import kernel as K
    made, js = D.build()
    rows = [(p.moves, p.name, p.solid) for p in made if not sweep.SEAL.search(p.name)] + [(j.moves, f"{j.name}: {j.spec}", j.solid) for j in js]
    MOV[:], FIX[:] = ([(n, s) for m, n, s in rows if m == side] for side in (True, False))
    if control:
        shell = next(k for k, q in enumerate(MOV) if q[0] == "Drum shell")
        T = triangles(shell, 1)
        r, top = np.linalg.norm(T[..., :2], axis=-1).max(), T[..., 2].max()
        FIX.extend([("Control block, 2mm into the drum shell", K.box(r - 2, -5, top - 600, 20, 10, 20)), ("Control block, 1mm off the drum shell", K.box(r + 1, -5, top - 900, 20, 10, 20))])


def triangles(i, side):
    if (side, i) not in SKIN:
        v, f = (MOV if side else FIX)[i][1].tessellate(SAG, 0.1)
        SKIN[side, i] = np.array([tuple(q) for q in v])[np.array(f)]
    return SKIN[side, i]


def bounds(s):
    """(least r, greatest r, z low, z high) of the part's bounding box."""
    b = s.bounding_box()
    x, y = max(abs(b.min.X), abs(b.max.X)), max(abs(b.min.Y), abs(b.max.Y))
    return math.hypot(max(0, b.min.X, -b.max.X), max(0, b.min.Y, -b.max.Y)), math.hypot(x, y), b.min.Z, b.max.Z


def frames(T):
    """The exact range in radius and height of each triangle: (r low, z low, r high, z high)."""
    p, q = T[..., :2], np.roll(T, -1, 1)[..., :2]
    e = q - p
    u = np.clip(-(p * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
    low = np.linalg.norm(p + u[..., None] * e, axis=-1).min(1)
    turn = p[..., 0] * q[..., 1] - p[..., 1] * q[..., 0]
    low[(turn > 0).all(1) | (turn < 0).all(1)] = 0                    # the axis runs through it
    return np.column_stack([low, T[..., 2].min(1), np.linalg.norm(p, axis=-1).max(1), T[..., 2].max(1)])


def nearest(a, b):
    """For each frame in a, the least distance to any frame in b."""
    out = np.empty(len(a))
    n = max(1, 4_000_000 // len(b))
    for k in range(0, len(a), n):
        q = a[k:k + n, None]
        out[k:k + n] = np.hypot(*(np.maximum(0, np.maximum(q[..., c] - b[None, :, c + 2], b[None, :, c] - q[..., c + 2])) for c in (0, 1))).min(1)
    return out


def halve(T):
    """Each triangle cut in two across its longest edge."""
    k, n = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).argmax(1), np.arange(len(T))
    a, b, c = T[n, k], T[n, (k + 1) % 3], T[n, (k + 2) % 3]
    m = (a + b) / 2
    return np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])


def meet(job):
    """→ (i, j, never closer than, exact mm on the solids or None, at °)."""
    from build123d import Location
    i, j = job
    A, B, rz = triangles(i, 1), triangles(j, 0), lambda T: np.column_stack([np.hypot(T[..., 0].ravel(), T[..., 1].ravel()), T[..., 2].ravel()])
    top, best = NEAR + 2 * SAG, None
    while True:
        fa, fb = frames(A), frames(B)
        for _ in range(2):                                             # leave out what lies further off than the closest corners found
            whole = lambda f: np.r_[f[:, :2].min(0), f[:, 2:].max(0)][None]
            ka, kb = nearest(fa, whole(fb)) <= top, nearest(fb, whole(fa)) <= top
            A, B, fa, fb = A[ka], B[kb], fa[ka], fb[kb]
            if not len(A) or not len(B):
                return i, j, NEAR, None, None
        ua, ia = np.unique(np.round(fa, 3), axis=0, return_inverse=True)
        ub, ib = np.unique(np.round(fb, 3), axis=0, return_inverse=True)
        da, db = nearest(ua, ub)[ia.ravel()], nearest(ub, ua)[ib.ravel()]
        low = da.min() - 2 * SAG - 0.002
        if low > NEAR:
            return i, j, low, None, None
        a, b = rz(A), rz(B)
        d, near = cKDTree(b).query(a)
        k = int(d.argmin())
        if best is None or d[k] < best[0]:
            best = d[k], A.reshape(-1, 3)[k], B.reshape(-1, 3)[near[k]]
        top = min(top, best[0])
        A, B = A[da <= top], B[db <= top]
        if best[0] - low <= TIGHT or len(A) + len(B) > MOST:
            break
        A, B = halve(A), halve(B)
    _, p, q = best
    at = math.degrees(math.atan2(q[1], q[0]) - math.atan2(p[1], p[0])) % 360
    return i, j, max(0.0, low), MOV[i][1].moved(Location((0, 0, 0), (0, 0, 1), at)).distance(FIX[j][1]), at


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--control", action="store_true")
    a = ap.parse_args()
    t = time.time()
    load(a.control)
    M, F = (np.array([bounds(s) for _, s in side]) for side in (MOV, FIX))
    gap = lambda lo, hi: np.maximum(0, np.maximum(M[:, None, lo] - F[None, :, hi], F[None, :, lo] - M[:, None, hi]))
    todo = [(int(i), int(j)) for i, j in np.argwhere(np.hypot(gap(0, 1), gap(2, 3)) <= NEAR)]
    print(f"{len(MOV)} turning × {len(FIX)} fixed; {len(todo):,} of {len(MOV) * len(FIX):,} pairs share radius and height ({time.time() - t:.0f}s)", flush=True)
    todo.sort(key=lambda q: q[1])
    with mp.get_context("spawn").Pool(a.jobs, initializer=load, initargs=(a.control,)) as pool:
        res = list(pool.imap_unordered(meet, todo, chunksize=8))
    got = sorted((r for r in res if r[3] is not None), key=lambda r: r[3])
    print(f"{len(got)} pairs may come within {NEAR:g}mm; the others never do ({time.time() - t:.0f}s)")
    rows, bad, seen = [], 0, {}
    for i, j, low, exact, at in got:
        m, f = MOV[i][0], FIX[j][0]
        low = min(low, exact)
        why = I._pair_reason(clash.WAITING + MEANT, m, f)
        verdict = "touch" if exact <= sweep.HIT else "clear" if low > 0 else "unresolved"
        bad += verdict == "unresolved" or verdict == "touch" and not why
        rows.append((round(exact, 3), round(low, 3), round(at, 2), verdict, m, f))
        if exact <= NEAR or verdict != "clear":
            seen.setdefault((round(exact, 2), m, f, "" if verdict == "clear" else f" — {verdict}: {why or 'NEW'}"), []).append((low, at))
    for (exact, m, f, say), at in seen.items():
        print(f"  {exact:6.2f}mm (never under {min(q[0] for q in at):.2f}) at {at[0][1]:6.1f}°  {m[:50]}  |  {f[:50]}{say}" + (f"  ×{len(at)}" if len(at) > 1 else ""))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "turn-control.csv" if a.control else "turn.csv"), "w", newline="") as f:
        csv.writer(f).writerows([("closest_mm", "never_under_mm", "at_deg", "verdict", "turning", "fixed"), *rows])
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
