# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_clips_def.py — the cushioned clips that hold the water lines, each on its plywood block or nylon washers. The side boards' clips
are read from the one list their sheets also use (support_board_specs); the rest are placed here.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import re

import corridor_at as cp
import skid_at as pw

import bought
import kernel as K
import tbs_constants as t
import water_routes
from part import PLY as WOOD, ST, Joint, Part, move, pilot
from part import build as build_joints
from route import clamp

PLY = t.EQPANEL_T
CLIP_R = (t.PUMP_PIPE_OD + t.LC_3225T27["H"] - t.LC_3225T27["ID"]) / 2                                            # outside of a closed clip

# The filter board's clips: (X, Z, the line's Yd)
WALL, LANE, ROW = pw.SKID_CLIP_YD, t.PWP_FILTER_YD, pw.SROW_YD
CLIMB = cp.pump_in(t.PWP_FILTER_X1, ROW, t.PWP_SROW_Z0, "x", face=1)[0] - 40                                    # the sump line's way up to P-04
OUT2 = t.PWP_ACC2_X - cp.ACC_R - 30                                                                             # ACC-02's outlet
SKID_RISERS = [(2830, 1520, ROW), (2830, 1820, ROW), (2830, 2120, ROW), (CLIMB, 340, WALL), (CLIMB, 600, WALL), (CLIMB, 940, WALL), *((t.PWP_FILTER_X3, z, ROW) for z in pw.skid_block_clips())]
SKID_RUNS = [*((x, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z, LANE) for x in (OUT2 - 95, 2800, 3100, 3370)), *((x, 1450, ROW) for x in (3050, 3350, 3650, 3900)),
             (2905, t.PWP_FILTER_TOP_Z - 39, ROW), (3820, t.PWP_SROW_Z0 + 162, ROW), *((x, t.SUMP_SUCTION_WALL_RUN_Z, WALL) for x in (2830, 2980))]


def on_stud(layer, x, y, z):
    """The welded stud and nut that hold a block's first layer to the container wall at (x, z); cuts the layer's hole and pocket."""
    rod = lambda y0, d, length: K.rod((x, y + y0, z), (0, 1, 0), d / 2, length)
    layer.solid = K.cut(layer.solid, rod(-1, t.CLIP_STUD_HOLE_D, t.CLIP_STUD_SEAT + 2), rod(t.CLIP_STUD_SEAT, t.CLIP_STUD_POCKET_D, PLY - t.CLIP_STUD_SEAT))
    line = re.split(" P-clip| snap clip", layer.name)[0]
    bought_part = lambda what, solid, reg: Part(f"{line} {what}", f"{line} {what}", solid, "steel", reg, ST, make="bought", plain=True)
    return [bought_part("block CD weld stud M5", rod(0, t.CD_STUD_M5_D, t.CD_STUD_M5_L), "cd-weld-stud-m5"),
            bought_part("block flange nut M5", rod(t.CLIP_STUD_SEAT, t.CD_NUT_M5_FLANGE_D, t.CD_NUT_M5_H), "cd-stud-nut-m5")]


def fixed(out, at, n, strip=None):
    """The parts of one clip, its block with the hole of what holds it (cp.block_fixing), `at` = the point of the face behind the pipe.
    `strip` = a first layer that reaches sideways to a flat of the container wall (t.wall_clip_strip)."""
    b = next((p for p in out if "shim block" in p.name), None)
    if strip:
        name, z0 = b.name.replace("shim block (ply offcut)", "back layer (18mm ply)"), K.bounds(b.solid)[0][2]
        b.solid = K.cut(b.solid, K.box(strip[0], -1, z0 - 1, strip[1] - strip[0], PLY + 1, 50))
        layer = Part(name, name, K.box(strip[0], 0, z0, strip[1] - strip[0], PLY, 40), "plywood", "", WOOD)
        layer.blank = layer.solid
        return out + [layer] + [p for x in strip[2] for p in on_stud(layer, x, 0, at[2])]
    how = b and cp.block_fixing(at, n, sum(abs(q) * (hi - lo) for q, lo, hi in zip(n, *K.bounds(b.solid))))
    if not how:
        return out
    b.blank = b.solid
    if how == "stud":
        return out + on_stud(b, *at)
    b.solid, b.held = K.cut(b.solid, pilot(how[0], move(at, n, -PLY), n, PLY)), (at, n, *how)
    return out


