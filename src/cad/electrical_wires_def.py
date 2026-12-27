# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_wires_def.py — every electrical cable in place, with its lugs and clips: the board's own wiring, the circuits to the fans, lights
and pumps, the solar cables and the cooler's cord. The points each one runs through are the electrical model's; the 2D sheets draw the same.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. A part's key is its name.
"""
import borrow                                               # noqa: F401  (first: the two modules below hold where the cables run)
import generate_electrical_model as em
import generate_pinhole_water_panel as pw
import tbs_draw as draw

import bought
import kernel as K
import tbs_constants as t
from bought_electric import flag_lug, lug, standing_lug
from part import PLY, Part
from route import Route, coil

CLIP, OUT = "#55575e", (0, 1, 0)
GRAY, GREEN = "#9AA0A6", "#2D7A2D"

# What each of the board's cables is cut from (parts.py keys), and the bend it is laid with where that is not one outside diameter
STOCK = {**dict.fromkeys(("main feed", "battery +", "contactor out"), "battery-cable-2-0-red"), "battery -": "battery-cable-2-0-black", "bond": "ground-wire-4awg",
         **dict.fromkeys(("inverter +", "inverter link", "inverter out"), "inverter-feed-8awg-red"), "inverter -": "inverter-feed-8awg-black",
         **dict.fromkeys(("PV + in", "PV + out", "PV -"), "pv-wire-10awg"), **dict.fromkeys(("shore +", "shore -"), "shore-charger"), "120V": "ufb-cable-14-2", "shore AC": "ufb-cable-14-2", "AC cord": "inverter-cord",
         **dict.fromkeys(("charge +", "charge link", "fuse feed"), "charge-cable-6awg-red"), **dict.fromkeys(("charge -", "5026 -"), "charge-cable-6awg-black"),
         **dict.fromkeys(("estop trip", "estop link"), "estop-cable-14-2"), "control": "ml-rbs-contactor", "coil ground": "wire-12awg-blk", "mppt ground": "mppt-ground-wire",
         **dict.fromkeys(("A fuse +", "B fuse +"), "fan-fuse-holder"), **dict.fromkeys(("fan switches", "fan B switch"), "switch-loop-cable"),
         **dict.fromkeys(("A in -", "B in -", "A link", "B link", "A out -", "B out -", "A -", "B -", "D -", "F -", "C -", "relay ground"), "wire-12awg-blk")}
BEND = {**{k: 2 * em.EP_WIRES[k][3] for k in em.FAN_SUP_WIRES},
        **dict.fromkeys(("shore +", "shore -"), 3 * em.SHORE_LEAD_R), **dict.fromkeys(("D feed", "F feed"), em.CCT_BEND), **dict.fromkeys(("A -", "B -", "D -", "F -", "relay ground"), em.RET_BEND),
        **dict.fromkeys(("charge +", "charge link", "fuse feed", "charge -"), 2.5 * em.CHG_LINE_R), "bond": 12, "mppt ground": 3 * em.GND_R, **dict.fromkeys(("battery +", "contactor out", "battery -"), 300)}
IN_CIRCUIT = ("A out", "B out", "D", "F", "pump feed")                                    # drawn as the first stretch of a circuit


def cable(name, pts, r, reg, color, bend=0):
    return Route(name, name, pts, 2 * r, reg, color, bend).parts()


def clips(name, pts, **kw):
    """The P-clips along a cable and the ply blocks under those that stand off their backing."""
    P = []
    for (at, size), block in draw.clip_spots(pts, **kw):
        P.append(Part(f"{name} P-clip", f"{name} P-clip", K.box(*at, *size), None, "conduit-support-clips", CLIP, make="bought", plain=True))
        if block:
            under = f"{name} P-clip shim block (ply offcut)"
            P.append(Part(under, under, K.box(*block[0], *block[1]), "plywood", "", PLY))
    return P


def crimp(name, shape, at, x, z=(0, 0, 1), reg="ring-term-8-12awg"):
    """A lug put in place: `shape` is one of bought_electric's, z off the face it lies on, x toward its wire."""
    return bought.put(reg, None, name, at, x=x, z=z, shape=shape)


