# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_def.py — the spray bar, defined once: beam, side manifold with its jets and ties, the two wheel carriages, the ball
joint, arm, pole and the center feed. The processing tray it rolls in is spray_tray_def.py.

Container coordinates (X toward the IBC end, Yd from the pinhole wall, Z up). The bar is drawn parked at mid-tray with the
tray floor under its wheels at the near-rim height, as in the 3D model; at() moves the whole bar.
"""
import math

import kernel as K
import part as P
import spray_hose
import tbs_constants as t
from part import AL, RHO, SS, Joint, Part                                   # noqa: F401  (the viewer reads RHO here)

GY = t.SPRAY_PARK_YD                                     # parked position of the beam's center line
CX = t.SPRAY_BAR_SLIT_X                                   # beam center: ball joint, feed, walkway slit
FLOOR = t.SPRAY_PARK_FLOOR_Z                              # tray floor under the parked bar's wheels
B, WALL = t.SPRAY_BAR_BEAM_W, t.SPRAY_BAR_BEAM_T
ZB, ZT = FLOOR + t.SPRAY_BAR_BEAM_BOT_RISE, FLOOR + t.SPRAY_BAR_BEAM_TOP_RISE
OD, ID = t.SPRAY_BAR_POLY_OD, t.SPRAY_BAR_POLY_ID
PY, PZ = B / 2 + OD / 2, ZB + t.SPRAY_BAR_BEAM_H / 2      # manifold center: off the beam's center line, height
PLATE_Z = FLOOR + t.SPRAY_CARRIAGE_PLATE_RISE             # wing underside = top of the axle
PLATE_T, PLATE_TOP = t.SPRAY_CARRIAGE_PLATE_T, PLATE_Z + t.SPRAY_CARRIAGE_PLATE_T
AXLE_Z = FLOOR + t.SPRAY_BAR_AXLE_RISE
BALL_Z = ZT + t.SPRAY_JOINT_BALL_Z
_U = (0.0, t.SPRAY_POLE_HAND_YD - GY, t.SPRAY_POLE_HAND_Z - BALL_Z)
U = tuple(v / math.hypot(*_U) for v in _U)                # arm axis, ball center → operator's hand

# Drawn sizes no datasheet or constant gives
BALL_D, STUD_HOLE = 16, 24                                # ball of the igus joint; mouth of its housing
JET_BORE, TEE_BORE, FEED_BORE = 2, 15, 9                  # passages of the jet, the tee's run and the 1/2in barbs
JET_POINT, JET_SLIT = 3, 1                                                  # length of the jet tail's point, width of the opening the water leaves by
TIE_HEAD = (8, 5, 8)                                      # X × Yd × Z
GRIP_D, GRIP_L = 36, 130                                  # the pole's own grip
BLACK, TIE, NOZZLE, FITTING, DELRIN, JOINT = "#4B4F54", "#1E1E1E", "#3B7A3B", "#9A9AA2", "#4A4B52", "#3A3A40"

P.CATALOG.setdefault("90415A129", dict(kind="flange_hex", d=t.SPRAY_JOINT_SCREW_D, L=t.SPRAY_JOINT_SCREW_L, head_d=t.SPRAY_JOINT_SCREW_HEAD_D, head_h=t.SPRAY_JOINT_SCREW_HEAD_H))
P.CATALOG.setdefault("90710A125", dict(kind="hexnut", d=t.SPRAY_JOINT_STUD_D, af=t.SPRAY_ARM_JAMNUT_AF, h=t.SPRAY_ARM_JAMNUT_H))

JETS = [t.SPRAY_NOZZLE_X_L + k * t.SPRAY_BAR_NOZZLE_PITCH for k in range(t.SPRAY_BAR_N_NOZZLES)]
ENDS = (("l", t.SPRAY_BEAM_X_L, 1), ("r", t.SPRAY_BEAM_X_R, -1))              # carriage, its station datum, direction toward mid-beam
SIDES = (("n", -1), ("f", 1))                                                 # wing on the near-wall or the far-wall side


def ring_bar(outer, inner, x, w):
    """A band of width w along X from its outer and inner (Yd, Z) outlines."""
    return K.cut(K.bar([(x, y, z) for y, z in outer], (w, 0, 0)), K.bar([(x - 1, y, z) for y, z in inner], (w + 2, 0, 0)))


def barb(p, d, length, r=t.SPRAY_FEED_HOSE_ID / 2):
    """A hose barb from p along d: three ridges on a spigot of the hose's bore."""
    n, ridge = 3, 1.5
    step = length / n
    return K.join(K.rod(p, d, r, length), *(K.cone(P.move(p, d, k * step), d, r + ridge, r, step) for k in range(n)))


