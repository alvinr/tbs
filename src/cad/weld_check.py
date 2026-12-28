#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""weld_check.py — does every weld lie on both of the parts it joins, the container's own walls, floor and frame included?

    python weld_check.py [--only shelf_def] [--all] [--jobs 6]     # exit 1 on a bead that is neither whole nor in KNOWN; --all prints every weld

Each bead is taken alone and cut into short lengths (its ends, its middle and between). A length is whole when it touches two parts that are not welds or
fasteners. Beads that are only named on a sheet and not drawn as solids are not seen here.
"""
import argparse
import importlib
import multiprocessing as mp
import os
import re
import tempfile

import numpy as np

import clash
import hardware_check as H
import joint_check
import kernel as K

TOUCH, REACH = 0.1, 45                                       # mm: contact · how far off a missing part is looked for
AT = (0.03, 0.25, 0.5, 0.75, 0.97)                           # where along a bead it is tried
MADE = re.compile(r"stud|ring|plate|block|bar\b", re.I)            # named after a fastener, but a part a bead can lie on
STUD = re.compile(r"\b(weld|wall) stud M\d+$", re.I)          # studs welded to the container by discharge: their end has to lie on it
KNOWN = []                                                   # (weld, why it lies on one part only)
WAITING = [
    (r"^Chain-anchor plate weld", "decision 134: one bar on two flats"),
    (r"^Weld WW6$", "decision 135: a 4in arm on a 2in post"),
    (r"^Riser trunk \d CD weld stud", "decision 136: the trunk stands over a hollow"),
    (r"^Fillet weld, mount plate → axle beam", "drawing only: the bead is drawn on across the plate's bore; LT_BRG_PLATE_WELD_L leaves the bore out"),
    (r"^Weld WW11$", "drawing only: the last few millimeters run past the bend of the beam (1mm)"),
]


def _load(path):
    global S
    S = K.load(path)


def lengths(bead):
    """Short lengths of one bead, across its longest side."""
    lo, hi = (np.array(q) for q in K.bounds(bead))
    n = int(np.argmax(hi - lo))
    if K.round_bar(bead) or hi[n] - lo[n] < 12:              # a stud, or a bead too short to divide
        return [(tuple((lo + hi) / 2), bead)]
    out = []
    for f in AT if sorted(hi - lo)[1] < 20 else AT[1:-1]:    # the ends of a ring are its outer edge alone
        a, d = lo - 1, hi - lo + 2
        a[n], d[n] = lo[n] + f * (hi[n] - lo[n]) - 0.75, 1.5
        for q in K.pieces(K.common_body(bead, K.box(*a, *d))):
            b = K.bounds(q)
            out.append((tuple((np.array(b[0]) + b[1]) / 2), q))
    return out


def _bead(job):
    i, near = job
    out = []
    for k, bead in enumerate(K.pieces(S[i])):
        for mid, q in lengths(bead):
            lo, hi = (np.array(c) for c in K.bounds(q))
            gaps = []
            for j, a, b in near:
                if np.all(lo - REACH < b) and np.all(hi + REACH > a):
                    gaps.append((round(K.gap(q, S[j]), 2), j))
            gaps.sort()
            out.append((k, tuple(round(c) for c in mid), gaps[:4]))
    return i, out


def welds(name):
    D = importlib.import_module(name)
    P = (D.build(with_drum=True) if name == "panel_def" else D.build())[0]
    return {p.name for p in P if p.make == "weld"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    P = [p for p in clash.parts(False) if p[1] and not clash.I._RUN_NOT_A_PART.search(p[1])]
    with mp.get_context("spawn").Pool(a.jobs) as pool:
        names = set().union(*pool.map(welds, joint_check.DEFS, chunksize=1))
    weld = [i for i, p in enumerate(P) if p[1] in names or STUD.search(p[1])]
    if a.only:
        weld = [i for i in weld if P[i][0].startswith(tuple(a.only))]
    own = {i for i, p in enumerate(P) if p[1] in names}
    box = {i: K.bounds(p[2]) for i, p in enumerate(P)}
    base = [i for i, p in enumerate(P) if i not in own and ": " not in p[1] and "->" not in p[1]
            and (not clash.I._PART_HARDWARE.search(p[1]) or MADE.search(p[1]))]
    jobs = []
    for i in weld:
        lo, hi = (np.array(q) for q in box[i])
        jobs.append((i, [(j, *box[j]) for j in base if (P[i][1] in names or P[j][1].startswith("Container")) and np.all(lo - REACH < box[j][1]) and np.all(hi + REACH > box[j][0])]))
    path = os.path.join(tempfile.gettempdir(), f"tbs-weld-{os.getpid()}")
    K.save([p[2] for p in P], path)
    try:
        with mp.get_context("spawn").Pool(a.jobs, initializer=_load, initargs=(path,)) as pool:
            got = pool.map(_bead, sorted(jobs, key=lambda q: -len(q[1])), chunksize=2)
    finally:
        os.remove(path)
    beads, bad = 0, {}
    for i, rows in got:
        beads += len({k for k, _, _ in rows})
        for k, mid, gaps in rows:
            on = [j for g, j in gaps if g <= TOUCH]
            if len(on) < 1 + (P[i][1] in names):
                off = next(((g, P[j][1]) for g, j in gaps if g > TOUCH), (REACH, "nothing near"))
                bad.setdefault((P[i][0], P[i][1], P[on[0]][1] if on else "nothing", off[1]), []).append((off[0], mid, k, i))
    n = {"NEW": 0, "waiting": 0, "explained": 0}
    for (own_, w, on, off), hits in sorted(bad.items()):
        state, why = next(((s, q) for s, table in (("waiting", WAITING), ("explained", KNOWN)) for p, q in table if re.search(p, w)), ("NEW", None))
        n[state] += 1
        if a.all or state != "explained":
            g = [h[0] for h in hits]
            print(f"  {state:9s} {w}: on {on:.45s}, {min(g):g} to {max(g):g}mm off {off:.45s}; {len(hits)} places on {len({h[2:] for h in hits})} bead(s), first {hits[0][1]}  [{own_}]{' — ' + why if why else ''}")
    print(f"{len(weld)} welds and welded studs, {beads} beads: {n['NEW']} new, {n['waiting']} waiting for a decision, {n['explained']} explained")
    raise SystemExit(bool(n["NEW"]))


if __name__ == "__main__":
    main()
