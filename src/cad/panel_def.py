# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_def.py — the hinged light-trap panel at the cargo-door end, defined once: fixed door frame, the two fixed boxes, the
swinging leaf with its skins, bay and Fan-B band, the pivot, the cam latches, the transport stays and the pull-out apron.

Container coordinates in mm: X from the panel plane into the darkroom (negative = outside), Yd from the near wall, Z from the
floor. The drum, its housing and its cage are drum_def's; they are brought in as neighbors.
"""
import functools
import math

import drum_def as DR
import kernel as K
from part import (AL, CATALOG, IN, PLY, RHO, SS, ST, Joint, Part, build as _drilled, cap_weld, move, tube, t)      # noqa: F401  (RHO: the viewer's masses)

CATALOG |= {
    "91280A550": dict(kind="hex", d=8, L=t.HP_BOX_BOLT_L, head_af=13, head_h=5.4),
    "91070A252": dict(kind="pan", d=0.138 * IN, L=0.625 * IN, head_d=0.270 * IN, head_h=0.090 * IN),
    "90031A201": dict(kind="flat", d=0.164 * IN, L=1.25 * IN, head_d=0.332 * IN, head_h=0.1 * IN, key=3),
    "93975A740": dict(kind="weld_nut", d=8, af=t.HP_BOX_NUT_W, h=t.HP_BOX_NUT_H),
}
_NUT10 = dict(kind="rivnut", d=10, flange_d=t.LT_FRAME_RIVNUT_FL_D, flange_t=t.LT_FRAME_RIVNUT_FL_T, body_d=t.LT_FRAME_RIVNUT_BODY_D, drill=t.LT_FRAME_RIVNUT_BODY_D)
CATALOG |= {"95105A207": _NUT10 | dict(L=20.5, set_L=t.LT_FRAME_RIVNUT_SET_L, grip=(3.8, 7.9)), "95105A199": _NUT10 | dict(L=17.5, set_L=11.9, grip=(0.7, 3.8))}

R, RT, SK = t.BRACE_RHS, t.LT_FRAME_T, t.PANEL_SKIN_T
WELD, DARK, SEAL, PLASTIC, ZINC = "#CC4422", "#40444A", "#5A3020", "#4A6A8A", "#C08040"
YS0, YS1 = t.HP_STILE_YD0, t.HP_STILE_YD0 + R                                # free-edge stile
YP0 = t.PIVOT_YD - t.HP_STILE_W                                             # pivot-edge stile
YJ, YJ2 = t.HP_JAMB_YD_L, t.HP_JAMB_YD_R                                    # near faces of the two jambs
ZB, ZT, ZH = t.HP_STILE_Z0, t.PANEL_Z_TOP, t.LT_CAGE_TOP - R
ZC = t.HP_CORNER_Z_TOP                                                      # top of whatever stands under the corner castings
CL, CR = t.DRUM_CAGE_YD_L, t.DRUM_CAGE_YD_R
XF, C0, C1 = t.BAY_FRONT_X, t.LT_CAGE_BOT, t.LT_CAGE_TOP
FB, FD, FY = t.HP_FIXED_BOX_T, t.PANEL_CORNER_T - t.HP_FIXED_PLY_T, t.HP_FIXED_BOX_YD1      # fixed box: wall, depth, end
PX, PY = t.PIVOT_X, t.PIVOT_YD
AX, AT = t.PANEL_CORNER_T - t.APRON_STRIP_T, t.APRON_STRIP_T                # apron exterior face, ply
Z_CHAM, LIP0 = t.APRON_BASE_TOP - t.APRON_CHAM, ZB - t.APRON_LIP_DROP
B2_1 = LIP0 - t.APRON_B2_GAP
B2_0 = B2_1 - t.APRON_B2_H
STRIPS = {"near": (0, YJ), "far": (YJ2 + R, t.C_WID - t.APRON_FIX_W)}
LATCH_YDS = {"near": (t.APRON_LATCH_IN_STILE, YJ - t.APRON_LATCH_IN_BAY), "far": (STRIPS["far"][0] + t.APRON_LATCH_IN_BAY, STRIPS["far"][1] - t.APRON_LATCH_IN_STILE)}
PIVOT_LEAF = t.APRON_PIVOT_LEAF
B2_END = {"near": STRIPS["near"][1], "far": STRIPS["far"][1] - t.APRON_PIVOT_LAP}      # the far batten stops short of the pivot corner's backing
CENTER = (t.PANEL_CORNER_YD_L, t.PANEL_CORNER_YD_R)
OPEN_W = t.HP_FACE_OPEN_W
OPEN_MARGIN = 430                                                          # face-skin opening: above the bottom edge, below the top edge
CORR = t.CONTAINER_FLAT_X % t.CONTAINER_CORR_PITCH                         # near-wall corrugation: center of an inner flat
SHIM = t.PIVOT_ROOF_SHIM_N * t.LT_FRAME_WASHER_T


def fillet(p, a, b, run):
    """Fillet weld: legs a and b (vectors) from the corner line that starts at p and follows the vector run."""
    return K.bar([p, move(p, a, 1), move(p, b, 1)], run)


def hole(p, d, dia, L):
    return K.rod(p, d, dia / 2, L)


def corrugated(x0, x1, z0, z1):
    """Near side wall: trapezoidal sheet between the lining plane Yd 0 and the outside plane."""
    q, w, v, s, D = t.CONTAINER_CORR_CREST / 2, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY, t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH
    pts = []
    for k in range(-2, math.ceil(x1 / t.CONTAINER_CORR_PITCH) + 1):
        c = CORR + k * t.CONTAINER_CORR_PITCH
        pts += [(c - q, 0), (c + q, 0), (c + q + w, s - D), (c + q + w + v, s - D)]
    body = K.prism(pts + [(x, y - s) for x, y in reversed(pts)], z0, z1 - z0)
    return K.cut(body, K.box(x0 - 2000, -500, z0 - 1, 2000, 1000, z1 - z0 + 2), K.box(x1, -500, z0 - 1, 2000, 1000, z1 - z0 + 2))


def on_crest(x):
    """Is the wall sheet at this X at the lining plane (True) or at the outside plane?"""
    return abs((x - CORR + t.CONTAINER_CORR_PITCH / 2) % t.CONTAINER_CORR_PITCH - t.CONTAINER_CORR_PITCH / 2) <= t.CONTAINER_CORR_CREST / 2


def sleeve(x, z, od, bore):
    s, D = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH
    y = -D if on_crest(x) else s - D
    return K.cut(K.rod((x, y, z), (0, 1, 0), od / 2, D - s), K.rod((x, y - 1, z), (0, 1, 0), bore / 2, D))


# ── fixed parts ──
def door_frame(add):
    x0, y0, y1, F, D = t.DOOR_FRAME_X0, t.DOOR_FRAME_YD0, t.DOOR_FRAME_YD1, t.DOOR_FRAME_FACE, t.DOOR_FRAME_DEPTH
    W, L, T = t.DOOR_FRAME_W, t.DOOR_FRAME_STILE_L, t.DOOR_FRAME_T
    add("df-sill", "Door frame threshold", tube(x0, y0, 0, W, D, F, T, "y"), "steel", "sp-door-frame-rhs", DARK)
    add("df-stile-near", "Door frame near stile", tube(x0, y0, F, L, D, F, T, "z"), "steel", "sp-door-frame-rhs", DARK)
    add("df-stile-far", "Door frame far stile", tube(x0, y1 - F, F, L, D, F, T, "z"), "steel", "sp-door-frame-rhs", DARK)
    add("df-plate", "Door frame header plate", K.cut(K.box(t.HEADER_PLATE_X0, y0, t.HEADER_PLATE_Z0, t.HEADER_PLATE_T, W, t.HEADER_PLATE_H),
                                                    *(K.box(-99, a, ZC, 198, t.HEADER_PLATE_NOTCH + 9, 200) for a in (y0 - 9, y1 - t.HEADER_PLATE_NOTCH))), "steel", "door-header-plate", "#6A6E76")
    w = t.HP_FRAME_WELD
    for k, y in (("near", y0 + F), ("far", y1 - F)):
        s = 1 if k == "near" else -1
        add(f"w-df-{k}", "Fillet weld, stile → threshold", fillet((x0, y, F), (0, s * w, 0), (0, 0, w), (D, 0, 0)), "steel", "sp-door-fab", WELD, make="weld")


def boxes(add):
    z, h, G, P = ZB, ZC - ZB, t.HP_EPDM_GAP, t.HP_EPDM_W
    top = ZT - P                                                            # the top strip's lower edge
    far, W = t.HP_FAR_BOX_YD0, t.C_WID
    slot = [K.box(FD - FB - t.HP_LATCH_STRIKE_T - 1, t.HP_LATCH_YD - t.HP_LATCH_SLOT[0] / 2, q - t.HP_LATCH_SHANK_D / 2 - 1, 40, t.HP_LATCH_SLOT[0], t.HP_LATCH_SLOT[1]) for q in t.HP_LATCH_ZS]
    plate = lambda k, n, body: add(k, n, body, "steel", "door-box-plate", ST, moves=False)
    plate("bn-out", "Fixed left box, exterior wall", K.box(0, 0, z, FB, FY, h))
    plate("bn-in", "Fixed left box, interior wall", K.cut(K.box(FD - FB, 0, z, FB, FY, h), *slot))
    plate("bn-end", "Fixed left box, strike web", K.box(FB, FY - FB, z, FD - 2 * FB, FB, h))
    plate("bn-wall", "Fixed left box, wall-side web", K.box(FB, 0, z, FD - 2 * FB, FB, h))
    plate("bn-bot", "Fixed left box, bottom plate", K.box(FB, FB, z, FD - 2 * FB, FY - 2 * FB, FB))
    plate("bf-out", "Fixed far box, exterior wall", K.box(0, far, z, FB, W - far, h))
    plate("bf-in", "Fixed far box, interior wall", K.box(FD - FB, far, z, FB, W - far, h))
    plate("bf-end", "Fixed far box, swing-side web", K.box(FB, far, z, FD - 2 * FB, FB, h))
    plate("bf-wall", "Fixed far box, wall-side web", K.box(FB, W - FB, z, FD - 2 * FB, FB, h))
    for i, q in enumerate(t.HP_LATCH_ZS):
        y0 = t.HP_LATCH_YD - t.HP_LATCH_STRIKE_IN
        plate(f"bn-strike-{i}", "Cam-latch strike doubler", K.cut(K.box(FD - FB - t.HP_LATCH_STRIKE_T, y0, q - t.HP_LATCH_H / 2, t.HP_LATCH_STRIKE_T, FY - FB - y0, t.HP_LATCH_H), *slot))
    ny, nz = t.DOOR_TAB_PLY_NOTCH
    ply = K.prism([(FD, 0), (FD, FY), (FD + t.HP_FIXED_PLY_T, FY - t.HP_FIXED_PLY_T), (FD + t.HP_FIXED_PLY_T, 0)], z, h)
    add("bn-ply", "Fixed left ply, 12mm", K.cut(ply, *slot, *(K.box(FD - 1, -1, q - nz / 2, 20, ny + 1, nz) for q in t.DOOR_TAB_ZS)), "plywood", "door-fixed-left-ply", PLY)
    for q, i in ((q, i) for i, q in enumerate(t.DOOR_TAB_ZS)):
        x, H, T, B, bt = t.DOOR_TAB_X0, t.DOOR_TAB_H, t.DOOR_TAB_T, t.DOOR_TAB_BACK_W, t.DOOR_TAB_BACK_T
        add(f"bn-tab-{i}", "Wall tab", K.box(x, 0, q - H / 2, t.DOOR_TAB_L, T, H), "steel", "door-header-plate", ST)
        add(f"bn-back-{i}", "Wall tab outside plate", K.box(t.DOOR_TAB_BOLT_X - B / 2, -t.WALL_T - bt, q - B / 2, B, bt, B), "steel", "door-box-plate", ST)
        add(f"w-tab-{i}", "Fillet weld, wall tab → box", fillet((x, T, q - H / 2), (t.DOOR_TAB_WELD, 0, 0), (0, t.DOOR_TAB_WELD, 0), (0, 0, H)), "steel", "door-header-plate", WELD, make="weld")
        for s in (-1, 1):
            zb = q + s * t.DOOR_TAB_BOLT_DZ
            add(f"bn-sleeve-{i}{s}", "Crush sleeve", sleeve(t.DOOR_TAB_BOLT_X, zb, t.WALL_SLEEVE_OD, t.WALL_SLEEVE_ID), "steel", "bolt-m12x75", ST)
    for k, y in (("bn", t.HP_BOX_BOLT_YD), ("bf", W - t.HP_BOX_BOLT_YD)):
        for i, q in enumerate(t.HP_BOX_BOLT_ZS):
            add(f"{k}-spacer-{i}", "Box-bolt spacer sleeve", K.cut(K.rod((-G, y, q), (1, 0, 0), t.HP_BOX_SLEEVE_OD / 2, G), K.rod((-G - 1, y, q), (1, 0, 0), t.WALL_SLEEVE_ID / 2, G + 2)),
                "steel", "door-box-bolts-spacer", ST)
    add("bn-tie-spacer", "Tie-bolt washer stack, 7× M10", K.cut(K.rod((-G, t.DOOR_TIE_YD, t.DOOR_TIE_Z), (1, 0, 0), t.LT_FRAME_WASHER_OD / 2, t.DOOR_TIE_SPACER_N * t.LT_FRAME_WASHER_T),
                                                              K.rod((-G - 1, t.DOOR_TIE_YD, t.DOOR_TIE_Z), (1, 0, 0), 5.25, G + 2)), "steel", "door-frame-anchor-washer", ST, make="bought")
    # seals; the box bolts' spacers and the tie bolt's washers pass through the strips
    ys, ye = t.DOOR_FRAME_YD0, t.DOOR_FRAME_YD1
    rods = [K.rod((-G - 1, y, q), (1, 0, 0), t.HP_BOX_SLEEVE_OD / 2, G + 2) for y in (t.HP_BOX_BOLT_YD, W - t.HP_BOX_BOLT_YD) for q in t.HP_BOX_BOLT_ZS]
    rods.append(K.rod((-G - 1, t.DOOR_TIE_YD, t.DOOR_TIE_Z), (1, 0, 0), t.LT_FRAME_WASHER_OD / 2, G + 2))
    foam = lambda k, n, body: add(k, n, body, None, "panel-epdm-gasket", SEAL, make="bought", moves=False)
    foam("se-cut", "EPDM cut seal, fixed box → free-edge stile", K.box(0, FY, z, t.PANEL_CORNER_T, YS0 - FY, h))
    foam("se-cut-far", "EPDM cut seal, far box → pivot-edge stile", K.box(0, PY, z, FD, far - PY, h))
    foam("se-fix-top", "EPDM strip, fixed box top", K.cut(K.box(-G, ys + P, top, G, FY + t.HP_TOP_SEAL_PAST - ys - P, ZC - top), *rods))
    foam("se-fix-near", "EPDM strip, near edge", K.cut(K.box(-G, ys, z, G, P, h), *rods))
    foam("se-fix-far", "EPDM strip, far edge", K.cut(K.box(-G, ye - P, t.PANEL_FLOOR_GAP, G, P, ZC - t.PANEL_FLOOR_GAP), *rods))
    foam("se-fix-corner", "EPDM strip, past the pivot", K.box(-G, PY, top, G, ye - P - PY, ZC - top))
    fx, fd, ft = t.HP_CAST_FOAM
    x, a = t.HP_FOLD_FOAM_X, t.HP_FOLD_FOAM_T
    fold = [(x, 0), (x + a, 0)] + [(q, -t.side_wall_fold(q)) for q in (x + a, x)]
    for k, y in (("near", 0), ("far", W - fd)):
        post = K.box(-100, 0 if k == "near" else W - t.DOOR_REVEAL, ZC - 1, t.DOOR_POST_X_MAX - 6 + 100, t.DOOR_REVEAL, 20)
        add(f"se-cast-{k}", f"Casting foam pad, {k}", K.cut(K.box(t.HP_CAST_FOAM_X0, y, ZC, fx, fd, t.HP_CAST_Z0 - ZC), post), None, "door-casting-foam", SEAL, make="bought", moves=False)
        foam(f"se-fold-{k}", f"EPDM fold strip, {k} side wall", K.prism(fold if k == "near" else [(p, W - q) for p, q in fold], 0, t.HP_FOLD_FOAM_L))


def axle(add):
    z0, T, r = t.FLOOR_PLATE_T, t.PIVOT_PLATE_T, t.PIVOT_POST_OD / 2
    c0, c1, w = t.PIVOT_ROOF_CAP_Z0, t.PIVOT_ROOF_CAP_Z1, t.PIVOT_ROOF_W
    up = (0, 0, 1)
    P = lambda z: (PX, PY, z)
    add("pv-post", "Fixed pivot post", K.cut(K.rod(P(z0), up, r, c0 - z0), K.rod(P(z0 - 1), up, r - t.PIVOT_POST_T, c0)), "steel", "sp-pivot-post", ST)
    add("pv-plug", "Post-end plug, tapped M12", K.rod(P(c0 - t.PIVOT_ROOF_PLUG_T), up, t.PIVOT_ROOF_PLUG_D / 2, t.PIVOT_ROOF_PLUG_T), "steel", "sp-pivot-mounts", "#9AA0A8")
    add("pv-floor", "Pivot floor mount plate", K.cut(K.box(PX - t.PIVOT_PLATE_W / 2, PY - t.PIVOT_PLATE_D / 2, z0, t.PIVOT_PLATE_W, t.PIVOT_PLATE_D, T), K.rod(P(z0 - 1), up, r, T + 2)),
        "steel", "sp-pivot-plate", ST)
    y0, y1 = t.PIVOT_ROOF_CAP_YD
    add("pv-cap", "Roof bracket cap", K.box(PX - w / 2, y0, c0, w, y1 - y0, t.PIVOT_ROOF_CAP_T), "steel", "sp-pivot-plate", ST)
    e0, e1, wl = t.PIVOT_ROOF_EAR_YD0, t.PIVOT_ROOF_EAR_YD1, t.PIVOT_ROOF_EAR_WELD
    add("pv-ear", "Roof bracket ear", K.box(PX - w / 2, e0, c1, w, t.PIVOT_ROOF_EAR_T, t.PIVOT_ROOF_EAR_Z1 - c1), "steel", "sp-pivot-mounts", ST)
    for k, y, s in (("a", e0, -1), ("b", e1, 1)):
        add(f"w-ear-{k}", "Fillet weld, ear → cap", fillet((PX - w / 2, y, c1), (0, s * wl, 0), (0, 0, wl), (w, 0, 0)), "steel", "sp-pivot-mounts", WELD, make="weld")
    add("w-post", "Fillet weld, post → floor plate", K.shift(K.turned([(r, z0 + T), (r + 8, z0 + T), (r, z0 + T + 8)]), P(0)), "steel", "sp-pivot-mounts", WELD, make="weld")
    add("pv-collar", "Thrust collar", K.cut(K.rod(P(t.PIVOT_COLLAR_Z0), up, t.PIVOT_COLLAR_OD / 2, t.PIVOT_COLLAR_H), K.rod(P(t.PIVOT_COLLAR_Z0 - 1), up, r, 99)), "steel", "sp-thrust-collar", ST)
    lc = t.PIVOT_COLLAR_WELD
    add("w-collar", "Fillet weld, thrust collar → post", K.shift(K.turned([(r, t.PIVOT_COLLAR_Z0 - lc), (r + lc, t.PIVOT_COLLAR_Z0), (r, t.PIVOT_COLLAR_Z0)]), P(0)), "steel", "sp-pivot-mounts", WELD, make="weld")
    for i, dx in enumerate(t.PIVOT_ROOF_BOLT_DXS):
        at = (PX + dx, e1, t.PIVOT_ROOF_BOLT_Z)
        add(f"pv-shim-{i}", "Shim washers, M10", K.cut(K.rod(at, (0, 1, 0), t.LT_FRAME_WASHER_OD / 2, SHIM), K.rod(move(at, (0, 1, 0), -1), (0, 1, 0), 5.25, SHIM + 2)),
            "steel", "door-frame-anchor-washer", "#9AA0A8", make="bought")


def anchors(add):
    x, H, T, E = t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_HW, t.LT_STAY_PLATE_T, t.LT_STAY_EYE_T
    for k, z in zip(("bot", "top"), t.LT_STAY_ANCHOR_Z):
        add(f"st-in-{k}", "Stay anchor, inside plate", K.box(x - H, 0, z - H, 2 * H, T, 2 * H), "steel", "sp-stay-anchor-plate", ST)
        add(f"st-out-{k}", "Stay anchor, outside plate", K.box(x - H, -t.WALL_T - T, z - H, 2 * H, T, 2 * H), "steel", "sp-stay-anchor-plate", ST)
        body, r, w = eye((x, T, z), (0, 1, 0))
        add(f"st-eye-{k}", "Stay eye, wall", body, "steel", "sp-stay-eye", "#9AA0A8")
        w = t.LT_STAY_EYE_WELD
        for s in (-1, 1):
            add(f"w-st-{k}{s}", "Fillet weld, eye → anchor plate", fillet((x - r, T, z + s * E / 2), (0, w, 0), (0, 0, s * w), (2 * r, 0, 0)), "steel", "sp-wall-stays", WELD, make="weld")
        for i, (dx, dz) in enumerate((a, b) for a in (-1, 1) for b in (-1, 1)):
            q = t.LT_STAY_BOLT_OFF
            add(f"st-sleeve-{k}{i}", "Crush sleeve", sleeve(x + dx * q, z + dz * q, t.LT_STAY_SLEEVE_OD, t.LT_STAY_SLEEVE_ID), "steel", "sp-stay-wall-sleeve", ST)


def eye(p, d):
    """Stay eye standing on the face point p along the plan direction d: → (solid, half width, None)."""
    r, L, E = t.LT_STAY_EYE_W / 2, t.LT_STAY_EYE_L, t.LT_STAY_EYE_T
    c = (d[1], -d[0])
    at = lambda u, v: (p[0] + d[0] * u + c[0] * v, p[1] + d[1] * u + c[1] * v)
    arc = [at(L - r + r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in range(0, 181, 9)]
    body = K.prism([at(0, r)] + arc + [at(0, -r)], p[2] - E / 2, E)
    return K.cut(body, K.rod((*at(t.LT_STAY_EYE_PIN, 0), p[2] - E), (0, 0, 1), t.LT_STAY_EYE_HOLE / 2, 2 * E)), r, None


def apron(add):
    reg, z0, Z = "panel-bottom-apron", t.FLOOR_PLATE_T, t.APRON_BASE_TOP
    base = K.box(AX, 0, z0, AT, t.C_WID, Z - z0)
    seat = [K.bar([(AX - 1, y0, Z_CHAM - 1), (AX - 1, y0, Z + 1), (AX + AT + 1, y0, Z + 1)], (0, y1 - y0, 0)) for y0, y1 in STRIPS.values()]
    add("ap-base", "Apron base, full width", K.cut(base, *seat), "plywood", reg, PLY)
    add("ap-pack", "Apron base packer bar, 5/16 × 1in", K.box(AX, 0, 0, t.APRON_PACK_W, t.LEFT_SUBPLATE_YD0, t.APRON_PACK_T), "steel", "ibcf-bar-cleat-leg", ST)
    BL, BR = t.APRON_BRUSH_YD
    h0, h1, w, T, c = t.APRON_HOLDER_Z0, t.APRON_HOLDER_Z1, t.APRON_HOLDER_WALL, t.APRON_HOLDER_T, t.APRON_HOLDER_CH_H
    x, b, m = t.PANEL_CORNER_T, t.APRON_HOLDER_LIP, h1 - c
    prof = [(x, h0), (x + w, h0), (x + w, m), (x + T, m), (x + T, h1), (x + T - (T - b) / 2, h1), (x + T - (T - b) / 2, h1 - w), (x + T - w, h1 - w), (x + T - w, m + w), (x + w, m + w), (x + w, h1 - w),
            (x + (T - b) / 2, h1 - w), (x + (T - b) / 2, h1), (x, h1)]
    add("ap-holder", "Brush holder (8813T54)", K.bar([(a, BL, q) for a, q in prof], (0, BR - BL, 0)), "6063", "panel-apron-brush-holder", AL)
    cx, bk = x + T / 2, t.APRON_BRUSH_BACKING
    add("ap-brush-back", "Brush backing, stainless", K.box(cx - bk / 2, BL, t.APRON_BRUSH_Z0, bk, BR - BL, bk), "stainless", "panel-apron-brush", SS, make="bought", plain=True)
    top = t.APRON_BRUSH_Z0 + t.APRON_BRUSH_H
    add("ap-brush", "Strip brush bristles (74715T207)", K.box(cx - 1, BL, t.APRON_BRUSH_Z0 + bk, 2, BR - BL, top - t.APRON_BRUSH_Z0 - bk), None, "panel-apron-brush", "#1A1A1A", make="bought")
    add("ap-lip-fixed", "Fixed lip cleat, under the fixed box", K.box(AX - AT, 0, LIP0, AT, FY, ZB - LIP0), "plywood", reg, "#B8925A")


# ── the swinging leaf ──
def leaf(add):
    reg = "panel-rhs-frame"
    M = lambda k, n, body, q=reg: add(k, n, body, "steel", q, ST)
    M("lf-stile", "Leaf free-edge stile", tube(0, YS0, ZB, ZT - ZB, R, R, RT, "z"))
    M("lf-pivot", "Leaf pivot-edge stile", tube(t.HP_STILE_X0, YP0, ZB, ZC - ZB, t.HP_STILE_W, t.HP_STILE_W, RT, "z"))
    x, y, a, T = t.HP_STILE_X0 + RT, YP0 + RT, t.HP_STILE_W - 2 * RT, t.HP_STILE_CAP_T
    for k, z, z0, up in (("foot", ZB, ZB, -1), ("top", ZC, ZC - T, 1)):
        bead = K.join(*cap_weld(x, y, a, a, z, t.HP_FRAME_WELD, up))
        M(f"lf-pivot-cap-{k}", f"Leaf pivot-edge stile end plate, {k}", K.cut(K.box(x, y, z0, a, a, T), bead), "ibcf-bar-packer")
        add(f"w-pivot-cap-{k}", "Bevel weld W8, end plate → pivot-edge stile", bead, "steel", "sp-door-fab", WELD, make="weld")
    M("lf-jamb-near", "Center-zone jamb, near", tube(0, YJ, t.HP_JAMB_Z0, t.HP_FRAME_JAMB_L, R, R, RT, "z"))
    M("lf-jamb-far", "Center-zone jamb, far", tube(0, YJ2, t.HP_JAMB_Z0, t.HP_FRAME_JAMB_L, R, R, RT, "z"))
    for k, y in (("near", YJ), ("far", YJ2)):
        M(f"lf-jamb-cap-{k}", f"Jamb foot cap, {k}", K.box(0, y, t.HP_JAMB_Z0 - t.HP_TUBE_CAP_T, R, R, t.HP_TUBE_CAP_T), "xport-recess-box")
    M("lf-top", "Leaf top rail", tube(0, YS1, t.HP_TOP_RAIL_Z0, YP0 - YS1, t.HP_TOP_RAIL_D, R, RT, "y"), "panel-top-rail")
    for k, y0, y1 in (("near", YS1, YJ), ("far", YJ2 + R, YP0)):
        M(f"lf-beam-{k}-bot", f"{k.title()} bay bottom beam", tube(0, y0, ZB, y1 - y0, R, R, RT, "y"))
        M(f"lf-beam-{k}-top", f"{k.title()} bay top beam", tube(0, y0, ZH, y1 - y0, R, R, RT, "y"))
    w = t.HP_FRAME_WELD
    W = lambda k, n, body, q="sp-door-fab": add(k, n, body, "steel", q, WELD, make="weld")
    for i, (y, s) in enumerate(((YS1, 1), (YP0, -1))):
        W(f"w-top-{i}", "Fillet weld W1, top rail → stile", fillet((0, y, t.HP_TOP_RAIL_Z0), (0, s * w, 0), (0, 0, -w), (t.HP_TOP_RAIL_D, 0, 0)))
    for k, z in (("bot", ZB), ("top", ZH)):
        for i, (y, s) in enumerate(((YS1, 1), (YJ, -1), (YJ2 + R, 1), (YP0, -1))):
            up = 1 if k == "bot" else -1
            W(f"w-beam-{k}{i}", f"Fillet weld {'W2' if k == 'bot' else 'W3'}, bay beam → vertical", fillet((0, y, z + (R if up > 0 else 0)), (0, s * w, 0), (0, 0, up * w), (R, 0, 0)))
    for k, y in (("near", YJ), ("far", YJ2)):
        for i, s in enumerate((-1, 1)):
            W(f"w-jamb-{k}{i}", "Fillet weld W4, jamb → top rail", fillet((0, y + (R if s > 0 else 0), t.HP_TOP_RAIL_Z0), (0, s * w, 0), (0, 0, -w), (t.HP_TOP_RAIL_D, 0, 0)))
        y, s = (YJ + R, 1) if k == "near" else (YJ2, -1)
        for i, z in enumerate(range(int(C0 + R) + 50, int(C1 - R), t.HP_JAMB_STITCH_P)):
            W(f"w-stitch-{k}{i}", "Stitch weld W5, jamb → cage post", fillet((t.DRUM_CAGE_X1, y, z), (0, s * w, 0), (0.8, 0, 0), (0, 0, t.HP_JAMB_STITCH_L)))
    # stay eyes on the near bay beams
    we, E = t.LT_STAY_EYE_WELD_PANEL, t.LT_STAY_EYE_T
    for k, z in zip(("bot", "top"), t.LT_STAY_Z):
        body, r, _ = eye((0, t.LT_STAY_PANEL_YD, z), (-1, 0, 0))
        add(f"pe-{k}", "Stay eye, panel", body, "steel", "sp-stay-eye", "#9AA0A8")
        for i, s in enumerate((-1, 1)):
            W(f"w-pe-{k}{i}", "Fillet weld, eye → bay beam", fillet((0, t.LT_STAY_PANEL_YD - r, z + s * E / 2), (-we, 0, 0), (0, 0, s * we), (0, 2 * r, 0)), "sp-wall-stays")


def skins(add):
    L, H, T, C, so = t.HP_UCH_LEG, t.HP_UCH_H, t.HP_UCH_T, t.HP_NOTCH_CLR, t.HP_SKIN_STANDOFF
    W = t.HP_UCH_W
    for bay, y0, y1, z0, z1 in t.HP_CORNER_BAYS:
        n = bay.lower()
        gy, gz = t.hp_skin_gap(y1 - y0 + 2 * L), t.hp_skin_gap(z1 - z0 + 2 * L)
        a0, a1, b0, b1 = y0 - L + gy, y1 + L - gy, z0 - L + gz, z1 + L - gz
        yc = (y0 + y1) / 2
        for face, sg, xf in (("ext", -1, 0), ("int", 1, R)):
            cz = t.HP_NOTCH_CLR_Z[bay]
            cuts = [(p - cz, q + cz) for p, q in t.HP_SKIN_NOTCHES[bay]] if sg > 0 else []
            x = xf + so if sg > 0 else -so - SK
            edge = y0 + C if n == "near" else y1 - C
            bite = [K.box(x - 9, min(edge, edge - 99 if n == "near" else edge), p, 30, 99, q - p) for p, q in cuts]
            word = "exterior" if sg < 0 else "interior"
            add(f"sk-{n}-{face}", f"{bay.title()} corner skin, {word}", K.cut(K.box(x, a0, b0, SK, a1 - a0, b1 - b0), *bite), "HDPE", "panel-pp-skins", PLASTIC, alpha=0.6)
            xo = xf if sg > 0 else -W
            for e, (p0, p1, q0, q1) in {"near": (y0 - H, y0, z0 - H, z1 + H), "far": (y1, y1 + H, z0 - H, z1 + H), "bot": (y0, y1, z0 - H, z0), "top": (y0, y1, z1, z1 + H)}.items():
                body = K.box(xo, p0, q0, W, p1 - p0, q1 - q0)
                g = T if e in ("near", "bot") else -99
                slot = K.box(xo + T, p0 + g, q0 - 9, W - 2 * T, p1 - p0 + 99 - T + (T if g > 0 else 0), q1 - q0 + 18) if e in ("near", "far") else \
                    K.box(xo + T, p0 - 9, q0 + g, W - 2 * T, p1 - p0 + 18, q1 - q0 + 99 - T + (T if g > 0 else 0))
                own = [K.box(xo - 1, p0 - 1, p, W + 2, H + 2, q - p) for p, q in cuts] if e == n else []
                add(f"uc-{n}-{face}-{e}", f"U-channel 9001K936, {n} {word}, {e} edge", K.cut(body, slot, *own), "6063", "panel-u-channel", AL)
                fx, FW, FT = (xo + W - T - t.HP_FELT_T if sg > 0 else xo + T), t.HP_FELT_W, t.HP_FELT_T
                strip = {"near": (y0 - FW, z0 - H, FW, z1 - z0 + 2 * H), "far": (y1, z0 - H, FW, z1 - z0 + 2 * H), "bot": (y0, z0 - FW, y1 - y0, FW), "top": (y0, z1, y1 - y0, FW)}[e]
                add(f"ft-{n}-{face}-{e}", f"Felt strip, {n} {word}, {e} edge", K.cut(K.box(fx, *strip[:2], FT, *strip[2:]), *own), "felt", "panel-skin-felt", "#101010")
            A, a = t.HP_RIB_W, t.HP_RIB_T
            xr = xf + sg * so
            ang = [(xr, yc - A / 2), (xr, yc + A / 2), (xr - sg * a, yc + A / 2), (xr - sg * a, yc + a / 2), (xr - sg * A, yc + a / 2), (xr - sg * A, yc - a / 2), (xr - sg * a, yc - a / 2), (xr - sg * a, yc - A / 2)]
            add(f"rib-{n}-{face}", f"Rib angle, {n} {word}", K.prism(ang, z0, z1 - z0 - t.HP_RIB_TOP_GAP), "6061", "panel-corner-stiffener", AL)


def rib_zs(z0, z1):
    """Rib rivet heights at the pitch, centered on the rib; rib_datum() is the one with a round hole."""
    n = int((z1 - z0) // t.HP_SKIN_RIVET_P) + 1
    return [(z0 + z1) / 2 + (k - (n - 1) / 2) * t.HP_SKIN_RIVET_P for k in range(n)]


def rib_datum(z0, z1):
    zs = rib_zs(z0, z1)
    return zs[len(zs) // 2]


def latches(add):
    xf, y, H = t.HP_LATCH_FACE_X, t.HP_LATCH_YD, t.HP_LATCH_H
    xt, xc, sh = xf - t.HP_LATCH_TAB_T, xf - t.HP_LATCH_CAM_D, t.HP_LATCH_SHANK_D / 2
    for i, z in enumerate(t.HP_LATCH_ZS):
        add(f"la-bar-{i}", "Latch stand-off bar", K.box(R, YS1 - t.HP_LATCH_BAR_W, z - H / 2, xt - R, t.HP_LATCH_BAR_W, H), "steel", "sp-door-fab", ST)
        y0 = y - t.HP_LATCH_TAB_IN
        add(f"la-tab-{i}", "Latch bridge tab", K.cut(K.box(xt, y0, z - H / 2, t.HP_LATCH_TAB_T, YS1 - y0, H), hole((xt - 1, y, z), (1, 0, 0), 2 * sh + 0.5, 20)), "steel", "sp-door-fab", ST)
        ar, x1 = t.HP_LATCH_ARM_D / 2, xf + t.HP_LATCH_HEAD_L
        xa = x1 - 10 + t.HP_LATCH_ARM_L
        add(f"la-latch-{i}", "Cam latch 1619A74", K.join(K.rod((xf, y, z), (1, 0, 0), t.HP_LATCH_HEAD_D / 2, t.HP_LATCH_HEAD_L), K.rod((xc, y, z), (1, 0, 0), sh, xf - xc),
                                                       K.rod((x1 - 10, y, z), (1, 0, 0), ar, t.HP_LATCH_ARM_L), K.ball((xa, y, z), ar), K.rod((xa, y, z), (0, 0, 1), ar, 60)),
            None, "panel-cam-latch", "#8A8F98", make="bought", plain=True)
        add(f"la-cam-{i}", "Cam of the 1619A74", K.box(xc - t.HP_LATCH_CAM_T, y - t.HP_LATCH_CAM_REACH - sh, z - sh, t.HP_LATCH_CAM_T, t.HP_LATCH_CAM_REACH + 2 * sh, 2 * sh), None, "panel-cam-latch", "#7A6A9A", make="bought", plain=True)
        for j, x in enumerate((R, xt)):
            add(f"w-la-{i}{j}", "Fillet weld W7, latch bracket", fillet((x, YS1 - t.HP_LATCH_BAR_W, z - H / 2), (4 if j == 0 else -4, 0, 0), (0, -4, 0), (0, 0, H)) if j else
                fillet((R, YS1 - t.HP_LATCH_BAR_W, z - H / 2), (4, 0, 0), (0, -4, 0), (0, 0, H)), "steel", "sp-door-fab", WELD, make="weld")


def handle(add):
    face, yc, zc = R + SK, t.HP_PULL_HANDLE_YD, t.HP_PULL_HANDLE_Z
    L, FT, FH, FW, r = t.HP_PULL_HANDLE_L, t.HP_PULL_HANDLE_FOOT_T, t.HP_PULL_HANDLE_FOOT_H, t.HP_PULL_HANDLE_FOOT_W, t.HP_PULL_HANDLE_BAR_D / 2
    xg, grip = face + t.HP_PULL_HANDLE_STANDOFF - r, L / 2 - FH - t.HP_PULL_HANDLE_RAMP
    body = [K.rod((xg, yc, zc - grip), (0, 0, 1), r, 2 * grip)]
    for s in (-1, 1):
        body.append(K.box(face, yc - FW / 2, min(zc + s * (L / 2 - FH), zc + s * L / 2), FT, FW, FH))
        p, q = (face + FT / 2, yc, zc + s * (L / 2 - FH)), (xg, yc, zc + s * grip)
        n = math.dist(p, q)
        body += [K.cut(b, K.box(face - 50, yc - 50, zc - L, 50, 100, 2 * L)) for b in (K.rod(p, tuple((v - u) / n for u, v in zip(p, q)), r, n), K.ball(p, r))] + [K.ball(q, r)]
    add("ph-handle", "Pull handle (1871A65)", K.join(*body), "steel", "panel-grab-handle", "#303030", make="bought")


def band(add):
    y0, z1 = t.FAN_B_BAND_YC - t.FAN_B_BAND_W_CUT / 2, t.PANEL_FAN_BAND_Z
    y1, z0, T = y0 + t.FAN_B_BAND_W_CUT, z1 - t.FAN_B_BAND_H_CUT, t.PANEL_FAN_PLY_T
    yc, zc, X = t.FAN_B_YD, t.FAN_B_H, (1, 0, 0)
    cuts = [K.box(-1, yc - t.LOUVRE_CUT_W / 2, zc - t.LOUVRE_CUT_H / 2, T + 2, t.LOUVRE_CUT_W, t.LOUVRE_CUT_H)]
    for y, z in pockets():
        cuts += [hole((-1, y, z), X, t.FAN_B_POCKET_D, t.FAN_B_POCKET_DEPTH + 1), hole((-1, y, z), X, 7.2, T + 2)]
    cuts += [hole((-1, y, z), X, t.SMS14_PILOT_D, 16) for y, z in pilots()]
    tees = [*tee_nuts()]
    for y, z in tees:
        cuts += [hole((-1, y, z), X, 10, T + 2), hole((-1, y, z), X, 23, 1.4 + 1)]
    add("fb-ply", "Fan-B mount band, 18mm ply", K.cut(K.box(0, y0, z0, T, y1 - y0, z1 - z0), *cuts), "plywood", "panel-fanb-ply", PLY, alpha=0.8)
    cl, ch = t.HP_BAND_CLEAT_T, t.HP_BAND_CLEAT_H
    add("fb-cleat", "Fan-B band top cleat", K.box(T, y0, z1 - ch, cl, y1 - y0, ch), "plywood", "panel-fanb-band-fix", "#D8B878")
    for i, (y, z) in enumerate(tees):
        body = K.join(hole((0, y, z), X, 22, 1.4), hole((0, y, z), X, 9.4, 17.3))
        add(f"fb-tee-{i}", "M8 pronged tee-nut", body if i < 6 else K.cut(body, hole((-1, y, z), X, 6.8, 20)), "steel", "shelf-tnut-m8", ZINC, make="bought")
    TT, TL, TH = t.HP_BAND_TAB_T, t.HP_BAND_TAB_L, t.HP_BAND_TAB_H
    for k, ya, s in (("stile", t.FAN_B_BAND_Y0, 1), ("jamb", t.FAN_B_BAND_Y0 + t.FAN_B_BAND_W, -1)):
        for i, q in enumerate(t.HP_BAND_TAB_ZS):
            z = z0 + q - TH / 2
            add(f"fb-tab-{k}{i}", f"Frame tab, {k}", K.box(T, min(ya, ya + s * TL), z, TT, TL, TH), "steel", "panel-fanb-band-fix", ST)
            add(f"w-tab-{k}{i}", "Fillet weld, frame tab", fillet((T + TT, ya, z), (6, 0, 0), (0, s * 6, 0), (0, 0, TH)), "steel", "panel-fanb-band-fix", WELD, make="weld")


def pockets():
    """Louvre stud centers: a pair of columns, three high."""
    return [(t.FAN_B_YD + s * t.LOUVRE_STUD_PX / 2, t.FAN_B_H + k * t.LOUVRE_STUD_PZ / 2) for s in (-1, 1) for k in (-1, 0, 1)]


def pilots():
    return [(t.FAN_B_YD + a * t.FAN_B_ADAPT_SCR_Y, t.FAN_B_H + b * t.FAN_B_ADAPT_SCR_Z) for a in (-1, 1) for b in (-1, 1)]


def tee_nuts():
    """The six frame-tab bolts, then the two duct-flange bolts."""
    z0 = t.PANEL_FAN_BAND_Z - t.FAN_B_BAND_H_CUT
    a, b = t.FAN_B_BAND_Y0 + t.HP_BAND_TAB_BOLT, t.FAN_B_BAND_Y0 + t.FAN_B_BAND_W - t.HP_BAND_TAB_BOLT
    return [(y, z0 + q) for y in (a, b) for q in t.HP_BAND_TAB_ZS] + [(t.FAN_B_YD, t.FAN_B_H + s * DUCT_TEE / 2) for s in (-1, 1)]


DUCT_TEE = t.DUCT_HEIGHT + 30                                              # duct mounting-flange bolts, top to bottom


def bay(add):
    T, D, h = t.BAY_WALL_T, t.BAY_BACK_X - XF, C1 - C0
    sheet = lambda k, n, body, q="panel-b2-bay": add(k, n, body, "HDPE", q, PLASTIC, alpha=0.5)
    sheet("by-near", "Bay wall, near", K.box(XF, CL - T, C0, D, T, h))
    sheet("by-far", "Bay wall, far", K.box(XF, CR, C0, D, T, h))
    sheet("by-roof", "Bay roof cap", K.box(XF, CL - T, C1, D, CR - CL + 2 * T, T))
    sheet("by-floor", "Bay floor cap", K.box(XF, CL - T, C0 - T, D, CR - CL + 2 * T, T))
    A, a = t.LT_BAY_EDGE_L_LEG, t.LT_BAY_EDGE_L_T
    for k, y, s in (("near", CL - T - a, 1), ("far", CR + T + a, -1)):
        ang = [(XF - a, y), (XF + A, y), (XF + A, y + s * a), (XF, y + s * a), (XF, y + s * A), (XF - a, y + s * A)]
        add(f"by-angle-{k}", f"Mouth-edge angle, {k}", K.prism(ang, C0, h), "6061", "panel-bay-edge-angle", AL)
    z0, z1, m = t.PANEL_FLOOR_GAP, ZT, (CL + CR) / 2
    (e0, e1), (i0, i1), n, ze = t.HP_FACE_SKIN_EXT_YD, t.HP_FACE_SKIN_INT_YD, t.HP_FACE_SKIN_NOTCH, t.HP_FACE_SKIN_EXT_Z1
    notch = [K.box(-99, y, ze - n, 200, n + 1, n + 1) for y in (e0 - 1, e1 - n)]
    opening = K.box(-99, m - OPEN_W / 2, z0 + OPEN_MARGIN, 300, OPEN_W, z1 - z0 - 2 * OPEN_MARGIN)
    grips = [hole((R - 1, t.HP_PULL_HANDLE_YD, z), (1, 0, 0), t.HP_RIVNUT_FLANGE_D + 0.3, 9) for z in handle_zs()]
    sheet("cs-ext", "Center-zone face skin, exterior", K.cut(K.box(t.HP_FACE_SKIN_EXT_X, e0, z0, SK, e1 - e0, ze - z0), opening, *notch), "panel-pp-skins")
    sheet("cs-int", "Center-zone face skin, interior", K.cut(K.box(R, i0, z0, SK, i1 - i0, z1 - z0), opening, *grips), "panel-pp-skins")
    rows, d = t.HP_SLOT_STRIP_RIVET_ZS, t.LT_RIVET_HOLE
    for i, (k, (y0, y1)) in enumerate(zip(("near", "center", "far"), t.HP_SLOT_STRIP_YDS)):
        a, b = t.HP_SLOT_STRIP_CAP_Z if k == "center" else t.HP_SLOT_STRIP_Z[0], t.HP_SLOT_STRIP_Z[1]
        ys, u = t.hp_slot_strip_rivets(y0, y1), (t.HP_SLOT_STRIP_SLOT_L - d) / 2
        slots = [K.join(K.box(-9, y - u, z - d / 2, 18, 2 * u, d), hole((-9, y - u, z), (1, 0, 0), d, 18), hole((-9, y + u, z), (1, 0, 0), d, 18))
                 for z, row in ((rows[1], ys), (rows[0], t.hp_slot_strip_low_rivets(y0, y1))) if k != "center" or z == rows[1]
                 for i, y in enumerate(row) if i != len(row) // 2]
        n0, n1, up = t.HP_SLOT_STRIP_NOTCH                      # round the transport eye on the beam
        cuts = [*slots, K.box(-9, n0, a - 1, 18, n1 - n0, up + 1)] if k == "near" else slots
        sheet(f"ss-{k}", f"Slot strip, {k}", K.cut(K.box(-SK, y0, a, SK, y1 - y0, b - a), *cuts), "panel-pp-skins")
    x, w = t.DRUM_CX - t.LT_SIDE_SEAL_T / 2, t.LT_SIDE_SEAL_T
    hn, hf = t.DRUM_CY - t.LT_HOUSING_R, t.DRUM_CY + t.LT_HOUSING_R
    for k, a, b in (("near", CL, hn), ("far", hf, CR)):
        add(f"se-side-{k}", f"Drum side light seal, {k}", K.box(x, a, t.LT_SIDE_SEAL_Z0, w, b - a, h - 100), None, "panel-epdm-gasket", SEAL, make="bought")
        fy, fz = t.LT_SIDE_FOOT
        add(f"se-foot-{k}", f"Drum side seal foot, {k}", K.box(x, b - fy if k == "near" else a, t.LT_SIDE_SEAL_Z0 - fz, w, fy, fz), None, "panel-epdm-gasket", SEAL, make="bought")


def handle_zs():
    return [t.HP_PULL_HANDLE_Z + s * (t.HP_PULL_HANDLE_L / 2 - t.HP_PULL_HANDLE_HOLE_IN - k * t.HP_PULL_HANDLE_HOLE_PITCH) for s in (-1, 1) for k in (0, 1)]


def hub(add):
    (h0, h1), up, r, b = t.PIVOT_HUB_Z, (0, 0, 1), t.PIVOT_HUB_OD / 2, t.PIVOT_BUSH_OD / 2
    P, post = (lambda z: (PX, PY, z)), t.PIVOT_POST_OD / 2
    ream = [K.rod(P(z), up, b, t.PIVOT_BUSH_L) for z in t.PIVOT_BUSH_Z]
    add("hb-tube", "Moving hub tube", K.cut(K.rod(P(h0), up, r, h1 - h0), K.rod(P(h0 - 1), up, HUB_BORE / 2, h1 - h0 + 2), *ream), "steel", "sp-pivot-hub", "#A8B0C0")
    for k, z in zip(("bot", "top"), t.PIVOT_BUSH_Z):
        add(f"hb-bush-{k}", f"iglide bushing JFM-9095-100, {k}", K.cut(K.rod(P(z), up, b, t.PIVOT_BUSH_L), K.rod(P(z - 1), up, BUSH_BORE / 2, 200)), "acetal", "sp-sleeve-bearings", "#D8C840", make="bought")
    z = h0 - t.PIVOT_THRUST_H
    add("hb-thrust", "Thrust bearing 51118", K.cut(K.rod(P(z), up, t.PIVOT_THRUST_OD / 2, t.PIVOT_THRUST_H), K.rod(P(z - 1), up, BUSH_BORE / 2, 99)), "steel", "sp-thrust-bearing", "#5A5AA0", make="bought")
    x0, H = t.HP_STILE_X0 + t.HP_STILE_W, t.HP_HINGE_BRKT_H
    for i, z in enumerate(t.HP_HINGE_BRKT_ZS):
        body = K.cut(K.box(x0, YP0, z, PX - x0, PY - YP0, H), K.rod(P(z - 1), up, r, H + 2))
        add(f"hb-brk-{i}", "Hinge bracket", body, "steel", "sp-hinge-bracket-stock", "#8890A0")
        for j, (zz, s) in enumerate(((z, -1), (z + H, 1))):
            add(f"w-brk-{i}{j}", "Fillet weld W6, bracket → stile", fillet((x0, YP0, zz), (6, 0, 0), (0, 0, s * 6), (0, PY - YP0, 0)), "steel", "sp-pivot-mounts", WELD, make="weld")
            arc = [(PX - math.sqrt(r * r - (y - PY) ** 2), y) for y in (YP0 + (PY - YP0) * q / 10 for q in range(11))]
            add(f"w-hub-{i}{j}", "Fillet weld W6, bracket → hub", K.cut(K.prism(arc + [(x - 6, y) for x, y in reversed(arc)], zz if s > 0 else zz - 5, 5), K.rod(P(zz - 9), up, r, 20)), "steel", "sp-pivot-mounts", WELD, make="weld")


HUB_BORE, BUSH_BORE = 3.5 * IN, 90                                         # DOM tube as bought; JFM-9095 and 51118 bore


def lip_and_strips(add):
    reg = "panel-bottom-apron"
    for k, (y0, y1) in STRIPS.items():
        a, b = (YS0, y1) if k == "near" else (y0, PIVOT_LEAF[1])
        add(f"ap-lip-{k}", f"Leaf lip cleat B1, {k}", K.box(AX - AT, a, LIP0, AT, b - a, ZB - LIP0), "plywood", reg, "#7FA8C9")
        body = K.bar([(AX, y0, Z_CHAM), (AX + AT, y0, t.APRON_BASE_TOP), (AX + AT, y0, ZB), (AX, y0, ZB)], (0, y1 - y0, 0))
        add(f"ap-strip-{k}", f"Pull-out apron strip, {k}", body, "plywood", reg, "#E0B050")
        add(f"ap-b2-{k}", f"Strip batten B2, {k}", K.box(AX - AT, y0, B2_0, AT, B2_END[k] - y0, t.APRON_B2_H), "plywood", reg, "#C89040")
        for i, y in enumerate(LATCH_YDS[k]):
            for where, x, s, jt, up in (("in", AX + AT, 1, t.APRON_BASE_TOP, 1), ("ex", AX - AT, -1, B2_1 + t.APRON_LATCH_GAP, -1)):
                draw_latch(add, f"{where}-{k}{i}", x, s, y, jt, up)


def pivot_leaf(add):
    """The pivot corner's swinging half, below the leaf between the pull-out strip and the pivot line: a plate on the lip cleat, the
    backing that laps the strip's end from the door side, and the seal that wipes the fixed base."""
    (y0, y1), z0, reg = PIVOT_LEAF, t.APRON_BASE_TOP + t.APRON_PIVOT_SEAL_T, "panel-bottom-apron"
    add("ap-lip-plate", "Leaf pivot-corner plate", K.box(AX, y0, z0, AT, y1 - y0, ZB - z0), "plywood", reg, "#7FA8C9")
    add("ap-lip-back", "Leaf pivot-corner backing", K.box(AX - t.APRON_PIVOT_BACK_T, y0 - t.APRON_PIVOT_LAP, z0, t.APRON_PIVOT_BACK_T, 2 * t.APRON_PIVOT_LAP, LIP0 - z0), "HDPE", "panel-hdpe-skins", "#26282C")
    add("ap-lip-seal", "Leaf pivot-corner EPDM", K.box(AX, y0, t.APRON_BASE_TOP, AT, y1 - y0, t.APRON_PIVOT_SEAL_T), None, "panel-epdm-gasket", SEAL, make="bought")


