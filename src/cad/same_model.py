#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""same_model.py — does a 3D model built from definitions alone match the one its old SketchUp script gives, with the definitions swapped in?

    python same_model.py walkway                             # exit 1 on a difference that ACCEPTED does not explain

Compares every part (component, tags, name, registry key, box, volume, color), every scene and every label. Kept until the old scripts go.
"""
import importlib
import math
import re
import sys
from collections import Counter

import kernel as K
import models as M
import viewer as V

NEAR = 0.1                                                    # mm
# model: [(what, a pattern in the difference, why it is right)]
ACCEPTED = {"walkway": [("only old", r"IBC Corridor Frame.*(Bar cleat packer|Weld W3)", "the old set-in left these floating where it leaves the retaining bars out"),
                        ("moved", r"Beam lock screw, corner plate", "the old set-in hung the near one on the bracket catalog's tag"),
                        ("label", r"TRANSITION PLATE", "its sizes are rounded"),
                        ("look", r"Processing Tray: ", "the old set-in gave the whole tray the color of the plastic shims"),
                        ("look", r"lip screw", "the old set-in made these screws see-through with the rail")]}


def facts(p):
    lo, hi = K.bounds(p["solid"])
    return {"name": p["name"], "top": p["top"], "tags": tuple(p["tags"]), "comp": p["comp"], "box": (*lo, *hi), "v": K.volume(p["solid"]), "look": (tuple(p["rgb"]), round(p["alpha"], 2))}


def parts(old, new):
    out, left = [], [facts(p) for p in new]
    for a in (facts(p) for p in old if p["solid"] is not None):
        off = lambda b: max(map(abs, map(float.__sub__, map(float, a["box"]), map(float, b["box"]))))          # noqa: B023, E731
        fit = [b for b in left if off(b) <= NEAR and abs(a["v"] - b["v"]) <= max(5, 0.002 * a["v"])]
        if not fit:
            out.append(("only old", f'{a["top"]}: {a["name"]} at {[round(v, 1) for v in a["box"]]}'))
            continue
        b = min(fit, key=lambda b: (b["top"] != a["top"], b["name"] != a["name"], b["look"] != a["look"]))     # noqa: B023
        left.remove(b)
        if (a["top"], a["tags"]) != (b["top"], b["tags"]):
            out.append(("moved", f'{a["name"]}: {a["top"]} → {b["top"]}'))
        for what in ("comp", "look"):
            if a[what] != b[what]:
                out.append((what, f'{b["top"]}: {b["name"]}: {a[what]} → {b[what]}'))
        if a["name"] != b["name"] and "arrow" not in a["name"]:
            out.append(("name", f'{a["name"]} → {b["name"]}'))
    return out + [("only new", f'{b["top"]}: {b["name"]} at {[round(v, 1) for v in b["box"]]}') for b in left]


def scenes(old, new):
    out = [("scene", f"{n} in one model only") for n in old.keys() ^ new.keys()]
    if [*old] != [*new]:
        out.append(("scene", f"order {[*old]} → {[*new]}"))
    for n in old.keys() & new.keys():
        a, b = old[n], new[n]
        for k in a.keys() | b.keys():
            if k in ("eye", "at"):
                if k == "eye" and a.get("fit") == b.get("fit") == "all":      # the viewer sets the distance and the middle itself: only the direction counts
                    ways = [[(q - w) / math.dist(s["eye"], s["at"]) for q, w in zip(s["eye"], s["at"])] for s in (a, b)]
                    if math.dist(*ways) > 0.001:
                        out.append(("scene", f"{n}: seen from {ways[0]} → {ways[1]}"))
                elif a.get("fit") != "all" and math.dist(a[k], b[k]) > 1:
                    out.append(("scene", f"{n}: {k} {a[k]} → {b[k]}"))
            elif (sorted(a[k]) != sorted(b[k])) if k == "on" else a.get(k) != b.get(k):
                out.append(("scene", f"{n}: {k} {a.get(k)} → {b.get(k)}"))
    return out


def labels(old, new):
    out = []
    for a, b in zip(old, new):
        if a[6:] != b[6:]:
            out.append(("label", f"{a[6:8]} → {b[6:8]}"))
        if math.dist(a[:3], b[:3]) > 1 or math.dist(a[3:6], b[3:6]) > 1:
            out.append(("label", f"{b[6]!r} stands {math.dist(a[:3], b[:3]):.1f}mm from its old point"))
    return out + ([("label", f"{len(old)} → {len(new)}")] if len(old) != len(new) else [])


def main():
    name = sys.argv[1]
    old = V.swapped(name, V.SPECIAL[name]() if name in V.SPECIAL else M.load(name))        # first: the recorder must be in place before a builder draws
    new = importlib.import_module(V.WEB[name]).model()
    diff = parts(old[0], new[0]) + scenes(old[2], new[2]) + labels(old[3], new[3])
    if [n["dc"] for n in old[1] if n["dc"]] != [n["dc"] for n in new[1] if n["dc"]]:
        diff.append(("motion", "the click motions differ"))
    why = lambda d: next((q[2] for q in ACCEPTED.get(name, ()) if re.fullmatch(q[0], d[0]) and re.search(q[1], d[1])), None)     # noqa: E731
    odd = [d for d in diff if not why(d)]
    for d, n in Counter(odd).most_common(60):
        print("  ", f"{n}×" if n > 1 else "", *d)
    known = {}
    for d in diff:
        if why(d):
            known[why(d)] = known.get(why(d), 0) + 1
    print(f"{name}: {len(old[0])} parts from the old script, {len(new[0])} from definitions; {len(new[2])} scenes, {len(new[3])} labels; {len(odd)} unexplained difference(s)")
    for w, n in known.items():
        print(f"   known, {n}: {w}")
    sys.exit(bool(odd))


if __name__ == "__main__":
    main()