def manifold():
    """3/4in poly pipe with both ends folded back level, away from the beam; → (pipe, water in the straight run)."""
    d0, d1 = t.SPRAY_FEED_TEE_BOW
    x0, x1, y = t.SPRAY_MANIFOLD_X_L + OD, t.SPRAY_MANIFOLD_X_R - OD, GY + PY
    off, (b0, b1) = t.SPRAY_MANIFOLD_CLIP_WALL, (q - OD for q in t.SPRAY_MANIFOLD_BOW)
    tail = t.SPRAY_MANIFOLD_TAIL - OD
    c = lambda r: [(OD / 2 + 0.05 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 10)]

    def run(r):
        path = [(x0, y + off), (x0 + b0, y + off), (x0 + b1, y), *((CX + d, y + bow(CX + d)) for d in (-d1, -d0, d0, d1)), (x1 - b1, y), (x1 - b0, y + off), (x1, y + off)]
        out = [K.hose([(a, b, PZ) for a, b in path], r, 60)]
        for x, a, s in ((x0, 90, 1), (x1, -90, -1)):
            out.append(K.shift(K.turned(c(r), a, a + 180), (x, y + off + OD / 2, PZ)))
            out.append(K.rod((x, y + off + OD, PZ), (s, 0, 0), r, tail))
        return out
    pipe = K.cut(K.join(*run(OD / 2)), *run(ID / 2))
    gap = t.SPRAY_FEED_TEE_L / 2 - t.SPRAY_FEED_BARB_IN                       # the tee is spliced in at mid-beam
    pipe = K.cut(pipe, K.box(CX - gap, y - OD, PZ - OD, 2 * gap, 2 * OD, 2 * OD),
                 *(K.rod((x, y + bow(x) + ID / 2 - 2, PZ), (0, 1, 0), t.SPRAY_JET_THREAD_D / 2, 8) for x in JETS))
    return pipe, K.cut(run(ID / 2)[0], K.box(CX - gap - t.SPRAY_FEED_BARB_IN, y - OD, PZ - OD, 2 * (gap + t.SPRAY_FEED_BARB_IN), 2 * OD, 2 * OD))


bow = t.spray_manifold_bow


def figure8(x):
    """The clamp over both legs of the fold; its wall bears on the beam's face."""
    y, w = GY + PY + t.SPRAY_MANIFOLD_CLIP_WALL, t.SPRAY_MANIFOLD_CLIP_T
    rim = OD / 2 + t.SPRAY_MANIFOLD_CLIP_WALL
    body = K.join(K.rod((x, y, PZ), (1, 0, 0), rim, w), K.rod((x, y + OD, PZ), (1, 0, 0), rim, w), K.box(x, y, PZ - rim, w, OD, 2 * rim))
    return K.cut(body, *(K.rod((x - 1, q, PZ), (1, 0, 0), OD / 2, w + 2) for q in (y, y + OD)))


def jet(x):
    """Half-circle jet, one piece: its 10-32 tail through the pipe wall at 3 o'clock, collar on the wall, and the slot between collar and cap open downward."""
    y, h, c = GY + PY + OD / 2, t.SPRAY_JET_THREAD_D / 2, t.SPRAY_JET_CORE_D / 2
    tail, r = t.SPRAY_JET_TAIL_L, t.SPRAY_JET_HEAD_D / 2
    lo, hi = t.SPRAY_JET_SLOT_Y - t.SPRAY_JET_SLOT_W / 2, t.SPRAY_JET_SLOT_Y + t.SPRAY_JET_SLOT_W / 2
    along = lambda y0, y1, q: K.rod((x, y + y0, PZ), (0, 1, 0), q, y1 - y0)
    body = K.join(along(JET_POINT - tail, 0, h), K.cone((x, y + JET_POINT - tail, PZ), (0, -1, 0), h, JET_BORE / 2 + 0.3, JET_POINT), along(0, lo, r), along(lo, hi, c), along(hi, t.SPRAY_JET_L, r))
    return K.cut(body, along(-tail - 1, t.SPRAY_JET_SLOT_Y + JET_SLIT / 2, JET_BORE / 2),
                 K.box(x - r, y + t.SPRAY_JET_SLOT_Y - JET_SLIT / 2, PZ - r, 2 * r, JET_SLIT, r))


def tie(x):
    w, th = t.SPRAY_MANIFOLD_TIE_W, t.SPRAY_MANIFOLD_TIE_T
    a, b, c = TIE_HEAD
    band = ring_bar(t.spray_tie_loop(GY, ZB, th, bow(x)), t.spray_tie_loop(GY, ZB, bow=bow(x)), x - w / 2, w)
    return K.join(band, K.box(x - a / 2, GY - B / 2 - th - b, PZ - c / 2, a, b + 0.5, c))


def wheel(xc, y):
    r, w, c, b = t.SPRAY_WHEEL_ROD_D / 2, t.SPRAY_BAR_WHEEL_W / 2, t.SPRAY_WHEEL_CHAMFER, t.SPRAY_WHEEL_BORE_D / 2
    half = [(b, w - c), (b + c, w), (r - c, w), (r, w - c)]
    disc = K.turned([(a, -z) for a, z in half] + half[::-1])
    return K.shift(_along_x(disc), (xc, y, AXLE_Z))


