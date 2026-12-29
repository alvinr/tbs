#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""clash.py — which parts of the container share space, measured on the solids themselves.

    python clash.py                        # every part from the definitions; exit 1 on a clash that is neither intended nor waiting
    python clash.py --only walkway shelf   # only pairs with a part of these systems
    python clash.py --only walkway --both  # beside the same test on the parts the old scripts draw

Intended contacts and clashes waiting for a decision are the lists of contact_rules.py; CONTACTS and WAITING
add what only the defined parts show. Boxes shortlist the pairs, the common solid decides. Bolts, screws, nuts, washers and rivets are
tested against the container's corner castings only. A coiled hose or cord is also tested against itself.
"""
import argparse
import math
import multiprocessing as mp
import os
import re
import tempfile

import numpy as np

import container_all as A
import kernel as K
import route
import contact_rules as I
import electrical_wires_def
import water_lines_def
from coil_path import self_gap

BITE = I._PART_BITE_MM                                        # mm: both lists were made at this depth
CONTACTS = [                                                  # (part, part, why it is meant)
    (r"^Contactor coil ground", r"^Contactor control", "the black wire of the contactor's own bundle, joined on where it leaves it"),
    (r"^Cct C branch P-04", r"^Cct C feed", "one 4-core cable: C2's two cores leave its jacket in the ceiling trunk"),
    (r"^Cct C feed \(EP", r"^Cct C return, pump cable breakout", "one 4-core cable: the return leaves its jacket in the fuse box"),
    (r"^Cct E \+ feed", r"^Main feed", "both land on the (+) busbar's lowest stud"),
    (r"^(Container |Cargo door|ISO 1161)", r"^(Container |Cargo door|ISO 1161)", "the container itself, one welded shell with its own doors"),
    (r"^Weld WW[12]$", r"^(Weld WW3$|Transition plate weld|(Standard|Widened) wall bracket, gusset)", "the beads meet in the corner; each is drawn full length"),
    (r"^Weld WW6$", r"^Floor-leg arm", "the bead on its own joint"),
    (r"^Weld WW7$", r"^Floor-leg post", "goes through the tube's wall where the post is flush with the foot"),
    (r"^Weld WW10$", r"^Inner long beam", "the bead on its own miter"),
    (r"^BV-\d+ .*lever swing", r"^BV-", "the lever turns on its own valve"),
    (r"^Weld W1$", r"^Weld W1$", "the beads of two rails meet on one post; each is drawn full length"),
    (r"^Weld W2$", r"^Weld W9$", "the beads meet in the corner; each is drawn full length"),
    (r"^(End-wall D-ring|Lash ring) 3028T31$", r"^(End-wall D-ring|Lash ring) clip 3028T31$|^Ratchet strap", "the ring in its own clip, the strap through its ring"),
    (r"^Ratchet strap", r"^Container top side rail|^Cable Trunking|^Circuit A", "drawing only: the flat webbing's corner; taut, the strap runs clear"),
    (r"^IBC-\d dip tube \(in the tote\)", r"^IBC .* bottle", "the dip tube hangs in its tote"),
    (r"^IBC-\d cap (draw|recycle|fill) bushing", r"^IBC .* top cap", "a bushing screwed into its cap"),
    (r"^(Bearing (ring|collar) → mount plate|End retainer|Cap → (stile plug|stub flange)|Bottom cap → stub)", r"^(Bearing mount plate|Upper stub|Lower stub|Stile end plug)", "a screw in its tapped hole"),
    (r"^Grate clip", r"^(Transition bearing plate|Widened wall bracket, arm)", "a screw in its tapped hole"),
    (r"^Stile plug lock", r"^(Handle stile|Stile end plug)", "a screw in its tapped hole"),
    (r"^Bottom cap$", r"^Drum-lock plunger", "a screw in its tapped hole"),
    (r"^(B|T)[LR] [XZ](-way stop| lock lever)", r"^[XZ] (lock lever|\((swing|tilt)\) (way|carriage))", "a screw in its tapped hole"),
    (r"brake knob", r"brake seat", "a screw in its tapped hole"),
    (r"^Star knob", r"^ICP-01A", "a screw in its tapped hole"),
    (r"^Shell → rim angle", r"^Rim angle", "the last rivet's washer face on the lip's rolled end; it holds that lip"),
    (r"^Strip brush", r"^(H-mullion|Header band|Sill band|Housing arc|Cage (post|rail)|Center-zone jamb|Jamb foot cap|Apron)", "bristles bent by what they brush on"),
    (r"^Toggle clamp", r"^Toggle clamp", "one bought clamp"),
    (r"^Half-circle jet", r"^Water in", "the water in the jet"),
    (r"cable tie|^Hose strap", r"^(Feed hose|Side manifold)", "the tie round its own pipe"),
    (r"^Pool pole's own grip", r"^Telescoping pool pole", "the grip on its own pole"),
    (r"^Pole spring clip", r"^(Arm tube|Telescoping pool pole)", "its buttons stand in the holes of both"),
    (r"^Gutter wheel bridge", r"^Tray panel", "lies on the tray; a flat bridge drawn on a floor that slopes"),
    (r"^Seam lap silicone", r"^Tray panel", "the sealant bed in its own lap"),
    (r"^ACC-0\d Accumulator", r"^ACC-0\d band clamp", "the band round its own body"),
    *((rf"^({tee} |{lines})", rf"^({tee} |{lines})", "one bought tee and the lines glued into it")
      for tee, lines in (("IBC-4 waste merge tee", "CV-[23] -> IBC-4 merge|Waste merge -> IBC-4"), ("Blue draw tee", "BV-1[23] -> draw tee|Draw tee -> BV-01"),
                         ("X1 fill tee", "X1 drop -> fill tee|Fill tee -> BV-1[67]"), (r"IBC-3 draw tee \(P-02 / P-05\)", "IBC-3 draw: BV-14 -> tee|IBC-3 tee -> BV-03|Brown tap -> BV-02"),
                         ("BV-05 trunk tee", "Blue Supply Trunk|BV-05 fresh supply"))),
    (r"^DV-02 feed", r"^Pressure gauge tee$", "one bought tee and the lines glued into it"),
    (r"^Pressure gauge 0-60 PSI$", r"^Pressure gauge tee$", "a pipe thread in its port"),
    (r"hose barb$|male adapter thread$| swivel elbow$| (inlet|outlet) reducer$| port bushing", r"^(BV-\d+ \(|3W-DV-0[12] |CV-[123] |X1 one-way valve|Filter F[13] |X\d .* bulkhead body)", "a pipe thread in its port"),
    (r"^Shelf transport latch", r"^Shelf transport latch", "the latch's own pieces, turning in each other"),
    (r"^X\d .*camlock adapter", r"^X\d .*dust cap", "the dust cap closes over the camlock adapter"),
    (r"^Casting foam pad", r"^(Leaf top rail|EPDM strip, leaf top)", "the pad's edge, past the casting, squeezed against the end of the rail and its seal"),
    (r"^BV-05 -> BV-06 .*stripe$", r"^BV-05 -> BV-06 \(up the pinhole wall\)$", "the brown marking on the blue pipe"),
    (r"^Feed hose", r"^Spray-bar supply hose", "one hose, drawn in two lengths that meet at the pole"),
    (r"^BV-05 -> BV-06", r"^Spray-bar supply hose", "the hose starts in the outlet of the riser's top elbow"),
    (r"^Circuit [AB] ", r"^Cable (riser )?[Tt]runking", "carried inside the trunking, which is drawn solid"),
    (r"^(Charge line \(MPPT|PV-? feed)", r"^MPPT terminal cover", "through the terminal cover's own cable entries"),
    (r"^Cct C return, pump feed cable breakout", r"^Cct C feed", "the return is a core of the feed's own cable and leaves it here"),
]
MERGE = "fixed on tidy-up, comes with the merge"
CCT = {"A": r"^Circuit A", "B": r"^Circuit B", "C": r"^Cct C (feed|branch P-04)", "D": r"^Circuit D (ceiling|drop|feed)", "F": r"^Circuit F (ceiling|drop|feed)"}
WAITING = [                                                   # (part, part, decision)
    (r"^Solar Panel", r"^Tilt Frame", "decision 104: what the solar panels stand on"),
    (r"^Crush sleeve", r"^Container (near|far) side wall", "decision 53: bolts move to a flat once the container is measured"),
    (r"^Arm spring pin", r"^Arm (tube|adapter)", "pressed into its hole through both"),
    (r"^(Channel-support strip|H-mullion|Opening-edge channel|Channel → shell)", r"^(Cage rail|H-mullion|Housing arc|Sill band|Header band|Rim angle|Brush holder|Strip brush [14]\b)", MERGE),
    (r"^Brush holder → shell", r"^Opening-edge channel", MERGE),
]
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


def swings():
    """The room the valves' levers take, which the models do not draw."""
    import shelf_def as D
    return [("shelf_def", p.name, p.solid) for p in D.neighbors() if p.name.endswith("lever swing")]


