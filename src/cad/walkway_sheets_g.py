# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_g.py — routing sheets E-E (every pipe run of the plumbing corridor, numbered) and G-G / H-H (the tray's slope and what
clears the spray bar above it)."""
import functools
import re

import walkway_sheets_f as F
import corridor_at as cp
import ibc_def as I
import kernel as K
import spray_def as BAR
import spray_tray_def as TR
import tbs_constants as t
import walkway_def as D
import walkway_notes as N
import water_parts as WP
import waterpanel_def as W
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse
from tbs_constants import C_DIM, C_OUT, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE, tray_floor_z, tray_rim_top_z, tray_sheet_z
from tbs_drawing import fmt_mm, fmt_num, fmt_shape
from walkway_base import FLOOR, WATER, Section, grate_cut, tray

BOX, TRAY_INK, FREE = F.BOX, F.TRAY_INK, F.FREE
EXAG = 6
X_LO, X_HI = 4580, 5480
# run as the 3D model names it, or several with | between → its name on the drawing; the list's order is the number
RUNS = (
    (C_PIPE_FRESH, (("X1 drop -> fill tee", "X1 drop → fill tee"), ("Fill tee -> BV-16", "Fill tee → BV-16"), ("Fill tee -> BV-17", "Fill tee → BV-17"),
                    ("BV-12 -> draw tee", "BV-12 → draw tee"), ("BV-13 -> draw tee", "BV-13 → draw tee"), ("Draw tee -> BV-01", "Draw tee → BV-01"),
                    ("Blue supply trunk -> spray bar / TAP-01 (off-panel)", "Blue supply trunk → spray bar / TAP-01"), ("Blue trunk: corridor -> ribbon -> outside-rim strip", "Blue trunk: corridor → ribbon → outside-rim strip"))),
    (C_PIPE_RECYCLE, (("IBC-3 draw: BV-14 -> tee|IBC-3 tee -> BV-03", "IBC-3 draw: BV-14 → tee → BV-03"), ("Brown tap -> BV-02", "Brown tap → BV-02"), ("P-05 -> X3 end-wall port", "P-05 → X3 end-wall port"),
                    ("SV-01 -> DV-01 (single filtered line)", "SV-01 → DV-01 (filtered)"), ("DV-01 recycle -> IBC-3 hose", "DV-01 recycle → IBC-3 hose"), ("P-02 -> ACC-02 (recycle spray)", "P-02 → ACC-02 (recycle spray)"))),
    (C_PIPE_WASTE, (("Waste merge -> IBC-4 fill hose", "Waste merge → IBC-4 fill hose"), ("IBC-4 draw hose -> BV-15|BV-15 -> BV-07", "IBC-4 draw hose → BV-15 → BV-07"), ("P-03 -> X4 end-wall port", "P-03 → X4 end-wall port"),
                    ("DV-01 -> IBC-4 merge|CV-2 -> IBC-4 merge", "DV-01 → CV-2 → IBC-4 merge"), ("DV-02 waste -> IBC-4|CV-3 -> IBC-4 merge", "DV-02 waste → CV-3 → IBC-4 merge"))),
    (C_PIPE_FRESH, (("X1 fill -> CV-1|X1 fill: CV-1 -> riser", "X1 fill → CV-1 → riser"),)))
LIST = [(key, name, color) for color, rows in RUNS for key, name in rows]
HOW = """HOW TO READ THIS SHEET
• Left: X–Z projection looking +Yd. A run going INTO the page (a pure-Yd
  move, e.g. a riser stepping to its port lane) collapses to a point,
  so a vertical here is a real Z rise and a horizontal a real X run.
• Left, crossings read as over/unders (rear pipe breaks at the front wall);
  blue in front, then brown, then black waste — a drawing convention,
  NOT a depth statement.
• Yellow: the hoses at the pumps, ACC-01, the end-wall pipes and the totes.
• Right: the same pipes with their valves, clips and hoses at their
  true depth, as they are seen from the near tote (the two near support
  boards are taken off).
• Both views are drawn from the solids of the 3D model — this elevation
  tracks the model and cannot drift from it.
