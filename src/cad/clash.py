#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""clash.py — true solid-on-solid interference over the whole water model (PoC): boxes only shortlist, the B-rep
common volume decides.

    python clash.py --out DIR [--jobs 6]
"""
import argparse
import csv
import multiprocessing as mp
import os
import time

import numpy as np

import water_b3d as W

SKIP_TAGS = {"Context", "Scale", "Backing Solid"}     # shell, scale figure, and the duplicate copy of the backing
MIN_VOL = 1.0                                           # mm³
P = []


def _load():
    """The parts under test. Workers rebuild them (about 1 s): the CAD kernel deadlocks in a forked child."""
    global P
    P = [p for p in W.build()[1] if p["solid"] is not None and p["tag"] not in SKIP_TAGS]


def _vol(pair):
    i, j = pair
    try:
        r = P[i]["solid"].intersect(P[j]["solid"])
        if r is None:
            return i, j, 0.0, ""
        items = r if isinstance(r, (list, tuple)) else [r]
        return i, j, sum(s.volume for x in items for s in x.solids()), ""
    except Exception as e:
        return i, j, -1.0, f"{type(e).__name__}: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    _load()
    bb = [p["solid"].bounding_box() for p in P]
    mn, mx = np.array([tuple(b.min) for b in bb]), np.array([tuple(b.max) for b in bb])
    t = time.time()
    pairs = []
    for i in range(len(P)):
        hit = np.all((np.minimum(mx[i], mx[i + 1:]) - np.maximum(mn[i], mn[i + 1:])) > 0.05, axis=1)
        pairs += [(i, i + 1 + int(k)) for k in np.nonzero(hit)[0]]
    print(f"{len(P)} parts, {len(pairs)} box-overlapping pairs ({time.time() - t:.1f}s)", flush=True)
    t = time.time()
    with mp.get_context("spawn").Pool(a.jobs, initializer=_load) as pool:
        res = pool.map(_vol, pairs, chunksize=25)
    err = [r for r in res if r[2] < 0]
    hits = sorted((r for r in res if r[2] > MIN_VOL), key=lambda r: -r[2])
    print(f"{len(hits)} pairs share > {MIN_VOL} mm³, {len(res) - len(hits) - len(err)} are box-only false alarms, "
          f"{len(err)} kernel errors ({time.time() - t:.1f}s on {a.jobs} processes)")
    for e in err[:5]:
        print("  error:", P[e[0]]["name"], "|", P[e[1]]["name"], e[3])
    with open(os.path.join(a.out, "clash.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["common_mm3", "part_a", "component_a", "part_b", "component_b"])
        for i, j, v, _ in hits:
            w.writerow([round(v, 1), P[i]["name"], P[i]["comp"], P[j]["name"], P[j]["comp"]])


if __name__ == "__main__":
    main()
