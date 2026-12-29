# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_lines_def.py — the water lines of the corridor, the totes and the filter board: fill, draw, pump, filter, recycle and drain lines, each with
every connector it is made of, and water_routes' lines along the pinhole wall. The long runs are pipe; a hose joins them to every pump, tank,
filter, tap and tote cap (hose_def).

The four that cross the walkway arm side by side step over it on 45° elbows, a street elbow in a plain one.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import math

import corridor_at as cp
import skid_at as pw

import bought
import kernel as K
import tbs_constants as t
import water_routes
from clip_rule import PIPE_LEAN
from hose_def import UP, beside, hose, on_cap, on_thread, swivel, swivel_in, threaded
from part import Part
from route import Route, coil, go, sub, unit

BLUE, BROWN, WASTE, GREY = t.C_PIPE_FRESH, t.C_PIPE_RECYCLE, t.C_PIPE_WASTE, bought.FITTING
HALF, ONE = t.PUMP_PIPE_OD, t.PVC40_OD["1"]
PX = t.CPANEL_PUMP_CX
HIGH, LOW = t.IBC_Z0_TOP, t.IBC_Z0_BOT
V, CV = t.BV_SMC250["L"] / 2, t.CV_SMC685["L"] / 2                             # a shut-off's and a one-way valve's center to its face
RIGHT, LEFT, FAR, NEAR, DOWN = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)

GAUGE_TEE = ("Pressure gauge tee", (2830, pw.SROW_YD, t.PWP_GAUGE_Z), FAR, UP)      # name, where its bores cross, toward the branch, along the run


def real_elbow(line_name, n, kind, c, back, on, plug, color, tag):
    """One elbow at the maker's size: a hub and a tapered socket on each arm; a street elbow's plug is cut shorter, as fitted."""
    size, what = cp.FITTING[kind]
    square = lambda d: unit([0 if abs(q) < math.sin(PIPE_LEAN) else q for q in d])           # noqa: E731 — the pipe leans in its socket, the elbow does not
    back, on, plug = (d and square(d) for d in (back, on, plug))
    r, bore, (s0, s1) = size["M"] / 2, t.PVC40_BORE_HALF / 2, (q / 2 for q in t.PVC40_SOCKET_HALF)
    at, c = c, (0, 0, 0)                                      # made at the origin and moved: far from it some of the joins fail
    body, cuts = [K.ball(c, r)], [K.ball(c, bore)]
    for d in (back, on):
        if d == plug:
            reach = size["H"] - t.PVC45_PLUG_CUT
            body += [K.rod(c, d, r, size["J"]), K.rod(c, d, HALF / 2, reach)]
        else:
            reach, j = (size["H1"], size["J1"]) if plug else (size["H"], size["J"])
            body.append(K.rod(c, d, r, reach))
            cuts.append(K.cone(go(c, d, j), d, s1, s0, reach - j + 0.01))
        cuts.append(K.rod(c, d, bore, reach + 1))
    reg = {"45": "elbow-45-half", "street": "street-elbow-45-half", "90": "elbow-half"}[kind]
    return Part(f"{line_name} fitting {n}", f"{line_name} {what}", K.shift(K.cut(K.join(*body), *cuts), at), None, reg, color, make="bought", plain=True, tag=tag)


