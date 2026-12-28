# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_e.py — electrical Sheet 11: the vent fans' converters on the main panel's top cross-member and their two switches in the fascia."""
import electrical_def as D                                  # first: it installs the recorder the builders below draw into
import electrical_sheets_a as A
import electrical_at as em
import tbs_constants as t
import vent_sheets as VS
import waterpanel_sheets as WS
from electrical_sheets_b import Sheet, box, wire
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

PLYC, GREY, RED = "#7A5A20", "#5A6066", "#C42B1C"
mm = lambda q: fmt_mm(round(q, 1))
deck = lambda z: f"{fmt_mm(z - t.WALKWAY_H)} above the deck"
MEMBER_TOP = t.FAN_XM_Z0 + t.FAN_XM_H


def top(s, x, y):
    k, z0, h = 1 / 2.5, t.FAN_XM_Z0 - 34, t.FAN_XM_H + 52
    w = D.X1 - D.X0 + 16
    v = s.view(x, y, w * k, h * k, k, D.X1 + 8, z0, None, look="near")
    s.title(x + w * k / 2, y + h * k + 13, "THE FAN CONVERTERS — FRONT (1:2.5)")
    s.text(x + w * k / 2, y + h * k + 10, "from inside, facing the pinhole wall", fs=6.2, color=C_DIM, ha="center")
    v.see()
    for c in "AB":
        v.text(t.FAN_CONV_X[c] + t.FAN_CONV_W / 2, t.FAN_CONV_Z + t.FAN_CONV_H - 22, f"FAN {c} CONVERTER\nOrion-Tr 12/12-9\nset to {t.FAN_SUPPLY_V}V", fs=6.4, bold=True, bg=True)
        hx, _, hz = t.FAN_HOLD_AT[c]
        v.text(hx, hz + t.FAN_HOLD_L / 2, f"{c}\n10A", fs=5.4, bold=True, bg=True)
    left = x - 6
    v.dv(left - 2, t.FAN_XM_Z0, t.FAN_CONV_Z, mm(t.FAN_CONV_Z - t.FAN_XM_Z0), ref=(D.X1, t.FAN_CONV_X["A"] + t.FAN_CONV_W))
    v.dv(left - 2, t.FAN_CONV_Z, t.FAN_CONV_Z + t.FAN_CONV_H, mm(t.FAN_CONV_H), ref=t.FAN_CONV_X["A"] + t.FAN_CONV_W)
    v.dv(left - 12, t.FAN_XM_Z0, MEMBER_TOP, mm(t.FAN_XM_H), ref=D.X1)
    stops = [D.X1, t.FAN_CONV_X["A"] + t.FAN_CONV_W, t.FAN_CONV_X["A"], t.FAN_CONV_X["B"] + t.FAN_CONV_W, t.FAN_CONV_X["B"], D.X0]
    for a, b in zip(stops, stops[1:]):
        v.dh(a, b, y - 6, mm(a - b), ref=t.FAN_CONV_Z, above=False, fs=5.8)
    WS.column(v, x + w * k + 8, [
        (t.FAN_CONV_X["B"] + t.FAN_CONV_LED[0], t.FAN_CONV_Z + t.FAN_CONV_LED[1], "black hood over each\nconverter's light (Sheet 12)", C_OUT),
        (t.FAN_XM_CUT_X, t.EP_LIP_TOP_L + 20, "corner cut away: the solar and\nshore cables pass here", PLYC),
        (D.X0 + 9, t.EP_LIP_TOP_L - 10, "shelf-side lip's tongue\n(Detail B)", PLYC),
        (t.FAN_CONV_X["B"] + 25, t.FAN_XM_Z0 + 8, "fan converter cross-member,\n18mm ply", PLYC),
        (t.FAN_CONV_X["B"] + 64, t.FAN_XM_Z0 + 11, "18/4 cable from the switches", GREY)], fs=6)


