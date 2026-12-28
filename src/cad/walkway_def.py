# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_def.py — the perimeter walkway, defined once: the ten grate pieces, the sixteen wall brackets with their exterior plates,
crush sleeves and bolts, the five floor-leg brackets on their sub-plate, the right-hand cantilever rectangle with its wall
cleats, and every weld on them. The two center arms come from the IBC frame's definition and the combined corner plates from
the film plane's: each is one part shared by two systems.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. Bracket keys: cn3 = third
from the doors on the near (pinhole) wall, cf3 = the same station on the far wall; lc2 = second floor leg from the near wall.
"""
import math
import re

import film_def as F
import ibc_def as I
import kernel as K
import tbs_constants as t
from part import CATALOG, RHO as _RHO, ST, TAP_DRILL, Joint, Part, build as _drilled, tube     # noqa: F401  (sheets read CATALOG here)
from walkway_load import weld_rows

RHO = _RHO | {"GRP": 12.7 / t.WALKWAY_GRATE_T * 1000}      # MS-S-100: 2.60 lb/sf over its thickness
GRP, LIFT, REINF, WELD, SLEEVE, DARK, PLY = "#A9B4A0", "#D9B45A", "#C08040", "#CC4422", "#D0D0D8", "#8E96A0", "#E0D3B8"
COVER, RUBBER = "#C9CCD2", "#2E2E32"
LEG = {m: float(re.match(r"[\d.]+", leg)[0]) for m, _, leg, _ in weld_rows() if leg[0].isdigit()}          # weld mark → leg (mm)
GZ, GT, TOP = t.WALKWAY_H - t.WALKWAY_GRATE_T, t.WALKWAY_GRATE_T, t.WALKWAY_H
AZ, AH, AT = t.WALKWAY_BRACKET_ARM_Z0, t.WALKWAY_BRACKET_ARM_H, t.WALKWAY_BRACKET_ARM_T
GAP, TPT = t.WALKWAY_GRATE_WALL_GAP, t.WALKWAY_TRANSITION_PLATE_T
WALL, SHEET = t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_WALL_SHEET_T
WASHER, SPLIT, NUT = "91166A290", "91202A246", "90591A181"
KIT = (WASHER, SPLIT, NUT)
HOLE = t.M12_CLR_D

STATIONS = t.WALKWAY_BRACKET_XS
WIDE = [x for x in STATIONS if t.WALKWAY_NEAR_WIDE_X_L <= x <= t.WALKWAY_NEAR_WIDE_X_R]
TRANS = (t.WALKWAY_NEAR_WIDE_X_L, t.WALKWAY_NEAR_WIDE_X_R)
X_END = t.WALKWAY_LEFT_X + t.WALKWAY_W                    # near and far decks start here, at the left deck's inner edge
FAR_SEAM = max(x for x in STATIONS if x - X_END <= t.WALKWAY_GRP_PANEL_L)
SLIT = (t.SPRAY_BAR_SLIT_X - t.SPRAY_BAR_SLIT_W / 2, t.SPRAY_BAR_SLIT_X + t.SPRAY_BAR_SLIT_W / 2)
CLIP_IN = t.WALKWAY_CLIP_IN

LX, LP, CAP_T = t.LEFT_WK_CANT_LEG_X, t.LEFT_WK_CANT_POST, t.LEFT_WK_CANT_CAP_T
FOOT_L, FOOT_W, FOOT_T = t.LEFT_WK_CANT_FOOT
FX0, SUB_T = t.LEFT_WK_CANT_FOOT_X0, t.FLOOR_PLATE_T
FOOT_TOP = SUB_T + FOOT_T
RIB_L, RIB_H, RIB_T = t.LEFT_WK_CANT_RIB
RIB_TIP, SNIPE = t.LEFT_WK_CANT_RIB_TIP_H, t.LEFT_WK_CANT_RIB_SNIPE
TEK = "90822A536"
TAB_LEGS = [y for y in t.LEFT_WK_CANT_LEG_YDS if t.WALKWAY_LEFT_WIDE_YD_L <= y <= t.WALKWAY_LEFT_WIDE_YD_R]

IX, OX = t.RWK_BEARER_XS                                  # inner and outer long beams, lower X face
BW, BZ, BH = t.RWK_BEARER_W, t.RWK_BEARER_Z0, t.RWK_AH
CLEAT_X, CLEAT_EXT_W, CLEAT_T = t.RWK_CLEAT_CX, t.RWK_CLEAT_EXT_W, t.WALKWAY_BRACKET_T
CLEAT_X0, CLEAT_X1 = t.RWK_CLEAT_X
CLEAT_W = CLEAT_X1 - CLEAT_X0
CLEAT_LO, CLEAT_HI = t.RWK_ARM_BOT - t.RWK_SHELF_T - 30, t.WALKWAY_BRACKET_UPPER_BOLT_Z
CLEAT_Z = CLEAT_LO - 18, CLEAT_HI + 18
SHELF_D = 55                                              # shelf edge off the wall's inner face
PLATE_T = t.WALKWAY_WIDE_BRACKET_T                        # combined corner plate
END_YDS = (0, t.C_WID - GAP - BW)
ARM_YDS = t.RWK_UP_YDS


# ── grate ──
def wall_side(p):
    return min(q[1] for q in p)


FAR_YD = t.C_WID - GAP - t.WALKWAY_W                      # the far deck's edge toward the tray


def near_outlines():
    """The fixed near deck's two panels: the widened one in front of the electrical panel, with an ear past each joint that covers the
    wider bracket arm there, and the standard run to its right. The first two corners are the wall side."""
    (a, b), ear = TRANS, t.WALKWAY_NEAR_WIDE_EAR
    y, narrow, wide = GAP, GAP + t.WALKWAY_W, GAP + t.WALKWAY_NEAR_WIDE_W
    return (("widened", [(a, y), (b, y), (b, narrow), (b + ear, narrow), (b + ear, wide), (a - ear, wide), (a - ear, narrow), (a, narrow)]),
            ("right", rect(b, y, t.WALKWAY_RIGHT_X - b, t.WALKWAY_W)))


def left_outline():
    """The left lift-out deck in one piece: the wider step in front of the drum, and the notch the muslin drops through."""
    x0, x1, x2 = t.WALKWAY_LEFT_X, X_END, t.WALKWAY_LEFT_X + t.WALKWAY_LEFT_WIDE_W
    y0, y1, a, b = GAP, t.C_WID - GAP, t.WALKWAY_LEFT_TAB_YD_L, t.WALKWAY_LEFT_TAB_YD_R
    n0, n1, nx = t.WALKWAY_MUSLIN_NOTCH_YD0, t.WALKWAY_MUSLIN_NOTCH_YD0 + t.WALKWAY_MUSLIN_NOTCH_DY, t.WALKWAY_MUSLIN_NOTCH_L_X0
    return [(x0, y0), (x0, y1), (x1, y1), (x1, n1), (nx, n1), (nx, n0), (x1, n0), (x1, b), (x2, b), (x2, a), (x1, a), (x1, y0)]


def rect(x, y, length, d):
    return [(x, y), (x + length, y), (x + length, y + d), (x, y + d)]


def deck_outlines():
    """{key: (name, outline [(x, yd)], [round holes (x, yd, r)], [slots (x0, yd0, x1, yd1)], color)}: the nine pieces as cut."""
    out = {"deck-near-lift": ("Near deck, door-end lift-out band", rect(X_END, GAP, t.WALKWAY_NEAR_LIFTOUT_X_R - X_END, t.WALKWAY_W), [], [], LIFT)}
    tray = t.PROC_TRAY_YD_NEAR
    for sfx, pts in near_outlines():
        a, b = pts[0][0], pts[1][0]
        out[f"deck-near-{sfx}"] = (f"Near deck, {sfx} panel", pts, [h for h in t.NEAR_GRATE_HOLES if a < h[0] < b],
                                   [(SLIT[0], tray, SLIT[1], max(q[1] for q in pts) + 1)] if a < SLIT[0] < b else [], GRP)
    x, y, length, d = X_END, FAR_YD, t.WALKWAY_RIGHT_X - X_END, t.WALKWAY_W
    for n, (a, b) in enumerate(((x, FAR_SEAM), (FAR_SEAM, x + length)), 1):
        out[f"deck-far-{n}"] = (f"Far deck, piece {n}", rect(a, y, b - a, d), [], [(SLIT[0], y - 1, SLIT[1], t.PROC_TRAY_YD_FAR)] if a < SLIT[0] < b else [], GRP)
    out["deck-left"] = ("Left deck, lift-out", left_outline(), [], [], LIFT)
    for sfx, pts in t.rwk_deck_outlines():
        y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
        out[f"deck-right-{sfx.split()[0]}"] = (f"Right deck, {sfx}", pts, [], [(t.RWK_GRATE_SLOT_X[0], a, t.RWK_GRATE_SLOT_X[1], b) for a, b in t.RWK_GRATE_SLOT_YDS if y0 < a < y1], GRP)
    return out


DECKS = deck_outlines()


def wall_bevel(y, s, z, x, length):
    """The 45° cut under a wall edge at Yd = y, bottom face at z: it clears the weld on top of the bracket arms. s: +1 on the near wall."""
    b = t.WALKWAY_DECK_BEVEL
    return F.across("x", [(y - s, z - 1), (y + s * (b + 1), z - 1), (y - s, z + b + 1)], x, length)


LOCK_POCKETS = {f"deck-right-{end}": (t.RWK_CLEAT_CX, y) for end, y in (("near", t.RWK_LOCK_YD_CLEAT), ("far", t.C_WID - t.RWK_LOCK_YD_CLEAT))}


def decks(add):
    for key, (name, pts, holes, slots, color) in DECKS.items():
        body = K.cut(K.prism(pts, GZ, GT), *(K.rod((x, y, GZ - 1), (0, 0, 1), r, GT + 2) for x, y, r in holes), *(K.box(a, b, GZ - 1, c - a, d - b, GT + 2) for a, b, c, d in slots))
        if key.startswith(("deck-near", "deck-far")):
            near, xs = key.startswith("deck-near"), [q[0] for q in pts]
            body = K.cut(body, wall_bevel(GAP if near else t.C_WID - GAP, 1 if near else -1, GZ, min(xs) - 1, max(xs) - min(xs) + 2))
        if key == "deck-right-center":
            body = K.cut(body, *(K.box(a, b, GZ - 1, c - a, d - b, t.RWK_ELBOW_POCKET_DEPTH + 1) for a, b, c, d in t.RWK_ELBOW_POCKETS))
        if key in LOCK_POCKETS:
            body = K.cut(body, K.rod((*LOCK_POCKETS[key], GZ - 1), (0, 0, 1), t.RWK_LOCK_POCKET_D / 2, t.RWK_LOCK_POCKET_DEPTH + 1))
        add(key, name, body, "GRP", "walkway-grp-panel", color)


JOINT_X, JOINT_YDS = t.WALKWAY_JOINT_CLIP_X, {"widened": t.WALKWAY_JOINT_CLIP_YDS_WIDE, "standard": t.WALKWAY_JOINT_CLIP_YDS_STD}


def clip_points():
    return [("deck-" + piece, x, y) for piece, x, y in t.walkway_clip_points()]


CATALOG.setdefault("typeM-clip", dict(kind="washer", d=t.WALKWAY_CLIP_SCREW_D, od=24, t=(t.WALKWAY_CLIP_CROWN_T,) * 2))


def clip_joint(x, y, support, solid=False, name="Grate clip (WF5)", deck=()):
    """The M6 screw of one saddle clip: through the crown, down between two grate bars into the support."""
    tap = {"tap": AH - 0.5} if solid else {"nut": "95105A183"}
    return Joint(name, "91280A342", "walkway-clip-screw", (x, y, TOP), (0, 0, -1), list(deck), GT, support, under=("typeM-clip",), wall=AT, **tap)


def landing(P, x, y):
    """→ (key, solid) of the part whose top carries the deck at (x, y); solid = a bearing plate, tapped instead of riveted."""
    probe = K.box(x - 1, y - 1, GZ - 1, 2, 2, 1)
    for p in P:
        if p.key.startswith(("rb-in", "rb-out", "rb-seat", "es-", "cn", "cf")) and p.make == "made" and abs(K.bounds(p.solid)[1][2] - GZ) < 0.1 and K.common(p.solid, probe):
            return p.key, p.key.endswith("tplate")
    raise ValueError(f"no support under the deck at X{x} Yd{y}")


def clips(P, J):
    """Every hold-down clip on its support, and the pipe cover's four screws in the places of four more. Where the outer beam laps an arm
    the holes run on into the solid bar, room for the nut and the screw's end."""
    cover = t.rwk_cover_screws()
    for deck, x, y in clip_points():
        key, solid = landing(P, x, y)
        J.append(clip_joint(x, y, key, solid, deck=[deck]))
        if solid:
            arm = next(p for p in P if p.key == key.replace("tplate", "arm"))
            arm.solid = K.cut(arm.solid, K.rod((x, y, GZ), (0, 0, -1), TAP_DRILL[t.WALKWAY_CLIP_SCREW_D] / 2, TPT + AT + 1))
    for x, y in cover:
        probe = K.box(x - 1, y - 1, GZ + 1, 2, 2, 2)
        deck = next(p.key for p in P if p.key.startswith("deck-right") and K.common(p.solid, probe))
        J.append(Joint("Pipe cover screw", "91420A444", "panel-bottom-apron-screws", (x, y, t.RWK_COVER_Z[1]), (0, 0, -1), ["cover", "cover-rubber", deck], t.RWK_COVER_Z[1] - GZ, landing(P, x, y)[0], nut="95105A183", wall=AT))
    for p in P:
        if p.key in ("arm-n", "arm-f"):
            tools = [K.rod((x, y, t.RWK_LAP_DRILL_Z), (0, 0, 1), CATALOG["95105A183"]["drill"] / 2, 20) for x, y in [c[1:] for c in clip_points()] + cover
                     if x > OX and 0 < y - ARM_YDS[p.key == "arm-f"] < t.RWK_ARM_W]
            p.solid = K.cut(p.solid, *tools)