def pivot_fixed(add):
    """The pivot corner's fixed half, past the pivot line under the fixed far box: a plate on the base, its cleat, and the end seal."""
    (y0, y1), (z0, z1), reg = t.APRON_PIVOT_FIXED, t.APRON_PIVOT_CLEAT_Z, "panel-bottom-apron"
    add("ap-base-plate", "Apron pivot-corner fixed plate", K.box(AX, y0, t.APRON_BASE_TOP, AT, y1 - y0, ZB - t.APRON_BASE_TOP), "plywood", reg, "#B8925A")
    add("ap-base-cleat", "Apron pivot-corner cleat", K.box(AX - AT, y0, z0, AT, y1 - y0, z1 - z0), "plywood", reg, "#B8925A")
    add("ap-base-seal", "Apron pivot-corner EPDM", K.box(AX, PIVOT_LEAF[1], t.APRON_BASE_TOP, AT, t.APRON_PIVOT_SEAL_T, ZB - t.APRON_BASE_TOP), None, "panel-epdm-gasket", SEAL, make="bought")


def draw_latch(add, tag, x, s, y, jt, up):
    """Draw latch 1590A13 on the face at x (s = the way it stands out): the lever body on the `up` side of the joint at jt."""
    W, G, KH, BH, KT, PR = t.APRON_LATCH_W, t.APRON_LATCH_GAP, t.APRON_LATCH_KEEPER_H, t.APRON_LATCH_BODY_H, t.APRON_LATCH_KEEPER_T, t.APRON_LATCH_PRJ
    slab = lambda x0, x1, w, z0, z1: K.box(min(x + s * x0, x + s * x1), y - w / 2, min(z0, z1), x1 - x0, w, abs(z1 - z0))
    who = dict(make="bought")
    keep = K.join(slab(0, 1.6, W, jt - up * G, jt - up * (G + KH)), slab(0, KT, W * 0.6, jt - up * G, jt - up * (G + 8)))
    add(f"al-keep-{tag}", "Draw latch keeper", keep, "steel", "panel-apron-draw-latch", "#A8ACB4", **who)
    body = K.join(slab(0, 2, W, jt + up * G, jt + up * (G + BH)), slab(2, PR, W * 0.62, jt + up * (G + 14), jt + up * (G + BH - 8)))
    add(f"al-body-{tag}", "Draw latch lever body", body, "steel", "panel-apron-draw-latch", "#8A8F98", **who)
    a, b = jt - 15, jt + 15
    bail = K.join(*(K.box(min(x + s * (PR - 3), x + s * PR), y + q * (W / 2 - 3) - 1.25, a, 3, 2.5, b - a) for q in (-1, 1)), slab(PR - 3, PR, W - 6, a if up > 0 else b - 3, a + 3 if up > 0 else b))
    add(f"al-bail-{tag}", "Draw latch bail", bail, "steel", "panel-apron-draw-latch", "#6A7078", **who)


