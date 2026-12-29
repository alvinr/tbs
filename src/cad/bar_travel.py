# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""bar_travel.py — the spray bar's whole travel, rim to rim, with its arm, pole and hose, against everything that stands in its way.

At every stop the bar is tried at each lean of the arm. What counts as clear is every lean the operating manual asks for there (needed()); the leans
that also happen to be clear are printed, so a stop with no way through shows at once. The supply hose above the hand is slack and follows by hand:
it is left out. sweep.py runs this with the panel's swing.

    python bar_travel.py --out DIR [--jobs 6] [--control]     # --control: the slit at 30mm, which must be reported
"""
import argparse
import csv
import functools
import math
import multiprocessing as mp
import os
import re
import sys

import container_all  # noqa: F401 — first: it sets the path to the constants
import clash
import kernel as K
import spray_def as D
import tbs_constants as t

STEP, DRIFT = 24, 10.9                  # mm: between stops, twice that in mid-tray; to each side, the left rim stops the bar at 11 and the right one at 12
LEANS = (-t.SPRAY_LEAN_BACK, -35, -30, -20, -10, 0, 8, t.SPRAY_LEAN_FWD)
USED = ((640, 0, 15), (900, -20, 0), (1200, -30, 0), (2050, -40, 0), (t.SPRAY_BAR_YD_FAR - 31, -40, -20), (t.SPRAY_BAR_YD_FAR, -40, -30))   # up to this Yd, the leans used
ARM = ("arm", "feed-hose", "feed-stripe")
HOSE, SAG = "Feed hose 1/2in, from BV-06", 0.8
AWAY = re.compile(r"coiled|^Water in|arrow|ghost|^Chemistry Bath", re.I)
MEANT = [(r"wheel", r"^(Tray panel|Gutter wheel bridge)", "the wheels roll on the tray")]


def needed(y):
    """The leans the operator uses with the bar at y: operating manual, the wash passes."""
    a, b = next((a, b) for up_to, a, b in USED if y <= up_to)
    return [q for q in LEANS if a <= q <= b]


def stops():
    a, b = t.SPRAY_BAR_YD_NEAR, t.SPRAY_BAR_YD_FAR
    return sorted({*range(a, 700, STEP), *range(700, 2000, 2 * STEP), *range(2000, b, STEP), b - 30, b - 15, b})


def hose(lean):
    """The feed hose in short straight lengths, which measure much faster than the bent one: SAG thicker, as much as a length can cut the bend's corner."""
    pts = [p for p, _ in D.feed_line(lean)]
    return [(HOSE, s, K.bounds(s)) for a, b in zip(pts, pts[1:])
            for s in [K.rod(a, [(q - p) / math.dist(a, b) for p, q in zip(a, b)], t.SPRAY_FEED_HOSE_OD / 2 + SAG, math.dist(a, b))]]


@functools.cache
def scene(control=False):
    """(the bar without its arm, {lean: arm and hose}, what it passes, the same beside the arm); each part is (name, solid, bounds)."""
    row = lambda n, s: (n, s, K.bounds(s))                             # noqa: E731
    still = [row(p.name, p.solid) for p in D.bar() if not p.key.startswith((*ARM, "water"))]
    arms = {q: [row(p.name, p.solid) for p in D.arm(q) if p.key.startswith(ARM)] + hose(q) for q in LEANS}
    room = [row(n, s) for who, n, s in clash.parts(False) if who != "spray_def" and n and not AWAY.search(n)]
    room = [q for q in room if q[2][0][2] < 2000]
    if control:
        w = (t.SPRAY_BAR_SLIT_W - 30) / 2
        for x in (D.CX - 15 - w, D.CX + 15):
            room.append(row("CONTROL: slit 30mm wide", K.box(x, 92, t.WALKWAY_H - t.WALKWAY_GRATE_T, w, 420, t.WALKWAY_GRATE_T)))
    return still, arms, room, beside(room)