def line(name, pts, color, a="", b="", od=HALF, reg="pvc-half", at=None, stub=None):
    """One line of pipe, whole. Its ends `a` and `b`: "male" = the adapter in a port whose face the line starts or stops at, "fem" = an adapter whose
    end stands there, for a hose barb or on a valve's thread, "tee" = the middle of a tee, "gauge" = of the gauge's tee. With `at` = a point of it, also its two parts, which
    are built in different phases; `stub` = the name of the second."""
    pts, hub, out = [tuple(map(float, p)) for p in pts], [0, 0], []
    for k, (end, near) in enumerate(((0, 1), (-1, -2))):
        kind, q = (a, b)[k], pts[end]
        d = unit(sub(pts[near], q))
        if kind == "tee":
            hub[k] = t.TEE40_HALF["HALF"]
        elif kind == "gauge":
            hub[k] = t.GAUGE_TEE["HALF"]
        elif kind:
            size, reg_, word = (t.MA_4880K61, "pvc-adapter-half", "male") if kind == "male" else (t.FA_4880K81, "pvc-female-adapter-half", "female")
            q = q if kind == "male" else go(q, d, size["THR_ENG"])
            out += bought.put(reg_, None, f"{name} {word} adapter", q, z=d, x=beside(d))
            pts[end], hub[k] = go(q, d, size["L"] - size["THR_ENG"] - size["SOCK_DEPTH"]), size["SOCK_DEPTH"]

    def make(n, p, hub, tag=""):
        out, runs = [], 0
        split = cp.fitted(p) if od == HALF else [("run", p)]
        over = lambda q: 0 if q is None else (cp.FITTING[q[0]][0].get("H1", 0) or cp.FITTING[q[0]][0]["H"]) - (cp.FITTING[q[0]][0].get("J1") or cp.FITTING[q[0]][0]["J"])
        for i, q in enumerate(split):
            runs += q[0] == "run"
            if q[0] == "run":
                ends = (over(split[i - 1]) if i else hub[0], over(split[i + 1]) if i + 1 < len(split) else hub[1])
                out += Route(n + (f" run {runs}" if runs > 1 else ""), n, q[1], od, reg, color, tag=tag, hub=ends).parts()
            else:
                out.append(real_elbow(n, len(out), *q, color, tag))
        return out
    out += make(name, pts, hub, "whole" if at else "")
    if at:
        k = next(i for i in range(len(pts) - 1) if abs(math.dist(pts[i], at) + math.dist(at, pts[i + 1]) - math.dist(pts[i], pts[i + 1])) < 1e-6)
        out += make(name, [*pts[:k + 1], at], (hub[0], 0), "half") + make(stub, [at, *pts[k + 1:]], (0, hub[1]), "half")
    return out


def pump(slot, side):
    """The end of a pump's port thread, and the way it points."""
    return (PX, (cp.PIY, cp.POY)[side], cp._piz(slot)), (NEAR, FAR)[side]


def cap(label, yd, z0, outer, way):
    """A tote cap's elbow and barb, turned to look along `way`."""
    x, y, z = cp.cap_ports(yd, z0)[outer]
    return on_cap(label, (x, y, z + cp.CAP_BUSH_H), unit(way))


def dip_tube(tote, cap, z0, color):
    """The tube that hangs in a tote from the adapter under its draw cap."""
    return line(f"{tote} dip tube (in the tote)", [(*cap[:2], z0 + cp.DIP_TOP_DZ), (*cap[:2], z0 + cp.DIP_FOOT_DZ)], color)


def riser(name, valve, x, z, top):
    """A pipe of the Blue station up from its valve, and the barb on its end."""
    y = cp.STN_DRAW_YD
    return line(name, [(x, y, z + V), (x, y, top)], BLUE, "male", "fem"), threaded(f"{valve} riser", (x, y, top), UP)


