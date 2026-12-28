# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_kit_def.py — the water system's equipment in place: pumps, accumulators, filters, valves, line fittings, and the port box in
the sealed end wall. The shapes of the bought ones are bought.py's; the plywood behind them is waterpanel_def's and the lines are
water_routes', which also has the spray line's selector and shut-off (3W-BV-05, BV-06) and TAP-01's valve; their turning arrows are here.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. A part's key is its name.
"""
import corridor_at as cp
import skid_at as pw

import bought
import kernel as K
import tbs_constants as t
import water_routes
from part import PLY, ST, Part
from webmodel import turn_arrow

E, FAR, NEAR, UP = (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)
COLUMN = (t.CPANEL_PUMP_CX, (t.CORRIDOR_YD_NEAR + t.CORRIDOR_YD_FAR) / 2)            # the corridor's pump column, X and Yd
SHIRT_BACK = t.CPANEL_SHIRT_X + t.EQPANEL_T - t.CPANEL_PUMP_CX                             # column center to the back of the pump shirt
CRADLE = t.ACC_D / 2 + t.ACC_CRADLE_SLOT_IN + (t.ACC_CRADLE_SLOT_D - t.HOSE_CLAMP_BAND_T) / 2      # ACC-02's center to mid slot


def pumps():
    """P-02 stands in the column's second slot, which CPANEL_PUMP_BASE_Z lists as P-04's."""
    P = []
    for tag, name, slot in (("P-01", "Blue supply", "P-01"), ("P-02", "Brown recycle", "P-04"), ("P-05", "Brown drain", "P-05"), ("P-03", "Waste drain", "P-03")):
        P += bought.put("shurflo-2088", None, f"Pump {tag} ({name})", (*COLUMN, t.CPANEL_PUMP_BASE_Z[slot]), x=FAR, z=UP)
    return P + bought.put("shurflo-2088", None, "Pump P-04 (Tray drain)", (t.PWP_FILTER_X1, t.PROC_TRAY_PICKUP_YD, t.PWP_SROW_Z0), x=E, z=UP)


def accumulators():
    P = []
    for tag, at, inlet, back, reach, how in (("ACC-01", (*COLUMN, t.CPANEL_ACC_Z0), FAR, E, SHIRT_BACK, "2 slots in the pump shirt"),
                                             ("ACC-02", (t.PWP_ACC2_X, t.PWP_FILTER_YD, t.PWP_ACC2_Z0), E, NEAR, CRADLE, "the cradle block")):
        P += bought.put("seaflo-accumulator", None, tag, at, x=inlet, z=UP)
        P += bought.put("acc-band-clamp", None, f"{tag} band clamp (worm-drive, through {how})", (*at[:2], at[2] + t.ACC_BODY_H / 2), x=back, z=UP, reach=reach)
    return P


def filters():
    """F3's outlet is the first piece of its own line, so it is not here."""
    P = []
    for tag, x, ports in (("F1", t.PWP_FILTER_X1, ("in", "out")), ("F2", t.PWP_FILTER_X2, ("in", "out")), ("F3", t.PWP_FILTER_X3, ("in",))):
        P += bought.put("bigblue-housing", None, f"Filter {tag}", (x, t.PWP_FILTER_YD, t.PWP_FILTER_TOP_Z), x=E, z=UP, ports=ports)
    return P


def _arrow(name, at, up, start, toward, d, both=False):
    return [turn_arrow(name + " handle turn arrow (ghost)", name, at, up, start, toward, d["H_TOP"] + 2, cp.TURN_ARROW_R, both)]


