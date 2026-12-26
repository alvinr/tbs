# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_routes.py — the water lines, each a Route with the valves and clamps on it.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import bought
import tbs_constants as t
from route import Route, clamp

HALF, Q3 = t.PUMP_PIPE_OD, t.TAP_PIPE_OD                     # 1/2in and 3/4in Sch 40
UP, OUT = (0, 0, 1), (0, 1, 0)

# The four lanes under the right walkway: evenly spaced between the two long beams, the first nearest the totes
_IN, _OUT = t.RWK_X_L + t.RWK_BEARER_W + 20.5, t.RWK_X_R - t.RWK_BEARER_W - 20.5      # half a line and 10mm off each beam
LANE_X = [round(_OUT - k * (_OUT - _IN) / 3) for k in range(4)]
BLUE_X = LANE_X[0] - (HALF + 5)                              # the Blue trunk's own lane, 5mm off its neighbor

WALL_YD = t.PROC_TRAY_YD_NEAR - 11                           # the lane along the pinhole wall, against the tray's near rim
TRUNK_Z = t.SPRAY_BAR_FEED_Z
BV04_Z = 1010
TAP_CLAMP_ZS = (250, 550, 850, 1150)


def tap(swing=False):
    """TAP-01: the end of the Blue trunk along the pinhole wall, the 3/4in riser over the shelf, its shut-off valve and clamps. `swing` adds the room the valve's lever takes."""
    x = t.TAP_X
    trunk = Route("trunk-wall", "Blue Supply Trunk (1/2in PVC)", [(BLUE_X - 50, WALL_YD, TRUNK_Z), (x, WALL_YD, TRUNK_Z), (x, WALL_YD, TRUNK_Z + 50)], HALF, "pvc-half", t.C_PIPE_FRESH,
                  bend=t.PVC40_EL90_G["1/2"], fitting="elbow-half")
    riser = Route("tap", "TAP-01 Branch (3/4in)", [(x, WALL_YD, TRUNK_Z + 50), (x, WALL_YD, t.SHELF_STOW_TOP_Z), (x, WALL_YD + 100, t.SHELF_STOW_TOP_Z), (x, WALL_YD + 100, t.TAP_Z)],
                  Q3, "pvc-three-quarter", t.C_PIPE_FRESH)
    out = trunk.parts() + riser.parts() + bought.put("valve-v050fp-supply", "bv-04", "BV-04 (chem tap isolation)", (x, WALL_YD, BV04_Z), z=UP, y=OUT, swing=swing)
    for z in TAP_CLAMP_ZS:
        out += clamp(f"tap-clamp-{z}", "Wall-standoff riser P-clip", Q3, (x, WALL_YD, z), (x, 0, z), (1, 0, 0))
    return out
