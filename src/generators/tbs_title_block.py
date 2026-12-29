#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
tbs_title_block.py — Shared title block for all TBS-001 engineering diagrams.

Standard 3-column layout at the bottom of the axes in axes-fraction coordinates.
Reference: generate_hingepanel_diagram.py sheet 1 (18×14, PAD_B=500).

Usage
-----
    from tbs_title_block import title_block

    title_block(ax, "SHEET 1 OF 2",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FRONT ELEVATION — EXTERIOR VIEW",
                scale_note="SCALE 1:20")
"""

import numpy as _np
import matplotlib.artist as _martist
import matplotlib.text as _mtext
from matplotlib.patches import FancyBboxPatch
from matplotlib.transforms import Bbox as _Bbox, BboxTransformTo as _BboxTransformTo

# ── Palette (matches all TBS drawing helpers) ────────────────────────────────
_C_OUT = "#1A1A1A"
_C_DIM = "#404040"
_FONT  = {"fontfamily": "monospace"}

# Released version — single source: RELEASE.md via tbs_version. Stamped in the left cell.
# Read at import time; regenerating the PNGs after a RELEASE.md bump re-stamps them (release.sh does this).
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    from tbs_version import current_version as _current_version
    _VERSION = _current_version()
except Exception:
    _VERSION = ""


# ── The title block is the sheet frame ──────────────────────────────────────────────────────────────────────────
# Labels are sized in points while the drawing is in mm, so a label near the edge used to hang past the title block
# (the PNG crops tight, so it never clipped — it ran off the frame), and drawn content could sit behind it. Instead
# of moving the labels, the FRAME moves: at draw time the title block measures everything on the sheet and widens
# to span it (never narrower than the axes it was drawn on) and drops below the lowest content, keeping its height.
# The drawing scale never changes; the page grows to fit, which is what the hand fixes used to do one sheet at a time.
FRAME_MARGIN_PT = 6


def _is_tb(a):
    return getattr(a, "_tbs_title_block", False)


def _content_extent(fig, renderer):
    """Display bbox of everything drawn on the sheet except the title block: every visible artist of every axes
    (clipped ones cut to their clip box) and the figure texts."""
    from matplotlib.spines import Spine
    from matplotlib.axis import Axis
    boxes = []

    def add(a, ax=None):
        if _is_tb(a) or not a.get_visible() or isinstance(a, (Spine, Axis)) or (ax is not None and a is ax.patch):
            return
        if isinstance(a, _mtext.Text) and not a.get_text().strip():
            return
        try:
            bb = a.get_window_extent(renderer)
        except Exception:
            return
        if not _np.all(_np.isfinite(bb.extents)) or (bb.width <= 0 and bb.height <= 0):
            return
        if a.get_clip_on() and not isinstance(a, _mtext.Text):
            clip = a.get_clip_box()
            if clip is not None:
                bb = _Bbox.intersection(bb, clip)
                if bb is None:
                    return
        boxes.append(bb)

    for ax in fig.axes:
        if not ax.get_visible():
            continue
        if ax.axison and ax.patch.get_visible() and ax.patch.get_facecolor()[3] > 0 and not _is_frame_only(ax):
            boxes.append(ax.get_window_extent(renderer))
        for a in ax.get_children():
            add(a, ax)
    for t in fig.texts:
        add(t)
    return _Bbox.union(boxes) if boxes else None


def _is_frame_only(ax):
    """An axes that holds nothing but a title block (an overlay or a strip axes)."""
    return all(_is_tb(a) for a in ax._children)


class _TitleFrame(_martist.Artist):
    """Lays out the title block's rectangle at draw time (see FRAME_MARGIN_PT). Drawn — and measured — before the
    title-block artists, which all live in the unit square of ``self.trans``."""

    def __init__(self, ax, height):
        super().__init__()
        self.tb_ax, self.height = ax, height
        self.rect = _Bbox.unit()
        self.trans = _BboxTransformTo(self.rect)
        self._tbs_title_block = True
        self.set_zorder(-1e9)

    def _layout(self, renderer):
        ax, fig = self.tb_ax, self.tb_ax.figure
        renderer = renderer or fig.canvas.get_renderer()
        box = ax.get_window_extent(renderer)
        m = FRAME_MARGIN_PT * fig.dpi / 72.0
        x0, x1 = box.x0 + 0.005 * box.width, box.x0 + 0.995 * box.width
        h = self.height * box.height
        y0 = box.y0 + 0.003 * box.height
        c = _content_extent(fig, renderer)
        if c is not None:
            x0, x1 = min(x0, c.x0), max(x1, c.x1)
            y0 = min(y0, c.y0 - m - h)
        self.rect.set_points(_np.array([[x0, y0], [x0 + (x1 - x0), y0 + h]]))
        return self.rect

    def draw(self, renderer):
        self._layout(renderer)

    def get_window_extent(self, renderer=None):
        return _Bbox(self._layout(renderer).get_points())


def title_block(ax, sheet_label, *, drawing_title="", subtitle="",
                scale_note="", doc_id="", height=0.045, scale=0.75, portrait=False):
    """Draw a standard 3-column title block at the bottom of *ax*.

    Parameters
    ----------
    ax : matplotlib Axes
    sheet_label : str       e.g. "SHEET 1 OF 4"
    drawing_title : str     main drawing name (center cell top row)
    subtitle : str          center cell middle row (e.g. "FRONT ELEVATION")
    scale_note : str        center cell bottom row; if empty → "ALL DIMS IN mm"
    doc_id : str            left cell middle row (e.g. "TBS-001 · Hinged Panel")
    height : float          box height as a fraction of the axes height (0.045 landscape, ≥0.07 portrait)

    The block spans at least the axes width; at draw time it widens to span everything on the sheet and drops
    below the lowest content (see _TitleFrame).
    portrait : bool         smaller fonts for narrow portrait figures
    """
    n_before = len(ax._children)
    frame = _TitleFrame(ax, height)
    ax.add_artist(frame)
    t = frame.trans                 # the block's own unit square, placed at draw time
    y0 = 0.0
    h  = 1.0
    y1 = y0 + h
    row_top = y0 + h * 0.80
    row_mid = y0 + h * 0.48
    row_bot = y0 + h * 0.18

    # Font sizes — scale down for narrow portrait figures
    if portrait:
        fs_title = 6.0 * scale
        fs_body  = 5.0 * scale
        fs_small = 4.5 * scale
        fs_sheet = 7.0  * scale
    else:
        fs_title = 7.5 * scale
        fs_body  = 6.5 * scale
        fs_small = 5.5 * scale
        fs_sheet = 7.5 * scale

    # Column boundaries (fraction of the block's width)
    col_L = 0.0
    div_1 = 0.298
    div_2 = 0.7525
    col_R = 1.0
    cx_left   = (col_L + div_1) / 2
    cx_center = (div_1 + div_2) / 2
    cx_right  = (div_2 + col_R) / 2

    # Clip boxes — prevent text overflow between cells
    clip_left   = FancyBboxPatch((col_L, y0), div_1 - col_L, h,
                                 boxstyle="square,pad=0", transform=t)
    clip_center = FancyBboxPatch((div_1, y0), div_2 - div_1, h,
                                 boxstyle="square,pad=0", transform=t)
    clip_right  = FancyBboxPatch((div_2, y0), col_R - div_2, h,
                                 boxstyle="square,pad=0", transform=t)

    # White box with border
    ax.add_patch(FancyBboxPatch((col_L, y0), col_R - col_L, h,
                 boxstyle="square,pad=0", fc="white", ec=_C_OUT, lw=1.2,
                 transform=t, zorder=20))
    # Vertical dividers
    ax.plot([div_1, div_1], [y0, y1], color=_C_OUT, lw=0.6,
            transform=t, zorder=21)
    ax.plot([div_2, div_2], [y0, y1], color=_C_OUT, lw=0.6,
            transform=t, zorder=21)

    # ── Left cell: project info ──────────────────────────────────────────────
    left_rows = [
        ("THE BIG SHOEBOX PROJECT", row_top, fs_title,
         dict(fontweight="bold", color=_C_OUT)),
        (f"{doc_id or 'TBS-001'}  ·  v{_VERSION}" if _VERSION else (doc_id or "TBS-001"),
         row_mid, fs_body, dict(color=_C_DIM)),
        ("© 2026-2027 Alvin Richards — GNU AGPLv3", row_bot, fs_small,
         dict(color=_C_DIM, style="italic")),
    ]
    for txt, yy, fs, kw in left_rows:
        t_obj = ax.text(cx_left, yy, txt, transform=t, fontsize=fs,
                        ha="center", va="center", zorder=21, **_FONT, **kw)
        t_obj.set_clip_path(clip_left)

    # ── Center cell: drawing title ───────────────────────────────────────────
    # The sheet label (SHEET X OF Y) lives in the RIGHT cell only — not duplicated here.
    center_top = drawing_title or ""

    scale_text = f"Scale: {scale_note}" if scale_note else "ALL DIMS IN mm"

    center_rows = [
        (center_top, row_top, fs_title + 0.5,
         dict(fontweight="bold", color=_C_OUT)),
        (subtitle, row_mid, fs_body, dict(color=_C_DIM)),
        (scale_text, row_bot, fs_body, dict(color=_C_DIM)),
    ]
    for txt, yy, fs, kw in center_rows:
        t_obj = ax.text(cx_center, yy, txt, transform=t, fontsize=fs,
                        ha="center", va="center", zorder=21, **_FONT, **kw)
        t_obj.set_clip_path(clip_center)

    # ── Right cell: sheet number + units ─────────────────────────────────────
    t1 = ax.text(cx_right, row_top, sheet_label, transform=t,
                 color=_C_OUT, fontsize=fs_sheet, fontweight="bold",
                 ha="center", va="center", zorder=21, **_FONT)
    t1.set_clip_path(clip_right)
    t2 = ax.text(cx_right, row_bot, "ALL DIMS IN mm", transform=t,
                 color=_C_DIM, fontsize=fs_body,
                 ha="center", va="center", zorder=21, **_FONT)
    t2.set_clip_path(clip_right)

    for a in ax._children[n_before:]:
        a._tbs_title_block = True
        if not isinstance(a, _mtext.Text):          # the block may sit outside its axes; texts clip to their cell
            a.set_clip_on(False)
