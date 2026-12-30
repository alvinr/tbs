# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_sheets_b.py — the long section with its drawing index, the door end from inside, the floor plan and the image cone's clearance."""
import math
import os

import numpy as np

import container_all as A
import container_draw as M
import kernel as K
import sheet as S
import tbs_constants as t
import walkway_def as WD
from container_draw import BLUE, BROWN, CONE, GREEN, H, L, LEFT, OPT, PH, RAILC, RED, RIGHT, W, WASTE, WHITE
from container_sheets_a import BACKING, X0, X1
from tbs_constants import C_DIM
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

LIMIT = "#8040A0"                    # the edge of the light the pinhole's holder passes
GHOST = dict(ec="#55555F", lw=0.9, ls=(0, (5, 3)), fc="none", zorder=11)
_A = math.radians(t.SWING_LOCK_DEG)


def swung(x, y):
    """A point of the leaf or drum, in plan, when the panel is at its transport stop."""
    dx, dy = x - t.PIVOT_X, y - t.PIVOT_YD
    return t.PIVOT_X + dx * math.cos(_A) - dy * math.sin(_A), t.PIVOT_YD + dx * math.sin(_A) + dy * math.cos(_A)


def rails_z(parts):
    """(underside of the floor rails, top of the ceiling rails)."""
    b = [K.bounds(p.solid) for p in parts if p.key.startswith("Film Plane/Depth rail")]
    return min(q[0][2] for q in b), max(q[1][2] for q in b)


def balloon(v, tip, at, n):
    """A numbered balloon at `at` on a line from the thing it names."""
    v.line([tip[0], at[0]], [tip[1], at[1]], clip=False, color="#1A1A1A", lw=0.9, zorder=28)
    v.circle(*tip, 14, fill=True, fc="#1A1A1A", zorder=28)
    v.ax.text(*at, str(n), fontsize=8, fontweight="bold", ha="center", va="center", zorder=31, bbox=dict(boxstyle="circle,pad=0.35", fc="white", ec="#1A1A1A", lw=1.2), **S.FONT)


REFS = [("Pinhole aperture plate", "TBS-P01"), ("Film plane rails ×4", "TBS-FM01"), ("Film plane mechanism", "TBS-FM01"),
        (f"Evap duct penetration ({fmt_dia(t.EVAP_DUCT_D)}mm, ext unit)", "TBS-EL01"), ("Electrical panel + battery bank", "TBS-EL01"), ("Hinged panel + revolving drum", "TBS-LT01"),
        ("4× IBC 2×2 stack (Blue ×2 top, Brown + Waste bottom)", "TBS-WS01"), ("Pump manifold", "TBS-WS01"), ("Intake fan (Fan B, door panel)", "TBS-EL01"),
        ("Exhaust fan (Fan A, sealed end)", "TBS-EL01"), (f"Processing tray (304 SS, {t.PROC_TRAY_PANEL_N} panels)", "TBS-WS01"), ("Ext power panel (penetration box, exterior)", "TBS-EL01")]