def screws(*names):
    """What waterpanel_def drives through its boards: (point, way in, catalog number, length) of the clips so named."""
    return [p.held for p in build() if p.held and p.name.startswith(names)]


def on_wall(name, x, z, face, yd, riser, tab=1, block=None, foot=40.0, strip=None):
    """A clip on a face that looks along Yd; its tab points along X on a riser and along Z on a run. `block` = (x0, x1, z0, z1) of a
    block it shares with the next clip, or False on that next clip."""
    out = clamp(None, name, t.PUMP_PIPE_OD, (x, yd, z), (x, face, z), (tab, 0, 0) if riser else (0, 0, tab), foot, block is None)
    mount = yd - (1 if yd > face else -1) * CLIP_R
    if block and abs(mount - face) > 2 * t.WASHER_90295A218["T_MAX"]:
        (x0, x1, z0, z1), under = block, name + " shim block (ply offcut)"
        out.append(Part(under, under, K.box(x0, min(face, mount), z0, x1 - x0, abs(mount - face), z1 - z0), "plywood", "", WOOD))
        x = (x0 + x1) / 2
    return fixed(out, (x, face, z), (0, 1 if yd > face else -1, 0), strip)


def boards():
    """The clips on the four side boards."""
    P = []
    for b in cp.support_board_specs():
        for c in b["clips"] + b["extra_clips"] + b["run_clips"] + b["valve_clips"]:
            P += on_wall(c["name"], c["x"], c["z"], c["face"], c["pipe"], c["vertical"], c["kw"].get("tab", 1), c["kw"].get("block"))
    return P


def spines():
    """The clips on the boards behind the rear panel, on the board in the corridor's mouth, and on the rear panel itself."""
    P, far, low = [], cp.SPINE_FACE_NEAR + PLY, cp.LOW_SPINE_YD0 + PLY
    for z in (t.EXT_DRAIN_3_H, t.EXT_DRAIN_4_H):
        for x in (5275, 5450, 5625, 5698):
            P += on_wall("Spine far-side P-clip", x, z, far, cp.COL_R, False)
    for x, a, b in ((cp.IBC4_DRAW_X, cp.IBC4_HOSE_Z, cp.LOW_SPINE_Z[1]), (cp.MERGE4[0], cp.LOW_SPINE_Z[0], cp.WASTE_TOP_Z)):
        for f in (0.25, 0.75):
            P += on_wall("Spine riser P-clip", x, int(a + (b - a) * f), low, cp.IBC4_DRAW_YD, True)
    for x, z in ((x, cp.X1_TEE_Z) for x in cp.X1_SPINE_CLIP_XS):
        P += on_wall("X1 spine P-clip", x, z, far, cp.X1_TEE_Y, False, -1)
    for z in cp.X1_RISE_CLIP_ZS:
        P += on_wall("X1 riser spine P-clip", cp.X1_RISE_X, z, far, cp.X1_TEE_Y, True)
    for x, z, tab in cp.MOUTH_CLIPS:
        P += on_wall("Mouth spine P-clip", x, z, cp.MOUTH_SPINE_YD0, cp.GAP_CORR_Y, False, tab)
    for x in cp.MOUTH_WASTE_CLIP_XS:
        P += on_wall("Mouth spine P-clip (DV-02 waste)", x, cp.WASTE_PANEL_Z, cp.MOUTH_SPINE_YD0 + PLY, t.RWK_RIBBON_TURN_YDS[2], False)
    return P


def skid():
    """The clips on the filter board."""
    P = []
    for x, z, yd in SKID_RISERS:
        P += on_wall("Skid riser P-clip", x, z, PLY, yd, True)
    for x, z, yd in SKID_RUNS:
        P += on_wall("Skid pipe P-clip", x, z, PLY, yd, False)
    return P


