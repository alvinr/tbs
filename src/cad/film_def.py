# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_def.py — the moveable film plane, defined once: four depth rails with their wall fixings, the skate, cross-slides and rod
end at each corner, and the frame with its backing board and muslin.

Container coordinates. A key is corner-group-name: the group says how the part moves with the plane.
    rl  fixed to the container      sk  the skate and the green Z way: rolls along Yd
    zc  the Z carriage + purple X way: also slides in Z      xc  the X carriage + hanger + rod end: also slides in X
    fr  the plane itself (corner bracket, clevis, frame, board, muslin): turns
`ty` is the frame's back face, where the corner brackets lie on it. build() gives the plane parked near the far wall, as the 3D
model shows it; build(tilt=…, swing=…) sets the corners on their ways for that pose.
"""
import math

import kernel as K
import tbs_constants as t
from part import AL, SS, ST, Joint, Part, bolt_row, build as _drilled, RHO as _RHO

RHO = _RHO | {"UHMW": 940, "brass": 8500, "ACM": 1270, "nylon": 1140}         # the ACM's from 3.8 kg/m² at 3mm
GREEN, PURPLE, FRAME, CAR, POLY = t.C_FP_TILT, t.C_FP_SWING, t.C_FP_FRAME, t.C_FP_CARRIAGE, t.C_FP_UHMW          # as in the 3D model
BRASS, DARK, BLACK, ACM, MUSLIN, ACETAL = "#B8963E", "#6A6A72", "#2A2A2A", "#E4E0D6", "#F6F0DC", "#E9E2D0"
C_CLAMP, LEVER = "#3A3A40", "#C0202A"
PARK = t.PIVOT_YD - 50                                    # Yd of the frame's back face in the model's rest pose
CORNERS = {"BL": (1, 1), "BR": (-1, 1), "TL": (1, -1), "TR": (-1, -1)}        # (inboard along X, into the film height along Z)
T, LT, WEB, FLG = t.CORNER_PLATE_T, t.FP_ANGLE_T, t.FP_RAIL_WEB, t.FP_RAIL_FLANGE
STRIP_W = 1219                                            # Dibond sheet width: the board is upright strips, butted
KIT = ("91166A290", "91202A246", "90591A181")             # M12 nut side: washer, split washer, nut
CW, CL = t.CARRIAGE_PLATE_W, t.CARRIAGE_PLATE_H


def bx(x0, x1, y0, y1, z0, z1):
    """Box between two corners, in any order."""
    (a, b), (c, d), (e, f) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    return K.box(a, c, e, b - a, d - c, f - e)


def cyl(axis, x, y, z, r, n, bore=0):
    """Cylinder from (x, y, z), n long along an axis letter (n may be negative), with an optional bore."""
    d = tuple(math.copysign(1, n) if q == axis else 0 for q in "xyz")
    body = K.rod((x, y, z), d, r, abs(n))
    return K.cut(body, K.rod(tuple(p - 1 * q for p, q in zip((x, y, z), d)), d, bore, abs(n) + 2)) if bore else body


def across(axis, pts, a, n):
    """Outline in the plane normal to `axis`, pushed n along it from a. pts: (yd, z) for x, (x, z) for y."""
    f = {"x": lambda u, v: (a, u, v), "y": lambda u, v: (u, a, v)}[axis]
    return K.bar([f(*p) for p in pts], {"x": (n, 0, 0), "y": (0, n, 0)}[axis])


def fillet(axis, heel, du, dv, a, n):
    """Fillet weld: a triangle at `heel` with legs du and dv in the plane normal to `axis`, n long."""
    return across(axis, [heel, (heel[0] + du, heel[1]), (heel[0], heel[1] + dv)], a, n)


class Corner:
    """The numbers of one corner."""

    def __init__(s, tag, ty=PARK):
        s.tag, s.ty = tag, ty
        s.cin, s.sz = CORNERS[tag]
        s.low, s.left = s.sz > 0, s.cin > 0
        s.cx = t.RAIL_X_L if s.left else t.RAIL_X_R - t.FP_RAIL_X_R_TRIM
        s.fcx = t.FP_FRAME_X_L if s.left else t.FP_FRAME_X_R
        s.fz = t.FP_FRAME_Z0 if s.low else t.FP_FRAME_Z1
        s.zc = t.FP_RAIL_ZC_BOT if s.low else t.FP_RAIL_ZC_TOP
        s.zb, s.zt = s.zc - WEB / 2, s.zc + WEB / 2       # rail section bottom and top
        s.wo = s.cx - s.cin * FLG / 2                     # web's outer face
        s.wi = s.wo + s.cin * t.FP_RAIL_WEB_T
        s.toe = s.cx + s.cin * FLG / 2
        s.inb = s.cx + s.cin * t.FP_CARRIAGE_INSET        # carriage plate center
        s.pin, s.pout = (s.inb + q * s.cin * t.CARRIAGE_PLATE_T / 2 for q in (-1, 1))
        s.py = ty + t.FP_SKATE_YC
        s.ptop = s.zc + t.CARRIAGE_PLATE_TOP_Z
        s.bc = s.py - CW / 2 + t.FP_J1_COL_X              # center line of the green bar and the J1 screws
        s.jx, s.jz, s.jy = s.fcx + s.cin * t.FP_UJ_INSET, s.fz + s.sz * t.FP_UJ_INSET, ty + T + t.FP_CLEVIS_BOLT_H
        s.go = s.inb + s.cin * t.FP_ZBAR_X                # green bar: the face on the J1 spacer, and the running face
        s.gi = s.go + s.cin * t.XSLIDE_BAR_T
        s.gy0 = s.bc - t.XSLIDE_BAR_W / 2
        wall = t.XSLIDE_CARR_WALL
        s.zcz = sorted((s.out(t.FP_XBAR_GAP - wall), s.out(t.FP_XBAR_GAP - wall + t.XSLIDE_CARR_H)))
        s.xcz = sorted((s.out(t.FP_XBAR_GAP - t.XSLIDE_X_CARR_FILM), s.out(t.FP_XBAR_GAP - t.XSLIDE_X_CARR_FILM + t.XSLIDE_X_CARR_H)))
        s.g0 = s.out(t.FP_XBAR_GAP - wall + t.XSLIDE_CARR_H + t.FP_ZSTOP_ROOM)      # green bar's outer end
        s.g1 = s.g0 + s.sz * t.XSLIDE_Z_BAR_LEN
        s.zin = s.inb + s.cin * (t.FP_ZBAR_X + t.XSLIDE_Z_CARR_W)                    # Z carriage's inboard face, where the purple bar is welded
        s.zy0 = s.gy0 - wall
        s.py0 = s.zy0 + t.XSLIDE_XBAR_Y                   # purple bar's front face
        s.pz = sorted((s.out(t.FP_XBAR_GAP), s.out(t.FP_XBAR_GAP + t.XSLIDE_BAR_W)))
        s.pend = s.zin + s.cin * t.XSLIDE_X_BAR_LEN
        s.xy0 = s.py0 - t.XSLIDE_UHMW_T - t.XSLIDE_X_SLOT_WALL
        s.xy1 = s.xy0 + t.XSLIDE_X_CARR_D
        s.hy0 = s.xy1 - t.XSLIDE_X_NOTCH_D                # hanger's front face on the notch floor
        s.hy1 = s.hy0 + t.FP_HANGER_T
        s.xl = s.jx - t.XSLIDE_CARR_LEN / 2
        s.spz = s.ptop - CL + t.FP_J1_SPACER_TRIM         # J1 spacer's lower end
        s.brake_y = s.py + t.FP_RAIL_BRAKE_SPINDLE_DY
        s.brake_x = s.cx + s.cin * t.FP_RAIL_BRAKE_PAD_X

    def out(s, a):
        """Z at a distance `a` beyond the film edge."""
        return s.fz - s.sz * a


# ── rails and their wall fixings ──
def channel(c, y0, y1, cope=(0, 0)):
    """Rail between two Yd: a channel standing on its web, open toward the film; `cope` = lengths cut off the top at each end."""
    w = t.FP_RAIL_WALL_T
    body = K.join(bx(c.wo, c.wi, y0, y1, c.zb, c.zt), bx(c.wo, c.toe, y0, y1, c.zb, c.zb + w), bx(c.wo, c.toe, y0, y1, c.zt - w, c.zt))
    k0, k1 = cope
    tools = [bx(c.wo - c.cin * 9, c.wo + c.cin * 60, a, b, c.zb + t.FP_JOINT_TOP_H, c.zt + 9) for a, b, k in ((y0 - 9, y0 + k0, k0), (y1 - k1, y1 + 9, k1)) if k]
    return K.cut(body, *tools)


def rail(c, P, J, ghost):
    g, tag = c.tag + "-rl-", c.tag
    add = lambda key, *a, **k: P.append(Part(g + key, *a, **k))
    far = t.C_WID - (t.FP_RAIL_END_FLANGE_T if c.left else t.WALKWAY_WIDE_BRACKET_T if c.low else t.FP_SADDLE_RAIL_END)
    near = t.WALKWAY_WIDE_BRACKET_T if tag == "BR" else t.FP_SADDLE_RAIL_END
    k = lambda end: 0 if c.low else t.FP_RAIL_COPE_YD - end
    if c.left:
        add("stub", "Depth rail — fixed stub", channel(c, t.LEFT_CUT_YD, far, (0, k(t.FP_RAIL_END_FLANGE_T))), "6061", "fp-u-channel", AL)
        add("removable", "Depth rail — removable section", channel(c, near, t.LEFT_CUT_YD, (k(near), 0)), "6061", "fp-u-channel", AL, alpha=0.3 if ghost else 1)
        rails = ["removable", "stub"]
    else:
        add("rail", "Depth rail", channel(c, near, far, (k(near), k(near))), "6061", "fp-u-channel", AL)
        rails = ["rail"]
    b, w = t.FP_LIP_BAR, t.FP_RAIL_WALL_T
    for n, (key, (y0, y1)) in enumerate(zip(rails, t.lip_pieces(c.left))):
        for side, z, face, d in (("bottom", c.zb + w, c.zb, 1), ("top", c.zt - w - b, c.zt, -1)):
            add(f"lip-{side}-{n}", f"Rail lip — {side}", bx(c.toe, c.toe - c.cin * b, y0, y1, z, z + b), "6061", "fp-rail-lip-bar", AL, alpha=0.3 if ghost and key == "removable" else 1)
            bolt_row(J, [(c.toe - c.cin * b / 2, y, face) for y in t.lip_screw_yds(y0, y1)], f"{tag} lip screw", "92125A130", "fp-rail-lip-screw", (0, 0, d), [g + key], w, g + f"lip-{side}-{n}", moves=False)
    stop_y, sz0 = t.FP_RACK_STOP_YD, c.zc + t.FP_RACK_STOP_ZC - t.FP_RACK_STOP_H / 2
    end = c.wi + c.cin * t.FP_RACK_STOP_L
    add("stop-face", "Rack-back stop — UHMW face", bx(c.wi, end, stop_y, stop_y + t.XSLIDE_UHMW_T, sz0, sz0 + t.FP_RACK_STOP_H), "UHMW", "fp-pad-stock", POLY)
    sy = stop_y + t.XSLIDE_UHMW_T
    add("stop", "Rack-back stop block", bx(c.wi, end, sy, sy + t.FP_RACK_STOP_T, sz0, sz0 + t.FP_RACK_STOP_H), "6061", "fp-rack-stop", CAR)
    bolt_row(J, [(c.wo, sy + t.FP_RACK_STOP_T / 2, c.zc + t.FP_RACK_STOP_ZC + q * t.FP_RACK_STOP_SCREW_DZ) for q in (-1, 1)], f"{tag} stop screw", "92125A130", "fp-rail-lip-screw",
             (c.cin, 0, 0), [g + rails[-1]], t.FP_RAIL_WEB_T, g + "stop", tap=t.FP_RACK_STOP_SCREW_DEPTH, moves=False)
    y = sy + t.FP_RACK_STOP_T                                    # packed out to the steel at the wall, which takes the push
    if c.left or c.low:
        add("stop-pack", "Rack-back stop packing", bx(c.wi, end, y, y + t.FP_RACK_STOP_T, sz0, sz0 + t.FP_RACK_STOP_H), "6061", "fp-rack-stop", CAR)
        y += t.FP_RACK_STOP_T
    else:
        end = c.cx + c.cin * t.FP_SADDLE_W / 2                   # TR: as far as the seat's upstand reaches
    add("stop-packer", "Rack-back stop packer", bx(c.wi, end, y, y + t.FP_RACK_PACKER_T, sz0, sz0 + t.FP_RACK_STOP_H), "6061", "fp-rack-packer", CAR)
    if c.left:
        far_flange(c, P, J)
        lift_out(c, P, J)
        saddle(c, 0, P, J, rails[0], liftout=True)
    elif not c.low:
        saddle(c, 0, P, J, "rail")
        saddle(c, t.C_WID, P, J, "rail")


def wall_bolts(J, tag, ends, spec_wall, d, through, shims=1, flush=False):
    grip = t.WALL_T + sum(spec_wall)
    bolt_row(J, ends, f"{tag} wall bolt", *(("91263A945", "bolt-m12x70-flush") if flush else ("91280A734", "bolt-m12x75")), d, through, grip, under=() if flush else ("91166A290",) * shims, back=KIT, hole=13.5, moves=False)


def sleeve(P, key, x, z, near):
    y = -t.CONTAINER_WALL_SHEET_T if near else t.C_WID + t.CONTAINER_WALL_SHEET_T
    P.append(Part(key, "Crush sleeve", cyl("y", x, y, z, t.WALL_SLEEVE_OD / 2, -t.WALL_SLEEVE_L if near else t.WALL_SLEEVE_L, t.WALL_SLEEVE_ID / 2), "steel", "film-wall-sleeve", "#D0D0D8", make="bought"))


def triangle(x, w, y0, y1, z, h):
    """Gusset plate centered on x: level edge along z from y0 to y1, upright edge h down at y0."""
    return across("x", [(y0, z), (y1, z), (y0, z - h)], x - w / 2, w)


def saddle(c, wall, P, J, on, liftout=False):
    """Wall-seat saddle (ICP-11): back-plate, seat, upstand and gusset welded up, and a plate outside the wall."""
    near, s = wall == 0, 1 if wall == 0 else -1
    g, end = f"{c.tag}-rl-saddle-{'near' if near else 'far'}-", "near" if near else "far"
    add = lambda key, *a, **k: P.append(Part(g + key, *a, **k))
    pw, pt, proj, st, gh, sw = t.FP_CORNER_SEAT_PLATE_W, t.FP_CORNER_SEAT_PLATE_T, t.FP_CORNER_SEAT_PROJ, t.FP_CORNER_SEAT_T, t.FP_CORNER_SEAT_GUSSET_H, t.FP_SADDLE_W
    x, face, top = c.cx, wall + s * pt, c.zb
    x0 = x - sw / 2 - (t.FP_SADDLE_LEDGE if liftout else 0)
    jt, bot, wt = top + t.FP_JOINT_TOP_H, top - st - gh, s * t.WALL_T
    add("back", f"Saddle back-plate ({c.tag} {end})", bx(x - pw / 2, x + pw / 2, wall, face, bot, jt), "steel", "wall-seat-saddle-8mm", ST)
    add("ext", f"Saddle exterior plate ({c.tag} {end})", bx(x - pw / 2, x + pw / 2, wall - wt, wall - wt - s * pt, jt - t.FP_SADDLE_EXT_H, jt), "steel", "wall-seat-saddle-8mm", ST)
    add("seat", f"Saddle seat ({c.tag} {end})", bx(x0, x + sw / 2, face, face + s * proj, top - st, top), "steel", "wall-seat-saddle-10mm", ST)
    add("upstand", f"Saddle upstand ({c.tag} {end})", bx(x0, x + sw / 2, face, face + s * pt, top, jt), "steel", "wall-seat-saddle-8mm", ST)
    add("gusset", f"Saddle gusset ({c.tag} {end})", triangle(x, pt, face, face + s * proj, top - st, gh), "steel", "wall-seat-saddle-8mm", ST)
    f = WELD_LEG
    welds = [fillet("x", (face, top - st), s * f, -f, a, b) for a, b in ((x0, x - pt / 2 - x0), (x + pt / 2, sw / 2 - pt / 2))]
    welds += [K.bar([(x + q * pt / 2, face, bot + f), (x + q * (pt / 2 + f), face, bot + f), (x + q * pt / 2, face + s * f, bot + f)], (0, 0, gh - 2 * f)) for q in (-1, 1)]
    add("weld", f"Saddle welds ({c.tag} {end})", K.join(*welds), "steel", "", "#CC4422", make="weld")
    ends = [(x + a, wall - wt - s * pt, jt - t.FP_JOINT_BOLT_EDGE - b) for a in (-t.FP_SADDLE_BOLT_DX, t.FP_SADDLE_BOLT_DX) for b in (t.FP_SADDLE_BOLT_DZ, 0)]
    wall_bolts(J, c.tag, ends, (pt, pt), (0, s, 0), [g + "ext", f"wall-{end}", g + "back"], shims=1 + t.WALL_BOLT_HEAD_SHIMS, flush=t.behind_folded_door(x))
    for n, (a, _, b) in enumerate(ends):
        sleeve(P, g + f"sleeve-{n}", a, b, near)
    rail_key, w = f"{c.tag}-rl-{on}", t.FP_RAIL_WALL_T
    if not liftout:
        bolt_row(J, [(x, face + s * (pt + y), top + w) for y in t.FP_BR_SEAT_SCREW_YD], f"{c.tag} seat screw", "92125A280", "fp-br-rail-screw", (0, 0, -1), [rail_key], w, g + "seat", moves=False)
        return
    # the drop-in end: two dowels stand in the seat, a thumb screw through the side plate holds the rail down
    pins = [(x + t.FP_LIFT_PIN_DX, face + y) for y in t.FP_LIFT_NEAR_PIN_YD]
    seat = next(p for p in P if p.key == g + "seat")
    held = next(p for p in P if p.key == rail_key)
    r = t.FP_LIFT_PIN_D / 2
    seat.solid = K.cut(seat.solid, *(cyl("z", a, b, top - st - 1, r, st + 2) for a, b in pins))
    held.solid = K.cut(held.solid, *(cyl("z", a, b, top - 1, r + 0.1, w + 2) for a, b in pins))
    for n, (a, b) in enumerate(pins):
        add(f"dowel-{n}", "Lift-out dowel Ø8", cyl("z", a, b, top - st, r, t.FP_LIFT_NEAR_PIN_L), "stainless", "fp-liftout-dowel", SS, make="bought", plain=True)
    lt, ln, y0 = t.FP_LIFT_NEAR_LEG_T, t.FP_LIFT_NEAR_LEG_L, face + pt
    prof = [(y0, top), (y0 + ln, top), (y0 + ln, jt), (y0, jt)]
    add("side", f"Saddle side plate ({c.tag} near)", across("x", prof, c.wo - lt, lt), "steel", "fp-liftout-bracket-fab", ST)
    knob, u, half = face + t.FP_LIFT_NEAR_THUMB_YD, c.wo - lt, t.FP_SIDE_WELD_GAP / 2
    foot = [fillet("y", (u, top), -f, f, a, b - a) for a, b in ((y0, knob - half), (knob + half, y0 + ln))]
    add("side-weld", f"Saddle side plate weld ({c.tag} near)", K.join(*foot, K.bar([(u, y0, top), (u - f, y0, top), (u, y0 + f, top)], (0, 0, jt - top))), "steel", "", "#CC4422", make="weld")
    J.append(Joint(f"{c.tag} near thumb screw", "96016A501", "fp-liftout-thumb-screw", (c.wo - lt, face + t.FP_LIFT_NEAR_THUMB_YD, top + t.FP_LIFT_THUMB_Z), (1, 0, 0), [g + "side"], lt, rail_key, hole=6.6, moves=False))


WELD_LEG = t.FP_SADDLE_WELD


def far_flange(c, P, J):
    """The stub's fixing to the far wall: a flange with a gusseted seat, and a plate outside."""
    g = c.tag + "-rl-far-"
    add = lambda key, *a, **k: P.append(Part(g + key, *a, **k))
    ft, et, st, sw, sl = t.FP_RAIL_END_FLANGE_T, t.FP_CORNER_SEAT_PLATE_T, t.FP_CORNER_SEAT_T, t.FP_STUB_SEAT_W, t.FP_STUB_SEAT_L
    yf, jt, out = t.C_WID - ft, c.zb + t.FP_JOINT_TOP_H, t.C_WID + t.WALL_T
    x0, x1 = (c.cx + q for q in t.FP_FAR_FLANGE_X)
    z0 = jt - t.FP_FAR_FLANGE_H
    add("flange", f"Far flange ({c.tag})", bx(x0, x1, yf, t.C_WID, z0, jt), "steel", "wall-seat-saddle-10mm", ST)
    add("ext", f"Far exterior plate ({c.tag})", bx(x0, x1, out, out + t.FP_FAR_EXT_T, z0, jt), "steel", "far-ext-plate-13mm", ST)
    add("seat", f"Stub seat ({c.tag})", bx(c.cx - sw / 2, c.cx + sw / 2, yf - sl, yf, c.zb - st, c.zb), "steel", "wall-seat-saddle-10mm", ST)
    add("gusset", f"Stub gusset ({c.tag})", triangle(c.cx, et, yf, yf - sl, c.zb - st, t.FP_STUB_GUSSET_H), "steel", "wall-seat-saddle-8mm", ST)
    f = WELD_LEG
    add("weld", f"Stub seat welds ({c.tag})", K.join(*(fillet("x", (yf, c.zb - st), -f, -f, a, sw / 2 - et / 2) for a in (c.cx - sw / 2, c.cx + et / 2))), "steel", "", "#CC4422", make="weld")
    ends = [(c.cx + a, yf, jt - t.FP_JOINT_BOLT_EDGE - b) for a in t.FP_FAR_BOLT_X for b in (t.FP_FAR_BOLT_DZ, 0)]
    bolt_row(J, ends, f"{c.tag} wall bolt", "91280A727", "bolt-m12x55", (0, 1, 0), [g + "flange", "wall-far"], ft + t.WALL_T, g + "ext", under=("91202A246", "91166A290"), hole=13.5, moves=False, wall=t.FP_FAR_EXT_T)
    for n, (a, _, b) in enumerate(ends):
        sleeve(P, g + f"sleeve-{n}", a, b, False)
    bolt_row(J, [(c.cx, yf - y, c.zb + t.FP_RAIL_WALL_T) for y in t.FP_BR_SEAT_SCREW_YD], f"{c.tag} seat screw", "92125A280", "fp-br-rail-screw", (0, 0, -1), [c.tag + "-rl-stub"], t.FP_RAIL_WALL_T, g + "seat", moves=False)