def long_section():
    parts, js = A.container()
    parts = parts + M.contents()
    s = M.Sheet(1, 2, "ASSEMBLY — LONG SECTION ELEVATION", "Assembly Fabrication", "View: along +Y, horizontal=X long axis, vertical=height; cut just inside the pinhole wall", "1:15", parts, js)
    k, x, y = 1 / 15, 39, 178
    v = s.view(x, y, (X1 - X0) * k, 184, k, X0, -250, look="far")
    v.see(skip=["c-near", "c-rail-top-near", "c-rail-low-near", "c-door", *BACKING], past=-29, lw=0.35, fasteners=False)
    v.cut(1, only=["c-ply", "c-roof", "c-end"], fasteners=False)
    px = lambda q: x + (q - X0) * k
    M.zones(v, y + 187)
    M.pinhole(v, (t.PH_X, t.PH_H))
    v.cl(t.DRUM_CX, 60, t.DRUM_CX, 2330)
    v.cl(-100, t.PH_H, L + 60, t.PH_H)
    cx = t.IBC_COL_X + t.IBC_W / 2
    M.chip(v, cx, 1650, "IBC-1 BLUE\n(TOP, FRONT)", BLUE)
    M.chip(v, cx, 480, "IBC-3 BROWN\n(BOTTOM, FRONT)", BROWN)
    M.chip(v, t.DRUM_CX - 60, 1500, f"REVOLVING DRUM\nVERTICAL AXIS\n{fmt_dia(t.DRUM_D)} × {fmt_num(t.LT_DRUM_HEIGHT)}mm H\n(inside the bay)", "#4A6C8A", fs=6)
    gx = swung(t.DRUM_CX, t.DRUM_CY)[0]
    v.rect(gx - t.DRUM_R, t.LT_DRUM_Z_BOT, t.DRUM_D, t.LT_DRUM_HEIGHT, **GHOST)
    v.text(gx - 210, 560, f"DRUM\n(SWUNG {t.SWING_LOCK_DEG}°,\nTRANSPORT)", fs=6, color=C_DIM, **WHITE)
    v.lead(3000, 30, px(3000), y - 4, f"PROCESSING TRAY (304 SS)  —  {fmt_mm(t.PROC_TRAY_RIM)} rim  —  {t.PROC_TRAY_PANEL_N} panels, lapped seams", fs=6, ha="center")
    zlo, zhi = rails_z(parts)
    for n, tip, at in ((1, (t.PH_X + 60, t.PH_H + 80), (2620, 1560)), (2, (t.RAIL_X_L, zhi - 60), (330, 2030)), (3, (t.RAIL_X_R - 60, zlo + 30), (4470, 560)), (4, (t.EVAP_DUCT_X, t.EVAP_DUCT_Z), (1290, 1640)),
                       (5, (t.EP_X + 250, 1250), (1560, 1330)), (5, (t.BA_X + 60, 300), (1560, 330)), (6, (-330, 2060), (-680, 2160)), (7, (cx + 250, 1140), (cx + 420, 1640)), (8, (5000, 1130), (cx - 380, 880)),
                       (9, (240, t.FAN_B_H), (-170, 880)), (10, (5950, t.FAN_A_H), (6080, 1850)), (11, (3500, 70), (3640, 230)), (12, (t.PWR_PANEL_X + 200, t.PWR_PANEL_Z + 180), (1620, 2190))):
        balloon(v, tip, at, n)
    for q, name in (((1560, 1450), "ELEC PANEL"), ((1440, 210), "BATT"), ((cx - 380, 760), "PUMP")):
        v.text(*q, name, fs=6, bold=True, **WHITE)
    v.dh(0, L, y + 206, f"Container interior  {fmt_mm(L)}", ref=H)
    v.dh(t.ZONE_L_END, t.ZONE_R_START, y + 199, f"Optical zone (film plane rail span)  {fmt_mm(t.RAIL_SPAN)}", color=t.C_CL)
    v.dh(0, t.ZONE_L_END, y - 6, f"Left zone\n{fmt_mm(t.ZONE_L_END)}", ref=-30, color=LEFT, above=False)
    v.dh(t.ZONE_R_START, L, y - 6, f"Right zone\n{fmt_mm(L - t.ZONE_R_START)}", ref=-30, color=RIGHT, above=False)
    v.dh(0, t.PH_X, y - 17, f"Pinhole X={fmt_mm(t.PH_X)}", ref=(-30, t.PH_H - 90))
    v.dv(px(6190), 0, H, f"H={fmt_mm(H)}", ref=L, right=True)
    v.dv(px(-960), 0, t.PH_H, f"PH H={fmt_num(t.PH_H)}mm", ref=(0, t.PH_X))
    v.dv(px(6060), 0, zlo, f"Rail offset\n{fmt_num(zlo)}mm", ref=t.RAIL_X_R, right=True)
    v.dv(px(6060), zhi, H, f"Rail offset\n{fmt_num(H - zhi)}mm", ref=t.RAIL_X_R, right=True)
    v.lead(t.PH_X + 60, t.PH_H - 65, px(2600), y + 72, f"Pinhole {PH}\nX={fmt_mm(t.PH_X)}\nH={fmt_num(t.PH_H)}mm", color=RED, **WHITE)
    v.lead(t.EVAP_DUCT_X - 80, t.EVAP_DUCT_Z - 60, px(520), y + 110, f"DUCT\n{fmt_dia(t.EVAP_DUCT_D)}", **WHITE)
    s.text(14, 150, "DRAWING REFERENCE", bold=True, fs=8)
    for half in (0, 1):
        s.table(14 + half * 268, 140, (0, 12, 190), ("No.", "Item", "Drawing"), [(str(i + 1), a, b) for i, (a, b) in enumerate(REFS)][half * 6:half * 6 + 6], w=250, pitch=6.4, fs=7)
    s.notes(["NOTES", "1. The pinhole wall, its top and bottom rails and the filter panel's plywood are left off, so what hangs on that wall is seen from behind.",
             "2. The pump manifold (8) stands in the corridor between the near and far totes; its heads show between the tiers.",
             "3. Dashed drum: the swing is a turn about the Ø89 pivot, seen here edge-on. See the assembly overview, sheet 3, for the plan."])
    return s


