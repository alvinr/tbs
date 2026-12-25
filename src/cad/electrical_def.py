# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_def.py — the electrical panel's made parts, defined once: the plywood column (backboard, side lips, fascia, MPPT
cross-member, battery shelf), the IP65 enclosure with its back plate, the interior E-stop's plate and their screws; and the
external power panel (recessed pan, flange, cover hood, valley closures). Fuse block, switches, batteries, inverter, lights,
cables and clips are the 3D model's own, borrowed as they stand.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. panel() and pan() build one
assembly each; build() is the panel, which the 3D view swaps in here, and electrical_pan_def swaps in the pan.
"""
import re

import borrow                                               # first: it records what the model builders below draw
import generate_electrical_model as em
import kernel as K
import part as P
import shelf_def as SH
import tbs_constants as t
from part import CATALOG, PLY, RHO, ST, Joint, Part         # noqa: F401  (the viewer reads RHO here)

T18 = 18                                                     # every ply board of the panel
REBATE = 9                                                   # how far the fascia and the cross-member seat into each side lip
X0, X1, Z0 = em.EP_PLY_X0, em.EP_PLY_X1, em.EP_PLY_Z0
Z1 = Z0 + em.EP_LIP_H
FACE = t.EP_CTRL_FACE_YD                                     # front of the fascia and the cross-member
XL, XR = X0 + T18 - REBATE, X1 - T18 + REBATE
FAS_Z0, FAS_H = em.EP_FASCIA_Z0, em.EP_FASCIA_H
XM_Z0, XM_H = t.EP_H_HI - em.EP_MPPT_XM_H, em.EP_MPPT_XM_H
ENC_X, ENC_T = t.EP_X + t.IP65_ENCL_X, 1.2                   # enclosure sheet: the listing gives no thickness
ESTOP = (t.EP_X + t.EP_ESTOP_DX, t.EP_ESTOP_Z)
ESTOP_SCREW_IN, ESTOP_SCREW_HOLE = 5, 4                      # E-stop plate screws from its edges · their holes
PLATE_HOLE = 5.5                                             # busbar screw holes in the enclosure's back plate
STEEL, STAINLESS = "#B9BEC6", "#D5DADF"

# the external power panel
PX, PZ, PW, PH = t.PWR_PANEL_X, t.PWR_PANEL_Z, t.PWR_PANEL_W, t.PWR_PANEL_H
FT, WT, HT, FL = t.PWR_PANEL_D, t.PWR_PANEL_SHROUD_T, t.PWR_PANEL_COVER_T, t.PWR_PANEL_FLANGE
FACE_Y, SKIN, HOOD_D = t.PWR_PANEL_FACE_Y, -t.WALL_T, t.PWR_PANEL_COVER_D
IN_Y = FACE_Y + FT                                           # the face plate's inner surface
MC4_HOLE, DUPLEX = 17, (46, 84)                              # MC4 bulkhead hole · 1-gang duplex cut-out, width × height
STUD_IN, STUD_D = t.PWR_HOOD_ROD_IN, t.PWR_HOOD_ROD_HOLE     # hood rods from the plate's edges · their hole
CLOSURE = t.PWR_PANEL_CLOSURE_T
CUT = (PX - WT, PX + PW + WT, PZ - WT, PZ + PH + WT)         # the opening in the wall: the pan's outside
RIM = (CUT[0] - FL, CUT[1] + FL, CUT[2] - FL, CUT[3] + FL)   # the flange's outside

CATALOG.setdefault("92005A326", dict(kind="pan", d=5, L=t.BUSBAR_SCREW_L, head_d=t.M5_PAN_HEAD_D, head_h=t.M5_PAN_HEAD_H))
S6 = "91070A252"


def adder(out):
    def add(key, name, solid, reg, color=PLY, mat="plywood", alpha=0.35, **k):        # see-through boards: the gear behind them shows in 3D
        out.append(Part(key, name, solid, mat, reg, color, alpha=alpha, **k))
    return add


def yholes(y0, y1, holes):
    return [K.rod((x, y0 - 1, z), (0, 1, 0), r, y1 - y0 + 2) for x, z, r in holes]


def panel():
    out, J = [], []
    add = adder(out)
    ply = "ep-backing-panel"
    cant = em.ep_cantilever_plates()
    fascia = K.box(XL, FACE - T18, FAS_Z0, XR - XL, T18, FAS_H)
    cross = K.box(XL, FACE - T18, XM_Z0, XR - XL, T18, XM_H)
    add("back", "EP plywood backing panel (18mm)", K.cut(K.box(X0, -T18, Z0, X1 - X0, T18, Z1 - Z0),
        *(K.box(a, -T18 - 1, Z0 - 1, b - a, T18 + 2, h - Z0 + 1) for a, b, _, h in em.ep_backing_notches())), ply)
    for key, name, x, depth in (("lip-l", "Plywood side lip (left, 18mm, shelf splash wall)", X0, em.EP_SPLASH_D), ("lip-r", "Plywood side lip (right, 18mm)", X1 - T18, em.EP_LIP_D)):
        over = [K.box(x - 1, -1, Z0 - 1, T18 + 2, tk + 3, h + 2 - Z0 + 1) for a, b, tk, h in cant if a < x + T18 and b > x]
        if key == "lip-r":
            half, d = em.EP_LIP_VALVE_NOTCH_HALF, em.EP_LIP_VALVE_NOTCH_D
            over.append(K.box(x - 1, depth - d, t.BV05_Z - half, T18 + 2, d + 1, 2 * half))
        add(key, name, K.cut(K.box(x, 0, Z0, T18, depth, Z1 - Z0), fascia, cross, *over), ply)
    cx, cz = ESTOP
    add("fascia", "EP access panel (18mm ply, rebated to EP sides)", K.cut(fascia, *yholes(FACE - T18, FACE, em.EP_FASCIA_HOLES),
        K.box(cx - t.ESTOP_WINDOW_W / 2, FACE - T18 - 1, cz - t.ESTOP_WINDOW_H / 2, t.ESTOP_WINDOW_W, T18 + 2, t.ESTOP_WINDOW_H)), ply)
    add("cross", "MPPT cross-member (18mm ply, spans EP sides, rebated)", K.cut(cross, *yholes(FACE - T18, FACE, em.MPPT_XM_HOLES)), ply)
    add("shelf", "Battery shelf (18mm ply, carries pack 2)", K.box(t.BA_X, 0, t.BA_STACK_Z2 - t.BA_SHELF_T, t.BA_PACK_W, t.BA_D, t.BA_SHELF_T), ply, alpha=1.0)

    w, h, d, y = t.IP65_ENCL_W, t.IP65_ENCL_H, t.IP65_ENCL_D, t.IP65_ENCL_YD
    whole = K.box(ENC_X, y, t.IP65_ENCL_Z0, w, d, h)
    room = K.box(ENC_X + ENC_T, y + ENC_T, t.IP65_ENCL_Z0 + ENC_T, w - 2 * ENC_T, d, h - 2 * ENC_T)
    door = K.box(ENC_X, y + d - ENC_T, t.IP65_ENCL_Z0, w, ENC_T, h)
    add("box", "IP65 enclosure (body)", K.cut(whole, room, door), "ip65-enclosure", STAINLESS, "stainless", make="bought", alpha=0.25)
    add("door", "IP65 enclosure (door)", door, "ip65-enclosure", STAINLESS, "stainless", make="bought", alpha=0.12)
    py, i = t.IP65_PLATE_YD - t.IP65_PLATE_T, t.IP65_PLATE_INSET
    add("plate", "IP65 back plate (removable)", K.box(ENC_X + i, py, t.IP65_ENCL_Z0 + i, w - 2 * i, t.IP65_PLATE_T, h - 2 * i), "ip65-enclosure", STEEL, "steel", make="bought", alpha=0.5)
    for tag, dz in (("+", t.BUSBAR_POS_DZ), ("−", t.BUSBAR_NEG_DZ)):
        for x in (em.BUS_X0 + t.BUSBAR_HOLE_INSET, em.BUS_X0 + t.BUSBAR_L - t.BUSBAR_HOLE_INSET):
            J.append(Joint(f"Busbar ({tag}) screw", "92005A326", "busbar-screw-m5x16", (x, t.IP65_PLATE_YD + t.BUSBAR_FLANGE_T, t.EP_H_LO + dz + t.BUSBAR_H / 2), (0, -1, 0),
                           ["plate"], t.BUSBAR_FLANGE_T + t.IP65_PLATE_T, back=("93475A240", "93625A200"), hole=PLATE_HOLE))

    pw, ph, pt = t.ESTOP_PLATE_W, t.ESTOP_PLATE_H, t.ESTOP_PLATE_T
    add("estop", "Interior E-stop mounting plate (3mm steel)", K.cut(K.box(cx - pw / 2, FACE, cz - ph / 2, pw, pt, ph), *yholes(FACE, FACE + pt, [(cx, cz, t.ESTOP_HOLE_D / 2)])),
        "power-panel-box", STEEL, "steel", alpha=1.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            J.append(Joint("E-stop plate screw", S6, "panel-apron-latch-screws", (cx + sx * (pw / 2 - ESTOP_SCREW_IN), FACE + pt, cz + sz * (ph / 2 - ESTOP_SCREW_IN)), (0, -1, 0),
                           ["estop"], pt, "fascia", CATALOG[S6]["L"] - pt, hole=ESTOP_SCREW_HOLE))

    zs = em.RM_TOP + t.RELAY_TAB_L - t.RELAY_TAB_HOLE_IN
    for c, dx in zip(("F", "D"), t.RELAY_CX):
        x = em.RM_X0 + dx
        for k in range(t.RELAY_PACKER_N):
            at = (x, FACE + k * t.M5_WASHER_T, zs)
            add(f"packer-{c}{k + 1}", f"Relay {c} tab packer (M5 washer)", K.cut(K.rod(at, (0, 1, 0), t.M5_WASHER_OD / 2, t.M5_WASHER_T), K.rod(at, (0, 1, 0), 2.65, t.M5_WASHER_T)),
                "spray-cheek-hardware-m5-washer", STEEL, "stainless", make="bought", alpha=1.0)
        stack = t.RELAY_PACKER_N * t.M5_WASHER_T + t.RELAY_TAB_T
        J.append(Joint("Relay tab screw", S6, "panel-apron-latch-screws", (x, FACE + stack, zs), (0, -1, 0), [], stack, "cross", t.RELAY_SCREW_BITE, under=("93475A240",)))
    return P.build(out, J)


def openings():
    """Everything cut in the face plate, from its lower-left corner: → (round (x, y, diameter), square (left, bottom, w, h))."""
    ix, iy, iw, ih = t.PP_INLET
    dx, dy = t.PP_DUPLEX[:2]
    return ([(x, y, MC4_HOLE) for x in t.PP_MC4_XS for y in t.PP_MC4_ZS] + [(*t.PP_ESTOP_XY, t.ESTOP_HOLE_D)]
            + [(x, y, STUD_D) for x in (STUD_IN, PW - STUD_IN) for y in (STUD_IN, PH - STUD_IN)],
            [(ix, iy, iw, ih), (dx - DUPLEX[0] / 2, dy - DUPLEX[1] / 2, *DUPLEX)])


def closures(crest=t.CONTAINER_FLAT_X):
    """The steel pieces that close the corrugation's valleys behind the flange's top and bottom runs, cut to the wall's profile."""
    x0, x1 = RIM[:2]
    a, w, v, pitch, deep = t.CONTAINER_CORR_CREST / 2, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY, t.CONTAINER_CORR_PITCH, t.CONTAINER_CORRUGATION_DEPTH
    skin = -deep
    out = []
    for k in range(int((x0 - crest) // pitch) - 1, int((x1 - crest) // pitch) + 2):
        c = crest + k * pitch                                # center of an inner flat: seen from outside, a valley
        inner = -t.CONTAINER_WALL_SHEET_T
        shape = [(c - a - w, skin), (c + a + w, skin), (c + a, inner), (c - a, inner)]
        for name, z in (("bottom", RIM[2]), ("top", RIM[3] - CLOSURE)):
            if c + a + w > x0 and c - a - w < x1:
                blank = K.prism(shape, z, CLOSURE)
                out.append((f"closure-{name}-{k}", K.cut(blank, K.box(x0 - pitch, -100, z - 1, pitch, 200, CLOSURE + 2), K.box(x1, -100, z - 1, pitch, 200, CLOSURE + 2))))
    return out


def pan(on_wall=True):
    """The recessed pan, its flange and hood; on_wall adds the closures and the corrugated wall they are welded to."""
    out = []

    def add(key, name, solid, reg="power-panel-box", color=STEEL, mat="steel", **k):
        out.append(Part(key, name, solid, mat, reg, color, **k))
    rounds, squares = openings()
    add("face", "EP box front face (3mm steel)", K.cut(K.box(PX, FACE_Y, PZ, PW, FT, PH), *yholes(FACE_Y, IN_Y, [(PX + x, PZ + y, d / 2) for x, y, d in rounds]),
        *(K.box(PX + x, FACE_Y - 1, PZ + y, w, FT + 2, h) for x, y, w, h in squares)))
    deep = t.PWR_PANEL_BOX_D
    for key, x in (("left", PX - WT), ("right", PX + PW)):
        add(f"wall-{key}", f"EP pan wall ({key})", K.box(x, SKIN, PZ - WT, WT, deep, PH + 2 * WT))
    for key, z in (("bottom", PZ - WT), ("top", PZ + PH)):
        add(f"wall-{key}", f"EP pan wall ({key})", K.box(PX, SKIN, z, PW, deep, WT))
    add("flange", "EP pan flange", K.cut(K.box(RIM[0], SKIN - FT, RIM[2], RIM[1] - RIM[0], FT, RIM[3] - RIM[2]), K.box(CUT[0], SKIN - FT - 1, CUT[2], CUT[1] - CUT[0], FT + 2, CUT[3] - CUT[2])))
    back = IN_Y + HOOD_D
    studs = [(PX + x, PZ + y) for x, y, d in rounds if d == STUD_D]
    add("hood-back", "Power-panel cover hood (back)", K.cut(K.box(PX, back - HT, PZ, PW, HT, PH), *yholes(back - HT, back, [(x, z, STUD_D / 2) for x, z in studs])))
    add("hood-top", "Power-panel cover hood (top)", K.box(PX, IN_Y, PZ + PH - HT, PW, HOOD_D - HT, HT))
    add("hood-left", "Power-panel cover hood (left)", K.box(PX, IN_Y, PZ, HT, HOOD_D - HT, PH - HT))
    slots = [(em.MC4_PLUS_Y, em.MC4_FEED_Z, em.CCT_WIRE_R + 2), (em.MC4_MINUS_Y, em.MC4_FEED_Z, em.CCT_WIRE_R + 2), (IN_Y + 34, em._ESTOP_LINK_Z, 8)]
    add("hood-right", "Power-panel cover hood (right)", K.cut(K.box(PX + PW - HT, IN_Y, PZ, HT, HOOD_D - HT, PH - HT), *(K.rod((PX + PW - HT - 1, y, z), (1, 0, 0), r, HT + 2) for y, z, r in slots)))
    for k, (x, z) in enumerate(studs, 1):
        at = lambda y: (x, y, z)
        r, wt, nh, cap = t.PWR_HOOD_ROD_D / 2, t.PWR_HOOD_WASHER_T, t.PWR_HOOD_NUT_H, FACE_Y - t.PWR_HOOD_SEAL_T - t.PWR_HOOD_CAP_H
        add(f"stud-{k}", "Hood rod M6", K.rod(at(t.PWR_HOOD_ROD_Y0), (0, 1, 0), r, t.PWR_HOOD_ROD_L), "hood-rod-m6", ST, "stainless")
        add(f"stud-{k}-cap", "Hood rod cap nut M6", K.cut(K.hexagon(at(cap), (0, 1, 0), t.PWR_HOOD_CAP_AF, t.PWR_HOOD_CAP_H), K.rod(at(t.PWR_HOOD_ROD_Y0), (0, 1, 0), r, t.PWR_HOOD_CAP_IN)), "hood-cap-nut-m6", ST, "stainless", make="bought")
        add(f"stud-{k}-seal", "Hood rod sealing washer M6", K.cut(K.rod(at(FACE_Y - t.PWR_HOOD_SEAL_T), (0, 1, 0), t.PWR_HOOD_SEAL_OD / 2, t.PWR_HOOD_SEAL_T), K.rod(at(FACE_Y - t.PWR_HOOD_SEAL_T), (0, 1, 0), r, t.PWR_HOOD_SEAL_T)), "hood-seal-washer-m6", "#3A3A3A", "stainless", make="bought")
        for tag, y in (("plate", IN_Y), ("hood", back)):
            add(f"stud-{k}-{tag}-washer", f"Hood rod washer M6 ({tag})", K.cut(K.rod(at(y), (0, 1, 0), 6, wt), K.rod(at(y), (0, 1, 0), 3.2, wt)), "washer-m6-flat", ST, "stainless", make="bought")
            add(f"stud-{k}-{tag}-nut", f"Hood rod nut M6 ({tag})", K.cut(K.hexagon(at(y + wt), (0, 1, 0), 10, nh), K.rod(at(y + wt), (0, 1, 0), r, nh)), "nut-m6-nyloc", ST, "stainless", make="bought")
    if on_wall:
        for key, s in closures():
            add(key, "Valley closure (3mm steel)", s, "power-panel-flashing")
        hull = K.cut(SH.pinhole_wall(PX - 260, PX + PW + 260, PZ - 140, PZ + PH + 140), K.box(CUT[0], -100, CUT[2], CUT[1] - CUT[0], 200, CUT[3] - CUT[2]))
        add("hull", "Container wall (corrugated steel)", hull, "", "#9AA0A6", make="context", moves=False)
    return P.build(out, [])


COVERED = (r"EP plywood backing panel|Plywood side lip|MPPT cross-member|EP access panel|Interior E-stop mounting plate|IP65 back plate|IP65 enclosure|Battery shelf|"
           r"Busbar \(.\) (mounting screw|M5)|Relay [DF] (tab (packer|screw)|M5 washer)")
PAN_COVERED = r"EP box front face|EP pan |Power-panel cover hood"


def joined(got):
    return got if isinstance(got, str) else "\n".join(got)


def fitted(*builders):
    """The borrowed parts of these builders, less the ones defined here."""
    got, seen, made = [], {}, re.compile(f"{COVERED}|{PAN_COVERED}")
    for b in builders:
        for p in borrow.parts(joined(b())):
            if made.match(p.name):
                continue
            seen[p.name] = n = seen.get(p.name, 0) + 1
            p.key = p.name + (f" #{n}" if n > 1 else "")
            got.append(p)
    return got


def build():
    return panel()


SWAP = {"old": COVERED, "anchor": ("EP plywood backing panel", "back"),
        "like": {"lip-l": "Plywood side lip (left", "lip-r": "Plywood side lip (right", "fascia": "EP access panel", "cross": "MPPT cross-member", "shelf": "Battery shelf", "box": "IP65 enclosure",
                 "door": "IP65 enclosure", "plate": "IP65 back plate", "estop": "Interior E-stop mounting plate", "packer-F": "Relay F tab packer", "packer-D": "Relay D tab packer",
                 "Busbar": "Busbar (+) mounting screw", "E-stop": "Interior E-stop mounting plate", "Relay": "Relay F tab screw"}}
