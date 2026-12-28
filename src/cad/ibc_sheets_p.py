# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_sheets_p.py — the IBC frame's plate fabrication schedule: every plate as defined in ibc_def.py, seen face on."""
import functools

import ibc_def as D
import ibc_frame_cutlist as cl
import ibc_layout as A
import ibc_notes as N
import kernel as K
import sheet as S
import tbs_constants as t
from ibc_sheets_a import BX, FX, GREY, SQ, YF, YN
from part import PLY, Part, thick
from tbs_constants import C_DIM
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

G, M12 = cl.geometry(), f"{fmt_dia(cl.HOLE_CLR)} (M12)"
ANGLE, SIDE_ANGLE = "1×1×3/16in angle", "1-1/4×1-1/4×3/16in angle"
UP = t.IBC_BC_CLEAT_T + t.IBC_FRONT_BAR_W                     # an L-cleat's front plate, its underside to the bar's top
SCREW_Z = t.IBC_FRONT_BAR_W / 2
LEG, SIDE_LEG = t.STEEL_ANGLE_LEG, t.SIDE_ANGLE_LEG


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC, MONO = 3, "IBC SUPPORT FRAME", "TBS-001", True


@functools.cache
def parts():
    P, J = D.build(False, with_boards=True)
    cx, y0, _ = D.FEET["nf"]
    ply = K.box(cx - 90, y0 - 10, -t.CONTAINER_FLOOR_PLY_T, 180, 130, t.CONTAINER_FLOOR_PLY_T)
    at = [j.at for j in J if j.name == "Foot bolt nf"]
    P.append(Part("floor", "Container floor ply", K.cut(ply, *(K.rod((x, y, 1), (0, 0, -1), t.FLOOR_RELIEF_D / 2, t.FLOOR_RELIEF_DEPTH + 1) for x, y, _ in at)), "plywood", "", PLY, make="context"))
    P.append(Part("ribbon", "Ribbon cross-beam", K.box(0, 0, 0, G["ribbon_L"], *cl.RIBBON_BAR), "steel", "", D.ST))
    return P, J


def count(prefix):
    return sum(p.key.startswith(prefix) for p in parts()[0])


def plate(s, x, y, n, name, sub):
    s.title(x, y, f"PLATE {n} — {name}", ha="left")
    s.text(x, y - 5, sub, fs=6.8, color=C_DIM)


def face(s, key, x, y, look, scale=1, pad=6, also=(), **k):
    """One part face on, its lower left corner at (x, y) on the page: → (view, its extents)."""
    v = s.view(0, 0, 10, 10, scale, 0, 0, look=look)
    a, b, c, d = v.ext(key)
    fig = v.ax
    fig.remove()
    w, h = (b - a) * scale, (d - c) * scale
    x0 = a - pad / scale if v.sx > 0 else b + pad / scale
    v = s.view(x - pad, y - pad, w + 2 * pad, h + 2 * pad, scale, x0, c - pad / scale, look=look, shop=None if s.MONO else f"{key} {look}")
    v.see([key, *also], fasteners=False, mono=True, lw=1.3)
    return v, (a, b, c, d)


def holes(v, h, *names):
    """Center marks on the named joints' holes."""
    for j in v.s.js:
        if any(j.name.startswith(q) for q in names):
            v.cross(j.at[v.look[0]], j.at[v.look[2]], h)


def bar(s, x, y):
    s.scale_bar(x, y, 100, 1, "SCALE 1:1")
    for q, m in ((0, "0"), (50, "50"), (100, "100 mm")):
        s.text(x + q, y + 5, m, fs=6.2, ha="center")


