# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_sheets_b.py — light-trap Sheets 7 to 13. Outlines are cut from the solids; only label positions are authored here."""
import math
from dataclasses import replace

from matplotlib.patches import Ellipse, FancyBboxPatch

import drum_def as D
import drum_notes as N
import kernel as K
import sheet as S
import tbs_constants as t
from shop_views import chain, face, mm, small
from drum_draw import FONT, GLUE, TITLE, WELD, Sheet
from tbs_constants import C_CL, C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock, fmt_tube

H, ZB, TT, HR, HB = D.H, D.ZB, D.TT, D.HR, D.HB
Z0, Z1, B0, B1 = t.LT_CAGE_BOT, t.LT_CAGE_TOP, t.LT_BBEAM_Z1, t.LT_TBEAM_Z0
EXT, INT, RED, GREEN, AMBER = "#5060A0", "#407040", "#A03020", "#2E8B57", "#D08000"
HOUS, DRUMC = "#2E5E8C", "#B5732E"
RHS = t.LT_FRAME_RHS
YA, YB = t.DRUM_CAGE_YD_L - t.DRUM_CY, t.DRUM_CAGE_YD_R - t.DRUM_CY
XA, XB = t.DRUM_CAGE_X0 - t.DRUM_CX, t.DRUM_CAGE_X1 - t.DRUM_CX
r1 = lambda v: fmt_mm(round(v, 1))


def zones(v, w):
    v.rect(-w, -w, 2 * w, w, fc="#EEF2F8", ec="none", zorder=0)
    v.rect(-w, 0, 2 * w, w, fc="#EEF6EE", ec="none", zorder=0)


def sun(v, x, y, r):
    v.circle(x, y, r, fill=True, fc="#FFD24D", ec=AMBER, zorder=8)
    for a in range(0, 360, 45):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.line([x + 1.3 * r * c, x + 1.8 * r * c], [y + 1.3 * r * q, y + 1.8 * r * q], clip=False, color=AMBER, lw=1.1)


def ray(v, x0, y0, x1, y1, lw=1.8):
    v.ax.annotate("", xy=(x1, y1), xytext=(x0, y0), annotation_clip=False, arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=lw), zorder=12)


def mark(v, x, y, color=GREEN):
    v.ax.plot([x], [y], marker="x", ms=8, mew=2.2, color=color, zorder=13)


def weld(v, x, z, dx, dz):
    v.poly([(x, z), (x + dx, z), (x, z + dz)], fc=WELD, ec=WELD, zorder=10)


def lock_plan(v, z, turn=0, **k):
    """Housing and drum at height z with the interior at the top of the page, each in its own color."""
    v.level(z, only=("skin", "header", "mullion", "sill"), fasteners=False, page=90, color=HOUS, lw=0.5, **k)
    v.level(z, only=("shell", "chan", "filler"), fasteners=False, page=90, turn=turn, color=DRUMC, lw=0.5, **k)
    v.level(z, only=("holder", "brush"), fasteners=False, page=90, turn=turn, color="#4A4A4A", lw=0.4, **k)


def sheet7(parts, js):
    s = Sheet(7, "LIGHT-LOCK VERIFICATION — ACCESS · LIGHT-PATH · SEALS", "PLAN A 1:8 · PLANS B + C 1:12 · ALL DIMS IN mm", parts, js)
    O, mid = D.OPEN, 1200
    s.text(279, 424, "REVOLVING LIGHT-TRAP — PASSES BOTH TESTS", fs=13, ha="center", bold=True)
    s.text(279, 415, f"Fixed Ø{2 * HR} housing (two {O}° openings, 180° apart) + single-opening C-shell drum", fs=8, color=GREEN, ha="center")
    s.text(12, 408, "A.  PERSON FIT  —  open drum bore, no fins", fs=10, bold=True)
    a = s.view(55, 280, 118, 118, 1 / 8, -472, -472, hatch=False)
    zones(a, 472)
    lock_plan(a, mid)
    a.level(mid, only=("stile", "handle"), fasteners=False, page=90)
    a.add(Ellipse((0, 0), 520, 330, fc=GREEN, ec="#16613a", lw=1.2, alpha=0.4, zorder=7))
    a.text(0, 0, "operator\n~520×330mm\nfits the bore", color="#16613a")
    s.text(114, 403, "INTERIOR / walkway (exit)", fs=7.2, color=GREEN, ha="center", bold=True)
    s.text(178, 292, "EXTERIOR (enter)", fs=7.2, color=EXT, bold=True)
    s.ax.add_patch(FancyBboxPatch((232, 322), 310, 62, boxstyle="round,pad=2,rounding_size=3", fc="#EAF6EE", ec=GREEN, lw=1.4, zorder=2))
    s.text(236, 380, "VERDICT  ✓  PASS — no daylight path at any rotation", fs=11, color=GREEN, bold=True)
    for i, q in enumerate((f"The two housing openings are {O}° wide and 180° apart, so the {O}° drum opening can", "never reach both at once. The housing's solid wall always covers the opening the drum",
                           "isn't aligned with — light enters the bore but never exits to the interior. A fixed", "housing (the seal is the housing geometry, not the panel aperture) does the work.",
                           "Foam end-seal RINGS cut the spaces beyond the caps off both openings (panel C).")):
        s.text(236, 368 - 8.4 * i, q, fs=7.4, color="#16361f")
    s.text(12, 270, "B.  LIGHT-TIGHT AT EVERY ROTATION", fs=10, bold=True)
    for x, turn, ttl, desc in ((38, 0, "1 · ENTER", "exterior open; interior\ncovered by drum →\nlight enters bore + end\nspaces, no exit"),
                               (218, 90, "2 · TRANSIT", "drum opening at the side;\nboth openings covered →\nbore + end spaces sealed"),
                               (398, 180, "3 · EXIT", "interior open to walkway;\nexterior covered by drum →\nno daylight in the bore\nor the end spaces")):
        v = s.view(x, 172, 84, 84, 1 / 12, -504, -504, hatch=False)
        zones(v, 480)
        lock_plan(v, mid, turn)
        sun(v, -440, -430, 22)
        end = D.IR - 40 if turn == 0 else -D.OR - 8
        ray(v, 0, -490, 0, end)
        mark(v, 0, D.IR if turn == 0 else -D.OR)
        s.text(x + 42, 263, ttl, fs=9, color=GREEN, ha="center", bold=True)
        s.text(x + 88, 222, desc, fs=6.8, color=C_DIM)
    s.text(12, 165, "C.  RUNNING-GAP + AXIAL-END SEALS", fs=10, bold=True)
    for i, (c, q, lw) in enumerate(((HOUS, "FIXED HOUSING (outer)", 5), (DRUMC, "ROTATING DRUM (inner)", 4), ("#4A4A4A", f"WIPER STRIP ×{t.LT_WIPER_N} (on drum)", 3), (AMBER, "LIGHT PATH (ray)", 1.8))):
        s.ax.plot([20, 34], [142 - 14 * i] * 2, color=c, lw=lw)
        s.text(39, 142 - 14 * i, q, fs=7, va="center")
    s.ax.text(236, 106, "SEAL CROSS-SECTIONS\n\nrunning-gap brush\n(radial) → SHEET 4\nHOLDER PROFILE\n\ntop-end foam seal\n→ SHEET 12", ha="center", va="center", fontsize=7.4, color=TITLE, fontweight="bold", **FONT,
              bbox=dict(boxstyle="round,pad=0.7", fc="#EEF3F8", ec=C_OUT, lw=1.2), zorder=9)
    s.move(-110, 22)
    e = s.view(408, 44, 84, 84, 1 / 12, -504, -504, hatch=False)
    zc = H - TT / 2
    e.level(zc, only=("cap",), fasteners=False, page=90, color="#F3EEE4", lw=0.4)
    lock_plan(e, zc)
    e.level(zc, only=("foam",), fasteners=False, page=90, color="#111111", lw=0.4)
    s.text(478, 143, "END SPACES — FOAM END-SEAL RING\n(plan through the top cap, drum at ENTER)", fs=7.4, ha="center", bold=True)
    sun(e, -440, -430, 22)
    ray(e, 0, -495, 0, -HR - 8)
    mark(e, 0, 387)
    mark(e, 0, -387)
    e.lead(40, 385, 496, 124, "both openings sealed\nfrom the end space", color=GREEN, fs=6.2)
    e.lead(387, 0, 496, 96, f"FOAM RING: {180 - O}° arcs\non the housing + {O}°\nacross each opening\n(sill / header band)", fs=6.2)
    e.lead(120, -368, 496, 62, "only link: drum bore ↔\nend space, past the cap\nedge at the drum opening", color=AMBER, fs=6.2)
    s.notes(N.sheet7())
    return s


