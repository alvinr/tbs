# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""corridor_at.py — where the corridor pumps, valves, lines, boards and tote caps stand, in container coordinates; no drawing."""
import math

from tbs_constants import (ACC_BODY_H, ACC_CRADLE_W, ACC_D, ACC_SLOT_H, BROWN_IBC_Y, BUSH_4596K437, BUSH_BODY_L, BV05_CLIP_ZS, BV05_X, BV_367G78, BV_SMC250, CLIP_STUD_HOLE_D,
                           CLIP_STUD_POCKET_D, CORRIDOR_YD_FAR, CORRIDOR_YD_NEAR, COUPLING_HALF, CPANEL_ACC_Z0, CPANEL_CHASE_PLIES, CPANEL_FRAME_X, CPANEL_H, CPANEL_PUMP_BASE_Z,
                           CPANEL_PUMP_CX, CPANEL_SHIRT_X, CPANEL_SHIRT_Z0, CPANEL_SHIRT_Z1, CPANEL_W, CPANEL_X, CPANEL_X1_BOARD_TOP_Z, CV_SMC685, C_LEN, DSW_BOX_W as DSW_W,
                           DIP_ADAPTER_HANG, DSW_GLAND_INSET, DV_SMC639, END_WALL_T, EQPANEL_T, EXT_DRAIN_3_H, EXT_DRAIN_4_H, EXT_FILL_1_H, FLOOR_PLATE_T, HOSE_CLAMP_BAND_T, IBC_BOTTLE_TOP_Z,
                           IBC_CAGE_RAIL_W, IBC_CAP_PORT_OFF, IBC_CAP_TOP_Z, IBC_COL_X, IBC_D, IBC_FAR_Y, IBC_FOOT_PLATE_T, IBC_FRAME_RHS, IBC_FRAME_TOP_Z, IBC_H_1000,
                           IBC_H_STK_1000, IBC_PALLET_H, IBC_STACK_CAP_CLEAR, IBC_W, IBC_Z0_BOT, IBC_Z0_TOP, LC_3225T251, LC_3225T27, LC_3225T34, LG_R441008, MA_4880K61,
                           PICKUP_STRAINER_GAP, PROC_TRAY_DRAIN_X, PROC_TRAY_FLOOR_Z_LOW, PROC_TRAY_PICKUP_YD, PROC_TRAY_SHEET_T, PROC_TRAY_SUMP_Z, PROC_TRAY_X_R, PUMP_BODY_H,
                           PUMP_CAP_H, PUMP_PIPE_OD, PUMP_YD_SPAN, PVC40_EL90_G, PVC40_EL90_H, PVC40_EL90_PAIR, PVC45_SOCKET, PVC45_STREET, PVC90_SOCKET, RWK_BEARER_W, RWK_PIPE_CREST_YDS,
                           RWK_PIPE_FOOT_YDS, RWK_PIPE_LEAN_YDS, RWK_PIPE_LEVEL, RWK_PIPE_Z0, RWK_PIPE_Z1, RWK_RIBBON_TURN_YDS, RWK_X_L, RWK_X_R, SB_CLIP_SCREW_EDGE_MIN,
                           SKID_BLOCK_SCREW_L, SMS14_L, SP1_HOLE_IN, STEEL_ANGLE_T, TAP_CLIP_ZS, TAP_X, TEE40_HALF, TEENUT_M6_FLANGE_D, W7_PLY_CHAMFER, WALKWAY_GRATE_T, WALKWAY_H,
                           WASHER_90295A218, WS8_D, WS8_HEAD_D, WS8_L, XPORT_ADAPTER_L, XPORT_BOX_CLR, XPORT_BULK_FLANGE_T, XPORT_BULK_L, XPORT_CAP_D, XPORT_CAP_L,
                           XPORT_NPT_ENGAGE, on_inner_flat, wall_clip_strip)

def cap_ports(yd, z0):
    """(inflow-port, vent-port) centers (x, y, z_top) on a tote's top cap. The inflow port faces the corridor
    (+Yd on the near column, −Yd on the far column), the vent port the outer wall."""
    xc, yc, zt = IBC_COL_X + IBC_W / 2, yd + IBC_D / 2, z0 + IBC_CAP_TOP_Z
    to_corr = 1 if yd < IBC_FAR_Y else -1
    return (xc, yc + to_corr * IBC_CAP_PORT_OFF, zt), (xc, yc - to_corr * IBC_CAP_PORT_OFF, zt)


# ── deep-box frame geometry (from the fork; one source) ──
S       = IBC_FRAME_RHS               # 50.8×50.8 RHS (2×2×0.120in)
TOP_Z   = IBC_FRAME_TOP_Z                # 2280 — frame top (frame-bound: it does not follow the totes up their mats)

# Equipment-panel top — DROPPED to the underside of the Fan A exhaust baffle so the corridor is
# open across the fan window (Z1900-2100), letting air pass THROUGH the panel to Fan A.  Tied to
# the fan so it can't drift (was DV_Z+DVB=2191, a stale Phase-1 tie to the now-relocated DV-02).
PANEL_TOP_Z = CPANEL_SHIRT_Z1   # 1900 — pump-shirt top: clear under Fan A's baffle duct and the ceiling cable lanes
YD_NEAR, YD_FAR = CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR   # plumbing-corridor edges
FRONT_X = CPANEL_FRAME_X                 # 4673 — front uprights on the wall-bar line

BACK_X  = CPANEL_X                        # 5123 (= FRONT_X + DEPTH) — the REAR panel plane (pumps mount here, face -X)
EQT     = EQPANEL_T                    # 18mm ply

# Frame base + FRONT bottom Yd-rail X-center, hoisted to module scope so the 2D corridor
# section (generate_walkway_sections Sheet 4) draws the SAME rail box from one source.  The
# feet sit on the floor-anchor sub-plate + foot plate, so the base ring floats at FRAME_BASE_Z
# (not on the floor); the front rail is narrowed + flush with the front uprights' +X face.
FRAME_BASE_Z  = FLOOR_PLATE_T + IBC_FOOT_PLATE_T          # 20 — upright/rail base Z

# ── Under-walkway pipe RIBBON ────────────────────────────────────────────────
# The four corridor↔pinhole-wall lines run side by side as a flat ribbon under the right-walkway grate, between its two
# long beams. At the near cantilever arm they step up over the steel on real 45° elbows, inside the depth of the grating
# and under a cover plate (tbs_constants RWK_PIPE_*, RWK_OPEN_*, RWK_COVER_*). ribbon_run() returns the traverse.
RIBBON_Z       = WALKWAY_H - WALKWAY_GRATE_T - PUMP_PIPE_OD / 2   # 104.35 — FLUSH: pipe crown at the