def lift_out(c, P, J):
    """The L bracket under the cut: screwed to the stub, it carries the removable section, which one thumb screw holds."""
    g, a, cut = c.tag + "-rl-", t.FP_LIFT_L_T, t.LEFT_CUT_YD
    x0, z0 = c.wo - a, c.zb - a
    prof = [(x0, z0), (x0 + t.FP_LIFT_L_W, z0), (x0 + t.FP_LIFT_L_W, z0 + a), (x0 + a, z0 + a), (x0 + a, z0 + t.FP_LIFT_L_UP), (x0, z0 + t.FP_LIFT_L_UP)]
    y0, y1 = (cut + q for q in t.FP_LIFT_L_YD)
    P.append(Part(g + "L", f"Rail joint L bracket ({c.tag})", across("y", prof, y0, y1 - y0), "stainless", "fp-liftout-angle", SS))
    bolt_row(J, [(c.cx, cut + y, c.zb + t.FP_RAIL_WALL_T) for y in t.FP_BRIDGE_SCREW_YD_BOT], f"{c.tag} bridge screw", "93395A354", "fp-axle-screw", (0, 0, -1), [g + "stub"], t.FP_RAIL_WALL_T, g + "L", moves=False, hole=6.6)
    J.append(Joint(f"{c.tag} far thumb screw", "96016A501", "fp-liftout-thumb-screw", (c.cx + t.FP_LIFT_FAR_THUMB_X, cut + t.FP_LIFT_THUMB_YD, z0), (0, 0, 1), [g + "L"], a, g + "removable", hole=6.6, moves=False))


