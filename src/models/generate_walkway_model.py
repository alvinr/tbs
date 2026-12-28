#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_walkway_model.py — TBS-001 perimeter walkway + cantilever focus model
(models/walkway.skp).

A focused 3D model of the processing-tray perimeter walkway and how it is held
up, so the structure reads clearly apart from the decks that sit on top:

  • **Walkways** — the 4 removable grated sections (near, far, right, left +
    the near widened zone + the left drum-exit punch-out). These are the "gates"
    that lift off for tray access.
  • **Cantilevers** — the wall-cantilevered gusset brackets carrying the near &
    far decks, modeled with their EXTERIOR detail: a reinforcing plate on the
    outside wall face + 3× M12 through-bolts (hex heads outside), visible through
    the ghosted container.
  • **Right Cantilever** — the IBC-end right walkway support: a cantilever
    rectangle (2 long + 2 end 2×1×0.120 steel beams) on center arms off the IBC
    uprights + wall cleats + combined corner plates (rev12 — replaced the old
    ceiling-hung bearer/rod hangers). Single-sourced via right_walkway_cantilever().
  • **Processing Tray** — the SS basin the walkway surrounds (reuses the overview
    builder).
  • **Container** — a low-alpha ghost (floor, ceiling, both long walls) so the
    exterior braces + bolt-throughs show.

Scenes separate the gates (decks) from the cantilevers, plus the right cantilever.

Usage
-----
    python3 src/models/generate_walkway_model.py            # print Ruby
    python3 src/models/generate_walkway_model.py --save      # write .rb
    python3 src/models/generate_walkway_model.py --send      # push to SketchUp
"""

import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov
import tbs_draw as draw                          # shared drawing/material primitives
import tbs_constants as k                       # right-hanger constants ov doesn't re-export
from tbs_constants import FP_CORNER_SEAT_PLATE_W, FP_BR_PLATE_W, FP_BR_PLATE_ARM_DROP, FP_BR_PLATE_BOLT_DROP, FP_BR_CLEAT_UP_H, FP_RAIL_WEB, FP_RAIL_ZC_BOT, IBC_FOOT_PLATE_T, FLOOR_PLATE_T, IBC_FRAME_RHS, NEAR_GRATE_HOLES, RAIL_X_R, RWK_ARM_BOT, RWK_ARM_TOP, RWK_ARM_W, RWK_BEARER_W, RWK_BEARER_XS, RWK_BEARER_Z0, RWK_GRATE_SLOT_X, RWK_GRATE_SLOT_YDS, RWK_GRATE_Z, RWK_HL_POST, RWK_HL_TIP, RWK_HL_SCREW_D, RWK_HL_SCREW_L, RWK_J6_BOLT_ZS, RWK_J6_EP_H, RWK_NOTCH_FLOOR, RWK_UP_YDS, RWK_X_L, RWK_X_R, RWK_X_UP, WALKWAY_GRATE_T, WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_X, WALKWAY_MUSLIN_NOTCH_DY, WALKWAY_MUSLIN_NOTCH_L_X0, WALKWAY_MUSLIN_NOTCH_YD0, WALKWAY_NEAR_WIDE_W, WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, WALKWAY_RIGHT_X, WALKWAY_W

ruby_box = draw.ruby_box
ruby_cylinder = draw.ruby_cylinder
ruby_bolt = draw.ruby_bolt
ruby_tri = draw.ruby_tri
ruby_prism = draw.ruby_prism
ruby_cone_wire = draw.ruby_cone_wire
component = draw.component

# Spatial constants (single source of truth via tbs_constants, re-exported by ov)
C_WID, C_HGT, C_LEN, WALL_T = ov.C_WID, ov.C_HGT, ov.C_LEN, ov.WALL_T
WK_W, WK_H, GRATE_T = ov.WALKWAY_W, ov.WALKWAY_H, ov.WALKWAY_GRATE_T
WK_LEFT_X, WK_RIGHT_X = ov.WALKWAY_LEFT_X, ov.WALKWAY_RIGHT_X
WK_NEAR_WIDE_XL, WK_NEAR_WIDE_XR = ov.WALKWAY_NEAR_WIDE_X_L, ov.WALKWAY_NEAR_WIDE_X_R
WK_NEAR_WIDE_W = ov.WALKWAY_NEAR_WIDE_W
WK_LEFT_WIDE_W, WK_LEFT_WIDE_YL, WK_LEFT_WIDE_YR = (
    ov.WALKWAY_LEFT_WIDE_W, ov.WALKWAY_LEFT_WIDE_YD_L, ov.WALKWAY_LEFT_WIDE_YD_R)
BRK_T, BRK_H = ov.WALKWAY_BRACKET_T, ov.WALKWAY_BRACKET_H
PLATE_BUTT = k.WALKWAY_GRATE_WALL_GAP   # 10 — every grate wall-edge stands off the wall by the WIDEST wall plate
                                        # (widened bracket / FP combined corner plate) so it clears the plates: the
                                        # near/far decks keep full depth and shift inboard, the left/right decks trim
R_X, R_W = ov.WALKWAY_RIGHT_X, k.WALKWAY_RIGHT_W
# (rev12: the ceiling-hung bearer/hanger/ceiling-plate constants are retired —
#  the right walkway is now right_walkway_cantilever().)

# Exterior reinforcing plate (single-sourced in tbs_constants; also drawn by
# generate_walkway_diagram.py View C).
REINF_W = k.WALKWAY_REINF_W

C_STEEL, C_TRAY, C_SHELL = draw.C_STEEL, draw.C_TRAY, draw.C_SHELL
C_RUBBER = "#2E2E32"
C_WALKWAY, C_REMOVABLE, C_ALUM = draw.C_WALKWAY, draw.C_REMOVABLE, draw.C_ALUM
C_BOLT = "#505058"

# Left lift-out support — FLOOR-LEG CANTILEVER brackets (replaces the edge beam + wall seats).
LC_LEGX, LC_POST = k.LEFT_WK_CANT_LEG_X, k.LEFT_WK_CANT_POST
LC_FOOT, LC_FX0 = k.LEFT_WK_CANT_FOOT, k.LEFT_WK_CANT_FOOT_X0
LC_RIB, LC_RIB_TIP, LC_RIB_SNIPE = k.LEFT_WK_CANT_RIB, k.LEFT_WK_CANT_RIB_TIP_H, k.LEFT_WK_CANT_RIB_SNIPE
LC_FOOT_BOLT_DX, LC_FOOT_BOLT_DY = k.LEFT_WK_CANT_FOOT_BOLT_DX, k.LEFT_WK_CANT_FOOT_BOLT_DY
LC_ARM_Z0, LC_ARM_W, LC_ARM_WW = k.LEFT_WK_CANT_ARM_Z0, k.LEFT_WK_CANT_ARM_W, k.LEFT_WK_CANT_ARM_W_WIDE
LC_STD, LC_WIDE, LC_YDS = k.LEFT_WK_CANT_STD_REACH, k.LEFT_WK_CANT_WIDE_REACH, k.LEFT_WK_CANT_LEG_YDS

GRATE_Z = WK_H - GRATE_T          # 65 — grate underside / arm top

TAGS = ["Container", "Processing Tray", "Walkways", "Cantilevers",
        "Cantilever Types", "Right Cantilever", "Film Plane", "Film Plane Left", "IBC Frame", "Left Support", "Labels"]


def film_plane_beams(side="both"):
    """Film-plane corners — the REAL detailed mechanism reused verbatim from the dedicated model
    (fpm.corner()): web-vertical 3×1.5 U-channel rails (RIGHT = flanged wall-to-wall end-flanges; LEFT =
    drop-in stub + removable section + welded bridge for the transport swing) + skate/rollers + carriage
    plate + rail brake + green-Z/purple-X cross-slides + U-joint + 304 corner plate. ONE source with
    overview/water (fpm anchors with end-flanges, not the old IBC saddle). The BR corner's COMBINED corner
    plate is drawn separately (right_walkway_cantilever). `side` = 'right' (BR/TR — what the cantilever
    bolts to), 'left' (BL/TL — its own tag so the Right-Cantilever scene can drop it), or 'both'. Late
    import breaks the fpm→ov cycle; fpm.corner() emits ov.ruby_* at the shared absolute coords."""
    import generate_film_plane_mechanism_model as fpm
    out = []
    if side in ("both", "left"):
        out += [fpm.corner("BL", fpm.X_L, fpm.PZ0, fpm.PZ_HB_BOT, +1, "L"),
                fpm.corner("TL", fpm.X_L, fpm.PZ1, fpm.PZ_HB_TOP, +1, "L")]
    if side in ("both", "right"):
        out += [fpm.corner("BR", fpm.X_R, fpm.PZ0, fpm.PZ_HB_BOT, -1, "R"),
                fpm.corner("TR", fpm.X_R, fpm.PZ1, fpm.PZ_HB_TOP, -1, "R")]
    return '\n'.join(out)


# ── "Labeled" scene callouts (project rule: every .skp gets a Labeled scene) ──
# (instance name, text, leader Δx,Δy,Δz mm). Δy pulls toward the viewer (−Y).
WALKWAY_LABELS = [
    ("Processing Tray", "PROCESSING TRAY", 400, -700, 700),
]
# Point-anchored — the decks, cantilevers and supports are paired/perimeter
# parts whose bounds-centre lands in the empty middle, so anchor on a real member.
WALKWAY_POINT_LABELS = [
    (2400,  150, k.WALKWAY_H, "NEAR WALKWAY",                    0, -900,  550),
    ( 710,  150,  140, "NEAR LIFT-OUT\n(removable for transport)", -350, -800, 700),  # amber door-end band
    (2400, 2212, k.WALKWAY_H, "FAR WALKWAY",                   300,  500,  900),
    (4479, 1181, k.WALKWAY_H, "RIGHT WALKWAY",                 750, -200,  650),
    ( 320, 1181, k.WALKWAY_H, "LEFT WALKWAY\n(removable)",    -800, -300,  800),
    # rev12: the ceiling-hung right hangers are RETIRED — the right walkway is now a
    # cantilever rectangle (Z RWK_ARM_BOT–RWK_ARM_TOP). Anchor on the inner long beam, not the old ceiling.
    (k.RWK_X_L + k.RWK_BEARER_W / 2, 400, k.RWK_ARM_TOP, "RIGHT CANTILEVER\n(IBC-end support)", 700, -300,  700),
    (LC_LEGX, 1181, 100, "LEFT SUPPORT\n(floor-leg cantilevers)", -850, -200, 600),   # on a floor-leg post
]


def walkway_labels():
    """Ruby that adds an in-model text callout (with leader) for each major part on
    the 'Labels' tag — instance-anchored at bounds top-centre, plus point-anchored
    for paired/perimeter parts (decks, cantilevers, hangers, support)."""
    rows = []
    for name, text, dx, dy, dz in WALKWAY_LABELS:
        rows.append(draw.ruby_component_label(name, text, dx, dy, dz))
    near4 = k.WALKWAY_BRACKET_XS[3]                     # on the Near 4 cantilever arm's top
    for x, y, z, text, dx, dy, dz in WALKWAY_POINT_LABELS + [
            (near4, 30, k.WALKWAY_H - k.WALKWAY_GRATE_T, "NEAR/FAR CANTILEVERS", -300, -1000, 450),
            (WK_NEAR_WIDE_XL - k.WALKWAY_TRANSITION_PLATE_W / 4, (WK_W + WK_NEAR_WIDE_W) / 2, k.WALKWAY_H - k.WALKWAY_GRATE_T,
             f"TRANSITION PLATE ×2 ({k.WALKWAY_TRANSITION_PLATE_W}×{k.WALKWAY_ARM_REACH_WIDE - k.WALKWAY_WIDE_BRACKET_T}×{k.WALKWAY_TRANSITION_PLATE_T}mm)\\ngrate panels butt on it (X{WK_NEAR_WIDE_XL} / X{WK_NEAR_WIDE_XR})",
             -350, 600, 500)]:
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


# ── Ghost container (floor + ceiling + both long walls) ──────────────────────

def container_ghost():
    """Low-alpha floor + the FAR (film-plane) side wall only. The roof (ceiling) and the NEAR
    (pinhole) side wall are omitted so the model orbits freely without the view boxing in
    (2026-08-18); the far cantilever reinforcing plates + bolt-throughs still read against
    the far wall. End walls were already omitted."""
    return '\n'.join([
        ruby_box("Floor (ghost)", 0, 0, -WALL_T, C_LEN, C_WID, WALL_T,
                 color=C_SHELL, alpha=0.22),
        ruby_box("Side wall far (ghost)", 0, C_WID, 0, C_LEN, WALL_T, C_HGT,
                 color=C_SHELL, alpha=0.14),
    ])


# ── Walkway grated decks (the removable "gates") ─────────────────────────────

def far_deck_rect():
    """(x, yd, length, depth) of the FAR deck grate — shared by the 3D and the GRP cut plan."""
    near_x_l = WK_LEFT_X + WK_W
    return near_x_l, C_WID - PLATE_BUTT - WK_W, WK_RIGHT_X - near_x_l, WK_W


def near_removable_rect():
    """(x, yd, length, depth) of the near deck's door-end removable band."""
    near_x_l = WK_LEFT_X + WK_W
    liftout_x = ov.WALKWAY_NEAR_LIFTOUT_X_R
    return near_x_l, PLATE_BUTT, liftout_x - near_x_l, WK_W


