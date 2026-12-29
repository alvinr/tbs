# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_sheets_c.py — hinged-panel Sheets 15 to 20. Outlines are cut and projected from the solids; only label positions are authored here."""
import math

import kernel as K
import panel_def as D
import panel_notes as N
import spray_tray_def as TRAY
import tbs_constants as t
import walkway_def as WK
from panel_draw import (C_CL, C_DIM, C_OUT, WELD, Sheet, arrow, fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock, r1, row, swung)
from part import beside

R, W, H, ZT, ZC, ZS = D.R, t.C_WID, t.C_HGT, t.PANEL_Z_TOP, t.PANEL_FLOOR_GAP, t.PANEL_FLOOR_GAP_SIDE
YJ, YR, PX, PY = t.HP_JAMB_YD_L, t.HP_JAMB_YD_R + R, t.PIVOT_X, t.PIVOT_YD
BLUE, GREEN, PLY, LIP = "#1763C8", "#1C6B32", "#6B4A00", "#3C6A96"
whole = lambda v: fmt_mm(round(v))


def sheet15():
    deck, bolts = beside(WK.build(), "lc", "cn1-", "cf1-")
    tray = [q for q in TRAY.build()[0] if q.key.startswith("panel-")]
    s = Sheet(15, "TRANSPORT-SWING BOTTOM CLEARANCE — DRUM CAGE vs FIXED POSTS/TRAY + PANEL vs WALL BRACKETS", "SECTION Yd–Z 1:6",
              extra=([*deck, *tray], bolts))
    k, x0, y0 = 1 / 6, 82, 200
    top = 480
    s.title(279, y0 + 118, "BOTTOM CLEARANCE CROSS-SECTION (Yd–Z · looking toward the cargo door)", fs=10.5)
    s.text(279, y0 + 116, "transport: walkway grate LIFTED OUT; the FIXED tray stays — the swinging panel + drum-cage bottom must clear both", fs=6.8, ha="center", color=C_DIM)
    v = s.view(x0, y0, 394, 92, k, -1, -70, look="left")
    arm, seat = t.WALKWAY_H - t.WALKWAY_GRATE_T, t.WALKWAY_H
    rim = t.PROC_TRAY_FLOOR_Z_LOW + t.PROC_TRAY_RIM
    leaf = ["lf-", "cg-", "by-", "sk-", "uc-", "fb-ply", "fb-cleat", "ap-lip-near", "ap-lip-far"]
    v.see(leaf, fasteners=False, zorder=2)
    v.see(["panel-l"], fasteners=False, zorder=3)
    v.see(["wk-cn1", "wk-cf1"], zorder=4)
    v.see([f"wk-lc{n}-{q}" for n in range(1, len(t.LEFT_WK_CANT_LEG_YDS) + 1) for q in ("foot", "post")], zorder=6, fasteners=False)
    v.line([-60, W + 60], [0, 0], lw=1.6, clip=False)
    for y in (0, W):
        v.line([y, y], [0, top], lw=2.2, clip=False)
    v.rect(0, arm, W, t.WALKWAY_GRATE_T, fc="none", ec=C_DIM, lw=0.9, ls=(0, (5, 3)), zorder=9)
    v.line([0, YJ, YJ, t.HP_JAMB_YD_R + R, t.HP_JAMB_YD_R + R, W], [ZS, ZS, ZC, ZC, ZS, ZS], color=BLUE, lw=1.8, zorder=9)
    v.text(W / 2, 425, "HINGE PANEL (swinging leaf) — BOTTOM PROFILE", fs=8, color=BLUE, bold=True, ha="center", bg=True)
    v.text(W / 2, 375, f"↑ panel continues to Z{ZT} (top)", fs=6.2, color=C_DIM, ha="center", bg=True)
    v.text(415, 52, f"PROCESSING TRAY — FIXED (rim top Z{rim})", fs=6, color="#2A5A80", ha="left", bg=True)
    v.text(1205, 172, f"DRUM CAGE — back BOTTOM rail, SWEPT (Z{fmt_num(t.LT_CAGE_BOT)}–{fmt_num(t.LT_CAGE_BOT + R)})", fs=5.8, color="#803030", bold=True, ha="center", bg=True)
    lo = y0 - 30
    v.lead(20, 190, 90, y0 + 106, f"NEAR side-wall bracket\n(fixed): leg Z{t.WALKWAY_BRACKET_H},\narm Z{round(t.WALKWAY_BRACKET_ARM_Z0)}–{arm}")
    v.lead(W - 20, 190, 482, y0 + 106, "FAR side-wall bracket\n(fixed, mirror)")
    v.lead(1560, 60, 330, lo, f"LEFT walkway FLOOR-LEG cantilevers — FIXED, bolted down (×{len(t.LEFT_WK_CANT_LEG_YDS)} @ Yd {'/'.join(str(y) for y in t.LEFT_WK_CANT_LEG_YDS)})\nonly the grate lifts out; the posts stay — top Z{arm}")
    v.lead(150, seat - 6, 82, lo, f"WALKWAY GRATE — LIFTED OUT (ghosted, Z{arm}–{seat})", color=C_DIM)
    v.lead(1000, t.LT_CAGE_BOT, 205, lo, f"{fmt_mm(t.LT_CAGE_BOT - arm)} CLR — cage bottom (Z{fmt_num(t.LT_CAGE_BOT)}) over the floor-leg\nPOSTS (Z{arm}) — sets the cage bottom\n(clears the fixed tray rim Z{rim} by {fmt_mm(t.LT_CAGE_BOT - rim)})", color="#B00000")
    v.lead(300, D.LIP0 + 14, 74, y0 + 82, f"lip cleat B1 under\neach corner beam\n(Z{fmt_num(D.LIP0)}) travels with\nthe leaf", ha="right", color=LIP)
    for px, z, s_ in ((72, rim, "tray"), (62, arm, "posts"), (52, t.LT_CAGE_BOT, "cage btm"), (42, ZC, "ctr")):
        v.dv(px, 0, z, f"{fmt_mm(z)} {s_}", ref=0, right=False, perpendicular=False)
    v.dv(486, 0, t.WALKWAY_WIDE_BRACKET_H, f"{fmt_mm(t.WALKWAY_WIDE_BRACKET_H)} leg", ref=W, right=True)
    v.dv(497, 0, ZS, f"{fmt_mm(ZS)} side", ref=W, right=True)
    v.dv(x0 + (YJ - 40) * k, ZC, ZS, f"{fmt_mm(ZS - ZC)} step", right=False, lbl_bg=True, shift=-7)
    v.dv(x0 + (t.DRUM_CAGE_YD_R + 160) * k, arm, t.LT_CAGE_BOT, fmt_mm(t.LT_CAGE_BOT - arm), ref=t.DRUM_CAGE_YD_R, right=True, perpendicular=False, shift=7)
    v.dh(0, YJ, y0 - 4, f"{r1(YJ)} near corner — STEP UP", ref=ZS, above=False)
    v.dh(YJ, YR, y0 - 4, f"{r1(YR - YJ)} center (Z{fmt_num(ZC)})", ref=ZC, above=False)
    v.dh(YR, W, y0 - 4, f"{r1(W - YR)} far corner — STEP UP", ref=ZS, above=False)
    v.text(W + 60, -8, "FLOOR Z0", color=C_DIM, fs=6, ha="right")
    v.text(-10, 505, "NEAR WALL (Yd0)", color=C_DIM, fs=6, ha="right")
    v.text(W - 6, 505, f"FAR WALL (Yd{W})", color=C_DIM, fs=6, ha="right")
    s.notes(["HARD LIMIT — floor gap (transport swing, tray + posts FIXED)",
             f"The panel+drum swing across the container. Governing obstacle: the LEFT walkway floor-leg POSTS (Z{arm}, stay bolted) — taller than the fixed tray rim (Z{rim}). So the drum-cage bottom must clear Z{arm}.",
             f"• cage bottom Z{fmt_num(t.LT_CAGE_BOT)} clears the Z{arm} posts by {fmt_mm(t.LT_CAGE_BOT - arm)} (and the Z{rim} tray by {fmt_mm(t.LT_CAGE_BOT - rim)}).",
             f"• panel center bottom Z{fmt_num(ZC)}, corners step up to Z{fmt_num(ZS)} (step {fmt_mm(ZS - ZC)}) — over-clears the Z{t.WALKWAY_BRACKET_H} wall legs.",
             f"• drum clear height {fmt_mm(t.LT_DRUM_CLEAR_H)} (clears a {fmt_mm(t.LT_OPERATOR_H)} operator by {fmt_mm(t.LT_OPERATOR_HEADROOM)}).",
             "Only the walkway GRATE lifts out; the floor-leg posts + tray stay."])
    return s


