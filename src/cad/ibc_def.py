# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_def.py — the IBC tote frame and everything that holds the four totes, defined once: the corridor frame with its feet and
sub-plate, the front retaining bars with their cleats and wall hangers, the lash rings, end-wall D-rings and straps, the
rear-panel brackets, the two walkway arms that bolt to the front uprights, and every weld on them.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. Keys carry the side
(n = near the pinhole wall, f = far) and, on the uprights, front or back (f, b): "up-nf" is the near front upright.
"""
import math

import borrow                                               # first: it records what the model builders below draw
import generate_corridor_water_panel as cp
import ibc_frame_cutlist as cl
import kernel as K
import tbs_constants as t
from part import CATALOG, PLY, RHO, ST, Joint, Part, build as _drilled, tube     # noqa: F401  (the viewer reads RHO here)

S, T = t.IBC_FRAME_RHS, t.IBC_FRAME_T
FX, BX, YN, YF, TOP = cp.FRONT_X, cp.BACK_X, cp.YD_NEAR, cp.YD_FAR, cp.TOP_Z
PT, FT, BASE = t.FLOOR_PLATE_T, t.IBC_FOOT_PLATE_T, cp.FRAME_BASE_Z
UPS = {"nf": (FX, YN), "ff": (FX, YF - S), "nb": (BX, YN), "fb": (BX, YF - S)}   # lower corner of each upright
BAR_X, BAR_D, BAR_H = t.IBC_FRONT_BAR_X, t.IBC_FRONT_BAR_D, t.IBC_FRONT_BAR_W
LT, PK, HT = t.IBC_BC_CLEAT_T, t.IBC_BAR_PACKER_T, t.IBC_WH_HANGER_T
HX0 = BAR_X + BAR_D - cl.WH_PLATE_W                       # hanger plate's −X edge; its +X edge is flush with the bar's back
WX = HX0 + cl.WH_PLATE_W / 2                              # wall-bolt line
BP = t.IBC_WH_BACKING_T
W = t.IBC_WELD_LEG
HOLE = cl.HOLE_CLR
FEET = {k: (ux + S / 2 + (t.IBC_FRONT_FOOT_DX if k[1] == "f" else 0), YN if k[0] == "n" else YF - t.IBC_FOOT_PLATE_D,
            YN + t.IBC_FOOT_PLATE_D - t.IBC_FOOT_BOLT_EDGE if k[0] == "n" else YF - t.IBC_FOOT_PLATE_D + t.IBC_FOOT_BOLT_EDGE)
        for k, (ux, _) in UPS.items()}                     # center X, lower Yd, bolt-row Yd
SUB_X0 = min(f[0] for f in FEET.values()) - t.IBC_FOOT_PLATE / 2
SUB_X1 = max(f[0] for f in FEET.values()) + t.IBC_FOOT_PLATE / 2 + cl.SUBPLATE_TAIL
EP, EPW = t.IBC_CJ_PLATE_T, t.IBC_CJ_PLATE_W
EP_Z0, EP_Z1 = t.RWK_ARM_TOP - t.IBC_CJ_PLATE_DROP, t.RWK_ARM_TOP - t.IBC_CJ_PLATE_DROP + t.RWK_J6_EP_H
RING_OUT = t.LT_STAY_RING_H - t.LT_STAY_RING_ROD          # straight leg → far rod, between rod centers
LASH_Z = t.IBC_LASH_RING_BAR_Z + BAR_H / 2
LEG_X = BAR_X - t.LT_STAY_RING_BASE_H / 2                 # a lash ring's straight leg, in its clip
RP1_DOWN = 25                                              # RP1 hole, from the rear-panel bracket's top (Plate 5)
WASHER, SPLIT, NUT = "91166A290", "91202A246", "90591A181"
CATALOG.setdefault("90031A201", dict(kind="flat", d=t.WS8_D, L=t.WS8_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))
CATALOG.setdefault("92485A705", dict(kind="flat", d=t.SP2_SCREW_D, L=t.SP2_SCREW_L, head_d=t.SP2_SCREW_HEAD_D, head_h=t.SP2_SCREW_HEAD_H, key=4))
SP_X, SP_Z = next(b for b in next(q for q in cp.support_board_specs() if q["side"] == "near")["brackets"] if b[1] > 0)[::2]   # near front post: its lower side-board bracket
WELD, SKIN, STRAP, DARK = "#C04040", "#C9C9C9", "#D08A20", "#9098A0"


def fillet(p, u, v, run, leg):
    """Weld in the corner at p: legs along the unit vectors u and v, `run` = where it goes."""
    return K.bar([p, tuple(a + b * leg for a, b in zip(p, u)), tuple(a + b * leg for a, b in zip(p, v))], run)


def end_weld(axis, e, s, rail, post, leg):
    """Weld around the end of a rail that butts a post. axis: the rail's (0 X, 1 Yd); e: the post's face; s: which way the rail
    leaves it; rail and post: (across min, across max, up min, up max). A side where the rail is flush with the post has no
    corner for a fillet, so it gets a flat band over the joint."""
    P = (lambda a, u, z: (a, u, z)) if axis == 0 else (lambda a, u, z: (u, a, z))
    u0, u1, z0, z1 = rail
    out = []
    for at, d, lim in ((u0, -1, u0 - post[0]), (u1, 1, post[1] - u1)):
        if lim >= leg:
            out.append(fillet(P(e, at, z0), P(s, 0, 0), P(0, d, 0), (0, 0, z1 - z0), leg))
        else:
            out.append(K.bar([P(e - leg, at, z0), P(e + leg, at, z0), P(e + leg, at + 0.3 * d, z0), P(e - leg, at + 0.3 * d, z0)], (0, 0, z1 - z0)))
    for at, d, lim in ((z0, -1, z0 - post[2]), (z1, 1, post[3] - z1)):
        if lim >= leg:
            out.append(fillet(P(e, u0, at), P(s, 0, 0), (0, 0, d), P(0, u1 - u0, 0), leg))
        elif d > 0:
            out.append(K.bar([P(e - leg, u0, at), P(e + leg, u0, at), P(e + leg, u0, at + 0.3), P(e - leg, u0, at + 0.3)], P(0, u1 - u0, 0)))
    return K.join(*out)


def d_ring(to_world):
    """3028T31 ring: its rod along the ring's center line, straight leg on v = 0, half a circle at the top."""
    r = t.LT_STAY_RING_ROD
    w, top = (t.LT_STAY_RING_W - r) / 2, RING_OUT
    runs = []
    for s in (-1, 1):
        for bend, pts in ((t.LT_STAY_RING_CORNER_R, ((0, 0), (s * w, 0), (s * w, top - w))), (w * 0.999, ((s * w, top - w - 1), (s * w, top), (0, top)))):
            runs.append(K.hose([to_world(*p) for p in pts], r / 2, bend))
    return K.join(*runs)


