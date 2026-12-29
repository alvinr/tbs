# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets_d.py — Sheets F5–F12: carriages, hanger, gusset, frame, saddle, lift-out hardware, BR corner plate, clevis."""
import film_def as D
import film_notes as N
import kernel as K
import tbs_constants as t
from film_base import HID, Sheet, about, corner
from tbs_drawing import C_CL, fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock


def ring(v, x, z, d, **k):
    v.circle(x, z, d / 2, zorder=8, **HID | k)


def hidden_box(v, x0, x1, z0, z1):
    v.line([x0, x1, x1, x0, x0], [z0, z0, z1, z1, z0], zorder=8, **HID)


def tap(v, x, z, d, drill, deep, dirx=0, dirz=0):
    """Tapped hole in side view, hidden: thread `deep` long, the drill 2mm deeper with its point."""
    for r, n in ((d / 2, deep), (drill / 2, deep + 2)):
        for q in (-r, r):
            v.line([x + q * abs(dirz), x + q * abs(dirz) + dirx * n], [z + q * abs(dirx), z + q * abs(dirx) + dirz * n], zorder=8, **HID)
    n, r, p = deep + 2, drill / 2, drill / 2 * 0.6
    v.line([x + r * abs(dirz) + dirx * n, x + dirx * (n + p), x - r * abs(dirz) + dirx * n], [z + r * abs(dirx) + dirz * n, z + dirz * (n + p), z - r * abs(dirx) + dirz * n], zorder=8, **HID)


def f5():
    c, P, J = corner("TL")
    s = Sheet("F5", "X (swing) + Z (tilt) carriages — notched X block, C-slot Z block, slots, M5 + J2 weld", "TO SCALE — mm (all views 1.5:1)", P, J, pack=True)
    k, X, xl, xr = 1.5, "TL-xc-carriage", c.xl, c.xl + t.XSLIDE_CARR_LEN
    y0, y1, z0, z1, hw, bx = c.xy0, c.xy1, *c.xcz, t.FP_HANGER_W / 2, t.FP_HANGER_BOLT_X
    sy0, sy1 = c.py0 - t.XSLIDE_UHMW_T, c.py0 - t.XSLIDE_UHMW_T + t.XSLIDE_X_SLOT_W
    sz0, sz1 = c.pz[1] - t.XSLIDE_X_SLOT_H, c.pz[1]
    a = about(s, 70, 262, 120, 110, k, c.jx, (y0 + y1) / 2, look="top")
    s.title(130, 397, "A — X CARRIAGE, PLAN (notch at the back)")
    a.see([X], fasteners=False, mono=True)
    for y in (sy0, sy1):
        a.line([xl, xr], [y, y], zorder=8, **HID)
    a.cl(c.jx, y0 - 6, c.jx, y1 + 6)
    for q in (-1, 1):
        ring(a, c.jx + q * t.FP_GIB_SCREW_X, (c.py0 + t.XSLIDE_BAR_T / 2), 6)
        tap(a, c.jx + q * bx, c.hy0, 5, 4.2, 10, dirz=-1)
    for q in (-2.5, 2.5):
        a.line([c.jx + q] * 2, [y0, sy0], zorder=8, **HID)
    a.dh(xl, xr, 384, fmt_mm(xr - xl), ref=y1)
    a.dh(c.jx - hw, c.jx + hw, 376, f"NOTCH {fmt_mm(t.FP_HANGER_W)}", ref=y1)
    a.dh(c.jx - bx, c.jx + bx, 272, f"{fmt_mm(2 * bx)} (±{fmt_mm(bx)} on CL)", ref=c.hy0, above=False)
    a.dh(c.jx - t.FP_GIB_SCREW_X, c.jx + t.FP_GIB_SCREW_X, 256, fmt_mm(2 * t.FP_GIB_SCREW_X), ref=c.py0, above=False)
    a.dh(c.jx, xr, 264, fmt_mm(xr - c.jx), ref=y0, above=False)
    a.dv(58, y0, y1, fmt_mm(y1 - y0), ref=xl)
    a.dv(74, y0, sy0, fmt_mm(sy0 - y0), ref=xl)
    a.dv(74, sy0, sy1, f"SLOT {fmt_mm(sy1 - sy0)}*", ref=xl)
    a.dv(186, c.hy0, y1, fmt_mm(y1 - c.hy0), ref=xr, right=True)
    a.dv(186, y0, c.hy0, fmt_mm(c.hy0 - y0), ref=xr, right=True)
    a.lead(c.jx + 2.5, y0 + 2.5, 200, 262, "M6 tapped THRU the front wall, on CL\n(X lock — Views A + B)")
    a.lead(c.jx + bx + 2, c.hy0 - 6, 212, 356, "2× M5 × 10mm deep (Ø4.2 drill × 12mm)\nin the notch floor, hidden — hanger screws")
    a.lead(xr - 3, sy1, 212, 318, "through-slot for the X bar (dashed):\n* mill to the bar and its 2 measured pads (note 2);\ngib on the film-side edge (F4).\nDashed circles: M6 gib-screw taps in the film-side wall")
    b = about(s, 360, 262, 120, 110, k, (y0 + y1) / 2, (z0 + z1) / 2, look="left")
    s.title(420, 397, "B — X CARRIAGE, END VIEW (along the X bar)")
    b.see([X], fasteners=False, mono=True)
    b.line([c.hy0] * 2, [z0, z1], zorder=8, **HID)
    mid = (z0 + z1) / 2
    tap(b, c.hy0, mid, 5, 4.2, 10, dirx=-1)
    gy, (_, _, xz) = c.py0 + t.XSLIDE_BAR_T / 2, (0, 0, z0 + t.FP_XLOCK_FROM_FILM)
    for q in (-2.5, 2.5):
        b.line([gy + q] * 2, [z0, sz0], zorder=8, **HID)
        b.line([y0, sy0], [xz + q] * 2, zorder=8, **HID)
    b.dh(y0, y1, 384, fmt_mm(y1 - y0), ref=z1)
    b.dh(c.hy0, y1, 376, fmt_mm(y1 - c.hy0), ref=z1)
    b.dh(y0, sy0, 257, fmt_mm(sy0 - y0), ref=z0, above=False)
    b.dh(sy0, sy1, 257, f"{fmt_mm(sy1 - sy0)}*", ref=z0, above=False)
    b.dv(352, z0, z1, fmt_mm(z1 - z0), ref=y0)
    b.dv(364, z0, sz0, fmt_mm(sz0 - z0), ref=sy0)
    b.dv(364, sz0, sz1, f"SLOT {fmt_mm(t.XSLIDE_X_SLOT_H)}", ref=sy0)
    b.dv(364, sz1, z1, fmt_mm(z1 - sz1), ref=sy0)
    b.dv(474, z0, mid, f"{fmt_mm(mid - z0)} (M5 row)", ref=y1, right=True)
    b.dh(y0, gy, 266, f"{fmt_mm(gy - y0)} (gib)", ref=z0, above=False)
    b.dv(490, z0, xz, f"{fmt_mm(xz - z0)} (X lock)", ref=y0, right=True)
    b.lead(gy + 2.5, z0 + 1.6, 474, 272, "2× M6 THRU,\ngib screws")
    b.lead(y0 + 2, xz + 2.5, 340, 350, "M6 tapped THRU\n(5mm wall)", ha="right")
    b.lead(c.hy0 - 8, mid + 2.1, 474, 342, "M5 × 10mm thread, Ø4.2mm drill\n× 12mm (118° tip)")
    b.lead(c.hy0, z1 - 8, 474, 362, "notch (dashed) runs\nthe full height")
    # Z carriage
    Z, back = "TL-zc-carriage", c.go - c.cin * (t.FP_ZKEEP_CLR + t.FP_ZKEEP_LIP_T)
    y0, y1, floor, heel = c.zy0, c.zy0 + t.XSLIDE_Z_CARR_D, c.go + c.cin * t.XSLIDE_Z_SLOT_W, back + c.cin * t.FP_ZKEEP_LIP_T
    p = about(s, 90, 118, 130, 112, k, (back + c.zin) / 2 + 10, (y0 + y1) / 2, look="top")
    s.title(155, 243, "C — Z CARRIAGE, PLAN + J2 WELD")
    p.see([Z, "TL-zc-J2"], fasteners=False, mono=True)
    pb = c.py0 + t.XSLIDE_BAR_T
    p.line([c.zin + 40, c.zin, c.zin, c.zin + 40], [c.py0, c.py0, pb, pb], zorder=8, **HID)
    ly = y0 + t.FP_ZLOCK_Y
    for q in (-2.5, 2.5):
        p.line([floor, c.zin], [ly + q] * 2, zorder=8, **HID)
    top = 232
    p.dh(back, c.zin, top, fmt_mm(c.zin - back), ref=y1)
    p.dh(c.go, c.zin, top - 8, fmt_mm(c.zin - c.go), ref=y1)
    p.dh(c.go, floor, 122, f"SLOT {fmt_mm(floor - c.go)}", ref=(y0 + 6, y0 + 6), above=False)
    p.dv(108, y0, y1, fmt_mm(y1 - y0), ref=back)
    p.dv(118, c.gy0 + 38.1 - t.FP_ZKEEP_LIP_W, c.gy0 + 38.1, fmt_mm(t.FP_ZKEEP_LIP_W), ref=back)
    p.dv(200, y0, ly, fmt_mm(ly - y0), ref=c.zin, right=True)
    p.dv(208, y0, c.py0, fmt_mm(c.py0 - y0), ref=c.zin + 30, right=True)
    p.dv(200, c.py0, pb, f"{fmt_in(t.XSLIDE_BAR_T)}", ref=c.zin, right=True)
    p.lead(back, y1 - 7, 98, 226, f"LIP {fmt_mm(t.FP_ZKEEP_LIP_T)}", ha="right")
    p.lead(heel + 0.2, y0 + 7.5, 98, 134, f"{fmt_mm(t.FP_ZKEEP_CLR)} clear", ha="right")
    p.lead(c.zin - 3, ly - 2.5, 218, 122, "M6 tapped THRU the inboard wall\n(Z lock, View D)")
    p.lead(floor, (y0 + y1) / 2, 98, 182, "C toward the J1 spacer:\nZ bar edge-on\n+ UHMW pad; lips hook\nbehind its edges", ha="right")
    p.lead(c.zin + 3, pb + 3, 218, 222, "J2: X bar end butts the inboard\nface, 6mm fillet weld ALL ROUND\n(dashed bar, F4)")
    z0, z1 = c.zcz
    d = about(s, 340, 118, 130, 112, k, (y0 + y1) / 2, (z0 + z1) / 2, look="right")
    s.title(405, 244, "D — Z CARRIAGE, INBOARD FACE (lever end up)")
    d.see([Z], fasteners=False, mono=True)
    for y in (c.gy0, c.gy0 + t.XSLIDE_BAR_W):
        d.line([y, y], [z0, z1], zorder=8, **HID)
    lz = z1 - D.ZLOCK_END
    d.thread_end(ly, lz, 6)
    d.poly([(c.py0, c.pz[0]), (pb, c.pz[0]), (pb, c.pz[1]), (c.py0, c.pz[1])], fc="none", lw=2, zorder=9)
    d.dh(y1, y0, 122, fmt_mm(y1 - y0), ref=z0, above=False)
    d.dh(ly, y0, top - 2, fmt_mm(ly - y0), ref=lz)
    d.dv(352, z0, z1, fmt_mm(z1 - z0), ref=y1)
    d.dv(458, lz, z1, fmt_mm(z1 - lz), ref=ly, right=True)
    d.dv(458, z0, lz, fmt_mm(lz - z0), ref=ly, right=True)
    d.dv(366, *c.pz, fmt_in(t.XSLIDE_BAR_W), ref=pb)
    d.lead(ly - 2, lz - 1, 478, 226, "M6 THRU (Z lock)")
    d.lead(c.gy0, z0 + 20, 478, 150, "Z-bar slot\n(behind, dashed)")
    d.lead(c.py0, c.pz[0] + 12, 478, 178, "J2: X bar butts here,\nweld all round (heavy line)")
    s.notes(N.f5())
    return s


