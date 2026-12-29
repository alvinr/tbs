# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""shelf_sheets.py — the chemistry shelf's five sheets, from shelf_def.py."""
import kernel as K
import part as P
import sheet as S
import shelf_def as D
import tbs_constants as t
from chem_shelf_load import STAY_RISE
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

GENERATOR = "generate_shelf_diagram.py"
BLUE, STEEL, GHOST = "#2060A0", "#505860", "#8a7a3a"
EYE = P.CATALOG["4843T13"]


class Sheet(S.Sheet):
    SHEETS, TITLE = 5, "CHEMISTRY PREP SHELF"

    def __init__(self, n, *a, **k):
        self.DOC = f"TBS-SHELF-0{n}"
        super().__init__(n, *a, **k)


def scene():
    parts, J = D.build(on_wall=True)
    return [*parts, *D.neighbors()], J


def sheet1():
    s = Sheet(1, "PLAN — FOLD-DOWN, WIDENED WALKWAY (LEFT OF BATTERIES)", "PLAN 1:4, cut just above the shelf", *scene())
    k, x, y, x0, y0 = 1 / 4, 70, 150, 900, -60
    v = s.view(x, y, 405, 160, k, x0, y0, "PLAN VIEW (1:4) — cut above the shelf's lip, looking down", look="top")
    z = t.SHELF_H + t.SHELF_LIP_H + 5
    v.see(skip=("evap", "stay"), past=z)
    v.cut(z, ["wall", "ep"], fasteners=False)
    v.see(["stay"], fasteners=False, solids=[(j.solid, S.SCREW) for j in s.js if j.name.endswith("eye bolt")], zorder=5)
    v.hidden("evap", color="#3a5060", lw=0.8)
    swing = next(p for p in s.parts if p.name.endswith("lever swing"))
    v.hidden(swing.key, color="#C0202A", lw=0.8)
    v.lead(K.bounds(swing.solid)[0][0] + 6, K.bounds(swing.solid)[1][1], 72, 199, "BV-04 lever closes\nthis way", color="#C0202A")
    w = t.WALKWAY_NEAR_WIDE_W
    cone = [t.cone_left(q) for q in (0, 560)]
    v.line(cone, [0, 560], color="#CC4444", lw=1.1, ls="--", zorder=12)
    v.text(t.cone_left(330) + 22, 330, "OPTICAL CONE\nLEFT BOUNDARY", color="#CC4444", fs=6.4, ha="left", bg=True)
    v.text(1530, 160, f"CHEM SHELF\n{fmt_num(t.SHELF_W)}×{fmt_mm(t.SHELF_DEPTH)}\n(deployed)", bold=True, color="#5a4a18", fs=7.5)
    v.text(2330, 468, f"WIDENED NEAR WALKWAY ({fmt_mm(w)})", color=C_DIM, bg=True)
    v.text(1904, 150, "BATTERY\nBANK", fs=6.4, bg=True)
    v.lead(920, -28, 66, 150, "PINHOLE WALL (Yd=0)", ha="right")
    v.lead(1960, -9, 340, 146, f"EP (high): backing panel and the\n{fmt_mm(t.SHELF_DEPTH)} splash-wall lip beside the shelf")
    v.lead(t.TAP_X, 95, 66, 238, "TAP-01", color=BLUE, ha="right")
    v.lead(1560, D.PIN_Y, 262, 146, "PIANO HINGE on pinhole wall (back edge)", ha="center", color=STEEL)
    v.lead(1880, t.EVAP_D, 318, 253, "EVAP (stow, slides under)", color="#3a5060", bbox=dict(fc="white", ec="none", pad=1))
    v.dv(x + (1120 - x0) * k, D.FRONT + t.SHELF_LIP_T, w + 10, f"{fmt_mm(round(w + 10 - D.FRONT - t.SHELF_LIP_T))} pass (deployed)", ref=(D.X0, 1125), right=True)
    v.dh(D.X0, D.X1, 134, fmt_mm(t.SHELF_W), ref=0, above=False)
    v.dv(56, 0, D.FRONT, f"{fmt_mm(round(D.FRONT))} from the wall", ref=(900, D.X0))
    s.notes(["CHEM SHELF — WALL-HINGED FOLD-DOWN (PLAN):",
             f"1. Hinged on the pinhole wall (Yd0): the {fmt_mm(t.SHELF_DEPTH)} board starts at the hinge pin, {fmt_mm(round(D.PIN_Y, 1))} off the wall, and deploys into the {fmt_mm(w)} walkway.",
             f"2. Left of the battery bank (X{t.BA_X}); ~{int(t.cone_left(D.FRONT + t.SHELF_LIP_T) - D.X1)}mm clear of the optical cone at the board's front corner.",
             "3. Deployed only while mixing (full walkway clear when folded up).",
             "4. TAP-01 is LEFT of the shelf (battery bank is to the right).",
             "5. The corrugation is drawn with its inner flats (crests) behind the hinge plate and the chains' anchor bar; its place along the wall is to be measured on the container."])
    return s


LIP_NOTE = f"The front lip's screws are {t.lip_screw_xs(D.X0 - t.SHELF_LIP_T, D.X1 + t.SHELF_LIP_T, t.SHELF_FRONT_LIP_SCREW_END)[0] - D.EYE_X[0]:.0f}mm beside the eye bolt, not in this cut (Sheet 4)."


