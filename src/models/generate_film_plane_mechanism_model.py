#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the film-plane CORNER MECHANISM SketchUp model — COMBINED four-corner view.

Shows the WHOLE film plane with all FOUR corners + the pinhole, so tilt and swing read together:

    pinhole (far wall, Y=0) ← throw → film plane (4499 × ~2088, at depth Y=2262)
    four corners TL / TR / BL / BR, each a slide-and-clamp stack:
        DEPTH slide (Y)      — the drive: a top↔bottom depth diff = TILT, a left↔right diff = SWING
        VERTICAL slide (Z)   — absorbs the TILT foreshortening
        HORIZONTAL slide (X) — absorbs the SWING foreshortening
        U-JOINT (Belden SSNBUJ750x3/8KB) — tilt + swing, twist locked
    A light cone from the pinhole to the four corners shows the plane faces the pinhole.

No screws/handwheels — a pinhole's infinite DoF makes this scene control, not focus: push each
slide, cam-clamp to lock. Scenes: Overview (iso) · Tilt (side) · Swing (top) · Corner detail · Labeled.

REUSES generate_sketchup_model.py helpers. Open a NEW blank SketchUp doc before --send.

Usage:
    /usr/bin/python3 src/models/generate_film_plane_mechanism_model.py --save [--send]
