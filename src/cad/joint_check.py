#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""joint_check.py — every bolt, screw and rivet of every definition against the parts it holds, on the solids themselves.

    python joint_check.py [--only walkway_def panel_def] [--all]     # exit 1 on a fault that is neither in KNOWN nor in WAITING; --all prints the explained ones too

    MISSES   the fastener's line does not run through a part it is meant to hold
    EDGE     its center is nearer than 1.5 diameters to an edge of that part, a slot or cutout counted as an edge
    SHORT    its tip does not come out of its nut
    LOOSE    a fastener drawn as a part of its own touches nothing but other fasteners
    PROUD    its tip stands more than 25mm past everything it holds
    BITE     too little of a pointed screw's full thread, its point left out, is in what it bites into: less than 50N of safe pull in wood or plastic (NDS 2018 eq. 12.2-2,
             taken for plywood of the lowest grade), short of the far face in metal. A joint that carries more than its own part's weight needs its own sum
    BREAKS   the tip of a wood screw comes nearer than 1mm to the far face of the wood or plastic it bites into
    CROWD    less than 2mm of metal between a countersink and the next countersink, screw head or hole
    THIN     less than 1.5mm of metal between two holes in one part, whichever way they run: a thread at its outer diameter, a blind hole to its drill's depth
"""
import argparse
import importlib
import math
import multiprocessing as mp
import re
import sys
from dataclasses import replace

import container_all
import kernel as K
import vent_def
from contact_rules import _PART_HARDWARE as HARDWARE
from part import CATALOG, POINT, move, shank, thick

PULL = 2850 * 0.42 ** 2 * 4.448 / 25.4 ** 2                  # N of safe pull per mm of diameter and mm of full thread
EDGE, PROUD, GRACE = 1.5, 25.0, 1.0                          # diameters · mm · mm off the edge rule, for a hole exactly on it
THIN = 1.5                                                   # mm of metal between two holes in one part
CROWD, SINK = 2.0, 0.4                                       # mm of metal beside a countersink · how much wider it is than its screw's head
DEFS = ("disc_def", "drum_def", "electrical_def", "electrical_pan_def", "electrical_trunk_def", "film_def", "ibc_def", "panel_def", "shelf_def", "spray_def", "spray_tray_def",
        "vent_def", "vent_fan_a_def", "vent_fan_b_def", "walkway_def", "waterpanel_def", "waterpanel_skid_def")
NEIGHBORS = {"band": vent_def.band, "endwall": vent_def.end_wall}           # what the fans screw to, drawn by other definitions
LOOSE = re.compile(r"^(?!.*(nut|washer|sleeve|weld,|plate|stack|ring|cover$|barrel|elbow|->|Lug)).*\b(bolt|screw|stud)s?\b", re.I)      # a fastener drawn as a part: studs welded to the wall, bought units' own screws
KNOWN = [       # (kind, fastener, part, reason)
    ("EDGE", r"^Cap → stub flange", r"^Upper stub", "M8 centered in a 20.5mm wide flange, 6.2mm of steel each side of the hole (tbs_constants LT_STUB_FLANGE_LIG); six share the drum's weight"),
    ("EDGE", r"^Switch screw", r"^EP access panel", "the battery switch's own corner holes round the opening for its body"),
    ("EDGE", r"^Clip screw, lip", r"^Cross-member clip|^Plywood side lip", "#14 beside the clip's other leg; the 18mm ply behind has the rest of the lip"),
    ("EDGE", r"^.. lip screw", r"^Depth rail|^Rail lip", "M3 on the center of a 1/4in bar, the widest the rollers leave room for; one every 300mm, they locate the lip"),
    ("EDGE", r"^.. stop screw", r"^Rack-back stop|^Depth rail", "two M3 in a 15mm block between the load roller and the keeper; they only hold it, the packing behind it takes the push"),
    ("EDGE", r"^.. tilt bolt", r"^Clevis U", "the leg ends are cut round the bolt so that they clear the hanger over the whole tilt and swing (FP_CLEVIS_END_R)"),
    ("EDGE", r"^Roof cap bolt", r"^Post-end plug", "the plug is a disc welded into the post's end: its rim is held all round"),
    ("EDGE", r"^Stay anchor bolt", r"^Container near wall", "the 1.6mm corrugated sheet is clamped between two 1/2in plates; the crush sleeve carries the bolt"),
    ("EDGE", r"^Slot strip rivet", r"^Slot strip", "slots along the strip, so that the plastic can grow"),
    ("EDGE", r"^Latch screw", r"^Strip batten", "#6 wood screw beside the latch's own second hole; the latch pulls along the batten"),
    ("EDGE", r"^[LR] saddle bolt", r"^Axle saddle|^Carriage wing", "M6 on the center of a 1/2in saddle; the axle is held between the two bolts"),
    ("EDGE", r"^Ball-joint screw", r"^Spray beam", "the igus housing's own 26mm hole pattern on the 1-1/2in beam"),
    ("PROUD", r"^Header plate bolt|^Roof ear bolt", "", "into a rivet nut in the container's hollow rail: the rest of the bolt ends in its hollow"),
    ("PROUD", r"^Sill screw", "", "into the container's door sill, drawn as a plate; its section is not known yet"),
    ("BITE", r"^Light screen screw", "", "cuts its own thread in 1mm sheet, about 700N to pull out (0.65 × thickness × screw diameter × 228MPa); the screen weighs 80g"),
    ("BREAKS", r"^Light screen screw", "", "goes right through the 1mm sheet; its point ends 14mm short of the shore charger"),
    ("BREAKS", r"^Clip block screw", r"^Skid", "its tip stops 0.85mm inside the block's front face; a shorter screw would lose 6mm of hold (decision 117)"),
    ("PROUD", r"^Clip block screw", "", "from the back of the board into a pipe clip's ply block, which water_clips_def draws"),
]
WAITING = [     # real faults, not yet decided: printed on every run
    ("THIN", r"^Beam lock screw, cleat", r"^Grate clip", "decision 131: the lock screw and the grate clip stand 3mm apart in the top of the right walkway's inner beam"),
    ("MISSES", r"^Louver box screw", "", "decision 35: the ridge the box sits on is found when the container is measured"),
]


def spans(body, j, limit, reach):
    """Where the fastener's line, or lines just beside it where the part is already bored, run in the part: [(from, to)] from its seat, those that begin before `limit`."""
    start = move(j.at, j.d, -1)
    runs = lambda p: [(a - 1, b - 1) for a, b in K.along(body, p, j.d, reach + 1) if b - a > 0.2 and a - 1 < limit]
    got = runs(start)
    if got:
        return got
    u = (0, 0, 1) if abs(j.d[2]) < 0.9 else (1, 0, 0)
    w = (j.d[1] * u[2] - j.d[2] * u[1], j.d[2] * u[0] - j.d[0] * u[2], j.d[0] * u[1] - j.d[1] * u[0])
    n = math.hypot(*w)
    w = tuple(q / n for q in w)
    u = (j.d[1] * w[2] - j.d[2] * w[1], j.d[2] * w[0] - j.d[0] * w[2], j.d[0] * w[1] - j.d[1] * w[0])
    for r in (own(j) + 1.5, own(j) + 4):
        ring = [runs(move(move(start, w, r * math.cos(math.radians(a))), u, r * math.sin(math.radians(a)))) for a in range(0, 360, 45)]
        if any(all(ring[(k + m) % 8] for m in (0, 1, 4, 5)) for k in range(4)):              # two neighboring lines and the two across from them
            return min((q for q in ring if q), key=len)
    return []