def side_wall(face, out, x0=4400, x1=t.C_LEN):
    """Corrugated side wall with an inner flat on the wall-bolt line. face: its inside Yd; out: −1 at the pinhole wall, +1 at the far wall."""
    s, d, crest, web, valley = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_CORR_CREST, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY
    pitch, pts = crest + valley + 2 * web, []
    for k in range(-2, 6):
        c = WX + k * pitch
        pts += [(c - crest / 2, 0), (c + crest / 2, 0), (c + crest / 2 + web, d - s), (c + crest / 2 + web + valley, d - s)]
    sheet = [(x, face + out * y) for x, y in pts] + [(x, face + out * (y + s)) for x, y in reversed(pts)]
    return K.cut(K.prism(sheet, 0, t.C_HGT), K.box(0, face - 50, -1, x0, 100, t.C_HGT + 2), K.box(x1, face - 50, -1, 2000, 100, t.C_HGT + 2))


def frame(add):
    for k, (x, y) in UPS.items():
        add(f"up-{k}", "Frame upright", tube(x, y, BASE, TOP - BASE, S, S, T, "z"), "steel", "ibcf-rhs", ST)
    for ring, z in (("bot", BASE), ("top", TOP - S)):
        for k, x in (("f", FX), ("b", BX)):
            if (ring, k) == ("bot", "f"):                  # narrowed so that it runs between the front feet's bolts
                w, h = t.IBC_FRONT_RAIL_W, t.IBC_FRONT_RAIL_H
                add("rail-bot-y-f", "Front bottom rail", K.box(cp.FRONT_RAIL_CX - w / 2, cp.RAIL_YD_Y0, z, w, cp.RAIL_YD_L, h), "steel", "ibcf-front-rail", ST)
            else:
                add(f"rail-{ring}-y-{k}", "Frame rail (Yd)", tube(x, cp.RAIL_YD_Y0, z, cp.RAIL_YD_L, S, S, T, "y"), "steel", "ibcf-rhs", ST)
        for k, y in (("n", YN), ("f", YF - S)):
            add(f"rail-{ring}-x-{k}", "Frame rail (X)", tube(cp.RAIL_X_X0, y, z, cp.RAIL_X_L, S, S, T, "x"), "steel", "ibcf-rhs", ST)
    add("sub", "Floor-anchor sub-plate", K.box(SUB_X0, YN, 0, SUB_X1 - SUB_X0, YF - YN, PT), "steel", "ibcf-floor-plate", ST)
    for k, (cx, y0, _) in FEET.items():
        add(f"foot-{k}", "Foot plate", K.box(cx - t.IBC_FOOT_PLATE / 2, y0, PT, t.IBC_FOOT_PLATE, t.IBC_FOOT_PLATE_D, FT), "steel", "ibcf-feet", "#BCBCC4")