def combined(P, J):
    """The BR rail's corner plates, one at each wall; the walkway's right beam stands on the same plates."""
    c = Corner("BR")
    pt, x1 = t.WALKWAY_WIDE_BRACKET_T, t.RAIL_X_R + t.FP_CORNER_SEAT_PLATE_W / 2
    x0, z0, z1 = x1 - t.FP_BR_PLATE_W, t.RWK_ARM_TOP - t.FP_BR_PLATE_ARM_DROP, c.zt + 5
    up, sz0 = t.RWK_X_R, t.RWK_ARM_BOT - t.FP_BR_BEAM_SEAT_T
    for end, wall, s in (("near", 0, 1), ("far", t.C_WID, -1)):
        g = f"BR-rl-plate-{end}-"
        add = lambda key, *a, **k: P.append(Part(g + key, *a, **k))
        face, out = wall + s * pt, wall - s * t.WALL_T
        add("plate", f"Combined corner plate ({end})", bx(x0, x1, wall, face, z0, z1), "steel", "wall-seat-saddle-10mm", ST)
        add("ext", f"Combined exterior plate ({end})", bx(x0, x1, out, out - s * pt, z0, z1), "steel", "wall-seat-saddle-10mm", ST)
        cleat = [(x0, sz0), (up + t.RWK_UPSTAND_T, sz0), (up + t.RWK_UPSTAND_T, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H), (up, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H), (up, t.RWK_ARM_BOT), (x0, t.RWK_ARM_BOT)]
        ly, lz = wall + s * t.RWK_LOCK_YD_PLATE, (t.RWK_ARM_BOT + t.RWK_ARM_TOP) / 2
        add("cleat", f"Walkway beam seat + upstand ({end})", K.cut(across("y", cleat, face, s * BR_SEAT_D), cyl("x", up - 1, ly, lz, t.RWK_LOCK_CLR_D / 2, t.RWK_UPSTAND_T + 2),
                                                                  cyl("x", up - 1, ly, lz, t.RWK_LOCK_SPOT_D / 2, 1 + t.RWK_LOCK_SPOT_DEPTH)), "steel", "wall-seat-saddle-10mm", ST)
        add("seat", f"BR rail seat ({end})", bx(c.cx - t.FP_BR_SEAT_DX[0], c.cx + t.FP_BR_SEAT_DX[1], face, face + s * BR_SEAT_D, c.zb - t.FP_BR_RAIL_SEAT_T, c.zb), "steel", "wall-seat-saddle-10mm", ST)
        f, seats = t.FP_BR_SEAT_FILLET, ((x0, up + t.RWK_UPSTAND_T, sz0, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H), (c.cx - t.FP_BR_SEAT_DX[0], c.cx + t.FP_BR_SEAT_DX[1], c.zb - t.FP_BR_RAIL_SEAT_T, c.zb))
        gap = [x0 + 20 + q * t.FP_BR_SEAT_WELD_GAP / 2 for q in (-1, 1)]
        runs = ((x0, gap[0], sz0), (gap[1], up + t.RWK_UPSTAND_T, sz0), seats[1][:3])
        welds = [fillet("x", (face, lo), s * f, -f, a, b - a) for a, b, lo in runs]
        welds += [K.bar([(e, face, lo), (e + q * f, face, lo), (e, face + s * f, lo)], (0, 0, hi - lo)) for a, b, lo, hi in seats for e, q in ((a, -1), (b, 1)) if e != x0]
        add("weld", f"Combined plate welds ({end})", K.join(*welds), "steel", "", "#CC4422", make="weld")
        ends = [(x, out - s * pt, z) for x in (x0 + 20, x1 - 20) for z in (t.RWK_ARM_TOP - t.FP_BR_PLATE_BOLT_DROP, c.zt - 15)]
        wall_bolts(J, "BR", ends, (pt, pt), (0, s, 0), [g + "ext", f"wall-{end}", g + "plate"])
        for n, (a, _, b) in enumerate(ends):
            sleeve(P, g + f"sleeve-{n}", a, b, end == "near")
        bolt_row(J, [(c.cx, face + s * y, c.zb + t.FP_RAIL_WALL_T) for y in t.FP_BR_SEAT_SCREW_YD], "BR seat screw", "92125A280", "fp-br-rail-screw", (0, 0, -1), ["BR-rl-rail"], t.FP_RAIL_WALL_T, g + "seat", moves=False)