def f6():
    c, P, J = corner("TL")
    s = Sheet("F6", "X-carriage hanger plate — ⅜in 304, Ø13 clearance for the rod end + 2× countersunk M5", "TO SCALE — mm (1.5:1)", P, J, pack=True)
    H, k, hw, bx = "TL-xc-hanger", 1.5, t.FP_HANGER_W / 2, t.FP_HANGER_BOLT_X
    z0, z1, row = c.jz - D.HANGER_PAST, c.xcz[1], sum(c.xcz) / 2
    a = about(s, 130, 130, 110, 250, k, c.jx, (z0 + z1) / 2)
    s.title(185, 397, "A — FACE (from the rod-end side)")
    a.see([H], fasteners=False, mono=True)
    for q in (-1, 1):
        ring(a, c.jx + q * bx, row, D.HANGER_CSK)
        a.cl(c.jx + q * bx, row - 9, c.jx + q * bx, row + 9)
    a.cl(c.jx, z0 - 5, c.jx, z1 + 5)
    a.cl(c.jx - hw - 4, row, c.jx + hw + 4, row)
    a.cl(c.jx - 14, c.jz, c.jx + 14, c.jz)
    a.dh(c.jx - hw, c.jx + hw, 384, fmt_mm(2 * hw), ref=z1)
    a.dh(c.jx - bx, c.jx + bx, 374, f"{fmt_mm(2 * bx)} (±{fmt_mm(bx)} on CL)", ref=row)
    a.dh(c.jx - hw, c.jx - bx, 128, fmt_mm(hw - bx), ref=(z0, row), above=False)
    a.dh(c.jx + bx, c.jx + hw, 128, fmt_mm(hw - bx), ref=(row, z0), above=False)
    a.dv(112, z0, z1, fmt_mm(z1 - z0), ref=c.jx - hw)
    a.dv(130, z0, c.jz, fmt_mm(c.jz - z0), ref=(c.jx - hw, c.jx))
    a.dv(121, z0, row, fmt_mm(row - z0), ref=(c.jx - hw, c.jx - bx))
    a.dv(121, row, z1, fmt_mm(z1 - row), ref=(c.jx - bx, c.jx - hw))
    a.lead(c.jx + 4.6, c.jz + 4.6, 236, 190, "Ø13 THRU on CL — clearance for the rod-end shank\n(a ½-20 jam nut each side, Loctite 243)")
    a.lead(c.jx + bx + 5.2, row, 236, 322, f"2× Ø5.5 thru, 90° countersink Ø{D.HANGER_CSK}\n(back face, dashed) — M5 flat-head into the X carriage")
    b = about(s, 380, 130, 70, 250, k, (c.hy0 + c.hy1) / 2, (z0 + z1) / 2, look="left")
    s.title(415, 397, "B — EDGE (section on a screw)")
    b.cut(c.jx + bx, [H], fasteners=False)
    r = D.HANGER_BORE / 2
    for q in (-r, r):
        b.line([c.hy0, c.hy1], [c.jz + q] * 2, zorder=8, **HID)
    b.dh(c.hy0, c.hy1, 384, fmt_stock(t.FP_HANGER_T), ref=z1)
    b.dv(456, z0, z1, fmt_mm(z1 - z0), ref=c.hy1, right=True)
    b.text(c.hy0 - 5, c.jz + 34, "← rod-end side\n(front)", ha="right")
    b.lead(c.hy1, row - 4, 464, 340, "countersinks on\nthe back →")
    s.notes(N.f6())
    return s