#   deck underside (Z115); the whole over-tray run clears the spray-carriage crown (Z66) by ~28mm.
# 4 flat ribbon lanes, DERIVED to sit evenly in the clear channel BETWEEN the walkway long beams (inner
# outboard face .. outer inboard face), clear of both beams.
_LANE_R, _LANE_CLR = 10.5, 10                                   # OD21 ribbon radius / min gap from each beam face
_ch_out = RWK_X_R - RWK_BEARER_W - _LANE_CLR - _LANE_R    # outermost lane centre (off the outer-beam inboard face)
_ch_in  = RWK_X_L + RWK_BEARER_W + _LANE_CLR + _LANE_R    # innermost lane centre (off the inner-beam outboard face)
RIBBON_LANE_X  = [round(_ch_out - i * (_ch_out - _ch_in) / 3) for i in range(4)]   # [4503,4469,4434,4400], index-matched to RWK_RIBBON_TURN_YDS
RIBBON_SUP_YD  = [200, 450, *RWK_PIPE_LEAN_YDS]  # welded cross-beam supports along the under-grate ribbon span
RIBBON_SUP_BAR = (25, 3)                        # cross-beam flat bar: width (Yd) × thickness
RIBBON_SUP_L   = 143                            # whole-mm cut, centered in the 143.4 gap between the long beams' inner faces
_rib_c         = (RWK_X_L + RWK_X_R) / 2   # (0.2mm each side, taken up by the W6 fillet)
RIBBON_SUP_X   = (_rib_c - RIBBON_SUP_L / 2, _rib_c + RIBBON_SUP_L / 2)
RIBBON_SUP_TOP_Z = round(RIBBON_Z - PUMP_PIPE_OD / 2, 2)  # bar top = the flush ribbon lines' soffit: the pipes rest on it
RIBBON_SUP_TOPS = [RIBBON_SUP_TOP_Z] * 3 + [round(RWK_PIPE_Z0 - PUMP_PIPE_OD / 2, 2)]     # the last bar sits 1.8mm lower
BLUE_TRUNK_HANDOFF_X = PROC_TRAY_X_R + 62     # 4691 — in the tray-edge↔upright gap, clear of the X4 pickup (X4637); PAST the tray
BLUE_TRUNK_HANDOFF_Z = RIBBON_Z + 50            # the corridor trunk hands off here; the ribbon run carries the elbow


def ribbon_run(i, corridor_pt, near_pt):
    """Waypoints for ribbon lane i (0..3), from the CORRIDOR connection (X in the corridor, past the tray edge) to the
    pinhole-wall (near-rim) connection: straight −X into the lane at the turn Yd, over the near cantilever arm on 45° elbows,
    then under the grating to the near rim, leaning up to the deck-flush height between the last two support bars. A lane of
    RWK_PIPE_LEVEL enters at the crest height; the others come in low and step up."""
    lx, cy, ny = RIBBON_LANE_X[i], corridor_pt[1], near_pt[1]
    (b1, b2), (a1, a2), (hi, lo) = RWK_PIPE_CREST_YDS, RWK_PIPE_FOOT_YDS, RWK_PIPE_LEAN_YDS
    level = i in RWK_PIPE_LEVEL
    assert corridor_pt[2] == (RWK_PIPE_Z1 if level else RWK_PIPE_Z0), f"ribbon lane {i} enters at the wrong height"
    step = [] if level else [(lx, a2, RWK_PIPE_Z0), (lx, b2, RWK_PIPE_Z1)]
    pts = [corridor_pt, (lx, cy, corridor_pt[2]), *step, (lx, b1, RWK_PIPE_Z1), (lx, a1, RWK_PIPE_Z0),
           (lx, lo, RWK_PIPE_Z0), (lx, hi, RIBBON_Z), (lx, ny, RIBBON_Z), (lx, ny, near_pt[2]), near_pt]
    out = [pts[0]]                                 # drop consecutive duplicates (near_pt may sit on the lane)
    for q in pts[1:]:
        if q != out[-1]:
            out.append(q)
    return out


def _real_fittings():
    """{corner point: fitting} of the ribbon's elbows drawn at the maker's size, where the room is tight: the 45° pairs at the
    arm and the four turns into the corridor."""
    (b1, b2), (a1, a2), out = RWK_PIPE_CREST_YDS, RWK_PIPE_FOOT_YDS, {}
    for i, x in enumerate(RIBBON_LANE_X):
        level = i in RWK_PIPE_LEVEL
        out |= {(x, a1, RWK_PIPE_Z0): "street", (x, b1, RWK_PIPE_Z1): "45", (x, RWK_RIBBON_TURN_YDS[i], RWK_PIPE_Z1 if level else RWK_PIPE_Z0): "90"}
        out |= {} if level else {(x, a2, RWK_PIPE_Z0): "street", (x, b2, RWK_PIPE_Z1): "45"}
    return {tuple(round(q, 2) for q in k): v for k, v in out.items()}


REAL_FITTINGS = _real_fittings()
FITTING = {"45": (PVC45_SOCKET, "45° elbow"), "street": (PVC45_STREET, "45° street elbow"), "90": (PVC90_SOCKET, "90° elbow")}      # sizes and name


def fitted(pts):
    """A line split at its REAL_FITTINGS: [("run", points) | (fitting, center, way to the previous point, way to the next, the arm that is a
    plug or None)]. A run ends at the bottom of the fitting's socket; a street elbow's plug sits in its neighbor's socket, with no pipe between."""
    kind = [REAL_FITTINGS.get(tuple(round(float(q), 2) for q in p)) for p in pts]
    out, run = [], [pts[0]]
    toward = lambda a, b: tuple((q - p) / math.dist(a, b) for p, q in zip(a, b))
    for k in range(1, len(pts)):
        c = pts[k]
        if kind[k] is None or k == len(pts) - 1:
            run.append(c)
            continue
        back, on = toward(c, pts[k - 1]), toward(c, pts[k + 1])
        plug = next((d for d, n in ((back, k - 1), (on, k + 1)) if kind[k] == "street" and kind[n] == "45"), None)
        size = FITTING[kind[k]][0]
        end = lambda d: tuple(p + (size.get("J1", size["J"])) * q for p, q in zip(c, d))
        if {kind[k], kind[k - 1]} != {"street", "45"}:
            out.append(("run", [*run, end(back)]))
        out.append((kind[k], c, back, on, plug))
        run = [end(on)]
    return out + [("run", run)]


# Cut-defining Z/X bounds of the ply shirt + drain-riser spine — named so the Plywood Cut Sheets
# generator derives the same piece sizes (single source; it can't drift from this model).
SHIRT_Z0    = CPANEL_SHIRT_Z0    # 325 — pump-shirt bottom Z (raised to clear the brown P-05 inlet elbow at z298-318)
SPINE_Z0    = EXT_DRAIN_3_H - 40   # UPPER drain-riser spine bottom Z: cut just under the X3 clip — it carries only the far-face

