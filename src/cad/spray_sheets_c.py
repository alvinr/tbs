# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_sheets_c.py — processing-tray drainage: plan, the fall into the gutter, the gutter's fall to the pickup, details."""
import re

import kernel as K
import part as P
import sheet as S
import spray_def as D
import spray_tray_def as T
import tbs_constants as t
import walkway_def as W
from spray_sheets_a import GRAY, GREEN, WARN, WATER, arrow, bar, block, ground
from spray_sheets_b import Only, tall
from tbs_drawing import fmt_mm

GY = D.GY
FLOOR = "#8B6A2F"
FALL, POOL = "#2E8B57", "#7FA8DB"
WY = T.YN + 50                                            # B-B's plane, along the gutter's middle
PARK = 226                                                # the bar's center line near its near end of travel, wheels on the bridges


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 4, "PROCESSING TRAY — DRAINAGE", "TBS-001"


def pool():
    gz = T.gutter(T.WX, 0)
    return block("pool", "Water in the well", K.box(T.W0, T.YN + T.TS, T.TS, T.W1 - T.W0, T.YG - T.YN - 2 * T.TS, gz - T.TS), POOL)


def join(s, x, y, k, seam, title):
    """The lap in the gutter at true scale, with the water running over it."""
    (s0, s1), d = T.SEAMS[seam], 1 if seam == 0 else -1
    x0 = (s0 - 118 if seam == 0 else s0 - 50)
    v = s.view(x, y, 210 * k, 25 * k, k, x0, -3, title, look="far")
    v.cut(WY, ["ground", "shim-gutter", "panel", "bed"], breaks=k < 2)
    run = T.gutter_run(seam, 118, 50)
    top = T.water_top(run)
    v.poly(run + top[::-1], fc=POOL, ec="none", zorder=3)
    v.line([q[0] for q in top], [q[1] for q in top], color=WATER, lw=1, zorder=7)
    lap, edge = (s0, s1) if seam == 0 else (s1, s0)
    z = lambda q: T.gutter(q, 0)
    for a, b, za, zb in ((lap - d * 112, lap - d * 72, 2, 2), (lap - d * 52, lap - d * 8, 2, 2), (edge - d * 5, edge + d * 10, 2.2, 1.6), (edge + d * 18, edge + d * 46, 2, 2)):
        arrow(v, a, z(a) + za, b, z(b) + zb, color=WATER, lw=1.6)
    return v, lap, edge, d


OFF, DROP = t.PROC_TRAY_GUTTER_OFFSET, t.PROC_TRAY_LAP_DROP
GFALL = f"{t.PROC_TRAY_GUTTER_Z_END - DROP - t.PROC_TRAY_GUTTER_Z_CENTER:.1f}mm"   # the 1:400 fall alone, longer side, without the step


def level(x, y):
    """The floor's 1:200 slope without the dip beside the gutter, on the panel at x."""
    return t.tray_floor_z(x, y) - (DROP if t.tray_on_middle(x) else 0)


def edge_line():
    """The floor's edge beside the gutter along X, with its step at each seam."""
    a, b = T.SEAMS[0][1], T.SEAMS[1][0]
    return [(x, T.floor(x, T.YG, m)) for x, m in ((T.XL, False), (a, False), (a, True), (T.WX, True), (b, True), (b, False), (T.XR, False))]