def _along_x(body):
    """Something turned about the Z axis, laid along X."""
    return K.spin(K.laid(body), 90)


def axle(xc, y, din):
    """Clevis pin with its head inboard, and the cotter pin across its outboard tip."""
    half, r = t.SPRAY_CARRIAGE_AXLE_L / 2, t.SPRAY_CARRIAGE_AXLE_D / 2
    tip = xc - din * half
    hole = tip + din * t.SPRAY_CARRIAGE_COTTER_D
    cr, cl = t.SPRAY_CARRIAGE_COTTER_D / 2, t.SPRAY_CARRIAGE_COTTER_L
    pin = K.join(K.rod((tip, y, AXLE_Z), (din, 0, 0), r, 2 * half), K.rod((xc + din * half, y, AXLE_Z), (din, 0, 0), t.SPRAY_CARRIAGE_AXLE_HEAD_D / 2, t.SPRAY_CARRIAGE_AXLE_HEAD_T))
    pin = K.cut(pin, K.rod((hole, y - 10, AXLE_Z), (0, 1, 0), cr, 20))
    eye = K.cut(K.rod((hole - cr / 2, y - r - 2 * cr, AXLE_Z), (1, 0, 0), 1.8 * cr, cr), K.rod((hole - cr, y - r - 2 * cr, AXLE_Z), (1, 0, 0), 0.8 * cr, 2 * cr))
    return pin, K.join(K.rod((hole, y - r - cr, AXLE_Z), (0, 1, 0), cr * 0.96, cl - 2), eye)


def stations(xend, din):
    """X of the wheel, the two saddles, the two bolt lines, and the wing's low edge, at one beam end."""
    xc = xend + din * t.SPRAY_CARRIAGE_X_C
    bolts = [xend + din * (t.SPRAY_CARRIAGE_X0 + t.SPRAY_CHEEK_BOLT_EDGE + k * t.SPRAY_CHEEK_BOLT_XP) for k in (0, 1)]
    x0 = xend + din * t.SPRAY_CARRIAGE_X0
    return xc, (xc - t.SPRAY_CARRIAGE_SADDLE_DX, xc + t.SPRAY_CARRIAGE_SADDLE_DX), bolts, min(x0, x0 + din * t.SPRAY_CARRIAGE_FOOT_W)


def wing(x0, xc, s, din):
    """One wing, notched in its inboard edge round the axle's head."""
    y0, y1 = sorted(GY + s * q for q in (t.SPRAY_CARRIAGE_WING_Y0, t.SPRAY_CARRIAGE_WING_Y0 + t.SPRAY_CARRIAGE_WING_L))
    w, l = t.SPRAY_CARRIAGE_SLOT_W, t.SPRAY_CARRIAGE_SLOT_L
    return K.cut(K.box(x0, y0, PLATE_Z, t.SPRAY_CARRIAGE_WING_W, y1 - y0, PLATE_T), K.box(xc - w / 2, GY + s * t.SPRAY_BAR_WHEEL_SP / 2 - l / 2, PLATE_Z - 1, w, l, PLATE_T + 2),
                 K.box((x0 + t.SPRAY_CARRIAGE_WING_W if din > 0 else x0) - t.SPRAY_WING_NOTCH_D, GY + s * t.SPRAY_BAR_WHEEL_SP / 2 - t.SPRAY_WING_NOTCH_W / 2, PLATE_Z - 1,
                       2 * t.SPRAY_WING_NOTCH_D, t.SPRAY_WING_NOTCH_W, PLATE_T + 2))


def carriage(end, xend, din):
    side, out = end.upper(), []
    add = lambda key, *a, **k: out.append(Part(f"c{end}-{key}", *a, **k))
    xc, saddles, bolts, x0 = stations(xend, din)
    leg, th = t.SPRAY_CHEEK_LEG, t.SPRAY_CHEEK_T
    for q, s in SIDES:
        y = GY + s * t.SPRAY_BAR_WHEEL_SP / 2
        add(f"wing-{q}", f"Carriage wing {side}", wing(x0, xc, s, din), "6061", "spray-al-plate", AL)
        add(f"wheel-{q}", f"Acetal wheel {side}", wheel(xc, y), "acetal", "spray-skate-wheel", DELRIN)
        pin, cot = axle(xc, y, din)
        add(f"axle-{q}", f"Axle clevis pin {side}", pin, None, "spray-axle-pin", "#9A9CA6", make="bought", plain=True)
        add(f"cotter-{q}", f"Cotter pin {side}", cot, None, "spray-cotter-pin", "#8A8C96", make="bought", plain=True)
        for k, x in enumerate(saddles):
            w = t.SPRAY_CARRIAGE_STRAP_W
            add(f"saddle-{q}{k}", f"Axle saddle {side}", K.bar([(x - w / 2, a, b) for a, b in t.spray_saddle_profile(y, AXLE_Z, PLATE_Z)], (w, 0, 0)), "stainless", "spray-saddle-clamp", SS)
        f = GY + s * B / 2
        ell = [(0, 0), (leg, 0), (leg, th), (th, th), (th, leg), (0, leg)]
        add(f"cheek-{q}", f"Carriage cheek {side}", K.bar([(x0, f + s * a, PLATE_TOP + b) for a, b in ell], (t.SPRAY_CHEEK_L, 0, 0)), "stainless", "spray-cheek-angle", "#C0C0C8")
    z, cl = FLOOR + t.SPRAY_CHEEK_BOLT_RISE, t.SPRAY_CRUSH_TUBE_L
    for k, x in enumerate(bolts):
        tube = K.cut(K.rod((x, GY - cl / 2, z), (0, 1, 0), t.SPRAY_CRUSH_TUBE_OD / 2, cl), K.rod((x, GY - cl, z), (0, 1, 0), t.SPRAY_CRUSH_TUBE_ID / 2, 2 * cl))
        add(f"crush-{k}", f"Crush tube {side}", tube, "stainless", "spray-crush-tube", "#D8DADF")
    return out


