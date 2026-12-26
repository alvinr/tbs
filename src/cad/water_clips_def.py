# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_clips_def.py — the cushioned clips that hold the water lines, each on its plywood block or nylon washers. The side boards' clips
are read from the one list their sheets also use (support_board_specs); the rest are placed here.

Not here: the clips that decision 80 turns round, and those on the lines water_lines_def leaves out.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import borrow                                               # noqa: F401  (first: the two modules below hold where the lines run)
import generate_corridor_water_panel as cp
import generate_pinhole_water_panel as pw

import bought
import tbs_constants as t
from route import clamp

PLY = t.EQPANEL_T
TURNED = ("Riser P-clip (far)", "Station riser P-clip (draw IBC-1)", "Station riser P-clip (X1 drop)")          # decision 80 changes all of these

# The filter board's clips: (X, Z, the line's Yd)
WALL, LANE, ROW = pw.SKID_CLIP_YD, t.PWP_FILTER_YD, pw.SROW_YD
CLIMB = cp.pump_in(t.PWP_FILTER_X1, ROW, t.PWP_SROW_Z0, "x", face=1)[0] - 40                                    # the sump line's way up to P-04
OUT2 = t.PWP_ACC2_X - cp.ACC_R - 30                                                                             # ACC-02's outlet
SKID_RISERS = [(2830, 1520, LANE), (2830, 1820, LANE), (2830, 2120, LANE), (CLIMB, 340, WALL), (CLIMB, 600, WALL), (CLIMB, 1080, WALL),
               (t.PWP_SV01_X - pw.SV01_DROP_DX, 1780, WALL), (t.PWP_SV01_X - pw.SV01_DROP_DX, 2160, WALL), (t.PWP_FILTER_X3, max(pw.skid_block_clips()), ROW)]
SKID_RUNS = [*((x, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z, LANE) for x in (OUT2 - 95, 2500, 2800, 3100, 3370)), *((x, 1450, ROW) for x in (3050, 3350, 3650, 3900)),
             (3000, t.PWP_FILTER_TOP_Z - 39, LANE), (3560, t.PWP_SROW_Z0 + 162, ROW), (3820, t.PWP_SROW_Z0 + 162, ROW), *((x, t.SUMP_SUCTION_WALL_RUN_Z, WALL) for x in (2830, 2980))]


def on_wall(name, x, z, face, yd, riser, tab=1):
    """A clip on a face that looks along Yd; its tab points along X on a riser and along Z on a run."""
    return clamp(None, name, t.PUMP_PIPE_OD, (x, yd, z), (x, face, z), (tab, 0, 0) if riser else (0, 0, tab))


def boards():
    """The clips on the four side boards."""
    P = []
    for b in cp.support_board_specs():
        for c in b["clips"] + b["extra_clips"] + b["run_clips"]:
            tab = c["kw"].get("tab", 1)
            beside = c["line"] == "fill IBC-1" and tab > 0 or c["line"] == "draw IBC-2" and c["z"] > cp.STN_VALVE_ZS["draw IBC-2"]
            if c["name"] not in TURNED and not beside:
                P += on_wall(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], tab)
    return P


def spines():
    """The clips on the boards behind the rear panel, on the board in the corridor's mouth, and on the rear panel itself."""
    P, far, low = [], cp.SPINE_FACE_NEAR + PLY, cp.LOW_SPINE_YD0 + PLY
    for z in (t.EXT_DRAIN_3_H, t.EXT_DRAIN_4_H):
        for x in (5250, 5450, 5650, 5730):
            P += on_wall("Spine far-side P-clip", x, z, far, cp.COL_R, False)
    for x, a, b in ((cp.IBC4_DRAW_X, cp.STACK_IN_Z, cp.LOW_SPINE_Z[1]), (cp.MERGE4[0], cp.LOW_SPINE_Z[0], cp.WASTE_ENTRY_Z)):
        for f in (0.25, 0.75):
            P += on_wall("Spine riser P-clip", x, int(a + (b - a) * f), low, cp.IBC4_DRAW_YD, True)
    for x, z in (*((x, cp.X1_TEE_Z) for x in cp.X1_SPINE_CLIP_XS), (cp.X1_TAB_CLIP_X, cp.X1_CROSS_Z)):
        P += on_wall("X1 spine P-clip", x, z, far, cp.X1_TEE_Y, False, -1)
    for z in cp.X1_RISE_CLIP_ZS:
        P += on_wall("X1 riser spine P-clip", cp.X1_RISE_X, z, far, cp.X1_TEE_Y, True)
    for x, z, tab in cp.MOUTH_CLIPS:
        P += on_wall("Mouth spine P-clip", x, z, cp.MOUTH_SPINE_YD0, cp.GAP_CORR_Y, False, tab)
    for z in (cp.BV01_Z - cp.VALVE_CLIP_OFF_H, cp.BV01_Z + cp.VALVE_CLIP_OFF_H):
        P += on_wall("Riser P-clip (near)", cp.STN_DRAW_TEE_X, z, cp.YD_NEAR + PLY, cp.VALVE_STANDOFF_YD, True)
    yd = cp.YD_NEAR + cp.S + 21
    return P + clamp(None, "Blue trunk rear-panel P-clip", t.PUMP_PIPE_OD, (cp.PXC, yd, cp.MOUTH_BLUE_Z), (cp.FACE_X, yd, cp.MOUTH_BLUE_Z), (0, 0, 1))


def skid():
    """The clips on the filter board, and the one on the bare wall beside it."""
    P = on_wall("Wall-standoff pipe P-clip", 2520, t.SUMP_SUCTION_WALL_RUN_Z, 0, WALL, False)
    for x, z, yd in SKID_RISERS:
        P += on_wall("Skid riser P-clip", x, z, PLY, yd, True)
    for x, z, yd in SKID_RUNS:
        P += on_wall("Skid pipe P-clip", x, z, PLY, yd, False)
    return P


def build():
    return boards() + spines() + skid()


def swap(parts):
    out, n = bought.stand_in(parts, build(), "water_clips_def", some=True)
    return out, n, n
