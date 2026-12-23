#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_corridor_water_panel.py — EXPLORATORY (pinhole-wall-mount branch).

The NEW corridor plumbing panel.  Starts from the deep-box IBC restraint/equipment frame
as it stood at the fork, but with ONLY the REAR (far-wall) panel — the left/waste-wall
panel is gone (the filters moved to the pinhole wall).  The four returned pumps
(P-01/P-03/P-04/P-05) + ACC-01 and the Stage-A tray-drain chain (SV-02 + DV-02) will mount
on the rear panel facing the operator (added next).  Reuses generate_sketchup_model helpers.

    TBS_SEND_INTO_BLANK=1 python3 src/models/generate_corridor_water_panel.py --send   # build into a blank doc (File>Save it yourself)
"""
import sys, os, argparse, math
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))
sys.path.insert(0, _HERE)
import generate_sketchup_model as ov
import generate_ibc_model as ib                 # owns ibc_stack() (Phase 1)
import tbs_draw as draw                          # shared drawing/material primitives
from tbs_constants import IBC_Z0_BOT, IBC_Z0_TOP, IBC_FRAME_TOP_Z
from tbs_constants import WS8_D, WS8_L, WS8_HEAD_D
from tbs_constants import ACC_D, ACC_BODY_H, ACC_CAP_H, ACC_CRADLE_W, HOSE_CLAMP_BAND_W, HOSE_CLAMP_BAND_T
from tbs_constants import SB_CLIP_SCREW_EDGE_MIN, PROC_TRAY_PICKUP_YD
from tbs_constants import CPANEL_ACC_Z0, CPANEL_PUMP_BASE_Z, PUMP_BODY_H, PUMP_CAP_H
from tbs_constants import CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR, CPANEL_Z0, CPANEL_FRAME_X, CPANEL_X, CPANEL_CHASE_PLIES, CPANEL_SHIRT_X, CPANEL_W, CPANEL_H, CPANEL_X1_BOARD_TOP_Z, CPANEL_TOP_CLEAR, CPANEL_SHIRT_Z0, CPANEL_SHIRT_Z1, CPANEL_PUMP_CX
from tbs_constants import IBC_BOX_DEPTH, ibc_endwall_ring_z
from tbs_constants import END_WALL_T, IBC_WH_HANGER_T, IBC_WH_BACKING_T, IBC_WH_BACKING_W, IBC_WH_CLEAT_LEN, IBC_ENDWALL_PLATED_YDS, IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_H, IBC_ENDWALL_PLATE_T, IBC_ENDWALL_BACKING_W, IBC_ENDWALL_BACKING_T, IBC_ENDWALL_BOLT_DZ, ibc_endwall_ring_x
from tbs_constants import IBC_LASH_RING_YDS, IBC_LASH_RING_BAR_Z, IBC_STRAP_W, IBC_STRAP_T, IBC_STRAP_PAIRS, ibc_strap_path, LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W
from tbs_constants import IBC_BC_CLEAT_T, IBC_BC_CLEAT_LEN, IBC_BC_SCREW_D, IBC_BC_SCREW_L, IBC_BC_SCREW_PITCH
from tbs_constants import IBC_FRONT_BAR_X, IBC_BAR_PACKER_T
from tbs_constants import IBC_FRONT_BAR_W, IBC_FOOT_BOLT_EDGE, BUSH_4596K437, WASTE_IBC_Y, BLUE_IBC_Y, IBC_FAR_Y, IBC_D, IBC_H_STK_1000, IBC_CAP_D, IBC_CAP_TOP_Z, IBC_BOTTLE_TOP_Z, IBC_CAGE_RAIL_W, IBC_H_1000, IBC_STACK_CAP_CLEAR, IBC_VALVE_Z, IBC_DOSE_HOLE_D, IBC_DOSE_PLUG_D_TOP, IBC_DOSE_PLUG_L, BV_SMC250, BV_367G78, DV_SMC639, CV_SMC685, SV_3525N13, FA_4880K81, NIP_9173K31, PVC40_OD, TEE40_1IN, TEE40_HALF, PVC40_EL90_G, PVC40_EL90_H, MA_4880K61, LG_R441008, COUPLING_HALF, PICKUP_STRAINER_GAP, PROC_TRAY_SHEET_T, LC_3225T27, WASHER_90295A218, LC_3225T251, LC_3225T34, C_PIPE_FITTING, PUMP_YD_SPAN, EXT_FILL_1_H, EXT_DRAIN_3_H, EXT_DRAIN_4_H, STEEL_ANGLE_LEG, STEEL_ANGLE_T, IBC_BAR_ZS, XPORT_BULK_FLANGE_D, XPORT_BULK_FLANGE_T, XPORT_BULK_L, XPORT_BULK_NUT_T, XPORT_ADAPTER_L, XPORT_ADAPTER_D, XPORT_NPT_ENGAGE, XPORT_CAP_D, XPORT_CAP_L, XPORT_BOX_T, XPORT_BOX_FLANGE, XPORT_BOX_CLR, XPORT_BOX_Z0, XPORT_BOX_Z1

# ── deep-box frame geometry (from the fork; one source) ──
S       = ov.IBC_FRAME_RHS               # 50.8×50.8 RHS (2×2×0.120in)
TOP_Z   = IBC_FRAME_TOP_Z                # 2280 — frame top (frame-bound: it does not follow the totes up their mats)
# Equipment-panel top — DROPPED to the underside of the Fan A exhaust baffle so the corridor is
# open across the fan window (Z1900-2100), letting air pass THROUGH the panel to Fan A.  Tied to
# the fan so it can't drift (was DV_Z+DVB=2191, a stale Phase-1 tie to the now-relocated DV-02).
PANEL_TOP_Z = CPANEL_SHIRT_Z1   # 1900 — pump-shirt top: clear under Fan A's baffle duct and the ceiling cable lanes
YD_NEAR, YD_FAR = CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR   # plumbing-corridor edges
FRONT_X = CPANEL_FRAME_X                 # 4673 — front uprights on the wall-bar line
DEPTH   = IBC_BOX_DEPTH                  # deep box (≈⅓ tote depth)
BACK_X  = CPANEL_X                        # 5123 (= FRONT_X + DEPTH) — the REAR panel plane (pumps mount here, face -X)
EQT     = ov.EQPANEL_T                    # 18mm ply

# Frame base + FRONT bottom Yd-rail X-center, hoisted to module scope so the 2D corridor
# section (generate_walkway_sections Sheet 4) draws the SAME rail box from one source.  The
# feet sit on the floor-anchor sub-plate + foot plate, so the base ring floats at FRAME_BASE_Z
# (not on the floor); the front rail is narrowed + flush with the front uprights' +X face.
FRAME_BASE_Z  = ov.FLOOR_PLATE_T + ov.IBC_FOOT_PLATE_T          # 20 — upright/rail base Z
FRONT_RAIL_CX = FRONT_X + S - ov.IBC_FRONT_RAIL_W / 2           # 4694.8 — narrowed front-rail center
# Ring rails butt between the 2in uprights, so the clear span is fractional; the CUT is whole mm and the
# sub-mm remainder closes in the end welds (centered — half each end).
RAIL_YD_L = math.floor((YD_FAR - S) - (YD_NEAR + S))            # 168 — Yd ring rail (clear 168.4)
RAIL_X_L  = math.floor(BACK_X - (FRONT_X + S))                  # 399 — X ring rail (clear 399.2)
RAIL_YD_Y0 = YD_NEAR + S + ((YD_FAR - S) - (YD_NEAR + S) - RAIL_YD_L) / 2
RAIL_X_X0  = FRONT_X + S + (BACK_X - (FRONT_X + S) - RAIL_X_L) / 2
C_BOLT  = "#3A3A42"
C_HANDLE = "#C0202A"                      # red diverter handle
C_STRAP = "#C08020"                       # tote transport strap (2in webbing)
C_SPOUT = "#3C3F44"                       # dark-gray Sch80 PVC sample spout

# ── Under-walkway pipe RIBBON (rev11) ────────────────────────────────────────
# The four corridor↔pinhole-wall lines (brown→P-02, blue filter return, brown sump
# pickup, blue→TAP-01) used to stack at different Z in the congested tray↔IBC gap
# (choked by the deep-box feet + the two cantilever arms).  They now run as a FLAT
# RIBBON — side-by-side in X, hugged to the tray's outer/right rim — in the dead space
# UNDER the right-walkway grate.  At the first cantilever (nearest the pinhole wall) each
# lane makes a staggered turn to a grate SLOT on the IBC edge, rises through it, and turns
# into the corridor.  ribbon_run() returns the traverse; callers add each line's end stubs.
RIBBON_Z       = ov.WALKWAY_H - ov.WALKWAY_GRATE_T - ov.PUMP_PIPE_OD / 2   # 104.5 — FLUSH: pipe crown at the
#   deck underside (Z115).  RAISED from the old Z98 so the corridor exit never has to dip toward the tray floor —
#   the whole over-tray run now clears the spray-carriage crown (Z66) by ~28mm the entire way to the corridor.
# 4 flat ribbon lanes, DERIVED to sit evenly in the clear channel BETWEEN the walkway long beams (inner
# outboard face .. outer inboard face). Was hardcoded [4556,4530,4504,4478] for the OLD wider channel;
# F1 shortened the right walkway (outer beam 4629→4574), narrowing the channel to ~143mm, so lanes 0/1
# clashed the moved beam — deriving keeps all 4 clear of BOTH beams for good (2026-08-18).
_LANE_R, _LANE_CLR = 10.5, 10                                   # OD21 ribbon radius / min gap from each beam face
_ch_out = ov.RWK_X_R - ov.RWK_BEARER_W - _LANE_CLR - _LANE_R    # outermost lane centre (off the outer-beam inboard face)
_ch_in  = ov.RWK_X_L + ov.RWK_BEARER_W + _LANE_CLR + _LANE_R    # innermost lane centre (off the inner-beam outboard face)
RIBBON_LANE_X  = [round(_ch_out - i * (_ch_out - _ch_in) / 3) for i in range(4)]   # ~[4503,4469,4434,4400], index-matched to RWK_RIBBON_NOTCH_YDS
RIBBON_YD_UP   = 1000                           # up-through-grate Yd — just BEFORE the first cantilever (Yd1046-1086)
RIBBON_YD_DOWN = 1110                           # down-through-grate Yd — just PAST the cantilever (Yd1086); = lane-0 crest far-end (RWK_RIBBON_NOTCH_YDS[0]) so the sump over-crest length matches pipe 1 (2026-07-24)
RIBBON_OVER_Z  = ov.WALKWAY_H + 12              # 142 — loop crest, just above the grate (130) / cantilever top (115) — kept low
RIBBON_SUP_YD  = [200, 450, 700, 950]           # welded cross-beam supports along the under-grate ribbon span
RIBBON_SUP_BAR = (25, 3)                        # cross-beam flat bar: width (Yd) × thickness
RIBBON_SUP_L   = 143                            # whole-mm cut, centered in the 143.4 gap between the long beams' inner faces
_rib_c         = (ov.RWK_X_L + ov.RWK_X_R) / 2   # (0.2mm each side, taken up by the W6 fillet)
RIBBON_SUP_X   = (_rib_c - RIBBON_SUP_L / 2, _rib_c + RIBBON_SUP_L / 2)
RIBBON_SUP_TOP_Z = round(RIBBON_Z - ov.PUMP_PIPE_OD / 2, 2)  # bar top = the flush ribbon lines' soffit: the pipes rest on it
# Corridor exit: the flush ribbon crosses the OUTER long beam (X4589-4629, Z80-115) through an OPEN-TOP NOTCH at
# each lane (the beam's grate-bearing web is kept; a shallow slot from the top clears the OD21 pipe at RIBBON_Z),
# stays flush PAST the tray edge, and only THEN drops down the tray-edge↔upright slot (clear of the carriage,
# which ends at X4599) into the corridor.  A flush under-beam crossing is impossible — the carriage crown (Z66)
# to beam soffit (Z80) gap is 14mm < the 21mm pipe — so the beam is notched rather than the pipe dipped.
RIBBON_BEAM_X  = (ov.RWK_X_R - 40, ov.RWK_X_R)  # 4589-4629 — outer long beam span (the notched member)
RIBBON_SLOT_X  = ov.PROC_TRAY_X_R + 12          # 4641 — drop lane in the tray-edge↔upright gap (X4629-4673,
#   clear Z16-150), PAST the carriage travel (X≤4599); each corridor exit drops here, never over the tray.
BLUE_TRUNK_HANDOFF_X = RIBBON_SLOT_X + 50        # 4691 — 50mm +X of the slot so the drop clears the X4 pickup (X4637); PAST the tray
BLUE_TRUNK_HANDOFF_Z = RIBBON_Z + 50            # the corridor trunk hands off 50mm above the ribbon; the ribbon run carries the elbow
#   edge (4629), like every other ribbon line (never over the open basin; was 4616, which dropped ~13mm
#   inside the tray footprint).  The drop is at the corridor Yd (GAP_CORR_Y), clear of the film-plane bottom
#   rail (low Yd).  ribbon_run(1) picks up here.
BLUE_TRUNK_LANE_X = RIBBON_LANE_X[0] - (ov.PUMP_PIPE_OD + 5)   # 4477 — nudged +X toward the brown P-02 lane (X4503), min OD21 + 5mm gap

def ribbon_run(i, corridor_pt, near_pt, up_yd=None, lane_x=None):
    """Waypoints for ribbon lane i (0..3), from the CORRIDOR connection (X in the corridor, past
    the tray edge) to the pinhole-wall (near-rim) connection.  On the corridor side the line stays
    FLUSH under the deck: it comes off its downstream pickup, jogs into the tray-edge↔upright drop
    slot (X4641, clear of the spray-carriage which ends at X4599), RISES to the flush ribbon Z, then
    crosses the OUTER long beam through an OPEN-TOP NOTCH into the lane (never dipping toward the
    tray).  It then LOOPS UP over the first cantilever (never through it — Rule 5), drops back into
    the under-grate ribbon channel, and runs −Yd to the near rim.  corridor_pt Yd must be past the
    cantilever end (>1086).  up_yd (default = corridor_pt Yd) sets where the loop-over rises."""
    lx, oz = (lane_x if lane_x is not None else RIBBON_LANE_X[i]), RIBBON_OVER_Z
    cy, cz = corridor_pt[1], corridor_pt[2]
    uc = up_yd if up_yd is not None else cy        # loop-over rise Yd on the corridor side
    ny = near_pt[1]                                 # this line's own near-end Yd
    if cz >= RIBBON_Z:
        # FLUSH entry: the line already rides at the ribbon Z, so it goes STRAIGHT −X through the
        # outer-beam OPEN-TOP NOTCH to the lane — no slot-and-dip.  The dip is only for a line coming
        # UP from a LOW pickup; forcing a flush line through it makes a +X-slot→−X-lane 180° reversal
        # (a zero-length elbow).  (Outer beam X4523-4574 is notched open above Z92 across Yd1097-1265;
        # the spray carriage ends at X4599, −X of this crossing — both clear at flush.)
        head = [corridor_pt]
    else:
        head = [corridor_pt,
                (RIBBON_SLOT_X, cy, cz),           # to the drop slot X, in the corridor PAST the tray edge (still at the pickup Z)
                (RIBBON_SLOT_X, cy, RIBBON_Z)]     # RISE up the slot to FLUSH under the deck (X>4599 → clear of the carriage)
    pts = head + [
           (lx, cy, RIBBON_Z),                     # −X through the OPEN-TOP NOTCH in the outer beam to the lane, at flush
           (lx, uc, RIBBON_Z),                     # −Yd (flush under the grate) to the loop-over rise Yd
           (lx, uc, oz),                           # UP to the over-crest height
           (lx, RIBBON_YD_UP, oz),                 # −Yd OVER the first cantilever to just before it
           (lx, RIBBON_YD_UP, RIBBON_Z),           # DOWN through the grate into the ribbon channel
           (lx, ny, RIBBON_Z),                     # −Yd along the ribbon (under the grate) to the near-end Yd
           (lx, ny, near_pt[2]),                   # to the near-end Z
           near_pt]                                # to this line's pinhole-wall connection
    out = [pts[0]]                                 # drop consecutive duplicates (near_pt may sit on the lane)
    for q in pts[1:]:
        if q != out[-1]:
            out.append(q)
    return out


def ribbon_supports():
    """Welded cross-beams butted between the two right-walkway long bearers' inner faces (W6),
    carrying the under-walkway pipe ribbon (the four lines rest on them; no clips — the grating above caps them).  Flat
    bars at intervals in Yd, their tops at the flush ribbon's pipe soffit."""
    p = []
    x0, x1 = RIBBON_SUP_X
    w, t = RIBBON_SUP_BAR
    for yd in RIBBON_SUP_YD:
        p.append(draw.ruby_box(f"Ribbon support cross-beam (welded {w}x{t} flat bar)",
                             x0, yd - w / 2, RIBBON_SUP_TOP_Z - t, x1 - x0, w, t, color=draw.C_STEEL))
    return "\n".join(p)


def _arm(nm, cx, cy, cz, axis, sd, body, L, r, color):
    """One port stub of a fitting — a cylinder from the body face outward along an axis."""
    if axis == "x":
        x0 = cx + body / 2 if sd > 0 else cx - body / 2 - L
        return draw.ruby_cylinder(nm, x0, cy, cz, r, L, color=color, axis="x")
    if axis == "y":
        y0 = cy + body / 2 if sd > 0 else cy - body / 2 - L
        return draw.ruby_cylinder(nm, cx, y0, cz, r, L, color=color, axis="y")
    z0 = cz + body / 2 if sd > 0 else cz - body / 2 - L
    return draw.ruby_cylinder(nm, cx, cy, z0, r, L, color=color, axis="z")


def diverter(name, cx, cy, cz, run="x", branch="z-", handle="y+", color=None):
    """3-way diverter = SMC Series 639 panel-mount ball valve (DV_SMC639) at its drawing size: a body block, round hubs
    out to the two side ports along `run` (both ways) and to the inlet port along `branch` (axis+sign), and a RED
    lever on a stem out along `handle` (axis+sign), lying along +run (open over that port).  A hidden quarter-turn
    sweep (lever toward the side away from the inlet) is the check volume for switching ports.  Pipes thread into
    the ports and end DV_REACH from the center."""
    color = color or draw.C_VALVE
    d = DV_SMC639
    ba, bs = branch[0], (+1 if "+" in branch else -1)
    ha, hs = handle[0], (+1 if "+" in handle else -1)
    c = (cx, cy, cz)
    ri, bi, hi = "xyz".index(run), "xyz".index(ba), "xyz".index(ha)

    def box(nm, lo_off, size):                 # box from per-axis (offset, size) relative to the center
        lo = [c[k] + lo_off.get(k, 0) for k in range(3)]
        return draw.ruby_box(nm, *lo, *[size[k] for k in range(3)], color=color if "handle" not in nm else C_HANDLE)
    b2, hr = d["BODY"] / 2, d["HUB_D"] / 2
    sz = [0, 0, 0]; sz[ri] = d["BODY"]; sz[bi] = d["BODY"]; sz[hi] = d["HUB_D"]
    p = [box(f"{name} body", {ri: -b2, bi: -b2, hi: -hr}, sz)]
    p.append(_arm(f"{name} run +", cx, cy, cz, run, +1, d["BODY"], d["RUN_L"] / 2 - b2, hr, color))
    p.append(_arm(f"{name} run -", cx, cy, cz, run, -1, d["BODY"], d["RUN_L"] / 2 - b2, hr, color))
    p.append(_arm(f"{name} branch", cx, cy, cz, ba, bs, d["BODY"], d["BR_L"] - b2, hr, color))
    s1 = d["H_TOP"] - d["HT"]
    p.append(_arm(f"{name} handle stem", cx, cy, cz, ha, hs, 2 * hr, s1 - hr, 6, C_HANDLE))
    hl = {hi: (s1 if hs > 0 else -d["H_TOP"]), ri: -d["HW"] / 2, bi: -d["HW"] / 2}
    hz = [0, 0, 0]; hz[hi] = d["HT"]; hz[ri] = d["REACH"] + d["HW"] / 2; hz[bi] = d["HW"]
    p.append(box(f"{name} handle lever", hl, hz))
    sw = dict(hl); sw[bi] = -d["REACH"] if bs > 0 else -d["HW"] / 2
    swz = list(hz); swz[bi] = d["REACH"] + d["HW"] / 2
    p.append(turn_arrow(name, c, hi, hs, d["H_TOP"] + 2, ri, bi, -bs, TURN_ARROW_R, double=True))
    p.append(box(f"{name} handle swing (switch)", sw, swz))
    p.append("  ents.grep(Sketchup::Group)[-1].hidden = true")
    return "\n".join(p)


def frame(part="all", brackets=True):
    """Deep 4-leg box (uprights + butt-jointed rings + feet) with REAR-panel brackets only.

    part="posts" emits the skeleton (uprights + bottom ring + feet + rear-panel brackets);
    part="rails" emits only the top ring. The construction model installs the posts BEFORE the
    IBC totes and the top ring AFTER — it would otherwise trap the totes and block the far column
    going in. part="all" (default) = both, byte-identical to the single-pass output (uprights,
    bottom ring, top ring, then feet/brackets)."""
    posts = part in ("all", "posts")
    rails = part in ("all", "rails")
    p = []
    ft = ov.IBC_FOOT_PLATE_T                               # foot-plate thickness
    pt = ov.FLOOR_PLATE_T                                  # floor-anchor sub-plate (strongback) thickness
    base = FRAME_BASE_Z                                    # upright base — feet SIT ON the sub-plate on the floor; the post is cut shorter by pt, TOP_Z fixed
    up_yds = (YD_NEAR, YD_FAR - S)
    box_xs = (FRONT_X, BACK_X)
    # The low front Yd-rail is NARROWED (IBC_FRONT_RAIL_W) and flush with the front uprights' +X face so it
    # runs BETWEEN the front foot's two bolts — their heads stay clear (no access holes).
    front_rail_cx = FRONT_RAIL_CX
    if posts:
        for ux in box_xs:                                  # 4 corner uprights
            for yd in up_yds:
                p.append(draw.ruby_box("Frame upright", ux, yd, base, S, S, TOP_Z - base, color=draw.C_STEEL))
    for rz in (base, TOP_Z - S):                           # bottom ring on the foot plate + top ring, rails BUTT between uprights
        if (posts if rz == base else rails):
            for ux in box_xs:
                # The FRONT bottom Yd-rail is LOW (IBC_FRONT_RAIL_H) + NARROW (IBC_FRONT_RAIL_W), flush with the
                # uprights' +X face so the front foot bolts straddle it with the heads clear (no access holes).  The corridor blue clears it
                # overhead: the supply trunk crosses at Z210 and only drops to the flush Z104.5 lane at X4641,
                # −X of the rail face — there is no low Z50 crossing.
                front_bot = rz == base and ux == FRONT_X
                rx, rw, rh = (front_rail_cx - ov.IBC_FRONT_RAIL_W / 2, ov.IBC_FRONT_RAIL_W, ov.IBC_FRONT_RAIL_H) if front_bot else (ux, S, S)
                p.append(draw.ruby_box("Frame rail (Yd)", rx, RAIL_YD_Y0, rz, rw, RAIL_YD_L, rh, color=draw.C_STEEL))
            for yd in up_yds:
                p.append(draw.ruby_box("Frame rail (X)", RAIL_X_X0, yd, rz, RAIL_X_L, S, S, color=draw.C_STEEL))
    if posts:
        # Floor feet: each upright stands on a foot plate that runs from its outer (tote-side) face INBOARD
        # only — its corridor-side tab carries the 2× M12 into the sub-plate's tapped bosses, so
        # neither plate reaches under a bottom-tote pallet.  The FRONT feet shift +X (IBC_FRONT_FOOT_DX) to
        # clear the processing-tray basin.  The sub-plate spans the corridor between the uprights' outer faces
        # and self-taps into the cross-members (FA1 — winged TEKs are a container-dependent fab detail, drawn
        # on the floor-anchor 2D sheet, not modeled here).
        fp, fd, bpc = ov.IBC_FOOT_PLATE, ov.IBC_FOOT_PLATE_D, ov.IBC_FOOT_BOLT_PCD / 2
        feet = []
        for ux in box_xs:
            cx = ux + S / 2 + (ov.IBC_FRONT_FOOT_DX if ux == FRONT_X else 0.0)
            for yd, sy in ((YD_NEAR, +1), (YD_FAR, -1)):
                y0 = yd if sy > 0 else yd - fd
                feet.append((cx - fp / 2, y0, yd + sy * (fd - IBC_FOOT_BOLT_EDGE)))
        sx0 = min(f[0] for f in feet)
        sx1 = max(f[0] for f in feet) + fp + 30
        p.append(draw.ruby_box("Floor-anchor sub-plate", sx0, YD_NEAR, 0, sx1 - sx0, YD_FAR - YD_NEAR, pt, color=draw.C_STEEL))
        for px0, y0, by in feet:
            p.append(draw.ruby_box("Foot plate", px0, y0, pt, fp, fd, ft, color=draw.C_STEEL))   # foot ON the sub-plate
            for dx in (-bpc, bpc):
                p.append(draw.ruby_bolt("Foot→plate bolt M12", px0 + fp / 2 + dx, by, pt, ft, radius=7, axis="z", color=C_BOLT, head="far", nut=None,
                                        spec="91280A716", washer_spec="91202A246", washers=(1, 0)))  # FA2 into the sub-plate's tapped hole, split lock under the head
        if brackets:
            p.append(rear_panel_brackets())
    return "\n".join(p)


