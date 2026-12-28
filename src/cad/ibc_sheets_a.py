# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_sheets_a.py — the IBC support frame's fabrication sheets, from ibc_def.py."""
import functools

import ibc_def as D
import ibc_frame_cutlist as cl
import ibc_layout as A
import ibc_notes as N
import kernel as K
import sheet as S
import tbs_constants as t
import tote_def as TD
from tbs_constants import C_CL, C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock

BROWN, GREY, ARM = "#8B7355", "#606060", "#6C747C"
YN, YF, SQ, FX, BX, TOP, BASE = D.YN, D.YF, D.S, D.FX, D.BX, D.TOP, D.BASE
Z1, Z2, Z3, Z4 = t.IBC_BAR_ZS
JUNCTION, STACK, TOTE_X = t.IBC_Z0_TOP, t.IBC_H_STK_1000, t.IBC_COL_X
BRACKET_Z = [z + A.SHIRT_CLEAT_H / 2 for z in A.SHIRT_CLEAT_Z]
TEK_L = t.FASTENERS["90822A536"]["L"]


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 9, "IBC SUPPORT FRAME", "TBS-001"


@functools.cache
def parts(pulled=False, totes=False, boards=False):
    P, J = D.build(pulled, with_boards=boards)
    ghost = TD.totes() if totes else []
    for q in ghost:                                         # the totes are the frame's surroundings: pale, so the steel reads first
        q.color = "#" + "".join(f"{255 - (255 - int(q.color[i:i + 2], 16)) // 2:02X}" for i in (1, 3, 5))
    return ghost + P, J


def teks(v, a0, a1):
    """The sub-plate's self-drillers seen from the side, evenly spread: their real places follow the surveyed cross-members."""
    n = max(3, round((a1 - a0) / 95))
    for i in range(n):
        x = a0 + (i + 0.5) * (a1 - a0) / n
        v.line([x, x], [D.PT, D.PT - TEK_L], lw=1.1, color="#3A3A42")
        v.poly([(x - 6, D.PT - TEK_L + 12), (x + 6, D.PT - TEK_L + 12), (x, D.PT - TEK_L)], fc="#3A3A42", ec="none", zorder=7)


