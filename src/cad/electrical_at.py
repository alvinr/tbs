# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_at.py — where the electrical gear, its screws and its cables stand, in container coordinates; no drawing."""
import math

import electrical_ac as ac
from electrical_routes import (VIA)
from tbs_constants import (WALKWAY_BRACKET_H, WALKWAY_BRACKET_PLATE_W, WALKWAY_BRACKET_PLATE_W_WIDE, WALKWAY_BRACKET_T, WALKWAY_BRACKET_XS, WALKWAY_NEAR_WIDE_X_L,
                           WALKWAY_NEAR_WIDE_X_R, WALKWAY_WIDE_BRACKET_H, WALKWAY_WIDE_BRACKET_T,
                           AC_CABLE, ANL_BLK_H, ANL_BLK_L, ANL_BLK_W, ANL_HOLE_P, ANL_STUD_PITCH, ANL_WIRE_YD, BA_D, BA_H_HI, BA_H_LO, BA_PACK_W, BA_SHELF_BACK, BA_SHELF_SIDE,
                           BA_STRAP_SLOTS, BA_STRAP_SLOT_H, BA_STRAP_Z, BA_TERM_INSET, BA_X, BUSBAR_DZ, BUSBAR_L, BUSBAR_NEG_DX, BUSBAR_NEG_STUDS, BUSBAR_POS_DX, BUSBAR_POS_SPACER,
                           BUSBAR_POS_STUD_INSET, BUSBAR_W, CABLE_2_0_R, CABLE_8AWG_R, CCTE_DISC_DX, CEIL_TRUNK_SCREW_SP, CEIL_TRUNK_YD0, CONTACTOR_W, CONTACTOR_X, CONTACTOR_YD,
                           CONTAINER_CORR_PITCH, CONTAINER_FLAT_X, CORD_GRIP_D, CORD_GRIP_L, CPANEL_SHIRT_Z1, CPANEL_W, CPANEL_X, CPANEL_YD, C_CCT_C1, C_CCT_C2, C_HGT, C_LEN,
                           DUCT_DEPTH, EP_COL_W, EP_CTRL_FACE_YD, EP_DISC_Z, EP_ESTOP_DX, EP_ESTOP_Z, EP_FACE_YD, EP_H_HI, EP_H_LO, EP_MAIN_DX, EP_PLY_MARGIN,
                           EP_POST_Z, EP_RISER_JOG_Z, EP_RISER_W, EP_RISER_X, EP_RISER_Z1, EP_X, EP_XM_CLIP_Z, EQPANEL_T, ESTOP_BODY_D, EVAP_D, EVAP_DUCT_X, EVAP_H, EVAP_W,
                           FAN_ADAPTER_T, FAN_A_H, FAN_A_YD, FAN_BODY_D, FAN_B_DUCT_DEPTH, FAN_B_H, FAN_B_YD, FAN_CONV_H, FAN_CONV_HOLE_H, FAN_CONV_HOLE_W, FAN_CONV_TERM,
                           FAN_CONV_TERM_YD, FAN_CONV_W, FAN_CONV_X, FAN_CONV_Z, FAN_FRAME_H, FAN_FRAME_W, FAN_HOLD_AT, FAN_HOLD_L, FAN_SW_AT, FAN_SW_WINDOW_H, FAN_SW_WINDOW_W,
                           FAN_WALL_LEG_T, FAN_XM_CLIP_Z, FAN_XM_Z0, FUSE4_HOLES, FUSE4_HOLE_IN, FUSE4_L, FUSE4_SCREW_IN, FUSE4_SCREW_X, FUSE4_SCREW_YD, FUSE4_STUD, FUSE4_STUD_YD,
                           FUSEBLK_D, FUSEBLK_H, FUSEBLK_NEG_STUD, FUSEBLK_NEG_X, FUSEBLK_NEG_Z, FUSEBLK_POS_STUD_X, FUSEBLK_POS_STUD_Z, FUSEBLK_SCREW_IN, FUSEBLK_SLOT,
                           FUSEBLK_SLOT_X, FUSEBLK_W, IBC_COL_X, INVERTER_D, INVERTER_H, INV_TERM_DX, INV_TERM_UP, INV_TERM_YD, INV_GND_DX, INV_GND_UP, INV_GND_YD, INVERTER_W, INVERTER_X, INVERTER_Z, IP65_ENCL_H, IP65_ENCL_W, IP65_ENCL_X, IP65_ENCL_Z0,
                           IP65_PLATE_YD, LED_CH_H, M6006_HOLE_D, M6006_STUD_DX, M6006_STUD_YD, MPPT_PLATE_T, MPPT_TERM_DX, MPPT_TERM_YD, MPPT_XC, MPPT_XM_Z0, MPPT_Z, MRBF_L,
                           MRBF_POST_IN, MRBF_STUD_IN, MSW_BOX_D, MSW_BOX_H, MSW_BOX_W, MSW_BOX_ZC, MSW_DX, OUTLET_FACE, OUTLET_GASKET, OUTLET_STRAP_T, PANEL_FAN_PLY_T as
                           FAN_B_BAND_T, PP_DUPLEX, PP_ESTOP_XY, PP_MC4_VF, PP_MC4_XS, PP_MC4_ZS, PP_PV_BUS, PULL_SW_X, PULL_SW_YD, PUMP_CABLE_OD, PV_BUS_PITCH, PV_BUS_TERM,
                           PV_CABLE_HOLE, PV_CABLE_OD, PV_DISC_X, PV_HOOD_HOLE_UP, PV_HOOD_HOLE_YD, PV_PLUG_D, PV_PLUG_L, PWR_PANEL_D, PWR_PANEL_FACE_Y, PWR_PANEL_FLANGE,
                           PWR_PANEL_H, PWR_PANEL_W, PWR_PANEL_X, PWR_PANEL_Z, RELAY_MOD_D, RELAY_MOD_H, RELAY_MOD_W, SAFE_XS, SHELF_DEPTH, SHORE_CHG_D, SHORE_CHG_H, SHORE_CHG_W,
                           SHORE_CHG_X, SHORE_CHG_Z, SOLAR_ARRAY_X, SOLAR_ARRAY_YD, SOLAR_ARRAY_Z, SOLAR_CABLE_PITCH, SOLAR_CABLE_TURN_YD, SOLAR_CABLE_WALL_YD, SOLAR_CABLE_X,
                           SOLAR_GAP, SOLAR_PANEL_W, SWITCH_LOOP_CABLE_OD, TOGGLE_BODY_D, TOP_RAIL_Z0, WALL_T, WHITE_LED_CORR_L, WHITE_LED_CORR_YD, WHITE_LED_LANE,
                           WHITE_LED_TRAY_L, WHITE_LED_TRAY_X, WHITE_LED_TRAY_YD)

WALL = WALL_T

OUTLET_X, OUTLET_Z = PWR_PANEL_X + PP_DUPLEX[0], PWR_PANEL_Z + PP_DUPLEX[1]

# The solar + and − busbars (Blue Sea 2314) stand upright on the face plate's inner face, one beside each column of MC4 sockets. The three
# pigtails and the feed of each land on its #8 screws from the +X side, and the feed drops from the lowest one used.
PP_IN_Y = PWR_PANEL_FACE_Y + PWR_PANEL_D                 # the face plate's INNER surface (Y): the device bodies + wiring sit behind it
_MC4P_X, _MC4M_X = PWR_PANEL_X + PP_MC4_XS[0], PWR_PANEL_X + PP_MC4_XS[1]   # + / − MC4 columns
MC4_STUB, MC4_STUB_OUT = 18, 20                          # bulkhead's halves, inside and outside the plate
MC4_PAIR_VF = PP_MC4_VF                                  # the 3 string-pair heights (fraction of PWR_PANEL_H)
PV_FEED_YD = PV_HOOD_HOLE_YD                                          # PV+ lane along the wall
MC4_FEED_Z = PWR_PANEL_Z + PV_HOOD_HOLE_UP                            # PV+ leaves the hood's side here: under the outlet's body, over the E-stop link
PV_BUS_C = [(PWR_PANEL_X + x, PWR_PANEL_Z + z) for x, z in PP_PV_BUS]
PV_LINE_R = PV_CABLE_OD / 2
PV_LUG_REACH = 21                                        # screw center → end of the ring terminal's barrel (7113K459: 1.03in overall, 0.38in ring)


def pv_bus_screw(pole, i):
    """(x, yd of the terminal, z) of #8 screw i (0 lowest … 4) on the + (0) or − (1) solar busbar."""
    x, z = PV_BUS_C[pole]
    return x, PP_IN_Y + PV_BUS_TERM, z + (i - 2) * PV_BUS_PITCH