LOW_SPINE_Z = (280, 1600)          # LOWER drain-riser spine Z: bottom over the low waste merge tee (top Z267); top under the IBC-4

X1_TEE_Z = EXT_FILL_1_H                                     # X1 fill run Z — clipped flush to the upper spine's far face with the X3 / X4 lines (X1_TEE_Y below); passes under Fan A
SPINE_Z1    = X1_TEE_Z + PUMP_PIPE_OD / 2 + 5   # drain-riser spine top: just over the X1 fill run clipped to its near face; kept under Fan A's duct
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


# ── corridor-panel equipment placement (equipment hangs −X off the rear panel) ──
FACE_X = BACK_X                          # 5123 — rear-panel plane; equipment hangs −X toward the mouth

COL_R  = 1241                            # far-face X-port lane (P-05→X3 Brown + P-03→X4 waste) = PORT_TURN_YD_OUT − 2 elbows, so the

#   port-turn → lane jog gets two full elbow tangents; 6.5mm block off the spine +Yd face (deferred: <18mm, spine review)
# X1/X3/X4 recess box (mild steel, welded into the sealed end wall): the ports sit on its back plate, the bulkhead flange,
# camlock adapter and dust cap inside it, so nothing projects past the wall's outer skin (inside the ISO envelope).
XPORT_CAP_BEYOND = 24                   # dust cap past the adapter's cam end: lanyard lug (2-25/32 − 2-7/32in) + its end wall
XPORT_STACK = XPORT_BULK_FLANGE_T + XPORT_ADAPTER_L - XPORT_NPT_ENGAGE + XPORT_CAP_BEYOND   # back plate → cap end
XPORT_BACK_X = C_LEN + END_WALL_T - XPORT_STACK - 5          # back plate OUTER face: the cap ends 5mm inside the wall skin
XPORT_IN_X = XPORT_BACK_X - (XPORT_BULK_L - XPORT_BULK_FLANGE_T)  # bulkhead's inner (FNPT) end — the 1/2in line lands here via the reducing bushing
XPORT_ADAPTER_X1 = XPORT_BACK_X + XPORT_BULK_FLANGE_T + XPORT_ADAPTER_L - XPORT_NPT_ENGAGE
XPORT_CAP_X = XPORT_ADAPTER_X1 - (XPORT_CAP_L - XPORT_CAP_BEYOND) / 2 + XPORT_CAP_BEYOND / 2   # cap mid-X (label tip)
XPORT_BOX_Y1 = COL_R + XPORT_CAP_D / 2 + XPORT_BOX_CLR          # inner far side: cap edge + clearance (the far tote cage is at Yd1316)
XPORT_BOX_Y0 = XPORT_BOX_Y1 - 150                               # 150 inner width — hand room on the near side for the hose coupler
assert SPINE_X_END < XPORT_IN_X - 5, "upper spine end runs into the X-port bulkheads"
CTR_Y  = (YD_NEAR + YD_FAR) / 2          # 1181 — corridor center
RP     = PUMP_PIPE_OD / 2            # 1/2" pipe radius
EL_H   = PVC40_EL90_G["1/2"]             # 1/2" elbow: center to socket bottom

# CLIP STANDOFF RULE: every pipe P-clip sits on a ply-offcut block and the pipe's surface stands at
# least CLIP_SHIM (one 18mm ply thickness) off its backing face, so in-line fittings / check valves /
# couplings clear the face.  `clip_on_block()` draws block + strap; lanes below are set from it.
CLIP_SHIM = EQT
SPINE_FACE_NEAR = 1206                   # drain-riser spine −Yd face
SPINE_RISER_YD  = SPINE_FACE_NEAR - CLIP_SHIM - RP   # 1177.5 — the three waste risers + the IBC-4 merge

X4_WRAP_Z       = 1640   # IBC-4 draw riser turns off the spine here (BV-15's lever has hand room under the P-03 cable clips above), −X through panel + shirt in the pump gap (z1520–1740), below BV-07

DVB    = DV_SMC639["BODY"]               # diverter body block (SMC 639)
DV_REACH = 33                            # pipe end from the diverter center: 9mm into the side ports, 17mm into the inlet

# UPRIGHT pump (filter-style): a vertical body + cap with BOTH ports out the TOP, exiting along
# ±X (face dir), offset ±26 in Yd (OUT +Yd, IN −Yd).  All pumps (incl. the wall P-02) conform.
PVB_R, PVB_H, PCAP_H = 50, PUMP_BODY_H, PUMP_CAP_H   # vertical body radius / height, head/cap height
PORT_REACH = PUMP_YD_SPAN / 2            # 63.5 — center → port tip (Shurflo 2088-554-144: 5.00in/127mm across the

PORT_ADAPTER_L = 16.5                    # 1/2in FNPT×slip adapter threaded onto each port; the turn elbow seats on it
PXC     = CPANEL_PUMP_CX                  # 5003 — pump body center X (upright, in front of the panel)
BV_FWD_X = 4770                           # BV-02/BV-07 forward-loop riser X — pulled toward the walkway edge (near the front post inner face 4704.8) for operator reach (#29)

# Bottom-tier cap inflow: in through the cage mesh between the bottle top and the cage top rail, then up into
# the open underside of the upper pallet and down into the cap port (IBC_STACK_CAP_CLEAR over the cap).
CAP_HI_Z   = IBC_Z0_BOT + IBC_CAP_TOP_Z + IBC_STACK_CAP_CLEAR - RP - 4            # bottom tote: over its cap, under the upper pallet deck
STACK_IN_Z = CAP_HI_Z - PVC40_EL90_PAIR                                         # bottom tote: one elbow pair lower, between its bottle top and its cage rail
assert STACK_IN_Z - RP - (IBC_Z0_BOT + IBC_BOTTLE_TOP_Z) > 10, "a cap line lies on the bottle"
IBC4_DRAW_X = 5192          # IBC-4 draw lane: between the rear frame upright (X≤5174) + the Cct C drops (X5168) and the cap rim (X5217), −X of the waste inflow (X5293+) so the two never cross;

#   the line leaves the cap −X, drops to STACK_IN_Z, runs −Yd through the spine and rises up its −Yd face
BV15_X = 4900               # BV-15 on the IBC-4 draw's Z1700 run toward the mouth, +X of the drain-pump switch boxes (X4810–4860)
WASTE_ENTRY_Z = STACK_IN_Z   # IBC-4 inflow corridor crossing (the spine hole follows it)

IBC4_DRAW_YD = SPINE_RISER_YD - 25    # IBC-4 draw riser + the single waste riser: one lane, clipped flush to the lower spine
DV01_WASTE_YD = IBC4_DRAW_YD          # DV-01 waste lane across the corridor — 25mm −Yd of the riser plane (the mouth spine's

