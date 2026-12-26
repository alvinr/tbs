#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""sweep.py — swept clearance of the hinged panel's swing and the drum's turn, on the defined parts.

Conservative advancement: at angle a the two solids are d apart; no point of the mover travels more than r·Δa, so the
pair cannot meet before a + d/r.  Stepping by that bound leaves no angle unchecked, unlike
sampling fixed steps.  Which parts move, stay or are out for transport is check_swing_sweep.py's own list.

    python sweep.py --out DIR [--jobs 6] [--drum] [--control]     # --control: add a post in the path, which must be reported
"""
import argparse
import csv
import math
import multiprocessing as mp
import os
import re
import time

import numpy as np

import container_all  # noqa: F401 — first: it sets the paths to the constants and the old scripts
import check_interference as I
import clash

WINDOW = 25.0             # mm: pairs that never come this close are only proven clear, not measured
HIT = 0.02                # mm: at or below this the solids touch
SEAL = re.compile(r"EPDM|brush|bristle|wiper|seal|gasket", re.I)
MAX_N = 800
# out, folded or put away before the panel swings (operating manual §5.5)
AWAY = re.compile(r"arrow|ghost|muslin|magnet|cooler cord|push-in coupling|flex duct|evap cooler|Fan B flex connector|^Shelf board|removable section|, (door-end )?lift-out|^Water in", re.I)
LOOSE = ("ap-strip", "ap-b2", "al-body", "al-bail", "ty-")         # the lift-out apron strips with their latches; the stays go on when the panel stands swung
THROUGH = re.compile(r"^Cam (of the|latch) ")                        # the released cams leave by their slots in the fixed box
MEANT = [(r"^Moving hub tube|^Thrust bearing", r"^Fixed pivot post|^Thrust collar", "the pivot's own bearing"),
         (r"EPDM", r"^Apron base|^Door frame header plate", "a seal leaving what it presses on")]
RIDES = re.compile(r"^(Drum side light seal|Housing surround seal)")      # still drawn by the old scripts, on the leaf
JOB = {}


def load(control=False, drum=False):
    """JOB[case] = (movers, fixed, axis point, start°, end°); parts are (component, name, solid) in the container's frame."""
    import check_swing_sweep as C
    import container_def
    import drum_def as D
    import kernel as K
    import panel_def as P
    import tbs_constants as t
    boxed = lambda q: K.box(*q[:3], *(b - a for a, b in zip(q[:3], q[3:])))
    made, js = P.build(with_drum=True)
    out = {p.key for p in made if p.key.startswith(LOOSE)}
    keeper = {j.through[0]: j.moves for j in js if j.through[0].startswith("al-keep")}      # a strip latch's keeper stays on what it is screwed to
    loose = lambda j: out & {*j.through, j.into}
    leaf = [("leaf", p.name, p.solid) for p in made if keeper.get(p.key, p.moves) and p.key not in out]
    leaf += [("leaf", f"{j.name}: {j.spec}", j.solid) for j in js if j.moves and not loose(j)]
    own = [("door end", p.name, p.solid) for p in made if not keeper.get(p.key, p.moves) and p.key not in out and not p.key.startswith("ctx-")]
    own += [("door end", f"{j.name}: {j.spec}", j.solid) for j in js if not j.moves and not loose(j)]
    room = [("container", p.name, p.solid) for p in container_def.build("folded")[0]]
    for who, n, s in clash.parts(False):                     # the rest of the container, as it stands for transport
        if who in ("container_def", "panel_def", "drum_def") or not n or I._RUN_NOT_A_PART.search(n) or AWAY.search(n):
            continue
        if who == "vent_fan_b_def" or RIDES.search(n):
            leaf.append(("leaf", n, s))
            continue
        lo, hi = K.bounds(s)
        if any(hi[k] < C._REGION[2 * k] or lo[k] > C._REGION[2 * k + 1] for k in range(3)):
            continue
        if re.search("[Ll]ip( screw|\\b)", n) and hi[0] < t.RAIL_X_L + t.FP_RAIL_FLANGE and hi[1] < t.LEFT_CUT_YD + 1:      # the lips of the lifted-out rail lengths
            continue
        room.append((who or "old scripts", n, s))
    room += [("stowed", n, boxed(b)) for n, b in C.stowed().items()]
    if control:
        room.append(("CONTROL", "Control post 20 x 20mm", K.box(1190, 690, 800, 20, 20, 400)))
    pivot = (t.PIVOT_X, t.PIVOT_YD)
    JOB["leaf against the container and what is in it"] = (leaf, room, pivot, C.LT_START_DEG, float(t.SWING_LOCK_DEG))
    JOB["leaf against the door end's fixed parts"] = (
        [m for m in leaf if not THROUGH.search(m[1])], [q for q in own if not C.LT_DESIGNED_CONTACT.search(q[1])], pivot, C.LT_START_DEG, float(t.SWING_LOCK_DEG))
    shut = [("doors", p.name, p.solid) for p in container_def.build("closed")[0] if p.name.startswith("Cargo door")]
    JOB["leaf standing swung, cargo doors shut"] = (leaf, shut, pivot, float(t.SWING_LOCK_DEG), float(t.SWING_LOCK_DEG))
    if not drum:
        return
    made, js = D.build()
    side = lambda m: [("drum", p.name, p.solid) for p in made if p.moves == m and not SEAL.search(p.name)] + [("drum", f"{j.name}: {j.spec}", j.solid) for j in js if j.moves == m]
    JOB["drum in its housing"] = (side(True), side(False), (0.0, 0.0), 0.0, 360.0)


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
    ap.add_argument("--drum", action="store_true", help="the drum's full turn in its housing too (slow)")
    a = ap.parse_args()
    t = time.time()
    load(a.control, a.drum)
    todo, total = [], {}
    for case in JOB:
        s, total[case] = shortlist(case)
        todo += s
    print(f"loaded + shortlisted {len(todo)} pairs in {time.time() - t:.1f}s", flush=True)
    t = time.time()
    with mp.get_context("spawn").Pool(a.jobs, initializer=load, initargs=(a.control, a.drum)) as pool:
        res = list(pool.imap_unordered(advance, todo, chunksize=4))
    print(f"{sum(r[5] for r in res):,} exact distances in {time.time() - t:.1f}s")
    rows, bad = [], 0
    for case, (mov, fix, _, a0, a1) in JOB.items():
        got = sorted((r for r in res if r[0] == case), key=lambda r: r[3])
        hits = [r for r in got if r[6] == "touch"]
        why = lambda r: I._pair_reason(clash.WAITING + MEANT, mov[r[1]][1], fix[r[2]][1])
        new = [r for r in hits if not why(r)]
        open_ = [r for r in got if r[6] == "unresolved"]
        print(f"\n{case}: {len(mov)} moving × {len(fix)} fixed, {a0:g}° to {a1:g}°; {total[case]:,} pairs, "
              f"{len(got)} within reach, {len(hits)} touch, {len(open_)} unresolved")
        bad += len(new) + len(open_)
        for r in new + [r for r in hits if r not in new] + [r for r in got if r not in hits][:8]:
            print(f"  {r[3]:7.2f}mm at {r[4]:6.2f}°  {mov[r[1]][1][:52]}  |  {fix[r[2]][1][:52]}" + ("" if r not in hits else f" — {why(r) or 'NEW'}"))
        rows += [(case, round(r[3], 3), round(r[4], 2), r[6], mov[r[1]][1], fix[r[2]][0], fix[r[2]][1]) for r in got]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "sweep-control.csv" if a.control else "sweep.csv"), "w", newline="") as f:
        csv.writer(f).writerows([("case", "clearance_mm", "at_deg", "verdict", "moving", "fixed_component", "fixed"), *rows])
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
