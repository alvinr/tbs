#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""GRP walkway grating cut plan — molded-FRP 36"×120" panels.

Every walkway grate piece is taken from the SAME outline functions the walkway 3D model builds
from (generate_walkway_model: near_removable_rect, near_fixed_deck_panels, far_deck_rect,
left_liftout_pts) and tbs_constants (rwk_deck_outlines), so the cut plan follows the model. Integral tabs and
notches (near bump-out + its arm-covering ears, left punch-out, muslin notches) stay part of their piece. A run longer
than a panel (molded GRP tops out at 10 ft) gets one seam on the last wall bracket inside the panel
length, so the seam lands over a support. Pieces are nested bottom-left on their real outlines (both
orientations), so they tuck in beside the integral tabs. Drawn in mm (labels in mm + inches, the supplier's unit).
Output: docs/assets/grp-cutplan.png
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "models"))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
from grp_cut import IN, PANEL_L, PANEL_W, _norm, _strips, nest  # noqa: E402
import generate_walkway_model as wm                      # noqa: E402
from tbs_constants import rwk_deck_outlines, DIAGRAM_DPI, DIAGRAMS_DIR, C_OUT, WALKWAY_BRACKET_XS  # noqa: E402
from tbs_constants import GRP_MESH_P, GRP_BAR_W, GRP_EDGE_CLR, WALKWAY_NEAR_WIDE_EAR  # noqa: E402
from tbs_drawing import fmt_num, fmt_stock, draw_dim_h  # noqa: E402

MARK_DY, REG_DIM_DY = 22, 70                             # ▼ ear-edge marks + the registration dim, above the piece (mm)
C_KEEP = "#FFFFFF"                                       # monochrome fab drawing: white pieces, black edges


def _rect(l, d):
    return [(0, 0), (l, 0), (l, d), (0, d)]


def _clip_x(pts, x0, x1):
    """Clip a polygon to x0 ≤ x ≤ x1 (Sutherland–Hodgman on two vertical edges), re-based to x0."""
    def clip(poly, keep, edge):
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            ia, ib = keep(a), keep(b)
            if ia:
                out.append(a)
            if ia != ib:
                t = (edge - a[0]) / (b[0] - a[0])
                out.append((edge, a[1] + t * (b[1] - a[1])))
        return out
    poly = clip(pts, lambda p: p[0] >= x0 - 1e-9, x0)
    poly = clip(poly, lambda p: p[0] <= x1 + 1e-9, x1)
    return [(x - x0, y) for x, y in poly]


def pieces():
    """[(label, outline)] — every grate piece in the walkway, split at the panel length where needed."""
    x, _, l, d = wm.near_removable_rect()
    raw = [("Near — door-end removable band", _rect(l, d))]
    for sfx, pts in wm.near_fixed_deck_panels():
        raw.append((f"Near — fixed, {sfx}", _norm(pts)))
    _, _, l, d = wm.far_deck_rect()
    raw.append(("Far deck", _rect(l, d)))
    raw.append(("Left lift-out — punch-out + notch integral", _norm(wm.left_liftout_pts(), swap=True)))
    for sfx, pts in rwk_deck_outlines():
        raw.append((f"Right — {sfx}", _norm(pts, swap=True)))
    out = []
    for label, pts in raw:
        length = max(p[0] for p in pts)
        if length <= PANEL_L:
            out.append((label, pts))
            continue
        seam = max(x - wm.far_deck_rect()[0] for x in WALKWAY_BRACKET_XS if x - wm.far_deck_rect()[0] <= PANEL_L)
        out.append((f"{label} (A, seam →)", _clip_x(pts, 0, seam)))
        out.append((f"{label} (B, ← seam)", _clip_x(pts, seam, length)))
    return out


