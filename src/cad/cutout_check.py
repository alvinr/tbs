# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""cutout_check.py — every window, slot or notch in a made part needs its two sizes and one corner located from an edge or a datum, on a black and
white sheet. Round holes are hole_check.py's. Also the made parts whose overall size stands on no black and white sheet.

    python src/cad/cutout_check.py [system …] [--jobs N]

A list to judge by eye: a size counts when a dimension runs from edge to edge of the cut-out, or its two numbers stand in the sheet's words as
"W×H"; a corner when a dimension or a table reaches one of its edges. A sheet that draws a part flat, away from its place in the container, is
matched by the words only. A part drawn in two poses (the spray bar tipped with the tray's fall) is one part, judged in the pose that is dimensioned best. Only a run of all systems (8 minutes) judges a part
against every sheet that shows it; with a system named, against that system's sheets alone (up to 2.5 minutes).
"""
import argparse
import importlib
import re
from concurrent.futures import ProcessPoolExecutor

import container_all  # noqa: F401 — first: it sets the path to the constants
import hole_check
import kernel as K
import matplotlib.pyplot as plt
import numpy as np
import shop_sheets
import sheet as S
import sheets
from PIL import Image, ImageDraw
from scipy import ndimage

SYSTEMS = "disc drum electrical film ibc panel shelf spray vent walkway water waterpanel".split()
KNOWN = {}
GRID, LEAST, FULL, NEAR = 1200, 3.0, 0.8, 0.3               # cells along a part's long side · the smallest cut-out side looked at · how much of its box a notch fills · mm
SAME = 1e-8                                                # turning a solid changes its volume, surface and moments by 1e-10 of themselves at most


def key_of(p):
    lo, hi = K.bounds(p.solid)
    return p.reg, tuple(sorted(round(b - a, 1) for a, b in zip(lo, hi))), round(K.volume(p.solid) / 50)


def cutouts(p):
    """[(axis it goes through, kind, box ((a0, a1), (b0, b1)) in the two other axes)] of a flat part."""
    lo, hi = K.bounds(p.solid)
    size = [b - a for a, b in zip(lo, hi)]
    n = min(range(3), key=size.__getitem__)
    if size[n] > 45 or size[n] > 0.35 * sorted(size)[1]:
        return []
    h, v = (k for k in range(3) if k != n)
    out, round_ = [], [(c[h], c[v], r) for c, r in K.holes(p.solid, n)]
    for loops in K.slice(p.solid, n, (lo[n] + hi[n]) / 2, h, v):
        for q in loops[1:]:
            q = np.array(q)
            (a, b), (c, d) = q.min(0), q.max(0)
            dot = abs(c - a - d + b) < 0.4 and abs(np.hypot(*(q - [(a + c) / 2, (b + d) / 2]).T) - (c - a) / 2).max() < 0.3
            if not dot and not any(abs((a + c) / 2 - x) < 0.2 and abs((b + d) / 2 - y) < 0.2 and abs((c - a) / 2 - r) < 0.2 for x, y, r in round_) and min(c - a, d - b) > LEAST:
                out.append((n, "window", ((a, c), (b, d))))
        q = np.array(loops[0])
        (a, b), (c, d) = q.min(0), q.max(0)
        k = GRID / max(c - a, d - b)
        im = Image.new("L", (int((c - a) * k) + 1, int((d - b) * k) + 1), 0)
        ImageDraw.Draw(im).polygon([((x - a) * k, (y - b) * k) for x, y in q], fill=1, outline=1)
        lab, m = ndimage.label(np.asarray(im) == 0)
        near = lambda g, u: float(min(q[:, u], key=lambda e: abs(e - g)))
        for i, sl in enumerate(ndimage.find_objects(lab)):
            box = [((s.start - 1) / k + o, s.stop / k + o) for s, o in ((sl[1], a), (sl[0], b))]
            if min(e - s for s, e in box) > LEAST and (lab[sl] == i + 1).mean() > FULL:
                out.append((n, "notch", tuple((near(s, u), near(e, u)) for u, (s, e) in enumerate(box))))
    bore = [{round(2 * q, 1) for _, q in K.holes(p.solid, u)} for u in (h, v)]           # a screw hole drilled into an edge, cut along its length
    return [q for q in out if round(q[2][1][1] - q[2][1][0], 1) not in bore[0] and round(q[2][0][1] - q[2][0][0], 1) not in bore[1]]


def read(job):
    system, png = job
    S.Sheet.SHORTEN = False
    s = importlib.import_module(system + "_sheets").SHEETS[png]()
    n = png.removesuffix(".png")
    shows, see, cut = {}, S.View.see, S.View.cut
    dims = []
    for v in s.views:
        mono = n in shop_sheets.SHOP or bool(v.shop)
        for d in s.dims:
            if d[0][0] == id(v):
                w = d[0][1]
                axis, o, sg, z = (v.look[0], v.x, v.sx, v.x0) if w == "h" else (v.look[2], v.y, v.sz, v.z0)
                dims.append((mono, axis, *sorted(z + (e - o) / v.k / sg for e in d[1:3])))
    parts = {}
    for p in s.parts:
        if p.make == "made" and p.solid is not None:
            k = key_of(p)
            if k not in KNOWN:
                KNOWN[k] = cutouts(p), sum(len(K.holes(p.solid, u)) for u in range(3)), K.shape_of(p.solid)
            parts.setdefault(k, (p.key, p.name, K.bounds(p.solid), *KNOWN[k]))
    given = {k: [float(q) for q in vals] for k, vals in s.given.items() if isinstance(k[0], str)}
    s.finish()
    words = " ".join(sheets.words(s.fig)).replace("\n", " ")
    plt.close(s.fig)
    return system, n, parts, dims, given, words


def poses(parts):
    """[[key_of, …]]: the entries that are one part in different poses."""
    out = []
    for k, p in parts.items():
        same = next((g for g in out if g[0][0] == k[0] and all(abs(a - b) <= SAME * a for a, b in zip(parts[g[0]][5], p[5]))), None)
        same.append(k) if same else out.append([k])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("systems", nargs="*")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    jobs = [(q, p) for q in a.systems or SYSTEMS for p in importlib.import_module(q + "_sheets").SHEETS]
    with ProcessPoolExecutor(a.jobs) as ex:
        got = list(ex.map(read, jobs, chunksize=1))
    mine, parts = got, {}
    for g in got:
        for k, p in g[2].items():
            parts.setdefault(k, p)
    num = lambda q: {f"{q:.0f}", f"{q:.1f}".removesuffix(".0")}
    shapes = sorted(poses(parts), key=lambda g: parts[g[0]][1])

    def cut_lines(k):
        (key, name, _, cuts, _, _), out = parts[k], []
        for n, kind, box in cuts:
            axes, size, place = [q for q in range(3) if q != n], [], []
            for (_, png, shown, dims, given, said) in mine:
                if k not in shown:
                    continue
                mark = "" if png in shop_sheets.SHOP else " (color)"
                for u, (s, e) in zip(axes, box):
                    if any(abs(f - g) < NEAR for f in given.get((key, u), ()) for g in (s, e)):
                        place.append(f"{'XYZ'[u]} {png}{mark}")
                    for m, ax, x, y in dims:
                        if ax == u and abs(x - s) < NEAR and abs(y - e) < NEAR:
                            size.append(f"{'XYZ'[u]} {png}{'' if m else ' (color)'}")
                        elif ax == u and any(abs(f - g) < NEAR for f in (x, y) for g in (s, e)):
                            place.append(f"{'XYZ'[u]} {png}{'' if m else ' (color)'}")
                w, h = (e - s for s, e in box)
                if any(re.search(rf"(?<![\d.]){re.escape(i)}(mm)? ?[×x] ?{re.escape(j)}(?![\d.])", said) for i in num(w) for j in num(h)) or any(re.search(rf"(?<![\d.]){re.escape(j)}(mm)? ?[×x] ?{re.escape(i)}(?![\d.])", said) for i in num(w) for j in num(h)):
                    size.append(f"words {png}{mark}")
            out.append(f"{kind:6} {box[0][1] - box[0][0]:7.1f} × {box[1][1] - box[1][0]:6.1f}  {name} [{key}]  size: {', '.join(sorted(set(size))) or 'NONE'}  place: {', '.join(sorted(set(place))) or 'NONE'}")
        return out

    def overall(k):
        key, name, (lo, hi), _, _, _ = parts[k]
        axes = sorted(range(3), key=lambda u: lo[u] - hi[u])[:2]
        on = {m: {(u, g[1]) for g in mine for q, ax, x, y in g[3] for u in axes if q == m and ax == u and abs(x - lo[u]) < NEAR and abs(y - hi[u]) < NEAR} for m in (True, False)}
        if len({u for u, _ in on[True]}) < 2:
            return [f"overall {name} [{key}] {' × '.join(f'{h - l:.1f}' for l, h in zip(lo, hi))}  black and white: {sorted({q for _, q in on[True]}) or 'NONE'}  color: {sorted({q for _, q in on[False]}) or 'NONE'}"]
        return []

    none = lambda q: sum(r.count("NONE") for r in q)
    for g in shapes:                                       # a pose turned out of the axes shows no cut-outs: it never speaks for one that does
        print(*min((cut_lines(k) for k in g), key=lambda q: (-len(q), none(q))), sep="\n", end="\n" if parts[g[0]][3] else "")
    for g in shapes:
        for q in min((overall(k) for k in g), key=none):
            print(q)

    fab = {png.removesuffix(".png") for system, words in hole_check.FAB.items() for png in importlib.import_module(system + "_sheets").SHEETS if any(w in png for w in words)}
    for g in shapes:
        key, name, _, _, drilled, _ = parts[g[0]]
        on = [q[1] for q in got if set(g) & set(q[2])]
        if drilled and not fab & set(on):
            print(f"drilled {name} [{key}] {drilled} holes, on none of hole_check.py's sheets: {', '.join(on)}")


if __name__ == "__main__":
    main()
