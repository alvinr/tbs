# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_sheets_b.py — the IBC support frame's weld map, ring and bracket details, and datums, from ibc_def.py."""
import ibc_def as D
import ibc_frame_cutlist as cl
import ibc_notes as N
import kernel as K
import sheet as S
import tbs_constants as t
from ibc_sheets_a import BASE, BX, FX, GREY, SQ, TOP, YF, YN, Z3, Sheet, parts
from tbs_constants import C_CL, C_DIM
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_stock

RED = S.WELD


def mark(v, *keys, lw=2.0):
    """Weld runs drawn heavy enough to see at the map's scale."""
    for p in v.s.parts:
        if p.make == "weld" and any(p.key.startswith(q) for q in keys):
            a, b, c, d = v.ext(p.key)
            if p.key.startswith("w3"):                      # two runs, along the cleat's top and bottom edges
                for z in (c, d):
                    v.line([a, b], [z, z], color=RED, lw=lw, zorder=12)
            else:
                v.rect(a, c, b - a, d - c, fc="none" if min(b - a, d - c) > 12 else RED, ec=RED, lw=lw * 0.6, zorder=12)


def sheet6():
    P, J = parts()
    s = Sheet(6, "WELD MAP — W1–W9 LOCATIONS + SCHEDULE", "1:9 — weld runs drawn heavy", P, J)
    k, z0, h = 1 / 9, -40, 268
    v = s.view(36, 118, 270, h, k, 2395, z0, "FRONT PAIR + RETAINING BARS (looking toward the sealed end)", look="right")
    front = ["up-nf", "up-ff", "rail-bot-y-f", "rail-top-y-f", "sub", "foot-nf", "foot-ff", "bar", "bc-", "wh-plate", "wh-leg", "wh-fp", "lash"]
    v.see(front, lw=0.5, fasteners=False)
    mark(v, "w1-top-y-f", "w9", "w2-nf", "w2-ff", "w3", "w4-", "w5")
    v.cl(1181, z0 + 10, 1181, TOP + 40)
    v.text(1181, 1150, "CORRIDOR\n(rings tie\nthe uprights)", fs=6, color=C_DIM, bg=True)
    v.text(1816, D.bar_z(4) + 130, "FAR RETAINING BARS (×2/tier)", fs=6.4, color=C_DIM)
    v.text(546, D.bar_z(4) + 130, "NEAR RETAINING BARS (×2/tier)", fs=6.4, color=C_DIM)
    v.lead(YF - 25, TOP - 90, 130, 384, "FAR UPRIGHT", ha="right", color=C_DIM)
    v.lead(YN + 25, TOP - 90, 214, 384, "NEAR UPRIGHT", color=C_DIM)
    v.lead(YN + SQ, TOP - 40, 214, 366, f"W1 (×{N.N_W1} SHS ring-rail ends)", fs=7, va="top")
    v.lead(YF, D.bar_z(3) + 60, 118, 262, f"W3 (×{N.N_BAR} cleats,\ntop + bottom edges)", ha="right", fs=7)
    v.lead(1842, D.LASH_Z - 14, 82, 262, f"W4 (×{len(t.IBC_LASH_RING_YDS)} rings,\ntop tier)", ha="right", fs=7)
    v.lead(12, D.bar_z(2) + 20, 292, 214, f"W5 (×{N.N_BAR} hangers)", ha="right", fs=7)
    v.lead(YN + SQ + 3, BASE + 15, 214, 150, f"W9 (×{N.N_W9} front bottom\nrail ends)", fs=7)
    v.lead(YF + 2, BASE + 3, 118, 150, f"W2 (×{len(D.FEET)} feet)", ha="right", fs=7)
    v.lead(YF - 5, 4, 118, 134, "FLOOR-ANCHOR SUB-PLATE (self-taps\nto the cross-members, FA1; feet\nbolt to it, FA2 — posts cut shorter\nby the plate thickness)", ha="right", color=C_DIM, fs=6)
    b = s.view(352, 118, 62, h, k, 1460, z0, f"BACK PAIR\n({fmt_mm(BX - FX)} behind)", look="right")
    b.see(["up-nb", "up-fb", "rail-bot-y-b", "rail-top-y-b", "sub", "foot-nb", "foot-fb", "rpb"], past=FX + SQ + 40, lw=0.5, fasteners=False)
    mark(b, "w1-bot-y-b", "w1-top-y-b", "w2-nb", "w2-fb")
    for side, ys in (("n", YN + SQ), ("f", YF - SQ)):
        for i in (1, 2, 3):
            _, _, c, d = b.ext(f"rpb-{side}-{i}")
            b.line([ys, ys], [c, d], color=RED, lw=2.4, zorder=12)
    b.lead(YF - SQ, D.cp.SHIRT_CLEAT_Z_FAR[-1] + 60, 350, 300, "W7 (×6 rear-\npanel brackets,\ncorridor faces)", ha="right", fs=7)
    b.lead(YN + SQ, TOP - 25, 417, 372, "W1", fs=7)
    b.lead(YN - 2, BASE + 3, 417, 150, "W2", fs=7)
    c = s.view(446, 118, 74, h, k, 4600, z0, "FAR PAIR, FROM THE CORRIDOR", look="far")
    c.see(["up-ff", "up-fb", "rail-bot-x-f", "rail-top-x-f", "sub", "foot-ff", "foot-fb", "rpb-f"], lw=0.5, fasteners=False)
    mark(c, "w1-bot-x-f", "w1-top-x-f", "w2-ff", "w2-fb")
    for i in (1, 2, 3):
        a, _, lo, hi = c.ext(f"rpb-f-{i}")
        for x in (a, a + t.STEEL_ANGLE_LEG):
            c.line([x, x], [lo, hi], color=RED, lw=1.6, zorder=12)
    c.text(FX + SQ / 2, 1200, "FRONT", fs=6, color=C_DIM, rotation=90)
    c.text(BX + SQ / 2, 1300, "BACK", fs=6, color=C_DIM, rotation=90)
    c.lead(FX + SQ, TOP - 60, 472, 330, "W1, both ends\nof the X rails", fs=7, va="top")
    c.lead(BX + D.cp.EQT + 12, D.cp.SHIRT_CLEAT_Z_FAR[0] + 20, 478, 200, "W7, both\nleg edges", fs=7, va="top")
    s.text(278, 110, "W5 — wall-hanger L-cleat ↔ inside plate (off-frame; see Plate Schedule, Plate 3)   ·   W6 — ribbon cross-beam ↔ walkway bearer (plumbing-corridor ribbon, not the tote frame)\n"
           "W8 — walkway-arm CJ end-plate ↔ arm (on the arm weldment; Sheet 5)", fs=6.2, color=C_DIM, ha="center")
    s.notes(N.WELDS)
    return s