def draw_panel(ax, placed, title, start):
    """Draw one panel; pieces get number tags (keyed beside the panel) starting at `start`."""
    ax.add_patch(Rectangle((0, 0), PANEL_L, PANEL_W, facecolor="white", edgecolor="#9A9A9A", hatch="///", linewidth=0, zorder=0))
    c = GRP_BAR_W / 2
    while c < PANEL_L:                                   # bar centerlines (X); the Y bars don't register anything
        ax.plot([c, c], [0, PANEL_W], color="#B4B4B4", lw=0.4, zorder=1)
        c += GRP_MESH_P
    key = []
    for n, (label, pts, ox, oy) in enumerate(placed, start):
        poly = [(x + ox, y + oy) for x, y in pts]
        ax.add_patch(Polygon(poly, closed=True, facecolor=C_KEEP, edgecolor=C_OUT, linewidth=1.2, zorder=2))
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        ax.text(min(xs) + w / 2, min(ys) + min(h, 290) / 2 + (h - min(h, 290)) * (oy > 0), str(n),
                ha="center", va="center", fontsize=9, fontweight="bold", color=C_OUT, zorder=4,
                bbox=dict(boxstyle="circle,pad=0.25", facecolor="white", edgecolor=C_OUT, linewidth=0.8))
        for a, b in _strips(label, pts):                 # registered ear edges: ▲ + the mark-out dimension from the datum
            for xe in (ox + a, ox + b):
                ax.plot([xe], [max(ys) + MARK_DY], marker="v", ms=5, color=C_OUT, zorder=6)
        if _strips(label, pts):
            draw_dim_h(ax, 0, ox, max(ys) + REG_DIM_DY, f"{fmt_num(ox)}mm — piece {n} from the datum", fs=5.5)
        if "seam" in label:
            sx = max(xs) if "(A" in label else min(xs)
            ax.plot([sx, sx], [min(ys), max(ys)], color=C_OUT, lw=2.4, ls=(0, (6, 3)), zorder=3)
        key.append(f"{n}  {label} — {fmt_num(w)} × {fmt_num(h)} mm ({w / IN:.1f}\" × {h / IN:.1f}\")")
    ax.add_patch(Rectangle((0, 0), PANEL_L, PANEL_W, fill=False, edgecolor=C_OUT, linewidth=2.0, zorder=5))
    ax.text(PANEL_L + 80, PANEL_W, "\n".join(key), ha="left", va="top", fontsize=6.4, color=C_OUT)
    ax.set_xlim(-40, PANEL_L + 2300)
    ax.set_ylim(-40, PANEL_W + 40)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9, fontweight="bold", loc="left", pad=4)
    return start + len(placed)


def main():
    panels = nest(pieces())
    fig, axes = plt.subplots(len(panels), 1, figsize=(15, 2.6 * len(panels) + 0.6), squeeze=False)
    n = 1
    for i, (ax, placed) in enumerate(zip(axes[:, 0], panels)):
        n = draw_panel(ax, placed, f'PANEL {chr(65 + i)}  —  36" × 120" ({fmt_num(PANEL_W)} × {fmt_num(PANEL_L)} mm)', n)
    fig.suptitle(f"TBS-001  ·  GRP Walkway Grating Cut Plan  ·  {len(panels)}× 36\"×120\" molded-FRP panels  ·  GRIT FACE UP",
                 fontsize=11, fontweight="bold", y=0.995)
    fig.text(0.5, 0.030, f"MESH REGISTRATION — datum: the outer face of each panel's LEFT edge bar; bar centers every {fmt_stock(GRP_MESH_P)} "
             f"(bar {fmt_stock(GRP_BAR_W)} — check both on the delivered panel). Place the widened near piece at the dimension shown so "
             f"each ▼ ear edge falls at least {fmt_num(GRP_EDGE_CLR)}mm outside a bar face: each {fmt_num(WALKWAY_NEAR_WIDE_EAR)}mm ear then holds two whole bars. "
             "If the delivered bars differ, slide the piece to keep that rule before marking out.", ha="center", fontsize=6.5, color=C_OUT)
    fig.text(0.5, 0.008, "ALL PIECES DRAWN GRIT FACE UP (the walking face, seen from above) — mark out and cut with the grit face up; a flipped piece is a mirror-image part · "
             "piece outlines come from the walkway 3D model · white = cut piece (tabs, ears + notches integral) · "
             "hatched = offcut · heavy dashed line = seam, on a wall bracket within the 10 ft panel length · "
             "riser holes, the ribbon slot + the 3mm elbow pockets are field-cut at fit-up", ha="center", fontsize=6.5, color="#505050")
    fig.tight_layout(rect=(0, 0.045, 1, 0.97))
    out = os.path.join(DIAGRAMS_DIR, "grp-cutplan.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor="white", bbox_inches="tight")
    print("wrote", out, "—", len(panels), "panels")


if __name__ == "__main__":
    main()
