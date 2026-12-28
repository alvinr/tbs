# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_e.py — Sheet 10: the plates to cut and drill."""
import kernel as K
import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock
from walkway_base import WELD_C, WW, Part, Sheet, about, drilled, subset

BOX = dict(bbox=dict(fc="none", ec="none", pad=1))
GHOST = "#6A6A6A"


def cross_holes(v, pts, r):
    for a, b in pts:
        v.cl(a - r - 3, b, a + r + 3, b)
        v.cl(a, b - r - 3, a, b + r + 3)


def plate_face(s, x0, y0, k, n, wide, title, labels):
    """A wall bracket's mounting plate from the room, with what welds to it and the plate on the other side of the wall behind it."""
    key, xb = f"cn{n}", D.STATIONS[n - 1]
    pw, th, h = (t.WALKWAY_BRACKET_PLATE_W_WIDE, t.WALKWAY_WIDE_BRACKET_T, t.WALKWAY_WIDE_BRACKET_H) if wide else (t.WALKWAY_BRACKET_PLATE_W, t.WALKWAY_BRACKET_T, t.WALKWAY_BRACKET_H)
    dx, lo = (t.WALKWAY_BRACKET_BOLT_DX, t.WALKWAY_BRACKET_BOLT_Z_LO_WIDE) if wide else (t.WALKWAY_BRACKET_BOLT_DX, t.WALKWAY_BRACKET_BOLT_Z_LO)
    aw, ww = (t.WALKWAY_BRACKET_ARM_W_WIDE, "WW2") if wide else (t.WALKWAY_BRACKET_ARM_W, "WW1")
    hi, rw, crest, half = t.WALKWAY_BRACKET_UPPER_BOLT_Z, t.WALKWAY_REINF_W, t.CONTAINER_CORR_CREST, t.CONTAINER_CORR_PITCH / 2
    rz0, rz1 = t.WALKWAY_REINF_Z0, t.WALKWAY_REINF_Z0 + t.WALKWAY_REINF_H
    w = 360 * k
    v = s.view(x0, y0, w, (rz1 + 6) * k, k, xb + 180, -3, look="near", shop="wide plate" if wide else "standard plate")
    X, Z = (lambda q: x0 + w / 2 + q * k), (lambda q: y0 + (q + 3) * k)               # q = mm to the right of the center line
    s.title(X(0), Z(rz1) + 24, title)
    for e in (-1, 1):
        for a in (0, rz1 - 20):                                 # where the crest's edge runs behind the exterior plate, shown at its two ends
            v.line([xb + e * (half - crest / 2)] * 2, [a, a + 20], lw=0.7, ls=(0, (4, 3)), zorder=2)
        for z in (rz0, rz1):
            v.line([xb + e * half - t.WALKWAY_WW4_STITCH_L / 2, xb + e * half + t.WALKWAY_WW4_STITCH_L / 2], [z, z], lw=3.4, zorder=12)
    v.rect(xb - rw / 2, rz0, rw, t.WALKWAY_REINF_H, fc="none", lw=1.4, ls="-.", zorder=11)
    v.see([f"{key}-plate"], fasteners=False)
    v.hidden(f"{key}-gusset", f"{key}-arm")
    pts = [(xb + a, lo) for a in (-dx, dx)] + ([(xb - dx, hi), (xb + dx, hi)] if wide else [(xb, hi)])
    cross_holes(v, pts, D.HOLE / 2)
    loop = pts[:2] + pts[:1:-1] + pts[:1]
    v.line(*zip(*loop), color="#707070", lw=0.6, ls=(0, (3, 3)), zorder=8)
    for z in (D.GZ, D.TOP):
        v.line([xb - pw / 2 - 5, xb + pw / 2 + 14], [z, z], color=GHOST, lw=0.8, ls=(0, (6, 4)), zorder=3)
    v.text(xb + pw / 2 + 5, (D.GZ + D.TOP) / 2, f"GRATE {fmt_mm(D.GT)}", fs=5.8, ha="right")
    c = dict(fs=6, **BOX)
    s.text(X(0), Z(rz1) + 13, f"MOUNTING PLATE\n{fmt_mm(th)} STEEL · {pw}×{fmt_mm(h)}", fs=6.8, bold=True, ha="center", va="center")
    v.lead(xb - half - 15, rz1, X(182), Z(rz1) + 14, f"WW4 · {WW['WW4'].split(',')[0]}\n{t.WALKWAY_WW4_STITCHES} × {fmt_mm(t.WALKWAY_WW4_STITCH_L)} per crest\n(top + bottom edge)", relpos=(0, 0.2), **c)
    v.dh(xb + half - crest / 2, xb + half + crest / 2, Z(rz1) + 4, f"{fmt_mm(crest)} OUTER CREST", fs=5.8)
    hole = f"M12 ({fmt_mm(D.HOLE)} CLR)"
    side = X(pw / 2 + 7)
    v.lead(xb - th / 2, 62, side, Z(56), f"GUSSET {fmt_mm(th)}\nWW3 · {WW['WW3']}", relpos=(0, 0.5), **c)
    v.lead(xb - aw / 2, D.GZ - 9, side, Z(D.GZ - 9), f"ARM {fmt_in(aw)[:-2]}×{fmt_in(D.AH)} TUBE\n{ww} · {WW[ww]}\ntop Z={fmt_num(D.GZ)}", relpos=(0, 0.5), **c)
    r = D.HOLE / 2
    order = [(xb + dx, lo, "left"), (xb - dx, lo, "right")] + ([(xb + dx, hi, "left"), (xb - dx, hi, "right")] if wide else [(xb, hi, "right")])
    for i, ((a, b, where), extra) in enumerate(zip(order, labels), 1):
        if where == "left":
            v.lead(a + r, b, X(-pw / 2 - 7), Z(b + 12), f"BOLT {i}\nM12\n({fmt_mm(D.HOLE)} CLR)", ha="right", relpos=(1, 0.5), **c)
        else:
            v.lead(a - r, b, side, Z(b - 8 if b == lo else b + 2), f"BOLT {i}\n{hole}{extra}", relpos=(0, 0.5), **c)
    q = x0 - 2
    for a, b in ((0, lo), (lo, hi), (hi, h)):
        v.dv(q, a, b, fmt_mm(b - a), ref=xb + pw / 2, right=False)
    v.dv(q - 9, 0, h, fmt_mm(h), ref=xb + pw / 2, right=False)
    v.dv(X(rw / 2) + 26, rz0, rz1, f"{fmt_stock(t.WALKWAY_REINF_H)} EXTERIOR PLATE", ref=xb - rw / 2, fs=6)
    v.dv(X(rw / 2) + 26, 0, rz0, fmt_mm(rz0), ref=xb - rw / 2, fs=6)
    v.dh(xb + pw / 2, xb + dx, y0 - 5, fmt_mm(pw / 2 - dx), above=False, ref=lo, fs=6)
    v.dh(xb + dx, xb - dx, y0 - 5, fmt_mm(2 * dx), above=False, ref=lo, fs=6)
    v.dh(xb + pw / 2, xb - pw / 2, y0 - 13, f"{fmt_mm(pw)} PLATE", above=False, ref=0)
    v.dh(xb + rw / 2, xb - rw / 2, y0 - 21, f"{fmt_mm(rw)} EXTERIOR REINFORCING PLATE (behind the wall)", above=False, ref=0)


