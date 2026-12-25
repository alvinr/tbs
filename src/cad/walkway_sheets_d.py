# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_d.py — Sheets 9 and 10: the near bump-out in plan, and the ten grate pieces for the fabricator."""
from matplotlib.patches import Rectangle

import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from tbs_drawing import fmt_dia, fmt_mm, fmt_num
from walkway_base import RED, Part, Sheet, grate, subset

BOX = dict(bbox=dict(fc="white", ec="none", pad=1))
WIDE_INK, STD_INK = "#B5502C", "#4A5260"
RISERS = ("sump → P-04 suction", "TAP-01 fresh-water branch", "BV-05 fresh-supply trunk")


def sheet9():
    P, J = subset("deck-near", "cn", P=(q := D.build())[0], J=q[1])
    for p in P:
        if p.name.startswith("Widened wall bracket") and not p.key.endswith("reinf"):
            p.color = "#CC6644"
    x1, x0 = 3600, D.X_END - 60
    P += [Part("wall", "Pinhole wall", D.K.join(*(D.corrugated(x, True, 200, max(x0, x - 139), min(x1, x + 139)) for x in range(D.STATIONS[0] - 278, x1 + 139, 278))),
                 "steel", "", "#B9BCC2", make="context")]
    s = Sheet(9, "Detail F — near-walkway bump-out (pinhole wall, plan)", "1:6.2 · PLAN VIEW (X right, Yd up from pinhole wall)", P, J)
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
    for key in ("deck-near-lift", "deck-near-left", "deck-near-right", "deck-near-widened"):
        grate(v, key, alpha=0.36, lw=0.35, edge=1.5)
    v.rect(wxl - ear, G + w, wxr - wxl + 2 * ear, ww - w, fc="#6FAF6F", ec="none", alpha=0.22, zorder=12)
    v.rect(slit - t.SPRAY_BAR_SLIT_W / 2, t.PROC_TRAY_YD_NEAR, t.SPRAY_BAR_SLIT_W, G + ww - t.PROC_TRAY_YD_NEAR, fc="#E0483A", lw=0.8, alpha=0.8, zorder=14)
    for hx, hy, hr in t.NEAR_GRATE_HOLES:
        v.circle(hx, hy, hr, ec=RED, lw=1.4, zorder=15)
    eq0, eq1 = min(t.EP_X, t.BA_X), max(t.EP_X + t.EP_W, t.BA_X + t.BA_W)
    v.rect(eq0, 0, eq1 - eq0, t.BA_D, fc="none", ec="#40607A", lw=1.2, ls="--", zorder=15)
    v.text((eq0 + eq1) / 2, t.BA_D - 30, "EP PANEL + BATTERY\n(wall-mounted, stacked)", fs=6, color="#2F4A60", bg=True)
    b = dict(fs=6.4, **BOX)
    v.text(x0 + 30, 690, "PROCESSING TRAY (runs on under the deck to Yd80)", fs=6.6, color="#4A7898", ha="left", style="italic")
    v.text((D.STATIONS[2] + D.STATIONS[3]) / 2, G + (w + ww) / 2, f"NEAR-WALKWAY BUMP-OUT\n{fmt_mm(ww)}-deep standing band", fs=7.6, color="#1D5A1D", bold=True, bg=True)
    v.lead((D.X_END + lift) / 2 - 60, G + w * 0.8, X(560), Z(470), f"DOOR-END LIFT-OUT BAND\nX{D.X_END}–{lift} (out for transport)", color="#A06010", relpos=(0.4, 0), **b)
    v.lead((lift + wxl) / 2, 190, X(945), Z(410), f"{fmt_mm(w)}\nstd panel", color="#206020", relpos=(0.5, 0), **b)
    v.lead(slit + 15, G + ww - 60, X(2560), Z(780), f"SPRAY-BAR POLE SLIT ({fmt_mm(t.SPRAY_BAR_SLIT_W)})\nat X{fmt_num(slit)}, deck inner edge to the tray lip", color=RED, relpos=(0.1, 0), **b)
    v.lead(wxr, ww - 20, X(3240), Z(780), f"WIDENED (×{len(D.WIDE)})\n{fmt_mm(t.WALKWAY_ARM_REACH_WIDE)} arm, 4× M12", color=WIDE_INK, relpos=(0.2, 0), **b)
    v.lead(D.STATIONS[6], w - 20, X(3300), Z(420), f"STANDARD\n{fmt_mm(t.WALKWAY_ARM_REACH)} arm, 3× M12", color=STD_INK, relpos=(0.8, 0), **b)
    hx, hy, hr = t.NEAR_GRATE_HOLES[1]
    rows = "\n".join(f"{fmt_dia(2 * r)} at X{a} Yd{c} — {tag}" for (a, c, r), tag in zip(t.NEAR_GRATE_HOLES, RISERS))
    v.lead(hx, hy - hr, X(560), py - 12, f"RISER CLEARANCE HOLES (vertical risers through the deck):\n{rows}", color=RED, relpos=(0.7, 1), va="top", **b)
    v.text(x0 + 12, -62, "PINHOLE WALL", fs=6.6, bold=True, ha="left")
    v.dv(X(D.X_END + 90), G, G + w, fmt_mm(w), right=False, lbl_bg=True)
    v.dv(X(wxl - ear - 40), G, G + ww, fmt_mm(ww), right=False, lbl_bg=True)
    v.dh(wxl, wxr, Z(G + ww + 95), f"{fmt_mm(round(wxr - wxl))} BUMP-OUT (JOINT TO JOINT)", ref=G + w)
    v.dh(wxl - ear, wxl, Z(G + ww + 32), "")
    v.dh(wxr, wxr + ear, Z(G + ww + 32), "")
    v.text(wxl - ear - 20, G + ww + 32, f"{fmt_mm(ear)} EAR", fs=6, ha="right", color=t.C_DIM)
    v.text(wxr + ear + 20, G + ww + 32, f"{fmt_mm(ear)} EAR", fs=6, ha="left", color=t.C_DIM)
    v.dh(D.STATIONS[2], D.STATIONS[3], py - 8, f"{fmt_mm(t.WALKWAY_BRACKET_SPACING)} rib", above=False, ref=-60)
    s.ax.annotate("", xy=(X(3560), py - 14), xytext=(X(3240), py - 14), arrowprops=dict(arrowstyle="-|>", color="#1A1A1A", lw=1.4))
    s.text(X(3400), py - 17, "toward IBC", fs=6.4, ha="center", style="italic")
    s.notes(N.w9())
    return s


