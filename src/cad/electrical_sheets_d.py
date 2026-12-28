# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_d.py — electrical Sheet 10: the main panel's boards, the fuse box's drilling and how the gear is bolted on."""
import electrical_def as D                                  # first: it installs the recorder the builders below draw into
import electrical_at as em
import tbs_constants as t
import vent_sheets as VS
import waterpanel_sheets as WS
from electrical_sheets_b import Sheet
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

PLYC, GREY = "#7A5A20", "#5A6066"
r1 = lambda q: fmt_num(round(q, 1))
mm = lambda q: fmt_mm(round(q, 1))


def chain(v, stops, py, ref, above=True):
    for a, b in zip(stops, stops[1:]):
        v.dh(a, b, py, mm(abs(b - a)), ref=ref, above=above, fs=5.8)


def fascia(s, x, y):
    k, x0, z0, w, h = 1 / 2.5, em.EP_FASCIA_X0, em.EP_FASCIA_Z0, em.EP_FASCIA_W, em.EP_FASCIA_H
    v = s.view(x, y, (w + 12) * k, (h + 12) * k, k, x0 + w + 6, z0 - 6, None, look="near", shop="fascia")
    s.title(x + w * k / 2, y + h * k + 27, "FASCIA, BARE — FRONT (1:2.5)")
    v.see(["fascia"], fasteners=False, mono=True)
    for sz in t.EP_FASCIA_SCREW_Z:                           # pilots in the edge that meets the splash wall
        v.line([x0, x0 + t.SKID_BLOCK_SCREW_L - D.T18], [sz, sz], color="#888888", lw=0.8, ls=(0, (3, 1.5)), zorder=9)
    for hx, hz, _ in em.EP_FASCIA_HOLES:
        for a in (-1, 1):
            for b in (-1, 1):
                v.circle(hx + a * t.M6006_SCREW_P / 2, hz + b * t.M6006_SCREW_P / 2, 1.6, fc="white", ec=C_OUT, lw=0.7, zorder=9)
    holes = sorted((q[0] for q in em.EP_FASCIA_HOLES), reverse=True)
    top = y + h * k + 13
    chain(v, [x0 + w, *holes, x0], top, z0 + h)
    v.dh(x0 + w, x0, y - 13, mm(w), ref=z0, above=False)
    cx, cz = D.ESTOP
    a, b = cx + t.ESTOP_WINDOW_W / 2, cx - t.ESTOP_WINDOW_W / 2
    f0, f1, g0, g1 = em.fan_switch_window()
    chain(v, [x0 + w, a, b, f1, f0, x0], y - 5, z0, above=False)
    hz = em.EP_FASCIA_HOLES[0][1]
    v.dv(x - 8, z0, hz, mm(hz - z0), ref=x0 + w)
    v.dv(x - 18, z0, z0 + h, mm(h), ref=x0 + w)
    right = x + (w + 12) * k + 6
    v.dv(right, z0, cz - t.ESTOP_WINDOW_H / 2, mm(cz - t.ESTOP_WINDOW_H / 2 - z0), ref=(x0, b), right=True)
    v.dv(right, cz - t.ESTOP_WINDOW_H / 2, cz + t.ESTOP_WINDOW_H / 2, mm(t.ESTOP_WINDOW_H), ref=b, right=True)
    for p, q in ((z0, g0), (g0, g1)):
        v.dv(right + 11, p, q, mm(q - p), ref=(x0, f0), right=True, fs=5.8)
    WS.column(v, right + 24, [
        (holes[-1] - 24, hz + 24, f"4× {fmt_dia(t.M6006_HOLE_D)} THRU, each with 4 pilot\nholes on {fmt_mm(t.M6006_SCREW_P)} centers\n(#10 × 1in screws)", C_OUT),
        (x0 + 20, t.EP_FASCIA_SCREW_Z[1], f"Ø3mm pilots in this edge, mid-ply,\n{' and '.join(fmt_mm(q - z0) for q in t.EP_FASCIA_SCREW_Z)} up; countersunk\n{fmt_dia(t.WS8_D + 0.3)} holes at the same heights,\n{fmt_mm(D.T18 / 2)} from the other edge", GREY)], fs=6)


