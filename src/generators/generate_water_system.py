#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_water_system.py
Generates four engineering diagrams for the cyanotype processing water system:
  Sheet 1 — System flow schematic (three-system P&ID overview)
  Sheet 2 — Tank & filter skid layout plan (dimensioned arrangement)
  Sheet 3 — Processing tray drainage plan (slope direction, flow arrows, drain)
  Sheet 4 — Processing tray drain cross-section (elevation through drain fitting)

Output:
  water-system-sheet1.png  (1800 x 1200 px, 150 dpi)
  water-system-sheet2.png  (1800 x 1200 px, 150 dpi)
  water-system-sheet3.png  (1800 x 1200 px, 150 dpi)
  water-system-sheet4.png  (1800 x 1200 px, 150 dpi)
"""

import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.gridspec import GridSpec
from tbs_constants import PROC_TRAY_LAP_DROP, C_PIPE_FITTING, C_LEN, C_WID, WALL_T, CORRIDOR_YD_NEAR, CORRIDOR_W, EQPANEL_T, BB_OD, PWP_PANEL_X0, PWP_PANEL_X1, PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_YD, TAP_X, SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_X_R, SPRAY_BEAM_TUBE_L, PROC_TRAY_YD_FAR, IBC_COL_X, IBC_W, IBC_D, ZONE_L_END, ZONE_R_START, BLUE_IBC_Y, IBC_FAR_Y, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_W, PROC_TRAY_D, PROC_TRAY_YD_NEAR, PROC_TRAY_RIM, PROC_TRAY_PITCH, PROC_TRAY_DRAIN_X, PROC_TRAY_DRAIN_YD, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, PROC_TRAY_SUMP_Z, PROC_TRAY_SHIM_W, PROC_TRAY_WELL_DEPTH, PROC_TRAY_SHEET_T, PROC_TRAY_SLOPE, PROC_TRAY_GUTTER_SLOPE, PROC_TRAY_GUTTER_Z_END, PROC_TRAY_GUTTER_Z_CENTER, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_GUTTER_W, PROC_TRAY_FLOOR_Z_HIGH, PROC_TRAY_PANEL_N, PROC_TRAY_PANEL_WS, PROC_TRAY_PANEL_X0, PROC_TRAY_SEAMS_X, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R, tray_floor_z, tray_sheet_z, tray_gutter_floor_z, WALKWAY_W, WALKWAY_NEAR_YD, WALKWAY_FAR_YD, C_BLUE_IBC, C_BROWN_IBC, C_WASTE_IBC, C_PUMP, DIAGRAMS_DIR
import os
from tbs_title_block import title_block
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
import generate_corridor_water_panel as cwp
from tbs_drawing import (draw_dim_h, draw_dim_v, leader, draw_notes, draw_mixed_pipe, fmt_mm, fmt_num,
                         draw_pipe_path as _tbs_pipe_path,
                         draw_pipe_end as _tbs_pipe_end)
from tbs_constants import FP_IMAGE_W, FP_IMAGE_H, DIAGRAM_DPI, C_DIM, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE
from tbs_constants import PUMP_PIPE_OD, LG_R441008, COUPLING_HALF, PICKUP_STRAINER_GAP

# ── Color palette ────────────────────────────────────────────────────────────
C_BLUE   = C_PIPE_FRESH     # clean water — Blue system
C_BROWN  = C_PIPE_RECYCLE   # used / recycled water — Brown system
C_BLACK  = C_PIPE_WASTE     # waste water — Black system
C_BLUE_L = "#D6E9F8"   # blue system fill (light)
C_BROWN_L= "#F0E0CC"   # brown system fill (light)
C_BLACK_L= "#DDDDDD"   # black system fill (light)
C_PROC   = "#E8F5E9"   # processing area fill
C_FILT   = "#FFF9C4"   # filter skid fill
C_FRAME  = "#444444"   # drawing frame
C_TEXT   = "#111111"
C_TITLE  = "#1A237E"

LW_PIPE  = 2.8         # pipe linewidth
LW_THIN  = 1.2

# ── Helper: draw a pipe segment ───────────────────────────────────────────────
def pipe(ax, x1, y1, x2, y2, color=C_BLUE, lw=LW_PIPE, style="-", zorder=3):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=style,
            solid_capstyle="round", zorder=zorder)

def arrow_pipe(ax, x1, y1, x2, y2, color=C_BLUE, lw=LW_PIPE, zorder=4):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=lw, mutation_scale=14),
                zorder=zorder)

def box(ax, x, y, w, h, fc="white", ec=C_FRAME, lw=1.2, zorder=2, radius=0.5):
    r = FancyBboxPatch((x - w/2, y - h/2), w, h,
                       boxstyle=f"round,pad={radius}",
                       fc=fc, ec=ec, lw=lw, zorder=zorder)
    ax.add_patch(r)

def tank(ax, x, y, w, h, fc="white", ec=C_FRAME, label="", sublabel="",
         lw=1.4, zorder=2):
    """Draw an IBC-tote-style tank (rectangle with fill level indicator)."""
    rect = plt.Rectangle((x - w/2, y - h/2), w, h, fc=fc, ec=ec, lw=lw, zorder=zorder)
    ax.add_patch(rect)
    # legs
    leg_h = 0.75
    for dx in [-w/2 + 0.5, w/2 - 0.5]:
        ax.plot([x + dx, x + dx], [y - h/2 - leg_h, y - h/2],
                color=ec, lw=lw, zorder=zorder)
    # label
    if label:
        ax.text(x - w/2 + 1.8, y + 13.75, label, ha="left", va="center",
                fontsize=7.5, fontweight="bold", color=C_TEXT, zorder=zorder + 1)
    if sublabel:
        ax.text(x, y - 1.5, sublabel, ha="center", va="center", fontsize=6.5, color="#555555",
                bbox=dict(fc=fc, ec="none", pad=0.8), zorder=zorder + 4)   # breaks a dip tube drawn through it

def pump(ax, x, y, color=C_BLUE, zorder=5, r=2.8125):
    """Draw a centrifugal pump symbol (circle with triangle arrow)."""
    circ = plt.Circle((x, y), r, fc="white", ec=color, lw=2.8, zorder=zorder)
    ax.add_patch(circ)
    # Triangle inside
    tri = plt.Polygon([(x - r*0.55, y - r*0.55),
                       (x - r*0.55, y + r*0.55),
                       (x + r*0.65, y)],
                      fc=color, ec=color, zorder=zorder + 1)
    ax.add_patch(tri)

CAP_W, CAP_H = 8, 2.2


def breather(ax, vx, ytop):
    """Passive 2in pressure/vacuum breather on the tote top (CPP HMVMN20MM027): a short stem + a mushroom hood."""
    pipe(ax, vx, ytop, vx, ytop + 2, C_PIPE_FITTING, lw=1.2, zorder=6)
    ax.plot([vx - 1.6, vx - 1.6, vx + 1.6, vx + 1.6], [ytop + 1.4, ytop + 2.8, ytop + 2.8, ytop + 1.4],
            color=C_PIPE_FITTING, lw=1.4, zorder=6)


def top_cap(ax, cx, ytop, color, vent_dx=-9):
    """Tote's 6in two-port top cap (2in NPT ports) + the tote's breather on the bottle top beside it, `vent_dx`
    from the cap center. Returns the cap's top Y."""
    ax.add_patch(plt.Rectangle((cx - CAP_W / 2, ytop), CAP_W, CAP_H, fc="white", ec=color, lw=1.4, zorder=6))
    if vent_dx is not None:
        breather(ax, cx + vent_dx, ytop)
    return ytop + CAP_H


def valve(ax, x, y, color=C_BLUE, zorder=5, size=1.5, label="V"):
    """Draw a ball valve symbol (bowtie inside white circle)."""
    r = size * 1.6
    circ = plt.Circle((x, y), r, fc="white", ec=color, lw=2.0, zorder=zorder)
    ax.add_patch(circ)
    tri1 = plt.Polygon([(x - size, y - size),
                        (x - size, y + size),
                        (x, y)],
                       fc=color, ec=color, alpha=0.85, zorder=zorder + 1)
    tri2 = plt.Polygon([(x + size, y - size),
                        (x + size, y + size),
                        (x, y)],
                       fc=color, ec=color, alpha=0.85, zorder=zorder + 1)
    ax.add_patch(tri1)
    ax.add_patch(tri2)

def flex_conn(ax, x, y, color=C_BLUE, zorder=7, n=4, amp=1.5, length=7.5, horiz=False):
    """Flexible-connector symbol — a short coil marking the ½" flex jumper fitted at
    each IBC tote penetration and pump port. It de-couples the fixed tote from the semi-rigid
    plumbing panel so the solvent-weld PVC joints don't fatigue over time."""
    t = np.linspace(0, 1, 60)
    if horiz:
        xs = x - length / 2 + t * length
        ys = y + amp * np.sin(2 * np.pi * n * t)
    else:
        ys = y - length / 2 + t * length
        xs = x + amp * np.sin(2 * np.pi * n * t)
    ax.plot(xs, ys, color=color, lw=1.8, zorder=zorder, solid_capstyle="round")

def diverter(ax, x, y, color=C_BLUE, zorder=5, size=1.875, branch="up", label="DV"):
    """Draw a 3-way diverter valve symbol — a ball-valve bowtie (two triangles
    tip-to-tip in a white circle) PLUS a third triangle pointing to the branch
    port, so it reads as a 3-port diverter rather than a 2-port ball valve.
    branch in {"up","down","left","right"} selects the branch-port direction.
    Drawn in the same style/scale as valve() (circle radius = size * 1.6)."""
    r = size * 1.6
    circ = plt.Circle((x, y), r, fc="white", ec=color, lw=2.0, zorder=zorder)
    ax.add_patch(circ)
    # Bowtie — the two through-port triangles (left+right, tips meeting at center)
    tri1 = plt.Polygon([(x - size, y - size),
                        (x - size, y + size),
                        (x, y)],
                       fc=color, ec=color, alpha=0.85, zorder=zorder + 1)
    tri2 = plt.Polygon([(x + size, y - size),
                        (x + size, y + size),
                        (x, y)],
                       fc=color, ec=color, alpha=0.85, zorder=zorder + 1)
    ax.add_patch(tri1)
    ax.add_patch(tri2)
    # Third (branch) triangle — apex at center, base out at the branch port.
    bdir = {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)}[branch]
    bx, by = bdir
    px, py = -by, bx                    # perpendicular (base spread direction)
    base1 = (x + bx*size + px*size, y + by*size + py*size)
    base2 = (x + bx*size - px*size, y + by*size - py*size)
    tri3 = plt.Polygon([base1, base2, (x, y)],
                       fc=color, ec=color, alpha=0.85, zorder=zorder + 1)
    ax.add_patch(tri3)

def check_valve(ax, x, y, dx, dy, color=C_BROWN, zorder=6, size=2.125):
    """Check / non-return valve (anti-siphon): a triangle pointing DOWNSTREAM
    (the permitted flow direction) seated against a stop bar it cannot pass."""
    L = (dx**2 + dy**2) ** 0.5
    ux, uy = dx / L, dy / L            # downstream unit vector
    px, py = -uy, ux                   # perpendicular
    base1 = (x - ux*size + px*size, y - uy*size + py*size)
    base2 = (x - ux*size - px*size, y - uy*size - py*size)
    apex  = (x + ux*size, y + uy*size)
    ax.add_patch(plt.Polygon([base1, base2, apex], fc=color, ec=color, zorder=zorder))
    ax.plot([apex[0] + px*size, apex[0] - px*size],
            [apex[1] + py*size, apex[1] - py*size],
            color=color, lw=2.4, solid_capstyle="round", zorder=zorder + 1)

def filter_sym(ax, x, y, color=C_FILT, zorder=4, label="F"):
    """Draw a filter symbol (pentagon/diamond)."""
    size = 3.15
    h    = 4.05
    pts  = [(x, y + h*0.6),
            (x + size*0.7, y + h*0.2),
            (x + size*0.5, y - h*0.5),
            (x - size*0.5, y - h*0.5),
            (x - size*0.7, y + h*0.2)]
    poly = plt.Polygon(pts, fc=color, ec=C_FRAME, lw=1.5, zorder=zorder)
    ax.add_patch(poly)
    ax.text(x, y, label, ha="center", va="center", fontsize=6.4, zorder=zorder + 1,
            fontweight="bold")

def ext_port(ax, x, y, color=C_BLUE, zorder=5, label="F1", size=3):
    """Draw an external bulkhead port symbol — hexagon (flange) with line stub."""
    # Hexagon
    angles = np.linspace(0, 2 * np.pi, 7)
    hx = x + size * np.cos(angles)
    hy = y + size * np.sin(angles)
    poly = plt.Polygon(np.column_stack([hx, hy]),
                        fc="white", ec=color, lw=2.2, zorder=zorder)
    ax.add_patch(poly)
    ax.text(x, y, label, ha="center", va="center", fontsize=5.5,
            fontweight="bold", color=color, zorder=zorder + 1)

def note(ax, x, y, txt, fs=6.5, color=C_TEXT):
    ax.text(x, y, txt, ha="left", va="center", fontsize=fs, color=color,
            zorder=10)

def pipe_bridge(ax, x, y, direction='h', r=3.5, color=C_FRAME, lw=LW_PIPE,
                zorder=11, bg='white', style='-'):
    """Draw a pipe-crossing bridge hump on the 'over' pipe.
    direction: 'h' = bridging pipe is horizontal (arc humps upward)
               'v' = bridging pipe is vertical (arc humps rightward)
    bg: fill color under the arc — match to the zone background.
    """
    if direction == 'h':
        theta = np.linspace(0, np.pi, 40)
        bx = x + r * np.cos(theta)
        by = y + r * np.sin(theta)
    else:
        theta = np.linspace(-np.pi / 2, np.pi / 2, 40)
        bx = x + r * np.cos(theta)
        by = y + r * np.sin(theta)
    ax.fill(bx, by, color=bg, zorder=zorder - 1)
    ax.plot(bx, by, color=color, lw=lw, ls=style, zorder=zorder, solid_capstyle='round')


TOTAL_SHEETS = 4


def _save(fig, stem):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, f'{stem}.png')
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f'  {png} saved')


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — SYSTEM FLOW SCHEMATIC (P&ID overview)
# ═══════════════════════════════════════════════════════════════════════════════