MOUTH_WASTE_Z = 235    # DV-01 port Z = the DV-01 waste crossing (pinhole kit DV01_CZ reads this)
MERGE4 = (IBC_COL_X + 750, DV01_WASTE_YD, MOUTH_WASTE_Z)   # (5443,1152,235) LOW waste merge tee ON the DV-01 lane (run along Z,

MERGE_CV_DX = 90       # CV-2 sits on the DV-01 leg this far −X of the merge tee; CV-3 on DV-02's short rise under it (MERGE_CV3_Z) —

MOUTH_BLUE_Z  = 200    # ACC-01 Blue outlet crossing — 35mm under the waste crossing, same Yd lane
MERGE_CV3_Z = MERGE4[2] - TEE40_HALF["HALF"] - CV_SMC685["L"] / 2 - 4   # CV-3 center on DV-02's rise, just under the tee's bottom socket
WASTE_PANEL_Z = RWK_PIPE_Z0   # DV-02 waste leg runs STRAIGHT at the lane's own Z from the walkway crossing through

MOUTH_RECYCLE_Z = RWK_PIPE_Z1  # 128.9 — P-02→ACC-02 crossing of the corridor mouth: over the DV-02 waste run, through the mouth spine

GAP_CORR_Y = DV01_WASTE_YD                # corridor-side Blue approach Yd — the DV-01 waste lane, so the two mouth crossings

# Mouth spine: ONE 18mm ply board on edge along the corridor (+X), standing on the floor-anchor sub-plate behind
# the two mouth crossings (clipped flush to its −Yd face); far end cleated to the rear panel's −X face.  The
# P-02→ACC-02 crossing passes through a drilled hole in it; the DV-02 waste run passes just +Yd of its plane.
MOUTH_SPINE_X   = (FRONT_X + S + 6, BACK_X)     # clear of the front frame's Yd rail → rear-panel face
MOUTH_SPINE_Z   = (FLOOR_PLATE_T, 280)       # on the sub-plate; top above the waste clips
MOUTH_WASTE_CLIP_XS = (4800, 5040)              # DV-02 waste clips on the +Yd face, either side of the P-02→ACC-02 hole
MOUTH_RECYCLE_X = 4900                          # P-02→ACC-02 crossing X (−X of the ACC-01/P-01 column) — drilled through the spine
SPINE_CLEAT_W   = 2 * EQT - 1                   # 35 — spine → rear-panel cleat width: cut from a 35mm offcut strip (plywood band C1), 1mm under the 2-ply stack it laps
MOUTH_CLEAT     = (SPINE_CLEAT_W, 100)          # rear cleat X × Z (screwed to the board's +Yd face and the rear panel)

MOUTH_CLIPS = ((4790, MOUTH_WASTE_Z, 1), (5060, MOUTH_WASTE_Z, 1), (4760, MOUTH_BLUE_Z, -1), (4960, MOUTH_BLUE_Z, -1))   # (X, Z, tab)


def pump_out(cx, cy, cz0, axis="x", face=1):
    pz = cz0 + PVB_H - 18
    return (cx + face * PORT_REACH, cy, pz) if axis == "x" else (cx, cy + face * PORT_REACH, pz)


def pump_in(cx, cy, cz0, axis="x", face=1):
    pz = cz0 + PVB_H - 18
    return (cx - face * PORT_REACH, cy, pz) if axis == "x" else (cx, cy - face * PORT_REACH, pz)


TURN_ARROW_R = 40                              # one arrow size on every valve, whatever its lever length

# Pumps in a SINGLE vertical column (like the filter row) at (PXC, CTR_Y); IN −Yd / OUT +Yd.
# Order bottom → top: [ACC-01 dead-leg], P-01, P-04, P-05, P-03 (ACC sits BELOW P-01 — swapped to
# drop the blue ACC knot to the column foot and lift the P-01 suction clear).
PSTACK = CPANEL_PUMP_BASE_Z                                      # base Z per pump (tbs_constants)
PIY, POY = CTR_Y - PORT_REACH, CTR_Y + PORT_REACH                # 1117.5 (IN) / 1244.5 (OUT) port-tip Yd


def _piz(key): return PSTACK[key] + PVB_H - 18                    # port Z for a stack key


def _piz(key): return PSTACK[key] + PVB_H - 18                    # port Z for a stack key


# X1 fresh-fill distribution fitting (top of the corridor, near the sealed end): a TEE —
# +X X1 inlet (branch), ±Yd run to both Blue totes (IBC-1/IBC-2).  Blue is fill-only fresh water.
X1_CV_X  = C_LEN - 220              # X1 in-line check valve, just inboard of the X1 bulkhead + its last spine clip (seats in the spine top)
X1_HI_Z  = IBC_H_STK_1000 + RP + 15  # the top-tote cap lines cross the top cage rails 15mm clear (ceiling C_HGT)
CAP_BUSH_H = BUSH_4596K437["HEAD_T"]      # bushing head proud of the cap port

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
DIP_FOOT_DZ = IBC_PALLET_H + 30               # dip-tube foot above its tote's base: 30mm above the bottle floor — design choice
DIP_FOOT_Z = IBC_Z0_TOP + DIP_FOOT_DZ            # top-tier (Blue) dip-tube foot
DIP_TOP_DZ = IBC_CAP_TOP_Z - BUSH_BODY_L - DIP_ADAPTER_HANG + MA_4880K61["SOCK_DEPTH"]     # the tube's top above its tote's base: at the bottom of its adapter's socket
DIP_TUBE_L = DIP_TOP_DZ - DIP_FOOT_DZ
SB_NEAR_UP_Z = (1240, 1950)                   # UPPER near board — backs BV-02 (P-05) + BV-07 (P-03) valves + risers; extended DOWN behind the Z1250 P-05-inlet brown horizontal and UP to the Z1902 P-03 grey horizontal
X1_CROSS_Z = CPANEL_X1_BOARD_TOP_Z + RP    # 2211 — the X1 crossing toward the station: over the (lowered) rear panel, then along the

SB_FAR_UP_Z = (1260, math.ceil((X1_CROSS_Z - LC_3225T27["HOLE_C"] + SB_CLIP_SCREW_EDGE_MIN) / 5) * 5)   # 2210 — UPPER far

#   board — backs the Blue valve-station risers; top past the X1 crossing's clip screws
SB_FAR_UP_BRK_Z0 = IBC_Z0_TOP + IBC_PALLET_H + 5 + 25   # its lower brackets' center: the board foot sits beside the IBC-2
SB_NEAR_UP_BRK_Z0 = 1450                                 # near-upper lower L-brackets: above the Blue #1 pallet and the BV-02 window

#   pallet deck (top Z1310), and the bracket's landing leg behind the ply would cut into it, so those brackets sit 5mm above the deck
X1_TAB_Z1 = X1_CROSS_Z - RP - 10    # upper spine's riser tab top: just under the X1 crossing's turn

