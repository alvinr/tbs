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
sys.path += [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", q) for q in ("cad", "generators")]
from corridor_at import (MOUTH_CLEAT, SHIRT_CLEAT_N,
                         ACC_BAND_HALF, ACC_PZ, ACC_R, ACC_SHIRT_REACH, ACC_SHIRT_SLOTS, ACC_Z0, BACK_X, BLUE_TRUNK_HANDOFF_X, BLUE_TRUNK_HANDOFF_Z, BV01_TURN_Z, BV01_Z,  # noqa: E402, F401
                         BV02_YD, BV02_Z, BV03_JOG_Z, BV03_Z, BV07_Z, BV14_Z, BV15_X, BV_FWD_X, BW_CUT, CAP_BUSH_H, CAP_HI_Z, CLIP_FOOT, CLIP_SHIM, COL_R, CTR_Y,
                         DIP_FOOT_DZ, DIP_FOOT_Z, DSW_CABLE_YD, DSW_X, DSW_Z0, DV01_WASTE_YD, DVB, DV_REACH, EL_H, EQT, FACE_X, FITTING, FRAME_BASE_Z, FRONT_X, GAP_CORR_Y,
                         IBC3_CAP_EXIT_X, IBC3_DIP_YD, IBC3_DOSE_HOLE, IBC3_DRAW_X, IBC3_JOG_Z, IBC3_LOW_X, IBC3_TEE, IBC4_DRAW_X, IBC4_DRAW_YD, LOW_SPINE_CLEAT_Z,
                         LOW_SPINE_X, LOW_SPINE_YD0, LOW_SPINE_Z, MERGE4, MERGE_CV3_Z, MERGE_CV_DX, MOUTH_BLUE_Z, MOUTH_CLIPS, MOUTH_RECYCLE_X, MOUTH_RECYCLE_Z,
                         MOUTH_SPINE_X, MOUTH_SPINE_YD0, MOUTH_SPINE_Z, MOUTH_WASTE_CLIP_XS, P05_CROSS_Z, P05_LIFT_X, PANEL_TOP_Z, PCAP_H, PH_CUT, PIY, PORT_ELBOW,
                         PORT_REACH, PORT_TURN_YD_IN, PORT_TURN_YD_OUT, POY, PSTACK, PVB_H, PVB_R, PXC, REAR_HOLES, REAR_OUTLINE, RIBBON_LANE_X, RIBBON_SUP_BAR,
                         RIBBON_SUP_TOPS, RIBBON_SUP_TOP_Z, RIBBON_SUP_X, RIBBON_SUP_YD, RIBBON_Z, RP, RPH, S, SB_BRK_H, SB_BX0, SB_FAR_NOTCH, SB_FAR_UP_Z, SB_FAR_Z,
                         SB_FLUSH_OK, SB_NEAR_NOTCH, SB_NEAR_UP_Z, SB_NEAR_Z, SB_RISER_YD_FAR, SB_RISER_YD_NEAR, SB_X0, SB_X1, SHIRT_CLEAT_H, SHIRT_CLEAT_PLIES,
                         SHIRT_CLEAT_W, SHIRT_CLEAT_Z, SHIRT_CLEAT_Z_FAR, SHIRT_HOLES, SHIRT_SCREW_YD, SHIRT_X, SHIRT_Z0, SPINE_CLEAT_H, SPINE_CLEAT_W, SPINE_FACE_NEAR,
                         SPINE_X0, SPINE_X_END, SPINE_Z0, SPINE_Z1, STACK_IN_Z, STN_DRAW_TEE_X, STN_DRAW_TEE_Z, STN_DRAW_YD, STN_FILL_YD, STN_TEE_Z, STN_VALVE_Z,
                         STN_VALVE_ZS, STN_X, STN_YD, SUMP_STRAINER_Z0, TOP_Z, TURN_ARROW_R, UP_SPINE_CLEAT_Z, VALVE_CLIP_OFF_H, VALVE_STANDOFF_YD, WASTE_ENTRY_Z,
                         WASTE_PANEL_Z, X1_CROSS_Z, X1_CV_X, X1_HI_Z, X1_OVER_YD, X1_RISE_CLIP_ZS, X1_RISE_X, X1_SPINE_CLIP_XS, X1_TAB_CLIP_X, X1_TAB_Z1, X1_TEE_Y, X1_TEE_Z,
                         X4_WRAP_Z, XPORT_ADAPTER_X1, XPORT_BACK_X, XPORT_BOX_Y0, XPORT_BOX_Y1, XPORT_CAP_BEYOND, XPORT_IN_X, YD_FAR, YD_NEAR, YW_CUT, _piz, _r5dn, acc_in,
                         acc_out, block_fixing, board_cutouts, dsw_gland_x, fitted, loop_clamp, pair_block, pump_in, pump_out, ribbon_run, sb_block_screw, sb_clip_hole,
                         spine_cleats, spine_profile, sump_pipe_end, support_board_specs, wall_strip_schedule)
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))
sys.path.insert(0, _HERE)
import generate_sketchup_model as ov
import generate_ibc_model as ib                 # owns ibc_stack() (Phase 1)
import tbs_draw as draw                          # shared drawing/material primitives
from tbs_constants import IBC_Z0_BOT, IBC_Z0_TOP
from tbs_constants import WS8_D, WS8_L
from tbs_constants import ACC_BODY_H, ACC_CAP_H, HOSE_CLAMP_BAND_W, HOSE_CLAMP_BAND_T, SIDE_ANGLE_LEG
from tbs_constants import PROC_TRAY_PICKUP_YD
from tbs_constants import CPANEL_Z0, CPANEL_TOP_CLEAR
from tbs_constants import IBC_BOX_DEPTH, ibc_endwall_ring_z
from tbs_constants import CD_STUD_M5_D, CD_STUD_M5_L, CD_NUT_M5_FLANGE_D, CD_NUT_M5_H, CLIP_STUD_SEAT
from tbs_constants import SKID_BLOCK_SCREW_L, END_WALL_T, IBC_WH_HANGER_T, IBC_WH_BACKING_T, IBC_WH_BACKING_W, IBC_WH_CLEAT_LEN, IBC_ENDWALL_PLATED_YDS, IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_H, IBC_ENDWALL_PLATE_T, IBC_ENDWALL_BACKING_W, IBC_ENDWALL_BACKING_T, IBC_ENDWALL_BOLT_DZ, ibc_endwall_ring_x
from tbs_constants import IBC_LASH_RING_YDS, IBC_LASH_RING_BAR_Z, IBC_STRAP_W, IBC_STRAP_T, IBC_STRAP_PAIRS, ibc_strap_path, LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W
from tbs_constants import IBC_BC_CLEAT_T, IBC_BC_CLEAT_LEN, IBC_BC_SCREW_D, IBC_BC_SCREW_L, IBC_BC_SCREW_PITCH, IBC_BU_SCREW_L
from tbs_constants import RWK_RIBBON_TURN_YDS
import ibc_frame_cutlist as cl
from tbs_constants import IBC_FRONT_BAR_X, IBC_BAR_PACKER_T
from tbs_constants import IBC_FRONT_BAR_W, IBC_FOOT_BOLT_EDGE, BUSH_4596K437, WASTE_IBC_Y, BLUE_IBC_Y, IBC_FAR_Y, IBC_D, IBC_CAP_D, IBC_CAP_TOP_Z, IBC_VALVE_Z, IBC_DOSE_HOLE_D, IBC_DOSE_PLUG_D_TOP, IBC_DOSE_PLUG_L, BV_SMC250, BV_367G78, DV_SMC639, CV_SMC685, SV_3525N13, FA_4880K81, NIP_9173K31, PVC40_OD, TEE40_1IN, TEE40_HALF, MA_4880K61, LG_R441008, COUPLING_HALF, WASHER_90295A218, C_PIPE_FITTING, PUMP_YD_SPAN, EXT_FILL_1_H, EXT_DRAIN_3_H, EXT_DRAIN_4_H, STEEL_ANGLE_LEG, STEEL_ANGLE_T, IBC_BAR_ZS, XPORT_BULK_FLANGE_D, XPORT_BULK_FLANGE_T, XPORT_BULK_NUT_T, XPORT_ADAPTER_D, XPORT_CAP_D, XPORT_CAP_L, XPORT_BOX_T, XPORT_BOX_FLANGE, XPORT_BOX_Z0, XPORT_BOX_Z1