def sheet2():
    parts, J = scene()
    s = Sheet(2, "SECTION — FOLD-DOWN MECHANISM (DEPLOYED + EVAP CLEARANCE)", "SECTIONS 1:4.5, looking along X toward the cargo doors", parts, J)
    k, y, h = 1 / 4.5, 60, 322
    x = 100
    cut = D.EYE_X[0]
    views = []
    for vx, title in ((x, "DEPLOYED (1:4.5)"), (x + 250, "TRANSPORT — FOLDED UP (1:4.5)")):
        v = s.view(vx, y, 135, h, k, -60, -8, title, look="left")
        v.cut(cut, ["wall", "deck", "anchor", "backing", "cleat", "leaf-wall"], pull=46)
        v.line([-60, 560], [0, 0], lw=1.2)
        v.hidden("evap", color="#3a7060", lw=0.9)
        views.append(v)
    v, w = views
    for q in views:
        q.text(t.EVAP_STOW_W / 2, t.EVAP_STOW_Z + t.EVAP_H / 2, "EVAP COOLER" if q is w else f"EVAP COOLER\n(slides under,\ntop Z{t.EVAP_STOW_Z + t.EVAP_H})", color="#3a5060", bg=True)
        q.lead(420, t.WALKWAY_H, q.x + 132, y + 48, f"walkway deck Z{t.WALKWAY_H}", color=C_DIM)
    v.cut(cut, ["board", "lip", "leaf-shelf", "pin"], pull=46, leave=["Edge-lip screw"])
    v.see(["stay-1"], fasteners=False, zorder=5)
    v.see(["tap"], fasteners=False, faint=True, zorder=1)
    lx = x + 135 + 6
    v.lead(D.PIN_Y, D.PIN_Z, x - 8, y + 272, "PIANO\nHINGE", color=STEEL, ha="right")
    v.lead(-0.8, 700, x - 22, y + 170, "PINHOLE\nWALL", color=C_DIM, ha="right")
    v.lead(150, 1205, lx, y + 306, f"STAY (×{t.SHELF_STAY_N})\ncarries the load,\nfolds flat when stowed", color=STEEL)
    v.lead(168, t.TAP_Z + 60, lx, y + 268, "TAP-01 spout", color=BLUE)
    v.lead(200, D.BOT + 6, lx, y + 246, "SHELF (deployed)", color="#5a4a18")
    under, top = D.BOT, t.EVAP_STOW_Z + t.EVAP_H
    v.dv(x - 14, 0, t.SHELF_H, f"{fmt_mm(t.SHELF_H)} AFF", ref=(-60, -60))
    v.dv(x + 104, t.WALKWAY_H, t.SHELF_H, f"{fmt_mm(t.SHELF_H - t.WALKWAY_H)} above deck", ref=(420, D.FRONT), right=True)
    v.dv(x + 76, top, under, f"{fmt_mm(under - top)}\nclearance", right=True, ref=(t.EVAP_STOW_W - 5, 230))
    v.dh(D.PIN_Y, D.FRONT, y + 224, f"{fmt_mm(t.SHELF_DEPTH)} deep", ref=D.BOT, above=False)
    v.see(["latch"], fasteners=False, zorder=2)
    s.parts = D.stowed(parts, J)[0]
    w.see(["latch"], solids=D.folded(parts, J), fasteners=False, zorder=5)
    s.parts = parts
    fold = D.PIN_Z + t.SHELF_DEPTH
    w.dv(x + 250 + 142, 0, fold, f"folded top {fmt_mm(round(fold))} AFF", ref=(420, 45), right=True)
    w.lead(38, 1190, x + 250 + 44, y + 262, "SHELF folded UP\nagainst the wall;\nchains slack, cam latch holds it", color=GHOST)
    w.lead(D.LY + 10, D.LZ, x + 250 + 44, y + 294, f"CAM LATCH 4955N11\nat X{D.LX} (Sheet 3)", color=STEEL)
    r = EYE["head_h"]
    w.lead(-15, D.PIN_Z + t.SHELF_DEPTH - 20, x + 250 - 8, y + 298, f"corner eye bolt stands {fmt_mm(r)}\noff the board: it needs a\ncorrugation valley here", color="#B00020", ha="right")
    s.notes(["FOLD-DOWN MECHANISM (SECTION):", f"1. Piano hinge (back edge, Z{t.SHELF_H}) on the pinhole wall.",
             f"2. In use: folds DOWN to horizontal, held level by {t.SHELF_STAY_N} SS chain stays from the wall above.",
             f"3. Transport: folds UP flat against the wall, under the chain anchors (board top Z{round(fold)}, front lip Z{round(D.STOWED)}); the cam latch holds it.",
             f"4. Evap cooler (top Z{top}) slides under the deployed shelf (underside Z{under}) — {under - top}mm clearance.",
             f"5. Cut through the left stay (X{cut}); the hinge fasteners of the next station (X{D.XS[0]:.0f}) are turned into the section. {LIP_NOTE}"])
    return s