def draw_sheet1():
    Z_FOOT = -45      # sheet extended below the zones: legend/symbol boxes + the title block
    fig1, ax1 = plt.subplots(figsize=(18, 12 * (300 - Z_FOOT) / 300))
    ax1.set_xlim(0, 450)
    ax1.set_ylim(Z_FOOT, 300)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_facecolor("white")
    fig1.patch.set_facecolor("white")

    # ── Title block ───────────────────────────────────────────────────────────────
    ax1.add_patch(plt.Rectangle((0, Z_FOOT), 450, 300 - Z_FOOT, fc="white", ec=C_FRAME, lw=2))
    title_block(ax1, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="WATER SYSTEM",
                subtitle="System flow schematic (P&ID) — closed recycle loop",
                scale_note="Not to scale",
                doc_id="TBS-001 · Water System")

    # ── Zone fills ────────────────────────────────────────────────────────────────
    ax1.add_patch(plt.Rectangle((7.5, 32.5), 112.5, 235, fc=C_BLUE_L, ec=C_BLUE, lw=1.5, alpha=0.45, zorder=1))
    ax1.text(63.75, 262.5, "BLUE — CLEAN WATER (ISOLATED)", ha="center", fontsize=8, fontweight="bold", color=C_BLUE, zorder=5)
    ax1.add_patch(plt.Rectangle((125.5, 32.5), 114.5, 235, fc=C_BROWN_L, ec=C_BROWN, lw=1.5, alpha=0.45, zorder=1))
    ax1.text(182.75, 262.5, "BROWN — USED WATER (BUFFER · FILTERS · RECYCLED SPRAY)", ha="center", fontsize=6.4, fontweight="bold", color=C_BROWN, zorder=5)
    ax1.add_patch(plt.Rectangle((247.5, 32.5), 87.5, 235, fc=C_BLACK_L, ec=C_BLACK, lw=1.5, alpha=0.35, zorder=1))
    ax1.text(291.25, 262.5, "BLACK — WASTE WATER", ha="center", fontsize=8, fontweight="bold", color=C_BLACK, zorder=5)
    ax1.add_patch(plt.Rectangle((340, 32.5), 102.5, 235, fc=C_PROC, ec="#388E3C", lw=1.5, alpha=0.6, zorder=1))
    ax1.text(391.25, 262.5, "PROCESSING AREA", ha="center", fontsize=8, fontweight="bold", color="#2E7D32", zorder=5)

    # ── Shared geometry + the FOUR well-separated horizontal run lanes ────────────
    W_X = 291.25; W_Y = 187.5; W_W = 35; W_H = 35
    VR = 2.4; PR = 2.8125; DVR = 3
    L_FEED  = 60    # DV-02 -> filter feed (low, below the skid)
    L_RECY  = 111.25    # recycled-brown spray (ACC-02 -> selector)
    L_FRESH = 127.5    # blue fresh supply (ACC-01 -> chem prep + selector)
    L_DVREC = 153.75    # DV-01 recycle -> IBC-3 buffer (dashed)
    L_REJECT = 87.5    # DV-01 → CV-2 → the merge tee on the waste riser
    WASTE_LO = 76.25   # DV-02 heavy-contam waste run (= DV02_Y, so the black branch runs straight, no dog-leg)
    IBC3_RISER = 192.5
    WRX = W_X - W_W / 2 - 7.5       # waste inflow riser X — just LEFT of IBC-4 (outside the wall), so it elbows IN
    SEL_X, SEL_Y = 342.5, L_FRESH    # selector on the fresh line (blue enters straight — no dog-leg)
    BV06_Y = 185                     # BV-06 on the selector output riser, between the flow arrow and the spray-bar turn

    # ═══ BLUE SYSTEM — clean, fully ISOLATED from recycle/waste ═════════════════════
    tank(ax1, 37.5, 187.5, 35, 35, fc="#BBDEFB", ec=C_BLUE_IBC, lw=2, label="IBC-1", sublabel="264 gal (1000L)\nCLEAN A (~900L)")
    tank(ax1, 82.5, 187.5, 35, 35, fc="#BBDEFB", ec=C_BLUE_IBC, lw=2, label="IBC-2", sublabel="264 gal (1000L)\nCLEAN B (~900L)")
    caps = [top_cap(ax1, bx, 205, C_BLUE) for bx in (37.5, 82.5)]
    # Top-tier bottom outlets face the film plane's travel envelope, so their valves stay shut + capped: both Blue totes
    # fill AND draw through their top caps (outer port = fill, inner port = dip tube; breather beside the cap).
    for bx in (37.5, 82.5):
        pipe(ax1, bx, 170, bx, 167.5, C_PIPE_FITTING, lw=1.6)
        ax1.plot([bx - 1.6, bx + 1.6], [167.5, 167.5], color=C_PIPE_FITTING, lw=2.4, zorder=6)
        ax1.text(bx, 165.5, "OUTLET VALVE\nSHUT + CAPPED", ha="center", va="top", fontsize=4.4, color=C_BLUE, style="italic")

    # X1 → CV-1 → fill tee → BV-16 (IBC-1) / BV-17 (IBC-2) → each cap's outer port (fill one tote, then the other)
    FX, FILL_Y = 60, 226
    ext_port(ax1, FX, 241.25, color=C_BLUE, label="X1")
    ax1.text(FX, 249.5, "EXT. FILL\n2\" NPT\nPRESSURIZED", ha="center", fontsize=5.5, color=C_BLUE, style="italic")
    pipe(ax1, FX, 238.25, FX, FILL_Y, C_BLUE)
    check_valve(ax1, FX, 235.3, 0, -25, color=C_BLUE)
    flex_conn(ax1, FX, 229.6, color=C_BLUE, length=4)
    ax1.text(FX - 4.5, 235.3, "CV-1", ha="right", va="center", fontsize=5.5, color=C_BLUE)
    ax1.plot([FX], [FILL_Y], "o", ms=4.5, color=C_BLUE, zorder=6)
    for px, tag, side in ((35.5, "BV-16", "right"), (84.5, "BV-17", "left")):
        pipe(ax1, FX, FILL_Y, px, FILL_Y, C_BLUE)
        pipe(ax1, px, FILL_Y, px, caps[0], C_BLUE)
        valve(ax1, px, 220.5, color=C_BLUE)
        ax1.text(px + (-3.75 if side == "right" else 3.75), 220.5, tag, ha=side, va="center", fontsize=5.6, color=C_BLUE)
        flex_conn(ax1, px, 213.5, color=C_BLUE, length=4)
        arrow_pipe(ax1, px, caps[0] + 3.2, px, caps[0] + 0.5, color=C_BLUE)
    ax1.text(14, 233, "X1 FILL → BV-16 (IBC-1) /\nBV-17 (IBC-2): fill one tote,\nthen the other", ha="left", va="center", fontsize=5.0, color=C_BLUE, style="italic")

    # Dip tubes (inner ports) → BV-12 / BV-13 → shared suction tee → down between the totes → BV-01 → P-01.
    # Draw with both open: the fuller tote supplies more, so the pair levels while P-01 runs.
    DRAW_Y, P01_Y = 213, 145
    for dx, tag, vx, fx in ((39.5, "BV-12", 50, 44.5), (80.5, "BV-13", 70, 75.5)):
        pipe(ax1, dx, 205, dx, 173, C_BLUE, lw=1.4, style="--")
        pipe(ax1, dx, caps[0], dx, DRAW_Y, C_BLUE)
        pipe(ax1, dx, DRAW_Y, FX, DRAW_Y, C_BLUE)
        valve(ax1, vx, DRAW_Y, color=C_BLUE)
        ax1.text(vx, DRAW_Y + 3.6, tag, ha="center", va="bottom", fontsize=5.6, color=C_BLUE)
        flex_conn(ax1, fx, DRAW_Y, color=C_BLUE, length=4, horiz=True)
    ax1.text(39.5 + 1.5, 176, "DIP\nTUBE", ha="left", va="bottom", fontsize=4.2, color=C_BLUE, style="italic")
    ax1.plot([FX], [DRAW_Y], "o", ms=4.5, color=C_BLUE, zorder=6)
    pipe(ax1, FX, DRAW_Y, FX, P01_Y, C_BLUE)
    valve(ax1, FX, 150, color=C_BLUE)
    ax1.text(FX - 3.75, 150, "BV-01", ha="right", va="center", fontsize=6, color=C_BLUE)
    ax1.text(FX + 1.5, 157, "SHARED\nSUCTION", ha="left", va="center", fontsize=4.4, color=C_BLUE, style="italic")

    P01_X, ACC1_X = 80, 104
    pipe(ax1, 60, P01_Y, P01_X - PR, P01_Y, C_BLUE)
    pump(ax1, P01_X, P01_Y, color=C_PUMP)
    ax1.text(P01_X, P01_Y - 4, "P-01\n3.5 GPM open", ha="center", va="top", fontsize=6, color=C_PUMP)
    pipe(ax1, P01_X + PR, P01_Y, ACC1_X, P01_Y, C_BLUE)
    pipe(ax1, ACC1_X, P01_Y, ACC1_X, 138 + 5.25, C_BLUE)
    box(ax1, ACC1_X, 138, 20, 10.5, fc="#E3F2FD", ec=C_BLUE, lw=1.5); ax1.text(ACC1_X, 138, "ACC-01\n0.75L", ha="center", va="center", fontsize=6, color=C_BLUE)

    pipe(ax1, ACC1_X, 138 - 5.25, ACC1_X, L_FRESH, C_BLUE)
    flex_conn(ax1, ACC1_X, 130.2, color=C_BLUE, n=3, amp=1.05, length=3.6)
    pipe(ax1, ACC1_X, L_FRESH, SEL_X - 3.5, L_FRESH, C_BLUE)
    pipe_bridge(ax1, 160, L_FRESH, color=C_BLUE, lw=LW_PIPE, bg=C_BROWN_L)     # over the P-02/ACC-02 riser
    pipe_bridge(ax1, 242.5, L_FRESH, color=C_BLUE, lw=LW_PIPE, bg=C_BROWN_L)     # over DV-01 recycle riser
    pipe_bridge(ax1, WRX, L_FRESH, color=C_BLUE, lw=LW_PIPE, bg=C_BLACK_L)     # over waste riser
    ax1.text(196, L_FRESH + 4.5, '½" BLUE — FRESH SUPPLY', ha="left", fontsize=6.8, color=C_BLUE)

    # TAP-01 chem prep — RAISED to a short drop just below the fresh line, clear of every
    # brown/black horizontal (chem prep needs clean water, so it stays high on the isolated blue line)
    TAP_X, TAP_Y4 = 315, 122.9
    pipe(ax1, TAP_X, L_FRESH, TAP_X, TAP_Y4 + VR, C_BLUE); ax1.plot([TAP_X], [L_FRESH], "o", ms=4.5, color=C_BLUE, zorder=6)
    valve(ax1, TAP_X, TAP_Y4, color=C_BLUE)
    ax1.text(TAP_X + 5, 123.5, "BV-04", ha="left", va="center", fontsize=6, color=C_BLUE)
    pipe(ax1, TAP_X, TAP_Y4 - VR, TAP_X, TAP_Y4 - 3.9, C_BLUE)
    ax1.plot([TAP_X - 4.5, TAP_X + 4.5, TAP_X, TAP_X - 4.5], [TAP_Y4 - 3.9, TAP_Y4 - 3.9, TAP_Y4 - 6.9, TAP_Y4 - 3.9], color=C_BLUE, lw=2.0, solid_capstyle="round", zorder=5)
    ax1.add_patch(plt.Circle((TAP_X, TAP_Y4 - 8.4), 1.55, fc="white", ec=C_BLUE, lw=1.6, zorder=6))   # OPEN egress point
    ax1.text(TAP_X - 22, 117.5, "TAP-01\n(CHEM PREP)", ha="left", va="center", fontsize=5.6, color=C_BLUE)

    # ═══ BROWN SYSTEM — buffer + recycled-spray pump ═══════════════════════════════
    tank(ax1, 160, 205, 35, 35, fc="#D7CCC8", ec=C_BROWN_IBC, lw=2, label="IBC-3", sublabel="264 gal (1000L)\nUSED BUFFER")
    cap3 = top_cap(ax1, 160, 222.5, C_BROWN)

    # IBC-3 inflow = DV-01 recycle ONLY, through the top cap's 2in NPT port (mixes in the tote)
    RET3_Y = 233
    pipe(ax1, IBC3_RISER, L_DVREC, IBC3_RISER, RET3_Y, C_BROWN, style="--"); arrow_pipe(ax1, IBC3_RISER, 197.5, IBC3_RISER, 205, color=C_BROWN)
    pipe(ax1, IBC3_RISER, RET3_Y, 158, RET3_Y, C_BROWN, style="--"); arrow_pipe(ax1, 180, RET3_Y, 172, RET3_Y, color=C_BROWN)
    pipe(ax1, 158, RET3_Y, 158, cap3, C_BROWN, style="--"); arrow_pipe(ax1, 158, cap3 + 4, 158, cap3 + 0.5, color=C_BROWN)
    ax1.text(IBC3_RISER + 3.5, 222, "RECYCLE IN\n(from DV-01)\nvia TOP CAP", ha="left", va="center", fontsize=5.2, color=C_BROWN, style="italic")

    # IBC-3 draw = a dip tube in the cap's second port → BV-14 → shared tee → P-02 + P-05.
    # The bottom outlet sits under the film plane, so it is capped and kept only as a maintenance clean-out.
    TAP_Y, D3X, D3_HI = 172.5, 181, 228.5
    pipe(ax1, 162, 222.5, 162, 190.5, C_BROWN, lw=1.4, style="--")
    ax1.text(163.5, 191, "DIP\nTUBE", ha="left", va="bottom", fontsize=4.2, color=C_BROWN, style="italic")
    pipe(ax1, 162, cap3, 162, D3_HI, C_BROWN)
    pipe(ax1, 162, D3_HI, D3X, D3_HI, C_BROWN)
    pipe(ax1, D3X, D3_HI, D3X, TAP_Y, C_BROWN)
    pipe(ax1, D3X, TAP_Y, 160, TAP_Y, C_BROWN); ax1.plot([160], [TAP_Y], "o", ms=4.5, color=C_BROWN, zorder=6)
    flex_conn(ax1, D3X, 216, color=C_BROWN, length=4)
    valve(ax1, D3X, 203, color=C_BROWN)
    ax1.text(D3X + 3, 203, "BV-14", ha="left", va="center", fontsize=4.6, color=C_BROWN)
    arrow_pipe(ax1, D3X, 185, D3X, 180, color=C_BROWN)
    pipe(ax1, 160, 187.5, 160, 185, C_PIPE_FITTING, lw=1.6)
    ax1.plot([158.4, 161.6], [185, 185], color=C_PIPE_FITTING, lw=2.4, zorder=6)
    ax1.text(160, 183, "CLEAN-OUT\nCAPPED", ha="center", va="top", fontsize=4.4, color=C_BROWN, style="italic")
    ax1.text(165, 168.5, "→ P-02 + P-05", ha="left", va="center", fontsize=4.6, color=C_BROWN, style="italic")

    # P-02 recycled-spray leg: BV-03 → P-02 → ACC-02 → recycled-spray run → selector
    pipe(ax1, 160, TAP_Y, 160, 157.5 + VR, C_BROWN)
    valve(ax1, 160, 157.5, color=C_BROWN)
    ax1.text(164, 157.5, "BV-03", ha="left", fontsize=6, color=C_BROWN)
    P02_Y = 146
    pipe(ax1, 160, 157.5 - VR, 160, P02_Y + PR, C_BROWN)
    arrow_pipe(ax1, 160, 168, 160, 163.5, color=C_BROWN)
    pump(ax1, 160, P02_Y, color=C_PUMP)
    ax1.text(165, P02_Y, "P-02\n3.5 GPM open", ha="left", va="center", fontsize=6, color=C_PUMP)
    pipe(ax1, 160, P02_Y - PR, 160, 117.5 + 5.25, C_BROWN)
    box(ax1, 160, 118.5, 20, 10.5, fc="#EFEBE9", ec=C_BROWN, lw=1.5, zorder=3)
    ax1.text(160, 118.5, "ACC-02\n0.75L", ha="center", va="center", fontsize=6, color=C_BROWN)
    pipe(ax1, 160, 117.5 - 5.25, 160, L_RECY, C_BROWN)
    pipe(ax1, 160, L_RECY, SEL_X, L_RECY, C_BROWN)
    pipe_bridge(ax1, 242.5, L_RECY, color=C_BROWN, lw=LW_PIPE, bg=C_BROWN_L)     # under DV-01 recycle riser
    pipe_bridge(ax1, WRX, L_RECY, color=C_BROWN, lw=LW_PIPE, bg=C_BLACK_L)     # over waste riser
    arrow_pipe(ax1, 322.5, L_RECY, 332.5, L_RECY, color=C_BROWN)
    ax1.text(180, L_RECY + 4.25, '½" BROWN — RECYCLED SPRAY', ha="left", fontsize=6.2, color=C_BROWN)

    # P-05 buffer drain-out → exterior port X3
    BD_X = 131.6
    pipe(ax1, 160, TAP_Y, BD_X, TAP_Y, C_BROWN)
    pipe(ax1, BD_X, TAP_Y, BD_X, 188.75, C_BROWN)
    valve(ax1, BD_X, 191.25, color=C_BROWN); ax1.text(BD_X + 3.3, 191.25, "BV-02", ha="left", va="center", fontsize=5.2, color=C_BROWN)
    pipe(ax1, BD_X, 193.75, BD_X, 207.5 - PR, C_BROWN)
    pump(ax1, BD_X, 207.5, color=C_PUMP); ax1.text(BD_X + 3.8, 207.5, "P-05", ha="left", va="center", fontsize=5.2, color=C_PUMP)
    pipe(ax1, BD_X, 207.5 + PR, BD_X, 237.5, C_BROWN); arrow_pipe(ax1, BD_X, 232.5, BD_X, 236.25, color=C_BROWN)
    ext_port(ax1, BD_X, 241.25, color=C_BROWN, label="X3")
    ax1.text(BD_X + 3, 249.5, "EXT. DRAIN\n2\" NPT", ha="center", fontsize=5.5, color=C_BROWN, style="italic", va="bottom")

    # ═══ FILTER SKID (compact) — fed by DV-02 (P-04-driven); out via SV-01 → DV-01 ══
    ax1.add_patch(plt.Rectangle((130, 76.25), 95, 30, fc=C_FILT, ec="#F57F17", lw=1.5, alpha=0.8, zorder=1))
    ax1.text(177.5, 103, "FILTER SKID", ha="center", fontsize=7, fontweight="bold", color="#E65100")
    filter_sym(ax1, 150, 90, label="F1"); filter_sym(ax1, 177.5, 90, label="F2"); filter_sym(ax1, 205, 90, label="F3")
    ax1.text(150 + 4, 90, "5μm", ha="left", va="center", fontsize=5.4, color="#E65100")
    ax1.text(177.5 + 4, 90, "KDF-55", ha="left", va="center", fontsize=5.4, color="#E65100")
    ax1.text(205 + 4, 90, "GAC", ha="left", va="center", fontsize=5.4, color="#E65100")

    # feed into F1 bottom, serpentine F1→F2→F3, out F3 top → SV-01 → DV-01
    pipe(ax1, 150, L_FEED, 150, 86, C_BROWN); arrow_pipe(ax1, 150, 73, 150, 78.5, color=C_BROWN)   # feed rises into F1
    flex_conn(ax1, 150, 83.4, color=C_BROWN, n=3, amp=1.05, length=4)      # F1 inlet
    gauge_x, gauge_y, r = 150, L_FEED + 8, 2.5      # on the riser to F1, its dial to the left
    dial = gauge_x - 6 - r
    ax1.plot([gauge_x, dial + r], [gauge_y] * 2, color=C_BROWN, lw=2.0, zorder=4)
    ax1.add_patch(plt.Circle((dial, gauge_y), r, fc="white", ec=C_FRAME, lw=1.5, zorder=5))
    ax1.plot([dial, dial + 1.5], [gauge_y, gauge_y + 1.5], color=C_FRAME, lw=1.2, zorder=6)
    ax1.text(gauge_x + 3, gauge_y, "PRESSURE GAUGE\nF1 change at 12 PSI", ha="left", va="center", fontsize=5.4, color="#E65100")
    pipe(ax1, 150, 94, 150, 98.75, C_BROWN); pipe(ax1, 150, 98.75, 177.5, 98.75, C_BROWN); arrow_pipe(ax1, 160, 98.75, 170, 98.75, color=C_BROWN)
    pipe(ax1, 177.5, 98.75, 177.5, 94, C_BROWN); pipe(ax1, 177.5, 86, 177.5, 81.25, C_BROWN)
    pipe(ax1, 177.5, 81.25, 205, 81.25, C_BROWN); arrow_pipe(ax1, 187.5, 81.25, 197.5, 81.25, color=C_BROWN)
    pipe(ax1, 205, 81.25, 205, 86, C_BROWN); pipe(ax1, 205, 94, 205, 98.75, C_BROWN)
    pipe(ax1, 205, 98.75, 221.25, 98.75, C_BROWN); arrow_pipe(ax1, 214, 98.75, 219.5, 98.75, color=C_BROWN)
    flex_conn(ax1, 210, 98.75, color=C_BROWN, n=3, amp=1.05, length=4, horiz=True)   # F3 outlet
    pipe(ax1, 221.25, 98.75, 221.25, 87.5, C_BROWN)

    valve(ax1, 221.25, 87.5, color="#F9A825", size=1.25, label="SV"); pipe(ax1, 221.25, 85.5, 221.25, 80.5, C_BROWN)
    ax1.add_patch(plt.Circle((221.25, 78.75), 1.375, fc="white", ec="#E65100", lw=1.5, zorder=6))   # OPEN sample-egress point
    ax1.text(221.25, 73, "SV-01 · pH tap", ha="center", va="top", fontsize=5.2, color="#E65100")
    pipe(ax1, 221.25, 87.5, 242.5 - DVR, 87.5, C_BROWN); arrow_pipe(ax1, 232.5, 87.5, 238, 87.5, color=C_BROWN)
    flex_conn(ax1, 229, 87.5, color=C_BROWN, n=3, amp=1.05, length=4, horiz=True)    # SV-01 outlet

    # ── DV-01 — recycle to IBC-3 buffer OR reject to IBC-4 ────────────────────────
    diverter(ax1, 242.5, 87.5, color="#777777", size=1.875, branch="up")
    ax1.text(249.5, 78.5, "3W-DV-01", ha="left", va="top", fontsize=6, color="#444")
    ax1.text(249.5, 75, "recycle→IBC-3\nreject→IBC-4\noff", ha="left", va="top", fontsize=5.0, color="#444", style="italic")
    pipe(ax1, 242.5, 87.5 + DVR, 242.5, L_DVREC, C_BROWN, style="--")   # riser passes UNDER the fresh/recycled runs (they hump over it)
    pipe(ax1, 242.5, L_DVREC, IBC3_RISER, L_DVREC, C_BROWN, style="--"); arrow_pipe(ax1, 215, L_DVREC, 205, L_DVREC, color=C_BROWN)
    ax1.text(217.5, L_DVREC + 4.5, "RECYCLE → IBC-3 BUFFER", ha="center", fontsize=5.6, color=C_BROWN, style="italic")
    pipe(ax1, 242.5 + DVR, L_REJECT, WRX, L_REJECT, C_BLACK); ax1.plot([WRX], [L_REJECT], "o", ms=4.5, color=C_BLACK, zorder=6)
    check_valve(ax1, 253, 87.5, 25, 0, color=C_BLACK)
    ax1.text(253, 82, "CV-2", ha="center", fontsize=5.2, color=C_BLACK)
    arrow_pipe(ax1, 260.5, 87.5, WRX - 1.5, 87.5, color=C_BLACK)
    ax1.text(WRX + 2.5, L_REJECT, "REJECT → IBC-4", ha="left", va="center", fontsize=5.4, color=C_BLACK, style="italic")

    # ═══ BLACK SYSTEM — waste ══════════════════════════════════════════════════════
    tank(ax1, W_X, W_Y, W_W, W_H, fc="#D5D5D0", ec=C_WASTE_IBC, lw=2, label="IBC-4", sublabel="264 gal (1000L)\nWASTE")
    cap4 = top_cap(ax1, W_X, W_Y + W_H / 2, C_BLACK)
    RET4_Y = W_Y + W_H / 2 + 10.5
    pipe(ax1, WRX, WASTE_LO, WRX, RET4_Y, C_BLACK)            # waste riser up the LEFT of IBC-4 (fresh/recycled hump over it)
    arrow_pipe(ax1, WRX, 160, WRX, 167.5, color=C_BLACK)
    pipe(ax1, WRX, RET4_Y, W_X - 2, RET4_Y, C_BLACK)           # over the tote top → down into the top cap's 2in NPT port
    pipe(ax1, W_X - 2, RET4_Y, W_X - 2, cap4, C_BLACK); arrow_pipe(ax1, W_X - 2, cap4 + 4, W_X - 2, cap4 + 0.5, color=C_BLACK)
    ax1.text(WRX + 2, RET4_Y + 3, "WASTE IN via TOP CAP", ha="left", fontsize=5.0, color=C_BLACK, style="italic")

    # IBC-4 draw = a dip tube in the cap's second port → BV-15 → BV-07 → P-03 → X4; the bottom outlet is a capped clean-out.
    WD_X = 323.75
    OUT4_Y = 158
    W_BOT = W_Y - W_H / 2
    D4X, D4_HI = 314, 211
    pipe(ax1, W_X + 2, cap4, W_X + 2, W_BOT + 4, C_BLACK, lw=1.4, style="--")
    ax1.text(W_X + 3.5, W_BOT + 4.5, "DIP\nTUBE", ha="left", va="bottom", fontsize=4.2, color=C_BLACK, style="italic")
    pipe(ax1, W_X + 2, cap4, W_X + 2, D4_HI, C_BLACK)
    pipe(ax1, W_X + 2, D4_HI, D4X, D4_HI, C_BLACK)
    pipe(ax1, D4X, D4_HI, D4X, OUT4_Y, C_BLACK)
    flex_conn(ax1, D4X, 198, color=C_BLACK, length=4)
    arrow_pipe(ax1, D4X, 185, D4X, 180, color=C_BLACK)
    valve(ax1, D4X, 164, color=C_BLACK)
    ax1.text(D4X - 3.5, 164, "BV-15", ha="right", va="center", fontsize=4.6, color=C_BLACK)
    pipe(ax1, D4X, OUT4_Y, WD_X, OUT4_Y, C_BLACK)
    ax1.text(W_X + 2.5, OUT4_Y - 4, "IBC-4 DRAW → P-03", ha="left", fontsize=5.0, color=C_BLACK, style="italic")
    pipe(ax1, W_X, W_BOT, W_X, W_BOT - 2.5, C_PIPE_FITTING, lw=1.6)
    ax1.plot([W_X - 1.6, W_X + 1.6], [W_BOT - 2.5, W_BOT - 2.5], color=C_PIPE_FITTING, lw=2.4, zorder=6)
    ax1.text(W_X - 3, W_BOT - 4.5, "CLEAN-OUT\nCAPPED", ha="right", va="top", fontsize=4.4, color=C_BLACK, style="italic")
    pipe(ax1, WD_X, OUT4_Y, WD_X, 195 - VR, C_BLACK)
    valve(ax1, WD_X, 195, color=C_BLACK); ax1.text(WD_X + 3.75, 193.75, "BV-07", ha="left", fontsize=5.4, color=C_BLACK)
    pipe(ax1, WD_X, 195 + VR, WD_X, 217.5 - PR, C_BLACK)
    pump(ax1, WD_X, 217.5, color=C_PUMP); ax1.text(WD_X + 3.75, 217.5, "P-03", ha="left", va="center", fontsize=5.4, color=C_PUMP)
    pipe(ax1, WD_X, 217.5 + PR, WD_X, 237.5, C_BLACK); arrow_pipe(ax1, WD_X, 232.5, WD_X, 236.25, color=C_BLACK)
    ext_port(ax1, WD_X, 241.25, color=C_BLACK, label="X4")
    ax1.text(WD_X, 249.5, "EXT. DRAIN\n2\" NPT", ha="center", fontsize=5.5, color=C_BLACK, style="italic", va="bottom")

    flex_conn(ax1, IBC3_RISER, 215, color=C_BROWN)
    flex_conn(ax1, WRX, 180, color=C_BLACK)                                 # waste INFLOW flex — on the riser

    # A hose on both ports of every pump: it keeps the pump's vibration out of the rigid pipe.
    _pf = dict(n=3, amp=1.05, length=4)
    flex_conn(ax1, P01_X - 8, P01_Y, color=C_BLUE, horiz=True, **_pf); flex_conn(ax1, P01_X + 8, P01_Y, color=C_BLUE, horiz=True, **_pf)   # P-01 suction / discharge
    flex_conn(ax1, 160, 151.9, color=C_BROWN, **_pf); flex_conn(ax1, 160, 140.9, color=C_BROWN, **_pf)   # P-02 suction / discharge
    flex_conn(ax1, 160, 133.6, color=C_BROWN, **_pf)                         # ACC-02 inlet
    flex_conn(ax1, BD_X, 198.75, color=C_BROWN, **_pf); flex_conn(ax1, BD_X, 218.75, color=C_BROWN, **_pf)  # P-05 suction / discharge
    flex_conn(ax1, WD_X, 207, color=C_BLACK, **_pf); flex_conn(ax1, WD_X, 224.5, color=C_BLACK, **_pf)  # P-03 suction / discharge
    flex_conn(ax1, 390, 97, color=C_BROWN, **_pf); flex_conn(ax1, 390, 86.2, color=C_BROWN, **dict(_pf, length=3))  # P-04 suction / discharge
    flex_conn(ax1, 380, 76.25, color=C_BLACK, horiz=True, **_pf)              # DV-02 waste

    # ═══ PROCESSING AREA ═══════════════════════════════════════════════════════════
    ax1.add_patch(plt.Rectangle((342.5, 87.5), 95, 137.5, fc="#C8E6C9", ec="#388E3C", lw=1.5, zorder=2))
    ax1.text(390, 220, "PROCESSING TRAY (304 SS)", ha="center", fontsize=7.5, fontweight="bold", color="#2E7D32")
    ax1.text(390, 212.5, "(50mm rim, 1:200 pitch, permanent)", ha="center", fontsize=6.5, color="#388E3C")
    ax1.add_patch(plt.Rectangle((357.5, 125), 72.5, 77.5, fc="white", ec="#66BB6A", lw=1.2, ls="--", alpha=0.8, zorder=3))
    ax1.text(393.75, 163.75, f"PRINT\n({fmt_num(FP_IMAGE_W)} × {fmt_mm(FP_IMAGE_H)})", ha="center", va="center", fontsize=7, color="#388E3C", style="italic", zorder=4)
    ax1.add_patch(plt.Circle((390, 103.75), 3.75, fc="white", ec="#388E3C", lw=1.5, zorder=4))
    ax1.plot([386.25, 393.75], [103.75, 103.75], color="#388E3C", lw=1.2, zorder=5); ax1.plot([390, 390], [100, 107.5], color="#388E3C", lw=1.2, zorder=5)
    ax1.text(390, 110.5, "TRAY DRAIN", ha="center", fontsize=6, color="#388E3C")

    pipe(ax1, 390, 100, 390, 91.25 + PR, C_BROWN)
    pump(ax1, 390, 91.25, color=C_PUMP); ax1.text(395, 91.25, "P-04", ha="left", va="center", fontsize=6, color=C_PUMP)
    ax1.text(436.25, 118.75, "† P-04 drives F1→F3 —\n  verify head vs. 3× Δp\n  (Phase-2)", ha="right", va="top", fontsize=5.0, color="#555555", style="italic", zorder=6)

    P04_X, SV2_Y = 390, 82
    valve(ax1, P04_X, SV2_Y, color="#F9A825", size=1.25, label="SV"); pipe(ax1, P04_X + 2, SV2_Y, P04_X + 7.5, SV2_Y, C_BROWN)
    ax1.add_patch(plt.Circle((P04_X + 8.9, SV2_Y), 1.375, fc="white", ec="#E65100", lw=1.5, zorder=6))   # OPEN sample-egress point
    ax1.text(P04_X + 12, SV2_Y, "SV-02 · pH tap", ha="left", va="center", fontsize=6, color="#E65100")

    DV02_Y = 76.25
    pipe(ax1, 390, 91.25 - PR, 390, DV02_Y + DVR, C_BROWN)
    diverter(ax1, 390, DV02_Y, color="#777777", size=1.875, branch="left")
    ax1.text(394.5, 71.5, "3W-DV-02\nrecycle→filters / waste→IBC-4 / off", ha="left", va="top", fontsize=6, color="#444")
    # recycle leg (brown) — straight THROUGH DV-02 (down) → filter-feed run → F1.  This run now
    # crosses nothing (TAP-01 raised, waste routed above it), so it carries NO bridges.
    pipe(ax1, 390, DV02_Y - DVR, 390, L_FEED, C_BROWN)
    pipe(ax1, 390, L_FEED, 150, L_FEED, C_BROWN)
    arrow_pipe(ax1, 257.5, L_FEED, 247.5, L_FEED, color=C_BROWN)
    ax1.text(290, L_FEED - 5.5, "RECYCLE → FILTER SKID (P-04 drives F1→F3)", ha="center", fontsize=6, color=C_BROWN)
    # waste leg (black) — BRANCH off DV-02 (left) → STRAIGHT west to the waste riser (no dog-leg)
    pipe(ax1, 390 - DVR, DV02_Y, WRX, DV02_Y, C_BLACK)
    check_valve(ax1, 371.25, DV02_Y, -25, 0, color=C_BLACK)
    ax1.text(371.25, DV02_Y - 5, "CV-3", ha="center", fontsize=5.2, color=C_BLACK)
    arrow_pipe(ax1, 332.5, DV02_Y, 312.5, DV02_Y, color=C_BLACK)
    ax1.text(310, DV02_Y + 4, "WASTE → IBC-4 (HEAVY CONTAM.)", ha="center", fontsize=5.8, color=C_BLACK, style="italic")

    # ── 3-way SPRAY-SOURCE SELECTOR (replaces BV-05) ─────────────────────────────
    diverter(ax1, SEL_X, SEL_Y, color="#6A1B9A", size=2.125, branch="up")
    ax1.text(SEL_X + 3.5, SEL_Y - 7, "3W-BV-05", ha="left", fontsize=6.2, color="#6A1B9A", fontweight="bold")
    ax1.text(SEL_X + 3.5, SEL_Y - 10.5, "(SPRAY SELECT)", ha="left", fontsize=5.0, color="#6A1B9A", style="italic")
    arrow_pipe(ax1, SEL_X - 8.5, SEL_Y, SEL_X - 5, SEL_Y, color=C_BLUE)                    # blue fresh IN — straight, no dog-leg
    pipe(ax1, SEL_X, L_RECY, SEL_X, SEL_Y - 3.5, C_BROWN); arrow_pipe(ax1, SEL_X, 116.25, SEL_X, 120, color=C_BROWN)   # recycled brown IN — from below
    draw_mixed_pipe(ax1, [SEL_X, SEL_X, 422.5], [SEL_Y + 3.5, 200, 200], LW_PIPE)              # spray OUT — Blue OR Brown (selector)
    arrow_pipe(ax1, SEL_X, 165, SEL_X, 172.5, color=C_BLUE)
    valve(ax1, SEL_X, BV06_Y, color="#6A1B9A")                                              # spray ON/OFF, on the selector output
    ax1.text(SEL_X + 4, BV06_Y + 1, "BV-06", ha="left", va="center", fontsize=6, color="#6A1B9A")
    ax1.text(SEL_X + 4, BV06_Y - 1.2, "(SPRAY\nON/OFF)", ha="left", va="top", fontsize=5.0, color="#6A1B9A", style="italic")
    flex_conn(ax1, SEL_X, 193.5, color=C_BLUE, length=5, n=3)                                # the spray bar's own supply hose
    for xd in [347.5, 362.5, 377.5, 392.5, 407.5, 420]:
        ax1.annotate("", xy=(xd, 192.5), xytext=(xd, 198.75), arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.5, mutation_scale=10), zorder=5)
    ax1.text(387.5, 205, "FLOOD/SPRAY BAR (¾in LDPE)", ha="center", fontsize=6.5, color=C_BLUE)

    # ═══ Legend + symbols (compact) ════════════════════════════════════════════════
    BOX_W = 112.5; BOX_H = 40.5; BOX_X = 7.5; BOX_Y = 32.5 - 4 - BOX_H   # just under the zone fills
    lx = BOX_X + 2.5; ly = BOX_Y + BOX_H - 5.5
    ax1.add_patch(plt.Rectangle((BOX_X, BOX_Y), BOX_W, BOX_H, fc="white", ec=C_FRAME, lw=1, zorder=6))
    ax1.text(BOX_X + BOX_W / 2, ly + 1.5, "LEGEND", ha="center", fontsize=7.5, fontweight="bold", color=C_TITLE, zorder=7)
    legend_items = [
        (C_BLUE,  "-",  "Blue  — Clean supply (½\" PVC) — ISOLATED"),
        (C_BROWN, "-",  "Brown — Used / recycled water"),
        (C_BLACK, "-",  "Black — Waste water"),
        (C_BROWN, "--", "Dashed — Recycle / fill / return"),
        (None,    "mixed", "Blue or Brown (BV-05 selector)"),
    ]
    for i, (col, ls, lbl) in enumerate(legend_items):
        yy = ly - 3 - i * 5
        if ls == "mixed":
            draw_mixed_pipe(ax1, [lx, lx + 12.5], [yy, yy], 2.2, zorder=7)
        else:
            ax1.plot([lx, lx + 12.5], [yy, yy], color=col, lw=2.2, ls=ls, zorder=7)
        ax1.text(lx + 15.5, yy, lbl, va="center", fontsize=6.2, color=C_TEXT, zorder=7)

    SYM_X = 127.5
    SYM_W = 215       # wider than the legend: two symbol columns, into the free strip under the right-hand zones
    ax1.add_patch(plt.Rectangle((SYM_X, BOX_Y), SYM_W, BOX_H, fc="white", ec=C_FRAME, lw=1, zorder=6))
    ax1.text(SYM_X + SYM_W / 2, ly + 1.5, "SYMBOLS", ha="center", fontsize=7.5, fontweight="bold", color=C_TITLE, zorder=7)
    # each row: the symbol AS DRAWN on the sheet + its meaning (two columns of five)
    def _sv(x, y):
        valve(ax1, x, y + 1.25, color="#F9A825", size=1.25, zorder=8)
        ax1.add_patch(plt.Circle((x, y - 2.25), 1.0, fc="white", ec="#E65100", lw=1.2, zorder=8))
    def _bridge(x, y):
        ax1.plot([x - 5, x + 5], [y - 1.5, y - 1.5], color=C_BROWN, lw=2.0, zorder=7)
        ax1.plot([x, x], [y - 5, y + 2], color=C_BLACK, lw=2.0, zorder=7)
        pipe_bridge(ax1, x, y - 1.5, color=C_BROWN, lw=2.0, r=2.5, bg="white", zorder=9)
    syms = [
        (lambda x, y: pump(ax1, x, y, color=C_PUMP, r=2.4, zorder=8),                 "P-xx  Pump (12V DC)"),
        (lambda x, y: valve(ax1, x, y, color=C_FRAME, size=1.4, zorder=8),            "BV-xx  Manual ball valve"),
        (lambda x, y: diverter(ax1, x, y, color="#757575", size=1.4, zorder=8),       "3W-DV / 3W-BV-05  3-way diverter / selector"),
        (lambda x, y: check_valve(ax1, x, y, 1, 0, color=C_BLACK, size=1.8, zorder=8), "CV-x  Check valve (arrow = permitted flow)"),
        (lambda x, y: flex_conn(ax1, x, y, color=C_BLUE, horiz=True, amp=1.2, length=8, zorder=8), "Hose, 5/8in ID on barbs (1/2in to the spray bar)"),
        (lambda x, y: filter_sym(ax1, x, y - 0.4, label="F", zorder=8),               "F1–F3  Filter housing"),
        (lambda x, y: ext_port(ax1, x, y, color=C_FRAME, label="X", size=2.6, zorder=8), "X1/X3/X4  End-wall bulkhead port"),
        (_sv,                                                                          "SV-xx  Sample tap (valve + open draw)"),
        (lambda x, y: ax1.add_patch(plt.Circle((x, y), 1.3, fc="white", ec=C_BLUE, lw=1.5, zorder=8)), "Open egress / draw point"),
        (lambda x, y: top_cap(ax1, x + 2, y - 1.8, C_FRAME, vent_dx=None),            "Tote top cap (two 2\" NPT ports)"),
        (lambda x, y: breather(ax1, x, y - 1.8),                                       "Tote breather (2\" P/V vent, ~1.6 psi)"),
        (_bridge,                                                                      "Pipe crossing (hump = the pipe in front)"),
    ]
    for i, (draw_sym, desc) in enumerate(syms):
        col, row = divmod(i, 6)
        gx = SYM_X + 7.5 + col * SYM_W / 2
        gy = ly - 3 - row * 5.4
        draw_sym(gx, gy)
        ax1.text(gx + 7, gy, desc, va="center", fontsize=5.4, color=C_TEXT, zorder=8)

    _save(fig1, "water-system-sheet1")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — TANK & FILTER SKID LAYOUT (PLAN VIEW — inside container)
