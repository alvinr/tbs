#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""derive_sheet.py — light-trap Sheet 1 (vertical section on the drum axis) cut from the 3D solids, then laid over the
hand-drawn sheet in the same mm coordinates to show where the two disagree (PoC).

    python derive_sheet.py --out DIR
"""
import argparse
import os
import re
import time

import numpy as np

import backend as B
import lighttrap_b3d as L

SHOW = re.compile(r"^(LT|Drum) ")                          # the drum, its housing and its cage
DROP = re.compile(r"rivet|EPDM|brush|bristle|wiper|seal", re.I)


def cut(parts, comps, y):
    """[(name, component, color, [loops of (x, z)])] — every solid of `comps` cut on the plane Yd = y."""
    from build123d import Face, Plane, Rectangle
    pl = Plane((0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    big = (pl * Rectangle(12000, 12000)).face()
    out = []
    for p in parts:
        if p["comp"] not in comps or p["solid"] is None:
            continue
        bb = p["solid"].bounding_box()
        if not bb.min.Y < y < bb.max.Y:
            continue
        got = p["solid"].intersect(big)
        for f in [f for q in (got if isinstance(got, (list, tuple)) else [got]) if q is not None for f in q.faces()]:
            loops = []
            for w in [f.outer_wire(), *f.inner_wires()]:
                pts = []
                for e in w.order_edges():
                    pts += [e @ t for t in np.linspace(0, 1, 2 if e.geom_type.name == "LINE" else 24)]
                loops.append([(v.X, v.Z) for v in pts])
            out.append((p["name"], p["comp"], tuple(c / 255 for c in p["rgb"]), loops))
    return out


def draw(ax, faces, **kw):
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path
    for _, _, rgb, loops in faces:
        v, c = [], []
        for q in loops:
            v += q + [q[0]]
            c += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(v, c), **({"fc": rgb} | kw)))


def hand_sheet():
    """The existing Sheet 1 figure, captured instead of saved."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    import generate_lighttrap_diagram as g
    got = []
    o = Figure.savefig
    Figure.savefig = lambda self, *a, **k: got.append(self)
    o_close = g.plt.close
    g.plt.close = lambda *a, **k: None
    try:
        g.draw_sheet1()
    finally:
        Figure.savefig, g.plt.close = o, o_close
    fig = got[0]
    return fig, max(fig.axes, key=lambda a: a.get_position().width * a.get_position().height)


def coords(ax):
    """Every x and every z the hand sheet draws an axis-aligned line or patch edge at (mm)."""
    xs, zs = set(), set()

    def seg(P):
        for (a, b), (c, e) in zip(P, P[1:]):
            if abs(a - c) < 1e-6 and abs(b - e) > 1:
                xs.add(round(a, 2))
            if abs(b - e) < 1e-6 and abs(a - c) > 1:
                zs.add(round(b, 2))
    for ln in ax.lines:
        seg(list(zip(map(float, ln.get_xdata()), map(float, ln.get_ydata()))))
    for pa in ax.patches:
        try:
            P = pa.get_patch_transform().transform(pa.get_path().vertices)
        except Exception:
            continue
        seg([tuple(map(float, q)) for q in P])
    return np.array(sorted(xs)), np.array(sorted(zs))


def beyond(parts, comps, y):
    """Visible outlines of everything behind the cut plane: [((x, z), …)], hidden lines removed by the kernel."""
    from build123d import Box, Compound, Pos
    keep = Pos(0, y + 5000, 0) * Box(20000, 10000, 20000)
    shapes = []
    for p in parts:
        if p["comp"] in comps and p["solid"] is not None and SHOW.search(p["name"]) and not DROP.search(p["name"]):
            bb = p["solid"].bounding_box()
            if bb.max.Y <= y:
                continue
            s = p["solid"] if bb.min.Y >= y else p["solid"].intersect(keep)
            shapes += s.solids() if s else []
    vis = Compound(shapes).drawing_view((0, y - 10000, 0), (0, 0, 1), (0, y, 0))[0]
    return [[((e @ t).X, (e @ t).Y) for t in np.linspace(0, 1, 2 if e.geom_type.name == "LINE" else 16)] for e in vis]