def sheet3():
    parts, J = D.build(on_wall=True)
    s = Sheet(3, "DETAIL — PIANO HINGE (WALL LEAF DOWN) + STAY + TRANSPORT LATCH", "SECTION 1:1.5 · HINGE DETAIL 2:1 · LATCH 1:1", parts, J, size=(S.W + 330, S.H))
    k, x, y = 1 / 1.5, 92, 70
    z0 = 985
    v = s.view(x, y, 205, 308, k, -45, z0, "SECTION THROUGH THE LEFT STAY (1:1.5)\nhinge fasteners turned into the cut", look="left")
    v.see(only=["none"], solids=D.folded(parts, J, ("board",))[:1], fasteners=False, faint=True, zorder=1)
    v.cut(D.EYE_X[0], skip=("stay", "latch"), pull=46, leave=["Edge-lip screw"])
    v.see(["stay-1"], fasteners=False, zorder=7)
    L, R = x - 6, x + 212
    v.lead(-0.8, 1380, L, y + 296, "PINHOLE WALL", ha="right", color=C_DIM)
    v.lead(4, D.STAY_Z - 34, L, y + 216, f"{fmt_in(D.BT)} ANCHOR BAR across both chains, and the\nhinge's BACKING PLATE: welded to the wall's\nflats, TAPPED M8 (Sheet 5)", ha="right")
    v.lead(D.BT - t.SHELF_EYE_CUT_WALL + 0.5, D.STAY_Z, L, y + 250, f"4843T13 thread cut from {fmt_mm(EYE['L'])}\nto {fmt_mm(t.SHELF_EYE_CUT_WALL)}: tip inside the plate", ha="right")
    v.lead(44, D.STAY_Z + 18, x + 92, y + 296, "CHAIN WALL ANCHOR\n(M8 eye bolt, above the hinge)", color=STEEL)
    v.lead(41, 1200, x + 78, y + 100, "SHELF folded UP\n(transport — ghost;\nhinge opens flat)", color=GHOST)
    v.lead(150, 1208, x + 158, y + 196, "SS CHAIN STAY (tension)\ncarries the deployed load;\nslackens when shelf folds up", color=STEEL)
    v.lead(95, D.BOT + 5, R, y + 34, f"SHELF BOARD\n{fmt_mm(t.SHELF_T)} ply, no frame\n(tee-nut attach)", color="#5a4a18")
    v.lead(D.EYE_Y, D.TOP - 21, R, y + 14, f"M8 eye bolt 4843T13 in an M8 tee-nut,\nthread cut to {fmt_mm(t.SHELF_EYE_CUT_BOARD)}, flush below", color=STEEL)
    v.dv(R + 6, t.SHELF_H, D.STAY_Z, f"{fmt_mm(STAY_RISE)} — chain anchor above the hinge line", ref=(D.FRONT, 60))
    k, x, y = 2, 378, 92
    z0 = 996
    w = s.view(x, y, 146, 200, k, -9, z0, None, look="left")
    s.title(x + 73, y + 222, f"DETAIL — HINGE (2:1), cut at the screws (X{D.XS[0]:.0f})")
    w.cut(D.XS[0], skip=("stay", "latch"))
    w.cl(5, D.PIN_Z, 66, D.PIN_Z)
    w.dv(x + 152, D.M6_Z, D.PIN_Z, fmt_mm(D.GAUGE_WALL), ref=(30, 58), right=True)
    w.dh(D.PIN_Y, D.PIN_Y + D.GAUGE, y + 192, fmt_mm(D.GAUGE), ref=(D.PIN_Z, 1082))
    for a, b, q in ((0, D.BT, fmt_stock(D.BT)), (D.BT, D.BT + D.CT, fmt_stock(D.CT))):
        w.dh(a, b, y - 4 - (0 if a else 8), q, ref=D.HB_Z if not a else D.CLEAT_Z, above=False)
    w.lead(D.PIN_Y, D.PIN_Z + 2, x + 62, y + 216, "PIANO HINGE 14835A33\nwall leaf DOWN on the cleat,\nshelf leaf on the board top", color=STEEL)
    w.lead(D.BT + D.CT + 5, D.M6_Z, x + 88, y + 88, f"M6 × {fmt_mm(t.SHELF_HINGE_SCREW_L)} hex into the tapped cleat\n(tip {fmt_mm(-t.SHELF_HINGE_TAIL)} inside the plate's relief hole)")
    w.lead(D.BT + D.CT + 6, D.M8_Z, x + 88, y + 44, f"{fmt_in(D.CT)} HINGE CLEAT, tapped M6 for the wall leaf;\n{D.HINGE_N}× M8 × {fmt_mm(t.SHELF_CLEAT_BOLT_L)} + {t.SHELF_CLEAT_WASHER_N} washers through it into the\nplate, tip {fmt_mm(-t.SHELF_CLEAT_BOLT_TAIL)} inside its wall face")
    w.lead(D.PIN_Y + 28, D.BOT + 5, x + 118, y + 106, "M6 tee-nut 98965A320")
    w.lead(D.PIN_Y + 45, D.TOP + 11, x + 100, y + 206, f"{fmt_in(t.SHELF_BACK_LIP_T)} HDPE back lip,\nbutts the hinge leaf")
    x, y, k, z0 = 592, 170, 1, 1240
    q = s.view(x, y, 122, 166, k, -36, z0, f"TRANSPORT LATCH (1:1), board folded up\nand latched, cut at X{D.LX}", look="left")
    s.parts, s.js = D.stowed(parts, J)
    q.see(["latch"], fasteners=False, past=D.LX)
    q.cut(D.LX, ["wall", "anchor", "latch", "weld-latch", "board", "lip"], pull=32)
    R = x + 126
    q.lead(3, D.STAY_Z + 24, x + 60, y + 152, "ANCHOR BAR")
    q.lead(D.LY - 12, D.LA_TOP - 1, R, y + 142, f"STEEL ANGLE 2-1/2 × 2-1/2 × {fmt_in(D.LA_T)},\n{fmt_mm(D.LA_L)} long, welded to the bar (Sheet 5)")
    q.lead(D.LY + D.KL["out"], D.LZ + 2, R, y + 100, "CAM LATCH 4955N11,\nits longest cam fitted")
    q.lead(D.UNDER + 0.8, 1292, R, y + 24, f"FELT PAD {fmt_mm(D.PAD_T)}, under\nthe board (Sheet 4)")
    q.lead(20, D.STOWED - 2, x - 6, y + 40, "FRONT LIP", ha="right")
    q.lead(26, 1256, x - 6, y + 14, "WORK SURFACE\nfaces the wall", ha="right")
    tip = D.LZ - D.KL["cam_l"]
    q.dv(x + 124, tip, D.STOWED, fmt_mm(round(D.STOWED - tip, 1)), ref=(D.LY - D.KL["cam_far"], D.UNDER), right=True)
    q.dh(0, D.LY, y - 6, f"{fmt_mm(round(D.LY, 1))} to the angle's room face", ref=(z0, D.LA_Z0), above=False)
    x = 792
    q = s.view(x, y, 84, 166, k, D.LX + 42, z0, "THE SAME, from the room (1:1)\nclosed; dashed: open", look="near")
    q.see(["anchor", "latch", "board", "lip-front"], skip=["latch-pad"], fasteners=False)
    for p in D.latch(False):
        if p.key != "latch-body":
            lo, hi = K.bounds(p.solid)
            q.rect(lo[0], lo[2], hi[0] - lo[0], hi[2] - lo[2], fc="none", ec=C_OUT, lw=0.9, ls=(0, (4, 2)), zorder=20)
    s.parts, s.js = parts, J
    s.notes(["NOTES", f"The board's back edge is on the hinge pin line, {fmt_mm(round(D.PIN_Y, 1))} off the wall (plate + cleat + half the barrel), so its front edge is at Yd {fmt_mm(round(D.FRONT, 1))}. {LIP_NOTE}",
             "Chain 3392T51 with an 8947T25 quick link at each end; the link each quick link takes sets the level.",
             "Latch: a quarter turn of the handle. Down: the cam lies over the folded board's edge. Level: the board folds past it. The cam goes on its square pointing the same way as the handle.",
             "The latch's drawing gives no size for its flange, nut, clamp screw and the far face of the cam's tip (0.92in from the mounting face): they are scaled from it."])
    return s