def sheet1():
    P, J = parts(totes=True)
    s = Sheet(1, "FRONT ELEVATION — FRAME ASSEMBLY", "1:8 — VIEW ALONG X · walls and hangers cut at the wall-bolt line", P, J)
    v = s.view(126, 100, 308, 310, 1 / 8, 2413, -90, "FRONT ELEVATION — LOOKING +X TOWARD SEALED END (NEAR/PINHOLE WALL AT RIGHT, FAR WALL AT LEFT)", look="right")
    v.see(["IBC "], faint=True, fasteners=False, zorder=1)
    v.see(skip=("IBC ", "wall-", "arm", "cj-", "beam", "w8", "dr-", "w4e", "wh-back", "wh-sleeve", "wh-plate"), lw=0.6)
    v.cut(D.WX, only=("wall-n", "wall-f", "wh-back", "wh-plate", "wh-sleeve"), lw=0.5)
    teks(v, YN, YF)
    v.cl(1181, -75, 1181, TOP + 95)
    v.text(1181, TOP + 108, "CL", fs=6.2, color=C_CL, va="bottom")
    for y, z, q in ((1816, 1740, "IBC-2\n(BLUE, TOP FAR)"), (546, 1740, "IBC-1\n(BLUE, TOP NEAR)"), (1816, 720, "IBC-4\n(WASTE, BOT FAR)"), (546, 720, "IBC-3\n(BROWN, BOT NEAR)")):
        v.text(y, z, q, fs=7, color=GREY)
    # widths
    v.dh(t.IBC_FAR_Y + t.IBC_D, t.IBC_FAR_Y, 92, f"{t.IBC_D}mm  IBC DEPTH", ref=0)
    v.dh(YF, YN, 92, f"{N.CORRIDOR_W}mm\nCORRIDOR", ref=0, above=False)
    v.dh(YN, t.BLUE_IBC_Y, 92, f"{t.IBC_D}mm  IBC DEPTH", ref=0)
    v.dh(t.C_WID, 0, 80, f"{fmt_mm(t.C_WID)}  FRAME WIDTH (WALL-TO-WALL)", ref=0, above=False)
    v.dh(YN + SQ, YN, v.y + (TOP + 60 + 90) / 8, fmt_stock(SQ), ref=TOP)
    # heights
    v.dv(116, 0, JUNCTION, f"{fmt_mm(JUNCTION)} JUNCTION", ref=t.C_WID + 25)
    v.dv(105, 0, STACK, f"{fmt_mm(STACK)} 2x STACK\n(incl. 2 mats)", ref=t.C_WID + 25)
    v.dv(116, STACK, t.C_HGT, f"{fmt_mm(t.IBC_CEILING_CLEARANCE_MM)}\nCLEARANCE", ref=t.C_WID + 25)
    z0 = t.IBC_Z0_BOT
    v.dv(456, z0, z0 + t.IBC_PALLET_H, f"{t.IBC_PALLET_H}mm PALLET", ref=t.BLUE_IBC_Y, right=True)
    v.dv(456, z0 + t.IBC_PALLET_H, z0 + t.IBC_BOTTLE_TOP_Z, f"{t.IBC_BOTTLE_TOP_Z - t.IBC_PALLET_H}mm BOTTLE", ref=t.BLUE_IBC_Y, right=True)
    v.dv(444, z0 + t.IBC_H_1000 - t.IBC_CAGE_RAIL_W, z0 + t.IBC_H_1000, "", ref=t.BLUE_IBC_Y)
    s.text(448, v.y + (z0 + t.IBC_H_1000 - 12 + 90) / 8, f"{t.IBC_CAGE_RAIL_W}mm RAIL", fs=6.4, color=C_DIM, va="center")
    v.dv(444, z0, z0 + t.IBC_VALVE_Z, f"{t.IBC_VALVE_Z}mm VALVE CL", ref=t.BLUE_IBC_Y + 60, right=True)
    # right column: the near side, top tier
    x = 462
    v.lead(500, Z4 + 30, x, 392, f"FRONT RETAINING BARS (×{N.N_BAR}, 2/tier)\n{N.BAR_STOCK}\nRHS at IBC front ({fmt_mm(TOTE_X - FX)} gap),\nZ{Z1}/{Z2} + Z{Z3}/{Z4} — slide-stop\n+ weld-on ring lash points (top tier)", va="top")
    v.lead(D.HT + 30, Z4 + 5, x, 352, f"WALL HANGER (×{N.N_BAR}, 1/bar)\nL-cleat welded to the inside plate (W5),\nbar screwed in ({t.IBC_BC_SCREW_N}× #12-14, BC-W);\nthe inside + outside plates clamp the\nwall — 2× M12×{t.IBC_WH_BOLT_L} (WH), head out /\nnut in", va="top")
    v.lead(YN - 60, Z3 + 5, x, 306, f"BC-C CORRIDOR-END L-CLEAT (×{N.N_BAR})\n{fmt_in(D.LT)} plate L; its front plate laps\nthe upright's front face, {t.IBC_BU_N} screws into\nit after the totes are in (BC-U); bar drops\nin, {t.IBC_BC_SCREW_N} screws into the bar (BC-C) — see\nSheet 4 Det B / Plate 4", va="top")
    v.lead(YN + 25, 1330, x, 262, f"DEEP-BOX UPRIGHTS\n{N.RHS_IN} steel (front pair ×2;\nmatching back pair {fmt_mm(A.DEPTH)} behind)", va="top")
    v.lead(YN + 25, D.PT + 6, x, 150, f"FLOOR FOOT (FA2)\n{fmt_in(t.IBC_FOOT_PLATE)} × {fmt_in(t.IBC_FOOT_PLATE_D)} × {fmt_in(D.FT)} PLATE, {t.IBC_FOOT_BOLT_N}× M12 IN\nTHE CORRIDOR-SIDE TAB TO THE\nFLOOR-ANCHOR SUB-PLATE (FA1 →\ncross-members) (×4, one per leg)", va="top")
    v.lead(YN + 25, max(t.RWK_J6_BOLT_ZS), x, 186, "2× CJ BOLTS (walkway arm, not drawn)\n— see Sheet 5", va="top", color=ARM)
    # left column: the far side
    x = 92
    v.lead(1900, JUNCTION + 60, x, 306, f"UPPER TOTE BEARS ON THE\nLOWER TOTE CAGE THROUGH A\n{fmt_in(t.IBC_MAT_T)} FRICTION MAT\n(direct stack, no deck)", ha="right", color=BROWN)
    v.lead(t.IBC_FAR_Y + t.IBC_D - 20, t.IBC_H_1000 - 6, x, 238, f"CAGE TOP RAIL\n{t.IBC_CAGE_TUBE_D}mm Ø TUBE\nLASHING STRAP BEARS HERE", ha="right", color=GREY)
    v.lead(1816, z0 + t.IBC_VALVE_Z, x, 172, f"TOTE OUTLET\n(CAPPED)\n{t.IBC_VALVE_Z}mm above\nthe tote base", ha="right", color=GREY)
    v.lead(2240, 70, x, 146, f"PALLET BASE\n{t.IBC_PALLET_H}mm (STEEL/PLASTIC)\nFORK POCKETS", ha="right", color=BROWN)
    v.lead(YF - SQ - 40, BASE + 20, x, 122, f"FRONT BOTTOM RAIL (W9)\n{fmt_in(t.IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(t.IBC_FRONT_RAIL_H)} BAR, flush with the\nuprights' +X face, running BETWEEN\neach front foot's 2 bolts", ha="right")
    s.notes(N.FRONT)
    return s


