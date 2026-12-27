#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""lighttrap_b3d.py — the light-trap model as build123d solids with its motion, from the unmodified generator (PoC).

    python lighttrap_b3d.py --out DIR      # build, compare with the SketchUp Ruby, export STEP at both ends of the swing
"""
import argparse
import os
import re
import time
from collections import Counter, defaultdict

import assembly as A
import backend as B
import ruby_tree as R

# The generator's own post-build Ruby: seals erased from the swing, and sub-parts moved to hideable tags.
ERASED = re.compile(r"EPDM seal left|EPDM seal right|EPDM seal bottom L$|EPDM seal bottom R$|EPDM seal top$")


def _tag(node, name):
    if node["defn"] == "Panel Swing":
        if re.search(r"corner|near \(swing|EPDM|Bay wall|mount band", name):
            return "Panel skin"
        if "Fan B" in name:
            return "Fan B"
        if re.search("C-shell|Housing arc", name):
            return "Drum shell"
    if "ply" in name and "mount band" not in name and "apron" not in name.lower():
        return "Plywood"
    return node["tag"]


def build():
    """→ (ruby, nodes, parts); each part gains node, comp, tag."""
    B.install()
    import generate_lighttrap_model as lt
    B.install_lighttrap(lt)
    ruby = lt.generate_ruby()
    nodes, unmarked = R.read(ruby)
    if unmarked:
        raise RuntimeError(f"Ruby groups with no solid: {unmarked}")
    parts = []
    for k, n in enumerate(nodes):
        for i in n["parts"]:
            p = B.PARTS[i]
            if n["defn"] == "Panel Swing" and ERASED.search(p["name"]):
                continue
            parts.append(dict(p, id=i, node=k, comp=n["name"], tag=_tag(n, p["name"])))
    return ruby, nodes, parts


def check(ruby, nodes, parts):
    import rb_geometry
    by = defaultdict(list)
    for g in rb_geometry.read(B.MARK.sub("", ruby))["g"]:
        if not (g["p"] == "Panel Swing" and ERASED.search(g["n"])):
            by[(g["p"], g["n"])].append(g)
    cause, odd, nomatch = Counter(), [], []
    loc = {k: A.location(A.world(nodes, k)) for k in range(len(nodes))}
    for p in parts:
        if p["solid"] is None:
            continue
        bb = p["solid"].moved(loc[p["node"]]).bounding_box()
        q = tuple(bb.min) + tuple(bb.max)
        cand = by.get((p["comp"], p["name"]))
        if not cand:
            nomatch.append(p["name"])
            continue
        dev = [max(abs(a - b) for a, b in zip(q, g["mn"] + g["mx"])) for g in cand]
        k = dev.index(min(dev))
        cand.pop(k)
        why = ("same within 0.01mm" if dev[k] <= 0.01 else "hexagon read as its circumcircle" if p["hex"]
               else "reader pads both ways" if p["kind"] in ("ruby_tri", "ruby_sphere", "tilted_slab")
               else "16-gon vs true circle" if p["kind"] in ("ruby_pipe", "_ruby_rod") and dev[k] < 0.4
               else "48-segment arc vs true arc" if p["kind"] == "ruby_arc_wall" and dev[k] < 0.5
               else "16-gon vs true circle" if p["kind"] == "ruby_cylinder" and dev[k] < 0.2 else "UNEXPLAINED")
        cause[why] += 1
        if why == "UNEXPLAINED":
            odd.append((round(dev[k], 2), p["kind"], p["comp"], p["name"]))
    return cause, sorted(odd, reverse=True), nomatch, [k for k, v in by.items() for _ in v]


def posed(nodes, parts, state):
    """The assembly at a motion state, as a labeled build123d tree; hidden parts are left out."""
    from build123d import Compound, Location
    comps = defaultdict(list)
    loc, shown = {}, {}
    for k, n in enumerate(nodes):
        T, rot = n["T"], R.evaluate(nodes, k, "rotz", state)
        L = Location([T[i][3] for i in range(3)], (0, 0, 1), rot) if rot is not None else A.location(T)
        p = n["parent"]
        loc[k] = loc[p] * L if p is not None else L
        shown[k] = (p is None or shown[p]) and not R.evaluate(nodes, k, "hidden", state)
    for p in parts:
        k = p["node"]
        if p["solid"] is None or not shown[k] or p["tag"] == "Drum Revolve":
            continue
        s = p["solid"].moved(loc[k] * A.location(nodes[k]["shift"]))
        s.label, s.color = p["name"], B.color_of(p)
        comps[p["comp"]].append(s)
    return Compound(label="TBS-001 Light Trap", children=[Compound(label=c, children=v) for c, v in comps.items()])


def main():
    from build123d import export_step
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t = time.time()
    ruby, nodes, parts = build()
    print(f"build: {len(parts)} parts in {len(nodes)} nodes, {time.time() - t:.1f}s")
    open(os.path.join(a.out, "lighttrap-from-b3d-run.rb"), "w").write(B.MARK.sub("", ruby))
    print("kernel failures:", [(p["name"], p["error"]) for p in parts if p["solid"] is None])
    print("invalid solids:", [p["name"] for p in parts if p["solid"] is not None and not p["solid"].is_valid])
    cause, odd, nomatch, left = check(ruby, nodes, parts)
    print("placement vs SketchUp Ruby:", dict(cause))
    print("unexplained:", odd[:12], "\nno box to compare:", nomatch[:8], "\nRuby parts left over:", left[:8])
    for k, attr, stops in A.motions(nodes):
        print("motion:", nodes[k]["name"], attr, stops, nodes[k]["dc"].get("_rotz_formula", "(drives its children)"))
    for label, swing in (("deployed", 0.0), ("transport", 1.0)):
        st = {("PanelSwing", "swing"): swing, ("CargoDoors", "shut"): 0.0, ("DrumRevolve", "pos"): 0.0}
        t = time.time()
        f = os.path.join(a.out, f"lighttrap-{label}.step")
        tree = posed(nodes, parts, st)
        export_step(tree, f)
        print(f"{f}: {len(tree.solids())} solids, {os.path.getsize(f) / 1e6:.1f} MB, {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