def parts(today):
    """[(definition or "", name, solid)] of the whole container."""
    path, rows = A.stored(today)
    out = [(own, name, body) for (tag, name, _, _, own), body in zip(rows, K.load(path), strict=True) if tag not in ("Optical Cone", "Image Cone")]
    if today:
        return out
    return out + swings() + [("container_def", p.name, p.solid) for p in A.container("folded")[0]]


def is_run(name, body):
    """A straight length or a bend of a pipe or cable."""
    n = name.lower()
    if "clip" in n or I._RUN_HARDWARE.search(name):
        return False
    known = I._CABLE_RUN.search(name) or I.is_run(name) or I.classify(name)[0] == "pipe"
    if not known or not I._CABLE_RUN.search(name) and "->" not in name and I._RUN_FITTING.search(name):
        return False
    return name.endswith("elbow") or K.round_bar(body)


def reason(x, y, xrun, yrun, box, boxes):
    """→ ("meant" | "waiting", why) for two parts that share space, or None."""
    why = I._pair_reason(WAITING + I._RUN_AWAITING + I._PART_AWAITING, x, y)
    if why:
        return "waiting", why
    if xrun and yrun:
        why = "one line" if I.run_base(x) == I.run_base(y) else I._pair_reason(CONTACTS, x, y)       # a tee's round body counts as a run
        return ("meant", why) if why else None
    for run, part, k in ((x, y, 0), (y, x, 1)):
        if not (xrun, yrun)[k]:
            continue
        lo, hi = boxes[k]
        ax = max(range(3), key=lambda q: hi[q] - lo[q])
        end = min(box[0][ax] - lo[ax], hi[ax] - box[1][ax])
        for a, b, how, w in I._RUN_CONTACTS:
            if re.search(a, run) and re.search(b, part) and (how == "thru" or end <= I._RUN_END_MM):
                return "meant", w
        if "P-clip" in part and "shim" not in part:
            q = [abs((boxes[1 - k][0][m] + boxes[1 - k][1][m]) / 2 - (lo[m] + hi[m]) / 2) for m in range(3) if m != ax]
            if min(q) <= 1:
                return "meant", "its own clip"
    unit = next((w for p, w in I._PART_ONE_UNIT if re.search(p, x) and re.search(p, y)), None)
    w = unit or I._pair_reason(I._PART_CONTACTS, x, y) or I._pair_reason(CONTACTS, x, y)
    return ("meant", w) if w else ("meant", "listed in contact_rules._SANCTIONED_SOLID") if I.is_sanctioned_solid(x, y) else None