def upper_totes():
    """X1 through its one-way valve and over the rear panel to the valve station; a hose from there into each upper tote, and one back out of each to the draw tee."""
    y, z, xt, out = cp.STN_FILL_YD, cp.STN_TEE_Z, cp.STN_X["fill IBC-2"], []
    x, ty, tz, cv = cp.X1_RISE_X, cp.X1_TEE_Y, cp.X1_TEE_Z, cp.X1_CV_X
    out += line("X1 fill -> CV-1", [(cp.XPORT_BUSH_X, ty, tz), (cv + CV, ty, tz)], BLUE, "male", "male")
    out += line("X1 fill: CV-1 -> riser", [(cv - CV, ty, tz), (x, ty, tz), (x, ty, cp.X1_RISE_TOP_Z)], BLUE, "male", "fem")
    xd, top = cp.STN_X["X1 drop"], cp.STN_TOP_Z["X1 drop"]
    out += hose("X1 fill hose (riser -> valve station)", threaded("X1 riser", (x, ty, cp.X1_RISE_TOP_Z), UP), threaded("X1 drop", (xd, y, top), UP),
                [((5148, ty, cp.X1_CROSS_Z), LEFT), ((4988, 1278, cp.X1_CROSS_Z), LEFT), ((xd, 1278, 2157), DOWN)])
    out += line("X1 drop -> fill tee", [(xd, y, top), (xd, y, z), (xt, y, z)], BLUE, "fem", "tee")
    for tote, valve, yd, outer in (("IBC-1", "BV-16", t.BLUE_IBC_Y, 0), ("IBC-2", "BV-17", t.IBC_FAR_Y, 1)):
        lane = f"fill {tote}"
        rx, vz = cp.STN_X[lane], cp.STN_VALVE_ZS[lane]
        out += line(f"Fill tee -> {valve}", [(xt, y, z), *([(rx, y, z)] if rx != xt else []), (rx, y, vz - V)], BLUE, "tee", "male")
        pipe, barb = riser(f"{valve} -> {tote} fill hose", valve, rx, vz, cp.STN_TOP_Z[lane])
        out += pipe + hose(f"{tote} fill hose ({valve} -> top cap)", cap(f"{tote} fill hose cap", yd, HIGH, outer, SLANT[tote]), barb, over_cage(tote, rx))
    x, z = cp.STN_DRAW_TEE_X, cp.STN_DRAW_TEE_Z
    for tote, valve, yd, outer in (("IBC-1", "BV-12", t.BLUE_IBC_Y, 1), ("IBC-2", "BV-13", t.IBC_FAR_Y, 0)):
        lane = f"draw {tote}"
        rx, vz = cp.STN_X[lane], cp.STN_VALVE_ZS[lane]
        out += dip_tube(tote, cp.cap_ports(yd, HIGH)[outer], HIGH, BLUE)
        pipe, barb = riser(f"{tote} draw hose -> {valve}", valve, rx, vz, cp.STN_TOP_Z[lane])
        out += pipe + hose(f"{tote} draw hose (top cap -> {valve})", cap(f"{tote} draw hose cap", yd, HIGH, outer, SLANT[tote]), barb, over_cage(tote, rx))
        out += line(f"{valve} -> draw tee", [(rx, y, vz - V), (rx, y, z), (x, y, z)], BLUE, "male", "tee")
    return out


SLANT = {"IBC-1": (-1, 0.4, 0), "IBC-2": (-1, -0.4, 0)}                       # the way an upper tote's cap elbows look: at the corridor, past each other


def over_cage(tote, x):
    """The points of an upper tote's hose: level over its cage rail and under the frame's, then up or down onto its riser."""
    z = cp.CAGE_HOSE_Z
    return [((x, 1000, z), FAR), ((x, 1105, z), FAR)] if tote == "IBC-1" else [((x, 1362, z), NEAR), ((x, 1262, z), NEAR), ((x, 1212, 2240), DOWN)]


def supply():
    """The draw tee to P-01, P-01 to ACC-01, and the blue trunk to where it drops under the deck."""
    x, y, z, off, step, vz = cp.STN_DRAW_TEE_X, cp.STN_DRAW_YD, cp.STN_DRAW_TEE_Z, cp.VALVE_STANDOFF_YD, cp.BV01_STEP_Z, cp.BV01_Z
    out = line("Draw tee -> BV-01", [(x, y, z), (x, y, step), (x, off, step), (x, off, vz + V)], BLUE, "tee", "male")
    out += hose("P-01 suction hose (BV-01 -> pump)", threaded("BV-01", (x, off, vz - V), DOWN), swivel("P-01 suction hose", *pump("P-01", 0), LEFT))
    a, b = cp.acc_in(), cp.acc_out()
    out += hose("P-01 discharge hose (pump -> ACC-01)", swivel("P-01 discharge hose", *pump("P-01", 1), DOWN), swivel("ACC-01 inlet", a, FAR, UP))
    start, hx, gap = (cp.BLUE_HOSE_X, cp.GAP_CORR_Y, cp.MOUTH_BLUE_Z), cp.BLUE_TRUNK_HANDOFF_X, cp.GAP_CORR_Y
    out += hose("ACC-01 outlet hose (tank -> blue trunk)", swivel("ACC-01 outlet", b, NEAR, DOWN), threaded("Blue supply trunk", start, RIGHT))
    return out + line("Blue supply trunk -> spray bar / TAP-01 (off-panel)", [start, (hx, gap, cp.MOUTH_BLUE_Z), (hx, gap, cp.BLUE_TRUNK_HANDOFF_Z)], BLUE, "fem")


