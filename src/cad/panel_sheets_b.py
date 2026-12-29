# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_sheets_b.py — hinged-panel Sheets 8 to 14. Outlines are cut and projected from the solids; only label positions are authored here."""
import math

import kernel as K
import panel_def as D
import tbs_constants as t
from sheet import WELD, symbol
from panel_draw import (C_CL, C_DIM, C_OUT, INT, EXT, RHS2, Sheet, arrow, fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock, r1, row)

R, W, ZT, ZC, ZS, H = D.R, t.C_WID, t.PANEL_Z_TOP, t.PANEL_FLOOR_GAP, t.PANEL_FLOOR_GAP_SIDE, t.C_HGT
CUT, FAR = t.PANEL_CUT_YD, round(t.PIVOT_YD)
YJ, YJ2 = t.HP_JAMB_YD_L, t.HP_JAMB_YD_R
RED, BLUE = "#B00000", "#1763C8"
PX, PY = t.PIVOT_X, t.PIVOT_YD
SHS = f"{RHS2} SHS"
whole = lambda v: fmt_mm(round(v))


def span(s, key, n):
    lo, hi = K.bounds(s.by[key].solid)
    return hi[n] - lo[n]


def frame_ga(n, look, subtitle, scale, head):
    """The frame in elevation, from the darkroom (Sheet 8) or from outside (Sheet 9): the same labels on mirrored sides."""
    s = Sheet(n, subtitle, scale)
    s.MONO = True
    k, inside = 1 / 9, look == "left"
    s.title(279, 398, head, fs=10.5)
    y0 = 92
    v = s.view(143, y0, 272, 274, k, -43 if inside else W + 43, -50, look=look)
    show = ["df-", "bn-out", "bn-in", "bn-end", "bn-tab", "bf-", "lf-", "cg-post419", "cg-rail-y419", "Header"]
    v.see(show)
    v.hidden("bn-strike", color=C_OUT, lw=0.9)
    if inside:
        v.hidden("df-", color="#50545C", lw=0.6)
        for j in s.js:
            if j.name in ("Box bolt", "Far box bolt", "Tie bolt"):
                v.circle(j.at[1], j.at[2], 9, fill=True, fc=BLUE if j.name == "Tie bolt" else C_OUT, zorder=9)
    v.line([-43, W + 43], [H, H], lw=1.2)
    v.line([-43, W + 43], [0, 0], lw=1.2)
    near, far = ((135, "right"), (482, "left")) if inside else ((423, "left"), (76, "right"))
    lab = lambda col, x, z, py, q, **c: v.lead(x, z, col[0], py, q, ha=col[1], **c)
    lab(near, t.HP_BOX_BOLT_YD, t.HP_BOX_BOLT_ZS[-1], 381, f"{len(t.HP_BOX_BOLT_ZS)}× M8×{t.HP_BOX_BOLT_L} box → stile bolts: through the\nframe stile + a {fmt_mm(t.HP_EPDM_GAP)} spacer sleeve (EPDM zone)\ninto a weld nut inside the box wall")
    lab(near, 3, t.DOOR_TAB_ZS[1] + 40, 344, f"2× ¼in WALL TABS at the latches\n(edge-on): box → near side wall, 2× M12×70\neach. TIE BOLT M10×50 at Yd{t.DOOR_TIE_YD}, Z{t.DOOR_TIE_Z}:\nheader plate → box (Sheet 19)")
    lab(near, D.YS0 + 20, 1560, 300, "LEFT SWING STILE\n(2×2×0.120in RHS; the transport-stay\neyes are on the near bay beams, Sheet 17)")
    lab(near, 90, 1010, 256, f"FIXED LEFT BOX — CLOSED welded tube\n{fmt_mm(D.FD)} × {fmt_mm(D.FY)} × {fmt_mm(D.FB)} wall (Yd0–{D.FY}),\nZ{ZS}–{fmt_num(t.HP_CORNER_Z_TOP)}; ends {fmt_mm(t.HP_CUT_GAP)} short of the swing stile\n(EPDM bulb). Exterior wall seals on the EPDM\nagainst the fixed door frame's stile (Sheet 19).")
    lab(near, t.HP_LATCH_YD - 20, t.HP_LATCH_ZS[0] - 28, 196, "swing-side wall carries the\n2 cam-latch STRIKE DOUBLERS\n(hidden, dashed)")
    lab(far, (t.HP_FAR_BOX_YD0 + W) / 2, 1900, 330, f"FIXED FAR BOX — 4mm welded tube\n{fmt_mm(D.FD)} × {fmt_mm(W - t.HP_FAR_BOX_YD0)} (Yd{fmt_num(t.HP_FAR_BOX_YD0)}–{W}),\nZ{ZS}–{fmt_num(t.HP_CORNER_Z_TOP)}; {len(t.HP_BOX_BOLT_ZS)}× M8 to the far stile\n(as the left box); EPDM cut seal on its\nswing face — the pivot stile closes on it")
    lab(near, 440, ZS, 72, f"CORNER BOTTOM Z{ZS}, STEPPED UP {fmt_mm(ZS - ZC)} on the center (Z{ZC})\n(clears the bare walkway cantilever legs;\nwalkway removed for transport — Sheet 15)", color=RED)
    lab(far, t.HP_JAMB_YD_R + R / 2, t.HP_JAMB_Z0 - t.HP_TUBE_CAP_T, 96, f"FOOT CAPS, 11 ga (1/8in), 2 × 2in, welded\nall round: both jambs + both back posts,\nall at Z{t.HP_JAMB_Z0} (light)", color=RED)
    mid = t.DRUM_CY
    for z, ztip, q in ((1950, t.LT_CAGE_TOP - 25, f"DRUM HEADER = the cage's back TOP rail\n(2 × 2in RHS, Z{fmt_num(D.ZH)}–{t.LT_CAGE_TOP}; Light-Trap Sheet 8)"),
                       (420, t.LT_CAGE_BOT + 25, f"SILL = the cage's back BOTTOM rail\n(Z{t.LT_CAGE_BOT}–{fmt_num(t.LT_CAGE_BOT + R)}; the apron base brush sweeps it)")):
        v.text(mid, z, q, fs=6.6)
        arrow(v, (mid, z + (45 if z > 1000 else -45)), (mid, ztip), color=C_OUT, lw=0.7)
    v.text(mid, 1330, "CENTER-ZONE JAMB (both sides) — butts +\nwelds to the drum-cage back post's\noutboard face (cage + frame = one\nweldment); pull handle bolts here (Sheet 5)", fs=6.6)
    arrow(v, (mid - 330, 1400), (YJ + 30, 1500), color=C_OUT, lw=0.7)
    # weld marks: stitches as they are laid out, corner fillets as wedges
    tag = lambda y, z, q: v.text(y, z, q, fs=7, bold=True, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=C_OUT, lw=0.8))
    for p in s.parts:
        if p.key.startswith("w-stitch"):
            lo, hi = K.bounds(p.solid)
            v.line([(lo[1] + hi[1]) / 2] * 2, [lo[2], hi[2]], color="#C03030", lw=2.2, zorder=12)
        elif p.key.startswith(("w-top", "w-beam", "w-jamb")):
            lo, hi = K.bounds(p.solid)
            v.circle((lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, 13, fill=True, fc=WELD, ec="none", zorder=12)
    for y in ((D.YS1 + YJ) / 2, (YJ2 + R + D.YP0) / 2):
        tag(y, ZT - 12, "W1")
        tag(y, D.ZH - 45, "W3")
        tag(y, ZS + R + 45, "W2")
    tag(D.YP0 + R / 2, ZS - 40, "W8")
    for y, o in ((YJ + R / 2, 80), (YJ2 + R / 2, -80)):
        tag(y, D.ZH - 30, "W4")
        tag(y + o, 860, "W5")
    for z in t.HP_LATCH_ZS:
        v.circle(t.HP_LATCH_YD, z, 46, fill=True, fc="white", ec=RED, lw=1.8, zorder=14)
        v.text(t.HP_LATCH_YD, z, "12", fs=9, color=RED, bold=True)
        v.line([t.HP_LATCH_YD + 46, 262], [z, z], color=RED, lw=0.9, zorder=14)
        v.text(270, z, "cam latch\n(Sheet 12 Detail A)", color=RED, ha="left" if inside else "right", bg=True)
    # dimensions
    y = y0 + 288
    for a, b, q in ((0, CUT, fmt_mm(CUT)), (CUT, YJ, f"{whole(YJ - CUT)} corner"), (YJ, YJ2 + R, f"{whole(YJ2 + R - YJ)} center frame"), (YJ2 + R, FAR, f"{whole(FAR - YJ2 - R)} corner"), (FAR, W, whole(W - FAR))):
        v.dh(*((a, b) if inside else (b, a)), y, q, ref=ZT)
    a, b = (t.DRUM_CAGE_YD_L, t.DRUM_CAGE_YD_R)
    v.dh(*((a, b) if inside else (b, a)), y - 9, f"{whole(b - a)} drum cage", ref=t.LT_CAGE_TOP)
    v.dh(*((CUT, FAR) if inside else (FAR, CUT)), 80, f"{fmt_mm(FAR - CUT)} SWINGING FRAME (Yd{CUT}–{FAR})", ref=ZS, above=False)
    v.dh(*((D.YS0, D.YS1) if inside else (D.YS1, D.YS0)), y0 + (1330 + 50) * k, "")
    v.text(D.YS1 + 48, 1330, "2in SHS TYP", ha="left" if inside else "right", color=C_DIM)
    e = 412 if inside else 146
    s2 = 1 if inside else -1
    for px, runs in ((e + s2 * 38, ((0, t.LT_CAGE_BOT, fmt_mm(t.LT_CAGE_BOT)), (t.LT_CAGE_BOT, t.LT_CAGE_TOP, f"{fmt_mm(t.LT_CAGE_TOP - t.LT_CAGE_BOT)} cage"), (t.LT_CAGE_TOP, H, fmt_mm(H - t.LT_CAGE_TOP)))),
                     (e + s2 * 50, ((0, ZS, f"{fmt_mm(ZS)} corner gap"), (ZS, ZT, f"{fmt_mm(ZT - ZS)} stile"), (ZT, H, f"{fmt_mm(H - ZT)} to ceiling")))):
        for a, b, q in runs:
            v.dv(px, a, b, q, right=inside, ref=W if a else None)
    pxy = lambda yd: v.x + v.sx * (yd - v.x0) * k
    v.dv(pxy(YJ - 60), 0, ZC, "", ref=YJ)
    v.text(YJ - 100, ZC / 2 + 24, f"{fmt_mm(ZC)}\ncenter gap", fs=6.4, color=C_DIM, rotation=90)
    v.dv(pxy(YJ - 26), ZC, ZS, f"{fmt_mm(ZS - ZC)}\nstep", right=not inside, ref=YJ)
    gap = t.HP_TOP_RAIL_Z0 - t.LT_CAGE_TOP
    v.dv(pxy(D.YS1 + 160), t.LT_CAGE_TOP, t.HP_TOP_RAIL_Z0, "")
    v.lead(D.YS1 + 160, t.LT_CAGE_TOP + gap / 2, pxy(D.YS1 + 250), y0 + (2110 + 50) * k, f"{fmt_mm(round(gap, 1))} clr", ha="left" if inside else "right", color=C_DIM)
    return s


def sheet8():
    s = frame_ga(8, "left", "STEEL FRAME — GENERAL ARRANGEMENT + MEMBER SCHEDULE", "FRONT ELEVATION · SCALE 1:9", "STEEL FRAME — GENERAL ARRANGEMENT (swinging panel · front elevation)")
    L = lambda k: span(s, k, 2)
    B = lambda k: span(s, k, 1)
    b = [B("lf-beam-near-bot"), B("lf-beam-far-bot")]
    total = L("lf-stile") + L("lf-pivot") + 2 * L("lf-jamb-near") + 2 * sum(b)
    rows = f"{round(b[0], 1)} + {round(b[1], 1)}mm"
    s.notes(["WELD SCHEDULE (swinging frame + cage = one weldment)", f"All fillets {fmt_mm(t.HP_FRAME_WELD)}, ER70S-6 MIG (E70xx), on {SHS}",
             "W1  Top rail (2×1 on edge) → stile + pivot vertical: all round, both ends (×2)", "W2  Corner bottom rails → stile / pivot vertical + jambs: all round (×4 ends)",
             "W3  Corner top beams → stile / pivot vertical + jambs: all round (×4 ends)", "W4  Center jambs → top-rail underside: all round (×2)",
             f"W5  Jambs → drum-cage back posts' outboard faces: {fmt_mm(t.HP_JAMB_STITCH_L)} @ {fmt_mm(t.HP_JAMB_STITCH_P)} stitch, both edges (×2); seal the gaps between stitches with paintable seam sealer before the finish",
             "W6  Hinge brackets → hub tube + pivot vertical: Sheet 14", "W7  Latch stand-off bar + bridge tab → stile: Sheet 12 Detail A",
             f"W8  End plates let into both ends of the pivot vertical: {fmt_mm(t.HP_FRAME_WELD)} bevel all round, ground flush: Sheet 14"],
            ["MEMBER SCHEDULE", f"({SHS.replace(' SHS', '')} A500 SHS)", f"Stile Yd{CUT}: 1 × {fmt_mm(round(L('lf-stile')))} · Pivot vert Yd{FAR}: 1 × {fmt_mm(round(L('lf-pivot')))}", f"Center jambs: 2 × {whole(L('lf-jamb-near'))}",
             f"Corner btm rails: {rows}", f"Corner top beams: {rows}", f"Total 2×2 ≈ {total / 1000:.1f} m", f"Top rail 2×1 edge: 1 × {whole(B('lf-top'))} (header + sill = cage rails)",  f"Foot caps: {sum(p.key.startswith(('lf-jamb-cap', 'cg-foot')) for p in s.parts)} × 2 × 2in, 11 ga (1/8in), welded all round over the jamb and back-post feet, Z{t.HP_JAMB_Z0} (light)", f"End plates, pivot vert: 2 × {fmt_mm(round(R - 2 * t.LT_FRAME_T, 1))} square, {fmt_stock(t.HP_STILE_CAP_T)}: Sheet 14", "Pivot vert + fixed box tops: CONFIRM AFTER MEASURING the corner castings", "Cut lengths ±0.5mm, square ends"],
            ["SEQUENCE", "Sequence: cut all members square, jig flat, tack every joint, check diagonals equal within 2mm, then weld alternate sides joint by joint to limit pull. Grind welds flush on the faces the HDPE skins and U-channels bond to. Matte black finish after welding."])
    return s


def sheet9():
    return frame_ga(9, "right", "STEEL FRAME — GA (EXTERIOR VIEW)", "EXTERIOR ELEVATION (mirror of Sheet 8) · SCALE 1:9",
                    "STEEL FRAME — GENERAL ARRANGEMENT (EXTERIOR elevation — viewed from OUTSIDE the cargo door toward the drum (mirror of Sheet 8))")


def pivot_section(s, x, y, w, h, k, x0, z0, title=None):
    """Section on the swing axis looking to the near wall: the leaf's stile stands behind the hub, the roof ear is on the viewer's side (dashed)."""
    v = s.view(x, y, w, h, k, x0, z0, title, look="near")
    keys = ["pv-", "hb-", "w-post", "w-collar", "ctx-floor", "ctx-plate"]
    v.see(["lf-pivot", "hb-brk", "hb-tube", "pv-post"], past=PY - 0.1, fasteners=False, faint=True)
    v.cut(PY, keys, skip=("pv-shim",), fasteners=False)
    for j in s.js:
        if (j.name == "Pivot floor bolt" or j.name == "Roof cap bolt" and j.at[0] != PX) and j.at[1] - PY in (-t.PIVOT_PLATE_BOLT_DY, t.PIVOT_ROOF_CAP_BOLTS[1][1]):
            symbol(v, j, (j.at[0], j.at[2]), (j.d[0], j.d[2]))
    v.hidden("pv-ear", "ctx-rail")
    return v


def sheet10():
    s = Sheet(10, "PIVOT-POST ASSEMBLY — SECTION (floor plate + roof bracket: Sheet 18)", "SECTION 1:8 · ENDS 1:3")
    s.title(230, 418, "PIVOT-POST ASSEMBLY — SECTION ON THE SWING AXIS", fs=10.5)
    k, y0 = 1 / 8, 72
    v = pivot_section(s, 150, y0, 52, 312, k, 385, -60)
    v.line([385, -31], [H, H], lw=1.4)
    v.cl(PX, -55, PX, H + 40)
    for a in t.PIVOT_ROOF_BOLT_DXS:
        v.circle(PX + a, t.PIVOT_ROOF_BOLT_Z, 8, fill=True, fc=C_OUT, zorder=9)
    L = 128
    lead = lambda x, z, py, q, **c: v.lead(x, z, L, py, q, ha="right", **c)
    lead(330, t.TOP_RAIL_Z0 + 2, 392, f"CONTAINER TOP SIDE RAIL, beyond\n(assumed {t.CONTAINER_TOP_RAIL} × {t.CONTAINER_TOP_RAIL} × {t.CONTAINER_TOP_RAIL_T}mm RHS — measure)", color=C_DIM)
    lead(PX + 58, t.PIVOT_ROOF_CAP_Z0 + 9, 366, "ROOF BRACKET — cap bolted\nto the post end, ear on\n3× M10 rivet nuts in the\ncontainer's top side rail\n(Sheet 18 Detail F)")
    lead(PX + 47, t.PIVOT_BUSH_Z[1] + 50, 326, "iglide J flange bushing (×2, one at\neach hub end)\nJFM-9095-100 — Ø95 OD × 100mm,\npressed into the hub;\nradial + overturning couple")
    lead(PX + 42, 1560, 276, "FIXED Ø89 POST — 3½in OD ×\n0.250in WALL TUBE —\ncarries the 3.6 kN·m swing\ncantilever (SF ≈ 3.1)")
    lead(PX + 55, 800, 200, "MOVING HUB TUBE (Ø112, machined)\nswings with the frame")
    lead(PX + 58, t.PIVOT_HUB_Z[0] - 11, 131, "51118 THRUST BEARING (Ø90×120×22mm)\ncarries ~330 kg vertical\n— single-direction", relpos=(1, 0.5))
    lead(PX + 74, t.PIVOT_COLLAR_Z0 + 10, 115, f"THRUST COLLAR Ø150 × 25mm steel,\nØ3½in (88.9mm) bore — welded to the post\nat Z{t.PIVOT_COLLAR_Z0}; the 51118 rests on it")
    lead(PX + 84, t.FLOOR_PLATE_T + 10, 98, "FLOOR MOUNT PLATE 170×140mm × ¾in (19.1mm)\n— 4× M12×45 Gr.8.8 (McMaster 91280A722) through\nthe sub-plate into M12 weld nuts under it\n(plan + bolt section: Sheet 18)")
    lead(t.PROC_TRAY_X_L - 4, 4, 80, f"LEFT FLOOR-ANCHOR SUB-PLATE ({fmt_stock(t.FLOOR_PLATE_T)})\nshared with the walkway legs —\nself-tapped to the cross-members")
    v.dv(143, 0, H, f"{fmt_mm(H)} floor→ceiling", right=False)
    v.dv(136, t.FLOOR_PLATE_T, t.PIVOT_ROOF_CAP_Z0, f"{r1(t.PIVOT_ROOF_CAP_Z0 - t.FLOOR_PLATE_T)} post", ref=PX + 45, right=False)
    v.dh(PX + t.PIVOT_POST_OD / 2, PX - t.PIVOT_POST_OD / 2, 394, f"3½in OD ({fmt_dia(t.PIVOT_POST_OD)}) post", ref=t.PIVOT_ROOF_CAP_Z0)
    v.dh(PX + t.PIVOT_HUB_OD / 2, PX - t.PIVOT_HUB_OD / 2, y0 + 110, fmt_dia(t.PIVOT_HUB_OD), lbl_bg=True)
    h0, h1 = t.PIVOT_HUB_Z
    b0, b1 = (z + t.PIVOT_BUSH_L / 2 for z in t.PIVOT_BUSH_Z)
    v.dv(230, b0, b1, f"{fmt_mm(round(b1 - b0))} bushing ctrs", ref=PX, right=True)
    v.dv(239, h0, h1, f"{fmt_mm(h1 - h0)} hub tube", ref=PX - 56, right=True)
    for px, z in zip((212, 221, 250), t.HP_HINGE_BRKT_ZS):
        v.dv(px, 0, z, fmt_mm(z), ref=(0, 40), right=True)
    v.text(-90, -14, "FLOOR (Z0)", color=C_DIM, ha="left")
    v.lead(80, t.HP_HINGE_BRKT_ZS[2] + 60, 212, 352, "3× HINGE BRACKET 70mm tall\n(hub → stile) — Sheet 14")
    v.lead(2, 2150, 212, 372, "LEAF PIVOT-EDGE STILE\n(2×2 RHS, travels\nwith the leaf)")
    # the two ends, enlarged
    k = 1 / 3
    a = pivot_section(s, 330, 268, 100, 128, k, 325, 2030, "TOP END (1:3)")
    G = 440
    a.lead(PX - 50, t.PIVOT_ROOF_CAP_Z0 + 10, G, 380, "cap: 3× M12×45 into the\nplug welded in the post")
    a.lead(PX - 58, 2355, G, 396, "ear on the rail (dashed:\nit stands on the viewer's side)")
    a.lead(PX - 50, 2040, G, 300, "hub ends at Z2050; its bushing\nis flush with the end")
    b = pivot_section(s, 330, 84, 100, 160, k, 325, -40, "FOOT (1:3)")
    b.lead(PX - 47, 230, G, 200, "bushing reamed into the hub,\nØ95 × 100mm")
    b.lead(PX - 52, 360, G, 236, "hinge bracket, welded to the\nhub and the stile")
    b.lead(PX - 56, 168, G, 170, "51118, hub on its top race")
    b.lead(PX - 70, 140, G, 152, f"thrust collar, {fmt_mm(t.PIVOT_COLLAR_WELD)} fillet weld\nall round its underside only")
    b.lead(PX - 48, 32, G, 128, "8mm fillet weld all round")
    b.lead(PX - 60, 45 - 2.2 / k, G, 108, "M12×45 + split washer; weld nut\nin the sub-plate's floor counterbore")
    s.notes(["FRAME → HUB BRACKET", "3 hinge brackets FILLET-WELDED to both the hub tube and the leaf's pivot-edge stile (hub + leaf + cage = one weldment). Drawn full-size on SHEET 14 (Frame → Pivot-Post Connection)."])
    return s


def sheet11():
    s = Sheet(11, "FAN-B SWINGING MOUNT PANEL — FABRICATION · louver opening, pockets, tee-nuts + frame-tab holes", "DRAWN TO SCALE 1:3 · SECTIONS 1:1")
    s.HATCHED = True
    s.title(279, 418, "FAN-B SWINGING MOUNT PANEL — FABRICATION", fs=10.5)
    s.text(279, 415, "18mm exterior ply, bare · set into the near corner bay · swings with the leaf · stock + cut nesting → Plywood Cut Sheets", fs=7, ha="center", color=C_DIM)
    k, bw, bh = 1 / 3, t.FAN_B_BAND_W_CUT, t.FAN_B_BAND_H_CUT
    a, c, y0, zt = t.FAN_B_BAND_YC - bw / 2, t.FAN_B_BAND_YC + bw / 2, 78, t.PANEL_FAN_BAND_Z
    z0, yc, zc = zt - bh, t.FAN_B_YD, t.FAN_B_H
    v = s.view(140, y0, (bw + 20) * k, (bh + 20) * k, k, c + 10, z0 - 10, look="right", shop="board")
    v.see(["fb-ply", "fb-tee"], fasteners=False)
    v.hidden("fb-cleat")
    v.rect(yc - t.FAN_B_ADAPT_W / 2, zc - t.FAN_B_ADAPT_H / 2, t.FAN_B_ADAPT_W, t.FAN_B_ADAPT_H, fc="none", ec=C_DIM, ls=(0, (6, 3)), zorder=9)
    for y, z in D.pilots():
        v.circle(y, z, t.SMS14_PILOT_D / 2, fill=True, fc=C_OUT, zorder=9)
    v.cl(yc, z0 - 20, yc, zc + 230)
    v.cl(a - 12, zc, c + 12, zc)
    v.text(yc, zc - 22, "louver opening\n(thru, on fan CL)", color=C_DIM)
    v.text(yc - 20, zt - 54, "top cleat (interior face, hidden) — Sheet 13 C", fs=6, color=C_DIM, bg=True)
    v.text(yc, zc - t.FAN_B_ADAPT_H / 2 - 16, f"adapter plate {t.FAN_B_ADAPT_W} × {fmt_mm(t.FAN_B_ADAPT_H)} (ref.)", fs=6, color=C_DIM, bg=True)
    pu = lambda z: y0 + (z - z0 + 10) * k
    v.dh(c, a, pu(zt) + 11, fmt_mm(bw), ref=zt)
    lw, lh = t.LOUVER_CUT_W / 2, t.LOUVER_CUT_H / 2
    v.dh(yc + lw, yc - lw, pu(zc + lh - 22), fmt_mm(2 * lw), above=False, lbl_bg=True)
    v.dh(yc + t.LOUVER_STUD_PX / 2, yc - t.LOUVER_STUD_PX / 2, pu(zc + 172), f"{fmt_stock(t.LOUVER_STUD_PX)} (pockets)", ref=zc + t.LOUVER_STUD_PZ / 2, lbl_bg=True)
    v.dh(yc + t.FAN_B_ADAPT_SCR_Y, yc - t.FAN_B_ADAPT_SCR_Y, pu(zc + 212), f"{2 * t.FAN_B_ADAPT_SCR_Y}mm (pilots)", ref=zc + t.FAN_B_ADAPT_SCR_Z, lbl_bg=True)
    v.dh(yc, a, pu(z0 + 40), f"{r1(yc - a)} (fan CL)", lbl_bg=True)
    pl = lambda yd: 140 + (c + 10 - yd) * k
    v.dv(pl(yc + lw - 24), zc - lh, zc + lh, fmt_mm(2 * lh), right=True, lbl_bg=True)
    v.dv(290, zc - t.LOUVER_STUD_PZ / 2, zc + t.LOUVER_STUD_PZ / 2, f"{fmt_mm(t.LOUVER_STUD_PZ)} (pockets, mid pair on CL)", ref=yc - t.LOUVER_STUD_PX / 2, right=True, shift=-7)
    v.dv(300, zc - t.FAN_B_ADAPT_SCR_Z, zc + t.FAN_B_ADAPT_SCR_Z, f"{2 * t.FAN_B_ADAPT_SCR_Z}mm (pilots)", ref=yc - t.FAN_B_ADAPT_SCR_Y, right=True)
    v.dv(310, z0, zc, f"{fmt_mm(zc - z0)} to fan CL", ref=a, right=True)
    v.dv(132, zc - D.DUCT_TEE / 2, zc + D.DUCT_TEE / 2, f"{fmt_mm(D.DUCT_TEE)} (tee-nuts,\non CL)", ref=yc, right=False)
    q = [z0 + z for z in t.HP_BAND_TAB_ZS]
    for z1, z2 in zip([z0, *q], q):
        v.dv(118, z1, z2, whole(z2 - z1), ref=t.FAN_B_BAND_Y0 + t.FAN_B_BAND_W - t.HP_BAND_TAB_BOLT, right=False)
    v.dv(106, z0, zt, fmt_mm(bh), ref=c, right=False)
    tabs = sorted(j.at[1] for j in s.js if j.name == "Cleat screw")
    zs = next(j.at[2] for j in s.js if j.name == "Cleat screw")
    for p, w, txt in ((c, tabs[-1], r1(c - tabs[-1])), (tabs[-1], tabs[0], row(tabs))):
        v.dh(p, w, pu(zt) + 3, txt, ref=zs)
    v.dv(284, zs, zt, r1(zt - zs), ref=tabs[0], right=True)
    n = t.FAN_B_BAND_Y0 + t.HP_BAND_TAB_BOLT
    for p, w, d in ((c, t.FAN_B_BAND_Y0 + t.FAN_B_BAND_W - t.HP_BAND_TAB_BOLT, 2), (n, a, -2)):
        v.dh(p, w, pu(q[0] - 30), r1(p - w), ref=q[0], above=False, shift=d)
    G, tan = 324, "#8A5A1F"
    e = t.HP_BAND_TAB_BOLT - (a - t.FAN_B_BAND_Y0)
    v.lead(t.FAN_B_BAND_Y0 + t.HP_BAND_TAB_BOLT, q[2], G, 352, f"6× Ø10mm THRU, M8 tee-nut set\nfrom the exterior face (frame tabs,\n{r1(e)} in from each edge) — Sheet 13", color=tan)
    v.lead(yc - t.LOUVER_STUD_PX / 2, zc + t.LOUVER_STUD_PZ / 2, G, 304, f"6× Ø{t.FAN_B_POCKET_D} × {fmt_mm(t.FAN_B_POCKET_DEPTH)} DEEP nut pocket\n(exterior face) + Ø7.2 THRU")
    v.lead(yc, zc + D.DUCT_TEE / 2, G, 328, "2× Ø10mm THRU, M8 tee-nut set from\nthe exterior face + M8×20 hex bolt\n+ washer from inside (duct flange)", color=tan)
    v.lead(yc - t.FAN_B_ADAPT_SCR_Y, zc - t.FAN_B_ADAPT_SCR_Z, G, 90, f"4× Ø{t.SMS14_PILOT_D} × {fmt_mm(int(t.FAN_B_ADAPT_SCR_L - t.FAN_B_ADAPT_T))} DEEP pilot\n(#14 × {fmt_in(t.FAN_B_ADAPT_SCR_L)} zinc sheet-metal screw, adapter plate)")
    # sections through one of each hole
    for x, z, u, title, tips in ((420, zc, yc - t.LOUVER_STUD_PX / 2, "NUT POCKET (1:1)", ((4, 7, "Ø14 pocket"), (15, 3.6, "Ø7.2 thru"))), (420, q[1], t.FAN_B_BAND_Y0 + t.HP_BAND_TAB_BOLT, "TEE-NUT HOLE (1:1)", ((0.6, 9, "tee-nut flange, exterior"), (12, 4, "M8 barrel in the Ø10 hole")))):
        y = 250 if z == zc else 170
        w = s.view(x, y, 44, 50, 1, -12, u - 25, title, look="top", shop="nut pocket" if title.startswith("NUT") else None)
        w.cut(z, ["fb-ply", "fb-tee"], fasteners=False)
        w.dh(0, t.PANEL_FAN_PLY_T, y - 2, fmt_mm(t.PANEL_FAN_PLY_T), ref=u - 24, above=False)
        for i, (px, dy, q_) in enumerate(tips):
            w.lead(px, u + dy, 474, y + 40 - i * 14, q_)
    s.notes(["FAN-B SWINGING MOUNT PANEL", "• Set into the near corner bay (stile → near jamb, on the bottom beam), exterior face flush with the frame's; top edge at the skins' datum.",
             "• Fan/duct → Ventilation Sheet 3; ply→frame tabs + the top cleat → Sheet 13.", "• Bare exterior ply: seal the edges + paint; matte black on the interior face.",
             f"• Viewed from the EXTERIOR face (near wall at the right; in the 1:1 sections the exterior is at the left); louver on a {fmt_mm(round(t.FAN_B_ADAPT_T, 1))} adapter plate → Ventilation Sheet 3."])
    return s


def sheet12():
    s = Sheet(12, "DOOR-FRAME HARDWARE — CAM LATCH · HEADER PLATE", "ENLARGED DETAILS 1.2:1 AND 1:1 · VIEW 1:2")
    y, k, z = 128, 1.2, t.HP_LATCH_ZS[0]
    s.title(164, 402, "DETAIL A — LIFT-AND-TURN CAM LATCH (McMaster 1619A74) ON A BRIDGE TAB")
    s.text(164, 400, "plan section at a latch (looking down) · 1.2:1 · exterior/door LEFT → interior RIGHT", fs=6.6, ha="center", color=C_DIM)
    v = s.view(72, y + 38, 186, 190, k, -6, 78, look="top")
    v.cut(z, ["lf-stile", "bn-", "se-cut", "la-", "w-la"], skip=("bn-spacer", "bn-tab", "bn-back", "bn-sleeve", "bn-bot"), fasteners=False)
    Y, xf, YS = t.HP_LATCH_YD, t.HP_LATCH_FACE_X, D.YS0
    v.line([-14, 150], [YS, YS], color=C_CL, lw=1, ls=(0, (6, 3)), clip=False)
    v.text(152, YS + 4, "SWING CUT", color=C_CL, ha="right")
    top = y + 38 + 190 + 4
    v.dh(R, xf - t.HP_LATCH_TAB_T, top, whole(xf - t.HP_LATCH_TAB_T - R), ref=D.YS1)
    v.dh(xf - t.HP_LATCH_TAB_T, xf, top + 8, fmt_mm(t.HP_LATCH_TAB_T), ref=D.YS1)
    v.dv(236, Y, YS, r1(YS - Y), ref=xf + 40, right=True)
    v.dh(xf - t.HP_LATCH_CAM_D, xf, y + 36, f"{fmt_mm(t.HP_LATCH_CAM_D)} (45–55mm ADJ.)", ref=(110, 118), above=False)
    L, G = 66, 264
    v.lead(3, 212, L, 348, "LEAF FREE-EDGE STILE\n(2×2×0.120in RHS)", ha="right")
    v.lead(xf - t.HP_LATCH_CAM_D - 4, 125, L, 262, f"CAM ({fmt_mm(t.HP_LATCH_CAM_REACH)} reach) —\ndraws the leaf\nOUTWARD onto its stop", ha="right", color="#5A3A8A")
    v.lead(2, 100, L, 172, "FIXED LEFT BOX\n(4mm welded plate)", ha="right")
    v.lead(21.5, 112, L, 200, "STRIKE DOUBLER 4mm under the\ninterior flange — the cam\nbears on it", ha="right")
    v.lead(xf - 3, 222, G, 374, "STAND-OFF BAR + 6mm BRIDGE TAB\n(steel, welded to the stile; swings with the leaf)")
    v.lead(xf + 58, Y + 6, G, 300, "LIFT-AND-TURN HANDLE\n(interior face — egress)")
    v.lead(32, Y - 8.6, G, 180, "18 × 52mm VERTICAL SLOT (ply + flange +\ndoubler): released, the cam turns UP into\nit and the leaf swings clear")
    v.lead(20, 176.6, L, 312, "EPDM cut seal,\n12mm bulb closed\nto the 6mm gap", ha="right", color=D.SEAL)
    e = s.view(272, 90, 64, 66, 0.5, 78, z - 56, "FROM THE INTERIOR (1:2)", look="left")
    e.see(["bn-ply", "bn-in", "lf-stile", "la-"], fasteners=False)
    e.hidden("la-cam", "bn-strike")
    e.poly([(Y - 9, z - 9), (Y + 9, z - 9), (Y + 9, z + 43), (Y - 9, z + 43)], fc="none", ls=(0, (3, 2)), zorder=9)
    e.lead(Y - 8, z + 38, 266, 140, "slot 18 × 52mm, behind the handle\nand the bridge tab", ha="right")
    e.lead(112, z - 5, 266, 118, "cam and strike doubler (dashed),\nlatched", ha="right", color="#5A3A8A")
    lo, hi = K.bounds(s.by["la-tab-0"].solid)
    for p, q in ((lo[2], z), (z, hi[2])):
        e.dv(341, p, q, r1(q - p), ref=lo[1], right=True)
    X, y = 366, 128
    s.title(X + 71, 402, "DETAIL B — HEADER PLATE + TOP SEAL")
    s.text(X + 71, 400, "section at the doorway top, at a header bolt · 1:1 · exterior LEFT → interior RIGHT", fs=6.6, ha="center", color=C_DIM)
    b = s.view(X, y + 50, 118, 192, 1, -88, 2212)
    at = t.HEADER_PLATE_BOLT_YDS[1]
    b.see(["df-stile-near"], fasteners=False, faint=True)
    b.cut(at, ["df-plate", "ctx-header", "ctx-roof", "se-top", "lf-top", "lf-beam-near", "bn-out"], skip=("bn",))
    G = 490
    zp, bz = t.HEADER_PLATE_Z0, t.HEADER_PLATE_BOLT_Z
    op = t.DOOR_OPENING_H
    b.dv(X - 14, zp, zp + t.HEADER_PLATE_H, f"{fmt_stock(t.HEADER_PLATE_H)}", ref=t.HEADER_PLATE_X0, right=False)
    b.dv(X - 3, op, bz, whole(bz - op), ref=-60, right=False)
    b.dv(X - 3, zp, op, whole(op - zp), ref=t.HEADER_PLATE_X0, right=False)
    b.dh(-t.HP_EPDM_GAP, 0, y + 90, "15mm EPDM", ref=ZT - t.HP_EPDM_W, above=False)
    b.text(-55, 2350, "container DOOR\nHEADER (assumed)", fs=6.2)
    b.lead(-17, 2357, G, 372, f"HEADER PLATE ¼ × 4in A36 flat bar\n× {fmt_mm(t.DOOR_FRAME_W)}, welded to the stile tops")
    b.lead(-7, bz, 451, 291, f"8× M10×50 (91280A642) + washer into\nM10 rivet nuts 95105A207, @{t.HEADER_PLATE_BOLT_P}mm\n({t.HEADER_PLATE_BOLT_P - t.HEADER_PLATE_BOLT_IN}mm at the ends); heads 17mm above the leaf top")
    b.lead(-6, 2294, 441, 279, "1½ × ¾in (38.1 × 19.1mm) EPDM\non the leaf top rail, compressed\nto 15mm on the plate, full width", color=D.SEAL)
    b.lead(24, 2272, G, 262, f"leaf top rail (2×1 RHS on edge)\npanel top Z{ZT}")
    b.lead(-22, 2220, G, 222, "stile beyond, top end capped;\nits bolt holes: Sheet 19", color=C_DIM)
    b.lead(16, 2232.5, G, 196, "near bay top beam", color=C_DIM)
    s.notes(["TOP SEAL", f"The header must stop at least {round(-t.DOOR_HEADER_X_MAX + 0.5)}mm outboard of the panel plane (X0): MEASURE. Bed the plate in Sikaflex-1a.",
             f"The plate clears the drum cage top (Z{t.LT_CAGE_TOP}) by {whole(zp - t.LT_CAGE_TOP)}; the bottom edge seals on the pull-out apron (Sheet 16)."])
    return s


def sheet13():
    s = Sheet(13, "FAN-B PLY BAND — FRAME TABS (B) + THE NEAR SKINS' BOTTOM EDGE (C)", "SECTIONS TO SCALE 1.6:1 · FROM THE INTERIOR 1.2:1")
    k, T, zb = 1.6, t.PANEL_FAN_PLY_T, t.PANEL_FAN_BAND_Z
    q = [zb - t.FAN_B_BAND_H_CUT + a for a in t.HP_BAND_TAB_ZS]
    s.title(150, 410, "DETAIL B — PLY BAND → FRAME TAB")
    s.text(150, 408, "flat steel tab welded to the stile / jamb + pronged captive tee-nut\nPLAN SECTION through a tab (stile shown; the jamb is the mirror)", fs=6.6, ha="center", color=C_DIM)
    v = s.view(86, 216, 128, 176, k, -10, 172, look="top")
    v.cut(q[2], ["lf-stile", "fb-", "w-tab-stile"])
    a = t.FAN_B_BAND_Y0
    v.dv(205, a, a + t.HP_BAND_TAB_BOLT, fmt_mm(t.HP_BAND_TAB_BOLT), ref=(R, T + t.HP_BAND_TAB_T + 6), right=True)
    v.dv(214, a, a + t.HP_BAND_TAB_L, fmt_mm(t.HP_BAND_TAB_L), ref=T + t.HP_BAND_TAB_T, right=True)
    v.dh(0, T, 222, fmt_mm(T), ref=D.YS0, above=False)
    v.dh(T, T + t.HP_BAND_TAB_T, 222, fmt_mm(t.HP_BAND_TAB_T), ref=D.YS0, above=False)
    v.dh(0, R, 213, "2in RHS", ref=D.YS0, above=False)
    v.text(-14, 184, "EXTERIOR", color=EXT, bold=True, ha="right")
    v.text(R + 6, 184, "INTERIOR", color=INT, bold=True, ha="left")
    L, G = 82, 222
    v.lead(6, 275, L, 376, "18mm Fan-B ply (bare),\nexterior face FLUSH with\nthe frame's (Sheet 11)", ha="right", color="#6B4A10")
    v.lead(0.6, a + t.HP_BAND_TAB_BOLT + 8, L, 332, "M8 pronged TEE-NUT set from\nthe exterior face, flange\ncounterbored flush", ha="right", color="#8A5A1F")
    v.lead(2, 200, L, 266, "free-edge stile\n2×2×0.120in RHS", ha="right")
    v.lead(T + 5, a + 34, G, 376, "tab 6mm × 36mm × 40mm steel,\nWELDED to the stile face,\nlies on the ply's interior face")
    v.lead(T + 11, a + t.HP_BAND_TAB_BOLT + 5, G, 348, "M8 × 20mm hex bolt from\nthe INTERIOR, head on the tab")
    v.lead(T + 8, a + 2, G, 290, "fillet weld\n(interior side)")
    w = s.view(80, 100, 150, 84, 1.2, 177, q[2] - 35, "FROM THE INTERIOR — along the bolt axis", look="left")
    w.see(["lf-stile", "fb-", "w-tab-stile"])
    w.dv(236, q[2] - t.HP_BAND_TAB_H / 2, q[2] + t.HP_BAND_TAB_H / 2, fmt_mm(t.HP_BAND_TAB_H), ref=a + t.HP_BAND_TAB_L, right=True)
    w.lead(200, q[2] + 20, 74, 170, "stile", ha="right")
    w.lead(a + 3, q[2] - 14, 74, 116, "weld along the\ntab end", ha="right", color="#B03010")
    w.lead(a + t.HP_BAND_TAB_BOLT, q[2] + 3, 250, 166, "M8 head\non the tab")
    w.lead(295, q[2] - 24, 250, 114, "ply (beyond)", color="#6B4A10")
    X = 344
    s.title(X + 74, 410, "DETAIL C — NEAR SKINS' BOTTOM EDGE ON THE BAND")
    s.text(X + 74, 408, "vertical section, mid-bay · exterior left → interior right", fs=6.6, ha="center", color=C_DIM)
    at = D.cleat_yds()[1]
    c = s.view(X, 160, 148, 220, k, -20.5, 1160)
    c.cut(at, ["sk-near", "uc-near", "ft-near", "fb-ply", "fb-cleat"], pull=1)
    c.dh(0, R, 393, "2in frame depth", ref=zb)
    c.dh(0, T, 384, fmt_mm(T), ref=zb)
    c.dh(T, T + t.HP_BAND_CLEAT_T, 384, r1(t.HP_BAND_CLEAT_T), ref=zb)
    c.dv(X + 138, zb - t.HP_BAND_CLEAT_H, zb, fmt_stock(t.HP_BAND_CLEAT_H), ref=R, right=True)
    L, G = X - 4, 492
    c.lead(R + 12, zb, G + 18, 268, "Z1225 band top", color=C_DIM)
    c.lead(6, 1175, L, 176, "18mm Fan-B ply", ha="right", color="#6B4A10")
    c.lead(R - 6, 1192, G, 200, "CLEAT 32.8mm × 1½in (38.1mm) ×\n415mm — a 2×4 ripped;\nG/flex-glued to the ply, face FLUSH\nwith the frame's interior face")
    c.lead(1, zb - t.HP_BAND_CLEAT_H / 2, L, 222, "4× #8 × 1-1/4in flat-head wood\nscrew from the exterior face", ha="right")
    c.lead(-5, zb - 11.5, L, 282, "9001K936 channel — inner leg\nG/flex-bonded to the PLY face", ha="right")
    c.lead(R + 6, zb - 11.5, G, 236, "9001K936 channel — inner leg\nG/flex-bonded to the CLEAT face")
    c.lead(R + 6, 1280, G, 350, "1/8in HDPE skins float in the\nchannels, as every edge (Sheet 20)")
    c.lead(R + t.HP_UCH_W - t.HP_UCH_T - t.HP_FELT_T / 2, zb - 1, G, 300, "black felt on the outer leg")
    s.notes(["PLY BAND → FRAME", f"1. The band sits in the near corner bay on the bottom beam, {r1((t.FAN_B_BAND_W - t.FAN_B_BAND_W_CUT) / 2)} clear of the stile + jamb each side, exterior face flush with the frame's.",
             "2. 6 tabs, 3 on the stile + 3 on the jamb (Z from the band bottom: Sheet 11). Weld them with the ply clamped in place so each tab bears on it.",
             "3. Bond the near skins' bottom channels with G/flex 650 (aluminum → wood); every other channel edge is DP8010 on primed steel (Sheet 20)."])
    return s


def sheet14():
    s = Sheet(14, "FRAME → PIVOT-POST CONNECTION (hub hinge bracket)", "ELEVATION 1:8 · DETAIL 1:1 · BRACKET FACE 1:2")
    k, y0 = 1 / 8, 84
    v = s.view(120, y0, 52, 300, k, 385, -60, "ELEVATION — 3 brackets up the hub", look="near", shop="elevation")
    v.see(["pv-post", "hb-", "lf-pivot"], fasteners=False)
    v.line([385, -31], [0, 0], lw=1.4)
    v.cl(PX, -55, PX, 2330)
    for px, z in zip((184, 194, 204), t.HP_HINGE_BRKT_ZS):
        v.dv(px, 0, z, fmt_mm(z), ref=(0, 40), right=True)
    v.dv(114, t.HP_HINGE_BRKT_ZS[2], t.HP_HINGE_BRKT_ZS[2] + t.HP_HINGE_BRKT_H, fmt_mm(t.HP_HINGE_BRKT_H), ref=140, right=False)
    v.dh(PX, t.HP_STILE_X0 + t.HP_STILE_W, y0 + 20, "125mm axis → stile", ref=(280, 290), lbl_bg=True, shift=14)
    v.text(345, -30, "FLOOR (Z0)", color=C_DIM, ha="right")
    v.lead(PX + 55, 1500, 104, 290, "MOVING HUB TUBE (Ø112)\nrides the fixed 3½in (Ø88.9) post\n(Sheet 10)", ha="right")
    v.lead(115, t.HP_HINGE_BRKT_ZS[0] + 20, 104, 150, "3× HINGE BRACKET\nwelded to hub + stile", ha="right")
    v.lead(4, 2200, 200, 372, "LEAF PIVOT-EDGE STILE\n(2×2 RHS — TRAVELS with\nthe leaf)")
    x, y = 262, 214
    d = s.view(x, y, 250, 128, 1, 246, 2351, look="turned")
    s.title(x + 125, y + 160, "DETAIL — HINGE BRACKET (plan section, looking down)")
    z = t.HP_HINGE_BRKT_ZS[1] + t.HP_HINGE_BRKT_H / 2
    d.cut(z, ["pv-post", "hb-", "lf-pivot"], fasteners=False)
    d.cl(248, PY, -30, PY)
    d.text(-32, PY, "pivot line", color=C_CL, ha="left")
    d.dh(PX - t.PIVOT_HUB_OD / 2, 50, y + 52, f"{whole(PX - t.PIVOT_HUB_OD / 2 - 50)} on the pivot line", ref=PY, above=False)
    d.dh(PX, 50, y + 40, "125mm", ref=(PY, PY), above=False, lbl_bg=True)
    d.dv(x + 250 + 4, PY, D.YP0, "50mm bracket\n= stile", ref=0, right=True)
    d.lead(PX + 36, 2246, 270, y + 146, "moving hub tube Ø112\n(welded to the bracket's\nsaddle-cut end)")
    d.lead(25, D.YP0, 460, y + 146, "LEAF PIVOT-EDGE STILE\n(2×2 RHS)")
    d.lead(PX - 10, PY + 42, 340, y - 10, "FIXED post 3½in (Ø88.9)")
    d.lead(105, 2255, 384, y + 146, "hinge bracket, solid steel")
    e = s.view(x + 60, 92, 130, 76, 0.5, 246, t.HP_HINGE_BRKT_ZS[1] - 40, "BRACKET AND ITS WELDS, FROM THE NEAR WALL (1:2)", look="near", shop="bracket and welds")
    e.see(["hb-", "lf-pivot", "w-"], skip=("w-st", "w-tab", "w-beam", "w-jamb", "w-top", "w-la", "w-pe", "w-ear", "w-post", "w-collar", "w-df"), fasteners=False)
    e.dv(x + 196, t.HP_HINGE_BRKT_ZS[1], t.HP_HINGE_BRKT_ZS[1] + t.HP_HINGE_BRKT_H, fmt_mm(t.HP_HINGE_BRKT_H), ref=100, right=True)
    e.lead(54, t.HP_HINGE_BRKT_ZS[1] + t.HP_HINGE_BRKT_H + 2, x + 206, 158, "W6 fillet welds along the\nbracket's top and bottom edges", color="#B03010")
    # the block by itself
    b, (lo, hi), x, y = s.by["hb-brk-0"], K.bounds(s.by["hb-brk-0"].solid), 482, 106
    v = s.view(x - 1, y - 1, (hi[0] - lo[0]) / 2 + 2, (hi[1] - lo[1]) / 2 + 2, 0.5, hi[0] + 2, hi[1] + 2, look="turned", shop="bracket block")
    v.see(["hb-brk-0"], fasteners=False)
    v.dh(hi[0], lo[0], y - 6, r1(hi[0] - lo[0]), ref=hi[1], above=False)
    v.dv(x + (hi[0] - lo[0]) / 2 + 6, lo[1], hi[1], r1(hi[1] - lo[1]), ref=lo[0], right=True)
    q = PX - t.PIVOT_HUB_OD / 2 * math.cos(math.radians(38)), PY - t.PIVOT_HUB_OD / 2 * math.sin(math.radians(38))
    v.lead(*q, x - 6, y + 5, f"R{fmt_num(t.PIVOT_HUB_OD / 2)}", ha="center", fs=6)
    s.title(x + 25, y + 34, "BRACKET BLOCK, FROM ABOVE (1:2)", fs=7)
    s.text(x + 25, y + 29.5, f"3 off, {fmt_mm(t.HP_HINGE_BRKT_H)} tall, 2 × 3in steel bar", fs=6, ha="center")
    # the plate in each end of the stile
    T, q, a, x, y = t.HP_STILE_CAP_T, t.HP_FRAME_WELD, t.HP_STILE_W - 2 * t.LT_FRAME_T, 236, 112
    s.title(x + 28, 172, "STILE END PLATE (1:1)", fs=8)
    p = s.view(x, y, t.HP_STILE_W, 42, 1, t.HP_STILE_X0 + t.HP_STILE_W, D.ZC - 40, look="near", shop="end plate")
    p.cut(D.YP0 + 20, ["lf-pivot", "w-pivot-cap"], fasteners=False)
    p.dv(x + t.HP_STILE_W + 4, D.ZC - T, D.ZC, fmt_stock(T), ref=t.HP_STILE_X0, right=True, shift=13)
    p.lead(t.HP_STILE_X0 + t.HP_STILE_W - t.LT_FRAME_T - 1, D.ZC - 1, x - 14, y + 54, f"W8 · {fmt_mm(q)} × 45° bevel,\nall round, ground flush", color="#B03010")
    p.text(t.HP_STILE_X0 + t.HP_STILE_W / 2, D.ZC - 24, f"top end shown,\nfoot the same", fs=6)
    b = s.view(x + 14, 84, a / 2, a / 2, 0.5, t.HP_STILE_X0 + t.LT_FRAME_T + a, D.YP0 + t.LT_FRAME_T + a, look="turned")
    b.rect(t.HP_STILE_X0 + t.LT_FRAME_T, D.YP0 + t.LT_FRAME_T, a, a, fc="none", ec=C_OUT, lw=1.1)
    b.dh(t.HP_STILE_X0 + t.LT_FRAME_T, t.HP_STILE_X0 + t.LT_FRAME_T + a, 81, fmt_mm(round(R - 2 * t.LT_FRAME_T, 1)), above=False)
    b.dv(x + 10, D.YP0 + t.LT_FRAME_T, D.YP0 + t.LT_FRAME_T + a, fmt_mm(round(R - 2 * t.LT_FRAME_T, 1)), right=False)
    s.text(x + 40, 96, f"PLATE BLANK (1:2)\n{fmt_stock(T)}, qty 2", fs=6)
    s.notes(["NOTES", f"End plates: {fmt_stock(T)} steel, one let into each end of the pivot-edge stile, flush with it (W8). Round the corners to suit the tube. Drill one of the stile's rivet holes before closing the second end, to let the hot air out.", "Each bracket is a solid steel block the stile's width, on the near-wall side of the pivot line; its hub end is saddle-cut to the tube and FILLET-WELDED to it, its other end to the leaf's PIVOT-EDGE STILE — so the hub + leaf frame + drum cage swing as ONE weldment about the fixed post. No bolts pass through the closed stile; all-welded steel."])
    return s
