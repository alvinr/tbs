#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_ibc_stacking_diagram.py  —  TBS-001 IBC Stacking & Securing

Sheet 1 — Cross-section elevation through the IBC stack, looking +X toward
          the sealed end (near/pinhole wall at right, far wall at left):
  Side view showing the 2-tier stack in the right end zone.  Bottom tier
  IBCs sit on the container floor; the stacking frame platform supports
  the top tier.  D-ring lashing points at frame corners.  Container
  ceiling, floor, and right walkway shown for context.

Sheet 2 — Securing arrangement (lash points + strap routing; construction → Frame Sheets 4 + 8):
  Detail A: D-ring lashing point (cross-section, welded to frame).
  Detail B: Anti-rotation lip on platform perimeter (cross-section).
  Detail C: Access gate for lower IBC drain valve (front elevation).
"""

import os
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

from tbs_constants import C_LEN, C_WID, C_HGT, IBC_COL_X, IBC_W, IBC_D, IBC_H_1000, IBC_H_STK_1000, BLUE_IBC_Y, IBC_FAR_Y, WALKWAY_W, WALKWAY_RIGHT_X, C_BLUE_IBC, C_BROWN_IBC, C_WASTE_IBC, EXT_FILL_1_H, EXT_DRAIN_3_H, EXT_DRAIN_4_H, XPORT_BOX_T, XPORT_BOX_FLANGE, XPORT_BOX_Z0, XPORT_BOX_Z1, XPORT_CAP_D, XPORT_CAP_LEVER_SPAN, XPORT_PITCH, CPANEL_X, CPANEL_SHIRT_X, CPANEL_YD, CPANEL_W, CORRIDOR_YD_NEAR, PUMP_X, CPANEL_ZONE_W, IBC_FRAME_RHS, IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, IBC_FOOT_BOLT_EDGE, IBC_FOOT_BOLT_N, DIAGRAMS_DIR
sys_models = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
if sys_models not in os.sys.path:
    os.sys.path.insert(0, sys_models)
import generate_corridor_water_panel as cp   # deep-box frame geometry (single source: cp.frame)
import generate_ibc_model as ib              # tote cap-port positions (single source: ib.cap_ports)
from water_3d import water_3d                # live water.skp pipe routes (sheets 4–5 are projected from it)

from tbs_title_block import title_block
from tbs_drawing import (draw_dim_h, draw_dim_v, leader, draw_notes, fmt_mm, fmt_num, fmt_in, fmt_tube, LBL_BG,
                         valve_ball, valve_check,
                         draw_pipe_path as _tbs_pipe_path,
                         draw_pipe_end as _tbs_pipe_end)
from tbs_constants import IBC_FRAME_RHS, IBC_FRAME_T, LT_STAY_RING_BASE_L
from tbs_constants import IBC_Z0_BOT, IBC_Z0_TOP, IBC_FRAME_TOP_Z, IBC_MAT_T, IBC_MAT_STRIP_W, IBC_MAT_STRIP_L, IBC_MAT_N_STRIPS, IBC_CEILING_CLEARANCE_MM
from tbs_constants import IBC_BAR_ZS, PUMP_PIPE_OD, PUMP_PIPE_WALL, IBC_CAP_D, STRAP_ASSY_WLL_KG, BLUE_SUPPLY_L
from tbs_constants import (IBC_FRONT_BAR_W, IBC_FRONT_RAIL_H, IBC_LASH_RING_YDS, IBC_LASH_RING_BAR_Z, FLOOR_PLATE_T, CONTAINER_CORRUGATION_DEPTH,
                           EQPANEL_T as PLY_T)
import ibc_frame_cutlist as cl              # frame weight + wall-hanger/cleat sizes (mirrors of the 3D tote_restraint)
RHS_IN = fmt_tube(IBC_FRAME_RHS, IBC_FRAME_RHS, IBC_FRAME_T, mm=False)
import ibc_frame_load as fl                 # tote tare
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_CL, C_DIM, C_STEEL, C_WALL, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE
from tbs_constants import (IBC_CUT_RAIL, IBC_CUT_CAST_X, IBC_CUT_GAP, IBC_CUT_TUBE, IBC_CUT_TUBE_L, IBC_CAGE_RAIL_W, IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y,
                           ibc_cut_tube, HP_CAST_YD, HP_CAST_Z0, IBC_CUT_POST_Z)
from tbs_constants import (IBC_STRAP_PAIRS, IBC_ENDWALL_DRING_Z, IBC_ENDWALL_DRING_Z_CORR, ibc_endwall_ring_z, ibc_strap_pull_deg, IBC_ENDWALL_DRING_YDS, IBC_ENDWALL_DRING_OFF,
                           ibc_strap_path, LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W, LT_STAY_RING_ROD,
                           LT_STAY_RING_W, LT_STAY_RING_H, IBC_MAT_PAD_XS, IBC_FRONT_BAR_D, IBC_FRONT_BAR_X, IBC_CAGE_INSET, IBC_CAGE_TUBE_D,
                           FAN_A_H, DUCT_DEPTH, DUCT_HEIGHT)
from tbs_constants import (IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_T, IBC_ENDWALL_PLATE_H, IBC_ENDWALL_BACKING_W,
                           IBC_ENDWALL_BACKING_T, IBC_ENDWALL_BOLT_DZ, IBC_ENDWALL_BOLT_L, IBC_ENDWALL_SLEEVE_L,
                           IBC_ENDWALL_PLATED_YDS, ibc_endwall_ring_x, CONTAINER_END_CORRUGATION_DEPTH,
                           CONTAINER_END_WALL_SHEET_T as END_SHEET_T, WALL_SLEEVE_OD, M12_HEAD_AF, M12_HEAD_H,
                           M12_NUT_AF, M12_NUT_H, M12_WASHER_T)

# ── Palette ───────────────────────────────────────────────────────────────────
C_FRAME = "#606068"
C_FLOOR = "#E0DDD8"
C_GRATE = "#A0A0A8"
C_RUBBER = "#404040"
C_PORT  = "#708090"
C_PLY   = "#D4C8A0"

# ── Frame constants (from equipment-layout-report.md §5) ──────────────────────
FRAME_RHS      = 50.8   # 2×2×0.120in steel SHS (#26)
CORRIDOR_W = IBC_FAR_Y - (BLUE_IBC_Y + IBC_D)  # = 270mm plumbing corridor between columns
FRAME_WEIGHT   = int(cl.frame_weight_kg() + 0.5)   # kg — the restraint frame from its cut list (ibc_frame_cutlist), as the weight report
HANGER_T, EXT_T, CLEAT_T = cl.HANGER_T, cl.EXT_PLATE_T, cl.CLEAT_T
WH_BOLT_BELOW, WH_EDGE, WH_SEAT_END = cl.WH_BOLT_BELOW, cl.WH_EDGE, cl.WH_SEAT_END
WH_PLATE_H     = cl.geometry()["wh_plate_h"]
SHELL_T        = CONTAINER_CORRUGATION_DEPTH   # side-wall / floor / ceiling band, drawn
SIDE_GAP       = min(BLUE_IBC_Y, C_WID - (IBC_FAR_Y + IBC_D))   # tote ↔ side-wall gap (each side)
FAN_A_FLANGE_OVER = 30  # Fan A wall bracket / mouth flange overhang past the duct (electrical model fan_duct: flo)
FAN_A_BRKT_T      = 5   # Fan A wall bracket leg thickness (electrical model _FAN_FLT)

# Rubber friction pads (3 under each of a tote's −Yd / +Yd pallet runners; end-on in the Yd–Z section)
MAT_T          = IBC_MAT_T

# IBC cage post visual width
CAGE_POST_W    = 40     # visual representation of cage uprights

# Gap between near and far columns
IBC_GAP        = IBC_FAR_Y - (BLUE_IBC_Y + IBC_D)  # = 270mm (plumbing corridor)

# Ceiling clearance
CEIL_CLEAR     = fmt_num(IBC_CEILING_CLEARANCE_MM)   # stack top → ceiling (mm), on the mats

# Fill/drain port
PORT_DIA       = 50     # 2" NPT visual diameter (mm)


def _mats(ax, yd, z0, d=IBC_D, zorder=6):
    """The friction pads under a tote whose base is at z0, seen end-on under its two runners (Yd–Z section)."""
    for y0 in (yd, yd + d - IBC_MAT_STRIP_W):
        ax.add_patch(Rectangle((y0, z0 - MAT_T), IBC_MAT_STRIP_W, MAT_T, fc=C_RUBBER, ec=C_OUT, lw=0.6, zorder=zorder))


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Cross-Section Elevation (looking +X toward sealed end; near/pinhole wall at right, far wall at left)
#
# Horizontal = Yd (0=near/pinhole wall, positive toward far wall)
# Vertical   = Z  (0=floor, positive up)
# Shows both near and far IBC columns with stacking frame between.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():

    # ── Layout bounds ─────────────────────────────────────────────────────────
    YD_LO = -120
    YD_HI = C_WID + 120
    Z_LO  = -580
    Z_HI  = C_HGT + 100

    fig, ax = plt.subplots(figsize=(18, 22))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.invert_xaxis()   # match physical view orientation (see sheet header)
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container shell ───────────────────────────────────────────────────────
    WALL_T = 2.0   # visual wall thickness (mm at this scale)

    # Floor
    ax.add_patch(Rectangle(((YD_LO), (-30)),
                            (YD_HI - YD_LO), (30),
                            fc=C_FLOOR, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Ceiling
    ax.add_patch(Rectangle(((YD_LO), (C_HGT)),
                            (YD_HI - YD_LO), (30),
                            fc=C_FLOOR, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Near wall (left)
    ax.add_patch(Rectangle(((-SHELL_T), (0)),
                            (SHELL_T), (C_HGT),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Far wall (right)
    ax.add_patch(Rectangle(((C_WID), (0)),
                            (SHELL_T), (C_HGT),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))

    # Floor/ceiling/wall labels
    ax.text((C_WID / 2), (-45), "CONTAINER FLOOR",
            ha="center", va="top", fontsize=6, color=C_DIM, **FONT)
    ax.text((C_WID / 2), (C_HGT + 45), f"CONTAINER CEILING (Z={C_HGT}mm)",
            ha="center", va="bottom", fontsize=6, color=C_DIM, **FONT)
    ax.text((-50), (C_HGT * 0.45), "NEAR WALL",
            ha="center", va="center", fontsize=5.5, color=C_DIM, **FONT,
            rotation=90)
    ax.text((C_WID + 45), (C_HGT * 0.78), "FAR WALL",
            ha="center", va="center", fontsize=5.5, color=C_DIM, **FONT,
            rotation=90)

    # Interior face lines
    ax.plot([(0), (0)], [(0), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(C_WID), (C_WID)], [(0), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(0), (C_WID)], [(0), (0)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(0), (C_WID)], [(C_HGT), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)

    # ── IBCs ──────────────────────────────────────────────────────────────────
    # In this cross-section (looking along X), we see Yd vs Z.
    # Near column: Yd = BLUE_IBC_Y to BLUE_IBC_Y + IBC_D
    # Far column:  Yd = IBC_FAR_Y  to IBC_FAR_Y + IBC_D

    # v2 layout (unchanged): Brown/Waste bottom, Blue on top; DIRECT-STACK so the
    # top tier sits on a friction mat over the bottom tier's cage top (cage-on-cage, no platform deck).
    ibc_data = [
        ("IBC-3\nBROWN\n(recycled)", BLUE_IBC_Y, IBC_Z0_BOT, IBC_D, IBC_H_1000, C_BROWN_IBC),
        ("IBC-1\nBLUE\n(clean supply)", BLUE_IBC_Y, IBC_Z0_TOP,
         IBC_D, IBC_H_1000, C_BLUE_IBC),
        ("IBC-4\nWASTE", IBC_FAR_Y, IBC_Z0_BOT, IBC_D, IBC_H_1000, C_WASTE_IBC),
        ("IBC-2\nBLUE\n(clean supply)", IBC_FAR_Y, IBC_Z0_TOP,
         IBC_D, IBC_H_1000, C_BLUE_IBC),
    ]

    for label, yd, z, d, h, color in ibc_data:
        _mats(ax, yd, z)
        # IBC body (translucent tank)
        ax.add_patch(Rectangle(((yd), (z)),
                                (d), (h),
                                fc=color, ec=C_OUT, lw=1.5, alpha=0.35, zorder=5))
        # Cage uprights (4 posts at corners)
        for post_yd in [yd + 15, yd + d - 15]:
            ax.add_patch(Rectangle(((post_yd - CAGE_POST_W / 2), (z)),
                                    (CAGE_POST_W), (h),
                                    fc="none", ec=C_OUT, lw=0.6, zorder=6))
        # Cage top rail
        ax.plot([(yd), (yd + d)], [(z + h), (z + h)],
                color=C_OUT, lw=1.2, zorder=6)
        # Label
        ax.text((yd + d / 2), (z + h * 0.6), label,
                ha="center", va="center", fontsize=7, color=C_OUT,
                fontweight="bold", **FONT, zorder=10)

    # ── Restraint frame (deep 4-leg box — direct-stack, no platform) ──
    near_col_r = BLUE_IBC_Y + IBC_D          # 1046 — near corridor edge
    far_col_l  = IBC_FAR_Y                   # 1316 — far corridor edge
    junction_z = IBC_Z0_TOP                  # direct-stack junction (top of the upper mat)
    top_z = IBC_FRAME_TOP_Z                  # restraint frame top (as cp.frame)
    C_BOLT = "#3A3A42"
    corridor_uprights = [near_col_r, far_col_l - FRAME_RHS]

    # Full-height corridor uprights (the deep-box FRONT pair, seen edge-on in section), standing on the foot plates,
    # which sit on the floor-anchor sub-plate.
    base_z = cp.FRAME_BASE_Z
    for uyd in corridor_uprights:
        ax.add_patch(Rectangle(((uyd), (base_z)), (FRAME_RHS), (top_z - base_z),
                               fc=C_FRAME, ec=C_OUT, lw=1.2, zorder=7, alpha=0.85))

    # Top + bottom rings tie the near & far uprights (deep-box front ring pair, seen edge-on). The FRONT bottom rail is
    # the narrowed 3/4 × 1-1/2in bar; the back bottom rail (2in SHS) shows above it, behind.
    ring_y0 = near_col_r + FRAME_RHS
    ring_w  = (far_col_l - FRAME_RHS) - ring_y0
    for rz, rh, al in ((top_z - FRAME_RHS, FRAME_RHS, 0.8), (base_z, FRAME_RHS, 0.3), (base_z, IBC_FRONT_RAIL_H, 0.8)):
        ax.add_patch(Rectangle(((ring_y0), (rz)), (ring_w), (rh),
                               fc=C_FRAME, ec=C_OUT, lw=1.2, zorder=7, alpha=al))
    leader(ax, ((ring_y0 + far_col_l - FRAME_RHS) / 2), (top_z - FRAME_RHS / 2),
           (far_col_l + 170), (top_z - 236),
           f"TOP + BOTTOM RINGS\n{RHS_IN} SHS — tie the near +\nfar uprights (back pair too)",
           color=C_FRAME, fs=6, ha="right", va="bottom", arrow_style="-|>", font=FONT)

    # Floor-anchor sub-plate (corridor only, between the uprights' outer faces) + the floor feet on it: each foot runs
    # from its upright's tote-side face inboard (the corridor-side tab carries the FA2 bolts).
    ax.add_patch(Rectangle((near_col_r, 0), far_col_l - near_col_r, FLOOR_PLATE_T, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=8))
    for uyd in corridor_uprights:
        inner = uyd + IBC_FRAME_RHS / 2 < C_WID / 2
        f0 = uyd if inner else uyd + IBC_FRAME_RHS - IBC_FOOT_PLATE_D
        by = f0 + IBC_FOOT_PLATE_D - IBC_FOOT_BOLT_EDGE if inner else f0 + IBC_FOOT_BOLT_EDGE
        ax.add_patch(Rectangle((f0, FLOOR_PLATE_T), IBC_FOOT_PLATE_D, IBC_FOOT_PLATE_T, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=8))
        ax.plot([by, by], [base_z, 0], color=C_BOLT, lw=1.8, zorder=9)

    # Direct-stack junction line (totes bear cage-on-cage, no deck).
    for col_l, col_r in [(BLUE_IBC_Y, near_col_r), (IBC_FAR_Y, IBC_FAR_Y + IBC_D)]:
        ax.plot([(col_l), (col_r)], [(junction_z)] * 2, color=C_OUT, lw=2.2, zorder=8)

    # Front retaining bars — TWO per tote face (4 levels), 2in tall × 1in deep (1/4in proud of the uprights), in front of the totes: each butts the
    # wall hanger's inside plate and the upright's outside face.  Wall hangers: the 205-tall inside plate (the L-cleat
    # the bar sits in is welded to it) + the exterior backing plate outside the wall.  Lash rings: 4, top tier only.
    for bz in IBC_BAR_ZS:
        for y0, y1 in ((HANGER_T, near_col_r), (far_col_l, C_WID - HANGER_T)):
            ax.add_patch(Rectangle(((y0), (bz)), (y1 - y0), (IBC_FRONT_BAR_W),
                                   fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="xx", zorder=9, alpha=0.6))
    for bz in IBC_BAR_ZS:   # wall hangers — one identical 2-bolt hanger per bar
        pz0 = bz - WH_BOLT_BELOW - WH_EDGE
        for wyd, din in ((0, 1), (C_WID, -1)):
            ax.add_patch(Rectangle(((min(wyd, wyd + din * HANGER_T)), (pz0)), (HANGER_T),
                                   (WH_PLATE_H), fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=10, alpha=0.9))      # inside plate
            ax.add_patch(Rectangle(((min(wyd, wyd + din * WH_SEAT_END)), (bz - CLEAT_T)), (WH_SEAT_END),
                                   (CLEAT_T), fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=10, alpha=0.9))         # L-cleat seat
            wo = wyd - din * SHELL_T
            ax.add_patch(Rectangle(((min(wo, wo - din * EXT_T)), (pz0)), (EXT_T),
                                   (WH_PLATE_H), fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=10, alpha=0.9))      # exterior backing plate
    for ydh in IBC_LASH_RING_YDS:
        _lash_ring_front(ax, ydh, 11, pull=-1)

    # Corridor label + restraint callouts (lighter).
    corr_cx = (near_col_r + far_col_l) / 2
    ax.text((corr_cx), (junction_z / 2), f"PLUMBING\nCORRIDOR\n{IBC_GAP}mm",
            ha="center", va="center", fontsize=6.5, color=C_CL, fontweight="bold", **FONT, zorder=15)
    leader(ax, (near_col_r + FRAME_RHS / 2), (top_z * 0.72),
           (near_col_r - 90), (top_z * 0.72 + 90),
           f"DEEP-BOX FRONT UPRIGHTS\n{RHS_IN} SHS (x2, full height)\non flange feet (back pair {fmt_mm(cp.DEPTH)} behind)",
           color=C_FRAME, fs=6, ha="left", va="bottom", arrow_style="-|>", font=FONT)
    leader(ax, (near_col_r - 60), (IBC_BAR_ZS[2] + FRAME_RHS),
           (near_col_r - 90), (1580),
           f"FRONT RETAINING BARS (x8, 2/tier)\nZ{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]} — slide-stop +\nweld-on lash rings (top tier); wall ends\ndrop into the wall-hanger L-cleats",
           color=C_FRAME, fs=6, ha="left", va="bottom", arrow_style="-|>", font=FONT)

    # ── Dimension lines ───────────────────────────────────────────────────────
    # IBC height (bottom tier)
    draw_dim_v(ax, (IBC_FAR_Y + IBC_D + 80), (IBC_Z0_BOT), (IBC_Z0_BOT + IBC_H_1000),
               f"{IBC_H_1000}mm IBC HEIGHT", fs=6, right=False, font=FONT)

    # Stack total height (direct-stack, no deck)
    draw_dim_v(ax, (IBC_FAR_Y + IBC_D + 120), (0), (IBC_H_STK_1000),
               f"{fmt_num(IBC_H_STK_1000)}mm 2x STACK + 2 MATS", fs=6,
               right=True, font=FONT)

    # Ceiling clearance (tight — the critical dimension)
    draw_dim_v(ax, (IBC_FAR_Y + IBC_D + 120), (IBC_H_STK_1000), (C_HGT),
               f"{CEIL_CLEAR}mm CLEARANCE", fs=6,
               right=True, font=FONT, lbl_bg=True)

    # Container interior width
    draw_dim_h(ax, (0), (C_WID), (-90),
               f"{C_WID}mm  INTERIOR WIDTH", fs=6.5, font=FONT)

    # Near column Yd position
    draw_dim_h(ax, (0), (BLUE_IBC_Y), (IBC_H_1000 + 80),
               f"{BLUE_IBC_Y}mm", fs=5.5, font=FONT)

    # IBC depth
    draw_dim_h(ax, (BLUE_IBC_Y), (BLUE_IBC_Y + IBC_D), (IBC_H_1000 + 80),
               f"{IBC_D}mm\nIBC DEPTH", fs=5.5, font=FONT)

    # Plumbing corridor between columns
    draw_dim_h(ax, (BLUE_IBC_Y + IBC_D), (IBC_FAR_Y), (IBC_H_1000 + 80),
               f"{IBC_GAP}mm\nCORRIDOR", fs=5.5, font=FONT)

    # ── Right walkway (ghost, for context) ────────────────────────────────────
    # The right walkway is at the IBC end, perpendicular to this view
    # Show as a note/context only
    ax.text((C_WID / 2), (C_HGT + 80),
            f"CEILING CLEARANCE: {CEIL_CLEAR}mm (transport safe \u2714)",
            ha="center", va="bottom", fontsize=7, color="#206020",
            fontweight="bold", **FONT, zorder=15)

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = [
        "CROSS-SECTION NOTES:",
        "1. Section through IBC stack, looking +X toward sealed end (near/pinhole wall at right, far wall at left).",
        f"2. 4x identical 275-gal (~1000 L) caged composite IBCs. Each: {fl.TOTE_TARE}kg tare, {IBC_W}x{IBC_D}x{IBC_H_1000}mm, on {IBC_MAT_N_STRIPS // 4} rubber friction pads ({fmt_in(IBC_MAT_T)} SBR, {fmt_in(IBC_MAT_STRIP_W)} × {fmt_in(IBC_MAT_STRIP_L)}, 3 per pallet runner). Brown/Waste bottom, Blue on top (clean supply, {BLUE_SUPPLY_L} L total).",
        f"3. RESTRAINT-ONLY frame: a DEEP 4-LEG BOX (front + back upright pairs, {fmt_mm(cp.DEPTH)} apart, tied by top + bottom rings) on {fmt_in(IBC_FOOT_PLATE)} x {fmt_in(IBC_FOOT_PLATE_D)} x {fmt_in(IBC_FOOT_PLATE_T)} floor feet "
        f"({IBC_FOOT_BOLT_N}x M12 each, in the corridor-side tab — nothing under a pallet). The totes DIRECT-STACK (no deck) so no platform/wall-seat brackets are needed. ~{FRAME_WEIGHT}kg.",
        f"4. {IBC_GAP}mm plumbing corridor between columns for internal pipe routing.",
        f"5. Front retaining bars (8x, 2/tote face, Z{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]}) at the IBC front stop the totes sliding out; wall ends drop into the wall-hanger L-cleats.",
        f"6. Weld-on lashing rings on the front bars; ratchet straps over each stack tie down to them ({STRAP_ASSY_WLL_KG:,}kg assembly WLL).",
        "7. Corridor Plumbing Panel at the corridor mouth, reached from the right walkway (see Sheets 4-5).",
    ]
    draw_notes(ax, notes, (C_WID), (Z_LO + 425), spacing=(22),
               fs=7, ha="left", font=FONT, width=1800)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 1 OF 5",
                drawing_title="IBC STACKING & SECURING",
                subtitle="CROSS-SECTION — 2x2 DIRECT-STACK, RESTRAINT DEEP 4-LEG BOX",
                scale_note="Axes in mm - SECTION LOOKING +X (PINHOLE WALL AT RIGHT)",
                height=0.06)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-stacking-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-stacking-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Securing arrangement (the rigger's plan): front elevation (Yd–Z) + side elevation (X–Z) of the strap
# route, and Detail A (plan) of an end-wall D-ring in the 46mm gap.
# ═══════════════════════════════════════════════════════════════════════════════
def _lash_ring_front(ax, yd, zorder, pull=1):
    """A lash ring on the top tier's lower bar from the front: its clip, the ring pulled up by the strap (pull = 1) or hanging (-1)."""
    z, bl, bw = IBC_LASH_RING_BAR_Z + IBC_FRONT_BAR_W / 2, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W
    _ring_face(ax, lambda u, v: (yd + u, z + pull * v), zorder)
    ax.add_patch(Rectangle((yd - bl / 2, z - bw / 2), bl, bw, fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=zorder + 0.2))


