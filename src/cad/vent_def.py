# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""vent_def.py — the ventilation, defined once: a fan on its light-safe baffle duct, the Fan-A mount on the corrugated end wall
(bracket, louver box), the Fan-B mount on the hinged panel's ply band, and the cooler's light-trap baffle box on the pinhole wall.

Container coordinates. vent_fan_a_def and vent_fan_b_def are the two fans as the 3D view swaps them in; this module's own build() is
the cooler inlet, or everything with its walls for the sheets.
"""
import math

import ibc_frame_cutlist as cl
import kernel as K
import part as P
import tbs_constants as t
from part import AL, RHO, ST, Joint, Part                                   # noqa: F401  (the viewer reads RHO here)
from route import Route
from shelf_def import pinhole_wall

# sizes that only today's generators hold
SHEET = t.DUCT_SHEET_T                                    # 22 ga galvanized: duct walls and baffles (registry baffle-metal-fan)
LEG_T, OVER = t.FAN_WALL_LEG_T, 30                                       # wall bracket / duct mounting flange thickness · flange past the duct
BAFFLE_W, GAP = 125, t.DUCT_HEIGHT - 125                  # baffle width across the duct · the air gap it leaves
TEK_D, STUD_HOLE = cl.SCREW_CLR, 7                        # #12 drilling-screw and louver-stud clearance holes in the wall bracket and louver box
BEAD = 5                                                  # Sikaflex bead over the stub's gap, each way
FAN_SCREW = [(-81, 0), (81, 0), (81 - 126.8, 133.3 / 2), (81 - 126.8, -133.3 / 2)]   # OD172SAP datasheet: four Ø4.3 holes per face on Ø162
HOODS = [(c, -t.LOUVRE_H / 2 + 40 + k * (t.LOUVRE_H - 80) / 6) for c in (-50, 50) for k in range(7)]

DW, BORE = t.DUCT_HEIGHT, t.FAN_DIAM / 2
FLANGE = DW + 2 * OVER                                    # mouth flange, adapter plate and wall-side leg: one square
CORNER = DW / 2 + OVER / 2                                # their corner fasteners off the fan's center line
A_X, B_X = t.C_LEN, t.PANEL_FAN_PLY_T                     # inside faces of the end wall and of the ply band
GALV, BLACK, DARK, GREY = "#C4C9CE", "#2A2A2A", "#3A3A42", "#8E9296"
RHO.setdefault("galvanized", 7850)
RHO.setdefault("5052", 2680)
P.CATALOG.setdefault("95462A029", dict(kind="nut", d=t.LOUVRE_STUD_D, af=t.LOUVRE_NUT_AF, h=t.LOUVRE_NUT_H))


class Stack:
    """Places a fan's parts: `u` runs from the inside face of what the duct stands on into the container; y and z from the fan's
    center line. `ext` is the sign of X toward the outside."""

    def __init__(self, xi, ext, yc, zc, depth):
        self.xi, self.ext, self.yc, self.zc, self.depth = xi, ext, yc, zc, depth
        self.u1 = LEG_T + depth                           # the duct's mouth, where the adapter plate butts
        self.u2 = self.u1 + t.FAN_ADAPTER_T               # the fan's seat
        self.u3 = self.u2 + t.FAN_BODY_D

    def x(self, u):
        return self.xi - self.ext * u

    def at(self, u, y, z):
        return self.x(u), self.yc + y, self.zc + z

    def d(self, into):
        """Unit vector: +1 into the container, -1 toward the outside."""
        return (-self.ext * into, 0, 0)

    def box(self, u0, u1, y0, y1, z0, z1):
        return K.box(min(self.x(u0), self.x(u1)), self.yc + y0, self.zc + z0, abs(u1 - u0), y1 - y0, z1 - z0)

    def square(self, u0, u1, half):
        return self.box(u0, u1, -half, half, -half, half)

    def rod(self, u0, u1, y, z, r):
        return K.rod(self.at(u0, y, z), self.d(1 if u1 > u0 else -1), r, abs(u1 - u0))


U0 = LEG_T                                                # duct starts on the leg's inside face


def _fan(s):
    """Orion OD172SAP from its datasheet: a Ø172 frame flattened to 150, venturi, hub with five blades, three struts."""
    r, h, f = t.FAN_FRAME_W / 2, t.FAN_FRAME_H / 2, t.FAN_FLANGE_T
    disk = lambda u0, u1, q: K.cut(s.rod(u0, u1, 0, 0, q), s.box(u0 - 1, u1 + 1, -200, 200, h, 200), s.box(u0 - 1, u1 + 1, -200, 200, -200, -h))
    skin = t.FAN_VENTURI_D / 2
    frame = K.join(disk(s.u2, s.u2 + f, r), disk(s.u3 - f, s.u3, r), disk(s.u2, s.u3, skin + 2.2))
    frame = K.cut(frame, s.rod(s.u2 - 1, s.u3 + 1, 0, 0, skin), *(s.rod(s.u2 - 1, s.u3 + 1, y, z, 4.3 / 2) for y, z in FAN_SCREW))
    hub = t.FAN_VENTURI_D * 0.265
    blades = []
    for k in range(5):
        a = math.radians(72 * k + 20)
        c, q, w = math.cos(a), math.sin(a), 24
        root = [s.at(s.u2 + 14 + e * 22, (hub - 2) * c - (e * w * 2 - w) * q, (hub - 2) * q + (e * w * 2 - w) * c) for e in (0, 1)]
        n = 1.5
        sec = [root[0], root[1], P.move(root[1], s.d(1), n), P.move(root[0], s.d(1), n)]
        L = skin - 5 - hub
        blades.append(K.cut(K.bar(sec, (0, L * c, L * q)), *()))
    bar = lambda a: K.bar([s.at(s.u3 - 7, hub * 0.5 * math.cos(a) - 4 * math.sin(a), hub * 0.5 * math.sin(a) + 4 * math.cos(a)),
                           s.at(s.u3 - 7, hub * 0.5 * math.cos(a) + 4 * math.sin(a), hub * 0.5 * math.sin(a) - 4 * math.cos(a)),
                           s.at(s.u3 - 1, hub * 0.5 * math.cos(a) + 4 * math.sin(a), hub * 0.5 * math.sin(a) - 4 * math.cos(a)),
                           s.at(s.u3 - 1, hub * 0.5 * math.cos(a) - 4 * math.sin(a), hub * 0.5 * math.sin(a) + 4 * math.cos(a))],
                          (0, (skin + 1 - hub * 0.5) * math.cos(a), (skin + 1 - hub * 0.5) * math.sin(a)))
    rotor = K.join(s.rod(s.u2 + 6, s.u3 - 8, 0, 0, hub), *blades)
    frame = K.join(frame, s.rod(s.u3 - 7.5, s.u3 - 1, 0, 0, hub - 1), *(bar(math.radians(q)) for q in (30, 150, 270)))
    return frame, rotor


def _louver(s, seat, stud):
    """McMaster 5708N17 on the face at u = seat: plate with two columns of hoods, six studs, mesh filter behind the opening."""
    w, h, T = t.LOUVRE_W / 2, t.LOUVRE_H / 2, t.LOUVRE_T
    out = seat - T
    plate = s.box(out, seat, -w, w, -h, h)
    slots = [s.box(out - 1, seat + 1, c - 38, c + 38, z - 5, z + 3) for c, z in HOODS]
    r = t.LOUVRE_HOOD
    hoods = []
    for c, z in HOODS:
        prof = [s.at(out, c - 40, z - 8), s.at(out - r, c - 40, z - 8), s.at(out - r + 1.2, c - 40, z - 2), s.at(out, c - 40, z + 6)]
        inner = [s.at(out + 0.5, c - 38.8, z - 9), s.at(out - r + 1.2, c - 38.8, z - 9), s.at(out - r + 2.2, c - 38.8, z - 2.5), s.at(out + 0.5, c - 38.8, z + 4)]
        hoods.append(K.cut(K.bar(prof, (0, 80, 0)), K.bar(inner, (0, 77.6, 0))))
    studs = [s.rod(seat - T / 2, seat + stud, y, z, t.LOUVRE_STUD_D / 2) for y, z in stud_places()]
    body = K.join(K.cut(plate, *slots), *hoods, *studs)
    a, b = t.LOUVRE_CUT_W / 2 - 2, t.LOUVRE_CUT_H / 2 - 2
    return body, s.box(seat, seat + t.LOUVRE_FILTER_D, -a, a, -b, b)


def stud_places():
    return [(a * t.LOUVRE_STUD_PX / 2, b * t.LOUVRE_STUD_PZ / 2) for a in (-1, 1) for b in (-1, 0, 1)]


def corners(y, z=None):
    return [(a * y, b * (z or y)) for a in (-1, 1) for b in (-1, 1)]


def lip(s, notch):
    """The duct's wall end, turned out: one strip a side, the corners cut away; `notch` cuts the top and bottom ones at Fan B's M8 bolts."""
    a, w, h, u = DW / 2, DW / 2 + SHEET + t.DUCT_LIP_W, t.DUCT_LIP_HALF, (U0, U0 + SHEET)
    strips = [s.box(*u, *sorted((q * a, q * w)), -h, h) for q in (-1, 1)] + [s.box(*u, -h, h, *sorted((q * a, q * w))) for q in (-1, 1)]
    if notch:
        n = t.DUCT_LIP_NOTCH
        strips = strips[:2] + [K.cut(p, s.box(U0 - 1, U0 + 9, -n, n, *sorted((q * (a + SHEET), q * 200)))) for p, q in zip(strips[2:], (-1, 1))]
    return strips


def lip_screws():
    r, p = t.DUCT_LIP_SCR_R, t.DUCT_LIP_SCR_P
    return [q for a in (-1, 1) for b in (-1, 1) for q in ((a * r, b * p), (b * p, a * r))]


def fan(tag, s, side, leg):
    """Duct, baffles, adapter plate and fan; the duct's lip screws into the `leg` on the wall. Baffle 1, by the wall, stands against the duct's `side` wall in Yd (±1), baffle 2 opposite."""
    out = []
    add = lambda k, *a, **q: out.append(Part(f"{tag}-{k}", *a, **q))
    a, T = DW / 2, SHEET
    duct = K.cut(K.join(s.square(U0, s.u1, a + T), s.square(s.u1 - T, s.u1, FLANGE / 2), *lip(s, leg == "b-flange")), s.square(U0 - 1, s.u1 + 1, a))
    add("duct", "Baffle duct, walls turned out into the mouth flange and the wall lip", duct, "galvanized", "baffle-metal-fan", GALV, alpha=0.5)
    for n, q in ((1, side), (2, -side)):
        u, y0 = U0 + n * s.depth / 3, -a if q < 0 else a - BAFFLE_W
        add(f"baffle-{n}", f"Baffle plate {n}", s.box(u - T / 2, u + T / 2, y0, y0 + BAFFLE_W, -a, a), "galvanized", "baffle-metal-fan", BLACK)
    add("plate", "Fan adapter plate", K.cut(s.square(s.u1, s.u2, FLANGE / 2), s.rod(s.u1 - 1, s.u2 + 1, 0, 0, BORE)), "6061", "fan-adapter-plate", AL)
    frame, rotor = _fan(s)
    add("fan", "Axial fan OD172SAP, frame", frame, None, "axial-fan-150", "#3C4046", make="bought")
    add("rotor", "Axial fan OD172SAP, hub and blades", rotor, None, "axial-fan-150", "#5C646C", make="bought", plain=True)
    J = []
    P.bolt_row(J, [s.at(s.u2, y, z) for y, z in corners(CORNER)], f"{tag} adapter bolt", "92125A212", "fp-hanger-screw", s.d(-1),
               [f"{tag}-plate", f"{tag}-duct"], t.FAN_ADAPTER_T + SHEET, back=("93625A200",))
    P.bolt_row(J, [s.at(s.u2 + t.FAN_FLANGE_T, y, z) for y, z in FAN_SCREW], f"{tag} fan screw", "92005A218", "fan-screw-m4x8", s.d(-1),
               [], t.FAN_FLANGE_T, f"{tag}-plate", wall=t.FAN_ADAPTER_T)
    P.bolt_row(J, [s.at(U0 + SHEET, y, z) for y, z in lip_screws()], f"{tag} duct screw", "92005A218", "fan-screw-m4x8", s.d(-1),
               [f"{tag}-duct"], SHEET, leg, wall=LEG_T, under=("91166A230",) * t.DUCT_LIP_WASHER_N)
    return out, J


def nuts(tag, s, face):
    """The louver's six nuts, tight on the inside face at u = face."""
    return [Part(f"{tag}-nut-{k}", "Louver stud nut 1/4-20", K.cut(K.hexagon(s.at(face, y, z), s.d(1), t.LOUVRE_NUT_AF, t.LOUVRE_NUT_H),
                                                                  s.rod(face - 1, face + 9, y, z, t.LOUVRE_STUD_D / 2)), "steel", "louvre-stud-nut", DARK, make="bought", plain=True)
            for k, (y, z) in enumerate(stud_places())]