def sheet1():
    pan, js = T.build()
    parts, bj = bar(skip=("arm", "feed-stripe", "feed-hose"))
    deck = P.beside(W.build(), "deck")[0]
    s = Sheet(1, "PLAN — YD SURFACE FALL + NEAR-RIM GUTTER TO CENTER PICKUP", "PLAN 1:10 — TO SCALE", [*pan, *parts, pool(), *deck], js)
    x, y, k = 62, 104, 0.1
    v = s.view(x, y, 455, 240, k, 180, -20, None, look="top")
    s.title(x + 224, y + 262, "PLAN — Yd surface slope (green) + near-rim gutter to the center pickup well (blue) · 3 panels, 2 seam laps\n(looking down, 1:10; the walkways above it in outline)")
    v.see(["panel", "bridge"], zorder=1)
    v.rect(T.XL + T.TS, T.YN + T.TS, T.XR - T.XL - 2 * T.TS, T.YG - T.YN - T.TS, fc=POOL, ec="none", alpha=0.45, zorder=3)
    v.rect(T.W0, T.YN + T.TS, T.W1 - T.W0, T.YG - T.YN - T.TS, fc="#123E66", zorder=4)
    v.circle(T.WX, t.PROC_TRAY_PICKUP_YD, 22, fill=True, fc="white", zorder=5)
    for a, b in T.SEAMS:
        v.poly([(a, T.YN), (b, T.YN), (b, T.YF), (a, T.YF)], fc="none", ec=S.C_DIM, hatch="////", lw=0.6, zorder=6)
    v.see(["beam", "manifold", "jet", "cl-", "cr-"], fasteners=False, zorder=7)
    for p in deck:
        lo, hi = K.bounds(p.solid)
        for loops in K.section_level(p.solid, (lo[2] + hi[2]) / 2):
            q = max(loops, key=lambda c: max(a for a, _ in c) - min(a for a, _ in c))
            v.poly(q, fc="#9FB6CC", ec=GRAY, alpha=0.28, lw=0.9, ls="--", zorder=8)
    for q in t.PROC_TRAY_SHIM_XS:
        v.rect(q, T.YG, t.PROC_TRAY_SHIM_W, T.YF - T.YG, fc="none", ec="#9A5B00", lw=0.8, ls="--", zorder=6)
    for q in (1050, 1550, 2850, 3900):
        arrow(v, q, 1900, q, 760, color=FALL, lw=4)
    v.text(T.WX, 1960, "SURFACE falls far → near (Yd only — LEVEL across X)", color=GREEN, bold=True, bg=True, fs=8)
    for a, b in ((900, 1960), (3850, 2820)):
        arrow(v, a, WY, b, WY, color="#0F3D66", lw=2.6)
    v.text(1430, 250, f"near-rim GUTTER ({fmt_mm(OFF)} brake offset) falls 1:400 both ways → center", color=WATER, bold=True, bg=True)
    v.line([T.WX, T.WX], [-10, t.C_WID + 10], ls=":", color=WARN, lw=1.2, zorder=12)
    v.line([T.XL - 60, T.XR + 60], [WY, WY], ls=":", color=WARN, lw=1.2, zorder=12)
    for px, py, q in ((T.WX - 45, t.C_WID - 60, "A"), (T.WX - 45, 20, "A"), (T.XL - 75, WY, "B"), (T.XR + 75, WY, "B")):
        v.text(px, py, q, color=WARN, bold=True, fs=11)
    v.dh(T.XL, T.XR, y + 246, f"{fmt_mm(T.XR - T.XL)}  (X{T.XL} → X{T.XR})", ref=T.YF)
    v.dh(T.XL, T.WX, y - 7, f"{fmt_mm(T.WX - T.XL)}  → PICKUP CL (X{T.WX})", ref=T.YN, above=False)
    v.dh(t.PROC_TRAY_SHIM_XS[1], t.PROC_TRAY_SHIM_XS[2], y + 236, f"{fmt_mm(t.PROC_TRAY_SHIM_PITCH)} shim pitch", ref=T.YF)
    v.lead(t.PROC_TRAY_SHIM_XS[1] + 25, 1300, x + 172, y + 128, f"SLOPE SHIM under the pan (dashed),\n{t.PROC_TRAY_SHIM_N}× HDPE {fmt_mm(t.PROC_TRAY_SHIM_W)} wide", color="#9A5B00")
    v.dv(x - 8, T.YN, T.YF, f"{fmt_mm(T.YF - T.YN)}  (Yd{T.YN} → Yd{T.YF})", ref=T.XL)
    R = x + 458
    v.lead(3420, GY - 12, x + 312, y + 88, "spray beam — level across X\n(clears the walkway arms)")
    v.lead(T.SEAMS[0][1] - 6, 700, x + 170, y + 66, "SEAM LAP\n(end panel over middle)")
    v.lead(T.SEAMS[1][1] - 6, 700, x + 342, y + 58, "SEAM LAP\n(end panel over middle)")
    v.lead(T.WHEELS[0] + 20, 190, x + 52, y + 50, "GUTTER WHEEL BRIDGE\n(loose, 16 ga 316/304)")
    v.lead(T.WHEELS[1] - 20, 190, x + 418, y + 50, "GUTTER WHEEL BRIDGE\n(loose, 16 ga 316/304)", ha="right")
    v.lead(T.WX + 60, T.YN + 30, x + 250, y - 18, "single CENTER pickup well 180 × 100mm, pressed 6.4mm below the gutter, bottom on Z0\n(P-04 suction rises through the walkway, up the pinhole wall to P-04)", color="#0F3D66")
    v.text(620, -10, "PINHOLE-WALL SIDE", color=GRAY)
    s.notes(["READING THE PLAN", "1. The floor falls 1:200 from the far rim to the near rim and is level across X. Beside the gutter its edge dips with the gutter floor: Sections A-A (Sheet 2) and B-B (Sheet 3).",
             f"2. The middle panel lies {fmt_mm(DROP)} lower than the two end panels, floor and gutter, so the gutter's water drops off each seam lap (Sheet 4)."],
            ["PICKUP", "3. All water leaves at one point: the pressed well in the middle panel, at the gutter's low point. The gutter falls 1:400 to it from both ends."],
            ["SLOPE SHIMS", f"4. {t.PROC_TRAY_SHIM_N} strips, {fmt_mm(t.PROC_TRAY_SHIM_PITCH)} apart, the outer two flush with the tray's side bend lines. None sits under a seam, so the seam bolts stay clear of them."])
    return s


