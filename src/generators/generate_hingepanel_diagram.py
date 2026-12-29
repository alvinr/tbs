#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_hingepanel_diagram.py  —  TBS-001 Hinged Light-Trap Panel

Sheet 1 — Front elevation (exterior view, 1:20):
  Panel dimensions, revolving drum position, hinges, latches, EPDM perimeter seal.
  Stepped profile: corner bays 62mm skin to skin (2×2 frame + floating skins; the fixed left box 40mm), 120mm center zone (drum housing).

Sheet 2 — Plan cross-section (1:20 equal aspect):
  Panel thickness (center zone), housed revolving door (fixed Ø800 housing +
  single-opening C-shell drum, no fins; light-tight by geometry), container
  wall interface, EPDM gasket engagement, latch detail.

Sheet 3 — Drum vertical section:
  Drum elevation showing walking height, bearings, person silhouette.

Sheet 4 — Rotating transport system:
  the split panel + drum swing 56° about the vertical pivot post (the film
  far-left upright); camera (shut) vs swung (transport) positions, removable
  left film rails, top+bottom wall stays.
"""

import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc, Polygon
import os
from tbs_constants import FASTENERS
from tbs_constants import BAY_CAP_RIVET_SHIFT, LT_PASSAGE_W, C_LT_DRUM, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_BRACKET_T, DIAGRAMS_DIR, DRUM_D as LT_HOUSING_D, DRUM_H_LT, LT_HOUSING_T, PANEL_CORNER_YD_L, PANEL_CORNER_YD_R, PANEL_CENTER_W, PANEL_CUT_YD, PIVOT_YD, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, BRACE_RHS, LT_CAGE_TOP, PIVOT_POST_OD, C_HGT, FAN_DIAM, LT_DRUM_OR, LT_OPENING_DEG, RAIL_X_L, FP_Y_MIN, FP_Y, PANEL_CENTER_T, BAY_FRONT_X, BAY_BACK_X, BAY_WALL_T, PANEL_SKIN_T, LT_RIVET_HOLE, LT_RIVET_PITCH, SWUNG_DOOR_CLEARANCE_MM, SWUNG_HEADER_CLEARANCE_MM, DRUM_CX as LT_DRUM_CX, DRUM_CAGE_X0, DRUM_CAGE_X1, DOOR_FRAME_DEPTH, DOOR_FRAME_FACE, C_WID
from tbs_title_block import title_block
import tbs_drawing
from tbs_drawing import fmt_tube, fmt_shape, draw_dim_h, draw_dim_v, draw_notes, draw_legend, fmt_mm, fmt_num, fmt_dia, fmt_in, fmt_stock, wood_screw_shank
from tbs_constants import TEENUT_M8_FLANGE_T, TEENUT_M8_FLANGE_D, TEENUT_M8_BARREL_L, TEENUT_M8_BARREL_D, HP_CORNER_X0, HP_CORNER_X1, HP_CORNER_ENV_T
from tbs_constants import FAN_B_BAND_H_CUT, PANEL_FAN_BAND_Z, FAN_B_BAND_YC, FAN_B_BAND_W_CUT, HP_CORNER_BAYS, hp_skin_gap, HP_RIB_W, HP_RIB_T, HP_UCH_LEG, HP_UCH_W, HP_UCH_H, HP_UCH_T, HP_SKIN_STANDOFF, HP_FIXED_BOX_T, HP_FIXED_PLY_T, HP_FIXED_BOX_YD1, HP_STILE_YD0
from tbs_constants import LT_DRUM_CLEAR_H, LT_OPERATOR_H, LT_OPERATOR_HEADROOM, LT_CAP_TOP_T, LT_CAP_BOT_T, PANEL_FLOOR_GAP, LT_DRUM_Z_BOT
from tbs_constants import SMS14_PILOT_D
from tbs_constants import LOUVRE_CUT_W, LOUVRE_CUT_H, LOUVRE_STUD_PX, LOUVRE_STUD_PZ, LOUVRE_W, LOUVRE_H, FAN_B_ADAPT_W, FAN_B_ADAPT_H, FAN_B_ADAPT_T, FAN_B_ADAPT_SCR_Y, FAN_B_ADAPT_SCR_Z, FAN_B_ADAPT_SCR_L, FAN_B_POCKET_D, FAN_B_POCKET_DEPTH, DUCT_HEIGHT
from tbs_constants import HP_LATCH_YD, HP_LATCH_ZS, HP_LATCH_TAB_T, HP_LATCH_STANDOFF, HP_LATCH_FACE_X, HP_LATCH_CAM_D, HP_LATCH_STRIKE_T, HP_LATCH_SLOT
from tbs_constants import (HP_LATCH_H, HP_LATCH_BAR_W, HP_LATCH_TAB_IN, HP_LATCH_STRIKE_IN, HP_LATCH_HEAD_L, HP_LATCH_HEAD_D,
    HP_LATCH_SHANK_D, HP_LATCH_CAM_REACH, HP_LATCH_CAM_T, HP_LATCH_ARM_L, HP_LATCH_ARM_D, HP_FIXED_BOX_T, HP_FIXED_PLY_T,
    HP_PULL_HANDLE_L, HP_PULL_HANDLE_BAR_D, HP_PULL_HANDLE_STANDOFF, HP_PULL_HANDLE_HOLE_IN, HP_PULL_HANDLE_HOLE_PITCH, HP_PULL_HANDLE_Z,
    LT_DRUM_HANDLE_Z, LT_HANDLE_STILE_W, LT_FRAME_RHS, LT_AXLE_BEAM_W, LT_BRG_OD,
    LT_TOPRING_OD, LT_BAY_EDGE_L_LEG, LT_BAY_EDGE_L_T, LT_BAY_EDGE_RIVET_IN, LT_SIDE_SEAL_T, LT_DRUM_BORE, LT_DRUM_T, PANEL_CORNER_T, PANEL_FAN_PLY_T,
    PIVOT_POST_T, PIVOT_X, PANEL_Z_TOP, LT_CAGE_BOT, LT_BBEAM_Z1, LT_TBEAM_Z0, SWING_LOCK_DEG,
    PIVOT_PLATE_BOLT_D, PIVOT_PLATE_HOLE_D, PIVOT_COLLAR_Z0, PIVOT_COLLAR_OD, PIVOT_COLLAR_H, PIVOT_THRUST_OD, PIVOT_THRUST_H,
    APRON_BASE_TOP, APRON_STRIP_T, APRON_CHAM, APRON_LIP_DROP, APRON_B2_GAP, APRON_B2_H, APRON_LATCH_W,
    APRON_LATCH_PRJ, APRON_LATCH_BODY_H, APRON_LATCH_KEEPER_H, APRON_LATCH_KEEPER_T, APRON_LATCH_GAP, APRON_LATCH_IN_STILE,
    APRON_LATCH_IN_BAY, PIVOT_HUB_Z, FLOOR_PLATE_T)
from tbs_constants import (HP_SLOT_STRIP_Z, HP_SLOT_STRIP_RIVET_ZS, LT_RIVET_D, HP_JAMB_YD_L, HP_JAMB_YD_R, HP_TOP_RAIL_Z0, HP_HEADER_Z0, HP_PULL_HANDLE_YD, HP_PULL_HANDLE_FOOT_W,
    HP_EPDM_W, HP_EPDM_T, HP_EPDM_GAP, HP_STILE_W, PANEL_FLOOR_GAP_SIDE, PANEL_BOTTOM_STEP, LT_FRAME_T,
    HP_CORNER_Z_TOP, HP_JAMB_Z0, HP_STILE_CAP_T, HP_TUBE_CAP_T, HP_CAST_Z0, HP_CAST_YD, HP_CAST_FOAM, HP_CAST_FOAM_X0, HEADER_PLATE_NOTCH, HEADER_PLATE_BOLT_IN, APRON_BRUSH_YD, HP_FRAME_PIVOT_L,
    HP_FOLD_FOAM_X, HP_FOLD_FOAM_T, HP_FOLD_FOAM_L, APRON_PACK_T, APRON_PACK_W, HP_NOTCH_CLR_Z, side_wall_fold,
    HP_FRAME_VERT_L, HP_FRAME_TOP_L, HP_FRAME_JAMB_L, HP_FRAME_NEAR_L, HP_FRAME_FAR_L, HP_FRAME_RHS_TOTAL, DOOR_FRAME_X0,
    HP_TOP_RAIL_D, HP_BOX_BOLT_D, HP_BOX_BOLT_L, HP_BOX_SLEEVE_L, HP_BOX_BOLT_YD, HP_BOX_BOLT_ZS,
    HP_FRAME_WELD, HP_JAMB_STITCH_L, HP_JAMB_STITCH_P,
    HP_STILE_YD0, HP_FIXED_BOX_YD1, HP_CUT_GAP, HP_CUT_DIP, HP_FAR_BOX_YD0, HP_FAR_BOX_D)
from tbs_constants import (DOOR_FRAME_T, DOOR_FRAME_YD0, DOOR_FRAME_YD1, DOOR_FRAME_W, DOOR_FRAME_STILE_L, DOOR_OPENING_H, DOOR_OPENING_W, DOOR_REVEAL,
    DOOR_HEADER_X_MAX, DOOR_POST_X_MAX, HEADER_PLATE_T, HEADER_PLATE_H, HEADER_PLATE_Z0,
    HEADER_PLATE_Z1, HEADER_PLATE_X0, HEADER_PLATE_BOLT_Z, HEADER_PLATE_BOLT_P, HEADER_PLATE_BOLT_N, HEADER_PLATE_BOLT_YDS, LT_FRAME_ANCHOR_L)
from tbs_constants import (PIVOT_WELD_NUT_AF, PIVOT_WELD_NUT_H, PIVOT_SUBPLATE_HOLE_D, PIVOT_CBORE_D, PIVOT_CBORE_DEPTH, PIVOT_FLOOR_BOLT_L,
    PIVOT_FLOOR_BOLT_PAST, M12_SPLIT_T, M12_SPLIT_OD, M12_HEAD_AF, M12_HEAD_H, CONTAINER_FLOOR_PLY_T)
from tbs_constants import (PIVOT_ROOF_CAP_Z0, PIVOT_ROOF_CAP_Z1, PIVOT_ROOF_CAP_T, PIVOT_ROOF_CAP_YD, PIVOT_ROOF_W, PIVOT_ROOF_EAR_T,
    PIVOT_ROOF_EAR_WELD, PIVOT_ROOF_EAR_YD0, PIVOT_ROOF_EAR_YD1, PIVOT_ROOF_EAR_Z1, PIVOT_ROOF_BOLT_Z, PIVOT_ROOF_BOLT_DXS,
    PIVOT_ROOF_BOLT_HOLE_D, PIVOT_ROOF_BOLT_L, PIVOT_ROOF_SHIM_N, PIVOT_ROOF_PLUG_D, PIVOT_ROOF_PLUG_T,
    PIVOT_ROOF_CAP_BOLTS, CONTAINER_TOP_RAIL, CONTAINER_TOP_RAIL_T, CONTAINER_ROOF_CORR_DEPTH, CONTAINER_ROOF_SHEET_T,
    CONTAINER_CORRUGATION_DEPTH, CONTAINER_CORR_CREST, CONTAINER_CORR_WEB, CONTAINER_CORR_PITCH, CONTAINER_FLAT_X, CONTAINER_WALL_SHEET_T, TOP_RAIL_YD0, TOP_RAIL_Z0, LT_FRAME_ANCHOR_D, LT_FRAME_ANCHOR_HEAD_K,
    LT_FRAME_ANCHOR_HEAD_S, DOOR_TIE_YD, DOOR_TIE_Z, DOOR_TAB_ZS, DOOR_TAB_T, DOOR_TAB_H, LT_FRAME_WASHER_OD, LT_FRAME_WASHER_T, LT_FRAME_RIVNUT_FL_D, LT_FRAME_RIVNUT_FL_T, LT_FRAME_RIVNUT_BODY_D,
    LT_FRAME_RIVNUT_SET_L)
from tbs_constants import (DIAGRAM_DPI, FONT, BG,
    C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL, C_GASKT, C_WOOD, C_PLASTIC)

HP_SHEETS = 20                     # sheets in the hinged-panel set

# ── Palette (white engineering) ───────────────────────────────────────────────
C_HOLLOW  = "#EEEEE8"  # framed hollow core between the HDPE skins
C_LIGHT = "#FFE0A0"   # light-path indication (amber)

# ── Panel dimensions (mm) ─────────────────────────────────────────────────────
PW = C_WID   # panel width  (= container interior short-axis width)
PH = C_HGT   # panel height (= container interior height)
PT = 120    # panel overall thickness (2×2×0.120in steel frame + 1/8″ HDPE skin each face)

# Light-trap housing (housed revolving door — see tbs_constants)
DRUM_D  = LT_HOUSING_D  # = 800mm fixed housing outer diameter
DRUM_R  = DRUM_D / 2   # = 400mm housing radius
DRUM_H  = DRUM_H_LT     # housing/drum height (floor → top bearing, mm) — single-sourced
DRUM_CX = PW / 2        # light-lock center X in panel (centered horizontally)
DRUM_CY = DRUM_H / 2   # light-lock center Y
SECTION_AA_Z = 1000    # Section A-A plan-cut height (Sheet 1 cut line → Sheet 2 plan)

# ── Drawing helpers (wrappers around tbs_drawing shared functions) ────────────
FONT_B = {**FONT, "fontweight": "bold"}


def _leader(ax, x_tip, y_tip, x_txt, y_txt, label, *, color=C_DIM, ha="center", arrow_style="-|>", lbl_bg=False, font=FONT, **kw):
    """tbs_drawing.leader with this set's defaults: dim-gray, centered label, solid arrowhead, house font."""
    tbs_drawing.leader(ax, x_tip, y_tip, x_txt, y_txt, label, color=color, ha=ha, arrow_style=arrow_style,
                       font=font, lbl_bg=lbl_bg, **kw)



# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1  —  Front Elevation (Exterior View)
# X = panel width (0 → 2362mm),  Y = panel height (0 → 2388mm)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet1():
    fig, ax = plt.subplots(figsize=(18, 14))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    PAD_L = 950; PAD_R = 650; PAD_B = 500; PAD_T = 450
    # EXTERIOR view (looking at the door from outside, +X): the near wall (Yd=0) is on the
    # RIGHT and the far wall (Yd=2362) on the LEFT — so the x-axis is REVERSED. This puts
    # Fan B (near corner) on the right and the far-left pivot post on the left.
    ax.set_xlim(PW + PAD_R, -PAD_L)
    ax.set_ylim(-PAD_B, PH + PAD_T)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(PW / 2, PH + 330, "EXTERIOR VIEW — near wall (Yd 0) at RIGHT, far wall at LEFT",
            ha="center", va="bottom", fontsize=7, color=C_DIM, **FONT, style="italic", zorder=20)

    # ── Panel body ────────────────────────────────────────────────────────────
    # The panel bottom is STEPPED: the two corner zones (Yd0..PANEL_CORNER_YD_L and
    # PANEL_CORNER_YD_R..PW) step UP by PANEL_BOTTOM_STEP to clear the bare walkway
    # cantilever bracket legs (walkway removed for transport — Sheet 15); the center
    # (drum bay) keeps the low bottom over the tray.
    STEP = PANEL_BOTTOM_STEP
    ZB, ZS, ZT = PANEL_FLOOR_GAP, PANEL_FLOOR_GAP_SIDE, PANEL_Z_TOP   # center bottom · corner bottom · panel top
    _sjL, _sjR = PANEL_CORNER_YD_L, PANEL_CORNER_YD_R
    # container floor + ceiling — context for the panel's floor gap + top gap
    for zc, lbl in ((0, "FLOOR Z0"), (PH, f"CEILING Z{fmt_num(PH)}")):
        ax.plot([0, PW], [zc, zc], color=C_DIM, lw=1.0, ls=(0, (6, 3)), zorder=1)
        ax.text(-20, zc - 20, lbl, ha="right", va="center", fontsize=6, color=C_DIM, **FONT, zorder=15)

    def sbot(x0, x1, ztop, base):
        """Stepped-bottom band polygon: center bottom at `base`, corner bottoms at base+STEP."""
        return [(x0, base + STEP), (_sjL, base + STEP), (_sjL, base), (_sjR, base),
                (_sjR, base + STEP), (x1, base + STEP), (x1, ztop), (x0, ztop)]

    # Outer steel frame (50mm wide) — stepped bottom
    ax.add_patch(Polygon(sbot(0, PW, ZT, ZB)[:-2] + [(PW, HP_CORNER_Z_TOP), (PIVOT_YD - HP_STILE_W, HP_CORNER_Z_TOP), (PIVOT_YD - HP_STILE_W, ZT),
                                                     (HP_FIXED_BOX_YD1, ZT), (HP_FIXED_BOX_YD1, HP_CORNER_Z_TOP), (0, HP_CORNER_Z_TOP)],   # lower under the corner castings
                         closed=True, fc=C_STEEL, ec=C_OUT, lw=2.5, zorder=2))
    # Skin area (inset of frame): 1/8″ HDPE plastic sheet (C_PLASTIC), stepped bottom
    FR = BRACE_RHS  # visible frame width at face (2×2 SHS)
    ax.add_patch(Polygon(sbot(FR, PW - FR, ZT - FR, ZB + FR), closed=True,
                         fc=C_PLASTIC, ec=C_OUT, lw=0.8, zorder=3))
    ax.text(PW / 4 - 230, PH * 0.62 - 130,
            "1/8″ HDPE\nPLASTIC SKIN\n(U-channel set\nflat-black interior)",
            color=C_DIM, fontsize=6.5, ha="center", va="center", **FONT, zorder=15, alpha=0.8, bbox=tbs_drawing.LBL_BG)
    # Fan B corner keeps an 18mm PLYWOOD mount band (bottom up to PANEL_FAN_BAND_Z)
    from tbs_constants import PANEL_FAN_BAND_Z as _PFBZ
    ax.add_patch(Rectangle((FR, ZS + FR), PANEL_CORNER_YD_L - FR, _PFBZ - ZS - FR,
                            fc=C_WOOD, ec=C_OUT, lw=0.8, zorder=3.2))    # bottom raised with the corner step
    ax.text(PANEL_CORNER_YD_L / 2 + 50, (_PFBZ + FR) / 2 + 480,
            "18mm PLY\nFAN-MOUNT BAND", color="#6a4010", fontsize=6,
            ha="center", va="center", fontweight="bold", **FONT, zorder=15, alpha=0.85)

    # ── EPDM perimeter seal (dashed inner contour) ────────────────────────────
    S = 30  # seal inset
    epdm = plt.Polygon(sbot(S, PW - S, ZT - S, ZB + S),
                       closed=True, fill=False, ec=C_GASKT, lw=2.0, ls=(0, (4, 3)),
                       zorder=5)
    ax.add_patch(epdm)

    # ── Stepped profile zone transitions ────────────────────────────────────
    # Corner zones: 40mm thick.  Center zone: 120mm thick (drum housing).
    STEP_YD_L = PANEL_CORNER_YD_L   # 653
    STEP_YD_R = PANEL_CORNER_YD_R  # 1709
    for sx in [STEP_YD_L, STEP_YD_R]:
        ax.plot([sx, sx], [ZB, ZT], color="#C04010", lw=1.2,
                ls=(0, (6, 3)), zorder=4, alpha=0.8)
    # Zone labels (positioned between step lines and panel edges)
    ax.text((HP_FIXED_BOX_YD1 + STEP_YD_L) / 2, ZT - 120,
            f"CORNER ZONE — swinging\n{fmt_mm(HP_CORNER_ENV_T)} + fixed\nbox {fmt_mm(PANEL_CORNER_T)}", color="#C04010", fontsize=6,
            ha="center", va="top", fontweight="bold", **FONT, zorder=15, alpha=0.7)
    ax.text(STEP_YD_L + 330, ZT - 470,
            f"{fmt_mm(PANEL_CENTER_T)} CENTER ZONE\n(DRUM HOUSING)", color="#C04010", fontsize=6,
            ha="center", va="top", fontweight="bold", **FONT, zorder=15, alpha=0.7)
    ax.text((STEP_YD_R + PW) / 2, ZT - 120,
            f"CORNER ZONE — swinging\n{fmt_mm(HP_CORNER_ENV_T)}", color="#C04010", fontsize=6,
            ha="center", va="top", fontweight="bold", **FONT, zorder=15, alpha=0.7)
    # Step dimension
    draw_dim_h(ax, STEP_YD_L, STEP_YD_R, -210,
          f"{fmt_mm(STEP_YD_R - STEP_YD_L)} CENTER ZONE ({fmt_dia(DRUM_D)} DRUM HOUSING + ITS CAGE)", fs=7, font=FONT)
    # ── Swing split: fixed-left / swinging / fixed-far + the vertical CUT lines ──
    # The fixed strips are bolted to the door FRAME (hatched); the swinging panel butts them
    # at the cut lines. Cut lines drawn bold and on top so they read at both panel edges.
    from tbs_constants import PANEL_CUT_YD as _CUT, FAR_STRIP_YD0 as _FAR
    for (y0, y1) in [(0, _CUT), (_FAR, PW)]:                  # both fixed strips sit in the stepped corner zones
        ax.add_patch(Rectangle((y0, ZS + FR), y1 - y0, ZT - 2 * FR - ZS, fc="#C8A060",
                               ec="none", alpha=0.45, hatch="\\\\\\", zorder=4))
    for cx in [_CUT, _FAR]:
        ax.plot([cx, cx], [ZS, ZT], color="#A000A0", lw=2.6, ls=(0, (5, 2)), zorder=11)
        ax.text(cx, PH + 35, f"CUT @ Yd{fmt_num(cx)}\n(fixed ↔ swing)", color="#A000A0", fontsize=6,
                ha="center", va="bottom", fontweight="bold", **FONT, zorder=15)
    _leader(ax, _FAR + (PW - _FAR) / 2, PH / 2 - 250, PW + 410, PH / 2 - 250,
           f"FIXED FAR BOX (Yd{fmt_num(HP_FAR_BOX_YD0)}–{fmt_num(PW)})\nbolted to the door frame —\ndoes NOT swing", color="#6a4010", fs=6)
    _leader(ax, _CUT / 2, FR + 250, -430, FR + 250,
           f"FIXED LEFT PANEL (Yd0–{fmt_num(_CUT)})\nbolted to the door frame —\ndoes NOT swing", color="#6a4010", fs=6)
    ax.text(PW / 2, PANEL_FLOOR_GAP + 60, f"SWINGING PANEL  (Yd{fmt_num(_CUT)} → {fmt_num(_FAR)}, pivots {SWING_LOCK_DEG}°)", color="#1763C8",
            fontsize=7, ha="center", va="bottom", fontweight="bold", **FONT, zorder=15, alpha=0.8)
    # ── bottom-step callout (corner zones raised to clear the walkway cantilever legs) ──
    for _sx in (PANEL_CORNER_YD_L, PANEL_CORNER_YD_R):
        ax.plot([_sx, _sx], [ZB, ZS], color="#B00", lw=2.0, zorder=12)
    draw_dim_v(ax, PANEL_CORNER_YD_L - 45, ZB, ZS, f"{fmt_mm(STEP)}", fs=6, font=FONT, right=False)
    ax.text(PW / 2, -145,
            f"BOTTOM STEPPED UP {fmt_mm(STEP)} AT BOTH CORNER ZONES — clears the bare walkway cantilever legs (walkway removed for transport, Sheet 15)",
            ha="center", va="center", fontsize=6.4, color="#B00", fontweight="bold", **FONT, zorder=15)

    # ── Fan B intake — weatherproof louvre on the panel exterior (near corner) ──
    from tbs_constants import FAN_B_YD as _FBY, FAN_B_H as _FBH
    fb_w, fb_h = LOUVRE_W, LOUVRE_H
    ax.add_patch(Rectangle((_FBY - FAN_B_ADAPT_W / 2, _FBH - FAN_B_ADAPT_H / 2), FAN_B_ADAPT_W, FAN_B_ADAPT_H,
                           fc=C_ALUM, ec=C_OUT, lw=1.0, zorder=5.5))
    ax.add_patch(Rectangle((_FBY - fb_w / 2, _FBH - fb_h / 2), fb_w, fb_h,
                           fc="#8090A0", ec=C_OUT, lw=1.3, zorder=6))
    for i in range(1, 7):
        yy = _FBH - LOUVRE_CUT_H / 2 + i * LOUVRE_CUT_H / 7
        ax.plot([_FBY - LOUVRE_CUT_W / 2, _FBY + LOUVRE_CUT_W / 2], [yy, yy], color=C_OUT, lw=0.6, zorder=7)
    _leader(ax, _FBY - FAN_B_ADAPT_W / 2, _FBH, -400, _FBH + 170,
           "FAN B (intake) louvre,\nMcMaster 5708N17 on its\nadapter plate (Sheet 11;\npanel exterior, swings\nwith the panel)", color="#506070", fs=6)

    # ── Revolving drum ────────────────────────────────────────────────────────
    DX = DRUM_CX - DRUM_R   # drum left edge in panel
    DY_BOT = LT_DRUM_Z_BOT    # bottom-cap underside (drum sill)
    DY_TOP = DRUM_H           # top-cap top face

    # Top + bottom cage axle beams, each carrying an SKF 6215 bearing
    for z0, z1, label in [(LT_CAGE_BOT, LT_BBEAM_Z1, "LOWER BEARING"), (LT_TBEAM_Z0, LT_CAGE_TOP, "UPPER BEARING")]:
        ax.add_patch(Rectangle((DRUM_CAGE_YD_L, z0), DRUM_CAGE_YD_R - DRUM_CAGE_YD_L, z1 - z0,
                                fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=6))
        ax.text(DRUM_CX, (z0 + z1) / 2, f"SKF 6215  {label}",
                color=C_OUT, fontsize=5.5, ha="center", va="center", **FONT, zorder=15)

    # Drum body (shown as tall rectangle in elevation)
    drum_body_y0 = DY_BOT
    drum_body_h  = DY_TOP - DY_BOT
    ax.add_patch(Rectangle((DX, drum_body_y0), DRUM_D, drum_body_h,
                            fc=C_LT_DRUM, ec=C_OUT, lw=2.0, zorder=5))

    # Arc lines indicating cylindrical form (top and bottom ellipses in elevation)
    for arc_y, angle1, angle2 in [(drum_body_y0, 0, 180), (drum_body_y0 + drum_body_h, 180, 360)]:
        arc = Arc((DRUM_CX, arc_y), DRUM_D, 60,
                  angle=0, theta1=angle1, theta2=angle2,
                  color=C_OUT, lw=1.2, zorder=7)
        ax.add_patch(arc)

    # Drum center line (vertical)
    ax.plot([DRUM_CX, DRUM_CX], [LT_CAGE_BOT - 40, LT_CAGE_TOP + 40],
            color=C_CL, lw=0.9, ls="--", zorder=6)
    ax.text(DRUM_CX, LT_CAGE_TOP + 8, "CL", color=C_CL, fontsize=7,
            ha="center", va="bottom", **FONT, zorder=15)

    # Rotation arrows (inside drum body)
    for ry_offset in [-350, 0, 350]:
        ry = drum_body_y0 + drum_body_h / 2 + ry_offset
        ax.annotate("", xy=(DRUM_CX + DRUM_R * 0.6, ry + 120),
                    xytext=(DRUM_CX + DRUM_R * 0.6, ry - 120),
                    arrowprops=dict(arrowstyle="->", color=C_DIM, lw=0.9,
                                    connectionstyle="arc3,rad=0.5", mutation_scale=8))

    ax.text(DRUM_CX + DRUM_R * 0.6 - 170,
            drum_body_y0 + drum_body_h * 0.45,
            "DRUM\nROTATES", color=C_DIM, fontsize=6,
            ha="left", va="center", **FONT, zorder=15)

    # Handle bar — interior face only, shown as hidden (dashed) line inside drum body.
    # The handle is on the inner curved surface of the drum; from the exterior elevation
    # it is fully hidden behind the exterior drum wall — shown dashed per convention.
    HY = LT_DRUM_HANDLE_Z
    HW, HH = HP_PULL_HANDLE_BAR_D, HP_PULL_HANDLE_L  # McMaster 1871A65, vertical on the cap-to-cap stile
    # Place handle inside the drum body rectangle, 20mm clear of the interior drum wall.
    hx_handle = DX + DRUM_D - HW - 20
    ax.add_patch(Rectangle((hx_handle, HY - HH / 2), HW, HH,
                            fc="none", ec=C_OUT, lw=1.2, ls=(0, (4, 3)), zorder=7))
    _leader(ax, hx_handle + HW / 2, HY, DX + DRUM_D - 380, HY + 280,
           "DRUM PULL HANDLE (McMaster 1871A65)\n(interior face — hidden; bolted to\nthe cap-to-cap stile, Light-Trap Sheet 11)", lbl_bg=True)

    # ── Transport: the panel + drum SWING about the vertical PIVOT POST ──────
    # The pivot is the film far-left upright at the FAR (Yd) edge (see Sheet 4
    # for the rotation plan).
    SWING_NOTE_X = 85     # left-margin base for the swing-direction arrow + note
    PIVOT_R = PIVOT_POST_OD / 2   # far-edge pivot post — interior side of the panel, so hidden (dashed) here
    ax.add_patch(Rectangle((PIVOT_YD - PIVOT_R, 0), PIVOT_POST_OD, PH,
                            fc="none", ec="#5A5AA0", lw=1.4, ls=(0, (5, 3)), zorder=12))
    _leader(ax, PIVOT_YD + PIVOT_R, PH * 0.75, PW + 375, PH * 0.8,
           f"PIVOT POST\n{fmt_in(PIVOT_POST_OD)} OD ({fmt_dia(PIVOT_POST_OD)}) tube\n(vertical swing axis)",
           color="#5A5AA0", fs=6, font=FONT_B)
    # swing direction arc on the near (left) side
    arr_y = PH / 2 + 100
    ax.annotate("", xy=(-SWING_NOTE_X - 40, arr_y + 80), xytext=(-SWING_NOTE_X - 40, arr_y),
                arrowprops=dict(arrowstyle="-|>", color="#1763C8", lw=1.6,
                                connectionstyle="arc3,rad=0.4", mutation_scale=11), zorder=15)
    ax.text(-SWING_NOTE_X - 425, PH / 2,
            f"Panel + drum SWING {SWING_LOCK_DEG}°\nabout the far-edge pivot for\ntransport (no rails / no slide)\n— see Sheet 4",
            color=C_DIM, fontsize=6, ha="right", va="center", **FONT, zorder=15)

    # ── Cam latches (×2, OPENING EDGE) — INTERIOR FACE ──────────────────────
    # Only the free (latching) edge needs latching — the pivot edge is hinged and a
    # frame stop takes the outward direction. So TWO lift-and-turn cam latches (top +
    # bottom) on the OPENING edge (Yd≈180 cut, near side) hold the panel shut.
    # From this exterior view they are hidden features — shown dashed per
    # engineering convention for features on the far/hidden face. Interior mounting
    # enables emergency egress: if the drum jams, operators release them and push the
    # panel open INWARD (into the container about the pivot), clearing the door plane.
    LATCH_XS = [HP_LATCH_YD]               # opening edge only (pivot is on the far edge)
    LATCH_YS = list(HP_LATCH_ZS)
    for lx in LATCH_XS:
        for ly in LATCH_YS:
            ax.add_patch(Rectangle((lx - HP_LATCH_H / 2, ly - HP_LATCH_H / 2), HP_LATCH_H, HP_LATCH_H,
                                    fc="none", ec=C_DIM, lw=0.9,
                                    ls=(0, (4, 2)), zorder=6))
            ax.plot([lx - 22, lx + 22], [ly - 22, ly + 22],
                    color=C_DIM, lw=0.9, ls=(0, (4, 2)), zorder=7)
            ax.plot([lx - 22, lx + 22], [ly + 22, ly - 22],
                    color=C_DIM, lw=0.9, ls=(0, (4, 2)), zorder=7)
    _leader(ax, LATCH_XS[0], LATCH_YS[0],
           -490, LATCH_YS[0] + 160,
           "CAM LATCH (McMaster 1619A74, ×2)\nOPENING EDGE, INTERIOR FACE — shown dashed\nEMERGENCY EGRESS: operate from inside if drum jams")

    # ── Interior pull handle — bolted to the frame, interior face (§4.3) ──────
    # Interior feature on this exterior view → dashed (like the latches above).
    # Mounted on the LEFT drum-aperture jamb (frame), just left of the Ø800 housing.
    HXD, HZD, HGL, HFW = HP_PULL_HANDLE_YD, HP_PULL_HANDLE_Z, HP_PULL_HANDLE_L, HP_PULL_HANDLE_FOOT_W   # Yd (near jamb) / grip center Z / 1871A65 grip / foot width
    ax.add_patch(Rectangle((HXD - HFW / 2, HZD - HGL / 2), HFW, HGL, fc="none",
                           ec="#204080", lw=1.3, ls=(0, (4, 2)), zorder=8))
    for bz in (HZD + sg * (HGL / 2 - HP_PULL_HANDLE_HOLE_IN - k * HP_PULL_HANDLE_HOLE_PITCH) for sg in (-1, 1) for k in (0, 1)):
        ax.add_patch(Circle((HXD, bz), 6, fc="#204080", ec="#204080", lw=0.8, zorder=9))     # the 4 screws (2 per end tab)
    _leader(ax, HXD - HFW / 2, HZD + HGL / 2,
           -490, HZD + 560,
           "INTERIOR PULL HANDLE (§4.3)\nbolted to the drum-aperture jamb (frame) —\npull the panel open from inside",
           color="#204080", font=FONT_B)
    # the steel jamb beam the handle bolts to — shown so the mount beam is visible (cf. Sheet 5)
    JX0 = HP_JAMB_YD_L                     # near center-zone jamb (2×2 frame member, welded to the cage post — Sheet 8)
    ax.add_patch(Rectangle((JX0, ZB), BRACE_RHS, HP_TOP_RAIL_Z0 - ZB, fc="none", ec=C_OUT, lw=1.1, ls=(0, (6, 2)), zorder=7))   # interior member → hidden
    _leader(ax, JX0 - 20, HZD - HGL / 2, 980, 640,
           "2×2 STEEL JAMB —\nhandle bolts to steel,\nnot the skin (Sheet 5/8)", color=C_OUT, fs=6)

    # ── Inward-opening annotation ─────────────────────────────────────────────
    # The panel opens INWARD only (into the container about the Ø89 pivot); a stop on
    # the fixed frame takes the outward direction — the cam latches hold it shut (Sheet 12).
    _leader(ax, PW, PH * 0.36,
           PW + 410, PH * 0.25,
           "OPENS INWARD ONLY\n(swings into the container;\na frame stop takes the\noutward direction — Sheet 12)",
           color="#204080", font=FONT_B)

    # ── Emergency egress safety note ──────────────────────────────────────────
    ax.text(PW / 2, -280,
            "SAFETY: Interior-mounted cam latches (×2, opening edge) allow emergency panel release from inside — "
            "operate if revolving drum jams. Panel opens INWARD about the pivot, clearing the door plane.",
            color="#C04010", fontsize=6.5, ha="center", va="center",
            fontweight="bold", **FONT, zorder=15)

    # ── EPDM seal leader ─────────────────────────────────────────────────────
    _leader(ax, PW - S, PH / 2 + 200,
           PW + 410, PH / 2 + 320,
           f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM GASKET,\ncompressed to {fmt_mm(HP_EPDM_GAP)} — ALL FOUR EDGES\n(top on the landing under the frame\ntop; bottom on the pull-out apron;\nSheets 3/12/16)")

    # ── Dimension lines ───────────────────────────────────────────────────────
    # Panel width
    draw_dim_h(ax, 0, PW, PH + 200, f"{fmt_mm(PW)}  (CONTAINER INTERIOR WIDTH)", fs=7, font=FONT)
    # Panel height chain: floor gap (center) · panel (center) · top gap; corner zone height outboard
    for z0, z1, t in ((0, ZB, f"{fmt_mm(ZB)}\ngap"), (ZB, ZT, f"{fmt_mm(ZT - ZB)} center"), (ZT, PH, f"{fmt_mm(PH - ZT)}\ngap")):
        draw_dim_v(ax, PW + 75, z0, z1, t, fs=7, right=True, font=FONT)
    draw_dim_v(ax, PW + 150, ZS, ZT, f"{fmt_mm(ZT - ZS)} corner", fs=7, right=True, font=FONT)
    # Drum diameter
    draw_dim_h(ax, DX, DX + DRUM_D, DY_TOP - DRUM_R / 2, f"{fmt_dia(DRUM_D)}mm DRUM", fs=7, font=FONT)
    draw_dim_v(ax, DX - 200, DY_BOT + LT_CAP_BOT_T, DY_TOP - LT_CAP_TOP_T, f"{fmt_mm(LT_DRUM_CLEAR_H)} CLEAR HEIGHT", fs=7, right=True, font=FONT)
    # Drum center from left
    DIM_CX_Y = -80
    draw_dim_h(ax, 0, DRUM_CX, DIM_CX_Y, f"{fmt_mm(DRUM_CX)}  (PANEL CL — CENTERED)", fs=7, font=FONT)

    # ── Section A-A cut indicator (at H=1000mm — corresponds to Sheet 2 plan cut)
    AA_H = SECTION_AA_Z
    ax.plot([-PAD_L, PW + PAD_R], [AA_H, AA_H],
            color=C_CL, lw=0.8, ls=(0, (10, 4, 2, 4)), zorder=4, alpha=0.7)
    ax.text(-PAD_L + 20, AA_H + 40, "A", color=C_CL, fontsize=9,
            fontweight="bold", ha="left", va="bottom", **FONT, zorder=15)
    ax.text(-PAD_L + 20, AA_H - 40, "A", color=C_CL, fontsize=9,
            fontweight="bold", ha="left", va="top", **FONT, zorder=15)
    ax.text(PW + PAD_R - 20, AA_H + 40, "A", color=C_CL, fontsize=9,
            fontweight="bold", ha="right", va="bottom", **FONT, zorder=15)
    ax.text(PW + PAD_R - 20, AA_H - 40, "A", color=C_CL, fontsize=9,
            fontweight="bold", ha="right", va="top", **FONT, zorder=15)
    ax.text(PW / 2, AA_H - 30,
            "SECTION A-A  (Plan cross-section — Sheet 2)",
            color=C_CL, fontsize=6.5, ha="center", va="bottom", **FONT, alpha=0.8, zorder=15)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, f"SHEET 1 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FRONT ELEVATION — EXTERIOR VIEW",
                scale_note="SCALE 1:20",
                doc_id="TBS-001 \u00b7 Hinged Light-Trap Panel")

    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet1.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2  —  Plan Cross-Section at drum mid-height (looking down)
# Equal aspect — all coordinates in real mm.
# X = panel width direction (Yd), REVERSED on the page: Yd0 (near wall) at the RIGHT, as in the Sheet 1
#     exterior elevation above it, so the plan is seen from ABOVE (exterior at the bottom, interior up).
# Y = depth direction (0 = container exterior face, positive into container).
#
# NOTE: This section cuts through the CENTER ZONE (120mm thick) of the
# stepped panel.  Corner zones (Yd=0-653 and Yd=1709-2362) are only 40mm
# thick — see Sheet 1 for the step transition locations.
#
# The drum (Ø800mm) is much larger than the panel depth (120mm + 40mm wall).
# In plan, the drum circle overhangs both panel faces — this is physically
# correct: the drum is secured by top/bottom bearings, not by the panel depth.
# The plan section shows this clearly.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet2():
    # ── Key dimensions (mm) ──────────────────────────────────────────────────
    from tbs_constants import WALL_T     # container end-wall steel thickness
    PLY_T  = PANEL_SKIN_T   # 1/8in HDPE skin (each face)
    PT     = PANEL_CENTER_T # center-zone envelope (framed core + 2 × skin)
    FRAME_T = PT - 2 * PLY_T   # framed core (reference — the envelope less the two skins)

    # Y positions (depth), matching the 3D: the 2×1×0.120in RHS DOOR FRAME stands in the container's doorway, between
    # the rear corner posts; the panel seals against its room face.
    Y0_W  = 0                          # drawn outer end of the corner posts (their full depth is not published)
    Y1_W  = WALL_T                     # door-frame exterior face
    Y0_DF = Y1_W
    Y1_DF = Y0_DF + DOOR_FRAME_DEPTH   # = 60  door-frame inner (seal-landing) face
    PANEL_EXT = Y1_DF + HP_EPDM_GAP    # panel exterior — the perimeter EPDM compresses between the frame face and it
    #                                    (origin for the shared drum/cage X: 3D X = depth − PANEL_EXT)
    Y0_PL = PANEL_EXT    # outer ply starts at the panel exterior
    Y1_PL = Y0_PL + PLY_T
    Y0_FR = Y1_PL        # frame layer
    Y1_FR = Y0_FR + FRAME_T
    Y0_PL2 = Y1_FR       # inner ply
    Y1_PL2 = Y0_PL2 + PLY_T  # panel inner face

    Y_EXT = Y0_W         # exterior face = 0
    Y_INT = Y1_PL2       # interior face

    # Drum geometry — axis is vertical; plan section shows horizontal circle.
    # DEPTH single-sources from the SHARED 3D constants (DRUM_CX, DRUM_CAGE_X0/X1), which are
    # referenced to the PANEL exterior face; this plan's depth origin is the wall exterior, PANEL_EXT
    # in front — so a shared X maps to plan depth via `+ PANEL_EXT`. Zero drift with the 3D lighttrap
    # model (2026-09-02: "both represent the same factual world").
    D_CX = PW / 2                    # drum center X: centered in panel width = 1181mm
    D_CY = LT_DRUM_CX + PANEL_EXT    # shared drum-axis depth (LT_DRUM_CX = tbs DRUM_CX)
    DR   = DRUM_R                    # = 400mm

    # Drum Y (depth) extents
    D_YB = D_CY - DR     # exterior overhang
    D_YT = D_CY + DR     # interior overhang
    # Cage depth envelope — the SHARED cage extent (embeds in the panel frame like the 3D)
    CAGE_YB = DRUM_CAGE_X0 + PANEL_EXT   # cage exterior face
    CAGE_YT = DRUM_CAGE_X1 + PANEL_EXT   # cage interior face (lands INSIDE the panel frame → welded)

    # Drum X extents
    D_XL = D_CX - DR    # = 781mm
    D_XR = D_CX + DR    # = 1581mm

    # ── View window — full panel width + margins ────────────────────────────
    # Corner zone thicknesses
    STEP_YD_L = PANEL_CORNER_YD_L   # 653
    STEP_YD_R = PANEL_CORNER_YD_R  # 1709

    PAD_X  = 450   # horizontal margin each side (room for rails + labels)
    PAD_YB = 620   # bottom margin (exterior zone + room for the L-angle inset detail, clear of the title block)
    PAD_YT = 220   # top margin (interior zone)

    X_LO = -PAD_X                # left of panel
    X_HI = PW + PAD_X            # right of panel
    Y_LO = D_YB - PAD_YB         # below drum exterior overhang
    PAD_YT_LBL = 220             # label band above the zone dims (interior side)
    Y_TOP_DIMS = D_YT + PAD_YT   # top of the dim band — anchors labels that sit below the label band
    Y_HI = Y_TOP_DIMS + PAD_YT_LBL

    FIG_W = 22.0
    FIG_H = FIG_W * (Y_HI - Y_LO) / (X_HI - X_LO)

    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_HI, X_LO)     # reversed: Yd0 (near wall) at the RIGHT — the plan seen from above, under the Sheet 1 exterior elevation
    ax.set_ylim(Y_LO, Y_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Background zones ──────────────────────────────────────────────────────
    # Exterior zone (Y < 0)
    ax.add_patch(Rectangle((X_LO, Y_LO), X_HI - X_LO, Y_EXT - Y_LO,
                            fc="#EEF2F8", ec="none", zorder=1))
    ax.text(D_CX - PAD_X / 2 - 450, (Y_LO + Y_EXT) / 2,
            "EXTERIOR", color="#5060A0", fontsize=9, ha="center", va="center",
            **FONT, fontweight="bold", alpha=0.55, zorder=15)

    # Interior zone (Y > Y_INT)
    ax.add_patch(Rectangle((X_LO, Y_INT), X_HI - X_LO, Y_HI - Y_INT,
                            fc="#EEF6EE", ec="none", zorder=1))
    ax.text(300, Y_HI - 80,
            "INTERIOR", color="#407040", fontsize=9, ha="center", va="center",
            **FONT, fontweight="bold", alpha=0.55, zorder=15)

    # ── Container REAR CORNER POSTS (assumed) either side of the doorway + the fixed DOOR FRAME between them: its two stiles are
    #    cut here, the threshold runs on below. The panel's EPDM seals on the stiles' room faces. ──
    post_y1 = PANEL_EXT + DOOR_FRAME_X0 + DOOR_FRAME_DEPTH            # drawn to the frame's room face; the real edge must stop by the panel plane
    for _px in (-WALL_T, PW - DOOR_REVEAL):
        ax.add_patch(Rectangle((_px, Y0_W), WALL_T + DOOR_REVEAL, post_y1 - Y0_W, fc="#D9C7A0", ec=C_OUT, lw=1.1, hatch="xx", zorder=3.2))
    for _t0, _t1 in ((DOOR_FRAME_YD0, D_XL), (D_XR, DOOR_FRAME_YD1)):
        ax.add_patch(Rectangle((_t0, Y0_DF), _t1 - _t0, DOOR_FRAME_DEPTH, fc=C_STEEL, ec=C_OUT, lw=0.8, alpha=0.45, zorder=3.2))
    for _sx in (DOOR_FRAME_YD0, DOOR_FRAME_YD1 - DOOR_FRAME_FACE):
        ax.add_patch(Rectangle((_sx, Y0_DF), DOOR_FRAME_FACE, DOOR_FRAME_DEPTH, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=3.4))

    # ── CENTER ZONE = B2 PUNCH-OUT BAY ───────────────────────────────────────
    # The center zone is a rigid box protruding forward (depth from the panel
    # interior face Y_INT out to BAY_FRONT_X) that encloses the offset Ø800 housing.
    # The center-zone JAMBS (2×2×0.120in RHS, Sheet 8) sit in the panel depth, each butted + welded to a cage back
    # post's outboard face; the bay side walls are THIN 1/8″ HDPE that stop at the panel plane (drawn exaggerated
    # for visibility — true wall = BAY_WALL_T 3.18mm).
    for jy in (HP_JAMB_YD_L, HP_JAMB_YD_R):
        ax.add_patch(Rectangle((jy, PANEL_EXT), BRACE_RHS, BRACE_RHS, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=11))
        ax.add_patch(Rectangle((jy + PANEL_SKIN_T, PANEL_EXT + PANEL_SKIN_T), BRACE_RHS - 2 * PANEL_SKIN_T, BRACE_RHS - 2 * PANEL_SKIN_T,
                               fc=BG, ec=C_OUT, lw=0.5, zorder=11.1))
    BWALL = 16                                                              # bay-wall drawn thickness (true 3.18mm)
    # HDPE bay SIDE skins LAP the outboard face of the cage corner posts (no floating
    # gap) and are blind-riveted to them — same fixing as the front skin (Sheet 7). The
    # left skin covers post face X=DRUM_CAGE_YD_L; the right skin covers X=DRUM_CAGE_YD_R.
    side_faces = [(DRUM_CAGE_YD_L - BWALL, DRUM_CAGE_YD_L),                   # (skin x0, post face) — left
                  (DRUM_CAGE_YD_R, DRUM_CAGE_YD_R + BWALL)]                   # right (post face = x0)
    for xw, _pf in side_faces:
        ax.add_patch(Rectangle((xw, CAGE_YB), BWALL, PANEL_EXT - CAGE_YB,
                                fc=C_PLASTIC, ec=C_OUT, lw=1.0, zorder=4))
    # rivet line: horizontal-axis blind rivets (SIDE-VIEW glyph, not end-on circles) SPREAD DOWN each
    # HDPE side skin — the same fixing density as the front face, fastening the skin along the full side
    # wall (into the front/back corner posts + the side perimeter rail). Left skin is outboard of the
    # post face → factory head at −X (ang 180); right skin mirror (ang 0).
    post_face_L, post_face_R = DRUM_CAGE_YD_L, DRUM_CAGE_YD_R
    _side_ys = [CAGE_YB + (CAGE_YT - CAGE_YB) * f for f in (0.10, 0.30, 0.50, 0.70, 0.90)]
    for pf, ang, cxr in ((post_face_L, 180, post_face_L - 8), (post_face_R, 0, post_face_R + 8)):
        for ry in _side_ys:
            _blind_rivet(ax, cxr, ry, ang, 16, d=6)
    ax.add_patch(Rectangle((DRUM_CAGE_YD_L, CAGE_YB), DRUM_CAGE_YD_R - DRUM_CAGE_YD_L, BAY_WALL_T * 4,  # bay front wall — width matches the cage frame (post-to-post)
                            fc=C_PLASTIC, ec=C_OUT, lw=1.0, zorder=4))
    # FRONT-face HDPE blind-riveted to the front cage frame.
    # Vertical-axis glyph, factory head FLUSH on the exterior (−Y) surface (cz = BAY_FRONT_X + grip/2); SPREAD
    # along the wall, clear of the side-skin corner rivets. Smaller d so they don't crowd the corners.
    for fx in (DRUM_CAGE_YD_L + 170, (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2 + 120, DRUM_CAGE_YD_R - 120):
        _blind_rivet(ax, fx, CAGE_YB + 6.5, 270, 13, d=6)
    _leader(ax, DRUM_CAGE_YD_L + 170, CAGE_YB, DRUM_CAGE_YD_L - 230, CAGE_YB - 200,
           "FRONT-face HDPE riveted\nto the front cage frame", color="#4a5a70", fs=5.8)
    _leader(ax, post_face_L, D_YB, STEP_YD_L - 360, D_YB - 100,
           "1/8″ HDPE bay SIDE skin — sits FLAT on the\nOUTSIDE face of the cage post; blind-riveted\nSTRAIGHT THROUGH into the post (see DETAIL below)", color="#4a5a70", fs=5.8)

    # ── ENLARGED DETAIL — HDPE side skin → cage post (the skin lies FLAT on the post's OUTSIDE face and
    #    is blind-riveted straight through the skin into the post's outer wall — no L-angle standoff) ──
    Lx0, Ly0, Ls = 1560, D_YB - 375, 2.4
    def dL(x, y): return (Lx0 + x * Ls, Ly0 + y * Ls)
    ax.add_patch(Rectangle(dL(-80, -6), 280 * Ls, 110 * Ls, fc="#FBFAF6", ec=C_DIM, lw=0.8, zorder=8))  # inset panel
    ax.text(*dL(58, 92), "DETAIL — HDPE SIDE SKIN → CAGE POST", ha="center", fontsize=7.4, fontweight="bold", color=C_OUT, zorder=12, **FONT)
    ax.text(*dL(58, 80), "skin flat on the post's outside face — riveted straight through", ha="center", fontsize=6.0, color=C_DIM, zorder=12, **FONT)
    ax.add_patch(Rectangle(dL(40, 8), 40, 62, fc=C_STEEL, ec=C_OUT, lw=1.3, hatch="///", zorder=9))             # cage post RHS (cut)
    ax.add_patch(Rectangle(dL(43, 11), 34, 56, fc="#FBFAF6", ec=C_OUT, lw=0.5, zorder=9))                       # RHS bore
    ax.text(*dL(60, 1), "cage post RHS", ha="center", fontsize=5.6, color=C_OUT, zorder=12, **FONT)
    ax.add_patch(Rectangle(dL(31, 8), 9, 62, fc=C_PLASTIC, ec=C_OUT, lw=1.2, zorder=10))                        # HDPE skin FLAT on the outboard face
    # blind rivet driven straight through the skin + post outer wall (factory head on the outboard face)
    ax.add_patch(Rectangle(dL(27, 34), 4, 10, fc="#C9CCD2", ec=C_OUT, lw=0.9, zorder=11))                       # factory head (outboard)
    ax.add_patch(Rectangle(dL(31, 37), 16, 4, fc="#C9CCD2", ec=C_OUT, lw=0.9, zorder=11))                       # shank through skin + wall
    ax.add_patch(Circle(dL(47, 39), 3.0, fc="#C9CCD2", ec=C_OUT, lw=0.9, zorder=11))                            # set (bulbed) tail inside the post
    _leader(ax, *dL(35, 39), *dL(-30, 25), "1/8″ HDPE skin\nflat on the post\noutside face", color=C_OUT, font=FONT_B, fs=6.0)
    _leader(ax, *dL(44, 39), *dL(120, 58), "blind rivet — straight\nthrough the skin into\nthe post outer wall", color=C_OUT, font=FONT_B, fs=6.0)
    ax.text((STEP_YD_L + STEP_YD_R) / 2, CAGE_YB - 110, "PUNCH-OUT BAY",
            color=C_OUT, fontsize=8.5, ha="center", va="top", **FONT,
            fontweight="bold", zorder=15)

    # ── CORNER ZONES (Yd 0→653 and 1709→2362), cut at H=1000 ───────────────────
    # As the 3D (corner_beams / corner_skins / near_leaf): the FIXED left box (4mm welded tube + 12mm ply,
    # PANEL_CORNER_T deep) does not swing; the swinging corner bays are the 2×2 frame with 1/8″ HDPE skins
    # floating in bonded U-channels off both faces (HP_CORNER_ENV_T skin to skin) and an Al angle rib on each
    # skin. This cut is BELOW PANEL_FAN_BAND_Z, so the NEAR bay is the bare 18mm Fan-B ply band instead.
    R, FT = BRACE_RHS, LT_FRAME_T
    CORN_Y_IN = PANEL_EXT + HP_CORNER_X1

    def X(x): return PANEL_EXT + x

    def rhs(y0, x0=0):
        ax.add_patch(Rectangle((y0, X(x0)), R, R, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="///", zorder=11))
        ax.add_patch(Rectangle((y0 + FT, X(x0 + FT)), R - 2 * FT, R - 2 * FT, fc=C_HOLLOW, ec=C_OUT, lw=0.5, zorder=11.1))

    FB = HP_FIXED_BOX_T
    BOX_D = PANEL_CORNER_T - HP_FIXED_PLY_T
    ax.add_patch(Rectangle((0, X(0)), HP_FIXED_BOX_YD1, BOX_D, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=4))
    ax.add_patch(Rectangle((FB, X(FB)), HP_FIXED_BOX_YD1 - 2 * FB, BOX_D - 2 * FB, fc=C_HOLLOW, ec=C_OUT, lw=0.5, zorder=4.1))
    ax.add_patch(Rectangle((0, X(BOX_D)), HP_FIXED_BOX_YD1, HP_FIXED_PLY_T, fc=C_WOOD, ec=C_OUT, lw=0.8, zorder=4))
    ax.add_patch(Rectangle((HP_FAR_BOX_YD0, X(0)), PW - HP_FAR_BOX_YD0, HP_FAR_BOX_D, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=4))   # fixed far box
    ax.add_patch(Rectangle((HP_FAR_BOX_YD0 + FB, X(FB)), PW - HP_FAR_BOX_YD0 - 2 * FB, HP_FAR_BOX_D - 2 * FB, fc=C_HOLLOW, ec=C_OUT, lw=0.5, zorder=4.1))
    rhs(HP_STILE_YD0)
    ax.add_patch(Rectangle((FAN_B_BAND_YC - FAN_B_BAND_W_CUT / 2, X(0)), FAN_B_BAND_W_CUT, PANEL_FAN_PLY_T,
                           fc=C_WOOD, ec=C_OUT, lw=0.9, zorder=4))
    _, fy0, fy1, fz0, fz1 = HP_CORNER_BAYS[1]
    rhs(fy1)
    gy = hp_skin_gap(fy1 - fy0 + 2 * HP_UCH_LEG)
    for sg, xf in ((-1, 0), (1, R)):
        xs = xf + HP_SKIN_STANDOFF if sg > 0 else xf - HP_SKIN_STANDOFF - PANEL_SKIN_T
        ax.add_patch(Rectangle((fy0 - HP_UCH_LEG + gy, X(xs)), fy1 - fy0 + 2 * (HP_UCH_LEG - gy), PANEL_SKIN_T,
                               fc=C_PLASTIC, ec=C_OUT, lw=0.8, zorder=5))
        xo = xf if sg > 0 else xf - HP_UCH_W
        for ya, web_y in ((fy0 - HP_UCH_H, fy0 - HP_UCH_H), (fy1, fy1 + HP_UCH_H - HP_UCH_T)):
            ax.add_patch(Rectangle((web_y, X(xo)), HP_UCH_T, HP_UCH_W, fc=C_ALUM, ec=C_OUT, lw=0.5, zorder=6))
            for xl in (xo, xo + HP_UCH_W - HP_UCH_T):
                ax.add_patch(Rectangle((ya, X(xl)), HP_UCH_H, HP_UCH_T, fc=C_ALUM, ec=C_OUT, lw=0.5, zorder=6))
        xr = xf + sg * HP_SKIN_STANDOFF - (HP_RIB_T if sg > 0 else 0)
        yc = (fy0 + fy1) / 2
        ax.add_patch(Rectangle((yc - HP_RIB_W / 2, X(xr)), HP_RIB_W, HP_RIB_T, fc=C_ALUM, ec=C_OUT, lw=0.5, zorder=6))
        xu = xr - HP_RIB_W + HP_RIB_T if sg > 0 else xr
        ax.add_patch(Rectangle((yc - HP_RIB_T / 2, X(xu)), HP_RIB_T, HP_RIB_W, fc=C_ALUM, ec=C_OUT, lw=0.5, zorder=6))

    # ── Step transition lines ─────────────────────────────────────────────────
    for sx in [STEP_YD_L, STEP_YD_R]:
        # Vertical step face at transition
        ax.plot([sx, sx], [Y0_PL, Y1_PL2], color=C_OUT, lw=1.5, zorder=5)
        # Horizontal shelf connecting 40mm→120mm
        ax.plot([sx, sx], [CORN_Y_IN, Y1_PL2], color=C_OUT, lw=1.0,
                ls=(0, (4, 2)), zorder=4, alpha=0.7)

    # ── Layer labels (leaders from center zone) ───────────────────────────────
    _bb = dict(fc="#EEF2F8", ec="none", pad=1.5)
    _leader(ax, PW + WALL_T, Y0_W + DOOR_REVEAL, PW + 280, Y0_W - WALL_T,
           "CONTAINER REAR\nCORNER POST (assumed):\nsealant gap only, no\nfixings (Sheet 19)",
           color=C_OUT, fs=6.5, relpos=(1, 0.5), arrow_style="->", lw=0.8)
    _leader(ax, DOOR_FRAME_YD1 - DOOR_FRAME_FACE + 8, Y0_DF + 4, STEP_YD_R + 440, Y0_W - 5 * WALL_T,
           f"{fmt_tube(DOOR_FRAME_FACE, DOOR_FRAME_DEPTH, DOOR_FRAME_T)} RHS DOOR-FRAME STILE\n(X{fmt_num(DOOR_FRAME_X0)}..{fmt_num(DOOR_FRAME_X0 + DOOR_FRAME_DEPTH)}; threshold beyond)\n"
           f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM, closed\nto {fmt_mm(HP_EPDM_GAP)} between it + the panel",
           color=C_OUT, fs=6.5, ha="right", va="center", relpos=(0.6, 1), arrow_style="->", lw=0.8, bbox=_bb)
    _leader(ax, D_XR + 370, Y0_PL + PLY_T / 2, D_XR + 450, Y0_W - 30,
           f"OUTER SKIN — {fmt_in(PLY_T)} HDPE",
           color=C_OUT, fs=6.5, ha="right", va="center", relpos=(1, 0.5), arrow_style="->", lw=0.8, bbox=_bb)
    _leader(ax, HP_JAMB_YD_L + BRACE_RHS / 2, PANEL_EXT + BRACE_RHS, 640, 298,
           f"CENTER-ZONE JAMB — 2×2×0.120in RHS (Yd{fmt_num(HP_JAMB_YD_L)}–{fmt_num(HP_JAMB_YD_L + BRACE_RHS)}), welded to the cage post", color=C_OUT, fs=6.5, ha="left", va="bottom", relpos=(0, 0.5), arrow_style="->", lw=0.8)
    _leader(ax, FAN_B_BAND_YC, PANEL_EXT + PANEL_FAN_PLY_T / 2, 560, 252,
           f"NEAR BAY — bare {fmt_mm(PANEL_FAN_PLY_T)} Fan-B ply band (this cut is below Z{fmt_num(PANEL_FAN_BAND_Z)})", color=C_OUT, fs=6.5, ha="left", va="bottom", relpos=(0, 0.5), arrow_style="->", lw=0.8)

    # ── EPDM perimeter seal strips at panel edges ─────────────────────────────
    # HP_EPDM_W wide (Yd), drawn at the closed gap HP_EPDM_GAP IN FRONT of the panel exterior face — on the
    # door-frame landing, so it compresses between the panel face and the door frame as the cam latches close.
    for sx in (DOOR_FRAME_YD0, DOOR_FRAME_YD1 - HP_EPDM_W):
        ax.add_patch(Rectangle((sx, PANEL_EXT - HP_EPDM_GAP), HP_EPDM_W, HP_EPDM_GAP,
                               fc=C_GASKT, ec=C_OUT, lw=1.0, zorder=6.5, alpha=0.95))
    _leader(ax, DOOR_FRAME_YD0 + HP_EPDM_W / 2, PANEL_EXT - HP_EPDM_GAP / 2,
           -230, PANEL_EXT + 330,
           f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM GASKET\n(PERIMETER SEAL — compressed to\n{fmt_mm(HP_EPDM_GAP)} on the door frame)", fs=6.5)

    # ── Swing-cut EPDM seals + pivot post (plan) ─────────────────────────────
    # As the 3D near_leaf()/far_leaf() + Sheet 3 Detail D: an EPDM bulb bonded to each FIXED box's swing-side
    # edge fills the HP_CUT_GAP running gap to the swinging stile, full corner depth.
    R_post    = PIVOT_POST_OD / 2   # Ø89 CHS pivot post — a round section in this plan cut
    POST_WALL = PIVOT_POST_T

    # NEAR (opening) cut — fixed left box edge (Yd HP_FIXED_BOX_YD1) → free-edge stile
    ax.add_patch(Rectangle((HP_FIXED_BOX_YD1, X(0)), HP_CUT_GAP, PANEL_CORNER_T,
                            fc=C_GASKT, ec=C_OUT, lw=0.6, zorder=6.6))
    _leader(ax, HP_FIXED_BOX_YD1 + HP_CUT_GAP / 2, X(PANEL_CORNER_T / 2),
           -260, Y_TOP_DIMS - 380,
           "NEAR CUT — EPDM CUT SEAL\n(bulb on the fixed left box edge,\nSheet 3 Detail D)", color=C_GASKT, fs=6)

    # FAR (pivot) cut — fixed far box swing face (Yd HP_FAR_BOX_YD0) ← leaf pivot-edge stile + the PIVOT POST
    # The post is a round pipe running floor→roof; in this plan cut it reads as a full
    # Ø89 annulus (outer wall + bore), not a bar — on the swing axis (PIVOT_YD, PIVOT_X), just inboard of the panel.
    rail_right_x = PW + 60          # label column
    post_cx = PIVOT_YD
    post_cy = PIVOT_X + PANEL_EXT
    ax.plot([post_cx - R_post - 12, post_cx + R_post + 12], [post_cy, post_cy],
            color=C_CL, lw=0.6, ls=(0, (7, 3)), zorder=4)
    ax.plot([post_cx, post_cx], [post_cy - R_post - 12, post_cy + R_post + 12],
            color=C_CL, lw=0.6, ls=(0, (7, 3)), zorder=4)
    ax.add_patch(Circle((post_cx, post_cy), R_post, fc="#5A5AA0", ec=C_OUT, lw=1.2, zorder=5))
    ax.add_patch(Circle((post_cx, post_cy), R_post - POST_WALL, fc=BG, ec=C_OUT, lw=0.8, zorder=5))
    ax.add_patch(Rectangle((HP_FAR_BOX_YD0 - HP_CUT_GAP, X(0)), HP_CUT_GAP, HP_FAR_BOX_D,
                            fc=C_GASKT, ec=C_OUT, lw=0.6, zorder=6.6))

    _leader(ax, post_cx + R_post * 0.71, post_cy + R_post * 0.71,
           rail_right_x + 200, Y_TOP_DIMS - 230,
           "PIVOT POST Ø89 CHS\n(vertical swing axis)", color="#5A5AA0", fs=6)
    _leader(ax, HP_FAR_BOX_YD0 - HP_CUT_GAP / 2, X(HP_FAR_BOX_D / 2),
           PW + 190, Y_INT + 170,
           "FAR CUT — EPDM CUT SEAL\n(bulb on the fixed far box\nswing face, Sheet 3 Detail D)", color=C_GASKT, fs=6)
    _fb = HP_CORNER_BAYS[1]
    _leader(ax, _fb[1] + (_fb[2] - _fb[1]) * 0.3, PANEL_EXT + HP_CORNER_X1 - PANEL_SKIN_T / 2, PW - 560, Y_INT + 150,
           f"FAR BAY — {fmt_in(PANEL_SKIN_T)} HDPE skins floating in 9001K936 channels\non both faces of the 2×2 frame + an Al angle rib each,\n{fmt_mm(HP_CORNER_ENV_T)} skin to skin (Sheet 20)", color=C_OUT, fs=6, ha="left")

    # ── Drum: draw filled circle on top to cut out the drum hole ─────────────
    # First stamp BG color over wall/panel where drum sits, then draw drum ring
    drum_bg = Circle((D_CX, D_CY), DR, fc=BG, ec="none", zorder=7)
    ax.add_patch(drum_bg)

    # ── Housed revolving-door light lock ─────────────────────────────────────
    # Fixed Ø800 housing (two 80° openings: exterior=down / interior=up) + a
    # single-opening C-shell drum (~Ø758 bore) rotating inside it. No fins.
    def _arc(cx, cy, r, gaps, lw, color, z=9):
        deg = np.arange(0, 360.4, 0.4); openm = np.zeros(deg.shape, bool)
        for gc, gw in gaps:
            openm |= np.abs((deg - gc + 180) % 360 - 180) <= gw / 2
        th = np.radians(deg)
        ax.plot(np.where(openm, np.nan, cx + r * np.cos(th)),
                np.where(openm, np.nan, cy + r * np.sin(th)),
                color=color, lw=lw, solid_capstyle="butt", zorder=z)
    OD = LT_OPENING_DEG                          # 80° openings
    BORE_R = LT_DRUM_BORE / 2
    ax.add_patch(Circle((D_CX, D_CY), LT_DRUM_OR, fc="#F8F4EC", ec="none", zorder=8))
    _arc(D_CX, D_CY, DR, [(90, OD), (270, OD)], 4.0, C_ALUM, z=9)      # fixed Al housing
    _arc(D_CX, D_CY, LT_DRUM_OR, [(270, OD)], 3.0, "#9C7B4D", z=10)      # C-shell drum (ENTER)

    # ── Drum support CAGE — full 4-wall steel box around the drum (corner posts +
    #    perimeter rails) + the cross-beam carrying the central revolve bearing. ──
    from tbs_constants import DRUM_CAGE_YD_L as _CGL, DRUM_CAGE_YD_R as _CGR
    cage_yb, cage_yt = CAGE_YB, CAGE_YT                           # SHARED cage depth envelope (DRUM_CAGE_X0/X1)
    # CAGE TOP PERIMETER RAILS (50×50 RHS ring welded across the corner-post tops) — these
    # sit ABOVE the H=1000 cut, so they read as HIDDEN (dashed) members, not an envelope line.
    RAIL = LT_FRAME_RHS
    top_rails = [
        (_CGL, cage_yb, _CGR - _CGL, RAIL),                      # exterior top rail
        (_CGL, cage_yt - RAIL, _CGR - _CGL, RAIL),               # interior top rail
        (_CGL, cage_yb, RAIL, cage_yt - cage_yb),                # left top rail
        (_CGR - RAIL, cage_yb, RAIL, cage_yt - cage_yb),         # right top rail
    ]
    for rx, ry, rw, rh in top_rails:
        ax.add_patch(Rectangle((rx, ry), rw, rh, fc=C_STEEL, ec=C_STEEL,
                               lw=1.2, ls=(0, (6, 3)), alpha=0.30, zorder=9.5))
    for cxp in (_CGL, _CGR - RAIL):                               # 4 corner posts (50×50 RHS) — CUT at H=1000 (solid)
        for cyp in (cage_yb, cage_yt - RAIL):
            ax.add_patch(Rectangle((cxp, cyp), RAIL, RAIL, fc=C_STEEL, ec=C_OUT, lw=1.0, alpha=0.8, zorder=11))
    # ── DRUM SIDE LIGHT SEALS — vertical EPDM baffles at the drum-center plane (D_CY) closing the open
    #    gap between the fixed housing outer skin (D_XL/D_XR) and the cage/bay SIDE walls (_CGL/_CGR).
    #    At the drum equator the round housing spans the full width, so these two strips make the
    #    cross-section light-tight — blocks the straight-down-the-side leak (matches the 3D lighttrap). ──
    for bx0, bx1 in ((_CGL, D_XL), (D_XR, _CGR)):
        ax.add_patch(Rectangle((bx0, D_CY - LT_SIDE_SEAL_T / 2), bx1 - bx0, LT_SIDE_SEAL_T, fc=C_GASKT, ec=C_OUT, lw=1.0, zorder=11.5))
    _leader(ax, (_CGL + D_XL) / 2, D_CY + 10, D_XL - 340, D_CY + 250,
           "DRUM SIDE LIGHT SEAL (both sides)\nEPDM baffle: housing → cage side wall\n— blocks the down-the-side light leak", color=C_GASKT, font=FONT_B, fs=6)
    # ── EDGE L-ANGLES on the side skins' MOUTH edges — an outside edge trim: the HDPE lies flat on the post's
    #    side face, the upstand laps the skin's outer face and the post leg wraps round the post's front face,
    #    capping the skin's front edge (matches the 3D bay_wall_edge_l_strips). Drawn against the exaggerated
    #    skin (BWALL), so the leg's lap onto the post reads short here (true lap LT_BAY_EDGE_POST_LAP). ──
    LEG_A, LT_A = LT_BAY_EDGE_L_LEG, LT_BAY_EDGE_L_T
    def _edge_l(ux, uy, px, py):     # upstand (LT_A × LEG_A) + post leg (LEG_A × LT_A)
        ax.add_patch(Rectangle((ux, uy), LT_A, LEG_A, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=11.7))
        ax.add_patch(Rectangle((px, py), LEG_A, LT_A, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=11.7))
    _edge_l(_CGL - BWALL - LT_A, cage_yb, _CGL - BWALL - LT_A, cage_yb - LT_A)           # near-front
    _edge_l(_CGR + BWALL, cage_yb, _CGR + BWALL + LT_A - LEG_A, cage_yb - LT_A)          # far-front
    _leader(ax, _CGL - BWALL - LT_A, cage_yb + LEG_A / 2, 100, Y_LO + 285,
           f"EDGE L-ANGLE (1 × 1 × 1/8in 6061, 2×) — outside trim, each skin's MOUTH edge\nupstand laps the HDPE, one rivet through both and the post wall · post leg riveted to the post's FRONT face\n({fmt_stock(LT_BAY_EDGE_RIVET_IN)} from the mouth) — Sheet 6;\nthe back edge stops at the panel plane against the jamb (DP8010 bead)", color=C_OUT, font=FONT_B, fs=5.8)
    _leader(ax, _CGR - 25, cage_yb + 25, D_XR + 400, cage_yb + 40,
           "DRUM SUPPORT CAGE (4-wall 50×50 steel box) — WELDED\nto the frame: the center-zone jambs weld to the back\ncorner posts' outboard faces (cage + frame = one weldment)", color=C_STEEL, fs=6)
    _leader(ax, _CGL + (_CGR - _CGL) * 0.32, cage_yb + RAIL / 2, D_XL + 50, cage_yb - 120,
           f"CAGE TOP PERIMETER RAILS\n({fmt_in(LT_FRAME_RHS)[:-2]}×{fmt_in(LT_FRAME_RHS)} SHS ring, above the\nH={SECTION_AA_Z} cut — shown hidden)", color=C_STEEL, fs=5.8)
    # cage → frame connection: the cage's BACK corner posts LAND INSIDE the frame jambs — the cage
    # interior face (CAGE_YT) sits at panel depth ~90mm, WITHIN the 40–160 frame depth — so cage +
    # frame are ONE weldment, welded along the embedded overlap (matches the 3D lighttrap model, where
    # the back posts are embedded in the jambs). Fillet-weld ticks mark where each post enters the frame.
    for wx, dx in ((_CGL, -12), (_CGR, 12)):                             # jamb ↔ back-post interface (jamb outboard of the post)
        for wy in (PANEL_EXT, PANEL_EXT + RAIL):
            dy = 12 if wy == PANEL_EXT else -12
            ax.add_patch(Polygon([(wx, wy), (wx + dx, wy), (wx, wy + dy)], closed=True, fc=C_OUT, ec="none", zorder=12))
    cb_t = LT_AXLE_BEAM_W
    # cross-beam is ABOVE + BELOW the H=1000 cut → drawn HIDDEN (dashed outline, no fill), like the top
    # perimeter rails, so the side light-seal baffles read as the SOLID cut element, not "through" it.
    ax.add_patch(Rectangle((_CGL, D_CY - cb_t / 2), _CGR - _CGL, cb_t,
                           fc="none", ec=C_STEEL, lw=1.0, ls=(0, (6, 3)), alpha=0.6, zorder=11))
    # revolve bearing — CENTERED on the drum axis (the bore label is offset below it instead)
    ax.add_patch(Circle((D_CX, D_CY), LT_BRG_OD / 2, fc="#5A5AA0", ec=C_OUT, lw=1.3, zorder=12))
    _leader(ax, _CGR - 40, D_CY - cb_t / 2, D_XR + 350, D_CY - 150,
           f"DRUM CAGE CROSS-BEAM (top +\nbottom) carrying the central\nSKF 6215 bearing ({fmt_dia(LT_BRG_OD)} OD) in its\n{fmt_dia(LT_TOPRING_OD)} ring", color=C_STEEL, fs=6)
    # daylight ray at ENTER: enters bore from exterior, blocked at interior by drum
    ax.annotate("", xy=(D_CX, D_CY + LT_DRUM_OR * 0.9), xytext=(D_CX, D_YB - 70),
                arrowprops=dict(arrowstyle="-|>", color="#D08000", lw=1.8), zorder=12)
    ax.plot([D_CX], [D_CY + LT_DRUM_OR], marker="x", ms=10, mew=2.4,
            color="#2E8B57", zorder=13)
    ax.text(D_CX + 100, D_CY - DR * 0.45, f"{fmt_dia(2 * BORE_R)} bore\n~{fmt_mm(LT_PASSAGE_W)} passage", color=C_DIM,
            fontsize=6.2, ha="center", va="center", **FONT, zorder=15)

    # Opening labels + component leaders
    ax.text(D_CX, D_YB - 75, "exterior opening (ENTER)", color="#A05000",
            fontsize=6.5, ha="center", va="top", **FONT, zorder=15)
    ax.text(D_CX, D_YT + 60, "interior opening → onto walkway", color=C_OUT,
            fontsize=6.5, ha="center", va="bottom", **FONT, zorder=15)
    _leader(ax, D_CX + DR * 0.92, D_CY + DR * 0.30,
           D_XR + 350, D_CY + DR * 0.25,
           f"FIXED HOUSING {fmt_dia(DRUM_D)} (2 × {OD}° openings)\n"
           f"+ C-SHELL DRUM, 1 opening, no fins\nlight-tight by geometry", fs=6.3)

    # ── Center lines ──────────────────────────────────────────────────────────
    CL_EXT = 55
    ax.plot([D_CX - DR - CL_EXT, D_CX + DR + CL_EXT], [D_CY, D_CY],
            color=C_CL, lw=0.8, ls="--", zorder=7, alpha=0.6)
    ax.plot([D_CX, D_CX], [D_CY - DR - CL_EXT, D_CY + DR + CL_EXT],
            color=C_CL, lw=0.8, ls="--", zorder=7, alpha=0.6)
    ax.text(_CGR + 25, D_CY, "CL",
            color=C_CL, fontsize=7, ha="right", va="center", **FONT, zorder=15)

    # ── Light-tightness note ──────────────────────────────────────────────────
    ax.text(D_XR + 125, D_CY - DR * 0.78,
            f"Two {OD}° openings, 180° apart;\nthe housing's solid wall always\ncovers the opening the drum\n"
            "isn't aligned with → NO straight-\nline sight at any rotation.\nSee Light-Trap Sheet 7 (enter / transit / exit).",
            color="#2E8B57", fontsize=6.4, ha="right", va="center", **FONT, zorder=15)

    # ── Dimension lines ────────────────────────────────────────────────────────
    DIM_X_R = D_XR + PAD_X * 0.35   # right-side dim column

    # Drum diameter (horizontal)
    draw_dim_h(ax, D_XL, D_XR, D_YT + PAD_YT * 0.55,
          f"{fmt_dia(DRUM_D)}mm  DRUM DIAMETER", fs=7, above=False, font=FONT)

    # Panel overall thickness — arrow + inline label
    draw_dim_v(ax, DIM_X_R, PANEL_EXT, Y1_PL2,
          f"  {fmt_mm(PT)}", fs=6.5, right=False, font=FONT, lbl_bg=True)

    # Exterior drum overhang — 45° leader going south-left
    draw_dim_v(ax, D_XL - 150, D_YB, Y0_DF, f"{fmt_mm(Y0_DF - D_YB)} PAST THE DOOR FRAME", fs=6, right=False, font=FONT)

    # Interior drum overhang dimension
    # (No interior overhang: the drum sits in the exterior punch-out; its back edge is ~flush with the
    #  panel exterior and the cage embeds into the panel frame — so an "INT. OVERHANG" dim is N/A.)

    # Full panel width dimension
    draw_dim_h(ax, 0, PW, Y_LO + 220, f"{fmt_mm(PW)}  (FULL PANEL WIDTH)", fs=7, font=FONT)

    # Zone width dimensions (above panel)
    zone_dim_y = D_YT + PAD_YT * 0.80
    draw_dim_h(ax, 0, STEP_YD_L, zone_dim_y-30,
          f"{fmt_mm(STEP_YD_L)}", fs=6, font=FONT)
    draw_dim_h(ax, STEP_YD_L, STEP_YD_R, zone_dim_y-30,
          f"{fmt_mm(STEP_YD_R - STEP_YD_L)} CENTER", fs=6, font=FONT)
    draw_dim_h(ax, STEP_YD_R, PW, zone_dim_y-30,
          f"{fmt_mm(PW - STEP_YD_R)}", fs=6, font=FONT)

    # Corner zone thickness dimension
    draw_dim_v(ax, (HP_CORNER_BAYS[1][1] + HP_CORNER_BAYS[1][2]) / 2 + 60, PANEL_EXT + HP_CORNER_X0, CORN_Y_IN,
          f"{fmt_mm(HP_CORNER_ENV_T)}", fs=6, right=False, font=FONT, lbl_bg=True)

    # ── Material legend ───────────────────────────────────────────────────────
    draw_legend(ax, [
        (C_PLASTIC, "1/8″ HDPE skin + B2 bay"),
        (C_WOOD, "18mm ply — Fan B mount band"),
        (C_ALUM, "Al corner stiffener rib"),
        (C_STEEL, "steel RHS frame"),
        (C_GASKT, f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM seal"),
    ], X_LO + 480, (Y_LO + Y_TOP_DIMS) / 2 + 160, title="MATERIALS", fs=6, col_w=420)

    # ── Title block ────────────────────────────────────────────────────────────
    title_block(ax, f"SHEET 2 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle=f"PLAN CROSS-SECTION (SECTION A-A AT H={SECTION_AA_Z}mm) — HOUSED REVOLVING DOOR (HOUSING + C-SHELL DRUM, NO FINS)",
                scale_note="EQUAL ASPECT  \u00b7  SCALE 1:20 (APPROX)  \u00b7  ALL DIMS IN mm",
                doc_id="TBS-001 \u00b7 Hinged Light-Trap Panel", height=0.055)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet2.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet2.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3  —  Drum Vertical Section (Section A-A, looking along panel width)
#
# This view shows the drum in ELEVATION — makes clear it is a VERTICAL cylinder
# 2200mm tall that personnel walk through upright.
#
# Horizontal axis = DEPTH direction (exterior → interior, same as Sheet 2 Y axis)
# Vertical axis   = HEIGHT (0 → 2200mm, floor → top bearing)
#
# ASPECT RATIO: figsize derived from data limits. set_aspect("equal") always set.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet3():
    # ── Key dimensions (re-use Sheet 2 depth constants) ──────────────────────
    from tbs_constants import WALL_T    # container end-wall steel thickness
    PLY_T   = PANEL_SKIN_T   # 1/8″ HDPE skin each face; envelope set via FRAME_T
    PT      = PANEL_CENTER_T   # center-zone envelope
    FRAME_T = PT - 2 * PLY_T   # framed core (reference — the envelope less the two skins)

    # Depth positions (horizontal axis in this view)
    Y0_W   = 0           # exterior face of container wall
    Y1_W   = WALL_T
    Y0_DF  = Y1_W        # 2×1×0.120in door frame, bolted into the opening (as Sheet 2)
    PANEL_EXT = Y0_DF + DOOR_FRAME_DEPTH + HP_EPDM_GAP   # panel exterior (one compressed-EPDM gap inboard of the frame) — origin of the shared drum depth (DRUM_CX)
    Y0_PL  = PANEL_EXT   # outer skin
    Y1_PL  = Y0_PL + PLY_T
    Y0_FR  = Y1_PL       # framed core
    Y1_FR  = Y0_FR + FRAME_T
    Y0_PL2 = Y1_FR       # inner skin
    Y1_PL2 = Y0_PL2 + PLY_T  # panel interior face

    # Drum geometry in this view
    D_CX_DEPTH = LT_DRUM_CX + PANEL_EXT # shared drum depth-center (tbs DRUM_CX, from the panel exterior) — single-sourced with the 3D
    D_HALF_W   = DRUM_R                 # drum/housing radius = 400mm (in depth axis)

    D_DEPTH_L  = D_CX_DEPTH - D_HALF_W   # exterior overhang
    D_DEPTH_R  = D_CX_DEPTH + D_HALF_W

    # Height positions (vertical axis in this view)
    H_FLOOR    = 0
    H_CAP_BOT  = LT_DRUM_Z_BOT                   # bottom-cap underside (the drum sill)
    H_DRUM_BOT = H_CAP_BOT + LT_CAP_BOT_T        # drum floor = bottom-cap top face
    H_DRUM_TOP = DRUM_H_LT - LT_CAP_TOP_T        # top-cap underside
    H_BRG_TOP  = DRUM_H_LT                       # top-cap top face
    assert abs(H_DRUM_TOP - H_DRUM_BOT - LT_DRUM_CLEAR_H) < 1e-6
    H_HANDLE   = LT_DRUM_HANDLE_Z                # interior handle height AFF (hinged-panel report §3)

    # ── Data range → figure size ──────────────────────────────────────────────
    PAD_L, PAD_R = 300, 2100  # depth-axis margins (right margin holds Details B/C + their
                              # annotations, which run out to ~1935mm — widened so they fit)
    PAD_B, PAD_T = 500, 350   # height-axis margins (bottom includes title block + rail annotations)

    X_LO = D_DEPTH_L - PAD_L   # = -1150mm
    X_HI = D_DEPTH_R + PAD_R   # = 2150mm
    Y_LO = H_FLOOR - PAD_B     # = -150mm
    Y_HI = H_BRG_TOP + PAD_T   # = 2450mm  → height 2600mm

    # Data ratio: 2430 : 2600
    FIG_H = 14.0
    FIG_W = FIG_H * (X_HI - X_LO) / (Y_HI - Y_LO)

    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Y_LO, Y_HI)
    ax.set_aspect("equal")   # MANDATORY
    ax.axis("off")

    # ── Background zones ──────────────────────────────────────────────────────
    # Exterior zone (depth < 0)
    ax.add_patch(plt.Rectangle((X_LO, Y_LO), Y0_W - X_LO, Y_HI - Y_LO,
                                fc="#EEF2F8", ec="none", zorder=1))
    ax.text((X_LO + Y0_W) / 2, Y_HI - 80, "EXTERIOR",
            color="#5060A0", fontsize=9, ha="center", va="top", **FONT,
            fontweight="bold", alpha=0.55, zorder=15)

    # Interior zone (depth > panel interior face)
    ax.add_patch(plt.Rectangle((Y1_PL2, Y_LO), X_HI - Y1_PL2, Y_HI - Y_LO,
                                fc="#EEF6EE", ec="none", zorder=1))
    ax.text(Y1_PL2 + 150, H_FLOOR + 1650, "INTERIOR\n(DARKROOM)",
            color="#407040", fontsize=9, ha="center", va="center", **FONT,
            fontweight="bold", alpha=0.55, zorder=15)

    # ── Fixed door frame in the doorway: threshold + header plate cut, a stile beyond; the container's door header above ──
    ax.add_patch(plt.Rectangle((Y0_W, DOOR_OPENING_H), PANEL_EXT + DOOR_HEADER_X_MAX - Y0_W, C_HGT - DOOR_OPENING_H,
                                fc="#D9C7A0", ec=C_OUT, lw=0.8, zorder=3))
    ax.add_patch(plt.Rectangle((Y0_DF, DOOR_FRAME_FACE), DOOR_FRAME_DEPTH, DOOR_FRAME_STILE_L, fc=C_STEEL, ec=C_OUT, lw=0.6, alpha=0.45, zorder=2.9))
    ax.add_patch(plt.Rectangle((Y0_DF, H_FLOOR), DOOR_FRAME_DEPTH, DOOR_FRAME_FACE, fc=C_STEEL, ec=C_OUT, lw=0.8, hatch="///", zorder=3))
    ax.add_patch(plt.Rectangle((PANEL_EXT + HEADER_PLATE_X0, HEADER_PLATE_Z0), HEADER_PLATE_T, HEADER_PLATE_H, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=3))

    # ── Panel outer skin ─────────────────────────────────────────────────────
    ax.add_patch(plt.Rectangle((Y0_PL, H_FLOOR), PLY_T, H_BRG_TOP + 80,
                                fc=C_PLASTIC, ec=C_OUT, lw=0.6, zorder=3))

    # ── Panel RHS frame (depth 58→142) ────────────────────────────────────────
    ax.add_patch(plt.Rectangle((Y0_FR, H_FLOOR), FRAME_T, H_BRG_TOP + 80,
                                fc=C_STEEL, ec=C_OUT, lw=0.6, hatch="\\\\", zorder=3))

    # ── Panel inner ply (depth 142→160) ───────────────────────────────────────
    ax.add_patch(plt.Rectangle((Y0_PL2, H_FLOOR), PLY_T, H_BRG_TOP + 80,
                                fc=C_PLASTIC, ec=C_OUT, lw=0.6, zorder=3))

    # ── Layer thickness leaders (top) ─────────────────────────────────────────
    LDR_TOP = H_BRG_TOP + 100    # leader origin height (above bearings)
    LDR_TOP_TGT = H_BRG_TOP + 210  # leader text target height
    # Header + header plate
    _leader(ax, Y0_W + 6, DOOR_OPENING_H + DOOR_FRAME_FACE,
           Y0_W - 135, LDR_TOP_TGT + 40,
           "door HEADER +\nheader plate\n(Detail C)", color=C_DIM, fs=5.5)
    # Outer ply
    _leader(ax, (Y0_PL + Y1_PL) / 2 - 5, LDR_TOP - 80,
           (Y0_PL + Y1_PL) / 2 + 100, LDR_TOP_TGT + 10,
           f"{fmt_in(PLY_T)}\nHDPE", color=C_DIM, fs=5.5)
    # RHS frame
    _leader(ax, (Y0_FR + Y1_FR) / 2, LDR_TOP - 50,
           (Y0_FR + Y1_FR) / 2 + 240, LDR_TOP_TGT + 95,
           f"{fmt_mm(FRAME_T)} CORE (ref)", color=C_DIM, fs=5.5)
    # Inner ply
    _leader(ax, (Y0_PL2 + Y1_PL2) / 2 - 5, LDR_TOP - 60,
           (Y0_PL2 + Y1_PL2) / 2 + 260, LDR_TOP_TGT + 10,
           f"{fmt_in(PLY_T)}\nHDPE", color=C_DIM, fs=5.5)

    # ── Layer thickness leaders (bottom) ──────────────────────────────────────
    LDR_BOT = H_FLOOR + 60       # leader origin height (just above floor)
    LDR_BOT_TGT = H_FLOOR - 40   # leader text target height (below floor line)
    # Door-frame threshold (cut) + stile (beyond)
    _leader(ax, Y0_DF + DOOR_FRAME_DEPTH / 2, H_FLOOR + DOOR_FRAME_FACE / 2,
           Y0_W - 100, LDR_BOT_TGT,
           "door-frame threshold\n(stile beyond)", color=C_DIM, fs=5.5)
    # Outer ply
    _leader(ax, (Y0_PL + Y1_PL) / 2 - 5, LDR_BOT + 20,
           (Y0_PL + Y1_PL) / 2 + 100, LDR_BOT_TGT - 50,
           f"{fmt_in(PLY_T)}\nHDPE", color=C_DIM, fs=5.5)
    # RHS frame
    _leader(ax, (Y0_FR + Y1_FR) / 2, LDR_BOT,
           (Y0_FR + Y1_FR) / 2 + 120, LDR_BOT_TGT - 100,
           f"{fmt_mm(FRAME_T)} CORE (ref)", color=C_DIM, fs=5.5)
    # Inner ply
    _leader(ax, (Y0_PL2 + Y1_PL2) / 2 - 5, LDR_BOT + 20,
           (Y0_PL2 + Y1_PL2) / 2 + 120, LDR_BOT_TGT - 50,
           f"{fmt_in(PLY_T)}\nHDPE", color=C_DIM, fs=5.5)

    # ── Floor (ground plane) ──────────────────────────────────────────────────
    ax.add_patch(plt.Rectangle((X_LO, H_FLOOR - PAD_B), X_HI - X_LO, PAD_B,
                                fc="#D8D0C0", ec="none", zorder=2))
    ax.plot([X_LO, X_HI], [H_FLOOR, H_FLOOR], color=C_OUT, lw=1.5, zorder=4)
    ax.text(X_LO + 30, H_FLOOR - PAD_B * 0.75, "FLOOR LEVEL",
            ha="left", va="center", fontsize=7, color=C_DIM, **FONT, zorder=15)

    # ── Interior walkway (near/far walls) ──────────────────────────────────────
    # In this Section A-A view (looking along Yd), the near and far walkways
    # project to the same position. They cantilever from the container side
    # walls, running along X. Show as cross-section on the interior side.
    # At the door end the walkway is REMOVABLE (left walkway + door-end near-deck
    # section lift out for the swing) — shown in AMBER to flag it carries no swing interference.
    C_WALKWAY = "#C8902A"          # amber — removable
    BRKT_ARM_Z = WALKWAY_H - WALKWAY_GRATE_T  # = 75mm (top of bracket arm)
    WK_START = Y1_PL2 + 80   # start showing walkway past drum overhang
    WK_END   = D_DEPTH_R + 120  # extend into interior

    # Bracket arm (8mm thick at Z=67-75mm)
    ax.add_patch(plt.Rectangle((WK_START, BRKT_ARM_Z - WALKWAY_BRACKET_T),
                                WK_END - WK_START, WALKWAY_BRACKET_T,
                                fc=C_WALKWAY, ec=C_OUT, lw=0.6, zorder=4))
    # Grate (amber, removable)
    ax.add_patch(plt.Rectangle((WK_START, BRKT_ARM_Z),
                                WK_END - WK_START, WALKWAY_GRATE_T,
                                fc="#E8B860", ec=C_OUT, lw=0.6, hatch="xx", zorder=4))

    # Break lines at right end (walkway continues)
    for z_off in [-5, 5, 15]:
        ax.plot([WK_END - 3, WK_END + 3],
                [BRKT_ARM_Z + z_off - 3, BRKT_ARM_Z + z_off + 3],
                color=C_OUT, lw=0.6, zorder=5)

    _leader(ax, WK_START, WALKWAY_H - 5,
           WK_START + (WK_END - WK_START) / 2 + 350, WALKWAY_H - 5,
           f"WALKWAY DECK — REMOVABLE\n(lifts out for transport;\nno swing interference)\n{fmt_mm(WALKWAY_GRATE_T)} grate at Z={fmt_mm(WALKWAY_H)}",
           color=C_WALKWAY, fs=5.5)

    # Walkway deck height dimension
    draw_dim_v(ax, WK_START + 15, H_FLOOR, WALKWAY_H,
          f"{fmt_mm(WALKWAY_H)}\nDECK", fs=6, right=True, font=FONT)

    # ── Panel-swing transport note ───────────────────────────────────────────
    ARROW_Y = H_FLOOR - 160
    ax.text(Y0_W + 300, ARROW_Y - 15, "PANEL SWINGS 56° ABOUT THE PIVOT (no slide) — see Sheet 4",
            ha="center", va="top", fontsize=5.5, color="#1763C8",
            fontweight="bold", **FONT, zorder=15)

    # ── Bottom + top caps (5/16in 6061 Al; the SKF 6215 hubs sit below / above them) ──
    for z0, t, lbl, dz, va in ((H_CAP_BOT, LT_CAP_BOT_T, f"BOTTOM CAP {fmt_stock(LT_CAP_BOT_T)} Al —\nSKF 6215 lower hub below", -25, "top"),
                               (H_DRUM_TOP, LT_CAP_TOP_T, f"TOP CAP {fmt_stock(LT_CAP_TOP_T)} Al —\nSKF 6215 upper hub above", 25 + LT_CAP_TOP_T, "bottom")):
        ax.add_patch(plt.Rectangle((D_DEPTH_L, z0), DRUM_D, t, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=6))
        ax.text(D_DEPTH_L + 20, z0 + dz, lbl, ha="left", va=va, fontsize=5.5, color=C_OUT, bbox=tbs_drawing.LBL_BG, **FONT, zorder=15)

    # ── Drum body (tall rectangle, depth D_DEPTH_L→D_DEPTH_R, H_DRUM_BOT→H_DRUM_TOP)
    # This is the key visual: a tall vertical rectangle showing the drum is vertical
    ax.add_patch(plt.Rectangle((D_DEPTH_L, H_DRUM_BOT),
                                DRUM_D, H_DRUM_TOP - H_DRUM_BOT,
                                fc=C_LT_DRUM, ec=C_OUT, lw=2.0, zorder=5))

    # Drum wall thickness lines (3mm each side)
    DRUM_WALL_T = LT_DRUM_T
    ax.plot([D_DEPTH_L + DRUM_WALL_T, D_DEPTH_L + DRUM_WALL_T],
            [H_DRUM_BOT, H_DRUM_TOP], color=C_DIM, lw=0.6, ls="--", zorder=6)
    ax.plot([D_DEPTH_R - DRUM_WALL_T, D_DEPTH_R - DRUM_WALL_T],
            [H_DRUM_BOT, H_DRUM_TOP], color=C_DIM, lw=0.6, ls="--", zorder=6)

    # ── NO internal fins — single-opening C-shell + fixed housing ────────────
    # A fixed Ø800 housing with a single-opening C-shell drum (no fins); the whole
    # ~Ø758 bore is clear. In this elevation the bore reads as open space
    # (light-tightness is by the housing geometry — see Sheet 2 plan and Light-Trap Sheet 7).
    ax.text((D_DEPTH_L + D_CX_DEPTH) / 2, H_DRUM_BOT + (H_DRUM_TOP - H_DRUM_BOT) * 0.62,
            f"Single-opening C-shell\n~{fmt_dia(LT_DRUM_BORE)} clear bore\nFlat black interior",
            ha="center", va="center", fontsize=6.5, color=C_DIM,
            **FONT, alpha=0.7, zorder=15)

    # ── Handle bar — interior face only, bolted to the cap-to-cap stile ────────
    # Handle projects INWARD from the drum wall into the hollow of the drum.
    # McMaster 1871A65 grip, vertical, on a cap-to-cap stile against the interior drum-wall face.
    stile_x = D_CX_DEPTH + LT_DRUM_OR - LT_DRUM_T - LT_HANDLE_STILE_W
    ax.add_patch(plt.Rectangle((stile_x, H_DRUM_BOT), LT_HANDLE_STILE_W, H_DRUM_TOP - H_DRUM_BOT,
                                fc=C_STEEL, ec=C_OUT, lw=0.8, alpha=0.6, zorder=6))
    HH = HP_PULL_HANDLE_L
    hx = stile_x - HP_PULL_HANDLE_STANDOFF + HP_PULL_HANDLE_BAR_D / 2      # grip CL
    tbs_drawing.pull_handle_1871a65(ax, lambda u, w: (stile_x - u, H_HANDLE + w), view="side", zorder=7, fc=C_STEEL)
    _leader(ax, hx, H_HANDLE + HH / 4, Y1_PL2 + 150, H_HANDLE + 130,
           "INT. HANDLE (1871A65)\n(bolted to the\ncap-to-cap stile)", fs=5.5)

    # ── Person silhouette — standing inside drum, feet at drum floor (H_DRUM_BOT) ──
    PERSON_H = LT_OPERATOR_H
    HEAD_R   = 80     # head circle radius
    # Place person inside drum toward the interior wall, clear of centerline text
    PERSON_X = hx - 60
    P_FOOT   = H_DRUM_BOT          # feet on the bottom cap
    P_HEAD   = P_FOOT + PERSON_H   # top of the head

    # Drum floor level indicator (thin horizontal line across drum base)
    ax.plot([D_DEPTH_L, D_DEPTH_R], [H_DRUM_BOT, H_DRUM_BOT],
            color="#A06020", lw=0.8, ls="--", zorder=6, alpha=0.7)
    # Vertical dimension arrow: container floor → drum floor
    DRUM_FL_DIM_X = D_DEPTH_L - 180
    draw_dim_v(ax, DRUM_FL_DIM_X, H_FLOOR, H_DRUM_BOT,
          f"{fmt_mm(H_DRUM_BOT)}\nDRUM\nFLOOR", fs=6, right=True, font=FONT)

    # Person body (line) and head (circle) — blue tones
    ax.plot([PERSON_X, PERSON_X], [P_FOOT, P_HEAD - 2 * HEAD_R],
            color="#2060A0", lw=3.0, zorder=8, solid_capstyle="round")
    ax.add_patch(plt.Circle((PERSON_X, P_HEAD - HEAD_R), HEAD_R,
                             fc="#70A8D8", ec="#1A4D80", lw=1.0, zorder=8))

    # Headroom gap: person head top → drum body ceiling
    drum_body_h    = H_DRUM_TOP - H_DRUM_BOT
    headroom_1780  = LT_OPERATOR_HEADROOM
    GAP_X = PERSON_X
    draw_dim_v(ax, GAP_X, P_HEAD, H_DRUM_TOP, f"{fmt_mm(headroom_1780)}\nHEADROOM", fs=6, right=False, perpendicular=True, color="#20A020", font=FONT)

    # Label alongside person
    ax.text(PERSON_X - HEAD_R - 15, P_FOOT + PERSON_H / 2,
            f"{fmt_mm(PERSON_H)}\noperator\n(shoes)",
            ha="right", va="center", fontsize=6, color="#1A4D80", **FONT, zorder=15)

    # ── Drum body ceiling line ────────────────────────────────────────────────
    ax.plot([D_DEPTH_L - 50, D_DEPTH_R + 50], [H_DRUM_TOP, H_DRUM_TOP],
            color="#20A020", lw=1.2, ls="--", zorder=6)
    ax.text(Y1_PL2 + 55, H_DRUM_TOP,
            f"DRUM BODY TOP H={fmt_mm(H_DRUM_TOP)}\nCLEAR WALKING HT={fmt_mm(drum_body_h)}",
            ha="left", va="bottom", fontsize=6.5, color="#20A020", **FONT, zorder=15)

    # ── Section A-A indicator ─────────────────────────────────────────────────
    ax.text(X_LO + 20, Y_HI + 50,
            "SECTION A-A (looking along panel width direction)",
            ha="left", va="top", fontsize=7, color=C_CL, **FONT,
            fontweight="bold", zorder=15)

    # ── Center line (vertical drum axis) ──────────────────────────────────────
    ax.plot([D_CX_DEPTH, D_CX_DEPTH], [H_FLOOR - 80, H_BRG_TOP + 120],
            color=C_CL, lw=0.9, ls="--", zorder=6)
    ax.text(D_CX_DEPTH - 15, H_BRG_TOP - 240, "CL\nDRUM AXIS\n(VERTICAL)",
            ha="right", va="bottom", fontsize=6.5, color=C_CL, **FONT, zorder=15)

    # ── Entry / exit arrows ───────────────────────────────────────────────────
    # Person enters from EXTERIOR, pushes drum, exits to INTERIOR
    EAR_Y = H_FLOOR + DRUM_H * 0.4
    ax.annotate("", xy=(D_DEPTH_L - 20, EAR_Y + 450),
                xytext=(X_LO + 20, EAR_Y + 450),
                arrowprops=dict(arrowstyle="->", color="#C06010", lw=1.5,
                                mutation_scale=10))
    ax.text(X_LO + 20, EAR_Y + 500, "ENTER\n(from exterior)",
            ha="left", va="bottom", fontsize=7, color="#C06010", **FONT, zorder=15)

    ax.annotate("", xy=(D_DEPTH_R + 420, EAR_Y + 450),
                xytext=(D_DEPTH_R + 150, EAR_Y + 450),
                arrowprops=dict(arrowstyle="->", color="#20A060", lw=1.5,
                                mutation_scale=10))
    ax.text(D_DEPTH_R + 150, EAR_Y + 500, "EXIT\n(to interior /\ndarkroom)",
            ha="left", va="bottom", fontsize=7, color="#20A060", **FONT, zorder=15)

    ax.text((D_DEPTH_L + D_CX_DEPTH) / 2, H_FLOOR + DRUM_H * 0.2,
            "DRUM REVOLVES ABOUT\nTHE VERTICAL AXIS —\nPUSH WALL TO ENTER/EXIT",
            ha="center", va="center", fontsize=6.5, color=C_DIM,
            **FONT, alpha=0.75, zorder=15)

    # ── Dimension callouts ────────────────────────────────────────────────────
    DIM_R = D_DEPTH_R + PAD_R * 0.25

    # Drum height
    draw_dim_v(ax, DIM_R, H_DRUM_BOT, H_DRUM_TOP,
          f"{fmt_mm(LT_DRUM_CLEAR_H)} CLEAR WALKING HEIGHT\n(cap to cap)", fs=7, right=False, font=FONT)

    # Drum diameter (horizontal) — placed below top bearing to avoid CL label clash
    draw_dim_h(ax, D_DEPTH_L, D_DEPTH_R, H_DRUM_TOP + 180,
          f"{fmt_dia(DRUM_D)} HOUSING", fs=7, font=FONT)
    # Panel thickness (horizontal) — offset above bearing top
    draw_dim_h(ax, Y0_PL, Y1_PL2, H_BRG_TOP + 295,
          f"{fmt_mm(PT)} PANEL", fs=6.5, font=FONT)

    # (Wall thickness leaders are drawn above with the other layer leaders)

    # Exterior overhang (horizontal) — below floor rail
    draw_dim_h(ax, D_DEPTH_L, Y0_DF, H_FLOOR + 40,
          f"{fmt_mm(Y0_DF - D_DEPTH_L)} PAST THE DOOR FRAME", fs=6, font=FONT)


    # Vertical dimension arrow: container floor → handle bottom
    HANDLE_DIM_X = D_DEPTH_L - 100
    draw_dim_v(ax, HANDLE_DIM_X / 2 + DRUM_D, H_FLOOR, H_HANDLE,
          f"{fmt_mm(H_HANDLE)}\nHANDLE CL", fs=6, right=True, font=FONT)

    k = 3.3
    # ══════════════════════════════════════════════════════════════════════════
    # DETAIL B — Panel bottom light seal (enlarged), section at a CORNER zone (matches the 3D lighttrap +
    # Sheet 16). The corner leaf bottom is at PANEL_FLOOR_GAP_SIDE; below it the FIXED full-width apron base
    # (45° chamfer seat) + the removable PULL-OUT strip close the gap, the strip's top butting the leaf's ply
    # LIP cleat (B1) and carrying the B2 batten. No threshold seal lip.
    # ══════════════════════════════════════════════════════════════════════════
    kB, oxB, oyB = 1.75, 980, 256
    def BX(x): return oxB + kB * x
    def BY(z): return oyB + kB * z
    ZB_T = PANEL_FLOOR_GAP_SIDE + 2 * BRACE_RHS        # detail top (two beam depths above the leaf bottom)
    bx0, bx1 = 656, 1970
    by0, by1 = BY(-28), BY(ZB_T)
    ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0,
                           fc="#FBFBFD", ec=C_DIM, lw=1.0, ls=(0, (5, 3)), zorder=2))
    ax.text((bx0 + bx1) / 2, by1 + 34, "DETAIL B — PANEL BOTTOM SEAL",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text((bx0 + bx1) / 2, by1 + 10,
            f"section through the near corner bay (Yd {fmt_num(HP_CORNER_BAYS[0][1])}–{fmt_num(HP_JAMB_YD_L)})  ·  pull-out apron in place  ·  enlarged ~{kB:.1f}:1",
            ha="center", va="bottom", fontsize=5.8, color=C_DIM, **FONT)
    ax.text(bx0 + 20, by1 - 25, "EXTERIOR", fontsize=6, color="#5060A0", ha="left", va="center", fontweight="bold", **FONT)
    ax.text(BX(PANEL_CORNER_T) + 30, by1 - 25, "INTERIOR", fontsize=6, color="#407040", ha="left", va="center", fontweight="bold", **FONT)

    # floor + hatch below
    ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, BY(0) - by0, fc="#ECECEC", ec="none", hatch="////", lw=0, zorder=19))
    ax.plot([bx0, bx1], [BY(0), BY(0)], color=C_OUT, lw=2.2, zorder=22)
    from tbs_constants import FLOOR_PLATE_T as _SPT
    _B2_TOP = PANEL_FLOOR_GAP_SIDE - APRON_LIP_DROP - APRON_B2_GAP
    _AX0 = PANEL_CORNER_T - APRON_STRIP_T                                   # apron exterior face X
    def bpoly(pts, **kw):
        ax.add_patch(Polygon([(BX(x), BY(z)) for x, z in pts], closed=True, **kw))
    _DFX1 = DOOR_FRAME_X0 + DOOR_FRAME_DEPTH                                 # frame seal-landing face (X−20)
    bpoly([(DOOR_FRAME_X0, 0), (_DFX1, 0), (_DFX1, DOOR_FRAME_FACE), (DOOR_FRAME_X0, DOOR_FRAME_FACE)], fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=21)   # threshold
    bpoly([(0, 0), (PANEL_CORNER_T + 2 * BRACE_RHS, 0), (PANEL_CORNER_T + 2 * BRACE_RHS, _SPT), (0, _SPT)], fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=21)   # floor sub-plate
    bpoly([(_AX0, _SPT), (PANEL_CORNER_T, _SPT), (PANEL_CORNER_T, APRON_BASE_TOP), (_AX0, APRON_BASE_TOP - APRON_CHAM)],
          fc="#C8A56A", ec=C_OUT, lw=1.3, hatch="///", zorder=21)                                       # fixed apron base (45° seat)
    bpoly([(_AX0, APRON_BASE_TOP - APRON_CHAM), (PANEL_CORNER_T, APRON_BASE_TOP), (PANEL_CORNER_T, PANEL_FLOOR_GAP_SIDE), (_AX0, PANEL_FLOOR_GAP_SIDE)],
          fc="#F4D06F", ec=C_OUT, lw=1.4, zorder=22)                                                    # pull-out strip
    bpoly([(_AX0 - APRON_STRIP_T, _B2_TOP - APRON_B2_H), (_AX0, _B2_TOP - APRON_B2_H), (_AX0, _B2_TOP), (_AX0 - APRON_STRIP_T, _B2_TOP)],
          fc="#7FA8C9", ec=C_OUT, lw=1.1, hatch="xxx", zorder=22)                                       # B2 batten (strip)
    bpoly([(_AX0 - APRON_STRIP_T, PANEL_FLOOR_GAP_SIDE - APRON_LIP_DROP), (_AX0, PANEL_FLOOR_GAP_SIDE - APRON_LIP_DROP),
           (_AX0, PANEL_FLOOR_GAP_SIDE), (_AX0 - APRON_STRIP_T, PANEL_FLOOR_GAP_SIDE)], fc="#7FA8C9", ec=C_OUT, lw=1.3, zorder=22)   # lip cleat B1
    _BZ0 = PANEL_FAN_BAND_Z - FAN_B_BAND_H_CUT                              # Fan-B band bottom, on the bottom beam
    bpoly([(0, _BZ0), (PANEL_FAN_PLY_T, _BZ0), (PANEL_FAN_PLY_T, ZB_T), (0, ZB_T)],
          fc=C_WOOD, ec=C_OUT, lw=1.0, zorder=21)                                                       # near bay: Fan-B ply band
    bpoly([(0, PANEL_FLOOR_GAP_SIDE), (BRACE_RHS, PANEL_FLOOR_GAP_SIDE), (BRACE_RHS, PANEL_FLOOR_GAP_SIDE + BRACE_RHS), (0, PANEL_FLOOR_GAP_SIDE + BRACE_RHS)],
          fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=23)                                                      # leaf bottom beam (2×2 RHS)
    ax.plot([BX(_AX0), BX(PANEL_CORNER_T)], [BY(APRON_BASE_TOP - APRON_CHAM), BY(APRON_BASE_TOP)], color=C_GASKT, lw=3, zorder=24)   # EPDM on the chamfer
    # exterior light ray stopped by the strip + lip
    ax.annotate("", xy=(BX(_AX0 - APRON_STRIP_T - 2), BY(_B2_TOP + 2)), xytext=(bx0 + 30, BY(_B2_TOP + 2)),
                arrowprops=dict(arrowstyle="-|>", color="#D08000", lw=1.6), zorder=25)
    ax.text(bx0 + 30, BY(_B2_TOP) - 40, "ext. light\nstopped by the\npull-out strip", fontsize=5.8, color="#A05000", ha="left", va="center", **FONT)
    draw_dim_v(ax, BX(PANEL_CORNER_T + 2 * BRACE_RHS) - 10, BY(0), BY(PANEL_FLOOR_GAP_SIDE), f"{fmt_mm(PANEL_FLOOR_GAP_SIDE)}\ncorner gap", fs=5.8, right=False, perpendicular=True, color=C_DIM, font=FONT)
    LXB = 1283
    for (px, pz), (ty, txt) in [
            ((PANEL_FAN_PLY_T / 2, (_BZ0 + ZB_T) / 2), (ZB_T - 16, f"Fan-B ply band ({fmt_mm(PANEL_FAN_PLY_T)}, bare)\non the beam (Sheet 13)")),
            ((BRACE_RHS / 2, PANEL_FLOOR_GAP_SIDE + BRACE_RHS / 2), (ZB_T - 62, "Leaf bottom beam — 2×2×0.120in RHS\n(corner bay bottom at the step line)")),
            ((_AX0 - APRON_STRIP_T / 2, PANEL_FLOOR_GAP_SIDE - APRON_LIP_DROP / 2), (PANEL_FLOOR_GAP_SIDE - 5, "LIP cleat B1 (ply) — downstand under the\nleaf; the strip top butts it (Sheet 16)")),
            ((_AX0 - APRON_STRIP_T / 2, _B2_TOP - APRON_B2_H / 2), (_B2_TOP - 30, "B2 batten on the strip — door-side span\nlatches bridge B1 ↔ B2 (Sheet 16)")),
            ((PANEL_CORNER_T - APRON_STRIP_T / 2, PANEL_FLOOR_GAP_SIDE - 90), (APRON_BASE_TOP + 40, "PULL-OUT strip (removable) — lifts out\nof the chamfer for the transport swing")),
            ((PANEL_CORNER_T - APRON_STRIP_T / 2, APRON_BASE_TOP / 2), (APRON_BASE_TOP / 2 + 5, "FIXED apron base — 45° chamfer\nseat + EPDM (never moves)")),
            ((DOOR_FRAME_X0 + DOOR_FRAME_DEPTH / 2, DOOR_FRAME_FACE / 2), (DOOR_FRAME_FACE / 2, f"Door-frame threshold (2×1×0.120in RHS,\nX{fmt_num(DOOR_FRAME_X0)}..{fmt_num(DOOR_FRAME_X0 + DOOR_FRAME_DEPTH)}) — no seal lip"))]:
        _leader(ax, BX(px), BY(pz), LXB, BY(ty), txt, color=C_DIM, fs=6.0, ha="left", zorder=24, lw=0.8)

    # ══════════════════════════════════════════════════════════════════════════
    # DETAIL C — Panel top light seal (enlarged), section at a corner zone (matches the 3D lighttrap). The
    # panel top stops behind the container's door header; the ¼×4in header plate bolted to the header's inside face hangs
    # past the panel top, so the EPDM strip on the leaf top rail compresses on it like the vertical edges.
    # ══════════════════════════════════════════════════════════════════════════
    ox2, oy2 = 980, 1935   # raised so Details C / D / B clear each other vertically
    def CX(d): return ox2 + k * d         # depth (mm) → sheet x  (exterior negative)
    def CY(hh): return oy2 + k * hh       # height about the panel-top edge (h=0) → sheet y
    hC = C_HGT - PANEL_Z_TOP              # panel top → ceiling
    cbx0, cbx1 = CX(-98), CX(300)
    cby0, cby1 = CY(-108), CY(hC + 14)
    ax.add_patch(Rectangle((cbx0, cby0), cbx1 - cbx0, cby1 - cby0,
                           fc="#FBFBFD", ec=C_DIM, lw=1.0, ls=(0, (5, 3)), zorder=2))
    ax.text((cbx0 + cbx1) / 2, cby1 + 34, "DETAIL C — PANEL TOP SEAL",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text((cbx0 + cbx1) / 2, cby1 + 10,
            "section at a corner zone  ·  EPDM on the header plate  ·  enlarged ~3.3:1",
            ha="center", va="bottom", fontsize=6.4, color=C_DIM, **FONT)
    ax.text(CX(-90), CY(-95), "EXTERIOR", fontsize=6, color="#5060A0",
            ha="left", va="center", fontweight="bold", **FONT)
    ax.text(CX(290), CY(-104), "INTERIOR", fontsize=6, color="#407040",
            ha="right", va="center", fontweight="bold", **FONT)

    # ceiling + hatch above
    ax.add_patch(Rectangle((cbx0, CY(hC)), cbx1 - cbx0, cby1 - CY(hC),
                           fc="#ECECEC", ec="none", hatch="////", lw=0, zorder=19))
    ax.plot([cbx0, cbx1], [CY(hC), CY(hC)], color=C_OUT, lw=2.2, zorder=22)
    def crect(x0, h0, w, hh, **kw):
        ax.add_patch(Rectangle((CX(x0), CY(h0)), k * w, k * hh, **kw))
    hP, hO, hB = HEADER_PLATE_Z0 - PANEL_Z_TOP, DOOR_OPENING_H - PANEL_Z_TOP, HEADER_PLATE_BOLT_Z - PANEL_Z_TOP             # plate bottom · header underside · bolt line
    crect(-92, hO, DOOR_HEADER_X_MAX + 92, hC - hO, fc="#D9C7A0", ec=C_OUT, lw=1.2, zorder=20)                               # container door header (assumed)
    crect(HEADER_PLATE_X0, hP, HEADER_PLATE_T, HEADER_PLATE_H, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=21)                       # header plate
    xw = -HP_EPDM_GAP + LT_FRAME_WASHER_T
    crect(xw - LT_FRAME_ANCHOR_L, hB - LT_FRAME_ANCHOR_D / 2, LT_FRAME_ANCHOR_L, LT_FRAME_ANCHOR_D, fc="#6E6E78", ec=C_OUT, lw=0.8, zorder=22)
    crect(-HP_EPDM_GAP, hB - LT_FRAME_WASHER_OD / 2, LT_FRAME_WASHER_T, LT_FRAME_WASHER_OD, fc="#B0B0B8", ec=C_OUT, lw=0.6, zorder=22)
    crect(xw, hB - LT_FRAME_ANCHOR_HEAD_S / 2, LT_FRAME_ANCHOR_HEAD_K, LT_FRAME_ANCHOR_HEAD_S, fc="#3A3A42", ec=C_OUT, lw=0.8, zorder=22)
    crect(-HP_EPDM_GAP, -HP_EPDM_W, HP_EPDM_GAP, HP_EPDM_W, fc=C_GASKT, ec=C_OUT, lw=1.0, zorder=24)                           # EPDM strip, compressed
    hb0, hb1 = -108, LT_CAGE_TOP - PANEL_Z_TOP                                                                                  # window bottom · bay top beam top
    crect(0, hb0, BRACE_RHS, hb1 - hb0, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=21)                                                # corner bay top beam (2×2), cut by the window
    hch = HP_CORNER_BAYS[0][4] + HP_UCH_H - PANEL_Z_TOP                                                                         # skin channels' top ends
    for xo in (-HP_UCH_W, BRACE_RHS):
        crect(xo, hb0, HP_UCH_W, hch - hb0, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=21)
    crect(0, -BRACE_RHS, HP_TOP_RAIL_D, BRACE_RHS, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=23)                                    # leaf top rail (2×1 on edge)
    crect(-PANEL_SKIN_T, HP_SLOT_STRIP_Z[0] - PANEL_Z_TOP, PANEL_SKIN_T, HP_SLOT_STRIP_Z[1] - HP_SLOT_STRIP_Z[0], fc=C_PLASTIC, ec=C_OUT, lw=0.9, zorder=24)   # slot strip
    for z in HP_SLOT_STRIP_RIVET_ZS:
        crect(-PANEL_SKIN_T - 1, z - PANEL_Z_TOP - LT_RIVET_D / 2, PANEL_SKIN_T + LT_FRAME_T + 3, LT_RIVET_D, fc="#C9CCD2", ec=C_OUT, lw=0.6, zorder=25)
    ax.annotate("", xy=(CX(HEADER_PLATE_X0 - 2), CY(-HP_EPDM_W / 2)), xytext=(CX(-92), CY(-HP_EPDM_W / 2)),
                arrowprops=dict(arrowstyle="-|>", color="#D08000", lw=1.6), zorder=25)
    ax.plot([CX(HEADER_PLATE_X0)], [CY(-HP_EPDM_W / 2)], marker="x", ms=7, mew=2.2, color="#C02020", zorder=26)
    ax.text(CX(-92), CY(-HP_EPDM_W), "ext. light\nstopped by\nthe plate", fontsize=5.8, color="#A05000", ha="left", va="center", **FONT)
    draw_dim_v(ax, CX(BRACE_RHS + 15), CY(0), CY(hC), fmt_mm(hC), fs=5.8, right=True, color=C_DIM, font=FONT)
    for (px, ph), (th, txt) in [
            ((DOOR_HEADER_X_MAX - 12, hC - 12), (hC - 8, "Container door header (assumed, measure)")),
            ((HEADER_PLATE_X0 + HEADER_PLATE_T, hB + 24), (hC - 29, f"HEADER PLATE — {fmt_in(HEADER_PLATE_T)[:-2]} × {fmt_in(HEADER_PLATE_H)} flat bar,\nZ{fmt_num(HEADER_PLATE_Z0)}–{fmt_num(HEADER_PLATE_Z1)} (Sheet 12 Detail B)")),
            ((xw + LT_FRAME_ANCHOR_HEAD_K, hB - 4), (hB - 12, f"M10×{LT_FRAME_ANCHOR_L} + rivet nut, {HEADER_PLATE_BOLT_N} along the header")),
            ((-HP_EPDM_GAP / 2, -HP_EPDM_W / 2), (-22, f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM,\ncompressed to {fmt_mm(HP_EPDM_GAP)}")),
            ((HP_TOP_RAIL_D / 2, -BRACE_RHS / 2), (-55, "Leaf top rail — 2×1×0.120in RHS on edge (Sheet 8)")),
            ((-1, -58), (-71, "SLOT STRIP — ⅛in HDPE, riveted + sealed (Sheet 6)")),
            ((BRACE_RHS / 2, (hb0 + hb1) / 2), (-88, "Corner bay top beam — 2×2×0.120in RHS; the skins'\n9001K936 channels end just below (Sheet 20)"))]:
        _leader(ax, CX(px), CY(ph), CX(92), CY(th), txt, color=C_DIM, fs=6.0, ha="left", zorder=24, lw=0.8)

    # ══════════════════════════════════════════════════════════════════════════
    # DETAIL D — Vertical CUT seal (plan section at the fixed↔swinging joint, Yd180
    # & Yd2287). The swinging panel's vertical edge butts an EPDM bulb bonded to the
    # fixed strip's edge: the joint seals when shut (camera mode) and opens as the
    # panel swings. Plan section: depth X horizontal, Yd vertical (cut at yr=0).
    # ══════════════════════════════════════════════════════════════════════════
    odx, ody = 1250, 1240   # right border aligned with Details C/B (DDX(60)=1567≈bx1/cbx1);
                            # ody keeps it vertically between Details C (above) and B (below)
    def DDX(x): return odx + k * x          # panel depth (mm) → sheet x (exterior negative)
    def DDY(yr): return ody + k * yr        # Yd about the cut (yr=0) → sheet y
    dbx0, dbx1 = DDX(-180), DDX(220)
    dby0, dby1 = DDY(-64), DDY(60)

    ax.add_patch(Rectangle((dbx0, dby0), dbx1 - dbx0, dby1 - dby0,
                           fc="#FBFBFD", ec=C_DIM, lw=1.0, ls=(0, (5, 3)), zorder=2))
    ax.text((dbx0 + dbx1) / 2, dby1 + 30, "DETAIL D — VERTICAL CUT SEAL",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text((dbx0 + dbx1) / 2, dby1 + 8,
            "plan section at the fixed↔swing joint (Yd180 / Yd2287)  ·  enlarged ~3.3:1",
            ha="center", va="bottom", fontsize=6.4, color=C_DIM, **FONT)
    ax.text(DDX(-110), DDY(48), "EXTERIOR", fontsize=6, color="#5060A0",
            ha="left", va="center", fontweight="bold", **FONT)
    ax.text(DDX(90), DDY(48), "INTERIOR", fontsize=6, color="#407040",
            ha="right", va="center", fontweight="bold", **FONT)
    # fixed strip edge (lower) + EPDM cut bulb (centre) + swinging panel edge (upper)
    _cs = HP_CUT_GAP / 2                     # the fixed edge ends HP_CUT_GAP short of the swinging stile
    _BXD = PANEL_CORNER_T - HP_FIXED_PLY_T
    ax.add_patch(Rectangle((DDX(-45), DDY(-50)), k * _BXD, k * (50 - _cs), fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=22))          # fixed box tube
    ax.add_patch(Rectangle((DDX(-45 + HP_FIXED_BOX_T), DDY(-50)), k * (_BXD - 2 * HP_FIXED_BOX_T), k * (50 - _cs - HP_FIXED_BOX_T),
                           fc=C_HOLLOW, ec=C_OUT, lw=0.6, zorder=22.1))
    ax.add_patch(Rectangle((DDX(-45 + _BXD), DDY(-50)), k * HP_FIXED_PLY_T, k * (50 - _cs), fc="#C8A060", ec=C_OUT,
                           lw=1.3, hatch="\\\\\\", zorder=22))                 # fixed ply
    ax.add_patch(Rectangle((DDX(-45), DDY(_cs)), k * BRACE_RHS, k * (50 - _cs), fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=22))     # free-edge stile (2×2)
    ax.add_patch(Rectangle((DDX(-45 + LT_FRAME_T), DDY(_cs + LT_FRAME_T)), k * (BRACE_RHS - 2 * LT_FRAME_T), k * (50 - _cs - LT_FRAME_T),
                           fc=C_HOLLOW, ec=C_OUT, lw=0.6, zorder=22.1))
    ax.add_patch(Rectangle((DDX(-45), DDY(-_cs)), k * PANEL_CORNER_T, k * HP_CUT_GAP, fc=C_GASKT, ec=C_OUT,
                           lw=1.0, zorder=24))                                  # EPDM cut seal
    ax.plot([DDX(-45), DDX(-45)], [DDY(-52), DDY(52)], color=C_CL, lw=0.8, ls=(0, (6, 4)), zorder=20)
    _leader(ax, DDX(0), DDY(-30), DDX(40), DDY(-40), f"FIXED left box — {fmt_mm(HP_FIXED_BOX_T)} welded tube\n+ {fmt_mm(HP_FIXED_PLY_T)} ply (bolted to the door frame)", color=C_DIM, fs=6.0, ha="left", zorder=24, lw=0.8)
    _leader(ax, DDX(0), DDY(0), DDX(40), DDY(2), f"EPDM cut-seal bulb across the {fmt_mm(HP_CUT_GAP)} running\ngap — bonded to the fixed edge, compressed\nby the shut stile (the stile dips {HP_CUT_DIP:.1f}mm\nin the first degree)", color=C_DIM, fs=6.0, ha="left", zorder=24, lw=0.8)
    _leader(ax, DDX(0), DDY(30), DDX(40), DDY(35), "Free-edge STILE, 2×2×0.120in RHS —\nswings (the joint opens)", color=C_DIM, fs=6.0, ha="left", zorder=24, lw=0.8)

    # ── Title block (portrait sheet — taller box, smaller fonts, clipped) ──────
    title_block(ax, f"SHEET 3 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="DRUM ELEVATION — SECTION A-A: VERTICAL DRUM, WALKING HEIGHT",
                scale_note="EQUAL ASPECT  \u00b7  SCALE 1:20 (APPROX)  \u00b7  ALL DIMS IN mm",
                doc_id="TBS-001 \u00b7 Hinged Light-Trap Panel",
                height=0.05, portrait=True)

    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet3.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet3.png saved")




def sheet4():
    """COMBINED rotation transport + swing-clearance plan (X horizontal)."""
    import matplotlib.patches as mpatches
    from tbs_constants import (PIVOT_X, PIVOT_YD, SWING_LOCK_DEG, PANEL_CUT_YD,
                               FAR_STRIP_YD0, PIVOT_POST_OD)
    RED, GREEN, BLUE = "#C0202A", "#2E8B57", "#1763C8"
    RX, PT_ = RAIL_X_L, PANEL_CENTER_T                     # 260, 120
    HX, HY, LOCK = PIVOT_X, PIVOT_YD, SWING_LOCK_DEG
    CUT, FAR0 = PANEL_CUT_YD, FAR_STRIP_YD0
    cyd = PW / 2                                            # 1181 light-lock Yd center

    def rot(x, y, deg):
        t = np.radians(deg); c, s = np.cos(t), np.sin(t)
        return (HX + (x - HX) * c - (y - HY) * s, HY + (x - HX) * s + (y - HY) * c)

    fig, ax = plt.subplots(figsize=(17, 12))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-980, 2360); ax.set_ylim(-360, 2700)
    ax.set_aspect("equal"); ax.axis("off")

    ax.add_patch(Rectangle((0, 0), 1340, PW, fc="#EEF6EE", ec="none", zorder=0))
    ax.plot([-280, 1340], [0, 0], color=C_OUT, lw=2, zorder=3)
    ax.plot([-280, 1340], [PW, PW], color=C_OUT, lw=2, zorder=3)
    ax.text(-270, -80, "near wall (Yd=0)", fontsize=7.5, color=C_DIM, **FONT)
    ax.text(-270, PW + 35, "far wall (Yd=2362)", fontsize=7.5, color=C_DIM, **FONT)
    ax.plot([0, 0], [0, PW], color=C_CL, lw=1.4, ls=(0, (6, 4)), zorder=3)
    ax.text(10, PW + 95, "door plane X=0", fontsize=8, color=C_CL, **FONT)

    # film-plane LEFT rails (X=260) — REMOVABLE: struck for transport so the swinging
    # cage can transition the X=260 rail plane, then re-seated to datum.
    ax.add_patch(Rectangle((RX - 13, FP_Y_MIN), 26, (FP_Y + 38) - FP_Y_MIN,
                           fc="#C06000", ec=C_OUT, lw=1, ls=(0, (4, 2)), alpha=0.55, zorder=6))
    _leader(ax, RX - 13, 560, -450, 420, f"left rails X={RAIL_X_L}\nREMOVABLE\n(struck for transport —\ndrop-in saddles)",
            color="#8a5a10", fs=6, zorder=12)
    for yy in (FP_Y_MIN, FP_Y):                              # brace-cage beams (run X 150→far)
        ax.add_patch(Rectangle((RX, yy - 17), 1340 - RX, 34, fc=C_STEEL, ec=C_OUT,
                               lw=0.7, alpha=0.85, zorder=5))
    ax.text(1320, FP_Y_MIN - 60, "brace-cage beam →", fontsize=7, color=C_DIM, **FONT, ha="right")
    ax.add_patch(Rectangle((RX - 27, FP_Y_MIN - 27), 54, 54, fc="#5A5A62", ec=C_OUT, lw=1, zorder=7))  # near post
    # the FAR-left film post IS the Ø89 swing pivot
    ax.add_patch(Circle((HX, HY), PIVOT_POST_OD / 2, fc="#5A5AA0", ec=C_OUT, lw=1.2, zorder=9))
    _leader(ax, HX + PIVOT_POST_OD * 0.35, HY + PIVOT_POST_OD * 0.35, HX + 140, PW + 30, "PIVOT POST Ø89 (= film far-left post)",
            color="#5A5AA0", fs=6.5, ha="left", va="bottom", zorder=12)

    ax.add_patch(Rectangle((0, 0), PANEL_CORNER_T, HP_FIXED_BOX_YD1, fc="#C8A060", ec=C_OUT, lw=1.2, zorder=8))   # fixed left box (does NOT swing)
    ax.add_patch(Rectangle((0, HP_FAR_BOX_YD0), HP_FAR_BOX_D, PW - HP_FAR_BOX_YD0, fc="#C8A060", ec=C_OUT, lw=1.2, zorder=8))   # fixed far box (does NOT swing)

    # swinging assembly (panel CUT..FAR0 + bay + drum): CAMERA (deployed) + SWUNG 56°
    def draw_moving(deg, ec, alpha, ls, hatch):
        pts = [rot(0, CUT, deg), rot(PT_, CUT, deg), rot(PT_, FAR0, deg), rot(0, FAR0, deg)]
        ax.add_patch(mpatches.Polygon(pts, closed=True, fc=C_ALUM, ec=ec, lw=1.4, ls=ls, alpha=alpha, zorder=9))
        bpts = [rot(BAY_FRONT_X, PANEL_CORNER_YD_L, deg), rot(0, PANEL_CORNER_YD_L, deg),
                rot(0, PANEL_CORNER_YD_R, deg), rot(BAY_FRONT_X, PANEL_CORNER_YD_R, deg)]
        ax.add_patch(mpatches.Polygon(bpts, closed=True, fc="#C8D8E8", ec=ec, lw=1.2, ls=ls,
                                       alpha=alpha * 0.9, zorder=9, hatch=hatch))
        dctr = rot(LT_DRUM_CX, cyd, deg)
        ax.add_patch(Circle(dctr, DRUM_R, fc=C_ALUM, ec=ec, lw=1.0, alpha=alpha * 0.5, ls=ls, zorder=9))
        return dctr
    draw_moving(0, "#7a5a20", 0.55, "-", "////")
    ax.text(BAY_FRONT_X / 2, -100, "CAMERA\n(deployed)", fontsize=7.5, color=C_DIM, **FONT, ha="center", va="top")
    d1 = draw_moving(LOCK, BLUE, 0.30, (0, (5, 3)), None)
    ax.text(d1[0], d1[1], f"SWUNG {int(LOCK)}°\n(door clears +{fmt_mm(SWUNG_DOOR_CLEARANCE_MM)})", fontsize=7, color=BLUE, **FONT,
            ha="center", va="center", fontweight="bold", zorder=15)
    arc = [rot(0, CUT, dd) for dd in np.linspace(0, LOCK, 36)]
    ax.plot([p[0] for p in arc], [p[1] for p in arc], color=BLUE, lw=1.3, ls=(0, (4, 2)), zorder=11)

    # numbered markers
    def mark(x, y, n, col=BLUE):
        ax.add_patch(Circle((x, y), 58, fc="white", ec=col, lw=2.2, zorder=14))
        ax.text(x, y, str(n), fontsize=12, color=col, **FONT, fontweight="bold",
                ha="center", va="center", zorder=15)
    mark(RX, 430, 1); mark(RX, 1940, 1)       # left rails struck so the cage transitions
    mark(40, cyd, 2)                          # swing clears the door plane (SWUNG_DOOR_CLEARANCE_MM)

    ax.text(-280, 2640, "SWING CLEARANCE vs FILM-PLANE LEFT MECHANISM  (plan, looking down)",
            fontsize=13, fontweight="bold", color=C_OUT, **FONT)
    notes = [
        "ROTATION TRANSPORT:",
        "The panel + drum SWING ~56° about the vertical pivot (the film far-left post), pulling the punch-out bay "
        f"inboard of the door plane so the cargo doors close (clears the closed doors' inner face by +{fmt_mm(SWUNG_DOOR_CLEARANCE_MM)} and the nearest fixed part, the door frame's header plate, by {fmt_mm(SWUNG_HEADER_CLEARANCE_MM)}).",
        "",
        f"1. The swinging cage transitions the X={RAIL_X_L} rail plane, so the two LEFT film rails (TL+BL) are "
        "REMOVABLE — lifted out (drop-in saddles) for the swing, re-seated to datum after. The far-left film post IS the Ø89 pivot.",
        "",
        f"2. The swing clears the door-end walkway brackets at Z (cage underside Z{LT_CAGE_BOT} over the Z{WALKWAY_H - WALKWAY_GRATE_T} "
        "bracket tops); the left walkway + door-end near-deck section lift out.",
        "",
        "OPERATING:  full symmetric film-plane travel is restored.",
        "",
        "TEARDOWN:  strike the left rails → lift the left walkway + near-deck section → unlatch → swing 56° "
        "→ engage top+bottom wall stays → close doors.",
    ]
    # Standard bordered notes block, raised into the upper-right so it clears the swung
    # panel's near-end (which sweeps to ~X1824/Yd964) — rule 35: never sit text on geometry.
    draw_notes(ax, notes, 1425, 2500, spacing=34, fs=6.5, width=985, font=FONT)

    title_block(ax, f"SHEET 4 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="ROTATING TRANSPORT + SWING CLEARANCE vs FILM-PLANE LEFT MECHANISM (PLAN)",
                scale_note="PLAN VIEW · NOT TO SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet4.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet4.png saved")

def sheet5():
    """Sheet 5 — interior pull-handle mounting detail. The off-the-shelf McMaster 1871A65 round pull handle (the SAME
    part as the interior drum handle) as McMaster draws it: a bent Ø½in rod with a flat end tab each end, each tab
    screwed with 2× M6 into RIVNUTS set in the near wall of the 2×2×0.120in steel jamb — the load reacts into the
    STEEL, not the HDPE skin. View A: vertical section along the jamb; View B: the jamb face from the interior."""
    from tbs_constants import (HP_PULL_HANDLE_HOLE_SPAN, HP_PULL_HANDLE_HOLE_PITCH, HP_PULL_HANDLE_FOOT_T, HP_PULL_HANDLE_FOOT_H,
                               HP_PULL_HANDLE_FOOT_W, HP_PULL_HANDLE_SCREW_L, HP_RIVNUT_FLANGE_T, HP_RIVNUT_DRILL_D)
    L, SO, D = HP_PULL_HANDLE_L, HP_PULL_HANDLE_STANDOFF, HP_PULL_HANDLE_BAR_D
    RHS, SK, WT = BRACE_RHS, PANEL_SKIN_T, LT_FRAME_T
    ZE, ZB = L / 2 + 30, -L / 2 - 62                      # jamb drawn to these Z, then broken
    fig, ax = plt.subplots(figsize=(13, 12))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-318, 498); ax.set_ylim(-470, 270)

    ax.text(85, 255, "INTERIOR PULL HANDLE — McMaster 1871A65, AS BOUGHT", ha="center",
            fontsize=12, fontweight="bold", color=C_OUT, **FONT)
    ax.text(85, 240, "off-the-shelf · the same handle as the interior drum handle · no fabrication — 4 rivnuts in the jamb",
            ha="center", fontsize=8, color=C_DIM, **FONT)

    # ═══ VIEW A — vertical section along the near center-zone jamb (X out of the face → right, Z up) ═══
    ax.text(-20, 214, "VIEW A — SECTION ALONG THE JAMB", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    x0 = -SK - RHS                                       # jamb exterior-side face
    for xa in (x0, -SK - WT):                            # the two cut walls of the 2×2 RHS
        ax.add_patch(Rectangle((xa, ZB), WT, ZE - ZB, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="////", zorder=3))
    ax.add_patch(Rectangle((-SK, ZB), SK, ZE - ZB, fc=C_PLASTIC, ec=C_OUT, lw=0.8, zorder=4))
    for zb in (ZB, ZE):
        ax.plot([x0 - 8, x0 + RHS * 0.4, x0 + RHS * 0.55, 8], [zb, zb + 6, zb - 6, zb], color=C_OUT, lw=1.0, zorder=5)
    tbs_drawing.pull_handle_1871a65(ax, lambda u, w: (u, w), view="side", behind=SK)
    _leader(ax, x0 + RHS / 2, ZB + 30, -150, ZB + 10, f"near center-zone JAMB\n{fmt_tube(RHS, RHS, WT)}\nsteel RHS (hollow)", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, -SK / 2, -60, -150, -95, f"{fmt_stock(SK)} HDPE interior skin", color=C_OUT, fs=6.2, ha="right")
    hz = L / 2 - (L - HP_PULL_HANDLE_HOLE_SPAN) / 2
    _leader(ax, -SK - 8, hz, -150, hz + 40, "M6 RIVNUT (0.7–4.2mm grip)\n(set in the RHS wall from outside,\nbefore the skin goes on)", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, HP_PULL_HANDLE_FOOT_T + 4, hz - HP_PULL_HANDLE_HOLE_PITCH, 90, hz + 40,
            f"M6 × {fmt_mm(HP_PULL_HANDLE_SCREW_L)} hex, 18-8\n2 per tab = 4 per handle", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, SO - D / 2, -20, 72, 25, "McMaster 1871A65\nØ½in steel rod, bent,\nflat end tabs — matte black", color=C_OUT, fs=6.4, ha="left", font=FONT_B)
    draw_dim_v(ax, 262, -L / 2, L / 2, f"{fmt_stock(L)} overall (scaled)", fs=6.2, font=FONT, right=True)
    draw_dim_v(ax, 232, -HP_PULL_HANDLE_HOLE_SPAN / 2, HP_PULL_HANDLE_HOLE_SPAN / 2, f"{fmt_stock(HP_PULL_HANDLE_HOLE_SPAN)} outer holes", fs=6.2, font=FONT, right=True, lbl_bg=True)
    draw_dim_v(ax, 86, hz - HP_PULL_HANDLE_HOLE_PITCH, hz, fmt_stock(HP_PULL_HANDLE_HOLE_PITCH), fs=6.0, font=FONT, right=True, lbl_bg=True)
    draw_dim_h(ax, 0, SO, -L / 2 - 22, "", fs=6.2, font=FONT, above=False)
    ax.text(SO + 6, -L / 2 - 22, f"{fmt_stock(SO)} off the face", ha="left", va="center", fontsize=6.2, color=C_DIM, **FONT)
    _leader(ax, HP_PULL_HANDLE_FOOT_T, L / 2 - HP_PULL_HANDLE_FOOT_H + 6, 60, 100, f"flat end tab {HP_PULL_HANDLE_FOOT_T / 25.4:.2f}in ({fmt_mm(HP_PULL_HANDLE_FOOT_T)}) thick", color=C_OUT, fs=6.0, ha="left")
    for w in (hz, hz - HP_PULL_HANDLE_HOLE_PITCH):
        ax.plot([12, 86], [w, w], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)

    # ═══ VIEW B — the jamb face from the interior (Yd across, Z up) ═══
    bx = 335
    ax.text(bx, 214, "VIEW B — FROM THE INTERIOR", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle((bx - RHS / 2, ZB), RHS, ZE - ZB, fc=C_PLASTIC, ec=C_OUT, lw=0.8, alpha=0.6, zorder=3))
    for xb in (bx - RHS / 2, bx + RHS / 2):
        ax.plot([xb, xb], [ZB, ZE], color=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=4)
    tbs_drawing.pull_handle_1871a65(ax, lambda v, w: (bx + v, w), view="face")
    draw_dim_h(ax, bx - RHS / 2, bx + RHS / 2, ZB - 14, f"{fmt_stock(RHS)} jamb", fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, bx - HP_PULL_HANDLE_FOOT_W / 2, bx + HP_PULL_HANDLE_FOOT_W / 2, L / 2 + 36, f"{fmt_mm(HP_PULL_HANDLE_FOOT_W)} tab (scaled)", fs=6.0, font=FONT)
    _leader(ax, bx + 4, hz, bx + 60, hz - 40, "4× screw heads on\nthe two flat tabs —\ncentered on the jamb", color=C_OUT, fs=6.2, ha="left")

    draw_notes(ax, [
        "PULL HANDLE — FIT + LOAD PATH",
        f"1. Bought, not made: McMaster 1871A65 (unthreaded-through-hole-mount round pull handle) — the same part as the drum handle (Light-Trap Sheet 11). The 12.13in hole span, 1.00in pitch, 0.27in tab and 2.06in height are from the McMaster drawing; the overall length and tab width are scaled from it — confirm at receipt.",
        f"2. Set 4× M6×1.0 twist-resistant steel rivnuts (0.7–4.2mm grip) in the jamb's interior RHS wall ({fmt_dia(HP_RIVNUT_DRILL_D)} drill) at the handle's hole pattern BEFORE the {fmt_stock(SK)} skin goes on; drill the skin clear of each rivnut flange.",
        f"3. Screw the handle on with 4× M6 × {fmt_mm(HP_PULL_HANDLE_SCREW_L)} pan-head screws (ISO 4017 hex head, 18-8 — the spray/electrical pack) ({fmt_mm(round(HP_PULL_HANDLE_SCREW_L - HP_PULL_HANDLE_FOOT_T - SK - HP_RIVNUT_FLANGE_T))} of thread in each rivnut). The pull load goes tab → screws → rivnuts → the STEEL jamb, never the HDPE skin.",
        "4. Matte black keeps the interior optically dead (stray-light control for the pinhole).",
    ], -300, -300, spacing=10, fs=6.6, title_fs=7.4, color=C_OUT, title_color=C_OUT, width=780, wrap=172,
       border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 5 OF {HP_SHEETS}", drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="INTERIOR PULL HANDLE — McMASTER 1871A65 ON THE JAMB (SECTION + FACE VIEW)",
                scale_note="1:1 · ALL DIMS IN mm (inch stock inch-first)",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet5.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet5.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 6  —  HDPE Surround: Flat-Pattern Cut Sheets
#   The center-zone / B2-punch-out-bay HDPE surround (1/8" black HDPE, US Plastics
#   46684) developed flat for cutting. Six pieces: the two center-zone panel-face
#   skins (with the personnel light-lock opening), the two bay Yd side walls, and
#   the upper + lower floor caps (with the Ø800 housing seat). Every blank is
#   dimensioned off the panel/bay/drum constants, so the set tracks the housing Ø.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet6():
    from tbs_constants import (HP_SLOT_STRIP_YDS, HP_SLOT_STRIP_Z, HP_SLOT_STRIP_CAP_Z, HP_SLOT_STRIP_RIVET_ZS, HP_SLOT_STRIP_NOTCH, HP_SLOT_STRIP_NUDGE, hp_slot_strip_low_rivets, HP_SLOT_STRIP_GAP, LT_CAGE_TOP_CLR, hp_slot_strip_rivets, HP_SLOT_STRIP_SLOT_L, HP_FACE_SKIN_EXT_YD, HP_FACE_SKIN_EXT_Z1, HP_FACE_SKIN_NOTCH, HP_FACE_SKIN_INT_YD, HP_FACE_OPEN_W,
                               HP_FACE_OPEN_Z, BAY_CAP_W, HP_FACE_SKIN_INT_RIVETS, HP_FACE_SKIN_INT_RIVET_N, HP_FACE_SKIN_INT_RIVET_P, HP_FACE_SKIN_INT_RIVET_YDS, HP_FACE_SKIN_INT_RIVET_ZS,
                               HP_FACE_SKIN_TOP_RIVET_N, HP_FACE_SKIN_TOP_RIVET_P, HP_FACE_SKIN_TOP_RIVET_YDS, HP_FACE_SKIN_TOP_RIVET_Z)
    W_CTR   = PANEL_CENTER_W               # layout column width
    H_PANEL = PANEL_Z_TOP - PANEL_FLOOR_GAP   # interior face-skin height (Z217–2300)
    H_BAY   = LT_CAGE_TOP - LT_CAGE_BOT       # bay side-wall height (cage bottom → cage top; the caps close top + bottom)
    BAY_D   = BAY_BACK_X - BAY_FRONT_X      # 890 — bay depth (panel plane .. exterior face)
    R_HOUS  = DRUM_R                       # 400 — Ø800 housing seat radius
    RIV_P   = LT_RIVET_PITCH               # 60 — blind-rivet pitch
    OPEN_W  = HP_FACE_OPEN_W               # 80° passage chord

    fig, ax = plt.subplots(figsize=(21, 15))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")

    # ── piece-drawing helpers ────────────────────────────────────────────────
    def rivet_edge(x0, y0, w, h, edge, holes=True, inset=24):
        """Blind-rivet lap line on one edge (bronze). holes=True draws the pattern;
        else a dashed 'typ' line. Rivet Ø drawn ~7mm (exaggerated) — true Ø is RIV_H."""
        if edge in ("L", "R"):
            xr = x0 + inset if edge == "L" else x0 + w - inset
            pts = [y0 + 70 + i * RIV_P for i in range(int((h - 140) // RIV_P) + 1)]
            ax.plot([xr, xr], [pts[0], pts[-1]], color="#A8763A",
                    lw=0.6, ls=(0, (4, 3)), zorder=6)
            if holes:
                for yy in pts:
                    ax.add_patch(Circle((xr, yy), 7, fc="none", ec="#A8763A", lw=0.8, zorder=7))
        else:
            yr = y0 + inset if edge == "B" else y0 + h - inset
            pts = [x0 + 70 + i * RIV_P for i in range(int((w - 140) // RIV_P) + 1)]
            ax.plot([pts[0], pts[-1]], [yr, yr], color="#A8763A",
                    lw=0.6, ls=(0, (4, 3)), zorder=6)
            if holes:
                for xx in pts:
                    ax.add_patch(Circle((xx, yr), 7, fc="none", ec="#A8763A", lw=0.8, zorder=7))

    def blank(x0, y0, w, h):
        ax.add_patch(Rectangle((x0, y0), w, h, fc=C_PLASTIC, ec=C_OUT, lw=1.5, zorder=3))

    def piece_title(x0, y0, w, ytop, title, sub=""):
        """Title + material sub placed near the TOP of a piece (clear of a central opening)."""
        ax.text(x0 + w / 2, ytop, title, ha="center", va="center",
                fontsize=8.5, fontweight="bold", color=C_OUT, **FONT, zorder=8)
        if sub:
            ax.text(x0 + w / 2, ytop - 95, sub, ha="center", va="center",
                    fontsize=6.6, color=C_DIM, **FONT, zorder=8)

    # ── layout (mm canvas; equal aspect) ─────────────────────────────────────
    GAP = 430
    yA  = 0                                 # tall row (face skins + bay walls)
    yB  = -(BAY_D + 620)                     # caps row

    xS1 = 0                                  # exterior face skin
    xS2 = xS1 + W_CTR + GAP                   # interior face skin
    xW1 = xS2 + W_CTR + GAP                   # bay near wall
    xW2 = xW1 + BAY_D + GAP                   # bay far wall
    xC1 = 0                                  # upper floor cap
    xC2 = xC1 + W_CTR + GAP                    # lower floor cap

    # 1-2 · center-zone face skins (exterior + interior) with the personnel opening
    for i, (x0, face, (s0, s1), h, n) in enumerate([(xS1, "EXTERIOR", HP_FACE_SKIN_EXT_YD, HP_FACE_SKIN_EXT_Z1 - PANEL_FLOOR_GAP, HP_FACE_SKIN_NOTCH),
                                                   (xS2, "INTERIOR", HP_FACE_SKIN_INT_YD, H_PANEL, 0)]):
        w = s1 - s0
        ax.add_patch(Polygon([(x0, yA), (x0 + w, yA), (x0 + w, yA + h - n), (x0 + w - n, yA + h - n), (x0 + w - n, yA + h),
                              (x0 + n, yA + h), (x0 + n, yA + h - n), (x0, yA + h - n)], closed=True, fc=C_PLASTIC, ec=C_OUT, lw=1.5, zorder=3))
        piece_title(x0, yA, w, yA + H_PANEL - 150, f"{face} FACE SKIN", "1/8\" HDPE · center zone")
        # personnel light-lock opening — centered, trimmed to the housing at assembly
        ox = x0 + (w - OPEN_W) / 2
        oy0, oy1 = (yA + z - PANEL_FLOOR_GAP for z in HP_FACE_OPEN_Z)
        ax.add_patch(Rectangle((ox, oy0), OPEN_W, oy1 - oy0, fc=BG,
                               ec=C_OUT, lw=1.1, ls=(0, (6, 3)), zorder=4))
        ax.text(x0 + w / 2, (oy0 + oy1) / 2,
                "PERSONNEL OPENING\n(trim to housing\n— Sheet 2 / 7)",
                ha="center", va="center", fontsize=6.6, color=C_DIM, **FONT, zorder=5)
        draw_dim_h(ax, ox, ox + OPEN_W, oy1 + 70, f"{fmt_mm(OPEN_W)} personnel opening", fs=6.2, font=FONT)
        ax.text(x0 + w / 2, oy1 + 128, f"≥ drum 80° passage (~{fmt_mm(LT_PASSAGE_W)}, §3.1) — operator fits", ha="center", fontsize=5.8, color=C_DIM, **FONT, zorder=6)
        # size + locate the cutout: height (dim_v) beside it, bottom margin, and left edge offset
        opening_h = oy1 - oy0
        left_margin = (w - OPEN_W) / 2
        draw_dim_v(ax, ox + OPEN_W + 55, oy0, oy1, f"{fmt_mm(opening_h)} opening ht", fs=6.0, font=FONT, right=True)
        draw_dim_v(ax, ox + OPEN_W + 150, yA, oy0, f"{fmt_mm(oy0 - yA)} btm margin", fs=6.0, font=FONT, right=True)
        draw_dim_h(ax, x0, ox, oy0 - 70, f"{fmt_mm(left_margin)}", fs=6.0, font=FONT)
        if n:
            for e in ("L", "R"):
                rivet_edge(x0, yA, w, h - n, e, inset=DRUM_CAGE_YD_L + 8 - s0)
            draw_dim_h(ax, x0, x0 + n, yA + h + 45, fmt_mm(n), fs=6.0, font=FONT)
            draw_dim_v(ax, x0 + w + 45, yA + h - n, yA + h, f"{fmt_mm(n)} notch", fs=6.0, font=FONT, right=True)
        else:
            zs, zr = HP_FACE_SKIN_INT_RIVET_ZS, HP_FACE_SKIN_TOP_RIVET_Z
            for y, z in [(y, z) for y in HP_FACE_SKIN_INT_RIVET_YDS for z in zs] + [(y, zr) for y in HP_FACE_SKIN_TOP_RIVET_YDS]:
                ax.add_patch(Circle((x0 + y - s0, yA + z - PANEL_FLOOR_GAP), 7, fc="none", ec="#A8763A", lw=0.8, zorder=7))
            draw_dim_v(ax, x0 + w + 45, yA, yA + zs[0] - PANEL_FLOOR_GAP, fmt_mm(zs[0] - PANEL_FLOOR_GAP), fs=6.0, font=FONT, right=True)
            draw_dim_v(ax, x0 + w + 45, yA + zr - PANEL_FLOOR_GAP, yA + h, fmt_mm(round(PANEL_Z_TOP - zr, 1)), fs=6.0, font=FONT, right=True)
            draw_dim_h(ax, x0, x0 + HP_FACE_SKIN_INT_RIVET_YDS[0] - s0, yA + h + 45, fmt_mm(round(HP_FACE_SKIN_INT_RIVET_YDS[0] - s0, 1)), fs=6.0, font=FONT)
            ax.text(x0 + w / 2, yA - 175, f"2× {len(zs)} rivets @ {fmt_mm(HP_FACE_SKIN_INT_RIVET_P)} into the jambs · {HP_FACE_SKIN_TOP_RIVET_N} @ {fmt_mm(HP_FACE_SKIN_TOP_RIVET_P)} into the cage's back rail",
                    ha="center", fontsize=5.8, color="#A8763A", **FONT)
        draw_dim_v(ax, x0 - 60, yA, yA + h, f"{fmt_mm(h)}", fs=6.5, font=FONT)
        draw_dim_h(ax, x0, x0 + w, yA - 70, f"{fmt_mm(w)}", fs=6.5, font=FONT)

    # 3-4 · bay Yd side walls (near + far) — flat rectangles, lap to frame + caps
    for x0, side in [(xW1, "NEAR"), (xW2, "FAR")]:
        blank(x0, yA, BAY_D, H_BAY)
        piece_title(x0, yA, BAY_D, yA + H_BAY / 2, f"BAY {side}\nYd WALL", "1/8\" HDPE · punch-out bay")
        rivet_edge(x0, yA, BAY_D, H_BAY, "L", holes=False, inset=LT_BAY_EDGE_RIVET_IN)
        draw_dim_h(ax, x0, x0 + LT_BAY_EDGE_RIVET_IN, yA + H_BAY + 60, f"{fmt_stock(LT_BAY_EDGE_RIVET_IN)}", fs=6.0, font=FONT)
        ax.text(x0 + LT_BAY_EDGE_RIVET_IN + 30, yA + H_BAY - 120, "MOUTH EDGE — rivet\nthrough the edge angle\nand the post", ha="left", va="top",
                fontsize=5.8, color="#A8763A", **FONT, zorder=8)
        draw_dim_h(ax, x0, x0 + BAY_D, yA - 70, f"{fmt_mm(BAY_D)} (bay depth)", fs=6.5, font=FONT)
        draw_dim_v(ax, x0 - 60, yA, yA + H_BAY, f"{fmt_mm(H_BAY)}", fs=6.5, font=FONT)

    # 5-6 · upper + lower floor/roof caps — PLAIN plates (no cut-out); rivet to the frame perimeter,
    # skin edge butts + caulk (join → Sheet 7 Detail A)
    for x0, cap in [(xC1, "UPPER (ROOF)"), (xC2, "LOWER (FLOOR)")]:
        blank(x0, yB, BAY_CAP_W, BAY_D)
        piece_title(x0, yB, BAY_CAP_W, yB + BAY_D - 70, f"{cap} CAP", "1/8\" HDPE · plain plate")
        # drum footprint shown as a light reference only (NOT a cut — the skin butts the cap underside)
        ccx = x0 + BAY_CAP_W / 2                        # the drum axis is on the cage's center
        ccy = yB + (LT_DRUM_CX - BAY_FRONT_X)           # drum depth center from the bay-front edge (=470mm) — single-sourced off DRUM_CX
        ax.add_patch(Circle((ccx, ccy), R_HOUS, fc="none", ec=C_DIM, lw=0.7, ls=(0, (2, 4)), zorder=4))
        ax.text(ccx, ccy, "NO CUT-OUT\nhousing skin butts\nthe cap underside\n(caulk seal)", ha="center", va="center",
                fontsize=6.4, color=C_DIM, **FONT, zorder=6)
        rivet_edge(x0, yB, BAY_CAP_W, BAY_D, "B", holes=False)
        draw_dim_h(ax, x0, x0 + BAY_CAP_W, yB - 60, f"{fmt_mm(round(BAY_CAP_W, 1))}", fs=6.5, font=FONT)
        draw_dim_v(ax, x0 - 55, yB, yB + BAY_D, f"{fmt_mm(BAY_D)}", fs=6.5, font=FONT, right=False)

    # 7-9 · slot strip under the leaf top rail — three pieces, exterior face
    xs, ys = 0, -410
    for i, (nm, (p0, p1)) in enumerate(zip(("NEAR", "CENTER", "FAR"), HP_SLOT_STRIP_YDS)):
        zb, rows = (HP_SLOT_STRIP_CAP_Z, HP_SLOT_STRIP_RIVET_ZS[1:]) if i == 1 else (HP_SLOT_STRIP_Z[0], HP_SLOT_STRIP_RIVET_ZS)
        h, sta = HP_SLOT_STRIP_Z[1] - zb, hp_slot_strip_rivets(p0, p1)
        blank(xs, ys, p1 - p0, h)
        if i == 0:
            a, b, up = HP_SLOT_STRIP_NOTCH
            ax.add_patch(Rectangle((xs + a - p0, ys - 2), b - a, up + 2, fc=BG, ec="none", zorder=4))
            ax.plot([xs + v - p0 for v in (a, a, b, b)], [ys, ys + up, ys + up, ys], color=C_OUT, lw=1.2, zorder=5)
            _leader(ax, xs + b - p0, ys + up, xs + p1 - p0 + 24, ys - 112, f"notch {fmt_num(b - a)} × {fmt_mm(up)}\n(transport eye)", fs=5.4, font=FONT, ha="left")
            draw_dim_h(ax, xs, xs + a - p0, ys - 36, fmt_mm(round(a - p0, 1)), fs=5.4, font=FONT, above=False)
        for z in rows:
            for y in sta if z == HP_SLOT_STRIP_RIVET_ZS[1] else hp_slot_strip_low_rivets(p0, p1):
                ax.add_patch(Circle((xs + y - p0, ys + z - zb), 5, fc="none", ec="#A8763A", lw=0.8, zorder=7))
        draw_dim_h(ax, xs, xs + p1 - p0, ys - 78, fmt_mm(round(p1 - p0, 1)), fs=6.0, font=FONT)
        draw_dim_v(ax, xs - 40, ys, ys + h, fmt_mm(round(h, 1)), fs=6.0, font=FONT)
        ax.text(xs + (p1 - p0) / 2, ys + 185, f"SLOT STRIP, {nm}", ha="center", fontsize=7.2, fontweight="bold", color=C_OUT, **FONT)
        ax.text(xs + (p1 - p0) / 2, ys + 145, f"{len(sta)} rivets a row @ {fmt_mm(round(sta[1] - sta[0], 1))}, {len(rows)} row{'s' if len(rows) > 1 else ''}", ha="center", fontsize=5.8, color="#A8763A", **FONT)
        xs += p1 - p0 + 330

    # ── scale bar (500mm) ────────────────────────────────────────────────────
    sbx, sby = xW2 + BAY_D - 500, yB + 40
    ax.plot([sbx, sbx + 500], [sby, sby], color=C_OUT, lw=2.2, zorder=9)
    for xt in (sbx, sbx + 250, sbx + 500):
        ax.plot([xt, xt], [sby, sby + 45], color=C_OUT, lw=1.2, zorder=9)
    ax.text(sbx + 250, sby - 70, "0        250       500 mm", ha="center", fontsize=6.5, color=C_OUT, **FONT)

    # ── materials / fabrication notes ────────────────────────────────────────
    notes = [
        "HDPE SURROUND — FABRICATION NOTES",
        f"1. Material: {fmt_in(PANEL_SKIN_T)} black UV-HDPE sheet — US Plastics 46684; interior face flat-black.",
        "2. 9 pieces: 2 center-zone face skins · 2 bay Yd side walls · upper + lower floor/roof caps · 3 slot-strip pieces (from offcuts).",
        "3. Bay = 4-wall corner-welded box (extrusion-welded seams); caps close the top + bottom.",
        f"4. Side walls + caps stop at the panel plane ({fmt_mm(BAY_D)} deep): each side wall's back edge butts its center-zone jamb (SHEET 8) with a DP8010 bead.",
        f"5. Rivet each wall/skin lap to the drum CAGE posts/rails (welded into the panel frame) — FRONT + SIDE faces — with 1/8\" 18-8 SS blind rivets @ {fmt_mm(RIV_P)} (drill {fmt_dia(LT_RIVET_HOLE)}). Cage/rivet lap detail → SHEET 7. Each bay wall's MOUTH edge rivets through the 1 × 1 × 1/8in edge-angle upstand and the cage post's side wall, {fmt_stock(LT_BAY_EDGE_RIVET_IN)} in (angle + HDPE + wall = {LT_BAY_EDGE_L_T + BAY_WALL_T + LT_FRAME_T:.1f}mm, the longer 97525A435); the angle's post leg rivets to the post's front face on the same stations (Sheet 2).",
        f"6. Caps are PLAIN plates (no cut-out): they sit on the OUTSIDE of the top/bottom frame beams and blind-rivet to them; the housing outer skin's top/bottom edge butts the cap underside + a caulk bead seals it (Detail A, SHEET 7). The caps are riveted, not extrusion-welded; no neoprene. At the two open front corner posts the first rivet of each row stands {fmt_mm(40 + BAY_CAP_RIVET_SHIFT)} from the corner, on the rail, not over the post.",
        "7. Personnel opening trimmed to the housing at assembly — align to SHEET 2 (plan).",
        f"8. Exterior face skin: between the bay walls and under the roof cap, 1mm clear all round, flat on the cage's back posts; both top corners notched for the cage's side rails. Interior face skin: flat on the frame, 1mm clear of the corner-skin channels. {HP_FACE_SKIN_INT_RIVETS} rivets as note 5: {HP_FACE_SKIN_INT_RIVET_N} down each jamb @ {fmt_mm(HP_FACE_SKIN_INT_RIVET_P)}, {HP_FACE_SKIN_TOP_RIVET_N} into the cage's back top rail @ {fmt_mm(HP_FACE_SKIN_TOP_RIVET_P)} (Z{fmt_num(HP_FACE_SKIN_TOP_RIVET_Z)}; the leaf top rail stands behind). One unbroken DP8010 bead up both jambs and across the back posts and rail. Press the skin to the rail while they set. Fit it before the pull handle.",
    ]
    notes.append(f"9. Slot strip: on the exterior face over the {LT_CAGE_TOP_CLR}mm slot under the leaf top rail, stile to stile, below the top EPDM. Rivets as note 5: top row Z{fmt_num(HP_SLOT_STRIP_RIVET_ZS[1])} into the rail, lower row Z{fmt_num(HP_SLOT_STRIP_RIVET_ZS[0])} into the corner beams. "
                 f"Middle hole of each row {fmt_dia(LT_RIVET_HOLE)}, the others slots {HP_SLOT_STRIP_SLOT_L}mm long. Bed on black silicone, not DP8010 (the strip slides on its slots); the same bead along the roof cap and in the {HP_SLOT_STRIP_GAP}mm joints over the jambs. The near piece's lower edge is notched {fmt_mm(HP_SLOT_STRIP_NOTCH[1] - HP_SLOT_STRIP_NOTCH[0])} × {fmt_mm(HP_SLOT_STRIP_NOTCH[2])} round the transport eye, and the beam rivet beside the notch sits {fmt_mm(HP_SLOT_STRIP_NUDGE)} further along.")
    draw_notes(ax, notes, xW1, yB + BAY_D, spacing=34, fs=6.5, title_fs=7.0,
               color=C_OUT, title_color=C_OUT, width=2400, wrap=110,
               border_color=C_DIM, font=FONT)

    ax.text((xS1 + xW2 + BAY_D) / 2, yA + H_PANEL + 140,
            "HDPE SURROUND — FLAT-PATTERN CUT SHEETS  (developed flat; not the assembled bay)",
            ha="center", fontsize=11, fontweight="bold", color=C_OUT, **FONT)

    ax.set_xlim(-260, xW2 + BAY_D + 260)
    ax.set_ylim(yB - 320, yA + H_PANEL + 300)

    title_block(ax, f"SHEET 6 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="HDPE SURROUND — FLAT-PATTERN CUT SHEETS (9 PIECES)",
                scale_note="DRAWN TO SCALE (isotropic) · SCALE OFF THE 500mm BAR · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet6.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet6.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 7  —  HDPE Surround: Housing Join + Frame Rivet Details
#   Two enlarged sections (thickness exaggerated for clarity):
#     Detail A — upper/lower cap → frame + housing OUTER SKIN join: the caps are PLAIN plates
#                riveted to the OUTSIDE of the top/bottom frame beams; the housing skin extends
#                to the beam outer face and its edge BUTTS the cap underside (caulk seal, no weld).
#     Detail B — surround skin/wall → drum-CAGE post (welded into the panel frame) blind-rivet lap.
#   Housing cut geometry single-sourced with light-trap Sheet 2 (LT_HOUSING_T).
# ═══════════════════════════════════════════════════════════════════════════════
def _blind_rivet(ax, cx, cz, ang, grip, d=12):
    """SS blind rivet in section — low-profile factory head at +axis, set (upset) head
    at −axis; `ang` = axis direction (deg), `grip` = joint stack. (Compact local glyph
    matching the light-trap `blind_rivet` profile; see skill_fastener_convention.md.)"""
    RSC = "#C9CCD2"
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def T(u, v):
        return (cx + u * ca - v * sa, cz + u * sa + v * ca)
    g = grip / 2
    ax.add_patch(Polygon([T(-g, -d / 2), T(g, -d / 2), T(g, d / 2), T(-g, d / 2)],
                         closed=True, fc=RSC, ec=C_OUT, lw=1.0, zorder=8))
    HW, HH = d * 1.0, d * 0.35                      # factory head: Ø≈2d, low dome
    head = [T(g, HW)] + [T(g + HH * math.cos(math.pi * (0.5 - k / 12.0)),
                           HW * math.sin(math.pi * (0.5 - k / 12.0))) for k in range(13)] + [T(g, -HW)]
    ax.add_patch(Polygon(head, closed=True, fc=RSC, ec=C_OUT, lw=1.2, zorder=9))
    bb, br = -g - d * 0.22, d * 0.55                # set (blind) head at −axis
    blind = [T(-g, d * 0.6)] + [T(bb - br * math.cos(math.pi * (0.5 - k / 12.0)),
                                  d * 0.9 * math.sin(math.pi * (0.5 - k / 12.0))) for k in range(13)] + [T(-g, -d * 0.6)]
    ax.add_patch(Polygon(blind, closed=True, fc=RSC, ec=C_OUT, lw=1.2, zorder=9))


def _bay_skins_bottom(ax, pt, sc, z_lo, z_hi, *, zorder=3):
    """The FAR corner bay at its bottom edge, as the 3D corner_skins(): 1/8in HDPE skins floating off both frame faces in
    bonded 9001K936 channels. pt(x, z) maps panel X (X0 = frame exterior face) and Z to the sheet; sc = sheet units per mm.
    Drawn between z_lo and z_hi only."""
    _, y0, y1, z0, z1 = HP_CORNER_BAYS[1]
    gz = hp_skin_gap(z1 - z0 + 2 * HP_UCH_LEG)
    sz0 = z0 - (HP_UCH_LEG - gz)

    def rect(x, z, w, h, **kw):
        za, zb = max(z, z_lo), min(z + h, z_hi)
        if zb > za:
            ax.add_patch(Rectangle(pt(x, za), w * sc, (zb - za) * sc, zorder=zorder, **kw))
    for sg, xf in ((-1, 0), (1, BRACE_RHS)):
        xs = xf + HP_SKIN_STANDOFF if sg > 0 else xf - HP_SKIN_STANDOFF - PANEL_SKIN_T
        rect(xs, sz0, PANEL_SKIN_T, z_hi - sz0, fc=C_PLASTIC, ec=C_OUT, lw=1.0)
        xo = xf if sg > 0 else xf - HP_UCH_W
        rect(xo, z0 - HP_UCH_H, HP_UCH_W, HP_UCH_T, fc=C_ALUM, ec=C_OUT, lw=0.8)
        for xl in (xo, xo + HP_UCH_W - HP_UCH_T):
            rect(xl, z0 - HP_UCH_H, HP_UCH_T, HP_UCH_H, fc=C_ALUM, ec=C_OUT, lw=0.8)


def _draw_bolt(ax, cx, cz, length, *, d=10, vertical=True, head=-1, end="nut", csk=False, wall=None, zb=10):
    """Bolt/screw in section — the project convention (light-trap draw_bolt): grey shank with a
    wider HEAD at the `head` end and a hex NUT / tapped thread / rivet-nut at the far end.
    cx,cz = shank mid; length = grip along the axis; d = nominal Ø drawn. head=-1 → head at the
    −axis end (below/left); +1 → +axis end. csk=True → flush countersunk head. end: 'nut' |
    'tapped' (no nut) | 'rivnut' (flanged insert spanning `wall`) | 'point' (wood screw)."""
    SHK, HN = "#8A8F98", C_STEEL
    hh, hw = d * 0.6, d * 1.9
    g = length / 2

    def rect(u0, u1, v0, v1, **kw):
        if vertical:
            ax.add_patch(Rectangle((cx + v0, cz + u0), v1 - v0, u1 - u0, **kw))
        else:
            ax.add_patch(Rectangle((cx + u0, cz + v0), u1 - u0, v1 - v0, **kw))

    def pmap(u, v):
        return (cx + v, cz + u) if vertical else (cx + u, cz + v)
    hu = -g if head < 0 else g
    fu = g if head < 0 else -g
    if csk:
        into = 1 if head < 0 else -1
        cw = hw * 0.85
        tu = hu + into * hh * 1.4
        if end == "point":
            ax.add_patch(Polygon([pmap(hu, -cw / 2), pmap(hu, cw / 2), pmap(tu, d / 2), pmap(tu, -d / 2)],
                                 closed=True, fc=SHK, ec=C_OUT, lw=0.9, zorder=zb + 1))
            wood_screw_shank(ax, pmap, tu, fu, d, fc=SHK, zorder=zb)
        else:
            pts = [pmap(hu, -cw / 2), pmap(hu, cw / 2), pmap(tu, d / 2),
                   pmap(fu, d / 2), pmap(fu, -d / 2), pmap(tu, -d / 2)]
            ax.add_patch(Polygon(pts, closed=True, fc=SHK, ec=C_OUT, lw=0.9, zorder=zb))
    elif end == "point":
        wood_screw_shank(ax, pmap, hu, fu, d, fc=SHK, zorder=zb)
        rect(hu - (hh if head < 0 else 0), hu + (0 if head < 0 else hh), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)
    else:
        rect(-g, g, -d / 2, d / 2, fc=SHK, ec=C_OUT, lw=0.8, zorder=zb)
        rect(hu - (hh if head < 0 else 0), hu + (0 if head < 0 else hh), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)
    if end == "nut":
        rect(fu - (0 if head < 0 else hh), fu + (hh if head < 0 else 0), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)
    elif end == "rivnut":                              # rivet-nut / blind threaded insert into a hollow wall
        RN = "#A8763A"                                 # bronze — distinct from silver hardware
        into = 1 if head < 0 else -1
        wt = wall if wall is not None else hh
        hp = fu + into * wt                            # inner (bore-side) edge of the wall
        rect(fu, hp, -hw * 0.44, hw * 0.44, fc=RN, ec=C_OUT, lw=0.8, zorder=zb + 1)   # barrel spanning the wall
        rect(fu, hp, -d * 0.48, d * 0.48, fc=SHK, ec="none", zorder=zb + 2)           # bolt threaded up inside
        HWr, HHr = d * 0.95, d * 0.42                                                 # low pancake head on the bore-side edge
        dome = [pmap(hp, HWr)] + [pmap(hp + into * HHr * math.cos(math.pi * (0.5 - kk / 12.0)),
                                       HWr * math.sin(math.pi * (0.5 - kk / 12.0))) for kk in range(13)] + [pmap(hp, -HWr)]
        ax.add_patch(Polygon(dome, closed=True, fc=RN, ec=C_OUT, lw=0.9, zorder=zb + 3))


def sheet7():
    from tbs_constants import HP_FACE_SKIN_INT_RIVET_P
    T_SKIN = PANEL_SKIN_T          # 1/8in HDPE surround
    T_HOUS = LT_HOUSING_T          # 5 — housing wall (3/16in UV-HDPE)
    RIV_D  = 12                    # rivet glyph body Ø (exaggerated; true 1/8in)

    fig, ax = plt.subplots(figsize=(17, 9))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-45, 382)
    ax.set_ylim(-40, 205)

    # ═══ DETAIL A — cap → frame + housing-skin join (plain cap, riveted to the frame) ══════════
    ax.text(90, 190, "DETAIL A — CAP → FRAME + SKIN JOIN", ha="center",
            fontsize=10, fontweight="bold", color=C_OUT, **FONT)
    ax.text(90, 178, "vertical section (roof shown) · thickness exaggerated", ha="center",
            fontsize=7, color=C_DIM, **FONT)

    # Frame top/bottom beam — 50×50×3 RHS (HOLLOW), the cap rivets to its OUTER (top) WALL
    bx, by, bw, bh = 104, 92, 78, 58
    _wt = 8                                           # drawn wall (exaggerated; true 3mm) — the RHS is hollow
    ax.add_patch(Rectangle((bx, by), bw, bh, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=3))
    ax.add_patch(Rectangle((bx + _wt, by + _wt), bw - 2 * _wt, bh - 2 * _wt, fc=BG, ec=C_OUT, lw=0.9, zorder=3.5))  # hollow
    _leader(ax, bx + 5, by + _wt / 2, 120, 50, "frame top/bottom BEAM 2×2×0.120in SHS\n(HOLLOW — cap rivets to its outer wall)", color=C_OUT)
    # Plain HDPE cap ON the outside (top) of the beam — NO cut-out
    capz = by + bh                                  # cap underside = beam outer face
    ax.add_patch(Rectangle((30, capz), 150, 14, fc=C_PLASTIC, ec=C_OUT, lw=1.4, zorder=4))
    _leader(ax, 150, capz + 14, 108, 172, f"plain floor/roof CAP {fmt_in(T_SKIN)} HDPE\n(no cut-out — sits on the frame)", color=C_OUT)
    # Housing outer skin (vertical) rising to BUTT the cap underside. A BREAK line at the bottom shows
    # the skin continues down out of this section — it is blind-riveted to the drum-cage posts (Detail B),
    # so it is supported there, not floating.
    hx, hw = 60, 14
    _skin_b = 24                                    # break-line height (skin continues below)
    ax.add_patch(Rectangle((hx, _skin_b), hw, capz - _skin_b, fc=C_PLASTIC, ec=C_OUT, lw=1.4, zorder=5))
    _bk = [(hx - 3, _skin_b + 4), (hx + hw * 0.30, _skin_b - 3), (hx + hw * 0.62, _skin_b + 4), (hx + hw + 3, _skin_b - 2)]
    ax.plot([p[0] for p in _bk], [p[1] for p in _bk], color=C_OUT, lw=1.2, zorder=6)   # break (skin continues below)
    _leader(ax, hx, 62, 16, 96, f"{fmt_dia(DRUM_D)} housing OUTER SKIN {fmt_in(T_HOUS)} HDPE\nextends to the beam outer face (Sheet 2/9)\n— top/bottom edge BUTTS the cap", color=C_OUT)
    _leader(ax, hx - 3, _skin_b + 2, 2, 52, "housing skin is SECURED lower down —\nlapped + riveted to the drum cage\n(SEE DETAIL B · plan Sheet 2)", color=C_OUT, font=FONT_B, fs=6)
    # caulk FILLET (triangle) in each re-entrant corner where the housing skin meets the cap underside
    # — a sealant fillet, like Detail B's bead (not a rectangular cap).
    for _cx, _sgn in ((hx, -1), (hx + hw, 1)):
        ax.add_patch(Polygon([(_cx, capz), (_cx + _sgn * 8, capz), (_cx, capz - 8)],
                             closed=True, fc="#8A6D3B", ec=C_OUT, lw=0.8, zorder=6))
    _leader(ax, hx, capz - 4, 14, 132, "silicone CAULK fillet\n(skin edge ↔ cap seal)", color=C_OUT)
    # blind rivet: vertical, through the cap (14) + the beam's TOP WALL (8) only — the blind head
    # forms in the RHS HOLLOW (grip = cap + one wall; NOT driven into a solid section).
    _blind_rivet(ax, 150, capz + 3, 90, 22, d=RIV_D)   # grip = cap(14)+wall(8); blind-head flat butts the wall INNER face (capz-8)
    _leader(ax, 150, capz - 10, 165, 78, f"1/8\" 18-8 SS blind rivet · cap → beam OUTER wall\n(blind head sets inside the RHS hollow) @ {fmt_mm(LT_RIVET_PITCH)}", color=C_OUT)
    draw_dim_v(ax, 22, capz, capz + 14, fmt_in(T_SKIN), fs=6.2, font=FONT)

    # ═══ DETAIL B — surround → steel frame blind-rivet lap ══════════════════════
    ax.text(258, 190, "DETAIL B — SURROUND → FRAME RIVET LAP", ha="center",
            fontsize=10, fontweight="bold", color=C_OUT, **FONT)
    ax.text(258, 178, "section · thickness exaggerated", ha="center",
            fontsize=7, color=C_DIM, **FONT)

    # Drum-cage post (50×50×3 RHS wall, cut) — horizontal. The cage is WELDED into the panel
    # top/bottom rails (one weldment), so riveting the surround here ties it to the panel frame.
    fx, fy, fw, ft = 210, 96, 96, 12
    ax.add_patch(Rectangle((fx, fy), fw, ft, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=4))
    _leader(ax, fx + 20, fy, 206, 52, "drum-CAGE post 2×2×0.120in SHS\n(welded into the panel frame)", color=C_OUT)
    # HDPE surround skin lapped OVER the flange
    ax.add_patch(Rectangle((fx + 8, fy + ft), fw - 8, 10, fc=C_PLASTIC, ec=C_OUT, lw=1.4, zorder=5))
    _leader(ax, fx + 30, fy + ft + 5, 220, 160, f"HDPE surround lap\n{fmt_in(T_SKIN)} skin/wall", color=C_OUT)
    # sealant FILLET (triangle) in the corner where the flange-top HDPE lap and the side HDPE lap BUTT
    # up — this is the skin↔skin joint that must be light-tight (not the lap's free left edge).
    ax.add_patch(Polygon([(fx + fw, fy + ft + 10), (fx + fw, fy + ft), (fx + fw + 8, fy + ft)],
                         closed=True, fc="#5A3020", ec=C_OUT, lw=0.7, zorder=6))
    _leader(ax, fx + fw + 2, fy + ft + 3, fx + fw + 12, fy - 30, "DP8010 sealant fillet\n(seals the skin↔skin butt)", color=C_OUT, fs=6, ha="left")
    # blind rivet through the lap (axis vertical, +Z head on the HDPE side). CENTER on the full stack
    # (flange ft + HDPE 10) so the factory head BUTTS the HDPE outer face and the blind head the flange back.
    _blind_rivet(ax, fx + 40, fy + (ft + 10) / 2.0, 90, ft + 10, d=RIV_D)
    _leader(ax, fx + 40, fy + ft + 16, 300, 160,
           f"1/8\" 18-8 SS blind rivet\nMcMaster 97525A425\ndrill {fmt_dia(LT_RIVET_HOLE)} @ {fmt_mm(LT_RIVET_PITCH)}", color=C_OUT)
    # the post's SIDE face (steel) turns down from the flange — the HDPE wraps this corner
    ax.add_patch(Rectangle((fx + fw - ft, fy - 44), ft, 44 + ft, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=4))  # post side wall (steel behind the HDPE)
    ax.add_patch(Rectangle((fx + fw, fy - 44), 8, 44 + ft, fc=C_PLASTIC, ec=C_OUT, lw=1.4, zorder=5))                   # HDPE lap down the side face
    # side rivet: axis horizontal, grip = HDPE(8) + steel wall(12) = 20, centered on the stack so the
    # factory head butts the HDPE outer face (x=fx+fw+8) and the set head forms in the tube bore (x=fx+fw-ft)
    _blind_rivet(ax, fx + fw - ft / 2 + 4, fy - 12, 0, 20, d=RIV_D)                                                     # HDPE → into the STEEL side wall, butted
    _leader(ax, fx + fw + 4, fy - 30, 270, 30,
           "HDPE also laps + rivets into the STEEL SIDE face of the post\n(fasten FRONT + SIDE faces — not the front only)", color=C_OUT, fs=6)
    # CUT (break) lines — the flange + HDPE lap continue to the LEFT, and the post side wall + HDPE
    # side lap continue DOWN (this is an enlarged corner; the members run on past the view).
    _lz = [(fx + 14, fy - 2), (fx + 8, fy + 5), (fx + 20, fy + 12), (fx + 8, fy + 19), (fx + 14, fy + 26)]
    ax.plot([p[0] for p in _lz], [p[1] for p in _lz], color=C_OUT, lw=1.2, zorder=13)                 # left break
    ax.text(fx - 2, fy + 12, "continues\n← ", ha="right", va="center", fontsize=5.4, color=C_DIM, **FONT)
    _bz = [(fx + fw - ft - 4, fy - 30), (fx + fw - ft + 3, fy - 36), (fx + fw - ft + 10, fy - 24), (fx + fw + 4, fy - 36), (fx + fw + 11, fy - 30)]
    ax.plot([p[0] for p in _bz], [p[1] for p in _bz], color=C_OUT, lw=1.2, zorder=13)                 # bottom break
    ax.text(fx + fw + 6, fy - 44, "continues ↓", ha="left", va="top", fontsize=5.4, color=C_DIM, **FONT)

    draw_notes(ax, [
        "SURROUND ASSEMBLY",
        f"The HDPE surround (bay walls, floor/roof caps, face skins) laps the drum CAGE (2×2×0.120in RHS, welded into the panel frame) and is blind-riveted @ {fmt_mm(LT_RIVET_PITCH)} + DP8010 bead (interior face skin @ about {fmt_mm(HP_FACE_SKIN_INT_RIVET_P)}, same rivet and bead, Sheet 6). The floor/roof caps are PLAIN plates riveted to the frame outside; the housing skin's top/bottom edge butts the cap + a caulk bead (Detail A). Flat patterns → SHEET 6.",
    ], 170, 5, spacing=3.4, fs=6.5, title_fs=7.0, ha="center",
       color=C_OUT, title_color=C_OUT, width=180, wrap=88,
       border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 7 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="HDPE SURROUND — HOUSING JOIN & FRAME RIVET DETAILS",
                scale_note="ENLARGED SECTIONS · THICKNESS EXAGGERATED · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet7.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet7.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 8  —  Steel Frame General Arrangement
#   Front elevation of the swinging panel's 2×2×0.120in steel frame: perimeter
#   (stile + pivot-side verticals, top/bottom rails), the two center-zone jambs +
#   drum header/sill, and the drum cage ENVELOPE (shown, detailed in Light-Trap
#   Sheet 8). Detail bubbles route to Sheets 10 (pivot), 11 (plywood/Fan-B), 12
#   (frame hardware). Member schedule keyed to the frame.
# ═══════════════════════════════════════════════════════════════════════════════
def _header_plate():
    """The header plate's outline, its top corners notched round the container's corner castings."""
    y0, y1, n, z0, z1, zn = DOOR_FRAME_YD0, DOOR_FRAME_YD1, HEADER_PLATE_NOTCH, HEADER_PLATE_Z0, HEADER_PLATE_Z1, HP_CORNER_Z_TOP
    return [(y0, z0), (y1, z0), (y1, zn), (y1 - n, zn), (y1 - n, z1), (y0 + n, z1), (y0 + n, zn), (y0, zn)]


def _frame_ga(mirror=False):
    # mirror=True → the EXTERIOR view (looking from outside the cargo door toward the drum): the same
    # frame GA with the X-axis reversed, so left↔right flip while the text stays upright.
    RHS = BRACE_RHS                        # 50.8 — 2×2×0.120in section
    yL, yR = PANEL_CUT_YD, PIVOT_YD         # 180, 2287 — swinging-frame left (stile) + right (pivot) edges
    jL, jR = HP_JAMB_YD_L, HP_JAMB_YD_R     # center-zone jambs — each welded to a drum-cage back post's outboard face
    zbC, zbS, zT = PANEL_FLOOR_GAP, PANEL_FLOOR_GAP_SIDE, PANEL_Z_TOP   # center bottom · corner bottom · panel top
    zCo = HP_CORNER_Z_TOP                   # pivot vertical + both fixed boxes, under the corner castings
    zTR = HP_TOP_RAIL_Z0                    # top-rail underside (the jambs butt under it)
    zHB = LT_CAGE_TOP - RHS                 # corner top beams: top flush with the cage top
    CR = LT_FRAME_RHS                       # drum-cage RHS (50×50)
    BT = HP_FIXED_BOX_T

    fig, ax = plt.subplots(figsize=(20, 15))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(*( (PW + 900, -1100) if mirror else (-1100, PW + 900) ))   # reversed x → mirror (exterior view)
    ax.set_ylim(-360, PH + 320)

    def vbar(x, z0, z1, label=None, lp=None):        # vertical RHS member
        ax.add_patch(Rectangle((x, z0), RHS, z1 - z0, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5))
        ax.add_patch(Rectangle((x + 1.6, z0 + 1.6), RHS - 3.2, z1 - z0 - 3.2, fc="none", ec=C_OUT, lw=0.4, zorder=5))
        if label:
            _leader(ax, x + RHS / 2, lp[0], *lp[1], label, color=C_OUT)

    def hbar(z, x0, x1):                              # horizontal RHS member
        ax.add_patch(Rectangle((x0, z), x1 - x0, RHS, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5))
        ax.add_patch(Rectangle((x0 + 1.6, z + 1.6), x1 - x0 - 3.2, RHS - 3.2, fc="none", ec=C_OUT, lw=0.4, zorder=5))

    # ── fixed FAR box (Yd HP_FAR_BOX_YD0..C_WID): the near box's mirror at the pivot end — closes the door plane past
    #    the leaf's pivot stile; bolted to the far door-frame stile, EPDM cut seal on its swing face ──
    ax.add_patch(Rectangle((HP_FAR_BOX_YD0, zbS), PW - HP_FAR_BOX_YD0, zCo - zbS, fc=C_STEEL, ec=C_OUT, lw=1.3, alpha=0.55, zorder=5))
    for bz in HP_BOX_BOLT_ZS:
        ax.add_patch(Circle((PW - HP_BOX_BOLT_YD, bz), HP_BOX_BOLT_D, fc=C_OUT, ec=C_OUT, lw=0.6, zorder=9))
    _leader(ax, (HP_FAR_BOX_YD0 + PW) / 2, PH * 0.80, PW + RHS * 5, PH * 0.80,
           f"FIXED FAR BOX — {fmt_mm(HP_FIXED_BOX_T)} welded tube\n{fmt_mm(HP_FAR_BOX_D)} × {fmt_mm(PW - HP_FAR_BOX_YD0)} (Yd{fmt_num(HP_FAR_BOX_YD0)}–{fmt_num(PW)}),\n"
           f"Z{fmt_num(zbS)}–{fmt_num(zCo)}; {len(HP_BOX_BOLT_ZS)}× M{HP_BOX_BOLT_D} to the far stile\n(as the left box); EPDM cut seal on its\nswing face — the pivot stile closes on it", color=C_OUT, font=FONT_B, fs=6, ha=("right" if mirror else "left"))

    # FIXED DOOR FRAME (Sheet 19): threshold + two stiles + header plate, inside the container's doorway. It sits just exterior
    # of the panel plane, so in the INTERIOR view (Sheet 8) it is ghosted BEHIND; in the EXTERIOR mirror (Sheet 9) it is drawn
    # solid, IN FRONT of the frame. The fixed boxes bolt to the stiles.
    FW = DOOR_FRAME_FACE
    df_z = 8.5 if mirror else 1.5
    for fx, fy, fw, fh in [(DOOR_FRAME_YD0, FW, FW, DOOR_FRAME_STILE_L), (DOOR_FRAME_YD1 - FW, FW, FW, DOOR_FRAME_STILE_L),
                           (DOOR_FRAME_YD0, 0, DOOR_FRAME_W, FW)]:
        ax.add_patch(Rectangle((fx, fy), fw, fh, fc="#5A5E66", ec=C_DIM, lw=0.8, alpha=0.9, zorder=df_z))
    ax.add_patch(Polygon(_header_plate(), closed=True, fc="#5A5E66", ec=C_DIM, lw=0.8, alpha=0.9, zorder=df_z))
    if not mirror:                                                                              # header-bolt heads face the room
        for yb in HEADER_PLATE_BOLT_YDS:
            ax.add_patch(Circle((yb, HEADER_PLATE_BOLT_Z), LT_FRAME_ANCHOR_HEAD_S / 2, fc="#C9CCD2", ec=C_OUT, lw=0.5, zorder=df_z + 0.2))

    # ── fixed NEAR opening-edge BOX (Yd0..180): a CLOSED welded 4mm-plate tube, X0..28 deep, Z = the corner zone.
    #    Seen face-on here; its two internal walls (wall side + swing side) are hidden (dashed). The swing-side wall
    #    carries the cam-latch STRIKE DOUBLERS; the exterior wall seals on the EPDM against the cargo-door frame stile. ──
    yB = HP_FIXED_BOX_YD1                                                                                    # box end — HP_CUT_GAP short of the stile
    ax.add_patch(Rectangle((0, zbS), yB, zCo - zbS, fc=C_STEEL, ec=C_OUT, lw=1.3, alpha=0.55, zorder=5))
    for wy in (BT, yB - BT):
        ax.plot([wy, wy], [zbS, zCo], color=C_OUT, lw=0.8, ls=(0, (4, 3)), zorder=6)
    for lz in HP_LATCH_ZS:                                                                                   # strike doublers (behind the interior wall)
        ax.add_patch(Rectangle((HP_LATCH_YD - HP_LATCH_STRIKE_IN, lz - HP_LATCH_H / 2), yB - BT - (HP_LATCH_YD - HP_LATCH_STRIKE_IN), HP_LATCH_H,
                               fc="none", ec=C_OUT, lw=0.9, ls=(0, (3, 2)), zorder=7))
    _leader(ax, yB / 2, 980, -425, 990,
           f"FIXED LEFT BOX — CLOSED welded tube\n{fmt_mm(PANEL_CORNER_T - HP_FIXED_PLY_T)} × {fmt_mm(yB)} × {fmt_mm(BT)} wall (Yd0–{fmt_num(yB)}),\n"
           f"Z{fmt_num(zbS)}–{fmt_num(zCo)}; ends {fmt_mm(HP_CUT_GAP)} short of the swing stile (EPDM bulb).\nExterior wall seals on the EPDM against the\nfixed door frame's stile (Sheet 19).", color=C_OUT, font=FONT_B, fs=6)
    _leader(ax, yB - BT, HP_LATCH_ZS[0] + HP_LATCH_H, -275, 760, "swing-side wall carries the\n2 cam-latch STRIKE DOUBLERS\n(hidden, dashed)", color=C_OUT, fs=6)
    for bz in HP_BOX_BOLT_ZS:                                                                                # box → frame-stile bolts
        ax.add_patch(Circle((HP_BOX_BOLT_YD, bz), HP_BOX_BOLT_D, fc=C_OUT, ec=C_OUT, lw=0.6, zorder=9))
    ax.add_patch(Circle((DOOR_TIE_YD, DOOR_TIE_Z), LT_FRAME_ANCHOR_D, fc=C_CL, ec=C_OUT, lw=0.6, zorder=9))      # tie bolt, header plate → box
    for tz in DOOR_TAB_ZS:                                                                                    # wall tabs, seen edge-on at the box's wall edge
        ax.add_patch(Rectangle((0, tz - DOOR_TAB_H / 2), 2 * DOOR_TAB_T, DOOR_TAB_H, fc=C_CL, ec=C_OUT, lw=0.8, zorder=9))
    _leader(ax, 0, DOOR_TAB_ZS[1] - DOOR_TAB_H / 3, -425, 1750,
           f"2× {fmt_in(DOOR_TAB_T)} WALL TABS at the latches\n(edge-on): box → near side wall, 2× M12×70\neach. TIE BOLT M10×{LT_FRAME_ANCHOR_L} at Yd{DOOR_TIE_YD}, Z{DOOR_TIE_Z}:\nheader plate → box (Sheet 19)", color=C_OUT, fs=6)
    _leader(ax, HP_BOX_BOLT_YD, HP_BOX_BOLT_ZS[-1], -350, 2330,
           f"{len(HP_BOX_BOLT_ZS)}× M{HP_BOX_BOLT_D}×{HP_BOX_BOLT_L} box → stile bolts: through the\nframe stile + a {fmt_mm(HP_BOX_SLEEVE_L)} spacer sleeve (EPDM zone)\ninto a weld nut inside the box wall", color=C_OUT, fs=6)

    # ── drum CAGE back face (cage weldment, Light-Trap Sheet 8): its two back posts + back rails. The back TOP
    #    rail IS the drum header; the back BOTTOM rail is the sill. Lighter fill = cage member, not the 2×2 frame. ──
    C_CAGE = "#D4D4DA"
    for cy0 in (DRUM_CAGE_YD_L, DRUM_CAGE_YD_R - CR):
        ax.add_patch(Rectangle((cy0, LT_CAGE_BOT), CR, LT_CAGE_TOP - LT_CAGE_BOT, fc=C_CAGE, ec=C_OUT, lw=0.9, zorder=4))
    for cz0 in (LT_CAGE_BOT, HP_HEADER_Z0):
        ax.add_patch(Rectangle((DRUM_CAGE_YD_L + CR, cz0), DRUM_CAGE_YD_R - DRUM_CAGE_YD_L - 2 * CR, CR, fc=C_CAGE, ec=C_OUT, lw=0.9, zorder=4))
    _leader(ax, (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, HP_HEADER_Z0 + CR / 2, (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, 1900,
           f"DRUM HEADER = the cage's back TOP rail\n({fmt_in(CR)[:-2]} × {fmt_in(CR)} RHS, Z{fmt_num(HP_HEADER_Z0)}–{fmt_num(LT_CAGE_TOP)}; Light-Trap Sheet 8)", color=C_OUT, fs=6)
    _leader(ax, (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, LT_CAGE_BOT + CR / 2, (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, 560,
           f"SILL = the cage's back BOTTOM rail\n(Z{fmt_num(LT_CAGE_BOT)}–{fmt_num(LT_CAGE_BOT + CR)}; the apron base brush sweeps it)", color=C_OUT, fs=6)

    # ── swinging-frame members (2×2×0.120in RHS) ──
    vbar(yL, zbS, zT, "LEFT SWING STILE\n(2×2×0.120in RHS; the transport-stay\neyes are on the near bay beams, Sheet 17)", (PH * 0.68, (-350, PH * 0.55)))
    vbar(yR - RHS, zbS, zCo)                                  # pivot-side vertical
    hbar(zTR, yL + RHS, yR - RHS)                             # top rail — butts between the two verticals
    for x0, x1 in ((yL + RHS, jL), (jR + RHS, yR - RHS)):     # corner-zone bottom rails + top beams (stile/pivot vert → jamb)
        hbar(zbS, x0, x1)
        hbar(zHB, x0, x1)
    vbar(jL, HP_JAMB_Z0, zTR, "CENTER-ZONE JAMB (both sides) — butts +\nwelds to the drum-cage back post's\noutboard face (cage + frame = one\nweldment); pull handle bolts here (Sheet 5)", (1500, (1185, 1300)))
    vbar(jR, HP_JAMB_Z0, zTR)
    for y0, w in ((jL, 2 * RHS), (jR - RHS, 2 * RHS)):                                                     # welded caps on the open feet: jamb + back post
        ax.add_patch(Rectangle((y0, HP_JAMB_Z0 - HP_TUBE_CAP_T), w, HP_TUBE_CAP_T, fc="#C04040", ec="#C04040", lw=1.0, zorder=9))
    _leader(ax, jR + RHS * 0.6, HP_JAMB_Z0 - HP_TUBE_CAP_T, jR + 190, -60,
            f"FOOT CAPS, 11 ga (1/8in), 2 × 2in,\nwelded all round: both jambs + both\nback posts, all at Z{fmt_num(HP_JAMB_Z0)} (light)", color="#C04040", fs=6)
    # drum-cage ENVELOPE — ghosted (dashed) so the cage dim has a hard stop; detailed on Light-Trap Sheet 8
    ax.add_patch(Rectangle((DRUM_CAGE_YD_L, LT_CAGE_BOT), DRUM_CAGE_YD_R - DRUM_CAGE_YD_L, LT_CAGE_TOP - LT_CAGE_BOT,
                           fc="none", ec=C_DIM, lw=0.7, ls=(0, (5, 3)), alpha=0.55, zorder=2))
    # ── bottom-step callout (corner bottoms PANEL_BOTTOM_STEP above the center bottom) ──
    for sxr in (jL, jR + RHS):
        ax.plot([sxr, sxr], [zbC, zbS], color="#B00", lw=2.2, zorder=8)
    draw_dim_v(ax, yL - 55, zbC, zbS, f"{fmt_mm(PANEL_BOTTOM_STEP)}\nstep", fs=6, font=FONT, right=True)
    _leader(ax, (yL + jL) / 2, zbS, (yL + jL) / 2 + 80, -60,
           f"CORNER BOTTOM Z{fmt_num(zbS)}, STEPPED UP {fmt_mm(PANEL_BOTTOM_STEP)} on the center (Z{fmt_num(zbC)})\n(clears the bare walkway cantilever legs;\nwalkway removed for transport — Sheet 15)", color="#B00", font=FONT_B, fs=6)

    # NOTE: the Ø89 CHS pivot post (swing axis) is intentionally NOT drawn on this sheet — it is a
    # distraction from the steel-frame GA. The post assembly + frame→hub bracket are detailed on Sheet 10.

    # ── detail bubbles — 12: the two cam latches on the OPENING edge (Sheet 12 Detail A) ──
    def bubble(x, z, n, txt, tp):
        ax.add_patch(Circle((x, z), 46, fc=BG, ec="#B00", lw=1.6, zorder=9))
        ax.text(x, z, f"{n}", ha="center", va="center", fontsize=11, fontweight="bold", color="#B00", **FONT, zorder=10)
        ax.annotate("", xy=(x, z), xytext=tp, arrowprops=dict(arrowstyle="-", color="#B00", lw=0.8), zorder=8)
        ax.text(tp[0], tp[1], txt, ha="center", va="center", fontsize=6.6, color="#B00", **FONT, zorder=10,
                bbox=dict(fc=BG, ec="none", pad=1.5))

    for lz in HP_LATCH_ZS:
        bubble(HP_LATCH_YD, lz, 12, "cam latch\n(Sheet 12 Detail A)", ((yL + jL) / 2, lz))

    # ── weld marks: a fillet triangle at every frame joint + a W-tag (schedule below; Sheet 8 only) ──
    C_WLD, wt = "#C04040", RHS * 0.35
    def fillet(x, z, dx, dz):                         # small filled triangle in the joint corner (dx, dz = ±1)
        ax.add_patch(Polygon([(x, z), (x + dx * wt, z), (x, z + dz * wt)], closed=True, fc=C_WLD, ec="none", zorder=8))
    def wtag(x, z, tag):
        ax.text(x, z, tag, ha="center", va="center", fontsize=6.2, fontweight="bold", color=C_WLD, **FONT, zorder=10,
                bbox=dict(fc=BG, ec=C_WLD, lw=0.6, pad=1.2, boxstyle="round,pad=0.25"))
    for xe, dx in ((yL + RHS, 1), (yR - RHS, -1)):                                        # W1 top rail → verticals
        fillet(xe, zTR, dx, -1); fillet(xe, zTR + RHS, dx, 1)
        wtag(xe + dx * RHS * 1.6, zTR - RHS * 0.9, "W1")
    for zr, tag in ((zbS, "W2"), (zHB, "W3")):                                            # W2 corner bottom rails · W3 corner top beams
        for xe, dx in ((yL + RHS, 1), (jL, -1), (jR + RHS, 1), (yR - RHS, -1)):
            fillet(xe, zr, dx, -1); fillet(xe, zr + RHS, dx, 1)
        for xm in ((yL + RHS + jL) / 2, (jR + RHS + yR - RHS) / 2):
            wtag(xm, zr + RHS * (2.0 if tag == "W2" else -1.0), tag)
    for xj in (jL, jR):                                                                    # W4 jamb tops → top rail underside
        fillet(xj, zTR, -1, -1); fillet(xj + RHS, zTR, 1, -1)
        wtag(xj + RHS / 2, zTR - RHS * 1.4, "W4")
    for xj, xe in ((jL, jL + RHS), (jR, jR)):                                              # W5 jamb → cage back post (stitched)
        for zs in range(int(LT_CAGE_BOT + CR), int(LT_CAGE_TOP - CR), HP_JAMB_STITCH_P):
            ax.plot([xe, xe], [zs, zs + HP_JAMB_STITCH_L], color=C_WLD, lw=2.4, solid_capstyle="butt", zorder=8)
        wtag(xe + (RHS if xe == jL + RHS else -RHS) * 1.3, (LT_CAGE_BOT + LT_CAGE_TOP) / 2 - RHS * 6, "W5")
    if not mirror:
        wrows = [
            "WELD SCHEDULE (swinging frame + cage = one weldment)",
            f"All fillets {fmt_mm(HP_FRAME_WELD)}, ER70S-6 MIG (E70xx), on {fmt_tube(RHS, RHS, LT_FRAME_T)} SHS",
            f" W1  Top rail (2×1 on edge) → stile + pivot vertical: all round, both ends (×2)",
            f" W2  Corner bottom rails → stile / pivot vertical + jambs: all round (×4 ends)",
            f" W3  Corner top beams → stile / pivot vertical + jambs: all round (×4 ends)",
            f" W4  Center jambs → top-rail underside: all round (×2)",
            f" W5  Jambs → drum-cage back posts' outboard faces: {fmt_mm(HP_JAMB_STITCH_L)} @ {fmt_mm(HP_JAMB_STITCH_P)} stitch, both edges (×2); seal the gaps between stitches with paintable seam sealer before the finish",
            " W6  Hinge brackets → hub tube + pivot vertical: Sheet 14",
            " W7  Latch stand-off bar + bridge tab → stile: Sheet 12 Detail A",
            f" W8  {fmt_stock(HP_STILE_CAP_T)} plates let into both ends of the pivot vertical: {fmt_mm(HP_FRAME_WELD)} bevel all round, ground flush",
            "Sequence: cut all members square, jig flat, tack every joint, check",
            "diagonals equal within 2mm, then weld alternate sides joint by joint to",
            "limit pull. Grind welds flush on the faces the HDPE skins and U-channels",
            "bond to. Matte black finish after welding.",
        ]
        draw_notes(ax, wrows, PW + RHS * 6, PH * 0.62, spacing=RHS / 2, fs=6.6, title_fs=7.2,
                   color=C_OUT, title_color=C_WLD, width=RHS * 12, border_color=C_WLD, font=FONT, zorder=11)

    # ── member schedule (in the clear near-corner white space) — lengths computed from the frame geometry ──
    L_vert, L_top, L_jamb = HP_FRAME_VERT_L, HP_FRAME_TOP_L, HP_FRAME_JAMB_L
    L_nr, L_fr, total = HP_FRAME_NEAR_L, HP_FRAME_FAR_L, HP_FRAME_RHS_TOTAL
    rows = [
        "MEMBER SCHEDULE",
        f"({fmt_tube(RHS, RHS, LT_FRAME_T)} A500 SHS)",
        f" Stile Yd{fmt_num(yL)} ...... 1 × {round(L_vert)}mm",
        f" Pivot vert Yd{fmt_num(yR)} 1 × {round(HP_FRAME_PIVOT_L)}mm",

        f" Center jambs ..... 2 × {round(L_jamb)}mm",
        f" Corner btm rails . {round(L_nr)} + {round(L_fr)}mm",
        f" Corner top beams . {round(L_nr)} + {round(L_fr)}mm",
        f" Total 2×2 ≈ {total / 1000:.1f} m",
        f" Top rail 2×1 edge 1 × {round(L_top)}mm",
        " (header + sill = cage rails)",
        f" Foot caps ........ 4 × 2 × 2in, 11 ga",
        " Pivot vert + fixed box tops: CONFIRM",
        " AFTER MEASURING the corner castings",
        " Cut lengths ±0.5mm, square ends",
    ]
    if not mirror:   # the schedule lives on Sheet 8; the exterior mirror (Sheet 9) omits it (avoids the reversed-axis overflow)
        draw_notes(ax, rows, -850, 450, spacing=25, fs=6.8, title_fs=7.4,
                   color=C_OUT, title_color=C_OUT, width=800,
                   border_color=C_DIM, font=FONT, zorder=11)

    draw_dim_h(ax, yL, yR, -150, f"{fmt_mm(yR - yL)} SWINGING FRAME (Yd{fmt_num(yL)}–{fmt_num(yR)})", fs=7, font=FONT)
    # horizontal component chain (near strip · corner · center frame · corner · far strip) — top row, above the cage dim
    for x0, x1, t in ((0, yL, f"{round(yL)}mm"), (yL, jL, f"{round(jL - yL)}mm corner"), (jL, jR + RHS, f"{round(jR + RHS - jL)}mm center frame"),
                      (jR + RHS, yR, f"{round(yR - jR - RHS)}mm corner"), (yR, PW, f"{round(PW - yR)}mm")):
        draw_dim_h(ax, x0, x1, PH + 135, t, fs=6, font=FONT)
    draw_dim_h(ax, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, PH + 45, f"{fmt_mm(DRUM_CAGE_YD_R - DRUM_CAGE_YD_L)} drum cage", fs=6, font=FONT)
    # vertical chains on the right: floor · cage · cage top → panel top → ceiling (inner); corner gap + stile (outer)
    for z0, z1, t in ((0, LT_CAGE_BOT, fmt_mm(LT_CAGE_BOT)), (LT_CAGE_BOT, LT_CAGE_TOP, f"{fmt_mm(LT_CAGE_TOP - LT_CAGE_BOT)} cage"),
                      (LT_CAGE_TOP, PH, fmt_mm(PH - LT_CAGE_TOP))):
        draw_dim_v(ax, PW + 100, z0, z1, t, fs=6, font=FONT, right=True)
    for z0, z1, t in ((0, zbS, f"{fmt_mm(zbS)} corner gap"), (zbS, zT, f"{fmt_mm(L_vert)} stile"), (zT, PH, f"{fmt_mm(PH - zT)} to ceiling")):
        draw_dim_v(ax, PW + 200, z0, z1, t, fs=6, font=FONT, right=True)
    # witness lines — tie each horizontal zone/cage dim endpoint down to the frame so the ends read clearly
    _wl = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=3)
    for xw in (0, yL, jL, jR + RHS, yR, PW):
        ax.plot([xw, xw], [zT, PH + 135], **_wl)                         # zone dims → frame top
    for xw in (DRUM_CAGE_YD_L, DRUM_CAGE_YD_R):
        ax.plot([xw, xw], [LT_CAGE_TOP, PH + 45], **_wl)                 # drum-cage dim → the drum header
    # RHS member section width (typical of every frame member) + the header → top-rail clearance + center gap
    draw_dim_h(ax, yL, yL + RHS, 1120, f"{fmt_in(RHS)} SHS TYP", fs=6, font=FONT, lbl_bg=True)
    draw_dim_v(ax, (yL + jL) / 2, LT_CAGE_TOP, zTR, "", fs=6, font=FONT, right=True)
    _leader(ax, (yL + jL) / 2, (LT_CAGE_TOP + zTR) / 2, (yL + jL) / 2 + 150, LT_CAGE_TOP - 85,
            f"{fmt_mm(zTR - LT_CAGE_TOP)} clr", fs=6)
    draw_dim_v(ax, jL - 30, 0, zbC, f"{fmt_mm(zbC)}\ncenter gap", fs=6, font=FONT, right=False)


    _view = "EXTERIOR elevation — viewed from OUTSIDE the cargo door toward the drum (mirror of Sheet 8)" if mirror else "swinging panel · front elevation"
    ax.text(PW / 2, PH + 295, f"STEEL FRAME — GENERAL ARRANGEMENT ({_view})",
            ha="center", fontsize=11, fontweight="bold", color=C_OUT, **FONT)

    title_block(ax, f"SHEET 9 OF {HP_SHEETS}" if mirror else f"SHEET 8 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="STEEL FRAME — GA (EXTERIOR VIEW)" if mirror else "STEEL FRAME — GENERAL ARRANGEMENT + MEMBER SCHEDULE",
                scale_note=("EXTERIOR ELEVATION (mirror of Sheet 8) · SCALE 1:20 · ALL DIMS IN mm" if mirror
                            else "FRONT ELEVATION · SCALE 1:20 · ALL DIMS IN mm"),
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet9.png" if mirror else "hingepanel-sheet8.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet9.png saved" if mirror else "  docs/assets/hingepanel-sheet8.png saved")


# RULE: function names match sheet numbers. Sheet 8 (interior) + Sheet 9 (exterior mirror) share the
# _frame_ga() drawing; every other sheetN() draws Sheet N.
def sheet8():  _frame_ga(mirror=False)   # Sheet 8  — steel frame GA, interior front elevation
def sheet9(): _frame_ga(mirror=True)    # Sheet 9 — steel frame GA, exterior mirror


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 10  —  Pivot-Post Assembly (documents the modeled swing pivot)
#   LEFT: vertical section on the swing axis — fixed Ø89 CHS post, bolted floor mount
#   plate, bolted roof bracket to the container's top side rail (Sheet 18 Detail F), 51118 thrust bearing at the base (carries the
#   ~330 kg vertical), 2× iglide journal bushings (react the overturning couple),
#   the MOVING hub tube, and 3 frame→hub hinge brackets. The floor mount plate is
#   dimensioned on Sheet 18; the frame→hub bracket on Sheet 14.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet10():
    from tbs_constants import (PIVOT_PLATE_W, PIVOT_PLATE_D, PIVOT_PLATE_T, PIVOT_PLATE_BOLT_DX,
                               PIVOT_BUSH_Z, FLOOR_PLATE_T, PIVOT_X, PIVOT_HUB_OD, HP_STILE_X0, HP_STILE_W, PIVOT_HUB_Z, PIVOT_BUSH_L, PIVOT_BUSH_OD,
                               HP_HINGE_BRKT_ZS, HP_HINGE_BRKT_H, HP_HINGE_BRKT_L, PANEL_FLOOR_GAP_SIDE)
    R = PIVOT_POST_OD / 2                   # 44.5 — post radius
    PTOP = PIVOT_ROOF_CAP_Z0                # 2281 — post top, under the roof bracket's cap
    PW, PD, PT, ST = PIVOT_PLATE_W, PIVOT_PLATE_D, PIVOT_PLATE_T, FLOOR_PLATE_T
    BUSH_H = PIVOT_BUSH_L
    cx = 250                                # post-axis canvas X
    HGT = C_HGT                             # 2388 — floor→ceiling
    LX = -250                               # left-label column (text center X)

    fig, ax = plt.subplots(figsize=(13.5, 13))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-720, 1130)
    ax.set_ylim(-300, HGT + 250)

    # ── pivot section (true scale) ────────────────────────────────────────────
    ax.plot([cx, cx], [-40, HGT + 40], color=C_CL, lw=0.8, ls=(0, (8, 4)), zorder=2)   # axis
    # fixed post (3.500in OD × 0.750in wall tube)
    ax.add_patch(Rectangle((cx - R, ST), 2 * R, PTOP - ST, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=4))
    ax.add_patch(Rectangle((cx - R + PIVOT_POST_T, ST), 2 * R - 2 * PIVOT_POST_T, PTOP - PIVOT_ROOF_PLUG_T - ST, fc=BG, ec=C_OUT, lw=0.5, zorder=4))
    _leader(ax, cx - R, 1620, LX, 1620, f"FIXED Ø89 POST — {fmt_in(PIVOT_POST_OD)[:-2]}in OD ×\n{PIVOT_POST_T / 25.4:.3f}in WALL TUBE —\ncarries the 3.6 kN·m swing\ncantilever (SF ≈ 3.1)", color=C_OUT, font=FONT_B)
    # floor-anchor sub-plate (on the floor) + floor mount plate (section across X)
    SP_HANG = 60                            # sub-plate + floor ply drawn this far past the mount plate each side (section is cut off there)
    ax.add_patch(Rectangle((cx - PW / 2 - SP_HANG, 0), PW + 2 * SP_HANG, ST, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="////", zorder=5))
    ax.add_patch(Rectangle((cx - PW / 2, ST), PW, PT, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))
    # roof bracket (Sheet 18 Detail F), seen face-on: cap on the post end, ear up the far top side rail's inner face
    ax.plot([cx - PW, cx + PW], [HGT, HGT], color=C_OUT, lw=1.3, zorder=3)
    ax.add_patch(Rectangle((cx - PW, TOP_RAIL_Z0), 2 * PW, HGT - TOP_RAIL_Z0, fc="none", ec=C_OUT, lw=0.7, ls=(0, (4, 3)), zorder=3))
    ax.add_patch(Rectangle((cx - PIVOT_ROOF_W / 2, PIVOT_ROOF_CAP_Z1), PIVOT_ROOF_W, PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=5))
    ax.add_patch(Rectangle((cx - PIVOT_ROOF_W / 2, PTOP), PIVOT_ROOF_W, PIVOT_ROOF_CAP_T, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))
    for dx in PIVOT_ROOF_BOLT_DXS:
        ax.add_patch(Circle((cx + dx, PIVOT_ROOF_BOLT_Z), LT_FRAME_ANCHOR_HEAD_S / 2, fc="#3A3A42", ec=C_OUT, lw=0.6, zorder=6))
    ax.add_patch(Rectangle((cx - PW / 2 - SP_HANG, -CONTAINER_FLOOR_PLY_T), PW + 2 * SP_HANG, CONTAINER_FLOOR_PLY_T, fc=C_WOOD, ec=C_OUT, lw=0.8, zorder=4))   # container floor ply
    for sgn in (-1, 1):                     # 2 of the 4 M12 (section through one bolt row): through plate + sub-plate into a weld nut
        bx = cx + sgn * PIVOT_PLATE_BOLT_DX
        ax.add_patch(Rectangle((bx - PIVOT_CBORE_D / 2, -PIVOT_CBORE_DEPTH), PIVOT_CBORE_D, PIVOT_CBORE_DEPTH, fc=BG, ec=C_OUT, lw=0.6, zorder=5))
        ax.add_patch(Rectangle((bx - PIVOT_WELD_NUT_AF / 2, -PIVOT_WELD_NUT_H), PIVOT_WELD_NUT_AF, PIVOT_WELD_NUT_H, fc="#3A3A42", ec=C_OUT, lw=0.6, zorder=6))
        tip = ST + PT + M12_SPLIT_T - PIVOT_FLOOR_BOLT_L
        ax.add_patch(Rectangle((bx - PIVOT_PLATE_BOLT_D / 2, tip), PIVOT_PLATE_BOLT_D, ST + PT - tip, fc="#3A3A42", ec=C_OUT, lw=0.8, zorder=6))
        ax.add_patch(Rectangle((bx - 10, ST + PT), 20, 8, fc="#3A3A42", ec=C_OUT, lw=0.8, zorder=6))
    _leader(ax, cx - PW / 2 + 10, ST + PT / 2, LX - 40, 260,
           f"FLOOR MOUNT PLATE {PW}×{fmt_num(PD)}mm × {fmt_stock(PT)}\n— 4× M12×{PIVOT_FLOOR_BOLT_L} Gr.8.8 (McMaster 91280A722) through\nthe sub-plate into M12 weld nuts under it\n(plan + bolt section: Sheet 18)", color=C_OUT, relpos=(1, 0.5))
    _leader(ax, cx - PW / 2 - 40, ST / 2, LX, 60,
           f"LEFT FLOOR-ANCHOR SUB-PLATE ({fmt_stock(ST)})\nshared with the walkway legs —\nself-tapped to the cross-members", color=C_OUT, relpos=(1, 0.5))
    _leader(ax, cx - PIVOT_ROOF_W / 2, PTOP + PIVOT_ROOF_CAP_T / 2, LX - 20, HGT - 170, f"ROOF BRACKET — cap bolted\nto the post end, ear on\n{len(PIVOT_ROOF_BOLT_DXS)}× M10 rivet nuts in the\ncontainer's top side rail\n(Sheet 18 Detail F)", color=C_OUT)
    _leader(ax, cx - PW + 14, HGT - 14, LX, HGT + 40, f"CONTAINER TOP SIDE RAIL, beyond\n(assumed {CONTAINER_TOP_RAIL} × {CONTAINER_TOP_RAIL} × {fmt_mm(CONTAINER_TOP_RAIL_T)} RHS — measure)", color=C_DIM)
    # thrust collar (welded to the post) + 51118 thrust bearing directly under the hub tube
    _tz = PIVOT_HUB_Z[0] - PIVOT_THRUST_H
    ax.add_patch(Rectangle((cx - PIVOT_COLLAR_OD / 2, PIVOT_COLLAR_Z0), PIVOT_COLLAR_OD, PIVOT_COLLAR_H, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=6))
    ax.add_patch(Rectangle((cx - PIVOT_THRUST_OD / 2, _tz), PIVOT_THRUST_OD, PIVOT_THRUST_H, fc="#5A5AA0", ec=C_OUT, lw=1.1, zorder=6))
    _leader(ax, cx - PIVOT_COLLAR_OD / 2, PIVOT_COLLAR_Z0 + PIVOT_COLLAR_H / 2, LX, 500,
           f"THRUST COLLAR {fmt_dia(PIVOT_COLLAR_OD)} × {fmt_mm(PIVOT_COLLAR_H)} steel,\nØ{fmt_stock(PIVOT_POST_OD)} bore — welded to the post\nat Z{fmt_num(PIVOT_COLLAR_Z0)}; the 51118 rests on it", color=C_OUT, relpos=(1, 0.5))
    _leader(ax, cx - PIVOT_THRUST_OD / 2, _tz + PIVOT_THRUST_H / 2, LX, 800, f"51118 THRUST BEARING (Ø90×{PIVOT_THRUST_OD}×{fmt_mm(PIVOT_THRUST_H)})\ncarries ~330 kg vertical\n— single-direction", color=C_OUT, relpos=(1, 0.5))
    # moving hub tube
    for sgn in (-1, 1):
        ax.add_patch(Rectangle((cx + sgn * PIVOT_BUSH_OD / 2, PIVOT_HUB_Z[0]), sgn * (PIVOT_HUB_OD - PIVOT_BUSH_OD) / 2, PIVOT_HUB_Z[1] - PIVOT_HUB_Z[0], fc=C_ALUM, ec=C_OUT, lw=1.1, zorder=3))
    _leader(ax, cx - PIVOT_HUB_OD / 2, 1400, LX, 1400, f"MOVING HUB TUBE ({fmt_dia(PIVOT_HUB_OD)}, machined)\nswings with the frame", color=C_OUT)
    # iglide journal bushings (radial) — react the overturning couple
    for z in PIVOT_BUSH_Z:
        for sgn in (-1, 1):
            ax.add_patch(Rectangle((cx + sgn * R, z), sgn * (PIVOT_BUSH_OD / 2 - R), BUSH_H, fc="#C08040", ec=C_OUT, lw=1.0, zorder=6))   # between the post + the hub bore
    _leader(ax, cx - PIVOT_BUSH_OD / 2, PIVOT_BUSH_Z[1] + BUSH_H / 2, LX, 2020, f"iglide J flange bushing (×2, one at\neach hub end)\nJFM-9095-100 — {fmt_dia(PIVOT_BUSH_OD)} OD × {fmt_mm(PIVOT_BUSH_L)},\npressed into the hub;\nradial + overturning couple", color=C_OUT)
    # 3 frame→hub hinge brackets (on the +X side, toward the frame) + the leaf pivot-edge stile they weld to
    _sx = cx + PIVOT_X - HP_STILE_X0 - HP_STILE_W                 # stile inboard face (true distance from the axis)
    for z in HP_HINGE_BRKT_ZS:
        ax.add_patch(Rectangle((cx + PIVOT_HUB_OD / 2, z), HP_HINGE_BRKT_L, HP_HINGE_BRKT_H, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=6))
    ax.add_patch(Rectangle((_sx, PANEL_FLOOR_GAP_SIDE), HP_STILE_W, HP_CORNER_Z_TOP - PANEL_FLOOR_GAP_SIDE, fc=C_STEEL, ec=C_OUT, lw=1.0, alpha=0.6, zorder=5))
    _leader(ax, _sx + HP_STILE_W, 1600, cx + 690, 1600, "LEAF PIVOT-EDGE STILE\n(2×2 RHS, travels\nwith the leaf)", color=C_OUT)
    _leader(ax, cx + PIVOT_HUB_OD / 2 + HP_HINGE_BRKT_L / 2, HP_HINGE_BRKT_ZS[2] + HP_HINGE_BRKT_H, cx + 520, 2160,
           f"3× HINGE BRACKET {fmt_mm(HP_HINGE_BRKT_H)} tall\n(hub → stile) — Sheet 14", color=C_OUT, font=FONT_B)
    draw_dim_v(ax, cx - 180, 0, HGT, f"{fmt_mm(HGT)} floor→ceiling", fs=6.6, font=FONT)
    x_post = cx - 130                       # post-length dim station
    draw_dim_v(ax, x_post, ST, PTOP, f"{fmt_mm(PTOP - ST)} post", fs=6.2, font=FONT, right=True)
    ax.plot([cx - R, x_post - 2], [PTOP, PTOP], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
    # diameters (dim_h) + component lengths (dim_v) on the pivot post
    draw_dim_h(ax, cx - R, cx + R, HGT + 60, f"{fmt_in(PIVOT_POST_OD)} OD ({fmt_dia(PIVOT_POST_OD)}) post", fs=6.4, font=FONT)
    draw_dim_h(ax, cx - PIVOT_HUB_OD / 2, cx + PIVOT_HUB_OD / 2, 1000, f"{fmt_dia(PIVOT_HUB_OD)} hub tube", fs=6.2, font=FONT, lbl_bg=True)  # plate size is dimensioned on Sheet 18
    draw_dim_v(ax, cx + 300, PIVOT_HUB_Z[0], PIVOT_HUB_Z[1], f"{fmt_mm(PIVOT_HUB_Z[1] - PIVOT_HUB_Z[0])} hub tube", fs=6.2, font=FONT, right=True)
    _bc = [z + BUSH_H / 2 for z in PIVOT_BUSH_Z]
    draw_dim_v(ax, cx + 240, _bc[0], _bc[1], f"{fmt_mm(_bc[1] - _bc[0])} bushing ctrs", fs=6.0, font=FONT, right=True)
    # dim_v — the 3 hinge-bracket (leaf) connection heights, ordinate from the floor (Z0)
    _bkr = _sx + HP_STILE_W                                      # right edge of the stile
    ax.plot([cx - R, _bkr + 230], [0, 0], color=C_OUT, lw=1.0, zorder=2)          # floor baseline
    ax.text(_bkr + 250, 0, "FLOOR (Z0)", fontsize=6, color=C_DIM, va="center", ha="left", **FONT)
    for i, z in enumerate(HP_HINGE_BRKT_ZS):
        ax.plot([_bkr, _bkr + 100 + i * 36], [z, z], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)   # witness to the bracket bottom
        draw_dim_v(ax, _bkr + 150 + i * 40, 0, z, f"{fmt_mm(z)}", fs=6.0, font=FONT, right=True)

    # ── RIGHT: frame→hub bracket is detailed on its own sheet ─────────────────
    draw_notes(ax, [
        "FRAME → HUB BRACKET",
        "3 hinge brackets FILLET-WELDED to both the hub tube and the leaf's pivot-edge stile (hub + leaf + cage = one weldment). Drawn full-size on SHEET 14 (Frame → Pivot-Post Connection).",
    ], 925, 820, spacing=30, fs=6, title_fs=6.5, ha="center",
       color=C_OUT, title_color=C_OUT, width=380, wrap=28,
       border_color=C_DIM, font=FONT)

    ax.text(280, HGT + 150, "PIVOT-POST ASSEMBLY — SECTION ON THE SWING AXIS",
            ha="center", fontsize=11, fontweight="bold", color=C_OUT, **FONT)

    title_block(ax, f"SHEET 10 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="PIVOT-POST ASSEMBLY — SECTION (floor plate + roof bracket: Sheet 18)",
                scale_note="SECTION 1:20 · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet10.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet10.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 11  —  Fan-B mount band: FABRICATION (fan cutout + frame-tab holes)
#   The band as a fabricated piece: the louvre opening, nut pockets, adapter-plate pilots, duct tee-nuts + the frame-tab
#   tee-nut edge pattern, dimensioned. The STOCK + CUT NESTING is single-sourced on the
#   Plywood Cut Sheets doc (not re-drawn here); the fan-mount assembly is Ventilation
#   Sheet 3; the ply→frame welded-tab + captive tee-nut is Sheet 13.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet11():
    from tbs_constants import (HP_BAND_CLEAT_H, FAN_B_BAND_W_CUT as BW, FAN_B_BAND_H_CUT as BH, FAN_B_BAND_YC, FAN_B_BAND_W,
                               FAN_B_YD, FAN_B_H, PANEL_FAN_BAND_Z, HP_BAND_TAB_BOLT, HP_BAND_TAB_ZS)
    by0, bz0 = FAN_B_BAND_YC - BW / 2, PANEL_FAN_BAND_Z - BH      # band lower-left corner (Yd, Z) in place
    FR = FAN_DIAM / 2                       # 75 — Ø150 fan cutout

    fig, ax = plt.subplots(figsize=(11, 13))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-360, BW + 560)
    ax.set_ylim(-560, BH + 240)

    ax.text(BW / 2, BH + 150, "FAN-B SWINGING MOUNT PANEL — FABRICATION", ha="center", fontsize=11,
            fontweight="bold", color=C_OUT, **FONT)
    ax.text(BW / 2, BH + 72, "18mm exterior ply, bare · set into the near corner bay · swings with the leaf · stock + cut nesting → Plywood Cut Sheets",
            ha="center", fontsize=6.6, color=C_DIM, **FONT)
    # the band (drawn to scale, standalone — NOT the 4'×8' cut sheet)
    ax.add_patch(Rectangle((0, 0), BW, BH, fc=C_WOOD, ec=C_OUT, lw=1.5, alpha=0.55, zorder=3))
    # louvre opening on the fan CL, located from the band's lower-left corner as it sits in the bay
    fcx, fcy = FAN_B_YD - by0, FAN_B_H - bz0
    cw, ch = LOUVRE_CUT_W / 2, LOUVRE_CUT_H / 2      # louvre opening, cut through (the filter sits in it)
    ax.add_patch(Rectangle((fcx - cw, fcy - ch), 2 * cw, 2 * ch, fc=BG, ec=C_OUT, lw=1.3, zorder=6))
    ax.text(fcx + 12, fcy - 25, "louvre opening\n(thru, on fan CL)", ha="center", va="center",
            fontsize=5.8, color=C_DIM, **FONT, zorder=7)
    WL = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    studs = [(fcx + sy * LOUVRE_STUD_PX / 2, fcy + sz * LOUVRE_STUD_PZ / 2) for sy in (-1, 1) for sz in (-1, 0, 1)]
    for x, y in studs:                               # nut pockets, blind from the exterior face
        ax.add_patch(Circle((x, y), FAN_B_POCKET_D / 2, fc="white", ec=C_OUT, lw=0.9, zorder=7))
        ax.add_patch(Circle((x, y), 3.6, fc=BG, ec=C_OUT, lw=0.6, zorder=7.5))
    screws = [(fcx + sy * FAN_B_ADAPT_SCR_Y, fcy + sz * FAN_B_ADAPT_SCR_Z) for sy in (-1, 1) for sz in (-1, 1)]
    for x, y in screws:                              # #14 screw pilots for the adapter plate
        ax.add_patch(Circle((x, y), SMS14_PILOT_D / 2, fc=C_OUT, ec=C_OUT, lw=0.6, zorder=7))
    tn_off = DUCT_HEIGHT / 2 + 15                    # duct mounting flange M8 tee-nuts, top + bottom
    for y in (fcy - tn_off, fcy + tn_off):
        ax.add_patch(Circle((fcx, y), 11, fc="#A8763A", ec=C_OUT, lw=0.8, zorder=7))
        ax.add_patch(Circle((fcx, y), 5, fc=BG, ec=C_OUT, lw=0.6, zorder=7.5))
    ax.add_patch(Rectangle((fcx - FAN_B_ADAPT_W / 2, fcy - FAN_B_ADAPT_H / 2), FAN_B_ADAPT_W, FAN_B_ADAPT_H,
                           fill=False, ec=C_DIM, lw=0.7, ls=(0, (6, 3)), zorder=6))
    sx0, sy0 = studs[0]; tx0, ty0 = screws[0]
    _leader(ax, fcx + LOUVRE_STUD_PX / 2, fcy + LOUVRE_STUD_PZ / 2, BW + 150, fcy + 300,
           f"6× {fmt_dia(FAN_B_POCKET_D)} × {fmt_mm(FAN_B_POCKET_DEPTH)} DEEP nut pocket\n(exterior face) + Ø7.2 THRU", color=C_OUT, fs=6.0)
    _leader(ax, fcx + FAN_B_ADAPT_SCR_Y, fcy - FAN_B_ADAPT_SCR_Z, BW, fcy - 400,
           f"4× {fmt_dia(SMS14_PILOT_D)} × {fmt_mm(int(FAN_B_ADAPT_SCR_L - FAN_B_ADAPT_T))} DEEP pilot\n(#14 × {fmt_in(FAN_B_ADAPT_SCR_L)} zinc sheet-metal screw, adapter plate)", color=C_OUT, fs=6.0)
    _leader(ax, fcx - 5, fcy + tn_off, -225, fcy + 250,
           "2× Ø10mm THRU, M8 tee-nut set from\nthe exterior face + M8×20 hex bolt\n+ washer from inside (duct flange)", color="#8a5a1f", fs=6.0)
    ax.text(fcx, fcy - FAN_B_ADAPT_H / 2 - 12, f"adapter plate {fmt_num(FAN_B_ADAPT_W)} × {fmt_mm(FAN_B_ADAPT_H)} (ref.)", ha="center",
            va="top", fontsize=5.8, color=C_DIM, **FONT, zorder=7)
    # opening located by its lower-left corner; hole patterns by center pitch (witness lines to the features)
    draw_dim_h(ax, fcx - cw, fcx + cw, fcy + ch - 25, fmt_mm(LOUVRE_CUT_W), fs=6.0, font=FONT, above=False)
    draw_dim_v(ax, fcx - cw + 25, fcy - ch, fcy + ch, fmt_mm(LOUVRE_CUT_H), fs=6.0, font=FONT, right=True)
    yt = fcy + FAN_B_ADAPT_H / 2 + 20
    draw_dim_h(ax, fcx - LOUVRE_STUD_PX / 2, fcx + LOUVRE_STUD_PX / 2, yt, f"{fmt_stock(LOUVRE_STUD_PX)} (pockets)", fs=6.0, font=FONT)
    draw_dim_h(ax, fcx - FAN_B_ADAPT_SCR_Y, fcx + FAN_B_ADAPT_SCR_Y, yt + 40, f"{2 * FAN_B_ADAPT_SCR_Y}mm (pilots)", fs=6.0, font=FONT)
    for x in (fcx - LOUVRE_STUD_PX / 2, fcx + LOUVRE_STUD_PX / 2):
        ax.plot([x, x], [fcy + LOUVRE_STUD_PZ / 2, yt], **WL)
    for x in (fcx - FAN_B_ADAPT_SCR_Y, fcx + FAN_B_ADAPT_SCR_Y):
        ax.plot([x, x], [fcy + FAN_B_ADAPT_SCR_Z, yt + 40], **WL)
    xr = fcx + FAN_B_ADAPT_W / 2 + 25
    draw_dim_v(ax, xr - 10, fcy - LOUVRE_STUD_PZ / 2, fcy + LOUVRE_STUD_PZ / 2, f"{fmt_mm(LOUVRE_STUD_PZ)} (pockets, mid pair on CL)", fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, xr + 45, fcy - FAN_B_ADAPT_SCR_Z, fcy + FAN_B_ADAPT_SCR_Z, f"{2 * FAN_B_ADAPT_SCR_Z}mm (pilots)", fs=6.0, font=FONT, right=True)
    xl = fcx - FAN_B_ADAPT_W / 2 - 25
    draw_dim_v(ax, xl + 10, fcy - tn_off, fcy + tn_off, f"{fmt_mm(2 * tn_off)} (tee-nuts,\non CL)", fs=6.0, font=FONT, right=True, lbl_bg=True)
    for y in (fcy - tn_off, fcy + tn_off):
        ax.plot([xl, fcx], [y, y], **WL)
    for y in (fcy - LOUVRE_STUD_PZ / 2, fcy + LOUVRE_STUD_PZ / 2):
        ax.plot([fcx + LOUVRE_STUD_PX / 2, xr], [y, y], **WL)
    for y in (fcy - FAN_B_ADAPT_SCR_Z, fcy + FAN_B_ADAPT_SCR_Z):
        ax.plot([fcx + FAN_B_ADAPT_SCR_Y, xr + 45], [y, y], **WL)
    # frame-tab tee-nut holes along the two vertical edges (stile + jamb tabs, Sheet 13 Detail B)
    zz_list = HP_BAND_TAB_ZS
    e_tab = HP_BAND_TAB_BOLT - (FAN_B_BAND_W - BW) / 2              # bolt CL off the ply edge
    for ex in (e_tab, BW - e_tab):
        for zz in zz_list:
            ax.add_patch(Circle((ex, zz), 6, fc="#A8763A", ec=C_OUT, lw=0.8, zorder=7))
    _leader(ax, BW - e_tab, zz_list[-1], BW + 210, BH - 120, f"6× Ø10mm THRU, M8 tee-nut set\nfrom the exterior face (frame tabs,\n{fmt_mm(e_tab)} in from each edge) — Sheet 13", color="#8a5a1f", fs=6.2)
    draw_dim_v(ax, -30, 0, zz_list[0], fmt_mm(zz_list[0]), fs=6.0, font=FONT, right=False)
    for za, zb_ in zip(zz_list, zz_list[1:]):
        draw_dim_v(ax, -30, za, zb_, fmt_mm(zb_ - za), fs=6.0, font=FONT, right=False)
    for zz in zz_list:
        ax.plot([-30, e_tab], [zz, zz], **WL)
    ax.add_patch(Rectangle((0, BH - HP_BAND_CLEAT_H), BW, HP_BAND_CLEAT_H, fill=False, ec=C_DIM, lw=0.8, ls=(0, (6, 3)), zorder=6))
    ax.text(BW / 2, BH - HP_BAND_CLEAT_H / 2, "top cleat (interior face, hidden) — Sheet 13 C", ha="center", va="center",
            fontsize=5.8, color=C_DIM, **FONT, zorder=7)
    # dimensions
    draw_dim_h(ax, 0, BW, BH + 20, f"{fmt_mm(BW)}", fs=6.6, font=FONT)
    draw_dim_v(ax, -95, 0, BH, f"{fmt_mm(BH)}", fs=6.6, font=FONT)
    draw_dim_v(ax, BW + 80, 0, fcy, f"{fmt_mm(fcy)} to fan CL", fs=6.0, font=FONT, right=True)
    draw_dim_h(ax, 0, fcx, 50, f"{fmt_mm(fcx)} (fan CL)", fs=6.0, font=FONT, above=False)

    draw_notes(ax, [
        "FAN-B SWINGING MOUNT PANEL",
        "• Set into the near corner bay (stile → near jamb, on the bottom beam), exterior face flush with the frame's; top edge at the skins' datum.",
        "• Fan/duct → Ventilation Sheet 3; ply→frame tabs + the top cleat → Sheet 13.",
        "• Bare exterior ply: seal the edges + paint; matte black on the interior face.",
        f"• Viewed from the EXTERIOR face; louvre on a {fmt_stock(FAN_B_ADAPT_T)} adapter plate → Ventilation Sheet 3.",
    ], -320, -150, spacing=24, fs=6.4, title_fs=7.0, width=1250, wrap=96,
       color=C_OUT, title_color=C_OUT, border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 11 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FAN-B SWINGING MOUNT PANEL — FABRICATION\nlouvre opening, pockets, tee-nuts + frame-tab holes",
                scale_note="DRAWN TO SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet11.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet11.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 12  —  Frame Hardware Attachments (two details)
#   A — 1619A74 lift-and-turn cam latch on a bridge tab over the fixed left box (plan section).
#   B — header plate: ¼×4in bar bolted to the container's door header; the panel top EPDM compresses on it.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet12():
    fig, ax = plt.subplots(figsize=(15, 8.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(0, 470)
    ax.set_ylim(-70, 220)

    # ═══ DETAIL A — 1619A74 lift-and-turn cam latch on its BRIDGE TAB (PLAN SECTION at a latch, 1:1 mm) ═══
    #   X across (door/exterior LEFT → interior RIGHT), Yd up. The leaf free-edge stile carries a stand-off bar +
    #   6mm bridge tab back over the swing cut onto the fixed left box; the latch mounts through the tab and its
    #   cam bears on a strike doubler behind the box's interior flange, drawing the leaf outward onto its stop.
    Ax = 6
    def P(xm, ym):
        return Ax + 14 + xm, ym - 85
    def box(x0, y0, x1, y1, **kw):
        (a, b), (c, d) = P(x0, y0), P(x1, y1)
        ax.add_patch(Rectangle((a, b), c - a, d - b, **kw))
    ax.text(Ax + 92, 206, "DETAIL A — LIFT-AND-TURN CAM LATCH (McMaster 1619A74) ON A BRIDGE TAB", ha="center", fontsize=7.6, fontweight="bold", color=C_OUT, **FONT)
    ax.text(Ax + 92, 194, "plan section at a latch (looking down) · 1:1 · exterior/door LEFT → interior RIGHT", ha="center", fontsize=6.0, color=C_DIM, **FONT)
    ST, FW = BRACE_RHS, HP_FIXED_BOX_T                           # stile (2in SHS), fixed-box plate
    XP = PANEL_CORNER_T - HP_FIXED_PLY_T                         # 28 — fixed ply exterior face (= box interior flange back)
    XF = XP - FW                                                 # 24 — interior flange exterior face
    HN = HP_LATCH_HEAD_L - 10                                    # handle arm root, inside the head's outer face
    yc, xf = HP_LATCH_YD, HP_LATCH_FACE_X
    xt, xc = xf - HP_LATCH_TAB_T, xf - HP_LATCH_CAM_D
    cut, cutb = HP_STILE_YD0, HP_FIXED_BOX_YD1      # stile near face · fixed box + ply end (HP_CUT_GAP running gap, cut-seal bulb in it)
    # fixed left box (exterior flange, interior flange, strike web) + fixed ply
    box(0, 95, FW, cutb, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="///", zorder=4)
    box(XF, 95, XP, cutb, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="///", zorder=4)
    box(0, cutb - FW, XP, cutb, fc=C_STEEL, ec=C_OUT, lw=1.0, hatch="///", zorder=4)
    box(XP, 95, PANEL_CORNER_T, cutb, fc="#E8DCC0", ec=C_OUT, lw=0.8, zorder=4)
    box(0, cutb, PANEL_CORNER_T, cut, fc=C_GASKT, ec=C_OUT, lw=0.6, zorder=4)                                     # EPDM cut-seal bulb in the gap
    box(XF - HP_LATCH_STRIKE_T, yc - HP_LATCH_STRIKE_IN, XF, cutb - FW, fc="#8890A0", ec=C_OUT, lw=1.0, zorder=5)    # strike doubler
    sw = HP_LATCH_SLOT[0]
    box(XF - HP_LATCH_STRIKE_T, yc - sw / 2, PANEL_CORNER_T, yc + sw / 2, fc=BG, ec=C_OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=6)  # slot
    # leaf stile (hollow RHS) + stand-off bar + bridge tab
    box(0, cut, ST, cut + ST, fc=C_STEEL, ec=C_OUT, lw=1.3, hatch="\\\\", zorder=4)
    box(3, cut + 3, ST - 3, cut + ST - 3, fc=BG, ec=C_OUT, lw=0.5, zorder=4)
    box(ST, cut + ST - HP_LATCH_BAR_W, xt, cut + ST, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=5)
    box(xt, yc - HP_LATCH_TAB_IN, xf, cut + ST, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5)
    for (wx, wy) in ((ST, cut + ST - HP_LATCH_BAR_W), (xt, cut + ST - HP_LATCH_BAR_W)):
        a, b = P(wx, wy)
        ax.add_patch(Polygon([(a, b), (a + 4, b), (a, b - 4)], closed=True, fc=C_OUT, ec="none", zorder=7))   # fillet welds
    # latch: head (interior) · shank through tab + slot · cam behind the doubler · L-handle
    box(xc, yc - HP_LATCH_SHANK_D / 2, xt, yc + HP_LATCH_SHANK_D / 2, fc="#8A8F98", ec=C_OUT, lw=1.0, zorder=8)
    box(xf, yc - HP_LATCH_HEAD_D / 2, xf + HP_LATCH_HEAD_L, yc + HP_LATCH_HEAD_D / 2, fc="#8A8F98", ec=C_OUT, lw=1.1, zorder=8)
    box(xc - HP_LATCH_CAM_T, yc - HP_LATCH_CAM_REACH - HP_LATCH_SHANK_D / 2, xc, yc + HP_LATCH_SHANK_D / 2, fc="#7A6A9A", ec=C_OUT, lw=1.1, zorder=9)
    box(xf + HN, yc - HP_LATCH_ARM_D / 2, xf + HN + HP_LATCH_ARM_L, yc + HP_LATCH_ARM_D / 2, fc="#6E5E90", ec=C_OUT, lw=1.1, zorder=9)
    gx, gy = P(xf + HN + HP_LATCH_ARM_L, yc)
    ax.add_patch(Circle((gx, gy), HP_LATCH_ARM_D / 2, fc="#6E5E90", ec=C_OUT, lw=1.1, zorder=10))
    a, b = P(-12, cut); c, _ = P(150, cut)
    ax.plot([a, c], [b, b], color=C_CL, lw=0.8, ls=(0, (6, 3)), zorder=3)
    ax.text(c, b + 2, "SWING CUT", ha="right", va="bottom", fontsize=5.4, color=C_CL, **FONT)
    # dimensions
    draw_dim_h(ax, *[P(x, 0)[0] for x in (xt, xf)], P(0, cut + ST)[1] + 4, f"{fmt_mm(HP_LATCH_TAB_T)}", fs=5.4, font=FONT)
    draw_dim_h(ax, *[P(x, 0)[0] for x in (ST, xt)], P(0, cut + ST)[1] + 4, fmt_mm(HP_LATCH_STANDOFF), fs=5.4, font=FONT)
    draw_dim_h(ax, *[P(x, 0)[0] for x in (xc, xf)], P(0, 95)[1], f"{fmt_mm(HP_LATCH_CAM_D)} (45–55mm ADJ.)", above=False, fs=5.4, font=FONT)
    draw_dim_v(ax, P(xf + 80, 0)[0], P(0, yc)[1], P(0, cut)[1], f"{fmt_mm(cut - yc)}", fs=5.4, font=FONT)
    # leaders
    _leader(ax, *P(2, 120), Ax + 2, 2, f"FIXED LEFT BOX\n({fmt_mm(FW)} welded plate)", color=C_OUT, fs=5.6)
    _leader(ax, *P(22, 112), Ax + 34, -20, f"STRIKE DOUBLER {fmt_mm(HP_LATCH_STRIKE_T)} under the\ninterior flange — the cam bears on it", color=C_OUT, fs=5.6)
    _leader(ax, *P(34, yc + sw / 2), Ax + 150, -40, f"{fmt_num(HP_LATCH_SLOT[0])} × {fmt_mm(HP_LATCH_SLOT[1])} VERTICAL SLOT (ply + flange + doubler):\nreleased, the cam turns UP into it and the leaf swings clear", color=C_OUT, fs=5.6)
    _leader(ax, *P(12, cut + 40), Ax - 2, 168, "LEAF FREE-EDGE STILE\n(2×2×0.120in RHS)", color=C_OUT, fs=5.6)
    _leader(ax, *P(67, cut + 45), Ax + 130, 170, f"STAND-OFF BAR + {fmt_mm(HP_LATCH_TAB_T)} BRIDGE TAB\n(steel, welded to the stile; swings with the leaf)", color=C_OUT, fs=5.6)
    _leader(ax, *P(xc - 3, yc - 20), Ax - 16, 44, f"CAM ({fmt_mm(HP_LATCH_CAM_REACH)} reach) —\ndraws the leaf\nOUTWARD onto its stop", color=C_OUT, font=FONT_B, fs=5.6)
    _leader(ax, *P(xf + 50, yc + 6), Ax + 181, 115, "LIFT-AND-TURN HANDLE\n(interior face — egress)", color=C_OUT, font=FONT_B, fs=5.6)

    # ═══ DETAIL B — HEADER PLATE (section X–Z at the doorway top, at a header bolt; 1:1 mm; matches the 3D) ═══
    #   The ¼×4in plate across the frame top bolts to the inside face of the container's door header and hangs below it, its
    #   room face in the frame's landing plane, so the panel's EPDM top strip compresses on it like the vertical edges.
    Cx = 250
    Z0B = HEADER_PLATE_Z0 - HP_EPDM_W                               # detail bottom datum (Z)
    def B(xm, zm):
        return Cx + 60 + xm, zm - Z0B
    def bbox_(x0, z0, x1, z1, **kw):
        (a, b), (c, d) = B(x0, z0), B(x1, z1)
        ax.add_patch(Rectangle((a, b), c - a, d - b, **kw))
    ax.text(Cx + 85, 205, "DETAIL B — HEADER PLATE + TOP SEAL", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(Cx + 85, 192, "section at the doorway top, at a header bolt · 1:1 · exterior LEFT → interior RIGHT", ha="center", fontsize=6.2, color=C_DIM, **FONT)
    FD, FF = DOOR_FRAME_DEPTH, DOOR_FRAME_FACE
    xs, xp, xh = -HP_EPDM_GAP, HEADER_PLATE_X0, DOOR_HEADER_X_MAX      # seal face · plate back · header inside face
    zp0, zp1, zb = HEADER_PLATE_Z0, HEADER_PLATE_Z1, HEADER_PLATE_BOLT_Z
    xcut = xh - LT_FRAME_ANCHOR_L                                   # header is cut off here (its depth is not published)
    (a, b), (c, _) = B(xcut, C_HGT), B(BRACE_RHS, C_HGT)
    ax.add_patch(Rectangle((a, b), c - a, FD / 3, fc="#ECECEC", ec="none", hatch="////", lw=0, zorder=3))
    ax.plot([a, c], [b, b], color=C_OUT, lw=1.6, zorder=4)                                            # ceiling
    hw = LT_FRAME_T + 1                                             # header wall, drawn (assumed; ≥3.8mm for the rivet nut)
    bbox_(xcut, DOOR_OPENING_H, xh, C_HGT, fc="#D9C7A0", ec=C_OUT, lw=1.3, zorder=5)
    bbox_(xcut, DOOR_OPENING_H + hw, xh - hw, C_HGT - hw, fc=BG, ec=C_OUT, lw=0.5, zorder=5)
    bbox_(DOOR_FRAME_X0, Z0B, xs, zp0, fc=C_STEEL, ec=C_OUT, lw=0.9, ls=(0, (4, 2)), alpha=0.5, zorder=4)   # stile beyond
    bbox_(xp, zp0, xs, zp1, fc=C_STEEL, ec=C_OUT, lw=1.3, hatch="///", zorder=6)                       # header plate
    xhd = xs + LT_FRAME_WASHER_T
    bbox_(xh - LT_FRAME_RIVNUT_SET_L, zb - LT_FRAME_RIVNUT_BODY_D / 2, xh, zb + LT_FRAME_RIVNUT_BODY_D / 2, fc="#B8A060", ec=C_OUT, lw=0.8, zorder=6)
    bbox_(xh, zb - LT_FRAME_RIVNUT_FL_D / 2, xp, zb + LT_FRAME_RIVNUT_FL_D / 2, fc="#B8A060", ec=C_OUT, lw=0.5, zorder=6)
    bbox_(xhd - LT_FRAME_ANCHOR_L, zb - LT_FRAME_ANCHOR_D / 2, xhd, zb + LT_FRAME_ANCHOR_D / 2, fc="#6E6E78", ec=C_OUT, lw=0.8, zorder=7)
    bbox_(xs, zb - LT_FRAME_WASHER_OD / 2, xhd, zb + LT_FRAME_WASHER_OD / 2, fc="#B0B0B8", ec=C_OUT, lw=0.6, zorder=7)
    bbox_(xhd, zb - LT_FRAME_ANCHOR_HEAD_S / 2, xhd + LT_FRAME_ANCHOR_HEAD_K, zb + LT_FRAME_ANCHOR_HEAD_S / 2, fc="#3A3A42", ec=C_OUT, lw=0.8, zorder=7)
    bbox_(-HP_EPDM_GAP, PANEL_Z_TOP - HP_EPDM_W, 0, PANEL_Z_TOP, fc=C_GASKT, ec=C_OUT, lw=1.0, zorder=5)  # EPDM strip, compressed
    bbox_(0, Z0B, BRACE_RHS, LT_CAGE_TOP, fc=C_STEEL, ec=C_OUT, lw=0.8, zorder=4)                        # corner bay top beam (2×2), cut by the window
    bbox_(0, PANEL_Z_TOP - BRACE_RHS, HP_TOP_RAIL_D, PANEL_Z_TOP, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5)  # leaf top rail (2×1 on edge)
    xdv = B(xcut, 0)[0] - 5
    for z in (zp0, DOOR_OPENING_H, zb, zp1):
        ax.plot([xdv - FD / 2, B(xp, 0)[0]], [B(0, z)[1]] * 2, color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=8)
    draw_dim_v(ax, xdv - FD / 2, *[B(0, z)[1] for z in (zp0, zp1)], fmt_stock(HEADER_PLATE_H), fs=5.6, font=FONT, right=False)
    draw_dim_v(ax, xdv, *[B(0, z)[1] for z in (zp0, DOOR_OPENING_H)], fmt_mm(DOOR_OPENING_H - zp0), fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, xdv, *[B(0, z)[1] for z in (DOOR_OPENING_H, zb)], fmt_mm(zb - DOOR_OPENING_H), fs=5.6, font=FONT, right=True)
    _yE = B(0, PANEL_Z_TOP - HP_EPDM_W)[1] - 6
    draw_dim_h(ax, *[B(x, 0)[0] for x in (xs, 0)], _yE, "", fs=5.6, font=FONT, above=False)
    _leader(ax, B(xs / 2, 0)[0], _yE, B(DOOR_FRAME_X0, 0)[0] - FD, _yE - 10, f"{fmt_mm(HP_EPDM_GAP)} EPDM", fs=5.6)
    lx = Cx + 146
    _leader(ax, *B(xs, zp1 - 4), lx, 158, f"HEADER PLATE {fmt_in(HEADER_PLATE_T)[:-2]} × {fmt_in(HEADER_PLATE_H)} A36 flat bar\n× {fmt_mm(DOOR_FRAME_W)}, welded to the stile tops", color=C_OUT, fs=6)
    _leader(ax, *B(xhd + LT_FRAME_ANCHOR_HEAD_K, zb), lx, 134, f"{HEADER_PLATE_BOLT_N}× M10×{LT_FRAME_ANCHOR_L} (91280A642) + washer into\nM10 rivet nuts 95105A207, @{HEADER_PLATE_BOLT_P}mm ({HEADER_PLATE_BOLT_P - HEADER_PLATE_BOLT_IN}mm at the ends);\nheads {fmt_mm(zb - LT_FRAME_WASHER_OD / 2 - PANEL_Z_TOP)} above the leaf top", color=C_OUT, fs=6)
    _leader(ax, *B(-HP_EPDM_GAP / 2, PANEL_Z_TOP - HP_EPDM_W / 2), lx, 92,
            f"{fmt_shape(HP_EPDM_W, HP_EPDM_T)} EPDM\non the leaf top rail, compressed\nto {fmt_mm(HP_EPDM_GAP)} on the plate, full width", color=C_OUT, fs=6)
    _leader(ax, *B(HP_TOP_RAIL_D / 2, PANEL_Z_TOP - BRACE_RHS / 2), lx, 58, f"leaf top rail (2×1 RHS on edge)\npanel top Z{fmt_num(PANEL_Z_TOP)}", color=C_OUT, fs=6)
    _leader(ax, *B(DOOR_FRAME_X0 + FD / 3, Z0B + 12), lx, 28, "stile beyond, top end capped", color=C_DIM, fs=6)
    ax.text(B(xcut, 0)[0] + 3, B(0, C_HGT)[1] - 14, "container DOOR\nHEADER (assumed)", ha="left", va="top", fontsize=5.6, color=C_OUT, zorder=9, bbox=tbs_drawing.LBL_BG, **FONT)
    ax.text(Cx + 96, -24, f"The header must stop at least {math.ceil(-xh)}mm outboard of the panel plane (X0): MEASURE. Bed the plate in Sikaflex-1a.\n"
            f"The plate clears the drum cage top (Z{fmt_num(LT_CAGE_TOP)}) by {fmt_mm(zp0 - LT_CAGE_TOP)}; the bottom edge seals on the pull-out apron (Sheet 16).",
            ha="center", fontsize=6, color=C_DIM, **FONT)

    title_block(ax, f"SHEET 12 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="DOOR-FRAME HARDWARE — CAM LATCH · HEADER PLATE",
                scale_note="ENLARGED DETAILS · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet12.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet12.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 13  —  Fan-B ply band: frame tabs (Detail B) + the near skins' bottom edge on the band (Detail C)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet13():
    from tbs_constants import (HP_BAND_TAB_T, HP_BAND_TAB_L, HP_BAND_TAB_H, HP_BAND_TAB_BOLT, HP_BAND_CLEAT_T,
                               HP_BAND_CLEAT_H, FAN_B_BAND_W, FAN_B_BAND_W_CUT, PANEL_FAN_BAND_Z, HP_UCH_W, HP_UCH_H,
                               HP_UCH_T, HP_UCH_LEG, HP_SKIN_STANDOFF, HP_FELT_T, HP_FELT_W, HP_CORNER_BAYS, hp_skin_gap)
    fig, ax = plt.subplots(figsize=(19, 10.8))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(0, 450)
    ax.set_ylim(-95, 250)
    WL = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)

    # ── DETAIL B — plan section through a tab: X (exterior → interior) left → right, Yd up the page ──
    R, PLY, T, L, B = BRACE_RHS, PANEL_FAN_PLY_T, HP_BAND_TAB_T, HP_BAND_TAB_L, HP_BAND_TAB_BOLT
    g = (FAN_B_BAND_W - FAN_B_BAND_W_CUT) / 2                       # ply edge → member face
    bx0, byy = 70, 40
    def dB(x, y): return (bx0 + x, byy + y)
    ax.text(bx0 + 60, 200, "DETAIL B — PLY BAND → FRAME TAB", ha="center", fontsize=10, fontweight="bold", color=C_OUT, **FONT)
    ax.text(bx0 + 60, 188, "flat steel tab welded to the stile / jamb + pronged captive tee-nut", ha="center", fontsize=7, color=C_DIM, **FONT)
    ax.text(bx0 + 60, 180, "PLAN SECTION through a tab (stile shown; the jamb is the mirror)", ha="center", fontsize=6.6, color=C_DIM, **FONT)
    ax.add_patch(Rectangle(dB(0, 0), R, R, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=5))           # stile RHS
    ax.add_patch(Rectangle(dB(3, 3), R - 6, R - 6, fc=BG, ec=C_OUT, lw=0.5, zorder=5))
    ax.add_patch(Rectangle(dB(0, R + g), PLY, 60, fc=C_WOOD, ec=C_OUT, lw=1.3, zorder=5))                  # ply, in the bay
    ax.add_patch(Rectangle(dB(PLY, R), T, L, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=6))                      # tab, on the ply's interior face
    ax.add_patch(Polygon([dB(PLY + T, R), dB(PLY + T + 6, R), dB(PLY + T, R + 6)], closed=True, fc=C_OUT, ec="none", zorder=7))
    ax.add_patch(Rectangle(dB(0, R + B - TEENUT_M8_FLANGE_D / 2), TEENUT_M8_FLANGE_T, TEENUT_M8_FLANGE_D, fc="#A8763A", ec=C_OUT, lw=0.8, zorder=8))   # tee-nut flange, counterbored flush
    ax.add_patch(Rectangle(dB(TEENUT_M8_FLANGE_T, R + B - TEENUT_M8_BARREL_D / 2), TEENUT_M8_BARREL_L, TEENUT_M8_BARREL_D, fc="#A8763A", ec=C_OUT, lw=0.8, zorder=8))
    _draw_bolt(ax, *dB(PLY + T - 10, R + B), 20, d=8, vertical=False, head=1, end="tapped", zb=9)
    ax.plot([bx0 - 10, bx0 + PLY + 10], [byy + R + g + 60] * 2, color=C_DIM, lw=0.6, ls=(0, (8, 3)))
    ax.text(bx0 - 22, byy - 6, "EXTERIOR", ha="center", fontsize=6.2, color=C_DIM, **FONT)
    ax.text(bx0 + R + 22, byy - 6, "INTERIOR", ha="center", fontsize=6.2, color=C_DIM, **FONT)
    _leader(ax, *dB(R / 2, 6), bx0 - 40, byy + 20, "free-edge stile\n2×2×0.120in RHS", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, *dB(PLY / 2, R + 50), bx0 - 40, byy + 130, f"{fmt_mm(PLY)} Fan-B ply (bare),\nexterior face FLUSH with\nthe frame's (Sheet 11)", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, *dB(PLY + T / 2, R + L - 4), bx0 + 110, byy + 120, f"tab {fmt_mm(T)} × {fmt_mm(L)} × {fmt_mm(HP_BAND_TAB_H)} steel,\nWELDED to the stile face,\nlies on the ply's interior face", color=C_OUT, font=FONT_B, fs=6.2)
    _leader(ax, *dB(PLY + T + 3, R + 3), bx0 + 110, byy + 20, "fillet weld\n(interior side)", color=C_OUT, fs=6.2)
    _leader(ax, *dB(PLY + T + 3, R + B), bx0 + 110, byy + 78, "M8 × 20mm hex bolt from\nthe INTERIOR, head on the tab", color=C_OUT, font=FONT_B, fs=6.2)
    _leader(ax, *dB(0.7, R + B + 10), bx0 - 40, byy + 88, "M8 pronged TEE-NUT set from\nthe exterior face, flange\ncounterbored flush", color=C_OUT, font=FONT_B, fs=6.2, ha="right")
    draw_dim_h(ax, dB(0, 0)[0], dB(PLY, 0)[0], byy - 16, fmt_mm(PLY), above=False, fs=5.6, font=FONT)
    draw_dim_h(ax, dB(PLY, 0)[0], dB(PLY + T, 0)[0], byy - 16, fmt_mm(T), above=False, fs=5.6, font=FONT)
    draw_dim_h(ax, dB(0, 0)[0], dB(R, 0)[0], byy - 28, f"{fmt_in(R)} RHS", above=False, fs=5.6, font=FONT)
    xd = dB(PLY + T + 18, 0)[0]
    draw_dim_v(ax, xd, dB(0, R)[1], dB(0, R + B)[1], fmt_mm(B), fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, xd + 14, dB(0, R)[1], dB(0, R + L)[1], fmt_mm(L), fs=5.6, font=FONT, right=True)
    ax.plot([dB(PLY + T, 0)[0], xd + 14], [dB(0, R + L)[1]] * 2, **WL)
    ax.plot([dB(PLY + T + 10, 0)[0], xd], [dB(0, R + B)[1]] * 2, **WL)

    # ── COMPANION — view along the bolt axis from the interior ──
    def hexpts(cx0, cy0, r):
        return [(cx0 + r * math.cos(math.radians(60 * k + 30)), cy0 + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    vby = -74
    def vB(x, y): return (bx0 + x, vby + y)
    ax.text(bx0 + 45, vby + 62, "FROM THE INTERIOR — along the bolt axis", ha="center", fontsize=7.5, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle(vB(R + g - 20, -4), 95, 56, fc=C_WOOD, ec=C_OUT, lw=1.0, ls=(0, (4, 2)), zorder=3))   # ply behind
    ax.add_patch(Rectangle(vB(-20, -4), R, 56, fc=C_STEEL, ec=C_OUT, lw=1.3, hatch="///", zorder=4))  # stile face
    ax.add_patch(Rectangle(vB(R - 20, 4), L, HP_BAND_TAB_H, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))             # tab face-on
    ax.add_patch(Polygon([vB(R - 20, 4), vB(R - 20 + 5, 4), vB(R - 20 + 5, 44), vB(R - 20, 44)], closed=True, fc=C_OUT, ec="none", zorder=6))
    hx, hy = vB(R - 20 + B, 24)
    ax.add_patch(Polygon(hexpts(hx, hy, 6.5), closed=True, fc="#8A8F98", ec=C_OUT, lw=1.1, zorder=7))
    ax.add_patch(Circle((hx, hy), 2.2, fc="#606568", ec="none", zorder=8))
    _leader(ax, hx, hy, *vB(133, 40), "M8 head\non the tab", color=C_OUT, font=FONT_B, fs=6.0, ha="left")
    _leader(ax, *vB(-10, 30), *vB(-40, 50), "stile", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, *vB(R - 18, 10), *vB(-40, 4), "weld along the\ntab end", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, *vB(110, 0), *vB(133, 8), "ply (beyond)", color=C_OUT, fs=6.0, ha="left")
    draw_dim_v(ax, vB(R - 20 + L + 8, 0)[0], vB(0, 4)[1], vB(0, 44)[1], fmt_mm(HP_BAND_TAB_H), fs=5.6, font=FONT, right=True)

    # ── DETAIL C — vertical section at the band top, mid-bay: the near skins' bottom channels land on the band ──
    nb = HP_CORNER_BAYS[0]
    gz = hp_skin_gap(nb[4] - nb[3] + 2 * HP_UCH_LEG)
    Z0 = PANEL_FAN_BAND_Z
    cx0, cz0 = 330, 70
    def dC(x, z): return (cx0 + x, cz0 + (z - Z0))
    ax.text(cx0 + 20, 200, "DETAIL C — NEAR SKINS' BOTTOM EDGE ON THE BAND", ha="center", fontsize=10, fontweight="bold", color=C_OUT, **FONT)
    ax.text(cx0 + 20, 188, "vertical section, mid-bay · exterior left → interior right", ha="center", fontsize=7, color=C_DIM, **FONT)
    zlo, zhi = Z0 - 70, Z0 + 70
    ax.add_patch(Rectangle(dC(0, zlo), PLY, Z0 - zlo, fc=C_WOOD, ec=C_OUT, lw=1.3, zorder=4))
    ax.add_patch(Rectangle(dC(PLY, Z0 - HP_BAND_CLEAT_H), HP_BAND_CLEAT_T, HP_BAND_CLEAT_H, fc="#D8BC88", ec=C_OUT, lw=1.3, hatch="//", zorder=4))
    _draw_bolt(ax, *dC(19, Z0 - HP_BAND_CLEAT_H / 2), 38, d=4, vertical=False, head=-1, end="point", csk=True, zb=8)
    for sg, xf in ((-1, 0), (1, R)):
        xo = xf if sg > 0 else xf - HP_UCH_W
        ax.add_patch(Rectangle(dC(xo, Z0 - HP_UCH_H), HP_UCH_W, HP_UCH_T, fc=C_ALUM, ec=C_OUT, lw=0.9, zorder=6))
        for xl in ((xf - HP_UCH_T, xo) if sg < 0 else (xf, xo + HP_UCH_W - HP_UCH_T)):
            ax.add_patch(Rectangle(dC(xl, Z0 - HP_UCH_H), HP_UCH_T, HP_UCH_H, fc=C_ALUM, ec=C_OUT, lw=0.9, zorder=6))
        ax.add_patch(Rectangle(dC(xo + HP_UCH_W - HP_UCH_T - HP_FELT_T if sg > 0 else xo + HP_UCH_T, Z0 - HP_FELT_W), HP_FELT_T, HP_FELT_W, fc=C_OUT, ec="none", zorder=6))
        ax.plot([dC(xf, 0)[0]] * 2, [dC(0, Z0 - HP_UCH_H)[1], dC(0, Z0)[1]], color="#D4A017", lw=2.0, zorder=7)
        xs = xf + HP_SKIN_STANDOFF if sg > 0 else xf - HP_SKIN_STANDOFF - PANEL_SKIN_T
        ax.add_patch(Rectangle(dC(xs, Z0 - HP_UCH_LEG + gz), PANEL_SKIN_T, zhi - (Z0 - HP_UCH_LEG + gz), fc=C_PLASTIC, ec=C_OUT, lw=0.9, zorder=5))
    ax.plot([dC(-25, 0)[0], dC(R + 25, 0)[0]], [dC(0, zlo)[1]] * 2, color=C_DIM, lw=0.6, ls=(0, (8, 3)))
    ax.plot([dC(-25, 0)[0], dC(R + 45, 0)[0]], [dC(0, Z0)[1]] * 2, **WL)
    ax.text(dC(R + 47, 0)[0], dC(0, Z0)[1], f"Z{fmt_num(Z0)} band top", va="center", fontsize=6, color=C_DIM, **FONT)
    _leader(ax, *dC(PLY / 2, zlo + 25), cx0 - 60, cz0 - 50, f"{fmt_mm(PLY)} Fan-B ply", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, *dC(PLY + HP_BAND_CLEAT_T - 6, Z0 - HP_BAND_CLEAT_H + 6), cx0 + 75, cz0 - 55,
            f"CLEAT {fmt_mm(HP_BAND_CLEAT_T)} × {fmt_stock(HP_BAND_CLEAT_H)} × {fmt_mm(FAN_B_BAND_W_CUT)}\n— a 2×4 ripped; G/flex-glued to the\nply, face FLUSH with the frame's\ninterior face", color=C_OUT, font=FONT_B, fs=6.2, ha="left")
    _leader(ax, *dC(-4, Z0 - HP_BAND_CLEAT_H / 2), cx0 - 60, cz0 - 15, "4× #8 × 1-1/4in flat-head wood\nscrew from the exterior face", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, *dC(-HP_UCH_W / 2, Z0 - HP_UCH_H + 1), cx0 - 60, cz0 + 25, "9001K936 channel — inner leg\nG/flex-bonded to the PLY face", color=C_OUT, font=FONT_B, fs=6.2, ha="right")
    _leader(ax, *dC(R + HP_UCH_W / 2, Z0 - HP_UCH_H + 1), cx0 + 75, cz0 + 25, "9001K936 channel — inner leg\nG/flex-bonded to the CLEAT face", color=C_OUT, font=FONT_B, fs=6.2, ha="left")
    _leader(ax, *dC(R + HP_SKIN_STANDOFF + 1.5, Z0 + 50), cx0 + 75, cz0 + 58, "1/8in HDPE skins float in the\nchannels, as every edge (Sheet 20);\nblack felt on the outer legs", color=C_OUT, fs=6.2, ha="left")
    draw_dim_h(ax, dC(0, 0)[0], dC(PLY, 0)[0], dC(0, zhi)[1] + 10, fmt_mm(PLY), fs=5.6, font=FONT)
    draw_dim_h(ax, dC(PLY, 0)[0], dC(R, 0)[0], dC(0, zhi)[1] + 10, fmt_mm(HP_BAND_CLEAT_T), fs=5.6, font=FONT)
    draw_dim_h(ax, dC(0, 0)[0], dC(R, 0)[0], dC(0, zhi)[1] + 22, f"{fmt_in(R)} frame depth", fs=5.6, font=FONT)
    draw_dim_v(ax, dC(R + 30, 0)[0], dC(0, Z0 - HP_BAND_CLEAT_H)[1], dC(0, Z0)[1], fmt_stock(HP_BAND_CLEAT_H), fs=5.6, font=FONT, right=True)
    ax.plot([dC(R, 0)[0], dC(R + 30, 0)[0]], [dC(0, Z0 - HP_BAND_CLEAT_H)[1]] * 2, **WL)

    draw_notes(ax, [
        "PLY BAND → FRAME",
        f"1. The band sits in the near corner bay on the bottom beam, {fmt_mm(g)} clear of the stile + jamb each side, exterior face flush with the frame's.",
        f"2. 6 tabs, 3 on the stile + 3 on the jamb (Z from the band bottom: Sheet 11). Weld them with the ply clamped in place so each tab bears on it.",
        "3. Bond the near skins' bottom channels with G/flex 650 (aluminum → wood); every other channel edge is DP8010 on primed steel (Sheet 20).",
    ], 248, -45, spacing=5, fs=6.4, title_fs=7.0, width=205, wrap=95, color=C_OUT, title_color=C_OUT, border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 13 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FAN-B PLY BAND — FRAME TABS (B) + THE NEAR SKINS' BOTTOM EDGE (C)",
                scale_note="SECTIONS TO SCALE (≈1:1) · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet13.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet13.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 14  —  Frame → Pivot-Post Connection (how the swinging frame is secured
#   to the moving hub that rides the fixed Ø89 post). LEFT: elevation of the hub +
#   3 welded hinge brackets. RIGHT: enlarged plan section of one bracket — the plate
#   is fillet-welded to BOTH the hub tube and the frame jamb (all-welded weldment;
#   no bolts through the closed jamb, which can't be back-tightened).
# ═══════════════════════════════════════════════════════════════════════════════
def sheet14():
    from tbs_constants import (PIVOT_X, PIVOT_HUB_OD, HP_STILE_X0, HP_STILE_W, HP_HINGE_BRKT_ZS, HP_HINGE_BRKT_H,
                               HP_HINGE_BRKT_L, PANEL_FLOOR_GAP_SIDE)
    HGT = C_HGT
    RH, RP = PIVOT_HUB_OD / 2, PIVOT_POST_OD / 2
    SX = PIVOT_X - HP_STILE_X0 - HP_STILE_W                        # pivot axis → stile inboard face (125)
    fig, ax = plt.subplots(figsize=(16, 16))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-300, 1470)
    ax.set_ylim(-320, HGT + 220)

    # ── LEFT: elevation — hub tube + 3 hinge brackets welded on, tying to the stile (true distances from the axis)
    cx = 120
    ax.plot([cx, cx], [-30, HGT + 30], color=C_CL, lw=0.8, ls=(0, (8, 4)), zorder=2)
    ax.add_patch(Rectangle((cx - RH, PIVOT_HUB_Z[0]), 2 * RH, PIVOT_HUB_Z[1] - PIVOT_HUB_Z[0], fc=C_ALUM, ec=C_OUT, lw=1.2, alpha=0.5, zorder=4))   # moving hub tube
    ax.add_patch(Rectangle((cx - RP, FLOOR_PLATE_T), 2 * RP, HGT - FLOOR_PLATE_T, fc=BG, ec=C_OUT, lw=0.4, zorder=4.5))                         # fixed post, floor→roof
    ax.add_patch(Rectangle((cx + SX, PANEL_FLOOR_GAP_SIDE), HP_STILE_W, HP_CORNER_Z_TOP - PANEL_FLOOR_GAP_SIDE, fc=C_STEEL, ec=C_OUT, lw=1.1, alpha=0.85, zorder=3))   # leaf pivot-edge stile
    for z in HP_HINGE_BRKT_ZS:
        ax.add_patch(Rectangle((cx + RH, z), HP_HINGE_BRKT_L, HP_HINGE_BRKT_H, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=5))   # hinge bracket (welded hub↔stile)
        for jz in (z, z + HP_HINGE_BRKT_H):                                                                        # weld ticks at the stile
            ax.add_patch(Polygon([(cx + SX, jz), (cx + SX - 8, jz), (cx + SX, jz + (6 if jz == z else -6))], closed=True, fc=C_OUT, ec="none", zorder=7))
    _leader(ax, cx - (RH + RP) / 2, 1400, cx - 275, 1500, f"MOVING HUB TUBE ({fmt_dia(PIVOT_HUB_OD)})\nrides the fixed {fmt_in(PIVOT_POST_OD)} ({fmt_dia(PIVOT_POST_OD)}) post\n(Sheet 10)", color=C_OUT, fs=6.5)
    _leader(ax, cx + RH + HP_HINGE_BRKT_L / 2, HP_HINGE_BRKT_ZS[0], cx - 250, 500, "3× HINGE BRACKET\nwelded to hub + stile", color=C_OUT, font=FONT_B, fs=6.5)
    _leader(ax, cx + SX + HP_STILE_W, 2000, cx + 550, 2200, "LEAF PIVOT-EDGE STILE\n(2×2 RHS — TRAVELS with\nthe leaf)", color=C_OUT, font=FONT_B, fs=6.5)
    ax.text(cx + 40, HGT + 130, "ELEVATION — 3 brackets up the hub", ha="center", fontsize=8.5, fontweight="bold", color=C_OUT, **FONT)
    # dim_v — bracket bottoms ordinate from the floor (Z0) + the bracket height
    _lsr = cx + SX + HP_STILE_W                                  # just right of the stile
    ax.plot([cx - RH, _lsr + 20], [0, 0], color=C_OUT, lw=1.0, zorder=2)   # floor baseline
    ax.text(cx - 200, 0, "FLOOR (Z0)", fontsize=6, color=C_DIM, va="center", ha="left", **FONT)
    for i, z in enumerate(HP_HINGE_BRKT_ZS):
        ax.plot([cx + SX, _lsr + i * 40], [z, z], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)  # witness to the bracket bottom
        draw_dim_v(ax, _lsr + i * 40 + 20, 0, z, f"{fmt_mm(z)}", fs=6.2, font=FONT, right=True)
    draw_dim_v(ax, cx - RH - 30, HP_HINGE_BRKT_ZS[2], HP_HINGE_BRKT_ZS[2] + HP_HINGE_BRKT_H, fmt_mm(HP_HINGE_BRKT_H), fs=6.0, font=FONT)
    draw_dim_h(ax, cx, cx + SX, 150, f"{fmt_mm(SX)} axis → stile", fs=6.0, font=FONT, above=False, lbl_bg=True)

    # ── RIGHT: plan section through one bracket (true shape, mm about the pivot axis; +x toward the stile = −X, as in
    #    the elevation; +y = +Yd drawn DOWN the page so the plan is seen from above — the near-wall side is up) ──
    ox, oy, s = 640, 900, 3.4
    def d(x, y): return (ox + x * s, oy - y * s)
    ax.text(ox + 80 * s, oy + 110 * s, "DETAIL — HINGE BRACKET (plan section, looking down)", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Circle(d(0, 0), RH * s, fc=C_ALUM, ec=C_OUT, lw=1.3, alpha=0.6, zorder=4))          # moving hub tube
    ax.add_patch(Circle(d(0, 0), RP * s, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))                     # FIXED post
    ys = [-HP_STILE_W + HP_STILE_W * i / 12 for i in range(13)]
    br = [d(SX, -HP_STILE_W)] + [d(math.sqrt(RH ** 2 - y ** 2), y) for y in ys] + [d(SX, 0)]
    ax.add_patch(Polygon(br, closed=True, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=6))                    # bracket, saddle-cut to the tube
    ax.add_patch(Rectangle(d(SX, 0), HP_STILE_W * s, HP_STILE_W * s, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=5))   # stile
    ax.add_patch(Rectangle(d(SX + 3, -3), (HP_STILE_W - 6) * s, (HP_STILE_W - 6) * s, fc=BG, ec=C_OUT, lw=0.5, zorder=5))  # stile bore
    ax.plot([d(-RH - 15, 0)[0], d(SX + HP_STILE_W + 25, 0)[0]], [oy, oy], color=C_CL, lw=0.7, ls=(0, (8, 3, 2, 3)), zorder=8)   # pivot line
    ax.text(*d(SX + HP_STILE_W + 25, 0), "pivot line", fontsize=6, color=C_CL, va="center", **FONT)
    for wy, sgn in ((-HP_STILE_W, 1), (0, -1)):                                                         # fillet welds bracket→stile
        ax.add_patch(Polygon([d(SX, wy), d(SX, wy + sgn * 4), d(SX - 4, wy)], closed=True, fc=C_OUT, ec="none", zorder=7))
    _leader(ax, *d(-RH * 0.7, -RH * 0.7), ox - 50, oy + 78 * s, f"moving hub tube {fmt_dia(PIVOT_HUB_OD)}\n(welded to the bracket's\nsaddle-cut end)", color=C_OUT, fs=6.5)
    _leader(ax, *d(0, RP * 0.5), ox - 75, oy - 75 * s, f"FIXED post {fmt_in(PIVOT_POST_OD)} ({fmt_dia(PIVOT_POST_OD)})", color=C_OUT, fs=6.5)
    _leader(ax, *d(SX + HP_STILE_W / 2, -HP_STILE_W), ox + 150 * s, oy + 80 * s, "LEAF PIVOT-EDGE STILE\n(2×2 RHS)", color=C_OUT, font=FONT_B, fs=6.5)
    draw_dim_h(ax, d(RH, 0)[0], d(SX, 0)[0], oy - 18 * s, f"{fmt_mm(HP_HINGE_BRKT_L)} on the pivot line", fs=5.8, font=FONT, above=False)
    draw_dim_h(ax, d(0, 0)[0], d(SX, 0)[0], oy - 36 * s, f"{fmt_mm(SX)}", fs=5.8, font=FONT, above=False)
    draw_dim_v(ax, d(SX + HP_STILE_W, 0)[0] + 40, d(0, -HP_STILE_W)[1], oy, f"{fmt_mm(HP_STILE_W)} bracket\n= stile", fs=5.8, font=FONT, right=True)

    draw_notes(ax, [
        "NOTES:",
        "Each bracket is a solid steel block the stile's width, on the near-wall side of the pivot line; its hub end "
        "is saddle-cut to the tube and FILLET-WELDED to it, its other end to the leaf's PIVOT-EDGE STILE — so the hub "
        "+ leaf frame + drum cage swing as ONE weldment about the fixed post. No bolts pass through the closed stile; "
        "all-welded steel.",
        ], ox - 40 * s, oy - 130 * s, spacing=10, fs=6.0, width=850, font=FONT)

    title_block(ax, f"SHEET 14 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FRAME → PIVOT-POST CONNECTION (hub hinge bracket)",
                scale_note="ELEVATION + ENLARGED DETAIL · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.055)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet14.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet14.png saved")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 15  —  Bottom Clearance Cross-Section (Yd–Z), walkway grate lifted out.
#   The HARD-LIMIT envelope for the swinging panel's bottom edge in transport: it must
#   clear the BARE wall-cantilever bracket legs (Z180 std / Z200 widened) at the near+far
#   side walls AND the left walkway's fixed floor-leg cantilever posts (top Z115). Derived rule:
#   15mm clearance over the tallest obstacle at each Yd → center bottom Z130, stepped side
#   bottoms Z195. Reconciles the 2D set with the stepped-frame bottom seen in the 3D model.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet15():
    from tbs_constants import (PANEL_FLOOR_GAP as P_CTR, PANEL_FLOOR_GAP_SIDE as P_SIDE,
                               PANEL_CORNER_YD_L as jL, PANEL_CORNER_YD_R as jR, WALKWAY_ARM_REACH,
                               WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_BRACKET_H as WALL_LEG,
                               WALKWAY_WIDE_BRACKET_H as WALL_LEG_W, WALKWAY_BRACKET_ARM_Z0 as ARM_BOT,
                               PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, PROC_TRAY_RIM,
                               PROC_TRAY_FLOOR_Z_LOW, LT_CAGE_BOT, LT_BBEAM_Z1,
                               DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, LEFT_WK_CANT_LEG_YDS, left_wk_leg)
    WID       = PW
    ARM_TOP   = WALKWAY_H - WALKWAY_GRATE_T      # 115 — grate seat / arm top
    CLR       = P_CTR - ARM_TOP                  # 60 — clearance over the arm/post tops (= P_SIDE − WALL_LEG)
    TRAY_FLR  = PROC_TRAY_FLOOR_Z_LOW            # 20 — tray floor
    TRAY_RIM  = TRAY_FLR + PROC_TRAY_RIM         # 70 — fixed tray rim TOP
    POST_CLR  = LT_CAGE_BOT - ARM_TOP            # 15 — drum-cage bottom over the floor-leg POSTS (Z115) — sets the cage bottom
    TRAY_CLR  = LT_CAGE_BOT - TRAY_RIM           # 60 — drum-cage bottom over the fixed tray rim (Z70)
    BREAK_Z   = 480

    fig, ax = plt.subplots(figsize=(22, 8))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-370, WID + 520)
    ax.set_ylim(-215, 605)

    ax.text(WID / 2, 565, "BOTTOM CLEARANCE CROSS-SECTION  (Yd–Z · looking toward the cargo door)",
            ha="center", fontsize=11, fontweight="bold", color=C_OUT, **FONT)
    ax.text(WID / 2, 540, "transport: walkway grate LIFTED OUT; the FIXED tray stays — the swinging panel + drum-cage bottom must clear both",
            ha="center", fontsize=7.5, color=C_DIM, **FONT)

    # floor + side walls
    ax.plot([-310, WID + 310], [0, 0], color=C_OUT, lw=1.6, zorder=2)
    ax.text(WID + 305, -4, "FLOOR Z0", va="top", ha="right", fontsize=6.5, color=C_DIM, **FONT)
    for wx, lbl, ha_ in ((0, "NEAR WALL", "right"), (WID, "FAR WALL", "left")):
        ax.plot([wx, wx], [0, 505], color=C_OUT, lw=2.4, zorder=2)
        ax.text(wx + (-8 if ha_ == "right" else 8), 500, f"{lbl} (Yd{wx})", rotation=90,
                va="top", ha=ha_, fontsize=6.5, color=C_DIM, **FONT)

    # processing tray (center pan) — FIXED/installed; floor Z20, rim TOP Z70 (the governing swing obstacle)
    ax.add_patch(Rectangle((PROC_TRAY_YD_NEAR, TRAY_FLR), PROC_TRAY_YD_FAR - PROC_TRAY_YD_NEAR, PROC_TRAY_RIM,
                           fc="#DCEAF5", ec=C_OUT, lw=1.0, zorder=2))
    ax.text(560, TRAY_FLR + PROC_TRAY_RIM / 2,
            f"PROCESSING TRAY — FIXED  (rim top Z{TRAY_RIM})", ha="center", va="center", fontsize=6.0, color="#2A5A80", **FONT, zorder=10)

    # ── wall-cantilever brackets (near + far) — vertical leg to Z180 std / Z200 widened; arm Z90–115 ──
    def wall_bracket(x_wall, sign):
        legw = 44
        x0 = x_wall if sign > 0 else x_wall - legw
        ax.add_patch(Rectangle((x0, 0), legw, WALL_LEG, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=4))
        ax.add_patch(Rectangle((x0, WALL_LEG), legw, WALL_LEG_W - WALL_LEG, fc="none", ec=C_STEEL,
                               lw=1.0, ls=(0, (4, 2)), zorder=4))       # widened-leg extension to Z200 (dashed)
        arm_x = x_wall if sign > 0 else x_wall - WALKWAY_ARM_REACH
        ax.add_patch(Rectangle((arm_x, ARM_BOT), WALKWAY_ARM_REACH, ARM_TOP - ARM_BOT, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=4))
    wall_bracket(0, +1)
    wall_bracket(WID, -1)
    _leader(ax, 22, WALL_LEG, 230, 400,
           f"NEAR side-wall bracket\n(fixed): leg Z{WALL_LEG},\narm Z{round(ARM_BOT)}–{ARM_TOP}", color=C_OUT, fs=6.2)
    _leader(ax, WID - 22, WALL_LEG, WID - 230, 400, "FAR side-wall bracket\n(fixed, mirror)", color=C_OUT, fs=6.2)

    # ── left walkway FLOOR-LEG cantilever posts (Yd 250..2110) — fixed; only the grate lifts out ──
    for yd in LEFT_WK_CANT_LEG_YDS:
        pw, fw = left_wk_leg(yd)
        ax.add_patch(Rectangle((yd - pw / 2, 0), pw, ARM_BOT, fc=C_STEEL, ec=C_OUT, lw=0.9, zorder=3))
        ax.add_patch(Rectangle((yd - fw / 2, 0), fw, 8, fc=C_STEEL, ec=C_OUT, lw=0.7, zorder=3))     # foot plate
        ax.add_patch(Rectangle((yd - pw / 2, ARM_BOT), pw, ARM_TOP - ARM_BOT, fc=C_STEEL, ec=C_OUT, lw=0.7, zorder=3))
    _leader(ax, 1180, ARM_TOP, 1450, -100,
           f"LEFT walkway FLOOR-LEG cantilevers — FIXED, bolted down (×{len(LEFT_WK_CANT_LEG_YDS)} @ Yd {'/'.join(str(y) for y in LEFT_WK_CANT_LEG_YDS)})\nonly the grate lifts out; the posts stay — top Z{ARM_TOP}", color=C_OUT, fs=6.4)

    # ── walkway grate — LIFTED OUT (ghost dashed at Z115..140) ──
    ax.add_patch(Rectangle((0, ARM_TOP), WID, WALKWAY_GRATE_T, fc="#EEEEEE", ec=C_DIM,
                           lw=1.0, ls=(0, (5, 3)), alpha=0.45, zorder=2))
    ax.text(WID * 0.15, ARM_TOP + WALKWAY_GRATE_T - 20, f"WALKWAY GRATE — LIFTED OUT (ghosted, Z{ARM_TOP}–{WALKWAY_H})",
            ha="center", va="bottom", fontsize=5.5, color=C_DIM, style="italic", **FONT, zorder=6)

    # ── DRUM-CAGE lower beam — SWEPT transport position (ghosted): the panel+drum swing across the
    #    container, so the cage bottom (Z130) passes over the FIXED floor-leg posts (Z115) + tray (Z70).
    #    The floor gap is 217 so LT_CAGE_BOT clears the tallest (the posts) by POST_CLR. ──
    ax.add_patch(Rectangle((DRUM_CAGE_YD_L, LT_CAGE_BOT), DRUM_CAGE_YD_R - DRUM_CAGE_YD_L,
                           LT_BBEAM_Z1 - LT_CAGE_BOT, fc="#E0C8C8", ec="#803030", lw=1.4, ls=(0, (5, 3)), zorder=8))
    ax.text((DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, (LT_CAGE_BOT + LT_BBEAM_Z1) / 2,
            f"DRUM CAGE lower beam — SWEPT (Z{fmt_num(LT_CAGE_BOT)}–{int(LT_BBEAM_Z1)})", ha="center", va="center",
            fontsize=6.2, fontweight="bold", color="#803030", **FONT, zorder=9)
    _leader(ax, 1450, LT_CAGE_BOT, 1780, 360,
           f"{fmt_mm(POST_CLR)} CLR — cage bottom (Z{fmt_num(LT_CAGE_BOT)}) over the\nfloor-leg POSTS (Z115) — sets the cage bottom\n(clears the fixed tray rim Z70 by {fmt_mm(TRAY_CLR)})", color="#B00", font=FONT_B, fs=6.2)

    # ── HINGE PANEL bottom profile (stepped): center Z217, sides Z282 ──
    panel = [(0, P_SIDE), (jL, P_SIDE), (jL, P_CTR), (jR, P_CTR), (jR, P_SIDE),
             (WID, P_SIDE), (WID, BREAK_Z), (0, BREAK_Z)]
    ax.add_patch(Polygon(panel, closed=True, fc=C_PLASTIC, ec="none", alpha=0.5, zorder=7))
    ax.plot([0, jL, jL, jR, jR, WID], [P_SIDE, P_SIDE, P_CTR, P_CTR, P_SIDE, P_SIDE],
            color="#1763C8", lw=2.8, zorder=9)
    ax.text(WID / 2, (P_CTR + BREAK_Z) / 2 + 55, "HINGE PANEL (swinging leaf) — BOTTOM PROFILE",
            ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1763C8", **FONT, zorder=9)
    ax.text(WID / 2, BREAK_Z + 15, f"↑ panel continues to Z{PANEL_Z_TOP} (top)", ha="center", va="bottom",
            fontsize=6.5, color=C_DIM, **FONT, zorder=9)


    # ── dimension ladders ──
    draw_dim_v(ax, -100, 0, ARM_TOP, f"{fmt_mm(ARM_TOP)} posts", fs=6.0, font=FONT, right=False)
    draw_dim_v(ax, -150, 0, LT_CAGE_BOT, f"{fmt_mm(LT_CAGE_BOT)} cage btm", fs=6.0, font=FONT, right=False)
    draw_dim_v(ax, -200, 0, P_CTR, f"{fmt_mm(P_CTR)} ctr", fs=6.0, font=FONT, right=False)
    draw_dim_v(ax, -50, 0, TRAY_RIM, f"{fmt_mm(TRAY_RIM)}\ntray", fs=5.6, font=FONT, right=False)
    draw_dim_v(ax, WID + 50, 0, WALL_LEG_W, f"{fmt_mm(WALL_LEG_W)} leg", fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, WID + 100, 0, P_SIDE, f"{fmt_mm(P_SIDE)} side", fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, jL - 35, P_CTR, P_SIDE, f"{fmt_mm(P_SIDE - P_CTR)}\nstep", fs=6.0, font=FONT, right=False)
    draw_dim_v(ax, DRUM_CAGE_YD_R + 60, ARM_TOP, LT_CAGE_BOT, f"{fmt_mm(POST_CLR)}", fs=5.6, font=FONT, right=True)  # governing clr

    # ── Yd zone dims (bottom) ──
    draw_dim_h(ax, 0, jL, -50, f"{fmt_mm(jL)} near corner — STEP UP", fs=6, font=FONT)
    draw_dim_h(ax, jL, jR, -50, f"{fmt_mm(jR - jL)} center (Z{fmt_num(P_CTR)})", fs=6, font=FONT)
    draw_dim_h(ax, jR, WID, -50, f"{fmt_mm(WID - jR)} far corner — STEP UP", fs=6, font=FONT)

    # ── notes block (below the section) ──
    draw_notes(ax, [
        "HARD LIMIT — floor gap (transport swing, tray + posts FIXED)",
        f"1. The panel + drum swing across the container. Governing obstacle: the LEFT walkway floor-leg POSTS (Z{fmt_num(ARM_TOP)}, stay bolted), "
        f"taller than the fixed tray rim (Z{fmt_num(TRAY_RIM)}), so the drum-cage bottom must clear Z{fmt_num(ARM_TOP)}.",
        f"2. Cage bottom Z{fmt_num(LT_CAGE_BOT)} clears the Z{fmt_num(ARM_TOP)} posts by {fmt_mm(POST_CLR)} and the Z{fmt_num(TRAY_RIM)} tray rim by {fmt_mm(TRAY_CLR)}.",
        f"3. Panel center bottom Z{fmt_num(P_CTR)}; the corners step up {fmt_mm(P_SIDE - P_CTR)} to Z{fmt_num(P_SIDE)}, over the Z{fmt_num(max(WALL_LEG, WALL_LEG_W))} wall-bracket legs.",
        f"4. Drum clear height {fmt_mm(LT_DRUM_CLEAR_H)} (clears a {fmt_mm(LT_OPERATOR_H)} operator by {fmt_mm(LT_OPERATOR_HEADROOM)}).",
        "5. Only the walkway GRATE lifts out; the floor-leg posts + tray stay.",
    ], 0, -150, spacing=22, fs=6, title_fs=7, color="#403000",
       title_color="#806010", width=WID, border_color="#806010", font=FONT)

    title_block(ax, f"SHEET 15 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="TRANSPORT-SWING BOTTOM CLEARANCE — DRUM CAGE vs FIXED POSTS/TRAY + PANEL vs WALL BRACKETS",
                scale_note="SECTION Yd–Z · EQUAL ASPECT · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.065)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet15.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet15.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 16  —  Pull-Out Corner Apron (closes the under-leaf gap at the corner
#   zones without a floor hinge). A FIXED full-width base (Z0–130, continuous,
#   never moves) + two REMOVABLE pull-out STRIPS at the corner zones (Z130–282).
#   Each strip LOCATES in the base's 45° chamfer at the bottom (exterior-LOW →
#   interior-HIGH, so the strip gravity-seats EXTERIOR-down; EPDM) and BUTTS a flat
#   LIP on the EXTERIOR at the top — a ply cleat UNDER the swinging leaf (screwed up
#   into the leaf's 2×2 bottom beam), a downstand register — this is batten B1. DRAW LATCHES (McMaster
#   1590A13 toggle draw latches, 4 per strip) hold the strip: TWO BOTTOM latches on the
#   INTERIOR (darkroom) face (one at each strip END) span the strip↔base joint (keeper on
#   the fixed base) and draw the strip DOWN onto its 45° chamfer seat; TWO EXTERIOR SPAN
#   latches (one at each strip END) bridge B1 and a SECOND ply batten B2 — added to the
#   strip's exterior face, COPLANAR with B1 — on the DOOR side, drawing the strip UP to the
#   leaf/lip. Putting the top-joint clamp on the coplanar exterior battens keeps it off the
#   darkroom face, clear of the film-plane beam that an interior top latch fouled (no shim,
#   no darkroom reach). The leaf's repeatable hard close-stop sets the
#   strip's top datum. For the transport swing the draw latches are released and each
#   strip is lifted straight up out of the chamfer (it stows strapped inside; nothing
#   passes through the strip or lip) so the leaf sweeps through the empty corner zone. The drum-bay center
#   seals on the fixed base + the drum's own sweep (no pull-out there). This
#   REPLACES the earlier fold-down apron, which folded onto the processing tray
#   (CORNER_BOT=282 → the folded leaf reached X310, over the tray at X280).
# ═══════════════════════════════════════════════════════════════════════════════
def sheet16():
    from tbs_constants import (PANEL_FLOOR_GAP_SIDE as ATOP, PANEL_FLOOR_GAP as PBOT_CTR,
                               PANEL_CORNER_YD_L as jL, PANEL_CORNER_YD_R as jR, LT_CAGE_BOT,
                               DRUM_CAGE_YD_L as cgL, DRUM_CAGE_YD_R as cgR, APRON_FIX_W,
                               LEFT_SUBPLATE_YD0 as SP0, LEFT_SUBPLATE_YD1 as SP1, FLOOR_PLATE_T as SPT,
                               APRON_BRUSH_H, APRON_BRUSH_BACKING, APRON_BRUSH_REACH, APRON_BRUSH_Z0, APRON_HOLDER_T,
                               APRON_HOLDER_Z0, APRON_HOLDER_Z1, APRON_HOLDER_WALL, APRON_BRUSH_SCREW_Z,
                               APRON_BRUSH_SCREW_PITCH, APRON_BRUSH_SCREW_L, LT_FRAME_RHS, DRUM_CAGE_X1,
                               APRON_PIVOT_SEAL_T, APRON_PIVOT_LEAF, APRON_PIVOT_FIXED, APRON_PIVOT_LAP, APRON_PIVOT_BACK_T)
    WID  = PW
    bL, bR = APRON_BRUSH_YD
    sL, sR = HP_JAMB_YD_L, HP_JAMB_YD_R + BRACE_RHS   # pull-out strips end at the center-zone jambs (3D _STRIP_NEAR/_FAR)
    STUB = WID - APRON_FIX_W     # 2162 — far pull-out strip ends here; beyond it is the TRAVELLING pivot-corner leaf
    THR  = DOOR_FRAME_FACE       # threshold sill top Z (2×1×0.120in door-frame threshold, face vertical)
    BASE_TOP = APRON_BASE_TOP    # 130 — fixed base top, 10mm under the swept drum-cage bottom (Z140)
    SH   = ATOP - BASE_TOP       # 152 — pull-out strip height (base top → corner leaf bottom Z282)
    BAYB = PBOT_CTR              # bay bottom cap Z (center)
    AX0  = PANEL_CORNER_T - APRON_STRIP_T   # 22 — apron exterior face X (section x = 0 here)
    G, KH, KT, BH, LW = APRON_LATCH_GAP, APRON_LATCH_KEEPER_H, APRON_LATCH_KEEPER_T, APRON_LATCH_BODY_H, APRON_LATCH_W
    LIP_Z0 = ATOP - APRON_LIP_DROP                    # 246 — lip downstand bottom
    B2_TOP = LIP_Z0 - APRON_B2_GAP                    # 242 — strip batten B2 top
    SJT  = B2_TOP + G                                 # 244 — B1↔B2 parting line (span latch)
    LAT_YS = (APRON_LATCH_IN_STILE, sL - APRON_LATCH_IN_BAY, sR + APRON_LATCH_IN_BAY, STUB - APRON_LATCH_IN_STILE)

    C_PULL  = "#F4D06F"          # removable pull-out strip (distinct from fixed ply)
    C_FIXP  = "#C8A56A"          # fixed plywood base
    C_CLEAT = "#7FA8C9"          # ply lip cleat (screwed to the leaf)
    C_EPDM  = "#5A3020"          # EPDM seal

    fig, ax = plt.subplots(figsize=(24, 13))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-130, WID + 950)
    ax.set_ylim(-700, 930)

    ax.text(WID / 2, 908, "PULL-OUT CORNER APRON — fixed full-width base + removable corner strips (no floor hinge)",
            ha="center", fontsize=12, fontweight="bold", color=C_OUT, **FONT)

    # ══ ELEVATION (Yd–Z) — door-bottom layout, interior face (top band) ══
    ez = 500
    ax.text(WID / 2, ez + ATOP + 82, "ELEVATION — door bottom (interior face)", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.plot([0, WID], [ez, ez], color=C_OUT, lw=1.6)
    ax.text(WID + 20, ez, "FLOOR Z0", va="center", ha="left", fontsize=6.5, color=C_DIM, **FONT)
    # (0) left floor-anchor sub-plate (steel, laid first) under the base over Yd SP0–SP1
    ax.add_patch(Rectangle((SP0, ez), SP1 - SP0, SPT, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=3))
    ax.add_patch(Rectangle((0, ez), SP0, APRON_PACK_T, fc=C_CL, ec=C_OUT, lw=1.0, zorder=4))                                    # packer bar in front of the sub-plate
    _leader(ax, SP0 / 2, ez + 1, 48, ez + 66, f"PACKER BAR {fmt_in(APRON_PACK_T)[:-2]} × {fmt_in(APRON_PACK_W)} × {fmt_mm(SP0)}, bedded in\nblack sealant, where the base stands\npast the sub-plate; far end: sealant", color=C_CL, font=FONT_B, fs=6, ha="left", lbl_bg=True)
    # (1) FIXED full-width base Z8–130 — continuous, never moves; stands ON the sub-plate
    ax.add_patch(Rectangle((0, ez + SPT), WID, BASE_TOP - SPT, fc=C_FIXP, ec=C_OUT, lw=1.3, hatch="///", alpha=0.85))
    ax.text(WID / 2, ez + BASE_TOP * 0.5, f"FIXED FULL-WIDTH BASE  sub-plate top → Z{int(BASE_TOP)}  (continuous — never moves)",
            ha="center", va="center", fontsize=8, fontweight="bold", color=C_OUT, bbox=tbs_drawing.LBL_BG, **FONT)
    _leader(ax, SP1 - 260, ez + SPT / 2, WID + 20, ez + 70,
           f"base stands ON the\n{fmt_in(SPT)} floor-anchor\nsub-plate", color=C_OUT, fs=6, ha="left")
    # (2) PULL-OUT corner strips Z130–282 (removable) at the two corner zones
    for y0, y1, lbl in [(0, sL, "NEAR PULL-OUT STRIP"), (sR, STUB, "FAR PULL-OUT STRIP")]:
        ax.add_patch(Rectangle((y0, ez + BASE_TOP), y1 - y0, SH, fc=C_PULL, ec=C_OUT, lw=1.6))
        ax.text((y0 + y1) / 2, ez + BASE_TOP + SH * 0.5,
                f"{lbl}\n(removable)\nZ{fmt_num(BASE_TOP)}–{int(ATOP)}\n{fmt_num(y1 - y0)}×{fmt_mm(SH)}",
                ha="center", va="center", fontsize=7, fontweight="bold", color="#6B4A00", **FONT)
    # (3) CENTER drum bay — drum (vertical cage) seals Z130→217; NO pull-out here
    ax.add_patch(Rectangle((cgL, ez + BASE_TOP), cgR - cgL, SH, fc="none", ec="#803030", lw=1.3, ls=(0, (5, 3))))
    ax.text((cgL + cgR) / 2, ez + BASE_TOP + SH * 0.3,
            f"DRUM (vertical cage)\nseals the center on the fixed base\n+ bay cap Z{BASE_TOP}→{BAYB} — NO pull-out here",
            ha="center", va="center", fontsize=6.8, fontweight="bold", color="#803030", **FONT)
    # pivot corner (Detail H): a plate swings with the leaf up to the pivot line; past it a fixed plate stands on the base
    (P0, P1), (F0, F1), PZ0 = APRON_PIVOT_LEAF, APRON_PIVOT_FIXED, BASE_TOP + APRON_PIVOT_SEAL_T
    ax.add_patch(Rectangle((P0, ez + PZ0), P1 - P0, ATOP - PZ0, fc=C_CLEAT, ec=C_OUT, lw=1.4))
    ax.add_patch(Rectangle((P0, ez + BASE_TOP), P1 - P0, APRON_PIVOT_SEAL_T, fc=C_EPDM, ec="none", zorder=4))
    ax.add_patch(Rectangle((P1, ez + BASE_TOP), APRON_PIVOT_SEAL_T, SH, fc=C_EPDM, ec="none", zorder=4))
    ax.add_patch(Rectangle((F0, ez + BASE_TOP), F1 - F0, SH, fc=C_FIXP, ec=C_OUT, lw=1.3, hatch="///"))
    ax.text((P0 + P1) / 2, ez + BASE_TOP + SH * 0.42, f"PIVOT-\nCORNER\nLEAF PLATE\nZ{fmt_num(PZ0)}–{int(ATOP)}", ha="center", va="center",
            fontsize=5.4, fontweight="bold", color="#204060", **FONT)
    _leader(ax, (F0 + F1) / 2, ez + ATOP - 50, WID + 20, ez + ATOP - 20, "FIXED pivot-corner\nplate (Detail H)", color="#5A3F10", fs=6, ha="left")
    # ply LIP CLEAT screwed to the leaf — runs the corner zones, registers each strip top (Z286 band)
    for y0, y1 in [(HP_STILE_YD0, sL), (sR, APRON_PIVOT_LEAF[1])]:                                 # leaf lip cleats (swing with the leaf)
        ax.plot([y0, y1], [ez + ATOP - APRON_LIP_DROP / 2, ez + ATOP - APRON_LIP_DROP / 2], color=C_CLEAT, lw=5, solid_capstyle="butt", zorder=6)
    ax.plot([0, HP_FIXED_BOX_YD1], [ez + ATOP - APRON_LIP_DROP / 2] * 2, color=C_FIXP, lw=5, solid_capstyle="butt", zorder=6)   # fixed cleat under the fixed left box
    _leader(ax, HP_FIXED_BOX_YD1 / 2, ez + ATOP - APRON_LIP_DROP / 2, HP_FIXED_BOX_YD1 / 2 + 40, ez + ATOP + 110,
           f"FIXED lip cleat under the fixed left box\n(Yd0–{fmt_num(HP_FIXED_BOX_YD1)}; the leaf cleat starts at the stile)", color="#5A3F10", font=FONT_B, fs=6)
    _leader(ax, sL * 0.5, ez + ATOP - APRON_LIP_DROP / 2, sL * 0.5 + 90, ez + ATOP + 58,
           "LIP cleat B1 — under the leaf, screwed UP into\nits bottom beam; strip top butts it (Detail E)", color="#3C6A96", font=FONT_B, fs=6)
    # BOTTOM draw latches (INTERIOR face) — one at each strip END, strip↔base joint (solid; this view IS the interior)
    for ly in LAT_YS:
        ax.add_patch(Rectangle((ly - LW / 2, ez + BASE_TOP - G - KH), LW, KH + 2 * G + BH, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=7))
        ax.plot([ly - LW / 2, ly + LW / 2], [ez + BASE_TOP, ez + BASE_TOP], color=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=8)          # strip↔base joint under the latch
    # EXTERIOR SPAN latches (door side — HIDDEN in this interior view, shown dashed) — one at each strip END, bridging B1↔B2
    for ly in LAT_YS:
        ax.add_patch(Rectangle((ly - LW / 2, ez + SJT - G - BH), LW, BH + 2 * G + KH, fc="none", ec=C_OUT, lw=1.0, ls=(0, (3, 2)), zorder=7))
    _leader(ax, LAT_YS[-1], ez + BASE_TOP + 14, sR + 150, ez + ATOP + 58,
           "LATCHES per strip (1590A13): 2 BOTTOM (solid) — interior, strip↔base, one per END;\n2 SPAN (dashed) — exterior / door-side, bridge batten B1↔B2, one per END", color=C_OUT, font=FONT_B, fs=6, ha="left")
    # swinging leaf bottom (stepped Z217 ctr / Z282 corners) — the base + strips seal up to it
    ax.plot([0, jL, jL, jR, jR, WID], [ez + ATOP, ez + ATOP, ez + PBOT_CTR, ez + PBOT_CTR, ez + ATOP, ez + ATOP],
            color="#1763C8", lw=1.6, ls=(0, (6, 3)))
    ax.text(WID / 2, ez + ATOP + 20, f"swinging leaf bottom (stepped Z{PBOT_CTR} ctr / Z{ATOP} corners)",
            ha="center", fontsize=6.6, color="#1763C8", **FONT)
    # APRON BRUSH on the base's interior face from jamb to jamb (Detail G): flange below Z130, bristles up to the cage
    ax.add_patch(Rectangle((bL, ez + APRON_HOLDER_Z0), bR - bL, APRON_HOLDER_Z1 - APRON_HOLDER_Z0, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=7))
    ax.add_patch(Rectangle((bL, ez + APRON_HOLDER_Z1), bR - bL, LT_CAGE_BOT - APRON_HOLDER_Z1,
                           fc="#151515", ec="none", hatch="||||", alpha=0.85, zorder=7))
    _leader(ax, cgL + 60, ez + APRON_BRUSH_SCREW_Z, cgL + 30, ez + 98,
           "APRON BRUSH on the base's interior face (Detail G)", color=C_OUT, font=FONT_B, fs=6, ha="left", lbl_bg=True)
    draw_dim_h(ax, 0, sL, ez - 45, f"{fmt_mm(sL)} near strip", fs=6, font=FONT)
    draw_dim_h(ax, sL, sR, ez - 45, f"{fmt_mm(sR - sL)} drum-bay center (fixed, jamb to jamb)", fs=6, font=FONT)
    draw_dim_h(ax, sR, STUB, ez - 45, f"{fmt_mm(STUB - sR)} far strip", fs=6, font=FONT)
    draw_dim_h(ax, STUB, PIVOT_YD, ez - 45, f"{fmt_mm(PIVOT_YD - STUB)} pivot leaf", fs=5.6, font=FONT)

    # ══ SECTION A (X–Z) — corner apron: full stack + removal (bottom-left) ══
    a0 = 580
    RX = a0 + 86                 # right label column (interior-side features)
    LX = a0 - 86                 # left label column (exterior-side features)
    def aA(x, z): return (a0 + x, z)
    TW = APRON_STRIP_T           # apron ply: exterior face x0 → interior face (darkroom = +x)
    ax.text(a0 + 10, 414, "SECTION A — corner apron", ha="center", fontsize=8.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(a0 + 10, 398, "vertical section · ext LEFT → int RIGHT", ha="center", fontsize=6.2, color=C_DIM, **FONT)
    ax.plot([a0 - 46, a0 + 46], [0, 0], color=C_OUT, lw=1.6)
    ax.add_patch(Rectangle(aA(DOOR_FRAME_X0 - AX0, 0), DOOR_FRAME_DEPTH, THR, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///"))             # threshold sill (exterior)
    # left floor-anchor sub-plate from the door frame (X0 = section x −22) inboard, under the base
    ax.add_patch(Rectangle(aA(-AX0, 0), 68, SPT, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=3))
    # fixed base, ON the sub-plate, top 45° chamfer (exterior LOW → interior HIGH — the interior shoulder backs the strip bottom)
    ax.add_patch(Polygon([aA(0, SPT), aA(TW, SPT), aA(TW, BASE_TOP), aA(0, BASE_TOP - APRON_CHAM)], closed=True,
                         fc=C_FIXP, ec=C_OUT, lw=1.5, hatch="///", zorder=3))
    # pull-out strip Z130–282, bottom located in the chamfer (gravity + latch seat it EXTERIOR-down onto the square)
    ax.add_patch(Polygon([aA(0, BASE_TOP - APRON_CHAM), aA(TW, BASE_TOP), aA(TW, ATOP), aA(0, ATOP)], closed=True,
                         fc=C_PULL, ec=C_OUT, lw=1.7, zorder=4))
    ax.plot([aA(0, BASE_TOP - APRON_CHAM)[0], aA(TW, BASE_TOP)[0]], [aA(0, BASE_TOP - APRON_CHAM)[1], aA(TW, BASE_TOP)[1]],
            color=C_EPDM, lw=3.2, solid_capstyle="butt", zorder=5)                                      # EPDM on chamfer
    # swinging leaf (far bay: skins in their bottom channels; exterior frame face X0 = section x −AX0) + its 2×2 bottom beam (Z282+)
    _bay_skins_bottom(ax, lambda x, z: aA(x - AX0, z), 1, ATOP, ATOP + 2 * BRACE_RHS)
    ax.add_patch(Rectangle(aA(-AX0, ATOP), BRACE_RHS, BRACE_RHS, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))
    # LIP — a ply cleat UNDER the leaf (downstand register), screwed up into the bottom beam; strip EXTERIOR top butts it (Detail E)
    ax.add_patch(Rectangle(aA(-APRON_STRIP_T, LIP_Z0), APRON_STRIP_T, APRON_LIP_DROP, fc=C_CLEAT, ec=C_OUT, lw=1.5, zorder=6))   # lip: downstand under the leaf
    ax.plot([aA(-APRON_STRIP_T / 2, LIP_Z0)[0]] * 2, [LIP_Z0, ATOP + LT_FRAME_T], color=C_OUT, lw=1.3, zorder=7)   # screw up into the bottom beam
    ax.add_patch(Rectangle(aA(-2.5, LIP_Z0), 2.5, APRON_LIP_DROP, fc=C_EPDM, ec="none", zorder=7))                     # EPDM on the downstand (strip↔lip butt)
    # B2 — NEW ply batten on the strip EXTERIOR face, coplanar with the lip batten B1 (just below it)
    ax.add_patch(Rectangle(aA(-APRON_STRIP_T, B2_TOP - APRON_B2_H), APRON_STRIP_T, APRON_B2_H, fc=C_CLEAT, ec=C_OUT, lw=1.5, hatch="xxx", zorder=6))  # B2 batten (strip)
    # BOTTOM DRAW LATCH (1590A13) — INTERIOR face, spanning the strip↔base joint at Z130; draws the strip DOWN onto the chamfer
    ax.add_patch(Rectangle(aA(TW, BASE_TOP + G), APRON_LATCH_PRJ, BH, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=9))         # lever body on the STRIP (above the joint)
    ax.add_patch(Rectangle(aA(TW, BASE_TOP - G - KH), KT, KH, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=9))         # keeper on the fixed BASE (below the joint)
    ax.plot([aA(TW + 11, BASE_TOP + 44)[0], aA(TW + 11, BASE_TOP - 16)[0]], [BASE_TOP + 44, BASE_TOP - 16],
            color="#1c6b32", lw=2.2, zorder=10)                                                           # over-center bail across the joint
    ax.annotate("", xy=aA(TW + 7, BASE_TOP - 12), xytext=aA(TW + 7, BASE_TOP + 22),
                arrowprops=dict(arrowstyle="-|>", color="#1c6b32", lw=1.5))                               # draws the strip DOWN onto the seat
    # EXTERIOR SPAN LATCH (1590A13) — on the DOOR side, bridges the lip batten B1 (leaf) + the strip batten B2; draws the strip UP to the leaf/lip (clears the darkroom film beam)
    ax.add_patch(Rectangle(aA(-APRON_STRIP_T - APRON_LATCH_PRJ, SJT - G - BH), APRON_LATCH_PRJ, BH, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=9))                 # lever body on B2 (strip, lower)
    ax.add_patch(Rectangle(aA(-APRON_STRIP_T - KT, SJT + G), KT, KH, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=9))                  # keeper on B1/lip (leaf, upper)
    ax.plot([aA(-29, 250)[0], aA(-29, 208)[0]], [250, 208], color="#1c6b32", lw=2.2, zorder=10)           # over-center bail across B1↔B2
    ax.annotate("", xy=aA(-25, 250), xytext=aA(-25, 214), arrowprops=dict(arrowstyle="-|>", color="#1c6b32", lw=1.5))  # draws the strip UP
    # removal action arrow (release the four latches, lift the strip up off its chamfer seat)
    ax.annotate("", xy=aA(10, ATOP + 30), xytext=aA(10, 234), arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=2.0))

    # — left column (exterior-side features: lip, removal note, sill) —
    # — left column (exterior / door-side features: battens B1+B2, span latch, removal, sill) —
    _leader(ax, *aA(-APRON_STRIP_T / 2, LIP_Z0 + APRON_LIP_DROP / 2), LX, 352, "LIP cleat B1 — ply downstand UNDER the\nleaf, screwed up into its 2×2 bottom beam;\nthe strip top butts it (Detail E)", color="#3C6A96", font=FONT_B, fs=6, ha="right")
    _leader(ax, *aA(-16, 220), LX, 180, "B2 batten — NEW ply cleat on the\nSTRIP exterior face, COPLANAR with B1", color="#3C6A96", font=FONT_B, fs=6, ha="right")
    _leader(ax, *aA(-29, 228), LX, 250, "SPAN LATCH (1590A13) — bridges B1↔B2\non the DOOR side; draws the strip UP;\nno darkroom projection (Detail F)", color="#1c6b32", font=FONT_B, fs=6, ha="right")
    ax.text(LX, 116, "remove: release all\nfour latches (2 inside\n+ 2 door-side), lift off\nthe chamfer + stow", ha="right", va="center",
            fontsize=6, fontweight="bold", color="#C0392B", **FONT)
    _leader(ax, *aA(DOOR_FRAME_X0 + DOOR_FRAME_DEPTH / 2 - AX0, 30), LX, 52, f"threshold sill ({fmt_in(THR)} RHS)\nZ0–{fmt_num(THR)}", color=C_OUT, fs=6, ha="right")
    # — right column (interior-side features: leaf, strip, bottom latch, chamfer, base) —
    _leader(ax, *aA(10, ATOP + 55), RX, 372, f"swinging leaf\n(corner, Z{ATOP})", color="#1763C8", fs=6, ha="left")
    _leader(ax, *aA(14, 232), RX, 318, f"PULL-OUT STRIP\n(removable) Z{BASE_TOP}–{ATOP}", color="#6B4A00", font=FONT_B, fs=6, ha="left")
    _leader(ax, *aA(TW + 7, BASE_TOP + 20), RX, 244, "BOTTOM draw latch (1590A13) — INTERIOR face,\nstrip↔base, one at each strip END\n(draws DOWN); Detail F", color="#1c6b32", font=FONT_B, fs=6, ha="left")
    _leader(ax, *aA(14, BASE_TOP - 6), RX, 150, "45° chamfer + EPDM\n(ext-low → int-high;\nlocates strip bottom — Detail D)", color=C_EPDM, font=FONT_B, fs=6, ha="left")
    _leader(ax, *aA(10, 60), RX - 161, -37, f"FIXED BASE\nsub-plate top → Z{int(BASE_TOP)}", color="#5A3F10", font=FONT_B, fs=6, ha="left")
    _leader(ax, *aA(36, SPT / 2), RX, 22, f"left floor-anchor sub-plate\n{fmt_in(SPT)} steel (X0 → tray edge)", color=C_OUT, fs=6, ha="left")
    draw_dim_v(ax, a0 + 32, SPT, BASE_TOP, f"{fmt_mm(BASE_TOP - SPT)}", fs=6, font=FONT, right=True)
    draw_dim_v(ax, a0 + 32, BASE_TOP, ATOP, f"{fmt_mm(SH)}", fs=6, font=FONT, right=True)

    # ══ DETAIL D (bottom-right, enlarged 7:1) — base↔strip 45° chamfer joint ══
    d0, dbz, SD = 1930, -382, 7.0
    def dD(x, z): return (d0 + x * SD, dbz + z * SD)
    T, xc = APRON_STRIP_T, 16
    ax.text(d0 + 17 * SD, -98, "DETAIL D — base↔strip chamfer", ha="center", fontsize=9.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(d0 + 17 * SD, -116, "45° scarf · ext LOW → int HIGH · EPDM on the base · 7:1", ha="center", fontsize=6.4, color=C_DIM, **FONT)
    base  = [dD(0, 0), dD(xc + T, 0), dD(xc + T, T), dD(T, T)]                                         # fixed base: exterior (L) low, interior (R) high shoulder
    strip = [dD(xc + T, T), dD(T, T), dD(0, 2 * T), dD(xc + T, 2 * T)]                                 # pull-out strip, bottom chamfered to match
    ax.fill([p[0] for p in base], [p[1] for p in base], fc=C_FIXP, ec=C_OUT, lw=1.4, hatch="///", zorder=3)
    ax.fill([p[0] for p in strip], [p[1] for p in strip], fc=C_PULL, ec=C_OUT, lw=1.4, zorder=3)
    ax.plot([dD(0, 0)[0], dD(T, T)[0]], [dD(0, 0)[1], dD(T, T)[1]], color=C_EPDM, lw=4, solid_capstyle="butt", zorder=4)   # EPDM on the base chamfer
    _leader(ax, *dD(T * 0.5, T * 0.5), d0 - 80, dbz + T * SD + 70, "EPDM bonded to the\nFIXED base chamfer", color=C_EPDM, font=FONT_B, fs=6)
    ax.text(*dD(xc + T - 12, T * 0.42), "FIXED base", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#5A3F10", bbox=tbs_drawing.LBL_BG, **FONT)
    ax.text(*dD(xc * 0.75 + 8, T * 1.55), "PULL-OUT strip", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#6B4A00", **FONT)
    ax.annotate("", xy=dD(2, T + 3), xytext=dD(xc, T + 7), arrowprops=dict(arrowstyle="-|>", color="#1c6b32", lw=1.7))
    ax.text(*dD(xc + T + 3, T + 2), "gravity + latch seat\nthe strip EXTERIOR-\ndown in the chamfer", ha="left", va="center",
            fontsize=5.6, fontweight="bold", color="#1c6b32", **FONT)
    _leader(ax, *dD(3, T * 0.28), d0 - 44, dbz - 24, "light", color="#B07000", fs=5.6, ha="left", va="top", arrow_style="-|>", lw=1.4)
    draw_dim_v(ax, d0 - 26, dbz, dbz + T * SD, fmt_mm(T), fs=6, font=FONT)

    # ══ DETAIL E (bottom-left, enlarged ~3:1) — LIP cleat B1 under the leaf (matches the 3D) ══
    e0, ebz, SE = 600, -357, 3.2
    def eE(x, z): return (e0 + x * SE, ebz + z * SE)
    LT_ = APRON_STRIP_T                                                                                # pull-out strip thickness
    LPT = APRON_STRIP_T                                                                                # lip cleat thickness
    DRP = APRON_LIP_DROP                                                                               # lip downstand
    XL0 = -AX0                                                                                         # leaf exterior face (3D X0) in detail x
    HB = BRACE_RHS                                                                                     # leaf bottom beam (2×2 RHS)
    ax.text(e0 - 2 * SE, -98, "DETAIL E — leaf lip register", ha="center", fontsize=9.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(e0 - 2 * SE, -116, "ply lip cleat UNDER the leaf · screwed up into the leaf's bottom beam · ~3:1", ha="center", fontsize=6.0, color=C_DIM, **FONT)
    # leaf (far bay skins in their bottom channels, frame exterior face at XL0) + its 2×2 bottom beam, bottom at z=0 (= Z282)
    _bay_skins_bottom(ax, lambda x, z: eE(XL0 + x, z - PANEL_FLOOR_GAP_SIDE), SE, PANEL_FLOOR_GAP_SIDE, PANEL_FLOOR_GAP_SIDE + HB + LPT / 2)
    ax.add_patch(Rectangle(eE(XL0, 0), HB * SE, HB * SE, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=4))
    ax.add_patch(Rectangle(eE(XL0 + LT_FRAME_T, LT_FRAME_T), (HB - 2 * LT_FRAME_T) * SE, (HB - 2 * LT_FRAME_T) * SE, fc=BG, ec=C_OUT, lw=0.6, zorder=4))
    ax.text(*eE(XL0 + HB / 2, HB / 2), "2×2 RHS\nbottom\nbeam", ha="center", va="center", fontsize=5.6, fontweight="bold", color=C_OUT, **FONT)
    # LIP cleat B1 (X4–22) — downstand only, z −DRP..0
    ax.add_patch(Rectangle(eE(-LPT, -DRP), LPT * SE, DRP * SE, fc=C_CLEAT, ec=C_OUT, lw=1.5, zorder=4))
    # pull-out strip (below the leaf bottom, EXTERIOR face at x = 0 butting the lip downstand)
    ax.add_patch(Rectangle(eE(0, -DRP), LT_ * SE, DRP * SE, fc=C_PULL, ec=C_OUT, lw=1.4, zorder=3))
    ax.text(*eE(LT_ / 2, -DRP / 2), "PULL-\nOUT\nstrip", ha="center", va="center", fontsize=5.6, fontweight="bold", color="#6B4A00", **FONT)
    ax.add_patch(Rectangle(eE(-0.6, -DRP), 2.4 * SE, DRP * SE, fc=C_EPDM, ec="none", zorder=5))           # EPDM butt (strip↔lip downstand)
    # leaf bottom datum line
    ax.plot([eE(XL0, 0)[0], eE(LT_ + 4, 0)[0]], [eE(0, 0)[1], eE(0, 0)[1]], color="#1763C8", lw=0.9, ls=(0, (4, 3)), zorder=6)
    ax.text(*eE(XL0 + HB + 3, 1), f"leaf bottom Z{ATOP}", ha="left", va="bottom", fontsize=5.6, color="#1763C8", **FONT)
    # screw UP through the cleat into a rivnut in the beam's bottom wall
    _draw_bolt(ax, *eE(-LPT / 2, -DRP / 2), DRP * SE, d=6 * SE, vertical=True, head=-1, end="rivnut", csk=True, wall=LT_FRAME_T * SE, zb=7)
    _leader(ax, *eE(-LPT / 2, -DRP + 4), e0 - 40 * SE, ebz - 46 * SE, "M6 × 45mm flat-head (90° csk) UP\nthrough B1 into an M6 RIVNUT in the\nbeam's bottom wall @ ~150mm pitch", color=C_OUT, font=FONT_B, fs=6, ha="right")
    _leader(ax, *eE(-LPT + 2, -DRP / 2), e0 - 32 * SE, ebz - 12 * SE, "LIP cleat B1 (ply, X4–22)\nunder the leaf; downstand\n= strip register", color="#3C6A96", font=FONT_B, fs=6, ha="right")
    _leader(ax, *eE(0.5, -DRP + 3), e0 + 26 * SE, ebz - 42 * SE, "EPDM butt seal\n(strip ↔ lip)", color=C_EPDM, font=FONT_B, fs=6, ha="left")
    draw_dim_v(ax, e0 + (XL0 + HB + 6) * SE, ebz - DRP * SE, ebz, f"downstand {fmt_mm(DRP)}", fs=5.6, font=FONT, right=True)
    draw_dim_h(ax, *[eE(x, 0)[0] for x in (XL0, -LPT)], ebz - DRP * SE - 20, fmt_mm(AX0 - LPT), fs=5.6, font=FONT)

    # ══ DETAIL F (top-right) — EXTERIOR SPAN LATCH bridging the lip batten B1 + the strip batten B2 ══
    f0 = 1990
    ax.text(f0 + 90, 408, "DETAIL F — exterior span latch (B1↔B2)", ha="center", fontsize=8.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(f0 + 90, 392, "1590A13 draw latch bridges the leaf lip batten B1 + the strip batten B2 on the DOOR side · draws the strip UP · clears the darkroom film beam", ha="center", fontsize=4.7, color=C_DIM, **FONT)
    # --- SECTION (ext LEFT → int RIGHT): strip + leaf (right); their coplanar exterior battens B1/B2 (left); span latch (far left) ---
    SJ = 150                                                                                              # B1↔B2 parting line Y in the detail
    ax.add_patch(Rectangle((f0 + 70, 40), 40, 150, fc=C_PULL, ec=C_OUT, lw=1.5))                          # pull-out STRIP (right), through SJ
    ax.text(f0 + 90, 95, "strip", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#6B4A00", rotation=90, **FONT)
    ax.add_patch(Rectangle((f0 + 60, SJ + 40), 50, 44, fc=C_PLASTIC, ec=C_OUT, lw=1.2, alpha=0.8))        # swinging LEAF (upper right)
    ax.text(f0 + 90, SJ + 62, "leaf", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#204060", **FONT)
    ax.add_patch(Rectangle((f0 + 52, SJ + 6), 18, 90, fc=C_CLEAT, ec=C_OUT, lw=1.3))                      # B1 lip batten (on the leaf), above SJ
    ax.text(f0 + 41, SJ + 70, "B1", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#3C6A96", **FONT)
    ax.add_patch(Rectangle((f0 + 52, SJ - 86), 18, 86, fc=C_CLEAT, ec=C_OUT, lw=1.3, hatch="xxx"))        # B2 strip batten, below SJ
    ax.text(f0 + 41, SJ - 68, "B2", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#3C6A96", **FONT)
    ax.add_patch(Rectangle((f0 + 70, SJ - 4), 2.5, 50, fc=C_EPDM, ec="none", zorder=5))                   # EPDM strip↔lip butt
    # SPAN LATCH on the EXTERIOR (left of the battens): keeper on B1 (upper), lever body on B2 (lower), over-center bail
    ax.add_patch(Rectangle((f0 + 48, SJ + 4), 4, 24, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=6))             # keeper screws to B1 (leaf)
    ax.add_patch(Rectangle((f0 + 30, SJ - 50), 22, 48, fc=C_STEEL, ec=C_OUT, lw=1.1, zorder=6))           # lever body screws to B2 (strip)
    ax.plot([f0 + 34, f0 + 34], [SJ - 50, SJ + 16], color="#1c6b32", lw=2.4, zorder=7)                    # over-center bail across B1↔B2
    ax.annotate("", xy=(f0 + 42, SJ + 14), xytext=(f0 + 42, SJ - 24), arrowprops=dict(arrowstyle="-|>", color="#1c6b32", lw=1.6))  # DRAWS the strip UP
    _leader(ax, f0 + 34, SJ - 34, f0 - 6, SJ - 66, "keeper on B1 (leaf), body on B2\n(strip); thrown, the bail draws\nthe strip UP against the lip", color="#1c6b32", font=FONT_B, fs=6, ha="right")
    _leader(ax, f0 + 61, SJ + 92, f0 + 150, SJ + 104, "B1 + B2 COPLANAR on the door\nside — the span latch needs no\nshim and no darkroom reach", color="#3C6A96", font=FONT_B, fs=6, ha="left")
    ax.text(f0 + 90, 26, "exterior-operated (cargo doors open in use); nothing projects past the darkroom face → clears the film beam", ha="center", va="center", fontsize=5.1, color="#555", **FONT)

    # ══ DETAIL G (bottom center) — apron brush in a side-flange holder on the base's interior face, under the cage rail ══
    SG, g0, gbz, GZ0 = 4.6, 1150, -600, 88
    def gG(x, z): return (g0 + x * SG, gbz + (z - GZ0) * SG)
    RX0 = DRUM_CAGE_X1 - LT_FRAME_RHS                                                                  # rail exterior face X
    TIP = LT_CAGE_BOT + APRON_BRUSH_REACH
    HX0, HX1, HW = PANEL_CORNER_T, PANEL_CORNER_T + APRON_HOLDER_T, APRON_HOLDER_WALL                  # holder: flange on the face, channel outboard
    ZCB = APRON_BRUSH_Z0 - HW                                                                          # channel bottom (under the backing)
    BXC = (HX0 + HW + HX1 - HW) / 2                                                                    # backing / bristle centerline
    LXG, RXG = gG(-14, 0)[0], gG(PANEL_CORNER_T + 26, 0)[0]                                             # label columns
    ax.text(gG(25, 0)[0], -98, "DETAIL G — apron brush (drum-bay center)", ha="center", fontsize=9.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(gG(25, 0)[0], -116, "section across the base · ext LEFT → int RIGHT · closed · ~5:1", ha="center", fontsize=6.0, color=C_DIM, **FONT)
    ax.add_patch(Polygon([gG(AX0, GZ0), gG(PANEL_CORNER_T, GZ0), gG(PANEL_CORNER_T, BASE_TOP), gG(AX0, BASE_TOP)], closed=True,
                         fc=C_FIXP, ec=C_OUT, lw=1.4, hatch="///", zorder=3))                         # fixed base (broken below)
    ax.plot([gG(AX0 - 3, 0)[0], gG(PANEL_CORNER_T + 3, 0)[0]], [gbz] * 2, color=C_OUT, lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=4)
    ax.add_patch(Rectangle(gG(RX0, LT_CAGE_BOT), LT_FRAME_RHS * SG, LT_FRAME_RHS * SG, fc=C_STEEL, ec=C_OUT, lw=1.4, zorder=3))   # cage back bottom rail
    ax.add_patch(Rectangle(gG(RX0 + LT_FRAME_T, LT_CAGE_BOT + LT_FRAME_T), (LT_FRAME_RHS - 2 * LT_FRAME_T) * SG,
                           (LT_FRAME_RHS - 2 * LT_FRAME_T) * SG, fc=BG, ec=C_OUT, lw=0.6, zorder=4))
    ax.add_patch(Polygon([gG(HX0, APRON_HOLDER_Z0), gG(HX0 + HW, APRON_HOLDER_Z0), gG(HX0 + HW, ZCB + HW),            # holder: flange …
                          gG(HX1 - HW, ZCB + HW), gG(HX1 - HW, APRON_HOLDER_Z1), gG(HX1, APRON_HOLDER_Z1),                # … channel floor + outer wall
                          gG(HX1, ZCB), gG(HX0 + HW, ZCB), gG(HX0 + HW, APRON_HOLDER_Z1), gG(HX0, APRON_HOLDER_Z1)],
                         closed=True, fc=C_ALUM, ec=C_OUT, lw=1.0, zorder=5))
    ax.add_patch(Rectangle(gG(BXC - APRON_BRUSH_BACKING / 2, APRON_BRUSH_Z0), APRON_BRUSH_BACKING * SG, APRON_BRUSH_BACKING * SG,
                           fc="#8A8F98", ec=C_OUT, lw=0.8, zorder=6))                                  # 1/8in SS backing in the channel
    for k in range(5):
        bx = gG(BXC - 1 + k * 0.5, 0)[0]
        ax.plot([bx, bx], [gG(0, APRON_BRUSH_Z0 + APRON_BRUSH_BACKING)[1], gG(0, LT_CAGE_BOT)[1]], color="#151515", lw=0.7, zorder=6)
        ax.plot([bx, bx - 1.2 * SG], [gG(0, LT_CAGE_BOT)[1]] * 2, color="#151515", lw=0.7, zorder=6)   # tips lay over on the rail
    _draw_bolt(ax, *gG(HX0 + HW - APRON_BRUSH_SCREW_L / 2, APRON_BRUSH_SCREW_Z),
               APRON_BRUSH_SCREW_L * SG, d=4.2 * SG, vertical=False, head=+1, end="point", zb=6)
    _leader(ax, *gG(RX0 + LT_FRAME_RHS * 0.8, LT_CAGE_BOT + LT_FRAME_RHS * 0.7), RXG, gG(0, LT_CAGE_BOT + LT_FRAME_RHS - 6)[1],
           "cage back BOTTOM rail\n(2×2 SHS) — swings off\nthe brush with the panel", color=C_OUT, fs=6, ha="left")
    _leader(ax, *gG(BXC + APRON_BRUSH_BACKING / 2, APRON_BRUSH_Z0 + 1), RXG, gG(0, APRON_BRUSH_Z0 + 8)[1],
           f"1in TIGHT-SEAL STRIP BRUSH (74715T207):\n1/8in SS backing, 0.008in black nylon,\n{fmt_mm(bR - bL)} (Yd{fmt_num(bL)}–{fmt_num(bR)}); bristles\n{fmt_mm(TIP - APRON_HOLDER_Z1)} free, tips {fmt_mm(APRON_BRUSH_REACH)} past the rail", color=C_OUT, font=FONT_B, fs=6, ha="left")
    _leader(ax, *gG(HX0 + HW, (APRON_BRUSH_SCREW_Z + ZCB) / 2), RXG, gG(0, (APRON_BRUSH_SCREW_Z + ZCB) / 2 - 4)[1],
           "Al HOLDER 8813T54 (Style C) — 5/8in\nflange on the base face, drill Ø4.5", color=C_OUT, font=FONT_B, fs=6, ha="left")
    _leader(ax, *gG(HX0 + HW + 1.5, APRON_BRUSH_SCREW_Z - 1), RXG, gG(0, GZ0 + 2)[1],
           f"#6 × 5/8in rounded-head screw (91070A252)\n@ {APRON_BRUSH_SCREW_PITCH}mm, pilot 1/16in", color=C_OUT, font=FONT_B, fs=6, ha="left")
    _leader(ax, *gG(AX0 + 5, GZ0 + 6), LXG, gG(0, GZ0 + 3)[1], f"FIXED BASE, 18mm\nply, top Z{fmt_num(BASE_TOP)}", color="#5A3F10", font=FONT_B, fs=6, ha="right")
    WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    for z, x in ((APRON_BRUSH_Z0, BXC - APRON_BRUSH_BACKING / 2), (TIP, BXC - 1), (APRON_BRUSH_SCREW_Z, HX0)):
        ax.plot([gG(-8, 0)[0], gG(x, 0)[0]], [gG(0, z)[1]] * 2, **WIT)
    ax.plot([gG(PANEL_CORNER_T, 0)[0], gG(DRUM_CAGE_X1 + 6, 0)[0]], [gG(0, BASE_TOP)[1]] * 2, **WIT)
    draw_dim_v(ax, gG(DRUM_CAGE_X1 + 4, 0)[0], gG(0, BASE_TOP)[1], gG(0, LT_CAGE_BOT)[1], f"{fmt_mm(LT_CAGE_BOT - BASE_TOP)} GAP", fs=5.8, font=FONT, right=True)
    draw_dim_v(ax, gG(-6, 0)[0], gG(0, APRON_BRUSH_Z0)[1], gG(0, TIP)[1], f"{fmt_stock(APRON_BRUSH_H)} BRUSH", fs=5.8, font=FONT)
    draw_dim_v(ax, gG(8, 0)[0], gG(0, APRON_BRUSH_SCREW_Z)[1], gG(0, BASE_TOP)[1], f"{fmt_mm(BASE_TOP - APRON_BRUSH_SCREW_Z)}", fs=5.8, font=FONT)

    # ══ DETAIL H (middle center) — the pivot corner, plan section above the base ══
    SH_, h0, hbz, TOPY = 1.7, 1140, 190, WID
    def hH(y, x): return (h0 + (TOPY - y) * SH_, hbz + (x - (AX0 - APRON_STRIP_T)) * SH_)
    def hbox(y0, y1, x0, x1, **k): ax.add_patch(Rectangle(hH(y1, x0), (y1 - y0) * SH_, (x1 - x0) * SH_, ec=C_OUT, lw=1.2, **k))
    XI, XE = AX0 + APRON_STRIP_T, AX0 - APRON_STRIP_T
    ax.text(h0 + 125 * SH_, 408, "DETAIL H — pivot corner (plan, 1.7:1)", ha="center", fontsize=8.5, fontweight="bold", color=C_OUT, **FONT)
    ax.text(h0 + 90 * SH_, 392, "looking down · interior UP, door side DOWN", ha="center", fontsize=5.6, color=C_DIM, **FONT)
    hbox(P0 - 50, P0, AX0, XI, fc=C_PULL)                                                     # end of the far pull-out strip
    hbox(P0 - 50, P0 - APRON_PIVOT_LAP, XE, AX0, fc=C_CLEAT, hatch="xxx")                     # its batten B2
    hbox(P0, P1, AX0, XI, fc=C_CLEAT)                                                         # leaf plate
    hbox(P0 - APRON_PIVOT_LAP, P0 + APRON_PIVOT_LAP, AX0 - APRON_PIVOT_BACK_T, AX0, fc="#26282C")
    hbox(P1, P1 + APRON_PIVOT_SEAL_T, AX0, XI, fc=C_EPDM)
    hbox(F0, F1, AX0, XI, fc=C_FIXP, hatch="///")
    hbox(F0, F1, XE, AX0, fc=C_FIXP, hatch="///")                                             # fixed cleat
    ax.text(*hH(P0 - 25, AX0 + APRON_STRIP_T / 2), "strip", ha="center", va="center", fontsize=5.6, fontweight="bold", color="#6B4A00", **FONT)
    ax.text(*hH((P0 + P1) / 2, AX0 + APRON_STRIP_T / 2), "leaf plate (swings)", ha="center", va="center", fontsize=5.6, fontweight="bold", color="#204060", **FONT)
    _leader(ax, *hH(P1 + APRON_PIVOT_SEAL_T / 2, XI - 2), *hH(P1 - 30, XI + 34), f"EPDM {fmt_mm(APRON_PIVOT_SEAL_T)}, plate ↔ plate", color=C_EPDM, font=FONT_B, fs=6, ha="left")
    _leader(ax, *hH((F0 + F1) / 2, XE + 4), *hH(F1, XE - 44), f"FIXED plate on the\nbase + cleat, 18mm\nply, {fmt_mm(F1 - F0)} wide;\n4× #8 × 1-1/4in", color="#5A3F10", font=FONT_B, fs=6, ha="left")
    _leader(ax, *hH(P0 + 20, AX0 - APRON_PIVOT_BACK_T / 2), *hH(P0 + 42, XE - 44), f"{fmt_in(APRON_PIVOT_BACK_T)} black HDPE backing,\nlaps strip + plate {fmt_mm(APRON_PIVOT_LAP)}\neach; 2× #6 × 5/8in", color=C_OUT, font=FONT_B, fs=6, ha="left")
    draw_dim_h(ax, hH(P1, 0)[0], hH(P0, 0)[0], hH(0, XE - 10)[1], fmt_mm(P1 - P0), fs=6, font=FONT)

    # ══ notes ══
    draw_notes(ax, [
        "PULL-OUT CORNER APRON — operation",
        f"• FIXED full-width base (Z0–{int(BASE_TOP)}, floor→cage), continuous across the door bottom, never moves. 18mm exterior SYP ply, flat-black interior. Top is a 45° chamfer, exterior-LOW → interior-HIGH — the interior shoulder backs the strip bottom.",
        f"• Two REMOVABLE PULL-OUT STRIPS at the corner zones (near Yd 0–{fmt_num(sL)}, far Yd {fmt_num(sR)}–{int(STUB)}), Z{fmt_num(BASE_TOP)}–{int(ATOP)}, 18mm ply. Each locates in the base chamfer at the bottom (EPDM — Detail D) and BUTTS the exterior LIP at the top (Detail E).",
        f"• LIP cleat B1 (Detail E): an 18mm ply downstand UNDER the leaf's bottom beam (X4–22, Z{fmt_num(LIP_Z0)}–{int(ATOP)}) — no lap on the leaf face; M6 × 45mm flat-head screws (90° csk in the B1 underside) go UP through it into M6 rivnuts in the leaf's 2×2 bottom beam (tapped M6 in the fixed box's 4mm bottom plate). The near leaf cleat starts at the free-edge stile; under the fixed left box (Yd0–{fmt_num(HP_FIXED_BOX_YD1)}) a FIXED cleat of the same section screws up into the box bottom, so the leaf cleat never runs under the fixed box. The strip's exterior top butts the downstand (EPDM); the register sits on the exterior (door) side.",
        "• STRIP batten B2 (new): a SECOND ply cleat on the pull-out strip's EXTERIOR face, COPLANAR with the lip batten B1 and just below it. The coplanar B1/B2 pair gives the exterior span latches a flat common plane (no shim), and sits entirely on the door side — clear of the darkroom.",
        "• DRAW LATCHES (Detail F): McMaster 1590A13 toggle draw latches, 4 per strip. TWO BOTTOM latches on the INTERIOR (darkroom) face (one at each strip END) span the strip↔base joint (keeper on the fixed base) and draw the strip DOWN onto its 45° chamfer seat. TWO EXTERIOR SPAN latches (one at each strip END) bridge B1↔B2 on the DOOR side (keeper on B1/leaf, body on B2/strip) and draw the strip UP against the leaf/lip. Keeping the top-joint clamp on the coplanar exterior battens keeps it OFF the darkroom face — clear of the film-plane beam that an interior top latch fouled (no shim, no darkroom reach). Nothing passes through the strip or the lip. Light-duty + cheap (1× 10-pack, $9.85, covers all 8 + 2 spare).",
        "• DATUM: the leaf's repeatable hard close-stop sets the strip's top datum (lip on the leaf exterior); the bottom locates in the fixed chamfer. The lip + chamfer LOCATE the strip; the draw latches CLAMP it (2 bottom inside + 2 exterior span). Released, nothing captures the strip — it simply slips up out of the chamfer.",
        "• TRANSPORT: release all four latches (2 bottom from inside + 2 span from the door side), lift each strip up off its chamfer seat and strap it inside; the empty corner lets the leaf sweep through. No floor hinge — nothing folds onto the tray.",
        f"• PIVOT CORNER (Detail H, Yd {fmt_num(P0)}–{fmt_num(WID)}): no strip fits beside the pivot post. A {fmt_num(P1 - P0)} × {fmt_mm(ATOP - PZ0)} ply plate, Z{fmt_num(PZ0)}–{fmt_num(ATOP)}, swings with the leaf: 2× #8 screws into the far B1, which runs on to the pivot line, over an EPDM strip that wipes the base top. A black HDPE backing on its door side laps the end of the pull-out strip. Past the pivot line a FIXED {fmt_num(F1 - F0)} × {fmt_mm(SH)} plate stands on the base under the far box, on a cleat screwed to both, black sealant along its top. EPDM closes the joint between the two plates.",
        f"• CENTER (drum bay, Yd {fmt_num(sL)}–{fmt_num(sR)}, jamb to jamb): NO pull-out — the fixed base closes Z0–{int(BASE_TOP)} and the drum's own cage seals Z{fmt_num(BASE_TOP)}→{int(BAYB)} (bay cap) as it sweeps. Base continuous under the bay. The {fmt_mm(LT_CAGE_BOT - BASE_TOP)} base↔cage gap is closed by a 1in strip brush (74715T207) in an 8813T54 side-flange holder screwed to the base's interior face (Yd {fmt_num(bL)}–{fmt_num(bR)}, on to the jambs' foot caps), bristles sweeping the cage's back bottom rail (Detail G).",
        "• LIGHT SEAL: light-tight joints with EPDM at every seam — the 45° base↔strip chamfer, the strip↔lip butt, and the strip ends↔jambs. The strip lifts straight off its chamfer seat — no binding.",
    ], WID + 380, 892, spacing=19, fs=5.5, title_fs=6.4, color="#403000",
       title_color="#806010", width=450, wrap=50, border_color="#806010", font=FONT)

    title_block(ax, f"SHEET 16 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="PULL-OUT CORNER APRON + FIXED FULL-WIDTH BASE — removable under-leaf light seal",
                scale_note="SECTION + ELEVATION · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet16.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet16.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 17  —  Transport lock (pulled off Sheet 12): the whole swung-panel stay on
#   one focused sheet — general arrangement, the eye locations on the panel, and
#   the wall-anchor locations on the near wall. The eyes + anchor plates are dimensioned on Sheet 18.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet17():
    from door_end_load import stay_geometry
    from tbs_constants import (LT_STAY_PLATE_T, LT_STAY_Z, LT_STAY_ANCHOR_Z, LT_STAY_PANEL_YD, LT_STAY_EYE_W, LT_STAY_EYE_T,
                               LT_FRAME_RHS, LT_STAY_ANCHOR_X, LT_STAY_PLATE_HW, LT_STAY_EP_CLR, EP_PLY_MARGIN, EP_X, EP_COL_W)
    fig, ax = plt.subplots(figsize=(13, 9.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(0, 470)
    ax.set_ylim(-212, 220)

    # ═══ DETAIL A — transport-lock general arrangement (one stay, swung pose) ═══
    Ax = 6
    ax.text(Ax + 100, 205, "DETAIL A — TRANSPORT-LOCK GENERAL ARRANGEMENT", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(Ax + 100, 192, "bay-beam eye ↔ 3/4in jaw-jaw turnbuckle ↔ near-wall anchor, pinned both ends", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    ax.add_patch(Rectangle((Ax + 6, 55), 40, 60, fc=C_STEEL, ec=C_OUT, lw=1.4, hatch="///", zorder=4))   # swing stile
    ax.add_patch(Rectangle((Ax + 9, 58), 34, 54, fc=BG, ec=C_OUT, lw=0.5, zorder=4))
    _leader(ax, Ax + 20, 112, Ax + 6, 146, "near bay beam\n(2×2 RHS, top + bottom)", color=C_OUT, fs=6, ha="left")
    y0, ew, ep = 85, 14, 16                                  # stay line, eye width, face → pin (sheet units)
    for xw, sg in ((Ax + 46, 1), (Ax + 176, -1)):            # the two eyes, plan: D-ended plate + pin
        xp = xw + sg * ep
        ax.add_patch(Rectangle((min(xw, xp), y0 - ew / 2), ep, ew, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=6))
        ax.add_patch(Circle((xp, y0), ew / 2, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=5.9))
        ax.add_patch(Rectangle((min(xp - sg * 5, xp + sg * 20), y0 - ew / 3), 25, 2 * ew / 3, fc="#9AA0A6", ec=C_OUT, lw=1.0, zorder=7))   # jaw
        ax.add_patch(Circle((xp, y0), ew / 6, fc=C_OUT, ec=C_OUT, zorder=8))
    ax.add_patch(Rectangle((Ax + 82, y0 - 3), 58, 6, fc="#9AA0A6", ec=C_OUT, lw=1.0, zorder=6))          # the two jaw threads
    ax.add_patch(Rectangle((Ax + 98, y0 - 7), 26, 14, fc="#8A8F98", ec=C_OUT, lw=1.1, zorder=7))         # barrel
    _leader(ax, Ax + 60, y0 + 5, Ax + 92, 160, "panel EYE, jaw pinned to it\n(Sheet 18 Detail B)", color=C_OUT, fs=6)
    _leader(ax, Ax + 111, y0 + 7, Ax + 128, 134, "3/4in jaw-jaw\nturnbuckle (2996T533)", color=C_DIM, fs=6)
    ax.add_patch(Rectangle((Ax + 176, 55), 8, 60, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))               # interior plate
    ax.add_patch(Rectangle((Ax + 184, 58), 6, 54, fc=C_STEEL, ec=C_OUT, lw=0.9, hatch="////", zorder=4))  # wall
    ax.add_patch(Rectangle((Ax + 190, 55), 8, 60, fc=C_STEEL, ec=C_OUT, lw=1.3, zorder=5))               # exterior plate
    _leader(ax, Ax + 180, 85, Ax + 190, 134, "near-wall anchor\n(Sheet 18 Detail C)", color=C_OUT, fs=6)

    # ═══ DETAIL B — STAY LOCATIONS (near bay beams, exterior elevation · heights from the floor) ═══
    Dx = 250
    ax.text(Dx + 40, 205, "DETAIL B — STAY LOCATIONS", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(Dx + 60, 192, f"exterior face of the near bay beams (eye CL Yd{fmt_num(LT_STAY_PANEL_YD)})", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    _dsc = 139.0 / PANEL_Z_TOP                # Z(mm) → sheet units
    def _dz(z):
        return 26 + z * _dsc                 # floor Z0 → y26
    stx, stw = Dx + 50, 60                    # beam stub left x + length (units)
    ax.plot([stx, stx + stw + 24], [_dz(0), _dz(0)], color=C_OUT, lw=1.3, zorder=3)       # floor line
    ax.text(stx + stw + 26, _dz(0), "FLOOR (Z0)", fontsize=5.6, color=C_DIM, va="center", ha="left", **FONT)
    _bh = LT_FRAME_RHS * _dsc
    for z, lbl in zip(LT_STAY_Z, ("near bay BOTTOM beam", "near bay TOP beam")):
        ax.add_patch(Rectangle((stx, _dz(z) - _bh / 2), stw, _bh, fc=C_STEEL, ec=C_OUT, lw=1.1, hatch="///", zorder=4))
        ax.add_patch(Rectangle((stx + stw / 2 - 4, _dz(z) - _bh / 6), 8, _bh / 3, fc=C_OUT, ec=C_OUT, lw=1.0, zorder=5))   # eye, edge-on
        ax.text(stx + stw + 4, _dz(z), lbl, fontsize=5.4, color=C_DIM, va="center", ha="left", **FONT)
        draw_dim_v(ax, stx - 30 + (z > LT_STAY_Z[0]) * 14, _dz(0), _dz(z), f"≈{fmt_mm(round(z))}\nCL", fs=6, right=False)
    _leader(ax, stx + stw / 2, _dz(LT_STAY_Z[1]) - _bh / 6, stx + stw + 30, _dz(LT_STAY_Z[1]) - 28, "stay eye ×2, edge-on\n(Sheet 18 Detail B)", color=C_OUT, fs=6, ha="left")
    draw_dim_h(ax, stx, stx + stw / 2, _dz(LT_STAY_Z[1]) + _bh / 2 + 6, f"≈{fmt_mm(round(LT_STAY_PANEL_YD - HP_STILE_YD0))} eye CL", fs=5.6, font=FONT)
    ax.text(stx - 2, _dz(LT_STAY_Z[1]) + _bh / 2 + 16, f"from the free-edge stile face (Yd{fmt_num(HP_STILE_YD0)}) — same on both beams",
            fontsize=5.0, color=C_DIM, ha="left", va="bottom", **FONT)

    # ═══ DETAIL C — NEAR-WALL ANCHOR LOCATIONS (near wall seen from INSIDE: facing −Yd, so +X runs to the LEFT) ═══
    xr = EP_X + EP_COL_W + 30                          # drawn wall length (X0 → just past the EP column)
    cx0, cz0, kx, kz = 22, -72, 0.088, 0.031           # sheet units (schematic: X and Z at different scales)
    def _cx(x): return cx0 + (xr - x) * kx           # mirrored: X0 at the RIGHT
    def _cz(z): return cz0 + z * kz
    ax.text(_cx(xr / 2), _cz(C_HGT) + 12, "DETAIL C — NEAR-WALL ANCHOR LOCATIONS", ha="center", fontsize=7.2, fontweight="bold", color=C_OUT, **FONT)
    ax.text(_cx(xr / 2), _cz(C_HGT) + 5, "near wall seen from INSIDE the darkroom · X from the door-end frame (X0) · schematic", ha="center", fontsize=5.2, color=C_DIM, **FONT)
    ax.plot([_cx(xr), _cx(0)], [_cz(0)] * 2, color=C_OUT, lw=1.2, zorder=3)
    ax.plot([_cx(xr), _cx(0)], [_cz(C_HGT)] * 2, color=C_OUT, lw=0.8, zorder=3)
    ax.plot([_cx(0)] * 2, [_cz(0), _cz(C_HGT)], color=C_OUT, lw=1.6, zorder=3)
    ax.text(_cx(0) + 2, _cz(C_HGT / 2), "door-end\nframe X0", ha="left", va="center", fontsize=5.0, color=C_DIM, **FONT)
    ax.add_patch(Rectangle((_cx(EP_X + EP_COL_W + EP_PLY_MARGIN), _cz(0)), (EP_COL_W + 2 * EP_PLY_MARGIN) * kx, C_HGT * kz, fc="#E6E6E6", ec=C_DIM,
                           lw=0.6, ls=(0, (3, 2)), zorder=2))
    ax.text(_cx(EP_X + EP_COL_W / 2), _cz(C_HGT / 2), "EP\nbackboard", ha="center", va="center", fontsize=5.0, color=C_DIM, **FONT)
    hp = LT_STAY_PLATE_HW
    for k, z in enumerate(LT_STAY_ANCHOR_Z):
        ax.add_patch(Rectangle((_cx(LT_STAY_ANCHOR_X + hp), _cz(z) - 3), 2 * hp * kx, 6, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=5))
        draw_dim_v(ax, _cx(LT_STAY_ANCHOR_X - hp) + 8 + 14 * (1 - k), _cz(0), _cz(z), f"{fmt_mm(z)}", fs=5.2, right=True, perpendicular=(k == 0))
    draw_dim_h(ax, _cx(LT_STAY_ANCHOR_X), _cx(0), _cz(0) - 17, f"X{LT_STAY_ANCHOR_X} plate CL", fs=5.4, above=False, font=FONT)
    draw_dim_h(ax, _cx(EP_X - EP_PLY_MARGIN), _cx(LT_STAY_ANCHOR_X + hp), _cz(C_HGT * 0.72), f"{fmt_mm(LT_STAY_EP_CLR)} clear", fs=5.0, font=FONT, lbl_bg=True)

    draw_notes(ax, [
        "TRANSPORT LOCK — SPEC:",
        f"1. Two stays (panel eyes centered on the near bay top / bottom beam face, ≈Z{round(LT_STAY_Z[1])} / Z{round(LT_STAY_Z[0])}; wall anchors Z{LT_STAY_ANCHOR_Z[1]} / Z{LT_STAY_ANCHOR_Z[0]}), each: panel eye ↔ 3/4in jaw-jaw turnbuckle ↔ near-wall anchor eye. Pinned at both ends, so each stay pushes as well as pulls: one alone holds the panel both ways.",
        f"2. Turnbuckle: McMaster 2996T533 body (3/4in-10, 12in take-up) with a 3001T514 RH jaw at the panel and a 3001T714 LH jaw at the wall (5/8in pins, a 1/4in spacer washer each side of each eye), one 3000T757 jam-nut pair (RH + LH) per stay. {fmt_mm(round(stay_geometry()[1]['L']))} pin to pin.",
        "3. Eyes, near-wall anchor plates, through-bolts + crush sleeves: SHEET 18.",
        "4. PIN the stays only after the panel is swung to the transport angle; take the slack out, then LOCK BOTH JAM NUTS (the load reverses on the road). RELEASE both before swinging back.",
        "5. The revolving drum is locked separately BEFORE the swing (opening facing the walkway): lock-out plunger in its bottom cap → receiver block on the bottom axle beam — Light-Trap Sheet 8 DETAIL L.",
    ], 15, -104, spacing=9, fs=6.4, title_fs=7.2, color=C_OUT, title_color=C_OUT, width=440, wrap=136, border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 17 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="TRANSPORT LOCK — GA · STAY LOCATIONS · WALL-ANCHOR LOCATIONS (plates: Sheet 18)",
                scale_note="SCHEMATIC DETAILS · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet17.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet17.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 18  —  Pivot + transport-lock plates: the three flat steel parts drawn as
#   single-part blueprints at true mm. A: pivot floor mount plate (plan).
#   B: transport-stay eye on a bay beam (face view + plan with the jaw pinned). C: near-wall anchor plate. D: the stay eye.
# ═══════════════════════════════════════════════════════════════════════════════
def _sheet18_roof_bracket(ax):
    """DETAIL F — pivot roof bracket: section on the swing axis (Yd–Z), elevation facing the far wall (X–Z), plan of the cap."""
    TOP = -345                                                # canvas Y of the ceiling (C_HGT)
    zy = lambda z: TOP + z - C_HGT
    Y0, Y1 = PIVOT_ROOF_CAP_YD
    OV, D1, D2 = 8, 10, 26                                    # center-line overshoot · first dim row · second dim column
    dark, wit = "#3A3A42", dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    def box(x, y, w, h, fc=BG, z=5, **kw):
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=C_OUT, lw=kw.pop("lw", 1.0), zorder=z, **kw))
    ax.text(540, -288, "DETAIL F — PIVOT ROOF BRACKET (post top → container top side rail)", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(540, -301, f"1 REQ · A36 · cap {fmt_stock(PIVOT_ROOF_CAP_T)} + ear {fmt_stock(PIVOT_ROOF_EAR_T)}, bolted to the post end and to rivet nuts in the rail · rail ASSUMED, measure on the container (note 6)",
            ha="center", fontsize=6.3, color=C_DIM, **FONT)

    # section on the swing axis, looking toward the cargo doors (far wall at right)
    yx = lambda yd: yd - PIVOT_YD + 200
    zc = zy(PIVOT_ROOF_BOLT_Z)
    ax.text(yx(PIVOT_YD) + 15, TOP + 31, "SECTION ON THE SWING AXIS", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    zlo = PIVOT_ROOF_CAP_Z0 - 55                              # section is cut off here
    r, pt = PIVOT_POST_OD / 2, PIVOT_POST_T
    for y in (PIVOT_YD - r, PIVOT_YD + r - pt):
        box(yx(y), zy(zlo), pt, PIVOT_ROOF_CAP_Z0 - zlo, fc=C_STEEL, hatch="////")
    box(yx(PIVOT_YD - PIVOT_ROOF_PLUG_D / 2), zy(PIVOT_ROOF_CAP_Z0 - PIVOT_ROOF_PLUG_T), PIVOT_ROOF_PLUG_D, PIVOT_ROOF_PLUG_T, fc="none", hatch="\\\\\\")
    box(yx(Y0), zy(PIVOT_ROOF_CAP_Z0), Y1 - Y0, PIVOT_ROOF_CAP_T, fc="none", hatch="///", lw=1.3)
    box(yx(PIVOT_ROOF_EAR_YD0), zy(PIVOT_ROOF_CAP_Z1), PIVOT_ROOF_EAR_T, PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1, fc="none", hatch="\\\\\\", lw=1.3)
    w = PIVOT_ROOF_EAR_WELD
    for y, d in ((PIVOT_ROOF_EAR_YD0, -w), (PIVOT_ROOF_EAR_YD1, w)):
        ax.add_patch(Polygon([(yx(y), zy(PIVOT_ROOF_CAP_Z1)), (yx(y) + d, zy(PIVOT_ROOF_CAP_Z1)), (yx(y), zy(PIVOT_ROOF_CAP_Z1) + w)], closed=True, fc=C_OUT, ec="none", zorder=7))
    # container: rail tube, wall sheet under it (valley here, crest beyond), roof sheet on it (trough here, crest beyond)
    rw, rt = CONTAINER_TOP_RAIL, CONTAINER_TOP_RAIL_T
    box(yx(TOP_RAIL_YD0), zy(TOP_RAIL_Z0), rw, rw, fc="#D9C7A0", z=4)
    box(yx(TOP_RAIL_YD0) + rt, zy(TOP_RAIL_Z0) + rt, rw - 2 * rt, rw - 2 * rt, z=4, lw=0.6)
    box(yx(C_WID), zy(zlo), CONTAINER_WALL_SHEET_T, TOP_RAIL_Z0 - zlo, fc="#D9C7A0", z=4, lw=0.7)
    ax.plot([yx(C_WID + CONTAINER_CORRUGATION_DEPTH)] * 2, [zy(zlo), zy(TOP_RAIL_Z0)], color=C_OUT, lw=0.6, ls=(0, (4, 3)), zorder=3)
    x_l = yx(Y0) - 22
    box(x_l, TOP, yx(TOP_RAIL_YD0) + rw / 2 - x_l, CONTAINER_ROOF_SHEET_T, fc="#D9C7A0", z=4, lw=0.7)
    ax.plot([x_l, yx(TOP_RAIL_YD0) - CONTAINER_ROOF_CORR_DEPTH, yx(TOP_RAIL_YD0)], [TOP + CONTAINER_ROOF_CORR_DEPTH] * 2 + [TOP + CONTAINER_ROOF_SHEET_T],
            color=C_OUT, lw=0.6, ls=(0, (4, 3)), zorder=3)
    # rail bolt: head + washer, ear, shim washers, rivet-nut flange, rail wall, set nut
    hy = PIVOT_ROOF_EAR_YD0 - LT_FRAME_WASHER_T
    d = LT_FRAME_ANCHOR_D
    box(yx(hy) - LT_FRAME_ANCHOR_HEAD_K, zc - LT_FRAME_ANCHOR_HEAD_S / 2, LT_FRAME_ANCHOR_HEAD_K, LT_FRAME_ANCHOR_HEAD_S, fc=dark, z=8)
    for i in range(PIVOT_ROOF_SHIM_N + 1):
        y = hy if i == 0 else PIVOT_ROOF_EAR_YD1 + (i - 1) * LT_FRAME_WASHER_T
        box(yx(y), zc - LT_FRAME_WASHER_OD / 2, LT_FRAME_WASHER_T, LT_FRAME_WASHER_OD, fc="#B0B0B8", z=7, lw=0.6)
    box(yx(TOP_RAIL_YD0 - LT_FRAME_RIVNUT_FL_T), zc - LT_FRAME_RIVNUT_FL_D / 2, LT_FRAME_RIVNUT_FL_T, LT_FRAME_RIVNUT_FL_D, fc="#C08040", z=7, lw=0.5)
    box(yx(TOP_RAIL_YD0), zc - LT_FRAME_RIVNUT_BODY_D / 2, LT_FRAME_RIVNUT_SET_L, LT_FRAME_RIVNUT_BODY_D, fc="#C08040", z=7, lw=0.7)
    box(yx(hy), zc - d / 2, PIVOT_ROOF_BOLT_L, d, fc="#6E6E78", z=8, lw=0.8)
    # cap bolt (the one on the section plane)
    bx, tz = yx(PIVOT_YD + PIVOT_ROOF_CAP_BOLTS[0][1]), PIVOT_ROOF_CAP_Z1 + M12_SPLIT_T
    box(bx - PIVOT_PLATE_BOLT_D / 2, zy(tz - PIVOT_FLOOR_BOLT_L), PIVOT_PLATE_BOLT_D, PIVOT_FLOOR_BOLT_L, fc="#6E6E78", z=8, lw=0.8)
    box(bx - M12_SPLIT_OD / 2, zy(PIVOT_ROOF_CAP_Z1), M12_SPLIT_OD, M12_SPLIT_T, fc="#B0B0B8", z=8, lw=0.7)
    box(bx - M12_HEAD_AF / 2, zy(tz), M12_HEAD_AF, M12_HEAD_H, fc=dark, z=8, lw=0.8)
    ax.plot([yx(PIVOT_YD)] * 2, [zy(zlo) - OV, zy(PIVOT_ROOF_EAR_Z1) - 4 * OV], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=9)
    ax.text(yx(PIVOT_YD), zy(zlo) - 12, "swing axis", ha="center", va="top", fontsize=5.6, color=C_CL, **FONT)
    # labels: post + bracket on the left, container + rail joint on the right
    xl, xr = yx(Y0) - 38, yx(C_WID + CONTAINER_CORRUGATION_DEPTH) + 32
    _leader(ax, bx - M12_HEAD_AF / 2, zy(tz) + M12_HEAD_H / 2, xl, zy(PIVOT_ROOF_CAP_Z1) + 34, f"{len(PIVOT_ROOF_CAP_BOLTS)}× M12×{PIVOT_FLOOR_BOLT_L} Gr.8.8 + split lock", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, yx(Y0), zy(PIVOT_ROOF_CAP_Z0) + PIVOT_ROOF_CAP_T / 2, xl, zy(PIVOT_ROOF_CAP_Z0) + PIVOT_ROOF_CAP_T / 2 + 2, f"CAP {fmt_stock(PIVOT_ROOF_CAP_T)}", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, yx(PIVOT_YD - PIVOT_ROOF_PLUG_D / 2) + 3, zy(PIVOT_ROOF_CAP_Z0) - PIVOT_ROOF_PLUG_T / 2, xl, zy(PIVOT_ROOF_CAP_Z0) - 14,
            f"PLUG {fmt_dia(PIVOT_ROOF_PLUG_D)} × {fmt_stock(PIVOT_ROOF_PLUG_T)},\nwelded flush, tapped M12", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, yx(PIVOT_YD - r), zy(zlo) + 14, xl, zy(zlo) + 10, f"POST, top at Z{fmt_num(PIVOT_ROOF_CAP_Z0)}", color=C_OUT, fs=6.0, ha="right")
    _leader(ax, yx(TOP_RAIL_YD0) + rw, zy(C_HGT) - 12, xr, zy(C_HGT) + 6, f"CONTAINER TOP SIDE RAIL\n(assumed {rw} × {rw} × {fmt_mm(rt)} RHS)", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, yx(TOP_RAIL_YD0) + LT_FRAME_RIVNUT_SET_L - 2, zc - LT_FRAME_RIVNUT_BODY_D / 2, xr, zy(TOP_RAIL_Z0) + 14,
            f"{len(PIVOT_ROOF_BOLT_DXS)}× M10×{PIVOT_ROOF_BOLT_L} Gr.8.8 + washer into M10 RIVET NUT\n95105A199, set in the rail's inner face", color=C_OUT, fs=6.0, ha="left", relpos=(0, 0.5))
    _leader(ax, yx(PIVOT_ROOF_EAR_YD1) + PIVOT_ROOF_SHIM_N * LT_FRAME_WASHER_T / 2, zc - LT_FRAME_WASHER_OD / 2, xr, zy(TOP_RAIL_Z0) - 12,
            f"SHIM: M10 flat washers over the nut flange,\n{PIVOT_ROOF_SHIM_N} nominal, to the measured gap", color=C_OUT, fs=6.0, ha="left", relpos=(0, 0.5))
    _leader(ax, yx(PIVOT_ROOF_EAR_YD1) + w / 2, zy(PIVOT_ROOF_CAP_Z1) + w / 2, xr, zy(PIVOT_ROOF_CAP_Z1) - 8, f"{fmt_mm(w)} fillet both sides, full width", color=C_OUT, fs=6.0, ha="left", relpos=(0, 0.5))
    _leader(ax, yx(C_WID), zy(zlo) + 14, xr, zy(zlo) + 10, "FAR WALL sheet (crest beyond)", color=C_DIM, fs=6.0, ha="left")
    _leader(ax, x_l + 12, TOP + CONTAINER_ROOF_SHEET_T, xl, TOP + 14, f"ROOF SHEET on the rail\n(crest beyond) — not touched", color=C_DIM, fs=6.0, ha="right")
    y_gap = zy(zlo) + 24
    draw_dim_h(ax, yx(PIVOT_YD), yx(TOP_RAIL_YD0), y_gap, fmt_mm(TOP_RAIL_YD0 - PIVOT_YD), fs=5.6, font=FONT, above=False, lbl_bg=True)
    ax.plot([yx(TOP_RAIL_YD0)] * 2, [zy(TOP_RAIL_Z0), y_gap], **wit)

    # elevation from inside, facing the far wall (door end at left)
    xx = lambda x: x - PIVOT_X + 640
    hw = PIVOT_ROOF_W / 2
    ex0, ex1 = xx(PIVOT_X - hw), xx(PIVOT_X + hw)
    ax.text(xx(PIVOT_X), TOP + 31, "ELEVATION facing the far wall (door end left)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    box(ex0 - 35, zy(TOP_RAIL_Z0), PIVOT_ROOF_W + 70, rw, fc="#D9C7A0", z=3, lw=0.8)
    box(ex0, zy(PIVOT_ROOF_CAP_Z1), PIVOT_ROOF_W, PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1, z=5, lw=1.3)
    box(ex0, zy(PIVOT_ROOF_CAP_Z0), PIVOT_ROOF_W, PIVOT_ROOF_CAP_T, z=5, lw=1.3)
    box(xx(PIVOT_X) - r, zy(zlo), 2 * r, PIVOT_ROOF_CAP_Z0 - zlo, fc=C_STEEL, z=4)
    ax.text(ex0 - 33, zy(TOP_RAIL_Z0) + 5, "rail", fontsize=5.6, color=C_DIM, **FONT)
    for dx in PIVOT_ROOF_BOLT_DXS:
        ax.add_patch(Circle((xx(PIVOT_X + dx), zc), PIVOT_ROOF_BOLT_HOLE_D / 2, fc=BG, ec=C_OUT, lw=1.1, zorder=6))
        ax.plot([xx(PIVOT_X + dx)] * 2, [zc, TOP + D1], **wit)
    ax.plot([xx(PIVOT_X)] * 2, [zy(zlo) - OV, zc + 2 * OV], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=9)
    stops = [ex0] + [xx(PIVOT_X + dx) for dx in PIVOT_ROOF_BOLT_DXS] + [ex1]
    for a, b in zip(stops, stops[1:]):
        draw_dim_h(ax, a, b, TOP + D1, fmt_mm(b - a), fs=5.6, font=FONT)
    draw_dim_h(ax, ex0, ex1, zy(PIVOT_ROOF_CAP_Z0) - 14, fmt_mm(PIVOT_ROOF_W), fs=6.0, font=FONT, above=False, lbl_bg=True)
    xd = ex1 + 50
    for z in (PIVOT_ROOF_CAP_Z1, PIVOT_ROOF_BOLT_Z, PIVOT_ROOF_EAR_Z1):
        ax.plot([ex1, xd + D2], [zy(z)] * 2, **wit)
    draw_dim_v(ax, xd, zy(PIVOT_ROOF_CAP_Z1), zc, fmt_mm(PIVOT_ROOF_BOLT_Z - PIVOT_ROOF_CAP_Z1), fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, xd, zc, zy(PIVOT_ROOF_EAR_Z1), fmt_mm(PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_BOLT_Z), fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, xd + D2, zy(PIVOT_ROOF_CAP_Z1), zy(PIVOT_ROOF_EAR_Z1), fmt_mm(PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1), fs=6.0, font=FONT, right=True)
    _leader(ax, xx(PIVOT_X + PIVOT_ROOF_BOLT_DXS[0]) - 4, zc - 4, ex0 - 40, zy(PIVOT_ROOF_CAP_Z1) + 4, f"{len(PIVOT_ROOF_BOLT_DXS)}× {fmt_dia(PIVOT_ROOF_BOLT_HOLE_D)}\n(M10)", color=C_OUT, fs=6.0, ha="right")

    # plan of the cap (X across, Yd up — far wall at top), like Detail A
    px, py = 905, -430
    ax.text(px, TOP + 31, "PLAN OF THE CAP (far wall at top)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    lo, hi = py + Y0 - PIVOT_YD, py + Y1 - PIVOT_YD
    box(px - hw, lo, PIVOT_ROOF_W, Y1 - Y0, lw=1.3)
    box(px - hw, py + PIVOT_ROOF_EAR_YD0 - PIVOT_YD, PIVOT_ROOF_W, PIVOT_ROOF_EAR_T, fc="none", hatch="\\\\\\", z=6)
    for rad in (r, PIVOT_ROOF_PLUG_D / 2):
        ax.add_patch(Circle((px, py), rad, fc="none", ec=C_OUT, lw=0.9, ls=(0, (4, 2)), zorder=6))
    ax.plot([px - hw - 8, px + hw + 8], [py, py], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=7)
    ax.plot([px, px], [lo - 8, hi + 8], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=7)
    for dx, dy in PIVOT_ROOF_CAP_BOLTS:
        ax.add_patch(Circle((px + dx, py + dy), PIVOT_PLATE_HOLE_D / 2, fc=BG, ec=C_OUT, lw=1.1, zorder=8))
    (_, b_lo), (b_x, b_hi) = PIVOT_ROOF_CAP_BOLTS[0], PIVOT_ROOF_CAP_BOLTS[-1]
    xq = px + hw + 16
    for y in (py + b_lo, py + b_hi):
        ax.plot([px, xq + 3 * OV], [y, y], **wit)
    draw_dim_v(ax, xq, py + b_lo, py, fmt_mm(-b_lo), fs=5.6, font=FONT, right=True)
    draw_dim_v(ax, xq, py, py + b_hi, fmt_mm(b_hi), fs=5.6, font=FONT, right=True, perpendicular=True)
    draw_dim_v(ax, xq + 34, lo, hi, fmt_mm(hi - lo), fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, px - hw - 14, py, hi, fmt_mm(hi - py), fs=5.6, font=FONT)
    y_hole, x_ear = lo - 14, px - hw - 40
    draw_dim_h(ax, px - b_x, px + b_x, y_hole, fmt_mm(2 * b_x), fs=5.6, font=FONT, above=False)
    draw_dim_h(ax, px - hw, px + hw, lo - 36, fmt_mm(PIVOT_ROOF_W), fs=6.0, font=FONT, above=False)
    for sx in (-b_x, b_x):
        ax.plot([px + sx] * 2, [py + b_hi, y_hole], **wit)
    draw_dim_v(ax, x_ear, py, py + PIVOT_ROOF_EAR_YD0 - PIVOT_YD, f"{PIVOT_ROOF_EAR_YD0 - PIVOT_YD:.0f}mm nom", fs=5.6, font=FONT)
    ax.plot([px - hw, x_ear - 2], [py + PIVOT_ROOF_EAR_YD0 - PIVOT_YD] * 2, **wit)
    _leader(ax, px + PIVOT_ROOF_CAP_BOLTS[0][0] + 4, py + b_lo - 5, px + hw + 8, lo - 22, f"{len(PIVOT_ROOF_CAP_BOLTS)}× {fmt_dia(PIVOT_PLATE_HOLE_D)} THRU (M12)", color=C_OUT, fs=6.0, ha="left")


def sheet18():
    from tbs_constants import PIVOT_PLATE_W, PIVOT_PLATE_D, PIVOT_PLATE_T, PIVOT_PLATE_BOLT_DX, PIVOT_PLATE_BOLT_DY, FLOOR_SUBPLATE_WALL_GAP, LT_STAY_PLATE_HW, LT_STAY_PLATE_T, LT_STAY_BOLT_OFF, LT_STAY_BOLT_HOLE_D, LT_STAY_PANEL_YD, LT_STAY_BOLT_L, LT_STAY_SLEEVE_OD, LT_STAY_SLEEVE_ID, WALL_SLEEVE_L, LT_STAY_EYE_T, LT_STAY_EYE_W, LT_STAY_EYE_HOLE, LT_STAY_EYE_PIN, LT_STAY_EYE_TIP, LT_STAY_EYE_L, LT_STAY_EYE_WELD, LT_STAY_EYE_WELD_PANEL
    from door_end_load import stay_check, JAW_EAR_R
    sc = stay_check()
    fig, ax = plt.subplots(figsize=(18, 15))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(0, 1080)
    ax.set_ylim(-735, 225)
    ln = dict(fc=BG, ec=C_OUT, lw=1.4, zorder=5)
    wit = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)

    # ═══ DETAIL A — pivot floor mount plate (plan; X across, Yd up — far wall at top) ═══
    PW, PD, PT = PIVOT_PLATE_W, PIVOT_PLATE_D, PIVOT_PLATE_T
    bdx, bdy = PIVOT_PLATE_BOLT_DX, PIVOT_PLATE_BOLT_DY
    ex_a, ey_a = (PW - 2 * bdx) // 2, (PD - 2 * bdy) // 2      # hole edge distances
    ax0, ay0 = 175, 70                                        # plate center
    hw, hd = PW / 2, PD / 2
    ax.text(ax0, 205, "DETAIL A — PIVOT FLOOR MOUNT PLATE (plan)", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(ax0, 192, f"{PW}×{fmt_num(PD)}mm × {fmt_stock(PT)} A36 · 1 REQ · bolts DOWN onto the left floor-anchor sub-plate", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    wall_y = ay0 + hd + FLOOR_SUBPLATE_WALL_GAP
    ax.add_patch(Rectangle((ax0 - hw - 30, wall_y), PW + 60, 12, fc="none", ec=C_OUT, lw=0.8, hatch="xx", zorder=4))
    ax.text(ax0, wall_y + 20, "FAR SIDE WALL (inner face)", ha="center", fontsize=6, color=C_DIM, **FONT)
    ax.add_patch(Rectangle((ax0 - hw, ay0 - hd), PW, PD, **ln))
    ax.add_patch(Circle((ax0, ay0), PIVOT_POST_OD / 2, fc="none", ec=C_OUT, lw=1.0, ls=(0, (4, 2)), zorder=6))
    ax.plot([ax0 - hw - 8, ax0 + hw + 8], [ay0, ay0], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=6)
    ax.plot([ax0, ax0], [ay0 - hd - 8, ay0 + hd + 8], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=6)
    for ddx in (-bdx, bdx):
        for ddy in (-bdy, bdy):
            ax.add_patch(Circle((ax0 + ddx, ay0 + ddy), PIVOT_PLATE_HOLE_D / 2, fc=BG, ec=C_OUT, lw=1.1, zorder=7))
    draw_dim_h(ax, ax0 - hw, ax0 + hw, ay0 - hd - 52, f"{fmt_mm(PW)}", fs=6.4, font=FONT, above=False)
    draw_dim_h(ax, ax0 - hw, ax0 - bdx, ay0 - hd - 22, f"{fmt_mm(ex_a)}", fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, ax0 - bdx, ax0 + bdx, ay0 - hd - 22, f"{2 * bdx}mm", fs=6.0, font=FONT, above=False)
    draw_dim_h(ax, ax0 + bdx, ax0 + hw, ay0 - hd - 22, f"{fmt_mm(ex_a)}", fs=6.0, font=FONT, above=False)
    draw_dim_v(ax, ax0 - hw - 52, ay0 - hd, ay0 + hd, f"{fmt_mm(PD)}", fs=6.4, font=FONT, right=False)
    draw_dim_v(ax, ax0 + hw + 22, ay0 - hd, ay0 - bdy, f"{fmt_mm(ey_a)}", fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, ax0 + hw + 22, ay0 - bdy, ay0 + bdy, f"{2 * bdy}mm", fs=6.0, font=FONT, right=True)
    draw_dim_v(ax, ax0 + hw + 22, ay0 + bdy, ay0 + hd, f"{fmt_mm(ey_a)}", fs=6.0, font=FONT, right=True)
    for ddx in (-bdx, bdx):
        ax.plot([ax0 + ddx, ax0 + ddx], [ay0 - bdy, ay0 - hd - 22], **wit)
    for ddy in (-bdy, bdy):
        ax.plot([ax0 + bdx, ax0 + hw + 22], [ay0 + ddy, ay0 + ddy], **wit)
    _leader(ax, ax0 + bdx + 5, ay0 + bdy + 5, ax0 + hw + 72, ay0 + hd - 40, f"4× {fmt_dia(PIVOT_PLATE_HOLE_D)} THRU (M{PIVOT_PLATE_BOLT_D})", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, ax0 + PIVOT_POST_OD / 2, ay0 - 12, ax0 + hw + 45, ay0 - 30,
           f"{fmt_in(PIVOT_POST_OD)} OD ({fmt_dia(PIVOT_POST_OD)}) post, centered —\nfillet-welded all round", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, ax0 + hw, ay0 + hd + FLOOR_SUBPLATE_WALL_GAP / 2, ax0 + hw + 60, ay0 + hd + 30,
           f"{fmt_mm(FLOOR_SUBPLATE_WALL_GAP)} to the wall", color=C_OUT, fs=6.2, ha="left")

    # ═══ DETAIL B — transport-stay EYE on a near bay beam: exterior face view + plan with the stay's jaw pinned to it ═══
    et, ew, eh, ep, el, wp = LT_STAY_EYE_T, LT_STAY_EYE_W, LT_STAY_EYE_HOLE, LT_STAY_EYE_PIN, LT_STAY_EYE_L, LT_STAY_EYE_WELD_PANEL
    bl = 3 * BRACE_RHS                                        # drawn beam length
    bx0, bz0 = 445, 92                                        # face view: beam left x, bottom z
    ax.text(bx0 + 100, 205, "DETAIL B — TRANSPORT-STAY EYE ON THE PANEL", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(bx0 + 100, 192, "2 REQ · the Detail D eye · exterior face, near bay top + bottom beams", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    ax.text(bx0 + bl / 2, bz0 + BRACE_RHS + 30, "FACE VIEW (exterior, eye edge-on)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle((bx0, bz0), bl, BRACE_RHS, fc="none", ec=C_OUT, lw=1.0, hatch="///", zorder=4))      # beam face
    ec_, zc_ = bx0 + bl / 2, bz0 + BRACE_RHS / 2
    ax.add_patch(Rectangle((ec_ - ew / 2 - wp, zc_ - et / 2 - wp), ew + 2 * wp, et + 2 * wp, fc=C_OUT, ec="none", zorder=5))   # fillet all round
    ax.add_patch(Rectangle((ec_ - ew / 2, zc_ - et / 2), ew, et, **{**ln, "zorder": 6}))
    ax.plot([ec_, ec_], [bz0 - 8, bz0 + BRACE_RHS + 6], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=7)
    draw_dim_h(ax, ec_ - ew / 2, ec_ + ew / 2, bz0 + BRACE_RHS + 10, fmt_mm(ew), fs=6.0, font=FONT)
    draw_dim_v(ax, bx0 - 10, bz0, bz0 + BRACE_RHS, fmt_stock(BRACE_RHS), fs=6.0, right=False, font=FONT)
    draw_dim_v(ax, bx0 + bl + 10, bz0, zc_, f"{fmt_in(BRACE_RHS / 2)} ({fmt_mm(BRACE_RHS / 2)})", fs=6.0, right=True, font=FONT)
    ax.plot([ec_ + ew / 2, bx0 + bl + 10], [zc_, zc_], **wit)
    # plan (transport pose): the beam's exterior wall along the top, the eye pointing down off it, the jaw swung to the stay line
    a_ = math.radians(sc["off"])
    ux, uy = math.sin(a_), -math.cos(a_)                      # stay direction from the pin
    yf = 42                                                   # beam exterior face
    py, xs_ = yf - ep, bx0 + 14                               # pin; the drawn wall's left end
    ax.text(ec_, yf + BRACE_RHS / 2 + 6, "PLAN (transport, jaw pinned)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle((xs_, yf), bx0 + bl - xs_, LT_FRAME_T, fc="none", ec=C_OUT, lw=1.0, hatch="////", zorder=4))
    for x_ in (xs_, bx0 + bl):
        ax.plot([x_, x_], [yf, yf + BRACE_RHS / 2], color=C_OUT, lw=0.7, ls=(0, (4, 2)), zorder=4)
    rt = ew / 2
    arc = [(ec_ + rt * math.cos(math.radians(q)), yf - (el - rt) + rt * math.sin(math.radians(q))) for q in range(0, -181, -5)]
    ax.add_patch(Polygon([(ec_ + rt, yf)] + arc + [(ec_ - rt, yf)], closed=True, **ln))
    for sg in (-1, 1):
        ax.add_patch(Polygon([(ec_ + sg * rt, yf), (ec_ + sg * (rt + wp), yf), (ec_ + sg * rt, yf - wp)], closed=True, fc=C_OUT, ec="none", zorder=7))
    at = lambda f, w: (ec_ + ux * f - uy * w, py + uy * f + ux * w)                                             # along the stay, across it
    jr, rr = JAW_EAR_R, 9.5
    ax.add_patch(Polygon([at(-jr, -jr), at(-jr, jr), at(3 * jr, jr), at(3 * jr, -jr)], closed=True, fc="#9AA0A6", ec=C_OUT, lw=1.0, alpha=0.75, zorder=8))   # jaw ears
    ax.add_patch(Polygon([at(3 * jr, -rr), at(3 * jr, rr), at(6 * jr, rr), at(6 * jr, -rr)], closed=True, fc="#9AA0A6", ec=C_OUT, lw=1.0, zorder=8))         # ¾in rod
    ax.add_patch(Circle((ec_, py), eh / 2, fc=BG, ec=C_OUT, lw=1.2, zorder=9))
    ax.plot([ec_, ec_], [yf + 6, py - 2 * jr], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=9.5)
    (xa_, ya_), (xb_, yb_) = at(0, 0), at(6.5 * jr, 0)
    ax.plot([xa_, xb_], [ya_, yb_], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=9.5)
    ax.text(ec_ - 4, py - 2 * jr - 6, f"{sc['off']:.0f}° to the stay", ha="right", va="top", fontsize=6.0, color=C_DIM, **FONT)
    draw_dim_v(ax, bx0 + jr, py, yf, fmt_mm(ep), fs=6.0, right=False, font=FONT)
    ax.plot([bx0 + jr, ec_], [py, py], **wit)
    _leader(ax, ec_ + rt + wp / 2, yf - 2, bx0 + bl + 12, yf - 14, f"{fmt_mm(wp)} fillet all round, E70\n(the most the 0.120in wall takes)", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, *at(2.4 * jr, jr), bx0 + bl + 12, yf - 52, f"3001T514 JAW, ears {sc['ear_clr']:.0f}mm\noff the beam", color=C_OUT, fs=6.0, ha="left")

    # ═══ DETAIL C — near-wall anchor plate (front view + edge view) ═══
    hp, bo, br = LT_STAY_PLATE_HW, LT_STAY_BOLT_OFF, LT_STAY_BOLT_HOLE_D / 2
    _edge = LT_STAY_PLATE_HW - LT_STAY_BOLT_OFF
    cx, cy = 865, 70
    ax.text(cx + 20, 205, "DETAIL C — NEAR-WALL ANCHOR PLATE", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(cx + 20, 192, f"{2 * hp}×{2 * hp}×{fmt_stock(LT_STAY_PLATE_T)} A36 · 4 REQ (inside + outside pair per stay)", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    ax.add_patch(Rectangle((cx - hp, cy - hp), 2 * hp, 2 * hp, **ln))
    for ddx in (-bo, bo):
        for ddz in (-bo, bo):
            ax.add_patch(Circle((cx + ddx, cy + ddz), br, fc=BG, ec=C_OUT, lw=1.1, zorder=6))
    ax.add_patch(Rectangle((cx - LT_STAY_EYE_W / 2, cy - LT_STAY_EYE_T / 2), LT_STAY_EYE_W, LT_STAY_EYE_T, fc=BG, ec=C_OUT, lw=1.1, ls=(0, (3, 2)), zorder=6))
    ax.plot([cx - hp - 8, cx + hp + 8], [cy, cy], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=6)
    ax.plot([cx, cx], [cy - hp - 8, cy + hp + 8], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=6)
    draw_dim_h(ax, cx - hp, cx + hp, cy - hp - 52, f"{2 * hp}mm", fs=6.4, above=False, font=FONT)
    draw_dim_h(ax, cx - hp, cx, cy - hp - 22, f"{fmt_mm(hp)}", fs=6.0, above=False, font=FONT)
    draw_dim_h(ax, cx - hp, cx - bo, cy + hp + 16, f"{fmt_mm(_edge)}", fs=6.0, font=FONT)
    draw_dim_h(ax, cx - bo, cx + bo, cy + hp + 16, f"{2 * bo}mm", fs=6.0, font=FONT)
    draw_dim_h(ax, cx + bo, cx + hp, cy + hp + 16, f"{fmt_mm(_edge)}", fs=6.0, font=FONT)
    draw_dim_v(ax, cx - hp - 52, cy - hp, cy + hp, f"{2 * hp}mm", fs=6.4, right=False, font=FONT)
    draw_dim_v(ax, cx - hp - 22, cy - hp, cy, f"{fmt_mm(hp)}", fs=6.0, right=False, font=FONT)
    draw_dim_v(ax, cx + hp + 16, cy - hp, cy - bo, f"{fmt_mm(_edge)}", fs=6.0, right=True, font=FONT)
    draw_dim_v(ax, cx + hp + 16, cy - bo, cy + bo, f"{2 * bo}mm", fs=6.0, right=True, font=FONT)
    draw_dim_v(ax, cx + hp + 16, cy + bo, cy + hp, f"{fmt_mm(_edge)}", fs=6.0, right=True, font=FONT)
    for ddx in (-bo, bo):
        ax.plot([cx + ddx, cx + ddx], [cy + bo, cy + hp + 16], **wit)
    for ddz in (-bo, bo):
        ax.plot([cx + bo, cx + hp + 16], [cy + ddz, cy + ddz], **wit)
    _leader(ax, cx - bo + br * 0.7, cy - bo + br * 0.7, cx, cy - 26, f"4× {fmt_dia(LT_STAY_BOLT_HOLE_D)} THRU (M16)", color=C_OUT, fs=6.2, ha="center", bbox=tbs_drawing.LBL_BG)
    _leader(ax, cx, cy + LT_STAY_EYE_T / 2, cx - 10, cy + 26, "stay EYE weld (inside\nplate only, Detail D)", color=C_OUT, fs=6.2, ha="center", bbox=tbs_drawing.LBL_BG)
    # edge view: plate thickness
    evx = cx + hp + 75
    ax.add_patch(Rectangle((evx, cy - hp), LT_STAY_PLATE_T, 2 * hp, **ln))
    ax.text(evx + LT_STAY_PLATE_T / 2, cy + hp + 8, "EDGE", ha="center", fontsize=5.8, color=C_DIM, **FONT)
    _leader(ax, evx + LT_STAY_PLATE_T / 2, cy - hp, evx + LT_STAY_PLATE_T / 2, cy - hp - 30, f"{fmt_stock(LT_STAY_PLATE_T)} THK", color=C_OUT, fs=6.2, ha="center")

    # ═══ DETAIL D — the stay eye (plan on the eye + side view), shown on a wall anchor's inside plate ═══
    et, ew, eh = LT_STAY_EYE_T, LT_STAY_EYE_W, LT_STAY_EYE_HOLE
    er = ew / 2                                               # D-end tip radius
    dx0, dyc = 150, -185                                      # plan: root face x, eye centerline y
    ax.text(240, -92, "DETAIL D — STAY EYE", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(240, -105, f"{LT_STAY_EYE_L}×{ew}mm × {fmt_stock(et)} 304 SS plate · 4 REQ: 2 on the wall anchors (shown), 2 on the panel (Detail B)", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    ax.text(dx0 + LT_STAY_EYE_L / 2, -126, "PLAN (on the eye)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle((dx0 - LT_STAY_PLATE_T, dyc - 40), LT_STAY_PLATE_T, 80, fc="none", ec=C_OUT, lw=0.9, hatch="///", zorder=4))
    _yt = dx0 + LT_STAY_EYE_L - er                            # tip-arc center x
    _arc = [(_yt + er * math.cos(math.radians(a)), dyc + er * math.sin(math.radians(a))) for a in range(-90, 91, 5)]
    ax.add_patch(Polygon([(dx0, dyc - er)] + _arc + [(dx0, dyc + er)], closed=True, **ln))
    hcx = dx0 + LT_STAY_EYE_PIN
    ax.add_patch(Circle((hcx, dyc), eh / 2, fc=BG, ec=C_OUT, lw=1.3, zorder=6))
    ax.plot([dx0 - 20, dx0 + LT_STAY_EYE_L + 10], [dyc, dyc], color=C_CL, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=6)
    ax.plot([hcx, hcx], [dyc - er - 8, dyc + er + 8], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=7)
    ax.add_patch(Polygon([(dx0, dyc + er), (dx0 + LT_STAY_EYE_WELD, dyc + er), (dx0, dyc + er + LT_STAY_EYE_WELD)], closed=True, fc=C_OUT, ec="none", zorder=7))
    ax.add_patch(Polygon([(dx0, dyc - er), (dx0 + LT_STAY_EYE_WELD, dyc - er), (dx0, dyc - er - LT_STAY_EYE_WELD)], closed=True, fc=C_OUT, ec="none", zorder=7))
    draw_dim_h(ax, dx0, dx0 + LT_STAY_EYE_L, dyc - er - 46, f"{fmt_mm(LT_STAY_EYE_L)}", fs=6.4, above=False, font=FONT)
    draw_dim_h(ax, dx0, hcx, dyc - er - 20, f"{fmt_mm(LT_STAY_EYE_PIN)}", fs=6.0, above=False, font=FONT)
    draw_dim_h(ax, hcx, dx0 + LT_STAY_EYE_L, dyc - er - 20, f"{fmt_mm(LT_STAY_EYE_TIP)}", fs=6.0, above=False, font=FONT)
    draw_dim_v(ax, dx0 + LT_STAY_EYE_L + 46, dyc - er, dyc + er, f"{fmt_mm(ew)}", fs=6.4, right=True, font=FONT)
    draw_dim_v(ax, dx0 + LT_STAY_EYE_L + 20, dyc - er, dyc, f"{fmt_mm(er)}", fs=6.0, right=True, font=FONT)
    draw_dim_v(ax, dx0 + LT_STAY_EYE_L + 20, dyc, dyc + er, f"{fmt_mm(er)}", fs=6.0, right=True, font=FONT)
    ax.plot([hcx, hcx], [dyc - eh / 2, dyc - er - 20], **wit)
    ax.plot([dx0 + LT_STAY_EYE_L, dx0 + LT_STAY_EYE_L], [dyc, dyc - er - 46], **wit)
    ax.plot([_yt + er, dx0 + LT_STAY_EYE_L + 20], [dyc, dyc], **wit)
    _leader(ax, hcx + eh / 2 * 0.7, dyc + eh / 2 * 0.7, hcx + 14, dyc + er + 20, f"{fmt_dia(eh)} THRU (5/8in jaw pin)", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, _yt + er * math.cos(math.radians(50)), dyc - er * math.sin(math.radians(50)), _yt + 52, dyc - er - 12, f"R{fmt_num(er)} tip", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, dx0 + 2, dyc + er + 2, dx0 - 10, dyc + er + 30, f"{fmt_mm(LT_STAY_EYE_WELD)} fillet, all round\n(panel: {fmt_mm(LT_STAY_EYE_WELD_PANEL)})", color=C_OUT, fs=6.2, ha="right")
    _leader(ax, dx0 - LT_STAY_PLATE_T, dyc - 32, dx0 - 22, dyc - 56, f"inside plate\n(Detail C)", color=C_DIM, fs=6, ha="right")
    # side view (looking along the wall, X): plate thickness + root welds
    svx, svz = 370, -185
    ax.text(svx + LT_STAY_EYE_L / 2, -126, "SIDE VIEW (pin vertical)", ha="center", fontsize=6.6, fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(Rectangle((svx - LT_STAY_PLATE_T, svz - 40), LT_STAY_PLATE_T, 80, fc="none", ec=C_OUT, lw=0.9, hatch="///", zorder=4))
    ax.add_patch(Rectangle((svx, svz - et / 2), LT_STAY_EYE_L, et, **ln))
    for _hx in (svx + LT_STAY_EYE_PIN - eh / 2, svx + LT_STAY_EYE_PIN + eh / 2):
        ax.plot([_hx, _hx], [svz - et / 2, svz + et / 2], color=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=6)
    ax.plot([svx + LT_STAY_EYE_PIN, svx + LT_STAY_EYE_PIN], [svz - et / 2 - 14, svz + et / 2 + 14], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=7)
    ax.add_patch(Polygon([(svx, svz + et / 2), (svx + LT_STAY_EYE_WELD, svz + et / 2), (svx, svz + et / 2 + LT_STAY_EYE_WELD)], closed=True, fc=C_OUT, ec="none", zorder=7))
    ax.add_patch(Polygon([(svx, svz - et / 2), (svx + LT_STAY_EYE_WELD, svz - et / 2), (svx, svz - et / 2 - LT_STAY_EYE_WELD)], closed=True, fc=C_OUT, ec="none", zorder=7))
    _leader(ax, svx + LT_STAY_EYE_L - 10, svz - et / 2, svx + LT_STAY_EYE_L + 20, svz - 34, f"{fmt_stock(et)} THK", color=C_OUT, fs=6.2, ha="left")
    _leader(ax, svx + 3, svz + et / 2 + 2, svx + 26, svz + 34, "E70 both faces", color=C_OUT, fs=6.2, ha="left")

    # ═══ DETAIL E — floor-plate bolt stack (section through one bolt, 1:1) ═══
    ebx, ey0 = 765, -192                                      # bolt CL / sub-plate underside (= floor ply top)
    ST18, sub_x0, sub_x1 = FLOOR_PLATE_T, 700, 845
    ax.text(860, -98, "DETAIL E — FLOOR-PLATE BOLT (section)", ha="center", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(860, -111, "4 REQ · M12 weld nut under each sub-plate hole, in a floor-ply counterbore", ha="center", fontsize=6.3, color=C_DIM, **FONT)
    ax.add_patch(Rectangle((sub_x0, ey0 - CONTAINER_FLOOR_PLY_T), sub_x1 - sub_x0, CONTAINER_FLOOR_PLY_T, fc=C_WOOD, ec=C_OUT, lw=0.9, zorder=3))
    ax.add_patch(Rectangle((ebx - PIVOT_CBORE_D / 2, ey0 - PIVOT_CBORE_DEPTH), PIVOT_CBORE_D, PIVOT_CBORE_DEPTH, fc=BG, ec=C_OUT, lw=0.9, zorder=4))
    ax.add_patch(Rectangle((sub_x0, ey0), sub_x1 - sub_x0, ST18, fc="none", ec=C_OUT, lw=1.1, hatch="///", zorder=4))
    ax.add_patch(Rectangle((ebx - (PW / 2 - bdx), ey0 + ST18), sub_x1 - (ebx - (PW / 2 - bdx)), PT,
                           fc="none", ec=C_OUT, lw=1.3, hatch="\\\\\\", zorder=4))
    ax.add_patch(Rectangle((ebx - PIVOT_WELD_NUT_AF / 2, ey0 - PIVOT_WELD_NUT_H), PIVOT_WELD_NUT_AF, PIVOT_WELD_NUT_H, fc="#9AA0A8", ec=C_OUT, lw=1.0, zorder=5))
    for s in (-1, 1):                                         # 3mm fillet nut → sub-plate underside
        ax.add_patch(Polygon([(ebx + s * PIVOT_WELD_NUT_AF / 2, ey0), (ebx + s * (PIVOT_WELD_NUT_AF / 2 + 3), ey0),
                              (ebx + s * PIVOT_WELD_NUT_AF / 2, ey0 - 3)], closed=True, fc=C_OUT, ec="none", zorder=6))
    e_tip = ey0 + ST18 + PT + M12_SPLIT_T - PIVOT_FLOOR_BOLT_L
    e_top = ey0 + ST18 + PT
    ax.add_patch(Rectangle((ebx - PIVOT_PLATE_BOLT_D / 2, e_tip), PIVOT_PLATE_BOLT_D, e_top - e_tip, fc="#6E6E78", ec=C_OUT, lw=0.9, zorder=7))
    ax.add_patch(Rectangle((ebx - M12_SPLIT_OD / 2, e_top), M12_SPLIT_OD, M12_SPLIT_T, fc="#B0B0B8", ec=C_OUT, lw=0.8, zorder=7))
    ax.add_patch(Rectangle((ebx - M12_HEAD_AF / 2, e_top + M12_SPLIT_T), M12_HEAD_AF, M12_HEAD_H, fc="#3A3A42", ec=C_OUT, lw=0.9, zorder=7))
    ax.plot([ebx, ebx], [e_tip - 6, e_top + M12_SPLIT_T + M12_HEAD_H + 6], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=8)
    _leader(ax, ebx + M12_HEAD_AF / 2, e_top + M12_SPLIT_T + M12_HEAD_H / 2, 870, -150,
            f"M12×{PIVOT_FLOOR_BOLT_L} Gr.8.8 (91280A722) + split lock", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, sub_x1, ey0 + ST18 + PT / 2, 870, -164, f"{fmt_stock(PT)} FLOOR MOUNT PLATE, {fmt_dia(PIVOT_PLATE_HOLE_D)} hole", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, sub_x1, ey0 + ST18 / 2, 870, -178, f"{fmt_stock(ST18)} SUB-PLATE, {fmt_dia(PIVOT_SUBPLATE_HOLE_D)} for the nut pilot (not tapped)", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, ebx + PIVOT_WELD_NUT_AF / 2, ey0 - PIVOT_WELD_NUT_H / 2, 870, -196,
            f"M12 HEX WELD NUT 93337A700 ({PIVOT_WELD_NUT_AF}mm A/F × {fmt_mm(PIVOT_WELD_NUT_H)}, pilot in the hole),\n3mm fillet on 3 flats", color=C_OUT, fs=6.0, ha="left")
    _leader(ax, ebx + PIVOT_CBORE_D / 2, ey0 - PIVOT_CBORE_DEPTH + 3, 870, -220,
            f"{fmt_dia(PIVOT_CBORE_D)} × {fmt_mm(PIVOT_CBORE_DEPTH)} COUNTERBORE in the\n{fmt_mm(CONTAINER_FLOOR_PLY_T)} floor ply, before the plate is laid", color=C_OUT, fs=6.0, ha="left")
    draw_dim_v(ax, ebx - PIVOT_CBORE_D / 2 - 24, ey0 - PIVOT_CBORE_DEPTH, ey0, fmt_mm(PIVOT_CBORE_DEPTH), fs=5.6, font=FONT, right=False)
    draw_dim_v(ax, sub_x0 - 10, ey0 - CONTAINER_FLOOR_PLY_T, ey0, fmt_mm(CONTAINER_FLOOR_PLY_T), fs=5.6, font=FONT, right=False)
    draw_dim_h(ax, ebx - PIVOT_CBORE_D / 2, ebx + PIVOT_CBORE_D / 2, ey0 - CONTAINER_FLOOR_PLY_T - 10, fmt_dia(PIVOT_CBORE_D), fs=5.6, font=FONT, above=False)

    _sheet18_roof_bracket(ax)

    draw_notes(ax, [
        "PLATE NOTES:",
        "1. Material A36 mild steel throughout; break all edges; prime + matte-black paint after welding.",
        f"2. Detail A: post fillet-welded all round, centered on the plate; 4× M12×{PIVOT_FLOOR_BOLT_L} Gr.8.8 down through the left floor-anchor sub-plate into M12 hex weld nuts welded under it, each in a {fmt_dia(PIVOT_CBORE_D)} × {fmt_mm(PIVOT_CBORE_DEPTH)} counterbore in the floor ply (Detail E): the full {fmt_mm(PIVOT_WELD_NUT_H)} nut is engaged and the tip runs {PIVOT_FLOOR_BOLT_PAST:.1f}mm past it, clear of the cross-member under the ply (Walkway Report §5.2). The post axis is {fmt_mm(C_WID - PIVOT_YD)} off the far wall, so the plate is rectangular.",
        f"3. Detail B: a Detail D eye welded edge-on, horizontal, on the exterior face of the near bay top and bottom beams at Yd{fmt_num(LT_STAY_PANEL_YD)}, centered on the beam: clear of the corner skins' bonded edge channels, so no skin is cut. It is fixed and the jaw pins to it, so the stay pushes as well as pulls. Checked for one stay alone at 0.8 g, {sc['P'] / 1e3:.1f} kN either way: weld SF {sc['sf_weld']:.0f}, beam wall SF {sc['sf_wall']:.0f}, stay buckling SF {sc['sf_buckle']:.1f} (hingepanel report §5.2).",
        f"4. Detail C: plate pair clamps the near wall with 4× M16×{LT_STAY_BOLT_L} Gr.8.8, 225 N·m. Each bolt carries a CRUSH SLEEVE ({fmt_stock(LT_STAY_SLEEVE_OD)} OD × {fmt_stock((LT_STAY_SLEEVE_OD - LT_STAY_SLEEVE_ID) / 2)} wall DOM, L≈{fmt_mm(round(WALL_SLEEVE_L))}, cut to the measured corrugation hollow) so the preload cannot fold the single wall sheet. The stay eye (Detail D) welds to the inside plate at its center.",
        f"5. Detail D: {fmt_stock(LT_STAY_EYE_T)} A36 eye, 4 off from one 2½ × 12in bar: {4 * LT_STAY_EYE_L}mm + 3 kerfs. On the wall anchors: {fmt_mm(LT_STAY_EYE_WELD)} fillet all round its root onto the inside plate center (E70), standing HORIZONTAL so the 5/8in jaw pin is vertical and the stay's plan angle swings free. Two 1/4in spacer washers fill each 0.938in jaw. "
        f"Checked to AISC 360-16 §D5/§J7 (A36, Fy 250 / Fu 400 MPa): pin bearing {sc['eye_rb'] / 1e3:.0f} kN governs (tension rupture {sc['eye_rt'] / 1e3:.0f} kN, shear rupture {sc['eye_rs'] / 1e3:.0f} kN, root weld 163 kN) against {sc['P'] / 1e3:.1f} kN, and its ASD allowable ({sc['eye_rb'] / 2e3:.0f} kN) exceeds the 23 kN turnbuckle rating.",
        f"6. Detail F: the container's top side rail is ASSUMED ({CONTAINER_TOP_RAIL} × {CONTAINER_TOP_RAIL} × {fmt_mm(CONTAINER_TOP_RAIL_T)} RHS, outer face flush with the wall crests, top at the ceiling): MEASURE its section, inner face and underside before the ear is welded to the cap, and set the ear to suit. Plug the post end first: plug welded all round, ground flush with the post end and the post OD so the hub passes over it. The hub goes on before the bracket. At install: bolt the bracket to the post, mark the 3 rail holes through the ear, take the bracket off, drill and set the rivet nuts (drill size from the nut's drawing), then refit with M10 flat washers over each nut flange to fill the gap. The bracket holds the post top in plan only; it stays clear of the roof sheet.",
    ], 40, -540, spacing=11, fs=6.6, title_fs=7.4, color=C_OUT, title_color=C_OUT, width=1000, wrap=190, border_color=C_DIM, font=FONT)

    title_block(ax, f"SHEET 18 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="PIVOT + TRANSPORT-LOCK PLATES — FLOOR MOUNT PLATE · ROOF BRACKET · PANEL EYE · NEAR-WALL ANCHOR · STAY EYE",
                scale_note="TRUE mm · DETAILS AT ONE SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.045)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet18.png"), dpi=DIAGRAM_DPI,
                bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet18.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 19 — Fixed door frame: cut list + drilling (as built by generate_lighttrap_model.door_frame()).
# Interior elevation (Yd × Z, near wall Yd0 at LEFT) inside the assumed container doorway + sections at a wall tab, a sill screw and the tie bolt.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet19():
    from tbs_constants import (DOOR_FRAME_FACE as FW, DOOR_FRAME_DEPTH as FD, HP_BOX_SLEEVE_OD, LATCH_PULL_N, DOOR_FRAME_FIT, DOOR_STILE_X,
                               DOOR_TAB_ZS, DOOR_TAB_T, DOOR_TAB_H, DOOR_TAB_L, DOOR_TAB_X0, DOOR_TAB_BOLT_X, DOOR_TAB_BOLT_X_RANGE, DOOR_TAB_BOLT_DZ,
                               DOOR_TAB_BACK_W, DOOR_TAB_BACK_T, DOOR_TAB_WELD, DOOR_TAB_PLY_NOTCH, DOOR_TIE_YD, DOOR_TIE_Z, DOOR_TIE_SPACER_N, DOOR_TIE_HEAD_N,
                               DOOR_SILL_SCREW_YDS, DOOR_SILL_SCREW_P, DOOR_SILL_SCREW_L, DOOR_SILL_SCREW_D, DOOR_SILL_SCREW_HEAD_D, DOOR_SILL_SCREW_HEAD_H,
                               DOOR_SILL_T, DOOR_SILL_SCREW_DRILL_MAX, WALL_SLEEVE_OD, WALL_SLEEVE_L, M12_D, M12_HEAD_AF, M12_HEAD_H,
                               M12_WASHER_OD, M12_WASHER_T, M12_SPLIT_T, M12_NUT_H)
    from door_end_load import frame_check
    fc = frame_check()
    W, H = C_WID, C_HGT
    Y0, Y1, t_wall = DOOR_FRAME_YD0, DOOR_FRAME_YD1, DOOR_FRAME_T
    P0, P1, zb = HEADER_PLATE_Z0, HEADER_PLATE_Z1, HEADER_PLATE_BOLT_Z
    C_CONT = "#D9C7A0"                                            # container steel (assumed)
    H0, BAND = 10.6, 3.0                                   # the section details sit in a band under the elevation, not inside the frame
    fig = plt.figure(figsize=(17, H0 + BAND))
    up = lambda r: [r[0], (r[1] * H0 + BAND) / (H0 + BAND), r[2], r[3] * H0 / (H0 + BAND)]
    fig.patch.set_facecolor(BG)

    # ── interior elevation ──
    ax = fig.add_axes(up([0.02, 0.08, 0.60, 0.89]))
    ax.set_facecolor(BG); ax.set_aspect("equal"); ax.axis("off")
    m, q, r1, r2, r3 = 45, 18, 90, 175, 270                       # layout: symbol sizes (header bolt, box bolt), dim rows off the frame
    ax.set_xlim(-560, W + 560); ax.set_ylim(-330, H + 330)
    # container rear frame round the doorway: corner posts, header (assumed)
    for x0, z0, w, h in ((0, 0, DOOR_REVEAL, H), (W - DOOR_REVEAL, 0, DOOR_REVEAL, H), (DOOR_REVEAL, DOOR_OPENING_H, DOOR_OPENING_W, H - DOOR_OPENING_H)):
        ax.add_patch(Rectangle((x0, z0), w, h, fc=C_CONT, ec=C_OUT, lw=0.8, alpha=0.55, zorder=2))
    for x0, z0, w, h in ((Y0, 0, DOOR_FRAME_W, FW), (Y0, FW, FW, DOOR_FRAME_STILE_L), (Y1 - FW, FW, FW, DOOR_FRAME_STILE_L)):
        ax.add_patch(Rectangle((x0, z0), w, h, fc=C_STEEL, ec=C_OUT, lw=1.2, zorder=4))
    ax.add_patch(Polygon(_header_plate(), closed=True, fc="#8C9AAE", ec=C_OUT, lw=1.2, zorder=4))
    for y in (0, W - HP_CAST_YD):                                 # the container's corner castings
        ax.add_patch(Rectangle((y, HP_CAST_Z0), HP_CAST_YD, H - HP_CAST_Z0, fc=C_CONT, ec="#C02020", lw=1.0, hatch="xx", zorder=3))
    for yb in HEADER_PLATE_BOLT_YDS:
        ax.add_patch(Circle((yb, zb), m / 2, fc="white", ec=C_OUT, lw=1.0, zorder=6))
        ax.plot([yb, yb], [zb, P1 + r1], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=3)
    ax.add_patch(Circle((DOOR_TIE_YD, DOOR_TIE_Z), m / 3, fc=C_CL, ec=C_OUT, lw=1.0, zorder=6))                       # tie bolt, header plate → box
    ax.add_patch(Rectangle((0, PANEL_FLOOR_GAP_SIDE), HP_FIXED_BOX_YD1, HP_CORNER_Z_TOP - PANEL_FLOOR_GAP_SIDE, fc="none", ec=C_DIM, lw=0.8, ls=(0, (5, 3)), zorder=5))      # fixed left box (behind)
    for tz in DOOR_TAB_ZS:                                        # wall tabs, edge-on against the near side wall
        ax.add_patch(Rectangle((0, tz - DOOR_TAB_H / 2), 2 * DOOR_TAB_T, DOOR_TAB_H, fc=C_CL, ec=C_OUT, lw=0.8, zorder=7))
    for yb in DOOR_SILL_SCREW_YDS:                                # sill screws, down through the threshold
        ax.plot([yb, yb], [-m, FW + q / 2], color=C_OUT, lw=2.0, solid_capstyle="butt", zorder=6)
        ax.add_patch(Rectangle((yb - q, FW), 2 * q, q, fc="#3A3A42", ec=C_OUT, lw=0.6, zorder=7))
    for zc in HP_BOX_BOLT_ZS:
        for by in (HP_BOX_BOLT_YD, W - HP_BOX_BOLT_YD):      # left stile → fixed left box; right stile → fixed far box
            ax.add_patch(Rectangle((by - q, zc - q), 2 * q, 2 * q, fc="#D9C27A", ec=C_OUT, lw=1.0, zorder=6))
        ax.plot([-m, HP_BOX_BOLT_YD - q], [zc, zc], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
        ax.text(-1.2 * m, zc, f"Z{zc}", ha="right", va="center", fontsize=5.8, color=C_DIM, **FONT)
    # dims
    draw_dim_h(ax, Y0, HEADER_PLATE_BOLT_YDS[0], P1 + r1, fmt_mm(HEADER_PLATE_BOLT_YDS[0] - Y0), fs=5.8, font=FONT)
    by = HEADER_PLATE_BOLT_YDS
    for a, b in ((by[0], by[1]), (by[-2], by[-1])):
        draw_dim_h(ax, a, b, P1 + r1, fmt_mm(b - a), fs=5.8, font=FONT)
    draw_dim_h(ax, by[1], by[-2], P1 + r1, f"{HEADER_PLATE_BOLT_N - 3}× {HEADER_PLATE_BOLT_P}mm = {fmt_mm(by[-2] - by[1])}", fs=5.8, font=FONT)
    draw_dim_h(ax, Y0, Y1, P1 + r2, f"{fmt_mm(DOOR_FRAME_W)} THRESHOLD + HEADER PLATE (cut)", fs=7, font=FONT)
    draw_dim_h(ax, DOOR_REVEAL, W - DOOR_REVEAL, -r2, f"{fmt_mm(DOOR_OPENING_W)} DOORWAY (assumed — measure)", fs=6.2, font=FONT, above=False)
    draw_dim_v(ax, W + r1, FW, P0, f"{fmt_mm(DOOR_FRAME_STILE_L)} STILE (cut)", fs=6.5, font=FONT, right=True)
    draw_dim_v(ax, W + r2, 0, P1, f"{fmt_mm(P1)} OVERALL", fs=7, font=FONT, right=True)
    for z0, z1 in ((0, DOOR_TAB_ZS[0]), (DOOR_TAB_ZS[0], DOOR_TAB_ZS[1])):
        draw_dim_v(ax, W + r3, z0, z1, f"{fmt_mm(z1 - z0)}" + (" TABS" if z0 else ""), fs=5.8, font=FONT, right=True)
        ax.plot([2 * DOOR_TAB_T, W + r3], [z1, z1], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
    n_ = len(DOOR_SILL_SCREW_YDS) - 1
    draw_dim_h(ax, Y0, DOOR_SILL_SCREW_YDS[0], -r1, fmt_mm(DOOR_SILL_SCREW_YDS[0] - Y0), fs=5.8, font=FONT, above=False)
    draw_dim_h(ax, DOOR_SILL_SCREW_YDS[0], DOOR_SILL_SCREW_YDS[-1], -r1, f"{n_}× {fmt_mm(round(DOOR_SILL_SCREW_P))} = {fmt_mm(DOOR_SILL_SCREW_YDS[-1] - DOOR_SILL_SCREW_YDS[0])} SILL SCREWS", fs=5.8, font=FONT, above=False)
    draw_dim_v(ax, -r2 - r1, 0, DOOR_OPENING_H, f"{fmt_mm(DOOR_OPENING_H)} DOORWAY (assumed — measure)", fs=6.2, font=FONT, right=False)
    ax.plot([-r2 - r1, DOOR_REVEAL], [DOOR_OPENING_H, DOOR_OPENING_H], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
    draw_dim_h(ax, Y0, Y0 + FW, FW + r1, f"{fmt_stock(FW)} FACE", fs=6, font=FONT, above=False, lbl_bg=True)
    # labels
    cx = W / 2
    _leader(ax, HEADER_PLATE_BOLT_YDS[3], zb - m / 2, cx + r3, H - 395,
           f"HEADER PLATE {fmt_in(HEADER_PLATE_T)[:-2]} × {fmt_in(HEADER_PLATE_H)} flat bar, Z{fmt_num(P0)}–{fmt_num(P1)}\n"
           f"{HEADER_PLATE_BOLT_N}× {fmt_dia(LT_FRAME_ANCHOR_D + 1)} THRU at Z{zb} — M10×{LT_FRAME_ANCHOR_L} into the container\'s door header (Sheet 12 Detail B)", color=C_OUT, fs=6.2)
    _leader(ax, 2 * DOOR_TAB_T, DOOR_TAB_ZS[1], 830, DOOR_TAB_ZS[1] - r1,
           f"2× {fmt_in(DOOR_TAB_T)} WALL TABS at the cam latches, on the fixed left box\n(edge-on; section at right)", color=C_OUT, fs=6.2)
    _leader(ax, DOOR_TIE_YD + m / 3, DOOR_TIE_Z, 640, H - 300,
           f"1× {fmt_dia(LT_FRAME_ANCHOR_D + 1)} THRU the plate at Yd{DOOR_TIE_YD}, Z{DOOR_TIE_Z}:\nTIE BOLT into the box", color=C_OUT, fs=6.2)
    _leader(ax, HP_BOX_BOLT_YD + q, HP_BOX_BOLT_ZS[2], 700, HP_BOX_BOLT_ZS[2] + r1,
           f"{2 * len(HP_BOX_BOLT_ZS)}× {fmt_dia(HP_BOX_BOLT_D + 1)} THRU — M{HP_BOX_BOLT_D} BOX BOLTS, {len(HP_BOX_BOLT_ZS)} per stile\n(left → fixed left box, right → fixed far box; Sheet 8)", color=C_OUT, fs=6.2)
    _leader(ax, W - r1, (P1 + H) / 2, W + r3, H + r2, "container DOOR HEADER,\nCORNER POSTS + CASTINGS\n(assumed)", color=C_DIM, fs=6)
    ax.text(cx, H + 290, "FIXED DOOR FRAME — INTERIOR ELEVATION (near wall Yd0 at LEFT)", ha="center", va="bottom",
            fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax.text(cx, -r3, f"○ {fmt_dia(LT_FRAME_ANCHOR_D + 1)} header bolt   ■ {fmt_dia(HP_BOX_BOLT_D + 1)} box bolt   ▬ #14 sill screw   ● tie bolt + tabs (blue)", ha="center", va="center",
            fontsize=6, color=C_DIM, **FONT)

    # ── insets in the open doorway: a sill screw (X–Z) and the tie bolt (X–Z), doors LEFT → room RIGHT ──
    pal = dict(steel=C_STEEL, bolt="#6E6E78", head="#3A3A42", zinc="#B0B0B8", nut="#B8A060")
    def rect(a, x, y, w, h, fc=BG, z=5, **kw):
        a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=C_OUT, lw=kw.pop("lw", 0.9), zorder=z, **kw))
    def inset(pos, xlim, ylim, title):
        a = fig.add_axes(pos); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off"); a.set_xlim(*xlim); a.set_ylim(*ylim)
        a.add_patch(Rectangle((xlim[0], ylim[0]), xlim[1] - xlim[0], ylim[1] - ylim[0], fc=BG, ec="none", zorder=0))
        a.text(xlim[0], ylim[1], title, ha="left", va="top", fontsize=7, fontweight="bold", color=C_OUT, **FONT)
        return a
    x0, x1, xs = DOOR_FRAME_X0, DOOR_FRAME_X0 + FD, DOOR_STILE_X
    a = inset([0.090, 0.055, 0.215, 0.205], (-72, 74), (-50, 94), "SILL SCREW (section X–Z)")
    rect(a, x0, 0, FD, FW, fc=pal["steel"], hatch="///", lw=1.2); rect(a, x0 + t_wall, t_wall, FD - 2 * t_wall, FW - 2 * t_wall, lw=0.5)
    rect(a, x0 - FD / 2, -DOOR_SILL_T, 2 * FD, DOOR_SILL_T, fc=C_CONT, z=4, hatch="xx")
    d = DOOR_SILL_SCREW_D
    rect(a, xs - d / 2, FW - DOOR_SILL_SCREW_L + d, d, DOOR_SILL_SCREW_L - d, fc=pal["bolt"], z=7, lw=0.7)
    a.add_patch(Polygon([(xs - d / 2, FW - DOOR_SILL_SCREW_L + d), (xs + d / 2, FW - DOOR_SILL_SCREW_L + d), (xs, FW - DOOR_SILL_SCREW_L)], closed=True, fc=pal["bolt"], ec=C_OUT, lw=0.7, zorder=7))
    rect(a, xs - DOOR_SILL_SCREW_HEAD_D / 2, FW, DOOR_SILL_SCREW_HEAD_D, DOOR_SILL_SCREW_HEAD_H, fc=pal["head"], z=7)
    draw_dim_v(a, x0 - FD / 2, 0, FW, fmt_stock(FW), fs=5.6, font=FONT, right=False)
    _leader(a, xs + DOOR_SILL_SCREW_HEAD_D / 2, FW + 3, x1 + 6, 76, "#14 × 3½in self-drilling\n(90822A536); drill both\nthreshold walls Ø7 first", color=C_OUT, fs=5.6, ha="left")
    _leader(a, x1, t_wall / 2, x1 + 6, 34, "threshold", color=C_OUT, fs=5.6, ha="left")
    _leader(a, x0 + 1.5 * FD - 3, -DOOR_SILL_T / 2, x1 + 6, -20, f"container DOOR SILL\n(assumed {fmt_mm(DOOR_SILL_T)}; the tip\ndrills {fmt_mm(DOOR_SILL_SCREW_DRILL_MAX)} at most)", color="#C02020", fs=5.6, ha="left")
    ti, tw = DOOR_TIE_Z, LT_FRAME_WASHER_T
    a = inset([0.345, 0.055, 0.215, 0.205], (-66, 80), (ti - 44, ti + 100), "TIE BOLT (section X–Z)")
    zt, xhd = HP_CORNER_Z_TOP, HEADER_PLATE_X0 - DOOR_TIE_HEAD_N * tw
    rect(a, HEADER_PLATE_X0, P0, HEADER_PLATE_T, ti + 60 - P0, fc=pal["steel"], hatch="///", lw=1.2)
    rect(a, -HP_EPDM_GAP, PANEL_Z_TOP - HP_EPDM_W, HP_EPDM_GAP, zt - PANEL_Z_TOP + HP_EPDM_W, fc=C_GASKT, z=4)
    bw, xr_ = HP_FIXED_BOX_T, DOOR_TAB_X0
    for xw in (0, xr_ - bw):
        rect(a, xw, ti - 40, bw, zt - (ti - 40), fc=pal["steel"], hatch="\\\\\\", z=4)
    rect(a, -HP_EPDM_GAP, ti - LT_FRAME_WASHER_OD / 2, DOOR_TIE_SPACER_N * tw, LT_FRAME_WASHER_OD, fc=pal["zinc"], z=6, lw=0.6)
    rect(a, xhd, ti - LT_FRAME_WASHER_OD / 2, DOOR_TIE_HEAD_N * tw, LT_FRAME_WASHER_OD, fc=pal["zinc"], z=6, lw=0.6)
    rect(a, -LT_FRAME_RIVNUT_FL_T, ti - LT_FRAME_RIVNUT_FL_D / 2, LT_FRAME_RIVNUT_FL_T, LT_FRAME_RIVNUT_FL_D, fc=pal["nut"], z=6, lw=0.5)
    rect(a, 0, ti - LT_FRAME_RIVNUT_BODY_D / 2, LT_FRAME_RIVNUT_SET_L, LT_FRAME_RIVNUT_BODY_D, fc=pal["nut"], z=5, lw=0.7)
    rect(a, xhd, ti - LT_FRAME_ANCHOR_D / 2, LT_FRAME_ANCHOR_L, LT_FRAME_ANCHOR_D, fc=pal["bolt"], z=7, lw=0.7)
    rect(a, xhd - LT_FRAME_ANCHOR_HEAD_K, ti - LT_FRAME_ANCHOR_HEAD_S / 2, LT_FRAME_ANCHOR_HEAD_K, LT_FRAME_ANCHOR_HEAD_S, fc=pal["head"], z=7)
    draw_dim_v(a, xhd - LT_FRAME_ANCHOR_HEAD_K - 4, P0, ti, fmt_mm(ti - P0), fs=5.6, font=FONT, right=False)
    rx = xr_ + 5
    _leader(a, HEADER_PLATE_X0 + HEADER_PLATE_T, ti + 48, 2, ti + 78, "header plate", color=C_OUT, fs=5.6, ha="left")
    _leader(a, -HP_EPDM_GAP / 2, ti + LT_FRAME_WASHER_OD / 2 - 2, rx, ti + 50, f"{DOOR_TIE_SPACER_N} M10 washers =\nthe {fmt_mm(HP_EPDM_GAP)} EPDM gap", color=C_OUT, fs=5.6, ha="left")
    _leader(a, LT_FRAME_RIVNUT_SET_L - 1, ti + LT_FRAME_RIVNUT_BODY_D / 2, rx, ti + 24, "M10 rivet nut\n95105A207 in\nthe box wall", color=C_OUT, fs=5.6, ha="left")
    _leader(a, xhd + LT_FRAME_ANCHOR_L - 2, ti - 3, rx, ti - 16, f"M10×{LT_FRAME_ANCHOR_L} (91280A642),\n{DOOR_TIE_HEAD_N} washers under\nthe head", color=C_OUT, fs=5.6, ha="left")

    # ── a top corner, seen from the room: the casting, the notch round it and what closes the gaps ──
    a = fig.add_axes([0.63, 0.232, 0.36, 0.165]); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off")
    zc, zf, yn = HP_CORNER_Z_TOP, HP_CAST_Z0, Y0 + HEADER_PLATE_NOTCH
    a.set_xlim(-108, 312); a.set_ylim(2232, 2376)
    a.text(-104, 2375, "TOP CORNER (near side, from the room; the far one mirrors it)", ha="left", va="top", fontsize=7, fontweight="bold", color=C_OUT, **FONT)
    ztop, zb0, xcut, xt = 2358, 2240, 190, 204                                                                                       # view broken off here
    rect(a, -CONTAINER_WALL_SHEET_T, zb0, CONTAINER_WALL_SHEET_T, ztop - zb0, fc=C_CONT, z=3)                                         # side wall, at a flat
    a.add_patch(Polygon([(Y0, P0), (xcut, P0), (xcut, ztop), (yn, ztop), (yn, zc), (Y0, zc)], closed=True, fc="#8C9AAE", ec=C_OUT, lw=1.0, zorder=3))
    rect(a, 0, zf, HP_CAST_YD, ztop - zf, fc=C_CONT, z=5, hatch="xx")
    rect(a, HP_CAST_YD, zc, yn - HP_CAST_YD, ztop - zc, fc="#151515", z=6, lw=0.3)
    rect(a, 0, zb0, HP_FIXED_BOX_YD1, zc - zb0, fc="#E8DCC0", z=4)
    rect(a, 0, zc, HP_CAST_FOAM[1], zf - zc, fc=C_GASKT, z=7, lw=0.6)
    a.add_patch(Circle((by[0], zb), LT_FRAME_ANCHOR_HEAD_S / 2, fc=pal["head"], ec=C_OUT, lw=0.7, zorder=8))
    draw_dim_h(a, Y0, yn, zb0 + 9, f"{fmt_mm(HEADER_PLATE_NOTCH)} NOTCH", fs=5.6, font=FONT, lbl_bg=True)
    for y in (Y0, yn):
        a.plot([y, y], [zb0 + 9, zc], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=9)
    _leader(a, HP_CAST_YD / 3, zf + 29, -12, zf + 42, f"container CORNER CASTING\n(nominal: Z{fmt_num(zf)}, {fmt_mm(HP_CAST_YD)} in\nfrom the wall): MEASURE", color="#C02020", fs=5.6, ha="right")
    _leader(a, 3, (zc + zf) / 2, -12, zc + 10, f"3/8in closed-cell FOAM {HP_CAST_FOAM[0]} × {fmt_mm(HP_CAST_FOAM[1])},\nstuck under the casting, from\nX{HP_CAST_FOAM_X0} (over the plate's edge)\nback; pressed to {fmt_mm(zf - zc)}", color=C_OUT, fs=5.6, ha="right")
    _leader(a, 20, zc - 20, -12, zc - 28, f"fixed box + ply end at Z{fmt_num(zc)},\nas the pivot-edge stile does\nat the far side", color=C_OUT, fs=5.6, ha="right")
    _leader(a, (HP_CAST_YD + yn) / 2, ztop - 13, xt, ztop - 6, f"black SEALANT up the {fmt_mm(yn - HP_CAST_YD)}\ngap, casting to notch", color=C_OUT, fs=5.6, ha="left")
    _leader(a, by[0] + 8, zb, xt, zb, f"end bolt, {fmt_mm(by[0] - Y0)} from\nthe plate's end", color=C_OUT, fs=5.6, ha="left")
    _leader(a, xcut - 6, zc + 10, xt, zc + 12, "header plate, notched\nto fit the casting", color=C_OUT, fs=5.6, ha="left")
    a.text(xt, zc - 28, "CONFIRM AFTER MEASURING\n(checkpoint 2), then cut", ha="left", va="center", fontsize=6, fontweight="bold", color="#C02020", **FONT)

    # ── the side wall's fold beside the box, in plan ──
    a = fig.add_axes([0.63, 0.055, 0.36, 0.165]); a.set_facecolor(BG); a.set_aspect("equal"); a.axis("off")
    a.set_xlim(-108, 172); a.set_ylim(-46, 50)
    a.text(-105, 49, "SIDE-WALL FOLD beside the box (plan; floor to the corner casting, both sides)", ha="left", va="top", fontsize=7, fontweight="bold", color=C_OUT, **FONT)
    bends = [CONTAINER_FLAT_X + (k - 9) * CONTAINER_CORR_PITCH + sg * (CONTAINER_CORR_CREST / 2 + d) for k in range(-1, 3) for sg in (-1, 1) for d in (0, CONTAINER_CORR_WEB)]
    fold_line = lambda x0, x1: [(x, -side_wall_fold(x)) for x in sorted([x0, x1] + [q for q in bends if x0 < q < x1])]
    wall = fold_line(-60, 118)
    a.plot(*zip(*wall), color="#7A5A10", lw=2.6, solid_joinstyle="miter", zorder=4)
    hb = 30                                                                                          # box walls broken off here
    for xw in (0, DOOR_TAB_X0 - bw):
        rect(a, xw, 0, bw, hb, fc=pal["steel"], hatch="///", z=5)
    rect(a, bw, 0, DOOR_TAB_X0 - 2 * bw, bw, fc=pal["steel"], hatch="///", z=5)
    rect(a, DOOR_TAB_X0, 0, HP_FIXED_PLY_T, hb, fc="#E8DCC0", z=5)
    xw0, xl, dim_y = -34, 62, -36
    f0, f1 = HP_FOLD_FOAM_X, HP_FOLD_FOAM_X + HP_FOLD_FOAM_T
    a.add_patch(Polygon([(f0, 0), (f1, 0), (f1, -side_wall_fold(f1)), (f0, -side_wall_fold(f0))], closed=True, fc=C_GASKT, ec=C_OUT, lw=0.9, zorder=6))
    draw_dim_h(a, f0, f1, dim_y, fmt_in(HP_FOLD_FOAM_T), fs=5.6, font=FONT, above=False)
    for x in (f0, f1):
        a.plot([x, x], [dim_y, -side_wall_fold(x)], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=5)
    _leader(a, f1 - 3, -9, xl, 6, f"FOAM STRIP {fmt_in(HP_EPDM_W)} × {fmt_in(HP_FOLD_FOAM_T)} (8694K97) on edge,\nZ0–{fmt_num(HP_FOLD_FOAM_L)}, cut to the fold (here up to\n{math.ceil(side_wall_fold(f1))}mm deep), bedded in black sealant", color=C_OUT, fs=5.6, ha="left")
    _leader(a, DOOR_TAB_X0 + 8, 22, xl, 30, "fixed left box + ply; below Z282\nthe strip backs the apron", color=C_OUT, fs=5.6, ha="left")
    _leader(a, xw0, -side_wall_fold(xw0), xw0 - 6, -26, "side wall", color=C_OUT, fs=5.6, ha="center")
    a.text(xl, -39, "CONFIRM AFTER MEASURING: trace\nthe real folds, then cut the strip", ha="left", va="center", fontsize=6, fontweight="bold", color="#C02020", **FONT)

    # ── plan section at a wall tab: X across (doors LEFT → room RIGHT), Yd up ──
    axs = fig.add_axes(up([0.63, 0.50, 0.36, 0.46]))
    axs.set_facecolor(BG); axs.set_aspect("equal"); axs.axis("off")
    axs.set_xlim(-84, 236); axs.set_ylim(-82, 214)
    sbox = lambda x, y, w, h, fc=BG, z=5, **kw: rect(axs, x, y, w, h, fc=fc, z=z, **kw)
    tx1, bx, bw = DOOR_TAB_X0 + DOOR_TAB_L, DOOR_TAB_BOLT_X, HP_FIXED_BOX_T
    yo = -(CONTAINER_CORRUGATION_DEPTH)                                                                               # outer face of the wall
    sbox(DOOR_POST_X_MAX - 60, yo, 52, DOOR_REVEAL - yo, fc=C_CONT, z=2, hatch="xx")                                   # corner post (assumed)
    wall = fold_line(DOOR_POST_X_MAX - 8, tx1 + 40)
    axs.plot(*zip(*wall), color="#7A5A10", lw=3.0, solid_joinstyle="miter", zorder=4)
    axs.add_patch(Polygon([(f0, 0), (f1, 0), (f1, -side_wall_fold(f1)), (f0, -side_wall_fold(f0))], closed=True, fc=C_GASKT, ec=C_OUT, lw=0.7, zorder=5))   # fold strip
    sbox(x0, Y0, FD, FW, fc=C_STEEL, z=4, lw=1.3, hatch="///"); sbox(x0 + t_wall, Y0 + t_wall, FD - 2 * t_wall, FW - 2 * t_wall, z=4.5, lw=0.5)
    sbox(x0, DOOR_REVEAL, FD, DOOR_FRAME_FIT, fc="#8A8A8A", z=3.5, lw=0.5)                                             # sealant in the fit gap
    sbox(-HP_EPDM_GAP, Y0, HP_EPDM_GAP, HP_EPDM_W, fc=C_GASKT, z=4)                                                    # perimeter EPDM on the stile face
    y1b = HP_FIXED_BOX_YD1                                                                                            # fixed left box: closed tube
    sbox(0, 0, bw, y1b, fc=C_STEEL, z=5, hatch="\\\\\\"); sbox(DOOR_TAB_X0 - bw, 0, bw, y1b, fc=C_STEEL, z=5, hatch="\\\\\\")
    for yw in (0, y1b - bw):
        sbox(bw, yw, DOOR_TAB_X0 - 2 * bw, bw, fc=C_STEEL, z=5, hatch="///")
    sbox(DOOR_TAB_X0, DOOR_TAB_PLY_NOTCH[0], HP_FIXED_PLY_T, y1b - DOOR_TAB_PLY_NOTCH[0], fc="#E8DCC0", z=4, lw=0.8)
    sbox(DOOR_TAB_X0, 0, DOOR_TAB_L, DOOR_TAB_T, fc=C_CL, z=6, lw=1.2, alpha=0.75)                                     # the tab
    axs.add_patch(Polygon([(DOOR_TAB_X0, DOOR_TAB_T), (DOOR_TAB_X0 + DOOR_TAB_WELD, DOOR_TAB_T), (DOOR_TAB_X0, DOOR_TAB_T + DOOR_TAB_WELD)], closed=True, fc=C_OUT, ec="none", zorder=8))
    sbox(bx - WALL_SLEEVE_OD / 2, yo + CONTAINER_WALL_SHEET_T, WALL_SLEEVE_OD, WALL_SLEEVE_L, fc="#D0D0D8", z=5, lw=0.7)
    sbox(bx - DOOR_TAB_BACK_W / 2, yo - DOOR_TAB_BACK_T, DOOR_TAB_BACK_W, DOOR_TAB_BACK_T, fc=C_STEEL, z=6, lw=1.1, hatch="///")
    csk = FASTENERS["91263A945"]
    yh = yo - DOOR_TAB_BACK_T                                                                                         # head flush in the outside plate: the cargo door folds back over it
    sbox(bx - M12_D / 2, yh, M12_D, csk["L"], fc="#8A8F98", z=7, lw=0.7)
    axs.add_patch(Polygon([(bx - csk["head_d"] / 2, yh), (bx + csk["head_d"] / 2, yh), (bx + M12_D / 2, yh + csk["head_h"]), (bx - M12_D / 2, yh + csk["head_h"])], closed=True, fc="#3A3A42", ec=C_OUT, lw=0.6, zorder=8))
    sbox(bx - M12_WASHER_OD / 2, DOOR_TAB_T, M12_WASHER_OD, M12_WASHER_T + M12_SPLIT_T, fc=C_STEEL, z=7, lw=0.6)
    sbox(bx - M12_HEAD_AF / 2, DOOR_TAB_T + M12_WASHER_T + M12_SPLIT_T, M12_HEAD_AF, M12_NUT_H, fc="#6A6A72", z=8)
    axs.plot([bx, bx], [yh - bw, FW], color=C_CL, lw=0.6, ls=(0, (6, 2, 2, 2)), zorder=9)
    y_rng = 44                                                       # dim rows over the tab
    draw_dim_h(axs, DOOR_TAB_X0, tx1, y_rng + 16, f"{fmt_mm(DOOR_TAB_L)} TAB", fs=5.8, font=FONT)
    draw_dim_h(axs, *DOOR_TAB_BOLT_X_RANGE, y_rng, f"BOLT LINE X{DOOR_TAB_BOLT_X_RANGE[0]}–{DOOR_TAB_BOLT_X_RANGE[1]}: on a wall flat", fs=5.6, font=FONT, lbl_bg=True)
    draw_dim_v(axs, -72, 0, y1b, f"{fmt_mm(y1b)} BOX", fs=5.8, font=FONT, right=False)
    lx = 96
    axs.annotate("", xy=(DOOR_TAB_X0 + 26, HP_LATCH_YD), xytext=(DOOR_TAB_X0 - 8, HP_LATCH_YD), arrowprops=dict(arrowstyle="-|>", color="#C02020", lw=1.6), zorder=9)
    axs.text(DOOR_TAB_X0 + 30, HP_LATCH_YD, f"cam-latch pull,\n{LATCH_PULL_N / 1000:g} kN (assumed)", ha="left", va="center", fontsize=6, color="#C02020", **FONT)
    _leader(axs, DOOR_TAB_X0 + 5, 100, lx, 112, f"FIXED LEFT BOX + its {fmt_mm(HP_FIXED_PLY_T)} ply, notched\n{DOOR_TAB_PLY_NOTCH[0]} × {fmt_mm(DOOR_TAB_PLY_NOTCH[1])} over the tab", color=C_OUT, fs=6, ha="left")
    _leader(axs, tx1 - 12, DOOR_TAB_T, lx + 6, 82, f"WALL TAB {fmt_in(DOOR_TAB_T)[:-2]} × {fmt_in(DOOR_TAB_H)} A36, {fmt_mm(DOOR_TAB_WELD)} fillet\non the room side, ends returned", color=C_OUT, fs=6, ha="left")
    _leader(axs, bx + M12_WASHER_OD / 2, yo - DOOR_TAB_BACK_T - 4, 134, -66, f"2× M12×{csk['L']} countersunk per tab (91263A945),\n{2 * DOOR_TAB_BOLT_DZ}mm apart (Z), heads flush outside, in\nsealant; plate {DOOR_TAB_BACK_W} × {DOOR_TAB_BACK_W} × {fmt_mm(DOOR_TAB_BACK_T)}", color=C_OUT, fs=6, ha="left")
    _leader(axs, bx + WALL_SLEEVE_OD / 2, yo / 2, 150, -34, "CRUSH SLEEVE, cut to\nthe corrugation hollow", color=C_OUT, fs=6, ha="left")
    _leader(axs, DOOR_POST_X_MAX - 34, yo + 8, -66, -60, f"container CORNER POST (assumed): no fixings,\nbut it must stop by X{DOOR_POST_X_MAX}", color="#C02020", fs=6, ha="left")
    _leader(axs, x0 + 3, DOOR_REVEAL + DOOR_FRAME_FIT / 2, -60, 122, f"near STILE,\n{fmt_mm(DOOR_FRAME_FIT)} gap to the\npost: sealant", color=C_OUT, fs=6, ha="left")
    axs.text(-66, 212, "PLAN SECTION AT A WALL TAB (near side, at a cam latch)", ha="left", va="top", fontsize=8, fontweight="bold", color=C_OUT, **FONT)

    # ── notes ──
    axn = fig.add_axes(up([0.63, 0.075, 0.36, 0.42])); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "FIXED DOOR FRAME — CUT LIST + DRILLING:",
        f"1. {fmt_tube(FW, FD, t_wall)} steel RHS (the same tube as the leaf top rail): threshold 1× {round(DOOR_FRAME_W)}mm, stiles 2× {round(DOOR_FRAME_STILE_L)}mm "
        f"standing on it. Header plate: {fmt_in(HEADER_PLATE_T)[:-2]} × {fmt_in(HEADER_PLATE_H)} A36 flat bar 1× {round(DOOR_FRAME_W)}mm, and from the same bar 2 wall tabs {fmt_mm(DOOR_TAB_L)} long. Square cuts ±0.5mm.",
        f"2. One weldment, {fmt_mm(HP_FRAME_WELD)} fillets all round. The plate stands on the stile tops with its room face flush with theirs (the seal plane). Cap the rest of "
        "each open stile end with box-plate offcut; every weld CONTINUOUS (light-tight). Diagonals equal within 2mm. Matte black finish.",
        f"3. Plate: {HEADER_PLATE_BOLT_N}× {fmt_dia(LT_FRAME_ANCHOR_D + 1)} at Z{zb}, M10×{LT_FRAME_ANCHOR_L} (91280A642) + washer, heads in the room, into M10 rivet nuts in the header's "
        f"inside face. The header must stop at least {math.ceil(-DOOR_HEADER_X_MAX)}mm outboard of the panel plane (X0). Bed the plate and its ends in Sikaflex-1a (black polyurethane; paints over). Notch both top corners {HEADER_PLATE_NOTCH}mm long from Z{fmt_num(HP_CORNER_Z_TOP)} up.",
        f"4. Threshold: {len(DOOR_SILL_SCREW_YDS)}× Ø7 through both walls on the 1in side's centerline, #14 × 3½in self-drilling screws (90822A536) down into the door sill. They hold the foot of both stiles.",
        f"5. Box bolts, both stiles: {len(HP_BOX_BOLT_ZS)}× {fmt_dia(HP_BOX_BOLT_D + 1)} through both walls on the face centerline at Z{', '.join(str(z) for z in HP_BOX_BOLT_ZS)}: "
        f"M{HP_BOX_BOLT_D}×{HP_BOX_BOLT_L} (91280A550) + zinc washer (91166A270), {fmt_stock(HP_BOX_SLEEVE_OD)} OD × {fmt_mm(HP_BOX_SLEEVE_L)} DOM sleeve (cut from 7767T236), weld nut (93975A740) in the box.",
        f"6. Wall tabs, welded to the box before it goes in: 2 × Ø13.5 match-drilled at install on a corrugation flat, inner or outer, X{DOOR_TAB_BOLT_X_RANGE[0]}–{DOOR_TAB_BOLT_X_RANGE[1]}. M12 as every near-wall joint: 90 N·m, a crush sleeve per bolt, outside plate and heads bedded in sealant, heads flush so the cargo door folds back over them. "
        f"Tie bolt: M10×{LT_FRAME_ANCHOR_L} through the header plate into a rivet nut in the box; it stops the latch pull twisting the box. At {LATCH_PULL_N / 1000:g} kN per latch the box moves about {math.ceil(fc['move'] + fc['twist_mm'])}mm.",
        f"7. MEASURE BEFORE CUTTING: doorway width and height, header depth, sill thickness, that the corner posts stop by the panel plane (X{DOOR_POST_X_MAX}), and where the corner castings and the wall folds fall. The cargo doors' inner face is not flat "
        "(lock rods, cam keepers, hinges, seals): keep the seal face flat and plumb, 10mm clear of the closed leaves.",
        "8. Hole positions ±0.5mm · holes +0.2/0 · deburr.",
    ], 1, 99, spacing=2.7, fs=6, font=FONT, width=97, wrap=100)

    ax_tb = fig.add_axes([0.02, 0.005 * H0 / (H0 + BAND), 0.96, 0.05 * H0 / (H0 + BAND)])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 19 OF {HP_SHEETS}",
                drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="FIXED DOOR FRAME — CUT LIST + DRILLING",
                scale_note="ELEVATION ≈1:25 · SECTION ≈1:1 · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.7)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet19.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet19.png saved")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 20 — Corner-zone skins: 1/8in HDPE both faces, edges floating in a bonded Al U-channel, one vertical Al angle rib
# per skin on the corner CL, riveted through short vertical slots (HP_SKIN_*). Near corner above the Fan-B ply band.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet20():
    from tbs_constants import (HP_SKIN_CTE, HP_SKIN_DT, HP_SKIN_RIVET_P, HP_SKIN_SLOT_L, PANEL_FAN_BAND_Z,
                               PANEL_FLOOR_GAP_SIDE, PIVOT_YD, HP_JAMB_YD_L, HP_JAMB_YD_R, PANEL_CUT_YD,
                               HP_UCH_W, HP_UCH_H, HP_UCH_T, HP_UCH_SLOT, HP_UCH_LEG, HP_SKIN_STANDOFF, HP_CORNER_BAYS,
                               hp_skin_gap, HP_RIB_W, HP_RIB_T, HP_RIB_TOP_GAP, HP_FELT_T, HP_FELT_W, HP_NOTCH_CLR, HP_SKIN_NOTCHES, FAN_B_BAND_YC,
                               FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT)
    R = BRACE_RHS
    _zr = lambda bay: ", Z".join(f"{fmt_num(a - HP_NOTCH_CLR_Z[bay])}–{fmt_num(b + HP_NOTCH_CLR_Z[bay])}" for a, b in HP_SKIN_NOTCHES[bay])
    corners = (("NEAR", PANEL_CUT_YD, HP_JAMB_YD_L + R, PANEL_FAN_BAND_Z),
               ("FAR", HP_JAMB_YD_R, PIVOT_YD, PANEL_FLOOR_GAP_SIDE))
    z_top = PANEL_Z_TOP
    fig = plt.figure(figsize=(15, 10.5))
    fig.patch.set_facecolor(BG)
    sched = []
    for k_, ((nm, y0, y1, zb), (_, by0, by1, rib_bot, rib_top)) in enumerate(zip(corners, HP_CORNER_BAYS)):
        w, h = y1 - y0, z_top - zb
        gy, gz = hp_skin_gap(by1 - by0 + 2 * HP_UCH_LEG), hp_skin_gap(rib_top - rib_bot + 2 * HP_UCH_LEG)   # edge → channel web
        sy0, sy1 = by0 - (HP_UCH_LEG - gy), by1 + (HP_UCH_LEG - gy)    # skin = bay + its slot overlap each edge
        sz0, sz1 = rib_bot - (HP_UCH_LEG - gz), rib_top + (HP_UCH_LEG - gz)
        rib_l = rib_top - rib_bot
        n_rv = int(rib_l // HP_SKIN_RIVET_P) + 1
        sched.append((nm, sy1 - sy0, sz1 - sz0, by1 - by0, rib_l, gy, gz, n_rv))
        ax = fig.add_axes([0.03 + 0.25 * k_, 0.20, 0.23, 0.74])
        ax.set_facecolor(BG); ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(y0 - 260, y1 + 230); ax.set_ylim(min(zb, PANEL_FLOOR_GAP_SIDE) - 120, z_top + 200)
        if nm == "NEAR":
            ax.add_patch(Rectangle((FAN_B_BAND_YC - FAN_B_BAND_W_CUT / 2, zb - FAN_B_BAND_H_CUT), FAN_B_BAND_W_CUT,
                                   FAN_B_BAND_H_CUT, fc=C_WOOD, ec=C_OUT, lw=0.8, zorder=2))
            ax.text(FAN_B_BAND_YC, zb - FAN_B_BAND_H_CUT / 2, "18mm PLY\nFAN-B BAND\n(Sheet 11)", ha="center",
                    va="center", fontsize=6, color=C_OUT, **FONT)
        ax.add_patch(Rectangle((y0, zb), w, h, fc=C_PLASTIC, ec=C_OUT, lw=1.3, alpha=0.8, zorder=3))
        ax.add_patch(Rectangle((sy0, sz0), sy1 - sy0, sz1 - sz0, fill=False, ec="#2E86C1", lw=1.2, ls=(0, (5, 2)), zorder=4))
        yc = (y0 + y1) / 2
        ax.add_patch(Rectangle((yc - HP_RIB_W / 2, rib_bot), HP_RIB_W, rib_l - HP_RIB_TOP_GAP, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=5))
        zr = [rib_bot + (rib_l - (n_rv - 1) * HP_SKIN_RIVET_P) / 2 + i * HP_SKIN_RIVET_P for i in range(n_rv)]
        zmid = zr[len(zr) // 2]
        for zz in zr:
            if zz == zmid:
                ax.add_patch(Circle((yc, zz), 9, fc="white", ec=C_OUT, lw=0.8, zorder=6))
            else:
                ax.add_patch(Rectangle((yc - 5, zz - 14), 10, 28, fc="white", ec=C_OUT, lw=0.8, zorder=6))
        draw_dim_h(ax, y0, y1, z_top + 70, f"{fmt_mm(w)} (frame)", fs=6.2, font=FONT)
        draw_dim_v(ax, y1 + 80, zb, z_top, f"{fmt_mm(h)} (frame)", fs=6.2, font=FONT, right=True)
        draw_dim_v(ax, y0 - 70, rib_bot, rib_top - HP_RIB_TOP_GAP, f"{round(rib_l - HP_RIB_TOP_GAP)}mm RIB", fs=6.2, font=FONT)
        ax.plot([y0 - 75, yc - HP_RIB_W / 2], [rib_top, rib_top], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
        ax.plot([y0 - 75, yc - HP_RIB_W / 2], [rib_bot, rib_bot], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=2)
        draw_dim_h(ax, y0, yc, zb - 60, f"{fmt_mm(yc - y0)} to rib CL", fs=6, font=FONT, above=False, lbl_bg=True)
        ax.text(y0 + w / 2, z_top + 170, f"{nm} CORNER (Yd{fmt_num(y0)}–{fmt_num(y1)}) — EXTERIOR FACE", ha="center",
                va="bottom", fontsize=7.6, fontweight="bold", color=C_OUT, **FONT)
    # section (plan) through the corner at a rib — the 9001K936 channel's inner leg is bonded on each frame face, its
    # open end flush with the frame's bay edge; felt on the outer leg holds the skin HP_SKIN_STANDOFF off the face
    axs = fig.add_axes([0.53, 0.58, 0.45, 0.36]); axs.set_facecolor(BG); axs.set_aspect("equal"); axs.axis("off")
    axs.set_xlim(-30, 200); axs.set_ylim(-40, 90)
    axs.add_patch(Rectangle((0, 0), R, R, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=4))
    gy_max = max(r[5] for r in sched)
    x_web, x_skin = R - HP_UCH_H, R - HP_UCH_LEG + gy_max
    so, st, cw, ct = HP_SKIN_STANDOFF, PANEL_SKIN_T, HP_UCH_W, HP_UCH_T
    for face, sg in ((R, 1), (0, -1)):
        u = [(x_web, face), (R, face), (R, face + sg * ct), (x_web + ct, face + sg * ct),
             (x_web + ct, face + sg * (cw - ct)), (R, face + sg * (cw - ct)), (R, face + sg * cw), (x_web, face + sg * cw)]
        axs.add_patch(Polygon(u, closed=True, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=6))
        axs.plot([x_web, R], [face, face], color="#D4A017", lw=1.6, zorder=7, solid_capstyle="butt")
        z_skin = face + so if sg > 0 else face - so - st
        axs.add_patch(Rectangle((x_skin, z_skin), R + 160 - x_skin, st, fc=C_PLASTIC, ec=C_OUT, lw=0.8, zorder=5))
        axs.add_patch(Rectangle((R - HP_FELT_W, face + cw - ct - HP_FELT_T if sg > 0 else face - cw + ct), HP_FELT_W, HP_FELT_T, fc=C_OUT, ec="none", zorder=6))
        z_rib = face + sg * so
        axs.add_patch(Rectangle((150, z_rib if sg < 0 else z_rib - HP_RIB_T), HP_RIB_W, HP_RIB_T, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=6))
        axs.add_patch(Rectangle((150, z_rib if sg < 0 else z_rib - HP_RIB_W), HP_RIB_T, HP_RIB_W, fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=6))
    draw_dim_h(axs, x_web + ct, x_skin, R + cw + 4, f"{gy_max}mm", fs=5.6, font=FONT)
    draw_dim_v(axs, R + 30, R, R + so, fmt_mm(round(so, 1)), fs=5.6, font=FONT, right=True, perpendicular=True)
    _leader(axs, R / 2, R / 2, 20, 78, "2×2×0.120in RHS frame\n(stile / jamb / rail)", color=C_OUT, fs=6.2)
    _leader(axs, R - HP_UCH_H / 2, -cw + 1, 64, -30,
            f"9001K936 Al U-channel {fmt_in(HP_UCH_H)} × {fmt_in(HP_UCH_W)}, {fmt_in(HP_UCH_SLOT)} slot —\n"
            "inner leg BONDED to the frame face (DP8010)", color=C_OUT, fs=6.2)
    _leader(axs, 110, R + so + st / 2, 120, 72, "1/8in HDPE skin (both faces) —\nFLOATS in the slot, felt on the outer leg", color=C_OUT, fs=6.2)
    _leader(axs, 163, 14, 186, -12, "1×1×1/8in Al angle rib —\none per skin, on the corner CL", color=C_OUT, fs=6.2, ha="right")
    axs.text(-28, 88, "SECTION AT A RIB (plan, ≈1:2)", ha="left", va="top", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    # notes
    rows = [f"{nm}: skin {fmt_mm(sw)} × {fmt_mm(sh)} (the {fmt_mm(bw)} × {fmt_mm(bh)} bay, edges {gy}mm off the channel web "
            f"each side and {gz}mm each end); 2 ribs × {round(bh - HP_RIB_TOP_GAP)}mm; {2 * n_rv} rib rivets" for nm, sw, sh, bw, bh, gy, gz, n_rv in sched]
    axn = fig.add_axes([0.53, 0.09, 0.45, 0.46]); axn.set_xlim(0, 100); axn.set_ylim(0, 100); axn.axis("off")
    draw_notes(axn, [
        "CORNER-ZONE SKINS — FABRICATION:",
        f"1. Skins: 1/8in black HDPE (panel-pp-skins), both faces of each corner — 4 pieces. {rows[0]}. {rows[1]}.",
        f"2. Edges: an Al U-channel (McMaster 9001K936, panel-u-channel; {fmt_in(HP_UCH_SLOT)} slot) runs round every skin "
        "edge, its inner leg BONDED flat on the frame face with DP8010 along its full length, open end flush with the "
        "frame's bay edge — no rivets (a rivet head would sit in the slot the skin slides in). Bond to clean, primed "
        f"steel. Black felt tape ({fmt_mm(round(HP_FELT_W, 1))} × {fmt_mm(HP_FELT_T)}, panel-skin-felt) on the outer leg takes up the play: the skin lies {fmt_mm(round(HP_SKIN_STANDOFF, 1))} off the frame face, cut short "
        f"(note 1) so it floats — it moves ~10× steel ({HP_SKIN_CTE * 1e6:.0f}e-6/K over a {HP_SKIN_DT}K swing).",
        f"3. Ribs: one 1×1×1/8in Al angle per skin on the corner CL, standing on the bottom beam or band, " + f"{fmt_mm(HP_RIB_TOP_GAP)} short of the beam above (no end fixing). Rivet the skin "
        f"to it at {HP_SKIN_RIVET_P}mm: ROUND Ø3.3 hole at the middle rivet (the datum), Ø3.3 × {HP_SKIN_SLOT_L}mm VERTICAL "
        "slots at the rest, so the skin grows both ways from mid-height.",
        "4. No horizontal ribs: the bays are more than 3:1 tall, so a horizontal rib would cut the mid-bay deflection by "
        "under 15%.",
        "5. Rivets (skin → rib only): 1/8in 18-8 SS blind, grip 0.188–0.250in (97525A425, panel-surround-rivets), "
        "drill #30 (Ø3.3); interior faces matte black.",
        f"6. Interior skins only: the stile-side channel stops short of each fitting welded to the stile, {HP_NOTCH_CLR_Z['NEAR']}mm at the latch bar and {HP_NOTCH_CLR_Z['FAR']}mm at the hinge brackets (clear of their 6mm welds), "
        f"and the skin edge is notched round it to {HP_NOTCH_CLR}mm inside the bay edge — NEAR: the cam-latch stand-off bar "
        f"(Z{_zr('NEAR')}); FAR: the 3 hub hinge brackets (Z{_zr('FAR')}). "
        "The exterior skin is unbroken.",
        "7. NEAR bottom edge (Z" + fmt_num(PANEL_FAN_BAND_Z) + ", the Fan-B band top): no steel behind it — the exterior channel "
        "bonds to the ply face and the interior one to the band's top cleat, both with G/flex 650 epoxy (panel-gflex), "
        "not DP8010 (Sheet 13 Detail C).",
        "8. Order of fitting, on the bench before the drum bay's skins go on: stick the felt to all four channels; glue three (top, bottom and, INTERIOR skin, the stile side; EXTERIOR skin, the drum side); "
        "stand the rib in the bay; slide the skin in sideways from the open side; glue the last channel over its edge; then rivet it to the rib, the round hole first.",
    ], 1, 99, spacing=3, fs=6.2, font=FONT, width=75, wrap=92)
    ax_tb = fig.add_axes([0.03, 0.005, 0.94, 0.05])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 20 OF {HP_SHEETS}", drawing_title="HINGED LIGHT-TRAP PANEL",
                subtitle="CORNER-ZONE SKINS — HDPE BOTH FACES · FLOATING EDGES IN BONDED U-CHANNEL · VERTICAL Al RIB",
                scale_note="ELEVATIONS ≈1:20 · SECTION ≈1:2 · ALL DIMS IN mm",
                doc_id="TBS-001 · Hinged Light-Trap Panel", height=0.7)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "hingepanel-sheet20.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  docs/assets/hingepanel-sheet20.png saved")


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating hinged light-trap panel drawings...")
    sheet1()
    sheet2()
    sheet3()
    sheet4()
    sheet5()
    sheet6()
    sheet7()
    sheet8()
    sheet9()
    sheet10()
    sheet11()
    sheet12()
    sheet13()
    sheet14()
    sheet15()
    sheet16()
    sheet17()
    sheet18()
    sheet19()
    sheet20()
    print("Done.")