# ═══════════════════════════════════════════════════════════════════════════════


def draw_sheet2():
    fig2, ax2 = plt.subplots(1, 1, figsize=(18, 12))
    fig2.patch.set_facecolor("white")
    ax2.set_facecolor("white")
    ax2.axis("off")

    # ── Title block ───────────────────────────────────────────────────────────────
    title_block(ax2, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="WATER SYSTEM EQUIPMENT LAYOUT",
                subtitle="Plan view (inside container)",
                scale_note="PLAN · AXES IN mm",
                doc_id="TBS-001 · Water System")

    # ── Plan view (X along the container, Yd from the pinhole wall), true mm ─────
    ax2.set_xlim(-420, C_LEN + 520)
    ax2.set_ylim(-960, C_WID + 640)
    ax2.set_aspect("equal")

    ax2.add_patch(plt.Rectangle((0, 0), C_LEN, C_WID, fc="white", ec=C_FRAME, lw=3, zorder=1))
    ax2.add_patch(plt.Rectangle((-WALL_T, -WALL_T), C_LEN + 2 * WALL_T, C_WID + 2 * WALL_T,
                                fc="none", ec="#777", lw=1.2, ls="--", zorder=0))
    ax2.text(C_LEN / 2, -640, f"CONTAINER INTERIOR — PLAN VIEW  ({fmt_num(C_LEN)} × {fmt_mm(C_WID)})",
             ha="center", fontsize=8, color=C_FRAME)

    # ── End zones ─────────────────────────────────────────────────────────────────
    ax2.add_patch(plt.Rectangle((0, 0), ZONE_L_END, C_WID, fc="#FFF3E0", ec="none", alpha=0.45, zorder=0))
    ax2.plot([ZONE_L_END, ZONE_L_END], [0, C_WID], color="#805000", lw=1.5, ls="--", zorder=6)
    ax2.text(ZONE_L_END - 25, C_WID + 470, f"LEFT END ZONE\nX=0–{fmt_mm(ZONE_L_END)}\n(light trap only)",
             ha="right", va="top", fontsize=6.5, color="#805000", fontweight="bold")
    ax2.add_patch(plt.Rectangle((ZONE_R_START, 0), C_LEN - ZONE_R_START, C_WID,
                                fc="#E8F0FF", ec="none", alpha=0.45, zorder=0))
    ax2.plot([ZONE_R_START, ZONE_R_START], [0, C_WID], color="#004080", lw=1.5, ls="--", zorder=6)
    ax2.text(ZONE_R_START + 25, C_WID + 470, f"RIGHT END ZONE\nX={ZONE_R_START}–{fmt_mm(C_LEN)}\n(4× IBC 2×2 stack)",
             ha="left", va="top", fontsize=6.5, color="#004080", fontweight="bold")

    # ── IBC stack (plan sees the top tier of each column) ─────────────────────────
    def ibc_plan(ax, x, y, fc, ec, label, sublabel=""):
        ax.add_patch(plt.Rectangle((x, y), IBC_W, IBC_D, fc=fc, ec=ec, lw=1.8, zorder=2))
        for xi in [x + IBC_W / 3, x + 2 * IBC_W / 3]:
            ax.plot([xi, xi], [y, y + IBC_D], color=ec, lw=0.6, alpha=0.5)
        for yi in [y + IBC_D / 3, y + 2 * IBC_D / 3]:
            ax.plot([x, x + IBC_W], [yi, yi], color=ec, lw=0.6, alpha=0.5)
        ax.text(x + IBC_W / 2, y + IBC_D / 2 + 60, label, ha="center", va="center",
                fontsize=7.5, fontweight="bold", color="#111", zorder=3)
        ax.text(x + IBC_W / 2, y + IBC_D / 2 - 110, sublabel, ha="center", va="center",
                fontsize=6.5, color="#555", zorder=3)

    ibc_plan(ax2, IBC_COL_X, BLUE_IBC_Y, "#BBDEFB", C_BLUE_IBC,
             "IBC-1 BLUE / IBC-3 BROWN", "Top: Blue ~900L clean\nBottom: Brown recycle")
    ibc_plan(ax2, IBC_COL_X, IBC_FAR_Y, "#BBDEFB", C_BLUE_IBC,
             "IBC-2 BLUE / IBC-4 WASTE", "Top: Blue ~900L clean\nBottom: Waste")
    # Tote outlets: centered on each column's walkway (−X) face; top + bottom tier coincide in plan
    for yd, tags, dy in ((BLUE_IBC_Y, "IBC-3 clean-out + IBC-1: valve shut + capped", -220), (IBC_FAR_Y, "IBC-4 clean-out + IBC-2: valve shut + capped", 160)):
        oy = yd + IBC_D / 2
        ax2.add_patch(plt.Circle((IBC_COL_X, oy), 30, fc="white", ec=C_BLUE, lw=1.6, zorder=6))
        leader(ax2, IBC_COL_X - 30, oy, IBC_COL_X - 420, oy + dy,
               f"TOTE OUTLETS (walkway face)\n{tags}", color=C_BLUE, fs=5.5, ha="right")

    # ── Corridor plumbing panel (between the IBC columns) — the 3D geometry ──────
    ax2.add_patch(plt.Rectangle((cwp.BACK_X, CORRIDOR_YD_NEAR), cwp.EQT, CORRIDOR_W,
                                fc=C_FILT, ec="#F57F17", lw=1.5, zorder=3))
    ax2.add_patch(plt.Circle((cwp.PXC, cwp.CTR_Y), cwp.ACC_R, fc=C_PUMP, ec="#805000", lw=1.2, alpha=0.6, zorder=3))
    leader(ax2, cwp.PXC - cwp.ACC_R, cwp.CTR_Y,
           3900, 1620,
           "CORRIDOR PLUMBING PANEL\nP-01/P-02/P-03/P-05 · ACC-01 (one column)\nBV-01/02/03/07",
           fs=6, color="#E65100", ha="center")

    # ── Processing tray (304 SS, three panels at two shingle seam laps, 50mm rim) ─
    ax2.add_patch(plt.Rectangle((PROC_TRAY_X_L, PROC_TRAY_YD_NEAR), PROC_TRAY_W, PROC_TRAY_D,
                                fc=C_PROC, ec="#388E3C", lw=2, zorder=1, alpha=0.5))
    tray_mid_x = (PROC_TRAY_X_L + PROC_TRAY_X_R) / 2
    tray_mid_y = PROC_TRAY_YD_NEAR + PROC_TRAY_D / 2
    for a, b in PROC_TRAY_SEAMS_X:
        ax2.add_patch(plt.Rectangle((a, PROC_TRAY_YD_NEAR), b - a, PROC_TRAY_D,
                                    fc="#388E3C", ec="#388E3C", lw=0.6, alpha=0.35, hatch="////", zorder=2))
    ax2.text(tray_mid_x - PROC_TRAY_W / 4, PROC_TRAY_YD_FAR - 90,
             f"PROCESSING TRAY (304 SS, {fmt_mm(PROC_TRAY_RIM)} RIM, {PROC_TRAY_PANEL_N} PANELS, SEAM LAPS END OVER MIDDLE)",
             ha="center", va="top", fontsize=7, color="#2E7D32")
    for k, nm in enumerate("ABC"[:PROC_TRAY_PANEL_N]):
        ax2.text(PROC_TRAY_PANEL_X0[k] + PROC_TRAY_PANEL_WS[k] / 2, tray_mid_y - 300,
                 f"PANEL {nm}\n{fmt_num(PROC_TRAY_PANEL_WS[k])} (REF) × {fmt_mm(PROC_TRAY_D)}", ha="center", va="center",
                 fontsize=6, color="#388E3C")

    # Spray bar — a full-width beam that slides in Yd over the tray depth (single center feed)
    SB_YD = PROC_TRAY_YD_FAR - 420
    draw_mixed_pipe(ax2, [SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_X_R], [SB_YD, SB_YD], 3)   # Blue OR Brown (BV-05 selector)
    ax2.text(tray_mid_x - PROC_TRAY_W / 4, SB_YD + 70,
             f"SPRAY BAR (¾in LDPE manifold on a {fmt_mm(SPRAY_BEAM_TUBE_L)} beam · single center feed)",
             ha="center", fontsize=7, color=C_BLUE)
    SB_ARR_X = PROC_TRAY_X_L + 350
    ax2.annotate("", xy=(SB_ARR_X, PROC_TRAY_YD_NEAR + 450), xytext=(SB_ARR_X, SB_YD - 40),
                 arrowprops=dict(arrowstyle="<|-|>", color=C_BLUE, lw=1.0, mutation_scale=10), zorder=4)
    ax2.text(SB_ARR_X + 50, (PROC_TRAY_YD_NEAR + 450 + SB_YD) / 2, "slides in Yd\n(near ↔ far rim)",
             ha="left", va="center", fontsize=6, color=C_BLUE, style="italic")

    # Tray sump at the center pickup (P-04 suction → 3W-DV-02)
    _sx0, _sy0 = PROC_TRAY_DRAIN_X - PROC_TRAY_SUMP_W / 2, PROC_TRAY_DRAIN_YD
    ax2.add_patch(plt.Rectangle((_sx0, _sy0), PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D,
                                fc="white", ec="#388E3C", lw=1.8, zorder=4))
    _sy = _sy0 + PROC_TRAY_SUMP_D / 2
    ax2.plot([_sx0, _sx0 + PROC_TRAY_SUMP_W], [_sy, _sy], color="#388E3C", lw=1.2, zorder=5)
    ax2.plot([PROC_TRAY_DRAIN_X, PROC_TRAY_DRAIN_X], [_sy0, _sy0 + PROC_TRAY_SUMP_D], color="#388E3C", lw=1.2, zorder=5)
    leader(ax2, PROC_TRAY_DRAIN_X, _sy0 + PROC_TRAY_SUMP_D, PROC_TRAY_DRAIN_X - 330, _sy + 560,
           "PICKUP WELL\nP-04", fs=6, color="#388E3C", ha="center")

    # ── Pinhole-wall filter skid (on the wall above the tray: F1→F3, P-04, DV-02, ACC-02) ──
    ax2.add_patch(plt.Rectangle((PWP_PANEL_X0, 0), PWP_PANEL_X1 - PWP_PANEL_X0, EQPANEL_T,
                                fc=C_FILT, ec="#F57F17", lw=1.5, zorder=6))
    for fx in (PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3):
        ax2.add_patch(plt.Circle((fx, PWP_FILTER_YD), BB_OD / 2, fc="none", ec="#F57F17", lw=1.2, ls="--", zorder=6))
    leader(ax2, PWP_FILTER_X2, PWP_FILTER_YD + BB_OD / 2, PWP_FILTER_X2, 600,
           "PINHOLE-WALL FILTER SKID (above the tray)\nF1→F3 · P-04 · SV-02 · DV-02 · ACC-02",
           fs=6, color="#E65100", ha="center", va="bottom")

    # Chemistry prep tap — on the pinhole wall beside the chem shelf
    ax2.plot(TAP_X, 40, "v", color=C_BLUE, ms=10, zorder=8)
    ax2.plot([TAP_X, TAP_X], [40, 140], color=C_BLUE, lw=2.0, zorder=7)
    ax2.text(TAP_X, 230, "TAP-01\n(CHEM PREP)", ha="center", va="bottom", fontsize=5.5, color=C_BLUE, zorder=8)

    # Pinhole wall — BOTTOM of plan view (Yd=0 = near side, pinhole aperture wall)
    ax2.add_patch(plt.Rectangle((0, -WALL_T), C_LEN, WALL_T, fc="#BDBDBD", ec=C_FRAME, lw=2, zorder=5))
    ax2.text(C_LEN / 2, -110, "PINHOLE WALL (FRONT — Yd = 0)",
             ha="center", va="center", fontsize=6, color="#333", zorder=6)

    # Dimensions — using shared helpers from tbs_drawing.
    draw_dim_h(ax2, 0, C_LEN, -300, f"{fmt_mm(C_LEN)} (CONTAINER INTERIOR)", fs=6.5, above=False)
    draw_dim_v(ax2, -200, 0, C_WID, f"{fmt_mm(C_WID)}", fs=6.5, right=False)
    draw_dim_h(ax2, IBC_COL_X, IBC_COL_X + IBC_W, C_WID + 120, f"IBC col: {fmt_mm(IBC_W)}", fs=6.5, above=True)
    draw_dim_h(ax2, 0, ZONE_L_END, C_WID + 120, f"LEFT END ZONE: {fmt_mm(ZONE_L_END)}", fs=6.5, color="#805000", above=True)
    draw_dim_h(ax2, ZONE_R_START, C_LEN, C_WID + 560, f"RIGHT END ZONE: {fmt_mm(C_LEN - ZONE_R_START)}", fs=6.5, color="#004080", above=True)

    # Orientation arrow — points toward pinhole wall (bottom, Yd=0)
    ax2.annotate("", xy=(C_LEN + 250, 200), xytext=(C_LEN + 250, 800),
                 arrowprops=dict(arrowstyle="-|>", color=C_FRAME, lw=1.5, mutation_scale=12))
    ax2.text(C_LEN + 250, 880, "FRONT\n(PINHOLE\nWALL)", ha="center", va="bottom", fontsize=6, color=C_FRAME)

    _save(fig2, "water-system-sheet2")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — PROCESSING TRAY DRAINAGE PLAN (water flow direction)