def pipe_cover(add):
    """The stainless cover over the pipes' crossing of the near arm, its rubber and grip tape, and the rubber the two level pipes rest on."""
    (x0, x1), (y0, y1), (z0, z1) = t.RWK_COVER_X, t.RWK_COVER_YD, t.RWK_COVER_Z
    b, e = t.RWK_COVER_BEVEL, t.RWK_COVER_BEVEL_EDGE
    along_yd = lambda x, s, m: K.bar([(x + s, y0 - 5, z1 + 1), (x + s, y0 - 5, z1 - m), (x - s * m, y0 - 5, z1 + 1)], (0, y1 - y0 + 10, 0))
    along_x = lambda y, s, m: K.bar([(x0 - 5, y + s, z1 + 1), (x0 - 5, y + s, z1 - m), (x0 - 5, y - s * m, z1 + 1)], (x1 - x0 + 10, 0, 0))
    add("cover", "Pipe cover plate (1/4in 304 stainless)", K.cut(K.box(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0), along_yd(x0, -1, b), along_yd(x1, 1, e), along_x(y0, -1, b), along_x(y1, 1, b)), "stainless", "walkway-pipe-cover-plate", COVER)
    add("cover-rubber", "Pipe cover rubber strips", K.prism(t.RWK_COVER_RUBBER, TOP, t.RWK_COVER_RUBBER_T), "SBR", "walkway-pipe-cover-rubber", RUBBER)
    tx0, ty0, tx1, ty1 = t.RWK_COVER_TAPE
    add("cover-tape", "Pipe cover grip tape", K.box(tx0, ty0, z1, tx1 - tx0, ty1 - ty0, t.RWK_COVER_TAPE_T), None, "walkway-pipe-cover-tape", RUBBER, make="bought")
    rx0, ry0, rx1, ry1 = t.RWK_DECK_SEAT_REST
    add("rest-rubber", "Pipe rest rubber", K.box(rx0, ry0, GZ, rx1 - rx0, ry1 - ry0, t.RWK_DECK_SEAT_REST_T), "SBR", "walkway-pipe-cover-rubber", RUBBER)


