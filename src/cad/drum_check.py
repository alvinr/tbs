#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_check.py — what the drum definition can prove about itself: valid solids, fastener counts against the parts
registry, rivet grip and thread engagement measured in the solids, parts that overlap, and weights.

    python drum_check.py
"""
import collections
import itertools
import re
import time
from concurrent.futures import ProcessPoolExecutor

import drum_def as D
import kernel as K

# fastener pattern → the words that state its count in the registry spec
COUNTS = {"Cap → stub flange": r"(\d+) through the top cap", "Bottom cap → stub": r"(\d+) through the bottom cap", "Bearing ring → mount plate": r"F2, (\d+) used",
          "Bearing collar → mount plate": r"F3, (\d+) used", "End retainer": r"(\d+) used", "Stile plug lock": r"(\d+) used", "Handle → stile": r"(\d+) used",
          "Shell → rim angle": r"shell→cap lap rivets \(.*?= (\d+)", "Rim angle → cap": r"15 per cap at 120mm = (\d+)|per cap = (\d+)", "Channel → shell": r"per channel = (\d+)",
          "Mullion → housing panel": r"17 per mullion at 120mm = (\d+)", "Brush holder → shell": r"and (\d+) fastening", "Housing panel → rivet ring": r"HOUSING, (\d+)",
          "L-clip → mullion": r"per clip = (\d+)", "L-clip → tie": r"(\d+) used", "Mullion tie → cage rail": r"per tie = (\d+)"}


def counts(js):
    import parts
    spec = {p.key: p.spec for p in parts.PARTS if p.system == "lightlock"}
    n = collections.Counter(j.name for j in js)
    reg = {j.name: j.reg for j in js}
    print("\nFASTENERS (definition vs registry)")
    for name, k in n.items():
        m = re.search(COUNTS[name], spec[reg[name]]) if name in COUNTS else None
        want = int(next(g for g in m.groups() if g)) if m else None
        print(f"  {'ok  ' if want == k else '    ' if want is None else 'DIFF'} {k:3d}  registry {want if want is not None else '-':>4}  {name}  ({reg[name]})")


def grips(parts, js):
    """Measured on the undrilled solids along each fastener's axis."""
    by = {p.key: p for p in parts}
    seen = {}
    for j in js:
        c, bad = j.cat, []
        last = max(b for k in j.through for a, b in K.along(by[k].blank, D.move(j.at, j.d, -0.5), j.d, j.grip + 5) if a < j.grip + 1) - 0.5 + j.washer
        if abs(last - j.grip) > 0.2:                       # a flat flange on a curved wall is off by this much
            bad.append(f"definition says {j.grip:.2f}mm")
        if c["kind"] == "rivet":
            lo, hi = c["grip"]
            text = f"stack {last:.1f}mm, rivet takes {lo:.2f}-{hi:.2f}mm"
            if not lo - 0.05 <= last <= hi + 0.05:
                bad.append("OUT OF RANGE")
        elif c["kind"] == "set":
            text = f"{last:.2f}mm of thread in the wall, {c['L'] - last:.2f}mm into the plug"
        elif not j.into:
            tip = c["L"] - last - sum(D.thick(q) for q in (*j.under, *j.back))
            text = f"stack {last:.1f}mm, tip {tip:.1f}mm past its nut"
            if tip < 1.5 * D.PITCH[c["d"]]:
                bad.append("TIP SHORT")
        else:
            start = last + (D.CATALOG[j.nut]["flange_t"] if j.nut else 0)
            a, b = next((a, b) for a, b in K.along(by[j.into].blank, D.move(j.at, j.d, start - 0.5), j.d, 60) if b > 0.6)
            room = b - 0.5
            deep = D.CATALOG[j.nut]["set_L"] if j.nut else min(room, j.tap or room)
            got = c["L"] - start
            text = f"tip {got:.2f}mm past the joint face, {min(got, deep):.2f}mm of thread = {min(got, deep) / c['d']:.2f}d"
            if min(got, deep) < c["d"]:
                bad.append("UNDER 1d")
            if not j.nut and got > deep:
                bad.append("SCREW BOTTOMS" if j.tap else f"tip {got - deep:.2f}mm PROUD")
        seen.setdefault((j.name, j.spec, text, "; ".join(bad)), []).append(j)
    print("\nGRIP AND THREAD (measured in the solids)")
    for (name, spec, text, bad), q in seen.items():
        print(f"  {'CHECK' if bad else 'ok   '} {len(q):3d}× {name} ({spec}): {text}{'  <-- ' + bad if bad else ''}")


def clashes(parts, js, turn=0):
    """Overlapping solids. A tapped hole is its tap-drill size, so a screw always overlaps the thread it is in."""
    items = [(p.name, p.key, p.moves, p.solid, ()) for p in parts]
    items += [(f"{j.name} fastener", None, j.moves, j.solid, (j.into, *(j.through if j.cat["kind"] == "set" else ()))) for j in js]
    items = [(n, k, m, K.spin(s, turn) if m and turn else s, own) for n, k, m, s, own in items]
    box = [K.bounds(i[3]) for i in items]
    out = collections.defaultdict(list)
    for a, b in itertools.combinations(range(len(items)), 2):
        (na, ka, ma, sa, oa), (nb, kb, mb, sb, ob) = items[a], items[b]
        if turn and ma == mb or ka in ob or kb in oa:
            continue
        if any(box[a][0][i] > box[b][1][i] - 0.01 or box[b][0][i] > box[a][1][i] - 0.01 for i in range(3)):
            continue
        v = K.overlap(sa, sb)
        if v > 1:
            out[re.sub(r" ?\(.*?\)| \d+", "", na), re.sub(r" ?\(.*?\)| \d+", "", nb)].append(v)
    return out


def pose(turn):
    parts, js = D.build()
    hard, soft = [], []
    for (a, b), v in sorted(clashes(parts, js, turn).items()):
        why = next((w for m, w in D.MEANT if re.search(m, f"{a}/{b}")), None)
        (soft if why else hard).append(f"  {len(v):3d}× {a} / {b}: {max(v):.0f}" + (f"   ({why})" if why else ""))
    return "\n".join([f"\nOVERLAPS between rigid parts, drum turned {turn}° (largest, mm³)", *(hard or ["  none"]), "CONTACTS the design intends", *soft])


def weights(parts, js):
    print("\nWEIGHT")
    for moves, label in ((True, "drum (turns)"), (False, "housing + hubs (fixed)")):
        kg = collections.Counter()
        for p in parts:
            if p.moves == moves and p.mat and p.make != "context":
                kg[re.sub(r" ?\(.*?\)| \d+", "", p.name)] += K.volume(p.solid) * 1e-9 * D.RHO[p.mat]
        print(f"  {label}: {sum(kg.values()):.1f}kg   " + ", ".join(f"{n} {w:.1f}" for n, w in kg.most_common(8)))
    import generate_weight_analysis as w
    a, b = w._lighttrap_weight()
    print(f"  today's weight report: drum {a:.1f}kg, housing {b:.1f}kg")


def main():
    t0 = time.time()
    parts, js = D.build()
    bad = [p.key for p in parts if not K.valid(p.solid)] + [j.name for j in js if not K.valid(j.solid)]
    print(f"{len(parts)} parts, {len(js)} fasteners, built in {time.time() - t0:.1f}s; invalid solids: {bad or 'none'}")
    counts(js)
    grips(parts, js)
    with ProcessPoolExecutor(2) as pool:
        for text in pool.map(pose, (0, 180)):
            print(text)
    weights(parts, js)
    print(f"\n{time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
