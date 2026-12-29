#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_lighttrap_model.py — Generate Ruby for the TBS-001 "Light Trap"
focus model (models/lighttrap.skp).

A detailed, report-accurate model of the cargo-door end assembly only:
  - the revolving light-trap DRUM (caps, stub shafts, SKF bearings, pull handle),
  - the hinged stepped PANEL (3 zones + drum aperture + EPDM seal + latches),
  - the ROTATION transport system (rev10 — supersedes the slide): the panel+drum
    +drum-cage assembly SWINGS 56° about a vertical Ø89 CHS pivot post (the film
    far-left upright) to clear the cargo doors; split panel (fixed left + swinging
    + fixed far), removable left film rails, top/bottom hub bearings, a wall-stay
    lock, and the fixed RHS door frame,
  - Fan B (intake) mounted on the swinging panel — reused from the Overview's
    shared fan_duct() builder so it stays in sync.

Geometry comes from hinged-panel-report.md and
light-trap-selection.md. Helpers, materials and spatial constants are imported
from generate_sketchup_model (`ov`) — single source of truth.

Usage
-----
    python3 src/models/generate_lighttrap_model.py           # print Ruby
    python3 src/models/generate_lighttrap_model.py --save     # write lighttrap.rb
    python3 src/models/generate_lighttrap_model.py --send     # push to SketchUp
