#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
tbs_drawing.py — Shared drawing helpers for all TBS engineering diagrams.

Provides dimension lines, leader lines, center lines, circles, rectangles,
bolt hole patterns, hatching, and notes blocks.  All functions take an axes
object as the first argument and use keyword defaults matching the TBS palette
in tbs_constants.py.

Usage
-----
    from tbs_drawing import (draw_dim_h, draw_dim_v, leader, draw_cl,
                             draw_circle, draw_rect, bolt_holes, hatch_rect,
                             place_label, register_pipe, reset_label_registry,
                             draw_notes)
"""

import math
import os
import sys

import numpy as np
import matplotlib.artist
import matplotlib.patches as mpatches
import matplotlib.transforms as mtransforms

from tbs_constants import C_OUT, C_CL, C_DIM, C_PIPE_FRESH, C_PIPE_RECYCLE


# Opaque white rounded box drawn behind a label so it masks whatever it sits on
# (hatch / ghost / fill). Shared by draw_dim_h/v and leader via lbl_bg=True — the
# single home for the mask style so it can't drift between helpers.
LBL_BG = dict(
    boxstyle="round,pad=0.3",
    facecolor="white",
    edgecolor="none",   # set to "#1A1A1A" for a visible border
    alpha=1.0,          # fully opaque so it masks what's under it
)


# ── Dimension lines ─────────────────────────────────────────────────────────

# ── Shared number formatting for drawing labels — every generator uses these, never its own :.1f/:.2f ─────────
# Rule (fractional-mm audit 2026-12-14): a fabricated size or position is a whole mm, or x.5 where a fit needs it;
# never print more than one decimal; purchased imperial stock is labelled by its inch size (fmt_in / fmt_stock).
_FRAC = {0: "", 1: "⅛", 2: "¼", 3: "⅜", 4: "½", 5: "⅝", 6: "¾", 7: "⅞"}
_FRAC16 = {1: "1/16", 3: "3/16", 5: "5/16", 7: "7/16", 9: "9/16", 11: "11/16", 13: "13/16", 15: "15/16"}


def fmt_num(v: float) -> str:
    """A length in mm without the unit: whole → '45', half → '22.5', otherwise one decimal ('7.2')."""
    if abs(v - round(v)) < 0.05:
        return f"{round(v):,}".replace(",", "")
    if abs(2 * v - round(2 * v)) < 0.05:
        return f"{round(2 * v) / 2:.1f}"
    return f"{math.floor(v * 10 + 0.5) / 10:.1f}"


def fmt_mm(v: float) -> str:
    """'45mm', '22.5mm', '7.2mm' — the one way a drawing prints a length."""
    return fmt_num(v) + "mm"


def fmt_dia(v: float) -> str:
    """'Ø13', 'Ø6.6' — Ø already denotes mm (CLAUDE.md dimension-unit rule)."""
    return "Ø" + fmt_num(v)


def fmt_in(mm: float) -> str:
    """An imperial stock size from its mm value, to the nearest 1/16in: 44.45 → '1¾in', 4.7625 → '3/16in'."""
    sixteenths = round(mm / 25.4 * 16)
    whole, rem = divmod(sixteenths, 16)
    if rem % 2:
        frac = _FRAC16[rem]
        return (f"{whole} {frac}in" if whole else f"{frac}in")
    frac = _FRAC[rem // 2]
    return f"{whole}{frac}in" if whole else f"{frac}in"


def fmt_tube(w: float, h: float, t: float, mm: bool = True) -> str:
    """A tube/RHS stock section in inches with the mm in brackets: 2 × 1½ × 0.120in (50.8 × 38.1 × 3.05mm).
    The wall is a gauge, so it prints in decimal inches, not as a fraction. mm=False gives the compact label form
    for a crowded leader: 2×1½×0.120in."""
    if not mm:
        return f"{fmt_in(w)[:-2]}×{fmt_in(h)[:-2]}×{t / 25.4:.3f}in"
    return (f"{fmt_in(w)[:-2]} × {fmt_in(h)[:-2]} × {t / 25.4:.3f}in "
            f"({fmt_num(w)} × {fmt_num(h)} × {fmt_num(t)}mm)")


def fmt_shape(*dims: float) -> str:
    """An angle / channel / bar section, every size a stock fraction, inch first with the mm in brackets:
    ½ × ½ × ⅛in (12.7 × 12.7 × 3.2mm)."""
    return " × ".join(fmt_in(d)[:-2] for d in dims) + "in (" + " × ".join(fmt_num(d) for d in dims) + "mm)"


def fmt_stock(mm: float) -> str:
    """A purchased-stock dimension, inch size first so the shop reads the stock: 44.45 → '1¾in (44.5mm)'."""
    return f"{fmt_in(mm)} ({fmt_mm(mm)})"


# ── Dimension-line terminators ──────────────────────────────────────────────────────────────────────────────────
# A dimension's two arrowheads are a fixed size on the PAGE (points), so a span that is short on the page makes them
# collide. Standard practice (ASME Y14.5 / ISO 129): when the span can't hold both heads, the arrows move OUTSIDE the
# witness lines and point in. The choice is made at DRAW time from the final page scale (a sheet may set its limits
# after drawing), and the tips land exactly on the witness lines (no shrink).
DIM_ARROW_MIN_PT = 16      # span on the page (points) below which the arrows go outside
DIM_ARROW_OUT_PT = 10      # length of each outside arrow (points)


class _DimArrows(matplotlib.artist.Artist):
    def __init__(self, p1, p2, color, lw, zorder):
        super().__init__()
        self.p1, self.p2, self._kw = p1, p2, dict(color=color, lw=lw, shrinkA=0, shrinkB=0)
        self.set_zorder(zorder)
        self.set_clip_on(False)

    def _patches(self):
        ax = self.axes
        a, b = ax.transData.transform([self.p1, self.p2])          # display pixels at the CURRENT dpi (savefig's)
        px_per_pt = self.figure.dpi / 72.0
        span = float(np.hypot(*(b - a)))
        if span >= DIM_ARROW_MIN_PT * px_per_pt or span == 0:
            return [mpatches.FancyArrowPatch(self.p1, self.p2, arrowstyle="<->", mutation_scale=10, **self._kw)]
        u = (b - a) / span
        inv = ax.transData.inverted()
        o1, o2 = inv.transform([a - u * DIM_ARROW_OUT_PT * px_per_pt, b + u * DIM_ARROW_OUT_PT * px_per_pt])
        return [mpatches.FancyArrowPatch(tuple(o1), self.p1, arrowstyle="->", mutation_scale=10, **self._kw),
                mpatches.FancyArrowPatch(tuple(o2), self.p2, arrowstyle="->", mutation_scale=10, **self._kw),
                mpatches.FancyArrowPatch(self.p1, self.p2, arrowstyle="-", **self._kw)]

    def draw(self, renderer):
        if not self.get_visible():
            return
        for pa in self._patches():
            pa.set_figure(self.figure)
            pa.axes = self.axes
            pa.set_transform(self.axes.transData)
            pa.set_clip_on(False)
            pa.draw(renderer)

    def get_window_extent(self, renderer=None):
        from matplotlib.transforms import Bbox
        boxes = []
        for pa in self._patches():
            pa.set_figure(self.figure)
            pa.axes = self.axes
            pa.set_transform(self.axes.transData)
            boxes.append(pa.get_window_extent(renderer))
        return Bbox.union(boxes)


def dim_arrows(ax, p1, p2, *, color=C_DIM, lw=0.8, zorder=15):
    """A dimension line's arrows between p1 and p2 (data coords), outside the witness lines when the span is short."""
    ax.add_artist(_DimArrows(p1, p2, color, lw, zorder))