FAN_A = Stack(A_X, 1, t.FAN_A_YD, t.FAN_A_H, t.DUCT_DEPTH)
FAN_B = Stack(B_X, -1, t.FAN_B_YD, t.FAN_B_H, t.FAN_B_DUCT_DEPTH)
BOX_FACE = -(t.END_WALL_T + t.FAN_A_BOX_D)                # u of the louver box's outside face


def fan_a():
    s, tag = FAN_A, "a"
    out, J = fan(tag, s, 1, "a-bracket")
    add = lambda k, *a, **q: out.append(Part(f"{tag}-{k}", *a, **q))
    wall, T, D = t.END_WALL_T, t.FAN_A_BOX_T, t.FAN_A_BOX_D
    leg = K.join(s.square(0, LEG_T, FLANGE / 2), s.rod(LEG_T, -wall, 0, 0, BORE + LEG_T))
    add("bracket", "Wall bracket with its lip through the hole", K.cut(leg, s.rod(LEG_T + 1, -wall - 1, 0, 0, BORE)), "6061", "fan-wall-plate", AL)
    lo, face = -wall, t.FAN_A_BOX_FACE / 2
    box = K.join(s.square(lo, lo - T, t.FAN_A_EXT_FRAME / 2), s.square(lo, lo - D, face))
    cut = s.box(lo - D - 1, lo + 1, -t.LOUVRE_CUT_W / 2, t.LOUVRE_CUT_W / 2, -t.LOUVRE_CUT_H / 2, t.LOUVRE_CUT_H / 2)
    holes = [s.rod(lo - D - 1, lo - D + T + 1, y, z, STUD_HOLE / 2) for y, z in stud_places()]
    add("box", "Louver box frame, 1/8in 5052 hat section", K.cut(box, s.square(lo + 1, lo - D + T, face - T), cut, *holes), "5052", "fan-grille-al-plate", AL)
    louver, mesh = _louver(s, lo - D, t.LOUVRE_STUD_L)
    add("louver", "Louver 5708N17", louver, None, "fan-louvre-grille", GREY, make="bought")
    add("mesh", "Louver mesh filter", mesh, None, "fan-louvre-grille", "#C8CCD0", make="bought", alpha=0.6, plain=True)
    out += nuts(tag, s, lo - D + T)
    P.bolt_row(J, [s.at(LEG_T, y, z) for y, z in corners(CORNER)], "Bracket screw", "90822A580", "ibcf-bc-screws", s.d(-1), ["a-bracket"], LEG_T, "endwall", hole=TEK_D, wall=t.CONTAINER_END_WALL_SHEET_T, tap=t.CONTAINER_END_WALL_SHEET_T)
    P.bolt_row(J, [s.at(lo - T, y, z) for y, z in corners(t.FAN_A_BOX_TEK)], "Louver box screw", "90822A580", "ibcf-bc-screws", s.d(1), ["a-box"], T, hole=TEK_D)
    return out, J