# ── wall brackets ──
def wide_at(x, near):
    return near and x in WIDE


def bracket(add, J, key, x, near, wide, trans=False, wall=None, sleeves=True, shared=False):
    """One wall cantilever: mounting plate, tube arm, gusset, exterior plate, a sleeve on every bolt, welds. `wall`: the key of
    the wall part the bolts also go through, where a sheet draws one."""
    s, y0 = (1, 0) if near else (-1, t.C_WID)
    name = "Widened wall bracket" if wide else "Standard wall bracket"
    pw, th, h, aw, reach = (t.WALKWAY_BRACKET_PLATE_W_WIDE, t.WALKWAY_WIDE_BRACKET_T, t.WALKWAY_WIDE_BRACKET_H, t.WALKWAY_BRACKET_ARM_W_WIDE, t.WALKWAY_ARM_REACH_WIDE) if wide else \
                           (t.WALKWAY_BRACKET_PLATE_W, t.WALKWAY_BRACKET_T, t.WALKWAY_BRACKET_H, t.WALKWAY_BRACKET_ARM_W, t.WALKWAY_ARM_REACH)
    reg = "walkway-wide-brackets" if wide else "walkway-std-brackets"
    az, face = AZ - (TPT if trans else 0), y0 + s * th
    B = lambda x0, w, a, b, z, dz: F.bx(x0, x0 + w, y0 + s * a, y0 + s * b, z, z + dz)
    add(f"{key}-plate", f"{name}, mounting plate", B(x - pw / 2, pw, 0, th, 0, h), "steel", reg, ST)
    run = reach - th
    add(f"{key}-arm", f"{name}, arm", tube(x - aw / 2, face if near else face - run, az, run, aw, AH, AT, "y"), "steel", reg, DARK)
    if trans:
        tw = t.WALKWAY_TRANSITION_PLATE_W
        add(f"{key}-tplate", "Transition bearing plate", K.cut(B(x - tw / 2, tw, th, reach, az + AH, TPT), wall_bevel(face, s, az + AH, x - tw / 2 - 1, tw + 2)), "steel", "walkway-transition-plates", ST)
        add(f"{key}-tweld", "Transition plate weld", K.join(*(F.fillet("y", (x + q * t.WALKWAY_TRANSITION_PLATE_W / 2, az + AH), q * TPT, TPT, face, s * run) for q in (-1, 1))), "steel", "", WELD, make="weld")
    add(f"{key}-gusset", f"{name}, gusset", F.across("x", [(face, 0), (face, az), (y0 + s * t.WALKWAY_GUSSET_REACH, az)], x - th / 2, th), "steel", reg, ST)
    out = -WALL if near else t.C_WID + WALL
    rw, zs = t.WALKWAY_REINF_W, t.WALKWAY_REINF_Z0
    rt, rh = t.walkway_reinf_size(x, near) if shared else (t.WALKWAY_REINF_T_WIDE if wide else t.WALKWAY_REINF_T, t.WALKWAY_REINF_H)
    span = t.walkway_reinf_span(x) if shared else (x - rw / 2, x + rw / 2)
    reinf = f"{key}-reinf" if span else f"{key[:-1]}{int(key[-1]) - 1}-reinf"
    if span:
        add(reinf, "Exterior reinforcing plate" + (", shared by two brackets" if span[1] - span[0] > rw else ""), F.bx(*span, out, out - s * rt, zs, zs + rh), "steel", "walkway-reinf-plates", REINF)
    q = LEG["WW1"]
    add(f"{key}-w-arm", f"Weld {'WW2' if wide else 'WW1'}", I.end_weld(1, face, s, (x - aw / 2, x + aw / 2, az, az + AH), (x - pw / 2, x + pw / 2, 0, h), q), "steel", "", WELD, make="weld")
    q = LEG["WW3"]
    tip = y0 + s * t.WALKWAY_GUSSET_REACH
    add(f"{key}-w-gusset", "Weld WW3", K.join(*(w for e in (-1, 1) for w in (I.fillet((x + e * th / 2, face, 4), (e, 0, 0), (0, s, 0), (0, 0, az - 4), q),
                                                                             I.fillet((x + e * th / 2, face, az), (e, 0, 0), (0, 0, -1), (0, tip - face, 0), q)))), "steel", "", WELD, make="weld")
    q, crest, n = LEG["WW4"], t.CONTAINER_CORR_CREST, t.WALKWAY_WW4_STITCH_L
    add(f"{key}-w-reinf", "Weld WW4", K.join(*(I.fillet((x + e * (rw - crest) / 2 - n / 2, out, z), (0, -s, 0), (0, 0, d), (n, 0, 0), q) for e in ((-1, 1) if span else (1,)) for z, d in ((zs, -1), (zs + rh, 1)))), "steel", "", WELD, make="weld")
    dx, zlo, zhi = (t.WALKWAY_BRACKET_BOLT_DX, t.WALKWAY_BRACKET_BOLT_Z_LO_WIDE, t.WALKWAY_BRACKET_UPPER_BOLT_Z) if wide else (t.WALKWAY_BRACKET_BOLT_DX, t.WALKWAY_BRACKET_BOLT_Z_LO, t.WALKWAY_BRACKET_UPPER_BOLT_Z)
    pts = [(-dx, zlo), (dx, zlo)] + ([(-dx, zhi), (dx, zhi)] if wide else [(0, zhi)])
    wall_bolts(add, J, key, [(x + a, b) for a, b in pts], near, rt, th, [reinf, wall, f"{key}-plate"], "Bracket wall bolt (WF2)" if wide else "Bracket wall bolt (WF1)", shims=t.walkway_head_shims(rt), sleeves=sleeves, flush=shared and t.behind_folded_door(x))