def sheet1():
    P, J = parts()
    s = Sheet(1, "PLATE FABRICATION SCHEDULE — STRUCTURAL PLATES", "1:1 — verify vs the 100 mm scale bar; dims in mm", P, J)
    top = 400
    plate(s, 30, top, 1, "IBC FLOOR FOOT", f"A36 · {fmt_stock(D.FT)} · ×{count('foot-')} (2 back + 2 front-offset)")
    v, (a, b, c, d) = face(s, "foot-fb", 48, 210, "top")
    v.hidden("up-fb")
    dx, cx = t.IBC_FRONT_FOOT_DX, (a + b) / 2
    v.poly([(cx - dx + q * SQ / 2, d - e) for q, e in ((-1, 0), (1, 0), (1, SQ), (-1, SQ))], fc="none", lw=0.8, ls=(0, (1.5, 1.5)), zorder=8)
    holes(v, 11, "Foot bolt fb")
    r = D.FEET["fb"][2]
    v.lead(cx + SQ / 2, d - 38, 162, 254, "BACK ×2\nupright\n(dashed)", fs=6.2)
    v.lead(cx - dx - SQ / 2, d - 38, 84, 254, "FRONT ×2\nupright\n(dotted)", ha="right", fs=6.2)
    v.dh(cx - dx, cx, 319, fmt_mm(dx), ref=d)
    v.dh(a, b, 330, fmt_stock(b - a), ref=d)
    v.dv(210, c, d, fmt_stock(d - c), ref=b, right=True)
    p = t.IBC_FOOT_BOLT_PCD / 2
    v.dh(a, cx - p, 202, fmt_mm(round(cx - p - a, 1)), ref=(c, r), above=False)
    v.dh(cx - p, cx + p, 202, fmt_mm(2 * p), ref=r, above=False)
    v.dv(40, c, r, fmt_mm(r - c), ref=a)
    s.text(124, 342, "TOTE SIDE (upright outer face)", fs=6.4, ha="center", color=C_DIM)
    s.text(124, 192, "CORRIDOR-SIDE TAB — plan, FAR column (near = mirror)", fs=6.4, ha="center", color=C_DIM)
    s.text(48, 378, f"2× {M12}, {fmt_mm(2 * p)} apart, {fmt_mm(t.IBC_FOOT_BOLT_EDGE)} from the corridor edge\n"
           f"upright flush with the tote-side edge\nBACK ×2: upright @ X CL\nFRONT ×2: {fmt_mm(dx)} to tray", fs=6.8)
    plate(s, 244, top, 2, "WALL-HANGER BACKING", f"A36 · {fmt_stock(D.BP)} · ×{count('wh-back')} (exterior)")
    v, (a, b, c, d) = face(s, "wh-back-f-3", 268, 130, "far")
    holes(v, 11, "Wall-hanger bolt f-3")
    v.dh(a, b, 112, fmt_mm(b - a), ref=c, above=False)
    v.dh(a, D.WX, 122, fmt_mm(D.WX - a), ref=c + 18, above=False)
    lo, hi = D.wh_z(3)[:2]
    v.dv(340, c, d, fmt_mm(d - c), ref=b, right=True)
    v.dv(260, lo, hi, fmt_mm(hi - lo), ref=D.WX)
    v.dv(260, hi, d, fmt_mm(d - hi), ref=a)
    s.text(244, 379, f"2× {M12} — vertical CL,\n{fmt_mm(hi - lo)} apart, {fmt_mm(d - hi)} from each end\nWH wall through-bolts\n(hex heads OUTSIDE)", fs=6.8)
    plate(s, 372, top, 3, "WALL HANGER", f"A36 · {fmt_stock(D.HT)} inside plate + {fmt_in(D.LT)} L-cleat (W5, PLATE 7) · ×{count('wh-plate')}")
    v, (a, b, c, d) = face(s, "wh-plate-f-3", 390, 130, "far")
    v.hidden("wh-leg-f-3", "wh-fp-f-3")
    holes(v, 11, "Wall-hanger bolt f-3")
    v.dv(458, c, d, fmt_mm(d - c), ref=b, right=True)
    v.dh(a, b, 122, fmt_mm(b - a), ref=c, above=False)
    v.dv(382, lo, hi, fmt_mm(hi - lo), ref=D.WX)
    v.dv(382, hi, d, fmt_mm(d - hi), ref=a)
    v.dh(a, D.WX, 340, fmt_mm(D.WX - a), ref=hi)
    s.text(420, 351, "INSIDE-PLATE FACE", fs=7, ha="center", bold=True)
    s.text(420, 114, f"2× {fmt_dia(cl.HOLE_CLR)} (WH), in line with Plate 2's\nthrough the wall · cut from {fmt_in(D.HT)}\nplate, {fmt_mm(b - a)} wide · L-cleat dashed", fs=6.4, ha="center", color=C_DIM)
    v, (a, b, c, d) = face(s, "wh-fp-f-3", 478, 204, "right")
    holes(v, 5, "BC-W screw f-3")
    s.text(510, 273, "L-CLEAT FRONT-PLATE FACE", fs=7, ha="center", bold=True)
    s.text(510, 194, f"{t.IBC_BC_SCREW_N}× Ø{cl.SCREW_CLR:g} (BC-W) — #12-14 self-drillers\nL-cleat cut + drilled per PLATE 7 (Sheet 3)\n\nL plate end fillet-welded\nto the inside plate (W5)", fs=6.4, ha="center", color=C_DIM)
    bar(s, 48, 140)
    s.notes(N.PLATES_1)
    return s