def far_deck(alpha=None):
    """The FAR walkway deck grate (full depth, shifted inboard clear of the wall plates). SINGLE OWNER —
    the overview model calls this so the far deck can't drift from the walkway model."""
    x, y, l, d = far_deck_rect()
    return ruby_box("Walkway Far", x, y, GRATE_Z, l, d, GRATE_T, color=C_WALKWAY, alpha=alpha)


def near_removable_deck(alpha=None):
    """The door-end REMOVABLE band of the NEAR walkway (lifts out for transport, distinct color).
    SINGLE OWNER — the light-trap model draws it (ghosted) as door-end context."""
    x, y, l, d = near_removable_rect()
    return ruby_box("Walkway Near (door-end, removable)", x, y, GRATE_Z,
                    l, d, GRATE_T, color=C_REMOVABLE, alpha=alpha)


def walkway_decks():
    """The walkway deck grates that lift off for tray access — the 'gates': the near deck's removable door-end band
    + its two fixed panels, the far deck and the left lift-out. SINGLE OWNER — overview/construction's walkways()
    draws these same pieces (it adds the right grate + the supports)."""
    t = GRATE_T
    # Near deck — the walkway stays LEVEL (Z130); the door-end band of the left run (near_x_l to the left transition bracket) is a REMOVABLE
    # lift-out for transport (distinct color) — the panel/cage underside sweeps the near deck there, so it lifts out
    # with the left walkway rather than dropping the grate (#8). The rest is two fixed panels butted on the
    # transition brackets.
    parts = [near_removable_deck(),
             near_fixed_deck_grate("Walkway Near (fixed)", GRATE_Z, t, C_WALKWAY),
             far_deck(),
             # Left deck — removable lift-out (distinct color) as ONE continuous piece: drum-exit punch-out tab +
             # muslin-drop notch both integral (no butt-jointed add-on).
             left_liftout_grate("Walkway Left (removable)", GRATE_Z, t, C_REMOVABLE),
             grate_clips(False)]
    return '\n'.join(parts)


# ── Wall cantilever brackets, with the EXTERIOR brace + bolt-throughs ────────

def _cantilever_parts(nm, x, wall_yd, sign, reach, wide, transition=False, shared=False):
    """Geometry for ONE wall-cantilever bracket: interior mounting plate + arm +
    under-gusset, an EXTERIOR reinforcing plate, and the M12 through-bolts (hex
    heads outside). `wide` selects the widened EP/battery-zone spec.

    This is the FULL-FAB version. The overview's `walkway_brackets()`
    (generate_sketchup_model.py) intentionally simplifies it for the whole-system view —
    it omits the exterior reinforcing plates and the full-length through-bolts (modeling
    short interior studs instead). The difference is level-of-detail only, not the
    load-bearing dimensions; `lint.py --duplication` reports it as EXPECTED, not drift."""
    bt, vh = BRK_T, BRK_H                                   # standard 8mm / 180mm
    btw, vhw = k.WALKWAY_WIDE_BRACKET_T, k.WALKWAY_WIDE_BRACKET_H   # widened 10mm / 200mm
    plate_w = k.WALKWAY_BRACKET_PLATE_W_WIDE if wide else k.WALKWAY_BRACKET_PLATE_W   # interior mounting plate
    gusset_reach = k.WALKWAY_GUSSET_REACH
    # Bolt patterns (X offset, Z): standard 3 (triangular, ±WALKWAY_BRACKET_BOLT_DX — Sheet 2 View B);
    # widened 4 (rectangular, ±WALKWAY_BRACKET_BOLT_DX — Sheet 6 View B).
    _ubz = k.WALKWAY_BRACKET_UPPER_BOLT_Z   # 175 — upper bolt nut clears the grate deck by 25mm (SHARED std + widened)
    _dx  = k.WALKWAY_BRACKET_BOLT_DX
    bolt_pat_std  = [(0, _ubz), (-_dx, k.WALKWAY_BRACKET_BOLT_Z_LO), (_dx, k.WALKWAY_BRACKET_BOLT_Z_LO)]
    bolt_pat_wide = [(-_dx, k.WALKWAY_BRACKET_BOLT_Z_LO_WIDE), (_dx, k.WALKWAY_BRACKET_BOLT_Z_LO_WIDE), (-_dx, _ubz), (_dx, _ubz)]

    b   = btw if wide else bt                       # plate/gusset thickness
    v   = vhw if wide else vh                        # vertical leg height
    # ARM = a steel TUBE (redesigned to IBC/OSHA — was an 8mm×10mm plate edge that yielded at ~25 lbf):
    # std 2×1×0.120 (50.8 wide), widened 3×1×0.120 (76.2 wide), both 25.4 deep (spray-bar-capped),
    # underside Z89.6.  Sized by walkway_load.py (300 lbf tip: SF 2.10 std / 1.83 widened).
    arm_w = k.WALKWAY_BRACKET_ARM_W_WIDE if wide else k.WALKWAY_BRACKET_ARM_W   # 76.2 / 50.8 (X)
    arm_d = k.WALKWAY_BRACKET_ARM_H                 # 25.4 (Z depth)
    arm_bot = k.WALKWAY_BRACKET_ARM_Z0             # 89.6 (grate bottom − arm depth)
    if transition:                                   # set down so plate top = the other arms' tops (deck level)
        arm_bot -= k.WALKWAY_TRANSITION_PLATE_T
    rch = k.WALKWAY_ARM_REACH_WIDE if wide else reach   # arm reach from the wall face (tip = the grate inner edge)
    bolt_pat = bolt_pat_wide if wide else bolt_pat_std
    flush = shared and k.behind_folded_door(x)          # the catalog's lone brackets show the hex-head form
    reinf_t, rh = k.walkway_reinf_size(x, sign > 0) if shared else (k.WALKWAY_REINF_T_WIDE if wide else k.WALKWAY_REINF_T, k.WALKWAY_REINF_H)
    shank_len = WALL_T + reinf_t + b

    parts = []
    # interior mounting plate, flat on the wall inner face
    y_plate = wall_yd if sign > 0 else wall_yd - b
    parts.append(ruby_box(f"{nm} plate", x - plate_w / 2, y_plate, 0,
                          plate_w, b, v, color=C_STEEL))
    # horizontal cantilever arm at grate level (deck rests on it) — its back end
    # butts the plate's container-facing face so the arm→plate joint draws an edge
    y_arm = (wall_yd + b) if sign > 0 else (wall_yd - rch)   # plate front .. outboard
    parts.append(ruby_box(f"{nm} arm", x - arm_w / 2, y_arm, arm_bot,
                          arm_w, rch - b, arm_d, color=C_STEEL))
    if transition:   # the two grate ends butt on this flat bar, welded centered on the arm top
        pw = k.WALKWAY_TRANSITION_PLATE_W
        parts.append(ruby_box(f"{nm} transition plate", x - pw / 2, y_arm, arm_bot + arm_d,
                              pw, rch - b, k.WALKWAY_TRANSITION_PLATE_T, color=C_STEEL))
    # gusset triangle bracing the arm from below — same X as the arm (directly under
    # it, push −b), and its back edge butts the plate's container-facing face so the
    # gusset→plate joint reads as a clean edge (not passing through the plate)
    # xg is sign-aware so the gusset lands CENTERED under the arm on BOTH walls: ruby_tri pushpulls along
    # the (winding-dependent) face normal, which flips near↔far, so a fixed xg would offset the far gusset
    # by one plate thickness. x − sign·b/2 cancels that → gusset spans [x−b/2, x+b/2] both sides (2026-08-18).
    xg = x - sign * b / 2
    y_back = wall_yd + sign * b           # plate's container-facing face
    y_far = wall_yd + sign * gusset_reach
    parts.append(ruby_tri(f"{nm} gusset",
                          (xg, y_back, 0), (xg, y_back, arm_bot),
                          (xg, y_far, arm_bot), -b, color=C_STEEL))
    # EXTERIOR reinforcing plate on the outside wall face
    reinf_y0 = (-WALL_T - reinf_t) if sign > 0 else (C_WID + WALL_T)
    span = k.walkway_reinf_span(x) if shared else (x - REINF_W / 2, x + REINF_W / 2)
    if span:
        parts.append(ruby_box(f"{nm} ext reinf plate", span[0], reinf_y0,
                              k.WALKWAY_REINF_Z0, span[1] - span[0], reinf_t, rh, color=C_STEEL))
    # M12 through-bolts (3× std / 4× widened) — hex head (exterior) + hex nut (interior)
    for dx, bz in bolt_pat:
        bx = x + dx
        shank_y0 = (-WALL_T - reinf_t) if sign > 0 else (wall_yd - b)
        parts.append(ruby_bolt(f"{nm} bolt M12", bx, shank_y0, bz, shank_len, radius=6,       # hex head OUTSIDE on both walls
                               axis="y", color=C_BOLT, head="base" if sign > 0 else "far", nut="far" if sign > 0 else "base",
                               spec=draw.wall_bolt_spec(flush), **draw.wall_bolt(flush, k.walkway_head_shims(reinf_t))))
    return parts