def brown():
    """IBC-3's draw to P-02 and P-05, and P-05 to its port in the end wall."""
    top, (tx, ty, tz), dx, lx, z = cp.cap_ports(t.BROWN_IBC_Y, LOW)[1], cp.IBC3_TEE, cp.IBC3_DRAW_X, cp.IBC3_LOW_X, cp.LOW_HOSE_Z + 1
    v14, v3, v2 = cp.BV14_Z, cp.BV03_Z, cp.BV02_Z
    out = dip_tube("IBC-3", top, LOW, BROWN)
    out += hose("IBC-3 draw hose (top cap -> BV-14)", cap("IBC-3 draw hose cap", t.BROWN_IBC_Y, LOW, 1, (-1, 0.4, 0)), threaded("BV-14", (dx, ty, v14 + V), UP),
                [((4960, 720, z), unit((-1, 0.9, 0))), ((dx, 985, z), FAR)])
    out += line("IBC-3 draw: BV-14 -> tee", [(dx, ty, v14 - V), *cp.IBC3_STEP, (lx, ty, tz), (tx, ty, tz)], BROWN, "male", "tee")
    out += line("IBC-3 tee -> BV-03", [(tx, ty, tz), (tx, ty, v3 - V)], BROWN, "tee", "male")
    out += hose("P-02 suction hose (BV-03 -> pump)", threaded("BV-03", (tx, ty, v3 + V), UP), swivel("P-02 suction hose", *pump("P-04", 0), LEFT), [((4877, 1083, 997), UP)])      # past the block behind BV-01
    fx, low, bx, foot, vx = cp.P05_LIFT_X, cp.P05_CROSS_Z, cp.SB_NEAR_RISERS_X[1], cp.BV02_FOOT_Z, cp.BV_FWD_X
    out += line("Brown tap -> BV-02", [(tx, ty, tz), (fx, ty, tz), (fx, ty, low), (bx, ty, low), (bx, ty, foot), (vx, ty, foot), (vx, ty, v2 - V)], BROWN, "tee", "male")
    out += hose("P-05 suction hose (BV-02 -> pump)", threaded("BV-02", (vx, ty, v2 + V), UP), swivel("P-05 suction hose", *pump("P-05", 0), LEFT))
    x3 = (cp.PORT_HOSE_X, cp.COL_R, t.EXT_DRAIN_3_H)
    out += hose("P-05 discharge hose (pump -> X3 pipe)", swivel("P-05 discharge hose", *pump("P-05", 1), RIGHT), threaded("X3 pipe", x3, LEFT))
    return out + line("P-05 -> X3 end-wall port", [x3, (cp.XPORT_BUSH_X, *x3[1:])], BROWN, "fem", "male")