def sheet2():
    P, J = parts()
    s = Sheet(2, "PLATE FABRICATION SCHEDULE — ANGLE BRACKETS", "1:1 — verify vs the 100 mm scale bar; dims in mm", P, J)
    s.MONO, s.HATCHED = False, True
    top = 392
    fpL = cl.CLEAT_FP_LEN_C
    plate(s, 30, top, 4, "BAR-END L-CLEAT (BC-C)", f"A36 {fmt_in(D.LT)} plate L · leg {fmt_mm(t.IBC_BC_CLEAT_LEN)} + front plate {fmt_mm(fpL)} · ×{count('bc-leg')}")
    s.text(30, 378, f"bar {N.BAR_STOCK} drops into the L;\n{t.IBC_BC_SCREW_N}× 15/64in (Ø{cl.SCREW_CLR:.1f}, #12 clearance) in the front plate, bar mid-height;\n"
           f"{t.IBC_BU_N}× more on the upright, through the {fmt_in(D.PK)} packer too (BC-U, #12-14 × {fmt_in(t.IBC_BU_SCREW_L)})", fs=6.8)
    z3, y1 = D.bar_z(3), YN - cl.SCREW_YD_C[0]
    e = s.view(52, 262, 56, 76, 1, D.BAR_X - 20, z3 - 15, "END SECTION")
    e.cut(y1, only=("bc-leg-n-3", "bc-fp-n-3", "bar-n-3"))
    e.text(D.BAR_X + 13, z3 + 13, "BAR", fs=6.4)
    e.dh(D.BAR_X - D.LT, D.BAR_X + D.BAR_D, 262, fmt_mm(D.LT + D.BAR_D), ref=z3 - D.LT, above=False)
    e.lead(D.BAR_X - D.LT - 6, z3 + 24, 46, 268, "#12-14 × ¾in\nself-driller\n(BC-C)", ha="right")
    v, (a, b, c, d) = face(s, "bc-fp-n-3", 142, 272, "right")
    holes(v, 5, "BC-C screw n-3", "BC-U screw n-3")
    v.line([YN, YN], [c, d], lw=0.8, ls=(0, (4, 2)))
    u, w = (YN + o for o in cl.SCREW_YD_U)
    v.dh(b, w, 335, fmt_mm(round(b - w, 1)), ref=d - 8)
    v.dh(w, u, 335, fmt_mm(t.IBC_BU_PITCH_YD), ref=d - 8)
    rows = [z3 + o for o in cl.SCREW_Z_U]
    for lo, hi in zip([c] + rows, rows):
        v.dv(134, lo, hi, fmt_mm(round(hi - lo, 1)), ref=w)
    v.dh(b, a, 357, fmt_mm(fpL), ref=d)
    v.dh(b, YN, 346, fmt_stock(SQ), ref=d)
    y2 = YN - cl.SCREW_YD_C[1]
    v.dh(b, y1, 262, fmt_mm(b - y1), ref=z3 + SCREW_Z, above=False)
    v.dh(y1, y2, 262, fmt_mm(y1 - y2), ref=z3 + SCREW_Z, above=False)
    v.dv(306, c, d, fmt_mm(d - c), ref=a, right=True)
    v.dv(292, z3, z3 + SCREW_Z, fmt_mm(SCREW_Z), ref=(a, y2), right=True)
    s.text(212, 252, "front plate — face; left of the dashed line it laps the upright", fs=6.4, ha="center", color=C_DIM)
    q = s.view(52, 96, 56, 152, 1, D.BAR_X - 20, y2 - 28, None, look="top")
    q.cut(z3 + SCREW_Z + 0.01, only=("bc-fp-n-3", "bar-n-3", "up-nf", "bc-pk-n-3"))
    q.text(FX + 14, YN + 26, "upright", fs=6.4, rotation=90)
    s.text(116, 226, "PLAN (top-down), NEAR column (far column = mirror) —\nthe front plate laps the upright face over the ¼in packer;\n"
           f"{t.IBC_BU_N} self-drillers into the upright, {t.IBC_BC_SCREW_N} into the bar's front wall, none through it", fs=6.4, color=C_DIM)
    zc = A.SHIRT_CLEAT_Z[1] + A.SHIRT_CLEAT_H / 2
    plate(s, 340, top, 5, "REAR-PANEL TAB", f"{ANGLE} · {fmt_mm(cl.REAR_BRK_H)} long · ×{count('rpb')}")
    s.text(340, 378, f"1× {fmt_dia(t.SMS14_CLR_D)} (#14) — RP1 screw into the rear panel; {fmt_mm(D.RP1_DOWN)} from the\ntab top, centered on the leg; {ANGLE} stock", fs=6.8)
    x, y = BX + A.EQT, YN + SQ
    e = s.view(362, 296, 42, 42, 1, x - 8, y - 8, "END SECTION", look="top", shop="plate 5 end")
    e.cut(zc + 15, only=("rpb-n-2",), fasteners=False)
    e.dh(x, x + LEG, 294, fmt_in(LEG), ref=y, above=False)
    e.dv(358, y, y + LEG, fmt_in(LEG), ref=x)
    s.text(384, 282, "weld leg (lower) — fillet to post (W7)", fs=6.4, ha="center", color=C_DIM)
    v, (a, b, c, d) = face(s, "rpb-n-2", 456, 284, "left")
    holes(v, 7, "RP1 screw n-2")
    v.dv(496, c, d, fmt_mm(d - c), ref=b, right=True)
    v.dh(a, a + LEG / 2, 350, fmt_in(LEG / 2), ref=(d - D.RP1_DOWN, d))
    v.dh(a, b, 359, fmt_stock(LEG), ref=d)
    v.dv(448, d - D.RP1_DOWN, d, fmt_mm(D.RP1_DOWN), ref=(a + LEG / 2, a))
    s.text(469, 278, "TAB face", fs=6.4, ha="center", color=C_DIM)
    plate(s, 250, 240 - 10, 6, "SIDE-PANEL L-BRACKET", f"{SIDE_ANGLE} · {fmt_mm(cl.SIDE_BRK_H)} long · ×{G['n_side_brk']}")
    s.text(250, 216, f"1× {fmt_dia(N.PRUN_HOLE_D)} + 90° csk (M6 flat-head) — SP1 board fixing, mid-length, {fmt_mm(t.SP1_HOLE_IN)} from the heel; {SIDE_ANGLE} stock\n"
           f"screw leg: 2× ¼in flat-head thread-cutting (SP2, drilled in place)", fs=6.8)
    x, y, z = D.SP_X, YN - t.STEEL_ANGLE_T, D.SP_Z
    h = cl.SIDE_BRK_H
    e = s.view(262, 132, 42, 42, 1, x - 8, y - 8, "END SECTION", look="top", shop="plate 6 end")
    e.cut(z + h / 2 - 3, only=("sp-angle",), fasteners=False)
    e.dh(x, x + SIDE_LEG, 130, fmt_in(SIDE_LEG), ref=y, above=False)
    e.dv(258, y, y + SIDE_LEG, fmt_in(SIDE_LEG), ref=x)
    v, (a, b, c, d) = face(s, "sp-angle", 344, 126, "far")
    holes(v, 6, "SP1")
    v.dv(334, c, d, fmt_mm(d - c), ref=a)
    v.dh(x, x + t.SP1_HOLE_IN, 122, fmt_mm(t.SP1_HOLE_IN), ref=c, above=False)
    v.dv(384, c, z, fmt_mm(z - c), ref=(b, x + t.SP1_HOLE_IN), right=True)
    s.text(357, 113, "landing (drilled)\nleg — face", fs=6.4, ha="center", color=C_DIM)
    v, (a, b, c, d) = face(s, "sp-angle", 424, 126, "left")
    holes(v, 6, "SP2")
    v.dv(414, c, d, fmt_mm(d - c), ref=a)
    m, q = y + (t.STEEL_ANGLE_T + SIDE_LEG) / 2, (z - h / 4, z + h / 4)
    v.dv(419, c, q[0], fmt_mm(h / 4), ref=(a, m))
    v.dv(419, *q, fmt_mm(h / 2), ref=(a, m))
    v.dh(y, m, 122, fmt_mm(m - y), ref=(c, q[0]), above=False)
    v.lead(y + (t.STEEL_ANGLE_T + SIDE_LEG) / 2 + 4, z + h / 4 + 3, 466, 176, f"2× {fmt_dia(t.SP2_CLEAR_D)} (F) + 82° csk to\n{fmt_dia(t.SP2_SCREW_HEAD_D)} (SP2), {fmt_mm(h / 4)} from each\n"
           f"end, {fmt_mm((t.STEEL_ANGLE_T + SIDE_LEG) / 2)} from the heel;\n#1 pilot on through the post\nwall — drilled in place", va="top")
    s.text(437, 113, "screw leg — face", fs=6.4, ha="center", color=C_DIM)
    bar(s, 125, 110)
    s.notes(N.PLATES_2)
    return s