def sheet10():
    P, J = D.build()
    wide_n = D.STATIONS.index(sorted(set(D.WIDE) - set(D.TRANS))[1]) + 1
    trans_n = D.STATIONS.index(D.TRANS[0]) + 1
    P, J = subset("cn7-", f"cn{wide_n}-", f"cn{trans_n}-gusset", "lc1-", "lc2-", "rc-n", "rb-in-1", P=P, J=J)
    Q, L = [], []
    D.cleat(lambda *a, **k: Q.append(Part(*a, **k)), L, "n", True, wall="wall")
    beam = next(p for p in P if p.key == "rb-in-1")
    Q += [Part("wall", "Container side wall", D.corrugated(D.CLEAT_X, True, 235, D.CLEAT_X - 60, D.CLEAT_X + 60), "steel", "", "#C9C9C9", make="context"),
          Part(beam.key, beam.name, beam.blank or beam.solid, beam.mat, "", beam.color)]
    Q, L = drilled(Q, L)
    P = [p for p in P if not p.key.startswith(("rc-n", "rb-in-1"))] + Q
    J = [j for j in J if not j.name.startswith(("Cleat", "Beam lock"))] + L
    s = Sheet(10, "Bracket + foot plates — wall-bracket plates, foot plates, top plates, gusset blanks, right-walkway wall cleat",
              "1:2.5 · ONE SCALE · PLATE FACES (−Yd) + FOOT PLATE PLAN", P, J)
    s.HATCHED = True
    k, up, low = 1 / 2.5, 300, 158
    plate_face(s, 34, up, k, 7, False, "STANDARD BRACKET PLATE — FACE (−Yd)", ("", "", "\nON GUSSET CL"))
    plate_face(s, 232, up, k, wide_n, True, "WIDENED BRACKET PLATE — FACE (−Yd)", ("", "", "", ""))
    c = dict(fs=6, **BOX)
    # the two foot plates from above, tray side right
    fl, dy = D.FOOT_L, t.LEFT_WK_CANT_FOOT_BOLT_DY
    xs = [D.FX0 + q for q in t.LEFT_WK_CANT_FOOT_BOLT_DX]
    rx = D.LX - D.LP / 2
    for n, y, name in ((1, up + 71, "STANDARD LEG"), (2, up - 8, "PUNCH-OUT LEG")):
        leg = t.LEFT_WK_CANT_LEG_YDS[n - 1]
        pw, fw = t.left_wk_leg(leg)
        h = fw * k + 2
        qty = sum(t.left_wk_leg(q) == (pw, fw) for q in t.LEFT_WK_CANT_LEG_YDS)
        v = about(s, 430, y, 78, h, k, D.FX0 + fl / 2, leg, None, "top", shop="foot plates")
        s.title(469, y + h + 9, f"FOOT PLATE, {name} (×{qty}) — PLAN")
        v.see([f"lc{n}-foot"], fasteners=False)
        v.rect(rx, leg - pw / 2, D.LP, pw, fc="none", ec="#555555", lw=0.9, ls=(0, (4, 3)), zorder=8)
        v.text(D.LX, leg, "POST", fs=6, color="#555555")
        cross_holes(v, [(a, leg + e * dy) for a in xs for e in (-1, 1)], D.HOLE / 2)
        v.rect(rx - D.RIB_L, leg - D.RIB_T / 2, D.RIB_L, D.RIB_T, fc="none", ec="#555555", lw=0.9, ls=(0, (4, 3)), zorder=8)
        v.text(rx - 27, leg, "RIB", fs=5.4, color="#555555")
        v.dh(D.FX0, D.FX0 + fl, y - 4, fmt_mm(fl), above=False, ref=leg - fw / 2)
        v.dv(508, leg - fw / 2, leg + fw / 2, fmt_mm(fw), ref=D.FX0 + fl)
        v.dv(430, leg - dy, leg + dy, fmt_mm(2 * dy), right=False, ref=xs[0])
        v.dv(422, leg - fw / 2, leg - dy, fmt_mm(fw / 2 - dy), right=False, ref=(D.FX0, xs[0]))
        v.dh(xs[0], xs[1], y + h + 3, fmt_mm(round(xs[1] - xs[0])), ref=leg + dy)
        v.dh(D.FX0, xs[0], y + h + 3, fmt_mm(round(xs[0] - D.FX0)), ref=leg + dy)
    v.lead(xs[0] - 4, leg - dy - 5, 436, up - 20, f"WF4b · {t.LEFT_WK_CANT_FOOT_BOLT_N}× M12 TO SUB-PLATE, both plates", relpos=(0.2, 1), va="top", **c)
    # the posts' top plates, beveled for WW13
    s.title(100, low + 107, f"FLOOR-LEG TOP PLATES — FLAT (cut from {N.CAP} plate)")
    for n, x, name in ((1, 34, "STANDARD LEG"), (2, 104, "PUNCH-OUT LEG")):
        leg = t.LEFT_WK_CANT_LEG_YDS[n - 1]
        a, b = K.bounds(next(p for p in P if p.key == f"lc{n}-cap").solid)
        qty = sum(t.left_wk_leg(q) == t.left_wk_leg(leg) for q in t.LEFT_WK_CANT_LEG_YDS)
        g = s.view(x, low + 84, (b[1] - a[1]) * k, (b[0] - a[0]) * k, k, b[1], a[0], look="top-turned", shop="top plates")
        g.see([f"lc{n}-cap"], fasteners=False)
        g.rect(a[1], a[0], b[1] - a[1], b[0] - a[0], fc="none", ec="#1A1A1A", lw=1.1, zorder=9)
        g.dh(a[1], b[1], low + 84 + (b[0] - a[0]) * k + 4, fmt_mm(round(b[1] - a[1], 1)), fs=6)
        g.dv(x - 4, a[0], b[0], fmt_mm(round(b[0] - a[0], 1)), right=False, fs=6)
        s.text(x + (b[1] - a[1]) * k + 4, low + 98, f"{name} · qty {qty}\nWW13 · {t.LEFT_WK_CANT_CAP_WELD} × 45° bevel\non all four top edges", fs=6)
    # gusset blanks, as they weld in: long leg on the plate, short leg on the arm
    std = 2 * len(D.STATIONS) - len(D.WIDE)
    blanks = (("STANDARD", 7, std, 2), ("WIDENED", wide_n, len(D.WIDE) - len(D.TRANS), 6), ("TRANSITION", trans_n, len(D.TRANS), 7))
    s.title(100, low + 72, "GUSSET + RIB BLANKS — FLAT (cut from plate)")
    for i, (name, n, qty, sheet) in enumerate(blanks):
        key, gx = f"cn{n}-gusset", 30 + i * 50
        a, b = K.bounds(next(p for p in P if p.key == key).solid)
        g = s.view(gx, low + 18, 26, 38, k, a[1] - 1, -2, look="left", shop="gusset blanks")
        g.see([key], fasteners=False)
        g.dv(gx - 4, a[2], b[2], fmt_mm(b[2] - a[2]), right=False, fs=6)
        g.dh(a[1], b[1], low + 18 + (b[2] + 2) * k + 4, fmt_mm(round(b[1] - a[1], 1)), fs=6)
        s.text(gx, low + 13, f"{name}\n{fmt_mm(b[0] - a[0])} plate · qty {qty}\nWW3 · {WW['WW3']}\n(both legs) — Sheet {sheet}", fs=6)
    # the floor legs' rib, as it stands: post at its right
    gx = 178
    g = s.view(gx, low + 18, 50, 38, k, rx - D.RIB_L - 1, D.FOOT_TOP - 2, look="far", shop="rib blank")
    g.see(["lc1-rib"], fasteners=False)
    g.dv(gx + 50, D.FOOT_TOP, D.FOOT_TOP + D.RIB_H, fmt_mm(D.RIB_H), ref=rx, fs=6)
    g.dv(gx - 4, D.FOOT_TOP, D.FOOT_TOP + D.RIB_TIP, fmt_mm(D.RIB_TIP), right=False, ref=rx - D.RIB_L, fs=6)
    g.dh(rx - D.RIB_L, rx, low + 18 + (D.RIB_H + 2) * k + 4, fmt_mm(D.RIB_L), fs=6)
    s.text(gx, low + 13, f"FLOOR-LEG RIB\n{fmt_mm(round(D.RIB_T, 1))} plate · qty {len(t.LEFT_WK_CANT_LEG_YDS)}\nWW12 · {WW['WW12']}\ncorner clipped {D.SNIPE} × {fmt_mm(D.SNIPE)}", fs=6)
    # wall cleat, in section
    zlo, zhi = D.CLEAT_Z
    T, shelf, bolt = D.CLEAT_T, t.RWK_ARM_BOT, t.WALKWAY_BRACKET_UPPER_BOLT_Z
    v = s.view(238, low - 4, 104, 94, k, -100, -4, look="left")
    X, Z = (lambda q: 238 + (q + 100) * k), (lambda q: low - 4 + (q + 4) * k)
    s.title(290, low + 98, "RIGHT-WALKWAY WALL CLEAT — SECTION (looking along X)")
    v.cut(D.CLEAT_X, only=["rc-n", "wall", "rb-in-1"])
    v.line([-100, 160], [0, 0], lw=0.9, ls=(0, (6, 3)), zorder=3)
    v.text(150, 7, "floor Z0", fs=6, ha="right", color=t.C_DIM)
    v.text(103, t.RWK_ARM_TOP - D.BH / 2, "INNER LONG BEAM (2×1 tube)", fs=6)
    v.lead(t.RWK_LOCK_YD_CLEAT + 4, t.RWK_ARM_TOP + 3, X(75), Z(160), f"WF7 · M6×{t.RWK_LOCK_TOP_L} zinc hex through\nthe beam ({fmt_dia(t.RWK_LOCK_CLR_D)}) into an M6\ntap in the shelf, Loctite 243", relpos=(0, 0.3), **c)
    v.lead(-D.WALL - T - 14, bolt + 6, X(-62), Z(206), f"WF3 · M12×{N.M12_BOLT_L} +\nwashers, split lock\n+ nut; crush sleeve\nas Sheet 2", ha="right", relpos=(1, 0), **c)
    st = t.RWK_SHELF_T
    v.lead(D.SHELF_D, shelf - st / 2, X(75), Z(72), f"{fmt_in(st)} SHELF\ntop Z{fmt_num(shelf)}", relpos=(0, 0.5), **c)
    v.lead(T + 2, shelf - st - 2, X(75), Z(44), f"WW8 · {WW['WW8']}\n(shelf → back-plate)", relpos=(0, 0.5), **c)
    v.dv(X(-82), zlo, zhi, fmt_mm(zhi - zlo), right=False, ref=-D.WALL - T)
    v.dv(X(-82), 0, zlo, fmt_mm(zlo), right=False)
    v.dh(0, D.SHELF_D, Z(20) - 3, fmt_mm(D.SHELF_D), above=False, ref=shelf - st)
    v.dh(0, t.RWK_LOCK_YD_CLEAT, Z(20) + 3.5, fmt_mm(t.RWK_LOCK_YD_CLEAT), above=False, ref=shelf - st - t.RWK_LOCK_TAIL)
    v.lead(33, t.RWK_ARM_TOP + t.WALKWAY_GRATE_T + 6, X(75), Z(188), "WF5 · grating clip screw (Sheet 9)", relpos=(0, 0.5), **c)
    v.dh(-D.WALL - T, -D.WALL, Z(zhi) + 4, fmt_in(T), fs=6)
    # wall cleat plate, from the room
    v = about(s, 432, Z(zlo) - 2, 60, (zhi - zlo) * k + 4, k, D.CLEAT_X, (zlo + zhi) / 2, None, "near", shop="cleat plate")
    s.title(462, low + 98, "WALL CLEAT PLATE — FACE (−Yd)")
    v.see(["rc-n-plate"], fasteners=False)
    v.hidden("rc-n-shelf")
    v.rect(D.CLEAT_X - D.BW / 2, shelf, D.BW, D.BH, fc="none", ec=GHOST, lw=1, ls=(0, (4, 3)), zorder=9)
    cross_holes(v, [(D.CLEAT_X, D.CLEAT_LO), (D.CLEAT_X, D.CLEAT_HI)], D.HOLE / 2)
    right = 462 + (D.CLEAT_X - D.CLEAT_X0 + 8) * k
    v.lead(D.CLEAT_X0, shelf - st / 2, right, Z(shelf - 12), "SHELF (hidden)", relpos=(0, 0.5), **c)
    v.lead(D.CLEAT_X - D.BW / 2, shelf + 16, right, Z(shelf + 20), "BEAM (ghost)", color=GHOST, relpos=(0, 0.5), **c)
    v.lead(D.CLEAT_X - D.HOLE / 2, bolt, right, Z(bolt + 10), f"2× {fmt_dia(D.HOLE)} CLR\n(M12, WF3)", relpos=(0, 0.5), **c)
    q, edge = 462 - (D.CLEAT_X1 - D.CLEAT_X) * k - 5, D.CLEAT_X1
    for a, b in ((zlo, D.CLEAT_LO), (D.CLEAT_LO, D.CLEAT_HI), (D.CLEAT_HI, zhi)):
        v.dv(q, a, b, fmt_mm(round(b - a, 1)), right=False, ref=edge)
    v.dv(q - 9, zlo, zhi, fmt_mm(zhi - zlo), right=False, ref=edge)
    for a, b in ((D.CLEAT_X1, D.CLEAT_X), (D.CLEAT_X, D.CLEAT_X0)):
        v.dh(a, b, Z(zlo) - 5, fmt_mm(round(a - b, 1)), above=False, ref=zlo)
    v.dh(D.CLEAT_X1, D.CLEAT_X0, Z(zlo) - 12, f"{fmt_mm(D.CLEAT_W)} PLATE", above=False, ref=zlo)
    s.notes(N.w10s(), N.w10w(), N.w10a() + N.w10b(), N.w10c() + N.w10d(), fs=5.8)
    return s