def wall_bolts(add, J, key, pts, near, t_out, t_in, through, name, shims=t.WALL_BOLT_HEAD_SHIMS, sleeves=True, flush=False):
    s, y0 = (1, 0) if near else (-1, t.C_WID)
    for n, (x, z) in enumerate(pts, 1):
        if sleeves:
            add(f"{key}-sleeve-{n}", "Crush sleeve (WF6)", F.cyl("y", x, y0 - s * SHEET, z, t.WALL_SLEEVE_OD / 2, -s * t.WALL_SLEEVE_L, t.WALL_SLEEVE_ID / 2), "steel", "walkway-wall-sleeve", SLEEVE)
        J.append(Joint(name, *(("91263A945", "bolt-m12x70-flush") if flush else ("91280A734", "bolt-m12x75")), (x, y0 - s * (WALL + t_out), z), (0, s, 0), [q for q in through if q], t_out + WALL + t_in, under=() if flush else (WASHER,) * (1 + shims), back=KIT, hole=HOLE))


def corrugated(x, near, z1, x0, x1, z0=0):
    """A piece of side wall x0..x1 with an inner flat centered on x, as Sheets 2 and 7 assume it under a bracket."""
    crest, web, valley = t.CONTAINER_CORR_CREST, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY
    pitch, pts = t.CONTAINER_CORR_PITCH, []
    for k in range(-3, 4):
        c = x + k * pitch
        pts += [(c - valley / 2, 0), (c + valley / 2, 0), (c + valley / 2 + web, WALL - SHEET), (c + valley / 2 + web + crest, WALL - SHEET)]
    y = lambda q: -q if near else t.C_WID + q
    body = K.prism([(a, y(b)) for a, b in pts] + [(a, y(b + SHEET)) for a, b in reversed(pts)], z0, z1 - z0)
    lo = y(0) - 60
    return K.cut(body, K.box(x - 1200, lo, z0 - 1, x0 - x + 1200, 120, z1 - z0 + 2), K.box(x1, lo, z0 - 1, 1200, 120, z1 - z0 + 2))