def lip(s, x, y):
    k, z0, tall = 1 / 6, D.Z0, t.EP_LIP_TOP_R - D.Z0
    v = s.view(x, y, 150 * k, (tall + 10) * k, k, t.EP_FACE_YD - 10, z0 - 5, None, look="left", shop="far lip")
    s.title(x + 13, y + tall * k + 13, "FAR SIDE LIP (1:6)")
    v.see(["lip-r"], fasteners=False, mono=True)
    fr = t.EP_FACE_YD + em.EP_LIP_D
    f0, f1 = em.EP_FASCIA_Z0 - t.EP_FASCIA_CLR, em.EP_FASCIA_Z0 + em.EP_FASCIA_H + t.EP_FASCIA_CLR
    v.dh(t.EP_FACE_YD, fr, y - 6, mm(em.EP_LIP_D), ref=z0, above=False)
    n0, n1 = t.BV05_Z - em.EP_LIP_VALVE_NOTCH_HALF, t.BV05_Z + em.EP_LIP_VALVE_NOTCH_HALF
    stops = [z0, n0, n1, f0, f1, D.XM_Z0, D.XM_Z0 + D.XM_H, t.FAN_XM_Z0, t.EP_LIP_TOP_R]
    for a, b in zip(stops, stops[1:]):
        v.dv(x + 36, a, b, mm(b - a), ref=fr, right=True, fs=5.6)
    v.dv(x - 6, z0, t.EP_LIP_TOP_R, mm(tall), ref=t.EP_FACE_YD)
    WS.column(v, x + 54, [
        (D.FACE - D.T18 - 4, f0 + 60, f"cut back {fmt_mm(D.T18)}\nwhere the\nfascia laps\nthis lip", PLYC),
        (fr - em.EP_LIP_VALVE_NOTCH_D, n0 + (n1 - n0) / 5, f"{fmt_mm(em.EP_LIP_VALVE_NOTCH_D)} deep\nrelief (BV-05\nhandle)", PLYC),
        (fr, t.FAN_XM_Z0 + 20, "rebate for the\nfan converters'\ncross-member,\nsame depth\n(Sheet 11)", PLYC),
        (fr, D.XM_Z0 + D.XM_H / 6, f"rebate {fmt_mm(D.REBATE)} deep,\nMPPT cross-\nmember", PLYC)], fs=6)


def box_face(s, x, y, side):
    """The box's floor or top seen from above, wall at the bottom of the view; → rows for the position table."""
    k, bx, by, w, d = 1 / 1.8, D.ENC_X, t.IP65_ENCL_YD, t.IP65_ENCL_W, t.IP65_ENCL_D
    v = s.view(x, y, (w + 8) * k, (d + 8) * k, k, bx - 4, by - 4, None, look="top", shop=f"box {side}")
    s.title(x + w * k / 2, y + (d + 8) * k + 9, f"FUSE BOX {'FLOOR' if side == 'floor' else 'TOP'} — FROM ABOVE (1:1.8)")
    v.rect(bx, by, w, d, fc="white", ec=C_OUT, lw=1.0)
    v.line([bx, bx + w], [t.IP65_PLATE_YD] * 2, lw=0.6, ls=(0, (4, 2)))
    got = sorted(((n, *g[1:]) for n, g in em.EP_GLANDS.items() if g[0] == side), key=lambda g: (g[2], g[3]))
    rows = []
    for i, (name, size, gx, gy) in enumerate(got, 1):
        body, nut, _ = em.GLAND_SIZE[size]
        tag = f"{'F' if side == 'floor' else 'T'}{i}"
        v.circle(gx, gy, nut, fc="none", ec="#888888", lw=0.5, ls=(0, (3, 1.5)))
        v.circle(gx, gy, body, fc="white", ec=C_OUT, lw=0.8)
        v.text(gx, gy, tag, fs=6, bold=True, ha="center", va="center")
        s.given.setdefault((v, ("h", 0)), set()).add(gx)
        s.given.setdefault((v, ("v", 1)), set()).add(gy)
        rows.append([tag, name.replace("-", "−"), f"{size}in", mm(gx - bx), mm(gy - by)])
    v.dh(bx, bx + w, y - 5, mm(w), ref=by, above=False)
    v.dv(x - 5, by, by + d, mm(d), ref=bx)
    return rows