TOL = ["GENERAL TOLERANCES + DATUMS (unless noted)",
       "Linear: ply cut ±0.5mm · steel plate cut ±0.3mm · Angular ±0.5°",
       f"Hole positions ±0.2mm · tee-nut pitch {fmt_mm(D.PITCH)} / gauge {fmt_mm(D.GAUGE)} (±0.2mm)",
       f"Tee-nut {fmt_dia(8)} (M6) / {fmt_dia(9.5)} (M8) +0.2/0 · hinge {fmt_dia(D.LEAF_HOLE)} clr ±0.2mm · cleat M8 {fmt_dia(D.CLEAT_M8_D)} clr ±0.2mm",
       "Datum A = board back (hinge) edge · B = left edge · plates: wall face",
       f"Deployed level ±1mm / {fmt_mm(t.SHELF_DEPTH)} depth (chain-set) · break edges 0.5mm"]


def datum(v, x, z, letter, dx, dz):
    """Datum feature: a triangle on the edge and a boxed letter (offsets in part mm)."""
    v.line([x, x + dx], [z, z + dz], clip=False)
    e = 5
    tri = [(x - e, z), (x + e, z), (x, z + (e if dz > 0 else -e) * 1.5)] if dx == 0 else [(x, z - e), (x, z + e), (x + (e if dx > 0 else -e) * 1.5, z)]
    v.poly(tri, fc=C_OUT, zorder=9).set_clip_on(False)
    v.text(x + dx, z + dz, letter, fs=9, bold=True, bbox=dict(fc="white", ec=C_OUT, lw=1, pad=2.5))