"""
import argparse
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov
import generate_walkway_model as wm   # walkway builders (Phase 1)          # ruby helpers + component()
import tbs_draw as draw                          # shared drawing/material primitives
import generate_corridor_water_panel as cp    # IBC corridor deep-box frame + tote restraint (beams) — reused verbatim

TAGS = ["Corners", "Rails", "Corner Display", "Film Plane", "Pinhole", "Context", "Movement", "Shell", "Plane Tilt", "Plane Swing", "Plane Combo", "Labels"]

# Sketchfab identity — stamped on every --send (force_name) so the model never re-uploads blank.
# Values are the ones already carried in the live .skp's `sketchfab` attribute dict (stable UID).
SF_TITLE = "TBS-001 Articulated Film Plane Model"
SF_TAGS  = "sketchup"
SF_DESC  = ("The configuration the photosensitive film plane is flush against one of the 20ft "
            "long-side walls of the container. This has a view-camera-style moveable film plane — "
            "a mechanism with four independently actuated corners.")

C_CROSS = "#8A8A92"; C_PANEL = "#1F3B66"
ruby_box = draw.ruby_box
ruby_bolt = draw.ruby_bolt
ruby_tri = draw.ruby_tri
C_FILM = draw.C_FILM
C_VALVE = draw.C_VALVE
from tbs_constants import FP_FAR_EXT_T, FP_JOINT_TOP_H, FP_RAIL_COPE_D, FP_RAIL_COPE_YD, FP_SADDLE_RAIL_END, FP_JOINT_BOLT_EDGE, FP_SADDLE_BOLT_DX, FP_SADDLE_BOLT_DZ, FP_SADDLE_EXT_H, FP_FAR_FLANGE_X, FP_FAR_FLANGE_H, FP_FAR_BOLT_X, FP_FAR_BOLT_DZ, FP_STUB_SEAT_W, FP_STUB_SEAT_L, FP_STUB_GUSSET_H
from tbs_constants import FP_SADDLE_W, FP_SADDLE_LEDGE
from tbs_constants import behind_folded_door, FP_BRIDGE_SCREW_L, FP_GIB_SCREW_X, FP_GIB_SCREW_L
from tbs_constants import FP_J5_RELIEF_D, FP_J5_RELIEF_DEPTH, DIBOND_T, FP_ACM_SCREW_IN, fp_acm_screw_xs, MUSLIN_FRAME_INSET, MAG_TAPE_T, FP_CLAMP_BASE_W, FP_CLAMP_BASE_L, FP_CLAMP_BASE_T
from tbs_constants import C_WID, LEFT_CUT_YD, FP_LOCK_STUD_L, FP_LOCK_PAD_HOLE_D, FP_XLOCK_REACH, FP_ZLOCK_REACH, FP_LIFT_L_UP, FP_ZLOCK_Y, FP_XLOCK_FROM_FILM, FP_CLEVIS_END_R, clevis_leg_profile, FP_LIFT_PIN_D, FP_LIFT_PIN_DX, FP_LIFT_NEAR_PIN_L, FP_LIFT_THUMB_HEAD_D, FP_LIFT_THUMB_HEAD_H, FP_LIFT_THUMB_L, FP_LIFT_FAR_THUMB_X, FP_LIFT_NEAR_LEG_T, FP_LIFT_NEAR_LEG_L, FP_LIFT_THUMB_Z, FP_LIFT_NEAR_PIN_YD, FP_LIFT_NEAR_THUMB_YD, FP_LIFT_L_T, FP_LIFT_L_YD, FP_LIFT_THUMB_YD, FP_ZSTOP_ROOM, FP_STOP_EDGE, FP_STOP_PROUD, FP_LOCK_LEVER_H, FP_TR_BRAKE_KNOB_D, FP_TR_BRAKE_KNOB_H, FP_TR_BRAKE_STUD, FP_TR_BRAKE_LEDGE_T, FP_TR_BRAKE_SPRING_H, FP_TR_BRAKE_PAD_H, FP_TR_BRAKE_STACK_H, FP_TR_BRAKE_FORCE, FP_TR_BRAKE_SPRING_OD, FP_TR_BRAKE_SPRING_ID, FP_TR_BRAKE_SPRING_N, FP_TR_BRAKE_DISC_T, FP_TR_BRAKE_CUP_OD, FP_TR_BRAKE_CUP_BORE, FP_TR_BRAKE_CUP_GAP, FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_SEAT_W, FP_TR_BRAKE_LEDGE_OVER, FP_RAIL_BRAKE_PAD_X, FP_RAIL_BRAKE_SPINDLE_DY, FP_BRAKE_SEAT_DROP, FP_BRAKE_SEAT_T, FP_BRAKE_SEAT_LEG, FP_BRAKE_SEAT_SCREW_UP, FP_BRAKE_SEAT_SCREW_END, FP_BRAKE_SEAT_SCREW_L, FP_RACK_STOP_SCREW_L, FP_SKATE_YC, FP_RACK_STOP_T, FP_RACK_STOP_H, FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_YD, FP_RACK_STOP_L, FP_RAIL_FLANGE, SKATE_ROLLER_SP, FP_ZKEEP_LIP_T, FP_ZKEEP_LIP_W, FP_ZKEEP_CLR, FP_J1_SCREW_Z, FP_J1_SCREW_L, FP_ZBAR_X, FP_LIP_BAR, lip_pieces, FP_RACK_STOP_ZC, FP_GUIDE_OD, FP_GUIDE_ID, FP_GUIDE_W, FP_GUIDE_X, FP_GUIDE_Z_BOT, FP_GUIDE_Z_TOP, FP_GUIDE_SHIM_T, FP_GUIDE_ARM_T, FP_GUIDE_ARM_W, FP_GUIDE_SPINE_T, FP_GUIDE_SCREW_L, FP_GUIDE_SCREW_D, FP_GUIDE_SCREW_Z, FP_ROD_END_EYE_OD, FP_ROD_END_HOUSING_T, FP_ROD_END_BALL_OD, FP_ROD_END_BALL_W, FP_ROD_END_RACE_OD, FP_ROD_END_THREAD, FP_ROD_END_THREAD_START, FP_ROD_END_CTR_LEN, FP_ROD_END_BOOT_W, FP_ROD_END_BOLT_D, FP_CLEVIS_W, FP_CLEVIS_T, FP_CLEVIS_LEN, FP_CLEVIS_SCREW_X, FP_CLEVIS_BOLT_H, FP_ANGLE_T, FP_J1_COL_X, FP_HANGER_BOLT_X, XSLIDE_CARR_H, XSLIDE_X_SLOT_W, XSLIDE_X_SLOT_H, XSLIDE_Z_SLOT_W, XSLIDE_X_CARR_D, XSLIDE_X_CARR_H, XSLIDE_X_SLOT_WALL, XSLIDE_X_NOTCH_D, XSLIDE_Z_CARR_W, XSLIDE_Z_CARR_D, XSLIDE_XBAR_Y, FP_LIFT_L_W, FP_J1_SPACER_L, FP_J1_SPACER_TRIM, FP_J1_SPACER_W, FP_ZBAR_SCREW_Z, SKATE_AXLE_END, SKATE_AXLE_WASHER_T, SKATE_AXLE_CLIP_T, SKATE_KEEPER_W, FP_LOCK_LEVER_HUB_D, FP_LOCK_LEVER_HUB_H, FP_LOCK_LEVER_ARM, FP_BRIDGE_SCREW_YD_BOT, FP_BR_SEAT_SCREW_YD, XSLIDE_UHMW_T, XSLIDE_GIB_T, FP_RAIL_END_FLANGE_T, FP_RAIL_WALL_T, FP_RAIL_WEB_T, WALKWAY_WIDE_BRACKET_T, FP_CORNER_SEAT_PLATE_T, FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T, FP_CORNER_SEAT_GUSSET_H, CORNER_PLATE_LEG, CORNER_PLATE_CUT, CORNER_PLATE_T, CORNER_PLATE_HOLE_EDGE, CORNER_PLATE_HOLE_SP, CORNER_PLATE_HOLE_P0, FP_RAIL_WEB, RAIL_X_L, WALL_T, C_STEEL, UJOINT_OD, UJOINT_LEN, UJOINT_STUB_OD, XSLIDE_BAR_W, XSLIDE_BAR_T, XSLIDE_Z_BAR_LEN, XSLIDE_X_BAR_LEN, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, CARRIAGE_PLATE_T, SKATE_ROLLER_OD, SKATE_KEEPER_OD, SKATE_LOAD_Z, SKATE_KEEPER_Z, CARRIAGE_PLATE_TOP_Z, FP_RAIL_BRAKE_LEDGE_H, XSLIDE_X_CARR_FILM, FP_FRAME_SIDE_CLR, FP_XBAR_GAP, XSLIDE_CARR_WALL, XSLIDE_CARR_LEN, FP_HANGER_W, FP_HANGER_T, SPIN_BUSH_FLANGE_OD, SPIN_BUSH_FLANGE_T, SHAFT_COLLAR_OD, SHAFT_COLLAR_W, FP_RAIL_X_R_TRIM, FP_CARRIAGE_INSET, FP_FRAME_X_L, FP_FRAME_X_R, FP_FRAME_Z0, FP_UJ_INSET, C_FP_FRAME as C_FRAME, C_FP_TILT as C_TILT, C_FP_SWING as C_SWING, C_FP_CARRIAGE as C_CAR, C_FP_UJOINT as C_UJOINT, C_FP_UHMW as C_POLY, MAX_TILT_DEG, MAX_SWING_DEG, MAX_SWING_AT_FULL_TILT

C_CLAMP = "#3A3A40"  # toggle rail-brake (fp-cam-clamp, McMaster 5128A63)

# real container/film layout (mm) — sourced from tbs_constants via ov (no hardcoded copies)
CH = ov.C_HGT                        # interior height
X_L, X_R = ov.FP_X_L, ov.FP_X_R - FP_RAIL_X_R_TRIM   # right edge trimmed 25mm (+ a 35mm end-plate trim) to clear the IBC frame → FP_W 4499→4474
FP_Y = ov.FP_Y                       # film depth from the pinhole wall (Y) — the NOMINAL throw (optics)
FP_Y_PARK = ov.PIVOT_YD - 50         # 2237 — the film-plane ASSEMBLY is DRAWN parked 50mm forward (pinhole
                                     # side) of the hinge post (ov.PIVOT_YD=2287) for a clearer read. DISPLAY
                                     # ONLY: optics/nominal throw stay on FP_Y (2262). Carriage + cross-slides
                                     # + U-joint + film frame move together (they travel in Y for focus); the
                                     # depth rails run full-depth (y0..C_WID) and do NOT move.
PH_X, PH_Z = ov.PH_X, ov.PH_H  # pinhole X / Z — the image centre
# ── 6061 Al U-CHANNEL rails, BOTH 3"×1.5" (Grainger 795M51, legs 0.2" / base 0.13") — the deflection is
# ~25× overkill even at 3×1.5, so the 4×2 is unnecessary weight/cost. Wheels ride the OPEN channel;
# the CLOSED web-back is the splice face (one section does the H-bar's two-U job). ──
# BOTH rails WEB-VERTICAL (2026-08-10 reconciliation): the deep web resists bending, and a CAPTURED
# skate (rollers grip both flanges) holds each corner regardless of load direction.
# BOTTOM: load rollers gravity-seated on the bottom flange (weight).
# TOP:    the SAME captured skate — the keeper/capture rollers react the plane's tip-force, not gravity.
#         (The old flat/inverted-U top let the model draw ~38mm more film height than FP_H=2094 claimed;
#          web-vertical reconciles the model DOWN to FP_H. Transport swing unaffected — left rail is a
#          removable drop-in.)
CD_BOT, CW_BOT = ov.FP_RAIL_WEB, ov.FP_RAIL_FLANGE  # 76 × 38 — 3×1.5 web-vertical section (single-sourced from tbs_constants)
CD_TOP, CW_TOP = CD_BOT, CW_BOT      # top = the SAME web-vertical section as the bottom
HB_T = FP_RAIL_WALL_T                # flange (leg) wall — 5.08mm
WEB_T = FP_RAIL_WEB_T                # web (base) wall — 3.30mm

# ── FILM-PLANE WIDTH INSET — the ghost panel edges land on the CARRIAGE line (inb), NOT the rail line.
# At the rail line (X_L/X_R) the full-height panel skewers the bottom weight beam (which straddles cx by
# ±CW_BOT/2). Pulling each edge inboard to the carriage seats the corner IN its carrier (the frame bracket
# already reaches here) and clears the bottom-beam inboard flange tip by HB_T+... ──
CARRIAGE_INSET = FP_CARRIAGE_INSET  # 33 — skate carriage line, inboard of the bottom (weight) beam by 14mm
FILM_INSET = CARRIAGE_INSET + FP_FRAME_SIDE_CLR   # 103 — frame edge, inboard of the carriage line so the green Z bar sits OUTSIDE the frame sweep
FCX_L = FP_FRAME_X_L                 # 363 — film LEFT edge
FCX_R = FP_FRAME_X_R                 # 4521 — film RIGHT edge
FP_W_CORNER = FCX_R - FCX_L          # 4408 — active image width once the panel sits in the carriers

# ── vertical layout (mm) — bottom pinned by the walkway; top pinned by the ceiling (web-vertical fit) ──
PZ0 = FP_FRAME_Z0                    # 260 — film BOTTOM edge; the bottom purple X bar + carriage fit under it, above the Z140 walkway
BUILD_BOT = ov.FP_RAIL_BUILD_BOT     # 110 — bottom channel centre → film-corner stack (weight-bearing carriage)
GUIDE_GAP = ov.FP_RAIL_GUIDE_GAP     # 10 — top guide-follower gap (film top just below the web-vertical guide channel)
PZ_HB_BOT = ov.FP_RAIL_ZC_BOT        # 270 — bottom channel WEB-centre (bottom flange @220 clears the deck; film hangs below)
PZ_HB_TOP = ov.FP_RAIL_ZC_TOP        # 2300 — top rail WEB-centre, web-vertical, 50mm below the ceiling
PZ1 = ov.FP_FILM_TOP                 # 2252 — film TOP edge, just under the web-vertical guide channel
BUILD = BUILD_BOT                    # (label back-compat)
CZ_F, CZ_C = 15, ov.C_HGT - 15       # (retained only for the faint floor/ceiling context boxes)

# ── LEFT-rail transport split (drop-in). The hinge panel swings about the pivot post (= film far-left post,
# Yd2287) and sweeps the X150 rail line, so the LEFT rail (top + bottom) is a fixed PARKING STUB near the
# pivot + a REMOVABLE section over the swing zone that LIFTS OUT (its welded bridge bears on the stub, held
# by a retaining screw; no floor post at the cut). RIGHT (BR/TR) = flanged wall-to-wall (shares the IBC
# combined corner plate). LEFT_CUT_YD (tbs_constants) clears the transport-swung panel. ──


def channel_v(name, cx, zc, y0, ylen, tag, cin, alpha=None, cope=(0, 0)):
    """BOTTOM rail — 6061 Al U-channel stood WEB-VERTICAL. Web is the OUTBOARD back (splice face);
    the two flanges project INBOARD, forming the wheel channel that opens toward the film. Deep web
    (CD_BOT) resists bending. zc = web-centre Z. `cope` = lengths cut from the top flange + web (FP_RAIL_COPE_D deep) at the
    near and far ends, where the rail passes under a container top side rail."""
    P = []
    outx = cx - cin * CW_BOT / 2                    # outboard face
    web_x = min(outx, outx + cin * WEB_T)
    fl_x = min(outx, outx + cin * CW_BOT)
    zb, zt, y1 = zc - CD_BOT / 2, zc + CD_BOT / 2, y0 + ylen
    yc0, yc1, zk = y0 + cope[0], y1 - cope[1], zt - FP_RAIL_COPE_D
    if any(cope):
        prof = [(y0, zb), (y1, zb), (y1, zk), (yc1, zk), (yc1, zt), (yc0, zt), (yc0, zk), (y0, zk)]
        prof = [q for i, q in enumerate(prof) if q != prof[i - 1]]
        P.append(draw.ruby_prism(f"{name} web {tag}", prof, web_x, WEB_T, color=draw.C_ALUM, alpha=alpha, axis="x"))
    else:
        P.append(draw.ruby_box(f"{name} web {tag}", web_x, y0, zb, WEB_T, ylen, CD_BOT, color=draw.C_ALUM, alpha=alpha))
    for fz, a, b in ((zt - HB_T, yc0, yc1), (zb, y0, y1)):
        P.append(draw.ruby_box(f"{name} flange {tag} {int(fz)}", fl_x, a, fz, CW_BOT, b - a, HB_T, color=draw.C_ALUM, alpha=alpha))
    # rail LIPS (fab, F2 Detail L): ¼in square 6061 bar at the toe of each flange — the guide rollers run between them and the web
    in_edge = cx + cin * CW_BOT / 2
    for ly0, ly1 in lip_pieces(cin > 0):
        a, b = max(ly0, y0), min(ly1, y0 + ylen)
        if b > a:
            for lz, lt in ((zc - CD_BOT / 2 + HB_T, "bottom"), (zc + CD_BOT / 2 - HB_T - FP_LIP_BAR, "top")):
                P.append(draw.ruby_box(f"{name} {lt} lip bar 6061 {tag} {int(a)}", min(in_edge, in_edge - cin * FP_LIP_BAR), a, lz, FP_LIP_BAR, b - a, FP_LIP_BAR,
                                       color=draw.C_ALUM, alpha=alpha))
    return P


C_GIB = "#B8963E"   # brass-tipped gib
# Corner joint: super-swivel rod end at every corner (tbs_constants FP_ROD_END_*, FP_CLEVIS_*).
ROD_END_CORNERS = {"BL", "BR", "TL", "TR"}
C_ROD_END = "#9A9AA2"
C_BOOT = "#222226"


def _rod_end_parts(jx, jz, cin, ty, T, hy0, hy1):
    """Rod-end corner: (joint-side parts [ride the X carriage], frame-side parts [turn with the plane], boot)."""
    yc = ty + T + FP_CLEVIS_BOLT_H                    # ball centre on the clevis bolt; the shank's set through the hanger's Ø13 (a jam nut each side) takes up the rest
    gap = FP_CLEVIS_W / 2 - FP_CLEVIS_T               # clevis leg inner faces (41.7mm apart — the boot's 39.1 fits)
    y0 = ty + T                                       # gusset back face = clevis base underside
    cyl = lambda x0, y0_, z0, r, ln, col, ax: ("cyl", x0, y0_, z0, r, ln, None, col, ax)
    joint = [("Rod end body 6960T25 (eye housing)", cyl(jx - FP_ROD_END_HOUSING_T / 2, yc, jz, FP_ROD_END_EYE_OD / 2, FP_ROD_END_HOUSING_T, C_ROD_END, "x")),
             ("Rod end shank neck", cyl(jx, yc + FP_ROD_END_EYE_OD / 2, jz, 8.5, FP_ROD_END_THREAD_START - FP_ROD_END_EYE_OD / 2, C_ROD_END, "y")),
             ("Rod end shank 1/2-20 (through the hanger, clamped by two jam nuts)", cyl(jx, yc + FP_ROD_END_THREAD_START, jz, FP_ROD_END_THREAD / 2,
                                                                     FP_ROD_END_CTR_LEN - FP_ROD_END_THREAD_START, C_ROD_END, "y")),
             ("Rod end jam nut 1/2-20 (front)", ("hex", jx, hy0 - 7.9, jz, 19.05, 7.9, None, C_STEEL, "y")),
             ("Rod end jam nut 1/2-20", ("hex", jx, hy1, jz, 19.05, 7.9, None, C_STEEL, "y"))]
    frame = [("Rod end ball (turns with the plane on its bolt)", cyl(jx - FP_ROD_END_HOUSING_T / 2, yc, jz, FP_ROD_END_BALL_OD / 2, FP_ROD_END_HOUSING_T, C_STEEL, "x")),
             ("Rod end ball race (extended)", cyl(jx - FP_ROD_END_BALL_W / 2, yc, jz, FP_ROD_END_RACE_OD / 2, FP_ROD_END_BALL_W, C_STEEL, "x")),
             ("Rod end spacer", cyl(jx - gap, yc, jz, 6.5, gap - FP_ROD_END_BALL_W / 2, C_STEEL, "x")),
             ("Rod end spacer", cyl(jx + FP_ROD_END_BALL_W / 2, yc, jz, 6.5, gap - FP_ROD_END_BALL_W / 2, C_STEEL, "x")),
             # head outboard, thin locknut INBOARD (+cin) at every corner — the right corners mirror the left
             ("Rod end bolt 1/2-13 x 2-1/2 (on the tilt axis)", cyl(min(jx - cin * FP_CLEVIS_W / 2, jx - cin * FP_CLEVIS_W / 2 + cin * 63.5), yc, jz, FP_ROD_END_BOLT_D / 2, 63.5, C_STEEL, "x")),
             ("Rod end bolt head 1/2-13 hex", ("hex", min(jx - cin * FP_CLEVIS_W / 2, jx - cin * (FP_CLEVIS_W / 2 + 7.95)), yc, jz, 19.05, 7.95, None, C_STEEL, "x")),
             ("Rod end bolt locknut 1/2-13 thin nylon-insert", ("hex", min(jx + cin * FP_CLEVIS_W / 2, jx + cin * (FP_CLEVIS_W / 2 + 7.94)), yc, jz, 19.05, 7.94, None, "#6A6A72", "x")),
             ("Rod end clevis U base (2x2 304 tube ring, one wall cut off)", ("box", jx - gap, y0, jz - FP_CLEVIS_LEN / 2, 2 * gap, FP_CLEVIS_T, FP_CLEVIS_LEN, C_STEEL, None)),
             # legs cut to FP_CLEVIS_LEG_H with an R end about the bolt hole — clears the X-carriage hanger over the whole envelope
             (f"Rod end clevis U leg (R{FP_CLEVIS_END_R} end)", ("prism", jx - FP_CLEVIS_W / 2, None, None, [(y0 + h, jz + w) for h, w in clevis_leg_profile()], FP_CLEVIS_T, None, C_STEEL, "x")),
             (f"Rod end clevis U leg (R{FP_CLEVIS_END_R} end)", ("prism", jx + gap, None, None, [(y0 + h, jz + w) for h, w in clevis_leg_profile()], FP_CLEVIS_T, None, C_STEEL, "x"))]
    for dx in (-FP_CLEVIS_SCREW_X, FP_CLEVIS_SCREW_X):  # base → gusset: M6×25 flat-head from the image side, nyloc inside the U
        frame.append(("Rod end clevis screw M6 flat-head (flush)", cyl(jx + dx, ty - FP_ANGLE_T, jz, 3, 25, C_STEEL, "y-@92125A242")))
        frame.append(("Rod end clevis nut M6 nyloc", ("hex", jx + dx, y0 + FP_CLEVIS_T, jz, 10, 6, None, "#6A6A72", "y")))
    boot = ("Rod end boot 2435N203 (neoprene)", ("sphere", jx, yc, jz, FP_ROD_END_BOOT_W / 2, None, None, C_BOOT, None))
    return joint, frame, boot


def joint_side(sp):
    """Parts that ride the X carriage (no rotation): rod-end body/shank/nut, or the U-joint input half."""
    if sp.get("rod_end"):
        return sp["rod_end"][0]
    return [("U-joint input yoke", sp["ujoint_in"]), ("Input stub 3/8", sp["input_stub"]),
            ("Spin bushing 3/8in", sp["spin_bush"]), ("Shaft collar 3/8in", sp["collar"])]


def frame_side(sp):
    """Parts that turn with the plane: rod-end ball/bolt/clevis, or the U-joint output half + output stub."""
    if sp.get("rod_end"):
        return sp["rod_end"][1]
    return [("U-joint output yoke", sp["ujoint_out"]), ("Output stub 3/8", sp["output_stub"])]


def _lever(axis, x, y, z, into, thread, arm):
    """M6 adjustable clamping lever (indexable handle, stainless male stud) seated on a face at (x, y, z): the stud runs
    `into` (±1 along `axis`); the hub stands proud and the handle points along `arm` (axis letter, ±1)."""
    i = "xyz".index(axis)
    f = (x, y, z)[i]
    def seg(a, b, r):
        p = [x, y, z]; p[i] = min(a, b)
        return ("cyl", p[0], p[1], p[2], r, abs(b - a), None, C_STEEL, axis)
    o = lambda d: f - into * d
    R = FP_LOCK_LEVER_HUB_D / 2
    hub = seg(o(0), o(FP_LOCK_LEVER_HUB_H), R)
    hub = hub[:7] + (cp.C_HANDLE,) + hub[8:]
    ax, sgn = arm
    k = "xyz".index(ax)
    j = 3 - i - k
    W, T0 = 10, 8                                        # handle width; thickness at the hub
    L, HT = FP_LOCK_LEVER_ARM, FP_LOCK_LEVER_H
    prof = [(0, FP_LOCK_LEVER_HUB_H - T0), (L - 4, HT - T0), (L, HT - T0 + 2), (L, HT), (0, FP_LOCK_LEVER_HUB_H)]   # (along the arm, proud of the face)
    c3 = (x, y, z)
    pts = []
    for u, w in prof:                                    # side profile in the stud × arm plane: the handle rises to 35mm at its tip
        p3 = list(c3); p3[k] += sgn * u; p3[i] = o(w)
        pts.append(tuple(p3[m] for m in range(3) if m != j))
    paddle = ("prism", c3[j] - W / 2, None, None, pts, W, None, cp.C_HANDLE, "xyz"[j])
    eps = 1 if (i, k, j) in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1   # e_i × e_k = eps · e_j
    arrow = ("arrow", (x, y, z), None, None, (i, -into, FP_LOCK_LEVER_HUB_H + 2, k, j, into * sgn * eps, sgn), 30, None, None, None)
    return [seg(f, f + into * thread, 3.0), hub, paddle, arrow]


def corner_slide_parts(cx, fcx, fz, cin, is_bot, ty, zc=None):
    """SINGLE source for the drift-prone corner assembly — the green Z / purple X cross-slide ways, the U-joint
    + its input/output stubs + spin bushing + collar, the frame-corner bolt, and the 304 corner plate. Returns
    absolute-coordinate part-specs keyed by name; the CALLER supplies its own label (emit_slide) and any
    coordinate OFFSET (0 = absolute; -centre for the whole-plane frame; -pivot for the Movement panel). ty is
    the corner's backing-side Y (FP_Y, or MID_Y for the whole plane). Positions/dims match the Movement +
    whole-plane scenes (Sheet-3 slide-clearance fixes); corner() re-syncs to these.
      spec = (kind, x, y, z, a, b, c, color, axis)   kind ∈ {box (a×b×c), cyl (Ø a, len b, axis)}."""
    # The U-joint sits FP_UJ_INSET inside the film-frame corner, behind the ¼" 304 corner-plate leaf (Y[ty, ty+T]),
    # so its output stub bores through the plate's solid corner square.
    # The frame TURNS about it, so nothing that stays put may sit behind the frame: the green Z way + Z
    # carriage run OUTBOARD of the frame side edge (in the FP_FRAME_SIDE_CLR band), and the purple X way +
    # X carriage run OUTSIDE the film top/bottom edge (FP_XBAR_GAP). The spin bushing + a 304 hanger carry the
    # joint out to the X carriage. Gated by check_film_plane_motion.py (tilt × swing, both at full range).
    sz = 1 if is_bot else -1                             # +Z up (bottom corner) / down (top corner)
    T  = CORNER_PLATE_T                                  # plate-leaf thickness (6.35), stacked along +Y
    mech_y0 = ty + T + 1                                 # gimbal front — just behind the plate leaf
    uj_y0, uj_y1 = mech_y0, mech_y0 + UJOINT_LEN         # U-joint through-axis Y, at the frame corner
    uj_r = UJOINT_OD / 2
    st_r = UJOINT_STUB_OD / 2
    bar_t, bar_w = XSLIDE_BAR_T, XSLIDE_BAR_W            # 304 flat bar 6.35 × 38.1
    W = XSLIDE_CARR_WALL
    out = lambda a: fz - sz * a                          # Z measured OUTWARD from the film edge (above top / below bottom)
    inb = cx + cin * CARRIAGE_INSET                      # skate carriage line (carriage-plate centre)
    xr = lambda a, b: (min(a, b), abs(b - a))            # (x0, width) of an X span given two edges
    # Z (tilt) way — edge-on (38.1 along Y), OUTBOARD of the frame edge, on a J1 spacer off the carriage plate.
    # FIXED to the skate; the Z carriage rides it carrying the purple X way.
    g_in, g_out = inb + cin * (FP_ZBAR_X + bar_t), inb + cin * FP_ZBAR_X
    pcy = ty + FP_SKATE_YC                               # carriage-plate centre (Yd) = the skate centre (corner_skate_parts RY)
    bc = pcy - CARRIAGE_PLATE_W / 2 + FP_J1_COL_X        # green-bar centreline = the J1 column, a whole mm off the plate edge
    gy0 = bc - bar_w / 2
    car_z = sorted((out(FP_XBAR_GAP - W), out(FP_XBAR_GAP - W + XSLIDE_CARR_H)))   # Z carriage, W on the film side of the purple bar
    xcar_z = sorted((out(FP_XBAR_GAP - XSLIDE_X_CARR_FILM), out(FP_XBAR_GAP - XSLIDE_X_CARR_FILM + XSLIDE_X_CARR_H)))   # X carriage: a thicker wall under the gib
    g_top = out(FP_XBAR_GAP - W + XSLIDE_CARR_H + FP_ZSTOP_ROOM)   # rest end: room past the Z carriage for the stop screw
    g_end = g_top + sz * XSLIDE_Z_BAR_LEN                # runs INTO the film height (the carriage travels this way)
    # X (swing) way — OUTSIDE the film edge (above the top / below the bottom), mounted DEEP (38.1 in Z),
    # thin in Y; rides the Z carriage and runs inboard XSLIDE_X_BAR_LEN.
    zc_in = inb + cin * (FP_ZBAR_X + XSLIDE_Z_CARR_W)    # Z-carriage inboard face
    zc_y0 = gy0 - W                                      # Z-carriage front face
    py0 = zc_y0 + XSLIDE_XBAR_Y
    pz = sorted((out(FP_XBAR_GAP), out(FP_XBAR_GAP + bar_w)))
    px = xr(zc_in, zc_in + cin * XSLIDE_X_BAR_LEN)
    # The input stub SPINS: U-joint input yoke → flanged polymer bushing (thrust face) in a 3/8in 304 hanger plate
    # square to the stub → set-screw collar behind. The hanger carries the joint out to the X carriage.
    jx, jz = fcx + cin * FP_UJ_INSET, fz + sz * FP_UJ_INSET   # rod-end joint centre — on the 2in frame leg
    U, G = XSLIDE_UHMW_T, XSLIDE_GIB_T
    xc_y0 = py0 - U - XSLIDE_X_SLOT_WALL                # X-carriage front face; the hanger seats in the notch across its back
    xc_y1 = xc_y0 + XSLIDE_X_CARR_D
    hy0 = xc_y1 - XSLIDE_X_NOTCH_D
    hy1 = hy0 + FP_HANGER_T
    bush_y0 = hy0 - SPIN_BUSH_FLANGE_T
    col_y0 = hy1 + 0.5
    hz = sorted((jz + sz * 15, xcar_z[0] if sz > 0 else xcar_z[1]))   # 15mm past the bore on the frame side → laps the X carriage's full height
    # The ways run THROUGH their carriages with running clearance (F5): the X carriage has a through-slot = bar + a UHMW
    # pad each face + the gib on the film-side edge; the Z carriage is an open U = green bar edge-on + one UHMW pad.
    xl0, xl1 = jx - XSLIDE_CARR_LEN / 2, jx + XSLIDE_CARR_LEN / 2
    gz = (pz[1], pz[1] + G) if sz > 0 else (pz[0] - G, pz[0])      # gib on the bar edge facing the film
    sl_z = sorted((out(FP_XBAR_GAP + bar_w), out(FP_XBAR_GAP + bar_w - XSLIDE_X_SLOT_H)))   # slot: from the bar's far edge, bar + gib
    x_slot = (xl0, py0 - U, py0 - U + XSLIDE_X_SLOT_W, sl_z[0], sl_z[1], XSLIDE_CARR_LEN)
    x_liners = [("UHMW pad front", ("box", xl0, py0 - U, pz[0], XSLIDE_CARR_LEN, U, bar_w, C_POLY,
                                     ("y", jx, xcar_z[1] - FP_XLOCK_FROM_FILM if is_bot else xcar_z[0] + FP_XLOCK_FROM_FILM))),
                ("UHMW pad back", ("box", xl0, py0 + bar_t, pz[0], XSLIDE_CARR_LEN, U, bar_w, C_POLY, None)),
                ("gib", ("box", xl0, py0 - U, gz[0], XSLIDE_CARR_LEN, bar_t + 2 * U, G, C_GIB, None))]
    z_pad_out = g_in + cin * U                                     # the pad sits behind the bar, toward the carriage wall
    z_slot_in = g_out + cin * XSLIDE_Z_SLOT_W                      # open slot floor: bar + pad + running clearance
    z_liners = [("UHMW pad", ("box", min(g_in, z_pad_out), gy0, car_z[0], U, bar_w, car_z[1] - car_z[0], C_POLY,
                              ("x", zc_y0 + FP_ZLOCK_Y, car_z[1] - FP_LOCK_LEVER_HUB_D / 2 - 3)))]
    parts = {
        "corner_plate":  ("lshape", fcx, ty, fz, CORNER_PLATE_LEG, CORNER_PLATE_CUT, T, C_STEEL, (cin, sz)),
        "output_stub":   ("cyl", jx, ty - 3, jz, st_r, (uj_y0 + 3) - (ty - 3), None, C_STEEL, "y"),
        # the joint flexes at its centre: the OUTPUT yoke turns WITH the corner plate, the INPUT yoke stays on the stub
        "ujoint_out":    ("cyl", jx, uj_y0, jz, uj_r, UJOINT_LEN / 2, None, C_UJOINT, "y"),
        "ujoint_in":     ("cyl", jx, uj_y0 + UJOINT_LEN / 2, jz, uj_r, UJOINT_LEN / 2, None, C_UJOINT, "y"),
        "input_stub":    ("cyl", jx, uj_y1 - 15, jz, st_r, col_y0 + SHAFT_COLLAR_W - (uj_y1 - 15), None, C_STEEL, "y"),
        "spin_bush":     ("cyl", jx, bush_y0, jz, SPIN_BUSH_FLANGE_OD / 2, SPIN_BUSH_FLANGE_T, None, C_POLY, "y"),
        "collar":        ("cyl", jx, col_y0, jz, SHAFT_COLLAR_OD / 2, SHAFT_COLLAR_W, None, C_STEEL, "y"),
        "hanger":        ("box", jx - FP_HANGER_W / 2, hy0, hz[0], FP_HANGER_W, FP_HANGER_T, hz[1] - hz[0], C_STEEL, None),
        # ONE notched block: the hanger seats in a notch across its back, the cheeks bear on the hanger's edges so a
        # side load at the U-joint cannot rotate it about the bolts (plan profile, extruded through the carriage height)
        "x_carriage":    ("uprism", x_slot, None, xcar_z[0], [
            (jx - XSLIDE_CARR_LEN / 2, xc_y0), (jx + XSLIDE_CARR_LEN / 2, xc_y0), (jx + XSLIDE_CARR_LEN / 2, xc_y1),
            (jx + FP_HANGER_W / 2, xc_y1), (jx + FP_HANGER_W / 2, hy0), (jx - FP_HANGER_W / 2, hy0),
            (jx - FP_HANGER_W / 2, xc_y1), (jx - XSLIDE_CARR_LEN / 2, xc_y1)], None, xcar_z[1] - xcar_z[0], C_CAR, x_liners),
        # hanger → X carriage: 2× M5 flat-head, countersunk flush in the plate's back face, into the notch floor (tapped)
        "hanger_bolts":  [("cyl", jx + dx, hy0 - 10, (xcar_z[0] + xcar_z[1]) / 2, 2.5, 10 + FP_HANGER_T, None, C_STEEL, "y+@92125A212") for dx in (-FP_HANGER_BOLT_X, FP_HANGER_BOLT_X)],
        # LOCKS (C2): the rigid plane needs 6 — rail brakes at BL, BR, TR + these 3 slide levers, all at the BOTTOM:
        # X at BL, Z at BL + BR. Every carriage keeps its tapped hole (identical parts); only these get a lever.
        "x_lock":        _lever("y", jx, xc_y0 - (FP_LOCK_STUD_L - FP_XLOCK_REACH), xcar_z[1] - FP_XLOCK_FROM_FILM, 1, FP_LOCK_STUD_L, ("x", cin)) if (is_bot and cin > 0) else [],   # film side = top at the bottom corners
        "z_lock":        _lever("x", zc_in + cin * (FP_LOCK_STUD_L - FP_ZLOCK_REACH), zc_y0 + FP_ZLOCK_Y, car_z[1] - FP_LOCK_LEVER_HUB_D / 2 - 3, -cin, FP_LOCK_STUD_L, ("y", -1)) if is_bot else [],
        "spin_lock":     [],
        "z_carriage":    ("box", *xr(inb + cin * FP_ZBAR_X, zc_in)[:1], zc_y0, car_z[0], abs(zc_in - (inb + cin * FP_ZBAR_X)), XSLIDE_Z_CARR_D, car_z[1] - car_z[0], C_CAR,
                          {"notch": (min(g_out, z_slot_in), gy0, max(g_out, z_slot_in), gy0 + bar_w), "parts": z_liners,
                           "lips": (FP_ZKEEP_LIP_T, FP_ZKEEP_LIP_W, FP_ZKEEP_CLR)}),
        "green":         ("box", min(g_in, g_out), gy0, min(g_top, g_end), bar_t, bar_w, XSLIDE_Z_BAR_LEN, C_TILT, None),
        # END STOPS: an M6 set screw through each way, proud on the side the carriage pad runs — the carriage can't run off.
        # Green: rest end (bottom corners: the plane rests on it with the Z levers off) + free end; purple: free end.
        "stops":         [("cyl", min(g_out, g_in + cin * FP_STOP_PROUD),
                           gy0 + bar_w / 2, zs, 3, bar_t + FP_STOP_PROUD, None, C_STEEL, "x")
                          for zs in (g_top + sz * FP_STOP_EDGE, g_end - sz * FP_STOP_EDGE)] +
                         [("cyl", px[0] + px[1] - FP_STOP_EDGE if cin > 0 else px[0] + FP_STOP_EDGE, py0 - FP_STOP_PROUD, (pz[0] + pz[1]) / 2,
                           3, bar_t + FP_STOP_PROUD, None, C_STEEL, "y")],
        "gib_screws":    [("cyl", jx + s * FP_GIB_SCREW_X, py0 + bar_t / 2, gz[1] if sz > 0 else gz[0] - FP_GIB_SCREW_L, 3, FP_GIB_SCREW_L, None, C_STEEL, "z") for s in (-1, 1)],
        "purple":        ("box", px[0], py0, pz[0], px[1], bar_t, bar_w, C_SWING, None),
        # J5: 4× M6 countersunk from the plate side through the angle's in-plane leg, 2 per arm (flush both faces)
        "frame_bolts":   [("cyl", fcx + cin * u, ty - 3, fz + sz * v, 3, T + 3, None, C_STEEL, "y+@92125A234")
                          for u, v in ((CORNER_PLATE_HOLE_P0, CORNER_PLATE_HOLE_EDGE),
                                       (CORNER_PLATE_HOLE_P0 + CORNER_PLATE_HOLE_SP, CORNER_PLATE_HOLE_EDGE),
                                       (CORNER_PLATE_HOLE_EDGE, CORNER_PLATE_HOLE_P0),
                                       (CORNER_PLATE_HOLE_EDGE, CORNER_PLATE_HOLE_P0 + CORNER_PLATE_HOLE_SP))],
    }
    corner_id = ("B" if is_bot else "T") + ("L" if cin > 0 else "R")
    if corner_id in ROD_END_CORNERS:
        parts["rod_end"] = _rod_end_parts(jx, jz, cin, ty, T, hy0, hy1)
    if zc is not None:                                   # J1 spacer: carriage plate → green way, over their shared Z span
        pl = (zc + CARRIAGE_PLATE_TOP_Z - CARRIAGE_PLATE_H, zc + CARRIAGE_PLATE_TOP_Z)
        z0 = pl[0] + FP_J1_SPACER_TRIM                   # ONE identical spacer at every corner; bottom clear of the BR walkway grating
        z1 = z0 + FP_J1_SPACER_L
        sx = xr(inb + cin * CARRIAGE_PLATE_T / 2, g_out)
        parts["z_spacer"] = ("box", sx[0], bc - FP_J1_SPACER_W / 2, z0, sx[1], FP_J1_SPACER_W, z1 - z0, C_CAR, None)
        p_rail = inb - cin * CARRIAGE_PLATE_T / 2        # plate rail-side face — J1 flat-heads go in from here, flush
        parts["j1_screws"] = [("cyl", min(p_rail, p_rail + cin * FP_J1_SCREW_L), bc, z0 + dz, 4, FP_J1_SCREW_L, None, C_STEEL, "x-@92125A284" if cin > 0 else "x+@92125A284")
                              for dz in FP_J1_SCREW_Z]
        gbar_end = min(g_top, g_end) if sz > 0 else max(g_top, g_end)
        parts["zbar_screws"] = [("cyl", min(g_in, g_in - cin * 12), gy0 + bar_w / 2, gbar_end + sz * d, 3, 12, None, C_STEEL, "x+@93395A354" if cin > 0 else "x-@93395A354")
                                for d in FP_ZBAR_SCREW_Z]
        assert min(abs(j[3] - q[3]) for j in parts["j1_screws"] for q in parts["zbar_screws"]) >= 10, "J1 M8 and Z-bar M6 taps too close in the J1 spacer"
    return parts


def emit_slide(label, spec, ox=0, oy=0, oz=0, alpha=None):
    """Emit one corner_slide_parts spec as ruby, applying an (ox,oy,oz) coordinate offset.
    `alpha` (default None = opaque) ghosts the part — used by the Movement scene to make the fixed
    pivot hardware read as a reference the moving film plane sweeps past, not a solid clash."""
    kind, x, y, z, a, b, c, color, axis = spec
    if color == cp.C_HANDLE:                             # materials are shared by first-user NAME: a handle labelled like its steel stud would share its material
        label = f"{label} handle"
    if kind == "arrow":                                  # ghost turn arrow: which way the lever tightens (as on the ball valves)
        ui, us, h, fi, wi, ws, fs = a
        return cp.turn_arrow(label, (x[0] + ox, x[1] + oy, x[2] + oz), ui, us, h, fi, wi, ws, R=b, fs=fs)
    if kind == "box" and isinstance(axis, dict):         # a block with an open-U notch along Z + its liner parts
        X0, X1, Y0, Y1 = x + ox, x + a + ox, y + oy, y + b + oy
        nx0, ny0, nx1, ny1 = axis["notch"]
        nx0, nx1, ny0, ny1 = nx0 + ox, nx1 + ox, ny0 + oy, ny1 + oy
        lt, lw, lc = axis.get("lips", (0, 0, 0))       # C carriage: lips reach lw behind the bar's edges, lc clear of its back
        if abs(nx0 - X0) < 1e-6:                         # notch opens on the low-X face
            if lt:
                XL, XC = X0 - lc - lt, X0 - lc
                pts = [(XL, Y0), (X1, Y0), (X1, Y1), (XL, Y1), (XL, ny1 - lw), (XC, ny1 - lw), (XC, ny1), (nx1, ny1),
                       (nx1, ny0), (XC, ny0), (XC, ny0 + lw), (XL, ny0 + lw)]
            else:
                pts = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, ny1), (nx1, ny1), (nx1, ny0), (X0, ny0)]
        else:
            if lt:
                XL, XC = X1 + lc + lt, X1 + lc
                pts = [(X0, Y0), (XL, Y0), (XL, ny0 + lw), (XC, ny0 + lw), (XC, ny0), (nx0, ny0), (nx0, ny1), (XC, ny1),
                       (XC, ny1 - lw), (XL, ny1 - lw), (XL, Y1), (X0, Y1)]
            else:
                pts = [(X0, Y0), (X1, Y0), (X1, ny0), (nx0, ny0), (nx0, ny1), (X1, ny1), (X1, Y1), (X0, Y1)]
        body = draw.ruby_prism(label, pts, z + oz, c, color=color, alpha=alpha)
        return "\n".join([body] + [emit_slide(f"{label} — {nm}", s, ox, oy, oz, alpha) for nm, s in axis["parts"]])
    if kind == "box":
        holes = {}
        if axis:                                         # a pad: (hole axis, across, Z) of its lock-stud clearance hole
            holes = dict(holes=[(axis[1] + (ox if axis[0] == "y" else oy), axis[2] + oz, FP_LOCK_PAD_HOLE_D / 2)], hole_axis=axis[0])
        return draw.ruby_box(label, x + ox, y + oy, z + oz, a, b, c, color=color, alpha=alpha, **holes)
    if kind == "prism":                                  # profile `a` in the plane normal to `axis`, extruded +b from x
        d = {"x": (ox, oy, oz), "y": (oy, ox, oz), "z": (oz, ox, oy)}[axis]
        return draw.ruby_prism(label, [(pu + d[1], pv + d[2]) for pu, pv in a], x + d[0], b, color=color, alpha=alpha, axis=axis)
    if kind == "uprism":                                 # plan (x, y) profile a, extruded +Z by c from z
        slot = None
        if x is not None:                                # x = (end-face x, y0, y1, z0, z1, length): a through-slot along X
            sx, y0, y1, zs0, zs1, ln = x
            slot = (sx + ox, y0 + oy, y1 + oy, zs0 + oz, zs1 + oz, ln)
        body = draw.ruby_prism(label, [(px + ox, py + oy) for px, py in a], z + oz, c, color=color, alpha=alpha, x_slot=slot)
        return "\n".join([body] + [emit_slide(f"{label} — {nm}", s, ox, oy, oz, alpha) for nm, s in (axis or [])])
    if kind == "lshape":                                 # 304 ¼" FLAT corner GUSSET — ONE laser-cut L-shaped plate
        leg, cut, th = a, b, c                           # in the X-Z plane flat on the frame back (th thin in +Y),
        cin, sz = axis                                   # bolted to BOTH frame members (J5); the output stub passes
        X, Z = x + ox, z + oz                            # through it. Corner heel at (x=fcx, y=ty, z=fz). ONE prism
        pts = [(X, Z), (X + cin * cut, Z), (X + cin * cut, Z + sz * leg),   # (not two overlapping boxes) so it reads
               (X + cin * leg, Z + sz * leg), (X + cin * leg, Z + sz * cut), (X, Z + sz * cut)]  # as a single part.
        return draw.ruby_prism(label, pts, y + oy, th, color=color, alpha=alpha, axis="y")
    if kind == "sphere":                                 # (x, y, z) = centre, a = radius
        return draw.ruby_sphere(label, x + ox, y + oy, z + oz, a, color=color, alpha=alpha)
    if kind == "hex":                                    # hex nut: a = across flats, b = height along `axis`
        return draw.ruby_hex_nut(label, x + ox, y + oy, z + oz, a, b, axis=axis, color=color, alpha=alpha)
    if isinstance(axis, str) and axis[1:2] in ("+", "-"):  # "x+"/"x-@<part_no>" …: a countersunk flat-head, head on the max/min end
        return draw.ruby_flat_head(label, x + ox, y + oy, z + oz, a, b, axis=axis[0], head_end=1 if axis[1] == "+" else -1, color=color,
                                   spec=axis.partition("@")[2] or None)
    return draw.ruby_cylinder(label, x + ox, y + oy, z + oz, a, b, color=color, axis=axis, alpha=alpha)


def guide_parts(cx, zc, cin, inb, gy, suffix):
    """The skate's two GUIDE ROLLERS (6001-2RS, vertical axis) on a 6061 C bracket off the carriage plate's rail-side face
    (Sheet F3 Detail G): one above the bottom flange, one under the top flange, each between the web and that flange's
    lip — they carry the roll couple. Pins bonded into the arms (Loctite 638), inner rings bonded on them (641); 2× M5 spine → plate → J1 spacer."""
    P = []
    gx = cx + cin * FP_GUIDE_X
    p_in = inb - cin * CARRIAGE_PLATE_T / 2                # plate rail-side face
    sp = p_in - cin * FP_GUIDE_SPINE_T                     # spine inner face
    xe = gx - cin * FP_GUIDE_ARM_W / 2                     # arm end, round about the pin
    zb0 = zc + FP_GUIDE_Z_BOT + FP_GUIDE_W / 2 + FP_GUIDE_SHIM_T   # bottom-arm underside
    zt1 = zc + FP_GUIDE_Z_TOP - FP_GUIDE_W / 2 - FP_GUIDE_SHIM_T   # top-arm top
    A = FP_GUIDE_ARM_T
    prof = [(p_in, zb0), (xe, zb0), (xe, zb0 + A), (sp, zb0 + A), (sp, zt1 - A), (xe, zt1 - A), (xe, zt1), (p_in, zt1)]
    P.append(draw.ruby_prism(f"Guide bracket 6061 (C, 2 × 2in slice){suffix}", prof, gy - FP_GUIDE_ARM_W / 2, FP_GUIDE_ARM_W, color=C_CAR, axis="y"))
    ring = lambda r: [(gx + r * math.cos(math.radians(a)), gy + r * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    for nm, zg, pin0, pin1 in (("bottom", FP_GUIDE_Z_BOT, zc + FP_GUIDE_Z_BOT - FP_GUIDE_W / 2, zb0 + A),
                               ("top", FP_GUIDE_Z_TOP, zt1 - A, zc + FP_GUIDE_Z_TOP + FP_GUIDE_W / 2)):
        P.append(draw.ruby_prism(f"Guide roller 6001-2RS ({nm}){suffix}", ring(FP_GUIDE_OD / 2), zc + zg - FP_GUIDE_W / 2, FP_GUIDE_W,
                                 color=C_STEEL, holes=[(gx, gy, FP_GUIDE_ID / 2)]))
        P.append(draw.ruby_cylinder(f"Guide pin Ø12 304 ({nm}){suffix}", gx, gy, pin0, FP_GUIDE_ID / 2 - 0.05, pin1 - pin0, color=C_CROSS, axis="z"))
    for z in FP_GUIDE_SCREW_Z:
        P.append(draw.ruby_flat_head(f"Guide bracket screw M4 flat-head (flush){suffix} {z:g}", min(sp, sp + cin * FP_GUIDE_SCREW_L), gy, zc + z, FP_GUIDE_SCREW_D / 2, FP_GUIDE_SCREW_L,
                                     axis="x", head_end=-1 if cin > 0 else 1, color=C_STEEL, spec="M4x20-flat"))
    return P


def corner_skate_parts(cx, zc, fz, cin, ty, suffix):
    """SINGLE source for the captured-skate carriage (spray-bar pattern): Ø32 acetal load rollers +
    cantilevered Ø10 axles, Ø20 keeper rollers (anti-lift/anti-tip) + Ø8 axles, the carriage plate +
    axle-retainer bolts, and the toggle rail-brake (5128A63, base/arm/spindle/handle). Both corner() (flat
    install) and movement() (the Carriage DC group) draw from this so the two can't drift. The Ø10 axle
    is cantilevered from the inboard carriage and exits the channel opening — it never crosses a flange.
    `ty` = the backing-side Y (FP_Y_PARK install / FP_Y schematic); `suffix` = the label tail (' BL' /
    ' (Movement BL)'). Returns a list of ruby strings."""
    rz = zc + SKATE_LOAD_Z                                # roller-centre Z — bears on the bottom flange (both corners)
    inb = cx + cin * CARRIAGE_INSET                      # carriage line — inboard of the channel opening (film side)
    kx, kz = cx - 6, zc + SKATE_KEEPER_Z                  # keeper row, CARRIAGE_AXLE_ROW_SP above — captive under the top flange
    r_x0, r_len = cx - 10, 20
    P = []
    RY = (ty + FP_SKATE_YC - SKATE_ROLLER_SP / 2, ty + FP_SKATE_YC + SKATE_ROLLER_SP / 2)   # the two load/keeper axle Yd stations; the guide rollers sit between them
    p_in, p_out = inb - cin * CARRIAGE_PLATE_T / 2, inb + cin * CARRIAGE_PLATE_T / 2   # plate rail-side / outer faces

    def axle(nm, ra, rb, ry, z):
        """Ø10 304 axle (Sheet F3): butts the plate's rail-side face, held by an M6 flat-head countersunk FLUSH in the
        plate's outer face; spacer sleeve plate → roller; washer + DIN 471 circlip on the free end."""
        near, far = (rb, ra) if cin > 0 else (ra, rb)
        cyl = lambda n, a, b, r, col: draw.ruby_cylinder(f"{n}{suffix} {int(ry)}", min(a, b), ry, z, r, abs(b - a), color=col, axis="x")
        return [cyl(f"{nm} axle Ø10 (tapped M6)", far - cin * (SKATE_AXLE_WASHER_T + SKATE_AXLE_CLIP_T + SKATE_AXLE_END), p_in, 5, C_CROSS),
                cyl(f"{nm} axle spacer sleeve", near, p_in, 7, C_POLY),
                cyl(f"{nm} axle washer", far - cin * SKATE_AXLE_WASHER_T, far, 9, C_STEEL),
                cyl(f"{nm} axle circlip DIN 471", far - cin * (SKATE_AXLE_WASHER_T + SKATE_AXLE_CLIP_T), far - cin * SKATE_AXLE_WASHER_T, 7.5, "#3A3A42"),
                draw.ruby_flat_head(f"{nm} axle screw M6 flat-head (flush){suffix} {int(ry)}", min(p_out - cin * 3.3, p_out), ry, z, 3, 3.3, axis="x", head_end=1 if cin > 0 else -1, color=C_STEEL, spec="93395A354")]

    for ry in RY:
        P.append(draw.ruby_cylinder(f"Acetal roller Ø32 (wide face){suffix} {int(ry)}", r_x0, ry, rz, SKATE_ROLLER_OD / 2, r_len, color=C_CAR, axis="x"))
        P += axle("Load", r_x0, r_x0 + r_len, ry, rz)
        P.append(draw.ruby_cylinder(f"Keeper roller Ø20 (anti-lift / anti-tip){suffix} {int(ry)}", kx, ry, kz, SKATE_KEEPER_OD / 2, SKATE_KEEPER_W, color=C_CAR, axis="x"))
        P += axle("Keeper", kx, kx + SKATE_KEEPER_W, ry, kz)
    # Carriage plate — the ONE fabricated part, CARRIAGE_PLATE_W×H×T (×4 identical; Sheet E5 View A fab truth).
    # Z-DATUM = the keeper row (topmost feature, kz): the plate top sits CARRIAGE_PLATE_KEEPER_EDGE above it
    # and the plate extends DOWN CARRIAGE_PLATE_H toward the film corner — the SAME part at every corner.
    # At a TOP corner it grows INTO the film (not up past the rail), so it clears the ceiling. Centered on the
    # roller pair in Yd for the ≥2×Ø10 axle edge distance. Axle-retainer bolts drop DOWN through it (saddle-clamp).
    plate_top = zc + CARRIAGE_PLATE_TOP_Z
    plate_z0  = plate_top - CARRIAGE_PLATE_H
    plate_y0  = (RY[0] + RY[1]) / 2 - CARRIAGE_PLATE_W / 2
    P.append(draw.ruby_box(f"Carriage plate (bolted to skate axles){suffix}", inb - CARRIAGE_PLATE_T / 2, plate_y0, plate_z0, CARRIAGE_PLATE_T, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, color=C_CAR))
    P += guide_parts(cx, zc, cin, inb, ty + FP_SKATE_YC, suffix)
    # TOGGLE RAIL-BRAKE (fp-cam-clamp, 5128A63): base on the carriage-plate top; the hold-down arm reaches
    # OUTBOARD over the channel top flange + a UHMW pad presses DOWN on it (self-reacting against the Ø32
    # roller on the bottom flange). Thrown to lock depth for the shot + transport. One per braked corner (BL, BR, TR).
    if cin > 0 and zc > ov.C_HGT / 2:                      # TL: no rail brake — three brakes (BL, BR, TR) fix the plane
        return P
    tfz = zc + CD_BOT / 2                                  # top-flange top surface

    def seat_screws(xo, d, leg, y0, y1, tfz):
        """2× M4 flat-head (FP_BRAKE_SEAT_SCREW_L): head flush in the seat leg's rail-side face, into M4 tapped in the carriage plate (F3 View C)."""
        xh, L = xo + d * leg, FP_BRAKE_SEAT_SCREW_L
        return [draw.ruby_flat_head(f"Rail-brake seat screw M4 flat-head (flush){suffix} {k}", min(xh, xh - d * L), y, tfz - FP_BRAKE_SEAT_DROP + FP_BRAKE_SEAT_SCREW_UP,
                                    2, L, axis="x", head_end=1 if d > 0 else -1, color=C_STEEL, spec="92125A188")
                for k, y in enumerate((y0 + FP_BRAKE_SEAT_SCREW_END, y1 - FP_BRAKE_SEAT_SCREW_END))]
    if zc > ov.C_HGT / 2:                                  # TR: 50mm to the ceiling — a star knob with a force-limited pad
        sy = (RY[0] + RY[1]) / 2 + FP_RAIL_BRAKE_SPINDLE_DY
        padx = cx + cin * FP_RAIL_BRAKE_PAD_X
        xo = inb - cin * CARRIAGE_PLATE_T / 2
        d = -cin
        stop = tfz + FP_TR_BRAKE_STACK_H                       # stud tip when the hub bottoms on the ledge
        lt = stop + FP_TR_BRAKE_STUD                           # ledge top
        lb = lt - FP_TR_BRAKE_LEDGE_T
        ox = padx + d * FP_TR_BRAKE_LEDGE_OVER
        lg = FP_TR_BRAKE_LEG_T
        seat = [(xo, lt), (ox, lt), (ox, lb), (xo + d * lg, lb), (xo + d * lg, tfz - FP_BRAKE_SEAT_DROP), (xo, tfz - FP_BRAKE_SEAT_DROP)]
        P.append(draw.ruby_prism(f"TR brake seat 304 (6mm ledge, tapped M6){suffix}", seat, sy - FP_TR_BRAKE_SEAT_W / 2, FP_TR_BRAKE_SEAT_W, color=C_STEEL, axis="y"))
        P += seat_screws(xo, d, lg, sy - FP_TR_BRAKE_SEAT_W / 2, sy + FP_TR_BRAKE_SEAT_W / 2, tfz)
        cz0 = tfz + FP_TR_BRAKE_CUP_GAP
        ring = lambda r: [(padx + r * math.cos(math.radians(a)), sy + r * math.sin(math.radians(a))) for a in range(0, 360, 15)]
        P.append(draw.ruby_prism(f"TR brake spring cup 304 (welded under the ledge){suffix}", ring(FP_TR_BRAKE_CUP_OD / 2), cz0, lb - cz0,
                                 color=C_STEEL, holes=[(padx, sy, FP_TR_BRAKE_CUP_BORE / 2)]))
        P.append(draw.ruby_cylinder(f"TR brake pad UHMW (on the top flange){suffix}", padx, sy, tfz, FP_TR_BRAKE_SPRING_OD / 2, XSLIDE_UHMW_T, color=C_POLY, axis="z"))
        P.append(draw.ruby_cylinder(f"TR brake pressure disc 304{suffix}", padx, sy, tfz + XSLIDE_UHMW_T, FP_TR_BRAKE_SPRING_OD / 2, FP_TR_BRAKE_DISC_T, color=C_STEEL, axis="z"))
        dz = FP_TR_BRAKE_SPRING_H / FP_TR_BRAKE_SPRING_N
        for k in range(FP_TR_BRAKE_SPRING_N):
            P.append(draw.ruby_prism(f"TR brake disc spring DIN 2093 C 18x9.2x0.45 (≈{FP_TR_BRAKE_FORCE} N at the stop){suffix} {k + 1}", ring(FP_TR_BRAKE_SPRING_OD / 2),
                                     tfz + FP_TR_BRAKE_PAD_H + k * dz, dz, color="#6A6A72", holes=[(padx, sy, FP_TR_BRAKE_SPRING_ID / 2)]))
        P.append(draw.ruby_cylinder(f"TR brake thrust disc 304{suffix}", padx, sy, stop - FP_TR_BRAKE_DISC_T, FP_TR_BRAKE_SPRING_OD / 2, FP_TR_BRAKE_DISC_T, color=C_STEEL, axis="z"))
        P.append(draw.ruby_cylinder(f"TR brake star knob stud M6{suffix}", padx, sy, stop, 3, FP_TR_BRAKE_STUD, color=C_STEEL, axis="z"))
        P.append(draw.ruby_cylinder(f"TR brake star knob 2907T56 hub{suffix}", padx, sy, lt, 7, FP_TR_BRAKE_KNOB_H / 2, color="#2A2A2A", axis="z"))
        lobes = []
        for n in range(14):                                  # 7-lobe star outline
            r = FP_TR_BRAKE_KNOB_D / 2 if n % 2 == 0 else FP_TR_BRAKE_KNOB_D / 2 - 5
            t = math.radians(n * 360 / 14)
            lobes.append((padx + r * math.cos(t), sy + r * math.sin(t)))
        P.append(draw.ruby_prism(f"TR brake star knob 2907T56{suffix}", lobes, lt + FP_TR_BRAKE_KNOB_H / 2, FP_TR_BRAKE_KNOB_H / 2, color="#2A2A2A"))
        return P
    # 5128A63 to its drawing, turned to run ALONG the rail: base on a 304 seat angle off the plate's outboard face
    # (ledge FP_RAIL_BRAKE_LEDGE_H over the flange), spindle (M4, lengthened) down to the flange, handle pointing toward the pinhole.
    IN = 25.4
    padx = cx + cin * FP_RAIL_BRAKE_PAD_X                  # spindle over the (inboard part of the) top flange
    sy = (RY[0] + RY[1]) / 2 + FP_RAIL_BRAKE_SPINDLE_DY    # spindle Y
    xo = inb - cin * CARRIAGE_PLATE_T / 2                  # plate outboard face
    bw, bl, bt = FP_CLAMP_BASE_W, FP_CLAMP_BASE_L, FP_CLAMP_BASE_T   # base width (X) × length (Y) × thickness
    by0, by1 = sy - 0.75 * IN - bl, sy - 0.75 * IN         # base Y span (toward the pinhole from the spindle)
    bb = tfz + FP_RAIL_BRAKE_LEDGE_H                       # base underside = seat-ledge top
    d = -cin                                               # outboard direction (toward the rail)
    ox = padx + d * bw / 2                                 # base outboard edge X
    st = FP_BRAKE_SEAT_T                                   # seat angle thickness (1/8in)
    le = xo + d * FP_BRAKE_SEAT_LEG                         # ledge outboard edge: the 1½in leg uncut
    seat = [(xo, bb), (le, bb), (le, bb - st), (xo + d * st, bb - st), (xo + d * st, tfz - FP_BRAKE_SEAT_DROP), (xo, tfz - FP_BRAKE_SEAT_DROP)]
    P.append(draw.ruby_prism(f"Rail-brake seat angle 304 (on the plate face){suffix}", seat, by0 - 2, bl + 4, color=C_STEEL, axis="y"))
    P += seat_screws(xo, d, st, by0 - 2, by1 + 2, tfz)
    P.append(draw.ruby_box(f"Rail-brake toggle clamp base (5128A63){suffix}", padx - bw / 2, by0, bb, bw, bl, bt, color=C_CLAMP))
    for dx in (-7.5, 6.0):
        P.append(draw.ruby_box(f"Rail-brake toggle clamp bracket (5128A63){suffix} {dx:+.0f}", padx + dx, by0 + 3, bb + bt, 1.5, bl - 6, 0.75 * IN - bt, color=C_CLAMP))
    P.append(draw.ruby_box(f"Rail-brake toggle clamp hold-down arm{suffix}", padx - 3, by0 + bl / 2, bb + 13, 6, sy + 4 - (by0 + bl / 2), 2.5, color=C_CLAMP))
    sp_bot = tfz + 4
    P.append(draw.ruby_cylinder(f"Rail-brake toggle clamp spindle M4 (lengthened){suffix}", padx, sy, sp_bot, 2, bb + 0.87 * IN - sp_bot, color=C_STEEL, axis="z"))
    for nz in (bb + 15.5, bb + 10.5):
        P.append(draw.ruby_cylinder(f"Rail-brake toggle clamp spindle nut M4{suffix} {nz:.0f}", padx, sy, nz, 3.5, 2.5, color=C_STEEL, axis="z"))
    P.append(draw.ruby_cylinder(f"Rail-brake toggle clamp spindle tip cap (neoprene){suffix}", padx, sy, tfz, 4.5, 4, color="#2A2A2A", axis="z"))
    hy0, hy1 = by0 + bl / 2, sy - 2.71 * IN + 4.7          # handle: pivot over the base → tip toward the pinhole
    P.append(draw.ruby_prism(f"Rail-brake toggle clamp handle{suffix}", [(hy0, bb + 15), (hy1, bb + 22), (hy1, bb + 25.5), (hy0, bb + 19)],
                             padx - 4, 8, color=C_CLAMP, axis="x"))
    return P