def carriage_joints(end, xend, din):
    J, c, side = [], f"c{end}-", end.upper()
    xc, saddles, bolts, _ = stations(xend, din)
    foot = PLATE_Z - t.SPRAY_CARRIAGE_STRAP_T
    for q, s in SIDES:
        y = GY + s * t.SPRAY_BAR_WHEEL_SP / 2
        for k, x in enumerate(saddles):
            P.bolt_row(J, [(x, y + m * t.SPRAY_CARRIAGE_SADDLE_DY, foot) for m in (-1, 1)], f"{side} saddle bolt", "91287A137", "bolt-m6x20", (0, 0, 1),
                       [f"{c}saddle-{q}{k}", f"{c}wing-{q}"], PLATE_TOP - foot, hole=t.SPRAY_CARRIAGE_HOLE_D, back=("93625A250",))
        P.bolt_row(J, [(x, GY + s * t.SPRAY_CHEEK_WING_Y, PLATE_Z) for x in bolts], f"{side} cheek-to-wing screw", "92125A212", "fp-hanger-screw", (0, 0, 1),
                   [f"{c}wing-{q}", f"{c}cheek-{q}"], PLATE_T + t.SPRAY_CHEEK_T, hole=t.SPRAY_CHEEK_HOLE_D, back=("93625A200",))
    P.bolt_row(J, [(x, GY - t.SPRAY_CHEEK_GRIP / 2, FLOOR + t.SPRAY_CHEEK_BOLT_RISE) for x in bolts], f"{side} cheek through-bolt", "92314A657", "spray-cheek-hardware-m5-55", (0, 1, 0),
               [c + "cheek-n", "beam", c + "cheek-f"], t.SPRAY_CHEEK_GRIP, hole=t.SPRAY_CHEEK_HOLE_D, under=("93475A240",), back=("93475A240", "93625A200"))
    return J


# ── ball joint and arm: everything on the axis U, by distance from the ball center ──
S_ADP = t.SPRAY_ARM_STUD_TIP - t.SPRAY_ARM_STUD_ENGAGE    # adapter's lower face, on the jam nut
S_NUT = S_ADP - t.SPRAY_ARM_JAMNUT_H
S_SH = S_ADP + t.SPRAY_ARM_ADAPTER_BODY_L                 # adapter's shoulder = lower end of the tube
S_PIN = S_SH + t.SPRAY_ARM_PIN_IN
S_TOP = S_SH + t.SPRAY_ARM_TUBE_L                         # upper end of the tube
S_POLE = S_TOP - t.SPRAY_POLE_LAP                         # lower end of the pole, over the tube
BALL = (CX, GY, BALL_Z)
HAND = (CX, t.SPRAY_POLE_HAND_YD, t.SPRAY_POLE_HAND_Z)
REST = math.dist(BALL, HAND) - S_TOP                      # arm tube's upper end → the hand
LEAN = round(math.degrees(math.atan2(U[1], U[2])), 4)     # of the arm as drawn, degrees from upright


def on(s, p=BALL, u=U):
    return P.move(p, u, s)


def adapter(p, u):
    """Turned adapter from its lower face at p: tapped body, spigot, 0.5mm chamfers."""
    c, bd, bl = t.SPRAY_ARM_ADAPTER_CHAMFER, t.SPRAY_ARM_ADAPTER_BODY_D / 2, t.SPRAY_ARM_ADAPTER_BODY_L
    sd, sl = t.SPRAY_ARM_ADAPTER_SPIGOT_D / 2, t.SPRAY_ARM_ADAPTER_SPIGOT_L
    rows = [K.cone(p, u, bd - c, bd, c), K.rod(P.move(p, u, c), u, bd, bl - 2 * c), K.cone(P.move(p, u, bl - c), u, bd, bd - c, c),
            K.rod(P.move(p, u, bl), u, sd, sl - c), K.cone(P.move(p, u, bl + sl - c), u, sd, sd - c, c)]
    return K.cut(K.join(*rows), K.rod(P.move(p, u, -1), u, t.SPRAY_ARM_TAP_DRILL_D / 2, t.SPRAY_ARM_TAP_L + 1), across(P.move(p, u, bl + t.SPRAY_ARM_PIN_IN), t.SPRAY_ARM_PIN_D))


