# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_lines_def.py — the water lines of the corridor, the totes and the filter board: fill, draw, pump, filter, recycle and drain lines
with their flexible jumpers, and water_routes' lines along the pinhole wall. Where they run is still read from the two water panel modules' named positions.

The four that cross the walkway arm side by side step over it on real 45° elbows, a street elbow in a plain one.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up.
"""
import math

import corridor_at as cp
import skid_at as pw

import bought
import kernel as K
import tbs_constants as t
import water_routes
from part import Part
from route import Route, coil, go, jumper, sub, unit

BLUE, BROWN, WASTE, GREY = t.C_PIPE_FRESH, t.C_PIPE_RECYCLE, t.C_PIPE_WASTE, bought.FITTING
HALF, ONE = t.PUMP_PIPE_OD, t.PVC40_OD["1"]
IN, OUT, PX = cp.PORT_TURN_YD_IN, cp.PORT_TURN_YD_OUT, t.CPANEL_PUMP_CX        # the planes the lines turn in off the pumps' ports, and the pumps' X
OVER, UNDER = cp.X1_HI_Z, cp.STACK_IN_Z                                       # crossing heights over the upper totes' rails, and into the lower totes
HIGH, LOW = t.IBC_Z0_TOP, t.IBC_Z0_BOT
CAP_START = 2 * cp.RP + 6                                                     # a cap jumper starts one elbow off the turn


H45 = math.sqrt(0.5)


def real_elbow(line_name, n, kind, c, back, on, plug, color, tag):
    """One elbow at the maker's size: a hub and a tapered socket on each arm; a street elbow's plug is cut shorter, as fitted."""
    size, what = cp.FITTING[kind]
    r, bore, (s0, s1) = size["M"] / 2, t.PVC40_BORE_HALF / 2, (q / 2 for q in t.PVC40_SOCKET_HALF)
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
    return Part(f"{line_name} fitting {n}", f"{line_name} {what}", K.cut(K.join(*body), *cuts), None, reg, color, make="bought", plain=True, tag=tag)


def line(name, pts, color, od=HALF, reg="pvc-half", at=None, tote=None):
    """One line, whole; and, with `at` = the point where its tote's half ends at the corridor face, its two halves too: they are built in
    different phases. `tote` = (name of the tote's half, whether that half comes first)."""
    bend, elbow = (t.PVC40_EL90_G["1/2"], "elbow-half") if od == HALF else (0, "")

    def make(n, p, tag=""):
        out, runs = [], 0
        for q in cp.fitted(p) if od == HALF else [("run", p)]:
            runs += q[0] == "run"
            out += Route(n + (f" run {runs}" if runs > 1 else ""), n, q[1], od, reg, color, bend=bend, fitting=elbow, tag=tag).parts() if q[0] == "run" else [real_elbow(n, len(out), *q, color, tag)]
        return out
    out = make(name, pts, "whole" if at else "")
    if at:
        k = next(i for i in range(len(pts) - 1) if abs(math.dist(pts[i], at) + math.dist(at, pts[i + 1]) - math.dist(pts[i], pts[i + 1])) < 1e-6)
        a, b = (tote[0], name) if tote[1] else (name, tote[0])
        out += make(a, [*pts[:k + 1], at], "half") + make(b, [at, *pts[k + 1:]], "half")
    return out


def on(name, a, b, start, longest, tag=""):
    """The flexible jumper on the leg from a to b, `start` past a."""
    n = min(longest, math.dist(a, b) - start - 6)
    u = unit(sub(b, a))
    return jumper(name + " flex jumper", go(a, u, start), go(a, u, start + n), HALF, tag)


def at_port(name, pts):
    """The jumper on the first leg after a port's turn with room for one; `pts` run from the port."""
    for i in range(1, len(pts) - 1):
        a, b, turn = pts[i], pts[i + 1], cp.PORT_ELBOW
        far = turn if i + 2 < len(pts) else 0
        if math.dist(a, b) - turn - far >= 30:
            u = unit(sub(b, a))
            return on(name, go(a, u, turn), go(b, u, -far), 2, 24)
    raise ValueError(f"{name}: no leg has room for the jumper")


def port(slot, side):
    return PX, (cp.PIY, cp.POY)[side], cp._piz(slot)


def into_cap(name, yd, pts, color):
    """The end of a line into a lower tote's cap: along the tote beside the cap, up, over and down into its bushing."""
    (cx, cy, top), _ = cp.cap_ports(yd, LOW)
    s, face = (-1, cp.YD_NEAR) if yd < t.IBC_FAR_Y else (1, t.IBC_FAR_Y)
    beside = yd + t.IBC_D / 2 - s * (t.IBC_CAP_PORT_OFF + t.PVC40_EL90_PAIR)
    x = pts[-1][0]
    pts = [*pts, (x, beside, UNDER), (cx, beside, UNDER), (cx, beside, cp.CAP_HI_Z), (cx, cy, cp.CAP_HI_Z), (cx, cy, top + cp.CAP_BUSH_H)]
    out = line(name, pts, color, at=(x, face, UNDER), tote=(name + " (tote side)", False))
    a, b = (cx, beside, UNDER), (x, beside, UNDER)
    return out + on(name, a, b, CAP_START, 90, "whole") + on(name + " (tote side)", a, b, CAP_START, 90, "half")


def dip_tube(tote, cap, z0, color):
    """The tube that hangs in a tote from the adapter under its draw cap."""
    return line(f"{tote} dip tube (in the tote)", [(*cap[:2], z0 + cp.DIP_TOP_DZ), (*cap[:2], z0 + cp.DIP_FOOT_DZ)], color)


def fill():
    """X1 through its one-way valve and over the spine to the valve station, then over the rails into both upper totes."""
    y, xt = cp.STN_FILL_YD, cp.STN_X["fill IBC-2"]
    x1, xd, z = cp.STN_X["fill IBC-1"], cp.STN_X["X1 drop"], cp.X1_CROSS_Z
    (ax, ay, az), _ = cp.cap_ports(t.BLUE_IBC_Y, HIGH)
    _, (bx, by, bz) = cp.cap_ports(t.IBC_FAR_Y, HIGH)
    ty, rise = cp.X1_TEE_Y, cp.X1_RISE_X
    out = line("X1 fill -> IBC-1 top cap", [(cp.XPORT_IN_X, ty, cp.X1_TEE_Z), (rise, ty, cp.X1_TEE_Z), (rise, ty, z), *cp.X1_STEP, (xd, cp.X1_OVER_YD, z), (xd, y, z),
                                            (xd, y, cp.STN_TEE_Z), (x1, y, cp.STN_TEE_Z), (x1, y, OVER), (x1, ay, OVER), (ax, ay, OVER), (ax, ay, az + cp.CAP_BUSH_H)], BLUE,
               at=(x1, cp.YD_NEAR, OVER), tote=("X1 fill (tote side) -> IBC-1 top cap", False))
    out += line("Fill tee -> IBC-2 top cap", [(xt, y, cp.STN_TEE_Z), (xt, y, OVER), (xt, by, OVER), (bx, by, OVER), (bx, by, bz + cp.CAP_BUSH_H)], BLUE,
                at=(xt, t.IBC_FAR_Y, OVER), tote=("X1 fill (tote side) -> IBC-2 top cap", False))
    return out + on("X1 fill (IBC-1 cap)", (ax, ay, OVER), (x1, ay, OVER), CAP_START, 90) + on("X1 fill (IBC-2 cap)", (bx, by, OVER), (xt, by, OVER), CAP_START, 90)


def supply():
    """Both upper totes' draws to the tee, P-01, ACC-01 and the blue trunk to where it drops under the deck."""
    x, y, z, out = cp.STN_DRAW_TEE_X, cp.STN_DRAW_YD, cp.STN_DRAW_TEE_Z, []
    for tote, cap, face in (("IBC-1", cp.cap_ports(t.BLUE_IBC_Y, HIGH)[1], cp.YD_NEAR), ("IBC-2", cp.cap_ports(t.IBC_FAR_Y, HIGH)[0], t.IBC_FAR_Y)):
        rx, (cx, cy, top) = cp.STN_X[f"draw {tote}"], cap
        out += dip_tube(tote, cap, HIGH, BLUE)
        out += line(f"{tote} dip tube -> draw tee", [(cx, cy, top + cp.CAP_BUSH_H), (cx, cy, OVER), (rx, cy, OVER), (rx, y, OVER), (rx, y, z), (x, y, z)], BLUE,
                    at=(rx, face, OVER), tote=(f"{tote} dip tube (tote side) -> corridor face", True))
        out += on(f"{tote} draw (cap)", (cx, cy, OVER), (rx, cy, OVER), CAP_START, 90)
    p, near, off, loop = port("P-01", 0), cp.SB_RISER_YD_NEAR, cp.VALVE_STANDOFF_YD, cp.BV01_LOOP_Z
    suction = [p, (PX, IN, p[2]), (x, IN, p[2]), (x, near, p[2]), (x, near, cp.BV01_TURN_Z), (x, off, cp.BV01_TURN_Z), (x, off, loop), (x, y, loop), (x, y, z)]
    out += line("Draw tee -> P-01 suction", suction, BLUE) + at_port("P-01 suction jumper", suction[:5])
    q, a, b = port("P-01", 1), cp.acc_in(), cp.acc_out()
    turn = a[1] + 2 * cp.RP
    rise = [q, (PX, turn, q[2]), (PX, turn, a[2]), a]
    out += line("P-01 -> ACC-01 (in)", rise, BLUE) + at_port("P-01 discharge jumper", rise)
    yb, zb, hx = b[1] - 20, cp.MOUTH_BLUE_Z, cp.BLUE_TRUNK_HANDOFF_X
    return out + line("Blue supply trunk -> spray bar / TAP-01 (off-panel)", [b, (PX, yb, b[2]), (PX, yb, zb), (PX, cp.GAP_CORR_Y, zb), (hx, cp.GAP_CORR_Y, zb), (hx, cp.GAP_CORR_Y, cp.BLUE_TRUNK_HANDOFF_Z)], BLUE)


def brown():
    """IBC-3's draw to P-02 and P-05, and P-05 to its port in the end wall."""
    _, (cx, cy, top) = cp.cap_ports(t.BROWN_IBC_Y, LOW)
    (tx, ty, tz), dx, lx, ex, dy = cp.IBC3_TEE, cp.IBC3_DRAW_X, cp.IBC3_LOW_X, cp.IBC3_CAP_EXIT_X, cp.IBC3_DIP_YD
    out = line("IBC-3 dip tube -> BV-14 -> P-02/P-05 tee", [(cx, cy, top + cp.CAP_BUSH_H), (cx, cy, cp.CAP_HI_Z), (ex, cy, cp.CAP_HI_Z), (ex, cy, UNDER), (ex, dy, UNDER), (dx, dy, UNDER), (dx, ty, UNDER),
                                                            *cp.IBC3_STEP, (lx, ty, tz), (tx, ty, tz)], BROWN,
               at=(dx, cp.YD_NEAR, UNDER), tote=("IBC-3 dip tube (tote side) -> corridor face", True))
    out += dip_tube("IBC-3", (cx, cy), LOW, BROWN) + on("IBC-3 draw (cap)", (ex, dy, UNDER), (dx, dy, UNDER), CAP_START, 90)
    p2, (lo, hi), off = port("P-04", 0), cp.BV03_JOG_Z, cp.VALVE_STANDOFF_YD
    s2 = [p2, (PX, ty, p2[2]), (tx, ty, p2[2]), (tx, ty, hi), (tx, off, hi), (tx, off, lo), (tx, ty, lo), (tx, ty, tz)]
    out += line("IBC-3 tee -> P-02 suction", s2, BROWN) + at_port("P-02 suction jumper", s2)
    p5, vx, vy, bx, loop, low = port("P-05", 0), cp.BV_FWD_X, cp.BV02_YD, 5070, 1250, cp.P05_CROSS_Z
    s5 = [p5, (PX, vy, p5[2]), (vx, vy, p5[2]), (vx, vy, loop), (bx, vy, loop), (bx, vy, low), (bx, ty, low), (cp.P05_LIFT_X, ty, low), (cp.P05_LIFT_X, ty, tz), (tx + 30, ty, tz)]
    out += line("Brown tap -> P-05 inlet", s5, BROWN) + at_port("P-05 suction jumper", s5[:4])
    q = port("P-05", 1)
    d5 = [q, (PX, OUT, q[2]), *cp.P05_STEP, (cp.XPORT_IN_X, cp.COL_R, q[2])]
    return out + line("P-05 -> X3 end-wall port", d5, BROWN) + at_port("P-05 discharge jumper", d5)


def waste():
    """The merge into IBC-4, its draw to P-03, and P-03 to its port in the end wall."""
    m = cp.MERGE4
    out = into_cap("Waste merge -> IBC-4 top cap", t.WASTE_IBC_Y, [m, (*m[:2], cp.WASTE_ENTRY_Z)], WASTE)
    _, (cx, cy, top) = cp.cap_ports(t.WASTE_IBC_Y, LOW)
    p, x, y, z, vx, vy, jx = port("P-03", 0), cp.IBC4_DRAW_X, cp.IBC4_DRAW_YD, cp.X4_WRAP_Z, cp.BV_FWD_X, cp.BV02_YD, cp.SHIRT_X - 31.5
    draw = [p, (PX, vy, p[2]), (vx, vy, p[2]), (vx, vy, z), (jx, vy, z), (jx, y, z), (x, y, z), (x, y, UNDER), (x, cy, UNDER), (x, cy, cp.CAP_HI_Z), (cx, cy, cp.CAP_HI_Z), (cx, cy, top + cp.CAP_BUSH_H)]
    out += dip_tube("IBC-4", (cx, cy), LOW, WASTE)
    out += line("IBC-4 dip tube -> BV-15 -> P-03", draw, WASTE, at=(x, t.IBC_FAR_Y, UNDER), tote=("IBC-4 dip tube (tote side) -> corridor face", False))
    out += on("IBC-4 draw (cap)", (x, cy, UNDER), (x, cp.YD_FAR, UNDER), CAP_START, 90) + at_port("P-03 suction jumper", draw[:4])
    q, back = port("P-03", 1), cp.BACK_X - 14
    d3 = [q, (PX, OUT, q[2]), (back, OUT, q[2]), (back, cp.COL_R, q[2]), (back, cp.COL_R, t.EXT_DRAIN_4_H), (cp.XPORT_IN_X, cp.COL_R, t.EXT_DRAIN_4_H)]
    return out + line("P-03 -> X4 end-wall port", d3, WASTE) + at_port("P-03 discharge jumper", d3)


def filtering():
    """The sump to P-04, SV-02, DV-02 and the three filters, F3 to SV-01, and DV-01's two outlets."""
    row, fy, fz, wall, r = pw.SROW_YD, t.PWP_FILTER_YD, t.PWP_FILTER_TOP_Z - 39, pw.SKID_CLIP_YD, t.BB_OD / 2
    lz, x3, f = t.PWP_SROW_Z0 + 162, t.PWP_FILTER_X3, r + 30
    sock = t.SV_3525N13["L"] / 2 + t.FA_4880K81["L"] - t.FA_4880K81["THR_ENG"] - t.FA_4880K81["SOCK_DEPTH"]      # a sampling valve's center to the pipe's end
    p, q = cp.pump_in(t.PWP_FILTER_X1, row, t.PWP_SROW_Z0, "x", face=1), cp.pump_out(t.PWP_FILTER_X1, row, t.PWP_SROW_Z0, "x", face=1)
    out = line("Tray sump -> P-04 suction", pw.p04_suction_pts(), BROWN) + on("P-04 suction jumper", p, (p[0] - 40, *p[1:]), 2, 24) + on("P-04 discharge jumper", q, (q[0] + 40, *q[1:]), 2, 24)
    out += line("P-04 -> SV-02", [q, (t.PWP_FILTER_X2 - sock, row, lz)], BROWN) + line("SV-02 -> DV-02", [(t.PWP_FILTER_X2 + sock, row, lz), (x3 - cp.DV_REACH, row, lz)], BROWN)
    out += line("DV-02 feed -> F1 (recycle)", [(x3, row, lz + cp.DV_REACH), (x3, row, 1450), (2830, row, 1450), (2830, fy, 1450), (2830, fy, fz), (t.PWP_FILTER_X1 - f, fy, fz)], BROWN)
    for a, b, xa, xb in (("F1", "F2", t.PWP_FILTER_X1, t.PWP_FILTER_X2), ("F2", "F3", t.PWP_FILTER_X2, x3)):
        out += line(f"{a} out -> {b} in", [(xa + f, fy, fz), (xb - f, fy, fz)], BROWN, ONE, "pvc-1in")
    end, step, hand = x3 + f, x3 + f - HALF, (x3 + f, wall + 25, fz)
    out += line("Filter F3 out port", [(x3 + r - 6, fy, fz), (step, fy, fz)], GREY, ONE, "pvc-1in") + line("Filter F3 out port (1/2in)", [(step, fy, fz), (end, fy, fz), hand], GREY)
    drop, (sx, sy, sz) = t.PWP_SV01_X - pw.SV01_DROP_DX, (t.PWP_SV01_X, pw.SV01_Y, t.PWP_SV01_Z)
    out += line("F3 -> SV-01 (wall-mounted drop)", [hand, (end, wall, fz), (drop, wall, fz), (drop, wall, sz), (drop, sy, sz), (sx - sock, sy, sz)], BROWN)
    a, m = t.MA_4880K61, cp.MERGE4
    x, y, z = pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ
    mouth = t.DV_SMC639["RUN_L"] / 2 + a["L"] - a["THR_ENG"]
    pipe, rx, wx, board = mouth - a["SOCK_DEPTH"], x + mouth + HALF + 1, x - mouth - cp.EL_H - 2, cp.SB_RISER_YD_FAR
    out += into_cap("DV-01 recycle -> IBC-3 top cap", t.BROWN_IBC_Y, [(x + pipe, y, z), (rx, y, z), (rx, board, z), (rx, board, UNDER), (4748, board, UNDER)], BROWN)
    return out + line("DV-01 -> IBC-4 merge", [(x - pipe, y, z), (wx, y, z), (wx, cp.DV01_WASTE_YD, z), m], WASTE)


def under_deck():
    """The four lines side by side under the right walkway, up and over its arm, and the bars they rest on: the blue trunk to the pinhole wall,
    P-02 to ACC-02, SV-01 to DV-01 and DV-02 to IBC-4."""
    flat, drop, near, row, wall = cp.RIBBON_Z, pw.DROP_YD, t.TRUNK_WALL_YD, pw.SROW_YD, pw.SKID_CLIP_YD
    hx, bx, gap = cp.BLUE_TRUNK_HANDOFF_X, cp.RIBBON_LANE_X[1], cp.GAP_CORR_Y
    out = line("Blue trunk: corridor -> ribbon -> outside-rim strip", [(hx, gap, cp.BLUE_TRUNK_HANDOFF_Z), *cp.ribbon_run(1, (hx, gap, t.RWK_PIPE_Z1), (bx, near, t.SPRAY_BAR_FEED_Z)),
                                                                       (bx - 50, near, t.SPRAY_BAR_FEED_Z)], BLUE)
    p, lane, far, ex, ez, y0 = port("P-04", 1), cp.RIBBON_LANE_X[0], cp.SB_RISER_YD_FAR, cp.MOUTH_RECYCLE_X, cp.MOUTH_RECYCLE_Z, t.RWK_RIBBON_TURN_YDS[0]
    acc = (t.PWP_ACC2_X + t.ACC_D / 2 + bought.ACC_PORT_L, t.PWP_FILTER_YD, t.PWP_ACC2_Z0 + bought.ACC_PORT_Z)
    lead = [p, (PX, far, p[2]), (ex, far, p[2]), (ex, far, ez), (ex, y0, ez)]
    out += line("P-02 -> ACC-02 (recycle spray)", [*lead[:-1], *cp.ribbon_run(0, lead[-1], (lane, drop, flat)), (lane, drop, acc[2]), (lane, acc[1], acc[2]), acc], BROWN)
    out += at_port("P-02 discharge jumper", lead)
    lane, sv, reach = cp.RIBBON_LANE_X[3], (t.PWP_SV01_X, pw.SV01_Y, t.PWP_SV01_Z), t.SV_3525N13["L"] / 2 + t.FA_4880K81["L"] - t.FA_4880K81["THR_ENG"] - t.FA_4880K81["SOCK_DEPTH"]
    d, a, (vx, vy, vz) = t.DV_SMC639, t.MA_4880K61, (pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ)
    inlet = (vx, vy, vz - d["BR_L"] - a["L"] + a["THR_ENG"] + a["SOCK_DEPTH"])
    out += line("SV-01 -> DV-01 (single filtered line)", [inlet, *cp.ribbon_run(3, (vx, vy, t.RWK_PIPE_Z0), (lane, drop, sv[2])), (lane, sv[1], sv[2]), (sv[0] + reach, *sv[1:])], BROWN)
    lane, x3, z3, low, m, cross, panel = cp.RIBBON_LANE_X[2], t.PWP_FILTER_X3, t.PWP_SROW_Z0 + 162 - cp.DV_REACH, 1050, cp.MERGE4, t.RWK_RIBBON_TURN_YDS[2], cp.WASTE_PANEL_Z
    waste_line = [(x3, row, z3), (x3, row, low), (x3, wall, low), (lane, wall, low), (lane, drop, low), *cp.ribbon_run(2, (m[0], cross, panel), (lane, drop, flat))[::-1], (m[0], m[1], panel), m]
    out += line("DV-02 waste -> IBC-4", waste_line, WASTE, at=(cp.FRONT_X - 40, cross, panel), tote=("DV-02 waste -> IBC-4 (merge stub)", False))
    (x0, x1), (w, h) = cp.RIBBON_SUP_X, cp.RIBBON_SUP_BAR
    name = f"Ribbon support cross-beam (welded {w}x{h} flat bar)"
    return out + [Part(f"ribbon-bar-{y}", name, K.box(x0, y - w / 2, top - h, x1 - x0, w, h), "steel", "ribbon-support-beam", "#B0B0B8") for y, top in zip(cp.RIBBON_SUP_YD, cp.RIBBON_SUP_TOPS)]


def spray_hose():
    """The coiled hose from the riser on the pinhole wall to the top of the spray bar's pole, with a slack loop in front of the pinhole. It carries either water."""
    pts = [(t.BV05_X, t.TRUNK_WALL_YD + 2 * HALF, water_routes.SPRAY_TOP_Z), *pw.SPRAY_HOSE_PTS]
    return coil("Spray-bar supply hose (BV-06 -> spray bar, coiled)", pts, 7, "spray-braided-hose", BLUE, BROWN)


def build(halves=False):
    """Every line whole; with `halves`, also the halves the building sequence shows one after the other (Part.tag tells which)."""
    return [p for p in fill() + supply() + brown() + waste() + filtering() + under_deck() + water_routes.tap() + water_routes.spray() + spray_hose() if halves or p.tag != "half"]


def swap(parts):
    """The model draws a real elbow as two plain hubs, under one name and with "(second hub)": the first gives its place to the elbow, the second goes.
    The lines the old scripts run on down into the totes stay as they draw them (decision 125)."""
    names = tuple(what for _, what in cp.FITTING.values())
    real, new = [], []
    for p in build(halves=True):
        if p.name.endswith(names) or "dip tube" not in p.name:
            (real if p.name.endswith(names) else new).append(p)
    out, gone = [], 0
    for p in parts:
        if p["name"].endswith(tuple(f"{q} (second hub)" for q in names)):
            gone += 1
            continue
        if p["name"].endswith(names):
            mid = lambda s: [(a + b) / 2 for a, b in zip(*K.bounds(s))]
            q = min((r for r in real if r.name == p["name"]), key=lambda r: math.dist(mid(r.solid), mid(p["solid"])))
            p = p | {"solid": q.solid, "comp": q.reg}
            gone += 1
        out.append(p)
    out, n = bought.stand_in(out, new, "water_lines_def")
    return out, n + gone, n + gone // 2
