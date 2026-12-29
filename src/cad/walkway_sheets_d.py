# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_d.py — Sheets 8 and 9: the near bump-out in plan, and the ten grate pieces for the fabricator."""
from matplotlib.patches import Rectangle

import hole_table as HT
import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from tbs_drawing import fmt_dia, fmt_mm, fmt_num
from walkway_base import RED, Part, Sheet, grate, subset

TAGS = {"A2": (0, -2.4), "C1": (-3.6, 0), "E4": (0, -2.4), "E5": (0, 3.2)}
BOX = dict(bbox=dict(fc="none", ec="none", pad=1))
WIDE_INK, STD_INK = "#B5502C", "#4A5260"
RISERS = ("sump → P-04 suction", "TAP-01 fresh-water branch", "BV-05 fresh-supply trunk")


def sheet8():
    P, J = subset("deck-near", "cn", P=(q := D.build())[0], J=q[1])
    for p in P:
        if p.name.startswith("Widened wall bracket") and not p.key.endswith("reinf"):
            p.color = "#CC6644"
    x1, x0 = 3600, D.X_END - 60
    P += [Part("wall", "Pinhole wall", D.K.join(*(D.corrugated(x, True, 200, max(x0, x - 139), min(x1, x + 139)) for x in range(D.STATIONS[0] - t.CONTAINER_CORR_PITCH, x1 + 139, t.CONTAINER_CORR_PITCH))),
                 "steel", "", "#B9BCC2", make="context")]
    s = Sheet(8, "Detail F — near-walkway bump-out (pinhole wall, plan)", "1:6.2 · PLAN VIEW (X right, Yd up from pinhole wall)", P, J)
    k, px, py = 1 / 6.2, 34, 150
    v = s.view(px, py, (x1 - x0) * k, 780 * k, k, x0, -75, look="top")
    X, Z = (lambda q: px + (q - x0) * k), (lambda q: py + (q + 75) * k)
    s.title(X(2050), Z(840), "DETAIL F — NEAR-WALKWAY BUMP-OUT (PINHOLE WALL, plan looking down)")
    G, w, ww, ear = D.GAP, t.WALKWAY_W, t.WALKWAY_NEAR_WIDE_W, t.WALKWAY_NEAR_WIDE_EAR
    wxl, wxr = D.TRANS
    lift, slit = t.WALKWAY_NEAR_LIFTOUT_X_R, t.SPRAY_BAR_SLIT_X
    v.rect(x0, t.PROC_TRAY_YD_NEAR, x1 - x0, 640, fc="#EAF2F8", ec="none", zorder=0.5)
    v.line([x0, x1], [t.PROC_TRAY_YD_NEAR] * 2, color="#6F8A73", lw=1, ls="--", zorder=1)
    v.see(skip=["deck"])
    for key in ("deck-near-lift", "deck-near-right", "deck-near-widened"):
        grate(v, key, alpha=0.36, lw=0.35, edge=1.5)
    v.rect(wxl - ear, G + w, wxr - wxl + 2 * ear, ww - w, fc="#6FAF6F", ec="none", alpha=0.22, zorder=12)
    v.rect(slit - t.SPRAY_BAR_SLIT_W / 2, t.PROC_TRAY_YD_NEAR, t.SPRAY_BAR_SLIT_W, G + ww - t.PROC_TRAY_YD_NEAR, fc="#E0483A", lw=0.8, alpha=0.8, zorder=14)
    for hx, hy, hr in t.NEAR_GRATE_HOLES:
        v.circle(hx, hy, hr, ec=RED, lw=1.4, zorder=15)
    eq0, eq1 = min(t.EP_X, t.BA_X), max(t.EP_X + t.EP_W, t.BA_X + t.BA_W)
    v.rect(eq0, 0, eq1 - eq0, t.BA_FRONT_YD, fc="none", ec="#40607A", lw=1.2, ls="--", zorder=15)
    b = dict(fs=6.4, **BOX)
    v.text(x0 + 30, 690, "PROCESSING TRAY (runs on under the deck to Yd80)", fs=6.6, color="#4A7898", ha="left", style="italic")
    v.lead(1700, G + ww - 15, X(1420), Z(G + ww + 48), f"NEAR-WALKWAY BUMP-OUT, {fmt_mm(ww)}-deep standing band", color="#1D5A1D", relpos=(0.5, 0), **b)
    v.lead(eq1 - 30, 0, X(eq1 + 150), py - 8, "EP PANEL + BATTERY\n(wall-mounted, stacked)", color="#2F4A60", relpos=(0, 0.7), **b)
    v.lead((D.X_END + lift) / 2 - 60, G + w * 0.8, X(560), Z(470), f"DOOR-END LIFT-OUT BAND\nX{D.X_END}–{lift} (out for transport)", color="#A06010", relpos=(0.4, 0), **b)
    v.lead(slit + 15, G + ww - 60, X(2560), Z(780), f"SPRAY-BAR POLE SLIT ({fmt_mm(t.SPRAY_BAR_SLIT_W)})\nat X{fmt_num(slit)}, deck inner edge to the tray lip", color=RED, relpos=(0.1, 0), **b)
    v.lead(wxr, ww - 20, X(3240), Z(780), f"WIDENED (×{len(D.WIDE)})\n{fmt_mm(t.WALKWAY_ARM_REACH_WIDE)} arm, 4× M12", color=WIDE_INK, relpos=(0.2, 0), **b)
    v.lead(D.STATIONS[0], w - 20, X(800), Z(395), f"STANDARD\n{fmt_mm(t.WALKWAY_ARM_REACH)} arm, 3× M12", color=STD_INK, relpos=(0.1, 0), **b)
    hx, hy, hr = t.NEAR_GRATE_HOLES[1]
    rows = "\n".join(f"{fmt_dia(2 * r)} at X{a} Yd{c} — {tag}" for (a, c, r), tag in zip(t.NEAR_GRATE_HOLES, RISERS))
    v.lead(hx, hy - hr, X(560), py - 12, f"RISER CLEARANCE HOLES (vertical risers through the deck):\n{rows}", color=RED, relpos=(0.7, 1), va="top", **b)
    v.text(x0 + 12, -62, "PINHOLE WALL", fs=6.6, bold=True, ha="left")
    v.dv(px - 6, G, G + w, fmt_mm(w), right=False, ref=D.X_END)
    v.dv(X(x1) + 6, G, G + ww, fmt_mm(ww), ref=wxr + ear)
    v.dh(wxl, wxr, Z(G + ww + 95), f"{fmt_mm(round(wxr - wxl))} BUMP-OUT (JOINT TO JOINT)", ref=G + w)
    v.dh(wxl - ear, wxl, Z(G + ww + 32), "")
    v.dh(wxr, wxr + ear, Z(G + ww + 32), "")
    v.text(wxl - ear - 20, G + ww + 32, f"{fmt_mm(ear)} EAR", fs=6, ha="right", color=t.C_DIM)
    v.text(wxr + ear + 20, G + ww + 32, f"{fmt_mm(ear)} EAR", fs=6, ha="left", color=t.C_DIM)
    v.dh(D.STATIONS[2], D.STATIONS[3], py - 8, f"{fmt_mm(D.STATIONS[3] - D.STATIONS[2])} (2 wall pitches)", above=False, ref=-60)
    s.ax.annotate("", xy=(X(3560), py - 14), xytext=(X(3240), py - 14), arrowprops=dict(arrowstyle="-|>", color="#1A1A1A", lw=1.4))
    s.text(X(3400), py - 17, "toward IBC", fs=6.4, ha="center", style="italic")
    s.notes(N.w8())
    return s