def across(p, d, length=2 * t.SPRAY_POLE_OD):
    """Rod of diameter d along X, its middle at p: the holes of the arm all run this way, clear of the hose behind the arm."""
    return K.rod((p[0] - length / 2, *p[1:]), (1, 0, 0), d / 2, length)


def arm_tube(p, u):
    """Tube from its lower end at p, with the pin's hole and the spring clip's."""
    L = t.SPRAY_ARM_TUBE_L
    return K.cut(sleeve(p, u, t.SPRAY_ARM_TUBE_OD, t.SPRAY_ARM_TUBE_ID, L), across(P.move(p, u, t.SPRAY_ARM_PIN_IN), t.SPRAY_ARM_PIN_D),
                 across(P.move(p, u, L - t.SPRAY_POLE_CLIP_IN), t.SPRAY_POLE_CLIP_HOLE_D))


def pole(p, u, length=t.SPRAY_POLE_L):
    """Pool pole from its lower end at p, over the arm tube."""
    return K.cut(sleeve(p, u, t.SPRAY_POLE_OD, t.SPRAY_POLE_BORE, length), across(P.move(p, u, t.SPRAY_POLE_CLIP_IN), t.SPRAY_POLE_CLIP_HOLE_D))


def spring_clip(p, u, v):
    """V-shaped spring clip inside the arm tube, its two buttons at p out through the tube and the pole; v = across the arm, not along X."""
    r, w, th, out = t.SPRAY_ARM_TUBE_ID / 2 - 0.4, 8, 0.8, t.SPRAY_POLE_OD / 2 + 2.5
    spot = lambda a, b: (p[0] + b, *P.move(P.move(p, u, a), v, -w / 2)[1:])                       # noqa: E731
    strip = [(-34, -1.5), (8, -r), (8, th - r), (-32, 0), (8, r - th), (8, r), (-34, 1.5)]
    return K.join(K.bar([spot(*q) for q in strip], [w * c for c in v]), *(K.rod((p[0] + s * (r - th), *p[1:]), (s, 0, 0), t.SPRAY_POLE_CLIP_D / 2, out - r + th) for s in (-1, 1)))


def sleeve(p, u, od, bore, length):
    return K.cut(K.rod(p, u, od / 2, length), K.rod(P.move(p, u, -1), u, bore / 2, length + 2))


def joint_body():
    f, ft = t.SPRAY_JOINT_FLANGE, t.SPRAY_JOINT_FLANGE_T
    dome = K.rod((CX, GY, ZT + 1), (0, 0, 1), t.SPRAY_JOINT_DOME_D / 2, t.SPRAY_JOINT_BALL_Z + BALL_D / 2 - 1)
    return K.cut(K.join(K.box(CX - f / 2, GY - f / 2, ZT, f, f, ft), dome), K.ball(BALL, BALL_D / 2), K.cone(BALL, (0, 0, 1), 0, STUD_HOLE / 2 * 1.25, STUD_HOLE / 2 * 1.1))


LIE = 0.7                                                  # drawn gap between the hose and what it lies on, wider than its stripe
ON_ARM = t.SPRAY_ARM_TUBE_OD / 2 + t.SPRAY_FEED_HOSE_OD / 2 + LIE                 # hose center off the arm's axis: behind it, in line with the slit
ON_POLE = t.SPRAY_POLE_OD / 2 + t.SPRAY_FEED_HOSE_OD / 2 + LIE
TIES = (t.SPRAY_FEED_HOSE_TIE_S, S_POLE - 55)                                     # cable ties, on the arm tube
STRAPS = tuple(round(S_TOP + (i + 0.5) * REST / 3) for i in range(3))             # hook-and-loop straps, on the pole


def feed_tee(y=GY + PY + t.SPRAY_FEED_TEE_OFF):
    n, L = t.SPRAY_FEED_BARB_IN, t.SPRAY_FEED_TEE_L
    core, up = L / 2 - n, t.SPRAY_FEED_TEE_BRANCH
    tee = K.join(K.rod((CX - core, y, PZ), (1, 0, 0), t.SPRAY_FEED_TEE_D / 2, 2 * core), K.rod((CX - L / 2, y, PZ), (1, 0, 0), ID / 2, L),
                 barb((CX, y, PZ + up - n), (0, 0, 1), n), K.rod((CX, y, PZ), (0, 0, 1), t.SPRAY_FEED_HOSE_ID / 2, up))
    return K.cut(tee, K.rod((CX - L, y, PZ), (1, 0, 0), TEE_BORE / 2, 2 * L), K.rod((CX, y, PZ), (0, 0, 1), FEED_BORE / 2, L))