def sheet4():
    parts, J = D.build()
    s = Sheet(4, f"BOARD FABRICATION — {fmt_mm(t.SHELF_T)} UV-PLY (cut + tee-nut drill)", "TOP VIEW 1:2 · SECTIONS 1:1", parts, J)
    s.HATCHED = True
    k, x, y = 1 / 2, 70, 212
    x0, y0 = D.X0 - 10, D.PIN_Y - 6
    v = s.view(x, y, 310, 125, k, x0, y0, "BOARD WITH ITS LIPS — TOP VIEW (1:2), bare holes", look="top", shop="top view")
    v.see(["board", "lip"], fasteners=False, mono=True)
    v.see(["lip"], fasteners=False)
    for j in J:
        if j.name == "Edge-lip screw":
            e = P.move(j.at, j.d, j.cat["L"])
            v.line([j.at[0], e[0]], [j.at[1], e[1]], lw=1.3, zorder=9)
        if j.name == "Back-lip screw":
            v.circle(j.at[0], j.at[1], j.cat["d"] / 2, ls=(0, (2, 1.5)), lw=0.7)
    Y = D.PIN_Y
    stations = [D.X0, *D.XS, D.X1]
    for a, b in zip(stations, stations[1:]):
        v.dh(a, b, y - 7, fmt_mm(b - a), ref=(Y if a == D.X0 else Y + D.GAUGE, Y if b == D.X1 else Y + D.GAUGE), above=False)
    v.dh(D.X0, D.X1, y - 18, fmt_mm(t.SHELF_W), ref=Y, above=False)
    v.dv(x - 5, Y, Y + D.GAUGE, fmt_mm(D.GAUGE), ref=(D.X0, D.XS[0]))
    v.dv(x - 17, Y, D.EYE_Y, fmt_mm(t.SHELF_DEPTH - D.EYE_IN[1]), ref=(D.X0, D.EYE_X[0]))
    v.dv(x - 29, Y, D.FRONT, fmt_mm(t.SHELF_DEPTH), ref=D.X0)
    L0, L1, ys = D.X0 - t.SHELF_LIP_T, D.X1 + t.SHELF_LIP_T, t.lip_screw_xs(Y + D.LEAF, D.FRONT)
    e, bx = t.SHELF_LIP_SCREW_END, t.lip_screw_xs(D.X0, D.X1)
    step = lambda q: f"{len(q) - 1}× {fmt_mm(round(q[1] - q[0], 1))} = {fmt_mm(round(q[-1] - q[0], 1))}"
    fe = t.SHELF_FRONT_LIP_SCREW_END
    fx, back = t.lip_screw_xs(L0, L1, fe), Y + D.LEAF + t.SHELF_BACK_LIP_T / 2
    v.dh(L0, fx[0], y + 134, fmt_mm(fe), ref=D.FRONT + t.SHELF_LIP_T)
    v.dh(fx[0], fx[-1], y + 134, f"{step(fx)} (front lip screws)", ref=D.FRONT + t.SHELF_LIP_T, shift=-85)
    v.dh(D.X0, bx[0], y + 45, fmt_mm(e), ref=back, lbl_bg=True)
    v.dh(bx[0], bx[-1], y + 45, f"{step(bx)} (back lip screws)", ref=back, lbl_bg=True)
    v.dv(x + 200, Y, back, fmt_mm(round(back - Y, 1)), ref=bx[2], right=True, lbl_bg=True)
    v.dv(x + 311, Y + D.LEAF, ys[0], fmt_mm(e), ref=L1, right=True)
    v.dv(x + 311, ys[0], ys[1], fmt_mm(round(ys[1] - ys[0], 1)), ref=L1, right=True)
    top = y + 124
    v.dh(D.X0, D.EYE_X[0], top, fmt_mm(D.EYE_IN[0]), ref=(D.FRONT, D.EYE_Y))
    v.dh(D.EYE_X[1], D.X1, top, fmt_mm(D.EYE_IN[0]), ref=(D.EYE_Y, D.FRONT))
    R = x + 322
    v.lead(D.EYE_X[1], D.EYE_Y, R, y + 112, f"2× {fmt_dia(9.5)} M8 tee-nut — front corner\n(M8 eye bolt 4843T13 → chain)")
    v.lead(D.X1 + 2, D.PIN_Y + 140, R, y + 82, f"{fmt_in(t.SHELF_LIP_T)} HDPE edge lips, {fmt_mm(t.SHELF_LIP_EDGE_H)} tall\n(front + ends, on the ply edge)")
    v.lead(D.X1 - 13, D.PIN_Y + D.LEAF + 6, R, y + 52, f"{fmt_in(t.SHELF_BACK_LIP_T)} HDPE back lip on the top,\nbutts the hinge leaf")
    v.lead(D.XS[-1], Y + D.GAUGE, R, y + 26, f"{fmt_num(D.HINGE_N)}× {fmt_dia(8)} M6 tee-nut, hinge row")
    py = D.FRONT + t.SHELF_LIP_T - t.SHELF_LATCH_PAD_IN - D.PAD_W
    v.rect(D.LX - D.PAD_L / 2, py, D.PAD_L, D.PAD_W, fc="none", ec=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=7)
    v.dh(D.X0, D.LX - D.PAD_L / 2, y + 72, fmt_mm(D.LX - D.PAD_L / 2 - D.X0), ref=(D.FRONT, py))
    v.lead(D.LX, py, x + 150, y + 90, f"FELT PAD on the UNDERSIDE, {fmt_num(D.PAD_L)} × {fmt_mm(D.PAD_W)}, {fmt_mm(t.SHELF_LATCH_PAD_IN)} in from\nthe front lip's face: the latch's cam lands here", ha="right")
    v.poly([(D.X1 - 25, Y), (D.X1 - 15, Y), (D.X1 - 20, Y - 7)], fc=C_OUT, zorder=9).set_clip_on(False)
    v.line([D.X1 - 20, D.X1 + 30], [Y - 7, Y - 7], clip=False)
    v.text(D.X1 + 30, Y - 7, "A", fs=9, bold=True, bbox=dict(fc="white", ec=C_OUT, lw=1, pad=2.5))
    datum(v, D.X0, D.FRONT - 55, "B", -20, 0)
    # sections at true size
    y = 82
    front, gap = D.FRONT + t.SHELF_LIP_T, lambda a, b: f"{abs(a - b):.0f}mm"
    s.title(60, y + 102, "SECTIONS THROUGH THE BOARD (1:1), each fastener in its own cut", ha="left")
    cuts = []
    for x, w, y0, at, name in ((60, 84, D.PIN_Y - 12, D.XS[0], "AT A HINGE TEE-NUT"), (172, 84, D.PIN_Y - 12, bx[0], f"AT A BACK LIP SCREW,\n{gap(bx[0], D.XS[0])} beside the hinge tee-nut"),
                               (284, 70, front - 62, D.EYE_X[0], "AT A FRONT CORNER\nEYE BOLT"), (382, 70, front - 62, fx[0], f"AT A FRONT LIP SCREW,\n{gap(fx[0], D.EYE_X[0])} beside the eye bolt")):
        cuts.append(s.view(x, y, w, 88, 1, y0, D.BOT - 16, None, look="left"))
        cuts[-1].cut(at, ["board", "lip"])
        s.text(x + w / 2, y + 90, name, fs=6.6, ha="center", va="bottom", bold=True)
    p, u, _, f = cuts
    f.dv(460, D.BOT, D.BOT + t.SHELF_T / 2, fmt_mm(t.SHELF_T / 2), ref=front, right=True)
    f.dv(470, D.BOT, D.TOP, fmt_mm(t.SHELF_T), ref=D.FRONT, right=True)
    f.dv(480, D.BOT, D.TOP + t.SHELF_LIP_H, fmt_mm(t.SHELF_LIP_EDGE_H), ref=front, right=True)
    p.dh(D.PIN_Y, D.PIN_Y + D.LEAF, y - 2, f"{fmt_stock(D.LEAF)} hinge leaf", ref=D.BOT, above=False)
    p.dh(D.PIN_Y + D.LEAF, D.PIN_Y + D.LEAF + t.SHELF_BACK_LIP_T, y + 62, fmt_stock(t.SHELF_BACK_LIP_T), ref=D.TOP + 15)
    u.lead(D.PIN_Y + D.LEAF + 6.4, D.BOT + 6, 206, y + 4, f"#8 × 1-1/4in flat-head (90031A201), up through\nthe ply, {fmt_mm(t.SHELF_BACK_LIP_BITE)} into the lip")
    f.lead(D.FRONT - 6, D.BOT + 9, 384, y + 4, "#6 × 5/8in rounded-head (91070A252)", ha="left")
    s.notes([f"BOARD FAB — {fmt_mm(t.SHELF_T)} UV-coated white ply; ply-primary (NO steel frame). Seal all cut edges with G/flex 650 epoxy (panel kit surplus).",
             f"HINGE ROW (back/bottom edge): {fmt_num(D.HINGE_N)}× {fmt_dia(8)} M6 pronged tee-nut (98965A320) at {fmt_mm(D.PITCH)} pitch, {fmt_mm(D.HINGE_IN)} side margin — seat from the BACK face.",
             f"Piano hinge 14835A33 (extra-clearance) supplied BLANK — {fmt_in(D.OPEN)} open / {fmt_in(D.LEAF)} leaf. Hinge row sits {fmt_mm(D.GAUGE)} off the back edge (full ply edge distance; the tee-nut flange seats clear of the edge); drill both leaves to this pitch. M6 × {fmt_mm(t.SHELF_HINGE_SCREW_L)} 18-8 hex screws into the tee-nuts.",
             f"SPILL LIP (closed tray; HDPE is inert in the splash zone and takes no glue — screws hold it): front + ends = {fmt_in(t.SHELF_LIP_T)} × {fmt_mm(t.SHELF_LIP_EDGE_H)} strips (light-trap housing sheet offcut) on the ply EDGE faces, underside flush, {fmt_mm(t.SHELF_LIP_H)} proud; {t.SHELF_EDGE_LIP_SCREW_N}× #6 × 5/8in rounded-head (91070A252) sideways, {fmt_in(t.SHELF_EDGE_LIP_BITE)} into the ply edge. "
             f"Back lip = {fmt_in(t.SHELF_BACK_LIP_T)} × {fmt_mm(t.SHELF_LIP_H)} HDPE (tray-gutter-shim offcut) on the top, butting the {fmt_in(D.LEAF)} hinge leaf; {t.SHELF_BACK_LIP_SCREW_N}× #8 × 1-1/4in flat-head (90031A201) up through the ply, {fmt_mm(t.SHELF_BACK_LIP_BITE)} into the lip, on a Sikaflex-1a bead. Lip screws ≤ {fmt_mm(t.SHELF_LIP_SCREW_PITCH)} pitch, {fmt_mm(t.SHELF_LIP_SCREW_END)} in from each lip end, the front lip's {fmt_mm(t.SHELF_FRONT_LIP_SCREW_END)}. "
             f"Front corners: {len(D.EYE_X)}× {fmt_dia(9.5)} M8 pronged tee-nut (98965A106) for the M8 chain eye bolts (4843T13; cut the {fmt_mm(EYE['L'])} thread to {fmt_mm(t.SHELF_EYE_CUT_BOARD)}, flush with the ply underside)."], TOL)
    return s