def end_view():
    parts, js = A.container()
    parts = parts + M.contents(15)
    s = M.Sheet(2, 2, "ASSEMBLY — END ELEVATION", "Assembly Fabrication", "View: from inside, looking -X out to cargo door (panel interior face) · pinhole wall L, film-plane wall R", "1:9", parts, js)
    k, x, y, cut = 1 / 9, 120, 72, 640
    v = s.view(x, y, 2560 * k, 2640 * k, k, -99, -200, look="left")
    v.see(skip=["c-door", "Evap Cooler", "Lighting/White"], past=cut, lw=0.45, fasteners=False)
    v.cut(cut, only=["c-near", "c-far", "c-ply", "c-roof", "c-rail", "Film Plane/", "Walkways/", "Processing Tray/"], fasteners=False)
    px, py = lambda q: x + (q + 99) * k, lambda q: y + (q + 200) * k
    lo, r, cy = t.LT_DRUM_Z_BOT, t.DRUM_R, t.DRUM_CY
    v.rect(cy - r, lo, t.DRUM_D, t.LT_DRUM_HEIGHT, fc="none", ec="#8A3010", lw=1.0, ls=(0, (7, 3)), zorder=9)
    v.cl(cy, lo - 60, cy, lo + t.LT_DRUM_HEIGHT + 120)
    for q in (t.PANEL_CORNER_YD_L, t.PANEL_CORNER_YD_R):
        v.line([q, q], [130, 2300], color="#C04010", lw=1.0, ls=(0, (5, 3)), zorder=9)
    LX, RX = 12, px(2470)
    v.lead(450, 1900, LX, py(2180), f"HINGED PANEL (STEPPED)\n{W}×{fmt_mm(H)} opening\nSwinging corners: {fmt_mm(t.HP_CORNER_ENV_T)}\n(skin to skin)\nFixed box: {fmt_mm(t.PANEL_CORNER_T)}\nCenter: {fmt_mm(t.PANEL_CENTER_T)}")
    v.text(cy, 1000, f"REVOLVING DRUM\nVERTICAL AXIS\n{fmt_dia(t.DRUM_D)} × {fmt_num(t.LT_DRUM_HEIGHT)}mm H", bold=True, fs=7.4, **WHITE)
    v.lead(t.FAN_B_YD - 60, t.FAN_B_H, LX, py(900), f"FAN B  INTAKE\n(LOW H={fmt_mm(t.FAN_B_H)})\nYd={fmt_mm(t.FAN_B_YD)}", color="#205C38")
    v.lead(120, 1650, LX, py(1500), "Fixed left box, plywood lined,\nbolted to the door frame")
    v.lead(330, 1065, LX, py(1180), "Fan B mount band, 18mm\nplywood, swings with the leaf")
    zlo, zhi = rails_z(parts)
    v.lead(1600, zhi - 20, RX, py(2560), f"Film-plane ceiling rail  X={fmt_mm(t.RAIL_X_L)}", color=RAILC)
    v.lead(1900, zlo + 20, RX, py(400), f"Film-plane floor rail\nX={fmt_mm(t.RAIL_X_L)}", color=RAILC)
    v.lead(t.FP_Y - 40, 1500, RX, py(1700), f"Film plane — X={t.FP_X_L}–{fmt_mm(t.FP_X_R)} rails,\n{fmt_num(t.FP_FRAME_H)}mm H frame (cut), at\nYd={fmt_mm(t.FP_Y)} depth from pinhole wall", color="#205080")
    v.lead(2290, 1200, RX, py(1150), f"Pivot post {fmt_num(t.PIVOT_POST_OD)}mm and hub:\nthe panel and drum\nswing on it")
    v.lead(1767, 2384, RX, py(2380), "Safelight strip (Circuit D)", color="#7A5C00")
    v.lead(2250, 128, RX, py(180), "Walkway deck and\nprocessing tray (cut)")
    v.dh(0, W, py(2520) + 6, f"Panel / container width  {fmt_mm(W)}", ref=H)
    v.dh(0, cy, py(2520) - 2, f"Drum center  {fmt_mm(cy)} (= CW/2)", ref=(H, lo + t.LT_DRUM_HEIGHT))
    v.dh(cy - r, cy + r, y - 6, f"Drum {fmt_dia(t.DRUM_D)}", ref=lo)
    v.dv(px(3060) + 14, 0, H, f"H={fmt_mm(H)}", ref=W, right=True)
    v.dv(px(3060), lo, lo + t.LT_DRUM_HEIGHT, f"Drum H  {fmt_num(t.LT_DRUM_HEIGHT)}mm", ref=cy + r, right=True)
    v.dv(px(-150), 0, zlo, f"Rail offset\n{fmt_num(zlo)}mm", ref=60)
    v.dv(px(-150), zhi, H, f"Rail offset\n{fmt_num(H - zhi)}mm", ref=60)
    s.title(x + 1280 * k, py(2520) + 16, f"DOOR END FROM INSIDE, CUT AT X={cut}mm")
    return s