def cantilevers(which="both"):
    """Near + far wall-cantilevered gusset brackets IN SITU, each shown with its
    full through-wall detail through the ghosted side walls. STANDARD brackets are
    8mm plate / 200mm leg (WALKWAY_BRACKET_H) / 310mm arm (WALKWAY_ARM_REACH) with 3× M12 (triangular); the five WIDENED
    brackets in the near EP/battery zone (X WALKWAY_NEAR_WIDE_X_L–X_R) are 10mm plate / 200mm leg /
    510mm arm (WALKWAY_ARM_REACH_WIDE) with 4× M12 (rectangular, matching walkway Sheet 6). `which` = "both"
    (default) / "near" / "far" — this is the SINGLE bracket builder (the overview's
    `walkway_brackets()` delegates here so the two can't diverge)."""
    stations = k.WALKWAY_BRACKET_XS

    # (label, wall Yd, inward sign, arm reach under that side's grate)
    sides = [("Near", 0, +1, k.WALKWAY_ARM_REACH),
             ("Far", C_WID, -1, k.WALKWAY_ARM_REACH)]
    if which == "near":
        sides = [sides[0]]
    elif which == "far":
        sides = [sides[1]]

    parts = []
    for label, wall_yd, sign, reach in sides:
        for i, x in enumerate(stations, 1):
            wide = (label == "Near" and WK_NEAR_WIDE_XL <= x <= WK_NEAR_WIDE_XR)
            trans = label == "Near" and x in (WK_NEAR_WIDE_XL, WK_NEAR_WIDE_XR)
            nm = f"Cantilever {label} {i}" + (" (transition)" if trans else " (widened)" if wide else "")
            parts += _cantilever_parts(nm, x, wall_yd, sign, reach, wide, trans, shared=True)
    return '\n'.join(parts)


# Near-wall X positions for the isolated type-catalog ("Cantilevers" scene), ordered
# left→right: floor-leg cantilever SHORT (to X580), floor-leg LONG (to X880, punch-out),
# standard wall cantilever, widened wall cantilever.
CT_SEAT_X, CT_SEAT_LONG_X, CT_STD_X, CT_WIDE_X = 2000, 3000, 4000, 5000
# rev12 right-walkway cantilever-rectangle support brackets (added to the catalog):
CT_RWK_CLEAT_X, CT_RWK_PLATE_X, CT_RWK_ARM_X = 6000, 7000, 8000


def cj_back_outline(x, z, thk, h):
    """The CJ rear backing plate's (x, z) section: its bottom edge on the post side is chamfered over the W1 weld on the rail."""
    c = k.CJ_BACK_CHAMFER
    return [(x + c, z), (x + thk, z), (x + thk, z + h), (x, z + h), (x, z + c)]


def _rwk_arm_type_parts(x0):
    """ONE right-walkway CENTER CANTILEVER ARM for the catalog, mirroring the CURRENT design
    (ibc_cantilever_arms): an IBC-upright stub + a SOLID 2×1 flat-bar arm cantilevering off it
    (toward -X) + the CJ BEARING-TYPE connection — a welded END-PLATE + a REAR backing plate +
    2× M12 through-bolts, both above the arm. (Was an old 40×40 SHS arm + single-bolt clamp.)"""
    armb, armt, aw, ah = ov.RWK_ARM_BOT, ov.RWK_ARM_TOP, ov.RWK_ARM_W, ov.RWK_AH   # 89.6, 115, 50.8, 25.4
    s = ov.IBC_FRAME_RHS                                            # 50.8 upright RHS
    reach = ov.RWK_X_UP - ov.RWK_X_L                               # 325 — upright front → inner long beam
    ep_t, ep_w, ep_h = k.IBC_CJ_PLATE_T, k.IBC_CJ_PLATE_W, ov.RWK_J6_EP_H                        # end-plate thickness / Yd width / Z height (155)
    ac_z = (armb + armt) / 2.0
    ep_bz = ac_z - 65.0                                            # end-plate bottom Z37 (mirrors the real builder)
    bp_bz = ov.FLOOR_PLATE_T + ov.IBC_FOOT_PLATE_T + ov.IBC_FRAME_RHS   # rear backing-plate bottom (butts the bottom rail, now raised onto the floor-anchor sub-plate)
    bp_h = (ep_bz + ep_h) - bp_bz
    ac_y = aw / 2.0                                                # arm centre in Yd
    parts = [
        draw.ruby_box("Type RWk IBC upright (50x50 RHS)", x0, 0, 0, s, s, armt + 220, color=draw.C_STEEL),
        draw.ruby_box("Type RWk cantilever arm (solid 2x1 flat bar)", x0 - reach, 0, armb, reach - ep_t, aw, ah, color=draw.C_STEEL),
        draw.ruby_box("Type RWk CJ end-plate (welded to arm)", x0 - ep_t, ac_y - ep_w / 2, ep_bz, ep_t, ep_w, ep_h, color=draw.C_STEEL),
        draw.ruby_prism("Type RWk CJ backing plate (rear)", cj_back_outline(x0 + s, bp_bz, ep_t, bp_h), ac_y - k.IBC_CJ_BACK_W / 2, k.IBC_CJ_BACK_W, color=draw.C_STEEL, axis="y"),
    ]
    for bz in ov.RWK_J6_BOLT_ZS:                                    # 2× M12, both above the arm (bearing-type)
        parts.append(draw.ruby_bolt("Type RWk CJ bolt M12", x0 - ep_t, ac_y, bz, s + 2 * ep_t,
                                  radius=6, axis="x", color="#3A3A42", head="base", nut="far",
                                  spec="91280A737", washers=(1, 1), **draw.M12_NUT_KIT))
    return parts


def _floor_leg_rib(name, post_x, yd, z):
    """The rib between a floor leg's foot (top at z) and its post (door-side face at post_x), centered on yd."""
    L, h, t = LC_RIB
    pts = [(post_x - LC_RIB_SNIPE, z), (post_x - L, z), (post_x - L, z + LC_RIB_TIP), (post_x, z + h), (post_x, z + LC_RIB_SNIPE)]
    return ruby_prism(name, pts, yd - t / 2, t, color=C_STEEL, axis="y")


def _floor_cant_type_parts(x0, reach, suffix, target_x, arm_w):
    """ONE LEFT-walkway FLOOR-LEG CANTILEVER bracket for the type-catalog — foot plate +
    50x50 post to the grate bottom + arm at Z89.6-115 reaching `reach` mm in — isolated at
    catalog X station `x0`, near wall. Built twice: the STANDARD reach (arm to the grate
    inner edge, X580, 2×1 arm) and the EXTENDED reach (X880, the 3 drum-exit punch-out
    brackets, 4×1 arm — IBC/OSHA). `arm_w` is the arm's Yd width per type."""
    foot_l, foot_w, foot_t = LC_FOOT
    pt = FLOOR_PLATE_T
    az0, az1 = LC_ARM_Z0, GRATE_Z
    return [
        ruby_box(f"Type FloorCant {suffix} sub-plate", x0 - foot_l / 2 - 10, -foot_w / 2 - 20, 0,
                 foot_l + 20, foot_w + 40, pt, color=C_STEEL),
        ruby_box(f"Type FloorCant {suffix} foot plate", x0 - foot_l / 2, -foot_w / 2, pt,
                 foot_l, foot_w, foot_t, color=C_STEEL),
        ruby_box(f"Type FloorCant {suffix} post (2x2x0.120 SHS)", x0 - LC_POST / 2, -LC_POST / 2, pt + foot_t,
                 LC_POST, LC_POST, az1 - (pt + foot_t), color=C_STEEL),      # on the foot, on the sub-plate — post cut shorter by pt
        _floor_leg_rib(f"Type FloorCant {suffix} rib", x0 - LC_POST / 2, 0, pt + foot_t),
        ruby_box(f"Type FloorCant {suffix} arm (to X{target_x})", x0 + LC_POST / 2, -arm_w / 2, az0,
                 reach, arm_w, az1 - az0, color=C_STEEL),
    ]


