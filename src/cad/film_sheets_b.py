# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets_b.py — Sheets E5 and E6: one corner's mechanism, and how the frame hangs from it."""
import math

import film_def as D
import film_notes as N
import kernel as K
import tbs_constants as t
from film_base import HID, Sheet, about, corner
from film_plane_poses import max_swing_at
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

RED, GREEN, PURPLE, GUIDE, GOLD = t.C_FP_CARRIAGE, t.C_FP_TILT, t.C_FP_SWING, "#B05A00", "#9A6A00"
WHITE = dict(bbox=dict(fc="white", ec="none", alpha=0.88, pad=1.2))


def group(tag, *names):
    return [f"{tag}-{n}-" for n in names]


def e5():
    c, P, J = corner("BL", rails=True)
    s = Sheet("E5", "Corner carriage detail — acetal skate on 3×1.5 6061 Al U-channel + cross-slides + how the corner pivots on its rod end", "A 1:2 · B 1:1.25 (swung 1:2.4) · SECTIONS 1:1.3 · C 1.25:1 · D 1.2:1 (mm)", P, J)
    # A: side elevation from the film side, the cross-slides outside the cut taken away
    k, y = 1 / 2, 222
    y0, z0 = c.py - 230, c.zc - 135
    v = s.view(40, y, 162, 128, k, y0, z0, look="left")
    s.title(12, 402, "A — CORNER ASSEMBLY ELEVATION  (BOTTOM / weight corner, from the film side; Yd × Z — the plate hangs below the rail)", ha="left")
    v.see(group("BL", "sk") + ["BL-rl-stub", "BL-rl-lip", "BL-rl-stop", "BL-rl-removable"], fasteners=True)
    v.hidden("frame-fr-left")
    v.hidden("BL-sk-load0-roller", "BL-sk-load1-roller", "BL-sk-keep0-roller", "BL-sk-keep1-roller", "BL-sk-guide")
    a, b = c.py - t.SKATE_ROLLER_SP / 2, c.py + t.SKATE_ROLLER_SP / 2
    v.dh(a, b, y + 133, f"{t.SKATE_ROLLER_SP}mm roller pitch", ref=c.zc + t.SKATE_KEEPER_Z)
    v.dv(34, c.zb, c.zt, "76mm\nweb", ref=y0)
    v.dv(206, t.FP_FRAME_Z0, c.zc, "3mm film bottom\nvs rail center", ref=c.py + 60, right=True)
    v.cl(a, c.zb - 32, a, c.zt + 32)
    for z in (c.zb - 38, c.zt + 38):
        v.text(a, z, "A", bold=True, fs=8, bg=True)
    v.lead(y0 + 60, c.zc - 4, 14, 236, "DEPTH RAIL (Y) — 3×1.5 6061 Al U-channel, web-vertical,\nruns in Yd; the traverse (~2.4 m floor rail)", **WHITE)
    v.lead(c.brake_y - 40, c.zt + 30, 14, 372, "RAIL BRAKE (BL, BR) — 5128A63 hold-down toggle clamp along\nthe rail: base on a 304 seat angle, M4 spindle lengthened to\nthe top flange, handle toward the pinhole (View D, Section A-A)")
    v.lead(c.ty - 50.8, c.zt + 70, 14, 350, "2x2 6061 Al frame angle + ACM/muslin (dashed) —\nrises UP (the rigid plane)")
    v.lead(c.py + 34, c.zt + 4, 196, 372, "CARRIAGE PLATE 6061-T6 (red) — the skate axles + J1\nhang off it (hole pattern + dimensions: Sheet F3)", color=RED)
    v.lead(b + 8, c.zc + 9, 214, 346, "4-wheel acetal skate (dashed) — Ø1¼in (31.8mm) LOAD\nrollers on the bottom flange + Ø1⅛in (28.6mm) KEEPER\nrollers under the top flange (captive) + 2 GUIDE\nrollers between them (F3 Detail G)", **WHITE)
    v.lead(c.bc + 10, c.zb - 60, 212, 262, f"Z (TILT) way {t.XSLIDE_Z_BAR_LEN}mm — 304 flat bar on a J1\nspacer, in front of the plate (green)", color=GREEN)
    s.text(14, 398, "GUIDE (TOP) CORNER — the mirror: the SAME web-vertical rail + captured skate. The KEEPER (capture) rollers react the plane's tip-force at the top\ninstead of the load rollers taking gravity here — no separate mechanism; same cross-slides, rod end, and plate. Only the load direction differs\n(all four corners share the part set).", fs=6)
    s.text(14, 228, f"Rod end, X (swing) way + both carriages and the frame corner are\n{t.FP_FRAME_SIDE_CLR}mm INBOARD of this view, outside the frame sweep — Sheet E6", fs=6.4)
    # A-A and B-B
    k, y = 1 / 1.3, 245
    x0 = c.wo - 14
    v = s.view(330, y, 78, 152, k, x0, c.zb - 50)
    s.title(300, 402, "SECTION A-A — BOTTOM (weight) carriage", ha="left")
    s.text(300, 401, "web-vertical channel; cut through the first roller pair", fs=6)
    v.cut(a, group("BL", "sk") + ["BL-rl-"], beyond=60)
    guides(v, c)
    zz = lambda q: v.y + (q - v.z0) * k
    v.dv(324, c.zb, c.zt, '76mm\n(3")', ref=c.wo)
    v.dh(c.wo, c.toe, zz(c.zb) - 25, "38mm", ref=c.zb, above=False)
    v.lead(c.wo + 1.5, c.zt - 20, 318, 344, "WEB (outboard,\nsplice face)", ha="right")
    v.lead(c.brake_x, c.zt + 36, 412, 384, "toggle-clamp brake 5128A63 (end view) — along\nthe rail, on a 304 seat angle; M4 spindle lengthened")
    v.lead(c.cx + 5, c.zc + t.SKATE_KEEPER_Z + 9, 412, 366, "KEEPER roller Ø1⅛in (28.6mm) — runs 2.4mm under\nthe top flange = uplift backstop (the top guide\nmeets the flange first)")
    v.lead((c.go + c.gi) / 2, c.zc - 30, 412, 296, "→ cross-slide stack (Z/X)\n→ rod end → film corner")
    v.lead(c.toe - 3, c.zb + 9, 412, 280, "LIPS — ¼in sq 6061 bar at each flange toe (F2 Detail L);\nthe guides run between them and the web", color=GREEN)
    v.lead(c.pout - 1, c.zc + t.SKATE_LOAD_Z, 412, 312, "M6 flat-head FLUSH in the plate → tapped axle;\nwasher + circlip on the free end (F3)")
    v.lead(c.cx - 7, c.zc + t.SKATE_LOAD_Z - 11, 318, 292, f"Ø1¼in (31.8mm) LOAD roller\non Ø10 axle — wide face,\n{fmt_mm(t.SKATE_WEB_CLR)} to web, {fmt_mm(t.SKATE_LIP_CLR)} to lip", ha="right")
    v.lead(c.cx - 12, c.zb + 9, 318, 274, "GUIDE ROLLERS 6001-2RS ×2\n(dashed: at the skate center,\nbetween the roller pairs) —\nbottom on the web, top on the\ntop lip: they carry the roll\ncouple (F3 Detail G)", ha="right", color=GUIDE)
    v.ax.annotate("", xy=(c.cx, c.zb + 7), xytext=(c.cx, c.zc + 1), arrowprops=dict(arrowstyle="-|>", color="#C0202A", lw=1.4), zorder=40)
    v.lead(c.cx, c.zc - 2, 318, 322, "WEIGHT", ha="right", color="#C0202A")
    brake_side(s, c)
    return section_bb(s, c, k)