def member(s, x, y):
    k, z0 = 1 / 2.5, t.FAN_XM_Z0
    w, h = D.XR - D.XL, t.FAN_XM_H
    v = s.view(x, y, (w + 10) * k, (h + 10) * k, k, D.XR + 5, z0 - 5, None, look="near", shop="cross-member")
    s.title(x + w * k / 2, y + h * k + 20, "CROSS-MEMBER, BARE — FRONT (1:2.5)")
    v.see(["fan-cross"], fasteners=False, mono=True)
    holes = {c: em.fan_conv_holes(c) for c in "AB"}
    for c in "AB":
        for hx, hz in holes[c]:
            v.circle(hx, hz, 1.3, fc="white", ec=C_OUT, lw=0.7, zorder=9)
    xs = sorted({q[0] for c in "AB" for q in holes[c]}, reverse=True)
    zs = sorted({q[1] for q in holes["A"]})
    stops = [D.XR, *xs, D.XL]
    for a, b in zip(stops, stops[1:]):
        v.dh(a, b, y + (h + 10) * k + 5, mm(a - b), ref=(MEMBER_TOP if a > t.FAN_XM_CUT_X else t.EP_LIP_TOP_L, MEMBER_TOP if b > t.FAN_XM_CUT_X else t.EP_LIP_TOP_L), fs=5.8)
    v.dh(D.XR, D.XL, y - 12, mm(w), ref=z0, above=False)
    v.dh(t.FAN_XM_CUT_X, D.XL, y - 5, mm(t.FAN_XM_CUT_X - D.XL), ref=(t.EP_LIP_TOP_L, z0), above=False, fs=5.8)
    ups = [z0, *zs, MEMBER_TOP]
    for a, b in zip(ups, ups[1:]):
        v.dv(x - 5, a, b, mm(b - a), ref=(D.XR, xs[0]), fs=5.8)
    v.dv(x - 15, z0, MEMBER_TOP, mm(h), ref=D.XR)
    r = x + (w + 10) * k
    v.dv(r + 4, z0, t.EP_LIP_TOP_L, mm(t.EP_LIP_TOP_L - z0), ref=D.XL, right=True)
    WS.column(v, r + 20, [
        (xs[-1], zs[1], f"8× Ø2.5 pilot, 12mm deep.\nMaker gives no hole drawing:\n{fmt_num(t.FAN_CONV_HOLE_W)} × {fmt_mm(t.FAN_CONV_HOLE_H)} is scaled\nfrom a photo. Mark from the unit", C_OUT),
        (D.XL, z0 + 12, f"each end seats {fmt_mm(D.REBATE)}\ninto its lip's rebate", PLYC)], fs=6)


def section(s, x, y):
    """Through converter B's middle, looking toward the cargo doors."""
    k, cx, z0 = 1 / 2.5, t.FAN_CONV_X["B"] + t.FAN_CONV_W / 2 - 14, t.FAN_XM_Z0 - 74
    w, h = 172, t.FAN_XM_H + 92
    v = s.view(x, y, w * k, h * k, k, -4, z0, None, look="left")
    s.title(x + w * k / 2, y + h * k + 5, "SECTION A — CONVERTER B (1:2.5)")
    v.see(["lip-l"], fasteners=False, faint=True)
    v.see(past=cx, depth=70, only=[p.key for p in s.parts if p.name.startswith(("Fan ", "Circuit B supply", "Fan switch"))], fasteners=False, faint=True)
    v.cut(cx, ["back", "fan-cross", "Fan B converter (Victron Orion-Tr 12/12-9)"], fasteners=False)
    out = t.EP_CTRL_FACE_YD + t.FAN_CONV_D
    v.dh(0, D.FACE, y - 5, mm(D.FACE), ref=z0, above=False)
    v.dh(D.FACE, out, y - 5, mm(t.FAN_CONV_D), ref=(z0, t.FAN_CONV_Z), above=False)
    WS.column(v, x + w * k + 5, [
        (out - 8, t.FAN_CONV_Z + 60, f"converter, terminals down:\n{deck(t.FAN_CONV_Z)}", C_OUT),
        (D.FACE - 8, t.FAN_XM_Z0 + 14, "cross-member", PLYC),
        (D.T18 - 5, D.Z1 - 8, "backboard's top edge", PLYC),
        (t.EP_TONGUE_YD + 12, D.Z1 + 34, "tongue of the shelf-side lip", PLYC)], fs=6)