def box_back(s, x, y):
    k, bx, bz, w, h = 1 / 3, D.ENC_X, t.IP65_ENCL_Z0, t.IP65_ENCL_W, t.IP65_ENCL_H
    v = s.view(x, y, (w + 12) * k, (h + 12) * k, k, bx + w + 6, bz - 6, None, look="near", shop="box back")
    s.title(x + w * k / 2, y + h * k + 10, "FUSE BOX BACK (1:3)")
    v.rect(bx, bz, w, h, fc="white", ec=C_OUT, lw=1.0)
    for hx, hz in t.IP65_SCREWS:
        v.circle(hx, hz, t.IP65_WASHER_OD / 2, fc="none", ec="#888888", lw=0.5, ls=(0, (3, 1.5)))
        v.circle(hx, hz, 3.3, fc="white", ec=C_OUT, lw=0.8)
    xs = sorted({q[0] for q in t.IP65_SCREWS}, reverse=True)
    chain(v, [bx + w, *xs, bx], y - 5, bz, above=False)
    for sx, wx, edge, right in ((xs[0], x - 5, bx + w, False), (xs[1], x + (w + 12) * k + 3, bx, True)):
        zs = sorted(q[1] for q in t.IP65_SCREWS if q[0] == sx)
        for a, b in zip([bz, *zs], [*zs, bz + h]):
            v.dv(wx, a, b, mm(b - a), ref=edge, right=right)
    v.lead(xs[1], zs[1], x + 108, y + 52, "4× Ø6.6 THRU into the\nbackboard's tee-nuts;\nseal round each", fs=6)


def pieces(s, x, y):
    k = 1 / 2.5
    bx, bz, w, h = t.CONTACTOR_BLOCK
    v = s.view(x, y, (w + 8) * k, (h + 8) * k, k, bx + w + 4, bz - 4, None, look="near", shop="contactor block")
    s.title(x + w * k / 2, y + h * k + 17, "CONTACTOR BLOCK (1:2.5)")
    v.see(["block"], fasteners=False, mono=True)
    xs, zs = sorted({q[0] for q in t.CONTACTOR_HOLES}, reverse=True), sorted({q[1] for q in t.CONTACTOR_HOLES})
    chain(v, [bx + w, *xs, bx], y + h * k + 7, bz + h)
    for a, b in zip([bz, *zs], [*zs, bz + h]):
        v.dv(x - 5, a, b, mm(b - a), ref=bx + w, fs=5.8)
    sx, sz = sorted({q[0] for q in t.CONTACTOR_BLOCK_SCREWS}, reverse=True), sorted({q[1] for q in t.CONTACTOR_BLOCK_SCREWS})
    for q in t.CONTACTOR_BLOCK_SCREWS:
        v.circle(*q, 1.7, fc="white", ec=C_OUT, lw=0.6, ls=(0, (2, 1)))
    chain(v, [bx + w, *sx, bx], y - 5, bz, above=False)
    for a, b in zip([bz, *sz], [*sz, bz + h]):
        v.dv(x + (w + 8) * k + 5, a, b, mm(b - a), ref=bx, right=True, fs=5.8)

    x += 78
    sx0, sx1, sy0, sy1 = t.BA_SHELF_FUSE_SLOT
    v = s.view(x, y - 20, (t.BA_PACK_W + 8) * k, (t.BA_D + 8) * k, k, t.BA_X - 4, t.EP_FACE_YD - 4, None, look="top", shop="battery shelf")
    s.title(x + t.BA_PACK_W * k / 2, y - 20 + t.BA_D * k + 17, "BATTERY SHELF — TOP (1:2.5)")
    v.see(["shelf"], fasteners=False, mono=True)
    chain(v, [t.BA_X, sx0, sx1, t.BA_X + t.BA_PACK_W], y - 20 + (t.BA_D + 8) * k + 4, t.EP_FACE_YD + t.BA_D)
    for a, b in zip([t.EP_FACE_YD, sy0, sy1], [sy0, sy1, t.EP_FACE_YD + t.BA_D]):
        v.dv(x - 5, a, b, mm(b - a), ref=t.BA_X)
    v.text((sx0 + sx1) / 2, (sy0 + sy1) / 2, "slot over\nthe main\nfuse", fs=5.8, ha="center", va="center")