#   shorten the IBC-3 vertical drop; still well under the frame top rail (z2246) and above P-03.
#   DV-02 lives on the pinhole-wall skid,
#   NOT here — and the shirt top is now PANEL_TOP_Z=1900, below DV_Z, so it no longer backs a corridor DV-02.
# ACC-01 — SeaFlo bladder accumulator: a single BOTTOM port, plumbed as a vertical DEAD-LEG teed
# onto the Blue supply line (like the pumps/filters tee in, but the tank's only port is underneath).
ACC_Z0, ACC_R = CPANEL_ACC_Z0, ACC_D / 2    # ACC-01 base Z (column FOOT, below P-01); body radius
ACC_PZ = ACC_Z0 + 28                        # ACC-01 IN/OUT port Z — at the BOTTOM of the body (the


def acc_in():  return (PXC, CTR_Y + ACC_R + 30, ACC_PZ)   # +Yd (from P-01 OUT)


def acc_out(): return (PXC, CTR_Y - ACC_R - 30, ACC_PZ)   # −Yd (to the supply trunk)


SHIRT_CLEAT_PLIES = CPANEL_CHASE_PLIES      # 2 — spacer blocks = 2 laminated layers of the 18mm ply
SHIRT_X = CPANEL_SHIRT_X                    # 5069 (= BACK_X - 3 plies) — pump-mount shirt front face: the chase behind it is exactly the

# ── shirt-to-rear-panel standoff cleats (single source: drawn here + listed on the plywood cut sheet) ──
SHIRT_CLEAT_W = 40                      # block Yd width (mm)
SHIRT_CLEAT_H = 120                     # block Z height (mm)
SHIRT_CLEAT_Z = (380, 920, 1560)        # block Z stations (= the rear-panel bracket heights), on the shirt (z325+), clear of the X3/X4 port runs (z1492+)
SHIRT_CLEAT_Z_FAR = (380, 920, 1340)    # far edge: the top block drops under the X3 run, clear of the P-03 -> X4 drop down the Yd1241 lane
SHIRT_CLEAT_N = 2 * len(SHIRT_CLEAT_Z) * SHIRT_CLEAT_PLIES   # 2 Yd edges × 3 stations × 2 plies = 12 pieces, cut from one strip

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

#   busbar mounts on its front face above the pump shirt (top PANEL_TOP_Z), and P-03 -> X4 gets a full hole (at the X4 port height)
PH_CUT = CPANEL_H                              # rear-panel board height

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
LOW_SPINE_X = (BACK_X + EQT + STEEL_ANGLE_T + 1, IBC_COL_X + 880)   # from just behind the near rear-panel brackets' upstands (on the

#   panel's back face, Yd to 1122) to just past the waste line's turn into IBC-4; the cleats bridge the gap to the panel
UP_SPINE_CLEAT_Z = (1530, 1750, 1990)              # upper spine cleats, far face: clear of the P-05 pipe, the X1 riser clips and the 12V distribution block's row
MOUTH_CLEAT_Z     = 150
LOW_SPINE_CLEAT_Z = (295, 1450)                     # two cleats tie it to the rear panel's back face, both clear of the near

#   rear-panel brackets (Z410-470 / 950-1010 / 1590-1650), whose upstands sit on the same face
X1_TEE_Y = COL_R                     # 1241 — X1 run + riser on the X-port lane, flush (nylon washers) to the upper spine's far face with

#   P-05→X3 / P-03→X4; CV-1 (fatter than the pipe) sits in the spine's top-edge notch
X1_OVER_YD = YD_FAR - EQT - (RP + (LC_3225T27["H"] - LC_3225T27["ID"]) / 2)   # 1284 — the X1 crossing's lane: its clip loop flush

#   on the far-upper board's corridor face (tabs down onto the board, the run rides just over its top), clear of the draw IBC-2 riser
X1_STEP = ((5110, X1_TEE_Y, X1_CROSS_Z), (5110 - (X1_OVER_YD - X1_TEE_Y), X1_OVER_YD, X1_CROSS_Z))      # the X1 crossing steps onto its lane on two 45° elbows
X1_OVER_CLIP_XS = (5025, 4985)      # X1 crossing clips on the far-upper board face, clear of both step elbows
X1_TAB_CLIP_X = 5157                # X1 run clip on the upper spine's riser tab, between the rear panel and the riser
X1_SPINE_CLIP_XS = (5300, 5480, 5735)   # X1 run clips on the upper spine: either side of CV-1 and toward the rise
MOUTH_SPINE_YD0 = GAP_CORR_Y + (SB_RISER_YD_NEAR - YD_NEAR - EQT)   # board −Yd (clip) face — flush like the side boards (tabs on nylon washers), keeping DV-01's handle clear

BV02_YD = PORT_TURN_YD_IN              # BV-02/BV-07 suction risers — also the 3D callout anchor

# IBC-3 draw: a dip tube in the cap's outer port → under the upper pallet → into the corridor above the near board →
# down the near-board plane through BV-14 → a 45° jog −X (clear of BV-03) → down → +X into a tee at the foot of the
# P-02 riser (branch up to P-02, run +X to P-05).  The entry X sits between the DV-01 recycle (X4760) and the
# P-02 riser (X4835); the lower riser X clears the front upright.
IBC3_DRAW_X, IBC3_LOW_X, IBC3_JOG_Z = 4790, 4745, 700
IBC3_STEP = tuple((x, PORT_TURN_YD_IN, IBC3_JOG_Z + s * (IBC3_DRAW_X - IBC3_LOW_X) / 2) for x, s in ((IBC3_DRAW_X, 1), (IBC3_LOW_X, -1)))      # the jog, on two 45° elbows
P05_STEP = ((PXC + 58, PORT_TURN_YD_OUT, EXT_DRAIN_3_H), (PXC + 58 + PORT_TURN_YD_OUT - COL_R, COL_R, EXT_DRAIN_3_H))      # the P-05 line onto the X-port lane, on two 45° elbows
REAL_FITTINGS |= {tuple(round(float(q), 2) for q in p): "45" for p in (*X1_STEP, *IBC3_STEP, *P05_STEP)}
IBC3_CAP_EXIT_X = 5400                # the draw leaves the cap +X, clear of the cap rim, so it never crosses the recycle (Yd642)
IBC3_DIP_YD = 975                     # the draw runs -X at STACK_IN_Z along this lane, inside the corridor face
IBC3_DOSE_HOLE = (4780, BROWN_IBC_Y + 254, IBC_Z0_BOT + IBC_BOTTLE_TOP_Z)   # citric-acid dosing hole: bottle top at the walkway