def sheet2():
    pan, js = T.build()
    parts, bj = bar(skip=("feed-stripe",))
    s = Sheet(2, "SECTION A-A — YD SURFACE FALL INTO THE GUTTER + PICKUP WELL", "Yd 1:5, VERTICAL SCALE EXAGGERATED ×5 (HEIGHTS FULL SIZE) · TRUE-SCALE DETAIL 1:1", [*pan, *parts, pool(), ground(0, 5000)], js + bj)
    f, k = 5, 0.2
    z = lambda q: q * f
    x, y = 56, 252
    v = s.view(x, y, 460, 96, k, T.YN - 50, z(-4), None, look="left")
    v.s = Only(s, tall([p for p in s.parts if p.key.startswith(("panel", "shim", "pool", "ground", "beam", "manifold"))], z=f))
    s.title(x + 230, y + 106, "SECTION A-A (X2386, through the pickup) — surface falls far→near; floor edge dips to the well\n(Yd 1:5; heights exaggerated ×5 = full size on this sheet)")
    v.see(["shim-slope-2"], fasteners=False, faint=True)
    v.cut(T.WX, fasteners=False, breaks=False)
    ys = [T.YG, T.YB]
    v.line(ys, [z(level(T.WX, q)) for q in ys], ls="--", color=FLOOR, lw=1.2, zorder=12)
    v.dv(x + 452, z(level(T.WX, T.YN)), z(T.floor(T.WX, T.YF)), "11mm", right=True)
    ends = [T.YN, T.YF]
    v.line(ends, [z(T.floor(T.XL + 100, q) if q > T.YG else t.tray_floor_z(T.XL, q)) for q in ends], ls="-.", color=GRAY, lw=0.9, zorder=3)
    v.lead(1250, z(t.tray_floor_z(T.XL, 1250)), x + 190, y + 78, f"the end panels' floor, {fmt_mm(DROP)} higher (wheel track)", color=GRAY)
    v.line([T.YG, T.YF + 70], [z(level(T.WX, T.YN))] * 2, ls=":", color=GRAY, lw=0.7, zorder=3)
    v.dv(x + 1, 0, z(T.rim_z(T.WX, T.YN)), f"Z{T.rim_z(T.WX, T.YN):.0f}", ref=T.YN)
    v.lead(1900, z(T.floor(T.WX, 1900)), x + 300, y + 60, "11mm fall over 2200mm (1:200)", color=FLOOR)
    v.lead(400, z(level(T.WX, 400)), x + 100, y + 60, "1:200 slope without the dip (dashed)", color=FLOOR)
    v.lead(300, z(T.floor(T.WX, 300)), x + 90, y - 12, f"floor edge dips with the gutter ({GFALL} at the pickup),\nblends back to the Yd slope over 500mm", color=FLOOR)
    v.lead(T.YN + 50, z(4), x + 6, y - 20, "pickup WELL — pressed 6.4mm\nbelow the gutter, bottom on Z0", color=WATER)
    v.lead(T.YG - 4, z(T.gutter(T.WX, 0)), x + 40, y + 78, f"gutter floor beside the well ({fmt_mm(OFF)} offset below the floor edge)", color=WATER)
    v.lead(GY - 19, z(50), x + 206, y + 76, "spray beam\n(wheels ride the end panels' floor)", ha="right")
    v.lead(1500, z(10), x + 300, y - 12, "tapered HDPE slope shim, beyond the cut", color=GRAY)
    s.text(x + 230, y - 20, "Yd (mm):  near rim (L) → far rim (R)", ha="center", color=GRAY)

    x, y = 80, 92
    w = s.view(x, y, 400, 88, 1, T.YN - 20, -8, None, look="left")
    s.title(x + 200, y + 100, "THE NEAR END, TRUE SCALE (1:1)")
    w.see(["shim-slope-2", "shim-gutter-3"], fasteners=False, faint=True)
    w.cut(T.WX, ["panel", "pool", "ground"], fasteners=False)
    w.line([T.YG, T.YN + 380], [level(T.WX, T.YG), level(T.WX, T.YN + 380)], ls="--", color=FLOOR, lw=1.1, zorder=12)
    gz, e = T.gutter(T.WX, 0), T.floor(T.WX, T.YG)
    w.dv(x + 92, gz, e, f"{fmt_mm(OFF)}", ref=T.YG, shift=9)
    w.dv(x + 10, T.TS, gz, "6.4mm", ref=T.YN + 4)
    w.dh(T.YN, T.YG, y + 50, "100mm GUTTER", ref=(40, e))
    w.dv(x + 330, 0, T.floor(T.WX, T.YN + 310), f"Z{T.floor(T.WX, T.YN + 310):.1f}", right=True)
    w.lead(T.YG + 6, e, x + 160, y + 62, f"floor edge Z{e:.1f}", color=FLOOR)
    w.lead(T.YG + 120, level(T.WX, T.YG + 120), x + 250, y + 62, "1:200 slope without the dip (dashed)", color=FLOOR)
    w.lead(T.YN + 1, 60, x + 34, y + 78, "NEAR RIM, 1.5mm sheet")
    w.text(T.YN + 200, -4, "CONTAINER FLOOR Z0", bg=True)
    s.notes(["SECTION A-A", "1. Upper view: heights are drawn full size and Yd at one fifth, so the 1:200 fall can be seen. Lower view: the same cut at true scale.",
             f"2. The beam's wheels run at the tray's two ends, on the end panels' floor. It has no dip and lies {fmt_mm(DROP)} higher than the middle panel's, so neither lowers the bar."])
    return s