def cantilever_types():
    """ONE of each unique walkway-support bracket, isolated side-by-side for the
    "Cantilevers" scene:
      • FLOOR-LEG CANTILEVER, two reaches — the LEFT removable walkway's support (a 50x50
        post on bare floor + arm): the STANDARD reach to the grate inner edge (X580) and
        the EXTENDED reach (X880) on the 3 drum-exit punch-out brackets;
      • STANDARD wall cantilever — 8mm/150/300, 3× M12 (typical near/far deck bracket);
      • WIDENED  wall cantilever — 10mm/200/500, 4× M12 (the four EP/battery-zone brackets);
      • the rev12 RIGHT-WALKWAY cantilever-rectangle supports — WALL CLEAT (left corners),
        COMBINED CORNER PLATE (right corners, shared with the BR film rail), and the
        CENTER CANTILEVER ARM off the IBC corridor uprights."""
    arm_x0 = LC_LEGX + LC_POST / 2                  # 165 — arm starts at the post inner face
    parts = []
    parts += _floor_cant_type_parts(CT_SEAT_X, LC_STD - arm_x0, "short", int(LC_STD), LC_ARM_W)
    parts += _floor_cant_type_parts(CT_SEAT_LONG_X, LC_WIDE - arm_x0, "long", int(LC_WIDE), LC_ARM_WW)
    parts += _cantilever_parts("Type Standard", CT_STD_X, 0, +1, k.WALKWAY_ARM_REACH, False)
    parts += _cantilever_parts("Type Widened", CT_WIDE_X, 0, +1, k.WALKWAY_ARM_REACH_WIDE, True)
    # rev12 right-walkway support brackets (reuse the single-sourced overview builders):
    parts += _rwk_wall_cleat("Type RWk Cleat", CT_RWK_CLEAT_X, 0, 1)
    parts += fp_combined_corner_plate(0, 1, cx=CT_RWK_PLATE_X)
    parts += _rwk_arm_type_parts(CT_RWK_ARM_X)
    return '\n'.join(parts)


def cantilever_type_labels():
    """Ruby: a callout naming each unique bracket type, on the 'Cantilever Types'
    tag so they show only in the 'Cantilevers' scene."""
    labels = [  # left→right: floor-leg short, floor-leg long, standard, widened
        (CT_SEAT_X, 0, GRATE_Z,
         f"FLOOR-LEG CANTILEVER — standard reach\n2x2 post on the floor plate + 2x1 arm to the\ngrate inner edge (X={int(LC_STD)})",
         -200, -300, 800),
        (CT_SEAT_LONG_X, 0, GRATE_Z,
         f"FLOOR-LEG CANTILEVER — extended reach\n3 of the 5 brackets reach to X={int(LC_WIDE)} on a\n4x1 arm (drum-exit punch-out; IBC/OSHA SF 1.99)",
         -200, -300, 800),
        (CT_STD_X, 0, BRK_H,
         "STANDARD CANTILEVER\n8mm plate / 200 leg / 2x1 tube arm\n3x M12 (triangular)",
         0, -300, 720),
        (CT_WIDE_X, 0, k.WALKWAY_WIDE_BRACKET_H,
         "WIDENED CANTILEVER (EP / battery zone)\n10mm plate / 200 leg / 3x1 tube arm\n4x M12 (rectangular)",
         200, -300, 850),
        (CT_RWK_CLEAT_X, 0, ov.RWK_ARM_TOP,
         "RIGHT WALKWAY — WALL CLEAT (left corners)\nback-plate + ext plate + shelf,\nthe long beam lands on it; M12 through-bolts",
         -150, -300, 800),
        (CT_RWK_PLATE_X, 0, k.FP_RAIL_ZC_BOT,
         f"RIGHT WALKWAY — COMBINED CORNER PLATE (right corners)\ninterior + exterior plate, carries the walkway right beam (Z{RWK_ARM_BOT:g} seat)\n+ the BR film rail (web-vertical: Z232 seat / Z{FP_RAIL_ZC_BOT:g} bolt); 4x M12",
         0, -300, 850),
        (CT_RWK_ARM_X, 0, ov.RWK_ARM_TOP,
         "RIGHT WALKWAY — CENTER CANTILEVER ARM\nsolid 2x1 flat bar off an IBC corridor upright\n(half-lapped at the long beams); CJ end-plate, 2x M12",
         150, -300, 820),
    ]
    rows = []
    for x, y, z, text, dx, dy, dz in labels:
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Cantilever Types"] rescue nil')
    return '\n'.join(rows)


# ── Right walkway: cantilever rectangle (rev12) ──────────────────────────────
# The ceiling-hung right_hangers() support is retired; the right walkway is now a
# self-supporting cantilever rectangle built by right_walkway_cantilever()
# (single-sourced in the overview), assembled as the "Right Cantilever" component
# in generate_ruby() below.


# ── Left walkway: removable lift-out support (floor-leg cantilever brackets) ────

def end_seats(side):
    """The two tube seats (near + far) under the near/far deck ends on one side, 'left' or 'right' (walkway_end_seats)."""
    return [ruby_box(f"Deck end seat ({key})", x, y, k.WALKWAY_BRACKET_ARM_Z0, k.WALKWAY_END_SEAT_W, k.WALKWAY_END_SEAT_L, k.WALKWAY_BRACKET_ARM_H, color=C_STEEL)
            for key, x, y in k.walkway_end_seats() if key.endswith(side)]


def left_floor_cantilevers(part="all"):
    """The left walkway's removable lift-out support: a row of FLOOR-LEG CANTILEVER
    brackets bolted to the floor plate OUTSIDE the tray (X<170). Each = foot plate + 50x50
    post (to the grate bottom) + an arm (Z75-115, 40mm deep, ABOVE the floor-level
    spray bar) reaching IN to carry the grate inner edge (X=580). Brackets on the
    drum-exit punch-out (Yd 800-1560) get EXTENDED arms (to X=880) so the widened
    section is supported, not cantilevered. Zero tray contact. Returns a list of ruby
    parts — SHARED by left_support() and the overview so the two never diverge.

    `part`: 'plate' = only the floor-anchor SUB-PLATE (the foundation, laid first);
    'legs' = only the 5 cantilever brackets (foot/post/arm/bolts); 'all' (default) = both.
    The construction model splits these onto different build steps (plate in Phase 1,
    brackets in Phase 3)."""
    foot_l, foot_w, foot_t = LC_FOOT
    pt = FLOOR_PLATE_T                          # floor-anchor sub-plate (strongback) thickness
    az0, az1 = LC_ARM_Z0, GRATE_Z              # 75 .. 115 (grate bottom)
    arm_x0 = LC_LEGX + LC_POST / 2             # 165 — arm starts at the post inner face
    parts = []
    if part in ("all", "plate"):
        # ONE continuous floor-anchor SUB-PLATE under all 5 legs, on the floor (Z0→pt): it runs from the
        # cargo-door sill (X0, guaranteed bottom-end-rail steel) and BUTTS the processing-tray near edge
        # (X=PROC_TRAY_X_L) — it cannot pass under the tray. The legs bolt into it (WF4b); it self-taps into
        # a floor cross-member assumed under its door side (WF4a, FLOOR_PLATE_MEMBER_X).
        # ... and runs on to the far wall so the pivot post's floor plate bolts into it too.
        _y0, _y1 = k.LEFT_SUBPLATE_YD0, k.LEFT_SUBPLATE_YD1
        parts.append(ruby_box("Left floor-anchor sub-plate", 0, _y0, 0, k.PROC_TRAY_X_L, _y1 - _y0, pt, color=C_STEEL))
        ply = k.CONTAINER_FLOOR_PLY_T
        parts += [ruby_bolt("Left floor-anchor sub-plate screw", k.FLOOR_PLATE_MEMBER_X, y, -ply, ply + pt, radius=3, axis="z", color=C_BOLT,
                            head="far", nut=None, spec="90822A536") for y in k.LEFT_SUBPLATE_SCREW_YDS]
    if part == "plate":
        return parts
    for i, y in enumerate(LC_YDS, 1):
        wide = WK_LEFT_WIDE_YL <= y <= WK_LEFT_WIDE_YR
        reach = LC_WIDE if wide else LC_STD     # 880 (punch-out) / 580 (standard) tip X
        aw = LC_ARM_WW if wide else LC_ARM_W    # 101.6 (4×1, IBC/OSHA) / 50.8 (2×1) arm width in Yd
        parts.append(ruby_box(f"Left cantilever {i} foot plate", LC_FX0, y - foot_w / 2, pt,
                              foot_l, foot_w, foot_t, color=C_STEEL))        # foot ON the sub-plate
        parts.append(ruby_box(f"Left cantilever {i} post (2x2x0.120 SHS)",
                              LC_LEGX - LC_POST / 2, y - LC_POST / 2, pt + foot_t,   # on the foot, on the sub-plate — post cut shorter by pt
                              LC_POST, LC_POST, az1 - (pt + foot_t), color=C_STEEL))
        parts.append(_floor_leg_rib(f"Left cantilever {i} rib", LC_LEGX - LC_POST / 2, y, pt + foot_t))
        parts.append(ruby_box(f"Left cantilever {i} arm (to X{int(reach)})", arm_x0,
                              y - aw / 2, az0, reach - arm_x0, aw, az1 - az0, color=C_STEEL))
        # WF4b — foot → sub-plate tapped-boss bolts (M12), in the INBOARD outrigger clear of the post.
        for dx in LC_FOOT_BOLT_DX:
            for dy in (-LC_FOOT_BOLT_DY, LC_FOOT_BOLT_DY):
                parts.append(ruby_bolt(f"Left cantilever {i} foot→plate bolt",
                                       LC_FX0 + dx, y + dy, pt, foot_t, radius=4,
                                       axis="z", color=C_BOLT, head="far", nut=None,
                                       spec="91280A716", washer_spec="91202A246", washers=(1, 0)))   # split lock under the head, into the tapped sub-plate
    parts += end_seats("left")
    return parts


def left_support():
    """The LEFT walkway is a removable lift-out, carried by a row of FLOOR-LEG
    CANTILEVER brackets (see left_floor_cantilevers) — bolted to the floor plate outside the
    tray, arms reaching in over the floor-level spray bar to the grate inner edge (and
    extended to X=880 on the drum-exit punch-out). Replaces the former edge-beam-on-
    wall-seats: the +50 walkway raise lifted the grate clear of the spray bar, so a
    floor-rooted arm can pass over the open tray. Zero tray contact; brackets + grate
    lift out for transport (before the panel + drum swing inboard — see lighttrap.skp)."""
    return '\n'.join(left_floor_cantilevers())


# ── Assemble the Ruby script ─────────────────────────────────────────────────

def _yd_split(y0, y1, cuts):
    """Sub-intervals of [y0,y1] with each (cy0,cw) in `cuts` removed (used to segment a long
    beam around arm half-laps and pipe notches)."""
    segs, ys = [], y0
    for cy0, cw in sorted(cuts):
        if cy0 > ys:
            segs.append((ys, cy0))
        ys = max(ys, cy0 + cw)
    if ys < y1:
        segs.append((ys, y1))
    return segs