def pv_bus_end(pole, i):
    x, y, z = pv_bus_screw(pole, i)
    return x + PV_LUG_REACH, y + PV_LINE_R, z


# ── Circuit colors (one per branch A–F) ──────────────────────────────────────
CCT = {
    "A": ("#C0392B", "exhaust fan"),
    "B": ("#E67E22", "intake fan"),
    "C1": (C_CCT_C1, "corridor pumps"),
    "C2": (C_CCT_C2, "tray drain P-04"),
    "D": ("#8E44AD", "safelight"),
    "E": ("#16A085", "cooler / inverter"),
    "SC": ("#2E7D5A", "shore charger in"),
    "F": ("#F1C40F", "white LED"),
}

LED_PANELS = ([(x, WHITE_LED_TRAY_YD, WHITE_LED_LANE, WHITE_LED_TRAY_L) for x in WHITE_LED_TRAY_X]
              + [(IBC_COL_X, yd, WHITE_LED_CORR_L, WHITE_LED_LANE) for yd in WHITE_LED_CORR_YD])

# Circuit-drop endpoints (x, yd, z): each cable turns up into its strip's channel, 10mm in from the end of a tray strip.
LED_ENDS = ([(x + WHITE_LED_LANE / 2, WHITE_LED_TRAY_YD + 10, C_HGT - LED_CH_H) for x in WHITE_LED_TRAY_X]
            + [(IBC_COL_X + 60, yd + WHITE_LED_LANE / 2, C_HGT - LED_CH_H) for yd in WHITE_LED_CORR_YD])
SAFE_ENDS = [(sx + 20, 110, C_HGT - LED_CH_H) for sx in SAFE_XS]

_FAN_FLT, _FAN_PT = FAN_WALL_LEG_T, FAN_ADAPTER_T   # duct mounting flange / fan adapter plate thickness (the fan_duct stack)


def fan_body_x(wall_x, ext):
    """X of the fan body's mid-depth: substrate interior face → duct flange → baffle duct → adapter plate → fan."""
    return wall_x - ext * (_FAN_FLT + (DUCT_DEPTH if ext > 0 else FAN_B_DUCT_DEPTH) + _FAN_PT + FAN_BODY_D / 2)


_FAN_A_X = fan_body_x(C_LEN, +1)
_FAN_A_TOP = FAN_A_H + FAN_FRAME_H / 2                  # Cct A lands on the fan frame's top face
_FANB_BOX_X = 420   # Fan B wall-box X — shifted +120mm toward the pinhole to clear the film-plane beams (box + flex + the Cct-B run all key off this; lt.fan_b_box matches)

# Representative load endpoint for each single-load circuit (x, yd, z).
LOADS = {
    "A": (_FAN_A_X, FAN_A_YD, _FAN_A_TOP),                          # Fan A, end wall
    "B": (_FANB_BOX_X, 6.5, FAN_B_H + 45),                           # Fan B wall box (entry on the wall lane its drop is clipped down — CCT_WALL_YD)
    "C1": (CPANEL_X, CPANEL_YD + CPANEL_W / 2, CPANEL_SHIRT_Z1),  # corridor rear panel, above the pump shirt (Cct-C block)
    "E": (INVERTER_X + INVERTER_W / 2, EP_FACE_YD + INVERTER_D / 2, INVERTER_Z + INVERTER_H / 2),
}

CCT_FUSE = {"A": "10A", "B": "10A", "C1": "15A", "C2": "10A", "D": "5A", "E": "40A", "F": "15A", "SC": "20A"}
_FBLK_X0 = EP_X + IP65_ENCL_X + 4           # fuse-block negative end (X), at the box's −X end
_FBLK_YD = IP65_PLATE_YD                   # block back Yd: on the enclosure's back plate
_FBLK_Z0 = IP65_ENCL_Z0 + 36               # block bottom Z: over the floor glands' nuts
_FBLK_Z1 = _FBLK_Z0 + FUSEBLK_H
_FBLK_FACE = _FBLK_YD + FUSEBLK_D          # screw heads + fuse tops
_TERM_YD = _FBLK_FACE + 2                  # every wire lands on its terminal from just in front of the face


def _dedup(pts):
    return [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]


