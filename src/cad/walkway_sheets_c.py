# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_c.py — Sheets 6 and 7: the widened bracket, and the change of deck width on a transition bracket."""
import spray_tray_def as TR
import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock
from walkway_base import ARM_WIDE, BAR, EDGE, GREEN, MESH, WELD_C, WW, Part, Sheet, bracket, bracket_section, drilled, grate, tray, typical

TRAY_INK = "#4F6652"
BOX = dict(bbox=dict(fc="none", ec="none", pad=1))


def sheet6():
    x = sorted(set(D.WIDE) - set(D.TRANS))[1]
    P, J = bracket(wide=True, x=x, high=235)
    typical(P, J, "b", x, reach=t.WALKWAY_NEAR_WIDE_W)
    P, J = drilled(P, J)
    P += tray()
    reach, plate, corr, rt = t.WALKWAY_ARM_REACH_WIDE, t.WALKWAY_WIDE_BRACKET_T, D.WALL, t.WALKWAY_REINF_T_WIDE
    s = Sheet(6, f"Cross-section — widened bracket (EP/battery zone, {fmt_mm(reach)} arm; plate face: Sheet 10)", "1:1.5 · SECTION ALONG X", P, J)
    k, x0, y0 = 1 / 1.5, 78, 170
    v = s.view(x0, y0, 640 * k, 260 * k, k, -88, -18, look="left")
    X, Z = (lambda q: x0 + (q + 88) * k), (lambda q: y0 + (q + 18) * k)
    s.title(X(260), Z(248), "WIDENED BRACKET CROSS-SECTION (LOOKING ALONG X)")
    gap, w, z, arm, bot = D.GAP, t.WALKWAY_NEAR_WIDE_W, t.WALKWAY_H, D.GZ, D.AZ
    pan = bracket_section(v, x, w, 552)
    rim = t.tray_rim_top_z(0, t.PROC_TRAY_YD_NEAR)
    lo, hi = t.WALKWAY_BRACKET_BOLT_Z_LO_WIDE, t.WALKWAY_BRACKET_UPPER_BOLT_Z
    c = dict(fs=6, ha="right", **EDGE | {"relpos": (1, 0.5)})
    v.lead(-1, 230, X(-50), Z(236), f"CORRUGATED WALL — ONE {fmt_mm(D.SHEET)}\nCORTEN SHEET (OUTER CRESTS\nOUT OF PLANE)", **c)
    v.lead(-14, hi + t.WALL_SLEEVE_OD / 2 - 1, X(-50), Z(214), f"CRUSH SLEEVE {fmt_stock(t.WALL_SLEEVE_OD)} OD\nDOM, {fmt_dia(t.WALL_SLEEVE_ID)} BORE, ×≈{fmt_mm(round(t.WALL_SLEEVE_L))}\n— CUT TO MEASURED DEPTH", **c)
    v.lead(-corr - rt - 14, hi, X(-68), Z(163), f"2× M12×{N.M12_BOLT_L}\nAT Z={hi}\nABOVE DECK\n(SHEET 10)", **c)
    v.lead(-corr - rt, 112, X(-68), Z(110), f"REINF. PLATE\n{fmt_mm(t.WALKWAY_REINF_W)}\n× {fmt_in(t.WALKWAY_REINF_H)} × {fmt_in(rt)}\n(EXTERIOR)\nWW4 {WW['WW4'].split(',')[0]}", **c | {"color": "#A06010"})
    v.lead(-corr - rt - 14, lo, X(-68), Z(62), f"WF2 · 2× M12×{N.M12_BOLT_L}\n+ WASHER\nAT Z={lo},\nSTRADDLE GUSSET\n(SHEET 10; TURNED\nINTO THE CUT)", **c)
    e = dict(fs=6.4, **BOX)
    v.lead(plate + 14, hi + 4, X(44), Z(196), f"FLAT WASHER + SPLIT LOCK\n+ M12 HEX NUT ({fmt_mm(t.M12_NUT_H)})", relpos=(0, 0.5), **e)
    v.lead(gap + 105, z - 8, X(70), Z(172), f"MOLDED GRP (FIBERGLASS) GRATING\n{fmt_mm(D.GT)} · VINYL-ESTER · GRIT TOP", relpos=(0.3, 0), **e)
    v.lead(gap + w - D.CLIP_IN + 5, z + 4, X(390), Z(174), f"WF5 · 316 SS SADDLE CLIP\n8.8 ZINC M{t.WALKWAY_CLIP_SCREW_D}×{t.WALKWAY_CLIP_SCREW_L} INTO M{t.WALKWAY_CLIP_SCREW_D} RIVET NUT", relpos=(0.6, 0), **e)
    v.text(gap + w / 2, z + 22, "US 9 SHOE PAIR (270mm LONG × 100mm WIDE)", fs=6)
    v.dh(0, reach, Z(226), f"{fmt_mm(reach)} WIDENED ARM REACH ({fmt_mm(reach - plate)} TUBE)", ref=(200, arm))
    v.dh(0, t.WALKWAY_ARM_REACH, Z(211), f"{fmt_mm(t.WALKWAY_ARM_REACH)} STD (REF)", color="#707070", ref=(200, z))
    b = dict(fs=6.2, **BOX)
    v.lead(plate, bot + 7, X(28), Z(bot + 13), f"WW2 · {WW['WW2']}", color=WELD_C, relpos=(0, 0.5), **b)
    v.lead(60, bot - 1.5, X(84), Z(78), f"WW3 · {WW['WW3']}", color=WELD_C, relpos=(0, 0.6), **b)
    v.lead(28, 34, X(38), Z(30), f"GUSSET\n({fmt_mm(t.WALKWAY_GUSSET_REACH)})\nSTOPS\nBEFORE\nTRAY RIM", relpos=(0, 0.7), **b)
    v.lead(t.PROC_TRAY_YD_NEAR, rim - 6, X(98), Z(58), f"TRAY RIM {fmt_mm(t.PROC_TRAY_RIM)}", color=TRAY_INK, relpos=(0, 0.5), **b)
    v.lead(250, bot + 0.5, X(212), Z(72), f"WIDENED BRACKET\n{fmt_in(plate)} PLATE (vert leg + gusset)\n+ {ARM_WIDE} TUBE ARM\n(welded on, top Z{arm})", relpos=(0.4, 1), va="top", **b)
    at = t.tray_gutter_w(x)
    v.lead(140, TR.gutter(x, 140) - 3, X(120), Z(-26), f"NEAR-RIM GUTTER {fmt_mm(at)} WIDE\nfloor Z{fmt_num(round(TR.gutter(x, 140), 1))} at this X{x} section → Z{fmt_num(t.PROC_TRAY_GUTTER_Z_CENTER)} at the X{t.PROC_TRAY_DRAIN_X} pickup", color=TRAY_INK, relpos=(0.2, 1), va="top", **b)
    v.text(300, pan(300) + 8, "WASH WATER (~15mm)", fs=6, color="#2F6FA8")
    q = reach * 0.7
    v.dv(X(q), pan(q), bot, f"{fmt_mm(bot - pan(q))} HERE, {fmt_mm(bot - t.tray_floor_z(0, q))}\nAT THE TRAY ENDS", color=GREEN, right=False)
    v.text(q + 72, 62, "CLEAR AIR (NO LEGS, NO BEAM\n— FILM LAYS FLAT HERE)", fs=6, color=GREEN)
    v.dv(X(172), bot, rim, f"{fmt_mm(bot - rim)}\nCLR", color=GREEN, ref=t.PROC_TRAY_YD_NEAR)
    v.dv(X(172), rim - t.PROC_TRAY_RIM, rim, fmt_mm(t.PROC_TRAY_RIM), color=TRAY_INK)
    v.dv(X(566), 0, arm, f"{fmt_mm(arm)} ARM TOP", ref=reach)
    v.dv(X(566), arm, z, fmt_mm(D.GT), ref=reach)
    v.dv(X(588), 0, z, f"{fmt_mm(z)}\nDECK TOP", ref=reach)
    v.dv(22, 0, t.WALKWAY_WIDE_BRACKET_H, f"{fmt_mm(t.WALKWAY_WIDE_BRACKET_H)} VERT LEG", ref=-corr - rt, right=False)
    v.dh(-corr, 0, y0 - 3, f"{fmt_mm(corr)} CORR", above=False, ref=0)
    v.dh(0, t.PROC_TRAY_YD_NEAR, y0 - 3, fmt_mm(t.PROC_TRAY_YD_NEAR), above=False, ref=0)
    s.text(X(360), Z(-34), "Yd  (container width, 0 = pinhole wall)  →", fs=6.6, style="italic")
    s.notes(N.w6())
    return s