def rear_panel_brackets():
    """REAR-panel mount brackets (on the back uprights, behind the panel). Part of frame() by default;
    a model that ghosts the frame builds these separately (frame(brackets=False)) so they stay solid."""
    p = []
    # REAR-panel mount brackets (on the back uprights, behind the panel): ONE piece of 1×1×3/16 angle
    # (the walkway bearer stock) — the upstand behind the ply and the leg running toward the sealed end, flat
    # on the upright's inboard face (all of it on steel, welded RP2).  Each sits at a shirt spacer block's
    # height: RP1 screws the upstand to the rear panel; RP3, from the corridor, runs shirt → block → rear panel.
    bw, L, T = 60, STEEL_ANGLE_LEG, STEEL_ANGLE_T     # bracket height (Z) · leg · thickness
    xc = BACK_X + EQT                                  # inner corner X — upstand directly behind the ply
    for py, sy, zs in ((YD_NEAR + S, +1, SHIRT_CLEAT_Z), (YD_FAR - S, -1, SHIRT_CLEAT_Z_FAR)):
        for bz in (z + SHIRT_CLEAT_H / 2 for z in zs):
            prof = [(xc, py), (xc + L, py), (xc + L, py + sy * T), (xc + T, py + sy * T),
                    (xc + T, py + sy * L), (xc, py + sy * L)]
            p.append(draw.ruby_prism("Rear-panel bracket (1×1×3/16 angle)", prof, bz - bw / 2, bw, color=draw.C_STEEL))
    return "\n".join(p)


def tote_restraint():
    """Front retaining bars (trap the direct-stacked totes against the side/end walls) + the
    exterior wall anchor plates — ported from the old single-portal ibc_rack (dropped when the
    deep box was forked; ibc_rack now lives only in the archived right-cantilever study).
    Lives with the IBC stack, not the pump frame."""
    p = []
    front_x = IBC_FRONT_BAR_X              # bar front face, IBC_FRONT_BAR_PROUD forward of the front-upright face
    bar_d = ov.IBC_FRONT_BAR_D             # 2 × 1 × 0.120in RHS, 1in deep in -X; back face 0.95mm off the tote
    pk_t = IBC_BAR_PACKER_T                # 1/4in packer: corridor-end cleat front plate → upright face
    bar_h = IBC_FRONT_BAR_W                # its 2in vertical web
    lt = IBC_BC_CLEAT_T                 # 5/16in L-cleat plate (leg + front plate)
    scr_l, scr_r = IBC_BC_SCREW_L, IBC_BC_SCREW_D / 2

    def front_plate_screws(tag, yc, bz):
        # self-drillers through the front plate into the bar's front wall only — head on the walkway (−X) side
        return [draw.ruby_bolt(f"BC self-drilling screw #12-14x3/4 ({tag})", front_x - lt, yc + dy, bz + bar_h / 2, scr_l,
                               radius=scr_r, axis="x", color=C_BOLT, head="base", nut=None, spec="90822A580")
                for dy in (-IBC_BC_SCREW_PITCH / 2, IBC_BC_SCREW_PITCH / 2)]
    # TWO bars per tote face (upper + lower), both in the slot → share the forward thrust (49 CFR 393.102
    # loaded case: 1/tier fails SF 0.75, 2/tier gives SF 1.49 bar-alone / 3.97 with the friction mat).
    bar_zs = IBC_BAR_ZS                    # bottom tier pair + top tier pair; each bar has its
    #   OWN hanger, so the pair is spread ~450mm to give each hanger's straddling bolts wrench clearance
    hp_t = IBC_WH_HANGER_T                 # wall-hanger back-plate thickness (Yd) — bars butt it, not the wall
    # Bars BUTT the corridor uprights (corridor end) AND the wall-hanger back plates (wall end) — each bar
    # ends at its mating face, not overlapping through, so both the cleated + hung joints read as joined.
    for i, (y0, y1) in enumerate(((hp_t, YD_NEAR), (YD_FAR, ov.C_WID - hp_t))):
        cor_yd = y1 if i == 0 else y0          # the bar's CORRIDOR (upright) end
        wdir = -1 if i == 0 else 1             # toward-wall direction the cleat leg extends UNDER the bar
        for bz in bar_zs:
            p.append(draw.ruby_box("Front Retaining Bar", front_x, y0, bz, bar_d, y1 - y0, bar_h, color=draw.C_STEEL))
            # BC-C/W3 corridor-end connection (Detail B): an L-cleat — a horizontal leg the bar sits on + a FRONT
            # PLATE on the bar's −X face that runs on past the bar end across the upright's whole front face, where
            # it is fillet-welded along its top + bottom edges (W3). The bar drops into the L; 2 self-drillers fix
            # the front plate to the bar's front wall (they secure the bar — the forward thrust bears on the plate).
            llen = IBC_BC_CLEAT_LEN                                                   # leg reach along the bar (Yd)
            leg_y0 = cor_yd - llen if wdir < 0 else cor_yd
            fp_y0 = leg_y0 if wdir < 0 else cor_yd - S                           # front plate: L length + the upright width
            p.append(draw.ruby_box("Bar cleat leg (BC-C)", front_x, leg_y0, bz - lt, bar_d, llen, lt, color=draw.C_STEEL))          # horizontal leg UNDER the bar
            p.append(draw.ruby_box("Bar cleat front plate (BC-C/W3)", front_x - lt, fp_y0, bz - lt, lt, llen + S, bar_h + lt, color=draw.C_STEEL))  # on the bar FRONT (−X) face, over the packer on the upright, welded to the upright
            pk_y0 = cor_yd if wdir < 0 else cor_yd - S                                # the packer fills the upright-width part of the front plate
            p.append(draw.ruby_box("Bar cleat packer (BC-C, 1/4in)", front_x, pk_y0, bz - lt, pk_t, S, bar_h + lt, color=draw.C_STEEL))
            p += front_plate_screws("BC-C", cor_yd + wdir * llen / 2, bz)
    # D-ring lashing holders — the 4 strap front ends, on the top tier's lower bar (the bottom tier carries no strap).
    # Yd positions clear of the corridor-end cleat legs (near leg 956–1046, far leg 1316–1406) so the
    # D-ring holders don't intersect them; the inner pair also sets where its strap crosses the top (IBC_LASH_RING_YD_IN).
    for ydh in IBC_LASH_RING_YDS:
        p.append(draw.ruby_cylinder("D-Ring Holder", front_x - 6, ydh, IBC_LASH_RING_BAR_Z + bar_h / 2, 16, 10,
                                  color=draw.C_STEEL, axis="x"))
    # Wall joist hangers — ONE identical 2-bolt hanger per bar (symmetric pair, fab-identical), each
    # through-bolted (2× M12×75) to its own exterior backing plate. 8 hangers × 2 bolts = 16 wall
    # penetrations (same as the old 4 hangers × 4 bolts); each bar-end carries only ¼ of the tote
    # thrust (~1.8 kN loaded) so a 2-bolt hanger runs SF ~9 (ibc_frame_load.py). The bolt is drawn at its
    # catalog size (M12×75, FASTENERS), head outside on its washer stack.
    # Backing plate is TALL (rotated 90°): the 2 through-bolts stack VERTICALLY, one ≥50mm BELOW the seat
    # and one ≥50mm ABOVE the bar, so there is wrench clearance to tighten them (the natural joist-hanger
    # pattern). The pocket back-plate + exterior backing plate both grow to span the bolt pair.
    ext_pt, ext_pw = IBC_WH_BACKING_T, IBC_WH_BACKING_W  # backing plate: 5/16 × 2-1/2in flat bar, cut to length
    for wall_yd, din in ((0, 1), (ov.C_WID, -1)):
        for bz in bar_zs:                  # 8 identical hangers — one per bar
            ht, dep = hp_t, hp_t + IBC_WH_CLEAT_LEN   # inside-plate thickness · L-cleat seat end, from the wall face
            bolt_lo = bz - 61             # bottom bolt: 50mm clear GAP below the seat (seat = bz-4..bz)
            bolt_hi = bz + bar_h + 58      # top bolt: ≥50mm clear GAP above the bar top (bz + bar_h) → 169 pitch, 60×205 plates
            plate_z0 = bolt_lo - 18        # plate spans both bolts + 18mm edge margin each end
            ext_ph = (bolt_hi + 18) - plate_z0
            p_y = wall_yd if din > 0 else wall_yd - ht
            s_y = wall_yd + ht if din > 0 else wall_yd - dep   # the L starts at the inside plate's face (welded W5), not the wall
            pocket_w = 60                  # back-plate + seat both 60mm wide — REUSE the exterior backing stock (2026-08-15; was S+16/S+8)
            # Clamp assembly sits on the INSIDE (corridor) side of the bar — its back edge flush with the bar
            # back (= tote front), NOT projecting into the tote (was front_x−8 → +52, 32mm into the tote).
            hx0 = front_x + bar_d - pocket_w                  # inside plate / backing-plate X start
            p.append(draw.ruby_box("Wall Hanger Plate", hx0, p_y, plate_z0, pocket_w, ht, ext_ph, color=draw.C_STEEL))
            # The wall-end L-cleat (welded to the inside plate, W5): a horizontal leg the bar sits on + a front
            # plate on the bar FRONT, screwed to the bar's front wall as at the post end.
            p.append(draw.ruby_box("Wall Hanger L-leg (BC-W)", front_x, s_y, bz - lt, bar_d, dep - ht, lt, color=draw.C_STEEL))          # horizontal leg (bar sits on it)
            p.append(draw.ruby_box("Wall Hanger L-front plate (BC-W/W)", front_x - lt, s_y, bz - lt, lt, dep - ht, bar_h + lt, color=draw.C_STEEL))  # front plate on the bar FRONT
            p += front_plate_screws("BC-W", s_y + (dep - ht) / 2, bz)
            ecx = hx0 + pocket_w / 2
            plate_y = (-ov.WALL_T - ext_pt) if din > 0 else (ov.C_WID + ov.WALL_T)
            bolt_y0 = (-ov.WALL_T - ext_pt) if din > 0 else (wall_yd - ht)   # the joint's low-Yd face: outside (near) / hanger plate (far)
            grip = ext_pt + ov.WALL_T + ht                                    # backing plate + wall + hanger plate
            p.append(draw.ruby_box("IBC Wall Backing Plate (ext)",
                                 ecx - ext_pw / 2, plate_y, plate_z0, ext_pw, ext_pt, ext_ph, color=draw.C_STEEL))
            for bolt_z in (bolt_lo, bolt_hi):   # 2 through-bolts, ≥50mm clear of the bar + seat
                p.append(draw.ruby_bolt("IBC Wall Through-Bolt M12", ecx, bolt_y0, bolt_z, grip, radius=7,
                                      axis="y", color=C_BOLT, head="base" if din > 0 else "far", nut="far" if din > 0 else "base",
                                      spec="91280A734", washers=(3, 1), **draw.M12_NUT_KIT))  # head outside (1 + 2 shim washers), nut inside
    p += tote_straps()
    return "\n".join(p)


def endwall_dring(yd):
    """Weld-on D-ring (McMaster 3028T31) on the sealed end wall beside a stack's back corner: clip vertical in the gap,
    ring pulled out −X along the gap by its strap (it swings in plan about the vertical straight leg). Where plated
    (IBC_ENDWALL_PLATED_YDS — all four) the clip is welded to an inside plate through-bolted (2× M12, heads outside,
    nuts inside) to an exterior backing plate across the end wall — the wall-hanger joint. The corridor pair sits low,
    under the X-port box (ibc_endwall_ring_z)."""
    bh, bl, bw = LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W
    z, xm = ibc_endwall_ring_z(yd), ibc_endwall_ring_x(yd)
    x_leg = xm - bh / 2
    p = [draw.ruby_box("End-wall D-ring 3028T31 clip", xm - bh, yd - bw / 2, z - bl / 2, bh, bw, bl, color=draw.C_STEEL),
         draw.ruby_d_ring_3028t31("End-wall D-ring 3028T31", lambda u, v: (x_leg - v, yd, z + u))]
    if yd in IBC_ENDWALL_PLATED_YDS:
        pw, ph = IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_H
        p.append(draw.ruby_box("End-wall D-ring inside plate", xm, yd - pw / 2, z - ph / 2, IBC_ENDWALL_PLATE_T, pw, ph,
                               color=draw.C_STEEL))
        ew, et = IBC_ENDWALL_BACKING_W, IBC_ENDWALL_BACKING_T
        ey0 = min(max(yd - ew / 2, 0), ov.C_WID - ew)                  # kept on the end wall, clear of the corner
        xo = ov.C_LEN + END_WALL_T
        p.append(draw.ruby_box("End-wall D-ring backing plate (ext)", xo, ey0, z - ph / 2, et, ew, ph, color=draw.C_STEEL))
        for bz in (z - IBC_ENDWALL_BOLT_DZ, z + IBC_ENDWALL_BOLT_DZ):
            p.append(draw.ruby_bolt("End-wall D-ring through-bolt M12", xm, yd, bz, IBC_ENDWALL_PLATE_T + END_WALL_T + et,
                                    radius=6, axis="x", color=C_BOLT, head="far", nut="base",
                                    spec="91280A739", washers=(3, 1), **draw.M12_NUT_KIT))   # nut inside, head outside (1 + 2 shim washers)
    return p


def tote_straps():
    """The 4 transport straps (2 per stack) + their end-wall D-rings, on the shared ibc_strap_path(). Each strap is drawn
    as a flat 2in band, one quad per run, lying on the face it crosses (front face, cage top, stack side)."""
    p = []
    w, t = IBC_STRAP_W, IBC_STRAP_T
    for i, (fyd, ryd) in enumerate(IBC_STRAP_PAIRS):
        p += endwall_dring(ryd)
        pts = ibc_strap_path(fyd, ryd)
        out_s = 1 if ryd > pts[3][1] else -1
        normals = [(-1, 0, 0), (-1, 0, 0), (0, 0, 1)] + [(0, out_s, 0)] * (len(pts) - 4)
        for j, (a, b, n) in enumerate(zip(pts, pts[1:], normals)):
            d = [b[k] - a[k] for k in range(3)]
            c = (n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0])
            cl = math.sqrt(sum(v * v for v in c))
            h = [v / cl * w / 2 for v in c]
            a0, a1 = tuple(a[k] - h[k] for k in range(3)), tuple(a[k] + h[k] for k in range(3))
            b0, b1 = tuple(b[k] - h[k] for k in range(3)), tuple(b[k] + h[k] for k in range(3))
            nm = f"IBC tote strap {i + 1} run {j + 1}"
            p.append(draw.ruby_tri(f"{nm}a", a0, a1, b1, t, color=C_STRAP))
            p.append(draw.ruby_tri(f"{nm}b", a0, b1, b0, t, color=C_STRAP))
    return p


# Cut-defining Z/X bounds of the ply shirt + drain-riser spine — named so the Plywood Cut Sheets
# generator derives the same piece sizes (single source; it can't drift from this model).
SHIRT_Z0    = CPANEL_SHIRT_Z0    # 325 — pump-shirt bottom Z (raised to clear the brown P-05 inlet elbow at z298-318)
SPINE_Z0    = EXT_DRAIN_3_H - 40   # UPPER drain-riser spine bottom Z: cut just under the X3 clip — it carries only the far-face
                                   # X3 / X4 clips + the X1 run on its top edge (the risers moved to the lower spine on the near side)
LOW_SPINE_Z = (280, 1600)          # LOWER drain-riser spine Z: bottom over the low waste merge tee (top Z267); top under the IBC-4
                                   # draw riser's turn into the panel (X4_WRAP_Z)
X1_TEE_Z = EXT_FILL_1_H                                     # X1 fill run Z — clipped flush to the upper spine's far face with the X3 / X4 lines (X1_TEE_Y below); passes under Fan A
SPINE_Z1    = X1_TEE_Z + ov.PUMP_PIPE_OD / 2 + 5   # drain-riser spine top: just over the X1 fill run clipped to its near face; kept under Fan A's duct
SPINE_X0    = BACK_X + EQT   # drain-riser spine near X: tees off the rear panel's BACK face (+X), not through the panel
SPINE_X_END = 5745   # drain-riser spine far X — reaches toward the sealed end wall so the two end-wall port runs (P-05→X3, P-03→X4) get a ply clip surface; stops short of the X-port bulkheads' inner ends (XPORT_IN_X)



def spine_profile():
    """Spine outline in the X-Z plane: a rectangle whose top edge carries the X1 fill run, NOTCHED for the
    in-line X1 check valve (fatter than the pipe).  Notch size follows check_valve()."""
    zt, clr = SPINE_Z1, 2
    vl, vr = CV_SMC685["L"], CV_SMC685["D"] / 2
    vx0, vx1, vz = X1_CV_X - vl / 2 - clr, X1_CV_X + vl / 2 + clr, X1_TEE_Z - vr - clr
    return [(SPINE_X0, SPINE_Z0), (SPINE_X_END, SPINE_Z0), (SPINE_X_END, zt),
            (vx1, zt), (vx1, vz), (vx0, vz), (vx0, zt),
            (X1_TAB_X1, zt), (X1_TAB_X1, X1_TAB_Z1), (SPINE_X0, X1_TAB_Z1)]

def rear_panel(part="all"):
    """The 18mm exterior-ply REAR panel (recessed into the back-wall opening, flush with the back
    posts' −X inside face) PLUS the 18mm ply 'shirt' the pumps/ACC screw to — a backing hard
    behind the bodies (deepest = the ACC), tied back to the rear-frame ring across the chase.
    The pumps screw to it through the 4 Ø5 holes in their built-in rubber feet; only short port→riser connectors penetrate it.
    part="boards" / "clips" split the ply from the spine P-clips (the construction model fits the clips with their pipes)."""
    boards, clips = part in ("all", "boards"), part in ("all", "clips")
    pz0 = CPANEL_Z0                              # board bottom ON the back bottom frame rail; board cut to YW_CUT × PH_CUT (shrinks into the opening)
    # DRILLED clearance holes — the "round holes" already called out where the port→riser connectors and
    # the Cct-C branches penetrate the ply (a void, not a part), so each reads as passing THROUGH a hole
    # rather than fused into the slab (check_interference.py --pipes).  Centers = (Yd, Z) mirror the pipe
    # waypoints; radius is generous (RP+3 pipe / 7 cable) so a small routing shift stays in the hole —
    # --pipes remains the drift tripwire.  Both X-thin panels cut along X; the spine (Yd-thin) along Y.
    p = [draw.ruby_box("Rear panel (18mm exterior ply)", BACK_X, YD_NEAR + S, pz0,
                     EQT, YW_CUT, PH_CUT, color=draw.C_PLY, holes=REAR_HOLES, hole_axis="x")]
    # 18mm ply pump-mount shirt: front face hard behind the ACC body (the deepest, back ≈ PXC+ACC_R),
    # spanning the pump-column height; sits in the chase between the bodies and the rear frame.
    p.append(draw.ruby_box("Pump-mount ply shirt (18mm)", SHIRT_X, YD_NEAR + S, SHIRT_Z0,   # SHIRT_X: module constant
                         EQT, YW_CUT, PANEL_TOP_Z - SHIRT_Z0, color=draw.C_PLY, holes=SHIRT_HOLES, hole_axis="x"))   # top dropped 2191->1900 for the Fan A window (DV-02 is on the skid, Phase 2);
    #   bottom SHORTENED to 325 (was 275) to clear the brown P-05 inlet elbow now RAISED to z298-318; still backs the pumps
    # Spacer/cleat blocks tying the shirt BACK to the rear panel (and thus the frame) across the
    # 36mm chase (filled by a 2-ply block: the rear panel and the shirt both screw into it) — placed at the two Yd edges in the clear Z windows BETWEEN the horizontal X3/X4
    # port runs that cross the chase (those sit at z≈1500 / 1820 / 1900).
    blk_x0 = SHIRT_X + EQT                                  # shirt back face; the plies fill to the rear-panel front face
    for byd, zs in ((YD_NEAR + S, SHIRT_CLEAT_Z), (YD_FAR - S - SHIRT_CLEAT_W, SHIRT_CLEAT_Z_FAR)):   # near + far edges, SHIRT_CLEAT_W wide
        for bz in zs:
            for k in range(SHIRT_CLEAT_PLIES):
                p.append(draw.ruby_box(f"Shirt-to-panel spacer block (ply {k + 1})", blk_x0 + k * EQT, byd, bz, EQT,
                                       SHIRT_CLEAT_W, SHIRT_CLEAT_H, color=draw.C_PLY))
    # Drain-riser backing SPINE — an 18mm ply fin teeing PERPENDICULAR off the rear panel into the
    # rear corridor (matches the documented exterior-ply spine), spanning the two tall back-of-panel
    # risers (X4 waste at x≈5200, blue recycle at x≈5440) so they P-clip to it; tied to the frame
    # top/bottom rings.  Placed at Yd1183 (between the two risers) — clear of the merge (Yd1116) and
    # the X1 cross (x>5470).
    p.append(draw.ruby_prism("Drain-riser upper spine (18mm ply)", spine_profile(), SPINE_FACE_NEAR, EQT,
                             color=draw.C_PLY, axis="y"))   # −Yd face at 1206 = the grey
    #   X4-waste riser's far edge, so it CLAMPS to the face; bottom at 280 (clears the low waste pickup
    #   z247-268).  Top at SPINE_Z1, under the X1 fill run, which passes under Fan A (the spine stays clear of the fan's duct).
    # (The X3 brown-pipe support shelf was removed — the P-05→X3 discharge now runs behind the panel on
    #  the Yd1245 lane, no longer crossing the rear corridor above the merge, so it needs no shelf.)
    if not boards:
        p = []
    p.append(lower_spine(part))
    # FAR (+Yd) side of the spine — the grey/brown X-port lines run along it toward the end wall:
    # P-05→X3 (brown, Z1502) and P-03→X4 (waste, at the X4 port height), both on the COL_R lane. Clamps to the +Yd face.
    spine_far_face = SPINE_FACE_NEAR + EQT
    for px, pyd, pz in ((5250, COL_R, 1502), (5450, COL_R, 1502), (5650, COL_R, 1502), (5730, COL_R, 1502),  # P-05 → X3 (brown), straight to the wall under X4
                        (5250, COL_R, EXT_DRAIN_4_H), (5450, COL_R, EXT_DRAIN_4_H), (5650, COL_R, EXT_DRAIN_4_H), (5730, COL_R, EXT_DRAIN_4_H)) if clips else ():  # P-03 → X4 (grey)
        p.append(clip_on_block("Spine far-side P-clip", px, pz, spine_far_face, pyd, False, flush_ok=SPINE_FAR_FLUSH_OK))
    return "\n".join(p)


