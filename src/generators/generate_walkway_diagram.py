#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_walkway_diagram.py  —  TBS-001 Perimeter Walkway

Sheet 1 — Plan view of walkway layout: all 4 walkway sections, bracket positions, the
  transport lift-outs (left walkway + near door-end band) and the panel swing sweep.
Sheet 2 — Standard near/far wall-cantilever bracket, cross-section.
Sheet 3 — Detail A: right walkway cantilever rectangle off the IBC frame (plan).
Sheet 4 — Detail B: left walkway lift-out at the butt joint + panel clearance.
Sheet 5 — Detail C: left walkway floor-leg support + drum-exit punch-out (plan).
Sheet 6 — Detail D: left walkway floor-leg cantilever bracket, section.
Sheet 7 — Widened (EP/battery zone) wall-cantilever bracket, cross-section.
Sheet 8 — Width transition detail (plan).
Sheet 9 — Detail F: near-walkway bump-out (plan).
Sheet 10 — Grate cut-plan: the 4 GRP sections, 9 pieces, clips.
Sheet 11 — Bracket + foot plates: standard + widened wall-bracket plates, floor-leg foot plate.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import os
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, draw_legend, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock, fmt_tube, LBL_BG
from tbs_constants import RWK_COVER_BEVEL, RWK_COVER_BEVEL_EDGE, RWK_COVER_RUBBER_T, RWK_COVER_SCREW_L, RWK_COVER_SCREW_N, RWK_COVER_T, RWK_COVER_T_MAX, RWK_COVER_TAPE, RWK_COVER_TAPE_T, RWK_COVER_X, RWK_COVER_YD, RWK_DECK_SEAT_YD1, RWK_ELBOW_POCKETS, RWK_ELBOW_POCKET_DEPTH, RWK_LOCK_CLR_D, RWK_OPEN_EXIT_YD, RWK_OPEN_OUTLINE, RWK_OPEN_X, RWK_OPEN_YD, rwk_cover_screws, rwk_deck_outlines
from tbs_constants import WALKWAY_DECK_BEVEL, EP_FACE_YD, WALKWAY_REINF_H_TALL, WALKWAY_REINF_T_WIDE, WALKWAY_REINF_Z0, walkway_head_shims, behind_folded_door
from tbs_constants import WALKWAY_NEAR_WIDE_EAR, WALKWAY_LEFT_TAB_EAR, WALKWAY_LEFT_TAB_YD_L, WALKWAY_LEFT_TAB_YD_R
from tbs_constants import FLOOR_PLATE_MEMBER_X, LEFT_WK_CANT_RIB, LEFT_WK_CANT_RIB_SNIPE, LEFT_WK_CANT_RIB_TIP_H, RWK_CLEAT_CX, RWK_CLEAT_EXT_W, RWK_CLEAT_X, RWK_CLEAT_WALL_BOLTS, FP_BR_PLATE_WALL_BOLTS, M12_CLR_D, BA_D, C_LEN, C_WID, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_W, PROC_TRAY_D, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, PROC_TRAY_RIM, WALKWAY_W, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_GRP_PANEL_L, WALKWAY_GRATE_CLIP_N, WALKWAY_BRACKET_H, WALKWAY_BRACKET_UPPER_BOLT_Z, WALKWAY_BRACKET_T, WALKWAY_BRACKET_XS, WALKWAY_BRACKET_SPAN, CONTAINER_CORR_PITCH, walkway_end_seats, WALKWAY_END_SEAT_W, WALKWAY_END_SEAT_L, EVAP_STOW_L, EVAP_STOW_W, WALKWAY_REINF_W, WALKWAY_REINF_H, WALKWAY_REINF_T, WALKWAY_GUSSET_REACH, WALKWAY_BRACKET_BOLT_DX, WALKWAY_BRACKET_BOLT_Z_LO, WALKWAY_BRACKET_ARM_H, PIVOT_X, PIVOT_YD, SWING_LOCK_DEG, PANEL_CUT_YD, IBC_COL_X, IBC_W, CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR, IBC_FRAME_RHS, RAIL_X_L, RAIL_X_R, SPRAY_BAR_SLIT_X, WALKWAY_BRACKET_ARM_Z0, WALKWAY_NEAR_YD, WALKWAY_FAR_YD, WALKWAY_LEFT_X, WALKWAY_RIGHT_X, WALKWAY_RIGHT_W, RWK_X_L, RWK_X_R, RWK_X_UP, RWK_BEARER_W, RWK_GRATE_SLOT_X, RWK_GRATE_SLOT_YDS, NEAR_GRATE_HOLES, PROC_OPEN_X_L, PROC_OPEN_X_R, PROC_OPEN_YD_N, PROC_OPEN_YD_F, PROC_OPEN_AREA, PANEL_FLOOR_GAP, LEFT_WK_CANT_LEG_X, LEFT_WK_CANT_LEG_YDS, LEFT_WK_CANT_POST, LEFT_WK_CANT_FOOT, LEFT_WK_CANT_FOOT_X0, LEFT_WK_CANT_FOOT_BOLT_N, LEFT_WK_CANT_FOOT_BOLT_DX, LEFT_WK_CANT_FOOT_BOLT_DY, FLOOR_PLATE_T, LEFT_WK_CANT_ARM_Z0, LEFT_WK_CANT_ARM_W, LEFT_WK_CANT_ARM_W_WIDE, LEFT_WK_CANT_STD_REACH, LEFT_WK_CANT_WIDE_REACH, WALKWAY_NEAR_WIDE_W, WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R, WALKWAY_WIDE_BRACKET_T, WALKWAY_WIDE_BRACKET_H, WALKWAY_GRATE_WALL_GAP, WALKWAY_LR_GRATE_L, WALKWAY_ARM_REACH, WALKWAY_ARM_REACH_WIDE, WALKWAY_MUSLIN_NOTCH_DX, WALKWAY_MUSLIN_NOTCH_DY, WALKWAY_MUSLIN_NOTCH_YD0, WALKWAY_MUSLIN_NOTCH_L_X0, WALKWAY_MUSLIN_NOTCH_R_X0, SPRAY_BAR_SLIT_W, EP_X, EP_W, BA_X, BA_W, EVAP_STOW_X, EVAP_STOW_YD, DIAGRAMS_DIR
from tbs_constants import SOLAR_N, SOLAR_PANEL_L, SOLAR_PANEL_W, SOLAR_PANEL_T, SOLAR_STOW_X0, SOLAR_STOW_FOAM, SOLAR_REST_FACE_YD, SOLAR_REST_RAIL_T, SOLAR_REST_RAIL_OVER, SOLAR_REST_LOW_X0, EVAP_WEIGHT_KG
from tbs_constants import WALKWAY_JOINT_CLIP_X, WALKWAY_JOINT_CLIP_YDS_STD, WALKWAY_JOINT_CLIP_YDS_WIDE, walkway_clip_points, walkway_film_clips, WALKWAY_TRANSITION_PLATE_W, WALKWAY_TRANSITION_PLATE_T, SPRAY_BAR_BEAM_W, IBC_WH_BOLT_L, WALL_BOLT_HEAD_SHIMS
from tbs_constants import CONTAINER_FLOOR_PLY_T, FLOOR_RELIEF_D, FLOOR_RELIEF_DEPTH, FLOOR_BOLT_L, M12_D
from tbs_constants import WALKWAY_BRACKET_BOLT_Z_LO_WIDE, WALKWAY_NEAR_LIFTOUT_X_R, RAIL_OFF_BOT, RWK_UP_YDS, RWK_ARM_W
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_CL, C_DIM, C_STEEL
from tbs_constants import tray_rim_top_z, spray_beam_top_z, PROC_TRAY_SLOPE, CONTAINER_CORRUGATION_DEPTH, CONTAINER_WALL_SHEET_T, WALL_SLEEVE_OD, WALL_SLEEVE_ID, WALL_SLEEVE_L
from tbs_constants import RWK_CRANK_DX, SWING_LOCK_DEG, LEFT_WK_CANT_LEG_X, LEFT_WK_CANT_LEG_YDS, LEFT_WK_CANT_STD_REACH, LEFT_WK_CANT_WIDE_REACH, WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R, WALKWAY_H, WALKWAY_GRATE_T
from tbs_constants import RWK_CRANK_N0, RWK_CRANK_N1, RWK_CRANK_Y1, RWK_ARM_BOT, RWK_ARM_TOP, RWK_ARM_W, RWK_GRATE_SLOT_X, RWK_GRATE_SLOT_YDS
from tbs_constants import FP_BR_SEAT_DX, FP_BR_SEAT_W, FP_RAIL_LINE_X_R, FP_BR_PLATE_W, FP_CORNER_SEAT_PLATE_W, WALKWAY_BRACKET_ARM_W, WALKWAY_BRACKET_ARM_W_WIDE
from tbs_constants import tray_floor_z, SPRAY_BAR_BEAM_BOT_RISE
from tbs_constants import RWK_SHELF_T, RWK_LOCK_TOP_L, RWK_LOCK_YD_CLEAT, RWK_LOCK_TAIL
from tbs_constants import (WALKWAY_CLIP_SCREW_D, WALKWAY_CLIP_SCREW_L, WALKWAY_CLIP_CROWN_T, WALKWAY_CLIP_RIVNUT_FLANGE_D,
                           WALKWAY_CLIP_RIVNUT_FLANGE_T, WALKWAY_CLIP_RIVNUT_BODY_D, WALKWAY_CLIP_RIVNUT_L, WALKWAY_CLIP_RIVNUT_DRILL,
                           CONTAINER_CORR_CREST, CONTAINER_CORR_PITCH,
                           WALKWAY_WW4_STITCH_L, WALKWAY_WW4_STITCHES, WALKWAY_REINF_PAIR_W, WALKWAY_BRACKET_PLATE_W, WALKWAY_BRACKET_PLATE_W_WIDE,
                           PROC_TRAY_GUTTER_W, PROC_TRAY_GUTTER_W_END, PROC_TRAY_GUTTER_Z_CENTER, tray_gutter_w,
                           PROC_TRAY_GUTTER_Z_END, PROC_TRAY_DRAIN_X, tray_gutter_floor_z, spray_beam_bot_z,
                           RWK_CRANK_DEG, RWK_CRANK_MITER_DEG, rwk_crank_corners, WALKWAY_BRACKET_ARM_T,
                           PROC_TRAY_FLOOR_Z_LOW, SPRAY_BAR_BEAM_H)
from walkway_load import weld_rows, crank_pieces, arm_sfs
from tbs_constants import (PIVOT_POST_OD, SPRAY_BAR_TRAY_FLOOR, PROC_TRAY_X_L, WALKWAY_W, WALKWAY_NEAR_WIDE_W, WALKWAY_GRATE_T,
                           WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R, LEFT_WK_CANT_ARM_W, LEFT_WK_CANT_ARM_W_WIDE,
                           WALKWAY_BRACKET_ARM_W, WALKWAY_BRACKET_ARM_W_WIDE, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T,
                           RWK_BEARER_W, RWK_ARM_W, RWK_AH, RWK_GRATE_Z)
ARM_SF = arm_sfs()
ARM_TUBE = fmt_tube(WALKWAY_BRACKET_ARM_W, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)            # 2×1×0.120in
ARM_TUBE_WIDE = fmt_tube(WALKWAY_BRACKET_ARM_W_WIDE, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)  # 3×1×0.120in
LEG_TUBE = fmt_tube(LEFT_WK_CANT_ARM_W, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)
LEG_TUBE_WIDE = fmt_tube(LEFT_WK_CANT_ARM_W_WIDE, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_T, mm=False)    # 4×1×0.120in
RWK_TUBE = fmt_tube(RWK_BEARER_W, RWK_AH, WALKWAY_BRACKET_ARM_T, mm=False)
RWK_BAR = f"{fmt_in(RWK_ARM_W)[:-2]}×{fmt_in(RWK_AH)}"

_SOFFIT_RIM_MIN = WALKWAY_BRACKET_ARM_Z0 - tray_rim_top_z(0, PROC_TRAY_YD_FAR)
_SOFFIT_BEAM_MIN = WALKWAY_BRACKET_ARM_Z0 - spray_beam_top_z(0, PROC_TRAY_YD_FAR)
# The floor-leg brackets: the tray floor rises toward the far rim, so the highest-Yd bracket is their worst case.
_LEG_WORST_YD = max(LEFT_WK_CANT_LEG_YDS)
_SOFFIT_BEAM_LEG = LEFT_WK_CANT_ARM_Z0 - spray_beam_top_z(0, _LEG_WORST_YD)
_SOFFIT_RIM_LEG = LEFT_WK_CANT_ARM_Z0 - tray_rim_top_z(0, _LEG_WORST_YD)

_WW = {mark: leg for mark, _joint, leg, _basis in weld_rows()}   # weld mark → leg size (walkway-report §10.2)
_WW4_NOTE = (f"Centered on the bolt valley, the {fmt_mm(WALKWAY_REINF_W)} plate ({fmt_mm(CONTAINER_CORR_PITCH)} pitch +"
             f" {fmt_mm(CONTAINER_CORR_CREST)} crest) spans both neighboring outer crest flats in full; stitch-weld it to each"
             f" (WW4, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)}, top + bottom edge). Where two neighboring brackets"
             f" land one pitch apart, cut their plates as one. CONFIRM THE PROFILE ON THE REAL WALL.")
_CLIP_NOTE = (f"Clips (WF5): Type M saddle clip, 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} into an"
              f" M{WALKWAY_CLIP_SCREW_D} rivet nut (Ø{WALKWAY_CLIP_RIVNUT_DRILL} drill) in the arm top wall.")

# WF1/WF2/WF3 M12 wall-bolt stack, from the purchased parts' datasheets (eng-specs/):
M12_BOLT_L = IBC_WH_BOLT_L   # M12×75 91280A734 Gr 8.8, the one wall-bolt length — length under the head
from tbs_constants import (M12_HEAD_H as M12_HEAD_K, M12_HEAD_AF as M12_HEX_AF, M12_NUT_H as M12_NUT_M,
                           M12_WASHER_OD, M12_WASHER_T, M12_SPLIT_OD, M12_SPLIT_T)

# Right-walkway corner hardware thicknesses, as generate_walkway_model builds them.
RWK_CLEAT_T = WALKWAY_BRACKET_T          # wall-cleat back/ext plate (the 3D's bt)
FP_COMBINED_PLATE_T = WALKWAY_WIDE_BRACKET_T   # combined corner plate (the 3D's pt)
RWK_CLEAT_W = RWK_CLEAT_X[1] - RWK_CLEAT_X[0]   # inside plate + shelf, cut at the inner beam's face
RWK_SHELF_D = 55                         # cleat shelf / combined-plate beam seat projection off the wall (Yd)
RWK_CLEAT_BOLT_LO = RWK_ARM_BOT - RWK_SHELF_T - 30   # lower wall bolt, 30mm under the shelf (the 3D's bolt_lo)
RWK_CLEAT_EDGE = 18                      # plate edge past each wall bolt (≥1.5·D)
RWK_CLEAT_Z0 = RWK_CLEAT_BOLT_LO - RWK_CLEAT_EDGE
RWK_CLEAT_Z1 = WALKWAY_BRACKET_UPPER_BOLT_Z + RWK_CLEAT_EDGE
# Right-walkway long beams as built (generate_walkway_model.right_walkway_cantilever): the inner beam butts the
# cleat plates, each outer run runs from the combined plate to its cantilever arm.
RWK_INNER_YD = (RWK_CLEAT_T, C_WID - RWK_CLEAT_T)
RWK_OUTER_RUNS = ((FP_COMBINED_PLATE_T, RWK_UP_YDS[0] + RWK_ARM_W), (RWK_UP_YDS[1], C_WID - FP_COMBINED_PLATE_T))
RWK_END_BEAM_YDS = (0, C_WID - WALKWAY_GRATE_WALL_GAP - RWK_BEARER_W)

# ── Palette (C_OUT/C_CL/C_DIM/C_STEEL from tbs_constants) ───────────────────────
C_BOLT  = "#505058"     # bolt/TEK heads + shanks (module default; some sheets re-bind it locally)
C_GRATE = "#A0A0A8"
C_FRAME = "#808890"
C_TRAY  = "#A0B0A0"
C_FLOOR = "#E0DDD8"
C_REINF = "#C08040"   # exterior reinforcing plate (as the Sheet 2 / 7 sections draw it)
C_BRKT  = C_STEEL     # bracket fill — unified to the project-standard steel tone (lighter, matches sheet6 + the IBC/film-plane/hingepanel sheets; the darker #707888 was a readability outlier, 2026-08-18)

bbox = dict(boxstyle="round,pad=0.3", fc="white", ec="none", pad=1.5, alpha=0.85)


def _wall_bolt_stack(ax, bz, reinf_yd, plate_t, corr_depth, wall_t, shims=WALL_BOLT_HEAD_SHIMS):
    """One M12 wall through-bolt in section (Yd–Z, wall interior face at Yd0): hex head + flat washer + the shim washers
    on the exterior reinforcing plate, crush sleeve across the corrugation hollow, then the bracket plate, flat washer,
    split lock washer and plain nut on the inside; the shank runs its full purchased length from under the head.
    Returns (head outer face Yd, nut outer face Yd, shank end Yd)."""
    hw = M12_HEX_AF / 2
    head_face = reinf_yd - (1 + shims) * M12_WASHER_T
    ax.add_patch(Rectangle((head_face - M12_HEAD_K, bz - hw), M12_HEAD_K, M12_HEX_AF,
                           fc=C_BOLT, ec=C_OUT, lw=1.0, zorder=11))
    ax.add_patch(Rectangle((head_face, bz - M12_WASHER_OD / 2), (1 + shims) * M12_WASHER_T, M12_WASHER_OD,
                           fc="#909098", ec=C_OUT, lw=0.6, zorder=11))
    ax.add_patch(Rectangle((-corr_depth, bz - WALL_SLEEVE_OD / 2), corr_depth - wall_t, WALL_SLEEVE_OD,
                           fc="#D0D0D8", ec=C_OUT, lw=0.8, zorder=9))
    shank_end = head_face + M12_BOLT_L
    ax.add_patch(Rectangle((head_face, bz - M12_CLR_D / 2 + 0.75), M12_BOLT_L, M12_CLR_D - 1.5,
                           fc=C_BOLT, ec=C_OUT, lw=0.7, zorder=10))
    y = plate_t
    for t, d, fc in ((M12_WASHER_T, M12_WASHER_OD, "#909098"), (M12_SPLIT_T, M12_SPLIT_OD, "#707078")):
        ax.add_patch(Rectangle((y, bz - d / 2), t, d, fc=fc, ec=C_OUT, lw=0.6, zorder=11))
        y += t
    ax.add_patch(Rectangle((y, bz - hw), M12_NUT_M, M12_HEX_AF, fc=C_BOLT, ec=C_OUT, lw=1.0, zorder=11))
    return head_face - M12_HEAD_K, y + M12_NUT_M, shank_end


def _tray_pan(ax, rim_h, h1, floor_at, wall_t, pan_t, gutter=None):
    """Section through the RAISED processing-tray pan: the support under it (hatched, Z0 → pan underside),
    the pan floor (top = floor_at(h), i.e. tray_floor_z), and the rim wall [rim_h, rim_h + wall_t] standing
    PROC_TRAY_RIM above the floor (the rigid pan's rim rides the sloped floor). `gutter` = (width, floor Z): the
    near-rim gutter recessed inboard of the rim (a section across the near rim). Returns (floor Z at the rim,
    rim-top Z)."""
    h0 = rim_h + wall_t
    hg = h0 + (gutter[0] if gutter else 0)
    hs = np.linspace(hg, h1, 24)
    top = [floor_at(h) for h in hs]
    if gutter:
        hs = np.concatenate([[h0, hg], hs])
        top = [gutter[1], gutter[1]] + top
    top = np.array(top)
    sup = [(rim_h, 0)] + [(rim_h, top[0] - pan_t)] + list(zip(hs, top - pan_t)) + [(hs[-1], 0)]
    ax.add_patch(Polygon(sup, closed=True, fc="#E6E0D2", ec=C_OUT, lw=0.4, hatch="xx", zorder=3))
    ax.add_patch(Polygon(list(zip(hs, top)) + list(zip(hs[::-1], top[::-1] - pan_t)), closed=True,
                         fc=C_TRAY, ec=C_OUT, lw=0.6, zorder=4))
    fz = floor_at(rim_h)
    ax.add_patch(Rectangle((rim_h, top[0] - pan_t), wall_t, fz + PROC_TRAY_RIM - (top[0] - pan_t),
                           fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=4))
    return fz, fz + PROC_TRAY_RIM


