# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""bought_electric.py — the electrical parts the project buys, one definition each, added to bought.py's list: import this and place them with
bought.put(). Same rules as there. Unless its docstring says otherwise a part is drawn as it hangs on the electrical panel: x to the right along the
wall, y out into the room, z up.

Cables are route.py's; the boards, the enclosure and their screws are electrical_def's.
"""
import math

import bought
import kernel as K
import tbs_constants as t
from part import ST

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
RED, KNOB, BLACK, GOLD, CLEAR, WHITE, COPPER = "#D43A2F", "#C0202A", "#2B2B30", "#C9A227", "#D6E6F5", "#F2F2EE", "#B87333"
STUD_38, RUBBER = 4.76, "#3A3A3A"                                      # 3/8in stud, radius
LUG_WALL, LUG_T = 0.7, 1.2                                            # a crimped barrel's wall over its wire; a ring's thickness
GLAND_SIZE = {"1/4": (8.7, 11.0, 21.0), "3/8": (11.0, 13.9, 24.3), "3/4": (17.3, 19.0, 34.0)}      # body radius, nut radius over its corners, height outside
GLAND_NUT_T = 7.3
LIGHT_R, GREEN = 2.5, "#39C45A"                                       # an indicator light


def hexbar(p, axis, r, length):
    """Hexagon with its corners at r, one of them along the first of the two directions across `axis`."""
    i, (u, v) = axis.index(1), [k for k in range(3) if not axis[k]]
    pts = [[p[j] + r * ((j == u) * math.cos(a) + (j == v) * math.sin(a)) for j in range(3)] for a in (math.pi / 3 * k for k in range(6))]
    return K.bar(pts, tuple(length * (j == i) for j in range(3)))


def switch(studs=((-t.M6006_STUD_DX, 0), (t.M6006_STUD_DX, 0))):
    """Blue Sea m-Series rotary switch in a front panel. Origin: center of its face on the panel's front; `studs` = (x, z) of the cable studs."""
    f, front, rear = t.M6006_FACE, t.M6006_BODY_D - t.M6006_REAR_D, t.M6006_REAR_D
    return [("", K.box(-f / 2, 0, -f / 2, f, front, f), RED), (" body in the fascia", K.rod((0, -rear, 0), Y, t.M6006_HOLE_D / 2 - 0.5, rear), RED),
            (" knob dial", K.rod((0, front, 0), Y, t.M6006_DIAL_D / 2, 10), KNOB),
            (" knob paddle", K.box(-t.M6006_PADDLE_W / 2, front + 10, -t.M6006_DIAL_D / 2, t.M6006_PADDLE_W, t.M6006_KNOB_L - 10, t.M6006_DIAL_D), KNOB),
            *((" stud 3/8in", K.rod((x, -rear - t.M6006_STUD_L, z), Y, STUD_38, t.M6006_STUD_L), ST) for x, z in studs)]


def drain_switch(title, pump, glands):
    """A drain pump's switch: 3831N13 box, 8002K71 toggle through its cover, two M20 glands underneath. Origin: lower left corner of the box's back;
    `glands` = {cable: (x, y)}."""
    cx, cz, d, bush = t.DSW_BOX_W / 2, t.DSW_BOX_H / 2, t.DSW_BOX_D, t.TOGGLE_BUSH_L
    return [(f"{title} drain-pump switch box ({pump})", K.box(0, 0, 0, t.DSW_BOX_W, d, t.DSW_BOX_H), "#8A8F94"),
            (f"{title} toggle bushing ({pump})", K.rod((cx, d, cz), Y, t.TOGGLE_BUSH_D / 2, bush), "#B8BCC0"), (f"{title} toggle ({pump})", K.rod((cx, d + bush, cz), Y, t.TOGGLE_D / 2, t.TOGGLE_L), "#C0202A"),
            *((f"{title} cable gland ({cable}, {pump})", K.rod((x, y, -t.DSW_GLAND_L), Z, t.DSW_GLAND_OD / 2, t.DSW_GLAND_L), "#2C2C2C") for cable, (x, y) in glands.items())]