# A dimension label sits a fixed gap off its line ON THE PAGE (points), and the end ticks are a fixed length, so a label
# never touches its line and never drifts away from it as the sheet scale changes (a data-unit offset did both).
DIM_LABEL_GAP_PT = 2.5     # line → label edge
DIM_TICK_PT = 3.0          # half-length of an end tick


def _pt_offset(ax, dx_pt, dy_pt):
    from matplotlib.transforms import ScaledTranslation
    return ax.transData + ScaledTranslation(dx_pt / 72.0, dy_pt / 72.0, ax.figure.dpi_scale_trans)


def _dim_gap(fs, lbl_bg):
    return DIM_LABEL_GAP_PT + (0.3 * fs if lbl_bg else 0.0)     # LBL_BG pads by 0.3 × the font size


def draw_dim_h(ax, x1, x2, y, label, *, fs=6.5, color=C_DIM,
               lw=0.8, tick_lw=0.6, zorder=15, above=True, font=None,
               perpendicular=False, lbl_bg=False):
    """Horizontal dimension line with end ticks and a centered label.

    Parameters
    ----------
    ax            : matplotlib Axes
    x1, x2        : left and right x coordinates
    y             : y position of the dimension line
    label         : dimension text
    fs            : font size
    color         : line and text color
    lw            : arrow line weight
    tick_lw       : end tick line weight
    zorder        : drawing order
    above         : if True label goes above the line, else below
    font          : optional dict e.g. {"fontfamily": "monospace"}
    perpendicular : if True rotate label 90° to the line (vertical text)
    lbl_bg        : if True the label gets an opaque white rounded box (LBL_BG)
    """
    extra = {"bbox": LBL_BG} if lbl_bg else {}
    dim_arrows(ax, (x1, y), (x2, y), color=color, lw=lw, zorder=zorder)
    ax.plot([x1, x2], [y, y], ls="none", marker="|", ms=2 * DIM_TICK_PT, mew=tick_lw, color=color, zorder=zorder)
    gap = _dim_gap(fs, lbl_bg)
    ax.text((x1 + x2) / 2, y, label, ha="center", va="bottom" if above else "top",
            transform=_pt_offset(ax, 0, gap if above else -gap),
            fontsize=fs, color=color, rotation=90 if perpendicular else 0, zorder=zorder, **extra, **(font or {}))


def draw_dim_v(ax, x, y1, y2, label, *, fs=6.5, color=C_DIM,
               lw=0.8, tick_lw=0.6, zorder=15, right=False, font=None,
               perpendicular=False, lbl_bg=False):
    """Vertical dimension line with end ticks and a centered label.

    Parameters
    ----------
    ax            : matplotlib Axes
    x             : x position of the dimension line
    y1, y2        : bottom and top y coordinates
    label         : dimension text
    fs            : font size
    color         : line and text color
    lw            : arrow line weight
    tick_lw       : end tick line weight
    zorder        : drawing order
    right         : if True label goes to the right of the line, else left
    font          : optional dict e.g. {"fontfamily": "monospace"}
    perpendicular : if True rotate label 90° to the line (horizontal text)
    lbl_bg        : if True the label gets an opaque white rounded box (LBL_BG)
    """
    extra = {"bbox": LBL_BG} if lbl_bg else {}
    dim_arrows(ax, (x, y1), (x, y2), color=color, lw=lw, zorder=zorder)
    ax.plot([x, x], [y1, y2], ls="none", marker="_", ms=2 * DIM_TICK_PT, mew=tick_lw, color=color, zorder=zorder)
    gap = _dim_gap(fs, lbl_bg)
    # "right"/"left" is on the PAGE: on a mirrored (x-inverted) axes the label still lands on the requested side
    ax.text(x, (y1 + y2) / 2, label, ha="left" if right else "right", va="center",
            transform=_pt_offset(ax, gap if right else -gap, 0),
            fontsize=fs, color=color, rotation=0 if perpendicular else 90, zorder=zorder, **extra, **(font or {}))


# ── Leader lines ─────────────────────────────────────────────────────────────

_HERE = os.path.abspath(__file__)


def _call_site(x_txt, y_txt):
    """Where the generator placed this label: the first frame up the stack that is not tbs_drawing and not a wrapper
    taking x_txt/y_txt itself. ``identity`` is False when a wrapper transformed the text position on the way (a
    mirrored-coords helper), so tidy_labels --apply knows it can't map a new position back to the call's literals."""
    f, callee, identity = sys._getframe(2), "leader", True
    while f is not None:
        co = f.f_code
        params = co.co_varnames[:co.co_argcount + co.co_kwonlyargcount]
        if os.path.abspath(co.co_filename) != _HERE and not {"x_txt", "y_txt"} <= set(params):
            return dict(file=co.co_filename, line=f.f_lineno, callee=callee, identity=identity)
        if {"x_txt", "y_txt"} <= set(params):
            loc = f.f_locals
            try:
                identity &= abs(loc["x_txt"] - x_txt) < 1e-9 and abs(loc["y_txt"] - y_txt) < 1e-9
            except Exception:
                identity = False
            callee = co.co_name
        f = f.f_back
    return None


def leader(ax, x_tip, y_tip, x_txt, y_txt, label, *, fs=6.5, color=C_OUT,
           ha="left", va="center", arrow_style="-", lw=0.7, zorder=15,
           font=None, rotation=0, lbl_bg=False, bbox=None, relpos=None):
    """Leader line from a point to a text label.

    Parameters
    ----------
    ax              : matplotlib Axes
    x_tip, y_tip    : arrowhead / point-of-interest coordinates
    x_txt, y_txt    : label text coordinates
    label           : annotation text
    fs              : font size
    color           : line and text color
    ha              : horizontal alignment of the label
    va              : vertical alignment of the label
    arrow_style     : "-" for dotted line, "->" or "-|>" for arrowhead
    lw              : leader line weight
    zorder          : drawing order
    font            : optional dict e.g. {"fontfamily": "monospace"}
    rotation        : label text rotation in degrees (0 = horizontal)
    lbl_bg          : if True the label gets an opaque white rounded box (LBL_BG)
    bbox            : optional dict for text background box (overrides lbl_bg)
    relpos          : where on the label box the line starts, (0..1, 0..1) — default the box centre; (0, 0.5)
                      starts it at the label's left edge so it never crosses a label stacked beside it
    """
    kw = font or {}
    ann_kw = {}
    if lbl_bg:
        ann_kw["bbox"] = LBL_BG
    if bbox is not None:
        ann_kw["bbox"] = bbox
    ann = ax.annotate(label, xy=(x_tip, y_tip), xytext=(x_txt, y_txt),
                      fontsize=fs, color=color, ha=ha, va=va, zorder=zorder,
                      rotation=rotation,
                      arrowprops=dict(arrowstyle=arrow_style, linestyle=":",
                                      color=color, lw=lw,
                                      connectionstyle="arc3,rad=0.0",
                                      **({"relpos": relpos} if relpos else {})),
                      **ann_kw, **kw)
    ann._tbs_src = _call_site(x_txt, y_txt)
    return ann


# ── Center lines ─────────────────────────────────────────────────────────────

