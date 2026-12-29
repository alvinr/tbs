# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_def.py — the revolving drum and its housing, defined once. The checks, the 2D sheets and the 3D view all read this.

Origin on the drum axis at floor level; the drum opening faces 180°, the axle beams run through 90° and 270°.
A part is a solid plus its material and registry key. A joint is one fastener: the catalog number, where its head bears,
which way it points and what it passes through; the holes in the parts are cut from it, so a hole cannot be without its
fastener. Nothing here draws threads: the sheets draw a joint's internals from the same record.
"""
import math

from part import AL, CATALOG, FOAM, IN, PITCH, RHO, ST, Joint, Part, build as _drilled, move, polar, rect, tail, thick, tube       # noqa: F401  (the checks and sheets read them here)
import kernel as K
import tbs_constants as t

H, ZB = t.DRUM_H_LT, t.LT_DRUM_Z_BOT                     # top-cap top, bottom-cap underside
TT, TB = t.LT_CAP_TOP_T, t.LT_CAP_BOT_T
OR, IR, CR = t.LT_DRUM_OR, t.LT_DRUM_OR - t.LT_DRUM_T, t.LT_CAP_OD / 2
HR, HB = t.LT_HOUSING_R, t.LT_HOUSING_R - t.LT_HOUSING_T
OPEN = t.LT_OPENING_DEG
EDGE_IN = OR * math.sin(math.radians(t.LT_WIPER_END_DEG))          # end holder centerline → jamb edge, measured square to the holder
_BACK = math.degrees(t.LT_PANEL_INSET / (HR - t.LT_HOUSING_T / 2))  # each panel and band edge stops short of its mullion's web
PANEL_HALF, BAND_HALF = (180 - OPEN) / 2 - _BACK, OPEN / 2 - _BACK


def across(r_s, az):
    """Section corners given as (radius, tangential offset) at angle az → plan points."""
    c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
    return [(r * c - q * s, r * s + q * c) for r, q in r_s]


def seated(mid, half, z0, z1):
    """Curved housing sheet from mid - half to mid + half degrees, its two side edges held flat in the mullions' straight slots.
    In a slot the sheet is its true 3/16in; past the flange it runs off tangent and settles back onto the drawn curve."""
    rc, h0, h1, ease = HR - t.LT_HOUSING_T / 2, 3 / 32 * IN, t.LT_HOUSING_T / 2, 18
    tip, on = (math.asin((t.LT_HBAR_LEG + 1 + q) / rc) for q in (0, ease))
    body = [K.turned(rect(HB, HR, z0, z1), mid - half - _BACK + math.degrees(on), mid + half + _BACK - math.degrees(on))]
    lift, slope = rc / math.cos(tip) - rc, rc * math.tan(tip) * (on - tip)       # the flat edge against the curve, where it leaves the slot
    for s in (-1, 1):
        out, bore = ([(rc + q * h0, t.LT_PANEL_INSET)] for q in (1, -1))
        for k in range(17):
            f = k / 16
            a, w = tip + (on - tip) * f, f * f * (3 - 2 * f)
            mean, h = rc + lift * (1 - w) + slope * f * (1 - f) ** 2, h0 + (h1 - h0) * w
            for side, q in ((out, 1), (bore, -1)):
                side.append(((mean + q * h) * math.cos(a), (mean + q * h) * math.sin(a)))
        body.append(K.prism(across([(r, -s * q) for r, q in out + bore[::-1]], mid + s * (half + _BACK)), z0, z1 - z0))
    return K.join(*body)


def rim_degs(n):
    """n rivets per cap, half centered on each rim-angle segment, in the drum's own degrees."""
    return [180 + a for a in t.lt_rim_rivet_degs(n)]


def rail_faces():
    """(end, the cage rails' face the mullion ties lie on, the way out of the rail)."""
    return ("bot", t.LT_CAGE_BOT + t.LT_FRAME_RHS, 1), ("top", t.LT_CAGE_TOP - t.LT_FRAME_RHS, -1)


CORNERS = tuple((sx, sy, "in" if sx > 0 else "out", "far" if sy > 0 else "near") for sx in (1, -1) for sy in (1, -1))      # the four opening edges


def mullion_az(sx, sy):
    return sy * (OPEN / 2 if sx > 0 else 180 - OPEN / 2)


