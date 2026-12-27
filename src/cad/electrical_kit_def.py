# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_kit_def.py — the electrical system's equipment in place: what hangs on the panel and in its enclosure, the outside power panel's
fittings, the solar busbars, the lights with their pull switches, and the cooler. The shapes are bought_electric.py's; where
they stand is still read from the electrical model's named positions.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. A part's key is its name.
"""
import math

import corridor_at as cp
import electrical_at as em

import bought
import electrical_ac as ac
import bought_electric                                      # noqa: F401  (adds the electrical shapes)
import kernel as K
import tbs_constants as t
from part import Part

E, OUT, IN, UP, DOWN = (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)
FACE, BOARD, PLATE = t.EP_CTRL_FACE_YD, t.EP_FACE_YD, t.IP65_PLATE_YD           # front of the fascia and the cross-member; of the backboard; of the enclosure's back plate
PV = (("+", em._MC4P_X), ("-", em._MC4M_X))


def switches():
    P = []
    for reg, name, x, z, studs in (("battery-disconnect", "Main Disconnect (m-Series)", em._DISC_X, em.EP_DISC_Z, 0), ("pv-array-disconnect", "PV Array Disconnect (Blue Sea 6006)", em._PVX, t.PV_DISC_Z + 35, 0),
                                   ("inverter-dc-disconnect", "Inverter disconnect (Blue Sea 6006)", em.INV_DISC_CX, em.INV_DISC_CZ, 0),
                                   ("pump-switches", "Master pump switch (Cct C, on EP)", em.MSW_X, t.MSW_BOX_ZC, [(x, z) for x in (-20, 20) for z in (-18, 18)])):
        P += bought.put(reg, None, name, (x, FACE, z), **({"studs": studs} if studs else {}))
    return P


def enclosure():
    """What stands in the enclosure, and its cable glands."""
    fuses = {n: (f"Fuse {c} ({em.CCT_FUSE[c]} — {em.CCT[c][1]})", em.CCT[c][0]) for c, n in t.FUSEBLK_SLOT.items()}
    P = bought.put("fuse-block-5026", None, "", (em._FBLK_X0, em._FBLK_YD, em._FBLK_Z0), fuses=fuses)
    for sign, reg in (("+", "dc-busbar-pos"), ("-", "dc-busbar-neg")):
        P += bought.put(reg, None, f"Busbar ({sign})", (*em.BUS_AT[sign], em.BUS_Z0), studs=[z - em.BUS_Z0 for z in em.BUS_STUD_Z[sign]])
    for cable, (side, size, x, y) in em.EP_GLANDS.items():
        z, way = (t.IP65_ENCL_Z0, DOWN) if side == "floor" else (t.IP65_ENCL_Z0 + t.IP65_ENCL_H, UP)
        P += bought.put("cable-grommets", None, "", (x, y, z), x=E, z=way, size=size, wall=em.IP65_SHEET_T, cable=cable)
    return P


def board():
    """What stands on the backboard and on the cross-member's front."""
    s = math.sqrt(0.5)
    P = bought.put("ml-rbs-contactor", None, "", (t.CONTACTOR_X, t.CONTACTOR_YD, t.EP_POST_Z), up=em.CONTACTOR_BODY_UP, foot=em.CONTACTOR_FOOT_UP,
                    studs=[(x - t.CONTACTOR_X, y - t.CONTACTOR_YD) for x, y, _ in em.CONTACTOR_STUDS])
    for n, (z, name) in enumerate(((t.BA_H_LO, "Battery 1 (12V 100Ah LiFePO4)"), (t.BA_STACK_Z2, "Battery 2 (optional 2nd pack, ghosted)"))):
        P += bought.put("lifepo4-100ah", None, name, (t.BA_X, BOARD, z), alpha=0.28 if n else 1.0)
        P += bought.put("solar-stow-straps", None, f"Battery {n + 1} strap 1in", (t.BA_X, 0, t.BA_STRAP_Z[n]), alpha=0.28 if n else 1.0)
    P += bought.put("mrbf-200a", None, "", (*em.BATTERY_POS, t.BA_H_HI), x=(s, s, 0), z=UP)
    x, y, z = em.BATTERY_NEG
    post = "Battery - post stud"
    P.append(Part(post, post, K.rod((x, y, t.BA_H_HI), UP, 4, z - t.CABLE_2_0_R - t.BA_H_HI), None, "lifepo4-100ah", "#8A8A8A", make="bought", plain=True))
    for reg, name, at in (("shore-charger", "Shore charger (Victron Blue Smart IP65 12/15)", (t.SHORE_CHG_X, BOARD, t.SHORE_CHG_Z)), ("cooler-inverter", "Cct E Inverter (12->120V AC)", (t.INVERTER_X, BOARD, t.INVERTER_Z)),
                          ("inverter-dc-protection", "Inverter fuse (Blue Sea 5005, 40A ANL)", (em.INV_FUSE_X0, BOARD, em.INV_FUSE_Z0)), ("mppt-charge-fuse", "Charge-line Fuse (60A, MPPT to battery)", (em.CHG_FUSE_X0, BOARD, em.CHG_FUSE_Z0)),
                          ("battery-fuse-block", "Battery-side fuse block (Blue Sea 5045)", (em.FUSE4_X0, BOARD, em.FUSE4_Z0)), ("mppt-100-50", "MPPT Controller (100/50)", (t.MPPT_X, FACE + t.MPPT_PLATE_T, t.MPPT_Z)),
                          ("mppt-wirebox", "MPPT terminal cover (WireBox-M)", (t.MPPT_XC - t.MPPT_COVER[0] / 2, FACE + t.MPPT_PLATE_T + t.MPPT_COVER[3], t.MPPT_Z - t.MPPT_COVER[1])),
                          ("relay-12v-iso", "", (em.RM_X0, em.RM_Y0, em.RM_Z0))):
        P += bought.put(reg, None, name, at)
    return P + bought.put("estop-internal", None, "Interior E-stop", (t.EP_X + t.EP_ESTOP_DX, FACE + t.ESTOP_PLATE_T, t.EP_ESTOP_Z), plate=t.ESTOP_PLATE_T)


