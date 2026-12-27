#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_reach.py — the film plane at its limits against everything in the container, on the solids themselves.

    python film_reach.py [--jobs 6] [--near 10]          # exit 1 when a moving part runs into something, or passes it closer than 1mm

The plane is set flat at both ends of its travel, at mid-rail and over the pipes by the corridor, then to full tilt and to every limit in the film plane
report's table (FP_RIGHT_FWD_SWING, FP_LEFT_FWD_SWING).
The rest of the container stands as when printing, the spray bar's pole and hose laid by. A skate against its own rail is left to check_film_plane_motion.py.
"""
import argparse
import math
import multiprocessing as mp
import os
import re
import tempfile

import numpy as np

import container_all  # noqa: F401 — first: it sets the path to the constants
import clash
import film_def as F
import kernel as K
import tbs_constants as t

MID = (t.FP_Y + t.FP_Y_MIN) / 2
T = t.MAX_TILT_DEG
POSES = [("flat, racked back", 0, 0, t.FP_Y), ("flat, as far forward as it goes", 0, 0, t.FP_FLAT_MIN), ("flat, over the corridor pipes", 0, 0, 1000), ("flat, mid-rail", 0, 0, MID)]
POSES += [(f"tilt {k * a}°, swing {way * b}°", k * a, way * b, MID) for way, table in ((-1, t.FP_RIGHT_FWD_SWING), (1, t.FP_LEFT_FWD_SWING))     # swing > 0: left side toward the pinhole
          for a, two in table.items() for k, b in zip((1, -1), two) if a or k > 0]
POSES.append((f"tilt {T}°, swing 0°", T, 0, MID))
# --way: the order the manual gives, tilt set first and then swung out to each limit
WAY = [(f"on the way: tilt {k * a}°", k * a, 0, MID) for k in (1, -1) for a in (x * 2.5 for x in range(1, int(T / 2.5) + 1)) if (k * a, 0) not in {p[1:3] for p in POSES}]
WAY += [(f"on the way: tilt {tilt}°, swing {math.copysign(b, swing):.0f}°", tilt, math.copysign(b, swing), MID) for _, tilt, swing, _ in POSES[4:] for b in range(2, abs(swing), 2)]
LAID_BY = re.compile(r"^(Arm tube|Telescoping pool pole|Pole T-handle|Hose cable tie|Feed hose|Spray-bar supply hose)")      # the spray bar's pole and hose are moved out of the plane's way
WAITING = [(r"^(X \(swing\) carriage|Hanger plate|Carriage plate)", r"^Container top side rail|^Combined corner plate", "decision 89")]
TIGHT = 1                                                     # mm: closer than this is a fault, as no build is that exact
CLOSE = [(r"^(Carriage plate|BR J1 screw)", r"^BR rail seat \(far\)", "decision 120")]
ROLLS = [(r"^Load roller", r"seat screw", "the roller runs over the flush head")]
REST = []


def _load(path, names):
    global REST
    REST = list(zip(names, K.load(path)))


def one(job):
    """→ (pose, [(moving, fixed, common mm, where)], [(gap mm, moving, fixed)], parts moved)."""
    (label, tilt, swing, yd), near = job
    P, J = F.build(tilt=tilt, swing=swing, yd=yd)
    mov = [(F.group(p.key), p.name, p.solid) for p in P if p.moves] + [(F.group(j.through[0]), f"{j.name}: {j.spec}", j.solid) for j in J if j.moves]
    box = lambda Q: np.array([[*K.bounds(q)[0], *K.bounds(q)[1]] for q in Q])
    M, R = box([m[2] for m in mov]), box([r[1] for r in REST])
    hits, gaps = [], []
    for i, (g, n, s) in enumerate(mov):
        sep = np.maximum(R[:, :3] - M[i, 3:], M[i, :3] - R[:, 3:]).max(1)
        for j in np.nonzero(sep < near)[0]:
            (own, name), body = REST[j]
            if own == "rail" and g == "sk":
                continue
            d = s.distance(body)
            if d > 0.02:
                gaps.append((round(d, 1), n, name))
                continue
            c = K.common(s, body)
            bite = min(h - q for q, h in zip(*c[1:])) if c else 0
            if bite > clash.BITE:
                hits.append((n, name, round(bite, 1), tuple(round((q + h) / 2) for q, h in zip(*c[1:]))))
            else:
                gaps.append((0.0, n, name))
    return label, hits, sorted(gaps), len(mov)


def fixed():
    """[((definition or "rail", name), solid)] of everything the plane does not carry."""
    P, J = F.build()
    rest = [(("rail", p.name), p.solid) for p in P if not p.moves and not p.key.startswith("wall")] + [(("rail", f"{j.name}: {j.spec}"), j.solid) for j in J if not j.moves]
    return rest + [((own, n), s) for own, n, s in clash.parts(False) if own != "film_def" and n and not clash.I._RUN_NOT_A_PART.search(n) and "arrow" not in n and not LAID_BY.search(n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--near", type=float, default=10)
    ap.add_argument("--way", action="store_true", help="also every step on the way to each limit (about 10 minutes)")
    a = ap.parse_args()
    poses = POSES + WAY * a.way
    rest = fixed()
    path = os.path.join(tempfile.gettempdir(), f"tbs-reach-{os.getpid()}")
    K.save([s for _, s in rest], path)
    bad = 0
    try:
        with mp.get_context("spawn").Pool(a.jobs, initializer=_load, initargs=(path, [n for n, _ in rest])) as pool:
            for label, hits, gaps, n in pool.imap(one, [(p, a.near) for p in poses]):
                why = {h: clash.I._pair_reason(WAITING, h[0], h[1]) for h in hits}
                new = [h for h in hits if not why[h]]
                bad += len(new)
                rub = {(m, f): (d, clash.I._pair_reason(CLOSE, m, f)) for d, m, f in reversed(gaps) if d < TIGHT and not clash.I._pair_reason(ROLLS, m, f)}
                bad += sum(not w for _, w in rub.values())
                print(f"{label}: {n} moving parts, {len(new)} into something, {len(hits) - len(new)} waiting" + ("" if hits or not gaps else f"; closest {gaps[0][0]}mm, {gaps[0][1]} to {gaps[0][2]}"))
                for h in new + [h for h in hits if why[h]]:
                    print(f"  {h[0]:.50s}  ×  {h[1]:.60s}  {h[2]}mm at {h[3]} — {why[h] or 'NEW'}")
                for (m, f), (d, w) in rub.items():
                    print(f"  {m:.50s}  passes  {f:.60s}  at {d}mm — {w or 'NEW'}")
                for g in gaps[:4]:
                    print(f"    {g[0]:5.1f}mm  {g[1]:.50s}  |  {g[2]:.60s}")
    finally:
        os.remove(path)
    print(f"{len(rest)} fixed parts, {len(poses)} poses")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