def fan_b():
    s, tag = FAN_B, "b"
    out, J = fan(tag, s, -1, "b-flange")
    add = lambda k, *a, **q: out.append(Part(f"{tag}-{k}", *a, **q))
    ply, T = t.PANEL_FAN_PLY_T, t.FAN_B_ADAPT_T
    add("flange", "Duct mounting flange", K.cut(s.square(0, LEG_T, FLANGE / 2), s.rod(-1, LEG_T + 1, 0, 0, BORE)), "6061", "fan-wall-plate", AL)
    a, b = t.FAN_B_ADAPT_W / 2, t.FAN_B_ADAPT_H / 2
    holes = [s.rod(-ply - T - 1, -ply + 1, y, z, STUD_HOLE / 2) for y, z in stud_places()]
    add("adapter", "Louver adapter plate", K.cut(s.box(-ply - T, -ply, -a, a, -b, b), s.box(-ply - T - 1, -ply + 1, -t.LOUVRE_CUT_W / 2, t.LOUVRE_CUT_W / 2,
        -t.LOUVRE_CUT_H / 2, t.LOUVRE_CUT_H / 2), *holes), "5052", "fan-b-louvre-adapter", AL)
    louver, mesh = _louver(s, -ply - T, t.LOUVRE_STUD_TRIM)
    add("louver", "Louver 5708N17", louver, None, "fan-louvre-grille", GREY, make="bought")
    add("mesh", "Louver mesh filter", mesh, None, "fan-louvre-grille", "#C8CCD0", make="bought", alpha=0.6, plain=True)
    out += nuts(tag, s, -ply)
    P.bolt_row(J, [s.at(LEG_T, 0, z) for z in (-CORNER, CORNER)], "Duct flange bolt", "91280A083", "ll-mullion-bolt-m8", s.d(-1), ["b-flange"], LEG_T, "band",
               nut="98965A106", wall=ply, sink=t.TEENUT_M8_FLANGE_T, under=("91166A270",))
    P.bolt_row(J, [s.at(-ply - T, y, z) for y, z in corners(t.FAN_B_ADAPT_SCR_Y, t.FAN_B_ADAPT_SCR_Z)], "Adapter plate screw", "90190A313", "pclip-screws", s.d(1),
               ["b-adapter"], T, "band", hole=t.SMS14_CLR_D, tap=t.SMS14_L - T)
    return out, J