#   (−X) edge, wall half (clear of the recycle Yd642 and the draw Yd975); ½in drilled, closed with a 9277K33 cork
BV01_Z, BV03_Z = 960, 600            # BV-01 (P-01 suction, on its stand-off lane above the board turn) / BV-03 (P-02 suction, lever clear below the 1in IBC-3 draw's Z700 jog elbow) on the near board
VALVE_STANDOFF_YD = SB_RISER_YD_NEAR + round(2 * PVC40_EL90_H["1/2"] + 5)   # BV-01 / BV-03 stand off the near board here (operator access): two 1/2in elbow hubs + 5mm between
BV01_LOOP_Z = STN_DRAW_TEE_Z - round(TEE40_HALF["HALF"] + PVC40_EL90_H["1/2"] + 0.5)   # 1207 — the P-01 suction's step onto the draw plane, just under the draw tee
BV01_TURN_Z = PSTACK["P-01"] + PVB_H - 18 + round(2 * PVC40_EL90_H["1/2"] + 5)   # the step off the board, one elbow-to-elbow gap above the P-01 suction run
_VALVE_JOG = round(BV_SMC250["L"] / 2 + PVC40_EL90_H["1/2"] + 5)   # 70 — valve center to the elbow beside it on a riser
BV03_JOG_Z = (BV03_Z - _VALVE_JOG, BV03_Z + _VALVE_JOG)   # BV-03 stands off on a short jog: off the board below it, back on above
VALVE_CLIP_OFF_H = round(BV_SMC250["L"] / 2 + 26)   # 59 — riser clips straddling a 1/2in valve clear its body ends

# BV-02 / BV-07 sit as LOW on their riser as the clip below them allows (on straight pipe above the riser-foot elbow),
# for hand room between the lever and the inlet elbow above.
BV02_Z = _piz("P-05") - 123     # 1379
BV07_Z = X4_WRAP_Z + 78        # its lower clip on straight pipe above the riser-foot elbow
BV14_Z = 995                          # clips at BV14_Z ± VALVE_CLIP_OFF, both on the near board (top Z1080)
IBC3_TEE = (4835, PORT_TURN_YD_IN, IBC_PALLET_H + 140)   # (4835,1080,290) — foot of the P-02 riser; X clears BV-14's union nut
SB_NEAR_TEE_NOTCH = (IBC3_TEE[0] - TEE40_HALF["HALF"] - 3, IBC3_TEE[0] + TEE40_HALF["HALF"] + 3, SB_NEAR_Z[0],
                     IBC3_TEE[2] + TEE40_HALF["H"] + 3)   # near board's bottom edge notched round the IBC-3 draw tee: its socket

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


DV01_CX = 4775                                 # 3W-DV-01 center X (pinhole module places it)
DV01_RECYCLE_X = DV01_CX + DV_SMC639["RUN_L"] / 2 + MA_4880K61["L"] - MA_4880K61["THR_ENG"] + 2 * RP + 1   # recycle riser: its elbow clears the +X port's male adapter
SB_FAR_RISERS_X  = (DV01_RECYCLE_X, 4900, PXC)   # DV-01 recycle · P-02 discharge · P-01→ACC-01 (rises at the pump column X)
RISER_Z_SPAN = {PXC: (ACC_PZ, PSTACK["P-01"] + PVB_H - 18)}   # P-01→ACC-01 riser runs DOWN from the P-01 OUT to ACC-01 IN

#   index 0 is the DV-01 recycle riser (DV01_RECYCLE_X)
SB_NEAR_RISERS_X = (IBC3_TEE[0], 5070)        # P-02 suction · P-05 inlet
SB_FAR_CLAMP_Z   = (480, 740, 960)            # 3 clamp rows (far) — 3rd added on the raised board section for more riser support
SB_NEAR_CLAMP_Z  = (560, 820, 960)            # 3 clamp rows (near) — 3rd added above the dropped BV-01/BV-03 valves for more riser support


def loop_clamp(rp):
    """The McMaster loop clamp for a line of radius rp: 3225T27 (1/2in pipe), 3225T251 (3/4in), 3225T34 (1in pipe, 1in hose)."""
    return LC_3225T27 if rp < 12 else LC_3225T251 if rp < 15 else LC_3225T34


def block_fixing(at, n, depth):
    """What holds a clip's plywood block to the face behind it, at the point `at` of that face on the pipe's line (midway where a
    block carries two clips); n = the unit vector from the face to the pipe. On a board: glue and one #8 flat head from the board's
    back, (spec, L). On the container wall: "stud", or None where no inner flat of the wall is behind the block."""
    if n == (0, 1, 0) and at[1] == 0:
        return "stud" if on_inner_flat(at[0], CLIP_STUD_POCKET_D / 2) else None
    got = ("90031A205", SKID_BLOCK_SCREW_L) if depth > SKID_BLOCK_SCREW_L - EQT else ("90031A201", WS8_L)
    if got[1] - EQT >= depth:
        raise ValueError(f"a clip block {depth:.1f}mm deep at {at}: its back screw comes out of the front")
    return got


def wall_strip_schedule():
    """The long first layers at the TAP-01 and BV-05 risers, for the cutting schedules; holes from the cargo-door end."""
    row = lambda who, n, strip: (who, n, f"18mm ply {strip[1] - strip[0]:.0f} × 40mm, Ø{CLIP_STUD_HOLE_D}mm holes " + " and ".join(f"{q - strip[0]:.0f}mm" for q in strip[2]) + " from the door end")
    return [row("TAP-01 back layer", len(TAP_CLIP_ZS) - 1, wall_clip_strip(TAP_X, TAP_CLIP_ZS[0])), row("TAP-01 top back layer", 1, wall_clip_strip(TAP_X, TAP_CLIP_ZS[-1])),
            row("BV-05 back layer", len(BV05_CLIP_ZS) + 1, wall_clip_strip(BV05_X, BV05_CLIP_ZS[0]))]


CLIP_FOOT = 40                                       # a clip's block along the pipe (mm)


def pair_block(xa, xb, za, zb, rp=RP, foot=CLIP_FOOT):
    """One block under two clips side by side (pipes at xa < xb), their tabs turned outward: (x0, x1, z0, z1)."""
    c = loop_clamp(rp)
    reach = c["HOLE_C"] + c["HOLE"] / 2 + 4
    return (xa - reach, xb + reach, min(za, zb) - foot / 2, max(za, zb) + foot / 2)


# Drilled clearance holes through the corridor ply (module-level so the cut sheet counts them).
HOLE_R_PIPE, HOLE_R_CABLE = RP + 3, 7
RPH, CBH = HOLE_R_PIPE, HOLE_R_CABLE
ACC_BAND_HALF = ACC_CRADLE_W / 2 + 1                   # half-width of the band's flat run behind its backing
ACC_SHIRT_REACH = SHIRT_X + EQT - PXC                  # ACC-01's band runs across the shirt's back face


def _band_v(u):                                        # half-width of ACC-01's band at u toward the shirt
    a = math.atan2(ACC_BAND_HALF, ACC_SHIRT_REACH) + math.acos(ACC_R / math.hypot(ACC_SHIRT_REACH, ACC_BAND_HALF))
    return ACC_BAND_HALF + (ACC_SHIRT_REACH - u) / math.tan(a)