def lock_cut(v, x, z, pin):
    """The drum lock cut on its axis: body with its thread, pin, knob and spring, each hatched as its own part."""
    q = D.lock_section(pin)
    r0, r1 = t.LT_TLOCK_THREAD / 2, t.LT_TLOCK_THREAD / 2 - 0.6134 * t.LT_TLOCK_PITCH
    n = int(t.LT_TLOCK_THREAD_L / t.LT_TLOCK_PITCH)
    teeth = [(r, k * t.LT_TLOCK_PITCH + u) for k in range(n, -1, -1) for r, u in ((r1, 0), (r0, -t.LT_TLOCK_PITCH / 2)) if k or not u]
    body = q["body"][:10] + teeth
    for prof, fc, hatch in ((body, "#B9BFC7", "////"), (q["knob"], "#8C929A", "////"), (q["pin"], "#DDE1E6", "\\\\\\\\")):
        side = lambda pts, k: [(x + k * r, z + u) for r, u in pts][::k]
        on = [k for k, (r, _) in enumerate(prof) if r == 0]
        if not on:
            outline = [side(prof, 1), side(prof, -1)]
        elif on[0] == 0:
            outline = [side(prof, 1) + side(prof, -1)]
        else:                                                                    # meets the axis in the middle of its run: bore first, then the outside
            outline = [side(prof[:on[1]], 1) + side(prof[:on[1]], -1) + side(prof[on[1]:], -1) + side(prof[on[1]:], 1)]
        for h in outline:
            v.poly(h, fc=fc, hatch=hatch, lw=0.7, zorder=9)
    a, b, r, w, n = q["spring"]
    for k in range(n + 1):                                                       # the coil: cut wire each side, the turns behind it
        u = a + w / 2 + (b - a - w) * k / n
        v.circle(x + r, z + u, w / 2, fill=True, fc="#5A6068", ec=C_OUT, lw=0.4, zorder=11)
        if k < n:
            m = u + (b - a - w) / n / 2
            v.circle(x - r, z + m, w / 2, fill=True, fc="#5A6068", ec=C_OUT, lw=0.4, zorder=11)
            v.line([x + r, x - r], [z + u, z + m], color="#5A6068", lw=0.8, zorder=8.5)
    v.line([x, x], [z - pin - 4, z + t.LT_TLOCK_L + 14 - pin], color=C_CL, lw=0.5, ls=(0, (10, 3, 2, 3)), zorder=12)