def f7():
    c, P, J = corner("BL")
    s = Sheet("F7", "304 corner GUSSET (laser-cut ¼in flat L-plate, ×4) — fabrication detail: profile + drilling layout", "A/B 1.5:1 (mm)", P, J)
    k, G, L, leg, e = 1.5, "BL-fr-gusset", t.CORNER_PLATE_CUT, t.CORNER_PLATE_LEG, t.CORNER_PLATE_HOLE_EDGE
    x0, z0, x1, z1 = c.fcx, c.fz, c.fcx + L, c.fz + L
    a = s.view(110, 128, 235, 250, k, x0 - 5, z0 - 11)
    s.title(227, 411, "A — FLAT L-GUSSET  (laser/waterjet cut, ¼in 304 plate; datum = frame corner, dims to hole centers)")
    a.see([G], fasteners=False, mono=True)
    b1, b2 = t.CORNER_PLATE_HOLE_P0, t.CORNER_PLATE_HOLE_P0 + t.CORNER_PLATE_HOLE_SP
    u, q = t.FP_UJ_INSET, t.FP_CLEVIS_SCREW_X
    for x, z, _ in D.j5(c):
        a.cl(x - 7, z, x + 7, z)
        a.cl(x, z - 7, x, z + 7)
    a.cl(c.jx - q - 8, c.jz, c.jx + q + 8, c.jz)
    a.dh(x0, x1, 402, f"{fmt_mm(L)} overall", ref=(z1, z0 + leg))
    a.dh(x0, x0 + leg, 392, f"{fmt_mm(leg)} arm", ref=z1)
    a.dh(x0 + leg, x1, 392, f"{fmt_mm(L - leg)} cut-out", ref=(z1, z0 + leg))
    a.dv(70, z0, z1, f"{fmt_mm(L)} overall", ref=x0)
    a.dv(366, z0, z0 + leg, f"{fmt_mm(leg)} arm", ref=x1, right=True)
    a.dv(366, z0 + leg, z1, f"{fmt_mm(L - leg)} cut-out", ref=(x1, x0 + leg), right=True)
    for n, (d, ref) in enumerate(((u, c.jz), (b1, z0 + e), (b2, z0 + e))):
        a.dh(x0, x0 + d, 130 - 8 * n, fmt_mm(d), ref=(z0, ref), above=False)
    for n, (d, ref) in enumerate(((u, c.jx), (b1, x0 + e), (b2, x0 + e))):
        a.dv(106 - 12 * n, z0, z0 + d, fmt_mm(d), ref=(x0, ref))
    a.dh(x0, x0 + e, 384, fmt_mm(e), ref=(z1, z0 + b2))
    a.dv(352, z0, z0 + e, fmt_mm(e), ref=(x1, x0 + b2), right=True)
    a.dh(c.jx - q, c.jx + q, 214, f"{fmt_mm(2 * q)} (±{fmt_mm(q)})", ref=c.jz)
    a.lead(x0 + b2 + 3, z0 + e + 2, 372, 200, f"J5: 2× M6 → 6061 frame\n(per member, ×2 members) · {t.CORNER_PLATE_HOLE_SP}mm pitch\nØ6.5 THRU")
    a.lead(c.jx + q + 3, c.jz + 2, 372, 262, f"2× Ø6.6 at ±{fmt_mm(q)} —\nclevis-U base screws\n(M6×25 flat-head from the\nimage side, through the\nframe leg; F12)")
    b = s.view(480, 128, 40, 250, k, c.ty - 10, z0 - 11, look="left")
    s.title(500, 397, "B — EDGE")
    b.see([G], fasteners=False, mono=True)
    b.dh(c.ty, c.ty + t.CORNER_PLATE_T, 384, fmt_stock(t.CORNER_PLATE_T), ref=z1)
    s.notes(N.f7())
    return s