def draw_cl(ax, cx, cy, r, *, horiz=True, vert=True, color=C_CL,
            lw=0.5, ext_factor=1.25, min_ext=4, zorder=2):
    """Draw center lines through (cx, cy).

    Parameters
    ----------
    cx, cy     : center point
    r          : radius or half-size of the feature
    horiz      : draw horizontal center line
    vert       : draw vertical center line
    color      : line color
    lw         : line weight
    ext_factor : extension beyond r (multiplier)
    min_ext    : minimum extension (data units)
    """
    ext = max(r * ext_factor, min_ext)
    ls = (0, (6, 2, 1, 2))  # long-dash–dot
    if horiz:
        ax.plot([cx - ext, cx + ext], [cy, cy], color=color, lw=lw,
                linestyle=ls, zorder=zorder)
    if vert:
        ax.plot([cx, cx], [cy - ext, cy + ext], color=color, lw=lw,
                linestyle=ls, zorder=zorder)


def draw_cl_h(ax, x1, x2, y, *, color=C_CL, lw=0.5, zorder=2):
    """Horizontal center line from x1 to x2 at height y."""
    ax.plot([x1, x2], [y, y], color=color, lw=lw,
            dashes=(8, 3, 2, 3), zorder=zorder)


def draw_cl_v(ax, x, y1, y2, *, color=C_CL, lw=0.5, zorder=2):
    """Vertical center line from y1 to y2 at x."""
    ax.plot([x, x], [y1, y2], color=color, lw=lw,
            dashes=(8, 3, 2, 3), zorder=zorder)


# ── Geometric primitives ────────────────────────────────────────────────────

def draw_circle(ax, cx, cy, r, *, lw=1.8, color=C_OUT, ls="-",
                fill=False, fc="none", zorder=4):
    """Circle with optional fill."""
    c = mpatches.Circle((cx, cy), r, lw=lw, edgecolor=color,
                         facecolor=fc if fill else "none",
                         linestyle=ls, zorder=zorder)
    ax.add_patch(c)


def draw_rect(ax, x, y, w, h, *, lw=1.8, color=C_OUT, fc="white", zorder=3, alpha=None):
    """Rectangle with optional fill."""
    r = mpatches.Rectangle((x, y), w, h, lw=lw, edgecolor=color,
                            facecolor=fc, zorder=zorder, alpha=alpha)
    ax.add_patch(r)


# ── P&ID valve symbols ───────────────────────────────────────────────────────

def valve_ball(ax, cx, cy, r, color, *, vert=False, fc="white", lw=1.4, zorder=12):
    """P&ID ball valve: bowtie (two triangles tip-to-tip) + center circle (the ball)."""
    if vert:
        t1 = [(cx - r, cy - r), (cx + r, cy - r), (cx, cy)]
        t2 = [(cx - r, cy + r), (cx + r, cy + r), (cx, cy)]
    else:
        t1 = [(cx - r, cy - r), (cx - r, cy + r), (cx, cy)]
        t2 = [(cx + r, cy - r), (cx + r, cy + r), (cx, cy)]
    for t in (t1, t2):
        ax.add_patch(mpatches.Polygon(t, closed=True, fc=fc, ec=color, lw=lw, zorder=zorder))
    ax.add_patch(mpatches.Circle((cx, cy), r * 0.46, fc=fc, ec=color, lw=lw, zorder=zorder + 1))


def valve_3way(ax, cx, cy, r, color, *, ports=("left", "right", "down"), fc="white", lw=1.4, zorder=12):
    """P&ID 3-way (diverter) valve: a triangle pointing inward from each of the three
    port directions to the centre + a centre circle (ball / L-T port)."""
    d = {"left": (-1, 0), "right": (1, 0), "up": (0, 1), "down": (0, -1)}
    for p in ports:
        ux, uy = d[p]
        base = ([(cx + ux * r, cy - r), (cx + ux * r, cy + r)] if ux
                else [(cx - r, cy + uy * r), (cx + r, cy + uy * r)])
        ax.add_patch(mpatches.Polygon([base[0], base[1], (cx, cy)], closed=True,
                     fc=fc, ec=color, lw=lw, zorder=zorder))
    ax.add_patch(mpatches.Circle((cx, cy), r * 0.46, fc=fc, ec=color, lw=lw, zorder=zorder + 1))


def valve_check(ax, cx, cy, r, color, *, flow="right", fc="white", lw=1.4, zorder=12):
    """P&ID check (non-return) valve: a filled triangle pointing in the allowed flow
    direction against a seat bar at its apex."""
    if flow in ("right", "left"):
        s = 1 if flow == "right" else -1
        tri = [(cx - s * r, cy - r), (cx - s * r, cy + r), (cx + s * r, cy)]
        seat = [(cx + s * r, cy - r * 1.15), (cx + s * r, cy + r * 1.15)]
    else:
        s = 1 if flow == "up" else -1
        tri = [(cx - r, cy - s * r), (cx + r, cy - s * r), (cx, cy + s * r)]
        seat = [(cx - r * 1.15, cy + s * r), (cx + r * 1.15, cy + s * r)]
    ax.add_patch(mpatches.Polygon(tri, closed=True, fc=color, ec=color, lw=lw, alpha=0.85, zorder=zorder))
    ax.plot([seat[0][0], seat[1][0]], [seat[0][1], seat[1][1]], color=color, lw=lw * 1.5, zorder=zorder + 1)


# ── Bolt holes ───────────────────────────────────────────────────────────────

def bolt_holes(ax, cx, cy, bc_r, n, d_r, *, color=C_OUT, lw=1.0,
               angle_offset=22.5, zorder=4):
    """Draw *n* bolt holes on a pitch-circle of radius *bc_r*.

    Parameters
    ----------
    cx, cy        : center of the bolt circle
    bc_r          : bolt-circle radius (center-to-hole-center)
    n             : number of holes
    d_r           : hole radius
    angle_offset  : angular offset of the first hole (degrees)
    """
    for i in range(n):
        angle = np.radians(angle_offset + i * 360 / n)
        bx = cx + bc_r * np.cos(angle)
        by = cy + bc_r * np.sin(angle)
        draw_circle(ax, bx, by, d_r, lw=lw, color=color, zorder=zorder)


def wood_screw_shank(ax, pmap, u_head, u_tip, d, *, fc="#8A8F98", zorder=10):
    """Wood-screw shank in section: a Ø`d` shank from `u_head` that tapers to a POINT at `u_tip`, with
    thread ticks on its far half. `pmap(u, v)` maps (along-axis, across-axis) to plot coordinates."""
    s = 1 if u_tip > u_head else -1
    u_cone = u_tip - s * d * 1.6
    pts = [pmap(u_head, -d / 2), pmap(u_head, d / 2), pmap(u_cone, d / 2), pmap(u_tip, 0), pmap(u_cone, -d / 2)]
    ax.add_patch(mpatches.Polygon(pts, closed=True, fc=fc, ec=C_OUT, lw=0.8, zorder=zorder))
    pitch = max(d * 0.55, 1.5)
    u = u_head + (u_tip - u_head) * 0.45
    while s * (u_cone - u) > 0:
        (x0, y0), (x1, y1) = pmap(u - s * pitch * 0.3, -d / 2), pmap(u + s * pitch * 0.3, d / 2)
        ax.plot([x0, x1], [y0, y1], color=C_OUT, lw=0.45, zorder=zorder + 0.5)
        u += s * pitch


# ── Hatching ─────────────────────────────────────────────────────────────────

# ── Label placement ─────────────────────────────────────────────────────────

# Registry of placed labels and pipe segments for collision avoidance.
# Each entry: (x, y, width_est, height_est).  Populated by place_label().
# Pipe entries: ((x1,y1), (x2,y2)).  Populated by the caller via
# register_pipe() or passed per-call.
_label_registry = []
_pipe_registry  = []


def reset_label_registry():
    """Clear the label and pipe registries (call once per sheet)."""
    _label_registry.clear()
    _pipe_registry.clear()