def band(margin=25):
    """The part of the hinged panel's ply band that carries Fan B, with the opening and nut pockets of hinged-panel Sheet 11."""
    s, ply = FAN_B, t.PANEL_FAN_PLY_T
    a, b = t.FAN_B_ADAPT_W / 2 + margin, t.FAN_B_ADAPT_H / 2 + margin
    solid = K.cut(s.box(-ply, 0, -a, a, -b, b), s.box(-ply - 1, 1, -t.LOUVRE_CUT_W / 2, t.LOUVRE_CUT_W / 2, -t.LOUVRE_CUT_H / 2, t.LOUVRE_CUT_H / 2),
                  *(s.rod(-ply - 1, -ply + t.FAN_B_POCKET_DEPTH, y, z, t.FAN_B_POCKET_D / 2) for y, z in stud_places()))
    return Part("band", "Hinged panel's ply band", solid, "plywood", "panel-fanb-ply", P.PLY, make="context")


def end_wall(half=300):
    """The corrugated end wall around Fan A: an outer crest centered on the hole, so that the bracket's screws meet inner flats.
    Its pitch is taken from the side wall; its depth and sheet are the end wall's own."""
    s, sh, d = FAN_A, t.CONTAINER_END_WALL_SHEET_T, t.END_WALL_T
    a, w, p = t.CONTAINER_CORR_VALLEY / 2, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_PITCH
    face = [(k * p + y, x) for k in (-2, -1, 0, 1, 2) for y, x in ((-a - w, 0), (-a, d - sh), (a, d - sh), (a + w, 0))]
    loop = [(A_X + x, s.yc + y) for y, x in face] + [(A_X + x + sh, s.yc + y) for y, x in reversed(face)]
    body = K.prism(loop, s.zc - half, 2 * half)
    far = 4 * p
    body = K.cut(body, K.box(A_X - 9, s.yc + half, s.zc - half - 1, 99, far, 2 * half + 2), K.box(A_X - 9, s.yc - half - far, s.zc - half - 1, 99, far, 2 * half + 2),
                 s.rod(1, -d - 1, 0, 0, BORE + LEG_T))
    return Part("endwall", "Container end wall", body, "steel", "", "#C9C9C9", make="context")


