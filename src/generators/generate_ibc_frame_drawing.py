#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_ibc_frame_drawing.py — Sheet 7 of the IBC support frame set: member cut list + stock summary.

The table comes from ibc_frame_cutlist.py, as the report's does. Every other sheet of the set is cut from the part definitions:
src/cad/ibc_sheets.py.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tbs_constants import IBC_D, BLUE_IBC_Y, IBC_FAR_Y, IBC_FRAME_RHS, DIAGRAMS_DIR
from tbs_title_block import title_block
from tbs_drawing import fmt_mm
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_DIM
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
import generate_corridor_water_panel as cwp                    # noqa: E402  (rear-panel bracket heights + chase — single source)
import ibc_frame_cutlist                                       # noqa: E402  (member cut list — same source as the report's cutlist block)

TOTAL_SHEETS = 9


# ── Frame constants ──────────────────────────────────────────────────────────
FRAME_RHS  = IBC_FRAME_RHS   # section size: 2×2×0.120in steel SHS (#26)
FRAME_FOOTPRINT_D = cwp.DEPTH   # depth along X — deep 4-leg box (front uprights → back pair)

# Derived positions (Yd, container coordinates)
NEAR_COL_R = BLUE_IBC_Y + IBC_D       # 1046 — near corridor edge
FAR_COL_L  = IBC_FAR_Y                # 1316 — far corridor edge

# Corridor post Yd positions (inner faces, where IBC column meets corridor)
POST_NEAR_YD = NEAR_COL_R             # 1046
POST_FAR_YD  = FAR_COL_L - FRAME_RHS  # 1266


# Frame X positions (frame-local, 0 = front/IBC-corridor mouth). Deep 4-leg box: a
# FRONT pair (X4654) + a BACK pair 450mm behind (X5104), tied by top + bottom rings.
FX_FRONT = 0
FX_BACK  = FRAME_FOOTPRINT_D          # 450 — back upright pair


                                   # upright base rises by PT and the post is cut shorter by PT (frame top fixed)


TB_H_IN = 0.42   # title-block height (in) — the same band on every sheet whatever its height


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 7 — Cut list, datums + tolerances, fab notes, corner-joint + lashing-ring details
# ═══════════════════════════════════════════════════════════════════════════════
def _cut_list_table(ax, x0, y_top, w):
    """Member cut list + stock summary, rendered from ibc_frame_cutlist (the report's cutlist source)."""
    import textwrap
    cols = (x0 + 10, x0 + 225, x0 + 420, x0 + 495, x0 + 640, x0 + 675)
    heads = ("MEMBER", "SECTION / PLATE", "MATERIAL", "CUT SIZE", "QTY", "NOTE")
    row_h, fs = 22, 5.9
    ax.text(x0 + 10, y_top - 4, "MEMBER CUT LIST — cut sizes are member-to-member butt lengths; add saw kerf",
            fontsize=7, fontweight="bold", va="top", **FONT, zorder=6)
    y = y_top - 30
    for cx, h in zip(cols, heads):
        ax.text(cx, y, h, fontsize=fs, fontweight="bold", va="top", **FONT, zorder=6)
    y -= row_h + 2
    ax.plot([x0 + 6, x0 + w - 6], [y + 6, y + 6], color=C_OUT, lw=0.8, zorder=6)
    for item, sec, mat, size, qty, note in ibc_frame_cutlist.cut_list():
        lines = textwrap.wrap(note, 98) or [""]
        sec_lines = textwrap.wrap(sec, 32) or [""]                       # SECTION + CUT SIZE columns are narrow: wrap long entries
        size_lines = textwrap.wrap(size, 20) or [""]
        for cx, t in zip(cols[:5], (item, "\n".join(sec_lines), mat, "\n".join(size_lines), str(qty))):
            ax.text(cx, y, t, fontsize=fs, va="top", linespacing=row_h / (fs * 1.45), **FONT, zorder=6)
        for k, ln in enumerate(lines):
            ax.text(cols[5], y - k * row_h, ln, fontsize=fs, va="top", color=C_DIM, **FONT, zorder=6)
        y -= row_h * max(len(lines), len(size_lines), len(sec_lines)) + 4
        ax.plot([x0 + 6, x0 + w - 6], [y + 4, y + 4], color="#C8C8C8", lw=0.5, zorder=5)
    y -= 6
    ax.text(x0 + 10, y, f"STOCK (buy sticks; nested with a {fmt_mm(ibc_frame_cutlist.SAW_KERF)} kerf per cut):", fontsize=fs, fontweight="bold", va="top", **FONT, zorder=6)
    y -= row_h + 2
    for sec, pieces, stick in ibc_frame_cutlist.stock_summary():
        L = sum(pieces)
        n = len(ibc_frame_cutlist.nest(pieces, stick * ibc_frame_cutlist.MM_PER_FT))
        ax.text(x0 + 10, y, f"{sec}:  {L / 1000:.2f} m ({L / ibc_frame_cutlist.MM_PER_FT:.1f} ft)  → {n} × {stick} ft sticks",
                fontsize=fs, va="top", **FONT, zorder=6)
        y -= row_h
    ax.add_patch(Rectangle((x0, y - 4), w, y_top - (y - 4), fc="none", ec=C_OUT, lw=1.2, zorder=3))
    return y - 4


def sheet7():
    """Sheet 7 — member cut list + stock summary."""
    fig, ax = plt.subplots(figsize=(16.5, 15.8))
    ax.set_xlim(-20, 1360); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 1132, "MEMBER CUT LIST + STOCK", fontsize=13, fontweight="bold", ha="center", **FONT)
    y_bot = _cut_list_table(ax, 20, 1105, 1320) - 30
    ax.set_ylim(y_bot, 1160)
    fig.set_size_inches(16.5, 16.5 * (1160 - y_bot) / 1380)
    title_block(ax, f"SHEET 7 OF {TOTAL_SHEETS}", drawing_title="IBC SUPPORT FRAME",
                subtitle="MEMBER CUT LIST + STOCK",
                scale_note="Table — dims in mm", height=TB_H_IN / fig.get_size_inches()[1])
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet7.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet7.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating IBC support frame drawings...")
    sheet7()
    print("Done.")
