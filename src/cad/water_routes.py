# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_routes.py — the water lines along the pinhole wall, each a Route with the valves and clamps on it.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import bought
import kernel as K
import tbs_constants as t
from part import Part
from route import Route, clamp, dot, go, sub, unit

HALF, Q3 = t.PUMP_PIPE_OD, t.TAP_PIPE_OD                     # 1/2in and 3/4in Sch 40
UP, OUT = (0, 0, 1), (0, 1, 0)

# The four lanes under the right walkway: evenly spaced between the two long beams, the first nearest the totes
_IN, _OUT = t.RWK_X_L + t.RWK_BEARER_W + 20.5, t.RWK_X_R - t.RWK_BEARER_W - 20.5      # half a line and 10mm off each beam
LANE_X = [round(_OUT - k * (_OUT - _IN) / 3) for k in range(4)]
BLUE_X = LANE_X[0] - (HALF + 5)                              # the Blue trunk's own lane, 5mm off its neighbor

WALL_YD = t.TRUNK_WALL_YD                                    # the lane along the pinhole wall, just off the tray's near rim
TRUNK_Z = t.SPRAY_BAR_FEED_Z
BV04_Z = 1010
TAP_CLAMP_ZS = (250, 550, 850, 1150)


def tap(swing=False, clamps=True):
    """TAP-01: the end of the Blue trunk along the pinhole wall, the 3/4in riser over the shelf, its shut-off valve and clamps. `swing` adds the room the valve's lever takes."""
    x = t.TAP_X
    trunk = Route("trunk-wall", "Blue Supply Trunk (1/2in PVC)", [(BLUE_X - 50, WALL_YD, TRUNK_Z), (x, WALL_YD, TRUNK_Z), (x, WALL_YD, TRUNK_Z + 50)], HALF, "pvc-half", t.C_PIPE_FRESH,
                  bend=t.PVC40_EL90_G["1/2"], fitting="elbow-half")
    riser = Route("tap", "TAP-01 Branch (3/4in)", [(x, WALL_YD, TRUNK_Z + 50), (x, WALL_YD, t.SHELF_STOW_TOP_Z), (x, WALL_YD + 100, t.SHELF_STOW_TOP_Z), (x, WALL_YD + 100, t.TAP_Z)],
                  Q3, "pvc-three-quarter", t.C_PIPE_FRESH)
    out = trunk.parts() + riser.parts() + bought.put("valve-v050fp-supply", "bv-04", "BV-04 (chem tap isolation)", (x, WALL_YD, BV04_Z), z=UP, y=OUT, swing=swing)
    for z in TAP_CLAMP_ZS if clamps else ():
        out += clamp(f"tap-clamp-{z}", "Wall-standoff riser P-clip", Q3, (x, WALL_YD, z), (x, 0, z), (1, 0, 0))
    return out


BV05 = (t.BV05_X, WALL_YD, t.BV05_Z)
SPRAY_TOP_Z = 1000                                           # the riser's top elbow, where the coiled spray hose starts
PIPE_IN = 33                                                 # a pipe's end from the selector's center, threaded into its port
BAND, BAND_PITCH = 60, 120                                   # brown bands on a line that carries either water


def bands(line):
    """The brown bands on a blue line that carries either water, along each straight between its corners."""
    P, keep, name = [], 1.25 * line.od, line.name + " stripe"
    for a, b in zip(line.pts, line.pts[1:]):
        d, end = unit(sub(b, a)), dot(sub(b, a), unit(sub(b, a))) - keep
        P += [K.rod(go(a, d, keep + n * BAND_PITCH), d, line.od / 2 + 0.6, BAND) for n in range(int((end - BAND - keep) // BAND_PITCH) + 1) if end - BAND >= keep]
    return [Part(f"{line.key}-stripe-{n}", name, body, None, line.reg, t.C_PIPE_RECYCLE, make="bought", plain=True) for n, body in enumerate(P, 1)]


def spray():
    """The spray line: the Blue trunk's branch up to the selector 3W-BV-05, the recycled water from ACC-02 into its side port, and the riser through BV-06 to the
    coiled hose."""
    (x, y, z), lane = BV05, t.PWP_FILTER_YD
    port, run = PIPE_IN, x + PIPE_IN + 138                   # the drop to the side port clears BV-06's lever
    half = dict(od=HALF, reg="pvc-half", fitting="elbow-half")
    acc = (t.PWP_ACC2_X - t.ACC_D / 2 - bought.ACC_PORT_L, lane, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z)
    fresh = Route("bv05-fresh", "BV-05 fresh supply (trunk -> selector)", [(x, y, TRUNK_Z), (x, y, z - port)], color=t.C_PIPE_FRESH, bend=t.PVC40_EL90_G["1/2"], **half)
    used = Route("bv05-used", "ACC-02 -> BV-05 (recycled spray)", [acc, (run, *acc[1:]), (run, lane, z), (run, y, z), (x + port, y, z)], color=t.C_PIPE_RECYCLE, bend=t.PVC40_EL90_G["1/2"], **half)
    up = Route("bv06-riser", "BV-05 -> BV-06 (up the pinhole wall)", [(x, y, z + port), (x, y, SPRAY_TOP_Z), (x, y + 2 * HALF, SPRAY_TOP_Z)], color=t.C_PIPE_FRESH, **half)
    return (bought.put("tee-half", None, "BV-05 trunk tee", (x, y, TRUNK_Z), x=UP, z=(1, 0, 0)) + fresh.parts() + used.parts() + up.parts() + bands(up) + bought.put("valve-3way-half", "bv-05", "3W-BV-05 (Blue/Brown selector)", BV05, x=(1, 0, 0), y=OUT)
            + bought.put("valve-v050fp-supply", "bv-06", "BV-06 (spray on/off)", (x, y, t.BV06_Z), z=UP, y=OUT))