def stays(add):
    """The two turnbuckle stays pinned between the wall eyes and the panel eyes of the swung leaf."""
    a = math.radians(t.SWING_LOCK_DEG)
    x, y = -t.LT_STAY_EYE_PIN - PX, t.LT_STAY_PANEL_YD - PY
    h = (PX + x * math.cos(a) - y * math.sin(a), PY + x * math.sin(a) + y * math.cos(a))
    for k, ze, zp in zip(("bot", "top"), t.LT_STAY_ANCHOR_Z, t.LT_STAY_Z):
        E, H = (t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_T + t.LT_STAY_EYE_PIN, ze), (*h, zp)
        L = math.dist(E, H)
        u = tuple((q - p) / L for p, q in zip(E, H))
        n = (-u[1], u[0])
        b0, TL = (L - t.LT_STAY_TURN_L) / 2, t.LT_STAY_TURN_L
        add(f"ty-body-{k}", "Turnbuckle body 2996T533", K.rod(move(E, u, b0), u, t.LT_STAY_TURN_D / 2, TL), "steel", "sp-stay-turnbuckle", "#6A6A72", make="bought")
        for end, P0, s, reg in (("wall", E, 1, "sp-stay-jaw-lh"), ("panel", H, -1, "sp-stay-jaw-rh")):
            d = tuple(q * s for q in u)
            rod = K.rod(move(P0, d, STAY_JAW - 4), d, STAY_ROD / 2, b0 - STAY_JAW + 4)
            ears = [K.bar([tuple(move(move(P0, d, p), (*n, 0), q))[:2] + (P0[2] + z,) for p, q in ((-STAY_EAR, -STAY_EAR), (STAY_JAW, -STAY_EAR), (STAY_JAW, STAY_EAR), (-STAY_EAR, STAY_EAR))], (0, 0, STAY_EAR_T))
                    for z in (-STAY_JAW_W / 2, STAY_JAW_W / 2 - STAY_EAR_T)]
            bridge = K.bar([tuple(move(move(P0, d, p), (*n, 0), q))[:2] + (P0[2] - STAY_JAW_W / 2,) for p, q in ((STAY_JAW - 8, -STAY_EAR), (STAY_JAW, -STAY_EAR), (STAY_JAW, STAY_EAR), (STAY_JAW - 8, STAY_EAR))], (0, 0, STAY_JAW_W))
            add(f"ty-jaw-{end}-{k}", f"Jaw end, {end} side", K.join(rod, bridge, *ears), "steel", reg, "#8A8A92", make="bought")
            add(f"ty-pin-{end}-{k}", "Clevis pin, 5/8in", K.rod((P0[0], P0[1], P0[2] - STAY_PIN_L / 2), (0, 0, 1), STAY_PIN / 2, STAY_PIN_L), "steel", reg, "#707680", make="bought", plain=True)