ACC_SHIRT_SLOTS = [tuple(sorted(CTR_Y + s * v for v in (ACC_BAND_HALF - 2, math.ceil(_band_v(SHIRT_X - PXC) + HOSE_CLAMP_BAND_T + 1))))
                   + (ACC_Z0 + ACC_BODY_H / 2 - ACC_SLOT_H / 2, ACC_Z0 + ACC_BODY_H / 2 + ACC_SLOT_H / 2) for s in (-1, 1)]   # (Yd0, Yd1, Z0, Z1): beside the bottom spacer blocks
X3_HOLE_R = 15.5
X3_NOTCH = (COL_R - 4, YD_NEAR + S + YW_CUT, EXT_DRAIN_3_H - 16, EXT_DRAIN_3_H + 16)   # (Yd0, Yd1, Z0, Z1): open at the shirt's far edge, the P-05 -> X3 line crosses it on the slant
SHIRT_CUTS = [*ACC_SHIRT_SLOTS, X3_NOTCH]
SHIRT_HOLES = [(IBC4_DRAW_YD, X4_WRAP_Z, RPH),    # X4 Waste (P-03) pickup
               (CTR_Y, 1030, CBH),   # Cct-C branch -> P-02 (power cable)
               (DSW_LINE_YD["P-05"], DSW_PANEL_Z["P-05"], CBH),   # Cct-C line -> S-05
               (DSW_LINE_YD["P-03"], DSW_PANEL_Z["P-03"], CBH),   # Cct-C line -> S-03
               (CTR_Y, 705, CBH)]    # Cct-C pump bus (P-01 elbow tap)
REAR_OUTLINE = [(BACK_X, YD_NEAR + S), (BACK_X + EQT - W7_PLY_CHAMFER, YD_NEAR + S), (BACK_X + EQT, YD_NEAR + S + W7_PLY_CHAMFER),
                (BACK_X + EQT, YD_NEAR + S + YW_CUT - W7_PLY_CHAMFER), (BACK_X + EQT - W7_PLY_CHAMFER, YD_NEAR + S + YW_CUT), (BACK_X, YD_NEAR + S + YW_CUT)]   # both back edges chamfered over the W7 bracket fillets
REAR_HOLES = [(DV01_WASTE_YD, MOUTH_WASTE_Z, RPH),      # DV-01 -> IBC-4 merge
              (RWK_RIBBON_TURN_YDS[2], WASTE_PANEL_Z, RPH),   # DV-02 waste -> IBC-4
              (COL_R, EXT_DRAIN_3_H, X3_HOLE_R),     # P-05 -> X3 end-wall port: the hub of its 45° elbow reaches into it
              (COL_R, EXT_DRAIN_4_H, RPH),     # P-03 -> X4 end-wall port (drops in the chase first)
              (IBC4_DRAW_YD, X4_WRAP_Z, RPH)]     # X4 Waste (P-03) pickup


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


SPINE_CLEAT_H       = 100
SPINE_CLEAT_PANEL_DZ = (-35, 10)     # screws through the rear panel, from the cleat's middle (Z)
SPINE_CLEAT_BOARD_DZ = (-10, 35)     # screws through the spine: they cross the panel screws' line, so the two pairs are staggered in Z
SPINE_CLEAT_BOARD_IN = 22            # spine screws, from the rear panel's face (X)
assert min(abs(a - b) for a in SPINE_CLEAT_PANEL_DZ for b in SPINE_CLEAT_BOARD_DZ) >= WS8_D + 15, "spine cleat screws too close where they cross"
assert WS8_L < EQT * 2 and SKID_BLOCK_SCREW_L < EQT + SPINE_CLEAT_W, "a spine cleat screw comes through its cleat"


def spine_cleats():
    """[(board, cleat box (x, y, z, dx, dy, dz), panel screws [(x, y, z)], their X direction, board screws [(x, y, z)], their Yd direction)]:
    every cleat tying a spine board to the rear panel. Panel screws are #8 × 2in, board screws #8 × 1-1/4in, each from its head face."""
    out = []
    back = BACK_X + EQT
    rows = ([("upper", SPINE_FACE_NEAR + EQT, z, 1, SPINE_FACE_NEAR) for z in UP_SPINE_CLEAT_Z]
            + [("lower", LOW_SPINE_YD0 - EQT, z, -1, LOW_SPINE_YD0 + EQT) for z in LOW_SPINE_CLEAT_Z]
            + [("mouth", MOUTH_SPINE_YD0 + EQT, MOUTH_CLEAT_Z, 1, MOUTH_SPINE_YD0)])
    for name, y0, z0, dy, head_y in rows:
        mouth = name == "mouth"
        x0, dx = (BACK_X - SPINE_CLEAT_W, -1) if mouth else (back, 1)
        head_x, bx = (back, BACK_X - SPINE_CLEAT_BOARD_IN) if mouth else (BACK_X, back + SPINE_CLEAT_BOARD_IN)
        zc = z0 + SPINE_CLEAT_H / 2
        out.append((name, (x0, y0, z0, SPINE_CLEAT_W, EQT, SPINE_CLEAT_H),
                    [(head_x, y0 + EQT / 2, zc + q) for q in SPINE_CLEAT_PANEL_DZ], dx,
                    [(bx, head_y, zc + q) for q in SPINE_CLEAT_BOARD_DZ], dy))
    return out


SB_BRK_H = 50                                            # L-bracket height (a 50mm length of 1-1/4×1-1/4×3/16 angle)
assert min(SP1_HOLE_IN - STEEL_ANGLE_T, SB_BX0 + BW_CUT - (SB_X1 - SP1_HOLE_IN)) >= max(10, TEENUT_M6_FLANGE_D / 2), "SP1: tee-nut flange off the end of the side board"

SB_PAIR_DX = 45   # risers closer than this share a clip block (mm)


def _sb_clip(name, line, fluid, x, z, face, pipe, vertical, **kw):
    return dict(name=name, line=line, fluid=fluid, x=x, z=z, face=face, pipe=pipe, vertical=vertical, kw=kw)