• Pumps + ACC-01 are drawn solid: a unit's IN and OUT ports sit at
  opposite Yd on the same Z, so its two runs meet at a point on it.
• The uprights + rear panel are ghosted context; the bottom Yd-rails
  stand on the Z{} sub-plate + foot-plate stack."""


@functools.cache
def lines():
    return WP.lines(less=WP.BESIDE)


def run_parts(key):
    return [p for p in lines() if re.fullmatch("(" + "|".join(map(re.escape, key.split("|"))) + r")( \d+°( street)? elbow)?( #\d+)?", p.key) and K.bounds(p.solid)[1][0] > X_LO]


def anchors():
    """Where each run's number sits: on its longest straight pipe inside the window, apart from the numbers already placed."""
    out = []
    for key, _, _ in LIST:
        seats = []
        for p in run_parts(key):
            a, b = K.bounds(p.solid)
            x0, x1 = max(a[0], X_LO), min(b[0], X_HI)
            if "elbow" in p.key or x1 < x0:
                continue
            seats += [(max(x1 - x0, b[2] - a[2]), x0 + q * (x1 - x0), a[2] + q * (b[2] - a[2])) for q in (0.5, 0.25, 0.75, 0.1, 0.9)]
        seats.sort(key=lambda q: -q[0])
        seats = [q for q in seats if abs(q[1] - cp.PXC) > 60 or not any(z - 20 < q[2] < z + cp.PVB_H + cp.PCAP_H + 20 for z in (*cp.PSTACK.values(), cp.ACC_Z0))] or seats
        clear = [q for q in seats if all(abs(q[1] - x) > 44 or abs(q[2] - z) > 44 for _, x, z in out)]
        out.append((clear or seats)[0])
    return [(x, z) for _, x, z in out]


def corridor_view(s, x0, y0, k, title):
    v = s.view(x0, y0, (X_HI - X_LO) * k, 2430 * k, k, X_LO, -40, title, look="far")
    v.rect(X_LO, -40, X_HI - X_LO, 40, fc=FLOOR, hatch="///", lw=0.9, zorder=2)
    v.see(["up-nf", "up-nb", "up-ff", "up-fb", "rail-", "sub", "foot-", "rear"], fasteners=False, faint=True, zorder=1)
    return v


def sheet4():
    frame = [p for p in I.build(with_arms=False)[0] if p.key.startswith(("up-", "rail-", "sub", "foot-"))]
    boards = [p for p in W.corridor()[0] if p.key.startswith(("board-far", "brk-far", "mouth"))]
    s = Section(4, "Walkway routing sections — E-E corridor plumbing elevation", "1:7 · X–Z LOOKING ALONG +Yd", frame + lines() + boards, [])
    k, y0 = 1 / 7, 52
    s.title(150, 412, "ELEVATION E-E · CORRIDOR PLUMBING (pump-column bay)", fs=10)
    v = corridor_view(s, 22, y0, k, "THE RUNS, NUMBERED (blue in front, then brown, then waste)")
    order = sorted(range(len(LIST)), key=lambda i: (C_PIPE_WASTE, C_PIPE_RECYCLE, C_PIPE_FRESH).index(LIST[i][2]))
    for color, z in ((C_PIPE_WASTE, 10), (C_PIPE_RECYCLE, 12), (C_PIPE_FRESH, 14)):
        v.see(solids=[(p.solid, color) for i in order if LIST[i][2] == color for p in run_parts(LIST[i][0])], only=["none"], fasteners=False, zorder=z)
    v.see(only=["none"], solids=[(p.solid, p.color) for p in lines() if p.reg == "water-hose" and K.bounds(p.solid)[1][0] > X_LO], fasteners=False, zorder=9)
    pumps = [(p.solid, p.color) for p in lines() if re.match(r"Pump P-|ACC-01(?! (in|out)let)", p.key)]
    v.see(only=["none"], solids=pumps, fasteners=False, zorder=16)
    w = corridor_view(s, 192, y0, k, "AS BUILT, SEEN FROM THE NEAR TOTE")
    w.see([p.key for p in lines() + boards], fasteners=False, zorder=10)
    for u in (v, w):
        for name, slot in (("P-01", "P-01"), ("P-02", "P-04"), ("P-05", "P-05"), ("P-03", "P-03")):
            u.text(cp.PXC, cp.PSTACK[slot] + cp.PVB_H * 0.4, name, fs=6, bold=True, bg=True)
        u.text(cp.PXC, cp.ACC_Z0 + 145, "ACC-01", fs=6, bold=True, bg=True)
        u.text(N.UP_X0 + cp.S / 2, 2330, "front\nupright", fs=5.6, color="#606468", bg=True)
        u.text(cp.BACK_X + 65, 55, "back upright + rear panel", fs=5.6, color="#606468", ha="left")
    for i, ((x, z), (_, _, color)) in enumerate(zip(anchors(), LIST), 1):
        v.ax.text(x, z, str(i), fontsize=5.4, fontweight="bold", color="white", ha="center", va="center", zorder=40, bbox=dict(boxstyle="circle,pad=0.2", fc=color, ec="white", lw=0.7))
    x, y = 352, 396
    s.text(x, y, "CORRIDOR RUNS (→ pump column / end wall)", fs=8.4, bold=True)
    for i, (_, name, color) in enumerate(LIST, 1):
        y -= 7.4 if i > 1 else 11
        s.ax.add_line(Line2D([x + s.d[0], x + 5 + s.d[0]], [y + s.d[1]] * 2, color=color, lw=3.2, zorder=20))
        s.text(x + 8, y, f"{i}. {name}", fs=7, va="center")
    y -= 14
    for i, line in enumerate(HOW.format(fmt_num(N.FRAME_Z0)).splitlines()):
        s.text(x, y, line, fs=8.4 if i == 0 else 6.6, bold=i == 0, color=C_OUT if i == 0 else C_DIM)
        y -= 7 if i == 0 else 4.7
    return s