def sheet16():
    s = Sheet(16, "PULL-OUT CORNER APRON + FIXED FULL-WIDTH BASE — removable under-leaf light seal", "ELEVATION 1:7 · SECTIONS 1:3, 1:1.5, 1:1, 1.25:1 AND 3:1 · ALL SECTIONS exterior LEFT → interior RIGHT")
    B, AX, AT = t.APRON_BASE_TOP, D.AX, D.AT
    far = D.LATCH_YDS["far"]
    s.title(279, 420, "PULL-OUT CORNER APRON — fixed full-width base + removable corner strips (no floor hinge)", fs=10)
    # elevation
    k, x0, y0 = 1 / 7, 108, 338
    v = s.view(x0, y0, 338, 50, k, -2, -12, "ELEVATION — door bottom (interior face)", look="left")
    v.see(["lf-", "cg-", "bn-", "bf-", "by-"], fasteners=False, faint=True)
    v.see(["ap-", "al-"], skip=("ap-brush",), zorder=3)
    v.see(["ctx-plate"], zorder=3)
    v.bristles(t.APRON_HOLDER_Z1, t.LT_CAGE_BOT, *t.APRON_BRUSH_YD, pitch=0.7)
    v.hidden("ap-lip", "ap-b2", "al-body-ex", "al-keep-ex")
    v.line([0, W], [0, 0], lw=1.4)
    v.line([0, YJ, YJ, YR, YR, W], [ZS, ZS, ZC, ZC, ZS, ZS], color=BLUE, lw=1.5, ls=(0, (6, 3)), zorder=9)
    v.text(355, 178, f"NEAR PULL-OUT STRIP (removable)\nZ{B}–{ZS} · {fmt_num(YJ)}×{fmt_mm(ZS - B)}", fs=5.8, color=PLY, bold=True, ha="center", bg=True)
    v.text(1905, 184, f"FAR PULL-OUT STRIP\n(removable) Z{B}–{ZS}\n{r1(D.STRIPS['far'][1] - YR)[:-2]}×{fmt_mm(ZS - B)}", fs=5.8, color=PLY, bold=True, ha="center", bg=True)
    v.text(1181, 212, "DRUM (vertical cage) seals the center on the fixed base\n+ bay cap Z130→217 — NO pull-out here", fs=5.8, color="#803030", bold=True, ha="center", bg=True)
    v.text(1181, 62, "FIXED FULL-WIDTH BASE  sub-plate top → Z130  (continuous — never moves)", fs=6.2, color="#5A3F10", bold=True, ha="center", bg=True)
    L, G = 102, 452
    v.lead(60, 262, L, 386, f"FIXED lip cleat under the fixed left box\n(Yd0–{fmt_num(D.FY)}; the leaf cleat\nstarts at the stile)", ha="right", color="#5A3F10")
    v.lead(400, 264, L, 412, "LIP cleat B1 — under the leaf,\nscrewed UP into its bottom beam;\nstrip top butts it (Detail E)", ha="right", color=LIP)
    v.lead(720, 128, L, 356, "APRON BRUSH on the base's\ninterior face (Detail G)", ha="right")
    v.lead(YR, 250, G, 412, f"swinging leaf bottom (stepped\nZ{ZC} ctr / Z{ZS} corners)", color=BLUE)
    v.lead(far[1], 170, G, 396, "LATCHES per strip (1590A13):\n2 BOTTOM (solid) — interior, strip↔base,\none per END; 2 SPAN (dashed) — exterior /\ndoor-side, bridge batten B1↔B2, one per END")
    v.lead(2235, 200, G, 372, f"PIVOT CORNER (Detail H): a plate swings with\nthe leaf to Yd{fmt_num(PY)}; a fixed plate closes\nYd{fmt_num(t.APRON_PIVOT_FIXED[0])}–{fmt_num(W)}", color="#204060")
    v.lead(2100, 4, G, 352, "base stands ON the 5/16in\nfloor-anchor sub-plate")
    v.lead(t.LEFT_SUBPLATE_YD0 / 2, t.APRON_PACK_T / 2, L, 336, f"PACKER BAR 5/16 × 1in × {fmt_mm(t.LEFT_SUBPLATE_YD0)},\nbedded in black sealant, where the\nbase stands past the sub-plate;\nfar end: sealant", ha="right", color=LIP)
    v.text(W + 8, 4, "FLOOR Z0", color=C_DIM, fs=6, ha="left")
    e = D.STRIPS["far"][1]
    v.dh(0, YJ, y0 - 5, f"{r1(YJ)} near strip", ref=0, above=False)
    v.dh(YJ, YR, y0 - 5, f"{r1(YR - YJ)} drum-bay center (fixed, jamb to jamb)", ref=0, above=False)
    v.dh(YR, e, y0 - 5, f"{r1(e - YR)} far strip", ref=0, above=False)
    v.dh(e, PY, y0 - 5, f"{r1(PY - e)} pivot leaf", ref=0, above=False)
    # section A, at a latch
    k, y0 = 1 / 3, 196
    a = s.view(94, y0, 58, 120, k, -55, -20, "SECTION A — corner apron (1:3)")
    keys = ["ap-", "al-", "lf-beam-far-bot", "sk-far", "uc-far", "ft-far", "ctx-plate", "ctx-floor", "ctx-sill", "df-sill"]
    a.see(["al-bail"], past=far[0], fasteners=False)
    a.cut(far[0], keys, skip=("ap-lip-fixed",), fasteners=False)
    a.pin("Latch screw", at=far[0])
    arrow(a, (AX + 9, 232), (AX + 9, 272), color="#C0392B")
    L, G = 88, 160
    a.lead(AX - 14, 268, L, 316, "LIP cleat B1 — ply downstand UNDER\nthe leaf, screwed up into its 2×2\nbottom beam; the strip top\nbutts it (Detail E)", ha="right", color=LIP)
    a.lead(-6, 222, L, 286, "SPAN LATCH (1590A13) — bridges\nB1↔B2 on the DOOR side; draws the\nstrip UP; no darkroom projection\n(Detail F)", ha="right", color=GREEN)
    a.lead(AX - 14, 200, L, 258, "B2 batten — ply cleat on the STRIP\nexterior face, COPLANAR with B1", ha="right", color=LIP)
    s.text(L, 240, "remove: release all four latches\n(2 inside + 2 door-side), lift off\nthe chamfer + stow", fs=6.4, color="#C0392B", ha="right", bold=True)
    a.lead(-38, 30, L, 216, f"threshold sill (2in RHS)\nZ0–{fmt_num(t.DOOR_FRAME_FACE)}", ha="right")
    a.lead(R + 3, 310, G, 316, f"swinging leaf (corner, Z{ZS})", color=BLUE)
    a.lead(AX + AT, 225, G, 306, f"PULL-OUT STRIP\n(removable) Z{B}–{ZS}", color=PLY)
    a.lead(AX + AT + 10, 150, G, 289, "BOTTOM draw latch (1590A13) —\nINTERIOR face, strip↔base, one at\neach strip END (draws DOWN);\nDetail F", color=GREEN)
    a.lead(AX + 14, B - 5, G, 262, "45° chamfer + EPDM (ext-low →\nint-high; locates strip bottom —\nDetail D)", color=D.SEAL)
    a.lead(AX + AT, 100, G, 244, "FIXED BASE\nsub-plate top → Z130", color="#5A3F10")
    a.lead(90, 5, G, 216, "left floor-anchor sub-plate\n5/16in steel (X0 → tray edge)")
    a.dv(147, t.FLOOR_PLATE_T, B, r1(B - t.FLOOR_PLATE_T), ref=AX + AT, right=True)
    a.dv(147, B, ZS, fmt_mm(ZS - B), ref=AX + AT, right=True)
    # detail F, the span latch
    f = s.view(270, 205, 78, 112, 1, -22, 182, "DETAIL F — exterior span latch (B1↔B2) (1:1)")
    f.see(["al-bail"], past=far[0], fasteners=False)
    f.cut(far[0], keys, skip=("ap-lip-fixed",), fasteners=False)
    f.pin("Latch screw", at=far[0])
    jt = D.B2_1 + t.APRON_LATCH_GAP
    arrow(f, (AX - AT - 8, jt - 22), (AX - AT - 8, jt + 16), color=GREEN)
    G = 354
    low = jt - t.APRON_LATCH_GAP - t.APRON_LATCH_BODY_H + 4
    f.dv(262, D.B2_0, low, fmt_mm(low - D.B2_0), ref=AX - AT)
    f.text(AX - 9, 276, "B1", bold=True, color=LIP, ha="center", bg=True)
    f.text(AX - 9, 212, "B2", bold=True, color=LIP, ha="center", bg=True)
    f.text(AX + 9, 204, "strip", bold=True, color=PLY, ha="center", bg=True)
    f.text(R / 2 + 4, 289, "leaf", bold=True, color="#204060", ha="center", bg=True)
    f.lead(AX - AT - 11, jt - 10, G, 226, "keeper on B1 (leaf), body on B2 (strip);\nthrown, the bail draws the strip UP against\nthe lip", color=GREEN)
    f.lead(AX, 262, G, 292, "B1 + B2 COPLANAR on the door side — the\nspan latch needs no shim and no\ndarkroom reach", color=LIP)
    s.text(G, 262, "exterior-operated (cargo doors open in use);\nnothing projects past the darkroom face →\nclears the film beam", fs=6, color="#555555")
    # detail D, the chamfer
    d = s.view(464, 212, 84, 96, 3, 17, 108, "DETAIL D — base↔strip chamfer (3:1)")
    yc = (far[0] + far[1]) / 2
    d.cut(yc, ["ap-base", "ap-strip"], fasteners=False)
    z0 = B - t.APRON_CHAM
    d.line([AX, AX + AT], [z0, B], color=D.SEAL, lw=3.2, zorder=6)
    d.text(AX + 11, 114, "FIXED base", bold=True, color="#5A3F10", ha="center", bg=True)
    d.text(AX + 9, 137, "PULL-OUT strip", bold=True, color=PLY, ha="center", bg=True)
    arrow(d, (AX + 15, B + 5), (AX + 6, B - 5), color=GREEN)
    arrow(d, (AX - 4, z0 - 1), (AX - 0.4, z0 + 1), color="#B07000", lw=1.4)
    d.text(AX - 1, z0 - 2, "light", fs=6, color="#B07000", ha="right")
    d.dv(460, z0, B, fmt_mm(t.APRON_CHAM), ref=(AX, AX + AT), right=False)
    s.text(464, 209, "45° scarf · ext LOW → int HIGH · EPDM bonded to the\nFIXED base chamfer · gravity + latch seat the strip\nEXTERIOR- down in the chamfer", fs=6, color=C_DIM)
    # detail E, the lip
    y1 = 92
    q = [j.at[1] for j in s.js if j.name == "Lip screw" and j.at[1] > W / 2][1]
    c = s.view(94, y1, 80, 88, 1, -14, 240, "DETAIL E — leaf lip register (1:1)")
    c.cut(q, ["ap-", "lf-beam-far-bot", "sk-far", "uc-far", "ft-far"], skip=("ap-lip-fixed",))
    c.line([-14, 66], [ZS, ZS], color=BLUE, lw=0.9, ls=(0, (4, 3)), zorder=9)
    c.rect(AX - 0.6, D.LIP0, 2.4, ZS - D.LIP0, fc=D.SEAL, ec="none", zorder=7)
    L, G = 88, 180
    c.text(R / 2, 318, "2×2 RHS\nbottom beam", fs=5.8, bold=True, ha="center")
    c.text(AX + 11, 262, "PULL-\nOUT\nstrip", fs=5.6, color=PLY, bold=True, ha="center", bg=True)
    c.lead(AX - 16, 272, L, 172, "LIP cleat B1 (ply, X4–22)\nunder the leaf; downstand\n= strip register", ha="right", color=LIP)
    c.lead(AX - AT / 2 - 2, D.LIP0 + 2, L, 138, "M6 × 45mm flat-head (90° csk) UP\nthrough B1 into an M6 RIVNUT in the\nbeam's bottom wall @ ~150mm pitch", ha="right")
    c.lead(AX + 0.6, D.LIP0 + 2, G, 100, "EPDM butt seal\n(strip ↔ lip)", color=D.SEAL)
    c.lead(62, ZS, G, 140, f"leaf bottom Z{ZS}", color=BLUE)
    c.dv(170, D.LIP0, ZS, f"downstand {fmt_mm(t.APRON_LIP_DROP)}", ref=AX + AT, right=True)
    c.dh(0, AX - AT, y1 - 3, fmt_mm(AX - AT), ref=(ZS, D.LIP0), above=False)
    # detail G, the brush
    y = t.DRUM_CAGE_YD_L + 160
    g = s.view(414, y1, 66, 92, 1.25, 1, 98, "DETAIL G — apron brush, drum-bay center (1.25:1)")
    yb = [j.at[1] for j in s.js if j.name == "Holder screw"][3]
    g.cut(yb, ["ap-", "cg-rail"])
    G = 488
    g.lead(R, 166, G, 180, "cage back BOTTOM rail (2×2 SHS) —\nswings off the brush with the panel")
    g.lead(AX + AT + 4.5, 128, G, 164, f"1in TIGHT-SEAL STRIP BRUSH (74715T207): 1/8in SS\nbacking, 0.008in black nylon, {fmt_mm(t.APRON_BRUSH_YD[1] - t.APRON_BRUSH_YD[0])}\n(Yd{fmt_num(t.APRON_BRUSH_YD[0])}–{fmt_num(t.APRON_BRUSH_YD[1])}); bristles {r1(t.APRON_BRUSH_Z0 + t.APRON_BRUSH_H - t.APRON_HOLDER_Z1)} free,\ntips {fmt_mm(t.APRON_BRUSH_REACH)} past the rail")
    g.lead(AX + AT + 5.4, 118, G, 134, "Al HOLDER 8813T54 (Style C) — 5/8in flange on the\nbase face, drill Ø4.5")
    g.lead(AX + AT + 3, t.APRON_BRUSH_SCREW_Z - 2, G, 118, f"#6 × 5/8in rounded-head screw (91070A252)\n@ {t.APRON_BRUSH_SCREW_PITCH}mm, pilot 1/16in")
    g.lead(AX + 12, 100, G, 102, "FIXED BASE, 18mm ply, top Z130", color="#5A3F10")
    g.dv(430, B, t.LT_CAGE_BOT, f"{fmt_mm(t.LT_CAGE_BOT - B)} GAP", ref=(AX, 2), right=False, perpendicular=False)
    g.dv(406, t.APRON_BRUSH_Z0, t.APRON_BRUSH_Z0 + t.APRON_BRUSH_H, "1in (25.4mm) BRUSH", ref=AX + AT + 2, right=False)
    g.dv(416, t.APRON_BRUSH_SCREW_Z, B, r1(B - t.APRON_BRUSH_SCREW_Z), ref=AX + AT, right=False)
    # detail H, the pivot corner in plan
    (h0, h1), (f0, f1), y2 = D.PIVOT_LEAF, t.APRON_PIVOT_FIXED, 126
    h = s.view(214, y2, 172, 50, 1 / 1.5, W + 6, -6, "DETAIL H — pivot corner, plan section at Z221 (1:1.5)", look="down")
    zc = next(j.at[2] for j in s.js if j.name == "Lip screw, backing" and j.at[2] > 200)
    h.cut(zc, ["ap-"])
    h.text(2137, AX + 9, "strip", bold=True, color=PLY, ha="center", bg=True)
    h.text((h0 + h1) / 2 + 20, AX + 9, "leaf plate", bold=True, color="#204060", ha="center", bg=True)
    s.text(300, 178, "looking down · interior UP, door side DOWN", fs=6, ha="center", color=C_DIM)
    h.lead(D.PIVOT_LEAF[1] + 3, AX + AT - 1, 216, 168, f"EPDM {fmt_mm(t.APRON_PIVOT_SEAL_T)}, plate ↔ plate", color=D.SEAL)
    h.lead((f0 + f1) / 2 + 12, AX + 5, 214, 104, f"FIXED plate on the base + cleat, 18mm ply,\n{fmt_mm(f1 - f0)} wide; 4× #8 × 1-1/4in from inside", color="#5A3F10")
    h.lead(h0 + 24, AX - t.APRON_PIVOT_BACK_T + 0.6, 296, 104, f"{fmt_in(t.APRON_PIVOT_BACK_T)} black HDPE backing, laps the\nstrip and the plate {fmt_mm(t.APRON_PIVOT_LAP)} each;\n2× #6 × 5/8in into the plate", color=C_OUT)
    h.lead(2122, AX - 8, 362, 104, "B2 stops at the\nbacking", color=LIP)
    h.dh(h1, h0, y2 - 5, fmt_mm(h1 - h0), ref=AX, above=False)
    head, *body = N.sheet16()
    s.notes([head, *body[:3]], [head + " (2)", *body[3:6]], [head + " (3)", *body[6:]], fs=5.6)
    return s