def sheet2():
    P, J = parts(totes=True)
    s = Sheet(2, "SIDE ELEVATION — DEEP 4-LEG BOX (RESTRAINT)", "1:8 — VIEW ALONG Yd · DETAIL 1:2.5", P, J)
    v = s.view(150, 100, 208, 310, 1 / 8, 4275, -90, look="far")
    s.title(254, 422, "SIDE ELEVATION — LOOKING ALONG Yd FROM NEAR WALL")
    at = YN - cl.SCREW_YD_C[1]                              # through the near bars, at a screw of their corridor-end cleats
    v.see(["IBC "], faint=True, fasteners=False, zorder=1)
    v.see(skip=("IBC ", "wall-", "beam", "dr-", "w4e", "wh-", "lash", "w4", "w5"), past=at, lw=0.6)
    v.cut(at, only=("bar-n", "bc-leg-n", "bc-fp-n"), lw=0.6)
    v.hidden("rail-bot-y-f", "rpb-n", "cj-sleeve-n")
    teks(v, D.SUB_X0, D.SUB_X1)
    for z in (JUNCTION, 0):
        v.line([TOTE_X, TOTE_X + t.IBC_W], [z, z], lw=1.0)
    for z, q in ((1740, "TOP TIER\n(IBC-1 OR IBC-2)"), (640, "BOTTOM TIER\n(IBC-3 OR IBC-4)")):
        v.text(5560, z, q, fs=7, color=GREY)
    v.dh(FX, BX, 90, f"{fmt_mm(A.DEPTH)}  FRAME DEPTH", ref=0, above=False)
    v.dh(FX, BX + SQ, 78, f"{fmt_mm(A.DEPTH + SQ)} OVER THE UPRIGHTS", ref=0, above=False)
    v.dv(368, 0, JUNCTION, fmt_mm(JUNCTION), ref=5893, right=True)
    v.dv(368, JUNCTION, TOP, fmt_mm(TOP - JUNCTION), ref=(5893, BX + SQ), right=True)
    v.dv(380, 0, TOP, f"{TOP}mm TOTAL", ref=(5893, BX + SQ), right=True)
    x = 142
    v.lead(FX + 25, TOP, x, 402, "FRONT UPRIGHT\n(×2: near+far)", ha="right", color=C_DIM)
    v.lead(BX + 25, TOP, 262, 413, "BACK UPRIGHT (×2: near+far)", color=C_DIM, va="bottom")
    v.lead(D.BAR_X - D.LT - 5, Z3 + 25, x, 318, f"FRONT RETAINING BARS\n(end-on, in their L-cleats) —\nZ{Z1}/{Z2} + Z{Z3}/{Z4},\nslide-stop + lashing", ha="right")
    v.lead(FX, 1254, x, 268, f"DEEP-BOX UPRIGHTS\n{N.RHS_IN} steel,\nfloor to top (front + back\npair, ×2 across Yd = 4 legs)", ha="right")
    v.lead(FX - D.EP - 10, t.RWK_J6_BOLT_ZS[1], x, 170, f"CJ (bearing-type): 2× M12×{t.IBC_CJ_BOLT_L}\nrun THROUGH the post ABOVE\nthe arm → end-plate (front, W8)\n+ rear backing plate\n(see Sheet 5)", ha="right")
    v.lead(t.RWK_X_L + 40, 100, x, 130, f"RIGHT-WALKWAY\nCANTILEVER ARM\n{fmt_in(t.RWK_ARM_W)[:-2]}×{fmt_in(t.RWK_AH)} SOLID steel bar (×2)\n(see note 5)", ha="right", color=ARM)
    v.text(4950, 1990, f"W1 (×{N.N_W1}) — ring-rail ends\n(near+far overlap here)", fs=6.2)
    v.line([4860, FX + SQ + 5], [2040, TOP - SQ - 5], lw=0.7, ls=":")
    v.line([5010, BX - 5], [2040, TOP - SQ - 5], lw=0.7, ls=":")
    v.lead(BX + 30, BRACKET_Z[1], v.x + (4745 - 4275) / 8, v.y + (840 + 90) / 8, "PLYWOOD MOUNTING TABS\n(×6) rear-panel brackets:\nRP2 welded to the post (W7)\n+ RP1 screw into the\nrear panel — see Sheet 8\nDet C / Plate 5", fs=6)
    # the foot and the walkway arm's joint, cut on the near upright's center line
    k = 1 / 2.5
    d = s.view(430, 150, 120, 142, k, 4582, -88, "DETAIL — FRONT FOOT + ARM JOINT\n(section on the near upright's CL, 1:2.5)", look="far")
    c = YN + SQ / 2
    d.cut(c, only=("up-nf", "arm-n", "cj-", "foot-nf", "sub", "rail-bot-x-n", "w1-bot-x-n", "w2-nf", "w8-n", "bc-", "beam"))
    d.hidden("rail-bot-y-f")
    b = next(j for j in J if j.name == "Foot bolt nf")
    for q in (-1, 1):                                        # the foot bolts stand beyond the cut, in the corridor-side tab
        S.symbol(d, b, (D.FEET["nf"][0] + q * t.IBC_FOOT_BOLT_PCD / 2, BASE), (0, -1), z=3)
    d.dh(D.FEET["nf"][0] - 50, D.FEET["nf"][0] + 50, 164, f"{t.IBC_FOOT_BOLT_PCD}mm", ref=0, above=False)
    d.dh(FX + SQ / 2, D.FEET["nf"][0], 174, f"+{fmt_mm(t.IBC_FRONT_FOOT_DX)} (front feet)", ref=0, above=False)
    d.lead(FX + SQ - t.IBC_FRONT_RAIL_W / 2, BASE + t.IBC_FRONT_RAIL_H, 498, 246, f"FRONT BOTTOM RAIL\n{fmt_in(t.IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(t.IBC_FRONT_RAIL_H)} BAR\n(end-on, hidden) —\nbetween the front\nfoot's 2 FA2 bolts\n(W9)", va="top", fs=6.2)
    d.lead(FX + SQ / 2, 175, 512, 272, f"crush sleeve,\n{fmt_mm(t.IBC_CJ_SLEEVE_L)} inside\nthe post", fs=6.2)
    d.lead(FX - D.EP - 3, t.RWK_ARM_TOP + 3, 432, 252, "W8", fs=6.2)
    d.lead(4637, D.PT / 2, 424, 172, "sub-plate +\nfoot plate", fs=6.2)
    s.notes(N.SIDE)
    return s