BR_SEAT_D = t.FP_BR_SEAT_D


# ── the skate ──
def axle(c, name, x0, x1, y, z, P, J):
    """Ø10 axle standing off the carriage plate: sleeve, roller, washer and circlip on it, an M6 flat-head through the plate into its end."""
    near, far = (x1, x0) if c.left else (x0, x1)
    g, s, wt, ct = f"{c.tag}-sk-{name}-", c.cin, t.SKATE_AXLE_WASHER_T, t.SKATE_AXLE_CLIP_T
    add = lambda key, *a, **k: P.append(Part(g + key, *a, moves=True, **k))
    tip, clip = far - s * (wt + ct + t.SKATE_AXLE_END), far - s * (wt + ct)
    r = t.SKATE_AXLE_OD / 2
    groove = cyl("x", clip - s * 0.05, y, z, r + 1, s * 1.1, GROOVE_D / 2)
    big = name.startswith("load")
    add("axle", f"{'Load' if big else 'Keeper'} axle Ø10", K.cut(bx_rod(c.pin, tip, y, z, r), groove), "stainless", "fp-skate-axle", SS, plain=True)
    add("roller", f"{'Load' if big else 'Keeper'} roller", cyl("x", x0, y, z, (t.SKATE_ROLLER_OD if big else t.SKATE_KEEPER_OD) / 2, x1 - x0, t.SKATE_ROLLER_BORE_D / 2), "acetal", "fp-skate-roller" if big else "fp-skate-keeper", ACETAL if big else "#8A8F96")
    add("sleeve", "Axle spacer sleeve", cyl("x", near, y, z, 7, c.pin - near, r), "acetal", "fp-axle-spacer", POLY)
    add("washer", "Axle washer", cyl("x", far, y, z, 9, -s * wt, r + 0.25), "stainless", "fp-axle-washer", SS, make="bought")
    add("circlip", "Circlip DIN 471", cyl("x", far - s * wt, y, z, 7.5, -s * ct, GROOVE_D / 2), "stainless", "fp-axle-circlip", "#3A3A42", make="bought")
    J.append(Joint(f"{c.tag} axle screw", "93395A354", "fp-axle-screw", (c.pout, y, z), (-s, 0, 0), [c.tag + "-sk-plate"], t.CARRIAGE_PLATE_T, g + "axle", tap=t.SKATE_AXLE_TAP_DEPTH, hole=6.6))


GROOVE_D = 9.6                                            # DIN 471, Ø10 shaft


def bx_rod(x0, x1, y, z, r):
    return cyl("x", min(x0, x1), y, z, r, abs(x1 - x0))


def skate(c, P, J):
    g, s = c.tag + "-sk-", c.cin
    add = lambda key, *a, **k: P.append(Part(g + key, *a, moves=True, **k))
    add("plate", f"Carriage plate ({c.tag})", bx(c.pin, c.pout, c.py - CW / 2, c.py + CW / 2, c.ptop - CL, c.ptop), "6061", "fp-carriage-plate", CAR)
    for n, y in enumerate((c.py - t.SKATE_ROLLER_SP / 2, c.py + t.SKATE_ROLLER_SP / 2)):
        axle(c, f"load{n}", c.cx - t.SKATE_ROLLER_W / 2, c.cx + t.SKATE_ROLLER_W / 2, y, c.zc + t.SKATE_LOAD_Z, P, J)
        axle(c, f"keep{n}", c.cx - t.SKATE_KEEPER_W / 2, c.cx + t.SKATE_KEEPER_W / 2, y, c.zc + t.SKATE_KEEPER_Z, P, J)
    # guide bracket
    gx, w, a, sh = c.cx + s * t.FP_GUIDE_X, t.FP_GUIDE_ARM_W, t.FP_GUIDE_ARM_T, t.FP_GUIDE_SHIM_T
    sp = c.pin - s * t.FP_GUIDE_SPINE_T
    zlo, zhi = c.zc + t.FP_GUIDE_Z_BOT, c.zc + t.FP_GUIDE_Z_TOP
    b0, b1 = zlo + t.FP_GUIDE_W / 2 + sh, zhi - t.FP_GUIDE_W / 2 - sh
    prof = [(c.pin, b0), (gx, b0), (gx, b0 + a), (sp, b0 + a), (sp, b1 - a), (gx, b1 - a), (gx, b1), (c.pin, b1)]
    body = K.join(across("y", prof, c.py - w / 2, w), *(cyl("z", gx, c.py, z, w / 2, a) for z in (b0, b1 - a)))
    add("bracket", f"Guide bracket ({c.tag})", K.cut(body, cyl("z", gx, c.py, b0 - 1, t.FP_GUIDE_ID / 2, b1 - b0 + 2)), "6061", "fp-guide-bracket-bar", CAR)
    for name, z, end, q in (("lower", zlo, b0 + a, 1), ("upper", zhi, b1 - a, -1)):
        half, away = t.FP_GUIDE_W / 2, z - q * t.FP_GUIDE_W / 2
        ring = K.cut(cyl("z", gx, c.py, z - half, t.FP_GUIDE_OD / 2, t.FP_GUIDE_W, t.FP_GUIDE_ID / 2), *(cyl("z", gx, c.py, e, 11.6, d, 8.2) for e, d in ((z - half - 1, 1.6), (z + half - 0.6, 1.6))))
        add(f"guide-{name}", f"Guide roller 6001-2RS ({name})", ring, "stainless", "fp-guide-bearing", SS, make="bought")
        add(f"shim-{name}", "Guide shim", cyl("z", gx, c.py, z + q * half, 9, q * sh, t.FP_GUIDE_ID / 2), "stainless", "fp-guide-shim", SS, make="bought")
        add(f"pin-{name}", f"Guide pin Ø12 ({name})", cyl("z", gx, c.py, min(away, end), t.FP_GUIDE_ID / 2, abs(end - away)), "stainless", "fp-guide-pin-rod", ST, plain=True)
    bolt_row(J, [(sp, c.py, c.zc + z) for z in t.FP_GUIDE_SCREW_Z], f"{c.tag} guide screw", "M4x20-flat", "fp-guide-screw", (s, 0, 0), [g + "bracket", g + "plate"], t.FP_GUIDE_SPINE_T + t.CARRIAGE_PLATE_T, g + "spacer", tap=t.FP_GUIDE_SCREW_TAP, lead=t.FP_GUIDE_SCREW_DRILL - t.FP_GUIDE_SCREW_TAP)
    # J1 spacer and the green way
    add("spacer", f"J1 spacer ({c.tag})", bx(c.pout, c.go, c.bc - t.FP_J1_SPACER_W / 2, c.bc + t.FP_J1_SPACER_W / 2, c.spz, c.spz + t.FP_J1_SPACER_L), "6061", "fp-j1-spacer", CAR)
    bolt_row(J, [(c.pin, c.bc, c.spz + z) for z in t.FP_J1_SCREW_Z], f"{c.tag} J1 screw", "92125A284", "fp-j1-screw", (s, 0, 0), [g + "plate"], t.CARRIAGE_PLATE_T, g + "spacer", tap=t.FP_J1_TAP_DEPTH)
    add("zway", f"Z (tilt) way ({c.tag})", bx(c.go, c.gi, c.gy0, c.gy0 + t.XSLIDE_BAR_W, c.g0, c.g1), "stainless", "fp-cross-slide", GREEN)
    bolt_row(J, [(c.gi, c.bc, c.g0 + c.sz * z) for z in t.FP_ZBAR_SCREW_Z], f"{c.tag} Z-way screw", "93395A354", "fp-axle-screw", (-s, 0, 0), [g + "zway"], t.XSLIDE_BAR_T, g + "spacer", tap=t.FP_ZBAR_TAP, lead=t.FP_ZBAR_DRILL - t.FP_ZBAR_TAP, hole=6.6)
    bolt_row(J, [(c.go, c.bc, z) for z in (c.g0 + c.sz * t.FP_STOP_EDGE, c.g1 - c.sz * t.FP_STOP_EDGE)], f"{c.tag} Z-way stop", "92605A127", "fp-way-stop-screw", (s, 0, 0), [g + "zway"], t.XSLIDE_BAR_T)
    if c.tag == "TR":
        knob_brake(c, P, J)
    elif c.low:
        toggle_brake(c, P, J)





