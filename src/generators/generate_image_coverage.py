#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Image coverage: how much of the picture the pinhole and its holder light at each film position → docs/assets/image-coverage.png

The maps are traced through the real holder by src/cad/image_light.py, which stores them in image_coverage.npz (--keep).
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from tbs_constants import (BG, C_CL, C_DIM, C_OUT, DIAGRAM_DPI, DIAGRAMS_DIR, FP_FLAT_MIN, FP_IMAGE_H, FP_IMAGE_W, FP_LIT_CORNER_YD, FP_LIT_FULL_YD, FP_Y, FP_Y_MIN,
                           MAX_SWING_AT_FULL_TILT, MAX_SWING_DEG, MAX_TILT_DEG, PDH_CARRIER_CSK, PH_D, PH_INBOARD)
from tbs_drawing import draw_cl_v, draw_dim_h, draw_dim_v, draw_notes_panel, draw_rect, leader
from tbs_title_block import title_block

MID = (FP_Y_MIN + FP_Y) / 2                                                # mid-rail: halfway along the rails
LIGHT = LinearSegmentedColormap.from_list("light", ["#101820", "#B08020", "#FFF0C0"])
KEPT = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "image_coverage.npz"))
DARK = KEPT["limit"] + 0.5                                                  # no light from this angle off the axis, one for each direction from level round to upright
CORNER = dict(zip([k for k in KEPT.files if KEPT[k].ndim == 2 and k != "rolled"], KEPT["corner"]))
PANELS = [("square, racked back", f"FLAT, RACKED FULLY BACK (Yd {FP_Y}mm)"), ("square, Yd 1400", "FLAT, Yd 1400mm"), ("square, mid-rail", f"FLAT, MID-RAIL (Yd {MID:.0f}mm)"),
          ("tilt 20°", "TILT 20°, TOP FORWARD, AT MID-RAIL"), (f"tilt {MAX_TILT_DEG:g}°", f"TILT {MAX_TILT_DEG:g}°, TOP FORWARD, AT MID-RAIL"), ("square, fully forward", f"FLAT, FULLY FORWARD (Yd {FP_FLAT_MIN}mm)"),
          ("swing 12°", "SWING 12°, LEFT SIDE FORWARD, AT MID-RAIL"), (f"swing {MAX_SWING_DEG:g}°", f"SWING {MAX_SWING_DEG:g}°, LEFT SIDE FORWARD, AT MID-RAIL"),
          (f"tilt {MAX_TILT_DEG:g}°, swing {MAX_SWING_AT_FULL_TILT:g}°", f"TILT {MAX_TILT_DEG:g}° WITH SWING {MAX_SWING_AT_FULL_TILT:g}°, AT MID-RAIL")]
GX, GZ = 620, 760                                                          # gaps between the pictures on the sheet
WALL_PAST, TABLE_W = 150, 4900


def coverage_map(ax, x, z, key, title):
    m = KEPT[key]
    ax.imshow(m, origin="lower", extent=(x, x + FP_IMAGE_W, z, z + FP_IMAGE_H), cmap=LIGHT, vmin=0, vmax=100, interpolation="nearest", zorder=2)
    draw_rect(ax, x, z, FP_IMAGE_W, FP_IMAGE_H, fc="none", lw=1.2, zorder=5)
    black, dim = 100 * (m == 0).mean(), 100 * ((m > 0) & (m < 99)).mean()
    said = "whole picture lit in full" if black + dim < 0.05 else f"no light {black:.1f}%  ·  part shaded {dim:.1f}%"
    ax.text(x, z + FP_IMAGE_H + 300, title, fontsize=8.5, fontweight="bold", color=C_OUT, va="center")
    ax.text(x, z + FP_IMAGE_H + 125, said, fontsize=8, color=C_DIM, va="center")


def diagonal(ax, x, y):
    """The section through the pinhole along the picture's diagonal, the direction its corners lie in."""
    half = math.hypot(FP_IMAGE_W, FP_IMAGE_H) / 2
    cx, eye = x + half, y + PH_INBOARD
    at = lambda reach: half / (reach - PH_INBOARD)
    full, last = at(FP_LIT_FULL_YD), at(FP_LIT_CORNER_YD)
    for s in (-1, 1):
        ax.fill([cx, cx + s * half, cx + s * half], [eye, y + FP_LIT_CORNER_YD, y + FP_LIT_FULL_YD], fc="#B08020", ec="none", alpha=0.75, zorder=3)
    ax.fill([cx, cx - half, cx - half, cx + half, cx + half], [eye, y + FP_LIT_FULL_YD, y + FP_Y, y + FP_Y, y + FP_LIT_FULL_YD], fc="#FFF0C0", ec="none", zorder=2)
    ax.plot([x - WALL_PAST, x + 2 * half + WALL_PAST], [y, y], color=C_OUT, lw=2.4, zorder=6)
    ax.plot(cx, eye, "o", color="#CC2020", ms=6, zorder=8)
    draw_cl_v(ax, cx, y, y + FP_Y + 90)
    for d, ls in ((FP_Y, "-"), (FP_LIT_FULL_YD, "--"), (FP_LIT_CORNER_YD, ":")):
        ax.plot([x, x + 2 * half], [y + d] * 2, color=C_CL, lw=1.8 if ls == "-" else 1.3, ls=ls, zorder=7)
    draw_dim_v(ax, x - 330, y, y + FP_LIT_CORNER_YD, f"{FP_LIT_CORNER_YD}mm", fs=7.5)
    draw_dim_v(ax, x - 760, y, y + FP_LIT_FULL_YD, f"{FP_LIT_FULL_YD}mm", fs=7.5)
    draw_dim_v(ax, x + 2 * half + 330, y, y + FP_Y, f"{FP_Y}mm", fs=7.5)
    draw_dim_h(ax, x, x + 2 * half, y - 230, f"PICTURE DIAGONAL {2 * half:.0f}mm", fs=7.5)
    for s in (-1, 1):
        ax.text(cx + s * half * 0.55, y + 0.40 * FP_LIT_CORNER_YD, "no light", ha="left" if s > 0 else "right", va="center", fontsize=7.5, color=C_DIM)
    ax.text(cx + 60, y + 1750, "full light", ha="left", va="center", fontsize=7.5, color=C_DIM)
    leader(ax, cx + half * 0.80, y + PH_INBOARD + half * 0.80 / ((full + last) / 2), cx + half * 0.62, y + 300, "part shaded", fs=7.5)
    leader(ax, cx, eye, cx - half * 0.55, y + 170, "Pinhole", fs=7.5, color="#CC2020")
    ax.text(x, y + FP_Y + 390, "HOW FAR BACK THE FLAT FILM MUST STAND", fontsize=9, fontweight="bold", color=C_OUT)
    ax.text(x, y + FP_Y + 210, "Section along the picture's diagonal, seen from above. Depths from the pinhole wall.", fontsize=7.5, color=C_DIM)