def corner(tag, cx, fz, zc, cin, side, keep="all"):
    """One corner on a 6061 Al U-channel depth rail. BOTH web-vertical: BOTTOM weight, TOP guide (captured skate).
      cx = corner X   fz = film-corner Z   zc = rail web-centre Z   cin = +1 (left) / -1 (right)
      side = 'L' drop-in (stub + welded bridge + removable + support + pinhole gusset) / 'R' flanged.
      keep = 'all' (default — every part, byte-identical to before) / 'removable' (only the transport lift-out:
             the REMOVABLE rail section + its welded bridge) / 'fixed' (everything else). The split lets the
             lighttrap model put the removable in its Panel-Swing DC child (hides on swing) and the rest in a
             static component, while overview/walkway/water take the whole corner ('all')."""
    P = []
    ty = FP_Y_PARK                                       # film-plane assembly parked forward (display); rails don't use ty
    is_bot = fz < ov.C_HGT / 2
    fcx = cx + cin * FILM_INSET                          # film-plane corner (frame heel)
    sp = corner_slide_parts(cx, fcx, fz, cin, is_bot, ty, zc)  # SHARED corner assembly (slides/U-joint/stubs) — single source
    # BOTH corners web-vertical now — same rail + captured skate; only the Z position + stack direction differ.
    rail = lambda nm, y0, yl, al=None, cope=(0, 0): channel_v(nm, cx, zc, y0, yl, tag, cin, al, cope)
    sec_h, chan_w = CD_BOT, CW_BOT
    botf = zc - sec_h / 2                                # section bottom Z
    splice_z = botf - 12                                 # length splice on the outboard web-back (both)

    # ── U-CHANNEL DEPTH RAIL ──
    if side == "R":                                     # RIGHT: continuous, flanged wall-to-wall
        if is_bot:                                       # BOTTOM-RIGHT (BR): combined corner plates at both walls
            cp_t = WALKWAY_WIDE_BRACKET_T                # the combined corner plate on the wall — the rail END butts its inboard face
            P += rail("U-rail (on its seat)", cp_t, ov.C_WID - 2 * cp_t)
            for y0, din in ((cp_t, 1), (ov.C_WID - cp_t, -1)):   # 2× M8 flat-head DOWN through the bottom flange (flush), tapped into the 12mm seat
                for dy in FP_BR_SEAT_SCREW_YD:
                    P.append(draw.ruby_flat_head(f"BR rail screw M8 flat-head (flush) {tag} {int(y0)} {dy}", cx, y0 + din * dy, botf + HB_T - 12, 4, 12, axis="z", head_end=1, color=C_STEEL, spec="92125A280"))
        else:                                            # TOP-RIGHT (TR): budgeted wall-seat saddle at BOTH walls; the rail
            # ENDS butt the saddle upstands — no end flange — and are coped under the container's top side rails
            k = FP_RAIL_COPE_YD - FP_SADDLE_RAIL_END
            P += rail("U-rail (FLANGED)", FP_SADDLE_RAIL_END, ov.C_WID - 2 * FP_SADDLE_RAIL_END, cope=(k, k))
            # the gimbal now sits INBOARD at the frame corner (fcx), clear of the wall saddle — so the far
            # seat no longer needs the input-stub cope nor the gusset notch the OLD outboard gimbal forced.
            P.append(film_plane_saddles({tag: (cx, zc)}))
    else:                                              # LEFT: parking stub + removable + welded bridge + support + gusset
        yf = ov.C_WID - FP_RAIL_END_FLANGE_T             # far flange inner face — the stub's end butts it
        P += rail("U-rail STUB (fixed, parks corner)", LEFT_CUT_YD, yf - LEFT_CUT_YD, cope=(0, 0 if is_bot else FP_RAIL_COPE_YD - FP_RAIL_END_FLANGE_T))
        P += rail("U-rail REMOVABLE (out for transport)", FP_SADDLE_RAIL_END, LEFT_CUT_YD - FP_SADDLE_RAIL_END, 0.30,   # near end butts the saddle upstand
                  cope=(0 if is_bot else FP_RAIL_COPE_YD - FP_SADDLE_RAIL_END, 0))
        # the bridge is WELDED to the REMOVABLE beam and LAPS + BEARS on the stub (weight rides the bridge,
        # not the screw); a retaining SCREW into the STUB just holds it — drops straight in, then lock
        # BRIDGE welded to the REMOVABLE bears ON TOP of the stub (gravity-held) + a locating PIN (flush to the
        # inner-rail top) + a short bottom support bridge (~64mm) — web-vertical, SAME both corners.
        # LEFT lift-out (2026-12-13; both rails): nothing on the top flange (the rail brake passes the joint). A 304 L
        # bracket bolted under the STUB laps under the REMOVABLE's end and carries it; one M6 thumb screw up through its
        # bottom leg (into an M6 thread tapped in the removable's bottom flange) ties them — no tools, no far dowel
        # (the near-end dowels locate the section).
        web_out = cx - CW_BOT / 2                      # the web's outer (cargo-door-side) face
        lt = FP_LIFT_L_T
        ly0, ly1 = LEFT_CUT_YD + FP_LIFT_L_YD[0], LEFT_CUT_YD + FP_LIFT_L_YD[1]
        P.append(draw.ruby_prism(f"Rail joint L bracket 304 (thumb screw) {tag}",
                 [(web_out - lt, botf - lt), (web_out - lt + FP_LIFT_L_W, botf - lt), (web_out - lt + FP_LIFT_L_W, botf), (web_out, botf),
                  (web_out, botf + FP_LIFT_L_UP - lt), (web_out - lt, botf + FP_LIFT_L_UP - lt)], ly0, ly1 - ly0, color=C_STEEL, axis="y"))
        for by in FP_BRIDGE_SCREW_YD_BOT:              # L bracket → STUB: M6 flat-head DOWN from inside the stub (flush on the track), into taps in the L leg
            P.append(draw.ruby_flat_head(f"Bridge screw M6 flat-head (flush) {tag} {by}", cx, LEFT_CUT_YD + by, botf + HB_T - FP_BRIDGE_SCREW_L, 3, FP_BRIDGE_SCREW_L, axis="z", head_end=1, color=C_STEEL, spec="93395A354"))
        tx_, ty_ = cx + FP_LIFT_FAR_THUMB_X, LEFT_CUT_YD + FP_LIFT_THUMB_YD      # vertical: up through the L's bottom leg into the tapped bottom flange
        P.append(draw.ruby_cylinder(f"Rail joint thumb screw M6 knob 96016A501 (under the L) {tag}", tx_, ty_, botf - lt - FP_LIFT_THUMB_HEAD_H,
                                    FP_LIFT_THUMB_HEAD_D / 2, FP_LIFT_THUMB_HEAD_H, color="#2A2A2A", axis="z"))
        P.append(draw.ruby_cylinder(f"Rail joint thumb screw M6 stud {tag}", tx_, ty_, botf - lt, 3, FP_LIFT_THUMB_L, color=C_STEEL, axis="z"))   # tip 1.4mm under the roller track
        # No floor post at the cut: the stub is cantilevered off the far wall by this flange — screwed down to a gusseted
        # seat welded to it — and the removable's end rests on the L bracket under the stub. The pivot post beside it
        # carries no rail load; a post at the cut would foul the sliding carriage.
        # Flange + EXTERIOR plate share one outline and 4× M12 pattern, tops level with the coped TL rail (FP_JOINT_TOP_H);
        # the head-side bolts are held with an open-end wrench (the pivot roof bracket's cap stands close in front, TL).
        jt = botf + FP_JOINT_TOP_H
        fx0, fw, fl_z0 = cx + FP_FAR_FLANGE_X[0], FP_FAR_FLANGE_X[1] - FP_FAR_FLANGE_X[0], jt - FP_FAR_FLANGE_H
        P.append(draw.ruby_box(f"Rail far flange {tag}", fx0, yf, fl_z0, fw, FP_RAIL_END_FLANGE_T, FP_FAR_FLANGE_H, color=C_CROSS))
        P.append(draw.ruby_box(f"Rail far flange seat {tag}", cx - FP_STUB_SEAT_W / 2, yf - FP_STUB_SEAT_L, botf - FP_CORNER_SEAT_T,
                               FP_STUB_SEAT_W, FP_STUB_SEAT_L, FP_CORNER_SEAT_T, color=C_STEEL))
        _fp_t = ov.FP_CORNER_SEAT_PLATE_T
        zg = botf - FP_CORNER_SEAT_T
        P.append(draw.ruby_prism(f"Rail far flange gusset {tag}", [(yf, zg), (yf - FP_STUB_SEAT_L, zg), (yf, zg - FP_STUB_GUSSET_H)],
                                 cx - _fp_t / 2, _fp_t, color=C_STEEL, axis="x"))
        for dy in FP_BR_SEAT_SCREW_YD:                 # stub → seat: 2× M8 flat-head DOWN through the bottom flange (flush), tapped into the seat
            P.append(draw.ruby_flat_head(f"Rail far flange seat screw M8 flat-head (flush) {tag} {dy}", cx, yf - dy, botf + HB_T - 12, 4, 12, axis="z", head_end=1, color=C_STEEL, spec="92125A280"))
        P.append(draw.ruby_box(f"FP far-left EXT plate {tag}", fx0, ov.C_WID + ov.WALL_T, fl_z0, fw, FP_FAR_EXT_T, FP_FAR_FLANGE_H, color=C_STEEL))
        for dx in FP_FAR_BOLT_X:
            for bz in (jt - FP_JOINT_BOLT_EDGE - FP_FAR_BOLT_DZ, jt - FP_JOINT_BOLT_EDGE):
                P.append(draw.ruby_bolt(f"FP far-left bolt M12 {tag} X{int(cx + dx)} Z{int(bz)}", cx + dx, yf, bz, FP_RAIL_END_FLANGE_T + ov.WALL_T, axis="y", color=C_STEEL, head="base", nut=None, spec="91280A727", washers=(1, 0), washer_spec="91166A290", lock_spec="91202A246"))   # head + split + flat washer INSIDE, threaded into the exterior plate
        # WALL-SEAT SADDLES restored at BOTH left ends (items 330/336): the budgeted ICP-11 saddle
        # (back + exterior plate + seat + gusset + 4× M12 + M8 thumb-screw) the fpm redesign had dropped,
        # leaving a bare gusset/seat block with no wall fixing. Single-sourced from film_plane_saddles
        # (draws near Yd0 + far C_WID walls); the web-vertical rail bears on the seat's container-facing
        # projection (336), and the through-bolted interior+exterior plates are the standard wall fixing
        # (330). BOM unchanged — parts.py already carries these ends in the 4-saddle wall-seat-saddle line.
        P.append(film_plane_saddles({tag: (cx, zc)}, walls=(0,), liftout=(tag,)))
  # NEAR (pinhole-wall) only — the far end is the pivot post

    # ── RACK-BACK HARD STOP (F2 Detail S): 6061 block across the channel at the far end, UHMW face toward the pinhole at
    #    FP_RACK_STOP_YD — the carriage plate's far edge bears on it at FP_Y (the focus datum). 2× M3 flat-head from the web's
    #    outer face, head flush, into the block end. ──
    wi = cx - cin * (FP_RAIL_FLANGE / 2 - FP_RAIL_WEB_T)          # web inner face
    wo = cx - cin * FP_RAIL_FLANGE / 2                             # web outer face
    sx0 = min(wi, wi + cin * FP_RACK_STOP_L)
    sz0 = zc + FP_RACK_STOP_ZC - FP_RACK_STOP_H / 2      # raised: the load rollers pass beneath, the far-left M12 heads stay above
    P.append(draw.ruby_box(f"Rack-back stop UHMW face {tag}", sx0, FP_RACK_STOP_YD, sz0, FP_RACK_STOP_L, XSLIDE_UHMW_T, FP_RACK_STOP_H, color=C_POLY))
    P.append(draw.ruby_box(f"Rack-back stop block 6061 {tag}", sx0, FP_RACK_STOP_YD + XSLIDE_UHMW_T, sz0, FP_RACK_STOP_L, FP_RACK_STOP_T, FP_RACK_STOP_H, color=C_CAR))
    sl = FP_RACK_STOP_SCREW_L
    for k, dz in enumerate((-FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_SCREW_DZ)):
        P.append(draw.ruby_flat_head(f"Rack-back stop screw M3 flat-head (flush) {tag} {k}", min(wo, wo + cin * sl), FP_RACK_STOP_YD + XSLIDE_UHMW_T + FP_RACK_STOP_T / 2,
                                     zc + FP_RACK_STOP_ZC + dz, 1.5, sl, axis="x", head_end=-1 if cin > 0 else 1, color=C_STEEL, spec="92125A130"))

    # ── SKATE + TOGGLE RAIL-BRAKE — captured Ø32 rollers / Ø10 axles / Ø20 keepers / carriage plate +
    # retainer bolts + cam-clamp (5128A63). SINGLE source shared with the Movement scene. ──
    mech0 = len(P)                                       # rails + seats above; the corner mechanism below
    P.extend(corner_skate_parts(cx, zc, fz, cin, ty, f" {tag}"))

    # ── mechanism, inboard: Z slide (tilt) → X slide (swing) → U-joint → the FILM-PLANE CORNER ──
    # The cross-slides sit on the BACKING side of the film plane (Yd > FP_Y) so the frame SITS ON them — the
    # muslin-clamp perp leg projects the other way (toward the pinhole), so nothing is drawn through the slides.
    # muslin-clamp perp leg projects the other way (toward the pinhole). Green Z / purple X ways, U-joint +
    # stubs + spin bushing + collar, 304 corner plate, and the frame-corner bolt are the SHARED assembly
    # (corner_slide_parts) — the single source these + the Movement + whole-plane scenes all draw from
    # (hoisted to the top of corner() so the TR saddle can cope to the input stub).
    P.append(emit_slide(f"Vertical Z slide rail (TILT, green) {tag}", sp["green"]))
    P.append(emit_slide(f"Horizontal X slide rail (SWING, purple; J2 welded to the Z carriage) {tag}", sp["purple"]))
    if sp.get("rod_end"):
        P.extend(emit_slide(f"{lbl} {tag}", q) for lbl, q in joint_side(sp) + frame_side(sp))
        P.append(emit_slide(f"{sp['rod_end'][2][0]} {tag}", sp["rod_end"][2][1], alpha=0.6))
    else:
        P.append(emit_slide(f"U-joint output yoke (Belden SSNBUJ750x3/8KB) {tag}", sp["ujoint_out"]))
        P.append(emit_slide(f"U-joint input yoke (Belden SSNBUJ750x3/8KB) {tag}", sp["ujoint_in"]))
        P.append(emit_slide(f"Input stub 3/8 (X slide → U-joint) {tag}", sp["input_stub"]))
        P.append(emit_slide(f"Spin bushing 3/8in flanged polymer (input stub turns in the hanger) {tag}", sp["spin_bush"]))
    P.append(emit_slide(f"X-carriage hanger 304 3/8in plate (spin bushing → X carriage) {tag}", sp["hanger"]))
    P.extend(emit_slide(f"Hanger bolt M5 flat-head (countersunk) → X carriage {tag}", hb) for hb in sp["hanger_bolts"])
    if not sp.get("rod_end"):
        P.append(emit_slide(f"Shaft collar 3/8in 6462K14 (retains the input stub) {tag}", sp["collar"]))
    P.append(emit_slide(f"X (swing) carriage (on the purple bar) {tag}", sp["x_carriage"]))
    P.append(emit_slide(f"Z (tilt) carriage (on the green bar) {tag}", sp["z_carriage"]))
    P.extend(emit_slide(f"X (swing) carriage lock lever M6 {tag}", t) for t in sp["x_lock"])
    P.extend(emit_slide(f"Z (tilt) carriage lock lever M6 {tag}", t) for t in sp["z_lock"])
    P.extend(emit_slide(f"X-carriage hanger spin lock (none) {tag}", t) for t in sp["spin_lock"])
    P.append(emit_slide(f"Z-bar spacer J1 (carriage plate → green bar) {tag}", sp["z_spacer"]))
    P.extend(emit_slide(f"J1 screw M8 flat-head (plate → spacer, flush) {tag}", q) for q in sp.get("j1_screws", []))
    P.extend(emit_slide(f"Z-bar screw M6 flat-head (bar → spacer, flush) {tag}", q) for q in sp.get("zbar_screws", []))
    P.extend(emit_slide(f"{'Z-way' if k < 2 else 'X-way'} stop set screw M6 {tag} {k}", q) for k, q in enumerate(sp["stops"]))
    P.extend(emit_slide(f"X carriage gib set screw M6 {tag} {k}", q) for k, q in enumerate(sp["gib_screws"]))
    if not sp.get("rod_end"):
        P.append(emit_slide(f"Output stub 3/8 (U-joint → corner plate) {tag}", sp["output_stub"]))
    P.append(emit_slide(f"Corner plate 304 SS (U-joint mount — angle frame → U-joint) {tag}", sp["corner_plate"]))
    P.extend(emit_slide(f"Frame-corner bolt M6 J5 (angle frame → corner plate) {tag}", fb) for fb in sp["frame_bolts"])
    if keep in ("mech", "rails"):                        # standalone model: mechanism vs rails on separate tags
        return "\n".join(P[mech0:] if keep == "mech" else P[:mech0])
    if keep != "all":
        # the transport lift-out = the REMOVABLE rail section + its welded bridge (both carry "REMOVABLE"
        # in the part NAME); everything else (stub, carriage/skate/U-joint, support brackets, gussets,
        # splices, wall hangers) is FIXED and STAYS in the transport position. Match the grp.name ONLY —
        # matching the whole ruby drags in any part that references a shared MATERIAL named after a removable.
        name_rx = re.compile(r'grp\.name = "([^"]*)"')
        # The far-left wall bracket (far flange, seat, exterior plate, bolts) carries the STUB, so it stays with it.
        _REM = ("REMOVABLE",
                "(removable web")   # lift-out hardware ON the removable section — out with it
        is_rem = lambda s: any(any(k in n for k in _REM) for n in name_rx.findall(s))
        P = [p for p in P if (is_rem(p) if keep == "removable" else not is_rem(p))]
    return "\n".join(P)