def brackets(add):
    """Rear-panel brackets: one length of angle each, a leg on the back upright and the upstand behind the panel."""
    L, a, h, x = t.STEEL_ANGLE_LEG, t.STEEL_ANGLE_T, cl.REAR_BRK_H, BX + cp.EQT
    for side, py, s, zs in (("n", YN + S, 1, cp.SHIRT_CLEAT_Z), ("f", YF - S, -1, cp.SHIRT_CLEAT_Z_FAR)):
        for i, z in enumerate(zs, 1):
            z0 = z + cp.SHIRT_CLEAT_H / 2 - h / 2
            pts = [(x, py), (x + L, py), (x + L, py + s * a), (x + a, py + s * a), (x + a, py + s * L), (x, py + s * L)]
            add(f"rpb-{side}-{i}", "Rear-panel bracket", K.prism(pts, z0, h), "steel", "corridor-panel-brackets", ST)
            q = W["W7"]
            add(f"w7-{side}-{i}", "Weld W7", K.join(fillet((x + L, py, z0), (1, 0, 0), (0, s, 0), (0, 0, h), q), fillet((x, py, z0), (-1, 0, 0), (0, s, 0), (0, 0, h), q)),
                "steel", "", WELD, make="weld")


def bar_z(i):
    return t.IBC_BAR_ZS[i - 1]


def wh_z(i):
    """The two wall-bolt heights of bar i, and its hanger plates' bottom and top."""
    lo, hi = bar_z(i) - cl.WH_BOLT_BELOW, bar_z(i) + BAR_H + cl.WH_BOLT_ABOVE
    return lo, hi, lo - cl.WH_EDGE, hi + cl.WH_EDGE


def restraint(add):
    fp_h = BAR_H + LT
    for side, up, wall, into in (("n", YN, 0, 1), ("f", YF, t.C_WID, -1)):          # `into`: from the wall toward the corridor
        band = lambda a, b: (min(a, b), abs(b - a))                                # noqa: E731
        plate = wall + into * HT
        for i in range(1, 5):
            z, k = bar_z(i), f"{side}-{i}"
            y0, n = band(plate, up)
            add(f"bar-{k}", "Front retaining bar", tube(BAR_X, y0, z, n, BAR_D, BAR_H, t.IBC_FRONT_BAR_T, "y"), "steel", "ibcf-front-bar-rhs", "#A4A9B4")
            y0, n = band(up, up - into * t.IBC_BC_CLEAT_LEN)
            add(f"bc-leg-{k}", "Bar cleat leg", K.box(BAR_X, y0, z - LT, BAR_D, n, LT), "steel", "ibcf-bar-cleat-leg", ST)
            y0, n = band(up + into * S, up - into * t.IBC_BC_CLEAT_LEN)
            add(f"bc-fp-{k}", "Bar cleat front plate", K.box(BAR_X - LT, y0, z - LT, LT, n, fp_h), "steel", "ibcf-bar-cleat", ST)
            y0, n = band(up, up + into * S)
            add(f"bc-pk-{k}", "Bar cleat packer", K.box(BAR_X, y0, z - LT, PK, S, fp_h), "steel", "ibcf-bar-packer", "#8E98A8")
            q = W["W3"]
            add(f"w3-{k}", "Weld W3", K.join(fillet((FX, y0, z + BAR_H), (-1, 0, 0), (0, 0, 1), (0, S, 0), q), fillet((FX, y0, z - LT), (-1, 0, 0), (0, 0, -1), (0, S, 0), q)),
                "steel", "", WELD, make="weld")
            lo, hi, p0, p1 = wh_z(i)
            y0, n = band(wall, plate)
            add(f"wh-plate-{k}", "Wall hanger plate", K.box(HX0, y0, p0, cl.WH_PLATE_W, HT, p1 - p0), "steel", "ibcf-hangers", ST)
            y0, n = band(plate, plate + into * t.IBC_WH_CLEAT_LEN)
            add(f"wh-leg-{k}", "Wall hanger L-leg", K.box(BAR_X, y0, z - LT, BAR_D, n, LT), "steel", "ibcf-bar-cleat-leg", ST)
            add(f"wh-fp-{k}", "Wall hanger L-front plate", K.box(BAR_X - LT, y0, z - LT, LT, n, fp_h), "steel", "ibcf-bar-cleat", ST)
            q, v = W["W5"], (0, into, 0)
            add(f"w5-{k}", "Weld W5", K.join(fillet((BAR_X - LT, plate, z - LT), (-1, 0, 0), v, (0, 0, fp_h), q),
                                              fillet((BAR_X - LT, plate, z - LT), (0, 0, -1), v, (LT + BAR_D, 0, 0), q)), "steel", "", WELD, make="weld")
            out = wall - into * t.WALL_T
            y0, n = band(out, out - into * BP)
            add(f"wh-back-{k}", "Exterior backing plate", K.box(WX - t.IBC_WH_BACKING_W / 2, y0, p0, t.IBC_WH_BACKING_W, BP, p1 - p0), "steel", "ibcf-wall-backing", ST)
            for e, bz in (("lo", lo), ("hi", hi)):
                add(f"wh-sleeve-{k}-{e}", "Wall-bolt crush sleeve", sleeve((WX, out, bz), (0, into, 0), t.WALL_SLEEVE_OD, t.WALL_SLEEVE_ID, t.WALL_SLEEVE_L), "steel", "ibc-wall-sleeve", "#D0D0D8")