def rotor():
    P = []
    add = lambda *a, **k: P.append(Part(*a, **{"moves": True} | k))
    add("shell", "Drum shell", K.turned(rect(IR, OR, ZB, H), -180 + OPEN / 2, 180 - OPEN / 2), "HDPE", "ll-pp-drum", "#E8DFCC", alpha=0.6)
    add("cap-top", "Top cap", K.turned(rect(0, CR, H - TT, H)), "6061", "ll-caps-al", AL)
    spigot = t.LT_LSTUB_SPIGOT_D / 2
    lock = K.rod(polar(t.LT_TLOCK_R, t.LT_TLOCK_ANG, ZB - 1), (0, 0, 1), 14.5 / 2, TB + 2)
    add("cap-bot", "Bottom cap", K.cut(K.turned(rect(0, CR, ZB, ZB + TB)), K.rod((0, 0, ZB - 1), (0, 0, 1), spigot, t.LT_LSTUB_SPIGOT_L + 1.5), lock),
        "6061", "ll-caps-al", AL)

    L, T, gap = t.LT_RIM_LEG, t.LT_RIM_T, t.LT_RIM_GAP_HALF_DEG
    for end, z, s in (("top", H - TT, -1), ("bot", ZB + TB, 1)):
        prof = [(CR, z), (CR, z + s * L), (CR - T, z + s * L), (CR - T, z + s * T), (CR - L, z + s * T), (CR - L, z)]
        for side, a0, a1 in (("a", gap, 180 - OPEN / 2), ("b", -180 + OPEN / 2, -gap)):
            add(f"rim-{end}-{side}", f"Rim angle ({end}, segment {side})", K.turned(prof, a0, a1), "6061", "ll-rim-angle", AL)

    C, lap, o, i, cope = t.LT_DRUM_CHAN_T, t.LT_DRUM_CHAN_LAP, t.LT_DRUM_CHAN_R_OUT, t.LT_DRUM_CHAN_R_IN, t.LT_DRUM_CHAN_COPE
    outer = [(o, -C), (o, lap), (o - C, lap), (o - C, 0)]                          # (radius, distance into the wall from the jamb)
    whole, coped = [(i, -C), *outer, (i + C, 0), (i + C, lap), (i, lap)], [(IR, -C), *outer, (IR, 0)]
    FW, FT = t.LT_DRUM_FILL_W, t.LT_DRUM_FILL_T
    fo = i + C + FT                                                                # flat on the inner leg
    filler = rect(fo - FT, fo, 0, FW)
    for side, az, s in (("a", wiper_degs()[-1], -1), ("b", wiper_degs()[0], 1)):     # square to the end holder, whose flat flange lies under the outer leg
        plan = lambda u: across([(r, s * (q - EDGE_IN)) for r, q in u], az)        # noqa: E731, B023
        chan = K.join(K.prism(plan(coped), ZB, H - ZB), K.prism(plan(whole), ZB + cope, H - ZB - 2 * cope))
        add(f"chan-{side}", f"Opening-edge channel ({side})", chan, "6063", "ll-drum-channel", AL)
        add(f"filler-{side}", f"Channel filler strip ({side})", K.prism(plan(filler), ZB + cope, t.LT_DRUM_FILL_L), "6061", "ll-drum-channel-filler", "#9AA0A8")

    B, FT, W, F = t.LT_BRG_BORE / 2, t.LT_STUB_FLANGE_T, t.LT_CIRCLIP_GROOVE_W, t.LT_STUB_FILLET_R
    fillet = [(B + F * (1 - math.sin(a)), H + FT + F * (1 - math.cos(a))) for a in (math.pi / 16 * k for k in range(9))]
    b0 = H + t.LT_BRG_STANDOFF                                       # upper bearing, drum-side face
    top = K.turned([(0, H), (t.LT_STUB_FLANGE_OD / 2, H), (t.LT_STUB_FLANGE_OD / 2, H + FT), *fillet, (B, b0 - W), (36, b0 - W), (36, b0), (B, b0),
                    (B, H + FT + t.LT_STUB_SHAFT_L), (0, H + FT + t.LT_STUB_SHAFT_L)])
    add("stub-top", "Upper stub shaft + flange", top, "steel", "ll-stub-shafts", ST)
    c0, c1, end = t.LT_LBRG_Z0, t.LT_LBRG_Z0 + t.LT_BRG_W, ZB - t.LT_STUB_BOT_L
    bot = K.turned([(0, end), (B, end), (B, c0 - W), (36, c0 - W), (36, c0), (B, c0), (B, c1), (36, c1), (36, c1 + W), (B, c1 + W), (B, ZB), (spigot, ZB),
                    (spigot, ZB + t.LT_LSTUB_SPIGOT_L), (0, ZB + t.LT_LSTUB_SPIGOT_L)])
    add("stub-bot", "Lower stub shaft", bot, "steel", "ll-stub-shafts", ST)
    for k, z in (("top", b0 - 2.5), ("bot-up", c1), ("bot-dn", c0 - 2.5)):
        add(f"circlip-{k}", "External retaining ring (90154A895)", K.turned(rect(36, B + 4.5, z, z + 2.5)), "steel", "ll-bearing-rings", "#707078", make="bought")
    zr = H + FT + t.LT_STUB_SHAFT_L
    add("retainer", "End-retainer plate", K.turned(rect(0, t.LT_RETAINER_OD / 2, zr, zr + t.LT_RETAINER_T)), "steel", "ll-end-retainer-plate", "#9AA0A8")

    # handle stile (square tube, tapped plug each end) against the shell opposite the opening
    S, w = t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_T
    x0, z0, z1 = IR - S, ZB + TB, H - TT
    add("stile", "Handle stile", tube(x0, -S / 2, z0, z1 - z0, S, S, w, "z"), "steel", "ll-handle-stile", ST)
    a, PH = 1.25 * IN, t.LT_HANDLE_STILE_PLUG_H
    for k, z in (("top", z1 - PH), ("bot", z0)):
        add(f"plug-{k}", f"Stile end plug ({k})", K.box(x0 + S / 2 - a / 2, -a / 2, z, a, a, PH), "steel", "ll-stile-plug-stock", "#9AA0A8")

    zc, HL, FH, FW, FT2 = t.LT_DRUM_HANDLE_Z, t.HP_PULL_HANDLE_L, t.HP_PULL_HANDLE_FOOT_H, t.HP_PULL_HANDLE_FOOT_W, t.HP_PULL_HANDLE_FOOT_T
    face = x0 - CATALOG["95105A183"]["flange_t"]                      # the tabs seat on the rivet-nut flanges
    xg, bend = face - t.HP_PULL_HANDLE_STANDOFF + t.HP_PULL_HANDLE_BAR_D / 2, []
    r, tab, grip = t.HP_PULL_HANDLE_BAR_D / 2, HL / 2 - FH, HL / 2 - FH - t.HP_PULL_HANDLE_RAMP
    for s in (-1, 1):
        bend.append(K.box(face - FT2, -FW / 2, min(zc + s * tab, zc + s * HL / 2), FT2, FW, FH))
        p, q = (face - FT2 / 2, 0, zc + s * tab), (xg, 0, zc + s * grip)
        n = math.dist(p, q)
        core = K.rod(p, tuple((v - u) / n for u, v in zip(p, q)), r, n)
        bend += [K.cut(q, K.box(face, -50, zc - HL, 100, 100, 2 * HL)) for q in (core, K.ball(p, r))] + [K.ball(q, r)]
    add("handle", "Pull handle (1871A65)", K.join(K.rod((xg, 0, zc - grip), (0, 0, 1), r, 2 * grip), *bend), "steel", "ll-grab-rail", "#4A4A4A", make="bought")

    # running-gap brushes in their bonded holders
    zb0, zb1 = t.LT_WIPER_Z
    global BRUSH_R
    v, f, c, h, b = t.LT_WIPER_HOLDER_W, t.LT_WIPER_HOLDER_FL / 2, t.LT_WIPER_HOLDER_CH / 2, t.LT_WIPER_HOLDER_H, t.LT_WIPER_BACKING / 2
    BRUSH_R = OR + 2 * v + 2 * b                                # where the brush backing ends and the bristles start
    prof = [(0, -f), (v, -f), (v, -c), (h, -c), (h, -c + v + 1.5), (h - v, -c + v + 1.5), (h - v, -c + v), (2 * v, -c + v), (2 * v, c - v), (h - v, c - v),
            (h - v, c - v - 1.5), (h, c - v - 1.5), (h, c), (v, c), (v, f), (0, f)]
    for k, az in enumerate(wiper_degs()):
        add(f"holder-{k}", f"Brush holder {k + 1} (8813T426)", K.prism(across([(OR + r, q) for r, q in prof], az), zb0, zb1 - zb0), "6063", "ll-wiper-holder", AL)
        brush = [(OR + 2 * v, -b), (OR + 2 * v + 2 * b, -b), (OR + 2 * v + 2 * b, -1.6), (HB, -1.6), (HB, 1.6), (OR + 2 * v + 2 * b, 1.6), (OR + 2 * v + 2 * b, b), (OR + 2 * v, b)]
        add(f"brush-{k}", f"Strip brush {k + 1} (74405T126)", K.prism(across(brush, az), zb0, zb1 - zb0), None, "ll-wiper-brush", "#202020", make="bought")

    add("lock", "Drum-lock plunger (97158A120)", plunger(0), "stainless", "ll-drum-lock-plunger", "#8C929A", make="bought", plain=True)
    return P


