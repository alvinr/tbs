#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_water_system.py — Sheet 1 of the water system set: the flow schematic (three-system P&ID), which has no part geometry.

Sheets 2 to 4 are cut from the part definitions: src/cad/water_sheets.py.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from tbs_constants import C_PIPE_FITTING, TAP_X, C_BLUE_IBC, C_BROWN_IBC, C_WASTE_IBC, C_PUMP, DIAGRAMS_DIR
import os
from tbs_title_block import title_block
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
from tbs_drawing import draw_mixed_pipe, fmt_mm, fmt_num
from tbs_constants import FP_IMAGE_W, FP_IMAGE_H, DIAGRAM_DPI, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE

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


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — PROCESSING TRAY DRAINAGE PLAN (water flow direction)
# ═══════════════════════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — PROCESSING TRAY DRAIN CROSS-SECTION ELEVATION
# Two panels:
#   LEFT  — Zoomed detail of sump well + pickup tube + shim strips (~1:2)
#   RIGHT — Full cross-section: sump pickup riser up through the walkway to P-04
#           on the pinhole-wall filter skid -> SV-02 -> 3W-DV-02 -> filter train (~1:15)
# Horizontal = Yd, Vertical = Z (height above floor).
# ═══════════════════════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    draw_sheet1()