def sleeve(p, d, od, bore, n):
    return K.cut(K.rod(p, d, od / 2, n), K.rod(tuple(a - b for a, b in zip(p, d)), d, bore / 2, n + 2))


def lashing(add, pulled):
    """Lash rings on the top tier's lower bar, the four straps and their end-wall D-rings. pulled: the lash rings stand up, as a
    strap holds them; otherwise they hang down from their clips."""
    bh, bl, bw, q = t.LT_STAY_RING_BASE_H, t.LT_STAY_RING_BASE_L, t.LT_STAY_RING_BASE_W, W["W4"]
    up = 1 if pulled else -1
    ring = d_ring(lambda u, v: (LEG_X, u, LASH_Z + up * v))
    for i, yd in enumerate(t.IBC_LASH_RING_YDS, 1):
        y0, z0 = yd - bl / 2, LASH_Z - bw / 2
        add(f"lash-clip-{i}", "Lash ring clip 3028T31", K.box(BAR_X - bh, y0, z0, bh, bl, bw), None, "ibcf-dring", "#8C96A6", make="bought")
        add(f"lash-ring-{i}", "Lash ring 3028T31", K.shift(ring, (0, yd, 0)), None, "ibcf-dring", "#8C96A6", make="bought", moves=True)
        o = (-1, 0, 0)
        add(f"w4-{i}", "Weld W4", K.join(fillet((BAR_X, y0, z0), o, (0, -1, 0), (0, 0, bw), q), fillet((BAR_X, y0 + bl, z0), o, (0, 1, 0), (0, 0, bw), q),
                                         fillet((BAR_X, y0, z0), o, (0, 0, -1), (0, bl, 0), q), fillet((BAR_X, y0, z0 + bw), o, (0, 0, 1), (0, bl, 0), q)), "steel", "", WELD, make="weld")
    x_leg = t.C_LEN - t.IBC_ENDWALL_PLATE_T - bh / 2
    ring = d_ring(lambda u, v: (x_leg - v, 0, u))
    pw, ph, pt, ew, et = t.IBC_ENDWALL_PLATE_W, t.IBC_ENDWALL_PLATE_H, t.IBC_ENDWALL_PLATE_T, t.IBC_ENDWALL_BACKING_W, t.IBC_ENDWALL_BACKING_T
    for i, yd in enumerate(t.IBC_ENDWALL_DRING_YDS, 1):
        z, xm = t.ibc_endwall_ring_z(yd), t.ibc_endwall_ring_x(yd)
        add(f"dr-clip-{i}", "End-wall D-ring clip 3028T31", K.box(xm - bh, yd - bw / 2, z - bl / 2, bh, bw, bl), None, "ibcf-dring", "#8C96A6", make="bought")
        add(f"dr-ring-{i}", "End-wall D-ring 3028T31", K.shift(ring, (0, yd, z)), None, "ibcf-dring", "#8C96A6", make="bought", moves=True)
        add(f"dr-plate-{i}", "End-wall D-ring inside plate", K.box(xm, yd - pw / 2, z - ph / 2, pt, pw, ph), "steel", "ibcf-endwall-plate", ST)
        o, u0, v0 = (-1, 0, 0), yd - bw / 2, z - bl / 2
        add(f"w4e-{i}", "Clip weld", K.join(*(fillet((xm, y, v0), o, (0, s, 0), (0, 0, bl), q) for y, s in ((u0, -1), (u0 + bw, 1))),
                                            *(fillet((xm, u0, zz), o, (0, 0, s), (0, bw, 0), q) for zz, s in ((v0, -1), (v0 + bl, 1)))), "steel", "", WELD, make="weld")
        ey0 = min(max(yd - ew / 2, 0), t.C_WID - ew)       # kept on the end wall, clear of the corner post
        add(f"dr-back-{i}", "End-wall D-ring backing plate", K.box(t.C_LEN + t.END_WALL_T, ey0, z - ph / 2, et, ew, ph), "steel", "ibcf-endwall-backing", ST)
        for e, s in (("lo", -1), ("hi", 1)):
            add(f"dr-sleeve-{i}-{e}", "End-wall crush sleeve", sleeve((t.C_LEN + t.END_WALL_T, yd, z + s * t.IBC_ENDWALL_BOLT_DZ), (-1, 0, 0), t.WALL_SLEEVE_OD, t.WALL_SLEEVE_ID, t.IBC_ENDWALL_SLEEVE_L),
                "steel", "ibc-wall-sleeve", "#D0D0D8")
    if pulled:
        for i, (fyd, ryd) in enumerate(t.IBC_STRAP_PAIRS, 1):
            add(f"strap-{i}", "Ratchet strap 2in", strap(fyd, ryd), None, "ibcf-strap", STRAP, make="bought")


