# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_def.py — the revolving drum and its housing, defined once. The checks, the 2D sheets and the 3D view all read this.

Origin on the drum axis at floor level; the drum opening faces 180°, the axle beams run through 90° and 270°.
A part is a solid plus its material and registry key. A joint is one fastener: the catalog number, where its head bears,
which way it points and what it passes through; the holes in the parts are cut from it, so a hole cannot be without its
fastener. Nothing here draws threads: the sheets draw a joint's internals from the same record.
"""
import math
import os
import sys
from dataclasses import dataclass, field

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(_HERE, "..", "models"), os.path.join(_HERE, "..", "generators")]

import kernel as K                                                          # noqa: E402
import tbs_constants as t                                                   # noqa: E402

IN = 25.4
RHO = {"6061": 2700, "6063": 2700, "steel": 7850, "stainless": 7930, "HDPE": 950}     # kg/m³, as generate_weight_analysis.py

# Fasteners not yet in tbs_constants.FASTENERS, read off the drawings in eng-specs/
CATALOG = t.FASTENERS | {
    "91294A337": dict(kind="flat", d=10, L=50, head_d=20, head_h=5.5, key=6),
    "91294A336": dict(kind="flat", d=10, L=45, head_d=20, head_h=5.5, key=6),
    "92314A787": dict(kind="hex", d=10, L=25, head_af=17, head_h=6.4),
    "92605A127": dict(kind="set", d=6, L=8, key=3),
    "97525A425": dict(kind="rivet", d=0.125 * IN, L=0.400 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.188 * IN, 0.250 * IN)),
    "97525A430": dict(kind="rivet", d=0.125 * IN, L=0.462 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.251 * IN, 0.312 * IN)),
    "97525A435": dict(kind="rivet", d=0.125 * IN, L=0.500 * IN, head_d=0.262 * IN, head_h=0.036 * IN, mandrel=0.076 * IN, grip=(0.313 * IN, 0.375 * IN)),
    "97525A440": dict(kind="rivet", d=0.125 * IN, L=0.650 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.376 * IN, 0.500 * IN)),
    "95105A183": dict(kind="rivnut", d=6, L=14.7, flange_d=12.7, flange_t=0.8, body_d=9.9, set_L=9.7, drill=10, grip=(0.7, 4.2)),
}
PITCH = {6: 1.0, 8: 1.25, 10: 1.5}
TAP_DRILL = {6: 5.0, 8: 6.8, 10: 8.5}
CLEAR = {6: 6.35, 8: 9.0, 10: 11.0}


@dataclass
class Part:
    key: str
    name: str
    solid: object
    mat: str
    reg: str                      # parts.py key
    color: str
    moves: bool                   # turns with the drum
    make: str = "made"            # made | bought | weld | context
    alpha: float = 1.0
    blank: object = None          # the solid before its joints were drilled


@dataclass
class Joint:
    name: str                     # the pattern it belongs to
    spec: str
    reg: str
    at: tuple                     # where the head bears (flat head: center of the flush face)
    d: tuple                      # unit vector, head → tip
    through: list
    grip: float                   # head bearing face → far face of the last part it passes through
    into: str = None              # tapped part, or the wall a rivet nut sits in
    tap: float = 0                # full-thread depth in `into`; 0 = tapped right through
    nut: str = None
    washer: float = 0             # backup washer under the formed tail, part of the grip
    moves: bool = True
    solid: object = field(default=None, repr=False)

    @property
    def cat(self):
        return CATALOG[self.spec]

    @property
    def az(self):
        return math.degrees(math.atan2(self.at[1], self.at[0])) % 360


H, ZB = t.DRUM_H_LT, t.LT_DRUM_Z_BOT                     # top-cap top, bottom-cap underside
TT, TB = t.LT_CAP_TOP_T, t.LT_CAP_BOT_T
OR, IR, CR = t.LT_DRUM_OR, t.LT_DRUM_OR - t.LT_DRUM_T, t.LT_CAP_OD / 2
HR, HB = t.LT_HOUSING_R, t.LT_HOUSING_R - t.LT_HOUSING_T
OPEN = t.LT_OPENING_DEG
RIM_GAP = getattr(t, "LT_RIM_STILE_GAP", 48)             # rim-angle gap at the stile (decided on tidy-up, dba27b29a)
_HALF = math.degrees(math.asin(RIM_GAP / t.LT_CAP_OD))
RIM_SEG = t.LT_SHELL_ARC / 2 - _HALF                     # one rim-angle segment (deg)
RIM_SEG_L = math.radians(RIM_SEG) * CR                   # and its length on the heel (mm)
RIM_CLR = (CR - t.LT_RIM_LEG) * math.sin(math.radians(_HALF)) - t.LT_HANDLE_STILE_W / 2      # stile side → rim-angle end
SHELL_RIVETS, RIM_RIVETS = 2 * math.ceil(RIM_SEG_L / t.LT_RIVET_PITCH), 2 * math.ceil(RIM_SEG_L / t.LT_RIM_RIVET_PITCH)   # per cap
CHAN_EDGE = 40                                           # top edge → first opening-edge rivet, the remainder at the bottom
AL, ST, SS, FOAM = "#C8D8E8", "#B0B0B8", "#C9CCD2", "#3A3A3A"


def polar(r, az, z):
    return r * math.cos(math.radians(az)), r * math.sin(math.radians(az)), z


def across(r_s, az):
    """Section corners given as (radius, tangential offset) at angle az → plan points."""
    c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
    return [(r * c - q * s, r * s + q * c) for r, q in r_s]


def rect(r0, r1, z0, z1):
    return [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]


def rim_degs(n):
    """n rivets per cap, half centered on each rim-angle segment."""
    side = [OPEN / 2 + (i + 0.5) * RIM_SEG / (n // 2) for i in range(n // 2)]
    return [180 + a for a in side] + [180 - a for a in side]


def tube(x, y, z, L, w, h, wall, axis):
    """Hollow rectangular stock with its corner at (x, y, z), running L along `axis`; w and h are its outer sizes."""
    if axis == "z":
        return K.cut(K.box(x, y, z, w, h, L), K.box(x + wall, y + wall, z - 1, w - 2 * wall, h - 2 * wall, L + 2))
    if axis == "y":
        return K.cut(K.box(x, y, z, w, L, h), K.box(x + wall, y - 1, z + wall, w - 2 * wall, L + 2, h - 2 * wall))
    return K.cut(K.box(x, y, z, L, w, h), K.box(x - 1, y + wall, z + wall, L + 2, w - 2 * wall, h - 2 * wall))


def rotor():
    P = []
    add = lambda *a, **k: P.append(Part(*a, **{"moves": True} | k))
    add("shell", "Drum shell", K.turned(rect(IR, OR, ZB, H), -180 + OPEN / 2, 180 - OPEN / 2), "HDPE", "ll-pp-drum", "#E8DFCC", alpha=0.6)
    add("cap-top", "Top cap", K.turned(rect(0, CR, H - TT, H)), "6061", "ll-caps-al", AL)
    spigot = t.LT_LSTUB_SPIGOT_D / 2
    lock = K.rod(polar(t.LT_TLOCK_R, t.LT_TLOCK_ANG, ZB - 1), (0, 0, 1), 14.5 / 2, TB + 2)
    add("cap-bot", "Bottom cap", K.cut(K.turned(rect(0, CR, ZB, ZB + TB)), K.rod((0, 0, ZB - 1), (0, 0, 1), spigot, t.LT_LSTUB_SPIGOT_L + 1.5), lock),
        "6061", "ll-caps-al", AL)

    L, T = t.LT_RIM_LEG, t.LT_RIM_T
    for end, z, s in (("top", H - TT, -1), ("bot", ZB + TB, 1)):
        prof = [(CR, z), (CR, z + s * L), (CR - T, z + s * L), (CR - T, z + s * T), (CR - L, z + s * T), (CR - L, z)]
        for side, a0, a1 in (("a", _HALF, 180 - OPEN / 2), ("b", -180 + OPEN / 2, -_HALF)):
            add(f"rim-{end}-{side}", f"Rim angle ({end}, segment {side})", K.turned(prof, a0, a1), "6061", "ll-rim-angle", AL)

    C, G = t.LT_DRUM_CHAN_T, t.LT_DRUM_CHAN_LEG
    o, i = (IR + OR + t.LT_DRUM_CHAN_W) / 2, (IR + OR - t.LT_DRUM_CHAN_W) / 2      # the stock slot is 6.35mm, centered on the 3.18mm wall
    for side, az, s in (("a", 180 - OPEN / 2, -1), ("b", 180 + OPEN / 2, 1)):
        u = [(i, -C), (o, -C), (o, G - C), (o - C, G - C), (o - C, 0), (i + C, 0), (i + C, G - C), (i, G - C)]
        add(f"chan-{side}", f"Opening-edge channel ({side})", K.prism(across([(r, s * q) for r, q in u], az), ZB, H - ZB), "6063", "ll-drum-channel", AL)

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
    zb0, zb1 = ZB + t.LT_END_SEAL_W + 5, H - t.LT_END_SEAL_W - 5
    global BRUSH_R
    v, f, c, h, b = t.LT_WIPER_HOLDER_W, t.LT_WIPER_HOLDER_FL / 2, t.LT_WIPER_HOLDER_CH / 2, t.LT_WIPER_HOLDER_H, t.LT_WIPER_BACKING / 2
    BRUSH_R = OR + 2 * v + 2 * b                                # where the brush backing ends and the bristles start
    prof = [(0, -f), (v, -f), (v, -c), (h, -c), (h, -c + v + 1.5), (h - v, -c + v + 1.5), (h - v, -c + v), (2 * v, -c + v), (2 * v, c - v), (h - v, c - v),
            (h - v, c - v - 1.5), (h, c - v - 1.5), (h, c), (v, c), (v, f), (0, f)]
    for k, az in enumerate(wiper_degs()):
        add(f"holder-{k}", f"Brush holder {k + 1} (8813T426)", K.prism(across([(OR + r, q) for r, q in prof], az), zb0, zb1 - zb0), "6063", "ll-wiper-holder", AL)
        brush = [(OR + 2 * v, -b), (OR + 2 * v + 2 * b, -b), (OR + 2 * v + 2 * b, -1.6), (HB, -1.6), (HB, 1.6), (OR + 2 * v + 2 * b, 1.6), (OR + 2 * v + 2 * b, b), (OR + 2 * v, b)]
        add(f"brush-{k}", f"Strip brush {k + 1} (74405T126)", K.prism(across(brush, az), zb0, zb1 - zb0), None, "ll-wiper-brush", "#202020", make="bought")

    add("lock", "Drum-lock plunger (97158A120)", plunger(t.LT_TLOCK_KNOB_TOP, 0), "stainless", "ll-drum-lock-plunger", "#8C929A", make="bought")
    return P


def plunger(knob, pin):
    """The drum lock with its knob top `knob` above the drum floor and its pin `pin` out of the threaded body."""
    x, y, _ = polar(t.LT_TLOCK_R, t.LT_TLOCK_ANG, 0)
    fl, up, seat = ZB + TB, (0, 0, 1), t.LT_TLOCK_COLLAR_T
    k0 = fl + knob - t.LT_TLOCK_KNOB_L
    b = [K.rod((x, y, t.LT_TLOCK_TIP_RUN), up, t.LT_TLOCK_THREAD / 2, t.LT_TLOCK_THREAD_L), K.rod((x, y, fl), up, t.LT_TLOCK_COLLAR_D / 2, seat),
         K.rod((x, y, k0), up, t.LT_TLOCK_KNOB_D / 2, t.LT_TLOCK_KNOB_L)]
    if k0 > fl + seat:
        b.append(K.rod((x, y, fl + seat), up, t.LT_TLOCK_NECK_D / 2, k0 - fl - seat))
    if pin:
        b.append(K.rod((x, y, t.LT_TLOCK_TIP_RUN - pin), up, t.LT_TLOCK_PIN_D / 2, pin))
    return K.join(*b)


def wiper_degs():
    return [(180 + OPEN / 2 + k * t.LT_WIPER_SPACING) % 360 for k in range(t.LT_WIPER_N)]


def housing():
    P = []
    add = lambda *a, **k: P.append(Part(*a, **{"moves": False} | k))
    Z0, Z1, b0, b1 = t.LT_CAGE_BOT, t.LT_CAGE_TOP, t.LT_BBEAM_Z1, t.LT_TBEAM_Z0
    N = t.LT_BEAM_NOTCH_DEG
    for k, az in (("far", 90), ("near", 270)):
        skin = K.cut(K.turned(rect(HB, HR, Z0, Z1), az - 50, az + 50), K.turned(rect(HB - 1, HR + 1, Z0 - 1, b0), az - N, az + N), K.turned(rect(HB - 1, HR + 1, b1, Z1 + 1), az - N, az + N))
        add(f"skin-{k}", f"Housing arc panel ({k})", skin, "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
    for k, az in (("in", 0), ("out", 180)):
        add(f"sill-{k}", f"Sill band ({k})", K.turned(rect(HB, HR, Z0, b0 + t.LT_SILL_H), az - OPEN / 2, az + OPEN / 2), "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
        add(f"header-{k}", f"Header band ({k})", K.turned(rect(HB, HR, b1 - t.LT_HEADER_H, Z1), az - OPEN / 2, az + OPEN / 2), "HDPE", "ll-hdpe-housing", AL, alpha=0.5)
    Rc, s, g, w = HR - t.LT_HOUSING_T / 2, t.LT_HBAR_SLOT / 2, t.LT_HBAR_LEG, t.LT_HBAR_T
    o, i, v = Rc + s, Rc - s, w / 2
    hbar = [(o + w, -g), (o + w, g), (o, g), (o, v), (i, v), (i, g), (i - w, g), (i - w, -g), (i, -g), (i, -v), (o, -v), (o, -g)]
    for k, az in enumerate((-OPEN / 2, OPEN / 2, 180 - OPEN / 2, 180 + OPEN / 2)):
        add(f"mullion-{k}", f"H-mullion {k + 1}", K.prism(across(hbar, az), Z0, Z1 - Z0), "6063", "ll-edge-channel", AL)
    for end, z0, z1 in (("bot", Z0, b0), ("top", b1, Z1)):
        for k, az in (("far", 90), ("near", 270)):
            pad = K.cut(K.turned(rect(HB, HR, z0, z1), az - N, az + N), K.box(-t.LT_AXLE_BEAM_W / 2, -600, z0 - 1, t.LT_AXLE_BEAM_W, 1200, z1 - z0 + 2))
            add(f"notch-{end}-{k}", f"Beam-notch foam seal ({end} {k})", pad, None, "ll-beam-notch-seal", FOAM, make="bought")
    # where today's sheets and model put them: flat leg level with the beams' outer faces, over the rails, panels and mullions
    q, e = t.LT_STRIP_LEG, t.LT_STRIP_T
    ya, yb = t.DRUM_CAGE_YD_L - t.DRUM_CY, t.DRUM_CAGE_YD_R - t.DRUM_CY
    for k, sx in (("in", 1), ("out", -1)):
        xm = sx * HR * math.cos(math.radians(OPEN / 2))
        for end, z, u in (("bot", Z0, 1), ("top", Z1, -1)):
            a, b, c = xm - sx * q / 2, xm - sx * (q / 2 - e), xm + sx * q / 2
            add(f"strip-{end}-{k}", f"Channel-support strip ({end} {k})",
                K.bar([(a, ya, z), (c, ya, z), (c, ya, z + u * e), (b, ya, z + u * e), (b, ya, z + u * q), (a, ya, z + u * q)], (0, yb - ya, 0)), "6061", "ll-channel-strip", AL)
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
        for az in rim_degs(SHELL_RIVETS):
            c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
            add("Shell → rim angle", "97525A430", "ll-rivets-shell", polar(OR, az, inner + q * t.LT_LAP_H / 2), (-c, -s, 0), ["shell", rim(end, az)], OR - CR + t.LT_RIM_T)
        for az in rim_degs(RIM_RIVETS):
            add("Rim angle → cap", "97525A440", "ll-rivets-long", polar(CR - t.LT_RIM_LEG / 2, az, z), d, [f"cap-{end}", rim(end, az)], TT + t.LT_RIM_T)
    nut = CATALOG["95105A183"]
    for s in (-1, 1):
        for k in (0, 1):
            zh = t.LT_DRUM_HANDLE_Z + s * (t.HP_PULL_HANDLE_L / 2 - t.HP_PULL_HANDLE_HOLE_IN - k * t.HP_PULL_HANDLE_HOLE_PITCH)
            add("Handle → stile", "91287A137", "bolt-m6x20", (xs - S / 2 - nut["flange_t"] - t.HP_PULL_HANDLE_FOOT_T, 0, zh), (1, 0, 0), ["handle"], t.HP_PULL_HANDLE_FOOT_T, "stile", nut="95105A183")
    C, G = t.LT_DRUM_CHAN_T, t.LT_DRUM_CHAN_LEG
    n = int((H - ZB - 2 * CHAN_EDGE) / t.LT_DRUM_CHAN_RIVET_PITCH) + 1
    for side, az, s in (("a", 180 - OPEN / 2, -1), ("b", 180 + OPEN / 2, 1)):
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        (x, y), = across([((IR + OR + t.LT_DRUM_CHAN_W) / 2, s * (G - C) / 2)], az)
        for k in range(n):
            add("Channel → shell", "97525A440", "ll-rivets-long", (x, y, H - CHAN_EDGE - k * t.LT_DRUM_CHAN_RIVET_PITCH), (-c, -q, 0), [f"chan-{side}", "shell"], t.LT_DRUM_CHAN_W)
    z0, z1, v = ZB + t.LT_END_SEAL_W + 5, H - t.LT_END_SEAL_W - 5, t.LT_WIPER_HOLDER_W
    n = math.ceil((z1 - z0) / t.LT_HOLDER_RIVET_PITCH) + 1
    for k, az in enumerate(wiper_degs()):
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        off = (t.LT_WIPER_HOLDER_CH + t.LT_WIPER_HOLDER_FL) / 4 * (-1 if k == t.LT_WIPER_N - 1 else 1)
        (x, y), = across([(OR + v, off)], az)
        for i in range(n):
            add("Brush holder → shell", "97525A425", "ll-holder-rivets", (x, y, z0 + (i + 0.5) * (z1 - z0) / n), (-c, -q, 0), [f"holder-{k}", "shell"], v + t.LT_DRUM_T + t.LT_HOLDER_WASHER_T, washer=t.LT_HOLDER_WASHER_T)
    m = t.LT_HOUSING_RIVETS_PER_ARC
    for k, mid in (("far", 90), ("near", 270)):
        for end, z in (("top", t.LT_HOUSING_RIVET_Z_TOP), ("bot", t.LT_HOUSING_RIVET_Z_BOT)):
            for i in range(m):
                az = mid - 50 + (i + 0.5) * 100 / m
                c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
                add("Housing panel → rivet ring", "97525A435", "ll-rivets-housing", polar(HR, az, z), (-c, -q, 0), [f"skin-{k}", f"ring-{end}-{k}"], t.LT_HOUSING_T + t.LT_HOUSING_RING_T, moves=False)
    w, p = t.LT_HBAR_SLOT + 2 * t.LT_HBAR_T, t.LT_HBAR_RIVET_PITCH
    n = int((t.LT_CAGE_TOP - t.LT_CAGE_BOT) / p)
    for k, (az, s, skin) in enumerate(((-OPEN / 2, -1, "near"), (OPEN / 2, 1, "far"), (180 - OPEN / 2, -1, "far"), (180 + OPEN / 2, 1, "near"))):
        c, q = math.cos(math.radians(az)), math.sin(math.radians(az))
        (x, y), = across([(HR - t.LT_HOUSING_T / 2 + w / 2, s * t.LT_HBAR_LEG / 2)], az)
        for i in range(n):
            add("Mullion → housing panel", "97525A440", "ll-rivets-long", (x, y, (t.LT_CAGE_BOT + t.LT_CAGE_TOP + (2 * i - n + 1) * p) / 2), (-c, -q, 0), [f"mullion-{k}", f"skin-{skin}"], w, moves=False)
    return J


# Contacts the design intends: (names, why). drum_check.py lists them apart from the overlaps between rigid parts.
MEANT = [(r"foam seal", "foam compressed or crossed by"), (r"Mullion → housing panel fastener/Strip brush|Strip brush/Mullion → housing panel fastener", "bristles bent by"), (r"Strip brush", "bristles bent by"), (r"^Bottom cap/Drum-lock plunger", "M16 thread in its tapped hole")]


def move(p, d, s):
    return tuple(a + b * s for a, b in zip(p, d))


def drill(j):
    """[(part key, cutting tool)] for one joint."""
    c, out = j.cat, []
    dia = t.LT_RIVET_HOLE if c["kind"] == "rivet" else CLEAR.get(c["d"], c["d"])
    if c["kind"] == "set":
        dia = TAP_DRILL[c["d"]]
    for i, key in enumerate(j.through):
        tool = K.rod(move(j.at, j.d, -2), j.d, dia / 2, j.grip + 2.5)
        if i == 0 and c["kind"] == "flat":
            r = (c["head_d"] + 0.5) / 2                                # as LT_SEAT_CSK_D: the head seats flush
            tool = K.join(tool, K.cone(move(j.at, j.d, -1), j.d, r + 1, dia / 2, r + 1 - dia / 2))
        out.append((key, tool))
    if j.nut:
        n = CATALOG[j.nut]
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 1), j.d, n["drill"] / 2, n["flange_t"] + n["grip"][1] + 1)))
    elif c["kind"] == "set":
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 1), j.d, 5 / 2, c["L"] - j.grip + 1)))
    elif j.into:
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 0.5), j.d, TAP_DRILL[c["d"]] / 2, (j.tap + 2 if j.tap else 40) + 0.5)))
    return out


def tail(j):
    """Set rivet: drawn length and diameter of the formed tail (schematic: the datasheet gives no set size)."""
    return max(1.5, (j.cat["L"] - j.grip) * 0.6), 1.5 * j.cat["d"]


def hardware(j):
    """The fastener's outer shape for the 3D view."""
    c, back = j.cat, tuple(-v for v in j.d)
    r = c["d"] / 2
    if c["kind"] == "flat":
        n = c["head_d"] / 2 - r
        return K.join(K.rod(j.at, j.d, r, c["L"]), K.cone(j.at, j.d, c["head_d"] / 2, r, n))
    if c["kind"] == "set":
        return K.rod(j.at, j.d, r, c["L"])
    if c["kind"] == "rivet":
        n, w = tail(j)
        return K.join(K.rod(j.at, j.d, r, j.grip), K.cone(j.at, back, c["head_d"] / 2, c["head_d"] / 4, c["head_h"]), K.rod(move(j.at, j.d, j.grip), j.d, w / 2, n))
    body = K.join(K.rod(j.at, j.d, r, c["L"]), K.hexagon(j.at, back, c["head_af"], c["head_h"]))
    if j.nut:
        n, p = CATALOG[j.nut], move(j.at, j.d, j.grip)
        body = K.join(body, K.rod(p, j.d, n["flange_d"] / 2, n["flange_t"]), K.rod(p, j.d, n["body_d"] / 2, n["flange_t"] + n["set_L"]))
    return body


def build():
    """→ (parts, joints): every joint's holes cut in the parts it holds."""
    parts, js = rotor() + housing(), joints()
    tools = {}
    for j in js:
        for key, tool in drill(j):
            tools.setdefault(key, []).append(tool)
        j.solid = hardware(j)
    unknown = set(tools) - {p.key for p in parts}
    if unknown:
        raise RuntimeError(f"joints name parts that do not exist: {unknown}")
    for p in parts:
        p.blank = p.solid
        p.solid = K.cut(p.solid, *tools.get(p.key, []))
    return parts, js