# ── left floor legs ──
def rib_outline():
    """The rib as cut: (away from the post, up from the foot)."""
    return [(SNIPE, 0), (RIB_L, 0), (RIB_L, RIB_TIP), (0, RIB_H), (0, SNIPE)]


def cap_weld(x, y, lx, ly):
    """The bevel weld round a post's top plate: four three-sided bars along the opening's edges, flush with the top."""
    q, z = t.LEFT_WK_CANT_CAP_WELD, GZ
    runs = [(a, y, d, 0, (0, ly, 0)) for a, d in ((x, 1), (x + lx, -1))] + [(x, b, 0, d, (lx, 0, 0)) for b, d in ((y, 1), (y + ly, -1))]
    return [K.bar([(a, b, z), (a + q * u, b + q * v, z), (a, b, z - q)], run) for a, b, u, v, run in runs]


def left_support(add, J, legs=True):
    y0, y1 = t.LEFT_SUBPLATE_YD0, t.LEFT_SUBPLATE_YD1
    add("sub-left", "Left-walkway floor-anchor sub-plate", K.cut(K.box(0, y0, 0, t.PROC_TRAY_X_L, y1 - y0, SUB_T), *(K.rod((t.PIVOT_X + a * t.PIVOT_PLATE_BOLT_DX, t.PIVOT_YD + b * t.PIVOT_PLATE_BOLT_DY, -1), (0, 0, 1), t.PIVOT_SUBPLATE_HOLE_D / 2, 20) for a in (-1, 1) for b in (-1, 1))), "steel", "walkway-floor-plate", ST)
    for i, y in enumerate(t.LEFT_WK_CANT_LEG_YDS if legs else (), 1):
        wide = y in TAB_LEGS
        aw, reach = (t.LEFT_WK_CANT_ARM_W_WIDE, t.LEFT_WK_CANT_WIDE_REACH) if wide else (t.LEFT_WK_CANT_ARM_W, t.LEFT_WK_CANT_STD_REACH)
        pw, fw = t.left_wk_leg(y)
        px, py, pt = LX - LP / 2, y - pw / 2, t.LEFT_WK_CANT_POST_T
        add(f"lc{i}-foot", "Floor-leg foot plate", K.box(FX0, y - fw / 2, SUB_T, FOOT_L, fw, FOOT_T), "steel", "walkway-floor-legs", ST)
        add(f"lc{i}-post", "Floor-leg post", tube(px, py, FOOT_TOP, GZ - FOOT_TOP, LP, pw, pt, "z"), "steel", "walkway-floor-legs", DARK)
        bead = K.join(*cap_weld(px + pt, py + pt, LP - 2 * pt, pw - 2 * pt))
        add(f"lc{i}-cap", "Floor-leg top plate", K.cut(K.box(px + pt, py + pt, GZ - CAP_T, LP - 2 * pt, pw - 2 * pt, CAP_T), bead), "steel", "walkway-floor-legs", ST)
        add(f"lc{i}-w-cap", "Weld WW13", bead, "steel", "", WELD, make="weld")
        add(f"lc{i}-arm", "Floor-leg arm", tube(px + LP, y - aw / 2, AZ, reach - px - LP, aw, AH, AT, "x"), "steel", "walkway-floor-legs", DARK)
        add(f"lc{i}-rib", "Floor-leg rib", K.bar([(px - a, y - RIB_T / 2, FOOT_TOP + b) for a, b in rib_outline()], (0, RIB_T, 0)), "steel", "walkway-floor-legs", ST)
        q = LEG["WW6"]
        add(f"lc{i}-w-arm", "Weld WW6", I.end_weld(0, px + LP, 1, (y - aw / 2, y + aw / 2, AZ, GZ), (py, py + pw, FOOT_TOP, GZ), q), "steel", "", WELD, make="weld")
        q = LEG["WW7"]
        runs = [I.fillet((px, py, FOOT_TOP), (-1, 0, 0), (0, 0, 1), (0, pw, 0), q), K.box(px + LP - q, py, FOOT_TOP, q + 0.3, pw, q)]
        runs += [I.fillet((px, a, FOOT_TOP), (0, d, 0), (0, 0, 1), (LP, 0, 0), q) for a, d in ((py, -1), (py + pw, 1))]
        add(f"lc{i}-w-foot", "Weld WW7", K.join(*runs), "steel", "", WELD, make="weld")
        q = LEG["WW12"]
        runs = [I.fillet((px - RIB_L, y + d * RIB_T / 2, FOOT_TOP), (0, d, 0), (0, 0, 1), (RIB_L - SNIPE, 0, 0), q) for d in (-1, 1)]
        runs += [I.fillet((px, y + d * RIB_T / 2, FOOT_TOP + SNIPE), (0, d, 0), (-1, 0, 0), (0, 0, RIB_H - SNIPE), q) for d in (-1, 1)]
        add(f"lc{i}-w-rib", "Weld WW12", K.join(*runs), "steel", "", WELD, make="weld")
        for dx in t.LEFT_WK_CANT_FOOT_BOLT_DX:
            for dy in (-1, 1):
                J.append(Joint("Foot bolt (WF4b)", "91280A716", "walkway-leg-bolt", (FX0 + dx, y + dy * t.LEFT_WK_CANT_FOOT_BOLT_DY, FOOT_TOP), (0, 0, -1), [f"lc{i}-foot"], FOOT_T, "sub-left", hole=HOLE, under=(SPLIT,), wall=SUB_T))
    # the plate's own screws, through the floor ply into the assumed cross-member, which container_def draws
    J += [Joint("Sub-plate screw (WF4a)", TEK, "walkway-floor-tek", (t.FLOOR_PLATE_MEMBER_X, y, SUB_T), (0, 0, -1), ["sub-left"], SUB_T, hole=t.LEFT_SUBPLATE_SCREW_HOLE_D) for y in t.LEFT_SUBPLATE_SCREW_YDS]