def strap_path(fyd, ryd):
    """ibc_strap_path(), from the lash ring's rod instead of the clip's middle."""
    return [(LEG_X, fyd, LASH_Z + RING_OUT), *t.ibc_strap_path(fyd, ryd)[1:]]


def strap(fyd, ryd):
    pts, w, h = strap_path(fyd, ryd), t.IBC_STRAP_W / 2, t.IBC_STRAP_T
    out = 1 if ryd > pts[3][1] else -1
    runs = []
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        n = (-1, 0, 0) if k < 2 else (0, 0, 1) if k == 2 else (0, out, 0)
        d = [q - p for p, q in zip(a, b)]
        c = (n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0])
        size = math.hypot(*c)
        c = [q / size * w for q in c]
        runs.append(K.bar([tuple(p + s * q for p, q in zip(e, c)) for e, s in ((a, -1), (a, 1), (b, 1), (b, -1))], tuple(q * h for q in n)))
    return K.join(*runs)


def welds(add):
    """W1 at the ends of the seven tube rails, W9 at the narrow front rail's, W2 around each upright's foot."""
    q = W["W1"]
    for ring, z in (("bot", BASE), ("top", TOP - S)):
        for k, x in (("f", FX), ("b", BX)):
            narrow = (ring, k) == ("bot", "f")
            w, h = (t.IBC_FRONT_RAIL_W, t.IBC_FRONT_RAIL_H) if narrow else (S, S)
            x0 = cp.FRONT_RAIL_CX - w / 2 if narrow else x
            for e, y, s in (("n", YN + S, 1), ("f", YF - S, -1)):
                add(f"{'w9' if narrow else 'w1'}-{ring}-y-{k}{e}", f"Weld {'W9' if narrow else 'W1'}", end_weld(1, y, s, (x0, x0 + w, z, z + h), (x, x + S, BASE, TOP), W["W9"] if narrow else q),
                    "steel", "", WELD, make="weld")
        for k, y in (("n", YN), ("f", YF - S)):
            for e, x, s in (("f", FX + S, 1), ("b", BX, -1)):
                add(f"w1-{ring}-x-{k}{e}", "Weld W1", end_weld(0, x, s, (y, y + S, z, z + S), (y, y + S, BASE, TOP), q), "steel", "", WELD, make="weld")
    q = W["W2"]
    for k, (x, y) in UPS.items():
        s, xo = (-1, x) if k[1] == "f" else (1, x + S)      # the X face without a rail
        runs = [fillet((xo, y, BASE), (s, 0, 0), (0, 0, 1), (0, S, 0), q)]
        if k[1] == "f":                                     # the narrow front rail leaves part of the corridor face open
            yo, sy = (y + S, 1) if k[0] == "n" else (y, -1)
            runs.append(fillet((x, yo, BASE), (0, sy, 0), (0, 0, 1), (S - t.IBC_FRONT_RAIL_W, 0, 0), q))
        add(f"w2-{k}", "Weld W2", K.join(*runs), "steel", "", WELD, make="weld")