def waste():
    """The merge into IBC-4, its draw to P-03, and P-03 to its port in the end wall."""
    m, z, top = cp.MERGE4, cp.LOW_HOSE_Z, cp.WASTE_TOP_Z
    out = line("Waste merge -> IBC-4 fill hose", [m, (*m[:2], top)], WASTE, "tee", "fem")
    out += hose("IBC-4 fill hose (waste riser -> top cap)", cap("IBC-4 fill hose cap", t.WASTE_IBC_Y, LOW, 0, (0.5, -1, 0)), threaded("Waste riser", (*m[:2], top), UP), [((m[0], 1350, z), NEAR), ((m[0], 1230, z), NEAR)])
    out += dip_tube("IBC-4", cp.cap_ports(t.WASTE_IBC_Y, LOW)[1], LOW, WASTE)
    x, y, foot, wrap, near, v15, vx, v7 = cp.IBC4_DRAW_X, cp.IBC4_DRAW_YD, cp.IBC4_HOSE_Z, cp.X4_WRAP_Z, cp.BV02_YD, cp.BV15_X, cp.BV_FWD_X, cp.BV07_Z
    out += hose("IBC-4 draw hose (top cap -> BV-15)", cap("IBC-4 draw hose cap", t.WASTE_IBC_Y, LOW, 1, (-0.5, -1, 0)), threaded("IBC-4 draw riser", (x, y, foot), DOWN), [((x, 1350, z), NEAR), ((x, 1215, z), NEAR)])
    out += line("IBC-4 draw hose -> BV-15", [(x, y, foot), (x, y, wrap), (cp.P05_WRAP_X, y, wrap), (cp.P05_WRAP_X, near, wrap), (v15 + V, near, wrap)], WASTE, "fem", "male")
    out += line("BV-15 -> BV-07", [(v15 - V, near, wrap), (vx, near, wrap), (vx, near, v7 - V)], WASTE, "male", "male")
    out += hose("P-03 suction hose (BV-07 -> pump)", threaded("BV-07", (vx, near, v7 + V), UP), swivel("P-03 suction hose", *pump("P-03", 0), LEFT))
    x4 = (cp.PORT_HOSE_X, cp.COL_R, t.EXT_DRAIN_4_H)
    out += hose("P-03 discharge hose (pump -> X4 pipe)", swivel("P-03 discharge hose", *pump("P-03", 1), DOWN), threaded("X4 pipe", x4, LEFT), [((PX, 1247, 1728), DOWN), ((cp.SHIRT_X, *x4[1:]), RIGHT)])
    return out + line("P-03 -> X4 end-wall port", [x4, (cp.XPORT_BUSH_X, *x4[1:])], WASTE, "fem", "male")