def outline(v, key):
    """A grate piece as a white blank with its cut edges."""
    v.see([key], mono=True, fasteners=False, lw=1.7)


def chain(v, stops, py, ref, least=25):
    q = sorted(set(stops))
    for a, b in zip(q, q[1:]):
        if b - a >= least:
            v.dh(a, b, py, fmt_mm(round(b - a, 1)), fs=5.6, above=False, ref=ref)


def detail_h(s):
    """The pipe opening at the near joint and its cover plate, 1:3, seen from above as the right grate is drawn: tray edge down, far wall left."""
    k, x0, y0, edge = 1 / 3, 330, 315, t.RWK_X_L + t.WALKWAY_RIGHT_W
    (ox0, ox1), (oy0, oy1), (e0, e1), rx = t.RWK_OPEN_X, t.RWK_OPEN_YD, t.RWK_OPEN_EXIT_YD, t.RWK_X_L
    hi, lo = 1304, 944
    v = s.view(x0, y0, (hi - lo) * k, (t.WALKWAY_RIGHT_W + 12) * k, k, hi, rx - 6, look="top-turned")
    X, Z = (lambda q: x0 + (hi - q) * k), (lambda q: y0 + (q - rx + 6) * k)
    s.text(x0 + 32, Z(edge) + 17, "DETAIL H — PIPE OPENING AT THE NEAR JOINT (from above) · 1:3", fs=7.4, bold=True, va="bottom")
    joint, far = (q + t.RWK_ARM_W / 2 for q in t.RWK_UP_YDS)
    for _, pts in t.rwk_deck_outlines()[:2]:
        v.poly([(yd, x) for x, yd in pts], fc="#E9EDE4", lw=1.6, zorder=3)
    dash = dict(fc="none", lw=0.8, ls=(0, (4, 2.5)))
    for a, b, c, d in t.RWK_ELBOW_POCKETS:
        v.rect(b, a, d - b, c - a, ec="#8A5A2B", zorder=5, **dash)
    (cx0, cx1), (cy0, cy1) = t.RWK_COVER_X, t.RWK_COVER_YD
    v.rect(cy0, cx0, cy1 - cy0, cx1 - cx0, fc="none", ec="#2060A0", lw=1, ls=(0, (8, 2, 1, 2)), zorder=6)
    for x, yd in t.rwk_cover_screws():
        v.circle(yd, x, t.RWK_LOCK_CLR_D / 2 + 1, fc="white", lw=0.9, zorder=7)
        v.cross(yd, x, 6)
    b = dict(fs=6, **BOX)
    v.text(1000, rx + 12, "NEAR SECTION", fs=5.6)
    v.text((oy1 + far) / 2 + 8, edge - 22, "CENTER SECTION", fs=5.6)
    for p, q in ((far, oy1), (oy1, joint), (joint, oy0)):
        v.dh(q, p, y0 - 5, fmt_mm(round(p - q, 1)), fs=5.6, above=False, ref=rx)
    for p, q in ((far, e1), (e1, e0), (e0, joint)):
        v.dh(q, p, Z(edge) + 5, fmt_mm(round(p - q, 1)), fs=5.6, ref=edge)
    for p, q in ((rx, ox0), (ox0, ox1), (ox1, edge)):
        v.dv(X(lo) + 5, p, q, fmt_mm(q - p), fs=5.6, ref=oy0)
    (a, p0, c, p1), (a2, q0, c2, q1) = t.RWK_ELBOW_POCKETS
    v.lead(p1 - 6, c - 20, x0 - 2, y0 - 14, f"POCKETS ×2, {fmt_mm(t.RWK_ELBOW_POCKET_DEPTH)} deep in the UNDERSIDE, over the two turning elbows. From the opening / from the tray edge:\n"
           f"{fmt_num(p0 - oy1)}–{fmt_mm(p1 - oy1)} / {fmt_num(a - rx)}–{fmt_mm(c - rx)}   ·   {fmt_num(q0 - oy1)}–{fmt_mm(q1 - oy1)} / {fmt_num(a2 - rx)}–{fmt_mm(c2 - rx)}", relpos=(0.1, 1), va="top", **(b | dict(color="#8A5A2B")))

    w, h = cy1 - cy0, cx1 - cx0
    px = 478
    v = s.view(px, y0, w * k + 2, h * k + 2, k, cy1 + 3, cx0 - 3, look="top-turned")
    X, Z = (lambda q: px + (cy1 + 3 - q) * k), (lambda q: y0 + (q - cx0 + 3) * k)
    s.text(px - 10, Z(cx1) + 26, "PIPE COVER — 1 off, 1/4in 304", fs=7.4, bold=True, va="bottom")
    s.text(px - 10, Z(cx1) + 22, "stainless, same view · 1:3", fs=6.2, va="bottom")
    bv, be = t.RWK_COVER_BEVEL, t.RWK_COVER_BEVEL_EDGE
    v.rect(cy0, cx0, w, h, fc="#DDE1E6", lw=1.6, zorder=3)
    v.rect(cy0 + bv, cx0 + bv, w - 2 * bv, h - bv - be, fc="none", lw=0.6, zorder=4)
    tx0, ty0, tx1, ty1 = t.RWK_COVER_TAPE
    v.rect(ty0, tx0, ty1 - ty0, tx1 - tx0, ec="#2E2E32", zorder=4, **dash)
    holes = t.rwk_cover_screws()
    for x, yd in holes:
        v.circle(yd, x, t.RWK_LOCK_CLR_D, fc="white", lw=0.8, zorder=5)
        v.circle(yd, x, t.RWK_LOCK_CLR_D / 2, fc="white", lw=0.8, zorder=6)
        v.cross(yd, x, 8)
    xs, ys = sorted({q[0] for q in holes}), sorted({q[1] for q in holes})
    for p, q in ((cy1, ys[1]), (ys[1], ys[0]), (ys[0], cy0)):
        v.dh(q, p, y0 - 5, fmt_mm(round(p - q, 1)), fs=5.6, above=False, ref=cx0)
    v.dh(cy0, cy1, y0 - 11, fmt_mm(w), fs=5.8, above=False, ref=cx0)
    for p, q in ((cx0, xs[0]), (xs[0], xs[1]), (xs[1], cx1)):
        v.dv(px - 4, p, q, fmt_mm(round(q - p, 1)), fs=5.6, right=False, ref=cy1)
    v.dv(X(cy0) + 5, cx0, cx1, fmt_mm(h), fs=5.8, ref=cy0)
    v.text((cy0 + cy1) / 2, (cx0 + cx1) / 2, "GRIP TAPE\n(dashed)", fs=5.6)
    s.text(px - 10, y0 - 21, f"4× {fmt_dia(t.RWK_LOCK_CLR_D)}, 90° countersunk flush for\nM6 × {t.RWK_COVER_SCREW_L} flat heads. Bevel {fmt_mm(bv)} × 45°,\n{fmt_mm(be)} on the corridor edge (top).", fs=6)