def sheet3():
    P, J = parts()
    s = Sheet(3, "PLATE FABRICATION SCHEDULE — WALL L-CLEAT, SUB-PLATE, RIBBON BEAM, END-WALL D-RING PLATES", "1:1 — verify vs the 100 mm scale bar (sub-plate 1:2, anchor section 1.5:1); dims in mm", P, J)
    s.MONO, s.HATCHED = False, True
    top = 398
    z3 = D.bar_z(3)
    plate(s, 30, top, 7, "WALL-END L-CLEAT (BC-W)", f"A36 {fmt_in(D.LT)} plate L · {fmt_mm(cl.CLEAT_LEN_W)} long · ×{count('wh-fp')}")
    s.text(30, 384, f"{t.IBC_BC_SCREW_N}× Ø{cl.SCREW_CLR:g} (BC-W) — #12-14 self-drillers through the front plate into\nthe bar's front wall only; the L starts at the {fmt_in(cl.HANGER_T)} inside plate's face,\nfillet-welded to it (W5, PLATE 3)", fs=6.8)
    y = t.C_WID - D.HT
    e = s.view(44, 278, 50, 76, 1, D.BAR_X - D.LT - 8, z3 - D.LT - 8, "END SECTION", shop="plate 7 end")
    e.cut(y - cl.CLEAT_LEN_W + 5, only=("wh-leg-f-3", "wh-fp-f-3"), fasteners=False)
    e.dh(D.BAR_X - D.LT, D.BAR_X + D.BAR_D, 280, fmt_mm(D.LT + D.BAR_D), ref=z3 - D.LT, above=False)
    e.dv(42, z3 - D.LT, z3 + D.BAR_H, fmt_mm(UP), ref=D.BAR_X - D.LT)
    e.lead(D.BAR_X + 16, z3, 90, 310, f"{fmt_stock(D.LT)}\nTHK")
    v, (a, b, c, d) = face(s, "wh-fp-f-3", 142, 286, "right")
    holes(v, 5, "BC-W screw f-3")
    y1, y2 = (y - q for q in cl.SCREW_YD_W)
    zs = z3 + SCREW_Z
    v.dh(b, a, 353, fmt_mm(b - a), ref=d)
    v.dh(b, y1, 278, fmt_mm(b - y1), ref=zs, above=False)
    v.dh(b, y2, 268, fmt_mm(b - y2), ref=zs, above=False)
    v.dv(216, c, zs, fmt_mm(zs - c), ref=(a, y2), right=True)
    s.text(174, 258, "FRONT-PLATE FACE (plate end left)", fs=6.4, ha="center", color=C_DIM)
    w, th = cl.RIBBON_BAR
    plate(s, 244, top, 9, "RIBBON CROSS-BEAM", f"A36 {w}×{th}mm flat bar · {fmt_mm(G['ribbon_L'])} long · ×{G['n_ribbon']}")
    s.text(244, 384, f"plain bar — no holes; square-cut both ends\nbutts between the right-walkway long beams' inner faces;\nthe ribbon lines rest on it; welded W6 both ends;\ntops at Z{fmt_num(A.RIBBON_SUP_TOPS[0])}, the one at Yd{fmt_num(A.RIBBON_SUP_YD[-1])} at Z{fmt_num(A.RIBBON_SUP_TOPS[-1])}", fs=6.8)
    v, (a, b, c, d) = face(s, "ribbon", 250, 318, "top")
    v.dh(a, b, 353, fmt_mm(b - a), ref=d)
    v.dv(242, c, d, fmt_mm(d - c), ref=a)
    s.text(321, 314, "FACE (plan)", fs=6.4, ha="center", color=C_DIM)
    v, (a, b, c, d) = face(s, "ribbon", 250, 292, "far")
    v.lead(b, d / 2, 404, 300, f"{th}mm THK")
    s.text(321, 288, "EDGE", fs=6.4, ha="center", color=C_DIM)
    cx, _, by = D.FEET["nf"]
    bx = cx + t.IBC_FOOT_BOLT_PCD / 2
    plate(s, 430, top, 8, "FA2 ANCHOR SECTION", f"section through one tapped hole · 1.5:1 · ×{len(G['foot_bolts'])} holes")
    s.text(430, 384, f"{fmt_dia(t.FLOOR_RELIEF_D)} × {fmt_mm(t.FLOOR_RELIEF_DEPTH)} RELIEF drilled in the floor ply under\neach tapped hole BEFORE the plate is laid — the FA2\n"
           f"M12×{t.FLOOR_BOLT_L} runs on through the plate's thread into it", fs=6.8)
    k = 1.5
    v = s.view(440, 262, 88, 100, k, bx - 32, -t.CONTAINER_FLOOR_PLY_T - 4, None, look="far")
    v.cut(by, only=("floor", "sub", "foot-nf"))
    seat = D.BASE + thick(D.SPLIT)
    tip = seat - t.FLOOR_BOLT_L
    v.dv(434, tip, seat, fmt_mm(t.FLOOR_BOLT_L), ref=bx - 6)
    v.dv(474, -t.FLOOR_RELIEF_DEPTH, 0, fmt_mm(t.FLOOR_RELIEF_DEPTH), ref=bx - 7, right=False, shift=-4, lbl_bg=True)
    v.dh(bx - t.FLOOR_RELIEF_D / 2, bx + t.FLOOR_RELIEF_D / 2, 258, fmt_dia(t.FLOOR_RELIEF_D), ref=-t.FLOOR_RELIEF_DEPTH, above=False)
    v.lead(bx + 9, D.BASE + 1.5, 520, 362, "split washer")
    v.lead(bx + 22, D.PT + 8, 532, 340, f"FOOT PLATE\n{fmt_stock(D.FT)}\n(PLATE 1)")
    v.lead(bx + 25, D.PT / 2, 532, 318, f"SUB-PLATE\n{fmt_stock(D.PT)},\nM12×1.75\nTAPPED")
    v.lead(bx + 24, -18, 532, 294, f"FLOOR PLY\n{fmt_mm(t.CONTAINER_FLOOR_PLY_T)}")
    v.lead(bx + 5, tip + 2, 532, 272, f"M12×{t.FLOOR_BOLT_L} tail\n{fmt_mm(round(-tip, 1))} into\nthe RELIEF")
    L, wd, th = G["sub_plate"]
    plate(s, 30, 248, 8, "FLOOR-ANCHOR SUB-PLATE (STRONGBACK)", f"A36 · {fmt_stock(th)} · {fmt_num(L)}×{fmt_num(wd)}mm · ×{count('sub')} · 1:2")
    k = 1 / 2
    v, (a, b, c, d) = face(s, "sub", 62, 86, "top", k)
    holes(v, 12, "Foot bolt")
    xs = sorted({round(q[0], 2) for q in G["foot_bolts"]})
    ys = sorted({round(q[1], 2) for q in G["foot_bolts"]})
    for q, py in zip(xs, (79, 71, 63, 55)):
        v.dh(a, a + q, py, fmt_mm(q), ref=(c, c + ys[0]), above=False)
    v.dh(a, b, 47, fmt_mm(b - a), ref=c, above=False)
    v.dv(52, c, c + ys[0], fmt_mm(ys[0]), ref=(a, a + xs[0]))
    v.dv(42, c, c + ys[1], fmt_mm(ys[1]), ref=(a, a + xs[0]))
    v.dv(380, c, d, fmt_mm(d - c), ref=b, right=True)
    v.lead(a + xs[1] + 5, c + ys[1] + 5, 176, 210, f"{len(G['foot_bolts'])}× M12×1.75 TAPPED (FA2) —\n2 per foot, {fmt_mm(t.IBC_FOOT_BOLT_PCD)} pitch")
    v.text(a + 45, (c + d) / 2, "FRONT\n(tray end)", fs=6.4, color=C_DIM)
    v.text(b - 45, (c + d) / 2, "BACK\n(sealed end)", fs=6.4, color=C_DIM)
    v.text((a + b) / 2, d - 12, "FAR-COLUMN EDGE", fs=6.4, color=C_DIM)
    v.text((a + b) / 2, c + 12, "NEAR-COLUMN EDGE (datum)", fs=6.4, color=C_DIM)
    plate(s, 408, 248, 10, "END-WALL D-RING PLATES", f"inside A36 {fmt_in(t.IBC_ENDWALL_PLATE_W)} × {fmt_in(t.IBC_ENDWALL_PLATE_T)} bar · backing {fmt_in(t.IBC_ENDWALL_BACKING_T)} · ×{count('dr-plate')} each")
    v, (a, b, c, d) = face(s, "dr-plate-1", 424, 70, "right")
    v.hidden("dr-clip-1")
    holes(v, 9, "End-wall D-ring bolt 1")
    e0, dz, m = t.IBC_ENDWALL_PLATE_EDGE, t.IBC_ENDWALL_BOLT_DZ, (c + d) / 2
    v.dv(414, c, d, fmt_mm(d - c), ref=b)
    v.dv(470, m - dz, m + dz, fmt_mm(2 * dz), ref=(a + b) / 2, right=True)
    v.dv(470, c, c + e0, fmt_mm(e0), ref=a, right=True)
    v.dh(b, (a + b) / 2, 63, fmt_in((b - a) / 2), ref=(c, c + e0), above=False)
    v.dh(b, a, 55, fmt_in(b - a), ref=c, above=False)
    v.lead((a + b) / 2, m + t.LT_STAY_RING_BASE_L / 2, 408, 234, f"3028T31 clip, W4 ({fmt_in(t.LT_STAY_RING_BASE_L)} side along the plate)")
    s.text(443, 47, "INSIDE PLATE —\n2 holes on the CL", fs=6.4, ha="center", color=C_DIM)
    v, (a, b, c, d) = face(s, "dr-back-1", 486, 70, "right")
    holes(v, 9, "End-wall D-ring bolt 1")
    yd = t.IBC_ENDWALL_DRING_YDS[0]
    v.dv(554, c, c + e0, fmt_mm(e0), ref=(a, yd), right=True)
    v.dv(554, m - dz, m + dz, fmt_mm(2 * dz), ref=(a, yd), right=True)
    v.dh(yd, a, 63, fmt_mm(yd - a), ref=(c + e0, c), above=False)
    v.dh(b, a, 53, fmt_stock(b - a), ref=c, above=False)
    s.text(518, 230, "BACKING PLATE — corner-side\nedge at the right", fs=6.4, ha="center", color=C_DIM)
    bar(s, 252, 266)
    s.notes(N.PLATES_3)
    return s