def register_pipe(x1, y1, x2, y2):
    """Record a pipe segment for collision avoidance."""
    _pipe_registry.append(((x1, y1), (x2, y2)))


def _point_to_segment_dist(px, py, x1, y1, x2, y2):
    """Minimum distance from point (px,py) to line segment (x1,y1)-(x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return np.hypot(px - x1, py - y1)
    t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    proj_x, proj_y = x1 + t * dx, y1 + t * dy
    return np.hypot(px - proj_x, py - proj_y)


def _score_quadrant(cx, cy, dx, dy, scan_r=0.5):
    """Score a candidate label position — lower is better.

    Counts nearby pipes and existing labels within *scan_r* of the
    candidate point (cx+dx, cy+dy).
    """
    tx, ty = cx + dx, cy + dy
    score = 0.0
    for (x1, y1), (x2, y2) in _pipe_registry:
        d = _point_to_segment_dist(tx, ty, x1, y1, x2, y2)
        if d < scan_r:
            score += (scan_r - d) / scan_r   # closer pipe = higher penalty
    for lx, ly, lw, lh in _label_registry:
        d = np.hypot(tx - lx, ty - ly)
        if d < scan_r:
            score += (scan_r - d) / scan_r
    return score


# Default offset rules derived from hand-tuned label placements.
# Each entry: (dx, dy, ha, va) relative to component center.
_DEFAULTS = {
    #                  dx      dy     ha        va
    'valve':         ( 0.30, -0.03, 'left',   'center'),
    'pump':          ( 0.20, -0.10, 'left',   'center'),
    'diverter':      ( 0.40,  0.00, 'center', 'center'),
    'ext_port':      ( 0.00,  0.30, 'center', 'bottom'),
    'filter':        ( 0.00, -0.20, 'center', 'top'),
    'generic':       ( 0.15, -0.05, 'left',   'center'),
}


def place_label(ax, x, y, label, *,
                component='valve',
                radius=None,
                dx=None, dy=None,
                ha=None, va=None,
                fontsize=6, color=None,
                auto=True,
                zorder=10,
                scan_r=0.5,
                **text_kwargs):
    """Place a label near a schematic component with automatic positioning.

    Parameters
    ----------
    ax          : matplotlib Axes
    x, y        : component center coordinates
    label       : text string (may be multi-line)
    component   : 'valve', 'pump', 'diverter', 'ext_port', 'filter', 'generic'
                  Selects default offset rules.
    radius      : component symbol radius — offsets are measured from the edge,
                  not the center.  If None, uses 0.096 for valve, 0.1125 for
                  pump, 0.12 for diverter, 0.12 for ext_port, 0.0 otherwise.
    dx, dy      : explicit offset override.  If provided, auto-placement is
                  skipped for that axis (set one or both).
    ha, va      : horizontal / vertical alignment override.
    fontsize    : label font size (default 6).
    color       : text color.  If None, inherits from the calling code.
    auto        : if True (default), use quadrant scoring to pick the best
                  side when dx/dy are not supplied.  If False, use the static
                  defaults for the component type without scoring.
    scan_r      : radius for quadrant scoring collision scan (default 0.5).
    zorder      : drawing order for the text.
    **text_kwargs : passed through to ax.text() (e.g. style, fontweight).

    Returns
    -------
    matplotlib.text.Text — the placed text artist, for further tweaking.

    Examples
    --------
    # Auto-place with defaults:
    place_label(ax, 2.4, 7.0, "BV-01", component='valve', color=C_BLUE)

    # Override just the X offset, auto-pick Y:
    place_label(ax, 2.4, 7.0, "BV-01", component='valve', dx=0.35)

    # Full manual placement (auto is effectively bypassed):
    place_label(ax, 2.4, 7.0, "BV-01", dx=-0.2, dy=0.15, ha='right')
    """
    # ── Component radius defaults ────────────────────────────────────────
    _RADII = {
        'valve':    0.096,
        'pump':     0.1125,
        'diverter': 0.12,
        'ext_port': 0.12,
        'filter':   0.0,
        'generic':  0.0,
    }
    r = radius if radius is not None else _RADII.get(component, 0.0)

    # ── Fetch static defaults for this component type ────────────────────
    defs = _DEFAULTS.get(component, _DEFAULTS['generic'])
    d_dx, d_dy, d_ha, d_va = defs

    # ── Auto quadrant scoring ────────────────────────────────────────────
    if auto and (dx is None or dy is None):
        # Candidate offsets: four quadrants plus pure cardinal directions
        candidates = [
            ( abs(d_dx),  abs(d_dy)),   # NE
            (-abs(d_dx),  abs(d_dy)),   # NW
            ( abs(d_dx), -abs(d_dy)),   # SE
            (-abs(d_dx), -abs(d_dy)),   # SW
            ( abs(d_dx),  0.0),         # E
            (-abs(d_dx),  0.0),         # W
            ( 0.0,        abs(d_dy)),   # N
            ( 0.0,       -abs(d_dy)),   # S
        ]
        best_score = float('inf')
        best_cdx, best_cdy = d_dx, d_dy
        for cdx, cdy in candidates:
            # Add radius to offset so label clears the symbol edge
            eff_dx = cdx + (r * np.sign(cdx) if cdx != 0 else 0)
            eff_dy = cdy + (r * np.sign(cdy) if cdy != 0 else 0)
            s = _score_quadrant(x, y, eff_dx, eff_dy, scan_r)
            if s < best_score:
                best_score = s
                best_cdx, best_cdy = eff_dx, eff_dy
        auto_dx, auto_dy = best_cdx, best_cdy
    else:
        auto_dx = d_dx + (r * np.sign(d_dx) if d_dx != 0 else 0)
        auto_dy = d_dy

    # ── Apply overrides ──────────────────────────────────────────────────
    final_dx = dx if dx is not None else auto_dx
    final_dy = dy if dy is not None else auto_dy

    # Alignment: infer from offset direction if not explicitly given
    if ha is None:
        if final_dx > 0.01:
            ha = 'left'
        elif final_dx < -0.01:
            ha = 'right'
        else:
            ha = 'center'
    if va is None:
        va = d_va

    # ── Place the text ───────────────────────────────────────────────────
    tx, ty = x + final_dx, y + final_dy
    kw = dict(ha=ha, va=va, fontsize=fontsize, zorder=zorder)
    if color is not None:
        kw['color'] = color
    kw.update(text_kwargs)
    txt = ax.text(tx, ty, label, **kw)

    # ── Register for future collision checks ─────────────────────────────
    n_lines = label.count('\n') + 1
    est_w = len(max(label.split('\n'), key=len)) * fontsize * 0.008
    est_h = n_lines * fontsize * 0.015
    _label_registry.append((tx, ty, est_w, est_h))

    return txt


def hatch_rect(ax, x, y, w, h, *, color="#AAAAAA", hatch="///",
               edgecolor=C_OUT, lw=0.8, alpha=0.5, zorder=3):
    """Rectangle with built-in matplotlib hatch pattern.

    Uses matplotlib's native hatch parameter for reliable, clipped hatching.
    """
    ax.add_patch(mpatches.Rectangle(
        (x, y), w, h,
        facecolor=color, edgecolor=edgecolor,
        hatch=hatch, linewidth=lw, alpha=alpha, zorder=zorder))

# ── Notes block ────────────────────────────────────────────────────────────

class _NotesBlock(matplotlib.artist.Artist):
    """A notes block laid out at DRAW time: each note word-wraps to the box's width as measured on the page, the line
    pitch never drops below the font's line height, and the border grows to the wrapped line count. A box is sized in
    data units but its text is in points, so a layout fixed at call time overran its border whenever the sheet scale
    changed afterwards (a later set_xlim)."""

    LINE_H = 1.25          # minimum line pitch, × the font size

    def __init__(self, notes, x, y_top, spacing, *, fs, title_fs, color, title_color, ha, pad_x, pad_y, width,
                 border_color, border_lw, zorder, font, wrap):
        super().__init__()
        self.notes, self.x, self.y_top, self.spacing = list(notes), x, y_top, spacing
        self.fs, self.title_fs, self.color, self.title_color, self.ha = fs, title_fs, color, title_color, ha
        self.pad_x, self.pad_y, self.width, self.wrap = pad_x, pad_y, width, wrap
        self.border_color, self.border_lw, self.font = border_color, border_lw, font
        self.set_zorder(zorder)
        self.set_clip_on(False)
        self._texts, self._rect = [], None
        self.overrun = []           # lines still wider than the box after wrapping (one unbreakable word)

    def _text(self, s, is_title, xy=(0, 0)):
        import matplotlib.text as mtext
        t = mtext.Text(*xy, s, ha=self.ha, va="top",
                       fontsize=self.title_fs if is_title else self.fs,
                       color=self.title_color if is_title else self.color,
                       fontweight="bold" if is_title else "normal", **self.font)
        t.set_figure(self.figure)
        t.set_zorder(self.get_zorder() + 1)
        t.set_clip_on(False)
        return t

    def _width_px(self, s, is_title, renderer):
        return self._text(s, is_title).get_window_extent(renderer).width

    def _wrap_measured(self, line, is_title, avail_px, renderer):
        import re as _re
        m = _re.match(r"^(\d+\.\s+|[-*•]\s+)", line)
        indent = " " * len(m.group(1)) if m else ""
        words, out, cur = line.split(" "), [], ""
        for w in words:
            trial = (cur + " " + w) if cur else w
            if cur and self._width_px(trial, is_title, renderer) > avail_px:
                out.append(cur)
                cur = indent + w
            else:
                cur = trial
        out.append(cur)
        return out

    def _lines(self, renderer, avail_px):
        import re as _re, textwrap as _tw
        display = []
        for i, line in enumerate(self.notes):
            is_title = (i == 0)
            if avail_px is not None:
                pieces = self._wrap_measured(line, is_title, avail_px, renderer)
            elif self.wrap:
                m = _re.match(r"^(\d+\.\s+|[-*•]\s+)", line)
                indent = " " * len(m.group(1)) if m else ""
                pieces = _tw.wrap(line, width=self.wrap, subsequent_indent=indent,
                                  break_long_words=False, break_on_hyphens=False) or [""]
            else:
                pieces = [line]
            display += [(p, is_title) for p in pieces]
        return display

    def _layout(self, renderer):
        ax = self.axes
        renderer = renderer or self.figure.canvas.get_renderer()
        td = ax.transData
        px_per_pt = self.figure.dpi / 72.0
        avail_px = None
        if self.width is not None:
            avail_px = abs(td.transform((self.x + self.width, self.y_top))[0] - td.transform((self.x, self.y_top))[0])
        display = self._lines(renderer, avail_px)
        # line pitch: the author's spacing, floored at the font's line height on the page
        x0p, y0p = td.transform((self.x, self.y_top))
        sp_px = abs(td.transform((self.x, self.y_top - self.spacing))[1] - y0p)
        pitch_px = max(sp_px, self.LINE_H * self.fs * px_per_pt)
        inv = td.inverted()
        pitch = abs(self.y_top - inv.transform((x0p, y0p - pitch_px))[1])
        self._texts, self.overrun = [], []
        for j, (line, is_title) in enumerate(display):
            self._texts.append(self._text(line, is_title, (self.x, self.y_top - j * pitch)))
            if avail_px is not None and self._width_px(line, is_title, renderer) > avail_px + 1:
                self.overrun.append(line)
        self._rect = None
        if self.width is None:
            return
        n = len(display)
        box_top = self.y_top + self.pad_y
        box_bot = self.y_top - n * pitch - self.pad_y
        sign = -1 if ax.get_xlim()[0] > ax.get_xlim()[1] else 1     # mirrored axes: width runs in the reading direction
        if self.ha == "center":
            box_left_x = self.x - sign * (self.width / 2 + self.pad_x)
        elif self.ha == "right":
            box_left_x = self.x - sign * (self.width + self.pad_x)
        else:
            box_left_x = self.x - sign * self.pad_x
        self._rect = mpatches.FancyBboxPatch(
            (box_left_x, box_bot), sign * (self.width + 2 * self.pad_x), box_top - box_bot,
            boxstyle="square,pad=0", fc="white", ec=self.border_color, lw=self.border_lw, zorder=self.get_zorder(),
            clip_on=False)

    def _parts(self):
        return ([self._rect] if self._rect is not None else []) + self._texts

    def get_children(self):
        return self._parts()

    def draw(self, renderer):
        if not self.get_visible():
            return
        self._layout(renderer)
        for a in self._parts():
            a.set_figure(self.figure)
            a.axes = self.axes
            a.set_transform(self.axes.transData)
            a.draw(renderer)

    def get_window_extent(self, renderer=None):
        from matplotlib.transforms import Bbox
        self._layout(renderer)
        boxes = []
        for a in self._parts():
            a.set_figure(self.figure)
            a.axes = self.axes
            a.set_transform(self.axes.transData)
            boxes.append(a.get_window_extent(renderer))
        return Bbox.union(boxes) if boxes else Bbox.null()


def draw_notes(ax, notes, x, y_top, spacing, *, fs=7, title_fs=None,
               color=C_DIM, title_color=C_OUT, ha="left", pad_x=None,
               pad_y=None, width=None, border_color=C_OUT, border_lw=0.6,
               zorder=15, font=None, wrap=None):
    """Draw a bordered notes block with a bold first line.

    Parameters
    ----------
    ax : matplotlib Axes
    notes : list[str]
        Lines of text. First line is rendered bold as the title.
    x, y_top : float
        Top-left anchor of the text block in axes data coordinates.
    spacing : float
        Line pitch in data units — floored at the font's line height on the page, so lines never overlap.
    fs, title_fs : float
        Body / title font size (title defaults to *fs* + 0.5).
    color, title_color : str
        Body / title text color.
    ha : str
        Horizontal alignment — 'left', 'center', or 'right'.
    pad_x, pad_y : float or None
        Padding inside the border (data units). Default spacing / spacing × 0.5.
    width : float or None
        Border width in data units, extending from the anchor in the reading direction (leftward on mirrored
        axes). With a width, every note WORD-WRAPS to it as measured on the page at draw time (hanging indent
        past a "N. " / bullet prefix) and the border grows to fit, so text can't overrun the box. No width → no
        border.
    wrap : int or None
        Character wrap for a borderless block (width=None). Ignored when width is given.
    border_color, border_lw, zorder, font
        Border style, layer, extra font kwargs (e.g. ``{"fontfamily": "monospace"}``).
    """
    ax.add_artist(_NotesBlock(
        notes, x, y_top, spacing, fs=fs, title_fs=fs + 0.5 if title_fs is None else title_fs, color=color,
        title_color=title_color, ha=ha, pad_x=spacing if pad_x is None else pad_x,
        pad_y=spacing * 0.5 if pad_y is None else pad_y, width=width, border_color=border_color,
        border_lw=border_lw, zorder=zorder, font=font or {}, wrap=wrap))


def draw_notes_panel(fig, rect, notes, *, fs=7, title_fs=None, font=None, width=0.94):
    """A bordered notes/tolerance block anchored to the FIGURE — its own axes at
    `rect` [l, b, w, h] in figure coords — for a full-width strip that spans a
    multi-panel sheet (where no single data axes covers it). Row spacing auto-fills
    the box, so call sites pass only the figure placement + font size. For a notes
    block that lives inside one data axes, call `draw_notes` directly at data coords.
    """
    ax = fig.add_axes(rect); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    top, bottom = 0.88, 0.12
    spacing = (top - bottom) / max(len(notes) - 1, 1)
    draw_notes(ax, notes, 0.03, top, spacing, fs=fs, title_fs=title_fs,
               width=width, pad_x=0.02, pad_y=spacing * 0.45, font=font)
    return ax


# ── Legend box ──────────────────────────────────────────────────────────────

def _data_per_pt(ax):
    """Data units per typographic point along Y on `ax` at its current figure size + limits (equal-aspect
    axes resolved first). The title block grows the page, never the drawing scale, so this holds at save."""
    ax.apply_aspect()
    y0, y1 = ax.get_ylim()
    return abs(y1 - y0) / (ax.get_window_extent().height * 72.0 / ax.figure.dpi)


def draw_legend(ax, items, x, y, *, row_h=46, swatch_w=32, swatch_h=28,
                pad=20, title="LEGEND", title_fs=7.5, fs=6, cols=1,
                col_w=None, font=None, zorder=14, title_pad_pt=3):
    """Draw a boxed legend with color swatches.

    Parameters
    ----------
    items : list of tuples
        Each item is (color, label) or (color, alpha, label) or
        (color, alpha, hatch, label).
    x, y : float
        Top-left corner of the legend box ON THE PAGE (also on a mirrored, x-inverted axes).
    title_pad_pt : float
        Gap (points) between the box top and the title, and below the title. The title sits a fixed distance
        down the PAGE from the box top whatever the sheet scale; the first row drops to clear it.
    """
    sx = -1 if ax.xaxis_inverted() else 1
    n = len(items)
    rows_per_col = (n + cols - 1) // cols
    if col_w is None:
        col_w = swatch_w + pad + 350
    box_w = cols * col_w + 2 * pad
    head = (2 * title_pad_pt + 1.25 * title_fs) * _data_per_pt(ax) if title else 0
    off0 = max(50, head + row_h / 2)                      # box top -> first row center (data)
    box_h = rows_per_col * row_h + off0
    fkw = dict(fontfamily="monospace") if font is None else font

    ax.add_patch(mpatches.Rectangle((x, y - box_h), sx * box_w, box_h,
                                     fc="#FAFAFA", ec=C_DIM, lw=0.8,
                                     zorder=zorder))
    if title:
        ax.text(x + sx * box_w / 2, y, title,
                transform=mtransforms.offset_copy(ax.transData, fig=ax.figure, y=-title_pad_pt, units="points"),
                color=C_OUT, fontsize=title_fs, ha="center", va="top",
                fontweight="bold", **fkw, zorder=zorder + 1)

    for i, item in enumerate(items):
        if len(item) == 2:
            color, label = item
            alpha, hatch = 1.0, None
        elif len(item) == 3:
            color, alpha, label = item
            hatch = None
        else:
            color, alpha, hatch, label = item

        c = i // rows_per_col
        r = i % rows_per_col
        ix = x + sx * (pad + c * col_w)
        iy = y - off0 - r * row_h

        ax.add_patch(mpatches.Rectangle((ix, iy - swatch_h / 2), sx * swatch_w,
                                         swatch_h, fc=color, ec=C_OUT,
                                         lw=0.8, alpha=alpha, hatch=hatch,
                                         zorder=zorder + 1))
        ax.text(ix + sx * (swatch_w + 10), iy, label, color=C_DIM, fontsize=fs,
                ha="left", va="center", **fkw, zorder=zorder + 1)


# ═════════════════════════════════════════════════════════════════════════
#  PIPE RUNS — canonical implementation (see skills/skill_plumbing_drawing.md)
#
#  Single source of truth for the parallel-wall pipe-run + elbow-fitting
#  geometry that was previously copy-pasted into ~6 generators.  Generators
#  keep a thin local wrapper that injects their own scale functions / default
#  colors and delegates here.  DO NOT re-inline this body into a generator.
# ═════════════════════════════════════════════════════════════════════════

def draw_mixed_pipe(ax, xs, ys, lw, *, dash=(4, 4), zorder=3, capstyle="butt", base=True):
    """A line that carries EITHER Blue or Brown (downstream of the BV-05 spray selector):
    a C_PIPE_FRESH line with a C_PIPE_RECYCLE dash overlay at the same width.  `dash` is the
    on/off pattern in line-width units (matplotlib scales it by lw).  base=False draws only the
    brown dashes — for overlaying the centerline of a double-wall pipe already filled Blue."""
    if base:
        ax.plot(xs, ys, color=C_PIPE_FRESH, lw=lw, solid_capstyle=capstyle, zorder=zorder)
    ax.plot(xs, ys, color=C_PIPE_RECYCLE, lw=lw, ls=(0, dash), dash_capstyle="butt",
            zorder=zorder + 0.01)


def mixed_pipe_legend_handle(lw, *, dash=(4, 4)):
    """Legend proxy matching draw_mixed_pipe (a 2-line tuple for matplotlib's HandlerTuple)."""
    from matplotlib.lines import Line2D
    return (Line2D([], [], color=C_PIPE_FRESH, lw=lw),
            Line2D([], [], color=C_PIPE_RECYCLE, lw=lw, ls=(0, dash)))


def draw_pipe_path(ax, x_pts, z_pts, od_mm, wall_mm, fc="#B0B0B8", *,
                   ec="#333333", bore_fc="white", elbow_r=None, zorder=8,
                   lw=0.8, sx=None, sz=None):
    """Draw a pipe run with parallel-sided straight sections and elbow fittings.

    Pipes have constant OD with parallel walls.  Direction changes are drawn as
    discrete elbow fittings (concentric arcs), never as gradual curves.
    Supports 90 deg, 45 deg, and arbitrary-angle elbows.

    x_pts, z_pts : waypoint coordinates in mm (before scaling)
    od_mm        : pipe outer diameter in mm
    wall_mm      : pipe wall thickness in mm
    elbow_r      : elbow centerline bend radius in mm (default 1.0 x od_mm)
    sx, sz       : scale functions mm -> data coordinates (default identity)
    """
    _sx = sx if sx is not None else (lambda v: v)
    _sz = sz if sz is not None else (lambda v: v)
    pts = []                     # drop repeated points, then merge straight-through (collinear, same-direction) vertices
    for q in zip(x_pts, z_pts):
        if not pts or math.hypot(q[0] - pts[-1][0], q[1] - pts[-1][1]) > 1e-6:
            pts.append(q)
    k = 1
    while k < len(pts) - 1:
        (ax_, az_), (bx_, bz_), (cx_, cz_) = pts[k - 1], pts[k], pts[k + 1]
        if abs((bx_ - ax_) * (cz_ - bz_) - (bz_ - az_) * (cx_ - bx_)) < 1e-6 and (bx_ - ax_) * (cx_ - bx_) + (bz_ - az_) * (cz_ - bz_) > 0:
            del pts[k]
        else:
            k += 1
    x_pts, z_pts = [q[0] for q in pts], [q[1] for q in pts]
    n = len(x_pts)
    if n < 2:
        return
    half_od = od_mm / 2.0
    half_id = half_od - wall_mm
    if elbow_r is None:
        elbow_r = od_mm          # standard short-radius barb elbow

    # ── segment directions ──────────────────────────────────────────────
    segs = []
    for i in range(n - 1):
        dx = x_pts[i + 1] - x_pts[i]
        dz = z_pts[i + 1] - z_pts[i]
        length = max(math.hypot(dx, dz), 1e-6)
        segs.append((dx / length, dz / length, length))

    # ── elbow geometry at each intermediate waypoint ────────────────────
    elbows = []                  # one entry per interior waypoint
    for i in range(1, n - 1):
        d1x, d1z, _ = segs[i - 1]
        d2x, d2z, _ = segs[i]

        cos_a = max(-1.0, min(1.0, d1x * d2x + d1z * d2z))
        turn = math.acos(cos_a)           # bend (deflection) angle = the angle between the two leg directions

        if turn < 0.01 or turn > math.pi - 0.01:   # straight-through (collinear) or a projected reversal — no elbow
            elbows.append(None)
            continue

        # clamp tangent so it never eats more than 40 % of either segment
        tangent = elbow_r * math.tan(turn / 2)
        max_t = 0.4 * min(segs[i - 1][2], segs[i][2])
        if tangent > max_t:
            tangent = max_t               # use a tighter bend radius

        cross = d1x * d2z - d1z * d2x     # +ve = left turn

        # normal toward arc center
        if cross > 0:
            nx_, nz_ = -d1z, d1x
        else:
            nx_, nz_ = d1z, -d1x

        # arc center from the incoming tangent point
        tp_x = x_pts[i] - d1x * tangent
        tp_z = z_pts[i] - d1z * tangent
        # radius may have been clamped — recompute from tangent
        r_eff = tangent / math.tan(turn / 2) if turn > 0.01 else elbow_r
        cx = tp_x + nx_ * r_eff
        cz_e = tp_z + nz_ * r_eff

        start_a = math.atan2(tp_z - cz_e, tp_x - cx)
        sweep   = turn if cross > 0 else -turn

        elbows.append({
            'tangent': tangent,
            'r': r_eff,
            'center': (cx, cz_e),
            'start': start_a,
            'sweep': sweep,
        })

    # ── helper: filled annular-ring rectangle (one straight section) ────
    def _rect(x0, z0, x1, z1, nx, nz, half_r, color, z_ord):
        pts = [(_sx(x0 + nx * half_r), _sz(z0 + nz * half_r)),
               (_sx(x1 + nx * half_r), _sz(z1 + nz * half_r)),
               (_sx(x1 - nx * half_r), _sz(z1 - nz * half_r)),
               (_sx(x0 - nx * half_r), _sz(z0 - nz * half_r))]
        ax.fill([p[0] for p in pts], [p[1] for p in pts],
                fc=color, ec=ec if color != bore_fc else "none",
                lw=lw if color != bore_fc else 0,
                zorder=z_ord)

    # ── draw straight sections (trimmed by tangent lengths) ─────────────
    for i in range(len(segs)):
        dx, dz, seg_len = segs[i]
        nx, nz = -dz, dx          # perpendicular

        trim_s = elbows[i - 1]['tangent'] if (i > 0 and elbows[i - 1]) else 0
        trim_e = elbows[i]['tangent']     if (i < len(elbows) and elbows[i]) else 0

        p0x = x_pts[i]     + dx * trim_s
        p0z = z_pts[i]     + dz * trim_s
        p1x = x_pts[i + 1] - dx * trim_e
        p1z = z_pts[i + 1] - dz * trim_e

        remaining = seg_len - trim_s - trim_e
        if remaining < 0.5:
            continue              # segment fully consumed by elbows

        _rect(p0x, p0z, p1x, p1z, nx, nz, half_od, fc, zorder)
        _rect(p0x, p0z, p1x, p1z, nx, nz, half_id, bore_fc, zorder + 1)

    # ── draw elbow fittings (concentric arcs) ───────────────────────────
    for elb in elbows:
        if elb is None:
            continue
        cx, cz_e = elb['center']
        r_eff  = elb['r']
        sa     = elb['start']
        sw     = elb['sweep']
        n_arc  = max(20, int(abs(sw) / 0.04))
        angles = [sa + sw * t / n_arc for t in range(n_arc + 1)]

        def _arc_ring(r_out, r_in, color, z_ord):
            ox = [_sx(cx + r_out * math.cos(a)) for a in angles]
            oz = [_sz(cz_e + r_out * math.sin(a)) for a in angles]
            ix = [_sx(cx + r_in  * math.cos(a)) for a in angles]
            iz = [_sz(cz_e + r_in  * math.sin(a)) for a in angles]
            ax.fill(ox + ix[::-1], oz + iz[::-1],
                    fc=color,
                    ec=ec if color != bore_fc else "none",
                    lw=lw if color != bore_fc else 0,
                    zorder=z_ord)

        _arc_ring(r_eff + half_od, max(r_eff - half_od, 0.5), fc,      zorder)
        _arc_ring(r_eff + half_id, max(r_eff - half_id, 0.5), bore_fc, zorder + 1)


def draw_pipe_end(ax, cx, cz, r_data, wall_data, fc="#B0B0B8", ec="#333333",
                  bore_fc="white", zorder=5):
    """Draw a pipe end-on at data coords (cx, cz) with radius r_data."""
    ax.add_patch(mpatches.Circle((cx, cz), r_data, fc=fc, ec=ec, lw=1.0,
                                 zorder=zorder))
    ax.add_patch(mpatches.Circle((cx, cz), r_data - wall_data,
                                 fc=bore_fc, ec="none", zorder=zorder + 1))


# ── McMaster 1871A65 round pull handle (both the hinged-panel + drum handles) ─────────────────────────────────────
# A bent Ø½in rod with a flat 0.27in end tab at each end; each tab takes two M6 screws, 1.00in apart, into
# rivet-nuts in the RHS behind it. `xy(u, w)` maps the handle's local mm — u out from the mounting face, w along the
# handle from its center (or v across it, for the face view) — to axes coords, so one profile serves every sheet's
# scale and orientation. The caller draws the wall / skin it mounts on.
def pull_handle_1871a65(ax, xy, *, view="side", behind=0.0, zorder=8, fc="#4A4A4A"):
    """Draw the handle. view="side": profile (u, w) with the 4 screws + rivet-nuts in section; `behind` = the
    thickness between the mounting face and the RHS wall (the ⅛in skin on the panel, 0 on the drum stile).
    view="face": looking at the mounting face (v across, w along) — tabs, rod and the 4 screw heads."""
    from tbs_constants import (HP_PULL_HANDLE_L as L, HP_PULL_HANDLE_STANDOFF as SO, HP_PULL_HANDLE_BAR_D as D,
                               HP_PULL_HANDLE_FOOT_T as T, HP_PULL_HANDLE_FOOT_H as FH, HP_PULL_HANDLE_FOOT_W as FW,
                               HP_PULL_HANDLE_RAMP as RP, HP_PULL_HANDLE_HOLE_IN as HI,
                               HP_PULL_HANDLE_HOLE_PITCH as HP, HP_PULL_HANDLE_SCREW_L as SL, HP_RIVNUT_FLANGE_D,
                               HP_RIVNUT_FLANGE_T, HP_RIVNUT_BODY_D, HP_RIVNUT_L, HP_PULL_HANDLE_SCREW_HEAD_D,
                               HP_PULL_HANDLE_SCREW_HEAD_H, HP_PULL_HANDLE_SCREW_D)

    def poly(pts, **kw):
        ax.add_patch(mpatches.Polygon([xy(a, b) for a, b in pts], closed=True, **kw))

    def box(a0, a1, b0, b1, **kw):
        poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], **kw)

    holes = [s * (L / 2 - HI - k * HP) for s in (-1, 1) for k in (0, 1)]
    tab_w = L / 2 - FH                                     # inner end of each flat tab
    grip_w = tab_w - RP                                    # where the straight grip starts
    steel = dict(fc=fc, ec=C_OUT, lw=0.9, zorder=zorder)
    if view == "face":
        box(-D / 2, D / 2, -tab_w - 2, tab_w + 2, **steel)                                   # rod, seen end-on to the face
        for s in (-1, 1):
            poly([(-FW / 2, s * L / 2), (FW / 2, s * L / 2), (FW / 2, s * tab_w), (D / 2, s * (tab_w - 8)),
                  (-D / 2, s * (tab_w - 8)), (-FW / 2, s * tab_w)], **steel)                 # flat tab + its taper
        for w in holes:
            c = xy(0, w)
            r = abs(xy(HP_RIVNUT_FLANGE_D / 2, w)[0] - c[0]) or abs(xy(0, w + HP_RIVNUT_FLANGE_D / 2)[1] - c[1])
            ax.add_patch(mpatches.Circle(c, r * 0.94, fc="#C0C0C0", ec=C_OUT, lw=0.7, zorder=zorder + 1))
        return
    # side profile — ONE continuous outline: tab → bend → straight grip → bend → tab. The bend's inner edge runs from the
    # tab end on the face to the grip's inner edge; its outer edge is that line offset by the rod Ø (true thickness),
    # cut where it meets the tab's top face (u = T) and the grip's outer face (u = SO).
    du, dw = SO - D, grip_w - tab_w                                   # inner bend line, top half: (0, tab_w) → (SO − D, grip_w)
    n = math.hypot(du, dw)
    nu, nw = -dw / n, du / n                                          # unit normal toward +u (away from the face)
    if nu < 0:
        nu, nw = -nu, -nw
    ou, ow = nu * D, tab_w + nw * D                                   # a point on the outer bend line
    w_at = lambda u: ow + (u - ou) * dw / du                          # outer bend line: w as a function of u
    wa, wb = w_at(T), w_at(SO)
    top = [(SO - D, grip_w), (0, tab_w), (0, L / 2), (T, L / 2), (T, wa), (SO, wb)]
    poly(top + [(u, -w) for u, w in reversed(top)], **steel)
    shank, head_h, head_d = HP_PULL_HANDLE_SCREW_D, HP_PULL_HANDLE_SCREW_HEAD_H, HP_PULL_HANDLE_SCREW_HEAD_D
    for w in holes:
        box(T, T + head_h, w - head_d / 2, w + head_d / 2, fc="#C0C0C0", ec=C_OUT, lw=0.7, zorder=zorder + 2)  # pan head
        box(T - SL, T, w - shank / 2, w + shank / 2, fc="#9AA0A8", ec=C_OUT, lw=0.6, zorder=zorder + 1)      # M6 screw
        fl = -behind                                                                           # RHS wall outer face
        box(fl, fl + HP_RIVNUT_FLANGE_T, w - HP_RIVNUT_FLANGE_D / 2, w + HP_RIVNUT_FLANGE_D / 2,
            fc="#A87A3A", ec=C_OUT, lw=0.5, zorder=zorder + 1)                                 # rivnut flange, outside the wall
        box(fl - HP_RIVNUT_L + HP_RIVNUT_FLANGE_T, fl, w - HP_RIVNUT_BODY_D / 2,
            w + HP_RIVNUT_BODY_D / 2, fc="#A87A3A", ec=C_OUT, lw=0.5, zorder=zorder)           # barrel through the wall into the hollow


