#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Component glyphs — front-elevation drawings of the ACTUAL selected parts.

So the panel diagrams read as manufacturing blueprints: each glyph matches its
real component (Powerwerx MC4 bulkhead, the weatherproof NEMA inlet, the Leviton
W5320 WR duplex under the 5981-UCL in-use cover, the 22mm mushroom E-stop),
not a generic box. Front-view renderings centred on (cx, cy); call from any
diagram generator. All dimensions are drawing units (the caller sets the scale)."""

import numpy as np
import matplotlib.patches as mpatches
from tbs_constants import C_OUT

C_MC4   = "#2D7A2D"
C_AC    = "#A07820"
C_NEMA  = "#FFF0CC"
C_ESTOP = "#C42B1C"
C_RING  = "#F2C200"


def draw_mc4_bulkhead(ax, cx, cy, r=8, positive=True, z=6):
    """Powerwerx MC4 panel-mount bulkhead — hex panel nut + round MC4 face + polarity."""
    col  = C_MC4 if positive else "#606060"
    face = "#C0E8C0" if positive else "#E4E4E4"
    ang  = np.linspace(0, 2 * np.pi, 7) + np.pi / 6      # hex panel nut
    ax.add_patch(mpatches.Polygon(list(zip(cx + r * 1.35 * np.cos(ang),
                                            cy + r * 1.35 * np.sin(ang))),
                 closed=True, fc="#B8B8C0", ec=C_OUT, lw=1.0, zorder=z))
    ax.add_patch(mpatches.Circle((cx, cy), r, fc=face, ec=col, lw=1.4, zorder=z + 0.5))
    ax.text(cx, cy, "+" if positive else "−", ha="center", va="center",
            fontsize=8, fontweight="bold", color=col if positive else C_OUT, zorder=z + 1)


def draw_nema_inlet(ax, cx, cy, cover, body, screws, z=6):
    """Leviton 5278-CWP power INLET (male) on its side: well diameter `body`, flip cover and screw pattern as (w, h) (mm); two flat
    blades + ground pin under the clear cover."""
    (w, h), (sw, sh) = cover, screws
    # flanged body (the part bolted to the panel)
    ax.add_patch(mpatches.Circle((cx, cy), body / 2, fc=C_NEMA, ec=C_AC, lw=1.4, zorder=z))
    for i in (-1, 1):
        for j in (-1, 1):
            ax.add_patch(mpatches.Circle((cx + i * sw / 2, cy + j * sh / 2), 2.6, fc="#8A8F96", ec=C_OUT, lw=0.8, zorder=z))
    # inlet face: two flat male blades + round ground pin
    for dx in (-7, 7):
        ax.add_patch(mpatches.Rectangle((cx + dx - 1.6, cy - 2), 3.2, 14,
                     fc="#909098", ec=C_OUT, lw=0.8, zorder=z + 0.4))
    ax.add_patch(mpatches.Circle((cx, cy - 9), 3.2, fc="#909098", ec=C_OUT, lw=0.8, zorder=z + 0.4))
    # weatherproof cover IN PLACE across the face (translucent, contents visible)
    ax.add_patch(mpatches.FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                 boxstyle="round,pad=0,rounding_size=12", fc="#EAF4FF", ec="#5A7A9A",
                 lw=1.4, alpha=0.6, zorder=z + 1.2))


def draw_wr_duplex_outlet(ax, cx, cy, body, strap, cover, screws, z=6):
    """Leviton W5320 WR duplex receptacle on its side under a 5981-UCL in-use cover: body, strap and cover as (w, h), screws the pitch (mm)."""
    (w, h), (sw, sh), (cw, ch) = body, strap, cover
    ax.add_patch(mpatches.FancyBboxPatch((cx - cw / 2, cy - ch / 2), cw, ch, boxstyle="round,pad=0,rounding_size=6", fc="#EAF4FF", ec="#5A7A9A",
                                         lw=1.4, alpha=0.6, zorder=z - 0.4))          # clear in-use cover
    ax.add_patch(mpatches.Rectangle((cx - sw / 2, cy - sh / 2), sw, sh, fc="#C4C8CC", ec=C_OUT, lw=0.9, zorder=z))
    ax.add_patch(mpatches.Rectangle((cx - w / 2, cy - h / 2), w, h, fc=C_NEMA, ec=C_AC, lw=1.4, zorder=z + 0.1))
    for rx in (cx - w * 0.27, cx + w * 0.27):               # two receptacles, turned with the strap
        ax.add_patch(mpatches.Ellipse((rx, cy), w * 0.42, h * 0.84, fc="white", ec=C_AC, lw=1.0, zorder=z + 0.4))
        for dy in (-h * 0.18, h * 0.18):
            ax.add_patch(mpatches.Rectangle((rx - w * 0.02, cy + dy - h * 0.04), w * 0.12, h * 0.08, fc="#333333", ec="none", zorder=z + 0.6))
        ax.add_patch(mpatches.Circle((rx - w * 0.1, cy), h * 0.07, fc="#333333", ec="none", zorder=z + 0.6))
    for s in (-1, 1):
        ax.add_patch(mpatches.Circle((cx + s * screws / 2, cy), 2.6, fc="#8A8F96", ec=C_OUT, lw=0.8, zorder=z + 0.6))


def draw_estop_22mm(ax, cx, cy, r=20, z=6):
    """22mm red mushroom E-stop on a safety-yellow bezel."""
    ax.add_patch(mpatches.Circle((cx, cy), r * 1.3, fc=C_RING, ec=C_OUT, lw=1.4, zorder=z))
    ax.add_patch(mpatches.Circle((cx, cy), r, fc=C_ESTOP, ec="#7A1810", lw=1.4, zorder=z + 0.4))
    ax.add_patch(mpatches.Circle((cx, cy), r * 0.55, fc="#D8382A", ec="none", zorder=z + 0.5))
    ax.text(cx, cy - r - 12, "STOP", ha="center", va="top", fontsize=6.5,
            fontweight="bold", color=C_ESTOP, zorder=z + 1)