def f8():
    P, J = D.build((), rails=False, muslin=False)
    P2, J2 = D.build(("BL",), rails=False, muslin=False)
    s = Sheet("F8", f"Film-plane frame weldment ({fmt_num(t.FP_FRAME_W)}×{fmt_mm(t.FP_FRAME_H)}, 2×2×⅛in 6061 angle) — elevation, corner weld, member section + hole row, J5 relief", "A 1:12 · B 1:1.4 · C + D 2:1 (mm)", P, J)
    s.MONO, s.HATCHED = False, True
    x0, x1, z0, z1, F = t.FP_FRAME_X_L, t.FP_FRAME_X_R, t.FP_FRAME_Z0, t.FP_FRAME_Z1, ["frame-fr-bottom", "frame-fr-top", "frame-fr-left", "frame-fr-right"]
    k = 1 / 12
    a = about(s, 60, 214, 380, 180, k, (x0 + x1) / 2, (z0 + z1) / 2, "A — FRAME FRONT ELEVATION, from the pinhole side  (1:12; fixed-size rigid rectangle)", shop="frame")
    a.see(F, fasteners=False)
    for j in J:
        a.cross(j.at[0], j.at[2], 14)
    a.dh(x0, x1, 212, f"{fmt_mm(t.FP_FRAME_W)}  (frame outer)", ref=z0, above=False)
    a.dv(70, z0, z1, fmt_mm(t.FP_FRAME_H), ref=x0)
    i, xs, zs = t.FP_ACM_SCREW_IN, t.fp_acm_screw_xs(t.FP_FRAME_W), t.fp_acm_screw_xs(t.FP_FRAME_H)
    a.dh(x0, x0 + xs[0], 394, fmt_mm(xs[0]), ref=z1 - i)
    a.dh(x0 + xs[0], x0 + xs[1], 394, fmt_mm(xs[1] - xs[0]), ref=z1 - i)
    a.dh(x1 - i, x1, 394, f"{fmt_mm(i)} (both sides)", ref=z1 - zs[0])
    a.dv(434, z1 - zs[0], z1, fmt_mm(zs[0]), ref=x1 - i, right=True)
    a.dv(434, z1 - zs[1], z1 - zs[0], fmt_mm(zs[1] - zs[0]), ref=x1 - i, right=True)
    a.lead(x1 - 25, z0 + 25, 448, 250, "4 CORNER welds (fillet, all-round) —\nthe ONLY joints; edges are single\n16 ft lengths")
    a.lead(x1 - 25, z0 + 700, 448, 330, "2×2×⅛in 6061-T6 PLAIN angle — leg\nopens INBOARD (muslin capture channel).\nEXPENDABLE part: inspect annually,\nreplace on pitting (the ACM carries\nflatness).")
    a.lead(xs[3] + x0, z1 - i, 200, 340, f"+ = {fmt_dia(t.FP_ACM_HOLE_D)} holes for the ACM screws, {len(J)} in all (View C)")
    a.text((x0 + x1) / 2, (z0 + z1) / 2, f"Splice-free cut plan from 3× 16 ft lengths: 2 → horizontal edges\n({fmt_mm(t.FP_FRAME_W)} each) · 1 → both verticals ×2 ({fmt_mm(t.FP_FRAME_H)} each).\nNo mid-span splices — only the 4 corners join", ha="center", fs=7)
    m = t.FP_ANGLE_LEG
    s.show(P2, J2)
    b = s.view(74, 92, 116, 104, 0.7, x0 - 15, z0 - 8, shop="corner")
    s.title(206, 197, "B — WELDED CORNER (1:1.4, from the pinhole side)")
    b.see(["frame-fr-bottom", "frame-fr-left"], fasteners=False)
    b.line([x0, x0 + m], [z0, z0 + m], lw=2.4, zorder=9)
    b.lead(x0 + 30, z0 + 30, 200, 172, "MITER + fillet weld all-round\n(4 corners identical)")
    b.dv(65, z0, z0 + m, f"{fmt_stock(m)} leg", ref=x0)
    low, up = (sorted(q[::2] for q, _ in K.holes(s.by[f"frame-fr-{e}"].solid, 1) if q[0] < x0 + 200 and q[2] < z0 + 170) for e in ("bottom", "left"))
    for n, (x, z) in enumerate(low):
        b.dh(x0, x, 88 - 8 * n, fmt_mm(x - x0), ref=(z0, z), above=False)
    up.sort(key=lambda q: q[1])
    for n, (x, z) in enumerate(up):
        b.dv((74, 56, 47)[n], z0, z, fmt_mm(z - z0), ref=(x0, x))
    b.dv(186, z0, low[0][1], fmt_mm(low[0][1] - z0), ref=low[0][0], right=True)
    b.dv(194, z0, low[-1][1], f"{fmt_mm(low[-1][1] - z0)} (Ø{D.PRESS_D})", ref=low[-1][0], right=True)
    b.dh(x0, up[0][0], 200, fmt_mm(up[0][0] - x0), ref=up[0][1])
    b.dh(x0, up[-1][0], 208, f"{fmt_mm(up[-1][0] - x0)} (Ø{D.PRESS_D})", ref=up[-1][1])
    q = D.j5(D.Corner("BL"))[0]
    b.lead(q[0] + D.PRESS_D / 2, q[1], 200, 130, f"press-fit nut M6 in Ø{D.PRESS_D},\n2 per member (gusset, F7)")
    r = s.view(466, 84, 34, 64, 2, D.PARK - 7.5, q[1] - 16, "D — J5 RELIEF IN THE ACM (2:1)", look="left")
    r.cut(q[0], ["frame-fr-bottom", "frame-fr-acm-0", "BL-fr-gusset", "BL-fr-press-nut-0"], fasteners=True)
    r.lead(D.PARK - t.FP_ANGLE_T - 1, q[1] + 3.6, 506, 140, f"RELIEF HOLE Ø{t.FP_J5_RELIEF_D} × {t.FP_J5_RELIEF_DEPTH}mm\nDEEP, BLIND, from the ACM's\nback, 16 off: one at each J5\ntip ({fmt_mm(t.FP_J5_TIP)} past the leg)")
    r.lead(D.PARK - t.FP_ANGLE_T - t.DIBOND_T, q[1] - 11, 506, 96, f"image side stays whole\n({t.DIBOND_T - t.FP_J5_RELIEF_DEPTH}mm left), under the\nmagnet strip")
    r.lead(D.PARK + 5, q[1], 506, 118, "J5 M6×10: gusset +\nframe leg (Sheet F7)")
    s.show(P, J)
    g = s.view(300, 84, 150, 116, 2, D.PARK - 62, z1 - m - 4, look="left", shop="member section")
    s.title(375, 208, "C — MEMBER SECTION + M4 HOLE ROW (2:1, top member)")
    g.cut(x0 + xs[3], ["frame-fr-top"], fasteners=False)
    ty = D.PARK
    for y in (ty - t.FP_ANGLE_T, ty):                        # the hole's far wall, seen beyond the cut
        g.line([y, y], [z1 - i - t.FP_ACM_HOLE_D / 2, z1 - i + t.FP_ACM_HOLE_D / 2], lw=0.8, zorder=8)
    g.line([ty - t.FP_ANGLE_T - 4, ty + 4], [z1 - i, z1 - i], color=C_CL, lw=0.7, ls=(0, (8, 3, 2, 3)), zorder=8)
    g.dv(304, z1 - m, z1, fmt_stock(m), ref=ty - t.FP_ANGLE_T)
    g.dh(ty - m, ty, 198, fmt_stock(m), ref=z1)
    g.dv(440, z1 - i, z1, f"{fmt_mm(i)} (all {len(J)})", ref=ty, right=True)
    g.dh(ty - t.FP_ANGLE_T, ty, 88, fmt_in(t.FP_ANGLE_T), ref=z1 - m, above=False)
    g.lead(ty - t.FP_ANGLE_T, z1 - i + t.FP_ACM_HOLE_D / 2, 392, 142, f"{fmt_dia(t.FP_ACM_HOLE_D)} THRU the flat leg (M4 clearance, no tap), {len(J)} in all:\ntop member {len(xs)} at {fmt_mm(xs[1] - xs[0])}, each side {len(zs)} at {fmt_mm(zs[1] - zs[0])},\n"
           f"first + last {fmt_mm(xs[0])} from each member end (clear of\nthe corner gusset); bottom member none.\nMatch-drill the ACM {fmt_dia(t.FP_ACM_HOLE_D)}, 90° countersink\nuntil the head sits flush.", ha="right")
    g.lead(ty - t.FP_ANGLE_T, z1 - m + 12, 392, 112, "FLAT LEG — the ACM backing lies on\nits inner face (assembly: Sheet E9 View A)", ha="right")
    g.lead(ty - 40, z1 - t.FP_ANGLE_T, 330, 168, "UPSTAND — toward\nthe pinhole", ha="left")
    s.notes(["NOTES", "The frame hangs from the four corner gussets (Sheet F7); the board bolts through its flat leg from the pinhole side, nyloc nuts behind (Sheet E9), so the board and the frame stiffen each other."])
    return s