def _grate_clip(ax, x, grate_top, sup_top, solid=False):
    """WF5 hold-down in section: the saddle clip's crown on the grate top, the zinc 8.8 M6 screw down between the bars and
    the M6 rivet nut in the support tube's top wall (`solid` = tapped straight into a solid bar, no rivet nut)."""
    ct, sd = WALKWAY_CLIP_CROWN_T, WALKWAY_CLIP_SCREW_D
    crown_w = 4 * sd
    head_d, head_h = 1.7 * sd, 0.6 * sd
    ax.add_patch(Rectangle((x - crown_w / 2, grate_top), crown_w, ct, fc="#606878", ec=C_OUT, lw=0.8, zorder=12))
    ax.add_patch(Rectangle((x - head_d / 2, grate_top + ct), head_d, head_h, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=12))
    tip = grate_top + ct - WALKWAY_CLIP_SCREW_L
    if not solid:
        fd, ftk = WALKWAY_CLIP_RIVNUT_FLANGE_D, WALKWAY_CLIP_RIVNUT_FLANGE_T
        bd = WALKWAY_CLIP_RIVNUT_BODY_D
        ax.add_patch(Rectangle((x - fd / 2, sup_top), fd, ftk, fc="#C8B040", ec=C_OUT, lw=0.6, zorder=12))
        ax.add_patch(Rectangle((x - bd / 2, sup_top - (WALKWAY_CLIP_RIVNUT_L - ftk)), bd, WALKWAY_CLIP_RIVNUT_L - ftk,
                               fc="#C8B040", ec=C_OUT, lw=0.6, zorder=12))
    ax.add_patch(Rectangle((x - sd / 2, tip), sd, grate_top + ct - tip, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=13))
    return tip

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Plan View of Walkway Layout
#
# Top-down view showing all 4 walkway sections with bracket positions.
# Horizontal = X (container long axis)
# Vertical   = Yd (container width)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():

    BRKT_MARK_W = 30   # bracket marker width in plan view (mm, visual)
    BRKT_MARK_D = 20   # bracket marker depth in plan view (mm, visual)

    # ── Figure ───────────────────────────────────────────────────────────────
    PAD_X = 300
    PAD_Y_BOT = 1650  # extra room below for notes + title block (notes drop clear of the plan)
    PAD_Y_TOP = 300
    fig, ax = plt.subplots(figsize=(18, 14))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(-PAD_X, C_LEN + PAD_X)
    ax.set_ylim(-PAD_Y_BOT, C_WID + PAD_Y_TOP)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container outline ────────────────────────────────────────────────────
    ax.add_patch(Rectangle((0, 0), C_LEN, C_WID,
                            fc="#F8F8F8", ec=C_OUT, lw=2.0, zorder=1))
    # Wall labels
    ax.text(C_LEN / 2, -40, "PINHOLE WALL",
            ha="center", va="top", fontsize=6, color=C_DIM, **FONT, zorder=15)
    ax.text(C_LEN / 2, C_WID + 40, f"FAR WALL",
            ha="center", va="bottom", fontsize=6, color=C_DIM, **FONT, zorder=15)
    ax.text(-40, C_WID / 2, "CARGO DOOR END",
            ha="right", va="center", fontsize=6, color=C_DIM,
            **FONT, zorder=15, rotation=90)
    ax.text(C_LEN + 40, C_WID / 2, f"FAR END",
            ha="left", va="center", fontsize=6, color=C_DIM,
            **FONT, zorder=15, rotation=90)

    # ── Processing tray (light fill) ─────────────────────────────────────────
    ax.add_patch(Rectangle((PROC_TRAY_X_L, PROC_TRAY_YD_NEAR),
                            PROC_TRAY_W, PROC_TRAY_D,
                            fc="#E8F0FF", ec=C_DIM, lw=1.0, ls="--",
                            alpha=0.3, zorder=2))
    ax.text((PROC_TRAY_X_L + PROC_TRAY_X_R) / 2,
            (PROC_TRAY_YD_NEAR + PROC_TRAY_YD_FAR) / 1.75,
            f"PROCESSING TRAY\n{PROC_TRAY_W}\u00d7{fmt_mm(PROC_TRAY_D)}",
            ha="center", va="center", fontsize=8, color=C_DIM,
            alpha=0.4, **FONT, zorder=3)

    # ── Draw walkway sections ────────────────────────────────────────────────
    # Left corners: BUTT JOINT — near/far walkways start at X=LXR (= LEFT_WK_CANT_STD_REACH)
    # so they clear the panel swing sweep at the door end.
    # Right corners: BUTT JOINT — near/far end at the right walkway's inner edge (X=WALKWAY_RIGHT_X).
    C_WK = "#D0C8B8"
    WK_ALPHA = 0.3   # grating hatch at half the old alpha (0.6) — keeps the plan readable
    W = WALKWAY_W

    LX  = WALKWAY_LEFT_X;   LXR = LX + W
    RX  = WALKWAY_RIGHT_X;  RXR = RX + WALKWAY_RIGHT_W   # right walkway inner/outer edges
    NY  = WALKWAY_NEAR_YD;  NYI = NY + W
    FY  = WALKWAY_FAR_YD;   FYO = FY + W
    G   = WALKWAY_GRATE_WALL_GAP                # every grate wall edge stands off the wall plates
    GN, GF = NY + G, FYO - G                    # grate wall edges (near / far)
    TL  = PROC_TRAY_X_L;   TR = TL + PROC_TRAY_W

    # Near walkway: L-shaped polygon with bump-out aligned to transition brackets
    near_len = RX - LXR   # near/far walkway length (left butt joint → right walkway inner edge)
    WXL = WALKWAY_NEAR_WIDE_X_L
    WXR = WALKWAY_NEAR_WIDE_X_R
    WW  = WALKWAY_NEAR_WIDE_W    # 500
    # Snap bump-out edges to actual bracket positions (ribs)
    _wide_brkt = [bx for bx in WALKWAY_BRACKET_XS if WXL <= bx <= WXR]
    WXL_B = _wide_brkt[0]  if _wide_brkt else WXL  # first widened bracket
    WXR_B = _wide_brkt[-1] if _wide_brkt else WXR  # last widened bracket
    E = WALKWAY_NEAR_WIDE_EAR                   # the widened piece's outer band covers each transition arm
    near_verts = [
        (LXR, GN), (RX, GN), (RX, GN + W),
        (WXR_B + E, GN + W), (WXR_B + E, GN + WW), (WXL_B - E, GN + WW), (WXL_B - E, GN + W),
        (LXR, GN + W),
    ]
    walkway_polys = [
        ("NEAR",  near_verts, LXR, GN, near_len, W, True),
        ("FAR",   [(LXR, GF), (RX, GF), (RX, GF - W), (LXR, GF - W)],
         LXR, GF - W, near_len, W, True),
        ("LEFT",  [(LX, GN), (LX, GF), (LXR, GF), (LXR, GN)],
         LX, GN, W, WALKWAY_LR_GRATE_L, False),
        ("RIGHT", [(RX, GN), (RX, GF), (RXR, GF), (RXR, GN)],
         RX, GN, WALKWAY_RIGHT_W, WALKWAY_LR_GRATE_L, False),
    ]

    for name, verts, wx, wy, ww, wh, is_x_axis in walkway_polys:
        # Walkway fill — polygon
        ax.add_patch(Polygon(verts, closed=True,
                             fc=C_WK, ec=C_OUT, lw=1.0, hatch="xx",
                             alpha=WK_ALPHA, zorder=4))

        # Wall bracket positions — small rectangles at wall edge
        if is_x_axis:
            # Near/far walkways: brackets along the long wall (Yd=0 or Yd=C_WID)
            for bx in WALKWAY_BRACKET_XS:
                is_wide = (name == "NEAR"
                           and WXL <= bx <= WXR)
                bfc = "#CC6644" if is_wide else C_BRKT
                blw = 1.2 if is_wide else 0.6
                if name == "NEAR":
                    ax.add_patch(Rectangle((bx - BRKT_MARK_W / 2, NY),
                                 BRKT_MARK_W, BRKT_MARK_D,
                                 fc=bfc, ec=C_OUT, lw=blw, zorder=6))
                else:
                    ax.add_patch(Rectangle((bx - BRKT_MARK_W / 2, FYO - BRKT_MARK_D),
                                 BRKT_MARK_W, BRKT_MARK_D,
                                 fc=bfc, ec=C_OUT, lw=blw, zorder=6))
        elif name == "RIGHT":
            # Right walkway: cantilever rectangle (rev 12) — show the 2 center
            # arms cantilevering off the IBC corridor uprights toward the long
            # beams, with half-lap marks where they cross.
            arm_w = 40
            arm_yds = [CORRIDOR_YD_NEAR + IBC_FRAME_RHS / 2,
                       CORRIDOR_YD_FAR - IBC_FRAME_RHS / 2]
            for ay in arm_yds:
                ax.add_patch(Rectangle((RX, ay - arm_w / 2),
                             (RXR - RX) + 70, arm_w,
                             fc="#9098A0", ec=C_OUT, lw=0.8, zorder=8, alpha=0.85))
                for bx in [RX, RXR - arm_w]:
                    ax.add_patch(Rectangle((bx, ay - arm_w / 2), arm_w, arm_w,
                                 fc="none", ec=C_OUT, lw=0.7, ls=(0, (2, 1.5)), zorder=9))
        # LEFT walkway: NO brackets — removable lift-out section

        # Section label
        cx = wx + ww * 0.55
        cy = wy + wh * 0.5
        rot = 0 if is_x_axis else 90
        length = ww if is_x_axis else wh
        if name == "LEFT":
            lbl = f"LEFT WALKWAY\n{fmt_num(length)}\u00d7{fmt_mm(WALKWAY_W)}\nREMOVABLE LIFT-OUT"
        elif name == "RIGHT":
            lbl = f"RIGHT WALKWAY\n{fmt_num(length)}\u00d7{fmt_mm(WALKWAY_RIGHT_W)}\nCANTILEVER"
        elif name == "NEAR":
            lbl = f"NEAR WALKWAY\n{fmt_num(length)}\u00d7{fmt_mm(WALKWAY_W)}\n(WIDENED TO {fmt_mm(WALKWAY_NEAR_WIDE_W)}\nAT EP/BATT ZONE)"
        else:
            lbl = f"{name} WALKWAY\n{fmt_num(length)}\u00d7{fmt_mm(WALKWAY_W)}"
        ax.text(cx, cy, lbl,
                ha="center", va="center", fontsize=6, color=C_OUT,
                bbox=bbox,
                fontweight="bold", **FONT, zorder=9, rotation=rot)

    # ── Left walkway — removable section marking ──────────────────────────────
    # The left walkway (X 280–580, full Yd depth) is a LIFT-OUT section so the
    # light-trap (cargo panel + drum) can swing ~56° about the pivot for transport.
    # It stays installed for camera operation.
    # Mark it with a dashed orange outline to indicate removable status.
    C_REMOVABLE = "#C06000"   # orange for removable section
    ax.add_patch(Rectangle((LX, GN), W, GF - GN,
                            fc="none", ec=C_REMOVABLE, lw=2.0, ls=(0, (8, 4)),
                            zorder=13))
    # Leader from left walkway center pointing left (clear of panel swing sweep)
    leader(ax, LX, (NY + FYO) / 2,
           LX - 540, (NY + FYO) / 2 + 300,
           f"LEFT WALKWAY\nLIFT-OUT SECTION\n"
           f"REMOVE FOR TRANSPORT\n(panel + drum swing\n{SWING_LOCK_DEG}° about the pivot)",
           color=C_REMOVABLE, fs=5.5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Muslin-drop notches (rev 2026-07-23) ──────────────────────────────────
    # 150(X)×100(Yd) grate notch at the FAR corner of the LEFT + RIGHT walkways where the
    # far walkway butt-joins — the exposed muslin slides from the image plane down into the tray.
    _DX, _DY, _NY0 = WALKWAY_MUSLIN_NOTCH_DX, WALKWAY_MUSLIN_NOTCH_DY, WALKWAY_MUSLIN_NOTCH_YD0
    for _nx0 in (WALKWAY_MUSLIN_NOTCH_L_X0, WALKWAY_MUSLIN_NOTCH_R_X0):
        ax.add_patch(Rectangle((_nx0, _NY0), _DX, _DY, fc="white", ec="none", zorder=14))
        ax.add_patch(Rectangle((_nx0, _NY0), _DX, _DY, fc="none", ec="#B00020",
                               lw=1.6, ls=(0, (4, 2)), zorder=15))
    leader(ax, WALKWAY_MUSLIN_NOTCH_R_X0 + _DX / 2, _NY0 + _DY / 2,
           WALKWAY_MUSLIN_NOTCH_R_X0 + 780, _NY0 - 260,
           f"MUSLIN-DROP NOTCH ({_DX}\u00d7{fmt_mm(_DY)})\ntray-facing edge, L + R walkways —\nslide muslin from image plane into tray",
           color="#B00020", fs=5.0, ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Drum-exit punch-out ───────────────────────────────────────────────────
    # The left walkway deepens from 300mm to WALKWAY_LEFT_WIDE_W (600mm) in +X
    # over Yd WALKWAY_LEFT_WIDE_YD_L..R, giving a landing where an operator steps
    # out of the light-trap drum, carried on the 3 extended floor-leg arms (Sheet 5).
    pX0 = LXR                                  # bump starts at the 470mm edge
    pW  = WALKWAY_LEFT_WIDE_W - W               # extra depth = 300mm (→ X=770)
    pY0 = WALKWAY_LEFT_TAB_YD_L                # the tab runs half an arm past the end extended arms
    pH  = WALKWAY_LEFT_TAB_YD_R - WALKWAY_LEFT_TAB_YD_L
    ax.add_patch(Rectangle((pX0, pY0), pW, pH,
                           fc=C_WK, ec=C_OUT, lw=1.0, hatch="xx",
                           alpha=WK_ALPHA, zorder=5))
    ax.add_patch(Rectangle((pX0, pY0), pW, pH,
                           fc="none", ec="#408040", lw=1.8, ls=(0, (5, 3)),
                           zorder=14))
    ax.text(pX0 + pW / 2, pY0 + pH / 2,
            f"DRUM-EXIT\nPUNCH-OUT\n{fmt_mm(WALKWAY_LEFT_WIDE_W)} DEEP",
            ha="center", va="center", fontsize=5.5, color="#204820",
            fontweight="bold", **FONT, zorder=15, bbox=bbox)
    leader(ax, pX0 + pW, pY0 + pH / 2,
           pX0 + pW + 480, pY0 + pH / 2 - 170,
           f"INTEGRAL TAB OF THE LEFT GRATE,\non the 3 extended floor-leg\narms to X{LEFT_WK_CANT_WIDE_REACH} (Sheet 5)",
           color="#408040", fs=5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Corner joints ────────────────────────────────────────────────────────
    # All corners are butt joints (same walkway width on all sides)
    # Right corners
    ax.plot([RX, RX], [GN, GN + W], color=C_OUT, lw=1.5, zorder=8)   # near-right butt
    ax.plot([RX, RX], [GF - W, GF], color=C_OUT, lw=1.5, zorder=8)   # far-right butt
    # Left corners
    ax.plot([LXR, LXR], [GN, GN + W], color=C_OUT, lw=1.5, zorder=8)   # near-left butt
    ax.plot([LXR, LXR], [GF - W, GF], color=C_OUT, lw=1.5, zorder=8)   # far-left butt

    # Label one butt joint (bottom-left)
    leader(ax, LXR, W / 2, LXR - 350, W / 2 - 350,
           f"BUTT JOINT AT X={LXR}\n(LEFT WALKWAY + NEAR DOOR-END\nBAND LIFT OUT FOR THE\nPANEL TRANSPORT SWING)",
           color=C_OUT, fs=6,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # \u2500\u2500 Near-deck panel butts + far-deck GRP seam (molded GRP max 3'\u00d710' = 3048mm) \u2500\u2500
    # The near deck is 3 panels: the door-end lift-out band, then widened / standard
    # butted on the two transition brackets. Every near panel is shorter than one GRP sheet; the
    # far deck is one run longer than a sheet, so it splices at ONE seam (dashed red).
    lift_x = WALKWAY_NEAR_LIFTOUT_X_R
    for bx in (WXL_B, WXR_B):
        ax.plot([bx, bx], [GN, GN + (WW if bx in (WXL_B, WXR_B) else W)], color=C_OUT, lw=1.2, zorder=8)
    ax.add_patch(Rectangle((LXR, GN), lift_x - LXR, W, fc="none", ec="#C06000", lw=2.0,
                           ls=(0, (8, 4)), zorder=13))
    GRP_MAX_LEN = 3048
    seam_x = max(bx for bx in WALKWAY_BRACKET_XS
                 if bx <= LXR + GRP_MAX_LEN)          # seam lands on the last bracket inside one sheet
    if near_len > GRP_MAX_LEN:
        ax.plot([seam_x, seam_x], [GF - W, GF], color="#B00020", lw=1.4, ls=(0, (4, 2)), zorder=8)
        leader(ax, seam_x, FY - 20, seam_x + 260, FY - 360,
               f"FAR-DECK GRP SEAM AT X={fmt_num(seam_x)}\n(one {fmt_mm(round(near_len))} run > the 3'\u00d710'\nsheet; seam lands on a bracket)",
               color="#B00020", fs=5.5, ha="center", va="center",
               arrow_style="-|>", font=FONT)

    # Label right walkway cantilever detail
    hanger_lbl_x = RX + W / 2
    leader(ax, hanger_lbl_x + 120, W / 2 + 90,
           hanger_lbl_x + 650, W / 2 + 350,
           "CANTILEVER RECTANGLE\n(2 arms off the IBC uprights +\n"
           "combined corner plates — see Sheet 3)",
           color="#606068", fs=6,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Near walkway bump-out annotation ────────────────────────────────────
    bump_cx = (WXL + WXR) / 2
    bump_cy = GN + (W + WW) / 2
    ax.text(bump_cx, bump_cy, f"WIDENED TO {fmt_mm(WW)}\n(EP + BATTERY ZONE)",
            ha="center", va="center", fontsize=5.5, color=C_OUT,
            backgroundcolor="#FFFFFF", bbox=bbox, fontweight="bold", **FONT, zorder=9)
    draw_dim_v(ax, WXL - 40, GN, GN + WW,
               f"{fmt_mm(WW)}", fs=6, right=False, lbl_bg=True, font=FONT)
    # Dimension the ACTUAL drawn bump-out (snapped to the widened-bracket ribs WXL_B..WXR_B),
    # not the un-snapped nominal WXL..WXR — otherwise the extension lines and value (1114mm)
    # overshoot the deck edges that are really drawn.
    draw_dim_h(ax, WXL_B, WXR_B, GN + WW + 30,
               f"{fmt_mm(round((WXR_B - WXL_B)))} BUMP-OUT", fs=6, font=FONT)

    # EP + battery ghost outlines (wall-mounted equipment that drives bump-out)
    C_EQUIP_GHOST = "#808080"
    ax.add_patch(Rectangle((EP_X, NY), EP_W, 120,
                            fc="none", ec=C_EQUIP_GHOST, lw=1.0, ls="--",
                            alpha=0.6, zorder=5))
    ax.text(EP_X + EP_W / 2, 60, "EP", ha="center", va="center",
            fontsize=5, color=C_EQUIP_GHOST, **FONT, zorder=6, alpha=0.6)
    ax.add_patch(Rectangle((BA_X, NY + EP_FACE_YD), BA_W, BA_D,
                            fc="none", ec=C_EQUIP_GHOST, lw=1.0, ls="--",
                            alpha=0.6, zorder=5))
    ax.text(BA_X + BA_W / 2, 60, "BATT", ha="center", va="center",
            fontsize=5, color=C_EQUIP_GHOST, **FONT, bbox=bbox, zorder=6, alpha=0.6)

    # ── Spray bar slit in near & far walkways ──────────────────────────────────
    slit_cx = (PROC_OPEN_X_L + PROC_OPEN_X_R) // 2
    slit_w = SPRAY_BAR_SLIT_W
    C_SLIT = "#CC0000"
    tray_lip = PROC_TRAY_YD_NEAR  # Yd=80mm — slit stops at tray lip

    # Near walkway slit — extends from inner edge to tray lip only
    near_slit_inner = GN + (WW if WXL <= slit_cx <= WXR else W)
    ax.add_patch(Rectangle((slit_cx - slit_w / 2, tray_lip),
                 slit_w, near_slit_inner - tray_lip,
                 fc="#FF4444", ec=C_SLIT, lw=1.5, alpha=0.6, zorder=7))
    # Far walkway slit — extends from inner edge to tray lip only
    far_tray_lip = PROC_TRAY_YD_FAR
    ax.add_patch(Rectangle((slit_cx - slit_w / 2, GF - W),
                 slit_w, far_tray_lip - (GF - W),
                 fc="#FF4444", ec=C_SLIT, lw=1.5, alpha=0.6, zorder=7))

    leader(ax, slit_cx, NYI + 15,
           slit_cx + 500, NYI + 350,
           f"{fmt_mm(slit_w)} SLIT (NEAR + FAR)\nSPRAY BAR POLE PASSAGE\n(SEE SPRAY BAR ASSEMBLY)",
           color=C_SLIT, fs=5.5,
           ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── Evap cooler transport stowage (on near walkway) ───────────────────────
    C_EVAP_STOW = "#3DAA96"
    ax.add_patch(Rectangle((EVAP_STOW_X, EVAP_STOW_YD), EVAP_STOW_L, EVAP_STOW_W,
                            fc=C_EVAP_STOW, ec=C_OUT, lw=1.5, alpha=0.35, zorder=7))
    ax.text(EVAP_STOW_X + EVAP_STOW_L / 2, EVAP_STOW_YD + EVAP_STOW_W / 2,
            f"EVAP COOLER\nTRANSPORT\nSTOW\n{EVAP_STOW_L}×{fmt_mm(EVAP_STOW_W)}",
            ha="center", va="center", fontsize=4.5, color=C_OUT, bbox=bbox,
            fontweight="bold", **FONT, zorder=8)
    # Ratchet straps: across the cooler along X, each end to a wall bracket's arm
    for strap_y in (EVAP_STOW_YD + 100, EVAP_STOW_YD + EVAP_STOW_W - 100):
        ax.plot(WALKWAY_BRACKET_XS[1:3], [strap_y] * 2, color="#CC6600", lw=2.0, ls=(0, (3, 2)), alpha=0.7, zorder=8)
    ax.text(EVAP_STOW_X + EVAP_STOW_L + 110, EVAP_STOW_YD + EVAP_STOW_W / 2,
            "RATCHET\nSTRAPS (×2)\nTO BRACKET\nARMS",
            ha="left", va="center", fontsize=4.5, color="#CC6600",
            **FONT, bbox=bbox, zorder=8)

    # ── Solar panels transport stowage (on edge against the filter-skid rest rails) ──
    _sy0 = SOLAR_REST_FACE_YD
    _sd = SOLAR_N * SOLAR_PANEL_T + (SOLAR_N - 1) * SOLAR_STOW_FOAM
    ax.add_patch(Rectangle((SOLAR_STOW_X0, _sy0), SOLAR_PANEL_L, _sd, fc="#3A4A6A", ec=C_OUT, lw=1.2, alpha=0.6, zorder=7))
    ax.add_patch(Rectangle((SOLAR_REST_LOW_X0, _sy0 - SOLAR_REST_RAIL_T), SOLAR_STOW_X0 + SOLAR_PANEL_L + SOLAR_REST_RAIL_OVER - SOLAR_REST_LOW_X0,
                           SOLAR_REST_RAIL_T, fc="#E8D9B5", ec=C_OUT, lw=0.8, zorder=7))
    leader(ax, SOLAR_STOW_X0 + SOLAR_PANEL_L * 0.75, _sy0 + _sd, SOLAR_STOW_X0 + SOLAR_PANEL_L * 0.75, _sy0 + _sd + 820,
           f"SOLAR PANELS TRANSPORT STOW\n{SOLAR_N}× on edge {SOLAR_PANEL_L}×{fmt_mm(SOLAR_PANEL_W)},\nfoam between, against 2\nrest rails on the filter-skid ply",
           color=C_OUT, fs=4.8, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # ── Panel swing sweep (dashed red) ───────────────────────────────────────
    # rev10: the cargo panel + drum SWING ~56° about the Ø89 pivot (PIVOT_X, PIVOT_YD),
    # they no longer slide. The left walkway must lift out before the swing so the
    # swinging cage can transition the X=260 rail line / near-door deck. Shade the
    # sector swept by the SWINGING part's free edge (Yd=PANEL_CUT_YD — the fixed near
    # strip Yd0..180 does NOT swing) — the keep-clear transport zone.
    def _sw(x, y, deg):
        t = np.radians(deg); c, s = np.cos(t), np.sin(t)
        return (PIVOT_X + (x - PIVOT_X) * c - (y - PIVOT_YD) * s,
                PIVOT_YD + (x - PIVOT_X) * s + (y - PIVOT_YD) * c)
    sweep_arc = [_sw(0, PANEL_CUT_YD, d) for d in np.linspace(0, SWING_LOCK_DEG, 28)]
    ax.add_patch(Polygon([(PIVOT_X, PIVOT_YD)] + sweep_arc, closed=True,
                         fc="#FF0000", ec="#CC0000", lw=1.2, ls=(0, (4, 3)),
                         alpha=0.06, zorder=3))
    ax.plot([p[0] for p in sweep_arc], [p[1] for p in sweep_arc],
            color="#CC0000", lw=1.2, ls=(0, (4, 3)), zorder=5)
    ax.add_patch(Circle((PIVOT_X, PIVOT_YD), 48, fc="#CC0000", ec=C_OUT,
                        lw=1.0, zorder=6))
    ax.text(PIVOT_X + 90, PIVOT_YD, fmt_in(PIVOT_POST_OD) + " PIVOT", ha="left", va="center",
            fontsize=5.5, color="#CC0000", **FONT, bbox=bbox, zorder=8)
    _mid = sweep_arc[int(len(sweep_arc) * 0.55)]
    ax.text(_mid[0] + 750, _mid[1] + 350,
            f"PANEL SWING SWEEP {fmt_num(SWING_LOCK_DEG)}\u00b0\n(keep clear \u2014 left walkway lifts out)",
            ha="center", va="center", fontsize=6, color="#CC0000",
            fontweight="bold", **FONT, zorder=15, alpha=0.85,
            backgroundcolor="#FFFFFF")

    # ── Open processing area outline ─────────────────────────────────────────
    open_w = PROC_OPEN_X_R - PROC_OPEN_X_L
    open_h = PROC_OPEN_YD_F - PROC_OPEN_YD_N
    ax.add_patch(Rectangle((PROC_OPEN_X_L, PROC_OPEN_YD_N),
                            open_w, open_h,
                            fc="none", ec="#208020", lw=1.5, ls=(0, (6, 3)),
                            zorder=5))
    ax.text(PROC_OPEN_X_L + open_w / 2, PROC_OPEN_YD_N + open_h / 2.25,
            f"OPEN PROCESSING AREA\n{open_w}\u00d7{fmt_mm(open_h)} = {PROC_OPEN_AREA:.1f} m\u00b2",
            ha="center", va="center", fontsize=7, color="#208020",
            **FONT, zorder=5, alpha=0.6)

    # ── Left walkway support — FLOOR-LEG CANTILEVER brackets (plan) ──
    C_SUPPORT = "#D08020"   # orange for support elements
    leg_x = LEFT_WK_CANT_LEG_X                 # 250 (bare floor, outside tray)
    arm_x0 = leg_x + LEFT_WK_CANT_POST / 2     # 275
    leg_sz = 24
    for cy in LEFT_WK_CANT_LEG_YDS:
        wide_b = WALKWAY_LEFT_WIDE_YD_L <= cy <= WALKWAY_LEFT_WIDE_YD_R
        reach = LEFT_WK_CANT_WIDE_REACH if wide_b else LEFT_WK_CANT_STD_REACH
        aw = 16 if wide_b else 10
        # cantilever arm to the grate inner edge (X580) / punch-out (X880)
        ax.add_patch(Rectangle((arm_x0, cy - aw / 2), reach - arm_x0, aw,
                     fc=C_SUPPORT, ec=C_OUT, lw=0.6, alpha=0.7, zorder=8))
        # foot/post marker on the floor
        ax.add_patch(Rectangle((leg_x - leg_sz / 2, cy - leg_sz / 2), leg_sz, leg_sz,
                     fc=C_SUPPORT, ec=C_OUT, lw=0.8, zorder=9))
    leader(ax, leg_x, LEFT_WK_CANT_LEG_YDS[0] + leg_sz / 2 + 5,
           leg_x - 510, LEFT_WK_CANT_LEG_YDS[0] + 180,
           f"FLOOR-LEG CANTILEVER\nBRACKETS (x{len(LEFT_WK_CANT_LEG_YDS)}) on\nTHE FLOOR PLATE (X{LEFT_WK_CANT_LEG_X});\narms reach to X{LEFT_WK_CANT_STD_REACH}\n({sum(WALKWAY_LEFT_WIDE_YD_L <= y <= WALKWAY_LEFT_WIDE_YD_R for y in LEFT_WK_CANT_LEG_YDS)} extend to X{LEFT_WK_CANT_WIDE_REACH})",
           color=C_SUPPORT, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Dimension lines ──────────────────────────────────────────────────────
    # Walkway width dimension (near walkway)
    draw_dim_v(ax, PROC_TRAY_X_L - 140, GN, GN + WALKWAY_W,
               f"{fmt_mm(WALKWAY_W)}", fs=6, right=False, font=FONT)

    for _key, sx0, sy0 in walkway_end_seats():
        ax.add_patch(Rectangle((sx0, sy0), WALKWAY_END_SEAT_W, WALKWAY_END_SEAT_L, fc=C_SUPPORT, ec=C_OUT, lw=0.8, zorder=8))
    # Bracket spacing callout
    brkt_x0, brkt_x1 = WALKWAY_BRACKET_XS[2:4]
    draw_dim_h(ax, brkt_x0, brkt_x1, -40,
               f"{fmt_mm(brkt_x1 - brkt_x0)} (2 WALL PITCHES, TYP.)", fs=6, above=False, font=FONT)

    # ── Legend ────────────────────────────────────────────────────────────────
    draw_legend(ax, [
        (C_WK,         WK_ALPHA, "xx",  f"Walkway (grated deck) — deck top Z={fmt_mm(WALKWAY_H)}"),
        (C_REMOVABLE,  0.6,      None,  "Transport lift-out — left + near door-end band (dashed)"),
        ("#E8F0FF",    0.3,      None,  "Processing tray"),
        (C_BRKT,     1.0,      None,  f"Wall bracket ({fmt_in(WALKWAY_BRACKET_T)} std)"),
        ("#CC6644",  1.0,      None,  f"Widened bracket ({fmt_in(WALKWAY_WIDE_BRACKET_T)}, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm)"),
        (C_SUPPORT,  0.8,      None,  f"Floor-leg cantilever bracket (x5, removable grate)"),
        ("#3DAA96",  0.35,     None,  f"Evap cooler transport stowage ({EVAP_STOW_L}×{fmt_mm(EVAP_STOW_W)})"),
        ("#FF4444",  0.6,      None,  f"Spray bar slit ({fmt_mm(SPRAY_BAR_SLIT_W)}, near + far)"),
        ("#FF0000",  0.06,     None,  "Panel swing sweep (transport keep-clear)"),
        ("#CC6600",  0.7,      None,  "Ratchet strap (transport securing)"),
    ], C_LEN - 1525, C_WID + PAD_Y_TOP - 2850, pad=35, col_w=1400, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    n_brackets_near = len(WALKWAY_BRACKET_XS)
    n_brackets_total = n_brackets_near * 2  # near + far only (no right brackets)
    notes = [
        "CONSTRUCTION NOTES:",
        f"1. 4 sections, {fmt_mm(WALKWAY_W)} standard, butt-jointed at the corners. Left: ONE piece (punch-out + notch integral). Near: 3 panels \u2014"
        f" door-end lift-out band (X{LXR}\u2013{lift_x}), widened, standard. Far: one run, one GRP seam. Right: 3 sections. Sheet 10.",
        f"2. Near walkway WIDENED to {fmt_mm(WALKWAY_NEAR_WIDE_W)} at X={WXL}\u2013{WXR} (EP + battery bank): its own panel on {len(_wide_brkt)} widened brackets.",
        f"3. Near/far: wall-cantilevered brackets ({fmt_in(WALKWAY_BRACKET_T)} plate) at X{' · '.join(map(str, WALKWAY_BRACKET_XS))}, each on a wall flat (confirm on the container);"
        f" the near door-end band lifts out with the left walkway for the panel swing.",
        f"4. Right: CANTILEVER RECTANGLE \u2014 closed {RWK_TUBE} tube frame on 2 arms off the IBC uprights + combined corner plates.",
        f"5. Left: LIFT-OUT GRATE on 5 FIXED FLOOR-LEG CANTILEVER brackets bolted to the floor (X{LEFT_WK_CANT_LEG_X}, outside tray),"
        f" arms reach the grate inner edge (X={LXR}); 3 extend to X{LEFT_WK_CANT_WIDE_REACH} on the drum-exit punch-out. See sheets 5/6.",
        f"6. ZERO tray contact \u2014 all supports outside or above tray. Open area: {PROC_OPEN_AREA:.1f} m\u00b2.",
        f"7. {n_brackets_total} wall brackets (near + far): {n_brackets_total - len(_wide_brkt)} standard + {len(_wide_brkt)} widened.",
        f"8. SPRAY BAR SLIT: {fmt_mm(SPRAY_BAR_SLIT_W)} slot at X={fmt_num((PROC_OPEN_X_L + PROC_OPEN_X_R) // 2)} in near + far grating, inner edge to the tray lip.",
        f"9. TRANSPORT STOW: evap cooler on the near walkway (X={EVAP_STOW_X}\u2013{fmt_mm(EVAP_STOW_X + EVAP_STOW_L)}, ~{EVAP_WEIGHT_KG} kg) on a ply base plate,"
        f" 2\u00d7 ratchet straps to the bracket arms; {SOLAR_N}\u00d7 solar panels on edge at X={SOLAR_STOW_X0}\u2013{fmt_mm(SOLAR_STOW_X0 + SOLAR_PANEL_L)} against the rest rails.",
        f"10. WIDENED BRACKETS ({len(_wide_brkt)}): {fmt_in(WALKWAY_WIDE_BRACKET_T)} plate, {fmt_mm(WALKWAY_WIDE_BRACKET_H)} leg, 4\u00d7 M12, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm. Sheet 7; plates Sheet 11.",
        f"11. DECK: top Z={fmt_mm(WALKWAY_H)}; {fmt_mm(WALKWAY_GRATE_T)} grate on the Z={WALKWAY_H - WALKWAY_GRATE_T} arm tops; arm soffit Z{fmt_num(WALKWAY_BRACKET_ARM_Z0)} clears the tray rim by"
        f" >={fmt_mm(_SOFFIT_RIM_MIN)} and the spray beam by >={fmt_mm(_SOFFIT_BEAM_MIN)}; the film-plane bottom edge clears the deck by {fmt_mm(RAIL_OFF_BOT - WALKWAY_H)}.",
        f"12. TRANSPORT: lift out the left walkway + near door-end band before the panel + drum swing ~{SWING_LOCK_DEG}\u00b0 (Sheet 4). The floor-leg"
        f" brackets stay bolted: the panel bottom rides Z{PANEL_FLOOR_GAP} and the cage passes OVER the Z{WALKWAY_H - WALKWAY_GRATE_T} bracket tops.",
        f"13. DECK END SEATS (\u00d74, orange): 2\u00d71 tube, {fmt_mm(WALKWAY_END_SEAT_L)} long, under each end of the near and far decks —"
        f" welded (WW11) to the end floor legs' arm tips and to the side of the right inner long beam.",
    ]
    draw_notes(ax, notes, 700,
               -PAD_Y_BOT + 825 + (len(notes) - 1) * 44,
               spacing=44, fs=7, wrap=125, width=3400, font=FONT)

    # ── DATUMS & TOLERANCES callout (Phase C) ────────────────────────────────
    dt_lines = [
        "DATUMS & TOLERANCES",
        "A  floor plane (all Z)   ·   B  the two long wall faces (all Yd)",
        f"C  film-plane rail datum  X{fmt_num(RAIL_X_L)} / X{fmt_num(RAIL_X_R)}  (right corner + combined plate)",
        "GENERAL: ISO 13920 Class B   ·   WELDS: AWS D1.1",
        "Functional: deck coplanarity (A) ±2  ·  wall-bolt pattern (B) ±0.5",
        f"  combined corner seat Z (A+C) ±1  ·  arm/beam top Z{WALKWAY_H - WALKWAY_GRATE_T} (A) +2/−0",
        "  spray-bar slit (C) ±2  ·  foot-anchor pattern (A) ±1   ·   §10.3",
    ]
    ax.text(4280, -980, "\n".join(dt_lines), ha="left", va="top", fontsize=6.5,
            color=C_OUT, **FONT, zorder=16,
            bbox=dict(boxstyle="round,pad=0.6", fc="#F4F4F0", ec=C_OUT, lw=1.0))

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 1 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="PLAN VIEW \u2014 BRACKET LAYOUT + LEFT WALKWAY SUPPORT",
                scale_note=f"Axes in mm \u00b7 {len(WALKWAY_BRACKET_XS)} BRACKETS PER WALL, ON THE WALL FLATS",
                height=0.06)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet1.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Standard Bracket Cross-Section
#
#   Standard bracket cross-section (310mm arm, WALKWAY_BRACKET_T plate).
#     Horizontal = Yd (0 = pinhole wall, positive toward far wall)
#     Vertical   = Z  (0 = floor, positive up)
#   The drilled plate face is on Sheet 11.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():

    # ── Structural dimensions (mm real) ──────────────────────────────────────
    TRAY_WALL  = 3     # tray wall thickness (SS)
    TRAY_FLOOR = 2     # tray floor thickness (SS)
    CORR_DEPTH = CONTAINER_CORRUGATION_DEPTH
    WALL_T     = CONTAINER_WALL_SHEET_T
    BRKT_ARM_H = WALKWAY_H - WALKWAY_GRATE_T  # = 65mm (bracket arm top Z)
    BRKT_T     = WALKWAY_BRACKET_T
    BRKT_VERT  = WALKWAY_BRACKET_H  # 150mm vertical leg on wall
    REINF_W    = WALKWAY_REINF_W   # reinforcing plate width (covers triangular bolt pattern)
    REINF_H    = WALKWAY_REINF_H   # reinforcing plate height
    REINF_T    = WALKWAY_REINF_T   # reinforcing plate thickness

    # Positions (mm real)
    TRAY_RIM_YD = PROC_TRAY_YD_NEAR  # = 80mm from wall

    # ── Figure ───────────────────────────────────────────────────────────────
    YD_LO = -120
    YD_HI = WALKWAY_W + 180
    Z_LO  = -70
    Z_HI  = WALKWAY_H + WALKWAY_GRATE_T + 100

    fig, ax = plt.subplots(figsize=(15, 9))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # View A title
    ax.text((YD_HI / 2), (Z_HI - 5),
            "CROSS-SECTION AT BRACKET (LOOKING ALONG X)",
            ha="center", va="top", fontsize=8, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Container floor ──────────────────────────────────────────────────────
    ax.add_patch(Rectangle(((YD_LO), (-15)), (YD_HI - YD_LO), (15),
                            fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="///", zorder=2))

    # ── Corrugated wall: ONE 1.6mm sheet; the section cuts an inward rib, so the outer
    # crests the reinforcing plate is welded to lie out of plane. Crush sleeves fill the gap. ──
    wall_z_top = Z_HI
    ax.add_patch(Rectangle(((-WALL_T), (0)),
                            (WALL_T), (wall_z_top),
                            fc="#909098", ec=C_OUT, lw=1.2, zorder=3, hatch="///"))
    ax.add_patch(Rectangle(((-CORR_DEPTH), (0)),
                            (CORR_DEPTH - WALL_T), (wall_z_top),
                            fc="#F0F0F0", ec="none", lw=0, zorder=2))
    ax.plot([(-CORR_DEPTH), (-CORR_DEPTH)], [(0), (wall_z_top)],
            color=C_DIM, lw=0.6, ls="--", zorder=3)
    ax.plot([(0), (0)], [(0), (wall_z_top)],
            color=C_OUT, lw=2.0, zorder=4)
    leader(ax, (-WALL_T / 2), (wall_z_top - 12), (-CORR_DEPTH - 45), (wall_z_top - 12),
           f"CORRUGATED WALL — ONE {fmt_mm(CONTAINER_WALL_SHEET_T)}\nCORTEN SHEET (OUTER CRESTS\nOUT OF PLANE)",
           color=C_DIM, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)
    leader(ax, (-CORR_DEPTH / 2), (WALKWAY_BRACKET_UPPER_BOLT_Z + WALL_SLEEVE_OD / 2), (-CORR_DEPTH - 45), (wall_z_top - 36),
           f"CRUSH SLEEVE {fmt_stock(WALL_SLEEVE_OD)} OD\nDOM, {fmt_dia(WALL_SLEEVE_ID)} BORE, ×≈{fmt_mm(round(WALL_SLEEVE_L))}\n— CUT TO MEASURED DEPTH",
           color=C_DIM, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Reinforcing plate (welded across the outer crests) ───────────────────
    reinf_yd = -CORR_DEPTH - REINF_T
    ax.add_patch(Rectangle(((reinf_yd), (WALKWAY_REINF_Z0)),
                            (REINF_T), (REINF_H),
                            fc=C_REINF, ec=C_OUT, lw=1.0, zorder=4))
    leader(ax, (reinf_yd - 1), (REINF_H * 0.62),
           (reinf_yd - 25), (REINF_H * 0.55),
           f"REINFORCING\nPLATE\n{fmt_mm(REINF_W)}\n\u00d7 {fmt_in(REINF_H)} \u00d7 {fmt_in(REINF_T)}\n(EXTERIOR)\nWW4 {_WW['WW4'].split(',')[0]}",
           color=C_REINF, fs=5.5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Processing tray ──────────────────────────────────────────────────────
    # The pan is raised on its support and falls 1:200 toward the near rim (tray_floor_z); rim at Yd=TRAY_RIM_YD
    tray_floor_end = WALKWAY_W + 25
    tray_fz, rim_top = _tray_pan(ax, TRAY_RIM_YD - TRAY_WALL, tray_floor_end,
                                 lambda yd: tray_floor_z(0, yd), TRAY_WALL, TRAY_FLOOR,
                                 gutter=(PROC_TRAY_GUTTER_W_END, PROC_TRAY_GUTTER_Z_END))
    leader(ax, TRAY_RIM_YD, rim_top - 4, TRAY_RIM_YD + 38, rim_top - 15,
           f"TRAY RIM {fmt_mm(PROC_TRAY_RIM)}\n(304 SS, {fmt_mm(SPRAY_BAR_TRAY_FLOOR)})", color=C_TRAY, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, TRAY_RIM_YD + PROC_TRAY_GUTTER_W * 0.6, PROC_TRAY_GUTTER_Z_END, TRAY_RIM_YD + PROC_TRAY_GUTTER_W * 0.7, -32,
           f"NEAR-RIM GUTTER {fmt_mm(PROC_TRAY_GUTTER_W_END)} WIDE\nfloor Z{fmt_num(PROC_TRAY_GUTTER_Z_END)} at the tray ends →\n"
           f"Z{fmt_num(PROC_TRAY_GUTTER_Z_CENTER)} at the X{PROC_TRAY_DRAIN_X} pickup (near wall only)",
           color=C_TRAY, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT, lbl_bg=True)
    leader(ax, tray_floor_end - 30, tray_fz / 2, tray_floor_end - 50, -32,
           "RAISED PAN SUPPORT\n(sections Sheet 6, G-G)", color=C_DIM, fs=5, ha="center", va="center",
           arrow_style="-|>", font=FONT)

    # Tray "water level" indication (wavy line ~15mm over the pan floor)
    water_h = tray_fz + 15
    wave_x = np.linspace((TRAY_RIM_YD + 5), (WALKWAY_W + 25), 40)   # stops short of the notes column
    wave_y = (water_h) + 3 * np.sin(wave_x * 0.08)
    ax.plot(wave_x, wave_y, color="#4080C0", lw=1.0, alpha=0.6, zorder=4)
    ax.text((TRAY_RIM_YD + 140), (water_h + 4),
            "PROCESS WATER\n(~15mm depth)",
            ha="left", va="bottom", fontsize=5.5, color="#4080C0",
            **FONT, alpha=0.7, zorder=15)

    # ── Cantilever bracket (3-piece: vertical plate + arm + gusset underneath) ─
    # The bracket is three welded pieces:
    #   1. Vertical mounting plate: flat against wall, Z=0 to BRKT_VERT (150mm)
    #      — bolted to wall rib, does NOT project into tray zone
    #   2. Horizontal arm: welded to vertical plate at Z=BRKT_ARM_H (65mm),
    #      projects inward to the grate inner edge (WALKWAY_ARM_REACH) — ABOVE the 50mm tray rim
    #   3. Gusset underneath the arm: right triangle bracing the arm from below,
    #      extends 70mm from wall (stops before tray rim at Yd=80mm).
    #      Vertices: wall/floor (0,0), wall/arm-bottom (0, arm_bot), (70, arm_bot).

    brkt_arm_z = BRKT_ARM_H  # top of horizontal arm = grate support (Z115)
    ARM_DEPTH  = WALKWAY_BRACKET_ARM_H  # 25.4 — arm is a 2×1×0.120 tube
    arm_bot    = brkt_arm_z - ARM_DEPTH  # bottom of arm (Z89.6)
    GUSSET_REACH = WALKWAY_GUSSET_REACH  # gusset extends 70mm from wall (< 80mm tray rim position)

    # 1. Vertical mounting plate (flat against rib interior face, Yd=0 to BRKT_T)
    ax.add_patch(Rectangle(((0), (0)),
                            (BRKT_T), (BRKT_VERT),
                            fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=6, alpha=0.85))

    # 2. Horizontal arm (projects inward at Z=brkt_arm_z) — butts the plate face, tip under the grate inner edge
    ARM_REACH = WALKWAY_ARM_REACH
    ax.add_patch(Rectangle(((BRKT_T), (arm_bot)),
                            (ARM_REACH - BRKT_T), (ARM_DEPTH),
                            fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=6, alpha=0.85))
    # Arm top surface (where grate sits) — emphasize
    ax.plot([(BRKT_T), (ARM_REACH)], [(brkt_arm_z), (brkt_arm_z)],
            color=C_OUT, lw=2.0, zorder=7)

    # 3. Gusset UNDERNEATH the arm — right triangle bracing from below
    # Stops at Yd=70mm, before the tray rim at Yd=80mm
    gusset_verts = [
        ((BRKT_T), (0)),              # plate inner face at floor level
        ((BRKT_T), (arm_bot)),        # plate inner face at arm bottom
        ((GUSSET_REACH), (arm_bot)),  # out along the arm bottom to the gusset reach
    ]
    ax.add_patch(Polygon(gusset_verts, closed=True,
                         fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=5, alpha=0.85))
    # Diagonal edge emphasis (hypotenuse)
    ax.plot([(BRKT_T), (GUSSET_REACH)], [(0), (arm_bot)],
            color=C_OUT, lw=1.5, zorder=6)

    # Weld marks (walkway-report §10.2): WW1 = arm → leg at the arm root, WW3 = gusset → leg + gusset → arm
    weld_x = BRKT_T + (GUSSET_REACH - BRKT_T) / 3
    ax.plot([(weld_x - 4), (weld_x), (weld_x + 4)],
            [(arm_bot), (arm_bot - 5), (arm_bot)],
            color="#CC4400", lw=1.5, zorder=8)
    leader(ax, BRKT_T, (arm_bot + brkt_arm_z) / 2, BRKT_T + 14, (arm_bot + brkt_arm_z) / 2,
           f"WW1 · {_WW['WW1']}", color="#CC4400", fs=5, ha="left", va="center", arrow_style="-|>", font=FONT,
           lbl_bg=True)
    leader(ax, weld_x, arm_bot - 5, BRKT_T + 4, arm_bot - 24,
           f"WW3 · {_WW['WW3']}", color="#CC4400", fs=5, ha="left", va="center", arrow_style="-|>", font=FONT,
           lbl_bg=True)

    # Through-bolts (3× M12) — the full WF1 stack, horizontal through wall + bracket.
    # Triangular pattern: 2× lower (flanking gusset in X), 1× upper (centered)
    # In this side view (along X), the two lower bolts overlap — shown as one + "2×" label
    bolt_z_lo = WALKWAY_BRACKET_BOLT_Z_LO   # lower pair, flanking the gusset in X at ±WALKWAY_BRACKET_BOLT_DX from CL (matches the 3D pattern)
    bolt_z_hi = WALKWAY_BRACKET_UPPER_BOLT_Z  # SHARED with sheet7 + the 3D; nut clears the grate deck top
    for bz in [bolt_z_lo, bolt_z_hi]:
        head_y, nut_y, shank_end = _wall_bolt_stack(ax, bz, reinf_yd, BRKT_T, CORR_DEPTH, WALL_T)
    BOLT_HEAD = reinf_yd - head_y

    # Bracket label — point at the arm
    leader(ax, (WALKWAY_W * 0.4), (brkt_arm_z - 15),
           (WALKWAY_W * 0.4 + 50), (brkt_arm_z - 40),
           f"CANTILEVER BRACKET\n{fmt_in(BRKT_T)} PLATE (vert leg + gusset)\n+ {ARM_TUBE} TUBE ARM\n(welded on, top Z{WALKWAY_H - WALKWAY_GRATE_T})",
           color=C_BRKT, fs=6,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # Gusset label
    leader(ax, (GUSSET_REACH / 2), (arm_bot / 2 - 5),
           (GUSSET_REACH-20), (arm_bot / 2 - 25),
           f"GUSSET ({fmt_mm(GUSSET_REACH)})\nSTOPS BEFORE\nTRAY RIM",
           color=C_BRKT, fs=5.5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # Bolt labels
    leader(ax, (reinf_yd - BOLT_HEAD - 2), (bolt_z_lo),
           (reinf_yd - BOLT_HEAD - 8), (bolt_z_lo + 32),
           f"WF1 \u00b7 2\u00d7 M12\u00d7{M12_BOLT_L}\nGr 8.8 + 3 WASHERS\nAT Z={bolt_z_lo}\n(STRADDLE GUSSET\nIN X \u2014 SHEET 11)",
           color=C_DIM, fs=5.5,
           ha="right", va="center", arrow_style="-|>", font=FONT)
    leader(ax, (reinf_yd - BOLT_HEAD - 2), (bolt_z_hi),
           (reinf_yd - BOLT_HEAD - 8), (bolt_z_hi - 26),
           f"1\u00d7 M12\u00d7{M12_BOLT_L}\nAT Z={bolt_z_hi}\n(ON GUSSET CL\nIN X \u2014 SHEET 11);\nNUT SIDE: FLAT +\nSPLIT LOCK + NUT",
           color=C_DIM, fs=5.5,
           ha="right", va="center", arrow_style="-|>", font=FONT)

    # ── Grated deck ──────────────────────────────────────────────────────────
    # Grating sits on bracket arm: bottom at BRKT_ARM_H (65mm), top at WALKWAY_H (80mm)
    grate_bot = brkt_arm_z  # = 65mm
    grate_top = grate_bot + WALKWAY_GRATE_T  # = 80mm = WALKWAY_H
    g0, g1 = WALKWAY_GRATE_WALL_GAP, WALKWAY_GRATE_WALL_GAP + WALKWAY_W   # grate wall edge off the plates .. inner edge
    ax.add_patch(Rectangle(((g0), (grate_bot)),
                            (WALKWAY_W), (WALKWAY_GRATE_T),
                            fc=C_GRATE, ec=C_OUT, lw=1.2, zorder=7))
    # Grate pattern (vertical bars in cross-section)
    bar_spacing = 34.2  # ~34mm bearing bar pitch (standard)
    bar_w = 3           # bearing bar thickness
    for yd in np.arange(g0 + bar_w, g1 - bar_w, bar_spacing):
        ax.add_patch(Rectangle(((yd), (grate_bot)),
                                (bar_w), (WALKWAY_GRATE_T),
                                fc="#909098", ec=C_OUT, lw=0.3, zorder=8))
    # Cross bars (twist-locked — shown as small rectangles at mid-height)
    cross_h = 3
    for yd in np.arange(g0 + bar_spacing / 2, g1, bar_spacing):
        ax.add_patch(Rectangle(((yd - 1), (grate_bot + WALKWAY_GRATE_T / 2 - cross_h / 2)),
                                (2), (cross_h),
                                fc="#808088", ec="none", zorder=9, alpha=0.7))

    ax.add_patch(plt.Polygon([(g0, grate_bot), (g0 + WALKWAY_DECK_BEVEL, grate_bot),
                              (g0, grate_bot + WALKWAY_DECK_BEVEL)], fc="white", ec=C_OUT, lw=0.8, zorder=8.5))
    leader(ax, (WALKWAY_W / 4), ((grate_bot + grate_top) / 2),
           (WALKWAY_W / 4 - 10), (grate_top + 45),
           f"MOLDED GRP (FIBERGLASS) GRATING\n{fmt_mm(WALKWAY_GRATE_T)} \u00b7 VINYL-ESTER \u00b7 GRIT TOP",
           color=C_OUT, fs=6, ha="center", va="center",
           arrow_style="-|>", font=FONT)

    # ── Grating clip (WF5) at the piece corner by the inner edge: crown on the grate, M6 into a rivet nut ──
    clip_yd = g1 - 20
    _grate_clip(ax, clip_yd, grate_top, brkt_arm_z)
    leader(ax, clip_yd - 2 * WALKWAY_CLIP_SCREW_D, grate_top + WALKWAY_CLIP_CROWN_T,
           clip_yd - 50, grate_top + 32,
           f"WF5 · 316 SS SADDLE CLIP\n8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} INTO M{WALKWAY_CLIP_SCREW_D} RIVET NUT\nIN THE ARM TOP WALL",
           color="#505058", fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Clear tray area annotation ───────────────────────────────────────────
    # Arrow showing clear air under the entire walkway — no legs, no beam
    clr_x = (WALKWAY_W * 0.7)
    ax.annotate("", xy=(clr_x, (tray_floor_z(0, clr_x) + 1)), xytext=(clr_x, (arm_bot - 1)),
                arrowprops=dict(arrowstyle="<->", color="#208020", lw=1.2, mutation_scale=8))
    gap_mm = arm_bot - tray_floor_z(0, clr_x)   # clear air over the pan floor below the arm UNDERSIDE (the lowest obstruction)
    ax.text(clr_x + (5), ((tray_floor_z(0, clr_x) + brkt_arm_z) / 2),
            f"{fmt_mm(gap_mm)}\nCLEAR AIR\n(NO LEGS,\nNO BEAM —\nFILM LAYS\nFLAT HERE)",
            ha="left", va="center", fontsize=5, color="#208020",
            fontweight="bold", **FONT, zorder=15, alpha=0.8)

    # ── Dimension lines ──────────────────────────────────────────────────────
    # Grate width (full depth, wall edge stood off the plate) + the arm reach it bears on
    draw_dim_h(ax, (g0), (g1), (grate_top + 55),
               f"{fmt_mm(WALKWAY_W)} GRATE ({fmt_mm(g0)} OFF WALL)", fs=7, font=FONT)
    draw_dim_h(ax, (0), (ARM_REACH), (grate_top + 85),
               f"{fmt_mm(ARM_REACH)} ARM REACH ({fmt_mm(ARM_REACH - BRKT_T)} TUBE)", fs=6.5, font=FONT)

    # Deck height (floor to grate top)
    draw_dim_v(ax, (g1 + 22), (0), (grate_top),
               f"{fmt_mm(WALKWAY_H)} DECK TOP", fs=7, right=True, font=FONT)

    # Grate thickness
    draw_dim_v(ax, (g1 + 5), (grate_bot), (grate_top),
               f"{fmt_mm(WALKWAY_GRATE_T)} DECK\nHEIGHT", fs=6.5, right=True, font=FONT)

    # Bracket vertical leg height
    draw_dim_v(ax, (reinf_yd - BOLT_HEAD - 62), (0), (BRKT_VERT),
               f"{fmt_mm(BRKT_VERT)} VERT LEG", fs=6.5, right=False, font=FONT)

    # Bracket arm height
    draw_dim_v(ax, (ARM_REACH + 5), (0), (brkt_arm_z),
               f"{fmt_mm(brkt_arm_z)} ARM TOP", fs=6.5, right=True, font=FONT)

    # Tray rim height (the rim rides the raised pan floor)
    draw_dim_v(ax, (TRAY_RIM_YD + 15), (tray_fz), (rim_top),
               f"{fmt_mm(PROC_TRAY_RIM)}", fs=6.5, right=False,
               color=C_TRAY, font=FONT)

    # Clearance over the rim (rim top to the arm soffit — the lowest steel)
    clr = arm_bot - rim_top
    draw_dim_v(ax, (TRAY_RIM_YD + 15), (rim_top), (arm_bot),
               f"{fmt_mm(clr)}\nCLR", fs=6.5, right=True,
               color="#208020", font=FONT)

    # Corrugation depth
    draw_dim_h(ax, (-CORR_DEPTH), (0), (-22),
               f"{fmt_mm(CORR_DEPTH)}\nCORR", fs=6, above=False, font=FONT)

    # Wall to tray rim
    draw_dim_h(ax, (0), (TRAY_RIM_YD), (-35),
               f"{fmt_mm(TRAY_RIM_YD)}", fs=6, above=False, font=FONT)

    # ── Operator shoes (pair, US size 9 = ~270mm long × 100mm wide) ────────
    # In this cross-section (looking along X), shoes appear as their width
    # (100mm along Yd) × sole height (~15mm along Z). Show two shoes
    # side-by-side with a small gap between them.
    SHOE_W = 100   # shoe width (mm) — visible in Yd cross-section
    SHOE_H = 15    # sole height (mm)
    SHOE_GAP = 20  # gap between shoes (mm)
    shoe_pair_w = 2 * SHOE_W + SHOE_GAP
    shoe_start = (WALKWAY_W - shoe_pair_w) / 2  # center pair on walkway
    shoe_z = grate_top

    for i in range(2):
        s_yd = shoe_start + i * (SHOE_W + SHOE_GAP)
        # Shoe sole (yellow ghost)
        ax.add_patch(Rectangle(
            ((s_yd), (shoe_z)), (SHOE_W), (SHOE_H),
            fc="#FFD700", ec="#B89600", lw=0.6,
            zorder=10, alpha=0.3, ls="--"))

    # Shoe length annotation (into-page dimension, since shoes point along X)
    ax.text((WALKWAY_W / 2), (shoe_z + SHOE_H + 6),
            "US 9 SHOE PAIR\n(270mm LONG \u00d7 100mm WIDE)",
            ha="center", va="bottom", fontsize=5.5, color="#404040",
            **FONT, zorder=15, alpha=0.7)
    leader(ax, (shoe_start + SHOE_W / 2), (shoe_z + SHOE_H),
           (95), (shoe_z + SHOE_H + 15),
           "OPERATOR\nSTANDING", color=C_TRAY, fs=6,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Axis labels ──────────────────────────────────────────────────────────
    ax.text((YD_HI / 2), (Z_LO + 5),
            "Yd  (container width, 0 = pinhole wall)  \u2192",
            ha="center", va="bottom", fontsize=6.5, color=C_DIM,
            **FONT, zorder=15, style="italic")

    # ── Notes ────────────────────────────────────────────────────────────────
    notes_x = (WALKWAY_W + 60)
    notes_top = (Z_HI - 10)
    notes = [
        "CONSTRUCTION NOTES:",
        f"1. Grating: {fmt_mm(WALKWAY_GRATE_T)} molded GRP (fiberglass), vinyl-ester resin, grit top. Corrosion-proof in the wet chemistry zone.",
        f"2. Cantilever brackets: {fmt_in(BRKT_T)} plate (vert leg + gusset) + {ARM_TUBE} tube arm, bolted to the wall flats (stations on Sheet 1).",
        f"3. Wall is ONE {fmt_mm(CONTAINER_WALL_SHEET_T)} corrugated sheet. Path: head \u2192 flat washer \u2192 reinf plate \u2192 crush sleeve ({fmt_stock(WALL_SLEEVE_OD)} OD/"
        f"{fmt_dia(WALL_SLEEVE_ID)} \u00d7 \u2248{fmt_mm(round(WALL_SLEEVE_L))}, cut to measured depth) \u2192 wall sheet \u2192 bracket \u2192 flat washer \u2192 split lock \u2192 nut."
        f" M12\u00d7{M12_BOLT_L} Gr 8.8; {WALL_BOLT_HEAD_SHIMS} shim washers under the head; 1 more if the corrugation is shallower."
        f" The brackets behind the folded cargo doors (X{", X".join(str(x) for x in WALKWAY_BRACKET_XS if behind_folded_door(x))}, both walls): M12×70 countersunk (91263A945) flush outside, no head washers.",
        f"4. Reinforcing plate = the bolt-head bearing; 8in flat bar, its bottom edge {fmt_mm(WALKWAY_REINF_Z0)} above the floor line, clear of the container's bottom rail. {_WW4_NOTE}",
        f"5. Gusset reach stops before tray rim at {fmt_mm(PROC_TRAY_YD_NEAR)}.",
        "6. NO legs, NO beam — entire tray floor clear for film loading. Zero tray contact.",
        f"7. {_CLIP_NOTE}",
        "8. Right walkway: CANTILEVER RECTANGLE off the IBC frame + combined corner plates. See Sheet 3.",
        "9. Left walkway: LIFT-OUT GRATE on 5 fixed floor-leg cantilever brackets. See Sheets 5/6.",
        f"10. Drilled plate face + bolt pattern: Sheet 11.",
        "11. Finish: powder coat, flat black, after welding + drilling (one batch with the IBC frame; mask threads + rivet-nut holes). Exterior plates + floor sub-plates: Clean Metal Primer + flat-black enamel.",
        "12. Seal every exterior wall-bolt hole + head with polyurethane sealant.",
    ]
    draw_notes(ax, notes, notes_x, notes_top, spacing=(5), fs=6, width=(130), font=FONT)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 2 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="CROSS-SECTION — STANDARD NEAR/FAR WALKWAY BRACKET (PLATE FACE: SHEET 11)",
                scale_note="AXES IN mm · SECTION ALONG X",
                height=0.07)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet2.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet2.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Detail A: Right Walkway Cantilever Support (IBC End)  [rev 12]
#
# PLAN view (looking down): X horizontal, Yd vertical.  The right walkway is a
# 2×1in-tube cantilever frame — an inner long beam (X=4329, cranked: 5 mitered + welded pieces) + an outer long
# beam in 2 segments (X=4574) with the IBC-corridor bay (~170mm between the arms) left
# OPEN so the ribbon pipes cross clear + 2 short end beams — picked up at mid-span by 2
# arms cantilevering off the IBC corridor uprights, on wall cleats at the left corners
# and combined corner plates (shared with the bottom film rail) at the right corners.
# The grate is in 3 sections split at the arm centers (center section bridges the open
# bay).  Replaces the ceiling-hung hanger scheme.
# ═══════════════════════════════════════════════════════════════════════════════
def _crank_detail(ax, bounds):
    """DETAIL G (inset on Sheet 3, `bounds` in the plan's data mm): the cranked inner long beam as its five
    mitered tube pieces, the miter angle, the WW10 butt welds and each piece's cut length (walkway_load.crank_pieces)."""
    axd = ax.inset_axes(bounds, transform=ax.transData)
    xi, w = RWK_X_L, RWK_BEARER_W
    crank = rwk_crank_corners(xi)
    y_lo, y_hi = crank[0][1][1] - 75, crank[3][1][1] + 55
    axd.set_xlim(xi - 330, xi + w + RWK_CRANK_DX + 330); axd.set_ylim(y_lo - 30, y_hi + 45)
    axd.set_aspect("equal"); axd.axis("off")
    axd.add_patch(Rectangle((xi, RWK_CRANK_N0), RWK_CRANK_DX, RWK_CRANK_N1 - RWK_CRANK_N0, fc="#FFFFFF", ec="#C03028",
                            lw=1.0, ls=(0, (3, 2)), zorder=2))
    axd.text(xi + RWK_CRANK_DX / 2, (RWK_CRANK_N0 + RWK_CRANK_N1) / 2, "ROD\nSLOT", ha="center", va="center",
             fontsize=5, color="#C03028", **FONT)
    pieces = [[(xi, y_lo), (xi + w, y_lo), crank[0][1], crank[0][0]]]
    pieces += [[crank[i][0], crank[i][1], crank[i + 1][1], crank[i + 1][0]] for i in range(3)]
    pieces += [[crank[3][0], crank[3][1], (xi + w, y_hi), (xi, y_hi)]]
    for pts in pieces:
        axd.add_patch(Polygon(pts, closed=True, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=4))
    for yb in (y_lo, y_hi):                                   # break lines: the runs continue
        axd.plot([xi - 8, xi + w + 8], [yb, yb], color=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=5)
    for cl, cr in crank:                                      # WW10 butt weld along each miter
        axd.plot([cl[0], cr[0]], [cl[1], cr[1]], color="#CC4400", lw=2.4, zorder=6)
    axd.text((xi + xi + w + RWK_CRANK_DX) / 2, y_hi + 40, "DETAIL G — CRANKED INNER BEAM, MITERED + WELDED",
             ha="center", va="top", fontsize=6.5, fontweight="bold", color=C_OUT, **FONT)
    (nm0, lp0, sp0), (nm1, lp1, sp1), (nm2, lp2, sp2), (nm3, lp3, sp3), (nm4, lp4, sp4) = crank_pieces()
    lx, rx = xi - 20, xi + w + RWK_CRANK_DX + 20
    leader(axd, xi + w / 2, y_lo + 25, lx, y_lo + 25,
           f"NEAR RUN: LONG PT {fmt_mm(round(lp0))},\nSHORT PT {fmt_mm(round(sp0))}",
           color=C_DIM, fs=5, ha="right", va="center", arrow_style="-|>", font=FONT)
    leader(axd, (crank[0][1][0] + crank[1][1][0]) / 2, (crank[0][1][1] + crank[1][1][1]) / 2, rx, crank[0][1][1] + 10,
           f"RAMP-OUT {fmt_mm(round(sp1))} each edge,\nparallel {fmt_num(RWK_CRANK_MITER_DEG)}° cuts",
           color=C_DIM, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(axd, crank[1][1][0], (crank[1][1][1] + crank[2][1][1]) / 2, rx, (crank[1][1][1] + crank[2][1][1]) / 2,
           f"JOG: LONG PT {fmt_mm(round(lp2))},\nSHORT PT {fmt_mm(round(sp2))}",
           color=C_DIM, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(axd, (crank[2][1][0] + crank[3][1][0]) / 2, (crank[2][1][1] + crank[3][1][1]) / 2, rx, crank[3][1][1] + 5,
           f"RAMP-IN {fmt_mm(round(sp3))} each edge,\nparallel {fmt_num(RWK_CRANK_MITER_DEG)}° cuts",
           color=C_DIM, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(axd, xi + w / 2, y_hi - 12, lx, y_hi - 12,
           f"FAR RUN: LONG PT {fmt_mm(round(lp4))},\nSHORT PT {fmt_mm(round(sp4))}",
           color=C_DIM, fs=5, ha="right", va="center", arrow_style="-|>", font=FONT)
    leader(axd, (crank[1][0][0] + crank[1][1][0]) / 2, (crank[1][0][1] + crank[1][1][1]) / 2, lx, RWK_CRANK_N0 - 45,
           f"WW10 (×4) · {_WW['WW10'].split(' (')[0]}\nBUTT {fmt_num(RWK_CRANK_MITER_DEG)}° MITER OFF\nSQUARE, EVERY CUT\n({fmt_num(RWK_CRANK_DEG)}° BENDS)",
           color="#CC4400", fs=5, ha="right", va="center", arrow_style="-|>", font=FONT)
    axd.add_patch(Rectangle((axd.get_xlim()[0], axd.get_ylim()[0]), axd.get_xlim()[1] - axd.get_xlim()[0],
                            axd.get_ylim()[1] - axd.get_ylim()[0], fc="none", ec=C_DIM, lw=0.6, zorder=1))
    return axd


def sheet3():
    """Right walkway — cantilever-rectangle support (rev 12).

    PLAN view looking down.  Horizontal = X, Vertical = Yd.
    """

    # ── Geometry ─────────────────────────────────────────────────────────────
    SHS       = RWK_BEARER_W                  # 50.8 — 2×1in section face shown in plan (long beam, end beam & arm all present their 2in face top-down)
    WK_L_X    = RWK_X_L                       # 4329 — inner long beam / deck left edge
    WK_R_X    = RWK_X_R                       # 4574 — outer long beam / deck right edge (F1-shortened; lands on the combined-plate seat)
    WALL_X    = RAIL_X_R                      # 4649 — right side-wall station (film rail / combined plate)
    UP_X0     = RWK_X_UP                      # 4654 — deep-box FRONT upright (arm clamps here)
    ARM_X     = RWK_X_UP                      # 4654 — arm root station
    UP_YDS    = [(CORRIDOR_YD_NEAR, CORRIDOR_YD_NEAR + IBC_FRAME_RHS),  # near upright 1046–1096
                 (CORRIDOR_YD_FAR - IBC_FRAME_RHS, CORRIDOR_YD_FAR)]     # far  upright 1266–1316
    ARM_YDS   = [yc + IBC_FRAME_RHS / 2 for (yc, _) in UP_YDS]           # arm centerlines

    C_IBC   = "#B08040"
    C_STEEL = C_BRKT
    C_PLATE = "#8090A0"

    # ── View window (X 4250 → IBC stack, Yd 0 → C_WID) ───────────────────────
    X_LO = WK_L_X - 520     # wide left gutter so the cleat/plate callouts clear the beam
    PLAN_X_R = IBC_COL_X + IBC_W + 20    # plan right edge — walls + full-width dim stop here
    X_HI = IBC_COL_X + 2 * IBC_W + 130    # extended right: the notes go in a clean column past the IBC ghost
    Y_LO = -350
    Y_HI = C_WID + 120

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((Y_LO), (Y_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Side walls (Yd=0 near, Yd=C_WID far) ─────────────────────────────────
    for wy in [0, C_WID]:
        ax.plot([(X_LO), (PLAN_X_R)], [(wy), (wy)],
                color=C_OUT, lw=2.0, zorder=3)
    ax.text((WK_L_X), (0 - 55), "NEAR WALL", ha="left", va="center",
            fontsize=6, color=C_OUT, **FONT)
    ax.text((WK_L_X - 30), (C_WID + 55), f"FAR WALL", ha="right", va="center",
            fontsize=6, color=C_OUT, **FONT)

    # ── IBC 2×2 stack ghost ──────────────────────────────────────────────────
    ax.add_patch(Rectangle(((IBC_COL_X), (0)), (IBC_W), (C_WID),
                            fc="#FFE8C0", ec=C_IBC, lw=1.0, ls="--", alpha=0.18, zorder=1))
    ax.text((IBC_COL_X + IBC_W / 2), (C_WID / 2), "IBC 2×2 STACK\n(GHOST)",
            ha="center", va="center", fontsize=7, color=C_IBC, fontweight="bold",
            **FONT, alpha=0.55, zorder=2)

    # Left-margin label gutter (avoids overlap with the narrow rectangle)
    GUT_X = X_LO + 15

    # ── Grated deck (hatched) over the frame — in 3 butt-jointed sections split at the ──
    # ── cantilever-arm centers; the CENTER section bridges the open corridor bay ────────
    ax.add_patch(Rectangle(((WK_L_X), (0)), (WK_R_X - WK_L_X), (C_WID),
                            fc=C_GRATE, ec="none", alpha=0.30, zorder=4, hatch="++"))
    for jy in ARM_YDS:   # the two grate butt joints (on the arms)
        ax.plot([WK_L_X, WK_R_X], [jy, jy], color=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=5)
    leader(ax, (WK_L_X + (WK_R_X - WK_L_X) * 0.3), (ARM_YDS[1]),
           (GUT_X - 150), (C_WID * 0.40),
           "GRATE IN 3 SECTIONS\n(split at the arm centers;\ncenter section bridges the\nopen corridor bay)",
           color=C_OUT, fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── Ribbon pipe-clearance SLOTS (drilled through the grate so the 4 lanes read as passing through) ──
    sx0, sx1 = RWK_GRATE_SLOT_X
    for (sy0, sy1) in RWK_GRATE_SLOT_YDS:
        ax.add_patch(Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0, fc="#FFFFFF", ec="#C03028",
                               lw=1.0, ls=(0, (3, 2)), zorder=9))
    ax.add_patch(Polygon(RWK_OPEN_OUTLINE, closed=True, fc="#FFFFFF", ec="#C03028", lw=1.0, ls=(0, (3, 2)), zorder=9))
    (cx0, cx1), (cy0, cy1) = RWK_COVER_X, RWK_COVER_YD
    ax.add_patch(Rectangle((cx0, cy0), cx1 - cx0, cy1 - cy0, fc="none", ec="#2060A0", lw=1.0, zorder=10))
    leader(ax, cx1, RWK_UP_YDS[0], (WK_R_X + 330), cy0 - 130,
           f"PIPE OPENING under a\n{fmt_num(cx1 - cx0)} × {fmt_mm(cy1 - cy0)} stainless cover:\nthe 4 lanes step over the arm\n(Sheet 10, DETAIL H)",
           color="#C03028", fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)
    _end = RWK_GRATE_SLOT_YDS[0]
    leader(ax, (sx0 + sx1) / 2, (_end[0] + _end[1]) / 2, (WK_R_X + 330), _end[1] + 380,
           f"RIBBON PIPE SLOT\n{fmt_mm(sx1 - sx0)} (X) × {fmt_mm(_end[1] - _end[0])} (Yd): the lanes\nturn at the pinhole wall",
           color="#C03028", fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── SHS frame: 2 long beams + 2 end beams ────────────────────────────────
    # Outer long beam — TWO straight segments with the IBC-corridor bay OPEN between the two
    # cantilever arms (the ribbon pipes cross there in the clear — no beam to notch; mirrors the
    # model's two _rwk_long_beam runs).  Inner long beam — CRANKED outboard around the muslin-drop
    # rod slot (mirrors _rwk_inner_beam_cranked: jog = notch depth, 100mm angled ramps).
    bay0 = RWK_OUTER_RUNS[0][1]      # near arm far edge — near run ends here
    bay1 = RWK_OUTER_RUNS[1][0]      # far arm near edge  — far run starts here
    for (oy0, oy1) in RWK_OUTER_RUNS:
        ax.add_patch(Rectangle(((WK_R_X - SHS), (oy0)), (SHS), (oy1 - oy0),
                                fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=8, alpha=0.9))
    ax.add_patch(Rectangle((RWK_X_R - RWK_BEARER_W, bay0), RWK_BEARER_W, RWK_DECK_SEAT_YD1 - bay0, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=8, alpha=0.9))      # deck seat
    leader(ax, RWK_X_R - RWK_BEARER_W / 2, (bay0 + RWK_DECK_SEAT_YD1) / 2, (WK_R_X + 330), ((bay0 + bay1) / 2 - 90), f"DECK SEAT: {fmt_mm(round(RWK_DECK_SEAT_YD1 - bay0))} of the beam\ntube, welded to the arm (WW11)",
           color=C_OUT, fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)
    # open-bay marker (no beam here) + callout
    ax.plot([WK_R_X - SHS / 2, WK_R_X - SHS / 2], [bay0, bay1], color="#C03028",
            lw=1.1, ls=(0, (2, 2)), zorder=9)
    leader(ax, (WK_R_X - SHS / 2), ((bay0 + bay1) / 2),
           (WK_R_X + 330), ((bay0 + bay1) / 2 + 150),
           f"OUTER BEAM OMITTED HERE\n(~{fmt_mm(round(bay1 - bay0))} open corridor bay\nbetween the arms — ribbon\npipes cross in the clear)",
           color="#C03028", fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT)
    cN0, cN1 = RWK_CRANK_N0, RWK_CRANK_N1
    cDX = RWK_CRANK_DX
    iy0, iy1 = RWK_INNER_YD
    xi, xo = WK_L_X, WK_L_X + SHS
    crank = rwk_crank_corners(xi)                     # true-width mitered crank (WW10), as the 3D
    inner_beam = ([(xi, iy0)] + [c[0] for c in crank] + [(xi, iy1), (xo, iy1)]
                  + [c[1] for c in crank[::-1]] + [(xo, iy0)])
    ax.add_patch(Polygon(inner_beam, closed=True, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=8, alpha=0.9))
    for (cl, cr) in crank:                            # the 4 miter joints
        ax.plot([cl[0], cr[0]], [cl[1], cr[1]], color=C_OUT, lw=0.9, zorder=9)
    for ey in RWK_END_BEAM_YDS:   # end beams butt BETWEEN the long beams (inner faces), matching the model
        ax.add_patch(Rectangle(((WK_L_X + SHS), (ey)), ((WK_R_X - SHS) - (WK_L_X + SHS)), (SHS),
                                fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=8, alpha=0.9))

    # Muslin-rod drop slot — vacated by the crank (clear vertical passage at the tray edge)
    ax.add_patch(Rectangle((WK_L_X, cN0), cDX, cN1 - cN0, fc="#FFFFFF", ec="#C03028",
                           lw=1.1, ls=(0, (3, 2)), zorder=9))
    ax.plot([WK_L_X + cDX / 2], [(cN0 + cN1) / 2], marker="v", color="#C03028", ms=8, zorder=10)
    leader(ax, (WK_L_X + cDX / 2), (cN0), (GUT_X - 150), (cN0 - 240),
           f"MUSLIN ROD DROPS HERE\n(inner beam CRANKED out {fmt_mm(RWK_CRANK_DX)}\nto clear the full notch —\n{fmt_num(RWK_CRANK_DEG)}° ramps either side of\nthe jog, mitered + welded:\nDETAIL G)",
           color="#C03028", fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)

    leader(ax, (WK_L_X + SHS / 2), ((RWK_CRANK_Y1 + RWK_INNER_YD[1]) / 2),
           (GUT_X - 150), (C_WID * 0.84),
           f"LONG BEAM\n{RWK_TUBE} tube\n(inner cranked at the rod\nslot, 5 pieces; outer in\n2 runs, X={WK_L_X}/{WK_R_X})",
           color=C_STEEL, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, ((WK_L_X + WK_R_X) / 2), (RWK_END_BEAM_YDS[1] + SHS / 2),
           ((WK_L_X + WK_R_X) / 2), (C_WID + 120),
           f"END BEAM (×2)\ncloses the rectangle\nWW5 corners · {_WW['WW5']}",
           color=C_STEEL, fs=6, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # ── Center cantilever arms off the IBC uprights ──────────────────────────
    for (yc0, yc1), ay in zip(UP_YDS, ARM_YDS):
        ax.add_patch(Rectangle(((UP_X0), (yc0)), (IBC_FRAME_RHS), (yc1 - yc0),
                                fc=C_IBC, ec=C_OUT, lw=1.0, zorder=6, alpha=0.7))
        ax.add_patch(Rectangle(((WK_L_X), (ay - SHS / 2)), (ARM_X - WK_L_X), (SHS),
                                fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=7, alpha=0.95))
        for bx in [WK_L_X, WK_R_X - SHS]:   # half-lap boxes on the two long beams (inner flush-left, outer flush-right)
            ax.add_patch(Rectangle(((bx), (ay - SHS / 2)), (SHS), (SHS),
                                    fc="none", ec=C_OUT, lw=0.9, ls=(0, (2, 1.5)), zorder=9))
    leader(ax, (WK_L_X + SHS / 2), (ARM_YDS[0]),
           (GUT_X - 150), (C_WID * 0.52),
           f"CENTER CANTILEVER ARM (×2)\n{RWK_BAR} solid flat bar off the IBC\ncorridor uprights",
           color=C_STEEL, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, (WK_R_X + SHS / 2), (ARM_YDS[1] + SHS / 2),
           (WK_R_X + 330), (ARM_YDS[1] + 180),
           "HALF-LAP JOINT\n(arm + long beam\ncross-halved, flush top)",
           color=C_OUT, fs=5.5, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # ── Corner supports (footprints as the 3D: _rwk_wall_cleat + fp_combined_corner_plate) ──
    # Left corners: wall cleat — back plate on the wall + the shelf the inner beam lands on
    for wall, din in ((0, 1), (C_WID, -1)):
        plate_y = wall if din > 0 else wall - RWK_CLEAT_T
        shelf_y = wall if din > 0 else wall - RWK_SHELF_D
        ax.add_patch(Rectangle((RWK_CLEAT_X[0], shelf_y), RWK_CLEAT_W, RWK_SHELF_D,
                                fc=C_PLATE, ec=C_OUT, lw=0.9, ls=(0, (3, 2)), zorder=6, alpha=0.5))
        ax.add_patch(Rectangle((RWK_CLEAT_X[0], plate_y), RWK_CLEAT_W, RWK_CLEAT_T,
                                fc=C_PLATE, ec=C_OUT, lw=1.0, zorder=10, alpha=0.9))
    leader(ax, RWK_CLEAT_X[0], (RWK_SHELF_D / 2),
           (GUT_X - 150), (C_WID * 0.24),
           f"WALL CLEAT (left corners;\ndetail on Sheet 11)\nback-plate + ext. plate +\nshelf, {RWK_CLEAT_WALL_BOLTS}× M12 through-bolts\nWF3 bolts · WW8 welds · {_WW['WW8']}",
           color=C_PLATE, fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT)

    # Right corners on combined corner plates — shared with BR film rail
    cp_x_in = WALL_X + FP_CORNER_SEAT_PLATE_W / 2 - FP_BR_PLATE_W
    for wall, din in ((0, 1), (C_WID, -1)):
        plate_y = wall if din > 0 else wall - FP_COMBINED_PLATE_T
        seat_y = wall + FP_COMBINED_PLATE_T if din > 0 else wall - FP_COMBINED_PLATE_T - RWK_SHELF_D
        ax.add_patch(Rectangle((cp_x_in, plate_y), FP_BR_PLATE_W, FP_COMBINED_PLATE_T,
                                fc=C_PLATE, ec=C_OUT, lw=1.2, zorder=10, alpha=0.9))
        ax.add_patch(Rectangle((cp_x_in, seat_y), (RWK_X_R + RWK_CLEAT_T) - cp_x_in, RWK_SHELF_D,
                                fc=C_PLATE, ec=C_OUT, lw=0.9, ls=(0, (3, 2)), zorder=6, alpha=0.5))
        ax.add_patch(Rectangle((FP_RAIL_LINE_X_R - FP_BR_SEAT_DX[0], seat_y), FP_BR_SEAT_W, RWK_SHELF_D,
                                fc=C_PLATE, ec=C_OUT, lw=0.9, zorder=10, alpha=0.85))
    ax.plot([FP_RAIL_LINE_X_R] * 2, [(0), (C_WID)],
            color=C_CL, lw=1.4, ls=(0, (6, 3)), zorder=5)
    ax.text((WALL_X + 75), (C_WID * 0.78), "BOTTOM FILM RAIL (BR)",
            ha="left", va="center", fontsize=5.5, color=C_CL, rotation=90, **FONT)
    leader(ax, (WK_R_X + SHS / 2), (FP_COMBINED_PLATE_T + RWK_SHELF_D),
           (GUT_X + 1000), (C_WID * 0.06),
           f"COMBINED CORNER PLATE (right corners)\nshared with the BR film rail — {fmt_in(FP_COMBINED_PLATE_T)},\n{FP_BR_PLATE_WALL_BOLTS}× M12, permanently bolted\nWF3 bolts · WW9 welds · {_WW['WW9']}",
           color=C_PLATE, fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_h(ax, (WK_L_X), (WK_R_X), (-90),
               f"{fmt_mm(WALKWAY_RIGHT_W)}", fs=7, above=False, font=FONT)
    # Label to the LEFT (right=False) so it doesn't overhang X_HI — otherwise the dim text
    # pokes past the axes box and the (transAxes) title block reads narrower than the crop.
    draw_dim_v(ax, (PLAN_X_R - 25), (0), (C_WID),
               f"{fmt_mm(C_WID)}", fs=6.5, right=False, font=FONT)
    # Long-beam cut extents: the outer runs (right, with witness lines from the beam ends) and the
    # inner beam's crank stations (left chain).
    WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    od_x = PLAN_X_R - 190
    for (oy0, oy1) in RWK_OUTER_RUNS:
        for oy in (oy0, oy1):
            ax.plot([WK_R_X, od_x], [oy, oy], **WIT)
        draw_dim_v(ax, od_x, oy0, oy1, f"{fmt_mm(oy1 - oy0)} OUTER RUN", fs=6, right=False, lbl_bg=True, font=FONT)
    ic_x = WK_L_X - 40
    stations = [iy0, crank[0][0][1], crank[3][0][1], iy1]     # inboard-edge stations (the cut list's long points)
    for a_, b_ in zip(stations[:-1], stations[1:]):
        draw_dim_v(ax, ic_x, a_, b_, f"{fmt_mm(b_ - a_)}", fs=5.5, right=False, lbl_bg=True, font=FONT)

    _crank_detail(ax, (IBC_COL_X + IBC_W + 100, -400, X_HI - 30 - (IBC_COL_X + IBC_W + 90) + 50, 840))

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "RIGHT WALKWAY — CANTILEVER FRAME:",
        f"1. {RWK_TUBE} tube frame: an inner long beam (X={WK_L_X}, Yd {fmt_num(iy0)}–{fmt_num(iy1)}, butting the {fmt_in(RWK_CLEAT_T)} cleat plates; cranked round the rod slot as 5 pieces mitered + welded, WW10 — DETAIL G),"
        f" an outer long beam in 2 runs (X={WK_R_X}, from the {fmt_in(FP_COMBINED_PLATE_T)} combined plates to the arms) + 2 end beams. Where the far deck's end seat lies on a bend, grind its WW10 weld flush.",
        f"2. The outer beam is OMITTED over the IBC-corridor bay (~{fmt_mm(round(bay1 - bay0))} between the arms) so the ribbon pipes cross clear.",
        f"3. Picked up at mid-span by 2 arms cantilevering off the IBC corridor uprights (Yd {CORRIDOR_YD_NEAR}–{CORRIDOR_YD_FAR}); half-lapped where the long beams cross them.",
        "4. LEFT corners on wall cleats; RIGHT corners on combined corner plates SHARED with the bottom film rail (BR).",
        f"5. Deck {fmt_mm(WALKWAY_H)}; {fmt_mm(WALKWAY_GRATE_T)} grate in 3 sections (split at the arm centers; center section bridges the open bay).",
        "6. ZERO floor contact, ZERO roof penetrations.",
    ]
    draw_notes(ax, notes, (IBC_COL_X + IBC_W + 90), (C_WID * 0.62),
               spacing=(52), fs=6.5, width=(IBC_W - 60), font=FONT)

    # ── Title block ─────────────────────────────────────────────────────────
    title_block(ax, "SHEET 3 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="DETAIL A — RIGHT WALKWAY CANTILEVER SUPPORT (IBC END)",
                scale_note="Axes in mm · PLAN VIEW LOOKING DOWN",
                height=0.07)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet3.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet3.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Detail B: Left Walkway Lift-Out at Butt Joint
#
# Elevation showing the left walkway grating sitting on the near/far walkway
# bracket arms at the butt joint (X=470).  Left corners are NOT mitered —
# butt joints keep the near/far walkways entirely past the panel transport
# envelope (X≤420), so only the left walkway needs to be removed for transport.
# No brackets on the left walkway itself — it's a removable lift-out section.
# Scale ≈ 2:1 for clarity.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet4():

    # ── Key geometry ─────────────────────────────────────────────────────────
    BRKT_ARM_Z = WALKWAY_H - WALKWAY_GRATE_T  # 65mm (bracket arm top = grate bottom)
    ARM_DEPTH  = WALKWAY_BRACKET_T + 2         # arm visual thickness
    arm_bot    = BRKT_ARM_Z - ARM_DEPTH
    TRAY_WALL  = 3       # tray wall thickness (SS)
    TRAY_FLOOR_T = 2     # tray floor thickness

    # X positions (horizontal axis in this view — looking along Yd)
    LEFT_WK_L = WALKWAY_LEFT_X                    # = 170mm (left walkway left edge)
    LEFT_WK_R = WALKWAY_LEFT_X + WALKWAY_W        # = 470mm (butt joint / near walkway start)
    PANEL_INNER = 1000   # representative swept X-reach of the cage at the door end (rev10: the
                         # panel + drum swing about the pivot, the cage sweeping roughly to here)
    SWEEP_OVER = PANEL_INNER - LEFT_WK_R          # = 530mm the cage sweeps past the X=470 butt joint into the vacated zone
    NEAR_WK_SHOW = 200   # show 200mm of near walkway past butt joint

    grate_bot = BRKT_ARM_Z   # = 65mm
    grate_top = BRKT_ARM_Z + WALKWAY_GRATE_T  # = 80mm

    # ── Figure ───────────────────────────────────────────────────────────────
    # View: looking along Yd axis (from near wall toward far wall).
    # X = horizontal axis (0 = cargo door end wall, positive into container)
    # Z = vertical axis (0 = floor)
    X_LO = -50
    X_HI = LEFT_WK_R + NEAR_WK_SHOW + 350  # room for near walkway + notes
    Z_LO = -190   # extra room at the bottom so the title block sits clear below the floor
    Z_HI = WALKWAY_H + 110

    fig, ax = plt.subplots(figsize=(18, 13))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((X_LO), (X_HI))
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Container floor ──────────────────────────────────────────────────────
    ax.add_patch(Rectangle(((X_LO), (-15)), (X_HI - X_LO), (15),
                            fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="///", zorder=2))

    # ── Processing tray — the RAISED pan on its support (as the 3D), cut at SEC_YD on the near deck, inboard of
    # the near-rim gutter (the floor is level across X; tray_floor_z) ──────────────────────────────────────
    SEC_YD = (PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W + WALKWAY_GRATE_WALL_GAP + WALKWAY_W) / 2   # 245
    tray_x = PROC_TRAY_X_L
    tray_floor_end = X_HI - 200
    tray_fz, rim_top = _tray_pan(ax, tray_x - TRAY_WALL, tray_floor_end, lambda x: tray_floor_z(x, SEC_YD),
                                 TRAY_WALL, TRAY_FLOOR_T)
    bx = (tray_floor_end)
    zz = np.linspace(0, tray_fz, 5)
    ax.plot([bx - 3, bx + 3, bx - 3, bx + 3, bx - 3],
            zz, color=C_OUT, lw=1.0, zorder=5)
    leader(ax, (tray_x), (rim_top - 4),
           (tray_x + 40), (rim_top - 8),
           f"TRAY RIM\n{fmt_mm(PROC_TRAY_RIM)}\n(304 SS)", color=C_TRAY, fs=5.5,
           ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, tray_x + 450, tray_fz / 2, tray_x + 470, -30,
           f"RAISED PAN on its support — floor Z{fmt_num(round(tray_fz, 1))} here\n(Z{fmt_num(PROC_TRAY_FLOOR_Z_LOW)} at the near rim, 1:200 up to the far rim)",
           color=C_DIM, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Floor-leg cantilever bracket carrying the grate inner edge (X470) ─────
    C_SUPPORT = "#D08020"
    legx = LEFT_WK_CANT_LEG_X
    post = LEFT_WK_CANT_POST
    fl, fw, ft = LEFT_WK_CANT_FOOT
    fx0 = LEFT_WK_CANT_FOOT_X0
    arm_z0 = LEFT_WK_CANT_ARM_Z0
    arm_x0 = legx + post / 2
    pt = FLOOR_PLATE_T
    # The sub-plate runs from the CARGO-DOOR SILL (X0) and BUTTS the processing-tray near edge (X=PROC_TRAY_X_L)
    # — it cannot pass under the tray; it carries the foot bolts (X130/170) and reaches the sill steel.
    sp_x0, sp_x1 = 0, PROC_TRAY_X_L
    ax.add_patch(Rectangle(((sp_x0), (0)), (sp_x1 - sp_x0), (pt),
                            fc=C_STEEL, ec=C_OUT, lw=0.9, zorder=4))           # floor-anchor SUB-PLATE (WF4a): door sill → butt the tray
    ax.text(sp_x0 + 4, pt + 4, "← SILL", fontsize=4.5, color=C_DIM, ha="left", va="bottom", **FONT)
    ax.text(sp_x1 - 4, pt + 4, "BUTT TRAY →", fontsize=4.5, color=C_DIM, ha="right", va="bottom", **FONT)
    _teks = [FLOOR_PLATE_MEMBER_X]
    for xx in _teks:                                                          # self-drillers: sub-plate -> the assumed cross-member
        ax.plot([xx, xx], [pt, -16], color=C_BOLT, lw=1.3, zorder=3)
        ax.plot(xx, -16, 'v', color=C_BOLT, ms=3, mew=0, zorder=3)
    ax.add_patch(Rectangle(((fx0), (pt)), (fl), (ft),
                            fc=C_SUPPORT, ec=C_OUT, lw=0.9, zorder=5))         # foot plate ON the sub-plate
    ax.add_patch(Rectangle(((legx - post / 2), (pt)), (post), (grate_bot - pt),
                            fc=C_SUPPORT, ec=C_OUT, lw=1.0, zorder=5))         # post, cut shorter by the plate thickness (deck Z unchanged)
    ax.add_patch(Rectangle(((arm_x0), (arm_z0)), (LEFT_WK_R - arm_x0),
                            (grate_bot - arm_z0), fc=C_SUPPORT, ec=C_OUT, lw=1.0, zorder=6))
    leader(ax, (legx - post / 2), (grate_bot * 0.5), (legx - 110), (grate_bot * 0.5),
           f"FLOOR-LEG CANTILEVER\nBRACKET (x5) - 2×2 post\non the sub-plate +\narm to X{LEFT_WK_CANT_STD_REACH} (SEE SHEET 6)",
           color=C_SUPPORT, fs=5, ha="center", va="center", arrow_style="-|>", font=FONT)
    # Spray beam passes under the arm tip (1½in square, rides the sloped tray floor — here at SEC_YD)
    ax.add_patch(Rectangle(((LEFT_WK_R), (spray_beam_bot_z(LEFT_WK_R, SEC_YD))), (SPRAY_BAR_BEAM_W),
                            (SPRAY_BAR_BEAM_H), fc="#C8D8E8", ec=C_OUT, lw=1.0, zorder=4))

    # ── Panel swing sweep (ghost) ────────────────────────────────────────────
    # The swinging cage sweeps X=0 to X=PANEL_INNER, bottom at Z=PANEL_FLOOR_GAP
    PANEL_Z_TOP = 250   # show enough of panel to be visible (not full height)
    ax.add_patch(Rectangle(((0), (PANEL_FLOOR_GAP)),
                            (PANEL_INNER), (PANEL_Z_TOP - PANEL_FLOOR_GAP),
                            fc="#CC4422", ec="#CC4422", lw=1.5, ls="--",
                            alpha=0.08, zorder=3))
    ax.add_patch(Rectangle(((0), (PANEL_FLOOR_GAP)),
                            (PANEL_INNER), (PANEL_Z_TOP - PANEL_FLOOR_GAP),
                            fc="none", ec="#CC4422", lw=1.5, ls="--",
                            alpha=0.5, zorder=8))
    # Panel bottom line (Z=80mm)
    ax.plot([(0), (PANEL_INNER)], [(PANEL_FLOOR_GAP), (PANEL_FLOOR_GAP)],
            color="#CC4422", lw=2.0, ls="--", alpha=0.6, zorder=8)
    ax.text((PANEL_INNER / 2), (PANEL_Z_TOP - 10),
            f"PANEL SWING SWEEP\n(rides Z={fmt_mm(PANEL_FLOOR_GAP)} over the Z{fmt_num(RWK_GRATE_Z)} brackets)",
            ha="center", va="top", fontsize=6, color="#CC4422",
            fontweight="bold", **FONT, alpha=0.7, zorder=15)

    # ── Left walkway grating (X=280 to X=580, removable lift-out) ────────────
    C_LEFT_WK = "#A8C8A8"   # green tint for removable section
    ax.add_patch(Rectangle(((LEFT_WK_L), (grate_bot)),
                            (WALKWAY_W), (WALKWAY_GRATE_T),
                            fc=C_LEFT_WK, ec=C_OUT, lw=1.5, zorder=7))
    # Bearing bars
    bar_spacing = 34.2
    bar_w = 3
    for x in np.arange(LEFT_WK_L + bar_w, LEFT_WK_R - bar_w, bar_spacing):
        ax.add_patch(Rectangle(((x), (grate_bot)),
                                (bar_w), (WALKWAY_GRATE_T),
                                fc="#8AAA8A", ec=C_OUT, lw=0.3, zorder=8))
    ax.text(((LEFT_WK_L + LEFT_WK_R) / 2), (grate_top + 4),
            f"LEFT WALKWAY GRATING\n({fmt_mm(WALKWAY_GRATE_T)}) \u2014 REMOVABLE LIFT-OUT",
            ha="center", va="bottom", fontsize=6.5, color="#206020",
            fontweight="bold", **FONT, zorder=15)

    # -- The grate inner edge (X470) bears on the cantilever-arm tip (Z115) -----
    ax.plot([(LEFT_WK_R - 60), (LEFT_WK_R)], [(grate_bot), (grate_bot)],
            color="#CC4400", lw=3.0, zorder=10)
    leader(ax, (LEFT_WK_R - 30), (grate_bot),
           (LEFT_WK_R - 150), (grate_bot - 65),
           f"GRATE INNER EDGE BEARS\nON THE ARM TIP (Z={fmt_num(grate_bot)})\nX={LEFT_WK_R} \u2014 LIFT TO REMOVE",
           color="#CC4400", fs=5.5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Near walkway grating (X=470 onward, standard gray) ───────────────────
    near_wk_start = LEFT_WK_R
    near_wk_end = near_wk_start + NEAR_WK_SHOW
    ax.add_patch(Rectangle(((near_wk_start), (grate_bot)),
                            (NEAR_WK_SHOW), (WALKWAY_GRATE_T),
                            fc=C_GRATE, ec=C_OUT, lw=1.2, zorder=7))
    # Bearing bars
    for x in np.arange(near_wk_start + bar_w, near_wk_end - bar_w, bar_spacing):
        ax.add_patch(Rectangle(((x), (grate_bot)),
                                (bar_w), (WALKWAY_GRATE_T),
                                fc="#909098", ec=C_OUT, lw=0.3, zorder=8))
    # Sawtooth break line on right edge (near walkway continues)
    bx = (near_wk_end)
    z_lo, z_hi = (grate_bot - 2), (grate_top + 2)
    zz = np.linspace(z_lo, z_hi, 7)
    ax.plot([bx - 3, bx + 3, bx - 3, bx + 3, bx - 3, bx + 3, bx - 3],
            zz, color=C_OUT, lw=1.0, zorder=10)
    ax.text((near_wk_start + NEAR_WK_SHOW / 2), (grate_top + 4),
            f"NEAR WALKWAY\n({fmt_mm(WALKWAY_GRATE_T)} GRATE)",
            ha="center", va="bottom", fontsize=5.5, color=C_OUT,
            **FONT, zorder=15)


    # ── Butt joint line at X=470 ─────────────────────────────────────────────
    ax.plot([(LEFT_WK_R), (LEFT_WK_R)], [(-5), (grate_top + 3)],
            color=C_OUT, lw=2.0, ls=(0, (5, 3)), zorder=9)
    ax.text((LEFT_WK_R), (-18),
            f"BUTT JOINT\nX={fmt_mm(LEFT_WK_R)}",
            ha="center", va="top", fontsize=6, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Panel swing reach past the butt joint (left walkway removed first) ────
    # rev10: the panel + drum swing ~56° about the pivot; the cage sweeps roughly to
    # X=PANEL_INNER (~1000), ~SWEEP_OVER (~530mm) PAST the X=470 butt joint — through
    # the zone the removable left walkway + edge beam have vacated, riding the Z130 gap.
    draw_dim_h(ax, (LEFT_WK_R), (PANEL_INNER), (grate_top + 45),
               f"{fmt_mm(SWEEP_OVER)} CAGE SWEEPS PAST X={LEFT_WK_R}\n(LEFT WALKWAY REMOVED FIRST)", fs=6.5, color="#CC4422", font=FONT)
    # Vertical guide line at the panel front face
    ax.plot([(PANEL_INNER), (PANEL_INNER)], [(0), (grate_top + 55)],
            color="#CC4422", lw=0.6, ls=":", alpha=0.5, zorder=3)
    ax.plot([(LEFT_WK_R), (LEFT_WK_R)], [(grate_top + 5), (grate_top + 55)],
            color="#CC4422", lw=0.6, ls=":", alpha=0.5, zorder=3)

    # ── Left walkway span dimension ──────────────────────────────────────────
    draw_dim_h(ax, (LEFT_WK_L), (LEFT_WK_R), (grate_top + 45),
               f"{fmt_mm(WALKWAY_W)} LEFT WALKWAY", fs=7, font=FONT)

    # ── Height dimensions (right side) ───────────────────────────────────────
    dim_x = near_wk_end + 40
    # Grate top
    draw_dim_v(ax, (dim_x-30), (0), (grate_top),
               f"{fmt_mm(round(grate_top))}\nDECK", fs=6, right=True, font=FONT)
    # Beam ledge height (grating bears here)
    draw_dim_v(ax, (dim_x), (0), (BRKT_ARM_Z),
               f"{fmt_mm(BRKT_ARM_Z)}\nLEDGE", fs=6, right=True, font=FONT)
    # Tray rim (rides the raised pan floor)
    draw_dim_v(ax, (tray_x + 10), (tray_fz), (rim_top),
               f"{fmt_mm(PROC_TRAY_RIM)}", fs=6, right=True,
               color=C_TRAY, font=FONT)
    # Panel bottom
    draw_dim_v(ax, (LEFT_WK_L - 200), (0), (PANEL_FLOOR_GAP),
               f"{fmt_mm(PANEL_FLOOR_GAP)} PANEL BOTTOM", fs=5.5, right=False,
               color="#CC4422", font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes_x = (20)
    notes_top = (-50)
    notes = [
        "LEFT WALKWAY \u2014 LIFT-OUT GRATE:",
        f"1. NO wall brackets \u2014 panel occupies end wall.",
        f"2. Inner edge (X={LEFT_WK_R}): carried by FLOOR-LEG CANTILEVER arms (5 brackets; 3 extend to X{LEFT_WK_CANT_WIDE_REACH} on the punch-out). See sheets 5/6.",
        f"3. Brackets bolted to the floor plate outboard of the tray (X<{LEFT_WK_L}) \u2014 zero tray/wall contact.",
        f"4. The arm soffit (Z{fmt_num(LEFT_WK_CANT_ARM_Z0)}) clears the spray beam by >={fmt_mm(_SOFFIT_BEAM_LEG)} and the tray rim by >={fmt_mm(_SOFFIT_RIM_LEG)} over the sloped tray.",
        f"5. Panel + drum swing {SWING_LOCK_DEG}\u00b0 about the pivot; the cage sweeps ~{fmt_mm(SWEEP_OVER)} past the X={LEFT_WK_R} butt joint (rides Z{PANEL_FLOOR_GAP}, clears the Z{fmt_num(RWK_GRATE_Z)} brackets).",
        f"6. The grate lifts out before the swing; the floor brackets stay bolted (permanent). No kerb.",
        f"7. Section at Yd{fmt_num(SEC_YD)} (inboard of the near-rim gutter). Near-deck hold-down clips (WF5): Sheet 2 note 7.",
    ]
    draw_notes(ax, notes, notes_x, notes_top, spacing=8, fs=7, width=700, font=FONT)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 4 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="DETAIL B \u2014 LEFT WALKWAY BUTT JOINT AND PANEL CLEARANCE",
                scale_note=f"Axes in mm \u00b7 SECTION AT Yd{fmt_num(SEC_YD)}, VIEW ALONG Yd (NEAR \u2192 FAR)",
                height=0.10)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet4.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet4.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 5 — Detail C: Left Walkway Support System
#
# Plan (looking down) of the left-walkway support: 5 floor-standing CANTILEVER
#   brackets (LEFT_WK_CANT_*) along Yd — each a foot plate bolted to the floor plate
#   just outboard of the tray L edge (X<280) + a vertical post to the grate bottom +
#   a cantilever arm reaching IN over the tray to the grate inner edge (X=580). The 3
#   on the drum-exit punch-out (Yd 800–1560) get EXTENDED 4×1 arms to X=880.
# View: looking DOWN — Yd runs right → left (near wall Yd0 at the RIGHT, as hinged-panel Sheets 1/2),
#   X up the page toward the tray.
# Zero processing tray contact — all supports outside or above the tray; the arm
# underside (Z≈90) clears the full-width spray-bar top and the tray rim.
# Scale ≈ 3.5:1 for clarity.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet5():
    """Sheet 5 - Detail C: Left walkway support SYSTEM (plan, looking down).
    The 5 floor-leg cantilever brackets along Yd carry the removable grate; the 3 on
    the drum-exit punch-out (Yd 800-1560) have EXTENDED arms to X880. The spray bar
    travels under the grate (X>=580); the brackets are bolted to the floor plate (X<280)."""
    C_SUPPORT = "#D08020"
    C_LEFT_WK = "#A8C8A8"
    legx = LEFT_WK_CANT_LEG_X                 # 250
    post = LEFT_WK_CANT_POST                  # 50
    fl, fw, ft = LEFT_WK_CANT_FOOT
    fx0  = LEFT_WK_CANT_FOOT_X0               # 110
    aw_s, aw_w = LEFT_WK_CANT_ARM_W, LEFT_WK_CANT_ARM_W_WIDE   # 50.8 (2×1) / 101.6 (4×1, IBC/OSHA)
    std, wide = LEFT_WK_CANT_STD_REACH, LEFT_WK_CANT_WIDE_REACH  # 580 / 880 tip X
    arm_x0 = legx + post / 2                  # 275
    wyl, wyr = WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R    # 800, 1560
    tray_x = PROC_TRAY_X_L                    # 280
    lwx = WALKWAY_LEFT_X                      # 280
    yds = LEFT_WK_CANT_LEG_YDS                # (250,800,1180,1560,2110)

    fig, ax = plt.subplots(figsize=(18, 8.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(2460, -110)                   # Yd (along the walkway), reversed: near wall Yd0 at the RIGHT → seen from above
    ax.set_ylim(-360, 980)                    # X (reach toward the tray)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(1181, 955, "DETAIL C - LEFT WALKWAY SUPPORT + DRUM-EXIT PUNCH-OUT (plan, looking down)",
            ha="center", va="bottom", fontsize=9, color=C_OUT, fontweight="bold", **FONT)

    # Spray-bar travel zone (X>=580, under the grate)
    ax.add_patch(Rectangle((0, std), C_WID, 980 - std, fc="#EAF2FA", ec="none", zorder=1))
    ax.text(2080, (std + wide) / 2, "SPRAY BAR travels here\n(under the grate, on the sloped floor)",
            ha="center", va="center", fontsize=6, color="#3A7AB0", style="italic", zorder=2)
    # Tray rim line at X=280
    ax.plot([0, C_WID], [tray_x, tray_x], color=C_TRAY, lw=1.6, zorder=3)
    ax.text(C_WID + 85, legx - 8, f"TRAY RIM (X{fmt_num(PROC_TRAY_X_L)})\ntray + spray bar STAY at floor level",
            ha="left", va="top", fontsize=5.5, color=C_TRAY, zorder=3)

    # Grate footprint + drum-exit punch-out
    ax.add_patch(Rectangle((0, lwx), C_WID, std - lwx, fc=C_LEFT_WK, ec=C_OUT, lw=1.0, alpha=0.5, zorder=2))
    tyl, tyr = WALKWAY_LEFT_TAB_YD_L, WALKWAY_LEFT_TAB_YD_R    # grate tab: half an arm past the end extended arms
    ax.add_patch(Rectangle((tyl, std), tyr - tyl, wide - std, fc=C_LEFT_WK, ec=C_OUT, lw=1.0, alpha=0.62, zorder=2))
    ax.text(450, (lwx + std) / 2, f"LEFT WALKWAY GRATE\n({fmt_mm(WALKWAY_W)}, removable lift-out)",
            ha="center", va="center", fontsize=7, color="#206020", fontweight="bold", zorder=5)
    ax.text(990, (std + wide) / 2, f"DRUM-EXIT\nPUNCH-OUT\n{WALKWAY_LEFT_WIDE_W}×{fmt_mm(WALKWAY_LEFT_TAB_YD_R - WALKWAY_LEFT_TAB_YD_L)}\n(lift-out landing\nat the light-lock\nexit)",
            ha="center", va="center", fontsize=6, color="#206020", fontweight="bold", zorder=5)

    # The 5 floor-leg cantilever brackets
    for i, y in enumerate(yds, 1):
        wb = wyl <= y <= wyr
        reach = wide if wb else std
        aw = aw_w if wb else aw_s
        ax.add_patch(Rectangle((y - fw / 2, fx0), fw, fl, fc=C_SUPPORT, ec=C_OUT, lw=0.7, alpha=0.45, zorder=6))
        ax.add_patch(Rectangle((y - post / 2, legx - post / 2), post, post, fc=C_SUPPORT, ec=C_OUT, lw=1.0, zorder=8))
        ax.add_patch(Rectangle((y - aw / 2, arm_x0), aw, reach - arm_x0, fc=C_SUPPORT, ec=C_OUT, lw=1.0, zorder=7))

    # Callouts: one standard + one widened bracket
    leader(ax, yds[0], legx, yds[0] - 210, legx - 70,
           f"FLOOR-LEG CANTILEVER\nBRACKET (x5) - 2×2 post\non the plate + 2×1 arm to X{fmt_num(std)}",
           color=C_SUPPORT, fs=6, ha="center", va="top", arrow_style="-|>", font=FONT)
    leader(ax, 1180 - LEFT_WK_CANT_ARM_W_WIDE / 2, arm_x0 + 60, 1000, arm_x0 - 130,
           f"{fmt_in(LEFT_WK_CANT_ARM_W_WIDE)[:-2]}×{fmt_in(WALKWAY_BRACKET_ARM_H)[:-2]} arm (punch-out)\nSF {ARM_SF['leg_wide']:.2f}",
           color=C_SUPPORT, fs=6, ha="center", va="top", arrow_style="-|>", font=FONT)

    # Bracket Yd spacing chain (along the bottom)
    chain_x = 60
    pts = [0] + list(yds) + [C_WID]
    for a, b in zip(pts[:-1], pts[1:]):
        draw_dim_h(ax, a, b, chain_x, f"{fmt_mm(round(b - a))}", fs=5.5, above=False, font=FONT)
    ax.text(1181, chain_x - 26, f"BRACKET Yd SPACING (3 land on the punch-out: {wyl} / {yds[2]} / {wyr})",
            ha="center", va="top", fontsize=6, color=C_OUT, **FONT)

    # Reach dims (near-wall side — page right)
    draw_dim_v(ax, -55, legx, std, f"{fmt_mm(std - legx)} std (post CL)", fs=5.5, right=True, font=FONT)
    draw_dim_v(ax, -100, legx, wide, f"{fmt_mm(wide - legx)} wide (post CL)", fs=5.5, right=True, font=FONT)
    # Punch-out tab Yd extent + the ear past each end arm's centerline
    draw_dim_h(ax, tyl, tyr, wide + 30, f"{fmt_mm(tyr - tyl)} punch-out tab", fs=6, font=FONT)
    for a, b in ((tyl, wyl), (wyr, tyr)):
        draw_dim_h(ax, a, b, wide - 30, f"{fmt_stock(WALKWAY_LEFT_TAB_EAR)}", fs=5, above=False, font=FONT, lbl_bg=True)

    notes = [
        "FLOOR-LEG CANTILEVER SUPPORT:",
        f"1. {len(LEFT_WK_CANT_LEG_YDS)} brackets bolted to the floor plate (leg X{LEFT_WK_CANT_LEG_X}) - zero tray/wall contact.",
        f"2. foot plate + 2×2×0.120in post + 2×1×0.120in arm (top Z{WALKWAY_H - WALKWAY_GRATE_T}) to grate edge X{fmt_num(std)}.",
        f"3. 3 punch-out brackets EXTEND to X{fmt_num(wide)} on {LEG_TUBE_WIDE} arms (IBC/OSHA SF {ARM_SF['leg_wide']:.2f}).",
        f"4. arms clear the traveling spray beam by >={fmt_mm(_SOFFIT_BEAM_LEG)} and the tray rim by >={fmt_mm(_SOFFIT_RIM_LEG)}; zero tray contact.",
        f"5. DRUM-EXIT PUNCH-OUT: deck deepened to {fmt_mm(WALKWAY_LEFT_WIDE_W)} over Yd{fmt_num(WALKWAY_LEFT_TAB_YD_L)}–{fmt_num(WALKWAY_LEFT_TAB_YD_R)} — landing at the"
        f" light-lock exit, on the 3 extended (X{fmt_num(wide)}) brackets; the tab runs {fmt_stock(WALKWAY_LEFT_TAB_EAR)} past the end arms' centerlines (Yd{wyl} / {wyr}), covering them.",
        "6. grate + punch-out lift out together before panel transport; brackets stay floor-bolted."
        " No kerb. Bracket section on Sheet 6.",
    ]
    draw_notes(ax, notes, C_WID - 10, -25, spacing=24, fs=6, ha="left", width=950, font=FONT)

    title_block(ax, "SHEET 5 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="DETAIL C - LEFT WALKWAY FLOOR-LEG SUPPORT + DRUM-EXIT PUNCH-OUT",
                scale_note="Axes in mm . PLAN (looking down)",
                height=0.07)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet5.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet5.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 6 — Detail D: Left Walkway Floor-Leg Cantilever Bracket (section)
#
# Section through one floor-leg bracket (X-Z, looking along Yd): foot plate on the
# floor-anchor sub-plate outside the tray + 2×2 post + arm reaching IN over the
# floor-level spray bar to the grate inner edge. The foot plate is drawn on Sheet 11.
# ===============================================================================
def sheet6():
    """Sheet 6 — Detail D: Left walkway FLOOR-LEG CANTILEVER bracket, section looking along Yd."""
    C_BOLT = "#505058"
    C_SB = "#C8D8E8"                          # spray bar (aluminum)
    legx = LEFT_WK_CANT_LEG_X                # 140
    post = LEFT_WK_CANT_POST                 # 50
    fl, fw, ft = LEFT_WK_CANT_FOOT
    fx0 = LEFT_WK_CANT_FOOT_X0               # 38
    arm_z0 = LEFT_WK_CANT_ARM_Z0             # 75
    grate_bot = WALKWAY_H - WALKWAY_GRATE_T  # 115
    grate_top = WALKWAY_H                    # 130
    std_reach = LEFT_WK_CANT_STD_REACH       # 470
    arm_x0 = legx + post / 2                 # 165
    nb = LEFT_WK_CANT_FOOT_BOLT_N            # 4
    yd_s = _LEG_WORST_YD                     # section at the highest-floor bracket (worst clearance)
    floor_at = lambda x: tray_floor_z(x, yd_s)
    sb0 = floor_at(std_reach) + SPRAY_BAR_BEAM_BOT_RISE   # the spray beam rides the sloped pan floor
    sb1 = spray_beam_top_z(std_reach, yd_s)
    post_z0 = FLOOR_PLATE_T + ft             # the post stands on the foot plate, on the sub-plate (as the 3D)

    fig, axA = plt.subplots(figsize=(13, 9))
    fig.patch.set_facecolor(BG); axA.set_facecolor(BG)
    axA.set_aspect("equal"); axA.axis("off")

    TX = PROC_TRAY_X_L                 # real tray LEFT edge (280) — the floor-leg post/arm sit outboard/over it
    XW = int(std_reach + 120)          # view width — reach to the arm tip (grate inner edge) + margin
    axA.set_xlim(0, XW)
    axA.set_ylim(-175, 205)
    axA.text(XW / 2, 196, f"FLOOR-LEG CANTILEVER BRACKET (section at the Yd{yd_s} bracket, looking along Yd)",
             ha="center", va="bottom", fontsize=8, color=C_OUT, fontweight="bold", **FONT)
    # Container floor ply (hatched)
    ply = CONTAINER_FLOOR_PLY_T
    axA.add_patch(Rectangle((0, -ply), XW, ply, fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="///", zorder=2))
    # Processing tray — the RAISED pan (floor rises 1:200 toward the far rim), near-left rim wall at X=TX
    tray_fz, rim_top = _tray_pan(axA, TX, XW, floor_at, 4, 2)
    axA.add_patch(Rectangle((TX + 4, tray_fz), XW - (TX + 4), PROC_TRAY_RIM - 8, fc="#BFE0F0", ec="none", alpha=0.45, zorder=2))
    leader(axA, TX + 2, rim_top, TX + 70, rim_top - 22,
           f"PROCESSING TRAY RIM — top Z{fmt_num(rim_top)} on the raised pan,\n{fmt_mm(_SOFFIT_RIM_LEG)} under the arm soffit",
           color=C_OUT, fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT, lbl_bg=True)
    # Foot plate (on the floor plate, outboard of the tray)
    pt = FLOOR_PLATE_T
    # The sub-plate runs from the CARGO-DOOR SILL (X0, guaranteed bottom-end-rail steel) and BUTTS the
    # processing-tray near edge (X=TX) — it cannot pass under the tray. It carries the foot bolts (X130/170).
    sp_x0, sp_x1 = 0, TX
    axA.add_patch(Rectangle((sp_x0, 0), sp_x1 - sp_x0, pt, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=5))  # floor-anchor SUB-PLATE (WF4a): door sill → tray edge
    axA.text(sp_x0 + 4, pt + 5, "← CARGO-DOOR SILL", fontsize=4.6, color=C_DIM, ha="left", va="bottom", **FONT)
    axA.text(sp_x1 + 10, pt + 5, "← BUTTS TRAY", fontsize=4.6, color=C_DIM, ha="left", va="bottom", zorder=6, bbox=LBL_BG, **FONT)
    axA.add_patch(Rectangle((fx0, pt), fl, ft, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))              # foot plate ON the sub-plate
    # Post 50x50 (sub-plate top to grate bottom) — cut shorter by the plate thickness
    axA.add_patch(Rectangle((legx - post / 2, post_z0), post, grate_bot - post_z0, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))
    leader(axA, legx - post / 2, grate_bot * 0.55, legx - 70, grate_bot * 1.25,
           f"2×2×0.120in STEEL\nSHS POST\n(on the foot plate, outside tray)\nWW7 post→foot · {_WW['WW7'].replace(', ', ',\n')}",
           color=C_OUT, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)
    rib_l, rib_h, _ = LEFT_WK_CANT_RIB
    rx, rz, sn = legx - post / 2, pt + ft, LEFT_WK_CANT_RIB_SNIPE
    axA.add_patch(Polygon([(rx - sn, rz), (rx - rib_l, rz), (rx - rib_l, rz + LEFT_WK_CANT_RIB_TIP_H), (rx, rz + rib_h), (rx, rz + sn)],
                          fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=6))        # rib, foot to post (WW12)
    # Cantilever arm (Z75-115) reaching to the grate inner edge (X470)
    axA.add_patch(Rectangle((arm_x0, arm_z0), std_reach - arm_x0, grate_bot - arm_z0,
                            fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=7))
    leader(axA, 245, arm_z0 + 20, 230, arm_z0 + 75,
           f"CANTILEVER ARM {LEG_TUBE}\n(top Z{fmt_num(grate_bot)}, {fmt_in(WALKWAY_BRACKET_ARM_H)} deep); punch-out arms\nEXTEND to X{fmt_num(LEFT_WK_CANT_WIDE_REACH)} on a {fmt_in(LEFT_WK_CANT_ARM_W_WIDE)[:-2]}×{fmt_in(WALKWAY_BRACKET_ARM_H)[:-2]}\nWW6 arm→post · {_WW['WW6']}",
           color=C_OUT, fs=5.5, ha="center", va="bottom", arrow_style="-|>", font=FONT)
    # Grate (sits on the arm/post tops)
    axA.add_patch(Rectangle((TX, grate_bot), std_reach - TX, grate_top - grate_bot,
                            fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="xx", alpha=0.85, zorder=8))
    leader(axA, 430, grate_top, 445, grate_top + 30, f"{fmt_mm(WALKWAY_GRATE_T)} GRATE (lift-out)",
           color=C_OUT, fs=5.5, ha="center", va="bottom", arrow_style="-|>", font=FONT)
    # Spray bar (passes UNDER the arm tip — 40×25 SS RHS, rides the sloped tray floor)
    axA.add_patch(Rectangle((std_reach, sb0), SPRAY_BAR_BEAM_W, sb1 - sb0, fc=C_SB, ec=C_OUT, lw=1.2, zorder=5))
    leader(axA, std_reach + SPRAY_BAR_BEAM_W - 4, sb1, std_reach + 60, sb1 + 30,
           f"SPRAY BAR ({fmt_in(SPRAY_BAR_BEAM_W)} SQ SS)\n(rides the sloped floor)",
           color=C_OUT, fs=5.5, ha="left", va="bottom", arrow_style="-|>", font=FONT)
    # The key clearance: arm underside over the spray-bar top (computed from the constants)
    draw_dim_v(axA, std_reach + 5, sb1, arm_z0, "", fs=6, right=True, font=FONT)
    axA.text(std_reach + SPRAY_BAR_BEAM_W + 6, (sb0 + sb1) / 2, f"SPRAY-BAR\nCLEARANCE\n{fmt_mm(_SOFFIT_BEAM_LEG)} ABOVE\nTHE BAR (Yd{yd_s},\nworst bracket)", ha="left", va="center",
             fontsize=5, color="#208020", fontweight="bold", **FONT)
    # WF4a — self-drillers hold the sub-plate to the cross-member assumed under its door side (drive from above).
    _teks = [FLOOR_PLATE_MEMBER_X]
    for xx in _teks:
        axA.plot([xx, xx], [pt, -ply - 4], color=C_BOLT, lw=1.5, zorder=4)          # TEK shaft through the floor ply
        axA.plot(xx, -ply - 4, 'v', color=C_BOLT, ms=4, mew=0, zorder=4)            # drill point (WF4a; see note 2)
    # WF4b — foot → the sub-plate's tapped holes (M12×30, drive from above, 2 of 4 visible; outboard, clear of the post).
    # The bolt runs on through the plate into a relief drilled in the floor ply before the plate is laid.
    for dx in LEFT_WK_CANT_FOOT_BOLT_DX:
        ax_ = fx0 + dx
        axA.add_patch(Rectangle((ax_ - FLOOR_RELIEF_D / 2, -FLOOR_RELIEF_DEPTH), FLOOR_RELIEF_D, FLOOR_RELIEF_DEPTH,
                                fc=BG, ec=C_OUT, lw=0.8, zorder=3))                                   # relief in the ply
        axA.add_patch(Rectangle((ax_ - M12_HEX_AF / 2, pt + ft), M12_HEX_AF, M12_HEAD_K, fc=C_BOLT, ec=C_OUT, lw=0.9, zorder=9))  # hex head on the foot
        axA.add_patch(Rectangle((ax_ - M12_D / 2, pt + ft - FLOOR_BOLT_L), M12_D, FLOOR_BOLT_L, fc=C_BOLT, ec=C_OUT, lw=0.6, zorder=8))  # M12×30 shank
    leader(axA, fx0 + LEFT_WK_CANT_FOOT_BOLT_DX[0] - FLOOR_RELIEF_D / 2, -FLOOR_RELIEF_DEPTH / 2, 8, -58,
           f"WF4b M12×{FLOOR_BOLT_L} into the plate's tapped hole;\n{fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} RELIEF in the ply under each · WF4a screw at X{FLOOR_PLATE_MEMBER_X}",
           color=C_OUT, fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT)
    # Load arrow at the arm tip
    axA.annotate("", xy=(std_reach - 6, grate_top + 4), xytext=(std_reach - 6, grate_top + 30),
                 arrowprops=dict(arrowstyle="-|>", color="#208020", lw=2.0))
    # Key vertical dims
    draw_dim_v(axA, 55, 0, grate_bot, f"{fmt_mm(grate_bot)}", fs=6, right=False, font=FONT)
    draw_dim_h(axA, legx, std_reach, arm_z0 - 16, f"{fmt_mm(std_reach - legx)} reach (post CL)", fs=6, above=True, font=FONT)
    # Foot plate length + the post's cut length (foot top → grate bottom) — fab dims
    draw_dim_v(axA, legx - 14, post_z0, grate_bot, f"{fmt_mm(grate_bot - post_z0)} POST", fs=5.5,
               right=False, lbl_bg=True, font=FONT)
    draw_dim_h(axA, fx0, fx0 + fl, -ply - 12, f"{fmt_mm(fl)} FOOT", fs=5.5, above=False, font=FONT)

    # ── Notes ──
    notes = [
        f"FLOOR-LEG CANTILEVER BRACKET (x{len(LEFT_WK_CANT_LEG_YDS)}, at Yd {'/'.join(str(y) for y in LEFT_WK_CANT_LEG_YDS)}):",
        f"1. Bolted to the floor outside the tray (X<{PROC_TRAY_X_L}) — ZERO tray contact, ZERO wall fixings.",
        f"2. 2×2×0.120in steel SHS post, {fmt_mm(grate_bot - post_z0)} (foot top Z{fmt_num(post_z0)} to grate bottom Z{grate_bot}) + {nb}x M12×{FLOOR_BOLT_L} per foot into the floor-anchor SUB-PLATE's tapped holes (WF4b), each over a {fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply before the plate is laid; the plate is screwed to a cross-member assumed at X{FLOOR_PLATE_MEMBER_X} (WF4a; §5.2); a {fmt_num(LEFT_WK_CANT_RIB[0])} × {fmt_mm(LEFT_WK_CANT_RIB[1])} rib braces the foot (WW12). Foot plate: Sheet 11.",
        f"3. Arm top Z{fmt_num(grate_bot)} ({LEG_TUBE}, {fmt_in(WALKWAY_BRACKET_ARM_H)} deep) carries the grate inner edge (X{fmt_num(LEFT_WK_CANT_STD_REACH)}); the 3 punch-out brackets EXTEND to X{fmt_num(LEFT_WK_CANT_WIDE_REACH)} on a {LEG_TUBE_WIDE} arm (IBC/OSHA SF {ARM_SF['leg_wide']:.2f}).",
        f"4. The arm soffit (Z{fmt_num(arm_z0)}) clears the traveling spray beam by >={fmt_mm(_SOFFIT_BEAM_LEG)} and the tray rim by >={fmt_mm(_SOFFIT_RIM_LEG)}"
        f" — worst at the Yd{yd_s} bracket, where the 1:{round(1 / PROC_TRAY_SLOPE)} pan floor is highest (drawn).",
        "5. The grate lifts out for transport; the brackets stay bolted (permanent).",
    ]
    draw_notes(axA, notes, 4, -ply - 52, spacing=9, fs=6.5, ha="left", wrap=110, width=XW - 8, font=FONT)

    title_block(axA, "SHEET 6 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="DETAIL D — LEFT FLOOR-LEG CANTILEVER BRACKET (FOOT PLATE: SHEET 11)",
                scale_note="Axes in mm · SECTION LOOKING ALONG Yd",
                height=0.07)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet6.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet6.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 7 — Widened Bracket Cross-Section (EP/Battery Zone)
#
# Single-panel cross-section of the 510mm cantilever bracket at every rib of
# the near-walkway widened section (EP/battery zone). WALKWAY_WIDE_BRACKET_T plate, 200mm vertical
# leg, 4× M12 rectangular bolt pattern (plate face on Sheet 11). Same view
# orientation as Sheet 2 (looking along X axis), wider viewport for the 510mm arm.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet7():

    # ── Structural dimensions ────────────────────────────────────────────────
    TRAY_WALL  = 3
    TRAY_FLOOR = 2
    CORR_DEPTH = CONTAINER_CORRUGATION_DEPTH
    WALL_T     = CONTAINER_WALL_SHEET_T
    BRKT_ARM_H = WALKWAY_H - WALKWAY_GRATE_T   # 65mm
    BRKT_T     = WALKWAY_BRACKET_T              # standard, for reference
    BRKT_VERT  = WALKWAY_BRACKET_H              # 150mm (standard, for reference)
    REINF_T    = WALKWAY_REINF_T_WIDE
    TRAY_RIM_YD = PROC_TRAY_YD_NEAR            # 80mm

    W_BRKT_T    = WALKWAY_WIDE_BRACKET_T
    W_BRKT_VERT = WALKWAY_WIDE_BRACKET_H        # 200mm vertical leg
    W_ARM_W     = WALKWAY_ARM_REACH_WIDE        # 510mm arm reach (grate inner edge)
    W_ARM_DEPTH = WALKWAY_BRACKET_ARM_H         # 25.4 — arm is a 3×1×0.120 tube
    w_arm_bot   = BRKT_ARM_H - W_ARM_DEPTH       # Z89.6
    W_GUSSET    = WALKWAY_GUSSET_REACH

    # ── Figure ───────────────────────────────────────────────────────────────
    YD_LO = -120
    YD_HI = W_ARM_W + 180
    Z_LO  = -70
    Z_HI  = W_BRKT_VERT + 80

    fig, ax = plt.subplots(figsize=(15, 9))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.set_ylim((Z_LO), (Z_HI))
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((YD_HI / 2), (Z_HI - 5),
            "WIDENED BRACKET CROSS-SECTION (LOOKING ALONG X)",
            ha="center", va="top", fontsize=8, color=C_OUT,
            fontweight="bold", **FONT, zorder=15)

    # ── Container floor ──────────────────────────────────────────────────────
    ax.add_patch(Rectangle(((YD_LO), (-15)), (YD_HI - YD_LO), (15),
                            fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="///", zorder=2))

    # ── Corrugated wall: ONE 1.6mm sheet; the section cuts an inward rib, so the outer
    # crests the reinforcing plate is welded to lie out of plane. Crush sleeves fill the gap. ──
    wall_z_top = Z_HI
    ax.add_patch(Rectangle(((-WALL_T), (0)),
                            (WALL_T), (wall_z_top),
                            fc="#909098", ec=C_OUT, lw=1.2, zorder=3, hatch="///"))
    ax.add_patch(Rectangle(((-CORR_DEPTH), (0)),
                            (CORR_DEPTH - WALL_T), (wall_z_top),
                            fc="#F0F0F0", ec="none", lw=0, zorder=2))
    ax.plot([(-CORR_DEPTH), (-CORR_DEPTH)], [(0), (wall_z_top)],
            color=C_DIM, lw=0.6, ls="--", zorder=3)
    ax.plot([(0), (0)], [(0), (wall_z_top)],
            color=C_OUT, lw=2.0, zorder=4)
    leader(ax, (-WALL_T / 2), (wall_z_top - 12), (-CORR_DEPTH - 45), (wall_z_top - 12),
           f"CORRUGATED WALL — ONE {fmt_mm(CONTAINER_WALL_SHEET_T)}\nCORTEN SHEET (OUTER CRESTS\nOUT OF PLANE)",
           color=C_DIM, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)
    leader(ax, (-CORR_DEPTH / 2), (WALKWAY_BRACKET_UPPER_BOLT_Z + WALL_SLEEVE_OD / 2), (-CORR_DEPTH - 45), (wall_z_top - 45),
           f"CRUSH SLEEVE {fmt_stock(WALL_SLEEVE_OD)} OD\nDOM, {fmt_dia(WALL_SLEEVE_ID)} BORE, ×≈{fmt_mm(round(WALL_SLEEVE_L))}\n— CUT TO MEASURED DEPTH",
           color=C_DIM, fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)

    reinf_yd = -CORR_DEPTH - REINF_T
    ax.add_patch(Rectangle(((reinf_yd), (WALKWAY_REINF_Z0)),
                            (REINF_T), (WALKWAY_REINF_H),
                            fc=C_REINF, ec=C_OUT, lw=1.0, zorder=4))
    leader(ax, (reinf_yd - 1), (WALKWAY_REINF_H * 0.6),
           (reinf_yd - 8), (WALKWAY_REINF_H * 0.54),
           f"REINF. PLATE\n{fmt_mm(WALKWAY_REINF_W)}\n× {fmt_in(WALKWAY_REINF_H)} × {fmt_in(REINF_T)}\n(EXTERIOR)\nWW4 {_WW['WW4'].split(',')[0]}",
           color=C_REINF, fs=5.5,
           ha="right", va="center", arrow_style="-|>", font=FONT)

    # ── Processing tray (raised pan, falls 1:200 toward the near rim) ────────
    tray_floor_end = YD_HI - 20
    gz = tray_gutter_floor_z(WALKWAY_NEAR_WIDE_X_L)
    tray_fz, rim_top = _tray_pan(ax, TRAY_RIM_YD - TRAY_WALL, tray_floor_end,
                                 lambda yd: tray_floor_z(0, yd), TRAY_WALL, TRAY_FLOOR,
                                 gutter=(tray_gutter_w(WALKWAY_NEAR_WIDE_X_L), gz))
    leader(ax, TRAY_RIM_YD, rim_top - 4, TRAY_RIM_YD + 38, rim_top - 15,
           f"TRAY RIM {fmt_mm(PROC_TRAY_RIM)}", color=C_TRAY, fs=6,
           ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, TRAY_RIM_YD + PROC_TRAY_GUTTER_W * 0.6, gz, TRAY_RIM_YD + PROC_TRAY_GUTTER_W * 0.6 + 40, -40,
           f"NEAR-RIM GUTTER {fmt_mm(tray_gutter_w(WALKWAY_NEAR_WIDE_X_L))} WIDE\nfloor Z{fmt_num(round(gz, 1))} at X{WALKWAY_NEAR_WIDE_X_L} →\n"
           f"Z{fmt_num(PROC_TRAY_GUTTER_Z_CENTER)} at the X{PROC_TRAY_DRAIN_X} pickup",
           color=C_TRAY, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT, lbl_bg=True)

    # Tray water level
    water_h = tray_fz + 15
    wave_x = np.linspace((TRAY_RIM_YD + 5), (tray_floor_end - 10), 40)
    wave_y = (water_h) + 3 * np.sin(wave_x * 0.08)
    ax.plot(wave_x, wave_y, color="#4080C0", lw=1.0, alpha=0.6, zorder=4)

    # ── Widened cantilever bracket ───────────────────────────────────────────
    brkt_arm_z = BRKT_ARM_H

    # 1. Vertical mounting plate (W_BRKT_T thick, 200mm tall)
    ax.add_patch(Rectangle(((0), (0)),
                            (W_BRKT_T), (W_BRKT_VERT),
                            fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=6, alpha=0.85))

    # 2. Horizontal arm — butts the plate face, tip under the grate inner edge
    ax.add_patch(Rectangle(((W_BRKT_T), (w_arm_bot)),
                            (W_ARM_W - W_BRKT_T), (W_ARM_DEPTH),
                            fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=6, alpha=0.85))
    ax.plot([(W_BRKT_T), (W_ARM_W)], [(brkt_arm_z), (brkt_arm_z)],
            color=C_OUT, lw=2.0, zorder=7)

    # 3. Gusset underneath arm — back edge ON the plate inner face (Yd=W_BRKT_T), not through the plate
    gusset_verts = [
        ((W_BRKT_T), (0)),
        ((W_BRKT_T), (w_arm_bot)),
        ((W_GUSSET), (w_arm_bot)),
    ]
    ax.add_patch(Polygon(gusset_verts, closed=True,
                         fc=C_BRKT, ec=C_OUT, lw=1.2, zorder=5, alpha=0.85))
    ax.plot([(W_BRKT_T), (W_GUSSET)], [(0), (w_arm_bot)],
            color=C_OUT, lw=1.5, zorder=6)

    # Weld marks (walkway-report §10.2): WW2 = arm → leg at the arm root, WW3 = gusset → leg + gusset → arm
    weld_x = W_BRKT_T + (W_GUSSET - W_BRKT_T) / 3
    ax.plot([(weld_x - 4), (weld_x), (weld_x + 4)],
            [(w_arm_bot), (w_arm_bot - 5), (w_arm_bot)],
            color="#CC4400", lw=1.5, zorder=8)
    leader(ax, W_BRKT_T, (w_arm_bot + brkt_arm_z) / 2, W_BRKT_T + 14, (w_arm_bot + brkt_arm_z) / 2,
           f"WW2 · {_WW['WW2']}", color="#CC4400", fs=5, ha="left", va="center", arrow_style="-|>", font=FONT,
           lbl_bg=True)
    leader(ax, weld_x, w_arm_bot - 5, W_BRKT_T + 4, w_arm_bot - 24,
           f"WW3 · {_WW['WW3']}", color="#CC4400", fs=5, ha="left", va="center", arrow_style="-|>", font=FONT,
           lbl_bg=True)

    # ── Through-bolts (4× M12 rectangular pattern: 2 lower + 2 upper) — the full WF2 stack ──
    bolt_z_lo = WALKWAY_BRACKET_BOLT_Z_LO_WIDE
    bolt_z_hi = WALKWAY_BRACKET_UPPER_BOLT_Z  # SHARED with sheet2 + the 3D (same rule: nut clears the grate deck)
    for bz in [bolt_z_lo, bolt_z_hi]:
        head_y, nut_y, shank_end = _wall_bolt_stack(ax, bz, reinf_yd, W_BRKT_T, CORR_DEPTH, WALL_T, walkway_head_shims(REINF_T))
    BOLT_HEAD = reinf_yd - head_y
    leader(ax, nut_y, bolt_z_hi, nut_y + 40, bolt_z_hi + 30,
           f"FLAT WASHER + SPLIT LOCK\n+ M12 HEX NUT ({fmt_mm(M12_NUT_M)})",
           color=C_DIM, fs=5, ha="left", va="center", arrow_style="-|>", font=FONT)

    # Bracket label
    leader(ax, (W_ARM_W * 0.4), (w_arm_bot),
           (W_ARM_W * 0.4 + 50), (brkt_arm_z - 62),
           f"WIDENED BRACKET\n{fmt_in(W_BRKT_T)} PLATE (vert leg + gusset)\n+ {ARM_TUBE_WIDE} TUBE ARM\n(welded on, top Z{WALKWAY_H - WALKWAY_GRATE_T})",
           color=C_DIM, fs=6,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # Gusset label
    leader(ax, (W_GUSSET / 2), (w_arm_bot / 2 - 5),
           (W_GUSSET - 11), (w_arm_bot / 2 - 25),
           f"GUSSET\n({fmt_mm(W_GUSSET)})\nSTOPS\nBEFORE\nTRAY RIM",
           color=C_BRKT, fs=5.5,
           ha="center", va="center", arrow_style="-|>", font=FONT)

    # Bolt labels
    leader(ax, (reinf_yd - BOLT_HEAD), (bolt_z_lo),
           (reinf_yd - BOLT_HEAD - 8), (bolt_z_lo + 32),
           f"WF2 · 2× M12×{M12_BOLT_L}\n+ WASHER\nAT Z={bolt_z_lo},\nSTRADDLE GUSSET\n(SHEET 11)",
           color=C_DIM, fs=5,
           ha="right", va="center", arrow_style="-|>", font=FONT)
    leader(ax, (reinf_yd - BOLT_HEAD), (bolt_z_hi),
           (reinf_yd - BOLT_HEAD - 8), (bolt_z_hi - 30),
           f"2× M12×{M12_BOLT_L}\nAT Z={bolt_z_hi}\nABOVE DECK\n(SHEET 11)",
           color=C_DIM, fs=5,
           ha="right", va="center", arrow_style="-|>", font=FONT)

    # ── Grated deck (500mm wide) ─────────────────────────────────────────────
    grate_bot = brkt_arm_z
    grate_top = grate_bot + WALKWAY_GRATE_T
    w_g0 = WALKWAY_GRATE_WALL_GAP                  # grate wall edge stands off the wall plates
    ax.add_patch(Rectangle(((w_g0), (grate_bot)),
                            (WALKWAY_NEAR_WIDE_W), (WALKWAY_GRATE_T),
                            fc=C_GRATE, ec=C_OUT, lw=1.2, zorder=7))
    for yd in np.arange(w_g0 + 3, w_g0 + WALKWAY_NEAR_WIDE_W - 3, 34.2):
        ax.add_patch(Rectangle(((yd), (grate_bot)),
                                (3), (WALKWAY_GRATE_T),
                                fc="#909098", ec=C_OUT, lw=0.3, zorder=8))
    cross_h = 3
    for yd in np.arange(w_g0 + 34.2 / 2, w_g0 + WALKWAY_NEAR_WIDE_W, 34.2):
        ax.add_patch(Rectangle(((yd - 1), (grate_bot + WALKWAY_GRATE_T / 2 - cross_h / 2)),
                                (2), (cross_h),
                                fc="#808088", ec="none", zorder=9, alpha=0.7))

    ax.add_patch(plt.Polygon([(w_g0, grate_bot), (w_g0 + WALKWAY_DECK_BEVEL, grate_bot),
                              (w_g0, grate_bot + WALKWAY_DECK_BEVEL)], fc="white", ec=C_OUT, lw=0.8, zorder=8.5))
    leader(ax, (W_ARM_W / 4), ((grate_bot + grate_top) / 2),
           (W_ARM_W / 4 - 30), (grate_top + 40),
           f"MOLDED GRP (FIBERGLASS) GRATING\n{fmt_mm(WALKWAY_GRATE_T)} · VINYL-ESTER · GRIT TOP",
           color=C_OUT, fs=6, ha="center", va="center",
           arrow_style="-|>", font=FONT)

    # ── Grating clip (WF5): crown on the grate, M6 into a rivet nut in the arm top wall ──
    clip_yd = W_ARM_W - 20
    _grate_clip(ax, clip_yd, grate_top, brkt_arm_z)
    leader(ax, clip_yd - 2 * WALKWAY_CLIP_SCREW_D, grate_top + WALKWAY_CLIP_CROWN_T / 2,
           clip_yd - 80, grate_top + 30,
           f"WF5 · 316 SS SADDLE CLIP\n8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} INTO M{WALKWAY_CLIP_SCREW_D} RIVET NUT",
           color="#505058", fs=5.5, ha="center", va="center", arrow_style="-|>", font=FONT)

    # ── Clear tray annotation ────────────────────────────────────────────────
    clr_x = (W_ARM_W * 0.7)
    ax.annotate("", xy=(clr_x, (tray_floor_z(0, clr_x) + 1)),
                xytext=(clr_x, (w_arm_bot - 1)),
                arrowprops=dict(arrowstyle="<->", color="#208020", lw=1.2, mutation_scale=8))
    gap_mm = w_arm_bot - tray_floor_z(0, clr_x)   # clear air over the pan floor below the arm underside (lowest obstruction)
    ax.text(clr_x + (5), ((tray_floor_z(0, clr_x) + brkt_arm_z) / 2),
            f"{fmt_mm(gap_mm)}\nCLEAR AIR\n(NO LEGS,\nNO BEAM —\nFILM LAYS\nFLAT HERE)",
            ha="left", va="center", fontsize=5, color="#208020",
            fontweight="bold", **FONT, zorder=15, alpha=0.8)

    # ── Operator shoes ───────────────────────────────────────────────────────
    SHOE_W = 100
    SHOE_H = 15
    SHOE_GAP = 20
    shoe_pair_w = 2 * SHOE_W + SHOE_GAP
    shoe_start = (W_ARM_W - shoe_pair_w) / 2
    for i in range(2):
        s_yd = shoe_start + i * (SHOE_W + SHOE_GAP)
        ax.add_patch(Rectangle(
            ((s_yd), (grate_top)), (SHOE_W), (SHOE_H),
            fc="#FFD700", ec="#B89600", lw=0.6,
            zorder=10, alpha=0.3, ls="--"))
    ax.text((W_ARM_W / 2), (grate_top + SHOE_H + 6),
            "US 9 SHOE PAIR\n(270mm LONG × 100mm WIDE)",
            ha="center", va="bottom", fontsize=5.5, color="#404040",
            **FONT, zorder=15, alpha=0.7)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_h(ax, (0), (W_ARM_W), (grate_top + 75),
               f"{fmt_mm(W_ARM_W)} WIDENED ARM REACH ({fmt_mm(W_ARM_W - W_BRKT_T)} TUBE)", fs=7, font=FONT)
    draw_dim_h(ax, (0), (WALKWAY_ARM_REACH), (grate_top + 55),
               f"{fmt_mm(WALKWAY_ARM_REACH)} STD (REF)", fs=5.5,
               color="#808080", font=FONT)
    draw_dim_v(ax, (W_ARM_W + 20), (0), (grate_top),
               f"{fmt_mm(WALKWAY_H)}\nDECK TOP", fs=7, right=True, font=FONT)
    draw_dim_v(ax, (W_ARM_W + 5), (grate_bot), (grate_top),
               f"{fmt_mm(WALKWAY_GRATE_T)}", fs=6.5, right=True, font=FONT)
    draw_dim_v(ax, (reinf_yd - BOLT_HEAD - 62), (0), (W_BRKT_VERT),
               f"{fmt_mm(W_BRKT_VERT)}\nVERT LEG", fs=6.5, right=False, font=FONT)
    draw_dim_v(ax, (W_ARM_W + 5), (0), (brkt_arm_z),
               f"{fmt_mm(brkt_arm_z)} ARM TOP", fs=6.5, right=True, font=FONT)
    draw_dim_v(ax, (TRAY_RIM_YD + 15), (tray_fz), (rim_top),
               f"{fmt_mm(PROC_TRAY_RIM)}", fs=6.5, right=False,
               color=C_TRAY, font=FONT)
    draw_dim_v(ax, (TRAY_RIM_YD + 15), (rim_top), (w_arm_bot),
               f"{fmt_mm(w_arm_bot - rim_top)}\nCLR", fs=6.5, right=True,
               color="#208020", font=FONT)
    draw_dim_h(ax, (-CORR_DEPTH), (0), (-22),
               f"{fmt_mm(CORR_DEPTH)}\nCORR", fs=6, above=False, font=FONT)
    draw_dim_h(ax, (0), (TRAY_RIM_YD), (-22),
               f"{fmt_mm(TRAY_RIM_YD)}", fs=6, above=False, font=FONT)

    # ── Axis label ───────────────────────────────────────────────────────────
    ax.text((YD_HI / 2), (Z_LO + 5),
            "Yd  (container width, 0 = pinhole wall)  →",
            ha="center", va="bottom", fontsize=6.5, color=C_DIM,
            **FONT, zorder=15, style="italic")

    # ── Notes ────────────────────────────────────────────────────────────────
    n_wide = len([st for st in WALKWAY_BRACKET_XS
                  if WALKWAY_NEAR_WIDE_X_L <= st <= WALKWAY_NEAR_WIDE_X_R])
    notes_x = (W_ARM_W + 50)
    notes_top = (Z_HI - 10)
    notes = [
        "WIDENED BRACKET NOTES:",
        f"1. {fmt_in(W_BRKT_T)} plate (vs {fmt_in(BRKT_T)} standard).",
        f"2. {fmt_mm(W_BRKT_VERT)} vertical leg (standard: {fmt_mm(BRKT_VERT)}).",
        f"3. {fmt_mm(W_ARM_W)} arm reach to the grate inner edge.",
        f"4. Gusset same {fmt_mm(W_GUSSET)} reach (tray rim limit).",
        f"5. 4× M12×{M12_BOLT_L} rectangular pattern (2+2) vs 3× triangular on standard bracket; same stack as Sheet 2, but only the flat washer under the head: the thicker plate takes up the shims.",
        f"6. {fmt_mm(WALKWAY_REINF_W)} × {fmt_in(WALKWAY_REINF_H)} × {fmt_in(WALKWAY_REINF_T_WIDE)} reinforcing plate, stitch-welded to 2 outer crests (WW4) — Sheet 2 note 4. X{WALKWAY_NEAR_WIDE_X_L}'s is {fmt_in(WALKWAY_REINF_T)}, {fmt_in(WALKWAY_REINF_H_TALL)} high, shared with X{WALKWAY_BRACKET_XS[0]} (Sheet 11).",
        f"7. {n_wide} brackets across the widened section, each on a wall flat; the 2 end ones carry the transition plate (Sheet 8).",
        "8. All other near/far brackets are standard (Sheet 2). Plate face: Sheet 11.",
        "9. Hold-down clips (WF5) into rivet nuts in the arm top wall — Sheet 2 note 7.",
    ]
    draw_notes(ax, notes, notes_x, notes_top,
               spacing=(7.5), fs=7, width=(190), font=FONT)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 7 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle=f"CROSS-SECTION — WIDENED BRACKET (EP/BATTERY ZONE, {fmt_mm(W_ARM_W)} ARM; PLATE FACE: SHEET 11)",
                scale_note="AXES IN mm · SECTION ALONG X",
                height=0.07)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet7.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet7.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 8 — Width Transition Detail (Plan View)
#
# Plan view looking down at a transition bracket where the grating changes
# from 500mm (widened) to 300mm (standard).  Shows bearing plate on bracket
# arm, M saddle clips, and grating bearing bar pattern.
# Horizontal = Yd (0 = wall, positive toward container center)
# Vertical   = X about the bracket, increasing DOWN the page: the WALKWAY_NEAR_WIDE_X_L bracket seen
#              from above (wide side, +X, at the bottom); the X3093 bracket is its mirror
# ═══════════════════════════════════════════════════════════════════════════════
def sheet8():
    SC = 2.0  # 1:2 scale


    # ── Dimensions ───────────────────────────────────────────────────────────
    W_STD    = WALKWAY_W              # 300mm standard width
    W_WIDE   = WALKWAY_NEAR_WIDE_W    # 500mm widened width
    BRKT_T   = WALKWAY_WIDE_BRACKET_T
    ARM_LEN  = WALKWAY_ARM_REACH_WIDE # 510mm arm reach from the wall (widened bracket)
    GUSSET_R = WALKWAY_GUSSET_REACH   # gusset reach from wall
    BAR_W    = 3                      # bearing bar width
    BAR_H    = 30                     # bearing bar depth (height of grating)
    BAR_PITCH = 34.2                  # bearing bar spacing
    XBAR_W   = 3                      # cross bar width
    GRATE_T  = WALKWAY_GRATE_T        # 25mm grating thickness
    CLIP_W   = 24                     # M saddle clip width in Yd
    CLIP_L   = 2 * BAR_PITCH + BAR_W  # clip spans 2 bearing bars
    BEARING_PLATE_W = WALKWAY_TRANSITION_PLATE_W   # bearing plate width in X
    BEARING_PLATE_T = WALKWAY_TRANSITION_PLATE_T
    BEARING_PLATE_L = ARM_LEN - BRKT_T   # bearing plate length in Yd (= the arm tube, plate face → tip)
    TRAY_LIP = PROC_TRAY_YD_NEAR     # 80mm
    G0 = WALKWAY_GRATE_WALL_GAP      # grate wall edge stands off the wall (clears the bracket plate)

    # Show extent in X: ±350mm from bracket center (enough for grating overlap)
    SHOW_X = 350
    # Show extent in Yd: -50 to ARM_LEN + 80
    YD_LO = -80
    YD_HI = ARM_LEN + 170
    TITLE_Y = SHOW_X + 80  # title zone above diagram

    # ── Figure ───────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(18, 18))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim((YD_LO), (YD_HI))
    ax.set_ylim((-SHOW_X - 150), (TITLE_Y))
    ax.set_aspect("equal")
    ax.axis("off")

    C_WIDE_GRATE = "#C8C0A8"
    C_STD_GRATE  = "#D0C8B8"
    C_PLATE      = "#A0A0B0"
    C_CLIP       = "#606878"
    C_GUSSET     = "#909098"

    # Bracket center is at X=0 in local coords
    # Wide grating at the bottom of the page (plot y < 0), standard at the top

    # ── Wall ─────────────────────────────────────────────────────────────────
    ax.add_patch(Rectangle(((-40), (-SHOW_X)),
                 (40), (2 * SHOW_X),
                 fc="#D8D4D0", ec=C_OUT, lw=2.0, zorder=1))
    ax.text((-20), (0), "WALL\n(Yd=0)",
            ha="center", va="center", fontsize=7, color=C_DIM,
            rotation=90, **FONT, zorder=20)

    # ── Processing tray rim line ─────────────────────────────────────────────
    ax.plot([(TRAY_LIP), (TRAY_LIP)], [(-SHOW_X), (SHOW_X)],
            color="#4A8A4A", lw=1.0, ls="--", alpha=0.5, zorder=2)
    ax.text((TRAY_LIP + 8), (SHOW_X - 30),
            f"PROC. TRAY LIP\n(Yd={fmt_mm(TRAY_LIP)})",
            ha="left", va="top", fontsize=5.5, color="#4A8A4A",
            **FONT, zorder=20, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.85))

    # ── Bracket: wall mounting plate + 3×1 arm tube (true width), under the grating ──
    AW = WALKWAY_BRACKET_ARM_W_WIDE                 # 76.2 — transition arm tube width in X
    E = WALKWAY_NEAR_WIDE_EAR                       # widened panel's ear past the joint (two whole grating bars)
    ax.add_patch(Rectangle((0, -WALKWAY_BRACKET_PLATE_W_WIDE / 2), BRKT_T, WALKWAY_BRACKET_PLATE_W_WIDE,
                           fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=2))
    ax.add_patch(Rectangle((BRKT_T, -AW / 2), ARM_LEN - BRKT_T, AW, fc=C_STEEL, ec=C_OUT, lw=1.5, zorder=2))
    ax.add_patch(Rectangle((BRKT_T, -BRKT_T / 2), GUSSET_R - BRKT_T, BRKT_T,     # gusset under the arm (hidden)
                           fc="none", ec=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=6))
    leader(ax, (ARM_LEN - BEARING_PLATE_W), (-AW / 2), (ARM_LEN + 20), (-AW / 2 - 70),
           f"BRACKET ARM\n{ARM_TUBE_WIDE} TUBE\n× {fmt_mm(ARM_LEN - BRKT_T)}\n({fmt_mm(ARM_LEN)} REACH)",
           color=C_DIM, fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Bearing plate (40mm × arm-tube length, centered on arm) — under the grating, hidden ──
    bp_x0 = -BEARING_PLATE_W / 2
    ax.add_patch(Rectangle(((BRKT_T), (bp_x0)),
                 (BEARING_PLATE_L), (BEARING_PLATE_W),
                 fc=C_PLATE, ec=C_OUT, lw=1.2, ls="--", alpha=0.7,
                 zorder=2.5))
    leader(ax, (ARM_LEN - 5), (bp_x0 + BEARING_PLATE_W / 2),
           (ARM_LEN + 20), (bp_x0 + BEARING_PLATE_W / 2 + 90),
           f"BEARING PLATE\n{fmt_mm(BEARING_PLATE_W)} × {fmt_mm(BEARING_PLATE_L)} × {fmt_in(BEARING_PLATE_T)}\n(WELDED TO ARM)",
           color=C_DIM, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Grating: the two panels butt on the arm centerline (X=0 here); each end bears on half the plate ──
    # Wide panel (bottom, +X) — its outer band (Yd past the standard depth) runs E past the joint over the arm
    # (the ear) and is notched E × W_STD round the standard panel's end.
    wide_pts = [(G0, -SHOW_X), (G0 + W_WIDE, -SHOW_X), (G0 + W_WIDE, E),
                (G0 + W_STD, E), (G0 + W_STD, 0), (G0, 0)]
    ax.add_patch(Polygon(wide_pts, closed=True, fc=C_WIDE_GRATE, ec=C_OUT, lw=0, alpha=0.15, hatch="xx", zorder=3))
    ax.add_patch(Polygon(wide_pts, closed=True, fc="none", ec=C_OUT, lw=1.3, zorder=7))
    ax.text((G0 + W_WIDE / 2), (-SHOW_X / 2 - 30),
            f"WIDENED GRATING\n({fmt_mm(WALKWAY_NEAR_WIDE_W)})",
            ha="center", va="center", fontsize=7, color=C_OUT, backgroundcolor="#FFFFFF",
            **FONT, zorder=20, alpha=0.8)

    # Standard panel (top, −X)
    ax.add_patch(Rectangle(((G0), (0)), (W_STD), (SHOW_X),
                 fc=C_STD_GRATE, ec=C_OUT, lw=0, alpha=0.15, hatch="xx", zorder=3))
    ax.add_patch(Rectangle(((G0), (0)), (W_STD), (SHOW_X), fc="none", ec=C_OUT, lw=1.3, zorder=7))
    ax.text((G0 + W_STD / 2), (SHOW_X / 2 + 30),
            f"STANDARD GRATING\n({fmt_mm(WALKWAY_W)})",
            ha="center", va="center", fontsize=7, color=C_OUT, backgroundcolor="#FFFFFF",
            **FONT, zorder=20, alpha=0.8)

    # ── Outer band of the widened panel past the standard edge (ear included) ───────────
    ax.add_patch(Rectangle(((G0 + W_STD), (-SHOW_X)),
                 (W_WIDE - W_STD), (SHOW_X + E),
                 fc="#E8D8B8", ec="none", lw=0, alpha=0.10, zorder=3.5))
    ax.text((G0 + W_STD + (W_WIDE - W_STD) / 2), (-SHOW_X + 30),
            f"EXTENDED\n{fmt_mm(W_WIDE - W_STD)}",
            ha="center", va="center", fontsize=5.5, color="#8B6B3C",
            **FONT, zorder=20, alpha=0.9, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.85))
    leader(ax, (G0 + W_STD + E), (E / 2), (G0 + W_STD + 110), (E + 120),
           f"EAR: WIDENED PANEL RUNS {fmt_mm(E)} PAST THE JOINT —\nOVER THE ARM AND {fmt_mm(E - AW / 2)} BEYOND, SO IT HOLDS TWO\nWHOLE GRATING BARS (NOTCH {fmt_mm(E)} × {fmt_mm(W_STD)})",
           color=C_DIM, fs=5.5, ha="center", va="bottom", arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Bearing bars (representative) — molded GRP mesh lines across the panels ───────
    bar_color = "#888890"
    n_bars_show = 12
    for i in range(-n_bars_show, n_bars_show + 1):
        bar_x = i * BAR_PITCH
        if abs(bar_x) > SHOW_X - 20 or bar_x == 0:
            continue
        if bar_x < 0:
            ax.plot([(G0), (G0 + W_WIDE)], [(bar_x), (bar_x)], color=bar_color, lw=0.4, alpha=0.5, zorder=3.5)
        else:
            ax.plot([(G0), (G0 + W_STD)], [(bar_x), (bar_x)], color=bar_color, lw=0.4, alpha=0.5, zorder=3.5)
            if bar_x < E:   # the ear's bar
                ax.plot([(G0 + W_STD), (G0 + W_WIDE)], [(bar_x), (bar_x)], color=bar_color, lw=0.4, alpha=0.5, zorder=3.5)

    # ── M saddle clips ───────────────────────────────────────────────────────
    # Clip sits on top of grating, centered over the bracket arm / bearing plate.
    # zinc 8.8 M6 screw goes DOWN through the clip crown → between the grating bars → into the arm: here M6 tapped
    # through the welded bearing plate + tube top wall (elsewhere an M6 rivet nut in the tube wall, Sheet 2).
    # Clip long axis spans 2 bearing bars (X direction); centered on arm (X≈0).
    # One clip per grating section at this bracket, at different Yd positions.

    clip_positions = [
        # (Yd center, X center, turned) — one at each panel corner at this bracket; the outer one on the ear is turned to sit inside it
        (WALKWAY_JOINT_CLIP_YDS_WIDE[0], -WALKWAY_JOINT_CLIP_X, False),
        (WALKWAY_JOINT_CLIP_YDS_WIDE[1], WALKWAY_JOINT_CLIP_X, True),
        *((y_, WALKWAY_JOINT_CLIP_X, False) for y_ in WALKWAY_JOINT_CLIP_YDS_STD),
    ]

    for yd_c, x_c, turned in clip_positions:
        cw, cl = (CLIP_L, CLIP_W) if turned else (CLIP_W, CLIP_L)
        ax.add_patch(Rectangle(
            ((yd_c - cw / 2), (x_c - cl / 2)),
            (cw), (cl),
            fc=C_CLIP, ec=C_OUT, lw=0.8, alpha=0.8, zorder=8))
        # M6 screw head (small circle at center — directly over arm)
        ax.add_patch(Circle(
            ((yd_c), (x_c)),
            (3), fc="#333333", ec=C_OUT, lw=0.5, zorder=9))

    # Label one clip
    bbox = dict(fc="white", ec="none", pad=1.5, alpha=0.85)
    leader(ax, (clip_positions[0][0]), (clip_positions[0][1]),
           (80), (-72),
           f"WF5 · 316 SS SADDLE CLIP\n8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L}, TAPPED M{WALKWAY_CLIP_SCREW_D}\nTHROUGH PLATE + ARM WALL\n(TYP. BOTH SIDES)",
           color=C_DIM, fs=5.5, ha="right", va="top",
           arrow_style="-|>", font=FONT, lbl_bg=True)

    # ── Dimension: standard grating width ────────────────────────────────────
    draw_dim_h(ax, (G0), (G0 + W_STD), (SHOW_X - 20),
               f"{fmt_mm(W_STD)}", color=C_DIM, fs=6, lbl_bg=True, font=FONT)

    # ── Dimension: widened grating width ─────────────────────────────────────
    draw_dim_h(ax, (G0), (G0 + W_WIDE), (-SHOW_X + 20),
               f"{fmt_mm(W_WIDE)}", color=C_DIM, fs=6, lbl_bg=True, font=FONT)

    # ── Dimension: bearing plate width ───────────────────────────────────────
    draw_dim_v(ax, (ARM_LEN + 40),
               (-BEARING_PLATE_W / 2), (BEARING_PLATE_W / 2),
               f"{fmt_mm(BEARING_PLATE_W)}", color=C_DIM, fs=5.5, lbl_bg=True, font=FONT)
    draw_dim_v(ax, (ARM_LEN + 85), (-AW / 2), (AW / 2), f"{fmt_stock(AW)} ARM", color=C_DIM, fs=5.5, lbl_bg=True, font=FONT)
    draw_dim_v(ax, (ARM_LEN + 130), (0), (E), f"{fmt_mm(E)} EAR", color=C_DIM, fs=5.5, lbl_bg=True, font=FONT)
    draw_dim_h(ax, (G0 + W_STD), (G0 + W_WIDE), (E + 25), f"{fmt_mm(W_WIDE - W_STD)}", color=C_DIM, fs=5.5, lbl_bg=True, font=FONT)

    # ── Dimension: tray lip to wall ──────────────────────────────────────────
    draw_dim_h(ax, (0), (TRAY_LIP), (SHOW_X - 60),
               f"{fmt_mm(TRAY_LIP)}", color="#4A8A4A", fs=5.5, lbl_bg=True, font=FONT)

    # ── Edge labels ──────────────────────────────────────────────────────────
    ax.annotate("", xy=((G0 + W_STD), (SHOW_X - 5)),
                xytext=((G0 + W_STD), (SHOW_X - 40)),
                arrowprops=dict(arrowstyle="-", color=C_DIM, lw=0.6, ls="--"))
    ax.text((G0 + W_STD + 10), (SHOW_X - 50),
            "STD INNER\nEDGE", ha="left", va="top",
            fontsize=5, color=C_DIM, **FONT, zorder=20)

    ax.annotate("", xy=((G0 + W_WIDE), (-SHOW_X + 5)),
                xytext=((G0 + W_WIDE), (-SHOW_X + 40)),
                arrowprops=dict(arrowstyle="-", color=C_DIM, lw=0.6, ls="--"))
    ax.text((G0 + W_WIDE + 10), (-SHOW_X + 50),
            "WIDE INNER\nEDGE", ha="left", va="bottom",
            fontsize=5, color=C_DIM, **FONT, zorder=20)

    # ── View label (in title zone, above diagram) ──────────────────────────
    ax.text((W_WIDE / 2), (TITLE_Y - 10),
            "PLAN VIEW — WIDTH TRANSITION AT BRACKET",
            ha="center", va="top", fontsize=9, color=C_OUT,
            weight="bold", **FONT, zorder=20)
    ax.text((W_WIDE / 2), (TITLE_Y - 35),
            f"LOOKING DOWN · WALL AT LEFT · Yd → RIGHT · X ↓ — X{fmt_mm(WALKWAY_NEAR_WIDE_X_L)} BRACKET (X{fmt_mm(WALKWAY_NEAR_WIDE_X_R)} IS ITS MIRROR)",
            ha="center", va="top", fontsize=6, color=C_DIM,
            **FONT, zorder=20)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "NOTES:",
        f"1. TRANSITION BRACKET: WIDENED BRACKET, 3×1 TUBE ARM, {fmt_mm(ARM_LEN)} REACH, ARM SET DOWN {fmt_in(BEARING_PLATE_T)}",
        f"2. BEARING PLATE: {fmt_mm(BEARING_PLATE_W)} × {fmt_mm(BEARING_PLATE_L)} × {fmt_in(BEARING_PLATE_T)} FLAT BAR WELDED TO ARM TOP (TOP = DECK SEAT LEVEL); BEVEL ITS WALL END {fmt_mm(WALKWAY_DECK_BEVEL)} × 45° BELOW, OVER WELD WW2",
        f"3. WIDENED ({fmt_mm(WALKWAY_NEAR_WIDE_W)}) + STANDARD ({fmt_mm(WALKWAY_W)}) PANELS BUTT ON THE ARM CENTERLINE; THE WIDENED PANEL'S OUTER BAND RUNS {fmt_mm(E)} PAST THE JOINT (EAR, NOTCHED {fmt_mm(E)} × {fmt_mm(W_STD)}) SO THE WHOLE ARM IS COVERED",
        f"4. 316 SS SADDLE CLIPS (WF5) CLAMP THE GRP PANEL: 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} SCREW, TAPPED M{WALKWAY_CLIP_SCREW_D} THROUGH THE BEARING PLATE + ARM TOP WALL ({fmt_mm(round(BEARING_PLATE_T + WALKWAY_BRACKET_ARM_T, 1))} OF THREAD); OFF THE PLATES AN M{WALKWAY_CLIP_SCREW_D} RIVET NUT (SHEET 2)" + f"; SCREWS {fmt_mm(WALKWAY_JOINT_CLIP_X)} EACH SIDE OF THE JOINT, AT Yd " + " / ".join(fmt_mm(v) for v in sorted(WALKWAY_JOINT_CLIP_YDS_WIDE + WALKWAY_JOINT_CLIP_YDS_STD)),
        f"5. EACH PANEL END BEARS ON HALF THE BEARING PLATE ({fmt_mm(BEARING_PLATE_W / 2)}) — NO OVERLAP; 2 CLIPS PER PANEL HERE, THE WIDENED PANEL'S OUTER CLIP ON THE EAR",
        f"6. ARM TUBE {fmt_stock(AW)} WIDE; MOUNTING PLATE {fmt_mm(WALKWAY_BRACKET_PLATE_W_WIDE)} WIDE; GUSSET (HIDDEN) {fmt_mm(GUSSET_R)} FROM THE WALL",
        f"7. TRANSITION BRACKETS AT X{fmt_mm(WALKWAY_NEAR_WIDE_X_L)} AND X{fmt_mm(WALKWAY_NEAR_WIDE_X_R)}",
        f"8. GRATING WALL EDGE {fmt_mm(G0)} OFF THE WALL (CLEARS THE BRACKET PLATE), BEVELED {fmt_mm(WALKWAY_DECK_BEVEL)} × 45° BELOW; FULL-DEPTH PANELS SHIFTED INBOARD",
    ]
    draw_notes(ax, notes, (YD_LO + 440), (SHOW_X - 10),
               spacing=(7), fs=5.5, title_fs=6, color=C_DIM,
               title_color=C_OUT, font=FONT,
               width=(225))

    # ── Title block ──────────────────────────────────────────────────────────
    title_block(ax, "SHEET 8 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="WIDTH TRANSITION DETAIL — PLAN VIEW AT BRACKET",
                scale_note="SCALE 1:2 · LOOKING DOWN · Yd → RIGHT / X ↓",
                height=0.06)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet8.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet8.png saved")


def sheet9():
    """Sheet 9 — Detail F: Near-walkway BUMP-OUT on the pinhole wall (plan, looking down).

    The pinhole-wall counterpart to the left drum-exit punch-out (now folded into Sheet 5).
    The near walkway widens from WALKWAY_W to WALKWAY_NEAR_WIDE_W over
    X=WALKWAY_NEAR_WIDE_X_L..X_R, giving the operator standing room at the wall-mounted EP
    panel + battery bank and a full bay past the spray-bar pole slit. Carried by 5 WIDENED
    wall-cantilever brackets (510mm arm) at the ribs; standard 310mm-arm brackets flank it.
    """
    C_STD = "#707888"; C_WIDE = "#CC6644"; C_WK = "#D0C8B8"
    nxl = WALKWAY_LEFT_X + WALKWAY_W                 # 580 — near deck start
    nxr = WALKWAY_RIGHT_X                            # 4329 — near deck end
    W, WW = WALKWAY_W, WALKWAY_NEAR_WIDE_W           # 300, 500
    G = WALKWAY_GRATE_WALL_GAP                       # grate wall edge off the wall (clears the bracket plates)
    WXL, WXR = WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R   # the two transition brackets
    slit_cx = SPRAY_BAR_SLIT_X                                # pole slit X (the spray-bar beam center)
    stations = list(WALKWAY_BRACKET_XS)
    wide_st = [s for s in stations if WXL <= s <= WXR]        # the 5 widened ribs

    x0, x1 = nxl - 80, 3560
    fig, ax = plt.subplots(figsize=(17, 8.4))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(x0, x1); ax.set_ylim(-360, 1160)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text((x0 + x1) / 2, 1140, "DETAIL F - NEAR-WALKWAY BUMP-OUT (PINHOLE WALL, plan looking down)",
            ha="center", va="bottom", fontsize=9, color=C_OUT, fontweight="bold", **FONT)

    # Processing tray beyond the inboard deck edge (ghost)
    ax.add_patch(Rectangle((x0, G + WW), x1 - x0, 150, fc="#EAF2F8", ec="none", zorder=1))
    ax.text(x0 + 40, G + WW + 118, "PROCESSING TRAY (open, beyond the deck)",
            ha="left", va="top", fontsize=6, color="#5A88A8", style="italic", **FONT, zorder=2)

    # Pinhole wall at Yd 0, with the EP panel + battery column mounted on it (shared X footprint)
    ax.add_patch(Rectangle((x0, -46), x1 - x0, 46, fc="#C8C8C8", ec=C_OUT, lw=1.2, zorder=3))
    ax.text(x0 + 30, -58, "PINHOLE WALL", ha="left", va="top", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    eq_x0 = min(EP_X, BA_X); eq_x1 = max(EP_X + EP_W, BA_X + BA_W)
    ax.add_patch(Rectangle((eq_x0, -46), eq_x1 - eq_x0, 46, fc="#B8C4D0", ec=C_OUT, lw=0.9, zorder=4))
    ax.text((eq_x0 + eq_x1) / 2, -58, "EP PANEL + BATTERY (wall-mounted, stacked)",
            ha="center", va="top", fontsize=5, color=C_OUT, **FONT, zorder=5)

    # Near deck — as the 3D (generate_walkway_model.near_removable_deck + near_fixed_deck_panels): the door-end
    # LIFT-OUT band, then two fixed panels (widened · standard) butted on the transition brackets
    ax.add_patch(Rectangle((nxl, G), WXL - nxl, W, fc="#E8B060", ec=C_OUT, lw=1.4, ls=(0, (5, 2)),
                           hatch="xx", alpha=0.5, zorder=6))
    E = WALKWAY_NEAR_WIDE_EAR                                 # widened panel's ear over each transition arm
    ax.add_patch(Rectangle((WXR, G), nxr - WXR, W, fc=C_WK, ec=C_OUT, lw=1.4, hatch="xx", alpha=0.5, zorder=6))
    ax.add_patch(Polygon([(WXL, G), (WXR, G), (WXR, G + W), (WXR + E, G + W), (WXR + E, G + WW),
                          (WXL - E, G + WW), (WXL - E, G + W), (WXL, G + W)], closed=True,
                         fc=C_WK, ec=C_OUT, lw=1.4, hatch="xx", alpha=0.5, zorder=6))
    # Highlight the added band (the 200mm-deep widening, ears included) so it reads as the bump-out
    ax.add_patch(Rectangle((WXL - E, G + W), WXR - WXL + 2 * E, WW - W, fc="#8FBF8F", ec="none", alpha=0.35, zorder=7))
    leader(ax, (nxl + WXL) / 2, G + W * 0.75, (nxl + WXL) / 2, G + W + 60,
           f"DOOR-END LIFT-OUT BAND\nX{nxl}–{WXL} (out for transport)", color="#A06010", fs=5.5,
           ha="center", va="bottom", arrow_style="-|>", font=FONT)
    ax.text((wide_st[1] + wide_st[2]) / 2, G + (W + WW) / 2, f"NEAR-WALKWAY BUMP-OUT\n{fmt_mm(WALKWAY_NEAR_WIDE_W)}-deep standing band",
            ha="center", va="center", fontsize=7, color="#1D5A1D", fontweight="bold", **FONT, zorder=12, bbox=bbox)
    # Wall-cantilever brackets: standard + widened (heavier); each arm reaches the grate inner edge
    for s in stations:
        wide = s in wide_st
        reach = WALKWAY_ARM_REACH_WIDE if wide else WALKWAY_ARM_REACH
        bw = WALKWAY_BRACKET_ARM_W_WIDE if wide else WALKWAY_BRACKET_ARM_W   # arm tube width (the ears cover the end two)
        ax.add_patch(Rectangle((s - bw / 2, 0), bw, reach,
                               fc=(C_WIDE if wide else C_STD), ec=C_OUT,
                               lw=(1.2 if wide else 0.7), alpha=0.9 if wide else 0.7, zorder=8))

    # Spray-bar pole slit through the bump deck at the beam center
    ax.add_patch(Rectangle((slit_cx - SPRAY_BAR_SLIT_W / 2, G), SPRAY_BAR_SLIT_W, WW,
                           fc="#C03028", ec=C_OUT, lw=0.8, zorder=10))
    leader(ax, slit_cx + SPRAY_BAR_SLIT_W / 2, G + WW - 40, slit_cx + 360, WW + 150,
           f"SPRAY-BAR POLE SLIT ({fmt_mm(SPRAY_BAR_SLIT_W)})\nat X{fmt_num(slit_cx)}, full deck depth",
           color="#C03028", fs=5.5, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # Riser pipe-clearance holes drilled through the near deck (tray-sump / TAP-01 / BV-05)
    _htags = ["sump → P-04 suction", "TAP-01 fresh-water branch", "BV-05 fresh-supply trunk"]
    for (_hx, _hy, _hr), _tag in zip(NEAR_GRATE_HOLES, _htags):
        ax.add_patch(Circle((_hx, _hy), _hr, fc="#FFFFFF", ec="#C03028", lw=1.0, ls=(0, (3, 2)), zorder=10))
    # label the three together (they share the near deck, Yd~69-104)
    _lx = NEAR_GRATE_HOLES[1][0]
    leader(ax, _lx, NEAR_GRATE_HOLES[1][1] - NEAR_GRATE_HOLES[1][2], _lx * 0.55, -150,
           "RISER CLEARANCE HOLES (vertical risers through the deck):\n"
           + "\n".join(f"{fmt_dia(2 * _hr)} at X{_hx} Yd{_hy} — {_tag}" for (_hx, _hy, _hr), _tag in zip(NEAR_GRATE_HOLES, _htags)),
           color="#C03028", fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT)

    # Bracket callouts — widened (up-right, clear of the notes box) + a small standard tag.
    # Full bracket specs live in the notes + Sheet 7, so keep these short.
    wcx = wide_st[-1]
    leader(ax, wcx, WW - 30, wcx + 150, WW + 175,
           f"WIDENED (×{len(wide_st)})\n{fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm, 4× M12",
           color=C_WIDE, fs=6, ha="center", va="bottom", arrow_style="-|>", font=FONT)
    std_right = [s for s in stations if s > WXR and s < x1]
    if std_right:
        leader(ax, std_right[0], W - 20, std_right[0] - 90, W + 50,
               f"STANDARD\n{fmt_mm(WALKWAY_ARM_REACH)} arm, 3× M12",
               color=C_STD, fs=6, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # Toward-IBC arrow (the extension direction)
    ax.annotate("", xy=(x1 - 40, -150), xytext=(x1 - 360, -150),
                arrowprops=dict(arrowstyle="-|>", color=C_OUT, lw=1.4))
    ax.text(x1 - 200, -172, "toward IBC", ha="center", va="top", fontsize=6, color=C_OUT, style="italic", **FONT)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_v(ax, WXL - 90, G, G + WW, f"{fmt_mm(WW)}", fs=5.5, right=False, lbl_bg=True, font=FONT)
    draw_dim_v(ax, nxl + 100, G, G + W, f"{fmt_mm(W)}", fs=5.5, right=False, lbl_bg=True, font=FONT)
    draw_dim_h(ax, WXL, WXR, G + WW + 60, f"{fmt_mm(round(WXR - WXL))} BUMP-OUT (JOINT TO JOINT)", fs=6.5, font=FONT)
    for a_, b_, ha_ in ((WXL - E, WXL, "right"), (WXR, WXR + E, "left")):
        draw_dim_h(ax, a_, b_, G + WW + 20, "", fs=5, font=FONT)
        ax.text(a_ - 45 if ha_ == "right" else b_ + 45, G + WW + 20, f"{fmt_mm(E)} EAR", ha=ha_, va="center",
                fontsize=5, color=C_DIM, **FONT, zorder=12)
    # rib spacing between two widened brackets
    draw_dim_h(ax, wide_st[0], wide_st[1], -110,
               f"{fmt_mm(wide_st[1] - wide_st[0])}", fs=5.5, above=False, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "NEAR-WALKWAY BUMP-OUT (PINHOLE WALL):",
        f"1. Widens {fmt_mm(W)} -> {fmt_mm(WW)} over X{WXL}-{WXR} ({fmt_mm(round(WXR - WXL))}) — standing room at the"
        " wall-mounted EP panel + battery bank and full room for spray-bar work.",
        f"2. Carried by {len(wide_st)} WIDENED wall-cantilever brackets ({fmt_in(WALKWAY_WIDE_BRACKET_T)} plate, {fmt_mm(WALKWAY_ARM_REACH_WIDE)} arm,"
        f" 4× M12) {fmt_mm(WALKWAY_BRACKET_SPAN)} apart, on the wall flats; the end two are the TRANSITION brackets"
        f" (Sheet 8): the widened panel butts the standard panels on a {fmt_mm(WALKWAY_TRANSITION_PLATE_W)} bearing plate,"
        f" its outer band running {fmt_mm(E)} past each joint (an ear) to cover the transition arm.",
        f"3. Runs on toward the IBC so the operator has a full bay PAST the"
        f" spray-bar pole slit (X{slit_cx}).",
        f"4. Standard {fmt_mm(WALKWAY_ARM_REACH)}-arm brackets flank it. Widened-bracket section on Sheet 7;"
        " the left drum-exit punch-out counterpart is on Sheet 5.",
        f"5. Grate wall edge {fmt_mm(G)} off the wall (clears the bracket plates); full-depth panels shifted inboard.",
        f"6. Near deck = the door-end LIFT-OUT band (X{nxl}–{WXL}, lifts out with the left walkway for the panel swing)"
        f" + two fixed panels: widened X{WXL}–{WXR} (ears to X{fmt_num(WXL - E)}–{fmt_num(WXR + E)}), standard X{WXR}–{nxr} (Sheet 10).",
    ]
    draw_notes(ax, notes, 700, 1085, spacing=32, fs=6.5, ha="left", width=1750, font=FONT)

    title_block(ax, "SHEET 9 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="DETAIL F — NEAR-WALKWAY BUMP-OUT (PINHOLE WALL, PLAN)",
                scale_note="Axes in mm · PLAN VIEW (X right, Yd up from pinhole wall)",
                height=0.07)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet9.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet9.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 10 — Grate cut-plan (GRP nesting)
# ═══════════════════════════════════════════════════════════════════════════════
def _detail_h(ax, px, py):
    """DETAIL H (enlarged): the pipe opening at the near joint and its cover plate, from above with the tray edge down and the far wall left."""
    BIG = 2.4
    edge, (ox0, ox1), (oy0, oy1), (e0, e1) = RWK_X_L + WALKWAY_RIGHT_W, RWK_OPEN_X, RWK_OPEN_YD, RWK_OPEN_EXIT_YD
    joint, far = (q + RWK_ARM_W / 2 for q in RWK_UP_YDS)
    lo = 950

    def frame(x0, yd_left, x_low):
        """Page positions and dimension lines of one view: Yd falls to the right from yd_left, X rises from x_low."""
        U, V = (lambda q: x0 + (yd_left - q) * BIG), (lambda x: py + (x - x_low) * BIG)
        dh = lambda p, q, y, **k: draw_dim_h(ax, U(p), U(q), y, fmt_mm(round(p - q, 1)), fs=4.5, font=FONT, **k)
        dv = lambda x, p, q, **k: draw_dim_v(ax, x, V(p), V(q), fmt_mm(round(q - p, 1)), fs=4.5, font=FONT, **k)
        return U, V, dh, dv

    U, V, dh, dv = frame(px, far, RWK_X_L)
    dash = dict(fc="none", lw=0.8, ls=(0, (4, 2.5)))
    ax.text(px, V(edge) + 210, f"DETAIL H — PIPE OPENING AT THE NEAR JOINT\n(from above) · {BIG}× the plan", ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    for _, pts in rwk_deck_outlines()[:2]:
        ax.add_patch(Polygon([(U(max(v, lo)), V(x)) for x, v in pts], closed=True, fc="#F1F3EE", ec=C_OUT, lw=1.4, zorder=5))
    for a, b, c, d in RWK_ELBOW_POCKETS:
        ax.add_patch(Rectangle((U(d), V(a)), (d - b) * BIG, (c - a) * BIG, ec="#8A5A2B", zorder=6, **dash))
    (cx0, cx1), (cy0, cy1) = RWK_COVER_X, RWK_COVER_YD
    ax.add_patch(Rectangle((U(cy1), V(cx0)), (cy1 - cy0) * BIG, (cx1 - cx0) * BIG, fc="none", ec="#2060A0", lw=1.0, ls=(0, (8, 2, 1, 2)), zorder=7))
    for x, v in rwk_cover_screws():
        ax.add_patch(Circle((U(v), V(x)), RWK_LOCK_CLR_D / 2 * BIG, fc="white", ec=C_OUT, lw=0.9, zorder=8))
    ax.text(U((e1 + far) / 2), V(edge) - 35, "CENTER", ha="center", va="center", fontsize=5, color=C_OUT, zorder=9, **FONT)
    ax.text(U(995), py + 95, "NEAR", ha="center", va="center", fontsize=5, color=C_OUT, zorder=9, **FONT)
    for p, q in ((far, oy1), (oy1, joint), (joint, oy0)):
        dh(p, q, py - 45, above=False)
    for p, q in ((far, e1), (e1, e0), (e0, joint)):
        dh(p, q, V(edge) + 45)
    for p, q in ((RWK_X_L, ox0), (ox0, ox1), (ox1, edge)):
        dv(U(lo) + 45, p, q, right=True)
    (a, p0, c, p1), (a2, q0, c2, q1) = RWK_ELBOW_POCKETS
    leader(ax, U(q1 - 8), V(a2 + 8), px - 60, py - 200, f"POCKETS ×2, {fmt_mm(RWK_ELBOW_POCKET_DEPTH)} deep in the UNDERSIDE,\nover the two turning elbows.\nFrom the opening / from the tray edge:\n"
           f"{fmt_num(p0 - oy1)}–{fmt_mm(p1 - oy1)} / {fmt_num(a - RWK_X_L)}–{fmt_mm(c - RWK_X_L)}   and    {fmt_num(q0 - oy1)}–{fmt_mm(q1 - oy1)} / {fmt_num(a2 - RWK_X_L)}–{fmt_mm(c2 - RWK_X_L)}",
           color="#8A5A2B", fs=5, ha="left", va="center", arrow_style="-|>", font=FONT)

    ox, w, h = U(lo) + 330, cy1 - cy0, cx1 - cx0
    U, V, dh, dv = frame(ox, cy1, cx0)
    bv, be = RWK_COVER_BEVEL, RWK_COVER_BEVEL_EDGE
    ax.text(ox - 60, V(cx1) + 130, f"PIPE COVER — 1 off, {fmt_in(RWK_COVER_T)} 304\nstainless, same view", ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    ax.add_patch(Rectangle((ox, py), w * BIG, h * BIG, fc="#DDE1E6", ec=C_OUT, lw=1.4, zorder=5))
    ax.add_patch(Rectangle((ox + bv * BIG, py + bv * BIG), (w - 2 * bv) * BIG, (h - bv - be) * BIG, fc="none", ec=C_OUT, lw=0.6, zorder=6))
    tx0, ty0, tx1, ty1 = RWK_COVER_TAPE
    ax.add_patch(Rectangle((U(ty1), V(tx0)), (ty1 - ty0) * BIG, (tx1 - tx0) * BIG, ec="#2E2E32", zorder=6, **dash))
    holes = rwk_cover_screws()
    for x, v in holes:
        for r in (RWK_LOCK_CLR_D, RWK_LOCK_CLR_D / 2):
            ax.add_patch(Circle((U(v), V(x)), r * BIG, fc="white", ec=C_OUT, lw=0.8, zorder=7))
    xs, ys = sorted({q[0] for q in holes}), sorted({q[1] for q in holes})
    for p, q in ((cy1, ys[1]), (ys[1], ys[0]), (ys[0], cy0)):
        dh(p, q, py - 45, above=False)
    dh(cy1, cy0, py - 110, above=False)
    for p, q in ((cx0, xs[0]), (xs[0], xs[1]), (xs[1], cx1)):
        dv(ox - 35, p, q, right=False)
    dv(U(cy0) + 40, cx0, cx1, right=True)
    ax.text(U((cy0 + cy1) / 2), V((cx0 + cx1) / 2), "GRIP TAPE\n(dashed)", ha="center", va="center", fontsize=5, color=C_OUT, zorder=8, **FONT)
    ax.text(ox - 60, py - 190, f"4× {fmt_dia(RWK_LOCK_CLR_D)}, 90° countersunk flush for M6 × {RWK_COVER_SCREW_L}\nflat heads. Bevel {fmt_mm(bv)} × 45°, {fmt_mm(be)} on the\ncorridor edge (top).", ha="left", va="top", fontsize=5, color=C_OUT, **FONT)


def sheet10():
    """Sheet 10 — GRATE CUT-PLAN: the 4 molded-FRP grate sections (9 pieces) laid out for the fabricator,
    each dimensioned with its cut features (spray-bar slits, drum-exit punch-out, near bump-out,
    muslin notches), its panel joints and FRP hold-down-clip positions (WF5, one at each piece corner).
    Molded GRP ships in 3'×10' (914×3048mm) panels: the near deck is 4 shorter panels, the far deck one
    run that splices at one seam, the right deck 3 sections split at the cantilever-arm centers."""
    C_GRP = "#FFFFFF"; C_CUT = C_OUT; C_CLIP = C_OUT   # single-part cut plan: monochrome (house style)
    W, WW = WALKWAY_W, WALKWAY_NEAR_WIDE_W          # 300 / 500
    RW = WALKWAY_RIGHT_W                            # 245
    nf_len = WALKWAY_RIGHT_X - (WALKWAY_LEFT_X + WALKWAY_W)                 # 3749 — near/far end at the right walkway
    gap = WALKWAY_GRATE_WALL_GAP                                            # 10 — grate wall edge off the wall
    lr_len = WALKWAY_LR_GRATE_L                                             # 2342 — left/right trimmed between the plates
    GRP_MAX = WALKWAY_GRP_PANEL_L                  # 10 ft molded panel length
    slit_c = SPRAY_BAR_SLIT_X - (WALKWAY_LEFT_X + WALKWAY_W)   # slit X within the near/far piece
    # Spray-slit support: the grate on EACH side of the slit bears on the flanking wall bracket.
    _st = WALKWAY_BRACKET_XS
    flL = max(s for s in _st if s < SPRAY_BAR_SLIT_X) - (WALKWAY_LEFT_X + WALKWAY_W)   # left flanking bracket (within-piece X)
    flR = min(s for s in _st if s > SPRAY_BAR_SLIT_X) - (WALKWAY_LEFT_X + WALKWAY_W)   # right flanking bracket
    far_seam = max(s for s in _st if s - (WALKWAY_LEFT_X + WALKWAY_W) <= GRP_MAX) - (WALKWAY_LEFT_X + WALKWAY_W)   # on a bracket

    def slit(y, y0, depth):
        """Spray-bar pole slit from the deck inner edge to the tray lip (y0..y0+depth) + the flanking-bracket
        support marks (▲)."""
        ax.add_patch(Rectangle((slit_c - SPRAY_BAR_SLIT_W / 2, y0), SPRAY_BAR_SLIT_W, depth,
                               fc="#FFFFFF", ec=C_CUT, lw=1.1, zorder=6))
        for fx in (flL, flR):
            ax.plot([fx], [y - 20], marker="^", ms=7, color=C_OUT, zorder=9)   # ▲ bears on a bracket
    lw_l, lw_r = WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R             # punch-out 800-1560
    lw_w = WALKWAY_LEFT_WIDE_W                      # 600
    tb_l, tb_r = WALKWAY_LEFT_TAB_YD_L, WALKWAY_LEFT_TAB_YD_R             # grate tab: half an arm past the end arms
    ear = WALKWAY_NEAR_WIDE_EAR                     # near widened piece's ear over each transition arm
    mn0, mnd, mnw = WALKWAY_MUSLIN_NOTCH_YD0, WALKWAY_MUSLIN_NOTCH_DX, WALKWAY_MUSLIN_NOTCH_DY  # 1902/100/150
    nw_l, nw_r = WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R               # 1165-3193

    fig, ax = plt.subplots(figsize=(18, 11))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-500, 4400); ax.set_ylim(-700, 3980)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(1950, 3900, "GRATE CUT-PLAN — 4 molded-FRP sections, 9 pieces (fabricator drawing)",
            ha="center", va="bottom", fontsize=10, color=C_OUT, fontweight="bold", **FONT)

    def joint(x, y0, y1):
        """A butt joint between two grate pieces (each landing on a support)."""
        ax.plot([x, x], [y0 - 20, y1 + 20], color=C_OUT, lw=1.6, ls=(0, (5, 3)), zorder=8)

    def clips(run, at):
        """The clips of every piece of one run; `at` maps (X, Yd) to the page."""
        pts = [at(x, v) for piece, x, v in walkway_clip_points() if piece.startswith(run)]
        ax.plot(*zip(*pts), ls="", marker="s", ms=3.4, color=C_CLIP, zorder=9)
        return len(pts)

    def chain(pts, y_dim):
        """A dimension chain along a piece bottom locating every cutout edge (skips <25mm slivers)."""
        for a, b in zip(sorted(set(pts))[:-1], sorted(set(pts))[1:]):
            if b - a >= 25:
                draw_dim_h(ax, a, b, y_dim, f"{fmt_mm(b - a)}", fs=4.5, above=False, font=FONT)

    # The LEFT + RIGHT pieces run along Yd: drawn seen from above with X up the page, so Yd runs right → left
    # (far wall-edge end at the piece's left end) — `yd` maps a Yd station to the page.
    def yd(v): return C_WID - gap - v

    y = 2850
    # ── LEFT piece (2342 × 300, punch-out to 600 over Yd800-1560, muslin notch — both on the tray edge, up) ──
    ax.add_patch(Rectangle((0, y), lr_len, W, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))
    ax.add_patch(Rectangle((yd(tb_r), y + W), tb_r - tb_l, lw_w - W, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))  # punch-out tab
    ax.text(yd((lw_l + lw_r) / 2), y + W + (lw_w - W) / 2, f"DRUM-EXIT\nPUNCH-OUT\n{fmt_mm(lw_w)} deep",
            ha="center", va="center", fontsize=6, color=C_OUT, fontweight="bold", **FONT, zorder=7)
    ax.add_patch(Rectangle((yd(mn0 + mnw), y + W - mnd), mnw, mnd, fc="#FFFFFF", ec=C_CUT, lw=1.1, ls=(0, (3, 2)), zorder=6))  # muslin notch
    ax.text(0, y + lw_w + 80, "LEFT WALKWAY GRATE (removable lift-out) — 1 pc, no clips (gravity)\nfrom above: tray edge UP, far wall LEFT",
            ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    draw_dim_h(ax, 0, lr_len, y - 170, f"{fmt_mm(lr_len)}", fs=4.5, above=False, font=FONT)
    draw_dim_v(ax, -60, y, y + W, f"{fmt_mm(W)}", fs=5.5, right=False, font=FONT)
    # cutout dims — punch-out (width above, 600 depth on the right) + muslin notch depth + position chain
    draw_dim_h(ax, yd(tb_r), yd(tb_l), y + lw_w + 30, f"{fmt_mm(tb_r - tb_l)}", fs=4.5, font=FONT)
    draw_dim_v(ax, yd(tb_l) + 58, y, y + lw_w, f"{fmt_mm(lw_w)}", fs=4.5, right=True, font=FONT, lbl_bg=True)
    draw_dim_v(ax, yd(mn0 + mnw) - 26, y + W - mnd, y + W, f"{fmt_mm(mnd)}", fs=4.5, right=False, font=FONT)
    ax.text(yd(mn0) + 20, y + W - mnd / 2, f"MUSLIN NOTCH {mnd}×{mnw}", ha="left", va="center",
            fontsize=5.5, color=C_CUT, **FONT, zorder=9)
    chain([yd(v) for v in (gap, tb_l, tb_r, mn0, mn0 + mnw, C_WID - gap)], y - 108)

    # ── RIGHT piece (2342 × 245, muslin notch on the tray edge, down) ──
    y = 2250
    ax.add_patch(Rectangle((0, y), lr_len, RW, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))
    ax.add_patch(Rectangle((yd(mn0 + mnw), y), mnw, mnd, fc="#FFFFFF", ec=C_CUT, lw=1.1, ls=(0, (3, 2)), zorder=6))
    rj = [round(u + RWK_ARM_W / 2) for u in RWK_UP_YDS]      # splits at the cantilever-arm centers (Yd)
    joint(yd(rj[1]), y, y + RW)
    (ox0, ox1), oy0, oe = [v - RWK_X_L for v in RWK_OPEN_X], RWK_OPEN_YD[0], RWK_OPEN_EXIT_YD
    ax.add_patch(Polygon([(yd(v), y + x - RWK_X_L) for x, v in RWK_OPEN_OUTLINE], closed=True, fc="#FFFFFF", ec=C_CUT, lw=1.1, zorder=6))
    for jx, a, b in ((rj[0], -20, ox0), (oe[0], ox1, RW + 20)):                     # the near joint steps round the opening
        ax.plot([yd(jx)] * 2, [y + a, y + b], color=C_OUT, lw=1.6, ls=(0, (5, 3)), zorder=8)
    ax.plot([yd(v) for _, v in rwk_cover_screws()], [y + x - RWK_X_L for x, _ in rwk_cover_screws()], ls="", marker="o", ms=4, mfc="white", mec=C_CLIP, zorder=9)
    ax.text(yd((RWK_OPEN_YD[1] + rj[1]) / 2), y + RW / 2, "CENTER\nBRIDGE", ha="center", va="center",
            fontsize=4.5, color=C_OUT, **FONT, zorder=7)
    nc = clips("right", lambda x, v: (yd(v), y + x - RWK_X_L))
    n_clips = nc
    fx, fv = walkway_film_clips()["right-far"]
    leader(ax, yd(fv), y + fx - RWK_X_L, yd(fv) - 40, y + RW + 28, f"these two clips {fmt_mm(fx - RWK_X_L)} from the tray edge", color=C_CLIP, fs=5.2, ha="right", va="center", arrow_style="-|>", font=FONT)
    ax.text(0, y + RW + 60, f"RIGHT WALKWAY GRATE (cantilever) — 3 pcs · {nc} clips (WF5) · tray edge DOWN, far wall LEFT",
            ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    draw_dim_h(ax, 0, lr_len, y - 170, f"{fmt_mm(lr_len)}", fs=4.5, above=False, font=FONT)
    draw_dim_v(ax, -60, y, y + RW, f"{fmt_mm(RW)}", fs=4.5, right=False, font=FONT)
    # muslin notch — depth + width + position chain
    draw_dim_v(ax, yd(mn0 + mnw) - 26, y, y + mnd, f"{fmt_mm(mnd)}", fs=4.5, right=False, font=FONT)
    ax.text(yd(mn0) + 20, y + mnd / 2, f"MUSLIN NOTCH {mnd}×{mnw}", ha="left", va="center",
            fontsize=5.5, color=C_CUT, **FONT, zorder=9)
    chain([yd(v) for v in (gap, rj[0], rj[1], mn0, mn0 + mnw, C_WID - gap)], y - 108)
    # ribbon pipe-clearance slots (RWK_GRATE_SLOT_X × RWK_GRATE_SLOT_YDS, as the 3D grate holes), X from the tray edge
    sx0, sx1 = (v - RWK_X_L for v in RWK_GRATE_SLOT_X)
    for b0, b1 in RWK_GRATE_SLOT_YDS:
        ax.add_patch(Rectangle((yd(b1), y + sx0), b1 - b0, sx1 - sx0, fc="#FFFFFF", ec=C_CUT, lw=1.1, zorder=6))
    draw_dim_v(ax, lr_len + 30, y, y + sx0, f"{fmt_mm(sx0)}", fs=4.5, right=True, font=FONT)
    draw_dim_v(ax, lr_len + 75, y + sx0, y + sx1, f"{fmt_mm(sx1 - sx0)}", fs=4.5, right=True, font=FONT)
    s0, s1 = RWK_GRATE_SLOT_YDS[0]
    leader(ax, yd((s0 + s1) / 2), y + sx1, lr_len + 140, y + 60,
           f"RIBBON PIPE SLOT (Sheet 3), {fmt_num(sx0)}–{fmt_mm(sx1)} from the tray edge,\n{fmt_mm(s0 - gap)}–{fmt_mm(s1 - gap)} from the near wall edge",
           color=C_CUT, fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, yd((oy0 + rj[0]) / 2), y + ox1, yd(oy0) + 130, y + RW + 28, "PIPE OPENING: DETAIL H", color=C_CUT, fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)
    _detail_h(ax, 2560, 2970)

    # ── NEAR piece (4049 × 300, widened to 500 over X1165-3193, spray slit, GRP seam) ──
    y = 1350
    xoff_nw_l = nw_l - (WALKWAY_LEFT_X + WALKWAY_W)   # widened region within the piece
    xoff_nw_r = nw_r - (WALKWAY_LEFT_X + WALKWAY_W)
    ax.add_patch(Rectangle((0, y), nf_len, W, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))
    ax.add_patch(Rectangle((xoff_nw_l - ear, y + W), xoff_nw_r - xoff_nw_l + 2 * ear, WW - W, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))
    leader(ax, xoff_nw_r + ear / 2, y + W + (WW - W) * 0.6, xoff_nw_r + 200, y + W + 110,
           f"EAR {fmt_mm(ear)} × {fmt_mm(WW - W)} past each joint, TYP. 2\n(covers the transition arm; notched round the standard piece)",
           color=C_CUT, fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT)
    ax.text((xoff_nw_l + slit_c) / 2, y + W + (WW - W) / 2, f"BUMP-OUT to {WW} (EP/battery)",
            ha="center", va="center", fontsize=6, color=C_OUT, fontweight="bold", **FONT, zorder=7)
    near_slit = WW - (PROC_TRAY_YD_NEAR - gap)               # inside the bump-out: inner edge → tray lip
    slit(y, y + WW - near_slit, near_slit)
    nj = [xoff_nw_l, xoff_nw_r]                       # 3 panels: lift-out band · widened · std
    for jx in nj:
        joint(jx, y, y + W)
    ax.text(xoff_nw_l / 2, y + W / 2, "LIFT-OUT\nBAND", ha="center", va="center", fontsize=4.5, color=C_OUT, **FONT, zorder=7)
    nc = clips("near", lambda x, v: (x - WALKWAY_LEFT_X - WALKWAY_W, y + v - gap))
    n_clips += nc
    ax.text(0, y + W + 300, f"NEAR WALKWAY GRATE — 3 pcs (door-end lift-out band · widened · standard) · {nc} clips (WF5) · slit {fmt_mm(SPRAY_BAR_SLIT_W)}",
            ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    draw_dim_v(ax, -60, y, y + W, f"{fmt_mm(W)}", fs=4.5, right=False, font=FONT)
    # cutout dims — bump-out (width above, 500 depth on the right) + position chain (incl. the 30 slit);
    # the position chain replaces the overall length line on the long near/far sections (2026-08-19)
    draw_dim_h(ax, xoff_nw_l - ear, xoff_nw_r + ear, y + WW + 30, f"{fmt_mm(round(xoff_nw_r - xoff_nw_l + 2 * ear, 1))} (joint to joint {fmt_mm(xoff_nw_r - xoff_nw_l)} + 2 ears)", fs=4.5, font=FONT)
    draw_dim_v(ax, xoff_nw_r + 58, y, y + WW, f"{fmt_mm(WW)}", fs=4.5, right=True, font=FONT)
    chain([0, xoff_nw_l, slit_c - SPRAY_BAR_SLIT_W / 2, slit_c + SPRAY_BAR_SLIT_W / 2, xoff_nw_r, nf_len], y - 92)
    draw_dim_v(ax, slit_c - SPRAY_BAR_SLIT_W / 2 - 30, y + WW - near_slit, y + WW,
               f"{fmt_mm(near_slit)} SLIT", fs=4.5, right=False, lbl_bg=True, font=FONT)
    # riser clearance holes (NEAR_GRATE_HOLES, as the 3D near deck): X located from the panel joints, Yd from the wall edge
    x_org = WALKWAY_LEFT_X + WALKWAY_W
    for hx, hy, hr in NEAR_GRATE_HOLES:
        ax.add_patch(Circle((hx - x_org, y + hy - gap), hr, fc="#FFFFFF", ec=C_CUT, lw=1.1, zorder=6))
    hxs = sorted(hx - x_org for hx, _, _ in NEAR_GRATE_HOLES)
    hole_chain = sorted(set([xoff_nw_l] + hxs))
    for a_, b_ in zip(hole_chain[:-1], hole_chain[1:]):
        draw_dim_h(ax, a_, b_, y - 150, f"{fmt_mm(b_ - a_)}", fs=4.5, above=False, font=FONT)
    for hx in hxs:
        ax.plot([hx, hx], [y - 150, y], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    leader(ax, NEAR_GRATE_HOLES[1][0] - x_org, y + NEAR_GRATE_HOLES[1][1] - gap, -400, y + W + 225,
           "RISER HOLES (from wall edge):\n"
           + "\n".join(f"{fmt_dia(2 * hr)} · {fmt_mm(hy - gap)} (Yd{hy}) · X{hx}" for hx, hy, hr in NEAR_GRATE_HOLES),
           color=C_CUT, fs=5.2, ha="left", va="top", arrow_style="-|>", font=FONT)

    # ── FAR piece (4049 × 300, spray slit, seam) ──
    y = 650
    ax.add_patch(Rectangle((0, y), nf_len, W, fc=C_GRP, ec=C_OUT, lw=1.4, zorder=5))
    far_slit = PROC_TRAY_YD_FAR - (C_WID - gap - W)
    slit(y, y, far_slit)   # drawn inner (tray) edge DOWN, as in plan: inner edge → tray lip
    ax.plot([far_seam, far_seam], [y - 20, y + W + 20], color=C_OUT, lw=1.6, ls=(0, (8, 2, 1, 2)), zorder=8)
    nc = clips("far", lambda x, v: (x - WALKWAY_LEFT_X - WALKWAY_W, y + v - (C_WID - gap - W)))
    n_clips += nc
    assert n_clips == WALKWAY_GRATE_CLIP_N, (n_clips, WALKWAY_GRATE_CLIP_N)
    ax.text(0, y + W + 80, f"FAR WALKWAY GRATE — 2 pcs spliced at the seam · {nc} clips (WF5) · spray-bar slit {fmt_mm(SPRAY_BAR_SLIT_W)}",
            ha="left", va="bottom", fontsize=7, color=C_OUT, fontweight="bold", **FONT)
    draw_dim_v(ax, -60, y, y + W, f"{fmt_mm(W)}", fs=4.5, right=False, font=FONT)
    chain([0, slit_c - SPRAY_BAR_SLIT_W / 2, slit_c + SPRAY_BAR_SLIT_W / 2, far_seam, nf_len], y - 92)
    draw_dim_v(ax, slit_c + SPRAY_BAR_SLIT_W / 2 + 30, y, y + far_slit,
               f"{fmt_mm(far_slit)}\nSLIT", fs=4.5, right=True, lbl_bg=True, font=FONT)

    # ── Notes / legend ──
    notes = [
        "GRATE CUT-PLAN NOTES:",
        f"1. Material: {fmt_stock(WALKWAY_GRATE_T)} molded GRP, vinyl-ester, grit top (McNichols MS-S-100); ships 3'×10' (914×3048mm).",
        f"2. Only the far run ({fmt_mm(nf_len)}) exceeds the 3,048 panel: ONE seam, landed on a bracket. Near = 3 panels, right = 3; every joint on a support.",
        f"3. HOLD-DOWN CLIPS (WF5): 316 SS Type M saddle clips, ONE AT EACH CORNER of every clipped piece (■) — no intermediates, none shared across a joint: {WALKWAY_GRATE_CLIP_N} in all ({(WALKWAY_GRATE_CLIP_N + RWK_COVER_SCREW_N) // 4} pieces × 4, less the {RWK_COVER_SCREW_N} corners held by the pipe cover's screws, ○; the widened near piece's outer pair at its ear tips, over the transition arms)."
        f" Each takes an 8.8 ZINC M{WALKWAY_CLIP_SCREW_D}×{WALKWAY_CLIP_SCREW_L} screw into an M{WALKWAY_CLIP_SCREW_D} rivet nut in the support tube's top wall (tapped M{WALKWAY_CLIP_SCREW_D} where the support is solid or carries a bearing plate) — Sheet 2.",
        "4. LEFT walkway lifts out by gravity — NO clips (removed before panel transport).",
        f"5. WALL EDGES: every grate wall edge stands {fmt_mm(gap)} off the wall, clear of the bracket plates. Near/far keep the"
        f" full {fmt_mm(W)} ({fmt_mm(WW)} bump-out) depth, shifted inboard; left/right are trimmed to {fmt_mm(lr_len)} between the plates.",
        f"6. SPRAY-BAR SLIT: deck inner edge to the tray lip only ({fmt_mm(near_slit)} near, {fmt_mm(far_slit)} far; plan view, Yd up). The grate on"
        f" EACH side of the slit bears on the flanking wall bracket (▲, X{fmt_num(flL + WALKWAY_LEFT_X + WALKWAY_W)} / X{fmt_num(flR + WALKWAY_LEFT_X + WALKWAY_W)}) — both sides supported.",
        f"7. BEVEL the underside of the near + far decks' wall edges {fmt_mm(WALKWAY_DECK_BEVEL)} × 45°: it clears the weld on top of the bracket arms. Field-seal all cut edges and the bevel (epoxy kit); cut features: spray-bar slits, drum-exit punch-out (left),"
        f" near bump-out + its 2 ears, muslin notches (left+right), {len(NEAR_GRATE_HOLES)} riser holes (near), the ribbon pipe slot and the pipe opening with its 2 pockets (right)."
        " All dims from tbs_constants — see report §8 + §10.4.",
        f"8. PIPE COVER: 304 stainless on {fmt_in(RWK_COVER_RUBBER_T)} rubber strips laid on the deck round the opening, {RWK_COVER_SCREW_N}× M6 × {RWK_COVER_SCREW_L} flat heads into the rivet nuts below; {fmt_mm(RWK_COVER_TAPE_T)} grip tape, stopping {fmt_mm(RWK_COVER_X[1] - RWK_COVER_TAPE[2])} short of the corridor edge. MEASURE THE PLATE ON ARRIVAL: over {fmt_mm(RWK_COVER_T_MAX)} thick, return it (the film's carriage passes over that edge).",
    ]
    ax.plot([-380], [460], marker="s", ms=3.4, color=C_CLIP)
    ax.text(-350, 460, "= FRP hold-down clip (WF5)", ha="left", va="center", fontsize=6.5, color=C_CLIP, **FONT)
    draw_notes(ax, notes, -450, 320, spacing=58, fs=7, width=4600, font=FONT)

    title_block(ax, "SHEET 10 OF 11", drawing_title="PERIMETER WALKWAY",
                subtitle=f"GRATE CUT-PLAN — 4 GRP SECTIONS, 9 PIECES · {WALKWAY_GRATE_CLIP_N} CORNER CLIPS")
    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet10.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet10.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 11 — Bracket + Foot Plates (fabrication)
#
# The three drilled plates of the walkway brackets, each a single-part blueprint at
# one common scale (every panel shares the same Z span, widths in proportion):
#   PANEL 1 — standard wall-bracket plate face (−Yd), 3× M12 triangular pattern
#   PANEL 2 — widened wall-bracket plate face (−Yd), 4× M12 rectangular pattern
#   PANEL 3 — left floor-leg foot plate (plan, looking down), 4-hole pattern
# ═══════════════════════════════════════════════════════════════════════════════
def sheet11():
    C_BOLT = "#505058"
    C_GHOST = "#808080"
    HOLE_D = M12_CLR_D
    HOLE_R_B = HOLE_D / 2
    brkt_arm_z = WALKWAY_H - WALKWAY_GRATE_T          # 115 — arm top = grate bottom
    grate_bot, grate_top = brkt_arm_z, WALKWAY_H
    bolt_z_hi = WALKWAY_BRACKET_UPPER_BOLT_Z          # 175 — shared by both wall brackets

    # Panel x-spans (mm); every panel in both rows shares one Z span (and one row height) so all six print
    # at one scale. Row 1: the two wall-bracket plates + the foot plate. Row 2: the gusset blanks + the
    # right-walkway wall cleat (section + face).
    Z_LO, Z_HI = -165, 265
    SPANS = [(-WALKWAY_REINF_W / 2 - 64, WALKWAY_REINF_W / 2 + 70),
             (-WALKWAY_REINF_W / 2 - 64, WALKWAY_REINF_W / 2 + 70),
             (-LEFT_WK_CANT_FOOT[0] / 2 - 45, LEFT_WK_CANT_FOOT[0] / 2 + 45)]
    SPANS2 = [(-75, 175), (-135, 165), (-RWK_CLEAT_W / 2 - 75, RWK_CLEAT_W / 2 + 85)]
    from matplotlib.gridspec import GridSpec
    fig = plt.figure(figsize=(22, 16.5))
    fig.patch.set_facecolor(BG)
    gs = GridSpec(2, 1, figure=fig, left=0.02, right=0.98, top=0.985, bottom=0.075, hspace=0.03)
    gs1 = gs[0].subgridspec(1, 3, width_ratios=[b - a for a, b in SPANS], wspace=0.06)
    gs2 = gs[1].subgridspec(1, 3, width_ratios=[b - a for a, b in SPANS2], wspace=0.06)
    axs = [fig.add_subplot(gs1[0, i]) for i in range(3)]
    axs2 = [fig.add_subplot(gs2[0, i]) for i in range(3)]
    for ax, (a, b) in list(zip(axs, SPANS)) + list(zip(axs2, SPANS2)):
        ax.set_facecolor(BG)
        ax.set_xlim(a, b); ax.set_ylim(Z_LO, Z_HI)
        ax.set_aspect("equal"); ax.axis("off")

    def holes(ax, pts):
        for bx, bz in pts:
            ax.add_patch(Circle((bx, bz), HOLE_R_B, fc=BG, ec=C_BOLT, lw=1.5, zorder=8))
            ch = HOLE_R_B + 3
            ax.plot([bx - ch, bx + ch], [bz, bz], color=C_BOLT, lw=0.6, zorder=9)
            ax.plot([bx, bx], [bz - ch, bz + ch], color=C_BOLT, lw=0.6, zorder=9)

    def wall_plate(ax, title, plate_w, ext_w, vert, t, arm_bot, arm_depth, arm_w, arm_ww, bolts, outline, bolt_z_lo,
                   bolt_x_off, lbls, notes_b):
        pl2, pr2 = -plate_w / 2, plate_w / 2
        pe2 = ext_w / 2
        ax.text(0, Z_HI - 5, title, ha="center", va="top", fontsize=8, color=C_OUT,
                fontweight="bold", **FONT, zorder=15)
        # the EXTERIOR reinforcing plate behind the wall, centered on the bolt valley: its two outer crest flats + WW4 stitches
        crest_c = CONTAINER_CORR_PITCH / 2
        rz0, rz1 = WALKWAY_REINF_Z0, WALKWAY_REINF_Z0 + WALKWAY_REINF_H
        for sx_ in (-1, 1):
            ax.add_patch(Rectangle((sx_ * crest_c - CONTAINER_CORR_CREST / 2, 0), CONTAINER_CORR_CREST, rz1,
                                   fc="#F0F0F0", ec="none", zorder=1))
            for zz in (rz0, rz1):
                ax.plot([sx_ * crest_c - WALKWAY_WW4_STITCH_L / 2, sx_ * crest_c + WALKWAY_WW4_STITCH_L / 2], [zz, zz],
                        color=C_OUT, lw=3.2, solid_capstyle="butt", zorder=7)
        ax.add_patch(Rectangle((-pe2, rz0), ext_w, WALKWAY_REINF_H, fc="none", ec=C_OUT, lw=1.3, ls="-.", zorder=2))
        ax.text(-crest_c, vert / 2, "OUTER CREST", rotation=90, ha="center", va="center", fontsize=5, color=C_DIM, **FONT, zorder=3)
        draw_dim_h(ax, crest_c - CONTAINER_CORR_CREST / 2, crest_c + CONTAINER_CORR_CREST / 2, rz1 + 8,
                   f"{fmt_mm(CONTAINER_CORR_CREST)} CREST", fs=5.5, above=True, font=FONT)
        leader(ax, crest_c + WALKWAY_WW4_STITCH_L / 2, rz1, pe2 + 4, rz1 + 24,
               f"WW4 · {_WW['WW4'].split(',')[0]}\n{WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)} per crest\n(top + bottom edge)", color=C_OUT, fs=5.2, ha="left", va="bottom",
               arrow_style="-|>", font=FONT)
        ax.add_patch(Rectangle((pl2, 0), plate_w, vert, fc=C_BRKT, ec=C_OUT, lw=2.0, zorder=5, alpha=0.85))
        # gusset + arm footprints welded on the interior face (hidden from the −Yd view)
        ax.add_patch(Rectangle((-t / 2, 0), t, arm_bot, fc="#606870", ec=C_OUT, lw=1.0, ls="--",
                               zorder=6, alpha=0.5))
        ax.text(t / 2 + 3, arm_bot * 0.75, f"GUSSET {fmt_mm(t)}\nWW3 · {_WW['WW3']}", ha="left", va="center", fontsize=5,
                color=C_DIM, **FONT, zorder=15, bbox=LBL_BG)
        # the arm tube's end weld footprint on the plate face: tube width × tube depth
        ax.add_patch(Rectangle((-arm_w / 2, arm_bot), arm_w, arm_depth, fc="none", ec=C_OUT, lw=1.2, ls="--", zorder=6))
        ax.text(pr2 + 4, (arm_bot + brkt_arm_z) / 2,
                f"ARM {fmt_in(arm_w)[:-2]}×{fmt_in(arm_depth)} TUBE\n{arm_ww} · {_WW[arm_ww]}\ntop Z={fmt_num(brkt_arm_z)}",
                ha="left", va="center", fontsize=5, color=C_DIM, **FONT, zorder=15, bbox=LBL_BG)
        for z in [grate_bot, grate_top]:
            ax.plot([-pe2 - 10, pe2 + 10], [z, z], color=C_GHOST, lw=0.8, ls=(0, (6, 4)), zorder=3, alpha=0.6)
        ax.text(pe2 + 4, (grate_bot + grate_top) / 2, f"GRATE\n{fmt_mm(WALKWAY_GRATE_T)}",
                ha="left", va="center", fontsize=5, color=C_GHOST, **FONT, zorder=15)
        holes(ax, bolts)
        ax.plot(*zip(*outline), color=C_BOLT, lw=0.6, ls=(0, (3, 3)), zorder=7, alpha=0.5)
        for (bx, bz), (tx, tz, ha, va, txt) in zip(bolts, lbls):
            sgn = 1 if bx >= 0 else -1
            tip = (bx + sgn * (HOLE_R_B + 1), bz) if bx != 0 else (0, bz + HOLE_R_B + 1)
            leader(ax, tip[0], tip[1], tx, tz, txt, color=C_BOLT, fs=5.5, ha=ha, va=va,
                   arrow_style="-|>", font=FONT, lbl_bg=True)
        dim_x2 = -pe2 - 22
        draw_dim_v(ax, dim_x2, 0, bolt_z_lo, f"{fmt_mm(bolt_z_lo)}", fs=6.5, right=True, font=FONT)
        draw_dim_v(ax, dim_x2, bolt_z_lo, bolt_z_hi, f"{fmt_mm(bolt_z_hi - bolt_z_lo)}", fs=6.5,
                   right=True, font=FONT)
        draw_dim_v(ax, dim_x2, bolt_z_hi, vert, f"{fmt_mm(vert - bolt_z_hi)}", fs=6.5, right=True, font=FONT)
        draw_dim_v(ax, dim_x2 - 8, 0, vert, f"{fmt_mm(vert)}", fs=6, right=False, font=FONT)
        draw_dim_v(ax, dim_x2 - 24, rz0, rz1, f"{fmt_stock(WALKWAY_REINF_H)} EXTERIOR PLATE", fs=6, right=False, font=FONT)
        draw_dim_v(ax, dim_x2 - 24, 0, rz0, f"{fmt_mm(rz0)}", fs=6, right=False, font=FONT)
        draw_dim_h(ax, pl2, -bolt_x_off, bolt_z_lo - 22, f"{fmt_mm(plate_w / 2 - bolt_x_off)}", fs=6,
                   above=False, lbl_bg=True, font=FONT)
        draw_dim_h(ax, -bolt_x_off, bolt_x_off, bolt_z_lo - 22, f"{fmt_mm(bolt_x_off * 2)}", fs=6.5,
                   above=False, lbl_bg=True, font=FONT)
        draw_dim_h(ax, pl2, pr2, -14, f"{fmt_mm(plate_w)} PLATE", fs=6, above=False, font=FONT)
        draw_dim_h(ax, -pe2, pe2, -32, f"{fmt_mm(ext_w)} EXTERIOR REINFORCING PLATE (behind the wall)", fs=6, above=False, font=FONT)
        ax.text(0, rz1 + 8, f"MOUNTING PLATE\n{fmt_mm(t)} STEEL · {plate_w}×{fmt_mm(vert)}",
                ha="center", va="bottom", fontsize=6.5, color=C_OUT, fontweight="bold", **FONT, zorder=15)
        a, b = ax.get_xlim()
        draw_notes(ax, notes_b, a + 5, -58, spacing=7, fs=5.5, title_fs=6, color=C_DIM,
                   title_color=C_OUT, font=FONT, wrap=52, width=b - a - 10)

    # ── PANEL 1 — standard bracket plate (Sheet 2) ──────────────────────────
    BRKT_T, BRKT_VERT, PLATE_W = WALKWAY_BRACKET_T, WALKWAY_BRACKET_H, WALKWAY_BRACKET_PLATE_W
    BOLT_X_OFF = WALKWAY_BRACKET_BOLT_DX
    bolt_z_lo = WALKWAY_BRACKET_BOLT_Z_LO
    arm_bot = brkt_arm_z - WALKWAY_BRACKET_ARM_H
    pl2, pr2 = -PLATE_W / 2, PLATE_W / 2
    wall_plate(axs[0], "STANDARD BRACKET PLATE — FACE (−Yd)", PLATE_W, WALKWAY_REINF_W, BRKT_VERT, BRKT_T,
               arm_bot, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_W, "WW1",
               [(-BOLT_X_OFF, bolt_z_lo), (BOLT_X_OFF, bolt_z_lo), (0, bolt_z_hi)],
               [(-BOLT_X_OFF, bolt_z_lo), (BOLT_X_OFF, bolt_z_lo), (0, bolt_z_hi), (-BOLT_X_OFF, bolt_z_lo)],
               bolt_z_lo, BOLT_X_OFF,
               [(pl2 - 4, bolt_z_lo + 20, "right", "top", f"BOLT 1\nM12\n({fmt_mm(HOLE_D)} CLR)"),
                (pr2 + 8, bolt_z_lo - 10, "left", "top", f"BOLT 2\nM12 ({fmt_mm(HOLE_D)} CLR)"),
                (pr2 + 8, bolt_z_hi + 12, "left", "bottom", f"BOLT 3\nM12 ({fmt_mm(HOLE_D)} CLR)\nON GUSSET CL")],
               ["STANDARD PLATE NOTES:",
                "1. Triangular pattern: 2 lower + 1 upper.",
                f"2. Lower pair at Z={fmt_mm(bolt_z_lo)}, X=±{fmt_mm(BOLT_X_OFF)} from CL — no wider, so each crush sleeve bears whole on the wall's inner flat.",
                f"3. Upper bolt at Z={fmt_mm(bolt_z_hi)} (above grating deck Z={fmt_mm(WALKWAY_H)}), centered on gusset CL.",
                f"4. All holes {fmt_mm(HOLE_D)} clearance for M12 (WF1).",
                f"5. Exterior reinforcing plate (dash-dot) {fmt_mm(WALKWAY_REINF_W)} of {fmt_in(WALKWAY_REINF_T)} × {fmt_in(WALKWAY_REINF_H)} flat bar, the same holes on its CL: head outside, nut on the bracket face."
                f" Centered on the bolt valley it covers both neighboring outer crest flats; WW4 stitches each, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)} (Sheet 2 note 4).",
                "6. Qty 11. Section: Sheet 2.",
                ])

    # ── PANEL 2 — widened bracket plate (Sheet 7) ───────────────────────────
    W_BRKT_T, W_BRKT_VERT, W_PLATE_W = WALKWAY_WIDE_BRACKET_T, WALKWAY_WIDE_BRACKET_H, WALKWAY_BRACKET_PLATE_W_WIDE
    BOLT_X_OFF_W = WALKWAY_BRACKET_BOLT_DX
    bolt_z_lo_w = WALKWAY_BRACKET_BOLT_Z_LO_WIDE
    pl2, pr2 = -W_PLATE_W / 2, W_PLATE_W / 2
    n_wide = len([s for s in WALKWAY_BRACKET_XS
                  if WALKWAY_NEAR_WIDE_X_L <= s <= WALKWAY_NEAR_WIDE_X_R])
    wall_plate(axs[1], "WIDENED BRACKET PLATE — FACE (−Yd)", W_PLATE_W, WALKWAY_REINF_W, W_BRKT_VERT, W_BRKT_T,
               arm_bot, WALKWAY_BRACKET_ARM_H, WALKWAY_BRACKET_ARM_W_WIDE, "WW2",
               [(-BOLT_X_OFF_W, bolt_z_lo_w), (BOLT_X_OFF_W, bolt_z_lo_w),
                (-BOLT_X_OFF_W, bolt_z_hi), (BOLT_X_OFF_W, bolt_z_hi)],
               [(-BOLT_X_OFF_W, bolt_z_lo_w), (BOLT_X_OFF_W, bolt_z_lo_w), (BOLT_X_OFF_W, bolt_z_hi),
                (-BOLT_X_OFF_W, bolt_z_hi), (-BOLT_X_OFF_W, bolt_z_lo_w)],
               bolt_z_lo_w, BOLT_X_OFF_W,
               [(pl2 - 4, bolt_z_lo_w + 20, "right", "top", f"BOLT 1\nM12\n({fmt_mm(HOLE_D)} CLR)"),
                (pr2 + 8, bolt_z_lo_w - 10, "left", "top", f"BOLT 2\nM12 ({fmt_mm(HOLE_D)} CLR)"),
                (pl2 - 4, bolt_z_hi - 15, "right", "top", f"BOLT 3\nM12\n({fmt_mm(HOLE_D)} CLR)"),
                (pr2 + 8, bolt_z_hi + 25, "left", "bottom", f"BOLT 4\nM12 ({fmt_mm(HOLE_D)} CLR)")],
               ["WIDENED PLATE NOTES:",
                "1. Rectangular pattern: 2 lower + 2 upper.",
                f"2. Lower pair at Z={fmt_mm(bolt_z_lo_w)}, X=±{fmt_mm(BOLT_X_OFF_W)} from CL — no wider, so each crush sleeve bears whole on the wall's inner flat.",
                f"3. Upper pair at Z={fmt_mm(bolt_z_hi)} (above grating deck Z={fmt_mm(WALKWAY_H)}), same X offset as the lower pair.",
                f"4. All holes {fmt_mm(HOLE_D)} clearance for M12 (WF2).",
                f"5. Exterior reinforcing plate (dash-dot) {fmt_mm(WALKWAY_REINF_W)} of {fmt_in(WALKWAY_REINF_T_WIDE)} × {fmt_in(WALKWAY_REINF_H)} flat bar, the same holes on its CL: head outside, nut on the bracket face."
                f" Each deck-end pair of stations shares one {fmt_mm(WALKWAY_REINF_PAIR_W)} plate of {fmt_in(WALKWAY_REINF_T)} bar, {fmt_in(WALKWAY_REINF_H)} high, or {fmt_in(WALKWAY_REINF_H_TALL)} behind the folded near door (X{WALKWAY_NEAR_WIDE_X_L}'s). WW4 stitches each crest, {WALKWAY_WW4_STITCHES} × {fmt_mm(WALKWAY_WW4_STITCH_L)} (Sheet 2 note 4).",
                f"6. Qty {n_wide}. Section: Sheet 7.",
                ])

    # ── PANEL 3 — floor-leg foot plate (Sheet 6), plan ──────────────────────
    axB = axs[2]
    legx = LEFT_WK_CANT_LEG_X
    post = LEFT_WK_CANT_POST
    fl, fw, ft = LEFT_WK_CANT_FOOT
    fx0 = LEFT_WK_CANT_FOOT_X0
    nb = LEFT_WK_CANT_FOOT_BOLT_N
    FY = 110                                  # plate centre height in the shared Z frame
    axB.text(0, Z_HI - 5, "FLOOR-LEG FOOT PLATE — PLAN (looking down)",
             ha="center", va="top", fontsize=8, color=C_OUT, fontweight="bold", **FONT, zorder=15)
    axB.add_patch(Rectangle((-fl / 2, FY - fw / 2), fl, fw, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=5))
    post_cx = legx - (fx0 + fl / 2)           # post centre, plate-centred frame
    axB.add_patch(Rectangle((post_cx - post / 2, FY - post / 2), post, post, fill=False,
                            ec="#888", lw=0.8, ls=(0, (4, 3)), zorder=6))
    axB.add_patch(Rectangle((post_cx - post / 2 - LEFT_WK_CANT_RIB[0], FY - LEFT_WK_CANT_RIB[2] / 2), LEFT_WK_CANT_RIB[0], LEFT_WK_CANT_RIB[2], fill=False,
                            ec="#888", lw=0.8, ls=(0, (4, 3)), zorder=6))
    axB.text(post_cx, FY, "POST", ha="center", va="center", fontsize=5, color="#888",
             fontfamily="monospace", zorder=7)
    anchor_oxs = [dx - fl / 2 for dx in LEFT_WK_CANT_FOOT_BOLT_DX]
    anchor_oys = [FY - LEFT_WK_CANT_FOOT_BOLT_DY, FY + LEFT_WK_CANT_FOOT_BOLT_DY]
    holes(axB, [(ox, oy) for ox in anchor_oxs for oy in anchor_oys])
    axB.plot([anchor_oxs[0], anchor_oxs[1], anchor_oxs[1], anchor_oxs[0], anchor_oxs[0]],
             [anchor_oys[0], anchor_oys[0], anchor_oys[1], anchor_oys[1], anchor_oys[0]],
             color=C_BOLT, lw=0.6, ls=(0, (3, 3)), zorder=7, alpha=0.5)
    leader(axB, anchor_oxs[0] - HOLE_R_B * 0.7, anchor_oys[0] - HOLE_R_B * 0.7, -fl / 2 + 20, FY - fw / 2 - 45,
           f"WF4b · {nb}× M12 TO SUB-PLATE", color=C_BOLT, fs=6, ha="center", va="top",
           arrow_style="-|>", font=FONT)
    draw_dim_h(axB, -fl / 2, fl / 2, FY - fw / 2 - 8, f"{fmt_mm(fl)}", fs=6, above=False, font=FONT)
    draw_dim_v(axB, fl / 2 + 8, FY - fw / 2, FY + fw / 2, f"{fmt_mm(fw)}", fs=6, right=True, font=FONT)
    draw_dim_h(axB, anchor_oxs[0], anchor_oxs[1], FY + fw / 2 + 12,
               f"{fmt_mm(round(anchor_oxs[1] - anchor_oxs[0]))}", fs=5.5, above=True, font=FONT)
    draw_dim_h(axB, -fl / 2, anchor_oxs[0], FY + fw / 2 + 12,
               f"{fmt_mm(round(anchor_oxs[0] + fl / 2))}", fs=5.5, above=True, font=FONT)
    draw_dim_v(axB, -fl / 2 - 10, anchor_oys[0], anchor_oys[1],
               f"{fmt_mm(round(anchor_oys[1] - anchor_oys[0]))}", fs=5.5, right=False, font=FONT)
    a, b = axB.get_xlim()
    draw_notes(axB, [
        "FOOT PLATE NOTES:",
        f"1. {fl}×{fw}×{fmt_mm(ft)} steel plate; post (dashed) on its tray-side end, welded 5mm on 3 sides + a 3mm bevel weld, ground flush, on the tray side (WW7).",
        f"2. {nb}× {fmt_dia(HOLE_D)} holes, both columns on the door side of the post: M12×{FLOOR_BOLT_L} into the floor-anchor sub-plate's tapped holes (WF4b), over a {fmt_dia(FLOOR_RELIEF_D)} × {fmt_mm(FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply.",
        f"3. Hole rows ±{fmt_mm(LEFT_WK_CANT_FOOT_BOLT_DY)} about the bracket CL. Rib {fmt_num(LEFT_WK_CANT_RIB[0])} × {fmt_mm(LEFT_WK_CANT_RIB[1])} × {fmt_in(LEFT_WK_CANT_RIB[2])} on it (WW12).",
        f"4. Qty {len(LEFT_WK_CANT_LEG_YDS)}. Section: Sheet 6.",
    ], a + 5, -50, spacing=7, fs=5.5, title_fs=6, color=C_DIM, title_color=C_OUT, font=FONT,
       wrap=60, width=b - a - 10)

    # ── PANEL 4 — gusset blanks (right triangles, as the 3D's ruby_tri): leg along the arm = gusset reach
    # less the plate it butts; leg up the plate = the arm soffit (the transition arm is set down by its
    # bearing plate). ──────────────────────────────────────────────────────────────────────────────────
    axG = axs2[0]
    stations = WALKWAY_BRACKET_XS
    near_wide = [x for x in stations if WALKWAY_NEAR_WIDE_X_L <= x <= WALKWAY_NEAR_WIDE_X_R]
    n_trans = sum(x in (WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R) for x in near_wide)
    blanks = [("STANDARD", BRKT_T, arm_bot, 2 * len(stations) - len(near_wide), "Sheet 2"),
              ("WIDENED", W_BRKT_T, arm_bot, len(near_wide) - n_trans, "Sheet 7"),
              ("TRANSITION", W_BRKT_T, arm_bot - WALKWAY_TRANSITION_PLATE_T, n_trans, "Sheet 8")]
    axG.text(50, Z_HI - 5, "GUSSET BLANKS — FLAT (cut from plate)", ha="center", va="top", fontsize=8,
             color=C_OUT, fontweight="bold", **FONT, zorder=15)
    g_rows = [Z_HI - 140, Z_HI - 258, Z_HI - 376]
    for (name, gt, gh, qty, sheet), gz in zip(blanks, g_rows):
        gl = WALKWAY_GUSSET_REACH - gt
        axG.add_patch(Polygon([(0, gz), (0, gz + gh), (gl, gz + gh)], closed=True,
                              fc=C_BRKT, ec=C_OUT, lw=1.6, zorder=5, alpha=0.85))
        draw_dim_v(axG, -12, gz, gz + gh, f"{fmt_mm(gh)}", fs=6, right=False, font=FONT)
        draw_dim_h(axG, 0, gl, gz + gh + 10, f"{fmt_mm(gl)}", fs=6, above=True, font=FONT)
        axG.text(gl + 14, gz + gh / 2,
                 f"{name}\n{fmt_mm(gt)} plate · qty {qty}\nWW3 · {_WW['WW3']}\n(both legs) — {sheet}",
                 ha="left", va="center", fontsize=5.8, color=C_OUT, **FONT, zorder=15)
    draw_notes(axG, ["GUSSET NOTES:",
                     "1. Vertical leg welds to the plate face, horizontal leg to the arm soffit; the hypotenuse is free.",
                     f"2. Reach {fmt_mm(WALKWAY_GUSSET_REACH)} from the wall stops before the tray rim at Yd{PROC_TRAY_YD_NEAR}.",
                     ], -70, g_rows[-1] - 12, spacing=7, fs=5.5, title_fs=6, color=C_DIM, title_color=C_OUT,
               font=FONT, wrap=60, width=SPANS2[0][1] - SPANS2[0][0] - 10)

    # ── PANEL 5 — right-walkway WALL CLEAT, section looking along X (left corners, Sheet 3) ─────────────
    axC = axs2[1]
    corr, wall_t = CONTAINER_CORRUGATION_DEPTH, CONTAINER_WALL_SHEET_T
    axC.text(15, Z_HI - 5, "RIGHT-WALKWAY WALL CLEAT — SECTION (looking along X)", ha="center", va="top",
             fontsize=8, color=C_OUT, fontweight="bold", **FONT, zorder=15)
    axC.plot([SPANS2[1][0], SPANS2[1][1]], [0, 0], color=C_OUT, lw=0.8, ls=(0, (6, 3)), zorder=3)
    axC.text(SPANS2[1][1] - 4, 4, "floor Z0", ha="right", va="bottom", fontsize=5, color=C_DIM, **FONT)
    axC.add_patch(Rectangle((-wall_t, 0), wall_t, Z_HI - 30, fc="#909098", ec=C_OUT, lw=1.0, hatch="///", zorder=3))
    axC.add_patch(Rectangle((-corr, 0), corr - wall_t, Z_HI - 30, fc="#F0F0F0", ec="none", zorder=2))
    axC.plot([-corr, -corr], [0, Z_HI - 30], color=C_DIM, lw=0.6, ls="--", zorder=3)
    ext_y = -corr - RWK_CLEAT_T
    for py in (ext_y, 0):
        axC.add_patch(Rectangle((py, RWK_CLEAT_Z0), RWK_CLEAT_T, RWK_CLEAT_Z1 - RWK_CLEAT_Z0,
                                fc=C_BRKT, ec=C_OUT, lw=1.4, zorder=6, alpha=0.9))
    shelf_z0 = RWK_ARM_BOT - RWK_SHELF_T
    axC.add_patch(Rectangle((RWK_CLEAT_T, shelf_z0), RWK_SHELF_D - RWK_CLEAT_T, RWK_SHELF_T,
                            fc=C_BRKT, ec=C_OUT, lw=1.4, zorder=6, alpha=0.9))
    # the inner long beam end lands on the shelf, butting the plate (ghost, 2×1 tube on its 1in face)
    axC.add_patch(Rectangle((RWK_CLEAT_T, RWK_ARM_BOT), SPANS2[1][1] - RWK_CLEAT_T - 10, RWK_ARM_TOP - RWK_ARM_BOT,
                            fc="none", ec=C_GHOST, lw=1.0, ls=(0, (4, 3)), zorder=5))
    axC.text(SPANS2[1][1] - 14, (RWK_ARM_BOT + RWK_ARM_TOP) / 2, "INNER LONG BEAM\n(2×1 tube, ghost)",
             ha="right", va="center", fontsize=5, color=C_GHOST, **FONT, zorder=7)
    sr, hr, hh = WALKWAY_CLIP_SCREW_D / 2, 5.0, 4.0                    # M6 shank radius · hex head half-width (10 A/F) × height (91280A342)
    axC.add_patch(Rectangle((RWK_LOCK_YD_CLEAT - sr, RWK_ARM_TOP - RWK_LOCK_TOP_L), 2 * sr, RWK_LOCK_TOP_L, fc="#D8D8DC", ec=C_BOLT, lw=0.8, zorder=8))
    axC.add_patch(Rectangle((RWK_LOCK_YD_CLEAT - hr, RWK_ARM_TOP), 2 * hr, hh, fc=C_BOLT, ec=C_OUT, lw=0.8, zorder=9))
    leader(axC, RWK_LOCK_YD_CLEAT, RWK_ARM_TOP + hh, RWK_LOCK_YD_CLEAT + 40, RWK_ARM_TOP + 30,
           f"WF7 · M6×{RWK_LOCK_TOP_L} zinc hex through\nthe beam (Ø6.6) into an M6\ntap in the shelf, Loctite 243",
           color=C_BOLT, fs=5.5, ha="left", va="center", arrow_style="-|>", font=FONT)
    for bz in (RWK_CLEAT_BOLT_LO, WALKWAY_BRACKET_UPPER_BOLT_Z):
        _wall_bolt_stack(axC, bz, ext_y, RWK_CLEAT_T, corr, wall_t)
    leader(axC, ext_y - M12_WASHER_T - M12_HEAD_K, WALKWAY_BRACKET_UPPER_BOLT_Z + M12_HEX_AF / 2, ext_y - 16, WALKWAY_BRACKET_UPPER_BOLT_Z + 34,
           f"WF3 · M12×{M12_BOLT_L} +\nwashers, split lock\n+ nut; crush sleeve\nas Sheet 2",
           color=C_DIM, fs=5.5, ha="right", va="bottom", arrow_style="-|>", font=FONT)
    leader(axC, RWK_CLEAT_T, shelf_z0, RWK_CLEAT_T + 26, shelf_z0 - 30,
           f"WW8 · {_WW['WW8']}\n(shelf → back-plate)", color=C_OUT, fs=5.5, ha="left", va="center",
           arrow_style="-|>", font=FONT)
    draw_dim_v(axC, ext_y - 34, RWK_CLEAT_Z0, RWK_CLEAT_Z1, f"{fmt_mm(RWK_CLEAT_Z1 - RWK_CLEAT_Z0)}",
               fs=6, right=False, font=FONT)
    draw_dim_v(axC, ext_y - 58, 0, RWK_CLEAT_Z0, f"{fmt_mm(RWK_CLEAT_Z0)}", fs=6, right=False, font=FONT)
    leader(axC, RWK_SHELF_D, shelf_z0 + RWK_SHELF_T / 2, RWK_SHELF_D + 16, shelf_z0 - 20,
           f"{fmt_in(RWK_SHELF_T)} SHELF\ntop Z{fmt_num(RWK_ARM_BOT)}", color=C_DIM, fs=5.5, ha="left", va="center",
           arrow_style="-|>", font=FONT)
    draw_dim_h(axC, 0, RWK_SHELF_D, RWK_CLEAT_Z0 - 14, f"{fmt_mm(RWK_SHELF_D)}", fs=6, above=False, font=FONT)
    draw_dim_h(axC, ext_y, -corr, RWK_CLEAT_Z1 + 10, f"{fmt_in(RWK_CLEAT_T)}", fs=5.5, above=True, font=FONT)
    a2, b2 = axC.get_xlim()
    draw_notes(axC, ["WALL CLEAT NOTES:",
                     f"1. {fmt_in(RWK_CLEAT_T)} steel back-plate (inside) + exterior plate sandwich the wall on {RWK_CLEAT_WALL_BOLTS}× M12"
                     f" (WF3), one below the shelf and one above the beam, both clear of it. Qty 2 (near + far, left corners).",
                     f"2. The shelf is welded to the back-plate (WW8), underneath along its whole length and on top beside the beam. The inner long beam bears on it, locked by one M6 screw {fmt_mm(RWK_LOCK_YD_CLEAT)} from the wall (WF7; tail {fmt_mm(RWK_LOCK_TAIL)} below the shelf). Where a grating bar meets the screw's head, notch the bar over it.",
                     "3. Crush sleeve cut to the measured corrugation hollow; seal the exterior holes.",
                     ], a2 + 5, -30, spacing=7, fs=5.5, title_fs=6, color=C_DIM, title_color=C_OUT, font=FONT,
               wrap=70, width=b2 - a2 - 10)

    # ── PANEL 6 — wall-cleat back-plate face (−Yd) ─────────────────────────────────────────────────────
    axF = axs2[2]
    cw2, cut = RWK_CLEAT_CX - RWK_CLEAT_X[0], RWK_CLEAT_X[1] - RWK_CLEAT_CX   # from the room X runs right to left: the cut edge is on the left
    axF.text(0, Z_HI - 5, "WALL CLEAT PLATE — FACE (−Yd)", ha="center", va="top", fontsize=8, color=C_OUT,
             fontweight="bold", **FONT, zorder=15)
    axF.add_patch(Rectangle((-cut, RWK_CLEAT_Z0), RWK_CLEAT_W, RWK_CLEAT_Z1 - RWK_CLEAT_Z0,
                            fc=C_BRKT, ec=C_OUT, lw=2.0, zorder=5, alpha=0.85))
    axF.add_patch(Rectangle((-cut, shelf_z0), RWK_CLEAT_W, RWK_SHELF_T, fc="none", ec=C_OUT, lw=1.0, ls="--", zorder=6))
    axF.add_patch(Rectangle((-RWK_BEARER_W / 2, RWK_ARM_BOT), RWK_BEARER_W, RWK_ARM_TOP - RWK_ARM_BOT,
                            fc="none", ec=C_GHOST, lw=0.9, ls=(0, (4, 3)), zorder=6))
    axF.text(cw2 + 4, shelf_z0 + RWK_SHELF_T / 2, "SHELF (hidden)", ha="left", va="center", fontsize=5,
             color=C_DIM, **FONT)
    axF.text(cw2 + 4, (RWK_ARM_BOT + RWK_ARM_TOP) / 2 + 6, "BEAM (ghost)", ha="left", va="bottom", fontsize=5,
             color=C_GHOST, **FONT)
    holes(axF, [(0, RWK_CLEAT_BOLT_LO), (0, WALKWAY_BRACKET_UPPER_BOLT_Z)])
    leader(axF, HOLE_R_B + 1, WALKWAY_BRACKET_UPPER_BOLT_Z, cw2 + 8, WALKWAY_BRACKET_UPPER_BOLT_Z + 20,
           f"2× {fmt_dia(HOLE_D)} CLR\n(M12, WF3)", color=C_BOLT, fs=5.5, ha="left", va="bottom",
           arrow_style="-|>", font=FONT)
    fdx = -cw2 - 14
    draw_dim_v(axF, fdx, RWK_CLEAT_Z0, RWK_CLEAT_BOLT_LO, f"{fmt_mm(RWK_CLEAT_EDGE)}", fs=6, right=True, font=FONT)
    draw_dim_v(axF, fdx, RWK_CLEAT_BOLT_LO, WALKWAY_BRACKET_UPPER_BOLT_Z,
               f"{fmt_mm(WALKWAY_BRACKET_UPPER_BOLT_Z - RWK_CLEAT_BOLT_LO)}", fs=6, right=True, font=FONT)
    draw_dim_v(axF, fdx, WALKWAY_BRACKET_UPPER_BOLT_Z, RWK_CLEAT_Z1, f"{fmt_mm(RWK_CLEAT_EDGE)}", fs=6, right=True, font=FONT)
    draw_dim_v(axF, fdx - 10, RWK_CLEAT_Z0, RWK_CLEAT_Z1, f"{fmt_mm(RWK_CLEAT_Z1 - RWK_CLEAT_Z0)}", fs=6,
               right=False, font=FONT)
    for u0, u1 in ((-cut, 0), (0, cw2)):
        draw_dim_h(axF, u0, u1, RWK_CLEAT_Z0 - 8, f"{fmt_mm(round(u1 - u0, 1))}", fs=6, above=False, font=FONT)
    draw_dim_h(axF, -cut, cw2, RWK_CLEAT_Z0 - 20, f"{fmt_mm(RWK_CLEAT_W)} PLATE", fs=6, above=False, font=FONT)
    a3, b3 = axF.get_xlim()
    draw_notes(axF, ["CLEAT PLATE NOTES:",
                     f"1. Back-plate {fmt_num(RWK_CLEAT_W)}×{fmt_num(RWK_CLEAT_Z1 - RWK_CLEAT_Z0)}×{fmt_in(RWK_CLEAT_T)} steel, cut at the beam's face to clear the end beam; exterior plate {RWK_CLEAT_EXT_W}mm wide, centered on the holes. The far cleat is the mirror image.",
                     f"2. Shelf {fmt_num(RWK_CLEAT_W)}×{fmt_num(RWK_SHELF_D - RWK_CLEAT_T)}mm × {fmt_in(RWK_SHELF_T)} (projects {fmt_mm(RWK_SHELF_D)} from the wall), top Z{fmt_num(RWK_ARM_BOT)}.",
                     f"3. Plate bottom Z{fmt_num(RWK_CLEAT_Z0)}; holes at Z{fmt_num(RWK_CLEAT_BOLT_LO)} / Z{WALKWAY_BRACKET_UPPER_BOLT_Z}.",
                     ], a3 + 5, -36, spacing=7, fs=5.5, title_fs=6, color=C_DIM, title_color=C_OUT, font=FONT,
               wrap=55, width=b3 - a3 - 10)

    axT = fig.add_axes([0.02, 0.003, 0.96, 0.07]); axT.axis("off")
    axT.set_xlim(0, 1); axT.set_ylim(0, 1)
    title_block(axT, "SHEET 11 OF 11",
                drawing_title="PERIMETER WALKWAY",
                subtitle="BRACKET + FOOT PLATES — WALL-BRACKET PLATES, FOOT PLATE, GUSSET BLANKS, RIGHT-WALKWAY WALL CLEAT",
                scale_note="Axes in mm · ONE SCALE · PLATE FACES (−Yd) + FOOT PLATE PLAN",
                height=0.55)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "walkway-sheet11.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/walkway-sheet11.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    print("Generating perimeter walkway diagrams...")
    sheet1()  # plan view → sheet1.png
    sheet2()  # cross-section → sheet2.png
    sheet3()  # cantilever support → sheet3.png
    sheet4()  # butt joint → sheet4.png
    sheet5()  # left support (floor-leg plan) → sheet5.png
    sheet6()  # floor-leg bracket detail → sheet6.png
    sheet7()  # widened bracket → sheet7.png
    sheet8()  # width transition → sheet8.png
    sheet9()  # drum-exit punch-out support → sheet9.png
    sheet10()  # grate cut-plan (GRP nesting) → sheet10.png
    sheet11()  # bracket + foot plates (fabrication) → sheet11.png
    print("Done.")