def _slot_xz(n):
    """Slot n (1-12): (x, z) of its output screw — odd slots on the top edge, even on the bottom."""
    z = _FBLK_Z1 - FUSEBLK_SCREW_IN if n % 2 else _FBLK_Z0 + FUSEBLK_SCREW_IN
    return _FBLK_X0 + FUSEBLK_SLOT_X[(n - 1) // 2], z


def neg_screw(col, row):
    return (_FBLK_X0 + FUSEBLK_NEG_X[col], _TERM_YD, _FBLK_Z1 - FUSEBLK_NEG_Z[row])


EP_SPLASH_D = SHELF_DEPTH                  # shelf-side lip depth: as deep as the chem shelf beside it (spill / splash wall)
EP_PLY_X0, EP_PLY_X1, EP_PLY_Z0 = EP_X - EP_PLY_MARGIN, EP_X + EP_COL_W + EP_PLY_MARGIN, BA_H_LO - EP_PLY_MARGIN   # EP backboard extents
EP_XM_W = (EP_PLY_X1 - EP_PLY_X0) - 2 * 18 + 2 * 9

# The EP's 18mm ply cut pieces (sizes shared with the plywood cut sheets): two side lips (the shelf-side one a splash
# wall as deep as the chem shelf), the MPPT cross-member, seated 9mm into a rebate in each lip, and the fascia, screwed to the
# lips from outside, so it comes off with the panel fully wired.
EP_LIP_H, EP_LIP_D = (EP_H_HI + 12) - (BA_H_LO - 12), 100

# The +X lip's front edge is relieved where the BV-05 selector handle swings past it (pinhole wall, Z ≈ BV05_Z).
EP_LIP_VALVE_NOTCH_D, EP_LIP_VALVE_NOTCH_HALF = 24, 60  # 5mm behind the lever: notch depth back from the lip front (Yd) · half-height about BV05_Z

EP_FASCIA_X0, EP_FASCIA_W = EP_PLY_X0 + EQPANEL_T, (EP_PLY_X1 - EP_PLY_X0) - EQPANEL_T   # from the splash wall to the far lip's outside face


def ep_cantilever_plates():
    """Near-walkway cantilever wall plates (x0, x1, thickness, height) that reach up behind the EP backboard."""
    out = []
    for x in WALKWAY_BRACKET_XS:
        wide = WALKWAY_NEAR_WIDE_X_L <= x <= WALKWAY_NEAR_WIDE_X_R
        w, t, h = (WALKWAY_BRACKET_PLATE_W_WIDE, WALKWAY_WIDE_BRACKET_T, WALKWAY_WIDE_BRACKET_H) if wide else (WALKWAY_BRACKET_PLATE_W, WALKWAY_BRACKET_T, WALKWAY_BRACKET_H)
        if x - w / 2 < EP_PLY_X1 and x + w / 2 > EP_PLY_X0 and h > EP_PLY_Z0:
            out.append((x - w / 2, x + w / 2, t, h))
    return out


def ep_backing_notches():
    """Notches (x0, x1, z0, z1, world mm) in the EP backboard's bottom edge, so each cantilever plate sits on the wall."""
    return [(x0 - 2, x1 + 2, EP_PLY_Z0, h + 2) for x0, x1, t, h in ep_cantilever_plates()]


# per-circuit fuse terminal (cable origin) = that circuit's output screw
FUSE_POS = {c: (*_slot_xz(n)[:1], _TERM_YD, _slot_xz(n)[1]) for c, n in FUSEBLK_SLOT.items()}
NEG_STUD = (_FBLK_X0 + FUSEBLK_NEG_STUD[0], _TERM_YD, _FBLK_Z1 - FUSEBLK_NEG_STUD[1])
POS_STUDS = [(_FBLK_X0 + FUSEBLK_POS_STUD_X, _TERM_YD, _FBLK_Z1 - dz) for dz in FUSEBLK_POS_STUD_Z]
RET_SCREW = {"A": (2, 0), "B": (1, 0), "D": (0, 0), "F": (0, 1), "C": (2, 2)}   # each − return's (column, row) on the negative bus
RELAY_GND_SCREW = (1, 2)                   # the relay coils' ground
SHORE_NEG_SCREW = (0, 3)                   # the shore charger's black lead
COIL_GND_SCREW = (1, 3)                    # the contactor's black control wire
SHORE_LEAD_R = 2.5                         # the charger's factory leads (gauge unpublished; 12-10 AWG assumed)
LOOP_X, LOOP_YD = EP_X + EP_COL_W - 69, SWITCH_LOOP_CABLE_OD / 2 + 4            # pull-switch loop cable: up the wall here, then −X under the rail behind the riser
LOOP_RUN_Z = EP_RISER_Z1 + 7                         # ... along the wall at this Z, over the riser top and behind the riser cables
LOOP_STEP_X = EP_RISER_X - EP_RISER_W / 2 - 25       # ... forward under the rail into the trunk here, −X of the riser (never crosses its cables)
LOOP_TRUNK_YD = 34                                   # its lane in the trunk, under the circuit lanes (Z = the D box cord grip)
GND_R = 2.1                                # 10 AWG ground wires of the solar charger and the inverter
RET_R = 1.7                                # 12 AWG return conductor
WIRE_12AWG_R = 2.0                         # a single 12 AWG hook-up wire with its insulation
CHG_LINE_R = 4.0                           # 6 AWG charge line
RET_BEND = 3 * RET_R                       # swept right-angle bend radius (an R = r bend renders as a ball)

# D + F are RELAY-switched (the ceiling pull switches only carry the coils). The 2-relay block (F at −X, D at +X) is
# screwed to the MPPT cross-member's front face beside the MPPT, its socket terminals facing the room. Each fuse output leaves the
# box through its own top gland in front of the cross-member and rises onto its relay's 30 pin; the 87 output goes back under the
# cross-member to the wall riser.
RM_X0 = EP_X + EP_COL_W - 6 - RELAY_MOD_W - 1    # relay block −X end, 1mm inside the EP right lip
RM_Y0 = EP_CTRL_FACE_YD                    # on the MPPT cross-member's front face
RM_Z0 = MPPT_XM_Z0 + 40
RM_TOP = RM_Z0 + RELAY_MOD_H

RELAY_IN = {"F": RM_X0 + 10, "D": RM_X0 + 48}      # relay 30 terminals (x), wired up into the block's underside
RELAY_OUT = {"F": RM_X0 + 28, "D": RM_X0 + 66}     # relay 87 terminals (x), wired out of the underside
RELAY_OUT_YD = RM_Y0 + 28                          # 87 legs leave the underside in front of the feed legs

# The battery side of the contactor, all on the backboard beside and above it: the 60A charge fuse (Blue Sea 5005), its lower stud 6 AWG to
# the contactor's battery stud, and the 5045 with the shore charger's 20A fuse and the contactor's own 10A and 2A.
CHG_FUSE_X0, CHG_FUSE_Z0 = EP_X + 276, EP_POST_Z - 40
CHG_FUSE_XC = CHG_FUSE_X0 + ANL_BLK_W / 2
CHG_FUSE_STUD_Z = [CHG_FUSE_Z0 + ANL_BLK_L / 2 + d * ANL_STUD_PITCH / 2 for d in (-1, 1)]   # bottom (battery), top (MPPT)
CHG_WIRE_DZ = 8.9                         # its lugs lie 25° up or down, side by side in the block's opening
FUSE4_X0, FUSE4_Z0 = EP_X + 145, EP_POST_Z + 156
FUSE4_OUT = {"contactor": 0, "estop": 1, "spare": 2, "SC": 3}   # its output screws from the +X end


def fuse4_screw(use):
    """(x, yd, z) of the wire on the 5045's output screw for `use`."""
    return FUSE4_X0 + FUSE4_L - FUSE4_SCREW_X[FUSE4_OUT[use]], EP_FACE_YD + FUSE4_SCREW_YD, FUSE4_Z0 + FUSE4_SCREW_IN


FUSE4_FEED = (FUSE4_X0 + FUSE4_L - FUSE4_STUD[0], EP_FACE_YD + FUSE4_STUD_YD, FUSE4_Z0 + FUSE4_STUD[1])
TRUNK_Z = C_HGT - 13        # the ceiling trunk's top row, at roof-clip height: the cables that cross the ceiling leave through the lid here

# Each ceiling circuit has its OWN Yd lane up the riser on the board, in the ribbon order (A … F, then the Cct C pump feed — C1 — in front), so no
# jog to the riser crosses another, and its own on the wall, spread so the pull-switch loop passes behind them.
CCT_RISER_YD = {"A": 9.3, "D": 14.6, "B": 20, "F": 25.5, "C1": 33.3}
CCT_WALL_LANE_YD = {"A": 12, "D": 14.1, "B": 20.2, "F": 25.5, "C1": 33.3}
CCT_WALL_DX = {"A": 7}           # A lies beside D: behind it there is no room for A and the pull-switch loop

# The riser trunk is in two pieces: on the backboard up to the board's top edge, then on the wall. Between them each cable steps
# EP_FACE_YD back to its wall lane at its own Z, the rearmost lowest, so no step crosses another cable.
EP_TOP_Z = EP_PLY_Z0 + EP_LIP_H                 # 1572 — backboard top edge
CCT_BOARD_STEP_Z = {"A": EP_TOP_Z + 9, "D": EP_TOP_Z + 16, "B": EP_TOP_Z + 19, "F": EP_TOP_Z + 30, "C1": EP_TOP_Z + 39}
FAN_OUT_Z = EP_TOP_Z + 42       # A and B come back to the riser from their converters at this height, over the bonding wire, under the riser's wall piece
EP_RISER_WALL_Z0 = EP_TOP_Z + 50                # 1622 — bottom of the riser's wall piece

# In the ceiling trunk (inside Yd31.5–53.5, Z2344.5–2381.5) the cables lie in three rows, so a branch to a light passes over or under the rest:
# C1 and F at the top, D under them, A (to the +X end) and B (to the −X end) at the bottom. (yd, z) of each.
CCT_TRUNK_YD = {"A": 44, "D": 45, "B": 44, "F": 50.3, "C1": 36.9}
CCT_TRUNK_Z = {"A": TRUNK_Z - 25, "D": TRUNK_Z - 15, "B": TRUNK_Z - 25, "F": TRUNK_Z, "C1": TRUNK_Z}

# Riser → trunk: each cable leaves the riser's open top at its own Z under the rail (Yd < 30 stops at TOP_RAIL_Z0), the front lane lowest. A, B
# and C1 step sideways first (X), out of the way of D and F; then each goes forward to its lane and up through the trunk's bottom face.
CCT_STEP_Z = {"C1": EP_RISER_Z1 + 6, "F": EP_RISER_Z1 + 14, "B": EP_RISER_Z1 + 21, "D": EP_RISER_Z1 + 28, "A": EP_RISER_Z1 + 35}
CCT_STEP_DX = {"A": 14, "D": 0, "B": -14, "F": 0, "C1": 26}
assert max(CCT_STEP_Z.values()) + 2.5 < TOP_RAIL_Z0
WALL_DROP_Z = TOP_RAIL_Z0 - 10     # a circuit dropping down the wall leaves the trunk bottom and steps back under the rail here
CCT_WIRE_R = 2.5               # thin 12V conductor (was 6 — too fat; made the bundle read as one pipe)
CCT_WALL_YD = CCT_WIRE_R + 4   # a cable clipped flat to the wall's inner flat (P-clip loop round it)
assert LOADS["B"][1] == CCT_WALL_YD
CCT_BEND = 2 * CCT_WIRE_R      # every ceiling-circuit bend: the 2r project standard

SW_TERM_YD = EP_CTRL_FACE_YD - M6006_STUD_YD          # 85 — where a cable end sits on a fascia switch's rear studs
MSW_X = EP_X + MSW_DX                                 # master pump switch (Blue Sea 6010) center X, 4th in the fascia row
MSW_LINE = {"C1": (MSW_X - 20, MSW_BOX_ZC + 18), "C2": (MSW_X + 20, MSW_BOX_ZC + 18)}   # its two LINE studs (x, z), upper pair of the 6010's four
MASTER_SW_POS = (MSW_X - 20, SW_TERM_YD, MSW_BOX_ZC - 18)   # its C1 LOAD stud (rear, lower pair of the 6010) — the switched Cct-C feed leaves here

# Both busbars stand upright: (−) on the back plate, (+) beside it on 20mm spacers. (x, Yd of the back) by polarity.
BUS_AT = {"-": (EP_X + BUSBAR_NEG_DX, IP65_PLATE_YD), "+": (EP_X + BUSBAR_POS_DX, IP65_PLATE_YD + BUSBAR_POS_SPACER)}
BUS_Z0 = EP_H_LO + BUSBAR_DZ
BUS_STUD_Z = {"-": [BUS_Z0 + d for d in BUSBAR_NEG_STUDS], "+": [BUS_Z0 + BUSBAR_POS_STUD_INSET, BUS_Z0 + BUSBAR_L - BUSBAR_POS_STUD_INSET]}   # 1/4in studs, lowest first


def bus_stud(tag, k):
    """(x, yd, z) of the (−)/(+) busbar's stud k, lowest first, at the bar's front face, where the lugs land."""
    x, y = BUS_AT[tag]
    return x, y + BUSBAR_W, BUS_STUD_Z[tag][k]


# Cct E (inverter, 40A) has its own branch off the busbars — a Blue Sea 6006 disconnect on the EP fascia (extended down for it, under
# the interior E-stop; the fascia carries switches only) and its 5005 40A ANL fuse on the BACKBOARD in the open slot below the
# fascia, standing upright just −X of the E-stop trip line, so it is replaced from the front without taking the fascia off.
EP_FASCIA_Z0 = EP_H_LO - 300                          # EP access panel (fascia) bottom Z — extended 150mm down for the Cct-E 6006
EP_FASCIA_H = (EP_H_LO - 5) - EP_FASCIA_Z0              # fascia height: under the IP65 box down past the switch row + E-stop
INV_DISC_CX, INV_DISC_CZ = EP_X + CCTE_DISC_DX, EP_DISC_Z   # 3rd in the fascia switch row
INV_FUSE_XC = EP_X + EP_COL_W - 105                   # 5005 upright in the slot under the fascia, +X of the E-stop trip line
INV_FUSE_X0 = INV_FUSE_XC - ANL_BLK_W / 2
INV_FUSE_Z0 = EP_FASCIA_Z0 - 16 - ANL_BLK_L           # 16mm under the fascia
INV_FUSE_STUD_Z = [INV_FUSE_Z0 + ANL_BLK_L / 2 + d * ANL_STUD_PITCH / 2 for d in (-1, 1)]   # bottom (to the 6006), top (busbar in)
INV_STUD_YD = EP_FACE_YD + ANL_BLK_H + 8                           # just proud of the 5005 studs
INV_TERM_AT = {p: (INVERTER_X + dx, EP_FACE_YD + sum(INV_TERM_YD) / 2, INVERTER_Z + INVERTER_H + INV_TERM_UP - 10) for p, dx in INV_TERM_DX.items()}   # each lead's ferrule ends 10mm down in its clamp
INV_GND_AT = (INVERTER_X + INV_GND_DX, EP_FACE_YD + sum(INV_GND_YD) / 2, INVERTER_Z + INVERTER_H + INV_GND_UP - 10)   # its case ground wire, bare end in the lug
_DISC_X = EP_X + EP_MAIN_DX                # main disconnect center X (1st in the switch row)
_PVX = PV_DISC_X                          # PV-disconnect box center X


def sw_studs(cx):
    """X of a single-circuit m-Series switch's two rear studs (−X, +X)."""
    return cx - M6006_STUD_DX, cx + M6006_STUD_DX


INV_DISC_TERM_X, MAIN_TERM_X, PV_TERM_X = sw_studs(INV_DISC_CX), sw_studs(_DISC_X), sw_studs(_PVX)   # main: LOAD (→ busbar), LINE (contactor)

_MPPT_PV_Z = (MPPT_Z - 56, MPPT_Z - 43)   # PV+ / PV− come through the cross-member below the terminal cover

# Cut-outs (x, z, r) in the EP fascia: the m-Series front-panel mounting hole of each of the four switches. The MPPT cross-member has the
# solar cables' drilled holes, each on its cable's crossing.
EP_FASCIA_HOLES = [(x, EP_DISC_Z, M6006_HOLE_D / 2) for x in (_DISC_X, _PVX, INV_DISC_CX, MSW_X)]
PV_DROP_X = EP_X + EP_COL_W - 19          # PV+ drop: down the right edge, inside the EP side lip, clear of the main disconnect
MPPT_XM_HOLES = [(MPPT_XC + MPPT_TERM_DX[k], z, PV_CABLE_HOLE / 2) for k, z in zip(("PV+", "PV-"), _MPPT_PV_Z)]   # PV+ / PV− into the MPPT

# Cable glands of the IP65 box, one per cable: side ("floor" / "top"), size, x, Yd. The kit (cable-grommets) publishes no outside sizes:
# body radius, nut radius over its corners and height outside are from Heyco's catalog and the PG-7 grip (measure before drilling).
GLAND_SIZE = {"1/4": (8.7, 11.0, 21.0), "3/8": (11.0, 13.9, 24.3), "3/4": (17.3, 19.0, 34.0)}
GLAND_NUT_T, IP65_SHEET_T = 7.3, 1.2       # nut inside the box · box sheet (ASSUMED)
EP_GLANDS = {
    "main feed": ("floor", "3/4", 2148, 84.5), "battery -": ("floor", "3/4", 2112, 63.6),
    "inverter +": ("floor", "1/4", 2075, 81), "inverter -": ("floor", "1/4", 2075, 54),
    "C1": ("floor", "1/4", 1978, _TERM_YD), "C2": ("floor", "1/4", FUSE_POS["C2"][0], _TERM_YD), "pump feed in": ("floor", "3/8", 1959, 96),
    "coil ground": ("floor", "1/4", 1936, 80), "shore -": ("floor", "1/4", 1905, 50),
    "charge -": ("floor", "3/8", 1936, 52), "bond": ("top", "3/8", 2084, 60.8),
    "A +": ("top", "1/4", 2046, 48), "A -": ("top", "1/4", 2046, 71), "B +": ("top", "1/4", 2018, 48), "B -": ("top", "1/4", 2018, 71),
    "D -": ("top", "1/4", 1995, 48), "F -": ("top", "1/4", 1995, 71), "pump feed out": ("top", "3/8", 1964, 53),
    "D relay": ("top", "1/4", 2060, 136), "F relay": ("top", "1/4", 2084, 136), "relay ground": ("top", "1/4", 2108, 136)}

# ── Every cable on the board: {name: (label, start terminal, end terminal, radius, color)}. The turns in between are in electrical_routes.VIA.
PUMP_FEED_R, ESTOP_LINE_R = PUMP_CABLE_OD / 2, 4
PUMP_FEED_BEND = 7                        # its bends as drawn: the tight ones on the board are where the four cores run without their jacket
CONTACTOR_BODY_UP, CONTACTOR_FOOT_UP = 22, 6   # its studs' length below the body · its feet's lower edge over the stud tips (scaled off the 7700 drawing)
CONTACTOR_STUDS = [(CONTACTOR_X + CONTACTOR_W / 2 + d * 24.13, CONTACTOR_YD + 26.16, EP_POST_Z + 13.5) for d in (-1, 1)]   # both at the bottom, 48.26mm apart: battery side, load side
CONTACTOR_TAIL = (CONTACTOR_X + CONTACTOR_W / 2, CONTACTOR_YD + 13.3, EP_POST_Z - 6)     # its control wires leave between them (scaled off the maker's instructions)
CHG_LUG_WAY = (-math.sin(math.radians(45)), math.cos(math.radians(45)))      # the charge line's lug under the 2/0 one, turned this way past its barrel
CHG_LUG_TONGUE, CHG_LUG_BARREL = 19, 14                                                          # stud center to its barrel (6926K-series 6 AWG lug)
CHG_LINK_LUG = (*(CONTACTOR_STUDS[0][k] + CHG_LUG_TONGUE * CHG_LUG_WAY[k] for k in (0, 1)), CONTACTOR_STUDS[0][2])
CHG_LUG_Z = CONTACTOR_STUDS[0][2] + CABLE_2_0_R - 2.4 - 1.8                  # its underside
BATTERY_POS = (BA_X + BA_TERM_INSET[1], EP_FACE_YD + BA_TERM_INSET[0])      # pack 1's posts (manual p6): + at the wall end on its −X long edge
BATTERY_NEG = (BA_X + BA_PACK_W - BA_TERM_INSET[1], EP_FACE_YD + BA_D - BA_TERM_INSET[0], BA_H_HI + 12)   # − diagonally opposite, at the room end
_MRBF_ARM = (MRBF_L - MRBF_POST_IN - MRBF_STUD_IN) * math.sqrt(0.5)         # post to fuse stud, along X and Yd (turned 45°)

FUSE_STUD = (BATTERY_POS[0] + _MRBF_ARM, BATTERY_POS[1] + _MRBF_ARM, BA_H_HI + 29)   # the 2/0 lug on the fuse
LUG_UP = 2.4                               # a second ring terminal on a busbar stud sits this far over the first
C2_LOAD = (MSW_X + 20, SW_TERM_YD, MSW_BOX_ZC - 18)    # the pump switch's C2 LOAD stud
C2_JOIN = (VIA["pump feed"][0][0] + PUMP_FEED_R + WIRE_12AWG_R, SW_TERM_YD, C2_LOAD[2])   # ... its wire joins the pump cable beside the C1 LOAD stud

# The ring terminals on the busbars: (cable, bar, stud from the bottom, the cable's start?, stud hole radius, height over the bar).
BAR_LANDS = (("main feed", "+", 0, False, 3.2, 0), ("inverter +", "+", 0, True, 3.2, LUG_UP), ("5026 +", "+", 1, True, 3.2, 0),
             ("battery -", "-", 0, False, 3.2, 0), ("inverter -", "-", 1, True, 3.2, 0), ("charge -", "-", 2, False, 3.2, 0), ("bond", "-", 3, True, 3.2, 0),
             ("5026 -", "-", 3, False, 3.2, LUG_UP))
DUPLEX_JOIN_DX = 4.5                          # a ceiling circuit's − wire joins its + in the 2-core cable at the riser's foot, this far −X of it
RELAY_FEED_YD = RM_Y0 + 16                 # relay 30 legs, behind the 87 legs
MPPT_TERM = {k: (MPPT_XC + dx, EP_CTRL_FACE_YD + MPPT_PLATE_T + MPPT_TERM_YD, MPPT_Z) for k, dx in MPPT_TERM_DX.items()}
MPPT_GND = (MPPT_XC + 85, EP_CTRL_FACE_YD + MPPT_PLATE_T + 15, MPPT_Z + 12)          # its ground screw (scaled); the aluminum sheet is under the same feet
BOND_LUG = (CONTAINER_FLAT_X - CONTAINER_CORR_PITCH - 24, 0, EP_TOP_Z + 32)   # the bonding wire's lug: bare steel of the wall just above the board, beside the pull-switch cable
BOND_FOOT = (BOND_LUG[0] - 26, 6, BOND_LUG[2])                            # ... where the wire enters its barrel
C_BLACK, C_RED = "#202020", "#8B1A1A"


def riser_foot(cct, dx=0):
    """Circuit `cct`'s lane at the foot of the riser trunk."""
    return EP_RISER_X + dx, EP_FACE_YD + CCT_RISER_YD[cct], EP_RISER_JOG_Z + 10


def _on_bar(tag, k, r, up=0.0):
    x, y, z = bus_stud(tag, k)
    return x, y + up + r, z


def _on_leg(key, z):
    """(x, yd) of the upright leg of cable `key` that passes height z."""
    return next(a[:2] for a, b in zip(VIA[key], VIA[key][1:]) if a[:2] == b[:2] and min(a[2], b[2]) < z < max(a[2], b[2]))


def conv_term(cct, term, fwd=0.0):
    """(x, yd, z) where a wire enters terminal `term` of circuit `cct`'s converter, from below."""
    return FAN_CONV_X[cct] + FAN_CONV_TERM[term], EP_CTRL_FACE_YD + FAN_CONV_TERM_YD + fwd, FAN_CONV_Z


def _fan_supply_wires():
    """Each fan's stretch between its fuse in the box and its riser: up to the converter, through its output fuse and back; and the switches' cable."""
    red, out = CCT_WIRE_R, {}
    for c in "AB":
        color, run, side = CCT[c][0], f"Circuit {c} supply", 1 if c == "A" else -1
        plus, (hx, hy, hz) = conv_term(c, "IN+"), FAN_HOLD_AT[c]
        out |= {
            c: (f"{run} (5026 -> converter)", FUSE_POS[c], plus, red, color),
            f"{c} in -": (f"{run}, black core (cable -> converter)", (plus[0] - CCT_WIRE_R - RET_R, plus[1], FAN_CONV_Z - 24), conv_term(c, "IN-"), RET_R, C_BLACK),
            f"{c} link": (f"{run}, link (converter IN- -> OUT-)", conv_term(c, "IN-", 3.6), conv_term(c, "OUT-", 3.6), RET_R, C_BLACK),
            f"{c} fuse +": (f"{run}, output (converter -> 10A holder)", conv_term(c, "OUT+"), (hx, hy, hz + FAN_HOLD_L), WIRE_12AWG_R, color),
            f"{c} out -": (f"{run}, black core (converter -> fan cable)", conv_term(c, "OUT-"), (hx + side * (CCT_WIRE_R + RET_R), hy, FAN_CONV_Z - 21), RET_R, C_BLACK),
            f"{c} out": (f"{run} (10A holder -> riser)", (hx, hy, hz), (EP_RISER_X + CCT_WALL_DX.get(c, 0), CCT_WALL_LANE_YD[c], FAN_OUT_Z), red, color)}
    ax, bx = ((conv_term(c, "REM-")[0] + conv_term(c, "REM+")[0]) / 2 for c in "AB")
    yd, (_, lane, lz) = conv_term("A", "REM-")[1], VIA["fan switches"][-2]
    out["fan switches"] = ("Fan switch cable (fascia -> converters)", (FAN_SW_AT[0], EP_CTRL_FACE_YD - TOGGLE_BODY_D + 6, FAN_SW_AT[1]), (ax, yd, FAN_CONV_Z), SWITCH_LOOP_CABLE_OD / 2, "#6B7280")
    out["fan B switch"] = ("Fan switch cable, fan B cores (cable -> converter)", (bx, lane + SWITCH_LOOP_CABLE_OD / 2 + RET_R + 2.4, lz), (bx, yd, FAN_CONV_Z), RET_R, "#6B7280")
    return out


def _ep_wires():
    sw = lambda x, z=EP_DISC_Z: (x, SW_TERM_YD, z)  # noqa: E731
    lug = lambda n, d: (CHG_FUSE_X0, EP_FACE_YD + ANL_WIRE_YD, CHG_FUSE_STUD_Z[n] + d * CHG_WIRE_DZ)  # noqa: E731
    inv = lambda n: (INV_FUSE_XC, INV_STUD_YD, INV_FUSE_STUD_Z[n])  # noqa: E731
    w, e, green, gray = CCT_WIRE_R, CABLE_8AWG_R, "#2D7A2D", "#9AA0A6"
    chg_x, chg_y, chg_z = SHORE_CHG_X + SHORE_CHG_W / 2, EP_FACE_YD + SHORE_CHG_D / 2, SHORE_CHG_Z + SHORE_CHG_H
    out = _fan_supply_wires()
    for c in "DF":
        out[f"{c} feed"] = (f"Circuit {c} fuse -> relay", FUSE_POS[c], (RELAY_IN[c], RELAY_FEED_YD, RM_Z0), w, CCT[c][0])
        out[c] = (f"Circuit {c} + (relay -> riser)", (RELAY_OUT[c], RELAY_OUT_YD, RM_Z0), riser_foot(c), w, CCT[c][0])
    for c in "ABDF":
        out[f"{c} -"] = (f"Circuit {c} return (riser -> 5026 neg bus)", neg_screw(*RET_SCREW[c]), riser_foot(c, -DUPLEX_JOIN_DX), RET_R, C_BLACK)
    out |= {
        "C1": ("Cct C1 feed (fuse C1 -> 2-pole master switch)", FUSE_POS["C1"], sw(*MSW_LINE["C1"]), WIRE_12AWG_R, CCT["C1"][0]),
        "C2": ("Cct C2 feed (fuse C2 -> 2-pole master switch)", FUSE_POS["C2"], sw(*MSW_LINE["C2"]), WIRE_12AWG_R, CCT["C2"][0]),
        "pump feed": ("Cct C feed", MASTER_SW_POS, riser_foot("C1"), PUMP_FEED_R, "#F9A825"),
        "C -": ("Cct C return, pump cable breakout to the 5026 neg bus", (*_on_leg("pump feed", neg_screw(*RET_SCREW["C"])[2]), neg_screw(*RET_SCREW["C"])[2]), neg_screw(*RET_SCREW["C"]), RET_R, C_BLACK),
        "C2 out": ("Cct C2 switched wire (master switch -> pump cable)", C2_LOAD, C2_JOIN, WIRE_12AWG_R, CCT["C2"][0]),
        "shore +": ("Shore charger + lead (red, -> 5045 20A fuse)", (chg_x + 8, chg_y, chg_z), fuse4_screw("SC"), SHORE_LEAD_R, "#C0392B"),
        "shore -": ("Shore charger - lead (black, -> 5026 neg bus)", (chg_x - 12, chg_y, chg_z), neg_screw(*SHORE_NEG_SCREW), SHORE_LEAD_R, C_BLACK),
        "relay ground": ("Relay coil ground (relay block -> 5026 neg bus)", (RM_X0 + 6, RM_Y0 + 32, RM_Z0), neg_screw(*RELAY_GND_SCREW), RET_R, C_BLACK),
        "5026 -": ("5026 neg stud -> (-) busbar link (6 AWG)", NEG_STUD, _on_bar("-", 3, 3.5, LUG_UP), 3.5, C_BLACK),
        "5026 +": ("(+) busbar -> 5026 + stud jumper (4 AWG)", _on_bar("+", 1, 5), POS_STUDS[0], 5, "#C0392B"),
        "charge +": ("Charge line (MPPT -> charge fuse)", MPPT_TERM["BAT+"], lug(1, 1), CHG_LINE_R, C_RED),
        "charge link": ("Charge line (charge fuse -> contactor battery stud)", lug(0, -1), CHG_LINK_LUG, CHG_LINE_R, C_RED),
        "fuse feed": ("Charge line (charge fuse stud -> 5045 fuse block)", lug(0, 1), FUSE4_FEED, CHG_LINE_R, C_RED),
        "charge -": ("Charge line (MPPT - -> (-) busbar)", MPPT_TERM["BAT-"], _on_bar("-", 2, CHG_LINE_R), CHG_LINE_R, C_BLACK),
        "mppt ground": ("Solar charger ground wire (charger -> container bonding point)", MPPT_GND, (BOND_LUG[0], 8, BOND_LUG[2] - 8), GND_R, "#2D7A2D"),
        "inverter ground": ("Inverter ground wire (inverter case -> container bonding point)", INV_GND_AT, (BOND_LUG[0] + 8, 8, BOND_LUG[2]), GND_R, "#2D7A2D"),
        "bond": ("Bonding wire (4 AWG, (-) busbar -> container wall)", _on_bar("-", 3, 5), BOND_FOOT, 5, "#4C8C2B"),
        "inverter +": ("Cct E + feed (8 AWG, (+) busbar -> 5005 40A)", _on_bar("+", 0, e, LUG_UP), inv(1), e, CCT["E"][0]),
        "inverter link": ("Cct E + link (8 AWG, 5005 -> 6006)", inv(0), sw(INV_DISC_TERM_X[0]), e, CCT["E"][0]),
        "inverter out": ("Cct E + feed (8 AWG, 6006 -> inverter +)", sw(INV_DISC_TERM_X[1]), INV_TERM_AT["+"], e, CCT["E"][0]),
        "inverter -": ("Cct E - return (8 AWG, (-) busbar -> inverter -)", _on_bar("-", 1, e), INV_TERM_AT["-"], e, C_BLACK),
        "control": ("Contactor control wires (contactor -> 5045)", CONTACTOR_TAIL, fuse4_screw("contactor"), ESTOP_LINE_R, "#6B7280"),
        "coil ground": ("Contactor coil ground (control wires -> 5026 neg bus)", VIA["control"][-1], neg_screw(*COIL_GND_SCREW), WIRE_12AWG_R, C_BLACK),
        "estop trip": ("E-stop trip line (5045 2A fuse + contactor -> interior E-stop)", fuse4_screw("estop"),
                       (EP_X + EP_ESTOP_DX, EP_CTRL_FACE_YD - ESTOP_BODY_D, EP_ESTOP_Z), ESTOP_LINE_R, "#586070"),
        "estop link": ("E-stop parallel link (interior -> exterior E-stop)", (EP_X + EP_ESTOP_DX + 16, EP_CTRL_FACE_YD - ESTOP_BODY_D, EP_ESTOP_Z),
                       (PWR_PANEL_X + PP_ESTOP_XY[0], PP_IN_Y, PWR_PANEL_Z + PP_ESTOP_XY[1]), ESTOP_LINE_R, "#586070"),
        "PV + in": ("PV feed (+ solar busbar -> array disconnect, top)", pv_bus_end(0, 0), sw(PV_TERM_X[1]), PV_LINE_R, green),
        "PV + out": ("PV feed (array disconnect -> MPPT)", sw(PV_TERM_X[0]), MPPT_TERM["PV+"], PV_LINE_R, green),
        "PV -": ("PV- feed (- solar busbar -> MPPT -)", pv_bus_end(1, 0), MPPT_TERM["PV-"], PV_LINE_R, gray),
        "120V": ("Cct E AC line (inlet box -> cooler outlet box)", ac.cable_end("inverter inlet"), ac.cable_end("cooler outlet"), AC_CABLE[0] / 2, "#E8884A"),
        "shore AC": ("Shore charger AC line (shore inlet box -> outlet box)", ac.cable_end("shore inlet"), ac.cable_end("charger outlet"), AC_CABLE[0] / 2, "#E8B04A"),
        "AC cord": ("Cct E AC cord (inverter -> inlet box)", *ac.cord_ends(), 4, "#303030"),
        "main feed": ("Main feed (disconnect → busbar +)", sw(MAIN_TERM_X[0]), _on_bar("+", 0, CABLE_2_0_R), CABLE_2_0_R, C_RED),
        "battery +": ("Battery + link (main fuse -> contactor)", FUSE_STUD, CONTACTOR_STUDS[0], CABLE_2_0_R, C_RED),
        "contactor out": ("Battery + cable (2/0 AWG, contactor → main disconnect)", CONTACTOR_STUDS[1], sw(MAIN_TERM_X[1]), CABLE_2_0_R, C_RED),
        "battery -": ("Battery − cable (2/0 AWG)", BATTERY_NEG, _on_bar("-", 0, CABLE_2_0_R), CABLE_2_0_R, C_BLACK),
    }
    return out


EP_WIRES = _ep_wires()


def wire_points(key):
    """(x, yd, z) points of one of the board's cables, terminal to terminal: the 3D run and the 2D sheets both draw THIS."""
    _, a, b, _, _ = EP_WIRES[key]
    return _dedup([a, *VIA.get(key, ()), b])


# P-clips on the board's cables: (cable, center, axis the cable runs along there). Each stands on the surface behind it, the solar cable
# to the charger on the shelf-side lip (the 120V line runs behind it).
EP_CLIPS = (("A out", (2068, 124.5, 1675), "z"), ("B out", (2044, 124.5, 1675), "z"), ("A fuse +", (2088, 124.5, 1715), "z"), ("B fuse +", (1995, 124.5, 1715), "z"),
            ("fan switches", (1875, 124.6, 1643), "x"), ("fan switches", (2147, 124.6, 1643), "x"), *(("fan switches", (1840.5, 64, z), "z") for z in (1100, 1350, 1480)),
            ("shore AC", (1839.5, 25.5, 1722), "z"), *(("shore AC", (1844.4, 212, z), "z") for z in (1540, 1200, 910)), ("120V", (2092, 29, 790), "z"), ("120V", (1975, 29, 962), "x"), ("120V", (1857, 29, 1200), "z"), ("120V", (1857, 29, 1520), "z"), ("120V", (1857, 11, 1690), "z"),
            ("estop trip", (2020.3, 29.5, 830), "z"), ("shore +", (1955, 48, 921), "x"), ("coil ground", (2036, 39.5, 860), "z"), ("coil ground", (1990, 39.5, 1124), "x"), ("charge +", (1924, 90, 1122.5), "x"), ("estop link", (1955, 28, 940), "x"), ("estop link", (1842, 28, 1230), "z"), ("estop link", (1842, 28, 1545), "z"), ("estop link", (1678, 52, 1895), "z"),
            ("PV + in", (1735, 32, 1864), "x"), ("PV + in", (1900, 32, 1864), "x"), ("PV + in", (2150, 56, 1908), "x"), ("PV + in", (2210, 56, 1520), "z"), ("PV + in", (2160, 40, 1133), "x"),
            ("PV + out", (1955, 47, 1010), "x"), ("PV + out", (1857, 47, 1290), "z"), ("PV -", (1690, 28, 1770), "x"), ("PV -", (1900, 28, 1770), "x"), ("inverter -", (2200, 24, 1045), "z"),
            ("inverter -", (2200, 24, 660), "z"), ("inverter out", (2148.7, 27.5, 850), "z"), ("inverter out", (2148.7, 27.5, 672), "z"),
            *(("inverter ground", (x, 24, z), "z") for x, z in ((2211, 560), (2211, 830), (2211, 1100), (2189, 1370))))


def on_lip(key, c, axis):
    """Whether this clip stands on the shelf-side lip's inner face."""
    return axis == "z" and (key in ("PV + out", "fan switches") or key == "shore AC" and c[2] < EP_TOP_Z)


def wall_backing(c):
    """The backing behind a cable P-clip on the EP wall: the external panel's face-plate inner surface inside the
    hood, the IP65 back plate inside the enclosure, the EP plywood's face over the board, else the wall's inner flats (Yd 0)."""
    x, y, z = c
    if PWR_PANEL_X <= x <= PWR_PANEL_X + PWR_PANEL_W and PWR_PANEL_Z <= z <= PWR_PANEL_Z + PWR_PANEL_H:
        return 1, PP_IN_Y
    ix0, iz0 = EP_X + IP65_ENCL_X, IP65_ENCL_Z0
    if ix0 <= x <= ix0 + IP65_ENCL_W and iz0 <= z <= iz0 + IP65_ENCL_H:
        return 1, IP65_PLATE_YD
    if EP_PLY_X0 <= x <= EP_PLY_X1 and z <= EP_TOP_Z:
        return 1, EP_FACE_YD
    if y > EP_CTRL_FACE_YD and z >= FAN_XM_Z0:
        return 1, EP_CTRL_FACE_YD
    return 1, 0.0


# ── Conductor run, ORTHOGONAL per skill_plumbing_drawing (matches the overview's
# lighting_wiring conduit style): rise out of the enclosure, pull to the pinhole-wall
# trunking line, run ALONG the ceiling, cross out to the load, drop perpendicular.
# Every segment changes exactly ONE axis — no diagonals.
def _run_points(cct, load):
    """The orthogonal fuse → trunk → load route (x, yd, z) for a single-load circuit — the 3D run and the
    2D wiring sheets both draw THIS."""
    lx, lyd, lz = load
    tyd, tz = CCT_TRUNK_YD[cct], CCT_TRUNK_Z[cct]         # this circuit's OWN lane and row in the trunk
    if lyd < CEIL_TRUNK_YD0:        # a wall load: down out of the trunk, back under the rail to the wall, down the wall
        tail = [(lx, tyd, WALL_DROP_Z), (lx, lyd, WALL_DROP_Z), (lx, lyd, lz)]
    else:                           # a room load: out through the lid toward it (Yd), drop perpendicular (Z)
        tail = [(lx, tyd, TRUNK_Z), (lx, lyd, TRUNK_Z), (lx, lyd, lz)]
    return _dedup([
        *up_head(cct),              # off its screw, into the ribbon, out the box top, up the wall riser into the trunk
        (lx, tyd, tz),              # run ALONG the trunk to the load's X (X)
        *tail,
    ])


def up_head(cct):
    """A ceiling circuit from its converter's output fuse (A, B) or its relay (D, F) into the riser and up it to the ceiling trunk."""
    pts = wire_points(f"{cct} out" if f"{cct} out" in EP_WIRES else cct)
    return _dedup([*pts, *riser_top(cct, pts[-1][2])])


def terminal_lands():
    """Every wire that lands on the 5026: [(tag, (x, yd, z), the way its barrel points (axis, sign), wire radius, stud radius)]."""
    lands = [(c, FUSE_POS[c], ("z", 1 if FUSEBLK_SLOT[c] % 2 else -1), CCT_WIRE_R if c in "ABDF" else WIRE_12AWG_R, 2.4)
             for c in FUSEBLK_SLOT]
    lands += [(f"{c} -", neg_screw(*RET_SCREW[c]), ("y", 1), RET_R, 2.4) for c in RET_SCREW]
    return lands + [("neg post", NEG_STUD, ("y", 1), 3.5, 3.2), ("+ post", POS_STUDS[0], ("y", 1), 5, 3.2),
                    ("relay coil gnd", neg_screw(*RELAY_GND_SCREW), ("y", 1), RET_R, 2.4),
                    ("contactor coil gnd", neg_screw(*COIL_GND_SCREW), ("y", 1), RET_R, 2.4), ("shore charger -", neg_screw(*SHORE_NEG_SCREW), ("y", 1), SHORE_LEAD_R, 2.4)]


def pull_switch_glands():
    """(name, (x, yd, z) on the box face, axis, outward sign) — the D box's −X face (the loop cable in) and both boxes'
    room-side faces (the F jumper), each 69915K47 centered below the mounting ears."""
    gz = C_HGT - MSW_BOX_D + CORD_GRIP_D / 2 + 3.5
    (dx, fx), cy = [x + 20 for x in PULL_SW_X], PULL_SW_YD + 20
    return [("Pull-switch cord grip (loop in, 69915K47)", (dx - MSW_BOX_W / 2, cy, gz), "x", -1),
            ("Pull-switch cord grip (jumper, D box, 69915K47)", (dx, cy + MSW_BOX_H / 2, gz), "y", 1),
            ("Pull-switch cord grip (jumper, F box, 69915K47)", (fx, cy + MSW_BOX_H / 2, gz), "y", 1)]


def pull_switch_jumper_points():
    """F's coil loop: out the D box's room-side cord grip, round a short U and in through the F box's."""
    (_, (dx, y, z), _, _), (_, (fx, _, _), _, _) = pull_switch_glands()[1:]
    yo = y + CORD_GRIP_L + 18
    return [(dx, y + CORD_GRIP_L, z), (dx, yo, z), (fx, yo, z), (fx, y + CORD_GRIP_L, z)]


def relay_coil_points():
    """{run: points} — the relay coils' wiring to the pull switches:
    ONE 18/4 cable carrying both pull-switch loops: out the block's +X end, up out of the box top, back to the wall,
    up behind the PV / E-stop runs, −X along the wall under the rail (over the riser top, behind its cables), forward
    into the ceiling trunk's back lane and along to the pull-switch box."""
    _, (gx, gy, gz), _, _ = pull_switch_glands()[0]          # the D box's loop cord grip
    lz = gz                                                   # along the trunk, under the circuit lanes
    return {
            "Pull-switch loop cable (18/4, relays -> pull-switch box)": [
                (LOOP_X, RM_Y0 + RELAY_MOD_D / 2, RM_TOP), (LOOP_X, RM_Y0 + RELAY_MOD_D / 2, EP_H_HI + 60),
                (LOOP_X, LOOP_YD, EP_H_HI + 60), (LOOP_X, LOOP_YD, LOOP_RUN_Z), (LOOP_STEP_X, LOOP_YD, LOOP_RUN_Z),
                (LOOP_STEP_X, LOOP_TRUNK_YD, LOOP_RUN_Z), (LOOP_STEP_X, LOOP_TRUNK_YD, lz), (gx - 14, LOOP_TRUNK_YD, lz),
                (gx - 14, gy, lz), (gx - CORD_GRIP_L, gy, lz)]}      # out of the trunk lid under the circuit lanes, into the D box's −X cord grip


def riser_top(cct, jz=EP_RISER_JOG_Z):
    """Circuit `cct` from its riser lane at height jz (the riser's foot): up the riser on the backboard, back to its wall lane over the board's top
    edge, up the wall riser, out of its open top, forward under the near top side rail at its own step height, and up into the
    ceiling trunk to its trunk lane (x, yd, z)."""
    ry, wy, ty, sz, bz = CCT_RISER_YD[cct], CCT_WALL_LANE_YD[cct], CCT_TRUNK_YD[cct], CCT_STEP_Z[cct], CCT_BOARD_STEP_Z[cct]
    x, wx = EP_RISER_X + CCT_STEP_DX[cct], EP_RISER_X + CCT_WALL_DX.get(cct, 0)
    on_board = [(EP_RISER_X, EP_FACE_YD + ry, jz), (EP_RISER_X, EP_FACE_YD + ry, bz), (wx, wy, bz)]
    step = [(x, wy, sz)] if abs(ty - wy) > 2 * PUMP_FEED_R else []      # C1's lanes are nearly in line: it goes straight across
    return _dedup([*(on_board if jz < bz else [(wx, wy, jz)]), (wx, wy, sz), *step, (x, ty, sz), (x, ty, CCT_TRUNK_Z[cct])])


def run_phases(cct, load):
    """A single-load circuit in its two building phases: "trunk" = the cable from the load to the ceiling trunk above the riser, "riser" = from there
    down to the fuse. They meet in the trunk, past the bend."""
    pts = _run_points(cct, load)
    j = next(k for k, q in enumerate(pts) if q[2] == CCT_TRUNK_Z[cct])      # into the ceiling trunk above the riser
    split = (pts[j][0] + math.copysign(60, load[0] - pts[j][0]), *pts[j][1:])
    return {"trunk": [split, *pts[j + 1:]], "riser": [*pts[:j + 1], split]}


def off_trunk(pts, load):
    """The clipped part of a single-load circuit: the cross off its trunk lane + the drop to the load (Fan A's far-end cross/drop, Fan B's wall
    drop). The along-ceiling leg sits in the trunk."""
    return pts[next(k for k, q in enumerate(pts) if q[0] == load[0]):]


def light_runs(cct, ends):
    """A lighting circuit to its fixtures: ([(name, points, bend radius or None)], the stretches that are clipped). A feed from the relay to the
    ceiling line, a spine along the trunk over all fixtures, and a cross + drop at each one (its own Yd)."""
    what, tyd, tz, ends = CCT[cct][1], CCT_TRUNK_YD[cct], CCT_TRUNK_Z[cct], sorted(ends)       # this circuit's OWN lane and row in the trunk
    brs = [_dedup([(x, tyd, tz), (x, yd, tz), (x, yd, z)]) for x, yd, z in ends]
    runs = [(f"Circuit {cct} feed ({what})", up_head(cct), CCT_BEND),
            (f"Circuit {cct} ceiling spine ({what})", _dedup(brs[0][::-1] + (brs[-1] if len(brs) > 1 else [])), CCT_BEND)]     # the end fixtures' drops bend off the spine itself
    longest = {}
    for (x, yd, z), br in zip(ends, brs):
        if abs(yd - tyd) > abs(longest.get(x, (tyd, None))[0] - tyd):
            longest[x] = (yd, br)
    runs += [(f"Circuit {cct} drop X{int(x)} ({what})", br, CCT_BEND) for (x, _, _), br in list(zip(ends, brs))[1:-1] if len(br) > 1]
    # Clip only the LONG drops (the corridor light's cable crosses the corridor off the trunk), once per X — two fixtures
    # at one X share the stub, so only the longer branch is clipped; the tray/safelight stubs sit at the ceiling.
    return runs, [br for _, (yd, br) in sorted(longest.items()) if abs(yd - tyd) > 200]


def fan_conv_holes(cct):
    """(x, z) of one converter's four screws."""
    cx, cz = FAN_CONV_X[cct] + FAN_CONV_W / 2, FAN_CONV_Z + FAN_CONV_H / 2
    return [(cx + sx * FAN_CONV_HOLE_W / 2, cz + sz * FAN_CONV_HOLE_H / 2) for sx in (-1, 1) for sz in (-1, 1)]


FAN_SUP_WIRES = [f"{c}{k}" for c in "AB" for k in ("", " in -", " link", " fuse +", " out -")] + ["fan switches", "fan B switch"]


def fan_switch_window():
    """(x0, x1, z0, z1) of the opening in the fascia behind the fans' switch plate."""
    (x, z), w, h = FAN_SW_AT, FAN_SW_WINDOW_W / 2, FAN_SW_WINDOW_H / 2
    return x - w, x + w, z - h, z + h


def ep_clips(zs=EP_XM_CLIP_Z):
    """The cross-member's clips: (x of the lip's inside face, direction away from the lip, center Z)."""
    return [(x, d, z) for x, d in ((EP_PLY_X0 + EQPANEL_T, 1), (EP_PLY_X1 - EQPANEL_T, -1)) for z in zs]


def fan_xm_clips():
    """The same for the fans' cross-member."""
    return [(x, d, z) for x, d, side in ((EP_PLY_X0 + EQPANEL_T, 1, "left"), (EP_PLY_X1 - EQPANEL_T, -1, "right")) for z in FAN_XM_CLIP_Z[side]]


def anl_block_holes():
    """(x, z) of the four #10 screws that hold the two 5005 blocks to the backboard."""
    return [(x0 + ANL_BLK_W / 2, z0 + ANL_BLK_L / 2 + s * ANL_HOLE_P / 2) for x0, z0 in ((CHG_FUSE_X0, CHG_FUSE_Z0), (INV_FUSE_X0, INV_FUSE_Z0)) for s in (-1, 1)]


def fuse4_holes():
    """(x, z) of the 5045's two #8 screws."""
    return [(FUSE4_X0 + FUSE4_L - x, FUSE4_Z0 + FUSE4_HOLE_IN) for x in FUSE4_HOLES]


def ep_strap_slots():
    """(x0, x1, z0, z1) of the battery straps' slots through the EP backboard."""
    return [(a, b, z - BA_STRAP_SLOT_H / 2, z + BA_STRAP_SLOT_H / 2) for z in BA_STRAP_Z for a, b in BA_STRAP_SLOTS]


def battery_shelf_screws():
    """((Yd up into the shelf, Yd into the lip) of the side angle, (X up into the shelf, X into the backboard) of the back angle)."""
    (y0, ly), (x0, lx) = BA_SHELF_SIDE, BA_SHELF_BACK
    return ([y0 + 20, y0 + ly / 2, y0 + ly - 20], [y0 + 40, y0 + ly / 2 + 20, y0 + ly - 40]), ([x0 + 20, x0 + lx - 20], [x0 + 40, x0 + lx - 40])


BATTERY_LUGS = (("battery -", BATTERY_NEG, (1, 0)), ("main fuse", FUSE_STUD, (0, 1)), ("contactor in", CONTACTOR_STUDS[0], (0, 1)), ("contactor out", CONTACTOR_STUDS[1], (0, 1)))            # the 2/0 lugs that lie flat on a stud: (name, stud, way the cable leaves)


def cooler_cord_points():
    """The cooler's cord, outlet to cooler (x, yd, z)."""
    out = PWR_PANEL_FACE_Y - OUTLET_GASKET[2] - OUTLET_STRAP_T - OUTLET_FACE   # the outlet's face
    drop = -WALL - 15                     # the cord hangs down inside the cover, in front of the pan's flange
    return [(OUTLET_X, out, OUTLET_Z), (OUTLET_X, drop, OUTLET_Z), (OUTLET_X, drop, PWR_PANEL_Z - PWR_PANEL_FLANGE - 20),
            (EVAP_DUCT_X + EVAP_W / 2 - 80, -WALL - EVAP_D / 2 - 100, EVAP_H - 70)]      # the cooler's top inlet


def trunk_span():
    """X extent of the ceiling trunk: ONLY the circuit range (door-end first tap → Fan A), so there is no dead-end stub."""
    cxs = [LOADS[c][0] for c in ("A", "B", "C1", "E")] + \
          [e[0] for e in LED_ENDS + SAFE_ENDS] + [_FBLK_X0, _FBLK_X0 + FUSEBLK_W]
    return min(cxs) - 40, max(cxs) + 40


def trunk_screw_xs():
    """X of each #12 drilling screw fixing the ceiling trunk's base to the near top side rail, ~CEIL_TRUNK_SCREW_SP apart."""
    tx0, tx1 = trunk_span()
    n = max(2, round((tx1 - tx0) / CEIL_TRUNK_SCREW_SP) + 1)
    return [tx0 + 40 + (tx1 - tx0 - 80) * i / (n - 1) for i in range(n)]


def ep_riser_pieces():
    """The riser trunk's two pieces (what it is fixed to, base Yd, z0, z1): on the EP backboard to its top edge, then on the wall."""
    return [("EP backboard", EP_FACE_YD, EP_RISER_JOG_Z + 10, EP_TOP_Z), ("wall", 0, EP_RISER_WALL_Z0, EP_RISER_Z1)]


def riser_fix_zs():
    """Z of each riser fixing: near both ends of each piece."""
    return [z for _, _, z0, z1 in ep_riser_pieces() for z in (z0 + 30, z1 - 20)]


def solar_cable_points(i, sym):
    """(x, yd, z) points of one of the six cables from panel i to its socket: along the ground, round the cooler on the power panel's side, and up
    the wall, leaning over to the sockets above the cooler's top. The report's cut lengths come from this run plus the panel's own leads."""
    side, step = -1 if sym == "+" else 1, PV_CABLE_OD + 1
    x0 = SOLAR_ARRAY_X + i * (SOLAR_PANEL_W + SOLAR_GAP) + SOLAR_PANEL_W / 2 + side * PV_PLUG_D
    lane = SOLAR_CABLE_X + i * SOLAR_CABLE_PITCH + (side + 1) / 2 * step
    turn = SOLAR_CABLE_TURN_YD - i * step - (1.5 * step if (side > 0) == (lane > x0) else 0)      # the outer cable of a pair turns first
    x, z = PWR_PANEL_X + PP_MC4_XS[sym == "-"], PWR_PANEL_Z + PP_MC4_ZS[i]
    ground, wall = SOLAR_ARRAY_Z + PV_CABLE_OD / 2, SOLAR_CABLE_WALL_YD - i * step     # each higher pair one cable further out, past the plugs under it
    return [(x0, SOLAR_ARRAY_YD + 30, ground), (lane, turn, ground), (lane, wall, ground), (lane, wall, EVAP_H),
            (x, wall, PWR_PANEL_Z - PWR_PANEL_FLANGE - 60), (x, wall, z), (x, PWR_PANEL_FACE_Y - MC4_STUB_OUT - PV_PLUG_L, z)]


def fan_b_flex_points():
    """Wall box → Fan B frame's near face, as (x, yd, z): out of the box's door side, along the wall and out to the fan, on the door
    side of everything on the film's frame and slides."""
    x = fan_body_x(FAN_B_BAND_T, -1) - FAN_BODY_D / 4
    return [(_FANB_BOX_X - 40, 38, FAN_B_H), (x, 38, FAN_B_H), (x, FAN_B_YD - FAN_FRAME_W / 2, FAN_B_H)]


def pump_feed_head():
    """The switched pump cable: master switch LOAD → up through the box → riser → ceiling trunk (x, yd, z)."""
    return _dedup([*wire_points("pump feed")[:-1], *riser_top("C1", EP_RISER_JOG_Z + 10)[1:]])