def end_seats(add):
    """The tube seats under the near and far deck ends: on the end floor legs' arm tips, and on the side of the inner long beam."""
    q, L, w = LEG["WW11"], t.WALKWAY_END_SEAT_L, t.WALKWAY_END_SEAT_W
    for key, x, y in t.walkway_end_seats():
        where = key.replace("-", " deck, ") + " end"
        add(f"es-{key}", f"Deck end seat, {where}", tube(x, y, AZ, L, w, AH, AT, "y"), "steel", "walkway-end-seats", DARK)
        if key.endswith("left"):
            leg, aw = min(t.LEFT_WK_CANT_LEG_YDS, key=lambda v: abs(v - y - L / 2)), t.LEFT_WK_CANT_ARM_W
            weld = I.end_weld(0, x, -1, (leg - aw / 2, leg + aw / 2, AZ, GZ), (y, y + L, AZ, GZ), q)
        else:
            weld = K.box(x + w - q, y, AZ - 0.8, 2 * q, L, 0.8)
        add(f"es-{key}-w", "Weld WW11", weld, "steel", "", WELD, make="weld")


# ── right cantilever rectangle ──
def beam_piece(li, ri, lo, ro, cuts=()):
    """One tube of the cranked beam: inboard and outboard edges li→lo and ri→ro at its two sawn ends."""
    d = [b - a for a, b in zip(li, lo)]
    n = math.hypot(*d)
    d = (d[0] / n, d[1] / n)
    q = (d[1], -d[0])                                     # across the tube, inboard edge → outboard edge
    at = lambda p, u, v: (p[0] + u * d[0] + v * q[0], p[1] + u * d[1] + v * q[1])
    bore = [at(li, -200, AT), at(ri, -200, -AT), at(ro, 200, -AT), at(lo, 200, AT)]
    return K.cut(K.prism([li, ri, ro, lo], BZ, BH), K.prism(bore, BZ + AT, BH - 2 * AT), *cuts)