def sheet17():
    s = Sheet(17, "TRANSPORT LOCK — GA · STAY LOCATIONS · WALL-ANCHOR LOCATIONS (plates: Sheet 18)", "PLAN 1:4 · ELEVATIONS 1:16")
    deg, z = t.SWING_LOCK_DEG, t.LT_STAY_ANCHOR_Z[1]
    eye = swung(-t.LT_STAY_EYE_PIN, t.LT_STAY_PANEL_YD, deg)
    wall = (t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_T + t.LT_STAY_EYE_PIN)
    k, x, y0 = 1 / 4, 106, 288
    s.title(279, y0 + 128, "DETAIL A — TRANSPORT-LOCK GENERAL ARRANGEMENT", fs=10)
    s.text(279, y0 + 126, "bay-beam eye ↔ 3/4in jaw-jaw turnbuckle ↔ near-wall anchor, pinned both ends · plan at the top stay, looking down, the panel swung to the transport angle", fs=6.6, ha="center", color=C_DIM)
    v = s.view(x, y0, 322, 118, k, 1200, 1480, look="deck")
    v.cut(z, ["st-", "ctx-wall"], skip=("ctx-wall-far",), pull=50)
    v.see(["ty-body-top", "ty-jaw-wall-top", "ty-jaw-panel-top", "ty-pin-wall-top", "ty-pin-panel-top"], fasteners=False, zorder=6)
    for key in ("lf-beam-near-top", "lf-stile", "lf-jamb-near", "pe-top"):
        v.turned_part(key, deg, t.LT_STAY_Z[1], zorder=4)
    v.line([wall[1] - 40, eye[1] + 40], [wall[0], eye[0]], color=C_CL, lw=0.7, ls=(0, (8, 3, 2, 3)), zorder=12)
    for a, b in ((wall[::-1], eye[::-1]), (eye[::-1], wall[::-1])):
        n = math.dist(a, b)
        u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
        along = lambda d: (a[0] + u[0] * d, a[1] + u[1] * d)
        v.thread(along((n - t.LT_STAY_TURN_L) / 2 - 0.5), along(D.STAY_JAW + 0.5), D.STAY_ROD)
    at = lambda px, yd: swung(px, yd, deg)[::-1]
    v.lead(*at(R - 1.5, t.LT_STAY_PANEL_YD + 90), 98, y0 + 100, "near bay beam\n(2×2 RHS, top + bottom)", ha="right")
    v.lead(eye[1] - 6, eye[0] + 8, 98, y0 + 66, "panel EYE, jaw pinned to it\n(Sheet 18 Detail B)", ha="right")
    v.lead((eye[1] + wall[1]) / 2, (eye[0] + wall[0]) / 2 + 12, 300, y0 + 100, "3/4in jaw-jaw\nturnbuckle (2996T533)")
    v.lead(8, wall[0] - 70, 436, y0 + 50, "near-wall anchor, bolted\nthrough the wall\n(Sheet 18 Detail C)")
    v.dh(eye[1], wall[1], y0 + 16, f"{whole(D.STAY_L[1])} pin to pin", ref=(eye[0], wall[0]), above=False)
    # B and C, elevations
    k, y1 = 1 / 16, 108
    s.title(176, y1 + 165, "DETAIL B — STAY LOCATIONS")
    s.text(176, y1 + 163, f"exterior face of the near bay beams (eye CL Yd{t.LT_STAY_PANEL_YD})", fs=6.4, ha="center", color=C_DIM)
    b = s.view(148, y1, 56, 152, k, 760, -20, look="right")
    b.see(["lf-", "cg-", "pe-", "sk-near", "uc-near", "fb-ply"], fasteners=False)
    b.line([770, 0], [0, 0], lw=1.6)
    G, Y = 214, t.LT_STAY_PANEL_YD
    for (zz, px), name in zip(zip(t.LT_STAY_Z, (140, 130)), ("BOTTOM", "TOP")):
        b.dv(px, 0, zz, f"≈{whole(zz)} CL", ref=Y + 26, right=False)
        b.lead(D.YS1 + 40, zz, G, y1 + (zz + 20) * k + 1, f"near bay {name} beam", color=C_DIM)
    b.lead(Y, t.LT_STAY_Z[1] - 8, G, y1 + 118, "stay eye ×2, edge-on\n(Sheet 18 Detail B)")
    b.dh(Y, D.YS0, y1 + 80, "", ref=t.LT_STAY_Z[0])
    s.text(G, y1 + 84, f"eye CL ≈{whole(Y - D.YS0)} from the free-edge stile face\n(Yd{r1(D.YS0)[:-2]}) — same on both beams", fs=6.2, color=C_DIM)
    b.lead(600, 6, 140, y1 - 4, "FLOOR (Z0)", ha="right", color=C_DIM)
    x2 = 330
    s.title(x2 + 75, y1 + 165, "DETAIL C — NEAR-WALL ANCHOR LOCATIONS")
    s.text(x2 + 75, y1 + 163, "near wall seen from INSIDE the darkroom · X from the door-end frame (X0)", fs=6.4, ha="center", color=C_DIM)
    c = s.view(x2, y1, 150, 152, k, 2300, -20, look="near")
    c.see(["ctx-wall"], skip=("ctx-wall-far",), fasteners=False, faint=True)
    c.see(["st-"])
    ep0, ep1 = t.EP_X - t.EP_PLY_MARGIN, t.EP_X + t.EP_COL_W + t.EP_PLY_MARGIN
    c.rect(ep0, 0, ep1 - ep0, H, fc="#E6E6E6", ec=C_DIM, lw=0.7, ls=(0, (4, 3)), zorder=5)
    c.text((ep0 + ep1) / 2, 1250, "EP\nbackboard", color=C_DIM, ha="center", fs=6)
    c.line([2300, 0], [0, 0], lw=1.4)
    c.line([0, 0], [0, H], lw=2.2)
    s.text(x2 + 153, y1 + 80, "door-end\nframe X0", color=C_DIM, fs=6)
    ax_, hw = t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_HW
    c.dv(x2 + 71, 0, t.LT_STAY_ANCHOR_Z[1], fmt_mm(t.LT_STAY_ANCHOR_Z[1]), ref=ax_ - hw, right=True, lbl_bg=True)
    c.dv(x2 + 58, 0, t.LT_STAY_ANCHOR_Z[0], fmt_mm(t.LT_STAY_ANCHOR_Z[0]), ref=ax_ - hw, right=True, lbl_bg=True)
    c.dh(ax_, 0, y1 - 5, f"X{ax_} plate CL", ref=t.LT_STAY_ANCHOR_Z[0], above=False)
    c.dh(ep0, ax_ + hw, y1 + 100, f"{fmt_mm(t.LT_STAY_EP_CLR)} clear", ref=t.LT_STAY_ANCHOR_Z[1], lbl_bg=True)
    s.notes(N.sheet17())
    return s