"""

import os
import sys
import math
import argparse

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov
import generate_electrical_model as em        # owns fan_duct() (Phase 1)   # helpers, materials, constants
import tbs_draw as draw                          # shared drawing/material primitives
# metal-cap / rim-angle constants imported directly (ov re-exports the rest); keeps this
# model self-contained so a lighttrap re-send doesn't force an edit to the plumbing-bearing
# generate_sketchup_model.py (which would trip the interference-report gate).
from tbs_constants import APRON_BRUSH_YD, APRON_PACK_T, APRON_PACK_W, HEADER_PLATE_NOTCH, HEADER_PLATE_Z1, HP_CAST_FOAM, HP_CAST_FOAM_X0, HP_CAST_Z0, HP_CORNER_Z_TOP, HP_JAMB_Z0, HP_TOP_SEAL_PAST, HP_TUBE_CAP_T, LEFT_SUBPLATE_YD0, LT_SIDE_FOOT
from tbs_constants import LT_SIDE_SEAL_Z0, LT_WIPER_Z, bay_cap_rivets, LT_CAP_TOP_T, LT_CAP_OD, LT_RIM_LEG, LT_RIM_T, LT_HBAR_SLOT, LT_HBAR_LEG, LT_DRUM_CHAN_T, LT_WIPER_N, LT_WIPER_SPACING, LT_WIPER_BACKING
from tbs_constants import LT_WIPER_HOLDER_W, LT_WIPER_HOLDER_H, LT_WIPER_HOLDER_FL, LT_WIPER_HOLDER_CH, LT_RUN_GAP, LT_END_SEAL_W, LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_BBEAM_H, LT_CAGE_TOP, LT_CAGE_BOT, LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP, LT_BRG_PLATE_OD
from tbs_constants import LT_BRG_PLATE_T, LT_BBEAM_Z1, LT_LBRG_Z0, LT_TOPRING_OD, LT_COLLAR_OD, LT_RIVET_PITCH, LT_HOUSING_RING_LEG, LT_HOUSING_RING_T, LT_HOUSING_RING_R, LT_HOUSING_RING_ARC, LT_HOUSING_RING_Z_TOP, LT_HOUSING_RING_Z_BOT, C_LT_DRUM, FAN_B_BAND_W_CUT
from tbs_constants import FAN_B_BAND_H_CUT, FAN_B_BAND_YC, HP_BAND_CLEAT_T, HP_BAND_CLEAT_H, PANEL_FAN_PLY_T, PANEL_FAN_BAND_Z, FAN_B_BAND_Y0, FAN_B_BAND_W, HP_BAND_TAB_T, HP_BAND_TAB_L, HP_BAND_TAB_H, HP_BAND_TAB_ZS, LOUVER_CUT_W, LOUVER_CUT_H
from tbs_constants import PROC_TRAY_GUTTER_W, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_DIP_BLEND, tray_gutter_floor_z, tray_rim_top_z, LT_DRUM_CHAN_LAP, LT_DRUM_CHAN_R_OUT, LT_DRUM_CHAN_R_IN, LT_DRUM_FILL_T, LT_DRUM_FILL_W, LT_DRUM_FILL_L, LT_WIPER_END_DEG, LT_RIM_GAP_HALF_DEG, LT_RIM_SEG_DEG
from tbs_constants import LT_HBAR_D, LT_HBAR_WEB, LT_HBAR_FACE_R, LT_HBAR_CLIP_L, LT_PANEL_INSET, LT_TIE_LEG, LT_TIE_T, LT_TIE_X0, LT_TIE_X1, LT_TIE_YD1, LT_TIE_BOLT_X, LT_TIE_BOLT_YD, LT_TIE_RIVET_DX, LT_TIE_RIVET_DYD
from tbs_constants import lt_tie_yd, LT_DRUM_CHAN_COPE
sys.path += [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", q) for q in ("cad", "generators")]
from lighttrap_labels import (LIGHTTRAP_LABELS, LIGHTTRAP_POINT_LABELS)  # noqa: E402, F401

# ── pull in shared helpers + constants ───────────────────────────────────────
ruby_box, ruby_cylinder = draw.ruby_box, draw.ruby_cylinder


def pull_handle_1871a65(tag, x_face, sign, y, zc, color):
    """McMaster 1871A65 round pull handle as bought: a bent Ø½in rod with a flat end tab each end, each tab held by
    2 M6 screws into rivnuts. x_face = the mounting face; sign = +1/−1 the side the handle stands out to."""
    from tbs_constants import (HP_PULL_HANDLE_L as L, HP_PULL_HANDLE_STANDOFF as SO, HP_PULL_HANDLE_BAR_D as D,
                               HP_PULL_HANDLE_FOOT_T as T, HP_PULL_HANDLE_FOOT_H as FH, HP_PULL_HANDLE_FOOT_W as FW,
                               HP_PULL_HANDLE_RAMP as RP, HP_PULL_HANDLE_HOLE_IN as HI, HP_PULL_HANDLE_HOLE_PITCH as PI,
                               HP_PULL_HANDLE_SCREW_HEAD_D as HD, HP_PULL_HANDLE_SCREW_HEAD_H as HH)
    tab_w, grip_w = L / 2 - FH, L / 2 - FH - RP
    xg = x_face + sign * (SO - D / 2)                                     # grip CL
    xt = x_face + sign * T / 2
    out = []
    for s in (-1, 1):
        z0, z1 = sorted((zc + s * tab_w, zc + s * L / 2))
        out.append(ruby_box(f"{tag} end tab", min(x_face, x_face + sign * T), y - FW / 2, z0, T, FW, z1 - z0, color=color))
        out.append(draw.ruby_pipe(f"{tag} bend", (xt, y, zc + s * tab_w), (xg, y, zc + s * grip_w), D / 2, color=color))
        for k in (0, 1):
            zh = zc + s * (L / 2 - HI - k * PI)
            out.append(ruby_cylinder(f"{tag} screw M6", min(x_face + sign * T, x_face + sign * (T + HH)), y, zh,
                                     HD / 2, HH, axis="x", n=12, color="#8A8F98"))
    out.append(ruby_cylinder(f"{tag} grip (McMaster 1871A65)", xg, y, zc - grip_w, D / 2, 2 * grip_w, axis="z", color=color))
    return out
component = draw.component
C_WID, C_HGT, WALL_T = ov.C_WID, ov.C_HGT, ov.WALL_T
DRUM_CX, DRUM_CY, DRUM_R, DRUM_H = ov.DRUM_CX, ov.DRUM_CY, ov.DRUM_R, ov.DRUM_H_LT
PANEL_CENTER_T = ov.PANEL_CENTER_T            # 120 — center-zone thickness (X)
PANEL_CORNER_T = ov.PANEL_CORNER_T            # corner-zone thickness (report §2.1)
PANEL_FLOOR_GAP = ov.PANEL_FLOOR_GAP          # 217 — center-zone leaf-bottom (= tbs_constants, via ov)
from tbs_constants import APRON_STRIP_TOP, APRON_STRIP_NEAR, APRON_STRIP_FAR, APRON_PIVOT_LEAF_Z0
from tbs_constants import APRON_PIVOT_SEAL_T, APRON_PIVOT_LEAF, APRON_PIVOT_FIXED, APRON_PIVOT_LAP, APRON_PIVOT_BACK_T, APRON_PIVOT_CLEAT_Z
from tbs_constants import PANEL_FLOOR_GAP_SIDE, FLOOR_PLATE_T, WALKWAY_GRATE_WALL_GAP, WALKWAY_FAR_INNER_YD
from tbs_constants import LT_STAY_TURN_L, LT_STAY_TURN_D
from tbs_constants import (LT_SILL_H, LT_HEADER_H, LT_BEAM_NOTCH_DEG, LT_BRG_BORE, LT_BRG_W, LT_STUB_FLANGE_OD,
                           LT_STUB_FLANGE_T, LT_RETAINER_OD, LT_RETAINER_T, LT_DRUM_Z_BOT, LT_TBEAM_Z0,
                           LT_UBRG_ZC, LT_TOPRING_Z0, LT_TOPRING_H, LT_COLLAR_Z0, LT_COLLAR_H,
                           LT_STUB_SHAFT_L, LT_STUB_BOT_L, LT_BRG_PLATE_BORE_UP, LT_BRG_PLATE_BORE_LO)
from tbs_constants import HP_LATCH_YD, HP_LATCH_ZS, HP_LATCH_TAB_T, HP_LATCH_FACE_X, HP_LATCH_CAM_D, HP_LATCH_STRIKE_T
from tbs_constants import PANEL_CORNER_YD_L, PANEL_CORNER_YD_R
from tbs_constants import DOOR_FRAME_FACE, DOOR_FRAME_DEPTH, CARGO_DOOR_LEAF_T, CARGO_DOOR_PIN_X, CARGO_DOOR_PIN_YD, CARGO_DOOR_FOLD_YD, CONTAINER_DOOR_END_X
from tbs_constants import (DOOR_FRAME_YD0, DOOR_FRAME_YD1, DOOR_FRAME_W, DOOR_FRAME_STILE_L, DOOR_OPENING_H, DOOR_OPENING_W, DOOR_REVEAL,
                           DOOR_HINGE_X, DOOR_STILE_X, DOOR_SILL_SCREW_L, DOOR_SILL_SCREW_D, DOOR_SILL_SCREW_HEAD_D, DOOR_SILL_SCREW_HEAD_H, DOOR_SILL_SCREW_YDS,
                           DOOR_TAB_T, DOOR_TAB_H, DOOR_TAB_ZS, DOOR_TAB_X0, DOOR_TAB_L, DOOR_TAB_BOLT_DZ, DOOR_TAB_BOLT_X, DOOR_TAB_BACK_W, DOOR_TAB_BACK_T, DOOR_TAB_PLY_NOTCH,
                           DOOR_TIE_YD, DOOR_TIE_Z, DOOR_TIE_SPACER_N, DOOR_TIE_HEAD_N, HEADER_PLATE_T, HEADER_PLATE_H, HEADER_PLATE_Z0,
                           HEADER_PLATE_X0, HEADER_PLATE_BOLT_Z, HEADER_PLATE_BOLT_YDS, LT_FRAME_ANCHOR_L, LT_FRAME_ANCHOR_D,
                           LT_FRAME_WASHER_OD, LT_FRAME_WASHER_T, LT_FRAME_RIVNUT_FL_D, LT_FRAME_RIVNUT_FL_T, LT_FRAME_RIVNUT_BODY_D,
                           LT_FRAME_RIVNUT_SET_L)
from tbs_constants import HP_APERTURE_R, HP_FIXED_PLY_T, HP_FIXED_BOX_T, HP_CUT_SEAL_W, HP_PULL_HANDLE_YD, HP_PULL_HANDLE_Z, LT_DRUM_HANDLE_Z, LT_HANDLE_STILE_W, HP_LATCH_H, HP_LATCH_BAR_W, HP_LATCH_TAB_IN, HP_LATCH_STRIKE_IN, HP_LATCH_HEAD_L, HP_LATCH_HEAD_D, HP_LATCH_SHANK_D, HP_LATCH_CAM_REACH, HP_LATCH_CAM_T, HP_LATCH_ARM_L, HP_LATCH_ARM_D, LT_FRAME_RHS, LT_FRAME_T, LT_RIVET_D, LT_BRG_OD, LT_BAY_EDGE_L_LEG, LT_BAY_EDGE_L_T, LT_BAY_EDGE_RIVET_IN, LT_BAY_EDGE_POST_RIVET_IN, LT_SIDE_SEAL_T, PIVOT_PLATE_BOLT_D, PIVOT_COLLAR_Z0, PIVOT_COLLAR_OD, PIVOT_COLLAR_H, PIVOT_THRUST_OD, PIVOT_THRUST_H, APRON_BASE_TOP, APRON_HOLDER_T, APRON_HOLDER_Z0, APRON_HOLDER_Z1, APRON_STRIP_T, APRON_CHAM, APRON_LIP_DROP, APRON_B2_GAP, APRON_B2_H, APRON_LATCH_W, APRON_LATCH_PRJ, APRON_LATCH_BODY_H, APRON_LATCH_KEEPER_H, APRON_LATCH_KEEPER_T, APRON_LATCH_GAP, APRON_LATCH_IN_STILE, APRON_LATCH_IN_BAY
from tbs_constants import (HP_CORNER_BAYS, hp_skin_gap, HP_UCH_LEG, HP_UCH_W, HP_UCH_H, HP_UCH_T, HP_SKIN_STANDOFF,
                           HP_RIB_W, HP_RIB_T, HP_RIB_TOP_GAP, HP_FELT_T, HP_FELT_W, HP_NOTCH_CLR, HP_NOTCH_CLR_Z, HP_SKIN_NOTCHES)
from tbs_constants import HP_FACE_SKIN_INT_RIVET_YDS, HP_FACE_SKIN_INT_RIVET_ZS, HP_FACE_SKIN_TOP_RIVET_YDS, HP_FACE_SKIN_TOP_RIVET_Z
from tbs_constants import HP_SLOT_STRIP_Z, HP_SLOT_STRIP_CAP_Z, HP_SLOT_STRIP_YDS, HP_SLOT_STRIP_RIVET_ZS, HP_SLOT_STRIP_NOTCH, hp_slot_strip_rivets, hp_slot_strip_low_rivets
from tbs_constants import HP_FACE_SKIN_EXT_X, HP_FACE_SKIN_EXT_YD, HP_FACE_SKIN_EXT_Z1, HP_FACE_SKIN_NOTCH, HP_FACE_SKIN_INT_YD, HP_FACE_OPEN_W, HP_FACE_OPEN_Z, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R
from tbs_constants import HP_JAMB_YD_L, HP_JAMB_YD_R, HP_TOP_RAIL_Z0, HP_EPDM_W, HP_EPDM_GAP, BRACE_RHS, PANEL_SKIN_T, BAY_BACK_X, HP_STILE_W, DOOR_FRAME_X0, HP_TOP_RAIL_D, HP_BOX_BOLT_D, HP_BOX_BOLT_L, HP_BOX_SLEEVE_OD, HP_BOX_SLEEVE_L, HP_BOX_NUT_H, HP_BOX_NUT_W, HP_BOX_BOLT_YD, HP_BOX_BOLT_ZS, HP_STILE_CL_YD, HP_FIXED_BOX_YD1, HP_FAR_BOX_YD0, HP_FAR_BOX_D, HP_STILE_Z0, HP_STILE_YD0, LT_STAY_ANCHOR_Z, LT_STAY_PANEL_YD

# Cargo-door hinge X (DOOR_HINGE_X: vertical hinge axis, at the leaf-thickness centerline just
# outside the door frame). Each leaf is built in LOCAL coords with its origin at
# this hinge so a Dynamic-Component RotZ swings it open/closed.
PANEL_FLOOR_GAP_SIDE = PANEL_FLOOR_GAP_SIDE   # 282 — corner-zone stepped bottom (clears the bare walkway cantilever legs; hingepanel Sheet 15)
YD_L, YD_R = ov.PANEL_CORNER_YD_L, ov.PANEL_CORNER_YD_R   # 653, 1709 step lines
FAN_B_YD, FAN_B_H = ov.FAN_B_YD, ov.FAN_B_H

C_STEEL, C_ALUM, C_PLY = draw.C_STEEL, draw.C_ALUM, draw.C_PLY
C_PLASTIC = draw.C_PLASTIC                       # 1/8″ HDPE panel skins + bay (rev11; C_PLY now = wood fan band only)
C_DRUM, C_GASKT, C_RAIL, C_CARR = draw.C_DRUM, draw.C_GASKT, draw.C_RAIL, draw.C_CARR
# The two seal TYPES render in DISTINCT colors (2026-08-31) so they can never be confused
# with each other — nor with the steel-grey structure:
#   C_SEAL  (green)  = the BRUSH seals — a moving part runs through them (drum running gap, apron base).
#   C_GASKT (brown)  = the EPDM compression seals (panel perimeter on all four edges, the vertical
#                      and cut seals) — the project-standard gasket brown.
# (Both were formerly two shades of GREEN, which read as one thing; brown EPDM + green brush is the
# clear split. The door-frame seal LIPS are NOT C_RAIL steel-grey — that read as structure, 2026-07-18.)
C_SEAL  = "#2FA84F"   # BRUSH seals (green)
C_GASKT = draw.C_GASKT  # EPDM compression seals — project-standard gasket brown (#5A3020), distinct from the green brush
C_SHELL, C_VALVE = draw.C_SHELL, draw.C_VALVE

PANEL_Z_BOT = PANEL_FLOOR_GAP                 # 80 — bottom edge (floor gap)
from tbs_constants import PANEL_Z_TOP            # panel top edge (swings about the Ø89 pivot post)
CORNER_BOT = PANEL_FLOOR_GAP_SIDE             # 282 — corner apron/skin split at the leaf-bottom line: the
#   fold-down apron runs FULL height up to the leaf (hingepanel Sheet 16), meeting the fixed corner skin
#   (far = HDPE corner, near = Fan-B ply band) at 282. (Was LT_CAGE_BOT+50=190, the old bottom-beam TOP, when
#   the rail sat in the apron's gap; the rail is now raised to the leaf line, so the apron no longer stops short.)
PLY_T  = HP_FIXED_PLY_T   # real plywood thickness (12mm exterior BC). Inset on the INTERIOR face of the 40mm frame zone.
PLY_X0 = 40 - PLY_T   # 28 — ply front face (X28..40 = interior 12mm; the 40mm frame zone stays around it)
CHAM   = PLY_T   # plywood↔plywood joint chamfer: 45° across the 12mm ply (hingepanel Sheet 16 Detail E)

# ── Option A — housed revolving-door light lock (Ø800 balanced) ───────────────
# Fixed housing with two opposed 80° openings (exterior + interior-onto-walkway,
# 180° apart) + a single-opening C-shell drum rotating inside. Openings <90° so
# the drum opening can never bridge both at once → light-tight at all rotations.
# All dimensions come from tbs_constants (via ov) — single source of truth.
HOUSING_R = ov.LT_HOUSING_R           # 400 — fixed housing radius (Ø800 OD)
HOUSING_T = ov.LT_HOUSING_T           # 5 — housing wall (UV-HDPE skin)
DRUM_OR = ov.LT_DRUM_OR               # 382 — drum outer radius (Ø764), 13mm running gap
DRUM_T = ov.LT_DRUM_T                 # 3 — drum wall → ~Ø758 bore, ~487mm passage
DRUM_CAP_T = LT_CAP_TOP_T          # 8mm 6061-T6 Al end caps (both identical; carry the bolted stub-shaft hubs into the bearings)
DRUM_CAP_R = LT_CAP_OD / 2         # 377.5 — caps nest inside the shell (shell laps over the rim)
OPENING_DEG = ov.LT_OPENING_DEG       # 80 — each opening arc (<90°)
APERTURE_R = HP_APERTURE_R            # 418 — panel aperture radius around housing
NEW_YD_L = YD_L                       # 653 — widened center-zone step lines
NEW_YD_R = YD_R                       # 1709  (PANEL_CORNER_YD_L/R from constants)
APER_L = DRUM_CY - APERTURE_R         # 763 — aperture edge (near)
APER_R = DRUM_CY + APERTURE_R         # 1599 — aperture edge (far)

# ── Rotation transport geometry (rev10 — supersedes the slide) ───────────────
PIVOT_X, PIVOT_YD = ov.PIVOT_X, ov.PIVOT_YD       # 175, 2287 — vertical swing axis
LOCK = ov.SWING_LOCK_DEG                           # 56 — transport swing angle
CUT = ov.PANEL_CUT_YD                              # 180 — fixed-left / swing cut
FAR0 = ov.FAR_STRIP_YD0                            # 2287 — fixed-far strip start (= pivot)
WALL_FAR = 2000                                    # context far extent — reaches the stay wall anchor
from tbs_constants import LT_STAY_Z as STAY_Z      # (bottom, top) transport-stay heights — single-sourced
LOCK_BOLT = (20, HP_STILE_CL_YD)                   # the swinging frame's LEFT (free-edge) stile CL — sets the wall-anchor X
# perimeter 50×50 RHS STILE (Yd≈205, centred on the stile at the swing cut) — STEEL load
# path, not the 1/8″-HDPE skin. Relocated from the mid-corner (Yd350, which the rev11 plastic
# skin left unbacked above the Z1225 ply band); the stile is also the farthest point from
# the pivot (FAR0=2287) → best lever arm for the transport-stay couple.


def _rot_pt(x, y, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return PIVOT_X + (x - PIVOT_X) * c - (y - PIVOT_YD) * s, PIVOT_YD + (x - PIVOT_X) * s + (y - PIVOT_YD) * c


SOCKET = _rot_pt(LOCK_BOLT[0], LOCK_BOLT[1], LOCK)  # transport position of the free-edge stile (1814, 994)

TAGS = ["Context", "Door Frame", "Pivot Axle",
        "Processing Tray", "Walkways", "Film Plane Rails",
        "Near Leaf", "Far Leaf", "Lock anchor", "Panel skin",
        "Plywood",            # fixed leaf plywood — split off the leaf steel so scenes can drop it
        "Panel Swing",        # dynamic-component moving group (the swinging assembly)
        "Fan B",              # Fan B body/duct/ply band — taggable so scenes can hide it
        "Drum shell",         # Ø800 housing arcs + rotating C-shell — taggable for hiding
        "Cargo Doors",        # dynamic-component swing doors (click to close)
        "Fan B Cable",        # child DC: orange coil shown only when the door is closed
        "Drum Revolve",       # standalone interactive drum+frame sub-assembly (its own scene); hidden elsewhere
        "Bottom Apron",       # fixed full-width base (static) + removable pull-out strips (hide-on-swing DC child)
        "Labels"]             # add_text callouts — shown only in the "Labeled" scene


def lighttrap_labels():
    """Ruby that adds an in-model text callout (with leader) for each major component
    on the 'Labels' tag — instance-anchored at bounds top-centre, plus point-anchored
    for parts nested inside a DC."""
    rows = []
    for name, text, dx, dy, dz in LIGHTTRAP_LABELS:
        rows.append(draw.ruby_component_label(name, text, dx, dy, dz))
    for row in LIGHTTRAP_POINT_LABELS:
        if isinstance(row[0], str):                 # (part name, text, leader) — tip on that part
            rows.append(draw.ruby_part_label(*row))
            continue
        x, y, z, text, dx, dy, dz = row
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


# ── Ghosted container context (end opening only) ─────────────────────────────

def context(left_walkway=True, x_far=None):
    """Low-alpha FLOOR stub (ground reference only) so the assembly reads in place
    without modeling the whole container. (Roof + side walls are NOT drawn — they
    break the DC click/swing interaction; see below.)

    left_walkway: include the ghosted left walkway deck + drum-exit punch-out
    (default True = operating; byte-identical). The transport model passes False —
    the left walkway is the removable lift-out, taken out for transport.
    x_far: far (+X) edge of the stub (default None = operating extent, X=1600,
    byte-identical). The transport model passes a value so the container crops to
    the same plane as its tray / walkway / rail partials."""
    # The container's cargo-door END — where the ISO cargo doors CLOSE — is the DOOR_HINGE_X plane
    # (−85; the cargo-door builder hinges the closed leaves here). The ghost ends there, so the doors
    # can close against it and the door-frame + fold-down apron read INSIDE the shell. The drum BAY
    # reaches further out (to BAY_FRONT_X=−890) as the DEPLOYED external light-lock vestibule that
    # swings in for transport — so it legitimately sits BEYOND this closing plane while operating.
    x0 = DOOR_HINGE_X
    xlen = (x_far if x_far is not None else 2000) - x0
    # FLOOR ONLY — a low-alpha ground datum from the cargo-door end (DOOR_HINGE_X) to the +X crop.
    # The roof + both side walls are intentionally NOT drawn: at any alpha they intercept the DC
    # click/swing interaction (the Panel-Swing + Cargo-Door dynamic components stop animating) and
    # box in the corner mechanism. Keep the floor as the only reference.
    parts = [
        ruby_box("Floor (context)", x0, 0, -WALL_T, xlen, C_WID, WALL_T,
                 color=C_SHELL, alpha=0.25),
    ]
    # The left walkway + drum-exit punch-out (the amber lift-out decks) are now built by
    # liftout_walkways() as a CHILD of the Panel Swing DC so they HIDE when the panel
    # swings open (lifted out for transport). `left_walkway` is retained for the API.
    return '\n'.join(parts)


# ── Fixed RHS door frame (seal landing, X just outboard of the panel) ────────

def door_frame():
    """Fixed door frame, one weldment inside the container's cargo doorway (DOOR_OPENING_W × DOOR_OPENING_H): a 2×1×0.120in
    RHS threshold + two stiles at X DOOR_FRAME_X0..DOOR_FRAME_X0+DOOR_FRAME_DEPTH and a ¼×4in HEADER PLATE across the stile
    tops, bolted to the inside face of the container's door header. Stiles + plate share one landing plane, one
    compressed-EPDM gap (HP_EPDM_GAP) exterior of the panel, so the perimeter EPDM compresses on them (hingepanel Sheet 19)."""
    FW, FD = DOOR_FRAME_FACE, DOOR_FRAME_DEPTH   # 2in seal-landing FACE (Yd) × 1in DEPTH (X)
    x0, y0, y1 = DOOR_FRAME_X0, DOOR_FRAME_YD0, DOOR_FRAME_YD1
    dark, brass, d = "#40444A", "#C08040", LT_FRAME_ANCHOR_D
    parts = [
        ruby_box("Door Frame threshold (2×1×0.120in RHS)", x0, y0, 0, FD, DOOR_FRAME_W, FW, color=C_RAIL),
        ruby_box("Door Frame left stile (2×1×0.120in RHS)", x0, y0, FW, FD, FW, DOOR_FRAME_STILE_L, color=C_RAIL),
        ruby_box("Door Frame right stile (2×1×0.120in RHS)", x0, y1 - FW, FW, FD, FW, DOOR_FRAME_STILE_L, color=C_RAIL),
        ruby_box("Door Frame header plate (¼×4in flat bar)", HEADER_PLATE_X0, y0, HEADER_PLATE_Z0, HEADER_PLATE_T, DOOR_FRAME_W, HEADER_PLATE_H, color=C_RAIL,
                 hole_axis="x", cutouts=[(a, a + HEADER_PLATE_NOTCH, HP_CORNER_Z_TOP, HEADER_PLATE_Z1) for a in (y0, y1 - HEADER_PLATE_NOTCH)]),
        *(ruby_box("Casting foam pad (3/8in closed-cell)", HP_CAST_FOAM_X0, a, HP_CORNER_Z_TOP, HP_CAST_FOAM[0], HP_CAST_FOAM[1], HP_CAST_Z0 - HP_CORNER_Z_TOP, color=C_GASKT)
          for a in (0, C_WID - HP_CAST_FOAM[1])),
    ]
    # header plate → container door header: M10×50, heads inside, into blind rivet nuts in the header's inside face
    for yb in HEADER_PLATE_BOLT_YDS:
        zb = HEADER_PLATE_BOLT_Z
        parts += [
            draw.ruby_bolt("Door Frame header bolt M10", -HP_EPDM_GAP - LT_FRAME_ANCHOR_L, yb, zb, LT_FRAME_ANCHOR_L, radius=d / 2, axis="x", color=dark,
                           head="far", nut=None, spec="91280A642", washer_spec="91166A280", washers=(1, 0)),   # washer under the head, on the plate's room face
            ruby_cylinder("Door Frame header rivet nut M10", HEADER_PLATE_X0 - LT_FRAME_RIVNUT_FL_T - LT_FRAME_RIVNUT_SET_L, yb, zb,
                          LT_FRAME_RIVNUT_BODY_D / 2, LT_FRAME_RIVNUT_SET_L, axis="x", color=brass),
        ]
    # threshold → container door sill: self-drilling screws straight down
    for yb in DOOR_SILL_SCREW_YDS:
        parts += [ruby_cylinder("Door Frame sill screw #14", DOOR_STILE_X, yb, FW - DOOR_SILL_SCREW_L, DOOR_SILL_SCREW_D / 2, DOOR_SILL_SCREW_L, axis="z", n=8, color=dark),
                  ruby_cylinder("Door Frame sill screw #14 head", DOOR_STILE_X, yb, FW, DOOR_SILL_SCREW_HEAD_D / 2, DOOR_SILL_SCREW_HEAD_H, axis="z", n=12, color=dark)]
    return '\n'.join(parts)


# ── Hinged stepped panel (3 zones, drum aperture, seal, hinges, latches) ─────

def cam_latch(zl):
    """Lift-and-turn cam latch (McMaster 1619A74) on a 6mm BRIDGE TAB: a stand-off bar welded to the leaf
    free-edge stile's interior face carries the tab back over the swing cut onto the fixed left box. The
    latch mounts through the tab (handle interior, body toward the door); its cam sits behind the box's
    interior flange + strike doubler and draws the leaf outward onto its frame stop. Released, the cam turns
    up into a vertical slot so the leaf swings clear (hingepanel Sheet 12 Detail A). Swings with the leaf."""
    yl, xf = HP_LATCH_YD, HP_LATCH_FACE_X
    xs = STILE_RHS                                          # 50.8 — stile interior face (frame_hooks draws it from X0)
    xt = xf - HP_LATCH_TAB_T                                # tab exterior face
    ys0, ys1 = LOCK_BOLT[1] - STILE_RHS / 2, LOCK_BOLT[1] + STILE_RHS / 2
    xc = xf - HP_LATCH_CAM_D                                # cam bearing face (on the strike doubler)
    HB, HSr, HS, GRIP = HP_LATCH_HEAD_L, HP_LATCH_ARM_D // 2, HP_LATCH_ARM_L, 60   # head (1.26in) + handle arm radius/length + grip
    xarm = xf + HB - 10 + HS
    return '\n'.join([
        ruby_box("Cam latch stand-off bar", xs, ys1 - HP_LATCH_BAR_W, zl - HP_LATCH_H // 2, xt - xs, HP_LATCH_BAR_W, HP_LATCH_H, color=C_STEEL),
        ruby_box("Cam latch bridge tab", xt, yl - HP_LATCH_TAB_IN, zl - HP_LATCH_H // 2, HP_LATCH_TAB_T, ys1 - (yl - HP_LATCH_TAB_IN), HP_LATCH_H, color=C_STEEL),
        draw.ruby_cylinder("Cam latch 1619A74", xf, yl, zl, HP_LATCH_HEAD_D // 2, HB, axis="x", color=C_VALVE),
        draw.ruby_cylinder("Cam latch 1619A74 shank", xc, yl, zl, HP_LATCH_SHANK_D // 2, xt - xc, axis="x", color=C_VALVE),
        ruby_box("Cam latch 1619A74 cam", xc - HP_LATCH_CAM_T, yl - HP_LATCH_CAM_REACH - HP_LATCH_SHANK_D // 2, zl - HP_LATCH_SHANK_D // 2,
                 HP_LATCH_CAM_T, HP_LATCH_CAM_REACH + HP_LATCH_SHANK_D, HP_LATCH_SHANK_D, color=C_VALVE),
        draw.ruby_cylinder("Cam latch handle arm", xf + HB - 10, yl, zl, HSr, HS, axis="x", color=C_VALVE),
        draw.ruby_cylinder("Cam latch grip (bent up)", xarm, yl, zl, HSr, GRIP, axis="z", color=C_VALVE),
        draw.ruby_sphere("Cam latch handle elbow", xarm, yl, zl, HSr, color=C_VALVE),
    ])


def corner_beams():
    """The swinging leaf's corner-bay top + bottom beams (2×2×0.120 RHS, door plane X0): near = free-edge stile →
    near center-zone jamb, far = far jamb → pivot-edge stile (hingepanel Sheet 8). The bay-wall HDPE rivets to them."""
    R = BRACE_RHS
    zt, zb = LT_CAGE_TOP - R, PANEL_FLOOR_GAP_SIDE
    ys, yj = HP_STILE_YD0 + R, HP_JAMB_YD_R + R
    return '\n'.join(ruby_box(f"{nm} bay {tag} beam (2×2×0.120 RHS)", 0, y0, z, R, y1 - y0, R, color=C_STEEL)
                     for nm, y0, y1 in (("Near", ys, HP_JAMB_YD_L), ("Far", yj, PIVOT_YD - HP_STILE_W))
                     for tag, z in (("top", zt), ("bottom", zb)))


def _gaps(lo, hi, cuts):
    """[lo, hi] less each (c0, c1) cut — the runs left between notches."""
    runs, z = [], lo
    for c0, c1 in sorted(cuts):
        if c1 > lo and c0 < hi:
            if c0 > z:
                runs.append((z, c0))
            z = max(z, c1)
    return runs + ([(z, hi)] if z < hi else [])


def corner_skins():
    """Corner-zone skins (hingepanel Sheet 20), both faces of each corner bay: 1/8in HDPE floating in a 9001K936 Al
    U-channel whose inner leg is bonded to the frame face round the bay (open end flush with the bay edge), so each skin
    stands HP_SKIN_STANDOFF off the frame face; one 1×1×1/8in Al angle rib per skin on the bay CL. On the interior face the
    stile-side channel stops HP_NOTCH_CLR short of each stile fitting (HP_SKIN_NOTCHES) and the skin is notched round it."""
    R, L, W, H, T, C = BRACE_RHS, HP_UCH_LEG, HP_UCH_W, HP_UCH_H, HP_UCH_T, HP_NOTCH_CLR
    so, st = HP_SKIN_STANDOFF, PANEL_SKIN_T
    p = []
    for nm, y0, y1, z0, z1 in HP_CORNER_BAYS:
        gy, gz = hp_skin_gap(y1 - y0 + 2 * L), hp_skin_gap(z1 - z0 + 2 * L)
        sy0, sy1, sz0, sz1 = y0 - (L - gy), y1 + (L - gy), z0 - (L - gz), z1 + (L - gz)
        yc = (y0 + y1) / 2
        stile_edge = "near" if nm == "NEAR" else "far"
        for face, sg, xf in (("exterior", -1, 0), ("interior", 1, R)):
            cuts = [(c0 - HP_NOTCH_CLR_Z[nm], c1 + HP_NOTCH_CLR_Z[nm]) for c0, c1 in HP_SKIN_NOTCHES[nm]] if sg > 0 else []
            xs = xf + sg * so if sg > 0 else xf - so - st          # skin's low-X face
            xo = xf if sg > 0 else xf - W                          # channel's low-X face
            skin = f"Corner skin {nm} {face} (1/8in HDPE)"
            if cuts:   # field + the notched strip along the stile-side edge
                ya, yb = (y0 + C, sy1) if stile_edge == "near" else (sy0, y1 - C)
                ea, eb = (sy0, y0 + C) if stile_edge == "near" else (y1 - C, sy1)
                p.append(ruby_box(skin, xs, ya, sz0, st, yb - ya, sz1 - sz0, color=C_PLASTIC, alpha=0.6))
                p += [ruby_box(f"{skin} edge", xs, ea, za, st, eb - ea, zb_ - za, color=C_PLASTIC, alpha=0.6)
                      for za, zb_ in _gaps(sz0, sz1, cuts)]
            else:
                p.append(ruby_box(skin, xs, sy0, sz0, st, sy1 - sy0, sz1 - sz0, color=C_PLASTIC, alpha=0.6))
            # channel per edge: web on the frame side + the two legs (inner bonded to the frame, outer over the skin)
            for edge, ya, yb, za, zb_ in (("near", y0 - H, y0, z0 - H, z1 + H), ("far", y1, y1 + H, z0 - H, z1 + H),
                                          ("bottom", y0, y1, z0 - H, z0), ("top", y0, y1, z1, z1 + H)):
                tag = f"Corner U-channel 9001K936 {nm} {face} {edge}"
                for za, zb_ in (_gaps(za, zb_, cuts) if edge == stile_edge else [(za, zb_)]):
                    web = (ya, yb - (H - T), za, zb_) if edge == "near" else (ya + (H - T), yb, za, zb_) if edge == "far" else \
                          (ya, yb, za, zb_ - (H - T)) if edge == "bottom" else (ya, yb, za + (H - T), zb_)
                    p.append(ruby_box(f"{tag} web", xo, web[0], web[2], W, web[1] - web[0], web[3] - web[2], color=C_ALUM))
                    for leg, xl in (("bonded leg", xf - T if sg < 0 else xf), ("outer leg", xo if sg < 0 else xo + W - T)):
                        p.append(ruby_box(f"{tag} {leg}", xl, ya, za, T, yb - ya, zb_ - za, color=C_ALUM))
                    f = H - HP_FELT_W                              # felt on the outer leg, from its open end
                    fa = (ya + f, yb, za, zb_) if edge == "near" else (ya, yb - f, za, zb_) if edge == "far" else \
                         (ya, yb, za + f, zb_) if edge == "bottom" else (ya, yb, za, zb_ - f)
                    p.append(ruby_box(f"Corner felt strip {nm} {face} {edge}", xo + T if sg < 0 else xo + W - T - HP_FELT_T, fa[0], fa[2], HP_FELT_T, fa[1] - fa[0], fa[3] - fa[2], color=C_GASKT))
            # rib: flat leg on the skin's inner face, upright leg into the cavity (stands on the frame, a gap at the top)
            xr = xf + sg * so - (HP_RIB_T if sg > 0 else 0)
            p.append(ruby_box(f"Corner rib {nm} {face} (1×1×1/8in Al angle) flat", xr, yc - HP_RIB_W / 2, z0,
                              HP_RIB_T, HP_RIB_W, z1 - z0 - HP_RIB_TOP_GAP, color=C_ALUM))
            xu = xr - HP_RIB_W + HP_RIB_T if sg > 0 else xr
            p.append(ruby_box(f"Corner rib {nm} {face} (1×1×1/8in Al angle) upright", xu, yc - HP_RIB_T / 2, z0,
                              HP_RIB_W, HP_RIB_T, z1 - z0 - HP_RIB_TOP_GAP, color=C_ALUM))
    return '\n'.join(p)


def hinge_panel(seals=True):
    """Detailed cargo-door panel: skins + center frame + (seals) + 2 cam latches + pull
    handle. seals=True draws the full-width perimeter strips, which lighttrap's swing split then erases; the closed
    design's seals are swing_top_seal() + the fixed boxes' own strips (near_leaf, far_leaf), which panel_pivot() uses."""
    parts = []

    # Near corner (free-edge side) and far corner (pivot side): 2×2 RHS bay beams + floating HDPE skins on both faces
    # (corner_skins). Their bottoms STEP UP to PANEL_FLOOR_GAP_SIDE to clear the bare walkway cantilever bracket legs
    # when the walkway is lifted out for transport (hingepanel Sheet 15); the center zone keeps the low bottom over the tray.
    parts.append(corner_beams())
    parts.append(corner_skins())
    parts.append(face_skins())
    parts.append(slot_strip())
    parts.append(pivot_corner_leaf())

    # Center-zone FRAME (hingepanel Sheet 8): two 2×2×0.120 RHS jambs, each butted + welded to a drum-cage
    # post's OUTBOARD face (so cage + frame are one weldment), running from the cage's own bottom up under the
    # leaf TOP RAIL. The drum header is the cage's own back top rail (drum_frame). The interior pull handle
    # bolts to the near jamb.
    jz0, jz1 = HP_JAMB_Z0, HP_TOP_RAIL_Z0
    for nm, jy in (("L", HP_JAMB_YD_L), ("R", HP_JAMB_YD_R)):
        parts.append(ruby_box(f"Center-zone jamb {nm} (2×2×0.120 RHS)", 0, jy, jz0, BRACE_RHS, BRACE_RHS, jz1 - jz0, color=C_STEEL))
        parts.append(ruby_box(f"Center-zone jamb {nm} foot cap (1/8in)", 0, jy, jz0 - HP_TUBE_CAP_T, BRACE_RHS, BRACE_RHS, HP_TUBE_CAP_T, color=C_STEEL))
    # Leaf TOP RAIL — free-edge stile → pivot-edge stile at the panel top (Sheet 8): 2×1×0.120 RHS on edge, exterior flush
    ry0 = LOCK_BOLT[1] + STILE_RHS / 2
    parts.append(ruby_box("Leaf top rail (2×1×0.120 RHS on edge)", 0, ry0, HP_TOP_RAIL_Z0, HP_TOP_RAIL_D,
                          (PIVOT_YD - HP_STILE_W) - ry0, PANEL_Z_TOP - HP_TOP_RAIL_Z0, color=C_STEEL))

    # (Housing-aperture neoprene lining strips omitted in this model — they read
    # as distracting brown bands flanking the drum opening.)

    # EPDM perimeter gasket — 8694K97 strips on the panel exterior face, drawn at the closed gap HP_EPDM_GAP, compressed
    # against the door frame (and the top/bottom seal lips) by the cam latches.
    # (seals=False when aggregated into overview/construction via panel_pivot(), which draws the closed seal set.)
    if seals:
        gw, gt = HP_EPDM_W, HP_EPDM_GAP
        z0, z1 = PANEL_Z_BOT, PANEL_Z_TOP
        dg0, dg1 = DRUM_CY - HOUSING_R - 15, DRUM_CY + HOUSING_R + 15  # clear housing aperture
        # bottom + top strips run on the panel edges, notched around the housing
        parts.append(ruby_box("EPDM seal bottom L", -gt, 0, z0, gt, dg0, gw, color=C_GASKT, alpha=0.5))
        parts.append(ruby_box("EPDM seal bottom R", -gt, dg1, z0, gt, C_WID - dg1, gw,
                              color=C_GASKT, alpha=0.5))
        # top strip runs continuously full-width (panel top edge is the solid header)
        parts.append(ruby_box("EPDM seal top", -gt, 0, z1 - gw, gt, C_WID, gw, color=C_GASKT, alpha=0.5))
        zs = PANEL_FLOOR_GAP_SIDE     # left/right side seals sit in the stepped corner zones (raised bottom)
        parts.append(ruby_box("EPDM seal left", -gt, 0, zs, gt, gw, z1 - zs, color=C_GASKT, alpha=0.5))
        parts.append(ruby_box("EPDM seal right", -gt, C_WID - gw, zs, gt, gw, z1 - zs,
                              color=C_GASKT, alpha=0.5))

    # (Piano hinges retired 2026-11-05 with the pull-out-apron redesign — the panel swings on the
    # Ø89 pivot post, not an edge hinge; see report §4.1.)

    # 2 × lift-and-turn cam latches (McMaster 1619A74) — interior face, OPENING edge only
    # (the pivot edge is hinged; a frame stop takes the outward direction — report §4.2).
    # Heights set for comfortable standing operation: top LOWERED, bottom RAISED (2026-08-31).
    for lz in HP_LATCH_ZS:
        parts.append(cam_latch(lz))

    # Interior pull handle — off-the-shelf McMaster 1871A65 round pull handle (the SAME part as the
    # drum handle; bent rod, flat end tabs, 2.06in high), 4 screws into M6 rivet-nuts in the structural
    # FRAME: the left drum-aperture jamb (the 120mm center-zone stud just left of the Ø800 housing),
    # NOT the 1/8″ HDPE skin. Interior face. The swing pivots on the FAR edge, so this near-of-center
    # jamb keeps good leverage while landing the load on steel right beside the drum (report §4.3).
    hy = HP_PULL_HANDLE_YD                                # on the near center-zone jamb (HP_JAMB_YD_L..+2in)
    xf = BRACE_RHS + PANEL_SKIN_T                         # jamb interior face + the interior HDPE skin (Sheet 5)
    parts += pull_handle_1871a65("Pull handle", xf, +1, hy, HP_PULL_HANDLE_Z, "#202020")
    return '\n'.join(parts)


# ── Revolving light-trap drum (detailed) ─────────────────────────────────────

def drum_housing(cx, cy):
    """FIXED part of the housed revolving door: the Ø800 housing (two opposed
    80° openings — exterior + interior/walkway, 180° apart) + the 4 opening-edge
    U-channels. Translates with the panel but does NOT revolve, so it sits in the
    moving assembly OUTSIDE the rotating Drum Rotor sub-component. The SKF 6215
    bearings live with the axle beams in drum_frame() (they carry the drum, not the
    housing skin)."""
    H, ZB, od = DRUM_H, PANEL_Z_BOT, OPENING_DEG
    HZB, HZT = LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP   # skin main span (180..2184 — the beam INNER faces)
    HH = HZT - HZB
    BEAM_TOP, BEAM_BOT = LT_CAGE_TOP, LT_CAGE_BOT   # 2234, 140 — beam OUTER faces; skin + mullions extend to here
    DI = math.degrees(LT_PANEL_INSET / (HOUSING_R - HOUSING_T / 2))   # panel + band edges stop short of the mullion web
    parts = []
    # Fixed HOUSING — two solid arcs leaving two od=80° openings (exterior 180° +
    # interior 0°). Spans Z HZB..HZT (bottom-beam top → top-beam under face) so it laps
    # to rim-angle on both axle beams and skirts the two hub gaps (light seal).
    parts.append(draw.ruby_arc_wall("LT Housing arc (near Yd)", cx, cy, HOUSING_R,
                                  HOUSING_T, HH, gap_center_deg=270, gap_deg=180 + od + 2 * DI,
                                  color=C_ALUM, alpha=0.5, z0=HZB))
    parts.append(draw.ruby_arc_wall("LT Housing arc (far Yd)", cx, cy, HOUSING_R,
                                  HOUSING_T, HH, gap_center_deg=90, gap_deg=180 + od + 2 * DI,
                                  color=C_ALUM, alpha=0.5, z0=HZB))
    # SILL + HEADER solid bands — CLOSE the two openings in the skirt zones (below the bottom cap /
    # above the top cap) so no light passes over or under the drum. Solid arc segments fill each
    # opening angle at those Z bands; the drum-region opening stays open. Matches 2D Sheet-2
    # sill/header (80 / 150mm). Without these the full-height opening leaks over/under the drum.
    for zb_band, hb in ((HZB, LT_SILL_H), (HZT - LT_HEADER_H, LT_HEADER_H)):
        for oc in (0, 180):                             # fill the INT (0°) + EXT (180°) opening angles solid
            parts.append(draw.ruby_arc_wall("LT Housing sill/header band", cx, cy, HOUSING_R,
                                          HOUSING_T, hb, gap_center_deg=(oc + 180) % 360,
                                          gap_deg=360 - od + 2 * DI, color=C_ALUM, alpha=0.5, z0=zb_band))
    # Opening-edge H-MULLIONS — the housing is TWO arc panels that SLIDE INTO vertical Al H-bars
    # (double channel) at the 4 opening edges (no welded seam). One slot takes the arc-panel edge
    # (full height), the other takes the sill/header band edge (top+bottom). Symmetric H cross-
    # section, centered on the wall centerline, both slots opening ±S (tangential); mullions run the
    # full extent; their ends tie to the cage rails (mullion ties below).
    SLOT, LG = LT_HBAR_SLOT, LT_HBAR_LEG
    Rc = HOUSING_R - HOUSING_T / 2.0                    # wall centerline radius
    ri, ro = Rc - SLOT / 2, Rc + SLOT / 2               # slot inner/outer walls (accept the 5mm panel edge)
    fi, fo = Rc - LT_HBAR_D / 2, LT_HBAR_FACE_R                           # inner/outer flange outer faces
    ww = LT_HBAR_WEB / 2                                       # half web thickness (tangential)
    hv = [(fo, -LG), (fo, LG), (ro, LG), (ro, ww), (ri, ww), (ri, LG), (fi, LG),
          (fi, -LG), (ri, -LG), (ri, -ww), (ro, -ww), (ro, -LG)]   # H/I outline in (R, S)
    for oc in (0, 180):                                 # INT (0°) + EXT (180°) openings
        for e in (oc - od / 2, oc + od / 2):            # the two edges of each opening
            a = math.radians(e)
            cr, sr = math.cos(a), math.sin(a)
            pts = [(cx + R * cr - Sc * sr, cy + R * sr + Sc * cr) for R, Sc in hv]
            parts.append(draw.ruby_prism(f"LT Housing H-mullion ({e:.0f}deg)", pts, BEAM_BOT,
                                       BEAM_TOP - BEAM_BOT, color=C_ALUM))
    # DRUM-END LIGHT SEALS — black closed-cell foam bands bonded to the housing bore at the drum's
    # top and bottom, wiped by the drum OD; they close the ends of the running gap. One band per
    # 100° housing arc (the openings carry none), modeled compressed to the gap.
    for zs in (LT_DRUM_Z_BOT, DRUM_H - LT_END_SEAL_W):
        for ac in (90, 270):
            parts.append(draw.ruby_arc_wall("LT Drum-end light seal (foam)", cx, cy, HOUSING_R - HOUSING_T,
                                          LT_RUN_GAP, LT_END_SEAL_W, gap_center_deg=(ac + 180) % 360,
                                          gap_deg=360 - (180 - od), color="#1A1A1A", z0=zs))
        # across each opening, on the sill (bottom) / header (top) band bore: closes the ring, so the
        # space beyond each cap reaches only the drum bore, never a housing opening
        for oc in (0, 180):
            parts.append(draw.ruby_arc_wall("LT Drum-end light seal (foam, across the opening)", cx, cy, HOUSING_R - HOUSING_T,
                                          LT_RUN_GAP, LT_END_SEAL_W, gap_center_deg=(oc + 180) % 360,
                                          gap_deg=360 - od, color="#1A1A1A", z0=zs))
    # SKIN EXTENSION (2026-09-08) — extend the fixed skin from the beam INNER faces out to
    # their OUTER faces to close the top/bottom gap: top HZT(2184)→top-beam-top(2234),
    # bottom HZB(180)→bottom-beam-bottom(140). The two central axle beams pass through the skin at 90° + 270° (mid-arc) so
    # the extension is NOTCHED there (LT_BEAM_NOTCH_DEG half-angle) — the notch shows on the 2D cut sheet.
    NOTCH = LT_BEAM_NOTCH_DEG

    def arc_seg(a1, a2, z0, h):                          # a solid arc segment a1→a2° (extrude h from z0)
        parts.append(draw.ruby_arc_wall("LT Housing skin extension", cx, cy, HOUSING_R, HOUSING_T, h,
                                      gap_center_deg=((a1 + a2) / 2 + 180) % 360, gap_deg=360 - (a2 - a1),
                                      color=C_ALUM, alpha=0.5, z0=z0))
    for z0, h in ((HZT, BEAM_TOP - HZT), (BEAM_BOT, HZB - BEAM_BOT)):
        for ac in (90, 270):                             # the two 100° solid arcs, each split by the beam notch
            arc_seg(ac - 50 + DI, ac - NOTCH, z0, h)
            arc_seg(ac + NOTCH, ac + 50 - DI, z0, h)
        for oc in (0, 180):                              # close the openings across the extension too
            parts.append(draw.ruby_arc_wall("LT Housing extension band", cx, cy, HOUSING_R, HOUSING_T, h,
                                          gap_center_deg=(oc + 180) % 360, gap_deg=360 - od + 2 * DI,
                                          color=C_ALUM, alpha=0.5, z0=z0))

    # BEAM-NOTCH LIGHT-SEAL — the two central axle beams pass THROUGH the skin at 90° + 270°, so each
    # extension band is notched (~NOTCH° half-angle) around the beam. A closed-cell EPDM foam gasket
    # (ll-beam-notch-seal) fills each notch gap around the beam, light-tight — a STATIC joint (the beam
    # + housing are both fixed; only the drum rotates). 4 penetrations: top + bottom beams × 90°/270°.
    for z0, h in ((HZT, BEAM_TOP - HZT), (BEAM_BOT, HZB - BEAM_BOT)):
        for ac in (90, 270):
            parts.append(draw.ruby_arc_wall("LT Beam-notch light-seal (EPDM foam)", cx, cy, HOUSING_R,
                                          HOUSING_T, h, gap_center_deg=(ac + 180) % 360,
                                          gap_deg=360 - 2 * NOTCH, color=draw.C_GASKT, alpha=0.6, z0=z0))
    # MULLION TIES — one 1×1×1/8in angle per mullion end, flat leg on the cage rail (on top of the bottom rails, under
    # the top ones), mitered to the mullion. The L-clip rivets to the mullion's outer flange and bolts to the
    # flat leg's other face, so the tie's upstand runs past it.
    T, LEG = LT_TIE_T, LT_TIE_LEG
    ca, sa = math.cos(math.radians(od / 2)), math.sin(math.radians(od / 2))
    rail_yd = LT_TIE_YD1 - LT_FRAME_RHS / 2
    for sx in (1, -1):
        for sy in (1, -1):
            tag = f"{'interior' if sx > 0 else 'exterior'} {'far' if sy > 0 else 'near'}"

            def plan(pts):
                return [(cx + sx * x, cy + sy * y) for x, y in pts]
            flat = plan([(LT_TIE_X0, lt_tie_yd(LT_TIE_X0)), (LT_TIE_X1, lt_tie_yd(LT_TIE_X1)), (LT_TIE_X1, LT_TIE_YD1), (LT_TIE_X0, LT_TIE_YD1)])
            up = plan([(LT_TIE_X1 - T, lt_tie_yd(LT_TIE_X1 - T)), (LT_TIE_X1, lt_tie_yd(LT_TIE_X1)), (LT_TIE_X1, LT_TIE_YD1), (LT_TIE_X1 - T, LT_TIE_YD1)])

            def clip(r0, r1, h=LT_HBAR_CLIP_L / 2):
                return plan([(R * ca - t * sa, R * sa + t * ca) for R, t in ((r0, -h), (r1, -h), (r1, h), (r0, h))])
            for end, zr, d in (("bottom", LT_CAGE_BOT + LT_FRAME_RHS, 1), ("top", LT_CAGE_TOP - LT_FRAME_RHS, -1)):   # rail face, direction off it
                def zb(a, b):
                    return min(zr + d * a, zr + d * b), abs(b - a)
                n = f"({tag} {end})"
                parts.append(draw.ruby_prism(f"LT Mullion tie {n} flat", flat, *zb(0, T), color=C_ALUM))
                parts.append(draw.ruby_prism(f"LT Mullion tie {n} upstand", up, *zb(T, LEG), color=C_ALUM))
                parts.append(draw.ruby_prism(f"LT Mullion L-clip {n} flat", clip(LT_HBAR_FACE_R, LT_HBAR_FACE_R + LEG), *zb(-T, 0), color=C_ALUM))
                parts.append(draw.ruby_prism(f"LT Mullion L-clip {n} leg", clip(LT_HBAR_FACE_R, LT_HBAR_FACE_R + T), *zb(-LEG, -T), color=C_ALUM))
                z0, grip = zb(-T, T)
                parts.append(draw.ruby_bolt(f"LT Mullion tie bolt M8 {n}", cx + sx * LT_TIE_BOLT_X, cy + sy * LT_TIE_BOLT_YD, z0, grip, axis="z",
                                            color="#3A3A42", head="base" if d > 0 else "far", nut="far" if d > 0 else "base",
                                            spec="91280A083", nut_spec="90576A815", washer_spec="91166A270", washers=(1, 1)))
                for ix in (-1, 1):
                    for iy in (-1, 1):
                        z0, h = zb(-LT_FRAME_T, T + 1)
                        parts.append(ruby_cylinder(f"LT Mullion tie rivet {n}", cx + sx * (LT_TIE_BOLT_X + ix * LT_TIE_RIVET_DX / 2),
                                                   cy + sy * (rail_yd + iy * LT_TIE_RIVET_DYD / 2), z0, LT_RIVET_D / 2, h, axis="z", n=8, color="#C9CCD2"))
    # RIVET RING — rolled 1×1×1/8in steel angle (leg-in, heel on the skin bore), one segment per 100°
    # arc at each end, welded to the axle beam at mid-arc: the skin's top + bottom rivet rows land on
    # its upright leg. Top segments hang under the top beam, bottom segments sit on the bottom beam.
    RL, RT, RR = LT_HOUSING_RING_LEG, LT_HOUSING_RING_T, LT_HOUSING_RING_R
    for tag, zv, zh in (("top", LT_HOUSING_RING_Z_TOP - RL, LT_HOUSING_RING_Z_TOP - RT),
                        ("bot", LT_HOUSING_RING_Z_BOT, LT_HOUSING_RING_Z_BOT)):
        for ac in (90, 270):
            gc, gd = (ac + 180) % 360, 360 - LT_HOUSING_RING_ARC
            parts.append(draw.ruby_arc_wall(f"LT Housing rivet ring ({tag} {ac}deg, upright leg)", cx, cy, RR, RT, RL,
                                          gap_center_deg=gc, gap_deg=gd, color=C_STEEL, z0=zv))
            parts.append(draw.ruby_arc_wall(f"LT Housing rivet ring ({tag} {ac}deg, flat leg)", cx, cy, RR - RT, RL - RT, RT,
                                          gap_center_deg=gc, gap_deg=gd, color=C_STEEL, z0=zh))
    # (Bearings + axle beams are built in drum_frame(); the housing here is the fixed outer
    # skin + edge channels + skin extension + mullion ties + rivet ring.)
    return '\n'.join(parts)


def drum_rotor(cx=0, cy=0):
    """ROTATING part of the revolving door: the single-opening C-shell drum +
    caps + top stub shaft + interior pull handle + running-gap wiper brushes. Built
    relative to (cx, cy) so it can live in a NESTED Dynamic Component whose RotZ
    revolves it (the revolving-door action). Pass (0,0) for the DC sub-component
    (origin on the drum axis); drum() passes the absolute drum center for the
    static overview build. Shown at the ENTER position (opening at exterior 180°)."""
    H, ZB, od = DRUM_H, LT_DRUM_Z_BOT, OPENING_DEG   # drum Z derives from the cage + hub stacks (2112.5 / 244.5)
    parts = []
    parts.append(draw.ruby_arc_wall("LT Drum C-shell", cx, cy, DRUM_OR, DRUM_T, H - ZB,
                                  gap_center_deg=180, gap_deg=od,
                                  color=C_LT_DRUM, alpha=0.6, z0=ZB))   # warm tan — distinct from the cool housing skin
    parts.append(ruby_cylinder("LT Drum top cap", cx, cy, H - DRUM_CAP_T, DRUM_CAP_R, DRUM_CAP_T,
                               color=C_ALUM, axis="z"))
    parts.append(ruby_cylinder("LT Drum bottom cap", cx, cy, ZB, DRUM_CAP_R, DRUM_CAP_T,
                               color=C_ALUM, axis="z"))
    # Rolled 1 × 1 × 1/8in Al rim angle at each cap rim (280° C-shell arc — NOT a full ring; the 80° opening
    # has no shell/rim — and gapped at the handle stile), INSIDE the drum: flat leg against the cap's inner face, lip toward the interior.
    # The shell laps + rivets to the lip and ends flush with the cap's outer face.
    for leg_z, lip_z in ((ZB + DRUM_CAP_T, ZB + DRUM_CAP_T), (H - DRUM_CAP_T - LT_RIM_T, H - DRUM_CAP_T - LT_RIM_LEG)):
        for sg in (-1, 1):                                    # two segments: the handle stile (at 0°) stands in the gap
            gc = 180 + sg * (LT_RIM_GAP_HALF_DEG + LT_RIM_SEG_DEG / 2)
            parts.append(draw.ruby_arc_wall("LT Rim-angle lip", cx, cy, DRUM_CAP_R, LT_RIM_T,
                                          LT_RIM_LEG, gap_center_deg=gc, gap_deg=360 - LT_RIM_SEG_DEG,
                                          color=C_ALUM, z0=lip_z))
            parts.append(draw.ruby_arc_wall("LT Rim-angle flat leg", cx, cy, DRUM_CAP_R, LT_RIM_LEG,
                                          LT_RIM_T, gap_center_deg=gc, gap_deg=360 - LT_RIM_SEG_DEG,
                                          color=C_ALUM, z0=leg_z))
    # Drum OPENING-edge channels — a riveted Al U-channel finishes each of the 2 free HDPE jamb edges. The end brush
    # holder's flange lies on the shell inside the slot, a filler strip between the shell bore and the inner leg.
    dRi, dCT, lap = DRUM_OR - DRUM_T, LT_DRUM_CHAN_T, LT_DRUM_CHAN_LAP
    Ro, Rn = LT_DRUM_CHAN_R_OUT, LT_DRUM_CHAN_R_IN
    for e, sgn in ((180 - od / 2, -1), (180 + od / 2, +1)):
        a = math.radians(e)
        cr, sr = math.cos(a), math.sin(a)

        def edge(uv):                                       # (radius, distance into the wall from the jamb) → plan
            return [(cx + R * cr - sgn * Sc * sr, cy + R * sr + sgn * Sc * cr) for R, Sc in uv]
        outer = [(Ro, -dCT), (Ro, lap), (Ro - dCT, lap), (Ro - dCT, 0)]
        pts = edge([(Rn, -dCT)] + outer + [(Rn + dCT, 0), (Rn + dCT, lap), (Rn, lap)])
        cope = LT_DRUM_CHAN_COPE                            # both ends: inner leg + web sawn off flush with the shell bore
        pts_end = edge([(dRi, -dCT)] + outer + [(dRi, 0)])
        for q, z0, h in ((pts_end, ZB, cope), (pts, ZB + cope, H - ZB - 2 * cope), (pts_end, H - cope, cope)):
            parts.append(draw.ruby_prism(f"LT Drum edge channel ({e:.0f}deg)", q, z0, h, color=C_ALUM))
        parts.append(draw.ruby_prism(f"LT Drum channel filler strip ({e:.0f}deg)",
                                     edge([(dRi - LT_DRUM_FILL_T, 0), (dRi, 0), (dRi, LT_DRUM_FILL_W), (dRi - LT_DRUM_FILL_T, LT_DRUM_FILL_W)]),
                                     ZB + cope, LT_DRUM_FILL_L, color="#9AA0A8"))
    # Ø116 steel stub-shaft FLANGE on the TOP cap — TURNED INTEGRAL with the upper stub (one part, no weld),
    # bolted to the cap (6×M8 CSK), NESTED in the ring bore with a 5mm running gap to the bearing (2D Sheets 5/6).
    FT = LT_STUB_FLANGE_T
    parts.append(ruby_cylinder("LT Drum top stub flange (Ø116)", cx, cy, H, LT_STUB_FLANGE_OD / 2, FT, color=C_STEEL, axis="z"))
    # Top stub shaft — Ø75, from the flange up through the upper bearing, faced FLUSH with the inner-race
    # top; the drum HANGS from it via the end-retainer plate.
    parts.append(ruby_cylinder("LT Drum top shaft", cx, cy, H + FT, LT_BRG_BORE / 2, LT_STUB_SHAFT_L,
                               color=C_STEEL, axis="z"))
    # Bottom stub — a plain Ø75 shaft (NO flange): spigoted into the bottom cap + 4× M8 CSK through the cap
    # into its end face; down through the lower (floating) bearing past its beam-side circlip. Radial only.
    parts.append(ruby_cylinder("LT Drum bottom stub", cx, cy, ZB - LT_STUB_BOT_L, LT_BRG_BORE / 2, LT_STUB_BOT_L,
                               color=C_STEEL, axis="z"))
    # Ø90×4 END-RETAINER PLATE on the upper shaft end, clamping the inner-race top face; it sits in the
    # mount plate's Ø100 centre hole, clear of the top beam (LT_RETAINER_CLR).
    parts.append(ruby_cylinder("LT Drum end-retainer plate (Ø90×4)", cx, cy, H + FT + LT_STUB_SHAFT_L, LT_RETAINER_OD / 2, LT_RETAINER_T, color="#9AA0A8", axis="z"))
    # Interior pull handle on a steel STILE spanning the two caps — the operator's pull load lands
    # in the structural Al caps, NOT the thin HDPE wall. Stile bolted to each cap (2D Sheet 1).
    STILE_W = LT_HANDLE_STILE_W
    stile_x = cx + DRUM_OR - DRUM_T - STILE_W                # against the interior wall, just inboard
    z_stile0, z_stile1 = ZB + DRUM_CAP_T, H - DRUM_CAP_T     # between the two caps
    parts.append(ruby_box("LT Handle stile", stile_x, cy - STILE_W / 2, z_stile0,
                          STILE_W, STILE_W, z_stile1 - z_stile0, color=C_STEEL))
    # Off-the-shelf McMaster 1871A65 round pull handle, screwed through its two flat end tabs (2 screws each) into rivnuts in the stile.
    parts += pull_handle_1871a65("LT Pull handle", stile_x, -1, cy, LT_DRUM_HANDLE_Z, C_STEEL)
    parts.append(drum_lock_plunger(cx, cy))
    # Running-gap light-seal WIPER — N vertical 74405T126 strip brushes, each in an 8813T426
    # center-channel holder: the flat flange bonds + rivets to the drum OD, the channel hangs below
    # it and the bristles cross the gap to the fixed housing bore. The end pair's flanges tuck into the
    # opening-edge channels; all are closer than the 100° housing arc, so ≥1 always sits in each → the
    # annular gap can never carry light (see 2D Sheets 4 & 7). The strips end just inside
    # the drum-end seal bands on the housing bore.
    brz = HOUSING_R - HOUSING_T                  # housing bore — bristle tips reach here
    r0, rw, rh = DRUM_OR, DRUM_OR + LT_WIPER_HOLDER_W, DRUM_OR + LT_WIPER_HOLDER_H
    fl, ch, hb = LT_WIPER_HOLDER_FL / 2, LT_WIPER_HOLDER_CH / 2, LT_WIPER_BACKING / 2
    zb0, zb1 = LT_WIPER_Z
    for k in range(LT_WIPER_N):
        sa = math.radians(180 + od / 2 + LT_WIPER_END_DEG + k * LT_WIPER_SPACING)
        cr, sr = math.cos(sa), math.sin(sa)
        huv = [(r0, -fl), (rw, -fl), (rw, -ch), (rh, -ch), (rh, ch), (rw, ch), (rw, fl), (r0, fl)]  # T holder
        hpts = [(cx + R * cr - S * sr, cy + R * sr + S * cr) for R, S in huv]
        parts.append(draw.ruby_prism("LT Drum wiper holder (8813T426)", hpts, zb0, zb1 - zb0, color="#C8D8E8"))
        uv = [(rh, -hb), (brz, -hb), (brz, hb), (rh, hb)]                  # black nylon bristles → bore
        pts = [(cx + R * cr - S * sr, cy + R * sr + S * cr) for R, S in uv]
        parts.append(draw.ruby_prism(f"LT Drum wiper brush ({math.degrees(sa) % 360:.0f}°)",
                                   pts, zb0, zb1 - zb0, color="#202020"))
    return '\n'.join(parts)


def drum_lock_plunger(cx=0, cy=0):
    """Drum LOCK, rotating half: McMaster 97158A120 retractable spring plunger screwed M16×1.5 through the BOTTOM cap
    at r LT_TLOCK_R, 90° off the opening (on the axle-beam line at EXIT and ENTER): collar on the cap top, thread
    hanging below it; knob held up in its rest notch (RUN pose — pin retracted, flush with the thread end)."""
    from tbs_constants import (LT_TLOCK_R, LT_TLOCK_ANG, LT_TLOCK_THREAD, LT_TLOCK_THREAD_L, LT_TLOCK_TIP_RUN,
                               LT_TLOCK_COLLAR_D, LT_TLOCK_COLLAR_T, LT_TLOCK_NECK_D, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_L,
                               LT_TLOCK_KNOB_TOP, LT_CAP_BOT_T)
    a = math.radians(LT_TLOCK_ANG)
    px, py = cx + LT_TLOCK_R * math.cos(a), cy + LT_TLOCK_R * math.sin(a)
    floor = LT_DRUM_Z_BOT + LT_CAP_BOT_T
    knob0 = floor + LT_TLOCK_KNOB_TOP - LT_TLOCK_KNOB_L
    c = "#8C929A"
    return '\n'.join([
        ruby_cylinder("LT Drum-lock plunger thread (M16×1.5, through the bottom cap)", px, py, LT_TLOCK_TIP_RUN, LT_TLOCK_THREAD / 2,
                      LT_TLOCK_THREAD_L, color=c, axis="z"),
        ruby_cylinder("LT Drum-lock plunger collar", px, py, floor, LT_TLOCK_COLLAR_D / 2, LT_TLOCK_COLLAR_T, color=c, axis="z"),
        ruby_cylinder("LT Drum-lock plunger neck (rest notch)", px, py, floor + LT_TLOCK_COLLAR_T, LT_TLOCK_NECK_D / 2,
                      knob0 - floor - LT_TLOCK_COLLAR_T, color=c, axis="z"),
        ruby_cylinder("LT Drum-lock knob (97158A120)", px, py, knob0, LT_TLOCK_KNOB_D / 2, LT_TLOCK_KNOB_L, color=c, axis="z"),
    ])


def drum_lock_blocks():
    """Drum LOCK, fixed half: a receiver block welded on the bottom axle-beam top each side of the hub
    (Yd LT_TLOCK_YD), top LT_TLOCK_RUN_CLR under the retracted pin; the plunger pin drops into its match-drilled hole."""
    from tbs_constants import LT_TLOCK_YD, LT_TLOCK_BLK_W, LT_TLOCK_BLK_L, LT_TLOCK_BLK_H
    return '\n'.join(ruby_box(f"Drum-lock receiver block (Yd {yd})", DRUM_CX - LT_TLOCK_BLK_W / 2, yd - LT_TLOCK_BLK_L / 2,
                              LT_BBEAM_Z1, LT_TLOCK_BLK_W, LT_TLOCK_BLK_L, LT_TLOCK_BLK_H, color=C_STEEL)
                     for yd in LT_TLOCK_YD)


def drum():
    """Full housed revolving door = fixed housing + rotating C-shell drum, at the
    absolute drum center (DRUM_CX, DRUM_CY). Used by the overview (static). The
    light-trap model uses drum_housing() + a rotating Drum Rotor DC instead."""
    return drum_housing(DRUM_CX, DRUM_CY) + "\n" + drum_rotor(DRUM_CX, DRUM_CY)


# ── Rotation transport system (rev10 — supersedes the slide carriage) ────────
# The pivot AXLE is fixed; the hub + panel + cage swing about it. Geometry came from the
# rotation design study (now folded in here — this model IS the production version) and is
# parameterised on the tbs_constants swing values via `ov`. Design spec:
# docs/superpowers/specs/2026-06-08-cargo-door-rotating-panel-design.md

def axle():
    """FIXED pivot: a Ø89 post (3.500in OD × 0.250in wall welded tube; the film far-left upright reused), its floor plate
    bolted to the sub-plate + a thrust collar the assembly rests on. A bracket bolted on the post top ties it to the
    container's top side rail (M10 rivet nuts in the rail face; the rail itself is container steel, not drawn). Carries the
    swing cantilever (σ≈113 MPa, SF≈3.1 on a 355 MPa yield)."""
    from tbs_constants import (PIVOT_PLATE_W as PW, PIVOT_PLATE_D as PD, PIVOT_PLATE_T as PT,
                               PIVOT_PLATE_BOLT_DX as BDX, PIVOT_PLATE_BOLT_DY as BDY, FLOOR_PLATE_T,
                               PIVOT_FLOOR_BOLT_L, PIVOT_WELD_NUT_H, PIVOT_WELD_NUT_AF,
                               PIVOT_ROOF_CAP_Z0, PIVOT_ROOF_CAP_Z1, PIVOT_ROOF_CAP_T, PIVOT_ROOF_CAP_YD, PIVOT_ROOF_W,
                               PIVOT_ROOF_EAR_T, PIVOT_ROOF_EAR_YD0, PIVOT_ROOF_EAR_YD1, PIVOT_ROOF_EAR_Z1, PIVOT_ROOF_BOLT_Z,
                               PIVOT_ROOF_BOLT_DXS, PIVOT_ROOF_BOLT_L, PIVOT_ROOF_SHIM_N, PIVOT_ROOF_CAP_BOLTS, TOP_RAIL_YD0)
    c = C_STEEL
    r = ov.PIVOT_POST_OD / 2.0                       # 44.5
    z0 = FLOOR_PLATE_T                               # post + floor plate stand ON the left floor-anchor sub-plate
    x0, y0 = PIVOT_X - PW / 2, PIVOT_YD - PD / 2
    p = [
        ruby_cylinder("Pivot post (Ø89 CHS)", PIVOT_X, PIVOT_YD, z0, r, PIVOT_ROOF_CAP_Z0 - z0, color=c, axis="z"),
        ruby_box("Pivot floor mount plate", x0, y0, z0, PW, PD, PT, color=c),
        ruby_box("Pivot roof bracket cap", PIVOT_X - PIVOT_ROOF_W / 2, PIVOT_ROOF_CAP_YD[0], PIVOT_ROOF_CAP_Z0,
                 PIVOT_ROOF_W, PIVOT_ROOF_CAP_YD[1] - PIVOT_ROOF_CAP_YD[0], PIVOT_ROOF_CAP_T, color=c),
        ruby_box("Pivot roof bracket ear", PIVOT_X - PIVOT_ROOF_W / 2, PIVOT_ROOF_EAR_YD0, PIVOT_ROOF_CAP_Z1,
                 PIVOT_ROOF_W, PIVOT_ROOF_EAR_T, PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1, color=c),
        ruby_cylinder("Pivot thrust collar", PIVOT_X, PIVOT_YD, PIVOT_COLLAR_Z0, PIVOT_COLLAR_OD // 2, PIVOT_COLLAR_H, color=c, axis="z"),
    ]
    for dx in (-BDX, BDX):                           # 4× M12×45 through the mount plate + sub-plate into a weld nut under it
        for dy in (-BDY, BDY):
            bx, by = PIVOT_X + dx, PIVOT_YD + dy
            p.append(draw.ruby_bolt("Pivot plate → sub-plate bolt M12", bx, by, z0 + PT - PIVOT_FLOOR_BOLT_L,
                                    PIVOT_FLOOR_BOLT_L, radius=PIVOT_PLATE_BOLT_D // 2, axis="z", color="#3A3A42",
                                    head="far", nut=None, spec="91280A722", washer_spec="91202A246", washers=(1, 0)))
            p.append(draw.ruby_hex_nut("Pivot floor weld nut M12 (DIN 929)", bx, by, -PIVOT_WELD_NUT_H,
                                       PIVOT_WELD_NUT_AF, PIVOT_WELD_NUT_H, axis="z", color="#3A3A42"))
    for dx, dy in PIVOT_ROOF_CAP_BOLTS:              # 3× M12×45 down through the cap into the tapped plug in the post end
        p.append(draw.ruby_bolt("Pivot roof bracket cap bolt M12", PIVOT_X + dx, PIVOT_YD + dy,
                                PIVOT_ROOF_CAP_Z1 - PIVOT_FLOOR_BOLT_L, PIVOT_FLOOR_BOLT_L,
                                radius=PIVOT_PLATE_BOLT_D // 2, axis="z", color="#3A3A42", head="far", nut=None,
                                spec="91280A722", washer_spec="91202A246", washers=(1, 0)))
    zb = PIVOT_ROOF_BOLT_Z
    for dx in PIVOT_ROOF_BOLT_DXS:                   # 3× M10×50 through the ear into rivet nuts in the rail's inner face
        bx = PIVOT_X + dx
        p += [
            draw.ruby_bolt("Pivot roof bracket rail bolt M10", bx, PIVOT_ROOF_EAR_YD0, zb, PIVOT_ROOF_BOLT_L,
                           radius=LT_FRAME_ANCHOR_D / 2, axis="y", color="#3A3A42", head="base", nut=None,
                           spec="91280A642", washer_spec="91166A280", washers=(1, 0)),          # washer under the head on the ear's room face
            ruby_cylinder("Pivot roof bracket shim washers M10", bx, PIVOT_ROOF_EAR_YD1, zb, LT_FRAME_WASHER_OD / 2,
                          PIVOT_ROOF_SHIM_N * LT_FRAME_WASHER_T, color="#9AA0A8", axis="y"),
            ruby_cylinder("Pivot roof bracket rivet nut M10 flange", bx, TOP_RAIL_YD0 - LT_FRAME_RIVNUT_FL_T, zb,
                          LT_FRAME_RIVNUT_FL_D / 2, LT_FRAME_RIVNUT_FL_T, color="#C08040", axis="y"),
            ruby_cylinder("Pivot roof bracket rivet nut M10 body", bx, TOP_RAIL_YD0, zb,
                          LT_FRAME_RIVNUT_BODY_D / 2, LT_FRAME_RIVNUT_SET_L, color="#C08040", axis="y"),
        ]
    return '\n'.join(p)


def swing_top_seal():
    """The swing leaf's top EPDM strip, trimmed to PANEL_CUT..PIVOT (the full-width strips are superseded: the bottom by
    the pull-out apron + its brush, the sides by the fixed boxes' strips). Shared by lighttrap's swing body + panel_pivot()."""
    z0, y1 = PANEL_Z_TOP - HP_EPDM_W, PIVOT_YD - HP_STILE_W                 # lower over the pivot-edge stile, under the casting
    return '\n'.join(ruby_box("EPDM seal top (trimmed)", -HP_EPDM_GAP, a, z0, HP_EPDM_GAP, b - a, z1 - z0, color=C_GASKT, alpha=0.5)
                     for a, b, z1 in ((CUT, y1, PANEL_Z_TOP), (y1, PIVOT_YD, HP_CORNER_Z_TOP)))


def pivot_link():
    """MOVING hub riding the fixed post: thrust bearing (assembly weight ~330 kg) +
    top/bottom radial bearings (react the overturning couple) + 3 hinge brackets tying
    the hub to the panel. Swings with the frame."""
    from tbs_constants import PIVOT_BUSH_Z, PIVOT_BUSH_L, PIVOT_BUSH_OD, PIVOT_HUB_Z, PIVOT_HUB_OD
    h0, h1 = PIVOT_HUB_Z
    cbear = "#5A5AA0"
    p = [
        ruby_cylinder("Hub tube", PIVOT_X, PIVOT_YD, h0, PIVOT_HUB_OD / 2, h1 - h0, color=C_STEEL, alpha=0.4, axis="z"),
        ruby_cylinder("Hub thrust bearing 51118", PIVOT_X, PIVOT_YD, h0 - PIVOT_THRUST_H, PIVOT_THRUST_OD // 2, PIVOT_THRUST_H, color=cbear, axis="z"),     # Ø120 × 22, under the hub
    ]
    for nm, zb in zip(("bottom", "top"), PIVOT_BUSH_Z):      # iglide flange bushings pressed INSIDE the hub, one at each end
        p.append(ruby_cylinder(f"Hub iglide bushing ({nm})", PIVOT_X, PIVOT_YD, zb, PIVOT_BUSH_OD / 2, PIVOT_BUSH_L, color=cbear, axis="z"))
    # brackets the width of the leaf pivot-edge stile (Yd PIVOT_YD−W..PIVOT_YD), from its inboard face to the hub
    # tube, the hub end saddle-cut to the tube's OD (Sheet 14) — welded to both.
    from tbs_constants import HP_STILE_X0, HP_STILE_W, HP_HINGE_BRKT_ZS, HP_HINGE_BRKT_H, PIVOT_HUB_OD
    rh, x0 = PIVOT_HUB_OD / 2, HP_STILE_X0 + HP_STILE_W
    ys = [PIVOT_YD - HP_STILE_W + HP_STILE_W * i / 12 for i in range(13)]
    outline = [(x0, PIVOT_YD - HP_STILE_W)] + [(PIVOT_X - math.sqrt(rh ** 2 - (y - PIVOT_YD) ** 2), y) for y in ys] + [(x0, PIVOT_YD)]
    for z in HP_HINGE_BRKT_ZS:
        p.append(draw.ruby_prism("Hinge bracket (panel→hub)", outline, z, HP_HINGE_BRKT_H, color=C_STEEL))
    return '\n'.join(p)


def near_leaf(seals=True):
    """FIXED LEFT panel (Yd0..HP_FIXED_BOX_YD1) — does NOT swing; covers the near-wall strip past the
    near upright. It ends HP_CUT_GAP short of the free-edge stile (the stile dips ~3mm −Yd in the first degree of
    swing); the vertical EPDM cut-seal bulb, bonded to its edge, spans the gap and the closed stile compresses it."""
    CUT = HP_FIXED_BOX_YD1
    z0, z1 = CORNER_BOT, HP_CORNER_Z_TOP   # bottom aligned to the adjacent swing corner + apron flap top (CORNER_BOT
    #                                    190), NOT the higher PANEL_FLOOR_GAP_SIDE — else the jamb floats above the
    #                                    plywood (2026-09-03: grey jamb left a gap to the plywood)
    gw, gt = HP_EPDM_W, HP_EPDM_GAP
    # The fixed opening-edge member is a CLOSED BOX SECTION (welded 4mm plate tube, X0..28 × Yd0..CUT): an
    # exterior + interior wall (the HDPE + plywood skins rivet to these), a swing-facing wall carrying the
    # cam-latch STRIKE DOUBLERS, and a wall-side closing wall. The exterior wall seals on the perimeter EPDM against
    # the door-frame stile (the HP_EPDM_GAP seal zone between them).
    # Runs parallel to the swing panel's opening-edge stile. FWT = wall thickness (hingepanel Sheets 8/9/12).
    FWT = HP_FIXED_BOX_T
    box = [
        ruby_box("Fixed left box exterior flange", 0, 0, z0, FWT, CUT, z1 - z0, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed left box interior flange", PLY_X0 - FWT, 0, z0, FWT, CUT, z1 - z0, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed left box web (strike face)", FWT, CUT - FWT, z0, PLY_X0 - 2 * FWT, FWT, z1 - z0, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed left box wall-side web", FWT, 0, z0, PLY_X0 - 2 * FWT, FWT, z1 - z0, color=C_STEEL, alpha=1.0),
    ]
    # box → door-frame stile: M8 bolts from the frame's exterior face, through the stile + a spacer sleeve across the EPDM
    # zone, into a weld nut inside the box's exterior wall (hingepanel Sheet 8)
    for bz in HP_BOX_BOLT_ZS:
        box.append(ruby_cylinder("Box→frame bolt M8", DOOR_FRAME_X0, HP_BOX_BOLT_YD, bz, HP_BOX_BOLT_D / 2, HP_BOX_BOLT_L, axis="x", n=8, color="#40444A"))
        box.append(ruby_cylinder("Box→frame spacer sleeve", -HP_BOX_SLEEVE_L, HP_BOX_BOLT_YD, bz, HP_BOX_SLEEVE_OD / 2, HP_BOX_SLEEVE_L, axis="x", n=12, color=C_STEEL))
        box.append(ruby_box("Box→frame weld nut M8", FWT, HP_BOX_BOLT_YD - HP_BOX_NUT_W / 2, bz - HP_BOX_NUT_W / 2, HP_BOX_NUT_H, HP_BOX_NUT_W, HP_BOX_NUT_W, color="#40444A"))
    # header plate → box: the tie bolt that takes the box's twist, its washer stack standing in for the spacer sleeve
    d, wt = LT_FRAME_ANCHOR_D, LT_FRAME_WASHER_T
    box += [draw.ruby_bolt("Box tie bolt M10", HEADER_PLATE_X0, DOOR_TIE_YD, DOOR_TIE_Z, LT_FRAME_ANCHOR_L, radius=d / 2, axis="x", color="#40444A",
                           head="base", nut=None, spec="91280A642", washer_spec="91166A280", washers=(DOOR_TIE_HEAD_N, 0)),
            ruby_cylinder("Box tie bolt washers M10 (spacer)", -HP_EPDM_GAP, DOOR_TIE_YD, DOOR_TIE_Z, LT_FRAME_WASHER_OD / 2, DOOR_TIE_SPACER_N * wt, axis="x", color="#9AA0A8"),
            ruby_cylinder("Box tie bolt rivet nut M10", FWT, DOOR_TIE_YD, DOOR_TIE_Z, LT_FRAME_RIVNUT_BODY_D / 2, LT_FRAME_RIVNUT_SET_L - FWT, axis="x", color="#C08040")]
    # wall TABS at the latch heights: welded to the box's room face at its wall edge, 2× M12 through the near side wall
    for lz in DOOR_TAB_ZS:
        zt, xb = lz - DOOR_TAB_H / 2, DOOR_TAB_BOLT_X
        box += [ruby_box("Fixed left box wall tab (¼in)", DOOR_TAB_X0, 0, zt, DOOR_TAB_L, DOOR_TAB_T, DOOR_TAB_H, color=C_STEEL),
                ruby_box("Fixed left box wall tab OUTSIDE plate", xb - DOOR_TAB_BACK_W / 2, -WALL_T - DOOR_TAB_BACK_T, lz - DOOR_TAB_BACK_W / 2, DOOR_TAB_BACK_W, DOOR_TAB_BACK_T, DOOR_TAB_BACK_W, color=C_STEEL)]
        for dz in (-DOOR_TAB_BOLT_DZ, DOOR_TAB_BOLT_DZ):
            box.append(draw.ruby_bolt("Fixed left box wall tab bolt M12", xb, -WALL_T - DOOR_TAB_BACK_T, lz + dz, WALL_T + DOOR_TAB_BACK_T + DOOR_TAB_T,
                                      radius=6, axis="y", color=C_STEEL, head="base", nut="far",
                                      spec=draw.wall_bolt_spec(True), **draw.wall_bolt(True)))
    # cam-latch STRIKE DOUBLERS under the interior flange at the 2 latch heights — the cam bears on them
    for lz in HP_LATCH_ZS:
        box.append(ruby_box("Cam-latch strike doubler", PLY_X0 - FWT - HP_LATCH_STRIKE_T, HP_LATCH_YD - HP_LATCH_STRIKE_IN, lz - HP_LATCH_H // 2,
                            HP_LATCH_STRIKE_T, CUT - FWT - (HP_LATCH_YD - HP_LATCH_STRIKE_IN), HP_LATCH_H, color="#8890A0"))
    # 12mm ply with a 45° chamfered inboard edge (Yd CUT) — the swing panel butts + the cut EPDM seals it. One sheet, notched at
    # its wall edge over each tab's weld (drawn as bands).
    ny, nz = DOOR_TAB_PLY_NOTCH
    zc = [z0] + [q for lz in DOOR_TAB_ZS for q in (lz - nz / 2, lz + nz / 2)] + [z1]
    for k, (za, zb) in enumerate(zip(zc, zc[1:])):
        y = ny if k % 2 else 0
        box.append(draw.ruby_prism(f"Fixed left ply (Yd0-{CUT:g})", [(PLY_X0, y), (PLY_X0, CUT), (PANEL_CORNER_T, CUT - CHAM), (PANEL_CORNER_T, y)], za, zb - za, color="#C8A060", alpha=1.0))
    box += [
        ruby_box("EPDM cut seal (fixed-swing joint)", 0, CUT, z0, 40, HP_CUT_SEAL_W, z1 - z0, color=C_GASKT),
    ]
    # perimeter EPDM strips + the lip cleat (seals=False omits them)
    if seals:
        ys = DOOR_FRAME_YD0                       # the strips lie on the stile + header plate, whose outer edge stands off the wall
        box += [ruby_box("EPDM fixed-panel top", -gt, ys, PANEL_Z_TOP - gw, gt, CUT + HP_TOP_SEAL_PAST - ys, z1 - PANEL_Z_TOP + gw, color=C_GASKT),
                ruby_box("EPDM fixed-panel left", -gt, ys, z0, gt, gw, z1 - z0, color=C_GASKT),
                fixed_lip_cleat()]
    return '\n'.join(box)


def far_leaf():
    """FIXED far box at the pivot end — the mirror of the near box: a closed 4mm welded tube (X0..HP_FAR_BOX_D ×
    Yd HP_FAR_BOX_YD0..C_WID) bolted to the door-frame far stile across the EPDM gap (M8 + spacer into weld nuts),
    its exterior wall sealing on the far-wall EPDM and a vertical EPDM cut seal on its swing-side face that the
    leaf's pivot-edge stile closes on. Closes the Yd PIVOT_YD..EPDM slot at the door plane. The stile corner swings
    AWAY from it (−Yd, +X), so nothing on the leaf crosses it (hingepanel Sheets 3 Detail D / 8 / 9)."""
    gw, gt = HP_EPDM_W, HP_EPDM_GAP
    z0, z1 = PANEL_FLOOR_GAP, HP_CORNER_Z_TOP
    zb = HP_STILE_Z0
    FWT, D, y0, y1 = HP_FIXED_BOX_T, HP_FAR_BOX_D, HP_FAR_BOX_YD0, C_WID
    parts = [
        ruby_box("Fixed far box exterior wall", 0, y0, zb, FWT, y1 - y0, z1 - zb, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed far box interior wall", D - FWT, y0, zb, FWT, y1 - y0, z1 - zb, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed far box swing-side web", FWT, y0, zb, D - 2 * FWT, FWT, z1 - zb, color=C_STEEL, alpha=1.0),
        ruby_box("Fixed far box wall-side web", FWT, y1 - FWT, zb, D - 2 * FWT, FWT, z1 - zb, color=C_STEEL, alpha=1.0),
        ruby_box("EPDM far cut seal (fixed-swing joint)", 0, y0 - HP_CUT_SEAL_W, zb, D, HP_CUT_SEAL_W, z1 - zb, color=C_GASKT),
        ruby_box("EPDM fixed-far right (far wall)", -gt, DOOR_FRAME_YD1 - gw, z0, gt, gw, z1 - z0, color=C_GASKT),
        ruby_box("EPDM pivot-corner seal (past pivot)", -gt, PIVOT_YD, PANEL_Z_TOP - gw, gt, DOOR_FRAME_YD1 - PIVOT_YD, z1 - PANEL_Z_TOP + gw, color=C_GASKT),
    ]
    by = C_WID - HP_BOX_BOLT_YD
    for bz in HP_BOX_BOLT_ZS:
        parts.append(ruby_cylinder("Far box→frame bolt M8", DOOR_FRAME_X0, by, bz, HP_BOX_BOLT_D / 2, HP_BOX_BOLT_L, axis="x", n=8, color="#40444A"))
        parts.append(ruby_cylinder("Far box→frame spacer sleeve", -HP_BOX_SLEEVE_L, by, bz, HP_BOX_SLEEVE_OD / 2, HP_BOX_SLEEVE_L, axis="x", n=12, color=C_STEEL))
        parts.append(ruby_box("Far box→frame weld nut M8", FWT, by - HP_BOX_NUT_W / 2, bz - HP_BOX_NUT_W / 2, HP_BOX_NUT_H, HP_BOX_NUT_W, HP_BOX_NUT_W, color="#40444A"))
    return '\n'.join(parts)


def pivot_corner_leaf():
    """The pivot-corner LEAF EDGE — just the structural pivot-edge stile the hub brackets weld to. NO
    separate ply/frame panel here (removed 2026-08-31: it read as a redundant plywood panel jammed
    between the stile and the post). The door FACE at the pivot corner is already skinned by the panel
    FAR-corner HDPE (hinge_panel, X0..40, Yd NEW_YD_R..C_WID, which spans this Yd 2162..2287 zone), so the
    joint is clean steel: leaf stile → hub brackets → post. TRAVELS with the swinging leaf."""
    from tbs_constants import HP_STILE_Z0
    y1 = PIVOT_YD                                      # pivot line (2287)
    z0, z1 = HP_STILE_Z0, HP_CORNER_Z_TOP
    # LEAF PIVOT-EDGE STILE (2×2/50 RHS) at the pivot edge, flush with the door plane like the far bay-wall beams that
    # butt it — the 3 hub hinge brackets (pivot_link, stile face → hub OD) LAND on this stile and are fillet-welded to it, so leaf+hub+cage swing
    # as one weldment (hingepanel Sheet 14). Travels with the leaf.
    from tbs_constants import HP_STILE_X0, HP_STILE_W
    return ruby_box("Leaf pivot-edge stile (50 RHS)", HP_STILE_X0, y1 - HP_STILE_W, z0, HP_STILE_W, HP_STILE_W, z1 - z0,
                    color=C_STEEL, alpha=1.0)


def drum_frame():
    """Steel support CAGE around the Ø800 drum: top+bottom perimeter rectangles + 4 posts,
    plus a central 50×50 RHS AXLE BEAM top and bottom spanning Yd at the drum axis. Each beam
    carries an SKF 6215 (Ø130) via a Ø240 steel MOUNT PLATE welded across it (the bearing ring's
    Ø200 bolt circle is far wider than the 50mm beam, so it bolts to the plate, not the beam wall):
    the UPPER bearing hangs BELOW the top beam so the drum is suspended; the LOWER floats ABOVE the
    bottom beam (radial locate). Per the 2D (Sheets 8/10). Fixed with the assembly."""
    s = LT_FRAME_RHS
    x0, x1 = ov.DRUM_CAGE_X0, ov.DRUM_CAGE_X1
    y0, y1 = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R
    BW, BH = LT_AXLE_BEAM_W, LT_AXLE_BEAM_H     # 50×50 RHS axle beams (carry the SKF 6215s via a mount plate)
    PR = LT_BRG_PLATE_OD / 2                     # bearing mount-plate radius (Ø240) — the ring bolts to this, not the beam
    z_tbeam = LT_TBEAM_Z0                        # TOP axle-beam UNDERSIDE (2184): upper bearing hangs below it
    zt = LT_CAGE_TOP                             # cage/beam TOP (2267) — clears the 2388 ceiling by 121mm
    z_bbeam = LT_CAGE_BOT                        # BOTTOM axle-beam bottom: sits in the floor gap, below the Z130 sill
    zb = z_bbeam
    c, cb = C_STEEL, "#5A5AA0"
    p = []
    # perimeter rails: top flush with the top-beam top, bottom flush with the bottom-beam bottom
    for z in (zb, zt - s):
        p += [
            ruby_box("Drum frame rail (X near)", x0, y0, z, x1 - x0, s, s, color=c),
            ruby_box("Drum frame rail (X far)", x0, y1 - s, z, x1 - x0, s, s, color=c),
            ruby_box("Drum frame rail (Yd front)", x0, y0, z, s, y1 - y0, s, color=c),
            ruby_box("Drum frame rail (Yd back)", x1 - s, y0, z, s, y1 - y0, s, color=c),
        ]
    for px in (x0, x1 - s):
        for py in (y0, y1 - s):
            p.append(ruby_box("Drum frame post", px, py, zb, s, s, zt - zb, color=c))
            if px > x0:
                p.append(ruby_box("Drum frame post foot cap (1/8in)", px, py, zb - HP_TUBE_CAP_T, s, s, HP_TUBE_CAP_T, color=c))
    ca = C_ALUM   # isolated Al top ring
    RTr = LT_TOPRING_OD / 2 - LT_BRG_OD / 2   # ring wall: Ø240 OD down to the Ø130 bearing seat
    RCr = LT_COLLAR_OD / 2 - LT_BRG_OD / 2
    # TOP hub — the isolated Al bearing RING (Ø240) seats the SKF 6215 + bolts UP (Ø200 CSK circle,
    # clear of the Ø116 flange) to a Ø240 steel MOUNT PLATE welded under the beam; drum hangs (2D Sheet 5/10).
    p.append(ruby_box("Drum top axle beam (2×2×0.120in SHS)", DRUM_CX - BW // 2, y0, z_tbeam, BW, y1 - y0, BH, color=c))
    p.append(draw.ruby_arc_wall("Drum top bearing mount plate (Ø240×12, Ø100 hole)", DRUM_CX, DRUM_CY, PR, PR - LT_BRG_PLATE_BORE_UP / 2,
                                LT_BRG_PLATE_T, gap_center_deg=0, gap_deg=0, color=c, z0=z_tbeam - LT_BRG_PLATE_T))
    p.append(draw.ruby_arc_wall("Drum upper bearing ring (Ø240 Al, isolated)", DRUM_CX, DRUM_CY, LT_TOPRING_OD / 2, RTr,
                              LT_TOPRING_H, gap_center_deg=0, gap_deg=0, color=ca, z0=LT_TOPRING_Z0))
    p.append(ruby_cylinder("Drum upper bearing (SKF 6215)", DRUM_CX, DRUM_CY, LT_UBRG_ZC - LT_BRG_W / 2, LT_BRG_OD // 2, LT_BRG_W, color=cb, axis="z"))
    # BOTTOM hub — mirror: the steel bearing COLLAR (Ø240) seats the SKF 6215 + bolts DOWN to a Ø240
    # mount plate on the bottom beam; locates/floats (radial only — no hang) (per 2D LOWER hub).
    p.append(ruby_box("Drum bottom axle beam (2×1-1/2×0.120in RHS)", DRUM_CX - BW // 2, y0, z_bbeam, BW, y1 - y0, LT_BBEAM_H, color=c))
    p.append(draw.ruby_arc_wall("Drum bottom bearing mount plate (Ø240×12, Ø80 bore)", DRUM_CX, DRUM_CY, PR, PR - LT_BRG_PLATE_BORE_LO / 2,
                                LT_BRG_PLATE_T, gap_center_deg=0, gap_deg=0, color=c, z0=LT_BBEAM_Z1))
    p.append(draw.ruby_arc_wall("Drum lower bearing collar (Ø240 steel)", DRUM_CX, DRUM_CY, LT_COLLAR_OD / 2, RCr,
                              LT_COLLAR_H, gap_center_deg=0, gap_deg=0, color=c, z0=LT_COLLAR_Z0))
    p.append(ruby_cylinder("Drum lower bearing (SKF 6215, floating)", DRUM_CX, DRUM_CY, LT_LBRG_Z0, LT_BRG_OD // 2, LT_BRG_W, color=cb, axis="z"))
    p.append(drum_lock_blocks())
    return '\n'.join(p)


STILE_RHS = 50.8                                    # 2×2×0.120in free-edge stile (report §5.2)


def panel_eye(z):
    """Transport-stay PANEL eye: the same ⅜in A36 eye as the wall anchors', welded edge-on to the exterior (X0) face of a near bay
    beam, horizontal, pointing outboard at LT_STAY_PANEL_YD (hingepanel Sheets 17/18). Fixed, so the pinned jaw pushes as well as pulls."""
    y, rad, tip = LT_STAY_PANEL_YD, EYE_W / 2, EYE_L - EYE_W / 2
    arc = [(-tip - rad * math.sin(math.radians(a)), y + rad * math.cos(math.radians(a))) for a in range(0, 181, 15)]
    return draw.ruby_prism("Transport eye (A36)", [(0, y - rad), (0, y + rad)] + arc, z - EYE_T / 2, EYE_T, color=C_STEEL, holes=[(-EYE_PIN, y, EYE_HOLE / 2)])


def frame_hooks():
    """The swinging leaf's free-edge (swing-cut) vertical STILE (2×2×0.120in RHS) + the two transport-stay
    EYES welded to the exterior face of the near bay top + bottom beams (report §5.2, hingepanel Sheets 17/18).
    Swing DC child → moves with the leaf, visible in both states."""
    _, by = LOCK_BOLT                                # by = stile centre Yd (at the swing cut)
    p = [ruby_box("Leaf free-edge stile (2×2×0.120 RHS)", 0, by - STILE_RHS / 2, PANEL_FLOOR_GAP_SIDE,
                  STILE_RHS, STILE_RHS, PANEL_Z_TOP - PANEL_FLOOR_GAP_SIDE, color=C_STEEL)]
    p += [panel_eye(z) for z in STAY_Z]
    return '\n'.join(p)


# Permanent bolted wall anchors for the transport stays (top+bottom): the near wall can't
# be welded to, so the stay eye reacts into an inside + outside plate pair bolted through
# the wall (4× M16). Stays put even when the rod is removed.
from tbs_constants import (LT_STAY_PLATE_HW as PLATE_HW, LT_STAY_PLATE_T as PLATE_T,
                           LT_STAY_BOLT_OFF as BOLT_OFF, LT_STAY_BOLT_D as BOLT_D,
                           LT_STAY_EYE_T as EYE_T, LT_STAY_EYE_W as EYE_W, LT_STAY_EYE_HOLE as EYE_HOLE,
                           LT_STAY_EYE_PIN as EYE_PIN, LT_STAY_EYE_L as EYE_L)
# Wall-anchor X: inboard of the stile's transport X, but CLAMPED so the plate right edge
# clears the electrical panel (EP) on the same pinhole wall — the top stay's
# plate would otherwise overlap the EP left edge by a few mm.
# Both ends pin, so the stay takes up the resulting plan angle. Shared by stay_rods().
from tbs_constants import LT_STAY_ANCHOR_X
ANCHOR_X = min(SOCKET[0], LT_STAY_ANCHOR_X)                # the EP clamp governs (the swung stile X is further toward the panel)
assert ANCHOR_X == LT_STAY_ANCHOR_X, "wall-anchor X no longer set by the EP clamp — update LT_STAY_ANCHOR_X"


def _eye_outline(hx):
    """Plan (X, Yd) outline of the stay eye: square root on the inside-plate face, straight flanks, and a
    D-end tip of radius EYE_W/2 whose far point sits EYE_L off the plate (Sheet 18 Detail D)."""
    r = EYE_W / 2
    yc = PLATE_T + EYE_L - r
    arc = [(hx + r * math.cos(math.radians(a)), yc + r * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    return [(hx - r, PLATE_T), (hx + r, PLATE_T)] + arc


def wall_anchors():
    hx = ANCHOR_X
    wt = WALL_T
    p = []
    for z in LT_STAY_ANCHOR_Z:
        p += [
            ruby_box("Stay inside plate", hx - PLATE_HW, 0, z - PLATE_HW, 2 * PLATE_HW, PLATE_T, 2 * PLATE_HW, color=C_STEEL),
            ruby_box("Stay outside plate", hx - PLATE_HW, -wt - PLATE_T, z - PLATE_HW, 2 * PLATE_HW, PLATE_T, 2 * PLATE_HW, color=C_STEEL),
            # A36 eye, horizontal (pin vertical), welded edge-on to the inside plate center
            draw.ruby_prism("Stay eye", _eye_outline(hx), z - EYE_T / 2, EYE_T, color=C_STEEL,
                            holes=[(hx, PLATE_T + EYE_PIN, EYE_HOLE / 2)]),
        ]
        # 4× M16 through the plate pair + wall: hex head OUTSIDE (base, −Yd), nut on the inside plate (far)
        for dx in (-BOLT_OFF, BOLT_OFF):
            for dz in (-BOLT_OFF, BOLT_OFF):
                p.append(draw.ruby_bolt("Stay bolt M16", hx + dx, -wt - PLATE_T, z + dz, wt + 2 * PLATE_T,
                                        radius=BOLT_D / 2, axis="y", color=C_STEEL, head="base", nut="far",
                                        spec="22TL84", washer_spec="25DK62", washers=(1, 1), lock_spec="22UK12", nut_spec="22UK56"))
    return '\n'.join(p)


# Transport STAY RODS — the 3/4in jaw-jaw turnbuckle stays (top + bottom), drawn in the
# TRANSPORT (swung) pose: a straight rod from each panel eye to its wall-
# anchor eye, with a turnbuckle barrel mid-span. Built here in transport (axis-aligned along
# Yd) coords; generate_ruby adds it as a Panel-Swing DC CHILD with a -LOCK° pre-rotation so
# the parent's +LOCK°·swing cancels it at swing=1 (rod meets both eyes exactly), and HIDES
# it until swung — the stays are engaged AFTER the swing and removed before the swing-back.
ROD_R, TURN_R = 9.5, LT_STAY_TURN_D / 2               # Ø19 (3/4in) jaw threads, turnbuckle body


def _ruby_rod(name, p0, p1, radius, color, alpha=1.0, n=16):
    """Cylinder between two arbitrary points (mm world coords) — the transport stay runs at a
    slight angle (wall anchor clamped in X to clear the EP; the lug swings to a different X)."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    r, g, b = draw.hex_to_rgb(color)
    mat = draw.shared_mat_name(name, color, alpha)
    return '\n'.join([
        '  grp = ents.add_group', f'  grp.name = "{name}"',
        f'  nrm = Geom::Vector3d.new({dx}, {dy}, {dz})',
        f'  circle = grp.entities.add_circle([{draw.mm(x0)},{draw.mm(y0)},{draw.mm(z0)}], nrm, {draw.mm(radius)}, {n})',
        f'  cface = grp.entities.add_face(circle)',
        f'  cface.reverse! if cface.normal.dot(nrm) < 0',
        f'  cface.pushpull({draw.mm(length)})',
        f'  mat = model.materials["{mat}"] || model.materials.add("{mat}")',
        f'  mat.color = Sketchup::Color.new({r}, {g}, {b})',
        f'  mat.alpha = {alpha}', f'  grp.material = mat', ''])