def arms():
    walkway = W.build()[0]
    left, near = ([p for p in walkway if p.make != "weld" and re.fullmatch(q, p.key)] for q in (r"lc\d-arm", r"cn.*"))
    right = [p for p in walkway if p.make != "weld" and p.key.startswith(("r", "arm-", "cj-", "es-near-right", "es-far-right", "deck-right"))]
    keep = []
    for name, group in (("arm-l", left), ("arm-r", right), ("arm-n", near)):
        for i, p in enumerate(group):
            lo, hi = K.bounds(p.solid)
            if lo[2] > 85 and hi[2] < 116.5:
                keep.append(block(f"{name}{i}", p.name, p.solid, "#C6D6E8"))
    return keep


def sheet3():
    pan, js = T.build()
    parts, bj = bar(skip=("arm", "joint", "feed"), floor=T.floor(T.WHEELS[0], T.YG) + T.TS, yd=PARK)
    above = arms()
    s = Sheet(3, "SECTION B-B — GUTTER TO CENTER PICKUP + BEAM CLEARANCE", "X 1:10, VERTICAL SCALE EXAGGERATED ×10 (HEIGHTS FULL SIZE) · JOINS 1:1 · ENDS 1:2", [*pan, *parts, *above, pool(), ground(0, 5000)], js + bj)
    f, k = 10, 0.1
    z = lambda q: q * f
    x, y = 54, 270
    v = s.view(x, y, 455, 126, k, 180, z(-4), None, look="far")
    s.title(x + 226, y + 142, "SECTION B-B — gutter falls 1:400 to the pickup well; the level beam clears the walkway arms\n(along the gutter's middle, Yd130, looking toward the far rim; X 1:10; heights exaggerated ×10 = full size on this sheet)")
    rest = tall([p for p in s.parts if p.key.startswith(("panel", "bed", "bridge", "shim-gutter", "pool", "ground", "beam", "cl-w", "cr-w", "arm-"))], z=f)
    v.s = Only(s, rest)
    for p in rest:
        if p.key.startswith("panel"):
            p.color = "#D5DCE2"
    v.see(["arm-l", "arm-r"], past=WY, fasteners=False, zorder=1, lw=0.5)
    v.see(["beam", "cl-w", "cr-w"], past=WY, fasteners=False, zorder=2)
    v.cut(WY, ["arm-n"], fasteners=False, breaks=False, lw=0.6)
    v.cut(WY, ["ground", "pool", "shim", "panel", "bed", "bridge"], fasteners=False, breaks=False, lw=0.7)
    edge = edge_line()
    v.line([q for q, _ in edge], [z(h) for _, h in edge], color=FLOOR, lw=1.5, zorder=12)
    v.line([T.XL, T.XR], [z(level(T.XL, T.YG))] * 2, ls="--", color=FLOOR, lw=1, zorder=12)
    A0, bt = t.WALKWAY_BRACKET_ARM_Z0, D.ZT
    top = bt + T.floor(T.WHEELS[0], T.YG) + T.TS - D.FLOOR
    v.dv(x + 200, z(top), z(A0), " ", ref=1900)
    v.text(v.X(x + 208), z(82), f"{A0 - top:.1f}mm")
    v.text(1100, z(82), f"beam top Z{top:.1f}, wheels up on the bridges", color=GREEN)
    v.text(T.WX, z(55), "spray beam — LEVEL across X", bg=True)
    v.lead(T.WHEELS[0], z(T.floor(T.WHEELS[0], T.YG) + 1), x + 48, y + 33, "gutter wheel bridge")
    v.lead(T.WHEELS[1], z(T.floor(T.WHEELS[1], T.YG) + 1), x + 400, y + 33, "gutter wheel bridge", ha="right")
    v.lead(1700, z(level(T.XL, T.YG)), x + 160, y + 33, "end panels' floor at the gutter edge (dashed) — wheel track", color=FLOOR)
    v.lead(3650, z(T.floor(3650, T.YG)), x + 346, y - 10, "floor edge — dips toward the pickup", color=FLOOR)
    v.lead(1100, z(T.gutter(1100, 0)), x + 40, y - 10, f"gutter floor — falls 1:400 → center ({GFALL}), and {fmt_mm(DROP)} at each seam", color=WATER)
    v.lead(T.WX, z(4), x + 176, y - 19, "pickup WELL — 6.4mm below the gutter, bottom on Z0", color=WATER)
    s.text(x + 440, y - 16, "X (mm):  left end → center pickup → right end", ha="right", color=GRAY)

    for a, b in T.SEAMS:
        v.lead((a + b) / 2, z(T.gutter((a + b) / 2, 0) - 2), x + ((a + b) / 2 - 180) * k, y - 10, "SEAM LAP: the join,\ntrue scale, below")
    for i, x in enumerate((60, 296)):
        w, lap, edge, d = join(s, x, 188, 1, i, f"THE JOIN AT SEAM {i + 1}, TRUE SCALE (1:1): the gutter's water")
        w.lead(lap - d * 64, T.gutter(lap - d * 64, 0) + 1, x + (30 if i == 0 else 118), 180, "the end panel falls\nright to its edge", color=WATER)
        w.lead(edge + d * 10, T.gutter(edge + d * 10, 0) + 3.4, x + (150 if i == 0 else 20), 180, "drops off the\nlap's edge", color=WATER)

    for i, (x, x0, name) in enumerate(((60, 262, "L"), (322, 4647 - 344, "R"))):
        y = 70
        w = s.view(x, y, 172, 74, 0.5, x0, -10, f"{'LEFT' if i == 0 else 'RIGHT'} END, TRUE SCALE (1:2)", look="far")
        w.see([f"arm-{name.lower()}"], past=WY, fasteners=False, zorder=1)
        w.see(["beam", "manifold", "jet", "cl-" if i == 0 else "cr-", "clamp"], past=WY - 60, zorder=2)
        w.cut(WY, ["ground", "shim", "panel", "bridge"], fasteners=False)
        inner = x0 + 250 if i == 0 else x0 + 90
        w.dv(x + (160 if i == 0 else 12), top, A0, " ", ref=inner, right=i == 0)
        w.text(w.X(x + (150 if i == 0 else 22)), (top + A0) / 2, f"{A0 - top:.1f}mm")
        w.lead(x0 + (215 if i == 0 else 130), 102, x + (178 if i == 0 else -6), y + 62, f"{name} arm\nZ{A0:.1f}–115", ha="left" if i == 0 else "right")
        w.lead(x0 + (300 if i == 0 else 44), top, x + (178 if i == 0 else -6), y + 40, f"beam top Z{top:.1f}\non the bridges", color=GREEN, ha="left" if i == 0 else "right")
        w.lead(T.WHEELS[i] + (28 if i == 0 else -28), T.floor(T.WHEELS[i], T.YG) + 1, x + (178 if i == 0 else -6), y + 18, "wheel bridge", ha="left" if i == 0 else "right")
    s.notes(["CLEARANCE", f"1. beam top Z{bt:.1f} — clears the arms (underside Z{A0:.1f}): the design height, wheels on the Z{D.FLOOR} floor at the near rim. Drawn here with the wheels on the 1.5mm bridges at Yd{PARK}, the beam's highest point at this end."],
            ["GUTTER", f"2. The gutter floor and the floor edge beside it fall together, {fmt_mm(OFF)} apart, 1:400 from each end to the well, with a {fmt_mm(DROP)} step down at each seam. The wheel track at each end stays on the end panels' floor."])
    return s