def mains():
    """The 120V side: the shore inlet, the four boxes with their connectors, the charger's outlet, and the inverter's inlet with its cord's ends."""
    P = []
    for name, reg, color, alpha, (kind, at, *how) in ac.shore_inlet() + ac.box("cooler outlet") + ac.charger_outlet() + ac.inverter_inlet():
        if kind == "box":
            size, axis, cutouts, holes = how
            solid, i = K.box(*at, *size), "xyz".index(axis)
            u, v = [k for k in range(3) if k != i]
            a, n, way = at[i] - 1, size[i] + 2, [k == i for k in range(3)]
            for a0, a1, b0, b1 in cutouts:
                lo, wide = [0, 0, 0], [0, 0, 0]
                lo[i], lo[u], lo[v], wide[i], wide[u], wide[v] = a, a0, b0, n, a1 - a0, b1 - b0
                solid = K.cut(solid, K.box(*lo, *wide))
            for p, q, r in holes:
                start = [0, 0, 0]
                start[i], start[u], start[v] = a, p, q
                solid = K.cut(solid, K.rod(tuple(start), tuple(map(int, way)), r, n))
        else:
            axis, r, n = how
            solid = K.rod(at, tuple(int(k == axis) for k in "xyz"), r, n)
        made = dict(make="made") if reg == "power-panel-box" else dict(make="bought", plain=True)
        P.append(Part(name, name, solid, "steel" if reg == "power-panel-box" else None, reg, color, **made, **({"alpha": alpha} if alpha else {})))
    return P


def outside():
    """The power panel's fittings: solar sockets, cooler outlet and cover, emergency stop."""
    face, P, zs = t.PWR_PANEL_FACE_Y, [], [t.PWR_PANEL_Z + v * t.PWR_PANEL_H for v in em.MC4_PAIR_VF]
    for sign, x in PV:
        for i, z in enumerate(zs, 1):
            P += bought.put("mc4-bulkhead", None, f"MC4 PV{i} ({sign})", (x, face, z), y=IN, z=UP, length=em.MC4_STUB_OUT, sign=sign)
            P += bought.put("mc4-bulkhead", None, f"MC4 PV{i} ({sign}) inner", (x, em.PP_IN_Y, z), length=em.MC4_STUB, sign=sign)
            P += bought.put("mc4-connectors", None, f"MC4 PV{i} ({sign}) inner plug", (x, em.PP_IN_Y + em.MC4_STUB, z))
            *_, (x1, y1, z1) = em.solar_cable_points(i - 1, sign)
            P += bought.put("mc4-connectors", None, f"PV cable {i} ({sign}) plug", (x1, y1, z1))
    for (x, z), (sign, _) in zip(em.PV_BUS_C, PV):
        P += bought.put("pv-busbar-2314", None, f"Solar busbar ({sign})", (x, em.PP_IN_Y, z))
    P += bought.put("cooler-ac-outlet", None, "", (em.OUTLET_X, face, em.OUTLET_Z), y=IN, z=UP) + bought.put("cooler-ac-cover", None, "WR duplex in-use cover", (em.OUTLET_X, face, em.OUTLET_Z), y=IN, z=UP)
    x, z = t.PP_ESTOP_XY
    return P + bought.put("estop-external", None, "E-stop", (t.PWR_PANEL_X + x, face, t.PWR_PANEL_Z + z), y=IN, z=UP, plate=t.PWR_PANEL_D)