def sheet5():
    parts, J = D.build()
    s = Sheet(5, "WALL PLATE + ANCHOR BAR + HINGE CLEAT + LATCH ANGLE + PIANO HINGE DRILLING", "PLATES + HINGE 1:2 · LATCH ANGLE 1:1", parts, J, size=(S.W + 60, S.H + 14))
    s.MONO = True
    k, x = 1 / 2, 70
    X = [D.X1, *reversed(D.XS), D.X0]                      # left to right on the page

    def strip(y, z0, h, title):
        v = s.view(x, y, 304, h * k, k, D.X1 + 4, z0, None, look="near")
        s.title(x, y + h * k + 4, title, ha="left")
        return v

    def chain(v, y, z, refs, total):
        for a, b in zip(X, X[1:]):
            v.dh(a, b, y - 5, fmt_mm(abs(b - a)), ref=(z if a == D.X1 else refs, z if b == D.X0 else refs), above=False)
        v.dh(D.X1, D.X0, y - 15, total, ref=z, above=False)
    R = x + 312
    y = 394
    c = strip(y, D.CLEAT_Z - 4, 68, f"HINGE CLEAT — {fmt_in(D.CT)} steel, {fmt_mm(t.SHELF_W)} long (the {fmt_in(D.LEAF)} wall leaf bolts to it)")
    c.see(["cleat"], fasteners=False, mono=True)
    for q in D.XS:
        c.thread_end(q, D.M6_Z, 6)
    chain(c, y, D.CLEAT_Z, D.M8_Z, fmt_mm(t.SHELF_W))
    c.dv(x - 4, D.M6_Z, D.PIN_Z, fmt_mm(D.GAUGE_WALL), ref=(D.XS[-1], D.X1))
    c.dv(x - 16, D.CLEAT_Z, D.M8_Z, fmt_mm(D.CLEAT_M8_Z), ref=(D.X1, D.XS[-1]))
    c.dv(x - 28, D.CLEAT_Z, D.PIN_Z, fmt_mm(D.CLEAT_H), ref=D.X1)
    c.lead(D.XS[0], D.M6_Z, R, y + 32, f"hinge-screw holes — {D.HINGE_N}× TAPPED M6 (Ø5 tap drill)\nat {fmt_mm(D.PITCH)} (wall leaf → cleat)")
    c.lead(D.XS[0], D.M8_Z, R, y + 10, f"{D.HINGE_N}× {fmt_dia(D.CLEAT_M8_D)} clear → TAPPED M8 backing plate")
    y = 326
    b = strip(y, D.HB_Z - 4, 68, f"HINGE-BACKING PLATE — {fmt_in(D.BT)}; {D.HINGE_N}× TAPPED M8, {D.HINGE_N}× {fmt_dia(D.RELIEF)} thru")
    b.see(["backing"], fasteners=False, mono=True)
    b.see(["weld-hinge-1", "weld-hinge-2"], fasteners=False)
    b.lead(t.SHELF_FLATS_X[0] - 12, D.HB_Z + D.HB_H + 1, R, y + 40, f"WELD {fmt_mm(t.SHELF_WELD_LEG)} fillet × {fmt_mm(t.SHELF_WELD_HINGE_L)}, top and bottom, on each wall flat (2)", color=S.WELD)
    for q in D.XS:
        b.thread_end(q, D.M8_Z, 8)
    chain(b, y, D.HB_Z, D.M8_Z, fmt_mm(t.SHELF_W))
    b.dv(x - 4, D.HB_Z, D.M8_Z, fmt_mm(D.HB_H / 2), ref=(D.X1, D.XS[-1]))
    b.dv(x - 16, D.HB_Z, D.HB_Z + D.HB_H, fmt_mm(D.HB_H), ref=D.X1)
    b.dv(x + 308, D.M6_Z, D.HB_Z + D.HB_H, fmt_mm(D.HB_Z + D.HB_H - D.M6_Z), ref=(D.XS[0], D.X0), right=True)
    y, z0, z1 = 250, D.STAY_Z - D.ANCHOR / 2, D.STAY_Z + D.ANCHOR / 2
    bx0, bx1 = D.BAR_X0, D.BAR_X0 + t.SHELF_ANCHOR_L
    a = s.view(x - 5, y, 314, 44, k, bx1 + 4, z0 - 4, None, look="near")
    s.title(x, y + 48, f"CHAIN-ANCHOR BAR ×1 — {fmt_in(D.BT)} steel; {t.SHELF_STAY_N}× TAPPED M8", ha="left")
    a.see(["anchor"], fasteners=False, mono=True)
    a.see(["weld-anchor"], fasteners=False)
    for q in D.EYE_X:
        a.thread_end(q, D.STAY_Z, 8)
    a.rect(D.LX - D.LA_L / 2, D.LA_TOP - D.LA_T, D.LA_L, D.LA_T, fc="none", ec=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=8)
    a.see(["weld-latch"], fasteners=False)
    e1, e0 = D.LX + D.LA_L / 2, D.LX - D.LA_L / 2
    run = [(bx1, z0), (D.EYE_X[1], D.STAY_Z), (e1, D.LA_TOP), (e0, D.LA_TOP), (D.EYE_X[0], D.STAY_Z), (bx0, z0)]
    for (p0, za), (p1, zb) in zip(run, run[1:]):
        a.dh(p0, p1, y - 5, fmt_mm(p0 - p1), ref=(za, zb), above=False)
    a.dh(bx1, bx0, y - 15, fmt_mm(bx1 - bx0), ref=z0, above=False)
    a.dv(x - 9, z0, D.STAY_Z, fmt_mm(D.ANCHOR / 2), ref=(bx1, D.EYE_X[1]))
    a.dv(x - 33, z0, z1, fmt_mm(D.ANCHOR), ref=bx1)
    a.dv(x - 21, z0, D.LA_TOP, fmt_mm(D.LA_TOP - z0), ref=(bx1, e1))
    a.lead(e1, D.LA_TOP + 1, x + 158, y + 30, f"LATCH ANGLE (dashed), WELD {fmt_mm(t.SHELF_WELD_LEG)}\nfillet × {fmt_mm(D.LA_L)}, above and below its leg", ha="right", color=S.WELD)
    a.lead(D.EYE_X[0], D.STAY_Z, R, y + 30, f"TAPPED M8 — chain eye bolt,\nthread cut to {fmt_mm(t.SHELF_EYE_CUT_WALL)}")
    a.lead(t.SHELF_FLATS_X[0] - 12, z0 - 1, R, y + 4, f"WELD {fmt_mm(t.SHELF_WELD_LEG)} fillet × {fmt_mm(t.SHELF_WELD_HINGE_L)}, top and bottom,\non each wall flat (2)", color=S.WELD)
    bx, by = 444, 238
    f = s.view(bx, by, D.LA_L + 8, D.LA_LEG + 8, 1, e1 + 4, D.LA_Z0 - 4, None, look="near")
    s.title(bx, by + D.LA_LEG + 12, "LATCH ANGLE ×1 (1:1), from the room", ha="left")
    f.see(["latch-angle"], fasteners=False, mono=True)
    f.dh(e1, D.LX, by - 5, fmt_mm(D.LA_L / 2), ref=(D.LA_Z0, D.LZ), above=False)
    f.dh(e1, e0, by - 15, fmt_mm(D.LA_L), ref=D.LA_Z0, above=False)
    f.dv(bx - 4, D.LA_Z0, D.LZ, fmt_mm(D.LZ - D.LA_Z0), ref=(e1, D.LX))
    f.dv(bx - 16, D.LA_Z0, D.LA_TOP, fmt_stock(D.LA_LEG), ref=e1)
    f.lead(D.LX - 6, D.LZ + 5, bx + D.LA_L + 14, by + 52, f"{fmt_dia(round(D.KL['body_d'] + t.SHELF_LATCH_HOLE_CLR, 1))} hole with four flats,\n{fmt_mm(round(D.KL['body_af'] + t.SHELF_LATCH_HOLE_CLR, 1))} across: take its\nshape off the real latch")
    gx, gy = bx + 86, by - 96
    g = s.view(gx - 82, gy, D.LY + 8, D.LA_LEG + 8, 1, -4, D.LA_Z0 - 4, None, look="left")
    s.title(gx - 82, gy + D.LA_LEG + 10, "ITS END (1:1), wall at the left", ha="left")
    r = (D.KL["body_d"] + t.SHELF_LATCH_HOLE_CLR) / 2
    g.poly([(D.BT, D.LA_TOP), (D.LY, D.LA_TOP), (D.LY, D.LA_Z0), (D.LY - D.LA_T, D.LA_Z0), (D.LY - D.LA_T, D.LA_TOP - D.LA_T), (D.BT, D.LA_TOP - D.LA_T)], fc="white", ec=C_OUT, lw=0.9)
    for z in (D.LZ - r, D.LZ + r):
        g.ax.plot([D.LY - D.LA_T, D.LY], [z, z], color=C_OUT, lw=0.7, ls=(0, (3, 2)), zorder=5)
    g.cl(D.LY - D.LA_T - 5, D.LZ, D.LY + 5, D.LZ)
    g.dh(D.BT, D.LY, gy - 5, f"{fmt_mm(round(D.LY - D.BT, 1))}, trimmed", ref=(D.LA_TOP - D.LA_T, D.LA_Z0), above=False)
    g.lead(D.LY, D.LA_TOP - D.LA_T / 2, gx + 14, gy + 58, f"{fmt_stock(D.LA_T)} thick")
    g.lead(D.LY, D.LZ + r - 1, gx + 14, gy + 14, "the latch's hole")
    s.text(gx + 14, gy + 46, f"2-1/2 × 2-1/2 × {fmt_in(D.LA_T)} steel\nangle, one leg trimmed.\nTack it with the real shelf\nfolded up, then weld", fs=6.2)
    y = 176
    q = strip(y, D.PIN_Z - 44, 88, "PIANO HINGE DRILLING — blank 14835A33 extra-clearance, opened flat (drill BOTH leaves)")
    q.see(["leaf-wall"], solids=D.folded(parts, [], ("leaf-shelf",)), fasteners=False)
    q.cl(D.X1 + 8, D.PIN_Z, D.X0 - 8, D.PIN_Z)
    chain(q, y, D.PIN_Z - D.LEAF, D.M6_Z, f"{fmt_mm(t.SHELF_W)} (3ft stock, cut)")
    q.dv(x - 4, D.PIN_Z, D.PIN_Z + D.GAUGE, fmt_mm(D.GAUGE), ref=(D.X1, D.XS[-1]))
    q.dv(x - 4, D.M6_Z, D.PIN_Z, fmt_mm(D.GAUGE_WALL), ref=(D.XS[-1], D.X1))
    q.dv(x - 18, D.PIN_Z - D.LEAF, D.PIN_Z + D.LEAF, f"{fmt_stock(D.OPEN)} open", ref=D.X1)
    q.lead(D.XS[0], D.PIN_Z + D.GAUGE, R, y + 42, "SHELF LEAF → board tee-nut row (Sheet 4)")
    q.lead(D.XS[0], D.M6_Z, R, y + 6, "WALL LEAF → the cleat holes (above)")
    q.lead(D.XS[0] - 2, D.PIN_Z + D.GAUGE - 2, R, y + 30, f"{fmt_dia(D.LEAF_HOLE)} clear (M6), both leaves")
    s.notes([f"HINGE DRILLING — drill BOTH leaves {D.HINGE_N}× at {fmt_mm(D.PITCH)} pitch, {fmt_mm(D.HINGE_IN)} margin. Off the pin line: {fmt_mm(D.GAUGE)} on the shelf leaf, {fmt_mm(D.GAUGE_WALL)} on the wall leaf, so its screw heads clear the board. Shelf leaf → board tee-nuts (Sheet 4); wall leaf → the tapped cleat above.",
             f"M6 × {fmt_mm(t.SHELF_HINGE_SCREW_L)} 18-8 hex screws on both leaves; on the wall leaf no washer — the tip ends {fmt_mm(-t.SHELF_HINGE_TAIL)} inside the {fmt_dia(D.RELIEF)} relief hole in the backing plate (welded to the wall crests), so nothing stands behind it.",
             f"Open {fmt_in(D.OPEN)} / leaf {fmt_in(D.LEAF)} / barrel {D.BARREL / 25.4:.3f}in (extra-clearance). Deburr; keep the knuckle clear.",
             f"The plates are seen from inside the container, facing the wall. Both are welded on the same {len(t.SHELF_FLATS_X)} wall flats, drawn at X{' and X'.join(str(q) for q in t.SHELF_FLATS_X)}: find them on the container first."], TOL)
    return s


SHEETS = {f"shelf-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5), 1)}