def turn_pairs(clips):
    """Where two risers stand too close for the left clip's screw to be reached past the right one, turn the left clip's tab
    away and, where they stand off the board on ply, put both on one block."""
    c = loop_clamp(RP)
    ro = RP + (c["H"] - c["ID"]) / 2
    for a in clips:
        for b in clips:
            if 0 < b["x"] - a["x"] < SB_PAIR_DX and abs(b["z"] - a["z"]) < 40:
                a["kw"].update(tab=-1)
                b["kw"].update(tab=1)
                if abs(a["pipe"] - a["face"]) - ro > 2 * WASHER_90295A218["T_MAX"]:
                    a["kw"].update(block=pair_block(a["x"], b["x"], a["z"], b["z"]))
                    b["kw"].update(block=False)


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
                if side == "near-upper" and bz < SB_NEAR_UP_BRK_Z0:
                    bz = SB_NEAR_UP_BRK_Z0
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
        turn_pairs(clips)
        name, tag = {"far": ("far-lower", "far"), "near": ("near-lower", "near-lo"),
                     "near-upper": ("near-upper", "near-hi"), "far-upper": ("far-upper", "far-hi")}[side]
        specs.append(dict(side=side, name=name, tag=tag, wall_yd=wall_yd, ddir=ddir, by=wall_yd - EQT if ddir < 0 else wall_yd,
                          back_yd=wall_yd, face_yd=face_yd, x=(SB_BX0, SB_BX0 + BW_CUT), z=(z0, z1), w=BW_CUT, t=EQT,
                          cutouts=wins, brackets=brackets, risers_x=tuple(risers_x), clamp_z=tuple(clamp_z),
                          clips=clips, extra_clips=[], run_clips=[], valve_clips=[]))
    sb = {s["side"]: s for s in specs}
    # near board also backs the IBC-3 draw riser: BV-14 straddled at BV14_Z ± 50, one more row on the upper leg,
    # one on the lower leg below the −X jog
    for line, rx, cz in (("IBC-3 draw", IBC3_DRAW_X, 820), ("IBC-3 draw", IBC3_DRAW_X, BV14_Z - VALVE_CLIP_OFF),
                         ("IBC-3 draw", IBC3_DRAW_X, min(BV14_Z + VALVE_CLIP_OFF, SB_NEAR_Z[1] - SB_CLIP_SCREW_EDGE_MIN)), ("IBC-3 draw", IBC3_LOW_X, 560),
                         ("IBC-3 draw", IBC3_LOW_X, 410), ("P-02 suction", IBC3_TEE[0], 410),
                         ("P-05 inlet", P05_LIFT_X, 370)):   # lower legs, on the extended board under BV-03's jog
        sb["near"]["extra_clips"].append(_sb_clip("Riser P-clip (near, IBC-3 draw)", line, "brown", rx, cz, YD_NEAR + EQT, SB_RISER_YD_NEAR, True,
                                                  flush_ok=SB_FLUSH_OK))
    sb["near"]["valve_clips"] = [_sb_clip("Riser P-clip (near)", "P-01 suction", "blue", STN_DRAW_TEE_X, z, YD_NEAR + EQT, VALVE_STANDOFF_YD, True)
                                 for z in (BV01_Z - VALVE_CLIP_OFF_H, BV01_Z + VALVE_CLIP_OFF_H)]   # straddle BV-01 on deep blocks; drawn with the riser, in plumbing()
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
    turn_pairs(sb["far-upper"]["extra_clips"])
    for cx in X1_OVER_CLIP_XS:   # the X1 crossing on the far-upper board's face (emitted with the run, plumbing())
        sb["far-upper"]["run_clips"].append(_sb_clip("X1 crossing P-clip (far-upper)", "X1 fill", "blue", cx, X1_CROSS_Z, YD_FAR - EQT, X1_OVER_YD, False,
                                                     tab=-1, flush_ok=True))
    # near-upper board also backs two HORIZONTALS: P-05-inlet brown (Z1250) + P-03 grey (Z1902, the clip on rigid pipe short of the flex jumper)
    for line, fluid, hx, hz in (("P-05 inlet", "brown", PXC - 24, 1250), ("P-05 inlet", "brown", PXC + 36, 1250),
                                ("P-03 suction", "waste", PXC - 63, 1902)):
        sb["near-upper"]["extra_clips"].append(_sb_clip("Horizontal P-clip (near-upper)", line, fluid, hx, hz, YD_NEAR + EQT, SB_RISER_YD_NEAR, False, flush_ok=SB_FLUSH_OK))
    for s in specs:
        bad = [f"{c['name']} at ({c['x']:.0f}, {c['z']:.0f}): {d:.1f}mm" for c in s["clips"] + s["extra_clips"] + s["run_clips"]
               for d in [sb_clip_edge(s, c)] if d < SB_CLIP_SCREW_EDGE_MIN and abs(c["face"] - c["pipe"]) - RP < SMS14_L]   # a screw into a standoff block stops in the block
        if bad:
            raise ValueError(f"{s['name']} board: P-clip screw under {SB_CLIP_SCREW_EDGE_MIN}mm from an edge — " + "; ".join(bad))
    return specs


def sb_clip_hole(c):
    """(X, Z) of a support-board P-clip's screw hole: the clamp tab's hole, HOLE_C off the pipe CL on the tab side,
    exactly where clip_on_block() puts it."""
    hc = loop_clamp(c["kw"].get("rp", RP))["HOLE_C"]
    tab = c["kw"].get("tab", 1)
    return (c["x"] + tab * hc, c["z"]) if c["vertical"] else (c["x"], c["z"] + tab * hc)


def sb_block_screw(c):
    """(X, Z) of the screw from the board's back that holds a side-board clip's block; None where it has no block of its own."""
    clamp, block = loop_clamp(c["kw"].get("rp", RP)), c["kw"].get("block")
    if block is False or abs(c["pipe"] - c["face"]) - RP - (clamp["H"] - clamp["ID"]) / 2 <= 2 * WASHER_90295A218["T_MAX"]:
        return None
    return ((block[0] + block[1]) / 2 if block else c["x"], c["z"])


def sb_clip_edge(b, c):
    """Distance from a P-clip's screw hole center to the nearest edge of its board (outline + routed windows)."""
    hx, hz = sb_clip_hole(c)
    (x0, x1), (z0, z1) = b["x"], b["z"]
    d = [hx - x0, x1 - hx, hz - z0, z1 - hz]
    for a0, a1, c0, c1 in b["cutouts"]:
        dx, dz = max(a0 - hx, 0, hx - a1), max(c0 - hz, 0, hz - c1)
        d.append(math.hypot(dx, dz))
    return min(d)


SUMP_STRAINER_Z0 = PROC_TRAY_FLOOR_Z_LOW - PROC_TRAY_SUMP_Z + PROC_TRAY_SHEET_T + PICKUP_STRAINER_GAP   # strainer face, just off the well floor


def sump_pipe_end():
    """Where the drain pump's suction pipe starts: the bottom of the socket on the strainer's slip coupling."""
    return PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD, SUMP_STRAINER_Z0 + LG_R441008["DISC_T"] + COUPLING_HALF["L"] - COUPLING_HALF["SOCK_DEPTH"]


_REACH = loop_clamp(RP)["HOLE_C"] + loop_clamp(RP)["HOLE"] / 2 + 4
CLIP_BLOCK_FACE = (math.ceil(20 + _REACH), 40)               # a clip's block, across the pipe × along it