def arms(add):
    """The two walkway arms (solid bar, half-lapped for the long beams), their end-plates, and what they bolt to and carry."""
    x0, x1, z0, z1 = t.RWK_X_L, t.RWK_X_UP - EP, t.RWK_ARM_BOT, t.RWK_ARM_TOP
    laps = [(b, t.RWK_HL_TIP if b <= x0 + 1 else t.RWK_HL_POST) for b in t.RWK_BEARER_XS]
    for k, y in zip("nf", t.RWK_UP_YDS):
        c = y + t.RWK_ARM_W / 2
        body = K.cut(K.box(x0, y, z0, x1 - x0, t.RWK_ARM_W, z1 - z0), *(K.box(b - (1 if b <= x0 + 1 else 0), y - 1, z, t.RWK_BEARER_W + (1 if b <= x0 + 1 else 0), t.RWK_ARM_W + 2, 50) for b, z in laps))
        add(f"arm-{k}", "Walkway cantilever arm", body, "steel", "walkway-cantilever-arms", DARK)
        add(f"cj-end-{k}", "CJ end-plate", K.box(x1, c - EPW / 2, EP_Z0, EP, EPW, EP_Z1 - EP_Z0), "steel", "walkway-cantilever-arms", ST)
        a, b, n = t.RWK_X_UP + S, BASE + S, t.CJ_BACK_CHAMFER                      # its lower edge on the post side clears weld W1 on the rail
        back = [(a + n, b), (a + EP, b), (a + EP, EP_Z1), (a, EP_Z1), (a, b + n)]
        add(f"cj-back-{k}", "CJ rear backing plate", K.bar([(x, c - EPW / 2, z) for x, z in back], (0, EPW, 0)), "steel", "walkway-cantilever-arms", ST)
        for i, z in enumerate(t.RWK_J6_BOLT_ZS, 1):
            add(f"cj-sleeve-{k}-{i}", "CJ crush sleeve", sleeve((t.RWK_X_UP + T, c, z), (1, 0, 0), t.IBC_CJ_SLEEVE_OD, t.IBC_CJ_SLEEVE_ID, t.IBC_CJ_SLEEVE_L), "steel", "ibc-wall-sleeve", "#D0D0D8")
        add(f"w8-{k}", "Weld W8", end_weld(0, x1, -1, (y, y + t.RWK_ARM_W, z0, z1), (c - EPW / 2, c + EPW / 2, EP_Z0, EP_Z1), W["W8"]), "steel", "", WELD, make="weld")
    for i, (b, z) in enumerate(laps, 1):
        body = K.cut(tube(b, YN - 160, z0, YF - YN + 320, t.RWK_BEARER_W, t.RWK_AH, T, "y"), *(K.box(b - 1, y, z0 - 1, t.RWK_BEARER_W + 2, t.RWK_ARM_W, z - z0 + 1) for y in t.RWK_UP_YDS))
        add(f"beam-{i}", "Walkway long beam", body, "steel", "", "#C4BCA8", make="context")


def walls(add):
    add("wall-n", "Container pinhole wall", side_wall(0, -1), "steel", "", SKIN, make="context")
    add("wall-f", "Container far wall", side_wall(t.C_WID, 1), "steel", "", SKIN, make="context")
    add("wall-e", "Container end wall, inner flat", K.box(t.C_LEN, 0, 0, t.CONTAINER_END_WALL_SHEET_T, t.C_WID, t.C_HGT), "steel", "", SKIN, make="context")


