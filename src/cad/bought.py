# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""bought.py — the parts the project buys, one definition each: the outer shape from the maker's drawing, found by parts.py key.

    parts += put("valve-v050fp-supply", "bv-04", "BV-04 (chem tap isolation)", (x, yd, z), z=(0, 0, 1), y=(0, 1, 0))

Each shape is drawn about its own origin (its docstring says where) and put() turns it to the axes it is given; two of x, y and z are
enough. Sizes come from tbs_constants, where each is listed with its drawing in eng-specs/. A shape function returns
[(name ending, solid, color[, how solid it looks])], so replacing one with a library part changes nothing outside this file.
"""
import math

import kernel as K
import tbs_constants as t
from part import SS, ST, Part

RED, VALVE, CLAMP, WEB = "#C0202A", "#80808A", "#55575E", "#2F5D8A"
PALLET = "#3A3A3A"
OUTLET_FACE = 6                                               # the outlet valve stands this far inside the pallet's front
Z = (0, 0, 1)


def ball_valve(swing=False):
    """1/2in PVC ball valve, SMC PVC250-8F8F-B. Origin: center of the bore; z along the pipe, y up the stem, lever along +z (open).
    `swing` adds the room the lever takes to close, a quarter turn toward -x."""
    d = t.BV_SMC250
    top, stem = d["H_TOP"] - d["HT"], (0, 1, 0)
    return [("", K.rod((0, 0, -d["L"] / 2), Z, d["D_BODY"] / 2, d["L"]), VALVE),
            (" body block", K.box(-d["BLK_W"] / 2, -d["BLK_DN"], -d["BLK_L"] / 2, d["BLK_W"], d["BLK_DN"] + d["BLK_UP"], d["BLK_L"]), VALVE),
            (" handle stem", K.rod((0, d["BLK_UP"], 0), stem, 6, top - d["BLK_UP"]), RED),
            (" handle", K.box(-d["HW"] / 2, top, -d["HW"] / 2, d["HW"], d["HT"], d["REACH"] + d["HW"] / 2), RED),
            *([(" lever swing", _swing(d, top), RED)] if swing else [])]


def _swing(d, top):
    r, h = d["REACH"], d["HW"] / 2
    return K.cut(K.rod((0, top, 0), (0, 1, 0), math.hypot(r, h), d["HT"]), K.box(h, top - 1, -2 * r, 2 * r, d["HT"] + 2, 4 * r), K.box(-2 * r, top - 1, -2 * r, 4 * r, d["HT"] + 2, 2 * r - h))


def clamp_for(od):
    """The loop clamp for a line of this outside diameter: 1/2in pipe, 3/4in pipe, 1in pipe or hose."""
    return t.LC_3225T27 if od < 24 else t.LC_3225T251 if od < 30 else t.LC_3225T34


def loop_clamp(od):
    """Cushioned loop clamp closed on a line of diameter `od`. Origin: center of the line; z along it, x along the tab, y away from
    the face the tab lies on."""
    c = clamp_for(od)
    ro, n = (od + c["H"] - c["ID"]) / 2, 24
    top = 2 * c["T"] - ro
    a0 = math.atan2(top, math.sqrt(max(ro * ro - top * top, 0)))
    end = c["L"] - c["H"] / 2
    ring = [(ro * math.cos(a), ro * math.sin(a)) for a in (a0 + (1.5 * math.pi - a0) * k / n for k in range(n + 1))]
    return [("", K.prism([(end, -ro), (end, top), *ring], -c["W"] / 2, c["W"]), CLAMP)]


def battery():
    """Renogy 100Ah Mini pack. Origin: lower corner at its back; x across it, y out from the wall, z up."""
    return [("", K.box(0, 0, 0, t.BA_PACK_W, t.BA_D, t.BA_H_HI - t.BA_H_LO), t.C_BATT)]


def battery_strap():
    """1in cam-buckle strap round one pack and the board behind it. Origin: the pack's corner on the board's back face, at mid strap;
    x across the pack, y out from the wall, z up."""
    w, d, g, s = t.BA_PACK_W, t.BA_FRONT_YD, t.BA_STRAP_T, t.BA_STRAP_W
    return [*(("", K.box(x, y, -s / 2, a, b, s), WEB) for x, y, a, b in ((-g, 0, g, d + g), (w, 0, g, d + g), (0, 0, w, g), (0, d, w, g))),
            (" cam buckle", K.box(w / 2 - 22, d + g, -s / 2 - 3, 44, 14, s + 6), "#B0B0B8")]


def cooler():
    """Hessaire MC18M evaporative cooler. Origin: lower corner; x along its depth, y along its width, z up."""
    return [("", K.box(0, 0, 0, t.EVAP_D, t.EVAP_W, t.EVAP_H), t.C_EVAP)]


def tote(liquid, clear):
    """1,000 L caged tote. Origin: lower corner of its pallet; x along its 1,200mm, z up; the outlet faces -x. `liquid` colors the bottle,
    `clear` is how solid it looks."""
    L, D, w, deck, pal, c = t.IBC_W, t.IBC_D, t.IBC_PALLET_RUNNER_W, t.IBC_PALLET_DECK_OFF, t.IBC_PALLET_H, t.IBC_CAGE_INSET
    ix, iy, r, top = t.IBC_BOTTLE_INSET_X, t.IBC_BOTTLE_INSET_Y, t.IBC_CAGE_RAIL_W / 2, t.IBC_H_1000 - t.IBC_CAGE_RAIL_W / 2
    q, z0, face, see = t.IBC_OUTLET_RECESS_W / 2, t.IBC_OUTLET_RECESS_Z0, OUTLET_FACE, max(clear, 0.5)
    arc = [math.radians(a) for a in range(0, 181, 10)]
    recess = [(D / 2 - q, z0), (D / 2 + q, z0)] + [(D / 2 + q * math.cos(a), z0 + t.IBC_OUTLET_RECESS_H - q + q * math.sin(a)) for a in arc]
    runners = (("deck", 0, 0, L, D, deck, pal - deck), ("runner -Yd", 0, 0, L, w, 0, deck), ("runner +Yd", 0, D - w, L, w, 0, deck),
               ("runner -X", 0, w, w, D - 2 * w, 0, deck), ("runner +X", L - w, w, w, D - 2 * w, 0, deck))
    rails = (("-Yd", c, c, (1, 0, 0), L), ("+Yd", c, D - c, (1, 0, 0), L), ("-X", c, c, (0, 1, 0), D), ("+X", L - c, c, (0, 1, 0), D))
    corners = ((c, c), (L - c, c), (c, D - c), (L - c, D - c))
    return [*((f" pallet {n}", K.box(x, y, z, a, b, h), PALLET) for n, x, y, a, b, z, h in runners),
            (" bottle", K.box(ix, iy, pal, L - 2 * ix, D - 2 * iy, t.IBC_BOTTLE_TOP_Z - pal), liquid, clear),
            (" outlet recess (D)", K.bar([(ix - 2, y, z) for y, z in dict.fromkeys(recess)], (2, 0, 0)), PALLET),
            (" outlet fitting DN50", K.rod((face, D / 2, t.IBC_VALVE_Z), (1, 0, 0), t.IBC_OUTLET_FIT_D / 2, ix + t.IBC_OUTLET_RECESS_DEPTH - face), ST),
            *((f" cage top rail {n}", K.rod((x, y, top), d, r, run - 2 * c), ST, see) for n, x, y, d, run in rails),
            *((f" cage corner bar {i}", K.rod((x, y, pal), Z, t.IBC_CAGE_TUBE_D / 2, top - pal), ST, see) for i, (x, y) in enumerate(corners, 1))]


def friction_pad():
    """1/4in rubber under a pallet runner. Origin: lower corner; x along the runner."""
    return [("", K.box(0, 0, 0, t.IBC_MAT_STRIP_L, t.IBC_MAT_STRIP_W, t.IBC_MAT_T), "#2B2B2B")]


def tote_cap():
    """6in fill cap with two 2in ports. Origin: its center on the bottle's top."""
    return [("", K.rod((0, 0, 0), Z, t.IBC_CAP_D / 2, t.IBC_CAP_H), "#2F6FB5")]