# ═══════════════════════════════════════════════════════════════════════════════


def draw_sheet3():
    fig3, ax3 = plt.subplots(1, 1, figsize=(18, 12))
    fig3.patch.set_facecolor("white")
    ax3.set_facecolor("white")
    ax3.axis("off")

    # ── Title block ───────────────────────────────────────────────────────────────
    title_block(ax3, f"SHEET 3 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING TRAY DRAINAGE PLAN",
                subtitle="Plan view (water flow direction)",
                scale_note="Axes in mm",
                doc_id="TBS-001 · Water System")

    # ── Coordinates in mm (identity scale) ──────────────────────────────────────
    TRAY_DRAW_W = PROC_TRAY_W
    TRAY_DRAW_H = PROC_TRAY_D




    ax3.set_xlim((-620), (PROC_TRAY_W + 860))
    ax3.set_ylim((-1820), (PROC_TRAY_D + 620))
    ax3.set_aspect("equal")

    # ── Tray outline ─────────────────────────────────────────────────────────────
    ax3.add_patch(plt.Rectangle(((0), (0)),
                  (PROC_TRAY_W), (PROC_TRAY_D),
                  fc="#E8F5E9", ec="#388E3C", lw=2.5, zorder=1))

    # Rim shading (inner border)
    ax3.add_patch(plt.Rectangle(((PROC_TRAY_RIM), (PROC_TRAY_RIM)),
                  (PROC_TRAY_W - 2*PROC_TRAY_RIM),
                  (PROC_TRAY_D - 2*PROC_TRAY_RIM),
                  fc="#C8E6C9", ec="none", zorder=1, alpha=0.5))

    for a, b in PROC_TRAY_SEAMS_X:
        ax3.add_patch(plt.Rectangle((a - PROC_TRAY_X_L, 0), b - a, PROC_TRAY_D,
                      fc="#388E3C", ec="#2E7D32", lw=0.6, alpha=0.35, hatch="////", zorder=2))
        ax3.text(b - PROC_TRAY_X_L + 40, PROC_TRAY_D * 0.8, "SEAM LAP\n(end panel over middle)",
                 ha="left", va="center", fontsize=6.5, color="#2E7D32", bbox=dict(fc="white", ec="none", pad=1, alpha=0.85), zorder=8)
    for wx in (SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R):
        ax3.add_patch(plt.Rectangle((wx - PROC_TRAY_X_L - PROC_TRAY_BRIDGE_W / 2, 0), PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L,
                      fc="#B0B0B8", ec="#333333", lw=0.8, zorder=6))
    leader(ax3, SPRAY_WHEEL_X_R - PROC_TRAY_X_L + PROC_TRAY_BRIDGE_W / 2, PROC_TRAY_BRIDGE_L,
           (PROC_TRAY_W + 50), (330),
           "GUTTER WHEEL BRIDGE\n(×2, loose 16 ga 304)", fs=6, color="#333333", ha="left")

    # Yd-only slope: FAR rim HIGH → NEAR rim LOW; the surface is LEVEL across X. The near-rim gutter
    # then falls inward in X (PROC_TRAY_GUTTER_SLOPE) to the single CENTER pickup well at X=PROC_TRAY_DRAIN_X.
    drain_local_x_s3 = PROC_TRAY_DRAIN_X - PROC_TRAY_X_L
    ax3.text((drain_local_x_s3), (-380), "CENTER PICKUP\n(SUMP WELL — LOW POINT)",
             ha="center", fontsize=7.5, fontweight="bold", color="#D32F2F")
    ax3.text((PROC_TRAY_W / 2), (PROC_TRAY_D + 120),
             "FAR RIM (HIGH)",
             ha="center", fontsize=7.5, fontweight="bold", color="#1565C0")
    ax3.text((PROC_TRAY_W * 0.22), (-70), "NEAR-RIM GUTTER (LOW)",
             ha="center", va="center", fontsize=6.5, color="#D32F2F", fontweight="bold")

    # ── Slope arrows (flow direction) ───────────────────────────────────────────
    # Yd-only fall: the main surface sheets straight toward the NEAR rim (−Yd), level across X; in the
    # near-rim gutter band the flow turns and runs in X to the single CENTER pickup well.

    ARROW_COLOR = "#1976D2"
    ARROW_ALPHA = 0.7

    # Drain position in tray-local coordinates (used by arrows and drain symbol)
    drain_local_x = PROC_TRAY_DRAIN_X - PROC_TRAY_X_L
    drain_local_yd = PROC_TRAY_DRAIN_YD - PROC_TRAY_YD_NEAR

    # Grid of flow arrows across the tray interior
    n_cols = 9
    n_rows = 5
    GUTTER_BAND = PROC_TRAY_D * 0.16     # near-rim gutter zone: below this Yd the flow turns to X
    for i in range(n_cols):
        for j in range(n_rows):
            # Position in tray-local mm
            ax_mm = PROC_TRAY_W * (i + 0.5) / n_cols
            ay_mm = PROC_TRAY_D * (j + 0.5) / n_rows

            # Yd-only slope: main floor sheets toward the near rim (−Yd); the near-rim gutter then
            # carries it in X to the center pickup.
            if ay_mm > GUTTER_BAND:
                dx_mm, dy_mm = 0.0, -1.0                     # straight down the fall to the near rim
            else:
                dx_mm, dy_mm = (drain_local_x - ax_mm), 0.0  # along the gutter to the center pickup

            # Normalize and scale to fixed arrow length
            mag = math.sqrt(dx_mm**2 + dy_mm**2)
            if mag < 1:
                continue
            arrow_len = (120)
            dx_du = dx_mm / mag * arrow_len
            dy_du = dy_mm / mag * arrow_len

            ax_du = (ax_mm)
            ay_du = (ay_mm)

            ax3.annotate("", xy=(ax_du + dx_du, ay_du + dy_du),
                         xytext=(ax_du - dx_du * 0.3, ay_du - dy_du * 0.3),
                         arrowprops=dict(arrowstyle="-|>", color=ARROW_COLOR,
                                         lw=1.5, mutation_scale=10, alpha=ARROW_ALPHA),
                         zorder=4)

    # ── Drain symbol (circle + crosshair) ───────────────────────────────────────
    drain_dx = (drain_local_x)
    drain_dy = (drain_local_yd)
    DRAIN_R = (100)

    drain_circle = plt.Circle((drain_dx, drain_dy), DRAIN_R,
                               fc="white", ec="#D32F2F", lw=2.5, zorder=6)
    ax3.add_patch(drain_circle)
    ax3.plot([drain_dx - DRAIN_R*0.7, drain_dx + DRAIN_R*0.7],
             [drain_dy, drain_dy], color="#D32F2F", lw=1.8, zorder=7)
    ax3.plot([drain_dx, drain_dx],
             [drain_dy - DRAIN_R*0.7, drain_dy + DRAIN_R*0.7],
             color="#D32F2F", lw=1.8, zorder=7)

    # Drain label — single leader to the right (clear side)
    leader(ax3, (drain_local_x), (drain_local_yd + DRAIN_R),
           (drain_local_x + 250), (drain_local_yd + 450),
           f"PICKUP WELL (P-04)\n"
           f"X={PROC_TRAY_DRAIN_X}  Yd={PROC_TRAY_DRAIN_YD}\n"
           f"{PROC_TRAY_SUMP_W}x{fmt_mm(PROC_TRAY_SUMP_D)}, {fmt_mm(PROC_TRAY_WELL_DEPTH)} BELOW THE GUTTER",
           fs=7, color="#D32F2F", ha="left", lbl_bg=True)

    # ── Slope annotations ────────────────────────────────────────────────────────
    # Yd-only fall (far → near rim), LEVEL across X; the near-rim gutter falls inward in X to the
    # single center pickup.
    yd_fall = PROC_TRAY_FLOOR_Z_HIGH - tray_floor_z(PROC_TRAY_DRAIN_X, PROC_TRAY_YD_NEAR)
    gutter_fall = PROC_TRAY_GUTTER_Z_END - PROC_TRAY_LAP_DROP - PROC_TRAY_GUTTER_Z_CENTER
    gutter_run = max(PROC_TRAY_DRAIN_X - PROC_TRAY_X_L, PROC_TRAY_X_R - PROC_TRAY_DRAIN_X)
    yd_ratio, gut_ratio = round(1 / PROC_TRAY_SLOPE), round(1 / PROC_TRAY_GUTTER_SLOPE)

    # Main-surface Yd-slope annotation
    ax3.text((PROC_TRAY_W * 0.5), (PROC_TRAY_D * 0.55),
             f"Yd-SLOPE 1:{yd_ratio} (far → near rim)\n({fmt_mm(yd_fall)} fall over {fmt_mm(PROC_TRAY_D)}) — LEVEL across X",
             ha="center", va="center", fontsize=7, color="#0D47A1",
             bbox=dict(fc="white", ec="#0D47A1", lw=0.8, pad=3, alpha=0.9),
             zorder=8)

    # Near-rim gutter X-slope annotation
    ax3.text((PROC_TRAY_W * 0.27), (PROC_TRAY_D * 0.10),
             f"NEAR-RIM GUTTER ({fmt_mm(PROC_TRAY_GUTTER_OFFSET)} OFFSET) 1:{gut_ratio} → center pickup\n({fmt_mm(gutter_fall)} fall over the longer {fmt_mm(gutter_run)} side, plus {fmt_mm(PROC_TRAY_LAP_DROP)} at the seam)",
             ha="center", va="center", fontsize=6.5, color="#0D47A1",
             bbox=dict(fc="white", ec="#0D47A1", lw=0.8, pad=2, alpha=0.9),
             zorder=8)

    # ── Dimensions ───────────────────────────────────────────────────────────────
    # Tray width (X direction)
    draw_dim_h(ax3, (0), (PROC_TRAY_W), (PROC_TRAY_D + 310),
               f"{fmt_mm(PROC_TRAY_W)}", fs=6.5, above=True)


    # ax3.annotate("", xy=(OX + TRAY_DRAW_W, OY + TRAY_DRAW_H + 0.6),
    #              xytext=(OX, OY + TRAY_DRAW_H + 0.6),
    #              arrowprops=dict(arrowstyle="<->", color=C_DIM, lw=1.2,
    #                              mutation_scale=10))
    # ax3.text(OX + TRAY_DRAW_W/2, OY + TRAY_DRAW_H + 0.75,
    #          f"{fmt_mm(PROC_TRAY_W)} (X={PROC_TRAY_X_L}–{PROC_TRAY_X_R})",
    #          ha="center", fontsize=7, color=C_DIM)

    # Tray depth (Yd direction)
    draw_dim_v(ax3, (-310), (PROC_TRAY_D), (0),
               f"{fmt_mm(PROC_TRAY_D)}", fs=6.5, right=False)

    # Drain X position dimension
    draw_dim_h(ax3, (drain_local_x), (0), (-170),
               f"{fmt_mm(drain_local_x)} from left edge", fs=6.5, above=False)

    # ── Walkway positions (dashed outlines) ──────────────────────────────────────
    WK_COLOR = "#8D6E63"
    WK_ALPHA_L = 0.4

    # Near walkway (overlaps tray near edge)
    near_wk_y0 = (-PROC_TRAY_YD_NEAR + WALKWAY_NEAR_YD)  # Yd=0 in container coords
    near_wk_y1 = (-PROC_TRAY_YD_NEAR + WALKWAY_NEAR_YD + WALKWAY_W)
    ax3.add_patch(plt.Rectangle(((0), near_wk_y0),
                  (PROC_TRAY_W), near_wk_y1 - near_wk_y0,
                  fc=WK_COLOR, ec=WK_COLOR, lw=1.2, ls="--",
                  alpha=WK_ALPHA_L, hatch="//", zorder=2))
    ax3.text((PROC_TRAY_W + 50), (near_wk_y0 + near_wk_y1)/2,
             "NEAR\nWALKWAY\n(300mm)",
             ha="left", va="center", fontsize=6, color=WK_COLOR)

    # Far walkway
    far_wk_yd_local = WALKWAY_FAR_YD - PROC_TRAY_YD_NEAR
    far_wk_y0 = (far_wk_yd_local)
    far_wk_y1 = (far_wk_yd_local + WALKWAY_W)
    ax3.add_patch(plt.Rectangle(((0), far_wk_y0),
                  (PROC_TRAY_W), far_wk_y1 - far_wk_y0,
                  fc=WK_COLOR, ec=WK_COLOR, lw=1.2, ls="--",
                  alpha=WK_ALPHA_L, hatch="//", zorder=2))
    ax3.text((PROC_TRAY_W + 50), (far_wk_y0 + far_wk_y1)/2,
             "FAR\nWALKWAY\n(300mm)",
             ha="left", va="center", fontsize=6, color=WK_COLOR)

    # ── Suction pickup (current design) ──────────────────────────────────────────
    # The ½in suction pops UP through the walkway grate directly above the center pickup (a VERTICAL
    # riser at X=PROC_TRAY_DRAIN_X), then runs above the walkway to P-04 on the pinhole-wall filter
    # skid.  In this top-down plan the riser is a point at the pickup (out of the page); the above-
    # walkway run to P-04 is off this view.  A ⊙ riser marker sits on the drain symbol.
    ax3.plot(drain_dx, drain_dy, marker="o", ms=6, mfc=C_BROWN, mec="white", mew=1.2, zorder=8)

    leader(ax3, (drain_local_x), (drain_local_yd + DRAIN_R),
           (drain_local_x + 250), (drain_local_yd + 780),
           "P-04 SUCTION — VERTICAL RISER\n(pops UP through the walkway →\nP-04 on the pinhole-wall filter skid)",
           fs=6.5, color=C_BROWN, ha="left", lbl_bg=True)

    # ── Notes ────────────────────────────────────────────────────────────────────
    notes = [
        "NOTES:",
        f"1. Yd-only pitch 1:{yd_ratio} (far → near rim, LEVEL across X); the near-rim gutter ({fmt_mm(PROC_TRAY_GUTTER_OFFSET)} press-brake offset) falls 1:{gut_ratio} in X to the center pickup at X={PROC_TRAY_DRAIN_X}, Yd={PROC_TRAY_DRAIN_YD}.",
        f"2. Maximum fall: {fmt_mm(yd_fall)} (Yd axis, far → near rim) + {fmt_mm(gutter_fall)} (near-rim gutter, X end → center pickup) + {fmt_mm(PROC_TRAY_LAP_DROP)} (the step at the seam).",
        f"3. Pickup well ({PROC_TRAY_SUMP_W}x{fmt_mm(PROC_TRAY_SUMP_D)}) pressed {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter low point, bottom on the container floor — the P-04 suction pops UP through the walkway to P-04 on the filter skid.",
        f"4. Tray: 304 SS, {fmt_mm(PROC_TRAY_RIM)} rim, {PROC_TRAY_PANEL_N} panels bolted at {PROC_TRAY_PANEL_N - 1} shingle seam laps (end panel over middle), on tapered HDPE shim strips. No tray floor penetration.",
        f"5. Loose {fmt_mm(PROC_TRAY_BRIDGE_W)} wide 16 ga 304 bridges carry the spray-carriage wheels across the gutter at each wheel track.",
        f"6. Wall-cantilevered walkway — no legs or structure on tray floor near the pickup.",
    ]
    draw_notes(ax3, notes, (-410), (-890), spacing=(70), fs=7,
               width=(3780), color=C_TEXT, title_color=C_TEXT,
               font={"fontfamily": "monospace"})

    _save(fig3, "water-system-sheet3")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — PROCESSING TRAY DRAIN CROSS-SECTION ELEVATION