DEPTH   = IBC_BOX_DEPTH                  # deep box (≈⅓ tote depth)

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


def fitting_hubs(name, kind, c, back, on, plug, color):
    """A real elbow as two plain hubs, center to socket mouth (a street elbow's plug side: to its shoulder)."""
    size, what = FITTING[kind]
    reach = lambda d: size["J"] if d == plug else size.get("H1", size["H"])
    return "\n".join(draw.ruby_pipe(f"{name} {what}{tail}", c, tuple(p + reach(d) * q for p, q in zip(c, d)), size["M"] / 2, color)
                     for d, tail in ((back, ""), (on, " (second hub)")))


def ribbon_supports():
    """Welded cross-beams butted between the two right-walkway long bearers' inner faces (W6),
    carrying the under-walkway pipe ribbon (the four lines rest on them; no clips — the grating above caps them).  Flat
    bars at intervals in Yd, their tops at the pipes' soffit."""
    p = []
    x0, x1 = RIBBON_SUP_X
    w, t = RIBBON_SUP_BAR
    for yd, top in zip(RIBBON_SUP_YD, RIBBON_SUP_TOPS):
        p.append(draw.ruby_box(f"Ribbon support cross-beam (welded {w}x{t} flat bar)",
                             x0, yd - w / 2, top - t, x1 - x0, w, t, color=draw.C_STEEL))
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