# ── corridor-panel equipment placement (equipment hangs −X off the rear panel) ──
FACE_X = BACK_X                          # 5123 — rear-panel plane; equipment hangs −X toward the mouth
COL_L  = YD_NEAR + 63                    # 1109 — left (Brown-side) pump column
COL_R  = 1241                            # far-face X-port lane (P-05→X3 Brown + P-03→X4 waste) = PORT_TURN_YD_OUT − 2 elbows, so the
#   port-turn → lane jog gets two full elbow tangents; 6.5mm block off the spine +Yd face (deferred: <18mm, spine review)
# X1/X3/X4 recess box (mild steel, welded into the sealed end wall): the ports sit on its back plate, the bulkhead flange,
# camlock adapter and dust cap inside it, so nothing projects past the wall's outer skin (inside the ISO envelope).
XPORT_CAP_BEYOND = 24                   # dust cap past the adapter's cam end: lanyard lug (2-25/32 − 2-7/32in) + its end wall
XPORT_STACK = XPORT_BULK_FLANGE_T + XPORT_ADAPTER_L - XPORT_NPT_ENGAGE + XPORT_CAP_BEYOND   # back plate → cap end
XPORT_BACK_X = ov.C_LEN + END_WALL_T - XPORT_STACK - 5          # back plate OUTER face: the cap ends 5mm inside the wall skin
XPORT_IN_X = XPORT_BACK_X - (XPORT_BULK_L - XPORT_BULK_FLANGE_T)  # bulkhead's inner (FNPT) end — the 1/2in line lands here via the reducing bushing
XPORT_ADAPTER_X1 = XPORT_BACK_X + XPORT_BULK_FLANGE_T + XPORT_ADAPTER_L - XPORT_NPT_ENGAGE
XPORT_CAP_X = XPORT_ADAPTER_X1 - (XPORT_CAP_L - XPORT_CAP_BEYOND) / 2 + XPORT_CAP_BEYOND / 2   # cap mid-X (label tip)
XPORT_BOX_Y1 = COL_R + XPORT_CAP_D / 2 + XPORT_BOX_CLR          # inner far side: cap edge + clearance (the far tote cage is at Yd1316)
XPORT_BOX_Y0 = XPORT_BOX_Y1 - 150                               # 150 inner width — hand room on the near side for the hose coupler
assert SPINE_X_END < XPORT_IN_X - 5, "upper spine end runs into the X-port bulkheads"
CTR_Y  = (YD_NEAR + YD_FAR) / 2          # 1181 — corridor center
RP     = ov.PUMP_PIPE_OD / 2            # 1/2" pipe radius
EL_H   = PVC40_EL90_G["1/2"]             # 1/2" elbow: center to socket bottom
TEE_BR, TEE_CR = RP + 5, RP + 9   # tee(): body radius, socket-cuff radius, branch reach
# CLIP STANDOFF RULE: every pipe P-clip sits on a ply-offcut block and the pipe's surface stands at
# least CLIP_SHIM (one 18mm ply thickness) off its backing face, so in-line fittings / check valves /
# couplings clear the face.  `clip_on_block()` draws block + strap; lanes below are set from it.
CLIP_SHIM = EQT
SPINE_FACE_NEAR = 1206                   # drain-riser spine −Yd face
SPINE_RISER_YD  = SPINE_FACE_NEAR - CLIP_SHIM - RP   # 1177.5 — the three waste risers + the IBC-4 merge
X4_OUT_Z     = IBC_Z0_BOT + IBC_VALVE_Z   # bottom-tier outlet CL (outlets capped; the Blue trunk clip still sits clear of it)
X4_WRAP_Z       = 1640   # IBC-4 draw riser turns off the spine here (BV-15's lever has hand room under the P-03 cable clips above), −X through panel + shirt in the pump gap (z1520–1740), below BV-07
CDK    = "#3A3A42"                       # dark fittings / motor cans
DVB    = DV_SMC639["BODY"]               # diverter body block (SMC 639)
DV_REACH = 33                            # pipe end from the diverter center: 9mm into the side ports, 17mm into the inlet
C_CHECK = "#8A2BE2"                      # PURPLE — one-way / check valves (vs YELLOW diverters)
# UPRIGHT pump (filter-style): a vertical body + cap with BOTH ports out the TOP, exiting along
# ±X (face dir), offset ±26 in Yd (OUT +Yd, IN −Yd).  All pumps (incl. the wall P-02) conform.
PVB_R, PVB_H, PCAP_H = 50, PUMP_BODY_H, PUMP_CAP_H   # vertical body radius / height, head/cap height
PORT_REACH = PUMP_YD_SPAN / 2            # 63.5 — center → port tip (Shurflo 2088-554-144: 5.00in/127mm across the
                                         #   1/2in-14 NPSM male ports) → a 13.5mm port stub off the Ø100 body
PORT_ADAPTER_L = 16.5                    # 1/2in FNPT×slip adapter threaded onto each port; the turn elbow seats on it
PXC     = CPANEL_PUMP_CX                  # 5003 — pump body center X (upright, in front of the panel)
BV_FWD_X = 4770                           # BV-02/BV-07 forward-loop riser X — pulled toward the walkway edge (near the front post inner face 4704.8) for operator reach (#29)
Z_ACC0  = 1780                            # ACC-01 BOTTOM — raised clear of the pipe runs below it
# Bottom-tier cap inflow: in through the cage mesh midway between the bottle top and the cage top rail, then up into
# the open underside of the upper pallet and down into the cap port (IBC_STACK_CAP_CLEAR over the cap).
STACK_IN_Z = IBC_Z0_BOT + (IBC_BOTTLE_TOP_Z + IBC_H_1000 - IBC_CAGE_RAIL_W) / 2   # bottom tote: midway bottle top → cage rail
CAP_HI_Z   = IBC_Z0_BOT + IBC_CAP_TOP_Z + IBC_STACK_CAP_CLEAR - RP - 4            # bottom tote: over its cap, under the upper pallet deck
IBC4_DRAW_X = 5192          # IBC-4 draw lane: between the rear frame upright (X≤5174) + the Cct C drops (X5168) and the cap rim (X5217), −X of the waste inflow (X5293+) so the two never cross;
#   the line leaves the cap −X, drops to STACK_IN_Z, runs −Yd through the spine and rises up its −Yd face
BV15_X = 4900               # BV-15 on the IBC-4 draw's Z1700 run toward the mouth, +X of the drain-pump switch boxes (X4810–4860)
WASTE_ENTRY_Z = STACK_IN_Z   # IBC-4 inflow corridor crossing (the spine hole follows it)
                                     #   top (z1148); the merge Z (1230) is in the IBC-2 pallet band above it
IBC4_DRAW_YD = SPINE_RISER_YD - 25    # IBC-4 draw riser + the single waste riser: one lane, clipped flush to the lower spine
DV01_WASTE_YD = IBC4_DRAW_YD          # DV-01 waste lane across the corridor — 25mm −Yd of the riser plane (the mouth spine's
                                     # near face); the merge tee and the single waste riser sit ON it, so DV-01 needs no turn.
                                     # The ACC-01 Blue outlet shares this lane (GAP_CORR_Y) so both clip to the mouth spine.
MOUTH_WASTE_Z = 235    # DV-01 port Z = the DV-01 waste crossing (pinhole kit DV01_CZ reads this)
MERGE4 = (ov.IBC_COL_X + 750, DV01_WASTE_YD, MOUTH_WASTE_Z)   # (5443,1152,235) LOW waste merge tee ON the DV-01 lane (run along Z,
                       # branch −X): DV-01 waste runs straight into the branch, DV-02 waste rises into the bottom; ONE riser climbs to IBC-4
MERGE_CV_DX = 90       # CV-2 sits on the DV-01 leg this far −X of the merge tee; CV-3 on DV-02's short rise under it (MERGE_CV3_Z) —
                       # each leg is one-way into the tee, so one leg can't back-feed the other and the IBC-4 riser
                       # can't drain back through DV-01 (SMC 685 spring poppet: any orientation — eng-specs/PVDFCHK685-8F8F-B_0_33LB.pdf)
MOUTH_BLUE_Z  = 200    # ACC-01 Blue outlet crossing — 35mm under the waste crossing, same Yd lane
MERGE_CV3_Z = MERGE4[2] - TEE40_HALF["HALF"] - CV_SMC685["L"] / 2 - 4   # CV-3 center on DV-02's rise, just under the tee's bottom socket
WASTE_PANEL_Z = RIBBON_Z   # DV-02 waste leg runs STRAIGHT at the flush ribbon Z from the walkway crossing through
                           # the rear panel (over the frame's rear ring-rail) — the pipe (pinhole kit) AND its
                           # rear-panel clearance hole read this one value.
MOUTH_RECYCLE_Z = 160  # P-02→ACC-02 crossing of the corridor mouth: over the DV-02 waste run, through the mouth spine
                                          # shared IBC-4 waste merge — now SURFACE-MOUNTED on the drain-riser
                                          # spine (Yd1195 ≈ spine −Yd face 1206 − pipe radius), so the DV-01
                                          # riser + DV-02 drop both clamp to the spine and only the tote-entry
                                          # stub leaves it.  DV-01 (wall) + DV-02 join here → one entry.
GAPX  = ov.PROC_TRAY_X_R + 12             # 4641 — in the gap between the tray right edge (4629) and the
                                          # frame upright (4673): the ONLY place to cross between the
                                          # outside-rim strip (Yd<80) and the corridor (Rule 5a, around the
                                          # tray).  Cross HORIZONTALLY here at a z clear of the FP rail (z510).
TRAY_STRIP_Y = 60                         # outside the tray near rim (Yd80): the around-the-rim run lane
GAP_CORR_Y = DV01_WASTE_YD                # corridor-side Blue approach Yd — the DV-01 waste lane, so the two mouth crossings
                                          #   (Blue Z200, waste Z235) clip to ONE spine board
# Mouth spine: ONE 18mm ply board on edge along the corridor (+X), standing on the floor-anchor sub-plate behind
# the two mouth crossings (clipped flush to its −Yd face); far end cleated to the rear panel's −X face.  The
# P-02→ACC-02 crossing passes through a drilled hole in it; the DV-02 waste run passes just +Yd of its plane.
MOUTH_SPINE_X   = (FRONT_X + S + 6, BACK_X)     # clear of the front frame's Yd rail → rear-panel face
MOUTH_SPINE_Z   = (ov.FLOOR_PLATE_T, 280)       # on the sub-plate; top above the waste clips
MOUTH_WASTE_CLIP_XS = (4800, 5040)              # DV-02 waste clips on the +Yd face, either side of the P-02→ACC-02 hole
MOUTH_RECYCLE_X = 4900                          # P-02→ACC-02 crossing X (−X of the ACC-01/P-01 column) — drilled through the spine
SPINE_CLEAT_W   = 2 * EQT - 1                   # 35 — spine → rear-panel cleat width: cut from a 35mm offcut strip (plywood band C1), 1mm under the 2-ply stack it laps
MOUTH_CLEAT     = (SPINE_CLEAT_W, 100)          # rear cleat X × Z (screwed to the board's +Yd face and the rear panel)
MOUTH_CLIPS = ((4790, MOUTH_WASTE_Z, 1), (5060, MOUTH_WASTE_Z, 1), (4760, MOUTH_BLUE_Z, -1), (4960, MOUTH_BLUE_Z, -1))   # (X, Z, tab)
BROWN_TAP = (4880, CTR_Y - PORT_REACH - PORT_ADAPTER_L, ov.IBC_PALLET_H + 140)   # (4880,1101,308) — the SINGLE shared
#   tap RAISED +50mm (was +90/z258) to lift the P-02/P-05 brown inlet runs clear of the blue supply trunk's
#   low-lane crossing (z225-246); the dip tube below is extended +50mm to keep the same in-tote pickup depth
                                          # IBC-3 bottom tap T: run ALONG X (P-02 leaves −X to the
                                          # wall, P-05 leaves +X to the pump), dip on the −Yd branch.
                                          # Feeds BOTH P-02 (wall loop) and P-05 → one tote penetration.


def pump_unit(nm, cx, cy, cz0, axis="x", face=1, color=None):
    """UPRIGHT pump with IN and OUT on OPPOSITE sides near the top — the same pattern as the
    filters (straight-through).  `axis` = the port line ("x": ports along ±X; "y": along ±Yd);
    `face` = the sign of the OUT side (+1 → OUT on +axis / IN on −axis; −1 flips).  Tips via
    pump_in()/pump_out()."""
    color = color or draw.C_PUMP
    top = cz0 + PVB_H
    p = [draw.ruby_cylinder(nm + " body", cx, cy, cz0, PVB_R, PVB_H, color=color, axis="z"),
         draw.ruby_cylinder(nm + " head", cx, cy, top, PVB_R + 3, PCAP_H, color=CDK, axis="z")]
    pz = top - 18                                # ports near the top (like the filter cap ports)
    for tag, sd in (("in", -face), ("out", face)):
        if axis == "x":
            x0 = (cx + PVB_R) if sd > 0 else (cx - PORT_REACH)
            p.append(draw.ruby_cylinder(f"{nm} {tag} port", x0, cy, pz, RP, PORT_REACH - PVB_R, color=draw.C_PIPE_FITTING, axis="x"))
        else:
            y0 = (cy + PVB_R) if sd > 0 else (cy - PORT_REACH)
            p.append(draw.ruby_cylinder(f"{nm} {tag} port", cx, y0, pz, RP, PORT_REACH - PVB_R, color=draw.C_PIPE_FITTING, axis="y"))
    return p


def pump_out(cx, cy, cz0, axis="x", face=1):
    pz = cz0 + PVB_H - 18
    return (cx + face * PORT_REACH, cy, pz) if axis == "x" else (cx, cy + face * PORT_REACH, pz)
def pump_in(cx, cy, cz0, axis="x", face=1):
    pz = cz0 + PVB_H - 18
    return (cx - face * PORT_REACH, cy, pz) if axis == "x" else (cx, cy - face * PORT_REACH, pz)


def tee(nm, cx, cy, cz, run="x", branch="z-", color=None, r=RP):
    """Pipe TEE / T-connector fitting (socket × socket × socket, e.g. a Sch-40 PVC tee): a straight
    RUN (two collinear ports along `run`) + a perpendicular BRANCH (`branch` = axis+sign), one
    fitting body fatter than the pipe, with a raised SOCKET CUFF at each of the 3 ends.  Centered
    on the run/branch intersection (cx,cy,cz)."""
    color = color or "#9AA0A8"            # neutral fitting grey (PVC)
    br, cr, cl = r + (TEE_BR - RP), r + (TEE_CR - RP), 12       # body radius, socket-cuff radius, cuff length
    half, bl = (TEE40_1IN["HALF"], TEE40_1IN["H"]) if r > RP else (TEE40_HALF["HALF"], TEE40_HALF["H"])   # run half-length, branch reach
    ba, bs = branch[0], (1 if "+" in branch else -1)
    p = []
    # RUN body (centered, both ways) + BRANCH body (centre outward)
    run0 = {"x": (cx - half, cy, cz), "y": (cx, cy - half, cz), "z": (cx, cy, cz - half)}[run]
    p.append(draw.ruby_cylinder(nm + " run", run0[0], run0[1], run0[2], br, 2 * half, color=color, axis=run))
    brn0 = {"x": ((cx if bs > 0 else cx - bl), cy, cz),
            "y": (cx, (cy if bs > 0 else cy - bl), cz),
            "z": (cx, cy, (cz if bs > 0 else cz - bl))}[ba]
    p.append(draw.ruby_cylinder(nm + " branch", brn0[0], brn0[1], brn0[2], br, bl, color=color, axis=ba))
    # SOCKET CUFFS at the 3 ends (raised bell sockets the pipe inserts into)
    ends = {"x": [(cx - half, cy, cz, "x"), (cx + half - cl, cy, cz, "x")],
            "y": [(cx, cy - half, cz, "y"), (cx, cy + half - cl, cz, "y")],
            "z": [(cx, cy, cz - half, "z"), (cx, cy, cz + half - cl, "z")]}[run]
    bend = {"x": ((cx + bl - cl) if bs > 0 else (cx - bl), cy, cz, "x"),
            "y": (cx, (cy + bl - cl) if bs > 0 else (cy - bl), cz, "y"),
            "z": (cx, cy, (cz + bl - cl) if bs > 0 else (cz - bl), "z")}[ba]
    for ex, ey, ez, ax in ends + [bend]:
        p.append(draw.ruby_cylinder(nm + " socket cuff", ex, ey, ez, cr, cl, color=color, axis=ax))
    return "\n".join(p)


def cross(nm, cx, cy, cz, a1="x", a2="y", color=None):
    """4-way CROSS fitting: two straight collinear runs (along `a1` and `a2`) intersecting at
    (cx,cy,cz) — four coplanar ports — one fitting body with a raised socket cuff at all 4 ends.
    Same construction as tee() but with a second through-run instead of a single branch."""
    color = color or "#9AA0A8"
    br, cr, cl = RP + 5, RP + 9, 12       # body radius, socket-cuff radius, cuff length
    half = 30                             # run half-length
    p = []
    ends = []
    for ax in (a1, a2):
        a0 = {"x": (cx - half, cy, cz), "y": (cx, cy - half, cz), "z": (cx, cy, cz - half)}[ax]
        p.append(draw.ruby_cylinder(nm + " run", a0[0], a0[1], a0[2], br, 2 * half, color=color, axis=ax))
        ends += {"x": [(cx - half, cy, cz, "x"), (cx + half - cl, cy, cz, "x")],
                 "y": [(cx, cy - half, cz, "y"), (cx, cy + half - cl, cz, "y")],
                 "z": [(cx, cy, cz - half, "z"), (cx, cy, cz + half - cl, "z")]}[ax]
    for ex, ey, ez, ax in ends:
        p.append(draw.ruby_cylinder(nm + " socket cuff", ex, ey, ez, cr, cl, color=color, axis=ax))
    return "\n".join(p)


def check_valve(nm, px, py, pz, axis, color=None, size="1/2"):
    """In-line one-way / check valve on a STRAIGHT length of pipe, centered on the pipe centerline (px,py,pz) and
    oriented ALONG the run (`axis`, flow toward +axis).  size "1/2" = SMC Series 685 poppet check (CV_SMC685: hex
    ends + a fatter body)."""
    color = color or C_CHECK
    fi = "xyz".index(axis)

    def cyl(n, a0, r, ln):
        o = [px, py, pz]; o[fi] += a0
        return draw.ruby_cylinder(n, *o, r, ln, color=color, axis=axis)
    d = CV_SMC685
    a0, b0, b1 = -d["L"] / 2, -d["L"] / 2 + d["BODY_OFF"], -d["L"] / 2 + d["BODY_OFF"] + d["BODY_L"]
    return "\n".join([cyl(nm, b0, d["D"] / 2, d["BODY_L"]),
                      cyl(nm + " hex end", a0, d["D_HEX"] / 2, b0 - a0),
                      cyl(nm + " hex end", b1, d["D_HEX"] / 2, d["L"] / 2 - b1)])


C_BV = "#7A8088"                              # ball-valve body — chrome/steel grey (distinct from
                                              # PURPLE check valves and YELLOW diverters)


C_TURN_ARROW = "#E02828"                       # ghost arrow: which way a valve lever turns
TURN_ARROW_R = 40                              # one arrow size on every valve, whatever its lever length


def turn_arrow(nm, c, ui, us, h, fi, wi, ws, R=TURN_ARROW_R, double=False, fs=1):
    """A translucent ghost arrow showing which way a quarter-turn lever swings: an arc of radius R about the stem
    (axis index ui, pointing us), in the plane `h` along the stem, from the lever's rest direction (fs * axis fi) a
    quarter turn toward ws * axis wi.  `double` puts a head on both ends (a diverter swings back and forth)."""
    w, th, head = 3.0, 1.5, 0.32                # band width, thickness, arrowhead angle (rad)
    t0, t1 = (head if double else 0.08), math.pi / 2 - head

    def pt(t, r):                               # (fi, wi) coordinates of a point at angle t, radius r
        return fs * r * math.cos(t), ws * r * math.sin(t)
    n = 12
    outer = [pt(t0 + (t1 - t0) * k / n, R + w / 2) for k in range(n + 1)]
    inner = [pt(t1 - (t1 - t0) * k / n, R - w / 2) for k in range(n + 1)]
    tip1 = [pt(t1, R + 2.2 * w), pt(math.pi / 2, R), pt(t1, R - 2.2 * w)]
    tip0 = [pt(t0, R - 2.2 * w), pt(0, R), pt(t0, R + 2.2 * w)] if double else []
    poly = outer + tip1 + inner + tip0
    plane = [k for k in range(3) if k != ui]     # ruby_prism profile order: the two non-extrude axes, ascending
    pts = []
    for a, b in poly:
        q = [0.0, 0.0, 0.0]; q[fi] = c[fi] + a; q[wi] = c[wi] + b
        pts.append((q[plane[0]], q[plane[1]]))
    base = c[ui] + h if us > 0 else c[ui] - h - th
    return draw.ruby_prism(f"{nm} handle turn arrow (ghost)", pts, base, th, color=C_TURN_ARROW, alpha=0.18, axis="xyz"[ui])


def ball_valve(nm, px, py, pz, axis, color=None, hdir="+y", rot_deg=0, size="1/2", nut_end=-1, close_dir=1):
    """In-line MANUAL ball valve on a STRAIGHT length of pipe (never an elbow), centered on the pipe centerline
    and oriented ALONG `axis`, with a clear RED lever handle.
    size "1/2" = SMC PVC250-8F8F-B (BV_SMC250): round hubs end to end, the lugged center block, a stem and the lever; size "1" = Grainger 367G78 / Banjo UV100FP
    (BV_367G78): a Ø body with its union nut at `nut_end` (−1/+1 along the axis).  Each at its drawing size, the lever
    lying along +axis (the OPEN position), plus a hidden quarter-turn CLOSED sweep toward `close_dir`.
    On a vertical run the stem points toward `hdir`; on a horizontal run it points up (+Z)."""
    color = color or C_BV
    if size in ("1/2", "1"):
        d = BV_SMC250 if size == "1/2" else BV_367G78
        HT, HW, SR = (d["HT"], d["HW"], 6) if size == "1/2" else (9, 14, 6)   # 1in handle section not dimensioned
        fi = "xyz".index(axis)
        if axis == "z":
            ui, us = {"+y": (1, 1), "-y": (1, -1), "+x": (0, 1), "-x": (0, -1)}[hdir]
        else:
            ui, us = 2, 1
        wi = 3 - fi - ui
        c = (px, py, pz)

        def at(off):                           # point offset from the center: {axis index: mm}
            return [c[k] + off.get(k, 0) for k in range(3)]

        def span(a, b):                        # [a, b] measured along +stem → (low offset, size) in world terms
            return (a, b - a) if us > 0 else (-b, b - a)
        p = [draw.ruby_cylinder(nm, *at({fi: -d["L"] / 2}), d["D_BODY"] / 2, d["L"], color=color, axis=axis)]   # full length: center = valve center
        if size == "1/2":
            lo, ln = span(-d["BLK_DN"], d["BLK_UP"])
            ext = [0, 0, 0]; ext[fi] = d["BLK_L"]; ext[ui] = ln; ext[wi] = d["BLK_W"]
            p.append(draw.ruby_box(nm + " body block", *at({fi: -d["BLK_L"] / 2, ui: lo, wi: -d["BLK_W"] / 2}), *ext, color=color))
            s0 = d["BLK_UP"]
        else:
            nut0 = -d["L"] / 2 if nut_end < 0 else d["L"] / 2 - d["NUT_L"]   # the union end is an install choice
            p.append(draw.ruby_cylinder(nm + " union nut", *at({fi: nut0}), d["D_NUT"] / 2, d["NUT_L"], color=color, axis=axis))
            s0 = d["D_BODY"] / 2
        s1 = d["H_TOP"] - HT
        p.append(draw.ruby_cylinder(nm + " handle stem", *at({ui: us * s0 if us > 0 else -s1}), SR, s1 - s0,
                                    color=C_HANDLE, axis="xyz"[ui]))
        lo = at({fi: -HW / 2, ui: (d["H_TOP"] - HT) if us > 0 else -d["H_TOP"], wi: -HW / 2})
        ext = [0, 0, 0]; ext[fi] = d["REACH"] + HW / 2; ext[ui] = HT; ext[wi] = HW
        p.append(draw.ruby_box(nm + " handle", *lo, *ext, color=C_HANDLE))
        p.append(turn_arrow(nm, c, ui, us, d["H_TOP"] + 2, fi, wi, close_dir, TURN_ARROW_R))
        # Quarter-turn sweep to CLOSED (handle across the pipe, toward close_dir along the third axis): a HIDDEN
        # envelope box the interference checker tests, so the handle can always be closed.
        sw_lo = at({fi: -HW / 2, ui: (d["H_TOP"] - HT) if us > 0 else -d["H_TOP"],
                    wi: -HW / 2 if close_dir > 0 else -d["REACH"]})
        sw = [0, 0, 0]; sw[fi] = d["REACH"] + HW / 2; sw[ui] = HT; sw[wi] = d["REACH"] + HW / 2
        p.append(draw.ruby_box(nm + " handle swing (closed)", *sw_lo, *sw, color=C_HANDLE))
        if rot_deg:                            # rotate the WHOLE valve about its own Z axis
            ng = len(p)
            p.append(f"  _rot = Geom::Transformation.rotation([{draw.mm(px)},{draw.mm(py)},{draw.mm(pz)}], [0,0,1], {rot_deg}.degrees)")
            p.append(f"  ents.grep(Sketchup::Group)[-{ng}..-1].each {{ |g| g.transform!(_rot) }}")
            p.append("")
        p.append("  ents.grep(Sketchup::Group)[-1].hidden = true")   # the swing envelope is a check volume, not a part
        return "\n".join(p)
    color = color or C_BV
    L, r = 44, RP + 8                          # barrel length / radius
    HS, HSr, LV = 28, 6, 48                    # handle stem length / radius, lever-bar length
    p = []
    if axis == "x":                            # horizontal barrel along X — handle sticks UP (+Z)
        p.append(draw.ruby_cylinder(nm, px - L / 2, py, pz, r, L, color=color, axis="x"))
        p.append(draw.ruby_cylinder(nm + " handle stem", px, py, pz + r, HSr, HS, color=C_HANDLE, axis="z"))
        p.append(draw.ruby_box(nm + " handle", px - LV / 2, py - 7, pz + r + HS, LV, 14, 9, color=C_HANDLE))
    elif axis == "y":                          # horizontal barrel along Yd — handle sticks UP (+Z)
        p.append(draw.ruby_cylinder(nm, px, py - L / 2, pz, r, L, color=color, axis="y"))
        p.append(draw.ruby_cylinder(nm + " handle stem", px, py, pz + r, HSr, HS, color=C_HANDLE, axis="z"))
        p.append(draw.ruby_box(nm + " handle", px - 7, py - LV / 2, pz + r + HS, 14, LV, 9, color=C_HANDLE))
    else:                                      # vertical barrel — handle sticks out horizontally toward `hdir`
        p.append(draw.ruby_cylinder(nm, px, py, pz - L / 2, r, L, color=color, axis="z"))
        ux, uy = {"+y": (0, 1), "-y": (0, -1), "+x": (1, 0), "-x": (-1, 0)}[hdir]
        if uy:                                 # stem along Yd, lever a vertical bar at the tip
            p.append(draw.ruby_cylinder(nm + " handle stem", px, (py + r) if uy > 0 else (py - r - HS), pz, HSr, HS, color=C_HANDLE, axis="y"))
            p.append(draw.ruby_box(nm + " handle", px - 7, py + uy * (r + HS) - (0 if uy > 0 else 9), pz - LV / 2, 14, 9, LV, color=C_HANDLE))
        else:                                  # stem along X, lever a vertical bar at the tip
            p.append(draw.ruby_cylinder(nm + " handle stem", (px + r) if ux > 0 else (px - r - HS), py, pz, HSr, HS, color=C_HANDLE, axis="x"))
            p.append(draw.ruby_box(nm + " handle", px + ux * (r + HS) - (0 if ux > 0 else 9), py - 7, pz - LV / 2, 9, 14, LV, color=C_HANDLE))
    if rot_deg:                                # rotate the WHOLE valve (body + stem + lever, the last 3 groups) about its own axis
        p.append(f"  _rot = Geom::Transformation.rotation([{draw.mm(px)},{draw.mm(py)},{draw.mm(pz)}], [0,0,1], {rot_deg}.degrees)")
        p.append("  ents.grep(Sketchup::Group)[-3..-1].each { |g| g.transform!(_rot) }")
        p.append("")
    return "\n".join(p)


