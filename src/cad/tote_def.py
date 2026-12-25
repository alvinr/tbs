# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""tote_def.py — the four caged totes in place, on their friction pads, each with its top cap and breather. The shapes are bought.py's.

IBC-1 and IBC-2 (Blue) stand on IBC-3 (Brown) and IBC-4 (Waste). Every part's key is its name and starts with the tote's name.
"""
import math

import bought as B
import kernel as K
import tbs_constants as t

LOW, HIGH = t.IBC_Z0_BOT, t.IBC_Z0_TOP
TOTES = [("IBC Brown (developer)", t.BROWN_IBC_Y, LOW, "#6B4A2E"), ("IBC Blue #1", t.BLUE_IBC_Y, HIGH, "#2E6DB4"),     # name, lower Yd, base Z, liquid
         ("IBC Waste", t.WASTE_IBC_Y, LOW, "#777777"), ("IBC Blue #2", t.IBC_FAR_Y, HIGH, "#2E6DB4")]


def totes(alpha=0.55):
    P = []
    for name, y, z, liquid in TOTES:
        for side, y0 in (("-Yd", y), ("+Yd", y + t.IBC_D - t.IBC_MAT_STRIP_W)):
            for i, x in enumerate(t.IBC_MAT_PAD_XS, 1):
                P += B.put("ibcf-antislip-mat", None, f"{name} friction mat pad {side} {i}", (t.IBC_COL_X + x, y0, z - t.IBC_MAT_T))
        P += B.put("ibc-tote-1000l", None, name, (t.IBC_COL_X, y, z), liquid=liquid, clear=alpha)
    return P


def caps():
    """Both ports of every cap carry a line, so none is plugged; the breather stands on the wall side of the cap."""
    P = []
    for name, y, z, _ in TOTES:
        x, yc, out = t.IBC_COL_X + t.IBC_W / 2, y + t.IBC_D / 2, -1 if y < t.IBC_FAR_Y else 1
        P += B.put("ibc-top-cap", None, f"{name} top cap (Cary 26WA34)", (x, yc, z + t.IBC_BOTTLE_TOP_Z))
        P += B.put("ibc-breather", None, f"{name} breather (CPP HMVMN20MM027)", (x, yc + out * t.IBC_BREATHER_OFF, z + t.IBC_BOTTLE_TOP_Z))
    return P


def swap(parts):
    """The totes a model shows, each part exchanged for its definition where it stands; a model's own paint and see-through stay."""
    new = {p.name: p for p in totes() + caps()}
    out, came = [], 0
    for p in parts:
        q = p["solid"] and new.get(p["name"])
        if q:
            a, b = ([v for c in K.bounds(s) for v in c] for s in (p["solid"], q.solid))
            if max(map(abs, map(float.__sub__, a, b))) > 0.1 or not math.isclose(K.volume(p["solid"]), K.volume(q.solid), rel_tol=0.001):
                raise RuntimeError(f"{q.name} is not where, or not what, the model has it")
            p, came = p | {"solid": q.solid, "comp": q.reg}, came + 1
        out.append(p)
    return out, came, came