def frame(brackets=True):
    """Deep 4-leg box, shop-welded in one piece: uprights, butt-jointed top and bottom rings and feet, with REAR-panel brackets only."""
    p = []
    ft = ov.IBC_FOOT_PLATE_T                               # foot-plate thickness
    pt = ov.FLOOR_PLATE_T                                  # floor-anchor sub-plate (strongback) thickness
    base = FRAME_BASE_Z                                    # upright base — feet SIT ON the sub-plate on the floor; the post is cut shorter by pt, TOP_Z fixed
    up_yds = (YD_NEAR, YD_FAR - S)
    box_xs = (FRONT_X, BACK_X)
    # The low front Yd-rail is NARROWED (IBC_FRONT_RAIL_W) and flush with the front uprights' +X face so it
    # runs BETWEEN the front foot's two bolts — their heads stay clear (no access holes).
    front_rail_cx = FRONT_RAIL_CX
    for ux in box_xs:                                  # 4 corner uprights
        for yd in up_yds:
            p.append(draw.ruby_box("Frame upright", ux, yd, base, S, S, TOP_Z - base, color=draw.C_STEEL))
    for rz in (base, TOP_Z - S):                           # bottom ring on the foot plate + top ring, rails BUTT between uprights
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
            # BC-C corridor-end connection (Detail B): an L-cleat — a horizontal leg the bar sits on + a FRONT
            # PLATE on the bar's −X face that runs on past the bar end across the upright's whole front face, where
            # it is screwed on after the totes are in (BC-U). The bar drops into the L; 2 self-drillers fix
            # the front plate to the bar's front wall (they secure the bar — the forward thrust bears on the plate).
            llen = IBC_BC_CLEAT_LEN                                                   # leg reach along the bar (Yd)
            leg_y0 = cor_yd - llen if wdir < 0 else cor_yd
            fp_y0 = leg_y0 if wdir < 0 else cor_yd - S                           # front plate: L length + the upright width
            p.append(draw.ruby_box("Bar cleat leg (BC-C)", front_x, leg_y0, bz - lt, bar_d, llen, lt, color=draw.C_STEEL))          # horizontal leg UNDER the bar
            p.append(draw.ruby_box("Bar cleat front plate (BC-C)", front_x - lt, fp_y0, bz - lt, lt, llen + S, bar_h + lt, color=draw.C_STEEL))  # on the bar FRONT (−X) face, over the packer on the upright, screwed to the upright
            pk_y0 = cor_yd if wdir < 0 else cor_yd - S                                # the packer fills the upright-width part of the front plate
            p.append(draw.ruby_box("Bar cleat packer (BC-C, 1/4in)", front_x, pk_y0, bz - lt, pk_t, S, bar_h + lt, color=draw.C_STEEL))
            p += front_plate_screws("BC-C", cor_yd + wdir * llen / 2, bz)
            for col in cl.SCREW_YD_U:
                for row in cl.SCREW_Z_U:
                    p.append(draw.ruby_bolt("BC self-drilling screw #12-14x1-1/4 (BC-U)", front_x - lt, cor_yd - wdir * col, bz + row, IBC_BU_SCREW_L,
                                            radius=scr_r, axis="x", color=C_BOLT, head="base", nut=None, spec="12-14x1-1/4"))
    # Lash rings — the 4 strap front ends, on the top tier's lower bar (the bottom tier carries no strap), pulled up by their straps.
    # Yd positions clear of the corridor-end cleat legs (near leg 956–1046, far leg 1316–1406) so the
    # rings don't intersect them; the inner pair also sets where its strap crosses the top (IBC_LASH_RING_YD_IN).
    for ydh in IBC_LASH_RING_YDS:
        bh, bl, bw, zr = LT_STAY_RING_BASE_H, LT_STAY_RING_BASE_L, LT_STAY_RING_BASE_W, IBC_LASH_RING_BAR_Z + bar_h / 2
        p.append(draw.ruby_box("Lash ring 3028T31 clip", front_x - bh, ydh - bl / 2, zr - bw / 2, bh, bl, bw, color=draw.C_STEEL))
        p.append(draw.ruby_d_ring_3028t31("Lash ring 3028T31", lambda u, v, y=ydh: (front_x - bh / 2, y + u, zr + v)))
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


                                   # X3 / X4 clips + the X1 run on its top edge (the risers moved to the lower spine on the near side)
                                   # draw riser's turn into the panel (X4_WRAP_Z)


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
                     EQT, YW_CUT, PH_CUT, color=draw.C_PLY, holes=REAR_HOLES, hole_axis="x", outline=REAR_OUTLINE)]
    # 18mm ply pump-mount shirt: front face hard behind the ACC body (the deepest, back ≈ PXC+ACC_R),
    # spanning the pump-column height; sits in the chase between the bodies and the rear frame.
    p.append(draw.ruby_box("Pump-mount ply shirt (18mm)", SHIRT_X, YD_NEAR + S, SHIRT_Z0,   # SHIRT_X: module constant
                         EQT, YW_CUT, PANEL_TOP_Z - SHIRT_Z0, color=draw.C_PLY, holes=SHIRT_HOLES, cutouts=ACC_SHIRT_SLOTS, hole_axis="x"))   # top dropped 2191->1900 for the Fan A window (DV-02 is on the skid, Phase 2);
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
    p += spine_cleat_parts("upper")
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


