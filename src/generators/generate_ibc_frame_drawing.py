#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_ibc_frame_drawing.py  —  TBS-001 IBC Support Frame Fabrication Drawings

Four-sheet fabrication drawing set for the welded 2×2×0.120in steel (A500)
IBC stacking frame.  Shows frame structure only — no IBCs, plumbing, or
other container equipment.

Sheet 1 — Front Elevation (looking +X toward sealed end; near/pinhole wall at right, far wall at left)
Sheet 2 — Side Elevation (looking along Yd from near wall)
Sheet 3 — Plan View (looking down at platform level)
Sheet 4 — Fabrication Details (hanger / cleat / ring / panel + L-brackets, with weld + fastener callouts)

Each sheet includes dimensional callouts and assembly detail insets.

Frame concept (ibc-reconfig-v2 — restraint-only deep 4-leg box):
  The 1000L caged totes DIRECT-STACK cage-on-cage (52mm headroom, no load-bearing
  deck), so the frame only RESTRAINS.  It is a DEEP 4-LEG BOX at the corridor mouth:
  a FRONT upright pair (X4654) + a BACK pair 450mm behind (X5104), each column at
  Yd 1046/1266, tied by butt-jointed top + bottom rings.  Each of the 4 legs is
  anchored to the floor by a foot plate that runs from the leg's tote-side face inboard only and bolts
  (2× M12 in its corridor-side tab, FA2) to a corridor-only floor-anchor sub-plate self-tapped into the
  cross-members (FA1); nothing reaches under a bottom-tote pallet, and the front feet clear the tray.  The box carries the Corridor pump panel +
  drain-riser spine on its BACK uprights.  Transport restraint is by front retaining
  8 bars (2/tier: Z500/950 + Z1500/1950) whose wall ends drop into Simpson-style joist hangers through-
  bolted to exterior backing plates, plus D-ring lashing.  Geometry matches the 3D
  cp.frame() (generate_corridor_water_panel.py).

  rev 12: the right walkway's 2 support arms cantilever off the corridor uprights
  (at Yd 1046/1266) and project off the FRONT of the frame toward the walkway —
  drawn here (Sheets 2 + 3) as the walkway-support brackets that attach to this
  frame.  Geometry single-sourced with the 3D models via the RWK_* constants
  (ibc_cantilever_arms() in generate_sketchup_model.py).
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

from tbs_constants import WALL_SLEEVE_OD, WALL_SLEEVE_ID, IBC_BOTTLE_TOP_Z
from tbs_constants import C_WID, C_HGT, IBC_COL_X, IBC_W, IBC_D, IBC_H_1000, IBC_H_STK_1000, BLUE_IBC_Y, IBC_FAR_Y, IBC_PALLET_H, IBC_CAGE_TUBE_D, IBC_CAGE_RAIL_W, IBC_CAGE_INSET, IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y, IBC_VALVE_Z, IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, IBC_FOOT_TAB, FLOOR_PLATE_T, IBC_FOOT_BOLT_D, IBC_FOOT_BOLT_PCD, IBC_FOOT_BOLT_N, IBC_FRONT_FOOT_DX, PANEL_FRAME_TOP_Z, WALKWAY_RIGHT_X, WALKWAY_H, WALKWAY_GRATE_T, CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR, IBC_FRAME_RHS, DIAGRAMS_DIR
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, hatch_rect
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_CL, C_DIM, C_STEEL
from tbs_constants import STEEL_ANGLE_LEG, STEEL_ANGLE_T
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
import generate_corridor_water_panel as cwp                    # noqa: E402  (rear-panel bracket heights + chase — single source)
from generate_ibc_plate_schedule import TAB_HOLE_D             # noqa: E402

# ── Palette ──────────────────────────────────────────────────────────────────
C_FRAME  = "#606068"       # frame RHS steel (darker)
C_WELD   = "#C04040"       # weld symbols
C_BOLT   = "#3A3A42"       # bolt heads / nuts (dark)
C_DETAIL = "#E8E0D8"       # detail inset background

# ── Frame constants ──────────────────────────────────────────────────────────
FRAME_RHS  = 50.8          # section size: 2×2×0.120in steel SHS (#26)
FRAME_T    = 3             # RHS wall thickness
FRAME_FOOTPRINT_W = C_WID  # 2362mm wall-to-wall
FRAME_FOOTPRINT_D = 450    # depth along X — deep 4-leg box (cp.frame DEPTH: front X4654 → back X5104)
MAT_T      = 12            # anti-slip rubber mat thickness

# Derived positions (Yd, container coordinates)
NEAR_COL_R = BLUE_IBC_Y + IBC_D       # 1046 — near corridor edge
FAR_COL_L  = IBC_FAR_Y                # 1316 — far corridor edge
CORRIDOR_W = FAR_COL_L - NEAR_COL_R   # 270mm

# Corridor post Yd positions (inner faces, where IBC column meets corridor)
POST_NEAR_YD = NEAR_COL_R             # 1046
POST_FAR_YD  = FAR_COL_L - FRAME_RHS  # 1266

# Heights (ibc-reconfig-v2: 1000L direct-stack, restraint-only frame)
PLATFORM_Z = IBC_H_1000                # 1168 — direct-stack junction (cage-on-cage, no deck)
STACK_Z    = IBC_H_STK_1000            # 2336 — stack top
TOP_Z      = IBC_H_STK_1000 - 40       # 2296 — restraint frame top

# Frame X positions (frame-local, 0 = front/IBC-corridor mouth). Deep 4-leg box: a
# FRONT pair (X4654) + a BACK pair 450mm behind (X5104), tied by top + bottom rings.
FX_FRONT = 0
FX_BACK  = FRAME_FOOTPRINT_D          # 450 — back upright pair
FX_MID   = FRAME_FOOTPRINT_D // 2     # legacy alias (unused)
FX_POSTS = [FX_FRONT, FX_BACK]        # front + back upright stations

# Anti-rotation lip
LIP_H = 40    # height above platform
LIP_T = 5     # thickness (steel plate)

# D-ring lashing
DRING_SIZE     = 25
DRING_STANDOFF = 30
DRING_WLL      = 1100

# Access gate
GATE_H      = 300
GATE_BOLT_D = 12
GATE_BOLT_N = 4


# ── Right-walkway cantilever arm (rev12) ──────────────────────────────────────
# The right walkway is carried by 2 arms that cantilever off the corridor uprights
# (at Yd = POST_NEAR_YD / POST_FAR_YD) and reach inward to the walkway long beams.
# Drawn here as the walkway-support brackets that ATTACH TO this frame.
FRAME_X0_GLOBAL = IBC_COL_X - 65          # frame-local X=0 maps to this global X (4609)
ARM_X_UP_L  = (IBC_COL_X + 60) - FRAME_X0_GLOBAL   # arm root at the upright (frame-local X ≈ 125)
ARM_X_TIP_L = WALKWAY_RIGHT_X - FRAME_X0_GLOBAL    # arm tip reaches the walkway left beam (≈ -280)
ARM_Z0      = 70                                   # arm bottom Z
ARM_Z1      = WALKWAY_H - WALKWAY_GRATE_T           # arm top Z (= grate bottom, 115)
ARM_W       = 40                                   # 2×1×0.120in steel
ARM_YDS     = (CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR - IBC_FRAME_RHS)  # 1046, 1266 (= POST_NEAR/FAR_YD)
C_ARM       = "#9098A0"                            # walkway-steel (distinct from frame)

# Floor flange foot (under each corridor upright)
FOOT_PLATE   = IBC_FOOT_PLATE     # 150mm along X
FOOT_PLATE_D = IBC_FOOT_PLATE_D   # 100.8mm along Yd — upright + corridor-side tab
FOOT_TAB     = IBC_FOOT_TAB       # 50mm tab past the upright's inboard face (bolt row mid-tab)
FOOT_PLATE_T = IBC_FOOT_PLATE_T   # 12mm thick
PT           = FLOOR_PLATE_T       # floor-anchor sub-plate (strongback) thickness — the feet SIT ON it, so the
                                   # upright base rises by PT and the post is cut shorter by PT (frame top fixed)
FOOT_BOLT_D  = IBC_FOOT_BOLT_D    # M12
FOOT_BOLT_PCD = IBC_FOOT_BOLT_PCD # 100mm X pitch of the bolt pair
FOOT_BOLT_N  = IBC_FOOT_BOLT_N    # 2 per foot

# ── IBC anatomy derived heights ─────────────────────────────────────────────
# (base constants imported from tbs_constants.py)
IBC_BOTTLE_TOP = IBC_BOTTLE_TOP_Z                # bottle top surface (the top cap sits on it, under the rail)
IBC_BOTTLE_BASE = IBC_PALLET_H                   # bottle starts at pallet top

# Ghost IBC colors
C_PALLET  = "#8B7355"    # pallet base (wood/steel brown)
C_BOTTLE  = "#B8D4E8"    # HDPE bottle (translucent blue)
C_CAGE    = "#707070"    # galvanized cage wire


# ═══════════════════════════════════════════════════════════════════════════════
# Helper — draw a filled RHS cross-section (cut view)
# ═══════════════════════════════════════════════════════════════════════════════
def _rhs_rect(ax, x, y, w, h, *, fc=C_FRAME, lw=1.5, zo=5,
              alpha=0.7, hatch=None):
    """Draw a filled rectangle representing an RHS member in elevation."""
    ax.add_patch(Rectangle(((x), (y)), (w), (h),
                            fc=fc, ec=C_OUT, lw=lw, zorder=zo,
                            alpha=alpha, hatch=hatch))