def sheet8(parts, js):
    s = Sheet(8, "SUPPORT FRAME — GENERAL ARRANGEMENT (INTEGRATED STEEL CAGE)", "ELEVATION + PLAN 1:6 · DETAIL L 3:2 · CUT SECTIONS 1:1 + 1:3 · ALL DIMS IN mm", parts, js, size=(863.6, 558.8))
    v = s.view(118, 150, 174, 376, 1 / 6, -522, Z0 - 70, hatch=False, shop="elevation")
    s.title(205, 546, "ELEVATION — SECTION ON THE AXLE-BEAM LINE (drum axis)")
    for p in parts:                                                              # the posts stand behind the cut
        if p.key.startswith("post") and K.bounds(p.solid)[0][0] < 0:
            v.beyond(p.key, "yz", zorder=2)
    v.cut(90, skip=("post",), lw=0.7)
    v.cl(0, Z0 - 60, 0, Z1 + 50)
    for y, q in ((YA + RHS, 1), (YB - RHS, -1)):
        for z, u in ((B1, -1), (B0, 1)):
            weld(v, y, z, q * 16, u * 16)
    v.dv(108, Z0, Z1, f"{fmt_mm(Z1 - Z0)} POST H", ref=YA)
    v.dv(300, ZB, H, f"{fmt_mm(H - ZB)} DRUM", right=True, ref=D.OR)
    v.dh(YA, YB, 534, f"{fmt_mm(YB - YA)} BEAM SPAN (Yd)", ref=Z1)
    v.lead(YA + 150, B1 + 25, 100, 518, f"TOP AXLE BEAM {fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T)} SHS\nCLEAR above the cap — bearing\nhangs below (drum hangs from it)", ha="right")
    v.lead(-t.LT_BRG_PLATE_OD / 2, B1 - 6, 100, 470, f"BEARING MOUNT PLATE {fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)}\nwelded across the beam — ring bolts to THIS\n({fmt_dia(t.LT_RING_BOLT_PCD)} bolt circle » {fmt_stock(t.LT_AXLE_BEAM_W)} beam)", ha="right")
    v.lead(-HR, 900, 100, 290, f"FIXED HOUSING {fmt_dia(t.DRUM_D)}\n(outer skin, beam-to-beam — Sheet 9)", ha="right")
    v.lead(YA + 150, Z0 + 18, 100, 150, f"BOTTOM AXLE BEAM {fmt_tube(t.LT_AXLE_BEAM_W, t.LT_BBEAM_H, t.LT_AXLE_BEAM_T)} RHS\n+ floor anchor (lower bearing sits above it)", ha="right")
    v.lead(t.LT_BRG_OD / 2, H + 34, 312, 540, "SKF 6215 ×2\n(upper hangs below top beam;\nlower floats above bottom beam)")
    v.lead(YB - RHS / 2, 1350, 312, 395, f"CORNER POST\n{fmt_tube(RHS, RHS, t.LT_FRAME_T)} RHS (×4)\nwelded into panel rails")
    yd = [t.LT_TLOCK_YD[0], t.LT_TLOCK_YD[1]]
    v.lead(t.LT_TLOCK_R, ZB + D.TB + t.LT_TLOCK_KNOB_TOP, 312, 250, f"DRUM LOCK — plunger in the bottom cap at\nR{fmt_mm(t.LT_TLOCK_R)} + receiver block each side on the\nbottom beam (Yd {yd[0]} / {yd[1]}) — DETAIL L", color=RED)
    # plan: cut through the top rails, everything below ghosted where it matters
    p = s.view(440, 350, 172, 172, 1 / 6, -516, -516, hatch=False, shop="plan")
    s.title(526, 341, "PLAN — LOOKING DOWN (cut through the top rails)")
    zc = Z1 - 10
    p.level(zc, skip=("tie", "clip", "shell", "chan", "holder", "brush"), fasteners=False)
    p.circle(0, 0, D.OR, fill=True, fc="#F1ECE0", ec=D.ST, zorder=1)
    for k in parts:
        if k.key.startswith(("tie-top", "clip-top")):                            # below the cut, and out of sight where they run under a rail
            tie, wall = k.key[0] == "t", YB - RHS
            for loops in K.section_level(k.solid, Z1 - RHS + (-1 if tie else 1) * t.LT_TIE_T / 2):
                p.poly([(x, max(-wall, min(wall, y))) for x, y in loops[0]], fc="#C9A24A" if tie else "#8FA8C0", lw=0.7, zorder=3.5 if tie else 3.7)
    for j in js:
        if j.name == "L-clip → tie" and j.at[2] > 1000:
            p.circle(*j.at[:2], t.LT_HBAR_END_BOLT / 2, fill=True, fc="white", ec=C_OUT, lw=0.6, zorder=3.8)
    for rr, c in ((t.LT_BRG_OD / 2, C_OUT), (t.LT_BRG_BORE / 2, WELD)):
        p.circle(0, 0, rr, ec=c, ls=(0, (4, 2)), zorder=9)
    for x, q in ((XA + RHS, 1), (XB - RHS, -1)):
        for y, u in ((YA + RHS, 1), (YB - RHS, -1)):
            weld(p, x, y, q * 16, u * 16)
    for y, u in ((YA + RHS, 1), (YB - RHS, -1)):
        for q in (-1, 1):
            weld(p, q * t.LT_AXLE_BEAM_W / 2, y, q * 16, u * 16)
    for y in (-t.LT_TLOCK_R, t.LT_TLOCK_R):
        w, l = t.LT_TLOCK_BLK_W, t.LT_TLOCK_BLK_L
        p.rect(-w / 2, y - l / 2, w, l, fc="#E8B0A8", zorder=9, ls=(0, (3, 2)))
        p.dv(508, 0, y, fmt_mm(t.LT_TLOCK_R), ref=0)
    for az, tag, c in ((180, "EXT", EXT), (0, "INT", INT)):
        a = [math.radians(az - 40 + q) for q in range(81)]
        p.line([(HR + 5) * math.cos(q) for q in a], [(HR + 5) * math.sin(q) for q in a], color=c, lw=4, zorder=8)
        p.text(200 * (1 if az == 0 else -1), 0, f"{tag}\nOPENING\n({D.OPEN}°)", color=c, bg=True)
    p.dh(XA, XB, 350, f"{fmt_mm(XB - XA)} CAGE (X)", above=False, ref=YA)
    p.dv(436, YA, YB, f"{fmt_mm(YB - YA)} (Yd)", ref=XA)
    p.dh(-t.LT_AXLE_BEAM_W / 2, t.LT_AXLE_BEAM_W / 2, 525, f"{fmt_stock(t.LT_AXLE_BEAM_W)} AXLE BEAM W (at drum axis X)", ref=YB)
    p.lead(XA + RHS / 2, YB - 12, 432, 542, f"CORNER POST + PERIMETER RAILS\n{fmt_tube(RHS, RHS, t.LT_FRAME_T)} RHS welded box", ha="right")
    a = math.radians(D.OPEN / 2)
    p.lead(t.LT_TIE_X1 - 6, 390, 622, 545, f"MULLION TIE (×{t.LT_TIE_N}: each mullion, top + bottom) — 1×1×1/8in Al angle,\n{fmt_mm(round(t.LT_TIE_L))} long, riveted to the cage rail, M{t.LT_HBAR_END_BOLT} to the mullion's L-clip\n— Sheet 9 Detail C", color="#8A6A20")
    p.lead(HR * math.cos(a), HR * math.sin(a), 622, 508, f"Al H-MULLION ({t.LT_HBAR_N} total, Eagle SGN-113 H-divider)\n— the arc panels slide into the H slots (no welded seam);\neach end tied to the cage rail — see Sheet 9")
    p.lead(t.LT_AXLE_BEAM_W / 2, 150, 535, 468, f"AXLE BEAM\n{fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T).replace(' (', chr(10) + '(')}\nSHS, carries central\nSKF 6215 at midspan", lbl_bg=True)
    # cut sections of the stock, off the solids
    s.title(760, 502, "FRAME MEMBER (RHS) + BEARING MOUNT PLATE — cut sections:", fs=7.6)
    q = s.view(712, 430, 54, 54, 1, XA - 1.6, YA - 1.6, shop="frame member")
    q.level(1200, only=("post",), fasteners=False)
    q.dh(XA, XA + RHS, 427, fmt_stock(RHS), above=False)
    q.dv(709, YA, YA + RHS, fmt_stock(RHS))
    s.text(739, 495, f"{fmt_tube(RHS, RHS, t.LT_FRAME_T)} RHS\nposts · rails · axle beams", ha="center", fs=6.4)
    s.text(739, 459, f"wall {t.LT_FRAME_T / 25.4:.3f}in\n({fmt_mm(t.LT_FRAME_T)})", ha="center", fs=6.2, color=C_DIM)
    q = s.view(774, 430, 82, 6, 1 / 3, -123, B1 - t.LT_BRG_PLATE_T - 1, shop="mount plate")
    q.cut(45, only=("plate-top",), fasteners=False)
    q.dh(-t.LT_BRG_PLATE_OD / 2, t.LT_BRG_PLATE_OD / 2, 426, fmt_dia(t.LT_BRG_PLATE_OD), above=False)
    s.text(815, 455, f"{fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)} STEEL\nbearing mount plate (×2) (1:3)\nwelded across the beam ·\nring/collar bolt to it", ha="center", fs=6.4)
    # detail L: the far block, on the axle-beam line
    s.title(680, 322, "DETAIL L — DRUM LOCK  (3:2 · section on the axle-beam line, seen from inside)")
    top, floor, R, bl, bt = t.LT_TLOCK_BLK_TOP, ZB + D.TB, t.LT_TLOCK_R, t.LT_TLOCK_BLK_L, t.LT_TLOCK_BLK_TOP
    keep = ("beam-bot", "skin", "foam-bot", "shell", "cap-bot", "rim-bot", "block", "ring-bot", "weld-ring-bot")
    for x, on in ((478, False), (684, True)):
        d = s.view(x, 108, 168, 207, 3 / 2, 294, B0 - 9)
        d.cut(90, only=keep)
        lock_cut(d, R, t.LT_TLOCK_TIP_RUN, t.LT_TLOCK_TRAVEL * on)
        for q in (-1, 1):
            weld(d, R + q * bl / 2, B0, q * t.LT_TLOCK_WELD, t.LT_TLOCK_WELD)
        right = d.x + (R + bl / 2 - d.x0) * 1.5
        if on:
            tip = t.LT_TLOCK_TIP_RUN - t.LT_TLOCK_TRAVEL
            d.dv(right + 9, tip, bt, f"{fmt_mm(t.LT_TLOCK_ENGAGE)} ENGAGED", right=True, ref=R, perpendicular=True, lbl_bg=True)
            d.dv(right - bl * 1.5 - 9, bt - t.LT_TLOCK_HOLE_DEPTH, bt, f"{fmt_dia(t.LT_TLOCK_HOLE_D)} × {fmt_mm(t.LT_TLOCK_HOLE_DEPTH)}", ref=R, perpendicular=True, lbl_bg=True)
        else:
            d.dv(right + 9, B0, bt, r1(bt - B0), right=True, ref=R, lbl_bg=True)
            d.dv(right + 26, bt, t.LT_TLOCK_TIP_RUN, f"{fmt_mm(t.LT_TLOCK_RUN_CLR)} CLEAR", right=True, ref=R, perpendicular=True, lbl_bg=True)
            d.dv(right + 9, floor, floor + t.LT_TLOCK_KNOB_TOP, f"{fmt_mm(t.LT_TLOCK_KNOB_TOP)} KNOB", right=True, ref=R, lbl_bg=True)
            d.dh(R - bl / 2, R + bl / 2, 105, fmt_stock(bl), above=False, ref=B0)
            d.lead(R - t.LT_TLOCK_KNOB_D / 2, floor + t.LT_TLOCK_KNOB_TOP - 5, 472, 304, f"RETRACTABLE SPRING PLUNGER (McMaster 97158A120) —\n{fmt_dia(t.LT_TLOCK_PIN_D)} pin, {fmt_mm(t.LT_TLOCK_TRAVEL)} travel, {fmt_dia(t.LT_TLOCK_KNOB_D)} knob; M16×1.5 × {fmt_mm(t.LT_TLOCK_THREAD_L)}\n"
                   f"thread through the {fmt_stock(D.TB)} cap, collar bedded in\nDP8010 on the cap top (light-tight); stainless, captive", ha="right")
            d.lead(R - bl / 2, B0 + 14, 472, 170, f"RECEIVER BLOCK ×2 — {fmt_stock(bl)} (Yd) × {fmt_stock(t.LT_TLOCK_BLK_W)} (X)\n× {fmt_mm(t.LT_TLOCK_BLK_H)}, 1 × 1-1/2in 1018 bar; {fmt_mm(t.LT_TLOCK_WELD)} fillet all\nround on the bottom-beam top, Yd {yd[0]} + {yd[1]}\n(R{fmt_mm(R)} each side of the hub)", ha="right")
            z = t.LT_TLOCK_TIP_RUN
            for r, up, words in ((-6.8, 32, "BODY — stainless, collar and thread in one piece"), (-4.1, 27, "SPRING — pushes the pin down"), (0, 9.5, "PIN — shouldered, on a stem fixed in the knob"),
                                 (-11, 50, "KNOB — lifts the pin; twist to rest it up")):
                d.lead(R + r, z + up, 472, z + up, words, ha="right", fs=6.2)
            d.lead(R - t.LT_TLOCK_THREAD / 2, floor - D.TB / 2, 472, 220, f"M16×1.5, {fmt_mm(D.TB)} of thread\nin the tapped cap", ha="right", fs=6.2)
            s.text(x + 84, 88, "Outline from the maker's drawing (97158A120). It shows no inside:\npin shoulder, stem, spring and bore are drawn TYPICAL.", fs=6.2, color=C_DIM, ha="center")
        s.text(x + 40, 99, f"LOCKED (every swing) — knob twisted out of the\nnotch, pin {fmt_mm(t.LT_TLOCK_ENGAGE)} into the block" if on else f"RUN — knob up in its rest notch, pin\n{fmt_mm(t.LT_TLOCK_RUN_CLR)} over the block; drum turns",
               fs=6.8, color=RED if on else "#2E6B3A", ha="center", bold=True)
    s.notes(N.sheet8(), N.sheet8b())
    return s


def plain_view(s, *a, **k):
    """A view along a container axis: the light trap's own views cut on planes through the drum axis."""
    s.VIEW = S.View
    v = s.view(*a, **k)
    del s.VIEW
    return v