def sampling_valve(nm, cx, cy, cz, run="x", outlet="+y", handle="+z", color=None):
    """In-line sampling valve (McMaster 3525N13, SV_3525N13) at its drawing size, centered on the line it sits in:
    male-threaded run ends along `run`, a body block, the 1/4in sampling-outlet boss out along `outlet` (axis+sign)
    with a straight 2in 9173K31 spout, and the RED lever out along `handle`.  The line never shuts off; a quarter
    turn of the lever opens the outlet (a hidden sweep box is the check volume)."""
    color = color or draw.C_VALVE
    d, n = SV_3525N13, NIP_9173K31
    ri, oi, hi = "xyz".index(run), "xyz".index(outlet[-1]), "xyz".index(handle[-1])
    os_ = -1 if outlet[0] == "-" else 1
    hs = -1 if handle[0] == "-" else 1
    c = (cx, cy, cz)

    def span(sign, a, b):                      # [a, b] measured along a signed axis → (world low offset, size)
        return (a, b - a) if sign > 0 else (-b, b - a)

    def bx(nm_, lo, sz, col=None):             # lo/sz as {axis index: value} relative to the center
        return draw.ruby_box(nm_, *[c[k] + lo.get(k, 0) for k in range(3)], *[sz.get(k, 0) for k in range(3)], color=col or color)

    def cyl(nm_, k, sign, a, b, r, col=None):  # cylinder on the center line along axis k, from a to b (signed)
        o = list(c); lo, ln = span(sign, a, b); o[k] += lo
        return draw.ruby_cylinder(nm_, *o, r, ln, color=col or color, axis="xyz"[k])

    p = [cyl(nm, ri, 1, -d["L"] / 2, d["L"] / 2, d["D_THR"] / 2)]
    olo, oln = span(os_, -d["BACK"], d["BACK"] + d["BODY_H"] / 2)
    p.append(bx(nm + " body block", {ri: -d["BODY_W"] / 2, oi: olo, hi: -d["BODY_H"] / 2},
                {ri: d["BODY_W"], oi: oln, hi: d["BODY_H"]}))
    p.append(cyl(nm + " sampling outlet", oi, os_, d["BODY_H"] / 2, d["OUT_FACE"], d["D_OUT"] / 2))
    p.append(cyl(nm + " spout", oi, os_, d["OUT_FACE"] - n["THR_ENG"], d["OUT_FACE"] - n["THR_ENG"] + n["L"], n["D"] / 2, C_SPOUT))
    h0 = d["H_TOP"] - d["HT"]
    p.append(cyl(nm + " handle stem", hi, hs, d["BODY_H"] / 2, h0, 5, C_HANDLE))
    hlo, hln = span(hs, h0, d["H_TOP"])
    olo, oln = span(os_, -d["BACK"], d["HL"] - d["BACK"])
    p.append(bx(nm + " handle", {ri: -d["HW"] / 2, oi: olo, hi: hlo}, {ri: d["HW"], oi: oln, hi: hln}, C_HANDLE))
    r = d["HL"] - d["BACK"]
    p.append(turn_arrow(nm, c, hi, hs, d["H_TOP"] + 2, oi, ri, 1, TURN_ARROW_R, double=True, fs=os_))   # turn direction not on the drawing: either way
    p.append(bx(nm + " handle swing (open)", {ri: -r, oi: -r, hi: hlo}, {ri: 2 * r, oi: 2 * r, hi: hln}, C_HANDLE))
    p.append("  ents.grep(Sketchup::Group)[-1].hidden = true")
    return "\n".join(p)


def female_adapter(nm, end, axis, sd, color=None):
    """McMaster 4880K81 (FA_4880K81) threaded onto a 1/2in male end at `end`, its socket facing `sd` along `axis`.
    Returns (ruby, pipe end) — the 1/2in pipe stops at the socket bottom."""
    d = FA_4880K81
    k = "xyz".index(axis)
    s0 = end[k] - sd * d["THR_ENG"]
    b = list(end); b[k] = s0 if sd > 0 else s0 - d["L"]
    pe = list(end); pe[k] = s0 + sd * (d["L"] - d["SOCK_DEPTH"])
    return draw.ruby_cylinder(f"{nm} socket", *b, d["D"] / 2, d["L"], color=color or C_PIPE_FITTING, axis=axis), tuple(pe)


def sample_valve(nm, cx, cy, cz, h=60, color=None, spout="z-"):
    """Sample / test tap: a small valve body + a downturned sample spout + a RED HANDWHEEL on top
    (stem + flat disc) so it clearly reads as a valve.  `cz` = body base Z, `h` = body height.
    `spout`: "z-" drops straight down (default); an axis+sign like "-x" projects the spout OUT to that
    side then turns down — use it when the valve sits in-line on a vertical riser (so the spout clears
    the pipe and a cup fits under it)."""
    color = color or draw.C_VALVE
    p = [draw.ruby_box(nm, cx - 25, cy - 25, cz, 50, 50, h, color=color)]
    if spout == "z-":
        p.append(draw.ruby_cylinder(nm + " spout", cx, cy, cz - 90, 6, 90, color=color, axis="z"))
    else:                                  # project sideways (clear of an in-line riser) then turn DOWN
        sa = "x" if "x" in spout else ("y" if "y" in spout else "z")
        ss = -1 if "-" in spout else 1
        way = {"x": [(cx, cy, cz + 12), (cx + ss * 58, cy, cz + 12), (cx + ss * 58, cy, cz - 60)],
               "y": [(cx, cy, cz + 12), (cx, cy + ss * 58, cz + 12), (cx, cy + ss * 58, cz - 60)]}[sa]
        p.append(draw.ruby_pipe_run(nm + " spout", way, 6, color=color))
    p.append(draw.ruby_cylinder(nm + " handwheel stem", cx, cy, cz + h, 5, 16, color=C_HANDLE, axis="z"))
    p.append(draw.ruby_cylinder(nm + " handwheel", cx, cy, cz + h + 16, 30, 10, color=C_HANDLE, axis="z"))
    return "\n".join(p)