def _ring_face(ax, xz, zorder=8):
    """A 3028T31 ring seen on its face: an end-wall ring from the side, a lash ring from the front. xz(u, v) maps the ring's
    local (u along the straight leg, v away from it) to the page."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch, Polygon
    from tbs_drawing import d_ring_outline
    outer, inner = d_ring_outline()
    o = [xz(u, v) for u, v in outer]
    i = [xz(u, v) for u, v in reversed(inner)]
    codes = [Path.MOVETO] + [Path.LINETO] * (len(o) - 1) + [Path.CLOSEPOLY] + [Path.MOVETO] + [Path.LINETO] * (len(i) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(o + [o[0]] + i + [i[0]], codes), fc="#9AA0A8", ec=C_OUT, lw=0.8, zorder=zorder))
    bh, bl = LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L
    ax.add_patch(Polygon([xz(-bl / 2, -bh / 2), xz(bl / 2, -bh / 2), xz(bl / 2, bh / 2), xz(-bl / 2, bh / 2)], closed=True,
                         fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=zorder + 1))


def sheet2():
    """Sheet 2 — SECURING ARRANGEMENT (lash points + strap routing, the rigger's plan).
    Fastening + weld CONSTRUCTION details live on the IBC Support Frame fabrication set (Sheet 4)."""
    fig, ax = plt.subplots(figsize=(30.5, 12))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-260, 5800); ax.set_ylim(-820, 2760); ax.set_aspect("equal"); ax.axis("off")
    C_STRAP = "#C08020"
    bh, bl, bw, rod = LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W, LT_STAY_RING_ROD
    rz, rzc = IBC_ENDWALL_DRING_Z, IBC_ENDWALL_DRING_Z_CORR      # side-gap / corridor ring clip centers
    paths = [ibc_strap_path(f, r) for f, r in IBC_STRAP_PAIRS]

    bar_zs   = IBC_BAR_ZS          # 8 front retaining bars (2/tote face)
    ring_z   = IBC_LASH_RING_BAR_Z + IBC_FRONT_BAR_W / 2   # the 4 lash rings, on the top tier's lower bar
    ring_yds = IBC_LASH_RING_YDS                # 2 per bar / column
    cols = ((BLUE_IBC_Y, BLUE_IBC_Y + IBC_D, "NEAR COLUMN\n(Blue top / Brown bottom)"),
            (IBC_FAR_Y, IBC_FAR_Y + IBC_D, "FAR COLUMN\n(Blue top / Waste bottom)"))

    ax.text(2770, 2660, "SECURING ARRANGEMENT — LASH POINTS + STRAP ROUTING",
            ha="center", fontsize=12, fontweight="bold", **FONT)
    ax.text(1181, 2560, "FRONT ELEVATION (looking +X at the stack fronts)", ha="center", fontsize=8.5, fontweight="bold", **FONT)

    # ── FRONT ELEVATION (Yd across, Z up) ─────────────────────────────────────
    for (y0, y1, lbl) in cols:
        for z0, fc in ((IBC_Z0_BOT, "#E8E4DA"), (IBC_Z0_TOP, "#EAF0F6")):
            ax.add_patch(Rectangle((y0, z0), y1 - y0, IBC_H_1000, fc=fc, ec=C_OUT, lw=1.2, alpha=0.65, zorder=2))
            _mats(ax, y0, z0, d=y1 - y0, zorder=3)
        ax.text((y0 + y1) / 2, IBC_Z0_TOP + 12, "— direct-stack junction (on the pads) —", ha="center", fontsize=5.5,
                color=C_DIM, bbox=LBL_BG, **FONT, zorder=9)
        ax.text((y0 + y1) / 2, 2440, lbl, ha="center", fontsize=7, **FONT, zorder=6)
    for bz in bar_zs:
        for (y0, y1, _) in cols:
            ax.add_patch(Rectangle((y0, bz), y1 - y0, IBC_FRONT_BAR_W, fc=C_STEEL, ec=C_OUT, lw=1.0,
                                   hatch="xx", alpha=0.75, zorder=4))
    leader(ax, cols[1][1], 950 + 25, 2470, 1250,
           f"8 front retaining bars\n(2/tote face, Z{IBC_BAR_ZS[0]}/{IBC_BAR_ZS[1]} + Z{IBC_BAR_ZS[2]}/{IBC_BAR_ZS[3]})\nconstruction → Frame Sheet 4",
           color=C_FRAME, fs=6.5, ha="left", arrow_style="-|>", font=FONT)
    for yd in ring_yds:
        _lash_ring_front(ax, yd, 8)
    for (fyd, ryd), P in zip(IBC_STRAP_PAIRS, paths):      # front run up the tote face, top run edge-on, side run down to the ring
        rzr = ibc_endwall_ring_z(ryd)
        ax.plot([fyd, fyd] + [p[1] for p in P[3:]], [P[0][2], P[2][2]] + [p[2] for p in P[3:]], color=C_STRAP, lw=2.6, zorder=7)
        if ryd in IBC_ENDWALL_PLATED_YDS:                                                                        # inside plate behind the clip
            ax.add_patch(Rectangle((ryd - IBC_ENDWALL_PLATE_W / 2, rzr - IBC_ENDWALL_PLATE_H / 2), IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_H,
                                   fc="#C8C8D0", ec=C_OUT, lw=0.8, zorder=8.5))
        ax.add_patch(Rectangle((ryd - bw / 2, rzr - bl / 2), bw, bl, fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=9))           # clip
        ax.add_patch(Rectangle((ryd - rod / 2, rzr - LT_STAY_RING_W / 2), rod, LT_STAY_RING_W, fc="#9AA0A8", ec=C_OUT, lw=0.8, zorder=10))   # ring, end-on
    leader(ax, ring_yds[2], IBC_H_STK_1000, 2470, 2450,
           f"2× 2\" ratchet strap / stack: top-tier\nfront ring → up the face → over the top\n→ down the side to an end-wall D-ring\n({STRAP_ASSY_WLL_KG:,} kg WLL each)",
           color=C_STRAP, fs=6.5, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, IBC_ENDWALL_DRING_YDS[3] + bw / 2, rz, 2470, 1800,
           f"4 END-WALL D-RINGS (3028T31), beside each back\ncorner: side gaps Z{rz}, corridor pair Z{rzc}\n(under the X-port box) — Side elevation +\nDetail A",
           color=C_STRAP, fs=6.5, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, ring_yds[0], ring_z, BLUE_IBC_Y + 60, ring_z + 200,
           f"{cl.N_LASH_RINGS} lash rings\n(top tier — the\nstrap front ends)", color=C_STRAP, fs=6.5, ha="left",
           arrow_style="-|>", font=FONT)
    for wx in (-SHELL_T, C_WID):
        ax.add_patch(Rectangle((wx, 0), SHELL_T, C_HGT, fc=C_STEEL, ec=C_OUT, lw=1, hatch="///", alpha=0.5, zorder=1))
    ax.text(-50, 1180, f"SIDE WALL\n({fmt_mm(SIDE_GAP)} gap —\nlateral\ntrap)", ha="right", fontsize=6, color=C_DIM, **FONT)

    # ── SIDE ELEVATION (X across, Z up) — from the near side wall, looking +Yd ──
    X0, SX0 = cp.FRONT_X - 113, 3350

    def sx(x):
        return SX0 + (x - X0)
    ax.text(sx(5250), 2560, "SIDE ELEVATION (from the near side wall)", ha="center", fontsize=8.5, fontweight="bold", **FONT)
    ax.plot([sx(X0), sx(C_LEN)], [0, 0], color=C_OUT, lw=1.2, zorder=3)
    ax.add_patch(Rectangle((sx(X0), C_HGT), C_LEN - X0, SHELL_T, fc=C_STEEL, ec=C_OUT, lw=1, hatch="///", alpha=0.5, zorder=1))
    ax.add_patch(Rectangle((sx(C_LEN), 0), SHELL_T, C_HGT + SHELL_T, fc=C_STEEL, ec=C_OUT, lw=1, hatch="///", alpha=0.5, zorder=1))
    ax.text(sx(C_LEN) + SHELL_T + 12, C_HGT - 90, "SEALED\nEND WALL", fontsize=6, color=C_DIM, ha="left", **FONT)
    for z0, fc in ((IBC_Z0_BOT, "#E8E4DA"), (IBC_Z0_TOP, "#EAF0F6")):
        ax.add_patch(Rectangle((sx(IBC_COL_X), z0), IBC_W, IBC_H_1000, fc=fc, ec=C_OUT, lw=1.2, alpha=0.65, zorder=2))
        for px in IBC_MAT_PAD_XS:
            ax.add_patch(Rectangle((sx(IBC_COL_X + px), z0 - MAT_T), IBC_MAT_STRIP_L, MAT_T, fc=C_RUBBER, ec=C_OUT, lw=0.6, zorder=3))
    for bz in bar_zs:
        ax.add_patch(Rectangle((sx(IBC_FRONT_BAR_X), bz), IBC_FRONT_BAR_D, IBC_FRONT_BAR_W, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=4))
    ax.add_patch(Rectangle((sx(IBC_FRONT_BAR_X - bh), ring_z - bw / 2), bh, bw, fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=8.2))          # clip, end-on
    ax.add_patch(Rectangle((sx(IBC_FRONT_BAR_X - (bh + rod) / 2), ring_z - rod / 2), rod, LT_STAY_RING_H, fc="#9AA0A8", ec=C_OUT, lw=0.8, zorder=8))   # ring, edge-on
    hid = dict(fc="none", ec=C_DIM, lw=0.8, ls=(0, (4, 3)), zorder=3)              # corridor items behind the near stack
    ax.add_patch(Rectangle((sx(cp.FRONT_X), cp.FRAME_BASE_Z), cp.BACK_X - cp.FRONT_X, cp.TOP_Z - cp.FRAME_BASE_Z, **hid))
    xbz0, xbz1 = XPORT_BOX_Z0 - XPORT_BOX_T, XPORT_BOX_Z1 + XPORT_BOX_T
    ax.add_patch(Rectangle((sx(cp.XPORT_BACK_X), xbz0), C_LEN - cp.XPORT_BACK_X, xbz1 - xbz0, **hid))
    fan_z0, fan_z1 = FAN_A_H - DUCT_HEIGHT / 2 - FAN_A_FLANGE_OVER, FAN_A_H + DUCT_HEIGHT / 2 + FAN_A_FLANGE_OVER
    ax.add_patch(Rectangle((sx(C_LEN - FAN_A_BRKT_T - DUCT_DEPTH), FAN_A_H - DUCT_HEIGHT / 2), DUCT_DEPTH, DUCT_HEIGHT, **hid))
    ax.add_patch(Rectangle((sx(C_LEN - FAN_A_BRKT_T), fan_z0), FAN_A_BRKT_T, fan_z1 - fan_z0, fc=C_DIM, ec=C_DIM, lw=0.8, zorder=3))
    for P, ls, lw in ((paths[0], "-", 2.6), (paths[1], (0, (6, 3)), 2.0)):
        ax.plot([sx(p[0]) for p in P], [p[2] for p in P], color=C_STRAP, lw=lw, ls=ls, zorder=7)
    xm0 = ibc_endwall_ring_x(paths[0][-1][1])
    x_leg = xm0 - bh / 2
    ph = IBC_ENDWALL_PLATE_H
    _ring_face(ax, lambda u, v: (sx(x_leg - v), rzc + u), zorder=4)                                        # corridor ring (hidden)
    ax.add_patch(Rectangle((sx(xm0), rzc - ph / 2), C_LEN - xm0, ph, **hid))
    ax.add_patch(Rectangle((sx(C_LEN) + SHELL_T, rzc - ph / 2), IBC_ENDWALL_BACKING_T, ph, **hid))
    _ring_face(ax, lambda u, v: (sx(x_leg - v), rz + u))
    ax.add_patch(Rectangle((sx(xm0), rz - ph / 2), C_LEN - xm0, ph, fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=8))          # inside plate
    ax.add_patch(Rectangle((sx(C_LEN) + SHELL_T, rz - ph / 2), IBC_ENDWALL_BACKING_T, ph, fc="#B0B0B8", ec=C_OUT, lw=0.9, zorder=8))   # backing plate
    pull, pull_c = ibc_strap_pull_deg(paths[0]), ibc_strap_pull_deg(paths[1])
    Wc, Fc = paths[1][-3], paths[1][-2]                                            # corridor strap: frame-corner wrap → jog point
    LXS = sx(C_LEN) + SHELL_T + 230                                               # side-view label column, right of the end wall
    leader(ax, sx(paths[0][-2][0] - 60), paths[0][-2][2] + 60, LXS, 2250,
           f"OUTER STRAP — down the tote side in the\n{fmt_mm(SIDE_GAP)} wall gap (pulls {pull:.0f}° above\nthe ring's axis)",
           color=C_STRAP, fs=6.3, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, sx((Wc[0] + Fc[0]) / 2), (Wc[2] + Fc[2]) / 2, LXS, 2100,
           f"CORRIDOR-SIDE STRAP (hidden) — wraps the deep-box\nframe's top-back corner, then down the tote face\nbelow Fan A to the low ring ({pull_c:.0f}°)",
           color=C_STRAP, fs=6.3, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, sx(x_leg - LT_STAY_RING_H / 2), rz - LT_STAY_RING_W / 2, LXS, 1700,
           f"END-WALL D-RING 3028T31 (clip vertical) on its\nthrough-bolted inside plate (Detail A): side gaps\nZ{rz}; corridor pair Z{rzc} (hidden), under the\nX-port box (Z{xbz0:.0f}) and its outside flange",
           color=C_OUT, fs=6.3, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, sx(cp.XPORT_BACK_X), xbz0 + 60, LXS, 1300, "X-port recess box (corridor, hidden)",
           color=C_DIM, fs=6, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, sx(cp.BACK_X), cp.TOP_Z - 300, LXS, 1450, "deep-box frame (corridor, hidden)",
           color=C_DIM, fs=6, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, sx(IBC_FRONT_BAR_X - 6) - 16, ring_z, sx(X0) + 20, 900,
           "top-tier front\nlash ring", color=C_STRAP, fs=6, ha="center", arrow_style="-|>", font=FONT)
    draw_dim_v(ax, sx(C_LEN) + SHELL_T + 70, 0, rz, f"{rz}mm", fs=6.5, font=FONT, right=True)
    draw_dim_v(ax, sx(C_LEN) + SHELL_T + 130, 0, rzc, f"{rzc}mm", fs=6.5, font=FONT, right=True)
    leader(ax, sx(IBC_COL_X + 900), IBC_H_STK_1000 + IBC_CEILING_CLEARANCE_MM / 2, LXS, 2480,
           f"{CEIL_CLEAR}mm headroom over the\nstrap's top run", color=C_DIM, fs=6, ha="left", arrow_style="-|>", font=FONT)

    # ── DETAIL A — the end-wall D-ring mount in the side gap (plan section at the upper bolt, ×3) ──────────────────
    K, DX0, DY0, XA = 3, 3500, -640, C_LEN - 300
    pt, pw, et, ew = IBC_ENDWALL_PLATE_T, IBC_ENDWALL_PLATE_W, IBC_ENDWALL_BACKING_T, IBC_ENDWALL_BACKING_W
    cd = CONTAINER_END_CORRUGATION_DEPTH

    def dp(x, yd):
        return (DX0 + (x - XA) * K, DY0 + yd * K)

    def drect(x0, y0, w, h, **kw):
        ax.add_patch(Rectangle(dp(x0, y0), w * K, h * K, **kw))
    ax.text(DX0 + 450, -170, "DETAIL A — END-WALL D-RING MOUNT, TYPICAL ×4 (side gap shown; plan at the upper bolt, ×3)", ha="center",
            fontsize=8.5, fontweight="bold", **FONT)
    drect(XA, -SHELL_T / 3, C_LEN - XA, SHELL_T / 3, fc=C_STEEL, ec=C_OUT, lw=0.9, hatch="///", alpha=0.5, zorder=2)
    drect(C_LEN, -SHELL_T / 3, END_SHEET_T, 140 + SHELL_T / 3, fc=C_STEEL, ec=C_OUT, lw=0.9, zorder=2)               # end-wall sheet (valley)
    drect(C_LEN + END_SHEET_T, -SHELL_T / 3, cd - END_SHEET_T, 140 + SHELL_T / 3, fc="#F2F2F2", ec=C_DIM, lw=0.6, ls="--", zorder=1)   # corrugation hollow
    drect(XA, BLUE_IBC_Y, C_LEN - XA, 140 - BLUE_IBC_Y, fc="#EAF0F6", ec=C_OUT, lw=1.0, alpha=0.65, zorder=2)
    ax.add_patch(Circle(dp(C_LEN - IBC_CAGE_INSET, BLUE_IBC_Y + IBC_CAGE_INSET), IBC_CAGE_TUBE_D / 2 * K, fc="#C8C8C8", ec=C_OUT, lw=0.9, zorder=3))
    ryd = IBC_ENDWALL_DRING_YDS[0]
    xm = ibc_endwall_ring_x(ryd)
    drect(xm, ryd - pw / 2, pt, pw, fc="#B0B0B8", ec=C_OUT, lw=1.1, zorder=5)                                       # inside plate
    drect(C_LEN + cd, 0, et, ew, fc="#B0B0B8", ec=C_OUT, lw=1.1, zorder=5)                                         # exterior backing plate
    drect(C_LEN + END_SHEET_T, ryd - WALL_SLEEVE_OD / 2, cd - END_SHEET_T, WALL_SLEEVE_OD, fc="#909098", ec=C_OUT, lw=0.8, zorder=6)   # crush sleeve
    drect(xm - M12_WASHER_T - M12_NUT_H, ryd - M12_NUT_AF / 2, M12_WASHER_T + M12_NUT_H, M12_NUT_AF, fc="#606068", ec=C_OUT, lw=0.8, zorder=7)   # nut + washer
    drect(xm - M12_WASHER_T - M12_NUT_H, ryd - 6, IBC_ENDWALL_BOLT_L - M12_HEAD_H, 12, fc="#707078", ec=C_OUT, lw=0.6, zorder=6.5)   # shank
    drect(C_LEN + cd + et, ryd - M12_HEAD_AF / 2, M12_HEAD_H, M12_HEAD_AF, fc="#606068", ec=C_OUT, lw=0.8, zorder=7)   # head outside
    drect(xm - bh, ryd - bw / 2, bh, bw, fc="#B0B0B8", ec=C_OUT, lw=1.0, zorder=6)
    x_leg = xm - bh / 2
    drect(x_leg - (LT_STAY_RING_H - rod / 2), ryd - rod / 2, LT_STAY_RING_H, rod, fc="#9AA0A8", ec=C_OUT, lw=0.9, zorder=5)
    P = paths[0]
    ax.plot([dp(XA, P[-2][1])[0], dp(P[-2][0], P[-2][1])[0], dp(P[-1][0], P[-1][1])[0]],
            [dp(XA, P[-2][1])[1], dp(P[-2][0], P[-2][1])[1], dp(P[-1][0], P[-1][1])[1]], color=C_STRAP, lw=2.5, zorder=7)
    lx = dp(C_LEN + cd + et + 75, 0)[0]
    leader(ax, *dp(xm + pt / 2, ryd + pw / 2), lx, dp(0, 128)[1],
           f"INSIDE PLATE {fmt_in(pw)} × {fmt_in(pt)} × {fmt_mm(IBC_ENDWALL_PLATE_H)} A36;\n3028T31 clip ({fmt_in(LT_STAY_RING_BASE_L)} side VERTICAL) welded W4", color=C_OUT, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0, 0.5))
    leader(ax, *dp(C_LEN + cd / 2, ryd + WALL_SLEEVE_OD / 2), lx, dp(0, 86)[1],
           f"CRUSH SLEEVE {fmt_in(WALL_SLEEVE_OD)} OD DOM × ≈{fmt_mm(IBC_ENDWALL_SLEEVE_L)},\ncut to the measured end-wall hollow", color=C_OUT, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0, 0.5))
    leader(ax, *dp(C_LEN + cd + et, ew - 10), lx, dp(0, 44)[1],
           f"BACKING PLATE {fmt_in(et)} × {fmt_in(ew)} BAR × {fmt_mm(IBC_ENDWALL_PLATE_H)} (exterior, WH stock);\nsealant on the skin + round each head", color=C_OUT, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0, 0.5))
    leader(ax, *dp(C_LEN + cd + et + M12_HEAD_H, ryd), lx, dp(0, 2)[1],
           f"2× M12×{IBC_ENDWALL_BOLT_L} Gr 8.8, {fmt_mm(2 * IBC_ENDWALL_BOLT_DZ)} apart above + below the clip:\nhead outside, flat washer + split lock + nut inside", color=C_OUT, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0, 0.5))
    leader(ax, *dp(P[-1][0] - 20, ryd - rod / 2), *dp(XA + 200, -70), "ring pulled out −X, swings in plan", color=C_OUT, fs=6, ha="center", arrow_style="-|>", font=FONT)
    leader(ax, *dp(XA + 30, P[-2][1] + 2), *dp(XA - 15, 100), "strap on the tote side\n→ hook on the ring", color=C_STRAP, fs=6, ha="right", arrow_style="-|>", font=FONT)
    ax.text(*dp(XA + 10, -20), "SIDE WALL", fontsize=6, color=C_DIM, ha="left", va="center", **FONT)
    ax.text(*dp(XA + 150, 100), "TOTE (cage)", fontsize=6, color=C_DIM, ha="center", va="center", **FONT)
    draw_dim_v(ax, dp(XA, 0)[0] - 30, dp(XA, 0)[1], dp(XA, BLUE_IBC_Y)[1], fmt_mm(SIDE_GAP), fs=6, font=FONT, right=False)
    draw_dim_v(ax, dp(XA, 0)[0] - 120, dp(XA, 0)[1], dp(XA, ryd)[1], fmt_mm(ryd), fs=6, font=FONT, right=False)
    draw_dim_h(ax, dp(C_LEN, 0)[0], dp(C_LEN + cd, 0)[0], dp(0, -SHELL_T / 3)[1] - 25, fmt_mm(cd), fs=6, font=FONT, above=False)

    draw_notes(ax, [
        "SECURING NOTES:",
        "1. Fastening + weld CONSTRUCTION details (cleat, wall hanger, lash-ring weld, brackets) → see IBC SUPPORT FRAME fabrication set, Sheets 4 + 7.",
        f"2. The {cl.N_LASH_RINGS} weld-on lash rings sit on the top tier's lower retaining bar (2 per bar, Yd {', '.join(fmt_num(y) for y in ring_yds)}) — one per strap; the bottom tier carries no ring.",
        f"3. Each strap: ratchet on its front ring, up the tote face, over the top tote to a side edge, down that side to a 3028T31 D-ring on the END WALL beside the back corner (side gaps Z{rz}, corridor pair Z{rzc}; clip CL {fmt_mm(IBC_ENDWALL_DRING_OFF)} off the tote side) — the corridor straps wrap the deep-box frame's top-back corner; 2 per stack, one each side. Hook the wall end before the top tote goes in; tension only at the front ratchet, snug, with an edge protector on the cage's front top rail; re-check after 50 km.",
        f"4. All 4 end-wall D-rings: clip welded (W4) to an inside plate through-bolted across the end wall to an exterior backing plate (2× M12×{IBC_ENDWALL_BOLT_L}, crush sleeves, sealant — Detail A); fit them before the totes go in. The corridor pair sits at Z{rzc}, its backing plates clear under the X-port box flange outside the wall.",
        f"5. The totes are otherwise trapped by the side walls ({fmt_mm(SIDE_GAP)} gap each side) + the sealed end wall; friction pads under each tote.",
    ], -240, -150, spacing=66, fs=7, font=FONT, width=2800, wrap=120)

    title_block(ax, "SHEET 2 OF 5",
                drawing_title="IBC STACKING & SECURING",
                subtitle="SECURING ARRANGEMENT — LASH POINTS + STRAP ROUTING",
                scale_note="Front + side elevation 1:1 mm · Detail A ×3")
    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-stacking-sheet2.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-stacking-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — External Bulkhead Ports Elevation
#
# View from outside the container, looking at the sealed end wall.
# Shows 3 ports stacked vertically on the container centerline:
#   Fill Blue IBC-1 (EXT_FILL_1_H), Drain Waste IBC-4 (EXT_DRAIN_4_H), Drain Brown IBC-3 (EXT_DRAIN_3_H)
# Reinforcing plate behind ports, camlock fittings, height dimensions.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet3():

    # View bounds — looking -X at the sealed-end exterior face from outside.
    # Components are drawn coordinate-mirrored (yd_ext = C_WID - yd); combined
    # with ax.invert_xaxis() this renders the physically-correct exterior view:
    # near/pinhole wall at LEFT, far wall at RIGHT.  Vertical = Z
    YD_LO = -300
    YD_HI = C_WID + 300
    Z_LO  = -500
    Z_HI  = C_HGT + 200

    fig, ax = plt.subplots(figsize=(18, 22))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.invert_xaxis()   # match physical view orientation (see sheet header)
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container end wall ───────────────────────────────────────────────────
    from tbs_constants import WALL_T  # visual wall thickness
    # End wall face
    ax.add_patch(Rectangle(((0), (0)),
                            (C_WID), (C_HGT),
                            fc="#E8E8E8", ec=C_OUT, lw=2.5, zorder=2))

    # Corrugation lines (vertical ribs on container wall)
    rib_spacing = 190  # typical 20ft container rib spacing
    for rib_yd in range(rib_spacing, C_WID, rib_spacing):
        ax.plot([(rib_yd), (rib_yd)], [(0), (C_HGT)],
                color=C_WALL, lw=0.5, alpha=0.4, zorder=3)

    # Ground line
    ax.plot([(YD_LO), (YD_HI)], [(0), (0)],
            color=C_OUT, lw=1.5, zorder=4)
    ax.text((C_WID / 2), (-20), "GROUND / CONTAINER FLOOR",
            ha="center", va="top", fontsize=6, color=C_DIM, **FONT)

    # Wall labels
    ax.text((0), (C_HGT + 30), "FAR WALL",
            ha="right", va="bottom", fontsize=6, color=C_DIM,
            fontweight="bold", **FONT, rotation=0)
    ax.text((C_WID), (C_HGT + 30), "NEAR WALL (PINHOLE)",
            ha="left", va="bottom", fontsize=6, color=C_DIM,
            fontweight="bold", **FONT, rotation=0)
    ax.text((C_WID / 2), (C_HGT + 50),
            "SEALED END WALL — EXTERIOR VIEW",
            ha="center", va="bottom", fontsize=9, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── End-wall D-ring exterior backing plates (bolt heads outside; inside plates + rings: Sheet 2 Detail A) ──
    ew, ph = IBC_ENDWALL_BACKING_W, IBC_ENDWALL_PLATE_H
    for ryd in IBC_ENDWALL_PLATED_YDS:
        rzr = ibc_endwall_ring_z(ryd)
        ey0 = min(max(ryd - ew / 2, 0), C_WID - ew)
        ax.add_patch(Rectangle((C_WID - ey0 - ew, rzr - ph / 2), ew, ph, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=6))
        for dz in (-IBC_ENDWALL_BOLT_DZ, IBC_ENDWALL_BOLT_DZ):
            ax.add_patch(Circle((C_WID - ryd, rzr + dz), M12_HEAD_AF / 2, fc="#606068", ec=C_OUT, lw=0.6, zorder=7))
    cyd = IBC_ENDWALL_DRING_YDS[2]
    leader(ax, C_WID - cyd, IBC_ENDWALL_DRING_Z_CORR - ph / 2, C_WID - cyd + 260, IBC_ENDWALL_DRING_Z_CORR - 260,
           f"4 D-RING BACKING PLATES {fmt_in(IBC_ENDWALL_BACKING_T)} × {fmt_in(ew)} BAR × {fmt_mm(ph)},\n2× M12×{IBC_ENDWALL_BOLT_L} heads each (Sheet 2 Detail A)",
           color=C_OUT, fs=6, ha="left", arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Centerline ───────────────────────────────────────────────────────────
    cl_yd = C_WID / 2  # = 1181mm
    ax.plot([(cl_yd), (cl_yd)], [(-80), (C_HGT + 80)],
            color=C_CL, lw=1.0, ls="--", zorder=4)
    ax.text((cl_yd), (C_HGT + 90), f"CENTERLINE\nYd={fmt_mm(cl_yd)}",
            ha="center", va="bottom", fontsize=6, color=C_CL,
            fontweight="bold", **FONT, zorder=15)

    # ── Ghost IBC outlines and stacking frame (behind wall) ────────────────
    # yd_ext = C_WID - yd_internal; with invert_xaxis (above) this lands the
    # near/pinhole wall at LEFT, far wall at RIGHT (correct exterior orientation)
    top_tier_z = IBC_Z0_TOP                        # top-tier base, on its mat

    # Near column (internal Yd 30–1046) → external Yd 1316–2332
    near_ext_l = C_WID - (BLUE_IBC_Y + IBC_D)     # 1316
    # Far column (internal Yd 1316–2332) → external Yd 30–1046
    far_ext_l  = C_WID - (IBC_FAR_Y + IBC_D)      # 30

    ghost_ibcs = [
        ("IBC-3\nBROWN",  near_ext_l, IBC_Z0_BOT, C_BROWN_IBC),
        ("IBC-1\nBLUE",   near_ext_l, top_tier_z, C_BLUE_IBC),
        ("IBC-4\nWASTE",  far_ext_l,  IBC_Z0_BOT, C_WASTE_IBC),
        ("IBC-2\nBLUE",   far_ext_l,  top_tier_z, C_BLUE_IBC),
    ]
    for label, yd_l, z_base, color in ghost_ibcs:
        # Light fill
        ax.add_patch(Rectangle(((yd_l), (z_base)),
                                (IBC_D), (IBC_H_1000),
                                fc=color, ec="none", lw=0,
                                alpha=0.12, zorder=2.5))
        # Dashed cage outline
        ax.add_patch(Rectangle(((yd_l), (z_base)),
                                (IBC_D), (IBC_H_1000),
                                fc="none", ec=color, lw=1.8, ls=(0, (6, 3)),
                                alpha=0.5, zorder=2.6))
        # Cage uprights (ghost)
        for post_yd in [yd_l + 15, yd_l + IBC_D - 15]:
            ax.add_patch(Rectangle(((post_yd - CAGE_POST_W / 2), (z_base)),
                                    (CAGE_POST_W), (IBC_H_1000),
                                    fc="none", ec=color, lw=0.5, ls=(0, (4, 3)),
                                    alpha=0.3, zorder=2.6))
        ax.text((yd_l + IBC_D / 2), (z_base + IBC_H_1000 / 2), label,
                ha="center", va="center", fontsize=6, color=color,
                alpha=0.55, fontweight="bold", **FONT, zorder=2.7)

    # Stacking frame (ghost) — deep-box BACK uprights + top/bottom rings (no platform beam;
    # the totes direct-stack). Yd mirrored for the exterior (sealed-end) view.
    fr_top_z = IBC_FRAME_TOP_Z               # matches cp.frame
    ghost_uyds = [C_WID - (BLUE_IBC_Y + IBC_D + FRAME_RHS),   # 1266 (mirrored)
                  C_WID - IBC_FAR_Y]                          # 1046 (mirrored)
    for uyd in ghost_uyds:
        ax.add_patch(Rectangle(((uyd), (0)),
                                (FRAME_RHS), (fr_top_z),
                                fc=C_FRAME, ec=C_FRAME, lw=1.2, ls=(0, (6, 3)),
                                alpha=0.18, zorder=2.5))
    ring_gl, ring_gr = min(ghost_uyds), max(ghost_uyds)      # 1046, 1266
    for rz in (0, fr_top_z - FRAME_RHS):
        ax.add_patch(Rectangle(((ring_gl + FRAME_RHS), (rz)),
                                (ring_gr - (ring_gl + FRAME_RHS)), (FRAME_RHS),
                                fc=C_FRAME, ec=C_FRAME, lw=1.5, ls=(0, (6, 3)),
                                alpha=0.2, zorder=2.5))

    # Ghost label
    ax.text((C_WID / 2), (IBC_H_STK_1000 + FRAME_RHS + 30),
            "GHOST OUTLINE — IBCs & STACKING FRAME (BEHIND WALL)",
            ha="center", va="bottom", fontsize=5.5, color=C_FRAME,
            fontstyle="italic", **FONT, zorder=2.8)

    # ── X-port recess box (welded into the end wall; exterior view, mirrored Yd) ──
    t, fl = XPORT_BOX_T, XPORT_BOX_FLANGE
    bx0, bx1 = C_WID - cp.XPORT_BOX_Y1, C_WID - cp.XPORT_BOX_Y0      # inner opening (exterior Yd)
    bz0, bz1 = XPORT_BOX_Z0, XPORT_BOX_Z1
    ax.add_patch(Rectangle((bx0 - t - fl, bz0 - t - fl), bx1 - bx0 + 2 * (t + fl), bz1 - bz0 + 2 * (t + fl),
                           fc=C_STEEL, ec=C_OUT, lw=1.2, alpha=0.45, zorder=5))
    ax.add_patch(Rectangle((bx0, bz0), bx1 - bx0, bz1 - bz0, fc="#F4F4F4", ec=C_OUT, lw=1.5, zorder=6))
    port_y = C_WID - cp.COL_R                                         # the X-port lane (Yd1241), exterior Yd
    leader(ax, bx1 + t + fl, (bz0 + bz1) / 2, bx1 + 420, (bz0 + bz1) / 2 - 260,
           f"X-PORT RECESS BOX\n11 ga ({t / 25.4:.4f}in) MILD STEEL, WELDED IN\n{fmt_num(bx1 - bx0)} x {fmt_mm(bz1 - bz0)} OPENING\n"
           f"{fmt_mm(fl)} WELD FLANGE · NO COVER",
           color=C_OUT, fs=6, ha="right", va="top", arrow_style="-|>", font=FONT)

    # ── Ports: bulkhead flange Ø100 + dust cap Ø99, cam levers VERTICAL (dashed = swing when opened) ──
    ports = [
        ("FILL — BLUE IBC-1 + IBC-2\n(CLEAN SUPPLY, TOP TIER)", EXT_FILL_1_H, C_BLUE_IBC, "X1"),
        ("DRAIN — WASTE IBC-4\n(WASTE, BOTTOM FAR)", EXT_DRAIN_4_H, C_WASTE_IBC, "X4"),
        ("DRAIN — BROWN IBC-3\n(RECYCLED, BOTTOM NEAR)", EXT_DRAIN_3_H, C_BROWN_IBC, "X3"),
    ]
    for label, port_z, color, tag in ports:
        ax.add_patch(Circle((port_y, port_z), XPORT_CAP_D / 2, fc=color, ec=C_OUT, lw=1.5, alpha=0.5, zorder=9))
        ax.plot([port_y, port_y], [port_z - XPORT_CAP_LEVER_SPAN / 2, port_z + XPORT_CAP_LEVER_SPAN / 2],
                color=C_OUT, lw=0.8, ls="--", zorder=8)
        ax.text(port_y, port_z, tag, ha="center", va="center", fontsize=7, color=C_OUT,
                fontweight="bold", **FONT, zorder=12)
        leader(ax, port_y - XPORT_CAP_D / 2 - 5, port_z, bx0 - 380, port_z,
               f"{label}\n2\" CAMLOCK · Z={port_z}mm", color=color, fs=6,
               ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── Dimensions ───────────────────────────────────────────────────────────
    dim_yd = bx0 - t - fl - 60
    for port_z in (EXT_DRAIN_3_H, EXT_DRAIN_4_H, EXT_FILL_1_H):
        draw_dim_v(ax, dim_yd, 0, port_z, f"{port_z}mm", fs=5.5, font=FONT)
        dim_yd -= 60
    draw_dim_v(ax, bx1 + t + fl + 60, bz0, bz1, fmt_mm(bz1 - bz0), fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, bx1 + t + fl + 130, 0, bz0, fmt_mm(bz0), fs=5.5, right=True, font=FONT)
    draw_dim_h(ax, bx0, bx1, bz0 - t - fl - 40, fmt_mm(bx1 - bx0), fs=5.5, font=FONT)
    draw_dim_h(ax, port_y, cl_yd, bz1 + t + fl + 40, f"{fmt_mm(abs(cl_yd - port_y))} OFF CL", fs=5.5, font=FONT, lbl_bg=True)
    draw_dim_v(ax, C_WID + 80, 0, C_HGT, f"{C_HGT}mm\nCONTAINER HEIGHT", fs=6, right=True, font=FONT)
    draw_dim_h(ax, 0, C_WID, -100, f"{C_WID}mm  CONTAINER WIDTH", fs=6.5, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "EXTERNAL BULKHEAD PORT NOTES:",
        f"1. 3x 2\" PP bulkheads (Banjo TF200) clamp through the recess box's back plate, ~{fmt_mm(round(C_LEN - cp.XPORT_BACK_X + t))} inside the wall's interior face.",
        f"2. Recess box: 11 ga ({XPORT_BOX_T / 25.4:.4f}in) mild steel, welded into a cut opening in the end wall, flange lapping the skin; paint to match. No cover.",
        "3. 2\" PP camlock male adapters + tethered dust caps sit INSIDE the box — nothing projects past the wall skin (ISO envelope).",
        f"4. Ports on the X-port lane at a {XPORT_PITCH}mm pitch: set each cap's cam levers VERTICAL so they open clear of the next cap.",
        "5. X1 fill tees to BOTH Blue totes through their TOP CAPS (BV-16 / BV-17). "
        "X3/X4 drains are PUMP-driven by design (P-05->X3, P-03->X4) — see Water System Report §7.",
        "6. Interior connections routed through the plumbing corridor (see Sheet 4).",
    ]
    draw_notes(ax, notes, (YD_HI - 25), (Z_LO + 350), spacing=(18),
               fs=7, font=FONT, width=1800)

    # ── Title block ──────────────────────────────────────────────────────────
    title_block(ax, "SHEET 3 OF 5",
                drawing_title="IBC STACKING & SECURING",
                subtitle="EXTERNAL BULKHEAD PORTS — END WALL ELEVATION",
                scale_note="Axes in mm - VIEW FROM OUTSIDE",
                height=0.06)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-stacking-sheet3.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-stacking-sheet3.png saved")


# ── Shared pipe drawing helpers ───────────────────────────────────────────────

def draw_pipe_path(ax, y_pts, z_pts, od_mm, wall_mm,
                   fc="#B0B0B8", ec="#333333", bore_fc="white",
                   elbow_r=None, zorder=5):
    """Thin wrapper → tbs_drawing.draw_pipe_path (canonical body)."""
    _tbs_pipe_path(ax, y_pts, z_pts, od_mm, wall_mm, fc, ec=ec,
                   bore_fc=bore_fc, elbow_r=elbow_r, zorder=zorder)


def draw_pipe_end(ax, cy, cz, r_data, wall_data, fc="#B0B0B8", ec="#333333",
                  bore_fc="white", zorder=5):
    """Thin wrapper → tbs_drawing.draw_pipe_end."""
    _tbs_pipe_end(ax, cy, cz, r_data, wall_data, fc=fc, ec=ec,
                  bore_fc=bore_fc, zorder=zorder)


# ── Tote plumbing, projected from the live water model (sheets 4–5) ───────────
# Every tote connection is through its top cap (Cary 26WA34, two 2in NPT ports, each a 2in × 1/2in bushing):
# a dip-tube draw + one inflow per tote, each with a 1/2in braided-hose flex jumper, out to the corridor valves.
_TOTE_RUN = re.compile(r"IBC-[1-4] |top cap|X3 end|X4 end|draw tee")
_TOTE_VALVES = ("BV-12", "BV-13", "BV-14", "BV-15", "BV-16", "BV-17", "CV-1")
_EC = {C_PIPE_FRESH: "#1A4A90", C_PIPE_RECYCLE: "#3E2A1A", C_PIPE_WASTE: "#111111"}
# (tote, column Yd, tier base Z, inflow, draw) — what each cap's two ports carry
_TOTE_CAPS = [
    ("IBC-1", BLUE_IBC_Y, IBC_Z0_TOP, "X1 FILL in (BV-16)", "DRAW → BV-12 → P-01"),
    ("IBC-2", IBC_FAR_Y, IBC_Z0_TOP, "X1 FILL in (BV-17)", "DRAW → BV-13 → P-01"),
    ("IBC-3", BLUE_IBC_Y, IBC_Z0_BOT, "DV-01 RECYCLE in", "DRAW → BV-14 → P-02 / P-05"),
    ("IBC-4", IBC_FAR_Y, IBC_Z0_BOT, "WASTE MERGE in (CV-2 / CV-3)", "DRAW → BV-15 → P-03"),
]


def _tote_plumbing():
    """The tote-connection runs (name, waypoints, color), their flex jumpers and the tote valves, from water.skp."""
    W = water_3d()
    runs = [(n, w, W["colors"].get(n) or C_PIPE_FRESH) for n, w in W["runs"].items() if _TOTE_RUN.search(n)]
    flex = [(n, w) for n, w in W["flex"] if "cap" in n]
    valves = {k: W["checks"][k] for k in _TOTE_VALVES if k in W["checks"]}
    return runs, flex, valves


def _draw_tote_plumbing(ax, proj, depth, zorder=8):
    """Project the tote runs onto the sheet: proj(p) -> 2D point, depth(p) -> distance from the viewer
    (far runs drawn first). A run segment pointing at the viewer draws end-on."""
    runs, flex, valves = _tote_plumbing()
    od, wall = PUMP_PIPE_OD, PUMP_PIPE_WALL
    for n, w, col in sorted(runs, key=lambda r: -sum(depth(p) for p in r[1]) / len(r[1])):
        pts, ends = [], []
        for p in w:
            q = proj(p)
            if pts and abs(q[0] - pts[-1][0]) < 0.5 and abs(q[1] - pts[-1][1]) < 0.5:
                ends.append(q)
                continue
            pts.append(q)
        if len(pts) > 1:
            draw_pipe_path(ax, [q[0] for q in pts], [q[1] for q in pts], od, wall,
                           fc=col, ec=_EC.get(col, C_OUT), zorder=zorder)
        for q in ends:
            draw_pipe_end(ax, q[0], q[1], od / 2, wall, fc=col, ec=_EC.get(col, C_OUT), zorder=zorder + 1)
    for n, w in flex:
        a, b = proj(w[0]), proj(w[-1])
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1:
            ax.add_patch(Circle(a, od / 2 + 6, fc="none", ec="#E0A800", lw=2.2, zorder=zorder + 2))
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#E0A800", lw=4.5, alpha=0.9, solid_capstyle="butt", zorder=zorder + 2)
    sgn = -1 if ax.xaxis_inverted() else 1
    pts = {tag: proj(c) for tag, c in valves.items()}
    for tag, c in valves.items():
        x, y = pts[tag]
        if tag == "CV-1":
            valve_check(ax, x, y, 13, C_PIPE_FRESH, zorder=zorder + 4)
        else:
            valve_ball(ax, x, y, 13, C_OUT, zorder=zorder + 4)
        # a valve close on its screen-right would sit under a beside-tag: that tag goes below the symbol,
        # alternating above along a crowded run so neighbouring tags don't stack side by side
        crowded = any(0 < sgn * (qx - x) < 120 and abs(qy - y) < 30 for t, (qx, qy) in pts.items() if t != tag)
        if crowded:
            rank = sum(1 for t, (qx, qy) in pts.items() if t != tag and 0 < sgn * (x - qx) < 120 and abs(qy - y) < 30)
            up = rank % 2 == 1
            ax.text(x, y + (20 if up else -20), tag, ha="center", va="bottom" if up else "top", fontsize=5,
                    color="#000000", fontweight="bold", bbox=LBL_BG, **FONT, zorder=zorder + 5)
        else:
            ax.text(x + sgn * 20, y, tag, ha="left", va="center", fontsize=5, color="#000000",
                    fontweight="bold", bbox=LBL_BG, **FONT, zorder=zorder + 5)
    return runs


def _cap_center(yd, z0):
    """Center of a tote's top cap (midway between its two ports) and its top Z."""
    (ax_, ay, at), (bx, by, _) = ib.cap_ports(yd, z0)
    return (ax_ + bx) / 2, (ay + by) / 2, at


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Internal Plumbing Plan View + IBC Layout
#
# Looking down at the IBC zone from above, showing:
#   - Two IBC columns (near/far) with central plumbing corridor
#   - Portal frame structure, D-ring lashing points
#   - Pipe runs from end-wall bulkhead unions through corridor to each IBC
#   - Ball valves at each IBC connection
#   - Equipment panel with pumps and filters
#   - Pipe sizing and material annotations
# ═══════════════════════════════════════════════════════════════════════════════
C_CAST = "#C9A66B"


def _cut_corner(ax, far, P, lw=0.8, zorder=12):
    """An upper tote's cut cage corner in plan, under the container's corner casting; P maps (X, Yd) to the sheet."""
    y0, side = (IBC_FAR_Y, 1) if far else (BLUE_IBC_Y, -1)
    wall, edge = (C_WID, y0 + IBC_D) if far else (0, y0)
    r, c, xe = IBC_CAGE_RAIL_W / 2, IBC_CAGE_INSET, IBC_COL_X + IBC_W
    box = lambda x_, y_, u, v, z, **k: ax.add_patch(Polygon([P(x_, y_), P(u, y_), P(u, v), P(x_, v)], closed=True, zorder=z, **k))
    x_lo, y_in = xe - IBC_W / 4, edge - side * IBC_D / 4
    box(x_lo, edge - side * (c - r), xe - IBC_CUT_RAIL, edge - side * (c + r), zorder, fc=C_STEEL, ec=C_OUT, lw=lw)
    box(xe - c - r, y_in, xe - c + r, edge - side * IBC_CUT_RAIL, zorder, fc=C_STEEL, ec=C_OUT, lw=lw)
    ax.add_patch(Polygon([P(*p) for p in ibc_cut_tube(far, IBC_COL_X, y0)], closed=True, fc="#5B8C5A", ec=C_OUT, lw=lw, zorder=zorder - 0.5))
    box(IBC_CUT_CAST_X, wall, C_LEN, wall - side * HP_CAST_YD, zorder + 1, fc=C_CAST, ec=C_OUT, lw=lw, ls="--", alpha=0.75)


def _cut_corner_detail(ax, ox, oy, k=2):
    """The near upper tote's cut corner, enlarged k times, its corner of the container at (ox, oy)."""
    P = lambda x_, y_: (ox + (x_ - C_LEN) * k, oy + y_ * k)
    xe, c, r = IBC_COL_X + IBC_W, IBC_CAGE_INSET, IBC_CAGE_RAIL_W / 2
    x_lo, y_hi, band = xe - IBC_W / 4, BLUE_IBC_Y + IBC_D / 4, SHELL_T / 2
    ax.add_patch(Polygon([P(x_lo, BLUE_IBC_Y + IBC_BOTTLE_INSET_Y), P(xe - IBC_BOTTLE_INSET_X, BLUE_IBC_Y + IBC_BOTTLE_INSET_Y),
                          P(xe - IBC_BOTTLE_INSET_X, y_hi), P(x_lo, y_hi)], closed=True, fc=C_BLUE_IBC, ec="none", alpha=0.35, zorder=4))
    for a, b, u, v in ((x_lo, -band, C_LEN + band, 0), (C_LEN, 0, C_LEN + band, y_hi)):
        ax.add_patch(Polygon([P(a, b), P(u, b), P(u, v), P(a, v)], closed=True, fc=C_WALL, ec=C_OUT, lw=0.8, hatch="///", zorder=3))
    _cut_corner(ax, False, P)
    x_tag = P(C_LEN + band, 0)[0] + band
    ax.text(P(x_lo, 0)[0], P(0, y_hi)[1] + 3 * SHELL_T,
            f"CUT CAGE CORNER, BOTH UPPER TOTES (plan ×{k}; far tote = mirror)\nCONFIRM AFTER MEASURING the castings and the cages",
            ha="left", va="center", fontsize=6.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(*P(x_lo + IBC_CUT_RAIL / 2, BLUE_IBC_Y + IBC_CUT_RAIL), "bottle of the\nupper tote", ha="center", va="center", fontsize=6, color=C_DIM, **FONT, zorder=10)
    leader(ax, *P(IBC_CUT_CAST_X + r, r), P(x_lo, 0)[0], P(0, -band)[1] - SHELL_T,
           f"container's corner casting (nominal): underside Z{HP_CAST_Z0:g}, below the cage top Z{IBC_H_STK_1000:.0f}", fs=5.5, ha="left", va="top", font=FONT)
    mx, my = (sum(v) / 4 for v in zip(*ibc_cut_tube(False, IBC_COL_X, BLUE_IBC_Y)))
    leader(ax, *P(mx + IBC_CUT_RAIL / 4, my + IBC_CUT_RAIL / 4), x_tag, P(0, y_hi)[1],
           f"{fmt_in(IBC_CUT_TUBE)} square tube,\n{IBC_CUT_TUBE_L:.0f}mm, under the\nrail ends, {fmt_mm(IBC_CUT_GAP)} behind\nthe casting; clamped\nto each rail", fs=5.5, ha="left", va="top", font=FONT)
    leader(ax, *P(xe - c, BLUE_IBC_Y + IBC_CUT_RAIL), x_tag, P(0, BLUE_IBC_Y + IBC_CUT_RAIL / 2)[1],
           f"both top rails end\n{IBC_CUT_RAIL:.0f}mm short of the\npallet's corner; corner\npost cut {IBC_CUT_POST_Z:.0f}mm above\nthe pallet's underside", fs=5.5, ha="left", va="top", font=FONT)
    draw_dim_h(ax, P(xe - IBC_CUT_RAIL, 0)[0], P(xe, 0)[0], P(0, BLUE_IBC_Y / 2)[1], f"{IBC_CUT_RAIL:.0f}mm", fs=5.5, font=FONT)


def sheet4():

    # Plan view of IBC zone + corridor
    X_LO = IBC_COL_X - 500
    X_HI = C_LEN + 1350   # extra right margin holds the legend in free space
    WALL_R = C_LEN + 250  # wall-hatch right edge — do NOT extend it with X_HI
    YD_LO = -350
    YD_HI = C_WID + 200

    fig, ax = plt.subplots(figsize=(20, 18))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((YD_LO), (YD_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container walls (partial) ────────────────────────────────────────────
    WALL_T = 25
    # Near wall
    ax.add_patch(Rectangle(((X_LO), (-WALL_T)),
                            (WALL_R - X_LO), (WALL_T),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Far wall
    ax.add_patch(Rectangle(((X_LO), (C_WID)),
                            (WALL_R - X_LO), (WALL_T),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # End wall
    ax.add_patch(Rectangle(((C_LEN), (-WALL_T)),
                            (WALL_T), (C_WID + 2 * WALL_T),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))

    # Interior face lines
    ax.plot([(X_LO), (C_LEN)], [(0), (0)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(X_LO), (C_LEN)], [(C_WID), (C_WID)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(C_LEN), (C_LEN)], [(0), (C_WID)], color=C_OUT, lw=2.0, zorder=3)

    # Wall labels
    ax.text(((X_LO + C_LEN) / 2), (-WALL_T - 10),
            "NEAR WALL (PINHOLE, Yd=0)", ha="center", va="top",
            fontsize=6, color=C_DIM, **FONT)
    ax.text(((X_LO + C_LEN) / 2), (C_WID + WALL_T + 10),
            f"FAR WALL (Yd={C_WID})", ha="center", va="bottom",
            fontsize=6, color=C_DIM, **FONT)
    ax.text((C_LEN + WALL_T + 10), (C_WID * 0.3),
            f"SEALED END WALL (X={C_LEN}mm)", ha="left", va="center",
            fontsize=6.5, color=C_DIM, fontweight="bold", **FONT, rotation=90)

    # ── IBCs (plan view — top tier solid, bottom tier dashed) ──────────────
    near_col_r = BLUE_IBC_Y + IBC_D
    far_col_l  = IBC_FAR_Y

    ibc_plan = [
        ("IBC-3 BROWN\n(bottom, near)\nBELOW IBC-1", BLUE_IBC_Y, C_BROWN_IBC, False),
        ("IBC-4 WASTE\n(bottom, far)\nBELOW IBC-2", IBC_FAR_Y, C_WASTE_IBC, False),
        ("IBC-1\nBLUE\n(top, near)", BLUE_IBC_Y, C_BLUE_IBC, True),
        ("IBC-2\nBLUE\n(top, far)", IBC_FAR_Y, C_BLUE_IBC, True),
    ]
    for label, yd, color, is_top in ibc_plan:
        if is_top:
            ax.add_patch(Rectangle(((IBC_COL_X), (yd)),
                                    (IBC_W), (IBC_D),
                                    fc=color, ec=C_OUT, lw=1.5, alpha=0.35, zorder=5))
            for frac in [0.25, 0.5, 0.75]:
                ax.plot([(IBC_COL_X + IBC_W * frac), (IBC_COL_X + IBC_W * frac)],
                        [(yd), (yd + IBC_D)],
                        color=C_OUT, lw=0.3, alpha=0.25, zorder=5)
                ax.plot([(IBC_COL_X), (IBC_COL_X + IBC_W)],
                        [(yd + IBC_D * frac), (yd + IBC_D * frac)],
                        color=C_OUT, lw=0.3, alpha=0.25, zorder=5)
            ax.text((IBC_COL_X + IBC_W / 4), (yd + IBC_D / 2), label,   # off-center, clear of the cap
                    ha="center", va="center", fontsize=7, color=C_OUT,
                    fontweight="bold", **FONT, zorder=10)
        else:
            ax.add_patch(Rectangle(((IBC_COL_X), (yd)),
                                    (IBC_W), (IBC_D),
                                    fc="none", ec=color, lw=1.0, ls="--",
                                    alpha=0.4, zorder=4))
            ax.text((IBC_COL_X + IBC_W / 2), (yd - 25), label.split("\n")[0],
                    ha="center", va="top", fontsize=5, color=color,
                    style="italic", **FONT, zorder=10)

    # ── Deep 4-leg box frame (plan): 4 uprights (front X4654 + back X5104) tied
    #    by top + bottom rings — the horizontal ring perimeter — per cp.frame(). ──
    box_front_x = cp.FRONT_X                 # front upright pair (corridor mouth; walkway arms bolt here)
    box_back_x  = cp.BACK_X                  # 5104 — back upright pair (carries the corridor pump panel + spine)
    box_yds = [near_col_r, far_col_l - FRAME_RHS]   # 1046 / 1266 — near + far corridor edges
    # ring perimeter (top + bottom rings project together in plan): X-rails front↔back + Yd-rails near↔far
    for uyd in box_yds:                      # X-rails (front→back) along each corridor edge
        ax.add_patch(Rectangle(((box_front_x + FRAME_RHS), (uyd)),
                                (box_back_x - (box_front_x + FRAME_RHS)), (FRAME_RHS),
                                fc=C_FRAME, ec=C_OUT, lw=1.0, zorder=6, alpha=0.55))
    for ux in [box_front_x, box_back_x]:     # Yd-rails (near→far) at the front + back
        ax.add_patch(Rectangle(((ux), (near_col_r + FRAME_RHS)),
                                (FRAME_RHS), (far_col_l - FRAME_RHS) - (near_col_r + FRAME_RHS),
                                fc=C_FRAME, ec=C_OUT, lw=1.0, zorder=6, alpha=0.55))
    # 4 uprights at the box corners (front + back × near + far)
    for ux in [box_front_x, box_back_x]:
        for uyd in box_yds:
            ax.add_patch(Rectangle(((ux), (uyd)), (FRAME_RHS), (FRAME_RHS),
                                    fc=C_FRAME, ec=C_OUT, lw=1.3, zorder=7, alpha=0.9))
    leader(ax, (box_front_x + FRAME_RHS / 2), (far_col_l - FRAME_RHS),
           (box_front_x - 60), (far_col_l + 300),
           f"DEEP 4-LEG BOX FRAME\n{RHS_IN} SHS — 4 uprights +\ntop/bottom rings (front X{box_front_x}\n+ back X{box_back_x}, {cp.DEPTH}mm deep)",
           color=C_FRAME, fs=5.5, ha="right", va="bottom", arrow_style="-|>", font=FONT)

    # ── D-ring lashing points (on the FRONT retaining bars, at the box front) ──
    dring_color = "#D0A030"
    for dyd in IBC_LASH_RING_YDS:
        ax.add_patch(Rectangle((IBC_FRONT_BAR_X - LT_STAY_RING_BASE_H, dyd - LT_STAY_RING_BASE_L / 2), LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L,
                               fc=dring_color, ec=C_OUT, lw=0.8, zorder=11))
    ax.text((box_front_x - 10), (IBC_LASH_RING_YDS[0] - 25),
            f"LASH RING (TYP. {cl.N_LASH_RINGS}x)", ha="right", va="top",
            fontsize=5, color=dring_color, fontweight="bold", **FONT, zorder=15)

    # ── Plumbing corridor shading ────────────────────────────────────────────
    corr_yd_lo = near_col_r
    corr_yd_hi = far_col_l
    corr_cx = (corr_yd_lo + corr_yd_hi) / 2
    ax.add_patch(Rectangle(((IBC_COL_X - 65), (corr_yd_lo)),
                            (IBC_W + 130), (corr_yd_hi - corr_yd_lo),
                            fc=C_CL, ec="none", alpha=0.08, zorder=4))
    ax.text((IBC_COL_X + IBC_W * 0.75), (corr_cx - 45),
            f"PLUMBING CORRIDOR\n{CORRIDOR_W}mm",
            ha="center", va="center", fontsize=7, color=C_CL,
            fontweight="bold", **FONT, zorder=10)

    # Corridor centerline
    ax.plot([(IBC_COL_X - 65), (C_LEN)],
            [(corr_cx), (corr_cx)],
            color=C_CL, lw=1.0, ls="--", zorder=4)

    # ── Walkway context (ghost outline) ──────────────────────────────────────
    wk_x_l = WALKWAY_RIGHT_X
    ax.add_patch(Rectangle(((wk_x_l), (0)),
                            (WALKWAY_W), (C_WID),
                            fc="#E8F0E8", ec=C_GRATE, lw=0.8, ls="--",
                            alpha=0.2, zorder=3))
    ax.text((wk_x_l + WALKWAY_W / 2), (C_WID / 2),
            f"RIGHT WALKWAY\n(X={wk_x_l}–{wk_x_l + WALKWAY_W}mm)",
            ha="center", va="center", fontsize=5, color=C_GRATE,
            style="italic", **FONT, zorder=5, rotation=90)

    # Cargo door direction arrow
    ax.annotate("", xy=((X_LO + 20), (C_WID / 2)),
                xytext=((X_LO + 120), (C_WID / 2)),
                arrowprops=dict(arrowstyle="->", color=C_DIM, lw=1.2))
    ax.text((X_LO + 10), (C_WID / 2),
            "CARGO\nDOOR\nEND", ha="right", va="center",
            fontsize=5, color=C_DIM, **FONT)

    # ── Corridor plumbing panel: rear panel + pump shirt (18mm ply, between the rear uprights) + the pump zone ──
    ep_yd_near = CORRIDOR_YD_NEAR
    ax.add_patch(Rectangle((PUMP_X, ep_yd_near), CPANEL_ZONE_W, CORRIDOR_W,
                            fc=C_PLY, ec="#A09060", lw=1.5, alpha=0.3, zorder=5))
    for bx in (CPANEL_SHIRT_X, CPANEL_X):
        ax.add_patch(Rectangle((bx, CPANEL_YD), PLY_T, CPANEL_W,
                                fc=C_PLY, ec="#A09060", lw=1.5, zorder=6))

    # Leader with panel contents
    leader(ax, PUMP_X + CPANEL_ZONE_W / 2, ep_yd_near,
           PUMP_X - 34, ep_yd_near - 246,
           "CORRIDOR PLUMBING PANEL\n"
           f"Rear panel + pump shirt ({PLY_T}mm exterior ply)\n"
           "P-01/P-02/P-03/P-05 pumps (Shurflo 2088)\n"
           "ACC-01 accumulator (125 PSI)\n"
           "(filters, P-04, SV-02, DV-02 → Pinhole Wall panel)",
           fs=5.5, color="#A09060", ha="left", font=FONT)

    # ── Tote plumbing, projected from the live water model (looking down) ──────
    runs = _draw_tote_plumbing(ax, proj=lambda p: (p[0], p[1]), depth=lambda p: -p[2])
    route = {n: w for n, w, _ in runs}

    # Top caps: the top tier's caps solid, the bottom tier's (under the upper pallet) dashed
    for tote, yd, z0, inflow, draw_ in _TOTE_CAPS:
        cx, cy, _ = _cap_center(yd, z0)
        top = z0 == IBC_Z0_TOP
        ax.add_patch(Circle((cx, cy), IBC_CAP_D / 2, fc="white" if top else "none", ec=C_OUT,
                            lw=1.2 if top else 0.8, ls="-" if top else "--", alpha=0.9, zorder=7 if top else 6))
        near = yd < IBC_FAR_Y
        lx = cx + (105 if top else -330)                      # clear of the cut cage corner
        ly = cy + (-330 if near else 330)
        leader(ax, cx, cy, lx, ly, f"{tote} TOP CAP (Cary 26WA34)\n{inflow}\n{draw_}",
               fs=5.5, color=C_OUT, ha="left" if top else "right", va="top" if near else "bottom", font=FONT)

    # End-wall ports X1 / X3 / X4 — where the runs meet the sealed end wall
    for tag, (pt) in (("X1 FILL", route["X1 fill -> IBC-1 top cap"][0]),
                      ("X3 BROWN DRAIN", route["P-05 -> X3 end-wall port"][-1]),
                      ("X4 WASTE DRAIN", route["P-03 -> X4 end-wall port"][-1])):
        ax.add_patch(Circle((C_LEN, pt[1]), 22, fc=C_PORT, ec=C_OUT, lw=1.0, zorder=13))
    leader(ax, C_LEN, route["X1 fill -> IBC-1 top cap"][0][1], C_LEN + 290, C_WID / 2 + 150,
           f"END-WALL PORTS (camlock bulkheads)\nX1 FILL  Z{EXT_FILL_1_H}mm\nX3 BROWN DRAIN  Z{EXT_DRAIN_3_H}mm\nX4 WASTE DRAIN  Z{EXT_DRAIN_4_H}mm",
           fs=5.5, color=C_PORT, ha="left", va="top", font=FONT)

    # ── Legend ───────────────────────────────────────────────────────────────
    leg_x = (C_LEN + 270)        # right of the container, in the free margin
    leg_top = (C_WID - 100)
    leg_sp = (33)
    items = [
        ("pipe", C_PIPE_FRESH, "BLUE — X1 fill into IBC-1/IBC-2 caps; their dip-tube draws → BV-12/BV-13 → P-01"),
        ("pipe", C_PIPE_RECYCLE, "BROWN — DV-01 recycle into IBC-3's cap; IBC-3 draw → BV-14 → P-02 / P-05 → X3"),
        ("pipe", C_PIPE_WASTE, "WASTE — merge (CV-2 / CV-3) into IBC-4's cap; IBC-4 draw → BV-15 → P-03 → X4"),
        ("flex", None, "FLEX JUMPER — 1/2in braided PVC hose + barbs, at every cap line"),
        ("valve", None, "BALL VALVE — SMC PVC250 1/2in, quarter-turn (BV-12…BV-17)"),
        ("check", None, "CHECK VALVE — CV-1 on the X1 fill"),
        ("cap", None, "TOP CAP — Cary 26WA34 (2× 2in NPT, each a 2in × 1/2in bushing)"),
    ]
    leg_box_bot = leg_top - len(items) * leg_sp + leg_sp * 0.3
    ax.add_patch(Rectangle((leg_x - 10, leg_box_bot), 1000, leg_top + leg_sp * 0.5 - leg_box_bot,
                           fc="#F0F0F0", ec=C_OUT, lw=0.6, zorder=14))
    for i, (kind, color, desc) in enumerate(items):
        y = leg_top - i * leg_sp
        if kind == "pipe":
            draw_pipe_path(ax, [leg_x, leg_x + 60], [y, y], PUMP_PIPE_OD, PUMP_PIPE_WALL,
                           fc=color, ec=_EC.get(color, C_OUT), zorder=15)
        elif kind == "flex":
            ax.plot([leg_x, leg_x + 60], [y, y], color="#E0A800", lw=4.5, solid_capstyle="butt", zorder=15)
        elif kind == "valve":
            valve_ball(ax, leg_x + 30, y, 11, C_OUT, zorder=15)
        elif kind == "check":
            valve_check(ax, leg_x + 30, y, 11, C_PIPE_FRESH, zorder=15)
        else:
            ax.add_patch(Circle((leg_x + 30, y), 13, fc="white", ec=C_OUT, lw=1.2, zorder=15))
        ax.text(leg_x + 70, y, desc, ha="left", va="center", fontsize=5.5,
                color=color or C_DIM, **FONT, zorder=15)

    # ── Dimensions ───────────────────────────────────────────────────────────
    # Corridor width
    draw_dim_v(ax, (IBC_COL_X - 80), (near_col_r), (far_col_l),
               f"{CORRIDOR_W}mm\nCORRIDOR", fs=6, font=FONT)

    # IBC depth (near column)
    draw_dim_v(ax, (IBC_COL_X - 80), (BLUE_IBC_Y), (near_col_r),
               f"{IBC_D}mm", fs=5.5, font=FONT)

    for far in (False, True):
        _cut_corner(ax, far, lambda x_, y_: (x_, y_), lw=0.5)
    _cut_corner_detail(ax, leg_x + IBC_W / 2 + SHELL_T, -SHELL_T)

    # Wall clearance
    draw_dim_v(ax, (IBC_COL_X - 120), (0), (BLUE_IBC_Y),
               f"{BLUE_IBC_Y}mm", fs=5.5, font=FONT)

    # Far column depth
    draw_dim_v(ax, (IBC_COL_X - 80), (IBC_FAR_Y), (IBC_FAR_Y + IBC_D),
               f"{IBC_D}mm", fs=5.5, font=FONT)

    # IBC width (along X)
    draw_dim_h(ax, (IBC_COL_X), (IBC_COL_X + IBC_W),
               (IBC_FAR_Y + IBC_D + 120),
               f"{IBC_W}mm IBC WIDTH", fs=6, font=FONT)

    # Container width (wall to wall)
    draw_dim_v(ax, (C_LEN + 225), (0), (C_WID),
               f"{C_WID}mm (WALL TO WALL)", fs=6, right=True, font=FONT)

    # ── Notes (single block, in the right margin directly under the legend) ──
    notes = [
        "INTERNAL PLUMBING PLAN NOTES:",
        "1. 4x 275-gal (1000L) caged composite IBCs in 2x2 direct-stack "
        "(Brown/Waste bottom, Blue top). Top tier visible; bottom "
        "tier dashed. Pipe routes are projected from the 3D model.",
        "2. Every tote connects through its TOP CAP only (Cary 26WA34, "
        "two 2in NPT ports, each a 2in MNPT × 1/2in FNPT bushing): "
        "a dip-tube draw + one inflow. No tote-wall penetrations; "
        "each bottom outlet is capped (clean-out only).",
        "3. Each tote breathes through a CPP HMVMN20MM027 vent in the "
        "bottle top beside the cap (passive, no vent valve).",
        "4. Tote lines are 1/2in Sch-40 PVC; a 1/2in braided-hose flex "
        "jumper on each cap line takes up tote movement.",
        "5. Ball valves SMC PVC250 1/2in at the corridor valve station "
        "(BV-12/13 draws, BV-16/17 fills) and down the near board "
        "(BV-14 IBC-3 draw, BV-15 IBC-4 draw).",
        f"6. Runs cross under the upper pallet to the {CORRIDOR_W}mm corridor; "
        "the bottom tier's runs are fitted before its Blue tote stacks on.",
        f"7. Corridor plumbing panel: {PLY_T}mm exterior-ply rear panel at X={fmt_num(CPANEL_X)} + pump shirt at X={fmt_num(CPANEL_SHIRT_X)}: pumps "
        "P-01/P-02/P-03/P-05 + ACC-01 (filters + P-04 on the Pinhole Wall panel).",
        f"8. Deep 4-leg box frame: 4 uprights (front X{int(cp.FRONT_X)} + back X{int(cp.BACK_X)}) "
        f"+ top/bottom rings + 4 flange feet. ~{FRAME_WEIGHT}kg.",
    ]
    draw_notes(ax, notes, leg_x, leg_box_bot - (55), spacing=(18),
               fs=7, font=FONT, width=850)

    # ── Title block ──────────────────────────────────────────────────────────
    title_block(ax, "SHEET 4 OF 5",
                drawing_title="IBC STACKING & SECURING",
                subtitle="INTERNAL PLUMBING PLAN — IBC LAYOUT, TOP-CAP CONNECTIONS & VALVES",
                scale_note="Axes in mm - VIEW LOOKING DOWN",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-stacking-sheet4.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-stacking-sheet4.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 5 — Internal Plumbing Elevation
#
# Internal plumbing on the sealed end wall, from inside looking +X
# (near/pinhole wall at right, far wall at left — Yd axis inverted).
# Horizontal = Yd (0 = near/pinhole wall), Vertical = Z.
# Shows the 3 bulkhead unions on the wall centerline with pipes routing
# outward to each IBC.  Near-column IBCs on the left, far-column on the
# right, plumbing corridor in the center.  Ball valves, pipe drops/rises,
# and IBC connection points all visible.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet5():
    """Sheet 5 — Internal plumbing elevation with all water system connections.

    Shows the internal plumbing on the sealed end wall, from inside looking +X
    (near/pinhole wall at right, far wall at left).
    All pipe connections rendered as proper fittings: double-wall pipes,
    curved elbows, flanges at unions, and cross-section circles for pipes
    running in the X direction (into the page).
    """


    # ── Layout bounds ────────────────────────────────────────────────────────
    YD_LO = -200
    YD_HI = C_WID + 200
    Z_LO  = -800
    Z_HI  = C_HGT + 150

    fig, ax = plt.subplots(figsize=(20, 24))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.invert_xaxis()   # match physical view orientation (see sheet header)
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container shell (cross-section at end wall) ──────────────────────────
    # Floor
    ax.add_patch(Rectangle(((YD_LO), (-30)),
                            (YD_HI - YD_LO), (30),
                            fc=C_FLOOR, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Ceiling
    ax.add_patch(Rectangle(((YD_LO), (C_HGT)),
                            (YD_HI - YD_LO), (30),
                            fc=C_FLOOR, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Near wall (left)
    ax.add_patch(Rectangle(((-SHELL_T), (0)),
                            (SHELL_T), (C_HGT),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))
    # Far wall (right)
    ax.add_patch(Rectangle(((C_WID), (0)),
                            (SHELL_T), (C_HGT),
                            fc=C_WALL, ec=C_OUT, lw=1.5, hatch="///", zorder=2))

    # Interior face lines
    ax.plot([(0), (0)], [(0), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(C_WID), (C_WID)], [(0), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(0), (C_WID)], [(0), (0)], color=C_OUT, lw=2.0, zorder=3)
    ax.plot([(0), (C_WID)], [(C_HGT), (C_HGT)], color=C_OUT, lw=2.0, zorder=3)

    # Wall labels
    ax.text((C_WID / 2), (-45), "CONTAINER FLOOR",
            ha="center", va="top", fontsize=6, color=C_DIM, **FONT)
    ax.text((C_WID / 2), (C_HGT + 45),
            "SEALED END WALL — INTERNAL PLUMBING ELEVATION (FROM INSIDE, LOOKING +X · NEAR/PINHOLE WALL AT RIGHT, FAR WALL AT LEFT)",
            ha="center", va="bottom", fontsize=8, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)
    ax.text((-60), (C_HGT / 2), "NEAR WALL (Yd=0)",
            ha="center", va="center", fontsize=5.5, color=C_DIM, **FONT,
            rotation=90)
    ax.text((C_WID + 60), (C_HGT / 2), f"FAR WALL (Yd={C_WID})",
            ha="center", va="center", fontsize=5.5, color=C_DIM, **FONT,
            rotation=90)

    # ── End wall face (background — the surface we're looking at) ────────────
    ax.add_patch(Rectangle(((0), (0)),
                            (C_WID), (C_HGT),
                            fc="#F0F0F0", ec="none", lw=0, alpha=0.3, zorder=1))

    # ── IBCs (shown in elevation, flanking the corridor) ─────────────────────
    near_col_r = BLUE_IBC_Y + IBC_D   # 1046
    far_col_l  = IBC_FAR_Y            # 1316
    platform_z = IBC_Z0_TOP             # top-tier base (direct stack, on the mat)

    ibc_data = [
        ("IBC-3\nBROWN\n(recycled)", BLUE_IBC_Y, IBC_Z0_BOT, IBC_D, IBC_H_1000, C_BROWN_IBC),
        ("IBC-1\nBLUE\n(clean supply)", BLUE_IBC_Y, platform_z,
         IBC_D, IBC_H_1000, C_BLUE_IBC),
        ("IBC-4\nWASTE", IBC_FAR_Y, IBC_Z0_BOT, IBC_D, IBC_H_1000, C_WASTE_IBC),
        ("IBC-2\nBLUE\n(clean supply)", IBC_FAR_Y, platform_z,
         IBC_D, IBC_H_1000, C_BLUE_IBC),
    ]

    for label, yd, z, d, h, color in ibc_data:
        _mats(ax, yd, z, zorder=4.5)
        ax.add_patch(Rectangle(((yd), (z)),
                                (d), (h),
                                fc=color, ec=C_OUT, lw=1.5, alpha=0.25, zorder=4))
        # Cage uprights
        for post_yd in [yd + 15, yd + d - 15]:
            ax.add_patch(Rectangle(((post_yd - CAGE_POST_W / 2), (z)),
                                    (CAGE_POST_W), (h),
                                    fc="none", ec=C_OUT, lw=0.5, zorder=5))
        ax.text((yd + d / 2), (z + h / 2), label,
                ha="center", va="center", fontsize=6.5, color=C_OUT,
                fontweight="bold", **FONT, zorder=10)

    # ── Deep 4-leg box: corridor uprights (front pair, edge-on) tied by rings ──
    #    The totes direct-stack (no deck), so there is NO inter-tier platform beam.
    fr_top_z = IBC_FRAME_TOP_Z               # restraint frame top (matches cp.frame)
    for uyd in [near_col_r, far_col_l - FRAME_RHS]:
        ax.add_patch(Rectangle(((uyd), (0)),
                                (FRAME_RHS), (fr_top_z),
                                fc=C_FRAME, ec=C_OUT, lw=1.0, zorder=6, alpha=0.6))
    # top + bottom rings tie the near & far uprights (front ring pair, seen edge-on)
    for rz in (0, fr_top_z - FRAME_RHS):
        ax.add_patch(Rectangle(((near_col_r + FRAME_RHS), (rz)),
                                ((far_col_l - FRAME_RHS) - (near_col_r + FRAME_RHS)), (FRAME_RHS),
                                fc=C_FRAME, ec=C_OUT, lw=1.0, zorder=6, alpha=0.55))

    # ── Corridor shading ────────────────────────────────────────────────────
    corr_l = near_col_r + FRAME_RHS
    corr_r = far_col_l - FRAME_RHS
    ax.add_patch(Rectangle(((corr_l), (0)),
                            (corr_r - corr_l), (C_HGT),
                            fc=C_CL, ec="none", alpha=0.06, zorder=3))

    # Corridor label
    corr_cx = (near_col_r + far_col_l) / 2
    ax.text((corr_cx), (C_HGT - 60),
            f"PLUMBING CORRIDOR",
            ha="center", va="top", fontsize=6, color=C_CL,
            fontweight="bold", **FONT, zorder=10)

    # ── Centerline (vertical) ───────────────────────────────────────────────
    cl_yd = C_WID / 2
    ax.plot([(cl_yd), (cl_yd)], [(-50), (C_HGT + 50)],
            color=C_CL, lw=0.8, ls="--", zorder=3)

    # ── Tote plumbing, projected from the live water model (looking +X) ────────
    runs = _draw_tote_plumbing(ax, proj=lambda p: (p[1], p[2]), depth=lambda p: p[0])
    route = {n: w for n, w, _ in runs}

    # Top caps on each bottle top, with what their two ports carry
    for tote, yd, z0, inflow, draw_ in _TOTE_CAPS:
        _, cy, ct = _cap_center(yd, z0)
        ax.add_patch(Rectangle((cy - IBC_CAP_D / 2, ct - 51), IBC_CAP_D, 51, fc="white", ec=C_OUT, lw=1.2, zorder=6))
        near = yd < IBC_FAR_Y
        lx = cy + (-380 if near else 380)      # out over the tote, away from the corridor
        leader(ax, cy, ct - 25, lx, ct - 260, f"{tote} TOP CAP\n{inflow}\n{draw_}",
               fs=5.5, color=C_OUT, ha="right" if near else "left", va="top", font=FONT)

    # End-wall ports — the runs end on the sealed wall, so each port reads end-on
    bh_outer_r = 38
    ports = (("X1", route["X1 fill -> IBC-1 top cap"][0], C_PIPE_FRESH, "X1 FILL IN"),
             ("X3", route["P-05 -> X3 end-wall port"][-1], C_PIPE_RECYCLE, "X3 BROWN DRAIN OUT"),
             ("X4", route["P-03 -> X4 end-wall port"][-1], C_PIPE_WASTE, "X4 WASTE DRAIN OUT"))
    for tag, pt, color, desc in ports:
        ax.add_patch(Circle((pt[1], pt[2]), bh_outer_r, fc="#D0D0D0", ec=C_OUT, lw=1.8, zorder=6))
        ax.add_patch(Circle((pt[1], pt[2]), PORT_DIA / 2, fc=color, ec=C_OUT, lw=1.2, alpha=0.6, zorder=6))

    # ── Legend (this sheet's x-axis is INVERTED: text runs toward smaller Yd) ──
    leg_x = (YD_HI - 200)
    leg_top = (-200)
    leg_spacing = (33)
    items = [
        ("pipe", C_PIPE_FRESH, "BLUE — X1 → CV-1 → BV-16 / BV-17 → IBC-1 / IBC-2 caps; cap draws → BV-12 / BV-13 → draw tee → P-01"),
        ("pipe", C_PIPE_RECYCLE, "BROWN — DV-01 recycle → IBC-3 cap; IBC-3 draw → BV-14 → tee → P-02 (spray) / P-05 (drain → X3)"),
        ("pipe", C_PIPE_WASTE, "WASTE — DV-01 fail + DV-02 waste → merge (CV-2 / CV-3) → IBC-4 cap; IBC-4 draw → BV-15 → P-03 → X4"),
        ("flex", None, "FLEX JUMPER — 1/2in braided PVC hose + barbs, at every cap line"),
        ("valve", None, "BALL VALVE — SMC PVC250 1/2in, quarter-turn"),
        ("check", None, "CHECK VALVE — CV-1 on the X1 fill"),
    ]
    leg_box_bot = leg_top - len(items) * leg_spacing + leg_spacing * 0.3
    ax.add_patch(Rectangle((leg_x + 75, leg_box_bot), -880, leg_top + leg_spacing * 0.5 - leg_box_bot,
                           fc="#F0F0F0", ec=C_OUT, lw=0.6, zorder=14))
    for i, (kind, color, desc) in enumerate(items):
        y = leg_top - i * leg_spacing
        if kind == "pipe":
            draw_pipe_path(ax, [leg_x, leg_x + 60], [y, y], PUMP_PIPE_OD, PUMP_PIPE_WALL,
                           fc=color, ec=_EC.get(color, C_OUT), zorder=15)
        elif kind == "flex":
            ax.plot([leg_x, leg_x + 60], [y, y], color="#E0A800", lw=4.5, solid_capstyle="butt", zorder=15)
        elif kind == "valve":
            valve_ball(ax, leg_x + 30, y, 11, C_OUT, zorder=15)
        else:
            valve_check(ax, leg_x + 30, y, 11, C_PIPE_FRESH, flow="left", zorder=15)
        ax.text(leg_x + (-10), y, desc, ha="left", va="center", fontsize=5.5,
                color=color or C_DIM, **FONT, zorder=15)

    # ── Dimensions ───────────────────────────────────────────────────────────
    dim_yd = cl_yd + 250
    for port_z, label in [ (EXT_DRAIN_4_H, f"X4: {EXT_DRAIN_4_H}mm"),
                           (EXT_DRAIN_3_H, f"X3: {EXT_DRAIN_3_H}mm"),
                           (EXT_FILL_1_H, f"X1: {EXT_FILL_1_H}mm"),]:
        draw_dim_v(ax, (dim_yd), (0), (port_z),
                   label, fs=5.5, right=True, font=FONT)
        dim_yd += 50

    # Container interior width
    draw_dim_h(ax, (0), (C_WID), (-80),
               f"{C_WID}mm  INTERIOR WIDTH", above=False, fs=6, font=FONT)

    # Corridor width
    draw_dim_h(ax, (near_col_r), (far_col_l), (C_HGT - 30),
               f"{CORRIDOR_W}mm CORRIDOR", fs=5.5, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "INTERNAL PLUMBING ELEVATION NOTES:",
        "1. Sealed end wall internal plumbing, from inside looking +X (near/pinhole wall at right, far wall at left). Pipe routes are projected "
        "from the 3D model; runs at different depths overlap in this view (see Sheet 4 for the plan).",
        "2. Every tote connects through its TOP CAP only — Cary 26WA34, two 2in NPT ports, each a 2in MNPT × 1/2in FNPT bushing (McMaster 4596K437): "
        "a dip-tube draw + one inflow per tote. No tote-wall penetrations; each bottom outlet is capped (clean-out only).",
        "3. Each tote breathes through a CPP HMVMN20MM027 pressure/vacuum vent in the bottle top beside the cap — no vent valves.",
        "4. Tote lines are 1/2in Sch-40 PVC, each with a 1/2in braided-hose flex jumper at the cap.",
        "5. The bottom tier's cap lines run under the upper pallet's open underside to the corridor face; fit them before the Blue tote stacks on.",
        "6. Blue: X1 → CV-1 → fill tee → BV-16 (IBC-1) / BV-17 (IBC-2) → caps. Draws: IBC-1 / IBC-2 → BV-12 / BV-13 → draw tee → BV-01 → P-01.",
        "7. Brown: DV-01 pH-pass recycle → IBC-3 cap. IBC-3 draw → BV-14 → tee → P-02 (recycled spray) and P-05 (drain → X3).",
        "8. Waste: DV-01 pH-fail + DV-02 heavy-contam legs → merge tee, each one-way (CV-2 / CV-3) → IBC-4 cap. IBC-4 draw → BV-15 → P-03 → X4.",
        f"9. Drains are PUMPED: P-05 → X3 (Z={EXT_DRAIN_3_H}mm), P-03 → X4 (Z={EXT_DRAIN_4_H}mm). The Shurflo 2088 pumps carry integral checks.",
        "10. Ball valves SMC PVC250 1/2in, quarter-turn, hand-operated. CV-1 (1/2in) on the X1 fill.",
    ]
    draw_notes(ax, notes, (YD_LO + 1530), (-180), spacing=(22),
               fs=7, font=FONT, width=1500)

    # ── Title block ──────────────────────────────────────────────────────────
    title_block(ax, "SHEET 5 OF 5",
                drawing_title="IBC STACKING & SECURING",
                subtitle="INTERNAL PLUMBING ELEVATION — TOP-CAP CONNECTIONS",
                scale_note="Axes in mm - VIEW FROM INSIDE",
                height=0.04)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "ibc-stacking-sheet5.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/ibc-stacking-sheet5.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating IBC stacking diagrams...")
    sheet1()  # cross-section elevation -> ibc-stacking-sheet1.png
    sheet2()  # securing arrangement -> ibc-stacking-sheet2.png
    sheet3()  # external bulkhead ports -> ibc-stacking-sheet3.png
    sheet4()  # internal plumbing plan -> ibc-stacking-sheet4.png
    sheet5()  # internal plumbing elevation -> ibc-stacking-sheet5.png
    print("Done.")