def brake_side(s, c):
    """D: the rail brake whole, from the rail's web side; View A has the Z way in front of it."""
    k, y, base = 1.2, 330, c.zt + t.FP_RAIL_BRAKE_LEDGE_H
    g = "BL-sk-brake-"
    s.title(412, 402, "D — RAIL BRAKE  (from the rail's web side; pinhole to the right)", ha="left")
    v = about(s, 440, y, 104, 56, k, c.brake_y - 28, c.zt + 14, look="right")
    v.see([g, "BL-sk-plate", "BL-rl-stub", "BL-rl-removable"], fasteners=True)
    v.hidden(g + "seat")
    for a, b in ((c.zt + 4, base + 10.5), (base + 18, base + 0.87 * 25.4)):
        v.thread((c.brake_y, a), (c.brake_y, b), 4)
    lo, hi = K.bounds(s.by[g + "seat"].solid)
    end = K.bounds(s.by[g + "handle"].solid)[0][1]
    v.lead(end + 8, base + 23, 520, 396, "handle")
    v.lead(c.brake_y - 6, base + 14, 414, 394, "hold-down arm")
    v.lead(c.brake_y, base + 5, 412, 372, "M4 spindle,\nlengthened;\n2 nuts")
    v.lead(c.brake_y + 4, c.zt + 2, 412, 350, "neoprene tip\non the top\nflange")
    v.lead((lo[1] + hi[1]) / 2 + 6, base + 9, 462, 396, "clamp 5128A63: base + bracket")
    v.lead(lo[1] + 4, base - 1, 500, 322, "304 seat angle: ledge over the rail,\nleg behind it (dashed)")
    v.lead(lo[1] + t.FP_BRAKE_SEAT_SCREW_END, base - t.FP_BRAKE_SEAT_DROP, 412, 322, "2× M4 flat-head: seat leg →\ncarriage plate (hidden)")
    v.lead(lo[1] + 6, base + 3, 508, 368, "2× M4: base → ledge")