def f9():
    P, J = D.build(("TR", "TL"), muslin=False)
    c, l = D.Corner("TR"), D.Corner("TL")
    s = Sheet("F9", "Wall-seat saddle (ICP-11, ×4, A36) — weldment front + side, exterior plate, left drop-in seat variant, cut list", "A/B/C/D 1:1.3 (mm)", P, J)
    k, g, h = 1 / 1.3, "TR-rl-saddle-near-", "TL-rl-saddle-near-"
    pw, pt, st = t.FP_CORNER_SEAT_PLATE_W, t.FP_CORNER_SEAT_PLATE_T, t.FP_CORNER_SEAT_T
    x0, x1, top = c.cx - pw / 2, c.cx + pw / 2, c.zb + t.FP_JOINT_TOP_H
    bot, seat, w = c.zb - st - t.FP_CORNER_SEAT_GUSSET_H, c.zb, t.FP_SADDLE_W / 2
    hx = [c.cx + q * t.FP_SADDLE_BOLT_DX for q in (-1, 1)]
    hz = [top - t.FP_JOINT_BOLT_EDGE - q for q in (t.FP_SADDLE_BOLT_DZ, 0)]
    a = about(s, 34, 216, 130, 160, k, c.cx, (bot + top) / 2, look="near")
    s.title(99, 399, "A — WELDMENT FRONT  (from inside the container)")
    a.see([g + q for q in ("back", "seat", "upstand", "gusset", "weld")], fasteners=False)
    a.dh(x1, x0, 206, fmt_mm(pw), ref=bot, above=False)
    a.dh(x1, hx[1], 216, fmt_mm(x1 - hx[1]), ref=(bot, hz[0]), above=False)
    a.dh(hx[1], hx[0], 216, fmt_mm(hx[1] - hx[0]), ref=hz[0], above=False)
    a.dh(c.cx + w, c.cx - w, 376, f"seat/upstand {fmt_mm(2 * w)}, centered", ref=top)
    a.dv(26, bot, top, fmt_mm(top - bot), ref=x1)
    a.dv(36, bot, seat - st, fmt_mm(seat - st - bot), ref=(x1, c.cx + w))
    a.dv(164, bot, hz[0], fmt_mm(hz[0] - bot), ref=(x0, hx[0]), right=True)
    a.dv(164, *hz, fmt_mm(hz[1] - hz[0]), ref=hx[0], right=True)
    a.lead(hx[0] - 5, hz[1] + 5, 160, 382, "4× Ø13.5 (M12)")
    a.cl(c.cx, seat - st - 4, c.cx, seat + 8)
    f, proj = pt, t.FP_CORNER_SEAT_PROJ
    b = s.view(206, 216, 120, 160, k, -14, bot - 12, look="left")
    s.title(262, 399, "B — WELDMENT SIDE")
    b.see([g + q for q in ("back", "seat", "upstand", "gusset", "weld")], fasteners=False)
    for y in t.FP_BR_SEAT_SCREW_YD:
        for q in (-4, 4):
            b.line([f + pt + y + q] * 2, [seat - st, seat], zorder=8, **HID)
    b.dh(0, f, 376, fmt_in(pt), ref=top)
    b.dh(f, f + proj, 212, fmt_mm(proj), ref=(bot, seat - st), above=False)
    e0, (e1, e2) = f + pt, (f + pt + y for y in t.FP_BR_SEAT_SCREW_YD)
    b.dh(e0, e1, 340, fmt_mm(e1 - e0), ref=seat)
    b.dh(e1, e2, 340, fmt_mm(e2 - e1), ref=seat)
    b.dv(198, bot, top, fmt_mm(top - bot), ref=0)
    b.dv(208, seat, top, f"upstand {fmt_mm(top - seat)}", ref=0)
    b.dv(322, bot, seat - st, f"gusset {fmt_mm(seat - st - bot)}", ref=f + proj, right=True)
    b.dv(322, seat - st, seat, fmt_in(st), ref=f + proj, right=True)
    b.lead(f + pt, top - 12, 262, 372, "the rail END butts the upstand")
    b.lead(e2 + 4, seat - 4, 262, 356, "2× M8 tapped THRU the seat, on its\ncenterline (rail screwed down, F2)")
    b.lead(f + 34, bot + 62, 262, 232, "gusset 5/16in, on the\nseat centerline")
    zx = top - t.FP_SADDLE_EXT_H
    d = about(s, 390, 262, 125, 115, k, c.cx, (zx + top) / 2, look="near")
    s.title(452, 399, "C — EXTERIOR PLATE  (5/16in, 4× Ø13.5)")
    d.see([g + "ext"], fasteners=False)
    d.dh(x1, x0, 252, fmt_mm(pw), ref=zx, above=False)
    d.dh(x1, hx[1], 260, fmt_mm(x1 - hx[1]), ref=(zx, hz[0]), above=False)
    d.dh(hx[1], hx[0], 260, fmt_mm(hx[1] - hx[0]), ref=hz[0], above=False)
    d.dv(380, zx, top, fmt_mm(top - zx), ref=x1)
    d.dv(518, zx, hz[0], fmt_mm(hz[0] - zx), ref=(x0, hx[0]), right=True)
    d.dv(518, *hz, fmt_mm(hz[1] - hz[0]), ref=hx[0], right=True)
    # left seat: plan (Yd to the left, as the side view below it) and the side plate
    lx, z = l.cx, l.zb
    s.title(280, 199, "D — LEFT SEAT (BL/TL near): seat PLAN, and the side plate from the cargo-door side (1:1.3)")
    p = s.view(130, 88, 70, 98, k, lx - 45, -4, look="top")
    p.see([h + q for q in ("back", "seat", "upstand", "side", "dowel", "side-weld")], fasteners=False)
    end, sx = f + proj, l.wo - t.FP_LIFT_NEAR_LEG_T
    p.cl(lx, 2, lx, end + 6)
    dx, (d0, d1) = lx + t.FP_LIFT_PIN_DX, (f + y for y in t.FP_LIFT_NEAR_PIN_YD)
    p.dv(214, f, end, fmt_mm(proj), ref=lx + w, right=True)
    p.dv(202, f, d0, fmt_mm(d0 - f), ref=dx, right=True)
    p.dv(202, d0, d1, fmt_mm(d1 - d0), ref=dx, right=True)
    lo = lx - w - t.FP_SADDLE_LEDGE
    p.dv(122, f, f + pt, fmt_in(pt), ref=lo)
    p.dh(lo, lx + w, 191, fmt_mm(lx + w - lo), ref=end)
    p.dh(lo, lx, 183, fmt_mm(lx - lo), ref=end)
    p.dh(lx, dx, 183, fmt_mm(dx - lx), ref=(end, d1))
    p.dh(l.wo, lx, 82, fmt_mm(lx - l.wo), ref=(f + pt, f), above=False)
    p.dh(sx, l.wo, 82, fmt_in(l.wo - sx), ref=f + pt, above=False)
    p.lead(dx - 3, d1 + 3, 118, 140, f"2× Ø{t.FP_LIFT_PIN_D} H7 THRU\n(dowels Ø{t.FP_LIFT_PIN_D}×{t.FP_LIFT_NEAR_PIN_L}, pressed)", ha="right")
    p.lead(sx + 1, end - 18, 118, 172, "side plate on the cargo-door\nedge, inner face flush with\nthe rail web", ha="right")
    u = s.view(270, 100, 110, 72, k, end + 10, l.zb - st - 14, look="right")
    u.see([h + q for q in ("back", "seat", "upstand", "side", "side-weld")], fasteners=False)
    g0, lz = f + pt, l.zb
    ty, tz = f + t.FP_LIFT_NEAR_THUMB_YD, lz + t.FP_LIFT_THUMB_Z
    u.dh(ty, g0, 96, fmt_mm(ty - g0), ref=(tz, lz), above=False)
    u.dh(g0 + t.FP_LIFT_NEAR_LEG_L, g0, 87, fmt_mm(t.FP_LIFT_NEAR_LEG_L), ref=lz, above=False)
    u.dv(386, lz, lz + t.FP_JOINT_TOP_H, fmt_mm(t.FP_JOINT_TOP_H), ref=f, right=True)
    u.dv(374, lz, tz, fmt_mm(tz - lz), ref=(f, ty), right=True)
    u.dv(268, lz - st, lz, fmt_in(st), ref=end)
    u.lead(g0 + 30, lz + 42, 398, 178, f"SIDE PLATE — A36, ¼in, {t.FP_LIFT_NEAR_LEG_L} × {fmt_mm(t.FP_JOINT_TOP_H)},\ntop level with the upstand; at the cargo-door edge;\ninner face flush with the rail web (plan)")
    u.lead(ty - 3, tz - 2, 398, 142, "Ø6.6 = M6 thumb screw")
    half = t.FP_SIDE_WELD_GAP / 2
    u.lead(g0 + 20, lz + 2, 398, 120, f"weld {fmt_mm(t.FP_SADDLE_WELD)} fillet, outer side only: along the\nseat {fmt_mm(ty - half - g0)} + {fmt_mm(g0 + t.FP_LIFT_NEAR_LEG_L - ty - half)}, up the upstand {fmt_mm(t.FP_JOINT_TOP_H)}")
    u.lead(ty + 6, lz + 1, 398, 98, f"no weld for {fmt_mm(2 * half)} under the thumb\nscrew's knob, centered on the hole")
    s.notes(N.f9())
    return s