def fan_switches(dx):
    """The two fans' 8002K71 toggles through their plate. Origin: the middle of the plate's front; fan A's toggle is `dx` toward +x, fan B's toward −x."""
    out, w, h, d, back = [], t.TOGGLE_BODY_W, t.TOGGLE_BODY_H, t.TOGGLE_BODY_D, t.FAN_SW_PLATE_T
    for c, x in (("A", dx), ("B", -dx)):
        out += [(f"Fan {c} switch body", K.box(x - w / 2, -back - d, -h / 2, w, d, h), "#3A3A3A"), (f"Fan {c} switch bushing", K.rod((x, 0, 0), Y, t.TOGGLE_BUSH_D / 2, t.TOGGLE_BUSH_L), "#B8BCC0"),
                (f"Fan {c} switch toggle", K.rod((x, t.TOGGLE_BUSH_L, 0), Y, t.TOGGLE_D / 2, t.TOGGLE_L), "#C0202A")]
    return out


def converter():
    """Victron Orion-Tr 12/12-9, terminals down, and its light. Origin: lower left corner of its back."""
    x, z = t.FAN_CONV_LED
    return [("converter (Victron Orion-Tr 12/12-9)", K.box(0, 0, 0, t.FAN_CONV_W, t.FAN_CONV_D, t.FAN_CONV_H), "#2E6DB4"),
            ("converter light", K.rod((x, t.FAN_CONV_D, z), Y, LIGHT_R, 0.5), GREEN)]


def inline_holder():
    """Littelfuse FHAC in-line ATO fuse holder with its cover on, upright. Origin: the lower end of its lead's line; y the way the fuse pulls out."""
    ln, w, b, c = t.FAN_HOLD_L, t.FAN_HOLD_W, t.FAN_HOLD_BASE, t.FAN_HOLD_COVER_L
    return [("", K.box(-w / 2, -b / 2, 0, w, b, ln), "#222222"), (" cover", K.box(-w / 2, b / 2, (ln - c) / 2, w, t.FAN_HOLD_COVER_H, c), "#222222")]