def crank_ends():
    """The five pieces' corners [(inboard start, outboard start, inboard end, outboard end)], near wall to far wall."""
    y0, y1 = CLEAT_T, t.C_WID - CLEAT_T
    c = [((IX, y0), (IX + BW, y0)), *t.rwk_crank_corners(IX), ((IX, y1), (IX + BW, y1))]
    return [(*a, *b) for a, b in zip(c, c[1:])]


def laps(split):
    return [K.box(0, y, BZ - 5, 6000, t.RWK_ARM_W, split - BZ + 5) for y in ARM_YDS]


OUTER = ((PLATE_T, ARM_YDS[0] + t.RWK_ARM_W), (ARM_YDS[1], t.C_WID - PLATE_T))
PIECES = ("near run", "ramp-out", "jog", "ramp-in", "far run")


def rectangle(add, J, cleats=True):
    for n, (name, e) in enumerate(zip(PIECES, crank_ends()), 1):
        add(f"rb-in-{n}", f"Inner long beam, {name}", beam_piece(*e, cuts=laps(t.RWK_HL_TIP) if n == 1 else ()), "steel", "walkway-cantilever-frame", DARK)
    rings = []
    for li, ri in t.rwk_crank_corners(IX):
        d = [b - a for a, b in zip(li, ri)]
        n = math.hypot(*d)
        u, w = (d[0] / n, d[1] / n), (-d[1] / n, d[0] / n)
        at = lambda a, b: (li[0] + a * u[0] + b * w[0], li[1] + a * u[1] + b * w[1])
        band = lambda a, b, z, h: K.prism([at(-a, -2.5), at(n + a, -2.5), at(n + a, 2.5), at(-a, 2.5)], z, h)
        rings.append(K.cut(band(0.8, 0, BZ - 0.8, BH + 1.6), band(0, 0, BZ, BH)))
    x, y = next((x, y) for key, x, y in t.walkway_end_seats() if key == "far-right")
    add("rb-w10", "Weld WW10", K.cut(K.join(*rings), K.box(x, y, BZ - 5, t.WALKWAY_END_SEAT_W, t.WALKWAY_END_SEAT_L, BH + 10)), "steel", "", WELD, make="weld")
    for n, (a, b) in enumerate(OUTER, 1):
        add(f"rb-out-{n}", f"Outer long beam, {('near', 'far')[n - 1]} run", K.cut(tube(OX, a, BZ, b - a, BW, BH, AT, "y"), *laps(t.RWK_HL_POST)), "steel", "walkway-cantilever-frame", DARK)
    seat, s0, leg = t.RWK_DECK_SEAT_YD1, ARM_YDS[0] + t.RWK_ARM_W, LEG["WW11"]
    add("rb-seat", "Deck seat at the near arm", tube(OX, s0, BZ, seat - s0, BW, BH, AT, "y"), "steel", "walkway-cantilever-frame", DARK)
    add("rb-seat-w", "Weld WW11", I.fillet((OX, s0, BZ), (0, 1, 0), (0, 0, -1), (BW, 0, 0), leg), "steel", "", WELD, make="weld")
    q, x0, x1 = LEG["WW5"], IX + BW, OX
    for side, y in zip("nf", END_YDS):
        add(f"rb-end-{side}", f"End beam, {'near' if side == 'n' else 'far'}", tube(x0, y, BZ, x1 - x0, BW, BH, AT, "x"), "steel", "walkway-cantilever-frame", DARK)
        inner, d = (y + BW, 1) if side == "n" else (y, -1)                         # the corner that is open to the bay
        add(f"rb-w5-{side}", "Weld WW5", K.join(*(I.fillet((x, inner, BZ), (e, 0, 0), (0, d, 0), (0, 0, BH), q) for x, e in ((x0, 1), (x1, -1)))), "steel", "", WELD, make="weld")
    if cleats:
        for side, near in (("n", True), ("f", False)):
            cleat(add, J, side, near)


def cleat(add, J, side, near, wall=None, beam=True):
    s, y0 = (1, 0) if near else (-1, t.C_WID)
    x0, x1, key = CLEAT_X0, CLEAT_X1, f"rc-{side}"
    zs, out, st = t.RWK_ARM_BOT, y0 - s * WALL, t.RWK_SHELF_T
    add(f"{key}-plate", "Wall cleat plate", F.bx(x0, x1, y0, y0 + s * CLEAT_T, *CLEAT_Z), "steel", "walkway-right-cleats", ST)
    add(f"{key}-ext", "Wall cleat exterior plate", F.bx(CLEAT_X - CLEAT_EXT_W / 2, CLEAT_X + CLEAT_EXT_W / 2, out, out - s * CLEAT_T, *CLEAT_Z), "steel", "walkway-right-cleats", REINF)
    face = y0 + s * CLEAT_T
    add(f"{key}-shelf", "Wall cleat shelf", F.bx(x0, x1, face, y0 + s * SHELF_D, zs - st, zs), "steel", "walkway-right-cleats", ST)
    q = LEG["WW8"]
    add(f"{key}-w8", "Weld WW8", K.join(I.fillet((x0, face, zs - st), (0, s, 0), (0, 0, -1), (CLEAT_W, 0, 0), q),
                                        *(I.fillet((a, face, zs), (0, s, 0), (0, 0, 1), (b, 0, 0), q) for a, b in ((x0, IX - x0),))), "steel", "", WELD, make="weld")
    wall_bolts(add, J, key, [(CLEAT_X, CLEAT_LO), (CLEAT_X, CLEAT_HI)], near, CLEAT_T, CLEAT_T, [f"{key}-ext", wall, f"{key}-plate"], "Cleat wall bolt (WF3)")
    J.append(Joint("Beam lock screw, cleat (WF7)", "91280A342", "walkway-clip-screw", (CLEAT_X, y0 + s * t.RWK_LOCK_YD_CLEAT, t.RWK_ARM_TOP), (0, 0, -1),
                   ["rb-in-1" if near else "rb-in-5"] if beam else [], BH, f"{key}-shelf", hole=t.RWK_LOCK_CLR_D, wall=st))