STAY_JAW, STAY_JAW_W, STAY_EAR, STAY_EAR_T, STAY_ROD, STAY_PIN, STAY_PIN_L = t.LT_STAY_EYE_L, 49, 17.5, 12.7, 19, 15.8, 61     # 3001T514/714 jaw, 3/4in-10, 5/8in pin
STAY_L = [math.dist((t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_T + t.LT_STAY_EYE_PIN, a),
                    (*(lambda x, y, c, s: (PX + x * c - y * s, PY + x * s + y * c))(-t.LT_STAY_EYE_PIN - PX, t.LT_STAY_PANEL_YD - PY, math.cos(math.radians(t.SWING_LOCK_DEG)), math.sin(math.radians(t.SWING_LOCK_DEG))), b))
          for a, b in zip(t.LT_STAY_ANCHOR_Z, t.LT_STAY_Z)]


# ── neighbors ──
def container(add):
    ply, W, H = t.CONTAINER_FLOOR_PLY_T, t.C_WID, t.C_HGT
    ctx = dict(make="context", moves=False)
    x0, x1, up = t.CONTAINER_DOOR_END_X, 1900, (0, 0, 1)
    bolts = [(PX + a * t.PIVOT_PLATE_BOLT_DX, PY + b * t.PIVOT_PLATE_BOLT_DY) for a in (-1, 1) for b in (-1, 1)]
    add("ctx-floor", "Container floor ply", K.cut(K.box(0, 0, -ply, x1, W, ply), *(K.rod((*q, -t.PIVOT_CBORE_DEPTH), up, t.PIVOT_CBORE_D / 2, 30) for q in bolts)), "plywood", "", "#D8C49A", **ctx)
    add("ctx-plate", "Left floor-anchor sub-plate", K.cut(K.box(0, t.LEFT_SUBPLATE_YD0, 0, t.PROC_TRAY_X_L, t.LEFT_SUBPLATE_YD1 - t.LEFT_SUBPLATE_YD0, t.FLOOR_PLATE_T), *(K.rod((*q, -1), up, t.PIVOT_SUBPLATE_HOLE_D / 2, 20) for q in bolts)),
        "steel", "walkway-floor-plate", "#A8ACB4", **ctx)
    add("ctx-sill", "Container door sill (assumed)", K.box(x0, 0, -t.DOOR_SILL_T, -x0, W, t.DOOR_SILL_T), "steel", "", "#D9C7A0", **ctx)
    x, h = t.DOOR_HEADER_X_MAX, H - t.DOOR_OPENING_H
    add("ctx-header", "Container door header (assumed)", tube(x - 60, 0, t.DOOR_OPENING_H, W, 60, h, t.LT_FRAME_T + 1, "y"), "steel", "", "#D9C7A0", **ctx)
    s, d = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH
    add("ctx-wall", "Container near wall", corrugated(-30, x1, 0, H), "steel", "", "#D9C7A0", **ctx)
    q, z = t.CONTAINER_TOP_RAIL, t.TOP_RAIL_Z0
    add("ctx-rail", "Container top side rail (assumed)", tube(x0, t.TOP_RAIL_YD0, z, x1 - x0, q, H - z, t.CONTAINER_TOP_RAIL_T, "x"), "steel", "", "#D9C7A0", **ctx)
    add("ctx-wall-far", "Container far wall", K.box(-30, W + d - s, 0, x1, s, z), "steel", "", "#D9C7A0", **ctx)
    for k, y in (("near", t.HP_CAST_YD - t.CONTAINER_CAST_W), ("far", W - t.HP_CAST_YD)):
        add(f"ctx-cast-{k}", "Container corner casting (nominal)", K.box(x0, y, t.HP_CAST_Z0, t.CONTAINER_CAST_L, t.CONTAINER_CAST_W, t.CONTAINER_CAST_H), "steel", "", "#D9C7A0", **ctx)
    add("ctx-roof", "Container roof sheet", K.box(x0, 0, H, x1 - x0, W + 30, t.CONTAINER_ROOF_SHEET_T), "steel", "", "#D9C7A0", **ctx)
    for k, y in (("near", -60), ("far", W + t.DOOR_REVEAL - 22)):
        inner = t.DOOR_REVEAL if k == "near" else W - t.DOOR_REVEAL
        y0, y1 = sorted((inner, inner - 70 if k == "near" else inner + 70))
        add(f"ctx-post-{k}", "Container corner post (assumed)", tube(x0, y0, 0, t.DOOR_OPENING_H, t.DOOR_POST_X_MAX - x0 - 6, y1 - y0, 6, "z"), "steel", "", "#D9C7A0", **ctx)


