#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""sweep.py — swept clearance of the light trap's moving assemblies on exact solids (PoC).

Conservative advancement: at angle a the two solids are d apart; no point of the mover travels more than r·Δa, so the
pair cannot meet before a + d/r.  Stepping by that bound leaves no angle unchecked, unlike
sampling fixed steps.  Which parts move, stay or are out for transport is check_swing_sweep.py's own list.

    python sweep.py --out DIR [--jobs 6] [--control]     # --control: add a post in the path, which must be reported
"""
import argparse
import csv
import math
import multiprocessing as mp
import os
import re
import time

import numpy as np

WINDOW = 25.0             # mm: pairs that never come this close are only proven clear, not measured
HIT = 0.02                # mm: at or below this the solids touch
SEAL = re.compile(r"EPDM|brush|bristle|wiper|seal|gasket", re.I)
MAX_N = 800
JOB = {}


def load(control=False):
    """JOB[case] = (movers, fixed, axis point, start°, end°); parts are (component, name, solid) in the model frame."""
    import assembly as A
    import backend as B
    import lighttrap_b3d as L
    _, nodes, parts = L.build()
    import check_swing_sweep as C
    import tbs_constants as t
    from build123d import Box, Compound, Pos, Sphere
    first = len(B.COMPONENTS)
    import generate_sketchup_model as ov
    ruby = ov.generate_ruby()

    lt = [(p["comp"], p["name"], p["solid"], p["node"]) for p in parts]
    swing_nodes = {k for k, n in enumerate(nodes) if n["defn"] == "Panel Swing" or
                   (n["parent"] is not None and nodes[n["parent"]]["defn"] == "Panel Swing" and "_hidden_formula" not in n["dc"])}
    mov = [(c, n, s) for c, n, s, k in lt if k in swing_nodes and not C.SWING_NOT_MOVING.search(n) and not C.SWING_ERASED.search(n)]
    fixed = []
    for comp, _tag, ids in B.COMPONENTS[first:]:
        if comp not in C.OBSTACLE_COMPONENTS:
            continue
        for i in ids:
            n, s = B.PARTS[i]["name"], B.PARTS[i]["solid"]
            if s is None:                                    # a bend tighter than its own radius: a sphere that encloses it
                g = B.PARTS[i]["args"]
                s = Pos(*g["A"]) * Sphere(g["r"] + 1.5 * g["Rc"])
            if C.TRANSPORT_AWAY.search(n) and not C.TRANSPORT_STAYS.search(n):
                continue
            if n.startswith("Walkway Near"):                 # its door-end section is lifted out for transport
                s = s.intersect(Pos(t.WALKWAY_NEAR_LIFTOUT_X_R + 5000, 0, 0) * Box(10000, 10000, 10000))
                cut = s.solids() if s else []
                if not cut:
                    continue
                s = Compound(cut)
            fixed.append((comp, n, s))
    import rb_geometry
    raw = {(c, n) for c, n in A.read(ruby)[1] if c in C.OBSTACLE_COMPONENTS}    # drawn in raw Ruby: tested as their boxes
    text = B.MARK.sub("", ruby)
    boxes = [(g["p"], g["n"], g["mn"], g["mx"]) for g in rb_geometry.read(text)["g"] if (g["p"], g["n"]) in raw]
    for c, n in sorted(raw - {b[:2] for b in boxes}):         # round plates that rb_geometry does not read: circle ± depth
        for block in text.split("grp = ents.add_group")[1:]:
            if f'grp.name = "{n}"' not in block:
                continue
            circ = re.findall(r"add_circle\(\[([-\d.]+)\.mm, ?([-\d.]+)\.mm, ?([-\d.]+)\.mm\], \[0, ?1, ?0\], ([\d.]+)\.mm", block)
            push = re.findall(r"pushpull\((-?[\d.]+)\.mm\)", block)
            if circ and push:
                x, y, z, r = max((tuple(map(float, q)) for q in circ), key=lambda q: q[3])
                h = max(abs(float(q)) for q in push)
                boxes.append((c, n, (x - r, y - h, z - r), (x + r, y + h, z + r)))
    left = raw - {b[:2] for b in boxes}
    if left:
        raise RuntimeError(f"obstacles left out: {sorted(left)}")
    for c, n, lo, hi in boxes:
        fixed.append((c, n + " (as a box)", Pos(*[(a + b) / 2 for a, b in zip(lo, hi)]) * Box(*[max(b - a, 0.01) for a, b in zip(lo, hi)])))
    for n, b in C.stowed().items():
        fixed.append(("Transport stowage", n, Pos(*[(b[i] + b[i + 3]) / 2 for i in range(3)]) * Box(*[b[i + 3] - b[i] for i in range(3)])))
    if control:
        fixed.append(("CONTROL", "Control post Ø20", Pos(1200, 700, 1000) * Box(20, 20, 400)))
    own = [(c, n, s) for c, n, s, _ in lt if c in C.LT_FIXED_COMPONENTS and not C.LT_DESIGNED_CONTACT.search(n)]
    pivot = (t.PIVOT_X, t.PIVOT_YD)
    JOB["panel swing vs room"] = (mov, fixed, pivot, 0.0, float(t.SWING_LOCK_DEG))
    JOB["panel swing vs light trap's fixed parts"] = (
        [m for m in mov if not C.LT_SWING_THROUGH.search(m[1])], own, pivot, C.LT_START_DEG, float(t.SWING_LOCK_DEG))
    frame = next(k for k, n in enumerate(nodes) if n["name"].startswith("Drum Revolve"))
    rotor = next(k for k, n in enumerate(nodes) if n["name"].startswith("Drum Rotor"))
    at = Pos(ov.DRUM_CX, ov.DRUM_CY, 0) if hasattr(ov, "DRUM_CX") else A.location(nodes[rotor]["T"])
    c = tuple(at.position)[:2]
    JOB["drum revolve vs housing + frame"] = (
        [(a, n, s.moved(at)) for a, n, s, k in lt if k == rotor and not SEAL.search(n)],
        [(a, n, s) for a, n, s, k in lt if k == frame and not SEAL.search(n)], c, 0.0, 360.0)


def shortlist(case):
    mov, fix, (px, py), a0, a1 = JOB[case]
    box = lambda S: np.array([[*b.min, *b.max] for b in (s.bounding_box() for _, _, s in S)])
    M, F = box(mov), box(fix)
    corners = np.stack([M[:, [i, j]] for i in (0, 3) for j in (1, 4)], 1) - (px, py)
    rmax = np.hypot(corners[..., 0], corners[..., 1]).max(1)
    step, close = 1.0, np.zeros((len(M), len(F)), bool)
    zgap = np.maximum(M[:, None, 2] - F[None, :, 5], F[None, :, 2] - M[:, None, 5])
    pad = WINDOW + rmax * math.radians(step / 2)             # covers the travel between two box tests
    for a in np.arange(a0, a1 + step, step):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        X = corners[..., 0] * c - corners[..., 1] * s + px
        Y = corners[..., 0] * s + corners[..., 1] * c + py
        gx = np.maximum(X.min(1)[:, None] - F[None, :, 3], F[None, :, 0] - X.max(1)[:, None])
        gy = np.maximum(Y.min(1)[:, None] - F[None, :, 4], F[None, :, 1] - Y.max(1)[:, None])
        close |= np.maximum(np.maximum(gx, gy), zgap) < pad[:, None]
    # a mover point beyond the fixed part's own reach can never meet it, so the speed that matters is capped there
    fr = np.hypot(np.maximum(abs(F[:, 0] - px), abs(F[:, 3] - px)), np.maximum(abs(F[:, 1] - py), abs(F[:, 4] - py))) + WINDOW
    return [(case, int(i), int(j), float(min(rmax[i], fr[j]))) for i, j in np.argwhere(close)], len(M) * len(F)


def ring(s, px, py):
    """(r min, r max, z min, z max) about the pivot: the space the part sweeps in a full turn."""
    from build123d import Edge
    b = s.bounding_box()
    v = np.array([tuple(q) for q in s.tessellate(0.05, 0.1)[0]])
    return (s.distance(Edge.make_line((px, py, b.min.Z - 1), (px, py, b.max.Z + 1))),
            np.hypot(v[:, 0] - px, v[:, 1] - py).max() + 0.05, b.min.Z, b.max.Z)


def apart(m, f, px, py):
    """Least distance two parts can have at any angle, from their radius and height ranges alone."""
    a, b = ring(m, px, py), ring(f, px, py)
    return math.hypot(max(0, a[0] - b[1], b[0] - a[1]), max(0, a[2] - b[3], b[2] - a[3]))


def advance(job):
    """→ (case, i, j, closest mm, at °, distances computed, verdict)."""
    from build123d import Location
    case, i, j, r = job
    mov, fix, (px, py), start, end = JOB[case]
    m, f = mov[i][2], fix[j][2]
    n = 0

    def gap(a):
        nonlocal n
        n += 1
        return m.moved(Location((px, py, 0)) * Location((0, 0, 0), (0, 0, 1), a) * Location((-px, -py, 0))).distance(f)
    if end - start >= 360 and (lb := apart(m, f, px, py)) > HIT:      # no angle can close it: 15° samples only size the gap
        d, a = min((gap(a), a) for a in np.arange(start, end, 15.0))
        return case, i, j, d, a, n, f"clear, never under {lb:.2f}mm"
    a, best, at, step = start, 1e9, start, 0.0
    while True:
        d = gap(a)
        da = math.degrees(max(0.8 * d, d - WINDOW) / r)       # stays at least min(0.2 d, WINDOW) clear in between
        if d < best:
            best, at, step = d, a, da
        if d <= HIT:
            return case, i, j, 0.0, a, n, "touch"
        if a >= end:
            break
        if n >= MAX_N:
            return case, i, j, best, at, n, "unresolved"
        a = min(end, a + da)
    lo, hi = max(start, at - step), min(end, at + step)
    for _ in range(10 if best < WINDOW else 0):               # clear is proven; sharpen the closest approach
        u, v = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        du, dv = gap(u), gap(v)
        lo, hi = (lo, v) if du <= dv else (u, hi)
        for x, d in ((u, du), (v, dv)):
            if d < best:
                best, at = d, x
    return case, i, j, best, at, n, "touch" if best <= HIT else "clear"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--control", action="store_true")
    a = ap.parse_args()
    t = time.time()
    load(a.control)
    todo, total = [], {}
    for case in JOB:
        s, total[case] = shortlist(case)
        todo += s
    print(f"loaded + shortlisted {len(todo)} pairs in {time.time() - t:.1f}s", flush=True)
    t = time.time()
    with mp.get_context("spawn").Pool(a.jobs, initializer=load, initargs=(a.control,)) as pool:
        res = list(pool.imap_unordered(advance, todo, chunksize=4))
    print(f"{sum(r[5] for r in res):,} exact distances in {time.time() - t:.1f}s")
    rows = []
    for case, (mov, fix, _, a0, a1) in JOB.items():
        got = sorted((r for r in res if r[0] == case), key=lambda r: r[3])
        hits = [r for r in got if r[6] == "touch"]
        open_ = [r for r in got if r[6] == "unresolved"]
        print(f"\n{case}: {len(mov)} moving × {len(fix)} fixed, {a0:g}° to {a1:g}°; {total[case]:,} pairs, "
              f"{len(got)} within reach, {len(hits)} touch, {len(open_)} unresolved")
        for r in got[:10]:
            print(f"  {r[3]:7.2f}mm at {r[4]:6.2f}°  {mov[r[1]][1][:52]}  |  {fix[r[2]][1][:52]}")
        rows += [(case, round(r[3], 3), round(r[4], 2), r[6], mov[r[1]][1], fix[r[2]][0], fix[r[2]][1]) for r in got]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "sweep-control.csv" if a.control else "sweep.csv"), "w", newline="") as f:
        csv.writer(f).writerows([("case", "clearance_mm", "at_deg", "verdict", "moving", "fixed_component", "fixed"), *rows])


if __name__ == "__main__":
    main()