def corner_plates(add, J, beams=True):
    """The combined corner plates with the walkway beam's lock screws. The rail seat's screws go through the BR rail, so they are here
    only as the taps they leave in the seat."""
    P, Q = [], []
    F.combined(P, Q)
    for p in P:
        p.reg = "walkway-corner-plates" if p.make == "made" else p.reg
        add(p)
    for j in Q:
        j.through = [k for k in j.through if not k.startswith(("wall-", "BR-rl-rail"))]
        J.append(j)
    for side, y0, s, n in (("near", 0, 1, 1), ("far", t.C_WID, -1, 2)):
        J.append(Joint("Beam lock screw, corner plate (WF7)", "91287A137", "bolt-m6x20", (t.RWK_X_R + t.RWK_UPSTAND_T, y0 + s * t.RWK_LOCK_YD_PLATE, (t.RWK_ARM_BOT + t.RWK_ARM_TOP) / 2), (-1, 0, 0),
                       [], t.RWK_UPSTAND_T, f"rb-out-{n}" if beams else None, nut="95105A183" if beams else None, wall=AT))


def center_arms(add, J, uprights=False):
    """The two arms off the IBC corridor's front uprights, from the frame's own definition; here they meet the real long beams."""
    P = []
    I.arms(lambda *a, **k: P.append(Part(*a, **k)))
    for p in P:
        if not p.key.startswith("beam-"):
            add(p)
    beam = {"beam-1": ("rb-in-1", "rb-in-1"), "beam-2": ("rb-out-1", "rb-out-2")}
    for j in I.arm_joints():
        far = int(j.at[1] > t.C_WID / 2)
        j.through = [beam[k][far] if k in beam else k for k in j.through if uprights or not k.startswith("up-")]
        J.append(j)


def build(center=True, corner=True):
    P, J = [], []

    def add(*a, **k):
        P.append(a[0] if isinstance(a[0], Part) else Part(*a, **k))
    decks(add)
    for near, q in ((True, "cn"), (False, "cf")):
        for i, x in enumerate(STATIONS, 1):
            bracket(add, J, f"{q}{i}", x, near, wide_at(x, near), near and x in TRANS, shared=True)
    left_support(add, J)
    rectangle(add, J)
    end_seats(add)
    if center:
        center_arms(add, J)
    if corner:
        corner_plates(add, J)
    pipe_cover(add)
    clips([p for p in P if center or not p.key.startswith("rb-out")], J)
    return _drilled(P, J)


# The parts of today's 3D models this definition replaces, in a model that draws the whole walkway: the light trap's few pieces and
# the bracket catalog have rules of their own (walkway_left_def, walkway_types_def).
SWAP = {"paint": {"#C08040": "#B0B0B8"},     # orange tells the outside plates apart on the sheets; in 3D they are steel
        "old": r"Walkway (Near|Far|Left)|Right walkway grate|Grate clip|Pipe cover|Pipe rest rubber|Cantilever (Near|Far) \d|Left (cantilever \d|floor-anchor sub-plate)|RWk (?!.*\(Type )|FP combined|Deck end seat",
        "anchor": ("Right walkway grate (cantilevered) near", "deck-right-near"),
        "in": {"ibc-stack": {"anchor": ("RWk CJ backing plate Yd1046", "cj-back-n"), "keys": (r"rb-|rc-|arm-|cj-|w8-|es-\w+-right", "Beam lock screw, cleat")}},     # the right walkway's supports alone
        "skip_in": {"water": ("deck-far", "BR-rl-plate", "BR ", "Beam lock screw, corner")},     # the water model leaves these out to show its pipes
        "like": {"es-": "Deck end seat", "cover": "Pipe cover", "rest-": "Pipe rest", "Pipe cover": "Pipe cover", "Grate clip": "Grate clip", "deck-near-lift": "Walkway Near (door-end", "deck-near": "Walkway Near (fixed)", "deck-far": "Walkway Far", "deck-left": "Walkway Left", "deck-right": "Right walkway grate",
                 "cn": "Cantilever Near", "cf": "Cantilever Far", "Bracket wall": "Cantilever ", "sub-left": "Left floor-anchor", "lc": "Left cantilever", "Foot bolt": "Left cantilever", "Sub-plate screw": "Left floor-anchor",
                 "rb-": "RWk Long beam", "rc-": "RWk wall cleat", "arm-": "RWk center", "cj-": "RWk CJ", "w8-": "RWk CJ", "CJ bolt": "RWk CJ", "Half-lap": "RWk half-lap", "Cleat": "RWk wall cleat",
                 "Beam lock screw, cleat": "RWk beam lock", "BR": "FP combined", "Beam lock screw, corner": "FP combined"}}