def feed_path(lean=LEAN):
    """The hose from the tee to its end short of the hand, as runs of (point, direction), and its least bend radius."""
    a, ball = math.radians(lean), BALL
    u, v = (0.0, math.sin(a), math.cos(a)), (0.0, math.cos(a), -math.sin(a))
    start = (PY + t.SPRAY_FEED_TEE_OFF, round(PZ + t.SPRAY_FEED_TEE_BRANCH - BALL_Z, 2))
    pts, r = spray_hose.curve(start, t.SPRAY_FEED_HOSE_TIE_S, ON_ARM, t.SPRAY_FEED_HOSE_LOOP_L, lean)
    foot = [((CX, GY + start[0], PZ + t.SPRAY_FEED_TEE_BRANCH - t.SPRAY_FEED_BARB_IN), (0.0, 0.0, 1.0))]
    loop = [((CX, ball[1] + y, ball[2] + z), (0.0, math.sin(q), math.cos(q))) for (y, z), q in pts[::2]]
    beside = lambda s, off: (P.move(P.move(ball, u, s), v, off), u)                   # noqa: E731
    loop[0], loop[-1] = (loop[0][0], foot[0][1]), beside(t.SPRAY_FEED_HOSE_TIE_S, ON_ARM)
    foot.append(((*foot[0][0][:2], loop[0][0][2]), foot[0][1]))
    loop[0] = foot[1]
    q = [beside(S_POLE - 45, ON_ARM), beside(S_POLE - 2, ON_POLE), beside(S_TOP + REST - t.SPRAY_HOSE_SHORT, ON_POLE)]
    return [foot, loop, [loop[-1], q[0]], q[:2], q[1:]], r


def feed_line(lean=LEAN):
    """The hose's center line as close points, (point, direction): the free loop at every point worked out, then its straights."""
    ball, (foot, _, *rest) = BALL, feed_path(lean)[0]
    pts, _ = spray_hose.curve((PY + t.SPRAY_FEED_TEE_OFF, round(PZ + t.SPRAY_FEED_TEE_BRANCH - BALL_Z, 2)), t.SPRAY_FEED_HOSE_TIE_S, ON_ARM, t.SPRAY_FEED_HOSE_LOOP_L, lean)
    return foot[:1] + [((CX, ball[1] + y, ball[2] + z), (0.0, math.sin(q), math.cos(q))) for (y, z), q in pts] + [run[-1] for run in rest]


def feed(lean=LEAN):
    """The center tee, spliced into the manifold with its branch up, and the hose from there to the arm and up behind it and the pole."""
    path, _ = feed_path(lean)
    tee, blue = feed_tee(), t.C_PIPE_FRESH
    out = [Part("feed-tee", "Center feed barbed tee 3/4 × 3/4 × 1/2in", tee, None, "spray-brass-barb", FITTING, make="bought"),
           Part("feed-hose", "Feed hose 1/2in, from BV-06", K.cut(K.cord(path, t.SPRAY_FEED_HOSE_OD / 2), K.cord(path, t.SPRAY_FEED_HOSE_ID / 2), tee), None, "spray-braided-hose", blue, make="bought")]
    r = t.SPRAY_FEED_HOSE_OD / 2
    for k, run in enumerate(K.spans(path, 35, 60, 120)):                     # striped blue and brown: it carries either, after the BV-05 selector
        out.append(Part(f"feed-stripe-{k}", "Feed hose, brown stripe", K.cut(K.cord([run], r + 0.5), K.cord([run], r)), None, "spray-braided-hose", t.C_PIPE_RECYCLE, make="bought"))
    return out


def arm_head(ball=BALL, u=U):
    """Ball stud, jam nut, adapter, tube and pin on any axis."""
    out, on = [], lambda s: P.move(ball, u, s)
    add = lambda *a, **k: out.append(Part(*a, **k))
    stud = K.join(K.ball(ball, BALL_D / 2 - 0.05), K.rod(ball, u, t.SPRAY_JOINT_STUD_D / 2, t.SPRAY_ARM_STUD_TIP))
    add("joint-stud", "Ball stud M10", stud, None, "spray-ball-joint", "#D8D0BC", make="bought", plain=True)
    nut = K.cut(K.hexagon(on(S_NUT), u, t.SPRAY_ARM_JAMNUT_AF, t.SPRAY_ARM_JAMNUT_H), K.rod(on(S_NUT - 1), u, t.SPRAY_JOINT_STUD_D / 2, t.SPRAY_ARM_JAMNUT_H + 2))
    add("arm-jamnut", "M10 jam nut", nut, None, "spray-arm-jamnut", "#8A8D95", make="bought", plain=True)
    add("arm-adapter", "Arm adapter, turned", adapter(on(S_ADP), u), "6061", "spray-arm-adapter", "#8E9CB0")
    add("arm-tube", "Arm tube 1in", arm_tube(on(S_SH), u), "6061", "spray-arm-tube", AL)
    add("arm-pin", "Arm spring pin 5 × 24mm", K.cut(across(on(S_PIN), t.SPRAY_ARM_PIN_D, t.SPRAY_ARM_PIN_L), across(on(S_PIN), t.SPRAY_ARM_PIN_D - 2)), None, "spray-arm-pin", "#C9CDD3", make="bought")
    return out