def find(today, only, jobs):
    """→ (parts tested, pairs measured, {(name, name): (state, why, depth, middle)}, errors)."""
    P = [p for p in parts(today) if p[1] and not I._RUN_NOT_A_PART.search(p[1])]
    hard = np.array([bool(I._PART_HARDWARE.search(p[1])) for p in P])
    cast = np.array(["corner casting" in p[1] for p in P])
    path = os.path.join(tempfile.gettempdir(), f"tbs-clash-{os.getpid()}-{int(today)}")
    K.save([p[2] for p in P], path)
    box = [K.bounds(p[2]) for p in P]
    lo, hi = (np.array([b[k] for b in box]) for k in (0, 1))
    mine = np.array([not only or p[0].startswith(tuple(only)) or bool(today and only) for p in P])
    todo = []
    for i in range(len(P)):
        near = np.all((lo[i] < hi[i + 1:] - BITE) & (hi[i] > lo[i + 1:] + BITE), axis=1)
        near &= (~(hard[i + 1:] | hard[i])) | cast[i] | cast[i + 1:]
        todo += [(i, int(j) + i + 1) for j in np.nonzero(near)[0] if mine[i] or mine[int(j) + i + 1]]
    try:
        with mp.get_context("spawn").Pool(jobs, initializer=_load, initargs=(path,)) as pool:
            got = pool.map(_common, todo, chunksize=40)
    finally:
        os.remove(path)
    runs = [is_run(p[1], p[2]) for p in P]
    out, errors = {}, []
    for i, j, c in got:
        if isinstance(c, str):
            errors.append((P[i][1], P[j][1], c))
            continue
        if not c or min(h - q for q, h in zip(*c[1:])) <= BITE:
            continue
        if P[j][1] < P[i][1]:
            i, j = j, i
        x, y = P[i][1], P[j][1]
        state, why = reason(x, y, runs[i], runs[j], c[1:], (box[i], box[j])) or ("NEW", "")
        depth, mid = min(h - q for q, h in zip(*c[1:])), tuple(round((q + h) / 2) for q, h in zip(*c[1:]))
        rank = {"NEW": 2, "waiting": 1, "meant": 0}
        was = out.get((x, y))
        if not was or (rank[state], depth) > (rank[was[0]], was[2]):
            out[x, y] = (state, why, depth, mid, {P[i][0], P[j][0]})
    return len(P), len(todo), out, errors