def filtering():
    """The sump to P-04, SV-02, DV-02 and the three filters, F3 to SV-01, and DV-01's two outlets."""
    row, fy, fz, wall, r = pw.SROW_YD, t.PWP_FILTER_YD, t.PWP_FILTER_TOP_Z - 39, pw.SKID_CLIP_YD, t.BB_OD / 2
    lz, x1, x2, x3, f, tap, port = t.PWP_SROW_Z0 + 162, t.PWP_FILTER_X1, t.PWP_FILTER_X2, t.PWP_FILTER_X3, r + 30, t.SV_3525N13["L"] / 2, t.DV_SMC639["RUN_L"] / 2
    p, q = cp.pump_in(x1, row, t.PWP_SROW_Z0, "x", face=1), cp.pump_out(x1, row, t.PWP_SROW_Z0, "x", face=1)
    sump, head = pw.p04_suction_pts(), t.REDUCER_1_HALF["HEAD"]
    out = line("Tray sump -> P-04 suction", sump, BROWN, "", "fem")
    out += hose("P-04 suction hose (sump line -> pump)", threaded("Sump line", sump[-1], UP), swivel("P-04 suction hose", p, LEFT, DOWN))
    out += hose("P-04 discharge hose (pump -> SV-02)", on_thread("P-04 discharge hose", q, RIGHT), on_thread("SV-02 inlet", (x2 - tap, row, lz), LEFT))
    out += line("SV-02 -> DV-02", [(x2 + tap - t.FA_4880K81["THR_ENG"], row, lz), (x3 - t.DV_SMC639["BR_L"], row, lz)], BROWN, "fem", "male")
    feed = (pw.F1_HOSE_X, row, fz)
    out += line("DV-02 feed -> F1 (recycle)", [(x3, row, lz + port), (x3, row, 1450), (2830, row, 1450), GAUGE_TEE[1]], BROWN, "male", "gauge")
    out += line("DV-02 feed, gauge -> F1 hose", [GAUGE_TEE[1], (2830, row, fz), feed], BROWN, "gauge", "fem")
    out += bought.put("tee-gauge", None, *GAUGE_TEE[:2], x=GAUGE_TEE[2], z=GAUGE_TEE[3])
    out += bought.put("pressure-gauge", None, "Pressure gauge 0-60 PSI", go(GAUGE_TEE[1], FAR, t.GAUGE_TEE["H"]), z=FAR, x=RIGHT)
    out += hose("F1 inlet hose (DV-02 feed -> filter)", threaded("DV-02 feed", feed, RIGHT), threaded("F1 inlet hose", (x1 - f - head, fy, fz), LEFT))
    for a, b, xa, xb in (("F1", "F2", x1, x2), ("F2", "F3", x2, x3)):
        out += line(f"{a} out -> {b} in", [(xa + f, fy, fz), (xb - f, fy, fz)], BROWN, od=ONE, reg="pvc-1in")
    step = x3 + f - HALF
    out += line("Filter F3 out port", [(x3 + r - 6, fy, fz), (step, fy, fz)], GREY, od=ONE, reg="pvc-1in")
    for name, at, way in (("Filter F1 inlet reducer", x1 - f, LEFT), ("Filter F3 outlet reducer", step, RIGHT)):
        out += bought.put("bushing-reducer", None, name, (at, fy, fz), z=way, x=UP)
    sx, sy, sz = t.PWP_SV01_X, pw.SV01_Y, t.PWP_SV01_Z
    out += hose("F3 outlet hose (filter -> SV-01)", threaded("F3 outlet hose", (step + head, fy, fz), RIGHT), on_thread("SV-01 inlet", (sx - tap, sy, sz), LEFT),
                [((4200, 140, 2213), DOWN), ((4104, 85, 1950), DOWN), ((4104, 122, 1680), DOWN)])
    lane = cp.RIBBON_LANE_X[3]
    out += hose("SV-01 outlet hose (tap -> filtered line)", on_thread("SV-01 outlet", (sx + tap, sy, sz), RIGHT), threaded("Filtered line", (lane, pw.DROP_YD, pw.SV01_HOSE_Z), UP), [((lane, 112, 1532), DOWN), ((lane, 83, 1080), DOWN)])
    m, x, y, z, cv = cp.MERGE4, pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ, cp.MERGE4[0] - cp.MERGE_CV_DX
    elbow, mouth = swivel_in("DV-01 recycle", (x + port, y, z), RIGHT, UP)
    top = (mouth[0], y, cp.DV01_TOP_Z)
    out += elbow + line("DV-01 recycle -> IBC-3 hose", [mouth, top], BROWN, "male", "fem")
    low = cp.LOW_HOSE_Z + 3
    out += hose("IBC-3 recycle hose (DV-01 -> top cap)", cap("IBC-3 recycle hose cap", t.BROWN_IBC_Y, LOW, 0, (-1, 0.25, 0)), threaded("DV-01 recycle riser", top, UP),
                [((4870, 850, 1143), unit((-1, 0.8, 0))), ((4748, 1000, low), FAR), ((4748, 1110, low), FAR)])
    elbow, mouth = swivel_in("DV-01 waste", (x - port, y, z), LEFT, NEAR)
    out += elbow + line("DV-01 -> IBC-4 merge", [mouth, (mouth[0], cp.DV01_WASTE_YD, z), (cv - CV, m[1], z)], WASTE, "male", "male")
    return out + line("CV-2 -> IBC-4 merge", [(cv + CV, m[1], z), m], WASTE, "male", "tee")