def arm(lean=LEAN):
    a = math.radians(lean)
    u, v = (0.0, math.sin(a), math.cos(a)), (0.0, math.cos(a), -math.sin(a))
    out, spot = arm_head(BALL, u), lambda s: on(s, BALL, u)
    add = lambda *a, **k: out.append(Part(*a, **k))
    add("joint-body", "Ball joint housing igus GFSM-10-AG-ES", joint_body(), None, "spray-ball-joint", JOINT, make="bought")
    add("arm-pole", "Telescoping pool pole", pole(spot(S_POLE), u), None, "spray-pool-pole", AL, make="bought", plain=True)
    add("arm-grip", "Pool pole's own grip", sleeve(spot(S_POLE + t.SPRAY_POLE_L - GRIP_L), u, GRIP_D, t.SPRAY_POLE_OD, GRIP_L), None, "spray-pool-pole", BLACK, make="bought", plain=True)
    add("arm-clip", "Pole spring clip", spring_clip(spot(S_TOP - t.SPRAY_POLE_CLIP_IN), u, v), None, "spray-pole-clip", "#C9CDD3", make="bought", plain=True)
    for n, s in enumerate(TIES, 1):
        add(f"arm-hosetie-{n}", "Hose cable tie", round_both(spot(s), u, v, t.SPRAY_ARM_TUBE_OD, t.SPRAY_MANIFOLD_TIE_W, t.SPRAY_MANIFOLD_TIE_T), None, "spray-zip-ties", TIE, make="bought")
    for n, s in enumerate(STRAPS, 1):
        add(f"arm-strap-{n}", "Hose strap, hook-and-loop", round_both(spot(s), u, v, t.SPRAY_POLE_OD, t.SPRAY_HOSE_STRAP_W, t.SPRAY_HOSE_STRAP_T), None, "spray-hose-straps", TIE, make="bought")
    return out


def round_both(c, u, v, od, w, th):
    """Tie or strap, w wide and th thick, round the arm or pole (its outside od) and the hose behind it, at the point c of the arm's axis."""
    r1, r2 = od / 2, t.SPRAY_FEED_HOSE_OD / 2
    d = r1 + r2 + LIE
    a = math.acos((r1 - r2) / d)                                              # tangent points of the two circles

    def band(e, s0, wide):
        arc = lambda y, r, a0, a1: [(y + r * math.cos(a0 + (a1 - a0) * i / 12), r * math.sin(a0 + (a1 - a0) * i / 12)) for i in range(13)]       # noqa: E731
        ring = arc(0, r1 + e, a, 2 * math.pi - a) + arc(d, r2 + e, -a, a)
        return K.bar([(c[0] + x, *P.move(P.move(c, u, s0 - wide / 2), v, y)[1:]) for y, x in ring], [q * wide for q in u])
    return K.cut(band(th + 0.3, 0, w), band(0.3, 0, w + 2))


def bar():
    """Every part of the spray bar, undrilled."""
    out = []
    add = lambda *a, **k: out.append(Part(*a, **k))
    add("beam", "Spray beam 1½ × 1½ × 0.062in 304", P.tube(t.SPRAY_BEAM_TUBE_X_L, GY - B / 2, ZB, t.SPRAY_BEAM_TUBE_L, B, t.SPRAY_BAR_BEAM_H, WALL, "x"), "stainless", "spray-al-shs", "#B8BCC4")
    pipe, water = manifold()
    add("manifold", "Side manifold 3/4in LDPE", pipe, None, "spray-ldpe-pipe", BLACK)
    add("water", "Water in the manifold", water, None, "", t.C_PIPE_FRESH, make="context", alpha=0.55)
    f, w = t.SPRAY_MANIFOLD_FOLD_L, t.SPRAY_MANIFOLD_CLIP_T
    for q, x in (("l", t.SPRAY_MANIFOLD_X_L + f), ("r", t.SPRAY_MANIFOLD_X_R - f - w)):
        add(f"clamp-{q}", "Figure-8 end clamp", figure8(x), None, "spray-retainer-clips", FITTING, make="bought")
    shape = jet(JETS[0])
    for k, x in enumerate(JETS):
        add(f"jet-{k + 1:02d}", "Half-circle jet", K.shift(shape, (x - JETS[0], bow(x), 0)), None, "spray-nozzles", NOZZLE, make="bought")
    xs = t.spray_manifold_tie_xs()
    shape = tie(xs[1])
    for k, x in enumerate(xs):
        add(f"tie-{k + 1:02d}", "Manifold cable tie", K.shift(shape, (x - xs[1], 0, 0)) if 0 < k < len(xs) - 1 else tie(x), None, "spray-manifold-ties", TIE, make="bought")
    for e in ENDS:
        out += carriage(*e)
    return out + arm() + feed()