def seat_screws(c, J, leg, y0, y1):
    z = c.zt - t.FP_BRAKE_SEAT_DROP + t.FP_BRAKE_SEAT_SCREW_UP
    bolt_row(J, [(c.pin - c.cin * leg, y, z) for y in (y0 + t.FP_BRAKE_SEAT_SCREW_END, y1 - t.FP_BRAKE_SEAT_SCREW_END)], f"{c.tag} brake seat screw", "92125A188", "fp-brake-seat-screw", (c.cin, 0, 0),
             [c.tag + "-sk-brake-seat"], leg, c.tag + "-sk-plate")


def knob_brake(c, P, J):
    """TR rail brake: a star knob drives a pad down on the top flange through two disc springs, so the hub's stop sets the load."""
    g, d, x, y = c.tag + "-sk-brake-", -c.cin, c.brake_x, c.brake_y
    add = lambda key, *a, **k: P.append(Part(g + key, *a, moves=True, **k))
    stop = c.zt + t.FP_TR_BRAKE_STACK_H
    top, lt, lg, w = stop + t.FP_TR_BRAKE_STUD, t.FP_TR_BRAKE_LEDGE_T, t.FP_TR_BRAKE_LEG_T, t.FP_TR_BRAKE_SEAT_W
    ox, low = x + d * t.FP_TR_BRAKE_LEDGE_OVER, c.zt - t.FP_BRAKE_SEAT_DROP
    prof = [(c.pin, top), (ox, top), (ox, top - lt), (c.pin + d * lg, top - lt), (c.pin + d * lg, low), (c.pin, low)]
    add("seat", "TR brake seat", across("y", prof, y - w / 2, w), "stainless", "fp-tr-brake-seat", SS)
    seat_screws(c, J, lg, y - w / 2, y + w / 2)
    z0, r = c.zt + t.FP_TR_BRAKE_CUP_GAP, t.FP_TR_BRAKE_SPRING_OD / 2
    add("cup", "TR brake spring cup", cyl("z", x, y, z0, t.FP_TR_BRAKE_CUP_OD / 2, top - lt - z0, t.FP_TR_BRAKE_CUP_BORE / 2), "stainless", "fp-tr-brake-seat", SS)
    z = c.zt
    for key, name, h, mat, reg, color in (("pad", "TR brake pad", t.XSLIDE_UHMW_T, "UHMW", "fp-pad-stock", POLY), ("disc-lower", "TR brake pressure disc", t.FP_TR_BRAKE_DISC_T, "stainless", "fp-tr-brake-seat", SS)):
        add(key, name, cyl("z", x, y, z, r, h), mat, reg, color)
        z += h
    dz, th, ri = t.FP_TR_BRAKE_SPRING_H / t.FP_TR_BRAKE_SPRING_N, t.FP_TR_BRAKE_SPRING_T, t.FP_TR_BRAKE_SPRING_ID / 2
    for n in range(t.FP_TR_BRAKE_SPRING_N):
        lo, hi = z + n * dz, z + (n + 1) * dz - th
        rim, eye = (lo, hi) if n % 2 == 0 else (hi, lo)    # opposed: rims out, eyes together
        add(f"spring-{n}", "Disc spring DIN 2093", K.shift(K.turned([(ri, eye), (r, rim), (r, rim + th), (ri, eye + th)]), (x, y, 0)), "stainless", "fp-tr-brake-springs", DARK, make="bought")
    add("disc-upper", "TR brake thrust disc", cyl("z", x, y, stop - t.FP_TR_BRAKE_DISC_T, r, t.FP_TR_BRAKE_DISC_T), "stainless", "fp-tr-brake-seat", SS)
    J.append(Joint("TR brake knob", "2907T56", "fp-tr-brake-knob", (x, y, top), (0, 0, -1), [g + "seat"], lt, hole=5.0))


def toggle_brake(c, P, J):
    """BL / BR rail brake: a bought toggle clamp on a small angle presses a capped spindle on the top flange."""
    g, d, x, y = c.tag + "-sk-brake-", -c.cin, c.brake_x, c.brake_y
    add = lambda key, *a, **k: P.append(Part(g + key, *a, moves=True, **k))
    buy = lambda key, name, body, color=C_CLAMP, reg="fp-cam-clamp": add(key, name, body, None, reg, color, make="bought")
    w, ln, th, st = t.FP_CLAMP_BASE_W, t.FP_CLAMP_BASE_L, t.FP_CLAMP_BASE_T, t.FP_BRAKE_SEAT_T
    y1 = y - 0.75 * 25.4
    y0, base, low = y1 - ln, c.zt + t.FP_RAIL_BRAKE_LEDGE_H, c.zt - t.FP_BRAKE_SEAT_DROP
    le = c.pin + d * t.FP_BRAKE_SEAT_LEG
    prof = [(c.pin, base), (le, base), (le, base - st), (c.pin + d * st, base - st), (c.pin + d * st, low), (c.pin, low)]
    add("seat", f"Rail-brake seat angle ({c.tag})", across("y", prof, y0 - 2, ln + 4), "stainless", "fp-brake-seat", SS)
    seat_screws(c, J, st, y0 - 2, y1 + 2)
    buy("base", "Toggle clamp base", bx(x - w / 2, x + w / 2, y0, y1, base, base + th))
    cheeks = [bx(x + q, x + q + 1.5, y0 + 3, y1 - 3, base + th, base + 0.75 * 25.4) for q in (-4.2, 2.7)]
    buy("cheeks", "Toggle clamp bracket", K.join(*cheeks))
    buy("arm", "Toggle clamp hold-down arm", K.cut(bx(x - 2.7, x + 2.7, y0 + ln / 2, y + 4, base + 13, base + 15.5), cyl("z", x, y, base + 12, 2, 5)))
    buy("spindle", "Toggle clamp spindle M4 (lengthened)", cyl("z", x, y, c.zt + 4, 2, base + 0.87 * 25.4 - c.zt - 4), SS, "fp-brake-spindle")
    buy("nuts", "Toggle clamp spindle nuts M4", K.cut(K.join(*(K.hexagon((x, y, base + q), (0, 0, 1), 7, 2.5) for q in (15.5, 10.5))), cyl("z", x, y, base + 9, 2, 10)), SS)
    buy("cap", "Toggle clamp spindle cap (neoprene)", cyl("z", x, y, c.zt, 4.5, 4), BLACK)
    a, b = y0 + ln / 2, y - 2.71 * 25.4 + 4.7
    buy("handle", "Toggle clamp handle", across("x", [(a, base + 15), (b, base + 22), (b, base + 25.5), (a, base + 19)], x - 4, 8))
    bolt_row(J, [(x + q * t.FP_CLAMP_HOLE_DX / 2, y1 - CLAMP_SLOT, base + th) for q in (-1, 1)], f"{c.tag} clamp screw", "91287A113", "bolt-m4x12", (0, 0, -1), [g + "base"], th, g + "seat")


CLAMP_SLOT = 0.23 * 25.4                                  # base slots from the base's spindle end (5128A63 drawing)