def tongue(s, x, y):
    """The top of both lips from the side."""
    k, z0 = 1 / 4, 1520
    for i, (key, name, up) in enumerate((("lip-l", "SHELF-SIDE LIP, TOP", t.EP_LIP_TOP_L), ("lip-r", "FAR LIP, TOP", t.EP_LIP_TOP_R))):
        a = x + i * 74
        h = t.EP_LIP_TOP_R - z0 + 12
        v = s.view(a, y, 130 * k, h * k, k, 8, z0, None, look="left", shop="far lip" if i else "shelf-side lip")
        s.title(a + 14, y + h * k + 3, name, fs=6.8)
        v.see([key], fasteners=False, mono=True)
        for lo, hi in ((D.Z1, t.FAN_XM_Z0), (t.FAN_XM_Z0, up)):
            v.dv(a + 38, lo, hi, mm(hi - lo), ref=D.FACE, right=True, fs=5.8)
        if i:
            v.dh(D.T18, D.FACE, y - 5, mm(D.FACE - D.T18), ref=z0, above=False, fs=5.8)
        else:
            v.dh(D.T18, t.EP_TONGUE_YD, y - 5, mm(t.EP_TONGUE_YD - D.T18), ref=(z0, D.Z1), above=False, fs=5.8)
            v.dh(t.EP_TONGUE_YD, D.FACE, y - 12, mm(D.FACE - t.EP_TONGUE_YD), ref=D.Z1, above=False, fs=5.8)
    s.title(x + 52, y + (t.EP_LIP_TOP_R - z0 + 12) * k + 11, "DETAIL B — THE LIPS ABOVE THE BACKBOARD (1:4)", fs=7.6)
    s.text(x + 52, y - 20, f"rebate {fmt_mm(D.REBATE)} deep × 18mm in each lip's inner face,\nfrom Z{t.FAN_XM_Z0} to the lip's top", fs=6, color=PLYC, ha="center")


def switches(s, x, y):
    (fx, fz), w, h = t.FAN_SW_AT, t.FAN_SW_PLATE_W, t.FAN_SW_PLATE_H
    v = s.view(x, y, w + 8, h + 8, 1, fx + w / 2 + 4, fz - h / 2 - 4, None, look="near")
    s.title(x + w / 2 + 4, y + h + 25, "FAN SWITCHES — FRONT (1:1)")
    s.text(x + w / 2 + 4, y + h + 22, f"in the fascia under switch 4, {deck(fz)}", fs=6.2, color=C_DIM, ha="center")
    v.see(["fan-plate", *(p.key for p in s.parts if p.name.startswith(("Fan A switch ", "Fan B switch ")) and p.solid is not None)])
    a, b, lo, hi = em.fan_switch_window()
    v.line([a, b, b, a, a], [lo, lo, hi, hi, lo], color="#555555", lw=0.7, ls=(0, (4, 2.5)), zorder=20)
    for c, dx in (("A", t.FAN_SW_DX), ("B", -t.FAN_SW_DX)):
        v.text(fx + dx, fz + 22, f"FAN {c}\nON", fs=6.4, bold=True)
        v.text(fx + dx, fz - 22, "OFF", fs=6.4, bold=True)
    v.dh(fx + w / 2, fx - w / 2, y - 5, mm(w), ref=fz - h / 2, above=False)
    v.dh(fx + t.FAN_SW_DX, fx - t.FAN_SW_DX, y + h + 13, mm(2 * t.FAN_SW_DX), ref=fz + 8)
    v.dv(x - 5, fz - h / 2, fz + h / 2, mm(h), ref=fx + w / 2)
    v.dv(x + w + 13, lo, hi, f"window {mm(hi - lo)}", ref=a, right=True, fs=5.8)
    x2 = x + w + 36
    cx = fx - t.FAN_SW_DX
    u = s.view(x2, y, 66, h + 8, 1, D.FACE - 34, fz - h / 2 - 4, None, look="left")
    s.title(x2 + 33, y + h + 25, "SECTION, SWITCH B (1:1)")
    u.cut(cx, ["fascia", "fan-plate", *(p.key for p in s.parts if p.name.startswith("Fan B switch ") and p.solid is not None)], fasteners=False)
    WS.column(u, x2 + 70, [
        (D.FACE + t.FAN_SW_PLATE_T + 3, fz + 3, f"McMaster 8002K71 toggle,\n15/32in thread", C_OUT),
        (D.FACE + 1.5, fz + h / 2 - 5, f"steel plate {fmt_mm(t.FAN_SW_PLATE_T)}, 4 #6 × 5/8in\nscrews into the fascia", GREY),
        (D.FACE - 9, fz - h / 2 + 4, "fascia, 18mm", PLYC),
        (D.FACE - 15, fz - 6, f"{mm(D.FACE - t.TOGGLE_BODY_D - t.EP_FACE_YD)} clear behind the\nbody to the backboard", GREY)], fs=6)