def drops():
    """The clips on the corridor's own lines where they come down the filter board, two of them side by side on shared blocks, and on their runs above."""
    lane0, _, waste, filtered = cp.RIBBON_LANE_X
    P, name, yd, out = [], "Skid riser P-clip", pw.DROP_YD, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z
    for z in (300, 550):
        P += on_wall(name, filtered, z, PLY, yd, True, -1, cp.pair_block(filtered, waste, z, z)) + on_wall(name, waste, z, PLY, yd, True, 1, False)
    P += on_wall(name, filtered, 800, PLY, yd, True, -1)
    for z in (300, 550, 800):
        P += on_wall(name, lane0, z, PLY, yd, True, -1, foot=pw.EDGE_CLIP_FOOT)
    for x, z, line in ((4150, out, LANE), (4300, out, LANE), (4150, 1050, WALL), (4350, 1050, WALL)):
        P += on_wall("Skid pipe P-clip", x, z, PLY, line, False)
    return P


def snap_ledge(name="Wall-standoff pipe snap clip", x=t.CONTAINER_FLAT_X, z=t.SUMP_SUCTION_WALL_RUN_Z, yd=WALL):
    """The snap clip on the wall, open side up: a back layer on the wall's stud, a ledge glued and screwed to it from behind, the clip's foot on top. → parts, joints"""
    c, w = t.SNAP_CLIP, t.SNAP_LEDGE_W
    top, back, ledge = z - c["B"], name + " back layer (18mm ply)", name + " ledge (18mm ply)"
    P = [Part(back, back, K.box(x - w / 2, 0, top - PLY, w, PLY, z + w / 2 - top + PLY), "plywood", "", WOOD),
         Part(ledge, ledge, K.box(x - w / 2, PLY, top - PLY, w, t.SNAP_LEDGE_YD - PLY, PLY), "plywood", "", WOOD),
         *bought.put("snap-clip-half", None, name, (x, yd, z), x=(0, 1, 0), y=(0, 0, 1), z=(1, 0, 0))]
    J = [Joint(f"{name} ledge screw", "90031A205", "wood-screw-8x2", (x + s * t.SNAP_LEDGE_SCREW, 0, top - PLY / 2), (0, 1, 0), [back], PLY, ledge, hole=t.WS8_D + 0.3) for s in (-1, 1)]
    J.append(Joint(f"{name} screw", "90190A313", "pclip-screws", (x, yd, top + c["F"]), (0, 0, -1), [], c["F"], ledge))
    P, J = build_joints(P, J)
    return P + on_stud(P[0], x, 0, z), J


def snap_on_ledge():
    P, J = snap_ledge()
    return P + [Part(f"{j.name} {i}", j.name, j.solid, "steel", j.reg, ST, make="bought", plain=True) for i, j in enumerate(J, 1)]


def bare_wall():
    """The clips on the container's own wall: the sump line beside the filter board, the Blue trunk, TAP-01 and the spray riser."""
    lane, P = water_routes.WALL_YD, snap_on_ledge()
    P += on_wall("Wall-standoff riser P-clip", pw.BV05_DROP_X, pw.ACC2_DROP_CLIP_Z, 0, LANE, True)
    for x in pw.TRUNK_CLIP_XS:
        P += on_wall("Wall-standoff pipe P-clip", x, round(water_routes.TRUNK_Z), 0, lane, False)
    for z in (*t.BV05_CLIP_ZS, t.BV06_Z - cp.VALVE_CLIP_OFF_H):
        P += on_wall("Wall-standoff riser P-clip", t.BV05_X, z, 0, lane, True, strip=t.wall_clip_strip(t.BV05_X, z))
    for z in t.TAP_CLIP_ZS:
        P += fixed(clamp(None, "Wall-standoff riser P-clip", t.TAP_PIPE_OD, (t.TAP_X, lane, z), (t.TAP_X, 0, z), (1, 0, 0)), (t.TAP_X, 0, z), (0, 1, 0), t.wall_clip_strip(t.TAP_X, z))
    return P


def build():
    return boards() + spines() + skid() + drops() + bare_wall()