def valves():
    """Every shut-off, three-way and sampling valve on the panels; a shut-off's lever closes toward `closes`."""
    P, BACK, W = [], (-1, 0, 0), (0, 0, -1)
    near = cp.VALVE_STANDOFF_YD
    for tag, line, at, up, along, closes in (
            ("BV-01", "P-01 suction", (cp.STN_DRAW_TEE_X, near, cp.BV01_Z), BACK, UP, FAR),
            ("BV-02", "P-05 suction", (cp.BV_FWD_X, cp.BV02_YD, cp.BV02_Z), FAR, UP, BACK),
            ("BV-03", "P-02 suction", (cp.IBC3_TEE[0], near, cp.BV03_Z), BACK, UP, FAR),
            ("BV-07", "P-03 suction", (cp.BV_FWD_X, cp.BV02_YD, cp.BV07_Z), FAR, UP, BACK),
            *((tag, f"{lane[5:]} {lane[:4]}", (cp.STN_X[lane], cp.STN_YD[lane], cp.STN_VALVE_ZS[lane]), NEAR, UP, BACK)
              for tag, lane in (("BV-12", "draw IBC-1"), ("BV-13", "draw IBC-2"), ("BV-16", "fill IBC-1"), ("BV-17", "fill IBC-2"))),
            ("BV-14", "IBC-3 draw", (cp.IBC3_DRAW_X, cp.IBC3_TEE[1], cp.BV14_Z), BACK, UP, FAR),
            ("BV-15", "IBC-4 draw", (cp.BV15_X, cp.BV02_YD, cp.X4_WRAP_Z), UP, E, FAR)):
        name = f"{tag} ({line})"
        P += bought.put("valve-v050fp-corridor", None, name, at, y=up, z=along) + _arrow(name, at, up, along, closes, t.BV_SMC250)
    for name, key, at, inlet, up, lever in (("3W-DV-01", "valve-3way-1in", (pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ), W, NEAR, E),
                                            ("3W-DV-02", "valve-3way-half", (t.PWP_FILTER_X3, pw.SROW_YD, pw.PWP_SV02_Z), BACK, FAR, UP)):
        P += bought.put(key, None, name, at, x=inlet, y=up, lever=-1) + _arrow(name, at, up, lever, tuple(-a for a in inlet), t.DV_SMC639, True)
    x, y, _ = water_routes.BV05
    P += _arrow("BV-04 (chem tap isolation)", (t.TAP_X, y, water_routes.BV04_Z), FAR, UP, BACK, t.BV_SMC250) + _arrow("BV-06 (spray on/off)", (x, y, t.BV06_Z), FAR, UP, E, t.BV_SMC250)
    P += _arrow("3W-BV-05 (Blue/Brown selector)", water_routes.BV05, FAR, UP, BACK, t.DV_SMC639, True)
    for tag, key, at in (("SV-01", "sample-tap-sv01", (t.PWP_SV01_X, pw.SV01_Y, t.PWP_SV01_Z)), ("SV-02", "sample-tap-sv02", (t.PWP_FILTER_X2, pw.SROW_YD, pw.PWP_SV02_Z))):
        name, d = f"{tag} sample valve", t.SV_3525N13
        P += bought.put(key, None, name, at, y=FAR, z=UP) + bought.put("sv-spout", None, name, (*at[:2], at[2] - d["OUT_FACE"]), y=FAR, z=W) + _arrow(name, at, FAR, W, E, d, True)
        for side, s in (("-X", BACK), ("+X", E)):
            P += bought.put("pvc-female-adapter-half", None, f"{name} female adapter {side}", (at[0] + s[0] * d["L"] / 2, *at[1:]), z=s, x=UP)
    return P


CHECK_VALVES = [        # (name, center, the way the water flows)
    ("CV-2 (DV-01 reject, one-way into the IBC-4 merge)", (cp.MERGE4[0] - cp.MERGE_CV_DX, *cp.MERGE4[1:]), E),
    ("CV-3 (DV-02 waste, one-way into the IBC-4 merge)", (*cp.MERGE4[:2], cp.MERGE_CV3_Z), UP),
    ("X1 one-way valve", (cp.X1_CV_X, cp.X1_TEE_Y, cp.X1_TEE_Z), E)]
TEES = [                # (name, where its bores cross, toward the branch, along the run)
    ("IBC-4 waste merge tee", cp.MERGE4, (-1, 0, 0), UP),
    ("Blue draw tee", (cp.STN_DRAW_TEE_X, cp.STN_DRAW_YD, cp.STN_DRAW_TEE_Z), (0, 0, -1), E),
    ("X1 fill tee", (cp.STN_X["fill IBC-2"], cp.STN_FILL_YD, cp.STN_TEE_Z), UP, E),
    ("IBC-3 draw tee (P-02 / P-05)", cp.IBC3_TEE, UP, E)]


def fittings():
    """One-way valves, tees, the three-way valve's adapters, the bushings in the tote caps, the sump strainer and the dosing plug."""
    P, W = [], (0, 0, -1)
    d1, run = (pw.DV01_CX, pw.DV01_CY, pw.DV01_CZ), t.DV_SMC639["RUN_L"] / 2
    for name, at, flow in CHECK_VALVES:
        P += bought.put("check-valve-half", None, name, at, z=flow, y=FAR)
    for name, at, branch, along in TEES:
        P += bought.put("tee-half", None, name, at, x=branch, z=along)
    for port, at, out in (("inlet", (*d1[:2], d1[2] - t.DV_SMC639["BR_L"]), W), ("recycle", (d1[0] + run, *d1[1:]), E), ("waste", (d1[0] - run, *d1[1:]), (-1, 0, 0))):
        P += bought.put("pvc-adapter-half", None, f"3W-DV-01 {port} male adapter", at, z=out, y=FAR)
    size, low, high = "(2in MNPT x 1/2in FNPT)", t.IBC_Z0_BOT, t.IBC_Z0_TOP
    for name, yd, z, outer in (("IBC-1 cap fill", t.BLUE_IBC_Y, high, 0), ("IBC-1 cap draw", t.BLUE_IBC_Y, high, 1), ("IBC-2 cap draw", t.IBC_FAR_Y, high, 0), ("IBC-2 cap fill", t.IBC_FAR_Y, high, 1),
                               ("DV-01 recycle -> IBC-3 top cap cap inflow", t.BROWN_IBC_Y, low, 0), ("IBC-3 cap draw", t.BROWN_IBC_Y, low, 1),
                               ("Waste merge -> IBC-4 top cap cap inflow", t.WASTE_IBC_Y, low, 0), ("IBC-4 cap draw", t.WASTE_IBC_Y, low, 1)):
        draw, at = name.endswith("draw"), cp.cap_ports(yd, z)[outer]
        P += bought.put("ibc-npt-bushing", None, f"{name} bushing {size}", at, tapped=draw)
        if draw:
            P += bought.put("pvc-adapter-half", None, f"{name[:5]} dip tube (in the tote) male adapter", (*at[:2], at[2] - t.BUSH_BODY_L), z=W, y=FAR)
    well = (t.PROC_TRAY_DRAIN_X, t.PROC_TRAY_PICKUP_YD, cp.SUMP_STRAINER_Z0)
    P += bought.put("tray-pickup-strainer", None, "Tray sump strainer grille (Lifegard R441008)", well)
    P += bought.put("coupling-half", None, "Tray sump strainer coupling (1/2in slip)", (*well[:2], well[2] + t.LG_R441008["DISC_T"]))
    return P + bought.put("ibc-cap-vent-stopper", None, "IBC-3 citric-acid dosing plug (9277K33)", cp.IBC3_DOSE_HOLE)