COL_L  = YD_NEAR + 63                    # 1109 — left (Brown-side) pump column
TEE_BR, TEE_CR = TEE40_HALF["D_BODY"] / 2, TEE40_HALF["D_SOCK"] / 2   # tee(): body radius, socket-cuff radius, branch reach
X4_OUT_Z     = IBC_Z0_BOT + IBC_VALVE_Z   # bottom-tier outlet CL (outlets capped; the Blue trunk clip still sits clear of it)
CDK    = "#3A3A42"                       # dark fittings / motor cans
C_CHECK = "#8A2BE2"                      # PURPLE — one-way / check valves (vs YELLOW diverters)
                                         #   1/2in-14 NPSM male ports) → a 13.5mm port stub off the Ø100 body
Z_ACC0  = 1780                            # ACC-01 BOTTOM — raised clear of the pipe runs below it
                                     #   top (z1148); the merge Z (1230) is in the IBC-2 pallet band above it
                                     # near face); the merge tee and the single waste riser sit ON it, so DV-01 needs no turn.
                                     # The ACC-01 Blue outlet shares this lane (GAP_CORR_Y) so both clip to the mouth spine.
                       # branch −X): DV-01 waste runs straight into the branch, DV-02 waste rises into the bottom; ONE riser climbs to IBC-4
                       # each leg is one-way into the tee, so one leg can't back-feed the other and the IBC-4 riser
                       # can't drain back through DV-01 (SMC 685 spring poppet: any orientation — eng-specs/PVDFCHK685-8F8F-B_0_33LB.pdf)
                           # the rear panel (over the frame's rear ring-rail) — the pipe (pinhole kit) AND its
                           # rear-panel clearance hole read this one value.
                                          # shared IBC-4 waste merge — now SURFACE-MOUNTED on the drain-riser
                                          # spine (Yd1195 ≈ spine −Yd face 1206 − pipe radius), so the DV-01
                                          # riser + DV-02 drop both clamp to the spine and only the tote-entry
                                          # stub leaves it.  DV-01 (wall) + DV-02 join here → one entry.
GAPX  = ov.PROC_TRAY_X_R + 12             # 4641 — in the gap between the tray right edge (4629) and the
                                          # frame upright (4673): the ONLY place to cross between the
                                          # outside-rim strip (Yd<80) and the corridor (Rule 5a, around the
                                          # tray).  Cross HORIZONTALLY here at a z clear of the FP rail (z510).
TRAY_STRIP_Y = 60                         # outside the tray near rim (Yd80): the around-the-rim run lane
                                          #   (Blue Z200, waste Z235) clip to ONE spine board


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
    parts = fitted(waypoints) if r == RP else [("run", waypoints)]
    return "\n".join(draw.ruby_pipe_run(name, q[1], r, color=color, elbow_r=elbow_r, **k) if q[0] == "run" else fitting_hubs(name, *q, color) for q in parts)