# ── the cooler inlet ──
BX0, BX1, BZ0, BZ1 = t.EVAP_BOX_X0, t.EVAP_BOX_X1, t.EVAP_BOX_Z0, t.EVAP_BOX_Z1
BW, BH, FL, BT = BX1 - BX0, BZ1 - BZ0, t.EVAP_BOX_FLANGE, t.EVAP_BOX_T
IN_X, IN_Z, STUB_R = t.EVAP_DUCT_X, t.EVAP_DUCT_Z, t.EVAP_STUB_OD / 2
STUB_Y0 = -(t.CONTAINER_CORRUGATION_DEPTH - t.EVAP_STUB_RECESS)
STUB_Y1 = STUB_Y0 + t.EVAP_STUB_L
BOX_X = (BX0 + BX1) / 2


def cooler():
    out = []
    add = lambda *a, **k: out.append(Part(*a, **k))
    y0, yi, d, by, reg = t.EVAP_BOX_YD0, t.EVAP_BOX_YD0 + BT, t.EVAP_BOX_D, t.EVAP_BAFFLE_YD, "baffle-metal-cooler"
    sheet = lambda key, name, x, y, z, w, e, h: add(key, name, K.box(x, y, z, w, e, h), "galvanized", reg, GALV)
    ring = lambda ya, L, r0, r1: K.cut(K.rod((IN_X, ya, IN_Z), (0, 1, 0), r1, L), K.rod((IN_X, ya - 1, IN_Z), (0, 1, 0), r0, L + 2))
    add("c-back", "Cooler baffle box, back plate", K.cut(K.box(BX0, y0, BZ0 - FL, BW, BT, BH + 2 * FL), K.rod((IN_X, 0, IN_Z), (0, 1, 0), t.EVAP_PLATE_HOLE_D / 2, 20)), "galvanized", reg, GALV)
    sheet("c-side-0", "Cooler baffle box, side", BX0, yi, BZ0, BT, d - BT, BH)
    sheet("c-side-1", "Cooler baffle box, side", BX1 - BT, yi, BZ0, BT, d - BT, BH)
    sheet("c-floor", "Cooler baffle box, floor", BX0 + BT, yi, BZ0, BW - 2 * BT, d - 2 * BT, BT)
    sheet("c-front", "Cooler baffle box, front", BX0 + BT, y0 + d - BT, BZ0, BW - 2 * BT, BT, BH)
    sheet("c-lid", "Cooler baffle box, lid over the back channel", BX0 + BT, yi, BZ1 - BT, BW - 2 * BT, by, BT)
    sheet("c-baffle", "Cooler baffle box, baffle", BX0 + BT, y0 + by, BZ0 + t.EVAP_BAFFLE_GAP, BW - 2 * BT, BT, BH - t.EVAP_BAFFLE_GAP - BT)
    add("c-stub", "Cooler inlet stub, 8in galvanized", ring(STUB_Y0, t.EVAP_STUB_L, STUB_R - 1, STUB_R), "galvanized", reg, "#AEB4BA")
    yw = -t.CONTAINER_CORRUGATION_DEPTH
    bead = K.turned([(STUB_R, 0), (t.EVAP_WALL_HOLE_D / 2 + BEAD, 0), (STUB_R, BEAD)])
    add("c-bead", "Sikaflex-1a bead, from outside", K.place(bead, [[1, 0, 0], [0, 0, -1], [0, 1, 0]], (0, 0, 0), (IN_X, yw, IN_Z)), "neoprene", "wall-bolt-sealant", "#5A3020", make="bought", plain=True)
    J = []
    for i, z in enumerate((BZ0 - FL / 2, BZ1 + FL / 2)):
        add(f"c-bar-{i}", "Cooler box wall bar, 5/16 × 1in", K.box(BOX_X - t.EVAP_WALL_BAR_L / 2, 0, z - t.EVAP_WALL_BAR_W / 2, t.EVAP_WALL_BAR_L, t.EVAP_WALL_BAR_T, t.EVAP_WALL_BAR_W), "steel", reg, ST)
        P.bolt_row(J, [(BOX_X + q * t.EVAP_WALL_BOLT_DX, yi, z) for q in (-1, 1)], "Cooler box bolt", "91280A083", "ll-mullion-bolt-m8", (0, -1, 0), ["c-back"], BT,
                   f"c-bar-{i}", wall=t.EVAP_WALL_BAR_T, under=("91166A270",))
    return out, J