# ── the cross-slides ──
def slides(c, P, J):
    s, U, bt, bw, L = c.cin, t.XSLIDE_UHMW_T, t.XSLIDE_BAR_T, t.XSLIDE_BAR_W, t.XSLIDE_CARR_LEN
    zg, xg = c.tag + "-zc-", c.tag + "-xc-"
    add = lambda key, *a, **k: P.append(Part(key, *a, moves=True, **k))
    # Z carriage: a C around the edge-on green bar
    lip, reach, clr = t.FP_ZKEEP_LIP_T, t.FP_ZKEEP_LIP_W, t.FP_ZKEEP_CLR
    y0, y1, back, heel = c.zy0, c.zy0 + t.XSLIDE_Z_CARR_D, c.go - s * (clr + lip), c.go - s * clr
    floor, ya, yb = c.go + s * t.XSLIDE_Z_SLOT_W, c.gy0, c.gy0 + bw
    prof = [(back, y0), (c.zin, y0), (c.zin, y1), (back, y1), (back, yb - reach), (heel, yb - reach), (heel, yb), (floor, yb), (floor, ya), (heel, ya), (heel, ya + reach), (back, ya + reach)]
    h = c.zcz[1] - c.zcz[0]
    zl = (c.zin, c.zy0 + t.FP_ZLOCK_Y, c.zcz[1] - ZLOCK_END)
    add(zg + "carriage", f"Z (tilt) carriage ({c.tag})", K.cut(K.prism(prof, c.zcz[0], h), cyl("x", zl[0] + s, zl[1], zl[2], 2.5, -s * (abs(c.zin - floor) + 2))), "stainless", "fp-z-carriage-stock", CAR)
    add(zg + "pad", "Z carriage UHMW pad", K.cut(bx(c.gi, c.gi + s * U, ya, yb, *c.zcz), cyl("x", c.gi - s, zl[1], zl[2], t.FP_LOCK_PAD_HOLE_D / 2, s * (U + 2))), "UHMW", "fp-pad-stock", POLY)
    # the purple way, butt-welded to it (J2)
    add(zg + "xway", f"X (swing) way ({c.tag})", bx(c.zin, c.pend, c.py0, c.py0 + bt, *c.pz), "stainless", "fp-cross-slide", PURPLE)
    f, (z0, z1) = t.J2_FILLET, c.pz
    weld = [K.prism([(c.zin, a), (c.zin + s * f, a), (c.zin, a + q * f)], z0, bw) for a, q in ((c.py0, -1), (c.py0 + bt, 1))]
    weld += [across("y", [(c.zin, a), (c.zin + s * f, a), (c.zin, a + q * f)], c.py0, bt) for a, q in ((z0, -1), (z1, 1))]
    add(zg + "J2", f"J2 weld ({c.tag})", K.join(*weld), "stainless", "", "#CC4422", make="weld")
    J.append(Joint(f"{c.tag} X-way stop", "92605A127", "fp-way-stop-screw", (c.pend - s * t.FP_STOP_EDGE, c.py0 + bt, (z0 + z1) / 2), (0, -1, 0), [zg + "xway"], bt))
    # X carriage: a square bar slotted for the purple way, notched across its back for the hanger
    hw, xl, xr = t.FP_HANGER_W / 2, c.xl, c.xl + L
    plan = [(xl, c.xy0), (xr, c.xy0), (xr, c.xy1), (c.jx + hw, c.xy1), (c.jx + hw, c.hy0), (c.jx - hw, c.hy0), (c.jx - hw, c.xy1), (xl, c.xy1)]
    sy0, far = c.py0 - U, c.out(t.FP_XBAR_GAP + bw)
    slot = bx(xl - 1, xr + 1, sy0, sy0 + t.XSLIDE_X_SLOT_W, far, far + c.sz * t.XSLIDE_X_SLOT_H)
    film = c.xcz[1] if c.low else c.xcz[0]
    xl_at = (c.jx, c.xy0, film - c.sz * t.FP_XLOCK_FROM_FILM)
    add(xg + "carriage", f"X (swing) carriage ({c.tag})", K.cut(K.prism(plan, c.xcz[0], t.XSLIDE_X_CARR_H), slot, cyl("y", c.jx, c.xy0 - 1, xl_at[2], 2.5, t.XSLIDE_X_SLOT_WALL + 2)), "stainless", "fp-xz-carriage-stock", CAR)
    for key, y in (("pad-front", sy0), ("pad-back", c.py0 + bt)):
        pad = bx(xl, xr, y, y + U, z0, z1)
        if key == "pad-front":
            pad = K.cut(pad, cyl("y", c.jx, y - 1, xl_at[2], t.FP_LOCK_PAD_HOLE_D / 2, U + 2))
        add(xg + key, "X carriage UHMW pad", pad, "UHMW", "fp-pad-stock", POLY)
    gib = c.out(t.FP_XBAR_GAP)
    add(xg + "gib", "X carriage gib", bx(xl, xr, sy0, sy0 + t.XSLIDE_GIB_W, gib, gib + c.sz * t.XSLIDE_GIB_T), "brass", "fp-gib-stock", BRASS)
    bolt_row(J, [(c.jx + q * t.FP_GIB_SCREW_X, c.py0 + bt / 2, gib + c.sz * (t.XSLIDE_GIB_T + t.FP_GIB_SCREW_L)) for q in (-1, 1)], f"{c.tag} gib screw", "92605A127", "fp-way-stop-screw", (0, 0, -c.sz), [xg + "carriage"], t.FP_GIB_SCREW_L)
    hz = sorted((c.jz + c.sz * HANGER_PAST, c.xcz[0] if c.low else c.xcz[1]))
    add(xg + "hanger", f"Hanger plate ({c.tag})", K.cut(bx(c.jx - hw, c.jx + hw, c.hy0, c.hy1, *hz), cyl("y", c.jx, c.hy0 - 1, c.jz, HANGER_BORE / 2, t.FP_HANGER_T + 2)), "stainless", "fp-hanger-plate", ST)
    bolt_row(J, [(c.jx + q * t.FP_HANGER_BOLT_X, c.hy1, sum(c.xcz) / 2) for q in (-1, 1)], f"{c.tag} hanger screw", "92125A212", "fp-hanger-screw", (0, -1, 0), [xg + "hanger"], t.FP_HANGER_T, xg + "carriage", tap=10)
    if c.tag == "BL":
        lever(c, P, J, xg, "X lock lever", xl_at, (0, 1, 0), (s, 0, 0), t.XSLIDE_X_SLOT_WALL, t.FP_XLOCK_REACH)
    if c.low:
        lever(c, P, J, zg, "Z lock lever", zl, (-s, 0, 0), (0, -1, 0), abs(c.zin - floor), t.FP_ZLOCK_REACH)
    rod_end(c, P, J)


ZLOCK_END = t.FP_LOCK_LEVER_HUB_D / 2 + 3                 # Z lock from the carriage's end face
HANGER_PAST, HANGER_BORE, HANGER_CSK = 15, 13, 10.4       # plate past the rod-end bore; the bore; M5 head sinks


def lever(c, P, J, g, name, at, d, arm, wall, reach):
    """Adjustable clamping handle on a tapped wall: the stud and hub are the joint's fastener, the handle a part.
    Drawn tight: the stud's tip on the bar, the hub standing off the face by what the stud has left."""
    off = t.FP_LOCK_STUD_L - reach
    at = tuple(a - q * off for a, q in zip(at, d))
    n = [k for k in range(3) if d[k]][0]
    a = [k for k in range(3) if arm[k]][0]
    b, W, T0, L, HT, hub = 3 - n - a, 10, 8, t.FP_LOCK_LEVER_ARM, t.FP_LOCK_LEVER_H, t.FP_LOCK_LEVER_HUB_H
    pts = []
    for u, w in ((0, hub - T0), (L - 4, HT - T0), (L, HT - T0 + 2), (L, HT), (0, hub)):
        q = list(at)
        q[a] += arm[a] * u
        q[n] -= d[n] * w
        q[b] -= W / 2
        pts.append(tuple(q))
    P.append(Part(g + "handle", name + f" ({c.tag})", K.bar(pts, tuple(W if k == b else 0 for k in range(3))), "nylon", "fp-lock-lever", LEVER, moves=True, make="bought"))
    J.append(Joint(f"{c.tag} {name}", "6267T43", "fp-lock-lever", at, d, [g + "carriage"], wall + off, hole=5.0))


