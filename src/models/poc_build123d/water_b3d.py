#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_b3d.py — the water model as build123d solids, from the unmodified SketchUp generators (PoC).

    python water_b3d.py --out DIR [--check] [--glb] [--step]
"""
import argparse
import json
import os
import re
import sys
import time

import backend as B

PLY = re.compile(r"\(\d+mm( exterior)? ply|ply offcut|ply shirt|Shirt-to-panel spacer block|Pump-run support board|backing spine")
PERIM = re.compile(r"^(Cantilever (Near|Far)|Left cantilever|Left floor-anchor|Walkway (Near|Left))")
FAR = re.compile(r"^Walkway Far")               # these three mirror water.rb's own post-build Ruby


def build():
    """→ (ruby, kept parts): each kept part gains `comp` and `tag`."""
    B.install()
    import generate_pinhole_water_panel as pw
    ruby = pw.build()
    kept = []
    for comp, tag, ids in B.COMPONENTS:
        for i in ids:
            p = dict(B.PARTS[i], comp=comp, id=i)
            if FAR.search(p["name"]):
                continue
            p["tag"] = "Plywood" if PLY.search(p["name"]) else "Walkway Perimeter" if PERIM.search(p["name"]) else tag
            kept.append(p)
    return ruby, kept, pw


def tree(parts):
    from build123d import Compound
    comps = {}
    for p in parts:
        if p["solid"] is None:
            continue
        s = p["solid"]
        s.label, s.color = p["name"], B.color_of(p)
        comps.setdefault(p["comp"], []).append(s)
    return Compound(label="TBS-001 Water Model", children=[Compound(label=c, children=ss) for c, ss in comps.items()])


def check(ruby, parts, out):
    """Part-for-part comparison with the SketchUp Ruby: same groups, same world boxes, valid closed solids."""
    import rb_geometry
    clean = B.MARK.sub("", ruby)
    sk = [g for g in rb_geometry.read(clean)["g"] if not FAR.search(g["n"])]
    from collections import Counter, defaultdict
    by = defaultdict(list)
    for g in sk:
        by[(g["p"], g["n"])].append(g)
    devs, missing, bad = [], [], []
    for p in parts:
        if p["solid"] is None:
            bad.append((p["name"], p["kind"], p["error"]))
            continue
        bb = p["solid"].bounding_box()
        mn, mx = tuple(bb.min), tuple(bb.max)
        cand = by.get((p["comp"], p["name"]))
        if not cand:
            missing.append(p["name"])
            continue
        dev = [max(abs(a - b) for a, b in zip(mn + mx, g["mn"] + g["mx"])) for g in cand]
        k = dev.index(min(dev))
        why = ("hexagon read as its circumcircle" if p["hex"] else "reader pads both ways" if p["kind"] in ("ruby_tri", "ruby_sphere")
               else "16-gon vs true circle" if p["kind"] == "ruby_pipe" and dev[k] < 0.2 else "UNEXPLAINED")
        devs.append((dev[k], why, p["name"]))
        cand.pop(k)
    left = [k for k, v in by.items() for _ in v]
    invalid = [(p["name"], p["kind"]) for p in parts if p["solid"] is not None and not p["solid"].is_valid]
    negv = [p["name"] for p in parts if p["solid"] is not None and p["solid"].volume <= 0]
    devs.sort(reverse=True)
    rep = {"groups_in_ruby": clean.count(".add_group\n"), "sketchup_leaves": len(sk), "b3d_parts": len(parts),
           "kernel_failures": bad, "no_ruby_match": missing, "ruby_without_solid": sorted({f"{a} / {b}" for a, b in left}),
           "invalid": invalid, "non_positive_volume": negv,
           "dev_over_0.01mm": sum(x[0] > 0.01 for x in devs), "dev_by_cause": dict(Counter(x[1] for x in devs if x[0] > 0.01)), "worst": devs[:25]}
    json.dump(rep, open(os.path.join(out, "check.json"), "w"), indent=1, default=str)
    return rep, clean


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    for f in ("check", "glb", "step"):
        ap.add_argument(f"--{f}", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t = time.time()
    ruby, parts, pw = build()
    print(f"build: {len(parts)} parts in {time.time() - t:.1f}s", flush=True)
    if a.check:
        t = time.time()
        rep, clean = check(ruby, parts, a.out)
        open(os.path.join(a.out, "water-from-b3d-run.rb"), "w").write(clean)
        for k, v in rep.items():
            print(f"  {k}: {len(v) if isinstance(v, list) else v}" + (f"  {v[:8]}" if isinstance(v, list) and v else ""))
        print(f"check: {time.time() - t:.1f}s", flush=True)
    if a.step:
        from build123d import export_step
        t = time.time()
        f = os.path.join(a.out, "water.step")
        export_step(tree(parts), f)
        print(f"step: {time.time() - t:.1f}s  {os.path.getsize(f) / 1e6:.1f} MB", flush=True)
    if a.glb:
        from build123d import export_gltf
        t = time.time()
        f = os.path.join(a.out, "water.glb")
        export_gltf(tree(parts), f, binary=True, linear_deflection=0.5, angular_deflection=0.35)
        print(f"glb: {time.time() - t:.1f}s  {os.path.getsize(f) / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    main()