CORNER_ARGS = [("BL", X_L, PZ0, PZ_HB_BOT, +1, "L"),   # bottom-left  — web-vertical (weight), drop-in
               ("BR", X_R, PZ0, PZ_HB_BOT, -1, "R"),   # bottom-right — web-vertical (weight), flanged (IBC plate)
               ("TL", X_L, PZ1, PZ_HB_TOP, +1, "L"),   # top-left     — web-vertical guide, drop-in
               ("TR", X_R, PZ1, PZ_HB_TOP, -1, "R")]   # top-right    — web-vertical guide, flanged


def corners():
    """The four corner MECHANISMS (skate, carriage, cross-slides, rod end, gusset, locks) — no rails."""
    return "\n".join(corner(*a, keep="mech") for a in CORNER_ARGS)


DISPLAY_GAP_X, DISPLAY_GAP_Z = 1000, 1300                # corner-point spacing in the compact display copy


def corner_display():
    """Display-only copy of the four mechanisms slid together (X and Z) so the 'Corner mechanisms' scene orbits
    easily. Names carry '(Movement display)' so the clash checkers skip them, like the Movement demos."""
    xm, zm = (X_L + X_R) / 2, (PZ0 + PZ1) / 2
    out = []
    for tag, cx, fz, zc, cin, side in CORNER_ARGS:
        dx = (xm - cin * DISPLAY_GAP_X / 2) - cx
        dz = (zm + (DISPLAY_GAP_Z / 2 if fz > zm else -DISPLAY_GAP_Z / 2)) - fz
        body = corner(f"{tag} (Movement display)", cx, fz, zc, cin, side, keep="mech")
        out.append(f'''  defn = model.definitions.add("Corner display {tag}")
  ents = defn.entities
{body}
  inst = entities.add_instance(defn, Geom::Transformation.translation(Geom::Vector3d.new({draw.mm(dx)}, 0, {draw.mm(dz)})))
  inst.name = "Corner display {tag}"
  inst.layer = model.layers["Corner Display"]
''')
    return "\n".join(out)