def rod_end(c, P, J):
    xg, fg, s, x, y, z = c.tag + "-xc-", c.tag + "-fr-", c.cin, c.jx, c.jy, c.jz
    add = lambda key, *a, **k: P.append(Part(key, *a, moves=True, **k))
    buy = lambda key, name, body, reg, color=ST, mat="steel", **k: add(key, name, body, mat, reg, color, make="bought", **k)
    ht, r, rb = t.FP_ROD_END_HOUSING_T, t.FP_ROD_END_EYE_OD / 2, t.FP_ROD_END_BALL_OD / 2
    body = K.cut(K.join(cyl("x", x - ht / 2, y, z, r, ht), cyl("y", x, y + r - 3, z, NECK_R, t.FP_ROD_END_THREAD_START - r + 3)), K.ball((x, y, z), rb))
    buy(xg + "rod-end", "Rod end 6960T25 (housing + shank)", K.join(body, cyl("y", x, y + t.FP_ROD_END_THREAD_START, z, t.FP_ROD_END_THREAD / 2, t.FP_ROD_END_CTR_LEN - t.FP_ROD_END_THREAD_START)), "fp-rod-end", "#9A9AA2", plain=True)
    for key, at, d in (("jam-front", c.hy0, -1), ("jam-back", c.hy1, 1)):
        buy(xg + key, "Jam nut ½-20", K.cut(K.hexagon((x, at, z), (0, d, 0), 19.05, JAM_T), cyl("y", x, c.hy0 - 20, z, t.FP_ROD_END_THREAD / 2, 60)), "fp-rod-end-jam-nut")
    half, gap = t.FP_ROD_END_BALL_W / 2, t.FP_CLEVIS_W / 2 - t.FP_CLEVIS_T
    ball = K.cut(K.join(K.cut(K.ball((x, y, z), rb), *(bx(x + q * ht * 0.9, x + q * 60, y - 40, y + 40, z - 40, z + 40) for q in (-1, 1))), cyl("x", x - half, y, z, t.FP_ROD_END_RACE_OD / 2, 2 * half)),
                 cyl("x", x - half - 1, y, z, t.FP_ROD_END_BOLT_D / 2, 2 * half + 2))
    buy(fg + "ball", "Rod end ball + extended race", ball, "fp-rod-end", "#D0D0D8")
    for n, q in enumerate((-1, 1)):
        buy(fg + f"spacer-{n}", "Rod end spacer", cyl("x", x + q * half, y, z, SPACER_OD / 2, q * (gap - half), t.FP_ROD_END_BOLT_D / 2 + 0.1), "fp-rod-end-spacer")
    boot = K.cut(K.ball((x, y, z), t.FP_ROD_END_BOOT_D / 2), K.ball((x, y, z), t.FP_ROD_END_BOOT_D / 2 - 1.5), *(bx(x + q * t.FP_ROD_END_BOOT_W / 2, x + q * 40, y - 40, y + 40, z - 40, z + 40) for q in (-1, 1)),
                 cyl("y", x, y, z, NECK_R, 40), cyl("x", x - 40, y, z, SPACER_OD / 2, 80))
    buy(fg + "boot", "Rod end boot (neoprene)", boot, "fp-rod-end-boot", "#222226", "neoprene", alpha=0.6)
    # the clevis: a ring of square tube with one wall sawn off, its legs rounded about the bolt
    y0, w, n = c.ty + T, t.FP_CLEVIS_W, t.FP_CLEVIS_LEN
    leg = [(y0 + a, z + b) for a, b in t.clevis_leg_profile()]
    u = K.join(bx(x - w / 2, x + w / 2, y0, y0 + t.FP_CLEVIS_T, z - n / 2, z + n / 2), across("x", leg, x - w / 2, t.FP_CLEVIS_T), across("x", leg, x + gap, t.FP_CLEVIS_T))
    add(fg + "clevis", f"Clevis U ({c.tag})", u, "stainless", "fp-clevis-tube", SS)
    J.append(Joint(f"{c.tag} tilt bolt", "91247A722", "fp-rod-end-bolt", (x - s * w / 2, y, z), (s, 0, 0), [fg + "clevis"], w, back=("90101A252",), hole=CLEVIS_BORE))
    leg = [(u, v) for u, v in ((0, 0), (t.CORNER_PLATE_CUT, 0), (t.CORNER_PLATE_CUT, t.CORNER_PLATE_LEG), (t.CORNER_PLATE_LEG, t.CORNER_PLATE_LEG), (t.CORNER_PLATE_LEG, t.CORNER_PLATE_CUT), (0, t.CORNER_PLATE_CUT))]
    add(fg + "gusset", f"Corner gusset ({c.tag})", across("y", [(c.fcx + s * a, c.fz + c.sz * b) for a, b in leg], c.ty, T), "stainless", "corner-l-plate", SS)
    level, side = members(c)
    for q in (-1, 1):
        J.append(Joint(f"{c.tag} clevis screw", "92125A242", "fp-clevis-screw", (x + q * t.FP_CLEVIS_SCREW_X, c.ty - LT, z), (0, 1, 0), [level if q * s > 0 else side, fg + "gusset", fg + "clevis"],
                       LT + T + t.FP_CLEVIS_T, back=("93625A250",), hole=6.6))
    for n, (a, b, _) in enumerate(j5(c)):
        add(fg + f"press-nut-{n}", "Press-fit nut M6", cyl("y", a, c.ty - LT, b, PRESS_D / 2, LT), "stainless", "fp-j5-nut", DARK, make="bought")
        J.append(Joint(f"{c.tag} J5 screw", "92125A234", "fp-j5-screw", (a, c.ty + T - J5_SUNK, b), (0, -1, 0), [fg + "gusset"], T - J5_SUNK, fg + f"press-nut-{n}", hole=6.5))


def members(c):
    """Frame members that meet at the corner: (level, upright)."""
    return "frame-fr-" + ("bottom" if c.low else "top"), "frame-fr-" + ("left" if c.left else "right")


def j5(c):
    """The bracket's four screws into the frame: (x, z, member)."""
    e, p0, p1 = t.CORNER_PLATE_HOLE_EDGE, t.CORNER_PLATE_HOLE_P0, t.CORNER_PLATE_HOLE_P0 + t.CORNER_PLATE_HOLE_SP
    level, side = members(c)
    return [(c.fcx + c.cin * a, c.fz + c.sz * b, m) for a, b, m in ((p0, e, level), (p1, e, level), (e, p0, side), (e, p1, side))]


NECK_R, JAM_T, SPACER_OD, CLEVIS_BORE = 8.5, 7.9, 23 / 32 * 25.4, 12.9
PRESS_D, J5_SUNK = 8.72, t.FP_J5_SUNK                              # press-fit nut body (94674A609); J5 heads below the gusset's back