def sheet3():
    P, J = parts(totes=True)
    s = Sheet(3, "PLAN VIEW — DEEP 4-LEG BOX + RETAINING BARS", "1:8 — VIEW LOOKING DOWN · DETAIL 1:3.5", P, J)
    v = s.view(96, 100, 206, 308, 1 / 8, 4280, -50, "PLAN VIEW — LOOKING DOWN (DEEP 4-LEG BOX + RETAINING BARS)", look="top")
    v.see(["IBC "], faint=True, fasteners=False, zorder=1)
    v.see(skip=("IBC ", "wall-", "beam", "dr-", "w4e", "lash", "w4", "wh-back", "wh-sleeve"), lw=0.6)
    v.cut(Z4 + 25, only=("wall-n", "wall-f", "wh-back"), lw=0.5)
    v.hidden("rail-bot-y-f", "sub", "foot-")
    for y in (1816, 546):
        v.text(5390, y, "IBC PALLET\nFOOTPRINT", fs=7, color=GREY)
    v.dh(FX, BX, 92, f"{fmt_mm(A.DEPTH)}  FRAME DEPTH", ref=YN, above=False)
    v.dv(306, t.BLUE_IBC_Y, YN, f"{t.IBC_D}mm", ref=TOTE_X + t.IBC_W, right=True)
    v.dv(306, YN, YF, f"{N.CORRIDOR_W}mm", ref=(TOTE_X + t.IBC_W, D.SUB_X1), right=True)
    v.dv(306, YF, YF + t.IBC_D, f"{t.IBC_D}mm", ref=TOTE_X + t.IBC_W, right=True)
    v.dv(318, 0, t.C_WID, f"{fmt_mm(t.C_WID)} FRAME WIDTH", ref=5893, right=True)
    x = 90
    v.lead(D.BAR_X, 2100, x, 372, f"FRONT RETAINING BAR\n{N.BAR_STOCK.replace(' (', chr(10) + '(')}\n(wall → upright, each column)", ha="right")
    v.lead(FX - D.LT, D.HT + 30, x, 122, "WALL HANGER, bolted\nthrough the wall (Sheet 4)", ha="right")
    v.lead(D.SUB_X0, 1200, x, 262, "FLOOR-ANCHOR SUB-PLATE\n(ONE plate, all 4 feet, corridor\nonly; self-taps to the\ncross-members, FA1)", ha="right", color=C_DIM)
    v.lead(4420, YN + 25, x, 226, f"RIGHT-WALKWAY\nCANTILEVER ARMS (×2)\n{fmt_in(t.RWK_ARM_W)[:-2]}×{fmt_in(t.RWK_AH)} SOLID steel bar\n(off-frame, toward −X)", ha="right", color=ARM)
    # the corridor frame, cut through the arms' upper bolts
    d = s.view(338, 224, 214, 114, 1 / 3.5, 4558, 982, f"SECTION AT Z{fmt_num(t.RWK_J6_BOLT_ZS[1])}, LOOKING DOWN (1:3.5)", look="top")
    d.cut(t.RWK_J6_BOLT_ZS[1], skip=("IBC ", "wall-", "beam", "rpb", "w7"), beyond=True, lw=0.8)
    for k in ("nf", "ff", "nb", "fb"):
        cx, _, by = D.FEET[k]
        for q in (-1, 1):
            d.cross(cx + q * t.IBC_FOOT_BOLT_PCD / 2, by, 13)
    d.text((FX + SQ + BX) / 2, 1181, f"CORRIDOR OPENING\n≈{fmt_mm(round(N.CORRIDOR_W - 2 * SQ))} CLEAR", fs=7.4, color=C_CL, bold=True, bg=True)
    cx = D.FEET["nf"][0]
    d.dh(cx - t.IBC_FOOT_PLATE / 2, cx + t.IBC_FOOT_PLATE / 2, 216, f"{fmt_in(t.IBC_FOOT_PLATE)} FOOT", ref=YN, above=False)
    d.dh(BX + SQ / 2 - 50, BX + SQ / 2 + 50, 216, f"{t.IBC_FOOT_BOLT_PCD}mm BOLT PITCH", ref=D.FEET["nb"][2], above=False)
    d.dv(549, YN, YN + t.IBC_FOOT_PLATE_D, f"{fmt_in(t.IBC_FOOT_PLATE_D)}", ref=BX + SQ / 2 + 76)
    d.lead(cx - 40, YN + t.IBC_FOOT_PLATE_D, 340, 368, f"FRONT FEET OFFSET +{fmt_mm(t.IBC_FRONT_FOOT_DX)} OUTBOARD\n(clear the processing tray)")
    d.lead(FX + SQ - 9, 1120, 442, 196, f"FRONT BOTTOM RAIL\n{fmt_in(t.IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(t.IBC_FRONT_RAIL_H)} BAR (hidden,\nunder the top ring) — between each\nfront foot's 2 FA2 bolts (W9)", va="top")
    # a bar's corridor end, cut at its screws
    e = s.view(352, 100, 62, 88, 1 / 2, 4640, 932, f"BAR END AT THE UPRIGHT\n(SECTION AT Z{fmt_num(D.LASH_Z)}, 1:2)", look="top")
    e.cut(D.LASH_Z, only=("bar-n-3", "bc-fp-n-3", "bc-pk-n-3", "up-nf"))
    e.dh(D.BAR_X, D.BAR_X + D.BAR_D, 84, f"{fmt_stock(D.BAR_D)} BAR", ref=940, above=False)
    e.dh(D.BAR_X, FX, 94, f"{fmt_stock(t.IBC_FRONT_BAR_PROUD)} PROUD (PACKER)", ref=940, above=False)
    e.lead(FX + 1.5, 1070, 442, 172, "upright (cut)")
    e.lead(D.BAR_X + 3, 1060, 442, 163, f"{fmt_in(D.PK)} packer")
    e.lead(D.BAR_X - D.LT / 2, 1000, 442, 146, f"L-cleat front plate, screwed to\nthe upright ({t.IBC_BU_N}×, BC-U) and\nto the bar ({t.IBC_BC_SCREW_N}×, BC-C)")
    e.lead(TOTE_X - 1, 945, 442, 116, f"bar; its back is {fmt_mm(round(TOTE_X - D.BAR_X - D.BAR_D, 1))}\noff the tote")
    s.notes(N.PLAN)
    return s