def guides(v, c):
    gx = c.cx + c.cin * t.FP_GUIDE_X
    for z in (t.FP_GUIDE_Z_BOT, t.FP_GUIDE_Z_TOP):
        v.rect(gx - t.FP_GUIDE_OD / 2, c.zc + z - t.FP_GUIDE_W / 2, t.FP_GUIDE_OD, t.FP_GUIDE_W, fc="none", ec=GUIDE, ls="--", zorder=12)


def section_bb(s, c, k):
    q, P, J = corner("TR", rails=True)
    s.show(P, J)
    y = 87
    v = s.view(350, y, 72, 146, k, q.gi - 8, q.zb - 60)
    s.title(330, 238, "SECTION B-B — TOP carriage (TR knob brake; TL none)", ha="left")
    s.text(330, 237, "as A-A, cut on the brake stud; the carriage plate grows DOWN", fs=6)
    v.cut(q.brake_y, group("TR", "sk") + ["TR-rl-"], beyond=70, pull=1.5)
    guides(v, q)
    v.line([q.gi - 8, q.wo + 20], [t.C_HGT] * 2, clip=False, lw=1.6)
    v.text(q.wo + 14, t.C_HGT + 4, "CEILING", fs=6)
    v.dv(424, q.zb, q.zt, '76mm\n(3")', ref=q.wo, right=True)
    v.lead(q.brake_x + 14, q.zt + 33, 440, 196, f"TR brake: star knob 2907T56 on a 6mm\ntapped ledge; 2 disc springs hold the\npad at {t.FP_TR_BRAKE_FORCE} N (F3 View C)")
    v.lead(q.gi + 3, q.zb - 34, 440, 100, "→ cross-slide stack (Z/X)\n→ rod end → film corner")
    # C: the X slide in section
    q, P, J = corner("TL")
    s.show(P, J)
    s.title(12, 214, "C — CROSS-SLIDE SECTION  (X slide, on a gib screw)", ha="left")
    v = about(s, 44, 118, 80, 84, 1.25, (q.xy0 + q.xy1) / 2, sum(q.xcz) / 2 - 3, look="left")
    v.cut(q.jx + t.FP_GIB_SCREW_X, group("TL", "xc", "zc"), ["TL-xc-rod", "TL-xc-jam"])
    v.lead(q.xy0 + 3, q.xcz[1] - 3, 12, 206, "304 carriage — the MOVING part")
    v.lead(q.py0 + 3, q.pz[0] + 20, 38, 176, "304 flat-bar WAY\n¼in × 1½in\n(6.4 × 38.1mm)\n— Z tilt / X swing\n(true section +\ndims: Sheet F4)", ha="right")
    v.lead(q.py0 + t.XSLIDE_BAR_T + 1.6, q.pz[1] - 5, 126, 190, f"UHMW pad\n{fmt_mm(t.XSLIDE_UHMW_T)} —\nself-lube, DRY\n(both faces)", color=GOLD)
    v.lead(q.py0 + 1.5, q.pz[0] - 9.5, 12, 112, "adjustable brass GIB + 2× M6×8 flat-tip SET screws —\nheadless, hex-socket, threaded THROUGH the bottom wall\n(turns from OUTSIDE); sets the drag that HOLDS the\ngravity Z axis, yet still hand-slides")
    v.lead(q.hy0 + 5, q.pz[0] - 18, 126, 130, "304 hanger plate →\nrod end (Diagram B)")
    pivot(s)
    s.notes(N.e5())
    return s