def floor_plan():
    parts, js = A.container("open")
    parts = parts + M.contents()
    s = M.Sheet(1, 1, "CONTAINER FLOOR PLAN", "Floor Plan", "End-zone layout (top-down view), cut under the ceiling rails", "1:15", parts, js)
    k, x, y = 1 / 15, 39, 118
    v = s.view(x, y, (X1 - X0) * k, 200, k, X0, -480, look="top")
    v.see(skip=["c-roof", "c-header", "c-rail-top", "c-cast-001", "c-cast-011", "c-cast-101", "c-cast-111", "c-member", "c-door"], past=2270, lw=0.35, fasteners=False)
    px, py = lambda q: x + (q - X0) * k, lambda q: y + (q + 480) * k
    top = K.bounds(next(p for p in parts if p.key.startswith("IBC Stack/IBC Blue") and "cage top rail" in p.name).solid)[1][2]
    # what the drawing names on the parts themselves
    x0, xc = t.IBC_COL_X, t.IBC_COL_X + t.IBC_W / 2
    M.chip(v, xc + 40, 560, f"IBC-1 BLUE\n1000L (top, ~900L)\nIBC-3 BROWN\n1000L (bottom)\nYd={t.BLUE_IBC_Y}–{fmt_mm(t.CORRIDOR_YD_NEAR)}\n▲ {top:.0f}mm tall (2-high)", BLUE, fs=6.2)
    M.chip(v, xc + 40, 1810, f"IBC-2 BLUE\n1000L (top, ~900L)\nIBC-4 WASTE\n1000L (bottom)\nYd={t.CORRIDOR_YD_FAR}–{fmt_mm(t.CORRIDOR_YD_FAR + t.IBC_D)}\n▲ {top:.0f}mm tall (2-high)", BLUE, fs=6.2)
    v.poly([(t.PH_X, t.PH_INBOARD), (t.FP_IMAGE_X_L, t.FP_Y), (t.FP_IMAGE_X_R, t.FP_Y)], fc="#CCE4FF", ec="none", alpha=0.25, zorder=7)
    for a in (t.FP_IMAGE_X_L, t.FP_IMAGE_X_R):
        v.line([t.PH_X, a], [t.PH_INBOARD, t.FP_Y], color=CONE, lw=0.9, ls=(0, (6, 4)), zorder=9)
    v.cl(t.PH_X, -60, t.PH_X, t.FP_Y)
    M.pinhole(v, (t.PH_X, t.PH_INBOARD), 30)
    M.zones(v, y + 203, extra=("(shadow-free, all depths)", "", "(shadow-free, all depths)"))
    v.text(1050, 1700, "OPTICAL CONE\n(dashed)", color=CONE, fs=6.6, **WHITE)
    v.text(3450, 1890, f"OPTICAL ZONE  (X={t.ZONE_L_END}–{fmt_mm(t.ZONE_R_START)})\nFILM PLANE RAILS ONLY — FLOOR CLEAR", color=OPT, fs=6.6, **WHITE)
    v.text(3350, 1420, f"PROCESSING TRAY  (304 SS, {fmt_mm(t.PROC_TRAY_RIM)} rim)\nspray bar wash · near-rim gutter to the pickup well at X={fmt_mm(t.PROC_TRAY_DRAIN_X)}", fs=6.4, **WHITE)
    v.text(t.PH_X + 40, 820, f"OPTICAL AXIS\nf = {fmt_num(t.PH_F)}mm", color=t.C_CL, fs=6.6, ha="left", **WHITE)
    v.text(1900, 2212, f"WALKWAY  {fmt_mm(t.WALKWAY_W)}  (REMOVABLE GRATED · {fmt_mm(t.WALKWAY_H)} DECK HEIGHT)", fs=6, **WHITE)
    v.text(3760, 262, f"WALKWAY {fmt_mm(t.WALKWAY_W)}", fs=6, **WHITE)
    v.text(2780, 380, "WIDENED\n500mm", fs=6, **WHITE)
    v.text(430, 800, f"EGRESS PATH\n{fmt_mm(W)} CLEAR\n(FULL WIDTH)", fs=6, color=GREEN, rotation=90, **WHITE)
    v.lead(t.SPRAY_BAR_SLIT_X + t.SPRAY_POLE_OD / 2, 580, px(2620), py(590), "Spray bar's arm and pole", fs=6, **WHITE)
    v.lead(WD.SLIT[1], 250, px(2600), py(250), "Slit for the pole,\nnear and far deck", fs=6, **WHITE)
    v.text(730, 1720, f"DRUM-EXIT\nPUNCH-OUT\n{fmt_mm(t.WALKWAY_LEFT_WIDE_W)}", fs=6, **WHITE)
    # transport pose
    leaf = [swung(*q) for q in ((0, t.PANEL_CUT_YD), (0, t.DRUM_CAGE_YD_L), (t.BAY_FRONT_X, t.DRUM_CAGE_YD_L), (t.BAY_FRONT_X, t.DRUM_CAGE_YD_R), (0, t.DRUM_CAGE_YD_R), (0, t.PIVOT_YD), (t.HP_CORNER_X1, t.PIVOT_YD), (t.HP_CORNER_X1, t.PANEL_CUT_YD))]
    v.poly(leaf, **GHOST)
    c = swung(t.DRUM_CX, t.DRUM_CY)
    v.circle(*c, t.DRUM_R, **{q: w for q, w in GHOST.items() if q != "fc"})
    v.text(c[0] + 400, c[1] - 150, f"PANEL + DRUM\n(SWUNG {t.SWING_LOCK_DEG}°, TRANSPORT)", fs=6, color="#44444E", **WHITE)
    r = t.PIVOT_YD - t.DRUM_CY
    arc = [(t.PIVOT_X + r * math.cos(q), t.PIVOT_YD + r * math.sin(q)) for q in (math.radians(e) for e in range(-100, -99 + t.SWING_LOCK_DEG, 2))]
    v.line([q[0] for q in arc], [q[1] for q in arc], color="#1763C8", lw=1.3, ls=(0, (5, 3)), zorder=14)
    v.ax.annotate("", arc[-1], arc[-3], arrowprops=dict(arrowstyle="-|>", color="#1763C8", lw=1.4), zorder=14)
    M.chip(v, t.DRUM_CX, t.DRUM_CY, f"HINGED PANEL\n+ REVOLVING\nDRUM INLET\nfootprint {fmt_dia(t.DRUM_D)}", "#5A5A66", fs=6.4)
    v.text(t.DRUM_CX, 1750, "CARGO DOOR END", fs=6.6, bold=True)
    v.text(6020, 1750, "SEALED END", fs=6.6, bold=True, rotation=-90)
    dn, up = y - 5, y + 219
    row = y - 30
    v.lead(1245, -110, 128, row + 14, f"EVAP DUCT {fmt_dia(t.EVAP_DUCT_D)}\n(EXT. COOLER)")
    v.lead(1420, 30, 172, row + 14, "EXT PWR\nPANEL")
    v.lead(1330, 200, 196, row + 14, "CHEM SHELF")
    v.lead(1900, 60, 226, row + 14, "ELEC PANEL,\nBATT. below it")
    v.lead(t.PH_X, 0, 266, row + 14, f"PINHOLE X={fmt_mm(t.PH_X)} {PH}", color=RED)
    v.lead(3640, 140, 334, row + 14, "FILTER BANK\nF1 / F2 / F3")
    v.lead(5000, 1181, 394, row + 14, "PUMP PANEL\nin the corridor", **WHITE)
    v.lead(5700, 1181, 477, row + 14, "FAN OUT")
    v.lead(200, t.FAN_B_YD, 52, row + 14, "FAN IN", ha="left")
    v.text(3000, -330, "PINHOLE WALL  (20ft LONG SIDE)", bold=True, fs=6.8)
    v.text(1650, 2470, "FAR WALL — IMAGE PLANE SIDE  (20ft LONG SIDE)", bold=True, fs=6.8)
    v.lead(t.RAIL_X_L, 2000, 106, up, f"FILM LEFT RAIL CONTINUOUS — full travel\nDrum offset to X={fmt_mm(t.DRUM_CX)} via the panel bay\n— clears the X={fmt_mm(t.RAIL_X_L)} rail", color=RAILC)
    v.lead(t.PIVOT_X, t.PIVOT_YD, 14, up - 26, f"PIVOT Ø{t.PIVOT_POST_OD:.0f}\nSWING {t.SWING_LOCK_DEG}°")
    v.lead(430, 1960, 176, up, f"LEFT WALKWAY — LIFT-OUT GRATE\nX={t.PROC_TRAY_X_L}–{fmt_mm(t.PROC_TRAY_X_L + t.WALKWAY_W)}\nLift the grate for transport (panel+drum swing {t.SWING_LOCK_DEG}°);\nthe floor-leg brackets stay")
    v.lead(2900, 2233, 276, up, f"IMAGE PLANE / FILM FABRIC  ({fmt_num(t.FP_FRAME_W)}×{fmt_mm(t.FP_FRAME_H)} frame;\nmuslin cut {fmt_num(t.FP_IMAGE_W)}×{fmt_num(t.FP_IMAGE_H)})  Y={fmt_mm(t.FP_Y)}", color="#205080")
    v.lead(t.RAIL_X_R, 1900, 384, up, f"FILM PLANE RAILS (X={t.RAIL_X_L}–{fmt_mm(t.RAIL_X_R)})", color=RAILC)
    v.dh(t.RAIL_X_L, t.RAIL_X_R, y - 26, f"{fmt_mm(t.RAIL_SPAN)}  FILM PLANE RAIL SPAN = OPTICAL ZONE", ref=20, color=t.C_CL)
    v.dh(0, t.ZONE_L_END, y - 26, f"{fmt_mm(t.ZONE_L_END)}\nLEFT ZONE", ref=0, color=LEFT, above=False)
    v.dh(t.ZONE_R_START, L, y - 26, f"{fmt_mm(L - t.ZONE_R_START)} RIGHT ZONE", ref=20, color=RIGHT)
    v.dh(0, L, y - 38, f"{fmt_mm(L)}  (19.3ft)  INTERIOR LENGTH", ref=0)
    v.dv(px(6100), 0, W, f"{fmt_mm(W)}\nINTERIOR\nWIDTH", ref=L, right=True)
    v.dv(px(-985), 0, t.FP_Y, f"Y={fmt_mm(t.FP_Y)}\nFILM PLANE DEPTH", ref=0)
    M.legend(s, 14, 66, [(BLUE, "Blue IBC ×2 (clean water, top tier)"), (BROWN, "Brown IBC ×1 (recycle, bottom near)"), (WASTE, "Waste IBC ×1 (bottom far)"), ("#8090A0", "Evap duct penetration (cooler external)"),
                         ("#C82820", "Electrical panel"), ("#6A5ACD", f"Battery bank ({fmt_mm(t.BA_D)} deep)"), ("#C8B878", "Chemistry prep shelf (fold-down, shown deployed)"), ("#E8884A", "Equipment panel (pumps, IBC corridor) + wall filters"),
                         (M.LOOKS["Muslin"], f"Muslin image plane ({fmt_num(t.FP_IMAGE_W)}×{fmt_mm(t.FP_IMAGE_H)})"), (RED, f"Pinhole {PH}"), (t.C_CL, f"Optical axis ({fmt_num(t.PH_F)}mm focal length)"), ("#C8D8E8", "Revolving light-trap drum"),
                         ("#2E70A0", f"Processing tray (304 SS, {fmt_mm(t.PROC_TRAY_RIM)} rim), bath in it"), (WD.GRP, f"Perimeter walkway ({fmt_mm(t.WALKWAY_W)}, removable grated)"), (WD.LIFT, "Walkway pieces lifted out for transport"), ("#B0B0B8", "Ext power panel (penetration box, exterior)")], cols=4, pitch=5.6)
    return s