def stay_geometry():
    """Per stay (bottom, top): the wall-eye pin E and the panel-eye pin H (transport pose), and the pin-to-pin span L."""
    ex, ey = ANCHOR_X, PLATE_T + EYE_PIN                       # wall-eye pin (anchor X clamped clear of the EP)
    hx, hy = _rot_pt(-EYE_PIN, LT_STAY_PANEL_YD, LOCK)
    return [dict(E=(ex, ey, ze), H=(hx, hy, zp), L=math.dist((ex, ey, ze), (hx, hy, zp))) for zp, ze in zip(STAY_Z, LT_STAY_ANCHOR_Z)]


def stay_rods():
    """The 3/4in jaw-jaw turnbuckle stays in the TRANSPORT pose: LH jaw on the wall eye, RH jaw on the panel eye."""
    cR, cT = "#8A8A92", "#6A6A72"                     # rod / turnbuckle barrel
    TURN_L = LT_STAY_TURN_L                            # 2996T533 body
    JAW, EAR_T, EAR_R = 49, 12.7, 17.5                 # jaw across its ears (1.938in), ear thickness, reach + half-width
    PIN_R, PIN_L = 7.9, 61                             # 5/8in clevis pin
    p = []
    for g in stay_geometry():
        (ex, ey, ze), (hx, hy, zp), L = g["E"], g["H"], g["L"]
        u = tuple((g["H"][k] - g["E"][k]) / L for k in range(3))
        pt = lambda t: tuple(g["E"][k] + u[k] * t for k in range(3))
        b0 = (L - TURN_L) / 2                          # body centered between the two ends
        p += [
            _ruby_rod("Stay rod (wall side)", pt(EYE_L), pt(b0), ROD_R, cR),
            _ruby_rod("Turnbuckle barrel", pt(b0), pt(b0 + TURN_L), TURN_R, cT),
            _ruby_rod("Stay rod (panel side)", pt(b0 + TURN_L), pt(L - EYE_L), ROD_R, cR),
        ]
        for end, (x, y, z), sg in (("wall", g["E"], 1), ("panel", g["H"], -1)):
            for zz in (z - JAW / 2, z + JAW / 2 - EAR_T):       # the two ears, above and below the eye, + the pin
                a, b = (x - sg * u[0] * EAR_R, y - sg * u[1] * EAR_R), (x + sg * u[0] * EYE_L, y + sg * u[1] * EYE_L)
                n = (-u[1] * EAR_R, u[0] * EAR_R)
                p.append(draw.ruby_prism(f"Stay clevis ear ({end} end)", [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])],
                                         zz, EAR_T, color=C_STEEL))
            p.append(ruby_cylinder(f"Stay clevis pin ({end} end)", x, y, z - PIN_L / 2, PIN_R, PIN_L, axis="z", color=C_VALVE))
    return '\n'.join(p)