def own(j):
    """Radius of the hole the fastener or its nut needs."""
    return max(j.cat["d"], j.hole, CATALOG[j.nut].get("drill", 0) if j.nut else 0) / 2


def edge(body, p, d, cache, key):
    """The least distance from p to an edge of the part, in the plane square to the fastener. A circle round the fastener, its hole or the rim of a washer or plug, is no edge."""
    c = sum(a * b for a, b in zip(p, d))
    k = key, tuple(round(q, 3) for q in d), round(c, 1)
    if k not in cache:
        o = tuple(q * c for q in d)
        cache[k] = o, K.slice_across(body, o, d)
    o, faces = cache[k]
    x, y = K.in_plane(o, d, p)
    best = 1e9
    for loop in (q for f in faces for q in f):
        far = [math.hypot(a - x, b - y) for a, b in loop]
        if max(far) - min(far) < 1:
            continue
        for (a, b), (e, f) in zip(loop, [*loop[1:], loop[0]]):
            n = (e - a) ** 2 + (f - b) ** 2
            t = max(0, min(1, ((x - a) * (e - a) + (y - b) * (f - b)) / n)) if n else 0
            best = min(best, math.hypot(a + t * (e - a) - x, b + t * (f - b) - y))
    return best


def bite(name, who, j, target, first, past):
    """Faults of a pointed screw in `target`, which its line enters `first` and leaves `past` from the first part's face."""
    lost = sum(thick(q) for q in (*j.under, *j.back))
    full, tip, d = shank(j.spec)[1][0] - lost, j.cat["L"] - lost, j.cat["d"]
    if len(POINT[j.spec]) > 1:
        return [("BITE", name, who, target, full - past, 0)] if full < past - 0.05 else []
    n = 50 / PULL / d
    out = [("BITE", name, who, target, min(full, past) - first, n)] if min(full, past) - first < n else []
    return out + ([("BREAKS", name, who, target, past - tip, 1)] if past - tip < 1 else [])