def _flex_jumper(p, nm, flange_pt, approach_pt, col, start=10.0, maxlen=90.0, r=RP):
    """Draw a corrugated flex jumper on the corridor-side pipe segment between the tote
    flange and the point where the rigid run arrives/turns (approach_pt). The jumper is
    co-linear with that segment and CAPPED inside it (start offset + length ≤ segment),
    so it can never overshoot past the turn into empty space."""
    d = (approach_pt[0] - flange_pt[0], approach_pt[1] - flange_pt[1], approach_pt[2] - flange_pt[2])
    L = (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5
    if L <= start + 20:
        return                                   # segment too short for a jumper
    u = (d[0] / L, d[1] / L, d[2] / L)
    seg = min(maxlen, L - start - 6)
    p0 = tuple(flange_pt[i] + u[i] * start for i in range(3))
    p1 = tuple(flange_pt[i] + u[i] * (start + seg) for i in range(3))
    # Flex connectors draw in BRIGHT yellow (draw.C_FLEX), NOT the pipe's fluid color, so a jumper
    # stands out from the same-color pipe it splices. `col` is kept for call-site intent but ignored.
    p.append(draw.ruby_flex_run(nm + " flex jumper", [p0, p1], r, color=draw.C_FLEX, elbow_r=6))


def _side_entry(p, nm, approach, x, yface, z, into, col, drop=-150, check=True):
    """Tote side-entry near the top, from the corridor.  `approach` = the FULL leg waypoint
    list UP TO the approach-turn point (x, af, z); this is concatenated with the in-tote
    penetration so the leg + entry is ONE pipe_run (every 90° gets a swept elbow).  Convention:
    the 90° approach turn is 120mm BEFORE the flange (≥75mm), flange on the corridor face,
    150mm penetration + elbow + 150mm vertical leg, ORANGE anti-siphon check valve on approach
    (unless `check=False` — e.g. when a single shared check sits upstream of a fill tee)."""
    af  = yface - into * 120                # approach turn, 120mm before the flange
    yin = yface + into * 150                # 150mm penetration into the tote
    p.append(pvc_run(nm + " entry", list(approach) + [(x, yin, z), (x, yin, z + drop)], RP, color=col))
    p.append(draw.ruby_cylinder(nm + " flange", x, yface - into * 8, z, 36, 16, color=draw.C_STEEL, axis="y"))
    # flexible jumper — a corrugated section ON the corridor-side approach segment, co-linear
    # with the rigid pipe leaving the flange and CAPPED inside it so it never overshoots the
    # turn (de-couples the fixed tote from the semi-rigid panel — stress relief, 2026-07-29).
    _flex_jumper(p, nm, (x, yface - into * 8, z), approach[-1], col)
    if check:   # in-line on the straight Yd approach, just outside the flange
        p.append(check_valve(nm + " check valve", x, yface - into * 60, z, "y"))
    return af


def _tote_split(tote_side, nm):
    """True when construction asks for tote `nm`'s cap plumbing as its own piece (tote_side = (mode, totes))."""
    return tote_side is not None and nm in tote_side[1]


def _tote_pick(p, sides, tote_side):
    """Apply a tote_side selection to the element list p: ("only", totes) → just those totes' tote-side pieces;
    ("without", totes) → p less them; None → p."""
    if tote_side is None:
        return p
    sel = [x for t in tote_side[1] for x in sides.get(t, [])]
    if tote_side[0] == "only":
        return sel
    return [x for x in p if all(x is not c for c in sel)]


def _cap_inflow(p, nm, yd, approach, col, split=False):
    """Bottom-tier top-cap inflow. `approach` ends in the corridor at (x, y, STACK_IN_Z); the line then runs into the
    tote through the cage mesh under the top rail, along X over the bottle top beside the cap, rises into the upper
    pallet's open underside and turns down (hard elbow) into the cap's 2in x 1/2in bushing. Flex jumper on the X run."""
    (cx, cy, ctop), _ = ib.cap_ports(yd, IBC_Z0_BOT)
    into = -1 if yd < IBC_FAR_Y else 1
    yr = yd + IBC_D / 2 - into * (IBC_CAP_D / 2 + RP + 10)
    x, bz = approach[-1][0], ctop + CAP_BUSH_H
    tail = [(cx, yr, STACK_IN_Z), (cx, yr, CAP_HI_Z), (cx, cy, CAP_HI_Z), (cx, cy, bz)]
    if not split:
        p.append(pvc_run(nm, list(approach) + [(x, yr, STACK_IN_Z)] + tail, RP, color=col))
        cap = []
    else:    # the tote side as its own run (it goes in before the upper tote closes over it), handed off at the corridor face
        s0 = (x, YD_NEAR if yd < IBC_FAR_Y else IBC_FAR_Y, STACK_IN_Z)
        p.append(pvc_run(nm, list(approach) + [s0], RP, color=col))
        cap = [pvc_run(nm + " (tote side)", [s0, (x, yr, STACK_IN_Z)] + tail, RP, color=col)]
        p.extend(cap)
    cap.append(draw.ruby_cylinder(nm + " cap inflow bushing (2in MNPT x 1/2in FNPT)", cx, cy, ctop, CAP_BUSH_R,
                                  CAP_BUSH_H, color=C_PIPE_FITTING, axis="z"))
    p.append(cap[-1])
    n0 = len(p)
    _flex_jumper(p, nm + (" (tote side)" if split else ""), (cx, yr, STACK_IN_Z), (x, yr, STACK_IN_Z), col, start=2 * RP + 6)
    cap.extend(p[n0:])
    return cap


# Pumps in a SINGLE vertical column (like the filter row) at (PXC, CTR_Y); IN −Yd / OUT +Yd.
# Order bottom → top: [ACC-01 dead-leg], P-01, P-04, P-05, P-03 (ACC sits BELOW P-01 — swapped to
# drop the blue ACC knot to the column foot and lift the P-01 suction clear).
PSTACK = CPANEL_PUMP_BASE_Z                                      # base Z per pump (tbs_constants)
PIY, POY = CTR_Y - PORT_REACH, CTR_Y + PORT_REACH                # 1117.5 (IN) / 1244.5 (OUT) port-tip Yd
def _piz(key): return PSTACK[key] + PVB_H - 18                    # port Z for a stack key


def male_adapter(nm, tip, u, color=None):
    """McMaster 4880K61 (MA_4880K61) threaded into an FNPT port whose face is at `tip`, its socket out along unit axis
    vector `u`.  Returns (ruby, socket mouth, pipe end) — the 1/2in pipe stops at the socket bottom."""
    d = MA_4880K61
    k = next(i for i in range(3) if abs(u[i]) > 0.5)
    sd = 1 if u[k] > 0 else -1
    thr = d["L"] - d["SOCK_L"] - d["HEX_T"]
    out = []
    for seg, a, ln, dia in (("thread", -d["THR_ENG"], thr, d["D_THR"]), ("hex socket", thr - d["THR_ENG"], d["HEX_T"], d["D_HEX"]),
                            ("socket", thr - d["THR_ENG"] + d["HEX_T"], d["SOCK_L"], d["D_SOCK"])):
        b = list(tip); b[k] = tip[k] + sd * a if sd > 0 else tip[k] - a - ln
        out.append(draw.ruby_cylinder(f"{nm} {seg}", *b, dia / 2, ln, color=color or C_PIPE_FITTING, axis="xyz"[k]))
    mouth = list(tip); mouth[k] += sd * (d["L"] - d["THR_ENG"])
    pe = list(mouth); pe[k] -= sd * d["SOCK_DEPTH"]
    return "\n".join(out), tuple(mouth), tuple(pe)


def pvc_run(name, waypoints, r, color=None, elbow_r=None, **k):
    """A PVC run with its Sch40 socket elbows at their real size (PVC40_EL90_G) for a 1/2in or 1in line; HDPE and
    other lines keep the default bend."""
    if elbow_r is None and "HDPE" not in name:
        elbow_r = {RP: EL_H}.get(r)
    return draw.ruby_pipe_run(name, waypoints, r, color=color, elbow_r=elbow_r, **k)


def _piz(key): return PSTACK[key] + PVB_H - 18                    # port Z for a stack key

# X1 fresh-fill distribution fitting (top of the corridor, near the sealed end): a TEE —
# +X X1 inlet (branch), ±Yd run to both Blue totes (IBC-1/IBC-2).  Blue is fill-only fresh water.
X1_CV_X  = ov.C_LEN - 220              # X1 in-line check valve, just inboard of the X1 bulkhead + its last spine clip (seats in the spine top)
X1_HI_Z  = IBC_H_STK_1000 + RP + 15  # the top-tote cap lines cross the top cage rails 15mm clear (ceiling C_HGT)
CAP_BUSH_H = BUSH_4596K437["HEAD_T"]      # bushing head proud of the cap port
CAP_BUSH_R = BUSH_4596K437["AF"] / 2
CAP_FITTED = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")          # totes whose cap inflow port carries a line fitting (no plug drawn)
CAP_FITTED_OUT = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")   # totes whose OUTER cap port carries a line (IBC-1/IBC-3 draw, IBC-2 fill)
CAP_DRILLED = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")   # totes drawn through the cap: both cap ports carry lines, bottom outlet capped
# Blue VALVE STATION at the corridor front (X4740–4940, far half), valves at hand height from the walkway.
# Two Yd planes so valve bodies clear the neighbouring plane's pipes: FILL (plane A, the X1 lane on the spine
# top) and DRAW (plane B, clear of the far frame top rail Yd1265 and the pump heads Yd≤1234).
STN_DRAW_YD = 1250   # one station plane — as close to the far board as the corridor frame's far top rail (Yd≥1265, Z2229–2280) allows the risers to rise past it
STN_FILL_YD = STN_DRAW_YD
STN_LANE = 40                                     # neighbor station risers: a 1/2in SMC valve block (41.4 wide) clears the next riser
TEE_ELBOW_GAP = round(TEE40_HALF["H"] + PVC40_EL90_H["1/2"] + 5)   # 69 — a 1/2in tee and the elbow beside it on one run:
#   hub ends (tee 31.75 + elbow 31.8 from center) plus 5mm of exposed pipe to solvent-weld
_STN_D1 = 4758                                    # draw IBC-1 (BV-12) clears the frame upright
_STN_F1 = _STN_D1 + STN_LANE                      # fill IBC-1 (BV-16)
_STN_F2 = _STN_F1 + TEE_ELBOW_GAP                 # fill IBC-2 (BV-17) = the X1 fill tee, a tee-elbow gap from each neighbor
_STN_XD = _STN_F2 + TEE_ELBOW_GAP                 # X1 drop
STN_X = {"draw IBC-1": _STN_D1, "fill IBC-1": _STN_F1, "fill IBC-2": _STN_F2, "X1 drop": _STN_XD,
         "draw IBC-2": max(_STN_XD + STN_LANE, FRONT_X + 221 + TEE_ELBOW_GAP)}   # BV-13: past the X1 drop and a tee-elbow gap from the draw tee
STN_YD = {"draw IBC-1": STN_DRAW_YD, "fill IBC-1": STN_DRAW_YD, "fill IBC-2": STN_FILL_YD, "X1 drop": STN_FILL_YD,
          "draw IBC-2": STN_DRAW_YD}
STN_TEE_Z, STN_VALVE_Z = 1340, 1450
X1_RISE_X = BACK_X + S + 26          # X1 steps up off the spine top just behind the rear frame top rail (X≤BACK_X+S)
X1_RISE_CLIP_ZS = (1900, 2100)      # X1 riser clips, flush on the upper spine's riser tab
X1_TAB_X1 = X1_RISE_X + 50          # upper spine's riser tab: rises beside the X1 riser (on the spine's near-face lane) ...
VALVE_CLIP_OFF = round(BV_367G78["L"] / 2 + 26)   # 70 — riser clips straddling a 1in valve clear its body ends
STN_CLIP_ZS = (1700, 2100)    # riser clips on the far-upper board, above the valves
# Valve heights: BV-16 at STN_VALVE_Z, BV-17 90mm above it (one plane — clear of BV-16); BV-12 higher (clear of BV-16's clips); BV-13 between the P-05 and
# P-03 bodies (at Z1450 its body would graze P-05's side).
STN_VALVE_ZS = {"fill IBC-1": STN_VALVE_Z, "fill IBC-2": STN_VALVE_Z + 90, "draw IBC-1": 1330, "draw IBC-2": 1620}   # BV-12 (nearest the corridor mouth) below BV-16, so it hides none of the station valves behind it
STN_DRAW_TEE_X = FRONT_X + 221     # 4875 — the draw tee sits right over BV-01's riser (its line rises straight into it)
STN_DRAW_TEE_Z = STN_TEE_Z - TEE_ELBOW_GAP     # the draw tee (branch down) a full fitting gap below the fill tee (branch up)
DIP_FOOT_DZ = ov.IBC_PALLET_H + 30               # dip-tube foot above its tote's base: 30mm above the bottle floor — design choice
DIP_FOOT_Z = IBC_Z0_TOP + DIP_FOOT_DZ            # top-tier (Blue) dip-tube foot
SB_NEAR_UP_Z = (1260, 1950)                   # UPPER near board — backs BV-02 (P-05) + BV-07 (P-03) valves + risers; extended DOWN to the Z1300 P-05-inlet brown horizontal and UP to the Z1902 P-03 grey horizontal
X1_CROSS_Z = CPANEL_X1_BOARD_TOP_Z + RP    # 2211 — the X1 crossing toward the station: over the (lowered) rear panel, then along the
                                           # far-upper board's corridor face, under the frame's top rail (Z2229)
SB_FAR_UP_Z = (SB_NEAR_UP_Z[0], math.ceil((X1_CROSS_Z - LC_3225T27["HOLE_C"] + SB_CLIP_SCREW_EDGE_MIN) / 5) * 5)   # 2210 — UPPER far
#   board — backs the Blue valve-station risers; bottom level with the near-upper board's, top past the X1 crossing's clip screws
SB_FAR_UP_BRK_Z0 = IBC_Z0_TOP + ov.IBC_PALLET_H + 5 + 25   # its lower brackets' center: the board foot sits beside the IBC-2
#   pallet deck (top Z1310), and the bracket's landing leg behind the ply would cut into it, so those brackets sit 5mm above the deck
X1_TAB_Z1 = X1_CROSS_Z - RP - 10    # upper spine's riser tab top: just under the X1 crossing's turn

# Shared SURFACE perimeter lane for the two pipes that can't pass under the IBC tote / walkway grate
# (the tray-sump→P-04 suction and the DV-01 blue recycle): both run ON the walkway surface along the
# IBC −X face, STACKED in Z.  The lane sits above the FP bottom rail (z190) and just clear of the
# corridor-frame front upright (x4673).
SUCT_SURF_Z = ov.WALKWAY_H + 75            # 205 — brown suction height; blue recycle stacks +30 above
SUCT_XLANE  = ov.RAIL_X_R - 14             # 4635 — tray–IBC gap lane (−X clear of the blue supply-trunk drop at X4670)
# ── BACK-OF-PANEL routing: LONG vertical risers run BEHIND the rear panel (no pump ports there),
#    penetrating the ply; SHORT interconnects stay on the front.  Each long riser gets a UNIQUE Yd
#    lane, and the Yd-jog onto that lane is done on the FRONT (at x=PXC, unique z per port) BEFORE
#    penetrating, so the penetrations and the back verticals never share a plane. ──
BLANE = BACK_X + EQT + 60                                        # 5182 — back-of-panel riser plane
# Unique Yd lanes spread across the clear back band BETWEEN the corner uprights (near upright
# Yd1046–1096, far upright Yd1296–1346) → keep lanes inside ~1105–1285, ≥30mm apart:
BL_P01, BL_P05, BL_P04 = 1115, 1145, 1175                        # IN-side suction back-lanes
BL_P04OUT, BL_DVBR, BL_DVWST = 1195, 1225, 1250                  # OUT/top back-lanes (clear of far upright Yd1266)
SV_Z   = 1150                              # SV-02 sample tap — low on the P-04 discharge riser, in the gap
                                           # BETWEEN P-04 (top 1120) and P-05 (base 1340), ~1100mm for reach
DV_Z   = 2145                              # 3W-DV-02 center Z — dropped 75mm (room above P-03, top z1950) to
#   shorten the IBC-3 vertical drop; still well under the frame top rail (z2246) and above P-03.
#   PHASE-1 ONLY: in Phase 2 (sump_on_skid, the live water.skp) DV-02 lives on the pinhole-wall skid,
#   NOT here — and the shirt top is now PANEL_TOP_Z=1900, below DV_Z, so it no longer backs a corridor DV-02.
# DV02X is derived from SHIRT_X below (Phase-1 corridor DV-02 front-face X) — both defined after ACC_R.
# ACC-01 — SeaFlo bladder accumulator: a single BOTTOM port, plumbed as a vertical DEAD-LEG teed
# onto the Blue supply line (like the pumps/filters tee in, but the tank's only port is underneath).
ACC_Z0, ACC_R = CPANEL_ACC_Z0, ACC_D / 2    # ACC-01 base Z (column FOOT, below P-01); body radius
ACC_PZ = ACC_Z0 + 28                        # ACC-01 IN/OUT port Z — at the BOTTOM of the body (the
                                            # SeaFlo's ports are underneath); pump-shaped, ports low
def acc_in():  return (PXC, CTR_Y + ACC_R + 30, ACC_PZ)   # +Yd (from P-01 OUT)
def acc_out(): return (PXC, CTR_Y - ACC_R - 30, ACC_PZ)   # −Yd (to the supply trunk)

SHIRT_CLEAT_PLIES = CPANEL_CHASE_PLIES      # 2 — spacer blocks = 2 laminated layers of the 18mm ply
SHIRT_X = CPANEL_SHIRT_X                    # 5069 (= BACK_X - 3 plies) — pump-mount shirt front face: the chase behind it is exactly the
#   2-ply spacer block deep (36mm); 2.5mm clear of the ACC-01 back (PXC + ACC_R)
DV02X   = SHIRT_X - DVB / 2                  # 5028.5 — 3W-DV-02 box BACK mounts FLUSH on the (raised) shirt front
#   face, so the shirt SUPPORTS DV-02; its feed + both run legs nudge +X to follow (toward the sealed end)

# ── shirt-to-rear-panel standoff cleats (single source: drawn here + listed on the plywood cut sheet) ──
SHIRT_CLEAT_W = 40                      # block Yd width (mm)
SHIRT_CLEAT_H = 120                     # block Z height (mm)
SHIRT_CLEAT_Z = (380, 920, 1560)        # block Z stations (= the rear-panel bracket heights), on the shirt (z325+), clear of the X3/X4 port runs (z1492+)
SHIRT_CLEAT_Z_FAR = (380, 920, 1340)    # far edge: the top block drops under the X3 run, clear of the P-03 -> X4 drop down the Yd1241 lane
SHIRT_CLEAT_N = 2 * len(SHIRT_CLEAT_Z) * SHIRT_CLEAT_PLIES   # 2 Yd edges × 3 stations × 2 plies = 12 pieces, cut from one strip
# RP3: #8 × 1-1/4in wood screws, 2 from the corridor (shirt → block) + 2 from the sealed-end side (rear panel → block, driven on the bench,
# above and below the bracket). Each bites one ply of the block; the glue line joins the plies. The shirt comes off alone.
SHIRT_SCREW_N    = 2 * 2 * len(SHIRT_CLEAT_Z) * 2       # 24 — edges × stations × 2 faces × 2 per face
SHIRT_SCREW_YD   = 30                                   # from the block's frame-side edge (mm)
SHIRT_SCREW_DZ   = 45                                   # ± from the block's mid-height (mm)
SHIRT_SCREW_BITE = WS8_L - EQT                          # 13.75 — in the block (mm)
assert SHIRT_SCREW_BITE < EQT - 2 and SHIRT_SCREW_DZ - WS8_HEAD_D / 2 > 60 / 2 + 5 and min(SHIRT_CLEAT_W - SHIRT_SCREW_YD, SHIRT_CLEAT_H / 2 - SHIRT_SCREW_DZ) >= 2 * WS8_D, "RP3: tip in one ply / clear of the 60mm bracket / edge distance"

# ── #29 pump-flex run supports — two 18mm ply boards on the corridor SIDE walls ──────────────
# Each board fills the WINDOW between the front and rear side-posts (X FRONT_X+S..BACK_X), recessed
# FLUSH with the posts' wall-side face (rear-panel method), carried on 4 welded steel L-brackets
# (one leg welded to each post inner face, landing leg behind the ply → ply bolts to it).  The
# pump risers on that wall P-clip to the board.  FAR (film-plane side): DV-01 recycle + P-02
# discharge + P-01→ACC-01.  NEAR: P-02 suction (BV-03 mid) + P-05 inlet.
SB_X0, SB_X1 = FRONT_X + S, BACK_X           # post window X (front post inner +X face → back post inner −X face)
SB_BX0 = SB_X0 + STEEL_ANGLE_T                # board −X end: butts the front bracket's screw leg (its CSK heads sit flush in the leg)
SB_NEAR_Z = (270, 1080)                       # near board Z extent — top raised to back BV-14's upper clip; bottom down to under the IBC-3 tee (Z290) so the lower Brown riser legs clip to it; tabs auto-relocate to z0+35 / z1-35
SB_FAR_Z  = SB_NEAR_Z                          # far board Z extent — the same size as the near board (one cut); tabs auto-relocate to z0+35 / z1-35
SB_FAR_SLIT_R = RP + (LC_3225T27["H"] - LC_3225T27["ID"]) / 2 + 3   # 17 — the drop's P-clip loop + 3mm
SB_FAR_NOTCH = (PXC - SB_FAR_SLIT_R, PXC + SB_FAR_SLIT_R, ACC_PZ - RP - 12, _piz("P-01") + RP + 12)   # far board CLOSED slit: the
#   P-01 → ACC-01 drop stands one elbow off ACC-01's IN port (Yd1296), 8mm into the board line, so it passes through the slit;
#   the strip below it (from the board foot) ties the two halves together.  The drop takes NO P-clip: a clip's screw
#   (HOLE_C off the pipe CL) would land ~5mm off the slit edge; the 394mm drop is held by its P-01 OUT and ACC-01 IN
#   elbows, under the 500mm unsupported-span limit
P05_LIFT_X, P05_CROSS_Z = 4900, 450   # P-05 inlet riser: rise before the pump column (the Blue trunk drops at X=PXC from Z383 to Z200)

# ── 5mm ply-board CUT sizes (single source for every consumer: this model, the cut sheet, panel_layout).
#    The board shrinks DOWN into its opening (frame/openings unchanged); positions stay on the opening edge.
def _r5dn(v): v = round(v); return v - v % 5
YW_CUT = CPANEL_W                               # 165 — rear-panel + shirt board Yd width (opening 168)
REAR_TOP_Z = X1_CROSS_Z - RP - CPANEL_TOP_CLEAR                # rear panel top: just under the X1 crossing, which passes over it (no hole); the Cct-C
#   busbar mounts on its front face above the pump shirt (top PANEL_TOP_Z), and P-03 -> X4 gets a full hole (at the X4 port height)
PH_CUT = CPANEL_H                              # rear-panel board height
assert YW_CUT == _r5dn((YD_FAR - S) - (YD_NEAR + S)) and PH_CUT == _r5dn(REAR_TOP_Z - CPANEL_Z0), "CPANEL_W / CPANEL_H drifted from the board openings"
BW_CUT = _r5dn(int(SB_X1 - SB_X0 - 2 * STEEL_ANGLE_T))   # 385 — pump-run board X length, between the two brackets' screw legs
SB_NEAR_NOTCH = (PXC - RP - 12, SB_BX0 + BW_CUT, SB_NEAR_Z[0], 480)   # (x0, x1, z0, z1) — bottom +X corner notched around the ACC-01 Blue outlet drop (X=PXC); open to the board's +X end
# Riser planes — the pipe back sits ~2.5mm off each board's corridor face (RP + gap), i.e. flush on it.
# PORT-TURN planes: every run off a corridor pump port turns ONE elbow radius out of the port tip (the
# elbow sits right on the port; the flex jumper moves to the first straight leg AFTER the turn).  The
# side-board riser planes ARE these planes — 5.5mm (near) / 4.5mm (far) off the board faces, the most the pump column allows
# (board faces 234mm apart; pump + 2 ports + adapters 160mm).  EXCEPTION to the 18mm clip standoff: SB_FLUSH_OK.
PORT_ELBOW       = 2 * RP                              # 21 — 90° elbow centerline radius = its tangent length
PORT_TURN_YD_IN  = PIY - PORT_ADAPTER_L - PORT_ELBOW   # 1080 — IN-side (−Yd) turn plane
PORT_TURN_YD_OUT = POY + PORT_ADAPTER_L + PORT_ELBOW + 1   # 1283 — OUT-side (+Yd) turn plane (+1 so the DV-01
#   recycle riser, which turns onto this plane from DV-01 at Yd1241, also gets two full elbow tangents)
SB_RISER_YD_FAR  = PORT_TURN_YD_OUT    # far risers, 5.5mm off the far board
SB_RISER_YD_NEAR = PORT_TURN_YD_IN     # near risers, 5.5mm off the near board
SB_FLUSH_OK = True                     # side-board clips: 5.5mm block (pump-column limit), not 18mm
LOW_SPINE_YD0 = IBC4_DRAW_YD - (SB_RISER_YD_NEAR - YD_NEAR - EQT) - EQT   # LOWER drain-riser spine −Yd face: on the near side of
#   the risers so its +Yd face sits flush under their clips (tabs on nylon washers, as the side boards)
LOW_SPINE_X = (BACK_X + EQT + STEEL_ANGLE_T + 1, ov.IBC_COL_X + 880)   # from just behind the near rear-panel brackets' upstands (on the
#   panel's back face, Yd to 1122) to just past the waste line's turn into IBC-4; the cleats bridge the gap to the panel
LOW_SPINE_CLEAT_Z = (295, 1450)                     # two cleats tie it to the rear panel's back face, both clear of the near
#   rear-panel brackets (Z410-470 / 950-1010 / 1590-1650), whose upstands sit on the same face
X1_TEE_Y = COL_R                     # 1241 — X1 run + riser on the X-port lane, flush (nylon washers) to the upper spine's far face with
#   P-05→X3 / P-03→X4; CV-1 (fatter than the pipe) sits in the spine's top-edge notch
X1_OVER_YD = YD_FAR - EQT - (RP + (LC_3225T27["H"] - LC_3225T27["ID"]) / 2)   # 1284 — the X1 crossing's lane: its clip loop flush
#   on the far-upper board's corridor face (tabs down onto the board, the run rides just over its top), clear of the draw IBC-2 riser
X1_OVER_CLIP_XS = (5060, 4985)      # X1 crossing clips on the far-upper board face, clear of both step elbows
X1_TAB_CLIP_X = 5165                # X1 run clip on the upper spine's riser tab, between the rear panel and the riser
X1_SPINE_CLIP_XS = (5300, 5480, 5735)   # X1 run clips on the upper spine: either side of CV-1 and toward the rise
MOUTH_SPINE_YD0 = GAP_CORR_Y + (SB_RISER_YD_NEAR - YD_NEAR - EQT)   # board −Yd (clip) face — flush like the side boards (tabs on nylon washers), keeping DV-01's handle clear
SPINE_FAR_FLUSH_OK = True              # spine +Yd face only: COL_R is fixed by the pump-port turn, so its clips get 6.5mm shims, not 18mm
BV02_YD = PORT_TURN_YD_IN              # BV-02/BV-07 suction risers — also the 3D callout anchor
# IBC-3 draw: a dip tube in the cap's outer port → under the upper pallet → into the corridor above the near board →
# down the near-board plane through BV-14 → a 90° jog −X (clear of BV-03) → down → +X into a tee at the foot of the
# P-02 riser (branch up to P-02, run +X to P-05).  The entry X sits between the DV-01 recycle (X4760) and the
# P-02 riser (X4835); the lower riser X clears the front upright.
IBC3_DRAW_X, IBC3_LOW_X, IBC3_JOG_Z = 4790, 4745, 700
IBC3_CAP_EXIT_X = 5400                # the draw leaves the cap +X, clear of the cap rim, so it never crosses the recycle (Yd642)
IBC3_DIP_YD = 975                     # the draw runs -X at STACK_IN_Z along this lane, inside the corridor face
IBC3_DOSE_HOLE = (4780, ib.BROWN_IBC_Y + 254, IBC_Z0_BOT + IBC_BOTTLE_TOP_Z)   # citric-acid dosing hole: bottle top at the walkway
#   (−X) edge, wall half (clear of the recycle Yd642 and the draw Yd975); ½in drilled, closed with a 9277K33 cork
BV01_Z, BV03_Z = 960, 600            # BV-01 (P-01 suction, on its stand-off lane above the board turn) / BV-03 (P-02 suction, lever clear below the 1in IBC-3 draw's Z700 jog elbow) on the near board
VALVE_STANDOFF_YD = SB_RISER_YD_NEAR + round(2 * PVC40_EL90_H["1/2"] + 5)   # BV-01 / BV-03 stand off the near board here (operator access): two 1/2in elbow hubs + 5mm between
BV01_TURN_Z = PSTACK["P-01"] + PVB_H - 18 + round(2 * PVC40_EL90_H["1/2"] + 5)   # the step off the board, one elbow-to-elbow gap above the P-01 suction run
_VALVE_JOG = round(BV_SMC250["L"] / 2 + PVC40_EL90_H["1/2"] + 5)   # 70 — valve center to the elbow beside it on a riser
BV03_JOG_Z = (BV03_Z - _VALVE_JOG, BV03_Z + _VALVE_JOG)   # BV-03 stands off on a short jog: off the board below it, back on above
VALVE_CLIP_OFF_H = round(BV_SMC250["L"] / 2 + 26)   # 59 — riser clips straddling a 1/2in valve clear its body ends
# BV-02 / BV-07 sit as LOW on their riser as the clip below them allows (on straight pipe above the riser-foot elbow),
# for hand room between the lever and the inlet elbow above.
BV02_Z = _piz("P-05") - 123     # 1379
BV07_Z = X4_WRAP_Z + 78        # its lower clip on straight pipe above the riser-foot elbow
BV14_Z = 995                          # clips at BV14_Z ± VALVE_CLIP_OFF, both on the near board (top Z1080)
IBC3_TEE = (4835, PORT_TURN_YD_IN, ov.IBC_PALLET_H + 140)   # (4835,1080,290) — foot of the P-02 riser; X clears BV-14's union nut
SB_NEAR_TEE_NOTCH = (IBC3_TEE[0] - TEE40_HALF["HALF"] - 3, IBC3_TEE[0] + TEE40_HALF["HALF"] + 3, SB_NEAR_Z[0],
                     IBC3_TEE[2] + TEE40_HALF["H"] + 3)   # near board's bottom edge notched round the IBC-3 draw tee: its socket
#   cuffs (R = RP + 9) reach ~4mm past the board's corridor face, the run 2.5mm off it
# Drain-pump switches S-05 (P-05) / S-03 (P-03) — IP68 toggles in sealed boxes on the near-upper board, each beside its
# suction valve (they operate together): +X of the BV riser, level with BV-02 / BV-07, clear of their handles (which close toward −X).
from tbs_constants import (DSW_BOX_W as DSW_W, DSW_BOX_H as DSW_H, DSW_BOX_D as DSW_D, TOGGLE_BUSH_D, TOGGLE_BUSH_L,
                           TOGGLE_D, TOGGLE_L, DSW_GLAND_OD, DSW_GLAND_L, DSW_GLAND_INSET)
DSW_X = SB_X0 + 86                                     # box −X edge, 86 from the near-upper board's −X edge (clear of the BV riser P-clip X4799; pump bodies start X4953)
DSW_Z0 = {"P-05": 1380, "P-03": 1765}                  # box bottom Z — level with BV-02 (Z1417) / BV-07 (Z1792)
# Both cables enter through the two bottom-face glands; the one that runs HIGHER under the box takes the +X gland, so the two
# never cross. P-05's line arrives from above (upper), P-03's from below (lower).
DSW_UPPER = {"P-05": "line", "P-03": "load"}
DSW_RUN_DZ = (30, 50)                                  # upper / lower cable run depth below the gland mouths (lower clears BV-15's handle)
DSW_PANEL_Z = {"P-05": 1445, "P-03": 1615}             # where each line crosses the shirt + rear panel (S-03's runs under the X4 wrap at Z1700)
DSW_CABLE_YD = 1085                                   # switch-cable lane, in front of the board
DSW_CABLE_X = SHIRT_X - 11.5                         # vertical lane between the pump backs and the shirt face
DSW_LOAD_YD = 1165                                    # load-lead vertical lane behind the pumps
DSW_LINE_YD = {"P-05": CTR_Y + 20, "P-03": CTR_Y + 32}   # line-lead lanes off the dist block, clear of the feed drop at CTR_Y


def dsw_gland_x(pump, cable):
    """X of the bottom-face gland a drain-switch cable ('line' / 'load') enters through."""
    upper = DSW_UPPER[pump] == cable
    return DSW_X + (DSW_W - DSW_GLAND_INSET if upper else DSW_GLAND_INSET)


def drain_pump_switches():
    """S-05 / S-03: McMaster 3831N13 box on the near-upper board, 8002K71 toggle out of the cover, 2 M20 glands underneath."""
    p = []
    face = YD_NEAR + EQT
    for pump, sw in (("P-05", "S-05"), ("P-03", "S-03")):
        z0 = DSW_Z0[pump]
        cx, cz, lid = DSW_X + DSW_W / 2, z0 + DSW_H / 2, face + DSW_D
        p.append(draw.ruby_box(f"{sw} drain-pump switch box ({pump})", DSW_X, face, z0, DSW_W, DSW_D, DSW_H, color="#8A8F94"))
        p.append(draw.ruby_cylinder(f"{sw} toggle bushing ({pump})", cx, lid, cz, TOGGLE_BUSH_D / 2, TOGGLE_BUSH_L, color="#B8BCC0", axis="y"))
        p.append(draw.ruby_cylinder(f"{sw} toggle ({pump})", cx, lid + TOGGLE_BUSH_L, cz, TOGGLE_D / 2, TOGGLE_L, color=draw.C_VALVE, axis="y"))
        for cable in ("line", "load"):
            p.append(draw.ruby_cylinder(f"{sw} cable gland ({cable}, {pump})", dsw_gland_x(pump, cable), DSW_CABLE_YD, z0 - DSW_GLAND_L,
                                        DSW_GLAND_OD / 2, DSW_GLAND_L, color="#2C2C2C"))
    return p


def port_jumper(p, nm, wps):
    """Braided flex jumper on the first straight leg AFTER the port turn that is long enough to carry
    one between its two elbows' tangent points.  `wps` = the run's waypoints ordered FROM the port."""
    V = [tuple(map(float, q)) for q in wps]
    for i in range(1, len(V) - 1):
        a, b = V[i], V[i + 1]
        L = math.dist(a, b)
        tb = PORT_ELBOW if i + 1 < len(V) - 1 else 0.0       # the leg's far end turns again unless it's the run end
        if L - PORT_ELBOW - tb >= 30:
            u = [(b[k] - a[k]) / L for k in range(3)]
            s0 = tuple(a[k] + u[k] * PORT_ELBOW for k in range(3))
            s1 = tuple(b[k] - u[k] * tb for k in range(3))
            _flex_jumper(p, nm, s0, s1, None, start=2, maxlen=24)
            return
DV01_CX = 4775                                 # 3W-DV-01 center X (pinhole module places it)
DV01_RECYCLE_X = DV01_CX + DV_SMC639["RUN_L"] / 2 + MA_4880K61["L"] - MA_4880K61["THR_ENG"] + 2 * RP + 1   # recycle riser: its elbow clears the +X port's male adapter
SB_FAR_RISERS_X  = (DV01_RECYCLE_X, 4900, PXC)   # DV-01 recycle · P-02 discharge · P-01→ACC-01 (rises at the pump column X)
RISER_Z_SPAN = {PXC: (ACC_PZ, PSTACK["P-01"] + PVB_H - 18)}   # P-01→ACC-01 riser runs DOWN from the P-01 OUT to ACC-01 IN
#   index 0 is the DV-01 recycle riser (DV01_RECYCLE_X)
SB_NEAR_RISERS_X = (IBC3_TEE[0], 5070)        # P-02 suction · P-05 inlet
SB_FAR_CLAMP_Z   = (480, 740, 960)            # 3 clamp rows (far) — 3rd added on the raised board section for more riser support
SB_NEAR_CLAMP_Z  = (560, 820, 960)            # 3 clamp rows (near) — 3rd added above the dropped BV-01/BV-03 valves for more riser support
C_CLIP = "#55575e"                            # cushioned P-clip strap


def acc_band_clamp(nm, cx, cy, zc, toward_deg):
    """A worm-drive band clamp round an accumulator body at height zc. It leaves the body on the backing side
    (toward_deg, plan angle) where it threads through a slot behind the body, within the cradle's width."""
    gap = 2 * math.degrees(math.asin((ACC_CRADLE_W / 2 - 4) / ACC_R))
    return draw.ruby_arc_wall(nm, cx, cy, ACC_R + HOSE_CLAMP_BAND_T, HOSE_CLAMP_BAND_T, HOSE_CLAMP_BAND_W, toward_deg, gap,
                              z0=zc - HOSE_CLAMP_BAND_W / 2, color=draw.C_STEEL)


def loop_clamp(rp):
    """The McMaster loop clamp for a line of radius rp: 3225T27 (1/2in pipe), 3225T251 (3/4in), 3225T34 (1in pipe, 1in hose)."""
    return LC_3225T27 if rp < 12 else LC_3225T251 if rp < 15 else LC_3225T34


def clip_on_block(nm, cx, cz, face_y, pipe_y, vertical, rp=RP, foot=40, flush_ok=False, tab=1, face_axis="y"):
    """A pipe loop clamp (loop_clamp(rp), at its drawing size) on a ply-offcut standoff block: the cushioned loop
    wraps the pipe, its tab lies flat on the block and screws into it; the block fills from the backing face to the
    loop's outside.  The backing face is a Yd plane (face_axis "y": `cx` = the pipe's X, `face_y`/`pipe_y` = Yd) or an
    X plane (face_axis "x": `cx` = the pipe's Yd, `face_y`/`pipe_y` = X).  The tab runs along the face off a vertical
    pipe (`vertical` = along Z), along Z off a horizontal one (running along the face), on the `tab` side (+1 / -1).
    Refuses a pipe closer than CLIP_SHIM to its face unless `flush_ok` (a documented exception)."""
    if not flush_ok and abs(pipe_y - face_y) - rp < CLIP_SHIM - 0.5:
        raise ValueError(f"{nm}: pipe {abs(pipe_y - face_y) - rp:.1f}mm off its face — "
                         f"the clip standoff rule needs >= {CLIP_SHIM}mm")
    hx = "x" if face_axis == "y" else "y"          # the in-face horizontal axis

    def w(h, n, z):                                # (in-face horizontal, face normal, Z) -> world (x, y, z)
        return (h, n, z) if face_axis == "y" else (n, h, z)

    def box(name, h0, n0, z0, dh, dn, dz, color):
        x0, y0, zz = w(h0, n0, z0); sx, sy, sz = w(dh, dn, dz)
        return draw.ruby_box(name, x0, y0, zz, sx, sy, sz, color=color)
    c = loop_clamp(rp)
    s = 1 if pipe_y > face_y else -1
    ro = rp + (c["H"] - c["ID"]) / 2               # loop outside radius on this pipe
    mount = pipe_y - s * ro                        # the tab's face (the loop's outside, toward the backing)
    reach = c["HOLE_C"] + c["HOLE"] / 2 + 4        # block runs past the screw hole
    out = []
    n0, n1 = sorted((face_y, mount))
    if 0.5 < n1 - n0 <= 2 * WASHER_90295A218["T_MAX"]:   # too thin for ply: nylon washers on the screw instead
        nw = 1 if n1 - n0 <= WASHER_90295A218["T_MAX"] + 0.5 else 2
        hu = (cx + tab * c["HOLE_C"], cz) if vertical else (cx, cz + tab * c["HOLE_C"])
        for k in range(nw):
            x_, y_, z_ = w(hu[0], n0 + k * (n1 - n0) / nw, hu[1])
            out.append(draw.ruby_cylinder(nm + f" spacer washer {k + 1} (nylon, 90295A218)", x_, y_, z_,
                                          WASHER_90295A218["OD"] / 2, (n1 - n0) / nw, color="#EDE8DA",
                                          axis="y" if face_axis == "y" else "x"))
    elif n1 - n0 > 0.5:
        ext = foot / 2 + max(foot / 2, reach)
        lo = -foot / 2 if tab > 0 else foot / 2 - ext
        if vertical:
            out.append(box(nm + " shim block (ply offcut)", cx + lo, n0, cz - foot / 2, ext, n1 - n0, foot, draw.C_PLY))
        else:
            out.append(box(nm + " shim block (ply offcut)", cx - foot / 2, n0, cz + lo, foot, n1 - n0, ext, draw.C_PLY))
    # the clamp as ONE piece: a P-shaped profile (the loop round the pipe + the flat tab on the block) pushed out to
    # the band width along the pipe.  (u, v): u along the tab (its `tab` side), v along the face normal away from
    # the backing; the loop's backing-side tangent is the mount face.
    tl = c["L"] - c["H"] / 2                       # tab reach past the loop center
    vt = -ro + 2 * c["T"]                          # the tab's pipe-side face
    ui = math.sqrt(max(ro * ro - vt * vt, 0.0))
    th0, n = math.atan2(vt, ui), 24
    prof = [(tl, -ro), (tl, vt)] + [(ro * math.cos(th0 + (1.5 * math.pi - th0) * k / n),
                                     ro * math.sin(th0 + (1.5 * math.pi - th0) * k / n)) for k in range(n + 1)]
    ax = "z" if vertical else hx                   # extrusion = the pipe axis

    def world(u, v):                               # (u, v) -> world (x, y, z) at the clip center
        h_, z_ = (cx + tab * u, cz) if vertical else (cx, cz + tab * u)
        return w(h_, pipe_y + s * v, z_)
    P = [world(u, v) for u, v in prof]
    keep = [k for k in range(3) if k != "xyz".index(ax)]    # ruby_prism's profile axes, ascending
    base = (cz if vertical else cx) - c["W"] / 2
    out.append(draw.ruby_prism(nm, [(q[keep[0]], q[keep[1]]) for q in P], base, c["W"], color=C_CLIP, axis=ax))
    return "\n".join(out)

# Drilled clearance holes through the corridor ply (module-level so the cut sheet counts them).
HOLE_R_PIPE, HOLE_R_CABLE = RP + 3, 7
RPH, CBH = HOLE_R_PIPE, HOLE_R_CABLE
SHIRT_HOLES = [(COL_R, 1502, RPH),    # P-05 -> X3 end-wall port
               (IBC4_DRAW_YD, X4_WRAP_Z, RPH),    # X4 Waste (P-03) pickup
               (CTR_Y, 1030, CBH),   # Cct-C branch -> P-02 (power cable)
               (DSW_LINE_YD["P-05"], DSW_PANEL_Z["P-05"], CBH),   # Cct-C line -> S-05
               (DSW_LINE_YD["P-03"], DSW_PANEL_Z["P-03"], CBH),   # Cct-C line -> S-03
               (CTR_Y, 705, CBH)]    # Cct-C pump bus (P-01 elbow tap)
REAR_HOLES = [(DV01_WASTE_YD, MOUTH_WASTE_Z, RPH),      # DV-01 -> IBC-4 merge
              (ov.RWK_RIBBON_NOTCH_YDS[2], WASTE_PANEL_Z, RPH),   # DV-02 waste -> IBC-4
              (COL_R, 1502, RPH),     # P-05 -> X3 end-wall port
              (COL_R, EXT_DRAIN_4_H, RPH),     # P-03 -> X4 end-wall port (drops in the chase first)
              (IBC4_DRAW_YD, X4_WRAP_Z, RPH)]     # X4 Waste (P-03) pickup
#   (the Cct-C cables run down the shirt/rear-panel chase from the busbar on the rear panel's front face, so they
#   pass through the shirt only)

def valve_riser(tag, x, z):
    """Ply riser block (18mm offcuts) from the near board face out to a stand-off valve's lugged body (SMC 250,
    handle −X), so the valve bears on the board."""
    b, y0 = BV_SMC250, YD_NEAR + EQT
    return draw.ruby_box(f"{tag} ply riser block (18mm ply offcuts)", x - b["BLK_UP"], y0, z - b["L"] / 2,
                         b["BLK_UP"] + b["BLK_DN"], VALVE_STANDOFF_YD - b["BLK_W"] / 2 - y0, b["L"], color=draw.C_PLY)


def board_valves():
    """Valves that sit in front of a side support board: (side, tag, x, z, flow axis, size). Each gets a
    through-notch in its board (the 1in union nut and the 1/2in valve's lugged center block are wider than the riser's standoff), and no riser clip lands on it."""
    return [("near", "BV-14", IBC3_DRAW_X, BV14_Z, "z", "1/2"),
            ("near-upper", "BV-02", BV_FWD_X, BV02_Z, "z", "1/2"),
            ("near-upper", "BV-07", BV_FWD_X, BV07_Z, "z", "1/2"),
            ("near-upper", "BV-15", BV15_X, X4_WRAP_Z, "x", "1/2")]


def _valve_window(x, z, axis, size, pad=5):
    if size == "1":
        a, r = BV_367G78["L"] / 2 + pad, BV_367G78["D_NUT"] / 2 + pad
    else:
        d = BV_SMC250
        a, r = d["L"] / 2 + pad, math.hypot(d["BLK_W"] / 2, d["BLK_UP"]) + pad
    return (x - r, x + r, z - a, z + a) if axis == "z" else (x - a, x + a, z - r, z + r)


def board_cutouts(side):
    """The routed valve windows (x0, x1, z0, z1) in one side board, clipped to it; overlapping windows merge into
    one opening (a single routed pocket)."""
    z0, z1 = {"far": SB_FAR_Z, "near": SB_NEAR_Z, "near-upper": SB_NEAR_UP_Z, "far-upper": SB_FAR_UP_Z}[side]
    x0, x1 = SB_BX0, SB_BX0 + BW_CUT
    win = [(max(a, x0), min(b, x1), max(c, z0), min(d, z1)) for a, b, c, d in
           (_valve_window(vx, vz, ax, sz) for sd, _, vx, vz, ax, sz in board_valves() if sd == side)
           if b > x0 and a < x1 and d > z0 and c < z1]
    if side == "near":
        win += [SB_NEAR_NOTCH, SB_NEAR_TEE_NOTCH]
    if side == "far":
        win.append(SB_FAR_NOTCH)
    merged = True
    while merged:
        merged = False
        for i in range(len(win)):
            for k in range(i + 1, len(win)):
                a, b = win[i], win[k]
                if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                    win[i] = (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]))
                    del win[k]; merged = True
                    break
            if merged:
                break
    # routed to whole mm from the board's −X edge + its bottom, rounded outward so the valve clearance is kept
    return [(x0 + math.floor(a - x0), x0 + math.ceil(b - x0), math.floor(c), math.ceil(d)) for a, b, c, d in win]