def details(s, x, y):
    """The box corner, the contactor foot and a switch screw, cut through the fastener."""
    hx, hz = t.IP65_SCREWS[0]
    v = s.view(x, y, 48, 34, 1, -4, hz - 17, None, look="left")
    s.title(x + 24, y + 37, "BOX CORNER (1:1)", fs=7)
    v.cut(hx, ["back", "box", "box-washer"], fasteners=False)
    VS.pins(v, "IP65 box screw", at=hx)
    v.lead(t.EP_FACE_YD + 2, hz - 8, x + 54, y + 7, f"{t.IP65_WASHER_N} washers Ø{t.IP65_WASHER_OD}\nbehind, 1 in front", fs=6)
    v.lead(4, hz - 9, x + 54, y + 18, "M6 tee-nut, set\nfrom the back", fs=6)
    hx, hz = t.CONTACTOR_HOLES[0]
    y2 = y - 52
    v = s.view(x, y2, 56, 34, 1, -4, hz - 17, None, look="left")
    s.title(x + 28, y2 + 37, "CONTACTOR FOOT (1:1)", fs=7)
    v.cut(hx, ["back", "block"], fasteners=False)
    v.rect(t.CONTACTOR_YD, hz - 12, t.CONTACTOR_FOOT_T, 24, fc="#C42B1C", ec=C_OUT, lw=0.8)
    VS.pins(v, "Contactor screw", at=hx)
    v.lead(t.EP_FACE_YD - 2, hz, x + 62, y2 + 10, f"{fmt_mm(t.CONTACTOR_TIP_RELIEF)} relief, Ø8,\nin the backboard", fs=6)
    v.lead(t.CONTACTOR_YD + 3, hz + 9, x + 62, y2 + 28, f"foot {fmt_mm(t.CONTACTOR_FOOT_T)}, assumed:\nmeasure", fs=6)
    hx, hz, _ = em.EP_FASCIA_HOLES[0]
    hx, hz = hx - t.M6006_SCREW_P / 2, hz + t.M6006_SCREW_P / 2
    y3 = y2 - 52
    v = s.view(x, y3, 56, 34, 1, D.FACE - 26, hz - 17, None, look="left")
    s.title(x + 28, y3 + 37, "SWITCH SCREW (1:1)", fs=7)
    v.cut(hx, ["fascia"], fasteners=False)
    v.rect(D.FACE, hz - 12, t.M6006_FLANGE_T, 21, fc="#D43A2F", ec=C_OUT, lw=0.8)
    VS.pins(v, "Switch screw", at=hx)
    v.lead(D.FACE + 6, hz + 7, x + 62, y3 + 28, f"switch flange {fmt_mm(t.M6006_FLANGE_T)},\nassumed: measure", fs=6)
    v.lead(D.FACE + 14, hz, x + 62, y3 + 10, "#10 × 1in pan-head\nwood screw", fs=6)


def sheet10():
    parts, J = D.panel()
    s = Sheet(10, "MAIN PANEL — BOARDS, FUSE BOX DRILLING AND FIXINGS", "AS MARKED", parts, J)
    fascia(s, 44, 281)
    lip(s, 294, 100)
    pieces(s, 44, 170)
    box_back(s, 44, 74)
    rows = box_face(s, 380, 326, "floor")
    rows += box_face(s, 380, 217, "top")
    s.table(380, 200, [0, 12, 44, 60, 98], ["HOLE", "CABLE", "GLAND", "FROM DOOR-SIDE EDGE", "FROM BACK"], rows, pitch=4.35, fs=5.8, w=124)
    details(s, 194, 200)
    s.notes(["NOTES",
             f"1. All 18mm plywood from the chem-shelf sheet (Plywood Cut Sheets). The fascia goes on last, its switches wired: 2 #8 × 2in from the room into the far lip, 2 through the splash wall from under the chem shelf.",
             "2. FASCIA OFF OR FUSE BOX OPEN: MAKE THE PANEL DEAD FIRST and check with a meter, Electrical Report §7.7. Switch 1 or an E-stop alone leaves the battery side of the contactor live.",
             f"3. Only 3mm of plywood is left between a switch screw and its {fmt_dia(t.M6006_HOLE_D)} hole: drill a pilot for each.",
             "Every hole in the boards and lips: Sheets 13 and 14."],
            ["BEFORE DRILLING",
             "4. Measure the glands (body and nut), the switch flange, the contactor's foot and the box's back plate: these sizes are not published (Build Checkpoints §4).",
             "5. Gland positions run from the box's edge nearer the cargo doors and from its back; the solid circle is the gland's body, the dashed one its nut inside.",
             f"6. Set the tee-nuts in the backboard and the contactor block, and screw the block on from behind, before the board is hung.",
             f"7. Fit all {len(em.EP_GLANDS)} glands in the empty box on the bench: a deep socket on the body outside, long-nose pliers on the nut inside. With the fascia and cross-member off, pull the cables in and tighten the caps, back row first."])
    return s


SHEETS = {"electrical-sheet10.png": sheet10}
