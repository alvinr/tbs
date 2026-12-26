# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_layout.py — where the tote frame's members and its boards' fixings stand, worked out from tbs_constants alone: the frame's
definition (src/cad/ibc_def.py), its sheets and its cut list (ibc_frame_cutlist.py) read it from here."""
import math

from tbs_constants import (C_LEN, CORRIDOR_YD_FAR, CORRIDOR_YD_NEAR, CPANEL_CHASE_PLIES, CPANEL_FRAME_X, CPANEL_SHIRT_X, CPANEL_X, END_WALL_T, EQPANEL_T,
                           FLOOR_PLATE_T, IBC_BOX_DEPTH, IBC_FOOT_PLATE_T, IBC_FRAME_RHS, IBC_FRAME_TOP_Z, IBC_FRONT_RAIL_W, PUMP_PIPE_OD, RWK_PIPE_Z0, WALKWAY_GRATE_T, WALKWAY_H,
                           XPORT_ADAPTER_L, XPORT_BOX_CLR, XPORT_BULK_FLANGE_T, XPORT_CAP_D, XPORT_NPT_ENGAGE)

S, EQT = IBC_FRAME_RHS, EQPANEL_T
FRONT_X, BACK_X, DEPTH = CPANEL_FRAME_X, CPANEL_X, IBC_BOX_DEPTH          # upright front faces: front pair, back pair
YD_NEAR, YD_FAR = CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR
TOP_Z = IBC_FRAME_TOP_Z
FRAME_BASE_Z = FLOOR_PLATE_T + IBC_FOOT_PLATE_T                           # the uprights stand on the foot plates, those on the sub-plate
FRONT_RAIL_CX = FRONT_X + S - IBC_FRONT_RAIL_W / 2                        # the narrow front bottom rail is flush with the uprights' back

# Ring rails are cut to whole millimeters; the rest of the clear span closes in the end welds, half at each end.
_yd, _x = (YD_FAR - S) - (YD_NEAR + S), BACK_X - (FRONT_X + S)
RAIL_YD_L, RAIL_X_L = math.floor(_yd), math.floor(_x)
RAIL_YD_Y0, RAIL_X_X0 = YD_NEAR + S + (_yd - RAIL_YD_L) / 2, FRONT_X + S + (_x - RAIL_X_L) / 2

# Pump-mount shirt: spacer blocks between it and the rear panel, at the rear-panel brackets' heights
SHIRT_X, SHIRT_CLEAT_PLIES = CPANEL_SHIRT_X, CPANEL_CHASE_PLIES
SHIRT_CLEAT_W, SHIRT_CLEAT_H = 40, 120
SHIRT_CLEAT_Z = (380, 920, 1560)                                          # block bottoms, near edge
SHIRT_CLEAT_Z_FAR = (380, 920, 1340)                                      # far edge: the top one stands under the X3 run, clear of the P-03 → X4 drop
SHIRT_SCREW_YD, SHIRT_SCREW_DZ = 30, 45                                   # from the block's frame edge; ± from its mid-height
SHIRT_SCREW_N = 2 * 2 * 2 * len(SHIRT_CLEAT_Z)                            # edges × faces × 2 per face × stations

SB_SIDES = ("far", "near", "near-upper", "far-upper")                  # pump-run boards in the frame's two sides, 4 brackets each
SB_X0, SB_NEAR_Z = FRONT_X + S, (270, 1080)                               # front posts' inner face; the near board's bottom and top

RIBBON_SUP_YD, RIBBON_SUP_BAR, RIBBON_SUP_L = [200, 450, 700, 950], (25, 3), 143     # cross-beams under the right deck: stations, flat bar, whole-mm cut
RIBBON_SUP_TOPS = [round(q - PUMP_PIPE_OD / 2, 2) for q in [WALKWAY_H - WALKWAY_GRATE_T - PUMP_PIPE_OD / 2] * 3 + [RWK_PIPE_Z0]]                       # their tops: the pipes' soffits

# Port box in the sealed end wall: X1, X3 and X4 stand on its back plate, one above the other
COL_R = 1241                                                              # the ports' line, Yd
XPORT_CAP_BEYOND = 24                                                     # dust cap past the adapter's cam end: lanyard lug and its end wall
XPORT_BACK_X = C_LEN + END_WALL_T - (XPORT_BULK_FLANGE_T + XPORT_ADAPTER_L - XPORT_NPT_ENGAGE + XPORT_CAP_BEYOND) - 5     # back plate's outer face: a capped port ends 5mm inside the wall's skin
XPORT_BOX_Y1 = COL_R + XPORT_CAP_D / 2 + XPORT_BOX_CLR
XPORT_BOX_Y0 = XPORT_BOX_Y1 - 150                                         # room for a hand beside the hose coupler