def f10():
    P, J = D.build(("TL",), muslin=False)
    c, g, cut = D.Corner("TL"), "TL-rl-", t.LEFT_CUT_YD
    s = Sheet("F10", "Left-rail lift-out hardware + far-left fixing — 304 L bracket (thumb screw), far flange with stub seat, exterior plate", "A/B/C 1.5:1 · D/E 1:1.3 (mm)", P, J, pack=True)
    k, (l0, l1), a = 1.5, (cut + q for q in t.FP_LIFT_L_YD), t.FP_LIFT_L_T
    x0, z0 = c.wo - a, c.zb - a
    x1, z1, L = x0 + t.FP_LIFT_L_W, z0 + t.FP_LIFT_L_UP, [g + "L"]
    # horizontal leg, from above with the cargo-door edge at the bottom: Yd runs right to left as in the assembly seen from the film
    A = s.view(66, 280, 90, 124, k, x0 - 8, l0 - 5, look="top")
    s.title(110, 408, "A — L BRACKET, horizontal leg (plan)")
    A.see(L, fasteners=False, mono=True)
    A.cl(x0 - 6, cut, x1 + 8, cut)
    A.text(x1 + 10, cut + 1.6, "CUT", fs=6.6)
    sy, sx, (ty, tx) = [cut + y for y in t.FP_BRIDGE_SCREW_YD_BOT], c.cx, (cut + t.FP_LIFT_THUMB_YD, c.cx + t.FP_LIFT_FAR_THUMB_X)
    for y in sy:
        A.thread_end(sx, y, 6)
    A.dh(x0, x1, 402, fmt_mm(x1 - x0), ref=l1)
    A.dh(c.wo, sx, 276, fmt_mm(sx - c.wo), ref=(l0, sy[0]), above=False)
    A.dh(x0, c.wo, 276, fmt_in(a), ref=l0, above=False)
    A.dv(58, l0, l1, fmt_mm(l1 - l0), ref=x0)
    A.dv(154, l0, ty, fmt_mm(ty - l0), ref=(x1, tx), right=True)
    A.dv(166, l0, sy[0], fmt_mm(sy[0] - l0), ref=(x1, sx), right=True)
    A.dv(166, *sy, fmt_mm(sy[1] - sy[0]), ref=sx, right=True)
    A.lead(tx + 3.2, ty + 1, 180, 312, f"Ø6.6 — M6 thumb screw up into the rail's tapped\nbottom flange (hole edge {fmt_mm(x1 - tx - 3.3)} off the free edge)")
    A.lead(sx + 3, sy[1], 180, 384, "2× M6×1 tapped THRU (flat-heads\ndown from the stub)")
    B = s.view(66, 176, 130, 78, k, l1 + 6, z0 - 6, look="right")
    s.title(125, 258, "B — L BRACKET, vertical leg (cargo-door side)")
    B.see(L, fasteners=False, mono=True)
    B.line([l0, l1], [z0 + a] * 2, zorder=8, **HID)
    B.dh(l1, l0, 180, fmt_mm(l1 - l0), ref=z0, above=False)
    B.dv(66, z0, z1, f"{fmt_mm(z1 - z0)} (trimmed)", ref=l1)
    B.text((l0 + l1) / 2, z0 + 26, "no holes — it locates the rail web", fs=6.2)
    C = s.view(224, 150, 90, 150, k, x0 - 8, z0 - 6, look="far")
    s.title(268, 304, "C — END")
    C.see(L, fasteners=False, mono=True)
    C.line([c.wo, c.toe, c.toe, c.wo, c.wo], [c.zb, c.zb, c.zt, c.zt, c.zb], zorder=8, **HID)
    for q in (-2.5, 2.5):
        C.line([sx + q] * 2, [z0, z0 + a], zorder=8, **HID)
    C.cl(sx, z0 - 4, sx, z0 + a + 5)
    C.text(c.cx, c.zt - 6, "rail (phantom)", fs=6.2)
    C.dh(x0, x1, 150, fmt_mm(x1 - x0), ref=z0, above=False)
    C.dh(x0, c.wo, 231, fmt_stock(a), ref=z1)
    C.dv(226, z0, z1, fmt_mm(z1 - z0), ref=x0)
    # far flange
    k, ft, et = 1 / 1.3, t.FP_RAIL_END_FLANGE_T, t.FP_CORNER_SEAT_PLATE_T
    fx0, fx1 = (c.cx + q for q in t.FP_FAR_FLANGE_X)
    top, yf = c.zb + t.FP_JOINT_TOP_H, t.C_WID - ft
    bot, st, sw = top - t.FP_FAR_FLANGE_H, t.FP_CORNER_SEAT_T, t.FP_STUB_SEAT_W
    hx, hz = [c.cx + q for q in t.FP_FAR_BOLT_X], [top - t.FP_JOINT_BOLT_EDGE - q for q in (t.FP_FAR_BOLT_DZ, 0)]
    far = [g + "far-" + q for q in ("flange", "seat", "gusset", "weld")]
    V = about(s, 362, 300, 130, 90, k, (fx0 + fx1) / 2, (bot + top) / 2)
    s.title(427, 408, "D — FAR FLANGE / EXTERIOR PLATE (from inside the container)")
    V.see(far, fasteners=False)
    V.dh(fx0, fx1, 280, fmt_mm(fx1 - fx0), ref=bot, above=False)
    V.dh(fx0, c.cx, 296, fmt_mm(c.cx - fx0), ref=bot, above=False)
    V.dh(fx0, hx[0], 288, fmt_mm(hx[0] - fx0), ref=(bot, hz[0]), above=False)
    V.dh(*hx, 288, fmt_mm(hx[1] - hx[0]), ref=hz[0], above=False)
    V.dh(c.cx - sw / 2, c.cx + sw / 2, 392, fmt_mm(sw), ref=c.zb)
    V.dv(354, bot, top, fmt_mm(top - bot), ref=fx0)
    V.dv(366, bot, hz[0], fmt_mm(hz[0] - bot), ref=(fx0, hx[0]))
    V.dv(366, *hz, fmt_mm(hz[1] - hz[0]), ref=hx[0])
    V.dv(486, c.zb, top, fmt_mm(top - c.zb), ref=(c.cx + sw / 2, fx1), right=True)
    V.lead(hx[1] + 5, hz[1] + 5, 494, 392, "4× Ø13.5 (flange) ·\ntapped M12 THRU\n(exterior plate)")
    V.lead(c.cx + sw / 2 - 2, c.zb - 5, 494, 322, "seat")
    s.text(427, 272, "FAR FLANGE ⅜in with seat + gusset · EXTERIOR PLATE ½in: same outline + hole centers, tapped M12, no seat", ha="center", fs=6.4)
    W = s.view(372, 150, 100, 116, k, yf - 100, bot - 8, look="left")
    s.title(425, 262, "E — FAR FLANGE, side")
    W.see(far, fasteners=False)
    ye, zs = yf - t.FP_STUB_SEAT_L, c.zb - st
    cz = c.zb + t.FP_JOINT_TOP_H
    W.line([ye - 16, yf - t.FP_RAIL_COPE_YD + ft, yf - t.FP_RAIL_COPE_YD + ft, yf], [c.zt, c.zt, cz, cz], zorder=8, **HID)
    for y in t.FP_BR_SEAT_SCREW_YD:
        for q in (-4, 4):
            W.line([yf - y + q] * 2, [zs, c.zb], zorder=8, **HID)
    s1, s2 = (yf - y for y in t.FP_BR_SEAT_SCREW_YD)
    W.dh(yf, yf + ft, 236, fmt_in(ft), ref=top)
    W.dh(s1, yf, 212, fmt_mm(yf - s1), ref=c.zb)
    W.dh(s2, s1, 212, fmt_mm(s1 - s2), ref=c.zb)
    W.dh(ye, yf, 152, fmt_mm(yf - ye), ref=(zs, bot), above=False)
    W.dv(376, zs, c.zb, fmt_in(st), ref=ye)
    W.dv(474, bot, zs, fmt_mm(zs - bot), ref=yf, right=True)
    W.lead(ye - 6, c.zt, 366, 238, f"stub (phantom);\nTL coped {fmt_mm(t.FP_RAIL_COPE_D)} × {fmt_mm(t.FP_RAIL_COPE_YD - ft)}", ha="right")
    W.lead(s2 - 4, zs + 3, 366, 172, f"2× M8 tapped THRU the seat\ngusset 5/16in", ha="right")
    s.notes(N.f10())
    return s


