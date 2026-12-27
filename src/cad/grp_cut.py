# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""grp_cut.py — the grating cut plan: the walkway's deck pieces nested on the fewest stock panels, narrow ears on the bar grid."""
import math
import random

from tbs_constants import GRP_MESH_P, WALKWAY_NEAR_WIDE_EAR, grp_strip_holds_two_bars, math
from tbs_drawing import fmt_num

IN = 25.4
PANEL_L, PANEL_W = 120 * IN, 36 * IN                     # 3048 × 914.4 mm molded-FRP panel
GAP = 6                                                  # saw kerf + edge allowance between pieces (mm)


def _norm(pts, swap=False):
    """Move an outline to (0,0) with its long axis along X (the panel length). `swap` turns a Yd-long piece
    a quarter turn — a rotation, never a transpose (a mirror), so every piece stays GRIT FACE UP as seen
    from above (the model outlines are world X-Yd, viewed from above)."""
    if swap:
        pts = [(y, -x) for x, y in pts]
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    return [(x - x0, y - y0) for x, y in pts]


NEST_TRIES = 300
R = 4                                                    # nesting raster (mm per cell) — 3048 mm = exactly 762 cells


def _mask(pts):
    """Boolean raster of an outline (rows = y, cols = x), plus a copy dilated by the kerf GAP."""
    import numpy as np
    from matplotlib.path import Path
    w, h = max(p[0] for p in pts), max(p[1] for p in pts)
    nx, ny = int(np.ceil(w / R)), int(np.ceil(h / R))
    xs, ys = np.meshgrid((np.arange(nx) + 0.5) * R, (np.arange(ny) + 0.5) * R)
    m = Path(pts).contains_points(np.c_[xs.ravel(), ys.ravel()]).reshape(ny, nx)
    g = max(1, int(round(GAP / R)))
    d = np.zeros((ny + 2 * g, nx + 2 * g), bool)
    for dy in range(2 * g + 1):
        for dx in range(2 * g + 1):
            d[dy:dy + ny, dx:dx + nx] |= m
    return m, d[g:g + ny, g:g + nx]


def _rot180(pts):
    w, h = max(p[0] for p in pts), max(p[1] for p in pts)
    return [(w - x, h - y) for x, y in pts]


# Pieces whose narrow cut features must land on the bar grid: label -> strips (x0, x1) in the piece's own outline frame
# that must each hold two whole bars (tbs_constants.grp_strip_holds_two_bars). The widened near piece's two ears.
REGISTERED = {"Near — fixed, widened": None}


def _strips(label, shape):
    if label not in REGISTERED:
        return []
    L = max(p[0] for p in shape)
    return [(0.0, WALKWAY_NEAR_WIDE_EAR), (L - WALKWAY_NEAR_WIDE_EAR, L)]


def _registered_x(label, shape, x):
    """Smallest panel x ≥ `x` that puts every registered strip of the piece on the bar grid (bar centers at
    GRP_BAR_W/2 + k·GRP_MESH_P from the panel edge — the edge bar's outer face is the datum)."""
    strips = _strips(label, shape)
    if not strips:
        return x
    for i in range(int(GRP_MESH_P * 20) + 1):
        ox = x + i / 20
        if all(grp_strip_holds_two_bars(ox + a, ox + b) for a, b in strips):
            return round(ox, 2)
    raise SystemExit(f"cut plan: no bar-grid placement for {label}")


def _area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def nest(items):
    """The nesting on the fewest panels: largest piece first, then other orders until one reaches the area bound."""
    order = sorted(items, key=lambda it: -_area(it[1]))
    bound = math.ceil(sum(_area(p) for _, p in items) / (PANEL_L * PANEL_W))
    best, rng = _nest(order), random.Random(1)
    for _ in range(NEST_TRIES):
        if len(best) <= bound:
            break
        order = rng.sample(order, len(order))
        trial = _nest(order)
        if len(trial) < len(best):
            best = trial
    return best


def _nest(items):
    """Bottom-left nesting on the real outlines (raster at R mm): each piece in turn tries both orientations at every
    corner of what is already placed, also with its own tab against that corner, so pieces tuck in beside the L-tabs.
    Returns [[(label, outline, ox, oy)], ...] per panel."""
    import numpy as np
    cols, rows = int(PANEL_L // R), int(PANEL_W // R)
    panels = []                                          # each: [occupancy grid, placed list, candidate corners]
    for label, pts in items:
        done = False
        for pan in panels + [None]:
            if pan is None:
                pan = [np.zeros((rows, cols), bool), [], {(0, 0)}]
                panels.append(pan)
            occ, placed, corners = pan
            shapes = [(q, *_mask(q)) for q in (pts, _rot180(pts))]
            tabs = {0} | {int(min(x for x, y in q if y < R) // R) for q, _, _ in shapes}
            for cx0, cy in sorted({(x - t, y) for x, y in corners for t in tabs if x >= t}, key=lambda c: (c[1], c[0])):
                for shape, m, md in shapes:
                    ny, nx = m.shape
                    ox = _registered_x(label, shape, cx0 * R)
                    cx = int(-(-ox // R))                # first raster column at/after the registered x
                    ox = ox if label in REGISTERED else cx * R
                    if cy + ny > rows or cx + nx > cols or (occ[cy:cy + ny, cx:cx + nx] & md).any():
                        continue
                    occ[cy:cy + ny, cx:cx + nx] |= m
                    placed.append((label, shape, ox, cy * R))
                    xs = {cx + int(round(x / R)) + 1 for x, _ in shape} | {cx, 0}
                    ys = {cy + int(round(y / R)) + 1 for _, y in shape} | {cy, 0}
                    corners |= {(x, y) for x in xs for y in ys}
                    done = True
                    break
                if done:
                    break
            if done:
                break
        if not done:
            raise SystemExit(f"cut plan: {label} does not fit a {fmt_num(PANEL_L)} × {fmt_num(PANEL_W)} mm panel")
    return [p[1] for p in panels]