def sheet18():
    s = Sheet(18, "PIVOT + TRANSPORT-LOCK PLATES — FLOOR MOUNT PLATE · ROOF BRACKET · PANEL EYE · NEAR-WALL ANCHOR · STAY EYE", "DETAILS A, B, C, F 1:2 · D, E 1:1.25")
    s.HATCHED = True
    k, y = 1 / 2, 318
    # A, the floor mount plate
    s.title(112, 416, "DETAIL A — PIVOT FLOOR MOUNT PLATE (plan)")
    s.text(112, 414, f"{t.PIVOT_PLATE_W}×{fmt_num(t.PIVOT_PLATE_D)}mm × {fmt_stock(t.PIVOT_PLATE_T)} A36 · 1 REQ · bolts DOWN onto the left floor-anchor sub-plate", fs=6.2, ha="center", color=C_DIM)
    dx, dy, w2, d2 = t.PIVOT_PLATE_BOLT_DX, t.PIVOT_PLATE_BOLT_DY, t.PIVOT_PLATE_W / 2, t.PIVOT_PLATE_D / 2
    v = s.view(62, y, 100, 82, k, PX - 100, PY - 80, hatch=False, look="top", shop="detail A")
    v.cut(t.FLOOR_PLATE_T + t.PIVOT_PLATE_T / 2, ["pv-floor", "pv-post"], fasteners=False)
    v.rect(PX - 100, W, 200, 6, fc="white", hatch="xxx", lw=0.8)
    v.cl(PX - w2 - 8, PY, PX + w2 + 8, PY)
    v.cl(PX, PY - d2 - 1, PX, PY + d2 + 4)
    s.text(112, y + 88, "FAR SIDE WALL (inner face)", fs=6, color=C_DIM, ha="center")
    v.dh(PX - w2, PX + w2, y - 6, f"{t.PIVOT_PLATE_W}mm", ref=PY - d2, above=False)
    for a, b in ((-w2, -dx), (-dx, dx), (dx, w2)):
        v.dh(PX + a, PX + b, y + 3, fmt_mm(round(b - a)), ref=PY - dy if abs(a) + abs(b) < 2 * w2 else PY - d2, above=False)
    v.dv(60, PY - d2, PY + d2, fmt_mm(t.PIVOT_PLATE_D), ref=PX - w2, right=False)
    for a, b in ((-d2, -dy), (-dy, dy), (dy, d2)):
        v.dv(160, PY + a, PY + b, fmt_mm(round(b - a)), ref=PX + dx, right=True, perpendicular=False)
    G = 172
    v.lead(PX + w2, W - 2, G, y + 90, f"{fmt_mm(t.FLOOR_SUBPLATE_WALL_GAP)} to the wall")
    v.lead(PX + dx + 6, PY + dy - 3, G, y + 72, f"4× {fmt_dia(t.PIVOT_PLATE_HOLE_D)} THRU (M12)")
    v.lead(PX + 43, PY - 12, G, y + 24, "3½in OD (Ø88.9)\npost, centered —\nfillet-welded all round")
    # B, the stay eye on the panel
    X = 262
    s.title(X + 38, 416, "DETAIL B — TRANSPORT-STAY EYE ON THE PANEL")
    s.text(X + 38, 414, "2 REQ · the Detail D eye · exterior face, near bay top + bottom beams", fs=6.2, ha="center", color=C_DIM)
    ye, ze = t.LT_STAY_PANEL_YD, t.LT_STAY_Z[0]
    f = s.view(X, 370, 76, 27, k, ye + 76, ZS - 1.6, look="right", shop="detail B face")
    s.text(X + 38, 407, "FACE VIEW (exterior, eye edge-on)", fs=6.4, ha="center", bold=True)
    f.see(["lf-beam-near-bot", "pe-bot", "w-pe-bot"], fasteners=False)
    f.cl(ye, ZS - 1, ye, ZS + R + 1)
    f.dh(ye + t.LT_STAY_EYE_W / 2, ye - t.LT_STAY_EYE_W / 2, 399, fmt_mm(t.LT_STAY_EYE_W), ref=ze)
    f.dv(X - 4, ZS, ZS + R, fmt_stock(R), ref=ye + 70, right=False)
    lip = min((j.at for j in s.js if j.name == "Lip screw"), key=lambda q: q[1])
    f.dv(X + 80, ZS, ze, "1in (25.4mm)", ref=ye - 26, right=True)
    b = s.view(X, 298, 76, 62, k, ye + 76, -104, look="deck", shop="detail B plan")
    s.text(X + 24, 363, "PLAN (transport, jaw pinned)", fs=6.4, ha="center", bold=True)
    b.cut(ze, ["lf-beam-near-bot", "pe-bot", "w-pe-bot"], fasteners=False)
    deg = -t.SWING_LOCK_DEG
    b.turned_part("ty-jaw-panel-bot", deg, ze + 20, alpha=0.75, zorder=8)
    b.turned_part("ty-jaw-panel-bot", deg, ze, zorder=8)
    b.circle(ye, -t.LT_STAY_EYE_PIN, D.STAY_PIN / 2, fill=True, fc="#707680", ec=C_OUT, zorder=11)
    eye_, wall_ = (-t.LT_STAY_EYE_PIN, ye), swung(t.LT_STAY_ANCHOR_X, t.LT_STAY_PLATE_T + t.LT_STAY_EYE_PIN, deg)
    off = math.degrees(math.atan2(abs(wall_[1] - eye_[1]), abs(wall_[0] - eye_[0])))
    u = 0.12
    b.line([ye, ye + (wall_[1] - ye) * u], [eye_[0], eye_[0] + (wall_[0] - eye_[0]) * u], color=C_CL, lw=0.7, ls=(0, (8, 3, 2, 3)), zorder=12)
    b.cl(ye, 4, ye, -100)
    b.hidden("lf-beam-near-bot", lw=0.7)
    b.dh(lip[1], D.YS1, 367, r1(lip[1] - D.YS1), ref=(lip[0], lip[0]))
    b.dv(X - 4, 0, lip[0], r1(lip[0]), ref=lip[1], right=False)
    b.lead(lip[1], lip[0], X + 89, 372, "Ø10 up into the bottom wall, bottom\nbeam only: lip cleat (Sheet 16)")
    b.dv(X - 4, -t.LT_STAY_EYE_PIN, 0, fmt_mm(t.LT_STAY_EYE_PIN), ref=(ye, ye + 70), right=False)
    b.lead(ye - 28, -2, X + 84, 352, "3mm fillet all round, E70\n(the most the 0.120in wall takes)", color=WELD)
    b.lead(ye - 22, -62, X + 84, 332, "3001T514 JAW, ears 16mm\noff the beam")
    b.text(ye + 70, -84, f"{off:.0f}° to the stay", color=C_DIM, fs=6)
    # C, the wall anchor plate
    X = 418
    s.title(X + 50, 416, "DETAIL C — NEAR-WALL ANCHOR PLATE")
    s.text(X + 50, 414, "150×150×½in (12.7mm) A36 · 4 REQ (inside + outside pair per stay)", fs=6.2, ha="center", color=C_DIM)
    ax_, za, hp, bo = t.LT_STAY_ANCHOR_X, t.LT_STAY_ANCHOR_Z[0], t.LT_STAY_PLATE_HW, t.LT_STAY_BOLT_OFF
    c = s.view(X + 8, y, 82, 78, k, ax_ + 82, za - 78, hatch=False, look="near", shop="detail C")
    c.cut(t.LT_STAY_PLATE_T / 2, ["st-in-bot"], fasteners=False)
    c.hidden("st-eye-bot")
    c.cl(ax_ + hp + 5, za, ax_ - hp - 5, za)
    c.cl(ax_, za - hp - 3, ax_, za + hp + 3)
    c.dh(ax_ + hp, ax_ - hp, y - 8, f"{2 * hp}mm", ref=za - hp, above=False)
    c.dh(ax_ + hp, ax_, y - 1, fmt_mm(hp), ref=za - hp, above=False)
    for a, q in ((hp, bo), (bo, -bo), (-bo, -hp)):
        c.dh(ax_ + a, ax_ + q, y + 81, fmt_mm(a - q), ref=za + bo)
        c.dv(X + 94, za - a, za - q, fmt_mm(a - q), ref=ax_ - bo, right=True)
    c.dv(X - 2, za - hp, za + hp, f"{2 * hp}mm", ref=ax_ + hp, right=False)
    c.dv(X + 5, za - hp, za, fmt_mm(hp), ref=ax_ + hp, right=False)
    c.text(ax_ - 2, za - 16, f"4× {fmt_dia(t.LT_STAY_BOLT_HOLE_D)} THRU (M16)", fs=6, ha="center", bg=True)
    c.line([ax_ + 26, ax_ + 38], [za - 26, za - 38], color="#555555", lw=0.6)
    c.text(ax_, za + 32, "stay EYE weld (inside\nplate only, Detail D)", fs=6, ha="center", bg=True)
    g = s.view(X + 112, y, 8, 78, k, -2, za - 78, look="left", shop="detail C edge")
    g.see(["st-in-bot"], fasteners=False)
    s.text(X + 116, y + 83, "EDGE", fs=6, ha="center", color=C_DIM)
    s.text(X + 116, y - 3, "½in (12.7mm)\nTHK", fs=6, ha="center")
    # D, the stay eye
    y, k = 212, 0.8
    s.title(140, y + 78, "DETAIL D — STAY EYE")
    s.text(140, y + 76, f"72×52mm × ⅜in (9.5mm) A36 plate · 4 REQ: 2 on the wall anchors (shown), 2 on the panel (Detail B)", fs=6.2, ha="center", color=C_DIM)
    T, L, pin, r = t.LT_STAY_PLATE_T, t.LT_STAY_EYE_L, t.LT_STAY_EYE_PIN, t.LT_STAY_EYE_W / 2
    d = s.view(64, y, 74, 64, k, -3, ax_ + 40, look="aside", shop="detail D")
    s.text(100, y + 69, "PLAN (on the eye)", fs=6.4, ha="center", bold=True)
    d.cut(za, ["st-in-bot", "st-eye-bot"], fasteners=False)
    for sg in (-1, 1):
        d.poly([(T, ax_ + sg * r), (T + t.LT_STAY_EYE_WELD, ax_ + sg * r), (T, ax_ + sg * (r + t.LT_STAY_EYE_WELD))], fc=WELD, lw=0.5, zorder=8)
    d.cl(-2, ax_, T + L + 4, ax_)
    d.cl(T + pin, ax_ + r + 6, T + pin, ax_ - r - 6)
    d.dh(T, T + L, y - 7, fmt_mm(L), ref=ax_ + r - 26, above=False)
    d.dh(T, T + pin, y + 1, fmt_mm(pin), ref=ax_ + r, above=False)
    d.dh(T + pin, T + L, y + 1, fmt_mm(t.LT_STAY_EYE_TIP), ref=ax_ + r - 26, above=False)
    d.dv(150, ax_ + r, ax_ - r, fmt_mm(2 * r), ref=T + L - r, right=True)
    d.dv(141, ax_ + r, ax_, fmt_mm(r), ref=T + L - r, right=True)
    d.dv(141, ax_, ax_ - r, fmt_mm(r), ref=T + L, right=True)
    d.lead(T + 3, ax_ - r - 3, 56, y + 62, "6mm fillet, all round\n(panel: 3mm)", ha="right", color=WELD)
    d.lead(0, ax_ + 20, 56, y + 14, "inside plate\n(Detail C)", ha="right", color=C_DIM)
    d.lead(T + pin + 6, ax_ - 6, 160, y + 62, f"{fmt_dia(t.LT_STAY_EYE_HOLE)} THRU (5/8in jaw pin)")
    d.lead(T + L - 7, ax_ + 19, 160, y + 8, f"R{fmt_num(r)} tip")
    e = s.view(208, y + 8, 74, 48, k, -3, za - 30, look="left", shop="detail D side")
    s.text(245, y + 69, "SIDE VIEW (pin vertical)", fs=6.4, ha="center", bold=True)
    e.cut(ax_ - 16, ["st-in-bot", "st-eye-bot", "w-st-bot"], fasteners=False)
    for q in (-1, 1):
        h = t.LT_STAY_EYE_HOLE / 2
        e.line([T + pin + q * h] * 2, [za - t.LT_STAY_EYE_T / 2, za + t.LT_STAY_EYE_T / 2], lw=0.7, ls=(0, (3, 2)), zorder=9)
    e.cl(T + pin, za - 18, T + pin, za + 18)
    e.lead(T + 4, za + t.LT_STAY_EYE_T / 2 + 2, 250, y + 60, "E70 both faces", color=WELD)
    e.lead(T + L - 8, za - t.LT_STAY_EYE_T / 2, 250, y + 14, f"{fmt_stock(t.LT_STAY_EYE_T)} THK")
    # E, a floor-plate bolt
    X = 320
    s.title(X + 90, y + 78, "DETAIL E — FLOOR-PLATE BOLT (section)")
    s.text(X + 90, y + 76, "4 REQ · M12 weld nut under each sub-plate hole, in a floor-ply counterbore", fs=6.2, ha="center", color=C_DIM)
    bx = PX + dx
    g = s.view(X, y, 88, 70, k, bx - 65, -30, look="far")
    g.cut(PY - dy, ["pv-floor", "ctx-plate", "ctx-floor"])
    g.dh(bx - t.PIVOT_CBORE_D / 2, bx + t.PIVOT_CBORE_D / 2, y - 2, fmt_dia(t.PIVOT_CBORE_D), ref=-t.PIVOT_CBORE_DEPTH, above=False)
    g.dv(X - 3, -t.CONTAINER_FLOOR_PLY_T, 0, fmt_mm(t.CONTAINER_FLOOR_PLY_T), ref=bx - 60, right=False)
    g.dv(X + 20, -t.PIVOT_CBORE_DEPTH, 0, fmt_mm(t.PIVOT_CBORE_DEPTH), ref=bx - 12, right=False, lbl_bg=True)
    G = X + 94
    for px, z, py, q in ((bx + 9, 34, 64, f"M12×{t.PIVOT_FLOOR_BOLT_L} Gr.8.8 (91280A722) + split lock"),
                         (bx + 24, 22, 52, f"{fmt_stock(t.PIVOT_PLATE_T)} FLOOR MOUNT PLATE, {fmt_dia(t.PIVOT_PLATE_HOLE_D)} hole"),
                         (bx + 40, 4, 40, f"{fmt_in(t.FLOOR_PLATE_T)} (7.9mm) SUB-PLATE, {fmt_dia(t.PIVOT_SUBPLATE_HOLE_D)}\nfor the nut pilot (not tapped)"),
                         (bx + 9, -5, 27, f"M12 HEX WELD NUT 93337A700 ({t.PIVOT_WELD_NUT_AF}mm A/F × {fmt_mm(t.PIVOT_WELD_NUT_H)},\npilot in the hole), 3mm fillet on 3 flats"),
                         (bx + 11, -15, 12, f"{fmt_dia(t.PIVOT_CBORE_D)} × {fmt_mm(t.PIVOT_CBORE_DEPTH)} COUNTERBORE in the\n{fmt_mm(t.CONTAINER_FLOOR_PLY_T)} floor ply, before the plate is laid")):
        g.lead(px, z, G, y + py, q, fs=6.2)
    # F, the roof bracket
    y, k = 88, 1 / 2
    s.title(279, y + 104, "DETAIL F — PIVOT ROOF BRACKET (post top → container top side rail)")
    s.text(279, y + 102, f"1 REQ · A36 · cap {fmt_stock(t.PIVOT_ROOF_CAP_T)} + ear {fmt_stock(t.PIVOT_ROOF_EAR_T)}, bolted to the post end and to rivet nuts in the rail · rail ASSUMED, measure on the container (note 6)", fs=6.2, ha="center", color=C_DIM)
    q = s.view(100, y, 104, 88, k, 2202, 2220, look="left")
    s.text(152, y + 95, "SECTION ON THE SWING AXIS", fs=6.4, ha="center", bold=True)
    q.cut(PX, ["pv-post", "pv-plug", "pv-cap", "pv-ear", "pv-shim", "w-ear", "ctx-rail", "ctx-roof", "ctx-wall-far"])
    q.cl(PY, 2222, PY, 2330)
    L, G = 94, 212
    c0, c1, e1 = t.PIVOT_ROOF_CAP_Z0, t.PIVOT_ROOF_CAP_Z1, t.PIVOT_ROOF_EAR_YD1
    q.lead(2230, H, L, y + 88, "ROOF SHEET on the rail\n(crest beyond) — not touched", ha="right", color=C_DIM)
    q.lead(PY - 32, c1 + 8, L, y + 66, "3× M12×45 Gr.8.8 + split lock", ha="right")
    q.lead(2243, c0 + 8, L, y + 48, f"CAP {fmt_stock(t.PIVOT_ROOF_CAP_T)}", ha="right")
    q.lead(PY - 34, c0 - 6, L, y + 34, "PLUG Ø75.5 × ½in (12.7mm),\nwelded flush, tapped M12", ha="right")
    q.lead(PY - 43, 2235, L, y + 12, f"POST, top at Z{c0}", ha="right")
    q.lead(2392, 2368, G, y + 86, "CONTAINER TOP SIDE RAIL\n(assumed 60 × 60 × 3mm RHS)", color=C_DIM)
    q.lead(e1 + 30, t.PIVOT_ROOF_BOLT_Z - 4, G, y + 68, "3× M10×50 Gr.8.8 + washer\ninto M10 RIVET NUT 95105A199,\nset in the rail's inner face")
    s.LEAD_KEEP = {(18, "SHIM: M10"): "it stands beside the rail it packs, clear of the bracket"}
    q.lead(e1 + 2.5, t.PIVOT_ROOF_BOLT_Z - 9, G, y + 50, "SHIM: M10 flat washers over the\nnut flange, 2 nominal, to the\nmeasured gap")
    q.lead(e1 + 4, c1 + 2, G, y + 32, "5mm fillet both sides, full width", color=WELD)
    q.lead(2391, 2250, G, y + 18, "FAR WALL sheet (crest beyond)", color=C_DIM)
    q.dh(PY, W - 30, y + 8, "45mm", ref=2262, above=False, lbl_bg=True)
    s.text(100 + (PY - 2202) * k, y - 1, "swing axis", fs=6, color=C_CL, ha="center")
    m = s.view(296, y, 84, 88, k, PX - 84, 2220, look="far", shop="detail F elevation")
    s.text(338, y + 95, "ELEVATION facing the far wall (door end left)", fs=6.4, ha="center", bold=True)
    m.see(["pv-post", "pv-cap", "pv-ear", "ctx-rail", "w-ear"], fasteners=False)
    zb, wr = t.PIVOT_ROOF_BOLT_Z, t.PIVOT_ROOF_W / 2
    m.cl(PX, 2222, PX, 2384)
    m.text(PX - 74, 2350, "rail", color=C_DIM, fs=6)
    xs = [-wr, *t.PIVOT_ROOF_BOLT_DXS, wr]
    for a, b_ in zip(xs, xs[1:]):
        m.dh(PX + a, PX + b_, y + 40, whole(b_ - a), ref=(zb if abs(a) < wr else c1, zb if abs(b_) < wr else c1), above=False, lbl_bg=True)
    m.dh(PX - wr, PX + wr, y + 18, fmt_mm(2 * wr), ref=c0, above=False, lbl_bg=True)
    m.dv(384, c1, zb, fmt_mm(t.PIVOT_ROOF_EAR_BOLT_H), ref=PX + 40, right=True)
    m.dv(384, zb, t.PIVOT_ROOF_EAR_Z1, whole(t.PIVOT_ROOF_EAR_Z1 - zb), ref=PX + 40, right=True)
    m.dv(394, c1, t.PIVOT_ROOF_EAR_Z1, fmt_mm(t.PIVOT_ROOF_EAR_H), ref=PX + wr, right=True)
    m.lead(PX - 45, zb - 3, 290, y + 50, f"3× {fmt_dia(t.PIVOT_ROOF_BOLT_HOLE_D)}\n(M10)", ha="right")
    y0, y1 = t.PIVOT_ROOF_CAP_YD
    n = s.view(430, y + 26, 72, 54, k, PX - 72, y0 - 6, hatch=False, look="top", shop="detail F cap")
    s.text(466, y + 95, "PLAN OF THE CAP (far wall at top)", fs=6.4, ha="center", bold=True)
    n.cut((c0 + c1) / 2, ["pv-cap"], fasteners=False)
    n.hidden("pv-ear", "pv-post")
    n.cl(PX - wr - 6, PY, PX + wr + 6, PY)
    n.cl(PX, y0 - 4, PX, y1 + 4)
    (h0, a0), (h1, a1), _ = t.PIVOT_ROOF_CAP_BOLTS
    n.dh(PX + h1, PX - h1, y + 20, whole(-2 * h1), ref=PY + a1, above=False)
    n.dh(PX - wr, PX + wr, y + 11, fmt_mm(2 * wr), ref=y0, above=False)
    n.dv(507, PY + a0, PY, whole(-a0), ref=PX, right=True)
    n.dv(507, PY, PY + a1, whole(a1), ref=PX + 19, right=True, perpendicular=False)
    n.dv(519, y0, y1, whole(y1 - y0), ref=PX + wr, right=True)
    n.dv(416, PY, y1, whole(y1 - PY), ref=PX - wr, right=False)
    n.dv(425, PY, t.PIVOT_ROOF_EAR_YD0, f"{whole(t.PIVOT_ROOF_EAR_YD0 - PY)} nom", ref=PX - wr, right=False)
    n.lead(PX + 5, PY + a0 - 5, 484, y + 6, f"3× {fmt_dia(t.PIVOT_PLATE_HOLE_D)} THRU (M12)")
    s.notes(N.sheet18(), fs=6)
    return s