def tie_detail(s, js):
    """Detail C: one mullion end tied to its cage rail, from above and in section on the M8."""
    T, L, bx, by, x0, x1, y1 = t.LT_TIE_T, t.LT_TIE_LEG, t.LT_TIE_BOLT_X, t.LT_TIE_BOLT_YD, t.LT_TIE_X0, t.LT_TIE_X1, t.LT_TIE_YD1
    zr, yr, k = Z0 + RHS, y1 - RHS / 2, 1.5
    j = next(j for j in js if j.name == "Mullion tie → cage rail" and j.through[0] == "tie-bot-in-far")
    only = ("tie-bot-in-far", "clip-bot-in-far", "mullion-in-far", "skin-far", "sill-in", j.through[1])
    s.title(622, 402, "DETAIL C — MULLION TIE + L-CLIP  (3:2 · bottom end, far interior mullion; the other 7 alike or mirrored)")
    p = plain_view(s, 424, 300, 398, 87, k, 489, 288, look="down")
    p.cut(zr + L + 6, only=only, beyond=True)
    p.hidden("clip-bot-in-far")
    s.text(418, 340, "PLAN", fs=6.6, color=C_DIM, ha="right")
    p.dh(y1, t.lt_tie_yd(x1), 394, f"{fmt_mm(round(t.LT_TIE_L))} LONG POINT", ref=x1)
    p.dh(y1, t.lt_tie_yd(x0), 288, f"{fmt_mm(round(t.LT_TIE_L_SHORT))} SHORT POINT", ref=x0, above=False)
    p.dh(yr, by, 296, f"{r1(yr - by)} M8 → RAIL CL", ref=(x0, bx))
    p.lead(*reversed([next(j for j in js if j.name == "L-clip → mullion" and j.through[0] == "clip-bot-in-far").at[q] for q in (0, 1)]), 792, 380, f"2× 97525A440 per clip, through clip +\nmullion + panel / band ({r1(t.LT_CLIP_STACK)})")
    d = plain_view(s, 424, 122, 398, 144, k, 489, 132, look="right")
    d.cut(bx, only=only, beyond=x1 - bx + 1, pull=t.LT_TIE_RIVET_DX / 2 + 0.1)
    s.text(418, 200, "SECTION\non the M8", fs=6.6, color=C_DIM, ha="right")
    d.dh(yr + t.LT_TIE_RIVET_DYD / 2, yr - t.LT_TIE_RIVET_DYD / 2, 262, fmt_mm(t.LT_TIE_RIVET_DYD), ref=zr + T)
    d.lead(380, zr + T / 2, 585, 268, f"MULLION TIE {fmt_shape(L, L, T)} 6061-T6,\nflat leg on the rail, upstand away from the drum", color="#8A6A20")
    d.lead(yr - t.LT_TIE_RIVET_DYD / 2 - 2, zr - 1, 530, 176, f"{t.LT_TIE_RIVETS}× 97525A425 per tie, tie + rail wall ({r1(T + t.LT_FRAME_T)}):\n{fmt_mm(t.LT_TIE_RIVET_DYD)} × {fmt_mm(t.LT_TIE_RIVET_DX)} pattern")
    d.lead(y1 - RHS + 1, zr - 30, 530, 148, "NEAR / FAR CAGE RAIL (Sheet 8)")
    d.lead(by + 14, zr - T, 640, 178, f"L-CLIP {fmt_mm(t.LT_HBAR_CLIP_L)} of the same angle, under the tie:\nM{t.LT_HBAR_END_BOLT}×20 + nyloc nut, a washer each side", ha="left")
    return p, d


def sheet9(parts, js):
    s = Sheet(9, "HOUSING → FRAME ATTACHMENT (OUTER-SKIN FIXING)", "SECTION A–A 5:2 · DETAIL B 5:2 · DETAIL C 3:2 · HOUSING PLAN 1:6 · ALL DIMS IN mm", parts, js, size=(863.6, 558.8))
    ring, mul = s.joint("Housing panel → rivet ring"), s.joint("Mullion → housing panel")
    s.move(dy=120)
    v = s.view(75, 250, 165, 142, 2.5, 344, B1 - 41)
    s.title(165, 405, "SECTION A–A  (housing skin → rolled RIVET RING · on the axle-beam radius · 5:2)")
    v.cut(90, only=("beam-top", "skin", "ring-top", "weld-ring-top"))
    zr, L, T, W = t.LT_HOUSING_RIVET_Z_TOP, t.LT_HOUSING_RING_LEG, t.LT_HOUSING_RING_T, t.LT_HOUSING_RING_WELD
    v.dv(236, zr, B1, f"{r1(B1 - zr)} RIVET ROW\n(below the beam face)", right=True, ref=(HR, HR))
    v.dv(174, B1 - L, B1, f"{fmt_stock(L)} LEG", ref=(HB - T, HB - T))
    v.dh(HB - L, HB, 262, f"{fmt_stock(L)} LEG", above=False, ref=(B1 - T, B1 - L), lbl_bg=True)
    v.dv(126, B1 - T, B1, fmt_stock(T), perpendicular=True, ref=HB - L)
    v.dh(HB, HR, 246, f"{fmt_mm(t.LT_HOUSING_T)} (3/16in) SKIN", above=False, ref=B1 - 41)
    v.lead(352, B1 + 1.5, 66, 398, f"TOP AXLE BEAM\n{fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T)}\nSHS (Sheet 8) — runs radially\nthrough the skin notch (EPDM\nlight-seal, note 2)", ha="right")
    v.lead(HB - L + 4, B1 - T, 66, 330, f"RIVET RING\n{fmt_in(L)}×{fmt_in(L)}×{fmt_in(T)} A36\nangle, rolled LEG-IN,\nheel R{fmt_num(t.LT_HOUSING_RING_R)}", ha="right")
    v.lead(HB - L - 1.2, B1 - 1, 66, 354, f"{fmt_mm(W)} FILLET flat leg →\nbeam, both beam sides + toe", ha="right", color=WELD)
    v.lead(HR + 1, zr, 262, 318, f"{fmt_in(t.LT_RIVET_D)} SS BLIND RIVET 97525A435\n@ {N.RING_PITCH} thru skin + ring leg\n(grip {r1(ring.grip)}) · set from outside\n(turned {fmt_num(round(100 / t.LT_HOUSING_RIVETS_PER_ARC / 2, 1))}° into this cut)")
    v.lead(HR, B1 - 34, 262, 284, f"FIXED HOUSING SKIN {fmt_mm(t.LT_HOUSING_T)} (3/16in) UV-HDPE —\nnotched here; beside the notch it runs on up\nto the beam top face (Sheet 2)")
    s.text(155, 236, f"(bottom end mirrored: the ring sits ON the bottom beam, rivet row {r1(t.LT_HOUSING_RIVET_Z_BOT - B0)} above it)", fs=6.2, color=C_DIM, ha="center")
    s.scale_bar(12, 256, 20, 2.5, "20 mm  (SECTION 5:2)")
    zm = max(j.at[2] for j in js if j.name == mul.name)
    Rc, g, fo = HR - t.LT_HOUSING_T / 2, t.LT_HBAR_LEG, t.LT_HBAR_FACE_R
    s.move(180, 112)
    d = s.view(318, 322, 190, 60, 2.5, -48, Rc - 12)
    s.title(413, 410, "DETAIL B — OPENING-EDGE H-MULLION  (plan · 5:2)")
    d.level(zm, only=("skin", "header", "mullion"), page=90 - D.OPEN / 2)
    d.dh(-g, g, 318, f"{r1(2 * g)} (1-3/8in) H-BAR", above=False, ref=fo - t.LT_HBAR_D)
    d.dh(-t.LT_HBAR_RIVET_U, 0, 328, f"{r1(t.LT_HBAR_RIVET_U)} RIVET → CL", above=False, ref=fo - t.LT_HBAR_D)
    d.dv(526, fo - t.LT_HBAR_D, fo, r1(t.LT_HBAR_D), right=True, ref=g)
    d.dv(514, Rc - t.LT_HBAR_SLOT / 2, Rc + t.LT_HBAR_SLOT / 2, f"{r1(t.LT_HBAR_SLOT)} SLOT", right=True, ref=g)
    d.lead(-14, fo, 318, 404, f"Al H-MULLION (Eagle SGN-113 H-divider) — the arc PANEL edge slides into this slot;\n97525A430 right through flange + panel + flange @ {fmt_mm(t.LT_HBAR_RIVET_PITCH)} (ends → Detail C)")
    d.lead(12, fo - t.LT_HBAR_D, 455, 311, "opposite slot = the OPENING lip;\nthe sill / header BAND edge slides\nin here at top + bottom")
    s.text(320, 334, "arc panel", fs=6.2, color=C_DIM)
    s.move()
    tie_detail(s, js)
    s.move(-262, 30)
    p = s.view(375, 108, 144, 144, 1 / 6, -432, -432, hatch=False)
    s.title(447, 267, "HOUSING PLAN — 1:6  (at the top rivet row)")
    p.level(zr, only=("skin", "mullion", "ring-top"), fasteners=False)
    lo, hi = K.bounds(s.by["beam-top"].solid)
    for y0, y1 in ((lo[1], -HR + 45), (HR - 45, hi[1])):
        p.rect(lo[0], y0, hi[0] - lo[0], y1 - y0, fc=D.ST, zorder=3)
    for j in js:
        if j.name == ring.name and j.at[2] > 1000:
            p.circle(*j.at[:2], 8, fill=True, fc=WELD, ec=WELD, zorder=9)
    for az, tag, c in ((180, "EXT", EXT), (0, "INT", INT)):
        p.text(320 * (1 if az == 0 else -1), 0, f"{tag}\nOPENING\n(no rim)", color=c, fs=6.2)
    p.text(0, 0, f"{fmt_dia(t.DRUM_D)}\nHOUSING\n({t.LT_HOUSING_ARC}° rim, 2 arcs)", color=C_DIM)
    e = math.radians(90 + t.LT_HOUSING_RING_ARC / 2 - 2)
    rr = HB - L / 2
    p.lead(rr * math.cos(e), rr * math.sin(e), 366, 258, f"RIVET RING — {t.LT_HOUSING_RING_N} segments × {t.LT_HOUSING_RING_ARC:.1f}°\n(ends {fmt_mm(t.LT_HOUSING_RING_END_CLR)} clear of the H-mullion flange)", ha="right")
    p.lead(t.LT_AXLE_BEAM_W / 2, 410, 484, 258, "AXLE BEAM\n(ring welded under it)")
    s.text(447, 104, f"RIVET PATTERN — {t.LT_HOUSING_RIVET_N}× {fmt_in(t.LT_RIVET_D)} per edge @ {N.RING_PITCH}\n(top + bottom · {2 * t.LT_HOUSING_RIVET_N} rivets total)", ha="center", fs=6.8)
    s.notes(N.sheet9())
    return s