def rolled_table(ax, x, y):
    ax.text(x, y, "TILTED OR SWUNG, THEN ROLLED FULLY BACK", fontsize=9, fontweight="bold", color=C_OUT)
    ax.text(x, y - 180, "All four skates rolled back together until the first is 50mm short of its rack-back stop.", fontsize=7.5, color=C_DIM)
    cols, row = (0, 900, 1800, 3000, 3900), 178
    top = y - 420
    for c, h in zip(cols, ("Tilt", "Swing", "Center at", "No light", "Part shaded")):
        ax.text(x + c, top, h, fontsize=7.8, fontweight="bold", color=C_OUT, va="center")
    ax.plot([x, x + TABLE_W], [top - row / 2] * 2, color=C_OUT, lw=0.8)
    for i, (tilt, swing, back, black, dim) in enumerate(KEPT["rolled"]):
        z = top - row * (i + 1)
        for c, v in zip(cols, (f"{tilt:g}°", f"{swing:g}°", f"Yd {back:.0f}mm", f"{black:.1f}%", f"{dim:.1f}%")):
            ax.text(x + c, z, v, fontsize=7.8, color=C_OUT if black < 0.05 else "#A02020", va="center")


def draw_sheet1():
    wide = 3 * FP_IMAGE_W + 2 * GX
    base = 3700                                                             # the maps stand above the section and the table
    x0, x1, z0, z1 = -1000, wide + 300, -500, base + 3 * (FP_IMAGE_H + GZ) + 250
    fig = plt.figure(figsize=(18, 18 * (z1 - z0) / (x1 - x0) + 2.1))
    fig.patch.set_facecolor(BG)
    h = fig.get_figheight()
    ax = fig.add_axes([0, 2.1 / h, 1, 1 - 2.1 / h])
    ax.axis("off")
    for i, (key, title) in enumerate(PANELS):
        coverage_map(ax, (i % 3) * (FP_IMAGE_W + GX), base + (2 - i // 3) * (FP_IMAGE_H + GZ), key, title)
    ax.text(0, z1 - 60, "Each picture is seen from the pinhole, cargo doors at the left. Pale: full light. Brown: part shaded by the holder. Black: no light.", fontsize=8.5, color=C_OUT, va="center")
    draw_dim_h(ax, 0, FP_IMAGE_W, base - 170, f"{FP_IMAGE_W}mm", fs=7.5)
    draw_dim_v(ax, -220, base, base + FP_IMAGE_H, f"{FP_IMAGE_H}mm", fs=7.5)
    diagonal(ax, 0, 150)
    rolled_table(ax, 7000, base - 750)
    ax.set_xlim(x0, x1)
    ax.set_ylim(z0, z1)
    ax.set_aspect("equal")
    draw_notes_panel(fig, [0.05, 0.75 / h, 0.9, 1.25 / h], [
        "NOTES",
        f"1. Traced through the holder as built: Ø{PH_D}mm pinhole, {PDH_CARRIER_CSK}° carrier countersink, star knobs, bores and wall cut. Other directions of tilt and swing mirror those shown.",
        f"2. What makes the black: to the sides the edge of the cut in the container wall (from {DARK[0]:g}° off the axis), on the diagonals the star knobs (from {DARK.min():g}°), above and below the pinhole carrier (from {DARK[-1]:g}°).",
        f"3. Shading is the holder's only. Light also falls off naturally toward the edges: the corners get {100 * CORNER['square, racked back']:.0f}% of the center's light racked back, {100 * CORNER['square, Yd 1400']:.0f}% at Yd 1400mm.",
        "4. No fixed equipment shades a lit part of the picture in these positions, except the recycled-water pipe below the pinhole, 0.1% of the picture with the film fully forward.",
    ], fs=8)
    tb = fig.add_axes([0.03, 0, 0.94, 0.75 / h])
    tb.axis("off")
    title_block(tb, "SHEET 1 OF 1", drawing_title="IMAGE COVERAGE", subtitle="LIGHT ON THE PICTURE BY FILM POSITION", scale_note="PICTURES AND SECTION TO ONE SCALE", doc_id="TBS-001 · Pinhole Disc Holder", height=0.8)
    out = f"{DIAGRAMS_DIR}/image-coverage.png"
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"Saved: {out}")


if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    draw_sheet1()