def derived_sheet(parts, faces, lines, path):
    """The section drawn from the solids alone; every number is measured from a named solid."""
    import matplotlib.pyplot as plt
    from tbs_drawing import draw_dim_h, draw_dim_v
    import tbs_constants as t

    def ext(name):
        bb = [p["solid"].bounding_box() for p in parts if p["name"].startswith(name) and p["solid"] is not None]
        return [f(getattr(getattr(b, m), k) for b in bb) for k in "XZ" for f, m in ((min, "min"), (max, "max"))]
    fig, ax = plt.subplots(figsize=(13, 15))
    ax.set_aspect("equal")
    ax.set_xlim(-1650, 900)
    ax.set_ylim(-150, 2750)
    ax.axis("off")
    for q in lines:
        ax.plot(*zip(*q), color="#8A8A8A", lw=0.6, zorder=2)
    draw(ax, faces, ec="#1A1A1A", lw=1.2, zorder=5)
    ax.axhline(0, color="#1A1A1A", lw=2)
    h, top, bot, grip = ext("LT Housing extension band"), ext("LT Drum top cap"), ext("LT Drum bottom cap"), ext("LT Pull handle grip")
    draw_dim_h(ax, h[0], h[1], 2480, f"Ø{h[1] - h[0]:.0f} HOUSING OD")
    draw_dim_v(ax, -1200, bot[3], top[2], f"{top[2] - bot[3]:.0f}mm CLEAR")
    draw_dim_v(ax, 520, 0, top[3], f"{top[3]:.1f}mm TOP AFF")
    draw_dim_v(ax, -230, bot[3], (grip[2] + grip[3]) / 2, f"{(grip[2] + grip[3]) / 2 - bot[3]:.1f}mm")
    ax.plot([t.DRUM_CX] * 2, [60, 2420], color="#2060A0", lw=0.9, ls="-.")
    ax.set_title("LIGHT TRAP, SECTION ON THE DRUM AXIS: cut and measured from the 3D solids · mm", fontsize=12)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    _, _, parts = L.build()
    import tbs_constants as t
    comps = {"Panel Swing"}
    faces = [f for f in cut(parts, comps, t.DRUM_CY) if not DROP.search(f[0])]
    fig, ax = hand_sheet()
    xs, zs = coords(ax)
    print(f"{len(faces)} cut faces; hand sheet has {len(xs)} x-lines, {len(zs)} z-lines")
    for n, _, _, loops in faces:
        P = np.array(loops[0])
        e = [P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()]
        off = [min(abs(s - v)) for s, v in zip((xs, xs, zs, zs), e)]
        flag = "  <-- no matching line" if max(off) > 0.5 else ""
        print(f"  X {e[0]:8.1f}..{e[1]:8.1f}  Z {e[2]:7.1f}..{e[3]:7.1f}  off {['%.1f' % o for o in off]}  {n}{flag}")
    draw(ax, faces, fc=(0.9, 0.1, 0.1, 0.30), ec="#D01010", lw=1.1, zorder=50)
    ax.text(0.5, 0.99, "RED = the same section cut from the 3D solids, laid over the hand-drawn sheet", transform=ax.transAxes,
            ha="center", va="top", fontsize=13, color="#D01010", zorder=60, bbox=dict(fc="white", ec="none"))
    t0 = time.time()
    lines = beyond(parts, comps, t.DRUM_CY)
    print(f"hidden-line removal: {len(lines)} visible edges in {time.time() - t0:.1f}s")
    derived_sheet(parts, [f for f in faces if SHOW.search(f[0])], lines, os.path.join(a.out, "sheet1-derived.png"))
    fig.savefig(os.path.join(a.out, "sheet1-overlay.png"), dpi=110, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main()