# ── McMaster 3028T31 weld-on D-ring (the transport-stay ring on the near bay beams) ──────────────────────────────
# A 3/8in rod bent into a D: a straight leg held in a 2 × 15/16in weld-on clip, two straight sides and a semicircular
# top; 3-5/16in wide and 2-11/16in tall overall (straight-leg outer edge → arc outer). `xy(u, v)` maps local mm — u
# along the straight leg from its center, v away from the leg CL toward the arc (face view), or u out from the
# mounting face / v across (edge view) — to axes coords.
def d_ring_path(off=0.0, n_arc=24):
    """The D-ring rod centerline offset by `off` (+ outward) in local (u, v): right corner → semicircle → left corner;
    the straight leg (v = 0 on the centerline) closes it. off = 0 → the centerline (the 3D model sweeps the rod on it)."""
    from tbs_constants import (LT_STAY_RING_W as W, LT_STAY_RING_H as H, LT_STAY_RING_ROD as R,
                               LT_STAY_RING_CORNER_R as RC)
    wc = (W - R) / 2
    yc = (H - R) - wc
    rc, ra = max(RC + off, 0.0), wc + off
    pts = []
    for a in range(0, 91, 10):
        t = math.radians(-90 + a)
        pts.append((wc - RC + rc * math.cos(t), RC + rc * math.sin(t)))
    for k in range(n_arc + 1):
        t = math.pi * k / n_arc
        pts.append((ra * math.cos(t), yc + ra * math.sin(t)))
    for a in range(90, 181, 10):
        t = math.radians(90 + a)
        pts.append((-(wc - RC) + rc * math.cos(t), RC + rc * math.sin(t)))
    return pts