def _rwk_xbeam(name, yd, x0, x1):
    """Arm = SOLID 2×1 flat bar, half-lapped at each long beam it crosses. The notch is REBALANCED to
    the moment: DEEP at the tip (low moment → arm keeps 5.4, RWK_HL_TIP) and SHALLOW at the post end
    (high moment → arm keeps 16, RWK_HL_POST → the OUTER beam takes the deep notch). Built as solid
    X-segments, each a box from the bar bottom up to its local top (RWK_ARM_TOP, or the split at a crossing)."""
    def _split_at(bx):
        return RWK_HL_TIP if bx <= RWK_X_L + 1 else RWK_HL_POST
    crossings = sorted((bx, bx + RWK_BEARER_W, _split_at(bx))
                       for bx in RWK_BEARER_XS if x0 - 1 < bx < x1)
    out, cursor = [], x0
    for cx0, cx1, split in crossings:
        if cx0 > cursor:
            out.append(ruby_box(f"{name} full", cursor, yd, RWK_ARM_BOT, cx0 - cursor, RWK_ARM_W, RWK_ARM_TOP - RWK_ARM_BOT, color=C_STEEL))
        out.append(ruby_box(f"{name} notch", cx0, yd, RWK_ARM_BOT, cx1 - cx0, RWK_ARM_W, split - RWK_ARM_BOT, color=C_STEEL))
        cursor = cx1
    if cursor < x1:
        out.append(ruby_box(f"{name} full", cursor, yd, RWK_ARM_BOT, x1 - cursor, RWK_ARM_W, RWK_ARM_TOP - RWK_ARM_BOT, color=C_STEEL))
    return out


def _rwk_long_beam(x, cross_ranges, notches=(), y0=0, y1=C_WID, split=None):
    """Yd long beam half-lapped at the arms it crosses (cross_ranges = (yd0, w)): continuous UPPER
    part (split..TOP) + LOWER part cut away at each crossing.  `split` = the half-lap line (Z of the
    kept upper part's bottom): RWK_HL_TIP for the inner beam (keeps 20), RWK_HL_POST for the outer beam
    (keeps 9.4 — the arm takes the thick side at the post end).  `notches` = (yd0, w) OPEN-TOP pipe slots
    (outer beam only): the UPPER web is cut away and the lower web dropped to RWK_NOTCH_FLOOR so a flush
    ribbon pipe crosses through the top.  `y0..y1` restricts the run to a Yd sub-range (the cranked inner
    beam's straight portions either side of the muslin-rod jog)."""
    if split is None:
        split = RWK_HL_TIP
    out = []
    # UPPER part (split..TOP): full Yd, minus the pipe notches (an open-top notch removes the upper web)
    for s0, s1 in _yd_split(y0, y1, list(notches)):
        out.append(ruby_box(f"RWk Long beam X{int(x)} upper", x, s0, split, RWK_BEARER_W, s1 - s0, RWK_ARM_TOP - split, color=C_STEEL))
    # LOWER part (BEARER_Z0..split): removed at arm half-laps AND at notches (a reduced-height web fills the notch below)
    for s0, s1 in _yd_split(y0, y1, list(cross_ranges) + list(notches)):
        out.append(ruby_box(f"RWk Long beam X{int(x)} lower", x, s0, RWK_BEARER_Z0, RWK_BEARER_W, s1 - s0, split - RWK_BEARER_Z0, color=C_STEEL))
    # at each notch: the surviving Z80-NOTCH_FLOOR bottom web (skip where an arm half-lap already removed it)
    for n0, nw in notches:
        for s0, s1 in _yd_split(n0, n0 + nw, list(cross_ranges)):
            out.append(ruby_box(f"RWk Long beam X{int(x)} notch web", x, s0, RWK_BEARER_Z0, RWK_BEARER_W, s1 - s0, RWK_NOTCH_FLOOR - RWK_BEARER_Z0, color=C_STEEL))
    return out


def _rwk_inner_beam_cranked(x, cross_ranges, y_inset=0):
    """The inner right-walkway long beam, CRANKED outboard by RWK_CRANK_DX over the muslin-drop notch
    (Yd RWK_CRANK_N0..N1) with angled ramps, so the rigid muslin rod drops straight down at the tray
    edge (X=x) clear of the beam. Five tube pieces MITERED AND WELDED at the 4 bends (WW10; tbs_constants
    rwk_crank_corners): the near run (carries the arm half-laps) + ramp-out + jog + ramp-in + far run, each
    full tube width with RWK_CRANK_MITER_DEG end cuts. The crank zone has no arms/pipe-notches."""
    w, z0, h = RWK_BEARER_W, RWK_BEARER_Z0, RWK_ARM_TOP - RWK_BEARER_Z0
    (l0, r0), (l1, r1), (l2, r2), (l3, r3) = k.rwk_crank_corners(x)   # true miters: full-width ramps (WW10 butt welds)
    y_a, y_b = min(l0[1], r0[1]), max(l3[1], r3[1])
    out = []
    out += _rwk_long_beam(x, cross_ranges, y0=y_inset, y1=y_a)                    # near run (arms) — butts the near plate
    out.append(ruby_prism("RWk Long beam inner near-run miter", [(x, y_a), (x + w, y_a), (x, l0[1])] if r0[1] < l0[1]
                          else [(x, y_a), (x + w, y_a), (x + w, r0[1])], z0, h, color=C_STEEL))
    out.append(ruby_prism("RWk Long beam inner ramp-out", [l0, r0, r1, l1], z0, h, color=C_STEEL))
    out.append(ruby_prism("RWk Long beam inner jog", [l1, r1, r2, l2], z0, h, color=C_STEEL))   # clear of the notch
    out.append(ruby_prism("RWk Long beam inner ramp-in", [l2, r2, r3, l3], z0, h, color=C_STEEL))
    out.append(ruby_prism("RWk Long beam inner far-run miter", [(x, l3[1]), (x + w, y_b), (x, y_b)] if l3[1] < r3[1]
                          else [(x, y_b), (x + w, r3[1]), (x + w, y_b)], z0, h, color=C_STEEL))
    out += _rwk_long_beam(x, cross_ranges, y0=y_b, y1=C_WID - y_inset)            # far run — butts the far plate
    return out


def _rwk_wall_cleat(tag, x, wall_yd, din):
    """Plate 2 — the tray-facing walkway long-beam bracket. The beam RESTS on a horizontal SHELF and is
    locked down by an M6 screw tapped into it (WF7); the plate is through-bolted to the wall by 2 HORIZONTAL bolts placed
    CLEAR of the beam (one below the shelf, one above the beam) so the wall anchors don't foul the beam
    edge (2026-08-18). Interior + exterior plate sandwich the wall."""
    bt, st = k.WALKWAY_BRACKET_T, k.RWK_SHELF_T              # back/ext plate · shelf thickness
    shelf_top = RWK_ARM_BOT                                  # beam bottom = shelf top (89.6)
    bolt_lo = shelf_top - st - 30                            # 30mm below the shelf underside
    bolt_hi = k.WALKWAY_BRACKET_UPPER_BOLT_Z                  # 175 — M12 nut clears the grate deck by WALKWAY_BOLT_GRATE_CLEAR (as the cantilever brackets); well above the beam top (Z115)
    pz0, pz1 = bolt_lo - 18, bolt_hi + 18                    # plate spans both bolts + ≥1.5·D edge margin
    piy = wall_yd if din > 0 else wall_yd - bt
    poy = -WALL_T - bt if din > 0 else C_WID + WALL_T
    shelf_y = wall_yd if din > 0 else wall_yd - 55
    x0, w = x + k.RWK_CLEAT_X[0] - k.RWK_CLEAT_CX, k.RWK_CLEAT_X[1] - k.RWK_CLEAT_X[0]
    out = [
        ruby_box(f"RWk wall cleat plate ({tag})", x0, piy, pz0, w, bt, pz1 - pz0, color=C_STEEL),
        ruby_box(f"RWk wall cleat ext plate ({tag})", x - k.RWK_CLEAT_EXT_W / 2, poy, pz0, k.RWK_CLEAT_EXT_W, bt, pz1 - pz0, color=C_STEEL),
        ruby_box(f"RWk wall cleat shelf ({tag})", x0, shelf_y, shelf_top - st, w, 55, st, color=C_STEEL),
    ]
    blo, bhi = min(piy, poy), max(piy, poy) + bt
    wall_bz = (bolt_lo, bolt_hi)                             # 2 HORIZONTAL M12 wall bolts (WF3), both CLEAR of the beam
    assert len(wall_bz) == k.RWK_CLEAT_WALL_BOLTS
    for bz in wall_bz:
        out.append(ruby_bolt(f"RWk wall bolt ({tag}) Z{int(bz)}", x, blo, bz, bhi - blo, radius=6, axis="y", color=C_STEEL,
                             head="base" if din > 0 else "far", nut="far" if din > 0 else "base",          # hex head OUTSIDE on both walls
                             spec="91280A734", washers=(3, 1), **draw.M12_NUT_KIT))
    # WF7: M6×40 hex DOWN through the beam into the tapped shelf, locking the beam on it.
    out.append(ruby_bolt(f"RWk beam lock screw M6 ({tag})", x, wall_yd + din * k.RWK_LOCK_YD_CLEAT, RWK_ARM_TOP - k.RWK_LOCK_TOP_L,
                         k.RWK_LOCK_TOP_L, radius=3, axis="z", color="#3A3A42", head="far", nut=None, spec="91280A342"))
    return out


