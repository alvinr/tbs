#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""fit_check.py — every round part inside a round hole: has a pair that turns or slides room to, and is every pair without a gap meant to be tight?

    python fit_check.py [--all]            # exit 1 on a fit that is neither explained nor waiting

clash.py can't see this: a shaft drawn at its hole's own size touches it and shares no space. Every cylinder face of every part is paired with
the holes on its own axis. MOVING lists the pairs that turn or slide, with the least and most gap each may have at the radius. Any other pair
drawn without a gap has to be in TIGHT, with the reason it does not move. FLAT holds the flat slides, from the constants.
"""
import argparse
import collections
import multiprocessing as mp
import os
import re
import tempfile

import numpy as np

import container_all  # noqa: F401 — first: it sets the path to the constants
import clash
import contact_rules as I
import kernel as K
import tbs_constants as t

NONE = 0.02                                                   # mm at the radius: less than this is drawn as no gap
MOVING = [                                                    # (inner, outer, least, most, what moves)
    (r"^Fixed pivot post", r"^Moving hub tube", 0.5, 9, "the hub swings on the post"),
    (r"^Fixed pivot post", r"^iglide bushing", 0.036, 0.15, "journal: igus E10 bore on an h9 shaft"),
    (r"^Fixed pivot post", r"^Thrust bearing", 0, 0.15, "the 51118's shaft washer, centered by the post"),
    (r"^(Load|Keeper) axle", r"^(Load|Keeper) roller", 0.1, 0.4, "acetal roller turns on its axle"),
    (r"^Axle clevis pin", r"^Acetal wheel", 0.2, 0.4, "acetal wheel turns on its pin"),
    (r"^Lift-out dowel", r"rail", 0.05, 0.3, "the rail piece lifts off its dowels"),
    (r"tilt bolt", r"^(Clevis U|Rod end spacer)", 0.05, 0.3, "the bolt is the tilt axis"),
    (r"^Piano hinge pin", r"^Piano hinge", 0.05, 0.3, "the hinge leaves turn on the pin"),
    (r"^Piano hinge, (wall|shelf) leaf", r"^Piano hinge, (wall|shelf) leaf", 0.1, 1, "the knuckles turn past each other"),
    (r"^Cam latch", r"^Latch bridge tab", 0.1, 0.5, "the latch turns in its tab"),
    (r"^TR brake (pad|(pressure|thrust) disc)", r"^TR brake spring cup", 0.05, 0.3, "the brake stack slides in its cup"),
]
TIGHT = [                                                     # (inner, outer, why it does not move)
    (r"tilt bolt", r"^Rod end ball", "a bought pair: ball bored 0.5000 +0.0015/-0.0005in for a 1/2in bolt"),
    (r"^(Upper|Lower) stub shaft", r"^SKF", "h6 seat, light press"),
    (r"^SKF", r"^(Upper bearing ring|Lower bearing collar)", "bearing seat"),
    (r"^Guide pin", r"^Guide (bracket|roller)", "the pin is held in the bracket, and the bearing's inner ring on the pin; the ball bearing turns"),
    (r"^iglide bushing", r"^Moving hub tube", "pressed in, Ø95 H7"),
    (r"^Fixed pivot post", r"^(Pivot floor mount plate|Thrust collar|Fillet weld)", "welded to the post"),
    (r"^Lower stub shaft", r"^Bottom cap", "bolted together"),
    (r"^Lift-out dowel", r"^Saddle seat", "pressed in"),
    (r"^(Load|Keeper) axle", r"^(Axle spacer sleeve|Circlip)", "clamped on the axle"),
    (r"stub shaft|^Internal retaining ring", r"retaining ring|^Upper bearing ring", "the ring sits in its groove"),
    (r"^Arm tube", r"^Clamp collar", "the collar clamps the tube"),
    (r"^Arm spring pin", r"^Arm (tube|adapter)", "a spring pin: sprung in its hole"),
    (r"^Telescoping pool pole", r"^Pool pole's own grip", "one bought pole"),
    (r"^Side manifold", r"end clamp", "the clamp on its tube"),
    (r"^Moving hub tube", r"^Hinge bracket", "welded"),
    (r"[Ff]illet weld|^Rivet ring", r"^Rivet ring|^Housing arc|^(Header|Sill) band|[Ff]illet weld", "welded or riveted together"),
    (r"", r"[Ff]illet weld", "welded"),
    (r"foam seal|EPDM|^Neoprene|boot \(neoprene\)", r"", "rubber or foam, pressed on"),
    (r"", r"foam seal|EPDM|^Neoprene|boot \(neoprene\)", "rubber or foam, pressed on"),
    (r"^Pressure gauge 0-60 PSI", r"^Pressure gauge tee", "a taper pipe thread, sealed with tape"),
    (r"^Water in|^Half-circle jet|barbed tee|^Feed hose", r"^Side manifold|^Feed hose", "a pipe, its barb, its stripe or the water in it"),
    (r"stud M\d|^Hood rod|^Louver(?! box screw)|spindle|^Rod end|^Ball stud|^Encased ceramic magnet", r"nut|washer|^Louver box frame|hold-down arm|^Two-arm knob", "a thread, or a nut's or washer's own part"),
    (r"^Press-fit nut", r"^Film frame angle", "pressed in"),
    (r"bushing \(2in MNPT|^IBC-\d dip tube", r"top cap \(Cary|cap draw bushing", "a pipe thread in its port"),
    (r"hose barb$", r" (port|reducer|valve)$", "a pipe thread in its port"),
    (r" (port|reducer|valve)$", r"hose barb$", "a pipe thread in its port"),
    (r"^Sub-plate screw", r"^Container floor cross-member", "a self-drilling screw in the thread it cuts"),
    (r"^Tie bolt", r"^Fixed left box", "threaded into its rivet nut"),
]
WAITING = [
    (r"^Fixed pivot post", r"^(Moving hub tube|iglide bushing|Thrust bearing)", "decision 119"),
    (r"^(Bracket|Louver box) screw", r"^(Wall bracket|Louver box frame)", "question 153"),
]
PAD_TOL = 0.0125 * 25.4                                       # UHMW strip 4196A14 is 0.125 ±0.0125in thick
FLAT = [                                                      # (what slides, gap, least it needs, why, decision it waits for)
    ("Film X (swing) carriage on its bar", t.XSLIDE_X_SLOT_PLAY[0], 0.1, "slot milled to its own two pads, measured", ""),
    ("Film Z (tilt) carriage on its bar", t.FP_ZKEEP_CLR, PAD_TOL, "one pad, up to 0.32mm thicker than nominal", ""),
    ("Film guide roller under the rail's top flange", t.FP_GUIDE_TOP_GAP, 0.3, "rolls clear until the skate lifts", ""),
    ("Film keeper roller under the rail's top flange", t.SKATE_KEEPER_CLR, 1, "rolls clear until the skate lifts", ""),
    ("Hinged panel's free edge past the fixed box", t.HP_CUT_GAP - t.HP_CUT_DIP, 2, "the edge dips toward the box as the leaf starts to swing", ""),
    ("Drum cap past the fixed ring and collar", t.LT_HUB_RUN_GAP, 2, "the drum turns", ""),
]
APART = re.compile(r"->|elbow|[Cc]lip|cable|Lug")             # pipes, cables and what holds them


def _rounds(job):
    path, first, step = job
    bodies = K.load(path)
    return [(k, K.rounds(bodies[k])) for k in range(first, len(bodies), step)]


def pairs(jobs):
    """{(inner, outer): (least gap, Ø inside, Ø outside, mm shared)} of every round part inside a hole on its own axis."""
    P = [(n, s) for _, n, s in clash.parts(False) if n and not APART.search(n) and not I._CABLE_RUN.search(n)]
    path = os.path.join(tempfile.gettempdir(), f"tbs-fit-{os.getpid()}")
    K.save([s for _, s in P], path)
    try:
        with mp.get_context("spawn").Pool(jobs) as pool:
            faces = [(k, *f) for got in pool.map(_rounds, [(path, i, jobs) for i in range(jobs)]) for k, fs in got for f in fs]
    finally:
        os.remove(path)
    holes = [f for f in faces if f[1]]
    r, at, way, length = (np.array([h[k] for h in holes]) for k in (2, 3, 4, 5))
    out = {}
    for i, hollow, ri, p, d, run in faces:
        if hollow or ri < 1.5:
            continue
        for q in np.nonzero((np.abs(r - ri) < 1) & (way @ np.array(d) > 0.9999))[0]:
            v = np.array(p) - at[q]
            t = v @ way[q]
            off = np.linalg.norm(v - t * way[q])
            lap = min(t + run, length[q]) - max(t, 0)
            if holes[q][0] == i or off > 1 or lap < 1:
                continue
            key, gap = (P[i][0], P[holes[q][0]][0]), r[q] - ri - off
            if key not in out or gap < out[key][0]:
                out[key] = (gap, 2 * ri, 2 * r[q], lap)
    return out


def judge(found):
    """→ [(state, inner, outer, gap, Ø, Ø, lap, why)], state new | waiting | meant."""
    rows, used = [], collections.Counter()
    for (a, b), (gap, di, do, lap) in sorted(found.items()):
        rule = next((m for m in MOVING if re.search(m[0], a) and re.search(m[1], b)), None)
        if rule:
            used[rule] += 1
            state, why = ("meant", rule[4]) if rule[2] - 1e-6 <= gap <= rule[3] else ("new", f"{rule[4]}; needs {rule[2]:g} to {rule[3]:g}mm all round")
        elif abs(gap) <= NONE:
            tight = next((w for x, y, w in TIGHT if re.search(x, a) and re.search(y, b)), None)
            state, why = ("meant", tight) if tight else ("new", "no gap, and no reason given")
        else:
            continue
        waits = next((w for x, y, w in WAITING if re.search(x, a) and re.search(y, b)), None)
        if state == "new" and waits:
            state, why = "waiting", f"{waits}: {why}"
        rows.append((state, a, b, gap, di, do, lap, why))
    for what, gap, least, why, waits in FLAT:
        state = "meant" if gap >= least else "waiting" if waits else "new"
        rows.append((state, what, "flat slide", gap, 0, 0, 0, f"{waits + ': ' if state == 'waiting' else ''}{why}; needs {least:.2g}mm"))
    rows += [("new", m[0], m[1], 0, 0, 0, 0, "a listed moving pair that no longer exists: update MOVING") for m in MOVING if not used[m]]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--all", action="store_true", help="print the pairs that are as they should be too")
    a = ap.parse_args()
    found = pairs(a.jobs)
    rows = judge(found)
    count = collections.Counter(r[0] for r in rows)
    print(f"{len(found)} round fits, {len(FLAT)} flat slides: {count['new']} new, {count['waiting']} waiting, {count['meant']} as meant")
    for state in ("new", "waiting") + ("meant",) * a.all:
        for s, x, y, gap, di, do, lap, why in rows:
            if s == state:
                pair = f"{x:.45s} Ø{di:.1f} in {y:.45s} Ø{do:.1f}, {lap:.0f}mm long" if di else x
                print(f"  {state:8s}{gap:6.2f}mm  {pair} — {why}")
    raise SystemExit(bool(count["new"]))


if __name__ == "__main__":
    main()
