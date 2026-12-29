# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_def.py — the electrical panel's made parts, defined once: the plywood column (backboard, side lips, fascia, MPPT
cross-member, battery shelf), the IP65 enclosure with its back plate, the interior E-stop's plate and their screws; and the
external power panel (recessed pan, flange, cover hood, valley closures). Fuse block, switches, batteries, inverter, lights,
cables and clips are electrical_parts.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. panel() and pan() build one
assembly each; build() is the panel, which the 3D view swaps in here, and electrical_pan_def swaps in the pan.
"""
import re

import electrical_at as em
import electrical_hoods as hoods
import kernel as K
import part as P
import shelf_def as SH
import tbs_constants as t
from part import CATALOG, PLY, RHO, ST, Joint, Part         # noqa: F401  (the viewer reads RHO here)

T18 = t.EP_FACE_YD                                           # every ply board of the panel; the backboard sits on the wall's inner flats
REBATE = 9                                                   # how far the cross-member seats into each side lip
X0, X1, Z0 = em.EP_PLY_X0, em.EP_PLY_X1, em.EP_PLY_Z0
Z1 = Z0 + em.EP_LIP_H
FACE = t.EP_CTRL_FACE_YD                                     # front of the fascia and the cross-member
XL, XR = X0 + T18 - REBATE, X1 - T18 + REBATE
FAS_Z0, FAS_H = em.EP_FASCIA_Z0, em.EP_FASCIA_H
FXM_Z0, FXM_H = t.FAN_XM_Z0, t.FAN_XM_H                      # the fans' cross-member
RHO.setdefault("5052", 2680)
RHO.setdefault("VHB", 590)
XM_Z0, XM_H = t.MPPT_XM_Z0, t.MPPT_XM_H
ENC_X, ENC_T = t.EP_X + t.IP65_ENCL_X, em.IP65_SHEET_T
ESTOP = (t.EP_X + t.EP_ESTOP_DX, t.EP_ESTOP_Z)
TOGGLE_HOLE = 12.7                                           # 1/2in, the fans' toggles through their plate
ESTOP_SCREW_IN, ESTOP_SCREW_HOLE = 5, 4                      # E-stop plate screws from its edges · their holes
GLAND_WALL = 1                                               # gland hole, drawn this much inside its body all round: no size is published
PLATE_HOLE = 5.5                                             # busbar screw holes in the enclosure's back plate
STEEL, STAINLESS = "#B9BEC6", "#D5DADF"

# the external power panel
PX, PZ, PW, PH = t.PWR_PANEL_X, t.PWR_PANEL_Z, t.PWR_PANEL_W, t.PWR_PANEL_H
FT, WT, HT, FL = t.PWR_PANEL_D, t.PWR_PANEL_SHROUD_T, t.PWR_PANEL_COVER_T, t.PWR_PANEL_FLANGE
FACE_Y, SKIN, HOOD_D = t.PWR_PANEL_FACE_Y, -t.WALL_T, t.PWR_PANEL_COVER_D
IN_Y = FACE_Y + FT                                           # the face plate's inner surface
MC4_HOLE, DUPLEX = 17, t.PP_DUPLEX[2:]                       # MC4 bulkhead hole · the cooler outlet's opening, width × height
STUD_IN, STUD_D = t.PWR_HOOD_ROD_IN, t.PWR_HOOD_ROD_HOLE     # hood rods from the plate's edges · their hole
CLOSURE = t.PWR_PANEL_CLOSURE_T
CUT = (PX - WT, PX + PW + WT, PZ - WT, PZ + PH + WT)         # the opening in the wall: the pan's outside
RIM = (CUT[0] - FL, CUT[1] + FL, CUT[2] - FL, CUT[3] + FL)   # the flange's outside

CATALOG.setdefault("92005A326", dict(kind="pan", d=5, L=t.BUSBAR_SCREW_L, head_d=t.M5_PAN_HEAD_D, head_h=t.M5_PAN_HEAD_H))
S6, S14, S8, S8S, S8X, M6 = "91070A252", "90190A313", "90031A205", "90031A201", "90031A199", "92005A430"
M5L, S10 = "M5x35", "#10x1in"                                # supplier numbers still to come
CATALOG.setdefault(M5L, dict(kind="pan", d=5, L=t.BUSBAR_SCREW_L_POS, head_d=t.M5_PAN_HEAD_D, head_h=t.M5_PAN_HEAD_H))
CATALOG.setdefault("hood-seal-washer-m6", dict(kind="washer", d=6, od=t.PWR_HOOD_SEAL_OD, id=6.4, t=(t.PWR_HOOD_SEAL_T,) * 2, color="#3A3A3A"))
CATALOG.setdefault(S10, dict(kind="pan", d=t.WS10_D, L=t.WS10_L, head_d=t.WS10_HEAD_D, head_h=t.WS10_HEAD_H))
CATALOG.setdefault(S8S, dict(kind="flat", d=t.WS8_D, L=t.WS8_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))
CATALOG.setdefault(S8, dict(kind="flat", d=t.WS8_D, L=t.SKID_BLOCK_SCREW_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))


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
    fascia = K.box(em.EP_FASCIA_X0, FACE - T18, FAS_Z0, em.EP_FASCIA_W, T18, FAS_H)
    cross = K.box(XL, FACE - T18, XM_Z0, XR - XL, T18, XM_H)
    fans = K.cut(K.box(XL, FACE - T18, FXM_Z0, XR - XL, T18, FXM_H), K.box(XL - 1, FACE - T18 - 1, t.EP_LIP_TOP_L, t.FAN_XM_CUT_X - XL + 1, T18 + 2, FXM_H))
    add("back", "EP plywood backing panel (18mm)", K.cut(K.box(X0, 0, Z0, X1 - X0, T18, Z1 - Z0),
        *(K.box(a, -1, Z0 - 1, b - a, T18 + 2, h - Z0 + 1) for a, b, _, h in em.ep_backing_notches()),
        *(K.box(a, -1, lo, b - a, T18 + 2, hi - lo) for a, b, lo, hi in em.ep_strap_slots()),
        *(K.box(t.BA_STRAP_SLOTS[0][0], -1, z - t.BA_STRAP_SLOT_H / 2, t.BA_STRAP_SLOTS[1][1] - t.BA_STRAP_SLOTS[0][0], t.BA_STRAP_GROOVE + 1, t.BA_STRAP_SLOT_H) for z in t.BA_STRAP_Z),
        *(K.rod((x, T18 - t.CONTACTOR_TIP_RELIEF, z), (0, 1, 0), 4, 2 * t.CONTACTOR_TIP_RELIEF) for x, z in t.CONTACTOR_HOLES)), ply)
    for key, name, x, depth, top in (("lip-l", "Plywood side lip (left, 18mm, shelf splash wall)", X0, em.EP_SPLASH_D, t.EP_LIP_TOP_L), ("lip-r", "Plywood side lip (right, 18mm)", X1 - T18, em.EP_LIP_D, t.EP_LIP_TOP_R)):
        over, board = [], K.box(x, T18, Z0, T18, depth, top - Z0)
        if key == "lip-r":
            half, d = em.EP_LIP_VALVE_NOTCH_HALF, em.EP_LIP_VALVE_NOTCH_D
            over.append(K.box(x - 1, T18 + depth - d, t.BV05_Z - half, T18 + 2, d + 1, 2 * half))
            over.append(K.box(x - 1, FACE - T18, FAS_Z0 - t.EP_FASCIA_CLR, T18 + 2, T18 + 1, FAS_H + 2 * t.EP_FASCIA_CLR))
        else:
            over += [K.box(x - 1, y0, Z1, T18 + 2, y1 - y0, top) for y0, y1 in ((T18 - 1, t.EP_TONGUE_YD), (FACE, T18 + depth + 1))]
            over += [K.box(x + T18 - t.BA_STRAP_GROOVE, T18 - 1, z - t.BA_STRAP_SLOT_H / 2, t.BA_STRAP_GROOVE + 1, depth + 2, t.BA_STRAP_SLOT_H) for z in t.BA_STRAP_Z]
        add(key, name, K.cut(board, cross, fans, *over), ply)
    cx, cz = ESTOP
    sw0, sw1, sz0, sz1 = em.fan_switch_window()
    add("fascia", "EP access panel (18mm ply, between the EP sides)", K.cut(fascia, *yholes(FACE - T18, FACE, em.EP_FASCIA_HOLES),
        K.box(cx - t.ESTOP_WINDOW_W / 2, FACE - T18 - 1, cz - t.ESTOP_WINDOW_H / 2, t.ESTOP_WINDOW_W, T18 + 2, t.ESTOP_WINDOW_H),
        K.box(sw0, FACE - T18 - 1, sz0, sw1 - sw0, T18 + 2, sz1 - sz0)), ply)
    add("cross", "MPPT cross-member (18mm ply, spans EP sides, rebated)", K.cut(cross, *yholes(FACE - T18, FACE, em.MPPT_XM_HOLES)), ply)
    px, pz, pw, ph = t.MPPT_PLATE
    add("mppt-plate", "MPPT aluminum sheet (1/8in)", K.cut(K.box(px, FACE, pz, pw, t.MPPT_PLATE_T, ph), *yholes(FACE, FACE + t.MPPT_PLATE_T, [(x, z, t.SMS14_CLR_D / 2) for x, z in t.MPPT_SCREWS])),
        "fan-b-louver-adapter", "#C8D8E8", "5052", alpha=1.0)
    add("fan-cross", "Fan converter cross-member (18mm ply, spans EP sides, rebated)", fans, ply)
    sx0, sx1, sy0, sy1 = t.BA_SHELF_FUSE_SLOT
    add("shelf", "Battery shelf (18mm ply, carries pack 2)", K.cut(K.box(t.BA_X, T18, t.BA_STACK_Z2 - t.BA_SHELF_T, t.BA_PACK_W, t.BA_D, t.BA_SHELF_T),
        K.box(sx0, sy0, t.BA_STACK_Z2 - t.BA_SHELF_T - 1, sx1 - sx0, sy1 - sy0, t.BA_SHELF_T + 2)), ply, alpha=1.0)
    bx, bz, bw, bh = t.CONTACTOR_BLOCK
    add("block", "Contactor block (18mm ply)", K.box(bx, T18, bz, bw, T18, bh), ply, alpha=1.0)
    for x, z in t.CONTACTOR_BLOCK_SCREWS:
        J.append(Joint("Contactor block screw", S8S, "wood-screw-8x1-25", (x, 0, z), (0, 1, 0), ["back"], T18, "block", t.WS8_L - T18, hole=t.WS8_D + 0.3))
    for x, z in t.CONTACTOR_HOLES:
        J.append(Joint("Contactor screw", M6, "panel-machine-screws", (x, t.CONTACTOR_YD + t.CONTACTOR_FOOT_T, z), (0, -1, 0), [], t.CONTACTOR_FOOT_T, "block",
                       nut="98965A320", under=("93475A250",), sink=t.TEENUT_M6_CBORE_DEPTH, wall=T18))

    w, h, d, y = t.IP65_ENCL_W, t.IP65_ENCL_H, t.IP65_ENCL_D, t.IP65_ENCL_YD
    whole = K.box(ENC_X, y, t.IP65_ENCL_Z0, w, d, h)
    room = K.box(ENC_X + ENC_T, y + ENC_T, t.IP65_ENCL_Z0 + ENC_T, w - 2 * ENC_T, d, h - 2 * ENC_T)
    door = K.box(ENC_X, y + d - ENC_T, t.IP65_ENCL_Z0, w, ENC_T, h)
    drilled = [K.rod((gx, gy, t.IP65_ENCL_Z0 + (-1 if side == "floor" else h - ENC_T - 1)), (0, 0, 1), em.GLAND_SIZE[size][0] - GLAND_WALL, ENC_T + 2) for side, size, gx, gy in em.EP_GLANDS.values()]
    add("box", "IP65 enclosure (body)", K.cut(whole, room, door, *drilled), "ip65-enclosure", STAINLESS, "stainless", make="bought", alpha=0.25)
    add("door", "IP65 enclosure (door)", door, "ip65-enclosure", STAINLESS, "stainless", make="bought", alpha=0.12)
    py, i = t.IP65_PLATE_YD - t.IP65_PLATE_T, t.IP65_PLATE_INSET
    add("plate", "IP65 back plate (removable)", K.box(ENC_X + i, py, t.IP65_ENCL_Z0 + i, w - 2 * i, t.IP65_PLATE_T, h - 2 * i), "ip65-enclosure", STEEL, "steel", make="bought", alpha=0.5)
    n = t.IP65_WASHER_N
    for i, (x, z) in enumerate(t.IP65_SCREWS, 1):
        for k in range(n):
            at = (x, T18 + k * t.IP65_WASHER_T, z)
            add(f"box-washer-{i}{k + 1}", "IP65 box washer behind the corner", K.cut(K.rod(at, (0, 1, 0), t.IP65_WASHER_OD / 2, t.IP65_WASHER_T), K.rod(at, (0, 1, 0), 3.2, t.IP65_WASHER_T)),
                "filter-washer", STEEL, "steel", make="bought", alpha=1.0)
        J.append(Joint("IP65 box screw", M6, "panel-machine-screws", (x, y + ENC_T, z), (0, -1, 0), ["box"], ENC_T + n * t.IP65_WASHER_T, "back",
                       nut="98965A320", under=("91100A150",), sink=t.TEENUT_M6_CBORE_DEPTH, wall=T18))
    for tag, spec, reg, gap in (("+", M5L, "busbar-screw-m5x35", t.BUSBAR_POS_SPACER), ("−", "92005A326", "busbar-screw-m5x16", 0)):
        x = em.BUS_AT[tag.replace("−", "-")][0]
        for q, z in enumerate((em.BUS_Z0 + t.BUSBAR_HOLE_INSET, em.BUS_Z0 + t.BUSBAR_L - t.BUSBAR_HOLE_INSET), 1):
            if gap:
                at = (x, t.IP65_PLATE_YD, z)
                add(f"bus-spacer-{q}", "Busbar (+) spacer 20mm", K.cut(K.rod(at, (0, 1, 0), t.BUSBAR_POS_SPACER_D / 2, gap), K.rod(at, (0, 1, 0), 2.65, gap)), "busbar-spacer-20", STEEL, "steel", make="bought", alpha=1.0)
            J.append(Joint(f"Busbar ({tag}) screw", spec, reg, (x, t.IP65_PLATE_YD + gap + t.BUSBAR_FLANGE_T, z), (0, -1, 0),
                           ["plate"], gap + t.BUSBAR_FLANGE_T + t.IP65_PLATE_T, back=("93475A240", "93625A200"), hole=PLATE_HOLE))
    for x, z, _ in em.EP_FASCIA_HOLES:
        for sx in (-1, 1):
            for sz in (-1, 1):
                J.append(Joint("Switch screw", S10, "switch-screw-10x1", (x + sx * t.M6006_SCREW_P / 2, FACE + t.M6006_FLANGE_T, z + sz * t.M6006_SCREW_P / 2), (0, -1, 0),
                               [], t.M6006_FLANGE_T, "fascia", t.WS10_L - t.M6006_FLANGE_T))

    pw, ph, pt = t.ESTOP_PLATE_W, t.ESTOP_PLATE_H, t.ESTOP_PLATE_T
    add("estop", "Interior E-stop mounting plate (3mm steel)", K.cut(K.box(cx - pw / 2, FACE, cz - ph / 2, pw, pt, ph), *yholes(FACE, FACE + pt, [(cx, cz, t.ESTOP_HOLE_D / 2)])),
        "power-panel-box", STEEL, "steel", alpha=1.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            J.append(Joint("E-stop plate screw", S6, "panel-apron-latch-screws", (cx + sx * (pw / 2 - ESTOP_SCREW_IN), FACE + pt, cz + sz * (ph / 2 - ESTOP_SCREW_IN)), (0, -1, 0),
                           ["estop"], pt, "fascia", CATALOG[S6]["L"] - pt, hole=ESTOP_SCREW_HOLE))

    (fx, fz), fw, fh, ft = t.FAN_SW_AT, t.FAN_SW_PLATE_W, t.FAN_SW_PLATE_H, t.FAN_SW_PLATE_T
    add("fan-plate", "Fan switch plate (3mm steel)", K.cut(K.box(fx - fw / 2, FACE, fz - fh / 2, fw, ft, fh), *yholes(FACE, FACE + ft, [(fx + s * t.FAN_SW_DX, fz, TOGGLE_HOLE / 2) for s in (-1, 1)])),
        "power-panel-box", STEEL, "steel", alpha=1.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            J.append(Joint("Fan switch plate screw", S6, "panel-apron-latch-screws", (fx + sx * (fw / 2 - ESTOP_SCREW_IN), FACE + ft, fz + sz * (fh / 2 - ESTOP_SCREW_IN)), (0, -1, 0),
                           ["fan-plate"], ft, "fascia", CATALOG[S6]["L"] - ft, hole=ESTOP_SCREW_HOLE))

    zs = em.RM_TOP + t.RELAY_TAB_L - t.RELAY_TAB_HOLE_IN
    for c, dx in zip(("F", "D"), t.RELAY_CX):
        x = em.RM_X0 + dx
        for k in range(t.RELAY_PACKER_N):
            at = (x, FACE + k * t.M5_WASHER_T, zs)
            add(f"packer-{c}{k + 1}", f"Relay {c} tab packer (M5 washer)", K.cut(K.rod(at, (0, 1, 0), t.M5_WASHER_OD / 2, t.M5_WASHER_T), K.rod(at, (0, 1, 0), 2.65, t.M5_WASHER_T)),
                "spray-cheek-hardware-m5-washer", STEEL, "stainless", make="bought", alpha=1.0)
        stack = t.RELAY_PACKER_N * t.M5_WASHER_T + t.RELAY_TAB_T
        J.append(Joint("Relay tab screw", S6, "panel-apron-latch-screws", (x, FACE + stack, zs), (0, -1, 0), [], stack, "cross", t.RELAY_SCREW_BITE, under=("93475A240",)))
    for unit, (sheet, tape) in hoods.HOODS.items():
        key = f"hood-{unit}"
        solid = K.join(*(K.box(*b) for b in sheet))
        if unit == "shore charger":
            solid = K.cut(solid, *yholes(FACE - T18 - t.HOOD_T, FACE - T18, [(x, z, t.HOOD_SCREW_PILOT / 2) for x, z in hoods.SCREWS]))
        add(key, f"Light hood ({unit})", solid, "panel-light-hoods", "#26282B", "5052", alpha=1.0)
        for n, b in enumerate(tape, 1):
            add(f"{key}-tape{n}", f"Light hood tape ({unit})", K.box(*b), "light-hood-tape", "#101010", "VHB", make="bought", alpha=1.0)
    for x, z in hoods.SCREWS:
        J.append(Joint("Light screen screw", S10, "switch-screw-10x1", (x, FACE, z), (0, -1, 0), ["fascia"], T18, "hood-shore charger", t.HOOD_T))
    for x, z in t.INV_SCREWS:
        J.append(Joint("Inverter foot screw", S6, "panel-apron-latch-screws", (x, T18 + t.INV_FOOT_T, z), (0, -1, 0), [], t.INV_FOOT_T, "back", t.WS6_L - t.INV_FOOT_T - t.M5_WASHER_T, under=("93475A240",)))
    for x, z in t.MPPT_SCREWS:
        J.append(Joint("MPPT foot screw", S14, "pclip-screws", (x, FACE + t.MPPT_FOOT_T + t.MPPT_PLATE_T, z), (0, -1, 0), [], t.MPPT_FOOT_T + t.MPPT_PLATE_T, "cross", t.MPPT_SCREW_BITE))
    for c in "AB":
        for x, z in em.fan_conv_holes(c):
            J.append(Joint("Converter screw", S6, "panel-apron-latch-screws", (x, FACE + t.FAN_CONV_FOOT_T, z), (0, -1, 0), [], t.FAN_CONV_FOOT_T, "fan-cross", t.WS6_L - t.FAN_CONV_FOOT_T))
    for x, z in em.anl_block_holes():
        J.append(Joint("Fuse block screw #10", S10, "switch-screw-10x1", (x, T18 + t.ANL_BASE_T, z), (0, -1, 0), [], t.ANL_BASE_T, "back", t.WS10_L - t.ANL_BASE_T))
    for x, z in em.fuse4_holes():
        J.append(Joint("Fuse block screw #8", S8X, "wood-screw-8x1", (x, T18 + t.FUSE4_EAR_H, z), (0, -1, 0), [], t.FUSE4_EAR_H, "back", t.WS8_L_SHORT - t.FUSE4_EAR_H))
    fixings(out, J)
    return P.build(out, J)


def angle(at, a, b, run):
    """1×1×3/16in angle, heel at `at`, legs along the unit vectors a and b, extruded by the vector `run`."""
    def leg(p, q):
        far = [c + t.STEEL_ANGLE_LEG * i + t.STEEL_ANGLE_T * j + r for c, i, j, r in zip(at, p, q, run)]
        lo = [min(u, v) for u, v in zip(at, far)]
        return K.box(*lo, *(abs(v - u) for u, v in zip(at, far)))
    return K.join(leg(a, b), leg(b, a))


def fixings(out, J):
    """The wall studs, the lips' back screws, the cross-member's clips, the fascia's screws and the battery shelf's angles; every clip screw goes through the steel into the ply."""
    m, e, back, reg = t.EP_CLIP_SCREW_IN, t.STEEL_ANGLE_T, FACE - T18, "bracket-angle-stock"

    def clip(key, name, solid):
        out.append(Part(key, name, solid, "steel", reg, ST))

    def screw(name, key, into, at, d):
        """`at`: center of the hole on the ply face."""
        J.append(Joint(name, S14, "pclip-screws", tuple(p - e * q for p, q in zip(at, d)), d, [key], e, into, t.EP_CLIP_BITE, hole=t.SMS14_CLR_D))
    for i, (x, z) in enumerate(t.EP_STUDS):
        P.wall_stud(out, f"wall-stud-{i}", "EP backboard", x, z, T18, "back")
    for lip, x, zs in (("lip-l", X0 + T18 / 2, t.EP_LIP_SCREW_Z), ("lip-r", X1 - T18 / 2, t.EP_LIP_SCREW_Z_R)):
        for z in zs:
            J.append(Joint("Lip screw", S8, "wood-screw-8x2", (x, 0, z), (0, 1, 0), ["back"], T18, lip, t.SKID_BLOCK_SCREW_L - T18, hole=t.WS8_D + 0.3))
    for i, (x, d, z) in enumerate(em.ep_clips() + em.fan_xm_clips()):
        key, lip, member = f"clip-{i + 1}", "lip-l" if d > 0 else "lip-r", "cross" if z < FXM_Z0 else "fan-cross"
        clip(key, "Cross-member clip (1×1×3/16in angle)", angle((x, back, z - t.EP_CLIP_L / 2), (d, 0, 0), (0, -1, 0), (0, 0, t.EP_CLIP_L)))
        screw("Clip screw, cross-member", key, member, (x + d * m, back, z), (0, 1, 0))
        for s in (-1, 1):
            screw("Clip screw, lip", key, lip, (x, back - m, z + s * t.EP_CLIP_LIP_DZ), (-d, 0, 0))
    for z in t.EP_FASCIA_SCREW_Z:
        J.append(Joint("Fascia screw, far lip", S8, "wood-screw-8x2", (X1 - T18 / 2, FACE, z), (0, -1, 0), ["fascia"], T18, "lip-r", t.SKID_BLOCK_SCREW_L - T18, hole=t.WS8_D + 0.3))
        J.append(Joint("Fascia screw, splash wall", S8, "wood-screw-8x2", (X0, FACE - T18 / 2, z), (1, 0, 0), ["lip-l"], T18, "fascia", t.SKID_BLOCK_SCREW_L - T18, hole=t.WS8_D + 0.3))
    under, (y0, ly), (x0, lx) = t.BA_STACK_Z2 - t.BA_SHELF_T, t.BA_SHELF_SIDE, t.BA_SHELF_BACK
    clip("shelf-side", "Battery shelf angle, side", angle((t.BA_X, y0, under), (1, 0, 0), (0, 0, -1), (0, ly, 0)))
    clip("shelf-back", "Battery shelf angle, back", angle((x0, T18, under), (0, 1, 0), (0, 0, -1), (lx, 0, 0)))
    side, wall = em.battery_shelf_screws()
    for ys, into, q, d in ((side[0], "shelf", lambda y: (t.BA_X + m, y, under), (0, 0, 1)), (side[1], "lip-l", lambda y: (t.BA_X, y, under - m), (-1, 0, 0))):
        for y in ys:
            screw("Shelf angle screw", "shelf-side", into, q(y), d)
    for xs, into, q, d in ((wall[0], "shelf", lambda x: (x, T18 + m, under), (0, 0, 1)), (wall[1], "back", lambda x: (x, T18, under - m), (0, -1, 0))):
        for x in xs:
            screw("Shelf angle screw", "shelf-back", into, q(x), d)


def openings():
    """Everything cut in the face plate, from its lower-left corner: → (round (x, y, diameter), square (left, bottom, w, h))."""
    (ix, iy), (sl, sw) = t.PP_INLET, t.PP_INLET_SCREWS
    dx, dy = t.PP_DUPLEX[:2]
    return ([(x, y, MC4_HOLE) for x in t.PP_MC4_XS for y in t.PP_MC4_ZS] + [(*t.PP_ESTOP_XY, t.ESTOP_HOLE_D), (ix, iy, t.PP_INLET_HOLE)]
            + [(ix + i * sl / 2, iy + j * sw / 2, t.OUTLET_SCREW_TAP) for i in (-1, 1) for j in (-1, 1)] + [(ix + s * t.AC_BOX_SCREW_PITCH / 2, iy, t.PP_BLANK_HOLE) for s in (-1, 1)]
            + [(x, y, STUD_D) for x in (STUD_IN, PW - STUD_IN) for y in (STUD_IN, PH - STUD_IN)]
            + [(x, y + s * t.PV_BUS_MOUNT / 2, t.PV_BUS_BOLT_HOLE) for x, y in t.PP_PV_BUS for s in (-1, 1)]
            + [(dx + s * t.OUTLET_SCREW_PITCH / 2, dy, t.PP_BLANK_HOLE) for s in (-1, 1)],
            [(dx - DUPLEX[0] / 2, dy - DUPLEX[1] / 2, *DUPLEX)])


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
    out, J = [], []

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
    add("hood-right", "Power-panel cover hood (right)", K.cut(K.box(PX + PW - HT, IN_Y, PZ, HT, HOOD_D - HT, PH - HT), K.rod((PX + PW - HT - 1, em.PV_FEED_YD, em.MC4_FEED_Z), (1, 0, 0), t.PV_HOOD_HOLE / 2, HT + 2)))
    for k, (x, z) in enumerate(studs, 1):
        at = lambda y: (x, y, z)
        r, wt, nh, cap = t.PWR_HOOD_ROD_D / 2, t.PWR_HOOD_WASHER_T, t.PWR_HOOD_NUT_H, FACE_Y - t.PWR_HOOD_SEAL_T - t.PWR_HOOD_CAP_H
        add(f"stud-{k}", "Hood rod M6", K.rod(at(t.PWR_HOOD_ROD_Y0), (0, 1, 0), r, t.PWR_HOOD_ROD_L), "hood-rod-m6", ST, "stainless")
        add(f"stud-{k}-cap", "Hood rod cap nut M6", K.cut(K.hexagon(at(cap), (0, 1, 0), t.PWR_HOOD_CAP_AF, t.PWR_HOOD_CAP_H), K.rod(at(t.PWR_HOOD_ROD_Y0), (0, 1, 0), r, t.PWR_HOOD_CAP_IN)), "hood-cap-nut-m6", ST, "stainless", make="bought")
        add(f"stud-{k}-seal", "Hood rod sealing washer M6", K.cut(K.rod(at(FACE_Y - t.PWR_HOOD_SEAL_T), (0, 1, 0), t.PWR_HOOD_SEAL_OD / 2, t.PWR_HOOD_SEAL_T), K.rod(at(FACE_Y - t.PWR_HOOD_SEAL_T), (0, 1, 0), r, t.PWR_HOOD_SEAL_T)), "hood-seal-washer-m6", "#3A3A3A", "stainless", make="bought")
        for tag, y in (("plate", IN_Y), ("hood", back)):
            add(f"stud-{k}-{tag}-washer", f"Hood rod washer M6 ({tag})", K.cut(K.rod(at(y), (0, 1, 0), 6, wt), K.rod(at(y), (0, 1, 0), 3.2, wt)), "washer-m6-flat", ST, "stainless", make="bought")
            add(f"stud-{k}-{tag}-nut", f"Hood rod nut M6 ({tag})", K.cut(K.hexagon(at(y + wt), (0, 1, 0), 10, nh), K.rod(at(y + wt), (0, 1, 0), r, nh)), "nut-m6-nyloc", ST, "stainless", make="bought")
    for sign, (x, zc) in zip("+-", em.PV_BUS_C):
        for z in (zc - t.PV_BUS_MOUNT / 2, zc + t.PV_BUS_MOUNT / 2):
            J.append(Joint(f"Solar busbar ({sign}) screw", M5L, "busbar-screw-m5x35", (x, FACE_Y, z), (0, 1, 0), ["face"], FT + t.PV_BUS_BASE_H, hole=t.PV_BUS_BOLT_HOLE,
                           under=("hood-seal-washer-m6",), back=("93475A240", "93625A200")))
    if on_wall:
        for key, s in closures():
            add(key, "Valley closure (3mm steel)", s, "power-panel-flashing")
        hull = K.cut(SH.pinhole_wall(PX - 260, PX + PW + 260, PZ - 140, PZ + PH + 140), K.box(CUT[0], -100, CUT[2], CUT[1] - CUT[0], 200, CUT[3] - CUT[2]))
        add("hull", "Container wall (corrugated steel)", hull, "", "#9AA0A6", make="context", moves=False)
    return P.build(out, J)


def blank():
    """The plate that closes the cooler outlet for transport, in place of its cover: hood sheet, a slit-foam frame round its edge and two pads that
    hold the outlet's strap. Drawn where it goes, on the outlet's own two screws, the foam squeezed."""
    out = []
    (w, h), (x, z) = t.PP_DUPLEX_COVER, (em.OUTLET_X, em.OUTLET_Z)
    y1, strip, r = FACE_Y - t.PP_BLANK_GAP, t.PP_BLANK_FOAM_W, t.PP_BLANK_HOLE / 2
    ends = [(x + s * t.OUTLET_SCREW_PITCH / 2, z, r) for s in (-1, 1)]
    out.append(Part("blank", "Cooler outlet travel plate (1.5mm steel)", K.cut(K.box(x - w / 2, y1 - t.PP_BLANK_T, z - h / 2, w, t.PP_BLANK_T, h), *yholes(y1 - t.PP_BLANK_T, y1, ends)), "steel", "power-panel-box", STEEL))
    out.append(Part("blank-foam", "Travel plate foam frame", K.cut(K.box(x - w / 2, y1, z - h / 2, w, t.PP_BLANK_GAP, h), K.box(x - w / 2 + strip, y1 - 1, z - h / 2 + strip, w - 2 * strip, t.PP_BLANK_GAP + 2, h - 2 * strip)),
                    "epdm", "panel-epdm-gasket", "#3A3A3A"))
    return P.build(out, [])


COVERED = (r"Light hood |Light screen screw|Contactor block|Fuse block screw|(Contactor|IP65 box) (screw|tee-nut|washers)|Fascia screw|.*(Switch|Disconnect|switch|disconnect).* screw #10|EP plywood backing panel|Plywood side lip|(MPPT|Fan converter) cross-member|Fan switch plate|MPPT aluminum sheet|Converter screw|Cross-member clip|(Inverter|MPPT) foot screw|EP access panel|Interior E-stop mounting plate|IP65 back plate|IP65 enclosure|Battery shelf|EP backboard wall stud|EP lip screw|EP clip screw|"
           r"Busbar \(.\) (mounting screw|M5|spacer)|Relay [DF] (tab (packer|screw)|M5 washer)")
PAN_COVERED = r"EP box front face|EP pan |Power-panel cover hood|Hood rod |Solar busbar \(.\) (mounting screw|sealing|M5) "


def build():
    return panel()


SWAP = {"old": COVERED, "anchor": ("EP plywood backing panel", "back"),
        "like": {"Fascia": "Fascia screw", **{f"hood-{u}{q}": f"Light hood{' tape' if q else ''} ({u})" for u in hoods.HOODS for q in ("", "-tape1", "-tape2")}, "Light screen": "Light screen screw", "lip-l": "Plywood side lip (left", "lip-r": "Plywood side lip (right", "fascia": "EP access panel", "cross": "MPPT cross-member", "fan-cross": "Fan converter cross-member", "fan-plate": "Fan switch plate", "mppt-plate": "MPPT aluminum sheet", "Fan switch": "Fan switch plate", "Converter": "Converter screw", "shelf-side": "Battery shelf angle (side)", "shelf-back": "Battery shelf angle (back)", "shelf": "Battery shelf", "clip": "Cross-member clip", "block": "Contactor block", "box-washer": "IP65 box washers", "bus-spacer": "Busbar (+) spacer", "Contactor": "Contactor screw", "IP65": "IP65 box screw", "Switch": "Main Disconnect (m-Series) screw", "wall-stud": "EP backboard wall stud", "Lip screw": "EP lip screw", "Clip screw": "EP clip screw", "Shelf angle": "Battery shelf screw", "box": "IP65 enclosure",
                 "door": "IP65 enclosure", "plate": "IP65 back plate", "estop": "Interior E-stop mounting plate", "packer-F": "Relay F tab packer", "packer-D": "Relay D tab packer",
                 "Busbar": "Busbar (+) mounting screw", "E-stop": "Interior E-stop mounting plate", "Relay": "Relay F tab screw", "Inverter": "Inverter foot screw", "MPPT": "MPPT foot screw"}}