def fp_combined_corner_plate(wall_yd, din, cx=None):
    """ONE plate at the near/far-RIGHT corner securing BOTH the bottom film rail (BR) and the
    walkway's right beam — through-bolted to the wall (interior + exterior plate). Spans Z58..313:
    the right beam lands on it at Z RWK_ARM_BOT–RWK_ARM_TOP (89.6–115); the BR rail is the web-vertical U-channel (web-centre
    FP_RAIL_ZC_BOT=270, box 232-308) — its bottom seats at Z232 and a wall bolt passes through it at
    the web centre (Z270). 150mm wide. `cx` overrides the X station (walkway bracket-type catalog)."""
    pw = FP_CORNER_SEAT_PLATE_W                                   # 150 plate
    rail_c = FP_RAIL_ZC_BOT                                 # 270 — BR rail web-centre (single-sourced)
    rail_bot = rail_c - FP_RAIL_WEB / 2                     # 232 — rail box bottom (seat sits just under it)
    rail_top = rail_c + FP_RAIL_WEB / 2                     # 308 — rail box top (plate backs the end flange)
    if cx is None:
        cx = RAIL_X_R                                      # 4649 (real BR corner)
    tag = "near" if wall_yd == 0 else "far"
    pt = k.WALKWAY_WIDE_BRACKET_T                         # interior + exterior plate thickness
    piy = wall_yd if din > 0 else wall_yd - pt
    poy = -WALL_T - pt if din > 0 else C_WID + WALL_T
    sy = wall_yd + pt if din > 0 else wall_yd - pt - 55   # shelves PROJECT from the plate inboard face (Yd10) so they BUTT the plate (a seam shows), not bury into it
    # Plate WIDENED inboard by one bearer width (to x_in) so the walkway beam — pulled inboard to X4523
    # by F1 — is BACKED by the plate. The beam rests on the WELDED SHELF (right-beam seat) and is locked
    # by 1 horizontal M6 screw into a rivet nut in its side wall (WF7). The plate's 4 wall through-bolts sit at the plate CORNERS, the
    # LOW pair dropped BELOW the beam so they don't foul it; the outboard region carries the BR film rail
    # (seated + end-flanged). (F2 rework, 2026-08-18.)
    x_in = cx + pw / 2 - FP_BR_PLATE_W                     # plate inboard edge — whole-mm plate width, backs the walkway beam
    x_out = cx + pw / 2                                    # 4724 — plate outboard edge
    plate_w = FP_BR_PLATE_W                                # widened plate width (150 + the 2in beam, rounded to whole mm)
    z0, z1 = RWK_ARM_TOP - FP_BR_PLATE_ARM_DROP, rail_top + 5   # plate bottom located from the arm top (whole mm); top backs the rail end flange
    out = [
        ruby_box(f"FP combined corner plate ({tag})", x_in, piy, z0, plate_w, pt, z1 - z0, color=C_STEEL),
        ruby_box(f"FP combined corner ext plate ({tag})", x_in, poy, z0, plate_w, pt, z1 - z0, color=C_STEEL),
        ruby_prism(f"FP combined beam seat + upstand ({tag})",   # ONE L cleat: the shelf the beam sits on runs under the upstand its web screws to
                   [(x_in, RWK_ARM_BOT - k.FP_BR_BEAM_SEAT_T), (RWK_X_R + k.RWK_UPSTAND_T, RWK_ARM_BOT - k.FP_BR_BEAM_SEAT_T), (RWK_X_R + k.RWK_UPSTAND_T, RWK_ARM_BOT + FP_BR_CLEAT_UP_H),
                    (RWK_X_R, RWK_ARM_BOT + FP_BR_CLEAT_UP_H), (RWK_X_R, RWK_ARM_BOT), (x_in, RWK_ARM_BOT)],
                   sy, 55, color=C_STEEL, axis="y"),
        ruby_box(f"FP combined BR rail seat ({tag})", cx - k.FP_RAIL_X_R_TRIM - k.FP_BR_SEAT_DX[0], sy, rail_bot - k.FP_BR_RAIL_SEAT_T, k.FP_BR_SEAT_W, 55, k.FP_BR_RAIL_SEAT_T, color=C_STEEL),
    ]
    blo, bhi = min(piy, poy), max(piy, poy) + pt
    # 4 wall through-bolts at the plate CORNERS — LOW pair BELOW the beam, HIGH pair near the top.
    corner_bolts = [(bx, bz) for bx in (x_in + 20, x_out - 20) for bz in (RWK_ARM_TOP - FP_BR_PLATE_BOLT_DROP, rail_top - 15)]
    assert len(corner_bolts) == k.FP_BR_PLATE_WALL_BOLTS
    assert din < 0 or abs(blo - 2.5 + k.IBC_WH_BOLT_L - k.FP_BR_BOLT_TAIL) < 0.1
    for bx, bz in corner_bolts:
        out.append(ruby_bolt(f"FP combined bolt M12 ({tag}) X{int(bx)} Z{int(bz)}", bx, blo, bz, bhi - blo, radius=6, axis="y", color=C_STEEL,
                             head="base" if din > 0 else "far", nut="far" if din > 0 else "base",          # hex head OUTSIDE on both walls
                             spec="91280A734", washers=(1, 1), **draw.M12_NUT_KIT))
    # WF7: M6×20 hex from OUTBOARD (axis X) through the upstand into a rivet nut in the beam's side wall.
    ly, lz = wall_yd + din * k.RWK_LOCK_YD_PLATE, (RWK_ARM_BOT + RWK_ARM_TOP) / 2
    out.append(ruby_bolt(f"FP combined beam lock screw M6 ({tag})", RWK_X_R + k.RWK_UPSTAND_T - k.RWK_LOCK_SIDE_L, ly, lz,
                         k.RWK_LOCK_SIDE_L, radius=3, axis="x", color="#3A3A42", head="far", nut=None, spec="91287A137"))
    rn_l = k.WALKWAY_CLIP_RIVNUT_L - k.WALKWAY_CLIP_RIVNUT_FLANGE_T
    out.append(ruby_cylinder(f"FP combined beam lock rivet nut M6 ({tag})", RWK_X_R - rn_l, ly, lz, k.WALKWAY_CLIP_RIVNUT_BODY_D / 2, rn_l, axis="x", color="#A8763A"))
    return out


def ibc_cantilever_arms(x_to=None):
    """The 2 walkway cantilever arms that ATTACH TO THE IBC corridor uprights (rev12): each arm (a SOLID
    2×1 flat bar) cantilevers off a front upright (Yd 1046/1266) toward the walkway long beams. CJ joint =
    an END-PLATE welded to the arm end, bolted through the upright (4× M12) to a REAR backing plate — a
    bolted moment connection (mirrors the container-wall cantilever detail). Single-sourced so the
    overview/walkway models and the focused IBC model stay in register.
    `x_to` is how far the arm reaches inward (default RWK_X_L — the inner long beam)."""
    x_to = RWK_X_L if x_to is None else x_to
    ac_z, ep_t, ep_w, ep_h = (RWK_ARM_BOT + RWK_ARM_TOP) / 2.0, k.IBC_CJ_PLATE_T, k.IBC_CJ_PLATE_W, RWK_J6_EP_H   # arm mid-Z / end-plate thickness, width(Yd = arm 50.8 + weld toe) / height(Z, taller for bolts above)
    ep_bz = RWK_ARM_TOP - 78.0                                              # end-plate (FRONT) bottom Z37 (whole mm from the arm top) — covers the arm weld + bears against the upright front face (clear of any rail)
    # The REAR backing plate sits in the box-interior corner, where the corridor bottom-ring X-rail also
    # starts — so its bottom is raised to BUTT the rail top (no interpenetration, no fused seam). The bolt
    # group is at Z175/205, so the shorter plate still fully spreads it. (CJ rail clash fix, 2026-08-17.)
    bp_bz = FLOOR_PLATE_T + IBC_FOOT_PLATE_T + IBC_FRAME_RHS                 # corridor bottom-ring X-rail TOP (raised onto the floor-anchor sub-plate); backing plate rests on it
    bp_h  = (ep_bz + ep_h) - bp_bz                                          # keep the plate TOP at Z185.3
    c_bolt = "#3A3A42"                                                       # dark — bolts/screws must read distinct from the steel (as the foot anchors do)
    parts = []
    for yd in RWK_UP_YDS:
        parts += _rwk_xbeam(f"RWk center cantilever Yd{yd}", yd, x_to, RWK_X_UP - ep_t)   # arm ends SHORT so the end-plate isn't buried in it
        ac_y = yd + RWK_ARM_W / 2.0
        parts.append(ruby_box(f"RWk CJ end-plate Yd{yd}", RWK_X_UP - ep_t, ac_y - ep_w/2, ep_bz, ep_t, ep_w, ep_h, color=C_STEEL))       # welded to arm end (between arm + upright)
        parts.append(draw.ruby_prism(f"RWk CJ backing plate Yd{yd}", cj_back_outline(RWK_X_UP + IBC_FRAME_RHS, bp_bz, ep_t, bp_h), ac_y - k.IBC_CJ_BACK_W/2, k.IBC_CJ_BACK_W, color=C_STEEL, axis="y"))  # rear backing plate — sits on the bottom rail (bp_bz)
        for bz in RWK_J6_BOLT_ZS:                                           # 2 M12 — CENTRAL column (Yd 0), BOTH above the arm (bearing-type); clears the rail AND the welded arm
            bx0 = RWK_X_UP - ep_t                                           # shank start = end-plate front (−X) face
            grip = IBC_FRAME_RHS + 2 * ep_t                                 # end-plate + upright + backing plate
            parts.append(ruby_bolt(f"RWk CJ bolt M12 Yd{yd}", bx0, ac_y, bz, grip, radius=6, axis="x", color=c_bolt, head="base", nut="far",
                                   spec="91280A737", washers=(1, 1), **draw.M12_NUT_KIT))  # hex head (front) + nut (back)
        # half-lap HOLD-DOWN: 1 M5 flat-head per crossing, DOWN from the top (countersunk flush in the beam's top wall), into an M5 tap in the solid arm
        for bx in sorted(b for b in RWK_BEARER_XS if x_to - 1 < b < RWK_X_UP):
            parts.append(draw.ruby_flat_head(f"RWk half-lap screw M5 flat-head Yd{yd} X{int(bx)}", bx + RWK_BEARER_W / 2.0, ac_y, RWK_ARM_TOP - RWK_HL_SCREW_L,
                                             RWK_HL_SCREW_D / 2, RWK_HL_SCREW_L, axis="z", head_end=1, color=c_bolt, spec="92125A216"))
    return parts


def fp_combined_corner_plates():
    """Both right-corner COMBINED plates (near + far) — the shared anchor for the film
    plane's bottom-right (BR) rail AND the walkway right beam. Factored out so the
    overview can put it on its own tag (visible in BOTH the Film-Plane and Walkway scenes)."""
    parts = []
    for wall_yd, din in ((0, 1), (C_WID, -1)):
        parts += fp_combined_corner_plate(wall_yd, din)
    return '\n'.join(parts)