CAP_BUSH_R = BUSH_4596K437["AF"] / 2
CAP_FITTED = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")          # totes whose cap inflow port carries a line fitting (no plug drawn)
CAP_FITTED_OUT = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")   # totes whose OUTER cap port carries a line (IBC-1/IBC-3 draw, IBC-2 fill)
CAP_DRILLED = ("IBC Blue #1", "IBC Blue #2", "IBC Brown (developer)", "IBC Waste")   # totes drawn through the cap: both cap ports carry lines, bottom outlet capped
                                           # far-upper board's corridor face, under the frame's top rail (Z2229)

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
DV_Z   = 2145                              # 3W-DV-02 center Z — dropped 75mm (room above P-03, top z1950) to
                                            # SeaFlo's ports are underneath); pump-shaped, ports low

#   2-ply spacer block deep (36mm); 2.5mm clear of the ACC-01 back (PXC + ACC_R)

# RP3: #8 × 1-1/4in wood screws, 2 from the corridor (shirt → block) + 2 from the sealed-end side (rear panel → block, driven on the bench,
# above and below the bracket). Each bites one ply of the block; the glue line joins the plies. The shirt comes off alone.
SHIRT_SCREW_N    = 2 * 2 * len(SHIRT_CLEAT_Z) * 2       # 24 — edges × stations × 2 faces × 2 per face


REAR_TOP_Z = X1_CROSS_Z - RP - CPANEL_TOP_CLEAR                # rear panel top: just under the X1 crossing, which passes over it (no hole); the Cct-C
assert YW_CUT == _r5dn((YD_FAR - S) - (YD_NEAR + S)) and PH_CUT == _r5dn(REAR_TOP_Z - CPANEL_Z0), "CPANEL_W / CPANEL_H drifted from the board openings"
SPINE_FAR_FLUSH_OK = True              # spine +Yd face only: COL_R is fixed by the pump-port turn, so its clips get 6.5mm shims, not 18mm
#   cuffs (R = RP + 9) reach ~4mm past the board's corridor face, the run 2.5mm off it
# Drain-pump switches S-05 (P-05) / S-03 (P-03) — IP68 toggles in sealed boxes on the near-upper board, each beside its
# suction valve (they operate together): +X of the BV riser, level with BV-02 / BV-07, clear of their handles (which close toward −X).
from tbs_constants import DSW_BOX_W as DSW_W, DSW_BOX_H as DSW_H, DSW_BOX_D as DSW_D, TOGGLE_BUSH_D, TOGGLE_BUSH_L, TOGGLE_D, TOGGLE_L, DSW_GLAND_OD, DSW_GLAND_L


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
C_CLIP = "#55575e"                            # cushioned P-clip strap


def acc_band_path(reach):
    """The band's inner line in (toward the backing, across), from the front of the body round to the front again: flat
    across the backing at `reach` from the body center, ACC_BAND_HALF each side, then tangent onto the body."""
    d = math.hypot(reach, ACC_BAND_HALF)
    a = math.atan2(ACC_BAND_HALF, reach) + math.acos(ACC_R / d)          # tangent point, off the backing direction
    arc = [(ACC_R * math.cos(q), ACC_R * math.sin(q)) for q in (math.pi - 0.005 - i * (math.pi - 0.005 - a) / 24 for i in range(25))]
    half = arc + [(reach, ACC_BAND_HALF)]
    return half + [(u, -v) for u, v in reversed(half)]


def acc_band_clamp(nm, cx, cy, zc, toward_deg, reach):
    """A worm-drive band clamp round an accumulator body at height zc, threaded behind its backing (toward_deg, plan
    angle) `reach` from the body center: ACC-02 through the cradle block's slot, ACC-01 through the shirt's two slots."""
    c, s = math.cos(math.radians(toward_deg)), math.sin(math.radians(toward_deg))
    inner = acc_band_path(reach)
    k = HOSE_CLAMP_BAND_T
    outer = [(u + k, v + math.copysign(k, v)) if abs(u - reach) < 1e-6 else (u * (1 + k / ACC_R), v * (1 + k / ACC_R)) for u, v in inner]
    pts = [(cx + u * c - v * s, cy + u * s + v * c) for u, v in inner + outer[::-1]]
    return draw.ruby_prism(nm, pts, zc - HOSE_CLAMP_BAND_W / 2, HOSE_CLAMP_BAND_W, color=draw.C_STEEL)


def wall_stud_parts(line, x, y, z):
    """The welded stud and the sunk nut that hold a clip block's first layer to the container wall."""
    return [draw.ruby_cylinder(f"{line} block CD weld stud M5", x, y, z, CD_STUD_M5_D / 2, CD_STUD_M5_L, color=draw.C_STEEL, axis="y"),
            draw.ruby_cylinder(f"{line} block flange nut M5", x, y + CLIP_STUD_SEAT, z, CD_NUT_M5_FLANGE_D / 2, CD_NUT_M5_H, color=draw.C_STEEL, axis="y")]