def d_ring_outline(n_arc=24):
    """(outer, inner) rod outlines of the D in local (u, v), straight-leg CL on v = 0, the D toward +v."""
    from tbs_constants import LT_STAY_RING_ROD as R
    return d_ring_path(R / 2, n_arc), d_ring_path(-R / 2, n_arc)


def d_ring_3028t31(ax, xy, *, view="face", zorder=6, fc="#9AA0A8"):
    """Draw the D-ring. view="face": the ring lying flat in the drawing plane (folded down against the beam face),
    with its clip over the straight leg. view="edge": seen edge-on, standing out from the face (pulled out along the
    stay) — the clip (height off the face) and the ring as a rod-thick bar."""
    from matplotlib.path import Path
    from tbs_constants import (LT_STAY_RING_H as H, LT_STAY_RING_ROD as R, LT_STAY_RING_BASE_L as BL,
                               LT_STAY_RING_BASE_W as BW, LT_STAY_RING_BASE_H as BH)

    def box(u0, u1, v0, v1, **kw):
        ax.add_patch(mpatches.Polygon([xy(u0, v0), xy(u1, v0), xy(u1, v1), xy(u0, v1)], closed=True, **kw))

    if view == "edge":
        box(BH / 2, BH / 2 + H - R / 2, -R / 2, R / 2, fc=fc, ec=C_OUT, lw=0.9, zorder=zorder)       # ring, edge-on
        box(0, BH, -BW / 2, BW / 2, fc="#B0B0B8", ec=C_OUT, lw=1.1, zorder=zorder + 1)              # weld-on clip
        return
    outer, inner = d_ring_outline()                    # two closed loops (the straight leg closes each one) → a ring
    o = [xy(u, v) for u, v in outer]
    i = [xy(u, v) for u, v in reversed(inner)]
    verts = o + [o[0]] + i + [i[0]]
    codes = ([Path.MOVETO] + [Path.LINETO] * (len(o) - 1) + [Path.CLOSEPOLY] +
             [Path.MOVETO] + [Path.LINETO] * (len(i) - 1) + [Path.CLOSEPOLY])
    ax.add_patch(mpatches.PathPatch(Path(verts, codes), fc=fc, ec=C_OUT, lw=0.9, zorder=zorder))
    box(-BL / 2, BL / 2, -BW / 2, BW / 2, fc="#B0B0B8", ec=C_OUT, lw=1.1, zorder=zorder + 1)         # clip over the straight leg