def joints():
    J, q = [], t.SPRAY_JOINT_HOLE_PITCH / 2
    for e in ENDS:
        J += carriage_joints(*e)
    P.bolt_row(J, [(CX + a, GY + b, ZT + t.SPRAY_JOINT_FLANGE_T) for a in (-q, q) for b in (-q, q)], "Ball-joint screw", "90415A129", "spray-self-tap", (0, 0, -1),
               ["joint-body"], t.SPRAY_JOINT_FLANGE_T, "beam", WALL, hole=t.SPRAY_JOINT_HOLE_D, wall=WALL)
    return J


def screw_solid(at):
    """The self-drilling screw with its rounded Phillips head and drill point."""
    x, y, z = at
    hd, hh = t.SPRAY_JOINT_SCREW_HEAD_D, t.SPRAY_JOINT_SCREW_HEAD_H
    R = (hd * hd / 4 + hh * hh) / (2 * hh)
    cap = [(0, 0), (hd / 2, 0)] + [(math.sqrt(R * R - (q + R - hh) ** 2), q) for q in (hh * k / 6 for k in range(1, 6))] + [(0, hh)]
    head = K.shift(K.turned(cap), at)
    head = K.cut(head, K.box(x - hd * 0.28, y - hd * 0.06, z + hh - 1.2, hd * 0.56, hd * 0.12, 3), K.box(x - hd * 0.06, y - hd * 0.28, z + hh - 1.2, hd * 0.12, hd * 0.56, 3))
    return K.join(head, P.turned_along(at, (0, 0, -1), P.shank("90415A129")))


def build():
    parts, js = P.build(bar(), joints())
    for j in js:
        if j.spec == "90415A129":
            j.solid = screw_solid(j.at)
    return parts, js


def at(parts, js, yd=GY, floor=FLOOR):
    """The bar rolled to another Yd, its wheels on a floor of another height."""
    d = (0, yd - GY, floor - FLOOR)
    for p in parts:
        p.solid, p.blank = K.shift(p.solid, d), None
    for j in js:
        j.solid, j.at = K.shift(j.solid, d), tuple(a + b for a, b in zip(j.at, d))
    return parts, js


def on_slope(parts, js, about, to=None, stay="?"):
    """The bar tipped with the tray's fall about a point, so its near and far wheels both stand on the floor; `to` is where that point lands."""
    a = math.atan(t.PROC_TRAY_SLOPE)
    m, to = ((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))), to or about
    spot = lambda q: tuple(to[i] + sum(m[i][k] * (q[k] - about[k]) for k in range(3)) for i in range(3))              # noqa: E731
    for p in parts:
        if not p.key.startswith(stay):
            p.solid, p.blank = K.place(p.solid, m, about, to), None
    for j in js:
        j.solid, j.at = K.place(j.solid, m, about, to), spot(j.at)
    return parts, js


def parked():
    """The bar where it stands in the tray, all four wheels on the sloped floor; the arm on its ball and the hose stay as they meet the hose from the wall."""
    parts, js = on_slope(*build(), (CX, GY, FLOOR), (CX, GY, t.tray_floor_z(CX, GY)), ("arm-", "joint-stud", "feed-hose", "feed-stripe"))
    by = {p.key: p for p in parts}
    by["feed-hose"].solid = K.cut(by["feed-hose"].solid, by["feed-tee"].solid)                # its end sits on the tipped barb
    return parts, js


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"Spray Beam |Side Poly Manifold|Water in Manifold|Manifold (Fold-Back|Figure-8|Tie)|Nozzle (Tail|Body)|Carriage Wing [LR]|Wheel [LR]$|Axle (Pin 10mm|Pin head|Saddle)|Cheek |Crush Tube|"
               r"Pole Mount Flange|Flange S|Ball-Joint (Housing|Stud)|Arm (M10|Adapter|Tube|Clamp)|Telescoping Pole|Pole Handle|Feed Hose|Center Feed|Zip Tie",
        "anchor": ("Spray Beam ", "beam"),
        "like": {"cl-": "Carriage Wing L", "L ": "Carriage Wing L", "cr-": "Carriage Wing R", "R ": "Carriage Wing R", "joint-": "Pole Mount Flange", "Ball-joint": "Pole Mount Flange",
                 "arm-": "Arm Tube", "feed-tee": "Center Feed Barbed Tee", "feed-": "Feed Hose", "manifold": "Side Poly", "water": "Water in Manifold",
                 "clamp-": "Manifold Figure-8", "jet-": "Nozzle Body Collar", "tie-": "Manifold Tie"}}
