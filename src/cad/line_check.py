#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""line_check.py — can every pipe, hose and cable of the whole container be made and held as it is drawn?

    python line_check.py [--all]         # exit 1 on a fault that is neither in KNOWN nor in WAITING; --all prints the explained ones too

    ELBOW    a straight is too short for the real elbows at its two ends: their hubs would overlap
    BEND     a cable or hose bends tighter than it may
    SLANT    a rigid pipe runs neither along an axis nor at 45°
    HUB      the hub of a 90° elbow, 31.8mm long and wider than its pipe, stands in something the pipe itself clears
    TEE      a line meets a tee off its three ports, or with its elbow inside the socket
    VALVE    a one-way valve is not on a straight pipe, or runs into the elbow or tee beside it
    CLIP     a pipe or cable clip has no line through its middle
    SPAN     a straight runs more than 500mm with nothing within 10mm of it

A pipe through a board or a plate without a hole is a clash: clash.py finds it on the same solids.
"""
import argparse
import math
import re
import sys

import part  # noqa: F401 — first: it sets the path to the constants
import container_parts as C
import corridor_at as cp
import kernel as K
import tbs_constants as t
import water_kit_def
import water_routes
from clip_rule import PIPE_LEAN
from contact_rules import _RUN_NOT_A_PART as NO_MATERIAL
from route import clamp_radius, cross, dot, go, sub, unit

SPAN, GAP, SLACK = 500.0, 10.0, 0.98                          # mm · mm · a leg may be this much shorter than its elbows ask for
RIGID = re.compile(r"^pvc")
CLIPS = re.compile(r"^(pipe|conduit)-support-clips")
KNOWN = [       # (kind, line or clip, reason)
    ("HUB", r"^Blue trunk: .*, End beam, near$", "0.7mm sanded off that hub at assembly: note 5 of Walkway Sections Sheet 1"),
    ("HUB", r" flex jumper$| jumper, ", "the hose starts at the hub's face, 3 to 5mm further along than drawn"),
    ("BEND", r"^Circuit A \(exhaust fan\)|^Circuit [AD] return|^Circuit F feed", "a side step of 7 to 10mm drawn with square corners; the cable takes it as a slant"),
    ("BEND", r"^Evap Flex Duct", "0.9 of its diameter, in the 178mm between the cooler's stub and the wall; no least radius published for it"),
    ("SPAN", r"-> IBC-. top cap|-> draw tee|-> BV-1[45] ->", "a pipe over a tote, from its cap to the first clip: left as it is on 2026-12-11"),
    ("SPAN", r"^IBC-\d dip tube \(in the tote\)", "hangs straight down in its tote from the bushing in the cap"),
    ("SPAN", r"^PV cable", "the solar panels' loose cables, on the ground and up the outside wall to their plugs; unplugged for travel"),
    ("SPAN", r"^Evap Flex Duct", "the cooler's loose duct outside; taken off for travel"),
]
WAITING = [     # real faults, not yet decided: printed on every run
    ("ELBOW", r"^P-03 -> X4 end-wall port, straight 3$|^X1 fill -> IBC-1 top cap, straight 2$|^DV-01 recycle -> IBC-3 top cap, straight 2$|^DV-02 waste -> IBC-4, straight 2$", "decision 121"),
    ("HUB", r"^P-03 -> X4 end-wall port, Rear panel", "decision 121"),
    ("ELBOW", r"^SV-01 -> DV-01 \(single filtered line\), straight 5$|^DV-02 waste -> IBC-4, straight 4$|^DV-02 feed -> F1 \(recycle\), straight 3$|^F3 -> SV-01 \(wall-mounted drop\), straight 2$", "decision 122"),
    ("HUB", r"^DV-02 waste -> IBC-4, SV-01 -> DV-01|^SV-01 -> DV-01 .*, Skid pipe P-clip", "decision 122"),
    ("ELBOW", r"^Filter F3 out port \(1/2in\), straight 1$|^P-01 -> ACC-01 \(in\), straight 3$|^Blue supply trunk -> spray bar / TAP-01 \(off-panel\), straight 1$"
              r"|^DV-01 recycle -> IBC-3 top cap, straight 9$|^Waste merge -> IBC-4 top cap, straight 6$|^IBC-3 dip tube -> .*, straight 1$|^IBC-4 dip tube -> .*, straight 11$", "decision 123"),
    ("HUB", r", (Filter F3 (cap|out port)|ACC-01 (in|out) port|3W-DV-01 (waste|recycle) male adapter .*|.*bushing \(2in MNPT x 1/2in FNPT\))$", "decision 123"),
    ("HUB", r", (BV-12 \(IBC-1 draw\)|Riser P-clip \(near-upper\)|Horizontal P-clip \(near-upper\)|Blue trunk rear-panel P-clip)$", "decision 124"),
]


def beyond(end, prev):
    """How far the hub of the real elbow whose socket holds this end of a pipe reaches along the pipe; 0 where no such elbow stands there."""
    for c, kind in cp.REAL_FITTINGS.items():
        size, d = cp.FITTING[kind][0], math.dist(c, end)
        j, h = ((size["J1"], size["H1"]) if kind == "street" else (size["J"], size["H"]))
        if abs(d - j) < 0.1 and dot(unit(sub(prev, end)), unit(sub(end, c))) > 0.999:
            return h - j
    return 0


def corners(line):
    """→ (points without repeats and without those in the middle of a straight, the length each corner's elbow or bend takes of its two straights, its angle).
    An elbow reaches from its center to the face of its hub."""
    v = []
    for p in line.pts:
        p = tuple(map(float, p))
        if not v or math.dist(p, v[-1]) > 1e-6:
            v.append(p)
    turn = lambda a, b, c: math.acos(max(-1, min(1, dot(unit(sub(b, a)), unit(sub(c, b))))))
    keep = [v[0]]
    for i in range(1, len(v) - 1):
        if turn(keep[-1], v[i], v[i + 1]) > 1e-3:
            keep.append(v[i])
    v = keep + v[-1:]
    a = [0, *(turn(*v[i - 1:i + 2]) for i in range(1, len(v) - 1)), 0]
    hub = t.PVC40_EL90_H["1/2"] if line.fitting == "elbow-half" else 0
    a_end = [beyond(v[0], v[1]), beyond(v[-1], v[-2])] if hub else [0, 0]
    return v, [a_end[0] if i == 0 else a_end[1] if i == len(a) - 1 else hub if hub and q > PIPE_LEAN else (line.bend or line.od) * math.tan(q / 2) for i, q in enumerate(a)], a


def bends(line, more):
    v, take, turn = corners(line)
    rigid = RIGID.search(line.reg)
    for i in range(1, len(v)):
        room, need = math.dist(v[i], v[i - 1]) + more.get((id(line), i), 0), take[i - 1] + take[i]
        if rigid and room < SLACK * need:
            yield "ELBOW", line.name, f"straight {i}", f"{room:.0f}mm between corners, its elbows take {need:.0f}mm"
        d = sorted(abs(q) for q in unit(sub(v[i], v[i - 1])))
        if rigid and d[1] > math.sin(PIPE_LEAN) and not (d[0] < 0.01 and abs(d[1] - d[2]) < 0.02):
            yield "SLANT", line.name, f"straight {i}", f"{math.degrees(math.asin(d[1])):.1f}° off an axis"
    least = t.CABLE_2_0_BEND if abs(line.od - 2 * t.CABLE_2_0_R) < 0.1 else line.bend or line.od
    for kind, _, at, _, _, *radius in (q for q in line.pieces() if q[0] == "bend" and not rigid):
        if radius[0] < 0.99 * least:
            yield kind.upper(), line.name, "", f"{radius[0]:.1f}mm radius at ({', '.join(f'{c:.0f}' for c in at)}), least {least:.1f}mm"


def on_through(lines):
    """Where one line goes on straight under the next one's name: → {(line, its straight there): the length the other adds}."""
    ends, more = [(q, corners(q)[0]) for q in lines if RIGID.search(q.reg)], {}
    for a, va in ends:
        for b, vb in ends:
            if a is not b and a.od == b.od and math.dist(va[-1], vb[0]) < 0.1 and dot(unit(sub(va[-1], va[-2])), unit(sub(vb[1], vb[0]))) > 0.999:
                more[id(a), len(va) - 1], more[id(b), 1] = math.dist(*vb[:2]), math.dist(*va[-2:])
    return more


def hubs(lines, solids, more):
    """The hubs of the 90° elbows, each in what it stands in: a part with a depth of more than 0.4mm all three ways."""
    names = {q.name for q in lines if any(k == id(q) for k, _ in more)}
    for line in lines:
        if line.fitting != "elbow-half":
            continue
        v, _, turn = corners(line)
        joined = [i for i in (1, len(v) - 1) if (id(line), i) in more]
        for i in range(1, len(v) - 1):
            if turn[i] < 1.4:
                continue
            worst = {}
            for w in (v[i - 1], v[i + 1]):
                hub = K.rod(v[i], unit(sub(w, v[i])), t.PVC90_SOCKET["M"] / 2, t.PVC90_SOCKET["H"])
                lo, hi = K.bounds(hub)
                for p, (a, b) in solids:
                    if p.line is not line and all(a[k] < hi[k] - 0.4 and b[k] > lo[k] + 0.4 for k in range(3)):
                        deep = max((min(q - o for o, q in zip(*c)) for c in K.shared(hub, p.solid)), default=0)
                        worst[p.name] = max(deep, worst.get(p.name, 0))
            for name, deep in worst.items():
                if deep > 0.4 and not (name in names and {i, i + 1} & set(joined)):
                    yield "HUB", line.name, name, f"{deep:.1f}mm into it, elbow at ({', '.join(f'{c:.0f}' for c in v[i])})"


def tee_at(p, tees):
    return next((q for q in tees if math.dist(p, q[1]) <= t.TEE40_HALF["HALF"] + 0.5), None)


def at_tees(line, tees):
    v, take, _ = corners(line)
    for end, prev in ((0, 1), (-1, -2)):
        tee = tee_at(v[end], tees)
        if not tee:
            continue
        name, at, branch, along = tee
        room, u = math.dist(at, v[prev]), unit(sub(v[prev], at))
        port = t.TEE40_HALF["HALF"] if abs(dot(u, along)) > 0.999 else t.TEE40_HALF["H"] if dot(u, branch) > 0.999 else None
        if port is None:
            yield "TEE", line.name, name, "enters it off its ports"
        elif room < SLACK * (port + take[prev]):
            yield "TEE", line.name, name, f"elbow {room:.0f}mm from its center, needs {port + take[prev]:.0f}mm"


def at_valves(lines, tees, valves):
    for name, at, flow in valves:
        spots = []
        for line in lines:
            v, take, _ = corners(line)
            for i in range(1, len(v)):
                u = unit(sub(v[i], v[i - 1]))
                s = dot(sub(at, v[i - 1]), u)
                if abs(dot(u, flow)) > 0.999 and 0 <= s <= math.dist(v[i], v[i - 1]) and math.dist(go(v[i - 1], u, s), at) < 0.5:
                    spots.append((line, v, take, i))
        if not spots:
            yield "VALVE", name, "", "not on a straight pipe that runs its way"
        for line, v, take, i in spots[:1]:
            for k in (i - 1, i):
                tee = tee_at(v[k], tees) if k in (0, len(v) - 1) else None
                need = t.CV_SMC685["L"] / 2 + take[k] + (t.TEE40_HALF["HALF"] if tee else 0)
                if math.dist(at, v[k]) < SLACK * need:
                    yield "VALVE", name, tee[0] if tee else "elbow", f"{math.dist(at, v[k]):.0f}mm from it, needs {need:.0f}mm"


def straights(lines):
    """[(line, start, end)] of the straights as drawn, between their bends."""
    return [(q, a, b) for q in lines for kind, a, b, *_ in q.pieces() if kind == "leg"]


def held(clip, legs):
    """True where a straight runs through the clip from side to side and, in a loop clamp, down the middle of the loop."""
    lo, hi = K.bounds(clip.solid)
    for line, a, b in legs:
        if any(max(a[i], b[i]) < lo[i] or min(a[i], b[i]) > hi[i] for i in range(3)):
            continue
        d = unit(sub(b, a))
        inside = [(max(p, 0), min(q, math.dist(a, b))) for p, q in K.along(clip.solid, a, d, math.dist(a, b))]
        if not inside:
            continue
        p, q = max(inside, key=lambda s: s[1] - s[0])
        if q - p < 0.9 * min(h - w for w, h in zip(lo, hi)):
            continue
        if clip.reg.startswith("conduit"):
            return True
        mid, u = go(a, d, (p + q) / 2), unit(cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
        w, r = cross(d, u), clamp_radius(line.od)
        rays = [K.along(clip.solid, mid, go(go((0, 0, 0), u, math.cos(math.radians(k))), w, math.sin(math.radians(k))), 200) for k in range(0, 360, 45)]
        if sum(bool(s) and abs(s[0][1] - r) < 0.5 for s in rays) >= 5:
            return True
    return False


def spans(legs, solids):
    """The longest stretch of each straight that nothing touches, or comes within GAP of."""
    for line, a, b in legs:
        n, d = math.dist(a, b), unit(sub(b, a))
        if n <= SPAN:
            continue
        r = line.od / 2 + GAP
        near = K.rod(a, d, r, n)
        lo, hi = K.bounds(near)
        ends = [(0, 0), (n, n)]
        for body, (p, q) in solids:
            if all(p[i] < hi[i] and q[i] > lo[i] for i in range(3)):
                for u, v in K.shared(near, body):
                    s = [dot(sub(c, a), d) for c in ((x, y, z) for x in (u[0], v[0]) for y in (u[1], v[1]) for z in (u[2], v[2]))]
                    ends.append((min(s), max(s)))
        at, free, where = 0, 0, 0
        for p, q in sorted(ends):
            if p - at > free:
                free, where = p - at, at
            at = max(at, q)
        if free > SPAN:
            yield "SPAN", line.name, "", f"{free:.0f}mm free from ({', '.join(f'{c:.0f}' for c in go(a, d, where))})"


def everything():
    """→ (the container's parts, its lines)."""
    parts = [p for comp in C.components() for p in C.part_of(comp)[0] if p.tag != "half"]
    lines = list({id(p.line): p.line for p in parts if p.line}.values())
    return parts, lines


def faults(parts, lines, tees, valves):
    legs, more = straights(lines), on_through(lines)
    out = [q for line in lines for q in (*bends(line, more), *at_tees(line, tees))]
    out += at_valves(lines, tees, valves)
    out += [("CLIP", p.name, "", "no line through its middle, at ({:.0f}, {:.0f}, {:.0f})".format(*((a + b) / 2 for a, b in zip(*K.bounds(p.solid))))) for p in parts if CLIPS.search(p.reg) and not held(p, legs)]
    solids = [(p.solid, K.bounds(p.solid)) for p in parts if not p.line and not NO_MATERIAL.search(p.name) and "stripe" not in p.name and "jumper" not in p.name]
    whole = [(p, K.bounds(p.solid)) for p in parts if not NO_MATERIAL.search(p.name) and "stripe" not in p.name]
    return out + list(spans(legs, solids)) + list(hubs(lines, whole, more))


def why(row, table):
    return next((w for kind, a, w in table if kind == row[0] and re.search(a, f"{row[1]}, {row[2]}" if row[2] else row[1])), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    parts, lines = everything()
    count = {"NEW": 0, "waiting": 0, "explained": 0}
    for r in sorted(set(faults(parts, lines, [*water_kit_def.TEES, water_routes.TEE], water_kit_def.CHECK_VALVES))):
        wait, known = why(r, WAITING), why(r, KNOWN)
        state = "waiting" if wait else "explained" if known else "NEW"
        count[state] += 1
        if a.all or state != "explained":
            print(f"  {state:9s} {r[0]:5s} {r[1]:.70s}{', ' + r[2] if r[2] else ''}: {r[3]}{' — ' + (wait or known) if wait or known else ''}")
    print(f"{len(lines)} lines, {len(straights(lines)):,} straights, {sum(bool(CLIPS.search(p.reg)) for p in parts)} clips: "
          f"{count['NEW']} new fault(s), {count['waiting']} waiting for a decision, {count['explained']} explained")
    sys.exit(bool(count["NEW"]))


if __name__ == "__main__":
    main()