def sheet19():
    s = Sheet(19, "FIXED DOOR FRAME — CUT LIST + DRILLING", "ELEVATION 1:12 · PLAN SECTION 1:2 · SECTIONS 1:1.4")
    s.HATCHED = True
    k, x, y0 = 1 / 12, 104, 176
    Y0, Y1, P0, P1, zb = t.DOOR_FRAME_YD0, t.DOOR_FRAME_YD1, t.HEADER_PLATE_Z0, t.HEADER_PLATE_Z1, t.HEADER_PLATE_BOLT_Z
    FW, OH = t.DOOR_FRAME_FACE, t.DOOR_OPENING_H
    s.title(x + 98, y0 + 240, "FIXED DOOR FRAME — INTERIOR ELEVATION (near wall Yd0 at LEFT)", fs=9.5)
    v = s.view(x, y0, 200, 204, k, -20, -50, look="left", shop="elevation")
    v.see(["ctx-header", "ctx-post-near", "ctx-post-far", "ctx-cast"], fasteners=False, faint=True)
    v.see(["df-"], fasteners=False, zorder=3)
    def bore(w, y, z, arm):                                             # true size, with its center mark
        w.circle(y, z, (t.LT_FRAME_ANCHOR_D + 1) / 2, fill=True, fc="white", lw=0.7, zorder=7)
        for a, b in (((y - arm, y + arm), (z, z)), ((y, y), (z - arm, z + arm))):
            w.line(a, b, color=C_OUT, lw=0.4, zorder=8)
    for yb, z in (*((q, zb) for q in t.HEADER_PLATE_BOLT_YDS), (t.DOOR_TIE_YD, t.DOOR_TIE_Z)):
        bore(v, yb, z, 13)
    lo, hi = K.bounds(s.by["bn-out"].solid)
    v.rect(lo[1], lo[2], D.FY - lo[1], hi[2] - lo[2], fc="none", ec=C_DIM, lw=0.8, ls=(0, (5, 3)), zorder=8)
    for i in range(2):
        a, b = K.bounds(s.by[f"bn-tab-{i}"].solid)
        v.rect(a[1], a[2], b[1] - a[1], b[2] - a[2], fc=C_OUT, lw=0.3, zorder=8)
    for yb in t.DOOR_SILL_SCREW_YDS:
        v.line([yb, yb], [FW, FW - t.DOOR_SILL_SCREW_L], color=C_OUT, lw=1.8, zorder=7)
        v.rect(yb - 14, FW, 28, 14, fc=C_OUT, lw=0.5, zorder=8)
    for zc in t.HP_BOX_BOLT_ZS:
        for by in (t.HP_BOX_BOLT_YD, W - t.HP_BOX_BOLT_YD):
            v.rect(by - 15, zc - 15, 30, 30, fc=C_OUT, lw=0.8, zorder=7)
        v.line([-30, t.HP_BOX_BOLT_YD - 15], [zc, zc], color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), clip=False)
        s.text(x - 3, y0 + (zc + 50) * k + 1.2, f"Z{zc}", fs=6, color=C_DIM, ha="right")
    ys = t.HEADER_PLATE_BOLT_YDS
    v.dh(Y0, ys[0], y0 + 211, whole(ys[0] - Y0), ref=P1)
    v.dh(ys[0], ys[1], y0 + 211, whole(ys[1] - ys[0]), ref=zb)
    v.dh(ys[1], ys[-2], y0 + 211, f"{len(ys) - 3}× {t.HEADER_PLATE_BOLT_P}mm = {fmt_mm(ys[-2] - ys[1])}", ref=zb)
    v.dh(ys[-2], ys[-1], y0 + 211, whole(ys[-1] - ys[-2]), ref=zb)
    v.dh(Y0, Y1, y0 + 221, f"{fmt_mm(t.DOOR_FRAME_W)} THRESHOLD + HEADER PLATE (cut)", ref=P1)
    ss = t.DOOR_SILL_SCREW_YDS
    v.dh(Y0, ss[0], y0 - 2, whole(ss[0] - Y0), ref=0, above=False)
    v.dh(ss[0], ss[-1], y0 - 2, f"{len(ss) - 1}× {whole(t.DOOR_SILL_SCREW_P)} = {whole(ss[-1] - ss[0])} SILL SCREWS", ref=0, above=False)
    v.dh(t.DOOR_REVEAL, W - t.DOOR_REVEAL, y0 - 12, f"{fmt_mm(t.DOOR_OPENING_W)} DOORWAY (assumed — measure)", ref=0, above=False)
    v.dh(Y0, Y0 + FW, y0 + 19, "", ref=(170, 170))
    v.text(Y0 + FW + 45, v.Z(y0 + 19), f"{fmt_stock(FW)} FACE", fs=6.4, color=C_DIM, ha="left")
    v.dv(84, 0, OH, f"{fmt_mm(OH)} DOORWAY (assumed — measure)", ref=0, right=False)
    G = x + 206
    v.dv(G + 9, FW, P0, f"{r1(t.DOOR_FRAME_STILE_L)} STILE (cut)", ref=Y1, right=True)
    v.dv(G + 18, 0, P1, f"{fmt_mm(P1)} OVERALL", ref=Y1, right=True)
    z0, z1 = t.DOOR_TAB_ZS
    v.dv(G, P0, zb, whole(zb - P0), ref=ys[-1], right=True)
    bz, by = t.HP_BOX_BOLT_ZS, W - t.HP_BOX_BOLT_YD
    for p, q_, txt in ((0, bz[0], fmt_mm(bz[0])), (bz[0], bz[3], row(bz[:4])), (bz[3], bz[4], fmt_mm(bz[4] - bz[3]))):
        v.dv(x + (2200 + 20) * k, p, q_, txt, ref=by, right=False)
    v.dh(by, Y1, y0 + (bz[0] - 110 + 50) * k, fmt_in(Y1 - by), ref=bz[0], above=False, shift=7)
    v.dh(Y0, t.HP_BOX_BOLT_YD, y0 + (bz[0] - 110 + 50) * k, fmt_in(t.HP_BOX_BOLT_YD - Y0), ref=bz[0], above=False, shift=7)
    v.dh(Y0, t.DOOR_TIE_YD, y0 + (2190 + 50) * k, fmt_mm(t.DOOR_TIE_YD - Y0), ref=t.DOOR_TIE_Z, above=False, shift=3)
    v.dv(x + 440 * k, P0, t.DOOR_TIE_Z, whole(t.DOOR_TIE_Z - P0), ref=t.DOOR_TIE_YD, right=True, shift=-8)
    v.dv(G, 0, z0, fmt_mm(z0), ref=20, right=True)
    v.dv(G, z0, z1, f"{fmt_mm(z1 - z0)} TABS", ref=20, right=True)
    q = lambda yd, z, px, z1_, txt, **c: v.lead(yd, z, x + px, y0 + (z1_ + 50) * k, txt, **c)
    q(ys[3], zb - 20, 70, 2110, f"HEADER PLATE ¼ × 4in flat bar, Z{r1(P0)[:-2]}–{fmt_num(P1)}\n8× {fmt_dia(t.LT_FRAME_ANCHOR_D + 1)} THRU at Z{zb} — M10×50 into the\ncontainer's door header (Sheet 12 Detail B)")
    q(t.DOOR_TIE_YD + 10, t.DOOR_TIE_Z - 8, 24, 1920 + 60, f"1× Ø11 THRU the plate at Yd{t.DOOR_TIE_YD}, Z{t.DOOR_TIE_Z}:\nTIE BOLT into the box")
    q(12, z1 - 10, 24, 1760, "2× ¼in WALL TABS at the cam latches, on the fixed left box\n(edge-on; section at right)")
    q(t.HP_BOX_BOLT_YD + 15, t.HP_BOX_BOLT_ZS[2], 24, 1480, "10× Ø9 THRU — M8 BOX BOLTS, 5 per stile\n(left → fixed left box, right → fixed far box; Sheet 8)")
    v.lead(W - 30, 2370, G + 2, y0 + 236, "container DOOR HEADER,\nCORNER POSTS + CASTINGS\n(assumed)", color=C_DIM)
    s.text(x + 98, y0 - 22, "○ with center mark: Ø11 header bolt and tie bolt holes, true size   ■ Ø9 box bolt   ▬ #14 sill screw   ▮ wall tabs", fs=6.4, color=C_DIM, ha="center")
    # the wall tab
    X, y, k = 380, 268, 1 / 2
    s.title(X + 70, y + 148, "PLAN SECTION AT A WALL TAB (near side, at a cam latch)")
    p = s.view(X, y, 142, 128, k, -84, -72, look="top")
    zt = z0 + t.DOOR_TAB_BOLT_DZ
    p.cut(zt, ["df-stile-near", "se-fix-near", "se-fold-near", "bn-", "ctx-wall", "ctx-post-near"], skip=("bn-spacer", "bn-strike", "ctx-wall-far"))
    tx = t.DOOR_TAB_X0
    p.dh(tx, tx + t.DOOR_TAB_L, y + 74, f"{fmt_mm(t.DOOR_TAB_L)} TAB", ref=t.DOOR_TAB_T)
    p.dh(*t.DOOR_TAB_BOLT_X_RANGE, y + 64, f"BOLT LINE X{t.DOOR_TAB_BOLT_X_RANGE[0]}–{t.DOOR_TAB_BOLT_X_RANGE[1]}: on a wall flat", ref=t.DOOR_TAB_T, lbl_bg=True)
    p.hidden("bn-bot", lw=0.7)
    lip = sorted(j.at for j in s.js if j.name == "Fixed lip screw")
    for a, b in ((0, lip[0][1]), (lip[0][1], lip[1][1])):
        p.dv(X - 4, a, b, r1(b - a), ref=lip[0][0], right=False)
    p.dh(0, lip[0][0], y + 126, r1(lip[0][0]), ref=D.FY)
    p.lead(lip[1][0], lip[1][1], X + 30, y + 142, "2× Ø5 in the box's bottom plate,\nfor the fixed lip cleat's screws")
    p.dv(X - 13, 0, D.FY, f"{fmt_mm(D.FY)} BOX", ref=0, right=False)
    arrow(p, (tx - 8, t.HP_LATCH_YD), (tx + 28, t.HP_LATCH_YD), color="#C02020")
    G = X + 82
    p.text(tx + 34, t.HP_LATCH_YD + 8, "cam-latch pull,\n1 kN (assumed)", color="#C02020", fs=6.2)
    p.lead(tx + 6, 120, G, y + 107, "FIXED LEFT BOX + its 12mm ply,\nnotched 14 × 114mm over the tab")
    p.lead(tx + 149, t.DOOR_TAB_T, 500.63, 326.15, "WALL TAB ¼ × 4in A36, 4mm fillet\non the room side, ends returned", ha="right")
    bx = t.DOOR_TAB_BOLT_X
    p.lead(bx + 16 - 1.8 / k, -18, G + 32, y + 6, "CRUSH SLEEVE, cut to\nthe corrugation hollow")
    p.lead(bx - 45, -t.WALL_T - 4, G - 34, y - 3, "2× M12×70 countersunk per tab (91263A945),\n60mm apart (Z), heads flush outside, in\nsealant; plate 100 × 100 × 8mm")
    p.lead(-52, -57, X - 38, y - 3, "container CORNER POST (assumed): no fixings,\nbut it must stop by X0", color="#C02020")
    p.lead(-34, t.DOOR_REVEAL + 2, X - 12, y + 80, "near STILE,\n4mm gap to the\npost: sealant", ha="right")
    p.lead(t.HP_FOLD_FOAM_X + 12, -14, X + 8, y + 17, "EPDM strip\nin the fold", color=D.SEAL)
    # a top corner and the side wall's fold
    zc, zf, yn = t.HP_CORNER_Z_TOP, t.HP_CAST_Z0, Y0 + t.HEADER_PLATE_NOTCH
    X, y, k = 12, 312, 1 / 4
    s.title(X + 24, y + 62, "TOP CORNER (1:4)")
    s.text(X + 24, y + 60, "near side, from the room; the far one mirrors it", fs=6, ha="center", color=C_DIM)
    c = s.view(X, y, 50, 30, k, -8, 2240, look="left", shop="top corner")
    c.see(["ctx-cast-near", "ctx-wall", "df-plate", "bn-", "se-cast-near"], skip=("ctx-wall-far", "bn-tie", "bn-tab", "bn-back"), fasteners=False)
    c.rect(t.HP_CAST_YD, zc, yn - t.HP_CAST_YD, 100, fc=C_OUT, ec="none", zorder=8)
    bore(c, ys[0], zb, 9)
    c.dh(yn, ys[0], y + 17, whole(ys[0] - yn), ref=zb, above=False, shift=5)
    c.dh(Y0, yn, y - 5, f"{fmt_mm(t.HEADER_PLATE_NOTCH)} NOTCH", ref=zc, above=False)
    c.lead(50, 2330, 10, y + 48, f"container CORNER CASTING (nominal: Z{zf},\n{fmt_mm(t.HP_CAST_YD)} in from the wall): MEASURE", color="#C02020", fs=6)
    c.lead((t.HP_CAST_YD + yn) / 2, 2352, X + 30, y + 38, f"black SEALANT up the\n{fmt_mm(yn - t.HP_CAST_YD)} gap", fs=6)
    c.lead(ys[0], zb, X + 53, y + 24, f"end bolt,\n{whole(ys[0] - Y0)} from\nplate's end", fs=6)
    c.lead(4, (zc + zf) / 2, 10, y - 18, f"3/8in closed-cell FOAM {t.HP_CAST_FOAM[0]} × {fmt_mm(t.HP_CAST_FOAM[1])},\nstuck under the casting from X{t.HP_CAST_FOAM_X0} (over\nthe plate's edge), pressed to {fmt_mm(zf - zc)}", color=D.SEAL, fs=6, relpos=(0.1, 1))
    c.lead(168, 2262, X + 53, y + 4, f"box + ply\ntop Z{fmt_num(zc)},\nas the far\npivot stile", fs=6)
    s.text(10, y - 29, "CONFIRM AFTER MEASURING (checkpoint 2),\nthen cut", fs=6.4, bold=True)
    X, y, k, hw = 14, 206, 1 / 3, t.side_wall_fold(t.HP_FOLD_FOAM_X + t.HP_FOLD_FOAM_T)
    s.title(X + 30, y + 42, "SIDE-WALL FOLD beside the box (1:3)")
    s.text(X + 30, y + 40, "plan; floor to the corner casting, both sides", fs=6, ha="center", color=C_DIM)
    f = s.view(X, y, 60, 27, k, -28, -46, look="top")
    f.cut(1500, ["df-stile-near", "se-fix-near", "se-fold-near", "bn-", "ctx-wall"], skip=("bn-spacer", "bn-strike", "bn-tab", "bn-back", "ctx-wall-far"), fasteners=False)
    f0, f1 = t.HP_FOLD_FOAM_X, t.HP_FOLD_FOAM_X + t.HP_FOLD_FOAM_T
    f.dh(f0, f1, y - 3, fmt_in(t.HP_FOLD_FOAM_T), ref=(-t.side_wall_fold(f0), -hw), above=False)
    f.lead(f1 - 4, -12, X - 4, y - 16, f"EPDM STRIP {fmt_in(t.HP_EPDM_W)} × {fmt_in(t.HP_FOLD_FOAM_T)} (8694K97) on edge,\nZ0–{fmt_num(t.HP_FOLD_FOAM_L)}, cut to the fold (here up to {math.ceil(hw)}mm\ndeep), bedded in black sealant;\nbelow Z{ZS} it backs the apron", color=D.SEAL, fs=6)
    s.text(X - 4, y - 29, "CONFIRM AFTER MEASURING: trace the real\nfolds, then cut the strip", fs=6.4, color="#C02020", bold=True)
    # the sill screw and the tie bolt
    y, k = 150, 1 / 1.4
    X = 356
    a = s.view(X, y, 46, 78, k, -60, -44, look="far")
    s.title(X + 23, y + 86, "SILL SCREW (section X–Z)")
    a.cut(ss[2], ["df-sill", "ctx-sill"])
    a.dv(X - 4, 0, FW, fmt_stock(FW), ref=-44, right=False)
    lo, hi = K.bounds(s.by["df-sill"].solid)
    a.dh(lo[0], (lo[0] + hi[0]) / 2, y - 3, fmt_stock((hi[0] - lo[0]) / 2), ref=0, above=False)
    G = X + 50
    a.lead(-22, FW + 4, G, y + 76, "#14 × 3½in self-drilling\n(90822A536); drill both\nthreshold walls Ø7 first")
    a.lead(-15, 20, G, y + 50, "threshold")
    a.lead(-6, -2, G, y + 24, "container DOOR SILL\n(assumed 4.5mm; the tip\ndrills 5.3mm at most)", color="#C02020")
    X, ti = 464, t.DOOR_TIE_Z
    b = s.view(X, y, 54, 78, k, -42, ti - 46, look="far")
    s.title(X + 34, y + 86, "TIE BOLT (section X–Z)")
    b.cut(t.DOOR_TIE_YD, ["df-plate", "bn-", "se-fix"], skip=("bn-tab", "bn-back", "bn-sleeve", "bn-strike"))
    b.dv(X - 3, P0, ti, whole(ti - P0), ref=-21, right=False)
    G = X + 57
    b.lead(-17, ti + 52, X + 26, y + 78, "header plate")
    b.lead(-8, ti + 9, G, y + 66, "7 M10 washers =\nthe 15mm\nEPDM gap")
    b.lead(9, ti + 6, G, y + 44, "M10 rivet nut\n95105A207 in\nthe box wall")
    b.lead(18, ti - 3, G, y + 22, "M10×50\n(91280A642),\n4 washers under\nthe head")
    s.notes(N.sheet19(), fs=6)
    return s