def sheet7():
    xb = D.TRANS[0]
    P, J = D.build()
    key = f"cn{D.STATIONS.index(xb) + 1}"
    P = [p for p in P if p.key.startswith((key + "-", "cn1-reinf", "deck-near-lift", "deck-near-widened"))]
    J = [j for j in J if (set(j.through) | {j.into}) & {p.key for p in P}]
    P.append(Part("wall", "Container side wall", D.corrugated(xb, True, 200, xb - 210, xb + 210), "steel", "", "#C9C9C9", make="context"))
    s = Sheet(7, "Width transition detail — plan view at bracket", "1:1.6 · LOOKING DOWN · Yd → RIGHT / X ↓", P, J)
    k, x0, y0, half = 1 / 1.6, 60, 120, 205
    v = s.view(x0, y0, 600 * k, 2 * half * k, k, -62, xb + half, look="top-side")
    X, Z = (lambda q: x0 + (q + 62) * k), (lambda q: y0 + (xb + half - q) * k)
    over = y0 + 2 * half * k
    s.title(X(240), over + 32, "PLAN VIEW — WIDTH TRANSITION AT BRACKET")
    s.text(X(240), over + 30, f"LOOKING DOWN · WALL AT LEFT · Yd → RIGHT · X ↓ — X{fmt_mm(D.TRANS[0])} BRACKET (X{fmt_mm(D.TRANS[1])} IS ITS MIRROR)", fs=6.4, ha="center", color="#404040")
    gap, std, wide, reach, ear = D.GAP, t.WALKWAY_W, t.WALKWAY_NEAR_WIDE_W, t.WALKWAY_ARM_REACH_WIDE, t.WALKWAY_NEAR_WIDE_EAR
    aw, tw, lip = t.WALKWAY_BRACKET_ARM_W_WIDE, t.WALKWAY_TRANSITION_PLATE_W, t.PROC_TRAY_YD_NEAR
    v.see([key, "cn1-reinf", "wall"])
    grate(v, "deck-near-lift", alpha=0.42, pairs=True, lw=0.5, edge=1.6)
    grate(v, "deck-near-widened", alpha=0.42, pairs=True, lw=0.5, edge=1.6, color="#C9BE98")
    v.line([lip, lip], [xb - half, xb + half], color="#3A7A3A", lw=1.2, ls="--", zorder=14)
    th = t.WALKWAY_WIDE_BRACKET_T
    v.rect(th, xb - th / 2, t.WALKWAY_GUSSET_REACH - th, th, fc="none", lw=1, ls=(0, (3, 2)), zorder=16)
    for q in (-tw / 2, tw / 2):
        v.line([th, reach], [xb + q] * 2, lw=1, ls=(0, (5, 3)), zorder=15)
    clips = [(x, y) for piece, x, y in D.clip_points() if piece in ("deck-near-lift", "deck-near-widened") and abs(x - xb) < 60]
    long, short = 2 * MESH + BAR, 24
    for x, y in clips:                                          # the saddle spans two bars; on the ear it is turned to stay inside it
        a, b = (long, short) if y > gap + std else (short, long)
        v.rect(y - a / 2, x - b / 2, a, b, fc="#7C8696", lw=0.9, alpha=0.85, zorder=17)
        v.poly([(y + 5.8 * c_, x + 5.8 * s_) for c_, s_ in ((1, 0), (0.5, 0.866), (-0.5, 0.866), (-1, 0), (-0.5, -0.866), (0.5, -0.866))], fc="#3A3F48", lw=0.7, zorder=18)
    c = dict(fs=6.4, **BOX)
    s.text(X(0), over + 22, "OUTSIDE ←│→ INSIDE ", fs=7.4, bold=True, ha="center", va="center")
    v.lead(-0.6, xb - 35, X(-22), Z(xb - 125), "INNER FLAT\n(Yd=0)", relpos=(0.6, 0), **c)
    v.lead(-29.5, xb + 112, X(-25), Z(xb + 150), "WALL: one\nfolded sheet,\nits hollows\ngo outward", relpos=(0.1, 1), **c)
    v.lead(-39.5, xb + 60, 28, Z(xb + 60), "EXTERIOR\nPLATE", relpos=(1, 0.5), **c)
    v.lead(-34, xb + 135, 14, Z(xb + 135), f"WW4 · {WW['WW4'].split(',')[0]}\n(plate → wall)", color=WELD_C, relpos=(1, 0.5), **c)
    v.lead(gap + std - 14, xb - 170, X(gap + std) + 10, Z(xb - 172), f"STANDARD GRATING, {fmt_mm(std)}", relpos=(0, 0.5), **c)
    v.lead(gap + wide - 14, xb + 150, X(gap + wide) + 10, Z(xb + 148), f"WIDENED GRATING, {fmt_mm(wide)}", relpos=(0, 0.5), **c)
    v.lead(D.JOINT_YDS["widened"][-1] + 4, xb - D.JOINT_X - 5, X(430), Z(xb - 150), f"WF5 · 316 SS SADDLE CLIP — 8.8 ZINC M{t.WALKWAY_CLIP_SCREW_D}×{t.WALKWAY_CLIP_SCREW_L},\nTAPPED M{t.WALKWAY_CLIP_SCREW_D} THROUGH PLATE + ARM WALL (TYP. BOTH SIDES)", relpos=(0, 0.8), **c)
    v.lead(gap + std + 40, xb - ear + 9, X(322), Z(xb - 106), f"EAR: WIDENED PANEL RUNS {fmt_mm(ear)} PAST THE JOINT —\nOVER THE ARM AND {fmt_mm(ear - aw / 2)} BEYOND, SO IT HOLDS TWO\nWHOLE GRATING BARS (NOTCH {fmt_mm(ear)} × {fmt_mm(std)})", relpos=(0.3, 0), **c)
    v.lead(reach - 2, xb - 10, X(545), Z(xb - 100), f"BEARING PLATE\n{fmt_mm(tw)} × {fmt_mm(reach - th)} × {fmt_in(D.TPT)}\n(WELDED TO ARM)", relpos=(0, 0.3), **c)
    v.lead(reach - 12, xb + aw / 2 - 3, X(545), Z(xb + 90), f"BRACKET ARM\n{ARM_WIDE} TUBE\n× {fmt_mm(reach - th)}\n({fmt_mm(reach)} REACH)", relpos=(0, 0.7), **c)
    v.lead(th + 2, xb, 8, Z(xb), f"GUSSET UNDER\nTHE ARM\n(hidden), {fmt_mm(t.WALKWAY_GUSSET_REACH)}\nfrom the wall", relpos=(1, 0.5), **c)
    low = y0 - 5
    v.dh(gap, gap + std, over + 14, fmt_mm(std), ref=xb - half)
    v.dh(0, lip, over + 6, f"{fmt_mm(lip)} TO THE TRAY LIP", color="#3A7A3A", ref=xb - 60)
    v.dh(gap, gap + wide, low, fmt_mm(wide), ref=xb + half, above=False)
    v.dh(gap + std, gap + wide, Z(xb - ear - 14), f"{fmt_mm(wide - std)} EXTENDED", lbl_bg=True)
    v.dv(X(560), xb - tw / 2, xb + tw / 2, fmt_mm(tw), ref=reach, lbl_bg=True)
    v.dv(X(600), xb - aw / 2, xb + aw / 2, f"{fmt_stock(aw)} ARM", ref=reach, lbl_bg=True)
    v.dv(X(640), xb - ear, xb, f"{fmt_mm(ear)} EAR", ref=gap + wide, lbl_bg=True)
    s.notes(N.w7())
    return s