def sheet10(parts, js):
    s = Sheet(10, "COMBINED TOP-END ASSEMBLY (INNER + OUTER LAP JOINTS)", "HALF-SECTION 1:2 · DETAILS A/B → SHEETS 4 & 9 · ALL DIMS IN mm", parts, js)
    v = s.view(130, 208, 256, 152, 1 / 2, -14, H - 170)
    s.title(258, 421, "TOP-END ASSEMBLY  (radial half-section on the axle-beam radius — 1:2)")
    v.cut(90, skip=("post", "notch"))
    v.cl(0, H - 165, 0, Z1 + 12)
    s.text(140, 366, "DRUM\nAXIS", fs=6.2, color=C_CL)
    shell, ring, cap = s.joint("Shell → rim angle"), s.joint("Housing panel → rivet ring"), s.joint("Cap → stub flange")
    za, zb = H - TT - t.LT_LAP_H / 2, t.LT_HOUSING_RIVET_Z_TOP
    rail = YB - RHS
    for x, z, q in ((D.CR, za, "A"), (HB - 12, B1 - 10, "B")):
        v.circle(x, z, 22, ec=C_DIM, ls=(0, (4, 3)), zorder=14)
        v.lead(x - 18, z - 6 if q == "A" else z, v.x + (x - 78 - v.x0) / 2, v.y + (z - (20 if q == "A" else 6) - v.z0) / 2, q, fs=11, color=C_DIM, ha="center")
    v.dv(118, H + t.LT_STUB_FLANGE_T, H + t.LT_STUB_FLANGE_T + t.LT_STUB_SHAFT_L, f"{fmt_mm(t.LT_STUB_SHAFT_L)} STUB ({fmt_dia(t.LT_BRG_BORE)})", ref=0, perpendicular=True)
    v.dh(0, D.CR, 262, f"{fmt_dia(t.LT_CAP_OD)} CAP (radius)", above=False, ref=H - TT)
    v.dh(0, D.OR, 202, f"R{D.OR} — A: rotating drum rail (Ø{2 * D.OR})", above=False, ref=(H - 165, H - 170))
    v.dh(0, HR, 190, f"R{HR} — B: fixed housing rail ({fmt_dia(t.DRUM_D)})", above=False, ref=(H - 165, H - 170))
    v.dv(392, za, zb, f"{r1(zb - za)} A→B RISE", right=True, ref=(D.OR, HR))
    v.dh(HR, rail, 252, r1(rail - HR), ref=(H - 80, B1))
    v.lead((HR + rail) / 2, H - 82, 404, 236, "fixed housing outer skin → cage rail\n(the corner posts stand off this cut)", color=C_DIM)
    v.text(205, H - 45, "◄ ROTATES WITH DRUM", color=INT, bold=True, fs=7)
    s.text(300, 375, "FIXED (FRAME + HOUSING) ►", fs=7, color=EXT, bold=True, ha="center")
    v.lead(t.LT_RETAINER_OD / 2 - 6, H + 47, 112, 412, f"UPPER BEARING HELD: drum-side\nDIN 471 circlip + {fmt_dia(t.LT_RETAINER_OD)}×{fmt_mm(t.LT_RETAINER_T)}\nEND-RETAINER (M10 hex head into\nthe shaft end) in the plate's {fmt_dia(t.LT_BRG_PLATE_BORE_UP)}\nhole, {fmt_mm(t.LT_RETAINER_CLR)} under the beam\n"
           "STUB + FLANGE TURNED FROM\nONE PIECE", ha="right")
    v.lead(cap.at[1] if abs(cap.at[1]) > 1 else t.LT_STUB_FLANGE_PCD / 2, H - TT, 150, 252, f"CAP → FLANGE {N.FL_BOLTS}\nCOUNTERSUNK into TAPPED\nflange (no nut)")
    v.lead(25, H + 6, 112, 318, f"Al CAP + BOLTED\nSTUB HUB ({N.FL_BOLTS})", ha="right")
    v.lead(51, H + 32, 140, 401, "SKF 6215-2RS1 C3 upper bearing\nin hard-anodized Al ring, bolted\nto the axle beam (Sheet 5)")
    v.lead(t.LT_RING_BOLT_PCD / 2, B1 - 5, 212, 401, f"Al RING → MOUNT PLATE\n{N.RING_SCREWS} flat head TAPPED ({fmt_dia(t.LT_BRG_PLATE_OD)}\n× {fmt_stock(t.LT_BRG_PLATE_T)} steel, welded to the beam)")
    g, T = t.LT_HOUSING_RING_LEG, t.LT_HOUSING_RING_T
    v.lead(HB - g * 0.3, B1 - 2, 300, 401, f"RIVET RING {fmt_in(g)}×{fmt_in(g)}×{fmt_in(T)} steel angle, welded under the beam;\nskin rivets to its leg (row just off-section) · skin NOTCHED round\nthe beam (EPDM LIGHT-SEAL) · Sheet 9")
    v.lead(rail - 8, B1 + 48, 404, 380, f"AXLE BEAM {fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T)} steel SHS — carries the\ncentral bearing + the fixed housing;\nswing-panel weldment (Sheet 8)")
    v.lead(YB, B1 + 20, 404, 352, f"CAGE RAIL {fmt_tube(RHS, RHS, t.LT_FRAME_T)} SHS\ntakes the beam end · welded between the CORNER\nPOSTS ({fmt_tube(RHS, RHS, t.LT_FRAME_T)} SHS, off this cut),\nwelded to the panel rails (Sheet 8)")
    v.lead((D.OR + HB) / 2, H - 55, 404, 274, f"RUNNING GAP {fmt_mm(t.LT_RUN_GAP)} — {t.LT_WIPER_N}× 74405T126 strip brushes in\n8813T426 holders FLANGE-RIVETED to the ROTATING\ndrum OD, bristles wiping the fixed bore\n(Sheets 4/7)")
    v.lead(HR, H - 150, 404, 214, f"FIXED HOUSING {fmt_dia(t.DRUM_D)} (outer skin)\nrotating drum Ø{2 * D.OR} inside")
    s.scale_bar(30, 206, 100, 1 / 2, "100 mm  (scale bar)")
    s.notes(N.sheet10())
    return s