def board():
    """The cables that start and end at the panel."""
    P = []
    for key, (name, _, _, r, color) in em.EP_WIRES.items():
        if key not in IN_CIRCUIT:
            P += cable(name, em.wire_points(key), r, STOCK.get(key, "wire-12awg-red"), color, BEND.get(key, 0))
    lip = em.EP_PLY_X0 + t.EQPANEL_T
    for key, c, axis in em.EP_CLIPS:
        step = [10 * (k == axis) for k in "xyz"]
        P += clips(em.EP_WIRES[key][0].split(" (")[0], [[a - b for a, b in zip(c, step)], [a + b for a, b in zip(c, step)]], spacing=20, r=em.EP_WIRES[key][3], foot=1,
                   face=(lambda _: (0, lip)) if em.on_lip(key, c, axis) else em.wall_backing)
    return P


def board_lugs():
    P, face = [], em._FBLK_FACE
    for tag, (x, _, z), (axis, sign), r, post in em.terminal_lands():
        name, at = f"5026 ring terminal ({tag})", (x, face, z)
        P += crimp(name, flag_lug(r, post), at, (0, 0, sign), OUT) if axis == "z" else crimp(name, standing_lug(r, post + 2.4), at, (1, 0, 0), OUT)
    for key, tag, k, first, post, up in em.BAR_LANDS:
        r, pts = em.EP_WIRES[key][3], em.wire_points(key)
        a, b = (pts[0], pts[1]) if first else (pts[-1], pts[-2])
        i = max(range(3), key=lambda j: abs(b[j] - a[j]))
        way = tuple((1 if b[i] > a[i] else -1) * (j == i) for j in range(3))
        x, y, z = em.bus_stud(tag, k)
        name, ring = f"Lug: {key} on the ({tag}) busbar", max(post + 3, r + 1)
        P += crimp(name, standing_lug(r, ring, max(9, 2.2 * r)), (x, y + up, z), (1, 0, 0), OUT) if way[1] else crimp(name, lug(r, ring, off=r, start=post + 3), (x, y + up, z), way, OUT)
    c = em.CHG_LINE_R
    P += crimp("Lug: charge line on the contactor", lug(c, 7, 1.8, off=em.CONTACTOR_STUDS[0][2] - em.CHG_LUG_Z, start=em.CHG_LUG_TONGUE, barrel=em.CHG_LUG_BARREL), (*em.CONTACTOR_STUDS[0][:2], em.CHG_LUG_Z), (*em.CHG_LUG_WAY, 0), reg="dc-lug-6awg-3-8")
    r = em.CABLE_2_0_R
    for tag, (x, y, z), (dx, dy) in em.BATTERY_LUGS:
        up = tag.startswith("contactor")
        P += crimp(f"Lug: {tag}", lug(r, 11, 2.4, off=-r + 2.4 if up else r, start=12, barrel=26), (x, y, z + r - 2.4 if up else z - r), (dx, dy, 0), reg="dc-lug-2-0-5-16")
    x, y, z = em.BOND_LUG
    P += crimp("Lug: bond on the container wall", lug(5, 6.1, off=em.BOND_FOOT[1], start=6, barrel=x - 6 - em.BOND_FOOT[0]), (x, y, z), (-1, 0, 0), OUT, "bonding-lug")
    return P


def solar():
    """The six cables from the array, the pigtails behind the power panel, and the lugs on the two solar busbars."""
    P, turn, ring = [], t.PV_CABLE_OD, t.RING8_D / 2
    for pole, (sym, bx, color) in enumerate((("+", em._MC4P_X, GREEN), ("-", em._MC4M_X, GRAY))):
        for i, vf in enumerate(em.MC4_PAIR_VF):
            z, screw = t.PWR_PANEL_Z + vf * t.PWR_PANEL_H, em.PV_PIGTAIL_SCREW[pole][i]
            out, (ex, ey, ez) = em.PP_IN_Y + em.MC4_STUB + t.PV_PLUG_L, em.pv_bus_end(pole, screw)
            deep, lane = out + turn, ex + turn
            P += cable(f"PV{sym} pigtail {i + 1} (MC4 -> {sym} busbar)", [(bx, out, z), (bx, deep, z), (lane, deep, ez), (lane, ey, ez), (ex, ey, ez)], em.PV_LINE_R, "pv-wire-10awg", color)
            P += cable(f"PV cable {i + 1} ({sym}) (panel -> power panel)", em.solar_cable_points(i, sym), turn / 2, "pv-cable-10awg", GREEN if sym == "+" else "#1A1A1A", 4 * turn)
        for tag, i in [(f"PV{k + 1}", n) for k, n in enumerate(em.PV_PIGTAIL_SCREW[pole])] + [("feed", 0)]:
            P += crimp(f"Lug: solar {sym} {tag}", lug(em.PV_LINE_R, ring, off=em.PV_LINE_R, start=ring, barrel=em.PV_LUG_REACH - ring, wall=0.2), em.pv_bus_screw(pole, i), (1, 0, 0), OUT)
    return P