def cooler_wall():
    """The pinhole wall behind the box, a recess of the corrugation centered on it, with the inlet's hole."""
    return Part("c-wall", "Container wall", pinhole_wall(BOX_X - 260, BOX_X + 260, BZ0 - 105, BZ1 + 105, holes=[(IN_X, IN_Z, t.EVAP_WALL_HOLE_D / 2)]),
                "steel", "", "#C9C9C9", make="context")


def coupling():
    r = STUB_R - 3
    y0 = STUB_Y1 - t.EVAP_COUPLING_L
    return Part("coupling", "Push-in coupling on the flex duct", K.cut(K.rod((IN_X, y0, IN_Z), (0, 1, 0), r, t.EVAP_COUPLING_L), K.rod((IN_X, y0 - 1, IN_Z), (0, 1, 0), r - 1, t.EVAP_COUPLING_L + 2)),
                None, "duct-coupling-gasket-200", ST, make="context")


def flex_duct():
    """The cooler's flex duct: up the outside of the wall from the cooler, one turn, and into the stub on its coupling."""
    out = -t.WALL_T - 100 - t.EVAP_D / 2
    return Route("flex", "Evap Flex Duct", [(IN_X, out, t.EVAP_H), (IN_X, out, IN_Z), (IN_X, STUB_Y1 - t.EVAP_COUPLING_L, IN_Z)], t.EVAP_DUCT_D, "flex-duct-200", "#8090A0").parts()


def assembly(which, on_wall=True):
    """→ (parts, joints) of "a", "b" or "cooler", drilled; `on_wall` brings what it stands on."""
    parts, J = {"a": fan_a, "b": fan_b, "cooler": cooler}[which]()
    stand = {"a": lambda: [end_wall()], "b": lambda: [band()], "cooler": lambda: [cooler_wall(), coupling()]}[which]()
    P.build(parts + stand, J)
    return parts + (stand if on_wall else []), J


def build():
    return assembly("cooler", on_wall=False)


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"Cooler baffle box|Cooler inlet stub|Cooler box", "anchor": ("Cooler baffle box back plate", "c-back"), "like": {"c-stub": "Cooler inlet stub", "c-bar": "Cooler box wall bar"}}