def sheet11(parts, js):
    s = Sheet(11, "PULL-HANDLE MOUNT — STILE → CAP PLUG JOINT + HANDLE ARRANGEMENT", "VIEW A 2:1 · VIEW B 1:2 · VIEW C 3:2 · ALL DIMS IN mm", parts, js)
    S, w, PH = t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_T, t.LT_HANDLE_STILE_PLUG_H
    c = D.IR - S / 2
    a = s.view(90, 220, 112, 166, 2, c - 32, H - 75, title="VIEW A — STILE → CAP PLUG JOINT  (section · 2:1)")
    a.cut(0, only=("cap-top", "stile", "plug-top", "shell"))
    a.dv(86, H - TT, H, fmt_stock(TT), perpendicular=True)
    a.dh(c - S / 2, c + S / 2, 206, fmt_stock(S), above=False, ref=H - 75)
    a.dv(208, H - TT - PH, H - TT, fmt_mm(PH), right=True, ref=(c + S / 2, c + S / 2))
    a.dh(c - S / 2 + w, c + S / 2 - w, 236, r1(S - 2 * w), above=False, ref=H - TT - PH, lbl_bg=True)
    a.lead(D.CR - 1, H - 5, 222, 354, f"TOP CAP — {fmt_stock(TT)} 6061-T6 Al", color=C_DIM)
    a.lead(c + 5, H - 1, 222, 376, f"M10×{t.LT_STILE_SCREW_L} COUNTERSUNK SCREW — driven from the cap's\nOUTSIDE face (wrench-accessible), THROUGH the cap into\nthe plug, BLIND-tapped {t.LT_STILE_TAP_DEPTH}mm (solid floor); sealed (DP8010)")
    a.lead(c + 10, H - TT - 40, 222, 300, f"SOLID STEEL PLUG (TAPPED, ~{fmt_num(round(S - 2 * w, 1))}×{fmt_num(round(S - 2 * w, 1))}×{PH}mm) fills the\nopen {fmt_tube(S, S, w)} RHS\nend + carries the cap-bolt thread. Load path:\nhandle → tube → set screws → plug → cap bolt → cap")
    a.lead(D.OR - .5, H - 70, 222, 262, "DRUM SHELL (HDPE) — no fastener pierces it here", color=C_DIM)
    a.lead(c - S / 2, H - TT - 16, 72, 345, "2× M6 FLAT-TIP\nSET SCREWS thru\nwall on its CL →\nØ5 spot in plug\n(anti-rotation)", ha="right")
    top = H - TT
    for q in sorted({round(j.at[2], 2) for j in js if "stile" in j.through and "plug-top" in (*j.through, j.into) and abs(j.d[2]) < 0.1}, reverse=True):
        a.dv(86, q, top, r1(top - q), ref=c - S / 2)
        top = q
    s.given["stile", 1] = s.given["plug-top", 1] = {0}
    a.lead(c - S / 2, H - 70, 78, 250, f"STILE — 1½ × 1½ ×\n0.120in ({fmt_num(S)} × {fmt_num(S)}\n× {fmt_mm(w)}) steel RHS\n(spans cap → cap,\n{t.LT_HANDLE_STILE_L}mm)", ha="right")
    zc, HL = t.LT_DRUM_HANDLE_Z, t.HP_PULL_HANDLE_L
    lo, hi = K.bounds(s.by["handle"].solid)
    b = s.view(382, 170, 70, 225, 1 / 2, c - 90, zc - 225, title="VIEW B — HANDLE ARRANGEMENT  (section on the stile · 1:2)")
    b.cut(0, only=("stile", "handle"))
    b.dv(372, lo[2], hi[2], f"{fmt_stock(HL)} HANDLE", ref=hi[0])
    b.dh(lo[0], hi[0], 186, f"{fmt_stock(t.HP_PULL_HANDLE_STANDOFF)} STANDOFF", above=False, ref=(zc - 90, lo[2]), shift=-8)
    b.lead(lo[0] + 6, zc + 60, 462, 330, f"McMaster 1871A65 — Ø{fmt_in(t.HP_PULL_HANDLE_BAR_D)} bent\nrod, flat end tabs; 4× M6 × {fmt_mm(t.HP_PULL_HANDLE_SCREW_L)}\nscrews (2 per tab) into RIVET-NUTS\nin the 0.120in RHS wall")
    nuts = sorted({round(p[2], 2) for p, r in K.holes(s.by["stile"].solid, 0) if r > 4})
    for p, q in zip(nuts, nuts[1:]):
        b.dv(456, p, q, r1(q - p), right=True, ref=c + S / 2)
    foot = K.bounds(s.by["stile"].solid)[0][2]
    s.text(460, 190, f"lowest rivet-nut {r1(nuts[0] - foot)}\nfrom the stile's lower end;\nall 4 on its centerline", fs=6.2)
    s.given["stile", 2] = set(nuts)
    zt = zc + HL / 2 - t.HP_PULL_HANDLE_FOOT_H / 2
    d = s.view(462, 210, 78, 84, 1.5, c - S / 2 - 22, zt - 28, title="VIEW C — TAB + RIVET-NUTS  (3:2)")
    d.cut(0, only=("stile", "handle"))
    s.text(501, 206, f"RIVET-NUT 95105A183 set in the {fmt_mm(w)} wall,\n{fmt_dia(t.HP_RIVNUT_DRILL_D)} drill; tab seats on its flange", ha="center", fs=6.2)
    s.notes(N.sheet11())
    return s


def sheet12(parts, js):
    s = Sheet(12, "SEAL DETAIL — TOP-END FOAM SEAL (enlarged)", "SECTION 2:1 · ALL DIMS IN mm", parts, js)
    az = D.wiper_degs()[2]
    v = s.view(175, 150, 170, 230, 2, 330, H - 90)
    s.title(262, 402, "TOP-END LIGHT PATH  (axial section through a brush · 2:1)\ngap CLOSED at the top by a foam seal on the housing bore · bottom identical")
    v.cut(az, only=("shell", "cap-top", "rim-top", "skin", "foam-top", "holder-2", "brush-2"))
    f0 = H - t.LT_END_SEAL_W
    v.line([HB, HB], [f0, H], color=GLUE, lw=3.2, zorder=10)
    v.line([D.OR, D.OR], [f0, H], color="#D33", lw=2, ls=(0, (2, 2)), zorder=11)
    m = (D.OR + HB) / 2
    ray(v, m, H - 88, m, f0 - 1)
    mark(v, m, f0 + 4, "#D33")
    v.dh(D.OR, HB, 142, f"{fmt_mm(t.LT_RUN_GAP)} GAP", above=False, ref=H - 90)
    v.dv(360, f0, H, f"{fmt_stock(t.LT_END_SEAL_W)} FOAM", right=True, ref=HB)
    v.lead(m + 4, H - 6, 378, 372, f"FOAM END SEAL — {fmt_in(t.LT_END_SEAL_T)} black EPDM foam (8694K97, slit\nto {fmt_in(t.LT_END_SEAL_W)} wide), PSA-BONDED to the fixed housing\nbore (brown) + silicone bead; compressed by the rotating\ndrum OD (red)")
    v.lead(340, H - 3, 165, 350, "DRUM CAP (rotating)", ha="right", color=C_DIM)
    v.lead(D.IR, H - 60, 165, 215, "DRUM SHELL (rotating)", ha="right", color=C_DIM)
    v.lead(HR, H - 70, 378, 200, "HOUSING (fixed)", color=C_DIM)
    v.lead(HB - 3, H - 50, 378, 240, f"BRUSH + {fmt_mm(t.LT_RUN_GAP)} gap\n(circumferential seal)", color=C_DIM)
    s.text(285, 132, "daylight ↑ the gap → BLOCKED at the end seal", ha="center", fs=7)
    s.scale_bar(180, 137, 20, 2, "20 mm  (2:1)")
    s.notes(N.sheet12())
    return s