def boards(add):
    """The corridor plywood where it meets the frame, for the bracket details: the pump shirt, spacer block and rear panel at the
    near side's lowest bracket, and the near side board at its lower front bracket."""
    y, e, z = YN + S, cp.EQT, cp.SHIRT_CLEAT_Z[0]
    zm = z + cp.SHIRT_CLEAT_H / 2
    add("ply-shirt", "Pump-mount ply shirt", K.box(cp.SHIRT_X, y, zm - 90, e, 75, 180), "plywood", "", PLY, make="context")
    for k in range(cp.SHIRT_CLEAT_PLIES):
        add(f"ply-block-{k + 1}", "Spacer block ply", K.box(cp.SHIRT_X + e + k * e, y, z, e, cp.SHIRT_CLEAT_W, cp.SHIRT_CLEAT_H), "plywood", "", "#E2C79A", make="context")
    c = t.W7_PLY_CHAMFER
    add("ply-rear", "Rear panel", K.prism([(BX, y), (BX + e - c, y), (BX + e, y + c), (BX + e, y + 75), (BX, y + 75)], zm - 90, 180), "plywood", "", PLY, make="context")
    L, a, h, y0 = t.SIDE_ANGLE_LEG, t.STEEL_ANGLE_T, cl.SIDE_BRK_H, YN - t.STEEL_ANGLE_T
    add("sp-angle", "Side-panel L-bracket", K.prism([(SP_X, y0), (SP_X + L, y0), (SP_X + L, y0 + a), (SP_X + a, y0 + a), (SP_X + a, y0 + L), (SP_X, y0 + L)], SP_Z - h / 2, h), "steel", "pump-support-brackets", ST)
    x, r = SP_X + t.SP1_HOLE_IN, t.TEENUT_M6_FLANGE_D / 2
    add("sp-board", "Side board", K.cut(K.box(SP_X + a, YN, SP_Z - 80, 80, e, 160), K.rod((x, YN + e + 1, SP_Z), (0, -1, 0), 3.95, t.TEENUT_M6_L)), "plywood", "", PLY, make="context")
    add("sp-tnut", "M6 tee-nut", K.cut(K.join(K.rod((x, YN + e, SP_Z), (0, 1, 0), r, t.TEENUT_M6_FLANGE_T), K.rod((x, YN + e, SP_Z), (0, -1, 0), 3.75, t.TEENUT_M6_L - t.TEENUT_M6_FLANGE_T)),
                                       K.rod((x, YN, SP_Z), (0, 1, 0), 2.5, 40)), "steel", "tnut-m6", "#8C96A6", make="bought")


def board_joints():
    y, zm, e, a, L = YN + S + cp.SHIRT_SCREW_YD, cp.SHIRT_CLEAT_Z[0] + cp.SHIRT_CLEAT_H / 2, cp.EQT, t.STEEL_ANGLE_T, t.SIDE_ANGLE_LEG
    J = [Joint("RP3 screw", "90031A201", "wood-screw-8x1-25", (x, y, zm + s * cp.SHIRT_SCREW_DZ), (d, 0, 0), [key], e) for s in (-1, 1) for x, d, key in ((cp.SHIRT_X, 1, "ply-shirt"), (BX + e, -1, "ply-rear"))]
    J.append(Joint("SP1 screw", "92125A240", "fp-clevis-screw", (SP_X + t.SP1_HOLE_IN, YN - a, SP_Z), (0, 1, 0), ["sp-angle", "sp-board"], a + e, hole=6.6))
    return J + [Joint("SP2 screw", "92485A705", "bracket-tek-screws", (SP_X + a, YN - a + (a + L) / 2, SP_Z + s * cl.SIDE_BRK_H / 4), (-1, 0, 0), ["sp-angle"], a, "up-nf", hole=t.SP2_CLEAR_D, wall=T) for s in (-1, 1)]


def joints():
    J = []
    for side, y, s, zs in (("n", YN + S, 1, cp.SHIRT_CLEAT_Z), ("f", YF - S, -1, cp.SHIRT_CLEAT_Z_FAR)):
        for i, z in enumerate(zs, 1):
            J.append(Joint(f"RP1 screw {side}-{i}", "90190A313", "pclip-screws", (BX + cp.EQT + t.STEEL_ANGLE_T, y + s * t.STEEL_ANGLE_LEG / 2, z + (cp.SHIRT_CLEAT_H + cl.REAR_BRK_H) / 2 - RP1_DOWN), (-1, 0, 0), [f"rpb-{side}-{i}"], t.STEEL_ANGLE_T, hole=t.SMS14_CLR_D))
    for k, (cx, _, by) in FEET.items():
        for s in (-1, 1):
            J.append(Joint(f"Foot bolt {k}", "91280A716", "ibcf-foot-bolt", (cx + s * t.IBC_FOOT_BOLT_PCD / 2, by, BASE), (0, 0, -1), [f"foot-{k}"], FT, "sub", hole=HOLE, under=(SPLIT,), wall=PT))
    grip = BP + t.WALL_T + HT
    for side, wall, into, up in (("n", 0, 1, YN), ("f", t.C_WID, -1, YF)):
        for i in range(1, 5):
            k, z = f"{side}-{i}", bar_z(i) + BAR_H / 2
            for bz in wh_z(i)[:2]:
                J.append(Joint(f"Wall-hanger bolt {k}", "91280A734", "bolt-m12x75", (WX, wall - into * (t.WALL_T + BP), bz), (0, into, 0), [f"wh-back-{k}", f"wall-{side}", f"wh-plate-{k}"], grip,
                               hole=HOLE, under=(WASHER,) * (1 + t.WALL_BOLT_HEAD_SHIMS), back=(WASHER, SPLIT, NUT)))
            for name, key, ys in (("BC-C", f"bc-fp-{k}", [up - into * o for o in cl.SCREW_YD_C]), ("BC-W", f"wh-fp-{k}", [wall + into * (HT + o) for o in cl.SCREW_YD_W])):
                for y in ys:
                    J.append(Joint(f"{name} screw {k}", "90822A580", "ibcf-bc-screws", (BAR_X - LT, y, z), (1, 0, 0), [key], LT, f"bar-{k}", tap=t.IBC_FRONT_BAR_T, hole=cl.SCREW_CLR))
    for i, yd in enumerate(t.IBC_ENDWALL_DRING_YDS, 1):
        for s in (-1, 1):
            J.append(Joint(f"End-wall D-ring bolt {i}", "91280A739", "bolt-m12x100", (t.C_LEN + t.END_WALL_T + t.IBC_ENDWALL_BACKING_T, yd, t.ibc_endwall_ring_z(yd) + s * t.IBC_ENDWALL_BOLT_DZ), (-1, 0, 0),
                           [f"dr-back-{i}", "wall-e", f"dr-plate-{i}"], t.IBC_ENDWALL_BACKING_T + t.END_WALL_T + t.IBC_ENDWALL_PLATE_T,
                           hole=HOLE, under=(WASHER,) * (1 + t.WALL_BOLT_HEAD_SHIMS), back=(WASHER, SPLIT, NUT)))
    return J