def lower_spine(part="all"):
    """The LOWER drain-riser spine: an 18mm ply board on the near side of the IBC-4 draw riser + the single waste riser,
    cleated to the rear panel's back face; both risers and the waste line's run toward IBC-4 clip flush to its +Yd face.
    Only one face carries clips, so it is fitted and clipped from the corridor before IBC-4 goes in.
    part = "all" | "boards" | "clips", as rear_panel()."""
    (x0, x1), (z0, z1), y0 = LOW_SPINE_X, LOW_SPINE_Z, LOW_SPINE_YD0
    face = y0 + EQT
    p = []
    if part in ("all", "boards"):
        p.append(draw.ruby_box("Drain-riser lower spine (18mm ply)", x0, y0, z0, x1 - x0, EQT, z1 - z0, color=draw.C_PLY))
        for cz in LOW_SPINE_CLEAT_Z:
            p.append(draw.ruby_box("Drain-riser lower spine cleat (18mm ply)", BACK_X + EQT, y0 - EQT, cz, SPINE_CLEAT_W, EQT, 100, color=draw.C_PLY))
    for rx, zb, zt in () if part == "boards" else ((IBC4_DRAW_X, STACK_IN_Z, z1), (MERGE4[0], z0, WASTE_ENTRY_Z)):
        for frac in (0.25, 0.75):
            p.append(clip_on_block("Spine riser P-clip", rx, int(zb + (zt - zb) * frac), face, IBC4_DRAW_YD, True, flush_ok=True))
    return "\n".join(p)


def mouth_spine():
    """The corridor-mouth spine board: the DV-01 waste (Z235) and ACC-01 Blue outlet (Z200) crossings clip to its
    −Yd face; on the floor-anchor sub-plate, cleated to the rear panel at +X; P-02→ACC-02 passes through its hole."""
    (x0, x1), (z0, z1), y0 = MOUTH_SPINE_X, MOUTH_SPINE_Z, MOUTH_SPINE_YD0
    p = [draw.ruby_box("Mouth spine board (18mm ply)", x0, y0, z0, x1 - x0, EQT, z1 - z0, color=draw.C_PLY,
                       holes=[(MOUTH_RECYCLE_X, MOUTH_RECYCLE_Z, RPH)], hole_axis="y"),
         draw.ruby_box("Mouth spine rear cleat (18mm ply)", x1 - MOUTH_CLEAT[0], y0 + EQT, 150, MOUTH_CLEAT[0], EQT, MOUTH_CLEAT[1], color=draw.C_PLY)]
    for cx, cz, tb in MOUTH_CLIPS:
        p.append(clip_on_block("Mouth spine P-clip", cx, cz, y0, GAP_CORR_Y, False, tab=tb, flush_ok=SB_FLUSH_OK))
    for cx in MOUTH_WASTE_CLIP_XS:   # the DV-02 waste run passes the board's +Yd face
        p.append(clip_on_block("Mouth spine P-clip (DV-02 waste)", cx, WASTE_PANEL_Z, y0 + EQT, ov.RWK_RIBBON_NOTCH_YDS[2], False, flush_ok=SB_FLUSH_OK))
    return "\n".join(p)


SB_SIDES = ("far", "near", "near-upper", "far-upper")   # the pump-run support boards, in build order
SB_BRK_H = 50                                            # L-bracket height (a 50mm length of 1×1×3/16 angle)


def _sb_clip(name, line, fluid, x, z, face, pipe, vertical, **kw):
    return dict(name=name, line=line, fluid=fluid, x=x, z=z, face=face, pipe=pipe, vertical=vertical, kw=kw)


def support_board_specs():
    """The pump-run support boards as plain data — the ONE list the 3D (support_boards) is built from and the 2D
    (support detail, plywood cut sheet) and the BOM check read.  Per board: side, wall Yd + direction, the ply's Yd
    origin / back / corridor face, display name + cut-list tag, X and Z extent, cut width + thickness, routed cutouts, L-brackets
    [(post X, direction, center Z)], and its P-clips: `clips` (the riser clamp rows), `extra_clips` (the rest
    support_boards() builds) and `run_clips` (built with their pipe run in plumbing()), each
    dict(name, line, fluid, x, z, face, pipe, vertical, kw) — the line it holds ("blue" / "brown" / "waste") + the
    clip_on_block() arguments."""
    specs = []
    for side, wall_yd, ddir, (z0, z1), ryd, risers_x, clamp_z, line_of in (
            ("far",  YD_FAR,  -1, SB_FAR_Z,  SB_RISER_YD_FAR,  SB_FAR_RISERS_X,  SB_FAR_CLAMP_Z,
             lambda rx, cz: dict(zip(SB_FAR_RISERS_X, (("DV-01 recycle", "brown"), ("P-02 discharge", "brown"),
                                                        ("P-01 → ACC-01", "blue"))))[rx]),
            ("near", YD_NEAR, +1, SB_NEAR_Z, SB_RISER_YD_NEAR, SB_NEAR_RISERS_X, SB_NEAR_CLAMP_Z,
             lambda rx, cz: dict(zip(SB_NEAR_RISERS_X, (("P-02 suction", "brown"), ("P-05 inlet", "brown"))))[rx]),
            # UPPER near board — two X4898 segments: BV-02 (P-05) Z1321-1481 + BV-07 (P-03) Z1721-1881.
            # 2 clip rows land on EACH segment (the 240mm gap between them carries no pipe).
            ("near-upper", YD_NEAR, +1, SB_NEAR_UP_Z, SB_RISER_YD_NEAR, (BV_FWD_X,),
             tuple(z + o for z in (BV02_Z, BV07_Z) for o in (-VALVE_CLIP_OFF_H, VALVE_CLIP_OFF_H)),
             lambda rx, cz: ("BV-02 riser (P-05 suction)", "brown") if cz < (BV02_Z + BV07_Z) / 2 else ("BV-07 riser (P-03 suction)", "waste")),
            ("far-upper", YD_FAR, -1, SB_FAR_UP_Z, None, (), (), None)):
        face_yd = wall_yd - EQT if ddir < 0 else wall_yd + EQT   # ply CORRIDOR face (clips attach here)
        wins = board_cutouts(side)
        brackets = []
        for px, xdir in ((SB_X0, +1), (SB_X1, -1)):        # front / back post inner face
            for bz in (z0 + 35, z1 - 35):
                if side == "far-upper" and bz < SB_FAR_UP_BRK_Z0:
                    bz = SB_FAR_UP_BRK_Z0
                if side == "near" and SB_NEAR_NOTCH[0] <= px and bz < SB_NEAR_NOTCH[3]:
                    bz = SB_NEAR_NOTCH[3] + 35          # back post: the board starts above the notch
                brackets.append((px, xdir, bz))
        # riser P-clips — one per riser at each clamp row, bridging the riser back to the board face
        clips = []
        for rx in risers_x:
            z_lo, z_hi = RISER_Z_SPAN.get(rx, (-1e9, 1e9))
            for cz in clamp_z:
                on_valve = any(wx0 - 20 < rx < wx1 + 20 and wz0 - 12 < cz < wz1 + 12 for wx0, wx1, wz0, wz1 in wins)
                on_jog = rx == IBC3_TEE[0] and BV03_JOG_Z[0] - 25 <= cz <= BV03_JOG_Z[1] + 25   # off the board there
                if z_lo + 25 <= cz <= z_hi - 25 and not on_valve and not on_jog:   # only where the riser runs, never on a valve
                    clips.append(_sb_clip(f"Riser P-clip ({side})", *line_of(rx, cz), rx, cz, face_yd, ryd, True, flush_ok=SB_FLUSH_OK))
        name, tag = {"far": ("far-lower", "far"), "near": ("near-lower", "near-lo"),
                     "near-upper": ("near-upper", "near-hi"), "far-upper": ("far-upper", "far-hi")}[side]
        specs.append(dict(side=side, name=name, tag=tag, wall_yd=wall_yd, ddir=ddir, by=wall_yd - EQT if ddir < 0 else wall_yd,
                          back_yd=wall_yd, face_yd=face_yd, x=(SB_BX0, SB_BX0 + BW_CUT), z=(z0, z1), w=BW_CUT, t=EQT,
                          cutouts=wins, brackets=brackets, risers_x=tuple(risers_x), clamp_z=tuple(clamp_z),
                          clips=clips, extra_clips=[], run_clips=[]))
    sb = {s["side"]: s for s in specs}
    # near board also backs the IBC-3 draw riser: BV-14 straddled at BV14_Z ± 50, one more row on the upper leg,
    # one on the lower leg below the −X jog
    for line, rx, cz in (("IBC-3 draw", IBC3_DRAW_X, 820), ("IBC-3 draw", IBC3_DRAW_X, BV14_Z - VALVE_CLIP_OFF),
                         ("IBC-3 draw", IBC3_DRAW_X, min(BV14_Z + VALVE_CLIP_OFF, SB_NEAR_Z[1] - SB_CLIP_SCREW_EDGE_MIN)), ("IBC-3 draw", IBC3_LOW_X, 560),
                         ("IBC-3 draw", IBC3_LOW_X, 410), ("P-02 suction", IBC3_TEE[0], 410),
                         ("P-05 inlet", P05_LIFT_X, 370)):   # lower legs, on the extended board under BV-03's jog
        sb["near"]["extra_clips"].append(_sb_clip("Riser P-clip (near, IBC-3 draw)", line, "brown", rx, cz, YD_NEAR + EQT, SB_RISER_YD_NEAR, True,
                                                  flush_ok=SB_FLUSH_OK))
    # far-upper board: the Blue valve-station risers, each on its own plane's standoff
    for lane, rx in STN_X.items():
        ryd = STN_YD[lane]
        vz = STN_VALVE_ZS.get(lane)
        zs = tuple(z for z in ((vz - VALVE_CLIP_OFF_H, vz + VALVE_CLIP_OFF_H) if vz else ())
                   if z >= SB_FAR_UP_Z[0] + 20)   # a clip below the board's foot is dropped (BV-12 sits low)
        for cz in zs + tuple(z for z in STN_CLIP_ZS if not vz or abs(z - vz) > 100):
            # tab away from a neighbor lane's valve at this height (the tab reaches ~35mm along X)
            near = [(STN_X[o] - rx, oz) for o, oz in STN_VALVE_ZS.items() if o != lane and abs(STN_X[o] - rx) < 80 and abs(oz - cz) < 70]
            if any(d > 0 for d, _ in near) and any(d < 0 for d, _ in near):   # valves both sides: step past them
                cz = (max(oz for _, oz in near) + 70) if cz > (vz or cz) else (min(oz for _, oz in near) - 70)
                near = []
            tb = -1 if any(d > 0 for d, _ in near) else 1
            if min(rx + tb * LC_3225T27["HOLE_C"] - SB_BX0, SB_BX0 + BW_CUT - rx - tb * LC_3225T27["HOLE_C"]) < SB_CLIP_SCREW_EDGE_MIN:
                tb = -tb   # a tab off the board's end would split the ply: the screw goes toward the valve instead
            sb["far-upper"]["extra_clips"].append(_sb_clip(f"Station riser P-clip ({lane})", lane, "blue", rx, cz, YD_FAR - EQT, ryd, True, tab=tb))
    for cx in X1_OVER_CLIP_XS:   # the X1 crossing on the far-upper board's face (emitted with the run, plumbing())
        sb["far-upper"]["run_clips"].append(_sb_clip("X1 crossing P-clip (far-upper)", "X1 fill", "blue", cx, X1_CROSS_Z, YD_FAR - EQT, X1_OVER_YD, False,
                                                     tab=-1, flush_ok=True))
    # near-upper board also backs two HORIZONTALS: P-05-inlet brown (Z1300) + P-03 grey (Z1902)
    for line, fluid, hx, hz in (("P-05 inlet", "brown", PXC - 24, 1300), ("P-05 inlet", "brown", PXC + 36, 1300),
                                ("P-03 suction", "waste", PXC - 39, 1902)):
        sb["near-upper"]["extra_clips"].append(_sb_clip("Horizontal P-clip (near-upper)", line, fluid, hx, hz, YD_NEAR + EQT, SB_RISER_YD_NEAR, False, flush_ok=SB_FLUSH_OK))
    for s in specs:
        bad = [f"{c['name']} at ({c['x']:.0f}, {c['z']:.0f}): {d:.1f}mm" for c in s["clips"] + s["extra_clips"] + s["run_clips"]
               for d in [sb_clip_edge(s, c)] if d < SB_CLIP_SCREW_EDGE_MIN]
        if bad:
            raise ValueError(f"{s['name']} board: P-clip screw under {SB_CLIP_SCREW_EDGE_MIN}mm from an edge — " + "; ".join(bad))
    return specs


def sb_clip_hole(c):
    """(X, Z) of a support-board P-clip's screw hole: the clamp tab's hole, HOLE_C off the pipe CL on the tab side,
    exactly where clip_on_block() puts it."""
    hc = loop_clamp(c["kw"].get("rp", RP))["HOLE_C"]
    tab = c["kw"].get("tab", 1)
    return (c["x"] + tab * hc, c["z"]) if c["vertical"] else (c["x"], c["z"] + tab * hc)


def sb_clip_edge(b, c):
    """Distance from a P-clip's screw hole center to the nearest edge of its board (outline + routed windows)."""
    hx, hz = sb_clip_hole(c)
    (x0, x1), (z0, z1) = b["x"], b["z"]
    d = [hx - x0, x1 - hx, hz - z0, z1 - hz]
    for a0, a1, c0, c1 in b["cutouts"]:
        dx, dz = max(a0 - hx, 0, hx - a1), max(c0 - hz, 0, hz - c1)
        d.append(math.hypot(dx, dz))
    return min(d)


def support_boards(sides=SB_SIDES):
    """The side-wall ply run-support boards + TEK-screwed L-brackets + riser P-clips (#29), built from
    support_board_specs().

    `sides` selects which boards to emit (far / near / near-upper / far-upper) so the construction
    sequence can stage the FAR boards on a later click; defaults to all (overview/water)."""
    p = []
    L, T = STEEL_ANGLE_LEG, STEEL_ANGLE_T            # 1×1×3/16 angle leg · thickness
    sb = {s["side"]: s for s in support_board_specs() if s["side"] in sides}
    for s in sb.values():
        side, ddir, back_yd, (z0, z1) = s["side"], s["ddir"], s["back_yd"], s["z"]
        p.append(draw.ruby_box(f"Pump-run support board ({side}, 18mm ply)", SB_BX0, s["by"], z0, s["w"], s["t"], z1 - z0,
                               color=draw.C_PLY, cutouts=s["cutouts"], hole_axis="y"))   # ONE sheet, valve windows routed out
        for px, xdir, bz in s["brackets"]:
            # ONE piece of 1×1×3/16 angle: a leg flat on the post inner face (CSK thread-cutting screws, SP2) and a
            # landing leg behind the ply back face (the ply bolts to it, SP1).
            yc = back_yd + (T if ddir < 0 else -T)      # landing leg's outer face
            sy = ddir                                    # from the corner toward the ply
            prof = [(px, yc), (px + xdir * L, yc), (px + xdir * L, yc + sy * T), (px + xdir * T, yc + sy * T),
                    (px + xdir * T, yc + sy * L), (px, yc + sy * L)]
            p.append(draw.ruby_prism(f"Support L-bracket ({side}, 1×1×3/16 angle)", prof, bz - SB_BRK_H / 2, SB_BRK_H, color=draw.C_STEEL))
        for c in s["clips"]:
            p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"]))
    for side in ("near", "far", "far-upper", "near-upper"):
        if side in sb:
            for c in sb[side]["extra_clips"]:
                p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"]))
            if side == "near":
                p.append(mouth_spine())
    return "\n".join(p)


def equipment(sump_on_skid=False, boards=("far", "near", "near-upper", "far-upper")):
    """The corridor pump panel: P-01 Blue, [P-04 tray-drain], P-05 Brown-drain, P-03 Waste-drain,
    ACC-01, [SV-02 + 3W-DV-02].  (P-02 + the filters live on the pinhole wall.)  Pumps UPRIGHT.

    sump_on_skid=True (Phase 2 — water.skp): the tray-sump processing (P-04, SV-02, 3W-DV-02) is
    RELOCATED onto the filter skid, so they are OMITTED here and ACC-02 (the recycled-spray
    accumulator) drops into P-04's vacated column slot instead."""
    p = []
    pumps = [("Pump P-01 (Blue supply)", "P-01"),
             ("Pump P-05 (Brown drain)", "P-05"), ("Pump P-03 (Waste drain)", "P-03")]
    if not sump_on_skid:
        pumps.insert(1, ("Pump P-04 (Tray drain)", "P-04"))
    for label, key in pumps:
        p += pump_unit(label, PXC, CTR_Y, PSTACK[key], axis="y")
    # ACC-01 — SeaFlo SFAT-075-125-01 (0.75 L): Ø127 × 200mm overall (per component-dimension-audit).
    # Drawn like the filters/pumps: a vertical body with IN/OUT on OPPOSITE sides (IN +Yd from
    # P-01, OUT −Yd to the trunk), in line on the Blue supply.
    acc_h = ACC_BODY_H
    p.append(draw.ruby_cylinder("ACC-01 Accumulator", PXC, CTR_Y, ACC_Z0, ACC_R, acc_h, color=draw.C_ACC))
    p.append(draw.ruby_cylinder("ACC-01 head", PXC, CTR_Y, ACC_Z0 + acc_h, ACC_R + 2, ACC_CAP_H, color=CDK, axis="z"))
    for tag, sd in (("in", +1), ("out", -1)):
        y0 = (CTR_Y + ACC_R) if sd > 0 else (CTR_Y - ACC_R - 30)
        p.append(draw.ruby_cylinder(f"ACC-01 {tag} port", PXC, y0, ACC_PZ, RP, 30, color=draw.C_PIPE_FITTING, axis="y"))
    p.append(acc_band_clamp("ACC-01 band clamp (worm-drive, through 2 slots in the pump shirt)", PXC, CTR_Y,
                            ACC_Z0 + ACC_BODY_H / 2, toward_deg=0))   # body stands 2.5mm off the shirt: the band pulls it home
    if sump_on_skid:
        # P-02 (recycled-spray pump) RELOCATED from the pinhole wall to the corridor column, in P-04's
        # vacated slot — IBC-3 buffer (corridor) → P-02 → ACC-02 (on the filter skid).  Upright like the
        # rest of the column: IN −Yd (from the IBC-3 tap), OUT +Yd (to the ACC-02 cross-panel run).
        p += pump_unit("Pump P-02 (Brown recycle)", PXC, CTR_Y, PSTACK["P-04"], axis="y")
    else:
        # SV-02 sample tap — TEED off the P-04 DISCHARGE RISER low down (the +Yd lane POY+50, between
        # P-04 and P-05 at ~1100mm) out to the −X aisle for reach; spout drops for cup access.
        sv_x = PXC - 95
        sv_y = POY + 50                        # the discharge riser's Yd lane (1311) at this height
        p.append(tee("SV-02 tap tee", PXC, sv_y, SV_Z + 25, run="z", branch="x-"))
        p.append(pvc_run("SV-02 tap", [(PXC, sv_y, SV_Z + 25), (sv_x + 25, sv_y, SV_Z + 25)], RP, color=draw.C_VALVE))
        p.append(sample_valve("SV-02 sample valve", sv_x, sv_y, SV_Z, h=60))
        # 3W-DV-02 — Stage-A diverter above the stack (input underside; run to Brown −Yd / Waste +Yd)
        p.append(diverter("3W-DV-02", DV02X, CTR_Y, DV_Z, run="y", branch="z-", handle="x-", color=draw.C_VALVE))
    p.append(support_boards(sides=boards))       # #29 — side-wall ply run-support boards + L-brackets
    return "\n".join(p)


SUMP_STRAINER_Z0 = ov.PROC_TRAY_FLOOR_Z_LOW - ov.PROC_TRAY_SUMP_Z + PROC_TRAY_SHEET_T + PICKUP_STRAINER_GAP   # strainer face, just off the well floor