def plan_of(s, tag, x, y, w, h, k, swing=0, **a):
    """Section on the tilt bolt, from above, at a swing; the corner's bracket, frame, hanger and rod end."""
    c, P, J = corner(tag, swing=swing, yd=D.PARK) if swing else corner(tag)
    s.show(P, J)
    dx, dy, _ = D.pose(0, swing)[3][tag]
    v = s.view(x, y, w, h, k, c.jx + dx - w / 2 / k, c.jy + dy - (h * 0.42) / k, look="top")
    v.cut(c.jz, group(tag, "xc", "fr") + ["frame-fr-left", "frame-fr-bottom"], [f"{tag}-xc-handle", f"{tag}-xc-carriage", f"{tag}-xc-pad", f"{tag}-xc-gib"], beyond=20)
    return v, c, dx, dy


def pivot(s):
    s.title(158, 216, "B — HOW THE CORNER PIVOTS  (bolt = tilt · ball cone = swing)", ha="left")
    s.text(158, 215, "plan sections on the tilt bolt · rod end McMaster 6960T25 (+ boot 2435N203)", fs=6)
    k = 1 / 1.25
    v, c, _, _ = plan_of(s, "BL", 172, 96, 76, 112, k)
    y0, w = c.ty + D.T, t.FP_CLEVIS_W
    v.dh(c.jx - w / 2 + t.FP_CLEVIS_T, c.jx + w / 2 - t.FP_CLEVIS_T, 90, f"{fmt_mm(w - 2 * t.FP_CLEVIS_T)} inside (ref)", ref=y0 + 8, above=False)
    v.dh(c.jx - w / 2, c.jx + w / 2, 82, f"{fmt_stock(w)} tube", ref=y0, above=False)
    v.dv(166, c.jy, c.jy + t.FP_ROD_END_CTR_LEN, f"{fmt_mm(t.FP_ROD_END_CTR_LEN)} ball → shank end", ref=(c.jx - 30, c.jx))
    v.lead(c.jx + 5, c.hy1 + 10, 254, 204, "shank ½-20 through a Ø13 hole;\na jam nut each side")
    v.lead(c.jx + 20, c.hy0 + 4, 254, 188, "hanger (X carriage)")
    v.lead(c.jx + w / 2 + 6, c.jy + 1, 254, 176, "BOLT = TILT axis\n(turns freely)", color=GREEN)
    v.lead(c.jx + w / 2 - 2, y0 + 12, 264, 156, "clevis U: 36mm ring of\n2×2×0.180in 304 tube, one wall\ncut off (89825K87) — Sheet F12;\non the corner gusset → turns\nWITH the frame")
    v.lead(c.jx + t.FP_CLEVIS_SCREW_X, c.ty - 3, 254, 114, "2× M6×25 flat-head from the\nimage side (flush) + nyloc", color=GOLD)
    a = t.MAX_SWING_DEG
    plan_of(s, "BL", 300, 92, 46, 50, 1 / 2.4, swing=a)
    s.text(323, 150, f"SWING {a:g}°: ball tips in its\nhousing (cone ±{t.FP_ROD_END_SWIVEL / 2:g}°)", fs=6.2, color=PURPLE, ha="center")
    s.text(510, 178, "COMBINED LIMIT\n(rails alone)", bold=True, fs=6.4)
    s.text(510, 165, "tilt   max swing", bold=True, fs=6)
    for n in range(5):
        s.text(510, 160 - 5 * n, f"{10 * n:3d}°   {math.floor(2 * max_swing_at(10 * n)) / 2:g}°", fs=6)
    s.text(510, 135, f"ball cone never binds\n(swing ≤ {a:g}° of ±{t.FP_ROD_END_SWIVEL / 2:g}°)\nLess with the right side\ntoward the pinhole: report §5", fs=6)


def inside(s, tag, x, y, w, h, z0):
    """One corner from inside the container, looking at the back wall; the film removed so the back shows."""
    c, P, J = corner(tag, rails=True)
    s.show(P, J)
    k = 1 / 3
    v = s.view(x, y, w, h, k, c.wo - 20, z0, look="far")
    v.see(["frame-fr-", *group(tag, "sk", "zc", "xc", "fr")], ["frame-fr-acm", "frame-fr-muslin", "frame-fr-strip", "frame-fr-magnet"])
    v.cut(c.py, [f"{tag}-rl-"])
    return v, c