def block_fixing_parts(nm, at, n, depth):
    """block_fixing() as drawn."""
    got, line = block_fixing(at, n, depth), nm.split(" P-clip")[0]
    if got is None:
        return []
    if got == "stud":
        return wall_stud_parts(line, *at)
    spec, L = got
    k = max(range(3), key=lambda i: abs(n[i]))
    start = [v - EQT * q for v, q in zip(at, n)]
    start[k] -= L if n[k] < 0 else 0
    return [draw.ruby_flat_head(f"Clip block back screw #8 × {'2in' if L == SKID_BLOCK_SCREW_L else '1-1/4in'} ({line})", *start, WS8_D / 2, L, axis="xyz"[k],
                                head_end=-n[k], color=draw.C_STEEL, spec=spec)]


def clip_on_block(nm, cx, cz, face_y, pipe_y, vertical, rp=RP, foot=CLIP_FOOT, flush_ok=False, tab=1, face_axis="y", block=None, strip=None):
    """A pipe loop clamp (loop_clamp(rp), at its drawing size) on a ply-offcut standoff block: the cushioned loop
    wraps the pipe, its tab lies flat on the block and screws into it; the block fills from the backing face to the
    loop's outside.  The backing face is a Yd plane (face_axis "y": `cx` = the pipe's X, `face_y`/`pipe_y` = Yd) or an
    X plane (face_axis "x": `cx` = the pipe's Yd, `face_y`/`pipe_y` = X).  The tab runs along the face off a vertical
    pipe (`vertical` = along Z), along Z off a horizontal one (running along the face), on the `tab` side (+1 / -1).
    `block` = the block's own extent (h0, h1, z0, z1) where it carries a neighbor's clip too, or False on that neighbor.
    `strip` = (h0, h1, the studs' h) of a first layer that reaches sideways to a flat of the container wall (wall_clip_strip).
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
        if strip:
            out.append(box(nm + " back layer (18mm ply)", strip[0], n0, cz - foot / 2, strip[1] - strip[0], EQT, foot, draw.C_PLY))
            for h in strip[2]:
                out += wall_stud_parts(nm.split(" P-clip")[0], *w(h, face_y, cz))
            n0 += EQT
        if block is False:
            pass
        elif block:
            out.append(box(nm + " shim block (ply offcut)", block[0], n0, block[2], block[1] - block[0], n1 - n0, block[3] - block[2], draw.C_PLY))
        elif vertical:
            out.append(box(nm + " shim block (ply offcut)", cx + lo, n0, cz - foot / 2, ext, n1 - n0, foot, draw.C_PLY))
        else:
            out.append(box(nm + " shim block (ply offcut)", cx - foot / 2, n0, cz + lo, foot, n1 - n0, ext, draw.C_PLY))
        if block is not False and not strip:
            mid = (block[0] + block[1]) / 2 if block else cx
            out += block_fixing_parts(nm, w(mid, face_y, cz), w(0, s, 0), n1 - n0)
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




#   (the Cct-C cables run down the shirt/rear-panel chase from the busbar on the rear panel's front face, so they
#   pass through the shirt only)

def valve_riser(tag, x, z):
    """Ply riser block (18mm offcuts) from the near board face out to a stand-off valve's lugged body (SMC 250,
    handle −X), so the valve bears on the board."""
    b, y0 = BV_SMC250, YD_NEAR + EQT
    return draw.ruby_box(f"{tag} ply riser block (18mm ply offcuts)", x - b["BLK_UP"], y0, z - b["L"] / 2,
                         b["BLK_UP"] + b["BLK_DN"], VALVE_STANDOFF_YD - b["BLK_W"] / 2 - y0, b["L"], color=draw.C_PLY)


def spine_cleat_parts(which):
    """The cleats of one spine board, with their screws."""
    names = {"upper": "Drain-riser upper spine cleat (18mm ply)", "lower": "Drain-riser lower spine cleat (18mm ply)", "mouth": "Mouth spine rear cleat (18mm ply)"}
    p = []
    screw = lambda nm, x, y, z, L, axis, d, spec: draw.ruby_flat_head(nm, x - (L if axis == "x" and d < 0 else 0), y - (L if axis == "y" and d < 0 else 0), z,
                                                                      WS8_D / 2, L, axis=axis, head_end=-d, color=draw.C_STEEL, spec=spec)
    for name, box, panel, dx, board, dy in spine_cleats():
        if name != which:
            continue
        p.append(draw.ruby_box(names[name], *box, color=draw.C_PLY))
        p += [screw("Spine cleat screw #8 × 2in (rear panel)", x, y, z, SKID_BLOCK_SCREW_L, "x", dx, "90031A205") for x, y, z in panel]
        p += [screw("Spine cleat screw #8 × 1-1/4in (spine)", x, y, z, WS8_L, "y", dy, "90031A201") for x, y, z in board]
    return p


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
        p += spine_cleat_parts("lower")
    for rx, zb, zt in () if part == "boards" else ((IBC4_DRAW_X, STACK_IN_Z, z1), (MERGE4[0], z0, WASTE_ENTRY_Z)):
        for frac in (0.25, 0.75):
            p.append(clip_on_block("Spine riser P-clip", rx, int(zb + (zt - zb) * frac), face, IBC4_DRAW_YD, True, flush_ok=True))
    return "\n".join(p)


def mouth_spine():
    """The corridor-mouth spine board: the DV-01 waste (Z235) and ACC-01 Blue outlet (Z200) crossings clip to its
    −Yd face; on the floor-anchor sub-plate, cleated to the rear panel at +X; P-02→ACC-02 passes through its hole."""
    (x0, x1), (z0, z1), y0 = MOUTH_SPINE_X, MOUTH_SPINE_Z, MOUTH_SPINE_YD0
    p = [draw.ruby_box("Mouth spine board (18mm ply)", x0, y0, z0, x1 - x0, EQT, z1 - z0, color=draw.C_PLY,
                       holes=[(MOUTH_RECYCLE_X, MOUTH_RECYCLE_Z, RPH)], hole_axis="y")] + spine_cleat_parts("mouth")
    for cx, cz, tb in MOUTH_CLIPS:
        p.append(clip_on_block("Mouth spine P-clip", cx, cz, y0, GAP_CORR_Y, False, tab=tb, flush_ok=SB_FLUSH_OK))
    for cx in MOUTH_WASTE_CLIP_XS:   # the DV-02 waste run passes the board's +Yd face
        p.append(clip_on_block("Mouth spine P-clip (DV-02 waste)", cx, WASTE_PANEL_Z, y0 + EQT, RWK_RIBBON_TURN_YDS[2], False, flush_ok=SB_FLUSH_OK))
    return "\n".join(p)


SB_SIDES = ("far", "near", "near-upper", "far-upper")   # the pump-run support boards, in build order


def support_boards(sides=SB_SIDES):
    """The side-wall ply run-support boards + TEK-screwed L-brackets + riser P-clips (#29), built from
    support_board_specs().

    `sides` selects which boards to emit (far / near / near-upper / far-upper) so the construction
    sequence can stage the FAR boards on a later click; defaults to all (overview/water)."""
    p = []
    L, T = SIDE_ANGLE_LEG, STEEL_ANGLE_T             # 1-1/4×1-1/4×3/16 angle leg · thickness
    sb = {s["side"]: s for s in support_board_specs() if s["side"] in sides}
    for s in sb.values():
        side, ddir, back_yd, (z0, z1) = s["side"], s["ddir"], s["back_yd"], s["z"]
        p.append(draw.ruby_box(f"Pump-run support board ({side}, 18mm ply)", SB_BX0, s["by"], z0, s["w"], s["t"], z1 - z0,
                               color=draw.C_PLY, cutouts=s["cutouts"], hole_axis="y"))   # ONE sheet, valve windows routed out
        for px, xdir, bz in s["brackets"]:
            # ONE piece of 1-1/4×1-1/4×3/16 angle: a leg flat on the post inner face (CSK thread-cutting screws, SP2) and a
            # landing leg behind the ply back face (the ply bolts to it, SP1).
            yc = back_yd + (T if ddir < 0 else -T)      # landing leg's outer face
            sy = ddir                                    # from the corner toward the ply
            prof = [(px, yc), (px + xdir * L, yc), (px + xdir * L, yc + sy * T), (px + xdir * T, yc + sy * T),
                    (px + xdir * T, yc + sy * L), (px, yc + sy * L)]
            p.append(draw.ruby_prism(f"Support L-bracket ({side}, 1-1/4×1-1/4×3/16 angle)", prof, bz - SB_BRK_H / 2, SB_BRK_H, color=draw.C_STEEL))
        for c in s["clips"]:
            p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"]))
    for side in ("near", "far", "far-upper", "near-upper"):
        if side in sb:
            for c in sb[side]["extra_clips"]:
                p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], **c["kw"]))
            if side == "near":
                p.append(mouth_spine())
    return "\n".join(p)


def equipment(boards=("far", "near", "near-upper", "far-upper")):
    """The corridor pump panel: P-01 Blue, [P-04 tray-drain], P-05 Brown-drain, P-03 Waste-drain,
    ACC-01, [SV-02 + 3W-DV-02].  (P-02 + the filters live on the pinhole wall.)  Pumps UPRIGHT.

    The tray-sump processing (P-04, SV-02, 3W-DV-02) lives on the filter skid, so it is not here; P-02
    (the recycle pump) takes P-04's old column slot."""
    p = []
    pumps = [("Pump P-01 (Blue supply)", "P-01"),
             ("Pump P-05 (Brown drain)", "P-05"), ("Pump P-03 (Waste drain)", "P-03")]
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
                            ACC_Z0 + ACC_BODY_H / 2, toward_deg=0, reach=ACC_SHIRT_REACH))   # body stands 2.5mm off the shirt: the band pulls it home
    # P-02 (recycled-spray pump) RELOCATED from the pinhole wall to the corridor column, in P-04's
    # vacated slot — IBC-3 buffer (corridor) → P-02 → ACC-02 (on the filter skid).  Upright like the
    # rest of the column: IN −Yd (from the IBC-3 tap), OUT +Yd (to the ACC-02 cross-panel run).
    p += pump_unit("Pump P-02 (Brown recycle)", PXC, CTR_Y, PSTACK["P-04"], axis="y")
    p.append(support_boards(sides=boards))       # #29 — side-wall ply run-support boards + L-brackets
    return "\n".join(p)