def sheet13(parts, js):
    s = Sheet(13, "CUT LIST — CAGE · AXLE BEAMS · RIVET RING · H-MULLIONS · CHANNELS · ANGLES", "TABLE · ALL DIMS IN mm", parts, js)

    def got(start, axis=None):
        """Quantity and cut length of a stock member, measured on its solids."""
        ps = [p for p in parts if p.key.startswith(start)]
        cuts = {round(max(b - a for a, b in zip(*K.bounds(p.blank))) if axis is None else K.bounds(p.blank)[1][axis] - K.bounds(p.blank)[0][axis], 1) for p in ps}
        if len(cuts) != 1:
            raise RuntimeError(f"{start}: cut lengths differ {cuts}")
        return str(len(ps)), cuts.pop()
    row = lambda name, stock, start, note, axis=None: (name, stock, got(start, axis)[0], fmt_mm(round(got(start, axis)[1], 1 if start == "block" else 0)), note)
    n = lambda start: str(sum(p.key.startswith(start) for p in parts))
    sq, al = f"{fmt_tube(RHS, RHS, t.LT_FRAME_T)} SHS", "1×1×1/8in 6061-T6 angle"
    rows = [
        ("STEEL — welded cage (part of the swing-panel weldment)",),
        row("Corner post", sq, "post", f"full height Z{Z0}–{Z1}mm"),
        ("Back post foot cap", f"{fmt_stock(t.HP_TUBE_CAP_T)} A36 sheet, {fmt_stock(RHS)} square", n("foot"), "—", "welded all round over the open foot (light)"),
        row("Rail, along X (top + bottom, near + far)", sq, "rail-x", "butts between the posts"),
        row("Rail, along Yd (top + bottom, front + back)", sq, "rail-y", "butts between the posts"),
        row("Top axle beam (drum axis)", f"{fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T)} SHS", "beam-top", "butts between the X rails"),
        row("Bottom axle beam (drum axis)", f"{fmt_tube(t.LT_AXLE_BEAM_W, t.LT_BBEAM_H, t.LT_AXLE_BEAM_T)} RHS", "beam-bot", "butts between the X rails"),
        ("Bearing mount plate", f"{fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)} A36 disc", n("plate-"), "—", "welded across each axle beam (Sheets 5–6)"),
        ("Housing rivet-ring segment", "1×1×1/8in A36 angle", str(sum(p.reg == "ll-housing-ring" for p in parts)), f"{fmt_mm(round(math.radians(t.LT_HOUSING_RING_ARC) * HB))} arc", f"rolled leg-in, heel R{fmt_num(t.LT_HOUSING_RING_R)}, {t.LT_HOUSING_RING_ARC:.1f}° each (Sheet 9)"),
        row("Handle stile (inside the drum)", f"{fmt_tube(t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_T)} mild-steel RHS", "stile", "cap inner face → cap inner face; tapped plug each end (Sheet 1)"),
        row("Drum-lock receiver block", "1 × 1-1/2in 1018 flat bar", "block", f"bottom axle beam, Yd {t.LT_TLOCK_YD[0]} + {t.LT_TLOCK_YD[1]} (Sheet 8 Detail L)", 2),
        ("ALUMINUM",),
        row("H-mullion (opening edge)", "Eagle SGN-113 H-divider", "mullion", "arc panel in one slot, band in the other (Sheet 9 Detail B)"),
        row("Mullion tie", al, "tie", f"one end mitered {D.OPEN // 2}° (short point {fmt_mm(round(t.LT_TIE_L_SHORT))}); Sheet 9 Detail C, Sheet 14"),
        ("H-mullion L-clip", al, n("clip-"), fmt_mm(t.LT_HBAR_CLIP_L), "ties + clips come from one 8 ft stick (Sheets 9, 14)"),
        row("Drum opening-edge channel", f"{fmt_shape(t.LT_DRUM_CHAN_W, t.LT_DRUM_CHAN_LEG, t.LT_DRUM_CHAN_T)} U-channel 9001K428", "chan", f"inner leg cut back {fmt_mm(t.LT_DRUM_CHAN_COPE)} each end; riveted @{fmt_mm(t.LT_DRUM_CHAN_RIVET_PITCH)} (Sheets 3, 14)"),
        row("Channel filler strip", f"{fmt_in(t.LT_DRUM_FILL_T)[:-2]} × {fmt_in(t.LT_DRUM_FILL_W)} 6061 bar 8975K111", "filler", "in the channel slot, shell bore side (Sheet 3 DETAIL)"),
        ("Drum rim angle", "1 × 1 × ⅛in 6061-T6 angle", n("rim-"), f"{fmt_mm(round(t.LT_RIM_SEG_L))} arc", f"2 rings at R{fmt_num(D.CR)}, each cut in 2 at the stile (Sheet 4)"),
    ]
    s.text(20, 418, "LIGHT-TRAP CUT LIST — STOCK MEMBERS (one light trap)", fs=11, bold=True)
    y = s.table(20, 398, (0, 130, 268, 286, 326), ("PART", "STOCK", "QTY", "CUT", "NOTE"), rows, pitch=9.6, fs=7.4)
    s.text(20, y - 9, "Quantities and straight cut lengths are measured on the solids.", fs=6.6, color=C_DIM)
    s.notes(N.sheet13())
    return s


def housing_ties(s):
    """The mullion tie, its L-clip, and the lower end of the opening-edge channel and its filler strip: each turned square to the page."""
    P = {q.key: q for q in s.parts}
    end = -D.wiper_degs()[-1]
    for key, name, turn, off in (("clip-bot-in-far", "clip", -D.OPEN / 2, 0), ("chan-a", "channel", end, -D.EDGE_IN), ("filler-a", "filler", end, -D.EDGE_IN)):
        s.by[name] = replace(P[key], key=name, solid=K.shift(K.spin(P[key].solid, turn), (0, off, 0)))
    s.parts = [*s.parts, *(s.by[k] for k in ("clip", "channel", "filler"))]
    T, L, x, y, rivet = t.LT_TIE_T, t.LT_TIE_LEG, 582, 352, fmt_dia(t.LT_RIVET_HOLE)
    v = small(s, x, y, 1, "tie-bot-in-far", "down", f"MULLION TIE — {t.LT_TIE_N} OFF: 4 AS DRAWN, 4 MIRROR IMAGE", f"{fmt_shape(L, L, T)} 6061-T6 angle · flat leg from above · {rivet} rivet holes, {fmt_dia(9)} for the M8", up=False, under=20)
    a, b = t.lt_tie_yd(t.LT_TIE_X1), t.LT_TIE_YD1
    v.dh(b, t.lt_tie_yd(t.LT_TIE_X0), y - 13, f"{r1(t.LT_TIE_L_SHORT)} to the short point", ref=t.LT_TIE_X0, above=False)
    v.dv(x - 6, t.LT_TIE_X0, t.LT_TIE_BOLT_X - t.LT_TIE_RIVET_DX / 2, r1(t.LT_TIE_BOLT_X - t.LT_TIE_RIVET_DX / 2 - t.LT_TIE_X0), ref=b, perpendicular=True)
    v.dv(x + b - a + 8, t.LT_TIE_X0, t.LT_TIE_BOLT_X, f"{r1(t.LT_TIE_BOLT_X - t.LT_TIE_X0)} M8", right=True, ref=t.LT_TIE_BOLT_YD, perpendicular=True)
    v.dv(x + 60, t.LT_TIE_BOLT_X - t.LT_TIE_RIVET_DX / 2, t.LT_TIE_BOLT_X + t.LT_TIE_RIVET_DX / 2, f"{r1(t.LT_TIE_RIVET_DX)} PITCH", right=True, ref=b - RHS / 2 - t.LT_TIE_RIVET_DYD / 2, perpendicular=True)
    y = 262
    e = plain_view(s, x - 1, y - 1, L + 2, L + 2, 1, t.LT_TIE_X0 - 1, Z0 + RHS - 1, look="far")
    e.cut(b - 5, only=("tie-bot-in-far",), fasteners=False)
    e.dh(t.LT_TIE_X0, t.LT_TIE_X1, y - 6, r1(L), ref=Z0 + RHS, above=False)
    e.dv(x + L + 6, Z0 + RHS, Z0 + RHS + L, r1(L), ref=t.LT_TIE_X1, right=True)
    e.dv(x - 6, Z0 + RHS, Z0 + RHS + T, r1(T), ref=t.LT_TIE_X0, perpendicular=True)
    s.title(x + L / 2, y + L + 4, "TIE — SECTION", fs=7)
    small(s, 665, y, 1, "clip", "top", f"L-CLIP — {2 * t.LT_HBAR_N} OFF, flat leg", f"{fmt_mm(t.LT_HBAR_CLIP_L)} of the same angle · {fmt_dia(9)}")
    small(s, 770, y, 1, "clip", "left", "L-CLIP — leg on the mullion", f"2× {rivet}")
    # the lower ends at full size, broken above the first rivet
    y, tall, C, R, F = 116, 100, t.LT_DRUM_CHAN_T, t.LT_DRUM_CHAN_RIVET_IN, t.LT_DRUM_FILL_W
    end, pitch = t.LT_DRUM_CHAN_RIVET_END, f"{t.LT_DRUM_CHAN_RIVET_N}× {rivet}\n@ {fmt_mm(t.LT_DRUM_CHAN_RIVET_PITCH)}"
    zs = [z for z in D.chan_zs() if z < ZB + tall]
    o = plain_view(s, 598, y, t.LT_DRUM_CHAN_W + 2, tall, 1, -t.LT_DRUM_CHAN_LAP - 1, ZB - 1, None, look="left")
    i = plain_view(s, 700, y, t.LT_DRUM_CHAN_W + 2, tall, 1, t.LT_DRUM_CHAN_R_IN - 1, ZB - 1, None, look="far")
    w = plain_view(s, 790, y, F + 2, tall, 1, -F - 1, ZB + t.LT_DRUM_CHAN_COPE - 1, None, look="left")
    for q, key in ((o, "channel"), (i, "channel"), (w, "filler")):
        q.see([key], fasteners=False)
        lo, hi = K.bounds(s.by[key].solid)
        h = q.look[0]
        q.breaks([[(lo[h], lo[2]), (hi[h], lo[2]), (hi[h], hi[2]), (lo[h], hi[2])]], 6)
    for q, bottom in ((o, ZB), (w, ZB + t.LT_DRUM_CHAN_COPE)):
        for z in zs:
            q.circle(-R, z, t.LT_RIVET_HOLE / 2, fc="white", ec=C_OUT, lw=0.8, zorder=9)
            q.dv(q.x - 6, bottom, z, r1(end - (bottom - ZB)), ref=-R)
    o.dh(-R, C, y - 6, r1(R + C), ref=(zs[0], ZB), above=False)
    o.dh(-t.LT_DRUM_CHAN_LAP, C, y - 13, r1(t.LT_DRUM_CHAN_LEG), ref=ZB, above=False)
    w.dh(-F, -R, y - 6, r1(F - R), ref=(ZB + t.LT_DRUM_CHAN_COPE, zs[0]), above=False, shift=-3)
    w.dh(-F, 0, y - 13, r1(F), ref=ZB + t.LT_DRUM_CHAN_COPE, above=False)
    i.dv(694, ZB, ZB + t.LT_DRUM_CHAN_COPE, f"{r1(t.LT_DRUM_CHAN_COPE)} COPE", ref=D.IR)
    i.dh(D.IR, t.LT_DRUM_CHAN_R_OUT, y - 6, r1(t.LT_DRUM_CHAN_R_OUT - D.IR), ref=ZB, above=False)
    i.dh(t.LT_DRUM_CHAN_R_IN, t.LT_DRUM_CHAN_R_OUT, y - 13, r1(t.LT_DRUM_CHAN_W), ref=ZB + t.LT_DRUM_CHAN_COPE, above=False)
    for x, name, sub in ((606, f"CHANNEL — {t.LT_DRUM_CHAN_N} OFF", "outer leg, lower end"), (708, "CHANNEL — INTO THE SLOT", "inner leg cut back, both ends"), (797, "FILLER STRIP — 2 OFF", "lower end")):
        s.title(x, y + tall + 7, name, fs=7)
        s.text(x, y + tall + 3, sub, fs=5.8, ha="center", va="bottom")
    for q, x in ((o, 622), (w, 811)):
        s.text(x, y + 60, pitch, fs=5.8)
    for key, z0 in (("channel", ZB), ("filler", ZB + t.LT_DRUM_CHAN_COPE)):
        s.given[key, 2] = set(D.chan_zs())