def e6():
    c, P, J = corner("TL", rails=True)
    s = Sheet("E6", "Corner connection — rod end on a clevis U on the corner plate, X + Z ways outside the frame sweep", "A1 · A2 1:3, B 1:1.7 (mm)", P, J)
    for tag, x, title in (("TL", 12, "A1 — TOP-LEFT"), ("BL", 196, "A2 — BOTTOM-LEFT")):
        top = tag == "TL"
        s.title(x, 402, f"{title} corner from INSIDE, looking at the back wall\n(X × Z, to scale; right-hand corners mirror)", ha="left")
        c = D.Corner(tag, D.PARK)
        y, h = 180, 200
        z0 = t.C_HGT + 6 - h * 3 if top else t.WALKWAY_H - t.WALKWAY_GRATE_T
        v, c = inside(s, tag, x, y, 170, h, z0)
        zz = lambda q: v.y + (q - v.z0) * v.k
        xx = lambda q: v.x + (q - v.x0) * v.k
        fz = t.FP_FRAME_Z1 if top else t.FP_FRAME_Z0
        if top:
            v.line([v.x0, v.x0 + 510], [t.C_HGT] * 2, lw=1.8)
            v.text(c.fcx + 300, t.C_HGT + 14, f"CEILING  Z{t.C_HGT}", fs=6)
        else:
            v.rect(v.x0, t.WALKWAY_H - t.WALKWAY_GRATE_T, 510, t.WALKWAY_GRATE_T, fc="#6A6A6A", ec="#1A1A1A")
            v.text(c.fcx + 250, t.WALKWAY_H - t.WALKWAY_GRATE_T - 12, f"WALKWAY GRATING  (top Z{t.WALKWAY_H})", fs=6)
        v.dh(c.pout, t.FP_FRAME_X_L, zz(fz + c.sz * 438), f"{t.FP_FRAME_SIDE_CLR}mm", ref=fz)
        v.dh(t.FP_FRAME_X_L, c.jx, zz(fz + c.sz * 62), f"{abs(c.jx - c.fcx):.0f}mm", ref=fz)
        zw = c.pz[0] if top else c.pz[1]
        v.dv(xx(c.fcx + 330), min(fz, zw), max(fz, zw), f"{abs(fz - zw):g}mm")
        v.dv(x + 176, *c.pz, fmt_stock(t.XSLIDE_BAR_W), ref=c.pend, right=True)
        if not top:
            v.dv(x + 188, t.WALKWAY_H, fz, f"{fz - t.WALKWAY_H}mm", ref=c.fcx + 370, right=True)
        rows = [(f"purple X (swing) way {t.XSLIDE_X_BAR_LEN}mm — outside the film edge", PURPLE, (c.fcx + (260 if top else 300), sum(c.pz) / 2)),
                (f"CORNER BRACKET — 304 ¼in L-plate (F7), J5 4× M6;\nthe clevis U sits {abs(c.jx - c.fcx):.0f}mm in from the corner", "#1A1A1A", (c.fcx + 120, fz + c.sz * 90)),
                ("X carriage + 304 hanger → rod end (Section B)", "#1A1A1A", (c.jx + 12, sum(c.pz) / 2)),
                ("Z carriage —\nrides the green way", RED, (c.zin - 5, sum(c.zcz) / 2 + c.sz * 12)),
                ("carriage plate (on the skate)", RED, (c.pout - 2, fz + c.sz * 55)),
                (f"green Z (tilt) way {t.XSLIDE_Z_BAR_LEN}mm — edge-on, outboard of the frame", GREEN, (c.go, fz + c.sz * 330)),
                ("film frame (2x2 6061) + ACM — turns with the plane", "#1A1A1A", (c.fcx + 25, fz + c.sz * 432))]
        if top:
            v.lead(c.pout - 2, fz + c.sz * 55, xx(c.pout) - 5, zz(fz + c.sz * 55), "carriage plate\n(on the skate)", color=RED, ha="right")
        for i, (txt, col, (px, pz)) in enumerate(rows):
            if top and txt.startswith("carriage plate"):
                continue
            v.lead(px, pz, xx(c.fcx + 150), zz(fz + c.sz * (180 + 42 * i)), txt, color=col, relpos=(0, 0.5), bbox=dict(fc="none", ec="none", pad=1))
    rod(s)
    s.notes(*N.e6())
    return s