def lock_section(pin):
    """The drum lock's turned parts as half profiles [(radius, height above the thread end)], pin `pin` out of the body. The outline is
    97158A120's drawing; that drawing shows no inside, so everything inside is a typical spring plunger's: a shouldered pin on a stem
    fixed in the knob, a spring between the shoulder and the closed top of the body."""
    R, C, N, S, W, L = t.LT_TLOCK_THREAD / 2, t.LT_TLOCK_COLLAR_D / 2, t.LT_TLOCK_NECK_D / 2, t.LT_TLOCK_SLEEVE_D / 2, t.LT_TLOCK_KNOB_D / 2, t.LT_TLOCK_L
    p, z0, z1, up = t.LT_TLOCK_PIN_D / 2, t.LT_TLOCK_THREAD_L, t.LT_TLOCK_THREAD_L + t.LT_TLOCK_COLLAR_T, t.LT_TLOCK_TRAVEL - pin
    k0, k1, lift = L - t.LT_TLOCK_KNOB_L, L - t.LT_TLOCK_HEAD_L, lambda prof: [(r, z + up) for r, z in prof]
    seat, top, wall = 5, 48, 4                                   # typical: the pin shoulder's ledge, the top of the spring, the body's end wall
    body = [(p, 0), (p, seat), (5.6, seat), (5.6, top), (2.6, top), (2.6, top + wall), (N, top + wall), (N, z1 + 5), (C, z1), (C, z0), (R, z0), (R, 0)]
    pin_ = lift([(0, -t.LT_TLOCK_TRAVEL), (p - 1, -t.LT_TLOCK_TRAVEL), (p, 1 - t.LT_TLOCK_TRAVEL), (p, seat), (5.4, seat), (5.4, seat + 3), (2.5, seat + 3), (2.5, L - 4), (0, L - 4)])
    knob = lift([(N + 0.3, k0), (N + 0.3, top + wall + 2), (2.5, top + wall + 2), (2.5, L - 4), (0, L - 4), (0, L), (4, L - 0.15), (8, L - 0.65), (12, L - 1.5), (W - 2, L - 2.5), (W - 0.7, L - 3.4), (W, L - 4.6), (W, L - 6.6), (W - 0.7, L - 7.7),
                 (W - 1.8, k1), (S + 1.9, k1 - 1.5), (S + 0.7, k1 - 2.7), (S, k1 - 3.3), (S, k0)])
    return {"body": body, "pin": pin_, "knob": knob, "spring": (seat + 3 + up, top, 4.1, 1.1, 9)}      # from, to, coil radius, wire, coils