def sump_strainer():
    """The tray-sump pickup: a Lifegard R441008 low-profile strainer face-down in the pressed well, its spigot pushed into a
    1/2in slip coupling glued on the suction pipe end (pull it out to clean). SHARED single source for the corridor sump
    run and the pw/water.skp tray plumbing. Returns (ruby, pipe end) — the suction pipe starts at the coupling's socket bottom."""
    lg, cu, x, y, z0 = LG_R441008, COUPLING_HALF, ov.PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD, SUMP_STRAINER_Z0
    zc = z0 + lg["DISC_T"]
    rb = [draw.ruby_cylinder("Tray sump strainer grille (Lifegard R441008)", x, y, z0, lg["DISC_D"] / 2, lg["DISC_T"], color=C_PIPE_FITTING, axis="z"),
          draw.ruby_cylinder("Tray sump strainer coupling (1/2in slip)", x, y, zc, cu["D"] / 2, cu["L"], color=C_PIPE_FITTING, axis="z")]
    return "\n".join(rb), (x, y, zc + cu["L"] - cu["SOCK_DEPTH"])


def dosing_plug():
    """The 9277K33 tapered plug in IBC-3's citric-acid dosing hole, drawn as two steps of its taper (small
    end in the hole). It sits on the tote, so it rides the IBC top-caps tag, not the corridor plumbing."""
    hx, hy, hz = IBC3_DOSE_HOLE
    return "\n".join([
        draw.ruby_cylinder("IBC-3 citric-acid dosing plug (9277K33)", hx, hy, hz,
                           (IBC_DOSE_HOLE_D + IBC_DOSE_PLUG_D_TOP) / 4, IBC_DOSE_PLUG_L / 2, color="#E02020", axis="z"),
        draw.ruby_cylinder("IBC-3 citric-acid dosing plug (9277K33) top", hx, hy, hz + IBC_DOSE_PLUG_L / 2,
                           IBC_DOSE_PLUG_D_TOP / 2, IBC_DOSE_PLUG_L / 2, color="#E02020", axis="z")])


def plumbing(part="all", sump_on_skid=False, tote_side=None):
    """Stage-A tray-drain chain (P-04 → SV-02 → 3W-DV-02 → IBC-3 Brown / IBC-4 Waste) + the Blue
    supply (Blue #1 → P-01 → ACC-01 → trunk).  Routing rules: every segment is single-axis (no
    diagonals); each pump port leaves with a perpendicular −X stub; each run gets its OWN X depth
    lane so pipes never share a plane (no pipe-through-pipe); horizontal runs sit at Z levels
    clear of the pump bodies (tops ≤ 770).

    part="corridor" omits the over-walkway sump-suction line (the only run that crosses the
    walkway); part="sump" is ONLY that line + its strainer foot; "all" (default) = both, and is
    byte-identical to the original (the sump line was the first thing emitted, so it stays first)."""
    p = []
    sump = []
    def pipe(nm, wp, col, r=RP): p.append(pvc_run(nm, wp, r, color=col, ))
    # gpipe / spipe: GUARDED builders — no-op when the tray-sump chain is relocated to the skid.
    def gpipe(nm, wp, col):
        if not sump_on_skid: p.append(pvc_run(nm, wp, RP, color=col))
    def spipe(nm, wp, col):
        if not sump_on_skid: sump.append(pvc_run(nm, wp, RP, color=col))
    def pin(k):  return (PXC, PIY, _piz(k))              # IN  tip (−Yd manifold side)
    def pout(k): return (PXC, POY, _piz(k))             # OUT tip (+Yd manifold side)
    # ── #29 — braided ½" flex jumper on BOTH ports of every corridor pump (vibration isolation, 2026-08-07).
    #    A short corrugated jumper de-couples each pump from the rigid PVC run so vibration can't fatigue a
    #    solvent-weld joint. IN leaves −Yd, OUT leaves +Yd (manifold convention); _flex_jumper caps it inside
    #    the first segment so it can't overshoot the turn. P-04's suction (1" tray hose) + its discharge
    #    jumper live on the skid (pinhole panel), so only the 4 corridor pumps are jumpered here.
    # (pump flex jumpers are placed per run, AFTER each port turn — see port_jumper())
    tip = DV_REACH                                  # 78 — diverter port-stub tip
    dvm, dvp = CTR_Y - tip, CTR_Y + tip                  # 1103 / 1259 — DV-02 run−/run+ Yd
    xe  = ov.IBC_COL_X + 300                             # 4974 — tote side-entry X
    bz  = IBC_Z0_BOT + ov.IBC_H_1000 - 38                # Brown entry, threaded into the TOP of the brown
    #   bottle (z168–1148): above the P-04 suction approach (tops at z1102) and below the bottle top.
    #   (The old 1276 sat 128mm ABOVE the brown tote, at the Blue #1 pallet level — looked like the blue IBC.)
    wz  = IBC_Z0_BOT + ov.IBC_PALLET_H + ov.IBC_H_1000 - 106   # — the corridor-DV-02 route's high run (not sump_on_skid)

    # P-04 SUCTION ← processing-tray SUMP (near-right corner).  COMPROMISE: this run can't pass under
    # the IBC tote (it sits on its pallet on the floor — no room under it) and there isn't room under
    # the walkway grate either, so it runs ON the walkway SURFACE around the perimeter: up from the
    # sump, +X to the tray–IBC gap, then +Yd along the IBC −X face into the corridor, across (below the
    # pump bodies) and up into P-04.  The surface run sits ABOVE the FP bottom rail (z190), so it stands
    # ~75mm proud of the deck and the operator steps over it.
    sumpX, sumpY = ov.PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD               # 2399,104 — pickup UNDER THE RISER (= the skid-row lane, SROW_YD); clears the blue supply trunk at Yd69
    z04   = _piz("P-04")
    srz   = SUCT_SURF_Z                  # 205 — surface run: above the deck (130) AND the FP bottom rail (190)
    xlane = SUCT_XLANE                   # 4643 — tray–IBC gap lane, clear of the corridor-frame front upright
    xrise = PXC - 84                    # 4900 — rise lane −X of the pump column / ACC body & blue out-trunk (PXC)
    ybr   = PIY - 4                     # 1097 — port-approach Yd into the −Yd-facing IN port (clear of the P-01 suction Yd1071)
    gapyd = ov.RWK_RIBBON_NOTCH_YDS[2]  # the lane-2 outer-beam notch Yd (single-sourced so the pipe crosses
    #   exactly where the beam is slotted); threads the GAP between the DV-01 grey-waste (Yd1147) and blue-recycle
    #   (Yd1241) floor lanes — clear of the P-05 brown feed (Yd1101, z258).
    # Sump pickup (rev 2026-08-03 — CENTER pickup): the foot sits DOWN IN the near-rim gutter's center
    # pickup well at X=sumpX (=PROC_TRAY_DRAIN_X, X2399), with the strainer on it.  The pipe rises STRAIGHT
    # up out of the well, then runs +X UNDER the walkway (flush at RIBBON_Z=104.5 — above the spray-beam top
    # ~Z78 and just under the near-walkway arm soffit Z107) to the IBC-end ribbon lane (slx), where it rejoins
    # the ORIGINAL ribbon path: up-and-over the first cantilever (Rule 5), across the notched outer beam, down
    # the tray-edge slot, and into the P-04 rise/port approach.  (The old routing put the pickup at the CORNER
    # ribbon lane — stale from the pre-relocation dual-axis sump.)
    slx = RIBBON_LANE_X[2]                              # lane-2 X (the IBC-end ribbon lane the suction joins)
    sump_foot = sump_strainer()[1]                      # out of the strainer coupling in the center pickup well
    spipe("Tray sump -> P-04 suction",
         [sump_foot,                                   # pickup foot DOWN IN the center pickup well — STRAIGHT down, no jog
          (sumpX, sumpY, RIBBON_Z),                    # straight UP out of the center well to flush/under-grate height
          (slx, sumpY, RIBBON_Z),                      # UNDER the walkway: +X along the near rim to the IBC-end ribbon lane (clears the spray beam below, the arm soffit above)
          (slx, RIBBON_YD_UP, RIBBON_Z),               # flat 90° elbow, +Yd along the ribbon lane to just before the first cantilever
          (slx, RIBBON_YD_UP, RIBBON_OVER_Z),           # UP through the grate, OVER the cantilever (Rule 5)
          (slx, RIBBON_YD_DOWN, RIBBON_OVER_Z),         # +Yd over the cantilever, past it
          (slx, RIBBON_YD_DOWN, RIBBON_Z),              # DOWN through the grate into the corridor
          (slx, gapyd, RIBBON_Z),                       # +Yd to the corridor Yd (FLUSH under the grate)
          (RIBBON_SLOT_X, gapyd, RIBBON_Z),             # +X through the OPEN-TOP NOTCH in the outer beam to the drop slot, at flush
          (RIBBON_SLOT_X, gapyd, 65),                   # DOWN the tray-edge↔upright slot (X>4599 → clear of the carriage) to the corridor entry Z
          (xrise, gapyd, 65),                           # +X to the rise lane (existing corridor routing — unchanged from here)
          # ---- ORIGINAL P-04 port approach (rise + port) ----
          (xrise, gapyd, z04),                          # RISE to the IN-port height
          (xrise, ybr, z04),                            # −Yd at the IN-port height to the port-approach lane
          (PXC, ybr, z04), pin("P-04")],                # +X straight into the −Yd-facing IN port
         draw.C_IBC_BROWN)
    if not sump_on_skid:
        sump.append(sump_strainer()[0])              # shared single source (same part in pw/water.skp)
    # P-04 DISCHARGE → up the BACK of the panel (clear of the OUT-port stack), back to the front
    # ABOVE the pumps where it's clear → SV-02 (in-line) → DV-02 underside branch.
    # P-04 OUT leaves convention-style: a short +Yd stub straight OUT of the +Yd-facing OUT port to a
    # front riser, up ABOVE the pumps (clear), then back in to SV-02 (in-line) and DV-02.
    gpipe("P-04 -> SV-02 -> DV-02",
         [pout("P-04"), (PXC, POY + 50, z04), (PXC, POY + 50, 2035), (PXC, CTR_Y, 2035),
          (DV02X, CTR_Y, 2035), (DV02X, CTR_Y, DV_Z - tip)],   # jog at z2035 (+75mm, CLEARS the P-03 head
          # top z1950 by ~75mm), -X to the nudged DV-02, then up into it
         draw.C_IBC_BROWN)   # P-04 OUT → up its OWN +Yd lane (POY+50, clear of the pump-discharge lane POY+30)
    #   → jog to the CENTRAL lane (CTR_Y) above the pumps → SV-02 tap → VERTICALLY
    #   into the underside (z−) branch; central lane keeps the feed/SV-02 clear of the ±Yd diverter legs
    # DV-02 → IBC-3 Brown — LEAVE the −Yd run port collinear (a 60mm −Yd lead-out so the first elbow is a
    # clean interior 90°, not a malformed sprout off the port) → +X to the panel → 90° turn +Yd (toward the
    # film-plane wall) INTO the ~27mm SHIRT↔PANEL gap → drop DOWN the gap on the CTR_Y clear lane (Yd1180,
    # BETWEEN the spacer-block columns Yd1096-1136/1226-1266 and clear of the X3/X4 port runs) → at the bottom
    # −Yd along the gap to the entry lane (Yd1073, clears the P-04 head Yd1128 AND −Yd of the shirt edge 1096
    # so the −X exit needs no shirt notch) → −X out to the tote entry.
    cz = BACK_X - 14   # chase centre X (shirt back ↔ panel front)
    if not sump_on_skid:   # DV-02→IBC-3 recycle — OBSOLETE in the new topology (DV-02 now feeds the filters)
        _side_entry(p, "DV-02 -> IBC-3 (Brown)",   # no CV-3 — P-04 has an integral check valve (check=False)
                    [(DV02X, dvm, DV_Z), (DV02X, dvm - 60, DV_Z),   # leave the −Yd run port collinear (clean elbow), then
                     (cz, dvm - 60, DV_Z), (cz, CTR_Y, DV_Z),       # +X to the panel, then +Yd INTO the gap (toward the film-plane wall)
                     (cz, CTR_Y, bz), (cz, dvm - 30, bz),           # DROP the gap on the clear lane, then −Yd to the entry lane (clears the head + the BV-02→P-05 inlet at Yd1078)
                     (DV02X, dvm - 30, bz)],                        # −X out to the entry approach point
                    DV02X, YD_NEAR, bz, -1, draw.C_IBC_BROWN, check=False, drop=-50)   # short 50mm dip tube inside the tote
    # DV-02 → IBC-4 merge — waste port → drop below the bracket → behind the panel (own lane) → down
    # → +X past the risers to the merge tee (jog to the merge Yd at x=MERGE, clear of the back verticals).
    # leave the +Yd port, turn toward the SEALED END and run 400mm along the top (Yd1229 clears the far
    # upright at 1266 now that the short-port diverter pulled dvp in to 1214), THEN drop and into the merge.
    dvwx = MERGE4[0] - 115                                # drop −x of the tee (top run 75mm shorter) so the
    #   horizontal approach seats on the −x run port as a clear run, not a stub right at the drop
    gpipe("DV-02 -> IBC-4 merge",
         [(DV02X, dvp, DV_Z), (DV02X, dvp + 31, DV_Z), (DV02X, dvp + 31, DV_Z - 45),   # +Yd stub EXTENDED (+40) so the panel
          #   penetration + the +X run clear the spine root (Yd1206-1224) at the panel-spine join, then drop below the rear-panel
          (dvwx, dvp + 31, DV_Z - 45), (dvwx, MERGE4[1], DV_Z - 45),                    # +X, then −Yd to the spine lane
          (dvwx, MERGE4[1], wz), (MERGE4[0], MERGE4[1], wz)], draw.C_PIPE_WASTE)   # high (round-hole spine crossing); DROP on the spine, then
    #   a horizontal +x run that SEATS on the merge's −x run port (was dropping inside the tee body)
    # 3-way merge: tote entry on +x (run), DV-02 waste on −x (run), DV-01 waste rises into the z− branch
    p.append(tee("IBC-4 waste merge tee", MERGE4[0], MERGE4[1], MERGE4[2], run="z", branch="x-"))
    sides = {"IBC-4": _cap_inflow(p, "Waste merge -> IBC-4 top cap", WASTE_IBC_Y,
                [MERGE4, (MERGE4[0], MERGE4[1], WASTE_ENTRY_Z)], draw.C_PIPE_WASTE,
                split=_tote_split(tote_side, "IBC-4"))}   # no CV-4 — P-02/P-04 have integral check valves

    # BLUE DRAW: a dip tube in each Blue cap (IBC-1 outer port, IBC-2 corridor-side port) → hard elbow → flex
    #    jumper on the +X run → over the cage rail at X1_HI_Z → along Yd to the corridor-front valve station →
    #    down the draw plane through BV-12 (IBC-1) / BV-13 (IBC-2) → draw tee (Z STN_TEE_Z) → down to BV-01 → P-01.
    #    With both BVs open the fuller tote supplies more, so the pair levels while P-01 runs.
    z01 = _piz("P-01")
    bvx, bvy = FRONT_X + 221, SB_RISER_YD_NEAR   # the P-01 suction comes along the near board face
    bvy_rear = VALVE_STANDOFF_YD                           # and steps +Yd off it BELOW BV-01, so the valve stands clear of the board
    loopz = 1210                                 # then crosses +Yd to the draw plane, above the P-02 suction and below the tee
    turnz = BV01_TURN_Z
    _p01s = ([pin("P-01"), (PXC, PORT_TURN_YD_IN, z01), (bvx, PORT_TURN_YD_IN, z01), (bvx, bvy, z01),
          (bvx, bvy, turnz), (bvx, bvy_rear, turnz), (bvx, bvy_rear, loopz),
          (bvx, STN_DRAW_YD, loopz), (bvx, STN_DRAW_YD, STN_DRAW_TEE_Z)])
    pipe("Draw tee -> P-01 suction", _p01s, draw.C_BLUE)
    p.append(tee("Blue draw tee", STN_DRAW_TEE_X, STN_DRAW_YD, STN_DRAW_TEE_Z, run="x", branch="z-"))
    (_, _, _), (d1x, d1y, d1t) = ib.cap_ports(BLUE_IBC_Y, IBC_Z0_TOP)      # IBC-1 outer port
    (d2x, d2y, d2t), _ = ib.cap_ports(IBC_FAR_Y, IBC_Z0_TOP)               # IBC-2 corridor-side port
    for nm, tag, lane, cx, cy, ctop in (("IBC-1", "BV-12", "draw IBC-1", d1x, d1y, d1t),
                                         ("IBC-2", "BV-13", "draw IBC-2", d2x, d2y, d2t)):
        rx = STN_X[lane]
        split = _tote_split(tote_side, nm)
        n0 = len(p)
        p.append(draw.ruby_cylinder(f"{nm} cap draw bushing (2in MNPT x 1/2in FNPT)", cx, cy, ctop,
                                    CAP_BUSH_R, CAP_BUSH_H, color=C_PIPE_FITTING, axis="z"))
        tote_wp = [(cx, cy, DIP_FOOT_Z), (cx, cy, X1_HI_Z), (rx, cy, X1_HI_Z)]
        corr_wp = [(rx, STN_DRAW_YD, X1_HI_Z), (rx, STN_DRAW_YD, STN_DRAW_TEE_Z), (STN_DRAW_TEE_X, STN_DRAW_YD, STN_DRAW_TEE_Z)]
        if not split:
            pipe(f"{nm} dip tube -> draw tee", tote_wp + corr_wp, draw.C_BLUE)
        else:    # construction: the tote side goes in with the tote, handed off at the corridor face
            sf = (rx, YD_NEAR if nm == "IBC-1" else IBC_FAR_Y, X1_HI_Z)
            pipe(f"{nm} dip tube (tote side) -> corridor face", tote_wp + [sf], draw.C_BLUE)
            n1 = len(p)
            pipe(f"{nm} dip tube -> draw tee", [sf] + corr_wp, draw.C_BLUE)
        _flex_jumper(p, f"{nm} draw (cap)", (cx, cy, X1_HI_Z), (rx, cy, X1_HI_Z), draw.C_BLUE, start=2 * RP + 6)
        if split:
            sides[nm] = [x for i, x in enumerate(p[n0:], n0) if i != n1]
        # both draw handles point straight at the operator (−Yd), like the fill pair — a 45° turn would sweep into the neighbor 1in riser
        p.append(ball_valve(f"{tag} ({nm} draw)", rx, STN_DRAW_YD, STN_VALVE_ZS[lane], "z", hdir="-y", close_dir=-1,
                            nut_end=1 if tag == "BV-12" else -1))   # BV-12's union up, clear of the BV-16 riser's clip
    port_jumper(p, "P-01 suction jumper", [pin("P-01"), (PXC, PORT_TURN_YD_IN, z01), (bvx, PORT_TURN_YD_IN, z01), (bvx, bvy, turnz)])
    p.append(ball_valve("BV-01 (P-01 suction)", bvx, bvy_rear, BV01_Z, "z", hdir="-x"))
    p.append(valve_riser("BV-01", bvx, BV01_Z))
    for _cz in (BV01_Z - VALVE_CLIP_OFF_H, BV01_Z + VALVE_CLIP_OFF_H):   # straddle BV-01 on deep blocks off the near board
        p.append(clip_on_block("Riser P-clip (near)", bvx, _cz, YD_NEAR + EQT, bvy_rear, True))
    # Blue supply IN LINE through ACC-01 (like a filter in the chain): P-01 OUT → ACC IN (+Yd),
    # ACC OUT (−Yd) → trunk out the mouth to the spray bar.
    # The ACC-IN elbow goes OUT HORIZONTALLY (+Yd into the aisle, clear of the P-01 head below) before
    # dropping to the P-01 OUT blue riser — NOT straight down over the pump.
    inby = acc_in()[1] + 2 * RP                            # 1296 — one full elbow off the ACC-IN port tip, so the turn into it is a real elbow;
    #   it stands in the far board's slot (SB_FAR_NOTCH), clear of the Blue #2 IBC near face (1316)
    _p01 = [pout("P-01"), (PXC, inby, _piz("P-01")), (PXC, inby, ACC_PZ), acc_in()]
    pipe("P-01 -> ACC-01 (in)", _p01, draw.C_BLUE)
    port_jumper(p, "P-01 discharge jumper", _p01)
    # ACC-01 OUT → supply trunk → out to the gap past the tray right edge (GAPX), dropped to z60 ready
    # to cross to the outside-rim strip (tap01_supply continues it AROUND the tray to BV-05/TAP-01).
    # Leave the −Yd OUT port OUTWARD (−Yd), then run +Yd to the gap in the clear band BETWEEN the P-01 head
    # top (z490) and the ACC body bottom (z540) — z515 clears both by ~15mm.  (The old route ran +Yd at the
    # port's z568 and TUNNELED through the ACC body; z490 then grazed the P-01 head top.)
    trz = MOUTH_BLUE_Z     # corridor-entry crossing height — 35mm under the DV-01 waste lane (Z235); lowered from 235 before the trunk turns into the corridor;
    #   OUT of the operator's way at the mouth; −Yd of the ACC/pump bodies so it clears them
    pipe("Blue supply trunk -> spray bar / TAP-01 (off-panel)",
         [acc_out(), (PXC, CTR_Y - ACC_R - 50, ACC_PZ), (PXC, CTR_Y - ACC_R - 50, trz),
          (PXC, GAP_CORR_Y, trz), (BLUE_TRUNK_HANDOFF_X, GAP_CORR_Y, trz),
          (BLUE_TRUNK_HANDOFF_X, GAP_CORR_Y, BLUE_TRUNK_HANDOFF_Z)], draw.C_BLUE)   # drop to the FLUSH ribbon Z — blue runs straight back (the brown P-02 ducks under it)
    # Blue trunk clip on ply: the trunk's +Yd hop at the pump column (X=PXC, Z=trz) runs parallel to the rear panel's
    # front face (X=FACE_X), so it clamps there on a standoff block — no clip on the IBC frame.
    p.append(clip_on_block("Blue trunk rear-panel P-clip", YD_NEAR + S + 21, trz, FACE_X, PXC,   # Yd1118: the 40mm block sits inside the panel's −Yd edge (Yd1097)
                           False, face_axis="x"))
    if tote_side is not None and tote_side[0] == "only":
        return "\n".join(_tote_pick(p, sides, tote_side))
    p = _tote_pick(p, sides, tote_side)
    if part == "sump":
        return "\n".join(sump)
    if part == "corridor":
        return "\n".join(p)
    return "\n".join(sump + p)      # "all" — sump first (original order), then the corridor chains


def end_wall():
    """Faint sealed END WALL slice (X-ports live on it).  Built on the Context layer so it does
    NOT clutter the pipes-only 'Plumbing' scene."""
    t = XPORT_BOX_T
    return draw.ruby_box("End wall (context)", ov.C_LEN, 0, 0, END_WALL_T, ov.C_WID, ov.C_HGT,
                       color=draw.C_SHELL, alpha=0.12, hole_axis="x",
                       cutouts=[(XPORT_BOX_Y0 - t, XPORT_BOX_Y1 + t, XPORT_BOX_Z0 - t, XPORT_BOX_Z1 + t)])


def xport_box():
    """The welded mild-steel recess box in the sealed end wall: back plate (drilled for the 3 bulkheads), 4 walls
    running out through the wall to its outer skin, and an exterior weld flange lapping the skin."""
    t, f = XPORT_BOX_T, XPORT_BOX_FLANGE
    y0, y1, z0, z1 = XPORT_BOX_Y0, XPORT_BOX_Y1, XPORT_BOX_Z0, XPORT_BOX_Z1
    xb, xo = XPORT_BACK_X - t, ov.C_LEN + END_WALL_T
    r = XPORT_BULK_FLANGE_D / 2 - 11                               # thread-body clearance hole
    p = [draw.ruby_box("X-port box back plate", xb, y0 - t, z0 - t, t, y1 - y0 + 2 * t, z1 - z0 + 2 * t, color=draw.C_STEEL,
                       hole_axis="x", holes=[(COL_R, z, r) for z in (EXT_DRAIN_3_H, EXT_DRAIN_4_H, EXT_FILL_1_H)])]
    L = xo - XPORT_BACK_X
    p.append(draw.ruby_box("X-port box wall (bottom)", XPORT_BACK_X, y0 - t, z0 - t, L, y1 - y0 + 2 * t, t, color=draw.C_STEEL))
    p.append(draw.ruby_box("X-port box wall (top)", XPORT_BACK_X, y0 - t, z1, L, y1 - y0 + 2 * t, t, color=draw.C_STEEL))
    p.append(draw.ruby_box("X-port box wall (near)", XPORT_BACK_X, y0 - t, z0, L, t, z1 - z0, color=draw.C_STEEL))
    p.append(draw.ruby_box("X-port box wall (far)", XPORT_BACK_X, y1, z0, L, t, z1 - z0, color=draw.C_STEEL))
    p.append(draw.ruby_box("X-port box flange", xo, y0 - t - f, z0 - t - f, t, y1 - y0 + 2 * (t + f), z1 - z0 + 2 * (t + f),
                           color=draw.C_STEEL, hole_axis="x", cutouts=[(y0 - t, y1 + t, z0 - t, z1 + t)]))
    return p