def near_fixed_deck_panels():
    """[(suffix, outline (x, yd))] — the fixed near deck as TWO grate panels: the 500mm widened EP/battery section between the two
    transition brackets (X WALKWAY_NEAR_WIDE_X_L / _R; the door-end lift-out butts it at the left one) and the standard right run. Each
    butt joint bears on a transition plate welded on that bracket's arm. The widened panel's outer band carries an
    EAR past each joint (WALKWAY_NEAR_WIDE_EAR, over the transition arm, wide enough for two whole grating bars) so the arm beyond the narrow panels' depth
    is covered; it is notched round the narrow panels' ends. pts[0]/pts[1] are the wall-side corners (the riser-hole
    filter reads them). Shared by the 3D and the GRP cut plan."""
    xr = WALKWAY_RIGHT_X
    wxl, wxr, ww = WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, WALKWAY_NEAR_WIDE_W
    e, yn, yw = k.WALKWAY_NEAR_WIDE_EAR, PLATE_BUTT + WALKWAY_W, PLATE_BUTT + ww
    rect = lambda a, b, d: [(a, PLATE_BUTT), (b, PLATE_BUTT), (b, PLATE_BUTT + d), (a, PLATE_BUTT + d)]
    widened = [(wxl, PLATE_BUTT), (wxr, PLATE_BUTT), (wxr, yn), (wxr + e, yn), (wxr + e, yw),
               (wxl - e, yw), (wxl - e, yn), (wxl, yn)]
    return [("widened", widened), ("right", rect(wxr, xr, WALKWAY_W))]


def near_fixed_deck_grate(name, z, t, color, alpha=None):
    """The FIXED near-walkway deck: two panels (near_fixed_deck_panels) butted on the transition brackets, full
    depth, shifted inboard by WALKWAY_GRATE_WALL_GAP. The removable door-end lift-out band (near_x_l to the left transition bracket) is a
    SEPARATE piece by design (it lifts out for transport) and is drawn by the caller. Each panel takes the sump /
    TAP-01 / BV-05 riser clearance holes that fall inside it."""
    out = []
    for sfx, pts in near_fixed_deck_panels():
        xa, xb = pts[0][0], pts[1][0]
        holes = [h for h in NEAR_GRATE_HOLES if xa < h[0] < xb]
        out.append(ruby_prism(f"{name} — {sfx}", pts, z, t, color=color, alpha=alpha, holes=holes or None))
    return "\n".join(out)


def left_liftout_pts():
    """Outline (x, yd) of the left lift-out deck (punch-out tab + muslin notch integral) — shared with the GRP cut plan."""
    lx0 = WALKWAY_LEFT_X
    lx1 = lx0 + WALKWAY_W
    tab_x1 = lx1 + (WALKWAY_LEFT_WIDE_W - WALKWAY_W)
    pyl, pyr = k.WALKWAY_LEFT_TAB_YD_L, k.WALKWAY_LEFT_TAB_YD_R
    nyd0 = WALKWAY_MUSLIN_NOTCH_YD0
    nyd1 = nyd0 + WALKWAY_MUSLIN_NOTCH_DY
    nx0 = WALKWAY_MUSLIN_NOTCH_L_X0
    y0, y1 = PLATE_BUTT, C_WID - PLATE_BUTT
    return [(lx0, y0), (lx0, y1), (lx1, y1),
            (lx1, nyd1), (nx0, nyd1), (nx0, nyd0), (lx1, nyd0),   # muslin notch (in)
            (lx1, pyr), (tab_x1, pyr), (tab_x1, pyl), (lx1, pyl),  # drum-exit punch-out (out)
            (lx1, y0)]


def left_liftout_grate(name, z, t, color, alpha=None):
    """The removable LEFT lift-out deck as ONE continuous piece: a WALKWAY_W-wide strip
    (X WALKWAY_LEFT_X..+WALKWAY_W, Yd 0..C_WID) with BOTH widenings integral — the drum-exit
    punch-out tab (out to WALKWAY_LEFT_WIDE_W over Yd [WALKWAY_LEFT_TAB_YD_L.._R], covering the end extended arms) and the muslin-drop notch
    (bitten IN to WALKWAY_MUSLIN_NOTCH_L_X0 over Yd [_YD0 .. +_DY]) — so no butt joint or extra
    support is introduced at either feature. Both sit on the same inboard (tray-facing) edge."""
    return ruby_prism(name, left_liftout_pts(), z, t, color=color, alpha=alpha)


def grate_clips(right):
    """The saddle clips and their M6 screws (WF5) on the right deck, or on the near and far decks."""
    out = []
    for piece, x, y in k.walkway_clip_points():
        if piece.startswith("right-") == right:
            out.append(ruby_cylinder(f"Grate clip ({piece})", x, y, k.WALKWAY_H, 2 * k.WALKWAY_CLIP_SCREW_D, k.WALKWAY_CLIP_CROWN_T, color=C_STEEL))
            out.append(ruby_bolt(f"Grate clip screw M6 ({piece})", x, y, k.WALKWAY_H + k.WALKWAY_CLIP_CROWN_T - k.WALKWAY_CLIP_SCREW_L, k.WALKWAY_CLIP_SCREW_L, radius=3, axis="z",
                                 color="#3A3A42", head="far", nut=None, spec="91280A342"))
    return "\n".join(out)


def pipe_cover():
    """The stainless cover over the pipes' crossing of the near arm: its rubber strips, grip tape and four flush screws, and the
    rubber the two level pipes rest on at the deck's corridor edge."""
    (x0, x1), (y0, y1), (z0, z1), L = k.RWK_COVER_X, k.RWK_COVER_YD, k.RWK_COVER_Z, k.RWK_COVER_SCREW_L
    at, (tx0, ty0, tx1, ty1), (rx0, ry0, rx1, ry1) = k.rwk_cover_screws(), k.RWK_COVER_TAPE, k.RWK_DECK_SEAT_REST
    out = [ruby_prism("Pipe cover rubber strips", k.RWK_COVER_RUBBER, k.WALKWAY_H, k.RWK_COVER_RUBBER_T, color=C_RUBBER),
           ruby_prism("Pipe cover plate (1/4in 304 stainless)", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1 - z0, color="#C9CCD2", holes=[(x, y, k.RWK_LOCK_CLR_D / 2) for x, y in at]),
           ruby_box("Pipe cover grip tape", tx0, ty0, z1, tx1 - tx0, ty1 - ty0, k.RWK_COVER_TAPE_T, color=C_RUBBER),
           ruby_box("Pipe rest rubber", rx0, ry0, RWK_ARM_TOP, rx1 - rx0, ry1 - ry0, k.RWK_DECK_SEAT_REST_T, color=C_RUBBER)]
    return "\n".join(out + [draw.ruby_flat_head("Pipe cover screw M6 x 45", x, y, z1 - L, 3, L, color="#3A3A42", spec="91420A444") for x, y in at])


def right_walkway_grate(name="Right walkway grate (cantilevered)"):
    """The right walkway deck in THREE butt-jointed sections, split at the cantilever-arm CENTERS (rwk_deck_outlines): a NEAR
    section, a CENTER section that BRIDGES the beam-free IBC-corridor bay, and a FAR section carrying the muslin-drop notch.
    Each joint lands on a cantilever arm. The near joint steps round the opening over the pipe crossing, which has its cover."""
    (sx0, sx1), slots, pockets = RWK_GRATE_SLOT_X, RWK_GRATE_SLOT_YDS, [(*p, k.RWK_ELBOW_POCKET_DEPTH) for p in k.RWK_ELBOW_POCKETS]
    out = [ruby_prism(f"{name} {sfx}", pts, RWK_GRATE_Z, WALKWAY_GRATE_T, color=C_WALKWAY, holes=[(sx0, a, sx1, b) for a, b in slots] if sfx == "near" else None,
                      pockets=pockets if sfx.startswith("center") else ())
           for sfx, pts in k.rwk_deck_outlines()]
    return "\n".join([*out, grate_clips(True), pipe_cover()])