def sheet8():
    P, J = parts(boards=True)
    s = Sheet(8, "FABRICATION DETAILS — LASH RINGS + PANEL BRACKETS", "A 1.3:1, bar face 1:4 · B 1.3:1 · C 1.25:1 · D 1.6:1", P, J)
    y1, y2 = t.IBC_LASH_RING_YDS[:2]
    n_ring, L = len(t.IBC_LASH_RING_YDS), t.STEEL_ANGLE_LEG
    a = s.view(72, 238, 84, 160, 1.3, 4632, 1440, f"DETAIL A — LASH RINGS\n(2/bar, top tier, ×{n_ring}, W4) — END SECTION", look="far")
    a.cut(y1 + 0.01, only=("bar-n-3", "lash-clip-1", "w4-1"), beyond=False)
    a.see(["lash-ring-1"], zorder=5)
    a.text(D.BAR_X + D.BAR_D + 1, Z3 + D.BAR_H + 7, "+X (tote) →", fs=6.2, color=C_DIM, ha="right")
    a.text(D.BAR_X + D.BAR_D / 2, Z3 + 25, "bar", fs=6.2, color=C_DIM)
    a.lead(D.BAR_X - 1.5, D.LASH_Z + t.LT_STAY_RING_BASE_W / 2 + 1, 16, 372, f"base FILLET {t.IBC_WELD_LEG['W4']}mm\nALL-AROUND to the\nbar FRONT face\n(W4)", va="top")
    a.dh(D.BAR_X - t.LT_STAY_RING_BASE_H, D.BAR_X, 384, fmt_stock(t.LT_STAY_RING_BASE_H), ref=D.LASH_Z + 12)
    a.lead(D.LEG_X, 1462, 16, 262, "ring hangs down\nuntil a strap\npulls it up")
    f = s.view(20, 128, 285, 50, 1 / 4, 1128, 1420, "NEAR BAR — FRONT FACE (1:4; on the top tier's LOWER bar only, far bar = mirror)", look="right")
    f.see(["bar-n-3", "lash-ring-1", "lash-ring-2", "lash-clip-1", "lash-clip-2", "bc-fp-n-3", "bc-pk-n-3", "bc-leg-n-3", "up-nf", "wh-plate-n-3", "wh-fp-n-3", "wh-leg-n-3"])
    for p, q in ((D.HT, y1), (y1, y2), (y2, YN)):
        f.dh(q, p, 122, fmt_mm(q - p), ref=1500, above=False)
    f.text(D.HT + 4, 1566, "inside plate", fs=6.2, color=C_DIM, ha="right", va="bottom")
    f.text(YN - 3, 1566, "upright face", fs=6.2, color=C_DIM, ha="left", va="bottom")
    b = s.view(182, 238, 160, 160, 1.3, y1 + 61.5, 1440, "DETAIL B — LASHING RING, W4 (1.3:1)", look="right")
    b.see(["bar-n-3", "lash-ring-1", "lash-clip-1", "w4-1"])
    b.text(y1 + 40, Z3 + 44, N.BAR_STOCK, fs=6.2, ha="left", va="center")
    b.dv(176, Z3, Z3 + D.BAR_H, fmt_stock(D.BAR_H), ref=y1 + 61)
    lo = D.LASH_Z - D.RING_OUT
    b.dh(y1 + t.LT_STAY_RING_W / 2, y1 - t.LT_STAY_RING_W / 2, 233, fmt_mm(t.LT_STAY_RING_W), ref=lo + 14, above=False)
    b.lead(y1 + 20, lo + 5, 186, 246, f"{fmt_in(t.LT_STAY_RING_ROD)} ROD RING,\n{fmt_mm(t.LT_STAY_RING_H)} high")
    b.lead(y1 - t.LT_STAY_RING_BASE_L / 2 - 1, D.LASH_Z - 6, 318, 296, f"W4 — {t.IBC_WELD_LEG['W4']}mm\nFILLET, ALL-\nAROUND THE\nBASE (×{n_ring})", va="top")
    b.dh(y1 + t.LT_STAY_RING_BASE_L / 2, y1 - t.LT_STAY_RING_BASE_L / 2, 390, f"{fmt_stock(t.LT_STAY_RING_BASE_L)} CLIP", ref=D.LASH_Z + 12)
    s.text(262, 222, f"McMaster 3028T31 · ring {t.DRING_3028T31_WLL_LB:,} lb WLL · assembly {t.STRAP_ASSY_WLL_LB:,} lb\n(~{t.STRAP_ASSY_WLL_KG:,} kg), ring-limited · grind zinc first", fs=6.4, ha="center", color=C_DIM)
    e, y, zm = D.cp.EQT, YN + SQ, D.cp.SHIRT_CLEAT_Z[0] + (D.cp.SHIRT_CLEAT_H + cl.REAR_BRK_H) / 2 - D.RP1_DOWN
    c = s.view(384, 250, 152, 150, 1.25, 5060, 1058, f"DETAIL C — REAR-PANEL BRACKET, PLAN (RP1–3, ×{cl.geometry()['n_rear_brk']})", look="top")
    c.cut(zm + 0.01, only=("up-nb", "rpb-n-1", "w7-n-1", "ply-shirt", "ply-block", "ply-rear"), pull=D.cp.SHIRT_SCREW_DZ + 6)
    c.text(D.cp.SHIRT_X + e / 2, y + 62, "SHIRT", fs=6.2, rotation=90, bg=True)
    c.text(BX + e / 2, y + 62, "REAR\nPANEL", fs=6.2, rotation=90, bg=True)
    c.text(BX + 16, y - 9, "BACK\nUPRIGHT", fs=6.2)
    c.text(5122, 1175, "corridor ← −X  ·  +X → sealed end", fs=6.2, color=C_DIM)
    c.dh(D.cp.SHIRT_X + e, BX, 288, f"{fmt_mm(BX - D.cp.SHIRT_X - e)}\n(2 PLY)", ref=y, above=False)
    c.lead(BX + e + t.STEEL_ANGLE_T + 4, y + L / 2, 494, 378, f"RP1: #14 × ¾in\nrounded head, from\nthe sealed-end side:\nupstand ({fmt_dia(t.SMS14_CLR_D)}) →\nrear panel", va="top")
    c.lead(BX + e + L - 2, y + 1, 490, 250, f"ONE 1×1×3/16in\nANGLE: leg on the\nupright face toward\nthe sealed end,\nfillet both\nedges (RP2/W7);\nply edge {fmt_mm(t.W7_PLY_CHAMFER)} × 45°", va="bottom")
    c.lead(D.cp.SHIRT_X + 1, y + D.cp.SHIRT_SCREW_YD, 372, 272, f"RP3 (×{D.cp.SHIRT_SCREW_N}): #8 × 1-1/4in,\nabove + below this cut: shirt →\nblock and rear panel → block", va="top")
    d = s.view(352, 118, 180, 100, 1.6, 4668, 1035, f"DETAIL D — SIDE-PANEL PIPE-RUN L-BRACKET (SP1/SP2, ×{cl.geometry()['n_side_brk']}) — PLAN\nside-wall boards carry PIPE runs, NOT pumps", look="top")
    d.cut(D.SP_Z + 0.01, only=("up-nf", "sp-"), pull=cl.SIDE_BRK_H / 4 + 1)
    d.text(FX + 25, YN + 28, "SIDE\nPOST", fs=6.6)
    d.text(D.SP_X + 46, YN + e / 2, "SIDE BOARD", fs=6.2, bg=True)
    d.lead(D.SP_X + t.SP1_HOLE_IN + 6, YN + e + 1, 470, 204, f"board → tee-nut\n+ CSK (SP1), {fmt_mm(t.SP1_HOLE_IN)}\nfrom the post face")
    d.lead(D.SP_X + t.SIDE_ANGLE_LEG - 4, YN - 2, 478, 112, "1-1/4×1-1/4×3/16in L → post: 2× ¼in flat-head\nthread-cutting (92485A705), CSK flush in\nthe leg (SP2); the board butts the leg", va="top")
    s.notes(N.RINGS)
    return s