def sump_strainer():
    """The tray-sump pickup: a Lifegard R441008 low-profile strainer face-down in the pressed well, its spigot pushed into a
    1/2in slip coupling glued on the suction pipe end (pull it out to clean). SHARED single source for the corridor sump
    run and the pw/water.skp tray plumbing. Returns (ruby, pipe end) — the suction pipe starts at the coupling's socket bottom."""
    lg, cu, x, y, z0 = LG_R441008, COUPLING_HALF, ov.PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD, SUMP_STRAINER_Z0
    zc = z0 + lg["DISC_T"]
    rb = [draw.ruby_cylinder("Tray sump strainer grille (Lifegard R441008)", x, y, z0, lg["DISC_D"] / 2, lg["DISC_T"], color=C_PIPE_FITTING, axis="z"),
          draw.ruby_cylinder("Tray sump strainer coupling (1/2in slip)", x, y, zc, cu["D"] / 2, cu["L"], color=C_PIPE_FITTING, axis="z")]
    return "\n".join(rb), sump_pipe_end()


def dosing_plug():
    """The 9277K33 tapered plug in IBC-3's citric-acid dosing hole, drawn as two steps of its taper (small
    end in the hole). It sits on the tote, so it rides the IBC top-caps tag, not the corridor plumbing."""
    hx, hy, hz = IBC3_DOSE_HOLE
    return "\n".join([
        draw.ruby_cylinder("IBC-3 citric-acid dosing plug (9277K33)", hx, hy, hz,
                           (IBC_DOSE_HOLE_D + IBC_DOSE_PLUG_D_TOP) / 4, IBC_DOSE_PLUG_L / 2, color="#E02020", axis="z"),
        draw.ruby_cylinder("IBC-3 citric-acid dosing plug (9277K33) top", hx, hy, hz + IBC_DOSE_PLUG_L / 2,
                           IBC_DOSE_PLUG_D_TOP / 2, IBC_DOSE_PLUG_L / 2, color="#E02020", axis="z")])


def plumbing(part="all", tote_side=None):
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
    def pin(k):  return (PXC, PIY, _piz(k))              # IN  tip (−Yd manifold side)
    def pout(k): return (PXC, POY, _piz(k))             # OUT tip (+Yd manifold side)
    # ── #29 — braided ½" flex jumper on BOTH ports of every corridor pump (vibration isolation, 2026-08-07).
    #    A short corrugated jumper de-couples each pump from the rigid PVC run so vibration can't fatigue a
    #    solvent-weld joint. IN leaves −Yd, OUT leaves +Yd (manifold convention); _flex_jumper caps it inside
    #    the first segment so it can't overshoot the turn. P-04's suction (1" tray hose) + its discharge
    #    jumper live on the skid (pinhole panel), so only the 4 corridor pumps are jumpered here.
    # (pump flex jumpers are placed per run, AFTER each port turn — see port_jumper())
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
    for c in next(s for s in support_board_specs() if s["side"] == "near")["valve_clips"]:
        p.append(clip_on_block(c["name"], c["x"], c["z"], c["face"], c["pipe"], True))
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


def drains_ports(tote_side=None):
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