def breather():
    """2in pressure and vacuum vent, the part above the bottle. Origin: its center on the bottle's top."""
    return [("", K.rod((0, 0, 0), Z, t.IBC_BREATHER_HEAD_D / 2, t.IBC_BREATHER_HEAD_H), "#202020")]


ITEMS = {"valve-v050fp-supply": ball_valve, "valve-v050fp-wall": ball_valve, "valve-v050fp-corridor": ball_valve, "pipe-support-clips": loop_clamp,
         "ibc-tote-1000l": tote, "ibcf-antislip-mat": friction_pad, "ibc-top-cap": tote_cap, "ibc-breather": breather, "lifepo4-100ah": battery, "solar-stow-straps": battery_strap, "evap-cooler-mc18m": cooler}
SIZED = {"pipe-support-clips": lambda od: "pipe-support-clips" if od < 24 else "pipe-support-clips-3q"}


def put(reg, key, name, at, x=None, y=None, z=None, alpha=1.0, make="bought", **size):
    """[Part] of one bought item, its origin at `at` and its axes along the unit vectors given. Without a key, each part's name is its key."""
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    if x is y is z is None:
        x, y = (1, 0, 0), (0, 1, 0)
    x, y, z = x or cross(y, z), y or cross(z, x), z or cross(x, y)
    m = [[a[i] for a in (x, y, z)] for i in range(3)]
    own = SIZED[reg](**size) if reg in SIZED else reg
    return [Part(key + (f"-{n}" if n else "") if key else name + end, name + end, K.place(body, m, (0, 0, 0), at), None, own, color, make=make, alpha=see[0] if see else alpha, plain=True)
            for n, (end, body, color, *see) in enumerate(ITEMS[reg](**size))]