def sheet20():
    s = Sheet(20, "CORNER-ZONE SKINS — HDPE BOTH FACES · FLOATING EDGES IN BONDED U-CHANNEL · VERTICAL Al RIB", "ELEVATIONS 1:11 · SECTION 1:1.6 · DETAIL 2.5:1 · FITTING 1:22")
    s.HATCHED = True
    k, y0 = 1 / 11, 170
    corners = (("NEAR", t.PANEL_CUT_YD, YJ + R, t.PANEL_FAN_BAND_Z, 66), ("FAR", t.HP_JAMB_YD_R, PY, ZS, 186))
    for (nm, a, b, zb, x), (_, by0, by1, z0, z1) in zip(corners, t.HP_CORNER_BAYS):
        w = (b - a) * k
        n = nm.lower()
        s.title(x + w / 2, y0 + 210, f"{nm} CORNER (Yd{fmt_num(a)}–{fmt_num(round(b))})\nEXTERIOR FACE", fs=8)
        v = s.view(x, y0, w, 186, k, b, ZS - 14, look="right", shop=f"{nm} corner")
        v.see(["lf-", f"sk-{n}-ext", f"uc-{n}-ext", "fb-ply", "Rib rivet"], fasteners=False)
        yc = (by0 + by1) / 2
        lo, hi = K.bounds(s.by[f"rib-{n}-ext"].solid)
        v.rect(lo[1], lo[2], hi[1] - lo[1], hi[2] - lo[2], fc="none", ec=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=8)
        lo, hi = K.bounds(s.by[f"sk-{n}-ext"].solid)
        v.rect(lo[1], lo[2], hi[1] - lo[1], hi[2] - lo[2], fc="none", ec=C_OUT, lw=0.9, ls=(0, (10, 3)), zorder=8)
        yr = yc + D.RIB_RIVET
        for z in D.rib_zs(z0, z1):
            if z == D.rib_datum(z0, z1):
                v.circle(yr, z, 9, fill=True, fc="white", lw=0.8, zorder=9)
            else:
                v.rect(yr - 5, z - 14, 10, 28, fc="white", lw=0.8, zorder=9)
        v.dh(b, a, y0 + 196, f"{fmt_mm(round(b - a))} (frame)", ref=ZT)
        v.dv(x + w + 14, zb, ZT, f"{fmt_mm(ZT - zb)} (frame)", ref=a, right=True)
        zs, datum = D.rib_zs(z0, z1), D.rib_datum(z0, z1)
        v.dv(x + w + 5, lo[2], datum, f"{r1(datum - lo[2])} (skin to datum)", ref=yr, right=True)
        for p, q, txt in ((z0, zs[0], r1(zs[0] - z0)), (zs[0], zs[-1], row(zs))):
            v.dv(x - 5, p, q, txt, ref=yr, right=False)
        v.dh(hi[1], yr, y0 + 189, r1(hi[1] - yr), ref=(hi[2], zs[-1]))
        rib = z1 - t.HP_RIB_TOP_GAP
        v.dv(x - 14, z0, rib, f"{round(rib - z0)}mm RIB", ref=yc, right=False)
        mid = (a + b) / 2
        if nm == "NEAR":
            v.dh(mid, a, y0 + (zb - 235 - ZS + 14) * k, f"{fmt_mm(round(mid - a))}\nto rib CL", ref=(z0, zb), above=False, lbl_bg=True)
            v.text(t.FAN_B_BAND_YC, 515, "18mm PLY\nFAN-B BAND\n(Sheet 11)", ha="center", fs=6.4, bg=True)
        else:
            v.dh(b, mid, y0 - 5, f"{r1(b - mid)} to rib CL", ref=(ZS, z0), above=False)
            v.lead(hi[1] - 1, 1500, 160, y0 + 150, "skin edge\n(long dashes)", ha="right")
            v.lead(yc + 14, 700, 160, y0 + 60, "Al rib behind\n(short dashes),\nstanding on the\nbottom beam;\nround hole at\nthe datum rivet,\nslots elsewhere", ha="right")
    _, by0, by1, z0, z1 = t.HP_CORNER_BAYS[1]
    keys = ["lf-jamb-far", "sk-far", "uc-far", "ft-far", "rib-far"]
    z = D.rib_datum(z0, z1)
    X, y, k = 300, 316, 1 / 1.6
    s.title(X + 110, y + 78, "SECTION AT A RIB (plan, 1:1.6)")
    s.text(X + 110, y + 76, "far corner, from the center-zone jamb to the rib · exterior at the top", fs=6.4, ha="center", color=C_DIM)
    c = s.view(X, y, 220, 48, k, t.HP_JAMB_YD_R - 6, 64, look="aside")
    c.cut(z, keys)
    e0 = K.bounds(s.by["rib-far-ext"].solid)[0][1]
    c.dh(e0, (by0 + by1) / 2 + D.RIB_RIVET, y + 52, r1((by0 + by1) / 2 + D.RIB_RIVET - e0), ref=-2)
    c.lead(t.HP_JAMB_YD_R + 14, 1.5, 294, y + 60, "2×2×0.120in RHS\nframe (stile /\njamb / rail)", ha="right")
    c.lead(1850, -4, X + 90, y + 62, "1/8in HDPE skin (both faces) — held by the channels, felt on their outer legs")
    c.lead((by0 + by1) / 2, 42, X + 214, y - 12, "1×1×1/8in Al angle rib —\none per skin, on the corner CL", ha="right")
    c.lead(YR - 4, 58, X + 6, y - 12, "9001K936 Al U-channel ½in × ⅜in, 3/16in slot —\ninner leg BONDED to the frame face (DP8010)")
    X, y, k = 304, 196, 2.5
    s.title(X + 52, y + 70, "THE FLOATING EDGE (2.5:1)")
    d = s.view(X, y, 105, 62, k, YR - 18, 9, look="aside")
    d.cut(z, keys, fasteners=False)
    lo, hi = K.bounds(s.by["sk-far-ext"].solid)
    d.line([YR - t.HP_UCH_LEG, YR], [0, 0], color="#D4A017", lw=2.6, zorder=9)
    web = YR - t.HP_UCH_LEG
    d.dh(web, lo[1], y + 64, whole(lo[1] - web), ref=lo[0])
    d.dv(X + 110, 0, -t.HP_SKIN_STANDOFF, r1(t.HP_SKIN_STANDOFF), ref=YR + 14, right=True, perpendicular=False)
    d.lead(YR - 10, -9, X - 6, y + 58, "9001K936 channel", ha="right")
    d.lead(YR - 6, 0, X - 6, y + 34, "DP8010 bond line, inner leg\non the primed frame face", ha="right", color="#8A6A00")
    d.lead(YR - 14, 2, X - 6, y + 10, "2×2 RHS wall", ha="right")
    d.lead(YR + 16, -5, X + 92, y - 6, "1/8in HDPE skin —\nno fastener\nat its edges", ha="right")
    d.lead(YR - 3, t.HP_UCH_T + t.HP_FELT_T / 2 - t.HP_UCH_W, X + 66, y + 58, f"black felt, {fmt_mm(t.HP_FELT_T)} × {r1(t.HP_FELT_W)},\nstuck to the outer leg")
    k, y = 1 / 22, 180
    slide = by1 - by0 + 50
    for X, off, head in ((448, slide, "FITTING, STEPS 1 TO 3"), (516, 0, "STEPS 4 AND 5")):
        w = (PY - t.HP_JAMB_YD_R) * k
        over = slide * k if off else 0
        s.title(X + (w + over) / 2, y + 100, head, fs=8)
        q = s.view(X, y, w + over, 96, k, t.HP_JAMB_YD_R - over / k, ZS - 14, look="left", shop="fitting 1 to 3" if off else "fitting 4 and 5")
        q.see(["lf-jamb-far", "lf-pivot", "lf-beam-far", "lf-top", "hb-", "uc-far-int-top", "uc-far-int-bot", "uc-far-int-far", "rib-far-int", *([] if off else ["uc-far-int-near", "Rib rivet"])],
              fasteners=False, solids=[(K.shift(s.by["sk-far-int"].solid, (0, -off, 0)), "#4A6C8A")])
        yc, zm = (by0 + by1) / 2, (z0 + z1) / 2
        if off:
            for n, a, b in (("1", yc + 130, z1 - 60), ("1", yc + 130, z0 + 60), ("1", by1 - 50, zm + 330), ("2", yc, zm + 330), ("3", by0 - 300, zm + 330)):
                q.tag(a, b, n)
            arrow(q, (by0 - 420, zm - 330), (by0 - 90, zm - 330), color=C_OUT, lw=2.0)
        else:
            q.rect(yc - t.HP_RIB_W / 2, z0, t.HP_RIB_W, rib - z0, fc="none", ec=C_OUT, lw=0.8, ls=(0, (3, 2)), zorder=8)
            for a, b, n in ((by0 + 60, zm + 330, "4"), (yc + 110, D.rib_datum(z0, z1), "5")):
                q.tag(a, b, n)
    s.text(496, y - 3, "far interior skin, seen from the room;\nthe numbers are the steps below", fs=6.4, ha="center", color=C_DIM)
    s.notes(N.sheet20(), N.fitting())
    return s
