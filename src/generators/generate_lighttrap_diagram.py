#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_lighttrap_diagram.py
TBS-001  Revolving Light-Trap — fabrication blueprint set (10 sheets).

Sheet 1: General Arrangement — vertical section on the drum axis
Sheet 2: Housing cylinder — cut sheet (flat pattern)
Sheet 3: Rotating drum — cut (shell flat pattern + full end-cap blueprint)
Sheet 4: Rotating drum — secure (shell → cap lap-and-fasten joint)
Sheet 5: Bearing hub & stub-shaft detail (assembly)
Sheet 6: Machined components — bearing seats & stub-shaft (single-part blueprints)
Sheet 7: Seals & light-path verification
Sheet 8: Support frame — general arrangement (integrated steel cage)
Sheet 9: Housing → frame attachment (outer-skin fixing)
Sheet 10: Combined top-end assembly (inner + outer lap joints, half-section)
Sheet 11: Pull-handle mount detail — stile → cap plug joint + handle arrangement (to scale)

All geometry reads from tbs_constants.py (single source of truth). Bearing /
seal / hardware specs trace to hinged-panel-report.md §3.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import math
import textwrap
import os

from tbs_constants import LT_HANDLE_STILE_L, HP_PULL_HANDLE_SCREW_L, HP_RIVNUT_DRILL_D, LT_STILE_SCREW_L, LT_STILE_TAP_DEPTH
from tbs_constants import LT_DRUM_CHAN_LAP, LT_DRUM_CHAN_SLOT, LT_DRUM_CHAN_RIVET_IN, LT_DRUM_CHAN_STACK, LT_DRUM_FILL_T, LT_DRUM_FILL_W, LT_DRUM_FILL_L, LT_WIPER_END_IN, LT_WIPER_SPACING_OPEN
from tbs_constants import (LT_DRUM_CHAN_COPE, LT_HBAR_CLIP_L, LT_HBAR_CLIP_RIVETS, LT_HBAR_W, LT_HBAR_D, LT_HBAR_WEB, LT_HBAR_FLG, LT_HBAR_FACE_R,
                           LT_HBAR_RIVET_U, LT_HBAR_STACK, LT_PANEL_INSET, LT_PANEL_WEB_CLR, LT_CLIP_STACK, LT_SHELL_STACK, LT_SHELL_BEAD_MAX,
                           LT_TIE_LEG, LT_TIE_T, LT_TIE_X0, LT_TIE_X1, LT_TIE_YD1, LT_TIE_BOLT_X, LT_TIE_BOLT_YD, LT_TIE_L, LT_TIE_L_SHORT, LT_TIE_N,
                           LT_TIE_RIVET_DX, LT_TIE_RIVET_DYD, LT_TIE_RIVETS, LT_TIE_RIVET_SF, LT_TIE_MITER_CLR, lt_tie_yd)
from tbs_constants import (LT_TLOCK_R, LT_TLOCK_YD, LT_TLOCK_PIN_D, LT_TLOCK_TRAVEL, LT_TLOCK_THREAD, LT_TLOCK_THREAD_L,
                           LT_TLOCK_COLLAR_D, LT_TLOCK_COLLAR_T, LT_TLOCK_NECK_D, LT_TLOCK_KNOB_L, LT_TLOCK_TIP_RUN,
                           LT_TLOCK_RUN_CLR, LT_TLOCK_HANG, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_TOP, LT_TLOCK_BLK_W, LT_TLOCK_BLK_L,
                           LT_TLOCK_BLK_TOP, LT_TLOCK_BLK_H, LT_TLOCK_HOLE_D, LT_TLOCK_HOLE_DEPTH, LT_TLOCK_ENGAGE,
                           LT_TLOCK_WELD, LT_END_SEAL_R, LT_END_SEAL_STRIPS)
from tbs_constants import C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL, C_GASKT, C_LT_DRUM, DRUM_CX, DRUM_CY, DRUM_D, DRUM_H_LT, LT_HOUSING_R, LT_HOUSING_T, LT_DRUM_OR, LT_DRUM_T, LT_OPENING_DEG, LT_CAP_TOP_T, LT_CAP_BOT_T, LT_CAP_OD, LT_LAP_H, LT_RIVET_D, LT_RIVET_HOLE, LT_RIVET_PITCH, LT_RIVET_N, LT_RIM_LEG, LT_RIM_T, LT_RIM_RIVET_PITCH, LT_SHELL_ARC, DRUM_CAGE_X0, DRUM_CAGE_X1, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, LT_FRAME_RHS, LT_FRAME_T, LT_FRAME_PLATE_T, LT_TOPRING_OD, LT_COLLAR_OD, LT_RING_BOLT_PCD, LT_FRAME_MOUNT_BOLT_TOP, LT_FRAME_MOUNT_BOLT_BOT, LT_AXLE_BEAM_H, LT_AXLE_BEAM_W, LT_AXLE_BEAM_T, LT_AXLE_BEAM_SPAN, LT_STUB_SHAFT_L, LT_BRG_STANDOFF, LT_CAGE_TOP, LT_CAGE_BOT, LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP, LT_BRG_PLATE_OD, LT_BRG_PLATE_T, LT_TBEAM_Z0, LT_BBEAM_Z1, LT_HBAR_SLOT, LT_HBAR_LEG, LT_HBAR_N, LT_HBAR_RIVET_PITCH, LT_HBAR_END_BOLT, LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T, LT_DRUM_CHAN_N, LT_DRUM_CHAN_RIVET_PITCH, LT_HOUSING_ARC, LT_HOUSING_RIVET_PITCH, LT_HOUSING_RIVETS_PER_ARC, LT_HOUSING_RIVET_N, LT_HOUSING_RING_LEG, LT_HOUSING_RING_T, LT_HOUSING_RING_R, LT_HOUSING_RING_ARC, LT_HOUSING_RING_N, LT_HOUSING_RING_END_CLR, LT_HOUSING_RING_WELD, LT_HOUSING_RIVET_DZ, LT_DRUM_CLEAR_H, LT_WIPER_N, LT_WIPER_TRIM, LT_WIPER_SPACING, LT_WIPER_BACKING, LT_WIPER_HOLDER_W, LT_WIPER_HOLDER_H, LT_WIPER_HOLDER_FL, LT_WIPER_HOLDER_CH, LT_HOLDER_RIVET_PITCH, LT_HOLDER_WASHER_T, LT_END_SEAL_T, LT_END_SEAL_W, DIAGRAM_DPI, DIAGRAMS_DIR, FONT, BG
from tbs_constants import LT_RIM_STILE_GAP, LT_RIM_SEG_DEG, LT_RIM_SEG_L, LT_RIM_RIVET_N, LT_RIM_STILE_CLR, lt_rim_rivet_degs
from tbs_constants import LT_BEAM_NOTCH_W, LT_BEAM_NOTCH_GAP, LT_BEAM_NOTCH_SEAL_COMP_CUT, LT_AXLE_BEAM_W, LT_BRG_BORE, LT_BRG_OD, LT_BRG_W, LT_STUB_FLANGE_OD, LT_STUB_FLANGE_T, LT_STUB_FLANGE_PCD, LT_RETAINER_OD, LT_RETAINER_T, LT_SILL_H, LT_HEADER_H, LT_BEAM_NOTCH_DEG, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T, LT_HANDLE_STILE_PLUG_H, LT_HANDLE_STILE_BOLT_ENGAGE, HP_PULL_HANDLE_BAR_D, HP_PULL_HANDLE_L, HP_PULL_HANDLE_STANDOFF, LT_DRUM_HANDLE_Z, LT_FRAME_WELD, LT_RUN_GAP, LT_DRUM_HEIGHT, LT_LBRG_Z0, LT_BBEAM_H, LT_BEAM_STANDOFF, LT_HOUSING_RIVET_Z_TOP, LT_HOUSING_RIVET_Z_BOT, LT_TOPRING_SHOULDER_D
import tbs_drawing
from tbs_drawing import (fmt_tube, fmt_shape, fmt_stock,
    draw_dim_h, draw_dim_v, draw_rect, draw_circle, draw_cl_v, draw_cl_h,
    leader, draw_notes, fmt_mm, fmt_num, fmt_dia, fmt_in, hatch_rect,
)
from tbs_title_block import title_block

TITLE_COL = "#0F2D5E"

# Bearing hub stack as drawn on Sheets 5–6 (mm from the bearing center; + = toward the axle beam).
from tbs_constants import (LT_HUB_RING_BELOW as HUB_RING_BELOW, LT_HUB_RING_ABOVE_UP as HUB_RING_ABOVE_UP,
                           LT_HUB_RING_ABOVE_LO as HUB_RING_ABOVE_LO, LT_HUB_CAP_DZ as HUB_CAP_DZ,
                           LT_STUB_FLANGE_BOLT_N, LT_STUB_FLANGE_BOLT_D, LT_DRUM_Z_BOT, LT_TOPRING_Z0, LT_TOPRING_H,
                           LT_COLLAR_Z0, LT_COLLAR_H, LT_STUB_BOT_L, LT_HUB_RUN_GAP, LT_STUB_BAR_D,
                           LT_STUB_FILLET_R, LT_BRG_CHAMFER_R, LT_CIRCLIP_GROOVE_W, LT_CIRCLIP_LAND, LT_RETAINER_CLR,
                           LT_HUB_CAP_DZ_LO, LT_HUB_RING_BELOW_LO, LT_LSTUB_SPIGOT_D, LT_LSTUB_SPIGOT_L, LT_LSTUB_BOLT_N,
                           LT_LSTUB_PCD, LT_LSTUB_LIG, LT_BRG_PLATE_BORE_UP, LT_BRG_PLATE_BORE_LO, LT_BRG_PLATE_WELD_L)
from tbs_constants import (LT_SEAT_BOLT_D, LT_TOPRING_BOLT_L, LT_COLLAR_BOLT_L, LT_SEAT_BOLT_CLR_D, LT_SEAT_CSK_D,
                           LT_TOPRING_BOLT_ENGAGE, LT_COLLAR_BOLT_ENGAGE,
                           LT_RETAINER_TAP_D, LT_RETAINER_TAP_DRILL, LT_RETAINER_SCREW_L, LT_RETAINER_SCREW_REACH)
LSTUB_BOLTS = f"{LT_LSTUB_BOLT_N}×M{LT_STUB_FLANGE_BOLT_D}"   # bottom cap → plain lower stub end face
RING_SCREWS = f"{LT_FRAME_MOUNT_BOLT_TOP}× M{LT_SEAT_BOLT_D}×{LT_TOPRING_BOLT_L}"      # upper Al ring → mount plate
COLLAR_SCREWS = f"{LT_FRAME_MOUNT_BOLT_BOT}× M{LT_SEAT_BOLT_D}×{LT_COLLAR_BOLT_L}"     # lower steel collar → mount plate
SEAT_SCREW = f"ISO 10642 hex-drive flat head, class 10.9 black-oxide (McMaster 91294A family)"
SEAT_CSK = f"Ø{fmt_num(LT_SEAT_BOLT_CLR_D)} thru + 90° csk Ø{fmt_num(LT_SEAT_CSK_D)}, head flush"
RIM_R = LT_CAP_OD / 2                                                                  # rolled rim-angle heel radius = cap rim
STUB_FAB = f"TURNED FROM ONE PIECE — 1045 Ø{LT_STUB_BAR_D} (5in) bar · R{fmt_num(LT_STUB_FILLET_R)} shoulder fillet (< SKF 6215 r1,2 min {fmt_num(LT_BRG_CHAMFER_R)})"


def stub_outline(ax, cx, r_sh, r_fl, z_face, z_fl, z_end, fr, **kw):
    """One-piece turned stub + flange, in section: flange z_face→z_fl, shaft z_fl→z_end, fillet fr at the shoulder."""
    d = 1 if z_end > z_fl else -1
    pts = [(cx - r_fl, z_face), (cx + r_fl, z_face), (cx + r_fl, z_fl), (cx + r_sh + fr, z_fl)]
    pts += [(cx + r_sh + fr - fr * math.sin(math.radians(a)), z_fl + d * fr * (1 - math.cos(math.radians(a)))) for a in range(15, 90, 15)]
    pts += [(cx + r_sh, z_fl + d * fr), (cx + r_sh, z_end), (cx - r_sh, z_end), (cx - r_sh, z_fl + d * fr)]
    pts += [(cx - r_sh - fr + fr * math.sin(math.radians(a)), z_fl + d * fr * (1 - math.cos(math.radians(90 - a)))) for a in range(15, 90, 15)]
    pts += [(cx - r_sh - fr, z_fl), (cx - r_fl, z_fl)]
    ax.add_patch(mpatches.Polygon(pts, closed=True, fc=C_STEEL, ec=C_OUT, hatch="///", **kw))
FL_BOLTS = f"{LT_STUB_FLANGE_BOLT_N}×M{LT_STUB_FLANGE_BOLT_D}"   # cap → stub-flange CSK set

def blind_rivet(ax, cx, cz, ang, grip, d=12):
    """Installed SS blind rivet in section — LOW-PROFILE head at +axis (McMaster
    97525A425 standard head: Ø ≈ 2× body, only ~0.32× body tall — NOT a tall dome),
    upset (set) blind head at −axis; `ang` = axis direction (deg), `grip` = joint stack."""
    RSC = "#C9CCD2"
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def T(u, v):
        return (cx + u * ca - v * sa, cz + u * sa + v * ca)
    g = grip / 2
    ax.add_patch(mpatches.Polygon([T(-g, -d / 2), T(g, -d / 2), T(g, d / 2), T(-g, d / 2)],
                                  closed=True, fc=RSC, ec=C_OUT, lw=1.0, zorder=8))
    # Factory head — low, wide, shallow-domed (head Ø≈2d, height≈0.35d per datasheet)
    HW, HH = d * 1.0, d * 0.35
    head = [T(g, HW)]
    for kk in range(13):
        a = math.pi * (0.5 - kk / 12.0)
        head.append(T(g + HH * math.cos(a), HW * math.sin(a)))
    head.append(T(g, -HW))
    ax.add_patch(mpatches.Polygon(head, closed=True, fc=RSC, ec=C_OUT, lw=1.2, zorder=9))
    # snapped-off mandrel stub at the head center (open-end rivet — DP8010 seals the bore)
    ax.plot(*zip(T(g, 0), T(g + HH + d * 0.12, 0)), color=C_OUT, lw=0.7, zorder=10)
    bb, br = -g - d * 0.22, d * 0.55
    blind = [T(-g, d * 0.6)]
    for kk in range(13):
        a = math.pi * (0.5 - kk / 12.0)
        blind.append(T(bb - br * math.cos(a), d * 0.9 * math.sin(a)))
    blind.append(T(-g, -d * 0.6))
    ax.add_patch(mpatches.Polygon(blind, closed=True, fc=RSC, ec=C_OUT, lw=1.2, zorder=9))


def tube_rect(ax, x, y, w, h, wall, *, fc=C_STEEL, lw=1.4, zorder=6):
    """RHS/SHS tube shown in CUT cross-section — wall material filled, bore void (BG).
    x,y = outer corner; w,h = outer size; wall = wall thickness."""
    draw_rect(ax, x, y, w, h, fc=fc, lw=lw, zorder=zorder)                                  # outer (wall)
    draw_rect(ax, x + wall, y + wall, w - 2 * wall, h - 2 * wall, fc=BG, lw=lw * 0.7, zorder=zorder)  # bore (hollow)


def l_angle(ax, cx, cz, leg_x, leg_z, t, *, fc=C_ALUM, lw=1.4, zorder=5):
    """L-angle (equal/unequal) in section as ONE continuous polygon — a single extrusion, NOT two
    overlapping plates. (cx,cz) = the OUTER corner where the two outer faces meet; `leg_x`/`leg_z` =
    signed leg lengths (sign = direction the leg runs); `t` = leg wall thickness."""
    sx = 1 if leg_x >= 0 else -1
    sz = 1 if leg_z >= 0 else -1
    ax.add_patch(mpatches.Polygon([
        (cx, cz), (cx + leg_x, cz), (cx + leg_x, cz + sz * t),
        (cx + sx * t, cz + sz * t), (cx + sx * t, cz + leg_z), (cx, cz + leg_z)],
        closed=True, fc=fc, ec=C_OUT, lw=lw, zorder=zorder))


def hollow_beam_long(ax, x, z, w, h, wall, near, *, fc=C_STEEL, lw=1.4, zorder=4, breaks=True, open_ends=()):
    """RHS/SHS shown in LONGITUDINAL section (cut along its length) — the two walls the cut passes
    through read as solid bands, the bore between is void (BG). x,z = outer corner; w,h = drawn size;
    `wall` = wall thickness; `near` in {'bottom','top','left','right'} = which wall faces the viewer/joint.
    `open_ends` = a set of sides ('left','right','top','bottom') drawn WITHOUT an end cap — so the hollow
    reads as an open / cut tube end (not a closed box). `breaks` adds end break-marks on the capped ends."""
    horiz = near in ("bottom", "top")
    draw_rect(ax, x + wall, z + wall, w - 2 * wall, h - 2 * wall, fc=BG, lw=0, zorder=zorder)  # hollow bore (void)
    if horiz:                                                                                # near = top/bottom → horizontal wall bands
        draw_rect(ax, x, z, w, wall, fc=fc, lw=lw, zorder=zorder + 1)                         # bottom wall (full length)
        draw_rect(ax, x, z + h - wall, w, wall, fc=fc, lw=lw, zorder=zorder + 1)              # top wall
        if "left" not in open_ends:  draw_rect(ax, x, z, wall, h, fc=fc, lw=lw, zorder=zorder + 1)          # left end cap
        if "right" not in open_ends: draw_rect(ax, x + w - wall, z, wall, h, fc=fc, lw=lw, zorder=zorder + 1)  # right end cap
    else:                                                                                    # near = left/right → vertical wall bands
        draw_rect(ax, x, z, wall, h, fc=fc, lw=lw, zorder=zorder + 1)                         # left wall
        draw_rect(ax, x + w - wall, z, wall, h, fc=fc, lw=lw, zorder=zorder + 1)              # right wall
        if "bottom" not in open_ends: draw_rect(ax, x, z, w, wall, fc=fc, lw=lw, zorder=zorder + 1)          # bottom end cap
        if "top" not in open_ends:    draw_rect(ax, x, z + h - wall, w, wall, fc=fc, lw=lw, zorder=zorder + 1)  # top end cap
    if breaks:                                                                              # capped ends that continue past the crop
        if horiz:
            for bx in (x, x + w):
                if ("left" if bx == x else "right") in open_ends:
                    continue
                ax.plot([bx - 4, bx + 4, bx - 4], [z + wall, z + h / 2, z + h - wall],
                        color=C_OUT, lw=0.8, zorder=zorder + 3, solid_capstyle="round")
        else:
            for bz in (z, z + h):
                if ("bottom" if bz == z else "top") in open_ends:
                    continue
                ax.plot([x + wall, x + w / 2, x + w - wall], [bz - 4, bz + 4, bz - 4],
                        color=C_OUT, lw=0.8, zorder=zorder + 3, solid_capstyle="round")