def rod(s):
    c, P, J = corner("TL")
    s.show(P, J)
    k = 1 / 1.7
    s.title(392, 402, "B — SECTION through the TOP-LEFT rod end, 26mm inside\nthe frame corner (Yd × Z, to scale)", ha="left")
    s.text(392, 392, "Z way + carriage ghosted — they sit outboard of this cut", fs=6)
    y0, z0 = c.ty - 45, t.C_HGT - 308
    v = s.view(394, 200, 104, 184, k, y0, z0, look="left")
    v.cut(c.jx, group("TL", "xc", "zc", "fr", "sk") + ["frame-fr-top", "frame-fr-left", "frame-fr-acm"], ["TL-sk-load", "TL-sk-keep", "TL-sk-guide", "TL-sk-bracket"], beyond=70)
    xx = lambda q: v.x + (q - v.x0) * k
    zz = lambda q: v.y + (q - v.z0) * k
    v.line([y0, y0 + 104 / k], [t.C_HGT] * 2, lw=1.8)
    v.text(y0 + 150, t.C_HGT + 5, f"CEILING Z{t.C_HGT}", fs=6)
    v.ax.annotate("", xy=(y0 + 2, t.C_HGT - 12), xytext=(y0 + 30, t.C_HGT - 12), arrowprops=dict(arrowstyle="-|>", color="#404040", lw=1.2))
    v.text(y0 + 34, t.C_HGT - 12, "TO PINHOLE", fs=6, ha="left")
    end, fz = c.jy + t.FP_ROD_END_CTR_LEN, t.FP_FRAME_Z1
    v.dh(c.jy, end, zz(c.jz - 62), f"{fmt_mm(t.FP_ROD_END_CTR_LEN)} ball → shank end", ref=c.jz)
    v.dh(c.ty, end, zz(c.jz - 82), f"{end - c.ty:.0f}mm behind the frame", ref=(c.jz - 70, c.jz), shift=14)
    x = xx(end) + 5
    v.dv(x, fz, c.pz[0], f"{c.pz[0] - fz:g}mm", ref=(c.ty + 20, c.xy1))
    v.dv(x, c.jz, fz, f"{abs(c.jx - c.fcx):.0f}mm", ref=(end, c.ty + 20))
    a = dict(relpos=(0, 0.5), fs=6.2)
    v.lead(c.py0 + 3, c.pz[1] - 6, 506, 372, "purple X way (end-on) in the\nX carriage", color=PURPLE, **a)
    v.lead(c.hy0 + 1, sum(c.pz) / 2 + 6, 506, 352, "hanger sits in a NOTCH across\nthe X carriage's back (the cheeks\nstop it twisting); 2× M5 flat-head,\ncountersunk flush, into the notch\nfloor", color=GOLD, **a)
    v.lead(c.hy1 - 2, fz + 45, 506, 326, "304 hanger plate — rod end →\nX carriage", **a)
    v.lead(end - 8, c.jz - 2, 506, 284, "½-20 shank through a Ø13 hole\nin the hanger; a jam nut each\nside (Loctite 243)", **a)
    v.lead(c.jy + 6, c.jz - 16, 506, 264, f"ROD END 6960T25 (+ boot) — the\n½in bolt (along X, into the page)\nis the TILT axis; the ball tips\n±{t.FP_ROD_END_SWIVEL / 2:g}° for swing", **a)
    v.lead(c.ty + D.T + 5, c.jz - 14, 506, 242, "CLEVIS U (2×2 304 tube ring, F12)\non the bracket; 2× M6×25 flat-head\nfrom the image side + nyloc", color=GOLD, **a)
    v.lead(c.ty + 3, c.jz - 120, 395, 78, "CORNER BRACKET — 304 ¼in L-plate\nflat on the frame back (Sheet F7)", fs=6.2)
    v.lead(c.ty - 1, D.j5(c)[3][1], 433, 89, "J5: M6 countersunk, bracket → frame\nin-plane leg (4× — 2 per frame\nmember); tip in a blind relief in\nthe ACM (Sheet F8 D)", color=GOLD, **a)
    return v