def plunger(pin):
    """The drum lock, solid to its outline, pin `pin` out of the threaded body."""
    x, y, _ = polar(t.LT_TLOCK_R, t.LT_TLOCK_ANG, 0)
    q = lock_section(pin)
    body = [(0, 0), *q["body"][11:5:-1], (0, q["body"][5][1])]
    solid = [K.turned(prof) for prof in (body, q["pin"], [(0, q["knob"][0][1]), *q["knob"][5:]])]
    return K.shift(K.join(*solid), (x, y, t.LT_TLOCK_TIP_RUN))


def wiper_degs():
    return [(180 + OPEN / 2 + t.LT_WIPER_END_DEG + k * t.LT_WIPER_SPACING) % 360 for k in range(t.LT_WIPER_N)]


def housing():
    P = []
    add = lambda *a, **k: P.append(Part(*a, **{"moves": False} | k))
    Z0, Z1, b0, b1 = t.LT_CAGE_BOT, t.LT_CAGE_TOP, t.LT_BBEAM_Z1, t.LT_TBEAM_Z0
    N = t.LT_BEAM_NOTCH_DEG
    for k, az in (("far", 90), ("near", 270)):
        skin = K.cut(seated(az, PANEL_HALF, Z0, Z1), K.turned(rect(HB - 1, HR + 1, Z0 - 1, b0), az - N, az + N), K.turned(rect(HB - 1, HR + 1, b1, Z1 + 1), az - N, az + N))
        add(f"skin-{k}", f"Housing arc panel ({k})", skin, "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
    for k, az in (("in", 0), ("out", 180)):
        add(f"sill-{k}", f"Sill band ({k})", seated(az, BAND_HALF, Z0, b0 + t.LT_SILL_H), "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
        add(f"header-{k}", f"Header band ({k})", seated(az, BAND_HALF, b1 - t.LT_HEADER_H, Z1), "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
    face, g, v = t.LT_HBAR_FACE_R, t.LT_HBAR_LEG, t.LT_HBAR_WEB / 2
    o, i, e = face - t.LT_HBAR_FLG, face - t.LT_HBAR_D + t.LT_HBAR_FLG, face - t.LT_HBAR_D
    hbar = [(face, -g), (face, g), (o, g), (o, v), (i, v), (i, g), (e, g), (e, -g), (i, -g), (i, -v), (o, -v), (o, -g)]
    for sx, sy, x, y in CORNERS:
        add(f"mullion-{x}-{y}", f"H-mullion ({x} {y})", K.prism(across(hbar, mullion_az(sx, sy)), Z0, Z1 - Z0), "6063", "ll-edge-channel", AL)
    # each mullion end tied to the cage rail beside it: an angle on the rail, mitered to the mullion, and an L-clip on the mullion's outer flange
    L, T, x0, x1, y1, half = t.LT_TIE_LEG, t.LT_TIE_T, t.LT_TIE_X0, t.LT_TIE_X1, t.LT_TIE_YD1, t.LT_HBAR_CLIP_L / 2
    leg = lambda a: [(a, t.lt_tie_yd(a)), (x1, t.lt_tie_yd(x1)), (x1, y1), (a, y1)]      # noqa: E731
    for end, z, d in rail_faces():
        for sx, sy, x, y in CORNERS:
            slab = lambda pts, a, b: K.prism(pts, z + min(d * a, d * b), abs(b - a))     # noqa: E731, B023
            mine = lambda pts: [(sx * p, sy * q) for p, q in pts]                        # noqa: E731, B023
            clip = lambda r: across([(face, -half), (r, -half), (r, half), (face, half)], mullion_az(sx, sy))      # noqa: E731, B023
            add(f"tie-{end}-{x}-{y}", f"Mullion tie ({end} {x} {y})", K.join(slab(mine(leg(x0)), 0, T), slab(mine(leg(x1 - T)), 0, L)), "6061", "ll-channel-strip", "#D9BC7A")
            add(f"clip-{end}-{x}-{y}", f"Mullion L-clip ({end} {x} {y})", K.join(slab(clip(face + L), -T, 0), slab(clip(face + T), -L, 0)), "6061", "ll-channel-strip", "#8FA8C0")
    for end, z0, z1 in (("bot", Z0, b0), ("top", b1, Z1)):
        for k, az in (("far", 90), ("near", 270)):
            pad = K.cut(K.turned(rect(HB, HR, z0, z1), az - N, az + N), K.box(-t.LT_AXLE_BEAM_W / 2, -600, z0 - 1, t.LT_AXLE_BEAM_W, 1200, z1 - z0 + 2))
            add(f"notch-{end}-{k}", f"Beam-notch foam seal ({end} {k})", pad, None, "ll-beam-notch-seal", FOAM, make="bought")
    L, T, a = t.LT_HOUSING_RING_LEG, t.LT_HOUSING_RING_T, t.LT_HOUSING_RING_ARC / 2
    for end, z, q in (("top", b1, -1), ("bot", b0, 1)):
        prof = [(HB, z), (HB, z + q * L), (HB - T, z + q * L), (HB - T, z + q * T), (HB - L, z + q * T), (HB - L, z)]
        for k, az in (("far", 90), ("near", 270)):
            add(f"ring-{end}-{k}", f"Rivet ring ({end} {k})", K.turned(prof, az - a, az + a), "steel", "ll-housing-ring", ST)
            toe, wide = t.LT_HOUSING_RING_WELD, math.degrees(math.asin(t.LT_AXLE_BEAM_W / 2 / (HB - L)))
            add(f"weld-ring-{end}-{k}", "Fillet weld, rivet ring → axle beam", K.turned([(HB - L, z), (HB - L - toe, z), (HB - L, z + q * toe)], az - wide, az + wide),
                "steel", "ll-housing-ring-fab", "#CC4422", make="weld")
    for end, z in (("bot", ZB), ("top", H - t.LT_END_SEAL_W)):
        add(f"foam-{end}", f"Drum-end foam seal ({end})", K.turned(rect(OR, HB, z, z + t.LT_END_SEAL_W)), None, "ll-wiper-seal", FOAM, make="bought")

    # bearing hubs
    E, Q, R = t.LT_BRG_OD / 2, t.LT_BRG_PLATE_OD / 2, t.LT_TOPRING_OD / 2
    zt, h, zb, ch = t.LT_TOPRING_Z0, t.LT_TOPRING_H, t.LT_COLLAR_Z0, t.LT_COLLAR_H
    u0 = H + t.LT_BRG_STANDOFF
    u1, gw, ge = u0 + t.LT_BRG_W, t.LT_DIN472_GROOVE_W, E + t.LT_DIN472_GROOVE_D
    add("ring-seat", "Upper bearing ring", K.turned([(t.LT_TOPRING_SHOULDER_D / 2, zt), (R, zt), (R, zt + h), (E, zt + h), (E, u1 + gw), (ge, u1 + gw), (ge, u1), (E, u1), (E, u0),
                                                     (t.LT_TOPRING_SHOULDER_D / 2, u0)]), "6061", "ll-ring-stock", AL)
    add("circlip-ring", "Internal retaining ring (98455A170)", K.turned(rect(E - 4.5, ge, u1, u1 + 4)), "steel", "ll-bearing-ring-int", "#707078", make="bought")
    add("collar", "Lower bearing collar", K.turned(rect(E, t.LT_COLLAR_OD / 2, zb, zb + ch)), "steel", "ll-collar-stock", ST)
    for k, z in (("top", u0), ("bot", t.LT_LBRG_Z0)):
        add(f"bearing-{k}", f"SKF 6215-2RS1 bearing ({k})", K.turned(rect(t.LT_BRG_BORE / 2, E, z, z + t.LT_BRG_W)), "steel", "ll-skf-bearing", "#8C929A", make="bought")
    PT = t.LT_BRG_PLATE_T
    add("plate-top", "Bearing mount plate (top)", K.turned(rect(t.LT_BRG_PLATE_BORE_UP / 2, Q, b1 - PT, b1)), "steel", "ll-mount-plates", ST)
    add("plate-bot", "Bearing mount plate (bottom)", K.turned(rect(t.LT_BRG_PLATE_BORE_LO / 2, Q, b0, b0 + PT)), "steel", "ll-mount-plates", ST)
    leg, bw = t.LT_FRAME_WELD, t.LT_AXLE_BEAM_W / 2
    run = 2 * math.sqrt(Q * Q - bw * bw)
    for end, zf, zp, q in (("top", b1, b1, 1), ("bot", b0, b0, -1)):
        for sx in (-1, 1):
            add(f"weld-plate-{end}-{sx}", "Fillet weld, mount plate → axle beam", K.bar([(sx * bw, -run / 2, zp), (sx * (bw + leg), -run / 2, zp), (sx * bw, -run / 2, zp + q * leg)], (0, run, 0)),
                "steel", "ll-mount-plates", "#CC4422", make="weld")

    # the cage members the drum hangs in (their own parts belong to the hinged panel)
    s, w, bh = t.LT_FRAME_RHS, t.LT_FRAME_T, t.LT_BBEAM_H
    x0, x1, y0, y1 = t.DRUM_CAGE_X0 - t.DRUM_CX, t.DRUM_CAGE_X1 - t.DRUM_CX, t.DRUM_CAGE_YD_L - t.DRUM_CY, t.DRUM_CAGE_YD_R - t.DRUM_CY
    ctx = dict(make="context")
    add("beam-top", "Top axle beam", tube(-bw, y0 + s, b1, y1 - y0 - 2 * s, 2 * bw, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T, "y"), "steel", None, ST, **ctx)
    add("beam-bot", "Bottom axle beam", tube(-bw, y0 + s, Z0, y1 - y0 - 2 * s, 2 * bw, bh, t.LT_AXLE_BEAM_T, "y"), "steel", None, ST, **ctx)
    for px in (x0, x1 - s):
        for py in (y0, y1 - s):
            add(f"post{px:.0f}{py:.0f}", "Cage post", tube(px, py, Z0, Z1 - Z0, s, s, w, "z"), "steel", None, ST, **ctx)
            if px > x0:
                add(f"foot{py:.0f}", "Cage post foot cap", K.box(px, py, Z0 - t.HP_TUBE_CAP_T, s, s, t.HP_TUBE_CAP_T), "steel", None, ST, **ctx)
    for z in (Z0, Z1 - s):
        for py in (y0, y1 - s):
            add(f"rail-x{py:.0f}{z:.0f}", "Cage rail", tube(x0 + s, py, z, x1 - x0 - 2 * s, s, s, w, "x"), "steel", None, ST, **ctx)
        for px in (x0, x1 - s):
            add(f"rail-y{px:.0f}{z:.0f}", "Cage rail", tube(px, y0 + s, z, y1 - y0 - 2 * s, s, s, w, "y"), "steel", None, ST, **ctx)
    for az in (90, 270):
        x, y, _ = polar(t.LT_TLOCK_R, az, 0)
        W, D, top = t.LT_TLOCK_BLK_W, t.LT_TLOCK_BLK_L, t.LT_TLOCK_BLK_TOP
        add(f"block-{az}", "Drum-lock receiver block", K.cut(K.box(x - W / 2, y - D / 2, b0, W, D, top - b0), K.rod((x, y, top - t.LT_TLOCK_HOLE_DEPTH), (0, 0, 1), t.LT_TLOCK_HOLE_D / 2, 50)),
            "steel", "ll-drum-lock-block", ST)
    return P


def joints():
    J = []
    up, dn = (0, 0, 1), (0, 0, -1)

    def add(*a, **k):
        J.append(Joint(*a, **k))
    rim = lambda end, az: f"rim-{end}-{'a' if az % 360 < 180 else 'b'}"
    for k in range(t.LT_STUB_FLANGE_BOLT_N):
        add("Cap → stub flange", "92125A284", "fp-j1-screw", polar(t.LT_STUB_FLANGE_PCD / 2, 90 + 60 * k, H - TT), up, ["cap-top"], TT, "stub-top", 0)
    for k in range(t.LT_LSTUB_BOLT_N):
        add("Bottom cap → stub", "92125A284", "fp-j1-screw", polar(t.LT_LSTUB_PCD / 2, 90 + 90 * k, ZB + TB), dn, ["cap-bot"], TB, "stub-bot", 16)      # no sheet gives this tap depth: 16mm assumed
    ring = t.LT_RING_BOLT_PCD / 2
    for k in range(t.LT_FRAME_MOUNT_BOLT_TOP):
        add("Bearing ring → mount plate", "91294A337", "ll-csk-m10x50", polar(ring, 90 + 60 * k, t.LT_TOPRING_Z0), up, ["ring-seat"], t.LT_TOPRING_H, "plate-top", 0, moves=False)
    for k in range(t.LT_FRAME_MOUNT_BOLT_BOT):
        add("Bearing collar → mount plate", "91294A336", "ll-csk-m10x45", polar(ring, 90 + 45 * k, t.LT_COLLAR_Z0 + t.LT_COLLAR_H), dn, ["collar"], t.LT_COLLAR_H, "plate-bot", 0, moves=False)
    add("End retainer", "92314A787", "ll-csk-m10x25", (0, 0, H + t.LT_STUB_FLANGE_T + t.LT_STUB_SHAFT_L + t.LT_RETAINER_T), dn, ["retainer"], t.LT_RETAINER_T, "stub-top", t.LT_RETAINER_TAP_D)
    S = t.LT_HANDLE_STILE_W
    xs = IR - S / 2
    for end, z, d, inner, q in (("top", H, dn, H - TT, -1), ("bot", ZB, up, ZB + TB, 1)):
        add("Cap → stile plug", "91294A337", "ll-csk-m10x50", (xs, 0, z), d, [f"cap-{end}"], TT, f"plug-{end}", t.LT_STILE_TAP_DEPTH)
        for dz in (16, 30):
            add("Stile plug lock", "92605A127", "fp-way-stop-screw", (xs - S / 2, 0, inner + q * dz), (1, 0, 0), ["stile"], t.LT_HANDLE_STILE_T, f"plug-{end}", 5)
        for az in rim_degs(t.LT_RIVET_N):
            c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
            add("Shell → rim angle", "97525A430", "ll-rivets-shell", polar(OR, az, inner + q * t.LT_LAP_H / 2), (-c, -s, 0), ["shell", rim(end, az)], OR - CR + t.LT_RIM_T)
        for az in rim_degs(t.LT_RIM_RIVET_N):
            add("Rim angle → cap", "97525A440", "ll-rivets-long", polar(CR - t.LT_RIM_LEG / 2, az, z), d, [f"cap-{end}", rim(end, az)], TT + t.LT_RIM_T)
    nut = CATALOG["95105A183"]
    for s in (-1, 1):
        for k in (0, 1):
            zh = t.LT_DRUM_HANDLE_Z + s * (t.HP_PULL_HANDLE_L / 2 - t.HP_PULL_HANDLE_HOLE_IN - k * t.HP_PULL_HANDLE_HOLE_PITCH)
            add("Handle → stile", "91287A137", "bolt-m6x20", (xs - S / 2 - nut["flange_t"] - t.HP_PULL_HANDLE_FOOT_T, 0, zh), (1, 0, 0), ["handle"], t.HP_PULL_HANDLE_FOOT_T, "stile", nut="95105A183")
    for side, az, s, end in (("a", wiper_degs()[-1], -1, t.LT_WIPER_N - 1), ("b", wiper_degs()[0], 1, 0)):
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        (x, y), = across([(t.LT_DRUM_CHAN_R_OUT, s * (t.LT_DRUM_CHAN_RIVET_IN - EDGE_IN))], az)
        for z in chan_zs():                                  # drawn over the channel as it comes; the rivet draws the legs up to LT_DRUM_CHAN_STACK
            add("Channel → shell", "97525A440", "ll-rivets-long", (x, y, z), (-c, -q, 0), [f"chan-{side}", f"holder-{end}", "shell", f"filler-{side}"], t.LT_DRUM_CHAN_W)
    z0, n, v = t.LT_WIPER_Z[0], t.LT_HOLDER_RIVET_N, t.LT_WIPER_HOLDER_W
    between = [z - t.LT_DRUM_CHAN_RIVET_PITCH / 2 for z in chan_zs()][:t.LT_HOLDER_END_RIVET_N]
    for k, az in enumerate(wiper_degs()):
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        off = (t.LT_WIPER_HOLDER_CH + t.LT_WIPER_HOLDER_FL) / 4 * (-1 if k == t.LT_WIPER_N - 1 else 1)
        for row in range(t.LT_HOLDER_RIVET_ROWS[k]):
            (x, y), = across([(OR + v, off * (1 - 2 * row))], az)
            for z in between if k in (0, t.LT_WIPER_N - 1) else [z0 + (i + (1 + row) / 2) * t.LT_HOLDER_RIVET_STEP for i in range(n - row)]:
                add("Brush holder → shell", "97525A425", "ll-holder-rivets", (x, y, z), (-c, -q, 0), [f"holder-{k}", "shell"], v + t.LT_DRUM_T + t.LT_HOLDER_WASHER_T, washer=t.LT_HOLDER_WASHER_T)
    m = t.LT_HOUSING_RIVETS_PER_ARC
    for k, mid in (("far", 90), ("near", 270)):
        for end, z in (("top", t.LT_HOUSING_RIVET_Z_TOP), ("bot", t.LT_HOUSING_RIVET_Z_BOT)):
            for i in range(m):
                az = mid - 50 + (i + 0.5) * 100 / m
                c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
                add("Housing panel → rivet ring", "97525A435", "ll-rivets-housing", polar(HR, az, z), (-c, -q, 0), [f"skin-{k}", f"ring-{end}-{k}"], t.LT_HOUSING_T + t.LT_HOUSING_RING_T, moves=False)
    p, T, u = t.LT_HBAR_RIVET_PITCH, t.LT_TIE_T, t.LT_HBAR_RIVET_U
    n = int((t.LT_CAGE_TOP - t.LT_CAGE_BOT) / p)
    yr, washer = t.LT_TIE_YD1 - t.LT_FRAME_RHS / 2, "91166A270"
    for sx, sy, x, y in CORNERS:
        az, s = mullion_az(sx, sy), sx * sy                  # s: which way round the panel's slot is
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        (px, py), = across([(t.LT_HBAR_FACE_R, s * u)], az)
        for i in range(n):
            add("Mullion → housing panel", "97525A430", "ll-rivets-shell", (px, py, (t.LT_CAGE_BOT + t.LT_CAGE_TOP + (2 * i - n + 1) * p) / 2), (-c, -q, 0),
                [f"mullion-{x}-{y}", f"skin-{y}"], t.LT_HBAR_STACK, moves=False)
        for end, z, d in rail_faces():
            band, tie, clip = "sill" if end == "bot" else "header", f"tie-{end}-{x}-{y}", f"clip-{end}-{x}-{y}"
            for side, held in ((s, f"skin-{y}"), (-s, f"{band}-{x}")):
                (px, py), = across([(t.LT_HBAR_FACE_R + T, side * u)], az)
                add("L-clip → mullion", "97525A440", "ll-rivets-long", (px, py, z - d * (T + t.LT_TIE_LEG) / 2), (-c, -q, 0), [clip, f"mullion-{x}-{y}", held], t.LT_CLIP_STACK, moves=False)
            add("L-clip → tie", "91280A083", "ll-mullion-bolt-m8", (sx * t.LT_TIE_BOLT_X, sy * t.LT_TIE_BOLT_YD, z - d * T), (0, 0, d), [clip, tie], 2 * T, moves=False,
                under=(washer,), back=(washer, "90576A815"))
            rail = f"rail-x{sy * yr - t.LT_FRAME_RHS / 2:.0f}{min(z, z - d * t.LT_FRAME_RHS):.0f}"
            for dx in (-1, 1):
                for dy in (-1, 1):
                    at = sx * t.LT_TIE_BOLT_X + dx * t.LT_TIE_RIVET_DX / 2, sy * yr + dy * t.LT_TIE_RIVET_DYD / 2, z + d * T
                    add("Mullion tie → cage rail", "97525A425", "ll-holder-rivets", at, (0, 0, -d), [tie, rail], T + t.LT_FRAME_T, moves=False)
    return J


def chan_zs():
    """Heights of the rivets down each opening-edge channel, from the top."""
    return [H - t.LT_DRUM_CHAN_RIVET_END - k * t.LT_DRUM_CHAN_RIVET_PITCH for k in range(t.LT_DRUM_CHAN_RIVET_N)]


# Contacts the design intends: (names, why). drum_check.py lists them apart from the overlaps between rigid parts.
MEANT = [(r"foam seal", "foam compressed or crossed by"), (r"Mullion → housing panel fastener/Strip brush|Strip brush/Mullion → housing panel fastener", "bristles bent by"), (r"Strip brush", "bristles bent by"), (r"^Bottom cap/Drum-lock plunger", "M16 thread in its tapped hole")]


# the drum, housing, hubs and cage of the 3D generators, which this definition replaces
SWAP = {"old": r"LT |Drum (frame|top|bottom|upper|lower) |Drum-lock ", "anchor": ("LT Drum C-shell", "shell"),
        "like": {q: "Drum frame rail" for q in ("post", "foot", "rail", "beam", "plate", "weld-plate", "ring-seat", "collar", "bearing", "block")}}


def build():
    """→ (parts, joints): every joint's holes cut in the parts it holds."""
    return _drilled(rotor() + housing(), joints())