def fuse_block(fuses):
    """Blue Sea 5026, cover off: 12 fuse slots in 6 pairs, an output screw per slot, the negative bus at the left, one + stud at the right.
    Origin: lower left corner of its back. `fuses` = {slot: (name, color)}."""
    d, h, w, sx = t.FUSEBLK_D - 9, t.FUSEBLK_H, t.FUSEBLK_W, t.FUSEBLK_SLOT_X
    out = [("Fuse Block base (Blue Sea 5026)", K.box(0, 0, 0, w, d, h), BLACK),
           ("5026 + bus (center strip)", K.box(sx[0] - 6, d, h / 2 - 4, t.FUSEBLK_POS_STUD[0] + 6 - sx[0], 3, 8), "#C0392B")]
    post = lambda name, x, z, r, ln, c: (name, K.rod((x, d, z), Y, r, ln), c)            # noqa: E731
    for n in range(1, 13):
        x, top = sx[(n - 1) // 2], n % 2
        name, color = fuses.get(n, (f"Fuse slot {n} (spare)", "#8A8A8A"))
        out += [(name, K.box(x - 2.3, d, (h - t.FUSEBLK_FUSE_IN if top else t.FUSEBLK_FUSE_IN) - 8.5, 4.6, 9, 17), color),
                post(f"5026 output terminal {n} (#8-32)", x, h - t.FUSEBLK_SCREW_IN if top else t.FUSEBLK_SCREW_IN, 2.4, 9, "#C8C8C8")]
    out += [post("5026 neg bus terminal (#8-32)", x, h - z, 2.4, 9, "#5A5A5A") for x in t.FUSEBLK_NEG_X for z in t.FUSEBLK_NEG_Z]
    return out + [post("5026 neg terminal post (1/4in)", t.FUSEBLK_NEG_STUD[0], h - t.FUSEBLK_NEG_STUD[1], 3.2, 11, "#202020"),
                  post("5026 + terminal post (1/4in)", t.FUSEBLK_POS_STUD[0], h - t.FUSEBLK_POS_STUD[1], 3.2, 11, "#C0392B")]


def anl_block():
    """Blue Sea 5005 fuse block with its ANL fuse, standing upright. Origin: lower left corner of its back."""
    return [("", K.box(0, 0, 0, t.ANL_BLK_W, t.ANL_BLK_H, t.ANL_BLK_L), "#222222")]


def fuse_block_4():
    """Blue Sea 5045 four-fuse block, turned half round: its screws along the top edge, its feed stud at the lower right. Origin: lower left corner of its back."""
    ln, (b0, b1), (s0, s1), ear, low = t.FUSE4_L, t.FUSE4_BODY, t.FUSE4_STUD_BOX, t.FUSE4_EAR_W, t.FUSE4_HOLE_IN - t.FUSE4_EAR_W / 2
    return [("", K.box(ln - b1, 0, 0, b1 - b0, t.FUSE4_H, t.FUSE4_W), "#222222"), (" feed stud cover", K.box(ln - b0, 0, s0, b0, t.FUSE4_H, s1 - s0), "#222222"),
            (" ear", K.box(0, 0, low, ln - b1, t.FUSE4_EAR_H, ear), "#222222"), (" ear", K.box(ln - b0, 0, low, ear, t.FUSE4_EAR_H, ear), "#222222")]


def busbar(studs, color="#2A2A2A"):
    """Upright busbar with 1/4in studs at the heights given. Origin: center of its width on its back, at the lower end."""
    w, f, e, r = t.BUSBAR_H, t.BUSBAR_FLANGE_T, t.BUSBAR_BODY_INSET, color
    return [(" base flange", K.box(-w / 2, 0, 0, w, f, t.BUSBAR_L), r), ("", K.box(-w / 2, f, e, w, t.BUSBAR_W - f, t.BUSBAR_L - 2 * e), r),
            *((" stud 1/4in", K.rod((0, t.BUSBAR_W, z), Y, 3.2, t.BUSBAR_STUD_PROUD), ST) for z in studs)]


def contactor(up, foot, studs):
    """Blue Sea ML-RBS battery contactor, its two studs down. Origin: lower left corner of its back at the stud tips; the body starts `up` over
    them, its feet `foot`; `studs` = their (x, y)."""
    w = t.CONTACTOR_W
    return [("Battery Contactor (ML-RBS)", K.box(0, 0, up, w, t.CONTACTOR_D, t.CONTACTOR_H - up), "#C42B1C"),
            ("Battery Contactor feet", K.box(0, 0, foot, w, t.CONTACTOR_FOOT_T, up - foot), "#C42B1C"),
            *(("Battery contactor stud 3/8in", K.rod((x, y, 0), Z, STUD_38, up), ST) for x, y in studs)]


def post_fuse():
    """200A MRBF fuse on its Blue Sea 5191 holder. Origin: the battery post's center on the battery's top; x along the holder's strip."""
    end, h = t.MRBF_L - t.MRBF_POST_IN, t.MRBF_W / 2
    strip = lambda a, b, z, ht: K.box(a, -h, z, b - a, 2 * h, ht)                          # noqa: E731
    return [("Main fuse holder strip (Blue Sea 5191)", strip(-t.MRBF_POST_IN, end, 0, 2.5), COPPER), ("Main fuse holder base (Blue Sea 5191)", strip(end - 29, end, 2.5, 8.5), "#222222"),
            ("MRBF Main Fuse (200A)", strip(end - 28.5, end - 0.5, 11, 10), "#C8A060"),
            ("Main fuse holder stud 5/16in", K.rod((end - t.MRBF_STUD_IN, 0, 11), Z, 3.97, t.MRBF_H - 11), ST),
            ("Main fuse holder post bolt M8", K.spin(hexbar((0, 0, 2.5), Z, 6.5, 5.3), -t.MRBF_TURN_DEG), ST)]


def block(w, d, h, color):
    """A box standing on its lower left back corner."""
    return lambda: [("", K.box(0, 0, 0, w, d, h), color)]


def mppt():
    """Victron SmartSolar 100/50, terminals underneath, and its three lights. Origin: lower left corner of its back."""
    x, z = t.MPPT_LED
    return block(t.MPPT_W, t.MPPT_D, t.MPPT_H, "#3A5BA0")() + [
        (f" light ({c})", K.rod((x + s * t.MPPT_LED_PITCH, t.MPPT_D, z), Y, LIGHT_R, 0.5), q) for s, c, q in ((1, "bulk", "#3F8CFF"), (0, "absorption", "#F2C230"), (-1, "float", GREEN))]


def inverter():
    """The cooler's inverter, terminals and lights up. Origin: lower left corner of its back."""
    return block(t.INVERTER_W, t.INVERTER_D, t.INVERTER_H, "#404848")() + [
        (f" battery terminal ({p})", K.box(dx - t.INV_TERM_W / 2, t.INV_TERM_YD[0], t.INVERTER_H, t.INV_TERM_W, t.INV_TERM_YD[1] - t.INV_TERM_YD[0], t.INV_TERM_UP), "#2A2A2A") for p, dx in t.INV_TERM_DX.items()] + [
        (" ground lug", K.box(t.INV_GND_DX - t.INV_GND_W / 2, t.INV_GND_YD[0], t.INVERTER_H, t.INV_GND_W, t.INV_GND_YD[1] - t.INV_GND_YD[0], t.INV_GND_UP), "#B8B8B8")] + [
        (f" light ({c})", K.rod((dx, t.INV_LED_YD, t.INVERTER_H), Z, LIGHT_R, 0.5), q) for dx, c, q in zip(t.INV_LED_DX, ("alarm", "power"), (RED, GREEN))]


def relay():
    """Two relays in their sockets, side by side: the block, and the mounting tab of each that rises past its top. Origin: lower left corner of
    the back; the tabs stand off it on their packers."""
    w, d, h, a = t.RELAY_MOD_W, t.RELAY_MOD_D, t.RELAY_MOD_H, t.RELAY_PACKER_N * t.M5_WASHER_T
    tab = lambda x: K.cut(K.box(x - t.RELAY_TAB_W / 2, a, h, t.RELAY_TAB_W, t.RELAY_TAB_T, t.RELAY_TAB_L),                  # noqa: E731
                          K.rod((x, a - 1, h + t.RELAY_TAB_L - t.RELAY_TAB_HOLE_IN), Y, t.RELAY_TAB_HOLE_D / 2, t.RELAY_TAB_T + 2))
    return [("Relay block (Cct D + F, 2x 9672K112 in 8228K14 sockets)", K.box(0, 0, 0, w, d, h), "#3A3F48"),
            *((f"Relay {c} mounting tab", tab(x), "#B8B8B8") for c, x in zip("FD", t.RELAY_CX))]


def estop(plate):
    """McMaster 8382K265 emergency stop through a plate this thick. Origin: center of the hole on the plate's outer face; y toward the button."""
    neck = t.ESTOP_PROUD - t.ESTOP_BTN_L
    return [(" neck + bezel", K.rod((0, 0, 0), Y, t.ESTOP_NECK_D / 2, neck), "#3A3A3A"), (" button (red, 8382K265)", K.rod((0, neck, 0), Y, t.ESTOP_BTN_D / 2, t.ESTOP_BTN_L), "#C42B1C"),
            (" contact body", K.box(-t.ESTOP_BODY_W / 2, -plate - t.ESTOP_BODY_D, t.ESTOP_BODY_UP - t.ESTOP_BODY_H, t.ESTOP_BODY_W, t.ESTOP_BODY_D, t.ESTOP_BODY_H), "#2E2E2E")]


def gland(size, wall, cable):
    """Cable gland through a wall this thick, its nut inside. Origin: center of the hole on the outside; z outward."""
    r, nut, h = GLAND_SIZE[size]
    return [(f"IP65 cable gland {size}in ({cable})", K.rod((0, 0, 0), Z, r, h), BLACK), (f"IP65 cable gland {size}in nut ({cable})", hexbar((0, 0, -wall - GLAND_NUT_T), Z, nut, GLAND_NUT_T), BLACK)]


def lug(wire, ring, thick=LUG_T, off=0.0, start=0.0, barrel=None, wall=LUG_WALL):
    """Ring terminal crimped on a wire of radius `wire`. Origin: center of the ring's underside; z off the face it lies on, x toward the wire. The barrel
    starts `start` along x, its center `off` over the ring's underside."""
    return [(" ring", K.rod((0, 0, 0), Z, ring, thick), GOLD), (" barrel", K.rod((start, 0, off), X, wire + wall, barrel or max(9, 2.2 * wire)), GOLD)]


def standing_lug(wire, ring, barrel=9):
    """Ring terminal bent so that its wire leaves straight off the face. Origin: center of the ring's underside; z off the face."""
    return [(" ring", K.rod((0, 0, 0), Z, ring, LUG_T), GOLD), (" barrel", K.rod((0, 0, LUG_T), Z, wire + LUG_WALL, barrel), GOLD)]


def flag_lug(wire, post):
    """Ring terminal on a fuse block's output screw, its wire leaving along the face: as lug(), with the tongue between ring and barrel drawn."""
    b = wire + LUG_WALL
    return [(" ring", K.rod((0, 0, 0), Z, post + 2.4, LUG_T), GOLD), (" tongue", K.box(0, -b, 0, post, 2 * b, LUG_T), GOLD), (" barrel", K.rod((post, 0, 2), X, b, 5), GOLD)]


def solar_busbar():
    """Blue Sea 2314 busbar with its cover, standing upright. Origin: center of its back; the two screws that hold it are pv_busbar_screw()."""
    w, base, term = t.PV_BUS_W, t.PV_BUS_BASE_H, t.PV_BUS_TERM
    lip, ln, cl = term - 3, t.PV_BUS_BODY_L, t.PV_BUS_COVER_L
    holes = [K.rod((0, -1, d * t.PV_BUS_MOUNT / 2), Y, t.PV_BUS_BOLT_HOLE / 2, base + 2) for d in (-1, 1)]
    return [(" base (Blue Sea 2314)", K.cut(K.box(-w / 2, 0, -t.PV_BUS_L / 2, w, base, t.PV_BUS_L), *holes), WHITE), (" insulator", K.box(-7, base, -ln / 2, 14, lip - base, ln), WHITE),
            (" bar", K.box(-6, lip, -ln / 2, 12, term - lip, ln), COPPER),
            (" cover", K.box(-w / 2, t.PV_BUS_H - t.PV_BUS_COVER_T, -cl / 2, w, t.PV_BUS_COVER_T, cl), CLEAR, 0.45)]


def bulkhead_half(length, sign="+"):
    """One side of an MC4 bulkhead connector, red for + and gray for −. Origin: its center on the plate; y out from the plate."""
    return [("", K.rod((0, 0, 0), Y, 8, length), t.C_PV_POS if sign == "+" else "#9AA0A6")]


def plug():
    """MC4 cable plug. Origin: center of the end it mates with; y along it."""
    return [("", K.rod((0, 0, 0), Y, t.PV_PLUG_D / 2, t.PV_PLUG_L), "#2A2A2A")]


def outlet():
    """Leviton W5320 outlet lying on its side, with its gasket and screws. Origin: its center on the plate's outer face; y outward."""
    (gw, gh, gt), st = t.OUTLET_GASKET, t.OUTLET_STRAP_T
    slab = lambda w, y, d, h: K.box(-w / 2, y, -h / 2, w, d, h)                           # noqa: E731
    body = slab(t.OUTLET_L, -50, 100, t.OUTLET_W)
    return [("WR duplex outlet (Cct E cooler)", slab(t.OUTLET_L, gt + st + t.OUTLET_FACE - t.OUTLET_D, t.OUTLET_D, t.OUTLET_W), "#FFF0CC"),
            ("Cooler outlet strap", K.cut(slab(t.OUTLET_STRAP_L, gt, st, t.OUTLET_STRAP_W), body), ST), ("Cooler outlet gasket (neoprene)", K.cut(slab(gw, 0, gt, gh), body), "#2A2A2A"),
            *(("Cooler outlet screw #6-32", K.rod((s * t.OUTLET_SCREW_PITCH / 2, gt + st + 2, 0), (0, -1, 0), 1.75, 2 + st + gt + t.PWR_PANEL_D + 8), ST) for s in (-1, 1))]


def outlet_cover():
    """In-use cover over the outlet, open at the bottom for the cord. Origin: its center on the plate's outer face; y outward. Left and
    right are as seen from inside the container."""
    (w, h), d, s, look = t.PP_DUPLEX_COVER, t.PP_DUPLEX_COVER_D, t.PP_DUPLEX_COVER_T, (CLEAR, 0.35)
    side = lambda x: K.box(x, 0, -h / 2, s, d - s, h - s)                                 # noqa: E731
    return [("", K.box(-w / 2, d - s, -h / 2, w, s, h), *look), (" top", K.box(-w / 2, 0, h / 2 - s, w, d - s, s), *look), (" left", side(w / 2 - s), *look), (" right", side(-w / 2), *look)]


def light_strip(length, color="#FFF6D8"):
    """Light strip in its 981ASL channel. Origin: center of one end on the ceiling; z down, x along it."""
    return [("", K.box(0, -t.LED_CH_W / 2, 0, length, t.LED_CH_W, t.LED_CH_H), color, 0.4)]


def pull_switch(title, cord):
    """6969N11 pull switch in its box, hung by the ears on two welded M4 studs, with a beaded cord this long and its knob. Origin: the box's
    center on the ceiling; z up, y across the ears."""
    w, h, d, ear, span, et = t.MSW_BOX_W, t.MSW_BOX_H, t.MSW_BOX_D, (t.MSW_BOX_EAR_SPAN - t.MSW_BOX_H) / 2, (t.MSW_BOX_H + t.MSW_BOX_EAR_SPAN) / 4, t.MSW_BOX_EAR_T
    wt, nh, n = t.CD_STUD_M4_WASHER_T, t.CD_STUD_M4_NUT_H, max(8, int(cord / 20))
    bead, end = cord / n, -d - cord
    out = [(title, K.box(-w / 2, -h / 2, -d, w, h, d), "#8A8F98")]
    for s in (-1, 1):
        y = s * span
        out += [(title + " mounting ear", K.box(-w / 2 + 6, min(s * h / 2, s * (h / 2 + ear)), -et, w - 12, ear, et), "#8A8F98"),
                (title + " CD weld stud M4", K.rod((0, y, -t.CD_STUD_M4_L), Z, t.CD_STUD_M4_D / 2, t.CD_STUD_M4_L), ST),
                (title + " stud washer M4", K.rod((0, y, -et - wt), Z, t.CD_STUD_M4_WASHER_D / 2, wt), ST), (title + " stud nut M4", hexbar((0, y, -et - wt - nh), Z, t.CD_STUD_M4_NUT_AF / math.sqrt(3), nh), ST)]
    return out + [("Pull Cord", K.rod((0, 0, end + k * bead), Z, 2.0 if k % 2 else 3.5, bead), "#E8E0C8") for k in range(n)] + [("Pull Cord Knob", K.rod((0, 0, end - 16), Z, 6, 16), "#E8E0C8")]


def cord_grip(axis):
    """69915K47 cord grip. Origin: center of its end on the box; it stands out along `axis`."""
    s, a = sum(axis), tuple(map(abs, axis))
    return [("", hexbar(tuple(min(0, s) * t.CORD_GRIP_L * q for q in a), a, t.CORD_GRIP_D / 2, t.CORD_GRIP_L), BLACK)]


crimped = lambda shape: shape                                        # noqa: E731  (a lug is shaped by the wire and the stud it joins)

bought.ITEMS |= {**dict.fromkeys(("ring-term-8-12awg", "dc-lug-2-0-5-16", "dc-lug-6awg-3-8", "bonding-lug"), crimped), "pump-dist-block": lambda w, d, h: block(w, d, h, "#3A3A42")(),
                 "battery-disconnect": switch, "fuse-block-5026": fuse_block, "mppt-charge-fuse": anl_block, "battery-fuse-block": fuse_block_4, "inverter-dc-protection": anl_block, "dc-busbar-pos": lambda studs: busbar(studs, "#C0392B"), "dc-busbar-neg": busbar,
                 "ml-rbs-contactor": contactor, "mrbf-200a": post_fuse, "relay-12v-iso": relay, "estop-internal": estop, "estop-external": estop, "cable-grommets": gland, "pv-busbar-2314": solar_busbar,
                 "mc4-bulkhead": bulkhead_half, "mc4-connectors": plug, "cooler-ac-outlet": outlet, "cooler-ac-cover": outlet_cover, "led-strip": light_strip, "safelight-strip": lambda length: light_strip(length, "#CC2222"),
                 "pullcord-switch": pull_switch, "pullswitch-glands": cord_grip, "pv-array-disconnect": switch, "inverter-dc-disconnect": switch, "pump-switches": switch, "pump-switch-enclosure": drain_switch, "fan-switches": fan_switches, "fan-converter": converter, "fan-fuse-holder": inline_holder,
                 "mppt-100-50": mppt, "mppt-wirebox": block(t.MPPT_COVER[0], t.MPPT_COVER[2], t.MPPT_COVER[1], "#2A2A2E"), "shore-charger": block(t.SHORE_CHG_W, t.SHORE_CHG_D, t.SHORE_CHG_H, "#2E7D5A"), "cooler-inverter": inverter}