@functools.lru_cache(1)
def _cage():
    return [q for q in DR.housing() if q.make == "context"]


def cage(add):
    """The drum cage's members, in the panel's coordinates: the bay skins rivet to them."""
    for q in _cage():
        add("cg-" + q.key, q.name, K.shift(q.solid, (t.DRUM_CX, t.DRUM_CY, 0)), "steel", "sp-drum-cage", "#C4C6CC", make="context", moves=True)


def drum(add):
    """The drum and its fixed housing, in place."""
    for q in DR.build()[0]:
        if q.make != "context":
            add("dr-" + q.key, q.name, K.shift(q.solid, (t.DRUM_CX, t.DRUM_CY, 0)), q.mat, q.reg, q.color, make="context", moves=True, alpha=1.0, plain=q.plain)


# ── fasteners ──
def member(x, y, z):
    """Cage member that has material at this point."""
    for q in _cage():
        lo, hi = K.bounds(q.solid)
        p = (x - t.DRUM_CX, y - t.DRUM_CY, z)
        if all(a - 0.01 <= v <= b + 0.01 for a, v, b in zip(lo, p, hi)):
            return "cg-" + q.key
    raise RuntimeError(f"no cage member at {x}, {y}, {z}")


def spaced(a, b, first, pitch, last=None):
    """Rows the 3D model lays out: `first` in from a, at the pitch, stopping `last` short of b."""
    n = int((b - a - first - (last or first)) // pitch) + 1
    return [a + first + i * pitch for i in range(n)]


def joints():
    J = []
    add = lambda *a, **k: J.append(Joint(*a, **k))
    fixed = dict(moves=False)
    G, X, Y, Z = t.HP_EPDM_GAP, (1, 0, 0), (0, 1, 0), (0, 0, 1)
    neg = lambda d: tuple(-q for q in d)
    # door frame
    for y in t.HEADER_PLATE_BOLT_YDS:
        add("Header plate bolt", "91280A642", "door-frame-anchor-bolt", (-G, y, t.HEADER_PLATE_BOLT_Z), neg(X), ["df-plate"], t.HEADER_PLATE_T, "ctx-header", nut="95105A207", under=("91166A280",), wall=RT + 1, **fixed)
    for y in t.DOOR_SILL_SCREW_YDS:
        add("Sill screw", "90822A536", "door-sill-screw", (t.DOOR_STILE_X, y, t.DOOR_FRAME_FACE), neg(Z), ["df-sill"], t.DOOR_FRAME_FACE, "ctx-sill", hole=7, wall=t.DOOR_SILL_T, **fixed)
    # fixed boxes
    for k, y, s in (("bn", t.HP_BOX_BOLT_YD, "near"), ("bf", t.C_WID - t.HP_BOX_BOLT_YD, "far")):
        for i, z in enumerate(t.HP_BOX_BOLT_ZS):
            add("Box bolt" if k == "bn" else "Far box bolt", "91280A550", "door-box-bolts-m8", (t.DOOR_FRAME_X0, y, z), X, [f"df-stile-{s}", f"{k}-spacer-{i}", f"{k}-out"], t.DOOR_FRAME_DEPTH + G + FB, under=("91166A270",), back=("93975A740",), **fixed)
    add("Tie bolt", "91280A642", "door-frame-anchor-bolt", (t.HEADER_PLATE_X0, t.DOOR_TIE_YD, t.DOOR_TIE_Z), X, ["df-plate", "bn-tie-spacer"], -t.HEADER_PLATE_X0 - t.LT_FRAME_RIVNUT_FL_T, "bn-out", nut="95105A207",
        under=("91166A280",) * t.DOOR_TIE_HEAD_N, wall=FB, **fixed)
    m12 = dict(back=("91166A290", "91202A246", "90591A181"), **fixed)
    for i, q in enumerate(t.DOOR_TAB_ZS):
        for s in (-1, 1):
            add("Wall-tab bolt", "91263A945", "bolt-m12x70-flush", (t.DOOR_TAB_BOLT_X, -t.WALL_T - t.DOOR_TAB_BACK_T, q + s * t.DOOR_TAB_BOLT_DZ), Y, [f"bn-back-{i}", f"bn-sleeve-{i}{s}", "ctx-wall", f"bn-tab-{i}"],
                t.WALL_T + t.DOOR_TAB_BACK_T + t.DOOR_TAB_T, hole=13.5, **m12)
    # pivot
    top = t.FLOOR_PLATE_T + t.PIVOT_PLATE_T
    for a in (-1, 1):
        for b in (-1, 1):
            add("Pivot floor bolt", "91280A722", "sp-pivot-floor-bolts", (PX + a * t.PIVOT_PLATE_BOLT_DX, PY + b * t.PIVOT_PLATE_BOLT_DY, top), neg(Z), ["pv-floor", "ctx-plate"], top, under=("91202A246",),
                back=("93337A700",), hole=t.PIVOT_PLATE_HOLE_D, **fixed)
    for a, b in t.PIVOT_ROOF_CAP_BOLTS:
        add("Roof cap bolt", "91280A722", "sp-pivot-floor-bolts", (PX + a, PY + b, t.PIVOT_ROOF_CAP_Z1), neg(Z), ["pv-cap"], t.PIVOT_ROOF_CAP_T, "pv-plug", under=("91202A246",), hole=14, wall=t.PIVOT_ROOF_PLUG_T, **fixed)
    for i, a in enumerate(t.PIVOT_ROOF_BOLT_DXS):
        add("Roof ear bolt", "91280A642", "door-frame-anchor-bolt", (PX + a, t.PIVOT_ROOF_EAR_YD0, t.PIVOT_ROOF_BOLT_Z), Y, ["pv-ear", f"pv-shim-{i}"], t.PIVOT_ROOF_EAR_T + SHIM, "ctx-rail", nut="95105A199",
            under=("91166A280",), wall=t.CONTAINER_TOP_RAIL_T, **fixed)
    # stay anchors
    for k, z in zip(("bot", "top"), t.LT_STAY_ANCHOR_Z):
        for i, (a, b) in enumerate((a, b) for a in (-1, 1) for b in (-1, 1)):
            q = t.LT_STAY_BOLT_OFF
            add("Stay anchor bolt", "22TL84", "sp-stay-wall-bolt", (t.LT_STAY_ANCHOR_X + a * q, -t.WALL_T - t.LT_STAY_PLATE_T, z + b * q), Y, [f"st-out-{k}", f"st-sleeve-{k}{i}", "ctx-wall", f"st-in-{k}"],
                t.WALL_T + 2 * t.LT_STAY_PLATE_T, under=("25DK62",), back=("25DK62", "22UK12", "22UK56"), hole=t.LT_STAY_BOLT_HOLE_D, **fixed)
    # leaf
    f = CATALOG["95105A183"]["flange_t"]
    for z in handle_zs():
        add("Handle screw", "91287A137", "bolt-m6x20", (R + SK + t.HP_PULL_HANDLE_FOOT_T, t.HP_PULL_HANDLE_YD, z), neg(X), ["ph-handle"], t.HP_PULL_HANDLE_FOOT_T + SK - f, "lf-jamb-near", nut="95105A183", wall=RT)
    for bay_, y0, y1, z0, z1 in t.HP_CORNER_BAYS:
        n = bay_.lower()
        for face, s, xf in (("ext", -1, 0), ("int", 1, R)):
            for z in rib_zs(z0, z1):
                add("Rib rivet", "97525A425", "panel-surround-rivets", (xf + s * (t.HP_SKIN_STANDOFF + SK), (y0 + y1) / 2 + RIB_RIVET, z), (-s, 0, 0), [f"sk-{n}-{face}", f"rib-{n}-{face}"], SK + t.HP_RIB_T)
    T = t.PANEL_FAN_PLY_T
    tees = tee_nuts()
    for i, (y, z) in enumerate(tees[:6]):
        add("Band tab bolt", "91280A083", "ll-mullion-bolt-m8", (T + t.HP_BAND_TAB_T, y, z), neg(X), [f"fb-tab-{'stile' if i < 3 else 'jamb'}{i % 3}"], t.HP_BAND_TAB_T, f"fb-tee-{i}", wall=17.3)
    for y in cleat_yds():
        add("Cleat screw", "90031A201", "wood-screw-8x1-25", (0, y, t.PANEL_FAN_BAND_Z - t.HP_BAND_CLEAT_H / 2), X, ["fb-ply"], T, "fb-cleat", tap=16)
    # bay skins → cage, face skin → cage post
    rv, p, H, g = dict(spec="97525A425", reg="panel-surround-rivets"), t.LT_RIVET_PITCH, t.BAY_WALL_T, t.BAY_WALL_T + RT
    rivet = lambda name, at, d, through, grip, **q: J.append(Joint(name, (rv | q)["spec"], (rv | q)["reg"], at, d, through, grip))
    for z, s, k in ((C1 + H, -1, "by-roof"), (C0 - H, 1, "by-floor")):
        for x, y in t.bay_cap_rivets():
            rivet("Cap rivet", (x, y, z), (0, 0, s), [k, member(x, y, z + s * (H + 1))], g)
    A, a = t.LT_BAY_EDGE_RIVET_IN, t.LT_BAY_EDGE_L_T
    for k, y, s in (("near", CL, 1), ("far", CR, -1)):
        for x in spaced(XF, t.BAY_BACK_X, 40, p):
            for z in (C0 + 30, C1 - 30):
                rivet("Side-wall rivet", (x, y - s * H, z), (0, s, 0), [f"by-{k}", member(x, y + s, z)], g)
        for z in spaced(C0, C1, 60, p):
            rivet("Mouth-edge rivet", (XF + A, y - s * (H + a), z), (0, s, 0), [f"by-angle-{k}", f"by-{k}", member(XF + A, y + s, z)], H + a + RT, spec="97525A435", reg="ll-rivets-housing")
            yp = y + s * t.LT_BAY_EDGE_POST_RIVET_IN
            rivet("Post-leg rivet", (XF - a, yp, z), X, [f"by-angle-{k}", member(XF + 1, yp, z)], a + RT)
        for z in spaced(t.PANEL_FLOOR_GAP, t.HP_FACE_SKIN_EXT_Z1 - t.HP_FACE_SKIN_NOTCH, 60, p):
            yr = y + s * 8
            rivet("Surround rivet", (t.HP_FACE_SKIN_EXT_X, yr, z), X, ["cs-ext", member(t.DRUM_CAGE_X1 - R + 1, yr, z)], SK + RT)
    for y, k in zip(t.HP_FACE_SKIN_INT_RIVET_YDS, ("near", "far")):
        for z in t.HP_FACE_SKIN_INT_RIVET_ZS:
            rivet("Inside skin rivet", (R + SK, y, z), neg(X), ["cs-int", f"lf-jamb-{k}"], SK + RT)
    z = t.HP_FACE_SKIN_TOP_RIVET_Z
    for y in t.HP_FACE_SKIN_TOP_RIVET_YDS:                          # the skin drawn up to the rail as they set
        rivet("Inside skin rivet", (R + SK, y, z), neg(X), ["cs-int", member(t.DRUM_CAGE_X1 - 1, y, z)], SK + RT)
    for k, ends in zip(("near", "center", "far"), t.HP_SLOT_STRIP_YDS):
        for y in t.hp_slot_strip_rivets(*ends):
            rivet("Slot strip rivet", (-SK, y, t.HP_SLOT_STRIP_RIVET_ZS[1]), X, [f"ss-{k}", "lf-stile" if y < YS1 else "lf-pivot" if y > YP0 else "lf-top"], SK + RT)
        for y in t.hp_slot_strip_low_rivets(*ends) if k != "center" else ():
            back = "lf-stile" if y < YS1 else "lf-jamb-near" if YJ < y < YJ + R else "lf-jamb-far" if YJ2 < y < YJ2 + R else "lf-pivot" if y > YP0 else f"lf-beam-{k}-top"
            rivet("Slot strip rivet", (-SK, y, t.HP_SLOT_STRIP_RIVET_ZS[0]), X, [f"ss-{k}", back], SK + RT)
    # apron
    for x_, ys in (("near", lip_yds("near")), ("far", lip_yds("far"))):
        for y in ys:
            add("Lip screw", "91420A444", "panel-bottom-apron-screws", (AX - AT / 2, y, LIP0), Z, [f"ap-lip-{x_}"], ZB - LIP0 - f, f"lf-beam-{x_}-bot", nut="95105A183", wall=RT)
    for y in (FY * 0.25, FY * 0.75):
        add("Fixed lip screw", "91420A444", "panel-bottom-apron-screws", (AX - AT / 2, y, LIP0), Z, ["ap-lip-fixed"], ZB - LIP0, "bn-bot", wall=FB, **fixed)
    (y0, y1), (f0, f1), (c0, c1) = PIVOT_LEAF, t.APRON_PIVOT_FIXED, t.APRON_PIVOT_CLEAT_Z
    wood = dict(tap=t.SHELF_BACK_LIP_SCREW_L - AT)
    for y in (y0 + 25, y1 - 25):
        add("Lip screw, leaf plate", "90031A201", "wood-screw-8x1-25", (AX + AT, y, (LIP0 + ZB) / 2), neg(X), ["ap-lip-plate"], AT, "ap-lip-far", **wood)
    for z in (LIP0 - 85, LIP0 - 25):
        add("Lip screw, backing", "91070A252", "panel-apron-latch-screws", (AX - t.APRON_PIVOT_BACK_T, y0 + t.APRON_PIVOT_LAP / 2, z), X, ["ap-lip-back"], t.APRON_PIVOT_BACK_T, "ap-lip-plate", tap=12)
    for y in (f0 + 17, f1 - 17):
        for z, low in ((c0 + 15, "ap-base"), (c1 - 25, "ap-base-plate")):
            add("Fixed-plate screw", "90031A201", "wood-screw-8x1-25", (AX + AT, y, z), neg(X), [low], AT, "ap-base-cleat", **wood, **fixed)
    for k, (y0, y1) in STRIPS.items():
        y1 = B2_END[k]
        n = math.ceil((y1 - y0 - 50) / t.APRON_BRUSH_SCREW_PITCH - 0.01) + 1
        for i in range(n):
            add("Batten screw", "90031A201", "wood-screw-8x1-25", (AX - AT, y0 + 25 + (y1 - y0 - 50) * i / (n - 1), B2_1 - t.APRON_B2_SCREW_DN), X, [f"ap-b2-{k}"], AT, f"ap-strip-{k}", tap=15)
        for i, y in enumerate(LATCH_YDS[k]):
            for w, x, s, jt, up, low, high in (("in", AX + AT, 1, t.APRON_BASE_TOP, 1, "ap-base", f"ap-strip-{k}"), ("ex", AX - AT, -1, B2_1 + t.APRON_LATCH_GAP, -1, f"ap-lip-{k}", f"ap-b2-{k}")):
                if w == "ex" and k == "near" and y < FY:
                    low = "ap-lip-fixed"
                G2 = t.APRON_LATCH_GAP
                for dz in (G2 + 7, G2 + t.APRON_LATCH_BODY_H - 4):
                    add("Latch screw", "91070A252", "panel-apron-latch-screws", (x + s * 2, y, jt + up * dz), (-s, 0, 0), [f"al-body-{w}-{k}{i}"], 2, high, tap=15)
                add("Latch screw", "91070A252", "panel-apron-latch-screws", (x + s * 1.6, y, jt - up * (G2 + 16)), (-s, 0, 0), [f"al-keep-{w}-{k}{i}"], 1.6, low, tap=15, moves=w == "ex" and low != "ap-lip-fixed")
    n = 8
    for i in range(n):
        add("Holder screw", "91070A252", "panel-apron-latch-screws", (AX + AT + t.APRON_HOLDER_WALL, t.APRON_BRUSH_YD[0] + 10 + (t.APRON_BRUSH_YD[1] - t.APRON_BRUSH_YD[0] - 20) * i / (n - 1), t.APRON_BRUSH_SCREW_Z), neg(X), ["ap-holder"], t.APRON_HOLDER_WALL, "ap-base", hole=4.5, tap=15, **fixed)
    return J


RIB_RIVET = (t.HP_RIB_T / 2 + t.HP_RIB_W / 2) / 2                           # the rib's flat leg takes the rivet beside its upright


def lip_yds(k):
    """Lip-screw positions, evenly spaced under the bay beam."""
    y0, y1 = (YS1, YJ) if k == "near" else STRIPS["far"]
    return [y0 + 35 + (y1 - y0 - 70) * i / 3 for i in range(4)] + ([] if k == "near" else [y1 + 40])


def cleat_yds():
    y0 = t.FAN_B_BAND_YC - t.FAN_B_BAND_W_CUT / 2
    return [y0 + 40 + (t.FAN_B_BAND_W_CUT - 80) * i / 3 for i in range(4)]



def parts(with_drum=False):
    P = []
    still = lambda *a, **k: P.append(Part(*a, **{"moves": False} | k))
    swing = lambda *a, **k: P.append(Part(*a, **{"moves": True} | k))
    for f in (door_frame, boxes, axle, anchors, stays, apron, pivot_fixed, container):
        f(still)
    for f in (leaf, skins, latches, handle, band, bay, hub, lip_and_strips, pivot_leaf, cage):
        f(swing)
    swing("se-top", "EPDM strip, leaf top", K.cut(K.box(-t.HP_EPDM_GAP, YS0, ZT - t.HP_EPDM_W, t.HP_EPDM_GAP, PY - YS0, t.HP_EPDM_W), K.box(-99, YP0, ZC, 198, 199, 99)), None, "panel-epdm-gasket", SEAL, make="bought")
    if with_drum:
        drum(swing)
    return P


def build(with_drum=False):
    """→ (parts, joints) with the panel shut: every joint's holes cut in the parts it holds."""
    P, J = _drilled(parts(with_drum), joints())
    by = {q.key: q for q in P}
    # rib rivets run in slots but for the datum
    s = t.HP_SKIN_SLOT_L / 2 - t.LT_RIVET_HOLE / 2
    for bay_, y0, y1, z0, z1 in t.HP_CORNER_BAYS:
        for face in ("ext", "int"):
            q = by[f"sk-{bay_.lower()}-{face}"]
            y = (y0 + y1) / 2 + RIB_RIVET
            q.solid = K.cut(q.solid, *(K.join(K.box(-20, y - t.LT_RIVET_HOLE / 2, z - s, 99, t.LT_RIVET_HOLE, 2 * s), K.rod((-20, y, z - s), (1, 0, 0), t.LT_RIVET_HOLE / 2, 99), K.rod((-20, y, z + s), (1, 0, 0), t.LT_RIVET_HOLE / 2, 99))
                                       for z in rib_zs(z0, z1) if z != rib_datum(z0, z1)))
    return P, J


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {
    "old": (r"Door Frame |Pivot (post|floor|roof|thrust|plate)|Fixed (left|far) box|Fixed left ply|Fixed lip cleat|Box→frame|Box tie|Far box→frame|Cam.latch|EPDM (cut|far cut|fixed|pivot|seal top)|"
            r"Center-zone (jamb|face skin)|Leaf |Near bay |Far bay |Corner (skin|U-channel|rib|felt)|Pull handle|Fan B (mount band|band)|Bay (wall|edge)|Surround rivet|Inside skin rivet|Slot strip|Casting foam|Cage (roof|floor) rivet|"
            r"(Near|Far) wall (mouth|cage)|Hub |Hinge bracket|Transport eye|Stay (inside|outside|eye|bolt)|Apron |Pull-out apron strip|Strip batten"),
    "anchor": ("Leaf free-edge stile", "lf-stile"),
    "skip": ("fb-tee-6", "fb-tee-7", "ctx-", "cg-", "dr-", "se-side", "se-foot", "ty-"),
    "like": {"sk-": "Corner skin", "cs-ext": "Center-zone face skin exterior", "cs-int": "Center-zone face skin interior", "Far box bolt": "Fixed far box exterior", "df-": "Door Frame threshold", "w-df": "Door Frame threshold", "Header plate bolt": "Door Frame threshold", "Sill screw": "Door Frame threshold",
             "bn-ply": "Fixed left ply", "bn-": "Fixed left box exterior", "w-tab-0": "Fixed left box exterior", "w-tab-1": "Fixed left box exterior", "se-cut-far": "EPDM far cut", "se-cut": "EPDM cut seal", "se-fix-far": "EPDM fixed-far",
             "se-fix-corner": "EPDM pivot-corner", "se-fix": "EPDM fixed-panel top", "bf-": "Fixed far box exterior", "Box bolt": "Fixed left box exterior", "Tie bolt": "Fixed left box exterior", "Wall-tab bolt": "Fixed left box exterior",
             "Fixed lip screw": "Fixed left box exterior", "ap-lip-fixed": "Fixed lip cleat", "pv-": "Pivot post", "w-ear": "Pivot post", "w-post": "Pivot post", "w-collar": "Pivot post", "Pivot floor bolt": "Pivot post", "Roof ": "Pivot post",
             "st-": "Stay inside plate", "w-st-": "Stay inside plate", "Stay anchor bolt": "Stay inside plate", "ap-base": "Apron fixed base", "ap-holder": "Apron fixed base", "ap-brush": "Apron fixed base",
             "Holder screw": "Apron fixed base", "Fixed-plate screw": "Apron fixed base", "ap-lip": "Leaf lip cleat", "Lip screw": "Leaf lip cleat", "ap-": "Pull-out apron strip", "al-": "Pull-out apron strip", "Batten screw": "Pull-out apron strip", "Latch screw": "Pull-out apron strip",
             "se-top": "EPDM seal top", "se-cast": "Casting foam pad", "se-fold": "EPDM fixed-panel top", "fb-ply": "Fan B mount band", "fb-cleat": "Fan B band top", "fb-": "Fan B band tab", "Band tab bolt": "Fan B band tab", "Cleat screw": "Fan B band top",
             "by-floor": "Bay wall bottom", "by-angle": "Bay edge L", "by-": "Bay wall near", "Cap rivet": "Cage roof rivet", "Side-wall rivet": "Near wall cage rivet", "Mouth-edge rivet": "Near wall mouth-edge",
             "Post-leg rivet": "Bay edge L", "Surround rivet": "Surround rivet", "Inside skin rivet": "Inside skin rivet", "ss-": "Slot strip center", "Slot strip rivet": "Slot strip rivet"}}