# Two panels:
#   LEFT  — Zoomed detail of sump well + pickup tube + shim strips (~1:2)
#   RIGHT — Full cross-section: sump pickup riser up through the walkway to P-04
#           on the pinhole-wall filter skid -> SV-02 -> 3W-DV-02 -> filter train (~1:15)
# Horizontal = Yd, Vertical = Z (height above floor).
# ═══════════════════════════════════════════════════════════════════════════════


def draw_sheet4():
    fig4 = plt.figure(figsize=(20, 12))
    fig4.patch.set_facecolor("white")
    gs4 = GridSpec(2, 2, figure=fig4, width_ratios=[1, 1.2], height_ratios=[1.4, 1],
                   hspace=0.08, wspace=0.05)
    ax4a = fig4.add_subplot(gs4[0, 0])   # Detail A — top left
    ax4c = fig4.add_subplot(gs4[1, 0])   # Plan view — bottom left
    ax4b = fig4.add_subplot(gs4[:, 1])   # Section A-A — full right column
    for axx in (ax4a, ax4b, ax4c):
        axx.set_facecolor("white")
        axx.axis("off")
        axx.set_aspect("equal")

    # ── Title block (full-width axes spanning both columns) ───────────────────
    ax4_tb = fig4.add_axes([0.04, 0.0, 0.92, 0.06])
    ax4_tb.set_xlim(0, 1)
    ax4_tb.set_ylim(0, 1)
    ax4_tb.axis("off")
    title_block(ax4_tb, f"SHEET 4 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING TRAY DRAIN — SUMP PICKUP CROSS-SECTION",
                subtitle=f"Section A-A at X={fmt_mm(PROC_TRAY_DRAIN_X)} (through sump) + plan view: sump pickup -> P-04 on the filter skid",
                scale_note="AXES IN mm — MULTIPLE PANELS",
                doc_id="TBS-001 · Water System",
                height=0.75)



    def draw_pipe_path(ax, y_pts, z_pts, od_mm, wall_mm,
                       fc="#B0B0B8", ec="#333333", bore_fc="white",
                       elbow_r=None, zorder=5):
        """Thin wrapper → tbs_drawing.draw_pipe_path (canonical body); injects
        this sheet's scale funcs.  See skills/skill_plumbing_drawing.md."""
        _tbs_pipe_path(ax, y_pts, z_pts, od_mm, wall_mm, fc, ec=ec,
                       bore_fc=bore_fc, elbow_r=elbow_r, zorder=zorder)

    def draw_pipe_end(ax, cy, cz, r_data, wall_data, fc="#B0B0B8",
                      ec="#333333", bore_fc="white", zorder=5):
        """Thin wrapper → tbs_drawing.draw_pipe_end (canonical body)."""
        _tbs_pipe_end(ax, cy, cz, r_data, wall_data, fc=fc, ec=ec,
                      bore_fc=bore_fc, zorder=zorder)


    # ═════════════════════════════════════════════════════════════════════════════
    # PANEL A — SUMP WELL & PICKUP DETAIL (~1:2)
    # Focused view: Yd = -20 to 420mm, Z = -50 to 200mm
    # Shows: shim strips under tray, tray floor with slope, sump well,
    #         low-profile pickup strainer + coupling, ½in suction riser, walkway.
    # ═════════════════════════════════════════════════════════════════════════════
    SC_A = 1.0
    OA_X = 0
    OA_Y = 0



    ax4a.set_xlim((-41), (422))
    ax4a.set_ylim((-56), (223))

    # Panel A title
    ax4a.text((195), (195), "DETAIL A — SUMP WELL & PICKUP (AXES IN mm)",
              ha="center", va="top", fontsize=10, fontweight="bold",
              color="#1A237E", zorder=10)

    # ── Container floor (section fill) ──────────────────────────────────────────
    FLOOR_T = 4.0   # simplified floor thickness in section
    ax4a.add_patch(plt.Rectangle(((-20), (-FLOOR_T)),
                  450 / SC_A, FLOOR_T / SC_A,
                  fc="#B0B0B8", ec=C_FRAME, lw=1.8, zorder=2, hatch=".."))

    # Near wall (Yd=0) — vertical
    WALL_T = 2.0
    ax4a.add_patch(plt.Rectangle(((-WALL_T), (-FLOOR_T)), WALL_T / SC_A,
                  230 / SC_A,
                  fc="#B0B0B8", ec=C_FRAME, lw=1.8, zorder=2, hatch=".."))

    # ── HDPE shim strips under tray ─────────────────────────────────────────────
    # The pickup well bottom sits ON the container floor (Z=0). The floor plane is PROC_TRAY_SUMP_Z above the
    # container floor at the near rim and rises 1:200 to the far rim; in this cut through the pickup the floor edge
    # dips with the gutter (tray_sheet_z), so it is drawn at TRUE scale from the shared surface function.
    TRAY_T = PROC_TRAY_SHEET_T
    tray_yd_near = PROC_TRAY_YD_NEAR
    tray_yd_far_view = 400  # visible range in detail
    TRAY_BASE_Z = PROC_TRAY_SUMP_Z  # floor plane at the near rim (Section A-A panel)
    slope_per_mm = PROC_TRAY_PITCH / PROC_TRAY_D

    sump_yd_start = PROC_TRAY_DRAIN_YD
    sump_yd_end = sump_yd_start + PROC_TRAY_SUMP_D
    sump_z_floor = 0.0
    edge_z = tray_sheet_z(PROC_TRAY_DRAIN_X, sump_yd_end + 1e-6)               # floor edge beside the well (dipped)
    gutter_z = tray_gutter_floor_z(PROC_TRAY_DRAIN_X + PROC_TRAY_SUMP_W / 2)   # gutter floor just past the well in X
    floor_yds = [sump_yd_end] + list(range(int(sump_yd_end) + 10, tray_yd_far_view + 1, 10))
    floor_top = [tray_sheet_z(PROC_TRAY_DRAIN_X, y + 1e-6) for y in floor_yds]

    shim_color = "#E8DCC0"  # HDPE tan
    for shim_yd in [250, 370]:
        shim_h_here = tray_sheet_z(PROC_TRAY_DRAIN_X, shim_yd) - TRAY_T
        shim_vis_w = 15  # visible width in cross-section (strip runs along X, we see its edge)
        ax4a.add_patch(plt.Rectangle(((shim_yd - shim_vis_w/2), (0)),
                      shim_vis_w / SC_A, shim_h_here / SC_A,
                      fc=shim_color, ec="#A09070", lw=0.8, zorder=3))

    # ── Tray floor (sheet on the shims) ─────────────────────────────────────────
    ax4a.fill(floor_yds + floor_yds[::-1], floor_top + [t - TRAY_T for t in floor_top][::-1],
              fc="#C8D8E8", ec=C_FRAME, lw=1.5, zorder=4)

    # Near rim — the sheet folds up from the well bottom to the rim top
    rim_h = PROC_TRAY_RIM
    RIM_TOP = TRAY_BASE_Z + rim_h
    ax4a.add_patch(plt.Rectangle(((tray_yd_near - TRAY_T), (sump_z_floor)),
                  TRAY_T / SC_A, RIM_TOP / SC_A,
                  fc="#C8D8E8", ec=C_FRAME, lw=1.5, zorder=4))

    # ── Pickup well — pressed below the gutter low point, bottom on Z0 ───────────
    sump_pts_x = [sump_yd_start, sump_yd_end, sump_yd_end, sump_yd_end - TRAY_T, sump_yd_end - TRAY_T, sump_yd_start]
    sump_pts_z = [sump_z_floor, sump_z_floor, edge_z, edge_z, sump_z_floor + TRAY_T, sump_z_floor + TRAY_T]
    ax4a.fill(sump_pts_x, sump_pts_z, fc="#C8D8E8", ec=C_FRAME, lw=1.5, zorder=4)
    ax4a.plot([sump_yd_start, sump_yd_end - TRAY_T], [gutter_z, gutter_z], color=C_FRAME, lw=0.8, ls="--", zorder=5)

    # Water pooled in the well — up to the gutter floor
    ax4a.fill([sump_yd_start, sump_yd_end - TRAY_T, sump_yd_end - TRAY_T, sump_yd_start],
              [gutter_z, gutter_z, sump_z_floor + TRAY_T, sump_z_floor + TRAY_T],
              fc="#B3D9F2", ec="none", alpha=0.5, zorder=5)

    # ── Walkway & hose pass-through constants ────────────────────────────────────
    WK_DECK_H = 100
    WK_GRATE_T = 25

    # ── Pickup: R441008 strainer face-down in the well, its spigot in a ½in slip coupling, ½in suction above ──
    TUBE_OD = PUMP_PIPE_OD
    tube_yd = sump_yd_start + PROC_TRAY_SUMP_D / 2  # center of the well in Yd
    well_top = sump_z_floor + PROC_TRAY_SHEET_T       # pressed well floor (sheet top)
    tube_z_bot = well_top + PICKUP_STRAINER_GAP       # strainer face, down
    tube_z_top = WK_DECK_H + WK_GRATE_T + 10  # above walkway grate + clearance

    foot_valve_h = LG_R441008["DISC_T"]             # strainer grille disc
    foot_valve_w = LG_R441008["DISC_D"]
    coup_z0 = tube_z_bot + foot_valve_h

    # Tube body — double-wall pipe section
    TUBE_WALL = 3.0  # PVC tube wall thickness (mm)
    draw_pipe_path(ax4a,
                   [tube_yd, tube_yd], [coup_z0 + COUPLING_HALF["L"] - COUPLING_HALF["SOCK_DEPTH"], tube_z_top],
                   TUBE_OD, TUBE_WALL,
                   fc="#D0D0D0", ec=C_FRAME, zorder=6)
    ax4a.add_patch(plt.Rectangle((tube_yd - COUPLING_HALF["D"] / 2, coup_z0), COUPLING_HALF["D"], COUPLING_HALF["L"],
                  fc="#D0D0D0", ec=C_FRAME, lw=1.0, zorder=7))
    ax4a.add_patch(plt.Rectangle(((tube_yd - foot_valve_w/2), (tube_z_bot)),
                  foot_valve_w / SC_A, foot_valve_h / SC_A,
                  fc="#D0D0D0", ec=C_FRAME, lw=1.0, zorder=7))
    # Strainer mesh marks
    for sy_m in range(3):
        mesh_y = tube_yd - foot_valve_w/2 + 5 + sy_m * (foot_valve_w - 10) / 2
        ax4a.plot([(mesh_y), (mesh_y)],
                 [(tube_z_bot), (tube_z_bot + foot_valve_h)],
                 color="#999999", lw=0.4, zorder=8)

    # ── Suction riser from tube top — straight UP through the walkway ─────────────
    HOSE_OD = PUMP_PIPE_OD   # the ½in Sch40 suction continues up
    HOSE_WALL = TUBE_WALL

    # The suction stays directly over the pickup and rises vertically (no fold-over
    # the rim).  Above the walkway grate it turns +X (into the page) to P-04 on the
    # pinhole-wall filter skid.
    RISER_Z_TOP_A = tube_z_top + 78   # short riser above the grate within this view
    draw_pipe_path(ax4a, [tube_yd, tube_yd],
                   [tube_z_top - HOSE_OD, RISER_Z_TOP_A],
                   HOSE_OD, HOSE_WALL,
                   fc=C_BROWN, ec="#5A3020", zorder=8)

    # ── Water surface in tray (away from the well) ───────────────────────────────
    FLOOD_DEPTH = 6
    water_top = [t + FLOOD_DEPTH for t in floor_top]
    ax4a.fill(floor_yds + floor_yds[::-1], water_top + floor_top[::-1],
              fc="#B3D9F2", ec="none", alpha=0.3, zorder=3)
    ax4a.plot(floor_yds, water_top, color=C_BLUE, lw=1.0, ls="--", zorder=5)

    # ── Walkway grate ───────────────────────────────────────────────────────────
    ax4a.add_patch(plt.Rectangle(((0), (WK_DECK_H - WK_GRATE_T)),
                  WALKWAY_W / SC_A, WK_GRATE_T / SC_A,
                  fc="#E0D6C8", ec="#8D6E63", lw=1.0, hatch="///", zorder=3,
                  alpha=0.7))

    # Bracket arm (triangle)
    ax4a.fill([(0), (0), (WALKWAY_W * 0.9)],
              [(WK_DECK_H - WK_GRATE_T), (WK_DECK_H - WK_GRATE_T - 30),
               (WK_DECK_H - WK_GRATE_T)],
              fc="#B0B0B8", ec=C_FRAME, lw=0.8, zorder=3, alpha=0.5)

    # ── Detail dimensions ────────────────────────────────────────────────────────
    # Rim top to floor
    draw_dim_v(ax4a, (tray_yd_near - 45), (0), (RIM_TOP),
               f"{fmt_mm(RIM_TOP)}\nRIM TOP AFF", fs=7, right=False)

    # Floor edge beside the well (short — leader, not a dim)
    leader(ax4a, (sump_yd_end + 20), tray_sheet_z(PROC_TRAY_DRAIN_X, sump_yd_end + 20),
           (320), (90),
           f"FLOOR EDGE Z{fmt_num(edge_z)} AFF\n(DIPS WITH THE GUTTER;\nZ{fmt_num(PROC_TRAY_SUMP_Z)} AT THE NEAR RIM)", fs=6.5, color=C_DIM)

    # Sump width (Yd extent)
    draw_dim_h(ax4a, (sump_yd_start), (sump_yd_end),
               (sump_z_floor - 8),
               f"{fmt_mm(PROC_TRAY_SUMP_D)}", fs=7, above=False)

    # Pickup clearance from sump floor
    draw_dim_v(ax4a, (tube_yd - foot_valve_w/2 - 6), (well_top), (tube_z_bot),
               f"{PICKUP_STRAINER_GAP:g}mm", fs=6, right=False)

    # Sump to wall
    draw_dim_h(ax4a, (0), (sump_yd_start), (FLOOR_T - 12),
               f"{fmt_mm(sump_yd_start)}", fs=7, above=False)

    # Walkway deck height
    draw_dim_v(ax4a, (WALKWAY_W + 105), (0), (WK_DECK_H),
               f"{fmt_mm(WK_DECK_H)} DECK", fs=6.5, right=True)

    # ── Detail leaders ───────────────────────────────────────────────────────────
    leader(ax4a, (tube_yd - foot_valve_w/2), (tube_z_bot + foot_valve_h/2),
           (75), (-38),
           "LIFEGARD R441008 ½in LOW-PROFILE\nSTRAINER, FACE-DOWN (in a ½in\nslip coupling; measure at receipt)", fs=7, color=C_FRAME, ha="right")

    leader(ax4a, (tube_yd), (tube_z_top - 5),
           (tube_yd + 90), (140),
           "½in SCH40 PVC\nSUCTION", fs=7, color=C_FRAME)

    leader(ax4a, (tube_yd), (RISER_Z_TOP_A - 12),
           (tube_yd + 95), (RISER_Z_TOP_A + 8),
           "½in SUCTION RISES UP\nTHROUGH THE WALKWAY,\nthen +X TO P-04 (INTO PAGE)", fs=6, color=C_BROWN)

    leader(ax4a, (sump_yd_end - PROC_TRAY_SUMP_D / 8), ((sump_z_floor + TRAY_T + gutter_z) / 2),
           (300), (-42),
           f"PICKUP WELL {PROC_TRAY_SUMP_W}x{fmt_mm(PROC_TRAY_SUMP_D)},\n{fmt_mm(PROC_TRAY_WELL_DEPTH)} BELOW THE GUTTER FLOOR,\nBOTTOM ON CONTAINER FLOOR", fs=6.5, color="#0D47A1")

    leader(ax4a, (250), tray_sheet_z(PROC_TRAY_DRAIN_X, 250) + FLOOD_DEPTH,
           (320), (58),
           "WATER LEVEL\n(6mm FLOOD)", fs=6.5, color=C_BLUE)

    leader(ax4a, (150), (WK_DECK_H - WK_GRATE_T/2),
           (330), (155),
           "WALKWAY GRATING\n(WALL-CANTILEVERED)", fs=6, color="#8D6E63")

    leader(ax4a, (250), ((tray_sheet_z(PROC_TRAY_DRAIN_X, 250) - TRAY_T) / 2),
           (320), (36),
           f"HDPE SHIM STRIP\n({fmt_mm(PROC_TRAY_SHIM_W)} WIDE,\nTAPERED TO FLOOR)", fs=6, color="#A09070")

    # Slope note
    ax4a.text((370), (115),
              f"FLOOR FALL 1:{round(1 / PROC_TRAY_SLOPE)} (Yd) — TRUE SCALE\n"
              f"FLOOR EDGE DIPS {fmt_mm(tray_floor_z(PROC_TRAY_DRAIN_X, sump_yd_end) - edge_z)} BESIDE THE WELL",
              ha="center", va="center", fontsize=6, color="#0D47A1",
              bbox=dict(fc="white", ec="#0D47A1", lw=0.5, pad=2, alpha=0.9),
              zorder=8)

    # ═════════════════════════════════════════════════════════════════════════════
    # PANEL B — FULL CROSS-SECTION ELEVATION (~1:15)
    # Yd = -20 to 1150mm, Z = -50 to 1150mm
    # Shows tray, sump, suction hose routing to equipment panel (Yd=1046)
    # ═════════════════════════════════════════════════════════════════════════════
    SC_B = 1.0
    OB_X = 0
    OB_Y = 0



    ax4b.set_xlim((-26), (1162))
    ax4b.set_ylim((-66), (638))

    # Panel B title
    ax4b.text((550), (650), "SECTION A-A — SUMP PICKUP → P-04 (FILTER SKID) (AXES IN mm)",
              ha="center", va="top", fontsize=10, fontweight="bold",
              color="#1A237E", zorder=10)

    # ── Container structure ──────────────────────────────────────────────────────
    # Floor
    ax4b.add_patch(plt.Rectangle(((-20), (-FLOOR_T)),
                  1180 / SC_B, FLOOR_T / SC_B,
                  fc="#B0B0B8", ec=C_FRAME, lw=1.5, zorder=2, hatch=".."))

    # ── Shim strips (visible as small rectangles on floor) ───────────────────────
    # Shims start at TRAY_BASE_Z (20mm) at near end and add slope on top
    SLOPE_EXAG_B = 8.0
    for shim_yd in [130, 250, 370, 490]:
        sh_h = TRAY_BASE_Z + (shim_yd - tray_yd_near) * slope_per_mm * SLOPE_EXAG_B
        ax4b.add_patch(plt.Rectangle(((shim_yd - 8), (0)),
                      16 / SC_B, max(sh_h, 1) / SC_B,
                      fc="#E8DCC0", ec="#A09070", lw=0.6, zorder=3))

    # ── Tray ─────────────────────────────────────────────────────────────────────
    tray_z_near_b = TRAY_BASE_Z  # floor plane at the near rim
    tray_z_far_b = TRAY_BASE_Z + (550 - tray_yd_near) * slope_per_mm * SLOPE_EXAG_B

    # Tray floor (from the gutter edge; the well spans the gutter at this X)
    yg_b = tray_yd_near + PROC_TRAY_GUTTER_W
    tray_z_near_b += (yg_b - tray_yd_near) * slope_per_mm * SLOPE_EXAG_B
    ax4b.fill([(yg_b), (550), (550), (yg_b)],
              [(tray_z_near_b), (tray_z_far_b),
               (tray_z_far_b + TRAY_T * 5), (tray_z_near_b + TRAY_T * 5)],
              fc="#C8D8E8", ec=C_FRAME, lw=1.2, zorder=4)

    # Near rim + the folded riser at the floor edge: one sheet with the well bottom, both drawn 6mm wide
    ax4b.add_patch(plt.Rectangle(((tray_yd_near - 3), (0)),
                  6 / SC_B, (TRAY_BASE_Z + rim_h) / SC_B,
                  fc="#C8D8E8", ec=C_FRAME, lw=1.2, zorder=4))
    ax4b.add_patch(plt.Rectangle(((yg_b - 6), (0)),
                  6 / SC_B, (tray_z_near_b + TRAY_T * 5) / SC_B,
                  fc="#C8D8E8", ec=C_FRAME, lw=1.2, zorder=4))

    # ── Pickup well (simplified at this scale): bottom on Z0, full to the gutter floor at the pickup ──
    sump_yd_b = PROC_TRAY_DRAIN_YD
    ax4b.add_patch(plt.Rectangle(((sump_yd_b), (0)),
                  PROC_TRAY_SUMP_D / SC_B, PROC_TRAY_GUTTER_Z_CENTER / SC_B,
                  fc="#B3D9F2", ec=C_FRAME, lw=1.2, alpha=0.6, zorder=5))

    # Pickup (simplified) — strainer face just off the well floor to above the rim
    tube_yd_b = sump_yd_b + PROC_TRAY_SUMP_D / 2
    RIM_TOP_B = TRAY_BASE_Z + rim_h  # 70mm
    tube_z_top_b = WK_DECK_H + WK_GRATE_T + 10  # 135mm — above walkway grate + clearance
    draw_pipe_path(ax4b, [tube_yd_b, tube_yd_b], [PROC_TRAY_SHEET_T + PICKUP_STRAINER_GAP, tube_z_top_b],
                   TUBE_OD, TUBE_WALL,
                   fc="#D0D0D0", ec=C_FRAME, zorder=5)
    ax4b.text((tube_yd_b/2), (RIM_TOP_B + 85), "PICKUP\nTUBE",
              ha="left", va="bottom", fontsize=5.5, color=C_FRAME,
              fontweight="bold", zorder=6)

    # ── Suction riser: up ~150mm above the walkway, then 90° +X (INTO the page) ──
    # P-04 sits on the pinhole-wall filter skid at X≈3300 (INTO the page in this section
    # at X=2399).  The suction rises only ~150mm above the walkway deck, then DOG-LEGS +X
    # (into the page) along the deck and rises to P-04 AT the skid — no tall wall riser.
    RISER_YD_B = tube_yd_b            # stays directly over the pickup
    RISER_Z_TOP = WK_DECK_H + 150     # 250 — ~150mm above the walkway deck, then turns into the page
    draw_pipe_path(ax4b, [RISER_YD_B, RISER_YD_B],
                   [tube_z_top_b - HOSE_OD, RISER_Z_TOP],
                   HOSE_OD, HOSE_WALL,
                   fc=C_BROWN, ec="#5A3020", zorder=4)

    # into-the-page (⊗) turn marker at the riser top — the pipe turns +X, leaving the section plane
    _rr = HOSE_OD / 1.5 / SC_B
    ax4b.add_patch(plt.Circle((RISER_YD_B, RISER_Z_TOP), _rr, fc="white", ec=C_BROWN, lw=1.3, zorder=6))
    _d = _rr * 0.7
    ax4b.plot([RISER_YD_B - _d, RISER_YD_B + _d], [RISER_Z_TOP - _d, RISER_Z_TOP + _d], color=C_BROWN, lw=1.0, zorder=7)
    ax4b.plot([RISER_YD_B - _d, RISER_YD_B + _d], [RISER_Z_TOP + _d, RISER_Z_TOP - _d], color=C_BROWN, lw=1.0, zorder=7)

    # ── Near walkway (Yd=0-300) — pickup pops UP through the grate ───────────────
    ax4b.add_patch(plt.Rectangle(((0), (WK_DECK_H - WK_GRATE_T)),
                  WALKWAY_W / SC_B, WK_GRATE_T / SC_B,
                  fc="#E0D6C8", ec="#8D6E63", lw=1.0, hatch="///", zorder=3,
                  alpha=0.7))

    # Destination leader — the dog-leg into the page to P-04 at the skid
    leader(ax4b, (RISER_YD_B), (RISER_Z_TOP),
           (RISER_YD_B + 250), (RISER_Z_TOP + 150),
           "RISER ~150mm ABOVE THE WALKWAY,\n"
           "then 90° +X (INTO PAGE) along the deck,\n"
           "rising to P-04 at the FILTER SKID (X=3300):\n"
           "P-04 → SV-02 → 3W-DV-02 → filter train",
           fs=6, color=C_PUMP, ha="left")

    # ── Dimensions ───────────────────────────────────────────────────────────────
    # Rim top above floor
    draw_dim_v(ax4b, (tray_yd_near - 50), (0), (RIM_TOP_B),
               f"{fmt_mm(RIM_TOP_B)}", fs=6.5, right=False)

    # Walkway
    draw_dim_v(ax4b, (WALKWAY_W + 265), (0), (WK_DECK_H),
               f"{fmt_mm(WK_DECK_H)}", fs=6, right=True)

    # ── Labels ───────────────────────────────────────────────────────────────────
    leader(ax4b, (WALKWAY_W/2), (WK_DECK_H),
           (200), (WK_DECK_H + 40),
           "WALKWAY", fs=6.5, color="#8D6E63")

    # ═════════════════════════════════════════════════════════════════════════════
    # PANEL C — PLAN VIEW: SUMP PICKUP → P-04 (FILTER SKID) (~1:8)
    # Looking down (standard plan orientation matching floorplan/IBC sheets):
    #   Horizontal = X (left=cargo door, right=sealed end)
    #   Vertical   = Yd (bottom=near wall/pinhole, top=far wall)
    # Sump pickup at left; suction runs +X above the walkway to P-04 on the skid.
    # ═════════════════════════════════════════════════════════════════════════════
    SC_C = 1.0

    SUMP_X = PROC_TRAY_DRAIN_X   # 2399mm — center pickup
    P04_SKID_X = 3300            # P-04 on the pinhole-wall filter skid (= PWP_FILTER_X1)
    SKID_YD = 104                # skid lane Yd (near the pinhole wall)
    TRAY_X_R = PROC_TRAY_X_R     # 4629mm

    X_VIEW_L = SUMP_X - 260
    X_VIEW_R = P04_SKID_X + 340
    YD_VIEW_BOT = -30
    YD_VIEW_TOP = 400

    ax4c.set_xlim((X_VIEW_L - 4), (X_VIEW_R + 4))
    ax4c.set_ylim((YD_VIEW_BOT - 4), (YD_VIEW_TOP + 4))

    # Panel C title
    ax4c.text(((X_VIEW_L + X_VIEW_R) / 2), (YD_VIEW_TOP + 15),
              "PLAN VIEW — SUMP PICKUP → P-04 (FILTER SKID) (AXES IN mm)",
              ha="center", va="bottom", fontsize=9, fontweight="bold",
              color="#1A237E", zorder=10)

    # ── Container near wall (Yd=0, horizontal line at bottom) ─────────────────
    ax4c.add_patch(plt.Rectangle(((X_VIEW_L - 20), (-WALL_T)),
                  (X_VIEW_R - X_VIEW_L + 40) / SC_C, WALL_T / SC_C,
                  fc="#B0B0B8", ec=C_FRAME, lw=1.2, zorder=2, hatch=".."))

    # ── Tray outline (partial) ─────────────────────────────────────────────────
    tray_x_l_vis = max(PROC_TRAY_X_L, X_VIEW_L)
    ax4c.add_patch(plt.Rectangle(((tray_x_l_vis), (tray_yd_near)),
                  (TRAY_X_R - tray_x_l_vis) / SC_C,
                  (400 - tray_yd_near) / SC_C,
                  fc="#E8F0F8", ec="#C8D8E8", lw=1.0, zorder=2, alpha=0.4))
    ax4c.text((SUMP_X - 30), (330),
              "PROCESSING TRAY", ha="center", va="center",
              fontsize=6, color="#6A8CAF", style="italic", alpha=0.7, zorder=3)

    # Near rim line (Yd=80, runs along X — horizontal)
    ax4c.plot([(tray_x_l_vis), (X_VIEW_R)],
             [(tray_yd_near), (tray_yd_near)],
             color="#C8D8E8", lw=2.0, zorder=4)

    # ── Sump (small rectangle inside tray at near rim) ─────────────────────────
    ax4c.add_patch(plt.Rectangle(
        ((SUMP_X - PROC_TRAY_SUMP_W / 2), (PROC_TRAY_DRAIN_YD)),
        PROC_TRAY_SUMP_W / SC_C, PROC_TRAY_SUMP_D / SC_C,
        fc="#B3D9F2", ec=C_FRAME, lw=1.0, zorder=5))
    ax4c.text((SUMP_X), (PROC_TRAY_DRAIN_YD + PROC_TRAY_SUMP_D / 2),
              "SUMP", ha="center", va="center", fontsize=5.5,
              fontweight="bold", color="#0D47A1", zorder=6)

    # ── Pickup riser end-on (vertical suction seen from above, at the sump) ─────
    draw_pipe_end(ax4c, (SUMP_X), (SKID_YD),
                  HOSE_OD / 2 / SC_C, HOSE_WALL / SC_C,
                  fc=C_BROWN, ec=C_FRAME, bore_fc="white", zorder=8)

    # ── P-04 on the pinhole-wall filter skid ────────────────────────────────────
    ax4c.add_patch(plt.Circle(
        ((P04_SKID_X), (SKID_YD)),
        44 / SC_C,
        fc="#E8884A", ec=C_FRAME, lw=1.2, zorder=6))
    ax4c.text((P04_SKID_X), (SKID_YD + 82),
              "P-04\n(filter skid)", ha="center", va="center", fontsize=5.5,
              fontweight="bold", color="#E8884A", zorder=7)

    # ── Suction: sump riser → runs ABOVE the walkway (+X) to P-04 ────────────────
    draw_pipe_path(ax4c,
                   [SUMP_X, P04_SKID_X - 44],
                   [SKID_YD, SKID_YD],
                   HOSE_OD, HOSE_WALL,
                   fc=C_BROWN, ec="#5A3020", zorder=6)

    # ── Labels ──────────────────────────────────────────────────────────────────
    leader(ax4c, (SUMP_X), (SKID_YD - 22),
           (SUMP_X - 30), (-58),
           "VERTICAL RISER\n(pops UP through walkway)", fs=6, color=C_BROWN)

    ax4c.text(((SUMP_X + P04_SKID_X) / 2), (SKID_YD + 26),
              "½in SUCTION — ABOVE THE WALKWAY", ha="center", va="bottom",
              fontsize=6, color=C_BROWN, style="italic", zorder=7)

    # ── Dimension: sump → P-04 (X distance) ─────────────────────────────────────
    draw_dim_h(ax4c, (SUMP_X), (P04_SKID_X),
               (SKID_YD - 62),
               f"{fmt_mm(P04_SKID_X - SUMP_X)}", fs=6)

    # ── Notes axes (full-width strip above title block) ─────────────────────────
    ax4_notes = fig4.add_axes([0.04, 0.06, 0.92, 0.10])
    ax4_notes.set_xlim(0, 100)
    ax4_notes.set_ylim(0, 10)
    ax4_notes.axis("off")

    notes4 = [
        "NOTES:",
        f"1. Pickup well bottom sits ON the container floor (Z=0), pressed {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter.",
        f"2. Tray floor plane Z={fmt_mm(PROC_TRAY_SUMP_Z)} at the near rim; floor edge dips with the gutter at the pickup.",
        "3. Shims taper with the floor; a tapered gutter shim sets the gutter fall.",
        "4. Pickup tube lifts out for cleaning (no tools).",
        "5. P-04: Shurflo 2088, 12V DC, self-priming, on the pinhole-wall filter skid.",
        "6. Suction rises vertically through the walkway, then runs above it to P-04.",
        "7. Tray slope exaggerated in Section A-A (Detail A at true scale).",
    ]
    draw_notes(ax4_notes, notes4, 38, 9.25, spacing=1.1,
               fs=7, width=26, color=C_TEXT, title_color=C_TEXT,
               font={"fontfamily": "monospace"})

    flow_notes = [
        "FLOW PATH:",
        f"1. Water drains by gravity to the center pickup well (Yd={fmt_mm(PROC_TRAY_DRAIN_YD)})",
        "2. Pickup + foot valve; suction rises through the walkway",
        "3. Runs +X above the walkway to P-04 on the filter skid",
        "4. P-04 -> SV-02 sample tap -> 3W-DV-02 diverter",
        "5. Recycle -> F1/F2/F3 filter train -> SV-01 -> 3W-DV-01",
        "6. DV-01: IBC-3 (recycle) / IBC-4 (waste) when selected",
    ]
    draw_notes(ax4_notes, flow_notes, 70, 9.25, spacing=1.1,
               fs=7, width=26, color=C_TEXT, title_color=C_TEXT,
               font={"fontfamily": "monospace"})


    _save(fig4, "water-system-sheet4")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
    draw_sheet4()