def arm_joints():
    J = []
    for k, y in zip("nf", t.RWK_UP_YDS):
        c = y + t.RWK_ARM_W / 2
        for z in t.RWK_J6_BOLT_ZS:
            J.append(Joint(f"CJ bolt {k}", "91280A737", "bolt-m12x90", (t.RWK_X_UP - EP, c, z), (1, 0, 0), [f"cj-end-{k}", f"up-{k}f", f"cj-back-{k}"], S + 2 * EP, hole=t.M12_CLR_D, under=(WASHER,), back=(WASHER, SPLIT, NUT)))
        for i, b in enumerate(t.RWK_BEARER_XS, 1):
            lap = t.RWK_HL_TIP if i == 1 else t.RWK_HL_POST
            J.append(Joint(f"Half-lap screw {i}", "92125A216", "walkway-arm-holddown", (b + t.RWK_BEARER_W / 2, c, t.RWK_ARM_TOP), (0, 0, -1), [f"beam-{i}"], t.RWK_ARM_TOP - lap, f"arm-{k}", wall=lap - t.RWK_ARM_BOT))
    return J


def build(pulled=True, with_arms=True, with_boards=False):
    P = []
    add = lambda *a, **k: P.append(Part(*a, **k))                                   # noqa: E731
    frame(add)
    brackets(add)
    restraint(add)
    lashing(add, pulled)
    welds(add)
    walls(add)
    if with_arms:
        arms(add)
    if with_boards:
        boards(add)
    return _drilled(P, joints() + (arm_joints() if with_arms else []) + (board_joints() if with_boards else []))


def totes():
    """The four totes with their pallets, cages and friction mats, as the 3D model draws them. Keys start with the tote's name."""
    import generate_ibc_model as m
    return borrow.parts(m.ibc_stack())


# The parts of today's 3D models this definition replaces. The walkway arms stay with the walkway's parts: they carry its tags.
SWAP = {"whole": 591, "old": r"Frame (upright|rail)|Floor-anchor sub-plate|Foot plate|Foot→plate bolt|Rear-panel bracket|Front Retaining Bar|Bar cleat|BC self-drilling|D-Ring Holder|Wall Hanger|"
               r"IBC Wall (Backing|Through)|End-wall D-ring|IBC tote strap",
        "anchor": ("Floor-anchor sub-plate", "sub"), "skip": ("wall-",), "build": {"with_arms": False},
        "like": {"up-": "Frame upright", "rail-bot-y": "Frame rail (Yd)", "rail-top-y": "Frame rail (Yd)", "rail-": "Frame rail (X)", "foot-": "Foot plate", "rpb": "Rear-panel bracket", "w7": "Rear-panel bracket",
                 "bar-": "Front Retaining Bar", "bc-": "Bar cleat", "wh-": "Wall Hanger", "lash-": "D-Ring Holder", "dr-": "End-wall D-ring", "strap": "IBC tote strap", "w3": "Bar cleat", "w4": "D-Ring Holder", "w5": "Wall Hanger",
                 "Wall-hanger bolt": "IBC Wall Through-Bolt", "BC-": "BC self-drilling", "End-wall": "End-wall D-ring", "Foot bolt": "Foot→plate bolt", "RP1": "Rear-panel bracket"}}