def _rail_clamp_bar(ys, z):
    """The removable clamp bar that holds a 40×40 rail end down in its U-saddle. Part of
    the LIFT-OUT — it comes out with the rail for transport, so it's built into
    liftout_film_rail() (a Panel-Swing DC child that HIDES on swing), not the static cradle."""
    return ruby_box("Rail clamp bar (removable)", 133, ys + 22, z + 40, 74, 36, 14, color="#7A7A82")


def door_leaf_local(side):
    """One ghosted ISO cargo-door leaf in LOCAL coords, origin on its pin line (CARGO_DOOR_PIN_*). At RotZ=0 the leaf
    lies CLOSED across the opening; the DC turns it 270° about the pin to lie folded back along the side wall."""
    dt = CARGO_DOOR_LEAF_T                     # leaf thickness (X at closed) — single-sourced
    leaf_len = DOOR_OPENING_W / 2 - 3         # half the doorway minus the center meeting gap
    y0 = DOOR_REVEAL - CARGO_DOOR_PIN_YD
    return ruby_box(f"Cargo door leaf {side}", DOOR_HINGE_X - dt / 2 - CARGO_DOOR_PIN_X, y0 if side == "near" else -y0 - leaf_len, 0,
                    dt, leaf_len, DOOR_OPENING_H, color=C_STEEL, alpha=0.25)