# ── the plane: frame, board, muslin ──
def plane(ty, P, J, corners, ghost, muslin):
    x0, x1, z0, z1, leg = t.FP_FRAME_X_L, t.FP_FRAME_X_R, t.FP_FRAME_Z0, t.FP_FRAME_Z1, t.FP_ANGLE_LEG
    add = lambda key, *a, **k: P.append(Part("frame-fr-" + key, *a, moves=True, **k))
    ends = [(x, a, z, b) for x, a in ((x0, 1), (x1, -1)) for z, b in ((z0, 1), (z1, -1))]
    flat = [across("y", [(x, z), (x, z + b * 90), (x + a * 90, z + b * 90)], ty - 90, 180) for x, a, z, b in ends]          # what a level member loses at a miter
    up = [across("y", [(x, z), (x + a * 90, z), (x + a * 90, z + b * 90)], ty - 90, 180) for x, a, z, b in ends]
    for key, z, b in (("bottom", z0, 1), ("top", z1, -1)):
        body = K.join(bx(x0, x1, ty - LT, ty, z, z + b * leg), bx(x0, x1, ty - leg, ty, z, z + b * LT))
        add(key, f"Film frame angle — {key}", K.cut(body, *(q for q, e in zip(flat, ends) if e[2] == z)), "6061", "alu-angle-2x2", FRAME)
    for key, x, a in (("left", x0, 1), ("right", x1, -1)):
        body = K.join(bx(x, x + a * leg, ty - LT, ty, z0, z1), bx(x, x + a * LT, ty - leg, ty, z0, z1))
        add(key, f"Film frame angle — {key}", K.cut(body, *(q for q, e in zip(up, ends) if e[0] == x)), "6061", "alu-angle-2x2", FRAME)
    holes = [(x, z, m) for tag in corners for x, z, m in j5(Corner(tag, ty))]
    for p in P[-4:]:
        p.solid = K.cut(p.solid, *(cyl("y", x, ty - LT - 1, z, PRESS_D / 2, LT + 2) for x, z, m in holes if m == p.key))
    face, n = ty - LT, t.DIBOND_T
    for k in range(math.ceil((x1 - x0) / STRIP_W)):
        a, b = max(x0 + k * STRIP_W, x0 + LT), min(x0 + (k + 1) * STRIP_W, x1 - LT)
        relief = [cyl("y", x, face - t.FP_J5_RELIEF_DEPTH, z, t.FP_J5_RELIEF_D / 2, t.FP_J5_RELIEF_DEPTH + 1) for x, z, _ in holes if a < x < b]
        board = bx(a, b, face - n, face, z0 + LT, z1 - LT)
        add(f"acm-{k}", "ACM backing board", K.cut(board, *relief) if relief else board, "ACM", "dibond-acm-film", "#1F3B66" if ghost else ACM, alpha=0.14 if ghost else 1)
    acm = lambda x: "frame-fr-acm-" + str(min(int((x - x0) // STRIP_W), math.ceil((x1 - x0) / STRIP_W) - 1))
    i = t.FP_ACM_SCREW_IN
    spots = [(x0 + q, z1 - i, "top") for q in t.fp_acm_screw_xs(t.FP_FRAME_W)] + [(x, z0 + q, side) for x, side in ((x0 + i, "left"), (x1 - i, "right")) for q in t.fp_acm_screw_xs(t.FP_FRAME_H)]
    for x, z, side in spots:
        J.append(Joint("ACM screw", "92010A222", "fp-acm-screw", (x, face - n, z), (0, 1, 0), [acm(x), "frame-fr-" + side], n + LT, back=("93625A150",), hole=t.FP_ACM_HOLE_D))
    if not muslin:
        return
    m, tw, out = t.MUSLIN_FRAME_INSET, t.MAG_TAPE_W, t.MAG_TAPE_OUT
    mx0, mx1, mz0, mz1, front = x0 + m, x1 - m, z0 + m, z1 - m, face - n
    tape = t.MAG_TAPE_T
    for key, a, b, c, d in (("bottom", mx0 - out, mx1 + out, mz0 - out, mz0 - out + tw), ("top", mx0 - out, mx1 + out, mz1 + out - tw, mz1 + out),
                            ("left", mx0 - out, mx0 - out + tw, mz0 - out + tw, mz1 + out - tw), ("right", mx1 + out - tw, mx1 + out, mz0 - out + tw, mz1 + out - tw)):
        add("strip-" + key, "Magnet-receptive strip", bx(a, b, front - tape, front, c, d), None, "muslin-magnet-tape", "#3C3C44", make="bought")
    cloth = front - tape
    add("muslin", "Muslin", bx(mx0, mx1, cloth - t.MUSLIN_T, cloth, mz0, mz1), None, "muslin", "#2060A0" if ghost else MUSLIN, make="bought", alpha=0.25 if ghost else 1)
    case, knob = magnet()
    y = cloth - t.MUSLIN_T
    for n, (x, z) in enumerate(magnets()):
        add(f"magnet-{n}", "Encased ceramic magnet (M6 stud)", K.shift(case, (x, y, z)), None, "muslin-magnet", "#B03A2E", make="bought")
        add(f"knob-{n}", "Two-arm knob M6", K.shift(knob, (x, y, z)), None, "muslin-magnet-knob", "#3A3A40", make="bought")


def magnets():
    """Magnet centers (x, z) round the muslin's four edges, corners counted on the long ones."""
    x0, x1, z0, z1, q = t.FP_IMAGE_X_L + t.MAG_INSET, t.FP_IMAGE_X_R - t.MAG_INSET, t.FP_IMAGE_Z_LO + t.MAG_INSET, t.FP_IMAGE_Z_HI - t.MAG_INSET, t.MAG_SPACING
    row = lambda a, b, n: [(a + b) / 2 + (k - (n - 1) / 2) * q for k in range(n)]
    return [(x, z) for z in (z0, z1) for x in row(x0, x1, t.MAG_N_LONG)] + [(x, z) for x in (x0, x1) for z in row(z0, z1, t.MAG_N_SHORT)]


def magnet():
    """At the origin, its face on +Yd: the case, and the two-arm knob screwed on its stud."""
    d, h, kw, kl = t.MAG_D, t.MAG_H, t.MAG_KNOB_W, t.MAG_KNOB_L
    r, stud = t.MAG_STUD[0] / 2, t.MAG_STUD[1]
    knob = K.join(cyl("y", 0, -h, 0, 7, -kl), across("y", [(-kw / 2, -4), (kw / 2, -4), (kw / 2, 4), (-kw / 2, 4)], -h - kl * 0.45, -kl * 0.55))
    return K.join(cyl("y", 0, 0, 0, d / 2, -h), cyl("y", 0, -h, 0, r, -stud)), K.cut(knob, cyl("y", 0, -h, 0, r, -t.MAG_KNOB_DEEP))


# ── poses ──
def _rot(axis, deg):
    a, i = math.radians(deg), "xyz".index(axis)
    u, v = [(1, 2), (2, 0), (0, 1)][i]
    M = [[1.0 if p == q else 0.0 for q in range(3)] for p in range(3)]
    M[u][u], M[u][v], M[v][u], M[v][v] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    return M


def _mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _app(M, p):
    return tuple(sum(M[i][k] * p[k] for k in range(3)) for i in range(3))


def pose(tilt, swing):
    """→ (matrix, X shift, Z shift, {corner: (dx, dyd, dz) of its ball}): the rigid plane at tilt + swing about its center. Combined
    poses also turn the plane a little in its own plane, by the angle that asks least travel of the ways."""
    cx, cz = (t.FP_FRAME_X_L + t.FP_FRAME_X_R) / 2, (t.FP_FRAME_Z0 + t.FP_FRAME_Z1) / 2
    C = {k: Corner(k, 0) for k in CORNERS}
    E = {k: (c.jx - cx, c.jy, c.jz - cz) for k, c in C.items()}
    best = None
    for n in range(-120, 121) if tilt and swing else (0,):
        M = _mul(_mul(_rot("z", swing), _rot("x", tilt)), _rot("y", n / 10))
        D = {k: [a - b for a, b in zip(_app(M, e), e)] for k, e in E.items()}
        sh, worst, least = [], 0, 0
        for ax in (0, 2):
            lo = [D[k][ax] for k, e in E.items() if e[ax] < 0]
            hi = [-D[k][ax] for k, e in E.items() if e[ax] > 0]
            q = (max(hi) - max(lo)) / 2
            if -min(lo) <= min(hi):
                q = min(max(q, -min(lo)), min(hi))
            sh.append(q)
            worst, least = max(worst, max(lo) + q, max(hi) - q), min(least, min(lo) + q, min(hi) - q)
        if best is None or (least < -3, worst) < best[0]:
            best = (least < -3, worst), M, sh, D
    _, M, (p, q), D = best
    return M, p, q, {k: (d[0] + p, d[1], d[2] + q) for k, d in D.items()}


def group(key):
    return key.split("-")[1]


def posed(P, J, tilt, swing, yd):
    """The built parts moved to a pose, the plane's center at yd; the joints' solids go with them."""
    M, p, q, D = pose(tilt, swing)
    ty, cx, cz = PARK, (t.FP_FRAME_X_L + t.FP_FRAME_X_R) / 2, (t.FP_FRAME_Z0 + t.FP_FRAME_Z1) / 2

    def go(key, solid):
        g, dy = group(key), yd - ty
        if g == "rl" or key.startswith("wall"):
            return solid
        if g == "fr":
            return K.place(solid, M, (cx, ty, cz), (cx + p, yd, cz + q))
        d = D[key[:2]]
        return K.shift(solid, (d[0] if g == "xc" else 0, d[1] + dy, d[2] if g in ("xc", "zc") else 0))
    for x in P:
        x.solid = go(x.key, x.solid)
    for j in J:
        j.solid = go(j.through[0], j.solid)
    return P, J


def walls():
    s = t.CONTAINER_WALL_SHEET_T
    return [Part(k, f"Container wall ({k[5:]})", bx(-40, t.C_LEN, a, b, 0, t.C_HGT), "steel", "", "#C9C9C9", make="context") for k, a, b in (("wall-near", -s, 0), ("wall-far", t.C_WID, t.C_WID + s))]


def build(corners=tuple(CORNERS), rails=True, muslin=True, ghost=False, tilt=0, swing=0, yd=None, ty=PARK, plates=True):
    """`corners` limits the sheet to some of the four; `ghost` = the see-through board and lift-out rails of the 3D view;
    `plates` = the BR corner plates shared with the walkway, whose own model draws them."""
    P, J = walls() if rails else [], []
    for tag in corners:
        c = Corner(tag, ty)
        if rails:
            rail(c, P, J, ghost)
            if tag == "BR" and plates:
                combined(P, J)
        skate(c, P, J)
        slides(c, P, J)
    plane(ty, P, J, corners, ghost, muslin)
    P, J = _drilled(P, J)
    return posed(P, J, tilt, swing, ty if yd is None else yd) if tilt or swing or yd is not None else (P, J)


# The 3D view: `old` = today's film-plane parts by name (the levers' turn arrows stay), in a model that draws the mechanism once.
# film_motion.swap() serves the models that draw it in several nodes, in part, or in click motions.
SWAP = {"old": r"(?!.*turn arrow)(Acetal (roller|skate wheel) Ø|(Load|Keeper) (axle|roller) |Carriage plate \((bolted|Mov|\d)|Guide (bracket|roller|pin) |Rail-brake |Vertical Z |Horizontal X |"
               r"Rod end |X-carriage hanger|Hanger bolt M5|X \(swing\) carriage|Z \(tilt\) carriage|Z-bar |J1 screw|[XZ]-way stop|X carriage gib|Corner plate 304 SS \(U|304 SS corner plate|"
               r"Frame-corner bolt|TR brake |U-rail |U-channel rail |Rail (joint|far flange|seat screw)|Bridge screw M6|FP far-left|Saddle |Seat (dowel|thumb screw)|Rack-back stop|BR rail screw|"
               r"Film frame|Film-plane ACM|Film Plane Screen|ACM film-panel corner)",
        "anchor": ("Carriage plate (bolted to skate axles) BL", "BL-sk-plate"), "build": {"ghost": True, "plates": False}, "like": {},
        "skip": ("wall-",)}
