#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_film_plane_mechanism.py
Moveable film plane mechanism — engineering drawings (8 sheets)
OPTION A — RIGID PLANE: a fixed-size rigid rectangle whose ANGLE changes. The 4 corners ride
SLIDE-AND-CLAMP corners (acetal skates on 6061 Al U-channel + UHMW-pad cross-slides) moved by hand in COORDINATED PAIRS —
single-axis tilt (top vs bottom) or swing (left vs right); limited combined; NO compound twist
(a rigid plane cannot warp). A pinhole has infinite depth of field, so this is scene control,
not focus: push each corner into position, then lock it (rail brakes + slide levers). Each corner connects through
a super-swivel rod end (McMaster 6960T25: bolt = tilt, ball = swing) — no leadscrews, no handwheels.

Sheet E1 — Plan view (top-down): 4-corner rail layout, example configs
Sheet E3 — Elevations: side elevation (tilt) + plan cross-section (swing)
Sheet E5 — Corner carriage detail: acetal skate on U-channel + capture sections + cross-slide + rod end
Sheet E7 — Rail mounting & transport drop-in: left split (stub + removable + bridge) · right flanged · stub clamp
Sheet E4 — Movement specification table & BOM
Sheet E9 — Muslin magnetic mount: receptive strip + threaded encased ceramic magnets
Sheet E2 — System schematic: four-corner frame front elevation
"""

import itertools
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc, Ellipse, Polygon

from tbs_constants import FP_FAR_BOLT_TORQUE, FP_FAR_EXT_T, FP_FAR_THREAD_ENG, FP_ZBAR_TAP, FP_ZBAR_DRILL
from tbs_constants import CONTAINER_FLAT_X, CONTAINER_CORR_PITCH
from tbs_constants import FP_BR_RAIL_SEAT_T, FP_BR_BEAM_SEAT_T, FP_X_L, FP_X_R, FP_Y, FP_Y_MIN, FP_W, FP_H, PH_X as PH_X_C, MAX_TILT_DEG, MAX_SWING_DEG, DIAGRAMS_DIR, FP_ANGLE_LEG, FP_ANGLE_T, MAG_SPACING, MAG_N_TOTAL, MAG_D, MUSLIN_CUT_W, MUSLIN_CUT_H, BRACE_Z_BOT, BRACE_Z_TOP, C_WID, C_LEN, C_HGT, WALL_T, FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T, FP_CORNER_SEAT_GUSSET_H, DRUM_CY, DRUM_R, DRUM_CX, DRUM_D
from tbs_constants import XSLIDE_BAR_W, XSLIDE_BAR_T, XSLIDE_Z_BAR_LEN, XSLIDE_X_BAR_LEN, XSLIDE_UHMW_T, XSLIDE_GIB_W, CORNER_PLATE_LEG, CORNER_PLATE_CUT, CORNER_PLATE_T, CORNER_PLATE_HOLE_EDGE, CORNER_PLATE_HOLE_SP, CORNER_PLATE_HOLE_P0, SKATE_ROLLER_OD, SKATE_KEEPER_OD, SKATE_AXLE_OD, SKATE_ROLLER_SP, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, CARRIAGE_PLATE_T, CARRIAGE_AXLE_ROW_SP, CARRIAGE_PLATE_KEEPER_EDGE, SKATE_LOAD_Z, SKATE_KEEPER_Z, SKATE_KEEPER_CLR, CARRIAGE_PLATE_TOP_Z, FP_RAIL_BRAKE_LEDGE_H
from tbs_constants import PH_D, FP_BRAKE_SEAT_SCREW_HOLE_D, FP_BRAKE_SEAT_SCREW_CSK_D, FP_STOP_EDGE, FP_STOP_PROUD, FP_TR_BRAKE_PAD_H, FP_TR_BRAKE_SPRING_H, FP_TR_BRAKE_STUD, FP_TR_BRAKE_LEDGE_T, FP_TR_BRAKE_KNOB_H, FP_TR_BRAKE_KNOB_D, FP_TR_BRAKE_STACK_H, FP_TR_BRAKE_FORCE, FP_TR_BRAKE_SPRING_OD, FP_TR_BRAKE_SPRING_ID, FP_TR_BRAKE_SPRING_T, FP_TR_BRAKE_SPRING_H0, FP_TR_BRAKE_SPRING_N, FP_TR_BRAKE_SPRING_S, FP_TR_BRAKE_SPRING_E, FP_TR_BRAKE_DISC_T, FP_TR_BRAKE_CUP_OD, FP_TR_BRAKE_CUP_BORE, FP_TR_BRAKE_CUP_GAP, FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_SEAT_W, FP_TR_BRAKE_LEDGE_OVER, FP_TR_BRAKE_STUD_X, FP_RAIL_BRAKE_SPINDLE_DY, FP_BRAKE_SEAT_DROP, FP_BRAKE_SEAT_T, FP_BRAKE_SEAT_LEG, FP_BRAKE_SEAT_TAP_EDGE, FP_BRAKE_SEAT_SCREW_UP, FP_BRAKE_SEAT_SCREW_END, FP_BRAKE_SEAT_SCREW_L, FP_RACK_STOP_SCREW_L, FP_RACK_STOP_L, FP_RACK_STOP_H, FP_RACK_STOP_T, FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_SCREW_DEPTH, FP_RACK_STOP_YD, disc_spring_force, FP_ZKEEP_LIP_T, FP_ZKEEP_LIP_W, FP_ZKEEP_CLR, FP_J1_SCREW_Z, FP_J1_SPACER_TRIM, FP_CLEVIS_LEN, FP_ROD_END_BOOT_W, FP_ROD_END_SWIVEL, FP_ROD_END_EYE_OD, FP_ROD_END_HOUSING_T, FP_ROD_END_BALL_W, FP_ROD_END_RACE_OD, FP_ROD_END_THREAD, FP_ROD_END_THREAD_START, FP_ROD_END_CTR_LEN, FP_ROD_END_BOOT_D, FP_ROD_END_BOLT_D, FP_CLEVIS_W, FP_CLEVIS_T, FP_CLEVIS_SCREW_X, FP_CLEVIS_LEG_H, FP_CLEVIS_END_R, clevis_leg_profile, FP_ZBAR_SCREW_Z, RWK_AH, FP_BRIDGE_SCREW_YD_BOT, FP_BR_SEAT_SCREW_YD, SKATE_KEEPER_W, SKATE_KEEPER_AXLE_LEN, SKATE_AXLE_END, SKATE_AXLE_TAP_DEPTH, SKATE_AXLE_SCREW_L, SKATE_AXLE_SCREW_ENGAGE, FP_J1_SCREW_L, FP_J1_TAP_DEPTH, FP_J1_SCREW_ENGAGE, SKATE_WEB_CLR
from tbs_constants import FP_GUIDE_SCREW_CSK, FP_SADDLE_W, FP_SADDLE_LEDGE, FP_RACK_STOP_SCREW_CLR_D, FP_RACK_STOP_SCREW_TAP_D, FP_SIDE_WELD_GAP, FP_RACK_PACKER_T  # noqa: E402
from tbs_constants import FP_GUIDE_SCREW_D, FP_GUIDE_SCREW_CLR_D, FP_GUIDE_SCREW_TAP_D  # noqa: E402
from tbs_constants import FP_J5_TIP, FP_J5_SUNK, FP_J5_SCREW_L, FP_J5_RELIEF_D, FP_J5_RELIEF_DEPTH, FP_ACM_SCREW_L, FP_ACM_SCREW_TAIL, FP_ACM_SCREW_N, FP_BRIDGE_SCREW_L, FP_BRIDGE_SCREW_TAIL, FP_CLAMP_HOLE_DX, FP_CLAMP_BASE_W, FP_CLAMP_BASE_L, FP_CLAMP_SCREW_L, FP_GIB_SCREW_N, FP_GIB_SCREW_X, FP_GIB_SCREW_L  # noqa: E402
from tbs_constants import FP_BR_SEAT_FILLET, FP_BR_SEAT_WELD_GAP, XSLIDE_X_CARR_FILM, FP_LOCK_STUD_L, FP_LOCK_PAD_HOLE_D, FP_XLOCK_REACH, FP_ZLOCK_REACH, FP_RAIL_LINE_X_R, FP_BR_SEAT_DX, FP_BR_SEAT_W
from tbs_constants import RWK_UPSTAND_T, RWK_LOCK_SIDE_L, RWK_LOCK_CLR_D, RWK_LOCK_YD_PLATE, RWK_LOCK_SPOT_D, RWK_LOCK_SPOT_DEPTH  # noqa: E402
from tbs_constants import CONTAINER_CORRUGATION_DEPTH, FASTENERS, FP_LIFT_THUMB_ROOM
from tbs_constants import M12_WASHER_T, M12_SPLIT_T, M12_HEAD_H, M12_HEAD_AF
from tbs_constants import FP_CARRIAGE_INSET, FP_GUIDE_OD, FP_GUIDE_ID, FP_GUIDE_W, FP_GUIDE_X, FP_GUIDE_Z_BOT, FP_GUIDE_Z_TOP, FP_GUIDE_ARM, FP_GUIDE_BOT_GAP, FP_GUIDE_TOP_GAP, FP_GUIDE_SHIM_T, FP_GUIDE_ARM_T, FP_GUIDE_ARM_W, FP_GUIDE_SPINE_T, FP_GUIDE_PIN_L, FP_GUIDE_SCREW_L, FP_GUIDE_SCREW_TAP, FP_GUIDE_SCREW_Z, FP_GUIDE_PLAY_SET, FP_GUIDE_PLAY_NOM, FP_RACK_STOP_ZC
from tbs_constants import FP_LIP_BAR, FP_LIP_X_IN, SKATE_LIP_CLR, FP_LIP_SCREW_L, FP_LIP_SCREW_PITCH, FP_LIP_SCREW_END, FP_LIP_JOINT_GAP, lip_pieces, lip_screw_yds
from tbs_constants import XSLIDE_CARR_LEN, MUSLIN_FRAME_INSET, FP_FRAME_SIDE_CLR, FP_XBAR_GAP, FP_HANGER_W, FP_HANGER_T, FP_FRAME_BOT_RAISE, FP_UJ_INSET, FP_FRAME_W, FP_FRAME_H, FP_FRAME_X_L, FP_FRAME_X_R, FP_FRAME_Z0, FP_FRAME_Z1, J2_FILLET
from tbs_constants import (RAIL_X_L, PIVOT_X, PIVOT_YD, PIVOT_POST_OD, PIVOT_PLATE_D, PIVOT_PLATE_T, FLOOR_PLATE_T, FLOOR_SUBPLATE_WALL_GAP, FP_RAIL_WEB,
                          FP_RAIL_ZC_BOT, FP_RAIL_ZC_TOP, FP_CORNER_SEAT_PLATE_T, C_HGT)
from tbs_constants import SKATE_ROLLER_BORE_D, SKATE_ROLLER_BORE_TOL, XSLIDE_X_SLOT_PLAY, FP_RAIL_FLANGE, FP_RAIL_WALL_T, FP_RAIL_WEB_T, FP_RAIL_STOCK_LEN, FP_CORNER_SEAT_BOLT_D, SKATE_ROLLER_W, SKATE_AXLE_LEN, FP_RAIL_END_FLANGE_T, WALKWAY_WIDE_BRACKET_T, XSLIDE_GIB_T, XSLIDE_CARR_WALL, DIBOND_T
from tbs_title_block import title_block
from tbs_drawing import (leader, draw_notes, draw_dim_h, draw_dim_v, dim_arrows,
                         draw_rect, draw_circle, hatch_rect, reset_label_registry,
                         draw_cl_h, fmt_num, fmt_mm, fmt_dia, fmt_in, fmt_stock, fmt_tube)
from tbs_constants import (XSLIDE_CARR_H, XSLIDE_X_NOTCH_D, XSLIDE_X_STOCK_IN, FP_HANGER_BOLT_X, FP_CLEVIS_BOLT_H,
                           FP_J1_COL_X, FP_LIFT_L_W, FP_LIFT_L_UP, LEFT_CUT_YD, FP_BR_CLEAT_UP_H, FP_BR_PLATE_W, FP_BR_PLATE_ARM_DROP, FP_BR_PLATE_BOLT_DROP, RWK_ARM_TOP, RWK_X_R,
                           FP_ZLOCK_OFFSET, FP_LOCK_LEVER_HUB_D, FP_ZLOCK_Y, FP_XLOCK_FROM_FILM, FP_J1_SPACER_W, FP_F_MAX)

# ── Palette (white engineering style) ────────────────────────────────────────
GRID    = "#FFFFFF"   # container interior (white)
STRUCT  = "#B0B0B8"   # steel section fill (walls)
STRUCT2 = "#C8D8E8"   # aluminum / secondary structure
DIM     = "#404040"   # dimension lines and text (dark grey)
ANNO    = "#1A1A1A"   # annotation text (near black)
WHITE   = "#1A1A1A"   # outlines / text (was white-on-dark; now dark-on-white)
C_FLAT  = "#2060A0"   # flat position line (blue)
C_T1    = "#1A7A1A"   # tilt config (dark green)
C_T2    = "#B07010"   # swing config (amber)
C_T3    = "#CC2020"   # combined tilt+swing config (red)
RAIL    = "#5A3E00"   # rail (dark brown-gold — dark enough for white text labels)
MECH    = "#2A6B2A"   # mechanism/carriage (dark green — dark enough for white text)
PINHOLE = "#CC6600"   # pinhole aperture (orange, visible on white)

# ── Corner-detail palette (ported from the retired generate_corner_detail.py) ──
# Sheets E5 (corner detail) & E6 (corner sections) use this richer, color-coded set.
OUT     = "#1A1A1A"   # outlines / bold text
C_PIN   = "#B07010"   # pins / set screws (bronze — distinct from the steel joint)
C_PANEL = "#1F3B66"   # film-plane panel ghost
C_CLAMP = "#3A3A40"   # rail-brake body
C_ACET  = "#ECE7DA"   # acetal roller (natural off-white)
C_ACM   = "#E4E0D6"   # ACM backing board (warm grey)
C_MUSLIN = "#D4B896"  # muslin fabric (warm tan)
LBL_BG  = dict(fc="white", ec="none", alpha=0.85, pad=1)

# ── Container dimensions (mm) ─────────────────────────────────────────────────
L = C_LEN   # interior length (film plane spans this direction)
W = C_WID   # interior width = optical axis = focal length
H = C_HGT   # interior height
from tbs_constants import WALL_T
from tbs_constants import (FP_LIFT_PIN_D, FP_LIFT_PIN_DX, FP_LIFT_NEAR_PIN_YD, FP_LIFT_NEAR_THUMB_YD, FP_LIFT_L_T, FP_LIFT_L_YD, FP_LIFT_THUMB_YD, FP_LIFT_FAR_THUMB_X,
                           FP_LIFT_NEAR_PIN_L, FP_LIFT_NEAR_LEG_T, FP_LIFT_NEAR_LEG_L, FP_LIFT_THUMB_Z,
                           FP_LIFT_THUMB_HEAD_D, FP_LIFT_THUMB_HEAD_H, FP_LIFT_THUMB_L, FP_CORNER_SEAT_T)
from tbs_constants import (FP_JOINT_TOP_H, FP_RAIL_COPE_D, FP_RAIL_COPE_YD, FP_SADDLE_RAIL_END, FP_JOINT_BOLT_EDGE, FP_SADDLE_BOLT_DX, FP_SADDLE_BOLT_DZ,
                           FP_SADDLE_EXT_H, FP_FAR_FLANGE_X, FP_FAR_FLANGE_H, FP_FAR_BOLT_X, FP_FAR_BOLT_DZ, FP_STUB_SEAT_W, FP_STUB_SEAT_L, FP_STUB_GUSSET_H,
                           FP_JOINT_RAIL_CLR, FP_COPE_RAIL_CLR, FP_JOINT_RAIL_MIN, FP_TOP_RAIL_Z_MIN, TOP_RAIL_YD0, TOP_RAIL_Z0, CONTAINER_TOP_RAIL)
from tbs_constants import CONTAINER_WALL_SHEET_T, WALL_SLEEVE_OD, WALL_SLEEVE_ID, M12_D, M12_WASHER_OD, PIVOT_HUB_OD
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_STEEL
from tbs_constants import C_FP_CARRIAGE as C_CAR, C_FP_TILT as C_TILT, C_FP_SWING as C_SWING, C_FP_UJOINT as C_UJ, C_FP_FRAME as C_FRAME, C_FP_UHMW as C_POLY  # noqa: E402 — same colours as the 3D model
C_GUIDE = "#B05A00"   # skate guide rollers + their bracket (Sections A-A/B-B, View A, Detail G)

# Carriage travel limits
D_NEAR = FP_Y_MIN
D_FAR  = FP_Y
D_CTR  = (D_NEAR + D_FAR) / 2   # = 1181 — mid-rail; Option A rotates the plane about here

# ── Option A configs (angle-based) — the rigid plane rotates about its centre ──
# (name, tilt_deg, swing_deg, colour, linestyle). The corner depths/positions are
# DERIVED from the rigid rotation (see rigid_corners3d), foreshortening rather than
# stretching. Combined tilt+swing stays well inside the rails (no C7 twist).
CONFIGS = [
    ("Flat  0°",            0.0,  0.0,  C_FLAT, "-"),
    ("Tilt  20°",          20.0,  0.0,  C_T1,   "--"),
    ("Swing 14°",           0.0, 14.0,  C_T2,   "-."),
    ("Tilt+Swing\n(limited)", 14.0, 10.0, C_T3,   ":"),
]

# ── Geometry helpers ──────────────────────────────────────────────────────────
RAIL_X_L = FP_X_L       # left rail X position (mm) — tracks FP_X_L from constants
RAIL_X_R = FP_X_R       # right rail X position (mm) — tracks FP_X_R from constants
RAIL_W   = 60           # rail width in plan view

# ── LEFT-rail transport drop-in (Sheet E7). These MIRROR generate_film_plane_mechanism_model.py; promote
# both to tbs_constants at the FP_W/FP_H cascade so 2D + 3D single-source them (see TODO). ──
from tbs_constants import PIVOT_YD, PIVOT_POST_OD, WALKWAY_H

# ── Option A rigid-plane geometry ────────────────────────────────────────────
# The film plane is a FIXED-SIZE rigid rectangle that rotates about its CENTRE
# (axis tilt / axis swing). A corner-depth difference Δd maps to the angle by
# asin (not the old stretching-model atan), and the projected edge FORESHORTENS
# (the corners move in Z for tilt, in X for swing) — it never grows. The plane is
# illustrated about the rail-travel centre (mid-rail depth) so the symmetric
# rotation fits inside the container; the film back-focuses along the rail.
CX_PLANE = (RAIL_X_L + RAIL_X_R) / 2     # plane centre X (width)


def tilt_edge(tilt_deg, d_c):
    """Rigid axis-tilt about the plane centre. Returns ((d_top,z_top),(d_bot,z_bot))
    in the side elevation (X=depth, Y=height). Edge length stays FP_H (foreshortens
    in Z); the cross-slide takes up H/2·(1−cos t) at each corner."""
    t = np.radians(tilt_deg); hh = FP_H / 2; zc = FP_H / 2
    return ((d_c - hh * np.sin(t), zc + hh * np.cos(t)),
            (d_c + hh * np.sin(t), zc - hh * np.cos(t)))


def swing_edge(swing_deg, d_c):
    """Rigid axis-swing about the plane centre. Returns ((x_L,d_L),(x_R,d_R)) in
    plan (X=length, Y=depth). Edge length stays FP_W (foreshortens in X)."""
    s = np.radians(swing_deg); hw = FP_W / 2
    return ((CX_PLANE - hw * np.cos(s), d_c - hw * np.sin(s)),
            (CX_PLANE + hw * np.cos(s), d_c + hw * np.sin(s)))


def rigid_corners3d(tilt_deg, swing_deg, d_c=D_CTR):
    """The four rigid-plane corners {cid:(x, y, z)} for tilt (about the X/width axis)
    then swing (about the Z/height axis), centred at (CX_PLANE, d_c, FP_H/2).
    x=length, y=optical depth, z=height. Edge lengths are preserved (no stretch)."""
    t = np.radians(tilt_deg); s = np.radians(swing_deg); zc = FP_H / 2
    out = {}
    for cid, (sw, sh) in (("TL", (-1, 1)), ("TR", (1, 1)),
                          ("BL", (-1, -1)), ("BR", (1, -1))):
        w = sw * FP_W / 2; h = sh * FP_H / 2
        x1, y1, z1 = w, -h * np.sin(t), h * np.cos(t)      # tilt about X
        x2 = x1 * np.cos(s) - y1 * np.sin(s)               # swing about Z
        y2 = x1 * np.sin(s) + y1 * np.cos(s)
        out[cid] = (CX_PLANE + x2, d_c + y2, zc + z1)
    return out


# ── Rail-end-flange / wall-seat drawing helpers (each rail end is flanged + wall-plated) ──
# The RIGHT rails are flanged wall-to-wall; the LEFT rails are a transport drop-in (Sheet E7).
# Each seat = a back-plate on the wall + a seat projecting in that the rail end rests on.
def draw_brace_portal(ax, color, *, lw=1.4, alpha=0.9, z=6):
    """Front elevation (X-Z): a wall-seat saddle back-plate at each of the 4 rail-end
    corners (near + far walls project to the same X-Z here)."""
    pw = FP_CORNER_SEAT_PLATE_W
    for xv in (RAIL_X_L, RAIL_X_R):
        for zc in (BRACE_Z_BOT, BRACE_Z_TOP):
            ax.add_patch(Rectangle((xv - pw / 2, zc - pw / 2), pw, pw,
                                   fc=color, ec=WHITE, lw=lw, alpha=alpha, zorder=z))


def draw_brace_portal_yd_z(ax, color, *, lw=1.4, alpha=0.9, z=6):
    """Side elevation (Yd-Z): a wall-seat saddle at each wall (Yd 0 + Yd C_WID) at both
    rail heights — a back-plate on the wall + a seat projecting into the container the
    rail end rests on. X-axis of ax = optical depth (Yd), Y-axis = height (Z)."""
    proj, st = FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T
    pw = FP_CORNER_SEAT_PLATE_W
    for wall_yd, din in ((0, 1), (C_WID, -1)):
        for zc in (BRACE_Z_BOT, BRACE_Z_TOP):
            px = wall_yd if din > 0 else wall_yd - 8
            ax.add_patch(Rectangle((px, zc - pw / 2), 8, pw,           # back-plate
                                   fc=color, ec=WHITE, lw=lw, alpha=alpha, zorder=z))
            sy = min(wall_yd, wall_yd + din * proj)
            ax.add_patch(Rectangle((sy, zc - st), proj, st,           # seat (rail rests on it)
                                   fc=color, ec=WHITE, lw=lw, alpha=alpha, zorder=z + 1))


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E1 — PLAN VIEW (top-down)
# X = container length (left→right, 0→L)
# Y = optical axis depth (0=pinhole wall → W=far wall)
# In this view TILT (height difference) is invisible; SWING is visible as diagonal.
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_e1():
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    PAD = 500
    ax.set_xlim(-PAD, L + 1400)
    ax.set_ylim(-1150, W + 750)
    ax.set_aspect("equal")
    ax.axis("off")

    # Container outline
    ax.add_patch(Rectangle((0, 0), L, W, fc=GRID, ec=WHITE, lw=1.8, zorder=2))

    # Wall hatching (one stroke per corrugation)
    for x in np.arange(CONTAINER_FLAT_X % CONTAINER_CORR_PITCH, L, CONTAINER_CORR_PITCH):
        ax.plot([x, x], [0, W], color=STRUCT2, lw=0.4, alpha=0.35, zorder=3)

    # Pinhole wall (y=0)
    ax.add_patch(Rectangle((0, -WALL_T), L, WALL_T, fc=STRUCT2, ec=WHITE, lw=1.5, zorder=4))
    ax.text(L/2, -WALL_T/2 - 125, "PINHOLE WALL  (20ft LONG SIDE)",
            color=WHITE, fontsize=7.5, ha="center", va="center", **FONT, zorder=5)

    # Far wall (y=W)
    ax.add_patch(Rectangle((0, W), L, WALL_T, fc=STRUCT, ec=WHITE, lw=1.0, zorder=4))
    ax.text(L/2, W - WALL_T, "FAR WALL", color=DIM, fontsize=7,
            ha="center", va="center", **FONT, zorder=5)

    # End walls
    for xw in [(-WALL_T, -WALL_T, WALL_T, W+2*WALL_T), (L, -WALL_T, WALL_T, W+2*WALL_T)]:
        ax.add_patch(Rectangle((xw[0], xw[1]), xw[2], xw[3],
                               fc=STRUCT, ec=WHITE, lw=1.0, zorder=4))

    # Pinhole (X=2399mm, centered on the film plane)
    ph_x = PH_X_C
    ax.add_patch(Circle((ph_x, 0), 60, fc=PINHOLE, ec=WHITE, lw=1.5, zorder=6))
    ax.add_patch(Circle((ph_x, 0), 20, fc=BG, ec=WHITE, lw=1.0, zorder=7))
    ax.text(ph_x + 130, 75, f"PINHOLE  X={ph_x}mm  Ø{PH_D}mm", color=PINHOLE, fontsize=7, **FONT)

    # ── 4 RAILS — one at each corner (Option A: rigid plane, coordinated pairs) ──────────────────────────────
    # Left rails: at X=RAIL_X_L (ceiling = label TL/BL, floor = label TL/BL)
    # Right rails: at X=RAIL_X_R (ceiling = label TR/BR, floor = label TR/BR)
    # In plan view both ceiling and floor rails project to same X position.
    # We show them slightly offset for clarity.
    for (rx, label_side) in [(RAIL_X_L, "LEFT"), (RAIL_X_R, "RIGHT")]:
        # Ceiling rail (slightly inward)
        rx_ceil = rx - RAIL_W//2 - 5
        ax.add_patch(Rectangle((rx_ceil, 0), RAIL_W*0.8, C_WID,   # rev11: span wall-to-wall
                               fc=RAIL, ec=WHITE, lw=1.0, zorder=5, alpha=0.85))
        # Floor rail (slightly outward)
        rx_floor = rx + 5
        ax.add_patch(Rectangle((rx_floor, 0), RAIL_W*0.8, C_WID,
                               fc=RAIL, ec=WHITE, lw=1.0, zorder=5, alpha=0.65))
        # Labels — 45° leaders outward from rail midpoint
        rail_mid_y = D_NEAR + (D_FAR - D_NEAR) * 0.8
        ldr_off = 150
        if label_side == "LEFT":
            # Leaders go left
            ax.annotate(f"CEILING RAIL  ({label_side})",
                        xy=(rx_ceil + RAIL_W * 0.4, rail_mid_y + 200),
                        xytext=(-WALL_T - ldr_off, rail_mid_y + 2 * ldr_off),
                        fontsize=6.5, color=RAIL, ha="right", va="bottom", **FONT,
                        arrowprops=dict(arrowstyle="-", color=RAIL, lw=0.8),
                        zorder=15)
            ax.annotate(f"FLOOR RAIL  ({label_side})",
                        xy=(rx_floor + RAIL_W * 0.2, rail_mid_y - 200),
                        xytext=(-WALL_T - ldr_off, rail_mid_y - ldr_off),
                        fontsize=6.5, color=RAIL, ha="right", va="top", **FONT,
                        arrowprops=dict(arrowstyle="-", color=RAIL, lw=0.8),
                        zorder=15)
        else:
            # Leaders go right
            ax.annotate(f"CEILING RAIL  ({label_side})",
                        xy=(rx_ceil + RAIL_W * 0.4, rail_mid_y + 200),
                        xytext=(rx_ceil + ldr_off, rail_mid_y + 2 * ldr_off),
                        fontsize=6.5, color=RAIL, ha="left", va="bottom", **FONT,
                        arrowprops=dict(arrowstyle="-", color=RAIL, lw=0.8),
                        zorder=15)
            ax.annotate(f"FLOOR RAIL  ({label_side})",
                        xy=(rx_floor + RAIL_W * 0.2, rail_mid_y - 200),
                        xytext=(rx_floor + ldr_off, rail_mid_y - ldr_off),
                        fontsize=6.5, color=RAIL, ha="left", va="top", **FONT,
                        arrowprops=dict(arrowstyle="-", color=RAIL, lw=0.8),
                        zorder=15)
        # Rail end stops
        for ry in [D_NEAR, D_FAR]:
            for rx_ in [rx_ceil, rx_floor]:
                ax.add_patch(Rectangle((rx_-15, ry-12), RAIL_W*0.8+30, 24,
                                       fc=WHITE, ec=WHITE, lw=0.5, zorder=6))

    # ── RAIL END SEATS — plan view (each rail end seated at the wall) ──
    # Each rail end lands on an IBC-style wall-seat saddle at the near (Yd0) + far
    # (Yd C_WID) walls; the seat projects FP_CORNER_SEAT_PROJ into the container.
    pw, proj = FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PROJ
    for rx in (RAIL_X_L, RAIL_X_R):
        for wall_yd, din in ((0, 1), (C_WID, -1)):
            sy = min(wall_yd, wall_yd + din * proj)
            ax.add_patch(Rectangle((rx - pw / 2, sy), pw, proj,
                                   fc=STRUCT, ec=WHITE, lw=1.2, alpha=0.8, zorder=6))
    leader(ax, RAIL_X_L, proj,
           RAIL_X_L + 920, proj + 200,
           "RAIL END SEATS at both walls\nRIGHT rails fixed wall-to-wall;\nLEFT rails = transport drop-in (Sheet E7)",
           color=STRUCT, ha="center", fs=6.5, font=FONT)
    # rev12: the bottom-right (BR) rail ends share a combined corner plate with
    # the right walkway right beam (replaces the 2 BR saddles).
    leader(ax, RAIL_X_R, proj,
           RAIL_X_R - 800, proj + 200,
           "BR rail ends sit on the combined corner\nplates, shared with the right walkway beam",
           color=STRUCT, ha="center", fs=6.5, font=FONT)

    # Travel dim — on the INNER (right) side of the left rail (the outer side overlaps the drum ghost)
    tr_x = RAIL_X_L + RAIL_W + 50
    tr_tick = 15
    ax.annotate("", xy=(tr_x, D_FAR-20),
                xytext=(tr_x, D_NEAR+20),
                arrowprops=dict(arrowstyle="<->", color=WHITE, lw=0.8, mutation_scale=5))
    ax.plot([tr_x - tr_tick, tr_x + tr_tick], [D_NEAR+20, D_NEAR+20], color=WHITE, lw=0.6)
    ax.plot([tr_x - tr_tick, tr_x + tr_tick], [D_FAR-20, D_FAR-20], color=WHITE, lw=0.6)
    ax.text(RAIL_X_L + RAIL_W + 160, (D_NEAR+D_FAR) * 0.6,
            f"{D_FAR-D_NEAR}\nmm\ntravel",
            color=WHITE, fontsize=6.5, ha="center", va="center", **FONT)

    # Corner labels
    for (cx, cy, lbl, side) in [
        (RAIL_X_L, D_FAR,  "TL", -1),
        (RAIL_X_R, D_FAR,  "TR", 1),
        (RAIL_X_L, D_NEAR, "BL", -1),
        (RAIL_X_R, D_NEAR, "BR", 1),
    ]:
        ax.text(cx + side * RAIL_X_L / 2, cy, lbl, color=ANNO, fontsize=8, ha="center",
                va="center", fontweight="bold", **FONT, zorder=9)

    # ── FILM PLANE POSITIONS — rigid plane projected to plan for each config ──
    # Option A: the rigid plane rotates about its centre. SWING foreshortens the
    # X-span (corners move inboard of the fixed rails) and shifts left/right corners
    # in depth; TILT is hidden here (height axis is into the page). The carriage
    # stays on the rail; an X cross-slide bridges to the (foreshortened) corner.
    order = ["TL", "TR", "BR", "BL"]
    for i, (name, tilt_deg, swing_deg, col, ls) in enumerate(CONFIGS):
        lw = 2.2 if i == 0 else 1.8
        alpha = 1.0 if i == 0 else 0.88
        z = 8 + i
        C = rigid_corners3d(tilt_deg, swing_deg)

        xs = [C[c][0] for c in order] + [C["TL"][0]]
        ys = [C[c][1] for c in order] + [C["TL"][1]]
        ax.plot(xs, ys, color=col, lw=lw, ls=ls, alpha=alpha, zorder=z,
                solid_capstyle="round")
        # carriages on the fixed rails + X cross-slide bridge to each corner
        for c in order:
            cxc, cyc = C[c][0], C[c][1]
            rail_x = RAIL_X_L if c in ("TL", "BL") else RAIL_X_R
            ax.add_patch(Circle((rail_x, cyc), 55, fc=col, ec=WHITE, lw=0.7,
                                alpha=0.55, zorder=z))
            if abs(rail_x - cxc) > 8:
                ax.plot([rail_x, cxc], [cyc, cyc], color=col, lw=1.0,
                        alpha=0.5, zorder=z)
        # inline legend label on the right
        ly = (D_NEAR + D_FAR)/2 - i*220 + 400
        ax.text(L + 200, ly, name.replace("\n", " "),
                color=col, fontsize=7, va="center", **FONT, zorder=10)
        ax.plot([L+50, L+180], [ly, ly], color=col, lw=2.0, ls=ls, zorder=10)

    # ── DRUM FOOTPRINT — ghost circle for light-trap drum ─────────────────────
    # Drum is a vertical cylinder at X=DRUM_CX (=-420), Yd=DRUM_CY (=1181), radius=DRUM_R (=400).
    # In this plan view it appears as a circle at (DRUM_CX, DRUM_CY).
    C_DRUM = "#C8A860"   # amber-gold ghost for drum footprint
    ax.add_patch(Circle((DRUM_CX, DRUM_CY), DRUM_R,
                        fc=C_DRUM, ec=C_DRUM, lw=1.2, alpha=0.18, zorder=4,
                        linestyle="--"))
    ax.add_patch(Circle((DRUM_CX, DRUM_CY), DRUM_R,
                        fc="none", ec=C_DRUM, lw=1.2, alpha=0.55, zorder=4,
                        linestyle="--"))
    ax.text(DRUM_CX, DRUM_CY, f"LIGHT-TRAP\nDRUM\n(Ø{DRUM_D}mm)",
            color=C_DRUM, fontsize=6, ha="center", va="center", **FONT, zorder=5,
            alpha=0.75)

    # The drum is offset clear of the left rail (X=RAIL_X_L) (via the hinge-panel punch-out bay),
    # so the LEFT RAIL is continuous IN FILM MODE — no gap at the drum. (It still lifts
    # out at the transport cut for folding — Sheet E7.)
    leader(ax, RAIL_X_L, DRUM_CY,
           -WALL_T - ldr_off, rail_mid_y,
           "LEFT RAIL — continuous in FILM MODE\n(drum offset out via panel bay, no drum gap);\nlifts out for TRANSPORT (Sheet E7)",
           color=RAIL, ha="right", fs=6.5, font=FONT, relpos=(1, 0.5))

    # ── Annotations ───────────────────────────────────────────────────────────
    # Swing annotation arrow
    ax.annotate("SWING moves\nthis edge", xy=(RAIL_X_R, 800), xytext=(RAIL_X_R+400, 700),
                color=C_T2, fontsize=6.5, **FONT,
                arrowprops=dict(arrowstyle="-|>", color=C_T2, lw=0.8, mutation_scale=5),
                ha="left")
    ax.annotate("TILT moves\nboth rails\nat same end",
                xy=(RAIL_X_L, (800+D_FAR)/2-800), xytext=(RAIL_X_L-750, (800+D_FAR)/2-800-ldr_off),
                color=C_T1, fontsize=6.5, **FONT,
                arrowprops=dict(arrowstyle="-|>", color=C_T1, lw=0.8, mutation_scale=5),
                ha="right")

    # Dims
    draw_dim_h(ax, 0, L, W+150, f"INTERIOR LENGTH  {L}mm  (19 ft 4 in)", color=DIM, fs=7.5, font=FONT)
    # Right-side dim repurposed to the ALU frame HEIGHT (focal length not of interest on the plan).
    # Height is ⊥ to a top-down plan (into the page), so it's a REFERENCE magnitude, in the frame's blue.
    draw_dim_v(ax, L+950, 0, FP_H, f"ALU FRAME HEIGHT {FP_FRAME_H}mm  (into page — REF)", color=C_FLAT, right=True, font=FONT)
    draw_dim_h(ax, 0, RAIL_X_L, -350, f"{RAIL_X_L}mm\n(left end zone)",
               color=DIM, fs=6.5, above=False, font=FONT)
    draw_dim_h(ax, RAIL_X_L, RAIL_X_R, -350, f"RAIL SPAN  {RAIL_X_R-RAIL_X_L}mm (frame {FP_FRAME_W}mm)",
               color=C_FLAT, fs=6.5, above=False, font=FONT)
    draw_dim_h(ax, RAIL_X_R, L, -350, f"{L-RAIL_X_R}mm\n(right end zone)",
               color=DIM, fs=6.5, above=False, font=FONT)
    ax.text(L/2, W+580, "SHEET E1 — PLAN VIEW  (TOP DOWN, LOOKING AT CONTAINER FLOOR)",
            color=WHITE, fontsize=9, ha="center", fontweight="bold", **FONT)
    ax.text(L/2, W+470,
            "4 CORNER SLIDE-AND-CLAMP CARRIAGES (acetal skates on 6061 Al U-channel + UHMW-pad cross-slides, RIGID PLANE, COORDINATED PAIRS)  ·  TILT = CEILING vs FLOOR  ·  SWING = LEFT vs RIGHT",
            color=DIM, fontsize=7, ha="center", **FONT)
    ax.text(L/2, W+370,
            "IN THIS VIEW: SWING IS VISIBLE AS DIAGONAL  ·  TILT IS HIDDEN (HEIGHT AXIS = INTO PAGE)",
            color=DIM, fontsize=6.5, ha="center", **FONT)

    # Legend box — right side, above title block
    leg_x = L + 200
    leg_y = -250
    ax.text(leg_x + 500, leg_y + 160, "LEGEND", color=WHITE,
            fontsize=8, fontweight="bold", ha="center", **FONT)
    for i, (name, tilt_deg, swing_deg, col, ls) in enumerate(CONFIGS):
        ly = leg_y - i * 160
        ax.plot([leg_x, leg_x + 400], [ly, ly], color=col, lw=2.0, ls=ls)
        ang_str = f"tilt={tilt_deg:g}°  swing={swing_deg:g}°"
        ax.text(leg_x + 440, ly, f"{name.replace(chr(10), ' ')}\n  {ang_str}",
                color=col, fontsize=6, va="center", **FONT)

    # Title block
    title_block(ax, "SHEET E1 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Plan view — 4-corner rail layout",
                scale_note="Proportional (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.05)

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e1.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e1.png")

def sheet_e2():
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    # True-scale coordinates (mm) — front elevation, aspect equal (container, rails,
    # frame all at real mm; corner mechanisms drawn to size — small at this scale)
    # X = container width (0=left wall, L=5893=right wall)
    # Z = height (0=floor, H=2388=ceiling)
    FW = L       # frame width extent for drawing
    FH = H       # frame height extent

    PAD_X = 1100
    PAD_Z = 550
    ax.set_xlim(-PAD_X, FW + PAD_X)
    ax.set_ylim(-PAD_Z, FH + PAD_Z)
    ax.set_aspect("equal")

    # ── Container outline (section cut) ───────────────────────────────────────
    wall_t = 40
    # Floor
    ax.add_patch(Rectangle((-wall_t, -wall_t), FW + 2 * wall_t, wall_t,
                            fc=STRUCT, ec=WHITE, lw=1.5, zorder=3))
    ax.text(FW / 2, -wall_t / 2, "CONTAINER FLOOR",
            color=BG, fontsize=6, ha="center", va="center", **FONT, zorder=4)
    # Ceiling
    ax.add_patch(Rectangle((-wall_t, FH), FW + 2 * wall_t, wall_t,
                            fc=STRUCT, ec=WHITE, lw=1.5, zorder=3))
    ax.text(FW / 2, FH + wall_t / 2, "CONTAINER CEILING",
            color=BG, fontsize=5, ha="center", va="center", **FONT, zorder=4)
    # Left wall
    ax.add_patch(Rectangle((-wall_t, -wall_t), wall_t, FH + 2 * wall_t,
                            fc=STRUCT, ec=WHITE, lw=1.5, zorder=3))
    # Right wall
    ax.add_patch(Rectangle((FW, -wall_t), wall_t, FH + 2 * wall_t,
                            fc=STRUCT, ec=WHITE, lw=1.5, zorder=3))

    # Interior fill
    ax.add_patch(Rectangle((0, 0), FW, FH, fc=GRID, ec="none", zorder=2))

    # ── Rail positions (X coords in this elevation = RAIL_X_L, RAIL_X_R) ─────
    # 3×1.5" 6061 Al U-channel seen END-ON (it runs into the page along the optical axis):
    # its cross-section is 76mm (3") wide × 38mm (1.5") tall — drawn to scale.
    rail_len = 76     # rail cross-section width (3")
    rail_h = 38       # rail cross-section height (1.5")

    # Ceiling rails
    for rx, label in [(RAIL_X_L, "LEFT"), (RAIL_X_R, "RIGHT")]:
        ax.add_patch(Rectangle((rx - rail_len / 2, FH - rail_h), rail_len, rail_h,
                                fc=RAIL, ec=WHITE, lw=1.2, zorder=5))
        ldr_x = rx - 350 if label == "LEFT" else rx + 350
        ldr_ha = "right" if label == "LEFT" else "left"
        leader(ax, rx, FH - rail_h / 2, ldr_x, FH + 120,
               f"CEIL RAIL — {label}", color=RAIL, ha=ldr_ha, fs=6, font=FONT)

    # Floor rails
    for rx, label in [(RAIL_X_L, "LEFT"), (RAIL_X_R, "RIGHT")]:
        ax.add_patch(Rectangle((rx - rail_len / 2, 0), rail_len, rail_h,
                                fc=RAIL, ec=WHITE, lw=1.2, zorder=5))
        ldr_x = rx - 350 if label == "LEFT" else rx + 350
        ldr_ha = "right" if label == "LEFT" else "left"
        leader(ax, rx, rail_h / 2, ldr_x, -120,
               f"FLOOR RAIL — {label}", color=RAIL, ha=ldr_ha, fs=6, font=FONT)

    # ── Corner slide-and-clamp carriages + rail brakes ────────────────────────
    # Each corner = a 4-wheel acetal skate (the long depth rail runs into
    # the page, so it reads end-on as a block). Three corners carry a rail brake
    # (BL/BR toggle, TR knob; TL none). No leadscrews — push to position, then lock.
    carr_w = 110      # acetal-skate carriage plate width (to scale)
    carr_h = 60       # skate carriage height (to scale — fits the true rail↔frame gap)
    x_mid = (RAIL_X_L + RAIL_X_R) / 2
    tr_col_x = RAIL_X_R + 2 * carr_w                     # TR callout column, inside the right wall
    tr_rows = (FH - 150, FH - 350, FH - 600)             # knob brake / rail / skate callout rows

    corners = [
        ("TL", RAIL_X_L, FH, "top",    "A"),
        ("TR", RAIL_X_R, FH, "top",    "B"),
        ("BL", RAIL_X_L, 0,  "bottom", "C"),
        ("BR", RAIL_X_R, 0,  "bottom", "D"),
    ]

    for label, cx, rail_z, pos, cl_id in corners:
        cy = (rail_z - rail_h - carr_h) if pos == "top" else rail_h
        # depth-slide carriage (seen end-on)
        ax.add_patch(Rectangle((cx - carr_w / 2, cy), carr_w, carr_h,
                                fc=MECH, ec=WHITE, lw=1.2, zorder=6))
        # rail brake on the outboard face — pivot + handle pointing away
        # from the frame (left carriages → left, right carriages → right); TL has none
        side = -1 if cx < x_mid else 1
        cam_cx = cx + side * carr_w / 2
        cam_cy = cy + carr_h / 2
        if label == "TL":
            ax.text(cx, cy + carr_h / 2, label, color=BG, fontsize=7, ha="center", va="center", fontweight="bold", **FONT, zorder=9)
            continue
        ax.add_patch(Circle((cam_cx, cam_cy), 7, fc=C_T3, ec=WHITE, lw=0.9, zorder=8))
        ax.plot([cam_cx, cam_cx + side * 55], [cam_cy, cam_cy + 48],
                color=C_T3, lw=2.4, solid_capstyle="round", zorder=8)
        if label == "TR":
            leader(ax, cam_cx + side * 55, cam_cy + 48, tr_col_x, tr_rows[0], "KNOB BRAKE " + cl_id,
                   color=DIM, ha="left", fs=5.5, font=FONT, relpos=(0, 0.5))
        elif label == "BL":
            ax.text(cx + carr_w, cam_cy, "TOGGLE BRAKE " + cl_id,
                    color=DIM, fontsize=5.5, ha="left", va="center", **FONT, zorder=8)
        else:
            ax.text(cam_cx + side * 60, cam_cy + 55, "TOGGLE BRAKE " + cl_id,
                    color=DIM, fontsize=5.5, ha="left", va="center", **FONT, zorder=8)
        # Corner label inside carriage block
        ax.text(cx, cy + carr_h / 2, label, color=BG, fontsize=7,
                ha="center", va="center", fontweight="bold", **FONT, zorder=7)

    # ── Film plane frame ──────────────────────────────────────────────────────
    fp_left, fp_right = FP_FRAME_X_L, FP_FRAME_X_R   # film-frame edges (inboard of the rails by the corner clearance)
    fp_bot, fp_top = FP_FRAME_Z0, FP_FRAME_Z1
    frame_t = FP_ANGLE_LEG         # 2×2 angle leg = 50.8mm (to scale)

    # Frame outline (thick rectangle)
    frame_style = dict(fc="none", ec=C_FLAT, lw=2.8, zorder=8, linestyle="-")
    ax.add_patch(Rectangle((fp_left, fp_bot), fp_right - fp_left, fp_top - fp_bot,
                            **frame_style))

    # Frame member fill (thin strips along edges)
    for rect_args in [
        (fp_left, fp_bot, fp_right - fp_left, frame_t),               # bottom
        (fp_left, fp_top - frame_t, fp_right - fp_left, frame_t),     # top
        (fp_left, fp_bot, frame_t, fp_top - fp_bot),                  # left
        (fp_right - frame_t, fp_bot, frame_t, fp_top - fp_bot),       # right
    ]:
        ax.add_patch(Rectangle(rect_args[:2], rect_args[2], rect_args[3],
                                fc=STRUCT2, ec="none", lw=0, zorder=7, alpha=0.5))

    # ── Rail end seats (front elevation) ─────────────────────
    # A saddle back-plate at each of the 4 rail-end corners (near + far walls project
    # to the same X-Z here). Replaces the retired demountable brace cage.
    draw_brace_portal(ax, STRUCT, lw=1.4, alpha=0.55, z=4)
    # Point to the bottom-left saddle and place the text INSIDE the frame's open
    # lower-left quadrant — the margins (left: INTERIOR HEIGHT dim, bottom: width
    # dims + title block) are all crowded.
    leader(ax, RAIL_X_L, BRACE_Z_BOT,
           RAIL_X_L + 620, BRACE_Z_BOT + 520,
           "RAIL END SEATS — RIGHT rails fixed wall-to-wall;\nLEFT rails = transport drop-in (Sheet E7)",
           color=STRUCT, ha="left", fs=6, font=FONT)

    joint_r = 9.5     # corner joint marker (detail on Sheets E5–E6)
    joint_positions = [
        (fp_left, fp_top),    # TL
        (fp_right, fp_top),   # TR
        (fp_left, fp_bot),    # BL
        (fp_right, fp_bot),   # BR
    ]
    for bx, bz in joint_positions:
        ax.add_patch(Circle((bx, bz), joint_r, fc=STRUCT2, ec=WHITE,
                            lw=1.0, zorder=9))
        # crossed pins (the two joint axes)
        ax.plot([bx - joint_r*0.8, bx + joint_r*0.8], [bz, bz],
                color=C_T2, lw=1.6, zorder=10, solid_capstyle="round")
        ax.plot([bx, bx], [bz - joint_r*0.8, bz + joint_r*0.8],
                color=MECH, lw=1.6, zorder=10, solid_capstyle="round")
        ax.add_patch(Circle((bx, bz), joint_r * 0.3, fc=BG, ec=WHITE,
                            lw=0.8, zorder=11))

    # ── Central label ─────────────────────────────────────────────────────────
    fp_cx = (fp_left + fp_right) / 2
    fp_cz = (fp_bot + fp_top) / 2
    ax.text(fp_cx, fp_cz + 80, "FILM PLANE FRAME",
            color=C_FLAT, fontsize=10, ha="center", va="center",
            fontweight="bold", **FONT, zorder=11)
    ax.text(fp_cx, fp_cz,
            f"{FP_FRAME_W}mm wide  ×  {FP_FRAME_H}mm tall",
            color=C_FLAT, fontsize=7.5, ha="center", va="center", **FONT, zorder=11)
    ax.text(fp_cx, fp_cz - 80,
            "ROD END + X-Z cross-slides each corner",
            color=MECH, fontsize=7, ha="center", va="center", **FONT, zorder=11)

    # ═══ FABRICATION GA (Sheet E2 fab-grade) — ACM backing · muslin magnets · corner joint ═══
    # ── ACM backing: 4 vertical 3mm black Dibond strips, 3 butt seams, splice-battened ──
    ACM_STRIP_W = 1219                                    # Dibond sheet width (48")
    seam_xs = [fp_left + ACM_STRIP_W * i for i in (1, 2, 3)]   # 1479 / 2698 / 3917
    for sx in seam_xs:
        ax.plot([sx, sx], [fp_bot + frame_t, fp_top - frame_t],
                color=STRUCT2, lw=0.9, ls=(0, (5, 3)), zorder=6, alpha=0.85)
    ax.text(fp_cx, fp_cz + 250,
            f"BACKING: 4× vertical {DIBOND_T}mm black Dibond ACM strips (3× {ACM_STRIP_W} + 1× "
            f"{FP_FRAME_W - 3 * ACM_STRIP_W}mm) — butt seams (×3), splice-batten behind",
            color=STRUCT2, fontsize=5.5, ha="center", va="center", **FONT, zorder=6)

    # ── Muslin magnet stations: MAG_N_TOTAL magnets @ MAG_SPACING on all four muslin edges (inside the frame) ──
    mx0 = fp_left + (FP_FRAME_W - MUSLIN_CUT_W) / 2; mx1 = mx0 + MUSLIN_CUT_W
    mz0 = fp_bot + (FP_FRAME_H - MUSLIN_CUT_H) / 2; mz1 = mz0 + MUSLIN_CUT_H
    ax.add_patch(Rectangle((mx0, mz0), MUSLIN_CUT_W, MUSLIN_CUT_H, fill=False, ec=C_T3, lw=0.6, ls=(0, (3, 2)), zorder=8))
    for x in range(int(mx0), int(mx1) + 1, MAG_SPACING):
        for z in (mz0, mz1):
            ax.add_patch(Circle((x, z), MAG_D / 2, fc=C_T3, ec="none", zorder=9))
    for z in range(int(mz0) + MAG_SPACING, int(mz1), MAG_SPACING):
        for x in (mx0, mx1):
            ax.add_patch(Circle((x, z), MAG_D / 2, fc=C_T3, ec="none", zorder=9))
    ax.text(fp_cx, fp_cz + 340,
            f"MUSLIN (dashed) held by {MAG_N_TOTAL}× {fmt_dia(MAG_D)} encased magnet @ {MAG_SPACING}mm on all four edges "
            f"(receptive strip on the ACM) — Sheet E9",
            color=C_T3, fontsize=5.5, ha="center", va="center", **FONT, zorder=9)

    # ── Corner-joint note (full fabrication detail on Sheet F8) ─────────────────
    ax.text(fp_right - 1900, fp_bot + 520,
            "CORNER JOINT (typ. 4): 45° miter, TIG fillet both legs\n— fabrication detail on Sheet F8 (frame weldment)",
            color=C_FLAT, fontsize=6, ha="left", va="top", fontweight="bold", **FONT, zorder=12)

    # ── Leaders ───────────────────────────────────────────────────────────────
    # rod-end leader (from TL joint) — sits highest
    tl_cy = FH - rail_h - carr_h
    leader(ax, fp_left + joint_r, fp_top - joint_r,
           fp_left + 470, fp_top - 150,
           f"ROD END — McMaster 6960T25\n(bolt = tilt, ball ±{FP_ROD_END_SWIVEL / 2:g}° = swing)",
           color=MECH, ha="left", fs=6.5, font=FONT)

    # Depth-rail leader (from the TL trolley, end-on) — placed well below the rod-end label
    leader(ax, RAIL_X_L, tl_cy,
           RAIL_X_L + 470, tl_cy - 470,
           "DEPTH RAIL — 3×1.5 6061 Al U-channel\nwall-to-wall (runs into page)\nacetal skate + rail brake",
           color=RAIL, ha="left", fs=6.5, font=FONT)

    # Carriage leader (from TR carriage)
    leader(ax, RAIL_X_R + carr_w / 2, FH - rail_h - carr_h / 2,
           tr_col_x, tr_rows[2],
           "acetal SKATE\n(4-wheel, depth,\nper corner)",
           color=MECH, ha="left", fs=6.5, font=FONT, relpos=(0, 0.5))

    # Rail leader (from TR ceiling depth rail)
    leader(ax, RAIL_X_R + rail_len / 2, FH - rail_h / 2,
           tr_col_x, tr_rows[1],
           "3×1.5 6061 Al U-CHANNEL RAIL\n(into page)",
           color=RAIL, ha="left", fs=6.5, font=FONT, relpos=(0, 0.5))

    # Frame leader (from right side midpoint)
    leader(ax, fp_right, fp_cz,
           fp_right + 450, fp_cz - 150,
           "2\"×2\"×1/8\"\n6061 Al ANGLE\n(welded frame)",
           color=C_FLAT, ha="left", fs=6.5, font=FONT)

    # ── Dimensions ────────────────────────────────────────────────────────────
    # Container width (outermost)
    draw_dim_h(ax, 0, FW, -180,
               f"INTERIOR WIDTH  {L}mm", color=DIM, fs=6,
               above=True, font=FONT)

    # Rail span + end zones (inner row)
    draw_dim_h(ax, 0, RAIL_X_L, -300,
               f"{RAIL_X_L}mm", color=DIM, fs=6,
               above=True, font=FONT)
    draw_dim_h(ax, FP_FRAME_X_L, FP_FRAME_X_R, -300,
               f"ALU FRAME WIDTH  {FP_FRAME_W}mm  (rail span {RAIL_X_R - RAIL_X_L}mm)", color=C_FLAT, fs=6,
               above=True, font=FONT)
    draw_dim_h(ax, RAIL_X_R, FW, -300,
               f"{FW - RAIL_X_R}mm", color=DIM, fs=6,
               above=True, font=FONT)

    # Container height (left side)
    draw_dim_v(ax, -250, 0, FH,
               f"INTERIOR HEIGHT {H}mm", color=DIM, fs=6.5, font=FONT)

    # Frame height (right side)
    draw_dim_v(ax, FW + 250, fp_bot, fp_top,
               f"ALU FRAME HEIGHT {FP_FRAME_H}mm", color=C_FLAT,
               fs=6.5, right=True, font=FONT)

    # ── Title text ────────────────────────────────────────────────────────────
    ax.text(FW / 2, FH + 380,
            "SHEET E2 — SYSTEM ELEVATION, TO SCALE  (FRONT — LOOKING FROM PINHOLE SIDE)",
            color=WHITE, fontsize=9, ha="center", fontweight="bold", **FONT)
    ax.text(FW / 2, FH + 290,
            "4 CORNER ACETAL SKATES (4-wheel on 6061 Al U-channel, COORDINATED PAIRS)  ·  RAIL BRAKE (BL, BR, TR) + ROD END + X-Z UHMW-PAD CROSS-SLIDES AT EACH CORNER",
            color=DIM, fontsize=7, ha="center", **FONT)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET E2 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="System elevation — four-corner frame front elevation (proportional)",
                scale_note="Proportional (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.05)

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e2.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e2.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E3 — TWO ELEVATION VIEWS
# Left panel:  SIDE ELEVATION (section through container centerline)
#              X = optical axis depth, Y = height → shows TILT
# Right panel: PLAN CROSS-SECTION AT CEILING HEIGHT
#              X = container length, Y = optical axis depth → shows SWING
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_e3():
    fig = plt.figure(figsize=(18, 11))
    fig.patch.set_facecolor(BG)

    ax_tilt  = fig.add_axes([0.03, 0.12, 0.44, 0.80])
    ax_swing = fig.add_axes([0.53, 0.12, 0.44, 0.80])
    for ax in [ax_tilt, ax_swing]:
        ax.set_facecolor(BG)
        ax.axis("off")

    # ── LEFT PANEL: SIDE ELEVATION — TILT ─────────────────────────────────────
    ax = ax_tilt
    PADX, PADY = 350, 250
    ax.set_xlim(-PADX, W + PADX)
    ax.set_ylim(-PADY, H + PADY + 80)
    ax.set_aspect("equal")

    # Container walls
    ax.add_patch(Rectangle((-WALL_T, -WALL_T), WALL_T, H+2*WALL_T,
                           fc=STRUCT2, ec=WHITE, lw=2.0, zorder=4))
    ax.add_patch(Rectangle((W, -WALL_T), WALL_T, H+2*WALL_T,
                           fc=STRUCT, ec=WHITE, lw=1.5, zorder=4))
    ax.add_patch(Rectangle((-WALL_T, -WALL_T), W+2*WALL_T, WALL_T,
                           fc=STRUCT, ec=WHITE, lw=1.5, zorder=4))
    ax.add_patch(Rectangle((-WALL_T, H), W+2*WALL_T, WALL_T,
                           fc=STRUCT, ec=WHITE, lw=1.5, zorder=4))
    ax.add_patch(Rectangle((0, 0), W, H, fc=GRID, ec="none", zorder=2))

    ax.text(-WALL_T/2-100, H/2, "PINHOLE\nWALL",
            color=WHITE, fontsize=6.5, ha="center", va="center",
            rotation=90, **FONT, zorder=5)
    ax.text(W+WALL_T/2+100, H/2, "FAR\nWALL",
            color=DIM, fontsize=6.5, ha="center", va="center",
            rotation=90, **FONT, zorder=5)

    # Rails — span wall-to-wall (saddle-to-saddle), rev11
    RAIL_H = 28
    ax.add_patch(Rectangle((0, 0), C_WID, RAIL_H,
                           fc=RAIL, ec=WHITE, lw=0.8, zorder=5, alpha=0.9))
    ax.add_patch(Rectangle((0, H-RAIL_H), C_WID, RAIL_H,
                           fc=RAIL, ec=WHITE, lw=0.8, zorder=5, alpha=0.9))
    ax.text(W/2, H-RAIL_H/2, "CEILING DEPTH RAIL  3×1.5 6061 Al U-channel + acetal skate  ×2  (TL  +  TR — roll, TR knob brake, moved as a pair)",
            color=BG, fontsize=5.5, ha="center", va="center", **FONT, zorder=6)

    # ── RAIL END SEATS — side elevation (Yd on X-axis, Z on Y-axis) ──
    # A seat at each wall (Yd0 + Yd C_WID) at both rail heights: back-plate on the
    # wall + a seat projecting in that the rail end rests on (replaces the brace cage).
    # rev12: the bottom-right (BR) ends sit on the combined corner plate shared with
    # the right walkway (not a standalone saddle).
    draw_brace_portal_yd_z(ax_tilt, STRUCT, lw=1.2, alpha=0.65, z=4)
    leader(ax_tilt, FP_CORNER_SEAT_PROJ / 2, BRACE_Z_TOP,
           FP_CORNER_SEAT_PROJ / 2 - 180, BRACE_Z_TOP + 130,
           "RAIL END SEATS at both walls\nRIGHT rail fixed wall-to-wall;\nLEFT rail = transport drop-in (Sheet E7)",
           color=STRUCT, ha="right", fs=6.5, font=FONT)

    CARRIAGE_W = 80
    CARRIAGE_H = 55
    PH_Y = H / 2
    leader(ax, W / 2 + 2 * CARRIAGE_W, RAIL_H / 2, W / 2, -WALL_T - 2 * CARRIAGE_H,
           "FLOOR DEPTH RAIL  3×1.5 6061 Al U-channel + acetal skate  ×2  (BL  +  BR — roll, toggle rail brakes, moved as a pair)",
           color=OUT, ha="center", fs=5.5, font=FONT)

    # Tilt configs: use TL for top, BL for bottom (left-side section)
    # Option A: rigid AXIS tilt about the plane centre (mid-rail depth D_CTR). The
    # plane edge stays length FP_H and FORESHORTENS in Z; the carriage stays on the
    # rail and a Z cross-slide bridges the H/2·(1−cos t) gap to the corner.
    tilt_configs = [
        ("Flat  0°",  0.0,  C_FLAT, "-"),
        ("Tilt 20°", 20.0,  C_T1,   "--"),
        ("Tilt 40°", 40.0,  C_T3,   ":"),
    ]

    for i, (name, tdeg, col, ls) in enumerate(tilt_configs):
        lw = 2.6 if i == 0 else 2.0
        alpha = 1.0 if i == 0 else 0.88
        zord = 10 + i
        (d_top, z_top), (d_bot, z_bot) = tilt_edge(tdeg, D_CTR)

        # ceiling carriage (on top rail) + Z cross-slide down to the top corner
        ax.add_patch(Rectangle((d_top - CARRIAGE_W/2, H - RAIL_H - CARRIAGE_H),
                               CARRIAGE_W, CARRIAGE_H, fc=col, ec=WHITE, lw=0.8,
                               alpha=0.45, zorder=zord))
        ax.text(d_top - CARRIAGE_W/4, H - RAIL_H - CARRIAGE_H/2, "T", color=col, fontsize=5.5,
                ha="center", va="center", **FONT, zorder=zord+1)
        ax.plot([d_top, d_top], [H - RAIL_H, z_top], color=col, lw=1.6,
                alpha=0.7, zorder=zord)
        # floor carriage (on bottom rail) + Z cross-slide up to the bottom corner
        ax.add_patch(Rectangle((d_bot - CARRIAGE_W/2, RAIL_H),
                               CARRIAGE_W, CARRIAGE_H, fc=col, ec=WHITE, lw=0.8,
                               alpha=0.45, zorder=zord))
        ax.text(d_bot - CARRIAGE_W/4, RAIL_H + CARRIAGE_H/2, "B", color=col, fontsize=5.5,
                ha="center", va="center", **FONT, zorder=zord+1)
        ax.plot([d_bot, d_bot], [RAIL_H, z_bot], color=col, lw=1.6,
                alpha=0.7, zorder=zord)
        # rigid (foreshortened) plane edge, top corner → bottom corner
        ax.plot([d_top, d_bot], [z_top, z_bot], color=col, lw=lw, ls=ls,
                alpha=alpha, zorder=zord+1, solid_capstyle="round")

        # tilt angle arc at the plane centre
        if tdeg > 0:
            arc_r = 230 + (i - 1) * 150
            ax.add_patch(Arc((D_CTR, H/2), arc_r*2, arc_r*2, angle=0,
                             theta1=90, theta2=90 + tdeg, color=col, lw=1.2,
                             alpha=0.8, zorder=zord))
            ma = np.radians(90 + tdeg/2)
            ax.text(D_CTR + (arc_r+35)*np.cos(ma), H/2 + (arc_r+35)*np.sin(ma),
                    f"{tdeg:.0f}°", color=col, fontsize=7, ha="center",
                    va="center", **FONT, zorder=zord+2)
        ax.text(d_top - 60, z_top, name, color=col, fontsize=6.5,
                va="center", ha="right", **FONT, zorder=zord+2)

    # Pinhole
    ax.add_patch(Circle((0, PH_Y), 38, fc=PINHOLE, ec=WHITE, lw=1.5, zorder=12))
    ax.add_patch(Circle((0, PH_Y), 13, fc=BG, ec=WHITE, lw=0.8, zorder=13))
    ax.text(+150, PH_Y, f"PINHOLE\nØ{PH_D}mm", color=PINHOLE,
            fontsize=7, ha="center", va="center", **FONT)

    # Focal-length arrow
    fl_y = 50
    fl_tick = 15
    ax.annotate("", xy=(D_CTR, fl_y), xytext=(0, fl_y),
                arrowprops=dict(arrowstyle="<->", color=C_FLAT, lw=1.0, mutation_scale=7))
    ax.plot([0, 0], [fl_y - fl_tick, fl_y + fl_tick], color=C_FLAT, lw=0.6)
    ax.plot([D_CTR, D_CTR], [fl_y - fl_tick, fl_y + fl_tick], color=C_FLAT, lw=0.6)
    ax.text(D_CTR/2, fl_y + CARRIAGE_H + RAIL_H,
            f"FLAT shown at mid-rail (axis tilt)\nback-focus {D_NEAR}–{D_FAR}mm\nmax f = {fmt_num(FP_F_MAX)}mm at the far rail limit",
            color=C_FLAT, fontsize=6, ha="center", va="bottom", **FONT)

    draw_dim_h(ax, 0, W, H+100, f"INTERIOR WIDTH (OPTICAL AXIS)  {W}mm", color=DIM, font=FONT)
    draw_dim_v(ax, W+210, 0, H, f"INTERIOR HEIGHT\n{H}mm", color=DIM, right=True, font=FONT)
    draw_dim_h(ax, D_NEAR, D_FAR, -190, f"RAIL TRAVEL  {D_FAR-D_NEAR}mm", color=RAIL, above=False, font=FONT)
    draw_dim_h(ax, 0, D_NEAR, -100, f"{D_NEAR}mm", color=DIM, fs=6, font=FONT)
    draw_dim_h(ax, D_FAR, W, -100, f"{W-D_FAR}mm", color=DIM, fs=6, font=FONT)

    ax.text(W/2, H+255, "VIEW A — SIDE ELEVATION  (TILT)",
            color=WHITE, fontsize=9, ha="center", fontweight="bold", **FONT)
    ax.text(W/2, H+215, "Section through centerline · vertical bridge = Z cross-slide (304 flat bar + UHMW pads; gib preload holds gravity, absorbs tilt foreshorten) · slide-and-clamp, moved in coordinated pairs (rigid plane)",
            color=DIM, fontsize=6.5, ha="center", **FONT)

    # ── RIGHT PANEL: PLAN CROSS-SECTION — SWING ───────────────────────────────
    ax = ax_swing
    PAD2 = 300
    ax.set_xlim(-PAD2, L + PAD2)
    ax.set_ylim(-PAD2, W + 500)
    ax.set_aspect("equal")

    # Container outline (plan)
    ax.add_patch(Rectangle((0, 0), L, W, fc=GRID, ec=WHITE, lw=1.8, zorder=2))
    for x in np.arange(CONTAINER_FLAT_X % CONTAINER_CORR_PITCH, L, CONTAINER_CORR_PITCH):
        ax.plot([x, x], [0, W], color=STRUCT2, lw=0.4, alpha=0.3, zorder=3)

    ax.add_patch(Rectangle((0, -WALL_T), L, WALL_T, fc=STRUCT2, ec=WHITE, lw=1.5, zorder=4))
    ax.text(L/2, -WALL_T/2-100, "PINHOLE WALL",
            color=WHITE, fontsize=7, ha="center", va="center", **FONT, zorder=5)
    ax.add_patch(Rectangle((0, W), L, WALL_T, fc=STRUCT, ec=WHITE, lw=1.0, zorder=4))
    ax.text(L/2, W+WALL_T/2+75, "FAR WALL",
            color=DIM, fontsize=7, ha="center", va="center", **FONT, zorder=5)
    for xw in [(-WALL_T, -WALL_T, WALL_T, W+2*WALL_T), (L, -WALL_T, WALL_T, W+2*WALL_T)]:
        ax.add_patch(Rectangle((xw[0], xw[1]), xw[2], xw[3],
                               fc=STRUCT, ec=WHITE, lw=1.0, zorder=4))

    # Pinhole (centered at X=2399 on the film plane)
    ax.add_patch(Circle((PH_X_C, 0), 55, fc=PINHOLE, ec=WHITE, lw=1.5, zorder=6))
    ax.add_patch(Circle((PH_X_C, 0), 18, fc=BG, ec=WHITE, lw=1.0, zorder=7))

    # Rails (plan view — ceiling rails projected down)
    RAIL_W_P = 50
    for rx in [RAIL_X_L - RAIL_W_P//2, RAIL_X_R - RAIL_W_P//2]:
        ax.add_patch(Rectangle((rx, D_NEAR), RAIL_W_P, D_FAR-D_NEAR,
                               fc=RAIL, ec=WHITE, lw=0.9, zorder=5, alpha=0.8))
    ax.text(RAIL_X_L, D_NEAR+(D_FAR-D_NEAR)*0.75, "CEIL RAIL LEFT",
            color=BG, fontsize=5, ha="center", va="center", rotation=90,
            **FONT, zorder=7)
    ax.text(RAIL_X_R, D_NEAR+(D_FAR-D_NEAR)*0.25, "CEIL RAIL RIGHT",
            color=BG, fontsize=5, ha="center", va="center", rotation=90,
            **FONT, zorder=7)

    # Swing configs — Option A rigid AXIS swing about the plane centre. The edge
    # stays length FP_W and FORESHORTENS in X (corners move inboard of the fixed
    # rails); an X cross-slide bridges the W/2·(1−cos s) gap.
    swing_configs = [
        ("Flat  0°",  0.0,  C_FLAT, "-"),
        ("Swing 14°", 14.0, C_T2,   "-."),
        ("Swing 28°", 28.0, C_T3,   ":"),
    ]

    LBL_BG = dict(
        boxstyle="round,pad=0.3",
        facecolor="white",
        edgecolor="none",   # set to "#1A1A1A" for a visible border
        alpha=1.0,          # fully opaque so it masks what's under it
    )

    for i, (name, sdeg, col, ls) in enumerate(swing_configs):
        lw = 2.4 if i == 0 else 1.9
        alpha = 1.0 if i == 0 else 0.85
        zord = 8 + i
        (x_L, d_L), (x_R, d_R) = swing_edge(sdeg, D_CTR)

        # rigid foreshortened plane edge
        ax.plot([x_L, x_R], [d_L, d_R], color=col, lw=lw, ls=ls, alpha=alpha,
                zorder=zord+1, solid_capstyle="round")
        # carriages on the fixed rails + X cross-slide bridge to each corner
        for (rx, dc, xc) in [(RAIL_X_L, d_L, x_L), (RAIL_X_R, d_R, x_R)]:
            ax.add_patch(Rectangle((rx-40, dc-40), 80, 80, fc=col, ec=WHITE,
                                   lw=0.7, alpha=0.5, zorder=zord))
            if abs(rx - xc) > 8:
                ax.plot([rx, xc], [dc, dc], color=col, lw=1.4, alpha=0.6, zorder=zord)

        # swing angle arc at the plane centre
        if sdeg > 0:
            arc_r = 700 + (i - 1) * 320
            ax.add_patch(Arc((CX_PLANE, D_CTR), arc_r*2, arc_r*2, angle=0,
                             theta1=0, theta2=sdeg, color=col, lw=1.2,
                             alpha=0.8, zorder=zord))
            # between this pose's line and the previous one's, so the value never sits on a plane line
            ma = np.radians((sdeg + swing_configs[i - 1][1]) / 2)
            lbl_r = arc_r + 160
            ax.text(CX_PLANE + lbl_r*np.cos(ma), D_CTR + lbl_r*np.sin(ma),
                    f"{sdeg:.0f}°", color=col, fontsize=7, bbox = LBL_BG, ha="center",
                    va="center", **FONT, zorder=zord+2)
        ax.text(RAIL_X_R + 2 * RAIL_W_P, d_R, name, color=col, fontsize=6.5,
                ha="left", va="center", **FONT, zorder=zord+2, bbox = LBL_BG)

    draw_dim_h(ax, 0, L, W+180, f"INTERIOR LENGTH  {L}mm", color=DIM, fs=7, font=FONT)
    draw_dim_v(ax, L+230, 0, W, f"OPTICAL AXIS  {W}mm", color=DIM, fs=7, right=True, font=FONT)
    draw_dim_v(ax, RAIL_X_L - 120, D_NEAR, D_FAR,
               f"RAIL TRAVEL  {D_FAR-D_NEAR}mm", color=RAIL, fs=6.5, font=FONT)

    ax.text(L/2, W+600, "VIEW B — CEILING CROSS-SECTION  (SWING)",
            color=WHITE, fontsize=9, ha="center", fontweight="bold", **FONT)
    ax.text(L/2, W+375, "Section at ceiling height · horizontal bridge = X cross-slide (304 flat bar + UHMW pads; floats then lever-locks, absorbs swing foreshorten)\n· left/right slide-and-clamp as pairs (rigid single-axis swing)",
            color=DIM, fontsize=6.5, ha="center", **FONT)

    # Combined title
    fig.text(0.5, 0.98, "SHEET E3 — TILT ELEVATION (left)  &  SWING CROSS-SECTION (right)",
             color=WHITE, fontsize=11, ha="center", fontweight="bold", **FONT)

    # Title block (full-figure overlay for multi-subplot sheet)
    ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax_tb.axis("off")
    title_block(ax_tb, "SHEET E3 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Tilt elevation & Swing cross-section",
                scale_note="Proportional (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism")

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e3.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e3.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E5 — CORNER MECHANISM DETAIL  (slide-and-clamp + rod end)
# ═══════════════════════════════════════════════════════════════════════════════
# Consolidated from the retired generate_corner_detail.py. Color-coded corner views:
#   A   — corner assembly elevation (lower/floor corner; Yd × Z)
#   B   — rod-end pivot detail (6960T25)
#   A-A — captive-carriage section (U-profile polymer liner)
#   C   — swing slide face-on
# ═══════════════════════════════════════════════════════════════════════════════
def _rect(ax, x, y, w, h, fc, ec=OUT, lw=1.4, z=4, alpha=1.0):
    draw_rect(ax, x, y, w, h, fc=fc, color=ec, lw=lw, zorder=z)
    if alpha < 1.0:
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="none", alpha=alpha, zorder=z - 1))


def view_a(ax):
    """Corner assembly elevation — BOTTOM (weight) corner. Yd (horizontal) × Z (vertical), mm.
    The WEIGHT rail is at the TOP; the 4-wheel skate rides it and the whole stack HANGS DOWN to the
    film corner ~110 mm below (the film hangs BELOW the bottom rail — BUILD_BOT, matches the 3D). The
    film/ACM rises back up. Section A-A is cut through the bottom carriage."""
    ax.set_xlim(-60, 470); ax.set_ylim(110, 560); ax.set_aspect("equal"); ax.axis("off")

    # depth RAIL at the TOP — 3×1.5 6061 Al U-CHANNEL, web-vertical, runs in Yd (BEHIND the carriage plate)
    ax.add_patch(plt.Rectangle((-30, 232), 420, 76, fc=STRUCT2, ec=OUT, lw=1.0, zorder=3))   # 6061 Al depth rail — aluminum tint
    ax.plot([-30, 390], [237, 237], color=OUT, lw=0.8, zorder=4)                     # bottom flange (running surface)
    ax.plot([-30, 390], [303, 303], color=OUT, lw=0.8, zorder=4)                     # top flange
    for bx in (-20, 380):                                                            # zigzag break symbols (rail continues in Yd)
        zz = [(bx-5,234),(bx+4,252),(bx-4,270),(bx+4,288),(bx-5,306)]
        ax.plot([p[0] for p in zz],[p[1] for p in zz], color=OUT, lw=0.7, zorder=4)
    # ── WIDE carriage plate (red) — the MOVING part, drawn FULLY and IN FRONT: it extends UP over the skate, so
    #    the 4 wheels sit BEHIND it and are shown ghosted (dotted). The Z-slide (green) runs up its centre. ──
    _PLATE_Z0 = FP_RAIL_ZC_BOT + CARRIAGE_PLATE_TOP_Z - CARRIAGE_PLATE_H             # plate bottom edge (true Z, single source w/ the 3D)
    _keeper_z = FP_RAIL_ZC_BOT + SKATE_KEEPER_Z                                      # keeper axle row — under the top flange
    _load_z   = FP_RAIL_ZC_BOT + SKATE_LOAD_Z                                        # load axle row — on the bottom flange
    _rect(ax, 170 - CARRIAGE_PLATE_W / 2, _PLATE_Z0, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, C_CAR, z=5)   # carriage plate, centred on the skate (Yd 170)
    # ── carriage-plate HOLE PATTERN (located, ≥2×Ø edge distance) ─────────────────
    _ax_yd = (170 - SKATE_ROLLER_SP / 2, 170 + SKATE_ROLLER_SP / 2)                  # ±SKATE_ROLLER_SP/2
    _ax_z = (_load_z, _keeper_z)                                                     # load row / keeper row
    for _hz in _ax_z:
        for _hx in _ax_yd:
            ax.add_patch(plt.Circle((_hx, _hz), SKATE_AXLE_OD / 2, fc=BG, ec=C_PIN, lw=1.0, zorder=6))
            ax.plot([_hx - 8, _hx + 8], [_hz, _hz], color=C_PIN, lw=0.4, zorder=6)
            ax.plot([_hx, _hx], [_hz - 8, _hz + 8], color=C_PIN, lw=0.4, zorder=6)
    leader(ax, 204, _PLATE_Z0 + 120, 300, 340, "CARRIAGE PLATE 6061-T6 — the skate axles + J1 hang off it\n(hole pattern + dimensions: Sheet F3)",
           ha="left", fs=5.4, color=C_CAR, font=FONT, bbox=LBL_BG)
    _rect(ax, 161, 156, 18, 76, C_TILT, z=6); _hatch_xs(ax, 161, 156, 18, 76)        # Z (tilt) slide — centred, IN FRONT
    _rect(ax, 161, 156, 2.5, 76, C_POLY, z=7); _rect(ax, 176.5, 156, 2.5, 76, C_POLY, z=7)
    # RAIL BRAKE — 5128A63 hold-down toggle clamp in SIDE view (its datasheet side elevation), running ALONG the rail:
    # base on a 304 seat angle FP_RAIL_BRAKE_LEDGE_H over the top flange, M4 spindle (lengthened) down to the flange, handle toward the
    # pinhole. Positions from the 3D builder: spindle FP_RAIL_BRAKE_SPINDLE_DY past the skate center; base 0.75in back from the spindle;
    # seat angle per Sheet F3 View C.
    IN = 25.4
    _tf = 308                                                                         # top-flange top (rail band 232 + 76)
    _bb = _tf + FP_RAIL_BRAKE_LEDGE_H                                                 # seat-ledge top = clamp base underside
    _sx = 170 + FP_RAIL_BRAKE_SPINDLE_DY                                              # spindle Yd (skate center 170)
    _b1 = _sx - 0.75 * IN; _b0 = _b1 - 0.94 * IN                                      # base span
    _rect(ax, _b0 - 2, _tf - FP_BRAKE_SEAT_DROP, 0.94 * IN + 4, _bb - _tf + FP_BRAKE_SEAT_DROP, C_STEEL, z=7)   # seat angle (vertical leg face + ledge)
    for _sy in (_b0 - 2 + FP_BRAKE_SEAT_SCREW_END, _b1 + 2 - FP_BRAKE_SEAT_SCREW_END):
        draw_circle(ax, _sy, _tf - FP_BRAKE_SEAT_DROP + FP_BRAKE_SEAT_SCREW_UP, 2, color=OUT, fill=True, fc=C_PIN, lw=0.5, zorder=8)   # 2× M4 flat-head, seat leg → plate
    _rect(ax, _b0, _bb, 0.94 * IN, 0.06 * IN, C_CLAMP, z=8)                          # base plate
    ax.add_patch(Polygon([(_b0 + 2, _bb + 1.5), (_b1 - 2, _bb + 1.5), (_b1 - 5, _bb + 0.75 * IN), (_b0 + 5, _bb + 0.75 * IN)],
                         closed=True, fc=C_CLAMP, ec=OUT, lw=0.6, zorder=8))          # side bracket (pivots)
    _rect(ax, (_b0 + _b1) / 2, _bb + 13, _sx + 4 - (_b0 + _b1) / 2, 2.5, C_CLAMP, z=9)  # hold-down arm
    _rect(ax, _sx - 2, _tf + 4, 4, _bb + 0.87 * IN - _tf - 4, "#B8B8C0", z=9)        # M4 spindle (lengthened)
    for _nz in (_bb + 10.5, _bb + 15.5):
        _rect(ax, _sx - 3.5, _nz, 7, 2.5, C_STEEL, z=10)                             # spindle nuts either side of the arm
    _rect(ax, _sx - 4.5, _tf, 9, 4, "#2A2A2A", z=10)                                  # neoprene tip on the flange
    _hy0, _hy1 = (_b0 + _b1) / 2, _sx - 2.71 * IN + 4.7
    ax.add_patch(Polygon([(_hy0, _bb + 15), (_hy1, _bb + 22), (_hy1, _bb + 25.5), (_hy0, _bb + 19)],
                         closed=True, fc=C_CLAMP, ec=OUT, lw=0.6, zorder=9))         # handle (thrown = locked)
    # 4-wheel skate — GHOSTED (dotted), hidden behind the plate: 2 LOAD rollers + 2 KEEPER rollers + the axle.
    # Roller pitch driven from SKATE_ROLLER_SP (to scale, mm).
    _rc, _sp = 170, SKATE_ROLLER_SP
    for wx in (_rc - _sp / 2, _rc + _sp / 2):
        ax.add_patch(plt.Circle((wx, _load_z), SKATE_ROLLER_OD / 2, fc="none", ec=OUT, lw=0.7, ls=(0, (3, 2)), zorder=10))  # load roller
        ax.add_patch(plt.Circle((wx, _keeper_z), SKATE_KEEPER_OD / 2, fc="none", ec=OUT, lw=0.6, ls=(0, (3, 2)), zorder=10))  # keeper
    ax.plot([_rc - _sp / 2, _rc + _sp / 2], [_load_z, _load_z], color=OUT, lw=0.6, dashes=(3, 2), zorder=10)   # axle (ghost)
    for _gz in (FP_GUIDE_Z_BOT, FP_GUIDE_Z_TOP):                                     # guide rollers (vertical axis) between the roller pairs
        ax.add_patch(plt.Rectangle((_rc - FP_GUIDE_OD / 2, FP_RAIL_ZC_BOT + _gz - FP_GUIDE_W / 2), FP_GUIDE_OD, FP_GUIDE_W, fc="none", ec=C_GUIDE, lw=0.7, ls=(0, (2, 1.5)), zorder=10))
    draw_dim_h(ax, _rc - _sp / 2, _rc + _sp / 2, 356, f"{fmt_mm(SKATE_ROLLER_SP)} roller pitch", fs=5.2, color=DIM, above=True, font=FONT)
    # section A-A cut through the bottom carriage
    ax.plot([170, 170], [232, 250], color=OUT, lw=0.6, zorder=11)
    ax.plot([170, 170], [120, _PLATE_Z0], color=OUT, lw=0.6, zorder=11)
    ax.text(170, 254, "A", fontsize=6.5, ha="center", va="bottom", color=OUT, **FONT)
    ax.text(170, 116, "A", fontsize=6.5, ha="center", va="top", color=OUT, **FONT)
    # Rod end, X way + carriages and the frame corner sit FP_FRAME_SIDE_CLR inboard of this cut (Sheet E6); only the
    # ACM edge is shown, ghosted, behind them.
    ax.add_patch(plt.Rectangle((178, 160 + FP_FRAME_BOT_RAISE), 6, 380 - FP_FRAME_BOT_RAISE, fc=C_PANEL, ec="none", alpha=0.16, zorder=1))  # ACM rises UP
    ax.plot([176,186,176,186,176],[455,461,467,473,479], color=OUT, lw=0.6, zorder=6)  # break on the ACM

    # ── dimensions ──
    draw_dim_v(ax, -46, 232, 308, f"{fmt_mm(FP_RAIL_WEB)}\nweb", fs=5.0, color=DIM, font=FONT)                                       # depth-rail web
    draw_dim_v(ax, 108, 160 + FP_FRAME_BOT_RAISE, 270, f"{270 - 160 - FP_FRAME_BOT_RAISE}mm\nfilm bottom\nvs rail\ncentre", fs=5.4, color=DIM, font=FONT)

    # ── leaders ──
    leader(ax, 60, 270, -30, 370, "DEPTH RAIL (Y) — 3×1.5 6061 Al U-channel, web-vertical,\nruns in Yd; the traverse (~2.4 m floor rail)", ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, 190 + 2, 253, 232, 262, f"4-wheel acetal skate — Ø{fmt_stock(SKATE_ROLLER_OD)} LOAD rollers on\nthe bottom flange + Ø{fmt_stock(SKATE_KEEPER_OD)} KEEPER rollers under\nthe top flange (captive) + 2 GUIDE rollers\nbetween them (dashed boxes, F3 Detail G)", ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, 210, 210, 232, 210, "wide carriage plate (red) — hangs from the skate axles", ha="left", fs=5.8, color=C_CAR, font=FONT, bbox=LBL_BG)
    leader(ax, _hy1 + 6, _bb + 23, 210, 420, "RAIL BRAKE (BL, BR) — 5128A63 hold-down toggle clamp along the rail:\nbase on a 304 seat angle, M4 spindle lengthened to the top flange,\nhandle toward the pinhole (end view: Section A-A)",
           ha="left", fs=5.4, color=C_CLAMP, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    leader(ax, 170, 200, 232, 186, f"Z (TILT) way {XSLIDE_Z_BAR_LEN}mm — 304 flat bar on a J1 spacer, in front of the plate (green)", ha="left", fs=5.8, color=C_TILT, font=FONT, bbox=LBL_BG)
    ax.text(232, 140, f"Rod end, X (swing) way + both carriages and the frame corner are\n{FP_FRAME_SIDE_CLR}mm INBOARD of this cut, outside the frame sweep — Sheet E6", ha="left", va="center", fontsize=5.8, color=OUT, **FONT)
    leader(ax, 181, 300, 232, 375, "2x2 6061 Al frame angle + ACM/muslin — rises UP (the rigid plane)", ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)

    ax.text(-25, 522, "GUIDE (TOP) CORNER — the mirror: the SAME web-vertical rail + captured skate. The\n"
            "KEEPER (capture) rollers react the plane's tip-force at the top instead of the load\n"
            "rollers taking gravity here — no separate mechanism; same cross-slides, rod end, and\n"
            "plate. Only the load direction differs (all four corners share the part set).",
            fontsize=5.6, color=OUT, ha="left", va="top", **FONT, bbox=LBL_BG)
    ax.text(-40, 558, "A — CORNER ASSEMBLY ELEVATION  (BOTTOM / weight corner; Yd × Z — carriage plate hangs below the rail, matches the 3D)",
            fontsize=7.6, fontweight="bold", color=OUT, ha="left", va="top", **FONT)


def view_b(ax):
    """B — HOW THE CORNER PIVOTS: a super-swivel rod end. The bolt through the ball lies on the TILT axis (turns freely);
    the ball's ±32.5° cone takes swing; + the rail-depth combined limit (generated)."""
    import film_plane_poses as fpp
    ax.set_xlim(0, 200); ax.set_ylim(-10, 150); ax.set_aspect("equal"); ax.axis("off")
    cx, cy = 66, 64
    ax.plot([4, 132], [cy, cy], color="#2060A0", lw=0.6, dashes=(8, 3, 2, 3), zorder=2)
    # clevis U (frame side) — legs either side of the ball, base on the gusset (left)
    _rect(ax, 30, cy - 26, 5, 52, C_STEEL); _rect(ax, 35, cy - 26, 42, 5, C_STEEL); _rect(ax, 35, cy + 21, 42, 5, C_STEEL)
    # ball (Ø28.6) + housing (eye Ø38.1, edge-on) + shank → hanger (right)
    ax.add_patch(Circle((cx, cy), 14.3, fc="#D0D0D8", ec=OUT, lw=1.0, zorder=6))
    _rect(ax, cx - 5.75, cy - 19, 11.5, 38, "#9A9AA2", z=5)
    _rect(ax, cx + 5.75, cy - 6.35, 54, 12.7, "#9A9AA2", z=5)
    _rect(ax, 126, cy - 22, 6, 44, C_STEEL)
    ax.plot([cx, cx], [cy - 32, cy + 32], color=C_PIN, lw=2.6, zorder=7)          # the BOLT (seen from above → a line across the U)
    ax.add_patch(Arc((cx, cy), 46, 46, theta1=150, theta2=210, color=C_TILT, lw=1.4, zorder=8))
    ax.add_patch(Arc((cx, cy), 30, 30, theta1=20, theta2=75, color=C_SWING, lw=1.4, zorder=8))
    leader(ax, cx, cy + 32, 4, cy + 70, "BOLT = TILT axis (turns freely)", ha="left", fs=5.6, color=C_TILT, font=FONT, bbox=LBL_BG)
    leader(ax, cx + 12, cy + 12, 74, cy + 52, f"SWING: ball tips\n±{FP_ROD_END_SWIVEL / 2:g}° in its housing", ha="left", fs=5.6, color=C_SWING, font=FONT, bbox=LBL_BG)
    leader(ax, 32, cy - 24, 2, cy - 46, "clevis U (2×2 304 tube) on the corner gusset\n→ turns WITH the frame", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, 128, cy - 20, 100, cy - 46, "hanger (X carriage)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    ax.text(2, cy - 62, "plan view at a corner · rod end McMaster 6960T25 (+ boot 2435N203)", fontsize=5.0, color=DIM, ha="left", **FONT)
    # combined limit — generated from the rail-depth check (film_plane_poses)
    tx = 140
    ax.text(tx, 128, "COMBINED LIMIT\n(rails alone)", fontsize=5.8, fontweight="bold", color=OUT, ha="left", va="top", **FONT)
    ax.text(tx, 106, "tilt   max swing", fontsize=5.4, fontweight="bold", color=OUT, ha="left", va="top", **FONT)
    ry = 98
    for t in fpp.LIMIT_TILTS:
        ax.text(tx, ry, f"{t:>3g}°   {fpp.max_swing_at(t):g}°", fontsize=5.4, color=DIM, ha="left", va="top", **FONT)
        ry -= 8
    ax.text(tx, ry - 2, f"ball cone never\nbinds (swing ≤\n{fpp.max_swing_at(0):g}° of ±{FP_ROD_END_SWIVEL / 2:g}°)\nless with the right\nside toward the\npinhole: report §5", fontsize=5.0, color=DIM, ha="left", va="top", **FONT)
    ax.text(0, 146, "B — HOW THE CORNER PIVOTS  (bolt = tilt · ball cone = swing)",
            fontsize=8, fontweight="bold", color=OUT, ha="left", va="top", **FONT)


def _uchannel(ax, xw, zb, W, D, T, WT, cin=1, fc=None, hatch=False, z=6, lw=0.9):
    """The extruded U-channel as ONE section outline (it is one formed piece): web at xw (outboard), flanges T thick
    projecting `cin` W wide, total depth D from zb."""
    xi = xw + cin * WT
    xo = xw + cin * W
    pts = [(xw, zb), (xo, zb), (xo, zb + T), (xi, zb + T), (xi, zb + D - T), (xo, zb + D - T), (xo, zb + D), (xw, zb + D)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc or STRUCT2, ec=OUT, lw=lw, zorder=z))
    if hatch:
        ax.add_patch(Polygon(pts, closed=True, fc="none", ec="#9DB4CC", lw=0.0, hatch="///", zorder=z + 0.1))
        ax.add_patch(Polygon(pts, closed=True, fc="none", ec=OUT, lw=lw, zorder=z + 0.2))


def _uchan_hatch(ax, x, y, w, h, z=6):
    _rect(ax, x, y, w, h, STRUCT2, z=z)                                  # 6061 Al U-channel — aluminum tint (not steel grey)
    hatch_rect(ax, x, y, w, h, color="#9DB4CC", hatch="///", lw=0.0)


def section_aa(ax, top=False):
    """SECTION A-A — cut ACROSS the BOTTOM (weight) depth rail (channel runs into the page). The 3×1.5 6061
    U-channel is stood WEB-VERTICAL: web = OUTBOARD back (splice/mount face), flanges project INBOARD as the
    roller channel. A Ø32 acetal LOAD roller is gravity-seated on the BOTTOM flange (this rail carries the
    plane's weight in every tilt/swing pose). A smaller KEEPER roller runs just under the TOP flange —
    anti-lift capture for transport shock / load reversal — and a screwed-on ¼in square 6061 LIP bar at the bottom
    flange's toe stops the skate walking off in X (the plain channel has nothing facing back toward the web). Ø10 axles cantilever INBOARD to the
    carriage plate only (never cross the web); each is held by an M6 flat-head flush in the plate, washer + circlip on the free end."""
    ax.set_xlim(-26, 118); ax.set_ylim(-60 if top else -54, 142); ax.set_aspect("equal"); ax.axis("off")
    # ── U-channel, web-vertical (outboard web at left; flanges project inboard/right) ──
    T = FP_RAIL_WALL_T
    zl, zk = FP_RAIL_WEB / 2 + SKATE_LOAD_Z, FP_RAIL_WEB / 2 + SKATE_KEEPER_Z      # load / keeper axle rows above the rail bottom
    rl, rk = SKATE_ROLLER_OD / 2, SKATE_KEEPER_OD / 2
    ptop = FP_RAIL_WEB / 2 + CARRIAGE_PLATE_TOP_Z                                  # carriage-plate top
    pt = FP_RAIL_WEB + FP_RAIL_BRAKE_LEDGE_H                                       # brake seat-ledge top
    _uchannel(ax, 0, 0, 43, FP_RAIL_WEB, T, 5, hatch=True)   # ONE extruded section: web = outboard back (76 tall), bottom + top flanges inboard
    lx0 = 43 - FP_LIP_BAR                  # rail LIP: ¼in square 6061 bar at the bottom-flange toe (F2 Detail L)
    _uchan_hatch(ax, lx0, T, FP_LIP_BAR, FP_LIP_BAR)
    lsx = lx0 + FP_LIP_BAR / 2               # M3 flat-head up from below, head flush in the flange underside
    ax.add_patch(Polygon([(lsx - 3, 0), (lsx + 3, 0), (lsx + 1.5, 1.5), (lsx + 1.5, FP_LIP_SCREW_L), (lsx - 1.5, FP_LIP_SCREW_L), (lsx - 1.5, 1.5)],
                         closed=True, fc=C_PIN, ec=OUT, lw=0.5, zorder=8))
    tl0 = FP_RAIL_WEB - T - FP_LIP_BAR                                              # TOP lip hangs under the top flange; M3 down from the top
    _uchan_hatch(ax, lx0, tl0, FP_LIP_BAR, FP_LIP_BAR)
    ax.add_patch(Polygon([(lsx - 3, FP_RAIL_WEB), (lsx + 3, FP_RAIL_WEB), (lsx + 1.5, FP_RAIL_WEB - 1.5), (lsx + 1.5, FP_RAIL_WEB - FP_LIP_SCREW_L),
                          (lsx - 1.5, FP_RAIL_WEB - FP_LIP_SCREW_L), (lsx - 1.5, FP_RAIL_WEB - 1.5)], closed=True, fc=C_PIN, ec=OUT, lw=0.5, zorder=8))
    # GUIDE ROLLERS (6001-2RS, vertical axis) + their C bracket — at the skate centre, between the roller pairs (dashed here)
    gz_b, gz_t = T + FP_GUIDE_BOT_GAP, FP_RAIL_WEB - T - FP_GUIDE_TOP_GAP - FP_GUIDE_W
    gx0, gx1 = 5 + 0.3, lx0 - 0.3
    gxc = (gx0 + gx1) / 2
    for gz in (gz_b, gz_t):
        ax.add_patch(Rectangle((gx0, gz), gx1 - gx0, FP_GUIDE_W, fc="#E4E4EA", ec=C_GUIDE, lw=0.9, ls=(0, (3, 1.5)), zorder=11))
        ax.plot([gxc, gxc], [gz - 2, gz + FP_GUIDE_W + 2], color=C_GUIDE, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=11)
    ab0, at1 = gz_b + FP_GUIDE_W + FP_GUIDE_SHIM_T, gz_t - FP_GUIDE_SHIM_T                 # bottom-arm underside / top-arm top
    A_ = FP_GUIDE_ARM_T
    PF = 50                                                                          # plate rail-side face (this schematic view)
    ax.add_patch(Polygon([(PF, ab0), (gxc - 8, ab0), (gxc - 8, ab0 + A_), (PF - 4, ab0 + A_), (PF - 4, at1 - A_), (gxc - 8, at1 - A_), (gxc - 8, at1), (PF, at1)],
                         closed=True, fc="none", ec=C_GUIDE, lw=0.9, ls=(0, (3, 1.5)), zorder=11))
    # ── Ø32 acetal LOAD roller, gravity-seated on the bottom flange (edge-on: axis = X, in-plane). WIDE
    #    FACE: nearly spans the flat running surface (web → lip = 34mm), ~4mm clearance to web + lip so it
    #    can't wander in X yet still rolls free. ──
    _rect(ax, 9, zl - rl, 26, 2 * rl, C_ACET, z=7)                                  # Ø32 LOAD roller (rim, cut) — wide face
    _rect(ax, 9, zl - 5, 41, 10, C_STEEL, z=8)                                      # Ø10 axle/shaft — cantilevered from the carriage THROUGH the wheel; free end flush with the wheel face (~4mm off the web)
    draw_circle(ax, 22, zl, 3.2, color=OUT, fill=True, fc="#9AA0A8", lw=0.5, zorder=9)  # hub at the wheel centre (shaft goes through)
    for gx0, gx1 in ((5, 9), (35, lx0)):                                            # running clearance, web + lip
        dim_arrows(ax, (gx0, 10), (gx1, 10), color=DIM, lw=0.5)
    # ── KEEPER roller, just under the top flange (anti-lift), on its own stub axle ──
    _rect(ax, 11, zk - rk, 13, 2 * rk, C_ACET, z=7)                                 # keeper roller (rim, cut)
    _rect(ax, 8, zk - 4, 42, 8, C_STEEL, z=8)                                       # keeper stub axle — THROUGH the wheel to the carriage
    draw_circle(ax, 17, zk, 2.6, color=OUT, fill=True, fc="#9AA0A8", lw=0.5, zorder=9)  # hub at the keeper centre
    # ── carriage plate (inboard, close to the channel opening) — the MOVING part; both axles land on it ──
    _rect(ax, 50, -46 if top else -2, 14, ptop + (46 if top else 2), C_CAR, z=6)   # top corner: the plate grows DOWN into the film
    for az in (zl, zk):                                                            # M6 flat-head, countersunk FLUSH in the outer face → tapped axle
        ax.add_patch(Polygon([(64, az - 4.5), (59, az - 1.8), (50, az - 1.8), (50, az + 1.8), (59, az + 1.8), (64, az + 4.5)],
                             closed=True, fc=C_PIN, ec=OUT, lw=0.6, zorder=9))
    for ax0, az in ((9, zl), (8, zk)):                                             # washer + DIN 471 circlip on the free end
        _rect(ax, ax0 - 2.5, az - 6, 2.5, 12, OUT, z=9)
    # ── the stack inboard: green Z slide begins on the plate ──
    _rect(ax, 64, -40 if top else 10, 12, 46, C_TILT, z=5)
    ax.annotate("", xy=(108, -17 if top else 33), xytext=(76, -17 if top else 33), arrowprops=dict(arrowstyle="->", color=DIM, lw=1.0))
    if top:
        # ── TR RAIL-BRAKE — 50mm to the ceiling: a star knob (2907T56) on a 6mm tapped 304 ledge; disc springs under it
        #    limit the UHMW pad to ≈200 N on the top flange (the keeper roller under the flange reacts it). ──
        tf, pf = FP_RAIL_WEB, 50                                                          # top-flange top / plate rail-side face (this view)
        sx = pf - FP_TR_BRAKE_STUD_X                                                      # stud axis
        stop = tf + FP_TR_BRAKE_STACK_H
        lt = stop + FP_TR_BRAKE_STUD
        lb = lt - FP_TR_BRAKE_LEDGE_T
        ro, rb, rs = FP_TR_BRAKE_CUP_OD / 2, FP_TR_BRAKE_CUP_BORE / 2, FP_TR_BRAKE_SPRING_OD / 2
        lx, l0 = sx - FP_TR_BRAKE_LEDGE_OVER, tf - FP_BRAKE_SEAT_DROP
        ax.add_patch(Polygon([(pf, lt), (lx, lt), (lx, lb), (pf - FP_TR_BRAKE_LEG_T, lb), (pf - FP_TR_BRAKE_LEG_T, l0), (pf, l0)],
                             closed=True, fc=C_STEEL, ec=OUT, lw=0.6, zorder=8))
        cz0 = tf + FP_TR_BRAKE_CUP_GAP
        for cx0 in (sx - ro, sx + rb):
            _rect(ax, cx0, cz0, ro - rb, lb - cz0, C_STEEL, z=9)                           # spring cup wall (cut)
        _rect(ax, sx - rs, tf, 2 * rs, XSLIDE_UHMW_T, C_POLY, z=10)                        # UHMW pad
        _rect(ax, sx - rs, tf + XSLIDE_UHMW_T, 2 * rs, FP_TR_BRAKE_DISC_T, C_STEEL, z=10)  # pressure disc
        _rect(ax, sx - rs, tf + FP_TR_BRAKE_PAD_H, 2 * rs, FP_TR_BRAKE_SPRING_H, "#6A6A72", z=10)   # 2 disc springs in series
        _rect(ax, sx - rs, stop - FP_TR_BRAKE_DISC_T, 2 * rs, FP_TR_BRAKE_DISC_T, C_STEEL, z=10)    # thrust disc
        _rect(ax, sx - 3, stop, 6, FP_TR_BRAKE_STUD, "#B8B8C0", z=10)                      # M6 stud
        _rect(ax, sx - 7, lt, 14, FP_TR_BRAKE_KNOB_H / 2, "#2A2A2A", z=10)                 # knob hub (bottoms on the ledge = the force stop)
        _rect(ax, sx - FP_TR_BRAKE_KNOB_D / 2, lt + FP_TR_BRAKE_KNOB_H / 2, FP_TR_BRAKE_KNOB_D, FP_TR_BRAKE_KNOB_H / 2, "#2A2A2A", z=10)
        ax.plot([-26, 118], [126, 126], color=OUT, lw=1.4); ax.text(116, 127.5, "CEILING", fontsize=4.8, ha="right", color=OUT, **FONT)
        leader(ax, sx + FP_TR_BRAKE_KNOB_D / 2, lt + FP_TR_BRAKE_KNOB_H * 3 / 4, 66, 106, f"TR brake: star knob 2907T56 on a {fmt_mm(FP_TR_BRAKE_LEDGE_T)} tapped ledge;\n2 disc springs hold the pad at {FP_TR_BRAKE_FORCE} N (F3 View C)", ha="left", fs=4.9, color=C_CLAMP, font=FONT, bbox=LBL_BG)
    else:
        # ── TOGGLE RAIL-BRAKE (5128A63, to its drawing) — runs ALONG the rail (seen end-on here), base on a 304 seat
        #    angle off the plate's outboard face, ledge FP_RAIL_BRAKE_LEDGE_H over the top flange; the lengthened M4 spindle's
        #    neoprene tip presses DOWN on the flange while the Ø32 load rollers on the bottom flange react it. ──
        _le = 50 - FP_BRAKE_SEAT_LEG                                       # ledge outboard edge (1½in leg uncut)
        ax.add_patch(Polygon([(50, pt), (_le, pt), (_le, pt - 3), (47, pt - 3), (47, 73), (50, 73)], closed=True,
                             fc=C_STEEL, ec=OUT, lw=0.6, zorder=8))         # seat angle (ONE bent piece)
        _rect(ax, 18, pt, 24, 1.5, C_CLAMP, z=9)                            # clamp base
        for bx in (22.5, 36):
            _rect(ax, bx, pt + 1.5, 1.5, 17.5, C_CLAMP, z=9)                # side brackets
        _rect(ax, 28, 80, 4, pt + 22 - 80, "#B8B8C0", z=10)                 # M4 spindle (lengthened)
        for nz in (pt + 10.5, pt + 15.5):
            _rect(ax, 26.5, nz, 7, 2.5, C_STEEL, z=11)                      # spindle nuts either side of the arm
        _rect(ax, 27, pt + 13, 6, 2.5, C_CLAMP, z=12)                       # strap arm (end-on)
        _rect(ax, 25.5, 76, 9, 4, "#2A2A2A", z=10)                          # neoprene tip on the flange
        ax.annotate("", xy=(38, 76), xytext=(38, 84), arrowprops=dict(arrowstyle="->", color=C_CAR, lw=1.3, zorder=11))
        leader(ax, 37, pt + 14, 66, 98, "toggle-clamp brake 5128A63 (end view) — along the\nrail, on a 304 seat angle; M4 spindle lengthened",
               ha="left", fs=4.9, color=C_CLAMP, font=FONT, bbox=LBL_BG)
    # seating + lift arrows
    if not top:
        ax.annotate("", xy=(17, zl + rl + 1.5), xytext=(17, zk - rk - 1.5), arrowprops=dict(arrowstyle="->", color=OUT, lw=1.4))
        ax.text(20, (zl + rl + zk - rk) / 2, "WEIGHT", fontsize=5.4, ha="left", va="center", color=OUT, **FONT, bbox=LBL_BG, zorder=12)
    # dims
    draw_dim_v(ax, -14, 0, FP_RAIL_WEB, f"{FP_RAIL_WEB}mm\n(3\")", fs=5.4, color=DIM, font=FONT)
    if not top:
        draw_dim_h(ax, 5, 43, -10, fmt_mm(FP_RAIL_FLANGE), fs=5.4, color=DIM, above=False, font=FONT)
    # leaders
    if not top:
        leader(ax, 2, 70, -35, 85, "WEB (outboard,\nsplice face)", ha="left", fs=5.0, color=OUT, font=FONT)
    if not top:
        leader(ax, 11, 6, -35, -28, f"Ø{fmt_stock(SKATE_ROLLER_OD)} LOAD roller on\n{fmt_dia(SKATE_AXLE_OD)} axle — wide face,\n{fmt_mm(SKATE_WEB_CLR)} to web, {fmt_mm(SKATE_LIP_CLR)} to lip", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
    if not top:
        leader(ax, 23, zk + 1, 80, 74, f"KEEPER roller Ø{fmt_stock(SKATE_KEEPER_OD)} — runs {fmt_mm(SKATE_KEEPER_CLR)} under\nthe top flange = uplift\nbackstop (the top guide\nmeets the flange first)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
    if not top:
        leader(ax, lx0 + FP_LIP_BAR / 2, T + FP_LIP_BAR - 1, 80, 5, f"LIPS — {fmt_in(FP_LIP_BAR)} sq 6061 bar at each\nflange toe (F2 Detail L); the guides\nrun between them and the web", ha="left", fs=5.0, color=C_TILT, font=FONT, lbl_bg=True)
        leader(ax, gxc, gz_b + FP_GUIDE_W / 2, -35, -45, f"GUIDE ROLLERS 6001-2RS ×2 (dashed: at the skate centre,\nbetween the roller pairs) — bottom on the web, top on the\ntop lip: they carry the roll couple (F3 Detail G)", ha="left", fs=5.0, color=C_GUIDE, font=FONT, bbox=LBL_BG, relpos=(0.6, 1))
    if not top:
        leader(ax, 57, 2, 80, -12, "M6 flat-head FLUSH in the plate → tapped axle;\nwasher + circlip on the free end (F3)", ha="left", fs=5.0, color=OUT, font=FONT, lbl_bg=True, relpos=(0, 0.5))
    leader(ax, 104, -17 if top else 33, 96, 0 if top else 50, "→ cross-slide stack (Z/X)\n→ rod end → film corner", ha="left", fs=5.0, color=DIM, font=FONT, lbl_bg=True)
    ax.text(-26, 142, "SECTION B-B — TOP carriage (TR knob brake; TL none)" if top else "SECTION A-A — BOTTOM (weight) carriage",
            fontsize=6.8, fontweight="bold", color=OUT, ha="left", va="top", **FONT)
    ax.text(-26, 135, "as A-A; the carriage plate grows DOWN" if top else "web-vertical channel",
            fontsize=5.0 if top else 5.4, color=DIM, ha="left", va="top", **FONT)


def view_c(ax):
    """C — CROSS-SLIDE SECTION (Z tilt / X swing): a 304 flat bar captured by a 304 carriage on
    UHMW pads; an adjustable brass gib sets the drag that HOLDS the gravity-loaded vertical (Z)
    axis, yet still hand-slides. The X (swing) cross-slide is the same part, gravity-neutral."""
    C_WAY = "#8E949C"
    ax.set_xlim(-40, 150); ax.set_ylim(-24, 64); ax.set_aspect("equal"); ax.axis("off")
    # 304 carriage — inverted-U wrapping the bar (hatched = cut solid) + bottom plate
    for (x, y, w, h) in [(10, 27, 52, 7), (10, 2, 52, 4), (10, 6, 4, 21), (58, 6, 4, 21)]:
        _rect(ax, x, y, w, h, C_STEEL, z=5)
        hatch_rect(ax, x, y, w, h, color="#8A93A0", hatch="///", lw=0.0)
    # 304 flat-bar way (the Z-tilt / X-swing accommodation bar), captured in the middle
    _rect(ax, 14, 16, 44, 8, C_WAY, z=6)
    hatch_rect(ax, 14, 16, 44, 8, color="#6E747C", hatch="\\\\\\", lw=0.0)
    # UHMW pads on both faces
    _rect(ax, 16, 24, 40, 3, C_POLY, z=7)
    _rect(ax, 16, 13, 40, 3, C_POLY, z=7)
    # adjustable brass gib + its set screw
    _rect(ax, 14, 8.5, 44, 4, C_STEEL, z=6)
    hatch_rect(ax, 14, 8.5, 44, 4, color="#8A93A0", hatch="///", lw=0.0)
    # M6 SET SCREW — headless, threaded THROUGH the bottom plate so it turns from OUTSIDE via its hex socket;
    # the flat tip bears UP on the brass gib.
    gx, gib_z = 36, 8.5
    _rect(ax, gx - 3, gib_z - FP_GIB_SCREW_L, 6, FP_GIB_SCREW_L, C_PIN, z=8)
    for k in range(1, FP_GIB_SCREW_L):
        ax.plot([gx - 3, gx + 3], [gib_z - k] * 2, color=OUT, lw=0.4, zorder=9)              # thread crests full length — NO head
    leader(ax, 44, 20, 68, 48, f"304 flat-bar WAY {fmt_in(XSLIDE_BAR_T)} × {fmt_in(XSLIDE_BAR_W)} ({fmt_num(XSLIDE_BAR_T)} × {fmt_mm(XSLIDE_BAR_W)})\n— Z tilt / X swing (true section + dims: Sheet F4)",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, 30, 25.5, 22, 38, f"UHMW pad {fmt_mm(XSLIDE_UHMW_T)} — self-lube, DRY (both faces)",
           ha="left", fs=5.8, color="#8A6A2A", font=FONT, bbox=LBL_BG)
    leader(ax, 12, 32, 0, 45, "304 carriage — the MOVING part",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, gx, gib_z - FP_GIB_SCREW_L, 0, -18, f"adjustable brass GIB + {FP_GIB_SCREW_N}× M6×{FP_GIB_SCREW_L} flat-tip SET screws — headless, hex-socket, threaded THROUGH the\nbottom plate (turns from OUTSIDE); sets the drag that HOLDS the gravity Z axis, yet still hand-slides",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    ax.text(-40, 64, "C — CROSS-SLIDE SECTION  (Z tilt / X swing): UHMW pad on 304 flat bar; the gib holds the vertical axis",
            fontsize=7.0, fontweight="bold", color=OUT, ha="left", va="top", **FONT)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E4 — MOVEMENT SPECIFICATION TABLE & BOM (Option A — rigid plane)
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_e4():
    fig, ax = plt.subplots(figsize=(16, 13))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    ax.text(0.5, 0.968, "SHEET E4 — MOVEMENT SPECIFICATION",
            transform=ax.transAxes, color=WHITE, fontsize=13, ha="center",
            fontweight="bold", **FONT)
    ax.text(0.5, 0.948, f"TBS-001  ·  MOVEABLE FILM PLANE  ·  RAILS: X={RAIL_X_L}–{RAIL_X_R}mm  SPAN={RAIL_X_R-RAIL_X_L}mm  MAX SWING={MAX_SWING_DEG:.1f}deg",
            transform=ax.transAxes, color=DIM, fontsize=8.5, ha="center", **FONT)

    # row_h=0.022 fits 31 rows across 3 tables in the available page height.
    # At figsize height 13in: row height = 0.022×13×72 ≈ 20.6pt — comfortable for 7pt font.
    def draw_table(ax, x0, y0, headers, rows, col_widths, row_h=0.022,
                   hdr_col=STRUCT2, row_cols=(GRID, BG)):
        total_w = sum(col_widths)
        xc = x0
        ax.add_patch(Rectangle((x0, y0), total_w, row_h*1.2,
                               transform=ax.transAxes,
                               fc=hdr_col, ec=WHITE, lw=0.8, zorder=3, clip_on=False))
        for h, cw in zip(headers, col_widths):
            ax.text(xc+cw/2, y0+row_h*0.6, h,
                    transform=ax.transAxes, color=WHITE, fontsize=7.2,
                    ha="center", va="center", fontweight="bold", **FONT)
            xc += cw
        for ri, row in enumerate(rows):
            ry = y0 - (ri+1)*row_h
            fc = row_cols[ri % 2]
            ax.add_patch(Rectangle((x0, ry), total_w, row_h,
                                   transform=ax.transAxes,
                                   fc=fc, ec=GRID, lw=0.5, zorder=2, clip_on=False))
            xc = x0
            for cell, cw in zip(row, col_widths):
                col_text = WHITE if ri == 0 else ANNO
                ax.text(xc+cw/2, ry+row_h*0.5, str(cell),
                        transform=ax.transAxes, color=col_text, fontsize=6.8,
                        ha="center", va="center", **FONT)
                xc += cw

    # ── Table 1: Axis movement summary ────────────────────────────────────────
    # label sits 0.012 above header top: label_y = y0 + row_h*1.2 + 0.012
    # y0=0.895 → header top=0.895+0.026=0.921 → label at 0.933
    ax.text(0.05, 0.933, "TABLE 1 — MOVEMENT AXES",
            transform=ax.transAxes, color=DIM, fontsize=8, fontweight="bold", **FONT)

    axes_headers = ["AXIS", "DESCRIPTION", "CORNERS\nCONTROLLED", "MAX TRAVEL", "ACTUATOR", "LOCK"]
    _tmax = rigid_corners3d(MAX_TILT_DEG, 0.0, D_CTR)
    _smax = rigid_corners3d(0.0, MAX_SWING_DEG, D_CTR)
    axes_rows = [
        ["TILT (top)",    "Both top corners move equally",      "TL + TR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "TR knob brake"],
        ["TILT (bottom)", "Both bottom corners move equally",   "BL + BR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "2 toggle brakes"],
        ["SWING (left)",  "Both left corners move equally",     "TL + BL together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "BL toggle brake"],
        ["SWING (right)", "Both right corners move equally",    "TR + BR together", f"{FP_Y_MIN}–{FP_Y}mm", "2× depth slide — push both", "TR knob + BR toggle"],
        ["COMBINED",      "Limited tilt+swing — rigid, stays FLAT", "TL, TR, BL, BR", f"{FP_Y_MIN}–{FP_Y}mm", "4 depth slides, coordinated","3 rail brakes (BL, BR, TR)"],
        ["BACK FOCUS",    "All 4 corners together",             "All",              f"{FP_Y_MIN}–{FP_Y}mm","All 4 depth slides together", "3 brakes + 3 levers"],
        ["MAX TILT",      f"Top≈{round(_tmax['TL'][1])}mm, Bot≈{round(_tmax['BL'][1])}mm (axis tilt)",  "TL=TR, BL=BR",     f"{MAX_TILT_DEG:.0f}deg (Z-slide-lim.)",  "Top+top / Bot+bot",        "3 brakes + 3 levers"],
        ["MAX SWING",     f"Left≈{round(_smax['TL'][1])}mm, Right≈{round(_smax['TR'][1])}mm (axis swing)","TL=BL, TR=BR",    f"{MAX_SWING_DEG:.0f}deg (rail-lim.)", "Left+left / Right+right",  "3 brakes + 3 levers"],
    ]
    # y0=0.895; header top=0.895+0.026=0.921; bottom=0.895-8×0.022=0.719
    draw_table(ax, 0.05, 0.895, axes_headers, axes_rows,
               [0.12, 0.22, 0.15, 0.10, 0.22, 0.14])

    # ── Table 2: Config specs ─────────────────────────────────────────────────
    # T1 bottom=0.719; gap=0.025; label=0.694; y0=0.656; bottom=0.656-8×0.022=0.480
    ax.text(0.05, 0.694, "TABLE 2 — EXAMPLE TILT/SWING CONFIGURATION SPECS",
            transform=ax.transAxes, color=DIM, fontsize=8, fontweight="bold", **FONT)

    # Option A (rigid axis tilt/swing about the mid-rail centre). Corner depths are
    # DERIVED from the rotation; the plane stays a flat fixed-size rectangle, so no
    # compound TWIST and no growth. Combined tilt+swing is limited (corners on rails).
    config_defs = [
        ("Flat",            0.0,  0.0,  "Reference (flat, fixed size)"),
        ("Tilt mild",      11.0,  0.0,  "subtle keystone"),
        ("Tilt strong",    30.0,  0.0,  "strong keystone"),
        ("Tilt max",       40.0,  0.0,  "max tilt (cross-slide-Z limited)"),
        ("Swing mild",      0.0, 11.0,  "diagonal slant"),
        ("Swing strong",    0.0, 22.0,  "strong left-right skew"),
        ("Swing max",       0.0, 28.0,  "max swing (rail-depth limited)"),
        ("Tilt+Swing",     14.0, 10.0,  "limited combined — rigid, stays flat"),
    ]

    cfg_headers = ["CONFIG", "TL mm", "TR mm", "BL mm", "BR mm",
                   "TILT ANG.", "SWING ANG.", "PRINCIPAL EFFECT"]
    cfg_rows = []
    for (name, tdeg, sdeg, effect) in config_defs:
        C = rigid_corners3d(tdeg, sdeg, D_CTR)
        d = {k: round(C[k][1]) for k in ("TL", "TR", "BL", "BR")}
        cfg_rows.append([name, d["TL"], d["TR"], d["BL"], d["BR"],
                         f"{tdeg:.0f}°", f"{sdeg:.0f}°", effect])

    draw_table(ax, 0.05, 0.656, cfg_headers, cfg_rows,
               [0.13, 0.07, 0.07, 0.07, 0.07, 0.08, 0.09, 0.37])

    # ── Operating-modes note block ────────────────────────────────────────────
    # draw_notes uses data coordinates; sheet4 uses transAxes for layout,
    # so we render directly via ax.text with transAxes=True calls instead.
    modes_lines = [
        "FILM-PLANE TRAVEL",
        f"FILM MODE: with the LEFT rails in place, each carriage is free over the FULL travel (Yd {FP_Y_MIN}–{FP_Y})",
        "   for tilt / swing / back-focus — no drum interlock.",
        "TRANSPORT: the LEFT rails (top + bottom) LIFT OUT at the cut so the hinge panel swings (see Sheet E7).",
        f"DRUM: offset out via the hinge-panel punch-out bay (center X={DRUM_CX}mm), clearing the X={RAIL_X_L} left rail.",
        f"WALKWAY: bottom rails at Z{fmt_num(FP_RAIL_ZC_BOT - FP_RAIL_WEB / 2)}–{fmt_num(FP_RAIL_ZC_BOT + FP_RAIL_WEB / 2)}mm, film-frame bottom at Z={FP_FRAME_Z0}mm — clear of the Z{WALKWAY_H} walkway deck;",
        f"   active image = the muslin, {MUSLIN_CUT_W} × {MUSLIN_CUT_H}mm — the plane travels above the in-place walkway.",
    ]
    line_h = 0.030
    block_top = 0.46
    block_left = 0.05
    # Border background
    block_h = len(modes_lines) * line_h + 0.018
    ax.add_patch(Rectangle((block_left - 0.005, block_top - block_h + 0.005),
                            0.90, block_h,
                            transform=ax.transAxes,
                            fc=GRID, ec=DIM, lw=0.8, zorder=3, clip_on=False))
    for li, line in enumerate(modes_lines):
        ty = block_top - li * line_h
        fw = "bold" if li == 0 else "normal"
        col = WHITE if li == 0 else ANNO
        ax.text(block_left, ty, line,
                transform=ax.transAxes, color=col, fontsize=7,
                ha="left", va="top", fontweight=fw, **FONT)

    hw_lines = [
        "CORNER HARDWARE + FABRICATION:",
        "Every corner part, fastener and bought item: fabrication pack Sheets F1–F12 (F1 = build sequence + fastener schedule).",
        "Full bill of materials: film-plane-mechanism-report.md §9 (parts registry)",
    ]
    hw_top, hw_lh = 0.205, 0.026
    for li, line in enumerate(hw_lines):
        fw = "bold" if li == 0 else "normal"
        col = WHITE if li == 0 else ANNO
        st = "italic" if li == len(hw_lines) - 1 else "normal"
        ax.text(0.06, hw_top - li * hw_lh, line,
                transform=ax.transAxes, color=col, fontsize=6.6,
                ha="left", va="top", fontweight=fw, style=st, **FONT)

    # Title block
    title_block(ax, "SHEET E4 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Movement specification (corner hardware + BOM: Sheet F1)",
                scale_note="Not to scale",
                doc_id="TBS-FM01 · Film Plane Mechanism")

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e4.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e4.png")


def sheet_e5():
    reset_label_registry()
    fig = plt.figure(figsize=(18, 13))
    fig.patch.set_facecolor(BG)

    ax_a = fig.add_axes([0.03, 0.42, 0.45, 0.55]); ax_a.set_facecolor(BG)
    ax_b = fig.add_axes([0.52, 0.68, 0.24, 0.29]); ax_b.set_facecolor(BG)
    ax_stub = fig.add_axes([0.78, 0.68, 0.21, 0.28]); ax_stub.set_facecolor(BG)
    ax_sec = fig.add_axes([0.52, 0.42, 0.24, 0.24]); ax_sec.set_facecolor(BG)
    ax_sec2 = fig.add_axes([0.76, 0.42, 0.23, 0.24]); ax_sec2.set_facecolor(BG)
    ax_c = fig.add_axes([0.03, 0.10, 0.45, 0.28]); ax_c.set_facecolor(BG)
    view_a(ax_a)
    view_b(ax_b)
    _stub_carrier(ax_stub)
    section_aa(ax_sec)
    section_aa(ax_sec2, top=True)
    view_c(ax_c)

    # notes block
    ax_n = fig.add_axes([0.52, 0.075, 0.45, 0.325]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100)
    ax_n.axis("off")
    draw_notes(ax_n, [
        "CORNER MECHANISM — ONE OF FOUR:",
        "1. A pinhole has infinite depth of field, so the plane is positioned for scene control "
        "(tilt / swing), not focus — hence slide-and-clamp, not leadscrews.",
        "2. Three axes per corner: DEPTH (Y) is the traverse — a 4-wheel acetal skate in a 3x1.5 6061-T6 "
        "U-channel (Grainger 795M51; top-bottom depth = tilt, left-right = swing); VERTICAL (Z, green, "
        f"{XSLIDE_Z_BAR_LEN}mm way) + HORIZONTAL (X, purple, {XSLIDE_X_BAR_LEN}mm way) cross-slides (304 flat bar + UHMW pad + gib) "
        "absorb the tilt/swing foreshortening for full tilt AND swing together. Both ways sit OUTSIDE the frame's "
        "swept footprint (the frame turns about the rod end) — Sheet E6.",
        "3. Roll the skate / push each cross-slide into position; the gib drag holds the vertical, then "
        "lock depth with the rail brakes — toggle clamps (5128A63) at BL + BR, a spring-limited star knob (2907T56) at TR, none at TL — for the shot + transport. "
        "Each pinches DOWN on the TOP FLANGE — the toggle's neoprene spindle tip, the knob's UHMW pad — and the load rollers on the "
        "bottom flange react the pinch, so it never unloads the skate (Sections A-A, B-B).",
        "4. Each corner pivots on a super-swivel ROD END (McMaster 6960T25, Diagram B): the ½in bolt through the ball lies on "
        f"the TILT axis and turns freely; the ball tips ±{FP_ROD_END_SWIVEL / 2:g}° in its housing for swing (max {MAX_SWING_DEG:g}° used); boot 2435N203. "
        "Once set: throw the rail brakes (BL, BR, TR) and lock the 3 slide levers — X at BL, Z at BL + BR (Sheet F5); six locks fix the rigid plane, so the twist needs none. The plane's WEIGHT is carried by "
        "the BOTTOM rails; the TOP rails are the same web-vertical channel and skate (Section B-B) and mostly guide.",
        "5. WHEEL CAPTURE: load rollers on the bottom flange and KEEPERS just under the top flange (the uplift backstop — the top guide meets the flange first), all on the rail "
        f"centerline, axles out the OPENING to the carriage. Two GUIDE ROLLERS (6001-2RS, vertical axis, at the skate centre between the "
        f"roller pairs) each run between the web and a {fmt_in(FP_LIP_BAR)} square LIP bar at a flange toe — the top lip hangs under the top flange — "
        f"with {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g}mm play set by match-drilling the lips (F2 Detail L); they locate the skate in X both ways. "
        "TOP rails: identical; only the carriage plate runs DOWN into the film. (LEFT rails = a transport drop-in — see Sheet E7.)",
        f"6. OVERTURNING COUPLE: the film-corner load acts {fmt_mm(_GUIDE['off'])} INBOARD of the rail centerline (at the rod-end joint) — "
        f"≈{_GUIDE['M_Nm']:.0f} N·m about the rail at each bottom corner. The guides take it as a horizontal couple over a {fmt_mm(FP_GUIDE_ARM)} arm, "
        f"≈{_GUIDE['F']:.0f} N each (Johnson line contact on 6061: top lip {_GUIDE['p_lip']:.0f}, web {_GUIDE['p_web']:.0f} MPa vs ≈{_P_YIELD:.0f} onset of yield); "
        "the acetal rollers carry only the weight. Tightest link in the stack: "
        "the 304 cross-slide bar in bending — MOUNT DEEP "
        f"(the {fmt_stock(XSLIDE_BAR_W)} dimension ⟂ to the load, SF≈{_XBAR_SF[0]:.1f}, {_XBAR_SF[1]:.1f} at 2×; NOT flat — Sheet E10 load case); keep the stack compact.",
    ], 2, 99, 3.6, fs=5.4, title_fs=6.6, color=DIM, width=68, wrap=115, font=FONT)

    ax_tb = fig.add_axes([0.03, 0.008, 0.94, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET E5 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Corner carriage detail — acetal skate on 3×1.5 6061 Al U-channel + cross-slides + how the corner pivots + spin bearing",
                scale_note="Proportional (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e5.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e5.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E7 — RAIL MOUNTING
# ═══════════════════════════════════════════════════════════════════════════════
def _body(ax, x, y, w, h, z=4):
    """A sectioned (cut) body element: light fill + section hatch + outline."""
    draw_rect(ax, x, y, w, h, fc=C_UJ, color=OUT, lw=1.2, zorder=z)
    hatch_rect(ax, x, y, w, h, color="#7A8AA0", hatch="////", lw=0.0)


def _stub_carrier(ax):
    """ROD-END MOUNT — plan at a corner (X →, Yd ↑ away from the frame), to scale (mm): the corner gusset on the frame
    back, the clevis U (2×2×0.18in 304 tube ring) bolted to it, the ½in bolt + boot spacers through the ball, and the
    ½-20 shank through a Ø13 hole in the hanger, a jam nut each side."""
    W, t, gap = FP_CLEVIS_W, FP_CLEVIS_T, FP_CLEVIS_W / 2 - FP_CLEVIS_T
    ax.set_xlim(-50, 62); ax.set_ylim(-28, 118); ax.set_aspect("equal"); ax.axis("off")
    yc = 36.1                                                   # ball centre above the gusset back (3D: hanger − 35)
    _rect(ax, -46, -9.5, 98, 3.2, C_FRAME); _rect(ax, -46, -6.35, 98, 6.35, C_STEEL)          # frame leg + gusset
    _rect(ax, -W / 2, 0, W, t, C_STEEL); _rect(ax, -W / 2, t, t, W - t, C_STEEL); _rect(ax, gap, t, t, W - t, C_STEEL)
    ax.add_patch(Circle((0, yc), FP_ROD_END_BOOT_D / 2, fc="#222226", ec="none", alpha=0.15, zorder=2))
    _rect(ax, -FP_ROD_END_HOUSING_T / 2, yc - FP_ROD_END_EYE_OD / 2, FP_ROD_END_HOUSING_T, FP_ROD_END_EYE_OD, "#9A9AA2", z=5)
    _rect(ax, -FP_ROD_END_BALL_W / 2, yc - FP_ROD_END_RACE_OD / 2, FP_ROD_END_BALL_W, FP_ROD_END_RACE_OD, "#D0D0D8", z=6)
    for x0 in (-gap, FP_ROD_END_BALL_W / 2):
        _rect(ax, x0, yc - 6.5, gap - FP_ROD_END_BALL_W / 2, 13, "#C0C0C8", z=6)            # boot spacers
    _rect(ax, -W / 2 - 8, yc - FP_ROD_END_BOLT_D / 2, W + 22, FP_ROD_END_BOLT_D, "#707078", z=4)   # ½in bolt (tilt axis)
    _rect(ax, -8.5, yc + FP_ROD_END_EYE_OD / 2, 17, FP_ROD_END_THREAD_START - FP_ROD_END_EYE_OD / 2, "#9A9AA2", z=5)
    _rect(ax, -FP_ROD_END_THREAD / 2, yc + FP_ROD_END_THREAD_START, FP_ROD_END_THREAD, FP_ROD_END_CTR_LEN - FP_ROD_END_THREAD_START, "#9A9AA2", z=5)
    hy0 = yc + 35
    _rect(ax, -FP_HANGER_W / 2, hy0, FP_HANGER_W, FP_HANGER_T, C_STEEL, z=4); _hatch_xs(ax, -FP_HANGER_W / 2, hy0, FP_HANGER_W, FP_HANGER_T)
    _rect(ax, -11, hy0 + FP_HANGER_T, 22, 7.9, "#6A6A72", z=6)                                  # rear jam nut
    _rect(ax, -11, hy0 - 7.9, 22, 7.9, "#6A6A72", z=6)                                          # front jam nut
    for dx in (-FP_CLEVIS_SCREW_X, FP_CLEVIS_SCREW_X):
        _rect(ax, dx - 3, -9.5, 6, 9.5 + t + 6, C_PIN, z=7)                                    # M6 flat-head + nyloc
    draw_dim_h(ax, -W / 2, W / 2, -12, f"{fmt_stock(W)} tube", fs=4.4, font=FONT, above=False)
    draw_dim_h(ax, -gap, gap, t + 9, f"{fmt_mm(2 * gap)} inside (ref)", fs=4.4, font=FONT, lbl_bg=True)
    draw_dim_v(ax, -W / 2 - 15, yc, yc + FP_ROD_END_CTR_LEN, f"{FP_ROD_END_CTR_LEN}mm ball → shank end", fs=4.4, font=FONT)
    leader(ax, gap + t / 2, W - 10, 30, 64, f"clevis U: {FP_CLEVIS_LEN}mm ring of\n{fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T, mm=False)} 304 tube, one wall\ncut off (89825K87) — Sheet F12", fs=4.4, color=OUT, font=FONT, bbox=LBL_BG, ha="left")
    leader(ax, 8, hy0 + FP_HANGER_T + 4, 16, 108, "shank ½-20 through a Ø13 hole;\na jam nut each side", fs=4.4, color=OUT, font=FONT, bbox=LBL_BG, ha="left")
    leader(ax, -FP_CLEVIS_SCREW_X, -6, -48, -26, "2× M6×25 flat-head from the\nimage side (flush) + nyloc", fs=4.6, color=C_PIN, font=FONT, bbox=LBL_BG, ha="left")
    ax.text(-50, 118, "ROD END → CLEVIS + HANGER (plan)", fontsize=6.5, fontweight="bold", color=OUT, ha="left", va="top", **FONT)


def _rail_band(ax, y0, ylen, z0, z1, fc, z=4):
    """A depth-rail segment drawn along its LENGTH (Yd × Z elevation): a filled web band with a
    darker top + bottom flange line, so it reads as a U-channel seen side-on."""
    _rect(ax, y0, z0, ylen, z1 - z0, fc, z=z)
    for zz in (z0, z1 - 5):
        ax.add_patch(plt.Rectangle((y0, zz), ylen, 5, fc="#9AA2AC", ec="none", zorder=z + 1))


def transport_elev(ax):
    """LEFT depth rail — TRANSPORT DROP-IN, side elevation (Yd × Z; Yd positions dimensioned, Z schematic).
    For transport the hinge panel folds about the pivot post (Yd PIVOT_YD) and sweeps the left-rail line, so
    the LEFT rail is SPLIT: a fixed STUB (parks the corner, screwed to a seat on the far-wall flange) and a
    REMOVABLE section that lifts out with no tools: near end on 2 dowels + a thumb screw through a side plate welded on the seat, far end resting on a 304 L bracket under the stub, held by one thumb screw up from
    below through the L's bottom leg into the bottom flange (no far dowel). Seen from the cargo-door side. (RIGHT rail = fixed wall-to-wall, panel at lower right.)"""
    ax.set_xlim(-320, 2660); ax.set_ylim(-235, 185); ax.axis("off")
    rz0, rz1 = 74, 118
    # walls + floor
    ax.add_patch(plt.Rectangle((-16, -30), 16, 210, fc=STRUCT, ec=OUT, lw=1.0, zorder=2))       # pinhole wall
    ax.add_patch(plt.Rectangle((C_WID, -30), 16, 210, fc=STRUCT, ec=OUT, lw=1.0, zorder=2))     # far wall
    ax.plot([-320, 2660], [0, 0], color="#999", lw=0.9, zorder=1)                               # floor
    ax.text(-16, 188, "PINHOLE WALL (Yd 0)", fontsize=5.6, color=DIM, ha="left", va="bottom", **FONT)
    ax.text(C_WID + 16, 188, "FAR WALL", fontsize=5.6, color=DIM, ha="right", va="bottom", **FONT)
    # REMOVABLE (light) + STUB (solid)
    _rail_band(ax, FP_SADDLE_RAIL_END, LEFT_CUT_YD - FP_SADDLE_RAIL_END, rz0, rz1, "#D6DEEA")
    stub_l = C_WID - FP_RAIL_END_FLANGE_T - LEFT_CUT_YD
    _rail_band(ax, LEFT_CUT_YD, stub_l, rz0, rz1, C_STEEL)
    # CUT parting line
    ax.plot([LEFT_CUT_YD, LEFT_CUT_YD], [rz0 - 12, rz1 + 14], color=OUT, lw=1.1, dashes=(4, 3), zorder=7)
    zs = (rz1 - rz0) / FP_RAIL_WEB                                             # Z is schematic: the 76mm web → the band height
    lt = 6                                                                      # L-bracket leg, drawn
    ly0 = LEFT_CUT_YD + FP_LIFT_L_YD[0]
    # FAR JOINT — 304 L bracket under the STUB: horizontal leg laps under the removable, vertical leg on the web's cargo-door face
    _rect(ax, ly0, rz0 - lt, FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0], lt, C_STEEL, z=8)
    ax.add_patch(plt.Rectangle((ly0, rz0 - lt), FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0], FP_LIFT_L_UP * zs, fc=C_STEEL, ec=OUT, lw=0.9, alpha=0.55, zorder=8))
    for by in FP_BRIDGE_SCREW_YD_BOT:                                           # 2× M6 flat-head down from inside the stub (flush) into taps in the L leg
        ax.add_patch(plt.Rectangle((LEFT_CUT_YD + by - 2, rz0 - lt), 4, lt + FP_RAIL_WALL_T * zs, fc=C_PIN, ec=OUT, lw=0.5, zorder=11))
    ax.add_patch(plt.Rectangle((LEFT_CUT_YD + FP_LIFT_THUMB_YD - FP_LIFT_THUMB_HEAD_D / 2, rz0 - lt - 7), FP_LIFT_THUMB_HEAD_D, 7, fc="#2A2A2A", ec=OUT, lw=0.6, zorder=12))   # thumb-screw knob, under the L
    # NEAR END — saddle seat (true projection), 2× Ø8 dowels up into the rail's bottom flange, the side plate + thumb screw (this side)
    spt = FP_CORNER_SEAT_PLATE_T
    _rect(ax, spt, rz0 - FP_CORNER_SEAT_T * zs, FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T * zs, C_STEEL, z=6)
    for dy in FP_LIFT_NEAR_PIN_YD:
        ax.add_patch(plt.Rectangle((spt + dy - FP_LIFT_PIN_D / 2, rz0 - FP_CORNER_SEAT_T * zs), FP_LIFT_PIN_D, (FP_LIFT_NEAR_PIN_L) * zs,
                                   fc="none", ec=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=11))
    yl = spt + FP_LIFT_NEAR_THUMB_YD
    jt = rz0 + FP_JOINT_TOP_H * zs                                             # top of the rail-end plates + bolts' datum
    ax.add_patch(plt.Rectangle((2 * spt, rz0), FP_LIFT_NEAR_LEG_L, jt - rz0, fc=C_STEEL, ec=OUT, lw=0.9, alpha=0.55, zorder=8))  # side leg (welded on the seat)
    ax.plot([yl], [rz0 + FP_LIFT_THUMB_Z * zs], marker="o", ms=6.5, mfc="#2A2A2A", mec=OUT, mew=0.6, zorder=12)                               # thumb-screw knob
    # pinhole-wall SADDLE — interior seat/gusset (Yd 0) + EXTERIOR plate + 2 M12 through-bolts (heads OUTSIDE, nuts inside)
    pb = rz0 - (FP_CORNER_SEAT_T + FP_CORNER_SEAT_GUSSET_H) * zs
    _rect(ax, 0, pb, spt, jt - pb, C_STEEL, z=3)
    ax.add_patch(plt.Rectangle((-24, jt - FP_SADDLE_EXT_H * zs), 8, FP_SADDLE_EXT_H * zs, fc=C_STEEL, ec=OUT, lw=0.9, zorder=4))
    ax.plot([spt, spt], [pb, jt], color=OUT, lw=0.7, zorder=5)                         # back-plate inner face
    for bz in (jt - (FP_JOINT_BOLT_EDGE + FP_SADDLE_BOLT_DZ) * zs, jt - FP_JOINT_BOLT_EDGE * zs):
        ax.add_patch(plt.Rectangle((-30, bz - 1.8), 30 + spt + 5, 3.6, fc="#3A3A42", ec="none", zorder=9))
        ax.add_patch(plt.Rectangle((-30, bz - 5), 6, 10, fc="#3A3A42", ec=OUT, lw=0.5, zorder=10))     # HEX HEAD — on the exterior plate
        ax.add_patch(plt.Rectangle((spt, bz - 4.5), 5, 9, fc="#6A6A72", ec=OUT, lw=0.6, zorder=10))    # NUT — on the back plate
    # pivot post down to floor (Ø89 CHS)
    _rect(ax, PIVOT_YD - PIVOT_POST_OD / 2, 0, PIVOT_POST_OD, rz0, C_STEEL, z=3)
    hatch_rect(ax, PIVOT_YD - PIVOT_POST_OD / 2, 0, PIVOT_POST_OD, rz0, color="#8A93A0", hatch="//", lw=0.0)
    # far-wall FLANGE BRACKET — interior flange + the stub's gusseted seat + EXTERIOR plate + 4 M12 through-bolts
    fy, fh = C_WID - FP_RAIL_END_FLANGE_T, FP_FAR_FLANGE_H * zs
    st_ = FP_CORNER_SEAT_T * zs
    _rect(ax, fy, jt - fh, FP_RAIL_END_FLANGE_T, fh, C_CAR, z=6)                                    # far flange (the stub butts it)
    _rect(ax, fy - FP_STUB_SEAT_L, rz0 - st_, FP_STUB_SEAT_L, st_, C_STEEL, z=6)                    # stub seat + gusset, welded to the flange
    ax.add_patch(Polygon([(fy, rz0 - st_), (fy - FP_STUB_SEAT_L, rz0 - st_), (fy, jt - fh)], closed=True, fc=C_STEEL, ec=OUT, lw=0.9, zorder=6))
    ax.add_patch(plt.Rectangle((C_WID + 16, jt - fh), FP_FAR_EXT_T, fh, fc=C_STEEL, ec=OUT, lw=0.9, zorder=4))
    for bz in (jt - (FP_JOINT_BOLT_EDGE + FP_FAR_BOLT_DZ) * zs, jt - FP_JOINT_BOLT_EDGE * zs):
        ax.add_patch(plt.Rectangle((fy - 5, bz - 1.8), FP_RAIL_END_FLANGE_T + 5 + 16 + FP_FAR_THREAD_ENG, 3.6, fc="#3A3A42", ec="none", zorder=9))   # threaded into the exterior plate
        ax.add_patch(plt.Rectangle((fy - 5, bz - 4.5), 5, 9, fc="#3A3A42", ec=OUT, lw=0.6, zorder=10))      # HEX HEAD — on the flange
    # transport-fold note — the fold is about the VERTICAL pivot (a plan-view motion, 90° to this elevation),
    # so no in-plane arc; the removable simply lifts UP/out of the channel first. Placed below the rail.
    ax.text(1000, -20, "REMOVABLE lifts OUT (↑) for transport; the panel then folds about\nthe vertical pivot (a plan-view motion — see Sheet E1)",
            fontsize=5.8, color=C_T3, ha="center", va="top", **FONT)
    # ── dimensions (Yd) ──
    draw_dim_h(ax, FP_SADDLE_RAIL_END, LEFT_CUT_YD, -70, f"REMOVABLE = {fmt_mm(LEFT_CUT_YD - FP_SADDLE_RAIL_END)} (lifts out)", fs=6, color=DIM, above=False, font=FONT)
    draw_dim_h(ax, LEFT_CUT_YD, LEFT_CUT_YD + stub_l, -130, f"STUB = {fmt_mm(stub_l)}\n(parks corner)", fs=6, color=DIM, above=False, font=FONT)
    # ── leaders (spread above / below the rail to keep the crowded cut region legible) ──
    leader(ax, -20, rz0 + 6, -10, -50, "pinhole-wall SADDLE — seat + gusset + EXTERIOR plate + 4× M12\n(hex heads OUTSIDE, nuts inside)",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, LEFT_CUT_YD + FP_LIFT_THUMB_YD, rz0 + 10, 1240, 150, f"FAR JOINT — 304 L BRACKET (2×2×¼in, {FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0]}mm) bolted under the STUB (2× M6 flat-head, flush); the REMOVABLE's\nend rests on it: one M6 THUMB SCREW up through its bottom leg into the tapped bottom flange ties it —\nno tools, no far dowel (F10). Nothing on the top flange: the rail brake crosses the joint.",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, yl + 11, rz0 + 10 * zs, 150, 150, "NEAR END — 2× Ø8 dowels in the saddle seat LOCATE the section; an M6 THUMB SCREW from this side\nthrough a SIDE PLATE welded to the seat + upstand, into the tapped web (F9 View D)",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, PIVOT_YD, 30, PIVOT_YD - 150, -50, f"swing PIVOT POST (Ø{fmt_stock(PIVOT_POST_OD)} CHS), beside\nthe rail — it carries no rail load",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, C_WID + 20, rz0 + 6, C_WID * 0.60, -50, "far-wall FLANGE BRACKET — flange + gusseted SEAT (stub on it,\n2× M8 down) + 4× M12 from inside into the TAPPED EXTERIOR plate",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    ax.text(-320, 252, "LEFT RAIL — TRANSPORT DROP-IN  (bottom rail shown, seen from the cargo-door side; the top rail splits the same way)",
            fontsize=8.5, fontweight="bold", color=OUT, ha="left", va="top", **FONT)
    ax.text(-320, 236, "REMOVABLE (light) lifts out so the panel can fold; STUB (solid) stays",
            fontsize=6.0, color=DIM, ha="left", va="top", **FONT)


def near_end_plan(ax):
    """The BL near end from ABOVE (X right, Yd up; TL is the same): the thumb-screw knob beside the saddle's upper wall bolt."""
    pt, wo, rx = FP_CORNER_SEAT_PLATE_T, RAIL_X_L - FP_RAIL_FLANGE / 2, RAIL_X_L + FP_RAIL_FLANGE / 2
    bx, sx, top = RAIL_X_L - FP_SADDLE_BOLT_DX, wo - FP_LIFT_NEAR_LEG_T, 2 * pt + FP_LIFT_NEAR_LEG_L + 12
    tip = FASTENERS["91263A945"]["L"] - pt - CONTAINER_CORRUGATION_DEPTH
    kx, ky = sx - FP_LIFT_THUMB_HEAD_H, pt + FP_LIFT_NEAR_THUMB_YD
    sw = FP_SADDLE_W                                                           # seat + upstand width (X), as Sheet F9
    x0, x1, wall = bx - FP_JOINT_BOLT_EDGE, rx + FP_JOINT_BOLT_EDGE, CONTAINER_CORRUGATION_DEPTH / 2
    ax.set_aspect("equal"); ax.set_xlim(x0 - 10, rx + 95); ax.set_ylim(-wall - 8, top + 24); ax.axis("off")
    wide = dict(ec=OUT, lw=0.9)
    ax.add_patch(plt.Rectangle((x0, -wall), x1 - x0, wall, fc=STRUCT, zorder=2, **wide))                                  # pinhole wall
    ax.add_patch(plt.Rectangle((x0, 0), x1 - x0, pt, fc=C_STEEL, zorder=4, **wide))                                   # back-plate
    ax.add_patch(plt.Rectangle((RAIL_X_L - sw / 2 - FP_SADDLE_LEDGE, pt), sw + FP_SADDLE_LEDGE, pt, fc=C_STEEL, zorder=4, **wide))                                   # upstand
    ax.add_patch(plt.Rectangle((wo, 2 * pt), rx - wo, top - 2 * pt, fc="#D6DEEA", zorder=3, **wide))                            # the removable
    ax.add_patch(plt.Rectangle((sx, 2 * pt), FP_LIFT_NEAR_LEG_T, FP_LIFT_NEAR_LEG_L, fc=C_STEEL, zorder=5, **wide))             # side plate
    for dy in FP_LIFT_NEAR_PIN_YD:
        draw_circle(ax, RAIL_X_L + FP_LIFT_PIN_DX, pt + dy, FP_LIFT_PIN_D / 2, lw=0.8, color=OUT, zorder=6)
    nut, wt = FASTENERS["90591A181"], M12_WASHER_T + M12_SPLIT_T
    ax.add_patch(plt.Rectangle((bx - M12_D / 2, -wall), M12_D, wall + tip, fc="#3A3A42", zorder=6, **wide))                                    # M12, its nut inside
    ax.add_patch(plt.Rectangle((bx - M12_WASHER_OD / 2, pt), M12_WASHER_OD, wt, fc="#8A8A92", zorder=7, **wide))
    ax.add_patch(plt.Rectangle((bx - nut["af"] / 2, pt + wt), nut["af"], nut["h"], fc="#6A6A72", zorder=7, **wide))
    ax.add_patch(plt.Rectangle((kx, ky - FP_LIFT_THUMB_HEAD_D / 2), FP_LIFT_THUMB_HEAD_H, FP_LIFT_THUMB_HEAD_D, fc="#2A2A2A", zorder=7, **wide))
    ax.add_patch(plt.Rectangle((sx, ky - 3), FP_LIFT_THUMB_L, 6, fc="#2A2A2A", zorder=7, **wide))
    p, q = (bx + M12_D / 2, tip), (kx, ky - FP_LIFT_THUMB_HEAD_D / 2)
    ax.plot(*zip(p, q), color=C_T3, lw=1.6, zorder=9)
    tx = rx + 14
    for (x, y), ty, s in ((((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 30, f"{FP_LIFT_THUMB_ROOM}mm between\nknob and wall bolt"),
                          ((kx + 4, ky + 8), 74, "THUMB SCREW knob"), ((sx + 3, 2 * pt + FP_LIFT_NEAR_LEG_L - 8), 102, "SIDE PLATE")):
        leader(ax, x, y, tx, ty, s, ha="left", fs=5.6, color=OUT, font=FONT, bbox=LBL_BG)
    ax.text(bx - 26, top + 20, "LEFT RAIL NEAR END from ABOVE (cargo doors on the left)", fontsize=6.4, fontweight="bold", color=OUT, ha="left", va="top", **FONT)


def right_flanged(ax):
    """RIGHT depth rail — fixed WALL-TO-WALL (permanent), side elevation (Yd × Z). Continuous 6061 Al U-channel
    whose ends sit on a seat at each wall (BR: the combined corner plate, screwed down 2× M8 flat-head; TR: the
    wall-seat saddle). No transport split (the panel folds away from this side)."""
    ax.set_xlim(-260, 2620); ax.set_ylim(-70, 150); ax.axis("off")
    rz0, rz1 = 60, 104
    ax.add_patch(plt.Rectangle((-16, -20), 16, 160, fc=STRUCT, ec=OUT, lw=1.0, zorder=2))
    ax.add_patch(plt.Rectangle((C_WID, -20), 16, 160, fc=STRUCT, ec=OUT, lw=1.0, zorder=2))
    ax.plot([-260, 2620], [0, 0], color="#999", lw=0.9, zorder=1)
    _rail_band(ax, 0, C_WID, rz0, rz1, C_STEEL)
    # end brackets → each wall: interior flange/seat + EXTERIOR plate + 2 M12 through-bolts (heads OUTSIDE, nuts inside).
    # BR corner = the shared IBC COMBINED corner plate; TR corner = a wall-seat SADDLE — both 4× M12.
    for yf, yext, yhd, ynt in ((0, -24, -27, 42.5), (C_WID - 40, C_WID + 16, C_WID + 27, C_WID - 42.5)):   # head on the exterior plate, nut on the flange inner face
        _rect(ax, yf, rz0 - 8, 40, (rz1 - rz0) + 16, C_CAR, z=6)
        ax.add_patch(plt.Rectangle((yext, rz0 - 8), 8, (rz1 - rz0) + 16, fc=C_STEEL, ec=OUT, lw=0.9, zorder=4))
        for bz in (rz0 + 6, rz1 - 6):
            ax.add_patch(plt.Rectangle((min(yhd, ynt) - 2, bz - 1.8), abs(yhd - ynt) + 4, 3.6, fc="#3A3A42", ec="none", zorder=9))
            ax.add_patch(plt.Rectangle((yhd - 3, bz - 5), 6, 10, fc="#3A3A42", ec=OUT, lw=0.5, zorder=10))     # HEX HEAD — outside
            ax.add_patch(plt.Rectangle((ynt - 2.5, bz - 4.5), 5, 9, fc="#6A6A72", ec=OUT, lw=0.6, zorder=10))  # NUT — inside
    leader(ax, -20, rz1, 180, 138, "wall plate + seat → wall — EXTERIOR plate + 4× M12 (hex heads OUTSIDE);\nBR = combined corner plate (F11) · TR = wall-seat saddle (F9)", ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    _rect(ax, FP_RACK_STOP_YD, rz0 + 4, FP_RACK_STOP_T + XSLIDE_UHMW_T, rz1 - rz0 - 8, C_POLY, z=11)   # rack-back stop (to scale in Yd)
    leader(ax, FP_RACK_STOP_YD, rz1 - 4, C_WID - 700, 128, f"RACK-BACK STOP at FP_Y ({FP_Y}mm) — UHMW-faced block on the web,\nevery rail's far end; the carriage plate bears on it (F2 Detail S)",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, C_WID - 20, rz0 - 4, C_WID - 300, -44, "BR: no end flange — the rail end butts the plate and\n2× M8 flat-head screw it DOWN to the seat (F11)",
           ha="left", fs=5.8, color=OUT, font=FONT, bbox=LBL_BG)
    ax.text(-260, 190, "RIGHT RAIL — FIXED WALL-TO-WALL  (permanent; no transport split)",
            fontsize=7.4, fontweight="bold", color=OUT, ha="left", va="top", **FONT)


def muslin_magnet_layout():
    """Perimeter magnet layout for the OPERATING MANUAL §2.2 — every muslin magnet at its true position (to scale,
    mm), with the four placing steps numbered as in the checklist. An assembly step, so it lives in the manual, not on
    the design sheet (the fabrication view is Sheet E9)."""
    from tbs_constants import MAG_SPACING, MAG_N_TOTAL, MAG_N_LONG, MAG_N_SHORT, MAG_D, MAG_INSET, MUSLIN_CUT_W, MUSLIN_CUT_H
    C_MAG = "#B03A2E"
    W, H = MUSLIN_CUT_W, MUSLIN_CUT_H
    fig = plt.figure(figsize=(13, 7.4)); fig.patch.set_facecolor(BG)
    ax_c = fig.add_axes([0.03, 0.08, 0.94, 0.80])
    ax_c.set_facecolor(BG); ax_c.axis("off"); ax_c.set_aspect("equal")
    m = 0.10 * W
    ax_c.set_xlim(-m, W + m); ax_c.set_ylim(-0.30 * H, H + 0.28 * H)
    ax_c.add_patch(Rectangle((0, 0), W, H, fc="#EEF2F6", ec=ANNO, lw=1.4, zorder=3))
    ax_c.text(W / 2, H / 2, "MUSLIN on the ACM\n(receptive strip under all four edges)", ha="center", va="center",
              fontsize=8, color=DIM, **FONT, zorder=4)
    # long edges: MAG_N_LONG at MAG_SPACING, centered; sides: MAG_N_SHORT between the corner magnets, centered
    span_l = (MAG_N_LONG - 1) * MAG_SPACING
    xs = [(W - span_l) / 2 + i * MAG_SPACING for i in range(MAG_N_LONG)]
    span_s = (MAG_N_SHORT - 1) * MAG_SPACING
    zs = [(H - span_s) / 2 + i * MAG_SPACING for i in range(MAG_N_SHORT)]
    y_top, y_bot, x_l, x_r = H - MAG_INSET, MAG_INSET, MAG_INSET, W - MAG_INSET
    for x in xs:
        for y in (y_top, y_bot):
            ax_c.add_patch(Circle((x, y), MAG_D / 2, fc=C_MAG, ec=ANNO, lw=0.4, zorder=6))
    for z in zs:
        for x in (x_l, x_r):
            ax_c.add_patch(Circle((x, z), MAG_D / 2, fc=C_MAG, ec=ANNO, lw=0.4, zorder=6))
    # step badges, in checklist order (Operating Manual 2.2.5 – 2.2.8)
    r_b = 0.022 * W

    def badge(cx, cy, n, text, ha):
        ax_c.add_patch(Circle((cx, cy), r_b, fc="white", ec=ANNO, lw=1.4, zorder=8))
        ax_c.text(cx, cy, str(n), ha="center", va="center", fontsize=11, fontweight="bold", color=ANNO, **FONT, zorder=9)
        if ha == "below":
            ax_c.text(cx, cy - r_b * 1.5, text, ha="center", va="top", fontsize=8, color=ANNO, **FONT, zorder=9)
        else:
            ax_c.text(cx + r_b * 1.6, cy, text, ha="left", va="center", fontsize=8, color=ANNO, **FONT, zorder=9)

    gap = 0.12 * H
    badge(W / 2 - 0.16 * W, H + gap, 1, f"TOP — {MAG_N_LONG}, from the center out", "left")
    for sgn in (-1, 1):                                                  # center-out arrows along the top edge
        ax_c.annotate("", xy=(W / 2 + sgn * 0.42 * W, H + gap * 0.45), xytext=(W / 2, H + gap * 0.45),
                      arrowprops=dict(arrowstyle="-|>", color=ANNO, lw=1.0), zorder=7)
    badge(-m * 0.5, H / 2, 2, f"LEFT\n{MAG_N_SHORT}", "below")
    badge(W + m * 0.5, H / 2, 3, f"RIGHT\n{MAG_N_SHORT}", "below")
    badge(W / 2 - 0.12 * W, -gap, 4, f"BOTTOM — {MAG_N_LONG}", "left")
    draw_dim_h(ax_c, xs[0], xs[1], -gap * 0.5, f"{MAG_SPACING}mm", fs=6, font=FONT, above=False)
    ax_c.text(W / 2, H + 0.24 * H,
              f"MUSLIN MAGNET LAYOUT — {MAG_N_TOTAL} MAGNETS AT {MAG_SPACING}mm: {MAG_N_LONG} TOP + {MAG_N_SHORT} LEFT + "
              f"{MAG_N_SHORT} RIGHT + {MAG_N_LONG} BOTTOM (corners counted on the top + bottom)",
              ha="center", va="center", fontsize=8.5, color=ANNO, fontweight="bold", **FONT)
    ax_c.text(W / 2, -0.27 * H, f"To scale · muslin {W} × {H}mm · magnets {fmt_dia(MAG_D)}, {MAG_INSET}mm in from the muslin edge "
              "(Sheet E9) · place in the numbered order, pulling the fabric taut outward",
              ha="center", va="center", fontsize=7, color=DIM, **FONT)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-muslin-magnet-layout.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-muslin-magnet-layout.png")


def _joint(ax, x, y, r=3.4):
    """A joint marker seen END-ON (a vertical bolt viewed down its axis, e.g. in the plan view) — gold dot."""
    draw_circle(ax, x, y, r, color=OUT, fill=True, fc=C_PIN, lw=0.8, zorder=12)


def _hatch_xs(ax, x, y, w, h, z=6):
    hatch_rect(ax, x, y, w, h, color="#6E747C", hatch="\\\\\\", lw=0.0)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E6 — CORNER CONNECTION DETAIL  (frame + ACM ↔ rod end ↔ X swing slide)
# ═══════════════════════════════════════════════════════════════════════════════
def _xbar_sf():
    """(static, 2× dynamic) bending SF of the X bar mounted deep at a BOTTOM corner (W/2, locks C2), the static SF
    mounted flat, and the J2 weld (stress MPa, static SF, 2× SF) — E10's own numbers."""
    import fp_corner_load as fl
    P = fl.moving_mass_kg() * fl.G / 2.0
    deep = tuple(fl.SY_304 / fl.bending(P * k, fl.c.XSLIDE_X_TRAVEL)[0] for k in (1, 2))
    flat = fl.SY_304 / fl.bending(P, fl.c.XSLIDE_X_TRAVEL)[1]
    sig, sf, _ = fl.j2_weld(P)
    return deep + (flat, sig, sf, fl.j2_weld(2 * P)[1])


_XBAR_SF = _xbar_sf()


def _guide_check():
    """The skate roll couple → guide rollers (fp_corner_load C5, which asserts every margin)."""
    import fp_corner_load as fl
    return fl.skate_guide_check(), fl.P_YIELD_LINE


_GUIDE, _P_YIELD = _guide_check()


def _fpm():
    """The 3D corner builder — Sheet E6 projects ITS part specs, so the 2D corner cannot drift from the model."""
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
    import generate_film_plane_mechanism_model as fpm
    return fpm


C_RAIL_AL = "#C8D8E8"   # 6061 depth-rail section
SLIDE_FILL = {"green": C_TILT, "purple": C_SWING, "z_carriage": C_CAR, "x_carriage": C_CAR, "z_spacer": C_CAR,
              "hanger": C_STEEL, "spin_bush": C_POLY, "collar": "#8A8A90", "ujoint_out": C_UJ, "ujoint_in": C_UJ, "input_stub": C_STEEL,
              "output_stub": C_STEEL, "corner_plate": C_STEEL}


def _proj(spec, view):
    """One corner_slide_parts spec → a 2D patch-list in the X×Z ('xz') or Yd×Z ('yz') plane."""
    kind, x, y, z, a, b, c, _col, axis = spec
    if kind == "uprism":                                  # plan profile a extruded +Z by c
        xs, ys = [p[0] for p in a], [p[1] for p in a]
        if view == "xz":
            return [("rect", (min(xs), z, max(xs) - min(xs), c))]
        floor = sorted(set(ys))[1]                        # cut through the middle: the notch is open, solid only to its floor
        return [("rect", (min(ys), z, floor - min(ys), c))]
    if kind == "box":
        return [("rect", (x, z, a, c))] if view == "xz" else [("rect", (y, z, b, c))]
    if kind == "prism" and axis == "x":                   # (y, z) profile a, extruded +X by b
        zs = [p[1] for p in a]
        return [("rect", (x, min(zs), b, max(zs) - min(zs)))] if view == "xz" else [("poly", list(a))]
    if kind == "lshape":
        leg, cut, th = a, b, c
        cin, sz = axis
        if view == "xz":
            return [("poly", [(x, z), (x + cin * cut, z), (x + cin * cut, z + sz * leg), (x + cin * leg, z + sz * leg),
                              (x + cin * leg, z + sz * cut), (x, z + sz * cut)])]
        return [("rect", (y, min(z, z + sz * cut), th, cut))]
    r, ln = (a / 3 ** 0.5, b) if kind == "hex" else (a, b)   # cylinder (or hex nut, as its circumcircle) along `axis`
    ax_ = axis[0] if axis else "y"
    if view == "xz":
        return {"y": [("circle", (x, z, r))], "x": [("rect", (x, z - r, ln, 2 * r))], "z": [("rect", (x - r, z, 2 * r, ln))]}[ax_]
    return {"x": [("circle", (y, z, r))], "y": [("rect", (y, z - r, ln, 2 * r))], "z": [("rect", (y - r, z, 2 * r, ln))]}[ax_]


def _rod_parts(sp):
    """[(label, spec, fill)] for the corner's rod end + clevis (joint side + frame side) — the 3D builder's own parts."""
    fpm = _fpm()
    out = []
    for lbl, q in fpm.joint_side(sp) + fpm.frame_side(sp):
        fill = "#D0D0D8" if "ball" in lbl else ("#9A9AA2" if lbl.startswith("Rod end body") or "shank" in lbl
                                                 else ("#6A6A72" if "nut" in lbl else C_STEEL))
        out.append((lbl, q, fill))
    return out


def _joint_centre(sp):
    """(x, y, z) of the rod-end ball centre."""
    q = [q for lbl, q in _fpm().frame_side(sp) if lbl.startswith("Rod end ball (")][0]
    return q[1] + q[5] / 2, q[2], q[3]


def _draw_proj(ax, items, fc, z=5, alpha=1.0, ls="-"):
    for kind, g in items:
        if kind == "rect":
            ax.add_patch(plt.Rectangle(g[:2], g[2], g[3], fc=fc, ec=OUT, lw=0.8, zorder=z, alpha=alpha, ls=ls))
        elif kind == "poly":
            ax.add_patch(Polygon(g, closed=True, fc=fc, ec=OUT, lw=0.8, zorder=z, alpha=alpha, ls=ls))
        else:
            ax.add_patch(plt.Circle(g[:2], g[2], fc=fc, ec=OUT, lw=0.8, zorder=z, alpha=alpha))


def _corner_inside(ax, tag):
    """VIEW A — one LEFT corner from INSIDE the container, looking at the back wall (X → right, Z up), TO SCALE.
    Every mechanism part is projected from the 3D builder (corner_slide_parts) — the frame turns about the
    rod end, so the green Z way + Z carriage sit OUTBOARD of the frame edge and the purple X way + X carriage
    sit OUTSIDE the film edge (check_film_plane_motion.py: tilt × swing, both at full range)."""
    fpm = _fpm()
    is_bot = tag == "BL"
    cx, fcx = fpm.X_L, fpm.FCX_L
    fz = fpm.PZ0 if is_bot else fpm.PZ1
    zc = fpm.PZ_HB_BOT if is_bot else fpm.PZ_HB_TOP
    sp = fpm.corner_slide_parts(cx, fcx, fz, +1, is_bot, fpm.FP_Y_PARK, zc)
    sz = 1 if is_bot else -1
    inb = cx + fpm.CARRIAGE_INSET
    x0, x1 = cx - 40, fcx + 460
    z0, z1 = (100, fz + 560) if is_bot else (fz - 560, C_HGT + 20)
    ax.set_xlim(x0, x1); ax.set_ylim(z0, z1); ax.set_aspect("equal"); ax.axis("off")
    # film frame (turns with the plane): ACM + 2x2 angle, in-plane leg + upstand
    zf0, zf1 = (fz, z1) if is_bot else (z0, fz)
    ax.add_patch(plt.Rectangle((fcx, zf0), x1 - fcx, zf1 - zf0, fc=C_ACM, ec="none", alpha=0.45, zorder=2))
    ax.add_patch(plt.Rectangle((fcx, zf0), 50, zf1 - zf0, fc=C_FRAME, ec=OUT, lw=0.8, zorder=3))
    ax.add_patch(plt.Rectangle((fcx, fz if is_bot else fz - 50), x1 - fcx, 50, fc=C_FRAME, ec=OUT, lw=0.8, zorder=3))
    # depth rail (section: web outboard, flanges inboard) + carriage plate on the skate axles
    W, T, WT, CD = fpm.CW_BOT, fpm.HB_T, fpm.WEB_T, fpm.CD_BOT
    _uchannel(ax, cx - W / 2, zc - CD / 2, W, CD, T, WT, fc=C_RAIL_AL, z=4, lw=0.8)   # one extruded section, not three plates
    ptop = zc + CARRIAGE_PLATE_TOP_Z
    ax.add_patch(plt.Rectangle((inb - CARRIAGE_PLATE_T / 2, ptop - CARRIAGE_PLATE_H), CARRIAGE_PLATE_T, CARRIAGE_PLATE_H,
                               fc=C_CAR, ec=OUT, lw=0.8, zorder=6))
    for lbl, q, fill in _rod_parts(sp):
        _draw_proj(ax, _proj(q, "xz"), fill, z=9 + ("ball" in lbl))
    for key in ("z_spacer", "green", "purple", "z_carriage", "x_carriage", "hanger", "corner_plate"):
        _draw_proj(ax, _proj(sp[key], "xz"), SLIDE_FILL[key], z=7 + (key in ("x_carriage", "z_carriage")),
                   alpha=0.55 if key == "corner_plate" else 1.0)
    # floor / ceiling context
    if is_bot:
        ax.add_patch(plt.Rectangle((x0, 115), x1 - x0, 25, fc="#777", ec=OUT, lw=0.6, zorder=2))
        ax.text(fcx + 300, 127, "WALKWAY GRATING  (top Z140)", fontsize=5.0, color="white", ha="center", va="center", zorder=3, **FONT)
    else:
        ax.plot([x0, x1], [C_HGT, C_HGT], color=OUT, lw=1.4, zorder=2)
        ax.text(fcx + 300, C_HGT + 6, f"CEILING  Z{C_HGT}", fontsize=5.0, color=OUT, ha="center", va="bottom", **FONT)
    # dimensions — every value is the constant that sets it
    g, p, zx, xc = sp["green"], sp["purple"], sp["z_carriage"], sp["x_carriage"]
    draw_dim_h(ax, inb, fcx, fz + sz * 470, f"{FP_FRAME_SIDE_CLR}mm", fs=5.0, font=FONT)
    jx_, _, jz_ = _joint_centre(sp)
    draw_dim_h(ax, fcx, jx_, jz_ - sz * 30, f"{FP_UJ_INSET}mm", fs=4.6, font=FONT, above=sz < 0)
    pz_near = fz - sz * FP_XBAR_GAP
    draw_dim_v(ax, fcx + 300, min(fz, pz_near), max(fz, pz_near), f"{FP_XBAR_GAP}mm", fs=5.0, font=FONT)
    draw_dim_v(ax, fcx + 360, p[3], p[3] + p[6], fmt_stock(XSLIDE_BAR_W), fs=5.0, font=FONT, lbl_bg=True)
    if is_bot:
        draw_dim_v(ax, fcx + 200, 140, fz, f"{fmt_mm(fz - 140)}", fs=5.0, font=FONT, lbl_bg=True)
    for fb in sp["frame_bolts"]:                         # J5: 4× M6, corner plate → both frame members
        draw_circle(ax, fb[1], fb[3], 4, color=OUT, fill=True, fc=C_PIN, lw=0.6, zorder=12)
    # labels — one text column in the open film area, stacked in the SAME order as their tips (no crossing
    # leaders); a tall part (green way, frame leg) takes its tip level with its text so that leader runs flat
    lx = fcx + 110
    fb0 = sp["frame_bolts"][0]
    zc_ = lambda r: (r[1], r[1] + r[3])                                     # rect z-range
    rect = lambda key: _proj(sp[key], "xz")[0][1]                           # (x, z, w, h)
    gr, zr, xr_, pr = rect("green"), rect("z_carriage"), rect("x_carriage"), rect("purple")
    labels = [   # (text, colour, tip x, tip z, z-range a flat leader may use or None)
        (f"green Z (tilt) way {XSLIDE_Z_BAR_LEN}mm — edge-on, outboard of the frame", C_TILT, gr[0] + gr[2] / 2, gr[1] + gr[3] / 2, zc_(gr)),
        ("carriage plate (on the skate)", C_CAR, inb, ptop - CARRIAGE_PLATE_H / 2, (ptop - CARRIAGE_PLATE_H, ptop)),
        ("Z carriage — rides the green way", C_TILT, zr[0] + zr[2] / 2, zr[1] + zr[3] / 2, None),
        (f"purple X (swing) way {XSLIDE_X_BAR_LEN}mm — outside the film edge", C_SWING, fcx + 70, pr[1] + pr[3] / 2, None),
        ("X carriage + 304 hanger → rod end (Section B)", OUT, xr_[0] + xr_[2] / 2, xr_[1] + xr_[3] / 2, None),
        ("film frame (2x2 6061) + ACM — turns with the plane", OUT, fcx + 25, fz + sz * 300, (min(zf0, zf1), max(zf0, zf1))),
        (f"CORNER BRACKET — 304 ¼in L-plate (F7), J5 4× M6;\nthe clevis U sits {FP_UJ_INSET}mm in from the corner", OUT, fb0[1], fb0[3], None),
    ]
    slots = [fz + sz * (130 + 62 * k) for k in range(len(labels))]
    tip = lambda L, yz: (L[2], min(max(yz, L[4][0] + 8), L[4][1] - 8) if L[4] else L[3])

    def crosses(s1, s2):                                                    # proper segment intersection
        (a, b), (c, d) = s1, s2
        o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

    best = None                                                             # every slot assignment: fewest crossings, then shortest
    for perm in itertools.permutations(range(len(labels))):
        segs = [(tip(labels[i], slots[k]), (lx, slots[k])) for k, i in enumerate(perm)]
        key = (sum(crosses(segs[i], segs[j]) for i in range(len(segs)) for j in range(i + 1, len(segs))),
               sum(math.dist(*sg) for sg in segs))
        if best is None or key < best[0]:
            best = (key, perm)
    for k, i in enumerate(best[1]):
        L = labels[i]
        tx, tz = tip(L, slots[k])
        leader(ax, tx, tz, lx, slots[k], L[0], fs=4.8, color=L[1], font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    ax.set_title(("A1 — TOP-LEFT" if not is_bot else "A2 — BOTTOM-LEFT") + " corner from INSIDE, looking at the back wall\n(X × Z, to scale; right-hand corners mirror)",
                 fontsize=6.6, fontweight="bold", color=OUT, loc="left", **FONT)


def _corner_side_section(ax):
    """VIEW B — SECTION through the TOP-LEFT frame corner, Yd × Z (looking along −X, pinhole at left), TO SCALE.
    Projected from corner_slide_parts. Parts at another X (Z way + carriage, carriage plate) are ghosted."""
    fpm = _fpm()
    cx, fcx, fz = fpm.X_L, fpm.FCX_L, fpm.PZ1
    ty = fpm.FP_Y_PARK
    sp = fpm.corner_slide_parts(cx, fcx, fz, +1, False, ty, fpm.PZ_HB_TOP)
    y0, y1 = ty - 70, ty + 230
    ax.set_xlim(y0, y1); ax.set_ylim(fz - 120, C_HGT + 12); ax.set_aspect("equal"); ax.axis("off")
    for key in ("green", "z_spacer", "z_carriage"):
        _draw_proj(ax, _proj(sp[key], "yz"), SLIDE_FILL[key], z=3, alpha=0.25, ls=(0, (3, 2)))
    # frame: upstand (toward the pinhole) + in-plane leg + ACM
    ax.add_patch(Polygon([(ty - 50, fz - 3), (ty - 3, fz - 3), (ty - 3, fz - 50), (ty, fz - 50), (ty, fz), (ty - 50, fz)],
                         closed=True, fc=C_FRAME, ec=OUT, lw=0.8, zorder=5))          # 2×2 angle: ONE rolled L section
    ax.add_patch(plt.Rectangle((ty, fz - 120), 4, 120, fc=C_ACM, ec=OUT, lw=0.6, zorder=4))
    for key in ("corner_plate", "x_carriage", "hanger", "purple"):
        _draw_proj(ax, _proj(sp[key], "yz"), SLIDE_FILL[key], z=6 + (key == "purple"))
    for lbl, q, fill in _rod_parts(sp):
        _draw_proj(ax, _proj(q, "yz"), fill, z=8 + ("ball" in lbl) + ("bolt" in lbl))
    for hb in sp["hanger_bolts"][:1]:                    # M5 flat-head, countersunk in the plate back, into the carriage boss
        _draw_proj(ax, _proj(hb, "yz"), C_PIN, z=9)
    hb = sp["hanger_bolts"][0]
    lr = ty + 150                                                            # right-hand label column, clear of the dims
    leader(ax, hb[2] + hb[5] - 2, hb[3], lr, hb[3] + 10, "hanger sits in a NOTCH across\nthe X carriage's back (the cheeks\nstop it twisting); 2× M5 flat-head,\ncountersunk flush, into the notch floor", fs=4.8, color=C_PIN, font=FONT, bbox=LBL_BG)
    ax.plot([y0, y1], [C_HGT, C_HGT], color=OUT, lw=1.4)
    ax.text(y1 - 2, C_HGT + 3, f"CEILING Z{C_HGT}", fontsize=5.0, ha="right", va="bottom", color=OUT, **FONT)
    T = CORNER_PLATE_T
    for zb in (fz - CORNER_PLATE_HOLE_EDGE, fz - CORNER_PLATE_HOLE_P0):     # J5 M6 through plate + in-plane leg (section cuts one per arm)
        ax.add_patch(plt.Rectangle((ty - 3, zb - 3), T + 3, 6, fc=C_PIN, ec=OUT, lw=0.4, zorder=12))
    _, yc, jz = _joint_centre(sp)
    hg = sp["hanger"]; pu = sp["purple"]
    y_end = yc + FP_ROD_END_CTR_LEN
    draw_dim_h(ax, yc, y_end, fz - 100, f"{FP_ROD_END_CTR_LEN}mm ball → shank end", fs=5.0, font=FONT, above=False)
    for yw in (yc, y_end):
        ax.plot([yw, yw], [jz, fz - 100], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_dim_v(ax, ty + 128, fz, fz + FP_XBAR_GAP, f"{FP_XBAR_GAP}mm", fs=5.0, font=FONT)
    draw_dim_v(ax, ty + 128, jz, fz, f"{FP_UJ_INSET}mm", fs=5.0, font=FONT)
    draw_dim_h(ax, ty, y_end, fz - 80, f"{fmt_mm(y_end - ty)} behind the frame", fs=5.0, font=FONT, above=False)
    leader(ax, yc + 8, jz - 10, lr, jz - 30, f"ROD END 6960T25 (+ boot) — the ½in bolt\n(along X, into the page) is the TILT axis;\nthe ball tips ±{FP_ROD_END_SWIVEL / 2:g}° for swing", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, y_end - 6, jz, lr, jz + 22, "½-20 shank through a Ø13 hole in the hanger;\na jam nut each side (Loctite 243)", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, hg[2] + hg[5], fz + 55, lr, fz + 55, "304 hanger plate — rod end → X carriage", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(ax, pu[2] + 3, pu[3] + pu[6] - 6, lr, fz + 122, "purple X way (end-on) in the X carriage", fs=4.8, color=C_SWING, font=FONT, bbox=LBL_BG)
    leader(ax, ty + 3, fz - 60, y0 + 2, fz - 70, "CORNER BRACKET — 304 ¼in L-plate\nflat on the frame back (Sheet F7)", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG, ha="left")
    leader(ax, ty, fz - CORNER_PLATE_HOLE_P0, y0 + 2, fz - CORNER_PLATE_HOLE_P0 - 15, "J5: M6 countersunk, bracket → frame\nin-plane leg (4× — 2 per frame member);\ntip in a blind relief in the ACM (Sheet F8 D)", fs=4.8, color=C_PIN, font=FONT, bbox=LBL_BG, ha="left")
    leader(ax, ty + CORNER_PLATE_T + 4, jz + 14, y0 + 2, jz + 35, "CLEVIS U (2×2 304 tube ring, F12) on the bracket;\n2× M6×25 flat-head from the image side + nyloc", fs=4.8, color=C_PIN, font=FONT, bbox=LBL_BG, ha="left")
    ax.annotate("", xy=(y0 + 4, fz + 125), xytext=(y0 + 34, fz + 125), arrowprops=dict(arrowstyle="-|>", color=DIM, lw=1.2))
    ax.text(y0 + 38, fz + 125, "TO PINHOLE", fontsize=5.2, color=DIM, va="center", **FONT)
    ax.set_title(f"B — SECTION through the TOP-LEFT rod end, {FP_UJ_INSET}mm inside the frame corner (Yd × Z, to scale)\nZ way + carriage ghosted — they sit outboard of this cut", fontsize=6.6, fontweight="bold", color=OUT, loc="left", **FONT)


def sheet_e6():
    reset_label_registry()
    fig = plt.figure(figsize=(16, 10.5)); fig.patch.set_facecolor(BG)
    axT = fig.add_axes([0.01, 0.37, 0.31, 0.58]); axT.set_facecolor(BG)
    axBL = fig.add_axes([0.33, 0.37, 0.31, 0.58]); axBL.set_facecolor(BG)
    axB = fig.add_axes([0.66, 0.37, 0.33, 0.58]); axB.set_facecolor(BG)
    _corner_inside(axT, "TL")
    _corner_inside(axBL, "BL")
    _corner_side_section(axB)
    # notes
    axN = fig.add_axes([0.05, 0.08, 0.90, 0.26]); axN.set_xlim(0, 100); axN.set_ylim(0, 100); axN.axis("off")
    draw_notes(axN, [
        "HOW THE FILM PLANE HANGS OFF THE X (SWING) SLIDE — ONE OF FOUR CORNERS:",
        "The ACM backing board is captured in the 2x2 6061 Al angle perimeter frame (the muslin is face-mounted on "
        "the ACM by magnets — Sheet E9). At each corner the angle bolts to a 304 SS CORNER PLATE "
        "(steel, not the expendable aluminum: the joint funnels the whole corner load into a few bolts — too "
        "concentrated for 6061).",
        f"The corner plate carries a CLEVIS U (a {FP_CLEVIS_LEN}mm ring of {fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T, mm=False)} 304 tube, one wall cut off) {FP_UJ_INSET}mm inside the frame "
        "corner, bolted with 2× M6 flat-heads; a ½in bolt through its legs and the ball of a super-swivel ROD END (McMaster 6960T25) "
        f"lies on the TILT axis — the ball turns freely on it — and the ball tips ±{FP_ROD_END_SWIVEL / 2:g}° in its housing for swing ({MAX_SWING_DEG:g}° max used). "
        "The rod end's ½-20 shank passes through a Ø13 hole in the 304 hanger plate on the X (SWING) carriage, clamped by a jam nut each side; a neoprene "
        "boot (2435N203) keeps the splash off. The frame TURNS about the ball, so nothing that stays put sits behind the frame: the purple X way runs "
        f"{FP_XBAR_GAP}mm OUTSIDE the film top/bottom edge and the green Z way runs OUTBOARD of the frame side edge "
        f"({FP_FRAME_SIDE_CLR}mm band) — clear for full tilt AND swing together (check_film_plane_motion.py). "
        f"The ways ({XSLIDE_X_BAR_LEN}mm X, {XSLIDE_Z_BAR_LEN}mm Z) take the corner travel at full tilt + swing.",
        "LOAD PATH, film → rail:  ACM board → 6061 angle frame → 304 SS corner plate → clevis U → ½in bolt → rod-end ball → hanger → "
        "X carriage → X (swing) way → Z carriage → Z (tilt) way → J1 spacer → carriage plate → acetal skate → U-channel rail.",
    ], 1, 97, spacing=4.5, fs=7, title_fs=7.6, color=DIM, title_color=ANNO, font=FONT, width=42, wrap=100)
    # datum + tolerance scheme (Phase 4) — right half
    draw_notes(axN, [
        "DATUM & TOLERANCE SCHEME (applies to all four corners):",
        "DATUMS:  A = frame-angle mounting face (film-plane reference); B = rail web (depth-slide axis); "
        "C = optical axis / film face.",
        "GENERAL:  linear ±0.5mm; machined mating faces ±0.15mm; angular ±0.5°.",
        "CRITICAL (per feature):  cross-slide ways // B (parallel) within 0.1; clevis bolt hole TP Ø0.2 to A-B; carriage "
        f"+ corner-plate J5 holes TP Ø0.2; skate keeper → top-flange gap {fmt_mm(SKATE_KEEPER_CLR)} ±0.3 (load roller → web {fmt_mm(SKATE_WEB_CLR)}); guide play {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g} (lips match-drilled); U-channel web ⊥ A within 0.15.",
        "FINISH:  machined faces Ra 3.2; UHMW pad + gib bearing faces Ra 1.6.",
    ], 58, 97, spacing=4.5, fs=6.6, title_fs=7.2, color=DIM, title_color=ANNO, font=FONT, width=40, wrap=62)
    # title block
    ax_tb = fig.add_axes([0.02, 0.0, 0.96, 0.055]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET E6 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Corner connection — rod end on a clevis U on the corner plate, X + Z ways outside the frame sweep",
                scale_note="TO SCALE — SEE PANELS",
                doc_id="TBS-FM01 · Film Plane Mechanism", height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e6.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e6.png")

def sheet_e7():
    reset_label_registry()
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)
    ax_te = fig.add_axes([0.03, 0.52, 0.94, 0.40]); ax_te.set_facecolor(BG)
    ax_rf = fig.add_axes([0.03, 0.34, 0.94, 0.18]); ax_rf.set_facecolor(BG)
    transport_elev(ax_te)
    right_flanged(ax_rf)
    near_end_plan(fig.add_axes([0.60, 0.085, 0.36, 0.23]))

    # notes
    ax_n = fig.add_axes([0.03, 0.075, 0.94, 0.25]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "RAIL MOUNTING & TRANSPORT:",
        "1. RIGHT rail (BR/TR) is fixed WALL-TO-WALL — each end sits on a seat at the wall: BR on the combined corner "
        "plate shared with the walkway (2× M8 flat-head down into the seat, F11), TR on a wall-seat saddle (F9). It never "
        "comes apart; the panel swings away from this side.",
        "2. LEFT rail (BL/TL) is a TRANSPORT DROP-IN: the hinge panel swings about the pivot post (Yd "
        f"{fmt_num(PIVOT_YD)}) and sweeps the X{RAIL_X_L} rail line, so the near ~{fmt_mm(LEFT_CUT_YD - FP_SADDLE_RAIL_END)} of BOTH left rails (top + "
        "bottom) LIFTS OUT. The fixed STUB parks the corner: its end sits on a gusseted seat welded to the far-wall flange, 2× M8 flat-head down (F10).",
        "3. TOOL-FREE LIFT-OUT (both left rails). NEAR END: the removable drops onto 2× Ø8 dowels in the saddle seat and an M6 "
        "thumb screw from the cargo-door side, through a side plate welded to the seat + upstand, ties it (F9 View D). FAR "
        "JOINT: a 304 L bracket bolted under the STUB laps under the removable's end and carries it; one M6 thumb screw up "
        "through the L's bottom leg, into an M6 thread tapped in the rail's bottom flange, ties them — no far dowel (F10). Nothing stands on the top "
        "flange (the rail brake crosses the joint) or proud inside the channel where the skate rolls. No floor post at the cut — "
        f"the stub cantilevers only ~{fmt_mm(C_WID - FP_RAIL_END_FLANGE_T - FP_STUB_SEAT_L - LEFT_CUT_YD)} past its seat, so nothing fouls the sliding carriage.",
        f"4. TOP rails (TL, TR): their ends pass beside the container's top side rails, so the top flange + upper {fmt_mm(FP_RAIL_COPE_D)} of web are COPED off over the last {fmt_mm(FP_RAIL_COPE_YD)} to each wall (F2), and every "
        f"plate, upstand and bolt at a rail end stays within {fmt_mm(FP_JOINT_TOP_H)} of the rail's bottom face. Measure the container's rail before cutting (E8).",
        f"5. Each left rail (removable + stub) and each right rail is cut from one 8 ft ({FP_RAIL_STOCK_LEN}mm) Grainger "
        "795M51 stick — no length splice, so the skate rolls on an unbroken channel. Corner rod end + clevis: Sheets E5/E6.",
    ], 5, 99, 4.1, fs=6.2, title_fs=6.8, color=DIM, width=48, wrap=132, font=FONT)

    ax_tb = fig.add_axes([0.03, 0.008, 0.94, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1)
    ax_tb.axis("off")
    title_block(ax_tb, "SHEET E7 OF E10", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Rail mounting & transport drop-in — left split (stub + tool-free removable: near dowels, far L bracket, 2 thumb screws) · right flanged wall-to-wall",
                scale_note="Proportional (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)

    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e7.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e7.png")


# ── Run all sheets ─────────────────────────────────────────────────────────────

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET E8 — FAR-LEFT (REAR) RAIL BRACKET → FAR-WALL ATTACHMENT
# ═══════════════════════════════════════════════════════════════════════════════
def _farleft_stack_clear():
    """Outboard (cargo-door side) far-left M12 stack vs the Ø post and the Ø hub, in plan: the bolt runs in Yd, the post and hub
    are vertical, so the plan distance is the true one. The bolts go in from INSIDE: only washer → hex head stand proud of the
    flange (the bolt ends inside the tapped exterior plate). Returns (X overlap of shank vs post, {part: (to post, to hub)})."""
    from tbs_constants import M12_D, M12_WASHER_OD, M12_WASHER_T, M12_SPLIT_T, M12_HEAD_AF, M12_HEAD_H, PIVOT_HUB_OD
    f = C_WID - FP_RAIL_END_FLANGE_T
    bx = RAIL_X_L + FP_FAR_BOLT_X[0]
    parts = {"washer": (f - M12_WASHER_T, M12_WASHER_OD / 2), "head": (f - M12_WASHER_T - M12_SPLIT_T - M12_HEAD_H, M12_HEAD_AF / math.sqrt(3))}
    out = {}
    for k, (y, hw) in parts.items():
        d = math.hypot(max(PIVOT_X - (bx + hw), 0, (bx - hw) - PIVOT_X), max(y - PIVOT_YD, 0))
        out[k] = (d - PIVOT_POST_OD / 2, d - PIVOT_HUB_OD / 2)
    return PIVOT_X + PIVOT_POST_OD / 2 - (bx - M12_D / 2), out


def sheet_e8():
    """Far-left (REAR) film-rail bracket → far-wall attachment detail."""
    reset_label_registry()
    fig = plt.figure(figsize=(16, 10.5)); fig.patch.set_facecolor(BG)
    cx = RAIL_X_L                                  # 260 — left rail X
    fl_t, ext_t = FP_RAIL_END_FLANGE_T, FP_FAR_EXT_T   # interior flange / exterior plate
    web = FP_RAIL_WEB
    fx0, fx1 = (cx + d for d in FP_FAR_FLANGE_X)
    bxs = [cx + d for d in FP_FAR_BOLT_X]
    yf = C_WID - fl_t                              # flange inner face — the stub's end
    botf_top = FP_RAIL_ZC_TOP - web / 2            # 2262 — TL rail section bottom
    botf_bot = FP_RAIL_ZC_BOT - web / 2            # 232  — BL rail section bottom
    C_POST, C_MNT, C_PL, C_BOLT = "#C8C8D0", "#A8A8B0", "#9AA0A8", "#3A3A42"

    # ── VIEW A — PLAN (looking DOWN at the rear-left corner) ──
    y_brk = C_WID - 134                            # rail break line
    axA = fig.add_axes([0.035, 0.52, 0.44, 0.44]); axA.set_facecolor(BG); axA.axis("off"); axA.set_aspect("equal")
    axA.set_xlim(85, 420); axA.set_ylim(y_brk - 6, C_WID + 70)
    axA.add_patch(Rectangle((85, C_WID), 335, WALL_T, fc="#EAEAEE", ec=OUT, lw=1.0, zorder=2))
    axA.text(415, C_WID + WALL_T / 2, "FAR WALL", fontsize=6, ha="right", va="center", color=DIM, **FONT, zorder=7)
    axA.add_patch(Circle((PIVOT_X, PIVOT_YD), PIVOT_POST_OD / 2, fc=C_POST, ec=OUT, lw=1.2, zorder=3))
    axA.text(PIVOT_X, PIVOT_YD, f"Ø{fmt_in(PIVOT_POST_OD)}\nPIVOT\nPOST", fontsize=5, ha="center", va="center", color=OUT, **FONT, zorder=6)
    axA.add_patch(Rectangle((cx - FP_RAIL_FLANGE / 2, y_brk), FP_RAIL_FLANGE, yf - y_brk, fc=STRUCT2, ec=OUT, lw=1.2, zorder=3))   # 6061 Al film rail — aluminum tint
    axA.text(cx, y_brk + 18, "FILM\nRAIL", fontsize=5, ha="center", va="center", color=OUT, **FONT, zorder=6)
    axA.add_patch(Rectangle((fx0, yf), fx1 - fx0, fl_t, fc=C_PL, ec=OUT, lw=1.2, zorder=4))                  # flange (interior)
    axA.add_patch(Rectangle((fx0, C_WID + WALL_T), fx1 - fx0, ext_t, fc=C_PL, ec=OUT, lw=1.2, zorder=4))     # exterior plate
    axA.add_patch(Rectangle((cx - FP_STUB_SEAT_W / 2, yf - FP_STUB_SEAT_L), FP_STUB_SEAT_W, FP_STUB_SEAT_L, fc="none", ec=OUT, lw=0.8, ls=(0, (3, 2)), zorder=5))   # seat under the rail
    for d in FP_BR_SEAT_SCREW_YD:
        axA.add_patch(Circle((cx, yf - d), 8, fc="white", ec=OUT, lw=0.7, zorder=5))                        # M8 flat-head, stub → seat
    for bx in bxs:
        axA.add_patch(Rectangle((bx - WALL_SLEEVE_OD / 2, C_WID + CONTAINER_WALL_SHEET_T), WALL_SLEEVE_OD, WALL_T - CONTAINER_WALL_SHEET_T,
                                fc="#D0D0D8", ec=OUT, lw=0.6, zorder=4.5))                                                        # crush sleeve
        axA.add_patch(Rectangle((bx - 2.5, C_WID - fl_t - 6), 5, WALL_T + fl_t + FP_FAR_THREAD_ENG + 6, fc=C_BOLT, ec="none", zorder=5))  # shank, threaded into the exterior plate
        axA.add_patch(Rectangle((bx - 5.5, C_WID - fl_t - 5.5), 11, 5.5, fc=C_BOLT, ec=OUT, lw=0.5, zorder=6))               # HEX HEAD — INSIDE
    lx = fx1 + 4
    leader(axA, bxs[1], yf - 5.5, lx, yf - 20, "M12 HEX HEADS inside (container)", ha="left", fs=5.0, color=OUT, font=FONT)
    leader(axA, bxs[0] - WALL_SLEEVE_OD / 2, C_WID + WALL_T / 2, PIVOT_X - 25, C_WID + WALL_T / 2, f"M12×55 · CRUSH SLEEVE\nØ{fmt_in(WALL_SLEEVE_OD)}/Ø{fmt_num(WALL_SLEEVE_ID)}mm, cut to depth", ha="center", fs=5.0, color=OUT, font=FONT)
    draw_dim_h(axA, fx0, fx1, C_WID + WALL_T + ext_t + 8, fmt_mm(fx1 - fx0), fs=5.5, font=FONT, above=False)
    draw_dim_h(axA, bxs[0], bxs[1], y_brk + 32, f"{fmt_mm(bxs[1] - bxs[0])} gauge", fs=5, font=FONT)
    for bx in bxs:
        axA.plot([bx, bx], [y_brk + 32, yf], **WIT)
    leader(axA, cx + FP_STUB_SEAT_W / 2, yf - FP_STUB_SEAT_L + 12, lx, yf - 72, "SEAT under the stub (welded to\nthe flange, gusset below):\n2× M8 flat-head down", ha="left", fs=5.2, color=OUT, font=FONT)
    leader(axA, cx + 10, yf, lx, yf - 40, "rail END butts the flange", ha="left", fs=5.2, color=OUT, font=FONT)
    leader(axA, fx1, C_WID + WALL_T + ext_t, lx, C_WID + WALL_T + 15, f"{fmt_in(ext_t)} exterior plate, TAPPED\nM12 — nothing proud of it", ha="left", fs=5.2, color=OUT, font=FONT)
    axA.text(230, 2426, "VIEW A — PLAN (looking down, rear-left corner)", fontsize=7, ha="center", fontweight="bold", color=ANNO, **FONT)

    # ── VIEW B — SECTION (Yd–Z at the rail plane) — BROKEN: TOP (TL↔roof bracket + container top side rail) + BOTTOM (BL↔floor mount) ──
    from tbs_constants import PIVOT_ROOF_CAP_Z0, PIVOT_ROOF_CAP_Z1, PIVOT_ROOF_CAP_YD, PIVOT_ROOF_EAR_YD0, PIVOT_ROOF_EAR_T, PIVOT_ROOF_EAR_Z1

    def _sec(ax, zlo, zhi, botf, tag, mnt_z0, mnt_z1, mnt_lbl, edge_z, edge_lbl, clr_a, clr_b):
        ax.set_facecolor(BG); ax.axis("off"); ax.set_aspect("equal")
        ax.set_xlim(2150, 2436); ax.set_ylim(zlo, zhi)
        ax.add_patch(Rectangle((C_WID, zlo), WALL_T, zhi - zlo, fc="#EAEAEE", ec=OUT, lw=0.8, zorder=2))
        top = edge_lbl == "CEILING"
        ax.add_patch(Rectangle((PIVOT_YD - PIVOT_POST_OD / 2, zlo), PIVOT_POST_OD, (mnt_z0 if top else zhi) - zlo, fc="none", ec=C_POST, lw=1.0, ls=(0, (4, 3)), zorder=3))
        ax.text(PIVOT_YD, (zlo + botf) / 2, f"{fmt_dia(round(PIVOT_POST_OD))} post\n(behind, X{PIVOT_X})", fontsize=4.8, ha="center", va="center", color=DIM, **FONT, zorder=6)
        if top:                                                                   # roof bracket (behind the rail) + the assumed container rail it bolts to
            y0, y1 = PIVOT_ROOF_CAP_YD
            for y, z, w, h in ((y0, mnt_z0, y1 - y0, mnt_z1 - mnt_z0), (PIVOT_ROOF_EAR_YD0, mnt_z1, PIVOT_ROOF_EAR_T, PIVOT_ROOF_EAR_Z1 - mnt_z1)):
                ax.add_patch(Rectangle((y, z), w, h, fc="none", ec=OUT, lw=0.8, ls=(0, (3, 2)), zorder=7))
            ax.add_patch(Rectangle((TOP_RAIL_YD0, TOP_RAIL_Z0), CONTAINER_TOP_RAIL, CONTAINER_TOP_RAIL, fc="none", ec=ANNO, lw=1.0, ls=(0, (4, 2)), zorder=9))
            leader(ax, TOP_RAIL_YD0, C_HGT - 8, 2296, C_HGT + 9, "container TOP SIDE RAIL (assumed — measure)", ha="right", fs=5.0, color=ANNO, font=FONT)
        else:
            ax.add_patch(Rectangle((PIVOT_YD - PIVOT_PLATE_D / 2, mnt_z0), PIVOT_PLATE_D, mnt_z1 - mnt_z0, fc=C_MNT, ec=OUT, lw=0.8, zorder=4))
        if edge_lbl == "FLOOR":                                                   # left floor-anchor sub-plate under it
            ax.add_patch(Rectangle((2150, 0), C_WID - FLOOR_SUBPLATE_WALL_GAP - 2150, FLOOR_PLATE_T, fc=C_MNT, ec=OUT, lw=0.6, hatch="////", zorder=4))
        ax.text(PIVOT_YD - 30, PIVOT_ROOF_EAR_Z1 - 14 if top else (mnt_z0 + mnt_z1) / 2 + 14, mnt_lbl, fontsize=5.0, ha="center", va="center", color=DIM, **FONT, zorder=6)
        ax.plot([2150, 2436], [edge_z, edge_z], color=OUT, lw=1.2, ls=(0, (6, 3)) if edge_lbl == "CEILING" else "-")
        ax.text(2155, edge_z + (-18 if edge_lbl == "CEILING" else 14), edge_lbl, fontsize=5.2, ha="left", color=DIM, **FONT)
        jt = botf + FP_JOINT_TOP_H                                                # joint top: coped rail, flange, exterior plate
        fz0 = jt - FP_FAR_FLANGE_H
        x0 = 2168
        zt, yc = botf + web, C_WID - FP_RAIL_COPE_YD
        rail_pts = [(x0, botf), (yf, botf), (yf, jt), (yc, jt), (yc, zt), (x0, zt)] if top else [(x0, botf), (yf, botf), (yf, zt), (x0, zt)]
        ax.add_patch(Polygon(rail_pts, closed=True, fc=STRUCT2, ec=OUT, lw=1.0, zorder=5))                       # 6061 Al rail — aluminum tint (broken off left)
        zs_ = botf - FP_CORNER_SEAT_T
        ax.add_patch(Rectangle((yf - FP_STUB_SEAT_L, zs_), FP_STUB_SEAT_L, FP_CORNER_SEAT_T, fc=C_PL, ec=OUT, lw=0.9, zorder=6))      # stub seat
        ax.add_patch(Polygon([(yf, zs_), (yf - FP_STUB_SEAT_L, zs_), (yf, fz0)], closed=True, fc=C_PL, ec=OUT, lw=0.9, zorder=6))      # its gusset
        for d in FP_BR_SEAT_SCREW_YD:
            ax.add_patch(Rectangle((yf - d - 4, botf + FP_RAIL_WALL_T - 12), 8, 12, fc=C_BOLT, ec="none", zorder=7))                    # M8 flat-head, down into the seat
        ax.add_patch(Rectangle((yf, fz0), fl_t, FP_FAR_FLANGE_H, fc=C_PL, ec=OUT, lw=1.1, zorder=6))              # flange (interior)
        ax.add_patch(Rectangle((C_WID + WALL_T, fz0), ext_t, FP_FAR_FLANGE_H, fc=C_PL, ec=OUT, lw=1.1, zorder=6)) # exterior plate
        # The M12 bolts run in Yd through the flange plate + wall + exterior plate, beside the channel in X (View C),
        # so the whole shank is drawn: head on the flange, thread in the exterior plate.
        for bz in (jt - FP_JOINT_BOLT_EDGE - FP_FAR_BOLT_DZ, jt - FP_JOINT_BOLT_EDGE):
            ax.add_patch(Rectangle((yf - 5.5, bz - 2.5), fl_t + WALL_T + FP_FAR_THREAD_ENG + 5.5, 5, fc=C_BOLT, ec="none", zorder=7))   # shank: flange + wall + thread in the exterior plate
            ax.add_patch(Rectangle((yf - M12_WASHER_T - M12_SPLIT_T - M12_HEAD_H, bz - M12_HEAD_AF / 2), M12_HEAD_H, M12_HEAD_AF,
                                   fc=C_BOLT, ec=OUT, lw=0.5, zorder=8))                                          # HEX HEAD — INSIDE (washer on the flange)
        ax.text(x0 + 4, zt + 6, f"{tag} rail", fontsize=5.6, ha="left", color=OUT, **FONT, zorder=8)
        if top:
            for z in (jt, TOP_RAIL_Z0):
                ax.plot([C_WID + WALL_T + ext_t, 2432], [z, z], **WIT)
            for y in (yc, TOP_RAIL_YD0):
                ax.plot([y, y], [jt if y == yc else TOP_RAIL_Z0, fz0 - 14], **WIT)
            draw_dim_h(ax, yc, TOP_RAIL_YD0, fz0 - 14, fmt_mm(FP_COPE_RAIL_CLR), fs=5.0, font=FONT, above=False)
            ax.text(x0 + 4, botf + 9, f"COPE {fmt_mm(FP_RAIL_COPE_D)} deep × {fmt_mm(FP_RAIL_COPE_YD)} from the wall", fontsize=4.6, ha="left", va="center", color=DIM, style="italic", **FONT, zorder=9)
        draw_dim_v(ax, 2432 if top else 2424, clr_a, clr_b, f"{fmt_mm(round(clr_b - clr_a))}{'' if top else ' clr'}", fs=5.0, font=FONT, right=top)
    axBt = fig.add_axes([0.52, 0.685, 0.46, 0.27])
    _sec(axBt, 2175, 2405, botf_top, "TL", PIVOT_ROOF_CAP_Z0, PIVOT_ROOF_CAP_Z1, "roof bracket\n(behind)", C_HGT, "CEILING", botf_top + FP_JOINT_TOP_H, TOP_RAIL_Z0)
    axBb = fig.add_axes([0.52, 0.395, 0.46, 0.27])
    _pz1 = FLOOR_PLATE_T + PIVOT_PLATE_T
    _sec(axBb, -45, 385, botf_bot, "BL", FLOOR_PLATE_T, _pz1, "floor mount plate", 0, "FLOOR", _pz1, botf_bot + FP_JOINT_TOP_H - FP_FAR_FLANGE_H)
    fig.text(0.75, 0.668, f"┆   {fmt_dia(round(PIVOT_POST_OD))} pivot post continuous between the two views   ┆", fontsize=6, ha="center", color=DIM, **FONT)
    fig.text(0.75, 0.965, "VIEW B — SECTION (broken; looking along the rail axis)", fontsize=7, ha="center", fontweight="bold", color=ANNO, **FONT)

    # ── VIEW C — VERTICAL SECTION (X–Z through the bolt plane): bolt ↔ rail ↔ post clearance ──
    axC = fig.add_axes([0.30, 0.31, 0.46, 0.20]); axC.set_facecolor(BG); axC.axis("off"); axC.set_aspect("equal")
    rz0, rz1 = botf_bot, botf_bot + web                          # BL rail Z-span
    jt = rz0 + FP_JOINT_TOP_H
    fz0 = jt - FP_FAR_FLANGE_H
    x_l, x_r = PIVOT_X - 55, fx1 + 6
    axC.set_xlim(x_l, x_r); axC.set_ylim(fz0 - 30, rz1 + 30)
    wx0, wx1 = cx - FP_RAIL_FLANGE / 2, cx - FP_RAIL_FLANGE / 2 + FP_RAIL_WEB_T   # web X-span (at the −X back)
    fx = wx0 + FP_RAIL_FLANGE                                     # flange tip
    ft = FP_RAIL_WALL_T
    axC.add_patch(Rectangle((fx0, fz0), fx1 - fx0, FP_FAR_FLANGE_H, fc="#EFEFF3", ec=OUT, lw=0.9, zorder=1))   # flange plate behind
    axC.text(fx1 - 2, fz0 + 3, "flange plate (behind)", fontsize=4.6, ha="right", color=DIM, **FONT, zorder=2)
    # rail U-channel cross-section (web at back, flanges open +X toward film)
    hatch_rect(axC, wx0, rz0, wx1 - wx0, rz1 - rz0, color="#9DB4CC")   # web — 6061 Al aluminum tint
    hatch_rect(axC, wx0, rz1 - ft, fx - wx0, ft, color="#9DB4CC")      # top flange
    hatch_rect(axC, wx0, rz0, fx - wx0, ft, color="#9DB4CC")           # bottom flange
    axC.add_patch(Rectangle((cx - FP_STUB_SEAT_W / 2, rz0 - FP_CORNER_SEAT_T), FP_STUB_SEAT_W, FP_CORNER_SEAT_T, fc=C_PL, ec=OUT, lw=0.9, zorder=4))   # stub seat
    axC.add_patch(Rectangle((cx - FP_CORNER_SEAT_PLATE_T / 2, fz0), FP_CORNER_SEAT_PLATE_T, FP_STUB_GUSSET_H, fc=C_PL, ec=OUT, lw=0.8, zorder=4))        # gusset
    axC.text(cx + 1, (rz0 + rz1) / 2 - 10, "RAIL\n(butts\nplate)", fontsize=4.4, ha="center", va="center", color=OUT, **FONT, zorder=6)
    leader(axC, cx + FP_STUB_SEAT_W / 2, rz0 - FP_CORNER_SEAT_T / 2, fx1 + 4, rz0 - 6, "seat +\ngusset", ha="left", fs=4.6, color=OUT, font=FONT)
    axC.plot([cx - FP_RAIL_FLANGE / 2 - 8, cx + FP_RAIL_FLANGE / 2 + 8], [jt, jt], color=ANNO, lw=0.8, ls=(0, (4, 2)), zorder=6)
    leader(axC, cx + FP_RAIL_FLANGE / 2 + 6, jt, fx1 + 4, rz1 - 4, "TL + TR:\nCOPED\nto here", ha="left", fs=4.6, color=ANNO, font=FONT)
    # Ø89 pivot post (ghost, to the −X side)
    axC.add_patch(Circle((PIVOT_X, (rz0 + rz1) / 2), PIVOT_POST_OD / 2, fc=C_POST, ec=OUT, lw=0.8, ls=(0, (3, 2)), zorder=2))
    axC.text(PIVOT_X, (rz0 + rz1) / 2, f"Ø{fmt_in(PIVOT_POST_OD)}\nPOST", fontsize=4.6, ha="center", va="center", color=OUT, **FONT, zorder=3)
    for bxc in bxs:                                               # 4 M12 bolts (into page), washer ghosted
        for bzc in (jt - FP_JOINT_BOLT_EDGE - FP_FAR_BOLT_DZ, jt - FP_JOINT_BOLT_EDGE):
            axC.add_patch(Circle((bxc, bzc), M12_WASHER_OD / 2, fc="none", ec=C_BOLT, lw=0.6, ls=(0, (2, 1.5)), zorder=4))
            axC.add_patch(Circle((bxc, bzc), M12_D / 2, fc=C_BOLT, ec=OUT, lw=0.8, zorder=5))
    x_ov, clr = _farleft_stack_clear()
    draw_dim_h(axC, PIVOT_X + PIVOT_POST_OD / 2 - x_ov, PIVOT_X + PIVOT_POST_OD / 2, fz0 - 20, f"{fmt_mm(x_ov)} X overlap", fs=5.0, font=FONT, above=False)  # post edge vs left bolt shank: they miss in Yd
    draw_dim_h(axC, bxs[0], bxs[1], fz0 - 8, f"{fmt_mm(bxs[1] - bxs[0])} gauge", fs=5.2, font=FONT, above=False)
    axC.text(x_l, rz1 + 24, "VIEW C — VERTICAL SECTION (X–Z at the bolt plane)",
             fontsize=6.6, ha="left", fontweight="bold", color=ANNO, **FONT)
    axC.text(x_l - 6, rz1, f"The {fmt_dia(round(PIVOT_POST_OD))} post overlaps the X{fmt_num(bxs[0])}\nbolts in X but sits at another Yd.\n"
             f"True clearance (plan; heads inside,\nwasher + hex head proud of the flange):\n"
             f"  head → post {fmt_mm(clr['head'][0])}\n  head → {fmt_dia(PIVOT_HUB_OD)} hub {fmt_mm(clr['head'][1])}\n"
             f"(BL; the TL bolts are above the hub)\nFlange, seat + plate fabrication: Sheet F10",
             fontsize=5.4, ha="right", va="top", color=DIM, **FONT)

    # ── notes ──
    axN = fig.add_axes([0.05, 0.06, 0.90, 0.24]); axN.set_xlim(0, 100); axN.set_ylim(0, 100); axN.axis("off")
    draw_notes(axN, [
        "FAR-LEFT (REAR) FILM-RAIL BRACKET → FAR WALL (TL top + BL bottom, identical):",
        f"JOINT:  the ~{fmt_mm(yf - LEFT_CUT_YD)} stub sits on a gusseted SEAT ({FP_STUB_SEAT_L}mm long) welded to a {fmt_in(fl_t)} flange plate, 2× M8×12 flat-head down through its bottom flange into the tapped seat, its END butting the flange. "
        f"It is a cantilever off the far wall: the {fmt_dia(round(PIVOT_POST_OD))} pivot post stands beside it and carries no rail load.",
        f"WALL:  the flange + a {fmt_stock(ext_t)} EXTERIOR plate sandwich the corrugated wall, 4× M12×55 (91280A727) from INSIDE, through steel crush sleeves into the plate's own threads: {fmt_mm(FP_FAR_THREAD_ENG)} of thread, tip {fmt_mm(FP_FAR_EXT_T - FP_FAR_THREAD_ENG)} short of its outer face, so the cargo door folds back over it. Split + flat washer under the head, Loctite 243, {FP_FAR_BOLT_TORQUE} N·m. The bolts stand clear of the "
        f"{fmt_dia(round(PIVOT_POST_OD))} post on one side and the rack-back stop block on the other.",
        f"CONTAINER TOP SIDE RAIL (TL):  flange, bolts and the coped rail end stop {fmt_mm(FP_JOINT_RAIL_CLR)} under the ASSUMED rail underside (Z{fmt_num(TOP_RAIL_Z0)}); the cope starts {fmt_mm(FP_COPE_RAIL_CLR)} short of its assumed face (Yd {fmt_num(TOP_RAIL_YD0)}). "
        f"MEASURE the rail first: an underside down to Z{fmt_num(FP_TOP_RAIL_Z_MIN)} still leaves {fmt_mm(FP_JOINT_RAIL_MIN)}. The cope can't start further in — the top flange backs the far keeper roller at FP_Y.",
        f"INSTALL:  two people, the far cargo door swung clear: one holds the exterior plate, bedded in sealant, while the other starts the bolts from inside. Fill the four thread ends with sealant and wipe them flush. The same to take it off. Bolt both flanges to the wall BEFORE the pivot-post unit goes up — the post and the hub then stand in the way of the X{fmt_num(bxs[0])} bolts. The TL bolts sit below the pivot post's roof bracket ear (Hinged Panel Sheet 18 Detail F).",
    ], 10, 97, spacing=4.6, fs=7, title_fs=7.6, color=DIM, title_color=ANNO, font=FONT, width=60, wrap=125)

    ax_tb = fig.add_axes([0.02, 0.0, 0.96, 0.055]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET E8 OF E10", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Far-left (rear) rail bracket → far-wall attachment, clear of the container top side rail",
                scale_note="TO SCALE — SEE PANELS", doc_id="TBS-FM01 · Film Plane Mechanism", height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e8.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e8.png")

# ═══════════════════════════════════════════════════════════════════════════════
# Sheet E9 — Muslin magnetic mount: receptive strip on the ACM + threaded encased ceramic magnets
#
#   A (top-left):  Section through a side edge at a magnet
#   B (top-right): Plan of the top-left corner (strip, magnet pitch)
#   Notes (bottom): spec
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_e9():
    from tbs_constants import (
        FP_ANGLE_LEG, FP_ANGLE_T, DIBOND_T, MUSLIN_T, MUSLIN_CUT_W, MUSLIN_CUT_H,
        MAG_SPACING, MAG_D, MAG_H, MAG_STUD_L, MAG_STUD_D, MAG_KNOB_W, MAG_KNOB_L, MAG_INSET, MAG_TAPE_W, MAG_TAPE_T, MAG_TAPE_OUT,
        MAG_N_LONG, MAG_N_SHORT, MAG_N_TOTAL, MAG_TAPE_LEN,
    )
    C_TAPE = "#3C3C44"
    C_MAG = "#B03A2E"
    edge_x = edge_z = MUSLIN_FRAME_INSET         # frame edge → muslin edge, all four sides (muslin lies on the ACM)
    fig = plt.figure(figsize=(16, 9))
    fig.patch.set_facecolor(BG)

    # ── VIEW A — section through a side edge at a magnet (true scale, mm). x = in from the frame edge,
    #    y = toward the pinhole from the back of the ACM.
    ax = fig.add_axes([0.04, 0.42, 0.44, 0.48])
    ax.set_facecolor(BG); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-12, 140); ax.set_ylim(-30, 62)
    t = FP_ANGLE_T
    _rect(ax, 0, -t, FP_ANGLE_LEG, t, C_FRAME, z=4)                                 # flat leg behind the ACM
    _rect(ax, 0, -t, t, FP_ANGLE_LEG, C_FRAME, z=4)                                 # upstand toward the pinhole
    _rect(ax, t, 0, 120 - t, DIBOND_T, C_ACM, z=4)                                  # ACM backing
    tape_x0 = edge_x - MAG_TAPE_OUT
    _rect(ax, tape_x0, DIBOND_T, MAG_TAPE_W, MAG_TAPE_T, C_TAPE, z=5)               # receptive tape
    y_m = DIBOND_T + MAG_TAPE_T
    _rect(ax, edge_x, y_m, 120 - edge_x, MUSLIN_T, C_MUSLIN, z=6)                   # muslin
    mag_cx = edge_x + MAG_INSET
    y_c = y_m + MUSLIN_T
    _rect(ax, mag_cx - MAG_D / 2, y_c, MAG_D, MAG_H, C_MAG, z=7)                    # encased magnet
    _rect(ax, mag_cx - MAG_STUD_D / 2, y_c + MAG_H, MAG_STUD_D, MAG_STUD_L, C_STEEL, z=7)   # M6 stud
    _rect(ax, mag_cx - MAG_KNOB_W / 2, y_c + MAG_H, MAG_KNOB_W, MAG_KNOB_L, "#3A3A40", z=8)   # two-arm knob (65035K26)
    leader(ax, t, FP_ANGLE_LEG - 12, 14, 54, "frame angle (2×2×1/8in Al)", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax, 110, 1.5, 104, -10, f"ACM backing ({DIBOND_T}mm)", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax, tape_x0 + MAG_TAPE_W - 3, DIBOND_T + MAG_TAPE_T * 0.5, 70, 14,
           f"receptive strip, rubber + iron oxide ({fmt_mm(MAG_TAPE_W)})", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax, 120, y_m + MUSLIN_T / 2, 124, 26, "muslin", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax, mag_cx + MAG_D / 2, y_c + MAG_H / 2, 74, 28,
           f"encased ceramic magnet\n{fmt_dia(MAG_D)} × {fmt_mm(MAG_H)}", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax, mag_cx + MAG_KNOB_W / 2, y_c + MAG_H + MAG_KNOB_L - 4, 96, 44,
           f"two-arm knob on the M6 stud\n(65035K26, {MAG_KNOB_W}×{MAG_KNOB_L}mm)", fs=6, font=FONT, bbox=LBL_BG)
    # ACM → frame: M4 × FP_ACM_SCREW_L flat-head from the image side, head flush in the ACM under the receptive strip,
    # through a clearance hole in the flat leg (Sheet F8 C) into a nyloc behind it.
    from tbs_constants import FP_ACM_SCREW_IN, FP_ACM_NUT_H, FASTENERS
    scr, nut = FASTENERS["92010A222"], FASTENERS["93625A150"]
    m4, hd, hh = scr["d"], scr["head_d"], scr["head_h"]
    sx, s_top, s_bot = FP_ACM_SCREW_IN, DIBOND_T, DIBOND_T - FP_ACM_SCREW_L
    ax.add_patch(Rectangle((sx - nut["af"] / 2, -t - FP_ACM_NUT_H), nut["af"], FP_ACM_NUT_H, fc=C_STEEL, ec=OUT, lw=0.8, zorder=8))
    ax.add_patch(Rectangle((sx - m4 / 2, s_bot), m4, s_top - hh - s_bot, fc="white", ec=OUT, lw=0.7, zorder=9))
    ax.add_patch(Polygon([(sx - hd / 2, s_top), (sx + hd / 2, s_top), (sx + m4 / 2, s_top - hh), (sx - m4 / 2, s_top - hh)],
                         closed=True, fc="white", ec=OUT, lw=0.8, zorder=9))
    leader(ax, sx + m4 / 2, s_bot + 1, sx + MAG_D, s_bot - FP_ACM_SCREW_IN / 2,
           f"M4×{FP_ACM_SCREW_L} 18-8 Phillips flat-head, ACM → frame ({FP_ACM_SCREW_N}, top + sides): head flush\n"
           f"under the strip, THROUGH the flat leg (Sheet F8 C) into an M4\nnyloc behind it, {fmt_mm(FP_ACM_SCREW_TAIL)} tail past the nut. No tapping",
           fs=6, font=FONT, bbox=LBL_BG)
    draw_dim_h(ax, 0, edge_x, -22, f"{fmt_mm(edge_x)}", fs=6, font=FONT, above=False)
    draw_dim_h(ax, edge_x, mag_cx, -15, f"{MAG_INSET}mm", fs=6, font=FONT, above=False)
    draw_dim_h(ax, tape_x0, edge_x, -15, f"{MAG_TAPE_OUT}mm", fs=6, font=FONT, above=False)
    ax.text(58, 60, "VIEW A — SIDE EDGE AT A MAGNET (SECTION, 1:1 · mm)", ha="center", fontsize=8,
            fontweight="bold", color=ANNO, **FONT)

    # ── VIEW B — front elevation of the top-left corner (image face seen from the pinhole, X right, Z up, mm):
    #    tape under all edges, magnets at pitch ──
    ax2 = fig.add_axes([0.52, 0.42, 0.44, 0.48])
    ax2.set_facecolor(BG); ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_xlim(-60, 560); ax2.set_ylim(-470, 90)
    ax2.add_patch(Rectangle((-30, -440), 590, 470, fc=C_ACM, ec=C_FRAME, lw=2.0, zorder=2))   # ACM, frame edge at top-left
    mx, mz = -30 + edge_x, 30 - edge_z                                             # muslin corner
    ax2.add_patch(Rectangle((mx, -440), 590 - edge_x, mz + 440, fc=C_MUSLIN, ec="none", alpha=0.55, zorder=3))
    ax2.add_patch(Rectangle((mx - MAG_TAPE_OUT, mz - MAG_TAPE_W + MAG_TAPE_OUT), 590, MAG_TAPE_W, fc=C_TAPE, alpha=0.55, ec="none", zorder=4))
    ax2.add_patch(Rectangle((mx - MAG_TAPE_OUT, -440), MAG_TAPE_W, mz + MAG_TAPE_OUT + 440, fc=C_TAPE, alpha=0.55, ec="none", zorder=4))
    for i in range(4):
        ax2.add_patch(Circle((mx + MAG_INSET + i * MAG_SPACING, mz - MAG_INSET), MAG_D / 2, fc=C_MAG, ec=OUT, lw=0.6, zorder=6))
    for j in range(1, 3):
        ax2.add_patch(Circle((mx + MAG_INSET, mz - MAG_INSET - j * MAG_SPACING), MAG_D / 2, fc=C_MAG, ec=OUT, lw=0.6, zorder=6))
    draw_dim_h(ax2, mx + MAG_INSET, mx + MAG_INSET + MAG_SPACING, mz + 30, f"{MAG_SPACING}mm", fs=6, font=FONT)
    draw_dim_v(ax2, -48, mz - MAG_INSET - 2 * MAG_SPACING, mz - MAG_INSET - MAG_SPACING, f"{MAG_SPACING}mm", fs=6, font=FONT)
    draw_dim_h(ax2, -30, mx, mz + 30, f"{fmt_mm(edge_x)}", fs=6, font=FONT)
    leader(ax2, 300, -200, 280, -253, f"muslin (cut to the frame less {MUSLIN_FRAME_INSET}mm a side)", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax2, 400, mz - MAG_TAPE_W / 2 + MAG_TAPE_OUT, 420, mz + 40, "strip under the muslin edge", fs=6, font=FONT, bbox=LBL_BG)
    leader(ax2, 0, -400, 40, -420, "frame edge / ACM", fs=6, font=FONT, bbox=LBL_BG)
    ax2.text(250, 88, "VIEW B — TOP-LEFT CORNER (FRONT ELEVATION, FROM THE PINHOLE · mm)", ha="center", fontsize=8,
             fontweight="bold", color=ANNO, **FONT)

    ax_b = fig.add_axes([0.07, 0.11, 0.86, 0.27])
    ax_b.set_facecolor(BG); ax_b.set_xlim(0, 100); ax_b.set_ylim(0, 100); ax_b.axis("off")
    notes = [
        "MUSLIN MAGNETIC MOUNT — SPEC:",
        f"1. {MAG_N_TOTAL} threaded encased ceramic magnets ({fmt_dia(MAG_D)} × {fmt_mm(MAG_H)}, powder-coated steel case, M6 stud — McMaster 5819K127) at {MAG_SPACING}mm pitch on ALL FOUR muslin edges: {MAG_N_LONG} per top/bottom edge, {MAG_N_SHORT} per side (corners on the top/bottom count), {MAG_INSET}mm in from the muslin edge.",
        f"2. Magnet-receptive sheet (rubber + iron oxide, {fmt_mm(MAG_TAPE_T)}, McMaster 1086N12) cut into {fmt_mm(MAG_TAPE_W)} strips and bonded to the ACM under each edge ({MAG_TAPE_LEN/1000:.1f} m), running {MAG_TAPE_OUT}mm outboard of the muslin edge. The strip is rubber-faced and the magnets powder-coated, so no bare metal touches the sensitizer.",
        "3. Pull requirement: ≥7 N (1.6 lbf) per magnet on the receptive strip through one layer of muslin (film-clamp-mechanism-report.md §3.3). The 21 lbf rating is on bare iron in direct contact; pull-test a sample on the strip before buying the full set. A two-arm knob (McMaster 65035K26) on each stud places and lifts the magnet by feel.",
        f"4. Face-mounted: nothing wraps the frame edge, so the bottom (walkway) edge is held too. Magnet + knob stand {fmt_mm(MAG_H + MAG_KNOB_L)} proud of the muslin, toward the pinhole, inside the frame upstand.",
    ]
    draw_notes(ax_b, notes, 3, 96, spacing=6, fs=7.5, title_fs=8.5, pad_x=2,
               color=DIM, title_color=ANNO, font=FONT, width=94)

    ax_tb = fig.add_axes([0.04, 0.0, 0.92, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET E9 OF E10",
                drawing_title="MOVEABLE FILM PLANE",
                subtitle="Muslin magnetic mount — ACM on the frame, receptive strip + threaded encased ceramic magnets with knobs (section, corner elevation, spec)",
                scale_note="VIEW A 1:1 · VIEW B FRONT ELEVATION · mm",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-e9.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-e9.png")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F1 — CORNER ASSEMBLY (EXPLODED) + FASTENER SCHEDULE
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f1():
    reset_label_registry()
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — build sequence (one corner; the frame is hung last) ──────────────
    axA = fig.add_axes([0.05, 0.12, 0.42, 0.78]); axA.set_xlim(0, 100); axA.set_ylim(0, 100); axA.axis("off")
    draw_notes(axA, [
        "A — BUILD SEQUENCE (per corner ×4 unless noted):",
        "1. Wall seats: bolt the wall-seat saddles (F9), the far-left flanges (F10, before the hinged panel's pivot-post unit) and the BR combined plates (F11) through the walls, M12 + crush sleeves.",
        "2. Depth rails (F2): screw the right rails and the left stubs to their seats; seat the left lift-outs (near dowels, far L) + thumb-screw (F9/F10).",
        "3. Skate carriage (F3): axles, rollers, washers and circlips on the carriage plate; set it on the rail, fit the guide bracket through the channel opening (Detail G, M5 into the J1 spacer — fit the spacer first), match-drill the lips against the guides for 0.1–0.2mm play (F2 Detail L), then fit the rail brakes (toggle at BL + BR, star knob at TR, none at TL).",
        "4. Cross-slide (F4, F5): bolt the Z way to the carriage plate (J1, M8); fit the Z carriage with its welded X way (J2), then the X carriage; set the gibs and the way end stops.",
        "5. Hanger (F6): screw it into the X-carriage notch (M5 flat-head); run the rod end's ½-20 shank through its Ø13 hole, a jam nut each side, finger-tight.",
        "6. Frame corner (F7, F8, F12): bolt the gusset to the 6061 frame (J5), the clevis U to the gusset (flush M6), and pin the rod end into the clevis with the ½-13 bolt.",
        "7. Set each corner's depth on the shank jam nuts, then torque them (Loctite 243); fit the ACM backing (F8).",
        "Parts list: film-plane-mechanism-report.md §9 (parts registry). How it works: Sheets E1–E10.",
    ], 1, 98, 3.6, fs=6.4, title_fs=7.6, color=DIM, title_color=ANNO, font=FONT, width=90, wrap=74)

    # ── View B — fastener schedule ─────────────────────────────────────────────
    axB = fig.add_axes([0.52, 0.12, 0.45, 0.78]); axB.set_xlim(0, 100); axB.set_ylim(0, 100); axB.axis("off")
    axB.text(0, 99, "B — CORNER FASTENER SCHEDULE", fontsize=7.6, fontweight="bold", color=OUT, ha="left", **FONT)
    cols = [(0, "FASTENER"), (20, "JOINT"), (56, "QTY"), (68, "GRADE"), (84, "EDGE / SHEET")]
    hdr_y = 92
    for cx, t in cols:
        axB.text(cx, hdr_y, t, fontsize=5.8, fontweight="bold", color=OUT, ha="left", **FONT)
    axB.plot([0, 100], [hdr_y - 2, hdr_y - 2], color=OUT, lw=0.8)
    rows = [
        (f"M4×{FP_CLAMP_SCREW_L} hex, tapped ledge", "toggle-clamp base → seat angle (BL, BR)", "2", "18-8", "Sheet F3"),
        (f"M6×{SKATE_AXLE_SCREW_L} flat-head", "axle → carriage plate (flush)", "4", "A4", "Sheet F3"),
        (f"M4×{FP_BRAKE_SEAT_SCREW_L} flat-head", "brake seat → carriage plate (flush)", "2", "18-8", "Sheet F3"),
        ("DIN 471 Ø10 + washer", "axle free end → roller", "4", "SS", "Sheet F3"),
        (f"M4×{FP_GUIDE_SCREW_L} flat-head", "guide bracket → plate → J1 spacer (flush)", f"{len(FP_GUIDE_SCREW_Z)}", "18-8", "Sheet F3"),
        ("6001-2RS on Ø12 pin", "guide rollers (pin 638 + ring 641, bonded)", "2", "440C / 304", "Sheet F3"),
        (f"M3×{FP_LIP_SCREW_L} flat-head", "rail lips → flanges (flush)", f"{2 * sum(len(lip_screw_yds(*q)) for q in lip_pieces(True))}/left rail", "18-8", "Sheet F2"),
        ("M6×10 flat-head + nut", "J5 corner gusset → 6061 frame (flush press nut)", "4", "18-8", f"{fmt_mm(CORNER_PLATE_HOLE_EDGE)} · Sh F7"),
        (f"M8×{FP_J1_SCREW_L} flat-head", "J1 carriage → J1 spacer (flush)", f"{len(FP_J1_SCREW_Z)}", "18-8", "Sheet F3/F4"),
        ("M6×12 flat-head", "Z bar → J1 spacer (flush)", f"{len(FP_ZBAR_SCREW_Z)}", "A4", "Sheet F4"),
        (f"{J2_FILLET}mm fillet weld", "J2 X way → Z carriage", "all round", "308L", "Sheet F5"),
        ("M5 flat-head", "hanger → X carriage notch", "2", "304", "Sheet F6"),
        ("M6 clamping lever", "X / Z slide lock (BL, BR)", "1–2", f"stud cut {fmt_mm(FP_LOCK_STUD_L)}", "Sheet F5"),
        ("½-13 bolt + nyloc", "rod end → clevis (tilt axis)", "1", "Gr 5 / 18-8", "Sheet F12"),
        ("M6×25 flat-head + nyloc", "clevis U → gusset (flush)", "2", "18-8", "Sheet F12"),
        ("M6×8 set screw, flat tip", "way end stops (Z ×2, X ×1)", "3", "18-8", "Sheet F4"),
        (f"M6×{FP_GIB_SCREW_L} set screw, flat tip", "X-carriage gib adjusters", f"{FP_GIB_SCREW_N}", "18-8", "Sheet F5"),
        ("M12×75, sleeve, 2 shims", "right wall-seat saddle → wall", "4/seat", "8.8 zinc", "Sheet F9"),
        ("M12×70 countersunk, sleeve", "near left saddle → wall", "4/seat", "10.9 zinc", "Sheet F9"),
        ("M12×55 + sleeve", "far-left flange → tapped exterior plate", "4/brkt", "8.8", "Sheet F10"),
        ("M12 + sleeve", "BR combined plate → wall", "4/plate", "8.8 zinc", "Sheet F11"),
        ("M8×12 flat-head", "rail end → seat (flush)", "2/end", "18-8", "Sheet F9/F10/F11"),
        (f"M3×{FP_RACK_STOP_SCREW_L} flat-head", "rack-back stop → rail web (flush)", "2/rail", "18-8", "Sheet F2"),
        (f"M4×{FP_ACM_SCREW_L} flat-head + nyloc", "ACM → frame leg, through (head flush)", f"{FP_ACM_SCREW_N} total", "18-8", "Sheets F8 C / E9 A"),
        (f"M6×{FP_BRIDGE_SCREW_L} flat-head", "stub → lift-out L bracket, tapped (flush)", "2/brkt", "A4", "Sheet F10"),
        ("Ø8×20 dowel, pressed", "lift-out: saddle seat → rail (near end)", "2/rail", "18-8", "Sheet F9/F10"),
        ("M6×10 thumb screw", "seat gusset → web · L → bottom flange (tapped)", "2/rail", "plastic/SS", "Sheet F9/F10"),
    ]
    ry = hdr_y - 6
    for fastener, joint, qty, grade, ref in rows:
        axB.text(0, ry, fastener, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(20, ry, joint, fontsize=5.6, color=DIM, ha="left", **FONT)
        axB.text(56, ry, qty, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(68, ry, grade, fontsize=5.6, color=OUT, ha="left", **FONT)
        axB.text(84, ry, ref, fontsize=5.4, color="#777", ha="left", **FONT)
        ry -= 3.3
    axB.plot([0, 100], [ry + 2, ry + 2], color=OUT, lw=0.6)
    axB.text(0, ry - 3, "QTY = per corner unless noted. GRADE: 304 SS is the wet-zone default (no chloride → 316",
             fontsize=5.2, color=DIM, ha="left", **FONT)
    axB.text(0, ry - 6, "unneeded); the M12 wall seats are structural steel behind the wall. All edge distances",
             fontsize=5.2, color=DIM, ha="left", **FONT)
    axB.text(0, ry - 9, "confirmed against check_interference.py --bolts (precision/catalog fits exempt from 1.5×D).",
             fontsize=5.2, color=DIM, ha="left", **FONT)

    ax_tb = fig.add_axes([0.05, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F1 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Corner build sequence + every corner fastener",
                scale_note="Schematic",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f1.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f1.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F2 — DEPTH RAIL (3×1½ 6061-T6 Al U-channel) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f2():
    reset_label_registry()
    W, D, t = FP_RAIL_FLANGE, FP_RAIL_WEB, FP_RAIL_WALL_T
    ef_t = FP_RAIL_END_FLANGE_T
    # (piece, qty, cut length, [(distance, from end 'L'|'R', flange 'top'|'bot', Ø, label)])
    br_csk = [(d, e, "bot", 9, None) for e in ("L", "R") for d in FP_BR_SEAT_SCREW_YD]
    dz_ = FP_SADDLE_RAIL_END - FP_CORNER_SEAT_PLATE_T                                 # the saddle's hole stations run from its back-plate face; the rail end butts the upstand
    near_pins, near_thumb = [d - dz_ for d in FP_LIFT_NEAR_PIN_YD], FP_LIFT_NEAR_THUMB_YD - dz_
    cuts = [
        ("BR — bottom-right rail", 1, C_WID - 2 * WALKWAY_WIDE_BRACKET_T,
         br_csk[:1] + [(d, e, f, dd, None) for d, e, f, dd, _ in br_csk[1:]]),
        ("TR — top-right rail", 1, C_WID - 2 * FP_SADDLE_RAIL_END, list(br_csk)),
        ("BL/TL — left REMOVABLE", 2, LEFT_CUT_YD - FP_SADDLE_RAIL_END,
         [(d, "L", "bot", FP_LIFT_PIN_D + 0.2, "dwl") for d in near_pins]
         + [(near_thumb, "L", "web", 9, "nut")]
         + [(-FP_LIFT_THUMB_YD, "R", "bot", 5.0, "tap")]),
        ("BL/TL — left STUB", 2, (C_WID - ef_t) - LEFT_CUT_YD,
         [(y, "L", "bot", 6.6, None) for y in FP_BRIDGE_SCREW_YD_BOT] + [(d, "R", "bot", 9, None) for d in FP_BR_SEAT_SCREW_YD]),
    ]
    k_far, k_near = FP_RAIL_COPE_YD - ef_t, FP_RAIL_COPE_YD - FP_SADDLE_RAIL_END      # cope lengths: TL stub far end · every saddle end
    copes = {"TR": (k_near, k_near), "REMOVABLE": (k_near, 0), "STUB": (0, k_far)}     # TR both ends; TL only on the left pieces
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — cut list: each piece in side elevation (web face), length compressed; single part → monochrome ──
    axA = fig.add_axes([0.06, 0.36, 0.88, 0.56]); axA.axis("off")
    pitch = D + 120
    axA.set_xlim(-430, C_WID + 120); axA.set_ylim(-80, len(cuts) * pitch + 10)
    nut_z = FP_LIFT_THUMB_Z                               # tapped thumb-screw hole above the rail's bottom face
    web_stock = round(D / 25.4 * 16) / 16 * 25.4           # the 3in channel's true web (FP_RAIL_WEB carries it rounded)
    grp_txt = {"dwl": f"{fmt_dia(FP_LIFT_PIN_D + 0.2)} THRU the BOTTOM flange, {FP_LIFT_PIN_DX}mm inboard of its centerline ({fmt_dia(FP_LIFT_PIN_D)} dowels in the saddle seat, F9)",
               }
    for i, (name, qty, L, feats) in enumerate(cuts):
        y0 = (len(cuts) - 1 - i) * pitch
        axA.add_patch(Rectangle((0, y0), L, D, fc="white", ec=OUT, lw=1.3, zorder=3))
        axA.plot([0, L], [y0 + D - t] * 2, color=OUT, lw=0.6, zorder=4)            # flange edges (seen edge-on)
        axA.plot([0, L], [y0 + t] * 2, color=OUT, lw=0.6, zorder=4)
        kk = next((v for q, v in copes.items() if q in name), (0, 0))
        tl_only = "STUB" in name or "REMOVABLE" in name
        for k, xe, sgn in ((kk[0], 0, 1), (kk[1], L, -1)):                          # end cope: top flange + upper web cut away
            if k:
                cope = [(xe, y0 + FP_JOINT_TOP_H), (xe + sgn * k, y0 + FP_JOINT_TOP_H), (xe + sgn * k, y0 + D)]
                axA.plot(*zip(*cope), color=OUT, lw=1.0, ls=(0, (4, 2)) if tl_only else "-", zorder=6)
                if not tl_only:
                    axA.add_patch(Rectangle((min(xe - sgn * 6, xe + sgn * k), y0 + FP_JOINT_TOP_H), k + 6, FP_RAIL_COPE_D + 4, fc="white", ec="none", zorder=5))
        axA.text(-410, y0 + D / 2, f"{name}\n{qty} OFF", fontsize=6.2, fontweight="bold", color=OUT, ha="left", va="center", **FONT)
        draw_dim_h(axA, 0, L, y0 - 12, f"CUT {fmt_mm(L)}", fs=6.0, font=FONT, above=False)
        draw_dim_v(axA, -50, y0, y0 + D, fmt_stock(web_stock), fs=5.6, font=FONT)   # purchased 3in channel: the web on every piece
        dims_done = {}
        if "REMOVABLE" in name:                            # too dense at this compression — dimensioned in DETAILS N + F below
            for d, end, fl, dia, tag in feats:
                x = d if end == "L" else L - d
                axA.plot([x] * 2, [y0 - 6, y0 + D + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=5)
            axA.text(L / 2, y0 + D / 2, "holes: see DETAIL N (near end) + DETAIL F (cut end) below", fontsize=5.6, color=DIM, ha="center", va="center", **FONT)
            feats = []
        for d, end, fl, dia, tag in sorted(feats, key=lambda f: f[0]):   # holes run through a flange — hidden lines in this view
            x = d if end == "L" else L - d
            fy0, fy1 = (y0 + D - t, y0 + D) if fl == "top" else (y0, y0 + t)
            for dx in (-dia / 2, dia / 2):
                axA.plot([x + dx] * 2, [fy0, fy1], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
            axA.plot([x] * 2, [fy0 - 6, fy1 + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=5)
            dy = (y0 + D + 14) if fl == "top" else (y0 - 34)
            key = (end, fl)
            ref = 0 if end == "L" else L
            k = dims_done.get(key, 0)
            draw_dim_h(axA, min(ref, x), max(ref, x), dy - (22 * k if fl == "bot" else -22 * k), f"{d}mm", fs=5.0, font=FONT,
                       above=(fl == "top"))
            dims_done[key] = k + 1
        for dia in (9, 6.6):
            csk = [f for f in feats if f[4] is None and f[3] == dia]
            if not csk:
                continue
            f0 = csk[0]; x0 = f0[0] if f0[1] == "L" else L - f0[0]
            size = "M8: Ø9, 90° csk Ø18" if dia == 9 else "M6: Ø6.6, 90° csk Ø12.4"
            if "STUB" in name:
                tx, ty = (L + 60, y0 + D - 22) if dia == 9 else (60, y0 + D + 24)
            else:
                tx, ty = 420, y0 - 50
            leader(axA, x0, y0, tx - 250, ty,
                   f"{len(csk)}× {size} — BOTTOM flange, countersunk from INSIDE the channel (flush)",
                   ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG, **(dict(relpos=(0, 0)) if "STUB" in name else {}))

    # ── DETAIL K — the end cope, web face, true scale (saddle end; the TL stub's end differs only in length) ──
    axK = fig.add_axes([0.60, 0.427, 0.30, 0.078]); axK.set_aspect("equal"); axK.axis("off")
    xK = 110
    axK.set_xlim(-34, xK + 150); axK.set_ylim(-8, D + 22)
    axK.add_patch(Polygon([(0, 0), (xK, 0), (xK, D), (k_near, D), (k_near, FP_JOINT_TOP_H), (0, FP_JOINT_TOP_H)], closed=True, fc="white", ec=OUT, lw=1.2, zorder=3))
    axK.plot([k_near, 0, 0], [D, D, FP_JOINT_TOP_H], color=DIM, lw=0.6, ls=(0, (4, 2)), zorder=3)
    axK.plot([0, xK], [t, t], color=OUT, lw=0.6, zorder=4); axK.plot([k_near, xK], [D - t, D - t], color=OUT, lw=0.6, zorder=4)
    draw_dim_h(axK, 0, k_near, D + 6, fmt_mm(k_near), fs=4.8, font=FONT)
    draw_dim_v(axK, -8, 0, FP_JOINT_TOP_H, fmt_mm(FP_JOINT_TOP_H), fs=4.8, font=FONT)
    draw_dim_v(axK, -8, FP_JOINT_TOP_H, D, fmt_mm(FP_RAIL_COPE_D), fs=4.8, font=FONT)
    leader(axK, k_near, FP_JOINT_TOP_H, xK + 8, D - 18, f"Ø6 drill first, saw to it, file square.\n{fmt_mm(k_near)} long at a saddle (TR both ends, TL removable\nnear end) · {fmt_mm(k_far)} at the TL stub's far end", ha="left", fs=4.6, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    axK.set_title("DETAIL K — END COPE, top rails only (true scale)", fontsize=6.6, fontweight="bold", color=OUT, loc="left", **FONT)

    # ── DETAILS — the left REMOVABLE's two ends, web face, true scale ──
    remL = LEFT_CUT_YD - FP_SADDLE_RAIL_END
    def _rem_detail(rect, title, x0, x1, holes, web=None):
        ax = fig.add_axes(rect); ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(x0 - 20, x1 + 40); ax.set_ylim(-46, D + 26)
        xa, xb = max(x0, 0), min(x1, remL)
        ax.add_patch(Rectangle((xa, 0), xb - xa, D, fc="white", ec=OUT, lw=1.2, zorder=3))
        for xx in (x0, x1):
            if 0 < xx < remL:                              # break line where the rail continues
                ax.plot([xx, xx], [-3, D + 3], color=OUT, lw=0.6, ls=(0, (6, 2)), zorder=4)
        for yy in (t, D - t):
            ax.plot([xa, xb], [yy] * 2, color=OUT, lw=0.6, zorder=4)
        ref = 0 if x0 <= 0 else remL
        for k, (x, dia, lbl) in enumerate(sorted(holes, key=lambda h: abs(h[0] - ref))):
            for dx in (-dia / 2, dia / 2):
                ax.plot([x + dx] * 2, [0, t], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
            ax.plot([x] * 2, [-6 - 8 * k, t + 4], **WIT)
            draw_dim_h(ax, min(ref, x), max(ref, x), -6 - 16 * k, f"{fmt_mm(abs(x - ref))}", fs=4.6, font=FONT, above=False)
        if web:
            wz = nut_z
            draw_circle(ax, web, wz, 3, lw=0.9, color=OUT, zorder=6)
            draw_circle(ax, web, wz, 2.5, lw=0.5, color=OUT, zorder=6)                       # tapped: major + minor
            ax.plot([web] * 2, [wz, D + 8], **WIT)
            draw_dim_h(ax, web, ref, D + 8, f"{fmt_mm(abs(ref - web))}", fs=4.6, font=FONT)
            draw_dim_v(ax, ref - 8, 0, wz, f"{wz}mm", fs=4.6, font=FONT, right=False)
        ax.set_title(title, fontsize=6.6, fontweight="bold", color=OUT, loc="left", **FONT)
        return ax
    nh = [(d, FP_LIFT_PIN_D + 0.2, "dwl") for d in near_pins]
    axN = _rem_detail([0.18, 0.265, 0.36, 0.15], "DETAIL N — REMOVABLE near end (true scale)", -10, 90, nh, web=near_thumb)
    leader(axN, near_pins[1], t, 100, 18, grp_txt["dwl"].replace(" THRU", "\nTHRU").split(" (")[0] + "\n(near end only)", ha="left", fs=4.4, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    leader(axN, near_thumb + 3, FP_LIFT_THUMB_Z + 3, 100, D - 4, "M6×1 tapped THRU the web\n(thumb screw, as Detail F)", ha="left", fs=4.4, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    axF = _rem_detail([0.58, 0.265, 0.36, 0.15], "DETAIL F — REMOVABLE cut end (true scale)", remL - 80, remL + 10, [(remL + FP_LIFT_THUMB_YD, 5.0, "tap")])
    leader(axF, remL + FP_LIFT_THUMB_YD, t, remL + 22, D - 14, f"M6×1 tapped THRU the BOTTOM flange (Ø5 drill),\n{-FP_LIFT_FAR_THUMB_X}mm toward the web from its centerline —\nthe thumb screw comes up through the L (F10);\nno far dowel", ha="left", fs=4.4, color=OUT, font=FONT, bbox=LBL_BG)
    # ── DETAIL S — RACK-BACK HARD STOP (one per rail, far end): 6061 block + bonded UHMW face; S1 = face view (X × Z) from the
    #    pinhole side, S2 = plan (X × Yd). Web end at x 0. ──
    axS = fig.add_axes([0.005, 0.262, 0.15, 0.135]); axS.set_aspect("equal"); axS.axis("off")
    sL, sH, sT, uT = FP_RACK_STOP_L, FP_RACK_STOP_H, FP_RACK_STOP_T, XSLIDE_UHMW_T
    s2 = -(2 * sT + uT + FP_RACK_PACKER_T) - 20                                          # S2 datum (plan) below S1
    axS.set_xlim(-22, sL + 16); axS.set_ylim(s2 - 22, sH + 14)
    axS.add_patch(Rectangle((0, 0), sL, sH, fc="white", ec=OUT, lw=1.1, zorder=3))
    for dz in (-FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_SCREW_DZ):
        zh = sH / 2 + dz
        for e in (-FP_RACK_STOP_SCREW_TAP_D / 2, FP_RACK_STOP_SCREW_TAP_D / 2):
            axS.plot([0, FP_RACK_STOP_SCREW_DEPTH], [zh + e] * 2, color=OUT, lw=0.5, ls=(0, (2, 1.5)), zorder=4)
    axS.plot([-4, sL + 4], [sH / 2] * 2, color=DIM, lw=0.4, ls=(0, (6, 2, 1, 2)), zorder=2)
    draw_dim_h(axS, 0, sL, sH, fmt_mm(sL), fs=4.4, font=FONT)
    draw_dim_v(axS, sL, 0, sH, fmt_mm(sH), fs=4.4, font=FONT, right=True)
    draw_dim_v(axS, 0, sH / 2 - FP_RACK_STOP_SCREW_DZ, sH / 2 + FP_RACK_STOP_SCREW_DZ, fmt_mm(2 * FP_RACK_STOP_SCREW_DZ), fs=4.4, font=FONT)
    axS.add_patch(Rectangle((0, s2), sL, uT, fc="white", ec=OUT, lw=1.0, hatch="....", zorder=3))
    axS.add_patch(Rectangle((0, s2 + uT), sL, sT, fc="white", ec=OUT, lw=1.1, zorder=3))
    axS.add_patch(Rectangle((0, s2 + uT + sT), sL, sT, fc="white", ec=OUT, lw=1.1, zorder=3))                       # second piece
    axS.add_patch(Rectangle((0, s2 + uT + 2 * sT), sL, FP_RACK_PACKER_T, fc="white", ec=OUT, lw=0.8, zorder=3))      # packer
    draw_dim_v(axS, sL, s2, s2 + uT, fmt_mm(uT), fs=4.0, font=FONT, right=True)
    draw_dim_v(axS, sL + 9, s2 + uT, s2 + uT + sT, fmt_in(sT), fs=4.0, font=FONT, right=True)
    axS.text(0, s2 - 15, f"S2 plan: UHMW (dotted) faces the pinhole; 2× M3 tapped {FP_RACK_STOP_SCREW_DEPTH}mm deep;\nsecond ¼in piece + filed 1/16in packer behind (TR: packer only)", fontsize=4.0, color=OUT, va="top", **FONT)
    axS.set_title("DETAIL S — RACK-BACK STOP ×4", fontsize=6.0, fontweight="bold", color=OUT, loc="left", **FONT)
    # ── DETAIL L — RAIL LIPS (fab, all 4 rails): ¼in square 6061 bar at the toe of the bottom flange (M3 up from below) and
    #    hanging under the top flange (M3 down from the top); the guide rollers run between each lip and the web. Section X × Z
    #    in rail-centre coordinates (x 0 = rail centreline, z 0 = web centre), true scale; the web side is broken off. ──
    axL = fig.add_axes([0.675, 0.095, 0.115, 0.175]); axL.set_aspect("equal"); axL.axis("off")
    toe, T, b, hw = FP_RAIL_FLANGE / 2, FP_RAIL_WALL_T, FP_LIP_BAR, FP_RAIL_WEB / 2
    wi = -FP_RAIL_FLANGE / 2 + FP_RAIL_WEB_T
    axL.set_xlim(wi - 7, toe + 8); axL.set_ylim(-hw - 9, hw + 9)
    axL.add_patch(Rectangle((wi - FP_RAIL_WEB_T, -hw), FP_RAIL_WEB_T, 2 * hw, fc="white", ec=OUT, lw=1.0, hatch="////", zorder=3))   # web
    for zf in (-hw, hw - T):                                                                            # flanges (cut)
        axL.add_patch(Rectangle((wi, zf), toe - wi, T, fc="white", ec=OUT, lw=1.0, hatch="////", zorder=3))
    xs = FP_LIP_X_IN + b / 2
    for z0, sgn in ((-hw + T, 1), (hw - T - b, -1)):                                                   # the lip bars + their M3 flat-heads
        axL.add_patch(Rectangle((FP_LIP_X_IN, z0), b, b, fc="white", ec=OUT, lw=1.2, zorder=4))
        zh = -hw if sgn > 0 else hw                                                                     # head flush on the flange's outer face
        axL.add_patch(Polygon([(xs - 3.25, zh), (xs + 3.25, zh), (xs + 1.5, zh + sgn * 1.75), (xs + 1.5, zh + sgn * FP_LIP_SCREW_L),
                               (xs - 1.5, zh + sgn * FP_LIP_SCREW_L), (xs - 1.5, zh + sgn * 1.75)], closed=True, fc="#D8D8D8", ec=OUT, lw=0.6, zorder=5))
    for zg in (FP_GUIDE_Z_BOT, FP_GUIDE_Z_TOP):                                                         # guide rollers (dashed)
        axL.add_patch(Rectangle((wi + FP_GUIDE_PLAY_NOM / 2, zg - FP_GUIDE_W / 2), FP_GUIDE_OD, FP_GUIDE_W, fc="none", ec=C_GUIDE, lw=0.8, ls=(0, (3, 1.5)), zorder=6))
    draw_dim_h(axL, FP_LIP_X_IN, toe, hw + 2, fmt_stock(b), fs=4.0, font=FONT)
    draw_dim_h(axL, wi, FP_LIP_X_IN, -hw - 4, f"{fmt_mm(FP_GUIDE_PLAY_NOM + FP_GUIDE_OD)} web → lip", fs=4.0, font=FONT, above=False)
    axL.set_title("DETAIL L — RAIL LIPS ×12 (2 per rail)", fontsize=6.0, fontweight="bold", color=OUT, loc="left", **FONT)
    near = {"BR": WALKWAY_WIDE_BRACKET_T, "TR": FP_SADDLE_RAIL_END, "removable": FP_SADDLE_RAIL_END, "stub": LEFT_CUT_YD}
    rows = [("BR", lip_pieces(False)[0], near["BR"]), ("TR", lip_pieces(False)[0], near["TR"]), ("BL/TL removable", lip_pieces(True)[0], near["removable"]),
            ("BL/TL stub", lip_pieces(True)[1], near["stub"])]
    lines = [f"{fmt_in(b)} sq 6061-T6 bar, outer face on the toe; one lip on",
             "the bottom flange, one under the top flange (dashed =",
             "the guide rollers). Each rail: 2 identical lips —",
             "start from the rail's near end · length · M3 screws",
             f"({FP_LIP_SCREW_END}mm in from each end, ≤{FP_LIP_SCREW_PITCH}mm apart):"]
    for nm, (y0, y1), yr in rows:
        yds = lip_screw_yds(y0, y1)
        sp_ = (yds[-1] - yds[0]) / max(1, len(yds) - 1)
        lines.append(f" {nm}: {fmt_mm(y0 - yr)} · {fmt_mm(y1 - y0)} · {len(yds)}× @ {fmt_mm(sp_)}")
    lines += ["Flange: Ø3.4 thru, 90° csk Ø6.5 on its OUTER face",
              "(bottom: underside, top: top face) — heads flush.",
              "Bar: tap M3×0.5 thru;",
              f"M3×{FP_LIP_SCREW_L} 18-8 flat-heads, Loctite 222. Left rails: each piece",
              f"stops {FP_LIP_JOINT_GAP}mm short of the cut.",
              "MATCH-DRILL AT ASSEMBLY: skate on the rail, guides fitted;",
              f"clamp each lip against its guide over a {sum(FP_GUIDE_PLAY_SET) / 2:g}mm feeler, drill",
              f"Ø2.5 through flange + bar, open + csk the flange → guide play",
              f"{FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g}mm. Repeat along the travel (move the skate)."]
    fig.text(0.778, 0.262, "\n".join(lines), fontsize=4.2, color=DIM, ha="left", va="top", **FONT)
    axA.text(-430, len(cuts) * pitch - 30, "A — CUT LIST  (web face; length compressed — section = 795M51 catalog profile, no fab)",
             fontsize=7.6, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.06, 0.035, 0.88, 0.22]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "DEPTH RAIL — 6 PIECES from 4 sticks (one stick per corner; the left stick yields its removable + stub):",
        "GENERAL TOL: cut length ±1.0mm, ends square ±0.5°, deburr; holes ±0.3mm on the flange centerline; countersinks flush or 0.2mm below.",
        f"1. Section: 3×1½in 6061-T6 aluminum U-channel — web {fmt_stock(FP_RAIL_WEB)} × flange {fmt_stock(FP_RAIL_FLANGE)} × "
        f"{FP_RAIL_WALL_T / 25.4:.2f}in ({fmt_mm(FP_RAIL_WALL_T)}) legs, {FP_RAIL_WEB_T / 25.4:.2f}in ({fmt_mm(FP_RAIL_WEB_T)}) base. Grainger 795M51, 8 ft ({FP_RAIL_STOCK_LEN}mm) sticks.",
        f"2. Cut lengths are wall-to-wall less the end hardware: BR less 2× combined corner plate {fmt_in(WALKWAY_WIDE_BRACKET_T)} "
        f"(no end flange). Every rail END screwed to a seat (BR, TR both ends) takes 2× M8 flat-head "
        f"DOWN through the bottom flange into the tapped seat (F9 / F11); TR less 2× saddle back-plate + upstand, {fmt_mm(FP_SADDLE_RAIL_END)} (Sheet F9); the left rail is "
        f"cut at Yd {LEFT_CUT_YD} into a REMOVABLE (near saddle → cut) and a fixed STUB (cut → far flange, 2× M8 down into its seat, Sheet F10); the REMOVABLE drops "
        "onto 2× Ø8 dowels at its near end and its cut end rests on the L bracket; its thumb screws thread into an M6 tap in the web (near, Detail N) and in the bottom flange (far, Detail F).",
        "3. The left skate parks on the STUB and rolls across the cut when focusing closer — the L bracket (F10) carries the removable's end "
        "level with the stub and its upright stands against both webs, holding the two pieces in line; nothing stands proud inside the channel at the joint (thumb-screw tip under the roller track).",
        f"4. RACK-BACK STOP (Detail S, every rail's far end): ¼ × 1in 6061 bar cut {fmt_mm(FP_RACK_STOP_L)}, trimmed to {fmt_mm(FP_RACK_STOP_H)} tall, {fmt_mm(XSLIDE_UHMW_T)} UHMW bonded on the pinhole face. "
        f"Rack the skate to FP_Y, butt the block's UHMW face on the carriage plate's far edge (block centre {fmt_mm(FP_RACK_STOP_ZC)} above the web centerline — the load rollers pass beneath, the keepers above; end on the web), "
        f"match-drill 2× {fmt_dia(FP_RACK_STOP_SCREW_CLR_D)} through the web at ±{FP_RACK_STOP_SCREW_DZ}mm about the block centre, countersink the web's outer face, M3×{FP_RACK_STOP_SCREW_L} flat-heads flush. FP_Y is then the focus datum. Pack the block out to the steel at the wall (second ¼in piece + a packer filed to fit; TR packer only).",
        f"5. END COPE (Detail K) — TR both ends, TL removable near end, TL stub far end; the BL pieces and BR are NOT coped (dashed on the left pieces). Cut the top flange and the upper {fmt_mm(FP_RAIL_COPE_D)} of web back to {fmt_mm(FP_RAIL_COPE_YD)} from the wall: "
        f"the rail end passes under the container's top side rail. MEASURE that rail first (Sheet E8).",
    ], 10, 98, 3.6, fs=6.2, title_fs=6.8, color=DIM, width=55, wrap=140, font=FONT)

    ax_tb = fig.add_axes([0.06, 0.012, 0.88, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F2 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Depth rail (3×1½in 6061-T6 U-channel) — cut list: 6 pieces + dowel, tapped + countersunk screw holes",
                scale_note="A length compressed (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f2.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f2.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F3 — ACETAL SKATE (4-wheel) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f3():
    reset_label_registry()
    C_BOLT = "#3A3A42"
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — SKATE AXLE (Ø10 304, turned): M6 tapped plate end, DIN 471 groove free end; single part → monochrome ──
    axA = fig.add_axes([0.04, 0.66, 0.38, 0.26]); axA.set_aspect("equal"); axA.axis("off")
    axA.set_xlim(-14, 56); axA.set_ylim(-34, 30)
    r = SKATE_AXLE_OD / 2
    for yc, Lx, nm in ((12, SKATE_AXLE_LEN, "LOAD axle ×8"), (-14, SKATE_KEEPER_AXLE_LEN, "KEEPER axle ×8")):
        g0 = Lx - SKATE_AXLE_END - 1.1                       # groove start from the plate end (DIN 471 groove m = 1.1 for the 1.0 clip)
        prof = [(0, yc - r), (g0, yc - r), (g0, yc - 4.8), (g0 + 1.1, yc - 4.8), (g0 + 1.1, yc - r), (Lx, yc - r),
                (Lx, yc + r), (g0 + 1.1, yc + r), (g0 + 1.1, yc + 4.8), (g0, yc + 4.8), (g0, yc + r), (0, yc + r)]
        axA.add_patch(Polygon(prof, closed=True, fc="white", ec=OUT, lw=1.2, zorder=3))
        axA.plot([0, 10], [yc - 2.5, yc - 2.5], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=4)    # M6 tapped hole, hidden
        axA.plot([0, 10], [yc + 2.5, yc + 2.5], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=4)
        axA.plot([10, 10], [yc - 2.5, yc + 2.5], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=4)
        axA.plot([-3, Lx + 3], [yc, yc], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=2)
        draw_dim_h(axA, 0, Lx, yc - r - 3, fmt_mm(Lx), fs=5.0, font=FONT, above=False)
        draw_dim_h(axA, g0, Lx, yc + r + 2, f"groove {fmt_mm(Lx - g0)} from end", fs=4.6, font=FONT)
        axA.text(-13, yc + r + 3.5, nm, fontsize=5.6, fontweight="bold", color=OUT, ha="left", **FONT)
    for yc_, Lx_ in ((12, SKATE_AXLE_LEN), (-14, SKATE_KEEPER_AXLE_LEN)):   # both axles turned from the same Ø10 h9 bar (3D: corner_skate_parts axle r = SKATE_AXLE_OD/2)
        draw_dim_v(axA, Lx_ + 6, yc_ - r, yc_ + r, f"{fmt_dia(SKATE_AXLE_OD)} h9", fs=5.0, font=FONT, right=True)
    leader(axA, 5, 12 + 2.5, 2, 26, f"M6×1 tapped {SKATE_AXLE_TAP_DEPTH}mm deep (plate end)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axA, SKATE_KEEPER_AXLE_LEN - 1.6, -14 - 4.8, 14, -31, "DIN 471 groove Ø9.6 × 1.1mm (Ø10 circlip)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
    axA.text(-13, 28, "A — SKATE AXLES  (Ø10 304 bar, turned; 2:1)", fontsize=7.0, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View C — RAIL-BRAKE SEATS (fab, 304): C1 TR seat + spring cup (section on the stud axis), C2 TR seat leg face,
    #    C3 BL/BR toggle seat angle (end + leg face). Datum = the top-flange top (z 0) and the seat leg's back face (x 0, on the plate). ──
    axC = fig.add_axes([0.02, 0.44, 0.42, 0.21]); axC.set_aspect("equal"); axC.axis("off")
    IN = 25.4
    sx, lg, lt_ = FP_TR_BRAKE_STUD_X, FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_LEDGE_T
    z_stop = FP_TR_BRAKE_STACK_H
    z_lt = z_stop + FP_TR_BRAKE_STUD; z_lb = z_lt - lt_; z0 = -FP_BRAKE_SEAT_DROP
    xe = sx + FP_TR_BRAKE_LEDGE_OVER
    ro, rb = FP_TR_BRAKE_CUP_OD / 2, FP_TR_BRAKE_CUP_BORE / 2
    cz0 = FP_TR_BRAKE_CUP_GAP
    W2 = FP_TR_BRAKE_SEAT_W
    gx = xe + 30                                                # C2 origin (leg face, Yd across)
    tb_w, tb_l = FP_CLAMP_BASE_W, FP_CLAMP_BASE_L               # 5128A63 base (datasheet)
    t3, h3 = FP_BRAKE_SEAT_T, FP_RAIL_BRAKE_LEDGE_H + FP_BRAKE_SEAT_DROP
    l3 = FP_BRAKE_SEAT_LEG                                      # toggle ledge: the angle's 1½in leg, uncut
    L3 = tb_l + 4                                               # seat length along Yd (base + 2mm each end)
    hx = gx + W2 + 16                                           # C3 origin
    kx = hx + l3 + 14                                           # C3 leg face origin
    axC.set_xlim(-14, kx + L3 + 12); axC.set_ylim(z0 - 22, z_lt + 16)
    seat = [(0, z_lt), (xe, z_lt), (xe, z_lb), (lg, z_lb), (lg, z0), (0, z0)]
    axC.add_patch(Polygon(seat, closed=True, fc="white", ec=OUT, lw=1.2, zorder=3))
    for c0 in (sx - ro, sx + rb):
        axC.add_patch(Rectangle((c0, cz0), ro - rb, z_lb - cz0, fc="white", ec=OUT, lw=1.0, hatch="////", zorder=4))
    for hx_ in (sx - 3, sx + 3):
        axC.plot([hx_, hx_], [z_lb, z_lt], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)   # M6 tapped thru
    axC.plot([sx, sx], [z0, z_lt + 4], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=2)
    axC.plot([-6, xe + 4], [0, 0], color=DIM, lw=0.5, ls=(0, (1, 2)), zorder=2)
    axC.text(-6, 0.5, "flange top", fontsize=4.0, color=DIM, ha="right", va="bottom", **FONT)
    zs = z0 + FP_BRAKE_SEAT_SCREW_UP
    axC.plot([0, lg], [zs, zs], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
    draw_dim_h(axC, 0, xe, z_lt, fmt_mm(xe), fs=4.6, font=FONT)
    draw_dim_h(axC, 0, sx, z0, fmt_mm(sx), fs=4.6, font=FONT, above=False)
    draw_dim_h(axC, sx - ro, sx + ro, z0, fmt_dia(FP_TR_BRAKE_CUP_OD), fs=4.6, font=FONT, above=False)
    draw_dim_v(axC, xe + 5, z_lb, z_lt, fmt_mm(lt_), fs=4.6, font=FONT, right=True)
    draw_dim_v(axC, -14, z0, z_lt, fmt_mm(z_lt - z0), fs=4.6, font=FONT)
    draw_dim_v(axC, sx + ro, cz0, z_lb, fmt_mm(z_lb - cz0), fs=4.6, font=FONT, right=True)
    draw_dim_h(axC, 0, lg, z_lb, fmt_mm(lg), fs=4.6, font=FONT)
    leader(axC, sx, z_lt - lt_ / 2, sx + 4, z_lt + 7.6, "M6×1 tapped thru", ha="left", fs=4.6, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
    leader(axC, sx + rb, cz0 + 2, sx + 4, z0 - 16, f"cup bore {fmt_dia(FP_TR_BRAKE_CUP_BORE)} +0.1/0 thru,\nfillet-welded under the ledge", ha="left", fs=4.6, color=OUT, font=FONT, bbox=LBL_BG)
    axC.text(-14, z_lt + 14, "C1 — TR SEAT + CUP  (section on the stud)", fontsize=6.0, fontweight="bold", color=OUT, ha="left", **FONT)
    # C2 — TR seat leg face (Yd × Z): width + the 2 M4 countersinks
    axC.add_patch(Rectangle((gx, z0), W2, z_lt - z0, fc="white", ec=OUT, lw=1.2, zorder=3))
    axC.plot([gx, gx + W2], [z_lb, z_lb], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=4)
    sc = (gx + FP_BRAKE_SEAT_SCREW_END, gx + W2 - FP_BRAKE_SEAT_SCREW_END)
    for x_ in sc:
        draw_circle(axC, x_, zs, FP_BRAKE_SEAT_SCREW_HOLE_D / 2, lw=0.9, color=OUT, zorder=5)
        draw_circle(axC, x_, zs, FP_BRAKE_SEAT_SCREW_CSK_D / 2, lw=0.5, color=OUT, zorder=5)
    draw_dim_h(axC, gx, gx + W2, z_lt, fmt_mm(W2), fs=4.6, font=FONT)
    draw_dim_h(axC, gx, sc[0], z0, fmt_mm(FP_BRAKE_SEAT_SCREW_END), fs=4.6, font=FONT, above=False)
    draw_dim_h(axC, sc[0], sc[1], z0, fmt_mm(sc[1] - sc[0]), fs=4.6, font=FONT, above=False)
    draw_dim_v(axC, gx + W2, z0, zs, fmt_mm(FP_BRAKE_SEAT_SCREW_UP), fs=4.6, font=FONT, right=True)
    axC.text(gx, z_lt + 14, "C2 — TR leg face", fontsize=6.0, fontweight="bold", color=OUT, ha="left", **FONT)
    # C3 — BL/BR toggle seat angle (end profile + leg face)
    prof = [(hx, z0 + h3), (hx + l3, z0 + h3), (hx + l3, z0 + h3 - t3), (hx + t3, z0 + h3 - t3), (hx + t3, z0), (hx, z0)]
    axC.add_patch(Polygon(prof, closed=True, fc="white", ec=OUT, lw=1.2, zorder=3))
    axC.add_patch(Rectangle((kx, z0), L3, h3, fc="white", ec=OUT, lw=1.2, zorder=3))
    sc3 = (kx + FP_BRAKE_SEAT_SCREW_END, kx + L3 - FP_BRAKE_SEAT_SCREW_END)
    for x_ in sc3:
        draw_circle(axC, x_, zs, FP_BRAKE_SEAT_SCREW_HOLE_D / 2, lw=0.9, color=OUT, zorder=5)
        draw_circle(axC, x_, zs, FP_BRAKE_SEAT_SCREW_CSK_D / 2, lw=0.5, color=OUT, zorder=5)
    draw_dim_h(axC, hx, hx + l3, z0 + h3, fmt_stock(l3), fs=4.6, font=FONT)
    draw_dim_v(axC, hx, z0, z0 + h3, fmt_mm(h3), fs=4.6, font=FONT)
    draw_dim_h(axC, kx, kx + L3, z0 + h3, fmt_mm(L3), fs=4.6, font=FONT)
    draw_dim_h(axC, kx, sc3[0], z0, fmt_mm(FP_BRAKE_SEAT_SCREW_END), fs=4.6, font=FONT, above=False)
    draw_dim_h(axC, sc3[0], sc3[1], z0, fmt_mm(sc3[1] - sc3[0]), fs=4.6, font=FONT, above=False)
    for s_ in (-1, 1):                                          # M4 taps through the ledge, under the clamp base slots
        xt = hx + FP_TR_BRAKE_STUD_X + s_ * FP_CLAMP_HOLE_DX / 2
        for e in (-2, 2):
            axC.plot([xt + e] * 2, [z0 + h3 - t3, z0 + h3], color=OUT, lw=0.5, ls=(0, (2, 1.5)), zorder=5)
    leader(axC, hx + l3 / 2, z0 + h3 - t3 / 2, hx + l3 / 2, z0 - 14, f"1½ × 1½ × {fmt_in(FP_BRAKE_SEAT_T)} 304 angle (8993K151), leg face trimmed, ledge uncut;\nledge tapped 2× M4 THRU from the 5128A63 base (M4×{FP_CLAMP_SCREW_L} hex, no nuts), {fmt_mm(FP_BRAKE_SEAT_TAP_EDGE)} to edge", ha="center", fs=4.6, color=OUT, font=FONT, bbox=LBL_BG)
    axC.text(hx, z_lt + 14, "C3 — BL/BR TOGGLE SEAT (end + leg face)", fontsize=6.0, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── C4 — TR disc-spring stack: load vs deflection, the stop's working point ──
    axP = fig.add_axes([0.07, 0.34, 0.33, 0.07])
    h0s, ns = FP_TR_BRAKE_SPRING_H0, FP_TR_BRAKE_SPRING_N
    f1 = lambda s_: disc_spring_force(FP_TR_BRAKE_SPRING_OD, FP_TR_BRAKE_SPRING_ID, FP_TR_BRAKE_SPRING_T, h0s, s_ / ns, FP_TR_BRAKE_SPRING_E)
    ss = [ns * h0s * k / 40 for k in range(41)]
    axP.plot(ss, [f1(v) for v in ss], color=OUT, lw=1.0)
    s_set = ns * FP_TR_BRAKE_SPRING_S
    win = (ns * h0s / 2, ns * h0s)
    axP.axvspan(*win, color="#D8D8D8", zorder=0)
    axP.plot([s_set], [FP_TR_BRAKE_FORCE], "o", color=OUT, ms=3.5)
    axP.annotate(f"stop: {fmt_mm(s_set)} → {FP_TR_BRAKE_FORCE} N", xy=(s_set, FP_TR_BRAKE_FORCE), xytext=(s_set * 0.35, FP_TR_BRAKE_FORCE * 0.9),
                 fontsize=4.8, arrowprops=dict(arrowstyle="-", lw=0.5), **FONT)
    axP.text(win[0] + 0.02, f1(win[0]) * 0.25, f"±{fmt_mm(win[1] - s_set)} stack-up → {round(f1(win[0]))}–{round(f1(win[1]))} N", fontsize=4.4, color=DIM, **FONT)
    axP.set_xlabel("stack deflection (mm)", fontsize=4.8); axP.set_ylabel("pad load (N)", fontsize=4.8)
    axP.tick_params(labelsize=4.4, length=2)
    axP.set_title(f"C4 — TR SPRINGS: {ns}× DIN 2093 C {FP_TR_BRAKE_SPRING_OD}×{FP_TR_BRAKE_SPRING_ID}×{FP_TR_BRAKE_SPRING_T}mm in series, 1.4310", fontsize=5.6, fontweight="bold", loc="left", **FONT)

    # ── View B — carriage plate, flat (Yd × Z) with FULL hole coordinates ───────
    axB = fig.add_axes([0.45, 0.30, 0.42, 0.62]); axB.set_aspect("equal"); axB.axis("off")
    PW, PH = CARRIAGE_PLATE_W, CARRIAGE_PLATE_H
    axB.set_xlim(-58, PW + 74); axB.set_ylim(-44, PH + 26)
    axB.add_patch(Rectangle((0, 0), PW, PH, fc="white", ec=OUT, lw=1.4, zorder=3))   # single-part dimensional view — monochrome
    cxp = PW / 2
    zK2, zL2 = PH - CARRIAGE_PLATE_KEEPER_EDGE, PH - CARRIAGE_PLATE_KEEPER_EDGE - CARRIAGE_AXLE_ROW_SP     # keeper row / load row (upper)
    ax_cols = (cxp - SKATE_ROLLER_SP / 2, cxp + SKATE_ROLLER_SP / 2)
    for dx in ax_cols:
        for zc in (zK2, zL2):
            draw_circle(axB, dx, zc, 3.3, lw=1.1, color=OUT, zorder=5)
            draw_circle(axB, dx, zc, 6.2, lw=0.6, color=OUT, zorder=5)
    j1x = FP_J1_COL_X                                       # the J1 column sits on the green-bar centreline (3D: corner_slide_parts bc)
    j1_rows = [FP_J1_SPACER_TRIM + z for z in FP_J1_SCREW_Z]
    for dz in j1_rows:
        draw_circle(axB, j1x, dz, 4.5, lw=1.1, color=OUT, zorder=5)
        draw_circle(axB, j1x, dz, 9, lw=0.6, color=OUT, ls=(0, (3, 2)), zorder=5)   # csk on the RAIL-side (far) face
    # overall
    draw_dim_h(axB, 0, PW, -8, f"{PW}mm", fs=5.6, font=FONT, above=False)
    draw_dim_v(axB, -16, 0, PH, f"{PH}mm", fs=5.6, font=FONT)
    # axle-bore hole coordinates — X (from left) + Y (from bottom) + row gap
    draw_dim_h(axB, 0, ax_cols[0], zK2 + 30, fmt_mm(ax_cols[0]), fs=5.0, font=FONT)
    draw_dim_h(axB, ax_cols[0], ax_cols[1], zK2 + 30, f"{SKATE_ROLLER_SP}mm", fs=5.0, font=FONT)
    draw_dim_v(axB, PW + 10, 0, zL2, fmt_mm(zL2), fs=5.0, font=FONT, right=True)
    draw_dim_v(axB, PW + 10, zL2, zK2, f"{CARRIAGE_AXLE_ROW_SP}mm", fs=5.0, font=FONT, right=True)
    # J1 hole coordinates
    draw_dim_h(axB, 0, j1x, -16, fmt_mm(j1x), fs=5.0, font=FONT, above=False)
    prev = 0
    for dz in j1_rows:
        draw_dim_v(axB, -8, prev, dz, fmt_mm(dz - prev), fs=5.0, font=FONT)
        prev = dz
    leader(axB, ax_cols[1], zK2, PW + 30, zK2 + 6, "4× Ø6.6, 90° csk Ø12.4 on the OUTER face\n(M6 flat-head → axle; 2 load + 2 keeper)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    zg_rows = [z - (CARRIAGE_PLATE_TOP_Z - PH) for z in FP_GUIDE_SCREW_Z]            # guide-bracket M5s, from the plate bottom
    for zg in zg_rows:
        draw_circle(axB, cxp, zg, FP_GUIDE_SCREW_CLR_D / 2, lw=1.0, color=OUT, zorder=5)
    draw_dim_v(axB, cxp + 9, zL2, zg_rows[0], fmt_mm(zg_rows[0] - zL2), fs=4.2, font=FONT, right=True)
    draw_dim_v(axB, cxp + 9, zg_rows[0], zg_rows[1], fmt_mm(zg_rows[1] - zg_rows[0]), fs=4.2, font=FONT, right=True)
    leader(axB, cxp + FP_GUIDE_SCREW_CLR_D / 2, zg_rows[1], PW + 30, zg_rows[1] - 18, f"2× {fmt_dia(FP_GUIDE_SCREW_CLR_D)} thru on the plate centre — guide bracket\n(M4×{FP_GUIDE_SCREW_L} flat-head → J1 spacer, Detail G)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axB, j1x, j1_rows[1], PW + 30, j1_rows[1], f"J1: 3× Ø9 in one column, 90° csk Ø18 on the RAIL-side\nface (M8×{FP_J1_SCREW_L} flat-head → J1 spacer, Sheet F4)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    axB.text(-58, PH + 14, f"B — CARRIAGE PLATE  ({fmt_in(CARRIAGE_PLATE_T)} 6061-T6; datum = bottom-left, all dims to hole centers)", fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── Detail G — GUIDE BRACKET (6061-T6 C, a 16mm slice of 2 × 2in bar) + guides, side view X × Z (x 0 = the spine's plate face) ──
    axG = fig.add_axes([0.665, 0.075, 0.17, 0.215]); axG.set_aspect("equal"); axG.axis("off")
    sT, aT = FP_GUIDE_SPINE_T, FP_GUIDE_ARM_T
    reach = FP_CARRIAGE_INSET - CARRIAGE_PLATE_T / 2 - FP_GUIDE_X                     # plate face → pin axis
    xe = reach + FP_GUIDE_ARM_W / 2
    zb0, zt1 = FP_GUIDE_Z_BOT + FP_GUIDE_W / 2 + FP_GUIDE_SHIM_T, FP_GUIDE_Z_TOP - FP_GUIDE_W / 2 - FP_GUIDE_SHIM_T
    H_ = zt1 - zb0
    axG.set_xlim(-34, xe + 12); axG.set_ylim(zb0 - 26, zt1 + 22)
    prof = [(0, zb0), (xe, zb0), (xe, zb0 + aT), (sT, zb0 + aT), (sT, zt1 - aT), (xe, zt1 - aT), (xe, zt1), (0, zt1)]
    axG.add_patch(Polygon(prof, closed=True, fc="white", ec=OUT, lw=1.3, zorder=3))
    for zp0, zp1, zr in ((zb0 - FP_GUIDE_SHIM_T - FP_GUIDE_W, zb0 + aT, FP_GUIDE_Z_BOT), (zt1 - aT, zt1 + FP_GUIDE_SHIM_T + FP_GUIDE_W, FP_GUIDE_Z_TOP)):
        axG.add_patch(Rectangle((reach - FP_GUIDE_ID / 2, zp0), FP_GUIDE_ID, zp1 - zp0, fc="#D8D8D8", ec=OUT, lw=0.7, zorder=4))   # Ø12 pin
        axG.add_patch(Rectangle((reach - FP_GUIDE_OD / 2, zr - FP_GUIDE_W / 2), FP_GUIDE_OD, FP_GUIDE_W, fc="none", ec=C_GUIDE, lw=0.9, zorder=5))   # 6001-2RS
        axG.plot([reach, reach], [zp0 - 3, zp1 + 3], color=DIM, lw=0.4, ls=(0, (6, 2, 1, 2)), zorder=2)
    for zs_ in FP_GUIDE_SCREW_Z:                                                         # M5 csk in the spine's channel face, → plate → J1 spacer
        axG.plot([sT, -CARRIAGE_PLATE_T - FP_GUIDE_SCREW_TAP], [zs_ + FP_GUIDE_SCREW_D / 2] * 2, color=OUT, lw=0.5, ls=(0, (2, 1.5)), zorder=4)
        axG.plot([sT, -CARRIAGE_PLATE_T - FP_GUIDE_SCREW_TAP], [zs_ - FP_GUIDE_SCREW_D / 2] * 2, color=OUT, lw=0.5, ls=(0, (2, 1.5)), zorder=4)
    gpad = 6                                                                         # ghost plate drawn past the arms
    axG.add_patch(Rectangle((-CARRIAGE_PLATE_T, zb0 - gpad), CARRIAGE_PLATE_T, H_ + 2 * gpad, fc="none", ec=DIM, lw=0.6, ls=(0, (4, 2)), zorder=2))   # carriage plate (ghost)
    draw_dim_v(axG, -CARRIAGE_PLATE_T - 6, zb0, zt1, fmt_mm(H_), fs=4.6, font=FONT, lbl_bg=True)
    z_reach = zt1 + FP_GUIDE_SHIM_T + FP_GUIDE_W + 4                                 # above the top guide
    draw_dim_h(axG, 0, reach, z_reach, f"{fmt_mm(reach)} to the pin", fs=4.6, font=FONT)
    axG.plot([0, 0], [zt1, z_reach], **WIT)
    draw_dim_h(axG, 0, sT, zb0 - 6, fmt_in(sT), fs=4.4, font=FONT, above=False)
    draw_dim_v(axG, xe + 4, zb0, zb0 + aT, fmt_mm(aT), fs=4.4, font=FONT, right=True)
    draw_dim_v(axG, xe + 4, zb0 + aT, zt1 - aT, fmt_mm(H_ - 2 * aT), fs=4.4, font=FONT, right=True)
    draw_dim_v(axG, sT + 3, FP_GUIDE_SCREW_Z[0], FP_GUIDE_SCREW_Z[1], fmt_mm(FP_GUIDE_SCREW_Z[1] - FP_GUIDE_SCREW_Z[0]), fs=4.2, font=FONT, right=True)
    fig.text(0.838, 0.262, "\n".join([
        f"6061-T6 C bracket ×4, a {FP_GUIDE_ARM_W}mm slice of",
        "2 × 2in bar; arm ends R8 about the pin bore.",
        f"Pin bores Ø12.00 +0.02/+0.05 thru the arms; Ø12 h9 304",
        f"pins {fmt_mm(FP_GUIDE_PIN_L)} long, bonded in (Loctite 638), flush with",
        "the arm's far face.",
        f"Guides 6001-2RS (12 × 28 × 8, 440C), inner ring",
        f"bonded on the pin (Loctite 641) over a {FP_GUIDE_SHIM_T:g}mm",
        "12 × 18 shim (98089A344; drill the ID to Ø12.2 if tight).",
        f"Spine: 2× {fmt_dia(FP_GUIDE_SCREW_CLR_D)}, 90° csk {fmt_dia(FP_GUIDE_SCREW_CSK)} on the channel face;",
        f"M4×{FP_GUIDE_SCREW_L} flat-heads through the plate into the",
        f"J1 spacer, tapped M4 {FP_GUIDE_SCREW_TAP}mm deep (F4 View F).",
        "Bottom guide 2mm over the bottom flange, top",
        f"guide {FP_GUIDE_TOP_GAP:g}mm under the top flange (E5 A-A)."]), fontsize=4.3, color=DIM, ha="left", va="top", **FONT)
    axG.set_title("G — GUIDE BRACKET + ROLLERS  (side view, 1:1)", fontsize=6.6, fontweight="bold", color=OUT, loc="left", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.05, 0.075, 0.60, 0.22]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "ACETAL SKATE — 4 OFF (one per corner), each a 4-wheel skate on a fab carriage plate:",
        "CLEARANCE DRILLS (carriage plate, close fit UNO): M8→Ø9, M6→Ø6.6 (axle holes countersunk 90° on the OUTER face), M4→Ø4.5.",
        f"1. LOAD rollers — 2/skate, {fmt_dia(SKATE_ROLLER_OD)} ({fmt_in(SKATE_ROLLER_OD)}, {SKATE_ROLLER_W}mm wide) cut from Delrin rod (McMaster 8576K232), "
        f"bore {fmt_dia(SKATE_ROLLER_BORE_D)} +{SKATE_ROLLER_BORE_TOL:g}/0: the acetal turns on the axle, dry. Gravity-seated on the U-channel bottom flange — they carry the corner weight.",
        f"2. KEEPER rollers — 2/skate, {fmt_dia(SKATE_KEEPER_OD)} ({fmt_in(SKATE_KEEPER_OD)}, {SKATE_KEEPER_W}mm wide) black Delrin rod (8576K22), the same bore. "
        f"Captive {fmt_mm(SKATE_KEEPER_CLR)} under the top flange — the backstop on uplift: the top guide ({FP_GUIDE_TOP_GAP:g}mm under the flange) meets it first (fp_corner_load C5).",
        f"3. AXLES (View A) — {fmt_dia(SKATE_AXLE_OD)} 304 bar: load {fmt_mm(SKATE_AXLE_LEN)}, keeper {fmt_mm(SKATE_KEEPER_AXLE_LEN)}. Each butts the plate's "
        f"rail-side face; an M6×{SKATE_AXLE_SCREW_L} A4 flat-head from the OUTER face clamps it, head flush ({fmt_mm(SKATE_AXLE_SCREW_ENGAGE)} of thread in the axle; Loctite 243). Stack on the axle: spacer "
        "sleeve (Ø14 × Ø10) → roller → DIN 433 M10 washer → DIN 471 Ø10 circlip.",
        f"4. CARRIAGE PLATE — {CARRIAGE_PLATE_W}×{CARRIAGE_PLATE_H}mm cut from {fmt_stock(CARRIAGE_PLATE_T)} 6061-T6 bar. Axle "
        f"holes in 2 rows (load / keeper) at {SKATE_ROLLER_SP}mm pitch, {CARRIAGE_AXLE_ROW_SP}mm row gap; the J1 3×M8 column "
        "(on the green-bar centreline) hangs it on the Z (tilt) slide — Sheet F4.",
        "5. The rail brakes (Sheet E5, Sections A-A/B-B) lock the skate to the rail once the plane is set — toggle clamps at BL + BR, a spring-limited star knob at TR (none at TL).",
        f"6. RAIL-BRAKE SEATS (View C, 304): TR seat = {lg}mm leg + {lt_}mm ledge, {W2}mm wide, welded; cup = {fmt_dia(FP_TR_BRAKE_CUP_OD)} 304 bar bored "
        f"{fmt_dia(FP_TR_BRAKE_CUP_BORE)}, fillet-welded under the ledge on the stud axis, then tap the M6 through. In the cup, bottom up: UHMW pad {fmt_dia(FP_TR_BRAKE_SPRING_OD)} × "
        f"{XSLIDE_UHMW_T}mm (bonded) → 304 pressure disc {fmt_dia(FP_TR_BRAKE_SPRING_OD)} × {FP_TR_BRAKE_DISC_T}mm → {ns} disc springs (S1892045, 1.4310), opposed, rims lightly greased → 304 thrust disc → stud tip. The knob hub "
        f"bottoms on the ledge with the stack at {fmt_mm(FP_TR_BRAKE_SPRING_H)} = {FP_TR_BRAKE_FORCE} N (C4); check at the bench with a scale, shim the pad to set. "
        f"Seat legs: 2× M4×{FP_BRAKE_SEAT_SCREW_L} flat-head each, head flush; match-drill + tap M4 into the carriage plate {fmt_mm(FP_BRAKE_SEAT_SCREW_UP)} above the leg bottom.",
        f"7. GUIDE ROLLERS (Detail G): 2× 6001-2RS (440C, McMaster 4648K202) on Ø12 h9 304 pins bonded into the 6061 C bracket's arms (Loctite 638), inner rings bonded on the pins (Loctite 641), "
        f"a {FP_GUIDE_SHIM_T:g}mm shim under each. Fit the bracket into the channel through the opening (2× M4×{FP_GUIDE_SCREW_L} flat-head → J1 spacer), then match-drill the lips (F2 Detail L).",
    ], 2, 98, 3.4, fs=5.8, title_fs=6.4, color=DIM, width=80, wrap=118, font=FONT)

    ax_tb = fig.add_axes([0.05, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F3 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Acetal skate (4-wheel) — tapped Ø10 axles, carriage-plate hole coordinates, rail-brake seats + TR springs",
                scale_note="1:1 (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f3.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f3.png")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F4 — CROSS-SLIDE STACK (Z + X) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f4():
    reset_label_registry()
    C_BOLT = "#3A3A42"
    bw, bt = XSLIDE_BAR_W, XSLIDE_BAR_T
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — Z (tilt) bar, flat elevation ──────────────────────────────────
    def _bar(ax, length, color, title, holes=(), taps=()):
        ax.set_xlim(-44, length + 70); ax.set_ylim(-34, bw + 40); ax.axis("off")
        ax.add_patch(Rectangle((0, 0), length, bw, fc=color, ec=OUT, lw=1.3, zorder=3))
        prev = 0
        for hx in holes:                            # Ø6.6, 90° csk on the FRONT face, on the centerline, from the OUTER end (x=0)
            _round_hole(ax, hx, bw / 2, 3.3)
            ax.plot([hx, hx], [bw / 2, bw + 6], **WIT)
            draw_dim_h(ax, prev, hx, bw + 6, fmt_mm(hx - prev), fs=5.0, font=FONT)
            prev = hx
        for tx in taps:                             # M6 tapped THRU for the end-stop set screw (M6×8 flat tip, proud on the pad side)
            _round_hole(ax, tx, bw / 2, 2.5, lw=0.9, cross=False)
            _round_hole(ax, tx, bw / 2, 3.0, lw=0.5, ls=(0, (2, 1.5)), cross=False)
            ref = 0 if tx < length / 2 else length
            draw_dim_h(ax, min(ref, tx), max(ref, tx), -8, fmt_mm(abs(tx - ref)), fs=4.8, font=FONT, above=False)
        if taps:
            leader(ax, taps[-1], bw / 2 + 3, taps[-1] - 40, bw + 14, f"{len(taps)}× M6 tapped THRU — end-stop set screw\n(M6×8 flat tip 92605A127, {fmt_mm(FP_STOP_PROUD)} proud on the pad side)",
                   ha="right", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
        if holes or taps:
            draw_dim_v(ax, length + 22, 0, bw / 2, f"{fmt_mm(bw / 2)} (on CL)", fs=5.4, font=FONT, right=True)
        draw_dim_h(ax, 0, length, -18, fmt_mm(length), fs=6.0, font=FONT, above=False)
        draw_dim_v(ax, -24, 0, bw, fmt_stock(bw), fs=5.8, font=FONT)
        ax.text(0, bw + 22, title, fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    axA = fig.add_axes([0.06, 0.74, 0.60, 0.17])
    _bar(axA, XSLIDE_Z_BAR_LEN, "white", f"A — Z (TILT) SLIDE BAR  ·  304 flat ¼×1½in, {XSLIDE_Z_BAR_LEN}mm ×4 · 3× Ø6.6 csk (M6 → J1 spacer) · 2 end stops", holes=FP_ZBAR_SCREW_Z,
         taps=(FP_STOP_EDGE, XSLIDE_Z_BAR_LEN - FP_STOP_EDGE))   # single-part → monochrome
    axB = fig.add_axes([0.06, 0.545, 0.60, 0.17])
    _bar(axB, XSLIDE_X_BAR_LEN, "white", f"B — X (SWING) SLIDE BAR  ·  304 flat ¼×1½in, {XSLIDE_X_BAR_LEN}mm ×4 · J2-welded end at x=0 (F5) · free-end stop",
         taps=(XSLIDE_X_BAR_LEN - FP_STOP_EDGE,))   # single-part → monochrome

    # ── Views C/D/E — the liner parts that ride in the carriages (each a single cut part → monochrome) ──
    zpad_h = XSLIDE_CARR_H                                          # Z-carriage pad runs the carriage's full height
    def _strip(ax, L, H, title):
        ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-26, L + 30); ax.set_ylim(-26, H + 22)
        ax.add_patch(Rectangle((0, 0), L, H, fc="white", ec=OUT, lw=1.3, zorder=3))
        draw_dim_h(ax, 0, L, -8, fmt_mm(L), fs=5.4, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, H, fmt_mm(H), fs=5.4, font=FONT)
        ax.text(0, H + 12, title, fontsize=6.8, fontweight="bold", color=OUT, ha="left", **FONT)
    axC = fig.add_axes([0.06, 0.30, 0.20, 0.17])
    _strip(axC, XSLIDE_CARR_LEN, XSLIDE_GIB_W, f"C — GIB · brass flat {fmt_in(XSLIDE_GIB_W)} × {fmt_in(XSLIDE_GIB_T)} ×4")
    axD = fig.add_axes([0.30, 0.30, 0.20, 0.17])
    _strip(axD, XSLIDE_CARR_LEN, bw, f"D — X PAD · UHMW {fmt_mm(XSLIDE_UHMW_T)} ×8 (4 with the hole)")
    axE = fig.add_axes([0.54, 0.30, 0.20, 0.17])
    _strip(axE, zpad_h, bw, f"E — Z PAD · UHMW {fmt_mm(XSLIDE_UHMW_T)} ×4")

    lock_e = FP_LOCK_LEVER_HUB_D / 2 + 3
    for ax, L, u, v in ((axD, XSLIDE_CARR_LEN, XSLIDE_CARR_LEN / 2, FP_XLOCK_FROM_FILM - XSLIDE_X_CARR_FILM), (axE, zpad_h, zpad_h - lock_e, FP_ZLOCK_Y - XSLIDE_CARR_WALL)):
        _hole(ax, u, v, FP_LOCK_PAD_HOLE_D / 2)                    # the lock lever's stud passes the pad
        ax.plot([u, u], [v, bw + 3], **WIT); ax.plot([u, L + 8], [v, v], **WIT)
        draw_dim_h(ax, u, L, bw + 3, fmt_mm(L - u), fs=5.0, font=FONT)
        draw_dim_v(ax, L + 8, 0, v, fmt_mm(v), fs=5.0, font=FONT, right=True)
        leader(ax, u - 2, v + 3, u - 12, v + 12, fmt_dia(FP_LOCK_PAD_HOLE_D), ha="right", fs=5.0, color=OUT, font=FONT)

    # ── View F — J1 spacer (6061), front (bar side); J1 tapped from the BACK (plate side) ──
    fpm = _fpm()
    sp = fpm.corner_slide_parts(fpm.X_L, fpm.FCX_L, fpm.PZ0, +1, True, fpm.FP_Y_PARK, fpm.PZ_HB_BOT)
    zs = sp["z_spacer"]; sT, sW, sL, sy0 = zs[4], zs[5], zs[6], zs[2]
    j1z = sorted({q[3] - zs[3] for q in sp["j1_screws"]}); jy = sp["j1_screws"][0][2] - sy0
    bz = sorted({q[3] - zs[3] for q in sp["zbar_screws"] if 0 < q[3] - zs[3] < sL})
    axF = fig.add_axes([0.70, 0.47, 0.26, 0.45]); axF.set_aspect("equal"); axF.axis("off")
    axF.set_xlim(-40, sW + 80); axF.set_ylim(-30, sL + 26)
    axF.add_patch(Rectangle((0, 0), sW, sL, fc="white", ec=OUT, lw=1.3, zorder=3))
    for z in j1z:
        draw_circle(axF, jy, z, 3.4, lw=0.8, color=OUT, ls=(0, (3, 2)), zorder=5)          # M8 tapped from the back (hidden)
        axF.plot([jy, sW + 12], [z, z], **WIT)
    for z in bz:
        draw_circle(axF, jy, z, 2.5, lw=0.8, color=OUT, zorder=5)                          # M6 transfer-tapped from the bar face
        axF.plot([jy, sW + 30], [z, z], **WIT)
    draw_dim_h(axF, 0, sW, -22, fmt_stock(sW), fs=5.4, font=FONT, above=False)
    axF.plot([jy] * 2, [-8, sL + 8], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=4)   # holes on the bar centreline
    axF.text(jy, -10, "CL", fontsize=4.8, color=DIM, ha="center", va="top", **FONT)
    draw_dim_v(axF, -22, 0, sL, fmt_mm(sL), fs=5.4, font=FONT)
    prev = 0
    for k, z in enumerate(j1z):
        draw_dim_v(axF, sW + 12, prev, z, fmt_mm(z - prev), fs=5.0, font=FONT, right=True)
        prev = z
    prev = 0
    for z in bz:                                                                           # M6: set by the bar's holes (transfer-tapped) — reference
        draw_dim_v(axF, sW + 30, prev, z, f"{fmt_mm(z - prev)} (ref)", fs=4.8, font=FONT, right=True)
        prev = z
    axF.text(sW + 12, -14, "M8 (J1)", fontsize=4.6, color=DIM, ha="center", **FONT)
    axF.text(sW + 30, -14, "M6 (ref)", fontsize=4.6, color=DIM, ha="center", **FONT)
    axF.text(0, sL + 14, f"F — J1 SPACER · 6061, {fmt_stock(sT)} thick ×4", fontsize=6.8, fontweight="bold", color=OUT, ha="left", **FONT)
    gzs = [fpm.PZ_HB_BOT + z - zs[3] for z in FP_GUIDE_SCREW_Z]   # guide-bracket M5s, from the spacer bottom
    wx_g = sW + 48                                                                   # witness / dim line X for the guide M5s
    for z in gzs:
        draw_circle(axF, jy, z, FP_GUIDE_SCREW_TAP_D / 2, lw=0.8, color=C_GUIDE, ls=(0, (3, 2)), zorder=5)
        axF.plot([jy, wx_g], [z, z], **WIT)
    draw_dim_v(axF, wx_g, 0, gzs[0], fmt_mm(gzs[0]), fs=4.6, font=FONT, right=True)
    draw_dim_v(axF, wx_g, gzs[0], gzs[1], fmt_mm(gzs[1] - gzs[0]), fs=4.6, font=FONT, right=True)
    axF.text(sW + 48, -14, "M4 (G)", fontsize=4.6, color=C_GUIDE, ha="center", **FONT)
    axF.text(0, sL + 5, f"3× M8 tapped {FP_J1_TAP_DEPTH}mm deep from the BACK (J1, dashed); 2× M4 tapped {FP_GUIDE_SCREW_TAP}mm\ndeep from the BACK (guide bracket, F3 G); 3× M6 from the bar face (solid), tapped {FP_ZBAR_TAP}mm deep", fontsize=4.8, color=DIM, ha="left", va="bottom", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.06, 0.075, 0.88, 0.20]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "CROSS-SLIDE STACK — 1 per corner (8 bars total):",
        f"HOLES: Z bar 3× Ø6.6, 90° csk Ø12.4 on the FRONT (carriage) face — the heads sit flush where the Z carriage's pad slides; ±0.3mm. "
        f"X bar plain. J1 spacer {len(FP_J1_SCREW_Z)}× M8 tapped from the back (plate side, Sheet F3) + 3× M6 through the bar holes at assembly, tapped {FP_ZBAR_TAP}mm and drilled {FP_ZBAR_DRILL}mm deep: no deeper, the guide bracket's M4 holes come from the other side.",
        f"1. 304 SS flat bar {fmt_in(XSLIDE_BAR_T)} × {fmt_in(XSLIDE_BAR_W)} ({fmt_mm(XSLIDE_BAR_T)} × {fmt_mm(XSLIDE_BAR_W)}): 4× {XSLIDE_Z_BAR_LEN}mm Z (tilt) + 4× {XSLIDE_X_BAR_LEN}mm X "
        f"(swing). ≈{4 * (XSLIDE_Z_BAR_LEN + XSLIDE_X_BAR_LEN) / 1000:.2f}m cut → 2× 8 ft lengths (Metal Supermarkets $134.73/8ft).",
        f"2. MOUNT DEEP — the {fmt_stock(XSLIDE_BAR_W)} bar face runs in the gravity/load direction (Sheet E10 load case: SF≈{_XBAR_SF[0]:.1f} deep at W/2 vs "
        f"≈{_XBAR_SF[2]:.1f} flat, which fails even statically).",
        "3. LINERS: the X carriage slot holds 2 UHMW pads (View D, one each bar face) + the brass GIB on the film-side edge "
        "(View C, adjusts the clearance); the Z carriage's open U holds 1 UHMW pad (View E). The 4 front X pads and all 4 Z pads take a hole for the lock lever's stud (F5). Cut the pads from 1/8in UHMW "
        f"sheet, the gib from {fmt_in(XSLIDE_GIB_W)} × {fmt_in(XSLIDE_GIB_T)} brass flat; {FP_GIB_SCREW_N}× M6×{FP_GIB_SCREW_L} flat-tip set screws press each gib (F5). The gib drag holds the gravity (Z) axis while the slide levers are set.",
        f"4. MOUNTING: carriage plate → J1 spacer = {len(FP_J1_SCREW_Z)}× M8×{FP_J1_SCREW_L} flat-head from the plate's rail side ({fmt_mm(FP_J1_SCREW_ENGAGE)} of thread in the 6061); Z bar → spacer = 3× M6×12 flat-head from "
        f"the bar face (both flush). The Z carriage's open face slides in the spacer's front-face plane, so the spacer can be wider than the bar. "
        f"X bar: welded to the Z carriage at one end (J2, Sheet F5), free end square-cut.",
    ], 2, 98, 4.6, fs=6.0, title_fs=6.6, color=DIM, width=100, wrap=170, font=FONT)

    ax_tb = fig.add_axes([0.06, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F4 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Cross-slide parts — Z + X 304 flat bars, brass gib, UHMW pads, J1 spacer",
                scale_note="A/B compressed · C–E 1:1 (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f4.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f4.png")

def sheet_f5():
    """X (swing) carriage — notched block on the purple way; Z (tilt) carriage — on the green way."""
    fpm, sp = _fab_corner()
    W, bt, bw = XSLIDE_CARR_WALL, XSLIDE_BAR_T, XSLIDE_BAR_W
    L = XSLIDE_CARR_LEN
    xc = sp["x_carriage"]; ys = [q[1] for q in xc[4]]
    y0c, z0c = min(ys), xc[3]                                # X carriage front face / film-side face (TL corner: Z up = away from the film)
    D = max(ys) - y0c                                        # depth along Y (front face → back face)
    H = xc[6]                                                # height (Z)
    slot = xc[1]
    sy0, slot_w = slot[1] - y0c, slot[2] - slot[1]           # through-slot across Y: bar + a UHMW pad each face
    sz0, slot_h = slot[3] - z0c, slot[4] - slot[3]           # through-slot in Z: bar + the gib (film side)
    nf = sorted(set(ys))[1] - y0c                            # notch floor from the front face
    bolt_z = sp["hanger_bolts"][0][3] - z0c                  # M5 row: mid-height
    zc = sp["z_carriage"]; zw, zd, zh = zc[4], zc[5], zc[6]
    gy0 = zc[8]["notch"][1] - zc[2]                          # green-bar slot from the Z carriage's front face
    zslot = abs(zc[8]["notch"][2] - zc[8]["notch"][0])       # open slot across X: edge-on green bar + one pad
    lbl_offset = 6
    HID = dict(color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
    xlock_z = FP_XLOCK_FROM_FILM                                   # X lock: M6 through the front wall, on the purple bar (film side = z 0 here)
    zlock_y = FP_ZLOCK_Y                                           # Z lock: M6 through the inboard wall, off the green bar centreline
    zlock_e = FP_LOCK_LEVER_HUB_D / 2 + 3                          # … and this far from the lever-side end face

    def m6_thru(ax, u, v0, v1, horiz=False):                 # M6 tapped THRU a wall, side view (hidden)
        for du in (-2.5, 2.5, -3.0, 3.0):
            if horiz:
                ax.plot([v0, v1], [u + du] * 2, **HID)
            else:
                ax.plot([u + du] * 2, [v0, v1], **HID)

    def tapped_hidden(ax, x, y_face, sgn, horiz=False):      # M5 blind tap, side view (hidden): Ø4.2 drill 12 deep + 118° tip, Ø5 thread 10 deep
        r_d, r_t, d_d, d_t = 2.1, 2.5, 12, 10
        tip = r_d / math.tan(math.radians(59))
        segs = [((-r_d, 0), (-r_d, d_d)), ((r_d, 0), (r_d, d_d)), ((-r_d, d_d), (0, d_d + tip)), ((r_d, d_d), (0, d_d + tip)),
                ((-r_t, 0), (-r_t, d_t)), ((r_t, 0), (r_t, d_t))]
        for (u0, v0), (u1, v1) in segs:
            if horiz:
                ax.plot([y_face + sgn * v0, y_face + sgn * v1], [x + u0, x + u1], **HID)
            else:
                ax.plot([x + u0, x + u1], [y_face + sgn * v0, y_face + sgn * v1], **HID)

    def xplan(ax):                                           # X carriage, plan (looking down): X across, Y up = toward the wall
        _outline(ax, [(0, 0), (L, 0), (L, D), ((L + FP_HANGER_W) / 2, D), ((L + FP_HANGER_W) / 2, nf),
                      ((L - FP_HANGER_W) / 2, nf), ((L - FP_HANGER_W) / 2, D), (0, D)])
        ax.add_patch(plt.Rectangle((0, sy0), L, slot_w, fc="none", ec=OUT, lw=0.8, ls=(0, (4, 2)), zorder=4))
        ax.plot([L / 2] * 2, [-6, D + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=4)
        for dx in (-FP_HANGER_BOLT_X, FP_HANGER_BOLT_X):
            tapped_hidden(ax, L / 2 + dx, nf, -1)            # the M5 axis runs along Y, in this view's plane
        draw_dim_h(ax, 0, L, -38, fmt_mm(L), fs=5.6, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, D, fmt_mm(D), fs=5.6, font=FONT)
        draw_dim_h(ax, (L - FP_HANGER_W) / 2, (L + FP_HANGER_W) / 2, D + 8, f"NOTCH {fmt_mm(FP_HANGER_W)}", fs=5.4, font=FONT)
        draw_dim_v(ax, L + 10, 0, sy0, "", fs=5.2, font=FONT, right=True)
        ax.text(L + 13, sy0 / 2 - lbl_offset, fmt_mm(sy0), ha="left", va="center", fontsize=5.2, color=DIM, **FONT)
        draw_dim_v(ax, L + 10, sy0, sy0 + slot_w, f"SLOT {fmt_mm(slot_w)}", fs=5.2, font=FONT, right=True)
        draw_dim_v(ax, L + 10, nf, D, fmt_mm(D - nf), fs=5.4, font=FONT, right=True)
        draw_dim_v(ax, L + 30, 0, nf, fmt_mm(nf), fs=5.2, font=FONT, right=True)
        draw_dim_h(ax, L / 2 - FP_HANGER_BOLT_X, L / 2 + FP_HANGER_BOLT_X, -12, f"{fmt_mm(2 * FP_HANGER_BOLT_X)} (±{fmt_mm(FP_HANGER_BOLT_X)} on CL)",
                   fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, 0, L / 2 - FP_HANGER_BOLT_X, -12, fmt_mm(L / 2 - FP_HANGER_BOLT_X), fs=5.0, font=FONT, above=True)
        for x in (L / 2 - FP_HANGER_BOLT_X, L / 2 + FP_HANGER_BOLT_X):
            ax.plot([x, x], [nf - 12, -12], **WIT)
        draw_dim_v(ax, L / 2 + FP_HANGER_BOLT_X + 6, nf - 12, nf, "12mm", fs=4.6, font=FONT, right=True)
        m6_thru(ax, L / 2, 0, sy0)
        draw_dim_h(ax, 0, L / 2, -24, fmt_mm(L / 2), fs=5.2, font=FONT, above=False)
        leader(ax, L / 2 + 3, sy0 / 2, L + 8, -30, "M6 tapped THRU the front wall, on CL\n(X lock — Views A + B)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, L / 2 + FP_HANGER_BOLT_X + 2.1, nf - 6, L + 8, D + 30, "2× M5 × 10 deep (Ø4.2 drill × 12)\nin the notch floor, hidden — hanger screws", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        for s_ in (-1, 1):                                   # gib set-screw taps in the film-side wall, below this view's slot floor
            for r_ in (2.5, 3.0):
                ax.add_patch(Circle((L / 2 + s_ * FP_GIB_SCREW_X, sy0 + slot_w / 2), r_, fc="none", ec=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5))
        draw_dim_h(ax, L / 2, L / 2 + FP_GIB_SCREW_X, sy0 + slot_w / 2, fmt_mm(FP_GIB_SCREW_X), fs=4.6, font=FONT)
        leader(ax, 6, sy0 + slot_w / 2, -10, -D - 14, "through-slot for the purple bar (dashed):\nbar + UHMW pad each face; gib on the film-side edge (F4).\nDashed circles: M6 gib-screw taps in the film-side wall", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 1))

    def xelev(ax):                                           # X carriage, end view looking along the purple bar (Y across, Z up)
        _outline(ax, [(0, 0), (D, 0), (D, H), (0, H)])
        ax.add_patch(plt.Rectangle((sy0, sz0), slot_w, slot_h, fc="white", ec=OUT, lw=1.0, zorder=4))
        ax.add_patch(plt.Rectangle((nf, 0), D - nf, H, fc="none", ec=OUT, lw=0.8, ls=(0, (4, 2)), zorder=4))
        tapped_hidden(ax, bolt_z, nf, -1, horiz=True)
        draw_dim_h(ax, nf - 12, nf, bolt_z + 8, "12mm", fs=4.6, font=FONT)
        draw_dim_h(ax, nf - 10, nf, bolt_z - 8, "10mm", fs=4.6, font=FONT, above=False)
        leader(ax, nf - 6, bolt_z - 2.5, D * 0.3, -24, "M5 × 10mm thread, Ø4.2 drill × 12mm (118° tip)", ha="center", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        m6_thru(ax, xlock_z, 0, sy0, horiz=True)
        draw_dim_v(ax, -24, 0, xlock_z, fmt_mm(xlock_z), fs=5.2, font=FONT)
        ax.plot([-24, 0], [xlock_z] * 2, **WIT)
        m6_thru(ax, sy0 + slot_w / 2, 0, sz0)
        leader(ax, sy0 + slot_w / 2 - 3, sz0 / 2, -6, -14, f"{FP_GIB_SCREW_N}× M6 THRU,\ngib screws", ha="right", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, sy0 / 2, xlock_z + 3.5, 8, H + 14, f"M6 tapped THRU ({fmt_mm(sy0)} wall)", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        draw_dim_v(ax, -10, 0, H, fmt_mm(H), fs=5.6, font=FONT)
        draw_dim_v(ax, D + 10, 0, sz0, fmt_mm(sz0), fs=5.2, font=FONT, right=True)
        draw_dim_v(ax, D + 10, sz0, sz0 + slot_h, f"SLOT {fmt_mm(slot_h)}", fs=5.2, font=FONT, right=True)
        draw_dim_v(ax, D + 10, sz0 + slot_h, H, fmt_mm(H - sz0 - slot_h), fs=5.2, font=FONT, right=True)
        draw_dim_v(ax, D + 32, 0, bolt_z, f"{fmt_mm(bolt_z)} (M5 row)", fs=5.0, font=FONT, right=True)
        draw_dim_h(ax, 0, D, -10, fmt_mm(D), fs=5.6, font=FONT, above=False)
        leader(ax, (nf + D) / 2, H * 0.8, D * 0.9, H + 24, "notch (dashed) runs the full height", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    def zplan(ax):                                           # Z carriage, plan: X across (open face at x=0, outboard at left), Y up
        lt, lw_, lc = FP_ZKEEP_LIP_T, FP_ZKEEP_LIP_W, FP_ZKEEP_CLR
        XL, XC = -(lc + lt), -lc                             # the C: lips behind the bar's edges
        _outline(ax, [(XL, 0), (zw, 0), (zw, zd), (XL, zd), (XL, gy0 + bw - lw_), (XC, gy0 + bw - lw_), (XC, gy0 + bw),
                      (zslot, gy0 + bw), (zslot, gy0), (XC, gy0), (XC, gy0 + lw_), (XL, gy0 + lw_)])
        draw_dim_h(ax, XL, XC, -10, "", fs=4.8, font=FONT, above=False)
        draw_dim_h(ax, XC, 0, -10, "", fs=4.6, font=FONT, above=False)
        leader(ax, (XL + XC) / 2, -10, XL - 14, -18, f"LIP {fmt_mm(lt)}", ha="right", fs=4.8, color=DIM, font=FONT)
        leader(ax, XC / 2, -10, XL - 14, -28, f"{fmt_mm(lc)} clear", ha="right", fs=4.8, color=DIM, font=FONT)
        draw_dim_h(ax, 0, zw, -10, fmt_mm(zw), fs=5.2, font=FONT, above=False)
        draw_dim_h(ax, XL, zw, -34, fmt_mm(zw - XL), fs=5.6, font=FONT, above=False)
        draw_dim_h(ax, 0, zslot, zd + 8, f"SLOT {fmt_mm(zslot)}", fs=5.2, font=FONT)
        draw_dim_v(ax, XL - 3, gy0, gy0 + lw_, fmt_mm(lw_), fs=4.8, font=FONT)
        draw_dim_v(ax, XL - 16, 0, zd, fmt_mm(zd), fs=5.6, font=FONT)
        draw_dim_v(ax, zw + 10, 0, gy0, fmt_mm(gy0), fs=5.2, font=FONT)
        draw_dim_v(ax, zw + 10, gy0, gy0 + bw, fmt_in(bw), fs=5.2, font=FONT)
        m6_thru(ax, zlock_y, zslot, zw, horiz=True)
        draw_dim_v(ax, XL - 28, 0, zlock_y, fmt_mm(zlock_y), fs=5.0, font=FONT)
        ax.plot([XL - 28, zw], [zlock_y] * 2, **WIT)
        leader(ax, (zslot + zw) / 2, zlock_y - 3.5, zw + 10, -10, "M6 tapped THRU the inboard wall\n(Z lock, View D)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 0.5))
        leader(ax, zslot / 2, gy0 + bw * 0.9, 26, zd + 12, "C toward the J1 spacer: green bar edge-on\n+ UHMW pad; lips hook behind its edges", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        jy = sp["purple"][2] - zc[2]                         # purple bar's front face, from the carriage front face
        ax.add_patch(plt.Rectangle((zw, jy), 28, bt, fc="none", ec=OUT, lw=0.8, ls=(0, (4, 2)), zorder=4))
        for fy, sgn in ((jy, -1), (jy + bt, 1)):             # J2 fillet, both faces of the bar
            ax.add_patch(Polygon([(zw, fy), (zw + J2_FILLET, fy), (zw, fy + sgn * J2_FILLET)], closed=True, fc=OUT, ec=OUT, lw=0.5, zorder=5))
        draw_dim_v(ax, zw + 40, 0, jy, fmt_mm(jy), fs=5.2, font=FONT)
        draw_dim_v(ax, zw + 40, jy, jy + bt, fmt_in(bt), fs=5.2, font=FONT)
        leader(ax, zw + J2_FILLET / 3, jy - J2_FILLET / 3, zw + 6, -44,
               f"J2: purple bar end butts the inboard\nface, {J2_FILLET}mm fillet weld ALL ROUND\n(dashed bar, F4)", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG, relpos=(0, 1))

    def zside(ax):                                           # Z carriage, inboard face (Y across, Z up): overall size + the Z-lock tap
        _outline(ax, [(0, 0), (zd, 0), (zd, zh), (0, zh)])
        ax.add_patch(plt.Rectangle((gy0, 0), bw, zh, fc="none", ec=OUT, lw=0.6, ls=(0, (4, 2)), zorder=4))   # green-bar slot behind
        _hole(ax, zlock_y, zh - zlock_e, 2.5)
        ax.plot([zlock_y] * 2, [zh - zlock_e, -12], **WIT); ax.plot([zlock_y, zd + 10], [zh - zlock_e] * 2, **WIT)
        draw_dim_h(ax, 0, zd, -26, fmt_mm(zd), fs=5.6, font=FONT, above=False)
        draw_dim_h(ax, 0, zlock_y, -12, fmt_mm(zlock_y), fs=5.0, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, zh, fmt_mm(zh), fs=5.6, font=FONT)
        draw_dim_v(ax, zd + 10, zh - zlock_e, zh, fmt_mm(zlock_e), fs=5.0, font=FONT, right=True)
        leader(ax, zlock_y + 2, zh - zlock_e + 2, zd * 0.5, zh + 14, "M6 THRU (Z lock)", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        ax.text(gy0 + bw / 2, zh / 2, "green-bar slot\n(behind, dashed)", ha="center", va="center", fontsize=4.6, color=DIM, **FONT)

    film_wall = sz0
    notes = [
        f"X (SWING) CARRIAGE — 4 OFF · Z (TILT) CARRIAGE — 4 OFF · 304 SS, the bar's DELIVERED section (no squaring) — X: {XSLIDE_X_STOCK_IN[0]} × {XSLIDE_X_STOCK_IN[1]}in square bar, Z: ¾ × 2½in flat bar; saw to length + face the cut ends only · UHMW pads {fmt_mm(XSLIDE_UHMW_T)} + brass gib per F4:",
        f"1. X carriage: {fmt_num(L)} × {fmt_num(D)} × {fmt_mm(H)} block with a {fmt_num(FP_HANGER_W)} × {fmt_mm(D - nf)} deep NOTCH across its back face, full height. "
        f"The hanger plate (F6, {fmt_in(FP_HANGER_T)}) seats in the notch, {fmt_mm(D - nf - FP_HANGER_T)} under the cheeks; the cheeks bear on its edges so a side load at the rod end cannot "
        f"rotate it, and 2× M5 flat-head screws at ±{fmt_mm(FP_HANGER_BOLT_X)} on the centreline clamp it to the notch floor (taps drawn hidden — their axis lies in Views A/B).",
        f"2. Through-slot {fmt_num(slot_w)} × {fmt_mm(slot_h)} (height +0.1/0; width: bar + this carriage's 2 pads, measured, plus {XSLIDE_X_SLOT_PLAY[0]:.2f} to {XSLIDE_X_SLOT_PLAY[1]:.2f}mm) for the purple X way ({fmt_in(bt)} × {fmt_in(bw)} 304 flat) + a UHMW pad on each face + the gib on its "
        f"film-side edge: {fmt_mm(sy0)} from the front face; in Z the wall under the gib is {fmt_mm(film_wall)}, tapped {FP_GIB_SCREW_N}× M6 THRU at ±{fmt_mm(FP_GIB_SCREW_X)} on the slot's centerline for the gib set screws (M6×{FP_GIB_SCREW_L} flat tip, F4). Set the drag, then Loctite 243.",
        f"3. Z carriage: {fmt_num(zw + FP_ZKEEP_CLR + FP_ZKEEP_LIP_T)} × {fmt_num(zd)} × {fmt_mm(zh)}, a C (T-slot) wrapping the edge-on green Z way: "
        f"{fmt_mm(FP_ZKEEP_LIP_T)} lips reach {fmt_mm(FP_ZKEEP_LIP_W)} behind its edges with {fmt_mm(FP_ZKEEP_CLR)} running clearance off its back — the pad carries the "
        f"load, the lips only catch the bar if the carriage tries to lift off, so they never drag (the lock lever pulls the bar onto them). The plain J1 spacer ({fmt_in(FP_J1_SPACER_W)} bar, F4 View F) runs between the lips. The lock stud sits {FP_ZLOCK_OFFSET}mm off the bar centreline, clear of the bar screws. Slide it on from the bar's free end.",
        f"4. J2 — the purple X way is WELDED to the Z carriage: the bar end butts the carriage's inboard face square, {J2_FILLET}mm TIG fillet all round "
        "(308L filler). Weld first, then finish the green-way slot and check the bar square to it (±0.2mm over its length). "
        f"No bolts: the carriage is too narrow to take any, and a lap tongue would block the X carriage's rest position. Weld stress {_XBAR_SF[3]:.0f} MPa at the full-length lever (safety factor {_XBAR_SF[4]:.1f}, {_XBAR_SF[5]:.1f} at 2× dynamic).",
        f"5. LOCKS: M6 tapped through the X carriage FRONT wall onto the purple way (on CL, centered on the bar — Views A/B), and through the Z carriage INBOARD wall "
        f"onto the green way ({fmt_mm(FP_ZLOCK_Y)} from its front face, {fmt_mm(zlock_e)} from the lever-side end face — Views C/D) — tapped on EVERY carriage (identical parts), but only BL X, BL Z and BR Z take an M6 clamping lever (locks C2). Cut each lever's 16mm stud to {fmt_mm(FP_LOCK_STUD_L)}: it passes the {fmt_dia(FP_LOCK_PAD_HOLE_D)} hole in the pad (F4) and grips the bar with the hub still {fmt_mm(FP_LOCK_STUD_L - FP_ZLOCK_REACH)} (Z) or {fmt_mm(FP_LOCK_STUD_L - FP_XLOCK_REACH)} (X) off the carriage. Set the pose, then lock; the gibs only drag.",
        "6. Break all edges 0.5mm. General tolerance ±0.2mm on machined features; the outside faces are the bar as rolled (304 bar tolerance), not toleranced here; the Z carriage's slot width +0.1/−0mm. Corner = TL shown; the other three are identical (mirror the notch side for R corners).",
    ]
    _fab_sheet("F5", "film-plane-f5.png", "X (swing) + Z (tilt) carriages — notched X block, open-U Z block, slots, M5 + J2 weld",
               [([0.02, 0.40, 0.30, 0.52], (-30, L + 80), (-56, D + 40), "A — X CARRIAGE, PLAN (notch at the back)", xplan),
                ([0.31, 0.40, 0.22, 0.52], (-40, D + 60), (-30, H + 34), "B — X CARRIAGE, END VIEW (along the purple bar)", xelev),
                ([0.52, 0.40, 0.25, 0.52], (-58, zw + 70), (-48, zd + 34), "C — Z CARRIAGE, PLAN + J2 WELD", zplan),
                ([0.78, 0.40, 0.20, 0.52], (-22, zd + 30), (-40, zh + 26), "D — Z CARRIAGE, INBOARD FACE (lever end up)", zside)], notes)

def sheet_f6():
    """X-carriage hanger plate — 3/8in 304, Ø13 clearance hole for the rod-end shank at the joint end, 2× countersunk M5 at the carriage end."""
    fpm, sp = _fab_corner()
    hg = sp["hanger"]; Wd, T, Hh = hg[4], hg[5], hg[6]
    jz = sp["ujoint_out"][3]
    z0 = hg[3]
    bore_z = jz - z0                                          # bore centre from the plate's bottom (frame-side) end … top corner: plate runs UP from the joint
    hb = sp["hanger_bolts"]; bolt_z = hb[0][3] - z0
    bx = FP_HANGER_BOLT_X
    bore_d = 13.0
    csk_d = 10.4
    ball_y = next(q[2] for nm, q in sp["rod_end"][1] if nm.startswith("Rod end ball (turns"))
    shank_set = hg[2] - ball_y                                 # ball centre → hanger front face (the rod-end shank's set)
    jam_t = 7.9                                               # ½-20 thin jam nut, 5/16in
    closer = shank_set - jam_t - FP_ROD_END_THREAD_START      # front nut runs out of thread
    further = FP_ROD_END_CTR_LEN - (shank_set + T + jam_t)    # back nut reaches the shank end

    def face(ax):
        _outline(ax, [(0, 0), (Wd, 0), (Wd, Hh), (0, Hh)])
        ax.plot([Wd / 2] * 2, [-8, Hh + 8], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=4)
        _hole(ax, Wd / 2, bore_z, bore_d / 2)
        for dx in (-bx, bx):
            _hole(ax, Wd / 2 + dx, bolt_z, 2.75)
            draw_circle(ax, Wd / 2 + dx, bolt_z, csk_d / 2, lw=0.6, color=OUT, ls=(0, (3, 2)), zorder=6)   # csk on the back face (hidden)
        for x, y in ((Wd / 2, bore_z), (Wd / 2 - bx, bolt_z), (Wd / 2 + bx, bolt_z)):
            ax.plot([x, -14], [y, y], **WIT)
        draw_dim_h(ax, 0, Wd, -16, fmt_mm(Wd), fs=5.8, font=FONT, above=False)
        draw_dim_h(ax, Wd / 2 - bx, Wd / 2 + bx, Hh + 22, f"{fmt_mm(2 * bx)} (±{fmt_mm(bx)} on CL)", fs=5.2, font=FONT)
        draw_dim_h(ax, 0, Wd / 2 - bx, Hh + 8, fmt_mm(Wd / 2 - bx), fs=5.0, font=FONT)
        draw_dim_h(ax, Wd / 2 + bx, Wd, Hh + 8, fmt_mm(Wd / 2 - bx), fs=5.0, font=FONT)
        for dx in (-bx, bx):
            ax.plot([Wd / 2 + dx] * 2, [bolt_z, Hh + 22], **WIT)
        draw_dim_v(ax, -26, 0, Hh, fmt_mm(Hh), fs=5.8, font=FONT)
        draw_dim_v(ax, -14, 0, bore_z, fmt_mm(bore_z), fs=5.0, font=FONT)
        draw_dim_v(ax, Wd + 12, 0, bolt_z, fmt_mm(bolt_z), fs=5.0, font=FONT)
        leader(ax, Wd / 2, bore_z + bore_d / 2, Wd + 22, bore_z + 30, f"{fmt_dia(bore_d)} THRU on CL — clearance for the rod-end shank\n(a ½-20 jam nut each side, Loctite 243)", fs=5.2, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, Wd / 2 + bx, bolt_z + 5, Wd + 22, bolt_z + 26, f"2× Ø5.5 thru, 90° countersink {fmt_dia(csk_d)}\n(back face, dashed) — M5 flat-head into the X carriage", fs=5.2, color=OUT, font=FONT, bbox=LBL_BG)

    def edge(ax):
        _outline(ax, [(0, 0), (T, 0), (T, Hh), (0, Hh)])
        draw_dim_h(ax, 0, T, -14, fmt_stock(T), fs=5.6, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, Hh, fmt_mm(Hh), fs=5.6, font=FONT)
        ax.text(T + 6, Hh * 0.9, "← rod-end side (front)\n   countersinks on the back", fontsize=5.0, color=DIM, va="center", **FONT)

    notes = [
        f"HANGER PLATE — 4 OFF · 304 SS plate {fmt_stock(T)} · laser/waterjet cut, then drill + ream:",
        f"1. {fmt_num(Wd)} × {fmt_num(Hh)} × {fmt_in(T)}. The {fmt_dia(bore_d)} clearance hole sits on the rod-end axis, {FP_UJ_INSET}mm in from the frame corner in the "
        f"assembly; the shank passes through and a ½-20 jam nut each side clamps the plate — slide the shank to set the corner's depth "
        f"({fmt_mm(closer)} closer to {fmt_mm(further)} further), then torque both nuts with Loctite 243.",
        f"2. The carriage end seats in the X carriage's notch (F5) — its edges bear on the notch cheeks — and 2× M5 flat-head screws at ±{fmt_mm(bx)} on the "
        f"centreline pull it down; countersinks on the BACK face, heads flush (the plate's back face sits {fmt_mm(XSLIDE_X_NOTCH_D - T)} under the cheeks). "
        f"Countersink rim {fmt_mm(Wd / 2 - bx - csk_d / 2)} from the plate edge.",
        "3. No twist lock: the rod end's ball turns on its bolt; the 3 rail brakes + 3 slide levers fix the whole plane (Sheet F1).",
        "4. Break edges 0.5mm; general tolerance ±0.2mm; bore position ±0.1mm to the countersink pair.",
    ]
    _fab_sheet("F6", "film-plane-f6.png", "X-carriage hanger plate — 3/8in 304, Ø13 clearance for the rod end + 2× countersunk M5",
               [([0.06, 0.36, 0.55, 0.58], (-40, Wd + 90), (-40, Hh + 34), "A — FACE (from the rod-end side)", face),
                ([0.64, 0.36, 0.30, 0.58], (-30, T + 70), (-40, Hh + 20), "B — EDGE", edge)], notes)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F7 — 304 CORNER GUSSET (flat L-plate) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f7():
    reset_label_registry()
    leg, L, t = CORNER_PLATE_LEG, CORNER_PLATE_CUT, CORNER_PLATE_T   # arm width · overall span · ¼in plate
    edge, sp, p0 = CORNER_PLATE_HOLE_EDGE, CORNER_PLATE_HOLE_SP, CORNER_PLATE_HOLE_P0
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — flat L-gusset profile + drilling layout (datum = frame corner, bottom-left) ──
    axA = fig.add_axes([0.08, 0.40, 0.74, 0.52]); axA.set_aspect("equal"); axA.axis("off")
    axA.set_xlim(-84, L + 170); axA.set_ylim(-80, L + 52)
    Lpath = [(0, 0), (L, 0), (L, leg), (leg, leg), (leg, L), (0, L)]       # flat L outline: two 'leg'-wide arms, 'L' overall
    axA.add_patch(Polygon(Lpath, closed=True, fc="white", ec=OUT, lw=1.6, zorder=3))   # blueprint — no fill color
    b1, b2 = p0, p0 + sp                                                   # J5 pair along each arm (3D: corner_slide_parts frame_bolts)
    j5_h = [(b1, edge), (b2, edge)]                                        # bottom-member bolts (horizontal arm), on the frame leg
    j5_v = [(edge, b1), (edge, b2)]                                        # left-member bolts (vertical arm)
    for hx, hy in j5_h + j5_v:
        draw_circle(axA, hx, hy, 3.4, lw=1.1, color=C_FRAME, zorder=6)
    ux = uz = FP_UJ_INSET                                                 # rod-end joint centre — on the 2in frame leg
    for dx in (-FP_CLEVIS_SCREW_X, FP_CLEVIS_SCREW_X):                    # 2× Ø6.6 csk (image side) for the clevis-U base screws
        draw_circle(axA, ux + dx, uz, 3.3, lw=1.1, color=OUT, zorder=6)
        draw_circle(axA, ux + dx, uz, 6.2, lw=0.5, color=OUT, zorder=6)
    # hole-locating dims OUTSIDE the piece — X-dims stacked BELOW, Z-dims stacked LEFT; overall outermost. Arm width on the right.
    draw_dim_v(axA, L + 22, 0, leg, f"{fmt_mm(leg)} arm", fs=5.4, font=FONT)
    draw_dim_v(axA, L + 22, leg, L, f"{fmt_mm(L - leg)} cut-out", fs=5.4, font=FONT)
    draw_dim_h(axA, 0, leg, L + 10, f"{fmt_mm(leg)} arm", fs=5.4, font=FONT)
    draw_dim_h(axA, leg, L, L + 10, f"{fmt_mm(L - leg)} cut-out", fs=5.4, font=FONT)
    axA.plot([L, L + 22], [L, L], **WIT); axA.plot([L, L], [leg, L + 10], **WIT)
    draw_dim_h(axA, ux - FP_CLEVIS_SCREW_X, ux + FP_CLEVIS_SCREW_X, uz + 14, f"{fmt_mm(2 * FP_CLEVIS_SCREW_X)} (±{fmt_mm(FP_CLEVIS_SCREW_X)})", fs=4.8, font=FONT)
    for dx in (-FP_CLEVIS_SCREW_X, FP_CLEVIS_SCREW_X):
        axA.plot([ux + dx] * 2, [uz + 6, uz + 14], **WIT)
    # the J5 edge row and the rod-end joint are separate constants (1mm apart) — each gets its own band
    band = {v: -12 - 10 * i for i, v in enumerate(sorted({edge, ux, b1, b2}))}
    for v in band:
        draw_dim_h(axA, 0, v, band[v], fmt_mm(v), fs=5.0, font=FONT, above=False)
        draw_dim_v(axA, band[v], 0, v, fmt_mm(v), fs=5.0, font=FONT)
    ov_band = min(band.values()) - 12
    draw_dim_h(axA, 0, L, ov_band, f"{fmt_mm(L)} overall", fs=5.8, font=FONT, above=False)
    draw_dim_v(axA, ov_band, 0, L, f"{fmt_mm(L)} overall", fs=5.8, font=FONT)
    # witness lines — trace EACH hole OUT to its own dim band (down to the X band, left to the Z band)
    for hx, hy in j5_h + j5_v + [(ux, uz)]:
        axA.plot([hx, hx], [hy, band[hx]], color=DIM, lw=0.3, ls=(0, (2, 2)), zorder=4)
        axA.plot([hx, band[hy]], [hy, hy], color=DIM, lw=0.3, ls=(0, (2, 2)), zorder=4)
    leader(axA, b2, edge, L - 15, -10, f"J5: 2× M6 → 6061 frame\n(per member, ×2 members) · {sp}mm pitch", ha="left", fs=5.5, color=C_FRAME, font=FONT, bbox=LBL_BG)
    leader(axA, ux + FP_CLEVIS_SCREW_X + 3, uz + 3, 45, 62, f"2× Ø6.6 at ±{FP_CLEVIS_SCREW_X}mm —\nclevis-U base screws\n(M6×25 flat-head from the\nimage side, through the\nframe leg; F12)", ha="left", fs=5.5, color=C_SWING, font=FONT, bbox=LBL_BG)
    axA.text(-68, L + 40, "A — FLAT L-GUSSET  (laser/waterjet cut, ¼in 304 plate; datum = frame corner, dims to hole centers)", fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.06, 0.085, 0.90, 0.22]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "304 SS CORNER GUSSET — 4 OFF (L/R mirror pair: BL/TL handed opposite BR/TR):",
        "LASER/WATERJET CUT from ¼in 304 plate — ONE flat L-profile, NO forming/bend. Deburr edges + holes; "
        "J5 M6→Ø6.5 close fit; clevis screws M6→Ø6.6, line-drilled with the frame leg (countersunk in the leg's image face).",
        f"1. FLAT L-GUSSET: two {fmt_mm(leg)} arms, {fmt_mm(L)} overall, {fmt_stock(t)} thick — lies FLAT on the "
        "film-frame back, both arms coplanar in the frame plane; the clevis U screws to it (Sheet F12).",
        "2. STAINLESS + NOT expendable (the 6061 perimeter angle stays the expendable part): the corner joint funnels the "
        "whole corner load into a few bolts, so the gusset carries it in steel; 304 suits the cyanotype splash zone.",
        f"3. FRAME bolts — J5: 2× M6 into EACH 6061 frame member (×2 members) at {sp}mm spacing, {fmt_mm(edge)} from the gusset's outer edge (on the frame's "
        f"in-plane leg), {fmt_mm(L - b2)} end distance. ROD END — the clevis U sits {FP_UJ_INSET}mm in from the corner both ways, centred on the two clevis screws (Sheets E6, F12). "
        "Hole coordinates in View A.",
        "4. The corner is CARRIED BY the X-slide THROUGH the rod end — the gusset carries only the clevis U "
        "(Sheet E6 shows the square-on connection).",
    ], 20, 98, 4.6, fs=6.2, title_fs=6.8, color=DIM, width=58, wrap=150, font=FONT)

    ax_tb = fig.add_axes([0.06, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F7 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="304 corner GUSSET (laser-cut ¼in flat L-plate, ×4) — fabrication detail: profile + drilling layout",
                scale_note="A/B 1:1 (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f7.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f7.png")

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F8 — FILM-PLANE FRAME WELDMENT (2×2×⅛ 6061 angle) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f8():
    reset_label_registry()
    C_BOLT = "#3A3A42"
    leg, at = FP_ANGLE_LEG, FP_ANGLE_T
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    # ── View A — full frame front elevation, to scale ──────────────────────────
    axA = fig.add_axes([0.06, 0.50, 0.88, 0.40]); axA.set_aspect("equal"); axA.axis("off")
    m = 300
    axA.set_xlim(-m, FP_FRAME_W + m); axA.set_ylim(-m, FP_FRAME_H + m + 120)
    # perimeter angle band (outer − inner)   (ACM ghost dropped — single-part view is monochrome)
    axA.add_patch(Rectangle((0, 0), FP_FRAME_W, FP_FRAME_H, fc="none", ec=OUT, lw=1.6, zorder=3))
    axA.add_patch(Rectangle((leg, leg), FP_FRAME_W - 2 * leg, FP_FRAME_H - 2 * leg, fc="none", ec=OUT, lw=1.0, ls=(0, (4, 3)), zorder=3))
    for corner in [(0, 0), (FP_FRAME_W, 0), (0, FP_FRAME_H), (FP_FRAME_W, FP_FRAME_H)]:
        axA.add_patch(Circle(corner, 70, fc="none", ec=DIM, lw=1.6, zorder=5))          # weld ring (mono)
    draw_dim_h(axA, 0, FP_FRAME_W, -150, f"{FP_FRAME_W}mm  (frame outer)", fs=6.6, font=FONT, above=False)
    draw_dim_v(axA, -150, 0, FP_FRAME_H, f"{FP_FRAME_H}mm", fs=6.6, font=FONT)
    leader(axA, 70, FP_FRAME_H - 70, 620, FP_FRAME_H + 150, "4 CORNER welds (fillet, all-round) —\nthe ONLY joints; edges are single 16 ft lengths", ha="left", fs=6.0, color=DIM, font=FONT, bbox=LBL_BG)
    axA.text(FP_FRAME_W / 2, FP_FRAME_H * 0.5,
             "2×2×⅛in 6061-T6 PLAIN angle — leg opens INBOARD (muslin capture channel).\n"
             "EXPENDABLE part: inspect annually, replace on pitting (the ACM carries flatness).\n"
             f"Splice-free cut plan from 3× 16 ft lengths: 2 → horizontal edges ({FP_FRAME_W}mm each),\n"
             f"1 → both verticals ({FP_FRAME_H}mm ×2). No mid-span splices — only the 4 corners join.",
             fontsize=6.4, ha="center", va="center", color=DIM, **FONT, zorder=6,
             bbox=dict(fc="white", ec=OUT, lw=0.6, alpha=0.9, pad=6))
    axA.text(-m, FP_FRAME_H + m + 20, "A — FRAME FRONT ELEVATION  (to scale; fixed-size rigid rectangle)", fontsize=7.6, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View B — welded corner detail ──────────────────────────────────────────
    axB = fig.add_axes([0.08, 0.10, 0.36, 0.34]); axB.set_aspect("equal"); axB.axis("off")
    axB.set_xlim(-30, 230); axB.set_ylim(-30, 230)
    axB.add_patch(Rectangle((0, 0), 200, leg, fc="white", ec=OUT, lw=1.2, zorder=3))       # horizontal member leg — single-part → monochrome
    axB.add_patch(Rectangle((0, 0), leg, 200, fc="white", ec=OUT, lw=1.2, zorder=3))       # vertical member leg
    axB.plot([leg, 0, leg], [leg, 0, leg], color="none")
    axB.plot([0, leg], [leg, 0], color=OUT, lw=2.2, zorder=6)                              # miter/weld line
    for tx, ty in [(10, leg + 4), (leg + 4, 10)]:
        axB.plot([tx, tx + 6], [ty, ty + 6], color=OUT, lw=1.0, zorder=6)
    leader(axB, leg / 2, leg / 2, 120, 150, "MITER + fillet weld all-round\n(4 corners identical)", ha="left", fs=6.0, color=DIM, font=FONT, bbox=LBL_BG)
    draw_dim_h(axB, 0, leg, -14, f"{fmt_stock(leg)} leg", fs=5.6, font=FONT, above=False)
    axB.text(-30, 218, "B — WELDED CORNER", fontsize=7.4, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View C — member section of the angle alone + the M4 hole row (single part → monochrome; the ACM, its screws
    #    and the muslin are assembled on Sheet E9 View A) ──────────────────────────────────────────────────────────
    from tbs_constants import FP_ACM_HOLE_D, FP_ACM_SCREW_IN, FP_ACM_SCREW_END, FP_ACM_SCREW_N_TOP, FP_ACM_SCREW_N_SIDE, fp_acm_screw_xs
    axC = fig.add_axes([0.52, 0.10, 0.42, 0.34]); axC.set_aspect("equal"); axC.axis("off")
    axC.set_xlim(-18, leg + 40); axC.set_ylim(-18, leg + 34)
    fr = at
    fill_arc = [(at + fr + fr * np.cos(np.radians(a)), at + fr + fr * np.sin(np.radians(a))) for a in np.linspace(270, 180, 8)]
    l_pts = [(0, 0), (leg, 0), (leg, at)] + fill_arc + [(at, leg), (0, leg)]
    axC.add_patch(plt.Polygon(l_pts, closed=True, facecolor="white", edgecolor=OUT, lw=1.3, hatch="///", zorder=3))
    m4 = FP_ACM_HOLE_D
    for dy in (-m4 / 2, m4 / 2):                           # the clearance hole through the flat leg (hidden lines)
        axC.plot([0, at], [FP_ACM_SCREW_IN + dy] * 2, color=OUT, lw=0.8, ls=(0, (2, 1.5)), zorder=6)
    axC.add_patch(Rectangle((0, FP_ACM_SCREW_IN - m4 / 2), at, m4, fc="white", ec="none", zorder=5))
    draw_cl_h(axC, -4, at + 6, FP_ACM_SCREW_IN, color=OUT)
    top_xs, side_xs = fp_acm_screw_xs(FP_FRAME_W), fp_acm_screw_xs(FP_FRAME_H)
    leader(axC, at, FP_ACM_SCREW_IN, leg + 6, leg * 0.72,
           f"{fmt_dia(FP_ACM_HOLE_D)} THRU the flat leg (M4 clearance, no tap), {FP_ACM_SCREW_N} in all:\n"
           f"top member {FP_ACM_SCREW_N_TOP} at {fmt_mm(top_xs[1] - top_xs[0])}, each side {FP_ACM_SCREW_N_SIDE} at {fmt_mm(side_xs[1] - side_xs[0])},\n"
           f"first + last {fmt_mm(FP_ACM_SCREW_END)} from each member end (clear of\nthe corner gusset); bottom member none.\n"
           f"Match-drill the ACM {fmt_dia(FP_ACM_HOLE_D)}, 90° countersink\nuntil the head sits flush.", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axC, at / 2, leg * 0.88, leg + 6, leg, "FLAT LEG — the ACM backing lies on its\ninner face (assembly: Sheet E9 View A)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axC, leg * 0.75, at / 2, leg + 6, leg * 0.22, "UPSTAND — toward the pinhole", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    draw_dim_v(axC, -10, 0, leg, fmt_stock(leg), fs=5.6, font=FONT)
    draw_dim_v(axC, at + 9, 0, FP_ACM_SCREW_IN, fmt_mm(FP_ACM_SCREW_IN), fs=5.4, font=FONT, right=True)
    draw_dim_h(axC, 0, at, leg + 8, fmt_in(at), fs=5.4, font=FONT)
    axC.text(-18, leg + 22, "C — MEMBER SECTION + M4 HOLE ROW", fontsize=7.4, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View D — section through one J5 screw: its tip in the blind relief hole in the ACM's back ──────────────────
    axD = fig.add_axes([0.355, 0.10, 0.19, 0.34]); axD.set_aspect("equal"); axD.axis("off")
    gp, dt, e = CORNER_PLATE_T, DIBOND_T, CORNER_PLATE_HOLE_EDGE
    axD.set_xlim(-14, 26); axD.set_ylim(-16, 50)
    rr, x_acm, tx = FP_J5_RELIEF_D / 2, -at - dt, gp + 2.6
    axD.add_patch(Polygon([(x_acm, at), (-at, at), (-at, e - rr), (-at - FP_J5_RELIEF_DEPTH, e - rr), (-at - FP_J5_RELIEF_DEPTH, e + rr), (-at, e + rr), (-at, leg), (x_acm, leg)],
                          closed=True, fc="white", ec=OUT, lw=1.0, hatch="xxx", zorder=3))
    axD.add_patch(Rectangle((-at, 0), at, leg, fc="white", ec=OUT, lw=1.0, hatch="///", zorder=3))
    axD.add_patch(Rectangle((0, 0), gp, leg, fc="white", ec=OUT, lw=1.0, hatch="\\\\\\", zorder=3))
    x_h, x_sh = gp - FP_J5_SUNK, gp - FP_J5_SUNK - 3.3       # head face · head underside (92125A234: Ø12 × 3.3mm)
    axD.add_patch(Polygon([(x_h - FP_J5_SCREW_L, e - 3), (x_sh, e - 3), (x_h, e - 6), (x_h, e + 6), (x_sh, e + 3), (x_h - FP_J5_SCREW_L, e + 3)], closed=True, fc="#D8D8DC", ec=OUT, lw=1.0, zorder=6))
    draw_dim_v(axD, x_acm - 3, 0, e, fmt_mm(e), fs=5.4, font=FONT)
    draw_dim_h(axD, x_acm, -at, -4, f"{dt}mm ACM", fs=5.0, font=FONT, above=False)
    leader(axD, -at - FP_J5_RELIEF_DEPTH + 0.4, e + rr - 0.4, tx, leg * 0.9, f"RELIEF HOLE {fmt_dia(FP_J5_RELIEF_D)} × {FP_J5_RELIEF_DEPTH}mm\nDEEP, BLIND, from the ACM's\nback, 16 off: one at each J5\ntip ({fmt_mm(FP_J5_TIP)} past the leg)", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axD, x_acm, e - leg / 4, tx, e - leg / 4, f"image side stays whole\n({dt - FP_J5_RELIEF_DEPTH}mm left), under the\nmagnet strip", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axD, x_h, e, tx, e + 4, "J5 M6×10 (Sheet F7):\ngusset + frame leg", ha="left", fs=5.4, color=OUT, font=FONT, bbox=LBL_BG)
    axD.text(-14, -14, f"First + second hole {CORNER_PLATE_HOLE_P0}mm and {CORNER_PLATE_HOLE_P0 + CORNER_PLATE_HOLE_SP}mm from\nthe frame corner on each member", fontsize=5.4, color=OUT, ha="left", va="bottom", **FONT)
    axD.text(-14, leg + 7 - 2, "D — J5 RELIEF IN THE ACM", fontsize=7.4, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.06, 0.075, 0.90, 0.015]); ax_n.axis("off")   # spacer
    ax_tb = fig.add_axes([0.06, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F8 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle=f"Film-plane frame weldment ({FP_FRAME_W}×{FP_FRAME_H}mm, 2×2×⅛in 6061 angle) — elevation, corner weld, member section + hole row, J5 relief",
                scale_note="A to scale · B/C enlarged (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f8.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f8.png")

def _round_hole(ax, cx, cy, r, color=None, ls="-", lw=1.1, cross=True):
    """A drilled hole that RENDERS circular on a non-aspect-equal axis (the flat-bar
    views are length-compressed, so a plain Circle would come out elliptical). Reads
    the live data-per-inch on each axis and stretches the marker to cancel it."""
    color = color or OUT
    fig = ax.figure
    bb = ax.get_position()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    xpi = (x1 - x0) / (bb.width * fig.get_figwidth())
    ypi = (y1 - y0) / (bb.height * fig.get_figheight())
    k = ypi / xpi                                   # >1 ⇒ x LESS compressed → narrow the x marker to render circular
    ax.add_patch(Ellipse((cx, cy), 2 * r / k, 2 * r, fill=False, ec=color, lw=lw, ls=ls, zorder=5))
    if cross:
        ax.plot([cx - r / k * 1.4, cx + r / k * 1.4], [cy, cy], color=color, lw=0.5, zorder=6)
        ax.plot([cx, cx], [cy - r * 1.4, cy + r * 1.4], color=color, lw=0.5, zorder=6)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET F9 — WALL-SEAT SADDLE (ICP-11) — FABRICATION DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def sheet_f9():
    reset_label_registry()
    pw, pt = FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PLATE_T          # back-plate 150 wide · 8 thick
    proj, st, gh = FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T, FP_CORNER_SEAT_GUSSET_H
    sw, ush = FP_SADDLE_W, FP_JOINT_TOP_H                                      # seat + upstand width (X) · upstand height, level with the plate top
    seat0 = gh                                                        # seat underside above the back-plate bottom
    bph = gh + st + FP_JOINT_TOP_H                                    # back-plate height
    hx = (pw / 2 - FP_SADDLE_BOLT_DX, pw / 2 + FP_SADDLE_BOLT_DX)     # 4× M12, rows set from the plate top
    hz = (bph - FP_JOINT_BOLT_EDGE - FP_SADDLE_BOLT_DZ, bph - FP_JOINT_BOLT_EDGE)
    exh = FP_SADDLE_EXT_H
    ehz = (exh - FP_JOINT_BOLT_EDGE - FP_SADDLE_BOLT_DZ, exh - FP_JOINT_BOLT_EDGE)
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)

    def holes(ax, xs, zs, x0=0, z0=0):
        for x in xs:
            for z in zs:
                draw_circle(ax, x0 + x, z0 + z, 6.75, lw=1.1, color=OUT, zorder=6)

    # ── View A — weldment FRONT (looking at the wall): back-plate + seat/upstand + M12 pattern ──
    axA = fig.add_axes([0.04, 0.34, 0.34, 0.58]); axA.set_aspect("equal"); axA.axis("off")
    axA.set_xlim(-70, pw + 70); axA.set_ylim(-50, bph + 30)
    axA.add_patch(Rectangle((0, 0), pw, bph, fc="white", ec=OUT, lw=1.4, zorder=3))
    sx0 = (pw - sw) / 2
    axA.add_patch(Rectangle((sx0, seat0), sw, st, fc="white", ec=OUT, lw=1.0, zorder=4))              # seat edge-on
    axA.add_patch(Rectangle((sx0, seat0 + st), sw, ush, fc="white", ec=OUT, lw=1.0, zorder=4))        # upstand
    holes(axA, hx, hz)
    for x in hx:
        axA.plot([x, x], [hz[0], -14], **WIT)
    for z in hz:
        axA.plot([pw, pw + 14], [z, z], **WIT)
    draw_dim_h(axA, 0, pw, -34, f"{fmt_mm(pw)}", fs=5.6, font=FONT, above=False)
    draw_dim_h(axA, 0, hx[0], -16, f"{fmt_mm(hx[0])}", fs=5.0, font=FONT, above=False)
    draw_dim_h(axA, hx[0], hx[1], -16, f"{fmt_mm(hx[1] - hx[0])}", fs=5.0, font=FONT, above=False)
    draw_dim_h(axA, sx0, sx0 + sw, bph + 10, f"seat/upstand {sw}mm, centered", fs=5.0, font=FONT)
    draw_dim_v(axA, -40, 0, bph, f"{fmt_mm(bph)}", fs=5.6, font=FONT)
    draw_dim_v(axA, -18, 0, seat0, f"{fmt_mm(seat0)}", fs=5.0, font=FONT)
    draw_dim_v(axA, pw + 16, 0, hz[0], f"{fmt_mm(hz[0])}", fs=5.0, font=FONT, right=True)
    draw_dim_v(axA, pw + 16, hz[0], hz[1], f"{fmt_mm(hz[1] - hz[0])}", fs=5.0, font=FONT, right=True)
    leader(axA, hx[1] + 5, hz[1] + 5, pw + 10, bph + 4, "4× Ø13.5 (M12)", ha="left", fs=5.2, color=OUT, font=FONT, bbox=LBL_BG)
    axA.text(-70, bph + 42, "A — WELDMENT FRONT  (back-plate face, 1:2)", fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View B — weldment SIDE: back-plate edge, seat, upstand, gusset ──
    axB = fig.add_axes([0.35, 0.34, 0.30, 0.58]); axB.set_aspect("equal"); axB.axis("off")
    axB.set_xlim(-46, proj + 60); axB.set_ylim(-50, bph + 30)
    axB.add_patch(Rectangle((0, 0), pt, bph, fc="white", ec=OUT, lw=1.4, zorder=3))                   # back-plate
    axB.add_patch(Rectangle((pt, seat0), proj, st, fc="white", ec=OUT, lw=1.2, zorder=4))             # seat
    axB.add_patch(Rectangle((pt, seat0 + st), pt, ush, fc="white", ec=OUT, lw=1.2, zorder=4))         # upstand on the seat, at the plate face
    axB.add_patch(Polygon([(pt, seat0), (pt, seat0 - gh), (pt + proj, seat0)], closed=True, fc="white", ec=OUT, lw=1.1, zorder=3))
    draw_dim_h(axB, pt, pt + proj, seat0 - gh - 16, f"{proj}mm", fs=5.4, font=FONT, above=False)
    draw_dim_h(axB, 0, pt, bph + 8, fmt_in(pt), fs=5.0, font=FONT)
    draw_dim_v(axB, pt + proj + 12, seat0 - gh, seat0, f"gusset {gh}mm", fs=5.0, font=FONT, right=True)
    draw_dim_v(axB, pt + proj + 12, seat0, seat0 + st, fmt_in(st), fs=5.0, font=FONT, right=True)
    draw_dim_v(axB, -14, seat0 + st, seat0 + st + ush, f"upstand {ush}mm", fs=5.0, font=FONT)
    draw_dim_v(axB, -30, 0, bph, fmt_mm(bph), fs=5.6, font=FONT)
    leader(axB, pt + proj * 0.35, seat0 - gh * 0.3, 60, 30, f"gusset {fmt_in(pt)}, on the\nseat centerline", ha="left", fs=5.2, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axB, pt * 1.5, seat0 + st + ush * 0.7, 40, bph - 10, "the rail END butts the upstand", ha="left", fs=5.2, color=OUT, font=FONT, bbox=LBL_BG)
    for y in FP_BR_SEAT_SCREW_YD:                          # 2× M8 tapped THRU the seat, Yd from the upstand face (rail end)
        for dx in (-3.4, 3.4):
            axB.plot([2 * pt + y + dx] * 2, [seat0, seat0 + st], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=6)
    draw_dim_h(axB, 2 * pt, 2 * pt + FP_BR_SEAT_SCREW_YD[0], seat0 + st + 6, f"{FP_BR_SEAT_SCREW_YD[0]}mm", fs=4.6, font=FONT)
    draw_dim_h(axB, 2 * pt + FP_BR_SEAT_SCREW_YD[0], 2 * pt + FP_BR_SEAT_SCREW_YD[1], seat0 + st + 6, f"{FP_BR_SEAT_SCREW_YD[1] - FP_BR_SEAT_SCREW_YD[0]}mm", fs=4.6, font=FONT)
    leader(axB, 2 * pt + FP_BR_SEAT_SCREW_YD[1], seat0 + st / 2, proj - pt, seat0 + 40, "2× M8 tapped THRU the seat\n(rail screwed down, F2)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
    axB.text(-40, bph + 22, "B — WELDMENT SIDE  (1:2)", fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View C — exterior spreader plate (outside the wall) ──
    axC = fig.add_axes([0.65, 0.62, 0.22, 0.30]); axC.set_aspect("equal"); axC.axis("off")
    axC.set_xlim(-40, pw + 30); axC.set_ylim(-50, exh + 30)
    axC.add_patch(Rectangle((0, 0), pw, exh, fc="white", ec=OUT, lw=1.4, zorder=3))
    holes(axC, hx, ehz)
    draw_dim_h(axC, 0, pw, -30, f"{fmt_mm(pw)}", fs=5.4, font=FONT, above=False)
    draw_dim_h(axC, 0, hx[0], -14, f"{fmt_mm(hx[0])}", fs=5.0, font=FONT, above=False)
    draw_dim_v(axC, -26, 0, exh, f"{fmt_mm(exh)}", fs=5.4, font=FONT)
    draw_dim_v(axC, -12, 0, ehz[0], f"{fmt_mm(ehz[0])}", fs=5.0, font=FONT)
    draw_dim_v(axC, -12, ehz[0], ehz[1], fmt_mm(ehz[1] - ehz[0]), fs=5.0, font=FONT)
    draw_dim_h(axC, hx[0], hx[1], -14, f"{fmt_mm(hx[1] - hx[0])}", fs=5.0, font=FONT, above=False)
    for x in hx:
        for z in ehz:
            axC.plot([x, x], [z, -14], **WIT); axC.plot([x, -12], [z, z], **WIT)
    axC.text(-40, exh + 22, f"C — EXTERIOR PLATE  ({fmt_in(pt)}, 4× Ø13.5)", fontsize=7.2, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── View D — LEFT drop-in seat variant (BL/TL near), seat PLAN + side plate: dowels + gusset instead of the M8 holes ──
    #    Yd runs RIGHT → LEFT (the near wall at the right): the plan is seen from above (cargo-door edge at the bottom) and the
    #    gusset elevation below it is seen from the cargo-door side.
    axD = fig.add_axes([0.65, 0.335, 0.27, 0.28]); axD.set_aspect("equal"); axD.axis("off")
    ze = -sw / 2 - 48 - ush                                                                 # gusset elevation: seat-top line
    axD.set_xlim(proj + 70, -30); axD.set_ylim(ze - 34, sw / 2 + 36)
    xD_l, xD_r = axD.get_xlim()                                                                            # page-left / page-right edges
    axD.add_patch(Rectangle((0, -sw / 2 - FP_SADDLE_LEDGE), proj, sw + FP_SADDLE_LEDGE, fc="white", ec=OUT, lw=1.2, zorder=3))                # seat, from the back-plate face
    axD.add_patch(Rectangle((0, -sw / 2 - FP_SADDLE_LEDGE), pt, sw + FP_SADDLE_LEDGE, fc="white", ec=OUT, lw=1.0, zorder=4))                  # upstand
    axD.plot([-6, proj + 6], [0, 0], color=DIM, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=4)                    # rail flange centerline
    for dy in FP_LIFT_NEAR_PIN_YD:
        draw_circle(axD, dy, 9, FP_LIFT_PIN_D / 2, lw=1.0, color=OUT, zorder=6)
        axD.plot([dy, dy], [9, -sw / 2 - 8], **WIT)
    lo = -FP_RAIL_FLANGE / 2                                                                               # side leg inner face = rail web outer face
    l0 = pt                                                                                                # gusset starts at the upstand face
    axD.add_patch(Rectangle((l0, lo - FP_LIFT_NEAR_LEG_T), FP_LIFT_NEAR_LEG_L, FP_LIFT_NEAR_LEG_T, fc=C_STEEL, ec=OUT, lw=0.9, zorder=6))   # side plate (plan)
    # side plate ELEVATION (from the cargo-door side), same Yd scale, below the plan
    axD.add_patch(Rectangle((0, ze - FP_CORNER_SEAT_T), proj, FP_CORNER_SEAT_T, fc="white", ec=OUT, lw=0.8, zorder=3))      # seat (edge)
    axD.add_patch(Rectangle((0, ze), pt, ush, fc="white", ec=OUT, lw=0.8, zorder=3))                               # upstand (edge)
    axD.add_patch(Rectangle((pt, ze), FP_LIFT_NEAR_LEG_L, ush, fc="white", ec=OUT, lw=1.3, zorder=5))
    hx_, hz_ = FP_LIFT_NEAR_THUMB_YD, ze + FP_LIFT_THUMB_Z
    draw_circle(axD, hx_, hz_, 3.3, lw=1.0, color=OUT, zorder=6)
    axD.plot([hx_] * 2, [hz_, ze - FP_CORNER_SEAT_T - 6], **WIT)
    draw_dim_h(axD, pt, pt + FP_LIFT_NEAR_LEG_L, ze - FP_CORNER_SEAT_T - 18, f"{FP_LIFT_NEAR_LEG_L}mm", fs=4.8, font=FONT, above=False)
    draw_dim_h(axD, pt, hx_, ze - FP_CORNER_SEAT_T - 6, f"{fmt_mm(hx_ - pt)}", fs=4.6, font=FONT, above=False)
    draw_dim_v(axD, -8, ze, ze + ush, fmt_mm(ush), fs=4.8, font=FONT, right=True)
    draw_dim_v(axD, hx_ + 14, ze, hz_, f"{FP_LIFT_THUMB_Z}mm", fs=4.6, font=FONT)
    axD.plot([hx_, hx_ + 14], [hz_] * 2, **WIT)
    axD.text(proj + 22, ze + 4, f"weld: bottom (outer side only, {FP_SIDE_WELD_GAP}mm left\nout under the knob) + the upstand edge", fontsize=4.6, color=DIM, ha="right", **FONT)
    axD.text(xD_r, ze + ush + 28, "side plate, from the cargo-door side", fontsize=5.4, fontweight="bold", color=OUT, ha="right", **FONT)
    draw_dim_h(axD, 0, FP_LIFT_NEAR_PIN_YD[0], -sw / 2 - 8, f"{FP_LIFT_NEAR_PIN_YD[0]}mm", fs=4.8, font=FONT, above=False)
    draw_dim_h(axD, FP_LIFT_NEAR_PIN_YD[0], FP_LIFT_NEAR_PIN_YD[1], -sw / 2 - 8, f"{FP_LIFT_NEAR_PIN_YD[1] - FP_LIFT_NEAR_PIN_YD[0]}mm", fs=4.8, font=FONT, above=False)
    draw_dim_v(axD, -16, lo - FP_LIFT_NEAR_LEG_T, lo, fmt_in(FP_LIFT_NEAR_LEG_T), fs=4.6, font=FONT, right=True)
    draw_dim_v(axD, -26, lo, 0, f"{fmt_mm(-lo)}", fs=4.6, font=FONT, right=True)
    draw_dim_v(axD, proj + 8, 0, 9, "9mm", fs=4.8, font=FONT)
    draw_dim_v(axD, proj + 22, -sw / 2 - FP_SADDLE_LEDGE, sw / 2, f"{sw + FP_SADDLE_LEDGE}mm", fs=5.0, font=FONT)
    draw_dim_h(axD, 0, pt, sw / 2 + 6, fmt_in(pt), fs=4.6, font=FONT)
    draw_dim_h(axD, 0, proj, sw / 2 + 16, f"{proj}mm", fs=5.0, font=FONT)
    draw_dim_v(axD, proj + 8, ze - FP_CORNER_SEAT_T, ze, fmt_in(FP_CORNER_SEAT_T), fs=4.6, font=FONT)
    leader(axD, FP_LIFT_NEAR_PIN_YD[1] + 3, 12, proj + 20, sw / 2 + 8, f"2× {fmt_dia(FP_LIFT_PIN_D)} H7 THRU\n(dowels {fmt_dia(FP_LIFT_PIN_D)}×{FP_LIFT_NEAR_PIN_L}, pressed)", ha="right", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
    leader(axD, pt + FP_LIFT_NEAR_LEG_L * 0.6, ze + ush * 0.35, xD_l, ze + ush * 0.85, f"SIDE PLATE — A36, {fmt_in(FP_LIFT_NEAR_LEG_T)},\n{FP_LIFT_NEAR_LEG_L}mm × {fmt_mm(ush)}, top\nlevel with the upstand;\nat the cargo-door edge;\ninner face flush with the\nrail web (plan above).\nØ6.6 = M6 thumb screw.", ha="left", fs=4.8, color=OUT, font=FONT, bbox=LBL_BG)
    axD.text(xD_l, sw / 2 + 30, "D — LEFT SEAT (BL/TL near), seat PLAN", fontsize=7.0, fontweight="bold", color=OUT, ha="left", **FONT)

    # ── notes ──────────────────────────────────────────────────────────────────
    ax_n = fig.add_axes([0.06, 0.085, 0.90, 0.22]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, [
        "WALL-SEAT SADDLE (ICP-11) — 4 OFF (TR-near + TR-far right seats, View B holes; BL-near + TL-near left drop-in seats, View D):",
        "GENERAL TOL: linear ±1.0mm; hole position ±0.5mm; welds per AWS D1.1, 5mm fillet all round UNO.",
        f"1. A36 MILD STEEL, cut: back-plate {fmt_num(pw)}×{fmt_num(bph)}mm × {fmt_in(pt)} · exterior plate {fmt_num(pw)}×{fmt_num(exh)}mm × {fmt_in(pt)} · seat {sw}×{proj}mm × {fmt_in(st)} · "
        f"upstand {sw}×{ush}mm × {fmt_in(pt)} · gusset {proj}×{gh}mm × {fmt_in(pt)} (right triangle) · LEFT seats: seat and upstand {sw + FP_SADDLE_LEDGE}mm wide (+{FP_SADDLE_LEDGE}mm, cargo-door side) + side plate {FP_LIFT_NEAR_LEG_L}×{fmt_mm(ush)} × {fmt_in(FP_LIFT_NEAR_LEG_T)}.",
        "2. Weld seat, upstand and gusset to the back-plate (owner); LEFT seats: weld the side plate along its bottom to the seat (outer side only — the inner face stays flush for the rail web) and up its vertical edge to the upstand. Drill the 4× Ø13.5 through the back-plate and the exterior plate "
        "TOGETHER (clamped) so the pattern matches; zinc-rich prime after welding.",
        f"3. Installed with 4× M{FP_CORNER_SEAT_BOLT_D}×75 + crush sleeves through the wall, heads outside on the exterior plate (Sheet E7), plate tops level. The two LEFT saddles sit behind the folded cargo door: 4× M12×70 countersunk (91263A945) each, Ø24 × 90° countersinks in the exterior plate, heads flush. The plates and bolts stop {fmt_mm(FP_JOINT_TOP_H)} above the seat, so the three TOP saddles pass under the container's top side rail (Sheet E8 — measure it first). "
        "RIGHT seats: the rail sits on the seat, end against the upstand, and 2× M8×12 A4 flat-head screw it DOWN into the seat's tapped holes. "
        f"LEFT seats (View D): no tapped holes — 2× {fmt_dia(FP_LIFT_PIN_D)}×{FP_LIFT_NEAR_PIN_L} dowels pressed up through the seat locate the removable, and the "
        "M6 thumb screw (96016A501) through the welded side plate into the tapped rail web holds it down — no tools.",
    ], 20, 98, 4.6, fs=6.2, title_fs=6.8, color=DIM, width=60, wrap=150, font=FONT)

    ax_tb = fig.add_axes([0.06, 0.012, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET F9 OF F12", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Wall-seat saddle (ICP-11, ×4, A36) — weldment front + side, exterior plate, left drop-in seat variant, cut list",
                scale_note="A/B/C (mm)",
                doc_id="TBS-FM01 · Film Plane Mechanism",
                height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/film-plane-f9.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/film-plane-f9.png")

# ═══════════════════════════════════════════════════════════════════════════════
# FABRICATION PACK — parts that had no drawing. Dimensions come from the 3D builder (corner_slide_parts /
# corner) so the pack cannot drift from the model. Monochrome blueprints, every feature dimensioned.
# ═══════════════════════════════════════════════════════════════════════════════
WIT = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)


def _fab_corner():
    fpm = _fpm()
    return fpm, fpm.corner_slide_parts(fpm.X_L, fpm.FCX_L, fpm.PZ1, +1, False, fpm.FP_Y_PARK, fpm.PZ_HB_TOP)


def _fab_sheet(sheet_id, fname, subtitle, views, notes):
    """views: [(rect, xlim, ylim, title, draw_fn(ax))]; notes: list for draw_notes."""
    reset_label_registry()
    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor(BG)
    for rect, xl, yl, title, fn in views:
        ax = fig.add_axes(rect); ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(*xl); ax.set_ylim(*yl)
        fn(ax)
        ax.set_title(title, fontsize=7.4, fontweight="bold", color=OUT, loc="left", **FONT)
    ax_n = fig.add_axes([0.05, 0.075, 0.90, 0.22]); ax_n.set_xlim(0, 100); ax_n.set_ylim(0, 100); ax_n.axis("off")
    draw_notes(ax_n, notes, 5, 97, spacing=4.6, fs=6.6, title_fs=7.2, color=DIM, title_color=ANNO, font=FONT, width=90, wrap=170)
    ax_tb = fig.add_axes([0.05, 0.008, 0.90, 0.052]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET {sheet_id} OF F12", drawing_title="MOVEABLE FILM PLANE — FABRICATION PACK",
                subtitle=subtitle, scale_note="TO SCALE — mm", doc_id="TBS-FM01 · Film Plane Mechanism", height=0.75)
    fig.savefig(f"{DIAGRAMS_DIR}/{fname}", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"  → {DIAGRAMS_DIR}/{fname}")


def _outline(ax, pts, lw=1.6):
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec=OUT, lw=lw, zorder=3))


def _hole(ax, x, y, r, label=None, csk=False):
    draw_circle(ax, x, y, r, lw=1.0, color=OUT, zorder=6)
    if csk:
        draw_circle(ax, x, y, r * 1.9, lw=0.6, color=OUT, zorder=6)

def sheet_f10():
    """Left-rail lift-out hardware + far-left fixing: 304 L bracket (thumb screw up through the bottom leg), far flange, exterior plate."""
    fpm = _fpm()
    CW, CD = fpm.CW_BOT, fpm.CD_BOT
    fl_w, fl_h, fl_t = FP_FAR_FLANGE_X[1] - FP_FAR_FLANGE_X[0], FP_FAR_FLANGE_H, FP_RAIL_END_FLANGE_T
    ext_t, gus_t = FP_FAR_EXT_T, FP_CORNER_SEAT_PLATE_T
    xc = -FP_FAR_FLANGE_X[0]                                 # rail centreline, from the flange's cargo-door edge
    bx = [d + xc for d in FP_FAR_BOLT_X]
    bz = (fl_h - FP_JOINT_BOLT_EDGE - FP_FAR_BOLT_DZ, fl_h - FP_JOINT_BOLT_EDGE)
    seat_z = fl_h - FP_JOINT_TOP_H                           # seat top = the rail's bottom face
    lt = FP_LIFT_L_T
    LL = FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0]                    # L length
    c0 = -FP_LIFT_L_YD[0]                                    # the cut, from the L's removable-side end
    hw = FP_LIFT_L_W                                         # horizontal leg, trimmed just short of the rail lip
    scr_w = CW / 2 + lt                                      # M6 screw line = the flange centerline; y = 0 is the vertical leg's outer
                                                             # face, holes are located from its INNER face (y = lt, against the rail web)
    scrs = [c0 + y for y in FP_BRIDGE_SCREW_YD_BOT]
    thumb, thumb_w = c0 + FP_LIFT_THUMB_YD, scr_w + FP_LIFT_FAR_THUMB_X   # vertical thumb screw, through the bottom leg
    lbl_offset=6

    def lplan(ax):                                           # horizontal leg, seen from above (Yd runs right → left, cargo-door edge at the bottom)
        _outline(ax, [(0, 0), (LL, 0), (LL, hw), (0, hw)])
        ax.plot([0, LL], [lt] * 2, color=OUT, lw=0.9, zorder=5)                                 # vertical leg (its top edge band)
        ax.plot([c0] * 2, [-4, hw + 4], color=DIM, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4)
        ax.text(c0 + 2, hw + 4, "CUT", fontsize=4.8, color=DIM, va="bottom", ha="right", **FONT)
        for x in scrs:
            _hole(ax, x, scr_w, 2.5)
            draw_circle(ax, x, scr_w, 3, lw=0.5, color=OUT, zorder=5)
            ax.plot([x, x], [scr_w, -14], **WIT)
        draw_dim_h(ax, 0, LL, -26, f"{LL}mm", fs=5.6, font=FONT, above=False)
        draw_dim_h(ax, 0, scrs[0], -14, fmt_mm(scrs[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, scrs[0], scrs[1], -14, fmt_mm(scrs[1] - scrs[0]), fs=5.0, font=FONT, above=False)
        draw_dim_v(ax, LL + 8, 0, hw, fmt_mm(hw), fs=5.0, font=FONT)
        ax.plot([-40, 0], [lt, lt], **WIT)                    # datum: the vertical leg's inner face
        draw_dim_v(ax, -10, lt, scr_w, fmt_mm(scr_w - lt), fs=5.0, font=FONT, right=True)
        _hole(ax, thumb, thumb_w, 3.3)
        ax.plot([thumb] * 2, [thumb_w, hw + 10], **WIT); ax.plot([thumb, -24], [thumb_w] * 2, **WIT)
        draw_dim_h(ax, 0, thumb, hw + 10, fmt_mm(thumb), fs=5.0, font=FONT)
        draw_dim_v(ax, -24, lt, thumb_w, fmt_mm(thumb_w - lt), fs=5.0, font=FONT, right=True)
        leader(ax, thumb + 3, thumb_w + 3, thumb + 10, hw + 26, f"Ø6.6 — M6 thumb screw up into the rail's tapped\nbottom flange (hole edge {fmt_mm(hw - thumb_w - 3.3)} off the free edge)", ha="right", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, scrs[1] + 3, scr_w - 3, LL + 14, -18, "2× M6×1 tapped THRU (flat-heads\ndown from the stub)", ha="right", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    def lfront(ax):                                          # vertical leg, seen from the cargo-door side (Yd right → left, as View A)
        _outline(ax, [(0, 0), (LL, 0), (LL, FP_LIFT_L_UP), (0, FP_LIFT_L_UP)])
        ax.plot([0, LL], [lt] * 2, color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)             # horizontal leg behind
        draw_dim_h(ax, 0, LL, -10, fmt_mm(LL), fs=5.6, font=FONT, above=False)
        draw_dim_v(ax, LL + 8, 0, FP_LIFT_L_UP, f"{fmt_mm(FP_LIFT_L_UP)} (trimmed)", fs=5.0, font=FONT)
        ax.text(LL / 2, 28, "no holes — it locates the rail web", fontsize=5.0, color=DIM, ha="center", **FONT)

    def lend(ax):                                            # end profile, the rail phantom seated in it
        _outline(ax, [(0, 0), (hw, 0), (hw, lt), (lt, lt), (lt, FP_LIFT_L_UP), (0, FP_LIFT_L_UP)])
        ax.add_patch(Rectangle((lt, lt), CW, CD, fc="none", ec=DIM, lw=0.6, ls=(0, (5, 2)), zorder=3))   # rail (phantom)
        draw_dim_h(ax, 0, hw, -10, fmt_mm(hw), fs=5.0, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, FP_LIFT_L_UP, fmt_mm(FP_LIFT_L_UP), fs=5.0, font=FONT)
        draw_dim_h(ax, 0, lt, FP_LIFT_L_UP + 6, "", fs=4.6, font=FONT)
        ax.text(lt / 2, FP_LIFT_L_UP + 10, fmt_stock(lt), fontsize=4.6, color=DIM, ha="center", va="bottom", **FONT)
        ax.text(lt + 3, lt + CD + 3, "rail (phantom)", fontsize=4.6, color=DIM, **FONT)
        for dx in (-3.3, 3.3):                               # thumb-screw hole through the bottom leg (hidden)
            ax.plot([thumb_w + dx] * 2, [0, lt], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
        ax.plot([thumb_w] * 2, [-6, lt + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=5)

    def flange(ax):                                          # far flange + exterior plate share the outline + bolt pattern; seat + gusset on the flange only
        st, sw, gt = FP_CORNER_SEAT_T, FP_STUB_SEAT_W, FP_CORNER_SEAT_PLATE_T
        _outline(ax, [(0, 0), (fl_w, 0), (fl_w, fl_h), (0, fl_h)])
        ax.add_patch(Rectangle((xc - sw / 2, seat_z - st), sw, st, fc="white", ec=OUT, lw=1.0, zorder=4))
        ax.add_patch(Rectangle((xc - gt / 2, 0), gt, FP_STUB_GUSSET_H, fc="white", ec=OUT, lw=1.0, zorder=4))
        ax.plot([xc] * 2, [-6, fl_h + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=5)
        for x in bx:
            for z in bz:
                _hole(ax, x, z, 6.75)
                ax.plot([x, x], [z, -14], **WIT); ax.plot([x, -14], [z, z], **WIT)
        draw_dim_h(ax, 0, fl_w, -40, fmt_mm(fl_w), fs=5.8, font=FONT, above=False)
        draw_dim_h(ax, 0, bx[0], -14, fmt_mm(bx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, bx[0], bx[1], -14, fmt_mm(bx[1] - bx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, 0, xc, -27, fmt_mm(xc), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, xc - sw / 2, xc + sw / 2, seat_z + 5, fmt_mm(sw), fs=4.8, font=FONT)
        draw_dim_v(ax, -28, 0, fl_h, fmt_mm(fl_h), fs=5.8, font=FONT)
        draw_dim_v(ax, -14, 0, bz[0], fmt_mm(bz[0]), fs=5.0, font=FONT)
        draw_dim_v(ax, -14, bz[0], bz[1], fmt_mm(bz[1] - bz[0]), fs=5.0, font=FONT)
        draw_dim_v(ax, fl_w + 8, seat_z, fl_h, fmt_mm(FP_JOINT_TOP_H), fs=5.0, font=FONT, right=True)
        ax.plot([xc + sw / 2, fl_w + 8], [seat_z] * 2, **WIT)
        leader(ax, bx[1] + 5, bz[1] + 5, fl_w - 10, fl_h + 14, "4× Ø13.5 (flange) · tapped M12 THRU (exterior plate)", ha="right", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        ax.text(xc + sw / 2 + 3, seat_z - st / 2, "seat", fontsize=4.8, color=DIM, va="center", **FONT)
        ax.text(0, -56, f"FAR FLANGE {fmt_in(fl_t)} with seat + gusset · EXTERIOR PLATE {fmt_in(ext_t)}: same outline + hole centers, tapped M12, no seat", fontsize=5.0, color=DIM, **FONT)

    def fside(ax):                                           # flange weldment, side: Yd to the left of the flange, as Sheet E8 View B
        st, sl, gh = FP_CORNER_SEAT_T, FP_STUB_SEAT_L, FP_STUB_GUSSET_H
        _outline(ax, [(0, 0), (fl_t, 0), (fl_t, fl_h), (0, fl_h)])
        _outline(ax, [(-sl, seat_z - st), (0, seat_z - st), (0, seat_z), (-sl, seat_z)])
        _outline(ax, [(0, 0), (0, gh), (-sl, gh)])
        for d in FP_BR_SEAT_SCREW_YD:
            for e in (-3.4, 3.4):
                ax.plot([-d + e] * 2, [seat_z - st, seat_z], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=6)
        k = FP_RAIL_COPE_YD - fl_t                           # the coped TL rail end (phantom)
        ax.plot([-sl - 8, 0], [seat_z + CD] * 2, color="white", lw=0.1)
        ax.plot([-sl - 8, -k, -k, 0], [seat_z + CD, seat_z + CD, fl_h, fl_h], color=DIM, lw=0.6, ls=(0, (5, 2)), zorder=3)
        ax.text(-sl - 8, seat_z + CD + 3, f"stub (phantom);\nTL coped {fmt_mm(FP_RAIL_COPE_D)} × {fmt_mm(k)}", fontsize=4.6, color=DIM, **FONT)
        d0, d1 = FP_BR_SEAT_SCREW_YD
        draw_dim_h(ax, -d0, 0, seat_z + 6, fmt_mm(d0), fs=4.6, font=FONT)
        draw_dim_h(ax, -d1, -d0, seat_z + 6, fmt_mm(d1 - d0), fs=4.6, font=FONT)
        draw_dim_h(ax, -sl, 0, -14, fmt_mm(sl), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, 0, fl_t, fl_h + 6, fmt_in(fl_t), fs=4.8, font=FONT)
        draw_dim_v(ax, -sl - 8, seat_z - st, seat_z, fmt_in(st), fs=4.6, font=FONT)
        draw_dim_v(ax, fl_t + 8, 0, gh, fmt_mm(gh), fs=4.8, font=FONT, right=True)
        ax.text(-sl - 8, -34, "2× M8 tapped THRU the seat · gusset "
                f"{fmt_in(FP_CORNER_SEAT_PLATE_T)}", fontsize=4.8, color=DIM, **FONT)

    notes = [
        "LEFT-RAIL LIFT-OUT HARDWARE + FAR-LEFT FIXING — per left rail (BL + TL = 2 sets) · 304 / A36 as noted:",
        f"1. L BRACKET (304/304L angle 2×2×¼in, McMaster 8993K69, {LL}mm; horizontal leg trimmed to {fmt_mm(hw)}, just short of the rail lip, vertical leg trimmed to {fmt_mm(FP_LIFT_L_UP)} so it passes 16mm under the transport-swung bay-wall beam; holes located from the vertical leg's INNER face): screwed under the STUB — 2× M6×{FP_BRIDGE_SCREW_L} flat-head "
        f"DOWN from inside the stub (countersunk flush on the roller track, F2) into M6 taps through the leg (tips {fmt_mm(FP_BRIDGE_SCREW_TAIL)} below it), Loctite 243. Its horizontal leg laps "
        f"{c0}mm under the REMOVABLE and carries its end; its vertical leg stands against the web's cargo-door face.",
        f"2. NO FAR DOWEL: the L carries the far end and the thumb screw (note 3) secures it. The section is located at its NEAR end by 2× dowels (McMaster 91595A558, "
        f"{fmt_dia(FP_LIFT_PIN_D)} +0.006/+0.015 × {FP_LIFT_NEAR_PIN_L}, 18-8) pressed through the saddle seat (F9 View D) into {fmt_dia(FP_LIFT_PIN_D + 0.2)} holes in the removable's bottom flange (F2 Detail N).",
        f"3. THUMB SCREW (McMaster 96016A501): plastic knob {fmt_dia(FP_LIFT_THUMB_HEAD_D)} × {fmt_mm(FP_LIFT_THUMB_HEAD_H)}, M6 × {FP_LIFT_THUMB_L} — up through the bottom leg's Ø6.6 (View A; you can see the rail's tapped hole "
        f"line up before you start it) into an M6×1 tap in the removable's {fmt_mm(FP_RAIL_WALL_T)} bottom flange (F2 Detail F); its tip stops {fmt_mm(FP_RAIL_WALL_T - (FP_LIFT_THUMB_L - FP_LIFT_L_T))} under the roller "
        "track. It is the only far fixing. The near end uses the same screw through the seat's side plate (F9 View D). Hand-tight — no tools.",
        f"4. FAR FLANGE (A36, {fmt_in(fl_t)}, 2 OFF) + EXTERIOR PLATE (A36, {fmt_in(ext_t)}, 2 OFF): same outline + 4× M12 pattern: Ø13.5 in the flange, tapped M12×1.75 THRU in the exterior plate (tap drill Ø10.2; drill the pair clamped at Ø10.2, then open the flange). M12×55 from inside, {FP_FAR_BOLT_TORQUE} N·m, no nuts. TL and BL are identical; the top edges stop {fmt_mm(FP_JOINT_TOP_H)} above the rail's bottom face, under the container's top side rail (E8).",
        f"5. STUB SEAT (A36, {FP_STUB_SEAT_L}×{FP_STUB_SEAT_W}mm × {fmt_in(FP_CORNER_SEAT_T)}) + GUSSET ({FP_STUB_SEAT_L}×{fmt_num(FP_STUB_GUSSET_H)}mm × {fmt_in(gus_t)} triangle), welded square to the flange: 5mm fillet under the seat, at its two ends and down both sides of the gusset — none on the seat's top face, where the rail sits. "
        f"The stub's end is screwed down with 2× M8×12 flat-head (as every seated rail end). AWS D1.1; zinc-rich prime. L bracket: 304, break edges, no finish.",
    ]
    _fab_sheet("F10", "film-plane-f10.png", "Left-rail lift-out hardware + far-left fixing — 304 L bracket (thumb screw), far flange with stub seat, exterior plate",
               [([0.03, 0.62, 0.42, 0.31], (LL + 60, -50), (-52, hw + 40), "A — L BRACKET, horizontal leg (plan)", lplan),
                ([0.03, 0.34, 0.33, 0.25], (LL + 40, -30), (-40, FP_ANGLE_LEG + 24), "B — L BRACKET, vertical leg (cargo-door side)", lfront),
                ([0.37, 0.34, 0.12, 0.25], (-24, hw + 22), (-20, CD + 24), "C — END", lend),
                ([0.50, 0.62, 0.46, 0.31], (-45, fl_w + 60), (-62, fl_h + 24), "D — FAR FLANGE / EXTERIOR PLATE (from inside the container)", flange),
                ([0.56, 0.34, 0.30, 0.25], (-FP_STUB_SEAT_L - 30, fl_t + 40), (-40, fl_h + 40), "E — FAR FLANGE, side", fside)], notes)


def sheet_f11():
    """BR combined corner plate (×2, near + far wall): the BR rail AND the walkway right beam share it. Values are the
    walkway model's fp_combined_corner_plate(), relative to the plate's inboard-bottom corner; Z hangs off the walkway
    arm TOP (RWK_ARM_TOP) so the plate's own dimensions are whole."""
    pw = FP_CORNER_SEAT_PLATE_W
    W = FP_BR_PLATE_W                                         # widened plate: rail seat + walkway beam
    x_in = RAIL_X_R + pw / 2 - W                              # plate inboard edge
    rail_bot, rail_top = FP_RAIL_ZC_BOT - FP_RAIL_WEB / 2, FP_RAIL_ZC_BOT + FP_RAIL_WEB / 2
    z0 = RWK_ARM_TOP - FP_BR_PLATE_ARM_DROP
    H = rail_top + 5 - z0
    hx, hz = (20, W - 20), (RWK_ARM_TOP - FP_BR_PLATE_BOLT_DROP - z0, rail_top - 15 - z0)
    up_x = RWK_X_R - x_in                                     # upstand inner face = the walkway beam's outboard face
    cw = up_x + RWK_UPSTAND_T                                 # beam seat + upstand: ONE L cleat, 55mm deep, bottoms aligned
    ctop = RWK_ARM_TOP - z0                                   # upstand top = walkway arm top
    seat_t, cleat_d = FP_BR_BEAM_SEAT_T, 55
    sz0 = ctop - RWK_AH - seat_t                              # seat underside: the beam (1in deep) sits on the seat
    utop = sz0 + seat_t + FP_BR_CLEAT_UP_H                    # upstand top — whole-mm cleat, just under the beam top
    cleat = [(0, sz0), (cw, sz0), (cw, utop), (up_x, utop), (up_x, sz0 + seat_t), (0, sz0 + seat_t)]
    rseat = (FP_RAIL_LINE_X_R - FP_BR_SEAT_DX[0] - x_in, rail_bot - FP_BR_RAIL_SEAT_T - z0, FP_BR_SEAT_W, FP_BR_RAIL_SEAT_T, 55)

    def front(ax):
        _outline(ax, [(0, 0), (W, 0), (W, H), (0, H)])
        ax.add_patch(Polygon(cleat, closed=True, fc="white", ec=OUT, lw=1.0, zorder=4))
        x, z, w, h, _ = rseat
        ax.add_patch(Rectangle((x, z), w, h, fc="white", ec=OUT, lw=1.0, zorder=4))
        draw_dim_h(ax, 0, cw, sz0 - 4, fmt_mm(cw), fs=4.8, font=FONT, above=False)
        ax.add_patch(Rectangle((0, sz0 + seat_t), up_x, RWK_AH, fc="none", ec=DIM, lw=0.6, ls=(0, (5, 2)), zorder=3))   # walkway beam end (phantom)
        draw_dim_v(ax, cw + 6, sz0 + seat_t, utop, fmt_mm(FP_BR_CLEAT_UP_H), fs=4.8, font=FONT, right=True)
        lock_z = sz0 + seat_t + RWK_AH / 2                    # WF7 hole through the upstand (hidden), spot-face on the beam side
        for e in (-RWK_LOCK_CLR_D / 2, RWK_LOCK_CLR_D / 2):
            ax.plot([up_x, cw], [lock_z + e] * 2, color=OUT, lw=0.5, ls=(0, (2, 1.5)), zorder=6)
        draw_dim_v(ax, cw + 22, sz0 + seat_t, ctop, f"beam {fmt_stock(RWK_AH)}", fs=4.6, font=FONT, right=True)
        ax.plot([up_x, cw + 22], [ctop, ctop], **WIT)
        for x in hx:
            for z in hz:
                _hole(ax, x, z, 6.75)
                ax.plot([x, x], [z, -14], **WIT); ax.plot([x, W + 14], [z, z], **WIT)
        draw_dim_h(ax, 0, W, -30, fmt_mm(W), fs=5.6, font=FONT, above=False)
        draw_dim_h(ax, 0, hx[0], -14, fmt_mm(hx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, hx[0], hx[1], -14, fmt_mm(hx[1] - hx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, 0, rseat[0], H + 10, fmt_mm(rseat[0]), fs=5.0, font=FONT)
        draw_dim_v(ax, -30, 0, H, fmt_mm(H), fs=5.6, font=FONT)
        draw_dim_v(ax, -14, 0, ctop, f"{fmt_mm(ctop)} (arm top)", fs=5.0, font=FONT)
        draw_dim_v(ax, W + 14, 0, hz[0], fmt_mm(hz[0]), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, W + 14, hz[0], hz[1], fmt_mm(hz[1] - hz[0]), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, W + 34, 0, rseat[1], fmt_mm(rseat[1]), fs=5.0, font=FONT, right=True)
        leader(ax, up_x + 4, ctop - 4, up_x, sz0 + 70, f"walkway beam SEAT + UPSTAND —\none L cleat ({fmt_in(seat_t)} seat, {fmt_in(RWK_UPSTAND_T)} × {FP_BR_CLEAT_UP_H}mm\nupstand, {cleat_d}mm deep); the beam\n(dashed) sits on the seat, locked by\none M6 screw through the upstand", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, rseat[0] + 50, rseat[1] + 6, W + 20, H * 0.8, "BR RAIL SEAT", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, rseat[0] + 30, rseat[1] + 12, W * 0.5, H + 12, "BR rail sits on the seat, end butting the plate;\n2× M8 flat-head down into the seat (Sheet F2)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, hx[1] + 5, hz[0] + 5, W + 10, hz[0] + 30, "4× Ø13.5 (M12)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    def side(ax):
        _outline(ax, [(0, 0), (10, 0), (10, H), (0, H)])
        ax.add_patch(Rectangle((10, rseat[1]), rseat[4], rseat[3], fc="white", ec=OUT, lw=1.0, zorder=4))
        ax.add_patch(Rectangle((10, sz0), cleat_d, utop - sz0, fc="white", ec=OUT, lw=1.0, zorder=4))
        ax.add_patch(Rectangle((10, sz0 + seat_t), cleat_d + 14, RWK_AH, fc="none", ec=DIM, lw=0.6, ls=(0, (5, 2)), zorder=5))   # walkway beam (phantom)
        ax.plot([10, 10 + cleat_d], [sz0 + seat_t, sz0 + seat_t], color=OUT, lw=0.6, ls=(0, (3, 2)), zorder=5)   # seat / upstand (hidden edge)
        lock_z = sz0 + seat_t + RWK_AH / 2                    # WF7: Ø6.6 through the upstand + the spot-face for the rivet-nut flange
        _hole(ax, RWK_LOCK_YD_PLATE, lock_z, RWK_LOCK_CLR_D / 2)
        ax.add_patch(Circle((RWK_LOCK_YD_PLATE, lock_z), RWK_LOCK_SPOT_D / 2, fc="none", ec=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=6))
        dim_z = sz0 - 14
        ax.plot([RWK_LOCK_YD_PLATE] * 2, [lock_z, dim_z], **WIT)
        draw_dim_h(ax, 0, RWK_LOCK_YD_PLATE, dim_z, fmt_mm(RWK_LOCK_YD_PLATE), fs=4.6, font=FONT, above=False)
        draw_dim_h(ax, 0, 10, H + 8, fmt_in(WALKWAY_WIDE_BRACKET_T), fs=5.0, font=FONT)
        draw_dim_h(ax, 10, 10 + rseat[4], rseat[1] + 22, fmt_mm(rseat[4]), fs=5.0, font=FONT)
        draw_dim_h(ax, 10, 10 + cleat_d, ctop + 8, fmt_mm(cleat_d), fs=5.0, font=FONT)
        draw_dim_v(ax, 75, sz0, utop, fmt_mm(utop - sz0), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, 90, sz0 + seat_t, ctop, fmt_stock(RWK_AH), fs=4.6, font=FONT, right=True)
        ax.plot([10 + cleat_d + 14, 90], [sz0 + seat_t] * 2, **WIT)
        draw_dim_v(ax, 75, rseat[1], rseat[1] + rseat[3], fmt_stock(rseat[3]), fs=5.0, font=FONT, right=True)
        for y in FP_BR_SEAT_SCREW_YD:                      # 2× M8 tapped THRU the rail seat (hidden), Yd from the plate face
            for dx in (-3.4, 3.4):
                ax.plot([10 + y + dx] * 2, [rseat[1], rseat[1] + rseat[3]], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=6)
        draw_dim_h(ax, 10, 10 + FP_BR_SEAT_SCREW_YD[0], rseat[1] - 8, f"{FP_BR_SEAT_SCREW_YD[0]}mm", fs=4.6, font=FONT, above=False)
        draw_dim_h(ax, 10 + FP_BR_SEAT_SCREW_YD[0], 10 + FP_BR_SEAT_SCREW_YD[1], rseat[1] - 8, f"{FP_BR_SEAT_SCREW_YD[1] - FP_BR_SEAT_SCREW_YD[0]}mm", fs=4.6, font=FONT, above=False)
        ax.text(12, rseat[1] - 26, "2× M8 tapped THRU\nthe rail seat", fontsize=4.8, color=OUT, **FONT)
        ax.plot([10 + cleat_d + 14, 108], [ctop, ctop], **WIT); ax.plot([10 + rseat[4], 120], [rseat[1], rseat[1]], **WIT)
        draw_dim_v(ax, 108, 0, ctop, f"{fmt_mm(ctop)} (arm top)", fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, 120, 0, rseat[1], fmt_mm(rseat[1]), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, 132, 0, H, fmt_mm(H), fs=5.4, font=FONT, right=True)

    def ext(ax):
        _outline(ax, [(0, 0), (W, 0), (W, H), (0, H)])
        for x in hx:
            for z in hz:
                _hole(ax, x, z, 6.75)
                ax.plot([x, x], [z, -12], **WIT); ax.plot([x, W + 12], [z, z], **WIT)
        draw_dim_h(ax, 0, hx[0], -12, fmt_mm(hx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, hx[0], hx[1], -12, fmt_mm(hx[1] - hx[0]), fs=5.0, font=FONT, above=False)
        draw_dim_h(ax, 0, W, -28, fmt_mm(W), fs=5.4, font=FONT, above=False)
        draw_dim_v(ax, W + 12, 0, hz[0], fmt_mm(hz[0]), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, W + 12, hz[0], hz[1], fmt_mm(hz[1] - hz[0]), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, -16, 0, H, fmt_mm(H), fs=5.4, font=FONT)
        leader(ax, hx[0] + 5, hz[1] - 5, W * 0.3, hz[1] - 40, "4× Ø13.5 (M12) — drilled with\nthe plate (View A)", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    notes = [
        "BR COMBINED CORNER PLATE — 2 OFF (near + far wall, X = RAIL_X_R) · A36 · shared by the BR film rail and the walkway right beam:",
        f"1. PLATE {fmt_num(W)}×{fmt_num(H)}mm × {fmt_in(WALKWAY_WIDE_BRACKET_T)} + EXTERIOR PLATE (same outline + holes) — 4× Ø13.5 for M12 through the wall, drilled TOGETHER.",
        f"2. Welded to the plate's inboard face ({FP_BR_SEAT_FILLET}mm fillet under each seat and up its open ends, the full height of the upstand; none on top; under the walkway beam's seat it stops for {FP_BR_SEAT_WELD_GAP}mm above the lower bolt's washer — WW9): walkway beam SEAT + UPSTAND as ONE L cleat {cleat_d}mm deep — seat {fmt_num(cw)}mm × {fmt_in(seat_t)}, "
        f"upstand {fmt_in(RWK_UPSTAND_T)} × {fmt_mm(FP_BR_CLEAT_UP_H)} standing on the seat, bottoms aligned; weld it with the seat top one beam depth — {fmt_stock(RWK_AH)} — under the walkway arm top "
        f"(the beam sits on the seat; 1× M6×{RWK_LOCK_SIDE_L} hex from outboard, through {fmt_dia(RWK_LOCK_CLR_D)} in the upstand into an M6 rivet nut in its side wall, locks it — hole on the beam's mid-depth, {fmt_dia(RWK_LOCK_SPOT_D)} × {fmt_mm(RWK_LOCK_SPOT_DEPTH)} spot-face on the beam side for the nut's flange), BR RAIL SEAT {rseat[2]}×{rseat[4]}×{rseat[3]}mm, 2× M8 tapped through on the rail's centerline, {FP_BR_SEAT_DX[0]}mm from the seat's inboard edge (View B); the carriage plate passes that edge, so don't set the seat further in.",
        "3. The BR rail has NO end flange: its end butts the plate face and 2× M8×12 A4 flat-head screw it DOWN through the bottom flange (countersunk flush, Sheet F2) into the seat.",
        "4. Walkway side of this plate: walkway Sheet 3 (WF3 bolts · WW9 welds). Zinc-rich prime after welding.",
    ]
    _fab_sheet("F11", "film-plane-f11.png", "BR combined corner plate — film rail + walkway right beam: plate, shelf, upstand, rail seat, exterior plate",
               [([0.05, 0.36, 0.50, 0.57], (-150, W + 170), (-45, H + 30), "A — FRONT  (inboard face, 1:2)", front),
                ([0.53, 0.36, 0.18, 0.57], (-10, 148), (-45, H + 30), "B — SIDE", side),
                ([0.74, 0.46, 0.22, 0.44], (-30, W + 40), (-40, H + 10), "C — EXTERIOR PLATE", ext)], notes)


def sheet_f12():
    """Corner clevis U — a 36mm ring of 2 × 2 × 0.18in 304 square tube (McMaster 89825K87) with one wall sawn off."""
    W, t, L = FP_CLEVIS_W, FP_CLEVIS_T, FP_CLEVIS_LEN
    gap = W - 2 * t
    hb = FP_CLEVIS_BOLT_H                         # bolt centre above the base underside (3D: _rod_end_parts ball centre)
    hole = 12.9                                   # ½in bolt clearance
    LH, ER = FP_CLEVIS_LEG_H, FP_CLEVIS_END_R     # legs cut down from the tube's 2in, end radiused about the hole

    def profile(ax):                              # the U, end view (X across, Y up from the gusset)
        _outline(ax, [(0, 0), (W, 0), (W, LH), (W - t, LH), (W - t, t), (t, t), (t, LH), (0, LH)])
        for x0 in (0, W - t):
            ax.add_patch(Rectangle((x0, LH), t, W - LH, fc="none", ec=DIM, lw=0.5, ls=(0, (3, 2)), zorder=3))   # cut off
            for dx in (0, t):
                ax.plot([x0 + dx] * 2, [hb - hole / 2, hb + hole / 2], color=OUT, lw=0.6, ls=(0, (2, 1.5)), zorder=5)
        ax.plot([-6, W + 6], [hb, hb], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=4)
        draw_dim_h(ax, 0, W, -10, fmt_stock(W), fs=5.4, font=FONT, above=False)
        draw_dim_h(ax, t, W - t, W + 8, f"{fmt_mm(gap)} inside (ref)", fs=5.0, font=FONT)
        draw_dim_v(ax, -10, 0, LH, fmt_mm(LH), fs=5.4, font=FONT)
        draw_dim_v(ax, W + 10, 0, hb, fmt_mm(hb), fs=5.0, font=FONT, right=True)
        draw_dim_h(ax, W - t, W, 4, fmt_mm(t), fs=4.6, font=FONT)
        ax.text(0, -26, "saw off the WELD-SEAM wall of the tube; break the cut edges", fontsize=5.0, color=DIM, **FONT)

    def leg(ax):                                  # a leg face (Y up × Z across), bolt hole
        _outline(ax, [(L / 2 + w, h) for h, w in clevis_leg_profile()])
        ax.add_patch(Rectangle((0, hb), L, W - hb, fc="none", ec=DIM, lw=0.5, ls=(0, (3, 2)), zorder=3))      # tube before cutting
        _hole(ax, L / 2, hb, hole / 2)
        ax.plot([L / 2, L / 2], [hb, -12], **WIT); ax.plot([L / 2, L + 12], [hb, hb], **WIT)
        draw_dim_h(ax, 0, L, -12, fmt_mm(L), fs=5.4, font=FONT, above=False)
        draw_dim_v(ax, L + 12, 0, hb, fmt_mm(hb), fs=5.0, font=FONT, right=True)
        draw_dim_v(ax, -10, 0, LH, fmt_mm(LH), fs=5.4, font=FONT)
        leader(ax, L / 2 - 4, hb + 5, -8, W + 14, f"{fmt_dia(hole)} THRU both legs —\ndrill in ONE pass (aligned)", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)
        leader(ax, L / 2 + ER * 0.6, hb + ER * 0.8, L + 6, W + 8, f"R{ER} about the hole centre,\nsides blended tangent", ha="left", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    def base(ax):                                 # base underside (X across × Z up), 2 countersunk screw holes
        _outline(ax, [(0, 0), (W, 0), (W, L), (0, L)])
        for dx in (-FP_CLEVIS_SCREW_X, FP_CLEVIS_SCREW_X):
            _hole(ax, W / 2 + dx, L / 2, 3.3)
            ax.plot([W / 2 + dx] * 2, [L / 2, -12], **WIT)
        ax.plot([W / 2] * 2, [-6, L + 6], color=DIM, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=4)
        draw_dim_h(ax, W / 2 - FP_CLEVIS_SCREW_X, W / 2 + FP_CLEVIS_SCREW_X, -12, f"{2 * FP_CLEVIS_SCREW_X}mm (±{FP_CLEVIS_SCREW_X}mm on CL)", fs=5.0, font=FONT, above=False)
        draw_dim_v(ax, -10, 0, L / 2, fmt_mm(L / 2), fs=5.0, font=FONT)
        draw_dim_v(ax, W + 10, 0, L, fmt_mm(L), fs=5.4, font=FONT, right=True)
        draw_dim_h(ax, 0, W, -26, fmt_stock(W), fs=5.4, font=FONT, above=False)
        leader(ax, W / 2 + FP_CLEVIS_SCREW_X , L / 2 + 3, W * 0.3, L + 10, "2× Ø6.6 — M6×25 flat-head from the image\nside (csk in the frame leg), nyloc inside the U", fs=5.0, color=OUT, font=FONT, bbox=LBL_BG)

    notes = [
        f"CORNER CLEVIS U — 4 OFF (one per corner) · 304/304L square tube {fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T)} (McMaster 89825K87):",
        f"1. Cut four {L}mm rings from the 1 ft tube; saw one wall off each (the WELD-SEAM wall) → a U: base {fmt_mm(t)}, inside {fmt_mm(gap)}; cut the legs down to {fmt_mm(LH)} from the base underside.",
        f"2. Drill {fmt_dia(hole)} through both legs in one pass, {fmt_mm(hb)} above the base underside, centred on the {L}mm length. Then radius each leg end R{ER} about the hole "
        f"(pin in the hole, sand round it) and blend the sides tangent — the leg tips clear the X-carriage hanger over the whole tilt × swing range. Drill 2× Ø6.6 in the base at ±{FP_CLEVIS_SCREW_X}mm on its centreline.",
        "3. Assembly: base on the corner gusset's back (Sheet F7), 2× M6×25 flat-head from the image side through the frame leg + gusset + base, M6 nyloc inside the U. "
        "Rod end 6960T25 + boot 2435N203 between the legs on a ½-13 × 2½in bolt (the TILT axis) with a 3/16in (4.8mm) spacer each side of the ball (cut from a ½in-long 0.508in-ID spacer), THIN nylon-insert locknut outside (clearance).",
        f"4. The inside gap ({fmt_mm(gap)}) clears the boot ({fmt_mm(FP_ROD_END_BOOT_W)}); the legs turn with the frame, the rod end rides the X carriage (Sheet E6).",
    ]
    _fab_sheet("F12", "film-plane-f12.png", f"Corner clevis U — {FP_CLEVIS_LEN}mm ring of {fmt_tube(FP_CLEVIS_W, FP_CLEVIS_W, FP_CLEVIS_T, mm=False)} 304 tube, one wall cut off, legs {fmt_mm(LH)} with an R{ER} end: bolt hole + base screws",
               [([0.05, 0.40, 0.34, 0.52], (-26, W + 30), (-30, W + 22), "A — U PROFILE (end view)", profile),
                ([0.40, 0.40, 0.30, 0.52], (-40, L + 70), (-22, W + 30), "B — LEG FACE", leg),
                ([0.70, 0.40, 0.28, 0.52], (-22, W + 48), (-36, L + 24), "C — BASE (underside)", base)], notes)


if __name__ == "__main__":
    print("Generating film plane mechanism drawings (rigid plane)...")
    sheet_e1()
    sheet_e3()
    sheet_e5()
    sheet_e7()
    sheet_e4()
    sheet_e9()
    muslin_magnet_layout()
    sheet_e2()
    sheet_e6()
    sheet_e8()
    sheet_f1()
    sheet_f2()
    sheet_f3()
    sheet_f4()
    sheet_f5()
    sheet_f6()
    sheet_f7()
    sheet_f8()
    sheet_f9()
    sheet_f10()
    sheet_f11()
    sheet_f12()
    print("Done.")