def xport(name, y, z):
    """One end-wall port on the recess-box back plate, outward: bulkhead (body + inner nut, flange outside),
    the camlock male adapter, and its dust cap (levers set vertical)."""
    xb = XPORT_BACK_X
    p = [draw.ruby_cylinder(f"{name} bulkhead body (TF200)", XPORT_IN_X, y, z, 38, xb - XPORT_IN_X, color=C_PIPE_FITTING, axis="x"),
         draw.ruby_cylinder(f"{name} bulkhead nut", xb - XPORT_BOX_T - XPORT_BULK_NUT_T, y, z, XPORT_BULK_FLANGE_D / 2, XPORT_BULK_NUT_T,
                            color=C_PIPE_FITTING, axis="x", n=6),
         draw.ruby_cylinder(f"{name} bulkhead flange", xb, y, z, XPORT_BULK_FLANGE_D / 2, XPORT_BULK_FLANGE_T, color=C_PIPE_FITTING, axis="x"),
         draw.ruby_cylinder(f"{name} camlock adapter", xb + XPORT_BULK_FLANGE_T, y, z, XPORT_ADAPTER_D / 2,
                            XPORT_ADAPTER_X1 - xb - XPORT_BULK_FLANGE_T, color=C_PIPE_FITTING, axis="x")]
    c0 = XPORT_ADAPTER_X1 - (XPORT_CAP_L - XPORT_CAP_BEYOND) / 2
    p.append(draw.ruby_cylinder(f"{name} dust cap", c0, y, z, XPORT_CAP_D / 2, XPORT_ADAPTER_X1 + XPORT_CAP_BEYOND - c0,
                                color=draw.C_STEEL, axis="x"))
    return p


def drains_ports(sump_on_skid=False, tote_side=None):
    """The X1/X3/X4 end-wall bulkhead ports + their lines: X1 fresh-fill (single check → tee →
    BOTH Blue totes) and the X3/X4 drains (tote-bottom pickups → panel pumps P-05/P-03 → ports).
    The pumps themselves are on the panel (equipment())."""
    p, sides = [], {}                                    # sides: each tote's tote-side pieces (tote_side splits them out)
    def pipe(nm, wp, col, r=RP): p.append(pvc_run(nm, wp, r, color=col, ))
    ew = ov.C_LEN                                        # 5893 — end wall

    # ── X1 FILL → both Blue top caps through the corridor-front valve station.  Camlock → CV-1 along the spine
    #    top (it rests on the spine's top edge — hold-down clips still to be chosen) → −X past the spine to the
    #    station → DOWN to the fill tee (Z STN_TEE_Z) → two risers up through BV-16 (IBC-1) / BV-17 (IBC-2) at
    #    hand height → over the cage top rails at X1_HI_Z → along Yd, then +X over the tote top → a HARD elbow
    #    down into each cap's 2in×1in bushing; the flex jumper sits on the +X run just after that elbow. ──
    x1z, ty = X1_TEE_Z, X1_TEE_Y
    p += xport_box() + xport("X1 fill", ty, x1z)
    p.append(check_valve("X1 one-way valve", X1_CV_X, ty, x1z, "x"))   # in-line, just after the camlock
    xd, x1r, x2r = STN_X["X1 drop"], STN_X["fill IBC-1"], STN_X["fill IBC-2"]
    y1r, fy = STN_YD["fill IBC-1"], STN_FILL_YD
    (c1x, c1y, c1t), _ = ib.cap_ports(BLUE_IBC_Y, IBC_Z0_TOP)              # IBC-1 corridor-side port
    _, (c2x, c2y, c2t) = ib.cap_ports(IBC_FAR_Y, IBC_Z0_TOP)               # IBC-2 outer port
    for nm, cx, cy, ctop in (("IBC-1", c1x, c1y, c1t), ("IBC-2", c2x, c2y, c2t)):
        p.append(draw.ruby_cylinder(f"{nm} cap fill bushing (2in MNPT x 1/2in FNPT)", cx, cy, ctop,
                                    CAP_BUSH_R, CAP_BUSH_H, color=C_PIPE_FITTING, axis="z"))
        if _tote_split(tote_side, nm):
            sides.setdefault(nm, []).append(p[-1])
    oy, cz, xj = X1_OVER_YD, X1_CROSS_Z, BACK_X - RP - 5      # xj: the step out turns in front of the rear panel, −X of the far upright
    fill1 = [(XPORT_IN_X, ty, x1z), (X1_RISE_X, ty, x1z), (X1_RISE_X, ty, cz), (xj, ty, cz), (xj, oy, cz), (xd, oy, cz),
             (xd, fy, cz),                                                 # step back onto the station plane, then straight down
             (xd, fy, STN_TEE_Z), (x1r, fy, STN_TEE_Z), (x1r, y1r, X1_HI_Z)]
    fill1_tote = [(x1r, c1y, X1_HI_Z), (c1x, c1y, X1_HI_Z), (c1x, c1y, c1t + CAP_BUSH_H)]
    if not _tote_split(tote_side, "IBC-1"):
        pipe("X1 fill -> IBC-1 top cap", fill1 + fill1_tote, draw.C_BLUE)
    else:    # construction: the tote side goes in with IBC-1, handed off at the corridor face
        sf = (x1r, YD_NEAR, X1_HI_Z)
        pipe("X1 fill -> IBC-1 top cap", fill1 + [sf], draw.C_BLUE)
        pipe("X1 fill (tote side) -> IBC-1 top cap", [sf] + fill1_tote, draw.C_BLUE)
        sides["IBC-1"].append(p[-1])
    for cx in X1_SPINE_CLIP_XS:   # the X1 run clamps flush to the upper spine's far face (tab down, under the run)
        p.append(clip_on_block("X1 spine P-clip", cx, x1z, SPINE_FACE_NEAR + EQT, ty, False, tab=-1, flush_ok=True))
    for cz in X1_RISE_CLIP_ZS:   # the X1 riser clamps flush to the upper spine's riser tab
        p.append(clip_on_block("X1 riser spine P-clip", X1_RISE_X, cz, SPINE_FACE_NEAR + EQT, ty, True, flush_ok=True))
    p.append(clip_on_block("X1 spine P-clip", X1_TAB_CLIP_X, X1_CROSS_Z, SPINE_FACE_NEAR + EQT, ty, False, tab=-1, flush_ok=True))
    for c in next(s for s in support_board_specs() if s["side"] == "far-upper")["run_clips"]:   # X1 crossing on the far-upper board
        p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"]))
    p.append(tee("X1 fill tee", x2r, fy, STN_TEE_Z, run="x", branch="z+"))
    fill2 = [(x2r, fy, STN_TEE_Z), (x2r, fy, X1_HI_Z)]
    fill2_tote = [(x2r, c2y, X1_HI_Z), (c2x, c2y, X1_HI_Z), (c2x, c2y, c2t + CAP_BUSH_H)]
    if not _tote_split(tote_side, "IBC-2"):
        pipe("Fill tee -> IBC-2 top cap", fill2 + fill2_tote, draw.C_BLUE)
    else:    # construction: the tote side goes in with IBC-2, handed off at the corridor face
        sf = (x2r, IBC_FAR_Y, X1_HI_Z)
        pipe("Fill tee -> IBC-2 top cap", fill2 + [sf], draw.C_BLUE)
        pipe("X1 fill (tote side) -> IBC-2 top cap", [sf] + fill2_tote, draw.C_BLUE)
        sides["IBC-2"].append(p[-1])
    # handles point straight at the operator (−Yd) and close toward −X, out toward the corridor mouth (the station
    # risers are 1in, too close for a 45° turn)
    p.append(ball_valve("BV-16 (IBC-1 fill)", x1r, y1r, STN_VALVE_Z, "z", hdir="-y", close_dir=-1))
    p.append(ball_valve("BV-17 (IBC-2 fill)", x2r, fy, STN_VALVE_ZS["fill IBC-2"], "z", hdir="-y", close_dir=-1))
    for nm, cx, cy, cr_x in (("IBC-1", c1x, c1y, x1r), ("IBC-2", c2x, c2y, x2r)):
        n0 = len(p)
        _flex_jumper(p, f"X1 fill ({nm} cap)", (cx, cy, X1_HI_Z), (cr_x, cy, X1_HI_Z), draw.C_BLUE, start=2 * RP + 6)
        if _tote_split(tote_side, nm):
            sides[nm] += p[n0:]

    if sump_on_skid:
        # ── IBC-3 BROWN: dip tube in the cap's outer port (the bottom outlet is capped as a clean-out) → under the
        #    upper pallet → corridor → down the near board through BV-14 → tee at the P-02 riser foot → P-02 / P-05 ──
        (_, _, _), (d3x, d3y, d3t) = ib.cap_ports(ib.BROWN_IBC_Y, IBC_Z0_BOT)
        tx3, ty3, tz3 = IBC3_TEE
        cap3 = [draw.ruby_cylinder("IBC-3 cap draw bushing (2in MNPT x 1/2in FNPT)", d3x, d3y, d3t,
                                   CAP_BUSH_R, CAP_BUSH_H, color=C_PIPE_FITTING, axis="z")]
        p.append(cap3[0])
        if _tote_split(tote_side, "IBC-3"):
            sides["IBC-3"] = cap3
        cap_wp = [(d3x, d3y, IBC_Z0_BOT + DIP_FOOT_DZ), (d3x, d3y, CAP_HI_Z), (IBC3_CAP_EXIT_X, d3y, CAP_HI_Z),
                  (IBC3_CAP_EXIT_X, d3y, STACK_IN_Z), (IBC3_CAP_EXIT_X, IBC3_DIP_YD, STACK_IN_Z)]
        corr_wp = [(IBC3_DRAW_X, IBC3_DIP_YD, STACK_IN_Z), (IBC3_DRAW_X, ty3, STACK_IN_Z), (IBC3_DRAW_X, ty3, IBC3_JOG_Z), (IBC3_LOW_X, ty3, IBC3_JOG_Z),
                   (IBC3_LOW_X, ty3, tz3), (tx3, ty3, tz3)]
        if not _tote_split(tote_side, "IBC-3"):
            pipe("IBC-3 dip tube -> BV-14 -> P-02/P-05 tee", cap_wp + corr_wp, draw.C_IBC_BROWN)
        else:    # construction: the tote side goes in with IBC-3 (before Blue #1 closes over it), handed off at the corridor face
            s3 = (IBC3_DRAW_X, YD_NEAR, STACK_IN_Z)
            cap3.append(pvc_run("IBC-3 dip tube (tote side) -> corridor face", cap_wp + corr_wp[:1] + [s3], RP, color=draw.C_IBC_BROWN))
            p.append(cap3[-1])
            pipe("IBC-3 dip tube -> BV-14 -> P-02/P-05 tee", [s3] + corr_wp[1:], draw.C_IBC_BROWN)
        n0 = len(p)
        _flex_jumper(p, "IBC-3 draw (cap)", (IBC3_CAP_EXIT_X, IBC3_DIP_YD, STACK_IN_Z), (IBC3_DRAW_X, IBC3_DIP_YD, STACK_IN_Z),
                     draw.C_IBC_BROWN, start=2 * RP + 6)
        if _tote_split(tote_side, "IBC-3"):
            cap3.extend(p[n0:])
        p.append(ball_valve("BV-14 (IBC-3 draw)", IBC3_DRAW_X, ty3, BV14_Z, "z", hdir="-x"))
        p.append(tee("IBC-3 draw tee (P-02 / P-05)", tx3, ty3, tz3, run="x", branch="z+"))
        # P-02 (recycle pump) suction: straight up the near-board riser from the tee branch → +X into P-02's IN port.
        p2i = pump_in(PXC, CTR_Y, PSTACK["P-04"], "y", 1)
        jlo, jhi = BV03_JOG_Z
        _p02s = [p2i, (PXC, ty3, p2i[2]), (tx3, ty3, p2i[2]), (tx3, ty3, jhi), (tx3, VALVE_STANDOFF_YD, jhi),   # off the board around BV-03
                 (tx3, VALVE_STANDOFF_YD, jlo), (tx3, ty3, jlo), (tx3, ty3, tz3)]
        pipe("IBC-3 tee -> P-02 suction", _p02s, draw.C_IBC_BROWN)
        port_jumper(p, "P-02 suction jumper", _p02s)
        p.append(ball_valve("BV-03 (P-02 suction)", tx3, VALVE_STANDOFF_YD, BV03_Z, "z", hdir="-x"))
        p.append(valve_riser("BV-03", tx3, BV03_Z))
    else:
        # ── IBC-3 BROWN: ONE shared bottom tap (dip tube → floor) → T-junction (cp.BROWN_TAP) that
        #    feeds BOTH P-05 (drain) and P-02 (wall filter loop) — a single tote penetration. ──
        tx3, ty3, tz3 = BROWN_TAP
        yin3 = YD_NEAR - 150                                  # 896 — penetration into the Brown tote
        p.append(pvc_run("IBC-3 (Brown) bottom tap (shared P-02/P-05)",
            [(tx3, yin3, tz3 - 100), (tx3, yin3, tz3), (tx3, ty3 - 36, tz3)], RP, color=draw.C_IBC_BROWN))  # dip tube EXTENDED to tz3-100 (bottom stays z208) — into the tee's −Yd branch end
        p.append(draw.ruby_cylinder("IBC-3 (Brown) tap flange", tx3, YD_NEAR - 8, tz3, 36, 16, color=draw.C_STEEL, axis="y"))
        p.append(tee("IBC-3 (Brown) tap T", tx3, ty3, tz3, run="x", branch="y-"))   # dip on −Yd; P-02 −X / P-05 +X
        # (no check valve at the bottom tap — the shared bottom tap is just the tee feeding P-02/P-05
        #  through BV-03/BV-02; the pumps have integral checks)
    # P-05 (Brown drain) suction: shared tap T → +X run end → rise to P-05 IN (−Yd manifold)
    p5i = (PXC, PIY, _piz("P-05")); p5o = (PXC, POY, _piz("P-05"))
    z05 = _piz("P-05")
    rx = BV_FWD_X       # BV-02 riser/valve X — pulled to the walkway edge (operator reach)
    shirt_rx = 5070     # shirt riser X (in the 5052-5077 band): the brown still routes +X off the tee and DOWN
    #   the shirt (P-clipped for support) exactly as it did before the b492a2a9 flip; BV-02 then sits on a
    #   FORWARD loop stepped −X off that shirt riser.  (The flip had dropped the shirt run and backtracked the
    #   leg over the tee — this restores the clean tee join AND keeps BV-02 forward.)
    zloop = 1250        # loop level (P-04 top Z1150 ↔ P-05 Z1340 gap), ~50mm under the S-05 switch-cable lane (Z1302): step −X from the shirt riser to the BV-02 riser, below the valve
    _p05i = [(tx3 + 30, ty3, tz3), (P05_LIFT_X, ty3, tz3), (P05_LIFT_X, ty3, P05_CROSS_Z), (shirt_rx, ty3, P05_CROSS_Z),
             (shirt_rx, BV02_YD, P05_CROSS_Z), (shirt_rx, BV02_YD, zloop),
             (rx, BV02_YD, zloop), (rx, BV02_YD, z05), (PXC, BV02_YD, z05), p5i][::-1]
    pipe("Brown tap -> P-05 inlet", _p05i, draw.C_IBC_BROWN)
    #   tee +X end → +X to SHIRT riser → −Yd → up the shirt → −X (forward) to the BV-02 riser → up through
    #   BV-02 → +X stub into the IN port; 1in off the tee, stepping down to 1/2in just past it
    port_jumper(p, "P-05 suction jumper", [p5i, (PXC, BV02_YD, z05), (rx, BV02_YD, z05), (rx, BV02_YD, zloop)])
    p.append(ball_valve("BV-02 (P-05 suction)", rx, BV02_YD, BV02_Z, "z", hdir="+y", close_dir=-1))   # closes toward −X, clear of the S-05 switch
    if abs(p5o[2] - EXT_DRAIN_3_H) > 0.5:
        raise ValueError(f"X3 port Z{EXT_DRAIN_3_H} must equal the P-05 discharge Z{p5o[2]} (the X3 run is straight)")
    p += xport("X3 Brown drain", COL_R, EXT_DRAIN_3_H)   # the bottom port, under X4
    # P-05 OUT → +Yd stub → step onto a clear back lane (between the spine +Yd face 1224 and the far
    # upright 1266; +Yd of the pump body 1231) — the −Yd step is done in the OPEN −X of the shirt, NOT in
    # the chase — then STRAIGHT +X through the shirt + panel (round holes) and along the spine's far face to X3,
    # stacked directly under X4 on the same lane.
    x3lane = COL_R
    _p05 = [p5o, (PXC, PORT_TURN_YD_OUT, p5o[2]), (SHIRT_X - 21.5, PORT_TURN_YD_OUT, p5o[2]), (SHIRT_X - 21.5, x3lane, p5o[2]),
            (XPORT_IN_X, x3lane, p5o[2])]
    pipe("P-05 -> X3 end-wall port", _p05, draw.C_IBC_BROWN)   # OUT turns one elbow out of the port
    port_jumper(p, "P-05 discharge jumper", _p05)

    # ── IBC-4 WASTE: bottom pickup → grey SPINE riser → WRAP back through the panels → BV-07 → P-03 ──
    # BV-07 valve geometry copies BV-02 (riser at rx6/BV02_YD, valve 110 below the port, −X + +Yd stub
    # into the IN port).  Its X4 feed can't cross the chase frame upright on the IN-port lane, so it WRAPS:
    # down off BV-07, −X toward the walkway THROUGH the pump gap (P-05 top z1520 ↔ P-03 base z1740), +Yd
    # to the spine lane (1206, BETWEEN the two uprights 1096/1266), then +X back through the shirt + panel
    # (perpendicular round holes) to the grey X4 pickup riser on the spine.
    p3i = (PXC, PIY, _piz("P-03")); p3o = (PXC, POY, _piz("P-03"))
    z03 = _piz("P-03")
    rx6 = BV_FWD_X                 # BV-07 riser X — pulled to the walkway edge (operator reach), like BV-02
    turn6 = X4_WRAP_Z
    corr_x = SHIRT_X - 31.5        # −Yd-jog X — pulled IN close to the shirt face (5051.5), just −X of it, so the
    #   grey loop sits tight to the shirt instead of bulging toward the walkway (jog is in the P-05↔P-03 gap)
    spine_yd = IBC4_DRAW_YD         # draw-riser lane, flush on the lower spine's +Yd face; also the
                                   #   bottom-pickup approach Yd, so the riser rises STRAIGHT up it
    (_, _, _), (d4x, d4y, _) = ib.cap_ports(WASTE_IBC_Y, IBC_Z0_BOT)
    n4 = len(p)
    p.append(draw.ruby_cylinder("IBC-4 cap draw bushing (2in MNPT x 1/2in FNPT)", d4x, d4y, IBC_Z0_BOT + IBC_CAP_TOP_Z,
                                CAP_BUSH_R, CAP_BUSH_H, color=C_PIPE_FITTING, axis="z"))
    _flex_jumper(p, "IBC-4 draw (cap)", (IBC4_DRAW_X, d4y, STACK_IN_Z), (IBC4_DRAW_X, YD_FAR, STACK_IN_Z),
                 draw.C_PIPE_WASTE, start=2 * RP + 6)
    if _tote_split(tote_side, "IBC-4"):
        sides["IBC-4"] = list(p[n4:])
    _p4d = [(d4x, d4y, IBC_Z0_BOT + DIP_FOOT_DZ), (d4x, d4y, CAP_HI_Z),   # dip tube up out of the outer port
                    (IBC4_DRAW_X, d4y, CAP_HI_Z), (IBC4_DRAW_X, d4y, STACK_IN_Z),     # −X off the cap, down beside it
                    (IBC4_DRAW_X, spine_yd, STACK_IN_Z),                             # −Yd over the bottle top, through the spine
                    (IBC4_DRAW_X, spine_yd, turn6),                                  # ↑ up the spine's −Yd face
                    (corr_x, spine_yd, turn6),                      # −X through panel+shirt (pump gap) into the corridor
                    (corr_x, BV02_YD, turn6),                       # −Yd to the BV-07 riser lane (in front of the pumps)
                    (rx6, BV02_YD, turn6),                          # −X through BV-15 to the BV-07 riser (through the pump gap)
                    (rx6, BV02_YD, z03),                            # ↑ through BV-07 to the IN-port height
                    (PXC, BV02_YD, z03), p3i][::-1]                 # −X + short +Yd stub into the IN port
    if not _tote_split(tote_side, "IBC-4"):
        p.append(pvc_run("IBC-4 dip tube -> BV-15 -> P-03", _p4d, RP, color=draw.C_PIPE_WASTE))
    else:    # construction: the tote side goes in with IBC-4, handed off at the corridor face (the −Yd run over the bottle)
        k = next(i for i in range(len(_p4d) - 1) if _p4d[i][1] < IBC_FAR_Y < _p4d[i + 1][1])
        sf = (_p4d[k][0], IBC_FAR_Y, _p4d[k][2])
        p.append(pvc_run("IBC-4 dip tube -> BV-15 -> P-03", _p4d[:k + 1] + [sf], RP, color=draw.C_PIPE_WASTE))
        p.append(pvc_run("IBC-4 dip tube (tote side) -> corridor face", [sf] + _p4d[k + 1:], RP, color=draw.C_PIPE_WASTE))
        sides["IBC-4"].append(p[-1])
    p.append(ball_valve("BV-15 (IBC-4 draw)", BV15_X, BV02_YD, turn6, "x"))
    port_jumper(p, "P-03 suction jumper", [p3i, (PXC, BV02_YD, z03), (rx6, BV02_YD, z03), (rx6, BV02_YD, turn6)])
    p.append(ball_valve("BV-07 (P-03 suction)", rx6, BV02_YD, BV07_Z, "z", hdir="+y", close_dir=-1))   # closes toward −X, clear of the S-03 switch
    p += xport("X4 Waste drain", COL_R, EXT_DRAIN_4_H)
    #   drops to the X4 port height in the shirt↔panel chase, then runs straight to the wall — under Fan A and the X1 run
    _p03 = [p3o, (PXC, PORT_TURN_YD_OUT, p3o[2]), (BACK_X - 14, PORT_TURN_YD_OUT, p3o[2]), (BACK_X - 14, COL_R, p3o[2]),
            (BACK_X - 14, COL_R, EXT_DRAIN_4_H), (XPORT_IN_X, COL_R, EXT_DRAIN_4_H)]
    pipe("P-03 -> X4 end-wall port", _p03, draw.C_PIPE_WASTE)   # OUT turns one elbow out of the port
    port_jumper(p, "P-03 discharge jumper", _p03)
    return "\n".join(_tote_pick(p, sides, tote_side))


def context():
    """Ghost of the IBC stack + a floor slice so the corridor frame reads in place."""
    p = []
    p.append(draw.component("IBC Stack", "IBC Stack", ib.ibc_stack(alpha=0.20)))
    x0 = 4300
    p.append(draw.component("Floor (context)", "Context",
             draw.ruby_box("Floor", x0, 0, -ov.WALL_T, ov.C_LEN - x0, ov.C_WID, ov.WALL_T, color=draw.C_SHELL, alpha=0.16)))
    p.append(draw.component("End wall (context)", "Context", end_wall()))
    return "\n".join(p)


def build():
    comps = [context(),
             draw.component("Corridor frame (deep box)", "Frame", frame()),
             draw.component("Rear panel (ply)", "Rear Panel", rear_panel()),
             draw.component("Corridor equipment", "Equipment", equipment()),
             draw.component("Corridor plumbing", "Plumbing", plumbing()),
             draw.component("Corridor drains + X-ports", "Drains", drains_ports())]
    body = "\n".join(comps)
    tags = ["IBC Stack", "Context", "Frame", "Rear Panel", "Equipment", "Plumbing", "Drains"]
    tags_ruby = "".join(f'  model.layers.add({t!r}) unless model.layers[{t!r}]\n' for t in tags)
    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("Corridor panel massing", true)
entities = model.active_entities
to_erase = entities.to_a.select {{ |e| e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text) }}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.materials.purge_unused
model.pages.to_a.each {{ |pg| model.pages.erase(pg) }}
opts = model.options["UnitsOptions"]; opts["LengthUnit"]=2; opts["LengthFormat"]=0
{tags_ruby}{body}
pg = model.pages.add("Corridor panel")
model.commit_operation
{{ ok: true }}.to_json
'''



if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="build into the ACTIVE SketchUp doc (open a blank doc first!)")
    a = ap.parse_args()
    ruby = build()
    if a.send:
        from sketchup_client import send_model
        print(send_model(ruby, name="corridor-panel"))
    else:
        print(ruby[:300])