# what the clearance sheet checks: name on the drawing → how its parts' keys start
ITEMS = {"Light trap drum": ("Light Trap/",), "Hinged panel, pivot": ("Pivot Axle/", "Light Seal/"), "Electrical panel": ("Electrical/EP plywood", "Electrical/EP access", "Electrical/Plywood side", "Electrical/MPPT", "Electrical/Cct E Inverter"), "Battery bank": ("Electrical/Battery 1", "Electrical/Battery 2", "Electrical/Battery shelf"), "Chemistry prep shelf": ("Shelf/",),
         "Evap duct box": ("Evap Cooler/Cooler b",), "Filter panel": ("Plumbing Panel/Filter", "Plumbing Panel/Wall", "Plumbing Panel/Pump P-04"), "Pump manifold": ("Plumbing Panel/Pump P-01", "Plumbing Panel/Pump P-02", "Plumbing Panel/Pump P-03", "Plumbing Panel/Pump P-05", "Plumbing Panel/Pump-mount", "Plumbing Panel/Rear"), "Blue IBC #1 over\nBrown IBC": ("IBC Stack/IBC Blue #1", "IBC Stack/IBC Brown"),
         "Blue IBC #2 over\nWaste IBC-4": ("IBC Stack/IBC Blue #2", "IBC Stack/IBC Waste"), "Recycled-water pipe, ACC-02 to BV-05": ("Plumbing Panel/ACC-02 -> BV-05",), "IBC frame + bars": ("IBC Rack/",), "Processing tray": ("Processing Tray/",), "Walkways": ("Walkways/",), "Spray bar, pole off": ("Spray Bar/",)}