def ports():
    """The recess box welded into the sealed end wall and its three ports, each a tank fitting, a cam adapter and a dust cap."""
    P, th, f, xb = [], t.XPORT_BOX_T, t.XPORT_BOX_FLANGE, cp.XPORT_BACK_X
    y0, y1, z0, z1, xo = cp.XPORT_BOX_Y0, cp.XPORT_BOX_Y1, t.XPORT_BOX_Z0, t.XPORT_BOX_Z1, t.C_LEN + cp.END_WALL_T
    lines = (("X3 Brown drain", t.EXT_DRAIN_3_H), ("X4 Waste drain", t.EXT_DRAIN_4_H), ("X1 fill", t.EXT_FILL_1_H))
    wide, tall, deep, r = y1 - y0 + 2 * th, z1 - z0 + 2 * th, xo - xb, t.XPORT_BULK_FLANGE_D / 2 - 11
    for name, body in (("back plate", K.cut(K.box(xb - th, y0 - th, z0 - th, th, wide, tall), *(K.rod((xb - th - 1, cp.COL_R, z), E, r, th + 2) for _, z in lines))),
                       ("wall (bottom)", K.box(xb, y0 - th, z0 - th, deep, wide, th)), ("wall (top)", K.box(xb, y0 - th, z1, deep, wide, th)),
                       ("wall (near)", K.box(xb, y0 - th, z0, deep, th, z1 - z0)), ("wall (far)", K.box(xb, y1, z0, deep, th, z1 - z0)),
                       ("flange", K.cut(K.box(xo, y0 - th - f, z0 - th - f, th, wide + 2 * f, tall + 2 * f), K.box(xo - 1, y0 - th, z0 - th, th + 2, wide, tall)))):
        P.append(Part(f"X-port box {name}", f"X-port box {name}", body, "steel", "xport-recess-box", ST))
    for name, z in lines:
        face = xb + t.XPORT_BULK_FLANGE_T
        P += bought.put("bulkhead-2in", None, name, (xb, cp.COL_R, z), z=E, x=FAR, plate=th) + bought.put("camlock-2in-male", None, name, (face, cp.COL_R, z), z=E, x=FAR)
        P += bought.put("camlock-dust-cap-2in", None, name, (face + t.XPORT_ADAPTER_L - t.XPORT_NPT_ENGAGE, cp.COL_R, z), z=E, x=FAR, beyond=cp.XPORT_CAP_BEYOND)
    return P


def risers():
    """The ply blocks that back the two valves standing off the near board."""
    P, d, y0 = [], t.BV_SMC250, t.CORRIDOR_YD_NEAR + t.EQPANEL_T
    for tag, x, z in (("BV-01", cp.STN_DRAW_TEE_X, cp.BV01_Z), ("BV-03", cp.IBC3_TEE[0], cp.BV03_Z)):
        name = f"{tag} ply riser block (18mm ply offcuts)"
        P.append(Part(name, name, K.box(x - d["BLK_UP"], y0, z - d["L"] / 2, d["BLK_UP"] + d["BLK_DN"], cp.VALVE_STANDOFF_YD - d["BLK_W"] / 2 - y0, d["L"]), "plywood", "plywood", PLY))
    return P


def build():
    return pumps() + accumulators() + filters() + valves() + fittings() + ports() + risers()


def swap(parts):
    """The bushings and male adapters stay as the old scripts draw them, without thread or bore (decision 125)."""
    out, n = bought.stand_in(parts, [p for p in build() if p.reg not in ("ibc-npt-bushing", "pvc-adapter-half")], "water_kit_def")
    return out, n, n