def under_deck():
    """The four lines side by side under the right walkway, up and over its arm, and the bars they rest on: the blue trunk to the pinhole wall,
    P-02 to ACC-02, SV-01 to DV-01 and DV-02 to IBC-4."""
    flat, drop, near, row, wall = cp.RIBBON_Z, pw.DROP_YD, t.TRUNK_WALL_YD, pw.SROW_YD, pw.SKID_CLIP_YD
    hx, bx, gap = cp.BLUE_TRUNK_HANDOFF_X, cp.RIBBON_LANE_X[1], cp.GAP_CORR_Y
    out = line("Blue trunk: corridor -> ribbon -> outside-rim strip", [(hx, gap, cp.BLUE_TRUNK_HANDOFF_Z), *cp.ribbon_run(1, (hx, gap, t.RWK_PIPE_Z1), (bx, near, t.SPRAY_BAR_FEED_Z)),
                                                                       (bx - 50, near, t.SPRAY_BAR_FEED_Z)], BLUE)
    lane, far, ex, ez, y0 = cp.RIBBON_LANE_X[0], cp.SB_RISER_YD_FAR, cp.MOUTH_RECYCLE_X, cp.MOUTH_RECYCLE_Z, t.RWK_RIBBON_TURN_YDS[0]
    acc = (t.PWP_ACC2_X + t.ACC_D / 2 + bought.ACC_PORT_L, t.PWP_FILTER_YD, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z)
    top, end = (ex, far, cp.P02_TOP_Z), (pw.ACC2_HOSE_X, *acc[1:])
    out += hose("P-02 discharge hose (pump -> riser)", swivel("P-02 discharge hose", *pump("P-04", 1), DOWN), threaded("P-02 riser", top, UP))
    out += line("P-02 -> ACC-02 (recycle spray)", [top, (ex, far, ez), *cp.ribbon_run(0, (ex, y0, ez), (lane, drop, flat)), (lane, drop, acc[2]), (lane, *acc[1:]), end], BROWN, "fem", "fem")
    out += hose("ACC-02 inlet hose (P-02 line -> tank)", threaded("P-02 line", end, LEFT), on_thread("ACC-02 inlet", acc, RIGHT))
    lane, (vx, vy, vz) = cp.RIBBON_LANE_X[3], (pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ)
    out += line("SV-01 -> DV-01 (single filtered line)", [(vx, vy, vz - t.DV_SMC639["BR_L"]), *cp.ribbon_run(3, (vx, vy, t.RWK_PIPE_Z0), (lane, drop, pw.SV01_HOSE_Z))], BROWN, "male", "fem")
    lane, x3, z3, low, m, cross, panel, cv = cp.RIBBON_LANE_X[2], t.PWP_FILTER_X3, t.PWP_SROW_Z0 + 162 - t.DV_SMC639["RUN_L"] / 2, 1050, cp.MERGE4, t.RWK_RIBBON_TURN_YDS[2], cp.WASTE_PANEL_Z, cp.MERGE_CV3_X
    a, b = (lane, wall, pw.WASTE_HOSE_ZS[0]), (lane, drop, pw.WASTE_HOSE_ZS[1])
    out += line("DV-02 waste -> hose off the board", [(x3, row, z3), (x3, row, low), (x3, wall, low), (lane, wall, low), a], WASTE, "male", "fem")
    out += hose("DV-02 waste hose (filter board -> drop)", threaded("DV-02 waste board pipe", a, DOWN), threaded("DV-02 waste drop", b, UP))
    out += line("DV-02 waste -> IBC-4", cp.ribbon_run(2, (cv - CV, cross, panel), b)[::-1], WASTE, "fem", "male", at=(cp.FRONT_X - 40, cross, panel), stub="DV-02 waste -> IBC-4 (merge stub)")
    out += line("CV-3 -> IBC-4 merge", [(cv + CV, cross, panel), (m[0] - (cross - m[1]), cross, panel), (*m[:2], panel), m], WASTE, "male", "tee")
    (x0, x1), (w, h) = cp.RIBBON_SUP_X, cp.RIBBON_SUP_BAR
    name = f"Ribbon support cross-beam (welded {w}x{h} flat bar)"
    return out + [Part(f"ribbon-bar-{y}", name, K.box(x0, y - w / 2, top - h, x1 - x0, w, h), "steel", "ribbon-support-beam", "#B0B0B8") for y, top in zip(cp.RIBBON_SUP_YD, cp.RIBBON_SUP_TOPS)]


def spray_hose():
    """The coiled hose from the riser on the pinhole wall to the top of the spray bar's pole, with a slack loop in front of the pinhole. It carries either water."""
    return coil("Spray-bar supply hose (BV-06 -> spray bar, coiled)", t.SPRAY_HOSE_PTS, t.SPRAY_FEED_HOSE_OD / 2, "spray-braided-hose", BLUE, BROWN,
                (t.SPRAY_HOSE_TURN_R, t.SPRAY_HOSE_TURN_PITCH, t.SPRAY_HOSE_STRAIGHT))


def build(halves=False):
    """Every line whole; with `halves`, also the two parts of the one that the building sequence lays in two phases (Part.tag tells which)."""
    return [p for p in upper_totes() + supply() + brown() + waste() + filtering() + under_deck() + water_routes.tap() + water_routes.spray() + spray_hose() if halves or p.tag != "half"]