def crowd(name, J):
    """Pairs of fasteners in line with each other, one of them countersunk, with too little metal between."""
    out = []
    head = lambda j: j.cat.get("head_d", j.cat.get("head_af", 0)) + SINK * (j.cat["kind"] == "flat")
    for n, a in enumerate(J):
        for b in J[n + 1:]:
            flat = [j.cat["kind"] == "flat" for j in (a, b)]
            turn = sum(p * q for p, q in zip(a.d, b.d))
            if not any(flat) or abs(abs(turn) - 1) > 1e-3:
                continue
            v = [q - p for p, q in zip(a.at, b.at)]
            along = sum(p * q for p, q in zip(v, a.d))
            apart = math.sqrt(max(0, sum(q * q for q in v) - along ** 2))
            if apart < 0.5 or apart > 60:                    # the same hole from both sides · far apart
                continue
            if turn > 0 and abs(along) < 1.5:
                left = [apart - head(a) / 2 - head(b) / 2]
            else:
                left = [apart - head(p) / 2 - own(q) for p, q, f in ((a, b, flat[0]), (b, a, flat[1])) if f and set(p.through[:1]) & {*q.through, q.into}]
            if left and min(left) < CROWD - 0.05:
                out.append(("CROWD", name, f"{a.name}: {a.spec}", f"{b.name}: {b.spec}", min(left), CROWD))
    return out


def thin(name, J, by):
    """Pairs of holes in one part with too little metal between them."""
    out, holes = [], {}
    for j in J:
        if j.cat["kind"] in ("rivet", "eye"):
            continue
        for key in j.through:
            holes.setdefault(key, []).append((j, move(j.at, j.d, -1), j.grip + 2))
        if j.into:
            holes.setdefault(j.into, []).append((j, move(j.at, j.d, j.grip), j.tap + j.lead if j.tap else max(j.wall or j.cat["L"] - j.grip, 1)))
    for key, got in holes.items():
        if by[key].make == "bought":
            continue
        for n, (a, p, long) in enumerate(got):
            for b, q, wide in got[n + 1:]:
                room = own(a) + own(b) + THIN
                if any(abs((x + d * long / 2) - (y + e * wide / 2)) > (long * abs(d) + wide * abs(e)) / 2 + room for x, y, d, e in zip(p, q, a.d, b.d)):
                    continue
                left = K.gap(K.rod(p, a.d, own(a), long), K.rod(q, b.d, own(b), wide))
                turn = sum(x * y for x, y in zip(a.d, b.d))
                same = abs(abs(turn) - 1) < 1e-3 and math.dist(p, move(q, a.d, sum((x - y) * d for x, y, d in zip(p, q, a.d)))) < 0.5
                if left < THIN - 0.05 and not same:
                    out.append(("THIN", name, f"{a.name}: {a.spec}", f"{b.name}: {b.spec} in {by[key].name}", left, THIN))
    return out