def door_leaves_open():
    """Both leaves folded back along the side walls, in container coordinates (the overview's static doors)."""
    leaf_len, dt = DOOR_OPENING_W / 2 - 3, CARGO_DOOR_LEAF_T
    return '\n'.join(ruby_box(f"Cargo door leaf {side}", CONTAINER_DOOR_END_X, y, 0, leaf_len, dt, DOOR_OPENING_H, color=C_STEEL, alpha=0.25)
                     for side, y in (("near", CARGO_DOOR_FOLD_YD - dt), ("far", C_WID - CARGO_DOOR_FOLD_YD)))


# ── Fan B on the hinge panel (reused from Overview's shared builder) ─────────

def fan_b_mount_panel(alpha=0.5):
    """SWINGING Fan-B mount band: bare 18mm ply set into the near corner bay (free-edge stile → near jamb, bottom beam →
    PANEL_FAN_BAND_Z), exterior face flush with the frame at X0, louvre opening cut through; plus the cleat along its
    interior top edge that the near interior skin's bottom channel bonds to (hingepanel Sheet 13 Details B/C). SHARED
    single source: lighttrap dc_body (swings) + overview (static, in place) both emit THIS."""
    y0 = FAN_B_BAND_YC - FAN_B_BAND_W_CUT / 2
    y1, z1 = y0 + FAN_B_BAND_W_CUT, PANEL_FAN_BAND_Z
    z0 = z1 - FAN_B_BAND_H_CUT
    cy0, cy1 = FAN_B_YD - LOUVER_CUT_W / 2, FAN_B_YD + LOUVER_CUT_W / 2      # louvre opening cut through the band
    cz0, cz1 = FAN_B_H - LOUVER_CUT_H / 2, FAN_B_H + LOUVER_CUT_H / 2
    out = [ruby_box(f"Fan B mount band (18mm ply) {nm}", 0, a, b, PANEL_FAN_PLY_T, w, h, color=C_PLY, alpha=alpha)
           for nm, a, b, w, h in (("below", y0, z0, y1 - y0, cz0 - z0), ("above", y0, cz1, y1 - y0, z1 - cz1),
                                  ("left", y0, cz0, cy0 - y0, cz1 - cz0), ("right", cy1, cz0, y1 - cy1, cz1 - cz0))]
    out.append(ruby_box("Fan B band top cleat (2x4 ripped, glued + screwed)", PANEL_FAN_PLY_T, y0, z1 - HP_BAND_CLEAT_H,
                        HP_BAND_CLEAT_T, y1 - y0, HP_BAND_CLEAT_H, color=C_PLY, alpha=alpha))
    for nm, ya in (("stile", FAN_B_BAND_Y0), ("jamb", FAN_B_BAND_Y0 + FAN_B_BAND_W - HP_BAND_TAB_L)):
        out += [ruby_box(f"Fan B band tab ({nm}, 6mm steel)", PANEL_FAN_PLY_T, ya, z0 + zt - HP_BAND_TAB_H / 2,
                         HP_BAND_TAB_T, HP_BAND_TAB_L, HP_BAND_TAB_H, color=C_STEEL) for zt in HP_BAND_TAB_ZS]
    return '\n'.join(out)

def fan_b():
    return '\n'.join(em.fan_duct("Fan B (intake)", em.FAN_B_BAND_T, -1, FAN_B_YD, FAN_B_H, em.FAN_B_BAND_T, mount="teenut"))


def fan_b_box():
    """Fan B electrical box (Cct B termination) on the FIXED near wall — the plug point the
    swing-gated coil cable runs to when the door is closed. It is STATIC (stays put when the
    panel swings; only the cable unplugs/hides). Matches the overview's box."""
    return ruby_box("Fan B electrical box (Cct B — flex connector to fan, unplugged for swing)",
                    380, 0, FAN_B_H - 45, 80, 60, 90, color=draw.C_SWITCH)   # shifted +120mm toward the pinhole with the Fan-B conduit (clears the film-plane beams); the flex coil to the fan absorbs the extra reach


# ── Shared cargo-door-end context (tray + walkways + film-plane rails) ───────
# Cropped to a common +X plane so the static context reads in place around the
# moving Dynamic-Component assembly. Reuses the overview's tray / walkway / rail
# geometry + constants via `ov`.
PARTIAL_X = 1600        # common +X crop plane — container stub, tray, walkways and
                        # film-plane beams all end here so their cut faces align