def sheet9():
    P, J = parts()
    s = Sheet(9, "DATUMS, TOLERANCES, CORNER JOINT + FAB NOTES", "DETAIL A 1.5:1 · DATUM VIEWS 1:10", P, J)
    w1, k = t.IBC_WELD_LEG["W1"], 1.5
    z = BASE + SQ + w1 + 1
    a = s.view(330, 268, 200, 122, k, FX - 14, YN - 14, "DETAIL A — CORNER JOINT, W1 (1.5:1)\nplan: upright cut just above the bottom rail", look="top")
    a.see(["rail-bot-x-n", "w1-bot-x-nf"], past=z, fasteners=False)
    a.cut(z, only=("up-nf",), fasteners=False)
    a.hidden("rail-bot-x-n")
    a.dh(FX, FX + SQ, 276, fmt_stock(SQ), ref=YN, above=False)
    a.dv(522, YN, YN + SQ, fmt_stock(SQ), right=True, ref=FX + 118)
    a.text(FX + SQ / 2, YN + SQ / 2, "UPRIGHT\n(CUT)", fs=6.6)
    a.text(FX + SQ + 45, YN + SQ / 2, "RING RAIL", fs=6.6, bg=True)
    a.lead(FX + D.T / 2, YN + 30, 322, 372, f"{D.T / 25.4:.3f}in WALL", ha="right")
    a.lead(FX + SQ + 1, YN + SQ, 424, 380, f"W1 — {w1}mm FILLET in the corner (×{N.N_W1}); the side\nfaces are flush: flare-groove weld, flush")
    b = s.view(330, 128, 200, 105, k, FX - 14, BASE - 10, "THE SAME JOINT FROM THE CORRIDOR, CUT ON ITS CL", look="far")
    b.cut(YN + SQ / 2, only=("up-nf", "rail-bot-x-n", "w1-bot-x-nf", "foot-nf"), fasteners=False)
    b.dv(522, BASE, BASE + SQ, fmt_stock(SQ), right=True, ref=FX + 118)
    b.lead(FX + SQ + 1, BASE + SQ + 1, 440, 226, f"W1 on the rail's top edge:\na true {w1}mm fillet", va="top")
    b.text(FX + SQ + 45, BASE + SQ / 2, "RING RAIL", fs=6.6, bg=True)
    b.text(FX + SQ + 45, BASE - 5, "FOOT PLATE", fs=6.6, bg=True)
    s.text(430, 122, f"{N.RHS_IN} A500 Gr.B · rails butt between uprights", fs=6.6, ha="center", color=C_DIM)
    q, z0 = 1 / 10, -60
    g = s.view(168, 128, 60, 250, q, 4590, z0, "SIDE\n", look="far")
    g.see(["up-nf", "up-nb", "rail", "sub", "foot", "bar-f", "rpb"], lw=0.5, fasteners=False)
    f = s.view(252, 128, 54, 250, q, 1466, z0, "FRONT\n", look="right")
    f.see(["up-", "rail", "sub", "foot", "bc-"], lw=0.5, fasteners=False)
    for v, x0, x1 in ((g, 4590, 5230), (f, 1466, 926)):
        v.line([x0, x1], [D.PT] * 2, color=C_CL, lw=1.0, clip=False, zorder=20)
    g.line([FX, FX], [z0, TOP + 60], color=C_CL, lw=1.0, clip=False, zorder=20)
    f.cl(1181, z0, 1181, TOP + 60)
    flag = dict(fs=8, bold=True, color=C_CL, ha="center")
    for x, y, c in ((236, g.y + (D.PT + 60) * q + 2, "A"), (g.x + (FX - 4590) * q - 4, 374, "B"), (f.x + (1466 - 1181) * q + 6, 374, "C")):
        s.text(x, y, c, va="center", bbox=dict(boxstyle="square,pad=0.3", fc="white", ec=C_CL, lw=0.8), **flag)
    s.text(20, 380, "\n".join(N.DATUMS[1:]), fs=7, linespacing=1.9)
    s.title(20, 386, N.DATUMS[0].rstrip(":"), ha="left")
    s.notes(N.FAB)
    return s