def _weld_tick(ax, x, y, *, side='right', size=8, zo=10):
    """Draw a small fillet weld symbol (V-tick) at a joint."""
    s = size
    if side == 'right':
        ax.plot([(x), (x + s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x + s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'left':
        ax.plot([(x), (x - s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'up':
        ax.plot([(x), (x + s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y + s)], color=C_WELD,
                lw=1.5, zorder=zo)
    elif side == 'down':
        ax.plot([(x), (x + s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)
        ax.plot([(x), (x - s)], [(y), (y - s)], color=C_WELD,
                lw=1.5, zorder=zo)


# ═══════════════════════════════════════════════════════════════════════════════
# Standard fastener-in-section symbols (bolt / countersunk+captive-nut / break line)
# ═══════════════════════════════════════════════════════════════════════════════
C_SHANK = "#D8D8DC"


def _bolt(ax, x, y, L, *, d=13, vert=False, nut=True, zo=9):
    """A bolt in SECTION (standard convention): hex head + shank + nut. Runs +L from (x,y) in +x
    (or +y if vert); head at the start, nut at the far end."""
    hh, hl = d * 1.7, d * 0.7          # head/nut across-flats + length
    if not vert:
        ax.add_patch(Rectangle((x - hl, y - hh/2), hl, hh, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=zo))
        ax.add_patch(Rectangle((x, y - d/2), L, d, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=zo))
        if nut:
            ax.add_patch(Rectangle((x + L, y - hh/2), hl, hh, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=zo))
    else:
        ax.add_patch(Rectangle((x - hh/2, y - hl), hh, hl, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=zo))
        ax.add_patch(Rectangle((x - d/2, y), d, L, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=zo))
        if nut:
            ax.add_patch(Rectangle((x - hh/2, y + L), hh, hl, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=zo))


def _csk_captive(ax, x, y, *, wood_th=40, d=11, zo=9):
    """A countersunk machine screw driven from a WOOD face (at x, going +x through wood_th) into a
    captive tee-nut drawn as a RECTANGLE flush on the back face — per the ply-mount convention."""
    ax.fill([x, x, x + d, x + d], [y - d, y + d, y + d*0.35, y - d*0.35], color=C_BOLT, zorder=zo+1)   # CSK head sunk in the wood
    ax.add_patch(Rectangle((x, y - d*0.3), wood_th, d*0.6, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=zo))    # shank through wood
    ax.add_patch(Rectangle((x + wood_th, y - d), 9, 2*d, fc=C_BOLT, ec=C_OUT, lw=0.9, zorder=zo+1))     # captive tee-nut RECTANGLE on the back


def _break(ax, x, y0, y1, *, amp=8, zo=11):
    """A jagged (zig-zag) break line across a member — diagrammatic 'member continues'."""
    import numpy as _np
    ys = _np.linspace(y0, y1, 9)
    xs = [x + (amp if i % 2 else -amp) for i in range(len(ys))]
    xs[0] = xs[-1] = x
    ax.plot(xs, ys, color=C_OUT, lw=1.1, zorder=zo)


# ═══════════════════════════════════════════════════════════════════════════════
# Floor flange foot helpers (anchor each corridor upright to the container floor)
# ═══════════════════════════════════════════════════════════════════════════════
def _foot_elev(ax, x0, w, *, zo=7):
    """Welded 12mm floor foot in elevation (edge-on), spanning x0..x0+w and sitting ON the
    floor-anchor sub-plate (drawn once per view by `_subplate_elev`).  The foot top = PT (the
    upright base), so the post is cut shorter by the plate thickness and the frame top is unchanged."""
    _rhs_rect(ax, x0, PT - FOOT_PLATE_T, w, FOOT_PLATE_T, fc=C_STEEL, lw=1.4, zo=zo)


def _foot_yd(post_yd):
    """Yd span of a foot: from the upright's OUTER (tote-side) face, inboard through the corridor-side
    tab — nothing reaches under a bottom-tote pallet.  Returns (yd0, yd1, bolt-row yd)."""
    if post_yd < C_WID / 2:
        return post_yd, post_yd + FOOT_PLATE_D, post_yd + FRAME_RHS + FOOT_TAB / 2
    y1 = post_yd + FRAME_RHS
    return y1 - FOOT_PLATE_D, y1, y1 - FRAME_RHS - FOOT_TAB / 2


def _subplate_elev(ax, x0, x1, *, zo=6):
    """The ONE floor-anchor sub-plate (strongback) under all the feet, lying on the floor; winged
    TEKs self-tap it into the cross-members (FA1).  Container-dependent length."""
    _rhs_rect(ax, x0, -FOOT_PLATE_T, x1 - x0, PT, fc=C_STEEL, lw=1.2, zo=zo)                 # sub-plate on the floor
    n = max(3, round((x1 - x0) / 95))
    for i in range(n):                                                                       # winged TEKs: plate → floor/members
        xx = x0 + (i + 0.5) * (x1 - x0) / n
        ax.plot([xx, xx], [PT - FOOT_PLATE_T, -FOOT_PLATE_T - 26], color=C_BOLT, lw=1.4, zorder=zo + 1)
        ax.plot(xx, -FOOT_PLATE_T - 26, 'v', color=C_BOLT, ms=3.5, mew=0, zorder=zo + 1)


def _subplate_x():
    """Frame-local X span of the sub-plate: front foot's −X edge → back foot's +X edge + 30mm."""
    return (FX_FRONT + FRAME_RHS / 2 + IBC_FRONT_FOOT_DX - FOOT_PLATE / 2,
            FX_BACK + FRAME_RHS / 2 + FOOT_PLATE / 2 + 30)


def _foot_plan(ax, cx, post_yd, *, zo=7):
    """Floor foot in plan: 150mm (X) × upright+tab (Yd), with the 2 bolts in the corridor-side tab."""
    y0, y1, by = _foot_yd(post_yd)
    ax.add_patch(Rectangle((cx - FOOT_PLATE / 2, y0), FOOT_PLATE, y1 - y0,
                           fc=C_STEEL, ec=C_OUT, lw=1.2, alpha=0.5, zorder=zo))
    for dx in (-FOOT_BOLT_PCD / 2, FOOT_BOLT_PCD / 2):
        ax.plot((cx + dx), by, 'o', color=C_OUT, ms=4, mfc='white', mew=1.2, zorder=zo + 1)


# ═══════════════════════════════════════════════════════════════════════════════
# Ghost IBC helpers — show cage/pallet anatomy as context for frame interface
# ═══════════════════════════════════════════════════════════════════════════════
def _ghost_ibc_elev(ax, yd, z_base, width, *, label="", zo=2.5, valve="face"):
    """Draw a ghost IBC in elevation view showing pallet, bottle, cage anatomy.

    yd      — left edge Yd position
    z_base  — bottom of pallet (Z=0 for bottom tier, Z=platform for top tier)
    width   — IBC width in this view direction (IBC_D for front, IBC_W for side)
    """
    # Pallet base
    ax.add_patch(Rectangle(((yd), (z_base)),
                            (width), (IBC_PALLET_H),
                            fc=C_PALLET, ec=C_CAGE, lw=0.8, alpha=0.15,
                            zorder=zo))
    # Fork pocket slots (2 openings on each side)
    fork_w = width * 0.25
    for fx_off in [width * 0.15, width * 0.60]:
        ax.add_patch(Rectangle(((yd + fx_off), (z_base + 20)),
                                (fork_w), (IBC_PALLET_H - 40),
                                fc=BG, ec=C_CAGE, lw=0.4, alpha=0.3,
                                zorder=zo + 0.1))

    # HDPE bottle (inner container)
    bottle_z = z_base + IBC_BOTTLE_BASE
    bottle_top = z_base + IBC_BOTTLE_TOP
    bottle_h = bottle_top - bottle_z
    bi = IBC_BOTTLE_INSET_Y if width == IBC_D else IBC_BOTTLE_INSET_X
    ax.add_patch(Rectangle(((yd + bi), (bottle_z)),
                            (width - 2 * bi), (bottle_h),
                            fc=C_BOTTLE, ec=C_CAGE, lw=0.5, alpha=0.12,
                            zorder=zo + 0.2))

    # Cage top rail
    rail_z = z_base + IBC_H_1000 - IBC_CAGE_RAIL_W
    ax.add_patch(Rectangle(((yd), (rail_z)),
                            (width), (IBC_CAGE_RAIL_W),
                            fc=C_CAGE, ec=C_CAGE, lw=0.8, alpha=0.2,
                            zorder=zo + 0.3))

    # Cage corner tubes (shown as vertical strips at edges)
    ci = IBC_CAGE_INSET
    for tube_yd in [yd + ci, yd + width - ci]:
        ax.add_patch(Rectangle(((tube_yd - IBC_CAGE_TUBE_D / 2),
                                 (z_base + IBC_PALLET_H - 28)),
                                (IBC_CAGE_TUBE_D),
                                (IBC_H_1000 - IBC_PALLET_H + 28),
                                fc=C_CAGE, ec=C_CAGE, lw=0.6, alpha=0.15,
                                zorder=zo + 0.3))

    # Cage horizontal mid-rail (wire mesh represented by a single mid line)
    mid_z = z_base + IBC_PALLET_H + (IBC_H_1000 - IBC_PALLET_H) / 2
    ax.plot([(yd + ci), (yd + width - ci)],
            [(mid_z), (mid_z)],
            color=C_CAGE, lw=0.5, alpha=0.25, zorder=zo + 0.2)

    # Outlet valve is centered on the 1,000mm (walkway, -X) face: face-on when
    # looking along X, on the -X edge when looking along Yd.
    valve_y = yd + width / 2 if valve == "face" else yd + IBC_CAGE_INSET
    ax.add_patch(Circle(((valve_y), (z_base + IBC_VALVE_Z)),
                         (15), fc=C_CAGE, ec=C_CAGE, lw=0.8,
                         alpha=0.25, zorder=zo + 0.4))

    # Label
    if label:
        ax.text((yd + width / 2), (z_base + IBC_H_1000 / 2), label,
                ha="center", va="center", fontsize=5.5, color=C_CAGE,
                alpha=0.5, **FONT, zorder=zo + 0.5)


def _ghost_ibc_plan(ax, x, yd, w, d, *, label="", zo=2.5):
    """Draw a ghost IBC in plan view showing pallet footprint, cage tubes,
    and bottle outline.

    x, yd — bottom-left corner in plan coordinates
    w     — width along X axis
    d     — depth along Yd axis
    """
    # Pallet footprint
    ax.add_patch(Rectangle(((x), (yd)), (w), (d),
                            fc=C_PALLET, ec=C_CAGE, lw=0.8, alpha=0.08,
                            zorder=zo))

    # Bottle outline (inset from pallet)
    bx, by = IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y
    ax.add_patch(Rectangle(((x + bx), (yd + by)),
                            (w - 2 * bx), (d - 2 * by),
                            fc=C_BOTTLE, ec=C_CAGE, lw=0.5, alpha=0.08,
                            zorder=zo + 0.2))

    # Cage corner tubes (4 circles at corners)
    ci = IBC_CAGE_INSET
    r = IBC_CAGE_TUBE_D / 2
    for cx, cy in [(x + ci, yd + ci),
                   (x + w - ci, yd + ci),
                   (x + ci, yd + d - ci),
                   (x + w - ci, yd + d - ci)]:
        ax.add_patch(Circle(((cx), (cy)), (r),
                             fc=C_CAGE, ec=C_CAGE, lw=0.6,
                             alpha=0.25, zorder=zo + 0.3))

    # Pallet runner lines (2 runners along X, typical for US format)
    for runner_yd in [yd + d * 0.25, yd + d * 0.75]:
        ax.plot([(x + 20), (x + w - 20)],
                [(runner_yd), (runner_yd)],
                color=C_PALLET, lw=1.5, alpha=0.2, zorder=zo + 0.1)

    ax.add_patch(Circle(((x), (yd + d / 2)), (15), fc=C_CAGE, ec=C_CAGE, lw=0.8,
                         alpha=0.25, zorder=zo + 0.4))

    if label:
        ax.text((x + w / 2), (yd + d / 2), label,
                ha="center", va="center", fontsize=5.5, color=C_CAGE,
                alpha=0.5, **FONT, zorder=zo + 0.5)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Front Elevation
#
# Looking along X toward the sealed end wall.  Shows full container width
# (Yd axis horizontal, Z axis vertical).  Frame members and ghost IBC
# outlines showing cage/pallet anatomy.
#
# Visible members:
#   - 2 corridor uprights (front bay, cut section)
#   - 3 transverse beams per level (near col, corridor, far col)
#   - Wall brackets at near and far walls
#   - Anti-rotation lip on platform
#   - D-ring lashing points
#   - Access gates on corridor face
#   - Ghost IBC outlines showing pallet/cage/bottle interface
#   - Behind: mid and back bay uprights shown dashed
# ═══════════════════════════════════════════════════════════════════════════════
def _cut_list(ax, x, y):
    """Member cut list — lengths computed from the frame geometry (Phase D, fab-grade)."""
    ring_yd = (FAR_COL_L - FRAME_RHS) - (NEAR_COL_R + FRAME_RHS)   # Yd ring-rail clear span
    ring_x  = FRAME_FOOTPRINT_D - FRAME_RHS                        # X ring-rail clear span
    rows = [
        "MEMBER CUT LIST",
        " qty  member                section       length (mm)",
        f"  4   upright               2×2×0.120 RHS  {TOP_Z - PT:.0f}",
        f"  4   ring rail (Yd)        2×2×0.120 RHS  {ring_yd:.0f}",
        f"  4   ring rail (X)         2×2×0.120 RHS  {ring_x:.0f}",
        f"  8   front retaining bar   50×20×3 RHS    {NEAR_COL_R:.0f}",
        f"  4   floor foot plate      12mm A36       {FOOT_PLATE}×{FOOT_PLATE_D:.0f}",
        f"  1   floor-anchor sub-plate {FLOOR_PLATE_T:.0f}mm A36       container-dep.",
        f"  8   wall backing plate    8mm A36        60×205",
        f"  8   wall joist hanger     4mm weldment   per detail",
        f"  8   bar→upright cleat     6mm angle      per detail",
        f"  6   rear-panel bracket    1×1×3/16 angle per detail",
        f" 12   pump-support L-brkt   1×1×3/16 angle per detail",
        f"  4   ribbon cross-beam     25×3 flat bar  ~300",
    ]
    draw_notes(ax, rows, x, y, spacing=(24), fs=6.2, font=FONT, width=(700))


def _datum_tol_block(ax, x, y):
    """Datum + tolerance callouts (Phase C scheme, §3.6)."""
    rows = [
        "DATUMS & TOLERANCES  (ISO 13920 Class B; AWS D1.1 welds)",
        " A = 4-foot underside plane    B = front-upright faces (X4654)",
        " C = corridor CL (Yd1181)",
        " foot coplanarity ⟂A ......... ±1.5",
        f" upright plumb ⟂A ............ ±2 over {TOP_Z - PT:.0f}",
        " frame diagonal square ....... ±3",
        f" foot M12 hole pitch ({FOOT_BOLT_PCD}) .. ±0.5",
        " bar-seat / hanger-pocket Z .. ±2",
        " backing-plate M12 holes ..... ±1",
        " corridor clear width ........ +2 / −0",
    ]
    draw_notes(ax, rows, x, y, spacing=(24), fs=6.2, font=FONT, width=(700))


def sheet1():
    """Sheet 1 — Front elevation of IBC support frame."""

    YD_LO = -980   # wide right margin to seat the cut-list + datum/tolerance blocks
    YD_HI = FRAME_FOOTPRINT_W + 300
    Z_LO  = -400
    Z_HI  = TOP_Z + 700

    fig, ax = plt.subplots(figsize=(20, 22))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.invert_xaxis()   # looking +X toward sealed end -> near/pinhole wall at right
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Title ────────────────────────────────────────────────────────────────
    ax.text((FRAME_FOOTPRINT_W * 0.5), (TOP_Z + 680),
            "FRONT ELEVATION — LOOKING +X TOWARD SEALED END (NEAR/PINHOLE WALL AT RIGHT, FAR WALL AT LEFT)",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Ghost IBC outlines (cage/pallet anatomy) — v2 layout: Brown/Waste bottom,
    #    Blue on top; DIRECT-STACK so the top tier sits at the junction (no deck). ──
    plat_top = PLATFORM_Z                       # 1168 — top tier bears directly on the lower tote
    _ghost_ibc_elev(ax, BLUE_IBC_Y, 0, IBC_D,
                    label="IBC-3\n(BROWN, BOT NEAR)")
    _ghost_ibc_elev(ax, IBC_FAR_Y, 0, IBC_D,
                        label="IBC-4\n(WASTE, BOT FAR)")
    # Top tier (direct-stack)
    _ghost_ibc_elev(ax, BLUE_IBC_Y, plat_top, IBC_D,
                    label="IBC-1\n(BLUE, TOP NEAR)")
    _ghost_ibc_elev(ax, IBC_FAR_Y, plat_top, IBC_D,
                        label="IBC-2\n(BLUE, TOP FAR)")

    # ── Front pair of the deep 4-leg box — two full-height corridor uprights.
    #    A matching BACK pair sits 450mm behind (occluded in this front view). ──
    for uyd in (POST_NEAR_YD, POST_FAR_YD):
        _rhs_rect(ax, uyd, PT, FRAME_RHS, TOP_Z - PT, alpha=0.85, hatch="///")   # base raised onto the sub-plate → post cut shorter by PT

    # Top + bottom rings tie the near & far uprights across the corridor (front ring pair).
    for rz in (PT, TOP_Z - FRAME_RHS):
        _rhs_rect(ax, POST_NEAR_YD + FRAME_RHS, rz,
                  POST_FAR_YD - (POST_NEAR_YD + FRAME_RHS), FRAME_RHS,
                  fc=C_FRAME, alpha=0.7, lw=1.2, zo=6)

    # Floor feet on the ONE floor-anchor sub-plate — corridor-only, between the uprights' outer faces.
    _subplate_elev(ax, POST_NEAR_YD, POST_FAR_YD + FRAME_RHS)
    for uyd in (POST_NEAR_YD, POST_FAR_YD):
        y0, y1, _ = _foot_yd(uyd)
        _foot_elev(ax, y0, y1 - y0)

    # Direct-stack junction line (totes bear cage-on-cage — no deck, 52mm headroom).
    for col_l, col_r in [(BLUE_IBC_Y, NEAR_COL_R), (IBC_FAR_Y, IBC_FAR_Y + IBC_D)]:
        ax.plot([(col_l), (col_r)], [(PLATFORM_Z)] * 2,
                color=C_OUT, lw=2.0, zorder=8)

    # Front retaining bars — TWO per tote face (upper + lower), 4 levels total (loaded-transport case).
    # Each bar covers its column, ends (cleated) at the upright's OUTSIDE edge (NEAR_COL_R / FAR_COL_L), and
    # its wall end runs to the INSIDE of the container wall, resting on the hanger SHELF.
    WALL_T, BPT, SHELF_D = 14, 8, 55                   # container-wall thickness (exaggerated) / backing-plate thickness / shelf projection
    # Container side walls — full-height ghost outline (same light rendering as the IBC totes), at each side
    for wall_yd, din in ((0, +1), (C_WID, -1)):
        ax.add_patch(Rectangle((min(wall_yd, wall_yd - din * WALL_T), 0), WALL_T, C_HGT,
                               fc=C_CAGE, ec=C_CAGE, lw=0.8, alpha=0.15, zorder=1))
    for bz in (500, 950, 1500, 1950):
        for y0, y1 in ((0, NEAR_COL_R), (FAR_COL_L, C_WID)):
            _rhs_rect(ax, y0, bz, y1 - y0, FRAME_RHS,
                      fc=C_STEEL, alpha=0.55, lw=1.0, zo=9)
    # Wall hangers: the bar's wall end is secured by the SAME L-cleat as the post end (horizontal leg the bar
    # sits on + vertical leg on the bar front, 1 horizontal BC-W bolt through the leg + the bar web), welded to an
    # INSIDE plate.  That inside plate + an OUTSIDE backing plate clamp the container wall (shown as the GAP
    # between them) with 2× M12 (WH) through-bolts run HORIZONTALLY through both plates (head out, nut in).
    def _wall_hanger(wall_yd, din, bz):
        bmid = bz + FRAME_RHS / 2
        wo = wall_yd - din * WALL_T                    # wall OUTER face
        bpo = wo - din * BPT                           # backing-plate OUTER face
        ipf = wall_yd + din * 8                        # INSIDE plate inner face
        lout = wall_yd + din * SHELF_D                 # L-cleat projects into the corridor
        def _seg(a, b, z0, h, **kw):
            ax.add_patch(Rectangle((min(a, b), z0), abs(b - a), h, **kw))
        _seg(wo, bpo, bz - 60, FRAME_RHS + 120, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8)                 # OUTSIDE backing plate
        _seg(wall_yd, ipf, bz - 60, FRAME_RHS + 120, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8)            # INSIDE plate
        # SAME L-cleat as the post end (welded to the inside plate): horizontal leg (bar sits on it) + vertical
        # leg on the bar FRONT, with 1 HORIZONTAL BC-W bolt through the leg + the bar web (end-on in this view).
        _seg(ipf, lout, bz - 11, 11, fc=C_FRAME, ec=C_OUT, lw=0.9, zorder=8)                            # L horizontal leg (shelf, edge-on)
        _seg(ipf, lout, bz - 2, FRAME_RHS + 4, fc=C_FRAME, ec=C_OUT, lw=0.9, alpha=0.45, zorder=11)     # L vertical leg (bar FRONT, welded to the inside plate)
        for zz in (bz - 24, bz + FRAME_RHS + 24):      # 2× WH through-bolts — HORIZONTAL, STACKED, through both plates + wall
            _seg(bpo, ipf + din * 6, zz - 4.5, 9, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=12)              # shank (protrudes past the inside plate for the nut)
            _seg(bpo, bpo - din * 6, zz - 7.5, 15, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=13)              # hex head (OUTSIDE)
            _seg(ipf, ipf + din * 6, zz - 7.5, 15, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=13)              # hex NUT (INSIDE face)
        bxc = wall_yd + din * 26                                                                        # 1× BC-W bolt — HORIZONTAL through the L leg + the bar web (END-ON here), like BC-C at the post
        ax.add_patch(Circle((bxc, bmid), 9, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=13))
        ax.plot([bxc - 6, bxc + 6], [bmid, bmid], color=C_OUT, lw=0.8, zorder=14)
        ax.plot([bxc, bxc], [bmid - 6, bmid + 6], color=C_OUT, lw=0.8, zorder=14)
    for bz in (500, 950, 1500, 1950):
        _wall_hanger(0, +1, bz)
        _wall_hanger(C_WID, -1, bz)
    for ydh in (520, 900, 1462, C_WID - 520):    # D-ring lashing holders (4 per tier, 8 total) — clear of the corridor cleats (matches 3D)
        for bz in (500, 1500):
            ax.add_patch(Circle(((ydh), (bz + FRAME_RHS / 2)), (15),
                                fc="none", ec=C_STEEL, lw=2.0, zorder=11))

    # ── Each bar's CORRIDOR-END connection: a BC-C cleat welded to the upright's outside face (W3) + 2 vertical
    #    bolts down through the bar into the cleat leg.  (The wall end is drawn above; details on Sheet 4.)
    for bz in (500, 950, 1500, 1950):
        bmid = bz + FRAME_RHS / 2
        # corridor ends — cleat on the upright's OUTSIDE edge: near at NEAR_COL_R (leg runs −Yd toward the wall),
        # far at FAR_COL_L (leg runs +Yd toward the wall)
        for post_face, din in ((NEAR_COL_R, -1), (FAR_COL_L, +1)):
            legx = min(post_face, post_face + din * 45)                             # L reaches ~45 along the bar (toward the wall)
            ax.add_patch(Rectangle((legx, bz - 11), 45, 11, fc=C_FRAME, ec=C_OUT, lw=0.9, zorder=8))            # horizontal leg (edge-on, under the bar)
            ax.add_patch(Rectangle((legx, bz - 2), 45, FRAME_RHS + 4, fc=C_FRAME, ec=C_OUT, lw=0.9, alpha=0.45, zorder=11))  # vertical leg (on the bar FRONT −X, welded to the upright — W3)
            _weld_tick(ax, post_face, bmid, side=('left' if din < 0 else 'right'), size=10)   # W3 weld
            bxc = post_face + din * 22                                              # 1× BC-C bolt — HORIZONTAL (along X, into the page here): drawn END-ON (circle + cross) at the bar mid-height
            ax.add_patch(Circle((bxc, bmid), 9, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=13))
            ax.plot([bxc - 6, bxc + 6], [bmid, bmid], color=C_OUT, lw=0.8, zorder=14)
            ax.plot([bxc, bxc], [bmid - 6, bmid + 6], color=C_OUT, lw=0.8, zorder=14)

    # ── Weld symbols at key joints ──────────────────────────────────────────
    # Platform to upright joints
    for uyd in [POST_NEAR_YD + FRAME_RHS / 2, POST_FAR_YD + FRAME_RHS / 2]:
        _weld_tick(ax, uyd + FRAME_RHS / 2 + 3, PLATFORM_Z + FRAME_RHS / 2,
                   side='right')
    # Base joints
    for uyd in [POST_NEAR_YD + FRAME_RHS / 2, POST_FAR_YD + FRAME_RHS / 2]:
        _weld_tick(ax, uyd + FRAME_RHS / 2 + 3, FRAME_RHS / 2,
                   side='right')

    # ── Centerlines ─────────────────────────────────────────────────────────
    cl_yd = FRAME_FOOTPRINT_W / 2
    ax.plot([(cl_yd), (cl_yd)], [(Z_LO + 50), (TOP_Z + 100)],
            color=C_CL, lw=0.6, ls=(0, (8, 4, 2, 4)), zorder=3)
    ax.text((cl_yd), (Z_LO + 40), "CL", ha="center", va="top",
            fontsize=6, color=C_CL, **FONT)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall width
    draw_dim_h(ax, (0), (FRAME_FOOTPRINT_W), (-185),
               f"{FRAME_FOOTPRINT_W}mm  FRAME WIDTH (WALL-TO-WALL)",
               offset=(9), fs=6, font=FONT, above=False)

    # Near column
    draw_dim_h(ax, (BLUE_IBC_Y), (NEAR_COL_R), (-145),
               f"{IBC_D}mm  IBC DEPTH",
               offset=(9), fs=5.5, font=FONT)

    # Corridor
    draw_dim_h(ax, (NEAR_COL_R), (FAR_COL_L), (-145),
               f"{CORRIDOR_W}mm\nCORRIDOR",
               offset=(9), fs=5.5, font=FONT)

    # Far column
    draw_dim_h(ax, (IBC_FAR_Y), (IBC_FAR_Y + IBC_D), (-145),
               f"{IBC_D}mm  IBC DEPTH",
               offset=(9), fs=5.5, font=FONT)

    # Heights (right side): direct-stack junction, 2x stack, ceiling clearance.
    dim_yd = IBC_FAR_Y + IBC_D + FRAME_RHS + 80
    draw_dim_v(ax, (dim_yd), (0), (PLATFORM_Z),
               f"{PLATFORM_Z}mm JUNCTION",
               offset=(42), fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_yd + 60), (0), (STACK_Z),
               f"{STACK_Z}mm 2x STACK",
               offset=(42), fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_yd + 60), (STACK_Z), (C_HGT),
               f"{C_HGT - STACK_Z}mm\nCLEARANCE",
               offset=(112), fs=5.5, right=False, font=FONT)

    # RHS member size
    draw_dim_h(ax, (POST_NEAR_YD), (POST_NEAR_YD + FRAME_RHS),
               (TOP_Z + 60),
               f"{FRAME_RHS}mm", offset=(32), fs=5.5, font=FONT)

    # IBC anatomy dimensions (left side of near column)
    anat_yd = BLUE_IBC_Y - FRAME_RHS - 90
    draw_dim_v(ax, (anat_yd), (0), (IBC_PALLET_H),
               f"{IBC_PALLET_H}mm PALLET",
               offset=(42), fs=5, font=FONT)
    draw_dim_v(ax, (anat_yd), (IBC_PALLET_H), (IBC_BOTTLE_TOP),
               f"{IBC_BOTTLE_TOP - IBC_PALLET_H}mm BOTTLE",
               offset=(42), fs=5, font=FONT)
    draw_dim_v(ax, (anat_yd), (IBC_H_1000 - IBC_CAGE_RAIL_W), (IBC_H_1000),
               f"{IBC_CAGE_RAIL_W}mm RAIL",
               offset=(82), fs=5, font=FONT)
    # Valve height
    draw_dim_v(ax, (anat_yd - 60), (0), (IBC_VALVE_Z),
               f"{IBC_VALVE_Z}mm VALVE CL",
               offset=(42), fs=5, font=FONT)

    # ── Member labels (restraint frame — lighter callouts) ──────────────────
    leader(ax, (NEAR_COL_R + FRAME_RHS / 2), (TOP_Z * 0.7),
           (NEAR_COL_R - 70), (TOP_Z * 0.7 + 30),
           "DEEP-BOX UPRIGHTS\n2×2×0.120in steel (front pair ×2;\nmatching back pair 450mm behind)",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (POST_NEAR_YD - FRAME_RHS * 0.3), (FOOT_PLATE_T / 2),
           (POST_NEAR_YD - 220), (140),
           f"FLOOR FOOT (FA2)\n{FOOT_PLATE}×{FOOT_PLATE_D:.0f}×{FOOT_PLATE_T} PLATE, {FOOT_BOLT_N}× M12 IN THE\nCORRIDOR-SIDE TAB TO THE FLOOR-ANCHOR\nSUB-PLATE (FA1 → cross-members) (×4, one per leg)",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    leader(ax, (NEAR_COL_R - 60), (1950 + FRAME_RHS / 2),
           (NEAR_COL_R - 70), (1800),
           "FRONT RETAINING BARS (×8, 2/tier)\n50×20×3 RHS at IBC front\n(25mm gap), Z500/950 + Z1500/1950 — slide-stop\n+ weld-on ring lash points",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (NEAR_COL_R - 40), (1500 + FRAME_RHS / 2),
           (NEAR_COL_R - 60), (1430),
           "BC-C CORRIDOR-END L-CLEAT (×8)\nL-angle welded to the upright (W3); bar drops in,\n1× M12×65 HORIZONTAL through the leg + web (BC-C)\n— see Sheet 4 Det B / Plate 4",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    leader(ax, (30), (1500 + FRAME_RHS / 2),
           (330), (1700),
           "WALL HANGER (×8, 1/bar)\nSAME L-cleat as the post end (1× M12×65 BC-W\nhorizontal); the inside + outside plates clamp\nthe wall — 2× M12×70 (WH), head out / nut in",
           color=C_OUT, fs=5.5, ha="left", va="top",
           arrow_style="-|>", font=FONT)

    # ── IBC anatomy labels ──────────────────────────────────────────────────
    leader(ax, (BLUE_IBC_Y + IBC_D * 0.8), (IBC_PALLET_H - 20),
           (BLUE_IBC_Y + IBC_D * 0.8 - 70), (IBC_PALLET_H + 60),
           f"PALLET BASE\n{IBC_PALLET_H}mm (STEEL/PLASTIC)\nFORK POCKETS",
           color=C_PALLET, fs=5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    # Pull the valve callout into the bottom-tier face just left of the valve
    # (short leader, rule 67), clear above the PALLET BASE callout below it.
    leader(ax, (BLUE_IBC_Y + IBC_D / 2), (IBC_VALVE_Z),
           (BLUE_IBC_Y + IBC_D / 2 - 80), (IBC_VALVE_Z + 75),
           f"TOTE OUTLET VALVE\n(UNUSED, CLOSED)\nZ={IBC_VALVE_Z}mm",
           color=C_CAGE, fs=5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (BLUE_IBC_Y + IBC_CAGE_INSET), (IBC_H_1000 - 50),
           (BLUE_IBC_Y + 75), (IBC_H_1000 + 100),
           f"CAGE TOP RAIL\n{IBC_CAGE_TUBE_D}mm Ø TUBE\nLASHING STRAP BEARS HERE",
           color=C_CAGE, fs=5, ha="right", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (IBC_FAR_Y + IBC_D / 2),
           (plat_top + IBC_PALLET_H / 2),
           (IBC_FAR_Y + IBC_D * 0.5),
           (plat_top + IBC_PALLET_H / 2 + 140),
           "UPPER TOTE BEARS DIRECTLY\nON THE LOWER TOTE CAGE\n(direct stack, no deck)",
           color=C_PALLET, fs=5, ha="center", va="bottom",
           arrow_style="-|>", font=FONT)

    # ── Material note ───────────────────────────────────────────────────────
    notes = [
        "MATERIAL & FABRICATION NOTES (IBC-CORRIDOR METAL FRAME):",
        f"1. All RHS members: 2×2×0.120in steel, A500 Grade B. Fillet welds per §3.5 schedule (W1 upright↔ring 5mm, W2 foot↔upright 6mm, W3 cleat 4mm, W4 lashing ring 6mm), continuous / all-around.",
        f"2. RESTRAINT, not load-bearing: the 1000L caged totes DIRECT-STACK cage-on-cage (52mm headroom — no deck between tiers)."
        f"   A DEEP 4-LEG BOX (front + back upright pairs, 450mm apart, tied by top + bottom rings) at the IBC front restrains them.",
        f"3. Floor feet (×4): {FOOT_PLATE}×{FOOT_PLATE_D:.0f}×{FOOT_PLATE_T}mm plate welded to each leg base, flush with its tote-side face; each bolts ({FOOT_BOLT_N}× M12 in the {FOOT_TAB}mm corridor-side tab, FA2) to the corridor-only floor-anchor sub-plate (FA1 → cross-members; §3.4a). Front feet shift +{IBC_FRONT_FOOT_DX:.0f}mm clear of the tray.",
        f"4. Front retaining bars (×8, 2/tote face, Z500/950 + Z1500/1950 — two per face for the loaded-transport case): stop the totes sliding out the front; each bar's wall end drops into"
         "   a Simpson-style wall joist"
        f"   hanger (×8, one identical 2-bolt hanger per bar), through-bolted (2× M12×70) to a 60×205×8mm EXTERIOR backing plate (hex heads outside) that spreads the load into the thin corrugated wall; a steel crush sleeve on each bolt fills the corrugation hollow so the preload cannot collapse it.",
        f"5. Weld-on lashing rings on the front bars (1,100 kg assembly WLL); ratchet straps over each stack tie down to them.",
        f"6. Surface finish: gray oxide primer + flat black powder coat.",
        f"7. IBC anatomy: US 48\"×40\" caged composite tote (1000L, 1168mm) — {IBC_PALLET_H}mm pallet base + HDPE bottle + galvanized wire cage."
        f"   v2 layout: Brown/Waste bottom, Blue on top.",
        f"8. Cage top rail ({IBC_CAGE_TUBE_D}mm Ø tube) is the highest point; lashing straps bear on it.",
        f"9. Tote outlet (2\" NPS male, own 1\" shutoff BV-12 to BV-15) is centered on the 1,000mm walkway (-X) face, CL Z={IBC_VALVE_Z}mm above each tote base. Inflow enters through the 6\" top cap, which sits on the bottle top below the cage rail.",
        f"10. Total frame weight: ~123 kg (incl. 4 feet + rings + 8 front bars + 8 hangers + 8 exterior plates + rear-panel brackets + 4 friction mats).",
    ]
    draw_notes(ax, notes, (2500), (TOP_Z + 600), spacing=23,
               fs=7, font=FONT, wrap=150, width=2200)

    # ── Member cut list + datum/tolerance block (Phase D, fab-grade) ──────────
    _cut_list(ax, (-220), (TOP_Z + 600))
    _datum_tol_block(ax, (-220), (TOP_Z - 340))

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, "SHEET 1 OF 6",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="FRONT ELEVATION — FRAME ASSEMBLY",
                scale_note="Axes in mm — VIEW ALONG X",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet1.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Side Elevation
#
# Looking along Yd from the near wall.  Shows frame depth along X
# (horizontal) and height Z (vertical).  One column of the corridor
# structure visible — the other column is directly behind.
#
# Visible:
#   - 3 uprights (front, mid, back) at one corridor edge
#   - 3 levels of longitudinal beams connecting them
#   - Diagonal X-braces in bottom tier bays
#   - Platform surface, anti-rotation lip, rubber mat
#   - D-ring positions
#   - Access gate
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():
    """Sheet 2 — Side elevation of IBC support frame."""

    X_LO = -300
    X_HI = FRAME_FOOTPRINT_D + 300
    Z_LO = -400
    # Extra headroom so the notes block clears the top-tier IBC ghost (tops out ~Z=2398, above the
    # frame's 2296) — the notes + title are lifted into this band instead of overlapping the diagram.
    Z_HI = PANEL_FRAME_TOP_Z + 600

    fig, ax = plt.subplots(figsize=(16, 19))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((FRAME_FOOTPRINT_D / 2), (PANEL_FRAME_TOP_Z + 560),
            "SIDE ELEVATION — LOOKING ALONG Yd FROM NEAR WALL",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Ghost IBC outlines (cage/pallet anatomy) ──────────────────────────────
    # In side elevation, IBC width = IBC_W = 1219mm along X.
    # IBC is centered in frame depth: offset = (FRAME_FOOTPRINT_D - IBC_W)/2
    ibc_x_offset = (FRAME_FOOTPRINT_D - IBC_W) / 2 + 200# ~32.5mm
    plat_top = PLATFORM_Z + FRAME_RHS + MAT_T
    # Bottom tier
    _ghost_ibc_elev(ax, ibc_x_offset, 0, IBC_W, valve="edge",
                    label="BOTTOM TIER\n(IBC-3 OR IBC-4)")
    # Top tier
    _ghost_ibc_elev(ax, ibc_x_offset, plat_top, IBC_W, valve="edge",
                    label="TOP TIER\n(IBC-1 OR IBC-2)")

    # ── Uprights (deep 4-leg box: front pair + back pair, 450mm apart) ───────
    for fx in FX_POSTS:
        _rhs_rect(ax, fx, PT, FRAME_RHS, TOP_Z - PT, alpha=0.8)   # base raised onto the sub-plate → post cut shorter by PT

    # ── Top + bottom rings tying the front and back uprights (butt-jointed) ──
    for rz in (PT, TOP_Z - FRAME_RHS):
        _rhs_rect(ax, FX_FRONT + FRAME_RHS, rz, FRAME_FOOTPRINT_D - FRAME_RHS, FRAME_RHS,
                  fc=C_FRAME, alpha=0.5, lw=1.2, zo=4)

    # ── Floor flange feet on the ONE floor-anchor sub-plate (spans front+back feet) ──
    _subplate_elev(ax, *_subplate_x())
    for fx in FX_POSTS:
        _foot_elev(ax, fx + FRAME_RHS / 2 + (IBC_FRONT_FOOT_DX if fx == FX_FRONT else 0) - FOOT_PLATE / 2, FOOT_PLATE)

    # ── Direct-stack junction line (totes bear cage-on-cage — no deck) ──────
    ax.plot([(ibc_x_offset), (ibc_x_offset + IBC_W)], [(PLATFORM_Z)] * 2,
            color=C_OUT, lw=2.0, zorder=8)

    # ── Front retaining bars (end-on at the IBC front, both tiers) ──────────
    for bz in (500, 1500):
        _rhs_rect(ax, FX_FRONT, bz, FRAME_RHS, FRAME_RHS,
                  fc=C_STEEL, alpha=0.6, lw=1.0, zo=8)

    # ── W1 ring↔upright welds: top + bottom ring × front + back upright × near+far leg = 8 ──
    #    (the near and far legs overlap in this along-Yd view, so each corner carries 2 welds)
    for rz in (FRAME_RHS / 2, TOP_Z - FRAME_RHS / 2):                 # bottom-ring mid / top-ring mid
        for fx in (FX_FRONT + FRAME_RHS, FX_BACK):                    # front upright inner face / back upright left face
            sd = 'right' if fx < FRAME_FOOTPRINT_D / 2 else 'left'
            for dz in (-15, 15):                                      # 2 ticks — near + far leg (overlap in this view)
                _weld_tick(ax, fx, rz + dz, side=sd, size=6)
    for fx in FX_POSTS:                                               # W2 foot↔upright (2 columns shown; ×4 with near+far)
        _weld_tick(ax, fx + FRAME_RHS + 3, FRAME_RHS, side='right')
    leader(ax, (FX_FRONT + FRAME_RHS), (TOP_Z - FRAME_RHS / 2),
           (FX_FRONT + FRAME_RHS + 70), (TOP_Z - 150),
           "W1 (×8) — top + bottom ring\n× 4 legs (near+far overlap here)",
           color=C_OUT, fs=5.3, ha="left", va="top", arrow_style="-|>", font=FONT)
    # ── Label the two grey verticals: the deep-box FRONT + BACK upright pairs ──
    ax.text((FX_FRONT + FRAME_RHS / 2), (TOP_Z - 90), "FRONT\nUPRIGHT\n(×2: near+far)", fontsize=5.0,
            ha="center", va="top", color=C_DIM, **FONT, zorder=9)
    ax.text((FX_BACK + FRAME_RHS / 2), (TOP_Z - 90), "BACK\nUPRIGHT\n(×2: near+far)", fontsize=5.0,
            ha="center", va="top", color=C_DIM, **FONT, zorder=9)

    # ── Right-walkway cantilever arm (rev12) — attaches to the front corridor
    # upright and projects off the front of the frame toward the walkway.  In side
    # elevation (along Yd) the 2 arms (Yd 1046/1266) overlap into one bar. ──
    EP_T = 8                                                                         # CJ end-plate / backing-plate thickness
    _rhs_rect(ax, ARM_X_TIP_L, ARM_Z0, (FX_FRONT - EP_T) - ARM_X_TIP_L, ARM_Z1 - ARM_Z0,
              fc=C_ARM, alpha=0.9, zo=7)                                              # SOLID arm — ends 8mm short of the post (the end-plate fills the gap)
    # CJ BEARING-TYPE (matches Sheet 5): an end-plate WELDED to the arm end (post FRONT face) + a REAR
    # backing plate, with 2× M12 through the post ABOVE the arm — the bolts run left→right THROUGH the
    # post (not into the page), both high so they clear the arm and the corridor bottom rail below.
    ep_z0, ep_z1 = 56, 192                                                           # bottom raised to clear the base ring + its weld (ring top Z50.8); top Z192 gives the upper bolt (Z170) 22mm edge (≥1.5·D)
    _rhs_rect(ax, FX_FRONT - EP_T, ep_z0, EP_T, ep_z1 - ep_z0, fc=C_STEEL, alpha=0.85, zo=8)         # end-plate (front, welded to arm)
    _rhs_rect(ax, FX_FRONT + FRAME_RHS, ep_z0, EP_T, ep_z1 - ep_z0, fc=C_STEEL, alpha=0.85, zo=8)    # rear backing plate
    for bz in (ARM_Z1 + 25, ARM_Z1 + 55):                                            # 2× M12 — HORIZONTAL, both ABOVE the arm
        _bolt(ax, FX_FRONT - EP_T, bz, FRAME_RHS + 2 * EP_T, d=8, nut=True)
    _weld_tick(ax, FX_FRONT - EP_T + 2, ARM_Z1 - 4, side='up', size=6)               # end-plate ↔ arm weld
    leader(ax, (FX_FRONT + FRAME_RHS / 2), (ARM_Z1 + 55),
           (FX_FRONT + FRAME_RHS + 95), (ARM_Z1 + 165),
           "CJ (bearing-type): 2× M12 run THROUGH\nthe post ABOVE the arm → end-plate (front)\n+ rear backing plate (see Sheet 5)",
           color=C_OUT, fs=5.2, ha="left", va="bottom", arrow_style="-|>", font=FONT)
    leader(ax, (ARM_X_TIP_L + 40), (ARM_Z1),
           (ARM_X_TIP_L - 10), (ARM_Z1 + 90),
           "RIGHT-WALKWAY\nCANTILEVER ARM\n2×1×0.120in steel (×2)\n(see note 9)",
           color=C_ARM, fs=5.5, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Plywood mounting tabs on the BACK upright — the rear-panel brackets that carry the corridor
    #    pump panel (note 5).  RP2: welded to the post (W7); RP1: screw into the rear panel. ──
    for tz in (z + cwp.SHIRT_CLEAT_H / 2 for z in cwp.SHIRT_CLEAT_Z):     # near edge: the shirt spacer-block heights
        ax.add_patch(Rectangle((FX_BACK + cwp.EQT, tz - 30), STEEL_ANGLE_LEG, 60, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=8))   # leg on the upright face
        ax.add_patch(Circle((FX_BACK + cwp.EQT + STEEL_ANGLE_T / 2, tz), 4, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=9))         # RP1 screw head
        _weld_tick(ax, FX_BACK + cwp.EQT + STEEL_ANGLE_LEG, tz, side='right', size=5)                                       # RP2 weld (W7)
    leader(ax, (FX_BACK + cwp.EQT), 980, (FX_BACK - 350), 880,
           "PLYWOOD MOUNTING TABS (×6)\nrear-panel brackets: RP2 welded to the post (W7)\n+ RP1 screw into the rear panel\n— see Sheet 4 Det D / Plate 5",
           color=C_OUT, fs=5.2, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall depth
    draw_dim_h(ax, (FX_FRONT), (FX_BACK + FRAME_RHS), (-160),
               f"{FRAME_FOOTPRINT_D}mm  FRAME DEPTH",
               offset=(10), fs=6, font=FONT, above=False)


    # Heights (right side)
    dim_x = FRAME_FOOTPRINT_D + 80
    draw_dim_v(ax, (dim_x), (0), (PLATFORM_Z),
               f"{PLATFORM_Z}mm", offset=(10), fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, (dim_x + 60), (PLATFORM_Z), (TOP_Z),
               f"{TOP_Z - PLATFORM_Z}mm", offset=(10), fs=5.5,
               right=True, font=FONT)
    draw_dim_v(ax, (dim_x + 120), (0), (TOP_Z),
               f"{TOP_Z}mm TOTAL", offset=(10), fs=5.5,
               right=True, font=FONT)

    # ── Member labels ───────────────────────────────────────────────────────
    # Short leader into the open upper-tier face just right of the post (rule 67).
    leader(ax, (FX_FRONT + FRAME_RHS), (TOP_Z * 0.62),
           (FX_FRONT + FRAME_RHS + 55), (TOP_Z * 0.62 + 50),
           "DEEP-BOX UPRIGHTS\n2×2×0.120in steel, floor to top\n(front + back pair, ×2 across Yd = 4 legs)",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    leader(ax, (FX_FRONT + FRAME_RHS), (1760),
           (FX_FRONT + FRAME_RHS + 70), (1760 + 120),
           "FRONT RETAINING BARS\n(end-on) — Z500/950 + Z1500/1950,\nslide-stop + lashing",
           color=C_OUT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)

    # ── Notes ───────────────────────────────────────────────────────────────
    notes = [
        "SIDE ELEVATION NOTES (RESTRAINT-ONLY FRAME):",
         "1. DEEP 4-LEG BOX at the IBC front: a FRONT upright pair at the corridor",
        f"   mouth + a BACK pair {FRAME_FOOTPRINT_D}mm behind, tied by top + bottom",
         "   rings. It carries the Corridor pump panel + drain-riser spine on the",
         "   back uprights; the direct-stacked totes need only restraint.",
        f"2. Totes DIRECT-STACK cage-on-cage at Z={PLATFORM_Z}mm (no deck, 52mm",
         "   headroom). Restraint = box + front retaining bars + lashing.",
         f"3. Each upright base (×4): {FOOT_PLATE}×{FOOT_PLATE_D:.0f}×{FOOT_PLATE_T}mm foot plate, {FOOT_BOLT_N}× M12 (corridor-side tab) to the ONE",
         "   corridor-only floor-anchor sub-plate (self-taps to the cross-members, §3.4a); front feet clear the tray.",
         "4. Front retaining bars (Z500/950 + Z1500/1950) stop the totes sliding out the",
         "   front; wall ends drop into Simpson-style joist hangers.",
        f"5. RIGHT-WALKWAY CANTILEVER ARMS (rev12): 2× 2×1×0.120in steel clamp to the",
         "   FRONT box uprights and project off the front to carry the walkway.",
    ]
    draw_notes(ax, notes, (X_LO + 20), (Z_HI - 100), spacing=(20),
               fs=6.5, font=FONT, width=(1150))

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, "SHEET 2 OF 6",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="SIDE ELEVATION — DEEP 4-LEG BOX (RESTRAINT)",
                scale_note="Axes in mm — VIEW ALONG Yd",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet2.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Plan View (at platform level)
#
# Looking down.  X horizontal (depth), Yd vertical (width).
# Shows beam layout, corridor opening, wall brackets, anti-rotation lip,
# rubber mat positions, and IBC footprints as ghost outlines.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet3():
    """Sheet 3 — Plan view of IBC support frame at platform level."""

    X_LO = -300
    X_HI = IBC_W + 320                 # totes extend back past the 450mm box, at the corridor mouth
    YD_LO = -750
    YD_HI = FRAME_FOOTPRINT_W + 300

    fig, ax = plt.subplots(figsize=(16, 24))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((YD_LO), (YD_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((IBC_W / 2), (FRAME_FOOTPRINT_W + 200),
            "PLAN VIEW — LOOKING DOWN (DEEP 4-LEG BOX + RETAINING BARS)",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Deep 4-leg box (plan): 4 uprights (front + back × near/far Yd) tied by
    #    top/bottom rings (shown as the box perimeter) + front retaining bars. ──
    near_mat_yd = BLUE_IBC_Y
    far_mat_yd = IBC_FAR_Y
    # ring perimeter (top + bottom rings project together): X-rails front↔back + Yd-rails near↔far
    for post_yd in (POST_NEAR_YD, POST_FAR_YD):
        _rhs_rect(ax, FX_FRONT + FRAME_RHS, post_yd, FRAME_FOOTPRINT_D - FRAME_RHS, FRAME_RHS,
                  fc=C_FRAME, alpha=0.4, lw=1.0, zo=4)
    for fx in FX_POSTS:
        _rhs_rect(ax, fx, POST_NEAR_YD + FRAME_RHS, FRAME_RHS, POST_FAR_YD - (POST_NEAR_YD + FRAME_RHS),
                  fc=C_FRAME, alpha=0.4, lw=1.0, zo=4)
    # 4 uprights at the box corners
    for fx in FX_POSTS:
        for post_yd in (POST_NEAR_YD, POST_FAR_YD):
            _rhs_rect(ax, fx, post_yd, FRAME_RHS, FRAME_RHS,
                      fc=C_FRAME, alpha=0.85, lw=1.4)
    # Front retaining bars run in Yd at the IBC front (wall -> upright per column).
    for y0, y1 in ((0, POST_NEAR_YD + FRAME_RHS), (POST_FAR_YD, FRAME_FOOTPRINT_W)):
        _rhs_rect(ax, FX_FRONT, y0, FRAME_RHS, y1 - y0,
                  fc=C_STEEL, alpha=0.55, lw=1.0)

    # ── IBC footprint ghost outlines (with cage/pallet anatomy) ──────────────
    ibc_x = FX_FRONT + 20              # tote front ~20mm behind the box front (corridor mouth); totes extend back
    _ghost_ibc_plan(ax, ibc_x, near_mat_yd, IBC_W, IBC_D,
                    label="IBC PALLET\nFOOTPRINT")
    _ghost_ibc_plan(ax, ibc_x, far_mat_yd, IBC_W, IBC_D,
                    label="IBC PALLET\nFOOTPRINT")

    # ── Corridor opening ────────────────────────────────────────────────────
    corr_x1 = FX_FRONT + FRAME_RHS
    corr_x2 = FRAME_FOOTPRINT_D - FRAME_RHS
    corr_y1 = POST_NEAR_YD + FRAME_RHS
    corr_y2 = POST_FAR_YD
    ax.add_patch(Rectangle(((corr_x1), (corr_y1)),
                            (corr_x2 - corr_x1), (corr_y2 - corr_y1),
                            fc=C_CL, ec="none", alpha=0.06, zorder=3))
    ax.text((FRAME_FOOTPRINT_D / 2), ((corr_y1 + corr_y2) / 2),
            f"CORRIDOR OPENING\n{CORRIDOR_W - 2 * FRAME_RHS}mm CLEAR",
            ha="center", va="center", fontsize=6, color=C_CL,
            fontweight="bold", **FONT, zorder=10)

    # ── Right-walkway cantilever arms (rev12) — off the corridor uprights ──────
    # Each arm cantilevers off a corridor upright (Yd 1046/1266) toward -X (off the
    # front of the frame) to carry the right walkway's left long beam.
    for post_yd in [POST_NEAR_YD, POST_FAR_YD]:
        _rhs_rect(ax, ARM_X_TIP_L, post_yd, (FX_FRONT + FRAME_RHS) - ARM_X_TIP_L, ARM_W,
                  fc=C_ARM, alpha=0.9, zo=7)
    # Rewrapped to narrow lines (rule 66) + short leader (rule 67) so the block
    # stays in the left margin instead of spilling over the frame footprint.
    leader(ax, (ARM_X_TIP_L + 60), (POST_NEAR_YD + ARM_W / 2),
           (ARM_X_TIP_L - 10), (POST_NEAR_YD - 110),
           "RIGHT-WALKWAY\nCANTILEVER ARMS (×2)\n2×1×0.120in steel\n(off-frame, toward −X)",
           color=C_ARM, fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT)

    # ── Floor flange feet (projected, under the 4 box legs: front + back) ────
    # The FRONT feet are shifted OUTBOARD (+X, toward the corridor) by IBC_FRONT_FOOT_DX so the
    # foot plate + its bolts clear the processing-tray basin.
    # The ONE floor-anchor sub-plate footprint (spans all 4 feet), drawn under them.
    _px0, _px1 = _subplate_x()
    _py0, _py1 = POST_NEAR_YD, POST_FAR_YD + FRAME_RHS
    ax.add_patch(Rectangle((_px0, _py0), _px1 - _px0, _py1 - _py0, fc=C_STEEL, ec=C_OUT,
                           lw=1.2, ls=(0, (5, 3)), alpha=0.22, zorder=3))
    leader(ax, _px0, (_py0 + _py1) / 2, _px0 - 120, (_py0 + _py1) / 2 + 140,
           "FLOOR-ANCHOR SUB-PLATE\n(ONE plate, all 4 feet, corridor only;\nself-taps to the cross-members, FA1)",
           color=C_DIM, fs=5, ha="right", va="bottom", arrow_style="-|>", font=FONT)
    for fx in FX_POSTS:
        foot_dx = IBC_FRONT_FOOT_DX if fx == FX_FRONT else 0
        for post_yd in [POST_NEAR_YD, POST_FAR_YD]:
            _foot_plan(ax, fx + FRAME_RHS / 2 + foot_dx, post_yd)
    leader(ax, (FX_FRONT + FRAME_RHS / 2 + IBC_FRONT_FOOT_DX), (_foot_yd(POST_FAR_YD)[0]),
           (FX_FRONT - 40), (POST_FAR_YD + 150),
           f"FRONT FEET OFFSET +{IBC_FRONT_FOOT_DX:.0f}mm OUTBOARD\n(clear the processing tray)",
           color=C_OUT, fs=5, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Dimensions ──────────────────────────────────────────────────────────
    # Overall depth
    draw_dim_h(ax, (FX_FRONT), (FRAME_FOOTPRINT_D), (-120),
               f"{FRAME_FOOTPRINT_D}mm  FRAME DEPTH",
               offset=(8), fs=6, font=FONT)

    # Overall width
    dim_x = IBC_W + 60                 # right of the tote footprints (box is only 450 deep)
    draw_dim_v(ax, (dim_x + 50), (0), (FRAME_FOOTPRINT_W),
               f"{FRAME_FOOTPRINT_W}mm FRAME WIDTH",
               offset=(8), fs=6, right=True, font=FONT)

    # Near column depth
    draw_dim_v(ax, (dim_x + 80), (BLUE_IBC_Y), (NEAR_COL_R),
               f"{IBC_D}mm", offset=(8), fs=5.5, right=True, font=FONT)

    # Corridor
    draw_dim_v(ax, (dim_x + 80), (NEAR_COL_R), (FAR_COL_L),
               f"{CORRIDOR_W}mm", offset=(8), fs=5.5, right=True, font=FONT)

    # Far column depth
    draw_dim_v(ax, (dim_x + 80), (IBC_FAR_Y), (IBC_FAR_Y + IBC_D),
               f"{IBC_D}mm", offset=(8), fs=5.5, right=True, font=FONT)

    # RHS member size
    draw_dim_h(ax, (FX_FRONT), (FX_FRONT + FRAME_RHS),
               (FRAME_FOOTPRINT_W + 80),
               f"{FRAME_RHS}mm", offset=(8), fs=5.5, font=FONT)

    # ── Detail inset: Corner Joint ──────────────────────────────────────────
    det_x = (X_LO + 20)
    det_y = (YD_LO + 240)
    det_w = (350)
    det_h = (280)
    ax.add_patch(Rectangle((det_x, det_y), det_w, det_h,
                            fc="white", ec=C_OUT, lw=1.5, zorder=12))
    ax.text(det_x + det_w / 2, det_y + det_h - (10),
            "DETAIL A: TYPICAL CORNER JOINT (≈5:1)",
            ha="center", va="top", fontsize=6, color=C_OUT,
            fontweight="bold", **FONT, zorder=13)

    # Draw enlarged corner joint
    dsx = 10 / 7  # detail magnification (was 4.0 / S where S=2.8)
    dcx = det_x + det_w * 0.4  # detail center X
    dcy = det_y + det_h * 0.45

    # Upright (vertical member, going up out of page — shown as cross-section)
    ax.add_patch(Rectangle((dcx - (FRAME_RHS / 2 * dsx),
                             dcy - (FRAME_RHS / 2 * dsx)),
                            (FRAME_RHS * dsx),
                            (FRAME_RHS * dsx),
                            fc=C_STEEL, ec=C_OUT, lw=1.8, zorder=13,
                            hatch="///", alpha=0.6))
    # Inner void
    ax.add_patch(Rectangle((dcx - ((FRAME_RHS / 2 - FRAME_T) * dsx),
                             dcy - ((FRAME_RHS / 2 - FRAME_T) * dsx)),
                            ((FRAME_RHS - 2 * FRAME_T) * dsx),
                            ((FRAME_RHS - 2 * FRAME_T) * dsx),
                            fc=BG, ec=C_OUT, lw=0.8, zorder=14))

    # Beam stub (horizontal, going right)
    beam_l = FRAME_RHS * 2 * dsx
    beam_h = FRAME_RHS * dsx
    beam_x = dcx + (FRAME_RHS / 2 * dsx)
    beam_y = dcy - (FRAME_RHS / 2 * dsx)
    ax.add_patch(Rectangle((beam_x, beam_y), (beam_l), (beam_h),
                            fc=C_STEEL, ec=C_OUT, lw=1.8, zorder=13,
                            hatch="\\\\\\", alpha=0.5))

    # Weld symbol
    wx = beam_x
    wy = dcy
    ax.plot([wx, wx + (12)], [wy, wy + (12)],
            color=C_WELD, lw=2.5, zorder=15)
    ax.plot([wx, wx + (12)], [wy, wy - (12)],
            color=C_WELD, lw=2.5, zorder=15)
    # Lift the weld note off the hatched beam into the open space above it
    # (rule 62); the red chevron already marks the weld location.
    ax.text(beam_x + (beam_l * 0.45), dcy + (beam_h / 2 + 16),
            "FILLET WELD\n5mm LEG\nCONTINUOUS",
            ha="center", va="bottom", fontsize=4.5, color=C_WELD,
            **FONT, zorder=15)

    # Labels
    ax.text(dcx, dcy + (FRAME_RHS / 2 * dsx) + (8),
            "UPRIGHT\n(CUT SECTION)", ha="center", va="bottom",
            fontsize=4.5, color=C_DIM, **FONT, zorder=15)
    ax.text(beam_x + (beam_l / 2), beam_y - (8),
            "BEAM", ha="center", va="top",
            fontsize=4.5, color=C_DIM, **FONT, zorder=15)

    # ── Detail inset: D-ring Mounting ───────────────────────────────────────
    det2_x = det_x + det_w + (40)
    det2_y = det_y
    det2_w = (350)
    det2_h = (280)
    ax.add_patch(Rectangle((det2_x, det2_y), det2_w, det2_h,
                            fc="white", ec=C_OUT, lw=1.5, zorder=12))
    ax.text(det2_x + det2_w / 2, det2_y + det2_h - (10),
            "DETAIL B: D-RING LASHING POINT (≈4:1)",
            ha="center", va="top", fontsize=6, color=C_OUT,
            fontweight="bold", **FONT, zorder=13)

    # Mounting plate
    d_dsx = 1.25  # detail magnification (was 3.5 / S where S=2.8)
    d_cx = det2_x + det2_w * 0.5
    d_cy = det2_y + det2_h * 0.40
    plate_w_d = (DRING_SIZE + 30) * d_dsx
    plate_h_d = (DRING_SIZE + 30) * d_dsx
    ax.add_patch(Rectangle((d_cx - (plate_w_d / 2), d_cy - (plate_h_d / 2)),
                            (plate_w_d), (plate_h_d),
                            fc=C_STEEL, ec=C_OUT, lw=1.8, zorder=13,
                            alpha=0.5))

    # D-ring
    d_r = DRING_SIZE / 2 * d_dsx
    theta = np.linspace(0, np.pi, 40)
    d_ring_x = [d_cx + (d_r * np.cos(t)) for t in theta]
    d_ring_y = [d_cy + (d_r * np.sin(t)) for t in theta]
    ax.plot(d_ring_x, d_ring_y, color=C_OUT, lw=3.0, zorder=14)
    ax.plot([d_cx - (d_r), d_cx + (d_r)], [d_cy, d_cy],
            color=C_OUT, lw=3.0, zorder=14)

    # Pin hole
    ax.add_patch(Circle((d_cx, d_cy), (3 * d_dsx),
                         fc=C_OUT, ec=C_OUT, lw=1.0, zorder=15))

    # Labels
    ax.text(d_cx, d_cy + (d_r) + (30),
            f"D-RING 25mm WLL {DRING_WLL} kg",
            ha="center", va="bottom", fontsize=4.5, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)
    ax.text(d_cx, d_cy - (plate_h_d / 2) - (8),
            "6mm MOUNTING PLATE\nFILLET WELDED TO UPRIGHT",
            ha="center", va="top", fontsize=4.5, color=C_DIM,
            **FONT, zorder=15)

    # ── Notes ───────────────────────────────────────────────────────────────
    notes = [
        "PLAN VIEW NOTES (RESTRAINT-ONLY FRAME):",
        "1. DEEP 4-LEG BOX: 4 uprights (front + back pair, 450mm apart) at Yd 1046/1266 on",
        f"{FOOT_PLATE}×{FOOT_PLATE_D:.0f}×{FOOT_PLATE_T} floor feet ({FOOT_BOLT_N}× M12 each, corridor side), tied by",
        "top + bottom rings. It carries the",
        "Corridor pump panel + drain-riser spine on the back uprights; totes need only restraint.",
        "2. Front retaining bars run in Yd at the IBC front (wall -> upright per column) — they",
        "stop the totes sliding out the front; wall ends drop into Simpson-style joist hangers.",
        "3. 270mm plumbing corridor (Yd 1046-1316) stays clear between the IBC columns.",
        f"4. IBC ghost outline shows pallet footprint (brown), bottle inset (blue), cage corner",
        f"tubes ({IBC_CAGE_TUBE_D}mm Ø, gray circles). v2 layout: Brown/Waste bottom, Blue top.",
        "5. RIGHT-WALKWAY CANTILEVER ARMS (rev12): 2× 2×1×0.120in steel clamp to the FRONT box",
        "uprights (Yd 1046/1266), projecting off the front (−X) to carry the right walkway.",
    ]
    draw_notes(ax, notes, (X_HI * 0.32), (YD_LO + 510), spacing=(20),
               fs=7, font=FONT, width=(950))

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, "SHEET 3 OF 6",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="PLAN VIEW — DEEP 4-LEG BOX + RETAINING BARS",
                scale_note="Axes in mm — VIEW LOOKING DOWN",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet3.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet3.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Fabrication Details (Phase D insets: the connections a shop builds from)
# ═══════════════════════════════════════════════════════════════════════════════
def _dcell(ax, x0, y0, w, h, title):
    """A titled detail cell."""
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=C_OUT, lw=1.2, zorder=3))
    ax.text(x0 + 10, y0 + h - 16, title, fontsize=6.6, fontweight="bold", **FONT, zorder=6)


def sheet4():
    """Sheet 4 — fabrication detail insets (corrected cross-sections)."""
    fig, ax = plt.subplots(figsize=(16.5, 10.5))
    ax.set_xlim(-20, 1360); ax.set_ylim(-360, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(670, 875, "FABRICATION DETAILS", fontsize=13, fontweight="bold", ha="center", **FONT)

    # ── DETAIL A — WALL JOIST HANGER (Z–Yd section: hanger BOLTED to wall; bar BOLTED to the pocket) ──
    ax0, ay0 = 20, 470
    _dcell(ax, ax0, ay0, 420, 380, "DETAIL A — WALL JOIST HANGER (section, ×8)")
    wy = ax0 + 210; zc = ay0 + 190
    hatch_rect(ax, wy - 6, ay0 + 45, 12, 290, color="#B8B8B8", hatch="///")            # wall in section
    ax.add_patch(Rectangle((wy - 22, zc - 100), 8, 200, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1.1, zorder=6))   # 60x205x8 exterior backing plate
    ax.add_patch(Rectangle((wy + 10, zc - 100), 4, 200, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1.1, zorder=6))    # pocket back-plate (inside)
    ax.add_patch(Rectangle((wy + 14, zc - 28), 150, 6, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))        # seat (welded to the pocket back-plate)
    _weld_tick(ax, wy + 14, zc - 25, side='left', size=6)                                            # seat↔pocket back-plate weld (W5) = the PLATE weldment
    _rhs_rect(ax, wy + 16, zc - 22, 150, 44, fc=C_FRAME, alpha=0.5, zo=7)                           # bar rests on the seat, extends RIGHT
    _break(ax, wy + 166, zc - 22, zc + 22)                                                          # bar continues (jagged)
    ax.text(wy + 116, zc + 34, "BAR → into container", fontsize=6, ha="center", **FONT, zorder=8)
    # BC-W RETENTION bolt: ONE VERTICAL down through the bar into the seat, CENTERED (reverted from 2 —
    # redundancy not strength; the pocket + the fixed 2-bolt corridor cleat already stop the bar rotating)
    _hh7, _hl7 = 9 * 1.7, 9 * 0.7
    jbx = wy + 70
    ax.add_patch(Rectangle((jbx - _hh7/2, zc + 22), _hh7, _hl7, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=10))          # head ON TOP of the bar
    ax.add_patch(Rectangle((jbx - 9/2, zc - 34), 9, 56, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=10))                 # shank down through bar + seat
    ax.add_patch(Rectangle((jbx - _hh7/2, zc - 34 - _hl7), _hh7, _hl7, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=10))   # nut UNDER the seat
    for dz in (75, -75):
        ax.add_patch(Rectangle((wy - 14, zc + dz - 9), 8, 18, fc="#D0D0D8", ec=C_OUT, lw=0.8, zorder=7))   # crush sleeve across the corrugation hollow
        _bolt(ax, wy - 22, zc + dz, 36, d=11, nut=True)                                             # 2 wall through-bolts: fix HANGER to wall — NOT the bar
    leader(ax, wy - 10, zc - 82, wy + 40, zc - 108,
           f"CRUSH SLEEVE ×2\nØ{WALL_SLEEVE_OD}/Ø{WALL_SLEEVE_ID}, cut to\nmeasured depth", fs=6, font=FONT, ha="left")
    draw_dim_v(ax, wy - 58, zc - 75, zc + 75, "150mm")
    leader(ax, wy - 22, zc + 75, wy - 100, zc + 112, "2× M12×70 (WH)\nHANGER→wall", fs=6, font=FONT, ha="left")
    leader(ax, jbx, zc + 28, wy + 60, zc + 85, "M12 (BC-W)\nbar→seat, centered", fs=6, font=FONT, ha="left")
    leader(ax, wy + 14, zc - 25, wy - 100, zc - 40, "seat↔plate\nweld (W5)", fs=6, font=FONT, ha="left")
    leader(ax, wy - 22, zc - 100, wy - 40, zc - 128, "60×205×8 A36\n(hex heads out)", fs=6, font=FONT, ha="right")
    ax.text(wy - 42, ay0 + 32, "OUTSIDE", fontsize=6, ha="center", **FONT)
    ax.text(wy + 58, ay0 + 32, "INSIDE", fontsize=6, ha="center", **FONT)

    # ── DETAIL B — BAR→UPRIGHT L-CLEAT (END SECTION: bar drops into the L, ONE horizontal bolt) ──
    bx0, by0 = 470, 470
    _dcell(ax, bx0, by0, 420, 380, "DETAIL B — BAR→UPRIGHT L-CLEAT (BC-C/W3, ×8)")
    # end-section (looking along the bar): X horizontal (front −X on the LEFT), Z vertical; upright is BEHIND
    ex, ez = bx0 + 120, by0 + 70                                                                    # L corner
    lt2, barW2, barH2 = 16, 40, 100                                                                 # drawn (exaggerated): leg thickness / bar depth (20) / bar height (50)
    ax.add_patch(Rectangle((ex - 30, ez - 20), 230, 290, fc=C_FRAME, ec=C_DIM, alpha=0.22, ls=(0, (4, 3)), lw=1.0, zorder=4))  # upright BEHIND (ghost)
    ax.text(ex + 165, ez + 250, "upright\n(behind)", fontsize=5.5, ha="center", color=C_DIM, **FONT, zorder=8)
    ax.add_patch(Rectangle((ex, ez), lt2, barH2 + 40, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))      # vertical leg (bar FRONT, welded to the upright)
    ax.add_patch(Rectangle((ex, ez), lt2 + barW2, lt2, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))     # horizontal leg (bar sits on it)
    ax.add_patch(Rectangle((ex + lt2, ez + lt2), barW2, barH2, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.2, zorder=5))  # bar (50×20) dropped into the corner
    ax.text(ex + lt2 + barW2 / 2, ez + lt2 + barH2 / 2, "BAR\n50×20", fontsize=6, ha="center", va="center", zorder=8, **FONT)
    _weld_tick(ax, ex, ez + barH2, side='left', size=8)                                             # W3 (vertical leg ↔ upright)
    bzc = ez + lt2 + barH2 / 2                                                                      # bolt at the bar mid-height
    _bolt(ax, ex - 6, bzc, lt2 + barW2 + 14, d=13, nut=True)                                        # 1× M12 HORIZONTAL through the leg + the bar's 50 web
    draw_dim_v(ax, ex - 24, ez + lt2, ez + lt2 + barH2, "50mm")                                       # bar web the bolt passes through (→ ~18mm edge)
    leader(ax, ex, ez + barH2 + 35, ex + 25, ez + barH2 + 76, "L FILLET WELDED\nto upright (W3 4mm)", fs=6, font=FONT, ha="right")
    leader(ax, ex + lt2 + barW2 + 8, bzc, ex + lt2 + barW2 + 40, bzc - 44, "1× M12×65 (BC-C)\nHORIZONTAL through\nthe leg + the 50 web", fs=6, font=FONT, ha="left")

    # ── DETAIL C — FRONT-BAR LASH RINGS (2 rings on weld plates + distances + break) ──
    lx0, ly0 = 940, 470
    _dcell(ax, lx0, ly0, 400, 380, "DETAIL C — WELD-ON LASH RINGS  (2/tier, W4)")
    bz = ly0 + 110
    _rhs_rect(ax, lx0 + 30, bz, 310, 60, fc=C_FRAME, alpha=0.5, zo=5)                                # front bar (elevation)
    ax.text(lx0 + 95, bz + 30, "FRONT BAR 50×20", fontsize=6, va="center", **FONT, zorder=8)
    _break(ax, lx0 + 336, bz - 6, bz + 66)                                                          # bar continues (jagged)
    for rx in (lx0 + 120, lx0 + 250):
        ax.add_patch(Rectangle((rx - 22, bz + 58), 44, 12, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))   # integral weld base plate
        ax.add_patch(Rectangle((rx - 7, bz + 66), 14, 10, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=7))     # ring→base neck (ONE piece)
        ax.add_patch(Circle((rx, bz + 92), 24, fc="none", ec=C_OUT, lw=2.4, zorder=8))               # ring — integral with its base
        _weld_tick(ax, rx - 20, bz + 60, side='down', size=6); _weld_tick(ax, rx + 20, bz + 60, side='down', size=6)  # base↔bar (W4)
    draw_dim_h(ax, lx0 + 120, lx0 + 250, bz + 150, "ring pitch 420")
    draw_dim_h(ax, lx0 + 250, lx0 + 336, bz - 32, "→ bar end")
    leader(ax, lx0 + 120, bz + 58, lx0 + 40, bz - 48, "weld-on ring: ring + base\nare ONE piece; base FILLET\n6mm to the bar (W4)", fs=6, font=FONT, ha="left")

    # ── DETAIL D — REAR-PANEL BRACKET, PLAN SECTION at a bracket height: ONE piece of angle, its leg on the back
    #    upright's inboard face toward the sealed end (welded W7), its upstand behind the rear panel.  RP1 screws the
    #    upstand to the rear panel from the sealed-end side; RP3, from the corridor, runs shirt → 2-ply spacer block →
    #    rear panel.  Drawn from the corridor-panel constants. ──
    dx0, dy0 = 20, 60
    _dcell(ax, dx0, dy0, 420, 380, "DETAIL D — REAR-PANEL BRACKET, PLAN (RP1–3, ×6)")
    k, X0, Y0 = 2.0, cwp.SHIRT_X - 8, cwp.YD_NEAR + cwp.S
    ox, oy = dx0 + 20, dy0 + 150

    def P(X, Yd):
        return ox + (X - X0) * k, oy + (Yd - Y0) * k

    def box(X0_, X1_, Y0_, Y1_, **kw):
        (u0, v0), (u1, v1) = P(X0_, Y0_), P(X1_, Y1_)
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, **kw))

    def screw(X_head, X_tip, Yd, head_dir):                     # wood screw in section: shank + head outside X_head
        (hu_, hv_), (tu_, _) = P(X_head, Yd), P(X_tip, Yd)
        ax.add_patch(Rectangle((min(hu_, tu_), hv_ - 2.5), abs(hu_ - tu_), 5, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=9))
        ax.add_patch(Rectangle((hu_ if head_dir > 0 else hu_ - 5, hv_ - 6), 5, 12, fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=9))
        return hu_ + head_dir * 5, hv_
    sx0, sx1 = cwp.SHIRT_X, cwp.SHIRT_X + cwp.EQT
    rx0, rx1 = cwp.BACK_X, cwp.BACK_X + cwp.EQT
    bt, bl = STEEL_ANGLE_T, STEEL_ANGLE_LEG
    box(rx0, rx0 + cwp.S, Y0 - 32, Y0, fc=C_FRAME, ec=C_OUT, lw=1.2, alpha=0.5, zorder=5)            # back upright (part)
    box(sx0, sx1, Y0, Y0 + 70, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5)                     # shirt
    for j in range(cwp.SHIRT_CLEAT_PLIES):                                                         # 2-ply spacer block
        box(sx1 + j * cwp.EQT, sx1 + (j + 1) * cwp.EQT, Y0, Y0 + cwp.SHIRT_CLEAT_W, fc="#E2C79A", ec=C_OUT, lw=1, hatch="//", zorder=5)
    box(rx0, rx1, Y0, Y0 + 70, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5)                     # rear panel
    ax.add_patch(Polygon([P(rx1, Y0), P(rx1 + bl, Y0), P(rx1 + bl, Y0 + bt), P(rx1 + bt, Y0 + bt),
                          P(rx1 + bt, Y0 + bl), P(rx1, Y0 + bl)], closed=True, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=7))   # ONE angle
    for X in (rx1, rx1 + bl):
        _weld_tick(ax, *P(X, Y0), side="down", size=5)                                              # W7 fillet, both leg edges
    rp1 = screw(rx1 + bt, rx1 + bt - 19, Y0 + bl / 2, +1)                                           # #10 × 3/4in → rear panel
    rp3 = screw(sx0, sx0 + 63.5, Y0 + cwp.SHIRT_CLEAT_W - 8, -1)                                    # #10 × 2-1/2in → rear panel
    for X, Y, t in ((sx0 + cwp.EQT / 2, Y0 + 58, "SHIRT"), (rx0 + cwp.EQT / 2, Y0 + 58, "REAR\nPANEL")):
        ax.text(*P(X, Y), t, fontsize=5.2, ha="center", va="center", **FONT, zorder=9)
    ax.text(*P(rx0 + cwp.S / 2, Y0 - 20), "BACK UPRIGHT", fontsize=5.2, ha="center", va="center", **FONT, zorder=9)
    draw_dim_h(ax, *P(sx1, 0)[:1], P(rx0, 0)[0], P(0, Y0 - 8)[1], f"{rx0 - sx1:g}mm (2 PLY)", fs=5, font=FONT, above=False)
    leader(ax, *P(rx1 + bl - 4, Y0 + bt / 2), rp1[0] + 25, dy0 + 40,
           "ONE 1×1×3/16 ANGLE:\nleg on the upright\nface toward the sealed\nend, fillet both\nedges (RP2/W7)", fs=5.4, font=FONT, ha="left")
    leader(ax, *rp1, rp1[0] + 25, rp1[1] + 60,
           f"RP1: #10 × 3/4in\nwood screw from the\nsealed-end side:\nupstand (Ø{TAB_HOLE_D:g}) →\nrear panel", fs=5.4, font=FONT, ha="left")
    leader(ax, *rp3, dx0 + 14, dy0 + 20,
           "RP3: #10 × 2-1/2in wood\nscrew from the corridor:\nshirt → block → rear panel", fs=5.4, font=FONT, ha="left")
    ax.text(dx0 + 210, dy0 + 345, "corridor ← −X  ·  +X → sealed end", fontsize=5.2, ha="center", color=C_DIM, **FONT, zorder=6)

    # ── DETAIL E — SIDE-PANEL PIPE-RUN SUPPORT L-BRACKET (carries the pipe runs, NOT pumps) ──
    ex0, ey0 = 470, 60
    _dcell(ax, ex0, ey0, 420, 380, "DETAIL E — SIDE-PANEL PIPE-RUN L-BRACKET (SP1/SP2, ×12)")
    ax.text(ex0 + 210, ey0 + 338, "side-wall boards carry PIPE runs, NOT pumps",
            fontsize=5.6, ha="center", **FONT, zorder=6)
    qx, qy = ex0 + 60, ey0 + 110
    _rhs_rect(ax, qx, qy, 55, 190, fc=C_FRAME, alpha=0.5, zo=5)                                      # side post
    ax.text(qx + 27, qy + 95, "SIDE\nPOST", fontsize=6, ha="center", va="center", **FONT, zorder=8)
    ax.add_patch(Rectangle((qx + 55, qy + 60), 12, 90, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))         # L weld leg
    ax.add_patch(Rectangle((qx + 55, qy + 60), 120, 12, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1, zorder=6))         # L landing leg
    for sz in (qy + 82, qy + 128):                                                                   # 2× TEK self-drillers (replaces the W7 weld)
        ax.plot([qx + 67, qx + 48], [sz, sz], color=C_BOLT, lw=1.5, zorder=8)                         # TEK shaft: through the weld leg → into the post wall
        ax.add_patch(Rectangle((qx + 63, sz - 4), 5, 8, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=9))       # TEK hex-washer head
    ax.add_patch(Rectangle((qx + 70, qy + 72), 120, 20, fc=C_PALLET, ec=C_OUT, lw=1, alpha=0.6, zorder=5))  # side-panel ply board (on the landing leg)
    # captive tee-nut RECTANGLE on the board TOP + a CSK screw driven UP from below the landing leg
    ax.add_patch(Rectangle((qx + 120, qy + 88), 18, 8, fc=C_BOLT, ec=C_OUT, lw=0.9, zorder=8))        # tee-nut rectangle (board back/top)
    ax.add_patch(Rectangle((qx + 125, qy + 60), 8, 32, fc=C_SHANK, ec=C_OUT, lw=0.7, zorder=8))       # screw shank up through the leg+board
    ax.fill([qx + 123, qx + 135, qx + 132, qx + 126], [qy + 60, qy + 60, qy + 66, qy + 66], color=C_BOLT, zorder=9)  # CSK head under the leg
    leader(ax, qx + 61, qy + 105, qx + 8, qy + 40, "1×1×⅛ L → post:\n2× #14 TEK (SP2)", fs=6, font=FONT, ha="left")
    leader(ax, qx + 138, qy + 90, qx + 176, qy + 44, "board → tee-nut\n+ CSK (SP1)", fs=6, font=FONT, ha="left")

    # (DETAIL F removed — the walkway arm → upright CJ connection is fully drawn on Sheet 5: the VIEW A
    #  side elevation of the joint + the END-PLATE detail + the PLAN VIEW now showing the through-bolts.
    #  Keeping it here duplicated Sheet 5's plan view — 2026-08-17.)

    # ── Full-width NOTES band ──
    _dcell(ax, 20, -300, 1340, 268, "NOTES")
    draw_notes(ax, [
        "• All welds E70xx per §3.5 (W1–W7); grind zinc at weld zones. A36 plate; A500 Gr.B RHS. Deburr holes. Datums A/B/C + tolerances: sheet 1 + §3.6.",
        "• Hanger (A): 2 through-bolts fix the HANGER to the wall (not the bar), 50mm wrench clearance. BAR bolts DOWN to the seat — 1× vertical M12 (BC-W); W5 = seat↔plate weld.",
        "• Cleat (B): the bar bolts DOWN to the welded corridor cleat — 2× M12×65 (BC-C); the wall end drops into the hanger (A).",
        "• Brackets: D rear-panel L welded to the back upright (RP2/W7); RP1 screws the upstand to the rear panel, RP3 (corridor side) shirt → 2-ply block → rear panel. E side pipe-board L TEK-screwed (SP2, 2× #14 — no weld) → tee-nut + CSK (SP1).",
        "• Walkway arm: bolted end-plate, BEARING-TYPE (2× M12 both above the arm), no frame weld → fully detailed on Sheet 5. Straps → stacking Sheet 2 (ops).",
        "• Where used: A/B 8 retaining-bar ends · C lash rings · D 6 rear-panel brackets · E 12 side-panel pipe-run brackets · walkway-arm CJ (4× M12) → Sheet 5.",
    ], 44, -52, spacing=40, fs=6.4, font=FONT, width=1300)

    title_block(ax, "SHEET 4 OF 6",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="FABRICATION DETAILS — HANGER / CLEAT / RINGS / BRACKETS",
                scale_note="Schematic sections — not to scale; dims in mm",
                height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet4.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet4.png saved")


def sheet5():
    """Sheet 5 — the 2 walkway cantilever arms that hang off the IBC FRONT uprights (fab).
    The arm's own detailing (section, reach, half-lap); the clamp CONNECTION is Detail F on sheet4."""
    fig, ax = plt.subplots(figsize=(16.5, 13.0))
    ax.set_xlim(-20, 1360); ax.set_ylim(-360, 1160); ax.set_aspect("equal"); ax.axis("off")
    ax.text(680, 1132, "WALKWAY CANTILEVER ARM — FABRICATION  (×2, off the IBC front uprights)",
            fontsize=13, fontweight="bold", ha="center", **FONT)

    # ── schematic X map along the arm: tip (inner-beam L edge) → upright face, reach 325 ──
    XT, XUP = 120, 1180
    SCL = (XUP - XT) / 325.0                                    # px per mm along the arm
    def axm(mm): return XT + mm * SCL                           # mm from the tip → schematic X
    EP_MM = 8.0                                                 # end-plate thickness (mm) — welded to the arm END, so it is INCLUDED in the 325 reach
    ep_x = EP_MM * SCL                                          # end-plate drawn to scale: the arm STEEL stops 8mm short of the upright face
    XIN0, XIN1 = axm(0.0),   axm(50.8)                          # inner notch — LEFT long beam (at the arm tip)
    XOUT0, XOUT1 = axm(249.2), axm(300.0)                       # outer notch — RIGHT long beam
    _hatch = dict(fc=C_FRAME, ec=C_OUT, alpha=0.5, hatch="xx")

    # ── VIEW A — SIDE ELEVATION (looking along Yd): SOLID bar, half-laps rebalanced to the moment ──
    _dcell(ax, 20, 800, 1320, 300, "VIEW A — SIDE ELEVATION (looking along Yd)  ·  SOLID bar; half-laps BOTH long beams (notch rebalanced to the moment), then bolts to the upright")
    az, ah, ep_h = 950, 46, 104                                # arm centreline Z / drawn depth / end-plate height
    def _hlz(keep_mm): return az - ah/2 + ah * (keep_mm / 25.4)   # half-lap split line for a given ARM-kept (lower) depth
    ARM_KEEP = {"inner": 5.4, "outer": 16.0}                   # solid-bar rebalanced split — arm kept LOWER depth (mm)
    _rhs_rect(ax, XUP, az - 112, 60, 224, fc=C_FRAME, alpha=0.5, zo=4)                    # IBC front upright
    ax.text(XUP + 30, az + 74, "IBC FRONT\nUPRIGHT", fontsize=6, ha="center", va="center", **FONT, zorder=8)
    ax.add_patch(Rectangle((XT, az - ah/2), (XUP - ep_x) - XT, ah, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.4, zorder=5))  # SOLID steel bar
    for n0, n1, key in ((XIN0, XIN1, "inner"), (XOUT0, XOUT1, "outer")):                   # long beam in each half-lap (upper part)
        hlz = _hlz(ARM_KEEP[key])
        ax.add_patch(Rectangle((n0, hlz), n1 - n0, (az + ah/2) - hlz, fc=BG, ec="none", zorder=6))
        ax.add_patch(Rectangle((n0, hlz), n1 - n0, (az + ah/2) - hlz, lw=1.2, zorder=7, **_hatch))
        ax.plot([n0, n1], [hlz, hlz], color=C_OUT, lw=1.0, zorder=8)                       # half-lap line
        xc = (n0 + n1) / 2                                                                 # #14 TEK hold-down at EACH lap (tip + post) — from the underside up into the walkway beam
        _bolt(ax, xc, az - ah/2, ah + 6, vert=True, d=5, nut=False)                        # standard bolt/screw convention (hex head + shank), driven from the underside
    leader(ax, (XIN0 + XIN1) / 2, az - ah/2 - 10, XT + 120, az - ah/2 - 60,
           "#14 TEK hold-down\n(×4 — 1 per lap; see detail)", fs=5.3, font=FONT, ha="left")
    for n0, n1 in ((XIN0, XIN1), (XOUT0, XOUT1)):                                          # LOCATE each TEK clearance hole: dim_h along the arm (from the notch edge → CL)
        draw_dim_h(ax, n0, (n0 + n1) / 2, az + ah/2 + 15, "25.4mm", fs=4.6, font=FONT, above=True)
    draw_dim_v(ax, (XIN0 + XIN1) / 2 - 24, az - ah/2, az + ah/2, "25.4mm", fs=4.6, font=FONT)  # dim_v: the Ø7 hole runs THRU the 25.4 arm depth
    ax.text((XIN0 + XIN1) / 2 - 24, az - ah/2 - 9, "Ø7 thru", fontsize=4.4, ha="center", color=C_DIM, **FONT)
    ax.text((XIN1 + XOUT0)/2, az, "2×1 SOLID STEEL BAR", fontsize=7.5, ha="center", va="center", **FONT, zorder=8)
    leader(ax, (XIN0+XIN1)/2, az + ah/2, (XIN0+XIN1)/2 + 55, az + 84, "inner long beam\n(at the arm tip)", fs=6, font=FONT, ha="left")
    leader(ax, (XOUT0+XOUT1)/2, az + ah/2, (XOUT0+XOUT1)/2 - 55, az + 84, "outer long beam\n(post end)", fs=6, font=FONT, ha="right")
    # notch depths are sub-30mm → stated as notes (not stacked micro-dims, which crowd the 25.4mm arm); the
    # half-lap line already shows the split visually.
    ax.text(XT - 20, az + ah/2 + 35, "TIP notch\narm 5.4mm / beam 20mm", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    ax.text(XOUT0 - 70, az + ah/2 + 15, "POST notch\narm 16mm / beam 9.4mm", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    p_bz, p_ht = az - ah/2 - 12, 132                                                       # end-plate bottom just below the arm; TALLER, extends UP so both bolts sit above the arm
    ax.add_patch(Rectangle((XUP - ep_x, p_bz), ep_x, p_ht, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=9))  # end-plate (welded to arm, extends up)
    ax.add_patch(Rectangle((XUP + 60, p_bz), ep_x, p_ht, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=9))    # rear backing plate
    for bz in (az + ah/2 + 22, az + ah/2 + 52):                                            # BOTH bolts ABOVE the arm (bearing-type) — clears the arm AND the corridor rail below
        _bolt(ax, XUP - ep_x, bz, 60 + 2 * ep_x, d=8, nut=True)
    leader(ax, XUP + 60 + ep_x, az + ah/2 + 52, XUP - 40, az + 100, "CJ (bearing-type)\n2 bolts ABOVE arm →\nPLATE detail + Sheet 4 F", fs=5.6, font=FONT, ha="right")
    zc = az - ah/2 - 32                                                                  # longitudinal chain-dim line
    draw_dim_h(ax, XT, XIN1, zc, "50.8mm", fs=5.5, font=FONT, above=False)                   # inner notch width
    draw_dim_h(ax, XIN1, XOUT0, zc, "198.4mm", fs=5.5, font=FONT, above=False)               # clear gap
    draw_dim_h(ax, XOUT0, XOUT1, zc, "50.8mm", fs=5.5, font=FONT, above=False)               # outer notch width
    draw_dim_h(ax, XOUT1, XUP - ep_x, zc, "17mm", fs=5.5, font=FONT, above=False)            # arm-STEEL stub (outer notch → arm end = 25 − 8mm plate)
    draw_dim_h(ax, XUP - ep_x, XUP, zc, "8mm", fs=5.0, font=FONT, above=False)               # end-plate (welded to the arm end; fills to the upright face — part of the 325)
    draw_dim_h(ax, XT, XUP, zc - 42, "reach 325  (incl. 8 end-plate)", fs=5.5, font=FONT, above=False)

    # ── PLAN VIEW — top-down: each half-lap is a full-width crossing (notch = beam width) ──
    _dcell(ax, 20, 500, 1320, 280, "PLAN VIEW (top-down)  ·  each notch is a FULL-WIDTH half-lap (beam width 50.8)")
    py, dw = 650, 96                                            # arm centreline (Yd) / drawn width (50.8 exaggerated)
    ax.add_patch(Rectangle((XT, py - dw/2), (XUP - ep_x) - XT, dw, fc=C_STEEL, ec=C_OUT, alpha=0.5, lw=1.4, zorder=5))  # arm, top-down
    ax.add_patch(Rectangle((XUP - ep_x, py - dw/2 - 6), ep_x, dw + 12, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=7))  # end-plate edge
    for (n0, n1), lbl in (((XIN0, XIN1), "inner long beam\n(arm tip)"), ((XOUT0, XOUT1), "outer long beam")):
        ax.add_patch(Rectangle((n0, py - dw/2), n1 - n0, dw, lw=1.2, zorder=6, **_hatch))          # notch = beam width, full arm width
        ax.text((n0 + n1)/2, py + dw/2 + 22, lbl, fontsize=5.8, ha="center", va="center", color=C_DIM, **FONT)
        xc = (n0 + n1) / 2                                                                          # #14 TEK clearance hole through the notched half-lap (1 per notch)
        ax.add_patch(Circle((xc, py), 6, fc=BG, ec=C_OUT, lw=1.3, zorder=9))
        ax.plot([xc - 9, xc + 9], [py, py], color=C_CL, lw=0.5, zorder=9)
        ax.plot([xc, xc], [py - 9, py + 9], color=C_CL, lw=0.5, zorder=9)
        draw_dim_h(ax, n0, xc, py - dw/2 - 10, "25.4mm", fs=4.6, font=FONT, above=False)               # hole CL from the notch edge
    ax.text(XT - 8, py, "TIP", fontsize=5.5, ha="right", va="center", color=C_DIM, **FONT)
    leader(ax, (XIN0 + XIN1) / 2, py + 6, (XIN0 + XIN1) / 2 - 40, py + dw/2 + 46, "Ø7 TEK clearance\n(1 per notch)", fs=5, font=FONT, ha="right")
    # CJ connection (top-down): the through-bolts run from the end-plate, through the POST, into the rear
    # backing plate.  Both bolts share the Yd centreline (a central column), so they project onto one line here.
    ax.add_patch(Rectangle((XUP, py - dw/2 - 4), 50, dw + 8, fc=C_FRAME, ec=C_OUT, alpha=0.5, lw=1.2, zorder=6))            # upright (POST), top-down
    ax.text(XUP + 25, py, "POST", fontsize=5.0, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    ax.add_patch(Rectangle((XUP + 50, py - dw/2 - 6), ep_x, dw + 12, fc=C_STEEL, ec=C_OUT, alpha=0.75, lw=1.4, zorder=7))   # rear backing plate edge
    _bolt(ax, XUP - ep_x, py, 2 * ep_x + 50, d=8, nut=True)                                                                # M12 through-bolt: head butts the end-plate front, nut butts the backing-plate back (post is 50 wide here)
    leader(ax, XUP + 25, py, XUP + 40, py + dw/2 + 30, "2× M12 through-bolts\n(both project here —\nZ's on the end-plate detail)", fs=5.2, font=FONT, ha="center")
    draw_dim_v(ax, XUP - ep_x - 18, py - dw/2, py + dw/2, "50.8mm", fs=5.6, font=FONT)                # arm width = beam width
    zcp = py - dw/2 - 32                                                                            # chain-dim line (mirrors VIEW A)
    draw_dim_h(ax, XT, XIN1, zcp, "50.8mm", fs=5.5, font=FONT, above=False)                           # inner notch width
    draw_dim_h(ax, XIN1, XOUT0, zcp, "198.4mm", fs=5.5, font=FONT, above=False)                       # clear gap
    draw_dim_h(ax, XOUT0, XOUT1, zcp, "50.8mm", fs=5.5, font=FONT, above=False)                       # outer notch width
    draw_dim_h(ax, XOUT1, XUP - ep_x, zcp, "17mm", fs=5.5, font=FONT, above=False)                     # arm-STEEL stub (outer notch → arm end = 25 − 8mm plate)
    draw_dim_h(ax, XUP - ep_x, XUP, zcp, "8mm", fs=5.0, font=FONT, above=False)                        # end-plate (part of the 325)
    draw_dim_h(ax, XT, XUP, zcp - 34, "reach 325  (incl. 8 end-plate)", fs=5.5, font=FONT, above=False)

    # ── END-PLATE — BEARING-TYPE, both bolts ABOVE the arm; rail ghosted below (no bolt near it) ──
    _dcell(ax, 20, 40, 500, 440, "END-PLATE + REAR BACKING PLATE (×2)  ·  2× M12 ABOVE the arm")
    cx, pw2 = 270, 84                                           # plate center X / half width drawn (65 real)
    zb, zt, yb, yt = 37.0, 192.0, 92, 430                       # plate spans Z37..192 (155 tall) → drawing y 92..430
    def zmap(z): return yb + (z - zb) * (yt - yb) / (zt - zb)
    ax.add_patch(Rectangle((cx - 65, yb - 8), 130, (yt - yb) + 16, fc="none", ec=C_DIM, lw=1.1, ls=(0, (5, 3)), zorder=6))  # GHOST post behind (hidden-line)
    leader(ax, cx + 65, yt - 6, cx + 150, yt + 2, "post behind\n(50.8 sq)", fs=5.0, font=FONT, ha="left")
    ax.add_patch(Rectangle((cx - pw2, yb), 2 * pw2, yt - yb, fc=C_STEEL, ec=C_OUT, alpha=0.6, lw=1.6, zorder=5))            # the plate
    yf0, yf1 = zmap(89.6), zmap(115.0)                                                                                     # arm weld footprint (Z89.6..115)
    ax.add_patch(Rectangle((cx - 65, yf0), 130, yf1 - yf0, fc=C_OUT, ec=C_OUT, alpha=0.12, ls=(0, (4, 2)), lw=1.2, zorder=6))
    ax.text(cx, (yf0 + yf1) / 2, "arm weld\nfootprint 50.8×25.4", fontsize=4.9, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    # GHOST of the corridor bottom frame rail (Z12..63) behind the plate's LOWER edge — WHY the bolts sit high
    yr1 = zmap(63.0)
    ax.add_patch(Rectangle((cx - 55, 58), 110, yr1 - 58, fc="none", ec=C_FRAME, lw=1.1, ls=(0, (4, 2)), alpha=0.9, zorder=6))
    leader(ax, cx + 55, (58 + yr1) / 2, cx + 118, (58 + yr1) / 2 - 16, "corridor bottom frame\nrail (behind) — no bolt\nnear it", fs=4.7, font=FONT, ha="left")
    for z in (140.0, 170.0):                                                                                              # 2 bolt holes — BOTH above the arm (bearing-type)
        by = zmap(z)
        ax.add_patch(Circle((cx, by), 8, fc=BG, ec=C_OUT, lw=1.3, zorder=7))
        ax.plot([cx - 13, cx + 13], [by, by], color=C_OUT, lw=0.6, zorder=7)
        ax.plot([cx, cx], [by - 13, by + 13], color=C_OUT, lw=0.6, zorder=7)
    draw_dim_h(ax, cx - pw2, cx + pw2, yb - 20, "65mm", fs=5.8, font=FONT, above=False)                                     # plate width
    draw_dim_v(ax, cx - pw2 - 22, yb, yt, "155mm", fs=5.8, font=FONT)                                                       # plate height (top clears the upper bolt by ≥1.5·D)
    # hole centres: horizontally centred (left edge → centreline), and located VERTICALLY off the plate-TOP datum
    draw_dim_h(ax, cx - pw2, cx, zmap(170) + 22, "32.5mm", fs=5.6, font=FONT, above=True)                                   # left edge → hole centreline
    draw_dim_v(ax, cx + pw2 + 22, zmap(170), yt, "22mm", fs=5.6, font=FONT)                                                 # plate top → UPPER hole centre (≥1.5·D M12 edge)
    draw_dim_v(ax, cx + pw2 + 48, zmap(140), yt, "52mm", fs=5.6, font=FONT)                                                 # plate top → LOWER hole centre
    ax.text(cx, yb - 44, "2× M12 ABOVE the arm (bearing-type) — 5mm fillet ALL ROUND",
            fontsize=5.1, ha="center", color=C_DIM, **FONT)

    # ── DETAIL — HALF-LAP HOLD-DOWN (the TEK screw that secures the beam to the arm at each lap) ──
    _dcell(ax, 540, 40, 800, 440, "HALF-LAP HOLD-DOWN (×4)  ·  section")
    hx, mw = 940, 72                                                                      # section center X / half-width
    # LOWER = solid cantilever ARM (16 kept, Ø7 CLEARANCE hole); UPPER = HOLLOW walkway BEAM (9.4 kept),
    # notched so its SOLID wall faces DOWN against the arm — the TEK threads straight into that bottom wall.
    zab, zs, zbt = 258, 354, 410                                                          # arm bottom / half-lap line / beam top
    bw = zs + 15                                                                          # hollow-beam BOTTOM WALL top (solid wall zs..bw, against the arm — TEK bites here)
    ax.add_patch(Rectangle((hx - mw, zab), 2 * mw, zs - zab, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.5, hatch="///", zorder=5))  # ARM (solid 16, clearance hole) — BELOW
    ax.add_patch(Rectangle((hx - mw, zs), 2 * mw, zbt - zs, fc=C_STEEL, ec=C_OUT, alpha=0.35, lw=1.4, zorder=5))               # BEAM outline (hollow) — ABOVE
    ax.add_patch(Rectangle((hx - mw, zs), 2 * mw, bw - zs, fc=C_STEEL, ec=C_OUT, alpha=0.7, lw=1.0, zorder=6))                 # beam BOTTOM WALL (solid — against the arm, TEK bites here)
    for sx in (hx - mw + 8, hx + mw - 8):
        ax.plot([sx, sx], [bw, zbt], color=C_OUT, lw=1.0, zorder=6)                       # beam side walls (hollow above the bottom wall; top = open notch cut)
    ax.plot([hx - mw, hx + mw], [zs, zs], color=C_OUT, lw=1.2, zorder=8)                  # bearing interface (half-lap line)
    leader(ax, hx + mw, (zab + zs) / 2, hx + mw + 14, (zab + zs) / 2, "cantilever ARM\n(solid 16) — Ø7\nCLEARANCE hole", fs=5.0, font=FONT, ha="left")
    leader(ax, hx + mw, bw + 6, hx + mw + 14, bw + 12, "walkway BEAM (hollow RHS)\nSOLID bottom wall against\nthe arm — TEK threads in", fs=5.0, font=FONT, ha="left")
    ax.add_patch(Rectangle((hx - 7, zab), 14, zs - zab, fc="none", ec=C_OUT, lw=0.8, ls=(0, (2, 2)), zorder=8))  # Ø7 CLEARANCE hole in the ARM
    ax.add_patch(Rectangle((hx - 4, 250), 8, bw - 250, fc=C_SHANK, ec=C_OUT, lw=0.8, zorder=9))         # shank: UP from the head, clearance through the arm, into the beam bottom wall
    for zt_ in range(int(zs), int(bw) - 2, 8):
        ax.plot([hx - 4, hx + 4], [zt_, zt_ + 4], color=C_OUT, lw=0.5, zorder=10)          # thread ticks — in the beam BOTTOM WALL only
    ax.add_patch(Rectangle((hx - 22, zab - 8), 44, 7, fc=C_BOLT, ec=C_OUT, lw=1.0, zorder=11))       # washer (under the arm)
    ax.add_patch(Rectangle((hx - 12, zab - 19), 24, 11, fc=C_BOLT, ec=C_OUT, lw=1.0, zorder=11))     # hex head (underside)
    ax.add_patch(Rectangle((hx - mw - 12, 214), 2 * mw + 24, 20, fc="#C8D8E8", ec=C_OUT, lw=1.0, alpha=0.5, zorder=4))  # spray beam (context, below)
    ax.text(hx, 224, "spray beam (Z78) — head clears (~6.6)", fontsize=4.6, ha="center", va="center", color=C_DIM, **FONT, zorder=8)
    draw_dim_v(ax, hx - mw - 14, zab, zs, "16mm", fs=5.0, font=FONT)                         # arm kept (solid)
    draw_dim_v(ax, hx - mw - 14, zs, zbt, "9.4mm", fs=5.0, font=FONT)                        # beam kept (hollow)
    ax.text(hx, 175, "#14 self-drilling TEK from the UNDERSIDE: Ø7 CLEARANCE", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 161, "hole through the SOLID arm, threads into the beam's", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 147, "SOLID bottom wall (faces down on the arm); clamp the lap.", fontsize=5.2, ha="center", color=C_DIM, **FONT)
    ax.text(hx, 133, "Head sits in the ~6.6mm gap — clears the traveling spray beam.", fontsize=5.2, ha="center", color=C_DIM, **FONT)

    # ── NOTES — standard block along the bottom, above the title block (single bordered box) ──
    draw_notes(ax, [
        "NOTES — WALKWAY CANTILEVER ARM (×2, one per IBC FRONT upright; 2×1 SOLID steel bar, 50.8×25.4):",
        "• Reach 325mm = arm length (upright FACE → tip), INCL. the 8mm end-plate; the arm-steel stub from the outer notch to the arm end = 17mm.",
        "• Crosses BOTH long beams → TWO half-lap notches (X-located on VIEW A): outer 25mm from the post, inner at the tip, 198.4 clear.",
        "• Notch REBALANCED to the moment (solid bar): TIP (M≈30 Nm) arm keeps 5.4 / beam 20;  POST (M≈334 Nm) arm keeps 16 (SF≈1.6) — the beam's 9.4 notch is a BEARING SEAT,",
        "  so the beam spans simply-supported on its full section.",
        "• HOLD-DOWN: 1× #14 TEK per lap (×4), from the UNDERSIDE through the beam into the solid arm (locks the beam to the seat). Arm underside Z90; top Z115 (grate).",
        "• CJ (bearing-type): an end-plate WELDED to the arm end → 2× M12 (central column, BOTH above the arm) → REAR backing plate. Full connection on Sheet 4, Det F.",
    ], 30, -30, spacing=30, fs=6.2, font=FONT, width=1310)

    title_block(ax, "SHEET 5 OF 6",
                drawing_title="IBC SUPPORT FRAME",
                subtitle="WALKWAY CANTILEVER ARM — FABRICATION",
                scale_note="Schematic — not to scale; dims in mm", height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet5.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet5.png saved")


def sheet6():
    """Sheet 6 — WELD MAP: where every W1–W7 fillet lands on the frame (front elevation, schematic)."""
    fig, ax = plt.subplots(figsize=(16.5, 10.5))
    ax.set_xlim(-20, 1360); ax.set_ylim(-360, 900); ax.set_aspect("equal"); ax.axis("off")
    ax.text(680, 872, "WELD MAP — FILLET WELDS W1–W7 (front elevation, schematic — not to scale)",
            fontsize=13, fontweight="bold", ha="center", **FONT)

    # Schematic of the DEEP 4-leg box: the FRONT corridor upright pair (near + far, solid) PLUS the BACK
    # pair 450mm behind (ghosted, offset up-right) — TWO rings (top + bottom), each a rectangular loop that
    # ties all 4 legs, so W1 = 4 legs × 2 rings = 8 welds.  The FOUR front retaining bars (2 per tier ×
    # 2 tiers) project OUTWARD from the front uprights to the side walls; the corridor gap carries no bar.
    upw = 34
    xL, xR = 520, 740                                  # near / far FRONT corridor uprights (the pair, close together)
    zb, zt = 120, 700                                  # base (foot top) / top
    xLi, xRi = xL + upw / 2, xR - upw / 2              # inner (corridor-facing) faces
    wallL, wallR = 120, 1240                           # schematic side-wall positions the bars reach
    bxo, bzo = 46, 54                                  # back-bay ghost offset (isometric hint)
    # BACK bay (ghost, dashed): the 450mm-behind upright pair + its top/bottom rings + feet — this is WHY
    # there are 2 rings and 8 ring-welds (the front bay shows only 4 of them).
    _gh = dict(fc="none", ec=C_DIM, lw=0.9, ls=(0, (4, 3)), zorder=2)
    ax.add_patch(Rectangle((xL - 62 + bxo, zb - 34 + bzo), (xR + 62) - (xL - 62), 12, **_gh))           # ONE back sub-plate (ghost, spans both back feet)
    for ux in (xL, xR):
        ax.add_patch(Rectangle((ux - upw / 2 + bxo, zb + bzo), upw, zt - zb, **_gh))                    # back upright
        ax.add_patch(Rectangle((ux - 44 + bxo, zb - 22 + bzo), 88, 18, **_gh))                          # back foot
        ax.plot([ux, ux + bxo], [zt, zt + bzo], color=C_DIM, lw=0.6, ls=(0, (3, 3)), zorder=2)          # front→back depth edge
    for rz in (zb, zt - upw):
        ax.add_patch(Rectangle((xLi + bxo, rz + bzo), xRi - xLi, upw, **_gh))                           # back ring
    # FRONT bay: uprights + feet + the two rings (solid)
    ax.add_patch(Rectangle((xL - 78, zb - 37), (xR + 78) - (xL - 78), 15, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5))  # ONE floor-anchor SUB-PLATE spanning both front feet (self-tapped to the cross-members)
    for ux in (xL, xR):
        _rhs_rect(ax, ux - upw / 2, zb, upw, zt - zb, fc=C_FRAME, zo=5)          # upright
        ax.add_patch(Rectangle((ux - 55, zb - 22), 110, 22, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))  # foot plate (sits ON the sub-plate; post cut shorter by the plate thickness)
    for rz in (zb, zt - upw):                          # bottom + top rings tie the near+far uprights across the corridor
        ax.add_patch(Rectangle((xLi, rz), xRi - xLi, upw, fc=C_FRAME, ec=C_OUT, lw=1.4, zorder=4))
    leader(ax, xL - 78, zb - 30, wallL - 10, zb - 88,
           "FLOOR-ANCHOR SUB-PLATE\n(self-taps to the cross-members, FA1;\nfeet bolt to it, FA2 — post cut shorter\nby the plate thickness)",
           fs=5.0, font=FONT, ha="left", color=C_DIM)
    # FOUR retaining bars (2 per tier × 2 tiers): each covers its column and ends (cleated) at the upright's
    # OUTSIDE (column-facing) edge — near = xLo, far = xRo — extending outward to the wall; corridor carries no bar.
    xLo, xRo = xL - upw / 2, xR + upw / 2               # upright OUTSIDE (column-facing) edges
    bar_zs = (210, 320, 480, 590)                      # lower tier (210,320) + upper tier (480,590)
    for bz in bar_zs:
        ax.add_patch(Rectangle((wallL, bz), xLo - wallL, 24, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))   # NEAR bar
        ax.add_patch(Rectangle((xRo, bz), wallR - xRo, 24, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))     # FAR bar
        ax.add_patch(Rectangle((xLo - 24, bz - 11), 24, 11, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=7))    # near cleat leg (outside edge)
        ax.add_patch(Rectangle((xRo, bz - 11), 24, 11, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=7))         # far cleat leg (outside edge)
    for bz in (210, 480):                              # lashing rings — 4 per tier (2 near bar + 2 far bar) × 2 tiers = 8
        for rx in (310, 450, 824, 1000):
            ax.add_patch(Circle((rx, bz + 12), 13, fc="none", ec=C_OUT, lw=1.8, zorder=8))
    ax.text((xLi + xRi) / 2, zb + (zt - zb) / 2, "CORRIDOR\n(rings tie\nthe uprights)", fontsize=5.0, ha="center", va="center", color=C_DIM, **FONT)
    ax.text(xL, zt + 22, "NEAR\nUPRIGHT", fontsize=5.3, ha="center", va="bottom", color=C_DIM, **FONT)
    ax.text(xR, zt + 22, "FAR\nUPRIGHT", fontsize=5.3, ha="center", va="bottom", color=C_DIM, **FONT)
    ax.text(xR + bxo + 60, zt + bzo, "BACK PAIR\n(450 behind,\nghosted)", fontsize=4.8, ha="left", va="center", color=C_DIM, **FONT)
    ax.text((wallL + xLo) / 2, 590 + 40, "NEAR RETAINING BARS (×2/tier)", fontsize=5.0, ha="center", color=C_DIM, **FONT)
    ax.text((xRo + wallR) / 2, 590 + 40, "FAR RETAINING BARS (×2/tier)", fontsize=5.0, ha="center", color=C_DIM, **FONT)

    # EVERY weld instance is ticked; each type is labelled ONCE with its total count.
    # W1 — upright↔ring: 4 FRONT legs-corners + 4 BACK (ghost) = 8 (2 rings × 4 legs)
    for ry in (zt - upw / 2, zb + upw / 2):
        _weld_tick(ax, xLi, ry, side='right', size=7)
        _weld_tick(ax, xRi, ry, side='left', size=7)
        _weld_tick(ax, xLi + bxo, ry + bzo, side='right', size=5)                # back ring (ghost)
        _weld_tick(ax, xRi + bxo, ry + bzo, side='left', size=5)
    # W2 — foot↔upright base: 2 front feet + 2 back (ghost) = 4
    _weld_tick(ax, xLo, zb, side='left', size=7)
    _weld_tick(ax, xRo, zb, side='right', size=7)
    _weld_tick(ax, xLo + bxo, zb + bzo, side='left', size=5)
    _weld_tick(ax, xRo + bxo, zb + bzo, side='right', size=5)
    # W3 — bar-end cleat↔upright (OUTSIDE edge): ALL 8 cleats (4 bars × 2 ends)
    for bz in bar_zs:
        _weld_tick(ax, xLo, bz + 5, side='left', size=5)
        _weld_tick(ax, xRo, bz + 5, side='right', size=5)
    # W4 — lashing ring↔bar: ALL 8 (4 per tier × 2 tiers)
    for bz in (210, 480):
        for rx in (310, 450, 824, 1000):
            _weld_tick(ax, rx, bz + 12, side='up', size=4)
    # W7 — rear-panel bracket leg↔BACK upright inboard face (ghost pair): 3 per upright at the shirt spacer-block heights
    zs7 = lambda Z: zb + (Z / cwp.TOP_Z) * (zt - zb)
    for ux, side, zs in ((xLi + bxo, 'right', cwp.SHIRT_CLEAT_Z), (xRi + bxo, 'left', cwp.SHIRT_CLEAT_Z_FAR)):
        for z in zs:
            _weld_tick(ax, ux, zs7(z + cwp.SHIRT_CLEAT_H / 2) + bzo, side=side, size=5)
    # one leader per weld TYPE
    leader(ax, xLi, zt - upw / 2, xL - 150, zt + 26, "W1 (×8 = 4 legs × 2 rings)", fs=6.6, font=FONT, ha="right")
    leader(ax, xLo, zb, xLo - 130, zb - 30, "W2 (×4 feet)", fs=6.6, font=FONT, ha="right")
    leader(ax, xRo, 485, xRo + 130, 430, "W3 (×8 cleats)", fs=6.6, font=FONT, ha="left")
    leader(ax, 310, 210 + 12, 230, 120, "W4 (×8 rings)", fs=6.6, font=FONT, ha="right")
    leader(ax, xRi + bxo, zs7(cwp.SHIRT_CLEAT_Z_FAR[-1] + cwp.SHIRT_CLEAT_H / 2) + bzo, xR + bxo + 60, zt - 40,
           "W7 (×6 rear-panel brackets,\nback pair inboard faces)", fs=6.6, font=FONT, ha="left")
    ax.text(670, -18, "W5 — wall-hanger seat↔back-plate (off-frame; see Plate Schedule, Plate 3)   ·   "
            "W6 — ribbon cross-beam↔walkway bearer (plumbing-corridor ribbon, not the tote frame)",
            fontsize=5.2, ha="center", color=C_DIM, **FONT)

    # ── legend ──
    draw_notes(ax, [
        "WELD SCHEDULE (fillet, E70xx; §3.5)",
        "W1 — Upright ↔ top/bottom ring: 5mm fillet, ALL-AROUND (×8 corners; min fillet).",
        "W2 — Foot plate ↔ upright base: 6mm fillet, ALL-AROUND (×4 feet; min fillet).",
        "W3 — Bar-end cleat ↔ upright: 4mm fillet, BOTH cleat legs (×8 cleats; SF 37, demand 1.8 kN).",
        "W4 — Lashing ring ↔ front bar: 6mm fillet, ALL-AROUND the ring base (×8 rings; SF 9.1 vs strap WLL 14.8 kN).",
        "W5 — Wall-hanger seat ↔ pocket back-plate: 4mm fillet (×8 hangers; the bar is BOLTED to the hanger via BC-W, not welded).",
        "W6 — Ribbon cross-beam ↔ walkway bearer: 4mm fillet, both ends (×4 — on the plumbing-corridor ribbon, not the tote frame).",
        "W7 — Rear-panel L-bracket leg ↔ back upright inboard face: 4mm fillet, both leg edges (×6, at the shirt spacer-block heights; RP2).",
        "• Grind zinc back at all weld zones. The side-board L-brackets are TEK-screwed (SP2 — no hot work on the finished frame).",
    ], 44, -70, spacing=24, fs=6.6, font=FONT, width=1200)

    title_block(ax, "SHEET 6 OF 6", drawing_title="IBC SUPPORT FRAME",
                subtitle="WELD MAP — W1–W7 LOCATIONS + SCHEDULE",
                scale_note="Schematic — not to scale; weld sizes in mm", height=0.04)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-frame-sheet6.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-frame-sheet6.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating IBC support frame drawings...")
    sheet1()
    sheet2()
    sheet3()
    sheet4()
    sheet5()
    sheet6()
    print("Done.")