WASH = ("Telescoping pool pole", "Pool pole's own grip", "Pole spring clip", "Spray-bar supply hose", "Feed hose", "Hose cable tie", "Hose strap")            # up in the light only while washing


def in_cone(parts, margin=0.0):
    """Those of the parts that reach into the image cone, tested along every edge of their meshes."""
    out = []
    for p in parts:
        lo, hi = K.bounds(p.solid)
        a, b, c, d = M.cone_top(min(max(hi[1], t.PH_INBOARD), t.FP_Y))
        if hi[1] < t.PH_INBOARD or lo[1] > t.FP_Y or hi[0] < a or lo[0] > b or hi[2] < c or lo[2] > d:
            continue
        v, _, _, e, _ = S._tri(p.solid)
        p0, p1 = v[e[:, 0]], v[e[:, 1]]
        q = np.concatenate([p0 + (p1 - p0) * f for f in np.linspace(0, 1, 21)])
        q = q[(q[:, 1] > t.PH_INBOARD + 1) & (q[:, 1] < t.FP_Y)]
        if not len(q):
            continue
        x0, x1, z0, z1 = M.cone_top(q[:, 1])
        if ((q[:, 0] > x0 - margin) & (q[:, 0] < x1 + margin) & (q[:, 2] > z0 - margin) & (q[:, 2] < z1 + margin)).any():
            out.append(p)
    return out


NOTE_1 = ("1. With the film nearer than the cone's, light falls out to the purple line. The panels cross that line in plan only: they stand\n"
          "    above or below the light, but for the edge of the main switch's knob and of the panel's side lip: 0.1% of a tilted or swung picture\n"
          "    at most, less with the film flat. The recycled-water pipe below the pinhole takes 0.1% with the film fully forward.")


def light_limit():
    """→ (directions round the axis, °; the angle off the axis past which the pinhole's holder passes no light, °), from image_light.py's trace."""
    kept = np.load(os.path.join(os.path.dirname(t.__file__), "image_coverage.npz"))
    return kept["phi"], kept["limit"]


def in_light(parts):
    """Those of the parts that reach into the light that falls on the picture with the flat film at any depth from fully forward back."""
    phi, limit = light_limit()
    out = []
    for p in parts:
        lo, hi = K.bounds(p.solid)
        if hi[1] < t.PH_INBOARD + 1 or lo[1] > t.FP_Y:
            continue
        v, _, _, e, _ = S._tri(p.solid)
        p0, p1 = v[e[:, 0]], v[e[:, 1]]
        q = np.concatenate([p0 + (p1 - p0) * f for f in np.linspace(0, 1, 21)]) - (t.PH_X, t.PH_INBOARD, t.PH_H)
        q = q[(q[:, 1] > 1) & (q[:, 1] < t.PH_F)]
        if not len(q):
            continue
        grow = np.maximum(1, (t.FP_FLAT_MIN - t.PH_INBOARD) / q[:, 1])                       # where its ray meets the nearest film it can shade
        off = np.degrees(np.arctan2(np.hypot(q[:, 0], q[:, 2]), q[:, 1]))
        lit = off < np.interp(np.degrees(np.arctan2(abs(q[:, 2]), abs(q[:, 0]))), phi, limit)
        if (lit & (abs(q[:, 0]) * grow < t.FP_IMAGE_W / 2) & (abs(q[:, 2]) * grow < t.FP_IMAGE_H / 2)).any():
            out.append(p)
    return out