def sheet9():
    P, J = subset("deck-", P=(q := D.build())[0], J=q[1])
    J = [j for j in J if j.name.startswith("Grate clip")]
    s = Sheet(9, f"Grate cut-plan — 4 GRP sections, 9 pieces · {t.WALKWAY_GRATE_CLIP_N} corner clips", "1:9.5", P, J)
    s.MONO = True
    table = []
    k, px = 1 / 9.5, 68
    G, W, WW, RW, wid = D.GAP, t.WALKWAY_W, t.WALKWAY_NEAR_WIDE_W, t.WALKWAY_RIGHT_W, t.C_WID
    s.title(279, 414, "GRATE CUT-PLAN — 4 molded-FRP sections, 9 pieces (fabricator drawing)", fs=10)
    head = lambda y, text: s.text(px, y, text, fs=7.4, bold=True, va="bottom")
    clips = D.clip_points()
    where = lambda q: [c for c in clips if c[0].startswith(q)]
    ink = "#1A1A1A"
    b = dict(fs=6, color=ink, **BOX)

    def marks(v, series):
        at = where(series)
        for _, x, y in at:
            a, c = (x, y) if v.look[0] == 0 else (y, x)
            v.rect(a - 9, c - 9, 18, 18, fc=ink, ec="none", zorder=16)
        return len(at)
    n0, nd, nw = t.WALKWAY_MUSLIN_NOTCH_YD0, t.WALKWAY_MUSLIN_NOTCH_DX, t.WALKWAY_MUSLIN_NOTCH_DY
    far, near = wid - G, G

    # left: far wall left, tray up
    y = 325
    lx, tl, tr = t.WALKWAY_LEFT_X, t.WALKWAY_LEFT_TAB_YD_L, t.WALKWAY_LEFT_TAB_YD_R
    v = s.view(px, y, t.WALKWAY_LR_GRATE_L * k + 1, 605 * k, k, far + 3, lx - 3, look="top-turned")
    X = lambda q: px + (far + 3 - q) * k
    outline(v, "deck-left")
    head(y + 605 * k + 11, "LEFT WALKWAY GRATE (removable lift-out) — 1 pc, no clips (gravity) · from above: tray edge UP, far wall LEFT")
    v.text((tl + tr) / 2, lx + 450, f"DRUM-EXIT\nPUNCH-OUT\n{fmt_mm(t.WALKWAY_LEFT_WIDE_W)} deep", fs=6.6, bold=True)
    v.text(n0 - 20, D.X_END - nd / 2, f"MUSLIN NOTCH {nd}×{fmt_mm(nw)}", fs=6, ha="left")
    v.dv(px - 6, lx, lx + W, fmt_mm(W), right=False)
    v.dv(X(tl) + 6, lx, lx + t.WALKWAY_LEFT_WIDE_W, fmt_mm(t.WALKWAY_LEFT_WIDE_W), lbl_bg=True, fs=5.8)
    v.dv(X(n0 + nw) - 3, D.X_END - nd, D.X_END, fmt_mm(nd), right=False, fs=5.6, lbl_bg=True)
    v.dh(tl, tr, y + 605 * k + 4, fmt_mm(tr - tl), ref=lx + 600)
    chain(v, (near, tl, tr, n0, n0 + nw, far), y - 5, lx)
    v.dh(near, far, y - 11, fmt_mm(far - near), above=False, fs=5.8)

    # right: far wall left, tray down
    y = 268
    rx, joints = t.RWK_X_L, [round(q + t.RWK_ARM_W / 2) for q in D.ARM_YDS]
    v = s.view(px, y, t.WALKWAY_LR_GRATE_L * k + 1, (RW + 6) * k, k, far + 3, rx - 3, look="top-turned")
    outline(v, "deck-right")
    head(y + RW * k + 6, f"RIGHT WALKWAY GRATE (cantilever) — 3 pcs split at the arm centers · {marks(v, 'deck-right')} clips (WF5) · from above: tray edge DOWN, far wall LEFT")
    edge = rx + RW
    fx, fv = t.walkway_film_clips()["right-far"]
    v.lead(fv, fx, X(fv) - 6, y + RW * k + 3, f"these two clips {fmt_mm(fx - rx)} from the tray edge, {fmt_mm(t.WALKWAY_FILM_CLIP_IN)} further in: film clearance", fs=5.6, ha="right")
    v.line([joints[1]] * 2, [rx - 20, edge + 20], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    v.line([joints[0]] * 2, [rx - 20, t.RWK_OPEN_X[0]], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    v.line([t.RWK_OPEN_EXIT_YD[0]] * 2, [t.RWK_OPEN_X[1], edge + 20], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    for a_, c_ in t.rwk_cover_screws():
        v.circle(c_, a_, 9, fc="white", ec=ink, lw=1.2, zorder=16)
    v.text((t.RWK_OPEN_YD[1] + joints[1]) / 2, rx + RW / 2, "CENTER\nBRIDGE", fs=5.4)
    v.text(n0 - 20, rx + nd / 2, f"MUSLIN NOTCH {nd}×{fmt_mm(nw)}", fs=6, ha="left")
    v.dv(px - 6, rx, rx + RW, fmt_mm(RW), right=False, fs=5.8)
    v.dv(X(n0 + nw) - 3, rx, rx + nd, fmt_mm(nd), right=False, fs=5.6, lbl_bg=True)
    chain(v, (near, *joints, n0, n0 + nw, far), y - 5, rx)
    v.dh(near, far, y - 11, fmt_mm(far - near), above=False, fs=5.8)
    sx0, sx1 = (q - rx for q in t.RWK_GRATE_SLOT_X)
    v.dv(X(near) + 5, rx, rx + sx0, fmt_mm(sx0), fs=5.6, ref=t.RWK_GRATE_SLOT_YDS[0][0])
    v.dv(X(near) + 11, rx + sx0, rx + sx1, fmt_mm(sx1 - sx0), fs=5.6, ref=t.RWK_GRATE_SLOT_YDS[0][0])
    (a0, a1), = t.RWK_GRATE_SLOT_YDS
    v.lead(a0 + 10, rx + sx1 - 6, X(near) + 24, y + 22, f"RIBBON PIPE SLOT (Sheet 3), {fmt_num(sx0)}–{fmt_mm(sx1)} from\nthe tray edge, {fmt_mm(a0 - G)}–{fmt_mm(a1 - G)} from the near wall edge", relpos=(0, 0.8), **b)
    v.lead(t.RWK_OPEN_YD[0] + 20, t.RWK_OPEN_X[1], X(980) + 6, y + RW * k + 3.4, "PIPE OPENING: DETAIL H", relpos=(0, 0.5), **b)
    detail_h(s)
    for tag, key, name in (("A", "right-far", "Right — far"), ("B", "right-center", "Right — center"), ("C", "right-near", "Right — near")):
        rows = HT.drilled(s, v, f"deck-{key}", tag, mark=9, place=TAGS)
        for r in rows:
            r[1] += f", {fmt_num(t.RWK_LOCK_POCKET_DEPTH)} deep" * (r[1] == fmt_dia(t.RWK_LOCK_POCKET_D))
        table += [[name], *rows]
        if f"deck-{key}" in D.LOCK_POCKETS:
            a_, c_ = D.LOCK_POCKETS[f"deck-{key}"]
            v.circle(c_, a_, t.RWK_LOCK_POCKET_D / 2, fc="none", ec=ink, lw=0.7, ls=(0, (2, 1)), zorder=16)

    # near: X left to right, tray up
    y = 178
    x0, x1, (wl, wr), ear = D.X_END, t.WALKWAY_RIGHT_X, D.TRANS, t.WALKWAY_NEAR_WIDE_EAR
    s0, s1 = D.SLIT
    v = s.view(px, y, (x1 - x0 + 6) * k, (WW + 6) * k, k, x0 - 3, G - 3, look="top")
    X = lambda q: px + (q - x0 + 3) * k
    outline(v, "deck-near")
    n = marks(v, "deck-near")
    s.text(px, y + WW * k + 12, f"NEAR WALKWAY GRATE — 3 pcs (door-end lift-out band · widened · standard) · {n} clips (WF5) · slit {fmt_mm(t.SPRAY_BAR_SLIT_W)}", fs=7.4, bold=True, va="bottom")
    for q in (wl, wr):
        v.line([q, q], [G - 20, G + W], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    brk = [q for q in D.STATIONS if abs(q - t.SPRAY_BAR_SLIT_X) < t.WALKWAY_BRACKET_SPAN]
    for q in brk:
        v.ax.plot([q], [G - 26], marker="^", ms=6, color=ink, zorder=16, clip_on=False)
    v.text((wl + s0) / 2, G + 400, f"BUMP-OUT to {fmt_mm(WW)} (EP/battery)", fs=7, bold=True)
    v.text((x0 + wl) / 2, G + W / 2, "LIFT-OUT\nBAND", fs=6)
    v.lead(wr + ear, G + 430, X(wr + 230), y + 50, f"EAR {fmt_mm(ear)} × {fmt_mm(WW - W)} past each joint, TYP. 2\n(covers the transition arm; notched round the standard piece)", relpos=(0, 0.5), **b)
    holes = "\n".join(f"{fmt_dia(2 * r)} · {fmt_mm(c - G)} (Yd{c}) · X{a}" for a, c, r in t.NEAR_GRATE_HOLES)
    v.lead(t.NEAR_GRATE_HOLES[1][0] + 4, t.NEAR_GRATE_HOLES[1][1] + 18, X(1135), y + 27, f"RISER HOLES (from wall edge):\n{holes}", relpos=(0.05, 0), **b)
    v.dv(px - 6, G, G + W, fmt_mm(W), right=False, fs=5.8)
    v.dv(X(wr + ear) + 5, G, G + WW, fmt_mm(WW), fs=5.8, lbl_bg=True)
    v.dh(wl - ear, wr + ear, y + WW * k + 5, f"{fmt_mm(round(wr - wl + 2 * ear, 1))} (joint to joint {fmt_mm(wr - wl)} + 2 ears)", fs=5.8, ref=G + WW)
    v.dv(X(s0) - 1.8, t.PROC_TRAY_YD_NEAR, G + WW, f"{fmt_mm(G + WW - t.PROC_TRAY_YD_NEAR)} SLIT", right=False, fs=5.6, lbl_bg=True)
    chain(v, (x0, wl, s0, s1, wr, x1), y - 6, G)
    chain(v, (wl, *(q[0] for q in t.NEAR_GRATE_HOLES)), y - 13, G)

    for tag, key, name in (("D", "near-lift", "Near — lift-out band"), ("E", "near-widened", "Near — widened (left end: its ear)"), ("F", "near-right", "Near — right")):
        table += [[name], *HT.drilled(s, v, f"deck-{key}", tag, mark=9, place=TAGS)]

    # far: tray down
    y = 118
    fy = t.WALKWAY_FAR_INNER_YD
    v = s.view(px, y, (x1 - x0 + 6) * k, (W + 6) * k, k, x0 - 3, fy - 3, look="top")
    outline(v, "deck-far")
    head(y + W * k + 5, f"FAR WALKWAY GRATE — 2 pcs spliced at the seam · {marks(v, 'deck-far')} clips (WF5) · spray-bar slit {fmt_mm(t.SPRAY_BAR_SLIT_W)}")
    v.line([D.FAR_SEAM] * 2, [fy - 20, fy + W + 20], clip=False, lw=1.8, ls=(0, (8, 2, 1, 2)), zorder=15)
    for q in brk:
        v.ax.plot([q], [fy - 26], marker="^", ms=6, color=ink, zorder=16, clip_on=False)
    v.dv(px - 6, fy, fy + W, fmt_mm(W), right=False, fs=5.8)
    v.dv(X(s0) - 3, fy, t.PROC_TRAY_YD_FAR, f"{fmt_mm(t.PROC_TRAY_YD_FAR - fy)} SLIT", right=False, fs=5.6, lbl_bg=True)
    chain(v, (x0, s0, s1, D.FAR_SEAM, x1), y - 6, fy)
    s.ax.add_patch(Rectangle((px, y - 17), 2, 2, fc=ink, ec="none", zorder=20))
    s.text(px + 4, y - 16, "= FRP hold-down clip (WF5) over its hole, numbered as in the table      ▲ = wall bracket flanking the slit      ○ = screw of the pipe cover (DETAIL H)", fs=6.6, va="center")
    for tag, key, name in (("G", "far-1", "Far — left of the seam"), ("H", "far-2", "Far — right of the seam")):
        table += [[name], *HT.drilled(s, v, f"deck-{key}", tag, mark=9, place=TAGS)]
    s.text(478, 262, "HOLE POSITIONS, from each piece's own\nleft end and lower edge as drawn", fs=6.6, bold=True, va="bottom")
    s.table(478, 256, (0, 12, 34, 56), ("HOLE", "Ø", "FROM LEFT", "FROM BELOW"), table, pitch=3.35, fs=5.6, w=74)
    s.notes(N.w9())
    return s