def charger(s, x, y):
    """The solar charger on its aluminum sheet."""
    k, (px, pz, pw, ph) = 1 / 2.5, t.MPPT_PLATE
    cw, drop = t.MPPT_COVER[:2]
    z0, ztop = t.MPPT_Z - drop - 5, pz + ph + 5
    v = s.view(x, y, (pw + 10) * k, (ztop - z0) * k, k, px + pw + 5, z0, None, look="near")
    s.title(x + (pw + 10) * k / 2, y + (ztop - z0) * k + 22, "SOLAR CHARGER ON ITS SHEET (1:2.5)")
    v.see(["mppt-plate", *(p.key for p in s.parts if p.name.startswith(("MPPT Controller", "MPPT terminal cover")))], fasteners=False)
    for sx, sz in t.MPPT_SCREWS:
        v.circle(sx, sz, t.SMS14_HEAD_D / 2, fc="#D8D8D8", ec=C_OUT, lw=0.7, zorder=20)
    v.text(t.MPPT_XC, t.MPPT_Z + t.MPPT_H / 2 + 4, "MPPT 100/50\nterminals underneath", fs=6, bold=True, bg=True)
    v.text(t.MPPT_XC, t.MPPT_Z - drop / 2, "WireBox-M cover", fs=6, bold=True, bg=True)
    (xa, za), (_, zb), (xb, _) = t.MPPT_SCREWS[0], t.MPPT_SCREWS[1], t.MPPT_SCREWS[2]
    top_ = y + (ztop - z0) * k
    v.dh(xb, xa, top_ + 5, mm(abs(xb - xa)), ref=max(za, zb), fs=5.8)
    v.dh(px + pw, px, top_ + 13, mm(pw), ref=pz + ph)
    v.dv(x - 5, min(za, zb), max(za, zb), mm(abs(za - zb)), ref=xb, fs=5.8)
    v.dv(x - 13, pz, pz + ph, mm(ph), ref=px + pw)
    v.dv(x + (pw + 10) * k + 5, t.MPPT_Z - drop, t.MPPT_Z, mm(drop), ref=t.MPPT_XC - cw / 2, right=True, fs=5.8)
    s.text(x + (pw + 10) * k / 2, y - 5, "sheet 1/8in 5052 aluminum, 4 × " + fmt_dia(t.SMS14_CLR_D) + " THRU;\n4 #14 × 3/4in through slot and sheet into the ply", fs=6, color=GREY, ha="center")