def check(name):
    """→ [(kind, definition, fastener, part, value, limit)], the number of fasteners, and the pointed screws whose last part another definition draws."""
    D = importlib.import_module(name)
    P, J = D.build(with_drum=True) if name == "panel_def" else D.build()
    by, out, cache, far = {p.key: p for p in P}, crowd(name, J), {}, []
    out += thin(name, J, {**by, **{key: of() for key, of in NEIGHBORS.items()}})
    for key, of in NEIGHBORS.items():
        if any(key in (*j.through, j.into) for j in J):
            by[key] = of()
    for j in J:
        c, d = j.cat, j.cat["d"]
        who = f"{j.name}: {j.spec}"
        last = 0
        for key in [*j.through, *([j.into] if j.into else [])]:
            p = by[key]
            body = p.blank or p.solid
            got = spans(body, j, j.grip - 0.3 if key != j.into else max(j.grip + 3, c["L"]), j.grip + max(60, c["L"]))
            if not got:
                out.append(("MISSES", name, who, p.name, 0, 0))
                continue
            if key == j.into:
                got = got[:1]
                if j.spec in POINT:
                    out += bite(name, who, j, p.name, max(got[0][0], j.grip), got[0][1])
            last = max(last, got[-1][1])
            if p.make == "bought":                           # its maker's own holes
                continue
            near = min(edge(body, move(j.at, j.d, (a + b) / 2), j.d, cache, key) for a, b in got)
            if near < EDGE * d - GRACE:
                out.append(("EDGE", name, who, p.name, near, EDGE * d))
        if j.spec in POINT and not j.into:
            far.append((name, who, replace(j, solid=None)))
        past = c["L"] - last - sum(thick(q) for q in (*j.under, *j.back))
        if past > PROUD:
            out.append(("PROUD", name, who, "", past, PROUD))
        if c["kind"] in ("rivet", "set"):
            continue
        nuts = [q for q in j.back if "af" in CATALOG[q] and "h" in CATALOG[q]]
        if nuts:
            free = c["L"] - sum(thick(q) for q in (*j.under, *j.back)) - j.grip
            if free < -0.05:
                out.append(("SHORT", name, who, nuts[-1], free, 0))
    return out, len(J), far


def whole(far):
    """Fasteners drawn as parts: each must stand in, or against, something that is not a fastener. And the bite of the pointed screws in `far`."""
    P = [(p, K.bounds(p.solid)) for p in container_all.contents()]
    shell = [(p, K.bounds(p.solid)) for p in (*container_all.container()[0], vent_def.end_wall())]
    out, n = [], 0
    for name, who, j in far:
        end = move(j.at, j.d, j.grip + 1)
        for p, (lo, hi) in P + shell:
            if HARDWARE.search(p.name) or ": " in p.name or any(end[i] < lo[i] - 0.5 or end[i] > hi[i] + 0.5 for i in range(3)):
                continue
            got = [q for q in spans(p.solid, j, j.grip + 3, j.grip + 60) if q[1] > j.grip + 0.5]
            if got and got[0][0] > j.grip - 1:
                out += bite(name, who, j, p.name, max(got[0][0], j.grip), got[0][1])
                break
        else:
            out.append(("MISSES", name, who, "anything behind it", 0, 0))
    for p, (lo, hi) in P:
        if not LOOSE.search(p.name) or ": " in p.name:
            continue
        n += 1
        near = [q for q, (a, b) in P if q is not p and not HARDWARE.search(q.name) and all(a[i] < hi[i] + 0.5 and b[i] > lo[i] - 0.5 for i in range(3))]
        grown = K.box(*(v - 0.5 for v in lo), *(b - a + 1 for a, b in zip(lo, hi)))
        if not any(K.overlap(grown, q.solid) > 0.5 for q in near):
            out.append(("LOOSE", p.tag, p.name, "", 0, 0))
    return out, n


def why(row, table):
    kind, _, who, part, *_ = row
    return next((w for k, a, b, w in table if k == kind and re.search(a, who) and re.search(b, part)), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=DEFS)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    with mp.get_context("spawn").Pool(a.jobs) as pool:
        got = pool.map(check, a.only, chunksize=1)
    if a.only == DEFS:
        got.append((*whole([q for g in got for q in g[2]]), []))
    rows = {}
    for out, *_ in got:
        for r in out:
            q = rows.setdefault(r[:4], [0, r])
            q[0] += 1
            if r[4] < q[1][4]:
                q[1] = r
    count = {"NEW": 0, "waiting": 0, "explained": 0}
    for n, r in sorted(rows.values(), key=lambda q: (q[1][0], q[1][1])):
        wait, known = why(r, WAITING), why(r, KNOWN)
        state = "waiting" if wait else "explained" if known else "NEW"
        count[state] += 1
        if a.all or state != "explained":
            size = "" if r[0] in ("MISSES", "LOOSE") else f" {r[4]:.1f}mm" + (f" of {r[5]:.1f}mm" if r[5] else "")
            print(f"  {state:9s} {r[0]:6s} {n:3d}× {r[2]:.60s}{f', {r[3]:.50s}' if r[3] else ''}{size}  [{r[1]}]{' — ' + (wait or known) if wait or known else ''}")
    print(f"{sum(g[1] for g in got):,} fasteners in {len(a.only)} definitions: {count['NEW']} new fault(s), {count['waiting']} waiting for a decision, {count['explained']} explained")
    sys.exit(bool(count["NEW"]))


if __name__ == "__main__":
    main()