def f11():
    P, J = D.build(("BR",), muslin=False)
    c = D.Corner("BR")
    s = Sheet("F11", "BR combined corner plate — film rail + walkway right beam: plate, shelf, upstand, rail seat, exterior plate", "TO SCALE — mm (1:1.4)", P, J, pack=True)
    k, g, pt, dep = 1 / 1.4, "BR-rl-plate-far-", t.WALKWAY_WIDE_BRACKET_T, D.BR_SEAT_D
    x1 = t.RAIL_X_R + t.FP_CORNER_SEAT_PLATE_W / 2
    x0, z0, z1 = x1 - t.FP_BR_PLATE_W, t.RWK_ARM_TOP - t.FP_BR_PLATE_ARM_DROP, c.zt + 5
    hx, hz = (x0 + 20, x1 - 20), (t.RWK_ARM_TOP - t.FP_BR_PLATE_BOLT_DROP, c.zt - 15)
    up, sz, s0, s1, rs = t.RWK_X_R, t.RWK_ARM_BOT - t.FP_BR_BEAM_SEAT_T, c.cx - t.FP_BR_SEAT_DX[0], c.cx + t.FP_BR_SEAT_DX[1], c.zb - t.FP_BR_RAIL_SEAT_T
    y0 = 150
    a = about(s, 56, y0, 150, 206, k, (x0 + x1) / 2, (z0 + z1) / 2)
    s.title(131, 392, "A — FRONT  (inboard face, far-wall plate)")
    a.see([g + q for q in ("plate", "cleat", "seat", "weld")], fasteners=False)
    hidden_box(a, up - t.RWK_BEARER_W, up, t.RWK_ARM_BOT, t.RWK_ARM_TOP)
    a.dh(x0, x1, 138, fmt_mm(x1 - x0), ref=z0, above=False)
    a.dh(x0, hx[0], 147, fmt_mm(hx[0] - x0), ref=(z0, hz[0]), above=False)
    a.dh(*hx, 147, fmt_mm(hx[1] - hx[0]), ref=hz[0], above=False)
    a.dh(x0, up + t.RWK_UPSTAND_T, 370, fmt_mm(up + t.RWK_UPSTAND_T - x0), ref=(z1, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H))
    a.dh(x0, s0, 380, fmt_mm(s0 - x0), ref=(z1, c.zb))
    a.dv(44, z0, z1, fmt_mm(z1 - z0), ref=x0)
    a.dv(54, z0, t.RWK_ARM_TOP, f"{fmt_mm(t.RWK_ARM_TOP - z0)} (arm top)", ref=x0)
    a.lead(x0 + 12, t.RWK_ARM_TOP, 100, 246, f"walkway beam {fmt_stock(t.RWK_ARM_TOP - t.RWK_ARM_BOT)} deep,\ndashed", ha="left", bbox=dict(fc="white", ec="none", pad=1))
    a.dv(222, z0, hz[0], fmt_mm(hz[0] - z0), ref=(x1, hx[1]), right=True)
    a.dv(222, *hz, fmt_mm(hz[1] - hz[0]), ref=hx[1], right=True)
    a.dv(210, z0, rs, fmt_mm(rs - z0), ref=(x1, s1), right=True)
    a.dh(s0, s1, 380, fmt_mm(s1 - s0), ref=(c.zb, c.zb))
    wg = [hx[0] + q * t.FP_BR_SEAT_WELD_GAP / 2 for q in (-1, 1)]
    a.lead(hx[0], sz - 1, 110, 170, f"no weld for {fmt_mm(t.FP_BR_SEAT_WELD_GAP)} at the washer,\nfrom {fmt_mm(wg[0] - x0)} in from the plate's edge", ha="left")
    a.dv(120, t.RWK_ARM_BOT, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H, fmt_mm(t.FP_BR_CLEAT_UP_H), ref=up + t.RWK_UPSTAND_T, right=True)
    a.lead(up + t.RWK_UPSTAND_T, sz + 7, 134, 192, "walkway beam SEAT + UPSTAND —\none L cleat (½in seat, 5/16in × 25mm\nupstand, 55mm deep); the beam\n(dashed) sits on the seat, locked by\none M6 screw through the upstand")
    a.lead(s1 - 4, rs + 4, 232, 250, "BR RAIL SEAT")
    a.lead(s0 + 40, c.zb, 232, 290, "BR rail sits on the seat, end\nbutting the plate; 2× M8 flat-head\ndown into the seat (Sheet F2)")
    a.lead(hx[1] + 5, hz[1] + 5, 232, 356, "4× Ø13.5 (M12)")
    a.dh(s0, c.cx, y0 + (rs - z0) * k - 12, f"{fmt_mm(c.cx - s0)} (M8)", ref=rs, above=False)
    b = s.view(318, y0, 78, 206, k, t.C_WID - 88, (z0 + z1) / 2 - 103 * 1.4, look="left")
    s.title(357, 392, "B — SIDE")
    b.see([g + q for q in ("plate", "cleat", "seat", "weld")], fasteners=False)
    f = t.C_WID - pt
    for y in t.FP_BR_SEAT_SCREW_YD:
        for q in (-4, 4):
            b.line([f - y + q] * 2, [rs, c.zb], zorder=8, **HID)
    q1, q2 = (f - y for y in t.FP_BR_SEAT_SCREW_YD)
    ly = t.C_WID - t.RWK_LOCK_YD_PLATE
    b.dh(f, f + pt, 378, fmt_in(pt), ref=z1)
    b.dh(f - dep, f, 350, fmt_mm(dep), ref=c.zb)
    b.dh(q1, f, 268, fmt_mm(f - q1), ref=rs, above=False)
    b.dh(q2, q1, 268, fmt_mm(q1 - q2), ref=rs, above=False)
    b.dh(f - dep, f, 146, fmt_mm(dep), ref=sz, above=False)
    b.dv(324, sz, t.RWK_ARM_BOT, fmt_stock(t.RWK_ARM_BOT - sz), ref=f - dep)
    b.dv(298, sz, t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H, fmt_mm(t.RWK_ARM_BOT + t.FP_BR_CLEAT_UP_H - sz), ref=f - dep)
    b.dh(ly, t.C_WID, 158, fmt_mm(t.C_WID - ly), ref=((t.RWK_ARM_BOT + t.RWK_ARM_TOP) / 2, z0), above=False)
    b.dv(310, t.RWK_ARM_BOT, (t.RWK_ARM_BOT + t.RWK_ARM_TOP) / 2, fmt_mm((t.RWK_ARM_TOP - t.RWK_ARM_BOT) / 2), ref=(f - dep, ly))
    b.dv(334, rs, c.zb, fmt_stock(c.zb - rs), ref=f - dep)
    b.dv(402, z0, t.RWK_ARM_TOP, f"{fmt_mm(t.RWK_ARM_TOP - z0)} (arm top)", ref=f + pt, right=True)
    b.dv(410, z0, rs, fmt_mm(rs - z0), ref=f + pt, right=True)
    b.dv(418, z0, z1, fmt_mm(z1 - z0), ref=f + pt, right=True)
    b.lead(q2, rs + 3, 316, 316, "2× M8 tapped THRU\nthe rail seat", ha="right")
    b.lead(ly, (t.RWK_ARM_BOT + t.RWK_ARM_TOP) / 2, 300, 240, f"Ø{t.RWK_LOCK_CLR_D} for the M6 lock\nscrew, Ø{t.RWK_LOCK_SPOT_D} spot-face", ha="right")
    d = about(s, 436, y0 + 60, 106, 146, 1 / 2, (x0 + x1) / 2, (z0 + z1) / 2)
    s.title(485, 392, "C — EXTERIOR PLATE (1:2)")
    d.see([g + "ext"], fasteners=False)
    d.dh(x0, x1, 200, fmt_mm(x1 - x0), ref=z0, above=False)
    d.dh(x0, hx[0], 208, fmt_mm(hx[0] - x0), ref=(z0, hz[0]), above=False)
    d.dh(*hx, 208, fmt_mm(hx[1] - hx[0]), ref=hz[0], above=False)
    d.dv(426, z0, hz[0], fmt_mm(hz[0] - z0), ref=(x0, hx[0]))
    d.dv(426, *hz, fmt_mm(hz[1] - hz[0]), ref=hx[0])
    d.dv(540, z0, z1, fmt_mm(z1 - z0), ref=x1, right=True)
    d.lead(hx[0] + 2, hz[0] - 6, 448, 178, "4× Ø13.5 (M12) — drilled with\nthe plate (View A)")
    s.notes(N.f11())
    return s