def draw_bolt(ax, cx, cz, length, *, d=10, vertical=True, head=-1, end="nut", csk=False, wall=None, zb=10):
    """Bolt in section — the project convention (cf. corner-gimbal bolt()): a filled shank
    with a wider HEAD at the `head` end and, at the far end, a hex NUT / rivet-nut / tapped
    thread. cx,cz = shank mid; `length` = grip along the axis; d = nominal Ø (drawn).
    head = -1 → head at the −axis end (below/left); +1 → +axis end.
    csk = True → flush COUNTERSUNK head (tapered flat head recessed into the joined face),
    e.g. an Al cap into a steel flange; else a protruding hex head.
    end: 'nut' plain hex nut · 'rivnut' rivet-nut / blind threaded insert (flanged sleeve set in the
    wall from outside) · 'tapped' into a tapped hole (no nut)."""
    SHK, HN = "#8A8F98", C_STEEL
    hh, hw = d * 0.6, d * 1.9                              # head/nut along-axis / across
    g = length / 2

    def rect(u0, u1, v0, v1, **kw):                       # (along-axis u, across v) → x/z
        if vertical:
            ax.add_patch(mpatches.Rectangle((cx + v0, cz + u0), v1 - v0, u1 - u0, **kw))
        else:
            ax.add_patch(mpatches.Rectangle((cx + u0, cz + v0), u1 - u0, v1 - v0, **kw))

    def pmap(u, v):                                        # (along-axis u, across v) → point
        return (cx + v, cz + u) if vertical else (cx + u, cz + v)
    hu = -g if head < 0 else g                                                             # head end (outer face)
    fu = g if head < 0 else -g                                                             # far (thread) end
    if csk:                                               # flush countersunk bolt — ONE continuous shape + color
        into = 1 if head < 0 else -1                      # +axis into the joint for a head-below bolt
        cw = hw * 0.85
        tu = hu + into * hh * 1.4                          # where the flared head meets the shank
        pts = [pmap(hu, -cw / 2), pmap(hu, cw / 2), pmap(tu, d / 2),   # flared flat head → taper …
               pmap(fu, d / 2), pmap(fu, -d / 2), pmap(tu, -d / 2)]    # … → shank to the far end
        ax.add_patch(mpatches.Polygon(pts, closed=True, fc=SHK, ec=C_OUT, lw=0.9, zorder=zb))
    else:
        rect(-g, g, -d / 2, d / 2, fc=SHK, ec=C_OUT, lw=0.8, zorder=zb)                    # shank
        rect(hu - (hh if head < 0 else 0), hu + (0 if head < 0 else hh), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)                                       # protruding hex head
    if end == "nut":
        rect(fu - (0 if head < 0 else hh), fu + (hh if head < 0 else 0), -hw / 2, hw / 2,
             fc=HN, ec=C_OUT, lw=0.9, zorder=zb + 1)                                       # hex nut
    elif end == "rivnut":                              # rivet-nut / blind threaded insert. The BARREL is
        # aligned with (spans) the wall thickness `wall`; a low PANCAKE head (same profile as the blind-rivet
        # factory head) seats on the INNER (bore-side) edge; the bolt threads up into it. Distinct BRONZE so
        # it reads apart from the silver blind rivets. `wall` = the drawn metal thickness the barrel occupies.
        RN = "#A8763A"
        into = 1 if head < 0 else -1                   # +axis = through the wall, away from the bolt head
        wt = wall if wall is not None else hh          # wall thickness the barrel spans
        hp = fu + into * wt                            # inner (bore-side) edge = the dotted metal-thickness line
        rect(fu, hp, -hw * 0.44, hw * 0.44, fc=RN, ec=C_OUT, lw=0.8, zorder=zb + 1)   # barrel — aligned with the wall thickness
        rect(fu, hp, -d * 0.48, d * 0.48, fc=SHK, ec="none", zorder=zb + 2)           # bolt threaded up inside the barrel
        HWr, HHr = d * 0.95, d * 0.42                                                 # low pancake head on the inner edge (bore side)
        dome = [pmap(hp, HWr)]
        for kk in range(13):
            a = math.pi * (0.5 - kk / 12.0)
            dome.append(pmap(hp + into * HHr * math.cos(a), HWr * math.sin(a)))
        dome.append(pmap(hp, -HWr))
        ax.add_patch(mpatches.Polygon(dome, closed=True, fc=RN, ec=C_OUT, lw=0.9, zorder=zb + 3))


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 1 — General Arrangement
# Vertical section on the drum axis (view looks along +Yd):
#   horizontal axis = X depth (exterior → interior), vertical axis = Z height.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet1():
    # ── Key positions in mm (all from constants) ─────────────────────────────
    X_AX = DRUM_CX                       # drum axis X (= -420)
    HO_L = X_AX - LT_HOUSING_R           # housing outer, exterior side
    HO_R = X_AX + LT_HOUSING_R           # housing outer, interior side
    HI_L = HO_L + LT_HOUSING_T           # housing inner (bore) faces
    HI_R = HO_R - LT_HOUSING_T
    DO_L = X_AX - LT_DRUM_OR             # drum shell outer faces
    DO_R = X_AX + LT_DRUM_OR
    DI_L = DO_L + LT_DRUM_T              # drum shell inner faces
    DI_R = DO_R - LT_DRUM_T

    # Z scheme reconciled with Sheet 8: the drum HANGS from a bearing ABOVE its
    # top cap (below the top axle beam); the fixed housing spans beam-to-beam; the
    # lower bearing floats above the bottom beam.
    Z_DBOT, Z_DTOP = LT_DRUM_Z_BOT, DRUM_H_LT     # drum caps: bottom-cap underside · top-cap top
    Z_BOT, Z_TOP = Z_DBOT, Z_DTOP                 # aliases used by the dimensions below
    Z_HBOT, Z_HTOP = LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP   # fixed housing skin (beam inner faces)
    Z_TBM0, Z_TBM1 = LT_TBEAM_Z0, LT_CAGE_TOP     # top axle beam
    Z_BBM0, Z_BBM1 = LT_CAGE_BOT, LT_BBEAM_Z1     # bottom axle beam (50×40 RHS)
    Z_CAP_B = Z_DBOT + LT_CAP_BOT_T               # bottom cap inner face
    Z_CAP_T = Z_DTOP - LT_CAP_TOP_T               # top cap inner face
    z_ubrg = Z_DTOP + LT_BRG_STANDOFF             # upper bearing bottom — above the top cap
    z_lbrg = LT_LBRG_Z0                           # lower bearing bottom — below the bottom cap

    # ── Data window → figure size (aspect equal, mm units) ───────────────────
    PAD_L, PAD_R = 720, 1560
    PAD_B, PAD_T = 560, 540
    X_LO, X_HI = HO_L - PAD_L, HO_R + PAD_R
    Z_FLOOR_BOT, Z_HI = 0 - PAD_B, Z_TOP + PAD_T
    TB_BAND = 320                                  # clear band below the floor for the in-axes title block
    Z_LO = Z_FLOOR_BOT - TB_BAND

    FIG_H = 13.0
    FIG_W = FIG_H * (X_HI - X_LO) / (Z_HI - Z_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Environment zones + floor ────────────────────────────────────────────
    draw_rect(ax, X_LO, Z_FLOOR_BOT, HO_L - X_LO, Z_HI - Z_FLOOR_BOT, fc="#EEF2F8", color="none", zorder=1)
    ax.text((X_LO + HO_L) / 2, Z_TOP, "EXTERIOR", color="#5060A0", fontsize=10,
            ha="center", va="center", fontweight="bold", alpha=0.55, **FONT, zorder=15)
    draw_rect(ax, HO_R, Z_FLOOR_BOT, X_HI - HO_R, Z_HI - Z_FLOOR_BOT, fc="#EEF6EE", color="none", zorder=1)
    ax.text(X_HI - 340, 300, "INTERIOR\n(DARKROOM / WALKWAY)", color="#407040",
            fontsize=9, ha="center", va="center", fontweight="bold", alpha=0.55,
            **FONT, zorder=15)
    draw_rect(ax, X_LO, -PAD_B, X_HI - X_LO, PAD_B, fc="#D8D0C0", color="none", zorder=1)
    ax.plot([X_LO, X_HI], [0, 0], color=C_OUT, lw=1.6, zorder=4)
    ax.text(X_LO + 30, -430, "FLOOR LEVEL", ha="left", va="center",
            fontsize=7.5, color=C_DIM, **FONT, zorder=15)

    # ── Fixed housing walls (Ø800, 5mm (3/16in) UV-HDPE) — spans beam-to-beam ─────────
    # The section runs through both housing openings: only the sill + header bands that close them are cut.
    z_sill, z_head = Z_HBOT + LT_SILL_H, Z_HTOP - LT_HEADER_H
    for x0 in (HO_L, HI_R):
        for z0, z1 in ((LT_CAGE_BOT, z_sill), (z_head, LT_CAGE_TOP)):
            draw_rect(ax, x0, z0, LT_HOUSING_T, z1 - z0, fc="#DDE4EC", lw=1.4, zorder=5)
    for x_, zf in ((HO_L - 28, 0.66), (HO_R + 28, 0.22)):
        ax.text(x_, z_sill + zf * (z_head - z_sill), f"{LT_OPENING_DEG}° HOUSING OPENING", rotation=90, ha="center", va="center",
                fontsize=6.5, color=C_DIM, **FONT, zorder=15)
    ax.text(DO_L + 40, (z_sill + z_head) / 2, f"DRUM OPENING ({LT_OPENING_DEG}°), turned to the exterior", rotation=90, ha="center",
            va="center", fontsize=6.5, color=C_DIM, **FONT, zorder=15)
    leader(ax, HO_L + LT_HOUSING_T / 2, z_head + LT_HEADER_H / 6,
           HO_L - 320, z_head - 1.7 * LT_HEADER_H,
           f"FIXED HOUSING\n{fmt_dia(DRUM_D)} · {fmt_mm(LT_HOUSING_T)} (3/16in)\nUV-HDPE, sill + header\nbands cut here",
           fs=7, color=C_OUT, ha="center", arrow_style="->", font=FONT)

    # ── Rotating drum shell (Ø864, 1/8in HDPE) ───────────────────────────────
    draw_rect(ax, DI_R, Z_DBOT, LT_DRUM_T, Z_DTOP - Z_DBOT, fc=C_LT_DRUM, lw=1.4, zorder=6)     # cut on the interior side only
    z_drum_lbl = Z_DBOT + 0.66 * (Z_DTOP - Z_DBOT)
    leader(ax, DO_R - LT_DRUM_T / 2, z_drum_lbl,
           HO_R + 250, z_drum_lbl,
           f"ROTATING DRUM\nØ{2 * LT_DRUM_OR} · {fmt_in(LT_DRUM_T)} HDPE\nsingle {LT_OPENING_DEG}° opening",
           fs=7, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── End caps — metal hub discs (both 8mm 6061-T6 Al) ─────────────────────
    cap_x0 = X_AX - LT_CAP_OD / 2
    draw_rect(ax, cap_x0, Z_DTOP - LT_CAP_TOP_T, LT_CAP_OD, LT_CAP_TOP_T, fc=C_ALUM, lw=1.2, zorder=7)  # top cap
    draw_rect(ax, cap_x0, Z_DBOT, LT_CAP_OD, LT_CAP_BOT_T, fc=C_ALUM, lw=1.2, zorder=7)                 # bottom cap

    # ── Drum cage rails, drum-end foam seals (cut) + mullion ties, rim angles (hidden) ──
    for xr in (DRUM_CAGE_X0, DRUM_CAGE_X1 - LT_FRAME_RHS):
        for zr in (LT_CAGE_BOT, LT_CAGE_TOP - LT_FRAME_RHS):
            draw_rect(ax, xr, zr, LT_FRAME_RHS, LT_FRAME_RHS, fc=C_STEEL, lw=1.2, zorder=4)
            draw_rect(ax, xr + LT_FRAME_T, zr + LT_FRAME_T, LT_FRAME_RHS - 2 * LT_FRAME_T, LT_FRAME_RHS - 2 * LT_FRAME_T, fc=BG, lw=0.8, zorder=4)
    for sg in (-1, 1):
        xl, xu = X_AX + sg * LT_TIE_X0, X_AX + sg * (LT_TIE_X1 - LT_TIE_T)
        for zr, d in ((LT_CAGE_BOT + LT_FRAME_RHS, 1), (LT_CAGE_TOP - LT_FRAME_RHS, -1)):   # mullion ties, behind the housing skin
            for x0, w_, h_ in ((xl, LT_TIE_LEG, LT_TIE_T), (xu, LT_TIE_T, LT_TIE_LEG)):
                ax.add_patch(mpatches.Rectangle((x0, zr), sg * w_, d * h_, fill=False, ec=C_CL, lw=0.9, ls=(0, (2, 1.5)), zorder=12))
        for zs in (Z_DBOT, Z_DTOP - LT_END_SEAL_W):
            draw_rect(ax, HI_L if sg < 0 else DO_R, zs, LT_RUN_GAP, LT_END_SEAL_W, fc="#1A1A1A", lw=0.6, zorder=6)
    for zc, sg in ((Z_CAP_T, -1), (Z_CAP_B, 1)):                                            # behind the stile, which stands in their gap
        for w_, h_ in ((LT_RIM_LEG, LT_RIM_T), (LT_RIM_T, LT_RIM_LEG)):
            ax.add_patch(mpatches.Rectangle((X_AX + RIM_R - w_, min(zc, zc + sg * h_)), w_, h_, fill=False, ec="#2060A0", lw=0.9,
                                            ls=(0, (2, 1.5)), zorder=12))
    leader(ax, X_AX + RIM_R, Z_CAP_B + LT_RIM_LEG, HO_R + 250, Z_CAP_B + 4 * LT_RIM_LEG,
           f"RIM ANGLE (hidden): a {fmt_mm(LT_RIM_STILE_GAP)} gap\nlets the stile through — Sheet 4", fs=6.2, color=C_CL, ha="left",
           arrow_style="->", font=FONT)
    leader(ax, DRUM_CAGE_X1, LT_CAGE_BOT + LT_FRAME_RHS / 2, HO_R + 250, LT_CAGE_BOT + LT_FRAME_RHS / 2,
           f"DRUM CAGE RAIL {fmt_tube(LT_FRAME_RHS, LT_FRAME_RHS, LT_FRAME_T)}", fs=6, color=C_DIM, ha="left", arrow_style="->", font=FONT)
    leader(ax, X_AX + LT_TIE_X1, LT_CAGE_BOT + LT_FRAME_RHS + LT_TIE_T / 2, HO_R + 250, LT_CAGE_BOT / 2,
           f"MULLION TIE (hidden) {fmt_shape(LT_TIE_LEG, LT_TIE_LEG, LT_TIE_T)}\naluminum (Sheets 8 + 9)", fs=6, color=C_CL, ha="left",
           arrow_style="->", font=FONT)
    leader(ax, HI_L + LT_RUN_GAP / 2, Z_DBOT + LT_END_SEAL_W, HO_L - 90, Z_DBOT + 4 * LT_END_SEAL_W,
           "DRUM-END FOAM SEAL (Sheet 7)", fs=6, color=C_DIM, ha="right", arrow_style="->", font=FONT)

    # ── Rotation axis ─────────────────────────────────────────────────────────
    draw_cl_v(ax, X_AX, Z_FLOOR_BOT + 120, Z_HI - 120)   # drum rotation axis

    # ── Axle beams (top + bottom) + Ø240 mount plates + bearing ring/collar ──
    #    (the drum HANGS from the upper bearing seated below the top beam — Sheet 8)
    # This section looks ALONG the beam axis (Yd), so each 50×50 RHS beam reads END-ON: a small
    # hollow square on the far-wider Ø240 mount plate (Sheet 8 shows the full 962mm Yd span).
    _BW, _BT = LT_AXLE_BEAM_W, LT_AXLE_BEAM_T
    for zb0, zb1 in ((Z_TBM0, Z_TBM1), (Z_BBM0, Z_BBM1)):
        draw_rect(ax, X_AX - _BW / 2, zb0, _BW, zb1 - zb0, fc=C_STEEL, lw=1.2, zorder=4)                       # RHS outer (cut end-on)
        draw_rect(ax, X_AX - _BW / 2 + _BT, zb0 + _BT, _BW - 2 * _BT, (zb1 - zb0) - 2 * _BT, fc=BG, lw=0.8, zorder=4)  # hollow bore
    draw_rect(ax, X_AX - LT_BRG_PLATE_OD / 2, LT_TBEAM_Z0 - LT_BRG_PLATE_T, LT_BRG_PLATE_OD, LT_BRG_PLATE_T, fc=C_STEEL, lw=1.0, zorder=5)  # top mount plate
    draw_rect(ax, X_AX - LT_BRG_PLATE_OD / 2, LT_BBEAM_Z1, LT_BRG_PLATE_OD, LT_BRG_PLATE_T, fc=C_STEEL, lw=1.0, zorder=5)          # bottom mount plate
    draw_rect(ax, X_AX - LT_TOPRING_OD / 2, LT_TOPRING_Z0, LT_TOPRING_OD, LT_TOPRING_H, fc=C_ALUM, lw=1.0, zorder=6)   # upper Al ring
    draw_rect(ax, X_AX - LT_COLLAR_OD / 2, LT_COLLAR_Z0, LT_COLLAR_OD, LT_COLLAR_H, fc=C_STEEL, lw=1.0, zorder=6)     # lower steel collar

    # ── SKF 6215 bearings (upper ABOVE the cap · lower BELOW the cap) ──────────
    for z_brg in (z_ubrg, z_lbrg):
        draw_rect(ax, X_AX - LT_BRG_OD / 2, z_brg, LT_BRG_OD, LT_BRG_W, fc="#9BA0A8", lw=1.0, zorder=7)
        draw_rect(ax, X_AX - LT_BRG_BORE / 2, z_brg, LT_BRG_BORE, LT_BRG_W, fc="white", lw=0.8, zorder=8)
    # Steel stub-shaft FLANGE on each cap (CSK-bolted), nested in the ring/collar bore → the Ø75 shaft
    # rises FROM the flange through the bearing (matches the Sheet 5/6 hub).
    _FL = LT_STUB_FLANGE_T
    draw_rect(ax, X_AX - LT_STUB_FLANGE_OD / 2, Z_DTOP, LT_STUB_FLANGE_OD, _FL, fc=C_STEEL, lw=1.1, zorder=9)          # top flange
    draw_rect(ax, X_AX - LT_BRG_BORE / 2, Z_DTOP + _FL, LT_BRG_BORE,
              (z_ubrg + LT_BRG_W) - (Z_DTOP + _FL), fc=C_STEEL, lw=1.0, zorder=10)             # upper Ø75 shaft (flange → bearing top)
    draw_rect(ax, X_AX - LT_BRG_BORE / 2, Z_DBOT - LT_STUB_BOT_L, LT_BRG_BORE,
              LT_STUB_BOT_L, fc=C_STEEL, lw=1.0, zorder=10)                                     # lower Ø75 shaft (bearing → flange)
    draw_rect(ax, X_AX - LT_RETAINER_OD / 2, z_ubrg + LT_BRG_W, LT_RETAINER_OD, LT_RETAINER_T, fc="#9AA0A8", lw=0.9, zorder=11)
    leader(ax, X_AX - LT_BRG_OD / 2, z_ubrg + LT_BRG_W / 2,
           HO_L - 490, Z_TBM1 + 150,
           f"UPPER: {fmt_stock(LT_CAP_TOP_T)} Al cap → {fmt_dia(LT_STUB_FLANGE_OD)} steel flange →\n{fmt_dia(LT_BRG_BORE)} stub shaft → "
           f"SKF 6215-2RS1 C3 ({fmt_dia(LT_BRG_BORE)} bore)\nHANGS below the top beam · hard-anodized\nAl ring, {RING_SCREWS} flat head · {fmt_dia(LT_RETAINER_OD)} end-retainer plate",
           fs=6, color=C_OUT, ha="center", arrow_style="->", font=FONT)
    leader(ax, X_AX - LT_BRG_OD / 2, z_lbrg + LT_BRG_W / 2,
           X_LO + 475, -135,
           f"LOWER: {fmt_stock(LT_CAP_BOT_T)} Al cap → plain {fmt_dia(LT_BRG_BORE)} stub (no flange: {fmt_dia(LT_LSTUB_SPIGOT_D)} spigot + {LSTUB_BOLTS} CSK) →\n"
           f"SKF 6215-2RS1 C3 FLOATS above the bottom beam · steel collar, {COLLAR_SCREWS} flat head",
           fs=6, color=C_OUT, ha="center", arrow_style="->", font=FONT, lbl_bg=True)
    leader(ax, X_AX, z_ubrg + LT_BRG_W + LT_BRG_PLATE_T / 2 + 30,
           HO_L - 275, Z_TBM1 + 370,
           f"TOP AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} (end-on)\non the {fmt_dia(LT_BRG_PLATE_OD)} mount plate\n(spans Yd — full span on Sheet 8)",
           fs=6, color=C_DIM, ha="center", arrow_style="->", font=FONT)

    # ── Grab rail on a STEEL STILE spanning the two caps — the pull load goes into the
    # structural Al caps, NOT the thin HDPE drum wall. (interior side of the bore) ───
    stile_x = DI_R - LT_HANDLE_STILE_W                                     # stile just off the interior wall
    draw_rect(ax, stile_x, Z_CAP_B, LT_HANDLE_STILE_W, Z_CAP_T - Z_CAP_B, fc=C_STEEL, lw=1.2, zorder=6)   # handle stile (cap→cap)
    for zc, hd_ in ((Z_CAP_T, -1), (Z_CAP_B, 1)):                                               # stile-end tapped plug + CSK cap bolt
        draw_rect(ax, stile_x + LT_HANDLE_STILE_T, min(zc, zc + hd_ * LT_HANDLE_STILE_PLUG_H), LT_HANDLE_STILE_W - 2 * LT_HANDLE_STILE_T, LT_HANDLE_STILE_PLUG_H,
                  fc="#9AA0A8", lw=0.8, zorder=7)                                                 # solid tapped plug in tube end
        draw_bolt(ax, stile_x + LT_HANDLE_STILE_W / 2, zc + hd_ * (LT_HANDLE_STILE_BOLT_ENGAGE - LT_CAP_TOP_T) / 2,
                  LT_CAP_TOP_T + LT_HANDLE_STILE_BOLT_ENGAGE, d=10, head=int(-hd_), end="tapped", csk=True, zb=8)  # M10 CSK from the cap outside face → plug
    leader(ax, stile_x + LT_HANDLE_STILE_W / 2, Z_CAP_T + 4, HO_R + 130, Z_CAP_T + 20,
           f"STILE → CAP: M10×{LT_STILE_SCREW_L} countersunk\nscrew through each cap into a\nblind-tapped plug in the RHS\nend (+ 2× M6 set screws per\nplug, 4 in all) — Sheet 11", fs=6.0, color=C_DIM,
           ha="left", arrow_style="->", font=FONT)
    GX = stile_x - HP_PULL_HANDLE_STANDOFF                                       # grip standoff, inboard of the stile
    GZ0, GZ1 = LT_DRUM_HANDLE_Z - HP_PULL_HANDLE_L / 2, LT_DRUM_HANDLE_Z + HP_PULL_HANDLE_L / 2
    hd = HP_PULL_HANDLE_BAR_D
    tbs_drawing.pull_handle_1871a65(ax, lambda u, w: (stile_x - u, LT_DRUM_HANDLE_Z + w), view="side", zorder=8, fc="#C9CCD2")   # flat end tabs, 2 screws each into rivnuts
    leader(ax, GX - hd / 2, LT_DRUM_HANDLE_Z + HP_PULL_HANDLE_L * 0.1, 670, LT_DRUM_HANDLE_Z - 320,
           f"PULL HANDLE — off-the-shelf 12\" round pull handle\n(McMaster 1871A65, Ø0.5\" bent rod, flat end tabs)\n— 4× M6 into rivnuts, 2 per tab, in a steel\nSTILE ({fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} steel RHS)\nthat spans + bolts to the two Al caps — pull load\ninto the caps · see MOUNT DETAIL",
           fs=6.5, color=C_OUT, ha="center", arrow_style="->", font=FONT)
    draw_dim_v(ax, GX - hd / 2 - 55, GZ0, GZ1, f"{fmt_stock(HP_PULL_HANDLE_L)} handle", fs=6.5, font=FONT)
    z_so = GZ1 + 75                                                        # standoff dim line; its label sits clear of the housing wall
    draw_dim_h(ax, GX, stile_x, z_so, "", fs=6.5, font=FONT)
    ax.text(stile_x - 10, z_so + 10, f"{fmt_stock(HP_PULL_HANDLE_STANDOFF)}\nstandoff", ha="right", va="bottom",
            fontsize=6.5, color=C_DIM, **FONT, zorder=15)
    draw_dim_v(ax, GX - hd / 2 - 150, Z_CAP_B, LT_DRUM_HANDLE_Z, f"{fmt_mm(LT_DRUM_HANDLE_Z - Z_CAP_B)}\n(cap inner edge → grip CL)", fs=6.5, font=FONT)

    # Drum lock: the plunger sits on the axle-beam line, behind the section plane → hidden outline
    # projected onto the axis (knob in its rest notch on the drum floor).
    _k0 = Z_CAP_B + LT_TLOCK_KNOB_TOP - LT_TLOCK_KNOB_L
    for zz, ww, hh in ((Z_CAP_B, LT_TLOCK_COLLAR_D, LT_TLOCK_COLLAR_T),
                       (Z_CAP_B + LT_TLOCK_COLLAR_T, LT_TLOCK_NECK_D, _k0 - Z_CAP_B - LT_TLOCK_COLLAR_T),
                       (_k0, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_L)):
        ax.add_patch(mpatches.Rectangle((X_AX - ww / 2, zz), ww, hh, fill=False, ec="#A03020", lw=0.9, ls=(0, (2, 1.5)), zorder=9))
    leader(ax, X_AX - LT_TLOCK_KNOB_D / 2, Z_CAP_B + LT_TLOCK_KNOB_TOP - 4, HO_L - 100, 130,
           f"DRUM LOCK (hidden — on the axle-beam line,\nR{fmt_mm(LT_TLOCK_R)} off the axis): retractable plunger in the bottom cap,\nreceiver block each side on the bottom beam — Sheet 8 DETAIL L",
           fs=6.0, color="#A03020", ha="right", arrow_style="->", font=FONT)

    # (The pull-handle mount detail — handle → stile → cap plug joint — is drawn to scale on its
    #  own Sheet 11; the GA above shows only the assembled arrangement + a reference.)
    ax.text(HO_R + 580, 950, "PULL-HANDLE MOUNT — see SHEET 11\n(handle → stile → cap · plug joint, to scale)",
            ha="center", va="center", fontsize=7.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_h(ax, HO_L, HO_R, Z_TOP + 300, f"{fmt_dia(DRUM_D)} HOUSING OD", fs=7, font=FONT)
    draw_dim_v(ax, HO_L - 600, Z_CAP_B, Z_CAP_T,
               f"{fmt_mm(LT_DRUM_CLEAR_H)} CLEAR", fs=7, font=FONT)
    draw_dim_v(ax, X_HI - 160, 0, Z_TOP, f"{fmt_mm(DRUM_H_LT)} TOP AFF", fs=7, right=True, font=FONT)
    leader(ax, (DO_R + HI_R) / 2, z_head + LT_HEADER_H / 6,
           HO_R + 250, z_head - 2 * LT_HEADER_H,
           f"≈{fmt_mm(LT_RUN_GAP)} radial running gap\n(drum OD → housing bore; sealed — Sheet 7)",
           fs=6.5, color=C_DIM, ha="left", arrow_style="->", font=FONT)

    # ── Inset plan (schematic): opening orientation ──────────────────────────
    px, pz, pr = X_HI - 520, Z_TOP + 180, 300
    draw_circle(ax, px, pz, pr, lw=1.4, color=C_OUT, zorder=6)
    draw_circle(ax, px, pz, pr * (LT_DRUM_OR / LT_HOUSING_R), lw=1.0,
                color=C_DIM, ls="--", zorder=6)
    for t0, col in ((180 - LT_OPENING_DEG / 2, "#5060A0"),
                    (-LT_OPENING_DEG / 2, "#407040")):
        ax.add_patch(mpatches.Wedge((px, pz), pr, t0, t0 + LT_OPENING_DEG,
                                    width=pr * 0.16, fc=col, ec=C_OUT, lw=0.6,
                                    alpha=0.75, zorder=7))
    ax.text(px - pr - 30, pz, "EXT", ha="right", va="center", fontsize=6.5,
            color="#5060A0", **FONT, zorder=15)
    ax.text(px + pr + 30, pz, "INT", ha="left", va="center", fontsize=6.5,
            color="#407040", **FONT, zorder=15)
    ax.text(px, pz - pr - 60,
            f"PLAN (schematic) — two {LT_OPENING_DEG}° openings\n180° apart · detail Sheets 2 & 3",
            ha="center", va="top", fontsize=6.5, color=C_DIM, **FONT, zorder=15)

    title_block(ax, f"SHEET 1 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="GENERAL ARRANGEMENT — VERTICAL SECTION ON DRUM AXIS",
                scale_note="ALL DIMS IN mm", doc_id="TBS-001 · Revolving Light-Trap",
                height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet1.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet1.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Housing cut sheet (flat pattern) — TWO ARC PANELS + band pieces
# The housing is NOT a welded tube: it is two 100° UV-HDPE arc panels that slide into the four
# opening-edge H-mullions (SHEET 9), with the sill/header band pieces glued/riveted across each
# opening. No seam. Each panel developed flat = arc length × height.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet2():
    R = LT_HOUSING_R
    PANEL_DEG = 180 - LT_OPENING_DEG                      # each solid-arc panel
    PW = round((PANEL_DEG / 360.0) * 2 * math.pi * R - 2 * LT_PANEL_INSET)     # panel developed width, cut to whole mm
    BW = round((LT_OPENING_DEG / 360.0) * 2 * math.pi * R - 2 * LT_PANEL_INSET)   # opening / band developed width, cut to whole mm
    HOUSING_H = LT_HOUSING_Z_TOP - LT_HOUSING_Z_BOT       # beam inner faces (panel z datum = LT_HOUSING_Z_BOT)
    EXT_BOT = LT_HOUSING_Z_BOT - LT_CAGE_BOT              # down to the bottom-beam outer face
    EXT_TOP = LT_CAGE_TOP - LT_HOUSING_Z_TOP              # up to the top-beam outer face
    FULL_H = HOUSING_H + EXT_BOT + EXT_TOP                # beam outer face → outer face
    SILL_H, HEADER_H = LT_SILL_H, LT_HEADER_H
    ntw = LT_BEAM_NOTCH_W                                 # axle-beam notch (developed), cut to whole mm
    zb0, zt1 = -EXT_BOT, HOUSING_H + EXT_TOP              # blank bottom / top
    RV_N = LT_HOUSING_RIVETS_PER_ARC
    RV_ZB, RV_ZT = LT_HOUSING_RIVET_Z_BOT - LT_HOUSING_Z_BOT, LT_HOUSING_RIVET_Z_TOP - LT_HOUSING_Z_BOT   # rivet rows (panel z)
    RV_P = PW / RV_N                                      # developed rivet pitch (half-pitch margins clear the H-mullions)

    GAP = 520
    pAx, pBx = 0.0, PW + GAP                              # panel A / panel B left x

    # ── figure window ────────────────────────────────────────────────────────
    PAD_L, PAD_R, PAD_B, PAD_T = 470, 300, 1880, 430   # deep bottom pad drops the title block clear of the notes
    X_LO, X_HI = -PAD_L, pBx + PW + PAD_R
    Z_LO, Z_HI = zb0 - PAD_B, zt1 + PAD_T
    FIG_W = 18.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI); ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal"); ax.axis("off")

    def panel(px, label, center_deg, edges):
        draw_rect(ax, px, zb0, PW, FULL_H, fc="#DDE4EC", lw=2.0, zorder=3)
        for zf in (0, HOUSING_H):                                    # inner beam faces (= rivet-ring faces)
            ax.plot([px, px + PW], [zf, zf], color="#8A6A20", lw=1.0, ls=(0, (6, 4)), zorder=6)
        for k in range(RV_N):                                        # rivet rows → the rolled rivet ring behind
            for zr in (RV_ZB, RV_ZT):
                draw_circle(ax, px + RV_P * (k + 0.5), zr, 9, lw=0.8, color="#CC4422", fill=True, fc="#CC4422", zorder=8)
        xc = px + PW / 2                                             # axle-beam notch at the panel center
        for zb, hb in ((zb0, EXT_BOT), (HOUSING_H, EXT_TOP)):
            draw_rect(ax, xc - ntw / 2, zb, ntw, hb, fc="white", lw=1.2, zorder=7)
        ax.text(xc, HOUSING_H * 0.5, f"{label}\nARC PANEL\n{PANEL_DEG}° · center {center_deg}°",
                ha="center", va="center", fontsize=8.5, color=C_OUT, fontweight="bold", **FONT, zorder=15)
        for xe, ed in ((px, edges[0]), (px + PW, edges[1])):        # vertical edges → H-mullions
            ax.plot([xe, xe], [zb0, zt1], color="#5B6E8C", lw=3.2, zorder=6)
            ax.text(xe, zb0 - 70, f"{ed:.0f}°\n→ H-bar", ha="center", va="top", fontsize=6.2,
                    color="#5B6E8C", fontweight="bold", **FONT, zorder=9)
        draw_dim_h(ax, px, px + PW, zt1 + 110, f"{fmt_mm(PW)} ({PANEL_DEG}° arc less {fmt_mm(round(LT_PANEL_INSET, 1))} each edge)", fs=7, font=FONT)
        draw_dim_h(ax, xc - ntw / 2, xc + ntw / 2, zt1 + 40, f"{fmt_mm(ntw)}", fs=5.6, font=FONT)

    panel(pAx, "NEAR-Yd (A)", 90, (90 - PANEL_DEG / 2, 90 + PANEL_DEG / 2))
    xr = pAx + PW + 70                                    # rivet-row heights off the blank edges
    draw_dim_v(ax, xr, zb0, RV_ZB, f"{fmt_mm(round(RV_ZB - zb0, 1))} RIVET ROW", fs=6, right=True, font=FONT)
    draw_dim_v(ax, xr, RV_ZT, zt1, f"{fmt_mm(round(zt1 - RV_ZT, 1))} RIVET ROW", fs=6, right=True, font=FONT)
    zp = RV_ZT - 90                                       # rivet spacing along the developed edge
    for xw in (pAx + RV_P / 2, pAx + RV_P * 1.5):
        ax.plot([xw, xw], [zp, RV_ZT], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    draw_dim_h(ax, pAx, pAx + RV_P / 2, zp, "", fs=6, above=False, font=FONT)
    ax.text(pAx - 15, zp, fmt_mm(round(RV_P / 2, 1)), ha="right", va="center", fontsize=6, color=C_DIM, **FONT, zorder=15)   # outside the panel edge
    draw_dim_h(ax, pAx + RV_P / 2, pAx + RV_P * 1.5, zp, f"{fmt_mm(round(RV_P, 1))} PITCH\n({RV_N}× per edge)", fs=6, font=FONT)
    panel(pBx, "FAR-Yd (B)", 270, (270 - PANEL_DEG / 2, 270 + PANEL_DEG / 2))

    # full-height + extension dims on panel A's left
    draw_dim_v(ax, pAx - 150, zb0, zt1, f"{fmt_mm(FULL_H)} BLANK HT\n(beam outer→outer)", fs=7, font=FONT)
    draw_dim_v(ax, pAx - 330, 0, HOUSING_H, f"{fmt_mm(HOUSING_H)}\n(inner faces)", fs=6, font=FONT)
    ax.text(pAx + PW / 2, zb0 - 150, "(the mid-panel notch clears the axle beam; the panel edges slide into the opening H-mullions)",
            ha="center", va="top", fontsize=6, color=C_DIM, **FONT, zorder=9)

    # ── band pieces (sill + header, glued/riveted, ×2 openings) ──────────────
    byz = zb0 - 720
    ax.text(pAx, byz + HEADER_H + 60, "SILL + HEADER BAND PIECES  (glued/riveted across each opening · ×2 openings)",
            ha="left", va="bottom", fontsize=8, color=TITLE_COL, fontweight="bold", **FONT, zorder=10)
    bx = pAx
    for tag, bh in (("SILL", SILL_H), ("HEADER", HEADER_H)):
        draw_rect(ax, bx, byz, BW, bh, fc="#DDE4EC", lw=1.4, zorder=4)
        for xe in (bx, bx + BW):                                    # band edges slide into the H opening-side slot
            ax.plot([xe, xe], [byz, byz + bh], color="#5B6E8C", lw=2.2, zorder=6)
        ax.text(bx + BW / 2, byz + bh / 2, f"{tag} BAND", ha="center", va="center",
                fontsize=7.5, color=C_OUT, fontweight="bold", **FONT, zorder=9)
        draw_dim_h(ax, bx, bx + BW, byz - 55, f"{fmt_mm(BW)} ({LT_OPENING_DEG}° arc less {fmt_mm(round(LT_PANEL_INSET, 1))} each edge)", fs=6.2, above=False, font=FONT)
        draw_dim_v(ax, bx - 55, byz, byz + bh, f"{fmt_mm(bh)}", fs=6.2, font=FONT)
        bx += BW + 240

    # H-mullion callout
    leader(ax, pBx + PW, zt1 * 0.62, pBx + PW + 190, zt1 * 0.78,
           f"4 EDGES → Al H-MULLION\n(Eagle H-divider; panel slides in\none slot, band in the other · SHEET 9)",
           fs=6.3, color="#5B6E8C", ha="left", arrow_style="->", font=FONT)

    # ── Fabrication notes ────────────────────────────────────────────────────
    notes = [
        "HOUSING SKIN — FABRICATION  (no welded seam — a slide-together kit)",
        f"Material: {fmt_mm(LT_HOUSING_T)} (3/16in) UV-stabilized HDPE sheet (~7 m²).",
        f"1. Cut 2 arc panels {fmt_num(PW)} × {fmt_mm(FULL_H)} ({PANEL_DEG}° each); roll to R{fmt_num(R)}. Cut the center axle-beam "
        f"notch ({fmt_mm(ntw)}) in each, top ({fmt_mm(EXT_TOP)}) + bottom ({fmt_mm(EXT_BOT)}) extension band.",
        f"2. Cut 4 band pieces {fmt_num(BW)} × {SILL_H}/{fmt_mm(HEADER_H)} (sill + header, ×2 openings).",
        f"3. Slide each panel edge into an opening H-mullion (4 total), stopping {fmt_mm(LT_PANEL_WEB_CLR)} short of its web; the {fmt_mm(round(LT_HBAR_SLOT, 1))} slot is close on 3/16in sheet, so try an offcut first and ease the edges if it binds. Glue/rivet the sill + header bands "
        "into the H's opposite slot + across the opening. Rivet the panels' top/bottom rows (red) to the rolled "
        f"steel RIVET RING behind the skin (Sheet 9) — drill #30 through skin + ring leg, {2 * LT_HOUSING_RIVET_N} rivets in all.",
        f"4. LIGHT-SEAL each axle-beam notch (4 total): 3/4in 8694K97 EPDM foam (off the drum-end seal roll's {fmt_in(LT_END_SEAL_W)} band) wrapped round the beam, "
        f"{fmt_mm(LT_BEAM_NOTCH_GAP)} gap each side of the {fmt_in(LT_AXLE_BEAM_W)} beam = {LT_BEAM_NOTCH_SEAL_COMP_CUT * 100:.0f}% compression, + a DP8010/silicone bead — static light-tight seal (the notch is otherwise a light leak).",
        "5. Interior face black-pigmented; exterior UV-stabilized — no primer.",
        "FLAT PATTERN · TRUE DEVELOPED SCALE · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, pAx, byz - 340, 34, fs=7, font=FONT, width=1900, title_color=TITLE_COL)

    title_block(ax, f"SHEET 2 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="HOUSING — CUT SHEET (2 ARC PANELS + BAND PIECES)",
                scale_note="FLAT PATTERN · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet2.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet2.png saved")


def _brush_holder(ax, X, Z, *, bond=False):
    """8813T426 holder + 74405T126 brush, true section ⊥ to the brush. X(mm) across from the brush CL, Z(mm) out from the drum OD."""
    w, fl, ch, hh = LT_WIPER_HOLDER_W, LT_WIPER_HOLDER_FL / 2, LT_WIPER_HOLDER_CH / 2, LT_WIPER_HOLDER_H
    lip = ch - w - 1.5
    ax.add_patch(mpatches.Polygon([(X(u), Z(v)) for u, v in (
        (-fl, 0), (fl, 0), (fl, w), (ch, w), (ch, hh), (lip, hh), (lip, hh - w), (ch - w, hh - w), (ch - w, 2 * w),
        (w - ch, 2 * w), (w - ch, hh - w), (-lip, hh - w), (-lip, hh), (-ch, hh), (-ch, w), (-fl, w))],
        closed=True, fc=C_ALUM, ec=C_OUT, lw=1.0, zorder=6))
    bk = LT_WIPER_BACKING
    ax.add_patch(mpatches.Polygon([(X(u), Z(v)) for u, v in ((-bk / 2, 2 * w), (bk / 2, 2 * w), (bk / 2, 2 * w + bk), (-bk / 2, 2 * w + bk))],
                                  closed=True, fc="#8A8F98", ec=C_OUT, lw=0.9, zorder=7))
    for k in range(7):                                       # bristles cross the gap and lay over on the bore
        u = (k - 3) * bk / 15
        ax.plot([X(u), X(u), X(u + 6)], [Z(2 * w + bk), Z(LT_RUN_GAP), Z(LT_RUN_GAP)], color="#111", lw=0.6, zorder=7)


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Rotating drum shell cut sheet (flat pattern; caps → Sheet 6)
# The 1/8in HDPE C-shell developed flat (single 80° opening → 280° of material),
# plus the two 8mm 6061-T6 Al top/bottom caps with bolted steel stub-shaft hubs.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet3():
    DRUM_OD   = 2 * LT_DRUM_OR
    L_FULL    = math.pi * DRUM_OD                       # full circumference
    W_SHELL   = round((360 - LT_OPENING_DEG) / 360.0 * L_FULL)   # 280° of material — the cut blank, whole mm
    OW        = (LT_OPENING_DEG / 360.0) * L_FULL       # removed opening arc
    SHELL_H   = LT_DRUM_HEIGHT                          # shell laps both caps flush with their outer faces

    # ── Data window → figure size (shell flat pattern only; caps → Sheet 6) ──
    PAD_L, PAD_R, PAD_B, PAD_T = 380, 430, 1520, 430
    X_LO, X_HI = -PAD_L, W_SHELL + PAD_R
    Z_LO, Z_HI = -PAD_B, SHELL_H + PAD_T
    FIG_W = 20.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── Drum C-shell developed blank ─────────────────────────────────────────
    draw_rect(ax, 0, 0, W_SHELL, SHELL_H, fc=C_LT_DRUM, lw=2.0, zorder=3)
    for xe in (0, W_SHELL):                    # the two opening jambs — now capped by a riveted U-channel
        ax.plot([xe, xe], [0, SHELL_H], color="#B08020", lw=3.0, zorder=6)
    # riveted Al U-channel over each drum-opening jamb (2026-09-08) — rivet line inboard of the edge
    RVIN = LT_DRUM_CHAN_RIVET_IN                                 # rivet line inset from the jamb (mid channel leg — see DETAIL)
    R_PITCH = LT_DRUM_CHAN_RIVET_PITCH                           # 120 — round, easy to set out
    nrv = int((SHELL_H - 2 * (LT_DRUM_CHAN_COPE + 2 * LT_RIVET_D)) / R_PITCH)   # whole pitches with the end rivets clear of the coped inner leg
    z_bot = R_EDGE = (SHELL_H - nrv * R_PITCH) / 2               # equal edge distance top + bottom
    z_top = SHELL_H - R_EDGE                                     # first (top) rivet hole
    for xe, sgn in ((0, +1), (W_SHELL, -1)):
        ax.plot([xe + sgn * RVIN, xe + sgn * RVIN], [z_bot, z_top],
                color="#8A6A20", lw=0.8, ls=(0, (6, 4)), zorder=6)
        for i in range(nrv + 1):
            zz = z_top - i * R_PITCH
            ax.add_patch(mpatches.Circle((xe + sgn * RVIN, zz), 0.8 * RVIN, fc="white", ec="#8A6A20", lw=1.0, zorder=7))   # symbol stays on the leg
    # rivet dims — top edge → first hole (top-left), hole-to-hole pitch, last hole → bottom edge (bottom-left)
    draw_dim_v(ax, RVIN - 90, z_top, SHELL_H, f"{fmt_mm(round(R_EDGE, 1))}", fs=6.5, font=FONT)
    draw_dim_v(ax, RVIN - 90, z_top - R_PITCH, z_top, f"{fmt_mm(R_PITCH)}", fs=6.5, font=FONT)
    draw_dim_v(ax, RVIN - 90, 0, z_bot, f"{fmt_mm(round(z_bot, 1))}", fs=6.5, font=FONT)
    # ── Seam: the 280° blank is wider than a 48in sheet → two half-blanks, one per 48 × 96in sheet, butt-welded at mid-arc
    SHEET_W = 48 * 25.4
    SEAM_X = W_SHELL / 2
    assert SEAM_X <= SHEET_W and SHELL_H <= 96 * 25.4
    HOLD_X = [LT_WIPER_END_IN + k * LT_WIPER_SPACING / LT_SHELL_ARC * W_SHELL for k in range(1, LT_WIPER_N - 1)]   # middle brush-holder CLs (Sheet 4)
    SEAM_CLR = min(abs(SEAM_X - xh) for xh in HOLD_X)
    assert SEAM_CLR - LT_WIPER_HOLDER_FL / 2 > 50, "seam under a brush-holder flange"
    for xh in [LT_WIPER_END_IN, *HOLD_X, W_SHELL - LT_WIPER_END_IN]:
        ax.plot([xh, xh], [0, SHELL_H], color="#5A6A7A", lw=0.7, ls=(0, (10, 3, 2, 3)), zorder=5)
    ax.text(HOLD_X[0], SHELL_H - 60, "brush-holder CL\n(Sheet 4)", ha="center", va="top", fontsize=5.8,
            color="#5A6A7A", **FONT, zorder=15, bbox=dict(fc=C_LT_DRUM, ec="none", pad=0.6))
    ax.plot([SEAM_X, SEAM_X], [0, SHELL_H], color=C_OUT, lw=2.2, zorder=7)
    ax.plot([SEAM_X, SEAM_X], [0, SHELL_H], color="white", lw=0.6, ls=(0, (4, 4)), zorder=7.5)
    leader(ax, SEAM_X, SHELL_H * 0.62, SEAM_X + 160, SHELL_H * 0.62,
           "SEAM — EXTRUSION-WELDED BUTT\n(welded flat before rolling;\nbead dressed flush on the OD)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT, lbl_bg=True)
    yd = SHELL_H * 0.20
    for xh in HOLD_X:
        draw_dim_h(ax, min(SEAM_X, xh), max(SEAM_X, xh), yd, f"{fmt_mm(abs(SEAM_X - xh))} to holder CL", fs=6.2, font=FONT, lbl_bg=True)
    draw_dim_h(ax, 0, SEAM_X, SHELL_H + 90, f"HALF-BLANK A {fmt_mm(SEAM_X)}", fs=7, font=FONT)
    draw_dim_h(ax, SEAM_X, W_SHELL, SHELL_H + 90, f"HALF-BLANK B {fmt_mm(W_SHELL - SEAM_X)}", fs=7, font=FONT)
    ax.text(W_SHELL / 4, SHELL_H / 2,
            f"ROTATING DRUM C-SHELL\n{fmt_in(LT_DRUM_T)} HDPE\n"
            f"280° of {fmt_dia(DRUM_OD)} — roll to R{LT_DRUM_OR}",
            ha="center", va="center", fontsize=9, color=C_OUT, fontweight="bold",
            **FONT, zorder=15)
    leader(ax, 0, SHELL_H * 0.30, 150, SHELL_H * 0.30,
           f"OPENING JAMB → riveted Al U-channel\n{fmt_shape(LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T)} + END BRUSH HOLDER — see DETAIL",
           fs=6.5, color="#B08020", ha="left", arrow_style="->", font=FONT, lbl_bg=True)
    leader(ax, W_SHELL, SHELL_H * 0.72, W_SHELL + 250, SHELL_H * 0.80,
           f"OPENING JAMB → riveted Al\nU-channel + end brush holder\n(both edges)", fs=6.5, color="#B08020", ha="center",
           arrow_style="->", font=FONT)

    # ── Dimensions (shell) ───────────────────────────────────────────────────
    draw_dim_h(ax, 0, W_SHELL, SHELL_H + 210,
               f"DEVELOPED WIDTH = 280°·π·{fmt_dia(DRUM_OD)} = {fmt_mm(W_SHELL)}", fs=8, font=FONT)
    draw_dim_v(ax, -160, 0, SHELL_H, f"{fmt_mm(SHELL_H)} SHELL HEIGHT", fs=7.5, font=FONT)
    ax.text(W_SHELL / 2, SHELL_H + 340,
            f"single {LT_OPENING_DEG}° opening removed  ·  arc = {fmt_mm(OW)}",
            ha="center", va="bottom", fontsize=7, color=C_DIM, **FONT, zorder=15)

    # ── DETAIL — drum-opening edge: channel over the end brush holder's flange (enlarged section) ─────
    ddx, ddz, SC = 1180, -340, 12.0                              # jamb edge · drum OD
    def dX(mm): return ddx - SC * mm                             # into the wall from the jamb
    def dZ(mm): return ddz + SC * mm                             # out from the drum OD
    ct, lap, slot = LT_DRUM_CHAN_T, LT_DRUM_CHAN_LAP, LT_DRUM_CHAN_SLOT
    zo = LT_WIPER_HOLDER_W + ct                                  # outer leg's outside face
    zi = zo - LT_DRUM_CHAN_W                                     # inner leg's bore-side face
    fl, brk = LT_WIPER_HOLDER_FL / 2, LT_WIPER_END_IN + LT_WIPER_HOLDER_FL
    def poly(uv, fc, z, lw=1.4):
        ax.add_patch(mpatches.Polygon([(dX(u), dZ(v)) for u, v in uv], closed=True, fc=fc, ec=C_OUT, lw=lw, zorder=z))
    ax.text(dX(brk / 2), dZ(LT_RUN_GAP) + 50, "DETAIL — DRUM-OPENING EDGE + END BRUSH HOLDER  (section · 12:1)",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    poly([(0, 0), (brk, 0), (brk, -LT_DRUM_T), (0, -LT_DRUM_T)], C_LT_DRUM, 5)
    poly([(-ct, zi), (-ct, zo), (lap, zo), (lap, zo - ct), (0, zo - ct), (0, zi + ct), (lap, zi + ct), (lap, zi)], C_ALUM, 5)
    poly([(0, -LT_DRUM_T), (LT_DRUM_FILL_W, -LT_DRUM_T), (LT_DRUM_FILL_W, -LT_DRUM_T - LT_DRUM_FILL_T), (0, -LT_DRUM_T - LT_DRUM_FILL_T)], "#9AA0A8", 6, 0.9)
    _brush_holder(ax, lambda u: dX(LT_WIPER_END_IN + u), dZ)
    ax.plot([dX(LT_WIPER_END_IN - fl), dX(LT_WIPER_END_IN + fl)], [dZ(0)] * 2, color=C_GASKT, lw=3.2, zorder=6)     # DP8010 bond
    ax.plot([dX(-ct), dX(brk)], [dZ(LT_RUN_GAP)] * 2, color=C_DIM, lw=1.2, ls=(0, (6, 3)), zorder=4)
    blind_rivet(ax, dX(LT_DRUM_CHAN_RIVET_IN), dZ((zo + zi) / 2), 90, SC * LT_DRUM_CHAN_W, d=SC * LT_RIVET_D)
    LXL, LXR = dX(brk) - 50, dX(-ct) + 60
    leader(ax, dX(brk), dZ(-LT_DRUM_T / 2), LXL, dZ(-LT_DRUM_T / 2), f"{fmt_in(LT_DRUM_T)} drum HDPE",
           fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, dX(LT_WIPER_END_IN + fl), dZ(LT_WIPER_HOLDER_W / 2), LXL, dZ(LT_WIPER_HOLDER_H / 2),
           "8813T426 HOLDER — flange DP8010-bonded\nto the drum OD (brown), its edge\nINSIDE the channel's slot",
           fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, dX(brk), dZ(LT_RUN_GAP), LXL, dZ(LT_RUN_GAP), "housing bore", fs=6.2, color=C_DIM, ha="right", arrow_style="->", font=FONT)
    leader(ax, dX(-ct), dZ(0), LXR, dZ(0),
           f"Al U-CHANNEL {fmt_shape(LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T)}\n6063-T5 (9001K428), {fmt_stock(slot)} slot",
           fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, dX(LT_DRUM_CHAN_RIVET_IN - LT_RIVET_D), dZ(zo), LXR, dZ(LT_WIPER_HOLDER_H),
           f"{fmt_in(LT_RIVET_D)} SS BLIND RIVET (97525A440) through leg +\nflange + HDPE + filler + leg, {fmt_mm(LT_DRUM_CHAN_STACK)} drawn tight",
           fs=6.2, color=C_OUT, ha="left", va="top", arrow_style="->", font=FONT)
    leader(ax, dX(LT_DRUM_FILL_W), dZ(-LT_DRUM_T - LT_DRUM_FILL_T / 2), LXL, dZ(zi),
           f"FILLER STRIP {fmt_in(LT_DRUM_FILL_T)[:-2]} × {fmt_in(LT_DRUM_FILL_W)} 6061 Al\n(8975K111), on the bore side: shows\n{fmt_mm(LT_DRUM_FILL_W - LT_DRUM_CHAN_LAP)} past the leg", fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, dX(0), dZ(zi + ct / 2), LXR, dZ(zi), f"INNER leg (drum bore side):\ncut back {fmt_mm(LT_DRUM_CHAN_COPE)} at each end",
           fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    wit = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    rows = [dZ(zi) - SC * r for r in (4, 7, 10)]
    for u, y in ((0, rows[2]), (LT_DRUM_CHAN_RIVET_IN, rows[0]), (lap, rows[1]), (LT_WIPER_END_IN, rows[2])):
        ax.plot([dX(u)] * 2, [y, dZ(0)], **wit)
    for u, y in ((LT_DRUM_CHAN_RIVET_IN, rows[0]), (lap, rows[1]), (LT_WIPER_END_IN, rows[2])):
        draw_dim_h(ax, dX(u), dX(0), y, fmt_mm(u), fs=6.2, above=False, font=FONT)

    # ── Fabrication notes ────────────────────────────────────────────────────
    notes = [
        "ROTATING DRUM SHELL — CUT SHEET (flat pattern)",
        f"Shell: {fmt_in(LT_DRUM_T)} HDPE, blank {fmt_num(W_SHELL)} × {fmt_mm(SHELL_H)} — this developed blank is the shop's cutting/rolling template.",
        f"1. The blank is wider than a 48in sheet: cut 2 half-blanks {fmt_num(SEAM_X)} × {fmt_mm(SHELL_H)}, one per 48 × 96in sheet ({fmt_mm(SHELL_H)} along the 96in), and join them flat with an EXTRUSION-WELDED BUTT SEAM at mid-arc ({fmt_mm(SEAM_X)} from each jamb, {fmt_mm(SEAM_CLR)} clear of the brush-holder CLs); dress the bead flush on the OD, then roll to R{LT_DRUM_OR}. The two free edges are the {LT_OPENING_DEG}° opening jambs.",
        f"2. Cap each opening jamb with a riveted Al U-channel {fmt_shape(LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T)} 6063-T5 ({LT_DRUM_CHAN_N} edges); at BOTH ends saw the INNER leg off flush with the shell bore for {fmt_mm(LT_DRUM_CHAN_COPE)}, so it clears the cap and rim angle — {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440) @ {fmt_mm(LT_DRUM_CHAN_RIVET_PITCH)} ({fmt_mm(round(R_EDGE, 1))} from each end), right through (see DETAIL). Drill the shell's rivet line before rolling; match-drill the channel, flange and filler from it.",
        f"   Assembly: bond the end brush holder to the shell, brush CL {fmt_mm(LT_WIPER_END_IN)} in from the jamb; while the DP8010 is open, lay the filler strip on the bore side, push the channel over the jamb, the flange edge and the strip, and rivet. DRY-FIT all four parts first, and set one rivet through an offcut of the stack: a tight slot is eased by thinning the strip.",
        f"3. Shell laps {fmt_mm(LT_LAP_H)} over each cap rim → {fmt_num(LT_RIVET_N)}× {fmt_in(LT_RIVET_D)} SS blind rivets/cap + DP8010 bead (see Sheet 4).",
        f"The end caps ({fmt_dia(LT_CAP_OD)} 6061-T6 Al, hub bore + {FL_BOLTS} flange + rim-rivet holes) are drawn on Sheet 6 with the other machined metal parts.",
        f"Running clearance to housing bore ≈ {fmt_mm(LT_RUN_GAP)} (radial) — see Sheet 7.",
        "FLAT PATTERN · TRUE DEVELOPED SCALE · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, 40, -700, 34, fs=7, font=FONT, width=1500, wrap=140,
               title_color=TITLE_COL)

    title_block(ax, f"SHEET 3 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="ROTATING DRUM SHELL — CUT SHEET (FLAT PATTERN)",
                scale_note="FLAT PATTERN · TRUE DEVELOPED SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet3.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet3.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Shell → cap lap-and-fasten joint
# The HDPE shell edge laps over a rolled rim-angle lip on each metal cap and is
# radially riveted (SS blind) + DP8010-bonded. Enlarged section + rivet pattern.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet4():                           # Sheet 4 — drum secure (shell→cap joint)
    # ── Data window ──────────────────────────────────────────────────────────
    X_LO, X_HI, Z_LO, Z_HI = -470, 1540, -650, 540
    FIG_W = 18.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── SECTION A-A — radial section through the rim (SCALE 7:1, isotropic) ───
    S = 7                                    # drawn = real mm × 7 (both axes)
    CAPT = S * LT_CAP_TOP_T                   # cap thickness (8mm)
    LEGT = S * LT_RIM_T                        # rim-angle leg thickness (1/8in)
    LIP  = S * LT_LAP_H                        # lap / standing-lip height (25mm)
    SHT  = S * LT_DRUM_T                       # shell thickness (3.18mm)
    DPT  = S * 1.0                             # DP8010 bead (~1mm)
    RIML = S * LT_RIM_LEG                      # rim flat-leg length (1in)
    RVD  = S * LT_RIVET_D                      # rivet Ø (3.18mm, 1/8")
    ax.text(-150, 260, "SECTION A–A  (shell → cap rim · SCALE 7:1)",
            ha="center", va="top", fontsize=8.5, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=15)
    draw_rect(ax, -340, -CAPT, 340, CAPT, fc=C_ALUM, lw=1.6, zorder=4)         # cap disc (Al)
    LIPB = -CAPT - LIP                         # lip bottom (the angle hangs UNDER the cap)
    SHB  = LIPB - 90                           # shell break (continues down as the drum body)
    l_angle(ax, 0, -CAPT, -RIML, -LIP, LEGT, fc=C_ALUM, lw=1.4, zorder=5)      # rim-angle (L) — flat leg under the cap + lip down
    draw_rect(ax, 0, LIPB, DPT, -LIPB, fc=C_GASKT, lw=0.8, zorder=5)           # DP8010 bead (lip + cap edge)
    draw_rect(ax, DPT, SHB, SHT, -SHB, fc=C_LT_DRUM, lw=1.6, zorder=6)         # shell laps the lip; top flush with the cap's outer face
    rz = -CAPT - LIP * 0.5
    blind_rivet(ax, (DPT + SHT - LEGT) / 2, rz, 0, S * (LT_DRUM_T + 1 + LT_RIM_T), d=RVD)  # shell → lip rivet (radial)
    blind_rivet(ax, -RIML / 2, -(CAPT + LEGT) / 2, 90, CAPT + LEGT, d=RVD * 0.8)            # flat leg → cap rivet (vertical)
    # ── Running-gap brush wiper on the drum OD — a 74405T126 strip brush slid into an 8813T426
    # anodized-aluminum STRAIGHT-FLANGE holder. This is a LONGITUDINAL cut along the brush, so the
    # holder flange + its blind rivets run PARALLEL to the brush, circumferentially offset (behind
    # the cut plane) — the true mount + the rivet-clear-of-brush is the HOLDER PROFILE inset below.
    # The run starts BELOW the cap lap so its flange rivets stagger clear of the shell→cap rivets.
    odx  = DPT + SHT                              # drum OD (shell outer face)
    HW   = S * LT_WIPER_HOLDER_W                   # holder flange wall (0.050")
    CHAN = S * (LT_WIPER_HOLDER_H - LT_WIPER_HOLDER_W)   # holder channel + 5/16in brush backing (radial)
    br_bot, br_top = SHB + 8, LIPB - 12            # brush run on the shell body (below the lap)
    draw_rect(ax, odx, br_bot, HW, br_top - br_bot, fc=C_ALUM, lw=1.0, zorder=7)             # Al holder (on the OD)
    ax.plot([odx, odx], [br_bot, br_top], color=C_GASKT, lw=2.6, zorder=8)                   # DP8010 bond: holder flange → HDPE shell
    draw_rect(ax, odx + HW, br_bot, CHAN, br_top - br_bot, fc="#8A8F98", lw=1.0, zorder=8)   # holder channel + brush backing
    for zz in range(int(br_bot) + 8, int(br_top), 8):                                        # bristles lay over into the gap
        ax.plot([odx + HW + CHAN, odx + HW + CHAN + S * LT_WIPER_TRIM], [zz, zz + 11], color="#333", lw=0.5, zorder=8)
    for zc in ((br_bot + br_top) / 2,):                                                      # holder → shell blind rivet — SINGLE (a 2nd upper rivet would foul the rim-angle L)
        blind_rivet(ax, odx - S * 1.5, zc, 0, S * (LT_DRUM_T + LT_WIPER_HOLDER_W), d=S * LT_RIVET_D)
    for zz in (SHB - 4, SHB + 4):                                                            # break (shell + brush continue down)
        ax.plot([DPT - 3, odx + HW + CHAN + 3], [zz - 3, zz + 3], color=C_OUT, lw=0.6, zorder=9)
    leader(ax, odx + HW + CHAN + S * 6, br_top - 12, 250, -225,
           textwrap.fill(f"RUNNING-GAP BRUSH — 74405T126 strip brush in an 8813T426 Al holder ({LT_WIPER_N} strips, Sheet 7): the holder is DP8010-BONDED to the HDPE shell (brown, PRIMARY) + a SINGLE backup blind rivet (washer inside) — a 2nd/upper rivet would foul the rim-angle L; see HOLDER PROFILE inset →; runs clear BELOW the cap lap", 50),
           fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── Section dimensions + callouts (all to the 7:1 geometry) ──────────────
    draw_dim_v(ax, DPT + SHT + 40, LIPB, -CAPT, f"{fmt_mm(LT_LAP_H)} LAP", fs=6.5, right=True, font=FONT)
    draw_dim_h(ax, DPT, DPT + SHT, 36, f"{fmt_in(LT_DRUM_T)} SHELL", fs=6.2, font=FONT)
    draw_dim_v(ax, -360, -CAPT, 0, f"{fmt_stock(LT_CAP_TOP_T)} CAP", fs=6.2, font=FONT)
    # rivet positions (dim_v: shell-rivet CL height on the lap; dim_h: leg-rivet in from the lip)
    draw_dim_v(ax, DPT + SHT + 130, rz, -CAPT, f"{fmt_mm(LT_LAP_H / 2)}", fs=6.0, right=True, font=FONT)
    draw_dim_h(ax, -RIML / 2, 0, 12, f"{fmt_mm(LT_RIM_LEG / 2)}", fs=6.0, font=FONT)
    draw_dim_v(ax, -RIML / 2 - 30, -CAPT - LEGT, 0, f"{fmt_mm(LT_CAP_TOP_T + LT_RIM_T)} GRIP", fs=6.0, font=FONT, lbl_bg=True)
    leader(ax, (DPT + SHT - LEGT) / 2, rz, -70, rz - 30,
           f"SS {fmt_in(LT_RIVET_D)} BLIND RIVET\n(radial, low-profile head)\nthrough shell + lip · ~{fmt_mm(LT_RIVET_PITCH)}\ncircumferential pitch",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT, relpos=(1, 0.5))
    leader(ax, -LEGT, LIPB + 20, -200, LIPB - 10,
           f"RIM ANGLE {fmt_shape(LT_RIM_LEG, LT_RIM_LEG, LT_RIM_T)}, rolled to R{fmt_num(RIM_R)}\n6061-T6 Al — UNDER the cap, lip toward the drum interior",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, DPT + SHT, -15, 250, 60,
           f"HDPE SHELL {fmt_in(LT_DRUM_T)}\nlaps the lip; top FLUSH\nwith the cap's outer face",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, DPT / 2, LIPB + 20, 250, -135,
           "3M DP8010 bead\n(bond + light seal)", fs=6.5, color="#5A3020",
           ha="left", arrow_style="->", font=FONT, relpos=(0, 0.5))
    leader(ax, -RIML / 2, -CAPT - LEGT, -300, -CAPT - LEGT - 45,
           f"FLAT LEG → CAP rivet ({fmt_mm(LT_CAP_TOP_T + LT_RIM_T)} grip)\n(SS blind, {LT_RIM_RIVET_N} per cap, ≤{fmt_mm(LT_RIM_RIVET_PITCH)} apart)", fs=6.2, color=C_DIM,
           ha="right", arrow_style="->", font=FONT)

    # ── Section scale bar (20 mm, to the 7:1 geometry) ───────────────────────
    sbx, sbz = -300, 150
    ax.plot([sbx, sbx + S * 20], [sbz, sbz], color=C_OUT, lw=1.4, zorder=8)
    for xt in (sbx, sbx + S * 10, sbx + S * 20):
        ax.plot([xt, xt], [sbz - 6, sbz + 6], color=C_OUT, lw=1.0, zorder=8)
    ax.text(sbx + S * 10, sbz - 13, "20 mm  (SECTION 7:1)", ha="center", va="top",
            fontsize=6, color=C_OUT, **FONT, zorder=8)

    # ── Rivet pattern — cap plan (280° C-shell arc; the 80° opening has no rim) ─
    pcx, pcz, pr = 790, 300, LT_CAP_OD / 4                                  # cap outline at 1:2
    draw_circle(ax, pcx, pcz, pr, lw=1.0, color=C_DIM, ls="--", zorder=5)   # cap disc (full {fmt_dia(LT_CAP_OD)})
    oh = LT_OPENING_DEG / 2
    for sg in (-1, 1):                                                     # the two rim-angle segments, gapped at the stile
        aarc = [math.radians(sg * (oh + LT_RIM_SEG_DEG * k / 40)) for k in range(41)]
        ax.plot([pcx + pr * math.cos(a) for a in aarc], [pcz + pr * math.sin(a) for a in aarc],
                color=C_OUT, lw=2.6, solid_capstyle="butt", zorder=6)
    st = LT_HANDLE_STILE_W / 2                                              # the stile, in the gap (1:2)
    draw_rect(ax, pcx - (LT_DRUM_OR - LT_DRUM_T) / 2, pcz - st / 2, st, st, fc=C_STEEL, lw=1.0, zorder=7)
    leader(ax, pcx - (LT_DRUM_OR - LT_DRUM_T) / 2, pcz + st / 2, pcx - pr - 24, pcz + pr * 0.62,
           f"{fmt_mm(LT_RIM_STILE_GAP)} GAP in\nthe rim angle\nat the stile", fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    for a in map(math.radians, lt_rim_rivet_degs(LT_RIVET_N)):              # half on each segment
        draw_circle(ax, pcx + pr * math.cos(a), pcz + pr * math.sin(a), 5,
                    lw=0.8, color="#CC4422", fill=True, fc="#CC4422", zorder=7)
    for t in (-oh, oh):                                                    # opening jambs
        a = math.radians(t)
        ax.plot([pcx, pcx + pr * math.cos(a)], [pcz, pcz + pr * math.sin(a)],
                color="#B08020", lw=1.4, zorder=6)
    ax.text(pcx + 0.62 * pr, pcz, f"{LT_OPENING_DEG}° OPENING\n(no rim / shell)", ha="center",
            va="center", fontsize=6.2, color="#B08020", **FONT, zorder=7)
    ax.text(pcx - 0.42 * pr, pcz, f"{fmt_dia(LT_CAP_OD)}\ncap rim ({LT_SHELL_ARC}° arc)\nCAP PLAN — 1:2", ha="center",
            va="center", fontsize=7, color=C_DIM, **FONT, zorder=7)
    ax.text(pcx, pcz - pr - 40,
            f"RIVET PATTERN — {fmt_num(LT_RIVET_N)}× {fmt_in(LT_RIVET_D)} per cap @ ~{fmt_mm(LT_RIVET_PITCH)} pitch\n"
            f"(BOTH caps · {2 * LT_RIVET_N} rivets total · rivet symbols schematic)", ha="center", va="top",
            fontsize=6.8, color=C_OUT, **FONT, zorder=7)
    # pitch detail strip
    sx0, sz = 470, -40
    ax.plot([sx0, sx0 + 300], [sz, sz], color=C_OUT, lw=1.4, zorder=5)
    for i in range(6):
        draw_circle(ax, sx0 + 30 + i * 48, sz, 6, lw=0.8, color="#CC4422",
                    fill=True, fc="#CC4422", zorder=6)
    draw_dim_h(ax, sx0 + 30, sx0 + 78, sz + 55, f"{fmt_mm(LT_RIVET_PITCH)}",
               fs=6.2, font=FONT)
    ax.text(sx0 + 150, sz - 40, "developed rim — rivet pitch (schematic)", ha="center",
            va="top", fontsize=6.2, color=C_DIM, **FONT, zorder=7)

    # ── HOLDER PROFILE inset — TRUE cross-section ⊥ to the brush length (scale 7:1) ─
    # Dedicated right column. Radial = UP, circumferential = across. Shows the flange riveted to
    # the shell CLEAR of the brush, the brush backing in the channel, bristles laying over the fixed bore.
    IS = 7                                                   # inset scale (real mm × 7)
    ox, oz = 1300, 150                                       # drum OD baseline (circumferential center)
    def ix(mm): return ox + IS * mm
    def iz(mm): return oz + IS * mm
    HWmm, CHmm, GAPmm, HTmm = LT_WIPER_HOLDER_W, LT_WIPER_BACKING, LT_RUN_GAP, LT_HOUSING_T
    ax.text(ox, iz(GAPmm + HTmm) + 110, "HOLDER PROFILE — section ⊥ brush  (7:1)\n2 middle holders · end pair: Sheet 3 DETAIL",
            ha="center", va="bottom", fontsize=8, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    draw_rect(ax, ix(-32), iz(-LT_DRUM_T), IS * 64, IS * LT_DRUM_T, fc=C_LT_DRUM, lw=1.2, zorder=5)   # rotating drum shell
    draw_rect(ax, ix(-32), iz(GAPmm), IS * 64, IS * HTmm, fc="#DDE4EC", lw=1.2, zorder=5)             # fixed housing wall (bore face)
    # Al straight-flange holder — ONE continuous extrusion (single piece): a flat mounting flange
    # (left, riveted to the shell) integral with the U-track (right) that grips the #4 brush channel.
    # McMaster 8813T426 center-channel holder — ONE extrusion: a flat 1.25in flange (on the drum OD)
    # with the brush channel centered BELOW it, slot facing the bore so the bristles exit at 90°.
    fl, ch, hh = LT_WIPER_HOLDER_FL / 2, LT_WIPER_HOLDER_CH / 2, LT_WIPER_HOLDER_H
    _brush_holder(ax, ix, iz)
    # flange → shell securing: DP8010 bond (PRIMARY, spreads the load over the soft HDPE) + ONE row of
    # blind rivets through each flange, half a pitch apart, with a backup washer on the blind (inside) face.
    ax.plot([ix(-fl), ix(fl)], [iz(0), iz(0)], color=C_GASKT, lw=3.2, zorder=6)                    # DP8010 bond line (flange → shell)
    for rx in (-(ch + fl) / 2, (ch + fl) / 2):
        blind_rivet(ax, ix(rx), iz((HWmm - LT_DRUM_T) / 2), 90, IS * (LT_DRUM_T + HWmm), d=IS * LT_RIVET_D)
        draw_rect(ax, ix(rx) - IS * 3, iz(-LT_DRUM_T) - IS * 1.4, IS * 6, IS * 1.4, fc=C_STEEL, lw=0.6, zorder=6)  # backup washer
    draw_dim_v(ax, ix(-fl - 4), iz(0), iz(GAPmm), f"{fmt_mm(GAPmm)} GAP", fs=6.2, font=FONT)
    draw_dim_v(ax, ix(fl + 4), iz(0), iz(hh), f"{fmt_mm(hh)}\nHOLDER", fs=6.2, right=True, font=FONT)
    leader(ax, ix(-(ch + fl) / 2), iz(HWmm), ix(-32), iz(-LT_DRUM_T) - 120,
           textwrap.fill(f"8813T426 CENTER-CHANNEL HOLDER (Al, 0.050\" wall, 1.25\" flange): flange DP8010-BONDED to the HDPE shell (brown — spreads the load, no pull-through) + 1/8in blind rivets @ {LT_HOLDER_RIVET_PITCH}mm, a row through EACH flange half a pitch apart (right-hand rivet beyond the cut; the two end holders: one row), backup washer inside", 62),
           fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, ix(0), iz(GAPmm), ix(-32), iz(GAPmm + HTmm) + 16,
           f"74405T126 STRIP BRUSH (5/16\" backing)\n0.010\" black nylon, {fmt_mm(LT_WIPER_TRIM)} trim", fs=6.0, color=C_OUT,
           ha="left", va="bottom", arrow_style="->", font=FONT)
    ax.text(ix(18), iz(GAPmm + HTmm / 2), "FIXED HOUSING (bore)", ha="center", va="center",
            fontsize=6.2, color=C_DIM, **FONT, zorder=8)
    ax.text(ix(-32) - 36, iz(-LT_DRUM_T / 2), "ROTATING\nDRUM OD", ha="right", va="center",
            fontsize=6.2, color=C_DIM, **FONT, zorder=8)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "SHELL → CAP LAP-AND-FASTEN JOINT  (both caps)",
        f"1. Rim: {fmt_shape(LT_RIM_LEG, LT_RIM_LEG, LT_RIM_T)} angle ring rolled to R{fmt_num(RIM_R)} — 6061-T6 Al, riveted to both Al caps. Cut a {fmt_mm(LT_RIM_STILE_GAP)} gap (across the heel) opposite the opening: the pull-handle stile stands in it, {fmt_mm(LT_RIM_STILE_CLR)} clear each side. Each ring becomes two {fmt_num(LT_RIM_SEG_DEG)}° segments, rivets spaced evenly on each.",
        f"2. The angle sits UNDER each cap (flat leg against the cap's inner face, lip toward the drum interior); the shell sleeves {fmt_mm(LT_LAP_H)} over the lip and ends FLUSH with the cap's outer face — nothing stands proud of the drum ends. Section shows the top cap; the bottom is mirrored.",
        "3. Apply 3M DP8010 bead to the lap (structural LSE bond + light seal); clamp. Fill the cap edge → shell joint across the stile gap too: there is no lip behind it there.",
        f"4. Drill #30 (Ø{fmt_num(LT_RIVET_HOLE)}), set {fmt_num(LT_RIVET_N)}× {fmt_in(LT_RIVET_D)} SS blind rivets per cap (McMaster 97525A430, grip 0.251–0.312in, ~{fmt_mm(LT_RIVET_PITCH)} pitch), wet in DP8010. The shell + bead + lip stack is {fmt_mm(round(LT_SHELL_STACK, 1))}: clamp the bead to {fmt_mm(math.floor(LT_SHELL_BEAD_MAX * 10) / 10)} or less, or the rivet runs out of grip.",
        "5. DP8010 (wet in the lap + the open mandrel bore) keeps the joint light-tight.",
        f"6. Rim flat leg → cap: {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440) — the {fmt_mm(LT_CAP_TOP_T + LT_RIM_T)} stack is past the 97525A430 range. Middle brush-holder flanges → shell (inset): McMaster 97525A425 (grip 0.188–0.250in; {fmt_mm(LT_WIPER_HOLDER_W + LT_DRUM_T + LT_HOLDER_WASHER_T)} stack incl. the 18-8 #4 backup washer inside, 92141A005); the end pair rivets through the opening-edge channel (Sheet 3).",
        "SECTION A–A 7:1 (isotropic) · CAP PLAN 1:2 · fastener symbols schematic · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, X_LO + 60, -350, 24, fs=7, font=FONT, width=1200,
               title_color=TITLE_COL)

    title_block(ax, f"SHEET 4 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="ROTATING DRUM — SECURE (SHELL → CAP LAP-AND-FASTEN JOINT)",
                scale_note="SECTION 7:1 · CAP PLAN 1:2 · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet4.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet4.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 5 — Bearing hub & stub-shaft detail
# Two enlarged sections (drum axis vertical): UPPER hub (hard-anodized Al top ring,
# 6×M10) and LOWER hub (welded steel floor collar, 8×M10). SKF 6215-2RS1.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet5():                              # Sheet 5 — bearing hub
    SC = 2.2                                       # enlargement factor
    rs, ro, bw = LT_BRG_BORE / 2 * SC, LT_BRG_OD / 2 * SC, LT_BRG_W / 2 * SC
    CAPd = LT_CAP_TOP_T * SC                        # top-cap draw thickness (to scale; layout ref)
    UX, LX = 0.0, 1150.0                           # the two hub axes
    HALF = 150 * SC

    # ── Data window → figure size ────────────────────────────────────────────
    PAD_L, PAD_R, PAD_B, PAD_T = 720, 780, 1450, 380
    X_LO, X_HI = UX - HALF - PAD_L, LX + HALF + PAD_R
    Z_LO, Z_HI = -135 * SC - PAD_B, 70 * SC + PAD_T
    FIG_W = 20.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    def band(cx, r0, r1, z0, z1, **kw):            # symmetric radial band (section)
        draw_rect(ax, cx + r0, z0, r1 - r0, z1 - z0, **kw)
        draw_rect(ax, cx - r1, z0, r1 - r0, z1 - z0, **kw)

    def hub(cx, up):
        s = 1 if up else -1
        # SKF 6215 bearing races + balls + 2RS seals
        band(cx, rs, rs + 9 * SC, -bw, bw, fc=C_STEEL, lw=1.0, zorder=7)
        band(cx, ro - 9 * SC, ro, -bw, bw, fc=C_STEEL, lw=1.0, zorder=7)
        for g in (-1, 1):
            draw_circle(ax, cx + g * (rs + ro) / 2, 0, 6.5 * SC, lw=1.0,
                        color=C_OUT, fill=True, fc="white", zorder=8)
            for zf in (-bw, bw):
                ax.plot([cx + g * (rs + 3 * SC), cx + g * (ro - 3 * SC)], [zf, zf],
                        color="#CC4422", lw=1.2, zorder=8)
        # both caps: 6061-T6 Al, bolted steel stub-shaft flange (M8 CSK), nested in the ring/collar bore
        capd = LT_CAP_TOP_T * SC
        CDZ = HUB_CAP_DZ if up else LT_HUB_CAP_DZ_LO                 # bearing center → cap face (lower: no flange)
        RBL = HUB_RING_BELOW if up else LT_HUB_RING_BELOW_LO         # ring/collar drum-side face (lower lip trimmed)
        zc0, zc1 = -CDZ * SC * s, -CDZ * SC * s - capd * s
        # stub shaft Ø75 — SHORT stub engaging ONLY the bearing bore. LOWER hub: fixed axially by two
        # circlips (terminates just above the upper circlip). UPPER hub (located, carries the hang): the
        # beam-side circlip is REPLACED by a bolted END-RETAINER PLATE, so the shaft is faced FLUSH with
        # the inner-race top face and the drum's hanging load runs through a POSITIVE bolted member, not a
        # single circlip. Either way a designed AXIAL GAP keeps the rotating parts clear of the fixed beam.
        z_stub = bw if up else -(LT_BRG_W / 2 + LT_CIRCLIP_GROOVE_W + LT_CIRCLIP_LAND) * SC   # upper: flush with the inner-race face; lower: past the beam-side circlip groove
        if up:
            z_fl = -(HUB_CAP_DZ - LT_STUB_FLANGE_T) * SC
            stub_outline(ax, cx, rs, LT_STUB_FLANGE_OD / 2 * SC, -HUB_CAP_DZ * SC, z_fl, z_stub,
                         LT_STUB_FILLET_R * SC, lw=1.4, zorder=6)                                # ONE turned part
        else:                                                                                    # plain Ø75 stub + spigot into the cap
            z_fl = zc0
            ax.add_patch(mpatches.Polygon([(cx - rs, z_stub), (cx + rs, z_stub), (cx + rs, zc0),
                                           (cx + LT_LSTUB_SPIGOT_D / 2 * SC, zc0), (cx + LT_LSTUB_SPIGOT_D / 2 * SC, zc0 + LT_LSTUB_SPIGOT_L * SC),
                                           (cx - LT_LSTUB_SPIGOT_D / 2 * SC, zc0 + LT_LSTUB_SPIGOT_L * SC), (cx - LT_LSTUB_SPIGOT_D / 2 * SC, zc0),
                                           (cx - rs, zc0)], closed=True, fc=C_STEEL, ec=C_OUT, hatch="///", lw=1.4, zorder=7))
        if up:
            # END-RETAINER PLATE — Ø90×4 steel disc bolted to the shaft end by a central M10 hex-head cap
            # screw; its rim clamps the SKF 6215 inner-race top face against the drum-side circlip, so the
            # drum's hanging load is carried by a bolted member (transport-shock robust). Sits in the
            # mount plate's center hole, clear of the beam. Replaces the beam-side circlip.
            rp_h = LT_RETAINER_T * SC
            draw_rect(ax, cx - LT_RETAINER_OD / 2 * SC, z_stub, LT_RETAINER_OD * SC, rp_h, fc="#9AA0A8", lw=1.4, zorder=10)   # end-retainer plate
            _rt, _rb = z_stub + rp_h, z_stub - LT_RETAINER_SCREW_REACH * SC                       # central M10 hex head, on the plate, into the shaft end
            draw_bolt(ax, cx, (_rt + _rb) / 2, _rt - _rb, d=7 * SC, head=1, end="tapped", zb=11)
        # bearing mount: hard-anodized Al top ring (upper) / welded steel floor collar (lower). The ring
        # extends 5mm PAST the shaft top toward the beam (its beam-side face is the bolting datum), so
        # the shaft top is recessed inside the ring bore with a clear gap up to the beam.
        HRr = (LT_TOPRING_OD / 2 if up else LT_COLLAR_OD / 2) * SC
        # ring beam-side face: UPPER raised so the ring stands 45mm tall (was 38) — this lifts the beam
        # ~7mm so the end-retainer plate clears the fixed beam by ≈10mm (welding-tolerance margin);
        # LOWER collar stays 38mm (no retainer plate there).
        rtop = (HUB_RING_ABOVE_UP if up else HUB_RING_ABOVE_LO) * SC
        band(cx, ro, HRr, min(-RBL * SC * s, rtop * s), max(-RBL * SC * s, rtop * s),
             fc=(C_ALUM if up else C_STEEL), lw=1.4, zorder=5)
        if up:
            # UPPER = LOCATED bearing: the outer race is fixed BOTH ways. A machined SHOULDER on the
            # drum side (bore steps Ø130→Ø122) carries the hanging load (the drum weight seats the
            # outer race onto the ledge); a DIN 472 retaining ring in a groove on the beam side
            # captures it for handling/transport. (LOWER bearing FLOATS — plain Ø130 H7 bore.)
            for g in (-1, 1):
                shw = (LT_BRG_OD - LT_TOPRING_SHOULDER_D) / 2 * SC
                lx = min(cx + g * (ro - shw), cx + g * ro)
                draw_rect(ax, lx, -HUB_RING_BELOW * SC, shw, HUB_RING_BELOW * SC - bw, fc=C_ALUM, lw=1.0, zorder=6)   # shoulder lip
                rx0 = min(cx + g * (ro - 2 * SC), cx + g * (ro + 3 * SC))
                draw_rect(ax, rx0, bw, 5 * SC, 3.5 * SC, fc="#606068", lw=0.8, zorder=8)          # DIN 472 retaining ring
        # Ø240×12 SOLID steel MOUNT PLATE — the ring/collar bolts to THIS (its Ø200 bolt circle is far
        # wider than the 50mm beam) and it is fillet-welded to the beam, so the stack is ring/collar →
        # PLATE → beam: the ring/collar (and its bearing) sit SURFACE-mounted ON the plate, NOT sunk into
        # it. The plate fills the gap between the ring's beam-side face and the beam. 12mm ≈ 4× the wall.
        _bw = LT_FRAME_T * SC                                                # drawn wall thickness
        _pt = LT_BRG_PLATE_T * SC                                            # mount-plate thickness
        _rface = rtop * s                                                    # ring/collar beam-side face (bolting datum)
        _bx0, _bwd = cx - 140 * SC, 280 * SC                                 # beam crop (it spans the cage, Sheet 8)
        _px0 = cx - LT_BRG_PLATE_OD / 2 * SC
        band(cx, (LT_BRG_PLATE_BORE_UP if up else LT_BRG_PLATE_BORE_LO) / 2 * SC, LT_BRG_PLATE_OD / 2 * SC,
             min(_rface, _rface + _pt * s), max(_rface, _rface + _pt * s), fc=C_STEEL, lw=1.4, zorder=5)   # mount plate (center hole), ON the ring face
        # axle beam — HOLLOW 50×50×3 RHS in LONGITUDINAL section (solid near+far walls + hollow void),
        # placed BEYOND the plate so the plate separates it from the ring/collar (shaft never touches it).
        zr0, zr1 = _rface + _pt * s, _rface + (_pt + (LT_AXLE_BEAM_H if up else LT_BBEAM_H) * SC) * s
        _bz0, _bz1 = min(zr0, zr1), max(zr0, zr1)
        draw_rect(ax, _bx0, _bz0, _bwd, _bz1 - _bz0, fc=C_STEEL, lw=1.4, zorder=4)               # outer (walls)
        draw_rect(ax, _bx0, _bz0 + _bw, _bwd, (_bz1 - _bz0) - 2 * _bw, fc=BG, lw=1.0, zorder=5)  # HOLLOW bore (void)
        for _bx in (_bx0, _bx0 + _bwd):                                      # break marks — beam continues past crop
            ax.plot([_bx - 4, _bx + 4, _bx - 4], [_bz0 + _bw, (_bz0 + _bz1) / 2, _bz1 - _bw],
                    color=C_OUT, lw=0.8, zorder=7, solid_capstyle="round")
        _wj = _rface + _pt * s                                               # plate↔beam junction (weld)
        _wl = LT_FRAME_WELD * SC
        for _wx in (_px0, _px0 + LT_BRG_PLATE_OD * SC):                      # fillet welds plate edge ↔ beam face (both edges)
            _wd = -1 if _wx == _px0 else 1
            ax.add_patch(mpatches.Polygon([(_wx, _wj), (_wx + _wd * _wl, _wj), (_wx, _wj - _wl * s)],
                                          closed=True, fc="#CC4422", ec="#CC4422", zorder=8))
        # Al drum cap (full {fmt_dia(LT_CAP_OD)} — shown BROKEN; it spans well past the ring bolts) + stub-shaft flange
        CAPW = 155 * SC
        draw_rect(ax, cx - CAPW, min(zc0, zc1), 2 * CAPW, abs(zc1 - zc0),
                  fc=C_ALUM, lw=1.4, zorder=6)
        for g in (-1, 1):                          # break line — the cap continues out to {fmt_dia(LT_CAP_OD)}
            bxk, zt, zb = cx + g * CAPW, max(zc0, zc1), min(zc0, zc1)
            ax.plot([bxk, bxk + g * 8 * SC, bxk - g * 4 * SC, bxk],
                    [zt + 3, (zt + zb) / 2, (zt + zb) / 2, zb - 3], color=C_OUT, lw=1.0, zorder=8)

        for g in (-1, 1):                          # cap → stub bolts: M8 CSK in the cap's drum face, TAPPED into the flange (upper) / stub end face (lower)
            fb0, fb1 = (z_fl, zc1) if up else (zc0 - 12 * SC, zc1)
            draw_bolt(ax, cx + g * (LT_STUB_FLANGE_PCD if up else LT_LSTUB_PCD) / 2 * SC, (fb0 + fb1) / 2, abs(fb1 - fb0),
                      d=LT_STUB_FLANGE_BOLT_D * SC, head=int(-s), end="tapped", csk=True, zb=9)
        # ring/collar → mount-plate bolts: CSK HEAD on the ring's outer face (accessible), up through
        # the ring, TAPPED into the solid 12mm steel mount plate (no rivet-nut — the plate is thick
        # enough to tap directly, and it, not the thin beam wall, carries the Ø200 bolt circle).
        for g in (-1, 1):
            ring_far = -RBL * SC * s                   # ring face away from the plate (head bears here)
            wnz = ring_far + (LT_TOPRING_BOLT_L if up else LT_COLLAR_BOLT_L) * SC * s   # screw tip — inside the tapped mount plate
            draw_bolt(ax, cx + g * LT_RING_BOLT_PCD / 2 * SC, (ring_far + wnz) / 2, abs(wnz - ring_far),
                      d=LT_SEAT_BOLT_D * SC, head=int(-s), end="tapped", csk=True, zb=9)
            # DIN 471 EXTERNAL circlip(s) — seated in the Ø72 shaft groove, projecting OUTWARD past the
            # shaft OD to butt the bearing inner-race face. UPPER hub: drum-side circlip only (the beam-side
            # one is replaced by the end-retainer plate). LOWER hub: both sides.
            for zc in ((-13.5 * SC,) if up else (13.5 * SC, -13.5 * SC)):
                draw_rect(ax, min(cx + g * (rs - 1.5 * SC), cx + g * (rs + 3 * SC)), zc - 1.3 * SC,
                          4.5 * SC, 2.6 * SC, fc="#707078", lw=0.8, zorder=9)
        # (Lower collar taps into its own Ø240×12 mount plate on the bottom beam — 8× M10, same
        #  scheme as the upper ring; the plate is welded to the beam, the collar bolts to the plate.)
        draw_cl_v(ax, cx, -135 * SC, 135 * SC)
        ax.text(cx, 115 * SC + CAPd + 60, "UPPER HUB — DRUM TOP" if up else
                "LOWER HUB — DRUM BOTTOM", ha="center", va="bottom", fontsize=8.5,
                color=TITLE_COL, fontweight="bold", **FONT, zorder=15)

    hub(UX, True)
    hub(LX, False)

    # (Shaft now terminates below the beam — visually obvious + covered in the note; no callout needed.)

    # ── Upper-hub callouts (left column) ─────────────────────────────────────
    LxT = UX - HALF - 60
    up_labels = [
        (55 * SC,  (-(LT_RING_BOLT_PCD + LT_BRG_PLATE_OD) / 4 * SC, (HUB_RING_ABOVE_UP + LT_BRG_PLATE_T / 2) * SC),  f"MOUNT PLATE — {LT_FRAME_MOUNT_BOLT_TOP}×M{LT_SEAT_BOLT_D} tapped, {fmt_dia(LT_BRG_PLATE_BORE_UP)} center hole\n({fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel, welded to the beam; {fmt_mm(round(LT_BRG_PLATE_WELD_L))} of weld)"),
        (18 * SC,  (-(ro + 20 * SC), 0),  f"ALUMINUM TOP RING (bearing seat {fmt_dia(LT_BRG_OD)} H7) — LOCATED:\nouter race on a SHOULDER (drum side, {fmt_dia(LT_TOPRING_SHOULDER_D)}) + a DIN 472\nRETAINING RING (beam side); hard-anodized + barrier compound"),
        (-52 * SC, (-48 * SC, -25 * SC),  f"STEEL FLANGE {fmt_dia(LT_STUB_FLANGE_OD)} — bolt from cap\ninto TAPPED {FL_BOLTS} · {fmt_mm(LT_HUB_RUN_GAP)} gap to the bearing"),
        (-130 * SC, (-20 * SC, -8 * SC),  f"STUB + FLANGE = ONE PART\n{STUB_FAB.replace(' · ', chr(10))}"),
        (-90 * SC, (-90 * SC, -(HUB_CAP_DZ + LT_CAP_TOP_T / 2) * SC),  f"TOP CAP {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al, {fmt_dia(LT_CAP_OD)}\n(shown BROKEN — spans well past the ring; blueprint Sheet 6)"),
    ]
    for zt, (tx, tz), txt in up_labels:
        leader(ax, UX + tx, tz, LxT, zt, txt, fs=6.5, color=C_OUT, ha="right",
               arrow_style="->", font=FONT)
    # ── Upper-hub dimension lines — every part, horizontal (Ø/width) below ────
    draw_dim_h(ax, UX - rs, UX + rs, -195, f"{fmt_dia(LT_BRG_BORE)} SHAFT (h6)", fs=6.2, above=False, font=FONT)
    draw_dim_h(ax, UX - ro, UX + ro, -257, f"{fmt_dia(LT_BRG_OD)} BEARING OD", fs=6.2, above=False, font=FONT)
    draw_dim_h(ax, UX - LT_STUB_FLANGE_OD / 2 * SC, UX + LT_STUB_FLANGE_OD / 2 * SC, -319, f"{fmt_dia(LT_STUB_FLANGE_OD)} STEEL FLANGE", fs=6.2, above=False, font=FONT)
    draw_dim_h(ax, UX - LT_TOPRING_OD / 2 * SC, UX + LT_TOPRING_OD / 2 * SC, -385, f"{fmt_dia(LT_TOPRING_OD)} Al TOP RING OD", fs=6.2, above=False, font=FONT)
    # Vertical (height / thickness), stacked in the center gap:
    draw_dim_v(ax, UX + 300, -bw, bw, f"{fmt_mm(LT_BRG_W)} BRG W", fs=6.0,
               right=True, font=FONT)
    draw_dim_v(ax, UX + 390, -HUB_RING_BELOW * SC, HUB_RING_ABOVE_UP * SC, f"{fmt_mm(HUB_RING_BELOW + HUB_RING_ABOVE_UP)} RING H", fs=6.0,
               right=True, font=FONT)
    _zb_up = HUB_RING_ABOVE_UP + LT_BRG_PLATE_T                       # top-beam underside (from the bearing center)
    draw_dim_v(ax, UX + 435, _zb_up * SC, (_zb_up + LT_AXLE_BEAM_H) * SC, f"{fmt_stock(LT_AXLE_BEAM_H)} BEAM H", fs=6.0,
               right=True, font=FONT)
    draw_dim_v(ax, UX + 480, -HUB_CAP_DZ * SC, -(HUB_CAP_DZ - LT_STUB_FLANGE_T) * SC, f"{fmt_mm(LT_STUB_FLANGE_T)} FLANGE T",
               fs=6.0, right=True, font=FONT)
    draw_dim_v(ax, UX + 555, -HUB_CAP_DZ * SC - CAPd, -HUB_CAP_DZ * SC, f"{fmt_stock(LT_CAP_TOP_T)} Al CAP T", fs=6.0, right=True, font=FONT)
    draw_dim_v(ax, UX + 345, -(HUB_CAP_DZ - LT_STUB_FLANGE_T) * SC, bw, f"{fmt_mm(round(HUB_CAP_DZ - LT_STUB_FLANGE_T + LT_BRG_W / 2))} SHAFT L",
               fs=6.0, right=True, font=FONT)
    leader(ax, UX + rs, -13.5 * SC, UX + 60, 118 * SC,
           "DRUM-SIDE CIRCLIP (DIN 471) +\nBEAM-SIDE END-RETAINER PLATE —\ntogether fix the bearing on the shaft",
           fs=6.2, color=C_OUT, ha="center", arrow_style="->", font=FONT)
    leader(ax, UX - 40 * SC, bw + 2 * SC, UX - 185, 118 * SC,
           f"END-RETAINER PLATE — {fmt_dia(LT_RETAINER_OD)}×{LT_RETAINER_T} steel,\nM10×{LT_RETAINER_SCREW_L} hex head into the shaft end",
           fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)

    # ── Lower-hub callouts (right column) ────────────────────────────────────
    RxL = LX + HALF + 60
    lo_labels = [
        (58 * SC,  (120 * SC, LT_HUB_CAP_DZ_LO * SC + CAPd / 2), f"BOTTOM CAP {fmt_stock(LT_CAP_BOT_T)} 6061-T6 Al — {fmt_dia(LT_LSTUB_SPIGOT_D)} spigot bore +\n{LSTUB_BOLTS} CSK into the stub end face (ligament {fmt_mm(LT_LSTUB_LIG)})"),
        (-55 * SC, ((LT_RING_BOLT_PCD + LT_BRG_PLATE_OD) / 4 * SC, -(HUB_RING_ABOVE_LO + LT_BRG_PLATE_T / 2) * SC),  f"MOUNT PLATE — {LT_FRAME_MOUNT_BOLT_BOT}×M{LT_SEAT_BOLT_D} tapped\n({fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel, welded to the beam)"),
        (12 * SC,  (ro + 20 * SC, 0),     f"STEEL FLOOR COLLAR (BOLTED, not welded) — FLOATING bearing:\nthe outer race is deliberately NOT axially retained. The plain {fmt_dia(LT_BRG_OD)} H7\nbore locates it radially + it slides freely for thermal growth; the bearing\nis a captive unit held on the shaft by DIN 471 circlips BOTH sides (upper = located).\nLOWER STUB = plain Ø75 1045 shaft, NO flange (radial load only); collar ends at the bearing face"),
        (-30 * SC, (ro - 6 * SC, -18 * SC), f"COLLAR → MOUNT PLATE: {COLLAR_SCREWS}\nflat head, tapped (plate welded to beam)"),
    ]
    for zt, (tx, tz), txt in lo_labels:
        leader(ax, LX + tx, tz, RxL, zt, txt, fs=6.5, color=C_OUT, ha="left",
               arrow_style="->", font=FONT, relpos=(0, 0.5))
    # Lower-hub dimension lines — collar + floor plate (h + v) ────────────────
    draw_dim_h(ax, LX - LT_COLLAR_OD / 2 * SC, LX + LT_COLLAR_OD / 2 * SC, -310, f"{fmt_dia(LT_COLLAR_OD)} COLLAR OD", fs=6.2, above=False, font=FONT)
    draw_dim_v(ax, LX - HALF - 40, -HUB_RING_ABOVE_LO * SC, LT_HUB_RING_BELOW_LO * SC, f"{fmt_mm(LT_HUB_RING_BELOW_LO + HUB_RING_ABOVE_LO)} COLLAR H",
               fs=6.0, font=FONT)
    _zb_lo = HUB_RING_ABOVE_LO + LT_BRG_PLATE_T                       # bottom-beam top face (below the bearing center)
    draw_dim_v(ax, LX - HALF - 120, -(_zb_lo + LT_BBEAM_H) * SC, -_zb_lo * SC, f"{fmt_stock(LT_BBEAM_H)} BEAM H",
               fs=6.0, font=FONT)
    ax.text(LX, -235, "plain stub (no flange) · collar ends at the bearing face", ha="center",
            va="top", fontsize=6.2, color=C_DIM, **FONT, zorder=15)

    # ── MOUNT-PLATE DETAIL — ring bolts UP into a tapped steel plate that is WELDED to the beam ──
    IS = 7
    ox, oz = 1830, -740
    def rx(mm): return ox + IS * mm
    def rz(mm): return oz + IS * mm
    T = LT_FRAME_T                                            # 3mm RHS wall
    PT = LT_BRG_PLATE_T                                       # 12mm SOLID steel mount plate
    RB, RW = LT_AXLE_BEAM_H, LT_AXLE_BEAM_W                   # top axle beam section
    ax.text(ox, rz(PT + RB + 12), "MOUNT-PLATE DETAIL  (7:1)",
            ha="center", va="bottom", fontsize=7.0, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    ax.text(ox, rz(PT + RB + 2), "ring → tapped plate → welded beam", ha="center", va="bottom",
            fontsize=6.0, color=C_DIM, **FONT, zorder=15)
    draw_rect(ax, rx(-30), rz(-15), IS * 60, IS * 15, fc=C_ALUM, lw=1.2, zorder=6)                 # Al ring (below the plate)
    draw_rect(ax, rx(-58), rz(0), IS * 116, IS * PT, fc=C_STEEL, lw=1.4, zorder=5)                 # SOLID mount plate (Ø240, overhangs the beam)
    draw_rect(ax, rx(-RW / 2), rz(PT), IS * RW, IS * RB, fc=C_STEEL, lw=1.4, zorder=5)             # RHS beam — outer
    draw_rect(ax, rx(-RW / 2) + IS * T, rz(PT + T), IS * (RW - 2 * T), IS * (RB - 2 * T), fc=BG, lw=0.8, zorder=5)  # beam hollow bore
    for g in (-1, 1):                                         # fillet-weld triangles at the plate↔beam junction
        ax.add_patch(mpatches.Polygon([(rx(g * RW / 2), rz(PT)), (rx(g * RW / 2) + g * IS * LT_FRAME_WELD, rz(PT)),
                                       (rx(g * RW / 2), rz(PT) + IS * LT_FRAME_WELD)], closed=True, fc="#CC4422", ec="#CC4422", zorder=8))
    # ring → plate bolt: CSK head FLUSH in the ring underside, shank spanning the full
    # 15mm ring + tapped into the ½in plate (no nut) — i.e. the depth of BOTH plates
    _bz0, _bz1 = rz(-15), rz(PT - 1)
    draw_bolt(ax, ox, (_bz0 + _bz1) / 2, _bz1 - _bz0, d=58, head=-1, csk=True, end="tapped")
    leader(ax, ox - 20, rz(-8), rx(-52), rz(-8) + 20, f"M{LT_SEAT_BOLT_D}×{LT_TOPRING_BOLT_L} flat head — flush in the\nring underside (driven from below)",
           fs=6.0, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, ox + 24, rz(PT / 2), rx(64), rz(PT / 2 + 12), f"M{LT_SEAT_BOLT_D} TAPPED into the {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} SOLID\nsteel plate — {fmt_mm(LT_TOPRING_BOLT_ENGAGE)} of thread, tip inside",
           fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, rx(28), rz(PT + 2), rx(60), rz(PT + 26), "PLATE fillet-WELDED to the beam\n(steel↔steel — cage weldment)",
           fs=6.0, color=C_DIM, ha="left", arrow_style="->", font=FONT)

    # ── Component blueprints are on Sheet 6 (single-part drawings) ───────────
    ax.text((UX + LX) / 2, -640,
            "MACHINED COMPONENTS (Al top ring · steel floor collar · stub-shaft + flange) —\n"
            "fully dimensioned single-part blueprints incl. bolt patterns on SHEET 6.\n"
            f"End cap ({fmt_dia(LT_CAP_OD)} 6061-T6 Al, {FL_BOLTS} hub flange) — SHEET 6.",
            ha="center", va="center", fontsize=8, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=9)

    # ── Fabrication / spec notes ─────────────────────────────────────────────
    notes = [
        "BEARING HUB — SPECIFICATION",
        f"Bearing ×2: SKF 6215-2RS1 — {fmt_dia(LT_BRG_BORE)}×{fmt_dia(LT_BRG_OD)}×{fmt_mm(LT_BRG_W)}, sealed 2RS, C3, −40 to +120°C, 68.9 kN dyn / 49 kN static.",
        f"Caps ×2: {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al. TOP: drum → cap → {FL_BOLTS} → one-piece stub + {fmt_dia(LT_STUB_FLANGE_OD)} flange (nested in the ring bore, {fmt_mm(LT_HUB_RUN_GAP)} short of the bearing) → bearing. BOTTOM: drum → cap → {LSTUB_BOLTS} + {fmt_dia(LT_LSTUB_SPIGOT_D)} spigot → plain {fmt_dia(LT_BRG_BORE)} stub (no flange) → bearing; the lower bearing carries RADIAL load only, and the bottom cap's flex under an operator (~2mm at center for 1kN, {fmt_dia(LT_CAP_OD)}×{fmt_stock(LT_CAP_BOT_T)} 6061, simply supported) is the same with or without a flange.",
        f"Bearing mounts: each SKF 6215 seats in a ring/collar that bolts into a {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel MOUNT PLATE fillet-welded across the {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_FRAME_T)} beam — the ring's {fmt_dia(LT_RING_BOLT_PCD)} bolt circle is far wider than the beam, and the {fmt_in(LT_BRG_PLATE_T)} plate taps directly (no rivet-nuts). Screws: {SEAT_SCREW} — upper ring {RING_SCREWS}, lower collar {COLLAR_SCREWS}; {SEAT_CSK}; {fmt_mm(LT_TOPRING_BOLT_ENGAGE)} (ring) / {fmt_mm(LT_COLLAR_BOLT_ENGAGE)} (collar) of thread in the {fmt_stock(LT_BRG_PLATE_T)} plate, tips inside it. The upper Al ring is hard-anodized (Type III) and assembled with a PTFE barrier compound (Tef-Gel) on its plate face + screws; the lower collar floats. Cap→flange: countersunk bolt in the cap, threading into the TAPPED steel flange (no nut). Full fastening on Sheet 6.",
        f"Axial retention — INNER race: a DIN 471 circlip on the stub shaft each side of each bearing, except the UPPER bearing's beam side, where a {fmt_dia(LT_RETAINER_OD)}×{LT_RETAINER_T} steel END-RETAINER PLATE bolted to the shaft end (M10×25 hex head, 92314A787) clamps the inner-race face, so the hanging load runs through a bolted member, not a lone circlip; it (with its hex head) rises into the mount plate's {fmt_dia(LT_BRG_PLATE_BORE_UP)} center hole, {fmt_mm(LT_RETAINER_CLR)} clear of the fixed beam; the ring keeps only the DIN 472 groove + a land above the bearing. The hole leaves {fmt_mm(round(LT_BRG_PLATE_WELD_L))} of plate→beam fillet weld — far beyond the hanging drum + an operator. OUTER race: the UPPER bearing is LOCATED — the outer race seats on a machined shoulder (bore steps {fmt_dia(LT_BRG_OD)}→{fmt_dia(LT_TOPRING_SHOULDER_D)}, drum side) that carries the hanging load, captured by a DIN 472 retaining ring on the beam side; the LOWER bearing FLOATS (plain {fmt_dia(LT_BRG_OD)} H7 bore, outer race free to slide) so it can't fight thermal growth.",
        f"Shaft seat: the stub shaft seats ONLY in the {fmt_dia(LT_BRG_BORE)} h6 bearing bore — the SKF 6215 IS the 'socket' (off-the-shelf; shaft blueprint on Sheet 6). It TERMINATES just below the beam underside — it does NOT penetrate the beam and needs NO clearance bore; the bearing (in the ring below the beam) carries + locates the drum, and the load goes to the beam through the ring bolts.",
        f"ASSEMBLY SEQUENCE: the ring/collar → mount-plate CSK bolt circle ({fmt_dia(LT_RING_BOLT_PCD)}) sits CLEAR of the {fmt_dia(LT_STUB_FLANGE_OD)} stub flange (turned integral with the stub), so the drum flange passes the bolt heads on assembly. Bolt the ring to the plate FIRST (mount plate + ring + bearing on the beam), THEN insert the drum stub up into the bearing. The {fmt_dia(LT_CAP_OD)} cap (shown broken — it spans well past the bolt circle) then covers the bolts, so servicing them means un-hanging the drum.",
        "This sheet is the hub ASSEMBLY (how the parts stack). Single-part blueprints + bolt patterns: bearing seats + stub-shaft + end cap on SHEET 6; frame members on SHEET 8.",
        "SECTIONS 2.2:1 (isotropic) · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, X_LO + 60, -830, 36, fs=7, font=FONT,
               width=1900, wrap=150, title_color=TITLE_COL)

    # ── Section scale bar (50 mm, to the 2.2:1 section geometry) ─────────────
    sbx, sbz = UX - HALF - 40, -560
    ax.plot([sbx, sbx + 50 * SC], [sbz, sbz], color=C_OUT, lw=1.4, zorder=8)
    for xt in (sbx, sbx + 25 * SC, sbx + 50 * SC):
        ax.plot([xt, xt], [sbz - 10, sbz + 10], color=C_OUT, lw=1.0, zorder=8)
    ax.text(sbx + 25 * SC, sbz - 22, "50 mm  (SECTIONS 2.2:1)", ha="center", va="top",
            fontsize=6.5, color=C_OUT, **FONT, zorder=8)

    title_block(ax, f"SHEET 5 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="BEARING HUB & STUB-SHAFT — ASSEMBLY",
                scale_note="SECTIONS 2.2:1 · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet5.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet5.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 6 — Machined components (single-part blueprints, 1:2)
# The turned/machined metal parts that Sheet 5 assembles: upper Al bearing ring,
# lower steel floor collar, and the stub-shaft + flange. Each: PLAN (end view with
# OD / bore / PCD / bolt holes) + SECTION (thickness) + full dims + material.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet6():
    # PORTRAIT single column — four machined parts stacked, drawn large (page width).
    s2 = 2.2                                                                  # 2.2:1 (rings / collar / stub)
    scc = 0.5                                                                 # 1:2 (the big {fmt_dia(LT_CAP_OD)} end cap)
    CX = 560                                                                  # single-column center
    SEC_DZ = 400                                                             # plan → section drop (rings)
    R_RING, R_COLLAR, R_STUB, R_CAP = -150, -1060, -1990, -3110              # plan-z of each row
    X_LO, X_HI = -260, 1380
    Z_LO, Z_HI = R_CAP - 860, 360                                            # extra bottom margin: wrapped notes clear the title block
    FIG_H = 26.0
    FIG_W = FIG_H * (X_HI - X_LO) / (Z_HI - Z_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")                                                   # ISOTROPIC
    ax.axis("off")
    ax.text(CX, Z_HI - 8, "MACHINED COMPONENTS\nEND CAP + BEARING SEATS + STUB-SHAFT",
            ha="center", va="top", fontsize=11, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)

    def holes(cx, cz, rpcd, n):
        for i in range(n):
            a = math.radians(90 + i * 360.0 / n)
            hx, hy = cx + rpcd * math.cos(a), cz + rpcd * math.sin(a)
            draw_circle(ax, hx, hy, 7, lw=1.0, color=C_OUT, fill=True, fc="white", zorder=8)
            ax.plot([hx - 12, hx + 12], [hy, hy], color=C_OUT, lw=0.5, zorder=9)
            ax.plot([hx, hx], [hy - 12, hy + 12], color=C_OUT, lw=0.5, zorder=9)

    def ring(pz, od, bore, pcd, n, thk, fc, title, mat, bolt_l, weldnote=None, located=False):
        cx = CX
        rod, rbore, rpcd = od / 2 * s2, bore / 2 * s2, pcd / 2 * s2
        sz = pz - SEC_DZ
        ax.text(cx, pz + rod + 82, title, ha="center", va="bottom", fontsize=9.5,
                color=TITLE_COL, fontweight="bold", **FONT, zorder=10)
        draw_circle(ax, cx, pz, rod, lw=1.8, color=C_OUT, fill=True, fc=fc, zorder=5)
        draw_circle(ax, cx, pz, rbore, lw=1.4, color=C_OUT, fill=True, fc="white", zorder=6)
        draw_circle(ax, cx, pz, rpcd, lw=0.9, color=C_CL, ls="--", zorder=6)
        holes(cx, pz, rpcd, n)
        draw_cl_h(ax, cx - rod - 20, cx + rod + 20, pz)
        draw_cl_v(ax, cx, pz - rod - 20, pz + rod + 20)
        draw_dim_h(ax, cx - rod, cx + rod, pz + rod + 6, f"{fmt_dia(od)} OD", fs=7, font=FONT)
        ax.text(cx, pz, f"{fmt_dia(bore)}\nH7", ha="center", va="center", fontsize=7, color=C_DIM, **FONT, zorder=9)
        ax.text(cx, pz - rod - 14, f"{n}× M{LT_SEAT_BOLT_D}×{bolt_l} FLAT HEAD on {fmt_dia(pcd)} PCD · {SEAT_CSK} in the drum-side face",
                ha="center", va="top", fontsize=7.5, color=C_OUT, **FONT, zorder=9)
        tz = thk * s2                                                         # SECTION (annular)
        for xr0, xr1 in ((cx - rod, cx - rbore), (cx + rbore, cx + rod)):
            draw_rect(ax, xr0, sz, xr1 - xr0, tz, fc=fc, lw=1.4, zorder=5)
        if located:
            # LOCATED bearing seat: bore steps {fmt_dia(bore)}→{fmt_dia(bore-8)} to form a SHOULDER (drum-side end)
            # the outer race seats on; a DIN 472 retaining-ring groove at the beam-side end captures it.
            rsh = LT_TOPRING_SHOULDER_D / 2 * s2
            for g in (-1, 1):
                draw_rect(ax, min(cx + g * rsh, cx + g * rbore), sz, rbore - rsh, tz * 0.42, fc=fc, lw=1.0, zorder=6)      # shoulder lip (drum end, outer-race abutment)
                gw = 4.15 * s2                                                                                             # DIN 472 for Ø130: NARROW 4.15mm axial groove/ring (McMaster 98455A170)
                gz = sz + tz * 0.60 - gw / 2                                                                               # beam-side, set well IN from the edge
                draw_rect(ax, min(cx + g * rbore, cx + g * (rbore + 2 * s2)), gz, 2 * s2, gw, fc=BG, lw=0.8, zorder=6)      # groove Ø134×4.15 (2mm deep) cut OUTWARD into the bore wall
                draw_rect(ax, min(cx + g * (rbore - 2 * s2), cx + g * (rbore + 2 * s2)), gz + 0.3 * s2, 4 * s2, gw - 0.6 * s2, fc="#606068", lw=0.8, zorder=7)  # DIN 472 internal ring — narrow, projecting INWARD past the bore to retain the outer race
            ax.text(cx + rod + 100, sz + tz / 2, "LOCATED seat:\nshoulder (drum end)\n+ ring groove (beam end)\n— spec in notes", ha="left",
                    va="center", fontsize=6.2, color=C_OUT, **FONT, zorder=9)
        draw_cl_v(ax, cx, sz - 16, sz + tz + 16)
        draw_dim_v(ax, cx + rod + 36, sz, sz + tz, f"{fmt_mm(thk)}\nTHK", fs=7, right=True, font=FONT)
        # collar: the mount plate fills the space below the section, so its bore dim sits in the open bore
        draw_dim_h(ax, cx - rbore, cx + rbore, sz + tz / 2 if weldnote else sz - 20, f"{fmt_dia(bore)} BORE", fs=6.6,
                   above=bool(weldnote), font=FONT)
        if weldnote:
            # Ø240×12 steel MOUNT PLATE (fillet-welded to the bottom beam) — the collar taps into it
            plate_tz = LT_BRG_PLATE_T * s2
            plate_hw = LT_BRG_PLATE_OD / 2 * s2
            draw_rect(ax, cx - plate_hw, sz - plate_tz, 2 * plate_hw, plate_tz, fc=C_STEEL, lw=1.4, zorder=4)
            for g in (-1, 1):                        # collar bolts (M10 CSK tapped) down into the plate; CSK flush in the collar face
                draw_bolt(ax, cx + g * rpcd, sz + tz - bolt_l * s2 / 2, bolt_l * s2,
                          d=10 * s2, head=1, end="tapped", csk=True, zb=8)
            draw_dim_h(ax, cx - plate_hw, cx + plate_hw, sz - plate_tz - 22, f"{fmt_dia(LT_BRG_PLATE_OD)} MOUNT PLATE", fs=6.4, above=False, font=FONT)
            draw_dim_v(ax, cx + plate_hw + 100, sz - plate_tz, sz, f"{fmt_stock(LT_BRG_PLATE_T)}", fs=6.4, right=True, font=FONT)
            leader(ax, cx - plate_hw + 50, sz - plate_tz / 2, cx - plate_hw - 20, sz - plate_tz - 70,
                   f"{fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} STEEL MOUNT PLATE\n(fillet-welded to the bottom beam; collar taps in — {COLLAR_SCREWS})", fs=6.4, color=C_OUT,
                   ha="right", arrow_style="->", font=FONT)
            mat_z = sz - plate_tz - 128
        else:
            mat_z = sz - 54
        ax.text(cx, mat_z, mat + ("" if not weldnote else f"\n{weldnote}")
                + f"\nM{LT_SEAT_BOLT_D}×{bolt_l} → tapped M{LT_SEAT_BOLT_D} in the {fmt_stock(LT_BRG_PLATE_T)} mount plate: {fmt_mm(bolt_l - thk)} of thread, tip stays inside the plate",
                ha="center", va="top", fontsize=7.5, color=C_OUT, **FONT, zorder=9)

    ring(R_RING, LT_TOPRING_OD, LT_BRG_OD, LT_RING_BOLT_PCD, LT_FRAME_MOUNT_BOLT_TOP, HUB_RING_BELOW + HUB_RING_ABOVE_UP, C_ALUM,
         "UPPER BEARING RING  (2.2:1)", f"6061-T6 Al · {fmt_dia(LT_BRG_OD)} H7 seat + {fmt_dia(LT_TOPRING_SHOULDER_D)} shoulder + DIN 472 groove — LOCATED · HARD-ANODIZED (Type III) · {fmt_mm(HUB_RING_BELOW + HUB_RING_ABOVE_UP)} tall",
         LT_TOPRING_BOLT_L, located=True)
    ring(R_COLLAR, LT_COLLAR_OD, LT_BRG_OD, LT_RING_BOLT_PCD, LT_FRAME_MOUNT_BOLT_BOT, LT_HUB_RING_BELOW_LO + HUB_RING_ABOVE_LO, C_STEEL,
         "LOWER BEARING COLLAR  (2.2:1)", f"A36 steel · plain {fmt_dia(LT_BRG_OD)} H7 bore — FLOATING (outer race slides)", LT_COLLAR_BOLT_L,
         weldnote=f"mount plate fillet-welded to the bottom beam")

    # ── Stub-shaft + flange: flange plan (top) + elevation (below) ───────────
    cx = CX
    sh_r, fl_r, fl_t = LT_BRG_BORE / 2 * s2, LT_STUB_FLANGE_OD / 2 * s2, LT_STUB_FLANGE_T * s2
    shaft_L = LT_STUB_SHAFT_L * s2
    fpz = R_STUB
    ez = R_STUB - 690                                                        # elevation base (flange), shaft up
    ax.text(cx, fpz + fl_r + 82, "STUB-SHAFT + FLANGE  (2.2:1)", ha="center", va="bottom", fontsize=9.5,
            color=TITLE_COL, fontweight="bold", **FONT, zorder=10)
    draw_circle(ax, cx, fpz, fl_r, lw=1.8, color=C_OUT, fill=True, fc=C_STEEL, zorder=5)
    draw_circle(ax, cx, fpz, sh_r, lw=1.4, color=C_OUT, fill=True, fc="#9BA0A8", zorder=6)
    draw_circle(ax, cx, fpz, LT_STUB_FLANGE_PCD / 2 * s2, lw=0.9, color=C_CL, ls="--", zorder=6)
    holes(cx, fpz, LT_STUB_FLANGE_PCD / 2 * s2, LT_STUB_FLANGE_BOLT_N)
    draw_cl_h(ax, cx - fl_r - 20, cx + fl_r + 20, fpz)
    draw_dim_h(ax, cx - fl_r, cx + fl_r, fpz + fl_r + 6, f"{fmt_dia(LT_STUB_FLANGE_OD)} FLANGE", fs=7, font=FONT)
    ax.text(cx, fpz - fl_r - 14, f"{FL_BOLTS} TAPPED on {fmt_dia(LT_STUB_FLANGE_PCD)} PCD\n(cap bolt threads in — no nut)", ha="center", va="top",
            fontsize=7.5, color=C_OUT, **FONT, zorder=9)
    stub_outline(ax, cx, sh_r, fl_r, ez - fl_t, ez, ez + shaft_L, LT_STUB_FILLET_R * s2, lw=1.6, zorder=5)   # ONE turned part
    leader(ax, cx - sh_r - 1, ez + 2, cx - fl_r - 70, ez - fl_t - 6, f"R{fmt_num(LT_STUB_FILLET_R)} FILLET (< bearing r1,2 {fmt_num(LT_BRG_CHAMFER_R)})",
           fs=6.4, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    for zc in (ez + shaft_L - 12, ez + shaft_L - 26):
        ax.plot([cx - sh_r, cx - sh_r + 8], [zc, zc], color=C_OUT, lw=1.2, zorder=8)
        ax.plot([cx + sh_r - 8, cx + sh_r], [zc, zc], color=C_OUT, lw=1.2, zorder=8)
    # M10 tapped hole in the BEAM-SIDE end — UPPER shaft only (end-retainer-plate screw)
    _thd = LT_RETAINER_TAP_DRILL / 2 * s2                                                # tap drill (shown)
    _tdp = LT_RETAINER_TAP_D * s2                                                        # full-thread depth
    draw_rect(ax, cx - _thd, ez + shaft_L - _tdp, 2 * _thd, _tdp, fc="white", lw=1.0, zorder=8)
    _pitch = _tdp / 4
    for _i in range(4):
        _tz = ez + shaft_L - _pitch * (_i + 0.5)
        ax.plot([cx - _thd, cx - _thd + _thd * 0.6], [_tz, _tz + _pitch * 0.35], color=C_OUT, lw=0.6, zorder=9)
        ax.plot([cx + _thd - _thd * 0.6, cx + _thd], [_tz + _pitch * 0.35, _tz], color=C_OUT, lw=0.6, zorder=9)
    leader(ax, cx + _thd, ez + shaft_L - _tdp / 2, cx + fl_r + 70, ez + shaft_L - _tdp / 2,
           f"M10 × {fmt_mm(LT_RETAINER_TAP_D)} FULL THREAD, Ø{fmt_num(LT_RETAINER_TAP_DRILL)} drill\n(beam end, UPPER shaft) — M10×{LT_RETAINER_SCREW_L}\nretainer screw reaches {fmt_mm(LT_RETAINER_SCREW_REACH)}", fs=6.4,
           color=C_OUT, ha="left", arrow_style="->", font=FONT)
    draw_cl_v(ax, cx, ez - fl_t - 16, ez + shaft_L + 16)
    draw_dim_v(ax, cx - fl_r - 34, ez, ez + shaft_L, f"{fmt_mm(LT_STUB_SHAFT_L)} LG\n({fmt_dia(LT_BRG_BORE)})", fs=7, font=FONT)
    draw_dim_v(ax, cx + fl_r + 34, ez - fl_t, ez, f"{fmt_mm(LT_STUB_FLANGE_T)}\nTHK", fs=6.6, right=True, font=FONT)
    ax.text(cx, ez + shaft_L + 16, f"{fmt_dia(LT_BRG_BORE)} h6 stub · circlip groove Ø72 × 2.65 (90154A895) — LOWER shaft: each end (2 clips) · UPPER shaft: drum end only + M10 tapped beam end", ha="center", va="bottom",
            fontsize=7, color=C_DIM, **FONT, zorder=9)
    ax.text(cx, ez - fl_t - 34, f"UPPER: {STUB_FAB}", ha="center",
            va="top", fontsize=7.5, color=C_OUT, **FONT, zorder=9)

    # ── End cap ({fmt_dia(LT_CAP_OD)}) — plan + thickness note (1:2) ─────────────────────────
    ccx, ccz = CX, R_CAP
    cr = LT_CAP_OD / 2 * scc
    ax.text(ccx, ccz + cr + 82, "END CAP ×2  (1:2)", ha="center", va="bottom",
            fontsize=9.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=10)
    draw_circle(ax, ccx, ccz, cr, lw=1.8, color=C_OUT, fill=True, fc=C_ALUM, zorder=5)
    draw_circle(ax, ccx, ccz, LT_STUB_FLANGE_OD / 2 * scc, lw=1.0, color=C_OUT, zorder=6)   # stub-flange footprint
    draw_circle(ax, ccx, ccz, LT_BRG_BORE / 2 * scc, lw=1.2, color="#CC4422", zorder=7)   # Ø75 bore
    holes(ccx, ccz, LT_STUB_FLANGE_PCD / 2 * scc, LT_STUB_FLANGE_BOLT_N)                                     # top cap: flange clearance holes
    draw_circle(ax, ccx, ccz, LT_LSTUB_SPIGOT_D / 2 * scc, lw=1.0, color=C_CL, zorder=7)                   # bottom cap: spigot bore
    for i in range(LT_LSTUB_BOLT_N):                                                                         # bottom cap: stub-end CSK holes
        a = math.radians(45 + 90 * i)
        draw_circle(ax, ccx + LT_LSTUB_PCD / 2 * scc * math.cos(a), ccz + LT_LSTUB_PCD / 2 * scc * math.sin(a), 4.5,
                    lw=0.8, color=C_CL, zorder=8)
    rrc = (LT_CAP_OD / 2 - LT_RIM_LEG / 2) * scc                                         # rim-rivet circle (mid flat leg, Sheet 4)
    for a in map(math.radians, lt_rim_rivet_degs(LT_RIM_RIVET_N)):
        draw_circle(ax, ccx + rrc * math.cos(a), ccz + rrc * math.sin(a), 4,
                    lw=0.7, color="#CC4422", fill=True, fc="#CC4422", zorder=7)
    draw_circle(ax, ccx, ccz, rrc, lw=0.7, color=C_CL, ls="--", zorder=6)
    draw_cl_h(ax, ccx - cr - 20, ccx + cr + 20, ccz)
    draw_cl_v(ax, ccx, ccz - cr - 20, ccz + cr + 20)
    lk_z = ccz - LT_TLOCK_R * scc                                                         # drum-lock tapped hole: bottom cap only,
    draw_circle(ax, ccx, lk_z, LT_TLOCK_THREAD / 2 * scc * 1.6, lw=1.0, color=C_CL, zorder=8)   # 90° off the opening centerline (opening = the rivet gap, right)
    draw_dim_v(ax, ccx - 40, lk_z, ccz, f"R{fmt_mm(LT_TLOCK_R)}", fs=6.4, font=FONT)
    leader(ax, ccx + 8, lk_z - 4, ccx + cr + 40, ccz - cr + 30,
           f"BOTTOM CAP ONLY: M16×1.5 THRU at R{fmt_mm(LT_TLOCK_R)},\n90° off the opening centerline (rivet gap) —\ndrum-lock plunger, Sheet 8 DETAIL L",
           fs=6.4, color=C_CL, ha="left", arrow_style="->", font=FONT)
    ax.text(ccx + cr + 24, ccz, "OPENING CL", ha="left", va="center", fontsize=6.4, color=C_DIM, **FONT, zorder=9)
    draw_dim_h(ax, ccx - cr, ccx + cr, ccz + cr + 6, f"{fmt_dia(LT_CAP_OD)} OD", fs=7, font=FONT)
    ax.text(ccx, ccz - cr - 14,
            f"TOP: {LT_STUB_FLANGE_BOLT_N}× Ø9 CSK on {fmt_dia(LT_STUB_FLANGE_PCD)} PCD (→ tapped flange)\nBOTTOM (blue): {fmt_dia(LT_LSTUB_SPIGOT_D)} H7 spigot bore + {LT_LSTUB_BOLT_N}× Ø9 CSK on {fmt_dia(LT_LSTUB_PCD)} PCD (→ stub end face) + M16×1.5 lock hole · {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al\n"
            f"{LT_RIM_RIVET_N}× {fmt_dia(LT_RIVET_HOLE)} rim-rivet holes, {LT_RIM_RIVET_N // 2} per rim-angle segment @ {fmt_mm(LT_RIM_SEG_L / (LT_RIM_RIVET_N / 2))} (none at the stile)",
            ha="center", va="top", fontsize=7.5, color=C_OUT, **FONT, zorder=9)

    # ── CIRCLIP DETAIL — DIN 471 external ring seated in the Ø75 shaft groove (close-up · 5:1) ──
    CD = 5.0
    ccx2, ccz2 = 980, -2150
    def CDX(mm): return ccx2 + CD * mm
    def CDZ(mm): return ccz2 + CD * mm
    ax.text(ccx2, CDZ(28), "CIRCLIP DETAIL (5:1)\nDIN 471 IN SHAFT GROOVE",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    draw_rect(ax, CDX(-16), CDZ(-22), CD * 16, CD * 44, fc="#9BA0A8", lw=1.6, zorder=5)         # Ø75 shaft body (OD at local x=0)
    draw_rect(ax, CDX(-1.5), CDZ(-1.325), CD * 1.5, CD * 2.65, fc=BG, lw=0.8, zorder=6)         # groove notch — Ø72 × 2.65 cut into the OD
    draw_rect(ax, CDX(-1.5), CDZ(-1.25), CD * 3.3, CD * 2.5, fc="#565660", lw=1.1, zorder=8)    # DIN 471 ring — seated in the groove, MAJORITY projecting OUT past the OD
    draw_rect(ax, CDX(0), CDZ(1.25), CD * 12, CD * 16, fc=C_STEEL, lw=1.2, zorder=6)            # bearing inner race — bore on the shaft, end face butts the circlip
    ax.plot([CDX(0), CDX(0)], [CDZ(-22), CDZ(22)], color=C_CL, ls="--", lw=0.7, zorder=7)       # Ø75 OD reference line
    draw_dim_v(ax, CDX(-20), CDZ(-1.325), CDZ(1.325), "2.65mm\n(DIN 471)", fs=6.0, font=FONT)   # groove width
    leader(ax, CDX(1.8), CDZ(0.2), CDX(15), CDZ(-13),
           "DIN 471 EXTERNAL CIRCLIP\n(McMaster 90154A895) — seated in\nthe Ø72 × 2.65 shaft groove,\nprojecting ~1.8mm past the Ø75 OD\nto retain the bearing inner race",
           fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, CDX(7), CDZ(9), CDX(15), CDZ(15), "BEARING INNER RACE\n(end face butts the circlip)", fs=6.0, color=C_DIM, ha="left", arrow_style="->", font=FONT)
    leader(ax, CDX(-11), CDZ(-15), CDX(-20), CDZ(-19), f"SHAFT {fmt_dia(LT_BRG_BORE)} h6\n(groove Ø72)", fs=6.0, color=C_DIM, ha="right", arrow_style="->", font=FONT)

    notes = [
        "MACHINED COMPONENTS  (end cap + bearing seats + stub-shaft — assembled on Sheet 5)",
        f"Bearing seat bores {fmt_dia(LT_BRG_OD)} H7 for the SKF 6215 OD. Stub shaft {fmt_dia(LT_BRG_BORE)} h6, circlip groove Ø72 × 2.65 (INNER-race retention; McMaster 90154A895, ext, Ø75). LOWER shaft (NO flange — radial load only): plain {fmt_dia(LT_BRG_BORE)} h6 × {fmt_mm(LT_STUB_BOT_L)} 1045, {fmt_dia(LT_LSTUB_SPIGOT_D)} × {fmt_mm(LT_LSTUB_SPIGOT_L)} spigot into the bottom cap, {LSTUB_BOLTS} tapped in its end face on {fmt_dia(LT_LSTUB_PCD)} PCD (ligament {fmt_mm(LT_LSTUB_LIG)}); a groove each side of the bearing (2 clips). UPPER shaft (carries the hang): drum-side groove only — the beam-side clip is REPLACED by a bolted END-RETAINER PLATE ({fmt_dia(LT_RETAINER_OD)} × {LT_RETAINER_T} mild steel, central Ø11 thru for an M10×{LT_RETAINER_SCREW_L} hex-head screw, 92314A787) into an M10 × {fmt_mm(LT_RETAINER_TAP_D)} full-thread hole (Ø{fmt_num(LT_RETAINER_TAP_DRILL)} tap drill) in the beam-side shaft end; its rim clamps the inner-race face, so the hang is on a bolted member, not one circlip. OUTER race — UPPER ring LOCATED: the bore steps {fmt_dia(LT_BRG_OD)}→{fmt_dia(LT_TOPRING_SHOULDER_D)} to form a ~4mm-high shoulder (drum end, outer-race abutment) + a retaining-ring groove Ø134 × 4.15 (beam end; McMaster 98455A170, int, Ø130). LOWER collar: plain {fmt_dia(LT_BRG_OD)} H7 bore, FLOATING (outer race free to slide — the upper bearing is the located one).",
        f"FASTENING — cap → flange: M8 countersunk bolt in the cap (Ø9 clearance) threading into the TAPPED stub-shaft flange on the {fmt_dia(LT_STUB_FLANGE_PCD)} PCD — the flange is a machined steel part, so it is tapped directly (no nut; bolt ends flush in the flange). Ring + collar → MOUNT PLATE: {SEAT_SCREW} — ring {RING_SCREWS}, collar {COLLAR_SCREWS} ({SEAT_CSK}; {fmt_mm(LT_TOPRING_BOLT_ENGAGE)} / {fmt_mm(LT_COLLAR_BOLT_ENGAGE)} of thread in the {fmt_stock(LT_BRG_PLATE_T)} plate, tips inside it) — tapped into the {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel plate that is fillet-welded across the {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_FRAME_T)} beam (steel↔steel — part of the cage weldment); the {fmt_in(LT_BRG_PLATE_T)} plate is thick enough to tap directly, so no rivet-nuts, and the wide plate catches the {fmt_dia(LT_RING_BOLT_PCD)} bolt circle the {fmt_stock(LT_AXLE_BEAM_W)} beam cannot.",
        f"UPPER RING FINISH: HARD-ANODIZE the 6061 ring all over, MIL-A-8625 Type III (~50µm). The coating grows ~25µm per surface, so machine the {fmt_dia(LT_BRG_OD)} H7 bore, the {fmt_dia(LT_TOPRING_SHOULDER_D)} shoulder and the DIN 472 groove +0.05mm on Ø before anodizing so the fits hold after coating. Assemble with Tef-Gel (or an equivalent PTFE barrier compound) on the ring↔plate face and on the {LT_FRAME_MOUNT_BOLT_TOP} screws — the anodize + compound keep the Al ring off the steel plate and bearing (no pad, no geometry change).",
        "RINGS + STUB 2.2:1 · CAP 1:2 (isotropic) · bolt holes shown enlarged · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, X_LO + 40, R_CAP - cr - 150, 24, fs=6, font=FONT, width=1560, wrap=138, title_color=TITLE_COL)

    title_block(ax, f"SHEET 6 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="MACHINED COMPONENTS — END CAP + BEARING SEATS + STUB-SHAFT",
                scale_note="RINGS + STUB 2.2:1 · CAP 1:2 · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.02, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet6.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet6.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 7 — Light-lock verification (access + light-path + seals)
# Panel A: an operator fits the open drum bore. Panel B: three drum rotations prove
# no straight-through EXT↔INT light path (the drum's opaque wall always blocks one
# side). Panel C: the running-gap brush + end foam seal details.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet7():
    HR, DR = LT_HOUSING_R, LT_DRUM_OR
    OD = LT_OPENING_DEG
    SHO, DEP = 520, 330                     # operator plan footprint (mm)
    GREEN, AMBER = "#2E8B57", "#D08000"
    HOUS, DRUMC = "#2E5E8C", "#B5732E"      # fixed housing / rotating drum

    fig, ax = plt.subplots(figsize=(20, 21.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(-130, 2130); ax.set_ylim(-1260, 1460)
    ax.set_aspect("equal"); ax.axis("off")

    def arc(cx, cy, r, gaps, lw, color, z=5):
        step = 0.4
        n = int(360 / step) + 1
        xs, ys = [], []
        for i in range(n):
            deg = i * step
            openm = any(abs((deg - gc + 180) % 360 - 180) <= gw / 2 for gc, gw in gaps)
            if openm:
                xs.append(float("nan")); ys.append(float("nan"))
            else:
                t = math.radians(deg)
                xs.append(cx + r * math.cos(t)); ys.append(cy + r * math.sin(t))
        ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="butt", zorder=z)

    def zones(cx, cy, w):
        draw_rect(ax, cx - w, cy - w, 2 * w, w, fc="#EEF2F8", color="none", zorder=1)
        draw_rect(ax, cx - w, cy, 2 * w, w, fc="#EEF6EE", color="none", zorder=1)
        ax.plot([cx - w, cx + w], [cy, cy], color=C_DIM, lw=0.8, ls=(0, (5, 3)), zorder=2)

    def sun(x, y, s=28):
        ax.add_patch(mpatches.Circle((x, y), s, fc="#FFD24D", ec=AMBER, lw=1.2, zorder=8))
        for a in range(0, 360, 45):
            r = math.radians(a)
            ax.plot([x + s * 1.2 * math.cos(r), x + s * 1.7 * math.cos(r)],
                    [y + s * 1.2 * math.sin(r), y + s * 1.7 * math.sin(r)], color=AMBER, lw=1.3, zorder=8)

    ax.text(1000, 1415, "REVOLVING LIGHT-TRAP — PASSES BOTH TESTS",
            ha="center", fontsize=15, fontweight="bold", color=C_OUT, **FONT)
    ax.text(1000, 1378, f"Fixed Ø{int(round(2 * HR))} housing (two {OD}° openings, 180° apart) + single-opening C-shell drum",
            ha="center", fontsize=9, color=GREEN, **FONT)
    ax.plot([-130, 2130], [660, 660], color=C_DIM, lw=1.0, ls=(0, (6, 4)), zorder=3)

    # ── PANEL A — person fit ──
    ax.text(-110, 1352, "A.  PERSON FIT  —  open drum bore, no fins", ha="left",
            fontsize=12, fontweight="bold", color=C_OUT, **FONT)
    Acx, Acy, s = 470, 940, 0.78
    Rd, ORd = HR * s, DR * s
    zones(Acx, Acy, Rd + 64)
    arc(Acx, Acy, Rd, [(90, OD), (270, OD)], 6, HOUS, 5)
    arc(Acx, Acy, ORd, [(270, OD)], 4, DRUMC, 6)
    ax.add_patch(mpatches.Ellipse((Acx, Acy), SHO * s, DEP * s, fc=GREEN, ec="#16613a",
                                  lw=1.3, alpha=0.40, zorder=7))
    ax.text(Acx, Acy + 35, f"operator\n~{SHO}×{DEP}\nfits the bore", fontsize=6.8, color="#16613a",
            **FONT, ha="center", va="center", zorder=8)
    ax.text(Acx, Acy + Rd + 22, "INTERIOR / walkway (exit)", fontsize=7.5, color=GREEN,
            **FONT, fontweight="bold", ha="center")

    # ── VERDICT box (top-right) ──
    v_x, v_y, v_w, v_h = 900, 900, 1200, 300
    ax.add_patch(mpatches.FancyBboxPatch((v_x, v_y), v_w, v_h,
                                         boxstyle="round,pad=6,rounding_size=12",
                                         fc="#EAF6EE", ec=GREEN, lw=1.6, zorder=2))
    ax.text(v_x + 20, v_y + v_h - 22, "VERDICT  ✓  PASS — no daylight path at any rotation", ha="left",
            va="center", fontsize=12.5, fontweight="bold", color=GREEN, **FONT)
    for i, line in enumerate([
        "The two housing openings are 80° wide and 180° apart, so the 80° drum opening can",
        "never reach both at once. The housing's solid wall always covers the opening the drum",
        "isn't aligned with — light enters the bore but never exits to the interior. A fixed",
        "housing (the seal is the housing geometry, not the panel aperture) does the work.",
        "Foam end-seal RINGS cut the spaces beyond the caps off both openings (panel C).",
    ]):
        ax.text(v_x + 20, v_y + v_h - 72 - i * 44, line, ha="left", va="center", fontsize=8, color="#16361f", **FONT)

    # ── PANEL B — light-tight at every rotation ──
    ax.text(-110, 600, "B.  LIGHT-TIGHT AT EVERY ROTATION", ha="left", fontsize=12,
            fontweight="bold", color=C_OUT, **FONT)
    Bcy, bs = 340, 0.52
    Rd, ORd = HR * bs, DR * bs
    for bx, (da, ttl, desc) in zip(
            [370, 1090, 1810],
            [(270, "1 · ENTER", "exterior open; interior\ncovered by drum →\nlight enters bore + end\nspaces, no exit"),
             (0,   "2 · TRANSIT", "drum opening at the side;\nboth openings covered →\nbore + end spaces sealed"),
             (90,  "3 · EXIT", "interior open to walkway;\nexterior covered by drum →\nno daylight in the bore\nor the end spaces")]):
        zones(bx, Bcy, Rd + 58)
        arc(bx, Bcy, Rd, [(90, OD), (270, OD)], 5, HOUS, 5)
        arc(bx, Bcy, ORd, [(da, OD)], 4, DRUMC, 6)
        sun(bx - Rd - 30, Bcy - Rd * 0.5)
        ax.text(bx, Bcy + Rd + 22, ttl, ha="center", fontsize=9.5, fontweight="bold", color=GREEN, **FONT)
        ax.text(bx, Bcy - Rd - 48, desc, ha="center", va="top", fontsize=7, color=C_DIM, **FONT)
        if da == 270:
            ax.annotate("", xy=(bx, Bcy + ORd * 0.92), xytext=(bx, Bcy - Rd - 24),
                        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=2.0), zorder=9)
            ax.plot([bx], [Bcy + ORd], marker="x", ms=9, mew=2.4, color=GREEN, zorder=10)
        else:
            ax.annotate("", xy=(bx, Bcy - ORd * 0.92), xytext=(bx, Bcy - Rd - 24),
                        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=2.0), zorder=9)
            ax.plot([bx], [Bcy - ORd], marker="x", ms=9, mew=2.4, color=GREEN, zorder=10)

    # ── PANEL C — running-gap + axial-end seals (detail carried from the seal study) ──
    ax.plot([-130, 2130], [-30, -30], color=C_DIM, lw=1.0, ls=(0, (6, 4)), zorder=3)
    ax.text(-110, -100, "C.  RUNNING-GAP + AXIAL-END SEALS", ha="left", fontsize=12,
            fontweight="bold", color=C_OUT, **FONT)

    lz = -180
    keys = [(HOUS, "FIXED HOUSING (outer)", 6.0),
            (DRUMC, "ROTATING DRUM (inner)", 5.0),
            ("#4A4A4A", f"WIPER STRIP ×{LT_WIPER_N} (on drum)", 3.4),
            (AMBER, "LIGHT PATH (ray)", 2.0)]
    lx = -80
    for col, lab, w in keys:
        ax.plot([lx, lx + 70], [lz, lz], color=col, lw=w, zorder=9)
        ax.text(lx + 85, lz, lab, ha="left", va="center", fontsize=7.5, color=C_OUT, **FONT, zorder=9)
        lx += 560

    ax.text(1815, -900,
            "SEAL CROSS-SECTIONS\n\nrunning-gap brush (radial)\n→ SHEET 4 HOLDER PROFILE\n\ntop-end foam seal\n→ SHEET 12 (drawn 1.5:1)",
            ha="center", va="center", fontsize=9, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=9,
            bbox=dict(boxstyle="round,pad=0.9", fc="#EEF3F8", ec=C_OUT, lw=1.4))

    # END SPACES — plan of the foam end-seal ring (drum at ENTER): the space beyond each cap is cut off
    # from both housing openings; its only link is to the drum bore, past the cap edge at the drum opening.
    Ecx, Ecy, es = 1480, -500, 0.44
    Rh, Rdr, Rf = HR * es, DR * es, (HR + DR) / 2 * es
    ax.text(Ecx, Ecy + Rh + 70, "END SPACES — FOAM END-SEAL RING (plan, drum at ENTER)", ha="center", fontsize=8.5,
            fontweight="bold", color=C_OUT, **FONT)
    ax.add_patch(mpatches.Circle((Ecx, Ecy), Rdr - 2, fc="#F3EEE4", ec="none", zorder=2))
    arc(Ecx, Ecy, Rh, [(90, OD), (270, OD)], 5, HOUS, 5)
    arc(Ecx, Ecy, Rdr, [(270, OD)], 4, DRUMC, 6)
    arc(Ecx, Ecy, Rf, [], 3.2, "#111111", 7)
    for ang in (90, 270):
        ax.plot([Ecx + Rf * math.cos(math.radians(ang))], [Ecy + Rf * math.sin(math.radians(ang))], marker="x", ms=8, mew=2.2,
                color=GREEN, zorder=9)
    sun(Ecx - Rh - 40, Ecy - Rh * 0.6, s=18)
    ax.annotate("", xy=(Ecx, Ecy - Rdr * 0.55), xytext=(Ecx, Ecy - Rh - 30),
                arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.6), zorder=9)
    leader(ax, Ecx + 8, Ecy + Rf + 4, Ecx + Rh + 50, Ecy + Rh + 10,
           "both openings sealed\nfrom the end space", fs=6.5, color=GREEN, ha="left", arrow_style="->", font=FONT)
    leader(ax, Ecx + Rf, Ecy, Ecx + Rh + 50, Ecy + 10,
           f"FOAM RING: {int(round(180 - LT_OPENING_DEG))}° arcs on the\nhousing + {LT_OPENING_DEG}° across each\nopening (sill / header band)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, Ecx + Rdr * 0.3, Ecy - Rdr * 0.85, Ecx + Rh + 50, Ecy - Rh + 10,
           "only link: drum bore ↔ end\nspace, past the cap edge\nat the drum opening", fs=6.5, color=AMBER, ha="left",
           arrow_style="->", font=FONT)

    notes = [
        "SEALS & LIGHT-PATH",
        "Amber rays = the light path — daylight enters an aligned opening and is stopped by the drum's opaque wall before it can reach the far opening; at mid-rotation both openings are blocked at entry.",
        f"Running-gap wiper: {LT_WIPER_N}× vertical McMaster 74405T126 strip brushes (5/16\" backing, 0.010\" BLACK nylon, {fmt_mm(LT_WIPER_TRIM)} trim) slid into 8813T426 center-channel Al holders bonded + FLANGE-RIVETED to the rotating drum OD at {LT_WIPER_SPACING:.1f}° spacing, the end pair with their flanges inside the opening-edge channels ({fmt_in(LT_RIVET_D)} blind rivets, McMaster 97525A425, or 97525A440 through the channel, ONE row @ {LT_HOLDER_RIVET_PITCH}mm along one side of the channel); the {fmt_mm(LT_WIPER_HOLDER_H)} holder clears the bore by {fmt_mm(LT_RUN_GAP - LT_WIPER_HOLDER_H)} and the bristles lay over onto it across the {fmt_mm(LT_RUN_GAP)} gap. 8 ft stock → each line is ONE continuous piece, stopping short of the end-seal bands.",
        f"Strip count: {LT_WIPER_SPACING:.1f}° spacing on the drum wall and {LT_WIPER_SPACING_OPEN:.0f}° across the drum opening, both ≤ the {int(round(180 - LT_OPENING_DEG))}° housing material arc, so ≥1 strip always sits in each arc between the openings at every rotation → the annular gap can never carry light EXT↔INT.",
        f"Top + bottom ends: a {fmt_in(LT_END_SEAL_T)} black EPDM foam RING at each end — the two {int(round(180 - LT_OPENING_DEG))}° arcs on the fixed housing bore + a {LT_OPENING_DEG}° arc across each opening on the sill / header band — compressed by the drum OD, closes the running gap so a ray can't bypass the brushes over the top/bottom — SEE SHEET 12. The brushes seal the gap circumferentially; the foam rings seal its ends.",
        f"End spaces (above the top cap, below the bottom cap): the ring shuts them off both housing openings, so each reaches only the drum bore, round the cap edge where the drum opening passes ({fmt_mm(LT_END_SEAL_R - LT_END_SEAL_T - LT_CAP_OD / 2)} clear of the free foam face) — and the bore faces at most one opening. No EXT↔INT path runs through them at any rotation.",
        f"Light-tight by geometry: each opening {LT_OPENING_DEG}° (<90°); the drum's {LT_SHELL_ARC}° wall bridges the two 180°-apart housing openings at every rotation. Interior flat-black; residual scatter killed at the matte wall. ALL DIMS IN mm.",
    ]
    draw_notes(ax, notes, -80, -280, 34, fs=7, font=FONT, width=1200, wrap=120,
               title_color=TITLE_COL)

    title_block(ax, f"SHEET 7 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="LIGHT-LOCK VERIFICATION — ACCESS · LIGHT-PATH · SEALS",
                scale_note="PLAN VIEWS · NOT TO SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap",
                height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet7.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet7.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 8 — Support frame, general arrangement
# The integrated steel welded box cage (part of the swing-panel frame) that carries
# both SKF 6215 bearings + the fixed housing. ELEVATION (left) + PLAN (top-right).
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet8():
    CX, CY, HR = DRUM_CX, DRUM_CY, LT_HOUSING_R
    Z_DBOT, Z_DTOP = LT_DRUM_Z_BOT, DRUM_H_LT              # drum extent (shell + caps)
    Z_CBOT, Z_CTOP = LT_CAGE_BOT, LT_CAGE_TOP              # cage: posts + top/bottom axle beams
    Z_HBOT, Z_HTOP = LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP    # fixed housing skin (spans beam-to-beam)
    RHS = LT_FRAME_RHS
    cx0, cx1, cyl, cyr = DRUM_CAGE_X0, DRUM_CAGE_X1, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R
    cW_x, cW_y, cH = cx1 - cx0, cyr - cyl, Z_CTOP - Z_CBOT
    PLd = LT_FRAME_PLATE_T * 3          # plate draw thickness (exaggerated)

    # View placements (generic fig units, mm-scaled)
    EX, EZ = 0, 0                        # ELEVATION origin (Yd→x, Z→z)
    PX, PZ = cW_y + 780, cH - cW_y       # PLAN origin (X→x, Yd→z), top-right

    def fe(yd, z):   # elevation map
        return (EX + (yd - cyl), EZ + (z - Z_CBOT))

    def fp(x, yd):   # plan map
        return (PX + (x - cx0), PZ + (yd - cyl))

    X_LO, X_HI = -560, PX + cW_x + 360
    Z_LO, Z_HI = -1180, cH + 300                    # extra bottom room: wrapped notes clear the title block
    FIG_W = 20.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    def rrect(p0, w, h, **kw):
        draw_rect(ax, p0[0], p0[1], w, h, **kw)

    # ══ ELEVATION (looking along −X: Yd horizontal, Z vertical) ═══════════════
    ax.text(*fe(cyl + cW_y / 2, Z_CTOP + 170), s="ELEVATION — LOOKING ALONG DRUM AXIS DEPTH",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=15)
    BH = LT_AXLE_BEAM_H
    # housing skin (outer light-seal) — spans BEAM-to-BEAM, past the drum caps
    for yd in (CY - HR, CY + HR - LT_HOUSING_T):
        rrect(fe(yd, Z_HBOT), LT_HOUSING_T, Z_HTOP - Z_HBOT, fc="#DDE4EC", lw=1.2, zorder=5)
    # drum shell inside — spans the FULL drum height so its inner face laps to both caps (no gap)
    for yd in (CY - LT_DRUM_OR, CY + LT_DRUM_OR - LT_DRUM_T):
        rrect(fe(yd, Z_DBOT), LT_DRUM_T, Z_DTOP - Z_DBOT, fc=C_LT_DRUM, lw=1.0, zorder=5)
    # drum caps (Al) — top + bottom. Drawn to the shell INNER face (the cap nests inside the shell
    # + rim-angle lap) so the cap edge sits flush with the drum inner wall — no phantom gap in the GA.
    cap_w = 2 * (LT_DRUM_OR - LT_DRUM_T)
    for zc in (Z_DTOP - LT_CAP_TOP_T, Z_DBOT):
        rrect(fe(CY - cap_w / 2, zc), cap_w, LT_CAP_TOP_T, fc=C_ALUM, lw=1.0, zorder=6)
    # top + bottom AXLE-SUPPORT BEAMS (50×50 RHS, span Yd) — CLEAR of the drum caps
    rrect(fe(cyl, Z_CTOP - BH), cW_y, BH, fc=C_STEEL, lw=1.4, zorder=7)
    rrect(fe(cyl, Z_CBOT), cW_y, LT_BBEAM_H, fc=C_STEEL, lw=1.4, zorder=7)
    # bearing MOUNT PLATES (Ø240 steel) — the Ø240 ring/collar bolt to THESE, welded across
    # the 50mm beam (the Ø200 bolt circle is far wider than the beam → only 2/6 would hit it).
    for zp in (LT_TBEAM_Z0 - LT_BRG_PLATE_T, LT_BBEAM_Z1):
        rrect(fe(CY - LT_BRG_PLATE_OD / 2, zp), LT_BRG_PLATE_OD, LT_BRG_PLATE_T, fc="#9AA0A8", lw=1.3, zorder=8)
    # 4 corner posts → in elevation the front/back pairs overlap: 2 vertical RHS
    for yd in (cyl, cyr - RHS):
        rrect(fe(yd, Z_CBOT), RHS, cH, fc=C_STEEL, lw=1.4, zorder=4)
    # FILLET WELDS (typ.) at every post↔beam joint — red triangles in the re-entrant corners
    ws = 16
    for yd, s in ((cyl + RHS, 1), (cyr - RHS, -1)):
        for zbw, zdir in ((Z_CTOP - BH, -1), (Z_CBOT + LT_BBEAM_H, 1)):
            px, pz = fe(yd, zbw)
            ax.add_patch(mpatches.Polygon([(px, pz), (px + s * ws, pz), (px, pz + zdir * ws)],
                                          closed=True, fc="#CC4422", ec="#CC4422", zorder=10))
    # fillet welds — each Ø240 mount plate to its beam (steel↔steel, at both Yd edges of the plate)
    for yw, sw in ((CY - LT_BRG_PLATE_OD / 2, -1), (CY + LT_BRG_PLATE_OD / 2, 1)):
        for zj, zdir in ((LT_TBEAM_Z0, -1), (LT_BBEAM_Z1, 1)):
            px, pz = fe(yw, zj)
            ax.add_patch(mpatches.Polygon([(px, pz), (px + sw * ws, pz), (px, pz + zdir * ws)],
                                          closed=True, fc="#CC4422", ec="#CC4422", zorder=10))
    # bearings on the axis: UPPER hangs BELOW the top beam (drum suspended), LOWER sits ABOVE
    # the bottom beam (floating). Each is offset from its cap by the stub-shaft standoff.
    z_ubrg = Z_DTOP + LT_BRG_STANDOFF        # upper bearing bottom — above the top cap, below the top beam
    z_lbrg = LT_LBRG_Z0                     # lower bearing bottom — below the bottom cap, above the bottom beam
    # bearing-seat RING (upper, hard-anodized Al) / COLLAR (lower, steel) — Ø240, seats the SKF 6215 and
    # bolts up/down to the mount plate (matches the Sheet 1/5 hub); drawn BEHIND the bearing.
    rrect(fe(CY - LT_TOPRING_OD / 2, LT_TOPRING_Z0), LT_TOPRING_OD, LT_TOPRING_H, fc=C_ALUM, lw=1.0, zorder=6)
    rrect(fe(CY - LT_COLLAR_OD / 2, LT_COLLAR_Z0), LT_COLLAR_OD, LT_COLLAR_H, fc=C_STEEL, lw=1.0, zorder=6)
    for z_brg in (z_ubrg, z_lbrg):
        rrect(fe(CY - LT_BRG_OD / 2, z_brg), LT_BRG_OD, LT_BRG_W, fc="#B0B0B8", lw=1.2, zorder=8)
        rrect(fe(CY - LT_BRG_BORE / 2, z_brg), LT_BRG_BORE, LT_BRG_W, fc="white", lw=0.8, zorder=9)
    # Steel stub-shaft FLANGE on each cap (CSK-bolted), nested in the ring/collar bore → the Ø75 shaft
    # rises FROM the flange (matches the Sheet 5/6 hub).
    _FL = LT_STUB_FLANGE_T
    rrect(fe(CY - LT_STUB_FLANGE_OD / 2, Z_DTOP), LT_STUB_FLANGE_OD, _FL, fc="#9AA0A8", lw=1.0, zorder=7)           # top flange
    # stub shafts on the axis (flange → bearing; the bearing decouples them from the fixed beam)
    rrect(fe(CY - LT_BRG_BORE / 2, Z_DTOP + _FL), LT_BRG_BORE, (z_ubrg + LT_BRG_W) - (Z_DTOP + _FL), fc="#9BA0A8", lw=0.8, zorder=7)
    rrect(fe(CY - LT_BRG_BORE / 2, Z_DBOT - LT_STUB_BOT_L), LT_BRG_BORE, LT_STUB_BOT_L, fc="#9BA0A8", lw=0.8, zorder=7)
    # DRUM LOCK — receiver blocks on the bottom-beam top (both sides) + the plunger in the bottom cap,
    # shown over the far block (the drum is drawn in its ENTER pose); detail L.
    for yd in LT_TLOCK_YD:
        rrect(fe(yd - LT_TLOCK_BLK_L / 2, LT_BBEAM_Z1), LT_TLOCK_BLK_L, LT_TLOCK_BLK_H, fc="#E8B0A8", lw=1.0, zorder=8)
    _pl = LT_TLOCK_YD[1]
    _fl = Z_DBOT + LT_CAP_BOT_T
    _k0 = _fl + LT_TLOCK_KNOB_TOP - LT_TLOCK_KNOB_L
    rrect(fe(_pl - LT_TLOCK_COLLAR_D / 2, _fl), LT_TLOCK_COLLAR_D, LT_TLOCK_COLLAR_T, fc="#8C929A", lw=0.8, zorder=8)
    rrect(fe(_pl - LT_TLOCK_NECK_D / 2, _fl + LT_TLOCK_COLLAR_T), LT_TLOCK_NECK_D, _k0 - _fl - LT_TLOCK_COLLAR_T, fc="#8C929A", lw=0.8, zorder=8)
    rrect(fe(_pl - LT_TLOCK_KNOB_D / 2, _k0), LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_L, fc="#8C929A", lw=0.8, zorder=8)
    lock_lbl_dx, lock_lbl_dz = 420, 330                                       # callout spot, clear of the drum outline
    leader(ax, *fe(_pl, _fl + LT_TLOCK_KNOB_TOP), *fe(cyr - lock_lbl_dx, Z_CBOT + lock_lbl_dz),
           f"DRUM LOCK — plunger in the bottom cap at R{fmt_mm(LT_TLOCK_R)}\n+ receiver block each side on the bottom beam\n(Yd {LT_TLOCK_YD[0]} / {LT_TLOCK_YD[1]}) — DETAIL L",
           fs=6.3, color="#A03020", ha="center", arrow_style="->", font=FONT, lbl_bg=True)
    draw_cl_v(ax, fe(CY, 0)[0], fe(CY, Z_CBOT)[1] - 80, fe(CY, Z_CTOP)[1] + 80)
    # panel-rail tie context (ghost above/below the cage)
    for z0 in (Z_CTOP + 6, Z_CBOT - 55):
        rrect(fe(cyl - 90, z0), cW_y + 180, 50, fc="#EDEDED", lw=0.8, zorder=2)
    # elevation dims + labels
    draw_dim_v(ax, fe(cyl, 0)[0] - 30, fe(cyl, Z_CBOT)[1], fe(cyl, Z_CTOP)[1],
               f"{fmt_mm(cH)} POST H", fs=7, font=FONT)
    draw_dim_v(ax, fe(cyr, 0)[0] + 70, fe(cyr, Z_DBOT)[1], fe(cyr, Z_DTOP)[1],
               f"{fmt_mm(Z_DTOP - Z_DBOT)} DRUM", fs=6.6, right=True, font=FONT)
    draw_dim_h(ax, fe(cyl, 0)[0], fe(cyr, 0)[0], fe(0, Z_CTOP)[1] + 90,
               f"{fmt_mm(LT_AXLE_BEAM_SPAN)} BEAM SPAN (Yd)", fs=7, font=FONT)
    leader(ax, *fe(cyr - RHS / 2, Z_CTOP * 0.62), *fe(cyr + 130, Z_CTOP * 0.66),
           f"CORNER POST\n{fmt_tube(RHS, RHS, LT_FRAME_T)} RHS (×4)\nwelded into panel rails",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, *fe(cyl + 150, Z_CTOP - BH / 2), *fe(cyl - 80, Z_CTOP + 110),
           f"TOP AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} SHS\nCLEAR above the cap — bearing\nhangs below (drum hangs from it)",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, *fe(cyl + 150, Z_CBOT + LT_BBEAM_H / 2), *fe(cyl + 280, Z_CBOT - 130),
           f"BOTTOM AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_BBEAM_H, LT_AXLE_BEAM_T)} RHS\n+ floor anchor (lower bearing sits above it)",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, *fe(CY + LT_BRG_OD / 2, z_ubrg + LT_BRG_W / 2),
           *fe(CY + 370, z_ubrg + 265), "SKF 6215 ×2\n(upper hangs below top beam;\nlower floats above bottom beam)", fs=6.5,
           color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, *fe(CY - LT_BRG_PLATE_OD / 2, LT_TBEAM_Z0 - LT_BRG_PLATE_T / 2),
           *fe(cyl - 80, Z_CTOP * 0.80), f"BEARING MOUNT PLATE {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)}\nwelded across the beam — ring bolts to THIS\n({fmt_dia(LT_RING_BOLT_PCD)} bolt circle » {fmt_stock(LT_AXLE_BEAM_W)} beam)", fs=6.3,
           color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, *fe(CY - HR + LT_HOUSING_T, Z_DTOP * 0.4), *fe(cyl - 80, Z_DTOP * 0.34),
           f"FIXED HOUSING {fmt_dia(DRUM_D)}\n(outer skin, beam-to-beam — Sheet 9)", fs=6.5, color=C_OUT,
           ha="right", arrow_style="->", font=FONT)

    # ══ PLAN (top-down: X horizontal, Yd vertical) ════════════════════════════
    ax.text(*fp(cx0 + cW_x / 2, cyl - 150), s="PLAN — LOOKING DOWN",
            ha="center", va="top", fontsize=8.5, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=15)
    hc = fp(CX, CY)
    # housing + drum circles (background)
    draw_circle(ax, hc[0], hc[1], LT_DRUM_OR, lw=1.0, color=C_LT_DRUM, fill=True,
                fc="#F1ECE0", zorder=3)
    draw_circle(ax, hc[0], hc[1], HR, lw=1.6, color=C_OUT, zorder=4)
    draw_circle(ax, hc[0], hc[1], HR - LT_HOUSING_T, lw=0.8, color=C_DIM, zorder=4)
    # perimeter box frame — 4 rails between the corner posts
    rrect(fp(cx0, cyl), cW_x, RHS, fc=C_STEEL, lw=1.2, zorder=5)
    rrect(fp(cx0, cyr - RHS), cW_x, RHS, fc=C_STEEL, lw=1.2, zorder=5)
    rrect(fp(cx0, cyl), RHS, cW_y, fc=C_STEEL, lw=1.2, zorder=5)
    rrect(fp(cx1 - RHS, cyl), RHS, cW_y, fc=C_STEEL, lw=1.2, zorder=5)
    # 4 corner posts — CUT cross-section (looking down the vertical RHS) → drawn HOLLOW
    for xx in (cx0, cx1 - RHS):
        for yy in (cyl, cyr - RHS):
            px, pz = fp(xx, yy)
            tube_rect(ax, px, pz, RHS, RHS, LT_FRAME_T, fc="#9BA0A8", lw=1.2, zorder=6)
    # AXLE BEAM — spans Yd at the drum axis X, central bearing at midspan
    rrect(fp(CX - LT_AXLE_BEAM_W / 2, cyl), LT_AXLE_BEAM_W, cW_y, fc=C_STEEL, lw=1.4, zorder=7)
    # FILLET WELDS (plan) — small red triangles at each member junction (fp-based, orientation-safe)
    wsp = 16

    def weld_tri(Xc, Ydc, Xd, Ydd):
        ax.add_patch(mpatches.Polygon([fp(Xc, Ydc), fp(Xc + Xd, Ydc), fp(Xc, Ydc + Ydd)],
                                      closed=True, fc="#CC4422", ec="#CC4422", zorder=10))
    for xx in (cx0, cx1 - RHS):                            # 4 corner posts ↔ rails
        sx = wsp if xx < CX else -wsp
        cX = xx + RHS if xx < CX else xx
        for yy in (cyl, cyr - RHS):
            sy = wsp if yy < CY else -wsp
            cY = yy + RHS if yy < CY else yy
            weld_tri(cX, cY, sx, sy)
    weld_tri(CX - LT_AXLE_BEAM_W / 2, cyl + RHS, LT_AXLE_BEAM_W, wsp)      # axle beam ↔ near rail
    weld_tri(CX - LT_AXLE_BEAM_W / 2, cyr - RHS, LT_AXLE_BEAM_W, -wsp)     # axle beam ↔ far rail
    for yd in LT_TLOCK_YD:                                                 # drum-lock receiver blocks on the bottom beam
        rrect(fp(CX - LT_TLOCK_BLK_W / 2, yd - LT_TLOCK_BLK_L / 2), LT_TLOCK_BLK_W, LT_TLOCK_BLK_L, fc="#E8B0A8", lw=1.0, zorder=9)
        draw_dim_v(ax, fp(CX - 110, 0)[0], fp(0, CY)[1], fp(0, yd)[1], f"{fmt_mm(LT_TLOCK_R)}", fs=6.3, font=FONT)
    draw_dim_h(ax, fp(CX - LT_AXLE_BEAM_W / 2, cyr)[0], fp(CX + LT_AXLE_BEAM_W / 2, cyr)[0],
               fp(0, cyr)[1] + 40, f"{fmt_stock(LT_AXLE_BEAM_W)} AXLE BEAM W (at drum axis X)", fs=6.5, font=FONT)
    draw_circle(ax, hc[0], hc[1], LT_BRG_OD / 2, lw=1.2, color=C_OUT, fill=True,
                fc="#B0B0B8", zorder=8)
    draw_circle(ax, hc[0], hc[1], LT_BRG_BORE / 2, lw=1.0, color="#CC4422", zorder=9)
    # aperture edges + opening labels. The 80° housing opening is drawn as a colored arc;
    # each free HDPE edge is capped by a riveted Al U-channel (slot grips the 5mm wall,
    # legs run into the material arc) — the stiffener that replaced the steel jamb posts.
    oh = LT_OPENING_DEG / 2
    AL_CH = "#5B6E8C"
    for oc, tag, col in ((180, "EXT", "#5060A0"), (0, "INT", "#407040")):
        a0, a1 = math.radians(oc - oh), math.radians(oc + oh)
        ts = [a0 + (a1 - a0) * k / 20 for k in range(21)]
        ax.plot([hc[0] + HR * math.cos(t) for t in ts], [hc[1] + HR * math.sin(t) for t in ts],
                color=col, lw=5.0, zorder=7)                        # 80° opening (aperture)
        for e, sgn in ((oc - oh, -1), (oc + oh, +1)):               # -1/+1 = tangent into the material arc
            a = math.radians(e)
            rx, ry, tx, ty = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
            ox, oy = hc[0] + HR * rx, hc[1] + HR * ry                            # outer edge face
            ix, iy = hc[0] + (HR - LT_HOUSING_T) * rx, hc[1] + (HR - LT_HOUSING_T) * ry  # inner face
            L = LT_HBAR_LEG
            ax.plot([ox, ix], [oy, iy], color=AL_CH, lw=2.6, zorder=9)           # channel base (caps the cut edge)
            ax.plot([ox, ox + sgn * L * tx], [oy, oy + sgn * L * ty], color=AL_CH, lw=2.6, zorder=9)  # outer leg
            ax.plot([ix, ix + sgn * L * tx], [iy, iy + sgn * L * ty], color=AL_CH, lw=2.6, zorder=9)  # inner leg
            ax.plot([hc[0] + (HR - 46) * rx, hc[0] + (HR + 60) * rx],
                    [hc[1] + (HR - 46) * ry, hc[1] + (HR + 60) * ry],
                    color=col, lw=0.9, ls=":", zorder=7)            # opening edge
        ax.text(hc[0] + (HR + 124) * math.cos(math.radians(oc)),
                hc[1] + (HR + 124) * math.sin(math.radians(oc)), f"{tag}\nOPENING\n({LT_OPENING_DEG}°)",
                ha="center", va="center", fontsize=6.5, color=col, **FONT, zorder=9)
    # MULLION TIES — one per mullion end (top + bottom project to the same place): the flat leg lies on the near / far
    # rail and its mitered end meets the mullion. Section + rivet positions on Sheet 9 Detail C.
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(mpatches.Polygon([fp(CX + sx * x, CY + sy * y) for x, y in
                                           ((LT_TIE_X0, lt_tie_yd(LT_TIE_X0)), (LT_TIE_X1, lt_tie_yd(LT_TIE_X1)), (LT_TIE_X1, LT_TIE_YD1), (LT_TIE_X0, LT_TIE_YD1))],
                                          closed=True, fc="#C9A24A", ec=C_OUT, lw=1.2, zorder=6))
    leader(ax, *fp(CX + (LT_TIE_X0 + LT_TIE_X1) / 2, CY + LT_TIE_YD1 - LT_FRAME_RHS / 2),
           fp(cx1, cyr)[0] - 280, fp(cx1, cyr)[1] + 200,
           f"MULLION TIE (×{LT_TIE_N}: each mullion, top + bottom) —\n{fmt_shape(LT_TIE_LEG, LT_TIE_LEG, LT_TIE_T)} Al angle, {fmt_mm(round(LT_TIE_L))} long,\nriveted to the cage rail, M8 to the mullion's\nL-clip — Sheet 9 Detail C",
           fs=6.3, color="#8A6A20", ha="left", arrow_style="->", font=FONT)
    # plan dims + labels
    draw_dim_h(ax, fp(cx0, cyl)[0], fp(cx1, cyl)[0], fp(0, cyl)[1] - 80,
               f"{fmt_mm(cW_x)} CAGE (X)", fs=7, above=False, font=FONT)
    draw_dim_v(ax, fp(cx0, 0)[0] - 140, fp(cx0, cyl)[1], fp(cx0, cyr)[1],
               f"{fmt_mm(cW_y)} (Yd)", fs=7, font=FONT)
    leader(ax, hc[0] + LT_AXLE_BEAM_W / 2, hc[1] + 120, fp(cx1, cyr)[0] + 70, fp(cx1, cyr)[1] - 270,
           f"AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} SHS\ncarries central SKF 6215 at midspan",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, *fp(cx0 + RHS / 2, cyr - RHS / 2), fp(cx0, cyr)[0] - 40, fp(cx0, cyr)[1] + 50,
           f"CORNER POST + PERIMETER RAILS\n{fmt_tube(RHS, RHS, LT_FRAME_T)} RHS welded box",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, hc[0] + HR * math.cos(math.radians(40)), hc[1] + HR * math.sin(math.radians(40)),
           fp(cx1, cyr)[0] + 20, fp(cx1, cyr)[1] + 55,
           f"Al H-MULLION ({LT_HBAR_N} total, Eagle SGN-113 H-divider)\n— the arc panels slide into the H slots (no welded seam);\neach end tied to the cage rail — see Sheet 9",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── RHS tube-section inset — the frame members are HOLLOW tube, not solid bar ──
    sxi, szi, SCi = PX + 70, 470, 1.8
    ax.text(sxi + 210, szi + LT_AXLE_BEAM_H * SCi + 110,
            "FRAME MEMBER (RHS) + BEARING MOUNT PLATE — cut sections:", ha="center", va="bottom",
            fontsize=8, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    tube_rect(ax, sxi, szi, RHS * SCi, RHS * SCi, LT_FRAME_T * SCi, fc="#9BA0A8", lw=1.4, zorder=6)
    draw_dim_h(ax, sxi, sxi + RHS * SCi, szi - 26, f"{fmt_stock(RHS)}", fs=6.2, above=False, font=FONT)
    draw_dim_v(ax, sxi - 26, szi, szi + RHS * SCi, f"{fmt_stock(RHS)}", fs=6.2, font=FONT)
    ax.text(sxi + RHS * SCi / 2, szi + RHS * SCi + 40, f"{fmt_tube(RHS, RHS, LT_FRAME_T)} RHS\nposts · rails · axle beams",
            ha="center", va="bottom", fontsize=6.5, color=C_OUT, **FONT, zorder=9)
    ax.text(sxi + RHS * SCi + 26, szi + RHS * SCi / 2,
            f"wall {LT_FRAME_T / 25.4:.3f}in ({fmt_mm(LT_FRAME_T)})", ha="left", va="center", fontsize=6.2, color=C_DIM, **FONT, zorder=9)
    # BEARING MOUNT PLATE section (solid steel disc — the ring/collar bolt to it, not the beam)
    bxi = sxi + 540
    PSC = 0.9                                              # plate shown at a smaller scale (wide + thin)
    draw_rect(ax, bxi, szi, LT_BRG_PLATE_OD * PSC, LT_BRG_PLATE_T * SCi, fc=C_STEEL, lw=1.4, zorder=6)
    draw_dim_h(ax, bxi, bxi + LT_BRG_PLATE_OD * PSC, szi - 26, f"{fmt_dia(LT_BRG_PLATE_OD)}", fs=6.2, above=False, font=FONT)
    draw_dim_v(ax, bxi - 26, szi, szi + LT_BRG_PLATE_T * SCi, f"{fmt_stock(LT_BRG_PLATE_T)}", fs=6.2, font=FONT, perpendicular=True)
    ax.text(bxi + LT_BRG_PLATE_OD * PSC / 2, szi + LT_BRG_PLATE_T * SCi + 30,
            f"{fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} STEEL bearing mount plate (×2)\nwelded across the beam · ring/collar bolt to it", ha="center",
            va="bottom", fontsize=6.5, color=C_OUT, **FONT, zorder=9)

    # ── DETAIL L — drum lock, section on the axle-beam line (X = drum axis) seen from inside ──
    DL_S = 3.0                                             # 3:1
    DL_Y0, DL_Y1 = LT_TLOCK_YD[0] - 90, LT_TLOCK_YD[0] + 80   # Yd window round the near block
    DL_Z0, DL_Z1 = Z_CBOT - 10, Z_DBOT + 85                   # Z window: bottom beam → knob
    DL_W = (DL_Y1 - DL_Y0) * DL_S
    DL_GAP = 130
    DL_X0, DL_ZB = PX + 40, -560                              # left panel origin (page)
    ax.text(DL_X0 + DL_W + DL_GAP / 2, DL_ZB + (DL_Z1 - DL_Z0) * DL_S + 70,
            "DETAIL L — DRUM LOCK  (3:1 · section on the axle-beam line, seen from inside)",
            ha="center", va="bottom", fontsize=8, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    SEC_RED = "#A03020"
    hz = LT_TLOCK_YD[0]
    floor = Z_DBOT + LT_CAP_BOT_T

    def dl_panel(x0, engaged, caption):
        def g(yd, z):
            return (x0 + (yd - DL_Y0) * DL_S, DL_ZB + (z - DL_Z0) * DL_S)

        def box(yd0, z0, w, h, **kw):
            p = g(yd0, z0)
            draw_rect(ax, p[0], p[1], w * DL_S, h * DL_S, **kw)
        # bottom axle beam, cut along its length (top + bottom walls)
        box(DL_Y0, Z_CBOT, DL_Y1 - DL_Y0, LT_BBEAM_H, fc=BG, lw=0.6, zorder=4)
        for zw in (Z_CBOT, LT_BBEAM_Z1 - LT_AXLE_BEAM_T):
            hatch_rect(ax, *g(DL_Y0, zw), (DL_Y1 - DL_Y0) * DL_S, LT_AXLE_BEAM_T * DL_S, color=C_STEEL, zorder=5)
        # housing skin, foam end seal, drum shell, bottom cap + rim angle (near side of the drum)
        box(CY - HR, LT_BBEAM_Z1, LT_HOUSING_T, DL_Z1 - LT_BBEAM_Z1, fc="#DDE4EC", lw=0.6, zorder=5)
        box(CY - HR + LT_HOUSING_T, Z_DBOT, HR - LT_HOUSING_T - LT_DRUM_OR, LT_END_SEAL_W, fc="#222222", lw=0.4, zorder=5)
        box(CY - LT_DRUM_OR, Z_DBOT, LT_DRUM_T, DL_Z1 - Z_DBOT, fc=C_LT_DRUM, lw=0.6, zorder=5)
        cap_y0 = CY - LT_CAP_OD / 2
        hatch_rect(ax, *g(cap_y0, Z_DBOT), (DL_Y1 - cap_y0) * DL_S, LT_CAP_BOT_T * DL_S, color=C_ALUM, hatch="\\\\\\", zorder=5)
        box(cap_y0, floor, LT_RIM_LEG, LT_RIM_T, fc=C_ALUM, lw=0.5, zorder=5)
        box(cap_y0, floor, LT_RIM_T, LT_RIM_LEG, fc=C_ALUM, lw=0.5, zorder=5)
        # receiver block + match-drilled hole + fillet welds
        hatch_rect(ax, *g(hz - LT_TLOCK_BLK_L / 2, LT_BBEAM_Z1), LT_TLOCK_BLK_L * DL_S, LT_TLOCK_BLK_H * DL_S, color="#E8B0A8", zorder=6)
        box(hz - LT_TLOCK_HOLE_D / 2, LT_TLOCK_BLK_TOP - LT_TLOCK_HOLE_DEPTH, LT_TLOCK_HOLE_D, LT_TLOCK_HOLE_DEPTH, fc=BG, lw=0.6, zorder=7)
        for sgn in (-1, 1):
            px_, pz_ = g(hz + sgn * LT_TLOCK_BLK_L / 2, LT_BBEAM_Z1)
            ax.add_patch(mpatches.Polygon([(px_, pz_), (px_ + sgn * LT_TLOCK_WELD * DL_S * 2, pz_), (px_, pz_ + LT_TLOCK_WELD * DL_S * 2)],
                                          closed=True, fc="#CC4422", ec="#CC4422", zorder=8))
        # plunger (97158A120): thread through the cap + hanging below it, collar on the cap top, neck, knob, pin
        box(hz - LT_TLOCK_THREAD / 2, LT_TLOCK_TIP_RUN, LT_TLOCK_THREAD, LT_TLOCK_THREAD_L, fc="#5A5A60", lw=0.7, zorder=9)
        box(hz - LT_TLOCK_COLLAR_D / 2, floor, LT_TLOCK_COLLAR_D, LT_TLOCK_COLLAR_T, fc="#8C929A", lw=0.7, zorder=10)
        k0 = floor + LT_TLOCK_KNOB_TOP - LT_TLOCK_KNOB_L - (LT_TLOCK_TRAVEL if engaged else 0)
        box(hz - LT_TLOCK_NECK_D / 2, floor + LT_TLOCK_COLLAR_T, LT_TLOCK_NECK_D, k0 - floor - LT_TLOCK_COLLAR_T, fc="#B4B9C0", lw=0.6, zorder=10)
        box(hz - LT_TLOCK_KNOB_D / 2, k0, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_L, fc="#8C929A", lw=0.8, zorder=10)
        tip = LT_TLOCK_TIP_RUN - (LT_TLOCK_TRAVEL if engaged else 0)
        if engaged:
            box(hz - LT_TLOCK_PIN_D / 2, tip, LT_TLOCK_PIN_D, LT_TLOCK_TIP_RUN - tip, fc="#C8C8D0", lw=0.7, zorder=10)
        # dimensions
        xr = g(hz + LT_TLOCK_BLK_L / 2 + 14, 0)[0]
        if engaged:
            draw_dim_v(ax, xr, g(0, tip)[1], g(0, LT_TLOCK_BLK_TOP)[1], f"{fmt_mm(LT_TLOCK_ENGAGE)} ENGAGED", fs=6.0, right=True, font=FONT)
            draw_dim_v(ax, g(hz - LT_TLOCK_BLK_L / 2 - 14, 0)[0], g(0, LT_TLOCK_BLK_TOP - LT_TLOCK_HOLE_DEPTH)[1], g(0, LT_TLOCK_BLK_TOP)[1],
                       f"{fmt_dia(LT_TLOCK_HOLE_D)} × {fmt_mm(LT_TLOCK_HOLE_DEPTH)}", fs=6.0, font=FONT)
        else:
            xr2 = g(hz + LT_TLOCK_BLK_L / 2 + 34, 0)[0]
            draw_dim_v(ax, xr, g(0, LT_BBEAM_Z1)[1], g(0, LT_TLOCK_BLK_TOP)[1], f"{fmt_mm(LT_TLOCK_BLK_H)}", fs=6.0, right=True, font=FONT)
            draw_dim_v(ax, xr2, g(0, LT_TLOCK_BLK_TOP)[1], g(0, LT_TLOCK_TIP_RUN)[1], f"{fmt_mm(LT_TLOCK_RUN_CLR)} CLEAR", fs=6.0, right=True, font=FONT)
            draw_dim_v(ax, g(hz + LT_TLOCK_BLK_L / 2 + 50, 0)[0], g(0, floor)[1], g(0, floor + LT_TLOCK_KNOB_TOP)[1],
                       f"{fmt_mm(LT_TLOCK_KNOB_TOP)} KNOB", fs=6.0, right=True, font=FONT)
            draw_dim_h(ax, g(hz - LT_TLOCK_BLK_L / 2, 0)[0], g(hz + LT_TLOCK_BLK_L / 2, 0)[0], g(0, Z_CBOT)[1] - 14,
                       f"{fmt_stock(LT_TLOCK_BLK_L)}", fs=6.0, above=False, font=FONT)
        ax.text(x0 + DL_W / 2, DL_ZB - 70, caption, ha="center", va="top", fontsize=6.8, color=SEC_RED if engaged else "#2E6B3A",
                fontweight="bold", **FONT, zorder=15)
        return g

    g_run = dl_panel(DL_X0, False, f"RUN — knob up in its rest notch, pin\n{fmt_mm(LT_TLOCK_RUN_CLR)} over the block; drum turns")
    g_tr = dl_panel(DL_X0 + DL_W + DL_GAP, True, f"LOCKED (every swing) — knob twisted out of the\nnotch, pin {fmt_mm(LT_TLOCK_ENGAGE)} into the block")
    dl_lbl_dx, dl_lbl_up, dl_lbl_blk = 30, 20, 290                            # Detail L callout column / heights
    leader(ax, *g_run(hz - LT_TLOCK_KNOB_D / 2, floor + LT_TLOCK_KNOB_TOP - 6), DL_X0 - dl_lbl_dx, DL_ZB + (DL_Z1 - DL_Z0) * DL_S + dl_lbl_up,
           f"RETRACTABLE SPRING PLUNGER (McMaster 97158A120) —\n{fmt_dia(LT_TLOCK_PIN_D)} pin, {fmt_mm(LT_TLOCK_TRAVEL)} travel, {fmt_dia(LT_TLOCK_KNOB_D)} knob; M16×1.5 × {fmt_mm(LT_TLOCK_THREAD_L)}\nthread through the {fmt_stock(LT_CAP_BOT_T)} cap, collar bedded in\nDP8010 on the cap top (light-tight); stainless, captive",
           fs=6.0, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, *g_run(hz - LT_TLOCK_BLK_L / 2, LT_BBEAM_Z1 + LT_TLOCK_BLK_H * 0.4), DL_X0 - dl_lbl_dx, DL_ZB + dl_lbl_blk,
           f"RECEIVER BLOCK ×2 — {fmt_stock(LT_TLOCK_BLK_L)} (Yd) × {fmt_stock(LT_TLOCK_BLK_W)} (X)\n× {fmt_mm(LT_TLOCK_BLK_H)}, 1 × 1-1/2in 1018 bar; {fmt_mm(LT_TLOCK_WELD)} fillet all\nround on the bottom-beam top, Yd {LT_TLOCK_YD[0]} + {LT_TLOCK_YD[1]}\n(R{fmt_mm(LT_TLOCK_R)} each side of the hub)",
           fs=6.0, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    draw_notes(ax, [
        "DETAIL L — DRUM LOCK — engaged for every panel swing (the transport move and the overnight close-up)",
        f"The plunger is tapped through the BOTTOM cap at R{fmt_mm(LT_TLOCK_R)}, 90° off the opening centerline (Sheet 6), so it sits over a block at EXIT (opening → walkway, the lock pose for every swing) and at ENTER. Pin {fmt_dia(LT_TLOCK_PIN_D)}, {fmt_mm(LT_TLOCK_TRAVEL)} travel, split {fmt_mm(LT_TLOCK_RUN_CLR)} running clearance + {fmt_mm(LT_TLOCK_ENGAGE)} engagement; {fmt_dia(LT_TLOCK_KNOB_D)} knob, {fmt_mm(LT_TLOCK_KNOB_TOP)} above the drum floor in the rest notch ({fmt_mm(LT_TLOCK_KNOB_TOP - LT_TLOCK_TRAVEL)} locked).",
        f"FIT-UP: weld both blocks undrilled → drill the cap Ø14.5 (M16×1.5 tap drill) → set the drum at EXIT and transfer-drill {fmt_dia(LT_TLOCK_HOLE_D)} × {fmt_mm(LT_TLOCK_HOLE_DEPTH)} into the near block through a Ø14.5/{fmt_dia(LT_TLOCK_HOLE_D)} drill bushing; turn 180° and drill the far block → tap the cap → screw the plunger in until its collar seats on the cap top, bedded in DP8010 (the {fmt_mm(LT_TLOCK_THREAD_L)} thread hangs {fmt_mm(LT_TLOCK_HANG)} below the cap).",
        "LOAD: design 122 N·m (3 × the swing-stop case) → ~380 N on the pin — ~8 MPa shear, ~10 MPa bearing in the block. The pin slides along Z in its hole, so it adds no axial load to the hub.",
        "LIGHT: the sealed body is the only penetration; the space under the cap reaches only the drum bore (round the cap edge — the foam end-seal ring shuts it off both openings, Sheet 7), so the hole opens no new path.",
    ], DL_X0 - 20, DL_ZB - 200, 30, fs=5.8, font=FONT, width=2 * DL_W + DL_GAP + 40, wrap=118, title_color=TITLE_COL)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "SUPPORT FRAME — INTEGRATED STEEL WELDED BOX CAGE (part of the swing-panel weldment)",
        f"Box: {fmt_tube(RHS, RHS, LT_FRAME_T)} steel RHS — 4 corner posts + perimeter rails (welded). No jamb posts: the two HDPE arc panels slide into 4 Al H-mullions at the opening edges (below).",
        f"Axle beams: top {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} steel SHS (= the perimeter section), bottom {fmt_tube(LT_AXLE_BEAM_W, LT_BBEAM_H, LT_AXLE_BEAM_T)} (shallower: the lower bearing floats, and it holds the cage clear of the walkway floor-leg posts) — the {fmt_mm(LT_AXLE_BEAM_SPAN)} span is barely stressed, δ≈0.3mm under the hung drum, span Yd ({fmt_mm(LT_AXLE_BEAM_SPAN)}) at the drum axis; carry the SKF 6215 at midspan (drum hangs from the top beam).",
        f"Bearing mount plate: {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel disc welded across each beam — the ring/collar bolt to THIS, not the beam wall (their {fmt_dia(LT_RING_BOLT_PCD)} bolt circle is far wider than the {fmt_stock(LT_AXLE_BEAM_W)} beam). Seats: upper hard-anodized 6061-T6 Al ring ({fmt_dia(LT_TOPRING_OD)}, {RING_SCREWS}); lower steel collar ({fmt_dia(LT_COLLAR_OD)}, {COLLAR_SCREWS}) — flat heads, Sheet 6.",
        f"Housing = TWO 100° HDPE arc panels (no welded seam) that slide into {LT_HBAR_N}× Al H-mullions (Eagle SGN-113 H-divider) at the opening edges + sill/header band pieces; the panels' top/bottom rows blind-rivet to a rolled steel RIVET RING welded to the beams (Sheet 9). The H-mullion ends bolt (M{LT_HBAR_END_BOLT} via L-clip) to {LT_TIE_N} short 1×1×1/8in Al angle MULLION TIES (gold, plan) that blind-rivet to the near + far cage rails: on top of the bottom rails, under the top ones — Sheet 9 Detail C. Drum rotates free inside.",
        "The cage is welded into the panel top/bottom rails → one structure, swings together. Panel frame owned by the hinged-panel report.",
        f"WELDS (red triangles): {fmt_mm(LT_FRAME_WELD)} fillet weld all-round at every member junction — each corner post to the top/bottom axle beams + perimeter rails, and the axle beam ends to the rails (typ., both views).",
        "ALL DIMS IN mm · plate thickness exaggerated for clarity",
    ]
    draw_notes(ax, notes, X_LO + 60, -300, 34, fs=6, font=FONT, width=1700, wrap=138,
               title_color=TITLE_COL)

    title_block(ax, f"SHEET 8 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="SUPPORT FRAME — GENERAL ARRANGEMENT (INTEGRATED STEEL CAGE)",
                scale_note="ALL DIMS IN mm", doc_id="TBS-001 · Revolving Light-Trap",
                height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet8.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet8.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 9 — Housing → frame attachment (outer-skin fixing)
# The fixed housing (5mm / 3/16in) laps a rolled rim-angle blind-riveted to the frame; SS rivets +
# DP8010. Section + Detail B (opening-edge Al U-channel) + plan (200° housing, two 100° arcs).
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet9():
    X_LO, X_HI, Z_LO, Z_HI = -470, 1140, -1085, 300
    FIG_W = 18.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ── SECTION A-A — housing skin → rolled RIVET RING (radial, at the top axle beam · SCALE 7:1) ──
    # Cut on the 90°/270° radius, where the axle beam crosses the wall (skin notched round it). x=0 is
    # the skin bore (= the ring heel), skin outboard to +x; ZA is the top-beam underside (= ring top face).
    S = 7                                     # drawn = real mm × 7 (both axes)
    HOUT = S * LT_HOUSING_T                    # housing skin thickness (5mm / 3/16in)
    RL, RT = S * LT_HOUSING_RING_LEG, S * LT_HOUSING_RING_T
    RDZ = S * LT_HOUSING_RIVET_DZ              # rivet row below the beam face
    WLD = S * LT_HOUSING_RING_WELD
    RVD = S * LT_RIVET_D                       # rivet Ø (3.18mm, 1/8")
    ZA = -40                                   # beam underside (drawn z)
    BMH = 170                                  # beam chunk shown above ZA (broken — not the full 50mm depth)
    _fw = S * LT_AXLE_BEAM_T                   # beam wall (3mm RHS)
    BX0, BX1 = -320, 75                        # beam chunk: runs radially through the skin notch
    ax.text(-120, Z_HI - 40, "SECTION A–A  (housing skin → rolled RIVET RING · on the axle-beam radius · SCALE 7:1)",
            ha="center", va="top", fontsize=8.5, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=15)
    draw_rect(ax, BX0, ZA, BX1 - BX0, BMH, fc=C_STEEL, lw=1.6, zorder=4)            # axle beam (longitudinal)
    draw_rect(ax, BX0, ZA + _fw, BX1 - BX0, BMH - _fw, fc=BG, lw=0.0, zorder=5)      # hollow bore above the bottom wall
    for xb in (BX0, BX1):                                                            # break lines (beam continues both ways)
        for zz in (ZA + 0.3 * BMH, ZA + 0.6 * BMH):
            ax.plot([xb - 4, xb + 4], [zz - 8, zz + 8], color=C_OUT, lw=0.6, zorder=7)
    ax.plot([BX0, BX1], [ZA + BMH, ZA + BMH], color=C_OUT, lw=0.6, ls=(0, (6, 4)), zorder=7)
    draw_rect(ax, 0, ZA - RL - 200, HOUT, RL + 200, fc="#DDE4EC", lw=1.6, zorder=6)   # skin: stops at the beam (notch)
    for zz in (ZA - RL - 150, ZA - RL - 165, ZA - RL - 180):                         # break line (main skin continues down)
        ax.plot([-3, HOUT + 3], [zz - 4, zz + 4], color=C_OUT, lw=0.6, zorder=7)
    l_angle(ax, 0, ZA, -RL, -RL, RT, fc=C_STEEL, lw=1.6, zorder=6)                   # rolled 1×1×1/8 angle, leg-in
    ax.add_patch(mpatches.Polygon([(-RL, ZA), (-RL - WLD, ZA), (-RL, ZA - WLD)], closed=True,
                                  fc="#CC4422", ec="#CC4422", zorder=8))             # toe fillet (flat leg → beam)
    blind_rivet(ax, (HOUT - RT) / 2, ZA - RDZ, 0, HOUT + RT, d=RVD)                   # set from outside; set head inside the leg
    draw_dim_v(ax, HOUT + 150, ZA - RL, ZA, f"{fmt_stock(LT_HOUSING_RING_LEG)} LEG", fs=6.5, right=True, font=FONT)
    draw_dim_h(ax, -RL, 0, ZA - RL - 40, f"{fmt_stock(LT_HOUSING_RING_LEG)} LEG", fs=6.2, above=False, font=FONT)
    draw_dim_v(ax, -RL - 50, ZA - RT, ZA, f"{fmt_stock(LT_HOUSING_RING_T)}", fs=6.0, perpendicular=True, font=FONT)
    draw_dim_v(ax, HOUT + 45, ZA - RDZ, ZA, f"{fmt_mm(round(LT_HOUSING_RIVET_DZ, 1))} RIVET ROW\n(below the beam face)", fs=6.2, right=True, font=FONT)
    draw_dim_h(ax, 0, HOUT, ZA - RL - 215, f"{fmt_mm(LT_HOUSING_T)} (3/16in) SKIN", fs=6.2, above=False, font=FONT)
    leader(ax, -230, ZA + _fw / 2, -150, ZA + BMH + 55,
           f"TOP AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} SHS (Sheet 8) — runs radially\nthrough the skin notch (EPDM light-seal, note 2)",
           fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, -RL * 0.45, ZA - RT, -172, ZA - 125,
           f"RIVET RING\n{fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_T)} A36\nangle, rolled\nLEG-IN, heel R{fmt_num(LT_HOUSING_RING_R)}",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, -RL - WLD / 3, ZA - WLD / 3, -205, ZA - RL - 115,
           f"{fmt_mm(LT_HOUSING_RING_WELD)} FILLET\nflat leg → beam, both\nbeam sides + toe",
           fs=6.5, color="#CC4422", ha="right", arrow_style="->", font=FONT)
    leader(ax, HOUT + 8, ZA - RDZ, 60, ZA - RL - 65, f"{fmt_in(LT_RIVET_D)} SS BLIND RIVET 97525A435 @ ~{fmt_mm(LT_HOUSING_RIVET_PITCH)}\nthru skin + ring leg (grip {fmt_mm(round(LT_HOUSING_T + LT_HOUSING_RING_T, 1))}) · set from outside",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, HOUT, ZA - RL - 100, 150, ZA - RL - 150, f"FIXED HOUSING SKIN {fmt_mm(LT_HOUSING_T)} (3/16in) UV-HDPE —\nnotched here; beside the notch it runs on up\nto the beam top face (Sheet 2)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    ax.text(-120, ZA - RL - 300, f"(bottom end mirrored: the ring sits ON the bottom beam, rivet row {fmt_mm(round(LT_HOUSING_RIVET_DZ, 1))} above it)",
            ha="center", va="center", fontsize=6.2, color=C_DIM, **FONT, zorder=9)
    sbx, sbz = -430, ZA - RL - 255                                                   # section scale bar (20mm)
    ax.plot([sbx, sbx + S * 20], [sbz, sbz], color=C_OUT, lw=1.4, zorder=8)
    for xt in (sbx, sbx + S * 10, sbx + S * 20):
        ax.plot([xt, xt], [sbz - 6, sbz + 6], color=C_OUT, lw=1.0, zorder=8)
    ax.text(sbx + S * 10, sbz - 13, "20 mm  (SECTION 7:1)", ha="center", va="top",
            fontsize=6, color=C_OUT, **FONT, zorder=8)

    # ── DETAIL B — free opening EDGE: Al U-channel over the HDPE (plan · 7:1) ──
    # Horizontal cut through a vertical opening edge: the shell runs in from the left
    # and is capped at the cut edge (right) by the riveted Al U-channel that replaced the
    # jamb post. Legs run back along the inner + outer faces; rivet through both + HDPE.
    dx, dz = 400, 55
    SLOT2 = S * LT_HBAR_SLOT               # H slot width
    LG2 = S * LT_HBAR_LEG                  # H leg / slot depth
    FL2, WB2 = S * LT_HBAR_FLG, S * LT_HBAR_WEB   # H flange wall / web
    HTP = S * 3 / 16 * 25.4                # panel edge at its true 3/16in
    WL = S * 24                            # length of panel shown (broken on the left)
    ax.text(dx, dz + SLOT2 / 2 + FL2 + 74, "DETAIL B — OPENING-EDGE H-MULLION  (plan · SCALE 7:1)",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    sh, ww = SLOT2 / 2, WB2 / 2
    xL, xR = dx - LG2, dx + LG2
    zt_o, zt_i, zb_i, zb_o = dz + sh + FL2, dz + sh, dz - sh, dz - sh - FL2
    # arc PANEL edge slides into the LEFT slot (material side); the panel stops at the web
    draw_rect(ax, dx - LG2 - WL, dz - HTP / 2, LG2 + WL - S * LT_PANEL_INSET, HTP, fc="#DDE4EC", lw=1.6, zorder=5)
    for xb in (dx - LG2 - WL, dx - LG2 - WL + 12):                                  # break (panel continues)
        ax.plot([xb - 4, xb + 4], [dz - HTP / 2 - 4, dz + HTP / 2 + 4], color=C_OUT, lw=0.6, zorder=7)
    # H-section (I-beam outline) — two back-to-back slots sharing a central web
    Hpts = [(xL, zt_o), (xR, zt_o), (xR, zt_i), (dx + ww, zt_i), (dx + ww, zb_i), (xR, zb_i), (xR, zb_o),
            (xL, zb_o), (xL, zb_i), (dx - ww, zb_i), (dx - ww, zt_i), (xL, zt_i)]
    ax.add_patch(mpatches.Polygon(Hpts, closed=True, fc=C_ALUM, ec=C_OUT, lw=1.4, zorder=6))
    blind_rivet(ax, dx - S * LT_HBAR_RIVET_U, dz, 90, SLOT2 + 2 * FL2, d=RVD)                 # radial thru the full H (flange + panel + flange) — heads butt both flange faces
    draw_dim_h(ax, xL, xR, zb_o - 34, f"1-3/8in ({fmt_mm(round(LT_HBAR_W, 1))}) H-BAR", fs=5.6, above=False, font=FONT)
    leader(ax, dx - LG2 * 0.7, zt_i, dx - LG2 - 165, zt_o + 28,
           f"Al H-MULLION (Eagle SGN-113 H-divider) — the arc PANEL\nedge slides into this slot; 97525A430 right\nthrough flange + panel + flange @ {fmt_mm(LT_HBAR_RIVET_PITCH)} (ends → Detail C)",
           fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    draw_dim_v(ax, xR + 26, zb_o, zt_o, f"{fmt_mm(round(LT_HBAR_D, 1))}", fs=5.6, right=True, font=FONT)
    draw_dim_v(ax, xR - 12, zb_i, zt_i, "", fs=5.4, font=FONT)
    ax.text(xR - 18, dz, f"{fmt_mm(round(LT_HBAR_SLOT, 1))} SLOT", ha="right", va="center", fontsize=5.4, color=C_DIM, **FONT, zorder=9)
    draw_dim_h(ax, dx - S * LT_HBAR_RIVET_U, dx, zb_o - 8, "", fs=5.4, above=False, font=FONT)
    ax.text(dx + 6, zb_o - 9, f"{fmt_mm(round(LT_HBAR_RIVET_U, 1))} RIVET → CL", ha="left", va="center", fontsize=5.4, color=C_DIM, **FONT, zorder=9)
    leader(ax, dx + LG2 * 0.88, zb_o, dx - 80, zb_o - 84,
           "opposite slot = the OPENING lip; the sill / header\nBAND edge slides in here at top + bottom",
           fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── DETAIL C — mullion tie + L-clip (2:1): plan over section, Yd across, one end of the far interior mullion ──
    CS, c0x, cpz, csz = 2, -330, -706, -915        # drawn = real mm × 2; Yd origin; plan X origin; rail-top Z
    YR0 = LT_TIE_YD1 - LT_FRAME_RHS
    ca, sa = math.cos(math.radians(LT_OPENING_DEG / 2)), math.sin(math.radians(LT_OPENING_DEG / 2))
    y_lo = 225                                                 # Yd window start, off the drum axis
    XM = LT_TIE_X1 + 12

    def cp(x, y):                                              # plan: Yd → right, X (off the drum axis) → down
        return c0x + CS * (y - y_lo), cpz + CS * (XM - x)

    def cz(y, z):                                              # section: Yd → right, Z off the rail top → up
        return c0x + CS * (y - y_lo), csz + CS * z

    def pol(pts, fc, z, **kw):
        ax.add_patch(mpatches.Polygon(pts, closed=True, fc=fc, ec=C_OUT, lw=kw.pop("lw", 1.1), zorder=z, **kw))
    ax.text(c0x, cpz + CS * 74, "DETAIL C — MULLION TIE + L-CLIP  (2:1 · bottom end, far interior mullion; other 7 mirrored)",
            ha="left", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    ax.text(c0x - 14, cp(LT_TIE_BOLT_X, 0)[1], "PLAN", ha="right", va="center", fontsize=6.5, color=C_DIM, **FONT)
    ax.text(c0x - 60, csz, "SECTION\non the M8", ha="right", va="center", fontsize=6.5, color=C_DIM, **FONT)
    pol([cp(LT_TIE_X0 - 14, YR0), cp(LT_TIE_X0 - 14, LT_TIE_YD1), cp(XM, LT_TIE_YD1), cp(XM, YR0)], C_STEEL, 3)
    pol([cp(LT_TIE_X0, lt_tie_yd(LT_TIE_X0)), cp(LT_TIE_X1, lt_tie_yd(LT_TIE_X1)), cp(LT_TIE_X1, LT_TIE_YD1), cp(LT_TIE_X0, LT_TIE_YD1)], "#C9A24A", 5)
    xu = LT_TIE_X1 - LT_TIE_T
    pol([cp(xu, lt_tie_yd(xu)), cp(LT_TIE_X1, lt_tie_yd(LT_TIE_X1)), cp(LT_TIE_X1, LT_TIE_YD1), cp(xu, LT_TIE_YD1)], "#A8842E", 6)

    def rt(R, t):
        return cp(R * ca - t * sa, R * sa + t * ca)
    Rm, h, w = LT_HBAR_FACE_R - LT_HBAR_D / 2, LT_HBAR_D / 2, LT_HBAR_LEG
    sl, wb = LT_HBAR_SLOT / 2, LT_HBAR_WEB / 2
    pol([rt(Rm + a, b) for a, b in ((h, -w), (h, w), (sl, w), (sl, wb), (-sl, wb), (-sl, w), (-h, w), (-h, -w), (-sl, -w), (-sl, -wb), (sl, -wb), (sl, -w))], C_ALUM, 7)
    q = LT_HBAR_CLIP_L / 2
    pol([rt(LT_HBAR_FACE_R + a, b) for a, b in ((0, -q), (LT_TIE_LEG, -q), (LT_TIE_LEG, q), (0, q))], "none", 8, ls=(0, (3, 2)))
    for b in (-LT_HBAR_RIVET_U, LT_HBAR_RIVET_U):
        ax.plot(*zip(rt(LT_HBAR_FACE_R + LT_TIE_T + 2, b), rt(Rm - h - 2, b)), color="#CC4422", lw=2.0, zorder=9)
    draw_circle(ax, *cp(LT_TIE_BOLT_X, LT_TIE_BOLT_YD), CS * LT_HBAR_END_BOLT / 2, lw=1.0, color=C_OUT, fill=True, fc="#707078", zorder=10)
    yrc = LT_TIE_YD1 - LT_FRAME_RHS / 2
    for ix in (-1, 1):
        for iy in (-1, 1):
            draw_circle(ax, *cp(LT_TIE_BOLT_X + ix * LT_TIE_RIVET_DX / 2, yrc + iy * LT_TIE_RIVET_DYD / 2), CS * LT_RIVET_D / 2, lw=0.8,
                        color="#CC4422", fill=True, fc="#CC4422", zorder=10)
    zt = cp(LT_TIE_X0, 0)[1]
    draw_dim_h(ax, cp(0, lt_tie_yd(LT_TIE_X1))[0], cp(0, LT_TIE_YD1)[0], cp(XM, 0)[1] - 10, f"{fmt_mm(round(LT_TIE_L))} LONG POINT", fs=6, above=False, font=FONT)
    draw_dim_h(ax, cp(0, LT_TIE_BOLT_YD)[0], cp(0, yrc)[0], zt + 14, f"{fmt_mm(round(yrc - LT_TIE_BOLT_YD, 1))} M8 → RAIL CL", fs=6, font=FONT)
    draw_dim_h(ax, cp(0, yrc - LT_TIE_RIVET_DYD / 2)[0], cp(0, yrc + LT_TIE_RIVET_DYD / 2)[0], zt + 42, f"{fmt_mm(LT_TIE_RIVET_DYD)}", fs=6, font=FONT)
    xd = cp(0, LT_TIE_YD1)[0]
    draw_dim_v(ax, xd + 14, cp(LT_TIE_BOLT_X + LT_TIE_RIVET_DX / 2, 0)[1], cp(LT_TIE_BOLT_X - LT_TIE_RIVET_DX / 2, 0)[1], f"{fmt_mm(LT_TIE_RIVET_DX)}", fs=6, right=True, perpendicular=True, font=FONT)
    draw_dim_v(ax, xd + 62, cp(LT_TIE_BOLT_X, 0)[1], zt, f"{fmt_mm(round((LT_TIE_LEG - LT_TIE_T) / 2, 1))} TOE → CL", fs=6, right=True, perpendicular=True, font=FONT)
    # section along Yd through the M8 (rail in true section; mullion + clip shown where the M8 line meets them)
    brk, y_tip, y_clip = 12, YR0 - 60, LT_TIE_BOLT_YD + LT_TIE_LEG / 2      # mullion break stub; leader tips
    ym = LT_TIE_BOLT_YD - (LT_TIE_T + LT_TIE_LEG) / 2 / sa      # flange face on the section line
    tube_rect(ax, *cz(YR0, -LT_FRAME_RHS), CS * LT_FRAME_RHS, CS * LT_FRAME_RHS, CS * LT_FRAME_T, fc=C_STEEL, lw=1.2, zorder=4)
    draw_rect(ax, *cz(ym - LT_HBAR_D / sa, -LT_FRAME_RHS), CS * LT_HBAR_D / sa, CS * (LT_FRAME_RHS + LT_TIE_LEG + brk), fc=C_ALUM, lw=1.1, zorder=5)
    yf = lt_tie_yd(LT_TIE_BOLT_X)
    draw_rect(ax, *cz(yf, LT_TIE_T), CS * (LT_TIE_YD1 - yf), CS * (LT_TIE_LEG - LT_TIE_T), fc="#E6D3A0", lw=0.8, zorder=4)     # upstand beyond
    draw_rect(ax, *cz(yf, 0), CS * (LT_TIE_YD1 - yf), CS * LT_TIE_T, fc="#C9A24A", lw=1.1, zorder=6)
    draw_rect(ax, *cz(ym, -LT_TIE_T), CS * LT_TIE_LEG / sa, CS * LT_TIE_T, fc="#8FA8C0", lw=1.1, zorder=6)
    draw_rect(ax, *cz(ym, -LT_TIE_LEG), CS * LT_TIE_T / sa, CS * LT_TIE_LEG, fc="#8FA8C0", lw=1.1, zorder=6)
    draw_bolt(ax, *cz(LT_TIE_BOLT_YD, 0), CS * 2 * LT_TIE_T, d=CS * LT_HBAR_END_BOLT, head=-1)
    zr = -(LT_TIE_T + LT_TIE_LEG) / 2
    yo = (LT_HBAR_D - LT_TIE_T) / 2 / sa
    blind_rivet(ax, *cz(ym - yo, zr), 0, CS * LT_CLIP_STACK / sa, d=CS * LT_RIVET_D)
    for iy in (-1, 1):
        blind_rivet(ax, *cz(yrc + iy * LT_TIE_RIVET_DYD / 2, (LT_TIE_T - LT_FRAME_T) / 2), 90, CS * (LT_TIE_T + LT_FRAME_T), d=CS * LT_RIVET_D)
    draw_dim_v(ax, cz(ym - LT_HBAR_D / sa, 0)[0] - 14, csz + CS * zr, csz, f"{fmt_mm(round(-zr, 1))}", fs=6, perpendicular=True, font=FONT)
    leader(ax, *cz(y_tip, LT_TIE_T), *cz(y_tip - LT_TIE_LEG, LT_TIE_LEG + 2 * brk), f"MULLION TIE {fmt_shape(LT_TIE_LEG, LT_TIE_LEG, LT_TIE_T)} 6061-T6 (gold)", fs=6.2, color="#8A6A20", ha="left", arrow_style="->", font=FONT)
    leader(ax, *cz(y_clip, -LT_TIE_T), *cz(y_clip + brk, -LT_TIE_LEG), f"L-CLIP {fmt_mm(LT_HBAR_CLIP_L)} of the same angle:\nunder the tie, M8×20 + nyloc,\nwasher each side", fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, *cz(yrc + LT_TIE_RIVET_DYD / 2, LT_TIE_T), xd + 40, csz + CS * 24, f"{LT_TIE_RIVETS}× 97525A425 per tie,\ntie + rail wall ({fmt_mm(round(LT_TIE_T + LT_FRAME_T, 1))})", fs=6.2, color="#CC4422", ha="left", arrow_style="->", font=FONT)
    leader(ax, *cz(YR0 + LT_FRAME_RHS, -LT_FRAME_RHS / 2), xd + 40, csz - CS * 26, "NEAR / FAR CAGE RAIL\n(Sheet 8)", fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── PLAN — housing footprint (200° material, two 100° arcs) + rivets ──────
    pcx, pcz, pr = 820, 10, LT_HOUSING_R / 2
    oh = LT_OPENING_DEG / 2

    def arc(cx, cz, r, gapc, gapd, color, lw, z=6):
        a0, a1 = gapc + gapd / 2, gapc + 360 - gapd / 2
        # draw both material arcs separately (two openings) — caller loops gaps
        ts = [math.radians(a0 + (a1 - a0) * k / 40) for k in range(41)]
        ax.plot([cx + r * math.cos(t) for t in ts], [cz + r * math.sin(t) for t in ts],
                color=color, lw=lw, zorder=z)
    # two 100° housing arcs (material between the two 80° openings at 0° and 180°)
    for a_lo, a_hi in ((oh, 180 - oh), (180 + oh, 360 - oh)):
        ts = [math.radians(a_lo + (a_hi - a_lo) * k / 40) for k in range(41)]
        ax.plot([pcx + pr * math.cos(t) for t in ts], [pcz + pr * math.sin(t) for t in ts],
                color=C_OUT, lw=2.6, zorder=6)
        # rivets along each arc
        n = LT_HOUSING_RIVETS_PER_ARC
        for k in range(n):
            t = math.radians(a_lo + (a_hi - a_lo) * (k + 0.5) / n)
            draw_circle(ax, pcx + pr * math.cos(t), pcz + pr * math.sin(t), 5,
                        lw=0.8, color="#CC4422", fill=True, fc="#CC4422", zorder=7)
    # rolled RIVET RING segments behind the skin (one per arc per end) + the axle beam crossing each arc
    rr = (LT_HOUSING_RING_R - LT_HOUSING_RING_LEG / 2) / 2
    for ac in (90, 270):
        r0, r1 = ac - LT_HOUSING_RING_ARC / 2, ac + LT_HOUSING_RING_ARC / 2
        ts = [math.radians(r0 + (r1 - r0) * k / 40) for k in range(41)]
        ax.plot([pcx + rr * math.cos(t) for t in ts], [pcz + rr * math.sin(t) for t in ts],
                color="#6A6A74", lw=4.5, solid_capstyle="butt", zorder=5)
        bz0 = pcz + pr - 40 if ac == 90 else pcz - pr - 30                         # beam stub across the arc (1:2)
        draw_rect(ax, pcx - LT_AXLE_BEAM_W / 4, bz0, LT_AXLE_BEAM_W / 2, 70, fc=C_STEEL, lw=0.8, zorder=4)
    e0 = math.radians(90 + LT_HOUSING_RING_ARC / 2)
    leader(ax, pcx + rr * math.cos(e0), pcz + rr * math.sin(e0), pcx - pr - 20, pcz + pr + 40,
           f"RIVET RING — {LT_HOUSING_RING_N} segments × {LT_HOUSING_RING_ARC:.1f}°\n(ends {fmt_mm(LT_HOUSING_RING_END_CLR)} clear of the H-mullion flange)",
           fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, pcx + LT_AXLE_BEAM_W / 4, pcz + pr + 20, pcx + 60, pcz + pr + 65,
           "AXLE BEAM\n(ring welded under it)", fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    for oc, tag, col in ((180, "EXT", "#5060A0"), (0, "INT", "#407040")):
        ax.text(pcx + (pr + 30) * math.cos(math.radians(oc)),
                pcz + (pr + 30) * math.sin(math.radians(oc)), f"{tag}\nOPENING\n(no rim)",
                ha="center", va="center", fontsize=6.2, color=col, **FONT, zorder=8)
    ax.text(pcx, pcz, f"{fmt_dia(DRUM_D)}\nHOUSING\n({LT_HOUSING_ARC}° rim, 2 arcs)\nHOUSING PLAN — 1:2", ha="center",
            va="center", fontsize=6.8, color=C_DIM, **FONT, zorder=8)
    ax.text(pcx, pcz - pr - 55,
            f"RIVET PATTERN — {LT_HOUSING_RIVET_N}× {fmt_in(LT_RIVET_D)} per edge @ ~{fmt_mm(LT_HOUSING_RIVET_PITCH)}\n"
            f"(top + bottom · {2 * LT_HOUSING_RIVET_N} rivets total · rivet symbols schematic)", ha="center", va="top",
            fontsize=6.8, color=C_OUT, **FONT, zorder=8)

    notes = [
        "HOUSING → FRAME ATTACHMENT  (fixed outer skin — does NOT rotate)",
        f"1. The skin extends to the beam OUTER faces; its top + bottom rows BLIND-RIVET to a rolled steel RIVET RING behind it (SECTION A-A): {fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_T)} A36 angle rolled leg-in, heel R{fmt_num(LT_HOUSING_RING_R)} on the bore, {LT_HOUSING_RING_N} segments of {LT_HOUSING_RING_ARC:.1f}° (one per 100° arc per end). Top segments hang under the top beam, bottom ones sit on the bottom beam; each is welded to its beam at mid-arc ({fmt_mm(LT_HOUSING_RING_WELD)} fillet). The beams meet the skin only at the notches, so the ring is what the rivets grip. 97525A435 Ø1/8\" 18-8 SS, {fmt_mm(LT_HOUSING_T)} HDPE + {fmt_mm(LT_HOUSING_RING_T)} leg; set from outside.",
        f"2. The two central axle beams PASS THROUGH the wall at 90° + 270° (beam half-span {fmt_num(LT_AXLE_BEAM_SPAN / 2)} > housing R{int(DRUM_D // 2)}), so each extension band is NOTCHED around the beam (≈{fmt_mm(round(2 * LT_BEAM_NOTCH_DEG / 360 * 2 * math.pi * LT_HOUSING_R))} — see Sheet 2). A closed-cell EPDM foam LIGHT-SEAL wraps the beam at each of the 4 notches + a DP8010/silicone bead — a STATIC light-tight seal (beam + housing both fixed). WITHOUT it the notch is a light leak.",
        f"3. Drill #30 (Ø{fmt_num(LT_RIVET_HOLE)}) through skin + ring leg, {LT_HOUSING_RIVET_N}× {fmt_in(LT_RIVET_D)} SS blind rivets per edge ({LT_HOUSING_RIVETS_PER_ARC} per arc at an even pitch, half a pitch in from each H-mullion — all on the ring and clear of the beam weld; Sheet 2); light-tightness is carried by the drum + running-gap wipers (the skin edge is a structural fix, not a light seal).",
        f"4. NO WELDED SEAM — the housing is TWO 100° arc panels that SLIDE into {LT_HBAR_N} opening-edge Al H-MULLIONS (DETAIL B; Eagle SGN-113 H-divider). One slot takes the arc-panel edge (full height); the sill/header BAND pieces (glued/riveted) take the opposite slot at top + bottom. Riveted thru the flange + HDPE @ ~{fmt_mm(LT_HBAR_RIVET_PITCH)} — {fmt_in(LT_RIVET_D)} 18-8 SS blind, McMaster 97525A430 (grip 0.251–0.312in; flange + panel + flange {fmt_mm(round(LT_HBAR_STACK, 1))}).",
        f"5. The 4 H-mullions run full height and each end is tied to the near or far cage rail by a short MULLION TIE (DETAIL C): {LT_TIE_N} off, {fmt_mm(round(LT_TIE_L))} (short point {fmt_mm(round(LT_TIE_L_SHORT))}) of 1×1×1/8in 6061-T6 angle, inner end mitered {LT_OPENING_DEG // 2}° off square to stand {fmt_mm(LT_TIE_MITER_CLR)} off the mullion. Flat leg on TOP of the bottom rails and UNDER the top rails, upstand away from the drum. L-CLIP: {fmt_mm(LT_HBAR_CLIP_L)} of the same angle on the mullion's OUTER flange, {LT_HBAR_CLIP_RIVETS}× {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets right through clip + mullion + panel / band ({fmt_mm(round(LT_CLIP_STACK, 1))}, McMaster 97525A440), one each side of the web; 1× M{LT_HBAR_END_BOLT}×20 joins it to the tie. Tie rivets hold a 100 lbf push at mid-height of the opening edge at SF {LT_TIE_RIVET_SF:.1f}, the skin's own help ignored.",
        f"6. MID-HEIGHT STIFFENER (optional — field-confirm): each ~{fmt_mm(LT_HOUSING_Z_TOP - LT_HOUSING_Z_BOT)}-tall 100° arc panel is edge-supported only (its two H-mullions + the rivet rings). If the built panel reads floppy, add a mid-height Al angle ring (arc'd to R{int(DRUM_D // 2)}, blind-riveted across the panel, ends on the X-near/far frame rails). Not currently fitted.",
        "SECTION A–A 7:1 · DETAIL B 7:1 · DETAIL C 2:1 · HOUSING PLAN 1:2 · fastener symbols schematic · ALL DIMS IN mm",
    ]
    draw_notes(ax, notes, X_LO + 930, -320, 14, fs=5, font=FONT, width=650,
               title_color=TITLE_COL, wrap=130)

    title_block(ax, f"SHEET 9 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="HOUSING → FRAME ATTACHMENT (OUTER-SKIN FIXING)",
                scale_note="SECTION 7:1 · DETAIL B 7:1 · DETAIL C 2:1 · HOUSING PLAN 1:2 · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet9.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet9.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 10 — Combined top-end assembly (radial half-section, drawn to scale · 100mm bar)
# One radial half-section at the TOP end showing BOTH joints nested concentrically:
#   inner ROTATING drum shell→cap lap joint (Sheet 4) + outer FIXED housing→frame
#   lap joint (Sheet 9), with the upper SKF 6215 bearing and the running-gap seal
#   between them — so the reader sees how the two combine at the same level.
# Axis on the LEFT (r = 0), radius increases to the right; z = height near the top.
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet10():
    X_LO, X_HI, Z_LO, Z_HI = -200, 820, -560, 320
    FIG_W = 15.5
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")                                                   # ISOTROPIC — drawn to scale
    ax.axis("off")

    ax.text(300, Z_HI - 6, "TOP-END ASSEMBLY  (radial half-section on the drum axis — DRAWN TO SCALE)",
            ha="center", va="top", fontsize=8.5, color=TITLE_COL, fontweight="bold",
            **FONT, zorder=15)

    # ── Real dimensions (mm) from constants; z datum = cap top plane ─────────
    CAPR = LT_CAP_OD / 2                     # cap radius
    DIR_ = LT_DRUM_OR - LT_DRUM_T            # drum shell inner
    DOR_ = LT_DRUM_OR                        # drum shell outer
    HIR_ = LT_HOUSING_R - LT_HOUSING_T       # housing inner
    HOR_ = LT_HOUSING_R                      # housing outer
    bID, bOD, bW = LT_BRG_BORE / 2, LT_BRG_OD / 2, LT_BRG_W
    SHAFT_L = LT_STUB_SHAFT_L
    Z_BRG0 = LT_BRG_STANDOFF                 # bearing bottom
    Z_BEAM0 = LT_BEAM_STANDOFF               # top-beam underside
    Z_BRK = -150                             # break-line level (drum/housing continue down)

    # ── Rotation axis (left edge, r = 0) ─────────────────────────────────────
    draw_cl_v(ax, 0, Z_BRK - 20, Z_BEAM0 + 130)
    ax.text(-10, Z_BEAM0 + 120, "DRUM\nAXIS", ha="right", va="top", fontsize=6.2,
            color=C_CL, **FONT, zorder=9)

    # ── FIXED: axle beam — HOLLOW RHS in longitudinal section (both walls solid, bore void) ─
    hollow_beam_long(ax, 0, Z_BEAM0, LT_AXLE_BEAM_SPAN / 2, LT_AXLE_BEAM_H,
                     LT_AXLE_BEAM_T, "bottom", fc=C_STEEL, lw=1.4, zorder=4, breaks=False,
                     open_ends=("left",))               # OPEN at the drum axis (tube continues to the other half)
    # ── FIXED: cage corner post — HOLLOW vertical RHS framing the beam end ────
    POST_R0 = LT_AXLE_BEAM_SPAN / 2                                          # beam outer end / cage corner
    hollow_beam_long(ax, POST_R0, Z_BRK, LT_FRAME_RHS, Z_BEAM0 + LT_AXLE_BEAM_H - Z_BRK,
                     LT_FRAME_T, "left", fc=C_STEEL, lw=1.4, zorder=3, breaks=False,
                     open_ends=("bottom",))             # OPEN at the bottom (post continues down full height)
    # ── Upper SKF 6215 bearing (to scale) + hard-anodized Al ring + steel mount plate ─
    Z_PLATE0 = Z_BEAM0 - LT_BRG_PLATE_T                                             # mount-plate underside (welded under the beam)
    draw_rect(ax, LT_BRG_PLATE_BORE_UP / 2, Z_PLATE0, (LT_BRG_PLATE_OD - LT_BRG_PLATE_BORE_UP) / 2, LT_BRG_PLATE_T, fc=C_STEEL, lw=1.2, zorder=6)  # Ø240×12 steel mount plate, Ø100 center hole (welded to beam)
    for wx in (LT_BRG_PLATE_OD / 2,):                                               # fillet weld plate↔beam (outer edge)
        ax.add_patch(mpatches.Polygon([(wx, Z_BEAM0), (wx - LT_FRAME_WELD, Z_BEAM0), (wx, Z_BEAM0 - LT_FRAME_WELD)], closed=True, fc="#CC4422", ec="#CC4422", zorder=8))
    Z_RING0 = LT_TOPRING_Z0 - DRUM_H_LT                                             # ring drum-side face
    draw_rect(ax, bOD, Z_RING0, LT_TOPRING_OD / 2 - bOD, Z_PLATE0 - Z_RING0, fc=C_ALUM, lw=1.0, zorder=5)  # Ø240 Al ring (bolts up to the plate)
    draw_rect(ax, bOD - 7.5, Z_BRG0, 7.5, bW, fc=C_STEEL, lw=0.8, zorder=6)         # outer race
    draw_rect(ax, bID, Z_BRG0, 7.5, bW, fc=C_STEEL, lw=0.8, zorder=6)               # inner race
    draw_circle(ax, (bID + bOD) / 2, Z_BRG0 + bW / 2, 8, lw=0.7, color=C_OUT,
                fill=True, fc="white", zorder=7)                                     # one ball (section)
    # ── ROTATING: stub shaft + bolted hub + cap ──────────────────────────────
    Z_STUB_TOP = Z_BRG0 + bW                                                        # stub faced flush with the inner-race top
    _fr, _FT = LT_STUB_FILLET_R, LT_STUB_FLANGE_T
    _half = [(0, 0), (LT_STUB_FLANGE_OD / 2, 0), (LT_STUB_FLANGE_OD / 2, _FT), (bID + _fr, _FT), (bID, _FT + _fr),
             (bID, Z_STUB_TOP), (0, Z_STUB_TOP)]
    ax.add_patch(mpatches.Polygon(_half, closed=True, fc=C_STEEL, ec=C_OUT, hatch="///", lw=1.2, zorder=6))  # stub + flange: ONE turned part
    draw_rect(ax, 0, Z_STUB_TOP, LT_RETAINER_OD / 2, LT_RETAINER_T, fc="#9AA0A8", lw=1.0, zorder=7)  # end-retainer plate (into the plate hole)
    draw_rect(ax, bID, Z_BRG0 - LT_CIRCLIP_GROOVE_W, 4.5, 2.5, fc="#707078", lw=0.6, zorder=8)   # drum-side DIN 471 circlip (in the running gap)
    draw_rect(ax, 0, -LT_CAP_TOP_T, CAPR, LT_CAP_TOP_T, fc=C_ALUM, lw=1.2, zorder=5)  # 8mm Al cap disc
    leader(ax, LT_RETAINER_OD / 2 - 6, Z_STUB_TOP + LT_RETAINER_T / 2, -15, Z_BEAM0 + 45,
           f"UPPER BEARING HELD: drum-side\nDIN 471 circlip + {fmt_dia(LT_RETAINER_OD)}×{fmt_mm(LT_RETAINER_T)}\nEND-RETAINER (M10 hex head into\nthe shaft end) in the plate's {fmt_dia(LT_BRG_PLATE_BORE_UP)}\nhole, {fmt_mm(LT_RETAINER_CLR)} under the beam\nSTUB + FLANGE TURNED FROM\nONE PIECE",
           fs=6.0, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    # ── Securing bolts (project convention) — each butts the faces it joins ─────
    # Ring → mount plate: CSK head on the RING BOTTOM, up through the ring, TAPPED into the solid
    # 12mm steel mount plate (welded across the beam) — no rivet-nut; the plate taps directly.
    rbx = LT_RING_BOLT_PCD / 2                                                        # Ø200 bolt circle — clear of the stub flange
    wnz = Z_PLATE0 + LT_BRG_PLATE_T * 0.6                                             # tapped into the mount plate
    draw_bolt(ax, rbx, (Z_BRG0 + wnz) / 2, wnz - Z_BRG0, d=10, head=-1, end="tapped", csk=True)
    # Cap → flange: countersunk flush in the cap face, THROUGH the cap and THROUGH the full 15mm
    # flange (tapped all the way through — a through-drilled + tapped hole is simpler to make than a
    # blind partial-depth one; no nut, the flange is the thread). Bolt ends flush at the flange far face.
    cbx = LT_STUB_FLANGE_PCD / 2                                                      # bolt circle — clear of the shaft and the flange edge
    cb0, cb1 = -LT_CAP_TOP_T, LT_STUB_FLANGE_T                                         # cap (CSK head) → flange far face
    draw_bolt(ax, cbx, (cb0 + cb1) / 2, cb1 - cb0, d=LT_STUB_FLANGE_BOLT_D, head=-1, end="tapped", csk=True)
    leader(ax, rbx, wnz + 6, POST_R0 - 250, Z_BEAM0 + LT_AXLE_BEAM_H + 30,
           f"Al RING → MOUNT PLATE\n{RING_SCREWS} flat head TAPPED\n({fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel, welded to the beam)", fs=6.0, color=C_OUT,
           ha="right", arrow_style="->", font=FONT)
    leader(ax, cbx, -LT_CAP_TOP_T, -120, -LT_CAP_TOP_T - 45,
           f"CAP → FLANGE\n{FL_BOLTS} COUNTERSUNK into\nTAPPED flange (no nut)", fs=6.0, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ── INNER joint — drum shell → cap lap (to scale; detail on Sheet 4) ─────
    Z_SHRIV = -LT_CAP_TOP_T - LT_LAP_H / 2                                                     # shell → lip rivet row
    l_angle(ax, CAPR, -LT_CAP_TOP_T, -LT_RIM_LEG, -LT_LAP_H, LT_RIM_T, fc=C_ALUM, lw=0.8, zorder=6)  # rim-angle (L) — flat leg under the cap + lip down
    draw_rect(ax, DIR_, Z_BRK, LT_DRUM_T, -Z_BRK, fc=C_LT_DRUM, lw=1.0, zorder=7)            # drum shell (laps the lip, top flush with the cap)
    blind_rivet(ax, (CAPR - LT_RIM_T + DOR_) / 2, Z_SHRIV, 0,
                DOR_ - (CAPR - LT_RIM_T), d=LT_RIVET_D)                                       # RADIAL blind rivet (in-section, dome outboard)

    # ── Running gap (open here) — the seal is the 4 VERTICAL drum-OD strip brushes, which sit
    # BELOW the cap lap (not at this level); shown + detailed on Sheets 4 & 7, called out by the
    # leader below. (No horizontal seal element here — that was a stale felt-seal artifact.)

    # ── FIXED outer skin — at the beam azimuth (90°/270°) the axle beam half-span (481) exceeds the
    #    housing R (400), so the beam passes THROUGH the wall and the skin is NOTCHED around it here
    #    (EPDM-foam light-seal in the notch gap). The skin's top rivet row lands on the rolled RIVET
    #    RING welded under the beam (full detail Sheet 9); the nearest rivets sit just off this plane.
    draw_rect(ax, HIR_, Z_BRK, LT_HOUSING_T, Z_BEAM0 - Z_BRK, fc="#DDE4EC", lw=1.0, zorder=6)  # skin stops at the beam underside (notched around the beam above)
    RGL, RGT = LT_HOUSING_RING_LEG, LT_HOUSING_RING_T
    l_angle(ax, HIR_, Z_BEAM0, -RGL, -RGL, RGT, fc=C_STEEL, lw=1.0, zorder=7)          # rivet ring (rolled angle, leg-in)
    ax.add_patch(mpatches.Polygon([(HIR_ - RGL, Z_BEAM0), (HIR_ - RGL - LT_HOUSING_RING_WELD * 1.6, Z_BEAM0),
                                   (HIR_ - RGL, Z_BEAM0 - LT_HOUSING_RING_WELD * 1.6)], closed=True,
                                  fc="#CC4422", ec="#CC4422", zorder=8))             # toe fillet → beam
    Z_HRIV = LT_HOUSING_RIVET_Z_TOP - DRUM_H_LT                                     # skin → ring rivet row
    blind_rivet(ax, HIR_ + (LT_HOUSING_T - RGT) / 2, Z_HRIV, 0,
                LT_HOUSING_T + RGT, d=LT_RIVET_D)                                       # skin → ring (row just off-section)
    leader(ax, HIR_ - RGL * 0.3, Z_BEAM0 + 2, HIR_ + 10, Z_BEAM0 + LT_AXLE_BEAM_H + 70,
           f"RIVET RING {fmt_in(RGL)}×{fmt_in(RGL)}×{fmt_in(RGT)} steel\nangle, welded under the beam;\nskin rivets to its leg (row just\noff-section) · skin NOTCHED round\nthe beam (EPDM LIGHT-SEAL) · Sheet 9",
           fs=5.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # break lines (drum + housing continue down to the floor) ─────────────────
    for r0, r1 in ((DIR_ - 4, DOR_ + 4), (HIR_ - 4, HOR_ + 4)):
        for dz in (0, 8, 16):
            ax.plot([r0, r1], [Z_BRK + 6 + dz, Z_BRK + 14 + dz], color=C_OUT, lw=0.6, zorder=9)

    # ── Detail bubbles → the enlarged joint sheets (A→4, B→8; see notes) ─────
    for (rc, zc, tag) in ((CAPR, Z_SHRIV, "A"), (HIR_ - 12, Z_BEAM0 - 10, "B")):
        draw_circle(ax, rc, zc, 22, lw=1.0, color=C_DIM, ls="--", zorder=8)
        leader(ax, rc - 18, zc, rc - 80, zc, tag, fs=11, color=C_DIM,
               ha="center", va="center", arrow_style="->", lw=0.9, zorder=9,
               font={**FONT, "fontweight": "bold"})

    # ── Scale bar (100 mm, to scale) ─────────────────────────────────────────
    sb_z = Z_BRK - 70
    ax.plot([0, 100], [sb_z, sb_z], color=C_OUT, lw=1.6, zorder=9)
    for xt in (0, 50, 100):
        ax.plot([xt, xt], [sb_z - 7, sb_z + 7], color=C_OUT, lw=1.2, zorder=9)
    ax.text(50, sb_z - 16, "100 mm  (scale bar)", ha="center", va="top", fontsize=6.5,
            color=C_OUT, **FONT, zorder=9)

    # ── Key dimensions (to scale) ────────────────────────────────────────────
    draw_dim_v(ax, -95, LT_STUB_FLANGE_T, LT_STUB_FLANGE_T + SHAFT_L, f"{fmt_mm(SHAFT_L)} STUB ({fmt_dia(LT_BRG_BORE)})", fs=6.5, font=FONT)
    draw_dim_h(ax, 0, CAPR, -LT_CAP_TOP_T - 60, f"{fmt_dia(LT_CAP_OD)} CAP (radius)",
               fs=6.5, above=False, font=FONT)
    # ── A/B rail positions — radial (dim_h) + vertical joint rise (dim_v) ────
    draw_dim_h(ax, 0, DOR_, -LT_CAP_TOP_T - 95, f"R{fmt_num(DOR_)} — A: rotating drum rail (Ø{2 * LT_DRUM_OR})", fs=6.0, above=False, font=FONT)
    draw_dim_h(ax, 0, HOR_, -LT_CAP_TOP_T - 135, f"R{fmt_num(HOR_)} — B: fixed housing rail ({fmt_dia(DRUM_D)})", fs=6.0, above=False, font=FONT)
    draw_dim_v(ax, HOR_ + 45, Z_SHRIV, Z_HRIV,
               f"{fmt_mm(round(Z_HRIV - Z_SHRIV, 1))} A→B RISE", fs=6.0, font=FONT, lbl_bg=True, zorder=16)
    z_pd = -55                                                               # value on the dim; what it spans on a leader (the gap is too narrow for both)
    draw_dim_h(ax, HOR_, POST_R0, z_pd, f"{fmt_mm(POST_R0 - HOR_)}", fs=6.0, font=FONT)
    leader(ax, (HOR_ + POST_R0) / 2, z_pd, 575, -80, "fixed housing outer skin → corner post",
           fs=6.0, color=C_DIM, ha="left", arrow_style="->", font=FONT)

    # ── Zone tags ────────────────────────────────────────────────────────────
    ax.text(210, -40, "◄ ROTATES WITH DRUM", ha="center", va="center", fontsize=7,
            color="#407040", fontweight="bold", **FONT, zorder=9)
    ax.text(300, Z_BEAM0 + LT_AXLE_BEAM_H + 10, "FIXED (FRAME + HOUSING) ►", ha="center", va="center", fontsize=7,
            color="#5060A0", fontweight="bold", **FONT, zorder=9)

    # ── Leaders ──────────────────────────────────────────────────────────────
    leader(ax, (bID + bOD) / 2, Z_BRG0 + bW / 2, 70, Z_BEAM0 + 130,
           "SKF 6215-2RS1 C3 upper bearing\nin hard-anodized Al ring,\nbolted to the axle beam (Sheet 5)",
           fs=6.5, color=C_OUT, ha="center", arrow_style="->", font=FONT)
    leader(ax, 30, 8, -20, -20, f"Al CAP + BOLTED\nSTUB HUB ({FL_BOLTS})", fs=6.5, color=C_OUT,
           ha="right", arrow_style="->", font=FONT)
    leader(ax, DOR_ + LT_RUN_GAP / 2, -20, 575, 55,
           f"RUNNING GAP {fmt_mm(LT_RUN_GAP)} — {LT_WIPER_N}× 74405T126 strip brushes in\n8813T426 holders FLANGE-RIVETED to the ROTATING\ndrum OD, bristles wiping the fixed bore\n(Sheets 4/7)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, LT_AXLE_BEAM_SPAN / 2 - 60, Z_BEAM0 + LT_AXLE_BEAM_H / 2, 575, Z_BEAM0 + 120,
           f"AXLE BEAM {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} steel SHS — carries the central\nbearing + the fixed housing;\nswing-panel weldment (Sheet 8)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, POST_R0 + LT_FRAME_RHS / 2, -35, 575, -35,
           f"CAGE CORNER POST {fmt_tube(LT_FRAME_RHS, LT_FRAME_RHS, LT_AXLE_BEAM_T)} SHS\nframes the beam end · welded to the panel\nrails (Sheet 8)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, HOR_, -110, 575, -130, f"FIXED HOUSING {fmt_dia(DRUM_D)} (outer skin)\nrotating drum Ø{2 * LT_DRUM_OR} inside",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    notes = [
        "COMBINED TOP-END ASSEMBLY  (drawn to scale — see 100mm bar)",
        "The rotating drum (cap + shell on the stub shaft) hangs from the central bearing and turns inside the fixed housing; the two never touch — a brush-sealed running gap separates them (4× vertical 74405T126 strip brushes on the drum OD, Sheets 4 & 7).",
        "INNER joint (rotating), DETAIL A: drum shell laps the cap rim-angle — SS blind rivets + DP8010; full detail on Sheet 4.",
        "OUTER joint (fixed), DETAIL B: the housing skin blind-rivets to a rolled steel RIVET RING welded under the axle beam (the beam itself meets the skin only at the notch); full detail on Sheet 9.",
        "The two joints sit at different heights (drum joint at the cap, housing joint at the rivet ring under the beam) and on opposite walls of the running gap, so the rotating rivets always clear the fixed ones.",
        f"Drum + housing continue below the break lines to the floor (drum {fmt_mm(DRUM_H_LT - LT_DRUM_Z_BOT)}, bottom-cap underside → cap top; housing skin {fmt_mm(LT_CAGE_TOP - LT_CAGE_BOT)}, beam outer face to outer face). Bottom end mirrors this, with the lower bearing in a welded steel floor collar (Sheet 5). ALL DIMS IN mm.",
    ]
    draw_notes(ax, notes, X_LO + 40, Z_BRK - 170, 14, fs=7, font=FONT, width=650,
               title_color=TITLE_COL, wrap=125)

    title_block(ax, f"SHEET 10 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="COMBINED TOP-END ASSEMBLY (INNER + OUTER LAP JOINTS)",
                scale_note="HALF-SECTION · TO SCALE (100mm bar) · DETAILS A/B → SHEETS 4 & 9",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.72)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet10.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet10.png saved")


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 11 — Pull-handle mount detail (to scale): stile → cap PLUG joint + handle
# ═════════════════════════════════════════════════════════════════════════════
def draw_sheet11():
    X_LO, X_HI, Z_LO, Z_HI = -120, 1240, -560, 320
    FIG_W = 15.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # ══ VIEW A — STILE → CAP PLUG JOINT (section · SCALE 3:1) ═════════════════
    A = 3.0
    ax0, cz = 150, 120                              # joint x-center; cap-underside plane
    def AX(mm): return ax0 + A * mm
    def AZ(mm): return cz + A * mm
    ax.text(ax0, AZ(LT_CAP_TOP_T) + 52, "VIEW A — STILE → CAP PLUG JOINT  (section · 3:1)",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    draw_rect(ax, AX(-43), AZ(0), A * 86, A * LT_CAP_TOP_T, fc=C_ALUM, lw=1.6, zorder=6)        # 8mm Al top cap
    sbot = -110
    T, PLW, PLH = LT_HANDLE_STILE_T, LT_HANDLE_STILE_W - 2 * LT_HANDLE_STILE_T, LT_HANDLE_STILE_PLUG_H   # stile wall; plug fills the bore
    draw_rect(ax, AX(-LT_HANDLE_STILE_W / 2), AZ(sbot), A * LT_HANDLE_STILE_W, A * (0 - sbot), fc=C_STEEL, lw=1.6, zorder=6)  # stile RHS (section)
    draw_rect(ax, AX(-LT_HANDLE_STILE_W / 2 + T), AZ(sbot + T), A * PLW, A * (0 - sbot - T), fc=BG, lw=0.8, zorder=7)  # bore
    draw_rect(ax, AX(-PLW / 2), AZ(-PLH), A * PLW, A * PLH, fc="#9AA0A8", lw=1.4, zorder=8)     # solid steel plug (TAPPED)
    # cap bolt — COUNTERSUNK in the cap OUTSIDE face, DOWN through the cap, threading into the TAPPED
    # plug (driven from outside the cap = wrench-accessible; sealed for light-tightness).
    draw_bolt(ax, ax0, (AZ(LT_CAP_TOP_T) + AZ(-LT_HANDLE_STILE_BOLT_ENGAGE)) / 2, AZ(LT_CAP_TOP_T) - AZ(-LT_HANDLE_STILE_BOLT_ENGAGE),
              d=A * 10, head=1, end="tapped", csk=True, zb=10)
    for zc in (-16, -30):                           # 2× M6 flat-tip set screws through the wall, seating in a spot on the plug
        draw_rect(ax, AX(-LT_HANDLE_STILE_W / 2), AZ(zc) - A * 3, A * 8, A * 6, fc="#606068", lw=0.7, zorder=9)    # M6×8 flat tip
        ax.plot([AX(-LT_HANDLE_STILE_W / 2), AX(-LT_HANDLE_STILE_W / 2)], [AZ(zc) - A * 1.6, AZ(zc) + A * 1.6], color=C_OUT, lw=1.4, zorder=10)  # socket end
    for zz in (sbot + 6, sbot + 12):                # break marks (stile continues down)
        ax.plot([AX(-LT_HANDLE_STILE_W / 2) + 5, AX(LT_HANDLE_STILE_W / 2) - 5], [AZ(zz) - 5, AZ(zz) + 5], color=C_OUT, lw=0.8, zorder=9)
    draw_dim_v(ax, AX(-43) - 34, AZ(0), AZ(LT_CAP_TOP_T), f"{fmt_stock(LT_CAP_TOP_T)}", fs=6.0, font=FONT)
    draw_dim_h(ax, AX(-LT_HANDLE_STILE_W / 2), AX(LT_HANDLE_STILE_W / 2), AZ(sbot) - 38, f"{fmt_stock(LT_HANDLE_STILE_W)}", fs=6.5, above=False, font=FONT)
    draw_dim_v(ax, AX(LT_HANDLE_STILE_W / 2) + 38, AZ(-PLH), AZ(0), f"{fmt_mm(PLH)}", fs=6.0, right=True, font=FONT)
    draw_dim_h(ax, AX(-PLW / 2), AX(PLW / 2), AZ(-PLH) - 34, f"{fmt_mm(PLW)}", fs=6.0, above=False, font=FONT)
    leader(ax, AX(30), AZ(4), AX(66) + 46, AZ(4) - 20, f"TOP CAP — {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al", fs=6.5, color=C_DIM, ha="left", arrow_style="->", font=FONT)
    leader(ax, ax0, AZ(LT_CAP_TOP_T), AX(43) + 46, AZ(18),
           f"M10×{LT_STILE_SCREW_L} COUNTERSUNK SCREW — driven from the cap's OUTSIDE\nface (wrench-accessible), THROUGH the cap into the plug,\nBLIND-tapped {LT_STILE_TAP_DEPTH}mm (solid floor); sealed (DP8010)",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, AX(6), AZ(-37), AX(43) + 46, AZ(-66),
           f"SOLID STEEL PLUG (TAPPED, ~{fmt_num(PLW)}×{fmt_num(PLW)}×{PLH}) fills the open\n{fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} RHS end + carries the cap-bolt thread.\nLoad path: handle → tube → set screws → plug →\ncap bolt → cap",
           fs=6.5, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, AX(-LT_HANDLE_STILE_W / 2), AZ(-16), AX(-43) - 64, AZ(-8),
           "2× M6 FLAT-TIP SET SCREWS\nthru wall → Ø5 spot in plug\n(anti-rotation)",
           fs=6.2, color=C_OUT, ha="right", arrow_style="->", font=FONT)
    leader(ax, AX(-LT_HANDLE_STILE_W / 2), AZ(sbot + 34), AX(-43) - 34, AZ(sbot + 78),
           f"STILE — {fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} steel RHS\n(spans cap → cap, {LT_HANDLE_STILE_L}mm)", fs=6.5, color=C_OUT, ha="right", arrow_style="->", font=FONT)

    # ══ VIEW B — HANDLE ARRANGEMENT (interior elevation · SCALE 1:2) ══════════
    B = 0.55
    bx, bz = 980, 40                              # stile axis; grip midpoint
    def BX(mm): return bx + B * mm
    def BZ(mm): return bz + B * mm
    hd = HP_PULL_HANDLE_BAR_D
    ax.text(bx, BZ(HP_PULL_HANDLE_L / 2) + 74, "VIEW B — HANDLE ARRANGEMENT  (interior elevation · 1:2)",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    draw_rect(ax, BX(-LT_HANDLE_STILE_W / 2), BZ(-HP_PULL_HANDLE_L / 2 - 70), B * LT_HANDLE_STILE_W, B * (HP_PULL_HANDLE_L + 140), fc=C_STEEL, lw=1.4, zorder=5)  # stile (elevation)
    for zz in (BZ(HP_PULL_HANDLE_L / 2 + 55), BZ(HP_PULL_HANDLE_L / 2 + 62), BZ(-HP_PULL_HANDLE_L / 2 - 55), BZ(-HP_PULL_HANDLE_L / 2 - 62)):  # break marks
        ax.plot([BX(-LT_HANDLE_STILE_W / 2) + 3, BX(LT_HANDLE_STILE_W / 2) - 3], [zz - 3, zz + 3], color=C_OUT, lw=0.6, zorder=8)

    gxo = -LT_HANDLE_STILE_W / 2 - HP_PULL_HANDLE_STANDOFF + hd / 2                  # grip CL
    tbs_drawing.pull_handle_1871a65(ax, lambda u, w: (BX(-LT_HANDLE_STILE_W / 2 - u), BZ(w)), view="side", zorder=8, fc="#C9CCD2")
    draw_dim_v(ax, BX(gxo) - B * hd - 46, BZ(-HP_PULL_HANDLE_L / 2), BZ(HP_PULL_HANDLE_L / 2), f"{fmt_stock(HP_PULL_HANDLE_L)} HANDLE", fs=6.5, font=FONT)
    draw_dim_h(ax, BX(-LT_HANDLE_STILE_W / 2 - HP_PULL_HANDLE_STANDOFF), BX(-LT_HANDLE_STILE_W / 2), BZ(-HP_PULL_HANDLE_L / 2) - 55, f"{fmt_stock(HP_PULL_HANDLE_STANDOFF)} STANDOFF", fs=6.5, above=False, font=FONT)
    leader(ax, BX(gxo), BZ(HP_PULL_HANDLE_L / 4), BX(LT_HANDLE_STILE_W * 0.9) + 12, BZ(HP_PULL_HANDLE_L / 4 + 40),
           f"McMaster 1871A65 — Ø{fmt_in(HP_PULL_HANDLE_BAR_D)} bent\nrod, flat end tabs; 4× M6 × {fmt_mm(HP_PULL_HANDLE_SCREW_L)}\nscrews (2 per tab) into\nRIVET-NUTS in the 0.120in\nRHS wall",
           fs=6.2, color=C_OUT, ha="left", arrow_style="->", font=FONT)

    # ══ Notes ═════════════════════════════════════════════════════════════════
    notes = [
        "PULL-HANDLE MOUNT  (interior face only — no fastener pierces the drum wall / no light leak)",
        f"1. Stile: {fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} mild-steel RHS (primed + flat black), spans + fastens between the two {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al caps (top + bottom ends identical).",
        f"2. Each open RHS end takes a SOLID STEEL PLUG (~{PLW}×{PLW}×{PLH}), TAPPED, locked in the tube by 2× M6×8 flat-tip set screws (18-8, film pack) through the wall into Ø5 spots — anti-rotation; the open section gets a solid fastening body.",
        f"3. A single M10×{LT_STILE_SCREW_L} COUNTERSUNK screw (the F2 SKU, 91294A337) is driven from the cap's OUTSIDE face (wrench-accessible), THROUGH the cap into the plug, BLIND-tapped {LT_STILE_TAP_DEPTH}mm so a solid floor stays under the thread — sealed with DP8010 for light-tightness. Pull load path: handle → tube → set screws → plug → cap bolt → cap (lands in the structural cap, not the thin HDPE wall).",
        f"4. Off-the-shelf pull handle McMaster 1871A65 (Ø0.5\" bent rod, {fmt_stock(HP_PULL_HANDLE_L)} long, {fmt_stock(HP_PULL_HANDLE_STANDOFF)} high) screws on through its two flat end tabs — 4× M6 × {fmt_mm(HP_PULL_HANDLE_SCREW_L)} hex screws, 18-8 (the spray/electrical pack; 2 per tab, 1.00in apart) into M6 twist-resistant RIVET-NUTS (0.7–4.2mm grip, {fmt_dia(HP_RIVNUT_DRILL_D)} drill) set in the hollow RHS wall (View B). No welds anywhere.",
    ]
    draw_notes(ax, notes, X_LO + 40, -320, 20, fs=7, font=FONT, width=1270, wrap=165, title_color=TITLE_COL)

    title_block(ax, f"SHEET 11 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="PULL-HANDLE MOUNT — STILE → CAP PLUG JOINT + HANDLE ARRANGEMENT",
                scale_note="VIEW A 3:1 · VIEW B 1:2 · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet11.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet11.png saved")


def draw_sheet12():
    # Top-end seal cross-section pulled off Sheet 7 and drawn large + schematic (radial gap
    # exaggerated) so the foam/brush seal path is easy to read; not a true single scale.
    X_LO, X_HI, Z_LO, Z_HI = 120, 1500, -360, 1000
    FIG_W = 10.0
    FIG_H = FIG_W * (Z_HI - Z_LO) / (X_HI - X_LO)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")
    S = 1.5

    # ══ TOP-END LIGHT PATH (axial section · 1.5:1) ═══════════════════════════
    # (the running-gap brush radial section lives on Sheet 4 — HOLDER PROFILE — so
    #  it is not duplicated here; this sheet is the axial top/bottom seal only.)
    otx, otz = 700, 560
    def TX(mm): return otx + S * mm
    def TZ(mm): return otz + S * mm
    ax.text(TX(0), TZ(230), "TOP-END LIGHT PATH  (axial section · schematic — radial gap exaggerated)\ngap CLOSED at the top by a foam seal on the housing bore · bottom identical",
            ha="center", va="bottom", fontsize=8.5, color=TITLE_COL, fontweight="bold", **FONT, zorder=15)
    draw_rect(ax, TX(-22), TZ(-175), S * 12, S * 205, fc=C_LT_DRUM, lw=1.2, zorder=5)   # drum shell (rotating)
    draw_rect(ax, TX(36), TZ(-175), S * 14, S * 235, fc="#DDE4EC", lw=1.2, zorder=5)    # housing wall (fixed)
    draw_rect(ax, TX(-120), TZ(6), S * 110, S * 22, fc=C_ALUM, lw=1.2, zorder=6)        # drum cap (rotating)
    draw_rect(ax, TX(-10), TZ(-40), S * 46, S * 34, fc="#1A1A1A", lw=1.0, zorder=7)     # one 3/4in EPDM band on the housing bore (wiped by the drum OD)
    ax.plot([TX(36), TX(36)], [TZ(-40), TZ(-6)], color="#8A5A2B", lw=2.6, zorder=8)     # PSA bond: foam → fixed housing bore
    ax.plot([TX(-10), TX(-10)], [TZ(-40), TZ(-6)], color="#B03030", lw=1.4, ls=(0, (2, 2)), zorder=8)  # wiping contact: drum OD sweeps the foam
    # running-gap brush: 8813T426 holder flange bonded to the drum OD, the channel hanging into the gap,
    # bristles across to the fixed housing bore (circumferential seal — see Sheet 4); stops below the foam.
    draw_rect(ax, TX(-10), TZ(-132), S * 2, S * 70, fc=C_ALUM, lw=0.5, zorder=6)        # holder flange on the drum OD
    draw_rect(ax, TX(-8), TZ(-132), S * 8, S * 70, fc="#8A8F98", lw=0.5, zorder=6)      # holder channel + brush backing
    for zz in range(-120, -66, 8):                                                      # black bristles → fixed housing
        ax.plot([TX(0), TX(36)], [TZ(zz), TZ(zz + 5)], color="#222", lw=0.6, zorder=6)
    ax.annotate("", xy=(TX(13), TZ(-42)), xytext=(TX(13), TZ(-165)),                    # daylight ray UP the gap …
                arrowprops=dict(arrowstyle="-|>", color="#E8A800", lw=1.8), zorder=8)
    for s1, s2 in (((-11, -50), (11, -36)), ((-11, -36), (11, -50))):                   # … killed at the seal (red ✗)
        ax.plot([TX(13 + s1[0]), TX(13 + s2[0])], [TZ(s1[1]), TZ(s2[1])], color="#D33", lw=2.2, zorder=9)
    leader(ax, TX(30), TZ(-20), TX(80), TZ(30),
           f"FOAM END SEAL — {fmt_in(LT_END_SEAL_T)} black EPDM foam (8694K97, slit\nto {fmt_in(LT_END_SEAL_W)} wide), PSA-BONDED to the fixed housing\nbore (brown) + silicone bead; compressed by the rotating drum OD (red)",
           fs=6.3, color=C_OUT, ha="left", arrow_style="->", font=FONT)
    leader(ax, TX(-70), TZ(17), TX(-128), TZ(50), "DRUM CAP (rotating)", fs=6.5, color=C_DIM, ha="right", arrow_style="->", font=FONT)
    leader(ax, TX(43), TZ(-90), TX(120), TZ(-70), "HOUSING (fixed)", fs=6.5, color=C_DIM, ha="left", arrow_style="->", font=FONT)
    leader(ax, TX(-7), TZ(-95), TX(-55), TZ(-160), f"BRUSH + {fmt_mm(LT_RUN_GAP)} gap\n(circumferential seal)", fs=6.5, color=C_DIM, ha="right", arrow_style="->", font=FONT)
    ax.text(TX(13), TZ(-195), "daylight ↑ the gap →\nBLOCKED at the end seal", ha="center", va="top",
            fontsize=6.5, color=C_OUT, **FONT, zorder=9)

    notes = [
        "TOP-END SEAL DETAIL  (enlarged from Sheet 7)",
        f"Top + bottom ends of the running gap: a {fmt_in(LT_END_SEAL_T)} black EPDM foam band — McMaster 8694K97 (the panel's strip) slit to {fmt_in(LT_END_SEAL_W)} wide — PSA-bonded to the FIXED bore at the drum's top and bottom as a continuous RING (each end: the two 100° housing arcs + an 80° arc across each opening on the sill / header band — 8 arcs in all, from {LT_END_SEAL_STRIPS} × 25 ft roll) + a silicone bead along its edges. The ring also shuts the spaces beyond the caps off both openings (Sheet 7, panel C). The rotating drum OD compresses it ~{100 * (LT_END_SEAL_T - LT_RUN_GAP) / LT_END_SEAL_T:.0f}% as it turns, closing the gap so a ray can't bypass the brushes over the top or under the bottom.",
        f"The {LT_WIPER_N}× strip brushes stop short of the foam bands; their radial section (8813T426 holder on the drum OD) is the HOLDER PROFILE inset on Sheet 4 — not duplicated here.",
        f"NOT TO SCALE — the radial running gap is exaggerated so the seal path reads clearly (a true {fmt_mm(LT_RUN_GAP)} gap would be a hairline here); vertical members ≈ 1.5×. See Sheet 4 for the to-scale (7:1) holder profile and Sheet 7 for the rotation/light-path plans A–C.",
    ]
    draw_notes(ax, notes, X_LO + 40, 150, 20, fs=7, font=FONT, width=1250, wrap=118, title_color=TITLE_COL)

    title_block(ax, f"SHEET 12 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="SEAL DETAIL — TOP-END FOAM SEAL (enlarged)",
                scale_note="SCHEMATIC (gap exaggerated) · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet12.png"),
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet12.png saved")



# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 13 — Cut list: every stock member of the light trap (as built by generate_lighttrap_model).
# Cage posts run full height; rails butt between the posts; the axle beams butt between the X rails.
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet13():
    from tbs_constants import (LT_FRAME_RHS, LT_CAGE_TOP, LT_CAGE_BOT, DRUM_CAGE_X0, DRUM_CAGE_X1, DRUM_CAGE_YD_L,
                               DRUM_CAGE_YD_R, LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T, LT_BBEAM_H,
                               LT_HOUSING_RING_R, LT_HOUSING_RIVET_PITCH, LT_DRUM_HEIGHT, LT_HOUSING_RING_ARC,
                               LT_HOUSING_RING_SEG_L, LT_HOUSING_RING_N, LT_BRG_PLATE_OD, LT_BRG_PLATE_T, LT_DRUM_CHAN_W,
                               LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T, LT_DRUM_CHAN_N, LT_DRUM_CHAN_COPE, LT_DRUM_CHAN_RIVET_PITCH, LT_SHELL_ARC, LT_CAP_OD, HP_TUBE_CAP_T)
    R = LT_FRAME_RHS
    post = LT_CAGE_TOP - LT_CAGE_BOT
    x_span = DRUM_CAGE_X1 - DRUM_CAGE_X0
    yd_span = DRUM_CAGE_YD_R - DRUM_CAGE_YD_L
    rail_x, rail_y = x_span - 2 * R, yd_span - 2 * R
    beam = yd_span - 2 * R
    shs_total = 4 * post + 4 * rail_x + 4 * rail_y + beam
    rows = [
        ("STEEL — welded cage (part of the swing-panel weldment)", None),
        ("Corner post", f"{fmt_tube(R, R, LT_AXLE_BEAM_T)} SHS", 4, f"{round(post)}", "full height Z{0}–{1}".format(LT_CAGE_BOT, LT_CAGE_TOP)),
        ("Back post foot cap", f"{fmt_stock(HP_TUBE_CAP_T)} A36 sheet, {fmt_stock(R)} square", 2, "—", "welded all round over the open foot (light)"),
        ("Rail, along X (top + bottom, near + far)", f"{fmt_tube(R, R, LT_AXLE_BEAM_T)} SHS", 4, f"{round(rail_x)}", "butts between the posts"),
        ("Rail, along Yd (top + bottom, front + back)", f"{fmt_tube(R, R, LT_AXLE_BEAM_T)} SHS", 4, f"{round(rail_y)}", "butts between the posts"),
        ("Top axle beam (drum axis)", f"{fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} SHS", 1, f"{round(beam)}", "butts between the X rails"),
        ("Bottom axle beam (drum axis)", f"{fmt_tube(LT_AXLE_BEAM_W, LT_BBEAM_H, LT_AXLE_BEAM_T)} RHS", 1, f"{round(beam)}", "butts between the X rails"),
        ("Bearing mount plate", f"{fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} A36 disc", 2, "—", "welded across each axle beam (Sheets 5–6)"),
        ("Housing rivet-ring segment", "1×1×1/8in A36 angle", LT_HOUSING_RING_N, f"{round(LT_HOUSING_RING_SEG_L)} arc",
         f"rolled leg-in, heel R{fmt_num(LT_HOUSING_RING_R)}, {LT_HOUSING_RING_ARC:.1f}° each (Sheet 9)"),
        ("Handle stile (inside the drum)", f"{fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} mild-steel RHS", 1, f"{LT_HANDLE_STILE_L}", "cap inner face → cap inner face; tapped plug each end (Sheet 1)"),
        ("Drum-lock receiver block", f"{fmt_in(LT_TLOCK_BLK_L)[:-2]} × 1-1/2in 1018 flat bar", len(LT_TLOCK_YD), f"{fmt_num(LT_TLOCK_BLK_H)}",
         f"bottom axle beam, Yd {LT_TLOCK_YD[0]} + {LT_TLOCK_YD[1]} (Sheet 8 Detail L)"),
        ("ALUMINUM", None),
        ("H-mullion (opening edge)", "Eagle SGN-113 H-divider", 4, f"{round(post)}", "arc panel in one slot, band in the other (Sheet 9 Detail B)"),
        ("Mullion tie", "1×1×1/8in 6061-T6 angle", LT_TIE_N, f"{round(LT_TIE_L)}", f"one end mitered {LT_OPENING_DEG // 2}° (short point {round(LT_TIE_L_SHORT)}); Sheet 9 Detail C"),
        ("H-mullion L-clip", "1×1×1/8in 6061-T6 angle", 2 * LT_HBAR_N, f"{LT_HBAR_CLIP_L}", f"ties + clips come from one 8 ft stick (Sheet 9 Detail C)"),
        ("Drum opening-edge channel", f"{fmt_shape(LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T)} U-channel 9001K428", LT_DRUM_CHAN_N, f"{round(LT_DRUM_HEIGHT)}", f"inner leg cut back {fmt_mm(LT_DRUM_CHAN_COPE)} each end; riveted @{LT_DRUM_CHAN_RIVET_PITCH} (Sheet 3)"),
        ("Drum channel filler strip", f"{fmt_in(LT_DRUM_FILL_T)[:-2]} × {fmt_in(LT_DRUM_FILL_W)} 6061 Al bar 8975K111", LT_DRUM_CHAN_N, f"{round(LT_DRUM_FILL_L)}", "in the channel slot, shell bore side (Sheet 3 DETAIL)"),
        ("Drum rim angle", f"{fmt_in(LT_RIM_LEG)[:-2]} × {fmt_in(LT_RIM_LEG)[:-2]} × {fmt_in(LT_RIM_T)} 6061-T6 angle", 4, f"{round(LT_RIM_SEG_L)} arc", f"2 rings at R{fmt_num(LT_CAP_OD / 2)}, each cut in 2 at the stile (Sheet 4)"),
    ]
    fig = plt.figure(figsize=(15, 10))
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.03, 0.10, 0.94, 0.86]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(0, 98, "LIGHT-TRAP CUT LIST — STOCK MEMBERS (one light trap)", fontsize=11, fontweight="bold", color=C_OUT,
            va="top", **FONT)
    cols = (0, 34, 58, 64, 74)
    heads = ("PART", "STOCK", "QTY", "CUT (mm)", "NOTE")
    y, ROW_P = 92, 3.25
    for x, h in zip(cols, heads):
        ax.text(x, y, h, fontsize=7.2, fontweight="bold", color=C_OUT, va="center", **FONT)
    ax.plot([0, 100], [y - 2, y - 2], color=C_OUT, lw=0.8)
    y -= 5
    for r in rows:
        if r[1] is None:
            ax.text(0, y, r[0], fontsize=7.2, fontweight="bold", color=TITLE_COL, va="center", **FONT)
            y -= ROW_P
            continue
        for x, v in zip(cols, r):
            ax.text(x, y, str(v), fontsize=6.6, color=C_OUT if x < 74 else C_DIM, va="center", **FONT)
        ax.plot([0, 100], [y - ROW_P / 2, y - ROW_P / 2], color="#DDDDDD", lw=0.4)
        y -= ROW_P
    draw_notes(ax, [
        "CUT-LIST NOTES:",
        f"1. Cage section {fmt_tube(R, R, LT_AXLE_BEAM_T)} SHS stock. Square cuts ±0.5mm; posts full height, rails butt between "
        f"the posts, axle beams butt between the X rails; weld every junction all round (Sheet 8). 2×2 SHS total ≈ {shs_total / 1000:.1f} m.",
        f"2. Rivet-ring arc is measured on the heel (R{fmt_num(LT_HOUSING_RING_R)}); roll long and trim each segment to {LT_HOUSING_RING_ARC:.1f}° — "
        "the ring ends stop 5.5mm clear of the H-mullion flanges (Sheet 9).",
        "3. H-mullions, ties and L-clips: drill the M8 end bolts and the 1/8in rivet lines at assembly, matched to "
        f"the arc panels (rivet pitch {LT_HOUSING_RIVET_PITCH}mm nominal along each arc, Sheet 9).",
        "4. HDPE skins and the drum shell are cut from Sheets 2 and 3; the caps and stubs are machined to Sheet 6.",
    ], 0, 30, 3.0, fs=6.4, font=FONT, width=98, wrap=200, title_color=TITLE_COL)
    title_block(ax, f"SHEET 13 OF {LT_SHEETS}", drawing_title="REVOLVING LIGHT-TRAP",
                subtitle="CUT LIST — CAGE · AXLE BEAMS · RIVET RING · H-MULLIONS · CHANNELS · ANGLES",
                scale_note="TABLE · ALL DIMS IN mm",
                doc_id="TBS-001 · Revolving Light-Trap", height=0.045, scale=0.75)
    fig.savefig(os.path.join(DIAGRAMS_DIR, "lighttrap-sheet13.png"), dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("  → docs/assets/lighttrap-sheet13.png saved")

LT_SHEETS = 13                     # sheets in the light-trap set


def main():
    print("Generating TBS-001 Revolving Light-Trap blueprint sheets...")
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
    draw_sheet4()    # Sheet 4 — drum secure (shell → cap joint)
    draw_sheet5()       # Sheet 5 — bearing hub (assembly)
    draw_sheet6() # Sheet 6 — machined components (bearing seats + stub-shaft)
    draw_sheet7()          # Sheet 7 — seals & light-path
    draw_sheet8()          # Sheet 8 — support frame GA
    draw_sheet9()          # Sheet 9 — housing → frame attachment
    draw_sheet10()          # Sheet 10 — combined top-end assembly (inner + outer joints)
    draw_sheet11()          # Sheet 11 — pull-handle mount detail (to scale)
    draw_sheet12()          # Sheet 12 — seal details (enlarged from Sheet 7)
    draw_sheet13()          # Sheet 13 — cut list
    print("Done.")


if __name__ == "__main__":
    main()