def schematic(s, x, y):
    s.title(x + 122, y + 34, "ONE FAN'S CIRCUIT (A AND B ALIKE, NOT TO SCALE)", fs=8)
    blue, tan = "#CBD8E6", "#FBF2CC"
    a = box(s, x, y, 38, 15, "5026 FUSE BLOCK", "10A, slot A or B", tan)
    c = box(s, x + 78, y - 7, 48, 29, "CONVERTER", f"{t.FAN_SUPPLY_V}V out", blue)
    h = box(s, x + 150, y + 6, 32, 15, "FUSE HOLDER", "10A ATO", tan)
    f = box(s, x + 214, y, 30, 15, "FAN", "by its coiled cord", "#DDF0DD")
    wire(s, (a[1], y + 11), (c[0], y + 11), color=RED)
    wire(s, (a[1], y + 4), (c[0], y + 4), color="#202020")
    wire(s, (c[1], y + 13.5), (h[0], y + 13.5), color=RED)
    wire(s, (h[1], y + 11), (f[0], y + 11), color=RED)
    wire(s, (c[1], y + 1), (f[0], y + 1), color="#202020")
    s.text((a[1] + c[0]) / 2, y + 15.5, "12 AWG duplex, INPUT + / −", fs=5.6, color=C_DIM, ha="center")
    s.text((h[1] + c[1]) / 2 + 20, y - 1.5, "OUTPUT −, 12 AWG", fs=5.6, color=C_DIM, ha="center")
    s.ax.plot([x + 92, x + 92, x + 112, x + 112], [y - 7, y - 11, y - 11, y - 7], color="#202020", lw=1.5, zorder=11)
    s.text(x + 90, y - 9, "link, INPUT − to\nOUTPUT −, 12 AWG", fs=5.6, color=C_DIM, ha="right")
    s.text(x + 116, y - 9, "REMOTE pins (converter's own on/off): two cores of the 18/4 cable to that fan's switch", fs=5.6, color=C_DIM)


def sheet11():
    parts, J = A.board()
    s = Sheet(11, "MAIN PANEL — FAN CONVERTERS AND FAN SWITCHES", "AS MARKED", parts, J)
    top(s, 44, 296)
    section(s, 356, 294)
    member(s, 44, 176)
    charger(s, 312, 186)
    tongue(s, 432, 190)
    switches(s, 44, 64)
    schematic(s, 282, 108)
    s.notes(["NOTES",
             f"1. Before a fan is connected: switch on, set each converter's output to {t.FAN_SUPPLY_V}V with a meter on OUTPUT + / − (screw beside its terminals), then switch off. The fan's limit is {t.FAN_V_MAX:g}V; the battery charges at up to 14.6V.",
             f"2. The converters' terminals are {deck(t.FAN_CONV_Z)}: a step stool is needed to set them, once. The switches are used from the deck.",
             "3. The switches only turn the converters off; the wires to them stay live. To work on a circuit, take out its 10A fuse in the 5026.",
             f"4. Keep {fmt_mm(t.MPPT_AIR)} clear above and below the solar charger and leave the converters' tops open. A green 10 AWG wire runs from its ground screw to the bonding cable's screw on the container; its sheet is bonded through its feet, bare metal to bare metal.",
             "5. A black hood hides each converter's green light and the solar charger's three (Sheet 12). The converters' may stay lit with the switch off."],
            ["CUTTING",
             "6. Cross-member and lips: 18mm plywood, cut with the panel's other boards (Plywood Cut Sheets). The lips' lower parts are on Sheet 10.",
             "7. The cross-member is held as the charger's is: three 1 × 1 × 3/16in angle clips behind it, #14 × 3/4in screws, 2 to the lip and 1 to the member.",
             f"8. Switch plate: 3mm steel off the E-stop plate's piece, 2 × {fmt_dia(D.TOGGLE_HOLE)} THRU for the toggles, 4 × {fmt_dia(D.ESTOP_SCREW_HOLE)} THRU, {fmt_mm(D.ESTOP_SCREW_IN)} in from each edge.",
             "9. Flip each switch ten times with its converter live before the panel is closed: the converter's on/off current is far below what this switch is rated for.",
             "Every hole in the boards, plates and clips: Sheets 13 and 14."])
    return s


SHEETS = {"electrical-sheet11.png": sheet11}