def f12():
    c, P, J = corner("BL")
    s = Sheet("F12", "Corner clevis U — 36mm ring of 2×2×0.180in 304 tube, one wall cut off, legs 48mm with an R12 end: bolt hole + base screws", "TO SCALE — mm (2:1)", P, J, pack=True)
    C, k, W, th, L, y0 = "BL-fr-clevis", 2, t.FP_CLEVIS_W, t.FP_CLEVIS_T, t.FP_CLEVIS_LEN, c.ty + D.T
    top, hb = y0 + t.FP_CLEVIS_LEG_H, c.jy
    a = s.view(60, 210, 140, 150, k, c.jx - 35, y0 - 12, "A — U PROFILE (end view)", look="top")
    a.see([C], fasteners=False, mono=True)
    for q in (-1, 1):
        r = D.CLEVIS_BORE / 2
        for d in (-r, r):
            a.line([c.jx + q * W / 2, c.jx + q * (W / 2 - th)], [hb + d] * 2, zorder=8, **HID)
        x = c.jx + q * W / 2
        a.line([x, x, x - q * th, x - q * th], [top, y0 + W, y0 + W, top], color="#8A8A8A", lw=0.6, ls=(0, (3, 2)), zorder=3)
    a.line([c.jx - W / 2, c.jx + W / 2, c.jx + W / 2, c.jx - W / 2, c.jx - W / 2], [y0 + W - th, y0 + W - th, y0 + W, y0 + W, y0 + W - th], color="#8A8A8A", lw=0.6, ls=(0, (3, 2)), zorder=3)
    a.cl(c.jx - W / 2 - 6, hb, c.jx + W / 2 + 6, hb)
    a.dh(c.jx - W / 2, c.jx + W / 2, 212, fmt_stock(W), ref=y0, above=False)
    a.dh(c.jx - W / 2 + th, c.jx + W / 2 - th, 306, f"{fmt_mm(W - 2 * th)} inside (ref)", ref=top)
    a.dv(48, y0, top, fmt_mm(top - y0), ref=c.jx - W / 2)
    a.dv(68, y0, hb, fmt_mm(hb - y0), ref=c.jx - W / 2)
    a.dv(198, y0, y0 + th, fmt_mm(th), ref=c.jx + W / 2, right=True)
    a.lead(c.jx + 10, y0 + W, 60, 350, "saw off the WELD-SEAM wall of the tube; break the cut edges")
    # the leg face: seen along X, turned so the base is down like View A
    leg = [(z, y0 + u) for u, z in t.clevis_leg_profile()]
    b = s.view(262, 210, 120, 150, k, -30, y0 - 12, "B — LEG FACE", look="top")
    b.poly(leg, fc="white", lw=1.2)
    b.rect(-L / 2, y0, L, th, fc="none", **HID | {"ec": "#555555"})
    b.circle(0, hb, D.CLEVIS_BORE / 2, lw=1, zorder=6)
    b.cl(-L / 2 - 5, hb, L / 2 + 5, hb)
    b.cl(0, y0 - 4, 0, top + 5)
    b.dh(-L / 2, L / 2, 212, fmt_mm(L), ref=y0, above=False)
    b.dv(272, y0, hb, fmt_mm(hb - y0), ref=(-L / 2, 0))
    b.dv(258, y0, top, fmt_mm(top - y0), ref=(-L / 2, 0))
    b.lead(4.6, hb + 4.6, 372, 318, f"Ø{D.CLEVIS_BORE} THRU both legs —\ndrill in ONE pass (aligned)")
    b.lead(t.FP_CLEVIS_END_R * 0.26, hb + t.FP_CLEVIS_END_R * 0.966, 372, 336, f"R{t.FP_CLEVIS_END_R} about the hole center,\nsides blended tangent")
    d = about(s, 420, 215, 125, 110, 1.8, c.jx, c.jz, "C — BASE (underside)")
    d.see([C], fasteners=False, mono=True)
    q = t.FP_CLEVIS_SCREW_X
    d.cl(c.jx - W / 2 - 4, c.jz, c.jx + W / 2 + 4, c.jz)
    d.dh(c.jx - q, c.jx + q, 316, f"{fmt_mm(2 * q)} (±{fmt_mm(q)} on CL)", ref=c.jz)
    d.dh(c.jx - W / 2, c.jx + W / 2, 226, fmt_stock(W), ref=c.jz - L / 2, above=False)
    d.dh(c.jx - W / 2, c.jx - q, 316, fmt_mm(W / 2 - q), ref=(c.jz + L / 2, c.jz))
    d.dv(424, c.jz - L / 2, c.jz + L / 2, fmt_mm(L), ref=c.jx - W / 2)
    d.dv(536, c.jz - L / 2, c.jz, fmt_mm(L / 2), ref=(c.jx + W / 2, c.jx + q), right=True)
    d.lead(c.jx + q, c.jz - 3.3, 400, 196, f"2× Ø6.6 — M6×{s.joint("BL clevis screw").cat["L"]} flat-head from the image\nside (csk in the frame leg), nyloc inside the U")
    s.notes(N.f12())
    return s