def bead(v, y, z, sy, sz, leg=3):
    """Sealant fillet at a corner."""
    v.poly([(y, z), (y + sy * leg, z), (y, z + sz * leg)], ec=C_OUT, lw=0.6, zorder=12)


def sheet4():
    P, J = parts()
    s = Sheet(4, "FABRICATION DETAILS — WALL HANGER + BAR CLEAT", "A 1:1.25 · B 1.5:1 · FRONT VIEW 1:1", P, J)
    # A: the far hanger, so that the outside is at the left as you look toward the sealed end
    k, i = 1 / 1.25, 3
    lo, hi, p0, p1 = D.wh_z(i)
    v = s.view(78, 168, 172, 208, k, t.C_WID + 66, p0 - 25, f"DETAIL A — WALL HANGER (×{N.N_BAR})\nwall and plates cut at the wall-bolt line, bar and cleat seen from the front", look="right")
    v.see(["bar-f-3", "wh-leg-f-3", "wh-fp-f-3", "w5-f-3"])
    v.cut(D.WX, only=("wh-back-f-3", "wall-f", "wh-plate-f-3", "wh-sleeve-f-3"))
    y = t.C_WID
    for q in (t.WALL_T, t.WALL_T - t.CONTAINER_WALL_SHEET_T):
        v.line([y + q] * 2, [p0 - 25, p1 + 25], color=C_DIM, lw=0.7, ls=(0, (4, 2.5)), zorder=3)
    w = sum(t.FASTENERS[D.WASHER]["t"]) / 2
    for bz in (lo, hi):
        for sz in (-1, 1):
            bead(v, y + t.WALL_T + D.BP + w, bz + sz * t.FASTENERS[D.WASHER]["od"] / 2, 1, sz)
            bead(v, y + t.CONTAINER_WALL_SHEET_T, bz + sz * t.WALL_SLEEVE_OD / 2, 1, sz)
    v.dv(92, lo, hi, fmt_mm(N.BACK_BOLT_PITCH), ref=y + 60)
    v.dv(82, p0, p1, fmt_mm(p1 - p0), ref=y + t.WALL_T + D.BP)
    v.text(y + 50, p0 - 19, "OUTSIDE", fs=7, bold=True)
    v.text(y - 60, p0 - 19, "INSIDE", fs=7, bold=True)
    v.text(y - 118, Z3 + 25, "BAR →", fs=7.4)
    v.lead(y - 22, hi + 4, 172, 366, f"2× M12×{t.IBC_WH_BOLT_L} (WH), head\nOUT on washer + {t.WALL_BOLT_HEAD_SHIMS}\nshims; flat washer, split\nwasher + nut INSIDE", va="top")
    v.lead(y + t.WALL_T + 4, Z3 + 60, 72, 300, f"{N.WH_BACK.replace(' × 205', chr(10) + '× 205')}\nA36 backing\nplate", ha="right")
    v.lead(y + t.WALL_T + D.BP + w + 1, lo + 13, 72, 245, "SEALANT BEAD:\nskin hole +\nhead/washer", ha="right")
    v.lead(y + 15, lo - 10, 72, 200, f"CRUSH SLEEVE ×2,\n{fmt_in(t.WALL_SLEEVE_OD)} OD DOM ×\n{fmt_mm(t.WALL_SLEEVE_L)}, cut to\nthe hollow", ha="right")
    v.lead(y - D.HT - cl.SCREW_YD_W[1] - 3, Z3 + 30, 206, 297, f"{t.IBC_BC_SCREW_N}× #12-14 × {fmt_in(t.IBC_BC_SCREW_L)}\nself-drillers (BC-W),\nhead-on: front plate\n→ bar front wall", va="bottom")
    v.lead(y - D.HT - 2, Z3 - D.LT - 2, 200, 238, "L-cleat ↔ inside\nplate weld (W5)")
    v.lead(y + 0.8, lo + 25, 200, 214, f"wall skin {fmt_mm(t.CONTAINER_WALL_SHEET_T)}\n(inner flat); outer\nflat beyond (dashed)")
    a, b = (y - D.HT - o for o in cl.SCREW_YD_W)
    v.dh(y - D.HT, a, 300, fmt_mm(cl.SCREW_YD_W[0]), ref=Z3 + D.BAR_H)
    v.dh(a, b, 300, fmt_mm(cl.SCREW_YD_W[1] - cl.SCREW_YD_W[0]), ref=Z3 + D.BAR_H)
    v.dv(238, Z3, Z3 + D.BAR_H / 2, fmt_mm(D.BAR_H / 2), ref=(y - 160, b), right=True)
    v.text(y - 60, p0 - 32, "far wall; the near end is the mirror", fs=6.4, color=C_DIM)
    v.dh(y - D.HT, y - D.HT - t.IBC_WH_CLEAT_LEN, 262, f"{fmt_mm(t.IBC_WH_CLEAT_LEN)}", ref=Z3 - D.LT, above=False)
    # B: along the bar, cut at a screw
    at = YN - cl.SCREW_YD_C[1]
    d = s.view(345, 262, 128, 138, 1.5, 4644, Z3 - 20, f"DETAIL B — BAR→UPRIGHT L-CLEAT (BC-C + BC-U, ×{N.N_BAR})", look="far")
    d.cut(at, only=("bar-n-3", "bc-leg-n-3", "bc-fp-n-3", "bc-pk-n-3", "up-nf"), beyond=True)
    d.line([TOTE_X] * 2, [Z3 - 20, Z3 + 70], color=GREY, lw=0.8, ls=(0, (6, 3)), clip=False)
    d.text(TOTE_X + 2.5, Z3 + 62, "tote face", fs=6, color=GREY, rotation=90, va="top")
    d.text(FX + 36, Z3 + 40, "upright\n(behind)", fs=6.6, color=GREY)
    d.dv(480, Z3, Z3 + D.BAR_H, fmt_stock(D.BAR_H), ref=D.BAR_X + D.BAR_D, right=True)
    d.dh(D.BAR_X, FX, 256, f"{fmt_in(D.PK)} PROUD", ref=Z3 - D.LT, above=False)
    d.dh(D.BAR_X + D.BAR_D, TOTE_X, 245, f"~{TOTE_X - D.BAR_X - D.BAR_D:.0f}mm", ref=Z3 - D.LT, above=False)
    d.lead(D.BAR_X + 3, Z3 + D.BAR_H - 2, 340, 396, f"{fmt_in(D.PK)} packer between the\nfront plate and the upright;\n{t.IBC_BU_N} screws hold both to it\n(BC-U, front view)", ha="right", va="top")
    d.lead(D.BAR_X + 14, Z3 + D.BAR_H - 1.5, 490, 396, "BAR " + N.BAR_STOCK.replace(" (", "\n(") + f" RHS,\nfront face {fmt_in(D.PK)} proud of\nthe upright face; its back\n~{TOTE_X - D.BAR_X - D.BAR_D:.0f}mm off the tote face", va="top")
    d.lead(D.BAR_X - D.LT - 5, Z3 + 25, 340, 335, f"{t.IBC_BC_SCREW_N}× #12-14 × {fmt_in(t.IBC_BC_SCREW_L)} hex-\nwasher-head self-drillers\n(#3 point), 15/64in (Ø{cl.SCREW_CLR:.1f})\nin the front plate, into\nthe bar's front wall only", ha="right")
    d.lead(D.BAR_X + 18, Z3 - D.LT / 2, 490, 285, f"{N.BC_PLATE}\nPLATE L: leg under\nthe bar + front\nplate (Plate 4)")
    f = s.view(310, 128, 176, 84, 1, YN + SQ + 14, Z3 - 20, "FRONT VIEW (looking +X, 1:1)", look="right")
    f.see(["bar-n-3", "bc-fp-n-3", "bc-pk-n-3", "bc-leg-n-3", "up-nf"])
    f.text(YN - 45, Z3 + 8, "on the bar", fs=6.4, color=C_DIM)
    f.lead(YN + max(cl.SCREW_YD_U) + 3, Z3 + max(cl.SCREW_Z_U) + 2, 318, 226, f"{t.IBC_BU_N}× #12-14 × {fmt_in(t.IBC_BU_SCREW_L)}\nself-drillers (BC-U)\ninto the upright,\nafter the totes", va="top")
    u, w = (YN + o for o in cl.SCREW_YD_U)
    f.dh(YN + SQ, w, 133, fmt_mm(round(SQ - cl.SCREW_YD_U[1], 1)), ref=Z3 + cl.SCREW_Z_U[0], above=False)
    f.dh(w, u, 203, fmt_mm(t.IBC_BU_PITCH_YD), ref=Z3 + D.BAR_H)
    f.dv(322, Z3 - D.LT, Z3 + cl.SCREW_Z_U[0], fmt_mm(round(D.LT + cl.SCREW_Z_U[0], 1)), ref=w)
    for lo, hi in zip(cl.SCREW_Z_U, cl.SCREW_Z_U[1:]):
        f.dv(322, Z3 + lo, Z3 + hi, fmt_mm(t.IBC_BU_PITCH_Z), ref=w)
    a, b = (YN - o for o in cl.SCREW_YD_C)
    f.dh(YN, a, 203, fmt_mm(cl.SCREW_YD_C[0]), ref=Z3 + D.BAR_H)
    f.dh(a, b, 203, fmt_mm(t.IBC_BC_SCREW_PITCH), ref=Z3 + D.BAR_H)
    f.dh(YN, YN - t.IBC_BC_CLEAT_LEN, 126, fmt_mm(t.IBC_BC_CLEAT_LEN), ref=Z3 - D.LT, above=False)
    f.dh(YN + SQ, YN, 126, fmt_stock(SQ), ref=Z3 - D.LT, above=False)
    f.dh(YN + SQ, YN - t.IBC_BC_CLEAT_LEN, 114, f"{fmt_mm(cl.CLEAT_FP_LEN_C)} FRONT PLATE", ref=Z3 - D.LT, above=False)
    f.dv(490, Z3, Z3 + D.BAR_H / 2, fmt_mm(D.BAR_H / 2), ref=(YN - t.IBC_BC_CLEAT_LEN, b), right=True)
    f.text(YN - 45, Z3 - 15, "near column; the far one is the mirror", fs=6.4, color=C_DIM)
    f.dv(500, Z3 - D.LT, Z3 + D.BAR_H, fmt_mm(D.BAR_H + D.LT), ref=YN - t.IBC_BC_CLEAT_LEN, right=True)
    s.notes(N.BAR_ENDS)
    return s