def processing_tray_partial():
    """The processing tray cropped at the cargo-door end: the same floor, gutter + step as pw.processing_tray (which owns the
    geometry), without the pickup well — it lies past the crop."""
    x0 = ov.PROC_TRAY_X_L
    yN, yF = ov.PROC_TRAY_YD_NEAR, ov.PROC_TRAY_YD_FAR
    w, d = PARTIAL_X - x0, yF - yN
    t, rt, x1 = ov.SPRAY_BAR_TRAY_FLOOR, 2, PARTIAL_X
    yg, yb = yN + PROC_TRAY_GUTTER_W, yN + PROC_TRAY_GUTTER_W + PROC_TRAY_DIP_BLEND
    gz = tray_gutter_floor_z
    edge = lambda x: gz(x) + PROC_TRAY_GUTTER_OFFSET       # floor edge along the gutter
    zb, zf = ov.tray_floor_z(x0, yb), ov.tray_floor_z(x0, yF)
    under = [(x1, gz(x1) - t), (x0, gz(x0) - t)]
    ztop = ov.tray_floor_z(x0, (yN + yF) / 2) + ov.PROC_TRAY_RIM - t - 8
    n0, n1, b0, b1 = [x0, yg, edge(x0)], [x1, yg, edge(x1)], [x0, yb, zb], [x1, yb, zb]
    f0, f1 = [x0, yF, zf], [x1, yF, zf]
    prism, tri = draw.ruby_prism, draw.ruby_tri
    return '\n'.join([
        ruby_box("Tray Shim Base (partial)", x0, yb, 0, w, yF - yb, zb - t, color="#D8CFBC", alpha=0.6),
        prism("Tray Shim Base (blend, partial)", [(x0, 0), (x1, 0), (x1, edge(x1) - t), (x0, edge(x0) - t)], yg, PROC_TRAY_DIP_BLEND,
              color="#D8CFBC", alpha=0.6, axis="y"),
        prism("Tray Shim Base (gutter, partial)", [(x0, 0), (x1, 0)] + under, yN, PROC_TRAY_GUTTER_W, color="#D8CFBC", alpha=0.6, axis="y"),
        tri("Processing Tray Floor (blend 1, partial)", n0, n1, b1, -t, color=draw.C_TRAY),
        tri("Processing Tray Floor (blend 2, partial)", n0, b1, b0, -t, color=draw.C_TRAY),
        tri("Processing Tray Floor A (partial)", b0, b1, f1, -t, color=draw.C_TRAY),
        tri("Processing Tray Floor B (partial)", b0, f1, f0, -t, color=draw.C_TRAY),
        prism("Processing Tray Gutter (partial)", [(x0, gz(x0)), (x1, gz(x1))] + under, yN + rt, PROC_TRAY_GUTTER_W - rt - t,
              color=draw.C_TRAY, axis="y"),
        prism("Processing Tray Gutter Step (partial)", [(x0, edge(x0)), (x1, edge(x1))] + under, yg - t, t, color=draw.C_TRAY, axis="y"),
        prism("Tray Rim Near (partial)", [(x0, tray_rim_top_z(x0, yN)), (x1, tray_rim_top_z(x1, yN))] + under, yN, rt,
              color=draw.C_TRAY, axis="y"),
        ruby_box("Tray Rim Far (partial)", x0, yF - rt, zf, w, rt, ov.PROC_TRAY_RIM, color=draw.C_TRAY),
        prism("Tray Rim Left (cargo end)", [(yN, gz(x0) - t), (yg, gz(x0) - t), (yg, edge(x0) - t), (yF, zf - t),
                                            (yF, tray_rim_top_z(x0, yF)), (yN, tray_rim_top_z(x0, yN))], x0, rt, color=draw.C_TRAY, axis="x"),
        prism("Chemistry Bath (partial)", [(yN + rt, gz(x1)), (yg - t, gz(x1)), (yg - t, edge(x1)), (yb, zb),
                                           (yF - rt, ov.tray_floor_z(x0, yF - rt)), (yF - rt, ztop), (yN + rt, ztop)],
              x0 + rt, w - 2 * rt, color=draw.C_BATH, alpha=0.45, axis="x"),
    ])


def walkways_partial():
    """The NEAR (pinhole-wall side, Yd 0) and FAR walkway decks, cropped to the cargo-door-end
    zone — all LEVEL (Z130). The near deck's door-end band (X 470..WALKWAY_NEAR_LIFTOUT_X_R) is
    a REMOVABLE lift-out for transport (the swing sweeps it) — shown installed here (operating)
    in a distinct color. The FAR deck is not swept; the left walkway also lifts out (omitted)."""
    t = ov.WALKWAY_GRATE_T
    full_z = ov.WALKWAY_H - t                    # grate-bottom Z (level, Z130 top)
    x0 = ov.WALKWAY_LEFT_X + ov.WALKWAY_W        # = 470 — where the long decks begin
    liftout_x = ov.WALKWAY_NEAR_LIFTOUT_X_R   
    w = PARTIAL_X - x0
    return '\n'.join([
        # (the door-end lift-out band moved to liftout_walkways() — a Panel Swing DC child
        #  that hides on swing; only the FIXED partial decks stay here)
        ruby_box("Walkway Near (partial)", liftout_x, WALKWAY_GRATE_WALL_GAP, full_z,
                 PARTIAL_X - liftout_x, ov.WALKWAY_W, t, color=draw.C_WALKWAY),
        ruby_box("Walkway Far (partial)", x0, WALKWAY_FAR_INNER_YD, full_z,
                 w, ov.WALKWAY_W, t, color=draw.C_WALKWAY),
    ])


def liftout_walkways():
    """The amber REMOVABLE lift-out decks — left walkway (full width) + drum-exit punch-out
    + the near door-end band. Built at WORLD coords; placed as a CHILD of the Panel Swing
    DC so they HIDE when the panel swings open (lifted out for the transport swing)."""
    import generate_walkway_model as wm
    t = ov.WALKWAY_GRATE_T
    full_z = ov.WALKWAY_H - t
    return '\n'.join([
        # ONE continuous lift-out piece: drum-exit punch-out tab + muslin notch both integral.
        wm.left_liftout_grate("Left walkway (removable)", full_z, t, draw.C_REMOVABLE, alpha=0.6),
        # door-end removable near band — OWNED by the walkway model (wm), ghosted here as context
        # (was a copy that drew it full-width, not bracket-inset like the real deck).
        wm.near_removable_deck(alpha=0.6),
    ])


def film_plane_left():
    """LEFT (cargo-door) end of the film-plane corner mechanism — the STATIC parts that STAY, reused
    verbatim from the dedicated model (fpm.corner(..., keep='fixed')): the fixed parking STUB + the
    detailed skate/rollers + carriage plate + rail brake + green-Z/purple-X cross-slides + U-joint + 304
    corner plate + pinhole-wall gusset. The REMOVABLE rail section + its welded bridge are the LIFT-OUT — built by liftout_film_rail()
    (keep='removable') as a Panel-Swing DC child that
    HIDES when swung, so the swinging drum surround can transition the X=150 rail plane in transport.
    One source with overview (fpm.corner emits ov.ruby_* at the shared coords; late import breaks the cycle)."""
    import generate_film_plane_mechanism_model as fpm
    return '\n'.join([                       # keep='fixed' — the whole fixed rig (stub + cradle + wall hangers)
        fpm.corner("BL", fpm.X_L, fpm.PZ0, fpm.PZ_HB_BOT, +1, "L", keep="fixed"),
        fpm.corner("TL", fpm.X_L, fpm.PZ1, fpm.PZ_HB_TOP, +1, "L", keep="fixed"),
    ])


def liftout_film_rail():
    """The REMOVABLE left film-plane rail — the LIFT-OUT: the detailed removable U-channel rail section +
    its welded bridge, reused from the dedicated model (fpm.corner(..., keep='removable')) so it matches
    film-plane-mechanism.skp. Placed as a CHILD of the Panel Swing DC so it HIDES when the panel swings
    open (removed for the transport swing) — the same child-DC + hidden-formula pattern as the lift-out
    walkways. As a swing child it also rides rigidly with the drum surround through the animation."""
    import generate_film_plane_mechanism_model as fpm
    return '\n'.join([
        fpm.corner("BL", fpm.X_L, fpm.PZ0, fpm.PZ_HB_BOT, +1, "L", keep="removable"),
        fpm.corner("TL", fpm.X_L, fpm.PZ1, fpm.PZ_HB_TOP, +1, "L", keep="removable"),
    ])


def bay(part="all"):
    """B2 punch-out bay — the hinge-panel center zone as a forward box (X from
    BAY_FRONT_X to the panel face) enclosing the offset Ø800 housing. A 4-wall
    rectangular tube (Yd = center-zone step lines, Z = floor-gap..panel-top), open
    at the exterior end (entrance) and the interior end (exit onto the walkway).

    part: 'all' (default) · 'floor' (just the bottom floor cap — installed with the
    cage as its base) · 'rest' (near/far side walls + roof cap, minus the floor)."""
    # HDPE walls sit ON the drum-cage faces (Yd = cage sides), riveted flush with NO gap (2026-08-31 review)
    # — not the wider panel-zone step lines, which left a 47mm slot to the cage.
    yL, yR = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R        # 700, 1662 — cage near/far faces
    # The side/bottom walls run DOWN to the cage bottom beams (LT_CAGE_BOT), not just the Z217 floor gap,
    # so no light slot under the drum. The side walls STOP at the top beams (LT_CAGE_TOP) — no HDPE above
    # them — and the ROOF HDPE lies on the top beams and rivets down to them (2026-09-02).
    z0, zc = LT_CAGE_BOT, LT_CAGE_TOP                     # 140 → 2234 (cage/beam top)
    xf = ov.BAY_FRONT_X                                    # -890
    t = ov.BAY_WALL_T                                      # 3.18 (1/8" HDPE)
    depth = BAY_BACK_X - xf                                # 890 — mouth → panel plane; the center-zone jambs (welded to the
    #                                                        back cage posts) close the panel depth behind it (hingepanel Sheets 2/6)
    hs = zc - z0                                           # side-wall height — capped at the top beams
    # The side skins LAP the cage-post OUTBOARD faces from OUTSIDE (near = yL-t..yL, far = yR..yR+t) so the
    # HDPE is the visible OUTER skin covering the frame + posts, and the rivets pass through the HDPE into
    # the post (2026-09-03 — was inboard of the post face, leaving the frame exposed). Roof/floor widen
    # by t each side so they cap the skins' outer faces.
    # Roof + floor caps are PLAIN HDPE plates (NO cut-out) riveted to the OUTSIDE of the top/bottom
    # frame beams: the roof sits ON the beam top face (zc), the floor UNDER the beam bottom face (z0-t).
    # The housing skin's top/bottom edge butts the cap + a caulk bead seals it (2D Sheet 7 Detail A).
    cap_w = (yR + t) - (yL - t)
    floor = ruby_box("Bay wall bottom (floor cap, riveted to the outside of the bottom beams)", xf, yL - t, z0 - t, depth, cap_w, t, color=C_PLASTIC, alpha=0.5)
    if part == "floor":
        return floor
    rest = [
        ruby_box("Bay wall near (Yd)", xf, yL - t, z0, depth, t, hs, color=C_PLASTIC, alpha=0.5),
        ruby_box("Bay wall far (Yd)", xf, yR, z0, depth, t, hs, color=C_PLASTIC, alpha=0.5),
        ruby_box("Bay wall top (roof cap, riveted to the outside of the top beams)", xf, yL - t, zc, depth, cap_w, t, color=C_PLASTIC, alpha=0.5),
    ]
    if part == "rest":
        return '\n'.join(rest)
    return '\n'.join(rest + [floor])


def cage_face_rivets():
    """Blind-rivet rows tying the ROOF + FLOOR HDPE to the drum-cage top/bottom perimeter rails — the same
    fixing the side panels show (Sheet 2: HDPE riveted straight to the cage). Full perimeter on each face."""
    zc, z0 = LT_CAGE_TOP, LT_CAGE_BOT
    rr = 5
    p = []
    for xc, yd in bay_cap_rivets():
        p.append(draw.ruby_cylinder("Cage roof rivet", xc, yd, zc, rr, 6, axis="z", n=8, color="#C9CCD2"))
        p.append(draw.ruby_cylinder("Cage floor rivet", xc, yd, z0 - 6, rr, 6, axis="z", n=8, color="#C9CCD2"))
    return '\n'.join(p)