def right_walkway_cantilever(include_combined=True, include_grate=True):
    """The right walkway support: a CLOSED rectangle (left+right long beams + 2 end beams) +
    2 center cantilever arms off the IBC corridor uprights (half-lapped at the long beams).
    LEFT corners on wall cleats; RIGHT corners on the COMBINED plate (rail + right beam).
    `include_combined=False` omits the combined plates (the overview draws them on their own
    tag so they show in the Film-Plane scene too; walkway.skp keeps them inline).
    `include_grate=False` omits the grate (walkway.skp draws it on the Walkways tag so the
    'Right Cantilever' scene shows the bare structure)."""
    parts = []
    lx, rx = RWK_X_L, RWK_X_R - RWK_BEARER_W
    arm_ranges = [(yd, RWK_ARM_W) for yd in RWK_UP_YDS]
    parts += _rwk_inner_beam_cranked(lx, arm_ranges, y_inset=8)   # inner beam — CRANKED around the muslin slot; ends BUTT the cleat plates (Yd8..C_WID-8)
    # OUTER beam in TWO simply-supported runs that STOP at the cantilever arms, leaving the IBC-corridor
    # bay (Yd RWK_UP_YDS[0]+arm .. RWK_UP_YDS[1], ~170mm) OPEN — no beam over the corridor, so the ribbon
    # pipes cross there in the clear (no notch). Each run bears on a combined corner plate (wall end) and
    # half-laps a cantilever arm (corridor end). The grate's CENTER section bridges the open bay (see
    # right_walkway_grate). Supersedes the pipe-notched continuous beam — an open-top notch gutted the 2×1
    # section to a 2.4mm web; breaking the outer beam over the low-load corridor bay is the cleaner fix.
    parts += _rwk_long_beam(rx, [(RWK_UP_YDS[0], RWK_ARM_W)], split=RWK_HL_POST, y0=10, y1=RWK_UP_YDS[0] + RWK_ARM_W)   # near run: combined plate → near cantilever arm
    parts += _rwk_long_beam(rx, [(RWK_UP_YDS[1], RWK_ARM_W)], split=RWK_HL_POST, y0=RWK_UP_YDS[1], y1=C_WID - 10)       # far run: far cantilever arm → combined plate
    for ey in (0, C_WID - PLATE_BUTT - RWK_BEARER_W):
        # end beam BUTTS between the two long beams (X lx+W .. rx) instead of overlapping them at the
        # corners — the closed rectangle is welded, but the weld is not modeled, so a clean butt reads
        # as two distinct members meeting rather than one fused corner (check_interference.py --solids).
        # NEAR end beam kept at Yd0 (NOT inset to the plate face) so it clears the SV-01/DV-02 near-corner
        # ribbon risers (the Yd10 inset speared them — water F1 fix #2 / option A, 2026-08-18).
        parts.append(ruby_box(f"RWk end beam Yd{int(ey)}", lx + RWK_BEARER_W, ey, RWK_BEARER_Z0, rx - (lx + RWK_BEARER_W), RWK_BEARER_W, RWK_ARM_TOP - RWK_BEARER_Z0, color=C_STEEL))
    parts += ibc_cantilever_arms()
    for wall_yd, din, tag in ((0, 1, "near"), (C_WID, -1, "far")):
        parts += _rwk_wall_cleat(tag, lx + RWK_BEARER_W // 2, wall_yd, din)
        if include_combined:
            parts += fp_combined_corner_plate(wall_yd, din)
    parts += end_seats("right")
    # The outer beam stops at the near arm: this seat carries the center grate's corridor corner beside the pipe opening.
    seat0 = RWK_UP_YDS[0] + RWK_ARM_W
    parts.append(ruby_box("RWk deck seat (near arm)", RWK_X_R - RWK_BEARER_W, seat0, RWK_BEARER_Z0, RWK_BEARER_W, k.RWK_DECK_SEAT_YD1 - seat0, RWK_ARM_TOP - RWK_BEARER_Z0, color=C_STEEL))
    if include_grate:
        parts.append(right_walkway_grate())
    return '\n'.join(parts)


def walkways(include_right=True, include_right_hangers=None, grates_only=False):
    """Perimeter walkway sections — LOWERED deck, in place for operation.

    include_right=False omits the right (IBC-end) deck grate. include_right_hangers
    (defaults to include_right) independently controls the ceiling hangers — the
    focused film-plane model shows the right grate but NOT the hangers.

    The deck height comes from WALKWAY_H (lowered to 65mm: a 15mm grate at the
    tray-rim level), so the grating sits below the film-frame bottom (Z=100) and
    the film plane travels above the in-place walkway. The LEFT walkway (cargo-
    door side) is a removable lift-out (shown in a distinct color) — taken out
    for transport before the panel + drum swing inboard.
    """
    if include_right_hangers is None:
        include_right_hangers = include_right
    parts = []

    # Near (removable door-end band + 3 fixed panels), far + left decks — the walkway model's own deck builder, so the
    # decks can't diverge between the models.
    parts.append(walkway_decks())

    if include_right:
        if include_right_hangers and not grates_only:
            # rev12: full CANTILEVER-rectangle support (+ grate), replaces the ceiling hangers.
            # The combined corner plates are drawn separately (own tag) so they also show in
            # the Film-Plane scene, so omit them here.
            parts.append(right_walkway_cantilever(include_combined=False))
        else:
            parts.append(right_walkway_grate())

    # grates_only (construction model): the brackets + left floor-leg cantilevers are their own
    # install steps, so skip the supports here and draw only the decks.
    if not grates_only:
        # Wall-cantilevered gusset brackets that actually hold the near & far decks up.
        parts.append(walkway_brackets())

        # Left walkway support: floor-leg cantilever brackets. Reuse the walkway model's
        # shared builder so the support design can't drift between the two models.
        parts.append('\n'.join(left_floor_cantilevers()))

    # Right walkway support is now the cantilever rectangle (right_walkway_cantilever, above),
    # built with the grate when include_right_hangers — the ceiling hangers are retired (rev12).

    return '\n'.join(parts)


def walkway_brackets(which="both"):
    """Wall-cantilevered gusset brackets carrying the NEAR and FAR walkway grates.
    `which`: "both" (default), "near", or "far" — the construction model installs the far+right
    brackets before the tray and the near brackets after it.

    Triangular-gusset steel brackets bolted to the long side-wall ribs at
    the WALKWAY_BRACKET_XS stations, each on a wall flat — the cantilevers the decks rest
    on. STANDARD brackets are 8mm plate / 200mm leg (WALKWAY_BRACKET_H) / 310mm arm with 3× M12
    (triangular: 2 lower + 1 upper); the five WIDENED brackets in the near
    EP/battery zone (X WALKWAY_NEAR_WIDE_X_L–X_R) are 10mm plate / 200mm leg / 510mm arm with
    4× M12 (2×2 rectangular), per walkway Sheet 6. The RIGHT walkway is a
    cantilever-rectangle and the LEFT walkway is a removable lift-out, so neither is
    wall-cantilevered — they get no brackets here.

    SINGLE-SOURCED (2026-08-18): this delegates to the walkway model's full-fab bracket
    builder (`generate_walkway_model.cantilevers()`) — plate + arm + gusset + EXTERIOR reinforcing
    plate + full-length M12 through-bolts — so the overview and the dedicated walkway model can NEVER
    diverge (was a simplified duplicate that had to be hand-kept-in-sync). Late import breaks the
    wm→ov import cycle.
    """
    return cantilevers(which)


def generate_ruby():
    import generate_pinhole_water_panel as pw   # late: breaks wm<->pw cycle
    import generate_corridor_water_panel as cp   # late import (cp imports ov) — current deep-box corridor frame
    comps = [
        component("Container (ghost)", "Container", container_ghost()),
        component("Processing Tray", "Processing Tray", pw.processing_tray()),
        component("Walkway Decks (near/far/left + right grate)", "Walkways",
                  walkway_decks() + "\n" + right_walkway_grate()),
        component("Wall Cantilevers", "Cantilevers", cantilevers()),
        component("Cantilever Types", "Cantilever Types", cantilever_types()),
        component("Right Walkway (cantilever rectangle)", "Right Cantilever",
                  right_walkway_cantilever(include_grate=False)),
        # Film-plane right support beams the cantilever bolts to — real position (X4609-4649),
        # single-sourced with overview/water so it stays consistent (was a ghost at 4629-4669
        # that intersected the corridor frame).
        component("Film-Plane Support Beams (right)", "Film Plane", film_plane_beams(side="right")),
        # LEFT (cargo-door end) corners on their OWN tag so the Right-Cantilever scene can drop them.
        component("Film-Plane Support Beams (left)", "Film Plane Left", film_plane_beams(side="left")),
        # The real deep-box corridor frame the right walkway cantilevers off (solid, current
        # design — front uprights X4654 → back X5104; the tote-retaining bars are intentionally
        # omitted from this walkway-detail model).
        component("IBC Corridor Frame (deep box)", "IBC Frame", cp.frame()),
        component("Left Walkway Support", "Left Support", left_support()),
    ]
    body = '\n'.join(comps)

    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    # Scenes — Container stays on as context; scenes toggle the rest.
    scene_groups = [
        ("Walkway", ["Walkways", "Right Cantilever", "Film Plane", "Film Plane Left", "IBC Frame", "Processing Tray"]),
        ("Near/Far Cantilevers", ["Cantilevers", "Processing Tray"]),
        ("Left Support", ["Left Support", "Processing Tray"]),
        # Right Cantilever — the cantilever-rectangle support + combined corner plate + the deep-box
        # frame it mounts off. The film-plane beams (top TR + bottom BR) are HIDDEN here to declutter —
        # the combined corner plate (on the "Right Cantilever" tag) stays as the focus.
        ("Right Cantilever", ["Right Cantilever", "IBC Frame", "Processing Tray"]),
    ]
    scene_groups_ruby = '[' + ', '.join(
        '["%s", [%s]]' % (n, ', '.join(f'"{t}"' for t in tags))
        for n, tags in scene_groups) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Walkway Model",
        "The perimeter walkway provides dry-foot operator access around all four sides of the "
        "processing tray without wading through chemical solution.",
        draw.model_uid("walkway"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Walkway + Cantilevers", true)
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

# ── Subsystems (each a component on its tag) ──
{body}

# ── "Labeled" scene callouts (Labels tag — shown only in the "Labeled" scene) ──
{walkway_labels()}

{draw.license_note()}

# ── Type callouts for the "Cantilevers" scene (on the Cantilever Types tag) ──
{cantilever_type_labels()}

model.definitions.purge_unused
model.materials.purge_unused

# ── Remove stale tags from earlier generator versions ──
keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── Scenes — one shared iso camera; scenes only toggle visibility ──
model.layers.each {{ |l| l.visible = true }}
model.layers["Labels"].visible = false if model.layers["Labels"]  # frame geometry, not labels
model.layers["Cantilever Types"].visible = false if model.layers["Cantilever Types"]  # catalog shows only in its own scene
bb = model.bounds
ctr = bb.center
dir = Geom::Vector3d.new(-0.55, -0.7, 0.45); dir.normalize!
eye = ctr.offset(dir, bb.diagonal * 1.4)
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents
model.active_view.zoom(0.72)   # pull back so callouts have margin (and read larger)

# Overview — all subsystems, Labels + type-catalog OFF; listed first.
model.pages.add("Overview")
{scene_groups_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == default_layer || l.name == "Container" || tags.include?(l.name)) }}
  page = model.pages.add(name)
  page.use_camera = true
}}

# ── "Cantilevers" — one of each UNIQUE bracket type, isolated side-by-side with a
#    close-up camera (the only scene showing the Cantilever Types catalog tag; the
#    wall is hidden so the full bracket — plate, arm, gusset, bolts — reads) ──
model.layers.each {{ |l| l.visible = (l.name == "Cantilever Types") }}
ct_tgt = Geom::Point3d.new({draw.mm(5000)}, {draw.mm(-100)}, {draw.mm(450)})
ct_dir = Geom::Vector3d.new(-0.18, -0.84, 0.38); ct_dir.normalize!
ct_eye = ct_tgt.offset(ct_dir, {draw.mm(8800)})
ct_cam = Sketchup::Camera.new(ct_eye, ct_tgt, Z_AXIS)
ct_cam.perspective = true
ct_cam.fov = 46
model.active_view.camera = ct_cam
ctp = model.pages.add("Cantilevers")
ctp.use_camera = true

model.layers.each {{ |l| l.visible = true }}
model.layers["Cantilever Types"].visible = false if model.layers["Cantilever Types"]

# Labeled — Overview view + callouts on the major parts, listed LAST (project rule).
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents
model.active_view.zoom(0.72)
model.layers["Labels"].visible = true if model.layers["Labels"]
lpage = model.pages.add("Labeled"); lpage.use_camera = true
model.layers["Labels"].visible = false if model.layers["Labels"]

model.commit_operation
{{ success: true, model: "Walkway + Cantilevers",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Ruby for the TBS-001 Walkway + Cantilever model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/walkway.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby straight to the running SketchUp")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "walkway.rb")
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