def sheet5():
    P, J = parts()
    s = Sheet(5, "WALKWAY CANTILEVER ARM — FABRICATION (×2, off the IBC front uprights)", "VIEW A, PLAN, END-PLATE 1:1.25 · HALF-LAP 2:1", P, J)
    s.HATCHED = True
    k = 1 / 1.25
    x0, xe, xu = t.RWK_X_L, t.RWK_X_UP - D.EP, t.RWK_X_UP
    z0, z1 = t.RWK_ARM_BOT, t.RWK_ARM_TOP
    laps = [(b, b + t.RWK_BEARER_W) for b in t.RWK_BEARER_XS]
    c = YN + SQ / 2
    v = s.view(30, 250, 372, 160, k, 4318, 30, "VIEW A — SECTION ON THE ARM'S CL (looking along Yd): SOLID bar; half-laps BOTH long beams (notch rebalanced to the moment), then bolts to the upright", look="far", shop="view A")
    v.cut(c, only=("arm-n", "beam", "cj-", "up-nf", "w8-n"))
    v.text((laps[0][1] + laps[1][0]) / 2, z0 + 12, f"{fmt_in(t.RWK_ARM_W)[:-2]}×{fmt_in(t.RWK_AH)} SOLID STEEL BAR", fs=8, bg=True)
    v.text(xu + SQ / 2, 226, "IBC FRONT UPRIGHT", fs=6.6, va="bottom", bg=True)
    chain = (x0, laps[0][1], laps[1][0], laps[1][1], xe)
    names = (fmt_stock(t.RWK_BEARER_W), fmt_mm(N.GAP), fmt_stock(t.RWK_BEARER_W), fmt_mm(N.STUB))
    for view, y, ref in ((v, 268, z0), ):
        for a, b, q in zip(chain, chain[1:], names):
            view.dh(a, b, y, q, ref=ref, above=False)
        view.dh(xe, xu, y, "", ref=(ref, D.EP_Z0))
        view.lead((xe + xu) / 2, D.EP_Z0, 262, 246, f"{fmt_in(D.EP)} end-plate")
        view.dh(x0, xu, y - 13, f"REACH {fmt_mm(N.REACH)} (incl. {fmt_in(D.EP)} end-plate)", ref=ref, above=False)
    for (a, b), n, q in zip(laps, ("inner", "outer"), ("TIP", "POST")):
        m = (a + b) / 2
        v.dh(a, m, 327, fmt_mm(t.RWK_BEARER_W / 2), ref=z1)
        v.text(a - 4 if n == "outer" else b + 4, 159, f"{q} notch\narm {fmt_mm(N.ARM_KEEP[n])} / beam {fmt_mm(N.BEAM_KEEP[n])}", fs=6.6, color=C_DIM, ha="right" if n == "outer" else "left")
    v.dv(20, z0, z1, f"{fmt_stock(t.RWK_AH)} bar", ref=x0)
    v.dv(v.x + (laps[0][1] + 8 - 4318) * k, t.RWK_HL_TIP, z1, f"{fmt_mm(N.BEAM_KEEP['inner'])} slot", right=True, lbl_bg=True)
    v.dv(v.x + (laps[1][0] - 8 - 4318) * k, t.RWK_HL_POST, z1, f"{fmt_mm(N.BEAM_KEEP['outer'])} slot", lbl_bg=True, shift=9.5)
    v.lead(laps[0][0] + 2, z1 - 4, 28, 352, "inner long beam\n(at the arm tip)")
    v.lead(laps[1][0] + 40, z1 - 1, 236, 352, "outer long beam\n(post end)")
    v.lead(laps[0][0] + t.RWK_BEARER_W / 2, z1, 62, 372, f"M5×{t.RWK_HL_SCREW_L} flat-head hold-down, from the TOP\n(×4 — 1 per lap; see detail), M5 tap in the arm")
    v.lead(xe - 2, 205, 286, 392, "CJ (bearing-type)\n2 bolts ABOVE arm →\nEND-PLATE detail", ha="right")
    # plan
    p = s.view(30, 150, 372, 72, k, 4318, YN - 20, f"PLAN VIEW (top-down, cut at the lower CJ bolt): each notch is a FULL-WIDTH half-lap (beam width {fmt_stock(t.RWK_BEARER_W)})", look="top", shop="plan")
    p.see(["arm-n", "cj-end-n", "w8-n"], past=t.RWK_J6_BOLT_ZS[0], lw=0.8, fasteners=False)
    p.cut(t.RWK_J6_BOLT_ZS[0], only=("cj-", "up-nf"))
    for (a, b), q in zip(laps, ("inner long beam\n(arm tip)", "outer long beam")):
        m = (a + b) / 2
        p.cross(m, c, 9)
        p.thread_end(m, c, t.RWK_HL_SCREW_D)
        p.dh(a, m, 158, fmt_mm(t.RWK_BEARER_W / 2), ref=YN, above=False)
        p.text(m, YN + 40, q, fs=6.4, color=C_DIM)
    p.cl(x0, c, xe, c)
    p.text(4323, c, "TIP", fs=6.4, color=C_DIM)
    p.text(xu + SQ / 2, YN + 60, "POST", fs=6.4, color=C_DIM)
    p.lead(laps[0][0] + 27, c - 2, 108, 176, "M5 tapped\n(1 per notch)")
    p.lead(xu + SQ / 2, c - 6, 322, 143, f"2× M12×{t.IBC_CJ_BOLT_L} Gr.8.8 (both project here): flat washer\neach end, crush sleeve in the post, split + nut —\nZ's on the END-PLATE", va="top")
    p.dv(270, YN, YN + t.RWK_ARM_W, fmt_stock(t.RWK_ARM_W), lbl_bg=True)
    # end-plate, seen from the walkway
    e = s.view(436, 256, 72, 162, k, c + 45, D.EP_Z0 - 8, "END-PLATE + REAR BACKING PLATE (×2)\n2× M12 ABOVE the arm", look="right", shop="end plate")
    e.see(["cj-end-n"], fasteners=False)
    e.hidden("up-nf", "rail-bot-x-n", "cj-back-n")
    e.rect(c - t.RWK_ARM_W / 2, z0, t.RWK_ARM_W, z1 - z0, ec=C_OUT, lw=1.6, zorder=5)
    e.text(c, (z0 + z1) / 2, f"arm weld {fmt_in(t.RWK_ARM_W)[:-2]}×{fmt_in(t.RWK_AH)}\nW8 {t.IBC_WELD_LEG['W8']}mm ALL ROUND", fs=5.6)
    for z in t.RWK_J6_BOLT_ZS:
        e.cross(c, z, 12)
    w = D.EPW / 2
    e.dh(c + w, c - w, 242, fmt_mm(D.EPW), ref=D.EP_Z0, above=False)
    e.dh(c + w, c, 356, fmt_mm(D.EPW / 2), ref=t.RWK_J6_BOLT_ZS[0], lbl_bg=True)
    e.dh(c + D.BPW / 2, c - D.BPW / 2, 250, f"{fmt_stock(D.BPW)} backing plate", ref=D.BASE + SQ, above=False)
    e.dv(428, D.EP_Z0, D.EP_Z1, fmt_mm(t.RWK_J6_EP_H), ref=c + w)
    e.dv(438, D.BASE + SQ, D.EP_Z1, fmt_mm(D.EP_Z1 - D.BASE - SQ), ref=c + w)
    e.dv(504, z1, t.RWK_J6_BOLT_ZS[0], fmt_mm(t.RWK_J6_BOLT_ZS[0] - z1), ref=c - w, right=True)
    e.dv(513, z1, t.RWK_J6_BOLT_ZS[1], fmt_mm(t.RWK_J6_BOLT_ZS[1] - z1), ref=c - w, right=True)
    e.dv(522, z1, D.EP_Z1, fmt_mm(D.EP_Z1 - z1), ref=c - w, right=True)
    e.lead(c - 4, t.RWK_J6_BOLT_ZS[1] + 4, 530, 416, f"2× {fmt_dia(t.M12_CLR_D)} (M12)\non the CL, both\nplates, drilled\nas a pair", fs=6, va="top")
    e.lead(c - 25, D.EP_Z1 + 5, 424, 412, f"post behind\n({fmt_in(SQ)} SHS)", fs=6, ha="right")
    e.lead(c - 26, BASE + 25, 512, 296, "corridor bottom\nframe rail\n(behind) — no\nbolt near it", fs=6, va="top")
    e.lead(c + 24, BASE + SQ, 424, 272, f"REAR BACKING PLATE\n(dashed), 2in wide, on\nthe bottom-ring X-rail;\npost-side edge {fmt_mm(t.CJ_BACK_CHAMFER)}\n× 45° over W1", fs=6, ha="right")
    # half-lap
    b0 = t.RWK_BEARER_XS[1]
    h = s.view(436, 158, 116, 60, 2, b0 - 4, z0 - 2, "HALF-LAP HOLD-DOWN (×4) — SECTION (post crossing, 2:1)", look="far")
    h.cut(c, only=("arm-n", "beam-2"))
    h.dv(430, z0, t.RWK_HL_POST, fmt_mm(N.ARM_KEEP["outer"]), ref=b0)
    h.dv(430, t.RWK_HL_POST, z1, fmt_mm(N.BEAM_KEEP["outer"]), ref=b0)
    s.text(436, 152, f"cantilever ARM (solid, below) — M{t.RWK_HL_SCREW_D} TAPPED at the shop; walkway long beam — 2×1×0.120in\nTUBE, bottom notched away at the lap (hollow).\n"
           f"M{t.RWK_HL_SCREW_D}×{t.RWK_HL_SCREW_L} 18-8 flat-head, driven DOWN from the top: Ø{t.RWK_HL_SCREW_D + 0.5:g} hole + 90° csk\n(Ø{t.RWK_HL_SCREW_HEAD_D}) in the beam's top wall, drilled in place, countersunk flush\n(grating sits flat; no grating relief); M{t.RWK_HL_SCREW_D} tapped in the\n"
           "arm at the shop. Head sits flush; the tip stops just above the arm's\nunderside. Installs in place. The spray beam (context) passes\nbelow — nothing below the arm.", fs=5.8, color=C_DIM)
    s.notes(N.ARM)
    return s
