#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""hardware_check.py — every bolt, screw and rivet, with its washers and nut, against every part that is not in its own joint.

    python hardware_check.py [--only shelf_def] [--all] [--jobs 6]     # exit 1 on a pair that is neither in KNOWN nor in WAITING; --all prints the explained ones too

clash.py leaves fasteners out and joint_check.py looks only at the parts a fastener holds; this is what is left between them. The camera stands as when
printing; the shelf is also tried folded up. The other moving parts carry their fasteners through their own checks: film_reach.py the film plane at its
limits, sweep.py the panel's swing, turn.py the drum.
Boxes shortlist the pairs, the common solid decides: more than BITE deep and more than LEAST in volume.
"""
import argparse
import importlib
import math
import multiprocessing as mp
import os
import re
import tempfile

import numpy as np

import container_all  # noqa: F401 — first: it sets the path to the constants
import clash
import disc_def
import joint_check
import kernel as K
import tbs_constants as t
from part import CATALOG

BITE, LEAST = 0.2, 1.0                                       # mm · mm³
THROUGH = "its own hole, which the part is drawn without"
UNIT = "the bought unit's own mounting hole or stud, which it is drawn without"
WIRE = r"cable|feed|link|line|return|wire|supply|jumper|ground|relay|lead|^Lug"
KNOWN = [       # (fastener, part, why it is meant, thickness it goes through: more than its shank in that is a clash all the same)
    (r"^(..|Bracket|Cleat) wall bolt|^(Wall-hanger|End-wall D-ring|Stay anchor|Wall-tab|Cooler box) bolt|^Bonding lug screw", r"^Container (near|far) side wall", THROUGH, 1.6),
    (r"^End-wall D-ring bolt|^Bracket screw", r"^Container sealed end wall", THROUGH, 2),
    (r"^(Header plate|Roof ear) bolt|^Ceiling trunk screw", r"^Container (door header|top side rail)", "the hollow rail it is fixed to"),
    (r"^Sill screw", r"^Container door sill", "the sill it is fixed to"),
    (r"^Bonding lug screw", r"^Lug: bond on the container wall", "its own lug", 1.3),
    (r"^(Ceiling|Riser) trunk screw", r"^Cable (riser )?[Tt]runking", "the trunking it holds, drawn solid"),
    (r"^Riser trunk screw", r"^EP plywood backing panel", "the board it is fixed to"),
    (r"^(Contactor|Converter|Fuse block|Inverter foot|MPPT foot|Switch|Busbar) ", r"^(Battery Contactor|Fan [AB] converter|Charge-line Fuse|Inverter|Battery-side fuse|Cct E Inverter|MPPT Controller|Main Disconnect|Master pump switch|PV Array Disconnect|Busbar .* base)", UNIT),
    (r"^.. [XZ] lock lever:", r"^[XZ] lock lever", "the lever's own stud"),
    (r"^RP1 screw", r"^Rear panel", "the panel it is fixed to"),
    (r"^Clip block screw", r"P-clip.* shim block", "the block it holds"),
    (r"^SP2 screw", r"^Frame upright", "the upright it is fixed to", 3.05),
    (r"^Adapter plate screw", r"^Fan-B mount band", "the band it is fixed to"),
    (r"^Grate clip", r"^Widened wall bracket, arm", "a screw in its tapped hole"),
    (r"^(Shell → rim angle|Mullion → housing panel)", r"^Drum-end foam seal", "soft foam, pressed about half a millimeter further by a rivet's head"),
    # fasteners drawn as parts of their own
    (r"\bstud\b(?!.*(nut|washer))", WIRE, "the wire's lug on its stud, or a wire beside it in the trunking"),
    (r"^IP65 cable gland", WIRE, "through its own gland"),
    (r"^Main fuse holder stud|^Battery-side fuse block", r"^MRBF Main Fuse|^Battery-side fuse block|^Charge line", UNIT),
    (r"(cover|box|outlet) screw #6|^EP box|weatherproof cover screw", r"^(Cct E inlet|Cooler outlet strap|Plywood side lip|EP box front face|Shore charger outlet box)", "the plate, box or lip it is fixed to"),
    (r"CD weld stud|stud flange nut", r"mounting ear|stud (nut|washer|flange nut)|flange nut|^Cable riser trunking", "its own nut, washer and foot"),
    (r"^Ball stud", r"^Arm adapter|^Ball joint housing", "a stud in its own ball joint"),
    (r"bulkhead nut$", r"bulkhead body", "the nut on its own fitting"),
]
WAITING = [     # real clashes, not yet decided: printed on every run
    (r"^Seam \d bolt", r"^Container floor|^Gutter shim", "decision 5: trial stack-up at checkpoint 3"),
    (r"^Louver box screw", r"^Container sealed-end header", "decision 35: the ridge the box sits on is found when the container is measured"),
    (r"^Cap rivet", r"^Channel-support strip", clash.MERGE),
    (r"^(Channel|Brush holder) → shell", r"^(Opening-edge channel|Brush holder|Strip brush)", clash.MERGE),
    (r"^(Corner|Wall) eye bolt", r"^(Chain|Corner eye|Shelf board|Spill lip)", "decision 133, 1"),
    (r"^Mouth-edge rivet", r"^Cage post", "decision 133, 2"),
    (r"^Beam lock screw", r"^Right deck", "decision 133, 3"),
    (r"^BR wall bolt", r"^Combined plate welds", "decision 133, 4"),
    (r"^EP backboard wall stud", r"^Battery shelf angle", "decision 133, 5"),
    (r"^IP65 box screw", r"^Busbar .* screw", "decision 133, 6"),
    (r"^Inverter inlet box screw", r"^Lip screw", "decision 133, 7"),
    (r"^Pivot floor bolt", r"^Left-walkway floor-anchor", "decision 133, 8"),
]
FRAME = {"drum_def": (t.DRUM_CX, t.DRUM_CY, 0), "disc_def": (t.PH_X, -disc_def.AD0, t.PH_H)}                       # definitions drawn about their own axis: where they stand
SAME = 0.1                                                   # mm: one part, found again in the whole container by its name and box
S = []


def _load(path):
    global S
    S = K.load(path)


def _common(pair):
    i, j = pair
    try:
        return i, j, K.common(S[i], S[j])
    except Exception as e:
        return i, j, f"{type(e).__name__}: {e}"


def built(name):
    """→ [(the fastener's name, its box, [(name, box) of the parts of its joint])] of a definition."""
    D = importlib.import_module(name)
    P, J = D.build(with_drum=True) if name == "panel_def" else D.build()
    at = np.array(FRAME.get(name, (0, 0, 0)))
    by = {p.key: (p.name, K.bounds(p.solid)) for p in P} | {k: (p.name, K.bounds(p.solid)) for k, p in ((k, of()) for k, of in joint_check.NEIGHBORS.items())}
    return [(f"{j.name}: {j.spec}", K.bounds(j.solid) + at, [(by[k][0], by[k][1] + at) for k in [*j.through, *([j.into] if j.into else [])]]) for j in J]


def shelf_up(P):
    """The whole with the shelf folded: → (parts, indexes of the ones that turn)."""
    import shelf_def as D
    parts, J = D.build()
    held = {p.key for p in parts if p.key.startswith(("board", "lip", "leaf-shelf"))}
    turns = [(p.name, K.bounds(p.solid)) for p in parts if p.key in held]
    turns += [(f"{j.name}: {j.spec}", K.bounds(j.solid)) for j in J if held & {*j.through, j.into} and j.name != "Wall-leaf screw"]
    find = finder(P)
    ix = {i for q in turns for i in find(*q)}
    pin = (D.X0, D.PIN_Y, D.PIN_Z)
    up = [(own, n, K.place(s, [[1, 0, 0], [0, 0, -1], [0, 1, 0]], pin, pin) if i in ix else s) for i, (own, n, s) in enumerate(P)]
    return up, ix


def finder(P):
    """→ f(name, box): the indexes of that part in the whole."""
    names = {}
    for i, (_, n, s) in enumerate(P):
        names.setdefault(n, []).append((i, np.array(K.bounds(s))))
    return lambda n, box: [i for i, b in names.get(n, ()) if abs(b - np.array(box)).max() < SAME]


def measure(P, mates, movers, jobs):
    """→ [(fastener index, part index, volume, depth, middle)], errors. `mates`: {fastener: indexes of its own joint}; `movers` limits it to pairs one half of which turns."""
    box = np.array([[*K.bounds(p[2])[0], *K.bounds(p[2])[1]] for p in P])
    todo = set()
    for i, own in mates.items():
        near = np.all((box[i, :3] < box[:, 3:] - BITE) & (box[i, 3:] > box[:, :3] + BITE), axis=1)
        for j in np.nonzero(near)[0]:
            j = int(j)
            if j != i and j not in own and i not in mates.get(j, ()) and (movers is None or (i in movers) != (j in movers)):
                todo.add((min(i, j), max(i, j)) if j in mates else (i, j))
    path = os.path.join(tempfile.gettempdir(), f"tbs-hardware-{os.getpid()}")
    K.save([p[2] for p in P], path)
    try:
        with mp.get_context("spawn").Pool(jobs, initializer=_load, initargs=(path,)) as pool:
            got = pool.map(_common, sorted(todo), chunksize=20)
    finally:
        os.remove(path)
    out, errors = [], []
    for i, j, c in got:
        if isinstance(c, str):
            errors.append((P[i][1], P[j][1], c))
        elif c and c[0] > LEAST and min(h - q for q, h in zip(*c[1:])) > BITE:
            out.append((i, j, c[0], min(h - q for q, h in zip(*c[1:])), tuple(round((q + h) / 2) for q, h in zip(*c[1:]))))
    return out, errors, len(todo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    P = [p for p in clash.parts(False) if p[1] and not clash.I._RUN_NOT_A_PART.search(p[1])]
    find = finder(P)
    with mp.get_context("spawn").Pool(a.jobs) as pool:
        made = dict(zip(joint_check.DEFS, pool.map(built, joint_check.DEFS, chunksize=1)))
    mates, lost = {}, {}
    for d, rows in made.items():
        for name, box, own in rows:
            ix = find(name, box)
            if not ix:
                lost.setdefault((d, name), []).append(box)
            for i in ix:
                mates.setdefault(i, set()).update(q for o in own for q in find(*o))
    loose = {i: set() for i, p in enumerate(P) if i not in mates and ": " not in p[1] and "->" not in p[1] and joint_check.HARDWARE.search(p[1])}
    screws = len(mates)
    mates |= loose
    if a.only:
        mates = {i: q for i, q in mates.items() if P[i][0].startswith(tuple(a.only))}
    rows, errors = {}, []
    up, turned = shelf_up(P)
    n = 0
    for pose, parts, movers in (("", P, None), ("shelf folded up", up, turned)):
        got, bad, k = measure(parts, mates, movers, a.jobs)
        errors += bad
        n += k
        for i, j, vol, deep, mid in got:
            q = rows.setdefault((P[i][1], P[j][1], pose, P[i][0]), [0, 0, 0, mid])
            q[0] += 1
            if deep > q[2]:
                q[1:] = vol, deep, mid
    count = {"NEW": 0, "waiting": 0, "explained": 0}
    for (x, y, pose, own), (k, vol, deep, mid) in sorted(rows.items(), key=lambda q: (q[0][3], q[0])):
        def hit(table):
            for p, q, w, *thick in table:
                for a, b in ((x, y), (y, x)):
                    if re.search(p, a) and re.search(q, b) and (not thick or vol <= math.pi / 4 * CATALOG[a.rsplit(": ", 1)[1]]["d"] ** 2 * thick[0] * 1.03):
                        return w
        wait, known = hit(WAITING), hit(KNOWN)
        if not (wait or known or ": " in x):                 # clash.py's own lists know the fasteners drawn as parts
            state, w = clash.reason(x, y, False, False, None, None) or ("", "")
            wait, known = w if state == "waiting" else None, w if state == "meant" else None
        state = "waiting" if wait else "explained" if known else "NEW"
        count[state] += 1
        if a.all or state != "explained":
            print(f"  {state:9s} {k:3d}× {x:.55s}  ×  {y:.60s}  {deep:.1f}mm, {vol:.0f}mm³ at {mid}{', ' + pose if pose else ''}  [{own}]{' — ' + (wait or known) if wait or known else ''}")
    for (d, name), got in sorted(lost.items()):
        print(f"  not found in the whole: {len(got)}× {name}  [{d}]")
    for e in errors:
        print("  not measured:", *e)
    print(f"{screws:,} fasteners in joints and {len(loose)} drawn as parts, {n:,} close pairs: {count['NEW']} new, {count['waiting']} waiting for a decision, {count['explained']} explained")
    raise SystemExit(bool(count["NEW"] or errors))


if __name__ == "__main__":
    main()