def bay_wall_cage_rivets():
    """Vertical rivet rows fixing the NEAR + FAR bay HDPE side walls to the FRONT + BACK cage posts
    (Sheet 2: HDPE riveted straight to the cage posts). Item 1, 2026-09-02."""
    yL, yR = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R
    z0, z1 = LT_CAGE_BOT, LT_CAGE_TOP
    x_front = ov.DRUM_CAGE_X0 + LT_BAY_EDGE_RIVET_IN        # mouth-edge row: the edge angle's upstand → HDPE only (Ø LT_BAY_EDGE_TAIL_CLR tail clearance in the post wall behind); the skins stop at the panel plane, short of the back posts
    t, LT, HEAD = ov.BAY_WALL_T, LT_BAY_EDGE_L_T, 1
    rr = 5
    p = []
    nz = int((z1 - z0 - 120) // LT_RIVET_PITCH)
    for i in range(nz + 1):
        zc = z0 + 60 + i * LT_RIVET_PITCH
        for xc in (x_front,):   # factory head on the upstand's outer face, shank through upstand + HDPE, tail in the post-wall clearance
            p.append(draw.ruby_cylinder("Near wall mouth-edge rivet (HDPE to angle)", xc, yL - t - LT - HEAD, zc, LT_RIVET_D / 2, HEAD + LT + t + LT_FRAME_T, axis="y", n=8, color="#C9CCD2"))
            p.append(draw.ruby_cylinder("Far wall mouth-edge rivet (HDPE to angle)", xc, yR - LT_FRAME_T, zc, LT_RIVET_D / 2, HEAD + LT + t + LT_FRAME_T, axis="y", n=8, color="#C9CCD2"))
    # horizontal rows along the TOP + BOTTOM edge of each side wall (into the top/bottom cage rails)
    nx = int((BAY_BACK_X - ov.DRUM_CAGE_X0 - 80) // LT_RIVET_PITCH)
    for i in range(nx + 1):
        xc = ov.DRUM_CAGE_X0 + 40 + i * LT_RIVET_PITCH
        for zc in (z0 + 30, z1 - 30):
            p.append(draw.ruby_cylinder("Near wall cage rivet", xc, yL - 6, zc, rr, 6, axis="y", n=8, color="#C9CCD2"))
            p.append(draw.ruby_cylinder("Far wall cage rivet", xc, yR, zc, rr, 6, axis="y", n=8, color="#C9CCD2"))
    return '\n'.join(p)


def bay_wall_edge_l_strips():
    """L-angle edge trims on the MOUTH (front) vertical edges of the near/far drum-cage HDPE side walls. The HDPE
    lies flat on the front cage post's side face (as it does along the rails); the angle's UPSTAND laps the HDPE's
    outer face and its POST leg wraps round the post's front face, capping the skin's front edge. The post leg
    rivets to the post's front face; the upstand rivets to the HDPE only (bay_wall_cage_rivets' mouth row). The
    back edge stops at the panel plane against the center-zone jamb (sealant bead), so it needs no angle."""
    z0, z1 = LT_CAGE_BOT, LT_CAGE_TOP
    h = z1 - z0
    LEG, LT = LT_BAY_EDGE_L_LEG, LT_BAY_EDGE_L_T
    t = ov.BAY_WALL_T
    c = C_ALUM
    x0 = ov.BAY_FRONT_X                                       # -890 front edge = the posts' front faces
    yL, yR = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R            # 700 near-post outboard face, 1662 far
    yNo, yFo = yL - t - LT, yR + t + LT                       # the angles' outer faces (the trim stands proud of the skin)
    HEAD = 1
    nz = int((z1 - z0 - 120) // LT_RIVET_PITCH)             # same Z stations as the HDPE mouth row
    post_leg_rivets = [draw.ruby_cylinder(f"Bay edge L post-leg rivet ({tag})", x0 - LT - HEAD, yc, z0 + 60 + i * LT_RIVET_PITCH,
                                          LT_RIVET_D / 2, HEAD + LT + LT_FRAME_T, axis="x", n=8, color="#C9CCD2")
                       for i in range(nz + 1)
                       for tag, yc in (("near", yL + LT_BAY_EDGE_POST_RIVET_IN), ("far", yR - LT_BAY_EDGE_POST_RIVET_IN))]
    return '\n'.join([
        # NEAR wall (HDPE at yL-t..yL on the post): upstand OUTSIDE the skin + post leg across the post's front face
        ruby_box("Bay edge L upstand (near-front)", x0, yNo, z0, LEG, LT, h, color=c),
        ruby_box("Bay edge L post-leg (near-front)", x0 - LT, yNo, z0, LT, LEG, h, color=c),
        # FAR wall (HDPE at yR..yR+t): mirror
        ruby_box("Bay edge L upstand (far-front)", x0, yFo - LT, z0, LEG, LT, h, color=c),
        ruby_box("Bay edge L post-leg (far-front)", x0 - LT, yFo - LEG, z0, LT, LEG, h, color=c),
    ] + post_leg_rivets)


def drum_side_light_seals():
    """Vertical LIGHT-SEAL baffles at the drum-center plane (X=DRUM_CX) closing the open gap between the
    fixed housing OUTER skin and the inner face of each cage/bay side wall. At X=DRUM_CX the round housing
    spans the full Yd width (DRUM_CY±HOUSING_R = 781..1581), so these two strips complete a light-tight
    cross-section and block the straight-down-the-side light leak past the drum (2026-09-03)."""
    yL, yR = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R
    z0, z1 = LT_SIDE_SEAL_Z0, LT_CAGE_TOP - 50           # BETWEEN the top/bottom cage beams (190..2184) — the
    #                                                       beams seal the ends; the baffle must not run through them
    t = ov.BAY_WALL_T
    yhn, yhf = DRUM_CY - HOUSING_R, DRUM_CY + HOUSING_R    # 781 / 1581 — housing outer surface, near / far
    xw = LT_SIDE_SEAL_T
    x0 = DRUM_CX - xw / 2
    c = C_GASKT
    return '\n'.join([
        ruby_box("Drum side light seal (near)", x0, yL, z0, xw, yhn - yL, z1 - z0, color=c),
        ruby_box("Drum side light seal (far)", x0, yhf, z0, xw, yR - yhf, z1 - z0, color=c),
        *(ruby_box(f"Drum side seal foot ({n})", x0, y, z0 - LT_SIDE_FOOT[1], xw, LT_SIDE_FOOT[0], LT_SIDE_FOOT[1], color=c)     # the axle beam stands lower than the rail beside it
          for n, y in (("near", yhn - LT_SIDE_FOOT[0]), ("far", yhf))),
    ])


def face_skins():
    """Center-zone face skins (hingepanel Sheet 6): the exterior one between the bay walls, on the cage's back posts, notched
    round the cage's side rails; the interior one on the frame between the corner channels. Both carry the personnel opening."""
    ym, (oz0, oz1) = (DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2, HP_FACE_OPEN_Z
    opening = (ym - HP_FACE_OPEN_W / 2, ym + HP_FACE_OPEN_W / 2, oz0, oz1)
    (e0, e1), (i0, i1), n = HP_FACE_SKIN_EXT_YD, HP_FACE_SKIN_INT_YD, HP_FACE_SKIN_NOTCH
    zn = HP_FACE_SKIN_EXT_Z1 - n
    look = dict(color=C_PLASTIC, alpha=0.5, hole_axis="x")
    return "\n".join([
        ruby_box("Center-zone face skin exterior (1/8in HDPE)", HP_FACE_SKIN_EXT_X, e0, PANEL_FLOOR_GAP, PANEL_SKIN_T, e1 - e0, HP_FACE_SKIN_EXT_Z1 - PANEL_FLOOR_GAP,
                 cutouts=[opening, (e0, e0 + n, zn, HP_FACE_SKIN_EXT_Z1), (e1 - n, e1, zn, HP_FACE_SKIN_EXT_Z1)], **look),
        ruby_box("Center-zone face skin interior (1/8in HDPE)", BRACE_RHS, i0, PANEL_FLOOR_GAP, PANEL_SKIN_T, i1 - i0, PANEL_Z_TOP - PANEL_FLOOR_GAP,
                 cutouts=[opening], **look),
        *(ruby_cylinder("Inside skin rivet", BRACE_RHS + PANEL_SKIN_T, y, z, LT_RIVET_D, 1, axis="x", n=8, color="#C9CCD2")
          for y, z in [(y, z) for y in HP_FACE_SKIN_INT_RIVET_YDS for z in HP_FACE_SKIN_INT_RIVET_ZS] + [(y, HP_FACE_SKIN_TOP_RIVET_Z) for y in HP_FACE_SKIN_TOP_RIVET_YDS])])


def slot_strip():
    """1/8in HDPE strip on the exterior face over the slot under the leaf top rail (hingepanel Sheet 6): three pieces butted over
    the jambs, riveted to the top rail and the corner beams; the center one stands on the roof cap."""
    parts = []
    for name, (y0, y1) in zip(("near", "center", "far"), HP_SLOT_STRIP_YDS):
        z0, rows = (HP_SLOT_STRIP_CAP_Z, HP_SLOT_STRIP_RIVET_ZS[1:]) if name == "center" else (HP_SLOT_STRIP_Z[0], HP_SLOT_STRIP_RIVET_ZS)
        parts.append(ruby_box(f"Slot strip {name} (1/8in HDPE)", -PANEL_SKIN_T, y0, z0, PANEL_SKIN_T, y1 - y0, HP_SLOT_STRIP_Z[1] - z0, color=C_PLASTIC, alpha=0.6,
                              **({"cutouts": [(HP_SLOT_STRIP_NOTCH[0], HP_SLOT_STRIP_NOTCH[1], z0, z0 + HP_SLOT_STRIP_NOTCH[2])], "hole_axis": "x"} if name == "near" else {})))   # clears the transport eye
        parts += [ruby_cylinder("Slot strip rivet", -PANEL_SKIN_T - 1, y, z, LT_RIVET_D, 1, axis="x", n=8, color="#C9CCD2")
                  for z in rows for y in (hp_slot_strip_rivets if z == HP_SLOT_STRIP_RIVET_ZS[1] else hp_slot_strip_low_rivets)(y0, y1)]
    return "\n".join(parts)


def surround_rivets():
    """Blind-rivet line tying the HDPE bay surround to the steel center-zone frame at
    the panel-plane lap (Yd = the two center-zone step lines). Rivet heads shown as small
    steel discs @ LT_RIVET_PITCH so the surround reads as FASTENED to the frame, not
    floating. Section detail: hingepanel Sheet 7; flat patterns: hingepanel Sheet 6."""
    yL, yR = ov.DRUM_CAGE_YD_L, ov.DRUM_CAGE_YD_R          # rivets follow the bay onto the cage faces
    z0, z1 = PANEL_FLOOR_GAP, HP_FACE_SKIN_EXT_Z1 - HP_FACE_SKIN_NOTCH
    rr, xr = 6, HP_FACE_SKIN_EXT_X - 6                    # head Ø exaggerated for visibility; on the exterior skin
    n = int((z1 - z0 - 120) // LT_RIVET_PITCH) + 1
    parts = []
    for yd in (yL + 8, yR - 8):                            # the two bay-wall ↔ cage-face lap lines
        for i in range(n):
            zc = z0 + 60 + i * LT_RIVET_PITCH
            parts.append(ruby_cylinder("Surround rivet", xr, yd, zc, rr, 6,
                                       axis="x", n=8, color="#C9CCD2"))
    return '\n'.join(parts)


# (bay_l_angles removed 2026-09-02 — the HDPE bay walls now blind-rivet STRAIGHT to the cage posts,
#  matching hingepanel Sheet 2; the L-angle standoff scheme is retired.)


# ━━━ PULL-OUT CORNER APRON (replaces the fold-down) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# The under-leaf floor gap is closed by a FIXED FULL-WIDTH BASE (Z0..APRON_BASE_TOP=130, continuous across
# the door bottom, NEVER moves) + two REMOVABLE pull-out STRIPS at the corner zones (Z130..PANEL_FLOOR_GAP_SIDE
# =282). Each strip locates in a 45° chamfer in the base at the bottom (ext-low → int-high; gravity-seats it
# exterior-down) and butts a flat ply LIP cleat (batten B1) lapped on the leaf's EXTERIOR face at the top.
# 1590A13 draw latches hold it, 4 per strip: TWO BOTTOM latches on the INTERIOR face (strip↔base joint, one
# at each strip END) draw the strip DOWN onto the chamfer; TWO EXTERIOR SPAN latches bridge B1 and a second
# ply batten B2 (added to the strip's exterior face, coplanar with B1) on the DOOR side (one at each END),
# drawing the strip UP to the leaf/lip. Putting the top-joint clamp on the exterior batten pair keeps it OFF
# the darkroom face, clear of the film-plane beam that an interior top latch fouled. Released, the strip
# slips out of the chamfer (nothing passes through the strip or lip). The drum-bay center (Yd YD_L..YD_R) has NO pull-out:
# the fixed base closes Z0..130 and the drum's own vertical cage seals Z130→217 as it sweeps.
#
# This is a THIRD approach to the swing-clearance problem (a fixed apron was tried + reverted 2026-10-31; the
# fold-down preceded it). The panel swings as a pure HORIZONTAL rotation about the vertical pivot — the leaf
# bottom stays at Z282 and sweeps sideways, it never lifts — so a FIXED apron reaching the seal plane sits in
# the sweep and blocks the panel. The PULL-OUT strip resolves it by being simply ABSENT during the swing: it
# lifts out of the sweep (no fold arc) and stows strapped inside. So the strip is a hide-on-swing DC child
# (shown closed, hidden when swung); the base is static. The far-pivot region (Yd C_WID−APRON_FIX_W..C_WID) is
# closed by a plate that swings on the leaf's lip cleat up to the pivot line, and a fixed plate past it.
APRON_X0       = 40 - APRON_STRIP_T        # 22 — apron interior face (inside the 40mm frame zone; clears the pivot post/plate)


def _prism_xz(name, xz, y0, ylen, color, alpha=1.0):
    """Prism from an (X,Z) polygon in the plane Yd=y0, pushpulled ylen in +Yd. For the 45° chamfer + strips."""
    pts = ", ".join(f"[{draw.mm(x)},{draw.mm(y0)},{draw.mm(z)}]" for (x, z) in xz)
    mute, alpha = draw._mute_ctx(None, alpha)          # honor a muted()/ghost context like ruby_box does
    color = draw.mute_hex(color, mute)
    r, g, b = draw.hex_to_rgb(color)
    mat = draw.shared_mat_name(name, color, alpha)
    return '\n'.join([
        '  grp = ents.add_group', f'  grp.name = "{name}"',
        f'  face = grp.entities.add_face({pts})',
        f'  face.reverse! if face.normal.y < 0',
        f'  face.pushpull({draw.mm(ylen)})',
        f'  mat = model.materials["{mat}"] || model.materials.add("{mat}")',
        f'  mat.color = Sketchup::Color.new({r}, {g}, {b})',
        f'  mat.alpha = {alpha}', '  grp.material = mat', ''])


_Z_BODY = APRON_BASE_TOP - APRON_CHAM   # 112 — base body top / chamfer bottom (the 45° strip seat spans 112→130)


def apron_base_geom():
    """FIXED full-width base (Z8..130, on the floor-anchor sub-plate), continuous — never moves. 18mm ply (X22..40), built as ONE
    continuous prism per Yd zone (chamfer integral to the base, not a separate wedge): the corner zones
    have the 45° chamfered top (ext-low X22=Z112 → int-high X40=Z130) = the pull-out strip seat (Sheet 16
    Detail D); the center + far-pivot top is flat at Z130. Plus a 1in tight-seal strip brush in a side-flange holder screwed to the base's
    interior face from jamb to jamb, its bristles standing up past Z130 to sweep the swinging cage's back
    bottom rail (Z140) and close the center gap (Sheet 16 Detail G). Bristles drawn to the rail bottom."""
    cgL, cgR = APRON_BRUSH_YD                           # jamb to jamb
    segs = [(APRON_STRIP_NEAR[0], APRON_STRIP_NEAR[1], True),      # near corner — chamfered strip seat
            (APRON_STRIP_NEAR[1], APRON_STRIP_FAR[0], False),      # center drum bay — flat top
            (APRON_STRIP_FAR[0], APRON_STRIP_FAR[1], True),        # far corner — chamfered strip seat
            (APRON_STRIP_FAR[1], C_WID, False)]               # far-pivot — flat top
    # The base stands ON the left floor-anchor sub-plate (which runs under it from X0), so it starts at Z = FLOOR_PLATE_T.
    parts = []
    for y0, y1, cham in segs:
        top = [(40, APRON_BASE_TOP), (APRON_X0, _Z_BODY)] if cham else [(40, APRON_BASE_TOP), (APRON_X0, APRON_BASE_TOP)]
        parts.append(_prism_xz("Apron fixed base (chamfered seat)" if cham else "Apron fixed base",
                     [(APRON_X0, FLOOR_PLATE_T), (40, FLOOR_PLATE_T)] + top, y0, y1 - y0, C_PLY, 1.0))
    parts.append(ruby_box("Apron base packer bar (5/16×1in)", APRON_X0, 0, 0, APRON_PACK_W, LEFT_SUBPLATE_YD0, APRON_PACK_T, color=C_STEEL))   # where the base stands past the floor plate
    parts.append(ruby_box("Apron base brush holder (interior face)", 40, cgL, APRON_HOLDER_Z0, APRON_HOLDER_T, cgR - cgL,
                          APRON_HOLDER_Z1 - APRON_HOLDER_Z0, color=C_ALUM))
    y0, y1 = APRON_PIVOT_FIXED
    parts += [ruby_box("Apron pivot-corner fixed plate", APRON_X0, y0, APRON_BASE_TOP, APRON_STRIP_T, y1 - y0, APRON_STRIP_TOP - APRON_BASE_TOP, color=C_PLY),
              ruby_box("Apron pivot-corner cleat", APRON_X0 - APRON_STRIP_T, y0, APRON_PIVOT_CLEAT_Z[0], APRON_STRIP_T, y1 - y0, APRON_PIVOT_CLEAT_Z[1] - APRON_PIVOT_CLEAT_Z[0], color=C_PLY),
              ruby_box("Apron pivot-corner EPDM", APRON_X0, APRON_PIVOT_LEAF[1], APRON_BASE_TOP, APRON_STRIP_T, APRON_PIVOT_SEAL_T, APRON_STRIP_TOP - APRON_BASE_TOP, color=C_GASKT)]
    for i in range(int((cgR - cgL) // 12)):
        yc = cgL + 6 + i * 12
        parts.append(ruby_box("Apron base brush bristle", 40 + APRON_HOLDER_T / 2 - 1, yc, APRON_HOLDER_Z1, 2, 2, LT_CAGE_BOT - APRON_HOLDER_Z1, color="#141414"))
    return '\n'.join(parts)


def apron_draw_latch(yl, jt, keeper_below):
    """Apron pull-out strip DRAW LATCH — McMaster 1590A13 surface-mounted toggle draw latch (datasheet:
    58mm long, 1.063in=27mm latching distance, No.5/6 mounting screws). Mounted on the INTERIOR (darkroom)
    face (X40), axis VERTICAL, spanning a strip joint at Z=jt. TWO per strip end — one at each joint:
      • keeper_below=True  → the BOTTOM joint (strip↔base, jt=APRON_BASE_TOP): KEEPER on the fixed BASE below,
        LEVER BODY on the STRIP above; thrown, it draws the strip DOWN onto its 45° chamfer seat.
      • keeper_below=False → the TOP joint (strip↔leaf, jt=APRON_STRIP_TOP): KEEPER on the swinging LEAF above,
        LEVER BODY on the STRIP below; thrown, it draws the strip UP against the leaf bottom + lip register.
    Nothing passes through the strip or lip, so released the strip simply slips out of the chamfer (the
    chamfer, not the latch, allows removal). Operated from inside, like every other latch (Sheet 16 Detail F)."""
    xf = 40                                           # interior (darkroom) face — both halves mount here, coplanar
    W = APRON_LATCH_W                                 # latch width along Yd (0.87in datasheet)
    PRJ = APRON_LATCH_PRJ                             # projection off the face +X (0.50in datasheet)
    G, KH, BH = APRON_LATCH_GAP, APRON_LATCH_KEEPER_H, APRON_LATCH_BODY_H
    kz = jt - G - KH if keeper_below else jt + G      # keeper on the part below (base) or above (leaf) the joint
    bz = jt + G if keeper_below else jt - G - BH      # lever body on the STRIP, on the joint's strip side
    return '\n'.join([
        ruby_box("Apron draw latch keeper 1590A13", xf, yl - W / 2.0, kz, APRON_LATCH_KEEPER_T, W, KH, color=C_VALVE),        # keeper plate on the fixed part
        ruby_box("Apron draw latch body 1590A13", xf, yl - W / 2.0, bz, PRJ, W, BH, color=C_VALVE),        # lever housing on the STRIP
        ruby_box("Apron draw latch bail", xf + PRJ - 3, yl - W / 2.0 + 3, jt - 15, 3, W - 6, 30, color=C_VALVE),  # over-center bail across the joint
    ])


_B2_TOP = APRON_STRIP_TOP - APRON_LIP_DROP - APRON_B2_GAP   # 242 — strip batten (B2) top, under the lip batten bottom (Z246)
_B2_H   = APRON_B2_H               # strip batten height (Z188..242)


def apron_span_latch(yl):
    """EXTERIOR span DRAW LATCH (McMaster 1590A13) bridging the leaf lip batten (B1) and the strip batten
    (B2) — both coplanar on the EXTERIOR (door-side) face at X = APRON_X0 − APRON_STRIP_T (4). The KEEPER
    screws to B1 (leaf, upper), the LEVER BODY to B2 (strip, lower); thrown, it draws the strip UP against
    the leaf/lip. It mounts + operates on the DOOR side (the cargo doors are open in operation), so nothing
    projects into the darkroom — this is what clears the film-plane beam that an interior top latch fouled."""
    xf = APRON_X0 - APRON_STRIP_T            # 4 — the coplanar batten exterior face
    W, PRJ = APRON_LATCH_W, APRON_LATCH_PRJ   # 1590A13 width (0.87in) + projection off the face (0.50in)
    G, KH, KT, BH = APRON_LATCH_GAP, APRON_LATCH_KEEPER_H, APRON_LATCH_KEEPER_T, APRON_LATCH_BODY_H
    jt = _B2_TOP + G                          # 244 — B1↔B2 parting line the latch closes
    return '\n'.join([
        ruby_box("Apron span latch keeper 1590A13", xf - KT, yl - W / 2.0, jt + G, KT, W, KH, color=C_VALVE),    # keeper on B1 (leaf, above)
        ruby_box("Apron span latch body 1590A13", xf - PRJ, yl - W / 2.0, jt - G - BH, PRJ, W, BH, color=C_VALVE),  # lever body on B2 (strip, below) — projects −X (door side)
        ruby_box("Apron span latch bail", xf - PRJ, yl - W / 2.0 + 3, jt - 15, 3, W - 6, 30, color=C_VALVE),    # over-center bail across the B1↔B2 parting line
    ])


def apron_strips_geom():
    """The two REMOVABLE pull-out strips at the corner zones (near Yd0..YD_L, far Yd YD_R..C_WID−APRON_FIX_W),
    18mm ply (X22..40). Bottom is a 45° chamfer mating the base seat; top flat at 282 — the strip LOCATES in
    the chamfer and butts the lip. Each strip also carries a second ply batten B2 on its EXTERIOR face
    (coplanar with the leaf lip batten B1). Latch layout, 4 per strip: TWO bottom draw latches (interior,
    strip↔base joint, draw the strip DOWN onto the chamfer) one at each strip END + TWO exterior SPAN draw
    latches (apron_span_latch, bridging B1↔B2 on the door side, draw the strip UP to the leaf/lip) one at
    each strip END. The span latches live on the exterior, clear of the film-plane beam. CHILD of the Panel
    Swing DC: SHOWN when closed, ABSENT (hidden) when swung; the strip + B2 + latches travel + hide together."""
    parts = []
    LAT_BAY, LAT_STILE = APRON_LATCH_IN_BAY, APRON_LATCH_IN_STILE   # inboard (drum-bay side) inset; OUTBOARD inset keeps the
    #                                                    latch off the door-frame END stile (DOOR_FRAME_YD0/YD1 +
    #                                                    its 2in face) for screw purchase + access
    for nm, (y0, y1), out_lo in (("near", APRON_STRIP_NEAR, True), ("far", APRON_STRIP_FAR, False)):
        parts.append(_prism_xz(f"Pull-out apron strip ({nm})",
                     [(APRON_X0, _Z_BODY), (40, APRON_BASE_TOP), (40, APRON_STRIP_TOP), (APRON_X0, APRON_STRIP_TOP)],
                     y0, y1 - y0, C_PLY, 0.9))
        # B2 — second ply batten on the strip EXTERIOR face (X4..22), coplanar with the leaf lip batten B1
        parts.append(ruby_box(f"Strip batten B2 ({nm})", APRON_X0 - APRON_STRIP_T, y0, _B2_TOP - _B2_H,
                              APRON_STRIP_T, y1 - y0 - (0 if out_lo else APRON_PIVOT_LAP), _B2_H, color=C_PLY, alpha=0.95))
        lats = (y0 + LAT_STILE, y1 - LAT_BAY) if out_lo else (y0 + LAT_BAY, y1 - LAT_STILE)
        for yl in lats:
            parts.append(apron_draw_latch(yl, APRON_BASE_TOP, True))   # bottom — interior strip↔base joint (draws down), one per END
            parts.append(apron_span_latch(yl))                         # exterior span latch (B1↔B2), one per END
    return '\n'.join(parts)


def apron_lip_geom():
    """The ply LIP cleat on the leaf's EXTERIOR face at each corner zone (Sheet 16 Detail E) — a flat cleat
    just exterior of the strip (X4..22), projecting below the leaf bottom (Z246..282) as the downstand the
    strip's exterior top butts + seals against. Travels with the leaf (Panel Swing child, always present —
    stays when the strip is pulled out), so it is NOT hidden on swing."""
    x0, x1 = APRON_X0 - APRON_STRIP_T, APRON_X0          # 4..22 — exterior of the strip face
    z0 = APRON_STRIP_TOP - APRON_LIP_DROP                     # 246 — downstand bottom (register)
    parts = []
    for nm, (y0, y1) in (("near", (HP_STILE_YD0, APRON_STRIP_NEAR[1])), ("far", (APRON_STRIP_FAR[0], APRON_PIVOT_LEAF[1]))):   # the near cleat starts at the free-edge stile, the far one runs on to the pivot line
        parts.append(ruby_box(f"Leaf lip cleat ({nm})", x0, y0, z0, x1 - x0, y1 - y0, APRON_STRIP_TOP - z0, color=C_PLY, alpha=0.95))
    (y0, y1), t = APRON_PIVOT_LEAF, APRON_PIVOT_BACK_T
    parts += [ruby_box("Leaf pivot-corner plate", APRON_X0, y0, APRON_PIVOT_LEAF_Z0, APRON_STRIP_T, y1 - y0, APRON_STRIP_TOP - APRON_PIVOT_LEAF_Z0, color=C_PLY),
              ruby_box("Leaf pivot-corner backing", APRON_X0 - t, y0 - APRON_PIVOT_LAP, APRON_PIVOT_LEAF_Z0, t, 2 * APRON_PIVOT_LAP, z0 - APRON_PIVOT_LEAF_Z0, color="#26282C"),
              ruby_box("Leaf pivot-corner EPDM", APRON_X0, y0, APRON_BASE_TOP, APRON_STRIP_T, y1 - y0, APRON_PIVOT_SEAL_T, color=C_GASKT)]
    return '\n'.join(parts)


def fixed_lip_cleat():
    """The near strip's lip register under the FIXED left box (Yd0..HP_FIXED_BOX_YD1): a fixed ply cleat, the same
    section as the leaf lip cleat, screwed up into the box bottom — keeps the light path under the box closed while the
    swinging cleat ends at the free-edge stile (Sheet 16)."""
    x0, x1 = APRON_X0 - APRON_STRIP_T, APRON_X0
    z0 = APRON_STRIP_TOP - APRON_LIP_DROP
    return ruby_box("Fixed lip cleat (under the fixed left box)", x0, 0, z0, x1 - x0, HP_FIXED_BOX_YD1, APRON_STRIP_TOP - z0, color=C_PLY, alpha=0.95)


# ── Assemble the Ruby script ─────────────────────────────────────────────────

def panel_pivot():
    """Cargo-door panel + its vertical SWING pivot.

    The panel + drum assembly rotates ~56° about a Ø89 CHS post (the film-plane
    far-left upright, REUSED — geometry single-sourced from the light-trap model,
    axle()) to clear the cargo doors for transport. The old HGR20 ceiling-rail
    suspension + HGH20CA carriages are retired. Shown here shut at X=0 (operating).
    This is the AGGREGATION entry for overview + construction: it carries the FULL closed panel
    (hinge_panel skins/frame/cam latches/handle, the fixed near + far boxes with their EPDM, the trimmed
    swing top seal, the moving pivot hub + hinge brackets, the transport-stay brackets and the pull-out
    apron), so those models match lighttrap. Lighttrap-only: the swing split/DC, the removable rails and
    the transport stays themselves (drawn only in the swung transport pose — not fitted in operation).
    """
    jL, jR = PANEL_CORNER_YD_L, PANEL_CORNER_YD_R
    parts = [axle()]
    # DETAILED cargo-door panel at operational position (X=0), aggregated so overview + construction
    # MATCH lighttrap: skins + center frame + 2 cam latches + pull handle. seals=False — its full-width strips
    # are superseded; the closed seal set is swing_top_seal() + the fixed boxes' strips below.
    parts.append(hinge_panel(seals=False))
    parts.append(swing_top_seal())
    parts.append(pivot_link())
    # Near corner = the FIXED left box + ply + its EPDM + lip cleat (to the pinhole side) + the SWINGING Fan-B ply
    # mount panel (carries the centered fan, travels with the leaf), split at the swing cut PANEL_CUT_YD.
    parts.append(near_leaf(seals=True))
    parts.append(far_leaf())
    parts.append(fan_b_mount_panel(0.6))   # shared builder (same swinging panel lighttrap swings)
    # Transport-lock support brackets (top + bottom): the near-wall stay anchors
    # (sandwiched inside/outside plates + eye + 4× M16) and the frame-side stay eyes.
    # The stay ROD/turnbuckle itself is left out — only the permanent brackets are shown.
    parts.append(wall_anchors())
    parts.append(frame_hooks())
    # Bottom pull-out corner apron — full parity with lighttrap (fixed base + removable strips + leaf lip
    # batten B1 + strip batten B2 + the bottom/span draw latches). Static here (overview is a GA, no swing DC).
    parts.append(apron_base_geom())
    parts.append(apron_strips_geom())
    parts.append(apron_lip_geom())
    return '\n'.join(parts)


def light_trap_bay(part="all"):
    """B2 punch-out bay as one context blob: the bay + (unless floor-only) the cage rivets.
    SINGLE OWNER — overview + construction draw lt.light_trap_bay() (was the ov.light_trap_bay wrapper)."""
    if part == "floor":
        return bay(part="floor")
    return "\n".join([bay(part=part), surround_rivets(), cage_face_rivets(), bay_wall_cage_rivets(),
                      bay_wall_edge_l_strips(), drum_side_light_seals()])


def generate_ruby():
    import generate_walkway_model as wm   # owns left_floor_cantilevers() (late: walkway pulls in ov)
    # Fixed subsystems (do NOT swing). Context reaches WALL_FAR so the near wall carries
    # the transport-stay anchor (X≈1694, beyond the PARTIAL_X tray/walkway crop).
    static_comps = [
        component("Context", "Context", context(x_far=WALL_FAR)),
        component("Fixed Door Frame", "Door Frame", door_frame()),
        component("Pivot Axle (Ø89 post + bearings)", "Pivot Axle", axle()),
        component("Fixed left panel", "Near Leaf", near_leaf()),
        component("Fixed far box", "Far Leaf", far_leaf()),
        component("Processing Tray (partial)", "Processing Tray", processing_tray_partial()),
        component("Walkways (near + far, partial)", "Walkways", walkways_partial()),
        # Film-plane left FIXED rig (parked carriage/skate/U-joint + parking STUB + wall-seat saddles/hangers)
        # is STATIC — it STAYS in place through the swing; only the REMOVABLE lift-out rail (lfr_inst, a swing
        # child) is removed for transport (2026-09-03). So it is a root component here, not a swing child.
        component("Film-plane left (fixed rig: stub + cradle + hangers)", "Film Plane Rails", film_plane_left()),
        component("Transport stay wall anchors", "Lock anchor", wall_anchors()),
        component("Fan B electrical box", "Fan B Cable", fan_b_box()),
        component("Apron fixed full-width base", "Bottom Apron", apron_base_geom()),
        # The FIXED left-walkway floor-leg cantilevers + the floor-anchor sub-plate they (and the pivot post + apron base)
        # bolt to — the swinging panel's cage underside (Z130) passes over the post tops (Z115). Shared walkway builder.
        component("Left-walkway floor-leg cantilevers + sub-plate", "Walkways", '\n'.join(wm.left_floor_cantilevers())),
    ]
    static_body = '\n'.join(static_comps)

    # Moving assembly → the Panel Swing DC. Everything that swings lives here: the SPLIT
    # panel (trimmed to PANEL_CUT..PIVOT, the full-width seals erased below) + bay +
    # housing + drum cage + Fan B + the moving hub + stay eyes.
    dc_body = '\n'.join([
        hinge_panel(),
        # Fan B corner: 18mm PLYWOOD mount band (leaf bottom up to PANEL_FAN_BAND_Z); the HDPE corner skins sit above it.
        fan_b_mount_panel(0.5),
        # swing panel + its top seal now run to the PIVOT line (the pivot-corner plywood travels with it).
        swing_top_seal(),
        # panel bottom EPDM (L/R, trimmed) dropped — superseded by the fold-down apron + its top brush.
        bay(),
        surround_rivets(),                # blind rivets tying the bay surround to the frame (Sheet 7)
        cage_face_rivets(),               # roof + floor HDPE riveted to the cage rails (like the side panels)
        bay_wall_cage_rivets(),           # near/far side-wall HDPE riveted to the front+back cage posts (item 1)
        bay_wall_edge_l_strips(),          # L-angle fixing rails on the side-wall vertical edges (post leg + HDPE upstand)
        drum_side_light_seals(),          # baffles closing the housing↔side-wall side gap (light seal)
        drum_housing(DRUM_CX, DRUM_CY),   # housing + rotor are static geometry in the swing
        drum_rotor(DRUM_CX, DRUM_CY),     # def, so they swing rigidly at the correct position
        drum_frame(),
        fan_b(),
        pivot_link(),
        # (door-plane pivot_connect beams removed — the frame→post connection is the inboard hub + 3 hinge
        #  brackets landing on the leaf pivot-edge stile; see pivot_corner_leaf + pivot_link, Sheet 14.)
        frame_hooks(),
    ])

    # Cargo-door leaves (local-origin geometry for the swing DC). NB renamed to avoid
    # colliding with the near_leaf()/far_leaf() PANEL builders above.
    door_near = door_leaf_local("near")
    door_far = door_leaf_local("far")
    door_y0, door_y1 = CARGO_DOOR_PIN_YD, C_WID - CARGO_DOOR_PIN_YD      # leaf pin lines, outside the two corner posts

    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Lighttrap Model",
        "Personnel access during operation is via a revolving light trap drum built into the panel. "
        "Operators can enter or exit at any time without opening the full panel or admitting daylight "
        "— for example, between coating of the photosensitive material, or while the exposure is being made.",
        draw.model_uid("lighttrap"), "sketchup")

    # ── Standalone interactive drum+frame sub-assembly (its own "Drum revolve" scene) ──
    # The FIXED frame (housing + cage + upper bearing) is one static component; the ROTOR is a
    # TOP-LEVEL Dynamic Component built at LOCAL origin (so its axis is the drum axis) + instanced
    # at the drum center — click it to ANIMATE 90°/step through the revolving-door positions.
    revolve_frame_comp = component("Drum Revolve — Frame (housing · cage · bearing)",
                                   "Drum Revolve",
                                   drum_housing(DRUM_CX, DRUM_CY) + "\n" + drum_frame()
                                   + "\n" + drum_side_light_seals())
    revolve_rotor_body = drum_rotor(0, 0)          # local origin → the DC's RotZ revolves about the drum axis

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Light Trap (dynamic swing)", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# Idempotent rebuild: erase ALL prior instances.
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
# ── Tags (layers) ──
{tags_ruby}

# ── Fixed subsystems ──
{static_body}

# Strike the original 50×50 far brace post — the Ø89 pivot post replaces it.
fpdef = model.definitions.to_a.find {{ |d| d.name =~ /Film-Plane Rails/ }}
fpdef.entities.grep(Sketchup::Group).each {{ |g| g.erase! if g.name =~ /FP Brace Post L .far wall./ }} if fpdef

# ═══ Panel Swing — DYNAMIC COMPONENT (the swinging assembly) ═══
# Interact tool → click to ANIMATE the panel 0→{LOCK}° about the vertical pivot. The whole
# assembly (panel + bay + housing + drum rotor + cage + Fan B + hub) is STATIC geometry in
# this def — it all swings rigidly as one. (The old nested drum-revolve DC reset its own
# position on redraw, so the rotor is now baked into the swing assembly at the correct place.)
defn = model.definitions.add("Panel Swing")
ents = defn.entities
{dc_body}
# Trim to the 3-zone split: erase the full-width seals
# (the fixed left/far leaves + the trimmed swing seals provide the rest).
defn.entities.grep(Sketchup::Group).select {{ |g| g.name =~ /EPDM seal left|EPDM seal right|EPDM seal bottom L$|EPDM seal bottom R$|EPDM seal top$/ }}.each {{ |g| g.erase! }}

# ── Lift-out walkways — a CHILD DC component inside the swing def: HIDDEN when the panel
#    swings (lifted out for transport). Built at world coords, then shifted with the rest
#    of the def below so the instance's +pivot translate restores the world position. The
#    child's `_hidden_formula` reads the parent Panel Swing's `swing` attribute. ──
lw_defn = model.definitions.add("Lift-out Walkways")
ents = lw_defn.entities
{liftout_walkways()}
ents = defn.entities
lw_inst = ents.add_instance(lw_defn, Geom::Transformation.new)
lw_inst.name = "Lift-out Walkways"
lw_inst.layer = model.layers["Walkways"]
lw_inst.set_attribute("dynamic_attributes", "_name", "LiftoutWalkways")
lw_inst.set_attribute("dynamic_attributes", "hidden", 0.0)
lw_inst.set_attribute("dynamic_attributes", "_hidden_formula", "PanelSwing!swing>0.5")

# ── Transport stay rods — a CHILD DC component inside the swing def: SHOWN only when the
#    panel is swung open (the turnbuckle stays are engaged AFTER the swing). Built in
#    TRANSPORT (swung) coords, then added with a -LOCK° pre-rotation about the pivot so the
#    parent's +LOCK°·swing cancels it at swing=1 → the rod lands exactly on the panel eye
#    (which also swings to SOCKET) and the static wall-anchor eye. A child, so its
#    `_hidden_formula` (ancestor ref PanelSwing!swing) re-evaluates as the panel animates. ──
sr_defn = model.definitions.add("Transport Stay Rods")
ents = sr_defn.entities
{stay_rods()}
ents = defn.entities
sr_tr = Geom::Transformation.rotation([{PIVOT_X}.mm, {PIVOT_YD}.mm, 0], Z_AXIS, (-{LOCK}).degrees)
sr_inst = ents.add_instance(sr_defn, sr_tr)
sr_inst.name = "Transport Stay Rods"
sr_inst.layer = model.layers["Lock anchor"]
sr_inst.set_attribute("dynamic_attributes", "_name", "TransportStayRods")
sr_inst.set_attribute("dynamic_attributes", "hidden", 1.0)
sr_inst.set_attribute("dynamic_attributes", "_hidden_formula", "PanelSwing!swing<0.5")

# ── Fan B flexible connector — a CHILD DC component inside the swing def: SHOWN when the
#    door is CLOSED (plugged in), HIDDEN when the panel swings open (the jumper is unplugged
#    before transport). Built at world (closed) coords; the orange coil follows Fan B and
#    hides past swing 0.5. Same child-DC + hidden-formula pattern as the lift-out walkways. ──
fbc_defn = model.definitions.add("Fan B Cable")
ents = fbc_defn.entities
{em.fan_b_flex()}
ents = defn.entities
fbc_inst = ents.add_instance(fbc_defn, Geom::Transformation.new)
fbc_inst.name = "Fan B Cable"
fbc_inst.layer = model.layers["Fan B Cable"]
fbc_inst.set_attribute("dynamic_attributes", "_name", "FanBCable")
fbc_inst.set_attribute("dynamic_attributes", "hidden", 0.0)
fbc_inst.set_attribute("dynamic_attributes", "_hidden_formula", "PanelSwing!swing>0.5")

# ── Lift-out film rail — a CHILD DC component inside the swing def: HIDDEN when the panel
#    swings (the removable left rail pair + clamp bars are lifted out for transport, clearing
#    the X=150 rail plane for the swinging drum surround). Built at world coords; same child-DC
#    + hidden-formula pattern as the lift-out walkways. As a swing child it also rides rigidly
#    with the surround through the animation, so it never sweeps into it. ──
lfr_defn = model.definitions.add("Lift-out Film Rail")
ents = lfr_defn.entities
{liftout_film_rail()}
ents = defn.entities
lfr_inst = ents.add_instance(lfr_defn, Geom::Transformation.new)
lfr_inst.name = "Lift-out Film Rail"
lfr_inst.layer = model.layers["Film Plane Rails"]
lfr_inst.set_attribute("dynamic_attributes", "_name", "LiftoutFilmRail")
lfr_inst.set_attribute("dynamic_attributes", "hidden", 0.0)
lfr_inst.set_attribute("dynamic_attributes", "_hidden_formula", "PanelSwing!swing>0.5")

# (Film-plane left FIXED rig is now a STATIC root component — see static_comps above — so it STAYS through
#  the swing; only the REMOVABLE lift-out rail (lfr_inst) hides. It is no longer a swing-DC child.)

# ── Pull-out apron strips — ONE CHILD DC component inside the swing def. The removable corner strips are
#    SHOWN when the door is CLOSED and ABSENT (HIDDEN) once the panel swings: they lift out of the leaf's
#    horizontal sweep (no fold arc) and stow strapped inside. Same hide-on-swing pattern as the lift-out
#    rail; there is NO folded mirror state (the fold-down's UP/FOLDED swap is retired). ──
ps_defn = model.definitions.add("Pull-out apron strips (removable)")
ents = ps_defn.entities
{apron_strips_geom()}
ents = defn.entities
ps_inst = ents.add_instance(ps_defn, Geom::Transformation.new)
ps_inst.name = "Pull-out apron strips (removable)"
ps_inst.layer = model.layers["Bottom Apron"]
ps_inst.set_attribute("dynamic_attributes", "_name", "PullOutApronStrips")
ps_inst.set_attribute("dynamic_attributes", "hidden", 0.0)
ps_inst.set_attribute("dynamic_attributes", "_hidden_formula", "PanelSwing!swing>0.5")

# Leaf LIP cleats — a Panel Swing CHILD that travels with the leaf and STAYS through the swing (the
# strip butts + latches to it; it is screwed to the leaf, so it is always present — no hide formula).
lp_defn = model.definitions.add("Leaf lip cleats")
ents = lp_defn.entities
{apron_lip_geom()}
ents = defn.entities
lp_inst = ents.add_instance(lp_defn, Geom::Transformation.new)
lp_inst.name = "Leaf lip cleats"
lp_inst.layer = model.layers["Bottom Apron"]

# Shift the moving def by -pivot so the def origin sits at the pivot — then the instance's
# RotZ swings the assembly about the pivot (same origin-at-rotation-point pattern the
# cargo-door leaves use).
shift = Geom::Transformation.translation([(-{PIVOT_X}).mm, (-{PIVOT_YD}).mm, 0])
defn.entities.transform_entities(shift, defn.entities.to_a)

inst = entities.add_instance(defn, Geom::Transformation.translation([{PIVOT_X}.mm, {PIVOT_YD}.mm, 0]))
inst.name = "Panel Swing"
inst.layer = model.layers["Panel Swing"]
da = "dynamic_attributes"
[defn, inst].each do |e|
  e.set_attribute(da, "_name", "PanelSwing")
  e.set_attribute(da, "_lengthunits", "MILLIMETERS")
  e.set_attribute(da, "swing", 0.0)
end
inst.set_attribute(da, "_swing_access", "VIEW")
inst.set_attribute(da, "_swing_label", "Swing")
inst.set_attribute(da, "rotz", 0.0)
inst.set_attribute(da, "_rotz_formula", "{LOCK}*swing")
inst.set_attribute(da, "onclick", 'ANIMATE("swing", 0, 1)')
inst.set_attribute(da, "_onclick_access", "NONE")
dc_inst = inst

# ═══ Cargo Doors — DYNAMIC COMPONENT (click to close) ═══
# Parent "Cargo Doors" holds two leaf children whose RotZ is driven by the
# parent's "shut" attribute (0 = folded back along the side walls / ±270°, 1 = closed / 0°). Click the parent
# with the Interact tool → ANIMATE shut 0↔1 swings both leaves together.
doors_defn = model.definitions.add("Cargo Doors")
doors_ents = doors_defn.entities

near_defn = model.definitions.add("Cargo Door Leaf Near")
ents = near_defn.entities
{door_near}
near_inst = doors_ents.add_instance(near_defn, Geom::Transformation.translation([{CARGO_DOOR_PIN_X}.mm, {door_y0}.mm, 0]))
near_inst.name = "Leaf Near"

far_defn = model.definitions.add("Cargo Door Leaf Far")
ents = far_defn.entities
{door_far}
far_inst = doors_ents.add_instance(far_defn, Geom::Transformation.translation([{CARGO_DOOR_PIN_X}.mm, {door_y1}.mm, 0]))
far_inst.name = "Leaf Far"

doors_inst = entities.add_instance(doors_defn, Geom::Transformation.new)
doors_inst.name = "Cargo Doors"
doors_inst.layer = model.layers["Cargo Doors"]

dda = "dynamic_attributes"
doors_inst.set_attribute(dda, "_name", "CargoDoors")
doors_inst.set_attribute(dda, "shut", 0.0)
doors_inst.set_attribute(dda, "_shut_access", "VIEW")
doors_inst.set_attribute(dda, "_shut_label", "Shut")
doors_inst.set_attribute(dda, "onclick", 'ANIMATE("shut", 0, 1)')
doors_inst.set_attribute(dda, "_onclick_access", "NONE")
near_inst.set_attribute(dda, "_name", "LeafNear")
near_inst.set_attribute(dda, "rotz", 270.0)
near_inst.set_attribute(dda, "_rotz_formula", "270*(1-CargoDoors!shut)")
far_inst.set_attribute(dda, "_name", "LeafFar")
far_inst.set_attribute(dda, "rotz", -270.0)
far_inst.set_attribute(dda, "_rotz_formula", "-270*(1-CargoDoors!shut)")

# ═══ Drum Revolve — standalone interactive sub-assembly (its own scene) ═══
# A SEPARATE copy of the drum + fixed frame on the "Drum Revolve" tag (hidden in every other
# scene). The FIXED frame is one static component; the DRUM is a TOP-LEVEL Dynamic Component —
# NOT nested in the swing (that nesting reset the old drum-revolve DC on redraw). Click the drum
# with the Interact tool → ANIMATE the drum 90°/step: opening↔EXTERIOR (enter) → solid wall
# (sealed) → opening↔INTERIOR (exit) → sealed → back. The stile + pull handle revolve with it.
{revolve_frame_comp}
rev_defn = model.definitions.add("Drum Rotor (revolve)")
ents = rev_defn.entities
{revolve_rotor_body}
revolve_inst = entities.add_instance(rev_defn, Geom::Transformation.translation([{DRUM_CX}.mm, {DRUM_CY}.mm, 0]))
revolve_inst.name = "Drum Rotor (revolve)"
revolve_inst.layer = model.layers["Drum Revolve"]
rda = "dynamic_attributes"
[rev_defn, revolve_inst].each do |e|
  e.set_attribute(rda, "_name", "DrumRevolve")
  e.set_attribute(rda, "_lengthunits", "MILLIMETERS")
  e.set_attribute(rda, "pos", 0.0)
end
revolve_inst.set_attribute(rda, "_pos_access", "VIEW")
revolve_inst.set_attribute(rda, "_pos_label", "Revolve step")
revolve_inst.set_attribute(rda, "rotz", 0.0)
revolve_inst.set_attribute(rda, "_rotz_formula", "90*pos")
revolve_inst.set_attribute(rda, "onclick", 'ANIMATE("pos", 0, 1, 2, 3)')
revolve_inst.set_attribute(rda, "_onclick_access", "NONE")

# ── "Labeled" scene callouts (Labels tag — shown only in the "Labeled" scene) ──
{lighttrap_labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

# ── Remove stale tags from earlier generator versions ──
keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── Tag the Panel Swing's skin / EPDM-seal / Fan-B sub-parts onto hideable tags (they
#    default to the always-on untagged layer, so the "Handle · Frame · Pivot" scene can't
#    drop them otherwise). The frame jambs/header, handle, hinges, latches, drum stay. ──
ps_defn = model.definitions["Panel Swing"]
if ps_defn
  skin_l = model.layers["Panel skin"]
  fan_l  = model.layers["Fan B"]
  drum_l = model.layers["Drum shell"]
  ps_defn.entities.grep(Sketchup::Group).each do |g|
    nm = g.name.to_s
    if nm.include?("corner") || nm.include?("face skin") || nm.include?("near (swing") || nm.include?("EPDM") || nm.include?("Bay wall") || nm.include?("mount band")
      g.layer = skin_l if skin_l
    elsif nm.include?("Fan B")
      g.layer = fan_l if fan_l
    elsif nm.include?("C-shell") || nm.include?("Housing arc")
      g.layer = drum_l if drum_l
    end
  end
end

# ── Tag the FIXED leaf PLYWOOD ("Fixed left ply", inside the Near-Leaf steel component) onto its own
#    "Plywood" layer, so the steel scene can drop the ply while keeping the leaf's U-frame + strikes. ──
ply_l = model.layers["Plywood"]
if ply_l
  model.definitions.each do |d|
    d.entities.grep(Sketchup::Group).each do |g|
      nm = g.name.to_s
      g.layer = ply_l if nm.include?("ply") && !nm.include?("mount band") && !nm.downcase.include?("apron")
    end
  end
end

# ── Camera + scenes (the swing is interactive; plus a "Labeled" callout scene) ──
model.layers.each {{ |l| l.visible = true }}
model.layers["Labels"].visible = false if model.layers["Labels"]  # frame geometry, not labels
model.layers["Drum Revolve"].visible = false if model.layers["Drum Revolve"]  # interactive copy → its own scene only
bb = model.bounds
ctr = bb.center
dir = Geom::Vector3d.new(-0.6, -0.72, 0.45); dir.normalize!
eye = ctr.offset(dir, bb.diagonal * 1.5)
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents
model.active_view.zoom(0.62)   # pull back so callouts have margin (and read larger)
# Overview — main interactive scene (Labels OFF), listed first.
page = model.pages.add("Overview")
page.use_camera = true

# ── "Handle · Frame · Pivot" scene — isolate the swinging panel (frame + interior pull
#    handle) and the Ø89 pivot post, hiding the container/tray/walkway clutter so the
#    handle-to-frame mounting reads clearly. Per-page tag visibility is captured on add. ──
hf_keep = ["Door Frame", "Pivot Axle", "Panel Swing"]
model.layers.each {{ |l| l.visible = false }}
hf_keep.each {{ |n| model.layers[n].visible = true if model.layers[n] }}
# drum panels + the blue/brown panel skins stay visible here at 50% opacity for context
# (Fan B stays hidden); the steel frame + handle read solid on top.
model.layers["Drum shell"].visible = true if model.layers["Drum shell"]
model.layers["Panel skin"].visible = true if model.layers["Panel skin"]
# 3/4 view from the interior side (high X), near-Yd corner, slightly above — sets the
# viewing DIRECTION; the zoom-to-fit below then frames it (the old fixed eye read zoomed-out).
hf_eye = Geom::Point3d.new(3200, 250, 1950)
hf_tgt = Geom::Point3d.new(120, 1150, 1080)
model.active_view.camera = Sketchup::Camera.new(hf_eye, hf_tgt, Z_AXIS)
hf_focus = model.entities.grep(Sketchup::ComponentInstance).select {{ |i|
  hf_keep.include?(i.layer.name) }}
model.active_view.zoom(hf_focus) unless hf_focus.empty?   # fit the isolated panel + pivot
model.active_view.zoom(0.9)                               # small margin around the assembly
hfpage = model.pages.add("Handle · Frame · Pivot"); hfpage.use_camera = true
model.layers.each {{ |l| l.visible = true }}      # restore for the default state
model.layers["Labels"].visible = false if model.layers["Labels"]

# ── "Steel · Pivot · Frame · Cage" scene — isolate the STRUCTURAL STEEL (Ø89 pivot post, hinge-panel
#    frame, drum cage + the far-wall/near-wall beams) by HIDING the HDPE skins, EPDM, Fan-B and the
#    drum shell, so the framing reads clearly for review. (Hide-specific, so Layer0 steel stays on.) ──
model.layers.each {{ |l| l.visible = true }}
["Panel skin", "Fan B", "Drum shell", "Labels", "Drum Revolve", "Walkways", "Bottom Apron", "Plywood"].each {{ |n|
  model.layers[n].visible = false if model.layers[n] }}
sc_eye = Geom::Point3d.new(2600, 3300, 2000)     # 3/4 from the interior / far-Yd side
sc_tgt = Geom::Point3d.new(-300, 1750, 1150)     # look at the far-wall / pivot region
model.active_view.camera = Sketchup::Camera.new(sc_eye, sc_tgt, Z_AXIS)
sc_focus = model.entities.grep(Sketchup::ComponentInstance).select {{ |i|
  ["Door Frame", "Pivot Axle", "Panel Swing"].include?(i.layer.name) }}
model.active_view.zoom(sc_focus) unless sc_focus.empty?
model.active_view.zoom(0.85)
scpage = model.pages.add("Steel · Pivot · Frame · Cage"); scpage.use_camera = true
model.layers.each {{ |l| l.visible = true }}      # restore for the default state
model.layers["Labels"].visible = false if model.layers["Labels"]
model.layers["Drum Revolve"].visible = false if model.layers["Drum Revolve"]

# ── "Drum revolve" scene — isolate the standalone drum + frame; click the drum
#    to ANIMATE it 90°/step through the revolving-door positions. Only the "Drum Revolve" tag
#    shows here; it is hidden in every other scene. ──
model.layers.each {{ |l| l.visible = false }}
model.layers["Drum Revolve"].visible = true if model.layers["Drum Revolve"]
dr_focus = model.entities.grep(Sketchup::ComponentInstance).select {{ |i| i.layer.name == "Drum Revolve" }}
unless dr_focus.empty?
  fb = Geom::BoundingBox.new
  dr_focus.each {{ |i| fb.add(i.bounds) }}
  fctr = fb.center
  dr_dir = Geom::Vector3d.new(0.6, -0.72, 0.45); dr_dir.normalize!
  dr_eye = fctr.offset(dr_dir, fb.diagonal * 1.6)
  model.active_view.camera = Sketchup::Camera.new(dr_eye, fctr, Z_AXIS)
  model.active_view.zoom(dr_focus)
  model.active_view.zoom(0.85)
end
drpage = model.pages.add("Drum revolve"); drpage.use_camera = true
model.layers.each {{ |l| l.visible = true }}
model.layers["Labels"].visible = false if model.layers["Labels"]
model.layers["Drum Revolve"].visible = false if model.layers["Drum Revolve"]  # its own scene only

# Labeled — Overview view + component callouts, listed LAST (project rule: every .skp gets a Labeled scene).
model.active_view.zoom_extents
model.active_view.zoom(0.62)
model.layers["Labels"].visible = true if model.layers["Labels"]
lpage = model.pages.add("Labeled"); lpage.use_camera = true
model.layers["Labels"].visible = false if model.layers["Labels"]

model.commit_operation

# Register the DC attributes with the Dynamic Components engine so the Interact tool
# drives the swing (skipped if the extension isn't loaded).
dc_ready = false
if defined?($dc_observers) && $dc_observers.respond_to?(:get_latest_class)
  cls = $dc_observers.get_latest_class
  if cls
    [dc_inst, doors_inst, revolve_inst].each {{ |di| cls.redraw_with_undo(di) rescue nil }}
    dc_ready = true
  end
end

{{ success: true, model: "Light Trap (dynamic swing)",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   dynamic_engine: dc_ready, swing_deg: {LOCK},
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Ruby for the TBS-001 Light Trap focus model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/lighttrap.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby straight to the running SketchUp")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "lighttrap.rb")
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