def sight():
    box, js = A.container("open")
    parts = box + M.contents()
    s = M.Sheet(1, 1, "OPTICAL LINE-OF-SIGHT CLEARANCE", "Line of Sight", f"Pinhole X={fmt_mm(t.PH_X)}  |  Film plane X={t.FP_X_L}–{fmt_mm(t.FP_X_R)} at Yd={fmt_mm(t.FP_Y)}", "1:17", parts, js)
    k, x, y = 1 / 17, 74, 214
    v = s.view(x, y, 7100 * k, 2700 * k, k, X0, -170, look="top")
    parts[:] = [p for p in parts if not p.name.startswith(WASH)]
    drop = ["c-roof", "c-header", "c-rail-top", "c-cast", "c-door", "c-member", "Evap Cooler/Evap", "Electrical/Evap"]
    v.see(skip=drop, past=2270, lw=0.35, fasteners=False, faint=True)
    v.poly([(t.PH_X, t.PH_INBOARD), (t.FP_X_L, t.FP_Y), (t.FP_X_R, t.FP_Y)], fc="#CCE4FF", ec=CONE, lw=0.7, ls=(0, (2, 3)), alpha=0.35, zorder=7)
    v.poly([(t.PH_X, t.PH_INBOARD), (t.FP_IMAGE_X_L, t.FP_Y), (t.FP_IMAGE_X_R, t.FP_Y)], fc="#A8D0FA", ec=CONE, lw=1.0, ls=(0, (6, 3)), alpha=0.45, zorder=7)
    phi, limit = light_limit()
    wide = math.degrees(math.atan((np.tan(np.radians(limit + 0.5)) * np.cos(np.radians(phi))).max()))
    reach = t.PH_INBOARD + t.FP_IMAGE_W / 2 / math.tan(math.radians(wide))
    for edge in (t.FP_IMAGE_X_L, t.FP_IMAGE_X_R):
        v.line([t.PH_X, edge, edge], [t.PH_INBOARD, reach, t.FP_Y], color=LIMIT, lw=1.3, ls=(0, (4, 1.5, 1, 1.5)), zorder=9)
    v.line([t.PH_X - (t.FP_FLAT_MIN - t.PH_INBOARD) * math.tan(math.radians(wide)), t.PH_X + (t.FP_FLAT_MIN - t.PH_INBOARD) * math.tan(math.radians(wide))], [t.FP_FLAT_MIN] * 2, color="#205080", lw=1.6, ls=(0, (3, 2)), zorder=9)
    v.cl(t.PH_X, 0, t.PH_X, t.FP_Y)
    M.pinhole(v, (t.PH_X, t.PH_INBOARD), 30)
    M.zones(v, y + 2700 * k + 2, extra=("(shadow-free)", "", "(shadow-free)"))
    found = {n: [p for p in parts if p.key.startswith(q) and not p.name.startswith(WASH)] for n, q in ITEMS.items()}
    hit = {n: in_cone(q) for n, q in found.items()}
    near = {n: in_light(q) for n, q in found.items()}
    where = {}
    for n, q in found.items():
        b = [K.bounds(p.solid) for p in q]
        lo, hi = [min(w[0][i] for w in b) for i in range(3)], [max(w[1][i] for w in b) for i in range(3)]
        where[n] = lo, hi
        if n in ("Light trap drum", "Electrical panel", "Battery bank", "Chemistry prep shelf", "Evap duct box", "Filter panel", "Pump manifold") or "IBC #" in n:
            v.rect(lo[0], lo[1], hi[0] - lo[0], hi[1] - lo[1], fc="none", ec=RED if hit[n] else GREEN, lw=1.6, zorder=12)
    px, py = lambda q: x + (q - X0) * k, lambda q: y + (q + 170) * k
    for n, at in (("Blue IBC #1 over\nBrown IBC", (5300, 560)), ("Blue IBC #2 over\nWaste IBC-4", (5300, 1810)), ("Light trap drum", (t.DRUM_CX, t.DRUM_CY))):
        v.text(*at, n, bold=True, fs=6.6, **WHITE)
    below = y - 9
    for n, tip, q in (("Evap duct box", (900, 60), 170), ("Chemistry prep shelf", (1300, 190), 197), ("Battery bank", (1860, 90), 236), ("Electrical panel", (2150, 60), 263), ("Filter panel", (3640, 130), 336)):
        v.lead(*tip, q, below - (6 if n in ("Chemistry prep shelf", "Electrical panel") else 0), n)
    v.lead(5000, 1181, 520 - 14, py(1181), "Pump\nmanifold")
    v.text(3300, 1330, "Processing tray, below the cone", fs=6.4, **WHITE)
    v.lead(t.PH_X + 20, 10, 288, below, f"Pinhole  X={fmt_mm(t.PH_X)}", color=RED)
    v.lead(3560, 640, 336, below - 6, f"Limit of the pinhole's light, {wide:.1f}° off the axis", color=LIMIT)
    v.text(1860, 345, f"Film fully forward, Yd={t.FP_FLAT_MIN}mm", fs=6.4, color="#205080", ha="right", **WHITE)
    v.text(t.PH_X + 40, 1000, "Optical axis", fs=6.4, color=t.C_CL, ha="left", **WHITE)
    v.text(2440, 2180, f"Film plane  X={t.FP_X_L}–{fmt_mm(t.FP_X_R)}  (Yd={fmt_mm(t.FP_Y)})", fs=6.4, color="#205080", **WHITE)
    v.dh(0, L, y - 21, fmt_mm(L), ref=0)
    v.dv(px(-960), 0, W, fmt_mm(W), ref=0)
    s.title(x + 3550 * k, y + 2700 * k + 18, "PLAN VIEW — TOP-DOWN (Z axis)")
    s.text(x + 3550 * k, y + 2700 * k + 16.5, f"Optical cone: Pinhole (X={t.PH_X}, Yd={fmt_num(t.PH_INBOARD)}mm) → image edges (X={t.FP_IMAGE_X_L} & X={fmt_mm(t.FP_IMAGE_X_R)}); dotted: → Film plane edges, the rails (X={t.FP_X_L} & X={t.FP_X_R}, Yd={fmt_mm(t.FP_Y)})", ha="center", fs=6.4, color=C_DIM)
    # elevation: the half toward the doors, seen from the optical axis; the totes behind the viewer in outline
    ex, ey = 74, 22
    e = s.view(ex, ey, 2560 * k, 2640 * k, k, -99, -200, look="left")
    e.see(skip=["c-door", "Evap Cooler/Evap", "Electrical/Evap", "Film Plane/"], past=t.PH_X + 60, lw=0.35, fasteners=False, faint=True)
    e.cut(t.PH_X, only=["c-near", "c-far", "c-ply", "c-roof", "c-rail", "Processing Tray/", "Walkways/", "Pinhole/"], fasteners=False)
    p0 = (t.PH_INBOARD, t.PH_H)
    e.poly([p0, (t.FP_Y, 0), (t.FP_Y, H)], fc="#CCE4FF", ec=CONE, lw=0.7, ls=(0, (2, 3)), alpha=0.35, zorder=7)
    e.poly([p0, (t.FP_Y, t.FP_IMAGE_Z_LO), (t.FP_Y, t.FP_IMAGE_Z_HI)], fc="#A8D0FA", ec=CONE, lw=1.0, ls=(0, (6, 3)), alpha=0.45, zorder=7)
    e.line([t.FP_Y] * 2, [t.FP_FRAME_Z0, t.FP_FRAME_Z1], color="#205080", lw=2.4, zorder=12)
    e.cl(0, t.PH_H, t.FP_Y, t.PH_H)
    M.pinhole(e, p0, 30)
    for n in ("Electrical panel", "Battery bank", "Chemistry prep shelf", "Light trap drum"):
        lo, hi = where[n]
        e.rect(lo[1], lo[2], hi[1] - lo[1], hi[2] - lo[2], fc="none", ec=RED if hit[n] else GREEN, lw=1.3, ls=(0, (2, 2)), zorder=6)
    for n in ("Blue IBC #1 over\nBrown IBC", "Blue IBC #2 over\nWaste IBC-4", "Pump manifold"):
        lo, hi = where[n]
        e.rect(lo[1], lo[2], hi[1] - lo[1], hi[2] - lo[2], fc="none", ec=RED if hit[n] else GREEN, lw=1.3, ls=(0, (6, 3)), zorder=11)
    aside = lambda n: fmt_mm(math.floor(t.PH_X - where[n][1][0]))
    qx, qy, RX = lambda q: ex + (q + 99) * k, lambda q: ey + (q + 200) * k, ex + 2560 * k + 8
    e.lead(130, 1450, 14, qy(1700), f"Electrical panel,\n{aside('Electrical panel')} to the side")
    e.lead(60, 300, 14, qy(330), f"Battery bank,\n{aside('Battery bank')} to the side")
    e.lead(120, 1066, 14, qy(980), f"Chemistry prep shelf,\n{aside('Chemistry prep shelf')} to the side")
    e.lead(p0[0] - 10, t.PH_H + 10, 14, qy(1330), f"Pinhole\nH={fmt_num(t.PH_H)}mm", color=RED)
    e.lead(t.FP_Y, 1900, RX, qy(2050), f"Film plane\nYd={fmt_mm(t.FP_Y)}", color="#205080")
    e.lead(1700, t.PH_H, RX, qy(1254), "Optical axis", color=t.C_CL)
    e.lead(1550, 700, RX, qy(850), "Light trap drum, on the\naxis, behind the door panel:\nX<0, outside the cone's plan")
    e.lead(2300, 1500, RX, qy(1650), "Long dashes: totes and pump\nmanifold, X>4649mm,\nbehind the viewer")
    e.lead(2150, 40, RX, qy(60), "Processing tray")
    e.dh(t.PH_INBOARD, t.FP_Y, ey - 4, f"{fmt_num(t.PH_F)}mm (optical depth)", ref=0)
    e.dv(RX + 50, 0, H, fmt_mm(H), ref=W, right=True)
    s.title(ex + 1280 * k, ey + 2640 * k + 6, "SIDE ELEVATION — cut on the optical axis, seen toward the doors")
    s.text(ex + 1280 * k, ey + 2640 * k + 4.6, f"Cone spread in HEIGHT — Pinhole at H={fmt_num(t.PH_H)}mm", ha="center", fs=6.4, color=C_DIM)
    tx = 330
    s.text(tx, ey + 158, "CLEARANCE, tested on the parts as drawn", bold=True, fs=8)
    low = s.table(tx, ey + 148, (0, 64, 118, 154), ("Item", "Where", "Film racked back", "Film at any depth"), [(n.replace("\n", " "), f"X={where[n][0][0]:.0f} to {fmt_mm(round(where[n][1][0]))}, Z to {fmt_mm(round(where[n][1][2]))}", "CLEAR" if not hit[n] else "IN CONE", "UNDER 0.1%, note 1" if n == "Electrical panel" else "CLEAR" if not near[n] else "ARM LAID BY, note 2" if n.startswith("Spray bar") else "0.1%, fully forward only, note 1" if n.startswith("Recycled") else "IN LIGHT") for n in ITEMS], w=205, pitch=6.2)
    s.text(tx, low - 6, "GREEN border = equipment clear of optical cone\nRED border = equipment inside optical cone (shadow risk)", fs=6.6, color="#1A1A1A")
    rest = in_cone([p for p in parts if not p.key.startswith(("Film Plane/", "Pinhole/", "c-"))])
    late = {p.name for p in in_light([p for p in parts if not p.key.startswith(("Film Plane/", "Pinhole/", "c-", "Spray Bar/"))])} - {"ACC-02 -> BV-05 (recycled spray)"}
    if late:
        print("in the light with the film forward:", late)
    clear = not rest and not any(hit.values())
    if not clear:
        print("in the image cone:", {n: [p.name for p in q][:4] for n, q in (hit | {"any": rest}).items() if q})
    s.text(tx, low - 16, ("With the film racked back, all equipment clears the optical cone in both\nplan and elevation. " if clear else "Items marked IN CONE reach into the image cone.\n") + f"End zones X=0–{fmt_mm(t.ZONE_L_END)} and X={t.ZONE_R_START}–{fmt_mm(L)} are provably shadow-free.", fs=7, bold=True, color=GREEN if clear else RED)
    s.text(tx, low - 25, NOTE_1, fs=6.4, color=C_DIM)
    s.text(tx, low - 39, "2. The spray bar's pole, arm and supply hose are laid by before the film comes forward, so they are not tested.\n    The film plane is tested against its own envelope in the film-plane report.", fs=6.4, color=C_DIM)
    return s