def show(found, state):
    for (x, y), (s, why, d, q, own) in sorted(found.items()):
        if s == state:
            print(f"  {x:.60s}  ×  {y:.60s}  {d:.1f}mm at {q}{' — ' + why if why else ''}  [{', '.join(sorted(own - {''})) or 'old scripts'}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--both", action="store_true")
    ap.add_argument("--all", action="store_true", help="print the intended contacts too")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    n, pairs, new, errors = find(False, a.only, a.jobs)
    count = lambda f, s: sum(v[0] == s for v in f.values())
    print(f"from the definitions: {n} parts, {pairs} close pairs, {count(new, 'meant')} intended contacts, {count(new, 'waiting')} waiting, {count(new, 'NEW')} new, {len(errors)} not measured")
    show(new, "NEW")
    show(new, "waiting")
    if a.all:
        show(new, "meant")
    for e in errors:
        print("  not measured:", *e)
    tangled = False
    for make in (water_lines_def.spray_hose, electrical_wires_def.circuits, electrical_wires_def.cooler_cord):
        make()
    for name, (path, r) in route.COILS.items():
        gap, p = self_gap(path, r)
        tangled |= gap < 0
        print(f"  {name}: {'INTO ITSELF by' if gap < 0 else 'clears itself by'} {abs(gap):.1f}mm at ({', '.join(f'{q:.0f}' for q in p)})")
    if a.both:
        n, pairs, old, e = find(True, a.only, a.jobs)
        print(f"from the old scripts: {n} parts, {pairs} close pairs, {count(old, 'meant')} intended contacts, {count(old, 'waiting')} waiting, {count(old, 'NEW')} new, {len(e)} not measured")
        show(old, "NEW")
        show(old, "waiting")
        if a.all:
            show(old, "meant")
    raise SystemExit(bool(count(new, "NEW") or errors or tangled))


if __name__ == "__main__":
    main()