def lights():
    P, top = [], t.C_HGT
    for x, y, wx, wy in em.LED_PANELS:
        along_y = wy > wx
        P += bought.put("led-strip", None, "White LED Strip (Cct F)", (x + wx / 2, y, top) if along_y else (x, y + wy / 2, top), x=OUT if along_y else E, z=DOWN, length=max(wx, wy))
    for x in t.SAFE_XS:
        P += bought.put("safelight-strip", None, "Safelight Strip (Cct D)", (x + 20, 100, top), x=OUT, z=DOWN, length=1667)
    for x, name in zip(t.PULL_SW_X, ("Pull Switch (ceiling)", "Pull Switch (ceiling) F")):
        P += bought.put("pullcord-switch", None, "", (x + 20, t.PULL_SW_YD + 20, top), title=name, cord=top - t.MSW_BOX_D - t.PULL_CORD_BOTTOM_Z)
    for name, at, axis, sign in em.pull_switch_glands():
        P += bought.put("pullswitch-glands", None, name, at, axis=tuple(sign * q for q in (E if axis == "x" else OUT)))
    return P


def drain_switches():
    """The two local switches in the corridor, on the near upper board."""
    P = []
    for pump, title in (("P-05", "S-05"), ("P-03", "S-03")):
        x, y, z = cp.DSW_X, cp.YD_NEAR + t.EQPANEL_T, cp.DSW_Z0[pump]
        P += bought.put("pump-switch-enclosure", None, "", (x, y, z), title=title, pump=pump, glands={c: (cp.dsw_gland_x(pump, c) - x, cp.DSW_CABLE_YD - y) for c in ("line", "load")})
    return P


def fan_supply():
    """Each fan's converter and output fuse on their cross-member over the solar charger, and both switches in the fascia."""
    P = []
    for c in "AB":
        P += bought.put("fan-converter", None, f"Fan {c} ", (t.FAN_CONV_X[c], FACE, t.FAN_CONV_Z))
        P += bought.put("fan-fuse-holder", None, f"Fan {c} output fuse holder (10A)", t.FAN_HOLD_AT[c])
    x, z = t.FAN_SW_AT
    return P + bought.put("fan-switches", None, "", (x, FACE + t.FAN_SW_PLATE_T, z), dx=t.FAN_SW_DX)


def fan_b_box():
    """The box on the near wall where circuit B ends and fan B's coiled cord plugs in; it stays put when the panel swings."""
    return Part("fan-b-box", "Fan B electrical box (Cct B — flex connector to fan, unplugged for swing)", K.box(em.LOADS["B"][0] - 40, 0, t.FAN_B_H - 45, 80, 60, 90), None, "", "#D8D8F0", make="bought")


def cooler():
    return bought.put("evap-cooler-mc18m", None, "Evap Cooler (Hessaire MC18M, external)", (t.EVAP_DUCT_X + t.EVAP_W / 2, -t.WALL_T - t.EVAP_D - 100, 0), x=OUT, y=(-1, 0, 0))


def solar_array():
    """The three panels on their tilt, on a stand-in frame of three rails and two posts (decision 104)."""
    th, w, long, thick, x0, y0, z0 = math.radians(t.SOLAR_TILT_DEG), t.SOLAR_PANEL_W, t.SOLAR_PANEL_L, t.SOLAR_PANEL_T, t.SOLAR_ARRAY_X, t.SOLAR_ARRAY_YD, t.SOLAR_ARRAY_Z
    up, top, span = (0, -math.sin(th), math.cos(th)), z0 + 120 + long * math.sin(th), t.SOLAR_N * w + (t.SOLAR_N - 1) * t.SOLAR_GAP
    low = (y0 - long * math.cos(th), z0 + 120)
    P = []
    for i in range(t.SOLAR_N):
        x = x0 + i * (w + t.SOLAR_GAP)
        name = f"Solar Panel {i + 1} (200W)"
        P.append(Part(name, name, K.bar([(x, y0, top), (x + w, y0, top), (x + w, *low), (x, *low)], tuple(-thick * q for q in up)), None, "solar-panel-200w", "#1B3A6B", make="bought", alpha=0.3))
    rail = lambda name, x, y, along, d, h: P.append(Part(f"{name} {x:.0f}", name, K.box(x, y, z0, along, d, h), None, "solar-mount-frame", "#B0B0B8", make="bought"))     # noqa: E731
    rail("Tilt Frame front rail", x0, low[0] - 20, span, 40, 120)
    rail("Tilt Frame back rail", x0, y0 - 20, span, 40, 60)
    for x in (x0, x0 + span - 40):
        rail("Tilt Frame back leg", x, y0 - 20, 40, 40, top - z0)
    return P


def build():
    return solar_array() + switches() + enclosure() + board() + mains() + outside() + lights() + drain_switches() + fan_supply() + cooler(), []


def swap(parts):
    out, n = bought.stand_in(parts, build()[0], "electrical_kit_def")
    return out, n, n