def relay_coils():
    """The one cable from the relays to the pull switches, and the jumper between the two switch boxes."""
    P = []
    for name, pts in em.relay_coil_points().items():
        P += cable(name, pts, t.SWITCH_LOOP_CABLE_OD / 2, "switch-loop-cable", "#6B7280", 6) + clips("Pull-switch loop", pts[2:5], r=t.SWITCH_LOOP_CABLE_OD / 2)
    return P + cable("Pull-switch jumper (18/4 cut from the loop roll, D box -> F box)", em.pull_switch_jumper_points(), t.SWITCH_LOOP_CABLE_OD / 2, "switch-loop-cable", "#6B7280", 4.4)


def circuits(phased=False):
    """Fans (A, B) and lights (F, D), from the fuse box through the trunk, and the coiled cord across to fan B. `phased` = circuit A in the two
    lengths the build order puts in."""
    P = []
    for c in "AB":
        color, what = em.CCT[c][:2]
        pts = em._run_points(c, em.LOADS[c])
        if phased and c == "A":
            half = em.run_phases(c, em.LOADS[c])
            pts = half["trunk"]
            P += cable(f"Circuit {c} riser drop ({what})", half["riser"], em.CCT_WIRE_R, "wire-12awg-red", color, em.CCT_BEND)
        P += cable(f"Circuit {c} ({what})", pts, em.CCT_WIRE_R, "wire-12awg-red", color, em.CCT_BEND) + clips(f"Circuit {c}", em.off_trunk(pts, em.LOADS[c]), r=em.CCT_WIRE_R)
    for c, ends in (("F", em.LED_ENDS), ("D", em.SAFE_ENDS)):
        runs, clipped = em.light_runs(c, ends)
        for name, pts, bend in runs:
            P += cable(name, pts, em.CCT_WIRE_R, "wire-12awg-red", em.CCT[c][0], bend or 0)
        for pts in clipped:
            P += clips(f"Circuit {c} drop", pts, r=em.CCT_WIRE_R)
    return P + coil("Fan B coiled cord (box -> fan, Cct B)", em.fan_b_flex_points(), 5, "coiled-cable-16awg", em.CCT["B"][0])


def pumps(phased=False):
    """The pumps' cables on both plumbing panels, and the block they branch from. `phased` = the feed in the two lengths the build order puts in."""
    P, held = [], pw.pump_clips()
    for run, pts in pw.pump_routes().items():
        name, clip = pw.PUMP_RUN_NAMES[run]
        r = em.PUMP_FEED_R if run == "feed" else pw.PUMP_WIRE_R
        stock = "pump-cable-14-4" if run in ("feed", "branch P-04") else "water-wire-14awg"      # P-04's two wires are cores of the feed's cable
        lengths = {pw.FEED_PART_NAMES[k]: q for k, q in pw.feed_parts().items()} if phased and run == "feed" else {name: pts}
        for name, pts in lengths.items():
            P += cable(name, pts, r, stock, t.C_CCT_C1, em.PUMP_FEED_BEND if run == "feed" else 0)
        P += clips(clip, held[run][0], avoid=held[run][1], r=r)
    x, y, z, w, d, h = pw.dist_block_box()
    return P + bought.put("pump-dist-block", None, "12V distribution block (Cct C, rear)", (x, y, z), w=w, d=d, h=h)


def cooler_cord():
    return coil("Cct E cooler cord (panel GFCI -> cooler, flexible)", em.cooler_cord_points(), 5, "evap-cooler-mc18m", "#E8884A")


def build(phased=False):
    return board() + board_lugs() + solar() + relay_coils() + circuits(phased) + pumps(phased) + cooler_cord(), []


def swap(parts):
    phased = any(p["name"] == pw.FEED_PART_NAMES["ep_link"] for p in parts)      # the construction model
    out, n = bought.stand_in(parts, build(phased)[0], "electrical_wires_def")
    return out, n, n