def stretched(v, at, *keys, parts=None, hatch=True, zorder=4):
    """The parts' own section, drawn with its heights multiplied."""
    n, h, up = v.look[4], v.look[0], v.look[2]
    for p in parts if parts is not None else [q for q in v.s.parts if q.key.startswith(keys)]:
        lo, hi = K.bounds(p.solid)
        if lo[n] < at < hi[n]:
            for loops in K.slice(p.solid, n, at, h, up):
                v.face(p, [[(a, b * EXAG) for a, b in q] for q in loops], zorder=zorder)


def water(v, a, b, top, depth):
    n = 30
    q = [a + (b - a) * i / n for i in range(n + 1)]
    v.poly([(x, top(x) * EXAG) for x in q] + [(x, (top(x) + depth) * EXAG) for x in reversed(q)], fc=WATER, ec="none", alpha=0.7, zorder=3)


def sheet6():
    P, J = D.build()
    P = [p for p in P if p.key.startswith(("deck-", "cf", "BR-", "arm-", "rb-"))]
    s = Section(6, "Walkway routing sections — G-G tray slope/support · H-H carriage clearance", f"G-G 1:4.9 · H-H 1:9.4 · HEIGHTS × {EXAG}", P + tray(), J)
    xd, near, far = t.PROC_TRAY_DRAIN_X, t.PROC_TRAY_YD_NEAR, t.PROC_TRAY_YD_FAR
    # G-G, along the container's width through the pickup well
    k, x0, y0 = 1 / 4.9, 26, 240
    v = s.view(x0, y0, 2470 * k, 118 * EXAG * k, k, -80, -18 * EXAG, look="left")
    X, Z = (lambda q: x0 + (q + 80) * k), (lambda q: y0 + (q + 18) * EXAG * k)
    s.title(X(1155), 405, "SECTION G-G · TRAY DRAINAGE SLOPE & PAN SUPPORT")
    s.text(X(1155), 402, f"longitudinal Yd–Z through the pickup well (X≈{xd}) · vertical exaggeration {EXAG}× · floor 1:{round(1 / t.PROC_TRAY_SLOPE)} in Yd, gutter 1:{round(1 / t.PROC_TRAY_GUTTER_SLOPE)} in X", fs=6.6, ha="center", color=C_DIM)
    v.rect(-80, -18 * EXAG, 2470, 18 * EXAG, fc=FLOOR, hatch="///", lw=1, zorder=2)
    v.text(1500, -9 * EXAG, "container floor", bg=True)
    strip = min(t.PROC_TRAY_SHIM_XS, key=lambda q: abs(q - xd)) + t.PROC_TRAY_SHIM_W / 2
    stretched(v, strip, "shim-slope")
    stretched(v, xd, "panel-m", zorder=5)
    water(v, near + t.PROC_TRAY_GUTTER_W + 1, far - 2, lambda y: tray_sheet_z(xd, y), 4)
    well = t.PROC_TRAY_SHEET_T
    v.rect(near + 2, well * EXAG, t.PROC_TRAY_SUMP_D - 4, t.PROC_TRAY_WELL_DEPTH * EXAG, fc=WATER, ec="none", zorder=3)
    c = dict(fs=6.8, **BOX)
    edge = near + t.PROC_TRAY_GUTTER_W
    v.lead(edge, tray_sheet_z(xd, edge + 1e-6) * EXAG * 0.7, X(250), Z(36), f"ONE FOLDED SHEET: the floor turns down {fmt_mm(round(tray_sheet_z(xd, edge + 1e-6) - well, 1))} into the well\n({fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} gutter offset + {fmt_mm(t.PROC_TRAY_WELL_DEPTH)} well). No lip and no open edge", relpos=(0, 0.5), **c)
    v.lead(near + 50, (well + 3) * EXAG, X(110), Z(49), f"pickup WELL at the gutter low point — pressed {fmt_mm(t.PROC_TRAY_WELL_DEPTH)} below the gutter,\nbottom rests ON the container floor (Z0)", color="#1E7A55", relpos=(0.05, 0), **c)
    v.lead(1000, (tray_sheet_z(xd, 1000) / 2) * EXAG, X(900), Z(56), f"tapered HDPE shim ramp (carries the pan):\n{t.PROC_TRAY_SHIM_N} strips {fmt_mm(t.PROC_TRAY_SHIM_W)} wide; the nearest is cut here", color=C_DIM, relpos=(0.3, 0), **c)
    v.lead(1900, tray_sheet_z(xd, 1900) * EXAG, X(1650), Z(66), f"304-SS pan floor plane rises\nZ{fmt_num(t.PROC_TRAY_FLOOR_Z_LOW)} (near rim) → Z{fmt_num(tray_floor_z(xd, far))} (far)", color=TRAY_INK, relpos=(0.6, 0), **c)
    for y, side in ((near, -1), (far, 1)):
        top = tray_rim_top_z(xd, y)
        v.text(y - side * 24, (top - 8) * EXAG, f"{'near' if side < 0 else 'far'} rim Yd{y},\ntop Z{fmt_num(top)}", fs=6.4, color=TRAY_INK, ha="left" if side < 0 else "right")
    # H-H, along the container at the far rim
    bar = BAR.build()[0]
    axis, wheels = next(p for p in bar if p.key == "beam"), [p for p in bar if p.key.endswith("wheel-f")]
    yd = far - t.PROC_TRAY_SHEET_T - (K.bounds(wheels[0].solid)[1][1] - BAR.GY)
    BAR.at([axis, *wheels], [], yd, tray_floor_z(0, yd))
    lo, hi = K.bounds(axis.solid)
    mid = (lo[1] + hi[1]) / 2
    k, x0, y0 = 1 / 9.4, 26, 66
    v = s.view(x0, y0, 4740 * k, 168 * EXAG * k, k, 40, -18 * EXAG, look="far")
    X, Z = (lambda q: x0 + (q - 40) * k), (lambda q: y0 + (q + 18) * EXAG * k)
    s.title(X(2410), 192, "SECTION H-H · SPRAY-CARRIAGE CLEARANCE AT THE FAR RIM (X–Z)")
    s.text(X(2410), 189, f"far rim (Yd{far}) — the high rim of the Yd slope, cut on the beam with its far wheels against the rim (Yd{fmt_num(round(yd))}) · vertical exaggeration {EXAG}×", fs=6.6, ha="center", color=C_DIM)
    v.rect(40, -18 * EXAG, 4740, 18 * EXAG, fc=FLOOR, hatch="///", lw=1, zorder=2)
    stretched(v, mid, "panel-", "shim-slope")
    stretched(v, mid, "bed-", zorder=5)
    water(v, t.PROC_TRAY_X_L + 2, t.PROC_TRAY_X_R - 2, lambda x: tray_sheet_z(x, mid), 4)
    v.rect(lo[0], lo[2] * EXAG, hi[0] - lo[0], (hi[2] - lo[2]) * EXAG, fc="#C9D6E4", ec="none", zorder=5.5)
    stretched(v, mid, parts=[axis], zorder=6)
    for p in wheels:
        a, b = K.bounds(p.solid)
        v.add(Ellipse(((a[0] + b[0]) / 2, (a[2] + b[2]) / 2 * EXAG), b[0] - a[0], (b[2] - a[2]) * EXAG, fc="#8C95A0", ec=C_OUT, lw=0.8, zorder=6.5))
    stretched(v, mid, "cf", "arm-", "rb-", "BR-", zorder=5)
    for p in s.parts:
        if p.key.startswith("deck-") and K.bounds(p.solid)[0][1] < mid < K.bounds(p.solid)[1][1]:
            for loops in K.slice(p.solid, 1, mid, 0, 2):
                xs = [a for a, _ in loops[0]]
                grate_cut(v, min(xs), max(xs), base=min(xs), exag=EXAG, zorder=5)
    top, soffit = hi[2], t.WALKWAY_BRACKET_ARM_Z0
    v.text(430, 146 * EXAG, f"LEFT WALKWAY GRATE (LEVEL Z{fmt_num(D.GZ)})", fs=6.4, color=C_DIM)
    v.text(2450, 146 * EXAG, "FAR WALKWAY GRATE, ON ITS WALL BRACKETS' ARMS (cut)", fs=6.4, color=C_DIM)
    v.text(4452, 146 * EXAG, "RIGHT WALKWAY GRATE", fs=6.4, color=C_DIM)
    q = 1110
    v.dv(X(q), top * EXAG, D.GZ * EXAG, "", ref=None)
    v.text(q + 25, (top + 21) * EXAG, f"{fmt_mm(D.GZ - top)} CLEAR to the grate\n({fmt_mm(D.GZ - t.spray_beam_top_z(0, far))} at the rim)", fs=6.2, ha="left", bg=True)
    st = D.STATIONS[3]
    v.dv(X(st + 120), top * EXAG, soffit * EXAG, "", ref=st)
    v.text(st + 145, (top + soffit) / 2 * EXAG + 20, f"{fmt_mm(soffit - top)} under the arms\n({fmt_mm(N.SOFFIT_BEAM_MIN)} at the rim)", fs=6.2, ha="left", bg=True)
    v.lead(t.PROC_TRAY_X_R - 48, (top - 24) * EXAG, X(4400), Z(66), f"Ø{t.SPRAY_BAR_WHEEL_DIA} wheels + {fmt_shape(t.SPRAY_BAR_BEAM_W, t.SPRAY_BAR_BEAM_H)} SS beam (runs along X)", ha="right", relpos=(1, 0.5), **c)
    lap = TR.SEAMS[0]
    v.lead(sum(lap) / 2, (tray_sheet_z(lap[0], mid) - TR.TS - t.PROC_TRAY_SEAM_BED / 2) * EXAG, X(1760), Z(12), f"SEAM LAP ×2: {fmt_mm(t.PROC_TRAY_SEAM_BED)} silicone bed\nbetween the sheets, sealed (Tray slope Sheet 3)", color=TRAY_INK, relpos=(0, 0.5), **c)
    xl = t.PROC_TRAY_X_L
    v.lead(xl + 1, (tray_rim_top_z(xl, far) - 14) * EXAG, X(400), Z(66), f"pan/rim highest at the far-left corner\n(floor Z{fmt_num(tray_floor_z(xl, far))}, rim top Z{fmt_num(tray_rim_top_z(xl, far))})", color=TRAY_INK, relpos=(0, 0.5), **c)
    return s