def outline(v, key):
    """A grate piece as a white blank with its cut edges."""
    v.see([key], mono=True, fasteners=False, lw=1.7)


def chain(v, stops, py, ref, least=25):
    q = sorted(set(stops))
    for a, b in zip(q, q[1:]):
        if b - a >= least:
            v.dh(a, b, py, fmt_mm(round(b - a, 1)), fs=5.6, above=False, ref=ref)


def sheet10():
    P, J = subset("deck-", P=(q := D.build())[0], J=q[1])
    J = [j for j in J if j.name.startswith("Grate clip")]
    s = Sheet(10, f"Grate cut-plan — 4 GRP sections, 10 pieces · {t.WALKWAY_GRATE_CLIP_N} corner clips", "1:9.5", P, J)
    k, px = 1 / 9.5, 68
    G, W, WW, RW, wid = D.GAP, t.WALKWAY_W, t.WALKWAY_NEAR_WIDE_W, t.WALKWAY_RIGHT_W, t.C_WID
    s.title(279, 414, "GRATE CUT-PLAN — 4 molded-FRP sections, 10 pieces (fabricator drawing)", fs=10)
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
    for q in joints:
        v.line([q, q], [rx - 20, rx + RW + 20], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    v.text((t.RWK_GRATE_SLOT_YDS[-1][1] + joints[1]) / 2, rx + RW / 2, "CENTER\nBRIDGE", fs=5.4)
    v.text(n0 - 20, rx + nd / 2, f"MUSLIN NOTCH {nd}×{fmt_mm(nw)}", fs=6, ha="left")
    v.dv(px - 6, rx, rx + RW, fmt_mm(RW), right=False, fs=5.8)
    v.dv(X(n0 + nw) - 3, rx, rx + nd, fmt_mm(nd), right=False, fs=5.6, lbl_bg=True)
    chain(v, (near, *joints, n0, n0 + nw, far), y - 5, rx)
    v.dh(near, far, y - 11, fmt_mm(far - near), above=False, fs=5.8)
    sx0, sx1 = (q - rx for q in t.RWK_GRATE_SLOT_X)
    v.dv(X(near) + 5, rx, rx + sx0, fmt_mm(sx0), fs=5.6, ref=t.RWK_GRATE_SLOT_YDS[0][0])
    v.dv(X(near) + 11, rx + sx0, rx + sx1, fmt_mm(sx1 - sx0), fs=5.6, ref=t.RWK_GRATE_SLOT_YDS[0][0])
    slots = " · ".join(f"{fmt_mm(p - G)}–{fmt_mm(q - G)}" for p, q in t.RWK_GRATE_SLOT_YDS)
    v.lead(t.RWK_GRATE_SLOT_YDS[0][0] + 10, rx + sx1 - 6, X(near) + 24, y + 22, f"RIBBON PIPE SLOTS ×{len(t.RWK_GRATE_SLOT_YDS)} (Sheet 3), {fmt_num(sx0)}–{fmt_mm(sx1)}\nfrom the tray edge; from the near wall edge:\n{slots}", relpos=(0, 0.8), **b)

    # near: X left to right, tray up
    y = 178
    x0, x1, (wl, wr), ear, lift = D.X_END, t.WALKWAY_RIGHT_X, D.TRANS, t.WALKWAY_NEAR_WIDE_EAR, t.WALKWAY_NEAR_LIFTOUT_X_R
    s0, s1 = D.SLIT
    v = s.view(px, y, (x1 - x0 + 6) * k, (WW + 6) * k, k, x0 - 3, G - 3, look="top")
    X = lambda q: px + (q - x0 + 3) * k
    outline(v, "deck-near")
    n = marks(v, "deck-near")
    s.text(px, y + WW * k + 12, f"NEAR WALKWAY GRATE — 4 pcs (door-end lift-out band · standard · widened · standard) · {n} clips (WF5) · slit {fmt_mm(t.SPRAY_BAR_SLIT_W)}", fs=7.4, bold=True, va="bottom")
    for q in (lift, wl, wr):
        v.line([q, q], [G - 20, G + W], clip=False, lw=1.8, ls=(0, (5, 3)), zorder=15)
    brk = [q for q in D.STATIONS if abs(q - t.SPRAY_BAR_SLIT_X) < t.WALKWAY_BRACKET_SPACING]
    for q in brk:
        v.ax.plot([q], [G - 26], marker="^", ms=6, color=ink, zorder=16, clip_on=False)
    v.text((wl + s0) / 2, G + 400, f"BUMP-OUT to {fmt_mm(WW)} (EP/battery)", fs=7, bold=True)
    v.text((x0 + lift) / 2, G + W / 2, "LIFT-OUT\nBAND", fs=6)
    v.lead(wr + ear / 2, G + 430, X(wr + 230), y + 50, f"EAR {fmt_mm(ear)} × {fmt_mm(WW - W)} past each joint, TYP. 2\n(covers the transition arm; notched round the standard piece)", relpos=(0, 0.5), **b)
    holes = "\n".join(f"{fmt_dia(2 * r)} · {fmt_mm(c - G)} (Yd{c}) · X{a}" for a, c, r in t.NEAR_GRATE_HOLES)
    v.lead(t.NEAR_GRATE_HOLES[1][0] - 6, t.NEAR_GRATE_HOLES[1][1] + 14, px + 2, y + 45, f"RISER HOLES (from wall edge):\n{holes}", relpos=(0.6, 0), **b)
    v.dv(px - 6, G, G + W, fmt_mm(W), right=False, fs=5.8)
    v.dv(X(wr + ear) + 5, G, G + WW, fmt_mm(WW), fs=5.8, lbl_bg=True)
    v.dh(wl - ear, wr + ear, y + WW * k + 5, f"{fmt_mm(round(wr - wl + 2 * ear, 1))} (joint to joint {fmt_mm(wr - wl)} + 2 ears)", fs=5.8, ref=G + WW)
    v.dv(X(s0) - 3, t.PROC_TRAY_YD_NEAR, G + WW, f"{fmt_mm(G + WW - t.PROC_TRAY_YD_NEAR)} SLIT", right=False, fs=5.6, lbl_bg=True)
    chain(v, (x0, lift, wl, s0, s1, wr, x1), y - 6, G)
    chain(v, (lift, wl, *(q[0] for q in t.NEAR_GRATE_HOLES)), y - 13, G)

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
    s.text(px + 4, y - 16, "= FRP hold-down clip (WF5)      ▲ = wall bracket flanking the slit", fs=6.6, va="center")
    s.notes(N.w10())
    return s

