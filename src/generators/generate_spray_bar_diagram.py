#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_spray_bar_diagram.py
Spray bar assembly detail for TBS-001 processing tray wash system.

Sheet 1 — Gantry elevation (X-Z section viewed from film plane)
Sheet 2 — Cross section — beam assembly (Yd-Z composite, looking along X)
Sheet 3 — Plan view — walkways & slit positions (X-Yd, looking down)
Sheet 4 — Detail A — beam end (longitudinal section, 2:1)
Sheet 5 — Detail C — wheel attachment plan (X-Yd, looking down) — the reference carriage arrangement
Sheet 6 — Detail D — wheel attachment plan (X-Yd, REFLECTED: looking up from the tray, drawn with Detail C's X/Yd)

Output:
  docs/assets/spray-bar-sheet1.png … spray-bar-sheet8.png
  Fab sheets: spray-bar-sheet9.png (beam+manifold layout), spray-bar-sheet10.png
  (wheel-carriage wing), spray-bar-sheet11.png (processing-tray pan),
  spray-bar-sheet12.png (carriage cheeks + crush tubes), spray-bar-sheet13.png (carriage small parts: axle
  saddle, acetal wheel, axle + cotter), spray-bar-sheet14.png (spray arm: arm tube + turned adapter)
"""

import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon

from tbs_constants import C_OUT, C_CL, C_DIM, C_LEN, C_WID, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_W, PROC_TRAY_D, PROC_TRAY_RIM, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, WALKWAY_W, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_LEFT_X, WALKWAY_RIGHT_X, WALKWAY_FAR_YD, PROC_OPEN_X_L, PROC_OPEN_X_R, PROC_TRAY_FLOOR_Z_LOW, SPRAY_BAR_BEAM, SPRAY_BAR_BEAM_W, SPRAY_BAR_BEAM_H, SPRAY_BAR_BEAM_T, SPRAY_BAR_WHEEL_DIA, SPRAY_BAR_WHEEL_W, SPRAY_BAR_WHEELS_PER_SIDE, SPRAY_BAR_WHEEL_SP, SPRAY_BAR_TRAY_FLOOR, SPRAY_BAR_AXLE_RISE, SPRAY_BAR_BRACKET_DROP, SPRAY_BAR_BEAM_BOT_RISE, SPRAY_BAR_BEAM_TOP_RISE, SPRAY_BAR_POLY_OD, SPRAY_BAR_POLY_ID, SPRAY_BAR_TRAVEL, SPRAY_BAR_N_NOZZLES, SPRAY_BEAM_SPAN, SPRAY_BEAM_X_L, SPRAY_BEAM_TUBE_X_L, SPRAY_BEAM_TUBE_X_R, SPRAY_BEAM_TUBE_L, SPRAY_MANIFOLD_END_IN_TUBE, BV05_X, BV06_Z, SPRAY_BAR_SLIT_W, SPRAY_BAR_NOZZLE_PITCH, PROC_TRAY_DRAIN_X, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, PROC_TRAY_GUTTER_W, PROC_TRAY_SHIM_N, DIAGRAMS_DIR
from tbs_title_block import title_block
from tbs_drawing import draw_pipe_path, draw_dim_h, draw_dim_v, leader, draw_notes, draw_notes_panel, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock
from tbs_constants import DIAGRAM_DPI, FONT, C_WALL
from tbs_constants import SPRAY_JET_NECK_L, SPRAY_JET_NECK_D, SPRAY_JET_BODY_W, SPRAY_JET_DROP, SPRAY_JET_Y_OFF, SPRAY_JET_TIP_RISE, SPRAY_CARRIAGE_BOTTOM_CLR
from tbs_constants import SPRAY_POLE_HAND_YD, SPRAY_POLE_HAND_Z, SPRAY_FEED_HOSE_ARM_DY, SPRAY_FEED_HOSE_RISE, SPRAY_BAR_Z_TOP
from tbs_constants import (SPRAY_CARRIAGE_PLATE_T, SPRAY_CARRIAGE_PLATE_RISE, SPRAY_CARRIAGE_FOOT_W, SPRAY_CARRIAGE_X0,
                           SPRAY_CHEEK_LEG, SPRAY_CHEEK_T, SPRAY_CHEEK_L, SPRAY_CHEEK_Z0, SPRAY_CHEEK_TOP,
                           SPRAY_CHEEK_HOLE_D, SPRAY_CHEEK_BOLT_D, SPRAY_CHEEK_BOLT_EDGE, SPRAY_CHEEK_BOLT_XP,
                           SPRAY_CHEEK_BOLT_RISE, SPRAY_CHEEK_GRIP, SPRAY_CHEEK_BOLT_L, SPRAY_CRUSH_TUBE_OD,
                           SPRAY_CRUSH_TUBE_ID, SPRAY_CRUSH_TUBE_L, SPRAY_CHEEK_WING_Y, SPRAY_CHEEK_WING_BOLT_L,
                           SPRAY_M5_AF, SPRAY_M5_HEAD_H, SPRAY_M5_NYLOC_H, SPRAY_M5_FH_HEAD_D, SPRAY_M5_FH_HEAD_H, TRAY_SEAM_WASHER_OD, TRAY_SEAM_WASHER_T, FASTENERS)
from tbs_constants import (SPRAY_CARRIAGE_AXLE_D, SPRAY_CARRIAGE_AXLE_L, SPRAY_CARRIAGE_X_C, SPRAY_CARRIAGE_SLOT_W,
                           SPRAY_CARRIAGE_SLOT_L, SPRAY_CARRIAGE_SLOT_CLR, SPRAY_CARRIAGE_STRAP_T, SPRAY_CARRIAGE_STRAP_W,
                           SPRAY_CARRIAGE_STRAP_RI, SPRAY_CARRIAGE_STRAP_FOOT, SPRAY_CARRIAGE_HOLE_D,
                           SPRAY_CARRIAGE_BOLT_L, SPRAY_CARRIAGE_NUT_AF, SPRAY_CARRIAGE_NUT_H,
                           SPRAY_CARRIAGE_SADDLE_DX, SPRAY_CARRIAGE_SADDLE_DY, SPRAY_CARRIAGE_WING_W,
                           SPRAY_CARRIAGE_WING_L, SPRAY_CARRIAGE_WING_Y0, SPRAY_CARRIAGE_WINGS,
                           SPRAY_CARRIAGE_BOLT_D, SPRAY_CARRIAGE_HEAD_H, spray_saddle_profile)
from tbs_constants import (SPRAY_MANIFOLD_X_L, SPRAY_MANIFOLD_END_IN, SPRAY_MANIFOLD_END_CLR,
                           SPRAY_MANIFOLD_FOLD_L, SPRAY_MANIFOLD_CLIP_T, SPRAY_MANIFOLD_CLIP_WALL, SPRAY_MANIFOLD_TAIL, SPRAY_MANIFOLD_CUT_L, SPRAY_NOZZLE_X_L, SPRAY_NOZZLE_END_INSET,
                           SPRAY_NOZZLE_TIP_D, SPRAY_MANIFOLD_TIES, SPRAY_MANIFOLD_TIES_SIDE, SPRAY_MANIFOLD_TIE_PITCH,
                           SPRAY_MANIFOLD_TIE_X0, SPRAY_MANIFOLD_TIE_W, SPRAY_MANIFOLD_TIE_T, SPRAY_MANIFOLD_TIE_L,
                           spray_manifold_tie_xs, spray_tie_loop, SPRAY_FEED_HOSE_OD, SPRAY_FEED_HOSE_ID,
                           SPRAY_FEED_TEE_L, SPRAY_FEED_TEE_D, SPRAY_FEED_TEE_BRANCH, SPRAY_FEED_BARB_IN,
                           SPRAY_FEED_STUB_L, SPRAY_FEED_ELBOW_LEG, SPRAY_FEED_ELBOW_D, SPRAY_FEED_ELBOW_Y)
from tbs_constants import (SPRAY_BAR_POLY_WALL, SPRAY_BEAM_CAMBER, SPRAY_BEAM_CAMBER_TOL,
                           SPRAY_CARRIAGE_STRAP_K, SPRAY_CARRIAGE_STRAP_R2, spray_saddle_flat, SPRAY_WHEEL_ROD_D,
                           SPRAY_WHEEL_BORE_D, SPRAY_WHEEL_CHAMFER, SPRAY_WHEEL_W_TOL, SPRAY_WHEEL_BORE_TOL,
                           SPRAY_CARRIAGE_AXLE_HEAD_D, SPRAY_CARRIAGE_AXLE_HEAD_T, SPRAY_CARRIAGE_COTTER_D,
                           SPRAY_CARRIAGE_COTTER_L, SPRAY_CARRIAGE_AXLE_OVER, SPRAY_CARRIAGE_COTTER_MAX,
                           SPRAY_ARM_TUBE_OD, SPRAY_ARM_TUBE_WALL, SPRAY_ARM_TUBE_ID, SPRAY_ARM_TUBE_STOCK_L, SPRAY_ARM_TUBE_L,
                           SPRAY_ARM_SLIT_L, SPRAY_ARM_SLIT_W, SPRAY_ARM_COLLAR_W, SPRAY_ARM_JAMNUT_H,
                           SPRAY_ARM_STUD_ENGAGE, SPRAY_ARM_TAP_DRILL_D, SPRAY_ARM_TAP_L, SPRAY_ARM_ADAPTER_BODY_D,
                           SPRAY_ARM_ADAPTER_BODY_L, SPRAY_ARM_ADAPTER_SPIGOT_D, SPRAY_ARM_ADAPTER_SPIGOT_L,
                           SPRAY_ARM_ADAPTER_CHAMFER, SPRAY_JOINT_THREAD_L, SPRAY_JOINT_STUD_D)
from tbs_constants import (PROC_TRAY_PANEL_N, PROC_TRAY_PANEL_W_END, PROC_TRAY_PANEL_W_MID, PROC_TRAY_SEAM_LAP, PROC_TRAY_SEAMS_X, PROC_TRAY_SHEET_STOCK,
                           PROC_TRAY_BLANK_D, PROC_TRAY_BLANK_W, PROC_TRAY_SEAM_BOLT_YDS, PROC_TRAY_SEAM_BOLT_N,
                           PROC_TRAY_SEAM_BOLT_EDGE, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_GUTTER_SLOPE,
                           PROC_TRAY_GUTTER_Z_END, PROC_TRAY_GUTTER_Z_CENTER, PROC_TRAY_SHEET_T, PROC_TRAY_WELL_DEPTH,
                           PROC_TRAY_DIP_BLEND, SPRAY_WING_NOTCH_D, SPRAY_WING_NOTCH_W, PROC_TRAY_GUTTER_W_END, PROC_TRAY_LAP_CLIMB, PROC_TRAY_LAP_DROP, PROC_TRAY_LAP_DIP, PROC_TRAY_SEAM_BED, PROC_TRAY_SHIM_PITCH, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, PROC_TRAY_BRIDGE_LAP,
                           PROC_TRAY_SLOPE, SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R, SPRAY_BEAM_SAG_DRY, SPRAY_BEAM_SAG_WET,
                           SPRAY_BEAM_BENCH_RISE, tray_gutter_floor_z, tray_sheet_z, tray_rim_top_z)

# ── Palette ──────────────────────────────────────────────────────────────────
C_BG     = "white"
C_GRATE  = "#A0A0A8"
C_TRAY   = "#D8D8D0"
C_ALUM_FILL = "#C8D8E8"
C_BLUE   = "#2979B8"
C_HOSE   = "#6090C0"
C_FRAME  = "#1A1A1A"
C_WATER  = "#80C0E0"
C_WHEEL  = "#606060"
C_NYLON  = "#E8E0D0"
C_OPER   = "#555555"
# White backing for labels sitting on hatched/patterned surfaces (keeps them legible).
LBL_BG   = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0)

# ── Gantry carriage geometry (rev11 — Ø32 wheels, 1½in-square SS beam) ──
# The carriage rides the RAISED, Yd-sloped tray floor.  The detail/section
# sheets are cut at the near/low rim, so the LOCAL floor top sits at the low-corner
# height (PROC_TRAY_FLOOR_Z_LOW = 20mm on the shims); the wheel/axle/beam Z's are
# that floor + the floor-relative rises from tbs_constants.
WHEEL_DIA = SPRAY_BAR_WHEEL_DIA          # 32 (was 50)
WHEEL_WIDTH = SPRAY_BAR_WHEEL_W          # 20
N_WHEELS_PER_SIDE = SPRAY_BAR_WHEELS_PER_SIDE
WHEEL_SPACING_YD = SPRAY_BAR_WHEEL_SP    # 200
TRAY_FLOOR_Z = SPRAY_BAR_TRAY_FLOOR      # 1.5 — tray sheet thickness (16 ga)
FLOOR_LOCAL = PROC_TRAY_FLOOR_Z_LOW      # 20 — tray floor TOP at the near/low rim (raised on shims)

WHEEL_AXLE_Z = FLOOR_LOCAL + SPRAY_BAR_AXLE_RISE       # 36 — axle CL
BRACKET_DROP = SPRAY_BAR_BRACKET_DROP                  # 7
BEAM_Z_BOT = FLOOR_LOCAL + SPRAY_BAR_BEAM_BOT_RISE     # 29 — beam bottom
BEAM_Z_TOP = FLOOR_LOCAL + SPRAY_BAR_BEAM_TOP_RISE     # 67.1 — beam top
BEAM_W = SPRAY_BAR_BEAM_W                # 38.1 — beam footprint (Yd)
BEAM_H = SPRAY_BAR_BEAM_H                # 38.1 — beam height (Z) — 1½in square
BEAM_T = SPRAY_BAR_BEAM_T                # 1.575 (0.062in)
BEAM_BORE_W = BEAM_W - 2 * BEAM_T        # bore width
BEAM_BORE_H = BEAM_H - 2 * BEAM_T        # bore height
BEAM_BORE = BEAM_BORE_W                  # legacy alias
BEAM_SECT_LABEL = (f"{fmt_in(BEAM_W).removesuffix('in')}×{fmt_in(BEAM_H).removesuffix('in')}"
                   f"×{BEAM_T / 25.4:.3f}in 304-SS square")   # trade size of the purchased tube

# 3/4" LDPE irrigation poly pipe — SIDE-mounted on the beam's inboard face (no longer housed inside)
POLY_OD = SPRAY_BAR_POLY_OD              # 23.9
POLY_ID = SPRAY_BAR_POLY_ID              # 20.8
POLY_WALL = SPRAY_BAR_POLY_WALL
C_POLY = "#2A2A2A"
C_SS   = "#B8BCC4"                        # 304 stainless RHS fill (cooler than the old alu blue)
N_NOZZLES = SPRAY_BAR_N_NOZZLES   # 90° down-jets (tbs_constants: even count at 100mm pitch, inboard of the fold-back ends)
C_NOZZLE = "#3B7A3B"

# U-clamp dimensions
UC_T = 3
UC_GAP = 1
C_UCLAMP = "#D0D0D8"
C_TIE = "#1E1E1E"          # UV-black nylon manifold ties
C_BOLT = "#808088"
UC_FLARE = 12

GRATE_Z_BOT = WALKWAY_H - WALKWAY_GRATE_T
GRATE_Z_TOP = WALKWAY_H

BEAM_SPAN = SPRAY_BEAM_SPAN
WALL_T = 3

# Shared layout constants
POLE_X = (PROC_OPEN_X_L + PROC_OPEN_X_R) / 2
SLIT_WIDTH = SPRAY_BAR_SLIT_W
CARRIAGE_YD_CENTER = 220

TOTAL_SHEETS = 14

# ── Fab sheets 9–11 geometry (see draw_sheet9/10/11) ─────────────────────────
WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)   # faint witness line

# Sheet 10 — one carriage wing (plan: horizontal = Yd from the wing's inner (beam-side) edge, vertical = X from its
# outboard edge). All four wings are identical; every hole is whole/half mm from those two datum edges.
WG_L, WG_W, WG_T = SPRAY_CARRIAGE_WING_L, SPRAY_CARRIAGE_WING_W, SPRAY_CARRIAGE_PLATE_T
WG_T_IN = f"{SPRAY_CARRIAGE_PLATE_T / 25.4:.3f}in"   # a sheet gauge: decimal inch, not the nearest fraction
WG_WHY = WHEEL_SPACING_YD / 2 - SPRAY_CARRIAGE_WING_Y0      # 79 — wheel/slot CL from the inner edge (Yd)
WG_WHX = SPRAY_CARRIAGE_X_C - SPRAY_CARRIAGE_X0                # 31.5 — wheel/slot CL from the outboard edge (X)
WG_SADDLE = [(WG_WHY + k * SPRAY_CARRIAGE_SADDLE_DY, WG_WHX + j * SPRAY_CARRIAGE_SADDLE_DX)
             for k in (-1, 1) for j in (-1, 1)]             # (Yd, X) — 4 saddle-bolt holes
WG_CLAMP = [(SPRAY_CHEEK_WING_Y - SPRAY_CARRIAGE_WING_Y0, SPRAY_CHEEK_BOLT_EDGE + k * SPRAY_CHEEK_BOLT_XP)
            for k in (0, 1)]                                # (Yd, X) — 2 cheek-bolt holes


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Gantry Elevation
# X-Z section viewed from film plane (along Yd).
# Centered on beam centerline.  Shows walkway slit, pole, beam, BV-06.
# Horizontal scale 1:18, Vertical scale 1:4.5 (4× vert exaggeration)
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet1():
    fig = plt.figure(figsize=(10, 12))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.08, 0.05, 0.84, 0.91])
    ax.set_facecolor(C_BG)
    ax.set_aspect(4.0)
    ax.axis("off")

    pole_x = POLE_X
    CUT_X = int(pole_x) + 300
    X_LO = -100
    X_HI = CUT_X + 150
    Z_LO = -110
    PIPE_SKIP = 500
    HBREAK2_Z = 250
    Z_HI = 800
    HBREAK_Z = 600

    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)

    # ── Container floor ──────────────────────────────────────────────────
    ax.plot([X_LO, X_HI], [0, 0], color=C_OUT, lw=2.0, zorder=3)
    ax.add_patch(Rectangle((X_LO, -25), X_HI - X_LO, 25,
                 fc="#E0E0D8", ec=C_OUT, lw=0.8, hatch="...", zorder=1))

    # ── Container side wall (X=0 only; right side cut) ───────────────────
    wall_vis_t = WALL_T * 6
    ax.add_patch(Rectangle((0 - wall_vis_t / 2, Z_LO),
                 wall_vis_t, Z_HI - Z_LO,
                 fc=C_WALL, ec=C_OUT, lw=1.0, hatch="///", zorder=2))
    ax.text(wall_vis_t / 2 + 12, Z_HI - 30, "CONTAINER\nWALL (X=0)",
            ha="left", va="top", fontsize=4.5, color=C_DIM, **FONT)

    # ── Processing tray ──────────────────────────────────────────────────
    tray_x_l = PROC_TRAY_X_L
    tray_vis_r = CUT_X

    ax.add_patch(Rectangle((tray_x_l, 0),
                 tray_vis_r - tray_x_l, FLOOR_LOCAL - TRAY_FLOOR_Z,
                 fc="#E8E4D8", ec=C_OUT, lw=0.5, hatch="xxx", zorder=3.5))     # tapered HDPE shims (low corner)
    ax.add_patch(Rectangle((tray_x_l, FLOOR_LOCAL - TRAY_FLOOR_Z),
                 tray_vis_r - tray_x_l, TRAY_FLOOR_Z,
                 fc=C_TRAY, ec=C_OUT, lw=0.8, zorder=4))
    rim_w = 4
    ax.add_patch(Rectangle((tray_x_l - rim_w / 2, 0),
                 rim_w, PROC_TRAY_RIM,
                 fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=5))

    tray_lbl_x = (tray_x_l + pole_x) / 3
    leader(ax, tray_lbl_x, FLOOR_LOCAL - TRAY_FLOOR_Z / 2, tray_lbl_x + 60, Z_LO + 65,
           "PROCESSING TRAY (316/304 SS) ON TAPERED HDPE SHIMS", fs=5, color=C_DIM, font=FONT, zorder=10, lbl_bg=True)

    # ── Left walkway grating (X=280-580) ─────────────────────────────────
    wk_l = WALKWAY_LEFT_X
    wk_r = PROC_OPEN_X_L

    ax.add_patch(Rectangle((wk_l, GRATE_Z_BOT),
                 wk_r - wk_l, WALKWAY_GRATE_T,
                 fc=C_GRATE, ec=C_OUT, lw=1.2, zorder=8))
    ax.text((wk_l + wk_r) / 2, GRATE_Z_TOP + 5,
            "LEFT WK", ha="center", va="bottom",
            fontsize=4.5, color=C_GRATE, fontweight="bold", **FONT, zorder=10)

    # ── Near walkway slit at pole_x ──────────────────────────────────────
    slit_x_l = pole_x - SLIT_WIDTH / 2
    slit_x_r = pole_x + SLIT_WIDTH / 2

    nwk_grate_l = tray_x_l
    nwk_grate_r = CUT_X
    ax.add_patch(Rectangle((nwk_grate_l, GRATE_Z_BOT),
                 slit_x_l - nwk_grate_l, WALKWAY_GRATE_T,
                 fc=C_GRATE, ec=C_OUT, lw=0.5, alpha=0.35, zorder=7.5))
    ax.add_patch(Rectangle((slit_x_r, GRATE_Z_BOT),
                 nwk_grate_r - slit_x_r, WALKWAY_GRATE_T,
                 fc=C_GRATE, ec=C_OUT, lw=0.5, alpha=0.35, zorder=7.5))
    ax.add_patch(Rectangle((slit_x_l, GRATE_Z_BOT),
                 SLIT_WIDTH, WALKWAY_GRATE_T,
                 fc=C_BG, ec=C_FRAME, lw=1.0, zorder=8.5))
    leader(ax, pole_x, GRATE_Z_TOP + 3,
           pole_x - 590, GRATE_Z_TOP + 45,
           f"{fmt_mm(SLIT_WIDTH)} SLIT\n(NEAR WALKWAY\nAT POLE POSITION)",
           fs=5, color=C_FRAME, font=FONT, zorder=15)

    ax.text(pole_x - 500, GRATE_Z_BOT - 5,
            "NEAR WALKWAY (PROJECTED, Yd=0-300)",
            ha="center", va="top", fontsize=4.5, color=C_GRATE,
            style="italic", **FONT, zorder=10)

    # ── Beam / spray bar (left end to cut line) ──────────────────────────
    beam_x_l = SPRAY_BEAM_TUBE_X_L          # tube ends (flush with the carriages' outboard edge)
    beam_x_r = SPRAY_BEAM_TUBE_X_R
    beam_length = beam_x_r - beam_x_l
    beam_vis_r = CUT_X

    ax.add_patch(Rectangle((beam_x_l, BEAM_Z_BOT),
                 beam_vis_r - beam_x_l, BEAM_H,
                 fc=C_SS, ec=C_FRAME, lw=1.5, zorder=9))
    # SIDE-mounted poly manifold runs along the beam's inboard face — hidden behind
    # the beam in this elevation, so shown as a dashed line at beam mid-height.
    ax.plot([SPRAY_MANIFOLD_X_L, beam_vis_r], [BEAM_Z_BOT + BEAM_H / 2, BEAM_Z_BOT + BEAM_H / 2],
            color=C_POLY, lw=1.0, ls=(0, (5, 3)), alpha=0.8, zorder=9.3)

    ax.text((beam_x_l + pole_x) / 2, BEAM_Z_TOP + 8,
            f"{BEAM_SECT_LABEL} — {fmt_mm(beam_length)} LONG — SIDE 3/4\" LDPE MANIFOLD + {N_NOZZLES} NOZZLES",
            ha="center", va="bottom", fontsize=5.5, color=C_FRAME,
            fontweight="bold", **FONT, zorder=15)

    # Spray nozzles (irrigation 90° down-jet) at their true stations, inboard of the manifold's fold-back end
    for i in range(N_NOZZLES):
        nz_x = SPRAY_NOZZLE_X_L + i * SPRAY_BAR_NOZZLE_PITCH
        if nz_x > beam_vis_r - 10:
            break
        jet_cz = BEAM_Z_BOT + BEAM_H / 2                       # manifold CL; the jet is on its near (3 o'clock) side
        jet_tip = jet_cz - SPRAY_JET_DROP
        ax.add_patch(Rectangle((nz_x - SPRAY_NOZZLE_TIP_D / 2, jet_tip),
                     SPRAY_NOZZLE_TIP_D, SPRAY_JET_DROP + SPRAY_JET_NECK_D / 2,
                     fc=C_NOZZLE, ec=C_FRAME, lw=0.8, zorder=10))
        fan_w = 40
        fan_bot = FLOOR_LOCAL
        for dx, a_ in ((-fan_w / 2, 0.4), (fan_w / 2, 0.4), (0, 0.3)):
            ax.plot([nz_x, nz_x + dx], [jet_tip, fan_bot], color=C_WATER, lw=0.5, alpha=a_, zorder=10.5)

    # ── Break / cut line (zigzag at CUT_X) ───────────────────────────────
    zz_z_lo = Z_LO
    zz_z_hi = Z_HI - 150
    zz_amp = 20
    zz_n = 18
    zz_zs = np.linspace(zz_z_lo, zz_z_hi, zz_n * 2 + 1)
    zz_xs = [CUT_X + (zz_amp if i % 2 else -zz_amp) for i in range(len(zz_zs))]
    zz_xs[0] = CUT_X
    zz_xs[-1] = CUT_X
    ax.plot(zz_xs, list(zz_zs), color=C_FRAME, lw=1.5, zorder=25)
    ax.text(CUT_X + 40, Z_HI / 2, "CUT", ha="left", va="center",
            fontsize=6, color=C_DIM, rotation=90, **FONT, zorder=25)

    # ── Horizontal break line (zigzag at HBREAK_Z) ──────────────────────
    hzz_xs = np.linspace(X_LO, CUT_X, 41)
    hzz_zs = [HBREAK_Z + (8 if i % 2 else -8) for i in range(len(hzz_xs))]
    hzz_zs[0] = HBREAK_Z
    hzz_zs[-1] = HBREAK_Z
    ax.plot(list(hzz_xs), hzz_zs, color=C_FRAME, lw=1.5, zorder=25)
    ax.text(X_LO + 30, HBREAK_Z + 15, "CUT", ha="left", va="bottom",
            fontsize=6, color=C_DIM, **FONT, zorder=25)

    # ── Second horizontal break (pipe riser compression) ────────────────
    h2zz_xs = np.linspace(X_LO, CUT_X, 41)
    h2zz_zs = [HBREAK2_Z + (8 if i % 2 else -8) for i in range(len(h2zz_xs))]
    h2zz_zs[0] = HBREAK2_Z
    h2zz_zs[-1] = HBREAK2_Z
    ax.plot(list(h2zz_xs), h2zz_zs, color=C_FRAME, lw=1.5, zorder=25)
    ax.text(X_LO + 30, HBREAK2_Z + 15, "CUT", ha="left", va="bottom",
            fontsize=6, color=C_DIM, **FONT, zorder=25)

    # ── Pole through slit down to beam ───────────────────────────────────
    pole_top_z = GRATE_Z_TOP + 890 - PIPE_SKIP
    pole_bot_z = BEAM_Z_TOP + 5

    ax.plot([pole_x, pole_x], [pole_top_z, pole_bot_z],
            color="#8B6914", lw=2.5, zorder=10, solid_capstyle="round")
    ax.plot([pole_x, pole_x], [pole_top_z, pole_bot_z],
            color="#BFA040", lw=1.0, zorder=10.5)

    leader(ax, pole_x + 5, pole_top_z,
           pole_x - 375, pole_top_z + 30,
           "TELESCOPING POLE\n(THROUGH WALKWAY SLIT)",
           fs=4.5, color="#8B6914", font=FONT, zorder=15)

    # ── BV-06 on pinhole wall ────────────────────────────────────────────
    bv_z_real = BV06_Z
    bv_z = BV06_Z - PIPE_SKIP
    bv_size = 30
    pipe_w = 10

    wall_strip_w = 80
    ax.add_patch(Rectangle((BV05_X - wall_strip_w / 2, 0),
                 wall_strip_w, bv_z + bv_size,
                 fc=C_WALL, ec=C_OUT, lw=0.5, alpha=0.2,
                 hatch="///", zorder=10.5))

    for clamp_z in [GRATE_Z_TOP + 60, bv_z - 80]:
        clamp_w = pipe_w + 16
        ax.add_patch(Rectangle((BV05_X - clamp_w / 2, clamp_z - 4),
                     clamp_w, 8,
                     fc="#B0B0B8", ec=C_FRAME, lw=0.8, zorder=11.5))

    ax.add_patch(Rectangle((BV05_X - pipe_w / 2, 0),
                 pipe_w, bv_z,
                 fc=C_BLUE, ec=C_FRAME, lw=0.8, alpha=0.4, zorder=11))

    # BV-06 ball-valve symbol (bowtie inside white circle).
    # Axis aspect is 4.0 (1 X data-unit renders 4x wider than 1 Z data-unit), so
    # to make the symbol appear round/symmetric ON SCREEN every X extent is divided
    # by AR. The P&ID bowtie is drawn spread HORIZONTALLY on screen (the two
    # triangles meet tip-to-tip at center) so it reads as a ball valve regardless
    # of the vertical through-pipe.
    # This section axes has px-per-data X=0.285, Z=1.285 (≈1:4.5). To make the
    # P&ID bowtie read as a horizontal ball-valve symbol (not a thin vertical
    # lens) the data extents are sized from a target ON-SCREEN pixel size and
    # divided by those ratios. Drawn ABOVE the telescoping pole (zorder 12).
    PX_X, PX_Z = 0.2848, 1.2847             # px per data-unit on this axes
    CIRC_R_PX = 17.0                        # circle radius on screen (px)
    rx = CIRC_R_PX / PX_X                   # X data radius
    rz = CIRC_R_PX / PX_Z                   # Z data radius
    ax.add_patch(mpatches.Ellipse((BV05_X, bv_z), 2 * rx, 2 * rz,
                 fc="white", ec=C_FRAME, lw=1.5, zorder=14))
    # Horizontal bowtie: bases vertical at left/right circle edge, apexes meet
    # at the center.  Triangle half-extents sized in screen px then converted.
    _bx = (CIRC_R_PX * 0.92) / PX_X         # X data half-width (near circle edge)
    _bh = (CIRC_R_PX * 0.78) / PX_Z         # Z data half-height (base height)
    ax.add_patch(mpatches.Polygon([(BV05_X - _bx, bv_z - _bh),
                                   (BV05_X - _bx, bv_z + _bh),
                                   (BV05_X, bv_z)],
                                  fc=C_BLUE, ec=C_BLUE, zorder=15))
    ax.add_patch(mpatches.Polygon([(BV05_X + _bx, bv_z - _bh),
                                   (BV05_X + _bx, bv_z + _bh),
                                   (BV05_X, bv_z)],
                                  fc=C_BLUE, ec=C_BLUE, zorder=15))

    leader(ax, BV05_X - 30, bv_z + 35,
           BV05_X - 375, bv_z + 80,
           f"BV-06 @ Z={fmt_mm(round(bv_z_real))}\n(1/2\" BALL VALVE)\nWAIST HEIGHT",
           fs=5.5, color=C_BLUE, font=FONT, zorder=15)

    # ── Flex hose from BV-06 to beam center feed ─────────────────────────
    hose_start_x = BV05_X
    hose_start_z = bv_z - bv_size / 2
    hose_end_x = pole_x
    hose_end_z = BEAM_Z_TOP + 5

    n_pts = 100
    ht = np.linspace(0, 1, n_pts)
    P0 = np.array([hose_start_x, hose_start_z])
    P1 = np.array([hose_start_x + 80, hose_start_z - 120])
    P2 = np.array([hose_end_x - 80, hose_end_z + 80])
    P3 = np.array([hose_end_x, hose_end_z])
    hose_xs = (1-ht)**3*P0[0] + 3*(1-ht)**2*ht*P1[0] + 3*(1-ht)*ht**2*P2[0] + ht**3*P3[0]
    hose_zs = (1-ht)**3*P0[1] + 3*(1-ht)**2*ht*P1[1] + 3*(1-ht)*ht**2*P2[1] + ht**3*P3[1]
    envelope = np.clip(np.minimum(ht, 1 - ht) * 4, 0, 1)
    hose_zs += 3.0 * np.sin(np.linspace(0, 14 * np.pi, n_pts)) * envelope

    ax.plot(hose_xs, hose_zs, color=C_HOSE, lw=2.0, alpha=0.7, zorder=11)

    ax.text(pole_x + 25, bv_z - 60,
            "1/2\" FLEX HOSE\n-> CENTER FEED\n(4m COILED)",
            ha="left", va="top", fontsize=4.5, color=C_HOSE, **FONT, zorder=15)

    # ── Single center-feed inlet (½" barbed tee) into the manifold center ──
    # The ¾" manifold is over-bored for the 3.5 GPM flow, so pressure is uniform
    # end-to-end from one central feed — no distribution manifold / feed-tube fan.
    ax.add_patch(Circle((pole_x, BEAM_Z_TOP), 5,
                 fc="#3B7A3B", ec=C_FRAME, lw=0.6, zorder=12))
    leader(ax, pole_x, BEAM_Z_TOP + 6,
           pole_x + 40, GRATE_Z_BOT - 10,
           "SINGLE CENTER\nFEED (TEE +\n1/2in ELBOW)",
           fs=4.5, color="#3B7A3B", font=FONT, zorder=15)

    # ── Centerline through beam and slit ─────────────────────────────────
    ax.plot([pole_x, pole_x], [Z_LO, Z_HI - 200],
            color=C_CL, lw=0.8, ls=(0, (10, 4, 2, 4)), zorder=1.5)
    ax.text(pole_x - 1, Z_LO - 3, "CL BEAM CENTER",
            ha="center", va="top", fontsize=4.5, color=C_CL, **FONT, zorder=2)

    # ── Dimensions ───────────────────────────────────────────────────────
    draw_dim_h(ax, beam_x_l, beam_vis_r, Z_LO + 30,
               f"{fmt_mm(beam_length)} BEAM (CONTINUES →)", fs=5, font=FONT, above=False, lbl_bg=True)

    draw_dim_v(ax, beam_x_l - 150, 0, GRATE_Z_TOP,
               f"{fmt_mm(WALKWAY_H)} DECK", fs=5, font=FONT)

    draw_dim_v(ax, CUT_X + 60, FLOOR_LOCAL, BEAM_Z_BOT, "", fs=4.5, font=FONT, right=True)
    ax.text(CUT_X + 75, (FLOOR_LOCAL + BEAM_Z_BOT) / 2, f"{fmt_mm(BEAM_Z_BOT - FLOOR_LOCAL)}\nBEAM CLR",
            ha="left", va="center", fontsize=4.5, color=C_DIM, **FONT, zorder=15)

    draw_dim_v(ax, BV05_X - 60, 0, bv_z,
               f"{fmt_mm(round(bv_z_real))} BV-06", fs=4.5, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────
    notes = [
        "GANTRY ELEVATION — SECTION THROUGH NEAR WALKWAY:",
        f"1. {BEAM_SECT_LABEL} beam, {fmt_mm(SPRAY_BEAM_TUBE_L)} long, open ends flush with the carriages. 3/4\" LDPE poly SIDE-mounted.",
        f"2. {fmt_mm(SLIT_WIDTH)} slit in walkway at beam center X for pole passage.",
        "3. BV-06 on pinhole wall above the BV-05 selector, 150mm toward the EP of the pinhole centerline, waist height → flex hose → single center feed into the side poly manifold.",
        f"4. {N_NOZZLES}× 90° down-jets side-tapped into the poly, spray down-and-in.",
    ]
    draw_notes(ax, notes, X_LO + 155, 520, spacing=14, fs=7, font=FONT, width=1500, wrap=68)

    # ── Person silhouette (with break) ─────────────────────────────────
    PERSON_H = 1780
    HEAD_R = 80
    oper_x = pole_x - 650
    P_FOOT = GRATE_Z_TOP
    # Body below break
    ax.plot([oper_x, oper_x], [P_FOOT, HBREAK_Z - 10],
            color="#2060A0", lw=3.0, zorder=13, solid_capstyle="round")
    # Head + shoulders above break
    head_z = HBREAK_Z + 70
    ax.plot([oper_x, oper_x], [HBREAK_Z + 15, head_z],
            color="#2060A0", lw=3.0, zorder=13, solid_capstyle="round")
    ax.scatter([oper_x], [head_z],
               s=1800, c="#70A8D8", edgecolors="#1A4D80", linewidths=1.0, zorder=14)
    ax.text(oper_x - 30, (P_FOOT + HBREAK_Z) / 2,
            f"{fmt_mm(PERSON_H)}\noperator\n(shoes)",
            ha="right", va="center", fontsize=5, color="#1A4D80", **FONT, zorder=15)

    view_ctr_x = (X_LO + X_HI) / 2
    ax.text(view_ctr_x, Z_HI - 5,
            "GANTRY ELEVATION — VIEW FROM FILM PLANE",
            ha="center", va="top", fontsize=9, color=C_FRAME,
            fontweight="bold", **FONT, zorder=15)
    ax.text(view_ctr_x, Z_HI - 22,
            "(AXES IN mm — 4× VERT EXAG — SECTION THROUGH NEAR WALKWAY)",
            ha="center", va="top", fontsize=5, color=C_DIM,
            **FONT, zorder=15)

    # ── Walkway support risers ───────────────────────────────────────────
    riser_w = 6
    for rx in [wk_l + 30, wk_l + 150, wk_r - 30]:
        ax.add_patch(Rectangle((rx - riser_w / 2, TRAY_FLOOR_Z),
                     riser_w, GRATE_Z_BOT - TRAY_FLOOR_Z,
                     fc="#B0B0B8", ec=C_FRAME, lw=0.5, zorder=7))

    # ── Simplified beam end + carriage indicator ─────────────────────────
    carriage_cx = SPRAY_BEAM_X_L + SPRAY_CARRIAGE_X_C
    ax.scatter([carriage_cx], [FLOOR_LOCAL],
               s=250, c=C_NYLON, edgecolors=C_WHEEL, linewidths=1.5,
               marker='v', zorder=10.5)
    ax.plot([carriage_cx, carriage_cx], [FLOOR_LOCAL, BEAM_Z_BOT],
            color=C_FRAME, lw=1.0, ls="--", zorder=10)
    leader(ax, carriage_cx + 10, FLOOR_LOCAL - 3,
           carriage_cx + 40, Z_LO + 65,
           "CARRIAGE\n(SEE CROSS SECTION)",
           fs=5, color=C_WHEEL, font=FONT, zorder=15)

    # ── Detail A callout ─────────────────────────────────────────────────
    callout_cx = beam_x_l + 40
    callout_cz = (FLOOR_LOCAL + BEAM_Z_TOP) / 2
    ax.add_patch(mpatches.Ellipse((callout_cx, callout_cz), 300, 90,
                 fc="none", ec="#CC0000", lw=1.5, ls="--", zorder=20))
    ax.text(callout_cx, BEAM_Z_TOP + 30,
            "DETAIL A", ha="center", va="bottom", fontsize=7, color="#CC0000",
            fontweight="bold", **FONT, zorder=20, bbox=LBL_BG)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.04])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="GANTRY ELEVATION — X-Z SECTION FROM FILM PLANE",
                scale_note="AXES IN mm — 4× VERTICAL EXAGGERATION",
                height=0.7)

    _save(fig, "spray-bar-sheet1")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Cross Section: Beam Assembly
# Yd-Z composite cross section looking along X.
# Uniform 1:1 scale.  Carriage, beam, ball joint, arm tube.
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet2():
    fig = plt.figure(figsize=(18, 12))
    fig.patch.set_facecolor(C_BG)
    ax2 = fig.add_axes([0.05, 0.08, 0.90, 0.88])
    ax2.set_facecolor(C_BG)
    ax2.set_aspect("equal")
    ax2.axis("off")

    wheel1_yd = CARRIAGE_YD_CENTER - WHEEL_SPACING_YD / 2
    wheel2_yd = CARRIAGE_YD_CENTER + WHEEL_SPACING_YD / 2

    C_YD_LO = -60
    C_YD_HI = 420
    # C_Z_LO dropped so the bottom notes block (a border PATCH, which matplotlib clips to the axes) sits
    # inside the axes instead of being cut at Z=-30 (only its top edge drew, text overflowed below).
    C_Z_LO  = -75
    C_Z_HI  = 210

    ax2.set_xlim(C_YD_LO, C_YD_HI)
    ax2.set_ylim(C_Z_LO, C_Z_HI)

    ax2.text((C_YD_LO + C_YD_HI) / 2, C_Z_HI - 3,
             "CROSS SECTION — BEAM ASSEMBLY",
             ha="center", va="top", fontsize=9, color=C_FRAME,
             fontweight="bold", **FONT, zorder=15)
    ax2.text((C_YD_LO + C_YD_HI) / 2, C_Z_HI - 15,
             "(COMPOSITE — LOOKING ALONG X — AXES IN mm)",
             ha="center", va="top", fontsize=5, color=C_DIM,
             **FONT, zorder=15)

    _bbox_cs = dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.85)

    # ── Container pinhole wall (Yd=0) ────────────────────────────────────
    wall_w = 40
    ax2.add_patch(Rectangle((-wall_w, C_Z_LO), wall_w, C_Z_HI - C_Z_LO,
                  fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    ax2.plot([0, 0], [C_Z_LO, C_Z_HI], color=C_OUT, lw=2.0, zorder=3)

    # ── Container floor ──────────────────────────────────────────────────
    ax2.plot([C_YD_LO, C_YD_HI], [0, 0], color=C_OUT, lw=2.0, zorder=3)
    ax2.add_patch(Rectangle((C_YD_LO, -20), C_YD_HI - C_YD_LO, 20,
                  fc="#E0E0D8", ec=C_OUT, lw=0.8, hatch="...", zorder=1))

    # ── Processing tray — formed 316/304-SS pan (3 bolted panels, rims up-bent), on a tapered shim ramp ──
    #   The drainage slope IS the pan tilt (rim tilts with it) — it is NOT an internal fall built up inside the tray.
    tray_yd_start = PROC_TRAY_YD_NEAR
    shim_top = FLOOR_LOCAL - TRAY_FLOOR_Z                # 18 — shim stack top (pan base sits on it)
    ax2.add_patch(Rectangle((tray_yd_start, 0),
                  C_YD_HI - tray_yd_start, shim_top,
                  fc="#E6E0D2", ec=C_OUT, lw=0.6, hatch="xxx", zorder=3))
    # pan: base sheet + up-bent rim sitting ON the shim ramp
    ax2.add_patch(Rectangle((tray_yd_start, shim_top),
                  C_YD_HI - tray_yd_start, TRAY_FLOOR_Z,
                  fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=4))
    ax2.add_patch(Rectangle((tray_yd_start - 3, shim_top), 6, FLOOR_LOCAL + PROC_TRAY_RIM - shim_top,
                  fc=C_TRAY, ec=C_OUT, lw=1.2, zorder=5))
    ax2.text(366, FLOOR_LOCAL + PROC_TRAY_RIM + 4,
             "FORMED 316/304-SS PAN (rims up-bent, dog-ear corners)\n— set on the tapered shim ramp",
             ha="center", va="bottom",
             fontsize=6, color=C_DIM, style="italic", **FONT, zorder=10)
    leader(ax2, (tray_yd_start + C_YD_HI) / 2, shim_top / 2,
           (tray_yd_start + C_YD_HI) / 2 + 20, shim_top / 2 - 22,
           f"TAPERED HDPE SHIM RAMP\n(tilts the whole pan · Yd-only 1:{round(1 / PROC_TRAY_SLOPE)})",
           fs=5.2, color=C_DIM, font=FONT, zorder=15, bbox=LBL_BG)

    # ── Near walkway grating (Yd=0-300) ──────────────────────────────────
    wk_yd_l = 0
    wk_yd_r = WALKWAY_W

    ax2.add_patch(Rectangle((wk_yd_l, GRATE_Z_BOT),
                  wk_yd_r - wk_yd_l, WALKWAY_GRATE_T,
                  fc=C_GRATE, ec=C_OUT, lw=0.8, alpha=0.20, zorder=10))
    for frac in np.linspace(0.08, 0.92, 8):
        mesh_yd = wk_yd_l + (wk_yd_r - wk_yd_l) * frac
        ax2.plot([mesh_yd, mesh_yd], [GRATE_Z_BOT, GRATE_Z_TOP],
                 color="#888888", lw=0.3, alpha=0.25, zorder=10)
    ax2.text((wk_yd_l + wk_yd_r) / 2, GRATE_Z_TOP - 15,
             "NEAR WALKWAY (PROJECTED)", ha="center", va="bottom",
             fontsize=6, color=C_GRATE, style="italic", **FONT, zorder=10)

    # Walkway support bracket (ghost)
    brk_depth_r = 60
    ax2.plot([0, 0], [GRATE_Z_BOT - brk_depth_r, GRATE_Z_BOT],
             color=C_FRAME, lw=0.8, alpha=0.25, zorder=5)
    ax2.plot([0, wk_yd_r], [GRATE_Z_BOT, GRATE_Z_BOT],
             color=C_FRAME, lw=0.6, alpha=0.25, zorder=5)
    ax2.plot([0, wk_yd_r], [GRATE_Z_BOT - brk_depth_r, GRATE_Z_BOT],
             color=C_FRAME, lw=0.5, ls="--", alpha=0.25, zorder=5)

    # ── Wheels (2× acetal) ────────────────────────────────────────────
    for w_yd in [wheel1_yd, wheel2_yd]:
        ax2.add_patch(Circle((w_yd, WHEEL_AXLE_Z), WHEEL_DIA / 2,
                     fc=C_NYLON, ec=C_WHEEL, lw=2.0, zorder=6))
        ax2.plot([w_yd - WHEEL_WIDTH / 2, w_yd + WHEEL_WIDTH / 2],
                 [FLOOR_LOCAL, FLOOR_LOCAL],
                 color=C_WHEEL, lw=2.0, zorder=5)

    # ── Axle pin (Ø10, runs along X through the wheel bore — seen end-on) ──
    axle_r = SPRAY_CARRIAGE_AXLE_D / 2
    for w_yd in [wheel1_yd, wheel2_yd]:
        ax2.add_patch(Circle((w_yd, WHEEL_AXLE_Z), axle_r, fc="#D0D0D8", ec=C_FRAME, lw=0.8, zorder=7.2))

    leader(ax2, wheel2_yd + axle_r * 0.7, WHEEL_AXLE_Z - axle_r * 0.7,
           wheel2_yd + WHEEL_DIA / 2 + 25, WHEEL_AXLE_Z - 5,
           f"{fmt_dia(SPRAY_CARRIAGE_AXLE_D)} SS\nAXLE PIN",
           fs=6, color=C_DIM, font=FONT, zorder=15, bbox=LBL_BG)

    # ACETAL WHEEL + SADDLE CLAMP (below) both label the left wheel (detail C); flow their
    # text LEFT into the open floor zone and stack them clear of each other — the raised-tray
    # shim crosshatch (starts Yd=PROC_TRAY_YD_NEAR) now reaches under the wheel, so on-hatch
    # labels get a white backing (LBL_BG).
    leader(ax2, wheel1_yd - WHEEL_DIA * 0.15, WHEEL_AXLE_Z + 12,
           wheel1_yd - WHEEL_DIA * 0.3, WHEEL_AXLE_Z + WHEEL_DIA,
           f"{fmt_dia(WHEEL_DIA)}\nACETAL WHEEL",
           fs=6, color=C_WHEEL, ha="right", font=FONT, zorder=15)

    # ── Carriage wings: one each side of the beam, sitting ON the axle top; this section is cut through the
    #    wheel CL, so each wing shows either side of its wheel slot ──
    brk_t_c = SPRAY_CARRIAGE_PLATE_T
    plate_bot_z = FLOOR_LOCAL + SPRAY_CARRIAGE_PLATE_RISE
    plate_top_z = plate_bot_z + brk_t_c
    plate_cz = (plate_bot_z + plate_top_z) / 2

    c_beam_l = CARRIAGE_YD_CENTER - BEAM_W / 2
    c_beam_r = CARRIAGE_YD_CENTER + BEAM_W / 2
    wing_in, wing_out = SPRAY_CARRIAGE_WING_Y0, SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L
    slot_half = SPRAY_CARRIAGE_SLOT_L / 2
    plate_yd_l = CARRIAGE_YD_CENTER - wing_out
    plate_yd_r = CARRIAGE_YD_CENTER + wing_out
    for sgn in (-1, 1):
        w_yd = CARRIAGE_YD_CENTER + sgn * WHEEL_SPACING_YD / 2
        for y_a, y_b in ((CARRIAGE_YD_CENTER + sgn * wing_in, w_yd - sgn * slot_half),
                         (w_yd + sgn * slot_half, CARRIAGE_YD_CENTER + sgn * wing_out)):
            ax2.add_patch(Rectangle((min(y_a, y_b), plate_bot_z), abs(y_b - y_a), brk_t_c,
                          fc=C_ALUM_FILL, ec=C_FRAME, lw=1.5, zorder=7))

    leader(ax2, plate_yd_r, plate_cz,
           plate_yd_r + 15, plate_cz + 5,
           f"CARRIAGE WING ×{SPRAY_CARRIAGE_WINGS}\n({WG_T_IN} AL, WHEEL SLOT)",
           fs=6, color=C_FRAME, font=FONT, zorder=15)

    # ── Axle saddles: a formed 304 strap each side of the wheel cradles the axle under the wing; two M6 bolts
    #    straddle the axle, head under the foot, nyloc on the wing top ──
    sad_t = SPRAY_CARRIAGE_STRAP_T
    sad_ro = SPRAY_CARRIAGE_STRAP_RI + sad_t
    shank_r = SPRAY_CARRIAGE_BOLT_D / 2
    foot_z = plate_bot_z - sad_t
    for w_yd in [wheel1_yd, wheel2_yd]:
        ax2.add_patch(Polygon(spray_saddle_profile(w_yd, WHEEL_AXLE_Z, plate_bot_z), closed=True,
                              fc=C_UCLAMP, ec=C_FRAME, lw=0.9, zorder=7.1))
        for sign in [-1, 1]:
            bolt_yd = w_yd + sign * SPRAY_CARRIAGE_SADDLE_DY
            ax2.add_patch(Rectangle((bolt_yd - shank_r, foot_z), 2 * shank_r,
                          SPRAY_CARRIAGE_BOLT_L, fc=C_BOLT, ec=C_FRAME, lw=0.4, zorder=11))
            ax2.add_patch(Rectangle((bolt_yd - SPRAY_CARRIAGE_NUT_AF / 2, foot_z - SPRAY_CARRIAGE_HEAD_H),
                          SPRAY_CARRIAGE_NUT_AF, SPRAY_CARRIAGE_HEAD_H, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))
            ax2.add_patch(Rectangle((bolt_yd - SPRAY_CARRIAGE_NUT_AF / 2, plate_top_z), SPRAY_CARRIAGE_NUT_AF,
                          SPRAY_CARRIAGE_NUT_H, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))

    leader(ax2, wheel1_yd - sad_ro, WHEEL_AXLE_Z - sad_t,
           wheel1_yd - 50, WHEEL_AXLE_Z - 18,
           f"SS AXLE SADDLE\n(M6×{fmt_num(SPRAY_CARRIAGE_BOLT_L)} UP, NYLOC ON TOP)",
           fs=6, color=C_BOLT, ha="right", font=FONT, zorder=15)

    # ── Beam cross-section: 1½in-square 304-SS with SIDE-mounted poly manifold ──
    ax2.add_patch(Rectangle((c_beam_l, BEAM_Z_BOT), BEAM_W, BEAM_H,
                  fc=C_SS, ec=C_FRAME, lw=2.5, zorder=8))
    ax2.add_patch(Rectangle((CARRIAGE_YD_CENTER - BEAM_BORE_W / 2, BEAM_Z_BOT + BEAM_T),
                  BEAM_BORE_W, BEAM_BORE_H,
                  fc=C_BG, ec=C_FRAME, lw=0.8, zorder=8.5))

    # 3/4" LDPE poly manifold clipped to the beam's INBOARD (tray-side, +Yd) face
    poly_cy = c_beam_r + POLY_OD / 2
    pipe_cz = BEAM_Z_BOT + BEAM_H / 2
    ax2.add_patch(Circle((poly_cy, pipe_cz), POLY_OD / 2,
                 fc=C_POLY, ec=C_FRAME, lw=1.0, alpha=0.8, zorder=8.7))
    ax2.add_patch(Circle((poly_cy, pipe_cz), POLY_ID / 2,
                 fc=C_WATER, ec=C_FRAME, lw=0.5, alpha=0.5, zorder=8.8))
    # nylon cable tie round beam + manifold (seen beyond the section, at the nearest tie station)
    ax2.add_patch(Polygon(spray_tie_loop(CARRIAGE_YD_CENTER, BEAM_Z_BOT, SPRAY_MANIFOLD_TIE_T / 2), closed=True,
                          fill=False, ec=C_TIE, lw=1.6, zorder=8.9))
    ax2.add_patch(Rectangle((c_beam_l - SPRAY_MANIFOLD_TIE_T - 5, BEAM_Z_BOT + BEAM_H / 2 - 4), 5, 8,
                            fc=C_TIE, ec=C_FRAME, lw=0.5, zorder=8.95))
    leader(ax2, poly_cy + POLY_OD / 2, pipe_cz, poly_cy + 34, pipe_cz + 18,
           '3/4" LDPE POLY MANIFOLD\n(SIDE-MOUNTED)',
           fs=5.5, color=C_POLY, font=FONT, zorder=15)

    leader(ax2, c_beam_r - BEAM_T, BEAM_Z_TOP - BEAM_H / 4, c_beam_r + 18, BEAM_Z_TOP + 16,
           BEAM_SECT_LABEL, fs=6, color=C_FRAME, font=FONT, zorder=15)

    # ── Cheeks (section at the cheek bolts): a 304 angle per wing — vertical leg on the beam face, through-bolted
    #    across the hollow beam over a crush tube; horizontal leg on the wing top, bolted down through it (nyloc
    #    under the wing). Nothing under the beam. The manifold beyond stops short of the carriage. ──────────────
    ch_t, ch_leg = SPRAY_CHEEK_T, SPRAY_CHEEK_LEG
    ch_z0 = FLOOR_LOCAL + SPRAY_CHEEK_Z0
    tb_z = FLOOR_LOCAL + SPRAY_CHEEK_BOLT_RISE
    g2 = SPRAY_CHEEK_GRIP / 2
    for sign in (-1, 1):
        face = CARRIAGE_YD_CENTER + sign * BEAM_W / 2
        ax2.add_patch(Rectangle((min(face, face + sign * ch_t), ch_z0), ch_t, ch_leg,
                      fc=C_UCLAMP, ec=C_FRAME, lw=1.0, zorder=10))
        ax2.add_patch(Rectangle((min(face, face + sign * ch_leg), ch_z0), ch_leg, ch_t,
                      fc=C_UCLAMP, ec=C_FRAME, lw=1.0, zorder=10))
        wb_y = CARRIAGE_YD_CENTER + sign * SPRAY_CHEEK_WING_Y
        ax2.add_patch(Rectangle((wb_y - SPRAY_CHEEK_BOLT_D / 2, plate_bot_z),
                      SPRAY_CHEEK_BOLT_D, SPRAY_CHEEK_WING_BOLT_L, fc=C_BOLT, ec=C_FRAME, lw=0.4, zorder=11))
        ax2.add_patch(Polygon([(wb_y - SPRAY_M5_FH_HEAD_D / 2, plate_bot_z), (wb_y + SPRAY_M5_FH_HEAD_D / 2, plate_bot_z),
                               (wb_y + SPRAY_CHEEK_BOLT_D / 2, plate_bot_z + SPRAY_M5_FH_HEAD_H), (wb_y - SPRAY_CHEEK_BOLT_D / 2, plate_bot_z + SPRAY_M5_FH_HEAD_H)],
                      closed=True, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))                                   # flat head, csk flush in the wing
        ax2.add_patch(Rectangle((wb_y - SPRAY_M5_AF / 2, ch_z0 + ch_t), SPRAY_M5_AF,
                      SPRAY_M5_NYLOC_H, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))
    ax2.add_patch(Rectangle((CARRIAGE_YD_CENTER - SPRAY_CRUSH_TUBE_L / 2, tb_z - SPRAY_CRUSH_TUBE_OD / 2),
                  SPRAY_CRUSH_TUBE_L, SPRAY_CRUSH_TUBE_OD, fc="#D8D8DE", ec=C_FRAME, lw=0.6, zorder=9))
    ax2.add_patch(Rectangle((CARRIAGE_YD_CENTER - g2, tb_z - SPRAY_CHEEK_BOLT_D / 2), SPRAY_CHEEK_BOLT_L,
                  SPRAY_CHEEK_BOLT_D, fc=C_BOLT, ec=C_FRAME, lw=0.4, zorder=11))
    ax2.add_patch(Rectangle((CARRIAGE_YD_CENTER - g2 - SPRAY_M5_HEAD_H, tb_z - SPRAY_M5_AF / 2), SPRAY_M5_HEAD_H,
                  SPRAY_M5_AF, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))
    ax2.add_patch(Rectangle((CARRIAGE_YD_CENTER + g2, tb_z - SPRAY_M5_AF / 2), SPRAY_M5_NYLOC_H, SPRAY_M5_AF,
                  fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=11))

    leader(ax2, CARRIAGE_YD_CENTER - g2 - SPRAY_M5_HEAD_H, tb_z, CARRIAGE_YD_CENTER - 62, tb_z + 19,
           f"M5×{SPRAY_CHEEK_BOLT_L} THROUGH-BOLT + NYLOC\n(304 CRUSH TUBE INSIDE)",
           fs=4.5, color=C_BOLT, ha="right", font=FONT, zorder=15, relpos=(1, 0.5))
    leader(ax2, CARRIAGE_YD_CENTER - BEAM_W / 2 - ch_t / 2, ch_z0 + ch_leg * 0.4, CARRIAGE_YD_CENTER - 62, tb_z + 11,
           f"304 ANGLE CHEEK {fmt_in(ch_leg)}×{fmt_in(ch_leg)}×{fmt_in(ch_t)}\n(EACH SIDE, SHEET 12)",
           fs=4.5, color=C_BOLT, ha="right", font=FONT, zorder=15, relpos=(1, 0.5))
    leader(ax2, CARRIAGE_YD_CENTER - SPRAY_CHEEK_WING_Y, plate_bot_z, CARRIAGE_YD_CENTER - 4,
           FLOOR_LOCAL + 7, f"M5×{SPRAY_CHEEK_WING_BOLT_L} FLAT HEAD CHEEK → WING\n(CSK FLUSH UNDER, NYLOC ON TOP)",
           fs=4.5, color=C_BOLT, ha="center", font=FONT, zorder=15, lbl_bg=True)

    # 90° down-jet: barbs into the SIDE poly manifold and sprays DOWN-AND-IN over
    #   the tray (no vertical cost — the reason side-mounting lets the beam sit low).
    nz_barb_y = poly_cy + POLY_OD / 2
    ax2.add_patch(Rectangle((nz_barb_y, pipe_cz - SPRAY_JET_NECK_D / 2), SPRAY_JET_NECK_L, SPRAY_JET_NECK_D,
                  fc=C_NOZZLE, ec=C_FRAME, lw=0.5, zorder=9))
    nz_body_y = nz_barb_y + SPRAY_JET_NECK_L
    nz_tip_z = pipe_cz - SPRAY_JET_DROP          # orifice, pointing down
    ax2.add_patch(Rectangle((nz_body_y, nz_tip_z), SPRAY_JET_BODY_W, pipe_cz + SPRAY_JET_NECK_D / 2 - nz_tip_z,
                  fc=C_NOZZLE, ec=C_FRAME, lw=1.0, zorder=9.2))
    # 90° down-jet spray shown as a symmetric 45°-half (=90° full) fan triangle: apex at the nozzle tip, base
    # on the tray floor — three blue lines (the two fan edges + the wetted base line).
    spray_apex_x = nz_body_y + SPRAY_JET_BODY_W / 2
    spray_base_z = FLOOR_LOCAL
    spray_half = (nz_tip_z - spray_base_z) * np.tan(np.radians(22.5))   # 45° included angle
    spray_lx, spray_rx = spray_apex_x - spray_half, spray_apex_x + spray_half
    for _ex in (spray_lx, spray_rx):                                    # two fan edges
        ax2.plot([spray_apex_x, _ex], [nz_tip_z, spray_base_z],
                 color=C_WATER, lw=1.1, alpha=0.75, zorder=9.3)
    ax2.plot([spray_lx, spray_rx], [spray_base_z, spray_base_z],        # wetted base line
             color=C_WATER, lw=1.1, alpha=0.75, zorder=9.3)
    fan_lbl_z = nz_tip_z - (nz_tip_z - spray_base_z) / 4
    leader(ax2, spray_apex_x + spray_half / 4, fan_lbl_z,
           spray_rx + 6, fan_lbl_z,
           "45° SPRAY\nFAN",
           fs=4.5, color=C_BLUE, font=FONT, zorder=15)
    leader(ax2, nz_barb_y + 2, pipe_cz, nz_barb_y + 15, pipe_cz + 5,
           f"90° DOWN-JET ×{N_NOZZLES}\n(SIDE-TAP BARB)",
           fs=4.5, color=C_NOZZLE, font=FONT, zorder=15, lbl_bg=True)

    # ── Detail C callout ─────────────────────────────────────────────────
    ax2.add_patch(Circle((wheel1_yd, WHEEL_AXLE_Z), WHEEL_DIA / 2 + 8,
                 fc="none", ec="#008800", lw=1.5, ls="--", zorder=20))
    ax2.text(wheel1_yd, WHEEL_AXLE_Z + WHEEL_DIA / 2 + 10,
             "C", ha="center", va="bottom", fontsize=9, color="#008800",
             fontweight="bold", **FONT, zorder=20)

    # ── Ball joint on beam top: igus igubal GFSM-10-AG-ES flange bearing (M10 stainless ball stud) ──
    from tbs_constants import (SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_HOLE_PITCH, SPRAY_JOINT_H,
                               SPRAY_JOINT_STUD_D, SPRAY_JOINT_DOME_D, SPRAY_JOINT_BALL_Z)
    BALL_DIA = 16
    STUD_DIA = SPRAY_JOINT_STUD_D
    STUD_EXT = 20
    C_JOINT = "#3A3A40"                                   # igumid G housing (black polymer)

    bj_yd = CARRIAGE_YD_CENTER
    flange_bot_z = BEAM_Z_TOP
    ball_ctr_z = flange_bot_z + SPRAY_JOINT_BALL_Z
    socket_bot_z = flange_bot_z + SPRAY_JOINT_FLANGE_T
    socket_top_z = ball_ctr_z + BALL_DIA / 2 + 2
    stud_top_z = flange_bot_z + SPRAY_JOINT_H

    ax2.add_patch(Rectangle((bj_yd - SPRAY_JOINT_FLANGE / 2, flange_bot_z),
                  SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T,
                  fc=C_JOINT, ec=C_FRAME, lw=1.2, zorder=7))

    # Flange fastened with #10 self-drilling screws into the beam top wall (no internal access for nuts)
    for scr_yd in (bj_yd - SPRAY_JOINT_HOLE_PITCH / 2, bj_yd + SPRAY_JOINT_HOLE_PITCH / 2):
        ax2.add_patch(Rectangle((scr_yd - 1.6, BEAM_Z_TOP - BEAM_T), 3.2,
                      SPRAY_JOINT_FLANGE_T + BEAM_T, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=8))
        ax2.add_patch(Rectangle((scr_yd - 3, BEAM_Z_TOP + SPRAY_JOINT_FLANGE_T), 6, 2.5,
                      fc=C_BOLT, ec=C_FRAME, lw=0.6, zorder=9))

    # Housing dome around the ball
    ax2.add_patch(Rectangle((bj_yd - SPRAY_JOINT_DOME_D / 2, socket_bot_z),
                  SPRAY_JOINT_DOME_D, socket_top_z - socket_bot_z,
                  fc=C_JOINT, ec=C_FRAME, lw=1.5, hatch="///", zorder=6))
    bore_r = BALL_DIA / 2 + 1
    ax2.add_patch(Circle((bj_yd, ball_ctr_z), bore_r,
                 fc=C_BG, ec=C_FRAME, lw=0.5, zorder=6.5))

    # Ball
    ax2.add_patch(Circle((bj_yd, ball_ctr_z), BALL_DIA / 2,
                 fc="#E0D8C0", ec=C_FRAME, lw=1.5, zorder=7))

    # Stud (M10 × 16 thread at the tip)
    ax2.add_patch(Rectangle((bj_yd - STUD_DIA / 2, ball_ctr_z),
                  STUD_DIA, stud_top_z - ball_ctr_z,
                  fc="#D0C8B0", ec=C_FRAME, lw=1.0, zorder=7.5))

    # ── Round tube arm ───────────────────────────────────────────────────
    ARM_OD = 25.4
    ARM_WALL = 1.65
    ARM_ID = ARM_OD - 2 * ARM_WALL
    arm_base_z_bj = stud_top_z - STUD_EXT + 2
    arm_top_z_bj = arm_base_z_bj + 80

    ax2.add_patch(Rectangle((bj_yd - ARM_OD / 2, arm_base_z_bj),
                  ARM_OD, arm_top_z_bj - arm_base_z_bj,
                  fc=C_ALUM_FILL, ec=C_FRAME, lw=1.5, zorder=8))
    ax2.add_patch(Rectangle((bj_yd - ARM_ID / 2, arm_base_z_bj),
                  ARM_ID, stud_top_z - arm_base_z_bj,
                  fc="#D0C8B0", ec="none", zorder=8.3))
    ax2.add_patch(Rectangle((bj_yd - ARM_ID / 2, stud_top_z),
                  ARM_ID, arm_top_z_bj - stud_top_z,
                  fc=C_BG, ec=C_FRAME, lw=0.5, zorder=8.5))

    # ── Reducer adapter: M10-female body onto the stud (below the tube) + jam nut ──
    ADAPT_OD = 18
    adapt_bot_z = ball_ctr_z + BALL_DIA / 2 + 8
    ax2.add_patch(Rectangle((bj_yd - ADAPT_OD / 2, adapt_bot_z),
                 ADAPT_OD, arm_base_z_bj - adapt_bot_z + 4,
                 fc="#C9C2A8", ec=C_FRAME, lw=1.0, zorder=7.6))
    ax2.add_patch(Rectangle((bj_yd - 9, adapt_bot_z - 6), 18, 6,
                 fc=C_BOLT, ec=C_FRAME, lw=0.8, zorder=7.7))   # M10 jam nut

    # ── Clamp shaft collar over the slit tube bottom (pinches tube onto the spigot) ──
    pinch_z = arm_base_z_bj + 8
    COLLAR_H = 12
    COLLAR_OD = ARM_OD + 8
    ax2.add_patch(Rectangle((bj_yd - COLLAR_OD / 2, pinch_z), COLLAR_OD, COLLAR_H,
                 fc="#B8B8C0", ec=C_FRAME, lw=1.2, hatch="\\\\", zorder=9))
    ax2.add_patch(Rectangle((bj_yd - ARM_OD / 2, pinch_z), ARM_OD, COLLAR_H,
                 fc=C_ALUM_FILL, ec=C_FRAME, lw=0.5, zorder=9.1))
    ax2.add_patch(Rectangle((bj_yd - COLLAR_OD / 2 - 4, pinch_z + COLLAR_H / 2 - 1.5), 6, 3,
                 fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=9.2))   # integral clamp screw
    ax2.plot([bj_yd - ARM_OD / 2 + 1.5, bj_yd - ARM_OD / 2 + 1.5],
             [arm_base_z_bj, arm_base_z_bj + 28], color=C_FRAME, lw=0.8,
             ls=(0, (3, 2)), zorder=8.6)                        # tube slit

    # Continuation arrow
    ax2.annotate("", xy=(bj_yd, arm_top_z_bj + 8),
                 xytext=(bj_yd, arm_top_z_bj),
                 arrowprops=dict(arrowstyle="->", color=C_FRAME, lw=1.5), zorder=12)
    ax2.text(bj_yd - 3, arm_top_z_bj + 5,
             "ARM CONTINUES\nTO TRAY SURFACE",
             ha="right", va="center", fontsize=4.5, color=C_DIM,
             style="italic", **FONT, zorder=15)

    # Movement arcs
    for arc_ang in [-25, 25]:
        ang_rad = np.radians(arc_ang)
        arc_len = 35
        ax2.annotate("",
            xy=(bj_yd + arc_len * np.sin(ang_rad),
                ball_ctr_z + arc_len * np.cos(ang_rad)),
            xytext=(bj_yd, ball_ctr_z),
            arrowprops=dict(arrowstyle="->", color="#AA0000", lw=0.8,
                            connectionstyle=f"arc3,rad={0.3 if arc_ang > 0 else -0.3}"),
            zorder=12)
    ax2.text(bj_yd + SPRAY_JOINT_DOME_D / 2 + 5, ball_ctr_z + 20,
             "MULTI-AXIS\nARTICULATION",
             ha="left", va="center", fontsize=4.5, color="#AA0000",
             bbox=_bbox_cs, **FONT, zorder=15)

    # ── Water hose zip-tied to arm ───────────────────────────────────────
    hose_od = 16
    hose_ctr_yd = bj_yd + ARM_OD / 2 + hose_od / 2 + 3

    ax2.add_patch(Rectangle((hose_ctr_yd - hose_od / 2, arm_base_z_bj - 5),
                  hose_od, arm_top_z_bj - arm_base_z_bj + 10,
                  fc=C_HOSE, ec=C_BLUE, lw=1.0, alpha=0.6, zorder=7.5))

    for zt_z in [arm_base_z_bj + 15, arm_base_z_bj + 40, arm_base_z_bj + 65]:
        zt_l = bj_yd - ARM_OD / 2 - 4
        zt_r = hose_ctr_yd + hose_od / 2 + 2
        ax2.add_patch(Rectangle((zt_l, zt_z - 1.5), zt_r - zt_l, 3,
                     fc="none", ec="#222222", lw=1.2, zorder=11))
        ax2.add_patch(Rectangle((zt_l - 2, zt_z - 2), 2, 4,
                     fc="#333333", ec="#222222", lw=0.5, zorder=11))

    # ── Labels ───────────────────────────────────────────────────────────
    leader(ax2, bj_yd - SPRAY_JOINT_DOME_D / 2, ball_ctr_z,
           bj_yd - 50, ball_ctr_z + 16,
           "igus GFSM-10-AG-ES\nFLANGE BALL JOINT (M10 SS stud)",
           fs=5, color=C_JOINT, ha="right", font=FONT, zorder=20)

    leader(ax2, bj_yd - SPRAY_JOINT_HOLE_PITCH / 2, BEAM_Z_TOP + SPRAY_JOINT_FLANGE_T,
           bj_yd - 50, BEAM_Z_TOP + 12,
           "4× #10 SELF-DRILLING SCREW\n(FLANGE → BEAM TOP WALL)",
           fs=4.5, color=C_BOLT, ha="right", font=FONT, zorder=20)

    leader(ax2, bj_yd - COLLAR_OD / 2, pinch_z + COLLAR_H / 2,
           bj_yd - 58, pinch_z + 3,
           "25mm CLAMP COLLAR\n(pinches slit tube\nonto the spigot)",
           fs=4.5, color=C_BOLT, font=FONT, zorder=20)
    leader(ax2, bj_yd + ADAPT_OD / 2, (adapt_bot_z + arm_base_z_bj) / 2,
           bj_yd + 40, (adapt_bot_z + arm_base_z_bj) / 2 - 4,
           f"TURNED AL ADAPTER\nM10 female → {fmt_dia(SPRAY_ARM_ADAPTER_SPIGOT_D)} spigot\n+ M10 jam nut",
           fs=4.5, color=C_JOINT, font=FONT, zorder=20)

    leader(ax2, bj_yd - ARM_OD / 2, arm_base_z_bj + 50,
           bj_yd - 45, arm_base_z_bj + 62,
           f"{fmt_in(ARM_OD)} OD AL TUBE\n({ARM_WALL / 25.4:.3f}in WALL)",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax2, hose_ctr_yd, arm_base_z_bj + 55,
           hose_ctr_yd + 20, arm_base_z_bj + 75,
           "1/2\" FLEX HOSE\n(ZIP-TIED)",
           fs=5, color=C_HOSE, font=FONT, zorder=20)

    # ── Dimensions ───────────────────────────────────────────────────────
    # Carriage TOP = the beam top (the cheeks stop under it) — the
    # highest part; it governs the under-grate clearance and the ribbon/carriage check.
    carriage_top_z = FLOOR_LOCAL + max(SPRAY_CHEEK_TOP, SPRAY_BAR_BEAM_TOP_RISE)

    draw_dim_v(ax2, c_beam_l - 28, BEAM_Z_BOT, BEAM_Z_TOP,
               f"{fmt_stock(BEAM_H)}", fs=5.5, font=FONT)

    ws_y = FLOOR_LOCAL - 14                     # wheel-spacing dim, below the floor (clear of the carriage)
    for wy in (wheel1_yd, wheel2_yd):
        ax2.plot([wy, wy], [WHEEL_AXLE_Z, ws_y - 2], **WIT)
    draw_dim_h(ax2, wheel1_yd, wheel2_yd, ws_y - 30,
               f"{fmt_mm(WHEEL_SPACING_YD)} WHEEL SPACING", fs=5, font=FONT, above=False, lbl_bg=True)

    # wheel diameter (Ø32) — true circle in this view; dim on the left wheel
    draw_dim_v(ax2, wheel1_yd - WHEEL_DIA / 2 - 20, WHEEL_AXLE_Z - WHEEL_DIA / 2,
               WHEEL_AXLE_Z + WHEEL_DIA / 2, f"{fmt_dia(WHEEL_DIA)}", fs=5, font=FONT, right=True)

    # under-grate clearance — measured from the carriage's HIGHEST part (was the wheel plate)
    clearance_c = GRATE_Z_BOT - carriage_top_z
    draw_dim_v(ax2, c_beam_r + 10, carriage_top_z, GRATE_Z_BOT,
               f"≈{fmt_mm(round(clearance_c))}\nCLR", fs=5, font=FONT, right=True, lbl_bg=True)

    # OVERALL carriage height — raised tray floor to the highest part (the missing dim;
    # datum relocated to FLOOR_LOCAL when the tray slope was added). Placed on the RIGHT so
    # it chains under CLR: floor -> carriage top -> grate reads as one clear stack.
    draw_dim_v(ax2, c_beam_r + 10, FLOOR_LOCAL, carriage_top_z,
               f"{fmt_mm(carriage_top_z - FLOOR_LOCAL)}\nCARRIAGE HT", fs=4.5, font=FONT, right=True, lbl_bg=True)

    # beam-bottom clearance above the (raised) tray floor — was measured from the sheet
    # thickness TRAY_FLOOR_Z(2) instead of the floor top FLOOR_LOCAL(20)
    draw_dim_v(ax2, c_beam_l - 36, FLOOR_LOCAL, BEAM_Z_BOT, "", fs=4.5, font=FONT)
    ax2.text(c_beam_l - 38, (FLOOR_LOCAL + BEAM_Z_BOT) / 2, f"{fmt_mm(BEAM_Z_BOT - FLOOR_LOCAL)}\nBEAM CLR",
             ha="right", va="center", fontsize=4.5, color=C_DIM, **FONT, zorder=15)
    # carriage underside — the axle-saddle hump is the lowest part of the carriage (wheels aside)
    draw_dim_v(ax2, wheel2_yd + SPRAY_CARRIAGE_STRAP_RI + SPRAY_CARRIAGE_STRAP_T + 6, FLOOR_LOCAL,
               FLOOR_LOCAL + SPRAY_CARRIAGE_BOTTOM_CLR, "", fs=4.5, font=FONT, right=True)
    ax2.text(wheel2_yd + SPRAY_CARRIAGE_STRAP_RI + SPRAY_CARRIAGE_STRAP_T + 8,
             FLOOR_LOCAL + SPRAY_CARRIAGE_BOTTOM_CLR / 2, f"{fmt_mm(SPRAY_CARRIAGE_BOTTOM_CLR)}\nCARRIAGE CLR",
             ha="left", va="center", fontsize=4.5, color=C_DIM, **FONT, zorder=15)
    # jet orifice height above the floor
    draw_dim_v(ax2, spray_rx + 3, FLOOR_LOCAL, FLOOR_LOCAL + SPRAY_JET_TIP_RISE, "", fs=4.5, font=FONT, right=True)
    ax2.text(spray_rx + 5, FLOOR_LOCAL + SPRAY_JET_TIP_RISE / 4, f"{fmt_mm(SPRAY_JET_TIP_RISE)}\nJET TIP",
             ha="left", va="center", fontsize=4.5, color=C_DIM, **FONT, zorder=15)

    draw_dim_h(ax2, wk_yd_l, wk_yd_r, GRATE_Z_TOP + 5,
               f"{fmt_mm(WALKWAY_W)} WALKWAY", fs=5, font=FONT)

    draw_dim_v(ax2, C_YD_HI, 0, GRATE_Z_TOP,
               f"{fmt_mm(WALKWAY_H)}\nDECK HGT", fs=5, font=FONT, right=False)

    draw_dim_v(ax2, bj_yd - SPRAY_JOINT_DOME_D / 2 - 10, BEAM_Z_TOP, stud_top_z,
               f"{fmt_mm(SPRAY_JOINT_H)}\nJOINT", fs=4.5, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────
    cs_notes = [
        "CROSS SECTION (COMPOSITE):",
        f"1. Beam rides on {fmt_dia(SPRAY_BAR_WHEEL_DIA)} acetal wheels through slots in the wings; the axle bears on the wing underside, a saddle each side retains it.",
        "2. A 304 angle cheek per wing: vertical leg through-bolted across the beam (crush tube inside), horizontal leg bolted down onto the wing. Nothing under the beam.",
        "3. Ball joint on the beam top → arm → pole through walkway slit.",
        "4. Water: SIDE poly manifold → side-tap barb → 90° down-jet → spray down-and-in.",
        "5. Tray = formed 316/304-SS pan (3 bolted panels — Sheet 11) on the tapered shim ramp (slope = pan tilt).",
    ]
    draw_notes(ax2, cs_notes, C_YD_LO + 100, C_Z_HI - 255, spacing=5,
               fs=7, font=FONT, width=215)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="CROSS SECTION — BEAM ASSEMBLY (COMPOSITE, LOOKING ALONG X)",
                scale_note="AXES IN mm — 1:1",
                height=0.7)

    _save(fig, "spray-bar-sheet2")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Plan View: Walkways & Slit Positions
# X-Yd looking down.  Shows container outline, walkways, tray, slits.
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet3():
    fig = plt.figure(figsize=(22, 12))
    fig.patch.set_facecolor(C_BG)
    ax_p = fig.add_axes([0.05, 0.08, 0.90, 0.88])
    ax_p.set_facecolor(C_BG)
    ax_p.set_aspect("equal")
    ax_p.axis("off")

    P_X_LO = -200
    P_X_HI = C_LEN + 200
    P_YD_LO = -200
    P_YD_HI = C_WID + 200

    ax_p.set_xlim(P_X_LO, P_X_HI)
    ax_p.set_ylim(P_YD_LO, P_YD_HI)

    # Title
    ax_p.text(C_LEN / 2, P_YD_HI - 50,
              "PLAN VIEW — WALKWAYS & SLIT POSITIONS",
              ha="center", va="top", fontsize=7, color="#006600",
              fontweight="bold", **FONT, zorder=20)
    ax_p.text(C_LEN / 2, P_YD_HI - 150,
              "(LOOKING DOWN — AXES IN mm)",
              ha="center", va="top", fontsize=5, color=C_DIM,
              **FONT, zorder=20)

    # ── Container outline ────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((0, 0), C_LEN, C_WID,
                   fc="#F0F0EA", ec=C_OUT, lw=2.0, zorder=2))

    # ── Processing tray ──────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((PROC_TRAY_X_L, PROC_TRAY_YD_NEAR),
                   PROC_TRAY_W, PROC_TRAY_D,
                   fc=C_TRAY, ec=C_OUT, lw=1.0, alpha=0.5, zorder=3))
    ax_p.text((PROC_TRAY_X_L + PROC_TRAY_X_R) / 2, C_WID / 3,
              "PROCESSING TRAY",
              ha="center", va="center", fontsize=5, color=C_DIM,
              style="italic", **FONT, zorder=5)

    # ── Near walkway ─────────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((PROC_TRAY_X_L, 0),
                   PROC_TRAY_W, WALKWAY_W,
                   fc=C_GRATE, ec=C_OUT, lw=1.0, alpha=0.4, zorder=4))
    ax_p.text(C_LEN / 2, WALKWAY_W / 2,
              "NEAR WALKWAY", ha="center", va="center",
              fontsize=4.5, color=C_GRATE, fontweight="bold", **FONT, zorder=6)

    # ── Far walkway ──────────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((PROC_TRAY_X_L, WALKWAY_FAR_YD),
                   PROC_TRAY_W, WALKWAY_W,
                   fc=C_GRATE, ec=C_OUT, lw=1.0, alpha=0.4, zorder=4))
    ax_p.text(C_LEN / 2, WALKWAY_FAR_YD + WALKWAY_W / 2,
              "FAR WALKWAY", ha="center", va="center",
              fontsize=4.5, color=C_GRATE, fontweight="bold", **FONT, zorder=6)

    # ── Left walkway ─────────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((WALKWAY_LEFT_X, 0),
                   WALKWAY_W, C_WID,
                   fc=C_GRATE, ec=C_OUT, lw=1.0, alpha=0.4, zorder=4))
    ax_p.text(WALKWAY_LEFT_X + WALKWAY_W / 2, C_WID / 2,
              "LEFT\nWALKWAY", ha="center", va="center",
              fontsize=4, color=C_GRATE, rotation=90, **FONT, zorder=6)

    # ── Right walkway ────────────────────────────────────────────────────
    ax_p.add_patch(Rectangle((WALKWAY_RIGHT_X, 0),
                   WALKWAY_W, C_WID,
                   fc=C_GRATE, ec=C_OUT, lw=1.0, alpha=0.4, zorder=4))
    ax_p.text(WALKWAY_RIGHT_X + WALKWAY_W / 2, C_WID / 2,
              "RIGHT\nWALKWAY", ha="center", va="center",
              fontsize=4, color=C_GRATE, rotation=90, **FONT, zorder=6)

    # ── Slits in near & far walkways ─────────────────────────────────────
    pole_x = POLE_X
    slit_x = pole_x - SLIT_WIDTH / 2

    near_slit_top = PROC_TRAY_YD_NEAR             # 80mm — tray lip
    near_slit_bot = WALKWAY_W                     # 300mm — walkway inner edge
    far_slit_top  = WALKWAY_FAR_YD                # 2062mm — walkway inner edge
    far_slit_bot  = PROC_TRAY_YD_FAR              # 2280mm — tray lip

    ax_p.add_patch(Rectangle((slit_x, near_slit_top),
                   SLIT_WIDTH, near_slit_bot - near_slit_top,
                   fc="#FF4444", ec="#CC0000", lw=1.5, alpha=0.6, zorder=7))
    ax_p.add_patch(Rectangle((slit_x, far_slit_top),
                   SLIT_WIDTH, far_slit_bot - far_slit_top,
                   fc="#FF4444", ec="#CC0000", lw=1.5, alpha=0.6, zorder=7))

    leader(ax_p, slit_x, (near_slit_top + near_slit_bot) / 2,
           pole_x - 120, near_slit_bot + 130,
           f"{fmt_mm(SLIT_WIDTH)} SLIT @ BEAM CENTER\n(WALKWAY EDGE TO TRAY LIP —\n"
           f"NEAR {fmt_mm(near_slit_bot - near_slit_top)}, FAR {fmt_mm(far_slit_bot - far_slit_top)})",
           fs=5, color="#CC0000", ha="right", font=FONT, zorder=20)

    ax_p.plot([pole_x, pole_x], [-5, WALKWAY_W + 5],
              color="#CC0000", lw=0.8, ls="-.", zorder=6.5)
    ax_p.plot([pole_x, pole_x], [WALKWAY_FAR_YD - 5, C_WID + 5],
              color="#CC0000", lw=0.8, ls="-.", zorder=6.5)

    # ── Beam position (example) ──────────────────────────────────────────
    beam_example_yd = PROC_TRAY_YD_NEAR + PROC_TRAY_D / 2
    ax_p.plot([PROC_OPEN_X_L, PROC_OPEN_X_R],
              [beam_example_yd, beam_example_yd],
              color=C_FRAME, lw=1.5, ls="--", zorder=6)
    ax_p.text((PROC_OPEN_X_L + PROC_OPEN_X_R) / 2, beam_example_yd + 90,
              "BEAM (EXAMPLE POSITION)",
              ha="center", va="bottom", fontsize=4.5, color=C_FRAME,
              style="italic", **FONT, zorder=8)

    # Travel arrow
    ax_p.annotate("", xy=(PROC_OPEN_X_L + 400, beam_example_yd + 300),
                  xytext=(PROC_OPEN_X_L + 400, beam_example_yd - 300),
                  arrowprops=dict(arrowstyle="<->", color=C_BLUE, lw=1.0), zorder=8)
    ax_p.text(PROC_OPEN_X_L + 500, beam_example_yd + 50,
              f"TRAVEL\n{fmt_mm(SPRAY_BAR_TRAVEL)}",
              ha="left", va="center", fontsize=4.5, color=C_BLUE, **FONT, zorder=8)

    # ── Key dimensions ───────────────────────────────────────────────────
    draw_dim_h(ax_p, 0, C_LEN, -130,
               f"{fmt_mm(C_LEN)} CONTAINER", fs=5, font=FONT)
    draw_dim_v(ax_p, -100, 0, C_WID,
               f"{fmt_mm(C_WID)}", fs=5, font=FONT)

    # ── Pinhole wall label ───────────────────────────────────────────────
    ax_p.text(C_LEN / 2, -30,
              "PINHOLE WALL (Yd=0)", ha="center", va="top",
              fontsize=4, color=C_DIM, style="italic", **FONT, zorder=5)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 3 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="PLAN VIEW — WALKWAYS & SLIT POSITIONS",
                scale_note="AXES IN mm",
                height=0.7)

    _save(fig, "spray-bar-sheet3")

# ═════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Detail A: Manifold End
# Plan (looking down) at the LEFT beam end: the side manifold stops SPRAY_MANIFOLD_END_IN in from the beam end, clear
# of the carriage wing, with a level fold-back closure + figure-8 clamp; the end jet sits inboard of the clamp.
# Section at the clamp (looking along X) beside it.
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet4():
    fig = plt.figure(figsize=(16, 12))
    fig.patch.set_facecolor(C_BG)
    ax_a = fig.add_axes([0.03, 0.26, 0.60, 0.72])
    ax_s = fig.add_axes([0.66, 0.36, 0.31, 0.56])
    for ax in (ax_a, ax_s):
        ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")

    r, od = POLY_OD / 2, POLY_OD
    y_p, y_t = BEAM_W / 2 + r, BEAM_W / 2 + r + od          # manifold + fold-back tail CL (Yd from the beam CL)
    apex = SPRAY_MANIFOLD_END_IN
    clip_x = apex + SPRAY_MANIFOLD_FOLD_L
    jet_x = apex + SPRAY_NOZZLE_END_INSET
    wing_x1 = SPRAY_CARRIAGE_X0 + SPRAY_CARRIAGE_WING_W              # wing (= clamp) inboard edge
    wing_in, wing_out = SPRAY_CARRIAGE_WING_Y0, SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L
    X_LO, X_HI, Y_LO, Y_HI = -40, 175, -140, 235
    ax_a.set_xlim(X_LO, X_HI)
    ax_a.set_ylim(Y_LO, Y_HI)
    ax_a.text((X_LO + X_HI) / 2, Y_HI - 2, "DETAIL A — MANIFOLD END (FOLD-BACK CLOSURE)", ha="center", va="top",
              fontsize=8, color="#CC0000", fontweight="bold", **FONT, zorder=20)
    ax_a.text((X_LO + X_HI) / 2, Y_HI - 9, "(PLAN, LOOKING DOWN — LEFT BEAM END — AXES IN mm; RIGHT END MIRRORS)",
              ha="center", va="top", fontsize=5, color=C_DIM, **FONT, zorder=20)

    # beam, clamp top plate, the +Yd carriage wing (inboard edge = the manifold-end datum)
    x_break = X_HI - 10                  # break line, just inside the view edge
    ax_a.add_patch(Rectangle((SPRAY_CARRIAGE_X0, -BEAM_W / 2), x_break - SPRAY_CARRIAGE_X0, BEAM_W, fc=C_SS, ec=C_FRAME, lw=1.6,
                             zorder=3))   # the tube ends flush with the clamp/wing outboard edge
    ax_a.plot([x_break, x_break], [-BEAM_W / 2 - 4, y_t + r + 4], color=C_FRAME, lw=1.2, ls=(0, (5, 3)), zorder=6)
    for csg in (-1, 1):                  # cheek angles: horizontal legs over the wings, from the beam faces
        ax_a.add_patch(Rectangle((SPRAY_CARRIAGE_X0, min(csg * BEAM_W / 2, csg * (BEAM_W / 2 + SPRAY_CHEEK_LEG))),
                                 SPRAY_CHEEK_L, SPRAY_CHEEK_LEG, fc=C_UCLAMP, ec=C_FRAME, lw=0.9, alpha=0.9, zorder=5.2))
    for wsgn in (-1, 1):
        y0, y1 = sorted((wsgn * wing_in, wsgn * wing_out))
        ax_a.add_patch(Polygon(_wing_pts(SPRAY_CARRIAGE_X0, y0, y1, wsgn * WHEEL_SPACING_YD / 2), closed=True,
                                 fc=C_ALUM_FILL, ec=C_FRAME, lw=1.0, hatch="///", alpha=0.8, zorder=4.5))

    # manifold, fold-back, tail, figure-8 clamp, end jet (side tap, outboard)
    ax_a.add_patch(Rectangle((apex + od, y_p - r), x_break - apex - od, od, fc=C_POLY, ec=C_FRAME, lw=0.8,
                             alpha=0.75, zorder=5))
    ax_a.add_patch(Rectangle((apex + od, y_p - POLY_ID / 2), x_break - apex - od, POLY_ID, fc=C_WATER, ec="none",
                             alpha=0.35, zorder=5.1))
    tail_end = apex + SPRAY_MANIFOLD_TAIL
    ax_a.add_patch(Rectangle((apex + od, y_t - r), tail_end - apex - od, od, fc=C_POLY, ec=C_FRAME, lw=0.8,
                             alpha=0.75, zorder=5))
    ax_a.add_patch(Wedge((apex + od, (y_p + y_t) / 2), od, 90, 270, width=od, fc=C_POLY, ec=C_FRAME, lw=0.8,
                         alpha=0.75, zorder=5))
    clip_wall = SPRAY_MANIFOLD_CLIP_WALL
    ax_a.add_patch(Rectangle((clip_x, y_p - r), SPRAY_MANIFOLD_CLIP_T, 2 * od + 2 * clip_wall, fc="#B0B0B8",
                             ec=C_FRAME, lw=1.1, zorder=6))
    ax_a.add_patch(Rectangle((jet_x - SPRAY_NOZZLE_TIP_D / 2, y_p + SPRAY_JET_Y_OFF - SPRAY_JET_BODY_W / 2),
                             SPRAY_NOZZLE_TIP_D, SPRAY_JET_BODY_W, fill=False, ec=C_NOZZLE, lw=1.0, ls=(0, (3, 2)),
                             zorder=6.5))
    ax_a.plot([jet_x, jet_x], [y_p - r - 6, y_p + SPRAY_JET_Y_OFF + 6], color=C_CL, lw=0.6, ls=(0, (6, 2, 1, 2)),
              zorder=6.6)

    # labels (into the open space above / right / below)
    fold_tip = (apex + od + od * np.cos(np.radians(135)), (y_p + y_t) / 2 + od * np.sin(np.radians(135)))
    leader(ax_a, *fold_tip, 63, 140, "180° FOLD-BACK — LEVEL,\nTAIL AWAY FROM THE BEAM",
           fs=5.5, color=C_POLY, font=FONT, zorder=20, bbox=LBL_BG)
    leader(ax_a, clip_x + SPRAY_MANIFOLD_CLIP_T, y_t + 4, 112, 104,
           "FIGURE-8 END CLAMP\n(DRIPDEPOT 1533)", fs=5.5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_a, 125, y_p + 4, X_HI - 3, y_p + 4, '3/4" LDPE MANIFOLD', fs=5.5, color=C_POLY, font=FONT, zorder=20)
    leader(ax_a, jet_x + SPRAY_NOZZLE_TIP_D / 2, y_p + SPRAY_JET_Y_OFF, X_HI - 3, y_p + SPRAY_JET_Y_OFF + 20,
           "END JET (SIDE TAP, OUTBOARD)", fs=5.5, color=C_NOZZLE, font=FONT, zorder=20)
    leader(ax_a, 150, -BEAM_W / 4, X_HI - 3, -BEAM_W / 4, BEAM_SECT_LABEL, fs=5.5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_a, SPRAY_CARRIAGE_X_C, -wing_out + 20, -22, -wing_out - 4, "CARRIAGE WING\n(SHEET 10)",
           fs=5.5, color=C_FRAME, ha="right", font=FONT, zorder=20)
    leader(ax_a, 3, -BEAM_W / 2 - SPRAY_CHEEK_LEG + 3, -22, -BEAM_W / 2 - SPRAY_CHEEK_LEG + 14, "CHEEK\n(SHEET 12)",
           fs=5.5, color=C_FRAME, ha="right", font=FONT, zorder=20, bbox=LBL_BG)

    # dimensions (stacked above the wing, witness lines down to the features)
    y_d = 158
    for xw, yw in ((SPRAY_CARRIAGE_X0, wing_out), (wing_x1, wing_out), (apex, (y_p + y_t) / 2 + od), (clip_x, y_t + r + 2 * clip_wall),
                   (jet_x, y_p + r)):
        ax_a.plot([xw, xw], [yw, y_d + 46], **WIT)
    draw_dim_h(ax_a, SPRAY_CARRIAGE_X0, apex, y_d + 42, f"{fmt_mm(SPRAY_MANIFOLD_END_IN_TUBE)} BEAM END → APEX", fs=5, font=FONT)
    draw_dim_h(ax_a, wing_x1, apex, y_d + 28, "", fs=5, font=FONT)
    ax_a.text(wing_x1 - 2, y_d + 28, f"{fmt_mm(SPRAY_MANIFOLD_END_CLR)} CLR", ha="right", va="center", fontsize=5,
              color=C_DIM, **FONT, zorder=15)
    draw_dim_h(ax_a, apex, jet_x, y_d + 14, f"{fmt_mm(SPRAY_NOZZLE_END_INSET)} END JET", fs=5, font=FONT)
    draw_dim_h(ax_a, apex, clip_x, y_d, f"{fmt_mm(SPRAY_MANIFOLD_FOLD_L)} CLAMP", fs=5, font=FONT)

    # SECTION AT THE CLAMP (looking along +X): beam, manifold + tail, figure-8 outline
    ax_s.set_xlim(-BEAM_W / 2 - 22, y_t + r + 22)
    ax_s.set_ylim(-34, BEAM_H + 30)
    ax_s.text((y_t - BEAM_W / 2) / 2, BEAM_H + 28, "SECTION AT THE CLAMP", ha="center", va="top", fontsize=7,
              fontweight="bold", color=C_FRAME, **FONT)
    ax_s.text((y_t - BEAM_W / 2) / 2, BEAM_H + 21, "(LOOKING ALONG X — AXES IN mm)", ha="center", va="top",
              fontsize=5, color=C_DIM, **FONT)
    ax_s.add_patch(Rectangle((-BEAM_W / 2, 0), BEAM_W, BEAM_H, fc=C_SS, ec=C_FRAME, lw=1.4))
    ax_s.add_patch(Rectangle((-BEAM_W / 2 + BEAM_T, BEAM_T), BEAM_W - 2 * BEAM_T, BEAM_H - 2 * BEAM_T, fc=C_BG,
                             ec=C_FRAME, lw=0.6))
    zc = BEAM_H / 2
    rim = r + clip_wall
    f8 = ([(y_t + clip_wall + rim * np.cos(np.radians(a)), zc + rim * np.sin(np.radians(a))) for a in range(-90, 91, 10)]
          + [(y_p + clip_wall + rim * np.cos(np.radians(a)), zc + rim * np.sin(np.radians(a))) for a in range(90, 271, 10)])
    ax_s.add_patch(Polygon(f8, closed=True, fc="#B0B0B8", ec=C_FRAME, lw=1.0, zorder=2))
    for yc in (y_p, y_t):
        ax_s.add_patch(Circle((yc, zc), r, fc=C_POLY, ec=C_FRAME, lw=0.8, zorder=3))
        ax_s.add_patch(Circle((yc, zc), POLY_ID / 2, fc=C_WATER, ec=C_FRAME, lw=0.4, alpha=0.6, zorder=3.1))
    leader(ax_s, y_t + r, zc - 6, y_t + 8, -8, "TAIL (FOLDED BACK)", fs=5, color=C_POLY, font=FONT)
    leader(ax_s, y_p - r * 0.5, zc + r * 0.87, y_p - 8, zc + r + 12, "MANIFOLD", fs=5, color=C_POLY, ha="right",
           font=FONT)
    leader(ax_s, y_t + rim * 0.7, zc + rim * 0.7, y_t + 10, BEAM_H + 10, "FIGURE-8 CLAMP", fs=5, color=C_FRAME,
           font=FONT)
    draw_dim_v(ax_s, -BEAM_W / 2 - 6, 0, BEAM_H, f"{fmt_stock(BEAM_H)}", fs=4.5, font=FONT)
    draw_dim_h(ax_s, y_p - r, y_p + r, -6, f"{fmt_mm(POLY_OD)} OD", fs=4.5, font=FONT, above=False)

    draw_notes_panel(fig, [0.04, 0.075, 0.92, 0.16], [
        "DETAIL A — MANIFOLD END:",
        f"1. The manifold ends {fmt_mm(SPRAY_MANIFOLD_END_IN_TUBE)} in from each beam end — "
        f"{fmt_mm(SPRAY_MANIFOLD_END_CLR)} clear of the carriage wing — so it never passes the carriage.",
        "2. Fold the pipe 180° back on itself, LEVEL and away from the beam (a downward fold would hit the tray floor, "
        "an upward one the walkway arms); slide the figure-8 clamp over both legs, its wall bearing on the beam face.",
        f"3. The end jet sits {fmt_mm(SPRAY_NOZZLE_END_INSET)} in from the apex, inboard of the clamp; the jets then run "
        f"every {fmt_mm(SPRAY_BAR_NOZZLE_PITCH)} (Sheet 9).",
        "4. Figure-8 clamp size is not published (DripDepot 1533) — the fold + clamp are drawn to estimate; "
        "check the fold fits inside the end-jet station at fit-up.",
    ], fs=6.5, font=FONT)

    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 4 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="DETAIL A — MANIFOLD END (FOLD-BACK CLOSURE)",
                scale_note="AXES IN mm",
                height=0.7)

    _save(fig, "spray-bar-sheet4")



# ═════════════════════════════════════════════════════════════════════════════
# SHEET 5 — Detail C: Wheel Attachment Plan (LOOKING DOWN) — the reference carriage arrangement
# Top-down plan at the LEFT beam end: two separate wings (a notched fork) either side of the beam; each wheel
# pokes up through a slot in its wing; only the saddle-bolt HEADS show (the axle + saddles are under the wing);
# the beam-clamp top plate sits over the beam on the same X station. The mirror of Sheet 6 (Detail D, looking UP).
# ═════════════════════════════════════════════════════════════════════════════

def _plan_manifold_end(ax, bx0, x_hi, ysgn=1):
    """Plan of the side manifold at the LEFT beam end (beam end at X `bx0`, view broken at `x_hi`; the manifold on
    the +Yd face, drawn on the `ysgn` side): the fold-back apex SPRAY_MANIFOLD_END_IN in from the beam end, its tail
    doubled back beside the pipe, the figure-8 clamp, and any manifold ties inside the view. Returns the apex X."""
    r, od = POLY_OD / 2, POLY_OD
    ax_x = bx0 + SPRAY_MANIFOLD_END_IN
    y_p = ysgn * (BEAM_W / 2 + r)                 # manifold CL
    y_t = ysgn * (BEAM_W / 2 + r + od)            # tail CL
    xo = ax_x + od
    tail_end = ax_x + SPRAY_MANIFOLD_TAIL
    ax.add_patch(Rectangle((xo, y_p - r), x_hi - xo, od, fc=C_POLY, ec=C_FRAME, lw=0.6, alpha=0.6, zorder=5.5))
    ax.add_patch(Rectangle((xo, y_p - POLY_ID / 2), x_hi - xo, POLY_ID, fc=C_WATER, ec="none", alpha=0.3, zorder=5.6))
    ax.add_patch(Rectangle((xo, y_t - r), tail_end - xo, od, fc=C_POLY, ec=C_FRAME, lw=0.6, alpha=0.6, zorder=5.5))
    ax.add_patch(Wedge((xo, (y_p + y_t) / 2), od, 90, 270, width=od, fc=C_POLY, ec=C_FRAME, lw=0.6, alpha=0.6,
                       zorder=5.5))
    cx0 = ax_x + SPRAY_MANIFOLD_FOLD_L
    cw = SPRAY_MANIFOLD_CLIP_WALL                 # the clamp bears on the beam face; its walls stand outboard
    ax.add_patch(Rectangle((cx0, min(y_p, y_t) - r - (2 * cw if ysgn < 0 else 0)), SPRAY_MANIFOLD_CLIP_T,
                           od + 2 * r + 2 * cw, fc="#B0B0B8", ec=C_FRAME, lw=0.9, zorder=5.8))
    for tx in spray_manifold_tie_xs():
        x = bx0 + (tx - SPRAY_BEAM_X_L)
        if x + SPRAY_MANIFOLD_TIE_W / 2 < x_hi:
            ax.add_patch(Rectangle((x - SPRAY_MANIFOLD_TIE_W / 2, -BEAM_W / 2 - SPRAY_MANIFOLD_TIE_T),
                                   SPRAY_MANIFOLD_TIE_W, BEAM_W + od + 2 * SPRAY_MANIFOLD_TIE_T,
                                   fc=C_TIE, ec=C_FRAME, lw=0.4, zorder=6.05))
    return ax_x


def draw_sheet5():
    fig = plt.figure(figsize=(14, 14))
    fig.patch.set_facecolor(C_BG)
    ax_w = fig.add_axes([0.05, 0.06, 0.90, 0.90])
    ax_w.set_facecolor(C_BG)
    ax_w.axis("off")
    ax_w.set_aspect("equal")

    BEAM_SHOW_LEN = 140
    bx0 = -BEAM_SHOW_LEN                   # beam end (left), the X datum of the carriage station
    cox = bx0 + SPRAY_CARRIAGE_X_C         # wheel / axle CL
    C_X_LO, C_X_HI = -165, 165
    C_YD_LO, C_YD_HI = -222, 180
    ax_w.set_xlim(C_X_LO, C_X_HI)
    ax_w.set_ylim(C_YD_LO, C_YD_HI)

    ax_w.text(0, C_YD_HI - 3, "DETAIL C — WHEEL ATTACHMENT PLAN",
              ha="center", va="top", fontsize=8, color="#008800",
              fontweight="bold", **FONT, zorder=20)
    ax_w.text(0, C_YD_HI - 12, "(LOOKING DOWN FROM ABOVE — AXES IN mm)",
              ha="center", va="top", fontsize=5, color=C_DIM, **FONT, zorder=20)

    wx0 = bx0 + SPRAY_CARRIAGE_X0              # wing (= clamp) outboard edge = the beam tube end
    wx1 = wx0 + SPRAY_CARRIAGE_WING_W
    wing_in, wing_out = SPRAY_CARRIAGE_WING_Y0, SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L
    slot_hw, slot_hl = SPRAY_CARRIAGE_SLOT_W / 2, SPRAY_CARRIAGE_SLOT_L / 2
    wh_x, wh_y = WHEEL_WIDTH / 2, WHEEL_DIA / 2
    hex_r = SPRAY_CARRIAGE_NUT_AF / np.sqrt(3)

    # ── Beam (solid end at the left, broken at the right) + side manifold, stopped short of the carriage ──
    ax_w.add_patch(Rectangle((wx0, -BEAM_W / 2), BEAM_SHOW_LEN - wx0,
                   BEAM_W, fc=C_SS, ec=C_FRAME, lw=2.0, zorder=5))
    apex_x = _plan_manifold_end(ax_w, bx0, BEAM_SHOW_LEN)
    ax_w.plot([bx0, BEAM_SHOW_LEN], [0, 0], color=C_FRAME, lw=0.3,
              ls="--", alpha=0.3, zorder=5.9)
    ax_w.plot([BEAM_SHOW_LEN, BEAM_SHOW_LEN], [-BEAM_W / 2 - 3, BEAM_W / 2 + POLY_OD + 3],
              color=C_FRAME, lw=1.5, ls=(0, (5, 3)), zorder=6)

    # ── Wings, drawn IN FRONT (we look DOWN on them); each wheel pokes up through its slot; the axle and
    #    saddles are underneath (hidden) ──
    for wsgn in (-1, 1):
        y_in, y_out = wsgn * wing_in, wsgn * wing_out
        wyd = wsgn * WHEEL_SPACING_YD / 2
        ax_w.add_patch(Polygon(_wing_pts(wx0, y_in, y_out, wyd), closed=True, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.2,
                       hatch="///", zorder=6))
        ax_w.add_patch(Rectangle((cox - slot_hw, wyd - slot_hl), 2 * slot_hw, 2 * slot_hl,
                       fc=C_BG, ec="#A06000", lw=1.1, zorder=6.3))
        ax_w.add_patch(Rectangle((cox - wh_x, wyd - wh_y), 2 * wh_x, 2 * wh_y,
                       fc=C_NYLON, ec=C_WHEEL, lw=1.4, hatch="...", alpha=0.85,
                       zorder=6.5))
        # axle beyond the wing (the part under the wing is hidden)
        for asgn in (-1, 1):
            x_a, x_b = (wx1 - SPRAY_WING_NOTCH_D if asgn > 0 else wx0), cox + asgn * SPRAY_CARRIAGE_AXLE_L / 2
            ax_w.add_patch(Rectangle((min(x_a, x_b), wyd - SPRAY_CARRIAGE_AXLE_D / 2), abs(x_b - x_a),
                           SPRAY_CARRIAGE_AXLE_D, fc="#D0D0D8", ec=C_FRAME, lw=0.5, zorder=6.6))
        ax_w.plot([wx0, wx1], [wyd, wyd], color=C_FRAME, lw=0.6,
                  ls=(0, (4, 2)), zorder=6.6)

    # notch callout — the beam runs through the fork between the wings
    leader(ax_w, wx1 - 6, -wing_in - 1,
           wx1 + 50, -wing_in - 32,
           "NOTCH\n(BEAM THROUGH FORK)", fs=5, color="#A06000", font=FONT, zorder=20)

    # ── Cheek angles (horizontal legs over the wings) + wing-bolt heads + through-bolt head / nyloc ──
    clp_half = BEAM_W / 2 + SPRAY_CHEEK_LEG
    clx = wx0
    for side in (-1, 1):
        ax_w.add_patch(Rectangle((clx, min(side * BEAM_W / 2, side * clp_half)), SPRAY_CHEEK_L, SPRAY_CHEEK_LEG,
                       fc=C_UCLAMP, ec=C_FRAME, lw=0.8, alpha=0.75, zorder=6.1))
        for bx in (clx + SPRAY_CHEEK_BOLT_EDGE, clx + SPRAY_CHEEK_BOLT_EDGE + SPRAY_CHEEK_BOLT_XP):
            ax_w.add_patch(Circle((bx, side * SPRAY_CHEEK_WING_Y), SPRAY_M5_AF / 2,
                           fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=8))
            tb_y = side * (SPRAY_CHEEK_GRIP / 2) if side > 0 else -SPRAY_CHEEK_GRIP / 2 - SPRAY_M5_HEAD_H
            ax_w.add_patch(Rectangle((bx - SPRAY_M5_AF / 2, tb_y), SPRAY_M5_AF,
                           SPRAY_M5_NYLOC_H if side > 0 else SPRAY_M5_HEAD_H, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=8))

    # ── Axle-saddle NYLOC NUTS (M6) on the wing top, bolt tip through, 2 each side of each wheel ──
    for wsgn in (-1, 1):
        wyd = wsgn * WHEEL_SPACING_YD / 2
        for sx_off in (-SPRAY_CARRIAGE_SADDLE_DX, SPRAY_CARRIAGE_SADDLE_DX):
            for bolt_off in (-SPRAY_CARRIAGE_SADDLE_DY, SPRAY_CARRIAGE_SADDLE_DY):
                bcx, bcy = cox + sx_off, wyd + bolt_off
                ax_w.add_patch(Polygon([(bcx + hex_r * np.cos(np.radians(60 * n)), bcy + hex_r * np.sin(np.radians(60 * n)))
                                        for n in range(6)], closed=True, fc="#D0D0D8", ec=C_FRAME, lw=0.7, zorder=8))
                ax_w.add_patch(Circle((bcx, bcy), SPRAY_CARRIAGE_NUT_AF * 0.4, fc="none", ec=C_FRAME, lw=0.5, zorder=8.1))
                ax_w.add_patch(Circle((bcx, bcy), SPRAY_CARRIAGE_BOLT_D / 2, fc="#6E6E78", ec="none", zorder=8.2))

    # ── Labels ───────────────────────────────────────────────────────────
    leader(ax_w, cox + wh_x, WHEEL_SPACING_YD / 2 + wh_y - 4,
           cox + 95, WHEEL_SPACING_YD / 2 + 10,
           f"{fmt_dia(WHEEL_DIA)} WHEEL THROUGH SLOT\nIN WING ({fmt_mm(WHEEL_WIDTH)} TREAD)",
           fs=5, color=C_WHEEL, font=FONT, zorder=20)

    leader(ax_w, cox + SPRAY_CARRIAGE_SADDLE_DX + hex_r, -WHEEL_SPACING_YD / 2 - SPRAY_CARRIAGE_SADDLE_DY,
           cox + 70, -WHEEL_SPACING_YD / 2 - 30,
           f"AXLE-SADDLE M6 NYLOC NUTS\n(M6×{fmt_num(SPRAY_CARRIAGE_BOLT_L)} UP FROM UNDER THE FOOT)\n2 each side of the wheel —\naxle + saddles are under the wing",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_w, wx1, 62,
           wx1 + 30, 86,
           f"CARRIAGE WING ×{SPRAY_CARRIAGE_WINGS}\n({WG_T_IN} AL, NOTCHED FORK)",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_w, clx + SPRAY_CARRIAGE_FOOT_W, -clp_half + 4,
           clx + SPRAY_CARRIAGE_FOOT_W + 45, -clp_half - 30,
           f"304 CHEEK ×2 — 2× M5 THROUGH-BOLTS + 4× M5 WING BOLTS",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_w, 95, BEAM_W / 2 + POLY_OD, 115, BEAM_W / 2 + POLY_OD + 18,
           BEAM_SECT_LABEL + "\n+ SIDE 3/4\" LDPE MANIFOLD",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    # ── Dimensions ───────────────────────────────────────────────────────
    draw_dim_v(ax_w, C_X_LO - 15, -WHEEL_SPACING_YD / 2, WHEEL_SPACING_YD / 2,
               f"{fmt_mm(WHEEL_SPACING_YD)} WHEEL SPACING", fs=5, font=FONT)
    y_dim = -wing_out - 14
    draw_dim_h(ax_w, wx0, wx1, y_dim, f"{fmt_mm(SPRAY_CARRIAGE_WING_W)}", fs=5, font=FONT, above=False)
    ax_w.plot([wx0, wx0], [-wing_out, y_dim], **WIT)
    ax_w.text(cox, -wing_out - 3, "WHEEL CL = WING CL", ha="center", va="top", fontsize=4.6, color=C_DIM, **FONT,
              zorder=20)
    ax_w.text(clx - 2, y_dim, "BEAM END (open,\nflush)", ha="right", va="center", fontsize=5, color=C_DIM, **FONT,
              zorder=20)
    y_m = wing_out + 14
    tie1 = bx0 + spray_manifold_tie_xs()[1] - SPRAY_BEAM_X_L
    leader(ax_w, tie1, -BEAM_W / 2 - SPRAY_MANIFOLD_TIE_T, tie1 + 20, -BEAM_W / 2 - 34,
           f"NYLON TIE ×{SPRAY_MANIFOLD_TIES}\n@ {fmt_mm(SPRAY_MANIFOLD_TIE_PITCH)} (SHEET 9)", fs=5, color=C_TIE,
           font=FONT, zorder=20)
    for xw, y0w in ((wx0, wing_out), (wx1, wing_out), (apex_x, BEAM_W / 2 + 2 * POLY_OD)):
        ax_w.plot([xw, xw], [y0w, y_m + 18], **WIT)
    draw_dim_h(ax_w, wx0, apex_x, y_m + 14, f"{fmt_mm(SPRAY_MANIFOLD_END_IN_TUBE)} MANIFOLD END", fs=5, font=FONT)
    draw_dim_h(ax_w, wx1, apex_x, y_m, "", fs=5, font=FONT)
    ax_w.text(wx1 - 2, y_m, f"{fmt_mm(SPRAY_MANIFOLD_END_CLR)} CLR", ha="right", va="center", fontsize=5, color=C_DIM,
              **FONT, zorder=15)

    # ── Notes (below the drawing) ────────────────────────────────────────
    draw_notes(ax_w, [
        "DETAIL C — CARRIAGE ARRANGEMENT:",
        f"1. Two separate {WG_T_IN} 6061 wings per carriage (Sheet 10), one each side of the beam, "
        f"{fmt_mm(round(SPRAY_CARRIAGE_WING_Y0 - BEAM_W / 2))} off the beam face, under a 304 angle cheek, flush with the beam end.",
        f"2. Each wheel pokes up through a {fmt_mm(SPRAY_CARRIAGE_SLOT_W)} × {fmt_mm(SPRAY_CARRIAGE_SLOT_L)} slot "
        f"({fmt_mm(SPRAY_CARRIAGE_SLOT_CLR)} clear all round); the {fmt_dia(SPRAY_CARRIAGE_AXLE_D)} axle bears on the wing underside.",
        "3. A formed 304 saddle each side of the wheel holds the axle up; M6 bolts up from under the foot (head under, Sheet 6), nyloc on the wing top.",
        f"4. The side manifold ends {fmt_mm(SPRAY_MANIFOLD_END_IN_TUBE)} in from the beam end, {fmt_mm(SPRAY_MANIFOLD_END_CLR)} clear of the wing: "
        f"a fold-back closure held by a figure-8 clamp (Sheet 4); nylon ties hold it to the beam every {fmt_mm(SPRAY_MANIFOLD_TIE_PITCH)} (Sheet 9).",
    ], C_X_LO + 6, C_YD_LO + 42, spacing=5.5, fs=6, font=FONT, width=318, wrap=165)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 5 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="DETAIL C — WHEEL ATTACHMENT PLAN (LOOKING DOWN)",
                scale_note="AXES IN mm",
                height=0.7)

    _save(fig, "spray-bar-sheet5")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 6 — Detail D: Wheel Attachment Plan (REFLECTED)
# X-Yd looking UP from the tray, reflected (drawn with Sheet 5's X/Yd, not mirrored, so the two register) at the LEFT beam end. Wheels drawn WHOLE (nearest), then the axle saddles with their
# M6 bolt heads, the axle, the wings (with the wheel slots) and the beam-clamp BOTTOM plate with the M5 screw tips (tapped holes).
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet6():
    fig = plt.figure(figsize=(14, 14))
    fig.patch.set_facecolor(C_BG)
    ax_d = fig.add_axes([0.05, 0.06, 0.90, 0.90])
    ax_d.set_facecolor(C_BG)
    ax_d.axis("off")
    ax_d.set_aspect("equal")

    BEAM_SHOW_LEN = 140
    bx0 = -BEAM_SHOW_LEN                       # beam end (left)
    cx = bx0 + SPRAY_CARRIAGE_X_C              # wheel / axle CL

    D_X_LO = -BEAM_SHOW_LEN - 35
    D_X_HI = BEAM_SHOW_LEN + 25
    D_YD_LO = -WHEEL_SPACING_YD / 2 - 95
    D_YD_HI = WHEEL_SPACING_YD / 2 + 50

    ax_d.set_xlim(D_X_LO, D_X_HI)
    ax_d.set_ylim(D_YD_LO, D_YD_HI)

    ax_d.text(0, D_YD_HI - 2,
              "DETAIL D — WHEEL ATTACHMENT PLAN — REFLECTED (LOOKING UP)",
              ha="center", va="top", fontsize=8, color="#AA6600",
              fontweight="bold", **FONT, zorder=20)
    ax_d.text(0, D_YD_HI - 10,
              "(SEEN FROM BELOW, DRAWN WITH DETAIL C'S X/Yd — NOT MIRRORED — AXES IN mm)",
              ha="center", va="top", fontsize=5, color=C_DIM,
              **FONT, zorder=20)

    wx0 = bx0 + SPRAY_CARRIAGE_X0                 # wing (= clamp) outboard edge = the beam tube end
    wx1 = wx0 + SPRAY_CARRIAGE_WING_W
    wing_in, wing_out = SPRAY_CARRIAGE_WING_Y0, SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L
    slot_hw, slot_hl = SPRAY_CARRIAGE_SLOT_W / 2, SPRAY_CARRIAGE_SLOT_L / 2
    strap_hw, foot = SPRAY_CARRIAGE_STRAP_W / 2, SPRAY_CARRIAGE_STRAP_FOOT
    nut_r = SPRAY_CARRIAGE_NUT_AF / np.sqrt(3)

    # ── Beam (plan view) + side manifold ─────────────────────────────────
    ax_d.add_patch(Rectangle((wx0, -BEAM_W / 2), BEAM_SHOW_LEN - wx0, BEAM_W,
                   fc=C_SS, ec=C_FRAME, lw=2.0, zorder=5))
    ax_d.add_patch(Rectangle((wx0, -BEAM_BORE / 2), BEAM_SHOW_LEN - wx0, BEAM_BORE,
                   fc=C_BG, ec=C_FRAME, lw=0.5, zorder=5.5))
    apex_x = _plan_manifold_end(ax_d, bx0, BEAM_SHOW_LEN)
    nz_xs = [bx0 + (SPRAY_NOZZLE_X_L - SPRAY_BEAM_X_L) + k * SPRAY_BAR_NOZZLE_PITCH for k in range(3)]
    for nzx in [x for x in nz_xs if x + SPRAY_NOZZLE_TIP_D / 2 < BEAM_SHOW_LEN]:
        jy = BEAM_W / 2 + POLY_OD / 2 + SPRAY_JET_Y_OFF          # side-tap jet body beside the manifold, orifice down
        ax_d.add_patch(Rectangle((nzx - SPRAY_NOZZLE_TIP_D / 2, jy - SPRAY_JET_BODY_W / 2), SPRAY_NOZZLE_TIP_D,
                                 SPRAY_JET_BODY_W, fc=C_NOZZLE, ec=C_FRAME, lw=0.6, zorder=6.2))
        ax_d.add_patch(Rectangle((nzx - SPRAY_JET_NECK_D / 2, BEAM_W / 2 + POLY_OD), SPRAY_JET_NECK_D,
                                 SPRAY_JET_NECK_L, fc=C_NOZZLE, ec=C_FRAME, lw=0.5, zorder=6.1))
        ax_d.add_patch(Circle((nzx, jy), SPRAY_JET_BODY_W / 4, fc=C_WATER, ec=C_FRAME, lw=0.4, zorder=6.3))
    ax_d.plot([BEAM_SHOW_LEN, BEAM_SHOW_LEN], [-BEAM_W / 2 - 3, BEAM_W / 2 + POLY_OD + 3],
              color=C_FRAME, lw=1.5, ls=(0, (5, 3)), zorder=6)
    ax_d.plot([bx0, BEAM_SHOW_LEN], [0, 0], color=C_FRAME, lw=0.3, ls="--", alpha=0.3, zorder=5.9)

    # ── Wings (behind the wheels from below), wheel slots open ──
    for wsgn in (-1, 1):
        y_in, y_out = wsgn * wing_in, wsgn * wing_out
        wyd = wsgn * WHEEL_SPACING_YD / 2
        ax_d.add_patch(Polygon(_wing_pts(wx0, y_in, y_out, wyd), closed=True,
                       fc=C_ALUM_FILL, ec=C_FRAME, lw=1.0, hatch="///", alpha=0.7, zorder=4))
        ax_d.add_patch(Rectangle((cx - slot_hw, wyd - slot_hl), 2 * slot_hw, 2 * slot_hl,
                       fc=C_BG, ec="#A06000", lw=0.9, zorder=4.2))

    # ── Cheek-to-wing M5 bolt heads under the wings (nothing under the beam) ──
    clp_half_d = SPRAY_CHEEK_WING_Y
    clx = bx0 + SPRAY_CARRIAGE_X0                     # cheek + wing outboard edge, past the open beam end
    for side in [-1, 1]:
        for bx in (clx + SPRAY_CHEEK_BOLT_EDGE, clx + SPRAY_CHEEK_BOLT_EDGE + SPRAY_CHEEK_BOLT_XP):
            ax_d.add_patch(Circle((bx, side * SPRAY_CHEEK_WING_Y), SPRAY_M5_AF / 2,
                           fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=8))

    # ── Axles, saddles, M6 bolt heads (under the saddle feet), wheels ──
    for w_sign in [-1, 1]:
        wyd = w_sign * WHEEL_SPACING_YD / 2
        ax_d.add_patch(Rectangle((cx - SPRAY_CARRIAGE_AXLE_L / 2, wyd - SPRAY_CARRIAGE_AXLE_D / 2),
                       SPRAY_CARRIAGE_AXLE_L, SPRAY_CARRIAGE_AXLE_D,
                       fc="#D0D0D8", ec=C_FRAME, lw=0.5, zorder=7))
        for sx_off in (-SPRAY_CARRIAGE_SADDLE_DX, SPRAY_CARRIAGE_SADDLE_DX):
            sxc = cx + sx_off
            ax_d.add_patch(Rectangle((sxc - strap_hw, wyd - foot), 2 * strap_hw, 2 * foot,
                           fc=C_UCLAMP, ec=C_FRAME, lw=0.6, zorder=7.5))
            for bolt_off in (-SPRAY_CARRIAGE_SADDLE_DY, SPRAY_CARRIAGE_SADDLE_DY):
                ncx, ncy = sxc, wyd + bolt_off
                ax_d.add_patch(Polygon([(ncx + nut_r * np.cos(np.radians(60 * n)), ncy + nut_r * np.sin(np.radians(60 * n)))
                                        for n in range(6)], closed=True, fc=C_BOLT, ec=C_FRAME, lw=0.5, zorder=8))
        ax_d.add_patch(Rectangle((cx - WHEEL_WIDTH / 2, wyd - WHEEL_DIA / 2), WHEEL_WIDTH, WHEEL_DIA,
                       fc=C_NYLON, ec=C_WHEEL, lw=1.8, hatch="...", alpha=0.85, zorder=9))

    # ── Labels ───────────────────────────────────────────────────────────
    top_w = WHEEL_SPACING_YD / 2
    bot_w = -WHEEL_SPACING_YD / 2
    leader(ax_d, cx + WHEEL_WIDTH / 2, bot_w + 4,
           cx + 70, bot_w + 22,
           f"{fmt_dia(WHEEL_DIA)} ACETAL WHEEL\n({fmt_mm(WHEEL_WIDTH)} WIDE) — 2 PER CARRIAGE",
           fs=5, color=C_WHEEL, font=FONT, zorder=20)

    leader(ax_d, wx1, 80,
           wx1 + 80, 92,
           f"CARRIAGE WING ×{SPRAY_CARRIAGE_WINGS}\n({WG_T_IN} AL, WHEEL SLOT)",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_d, cx + SPRAY_CARRIAGE_SADDLE_DX + strap_hw, bot_w - foot + 3,
           cx + 70, bot_w - 40,
           f"AXLE SADDLE ×2 PER WHEEL\n({fmt_in(SPRAY_CARRIAGE_STRAP_T)} × {fmt_in(SPRAY_CARRIAGE_STRAP_W)} 304, FORMED)",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_d, cx + SPRAY_CARRIAGE_SADDLE_DX + nut_r, bot_w + SPRAY_CARRIAGE_SADDLE_DY,
           cx + 55, bot_w + 44,
           f"M6×{fmt_num(SPRAY_CARRIAGE_BOLT_L)} HEADS (BOLTED UP;\nNYLOC ON THE WING TOP) — 2 PER SADDLE",
           fs=5, color=C_BOLT, font=FONT, zorder=20)

    leader(ax_d, cx + SPRAY_CARRIAGE_AXLE_L / 2, top_w,
           cx + 70, top_w + 22,
           f"{fmt_dia(SPRAY_CARRIAGE_AXLE_D)} × {fmt_mm(SPRAY_CARRIAGE_AXLE_L)} SS AXLE PIN\n+ {fmt_dia(SPRAY_CARRIAGE_COTTER_D)} COTTER PIN (SHEET 13)",
           fs=5, color="#888888", font=FONT, zorder=20)

    leader(ax_d, clx + SPRAY_CHEEK_BOLT_EDGE + SPRAY_CHEEK_BOLT_XP + SPRAY_M5_AF / 2, -clp_half_d,
           clx + SPRAY_CARRIAGE_FOOT_W + 50, -clp_half_d - 12,
           "M5 BOLT HEADS — CHEEK → WING\n(NOTHING UNDER THE BEAM)",
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    leader(ax_d, 30, BEAM_W / 2 + POLY_OD / 2,
           60, BEAM_W / 2 + 2 * POLY_OD + 15,
           "3/4\" LDPE POLY\n(SIDE MANIFOLD)",
           fs=5, color=C_POLY, font=FONT, zorder=20)

    leader(ax_d, 80, -BEAM_W / 2,
           112, -BEAM_W / 2 - 18,
           BEAM_SECT_LABEL,
           fs=5, color=C_FRAME, font=FONT, zorder=20)

    # ── Dimensions ───────────────────────────────────────────────────────
    draw_dim_v(ax_d, D_X_LO + 7, bot_w, top_w,
               f"{fmt_mm(WHEEL_SPACING_YD)} WHEEL SPACING", fs=5, font=FONT)
    y_top = top_w + wing_out - WHEEL_SPACING_YD / 2 + 8
    draw_dim_h(ax_d, cx - WHEEL_WIDTH / 2, cx + WHEEL_WIDTH / 2, y_top,
               f"{fmt_mm(WHEEL_WIDTH)}", fs=5, font=FONT)
    draw_dim_h(ax_d, cx - SPRAY_CARRIAGE_SADDLE_DX, cx + SPRAY_CARRIAGE_SADDLE_DX, y_top + 12,
               f"{fmt_mm(2 * SPRAY_CARRIAGE_SADDLE_DX)} SADDLES", fs=5, font=FONT)
    for xw in (cx - SPRAY_CARRIAGE_SADDLE_DX, cx + SPRAY_CARRIAGE_SADDLE_DX):
        ax_d.plot([xw, xw], [top_w + SPRAY_CARRIAGE_SADDLE_DY, y_top + 12], **WIT)
    draw_dim_v(ax_d, wx0 - 4, bot_w - SPRAY_CARRIAGE_SADDLE_DY, bot_w + SPRAY_CARRIAGE_SADDLE_DY,
               f"{fmt_mm(2 * SPRAY_CARRIAGE_SADDLE_DY)}", fs=5, font=FONT)
    for yw in (bot_w - SPRAY_CARRIAGE_SADDLE_DY, bot_w + SPRAY_CARRIAGE_SADDLE_DY):
        ax_d.plot([cx - SPRAY_CARRIAGE_SADDLE_DX, wx0 - 4], [yw, yw], **WIT)

    # ── Notes (below the drawing) ────────────────────────────────────────
    draw_notes(ax_d, [
        "DETAIL D — AXLE RETENTION:",
        f"1. The {fmt_dia(SPRAY_CARRIAGE_AXLE_D)} axle bears on the wing underside; each saddle cradles it with "
        f"{fmt_mm(SPRAY_CARRIAGE_STRAP_RI - SPRAY_CARRIAGE_AXLE_D / 2)} clearance and keeps the wheel centered in its slot.",
        f"2. Saddle bolts M6×{fmt_num(SPRAY_CARRIAGE_BOLT_L)} 304 up through {fmt_dia(SPRAY_CARRIAGE_HOLE_D)} holes, head under the "
        "saddle foot, nyloc on the wing top (Sheet 5), 4 N·m.",
        f"3. End jet {fmt_mm(SPRAY_NOZZLE_END_INSET)} in from the manifold's fold-back apex, then every "
        f"{fmt_mm(SPRAY_BAR_NOZZLE_PITCH)} (Sheet 9).",
    ], D_X_LO + 12, D_YD_LO + 28, spacing=6, fs=6, font=FONT, width=314, wrap=150)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 6 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="DETAIL D — WHEEL ATTACHMENT PLAN, REFLECTED (LOOKING UP FROM THE TRAY)",
                scale_note="AXES IN mm",
                height=0.7)

    _save(fig, "spray-bar-sheet6")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 7 — Detail B: Center Feed & Nozzle Connections
# Two-panel longitudinal section through beam showing:
#   Left:  barbed center feed (flex hose → through beam top → poly pipe)
#   Right: nozzle connection (poly pipe → through beam bottom → spray nozzle)
# Scale 2:1.
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet7():
    from matplotlib.gridspec import GridSpec

    fig = plt.figure(figsize=(21, 12))
    fig.patch.set_facecolor(C_BG)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.15, 0.95, 0.8], wspace=0.16)
    ax_cf = fig.add_subplot(gs[0, 0])
    ax_nz = fig.add_subplot(gs[0, 1])
    ax_pole = fig.add_subplot(gs[0, 2])

    for ax in [ax_cf, ax_nz, ax_pole]:
        ax.set_facecolor(C_BG)
        ax.axis("off")

    _bbox = dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.85)
    C_BRASS = "#C0A860"

    # Shared beam / pipe geometry (local Z: beam bottom = 0)
    BEAM = SPRAY_BAR_BEAM           # 40 — beam width (Yd)
    BEAMH = SPRAY_BAR_BEAM_H        # 38.1 — beam height (Z), 1½in
    WALL = SPRAY_BAR_BEAM_T         # 3
    BORE = BEAM - 2 * WALL          # 34
    poly_od_h = POLY_OD / 2         # 12.5
    poly_id_h = POLY_ID / 2         # 9.5
    poly_wall = POLY_WALL           # 3.0

    beam_bot = 0
    beam_top = BEAM                 # 40
    bore_bot = WALL                 # 3
    bore_top = BEAM - WALL          # 37
    poly_ctr = BEAM / 2             # 20
    poly_top = poly_ctr + poly_od_h # 32.5
    poly_bot = poly_ctr - poly_od_h # 7.5
    poly_inner_top = poly_ctr + poly_id_h  # 29.5
    poly_inner_bot = poly_ctr - poly_id_h  # 10.5
    gap_top = bore_top - poly_top   # 4.5 air gap above pipe
    gap_bot = poly_bot - bore_bot   # 4.5 air gap below pipe

    # Barbed fitting dimensions
    BARB_OD = 10            # barbed insert OD
    BARB_LEN = 12           # barb length into pipe
    DRILL_DIA = 12          # drill hole through beam wall
    FITTING_BODY_OD = 14    # threaded body through beam wall
    FITTING_BORE = 10       # internal passage
    HOSE_BARB_OD = 16       # 1/2" hose barb OD
    HOSE_BARB_LEN = 25      # hose barb length
    WASHER_OD = 22           # sealing washer OD
    WASHER_T = 1.5
    HOSE_OD = 19
    HOSE_LEN = 20

    # Nozzle dimensions
    NZ_THREAD_L = 8         # threaded stub below beam
    NZ_BODY_OD = 18         # nozzle body OD
    NZ_BODY_H = 12          # nozzle body height
    NZ_ORIFICE = 3          # orifice width at bottom

    # ─────────────────────────────────────────────────────────────────────
    # LEFT PANEL — CENTER FEED: section at the beam CL, looking along +X. The reducing barbed tee is spliced into
    # the manifold, its 1/2in branch pointing +Yd; a short stub of the supply hose joins it to the 90° barbed elbow,
    # which turns the supply hose coming DOWN into the branch.
    # ─────────────────────────────────────────────────────────────────────
    ax_cf.set_aspect("equal")
    C_FIT = "#9A9AA2"
    d_xl, d_xr = -48, 140
    d_yb, d_yt = -40, 168
    ax_cf.set_xlim(d_xl, d_xr)
    ax_cf.set_ylim(d_yb, d_yt)
    bw2, zc = BEAM / 2, BEAMH / 2                     # beam half-width; manifold CL height (beam bottom = 0)
    py = bw2 + poly_od_h                              # manifold CL (Yd from the beam CL)
    hr, br = SPRAY_FEED_HOSE_OD / 2, SPRAY_FEED_HOSE_ID / 2 + 1.5
    ey = py + SPRAY_FEED_ELBOW_Y                      # elbow corner
    body = SPRAY_FEED_ELBOW_LEG - SPRAY_FEED_BARB_IN
    stub0 = py + SPRAY_FEED_TEE_BRANCH - SPRAY_FEED_BARB_IN

    # beam + the ball-joint flange on its top (same X station)
    ax_cf.add_patch(Rectangle((-bw2, 0), BEAM, BEAMH, fc=C_SS, ec=C_FRAME, lw=1.2, zorder=3))
    ax_cf.add_patch(Rectangle((-bw2 + WALL, WALL), BEAM - 2 * WALL, BEAMH - 2 * WALL, fc=C_BG, ec=C_FRAME, lw=0.5,
                              zorder=3.1))
    from tbs_constants import SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_DOME_D, SPRAY_JOINT_BALL_Z
    ax_cf.add_patch(Rectangle((-SPRAY_JOINT_FLANGE / 2, BEAMH), SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T,
                              fc="#3A3A40", ec=C_FRAME, lw=0.8, zorder=3.2))
    ax_cf.add_patch(Rectangle((-SPRAY_JOINT_DOME_D / 2, BEAMH + SPRAY_JOINT_FLANGE_T), SPRAY_JOINT_DOME_D,
                              SPRAY_JOINT_BALL_Z + 8 - SPRAY_JOINT_FLANGE_T, fc="#3A3A40", ec=C_FRAME, lw=0.8,
                              zorder=3.2))
    # manifold tie beyond the section (the nearest pair sits one jet pitch either side of the CL)
    ax_cf.add_patch(Polygon(spray_tie_loop(0, 0, SPRAY_MANIFOLD_TIE_T / 2), closed=True, fill=False, ec=C_TIE,
                            lw=0.9, ls=(0, (4, 2)), zorder=2.5))
    # tee run body (end-on) round the manifold, branch barb +Yd
    ax_cf.add_patch(Circle((py, zc), SPRAY_FEED_TEE_D / 2, fc=C_FIT, ec=C_FRAME, lw=1.0, zorder=4))
    ax_cf.add_patch(Circle((py, zc), POLY_ID / 2, fc=C_WATER, ec=C_FRAME, lw=0.5, alpha=0.5, zorder=4.1))
    ax_cf.add_patch(Rectangle((py + SPRAY_FEED_TEE_D / 2 - 2, zc - br), SPRAY_FEED_TEE_BRANCH - SPRAY_FEED_TEE_D / 2 + 2,
                              2 * br, fc=C_FIT, ec=C_FRAME, lw=0.8, zorder=4.2))
    # 1/2in hose stub over the branch barb and the elbow's horizontal barb
    ax_cf.add_patch(Rectangle((stub0, zc - hr), SPRAY_FEED_STUB_L, 2 * hr, fc=C_HOSE, ec=C_BLUE, lw=1.0, alpha=0.55,
                              zorder=4.5))
    # 90° elbow: horizontal barb (into the stub), body round the corner, vertical barb (into the supply hose)
    ax_cf.add_patch(Rectangle((ey - SPRAY_FEED_ELBOW_LEG, zc - br), SPRAY_FEED_BARB_IN, 2 * br, fc=C_FIT, ec=C_FRAME,
                              lw=0.8, zorder=4.3))
    ax_cf.add_patch(Polygon([(ey - body, zc - SPRAY_FEED_ELBOW_D / 2), (ey + SPRAY_FEED_ELBOW_D / 2, zc - SPRAY_FEED_ELBOW_D / 2),
                             (ey + SPRAY_FEED_ELBOW_D / 2, zc + body), (ey - SPRAY_FEED_ELBOW_D / 2, zc + body),
                             (ey - SPRAY_FEED_ELBOW_D / 2, zc + SPRAY_FEED_ELBOW_D / 2), (ey - body, zc + SPRAY_FEED_ELBOW_D / 2)],
                            closed=True, fc=C_FIT, ec=C_FRAME, lw=1.0, zorder=4.6))
    ax_cf.add_patch(Rectangle((ey - br, zc + body), 2 * br, SPRAY_FEED_BARB_IN, fc=C_FIT, ec=C_FRAME, lw=0.8,
                              zorder=4.3))
    # arm (Sheet 14) from the ball center toward the operator's hand, as built by the 3D; broken at the panel edge
    ball_z = BEAMH + SPRAY_JOINT_BALL_Z
    ux, uz = SPRAY_POLE_HAND_YD - (PROC_TRAY_YD_NEAR + PROC_TRAY_YD_FAR) // 2, SPRAY_POLE_HAND_Z - (SPRAY_BAR_Z_TOP + SPRAY_JOINT_BALL_Z)
    un = math.hypot(ux, uz)
    ux, uz = ux / un, uz / un
    nx, nz = -uz, ux
    ar = SPRAY_ARM_TUBE_OD / 2
    arm_t1 = min((d_yt - 30 - ball_z) / uz, (d_xl + 2 + ar) / ux)
    ax_cf.add_patch(Polygon([(nx * ar, ball_z + nz * ar), (-nx * ar, ball_z - nz * ar),
                             (ux * arm_t1 - nx * ar, ball_z + uz * arm_t1 - nz * ar),
                             (ux * arm_t1 + nx * ar, ball_z + uz * arm_t1 + nz * ar)],
                            closed=True, fc=C_ALUM_FILL, ec=C_FRAME, lw=0.8, zorder=3.0))
    # supply hose (3D route): down the arm, level over the ball joint, then DOWN onto the elbow's vertical barb
    hy0, hz = -SPRAY_FEED_HOSE_ARM_DY, ball_z + SPRAY_FEED_HOSE_RISE
    hose_t1 = min((d_yt - 30 - hz) / uz, (hy0 - d_xl - 2 - hr) / -ux)
    hx_up, hz_up = hy0 + ux * hose_t1, hz + uz * hose_t1
    draw_pipe_path(ax_cf, [hx_up, hy0, ey, ey], [hz_up, hz, hz, zc + body], SPRAY_FEED_HOSE_OD,
                   (SPRAY_FEED_HOSE_OD - SPRAY_FEED_HOSE_ID) / 2, fc=C_HOSE, ec=C_BLUE, bore_fc=C_HOSE,
                   elbow_r=SPRAY_FEED_HOSE_OD, zorder=4.25, lw=1.0)
    for (bx_, bz_), w_ in (((hx_up, hz_up), hr), ((ux * arm_t1, ball_z + uz * arm_t1), ar)):
        ax_cf.plot([bx_ - nx * (w_ + 3), bx_ + nx * (w_ + 3)], [bz_ - nz * (w_ + 3), bz_ + nz * (w_ + 3)],
                   color=C_FRAME, lw=0.8, ls=(0, (3, 1.5)), zorder=8)
    arrow_props = dict(arrowstyle="-|>", color=C_WATER, lw=1.5, mutation_scale=12)
    ax_cf.annotate("", xy=(ey, zc + 4), xytext=(ey, hz - 2 * hr), arrowprops=arrow_props, zorder=8)
    ax_cf.annotate("", xy=(py + 4, zc), xytext=(ey - 6, zc), arrowprops=arrow_props, zorder=8)

    # labels
    leader(ax_cf, py, zc - SPRAY_FEED_TEE_D / 2, py + 14, -24,
           "3/4×3/4×1/2in BARBED TEE\n(DRIPDEPOT 14683), BRANCH +Yd", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_cf, stub0 + SPRAY_FEED_STUB_L / 2, zc - hr, stub0 + 46, zc - 41,
           f"1/2in HOSE STUB, {fmt_mm(SPRAY_FEED_STUB_L)}\n(CUT FROM THE SUPPLY HOSE)", fs=5, color=C_HOSE, font=FONT,
           zorder=20)
    leader(ax_cf, ey + SPRAY_FEED_ELBOW_D / 2, zc + 4, ey + 18, zc + 34,
           "1/2 × 1/2in 90°\nBARBED ELBOW", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_cf, ey + hr, zc + body + 8, ey + 18, zc + 76,
           "1/2in BRAIDED SUPPLY\nHOSE (FROM BV-06,\nDOWN THE ARM)", fs=5, color=C_HOSE, font=FONT, zorder=20)
    leader(ax_cf, -bw2, BEAMH * 0.3, -bw2 - 8, -12, BEAM_SECT_LABEL, fs=5, color=C_FRAME, ha="right", font=FONT,
           zorder=20)
    leader(ax_cf, SPRAY_JOINT_DOME_D / 2, BEAMH + SPRAY_JOINT_FLANGE_T + 4, SPRAY_JOINT_DOME_D / 2 + 14,
           BEAMH + SPRAY_JOINT_FLANGE_T + 8, "igus GFSM-10 BALL JOINT\n4× #10 SELF-DRILLERS → BEAM TOP",
           fs=4.6, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_cf, ux * arm_t1 * 0.8, ball_z + uz * arm_t1 * 0.8, ux * arm_t1 * 0.8 + 26, ball_z + uz * arm_t1 * 0.8 + 6,
           "ARM (SHEET 14)", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_cf, -bw2 - SPRAY_MANIFOLD_TIE_T, BEAMH * 0.75, -bw2 - 12, BEAMH + 18,
           f"NYLON TIE BEYOND\n(±{fmt_mm(SPRAY_MANIFOLD_TIE_X0)} OFF CL)", fs=5, color=C_TIE, ha="right", font=FONT,
           zorder=20)

    # dimensions
    for xw in (py, ey):
        ax_cf.plot([xw, xw], [zc - SPRAY_FEED_TEE_D / 2 if xw == py else zc - SPRAY_FEED_ELBOW_D / 2, -10], **WIT)
    draw_dim_h(ax_cf, py, ey, -8, f"{fmt_mm(SPRAY_FEED_ELBOW_Y)}", fs=5, font=FONT, above=False)

    ax_cf.text((d_xl + d_xr) / 2, d_yt - 1, "CENTER FEED CONNECTION (×1)",
               ha="center", va="top", fontsize=7, color="#CC6600",
               fontweight="bold", **FONT, zorder=20)
    ax_cf.text((d_xl + d_xr) / 2, d_yt - 9, "(SECTION AT THE BEAM CL, LOOKING ALONG X — FITTING SIZES EST.)",
               ha="center", va="top", fontsize=5, color=C_DIM,
               **FONT, zorder=20)

    # ─────────────────────────────────────────────────────────────────────
    # MIDDLE PANEL — NOZZLE CONNECTION: section at a jet station, looking along X (x = Yd from the
    # manifold CL, z = height above the tray floor top). The jet barb pierces the manifold at 3 o'clock,
    # its neck projects sideways and the body drops to an orifice that points down (SPRAY_JET_*).
    # ─────────────────────────────────────────────────────────────────────
    ro, ri = POLY_OD / 2, POLY_ID / 2
    pz = SPRAY_BAR_BEAM_BOT_RISE + BEAMH / 2                 # manifold CL above the floor
    bx1 = -ro                                                # beam face the manifold bears on
    bx0 = bx1 - BEAMH
    neck_x1 = ro + SPRAY_JET_NECK_L
    body_x1 = neck_x1 + SPRAY_JET_BODY_W
    jet_x = neck_x1 + SPRAY_JET_BODY_W / 2
    tip_z = pz - SPRAY_JET_DROP
    n_xl, n_xr = bx0 - 10, body_x1 + 30
    n_yb, n_yt = -14, pz + BEAMH / 2 + 34
    ax_nz.set_aspect("equal")
    ax_nz.set_xlim(n_xl, n_xr)
    ax_nz.set_ylim(n_yb, n_yt)

    # tray floor (raised on its shims) + beam + manifold
    ax_nz.add_patch(Rectangle((n_xl, n_yb), n_xr - n_xl, -n_yb, fc="#E8E4D8", ec=C_FRAME, lw=0.6, hatch="xxx",
                              zorder=2))
    ax_nz.plot([n_xl, n_xr], [0, 0], color=C_FRAME, lw=1.2, zorder=2.1)
    ax_nz.add_patch(Rectangle((bx0, SPRAY_BAR_BEAM_BOT_RISE), BEAMH, BEAMH, fc=C_SS, ec=C_FRAME, lw=1.0, zorder=3))
    ax_nz.add_patch(Rectangle((bx0 + WALL, SPRAY_BAR_BEAM_BOT_RISE + WALL), BEAMH - 2 * WALL, BEAMH - 2 * WALL,
                              fc=C_BG, ec=C_FRAME, lw=0.4, zorder=3.1))
    ax_nz.add_patch(Circle((0, pz), ro, fc=C_POLY, ec=C_FRAME, lw=1.0, zorder=4))
    ax_nz.add_patch(Circle((0, pz), ri, fc=C_WATER, ec=C_FRAME, lw=0.5, alpha=0.35, zorder=4.1))

    # jet: barb through the wall at 3 o'clock (hidden inside), neck out, body down to the orifice
    ax_nz.add_patch(Rectangle((ri - 5, pz - SPRAY_JET_NECK_D / 2 + 1), 5 + POLY_WALL, SPRAY_JET_NECK_D - 2, fill=False,
                              ec=C_NOZZLE, lw=0.8, ls=(0, (3, 2)), zorder=5))
    ax_nz.add_patch(Rectangle((ro, pz - SPRAY_JET_NECK_D / 2), SPRAY_JET_NECK_L, SPRAY_JET_NECK_D, fc=C_NOZZLE,
                              ec=C_FRAME, lw=0.8, zorder=6))
    ax_nz.add_patch(Rectangle((neck_x1, tip_z), SPRAY_JET_BODY_W, SPRAY_JET_DROP + SPRAY_JET_NECK_D / 2, fc=C_NOZZLE,
                              ec=C_FRAME, lw=1.0, zorder=6))
    ax_nz.add_patch(Rectangle((jet_x - 0.8, tip_z - 0.6), 1.6, 0.8, fc=C_WATER, ec=C_FRAME, lw=0.4, zorder=6.5))
    fan = tip_z * np.tan(np.radians(22.5))
    for dx, a_ in ((-fan, 0.6), (fan, 0.6), (0, 0.35)):
        ax_nz.plot([jet_x, jet_x + dx], [tip_z, 0], color=C_WATER, lw=1.0, alpha=a_, zorder=5.5)
    ax_nz.annotate("", xy=(neck_x1 + 1, pz), xytext=(ri - 2, pz), arrowprops=arrow_props, zorder=8)

    # labels
    leader(ax_nz, ro * 0.5, pz + ro * 0.87, ro + 6, pz + ro + 10, '3/4" LDPE POLY\nMANIFOLD',
           fs=5, color=C_POLY, font=FONT, zorder=20)
    leader(ax_nz, body_x1, pz, body_x1 + 4, pz + 9, "90° DOWN-JET (DIG 110B)\nBARB AT 3 O'CLOCK,\nORIFICE DOWN",
           fs=5, color=C_NOZZLE, font=FONT, zorder=20)
    leader(ax_nz, ro - POLY_WALL / 2, pz - 0.5, bx0 + 12, SPRAY_BAR_BEAM_BOT_RISE / 2,
           f"JET HOLE IN THE {fmt_mm(POLY_WALL)} WALL:\nPUNCH WITH THE 1/4in BARB\nHOLE PUNCH (spray-hole-punch)",
           fs=5, color="#CC0000", font=FONT, zorder=20, relpos=(1, 0.5))
    leader(ax_nz, bx0 + BEAMH / 2, SPRAY_BAR_BEAM_BOT_RISE + BEAMH, bx0 + 6, n_yt - 18, BEAM_SECT_LABEL,
           fs=5, color=C_FRAME, font=FONT, zorder=20)
    ax_nz.text(bx0 + 2, -7, "TRAY FLOOR (TOP)", ha="left", va="center", fontsize=4.5, color=C_DIM,
               bbox=_bbox, **FONT, zorder=15)

    # dimensions
    draw_dim_v(ax_nz, body_x1 + 3, 0, tip_z, f"{fmt_mm(SPRAY_JET_TIP_RISE)}\nJET TIP", fs=4.5,
               font=FONT, right=True, lbl_bg=True)
    draw_dim_v(ax_nz, bx0 - 3, 0, SPRAY_BAR_BEAM_BOT_RISE, f"{fmt_mm(SPRAY_BAR_BEAM_BOT_RISE)}\nBEAM CLR", fs=4.5, font=FONT, lbl_bg=True)
    for xw in (0, jet_x):
        ax_nz.plot([xw, xw], [pz, pz + ro + 4], **WIT)
    draw_dim_h(ax_nz, 0, jet_x, pz + ro + 3, f"{fmt_mm(SPRAY_JET_Y_OFF)}", fs=4.5, font=FONT)
    ax_nz.plot([jet_x + 1, body_x1 + 16], [pz, pz], **WIT)
    draw_dim_v(ax_nz, body_x1 + 14, tip_z, pz, f"{fmt_mm(SPRAY_JET_DROP)}", fs=4.5, font=FONT,
               right=True)

    ax_nz.text((n_xl + n_xr) / 2, n_yt - 1, "NOZZLE CONNECTION",
               ha="center", va="top", fontsize=7, color="#CC6600",
               fontweight="bold", **FONT, zorder=20)
    ax_nz.text((n_xl + n_xr) / 2, n_yt - 6, f"(SECTION AT A JET, LOOKING ALONG X — TYP. ×{N_NOZZLES}; JET SIZES EST.)",
               ha="center", va="top", fontsize=5, color=C_DIM,
               **FONT, zorder=20)


    # ─────────────────────────────────────────────────────────────────────
    # RIGHT PANEL — ARM TUBE: HOSE ZIP-TIE BUNDLING (elevation)
    # The 1/2" feed hose runs tangent up the 1in 6061 arm tube (ball joint → pool
    # pole) and is bound to it by zip-tie loops at ~200mm (report §4.4). Shown
    # straight; the arm articulates at the ball joint on the beam top.
    # ─────────────────────────────────────────────────────────────────────
    p_xl, p_xr = -78, 96
    ax_pole.set_xlim(p_xl, p_xr)
    ax_pole.set_ylim(-72, 1010)

    ARM_OD = SPRAY_ARM_TUBE_OD               # 1in OD × 0.065in wall 6061-T6 (spray-arm-tube)
    ARM_L = SPRAY_ARM_TUBE_L                 # arm cut length (Sheet 14)
    HOSE_OD2 = 16
    arm_z0 = 30                              # arm bottom (ball joint)
    arm_z1 = arm_z0 + ARM_L                  # arm top → pole
    pole_z1 = 905                            # pole drawn to here (handle base)
    hose_x = ARM_OD / 2 + HOSE_OD2 / 2       # hose center, tangent to the arm
    hose_l = hose_x - HOSE_OD2 / 2
    hose_r = hose_x + HOSE_OD2 / 2
    hose_top = arm_z1 + 40                   # hose leaves the arm here, back to BV-06
    zt_zs = [130, 330, 510]                  # zip-tie loops @ ~200mm along the arm

    # beam-top reference strip + manifold + ball joint at the base
    ax_pole.add_patch(Rectangle((p_xl + 5, -60), p_xr - p_xl - 10, 12,
                      fc=C_ALUM_FILL, ec=C_FRAME, lw=0.8, hatch="///", zorder=2))
    ax_pole.add_patch(Rectangle((hose_x - 17, -46), 36, 34,
                      fc=C_WATER, ec=C_FRAME, lw=1.0, alpha=0.85, zorder=4))   # manifold
    ax_pole.plot([hose_x, hose_x, hose_x + 1], [arm_z0 + 8, -10, -12],
                 color=C_BLUE, lw=2.2, alpha=0.6, zorder=5)                    # flex into manifold
    ax_pole.add_patch(Circle((0, arm_z0), 12, fc="#C8B070", ec=C_FRAME, lw=1.0, zorder=6))  # ball joint

    # arm tube + telescoping pool pole above it + tangent feed hose
    ax_pole.add_patch(Rectangle((-ARM_OD / 2, arm_z0), ARM_OD, ARM_L,
                      fc=C_ALUM_FILL, ec=C_FRAME, lw=1.2, zorder=4))
    ax_pole.add_patch(Rectangle((-ARM_OD / 2, arm_z1), ARM_OD, pole_z1 - arm_z1,
                      fc="#DDE4EA", ec=C_FRAME, lw=1.2, zorder=4))
    for zz in (720, 735):                                                      # telescope break
        ax_pole.plot([-ARM_OD / 2, ARM_OD / 2], [zz, zz + 8], color=C_FRAME, lw=0.7, zorder=4.6)
    ax_pole.add_patch(Rectangle((hose_l, arm_z0 + 8), HOSE_OD2, hose_top - (arm_z0 + 8),
                      fc=C_HOSE, ec=C_BLUE, lw=1.0, alpha=0.6, zorder=5))
    ax_pole.plot([hose_x, hose_x + 20, p_xr - 8], [hose_top, hose_top + 30, hose_top + 50],
                 color=C_BLUE, lw=6, alpha=0.45, solid_capstyle="butt", zorder=5)  # hose leaves toward BV-06

    # UV-black zip-tie loops binding arm + hose
    for zt in zt_zs:
        ax_pole.add_patch(Rectangle((-ARM_OD / 2 - 5, zt - 3),
                          (hose_r + 5) - (-ARM_OD / 2 - 5), 6,
                          fc=C_TIE, ec=C_FRAME, lw=0.7, zorder=7))
        ax_pole.add_patch(Rectangle((hose_r + 4, zt - 5), 6, 10,
                          fc=C_TIE, ec=C_FRAME, lw=0.5, zorder=7.5))        # tie head

    # T-handle at the operator end
    ax_pole.add_patch(Rectangle((-ARM_OD / 2, pole_z1 - 6), ARM_OD, 12,
                      fc=C_ALUM_FILL, ec=C_FRAME, lw=1.0, zorder=5))
    ax_pole.add_patch(Rectangle((-55, pole_z1 + 6), 110, 12,
                      fc="#B0B0B8", ec=C_FRAME, lw=1.0, zorder=5))

    # labels + dims
    leader(ax_pole, 0, 420, p_xl + 24, 470,
           f"{fmt_in(ARM_OD)} OD\n({fmt_dia(ARM_OD)}) 6061 AL\nARM TUBE", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_pole, 0, 800, p_xl + 30, 840,
           "TELESCOPING\nPOOL POLE", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_pole, hose_x, 240, p_xr - 50, 270,
           "1/2\" FEED HOSE\n(TANGENT TO ARM)", fs=5, color=C_BLUE, font=FONT, zorder=20)
    leader(ax_pole, p_xr - 20, hose_top + 46, p_xr - 50, hose_top + 110,
           "TO BV-06", fs=5, color=C_BLUE, font=FONT, zorder=20)
    leader(ax_pole, hose_r + 7, zt_zs[1], p_xr - 50, zt_zs[1] + 85,
           "UV-BLACK ZIP-TIE LOOP\n(@ ~200mm)", fs=5, color=C_OUT, font=FONT, zorder=20)
    leader(ax_pole, 0, pole_z1 + 12, p_xl + 30, pole_z1 - 30,
           "T-HANDLE", fs=5, color=C_FRAME, font=FONT, zorder=20)
    leader(ax_pole, 0, arm_z0, p_xl + 40, 80,
           "BALL JOINT +\nMANIFOLD\n(BEAM TOP)", fs=5, color="#A06000", font=FONT, zorder=20,)
    draw_dim_v(ax_pole, p_xl + 34, zt_zs[0], zt_zs[1], "~200mm", fs=5, font=FONT)
    draw_dim_v(ax_pole, p_xl + 14, arm_z0, arm_z1, f"ARM {fmt_mm(ARM_L)} (SHEET 14)",
               fs=5, font=FONT)

    ax_pole.text((p_xl + p_xr) / 2, 1002, "ARM TUBE — HOSE BUNDLING",
                 ha="center", va="top", fontsize=7, color="#CC6600",
                 fontweight="bold", **FONT, zorder=20)
    ax_pole.text((p_xl + p_xr) / 2, 960, "(zip-tie loops @ ~200mm · arm shown straight)",
                 ha="center", va="top", fontsize=5, color=C_DIM, **FONT, zorder=20)

    # ── Title block ──────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 7 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BAR ASSEMBLY",
                subtitle="DETAIL B — CENTER FEED · NOZZLE · ARM-TUBE HOSE BUNDLING",
                scale_note="SCALE 2:1 — AXES IN mm",
                height=0.7)

    _save(fig, "spray-bar-sheet7")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 8 — Detail C: Tray seam shingle-lap joint (×2 seams)
# ═════════════════════════════════════════════════════════════════════════════
def _wing_pts(x0, y_in, y_out, ywheel):
    """Plan outline of a left-end wing (outboard edge x0): the inboard edge is notched round the axle head."""
    x1, n = x0 + SPRAY_CARRIAGE_WING_W, SPRAY_WING_NOTCH_W / 2 * (1 if y_out > y_in else -1)
    xn = x1 - SPRAY_WING_NOTCH_D
    return [(x0, y_in), (x1, y_in), (x1, ywheel - n), (xn, ywheel - n), (xn, ywheel + n), (x1, ywheel + n), (x1, y_out), (x0, y_out)]


def draw_sheet8():
    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.05, 0.30, 0.90, 0.60])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")

    C_SS = "#B8C0C8"; C_SIL = "#C88070"; C_BOLT_L = "#505058"
    T = 5             # exaggerated panel thickness (real 1.5mm / 16 ga)
    SIL = 1.6         # exaggerated silicone bed
    LAP = PROC_TRAY_SEAM_LAP    # real lap overlap (mm)
    EXT = 85          # drawn panel run either side of the lap
    seam = 0          # the middle (under) panel's cut edge = start of the lap
    z_r = 0.0         # middle (under) panel top-surface Z
    z_l = z_r + SIL   # end (over) panel bottom — sits on the silicone bed
    yds = PROC_TRAY_SEAM_BOLT_YDS
    (s1a, s1b), (s2a, s2b) = PROC_TRAY_SEAMS_X

    ax.set_xlim(seam - 92, seam + 92)
    ax.set_ylim(-42, 46)

    # Middle (under) panel — laid first, its cut edge at the start of the lap
    ax.add_patch(Rectangle((seam, z_r - T), LAP + EXT / 2, T, fc=C_SS, ec=C_FRAME, lw=1.3, zorder=4))
    # Silicone bed in the overlap
    ax.add_patch(Rectangle((seam, z_r), LAP, SIL, fc=C_SIL, ec="none", zorder=5))
    # End (over) panel — laps OVER to seam+LAP, on the silicone bed
    ax.add_patch(Rectangle((seam - EXT, z_l), EXT + LAP, T, fc=C_SS, ec=C_FRAME, lw=1.3, zorder=6))
    # Top silicone bead sealing the lap-edge step
    ax.add_patch(Polygon([(seam + LAP, z_l + T), (seam + LAP + 7, z_r), (seam + LAP, z_r)],
                 closed=True, fc=C_SIL, ec="none", zorder=6.5))

    # M6×16 bolt PROC_TRAY_SEAM_BOLT_EDGE in from the over-panel edge, head UP + 316 oversized washer + nyloc underneath
    bx = seam + LAP - PROC_TRAY_SEAM_BOLT_EDGE
    sb, sn = FASTENERS["93635A210"], FASTENERS["94205A250"]          # seam bolt + nyloc at catalog size (the sheet T is exaggerated)
    tail = z_r - T - TRAY_SEAM_WASHER_T - sn["h"] - sb["d"] / 2
    ax.add_patch(Rectangle((bx - sb["d"] / 2, tail), sb["d"], (z_l + T) - tail,
                 fc=C_BOLT_L, ec=C_FRAME, lw=0.5, zorder=7))            # shaft
    ax.add_patch(Rectangle((bx - sb["head_af"] / 2, z_l + T), sb["head_af"], sb["head_h"], fc=C_BOLT_L, ec=C_FRAME, lw=0.8, zorder=8))   # head
    ax.add_patch(Rectangle((bx - TRAY_SEAM_WASHER_OD / 2, z_r - T - TRAY_SEAM_WASHER_T), TRAY_SEAM_WASHER_OD, TRAY_SEAM_WASHER_T, fc="#909098", ec=C_FRAME, lw=0.6, zorder=8))  # M6 oversized washer (316)
    ax.add_patch(Rectangle((bx - sn["af"] / 2, z_r - T - TRAY_SEAM_WASHER_T - sn["h"]), sn["af"], sn["h"],
                 fc="#707078", ec=C_FRAME, lw=0.8, zorder=8))  # M6 nyloc

    # Gutter water: runs toward the center pickup, over the lap and down off its edge
    zw = z_l + T + 18
    ax.plot([seam - 60, seam + LAP + 3], [zw, zw], color=C_BLUE, lw=1.6, zorder=9)
    ax.annotate("", xy=(seam + LAP + EXT / 2 - 5, z_r + 4), xytext=(seam + LAP + 3, zw),
                arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.6, shrinkA=0), zorder=9)
    ax.text(seam - 60, zw + 3,
            f"GUTTER WATER → toward the center pickup (1:{round(1 / PROC_TRAY_GUTTER_SLOPE)}) — "
            "over the lap, then down off its edge",
            ha="left", va="bottom", fontsize=6.5, color=C_BLUE, **FONT)

    # Labels
    leader(ax, seam - 45, z_l + T, seam - 72, z_l + T + 8,
           "END PANEL (outer)\nlaps OVER — shingle", fs=6.5, color=C_FRAME, font=FONT)
    leader(ax, seam + 55, z_r - T, seam + 60, z_r - T - 13, "MIDDLE PANEL\n(laid first)", fs=6.5, color=C_FRAME, font=FONT)
    leader(ax, seam + LAP * 0.8, z_r + SIL / 2, seam + 34, z_r - 22,
           "SILICONE BED (lap)\n+ top bead (step)", fs=6.5, color="#a04030", font=FONT)
    leader(ax, bx - 3, z_r - T - 6, bx - 34, z_r - T - 16,
           f"M6×16 316 SS, head UP + 316\nwasher + nyloc under — {len(yds)} per seam", fs=6.5, color=C_BOLT_L, font=FONT)

    # Dims
    draw_dim_h(ax, seam, seam + LAP, z_l + T + 7, f"{fmt_mm(LAP)} LAP", fs=6, font=FONT)
    draw_dim_v(ax, seam - 82, z_l, z_l + T, "", fs=5.5, font=FONT)
    ax.text(seam - 87, z_l + T / 2, fmt_mm(TRAY_FLOOR_Z), ha="right", va="center", fontsize=5.5, color=C_DIM, **FONT)

    ax.text(seam, 42, "TRAY SEAM LAP JOINT (×2 SEAMS) — SECTION ACROSS SEAM 1 IN THE GUTTER",
            ha="center", va="top", fontsize=8, color=C_FRAME, fontweight="bold", **FONT)
    ax.text(seam, 37, f"(X / gutter plane at Yd {fmt_mm(yds[0])}, through the gutter bolt · looking from the near rim · "
            "panel thickness exaggerated ~3×, gutter fall not drawn · SEAM 2 mirrors it)",
            ha="center", va="top", fontsize=5.5, color=C_DIM, **FONT)

    # Notes
    ax_n = fig.add_axes([0.05, 0.10, 0.90, 0.20]); ax_n.axis("off")
    ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100)
    pitch = yds[2] - yds[1]
    draw_notes(ax_n, [
        "TRAY SEAM NOTES:",
        f"1. The pan is 3 × 16 ga (0.060in) 316 or 304 SS panels, each from one 60 × 120in sheet, joined in the field at 2 laps of "
        f"{fmt_mm(LAP)}: SEAM 1 at container X{fmt_num(s1a)}–{fmt_num(s1b)}, SEAM 2 at X{fmt_num(s2a)}–{fmt_num(s2b)}.",
        "2. Shingle lay-up: the MIDDLE panel goes down first and each END panel laps OVER it — in the gutter the water runs "
        "toward the center pickup and "
        f"drops off each lap edge: the end panels lie {fmt_mm(PROC_TRAY_LAP_DROP)} higher than the middle one, so the metal never rises on its way. SEAM 2 mirrors SEAM 1 (right end panel over, water "
        "running right → left).",
        f"3. On the main floor the 1:{round(1 / PROC_TRAY_SLOPE)} fall runs ALONG the seams (Yd, toward the "
        "near rim), so the lap edge is not a dam.",
        "4. Silicone bed through the full lap + a top bead along the lap edge = the seam seal; the over-panel's rim notch at "
        "each seam end is silicone-filled.",
        f"5. {len(yds)}× M6×16 316 SS per seam ({PROC_TRAY_SEAM_BOLT_N} total), head UP, 316 washer + nyloc underneath; "
        f"Ø6.6 holes in a row {fmt_mm(PROC_TRAY_SEAM_BOLT_EDGE)} in from the over-panel's cut edge at Yd "
        f"{fmt_num(yds[0])} (gutter floor), {fmt_num(yds[1])}, {fmt_num(yds[2])} … {fmt_mm(yds[-1])} from the near rim "
        f"({fmt_mm(pitch)} pitch). Grip ≈ 4mm (2 × {fmt_mm(TRAY_FLOOR_Z)} sheet + bed).",
        f"6. The end panel's gutter step is bent {fmt_mm(PROC_TRAY_GUTTER_W_END)} from the near edge, the middle panel's {fmt_mm(PROC_TRAY_GUTTER_W)}: one "
        f"sheet + the {fmt_mm(PROC_TRAY_SEAM_BED)} bed apart, so the two steps nest in the lap with silicone between them.",
        f"7. No joggle: the end panel is folded flat and its sheet bends down {fmt_mm(PROC_TRAY_LAP_DIP)} onto the lap over its last {fmt_mm(PROC_TRAY_LAP_CLIMB)}.",
    ], 2, 96, spacing=15, fs=7, title_fs=7.5, color=C_DIM, title_color=C_FRAME, font=FONT, width=92, pad_x=1.5, pad_y=4)

    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 8 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING TRAY",
                subtitle=f"SEAM SHINGLE-LAP JOINT (×{PROC_TRAY_PANEL_N - 1} SEAMS)",
                scale_note="SECTION · AXES IN mm · THICKNESS EXAGGERATED",
                height=0.7)
    _save(fig, "spray-bar-sheet8")


# ═════════════════════════════════════════════════════════════════════════════
# Shared helpers
# ═════════════════════════════════════════════════════════════════════════════

def _save(fig, stem):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, f"{stem}.png")
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")


# ═════════════════════════════════════════════════════════════════════════════
# Main
# ═════════════════════════════════════════════════════════════════════════════

def draw_sheet9():
    # ── part data (all from tbs_constants; local fab choices flagged) ──────────
    SPAN  = SPRAY_BEAM_TUBE_L               # beam tube cut length; datum A = the left tube end
    N     = SPRAY_BAR_N_NOZZLES             # nozzle saddle-tees
    PITCH = SPRAY_BAR_NOZZLE_PITCH          # 100 — nozzle pitch
    FIRST = SPRAY_NOZZLE_X_L - SPRAY_BEAM_TUBE_X_L   # first-nozzle offset from each tube end
    APEX  = SPRAY_MANIFOLD_END_IN_TUBE      # manifold fold apex from each tube end
    TIES  = [t - SPRAY_BEAM_TUBE_X_L for t in spray_manifold_tie_xs()[1:SPRAY_MANIFOLD_TIES_SIDE + 1]]   # left-half tie stations
    HALF  = SPAN / 2                        # centerline
    BW, BH, BT = SPRAY_BAR_BEAM_W, SPRAY_BAR_BEAM_H, SPRAY_BAR_BEAM_T
    POLY  = SPRAY_BAR_POLY_OD               # 25 — manifold OD
    # Single CENTER feed into the over-bored manifold (no multi-point feed fan) — report §3.3
    CLAMP_X    = SPRAY_CARRIAGE_FOOT_W / 2    # carriage station: the cheek + wing are flush with the tube end

    # split scale (long member): 1:11 horizontal, mild vertical exaggeration for the callout lanes
    SC_H, SC_V = 11.0, 8.0
    def sx(mm): return mm / SC_H
    def sz(mm): return mm / SC_V

    fig = plt.figure(figsize=(15, 9))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.04, 0.30, 0.66, 0.64])
    ax.set_facecolor(C_BG)
    ax.set_aspect("equal")
    ax.axis("off")

    x0, x1 = sx(-180), sx(HALF + 110)
    ax.set_xlim(x0, x1)
    ax.set_ylim(sz(-760), sz(720))

    # beam datum centre-line (Z of beam mid)
    bz_mid = 0.0
    bz_top = bz_mid + BH / 2
    bz_bot = bz_mid - BH / 2

    # ── beam side elevation (left end 0 → centreline HALF) ────────────────────
    ax.add_patch(Rectangle((sx(0), sz(bz_bot)), sx(HALF) - sx(0), sz(bz_top) - sz(bz_bot),
                           fill=False, ec=C_FRAME, lw=1.4, zorder=6))

    # side manifold (3/4in poly) running along the inboard face, just below the beam, from its fold-back apex
    mz = bz_bot - 30
    ax.add_patch(Rectangle((sx(APEX), sz(mz - POLY / 2)), sx(HALF + 40) - sx(APEX),
                           sz(POLY), fill=False, ec=C_FRAME, lw=1.0, zorder=5))
    ax.add_patch(Rectangle((sx(APEX), sz(mz - POLY / 2)), sx(SPRAY_MANIFOLD_TAIL), sz(POLY), fc=C_POLY, ec=C_FRAME,
                           lw=0.8, alpha=0.5, zorder=5.1))       # fold-back + tail
    ax.add_patch(Rectangle((sx(APEX + SPRAY_MANIFOLD_FOLD_L), sz(mz - POLY / 2 - 8)), sx(SPRAY_MANIFOLD_CLIP_T),
                           sz(POLY + 16), fc="#B0B0B8", ec=C_FRAME, lw=0.8, zorder=5.2))   # figure-8 clamp
    # manifold ties (beam + manifold), left half
    for tx in TIES:
        ax.add_patch(Rectangle((sx(tx) - 1.2, sz(mz - POLY / 2 - 4)), 2.4, sz(bz_top + 4) - sz(mz - POLY / 2 - 4),
                               fc=C_TIE, ec="none", zorder=7.5))

    # ── nozzle saddle-tee ticks (left half: FIRST .. HALF step PITCH) ──────────
    nz = mz - POLY / 2
    nx = FIRST
    while nx <= HALF + 1:
        ax.plot([sx(nx), sx(nx)], [sz(nz), sz(nz - 45)], color=C_FRAME, lw=1.0, zorder=7)
        ax.add_patch(Circle((sx(nx), sz(nz - 55)), sz(16), fill=False, ec=C_FRAME, lw=0.9, zorder=7))
        nx += PITCH

    # ── single center feed tee (at the beam centerline; branch + 90° elbow point toward the viewer, +Yd) ─────
    ax.add_patch(Rectangle((sx(HALF - SPRAY_FEED_TEE_L / 2), sz(mz - SPRAY_FEED_TEE_D / 2)), sx(SPRAY_FEED_TEE_L),
                           sz(SPRAY_FEED_TEE_D), facecolor="white", ec=C_FRAME, lw=1.1, zorder=8))
    ax.plot([sx(HALF), sx(HALF)], [sz(mz), sz(mz + SPRAY_FEED_ELBOW_LEG + 60)], color=C_HOSE, lw=2.0, zorder=8.1)

    # ── carriage-clamp station near the left end (bracket over the beam) ───────
    ax.add_patch(Rectangle((sx(CLAMP_X) - sz(70), sz(bz_top)), sz(140), sz(70),
                           fill=False, ec=C_FRAME, lw=1.2, zorder=8))
    leader(ax, sx(CLAMP_X), sz(bz_top + 70), sx(CLAMP_X + 130), sz(bz_top + 200),
           f"WHEEL-CARRIAGE STATION — 304 cheeks (Sheet 12)\n2× {fmt_dia(SPRAY_CHEEK_HOLE_D)} THRU BOTH WALLS, "
           f"{fmt_mm(SPRAY_CHEEK_BOLT_EDGE)} + {fmt_mm(SPRAY_CHEEK_BOLT_EDGE + SPRAY_CHEEK_BOLT_XP)} from the tube end,\n"
           f"{fmt_mm(SPRAY_BAR_BEAM_TOP_RISE - SPRAY_CHEEK_BOLT_RISE)} under the beam top · carriage wings — Sheet 10",
           fs=6.2, color=C_FRAME, font=FONT, zorder=15)

    # ── ball-joint mount at the centreline (top face, 4 self-tap screws) ───────
    ax.add_patch(Rectangle((sx(HALF) - sz(55), sz(bz_top)), sz(55), sz(60),
                           fill=False, ec=C_FRAME, lw=1.2, zorder=8))
    leader(ax, sx(HALF), sz(bz_top + 60), sx(HALF + 60), sz(bz_top + 150),
           "BALL-JOINT MOUNT @ CL (beam center)\nigus GFSM-10 38mm flange ·\n4× #10 SS self-drill, 26mm square",
           fs=6.2, color=C_FRAME, font=FONT, zorder=15)

    # ── symmetry / break at the centreline ────────────────────────────────────
    ax.plot([sx(HALF), sx(HALF)], [sz(bz_bot - 300), sz(bz_top + 240)],
            color=C_FRAME, lw=1.0, ls=(0, (6, 3, 1, 3)), zorder=9)   # centreline
    # break zigzag
    byu, byl = sz(bz_top + 90), sz(bz_bot - 90)
    bx = sx(HALF)
    ax.plot([bx - sz(26), bx, bx - sz(26), bx, bx - sz(26)],
            [byl, (byl + byu) / 2 - sz(30), (byl + byu) / 2, (byl + byu) / 2 + sz(30), byu],
            color=C_FRAME, lw=1.0, zorder=10)
    ax.text(sx(HALF), sz(bz_top + 250), "CL  SYMMETRIC — RIGHT HALF MIRRORS",
            fontsize=6.6, fontweight="bold", color=C_FRAME, ha="center", va="bottom", **FONT, zorder=15)

    # ── datum flag at the left beam end (lower-left, clear of the nozzle row) ──
    ax.text(sx(-8), sz(bz_bot - 70), "DATUM A\nBEAM END (X0)", fontsize=6.0, color=C_FRAME,
            ha="right", va="top", **FONT, zorder=15)

    # ── dimensions ────────────────────────────────────────────────────────────
    # overall cut length (full span, broken)
    draw_dim_h(ax, sx(0), sx(HALF), sz(bz_top + 620), f"{fmt_mm(SPAN)}  (FULL BEAM CUT LENGTH — BROKEN AT CL)", fs=7.2, font=FONT, above=True)
    # ball-joint at centreline
    draw_dim_h(ax, sx(0), sx(HALF), sz(bz_top + 470), f"{fmt_mm(HALF)}  (BALL-JOINT @ CL)", fs=6.5, font=FONT, above=True)
    # manifold apex, first nozzle, first tie from the datum end; nozzle + tie pitches
    ax.plot([sx(0), sx(0)], [sz(bz_bot - 65), sz(bz_bot - 580)], **WIT)
    ax.plot([sx(APEX), sx(APEX)], [sz(mz - POLY / 2), sz(bz_bot - 200)], **WIT)
    ax.plot([sx(FIRST), sx(FIRST)], [sz(nz - 55), sz(bz_bot - 300)], **WIT)
    ax.plot([sx(TIES[0]), sx(TIES[0])], [sz(mz - POLY / 2 - 4), sz(bz_bot - 560)], **WIT)
    draw_dim_h(ax, sx(0), sx(APEX), sz(bz_bot - 180), f"{fmt_mm(APEX)}  (MANIFOLD END — FOLD APEX)", fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, sx(0), sx(FIRST), sz(bz_bot - 280), f"{fmt_mm(FIRST)}  (1ST NOZZLE)", fs=6.3, font=FONT, above=False)
    pitch_wit = [sz(nz - 55), sz(bz_bot - 400)]     # nozzle-ring bottom → the pitch dim line
    ax.plot([sx(FIRST + PITCH), sx(FIRST + PITCH)], pitch_wit, **WIT)
    ax.plot([sx(FIRST + 2 * PITCH), sx(FIRST + 2 * PITCH)], pitch_wit, **WIT)
    draw_dim_h(ax, sx(FIRST + PITCH), sx(FIRST + 2 * PITCH), sz(bz_bot - 380),
               f"{fmt_mm(PITCH)}  (NOZZLE PITCH — TYP, {N} NOZZLES)", fs=6.3, font=FONT, above=False)
    draw_dim_h(ax, sx(0), sx(TIES[0]), sz(bz_bot - 540), f"{fmt_mm(TIES[0])}  (1ST PITCH TIE)", fs=6.3, font=FONT, above=False)
    ax.plot([sx(TIES[1]), sx(TIES[1])], [sz(mz - POLY / 2 - 4), sz(bz_bot - 660)], **WIT)
    draw_dim_h(ax, sx(TIES[0]), sx(TIES[1]), sz(bz_bot - 640),
               f"{fmt_mm(SPRAY_MANIFOLD_TIE_PITCH)}  (TIE PITCH — TYP, {SPRAY_MANIFOLD_TIES} TIES, MID-GAP BETWEEN NOZZLES)", fs=6.3, font=FONT, above=False)
    ax.plot([sx(TIES[-1]), sx(TIES[-1])], [sz(mz - POLY / 2 - 4), sz(bz_bot - 460)], **WIT)
    draw_dim_h(ax, sx(TIES[-1]), sx(HALF), sz(bz_bot - 440), f"{fmt_mm(SPRAY_MANIFOLD_TIE_X0)}  (TIE OFF CL)", fs=6.0, font=FONT, above=False)
    # single center feed callout
    leader(ax, sx(HALF - SPRAY_FEED_TEE_L / 2), sz(mz - SPRAY_FEED_TEE_D / 2), sx(HALF - 700), sz(bz_bot - 300),
           "SINGLE CENTER FEED — barbed tee, branch +Yd,\n90° barbed elbow + 1/2in hose (Sheet 7)", fs=6.5,
           color="#CC6600", font=FONT, zorder=15)
    # carriage station from datum
    ax.plot([sx(SPRAY_CARRIAGE_FOOT_W), sx(SPRAY_CARRIAGE_FOOT_W)], [sz(bz_top + 70), sz(bz_top + 330)], **WIT)
    draw_dim_h(ax, sx(0), sx(SPRAY_CARRIAGE_FOOT_W), sz(bz_top + 330),
               f"{fmt_in(SPRAY_CARRIAGE_FOOT_W)} CHEEK + WING, FLUSH WITH THE TUBE END", fs=6.3, font=FONT, above=True)

    # ── beam section inset (A-A: square tube + side manifold) ─────────────────
    axs = fig.add_axes([0.73, 0.50, 0.17, 0.38])
    axs.set_facecolor(C_BG); axs.set_aspect("equal"); axs.axis("off")
    axs.set_xlim(-BW / 2 - 14, BW / 2 + POLY + 16)
    axs.set_ylim(-BH / 2 - 16, BH / 2 + 28)
    axs.add_patch(Rectangle((-BW / 2, -BH / 2), BW, BH, fill=False, ec=C_FRAME, lw=1.5))
    axs.add_patch(Rectangle((-BW / 2 + BT, -BH / 2 + BT), BW - 2 * BT, BH - 2 * BT, fill=False, ec=C_FRAME, lw=1.0))
    axs.add_patch(Circle((BW / 2 + POLY / 2, -BH / 2 + POLY / 2), POLY / 2, fill=False, ec=C_FRAME, lw=1.2))
    draw_dim_h(axs, -BW / 2, BW / 2, BH / 2 + 7, f"{fmt_stock(BW)}", fs=5.6, font=FONT, above=True)
    draw_dim_v(axs, -BW / 2 - 7, -BH / 2, BH / 2, f"{fmt_stock(BH)}", fs=5.6, font=FONT)
    leader(axs, BW / 2 + POLY / 2, -BH / 2 + POLY / 2, BW / 2 + 2, BH / 2 + 4,
           f"{fmt_dia(POLY)} LDPE\nMANIFOLD", fs=5.2, color=C_FRAME, font=FONT)
    leader(axs, -BW / 2 + BT, 0, -BW / 2 - 10, -BH / 2 - 10, f"t={BT / 25.4:.3f}in ({fmt_mm(BT)})", fs=5.2, color=C_FRAME, font=FONT)
    axs.text(0, BH / 2 + 22, "SECTION A-A", fontsize=6.4, fontweight="bold", ha="center", va="bottom", color=C_FRAME, **FONT)

    # ── PRE-CAMBER detail: the beam bottom face against a string line, rise exaggerated ×CAMBER_EXAG ──────────
    CAMBER_EXAG = 30
    axc = fig.add_axes([0.665, 0.07, 0.32, 0.33])
    axc.set_facecolor(C_BG); axc.set_aspect("equal"); axc.axis("off")
    axc.set_xlim(-260, SPAN + 260)
    axc.set_ylim(-700, SPRAY_BEAM_CAMBER * CAMBER_EXAG + 700)
    rise = lambda x: SPRAY_BEAM_CAMBER * (1 - (2 * x / SPAN - 1) ** 2)
    xs_c = np.linspace(0, SPAN, 61)
    axc.plot(xs_c, [rise(x) * CAMBER_EXAG for x in xs_c], color=C_FRAME, lw=2.0, zorder=6)
    axc.plot([0, SPAN], [0, 0], color=C_DIM, lw=0.8, ls=(0, (5, 3)), zorder=5)
    sup_hw, sup_h = SPAN / 48, SPAN / 28          # end-support (block) symbol, scaled to the span
    for x in (0, SPAN):
        axc.add_patch(Polygon([(x, 0), (x - sup_hw, -sup_h), (x + sup_hw, -sup_h)], closed=True, fill=False,
                              ec=C_FRAME, lw=1.0))
    for frac, lbl in ((0.5, f"{fmt_mm(SPRAY_BEAM_CAMBER)}"),
                      (0.25, f"{fmt_mm(rise(SPAN / 4))}"), (0.75, f"{fmt_mm(rise(3 * SPAN / 4))}")):
        draw_dim_v(axc, frac * SPAN, 0, rise(frac * SPAN) * CAMBER_EXAG, lbl, fs=5.6, font=FONT,
                   right=frac != 0.25)
    draw_dim_h(axc, 0, SPAN, -330, f"{fmt_mm(SPAN)} — ENDS ON BLOCKS", fs=5.6, font=FONT, above=False)
    axc.text(SPAN / 2, SPRAY_BEAM_CAMBER * CAMBER_EXAG + 560,
             f"PRE-CAMBER — COLD-SET ARCH (stress-free, = wet sag)\nBOTTOM FACE vs STRING LINE (X true · rise ×{CAMBER_EXAG})",
             ha="center", va="top", fontsize=6.4, fontweight="bold", color=C_FRAME, **FONT)
    axc.text(SPAN / 2, -470,
             "rise = camber × (1 − (2x/L − 1)²) · cold-set in the jig, top face UP\n"
             f"BENCH ACCEPTANCE: beam on its 2 carriage stations, dry, manifold fitted — mid-span rise to a\n"
             f"string line {fmt_mm(SPRAY_BEAM_BENCH_RISE)} ±{fmt_mm(SPRAY_BEAM_CAMBER_TOL)} "
             f"(sag: dry {fmt_mm(SPRAY_BEAM_SAG_DRY)}, wet {fmt_mm(SPRAY_BEAM_SAG_WET)} over {fmt_mm(SPRAY_BEAM_SPAN)})",
             ha="center", va="top", fontsize=5.2, color=C_FRAME, **FONT)

    # ── datums & tolerances note block ────────────────────────────────────────
    notes = [
        "DATUMS & TOLERANCES:",
        "1. A = left beam end (X0)   ·   datum axis = beam centerline",
        "2. general linear .......... ±1.0mm",
        "3. nozzle-station pitch .... ±0.5mm (non-cumulative)",
        "4. cut length (overall) .... ±1.5mm",
        "5. beam: 304 SS 1½×1½×0.062in sq. tube — both ends OPEN, flush with the carriages",
        f"6. manifold: 3/4\" LDPE ({fmt_dia(POLY)}/{fmt_dia(SPRAY_BAR_POLY_ID)}), cut {fmt_mm(SPRAY_MANIFOLD_CUT_L)} — fold-back ends, figure-8 clamps",
        f"7. manifold held to the beam by {SPRAY_MANIFOLD_TIES} nylon ties ({fmt_in(SPRAY_MANIFOLD_TIE_L)}), head on the outboard face",
        "8. NO beam-wall drilling — the jets side-tap the EXTERNAL manifold; jet holes: punch with the 1/4in barb hole punch (spray-hole-punch)",
        f"9. pre-camber: cold-set {fmt_mm(SPRAY_BEAM_CAMBER)} UP at mid-span · BENCH ACCEPT "
        f"{fmt_mm(SPRAY_BEAM_BENCH_RISE)} ±{fmt_mm(SPRAY_BEAM_CAMBER_TOL)} rise — PRE-CAMBER detail",
    ]
    axn = fig.add_axes([0.045, 0.045, 0.52, 0.20])
    axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, notes, 20, 126, spacing=9, fs=6, font=FONT, width=76, pad_x=2)

    # ── title block ───────────────────────────────────────────────────────────
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.04])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 9 OF {TOTAL_SHEETS}",
                drawing_title="SPRAY BEAM + MANIFOLD LAYOUT",
                subtitle="FULL-LENGTH STATION LAYOUT (X ALONG BEAM)",
                scale_note="BROKEN SYMMETRIC VIEW — ALL DIMS IN mm",
                doc_id="TBS-001 · Spray Bar", height=0.7)

    _save(fig, "spray-bar-sheet9")


def draw_sheet10():
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor(C_BG)
    hd, chd = SPRAY_CARRIAGE_HOLE_D / 2, SPRAY_CHEEK_HOLE_D / 2
    s_y0, s_x0 = WG_WHY - SPRAY_CARRIAGE_SLOT_L / 2, WG_WHX - SPRAY_CARRIAGE_SLOT_W / 2   # slot located corner

    # ── PLAN view (looking down Z — Yd outward → right from datum A, X ↑ from datum B: the −Yd wing at the LEFT beam
    #    end, or the +Yd wing at the right end; the other two are mirrored) + edge section below ──
    ax = fig.add_axes([0.04, 0.22, 0.92, 0.75])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-62, WG_L + 96); ax.set_ylim(-104, WG_W + 46)

    n0, n1, nx = WG_WHY - SPRAY_WING_NOTCH_W / 2, WG_WHY + SPRAY_WING_NOTCH_W / 2, WG_W - SPRAY_WING_NOTCH_D      # axle-head notch, inboard (top) edge
    ax.add_patch(Polygon([(0, 0), (WG_L, 0), (WG_L, WG_W), (n1, WG_W), (n1, nx), (n0, nx), (n0, WG_W), (0, WG_W)], closed=True,
                         fill=False, ec=C_FRAME, lw=1.6, zorder=6))
    draw_dim_h(ax, n0, n1, WG_W + 4, f"{fmt_mm(SPRAY_WING_NOTCH_W)}", fs=5.4, font=FONT)
    leader(ax, n0 + 1, nx, n0 - 26, WG_W + 22, f"AXLE-HEAD NOTCH, {fmt_mm(SPRAY_WING_NOTCH_D)} DEEP,\non the wheel CL (inboard edge only)", fs=5.6, color=C_FRAME, font=FONT, ha="right")
    ax.add_patch(Rectangle((s_y0, s_x0), SPRAY_CARRIAGE_SLOT_L, SPRAY_CARRIAGE_SLOT_W,
                           fill=False, ec=C_FRAME, lw=1.3, zorder=6))
    # wheel footprint (ref) through the slot + beam end (ref)
    ax.add_patch(Rectangle((WG_WHY - WHEEL_DIA / 2, WG_WHX - WHEEL_WIDTH / 2), WHEEL_DIA, WHEEL_WIDTH,
                           fill=False, ec="#8A8A8A", lw=0.8, ls=(0, (6, 3)), zorder=3))
    ax.plot([WG_WHY, WG_WHY], [-4, WG_W + 4], color=C_FRAME, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=5)
    ax.plot([s_y0 - 4, s_y0 + SPRAY_CARRIAGE_SLOT_L + 4], [WG_WHX, WG_WHX], color=C_FRAME, lw=0.5,
            ls=(0, (8, 2, 1, 2)), zorder=5)

    for (hy, hx), r in [(h, hd) for h in WG_SADDLE] + [(h, chd) for h in WG_CLAMP]:
        ax.add_patch(Circle((hy, hx), r, fill=False, ec=C_FRAME, lw=1.1, zorder=8))
        ax.plot([hy - r - 1.5, hy + r + 1.5], [hx, hx], color=C_FRAME, lw=0.4, zorder=8)
        ax.plot([hy, hy], [hx - r - 1.5, hx + r + 1.5], color=C_FRAME, lw=0.4, zorder=8)

    # datum edges
    ax.plot([0, 0], [0, WG_W], color=C_FRAME, lw=2.6, zorder=7)
    ax.plot([0, WG_L], [0, 0], color=C_FRAME, lw=2.6, zorder=7)
    ax.text(-3, -3, "DATUM A (beam side) ·\nDATUM B (outboard)", ha="right", va="top", fontsize=5.6, color=C_FRAME, **FONT)

    # ── dimensions: overall ──
    draw_dim_h(ax, 0, WG_L, WG_W + 12, f"{fmt_mm(WG_L)}", fs=7, font=FONT)
    draw_dim_v(ax, -42, 0, WG_W, f"{fmt_stock(WG_W)}", fs=7, font=FONT)
    # Yd stations from datum A (stacked below)
    ax.plot([WG_CLAMP[0][0]] * 2, [WG_CLAMP[0][1], -12], **WIT)
    draw_dim_h(ax, 0, WG_CLAMP[0][0], -12, f"{fmt_mm(WG_CLAMP[0][0])}", fs=5.8, font=FONT)
    ax.plot([s_y0] * 2, [s_x0, -24], **WIT)
    draw_dim_h(ax, 0, s_y0, -24, f"{fmt_mm(s_y0)}", fs=5.8, font=FONT)
    ax.plot([WG_SADDLE[0][0]] * 2, [WG_SADDLE[0][1], -36], **WIT)
    draw_dim_h(ax, 0, WG_SADDLE[0][0], -36, f"{fmt_mm(WG_SADDLE[0][0])}", fs=5.8, font=FONT)
    ax.plot([WG_SADDLE[2][0]] * 2, [WG_SADDLE[2][1], -48], **WIT)
    draw_dim_h(ax, 0, WG_SADDLE[2][0], -48, f"{fmt_mm(WG_SADDLE[2][0])}", fs=5.8, font=FONT)
    # X stations from datum B (stacked right)
    # the saddle holes + slot are symmetric about the wing centerline (= the wheel CL): dimensioned from it, not datum B
    for xw in (WG_SADDLE[0][1], WG_SADDLE[1][1]):
        ax.plot([WG_SADDLE[3][0], WG_L + 10], [xw, xw], **WIT)
    draw_dim_v(ax, WG_L + 10, WG_SADDLE[0][1], WG_SADDLE[1][1], f"{fmt_mm(2 * SPRAY_CARRIAGE_SADDLE_DX)} ON CL", fs=5.8, font=FONT, right=True)
    ax.text(s_y0 - 6, WG_WHX + 1, "WING CL = WHEEL CL (centered)", ha="right", va="bottom",
            fontsize=5.2, color=C_FRAME, **FONT)
    ax.plot([WG_CLAMP[0][0], WG_L + 34], [WG_CLAMP[0][1]] * 2, **WIT)
    draw_dim_v(ax, WG_L + 34, 0, WG_CLAMP[0][1], f"{fmt_mm(WG_CLAMP[0][1])}", fs=5.8, font=FONT, right=True)
    ax.plot([WG_CLAMP[1][0], WG_L + 46], [WG_CLAMP[1][1]] * 2, **WIT)
    draw_dim_v(ax, WG_L + 46, 0, WG_CLAMP[1][1], f"{fmt_mm(WG_CLAMP[1][1])}", fs=5.8, font=FONT, right=True)
    # slot size, inside the slot
    draw_dim_h(ax, s_y0, s_y0 + SPRAY_CARRIAGE_SLOT_L, s_x0 + 4,
               f"{fmt_mm(SPRAY_CARRIAGE_SLOT_L)}", fs=5.4, font=FONT, lbl_bg=True)
    draw_dim_v(ax, s_y0 + 4, s_x0, s_x0 + SPRAY_CARRIAGE_SLOT_W,
               f"{fmt_mm(SPRAY_CARRIAGE_SLOT_W)}", fs=5.4, font=FONT, right=True, lbl_bg=True)

    # callouts
    leader(ax, WG_SADDLE[3][0] + hd * 0.7, WG_SADDLE[3][1] + hd * 0.7, WG_L + 12, WG_W + 22,
           f"4× {fmt_dia(SPRAY_CARRIAGE_HOLE_D)} THRU (M6 CLR) — AXLE-SADDLE BOLTS",
           fs=5.6, color=C_FRAME, font=FONT)
    leader(ax, WG_CLAMP[1][0] - chd * 0.7, WG_CLAMP[1][1] + chd * 0.7, -58, WG_W + 22,
           f"2× {fmt_dia(SPRAY_CHEEK_HOLE_D)} THRU (M5 CLR)\nCHEEK BOLTS (match-drill with the cheek)",
           fs=5.6, color=C_FRAME, font=FONT)
    leader(ax, s_y0 + SPRAY_CARRIAGE_SLOT_L, s_x0, WG_L + 8, -10,
           f"WHEEL SLOT\n{fmt_dia(WHEEL_DIA)} × {fmt_mm(WHEEL_WIDTH)} wheel + {fmt_mm(SPRAY_CARRIAGE_SLOT_CLR)} all round",
           fs=5.6, color=C_FRAME, font=FONT)
    ax.text(0, WG_W + 36, "PLAN, looking down — the −Yd wing at the LEFT beam end (Yd outward → right, X ↑)", ha="left", va="bottom",
            fontsize=8, fontweight="bold", color=C_FRAME, **FONT)

    # ── EDGE SECTION on the slot CL (thickness exaggerated), same Yd scale as the plan ──
    TEXAG = 2.0
    ES = -92
    ax.add_patch(Rectangle((0, ES), s_y0, WG_T * TEXAG, fill=False, ec=C_FRAME, lw=1.4, hatch="////"))
    ax.add_patch(Rectangle((s_y0 + SPRAY_CARRIAGE_SLOT_L, ES), WG_L - s_y0 - SPRAY_CARRIAGE_SLOT_L, WG_T * TEXAG,
                           fill=False, ec=C_FRAME, lw=1.4, hatch="////"))
    draw_dim_v(ax, -6, ES, ES + WG_T * TEXAG, f"{WG_T_IN} ({fmt_mm(WG_T)})", fs=5.8, font=FONT)
    ax.text(0, ES + WG_T * TEXAG + 3, f"SECTION ON THE SLOT CL  (thickness ×{TEXAG:g} exag.)  ·  6061-T6 SHEET",
            ha="left", va="bottom", fontsize=6.5, fontweight="bold", color=C_FRAME, **FONT)

    # ── notes ────────────────────────────────────────────────────────────────
    draw_notes_panel(fig, [0.04, 0.085, 0.92, 0.115], [
        "DATUMS & TOLERANCES:",
        f"1. DATUM A = the beam-side (inner) edge, Yd0; DATUM B = the outboard edge, X0 (flush with the open beam end "
        f"and the cheek angle, Sheet 12). The wing's inner edge sits on the beam face, flush with the cheek's beam-side face.",
        f"2. General linear ±0.5mm · hole position ±0.3mm · holes +0.2/0 · slot +0.5/0 · deburr all edges, slot and holes.",
        f"3. Material: 6061-T6 aluminum, {WG_T_IN} sheet (spray-al-plate). {2 * SPRAY_CARRIAGE_WINGS} REQUIRED, "
        f"{SPRAY_CARRIAGE_WINGS} of each hand: {SPRAY_CARRIAGE_WINGS} as drawn (−Yd at the left beam end, +Yd at the right) and {SPRAY_CARRIAGE_WINGS} MIRRORED (countersink on the other face).",
    ], fs=6.2, font=FONT)

    # ── title block (full width, bottom) ──────────────────────────────────────
    axt = fig.add_axes([0.04, 0.005, 0.92, 0.05])
    axt.set_xlim(0, 1); axt.set_ylim(0, 1); axt.axis("off")
    title_block(axt, f"SHEET 10 OF {TOTAL_SHEETS}", drawing_title="WHEEL-CARRIAGE WING",
                subtitle=f"FABRICATION — {WG_T_IN} 6061-T6 ({2 * SPRAY_CARRIAGE_WINGS} REQ)",
                scale_note="SCALE 1:1 — ALL DIMS IN mm", height=0.7)

    _save(fig, "spray-bar-sheet10")


def draw_sheet11():
    # Local pan coords: x from the datum (left rim bend line) along X, yd from the near rim bend line toward the far rim.
    W, D, R, T = PROC_TRAY_W, PROC_TRAY_D, PROC_TRAY_RIM, PROC_TRAY_SHEET_T
    GW, GE, LAP = PROC_TRAY_GUTTER_W, PROC_TRAY_GUTTER_W_END, PROC_TRAY_SEAM_LAP      # gutter: middle panel, end panels
    PWE, PWM, BW = PROC_TRAY_PANEL_W_END, PROC_TRAY_PANEL_W_MID, PROC_TRAY_BLANK_W
    XL, YN = PROC_TRAY_X_L, PROC_TRAY_YD_NEAR
    (s1a, s1b), (s2a, s2b) = [(a - XL, b - XL) for a, b in PROC_TRAY_SEAMS_X]
    bolt_x = (s1b - PROC_TRAY_SEAM_BOLT_EDGE, s2a + PROC_TRAY_SEAM_BOLT_EDGE)   # 20mm in from each over-panel's edge
    yds = PROC_TRAY_SEAM_BOLT_YDS
    well_x = PROC_TRAY_DRAIN_X - XL
    w0, w1 = well_x - PROC_TRAY_SUMP_W / 2, well_x + PROC_TRAY_SUMP_W / 2
    br_l, br_r = SPRAY_WHEEL_X_L - XL, SPRAY_WHEEL_X_R - XL                    # bridge CLs (wheel tracks)
    stock = " × ".join(f"{v / 25.4:.0f}" for v in PROC_TRAY_SHEET_STOCK) + "in"
    gz = lambda x: tray_gutter_floor_z(x + XL)                                  # gutter floor top (local x)
    sz_ = lambda x, yd: tray_sheet_z(x + XL, YN + yd)                           # sheet top (local x, yd)
    edge = lambda x: sz_(x, GW + 0.01)                                          # floor top at the gutter's inboard edge
    BEND = dict(color=C_FRAME, lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=6)
    C_SHIM = "#F2F2F2"
    C_BLUE, C_WATER, C_WELL = C_OUT, "#C8C8C8", "#B8B8B8"   # single-part fab sheet: monochrome (house style)

    fig = plt.figure(figsize=(17, 16))
    fig.patch.set_facecolor(C_BG)

    # ══ PLAN — flat pattern, panels laid up (looking down Z; X right, Yd up — near rim at the BOTTOM) ═══════════════
    ax = fig.add_axes([0.04, 0.48, 0.92, 0.50])
    ax.set_facecolor(C_BG); ax.axis("off"); ax.set_aspect("equal")
    ROW, M = 115, 650                      # page layout: dimension-row pitch, side margin
    ax.set_xlim(-M, W + M); ax.set_ylim(-R - 4.3 * ROW, D + R + 5.6 * ROW)

    # end panels (over): blank outlines with the rims folded flat; each rim flange is notched over its seam lap
    left_blank = [(-R, -R), (s1a, -R), (s1a, 0), (s1b, 0), (s1b, D), (s1a, D), (s1a, D + R), (-R, D + R)]
    right_blank = [(s2a, 0), (s2b, 0), (s2b, -R), (W + R, -R), (W + R, D + R), (s2b, D + R), (s2b, D), (s2a, D)]
    for pts in (left_blank, right_blank):
        ax.add_patch(Polygon(pts, closed=True, fill=False, ec=C_FRAME, lw=1.5, zorder=7))
    # middle panel (under): its rim flanges run through the laps; its side edges are hidden under the end panels
    for yy in (-R, D + R):
        ax.plot([s1a, s2b], [yy, yy], color=C_FRAME, lw=1.5, zorder=7)
    for x in (s1a, s2b):
        ax.plot([x, x], [-R, 0], color=C_FRAME, lw=1.5, zorder=7)
        ax.plot([x, x], [D, D + R], color=C_FRAME, lw=1.5, zorder=7)
        ax.plot([x, x], [0, D], color=C_FRAME, lw=0.8, ls=(0, (4, 2)), zorder=7)
    # seam laps
    for a, b in ((s1a, s1b), (s2a, s2b)):
        ax.add_patch(Rectangle((a, 0), b - a, D, fc="#E4E4EC", ec="none", hatch="////", zorder=3))
    # gutter band + its offset bend line; rim bend lines; dog-ear (pinch) corner folds
    ax.add_patch(Rectangle((0, 0), W, GW, fc=C_WATER, ec="none", alpha=0.25, zorder=2))
    for a, b, g in ((0, s1b, GE), (s1b, s2a, GW), (s2a, W, GE)):
        ax.plot([a, b], [g, g], **BEND)
    ax.plot([0, W, W, 0, 0], [0, 0, D, D, 0], **BEND)
    for cx_, cy_, ux, uy in ((0, 0, -1, -1), (W, 0, 1, -1), (W, D, 1, 1), (0, D, -1, 1)):
        ax.plot([cx_, cx_ + ux * R], [cy_, cy_ + uy * R], color=C_FRAME, lw=0.7, ls=(0, (2, 2)), zorder=6)
    # gutter fall arrows (each end → the well)
    for xa, xb in ((W * 0.10, w0 - W * 0.05), (W * 0.90, w1 + W * 0.05)):
        ax.annotate("", xy=(xb, GW * 0.75), xytext=(xa, GW * 0.75),
                    arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.1), zorder=9)
    # pressed pickup well (middle panel)
    ax.add_patch(Rectangle((w0, 0), PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, fc=C_WELL, ec=C_FRAME, lw=1.3, zorder=8))
    # seam bolts
    BR = 14                                   # bolt symbol radius (page)
    for bx in bolt_x:
        for yd in yds:
            ax.add_patch(Circle((bx, yd), BR, fill=False, ec=C_FRAME, lw=0.9, zorder=9))
            ax.plot([bx - BR - 6, bx + BR + 6], [yd, yd], color=C_FRAME, lw=0.5, zorder=9)
            ax.plot([bx, bx], [yd - BR - 6, yd + BR + 6], color=C_FRAME, lw=0.5, zorder=9)
    # gutter wheel bridges (loose) — top from the near rim's inside face, on each wheel track
    for bc in (br_l, br_r):
        ax.add_patch(Rectangle((bc - PROC_TRAY_BRIDGE_W / 2, T), PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L,
                               fc=C_SS, ec=C_FRAME, lw=1.0, zorder=10))
    ax.add_patch(Circle((br_r, GW / 2), 1.2 * ROW, fill=False, ec=C_FRAME, lw=0.8, ls=(0, (4, 2)), zorder=10))
    ax.text(br_r + 0.9 * ROW, GW / 2 + 1.0 * ROW, "B", fontsize=8, fontweight="bold", color=C_FRAME, **FONT, zorder=15)
    # section markers: A-A through the well (Yd), C-C along the gutter-bolt line (X)
    for yy, va in ((D + R + 0.15 * ROW, "bottom"), (-R - 3.6 * ROW, "top")):
        ax.text(well_x + 0.3 * ROW, yy, "A", fontsize=8, fontweight="bold", color=C_FRAME, ha="left", va=va, **FONT)
    ax.plot([well_x, well_x], [D + R, D + R + 0.7 * ROW], color=C_FRAME, lw=1.6, zorder=8)
    for xx, ha in ((-R - 0.3 * ROW, "right"), (W + R + 0.6 * ROW, "left")):
        ax.text(xx, yds[0], "C", fontsize=8, fontweight="bold", color=C_FRAME, ha=ha, va="center", **FONT)

    # DATUM — near-rim LEFT corner (rim bend lines)
    ax.plot([0], [0], marker="s", ms=7, mfc="white", mec=C_FRAME, mew=1.2, zorder=12)
    leader(ax, 0, 0, -M + 20, -R - 3.4 * ROW,
           f"DATUM: near-rim LEFT\ncorner (rim bend lines)\ncontainer X{XL} / Yd{YN}", ha="left", fs=6.0,
           color=C_FRAME, font=FONT)

    # ── dimensions: panels + blanks (top), seams + well (bottom), heights (sides) ──
    yt = D + R
    for x in (s1b, s2a):
        ax.plot([x, x], [D, yt + 1.05 * ROW], **WIT)
    for x in (s1a, s2b):
        ax.plot([x, x], [yt, yt + 2.05 * ROW], **WIT)
    for x in (-R, W + R):
        ax.plot([x, x], [yt, yt + 3.05 * ROW], **WIT)
    draw_dim_h(ax, 0, s1b, yt + ROW, f"END PANEL {fmt_mm(PWE)}", fs=6.0, font=FONT, above=True)
    draw_dim_h(ax, s2a, W, yt + ROW, f"END PANEL {fmt_mm(PWE)}", fs=6.0, font=FONT, above=True)
    draw_dim_h(ax, s1a, s2b, yt + 2 * ROW,
               f"MIDDLE PANEL {fmt_mm(PWM)} = BLANK {fmt_num(BW)} × {fmt_mm(PROC_TRAY_BLANK_D)}", fs=6.0, font=FONT,
               above=True)
    for a, b in ((-R, s1b), (s2a, W + R)):
        draw_dim_h(ax, a, b, yt + 3 * ROW, f"END BLANK {fmt_num(BW)} × {fmt_mm(PROC_TRAY_BLANK_D)}",
                   fs=6.0, font=FONT, above=True)
    draw_dim_h(ax, 0, W, yt + 4 * ROW,
               f"{fmt_mm(W)} OVERALL (bend line to bend line) · {PROC_TRAY_PANEL_N} PANELS, "
               f"{PROC_TRAY_PANEL_N - 1} BOLTED LAPS · each blank from one {stock} sheet",
               fs=7.0, font=FONT, above=True)
    draw_dim_v(ax, -R - 1.3 * ROW, 0, D, f"{fmt_mm(D)} (bend lines)", fs=6.5, font=FONT, right=False)
    draw_dim_v(ax, -R - 2.6 * ROW, -R, D + R, f"{fmt_mm(PROC_TRAY_BLANK_D)} BLANK", fs=6.5, font=FONT, right=False)
    xr_dim = W + R + 1.4 * ROW
    ax.plot([W, xr_dim], [GE, GE], **WIT)
    draw_dim_v(ax, xr_dim, 0, GE, f"{fmt_mm(GE)} GUTTER\n(END PANEL)", fs=5.5, font=FONT, right=True)
    draw_dim_v(ax, xr_dim, D, D + R, f"{fmt_mm(R)} RIM", fs=5.5, font=FONT, right=True)
    yb = -R
    ax.plot([s1a, s1a], [-R, yb - 1.05 * ROW], **WIT)
    ax.plot([s2a, s2a], [0, yb - 2.05 * ROW], **WIT)
    ax.plot([well_x, well_x], [0, yb - 3.05 * ROW], **WIT)
    draw_dim_h(ax, 0, s1a, yb - ROW,
               f"SEAM 1 LAP {fmt_mm(s1a)} (container X{fmt_num(s1a + XL)}–{fmt_num(s1b + XL)})",
               fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, 0, s2a, yb - 2 * ROW,
               f"SEAM 2 LAP {fmt_mm(s2a)} (container X{fmt_num(s2a + XL)}–{fmt_num(s2b + XL)})",
               fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, 0, well_x, yb - 3 * ROW, f"WELL CL {fmt_mm(well_x)} (container X{PROC_TRAY_DRAIN_X})",
               fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, w0, w1, GW + 0.5 * ROW, fmt_mm(PROC_TRAY_SUMP_W), fs=5.5, font=FONT, above=True, lbl_bg=True)
    for x in (w0, w1):
        ax.plot([x, x], [PROC_TRAY_SUMP_D, GW + 0.55 * ROW], **WIT)

    # seam-bolt stations (on seam 2; seam 1 identical)
    bx2 = bolt_x[1]
    xd1, xd2 = bx2 + 1.3 * ROW, bx2 + 2.6 * ROW
    for yd in (yds[0], yds[2], yds[-1]):
        ax.plot([bx2, xd1], [yd, yd], **WIT)
    ax.plot([bx2, xd2], [yds[1], yds[1]], **WIT)
    ax.plot([s2a, xd2], [0, 0], **WIT)
    ax.plot([s2a, xd1], [D, D], **WIT)
    draw_dim_v(ax, xd1, 0, yds[0], fmt_mm(yds[0]), fs=5.5, font=FONT, right=True, perpendicular=True)
    draw_dim_v(ax, xd2, 0, yds[1], fmt_mm(yds[1]), fs=5.5, font=FONT, right=True, perpendicular=True)
    draw_dim_v(ax, xd1, yds[1], yds[2], f"{fmt_mm(yds[2] - yds[1])} PITCH (TYP ×{len(yds) - 2})", fs=5.5, font=FONT,
               right=True, perpendicular=True)
    draw_dim_v(ax, xd1, yds[-1], D, fmt_mm(D - yds[-1]), fs=5.5, font=FONT, right=True, perpendicular=True)

    # ── callouts ──
    leader(ax, (s1a + s1b) / 2, D * 0.62, s1a - 0.6 * ROW, D * 0.62,
           f"SEAM 1 — {fmt_mm(LAP)} SHINGLE LAP: LEFT END panel\nOVER the middle · silicone bed + top bead\n"
           f"{len(yds)}× M6×16 316 SS, head UP, 316\nwasher + nyloc under — SHEET 8",
           ha="right", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, (s2a + s2b) / 2, D * 0.62, s2b + 3.6 * ROW, D * 0.62,
           f"SEAM 2 — {fmt_mm(LAP)} SHINGLE LAP: RIGHT END\npanel OVER the middle · same seal + bolts\n"
           "(the middle panel goes down FIRST)",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, bx2, yds[-1], s2b + 3.6 * ROW, D - 1.3 * ROW,
           f"Ø6.6 seam holes, {len(yds)} per seam ({PROC_TRAY_SEAM_BOLT_N} total), row\n"
           f"{fmt_mm(PROC_TRAY_SEAM_BOLT_EDGE)} in from the over-panel's cut edge (both seams)",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, (s1a + s1b) / 2, D + R / 2, s1a - 0.6 * ROW, D - 1.9 * ROW,
           f"RIM NOTCH {fmt_num(LAP)} × {fmt_mm(R)} at each seam end (×4): the end\npanel's rim stops at the lap, the "
           "middle panel's\nrim runs through · silicone-filled",
           ha="right", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, s1a - 0.5 * ROW, GW * 0.6, 2 * ROW, GW + 5.6 * ROW,
           f"NEAR-RIM GUTTER — {fmt_mm(PROC_TRAY_GUTTER_OFFSET)} OFFSET, press brake:\n{fmt_mm(GE)} on the END panels, {fmt_mm(GW)} on the MIDDLE · "
           f"falls 1:{round(1 / PROC_TRAY_GUTTER_SLOPE)}\nto the well on a tapered HDPE shim — SECTION C-C",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG, relpos=(0.85, 0))
    leader(ax, w0 + 0.2 * PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D * 0.6, s1b + 0.7 * ROW, GW + 3.6 * ROW,
           f"PRESSED PICKUP WELL {fmt_num(PROC_TRAY_SUMP_W)} × {fmt_mm(PROC_TRAY_SUMP_D)} — MIDDLE PANEL\n"
           f"{fmt_mm(PROC_TRAY_WELL_DEPTH)} DEEP below the gutter floor, bottom on Z0\n"
           f"CL {fmt_mm(well_x)} from the datum · Yd 0–{fmt_mm(PROC_TRAY_SUMP_D)} — SECTION A-A",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG, relpos=(0.1, 0))
    leader(ax, br_l, GW * 0.6, 2 * ROW, GW + 2.6 * ROW,
           f"GUTTER WHEEL BRIDGE ×2 (LOOSE)\n{fmt_num(PROC_TRAY_BRIDGE_W)} × {fmt_mm(PROC_TRAY_BRIDGE_L)} top, one per "
           f"wheel track\nLEFT CL {fmt_mm(br_l)} from the datum\n(container X{fmt_num(SPRAY_WHEEL_X_L)}) — DETAIL B",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, br_r, GW * 0.6, W - 1.6 * ROW, GW + 3.2 * ROW,
           f"RIGHT BRIDGE CL {fmt_mm(W - br_r)} in from the right\nbend line (container X{fmt_num(SPRAY_WHEEL_X_R)}) — DETAIL B",
           ha="right", fs=6.0, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(ax, W + R / 2, -R / 2, s2b + 2.2 * ROW, yb - 1.4 * ROW,
           "DOG-EAR (pinch) CORNER ×4 — the corner square\nfolds flat against the rim; no cut, no weld",
           ha="left", fs=6.0, color=C_FRAME, font=FONT)
    leader(ax, W * 0.72, 0, s2b + 2.2 * ROW, yb - 3 * ROW,
           f"RIM BEND LINES (dash-dot) — {fmt_mm(R)} up-bend, all 4 sides;\nrims shown FOLDED FLAT · hidden "
           "(dashed) = the middle panel's edges",
           ha="left", fs=6.0, color=C_FRAME, font=FONT, relpos=(0.05, 1))

    ax.text(W / 2, yt + 5.5 * ROW,
            "PLAN — FLAT PATTERN, PANELS LAID UP (looking down · X across · Yd up · near rim at the bottom)",
            ha="center", va="top", fontsize=8.5, fontweight="bold", color=C_FRAME, **FONT)

    # ══ SECTION A-A — Yd × Z at the pickup (Z exaggerated) ════════════════════════════════════════════════════════
    ZA = 10                                   # vertical exaggeration
    def za(z): return z * ZA
    axa = fig.add_axes([0.04, 0.24, 0.58, 0.23])
    axa.set_facecolor(C_BG); axa.axis("off"); axa.set_aspect("equal")
    axa.set_xlim(-0.13 * D, 1.13 * D); axa.set_ylim(za(-15), za(102))
    xa = well_x
    rim_near = tray_rim_top_z(PROC_TRAY_DRAIN_X, YN)
    far_floor = sz_(xa, D)
    blend = [GW + 0.01] + list(np.linspace(GW, GW + PROC_TRAY_DIP_BLEND, 11)[1:]) + [D]
    top = ([(0, rim_near), (0, T), (PROC_TRAY_SUMP_D, T)] + [(y, sz_(xa, y)) for y in blend]
           + [(D, tray_rim_top_z(PROC_TRAY_DRAIN_X, PROC_TRAY_YD_FAR))])
    axa.plot([-0.08 * D, 1.08 * D], [0, 0], color=C_FRAME, lw=1.4, zorder=4)
    axa.text(1.085 * D, 0, "CONTAINER\nFLOOR Z0", ha="left", va="center", fontsize=5.5, color=C_FRAME, **FONT)
    # slope shims under the floor; the gutter shim beyond the well (dashed)
    axa.add_patch(Polygon([(GW, 0)] + [(y, za(sz_(xa, y) - T)) for y in blend] + [(D, 0)], closed=True,
                          fc=C_SHIM, ec=C_OUT, lw=0.6, hatch="xxx", zorder=3))
    g_beyond = gz(w1)
    axa.add_patch(Rectangle((T, 0), GW - T, za(g_beyond - T), fill=False, ec=C_FRAME, lw=0.7, ls=(0, (3, 2)), zorder=3))
    axa.plot([T, GW], [za(g_beyond), za(g_beyond)], color=C_FRAME, lw=0.9, ls=(0, (3, 2)), zorder=5)
    # pan sheet (top surface + 1.5mm thickness)
    band = [(y, za(z)) for y, z in top] + [(y, za(z - T)) for y, z in reversed(top)]
    axa.add_patch(Polygon(band, closed=True, fc=C_SS, ec=C_FRAME, lw=1.0, zorder=6))
    # dims
    g_low, e_a = gz(xa), edge(xa)
    axa.plot([-0.06 * D, PROC_TRAY_SUMP_D], [za(g_low), za(g_low)], **WIT)
    axa.plot([-0.06 * D, 0], [za(T), za(T)], **WIT)
    draw_dim_v(axa, -0.05 * D, za(T), za(g_low), f"{fmt_mm(PROC_TRAY_WELL_DEPTH)} WELL", fs=5.5, font=FONT, right=False,
               perpendicular=True)
    axa.plot([PROC_TRAY_SUMP_D, GW + 0.05 * D], [za(g_low), za(g_low)], **WIT)
    draw_dim_v(axa, GW + 0.04 * D, za(g_low), za(e_a), f"{fmt_mm(e_a - g_low)} OFFSET", fs=5.5, font=FONT, right=True,
               lbl_bg=True, perpendicular=True)
    z_bl = sz_(xa, GW + PROC_TRAY_DIP_BLEND)
    axa.plot([GW + PROC_TRAY_DIP_BLEND, GW + PROC_TRAY_DIP_BLEND], [za(z_bl), za(z_bl + 12)], **WIT)
    draw_dim_h(axa, GW, GW + PROC_TRAY_DIP_BLEND, za(z_bl + 11), f"{fmt_mm(PROC_TRAY_DIP_BLEND)} BLEND", fs=5.5,
               font=FONT, above=True)
    draw_dim_v(axa, 1.04 * D, za(far_floor), za(far_floor + R), f"{fmt_mm(R)} RIM", fs=5.5, font=FONT, right=True)
    # callouts
    leader(axa, 0, za(rim_near), 0.05 * D, za(rim_near + 12),
           f"NEAR RIM — top Z{fmt_num(rim_near)} ({fmt_mm(R)} above the floor line)", fs=5.5, color=C_FRAME, font=FONT)
    leader(axa, PROC_TRAY_SUMP_D / 2, za(T), 0.02 * D, za(-9),
           f"PRESSED WELL, bottom on Z0 · gutter floor Z{fmt_num(g_low)}\n(dashed = the gutter beyond the well)",
           fs=5.5, color=C_FRAME, font=FONT)
    leader(axa, GW + PROC_TRAY_DIP_BLEND * 0.4, za(sz_(xa, GW + PROC_TRAY_DIP_BLEND * 0.4)), 0.3 * D, za(44),
           f"FLOOR EDGE dips with the gutter (Z{fmt_num(e_a)} here) and blends back to the 1:"
           f"{round(1 / PROC_TRAY_SLOPE)} floor", fs=5.5, color=C_FRAME, font=FONT)
    leader(axa, 0.9 * D, za(sz_(xa, 0.9 * D)), 0.36 * D, za(60),
           f"PAN FLOOR — 1:{round(1 / PROC_TRAY_SLOPE)} Yd fall toward the near rim, level across X "
           f"(Z{fmt_num(far_floor)} at the far rim)", fs=5.5, color=C_FRAME, font=FONT, relpos=(0.9, 0))
    leader(axa, 0.75 * D, za(sz_(xa, 0.75 * D) - T) / 2, 0.6 * D, za(-9),
           f"TAPERED HDPE SLOPE SHIMS (×{PROC_TRAY_SHIM_N}) — set the floor fall", fs=5.5, color=C_FRAME, font=FONT)
    axa.text(D / 2, za(101), f"SECTION A-A — Yd × Z AT THE PICKUP (container X{PROC_TRAY_DRAIN_X}) · Yd true, Z ×{ZA}",
             ha="center", va="top", fontsize=7.5, fontweight="bold", color=C_FRAME, **FONT)

    # ══ DETAIL B — near rim at the right wheel track: gutter offset + wheel bridge (true scale) ═══════════════════
    axb = fig.add_axes([0.64, 0.235, 0.34, 0.235])
    axb.set_facecolor(C_BG); axb.axis("off"); axb.set_aspect("equal")
    YB = 2.3 * GW                              # detail run in Yd
    axb.set_xlim(-0.75 * GW, YB + 0.1 * GW); axb.set_ylim(-0.5 * GW, 1.4 * GW)
    xb_ = br_r
    g_b, e_b = gz(xb_), edge(xb_)
    rim_b = tray_rim_top_z(SPRAY_WHEEL_X_R, YN)
    fl = [GW] + list(np.linspace(GW, YB, 6)[1:])
    zf = lambda y: sz_(xb_, max(y, GW + 0.01))
    axb.plot([-0.1 * GW, YB], [0, 0], color=C_FRAME, lw=1.4, zorder=4)
    axb.add_patch(Rectangle((T, 0), GW - T, g_b - T, fc=C_SHIM, ec=C_OUT, lw=0.6, hatch="xxx", zorder=3))
    axb.add_patch(Polygon([(GW, 0)] + [(y, sz_(xb_, y) - T) for y in fl] + [(YB, 0)], closed=True,
                          fc=C_SHIM, ec=C_OUT, lw=0.6, hatch="xxx", zorder=3))
    axb.add_patch(Rectangle((0, g_b - T), T, rim_b - g_b + T, fc=C_SS, ec=C_FRAME, lw=0.8, zorder=6))     # near rim
    axb.add_patch(Rectangle((T, g_b - T), GE - T, T, fc=C_SS, ec=C_FRAME, lw=0.8, zorder=6))             # gutter floor
    axb.add_patch(Rectangle((GE - T, g_b - T), T, e_b - g_b + T, fc=C_SS, ec=C_FRAME, lw=0.8, zorder=6))  # offset step
    axb.add_patch(Polygon([(y, zf(y)) for y in [GE, *fl]] + [(y, zf(y) - T) for y in reversed([GE, *fl])], closed=True,
                          fc=C_SS, ec=C_FRAME, lw=0.8, zorder=6))                                        # floor
    axb.add_patch(Rectangle((2 * T, g_b), GE - 3 * T, PROC_TRAY_GUTTER_OFFSET * 0.45, fc=C_WATER, ec="none",
                            alpha=0.6, zorder=5))                                                         # gutter water
    # bridge: top lies on the floor past the offset, one leg down to the gutter floor against the rim
    y_end = T + PROC_TRAY_BRIDGE_L
    axb.add_patch(Polygon([(T, e_b), (y_end - 2 * T, e_b), (y_end, e_b), (y_end - 4 * T, e_b + T), (T, e_b + T)],
                          closed=True, fc="#8890A0", ec=C_FRAME, lw=0.8, zorder=7))
    axb.add_patch(Rectangle((T, g_b), T, e_b - g_b, fc="#8890A0", ec=C_FRAME, lw=0.8, zorder=7))
    # wheel on the floor, about to climb onto the bridge
    yw = y_end + 0.35 * GW
    axb.add_patch(Circle((yw, sz_(xb_, yw) + WHEEL_DIA / 2), WHEEL_DIA / 2, fill=False, ec=C_FRAME, lw=0.8,
                         ls=(0, (3, 2)), zorder=8))
    # dims
    axb.plot([-0.45 * GW, T], [g_b, g_b], **WIT); axb.plot([-0.45 * GW, GE], [e_b, e_b], **WIT)
    draw_dim_v(axb, -0.4 * GW, g_b, e_b, f"{fmt_mm(e_b - g_b)} OFFSET", fs=5.2, font=FONT, right=False)
    draw_dim_h(axb, 0, GE, -0.12 * GW, f"{fmt_mm(GE)} GUTTER (END PANEL)", fs=5.2, font=FONT, above=False)
    axb.plot([0, 0], [0, -0.14 * GW], **WIT); axb.plot([GE, GE], [0, -0.14 * GW], **WIT)
    axb.plot([y_end, y_end], [-0.25 * GW, e_b + 0.17 * GW], **WIT); axb.plot([T, T], [-0.25 * GW, 0], **WIT)
    draw_dim_h(axb, T, y_end, -0.23 * GW, f"{fmt_mm(PROC_TRAY_BRIDGE_L)} BRIDGE TOP", fs=5.2, font=FONT, above=False)
    axb.plot([GE, GE], [e_b + T, e_b + 0.17 * GW], **WIT)
    draw_dim_h(axb, GE, y_end, e_b + 0.15 * GW, f"{fmt_mm(PROC_TRAY_BRIDGE_LAP)} LAP", fs=5.2, font=FONT, above=True)
    # callouts
    leader(axb, T / 2, rim_b - 0.1 * GW, -0.7 * GW, rim_b + 0.15 * GW,
           f"NEAR RIM, top Z{fmt_num(rim_b)}\n16 ga (0.060in) 316/304 SS, {fmt_mm(T)}", fs=5.2, color=C_FRAME, font=FONT)
    leader(axb, 0.6 * GW, e_b + T, 0.1 * GW, e_b + 0.85 * GW,
           f"WHEEL BRIDGE (loose, ×2) — 16 ga 316/304 formed, {fmt_mm(PROC_TRAY_BRIDGE_W)} wide (X) on the wheel track;\n"
           f"ONE leg against the near rim: {fmt_mm(e_b - g_b)} clear under the top (= the offset), "
           f"{fmt_mm(e_b - g_b + T)} overall;\nfeather the floor-side lead edge",
           fs=5.2, color=C_FRAME, font=FONT, relpos=(0.3, 0))
    leader(axb, GW * 0.5, g_b + PROC_TRAY_GUTTER_OFFSET * 0.2, 1.05 * GW, -0.1 * GW,
           "gutter water flows UNDER the bridge (into the page → pickup)", fs=5.2, color=C_BLUE, font=FONT)
    leader(axb, GW * 0.3, (g_b - T) / 2, -0.7 * GW, -0.42 * GW,
           f"TAPERED HDPE GUTTER SHIM (1:{round(1 / PROC_TRAY_GUTTER_SLOPE)} in X)", ha="left", fs=5.2,
           color=C_FRAME, font=FONT)
    leader(axb, yw, sz_(xb_, yw) + WHEEL_DIA / 2, yw + 0.1 * GW, e_b + 0.5 * GW,
           f"{fmt_dia(WHEEL_DIA)} WHEEL climbs\nonly the {fmt_mm(T)} sheet", fs=5.2, color=C_FRAME, font=FONT)
    axb.text(YB / 2 - 0.3 * GW, 1.38 * GW,
             f"DETAIL B — WHEEL BRIDGE at the right track (container X{fmt_num(SPRAY_WHEEL_X_R)})\n"
             "Yd × Z, TRUE SCALE · left bridge identical",
             ha="center", va="top", fontsize=7.0, fontweight="bold", color=C_FRAME, **FONT)

    # ══ SECTION C-C — along the gutter (X × Z at the gutter-bolt line, Z exaggerated) ═════════════════════════════
    ZC = 15
    def zc(z): return z * ZC
    axc = fig.add_axes([0.04, 0.14, 0.92, 0.09])
    axc.set_facecolor(C_BG); axc.axis("off"); axc.set_aspect("equal")
    axc.set_xlim(-0.05 * W, 1.08 * W); axc.set_ylim(zc(-7), zc(31))
    ztop = edge(W) + PROC_TRAY_GUTTER_OFFSET / 2        # break height of the side rims on this view
    mz = lambda x: tray_gutter_floor_z(x + XL, True)                            # the middle panel, under the laps
    gtop = [(0, gz(0)), (s1a, gz(s1a)), (s1a, mz(s1a)), (w0, gz(w0)), (w0, T), (w1, T), (w1, gz(w1)), (s2b, mz(s2b)), (s2b, gz(s2b)), (W, gz(W))]
    axc.plot([-0.02 * W, 1.02 * W], [0, 0], color=C_FRAME, lw=1.4, zorder=4)
    for pts in ([(0, 0), (w0 - T, 0), (w0 - T, zc(gz(w0 - T) - T)), (s1a, zc(mz(s1a) - T)), (s1a, zc(gz(s1a) - T)), (0, zc(gz(0) - T))],
                [(w1 + T, 0), (W, 0), (W, zc(gz(W) - T)), (s2b, zc(gz(s2b) - T)), (s2b, zc(mz(s2b) - T)), (w1 + T, zc(gz(w1 + T) - T))]):
        axc.add_patch(Polygon(pts, closed=True, fc=C_SHIM, ec=C_OUT, lw=0.6, hatch="xxx", zorder=3))
    axc.add_patch(Polygon([(x, zc(z)) for x, z in gtop] + [(x, zc(z - T)) for x, z in reversed(gtop)], closed=True,
                          fc=C_SS, ec=C_FRAME, lw=0.9, zorder=6))
    for x in (0, W):                                                     # side rims (broken)
        axc.plot([x, x], [zc(gz(x) - T), zc(ztop)], color=C_FRAME, lw=1.4, zorder=6)
    for (a, b), bx in zip(((s1a, s1b), (s2a, s2b)), bolt_x):           # over-panel lap + gutter bolt
        axc.add_patch(Rectangle((a, zc(gz(a))), b - a, zc(T), fc="#9098A8", ec=C_FRAME, lw=0.7, zorder=7))
        axc.add_patch(Rectangle((bx - 0.25 * LAP, zc(gz(bx) + T)), 0.5 * LAP, zc(T * 1.5), fc=C_BOLT, ec=C_FRAME,
                                lw=0.5, zorder=8))
    for bc in (br_l, br_r):                                              # bridge tops (cut)
        axc.add_patch(Rectangle((bc - PROC_TRAY_BRIDGE_W / 2, zc(edge(bc))), PROC_TRAY_BRIDGE_W, zc(T), fc="#8890A0",
                                ec=C_FRAME, lw=0.7, zorder=7))
    for xa_, xb_2 in ((0.08 * W, w0 - 0.04 * W), (0.92 * W, w1 + 0.04 * W)):
        axc.annotate("", xy=(xb_2, zc(gz(xb_2) + 3)), xytext=(xa_, zc(gz(xa_) + 3)),
                     arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.1), zorder=9)
    # dims
    axc.plot([W, W + 0.03 * W], [zc(gz(W)), zc(gz(W))], **WIT)
    draw_dim_v(axc, W + 0.025 * W, 0, zc(gz(W)), f"Z{fmt_num(PROC_TRAY_GUTTER_Z_END)}", fs=5.2, font=FONT, right=True)
    axc.plot([-0.03 * W, 0], [zc(gz(0)), zc(gz(0))], **WIT)
    draw_dim_v(axc, -0.025 * W, 0, zc(gz(0)), f"Z{fmt_num(gz(0))}", fs=5.2, font=FONT, right=False)
    draw_dim_v(axc, well_x, zc(T), zc(PROC_TRAY_GUTTER_Z_CENTER), f"{fmt_mm(PROC_TRAY_WELL_DEPTH)} WELL", fs=5.2,
               font=FONT, right=True, perpendicular=True, lbl_bg=True)
    # callouts
    leader(axc, 0.3 * W, zc(gz(0.3 * W) + 3), 0.1 * W, zc(25),
           f"GUTTER FLOOR falls 1:{round(1 / PROC_TRAY_GUTTER_SLOPE)} from each end to the well "
           f"(Z{fmt_num(PROC_TRAY_GUTTER_Z_CENTER)} at the pickup)", fs=5.2, color=C_BLUE, font=FONT)
    leader(axc, (s1a + s1b) / 2, zc(gz(s1a) + T), s1a - 0.03 * W, zc(-5),
           "SEAM 1 lap + gutter bolt", ha="right", fs=5.2, color=C_FRAME, font=FONT)
    leader(axc, (s2a + s2b) / 2, zc(gz(s2a) + T), s2b + 0.03 * W, zc(-5),
           "SEAM 2 lap + gutter bolt", ha="left", fs=5.2, color=C_FRAME, font=FONT)
    leader(axc, 0.75 * W, zc(gz(0.75 * W) - T) / 2, 0.62 * W, zc(25),
           "TAPERED HDPE GUTTER SHIM (each side of the well)", fs=5.2, color=C_FRAME, font=FONT)
    leader(axc, br_l, zc(edge(br_l) + T), -0.04 * W, zc(25), "BRIDGE (top, cut)", fs=5.2, color=C_FRAME, font=FONT)
    axc.text(W / 2, zc(31), f"SECTION C-C — ALONG THE GUTTER (X × Z at Yd {fmt_mm(yds[0])}) · X true, Z ×{ZC} · "
             "side rims broken",
             ha="center", va="top", fontsize=7.5, fontweight="bold", color=C_FRAME, **FONT)

    # ══ notes ═════════════════════════════════════════════════════════════════════════════════════════════════════
    axn = fig.add_axes([0.04, 0.045, 0.92, 0.085]); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "DATUMS, TOLERANCES & FABRICATION:",
        f"1. Datum: near-rim LEFT corner = the near + left rim bend lines (container X{XL} / Yd{YN}); X along the near "
        "rim, Yd toward the far rim.",
        f"2. Material: 16 ga (0.060in) 316 or 304 SS 2B (whichever quotes cheaper), {fmt_mm(T)} — 3 blanks, each from one {stock} sheet (the 120in in Yd): "
        f"all {fmt_num(BW)} × {fmt_mm(PROC_TRAY_BLANK_D)} (2 END + 1 MIDDLE), squared off the "
        f"{fmt_num(PROC_TRAY_SHEET_STOCK[0])}mm sheet width.",
        "3. General linear ±1.0mm; bend lines, seam holes and well location ±0.5mm.",
        f"4. Forming, each panel, in this order: press the well in the MIDDLE panel while the blank is flat; punch the "
        f"seam holes; notch the END panels' rims {fmt_num(LAP)} × {fmt_mm(R)} at the seam ends; brake the "
        f"{fmt_mm(PROC_TRAY_GUTTER_OFFSET)} gutter offset in from the near edge, {fmt_mm(GE)} on the END panels and {fmt_mm(GW)} on the MIDDLE one (SHEET 8); then the {fmt_mm(R)} rims "
        f"with dog-ear (pinch) corners — no cut, no weld.",
        f"5. Lay-up: MIDDLE panel first, both END panels lap {fmt_mm(LAP)} OVER it and lie {fmt_mm(PROC_TRAY_LAP_DROP)} higher, bending down {fmt_mm(PROC_TRAY_LAP_DIP)} onto the lap over the last {fmt_mm(PROC_TRAY_LAP_CLIMB)}; silicone bed + top bead, "
        f"{PROC_TRAY_SEAM_BOLT_N}× M6×16 316 SS head UP + 316 washer + nyloc under — SHEET 8.",
        f"6. Set on tapered HDPE shims: {PROC_TRAY_SHIM_N} slope shims at {fmt_mm(PROC_TRAY_SHIM_PITCH)} spacing give the 1:{round(1 / PROC_TRAY_SLOPE)} Yd floor fall; the gutter "
        f"shim gives the 1:{round(1 / PROC_TRAY_GUTTER_SLOPE)} gutter fall (Z{fmt_num(PROC_TRAY_GUTTER_Z_END)} → "
        f"Z{fmt_num(PROC_TRAY_GUTTER_Z_CENTER)}); the sheet flexes to follow; the well bottom rests on Z0.",
        f"7. Gutter wheel bridges ×2, LOOSE — one per wheel track (container X{fmt_num(SPRAY_WHEEL_X_L)} / "
        f"X{fmt_num(SPRAY_WHEEL_X_R)}), DETAIL B.",
    ], 1, 98, spacing=12, fs=6, font=FONT, width=98, pad_x=1.0)

    # ══ title block ═══════════════════════════════════════════════════════════════════════════════════════════════
    ax_tb = fig.add_axes([0.04, 0.003, 0.92, 0.04])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 11 OF {TOTAL_SHEETS}",
                drawing_title="PROCESSING-TRAY PAN",
                subtitle=f"FABRICATION — 16 ga 316/304 SS, {PROC_TRAY_PANEL_N}-PANEL ({PROC_TRAY_PANEL_N - 1} BOLTED LAPS)",
                scale_note="PLAN = FLAT PATTERN · SECTIONS Z EXAGGERATED · DETAIL B TRUE SCALE — ALL DIMS IN mm",
                height=0.7)
    _save(fig, "spray-bar-sheet11")


def draw_sheet12():
    # Carriage cheeks (SPRAY_CHEEK_*), as built by generate_spraybar_model._carriage(): one 304 angle per wing, cut to
    # the carriage footprint; vertical leg through-bolted across the beam over a crush tube, horizontal leg bolted
    # down through the wing.
    L, LEG, T = SPRAY_CHEEK_L, SPRAY_CHEEK_LEG, SPRAY_CHEEK_T
    E, XP, H_D = SPRAY_CHEEK_BOLT_EDGE, SPRAY_CHEEK_BOLT_XP, SPRAY_CHEEK_HOLE_D
    hr = H_D / 2
    dy, dx = 10, 12                      # dimension-line offsets below / right of each view
    tb_h = round(SPRAY_CHEEK_BOLT_RISE - SPRAY_CHEEK_Z0, 2)          # through-bolt hole above the leg underside
    wb_y = round(SPRAY_CHEEK_WING_Y - SPRAY_BAR_BEAM_W / 2, 2)       # wing-bolt hole from the vertical leg's outer face
    n_cheek = 2 * SPRAY_CARRIAGE_WINGS
    n_tube = 2 * SPRAY_CARRIAGE_WINGS // 2 * 2

    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor(C_BG)

    def hole(ax, x, y):
        ax.add_patch(Circle((x, y), hr, fill=False, ec=C_FRAME, lw=1.1, zorder=8))
        ax.plot([x - hr - 1.5, x + hr + 1.5], [y, y], color=C_FRAME, lw=0.4, zorder=8)
        ax.plot([x, x], [y - hr - 1.5, y + hr + 1.5], color=C_FRAME, lw=0.4, zorder=8)

    # ══ A — END VIEW (section through the angle) ══════════════════════════════
    ax = fig.add_axes([0.03, 0.30, 0.22, 0.62])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-26, LEG + 22); ax.set_ylim(-22, LEG + 40)
    ax.add_patch(Polygon([(0, 0), (LEG, 0), (LEG, T), (T, T), (T, LEG), (0, LEG)], closed=True, fill=False,
                         ec=C_FRAME, lw=1.4, hatch="////", zorder=6))
    for (x0, y0, x1, y1) in ((-3, tb_h, T + 3, tb_h), (wb_y, -3, wb_y, T + 3)):
        ax.plot([x0, x1], [y0, y1], color=C_FRAME, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=7)
    draw_dim_h(ax, 0, LEG, -8, f"{fmt_in(LEG)}", fs=6, font=FONT, above=False)
    draw_dim_v(ax, -8, 0, LEG, f"{fmt_in(LEG)}", fs=6, font=FONT)
    draw_dim_v(ax, LEG + 6, 0, T, f"{fmt_in(T)}", fs=6, font=FONT, right=True)
    ax.plot([T, LEG + 14], [tb_h, tb_h], **WIT)
    draw_dim_v(ax, LEG + dx, 0, tb_h, f"{fmt_mm(tb_h)}", fs=6, font=FONT, right=True)
    ax.plot([wb_y, wb_y], [T, -16], **WIT)
    draw_dim_h(ax, 0, wb_y, -15, f"{fmt_mm(wb_y)}", fs=6, font=FONT, above=False)
    ax.text(0, LEG + 10, "A  END VIEW", ha="left", va="bottom", fontsize=8, fontweight="bold", color=C_FRAME, **FONT)
    ax.text(0, LEG + 4, "vertical leg → beam face · horizontal leg → wing top", ha="left", va="bottom", fontsize=5.5,
            color=C_DIM, **FONT)

    # ══ B — VERTICAL LEG (outer face, X × Z) ══════════════════════════════════
    ax = fig.add_axes([0.28, 0.58, 0.40, 0.34])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-16, L + 40); ax.set_ylim(-26, LEG + 18)
    ax.add_patch(Rectangle((0, 0), L, LEG, fill=False, ec=C_FRAME, lw=1.6, zorder=6))
    ax.plot([0, L], [T, T], color=C_FRAME, lw=0.6, ls=(0, (4, 2)), zorder=6)
    for x in (E, E + XP):
        hole(ax, x, tb_h)
        ax.plot([x, x], [tb_h - hr, -18], **WIT)
    draw_dim_h(ax, 0, E, -dy, f"{fmt_mm(E)}", fs=6, font=FONT, above=False)
    draw_dim_h(ax, E, E + XP, -dy, f"{fmt_mm(XP)}", fs=6, font=FONT, above=False)
    draw_dim_h(ax, E + XP, L, -dy, f"{fmt_mm(L - E - XP)}", fs=6, font=FONT, above=False)
    draw_dim_h(ax, 0, L, LEG + 6, f"{fmt_mm(L)} CUT", fs=6.5, font=FONT)
    ax.plot([E + XP + hr, L + dx], [tb_h, tb_h], **WIT)
    draw_dim_v(ax, L + dx - 2, 0, tb_h, f"{fmt_mm(tb_h)}", fs=6, font=FONT, right=True)
    leader(ax, E + hr * 0.7, tb_h + hr * 0.7, E + 8, LEG + 12,
           f"2× {fmt_dia(H_D)} THRU — THROUGH-BOLTS (match-drill with the beam)", fs=5.8, color=C_FRAME, font=FONT)
    ax.text(-14, LEG / 2, "B", ha="left", va="center", fontsize=9, fontweight="bold", color=C_FRAME, **FONT)

    # ══ C — HORIZONTAL LEG (plan, X × Yd) ═════════════════════════════════════
    ax = fig.add_axes([0.28, 0.27, 0.40, 0.30])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-16, L + 40); ax.set_ylim(-22, LEG + 14)
    ax.add_patch(Rectangle((0, 0), L, LEG, fill=False, ec=C_FRAME, lw=1.6, zorder=6))
    ax.plot([0, L], [T, T], color=C_FRAME, lw=0.6, ls=(0, (4, 2)), zorder=6)
    for x in (E, E + XP):
        hole(ax, x, wb_y)
    ax.plot([E + XP + hr, L + dx], [wb_y, wb_y], **WIT)
    draw_dim_v(ax, L + dx - 2, 0, wb_y, f"{fmt_mm(wb_y)}", fs=6, font=FONT, right=True)
    leader(ax, E + XP + hr * 0.7, wb_y + hr * 0.7, E + XP - 4, LEG + 8,
           f"2× {fmt_dia(H_D)} THRU — WING BOLTS (same X as B)", fs=5.8, color=C_FRAME, font=FONT)
    ax.text(0, -12, "looking down on the +Yd cheek at the LEFT beam end · vertical-leg outer face (beam side) at the bottom edge", ha="left", va="top", fontsize=5.5,
            color=C_DIM, **FONT)
    ax.text(-14, LEG / 2, "C", ha="left", va="center", fontsize=9, fontweight="bold", color=C_FRAME, **FONT)

    # ══ D — CRUSH TUBE ════════════════════════════════════════════════════════
    ax = fig.add_axes([0.72, 0.40, 0.25, 0.40])
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    TL, OD, ID = SPRAY_CRUSH_TUBE_L, SPRAY_CRUSH_TUBE_OD, SPRAY_CRUSH_TUBE_ID
    ax.set_xlim(-12, TL + 14); ax.set_ylim(-16, OD + 26)
    ax.add_patch(Rectangle((0, 0), TL, OD, fill=False, ec=C_FRAME, lw=1.4, zorder=6))
    for y in ((OD - ID) / 2, (OD + ID) / 2):
        ax.plot([0, TL], [y, y], color=C_FRAME, lw=0.6, ls=(0, (4, 2)), zorder=6)
    draw_dim_h(ax, 0, TL, -6, f"{fmt_mm(TL)}", fs=6, font=FONT, above=False)
    draw_dim_v(ax, TL + 5, 0, OD, f"{fmt_dia(OD)} OD", fs=5.6, font=FONT, right=True)
    ax.text(0, OD + 8, f"D  CRUSH TUBE ×{n_tube}", ha="left", va="bottom", fontsize=8, fontweight="bold",
            color=C_FRAME, **FONT)
    ax.text(0, OD + 3, f"304 tube 5/16in OD × 0.035in wall (bore {fmt_dia(ID)})", ha="left", va="bottom", fontsize=5.5,
            color=C_DIM, **FONT)

    # ══ notes ═════════════════════════════════════════════════════════════════
    axn = fig.add_axes([0.04, 0.075, 0.92, 0.17]); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "CARRIAGE CHEEKS — FABRICATION + ASSEMBLY NOTES:",
        f"1. CHEEK: 304 angle {fmt_in(LEG)} × {fmt_in(LEG)} × {fmt_in(T)} (spray-cheek-angle), cut square to {fmt_mm(L)}; "
        f"{n_cheek} REQ (one per wing). Deburr. Cut list: {n_cheek} × {fmt_mm(L)} + kerfs from a 1 ft length.",
        f"2. CRUSH TUBE: 304 tube 5/16in OD × 0.035in wall (spray-crush-tube), cut to {fmt_mm(TL)} (the beam's inside "
        f"width less 0.1mm) and deburr; {n_tube} REQ. It stops the through-bolt crushing the 1.6mm beam walls.",
        f"3. ASSEMBLE: bolt each cheek's horizontal leg to its wing (2× M5×{SPRAY_CHEEK_WING_BOLT_L} flat head, countersunk flush in the wing's underside (90° csk Ø10.4), nyloc on the leg top). "
        f"Clamp both cheeks on the beam at the station, match-drill {fmt_dia(H_D)} through cheek, both beam walls and "
        f"cheek in one pass; slide a crush tube in from the open beam end onto each hole (locate it with the bolt), then "
        f"fit 2× M5×{SPRAY_CHEEK_BOLT_L} hex through-bolts, washers, nyloc. Snug, not crushed.",
        "4. General linear ±0.5mm · hole position ±0.3mm · holes +0.2/0. Assembly: Sheet 2 (section), Sheets 5–6 (plans).",
    ], 1.5, 94, spacing=14, fs=6.4, font=FONT, width=97, pad_x=1.5, wrap=230)

    # ══ title block ═══════════════════════════════════════════════════════════
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.05])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 12 OF {TOTAL_SHEETS}",
                drawing_title="CARRIAGE CHEEKS + CRUSH TUBES",
                subtitle=f"FABRICATION — 304 ANGLE {fmt_in(LEG)}×{fmt_in(LEG)}×{fmt_in(T)} ({n_cheek} REQ) · 304 TUBE ({n_tube} REQ)",
                scale_note="ENLARGED DETAIL — ALL DIMS IN mm", height=0.7)
    _save(fig, "spray-bar-sheet12")


def _sheet_ax(fig, rect, xlim, ylim, title):
    ax = fig.add_axes(rect)
    ax.set_facecolor(C_BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.text(xlim[0], ylim[1], title, ha="left", va="top", fontsize=7.5, fontweight="bold", color=C_FRAME, **FONT)
    return ax


def draw_sheet13():
    """Carriage small parts: the axle saddle (formed + flat blank), the acetal wheel, the axle + cotter pin."""
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor(C_BG)
    t, ri, r2 = SPRAY_CARRIAGE_STRAP_T, SPRAY_CARRIAGE_STRAP_RI, SPRAY_CARRIAGE_STRAP_R2
    foot, dy, sw = SPRAY_CARRIAGE_STRAP_FOOT, SPRAY_CARRIAGE_SADDLE_DY, SPRAY_CARRIAGE_STRAP_W
    rise = SPRAY_CARRIAGE_PLATE_RISE - SPRAY_BAR_AXLE_RISE          # axle CL → foot top (= wing underside)
    hr = SPRAY_CARRIAGE_HOLE_D / 2
    flat = spray_saddle_flat()
    dev = flat["dev"]
    m = foot / 2                                                     # panel margin, scaled to the part

    # ── A: saddle as formed (section across the axle) ──
    ax = _sheet_ax(fig, [0.03, 0.55, 0.30, 0.40], (-foot - m, foot + m), (-foot, foot),
                   "A  AXLE SADDLE — AS FORMED (section)")
    ax.add_patch(Polygon(spray_saddle_profile(0, 0, rise), closed=True, fc=C_UCLAMP, ec=C_FRAME, lw=1.2, zorder=5))
    ax.add_patch(Circle((0, 0), SPRAY_CARRIAGE_AXLE_D / 2, fill=False, ec=C_CL, lw=0.8, ls=(0, (4, 2)), zorder=6))
    for k in (-1, 1):
        for e in (-hr, hr):
            ax.plot([k * dy + e] * 2, [rise - t, rise], color=C_FRAME, lw=0.5, ls=(0, (3, 2)), zorder=6)
        ax.plot([k * dy] * 2, [rise - t - m / 4, rise + m], **WIT)
    draw_dim_h(ax, -foot, foot, rise + m / 2, f"{fmt_mm(2 * foot)} OVER FEET", fs=5.6, font=FONT)
    draw_dim_h(ax, -dy, dy, rise + m, f"{fmt_mm(2 * dy)} — 2× {fmt_dia(SPRAY_CARRIAGE_HOLE_D)}", fs=5.6,
               font=FONT)
    draw_dim_v(ax, foot + m / 4, -ri - t, rise, f"{fmt_mm(rise + ri + t)}", fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, -foot - m / 4, rise - t, rise, f"{fmt_stock(t)}", fs=5.2, font=FONT)
    leader(ax, 0, -ri, -m, -foot + m / 2, f"R{fmt_num(ri)} INSIDE, 180° — over a {fmt_dia(2 * ri)} mandrel\n"
           f"(axle {fmt_dia(SPRAY_CARRIAGE_AXLE_D)} + {fmt_mm(ri - SPRAY_CARRIAGE_AXLE_D / 2)} clearance)",
           fs=5.4, color=C_FRAME, ha="right", font=FONT, zorder=20)
    leader(ax, ri + t, rise - t, foot - m / 4, -foot + m / 2, f"R{fmt_num(r2)} INSIDE, 90° ×2",
           fs=5.4, color=C_FRAME, font=FONT, zorder=20)

    # ── B: flat blank ──
    ax = _sheet_ax(fig, [0.36, 0.55, 0.30, 0.40], (-m, dev + m), (-sw * 4.2, sw * 3.6),
                   f"B  AXLE SADDLE — FLAT BLANK ×{4 * SPRAY_CARRIAGE_WINGS}")
    ax.add_patch(Rectangle((0, 0), dev, sw, fc=C_UCLAMP, ec=C_FRAME, lw=1.4, zorder=5))
    for xb in flat["lines"]:
        ax.plot([xb, xb], [-sw / 4, sw * 1.25], color=C_FRAME, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=6)
    for xh in (flat["hole"], dev - flat["hole"]):
        ax.add_patch(Circle((xh, sw / 2), hr, fill=False, ec=C_FRAME, lw=1.0, zorder=7))
        ax.plot([xh, xh], [sw / 2, sw + sw * 1.5], **WIT)
    zones = ((flat["lines"][0], flat["lines"][1], f"UP 90°\nR{fmt_num(r2)}"),
             (flat["lines"][1], flat["lines"][2], f"DOWN 180° R{fmt_num(ri)}"),
             (flat["lines"][2], flat["lines"][3], f"UP 90°\nR{fmt_num(r2)}"))
    for a, b, lbl in zones:
        ax.text((a + b) / 2, sw * 1.15 if "90" in lbl else sw / 2, lbl, ha="center",
                va="bottom" if "90" in lbl else "center", fontsize=4.6, color=C_FRAME, **FONT, zorder=8)
    leader(ax, dev - flat["hole"] + hr * 0.7, sw / 2 - hr * 0.7, dev + m / 2, -sw * 0.4,
           f"2× {fmt_dia(SPRAY_CARRIAGE_HOLE_D)}\n(drill after forming)", fs=5, color=C_FRAME, ha="center", font=FONT,
           zorder=20)
    draw_dim_h(ax, 0, dev, sw + sw * 1.5, f"{fmt_mm(dev)} DEVELOPED", fs=5.8, font=FONT)
    draw_dim_h(ax, 0, flat["hole"], sw + sw * 0.6, f"{fmt_mm(flat['hole'])}", fs=5.2, font=FONT)
    draw_dim_h(ax, dev - flat["hole"], dev, sw + sw * 0.6, f"{fmt_mm(flat['hole'])}", fs=5.2, font=FONT)
    for i, xb in enumerate(flat["lines"]):
        draw_dim_h(ax, 0, xb, -sw * (0.6 + 0.7 * i), f"{fmt_mm(xb)}", fs=5.2, font=FONT, above=False)
    draw_dim_v(ax, -m / 2, 0, sw, f"{fmt_stock(sw)}", fs=5.2, font=FONT)
    ax.text(dev / 2, -sw * 4.1, f"bend-zone tangent lines from the left end · K = {SPRAY_CARRIAGE_STRAP_K:g}"
            f" · {fmt_stock(t)} × {fmt_in(sw)} 304 flat bar", ha="center", va="bottom", fontsize=5.2, color=C_DIM, **FONT)

    # ── C: acetal wheel ──
    D, W, B = SPRAY_WHEEL_ROD_D, SPRAY_BAR_WHEEL_W, SPRAY_WHEEL_BORE_D
    ch = SPRAY_WHEEL_CHAMFER
    sx0 = D                                                          # side view, one diameter right of the front view
    ax = _sheet_ax(fig, [0.69, 0.55, 0.29, 0.40], (-D * 0.9, sx0 + D * 0.9), (-D, D),
                   f"C  ACETAL WHEEL ×{2 * SPRAY_BAR_WHEELS_PER_SIDE}")
    ring = [Circle((0, 0), D / 2, fc=C_NYLON, ec=C_FRAME, lw=1.2, zorder=5),
            Circle((0, 0), B / 2, fc=C_BG, ec=C_FRAME, lw=1.0, zorder=6)]
    for p in ring:
        ax.add_patch(p)
    ax.plot([-D / 2 - ch * 6, D / 2 + ch * 6], [0, 0], color=C_CL, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=7)
    ax.plot([0, 0], [-D / 2 - ch * 6, D / 2 + ch * 6], color=C_CL, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=7)
    side = [(sx0 - W / 2 + ch, -D / 2), (sx0 + W / 2 - ch, -D / 2), (sx0 + W / 2, -D / 2 + ch),
            (sx0 + W / 2, D / 2 - ch), (sx0 + W / 2 - ch, D / 2), (sx0 - W / 2 + ch, D / 2),
            (sx0 - W / 2, D / 2 - ch), (sx0 - W / 2, -D / 2 + ch)]
    ax.add_patch(Polygon(side, closed=True, fc=C_NYLON, ec=C_FRAME, lw=1.2, hatch="////", zorder=5))
    ax.add_patch(Rectangle((sx0 - W / 2, -B / 2), W, B, fc=C_BG, ec=C_FRAME, lw=1.0, zorder=6))
    draw_dim_v(ax, -D / 2 - D / 6, -D / 2, D / 2, f"{fmt_stock(D)}\nROD AS PURCHASED", fs=5.2, font=FONT)
    draw_dim_h(ax, sx0 - W / 2, sx0 + W / 2, -D / 2 - D / 8, f"{fmt_mm(W)} ±{fmt_mm(SPRAY_WHEEL_W_TOL)}", fs=5.4, font=FONT, above=False)
    draw_dim_v(ax, sx0 + W / 2 + D / 6, -B / 2, B / 2, f"{fmt_dia(B)} +{fmt_num(SPRAY_WHEEL_BORE_TOL)}/0", fs=5.2, font=FONT, right=True)
    leader(ax, sx0 + W / 2 - ch / 2, D / 2 - ch / 2, sx0 + W / 2, D * 0.75,
           f"{fmt_mm(ch)} × 45° — OD + BORE, BOTH FACES", fs=5.2, color=C_FRAME, ha="center", font=FONT, zorder=20)
    ax.text(sx0, -D * 0.95, "SECTION ON THE AXIS", ha="center", va="bottom", fontsize=5.2, color=C_DIM, **FONT)

    # ── D: axle + cotter at one wheel (plan) ──
    L, Ad, head_d, head_t = SPRAY_CARRIAGE_AXLE_L, SPRAY_CARRIAGE_AXLE_D, SPRAY_CARRIAGE_AXLE_HEAD_D, SPRAY_CARRIAGE_AXLE_HEAD_T
    sad_o = SPRAY_CARRIAGE_SADDLE_DX + sw / 2                        # outer saddle face from the wheel CL
    tip = L / 2
    hole_x = tip - SPRAY_CARRIAGE_COTTER_MAX
    cl_ = SPRAY_CARRIAGE_COTTER_L
    ax = _sheet_ax(fig, [0.03, 0.17, 0.46, 0.34], (-tip - L / 3, tip + L / 2), (-foot - L / 3, foot + L / 2),
                   f"D  AXLE + COTTER PIN ×{2 * SPRAY_BAR_WHEELS_PER_SIDE} — PLAN AT ONE WHEEL (looking down)")
    ax.add_patch(Rectangle((-tip, -Ad / 2), L, Ad, fc="#D0D0D8", ec=C_FRAME, lw=1.0, zorder=5))
    ax.add_patch(Rectangle((-tip - head_t, -head_d / 2), head_t, head_d, fc="#B8B8C0", ec=C_FRAME, lw=1.0, zorder=5))
    ax.add_patch(Rectangle((-W / 2, -D / 2), W, D, fc=C_NYLON, ec=C_FRAME, lw=1.0, alpha=0.9, zorder=6))
    for k in (-1, 1):
        ax.add_patch(Rectangle((k * SPRAY_CARRIAGE_SADDLE_DX - sw / 2, -foot), sw, 2 * foot, fc=C_UCLAMP, ec=C_FRAME,
                               lw=0.9, alpha=0.9, zorder=6.5))
    ax.add_patch(Rectangle((hole_x - SPRAY_CARRIAGE_COTTER_D / 2, -cl_ / 2), SPRAY_CARRIAGE_COTTER_D, cl_,
                           fc="#CC0000", ec=C_FRAME, lw=0.6, zorder=7))
    for xw in (sad_o, hole_x, tip):
        ax.plot([xw, xw], [Ad / 2, foot + L / 4], **WIT)
    draw_dim_h(ax, sad_o, tip, foot + L / 10, f"{fmt_mm(SPRAY_CARRIAGE_AXLE_OVER)} PAST THE SADDLE",
               fs=5.4, font=FONT, lbl_bg=True)
    draw_dim_h(ax, hole_x, tip, foot + L / 4, f"≤ {fmt_num(math.floor(SPRAY_CARRIAGE_COTTER_MAX * 10) / 10)}mm "
               "TIP → COTTER-HOLE CL", fs=5.4, font=FONT)
    draw_dim_h(ax, -tip, tip, -foot - L / 8, f"{fmt_dia(Ad)} × {fmt_mm(L)} 304 CLEVIS PIN", fs=5.4,
               font=FONT, above=False)
    leader(ax, hole_x, -cl_ / 2, tip + L / 10, -foot, f"{fmt_dia(SPRAY_CARRIAGE_COTTER_D)} COTTER PIN, "
           f"{fmt_in(SPRAY_CARRIAGE_COTTER_D)} × {fmt_in(cl_)} ZINC (98338A175)", fs=5.4, color="#CC0000", font=FONT, zorder=20)
    leader(ax, -tip - head_t, head_d / 2, -tip - L / 4, foot + L / 10, f"HEAD {fmt_dia(head_d)} — INBOARD SIDE", fs=5.4, color=C_FRAME,
           font=FONT, zorder=20)
    leader(ax, -SPRAY_CARRIAGE_SADDLE_DX, -foot, -tip - L / 12, -foot - L / 16, "SADDLE (A/B)",
           fs=5.4, color=C_FRAME, ha="right", font=FONT, zorder=20)

    # ── notes ──
    axn = fig.add_axes([0.52, 0.17, 0.45, 0.34]); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "CARRIAGE SMALL PARTS — FABRICATION NOTES:",
        f"1. SADDLE: 304 SS {fmt_in(t)} × {fmt_in(sw)} flat bar (spray-saddle-clamp), cut {fmt_mm(dev)}. Form the "
        f"180° hump over a {fmt_dia(2 * ri)} mandrel, then the two 90° foot bends (inside R{fmt_num(r2)}). Bend "
        f"allowance at K = {SPRAY_CARRIAGE_STRAP_K:g}: form ONE first and trim the blank so the feet measure "
        f"{fmt_mm(2 * foot)} over. The {fmt_dia(SPRAY_CARRIAGE_HOLE_D)} holes sit on the foot flats — drill after "
        "forming, through the wing as a jig (Sheet 10), so they line up with its holes.",
        f"2. WHEEL: part {fmt_mm(W)} slugs off the {fmt_in(D)} acetal rod (spray-skate-wheel); OD left as purchased; "
        f"faces square to the bore within 0.1mm; bore {fmt_dia(B)} +{fmt_num(SPRAY_WHEEL_BORE_TOL)}/0 — it runs on "
        f"the {fmt_dia(Ad)} axle with no bearing. The wheel floats {fmt_mm(SPRAY_CARRIAGE_SADDLE_DX - sw / 2 - W / 2)} "
        "each side between the saddles.",
        f"3. AXLE + COTTER: the clevis pin (spray-axle-pin) is centered on the wheel; its tip runs "
        f"{fmt_mm(SPRAY_CARRIAGE_AXLE_OVER)} past the outer saddle face, so the {fmt_dia(SPRAY_CARRIAGE_COTTER_D)} "
        f"cotter hole must have its CL no more than {fmt_num(math.floor(SPRAY_CARRIAGE_COTTER_MAX * 10) / 10)}mm "
        "from the tip. Check on receipt (the listing gives no hole position); if it sits further in, cross-drill "
        f"{fmt_dia(SPRAY_CARRIAGE_COTTER_D)} at {fmt_mm(SPRAY_CARRIAGE_COTTER_D)} from the tip. Cotter pin: "
        f"spray-cotter-pin, legs bent back. Fit the pin HEAD INBOARD and the cotter at the OUTBOARD (tray-rim) end: the pin tip "
        f"is {fmt_mm(SPRAY_BEAM_X_L + SPRAY_CARRIAGE_X_C - SPRAY_CARRIAGE_AXLE_L / 2 - PROC_TRAY_X_L - SPRAY_BAR_TRAY_FLOOR)} "
        "from the left rim, so a head there would leave less than 10mm.",
        "4. General linear ±0.5mm · holes +0.2/0 · deburr all edges.",
    ], 1.5, 96, spacing=5.6, fs=6.2, font=FONT, width=97, pad_x=1.5, wrap=118)

    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.05])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 13 OF {TOTAL_SHEETS}", drawing_title="CARRIAGE SMALL PARTS",
                subtitle=f"FABRICATION — AXLE SADDLE ({4 * SPRAY_CARRIAGE_WINGS} REQ) · ACETAL WHEEL "
                         f"({2 * SPRAY_BAR_WHEELS_PER_SIDE} REQ) · AXLE + COTTER",
                scale_note="ENLARGED DETAIL — ALL DIMS IN mm", height=0.7)
    _save(fig, "spray-bar-sheet13")


def draw_sheet14():
    """Spray arm: the slit arm tube and the turned adapter onto the igus M10 ball stud."""
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor(C_BG)
    OD, ID, Wt = SPRAY_ARM_TUBE_OD, SPRAY_ARM_TUBE_ID, SPRAY_ARM_TUBE_WALL
    SL, SW = SPRAY_ARM_SLIT_L, SPRAY_ARM_SLIT_W
    BD, BL = SPRAY_ARM_ADAPTER_BODY_D, SPRAY_ARM_ADAPTER_BODY_L
    PD, PL = SPRAY_ARM_ADAPTER_SPIGOT_D, SPRAY_ARM_ADAPTER_SPIGOT_L
    TL, TD = SPRAY_ARM_TAP_L, SPRAY_ARM_TAP_DRILL_D
    ch = SPRAY_ARM_ADAPTER_CHAMFER
    CW = SPRAY_ARM_COLLAR_W
    show = SPRAY_ARM_TUBE_L / 4                                      # drawn tube length either side of the break

    # ── A: arm tube (elevation, broken — the cut length is open) ──
    ax = _sheet_ax(fig, [0.03, 0.55, 0.62, 0.40], (-OD * 2, 2 * show + OD * 3), (-OD * 2.6, OD * 2.4),
                   "A  ARM TUBE ×1 — ELEVATION (broken; slit end left)")
    gap = OD / 2
    for x0, x1 in ((0, show), (show + gap, 2 * show + gap)):
        ax.add_patch(Rectangle((x0, -OD / 2), x1 - x0, OD, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.2, zorder=5))
        ax.plot([x0, x1], [ID / 2, ID / 2], color=C_FRAME, lw=0.5, ls=(0, (4, 2)), zorder=6)
        ax.plot([x0, x1], [-ID / 2, -ID / 2], color=C_FRAME, lw=0.5, ls=(0, (4, 2)), zorder=6)
    ax.add_patch(Rectangle((0, -SW / 2), SL, SW, fc=C_BG, ec=C_FRAME, lw=0.8, zorder=7))
    xe = 2 * show + gap
    draw_dim_h(ax, 0, SL, OD, f"{fmt_mm(SL)} SLIT", fs=5.8, font=FONT)
    leader(ax, SL / 2, SW / 2, SL * 1.5, OD * 1.6, f"{fmt_mm(SW)} WIDE (one hacksaw kerf), on the tube axis",
           fs=5.6, color=C_FRAME, font=FONT, zorder=20)
    draw_dim_h(ax, 0, xe, -OD * 1.4, f"{fmt_mm(SPRAY_ARM_TUBE_L)} CUT LENGTH", fs=6.2, font=FONT,
               above=False)
    draw_dim_v(ax, xe + OD, -OD / 2, OD / 2, f"{fmt_stock(OD)}", fs=5.6, font=FONT, right=True)
    ax.text(show + gap / 2, OD, "BREAK", ha="center", va="bottom", fontsize=5, color=C_DIM, **FONT)
    ax.text(xe / 2, -OD * 2.4, f"6061-T6 {fmt_in(OD)} OD × {Wt / 25.4:.3f}in wall (spray-arm-tube, "
            f"{SPRAY_ARM_TUBE_STOCK_L / 304.8:g} ft stick, 9056K756) · bore {fmt_dia(ID)} nominal — measure it, the adapter "
            "spigot is turned to it", ha="center", va="bottom", fontsize=5.6, color=C_DIM, **FONT)

    # ── B: tube end section ──
    ax = _sheet_ax(fig, [0.70, 0.55, 0.27, 0.40], (-OD * 1.4, OD * 1.6), (-OD * 1.3, OD * 1.3),
                   "B  TUBE SECTION AT THE SLIT")
    ring_patch = mpatches.Wedge((0, 0), OD / 2, 0, 360, width=Wt, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.2, zorder=5)
    ax.add_patch(ring_patch)
    ax.add_patch(Rectangle((OD / 2 - Wt * 1.2, -SW / 2), Wt * 1.4, SW, fc=C_BG, ec="none", zorder=6))
    draw_dim_h(ax, -OD / 2, OD / 2, -OD * 0.8, f"{fmt_stock(OD)} OD", fs=5.6, font=FONT, above=False)
    draw_dim_h(ax, -ID / 2, ID / 2, OD * 0.7, f"{fmt_dia(ID)} BORE (nom.)", fs=5.6, font=FONT)
    leader(ax, OD / 2, 0, OD * 0.9, -OD * 0.3, "SLIT", fs=5.6, color=C_FRAME, font=FONT, zorder=20)

    # ── C: turned adapter (half section, axis horizontal, stud end left) ──
    xl = -BL
    ax = _sheet_ax(fig, [0.03, 0.15, 0.46, 0.36], (xl - BL, PL + BL), (-BD, BD * 1.25),
                   "C  ARM ADAPTER ×1 — HALF SECTION (turned 6061-T6, anodized)")
    upper = [(xl, 0), (xl, BD / 2 - ch), (xl + ch, BD / 2), (0, BD / 2), (0, PD / 2), (PL - ch, PD / 2),
             (PL, PD / 2 - ch), (PL, 0)]
    ax.add_patch(Polygon(upper, closed=True, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.2, hatch="////", zorder=5))
    ax.add_patch(Rectangle((xl, 0), TL, TD / 2, fc=C_BG, ec=C_FRAME, lw=0.8, zorder=6))
    lower = [(xl, 0), (xl, -BD / 2 + ch), (xl + ch, -BD / 2), (0, -BD / 2), (0, -PD / 2), (PL - ch, -PD / 2),
             (PL, -PD / 2 + ch), (PL, 0)]
    ax.add_patch(Polygon(lower, closed=True, fc="none", ec=C_FRAME, lw=1.2, zorder=5))
    ax.plot([xl, xl + TL], [-TD / 2, -TD / 2], color=C_FRAME, lw=0.6, ls=(0, (3, 2)), zorder=6)
    ax.plot([xl - BL / 4, PL + BL / 4], [0, 0], color=C_CL, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=7)
    for xw in (xl, 0, PL):
        ax.plot([xw, xw], [BD / 2, BD * 0.85], **WIT)
    draw_dim_h(ax, xl, 0, BD * 0.7, f"{fmt_mm(BL)} BODY", fs=5.6, font=FONT)
    draw_dim_h(ax, 0, PL, BD * 0.7, f"{fmt_mm(PL)} SPIGOT", fs=5.6, font=FONT)
    draw_dim_h(ax, xl, PL, BD * 0.85, f"{fmt_mm(BL + PL)} OVERALL", fs=5.6, font=FONT)
    draw_dim_v(ax, xl - BL / 3, -BD / 2, BD / 2, f"{fmt_stock(BD)}", fs=5.4, font=FONT)
    draw_dim_v(ax, PL + BL / 3, -PD / 2, PD / 2, f"{fmt_dia(PD)} SLIP FIT\non the MEASURED tube bore", fs=5.4, font=FONT, right=True)
    draw_dim_h(ax, xl, xl + TL, -BD * 0.7, f"M10×1.5 × {fmt_mm(TL)} FULL THREAD (tap drill {fmt_dia(TD)})",
               fs=5.4, font=FONT, above=False)
    leader(ax, PL - ch / 2, PD / 2 - ch / 2, PL + BL / 4, BD * 0.6, f"{fmt_mm(ch)} × 45° all edges", fs=5.2,
           color=C_FRAME, font=FONT, zorder=20)

    # ── D: assembly on the ball stud (elevation, axis horizontal) ──
    eng = SPRAY_ARM_STUD_ENGAGE
    nut_h, stud_d = SPRAY_ARM_JAMNUT_H, SPRAY_JOINT_STUD_D
    xn = xl - nut_h
    cx0 = (PL - CW) / 2                                              # collar centered on the spigot
    ax = _sheet_ax(fig, [0.52, 0.15, 0.45, 0.36], (xn - BL * 1.4, PL + BL * 1.6), (-BD * 1.1, BD * 1.3),
                   "D  ASSEMBLY ON THE BALL STUD")
    ax.add_patch(Rectangle((xn - BL, -stud_d / 2), BL + nut_h + eng, stud_d, fc="#D8D0BC", ec=C_FRAME, lw=0.8,
                           zorder=4))
    ax.add_patch(Rectangle((xn, -BD / 3), nut_h, 2 * BD / 3, fc="#B8B8C0", ec=C_FRAME, lw=0.9, zorder=6))
    ax.add_patch(Rectangle((xl, -BD / 2), BL, BD, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.0, alpha=0.6, zorder=5))
    ax.add_patch(Rectangle((0, -PD / 2), PL, PD, fc=C_ALUM_FILL, ec=C_FRAME, lw=1.0, alpha=0.6, zorder=5))
    ax.add_patch(Rectangle((0, -OD / 2), PL + BL * 1.4, OD, fill=False, ec=C_FRAME, lw=1.2, zorder=6))
    ax.add_patch(Rectangle((cx0, -BD * 0.7), CW, BD * 1.4, fc="#9A9AA2", ec=C_FRAME, lw=1.0, alpha=0.85, zorder=7))
    for xw in (0, cx0, cx0 + CW, PL):
        ax.plot([xw, xw], [OD / 2, BD * 1.05], **WIT)
    draw_dim_h(ax, 0, cx0, BD, f"{fmt_mm(cx0)}", fs=5.2, font=FONT, lbl_bg=True)
    draw_dim_h(ax, cx0, cx0 + CW, BD * 0.8, f"{fmt_stock(CW)} COLLAR", fs=5.2, font=FONT, lbl_bg=True)
    draw_dim_h(ax, xl, xl + eng, -BD * 0.8, f"{fmt_mm(eng)} STUD IN", fs=5.2, font=FONT, above=False)
    leader(ax, xn + nut_h / 2, BD / 3, xn - BL, BD * 0.8, f"M10 JAM NUT ({fmt_mm(nut_h)})", fs=5.2, color=C_FRAME,
           font=FONT, zorder=20)
    leader(ax, xn - BL / 2, -stud_d / 2, xn - BL * 1.35, -BD * 0.55, f"igus M10 BALL STUD ({fmt_mm(SPRAY_JOINT_THREAD_L)} thread)",
           fs=5.2, color=C_FRAME, font=FONT, zorder=20)
    leader(ax, PL + BL, -OD / 2, PL + BL / 2, -BD * 0.9, "ARM TUBE butts the shoulder; slit over the spigot",
           fs=5.2, color=C_FRAME, ha="center", font=FONT, zorder=20)

    axn = fig.add_axes([0.04, 0.065, 0.92, 0.075]); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "SPRAY ARM — FABRICATION NOTES:",
        f"1. TUBE: cut {fmt_mm(SPRAY_ARM_TUBE_L)} from the {SPRAY_ARM_TUBE_STOCK_L / 304.8:g} ft stick (the rest is a spare arm), square and deburr both ends; saw the {fmt_mm(SL)} slit on the axis at the bottom end.",
        f"2. ADAPTER: turn the spigot 0.05–0.15mm under the measured bore (slip fit); tap M10×1.5 {fmt_mm(TL)} full thread; anodize "
        f"(Type II clear).",
        f"3. ASSEMBLE: jam nut on the stud, adapter on ({fmt_mm(eng)} of thread), lock the nut; tube "
        f"over the spigot to the shoulder; clamp collar (spray-arm-collar) over the slit, centered on the spigot.",
    ], 1.5, 96, spacing=20, fs=6.2, font=FONT, width=97, pad_x=1.5, wrap=230)

    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.05])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 14 OF {TOTAL_SHEETS}", drawing_title="SPRAY ARM",
                subtitle="FABRICATION — ARM TUBE (CUT + SLIT) · TURNED ARM ADAPTER",
                scale_note="ENLARGED DETAIL — ALL DIMS IN mm", height=0.7)
    _save(fig, "spray-bar-sheet14")


if __name__ == "__main__":
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
    draw_sheet4()
    draw_sheet5()
    draw_sheet6()
    draw_sheet7()
    draw_sheet8()
    draw_sheet9()
    draw_sheet10()
    draw_sheet11()
    draw_sheet12()
    draw_sheet13()
    draw_sheet14()