def rails():
    """The four depth rails + seats, bridges and saddles the corners ride on, and a faint floor."""
    P = [corner(*a, keep="rails") for a in CORNER_ARGS]
    # faint floor so the rails read as mounted structure (no ceiling slab — it hides the plane in the Overview)
    P.append(draw.ruby_box("Floor", X_L - 250, 0, -12, (X_R - X_L) + 500, FP_Y + 250, 12, color=C_STEEL, alpha=0.05))
    return "\n".join(P)


def film_plane():
    # The film plane is NOT a bare sheet butted to the corner brackets. It is a rigid ACM BACKING captured in a
    # 2x2 6061 Al angle PERIMETER FRAME (plain 6061-T6, 2"×2"×1/8" — an EXPENDABLE part; plain Al in the
    # splash-not-immersed cyanotype zone, replaced on pitting, chosen over 304 SS for weight + cost):
    # the ACM seats against the frame's in-plane leg; the muslin is held on the ACM by magnets on a receptive strip; and
    # the frame's four CORNERS bolt onto the frame
    # 304 SS corner plates — which carry it through the U-joint to the cross-slides. So the load path is
    # ACM → angle frame → 304 SS corner plate → U-joint, never a butt joint. The corner plate is STEEL
    # (not the expendable 6061 angle): the U-joint funnels the corner load into a few bolts, too concentrated
    # for aluminum — 304 SS for strength + a galvanic/wet-zone match to the 303 SS U-joint.
    AL, AT = 50, 3                                # 2x2 angle leg / wall
    yperp = FP_Y_PARK - AL                        # perp leg projects toward the pinhole (muslin side) — parked
    yin = FP_Y_PARK - AT                          # in-plane leg lies against the ACM front face — parked
    P = [
        # ACM rigid backing (ghost) on the IMAGE side of the in-plane leg, inside the upstands (Sheets F8 / E9 View A);
        # the corner gussets are on the leg's far side
        # two layers, so the relief holes at the J5 screw tips stay blind: whole image side, drilled back
        draw.ruby_box("Film-plane ACM backing (ghost)", FCX_L + AT, yin - DIBOND_T, PZ0 + AT, FP_W_CORNER - 2 * AT, DIBOND_T - FP_J5_RELIEF_DEPTH,
                    PZ1 - PZ0 - 2 * AT, color=C_PANEL, alpha=0.14),
        draw.ruby_box("Film-plane ACM backing, back face with the J5 relief holes (ghost)", FCX_L + AT, yin - FP_J5_RELIEF_DEPTH, PZ0 + AT, FP_W_CORNER - 2 * AT,
                    FP_J5_RELIEF_DEPTH, PZ1 - PZ0 - 2 * AT, color=C_PANEL, alpha=0.14, hole_axis="y",
                    holes=[(x0 + cin * u, z0 + sz * v, FP_J5_RELIEF_D / 2) for x0, cin in ((FCX_L, 1), (FCX_L + FP_W_CORNER, -1)) for z0, sz in ((PZ0, 1), (PZ1, -1))
                           for p in (CORNER_PLATE_HOLE_P0, CORNER_PLATE_HOLE_P0 + CORNER_PLATE_HOLE_SP) for u, v in ((p, CORNER_PLATE_HOLE_EDGE), (CORNER_PLATE_HOLE_EDGE, p))]),
        # 2x2 6061 Al angle perimeter frame — top / bottom (perp leg + in-plane leg = an L)
        draw.ruby_box("Film frame 2x2 6061 Al angle — top (upstand / muslin spring clip)", FCX_L, yperp, PZ1 - AT, FP_W_CORNER, AL, AT, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — top (in-plane leg / ACM seat)", FCX_L, yin, PZ1 - AL, FP_W_CORNER, AT, AL, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — bottom (upstand / muslin spring clip)", FCX_L, yperp, PZ0, FP_W_CORNER, AL, AT, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — bottom (in-plane leg / ACM seat)", FCX_L, yin, PZ0, FP_W_CORNER, AT, AL, color=C_FRAME),
        # left / right
        draw.ruby_box("Film frame 2x2 6061 Al angle — left (upstand / muslin spring clip)", FCX_L, yperp, PZ0, AT, AL, PZ1 - PZ0, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — left (in-plane leg / ACM seat)", FCX_L, yin, PZ0, AL, AT, PZ1 - PZ0, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — right (upstand / muslin spring clip)", FCX_R - AT, yperp, PZ0, AT, AL, PZ1 - PZ0, color=C_FRAME),
        draw.ruby_box("Film frame 2x2 6061 Al angle — right (in-plane leg / ACM seat)", FCX_R - AL, yin, PZ0, AL, AT, PZ1 - PZ0, color=C_FRAME),
    ]
    # ACM → frame: flat heads flush in the image face, nylocs behind the in-plane leg — top + both sides
    top = [("top", FCX_L + s, PZ1 - FP_ACM_SCREW_IN) for s in fp_acm_screw_xs(FP_W_CORNER)]
    sides = [(nm, x, PZ0 + s) for nm, x in (("left", FCX_L + FP_ACM_SCREW_IN), ("right", FCX_R - FP_ACM_SCREW_IN))
             for s in fp_acm_screw_xs(PZ1 - PZ0)]
    for k, (nm, x, z) in enumerate(top + sides, 1):
        P.append(draw.ruby_bolt(f"Film-plane ACM screw M4 {nm} {k}", x, yin - DIBOND_T, z, DIBOND_T + AT, axis="y", color=C_STEEL,
                                spec="92010A222", nut_spec="93625A150"))
    return "\n".join(P)


def pinhole():
    # Pinhole WALL removed (2026-07-17) — the full-width ghost plane made orbiting awkward;
    # the aperture marker + light cone still fix the pinhole in space.
    P = [
        draw.ruby_box("Pinhole aperture", PH_X - 11, -18, PH_Z - 11, 22, 22, 22, color="#101014"),
    ]
    corners_xyz = [(FCX_L, PZ1), (FCX_R, PZ1), (FCX_L, PZ0), (FCX_R, PZ0)]
    rays = "\n".join(
        f'  ents.add_edges(Geom::Point3d.new({draw.mm(PH_X)}, {draw.mm(0)}, {draw.mm(PH_Z)}), '
        f'Geom::Point3d.new({draw.mm(x)}, {draw.mm(FP_Y_PARK)}, {draw.mm(z)}))'
        for x, z in corners_xyz)
    P.append("  # light cone — pinhole → 4 panel corners\n" + rays + "\n")
    return "\n".join(P)


def labels():
    L = []
    def txt(s, x, y, z, vx, vy, vz):
        L.append(f'''
tt = entities.add_text("{s}", Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)}), Geom::Vector3d.new({draw.leader_vec(vx, vy, vz)}))
tt.layer = model.layers["Labels"] rescue nil''')

    def txt_on(s, part, vx, vy, vz):
        L.append("\n" + draw.ruby_part_label(part, s, vx, vy, vz))
    txt("PINHOLE (far wall) — the film plane faces it across the throw", PH_X, 0, PH_Z, 60, -50, 30)
    txt_on(f"Film plane {FP_W_CORNER} x {PZ1 - PZ0} (edges seated in the carriers; bottom @Z{PZ0} above walkway, weight on the bottom rail; top = light guide only)", "Film frame 2x2 6061 Al angle — top (in-plane leg / ACM seat)", 60, 45, 20)
    txt_on("TOP pair vs BOTTOM pair depth = TILT", "Welded bridge (welded to REMOVABLE, bears on stub, ON TOP) TL", -60, -40, 30)
    txt_on("LEFT pair vs RIGHT pair depth = SWING", "U-joint (Belden SSNBUJ750x3/8KB, setscrew) BR", 60, 40, -20)
    txt("UPPER rails (ceiling) — TOP corners hang (tension)", 2400, FP_Y - 350, CH, 45, -40, 12)
    txt("LOWER rails (floor) — BOTTOM corners bear (compression)", 2400, FP_Y - 350, 0, 45, -40, -12)
    # one corner (BL) annotated with the three slides + joint
    txt_on("DEPTH slide (Y, GREY) — drives tilt + swing", "U-rail STUB (fixed, parks corner) web BL", -55, -40, -10)
    txt_on("VERTICAL slide (Z, GREEN) — absorbs TILT", "Vertical Z slide rail (TILT, green) BL", -60, -40, 10)
    txt("HORIZONTAL slide (X, PURPLE) — absorbs SWING", X_L + 120, FP_Y, PZ0 + 10, 55, -40, 5)
    txt_on("U-joint (tilt + swing, twist locked)", "U-joint (Belden SSNBUJ750x3/8KB, setscrew) BL", -55, -45, 15)
    txt_on("Spin bushing + collar — the U-joint input stub turns in the hanger (twist axis)", "Spin bushing 3/8in flanged polymer (input stub turns in the hanger) BL", 55, 45, -14)
    return "\n".join(L)


def context():
    """The real supports the corner mechanism lands on — reused verbatim from the overview
    (same global coords): the perimeter walkway (its Z140 deck is the hard floor under the
    bottom edge), the right-walkway cantilever + IBC-corridor cantilever arms, the IBC deep-box
    restraint frame (beams). Lets the corner be judged against its real clearances (esp. the
    walkway hard floor at the bottom) instead of in isolation. Totes omitted — frame/beams only."""
    def s(x):
        return x if isinstance(x, str) else "\n".join(x)
    return "\n".join([
        s(wm.walkways(include_right=True)),                              # decks + right cantilever rectangle + IBC arms
        s(wm.fp_combined_corner_plates()),                               # BR rail + right-beam combined plates
        s(cp.frame()),                                                   # IBC corridor deep-box frame (beams)
        s(cp.tote_restraint()),                                          # IBC tote restraint (beams)
    ])


CORNER_SPEC = {  # cx, zc(rail web Z), fz(film-corner Z), cin(+left/-right), fcx(film corner X), is_bot
    "BL": (X_L, PZ_HB_BOT, PZ0, +1, FCX_L, True),
    "BR": (X_R, PZ_HB_BOT, PZ0, -1, FCX_R, True),
    "TL": (X_L, PZ_HB_TOP, PZ1, +1, FCX_L, False),
    "TR": (X_R, PZ_HB_TOP, PZ1, -1, FCX_R, False),
}
SWING_CORNERS = {"BR", "TR"}  # these demo a SWING (rotz, yaw about the vertical axis) instead of a TILT (rotx)
MOVEMENT_TWO_WAY = {"BL", "TL", "BR", "TR"}  # all cycle 0 -> +1 -> -1 (toward pinhole, then toward the far wall)
# Movement is a SCHEMATIC demo scene — the real corners are 4.5 m apart, so the right-side corners are
# DISPLAY-SHIFTED left to sit beside the left ones (reduce the L↔R gap). Edit the target X to taste.
MV_TARGET_X = {"BR": 2200, "TR": 2200}


def movement(corner="BL", two_way=False):
    """One 'Movement' scene corner — the cross-slide OPERATING on a CLICK.
    PHASE 1 (drive 0->0.5): the carriage rolls FORWARD in Y + the panel TILTS about the U-joint (far edge
    toward the pinhole). PHASE 2 (0.5->1): the U-joint + panel DEPLOY by sliding along the GREEN (Z) slide
    (bottom corners slide UP, top corners slide DOWN). On the Movement tag. Bottom = web-vertical weight
    channel + load rollers; top = same captured skate (guide). Panel/tilt mirror by corner.
    Returns (static, carriage, float, panel, pivot, dy_fwd, deploy, tilt, anchor)."""
    ty = FP_Y
    AL, AT = 50, 3                                     # 2x2 angle leg / wall (match film_plane())
    yperp, yin = FP_Y - AL, FP_Y - AT                  # perp leg (muslin side) / in-plane leg (ACM seat)
    plen = 720
    dy_fwd = 320
    cx, zc, fz, cin, fcx, is_bot = CORNER_SPEC[corner]
    xdisp = (MV_TARGET_X[corner] - cx) if corner in MV_TARGET_X else 0   # schematic display shift (reduce L↔R gap)
    cx += xdisp
    fcx += xdisp
    sz = 1 if is_bot else -1
    swing_corner = corner in SWING_CORNERS             # SWING (rotz yaw) vs TILT (rotx) demo
    rot_attr = "rotz" if swing_corner else "rotx"
    rot_val = 30 if swing_corner else sz * 30          # PHASE 1 far edge toward the pinhole (-Y)
    # PER SHEET 3: tilt/swing is DRIVEN by the depth (Y) ROLL; the green Z / purple X cross-slides only take
    # up a SMALL foreshortening. So the roll is the star and the cross-slide floats just FORESHORTEN mm
    # (TILT → GREEN Z; SWING → PURPLE X, inboard so the ACM clears the corner beam).
    FORESHORTEN = 50
    deploy = (cin * FORESHORTEN) if swing_corner else (sz * FORESHORTEN)
    # tilt about the U-JOINT CENTRE (not the film corner) so the frame + corner plate stay JOINED through the
    # tilt. U-joint box = (cx-12, ty-4, fz-14, 24³) → centre = (cx, ty+8, fz-2).
    pivot = (fcx + cin * FP_UJ_INSET, ty + CORNER_PLATE_T + 1 + UJOINT_LEN / 2, fz + sz * FP_UJ_INSET)   # the U-joint centre (corner_slide_parts)
    px, py, pz = pivot
    # Per Sheet E5 EACH corner carries BOTH cross-slides (green Z + purple X). The ACTIVE one (green for tilt,
    # purple for swing) is the base WAY the stack floats along; the OTHER rides the stack. Both come from the
    # SHARED corner_slide_parts (single source with corner() + the whole-plane scenes).
    sp = corner_slide_parts(cx, fcx, fz, cin, is_bot, FP_Y, zc)
    green_way = "\n".join([emit_slide(f"Vertical Z cross-slide (TILT, green) (Movement {corner})", sp["green"]),
                           emit_slide(f"Z-bar spacer J1 (Movement {corner})", sp["z_spacer"])])
    purple_way = "\n".join([emit_slide(f"Horizontal X cross-slide (SWING, purple) (Movement {corner})", sp["purple"]),
                            emit_slide(f"Z (tilt) carriage (Movement {corner})", sp["z_carriage"])]
                           + [emit_slide(f"Z (tilt) carriage lock lever M6 (Movement {corner})", t) for t in sp["z_lock"]])
    if swing_corner:   # the X carriage slides along the purple way; green + Z carriage + purple stay on the skate
        deploy_rail, perp_slide = green_way + "\n" + purple_way, ""
    else:              # the Z carriage slides along the green way, carrying the purple way
        deploy_rail, perp_slide = green_way, purple_way
    # ── STATIC rail + CARRIAGE (skate + plate + the GREEN Z deploy rail) ──
    # two_way rolls the carriage -Y as well as +Y, so extend the rail toward the PINHOLE to keep it on-track.
    rail_y0, rail_len = ty - 160, 960
    if two_way:
        rail_y0 -= dy_fwd + 40
        rail_len += dy_fwd + 40
    carr = []
    static_ruby = "\n".join(channel_v(f"U-channel rail (Movement {corner})", cx, zc, rail_y0, rail_len, f"Move{corner}", cin))
    # captured skate + carriage plate + axles + keepers + rail brake — SINGLE source shared with corner()
    carr.extend(corner_skate_parts(cx, zc, fz, cin, FP_Y, f" (Movement {corner})"))
    # the ACTIVE cross-slide way (fixed to the carriage); the stack floats a SMALL foreshortening along it
    carr.append(deploy_rail)
    # FLOAT (the OTHER cross-slide + U-joint + the INPUT-side shaft hardware) — floats FORESHORTEN mm along
    # the way. The OUTPUT stub is NOT here: it's rigidly bolted to the corner plate and the U-joint lets it
    # bend WITH the panel, so it lives in PANEL (tilts about the U-joint), not Float (which stays axial).
    # The fixed pivot hardware is GHOSTED (alpha) so the moving film plane reads as sweeping PAST a
    # reference as it tilts — the solid-box joint cluster would otherwise look like a clash at angle.
    GHOST = 0.3
    floatp = [
        perp_slide,
        emit_slide(f"X (swing) carriage (Movement {corner})", sp["x_carriage"]),
        *[emit_slide(f"X (swing) carriage lock lever M6 (Movement {corner})", t) for t in sp["x_lock"] + sp["spin_lock"]],
        emit_slide(f"X-carriage hanger 304 (Movement {corner})", sp["hanger"], alpha=GHOST),
        *[emit_slide(f"Hanger bolt M5 (Movement {corner})", hb, alpha=GHOST) for hb in sp["hanger_bolts"]],
        *[emit_slide(f"{lbl} (Movement {corner})", q, alpha=GHOST) for lbl, q in joint_side(sp)],
    ]
    # PANEL (corner plate + frame + ACM) — relative to the U-joint-centre pivot so it TILTS about the U-joint;
    # the 304 corner plate + frame bolt (shared parts, offset -pivot) live HERE so they stay bolted through the tilt.
    ax0 = fcx if cin > 0 else fcx - plen              # panel-body X min (grows inboard from the corner)
    az0 = fz if is_bot else fz - plen                 # panel-body Z min (grows into the film from the corner)
    hz_up = fz if is_bot else fz - AT                 # horizontal-leg (upstand / in-plane) Z, at the corner edge
    hz_in = fz if is_bot else fz - AL
    vx_up = fcx if cin > 0 else fcx - AT              # vertical-leg (upstand / in-plane) X, at the corner edge
    vx_in = fcx if cin > 0 else fcx - AL
    hlbl = "bottom" if is_bot else "top"
    vlbl = "left" if cin > 0 else "right"
    panel = [
        emit_slide(f"304 SS corner plate (Movement {corner})", sp["corner_plate"], -px, -py, -pz),
        *[emit_slide(f"{lbl} (Movement {corner})", q, -px, -py, -pz) for lbl, q in frame_side(sp)],
        draw.ruby_box(f"ACM film-panel corner — partial ghost (Movement {corner})", ax0 + (AT if cin > 0 else 0) - px,
                      yin - DIBOND_T - py, az0 + (AT if is_bot else 0) - pz, plen - AT, DIBOND_T, plen - AT,
                      color=C_PANEL, alpha=0.30),
        draw.ruby_box(f"Film frame 2x2 6061 — {hlbl} upstand (Movement {corner})", ax0 - px, yperp - py, hz_up - pz, plen, AL, AT, color=C_FRAME),
        draw.ruby_box(f"Film frame 2x2 6061 — {hlbl} in-plane leg (Movement {corner})", ax0 - px, yin - py, hz_in - pz, plen, AT, AL, color=C_FRAME),
        draw.ruby_box(f"Film frame 2x2 6061 — {vlbl} upstand (Movement {corner})", vx_up - px, yperp - py, az0 - pz, AT, AL, plen, color=C_FRAME),
        draw.ruby_box(f"Film frame 2x2 6061 — {vlbl} in-plane leg (Movement {corner})", vx_in - px, yin - py, az0 - pz, AL, AT, plen, color=C_FRAME),
    ] + [emit_slide(f"Frame-corner bolt M6 J5 (angle frame → corner plate) (Movement {corner})", fb, -px, -py, -pz)
         for fb in sp["frame_bolts"]]
    anchor = (cx + cin * 420, ty + 500, fz + sz * 520)
    return static_ruby, "\n".join(carr), "\n".join(floatp), "\n".join(panel), pivot, dy_fwd, deploy, rot_attr, rot_val, anchor


def movement_dc(sfx, carr, floatp, panel, pivot, dy_fwd, deploy, rot_attr, rot_val, anchor, two_way=False):
    """Emit the click DC for a Movement corner (sfx = 'BL'/'TL'/'BR'/'TR'). One parent DC (Movement<sfx>)
    carries the lone onclick; the driver is RELAYED one level at a time (DC ancestor-refs resolve only ONE
    level up). Nesting: Movement<sfx> > Carriage<sfx> (roll Y) > Float<sfx> (cross-slide foreshorten) >
    PanelTilt<sfx> (rot_attr = rotx TILT / rotz SWING).
    two_way=True → move cycles 0 → +1 → -1 (toward pinhole, then toward the far wall); the roll + rotation
    flip sign each way, while the cross-slide foreshortening rides ABS(move) (symmetric — same both ways)."""
    px, py, pz = pivot
    rot_label = "swing" if rot_attr == "rotz" else "tilt"
    dep_axis = "x" if rot_attr == "rotz" else "z"      # SWING deploys along PURPLE X; TILT along GREEN Z
    dep_color = "purple X" if dep_axis == "x" else "green Z"
    onclick_vals = "0, 1, -1" if two_way else "0, 1"    # two_way: center -> pinhole -> far wall -> center
    dep_expr = f"ABS(drive) * {deploy}" if two_way else f"drive * {deploy}"   # foreshorten is symmetric
    click_text = (f"CLICK {sfx}: 1st click {rot_label}s toward the PINHOLE, 2nd toward the FAR WALL — the {dep_color} slider foreshortens the SAME both ways"
                  if two_way else
                  f"CLICK {sfx}: depth-roll DRIVES the {rot_label}; the {dep_color} cross-slide takes up the foreshortening")
    ldx = 300 if sfx[1] == "L" else -300               # L=left → +X, R=right → -X
    ldz = 300 if sfx[0] == "B" else -300               # B=bottom → +Z, T=top → -Z
    return f'''
# ═══ Movement — {sfx} corner (Sheet E5 model): ONE click — the depth-rail ROLL drives the {rot_label};
# the {dep_color} cross-slide takes up the small foreshortening. One coordinated motion. ═══
mvpan_{sfx} = model.definitions.add("Panel tilt {sfx}")
ents = mvpan_{sfx}.entities
{panel}
mvfl_{sfx} = model.definitions.add("Float {sfx}")
ents = mvfl_{sfx}.entities
{floatp}
mvpan_{sfx}_inst = mvfl_{sfx}.entities.add_instance(mvpan_{sfx}, Geom::Transformation.translation([{draw.mm(px)}, {draw.mm(py)}, {draw.mm(pz)}]))
mvpan_{sfx}_inst.name = "Panel tilt {sfx}"; mvpan_{sfx}_inst.layer = model.layers["Movement"]
mvo_{sfx} = model.definitions.add("Carriage {sfx}")
ents = mvo_{sfx}.entities
{carr}
mvfl_{sfx}_inst = mvo_{sfx}.entities.add_instance(mvfl_{sfx}, Geom::Transformation.new)
mvfl_{sfx}_inst.name = "Float {sfx}"; mvfl_{sfx}_inst.layer = model.layers["Movement"]
mvp_{sfx} = model.definitions.add("Movement {sfx}")
mvo_{sfx}_inst = mvp_{sfx}.entities.add_instance(mvo_{sfx}, Geom::Transformation.new)
mvo_{sfx}_inst.name = "Carriage {sfx}"; mvo_{sfx}_inst.layer = model.layers["Movement"]
mvp_{sfx}_inst = entities.add_instance(mvp_{sfx}, Geom::Transformation.new)
mvp_{sfx}_inst.name = "Movement {sfx}"; mvp_{sfx}_inst.layer = model.layers["Movement"]
da = "dynamic_attributes"
[mvp_{sfx}, mvp_{sfx}_inst].each do |e|
  e.set_attribute(da, "_name", "Movement{sfx}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "move", 0.0)
end
mvp_{sfx}_inst.set_attribute(da, "_move_access", "VIEW")
mvp_{sfx}_inst.set_attribute(da, "_move_label", "{sfx}: depth-roll drives the {rot_label} ({dep_color} cross-slide absorbs foreshortening)")
mvp_{sfx}_inst.set_attribute(da, "onclick", 'ANIMATE("move", {onclick_vals})')
mvp_{sfx}_inst.set_attribute(da, "_onclick_access", "NONE")
# carriage ROLLS along the depth rail (Y) — the DRIVER of {rot_label} (Sheet E5); one coordinated motion
[mvo_{sfx}, mvo_{sfx}_inst].each do |e|
  e.set_attribute(da, "_name", "Carriage{sfx}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "drive", 0.0); e.set_attribute(da, "y", 0.0)
end
mvo_{sfx}_inst.set_attribute(da, "_drive_formula", "Movement{sfx}!move")
mvo_{sfx}_inst.set_attribute(da, "_y_formula", "drive * {dy_fwd}")
# float (U-joint + panel) — the cross-slide takes up a SMALL foreshortening along the {dep_color} way
[mvfl_{sfx}, mvfl_{sfx}_inst].each do |e|
  e.set_attribute(da, "_name", "Float{sfx}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "drive", 0.0); e.set_attribute(da, "{dep_axis}", 0.0)
end
mvfl_{sfx}_inst.set_attribute(da, "_drive_formula", "Carriage{sfx}!drive")
mvfl_{sfx}_inst.set_attribute(da, "_{dep_axis}_formula", "{dep_expr}")
# panel {rot_label}S about the U-joint (rotx=tilt / rotz=swing) — the DOF the depth-roll produces
[mvpan_{sfx}, mvpan_{sfx}_inst].each do |e|
  e.set_attribute(da, "_name", "PanelTilt{sfx}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "drive", 0.0); e.set_attribute(da, "{rot_attr}", 0.0)
end
mvpan_{sfx}_inst.set_attribute(da, "_drive_formula", "Float{sfx}!drive")
mvpan_{sfx}_inst.set_attribute(da, "_{rot_attr}_formula", "drive * {rot_val}")
mvtxt_{sfx} = entities.add_text("{click_text}", Geom::Point3d.new({draw.mm(anchor[0])}, {draw.mm(anchor[1])}, {draw.mm(anchor[2])}), Geom::Vector3d.new({draw.mm(ldx)}, {draw.mm(-400)}, {draw.mm(ldz)}))
mvtxt_{sfx}.layer = model.layers["Movement"] rescue nil
'''


MID_Y = ov.C_WID / 2.0   # middle of the container depth — where the whole-plane demo sits (room to tilt/swing)


def shell():
    """Context for the whole-plane scenes — a faint floor + the FOUR full-depth rails the corners roll on
    (all 4 web-vertical). NO container walls or ceiling (open, so the plane + rails read
    clearly from any angle)."""
    x0, xw = -300, (X_R - X_L) + 800
    Wd = ov.C_WID
    P = [
        draw.ruby_box("Floor (reference)", x0, 0, -12, xw, Wd, 12, color=C_STEEL, alpha=0.08),
    ]
    # the FOUR depth rails (run in Y the full container depth): ALL web-vertical (BL/BR floor, TL/TR ceiling)
    P += channel_v("Depth rail BL", X_L, PZ_HB_BOT, 0, Wd, "rBL", +1)
    P += channel_v("Depth rail BR", X_R, PZ_HB_BOT, 0, Wd, "rBR", -1)
    P += channel_v("Depth rail TL", X_L, PZ_HB_TOP, 0, Wd, "rTL", +1)
    P += channel_v("Depth rail TR", X_R, PZ_HB_TOP, 0, Wd, "rTR", -1)
    return "\n".join(P)


PLANE_CORNERS = [(X_L, FCX_L, PZ0, PZ_HB_BOT, +1, True), (X_R, FCX_R, PZ0, PZ_HB_BOT, -1, True),
                 (X_L, FCX_L, PZ1, PZ_HB_TOP, +1, False), (X_R, FCX_R, PZ1, PZ_HB_TOP, -1, False)]


def plane_frame(px, pz, yc):
    """The ROTATING body of the whole plane — 6061 frame + near-invisible clickable fill + per-corner U-joint,
    stubs, spin bushing, collar, 304 corner plate. Relative to the centre pivot (px, yc, pz) so a DC rotates
    it (tilt = rotx / swing = rotz). The CARRIAGES are NOT here — they stay on the rails (see plane_carriage)."""
    AL, AT = 50, 3
    yperp, yin = yc - AL, yc - AT
    W = FP_W_CORNER
    ty = yc
    def bx(name, x, y, z, w, d, h, color, alpha=None):
        return draw.ruby_box(name, x - px, y - yc, z - pz, w, d, h, color=color, alpha=alpha)
    def bcyl(name, x, y, z, dia, ln, color, axis):
        return draw.ruby_cylinder(name, x - px, y - yc, z - pz, dia, ln, color=color, axis=axis)
    P = [
        bx("Film panel (near-invisible, clickable fill) — whole plane", FCX_L + AT, yin - DIBOND_T, PZ0 + AT, W - 2 * AT,
           DIBOND_T, PZ1 - PZ0 - 2 * AT, C_PANEL, 0.04),
        bx("Film frame — top upstand", FCX_L, yperp, PZ1 - AT, W, AL, AT, C_FRAME),
        bx("Film frame — top in-plane", FCX_L, yin, PZ1 - AL, W, AT, AL, C_FRAME),
        bx("Film frame — bottom upstand", FCX_L, yperp, PZ0, W, AL, AT, C_FRAME),
        bx("Film frame — bottom in-plane", FCX_L, yin, PZ0, W, AT, AL, C_FRAME),
        bx("Film frame — left upstand", FCX_L, yperp, PZ0, AT, AL, PZ1 - PZ0, C_FRAME),
        bx("Film frame — left in-plane", FCX_L, yin, PZ0, AL, AT, PZ1 - PZ0, C_FRAME),
        bx("Film frame — right upstand", FCX_R - AT, yperp, PZ0, AT, AL, PZ1 - PZ0, C_FRAME),
        bx("Film frame — right in-plane", FCX_R - AL, yin, PZ0, AL, AT, PZ1 - PZ0, C_FRAME),
    ]
    # NOTE: the cross-slide ways are NOT here — they're fixed to the CARRIAGE (rail-aligned) in plane_carriage,
    # and the U-joint (here, in the frame) SLIDES along them as the frame rotates. So the ways keep their
    # positions and the frame moves relative to them (correct); they do not follow the frame's rotation.
    for (cx, fcx, fz, zc, cin, isb) in PLANE_CORNERS:
        t = f"({int(fcx)},{int(fz)})"
        # U-joint + stubs + shaft support + frame bolt + corner plate — SHARED (corner_slide_parts), offset -centre
        sp = corner_slide_parts(cx, fcx, fz, cin, isb, yc, zc)
        for lbl, q in frame_side(sp) + [("304 SS corner plate", sp["corner_plate"])]:
            P.append(emit_slide(f"{lbl} {t}", q, -px, -yc, -pz))
        P.extend(emit_slide(f"Frame-corner bolt M6 J5 {t}", fb, -px, -yc, -pz) for fb in sp["frame_bolts"])
    return "\n".join(P)


def plane_carriage(cx, fz, zc, cin, isb, yc):
    """The RAIL-BOUND body for ONE corner — the captured skate (load + keeper rollers, both corners) +
    carriage plate + the TWO cross-slide ways (green Z, purple X). Built at ABSOLUTE coords (placed at
    identity); the DC translates it in Y ONLY (= the roll along the depth rail). It never rotates, so the
    ways stay RAIL-ALIGNED and the frame's U-joint SLIDES along them (the ways keep their positions and the
    frame moves relative to them — same rules as the Movement scene)."""
    ty = yc
    chan_w = CW_BOT
    inb = cx + cin * CARRIAGE_INSET
    fcx = cx + cin * FILM_INSET
    rz = zc + SKATE_LOAD_Z
    t = f"({int(cx)},{int(fz)})"
    P = []
    RY = (ty + 8, ty + 48)
    for ry in RY:
        P.append(draw.ruby_cylinder(f"Acetal skate wheel Ø32 {t} {int(ry)}", cx - 8, ry, rz, SKATE_ROLLER_OD / 2, 16, color=C_CAR, axis="x"))
    # Carriage plate — the ONE fabricated part, CARRIAGE_PLATE_W×H×T (IDENTICAL to corner_skate_parts;
    # Sheet E5 View A). Datum'd to the keeper row, extends DOWN CARRIAGE_PLATE_H toward the film corner.
    P.append(draw.ruby_box(f"Carriage plate {t}", inb - CARRIAGE_PLATE_T / 2, (RY[0] + RY[1]) / 2 - CARRIAGE_PLATE_W / 2, zc + CARRIAGE_PLATE_TOP_Z - CARRIAGE_PLATE_H, CARRIAGE_PLATE_T, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, color=C_CAR))
    # the two cross-slide ways, RAIL-ALIGNED (fixed to the carriage) — SHARED (corner_slide_parts); the
    # U-joint (in the frame) rides them, so they keep their positions and the frame moves relative to them.
    sp = corner_slide_parts(cx, fcx, fz, cin, isb, yc, zc)
    P.append(emit_slide(f"Vertical Z cross-slide way (green) {t}", sp["green"]))
    P.append(emit_slide(f"Z-bar spacer J1 {t}", sp["z_spacer"]))
    return "\n".join(P)


def plane_zcar(cx, fcx, fz, zc, cin, isb, yc):
    """Rides the green way: the Z carriage + the purple X way it carries (DC: Y roll + Z take-up)."""
    sp = corner_slide_parts(cx, fcx, fz, cin, isb, yc, zc)
    t = f"({int(fcx)},{int(fz)})"
    return "\n".join([emit_slide(f"Z (tilt) carriage {t}", sp["z_carriage"]),
                      emit_slide(f"Horizontal X cross-slide way (purple) {t}", sp["purple"])]
                     + [emit_slide(f"Z (tilt) carriage lock lever M6 {t}", q) for q in sp["z_lock"]])


def plane_joint(cx, fcx, fz, zc, cin, isb, yc):
    """Rides the purple way: the U-joint INPUT yoke + input stub + spin bushing + collar + hanger + X carriage (DC: follows the
    frame-corner travel X/Y/Z without turning; the output yoke turns with the frame, so the joint stays whole)."""
    sp = corner_slide_parts(cx, fcx, fz, cin, isb, yc, zc)
    t = f"({int(fcx)},{int(fz)})"
    return "\n".join(emit_slide(f"{lbl} {t}", q) for lbl, q in joint_side(sp) + [
        ("X-carriage hanger 304", sp["hanger"]), ("X (swing) carriage", sp["x_carriage"])]) + "\n" + "\n".join(
        [emit_slide(f"Hanger bolt M5 {t}", hb) for hb in sp["hanger_bolts"]]
        + [emit_slide(f"X (swing) carriage lock lever M6 {t}", q) for q in sp["x_lock"]]
        + [emit_slide(f"X-carriage hanger spin lock (none) {t}", q) for q in sp["spin_lock"]])


def _rot(axis, deg):
    t = math.radians(deg); c, s_ = math.cos(t), math.sin(t)
    return {"x": [[1, 0, 0], [0, c, -s_], [0, s_, c]], "y": [[c, 0, s_], [0, 1, 0], [-s_, 0, c]],
            "z": [[c, -s_, 0], [s_, c, 0], [0, 0, 1]]}[axis]


def _mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _app(M, v):
    return [sum(M[i][k] * v[k] for k in range(3)) for i in range(3)]


def plane_joint_offsets(cxr, czr):
    """Each corner's U-joint centre relative to the plane centre (the frame datum Y = 0)."""
    ujy = CORNER_PLATE_T + 1 + UJOINT_LEN / 2
    return [(fcx + cin * FP_UJ_INSET - cxr, ujy, fz + (1 if isb else -1) * FP_UJ_INSET - czr)
            for (cx, fcx, fz, zc, cin, isb) in PLANE_CORNERS]


def plane_pose(tilt, swing, cxr, czr):
    """The rigid plane at a COMBINED tilt + swing: R = Rz(swing)·Rx(tilt)·Ry(twist) plus a centre shift (p, q),
    choosing the in-plane twist + shift that keeps every corner joint moving INWARD along its slides (the slides
    have no outward travel) with the least travel. Single-axis poses need no twist or shift."""
    E = plane_joint_offsets(cxr, czr)
    best = None
    for k in range(-120, 121):
        phi = k / 10
        M = _mul(_mul(_rot("z", swing), _rot("x", tilt)), _rot("y", phi))
        D = [[a - b for a, b in zip(_app(M, e), e)] for e in E]
        shift = []
        for ax in (0, 2):
            lo = [D[i][ax] for i, e in enumerate(E) if e[ax] < 0]      # left / bottom: inward = d + shift
            hi = [-D[i][ax] for i, e in enumerate(E) if e[ax] > 0]     # right / top:   inward = −(d + shift)
            sh = (max(hi) - max(lo)) / 2
            if -min(lo) <= min(hi):                                     # a shift exists that keeps every corner inward
                sh = min(max(sh, -min(lo)), min(hi))
            shift.append((sh, min(min(lo) + sh, min(hi) - sh), max(max(lo) + sh, max(hi) - sh)))
        feasible = all(f[1] >= -3.0 for f in shift)                   # ≤3mm outward sits in the slides' rest clearance
        score = (not feasible, max(f[2] for f in shift))
        if best is None or score < best[0]:
            best = (score, phi, shift[0][0], shift[1][0], M)
    (infeasible, travel), phi, p, q, M = best
    assert not infeasible, f"no inward-only pose at tilt {tilt} / swing {swing}"
    return phi, p, q, M


def _zxz(M):
    """M = Rz(a)·Rx(b)·Rz(c) — nested rotz / rotx / rotz DC groups reproduce any frame orientation."""
    b = math.degrees(math.acos(max(-1.0, min(1.0, M[2][2]))))
    if abs(math.sin(math.radians(b))) < 1e-9:
        return math.degrees(math.atan2(M[1][0], M[0][0])), 0.0, 0.0
    return (math.degrees(math.atan2(M[0][2], -M[1][2])), b, math.degrees(math.atan2(M[2][0], M[2][1])))


def whole_plane_dc(mode, tilt, swing, three_pos=True):
    """One-click DC for the RIGID plane (mode = 'Tilt' / 'Swing' / 'Combo'). The FRAME turns about the plane
    centre through nested rotz → rotx → rotz groups (any orientation, incl. the in-plane twist combined tilt +
    swing needs) and shifts in X/Z; each corner's U-joint input side + X carriage (Joint) follows the joint centre
    EXACTLY (DC trig, degrees), the Z carriage + purple way (ZCar) follow it in Y/Z, and the rail carriage
    (skate + green way) only rolls in Y — so every joint stays connected through the whole animation.
    three_pos: click cycles centre → + → − (like the corner Movement demos); else centre → pose."""
    cxr = (FCX_L + FCX_R) / 2.0
    czr = (PZ0 + PZ1) / 2.0
    yc = MID_Y
    tag = f"Plane {mode}"
    phi, p, q, M = plane_pose(tilt, swing, cxr, czr)
    za, xb, zc_ = _zxz(M)
    m = f"WholePlane{mode}!move"
    A, B, C = (f"({ang:.4f}*{m})" for ang in (za, xb, zc_))
    def disp(e):
        ex, ey, ez = e
        v1x = f"({ex:.3f}*COS({C})-{ey:.3f}*SIN({C}))"
        v1y = f"({ex:.3f}*SIN({C})+{ey:.3f}*COS({C}))"
        v2y = f"({v1y}*COS({B})-{ez:.3f}*SIN({B}))"
        v2z = f"({v1y}*SIN({B})+{ez:.3f}*COS({B}))"
        return {"x": f"{v1x}*COS({A})-{v2y}*SIN({A})-{ex:.3f}+{p:.3f}*{m}",
                "y": f"{v1x}*SIN({A})+{v2y}*COS({A})-{ey:.3f}",
                "z": f"{v2z}-{ez:.3f}+{q:.3f}*{m}"}
    car_ruby = ""
    for i, ((cx, fcx, fz, zc, cin, isb), e) in enumerate(zip(PLANE_CORNERS, plane_joint_offsets(cxr, czr))):
        d = disp(e)
        for nm, body, frm in (("ZCar", plane_zcar(cx, fcx, fz, zc, cin, isb, yc), {"y": d["y"], "z": d["z"]}),
                              ("Joint", plane_joint(cx, fcx, fz, zc, cin, isb, yc), d),
                              ("Car", plane_carriage(cx, fz, zc, cin, isb, yc), {"y": d["y"]})):
            v = f"{nm.lower()}{mode}{i}"
            car_ruby += f'''
{v} = model.definitions.add("Plane {nm} {mode} {i}")
ents = {v}.entities
{body}
{v}_inst = plw{mode}.entities.add_instance({v}, Geom::Transformation.new)
{v}_inst.name = "Plane {nm} {mode} {i}"; {v}_inst.layer = model.layers["{tag}"]
[{v}, {v}_inst].each {{ |e| e.set_attribute(da, "_name", "Plane{nm}{mode}{i}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); {"; ".join(f'e.set_attribute(da, "{a}", 0.0)' for a in frm)} }}
''' + "".join(f'{v}_inst.set_attribute(da, "_{a}_formula", "{f}")\n' for a, f in frm.items())
    clicks = "0, 1, -1" if three_pos else "0, 1"
    label = {"Tilt": f"tilt ±{tilt:g}°", "Swing": f"swing ±{swing:g}°",
             "Combo": f"tilt ±{tilt:g}° + swing ±{swing:g}° (the 45° U-joint limit; frame twists {phi:+.1f}° in its plane)"}[mode]
    return f'''
# ═══ Whole plane — {label}. Frame: nested rotz/rotx/rotz about the centre + X/Z shift; joints follow exactly. ═══
plw{mode} = model.definitions.add("Whole plane {mode}")
da = "dynamic_attributes"
fs{mode} = model.definitions.add("Plane frame {mode}")
ft{mode} = model.definitions.add("Plane frame tilt {mode}")
fr{mode} = model.definitions.add("Plane frame roll {mode}")
ents = fr{mode}.entities
{plane_frame(cxr, czr, yc)}
fr{mode}_inst = ft{mode}.entities.add_instance(fr{mode}, Geom::Transformation.new)
ft{mode}_inst = fs{mode}.entities.add_instance(ft{mode}, Geom::Transformation.new)
fs{mode}_inst = plw{mode}.entities.add_instance(fs{mode}, Geom::Transformation.translation([{draw.mm(cxr)}, {draw.mm(yc)}, {draw.mm(czr)}]))
[[fs{mode}, fs{mode}_inst, "PlaneFS{mode}", "{m}", "rotz", "{za:.4f}"], [ft{mode}, ft{mode}_inst, "PlaneFT{mode}", "PlaneFS{mode}!drive", "rotx", "{xb:.4f}"],
 [fr{mode}, fr{mode}_inst, "PlaneFR{mode}", "PlaneFT{mode}!drive", "rotz", "{zc_:.4f}"]].each do |dfn, inst, nm, src, rot, ang|
  inst.name = "Plane frame {mode}"; inst.layer = model.layers["{tag}"]
  [dfn, inst].each {{ |e| e.set_attribute(da, "_name", nm); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "drive", 0.0); e.set_attribute(da, rot, 0.0) }}
  inst.set_attribute(da, "_drive_formula", src)
  inst.set_attribute(da, "_#{{rot}}_formula", "drive * #{{ang}}")
end
[fs{mode}, fs{mode}_inst].each {{ |e| e.set_attribute(da, "x", 0.0); e.set_attribute(da, "y", 0.0); e.set_attribute(da, "z", 0.0) }}
fs{mode}_inst.set_attribute(da, "_x_formula", "{cxr:.3f} + drive * {p:.3f}")
fs{mode}_inst.set_attribute(da, "_y_formula", "{yc:.3f}")
fs{mode}_inst.set_attribute(da, "_z_formula", "{czr:.3f} + drive * {q:.3f}")
{car_ruby}
''' + f'''
plw{mode}_inst = entities.add_instance(plw{mode}, Geom::Transformation.new)
plw{mode}_inst.name = "Whole plane {mode}"; plw{mode}_inst.layer = model.layers["{tag}"]
[plw{mode}, plw{mode}_inst].each do |e|
  e.set_attribute(da, "_name", "WholePlane{mode}"); e.set_attribute(da, "_lengthunits", "MILLIMETERS"); e.set_attribute(da, "move", 0.0)
end
plw{mode}_inst.set_attribute(da, "_move_access", "VIEW")
plw{mode}_inst.set_attribute(da, "_move_label", "{mode}: click — {label}")
plw{mode}_inst.set_attribute(da, "onclick", 'ANIMATE("move", {clicks})')
plw{mode}_inst.set_attribute(da, "_onclick_access", "NONE")
pltxt{mode} = entities.add_text("CLICK: {label} — the joints slide on their ways, each carriage rolls on its rail", Geom::Point3d.new({draw.mm(cxr)}, {draw.mm(yc + 300)}, {draw.mm(PZ1 + 150)}), Geom::Vector3d.new({draw.mm(300)}, {draw.mm(-300)}, {draw.mm(300)}))
pltxt{mode}.layer = model.layers["{tag}"] rescue nil
'''


def film_plane_saddles(corners, skip=(), walls=(0, C_WID), stub_clear=None, gusset_clip_y=None, liftout=()):
    """IBC-style wall-seat saddle at each of the film-plane rail ends (the `corners`
    {id:(x,z)} × near/far wall). Each = interior back-plate + horizontal seat + triangular
    gusset, THROUGH-BOLTED to an EXTERIOR plate (4-bolt) — dims from the IBC wall seats.
    RIGHT rails permanently bolted; LEFT rails thumb-screw drop-in. `skip` omits corner ids
    (rev12: BR is skipped — its corner is the COMBINED plate shared with the right walkway,
    fp_combined_corner_plate). `walls` limits which wall ends get a saddle — the LEFT rails pass
    (0,) because the FAR end is anchored by the floor-to-ceiling pivot post (roof-mounted), not a
    wall saddle (a far saddle is redundant + collides with the pivot roof-mount plate).
    Single-sourced — the film-plane focus model reuses it.
    `stub_clear`=(ymax, zmax) copes the FAR seat's inboard-bottom arris clear of the swing-drive
    input stub at that corner (TR): the seat is split into a full-thickness top flange (rail bearing
    surface preserved) + a bottom web pulled outboard of the stub."""
    pw, pt = FP_CORNER_SEAT_PLATE_W, FP_CORNER_SEAT_PLATE_T          # 150 plate, 8 thick
    proj, st = FP_CORNER_SEAT_PROJ, FP_CORNER_SEAT_T       # 110 seat projection, 10 thick
    gh, wt, sw = FP_CORNER_SEAT_GUSSET_H, WALL_T, FP_SADDLE_W  # gusset (single-sourced), wall, seat width
    parts = []
    for cid, (x, z) in corners.items():
        if cid in skip:
            continue
        left = (x == RAIL_X_L)
        for wall_yd in walls:
            near = (wall_yd == 0)
            din = 1 if near else -1
            tag = f"{cid} {'near' if near else 'far'}"
            by_in = 0 if near else C_WID - pt
            by_out = -wt - pt if near else C_WID + wt
            face_in = wall_yd + din * pt                   # container-facing (INBOARD) face of the back-plate
            sy0 = min(face_in, face_in + din * proj)       # seat projects from the INBOARD plate face → the rail bears on the INSIDE (container) face, not the outer/wall edge (336)
            yt = face_in + din * proj
            seat_top = z - FP_RAIL_WEB / 2                 # web-vertical rail: seat sits UNDER the rail bottom (not at the web-centre z)
            gusset_bot = seat_top - st - gh                # bottom of the triangular gusset's back (weld) edge
            ledge = FP_SADDLE_LEDGE if near and cid in liftout else 0      # the left seats' ledge for the side plate's weld
            jt = seat_top + FP_JOINT_TOP_H                 # plate + upstand top: under the container's top side rail at the TL / TR ends
            parts.append(ruby_box(f"Saddle back-plate {tag}",
                         x - pw / 2, by_in, gusset_bot, pw, pt, jt - gusset_bot, color=C_STEEL))
            parts.append(ruby_box(f"Saddle OUTSIDE plate {tag}",
                         x - pw / 2, by_out, jt - FP_SADDLE_EXT_H, pw, pt, FP_SADDLE_EXT_H, color=C_STEEL))
            if (not near) and stub_clear is not None:
                ymax, zmax = stub_clear
                zb = seat_top - st
                ry = (ymax + 2.0) - sy0                 # inboard-edge cope depth (Y) — stub radius + 2mm
                rz = (zmax + 2.0) - zb                  # bottom cope depth (Z)
                parts.append(ruby_box(f"Saddle seat {tag} (bearing flange)",
                             x - sw / 2, sy0, zb + rz, sw, proj, st - rz, color=C_STEEL))
                parts.append(ruby_box(f"Saddle seat {tag} (web, coped for input stub)",
                             x - sw / 2, sy0 + ry, zb, sw, proj - ry, rz, color=C_STEEL))
            else:
                parts.append(ruby_box(f"Saddle seat {tag}",
                             x - sw / 2 - ledge, sy0, seat_top - st, sw + ledge, proj, st, color=C_STEEL))
            # UPSTAND — vertical leg standing up from the seat at the plate's INBOARD face; the rail END butts
            # + bolts to it (inside-face bearing, matches the fp_combined_corner_plate beam upstand; welded to
            # the seat + back-plate). This is what makes the rail join the INSIDE face, not the outer edge.
            parts.append(ruby_box(f"Saddle upstand {tag}",
                         x - sw / 2 - ledge, min(face_in, face_in + din * pt), seat_top, sw + ledge, pt, FP_JOINT_TOP_H, color=C_STEEL))
            g_yt = yt
            if (not near) and gusset_clip_y is not None:   # notch the FAR gusset's inboard tip clear of the 4×4 corner-plate U-joint leg (TR)
                g_yt = max(yt, gusset_clip_y)
            parts.append(ruby_tri(f"Saddle gusset {tag}",
                         (x, g_yt, seat_top - st), (x, face_in, seat_top - st), (x, face_in, gusset_bot),
                         8, color=C_STEEL))
            blo, bhi = min(by_in, by_out), max(by_in, by_out) + pt
            hd, nt = ("base", "far") if near else ("far", "base")   # hex head OUTSIDE the container on BOTH walls (nut inside)
            for bx in (x - FP_SADDLE_BOLT_DX, x + FP_SADDLE_BOLT_DX):
                for bz in (jt - FP_JOINT_BOLT_EDGE - FP_SADDLE_BOLT_DZ, jt - FP_JOINT_BOLT_EDGE):
                    parts.append(ruby_bolt(f"Saddle wall bolt M12 {tag}",
                                 bx, blo, bz, bhi - blo, radius=6, axis="y", color=C_STEEL, head=hd, nut=nt, spec=draw.wall_bolt_spec(behind_folded_door(bx)), **draw.wall_bolt(behind_folded_door(bx))))
            if near and cid in liftout:                    # tool-free lift-out: 2 dowels locate, an M6 thumb screw through a welded side leg ties the rail (as the far joint)
                for dy in FP_LIFT_NEAR_PIN_YD:
                    parts.append(draw.ruby_cylinder(f"Seat dowel Ø8 (seat → rail) {tag} {dy}", x + FP_LIFT_PIN_DX, face_in + din * dy, seat_top - st,
                                                    FP_LIFT_PIN_D / 2, FP_LIFT_NEAR_PIN_L, color=C_STEEL, axis="z"))
                yt_ = face_in + din * FP_LIFT_NEAR_THUMB_YD
                wo = x - CW_BOT / 2                                             # rail web's outer (cargo-door) face
                yu = face_in + din * pt                                         # upstand inboard face
                parts.append(draw.ruby_prism(f"Saddle side plate A36 (left seat, welded to seat + upstand) {tag}",
                                             [(yu, seat_top), (yu + din * FP_LIFT_NEAR_LEG_L, seat_top), (yu + din * FP_LIFT_NEAR_LEG_L, jt), (yu, jt)],
                                             wo - FP_LIFT_NEAR_LEG_T, FP_LIFT_NEAR_LEG_T, color=C_STEEL, axis="x"))
                tz_ = seat_top + FP_LIFT_THUMB_Z
                parts.append(draw.ruby_cylinder(f"Seat thumb screw M6 knob 96016A501 (cargo-door side) {tag}", wo - FP_LIFT_NEAR_LEG_T - FP_LIFT_THUMB_HEAD_H, yt_, tz_,
                                                FP_LIFT_THUMB_HEAD_D / 2, FP_LIFT_THUMB_HEAD_H, color="#2A2A2A", axis="x"))
                parts.append(draw.ruby_cylinder(f"Seat thumb screw M6 stud {tag}", wo - FP_LIFT_NEAR_LEG_T, yt_, tz_, 3, FP_LIFT_THUMB_L, color=C_STEEL, axis="x"))
            else:
                for dy in FP_BR_SEAT_SCREW_YD:                 # rail → seat: 2× M8 flat-head DOWN through the bottom flange (flush), tapped into the seat
                    parts.append(draw.ruby_flat_head(f"Rail seat screw M8 flat-head (flush) {tag} {dy}", x, face_in + din * (pt + dy), seat_top + FP_RAIL_WALL_T - 12,
                                                     4, 12, axis="z", head_end=1, color=C_STEEL, spec="92125A280"))   # M8×12: thread stays inside the 10mm seat
    return '\n'.join(parts)
def film_plane_mechanism(part="all"):
    """The film-plane corner mechanism — the REAL detailed assembly, reused verbatim from the dedicated
    model (generate_film_plane_mechanism_model.corner()/film_plane()) so overview shows the SAME
    web-vertical rails + skate/rollers/carriage-plate + rail brake + green-Z/purple-X cross-slides +
    U-joint + 304 corner-plate + 2×2 angle film frame as film-plane-mechanism.skp — one source, no
    duplication (2026-08-11; superseded the coarse rail-box + runner-block stand-in).
    `part`: "all" (default), "beams" (the 4 corner rails + carriages — the structural support installed
    in the hard-install phase) or "plane" (the ACM/angle film frame + muslin — installed in the
    photo-system phase). The BR combined corner plate is drawn separately (fp_combined_corner_plates).

    fpm anchors each rail end with its own end-flange/gusset (not the old IBC wall-seat saddle). Late
    import breaks the fpm→ov cycle (fpm imports ov); corner() emits ov.ruby_* at the shared coords.
    """
    parts = []
    if part in ("all", "beams"):
        # the 4 DETAILED corners — web-vertical U-channel rails (end-flanges R / drop-in stub+bridge L)
        # + skate/rollers + carriage plate + rail brake + green-Z/purple-X cross-slides + U-joint + 304
        # corner plate. Reused verbatim from the dedicated model (same absolute coords + args as
        # corners()); corner() emits ov.ruby_* so the parts land in this component directly.
        parts.append(corner("BL", X_L, PZ0, PZ_HB_BOT, +1, "L"))
        parts.append(corner("BR", X_R, PZ0, PZ_HB_BOT, -1, "R"))
        parts.append(corner("TL", X_L, PZ1, PZ_HB_TOP, +1, "L"))
        parts.append(corner("TR", X_R, PZ1, PZ_HB_TOP, -1, "R"))

    if part in ("all", "plane"):
        # the film plane itself — ACM rigid backing + 2×2 6061 angle perimeter frame (film_plane()),
        # plus a translucent muslin panel for legibility at overview scale (the ACM ghost alone is faint).
        parts.append(film_plane())
        # muslin on the ACM's image face (over the receptive strip), inset from the frame edge; drawn thick to read
        mus_t = 6
        parts.append(ruby_box("Film Plane Screen (muslin)",
                              FCX_L + MUSLIN_FRAME_INSET, FP_Y_PARK - FP_ANGLE_T - DIBOND_T - MAG_TAPE_T - mus_t,
                              PZ0 + MUSLIN_FRAME_INSET, FP_W_CORNER - 2 * MUSLIN_FRAME_INSET, mus_t,
                              PZ1 - PZ0 - 2 * MUSLIN_FRAME_INSET, color=C_FILM, alpha=0.25))

    return '\n'.join(parts)


def generate_ruby():
    mv_corners = ["BL", "TL", "BR", "TR"]
    mv = {c: movement(c, two_way=(c in MOVEMENT_TWO_WAY)) for c in mv_corners}
    comps = [
        draw.component("Corners", "Corners", corners()),
        draw.component("Rails", "Rails", rails()),
        corner_display(),
        draw.component("Film Plane", "Film Plane", film_plane()),
        draw.component("Pinhole", "Pinhole", pinhole()),
        draw.component("Context (walkway + IBC cantilever/beams)", "Context", context()),
    ] + [draw.component(f"Movement base ({c} corner)", "Movement", mv[c][0]) for c in mv_corners] + [
        draw.component("Container shell (no ceiling)", "Shell", shell()),
    ]
    body = "\n".join(comps)
    tags_ruby = "\n".join(f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep = "[" + ", ".join(f'"{t}"' for t in TAGS) + "]"
    show = ["Corners", "Rails", "Film Plane", "Pinhole"]
    show_ctx = show + ["Context"]
    # ONE Movement scene framing all four corner demos (2×2 grid: left column @X_L, right column display-
    # shifted to MV_TARGET_X). Centre on the grid mid-point, wide enough to hold all four + their motion.
    mv_cx = (X_L + MV_TARGET_X["BR"]) / 2
    # Overview (with context) FIRST, then the zoomed corner detail; side/top + Labeled added after.
    iso = [
        ("Overview", show_ctx, (2400, FP_Y - 700, CH / 2, 9500)),
        ("Corner detail", show, (X_L, FP_Y, PZ0 + 30, 620)),
        ("Corner mechanisms", ["Corner Display"], ((X_L + X_R) / 2, FP_Y_PARK, (PZ0 + PZ1) / 2, 3000)),
        ("Movement", ["Movement"], (mv_cx, FP_Y + 250, CH / 2, 4400)),
        # Whole-plane tilt / swing — the clickable rigid plane (with all 4 corner mechanisms) at the
        # container-depth MIDDLE, inside a ceiling-less shell.
        ("Whole plane — tilt", ["Shell", "Plane Tilt"], (2400, MID_Y, CH / 2, 6800)),
        ("Whole plane — swing", ["Shell", "Plane Swing"], (2400, MID_Y, CH / 2, 6800)),
        ("Whole plane — tilt + swing", ["Shell", "Plane Combo"], (2400, MID_Y, CH / 2, 6800)),
    ]
    mv_dc = "".join(movement_dc(c, *mv[c][1:], two_way=(c in MOVEMENT_TWO_WAY)) for c in mv_corners)
    mv_dc += (whole_plane_dc("Tilt", MAX_TILT_DEG, 0) + whole_plane_dc("Swing", 0, MAX_SWING_DEG)
              + whole_plane_dc("Combo", MAX_TILT_DEG, MAX_SWING_AT_FULL_TILT))   # − pose = the + pose mirrored through the centre (exact)

    def scene_lit(n, tags, tgt):
        tg = "[" + ", ".join(f'"{t}"' for t in tags) + "]"
        cam = f"[{draw.mm(tgt[0])}, {draw.mm(tgt[1])}, {draw.mm(tgt[2])}, {draw.mm(tgt[3])}]"
        return f'["{n}", {tg}, {cam}]'
    # Overview + Corner detail come first; Movement + the two Whole-plane scenes are created AFTER Swing (top)
    iso_first_ruby = "[" + ", ".join(scene_lit(*s) for s in iso[:3]) + "]"
    iso_last_ruby = "[" + ", ".join(scene_lit(*s) for s in iso[3:]) + "]"
    show_ruby = "[" + ", ".join(f'"{t}"' for t in show) + "]"
    lbl_show_ruby = "[" + ", ".join(f'"{t}"' for t in show + ["Labels"]) + "]"

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/generate_film_plane_mechanism_model.py — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("Film-Plane Corner Mechanism", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{draw.sketchfab_meta_ruby(SF_TITLE, SF_DESC, draw.model_uid("film-plane-mechanism"), SF_TAGS)}
{tags_ruby}

{body}
{mv_dc}

# ── "Labeled" callouts (Labels tag) ──
{labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

keep_tags = {keep}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── iso scenes (Overview [with context] / Corner detail) ──
{iso_first_ruby}.each {{ |name, tags, tgt|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  t = Geom::Point3d.new(tgt[0], tgt[1], tgt[2])
  cdir = Geom::Vector3d.new(0.5, -0.7, 0.4); cdir.normalize!
  model.active_view.camera = Sketchup::Camera.new(t.offset(cdir, tgt[3]), t, Z_AXIS)
  page = model.pages.add(name)
  page.use_camera = true
}}

# ── Tilt (side) — look along +X at the left edge: depth (Y) horizontal, height (Z) vertical ──
model.layers.each {{ |l| l.visible = (l == default_layer || {show_ruby}.include?(l.name)) }}
tc = Geom::Point3d.new({draw.mm(X_L)}, {draw.mm(FP_Y)}, {draw.mm(CH/2)})
te = Geom::Point3d.new({draw.mm(X_L - 4200)}, {draw.mm(FP_Y)}, {draw.mm(CH/2)})
model.active_view.camera = Sketchup::Camera.new(te, tc, Z_AXIS)
ps = model.pages.add("Tilt (side)"); ps.use_camera = true

# ── Swing (top) — top-down over the pinhole→panel span: width (X) and depth (Y) ──
sc = Geom::Point3d.new({draw.mm(PH_X)}, {draw.mm(FP_Y/2)}, 0)
se = Geom::Point3d.new({draw.mm(PH_X)}, {draw.mm(FP_Y/2)}, {draw.mm(9500)})
model.active_view.camera = Sketchup::Camera.new(se, sc, Y_AXIS)
ps2 = model.pages.add("Swing (top)"); ps2.use_camera = true

# ── Movement + the two Whole-plane scenes (iso), AFTER Swing (top) ──
{iso_last_ruby}.each {{ |name, tags, tgt|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  t = Geom::Point3d.new(tgt[0], tgt[1], tgt[2])
  cdir = Geom::Vector3d.new(0.5, -0.7, 0.4); cdir.normalize!
  model.active_view.camera = Sketchup::Camera.new(t.offset(cdir, tgt[3]), t, Z_AXIS)
  page = model.pages.add(name)
  page.use_camera = true
}}

# ── Labeled (Labels tag) — LAST scene ──
model.layers.each {{ |l| l.visible = (l == default_layer || {lbl_show_ruby}.include?(l.name)) }}
lc = Geom::Point3d.new({draw.mm(2400)}, {draw.mm(FP_Y - 400)}, {draw.mm(CH/2)})
ldir = Geom::Vector3d.new(0.5, -0.7, 0.4); ldir.normalize!
model.active_view.camera = Sketchup::Camera.new(lc.offset(ldir, {draw.mm(7200)}), lc, Z_AXIS)
pl = model.pages.add("Labeled"); pl.use_camera = true

# Land on the Overview scene (which hides Movement/Context) so the post-regen view matches a real
# scene rather than an ad-hoc all-visible state (else the 4 Movement demos appear to "leak" into
# whatever scene tab is selected until it is re-clicked).
model.pages.selected_page = model.pages[0] if model.pages.count > 0

model.commit_operation
{{ success: true, model: "Film-Plane Corner Mechanism",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate the film-plane combined corner mechanism model")
    parser.add_argument("--save", action="store_true", help="Write Ruby to src/models/film-plane-mechanism.rb")
    parser.add_argument("--send", action="store_true", help="Send to the ACTIVE SketchUp doc (open a NEW doc first)")
    args = parser.parse_args()

    ruby = generate_ruby()
    if args.save:
        out = os.path.join(os.path.dirname(__file__), "film-plane-mechanism.rb")
        with open(out, "w") as f:
            f.write(ruby)
        print(f"  {out} saved ({len(ruby)} bytes)")
    if args.send:
        from sketchup_client import send_model, SketchupError
        try:
            print(f"  SketchUp: {send_model(ruby)}")
        except SketchupError as e:
            print(f"  error: {e}", file=sys.stderr)
            sys.exit(1)
    if not args.save and not args.send:
        print(ruby)