def sheet4():
    pan, js = T.build()
    s = Sheet(4, "DETAILS — PICKUP WELL + GUTTER INWARD FALL", "UPPER: VERTICAL SCALE EXAGGERATED, HEIGHTS 4:1 · LOWER: TRUE SCALE 1:1 · JOIN 2:1", [*pan, pool(), ground(0, 5000)], js)
    gz, e = T.gutter(T.WX, 0), T.floor(T.WX, T.YG)
    k, f = 0.4, 10
    z = lambda q: q * f
    x, y = 66, 282
    v = s.view(x, y, 176, 122, k, T.YN - 30, z(-3), None, look="left")
    s.title(x + 88, y + 134, "Pickup section (X2386) — well, gutter offset, floor height\n(Yd 1:2.5; heights 4:1)")
    v.s = Only(s, tall([p for p in s.parts if p.key.startswith(("panel", "pool", "ground", "shim-slope"))], z=f))
    v.see(["shim-slope-2"], fasteners=False, faint=True)
    v.cut(T.WX, ["panel", "pool", "ground"], fasteners=False)
    v.line([T.YN, T.YN + 410], [z(level(T.WX, T.YN)), z(level(T.WX, T.YN + 410))], ls="--", color=FLOOR, lw=1.2, zorder=12)
    v.dv(x - 4, 0, z(20 - DROP), f"{fmt_mm(20 - DROP)} FLOOR AT NEAR RIM", ref=T.YN)
    v.dv(x + 30, z(T.TS), z(gz), "6.4mm WELL")
    v.dv(x + 72, z(gz), z(e), fmt_mm(OFF), ref=T.YG, right=True)
    v.lead(T.YG + 110, z(T.floor(T.WX, T.YG + 110)), x + 96, y + 26, f"floor edge Z{e:.1f} — dips with the gutter", color=FLOOR)
    v.lead(T.YG + 150, z(level(T.WX, T.YG + 150)), x + 56, y + 112, "1:200 slope without the dip — blends back over 500mm", color=FLOOR)
    v.lead(T.YN + 60, z(1), x + 44, y - 8, "pickup well — bottom on the container floor (Z0)", color=WATER)
    s.text(x + 88, y - 15, "Yd (mm): near rim → inboard", ha="center", color=GRAY)

    x, k, f = 312, 1 / 22, 88
    z = lambda q: q * f
    g = s.view(x, y, 206, 122, k, 190, z(-3), None, look="far")
    s.title(x + 100, y + 134, "Gutter inward fall 1:400 — inside the 20mm floor-height budget\n(X 1:22; heights 4:1)")
    group = tall([p for p in s.parts if p.key.startswith(("panel", "pool", "ground", "bridge", "bed"))], z=f)
    g.s = Only(s, group)
    g.cut(WY, ["panel", "pool", "ground", "bridge", "bed"], fasteners=False, breaks=False)
    edge = edge_line()
    g.line([q for q, _ in edge], [z(h) for _, h in edge], color=FLOOR, lw=1.6, zorder=12)
    g.line([T.XL, T.XR], [z(level(T.XL, T.YG))] * 2, ls="--", color=FLOOR, lw=1, zorder=12)
    g.dv(x + 212, 0, z(20), "20mm, END PANELS' FLOOR AT NEAR RIM", ref=T.XR, right=True)
    g.dv(x + 190, z(T.gutter(4350, 0)), z(T.floor(4350, T.YG)), f"{fmt_mm(OFF)} OFFSET")
    s.text(x + 100, y - 15, "X (mm): end → center pickup → end", ha="center", color=GRAY)
    g.lead(T.WHEELS[0] + 30, z(21), x + 26, y + 110, "wheel bridge")
    g.lead(T.WHEELS[1] - 30, z(21), x + 180, y + 110, "wheel bridge", ha="right")
    g.lead(2050, z(level(T.XL, T.YG)), x + 60, y + 102, "end panels' floor at the gutter edge Z20.5 (wheel track)", color=FLOOR)
    g.lead(2000, z(T.floor(2000, T.YG)), x + 100, y + 80, f"floor edge — follows the\n{fmt_mm(OFF)} offset, dips toward\nthe pickup", ha="center", color=FLOOR)
    for (a, b), px, ha in zip(T.SEAMS, (x + 40, x + 158), ("center", "center")):
        g.lead((a + b) / 2, z(T.gutter(a, 0) + 1), px, y + 26, f"SEAM LAP: {fmt_mm(DROP)}\nstep down (end over middle)", ha=ha)
    g.lead(4250, z(T.gutter(4250, 0)), x + 160, y - 7, f"gutter falls 1:400 → center ({GFALL})", color=WATER)
    g.lead(T.WX - 30, z(3), x + 6, y - 7, "pickup WELL 6.4mm below the gutter", color=WATER)

    x, y = 66, 150
    a = s.view(x, y, 176, 84, 1, T.YN - 14, -8, None, look="left")
    s.title(x + 88, y + 90, "PICKUP SECTION, TRUE SCALE (1:1)")
    a.see(["shim-gutter-3", "shim-slope-2"], fasteners=False, faint=True)
    a.cut(T.WX, ["panel", "pool", "ground"], fasteners=False)
    a.dh(T.YN, T.YG, y + 44, "100mm", ref=(36, e))
    a.dv(x + 122, 0, e, f"Z{e:.1f}", ref=T.YG + 6, right=True)
    a.lead(T.YN + 1, 55, x + 26, y + 72, "NEAR RIM")
    a.lead(t.PROC_TRAY_PICKUP_YD, 5, x + 26, y + 58, f"strainer center, Yd{t.PROC_TRAY_PICKUP_YD}", color=WATER)
    x = 296
    b = s.view(x, y, 236, 50, 1, T.WX - 118, -8, None, look="far")
    s.title(x + 118, y + 66, "THE WELL ALONG THE GUTTER, TRUE SCALE (1:1)")
    b.cut(WY, ["panel", "pool", "ground", "shim-gutter"], fasteners=False)
    b.line([T.WX - 118, T.WX, T.WX + 118], [T.floor(q, T.YG) for q in (T.WX - 118, T.WX, T.WX + 118)], color=FLOOR, lw=1.1, zorder=3)
    b.dh(T.W0, T.W1, y + 44, "180mm WELL", ref=gz)
    b.lead(T.WX - 60, 4, x + 20, y + 34, "WELL, 6.4mm deep below the gutter floor", color=WATER)
    b.dv(x + 176, gz, e, f"{fmt_mm(OFF)}", right=True, shift=9)
    b.lead(T.WX + 95, T.floor(T.WX + 95, T.YG), x + 196, y + 34, "floor edge, beyond", color=FLOOR)
    x, y = 90, 66
    v, lap, edge, d = join(s, x, y, 2, 0, "HOW THE GUTTER'S WATER CROSSES THE JOIN, TRUE SCALE (2:1): seam 1, along the gutter's middle; seam 2 mirrors it")
    g = lambda q: T.gutter(q, 0)
    v.dv(x - 6, g(edge + 45), g(edge + 45) + DROP, f"{fmt_mm(DROP)} STEP", ref=lap - 118)
    v.lead(lap - d * 100, g(lap - 100) - 0.7, x + 20, y + 44, "END PANEL, on top, falls 1:400")
    v.lead(lap - d * 30, g(lap - 30) + T.lift(0, lap - 30) - 0.7, x + 150, y + 44, f"bends down {fmt_mm(T.DIP)} onto the lap over its last\n{T.CLIMB}mm, the shim planed as much")
    v.lead(edge + d * 40, g(edge + 40) - 0.7, x + 372, y + 44, "MIDDLE PANEL, underneath,\nfalls on to the well")
    v.lead(lap - d * 62, g(lap - 62) + 0.8, x + 60, y - 12, f"THE WATER WHILE THE JETS RUN, about {fmt_mm(t.PROC_TRAY_GUTTER_FLOW)} deep. The metal falls\nall the way to the edge, so nothing stays once they stop", color=WATER, ha="left")
    v.lead(edge + d * 9, g(edge + 9) + 3.6, x + 330, y - 12, f"a weir: it drops {fmt_mm(T.TS + T.BED)} off the lap's edge\nonto the middle panel", color=WATER, ha="left")
    s.notes(["DETAILS", "1. Upper views: heights are drawn four times full size and lengths reduced, so the 1:400 and 1:200 falls can be read. Lower views: the same cuts at true scale.",
             f"2. Seams: the end panels, floor and gutter, lie {fmt_mm(DROP)} higher than the middle one, so the metal never rises on the water's way. The silicone bead slopes down from the lap's edge, never above it.",
             "3. Checkpoint, before the shims are bonded: pour 1 L at each end of the gutter. After five minutes no water stands behind either join."],
            ["FLOOR HEIGHT", f"4. The end panels' floor stands 20mm above the container floor at the near rim, the middle panel's {fmt_mm(20 - DROP)}. The gutter offset ({fmt_mm(OFF)}), its fall ({GFALL}), the pressed well (6.4mm) and the 1.5mm sheet all fit inside it."])
    return s


SHEETS = {f"tray-slope-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4), 1)}