def sheet14(parts, js):
    s = Sheet(14, "SMALL PARTS — RECEIVER BLOCK · HANDLE STILE · END PLUGS · END-RETAINER PLATE · MULLION TIE · L-CLIP · CHANNEL", "1:1 · STILE 1:7", parts, js, size=(863.6, 431.8))
    s.MONO = True
    S, w, PH, y = t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_T, t.LT_HANDLE_STILE_PLUG_H, 110
    # stile
    k, x = 1 / 7, 60
    lo, hi = K.bounds(s.by["stile"].solid)
    v = face(s, x, y, k, "stile", "right", None, side=9)
    s.title(x + 34, y + (hi[2] - lo[2]) * k + 9, "HANDLE STILE — 1 OFF  (1:7)", fs=7.6)
    s.text(x + 34, y + (hi[2] - lo[2]) * k + 5, f"{fmt_tube(S, S, w)} steel tube · the drilled face", fs=5.8, ha="center", va="bottom")
    at = sorted({(round(c[2], 1), r) for c, r in K.holes(s.by["stile"].solid, 0)})
    rows = []
    for n, (z, r) in enumerate(at, 1):
        v.circle(0, z, r, fc="white", ec=C_OUT, lw=0.8, zorder=9)
        v.lead(-r, z, x + 16, y + (z - lo[2]) * k + (-2.4 if n % 2 else 2.4), str(n), fs=6)
        rows.append([str(n), "M6 tapped" if r < 4 else fmt_dia(t.HP_RIVNUT_DRILL_D), mm(z - lo[2]), mm(hi[2] - z), "plug set screw" if r < 4 else "handle rivet-nut"])
    s.given["stile", 1] = {0}
    s.given["stile", 2] = {z for z, _ in at}
    s.table(98, 330, [0, 12, 34, 60, 86], ["HOLE", "DRILL", "FROM LOWER END", "FROM UPPER END", "FOR"], rows, pitch=6, fs=5.8, w=118)
    s.text(98, 272, f"All eight on the face's center line, {mm(S / 2)} from each side, through this\nwall only. Deburr inside: the plugs slide in.", fs=5.8, va="top")
    # plug
    lo, hi = K.bounds(s.by["plug-bot"].solid)
    a, x = S - 2 * w, 262
    small(s, x, y, 1, "plug-bot", "right", "END PLUG — 2 OFF", "steel · side with the spots", sizes=False)
    v = s.view(x + 62, y - 1, a + 2, PH + 2, 1, lo[0] - 1, lo[2] - 1, None)
    v.cut(0, only=("plug-bot",), fasteners=False)
    c = (lo[0] + hi[0]) / 2
    v.thread((c, lo[2]), (c, lo[2] + t.LT_STILE_TAP_DEPTH), 10, hole=True)
    v.dv(x + 62 + a + 8, lo[2], hi[2], mm(PH), ref=hi[0], right=True)
    v.dv(x + 58, lo[2], lo[2] + t.LT_STILE_TAP_DEPTH, f"M10 × {fmt_mm(t.LT_STILE_TAP_DEPTH)}", ref=lo[0])
    v.dh(lo[0], lo[0] + 5, y - 6, "5mm", ref=lo[2], above=False)
    s.title(x + 63 + a / 2, y + PH + 7, "SECTION", fs=7)
    s.text(x + 63 + a / 2, y + PH + 3, "spots 5mm deep", fs=5.8, ha="center", va="bottom")
    e = small(s, x, y + 100, 1, "plug-bot", "bottom", "PLUG — TAPPED END", f"M10, {fmt_dia(t.LT_RETAINER_TAP_DRILL)} drill, blind")
    e.thread_end(c, 0, 10)
    # receiver block
    lo, hi = K.bounds(s.by["block-90"].solid)
    x = 410
    small(s, x, y + 100, 1, "block-90", "top", "RECEIVER BLOCK — 2 OFF, from above", f"{fmt_dia(t.LT_TLOCK_HOLE_D)} × {fmt_mm(t.LT_TLOCK_HOLE_DEPTH)} deep")
    v = s.view(x - 1, y - 1, hi[1] - lo[1] + 2, hi[2] - lo[2] + 2, 1, lo[1] - 1, lo[2] - 1, None)
    v.cut(90, only=("block-90",), fasteners=False)
    v.dv(x - 7, lo[2], hi[2], mm(hi[2] - lo[2]), ref=lo[1])
    v.dv(x + hi[1] - lo[1] + 7, hi[2] - t.LT_TLOCK_HOLE_DEPTH, hi[2], fmt_mm(t.LT_TLOCK_HOLE_DEPTH), ref=hi[1], right=True)
    v.dh(lo[1], hi[1], y - 6, mm(hi[1] - lo[1]), ref=lo[2], above=False)
    s.title(x + 13, y + hi[2] - lo[2] + 7, "SECTION", fs=7)
    s.text(x + 13, y + hi[2] - lo[2] + 3, "1 × 1-1/2in 1018 bar", fs=5.8, ha="center", va="bottom")
    housing_ties(s)
    # retainer
    small(s, 262, y + 190, 1, "retainer", "top", "END-RETAINER PLATE — 1 OFF", f"{fmt_dia(t.LT_RETAINER_OD)} × {fmt_mm(t.LT_RETAINER_T)} steel · one hole Ø11")
    s.notes(["NOTES", "1. Stile: cut both ends square; it fits between the two caps. Holes 1, 2, 7 and 8 are for the plugs' set screws, 3 to 6 for the handle.",
             f"2. End plugs: both the same. The spots are {fmt_dia(5)}, 16mm and 30mm from the tapped end, on the face toward the drum's middle. The M10 thread is blind: leave the floor solid, it keeps light out.",
             "3. Handle, set screws and cap screws: Sheet 11."],
            ["RECEIVER BLOCK",
             "4. Drill the hole after the block is welded to the bottom axle beam, down through the cap's lock hole with the drum in the lock pose. The sizes here are where it should fall.",
             f"5. {fmt_mm(t.LT_TLOCK_WELD)} fillet all round. Place on the beam: Sheet 8 Detail L.",
             "END-RETAINER PLATE", "6. Flat and free of burrs on the bearing side: it clamps the upper bearing's inner race (Sheet 5)."],
            N.sheet14())
    return s


SHEETS = {7: sheet7, 8: sheet8, 9: sheet9, 10: sheet10, 11: sheet11, 12: sheet12, 13: sheet13, 14: sheet14}