def beside(room, x0=D.CX - 120, x1=D.CX + 120):
    """The room as the arm meets it: long parts cut off outside x0 to x1, which makes the decks and walls quick to measure."""
    out, far = [], 9000
    for n, s, (lo, hi) in room:
        if lo[0] > x1 or hi[0] < x0:
            continue
        if hi[0] - lo[0] > 400:
            s = K.cut(s, K.box(x0 - far, -far, -far, far, 2 * far, 2 * far), K.box(x1, -far, -far, far, 2 * far, 2 * far))
        out.append((n, s, K.bounds(s)))
    return out


def touching(movers, room, d, near=3.0):
    """[(gap, moving part, fixed part)] of every pair closer than `near` (mm) with the movers shifted by d."""
    out = []
    for n, s, (lo, hi) in movers:
        lo, hi, here = [a + b for a, b in zip(lo, d)], [a + b for a, b in zip(hi, d)], None
        for m, q, (a, b) in room:
            if any(lo[i] > b[i] + near or a[i] > hi[i] + near for i in range(3)):
                continue
            here = here or K.shift(s, d)
            g = K.gap(here, q)
            if g < near:
                out.append((round(g, 2), n, m))
    return out


def stop(job):
    y, control = job
    still, arms, room, close = scene(control)
    meant = lambda a, b: any(re.search(p, a, re.I) and re.search(q, b, re.I) for p, q, _ in MEANT)       # noqa: E731
    d = lambda dx: (dx, y - D.GY, t.tray_floor_z(0, y + 100) - D.FLOOR)                                    # noqa: E731
    sides = (-DRIFT, DRIFT)
    rows = [(y, None, dx, *r) for dx in sides for r in touching(still, room, d(dx), 2.0) if not meant(*r[1:])] if y in stops()[::6] + stops()[-3:] else []
    for q in LEANS:
        for dx in sides:
            rows += [(y, q, dx, *r) for r in touching(arms[q], close, d(dx))]
    return y, rows


def run(out, jobs=6, control=False):
    """→ how many needed poses touch something."""
    with mp.get_context("spawn").Pool(jobs) as pool:
        got = pool.map(stop, [(y, control) for y in stops()], chunksize=4)
    bad, near = {}, {}
    for y, rows in got:
        for _, q, dx, g, n, m in rows:
            if q is None or q in needed(y):
                key = (n, m)
                near[key] = min(near.get(key, (99,)), (g, y, q, dx))
                if g <= 0.02:
                    bad.setdefault(key, []).append((y, q, dx))
    print(f"\nthe spray bar's travel: {len(got)} stops from Yd {got[0][0]} to {got[-1][0]}, {len(LEANS)} leans, {DRIFT}mm to each side; "
          f"{len(bad)} pairs touch at a lean the operator needs")
    for (n, m), at in sorted(bad.items()):
        print(f"  TOUCH  {n[:46]}  |  {m[:50]}  at Yd {min(at)[0]} to {max(at)[0]}, leans {sorted({str(q) for _, q, _ in at})}")
    for (n, m), (g, y, q, dx) in sorted(((k, v) for k, v in near.items() if k not in bad), key=lambda r: r[1][0])[:12]:
        print(f"  {g:6.2f}mm  {n[:46]}  |  {m[:50]}  at Yd {y}, lean {q}, {dx}mm to the side")
    last = None
    for y, rows in got:
        free = [q for q in LEANS if not any(r[1] == q and r[3] <= 0.02 for r in rows)]
        if free != last:
            print(f"  from Yd {y}: clear at leans {free}")
        last = free
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "bar-travel-control.csv" if control else "bar-travel.csv"), "w", newline="") as f:
        csv.writer(f).writerows([("yd", "lean_deg", "side_mm", "gap_mm", "moving", "fixed"), *(r for _, rows in got for r in rows)])
    return len(bad)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--control", action="store_true")
    a = ap.parse_args()
    sys.exit(bool(run(a.out, a.jobs, a.control)))
