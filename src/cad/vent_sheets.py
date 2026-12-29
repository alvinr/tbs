# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""vent_sheets.py — the ventilation's seven sheets, from vent_def.py."""
import math

import electrical_trunk_def as TRUNK
import kernel as K
import part as P
import sheet as S
import tbs_constants as t
import vent_def as D
from shop_views import mm
from tbs_constants import C_CL, C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

GENERATOR = "generate_ventilation_diagram.py"
AIR, HOT = "#2060A0", "#D32F2F"
S.HATCH.setdefault("5052", "\\\\\\\\")
BARE = ("louver", "mesh")


class Sheet(S.Sheet):
    SHEETS, TITLE = 7, "VENTILATION SYSTEM"
    DOC = "TBS-LT · Light Trap & Ventilation"


def air(v, *pts, color=AIR, lw=1.8, **k):
    """An airflow path through points in part mm, with a head on its last leg."""
    color = C_OUT if v.mono else color
    if len(pts) > 2:
        v.line([p[0] for p in pts[:-1]], [p[1] for p in pts[:-1]], color=color, lw=lw, zorder=25, clip=False)
    v.ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=25, annotation_clip=False,
                  arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=11) | k)


def pins(v, *names, at=None):
    """The named fasteners turned into this section; of several in line behind each other, one. `at` keeps those this near the plane."""
    h, _, u, _, n, _ = v.look
    seen = set()
    for j in v.s.js:
        spot = (j.name, round(j.at[h]), round(j.at[u]))
        if j.name in names and spot not in seen and (at is None or abs(j.at[n] - at) < 1):
            seen.add(spot)
            S.symbol(v, j, (j.at[h], j.at[u]), (j.d[h], j.d[u]))


def fan_plan(v, tag, z):
    """Section through a fan on its duct, seen from above: the blades beyond the plane, then everything the plane cuts."""
    v.see([f"{tag}-fan", f"{tag}-rotor"], past=z, fasteners=False, faint=True)
    v.cut(z, fasteners=False)
    pins(v, f"{tag} fan screw", at=z)
    pins(v, f"{tag} adapter bolt")


def sheet2():
    parts, J = D.assembly("a")
    s = Sheet(2, "FAN & BAFFLE DUCT — ASSEMBLY SECTION", "PLAN SECTION 1:2 · DETAILS 1:1, 2:1", parts, J)
    q, z, yc = D.FAN_A, t.FAN_A_H, t.FAN_A_YD
    x, y, k = 60, 92, 1 / 2
    v = s.view(x, y, 238, 232, k, q.x(q.u3) - 14, yc - 232, None, look="top")
    s.title(x + 119, y + 262, "FAN A — PLAN SECTION THROUGH THE FAN AXIS, LOOKING DOWN (1:2)")
    s.text(x + 119, y + 259, "screws above and below the plane are turned into it", fs=6.6, color=C_DIM, ha="center")
    fan_plan(v, "a", z)
    pins(v, "Bracket screw", "Louver box screw")
    v.cl(q.x(q.u3) - 10, yc, q.x(D.BOX_FACE) + 16, yc)
    X = q.x
    L, R, top, bot = x - 6, x + 244, y + 236, y - 4
    # air
    b1, b2 = X(D.U0 + q.depth / 3), X(D.U0 + 2 * q.depth / 3)
    air(v, (X(q.u3) - 60, yc + 30), (X(q.u3) - 4, yc + 30), lw=2.4, color=HOT)
    air(v, (X(q.u2) + 20, yc + 60), (b2 - 22, yc + 60), (b2 - 6, yc + 62), color=HOT, lw=1.2)
    air(v, (b2 + 8, yc + 62), (b2 + 50, yc + 20), (b1 - 8, yc - 62), color=HOT, lw=1.6)
    air(v, (b1 + 8, yc - 62), (X(0) - 16, yc - 30), color=HOT, lw=1.6)
    air(v, (X(D.BOX_FACE) + 14, yc - 30), (X(D.BOX_FACE) + 70, yc - 30), lw=2.4, color=HOT)
    s.text(x - 34, y + 135, "HOT AIR\nFROM THE\nCONTAINER", fs=7, color=HOT, bold=True, ha="center")
    s.text(x + 276, y + 112, "OUTSIDE", fs=7, color=HOT, bold=True, ha="center")
    s.text(x + 20, y + 30, "INTERIOR (container)", fs=8, color=C_DIM, bold=True)
    s.text(R + 4, y + 26, "EXTERIOR", fs=8, color=C_DIM, bold=True)
    v.text((b1 + b2) / 2 + 4, yc + 78, "FLAT BLACK\nPOWDER COAT\nALL INTERIOR\nFACES", color="#707070", fs=6.4, bg=True, style="italic")
    v.lead(b1, yc + 40, x + 146, y + 184, f"Baffle 1 —\n{fmt_mm(D.GAP)} gap\nnear side", ha="left")
    v.lead(b2, yc - 40, x + 60, y + 50, f"Baffle 2 —\n{fmt_mm(D.GAP)} gap\nfar side", ha="right")
    v.lead(X(q.u1) + 0.5, yc + 126, x + 30, top + 14, "Duct walls TURN OUT 90° into the mouth\nflange; the adapter plate butts it (Detail B)", ha="left")
    v.lead(X(q.u2) - 30, yc + 74, L, y + 196, "AXIAL FAN\nOrion OD172SAP-12HHB\n" + f"{t.FAN_FRAME_W}×{t.FAN_FRAME_H}×{fmt_mm(t.FAN_BODY_D)}\nCct A · {t.FAN_DRAW_W:g}W · {t.FAN_CFM} CFM", ha="right")
    v.lead(X(q.u3) + 6, yc - 40, L, y + 84, "12 AWG wiring → Cct A\n→ electrical panel\n(all inside container)", ha="right", color="#666666")
    v.lead(X(-10) + 7.5, yc + 211, x + 150, top + 14, "CONTAINER END WALL\ncorrugated steel, cut", ha="left")
    v.lead(X(2.5), yc + 128, R, y + 214, "WALL BRACKET (L-angle) + #12 drilling screws\n(Detail A)")
    v.lead(X(D.BOX_FACE) - 4, yc + 166, R, y + 196, f"LOUVER BOX FRAME, {fmt_mm(t.FAN_A_BOX_D)} deep hat section,\nsealed over the valleys (blueprint: Sheet 4)")
    v.lead(X(D.BOX_FACE) + 1, yc + 100, R, y + 174, "McMaster 5708N17 louver (NEMA 3R,\nmesh filter) on the box face")
    v.lead(X(D.BOX_FACE + 12), yc + 70, R, y + 150, "mesh filter, behind the opening")
    v.dh(X(q.u1), X(D.U0), bot - 4, f"{fmt_mm(t.DUCT_DEPTH)} (duct depth)", ref=yc - 100, above=False)
    v.dh(X(q.u3), X(q.u2), bot - 4, f"{fmt_mm(t.FAN_BODY_D)}\n(fan body)", ref=yc - 86, above=False)
    v.dh(X(0), X(-t.END_WALL_T), bot - 4, f"{fmt_mm(t.END_WALL_T)}\nwall", ref=yc - 150, above=False)
    v.dh(X(q.u3), X(0), bot - 20, f"{fmt_mm(round(q.u3, 1))} from the wall's inner flats", ref=(yc - 86, yc - 130), above=False)
    xx = X(D.U0 + 262)
    v.dv(v.x + (xx - v.x0) * k, yc - 100, yc + 100, f"{fmt_mm(t.DUCT_HEIGHT)}", lbl_bg=True)
    v.lead(X(-t.END_WALL_T) + 1, yc + t.FAN_A_BOX_TEK, x + 170, y + 214, "at this pitch the corner screws\nmiss the outer crests", color="#B00020", ha="right")
    v.dv(x + 229, yc - D.BORE, yc + D.BORE, f"{fmt_dia(t.FAN_DIAM)} hole", ref=X(-30), right=True)
    # details
    k, x, y = 1, 420, 228
    a = s.view(x, y, 88, 100, k, X(D.U0) - 16, yc + 62, "DETAIL A — WALL SIDE (1:1)", look="top")
    a.cut(z, fasteners=False)
    pins(a, "Bracket screw", "Louver box screw")
    for u in ((X(-t.END_WALL_T - t.FAN_A_BOX_D + t.FAN_A_BOX_T), yc + t.LOUVER_STUD_PX / 2),):
        a.lead(*u, x + 100, y + 58, "6× 1/4in louver studs →\nØ7 holes in the face, nuts\n" + f"inside the box (stud ends\n{fmt_mm(t.FAN_A_BOX_D - t.LOUVER_STUD_L)} short of the wall)", fs=6.2)
    a.lead(X(2.5), yc + 90, x - 8, y + 24, f"Wall mounting BRACKET,\n{fmt_in(D.LEG_T)} plate: wraps around\nthe hole edge", ha="right", fs=6.2)
    a.lead(X(9), yc + D.CORNER, x - 8, y + 66, "4× #12 × 3/4in drilling\nscrews into the wall\n(NO through-bolt)", ha="right", fs=6.2)
    a.lead(X(-20), yc + D.BORE + 3, x + 100, y + 14, "lip through the wall hole,\n" + f"so the hole is cut {fmt_dia(round(t.FAN_DIAM + 2 * D.LEG_T))}", fs=6.2)
    a.lead(X(D.U0 + 0.4), yc + 111, x - 8, y + 48, f"duct wall turned out {fmt_mm(t.DUCT_LIP_W)},\n8× M4×8 into the bracket's\nthreads (Sheet 3)", ha="right", fs=6.2)
    a.lead(X(0) + 1, yc + 150, x + 100, y + 96, "inner flat of the\ncorrugation", fs=6.2)
    k, x, y = 2, 420, 78
    b = s.view(x, y, 88, 112, k, X(q.u2) - 10, yc + 76, "DETAIL B — DUCT MOUTH (2:1)", look="top")
    b.see(["a-fan"], past=z, fasteners=False, faint=True)
    b.cut(z, fasteners=False)
    pins(b, "a adapter bolt")
    pins(b, "a fan screw", at=z)
    b.lead(X(q.u1) - 2.4, yc + 124, x - 8, y + 106, f"fan ADAPTER plate,\n{fmt_in(t.FAN_ADAPTER_T)} 6061-T6", ha="right", fs=6.2)
    b.lead(X(q.u1) + 5, yc + D.CORNER, x + 96, y + 90, "4× M5×16 flat head\n(csk in the plate) + nyloc\nthrough both · same both fans", fs=6.2)
    b.lead(X(q.u1) + 0.4, yc + 107, x + 96, y + 62, "mouth flange, turned out\nof the 22 ga duct wall", fs=6.2)
    b.lead(X(q.u2 + 5), yc + 81, x - 8, y + 30, f"Fan → adapter plate:\n4× M4×8 pan head (zinc)\nthrough the fan's {fmt_mm(t.FAN_FLANGE_T)}\nfront flange, Ø4.3 holes on\nØ162, into M4 taps in the\nplate (tip flush)", ha="right", fs=6.2)
    s.notes(["NOTES", f"1. FAN A — Orion OD172SAP-12HHB AXIAL FAN ({t.FAN_FRAME_W}×{fmt_mm(t.FAN_FRAME_H)}), exhaust, wall-mounted at the far end wall (this sheet). It fixes to the steel wall with a bracket wrapping the hole edge + self-drilling screws.",
             "2. Fan B (intake, cargo-door panel) uses the SAME fan body, a shorter baffle duct and a DIFFERENT fixing: plywood panel via tee-nuts — see SHEET 3; the airflow is reversed there.",
             f"3. Total depth in front of the wall: {fmt_mm(t.DUCT_DEPTH)} baffle duct + {fmt_mm(t.FAN_BODY_D)} fan = {fmt_mm(t.DUCT_DEPTH + t.FAN_BODY_D)}, plus the {fmt_in(D.LEG_T)} leg and the {fmt_in(t.FAN_ADAPTER_T)} plate. Fan B's duct is {fmt_mm(t.FAN_B_DUCT_DEPTH)} deep (Sheet 3).",
             f"4. Shadow margins: Fan A → +{fmt_mm(t.FAN_A_MARGIN)} clear of the image-plane right edge · Fan B → +{fmt_mm(t.FAN_B_MARGIN)} clear of the cone left edge at its Yd.",
             "5. The end wall's corrugation is drawn with an outer crest on the hole, so the bracket's screws meet inner flats; its pitch is the side wall's. Measure both on the container."],
            ["LIGHT-TIGHT",
             "Each baffle is FULL height, welded to the duct top & bottom (no edge gap); the two plates take opposite sides",
             f"({fmt_mm(D.GAP)} air gap each) — air winds left↔right (horizontal S-path) while the line of sight stays blocked.",
             f"The steepest straight line through both gaps leaves the {fmt_dia(t.FAN_DIAM)} bores by the bore edge: keep the bores at {fmt_dia(t.FAN_DIAM)}.",
             "All inside faces flat black powder coat."])
    return s


def sheet3():
    parts, J = D.assembly("b")
    s = Sheet(3, "FAN B MOUNT — PLYWOOD PANEL (TEE-NUT FIXING)", "SECTIONS 1:2 · ELEVATION 1:4 · DETAILS 1.5:1, 3:1", parts, J)
    q, z, yc = D.FAN_B, t.FAN_B_H, t.FAN_B_YD
    X, k = q.x, 1 / 2
    x, y = 100, 208
    ply = t.PANEL_FAN_PLY_T
    v = s.view(x, y, 206, 190, k, -20, yc - 190, None, look="top")
    s.title(x + 103, y + 196, "PLAN SECTION THROUGH THE FAN AXIS, LOOKING DOWN (1:2)")
    fan_plan(v, "b", z)
    pins(v, "Adapter plate screw")
    pins(v, "b duct screw", at=z + t.DUCT_LIP_SCR_P)
    v.cl(-16, yc, X(q.u3) + 12, yc)
    L, R = x - 6, x + 212
    b1, b2 = X(D.U0 + q.depth / 3), X(D.U0 + 2 * q.depth / 3)
    air(v, (-80, yc - 30), (-18, yc - 30), lw=2.4)
    air(v, (X(8), yc + 30), (b1 - 8, yc + 62), lw=1.6)
    air(v, (b1 + 8, yc + 62), (b1 + 50, yc + 20), (b2 - 8, yc - 62), lw=1.6)
    air(v, (b2 + 8, yc - 62), (X(q.u1) - 12, yc - 40), lw=1.6)
    air(v, (X(q.u3) + 36, yc - 25), (X(q.u3) + 92, yc - 25), lw=2.4)
    v.dv(x + (X(q.u3) + 20 + 20) * k, yc - D.CORNER, yc + D.CORNER, f"{fmt_mm(2 * D.CORNER)}\nmouth bolts", ref=X(q.u2) + 8, right=True, shift=-30)
    s.text(x - 52, y + 84, "OUTSIDE\nAIR IN", fs=7, color=C_OUT, bold=True, ha="center")
    s.text(x + 236, y + 90, "INTO\nCONTAINER", fs=7, color=C_OUT, bold=True, ha="center")
    v.text((b1 + b2) / 2, yc - 30, "BAFFLE DUCT\nFLAT BLACK\n(light-tight\nS-path)", color="#707070", fs=6.4, bg=True, style="italic")
    v.lead(ply / 2, yc + 178, x + 40, y + 186, f"{fmt_mm(ply)} exterior PLYWOOD band, bare — edges sealed + painted\n(Fan-B mount — hingepanel Sheet 11)")
    v.lead(-8.6, yc + 90, L, y + 178, "McMaster 5708N17 louver\n" + f"({fmt_num(t.LOUVER_W)}mm × {fmt_stock(t.LOUVER_H)}, mesh\nfilter behind the hoods) bolted on the\nbench to the adapter plate", ha="right")
    v.lead(X(q.u2) + 25, yc + 74, R, y + 176, f"{t.FAN_FRAME_W}×{fmt_mm(t.FAN_FRAME_H)} AXIAL FAN\n(Orion OD172SAP-12HHB) — Fan B\n(intake), INSIDE, on the adapter plate\nat the duct mouth (4× M4 into taps)\nSAME joint as Fan A · Cct B · {t.FAN_DRAW_W:g}W")
    v.lead(X(2.5), yc - 122, x + 58, y + 20, "duct MOUNTING FLANGE\n(on the ply interior face)")
    v.lead(-t.FAN_B_ADAPT_T - 3, yc - t.FAN_B_ADAPT_SCR_Y, L, y + 34, f"4× #14 × {fmt_in(t.FAN_B_ADAPT_SCR_L)} zinc rounded-head\nsheet-metal screw, plate corners\n({fmt_dia(t.SMS14_CLR_D)}) → ply — louver\nremovable from outside", ha="right")
    s.text(x - 60, y + 6, "EXTERIOR", fs=8, color=C_DIM, bold=True)
    s.text(x + 130, y + 20, "INTERIOR (container)", fs=8, color=C_DIM, bold=True)
    v.dv(x - 8, yc - t.LOUVER_CUT_W / 2, yc + t.LOUVER_CUT_W / 2, f"{fmt_mm(t.LOUVER_CUT_W)}\nlouver opening", ref=0)
    v.dh(X(D.U0), X(q.u1), y - 4, f"{fmt_mm(q.depth)} (baffle duct)", ref=yc - 100, above=False)
    v.dh(X(q.u2), X(q.u3), y - 4, f"{fmt_mm(t.FAN_BODY_D)}\n(fan body)", ref=yc - 86, above=False)
    v.dh(0, ply, y - 4, f"{fmt_mm(ply)} ply", ref=yc - 184, above=False)
    # vertical section
    y = 50
    w = s.view(x, y, 206, 132, k, -20, z - 132, None, look="far")
    s.title(x + 103, y + 135, "UPRIGHT SECTION THROUGH THE FAN AXIS (1:2)")
    w.see(["b-fan", "b-rotor", "b-baffle"], past=yc, fasteners=False, faint=True)
    w.cut(yc, fasteners=False)
    pins(w, "Duct flange bolt")
    pins(w, "b adapter bolt")
    w.cl(-16, z, X(q.u3) + 12, z)
    w.lead(X(D.LEG_T) + 6, z + D.CORNER, x + 60, y + 128, "2× M8×20 + washer from the interior →\ncaptive TEE-NUT in the ply, flange let in flush")
    w.dv(x - 26, z - D.CORNER, z + D.CORNER, f"{fmt_mm(2 * D.CORNER)}\nM8 pair", ref=0)
    w.dv(x - 8, z - t.LOUVER_CUT_H / 2, z + t.LOUVER_CUT_H / 2, f"{fmt_mm(t.LOUVER_CUT_H)}\nopening", ref=0)
    w.text(X(D.U0 + 60), z + 45, "baffles, full height:\nwelded top + bottom", fs=6.2, color=C_DIM, bg=True)
    # detail
    k, x, y = 1.5, 416, 160
    d = s.view(x, y, 74, 150, k, -16, yc + 78, "DETAIL — LOUVER ON THE BAND (1.5:1)", look="top")
    d.cut(z, fasteners=False)
    pins(d, "Adapter plate screw")
    py = yc + t.LOUVER_STUD_PX / 2
    d.lead(10.5, py + 1, x + 84, y + 70, f"LOUVER STUD — 6× 1/4in, fixed\nin the louver flange, cut to {fmt_mm(t.LOUVER_STUD_TRIM)};\npasses through the adapter\nplate (mid pair shown)", fs=6.2)
    d.lead(4, py - 5, x + 84, y + 36, f"1/4-20 HEX NUT tightened on the\nplate's ply side, sunk in a\n{fmt_dia(t.FAN_B_POCKET_D)} × {fmt_mm(t.FAN_B_POCKET_DEPTH)} POCKET drilled in\nthe band — so the plate lies\nflat on the ply", fs=6.2)
    d.lead(-t.FAN_B_ADAPT_T / 2, yc + 157, x - 6, y + 142, f"{fmt_stock(t.FAN_B_ADAPT_T)} 5052 ADAPTER\nPLATE {t.FAN_B_ADAPT_W}×{fmt_mm(t.FAN_B_ADAPT_H)}", ha="right", fs=6.2)
    d.lead(12, yc + t.FAN_B_ADAPT_SCR_Y, x + 84, y + 104, "#14 screw into the ply", fs=6.2)
    d.dh(0, t.FAN_B_POCKET_DEPTH, y - 5, f"{fmt_mm(t.FAN_B_POCKET_DEPTH)} pocket", ref=py - 7, above=False)
    d.dh(0, ply, y - 16, f"{fmt_mm(ply)} ply", ref=yc + 99, above=False)
    # the duct's wall lip
    k, x, y, R, P = 1 / 4, 446, 332, t.DUCT_LIP_SCR_R, t.DUCT_LIP_SCR_P
    e = s.view(x, y, 65, 65, k, yc - D.FLANGE / 2, z - D.FLANGE / 2, "DUCT LIP ON ITS FLANGE, FROM INSIDE (1:4)", look="left")
    e.see(["b-flange", "b-duct"], past=X(D.U0 + 9))
    e.cut(X(D.U0 + 9), only=["b-duct"], fasteners=False)
    e.cl(yc, z - D.FLANGE / 2 - 8, yc, z + D.FLANGE / 2 + 8)
    e.cl(yc - D.FLANGE / 2 - 8, z, yc + D.FLANGE / 2 + 8, z)
    e.dh(yc - P, yc + P, y - 2, f"{fmt_mm(2 * P)}", ref=z - R, above=False)
    e.dh(yc - R, yc + R, y - 9.5, f"{fmt_mm(2 * R)}", ref=z - P, above=False)
    e.dv(x - 16, z - R, z + R, f"{fmt_mm(2 * R)}", ref=yc - P)
    e.dv(x - 5, z - P, z + P, f"{fmt_mm(2 * P)}", ref=yc - R)
    e.lead(yc + R, z + P, x + 72, y + 48, "8× M4×8 (92005A218)", fs=6.2)
    e.lead(yc + t.DUCT_LIP_NOTCH, z + D.CORNER - 4, x + 72, y + 64, f"lip cut away {fmt_mm(2 * t.DUCT_LIP_NOTCH)} at\nthe M8 bolts (Fan B)", fs=6.2)
    e.lead(yc + t.DUCT_LIP_HALF, z - R, x + 72, y + 12, f"lip {fmt_mm(2 * t.DUCT_LIP_HALF)} long a side,\ncorners cut away\n(Fan A's #12 screws)", fs=6.2)
    k, x, y = 3, 420, 62
    f = s.view(x, y, 60, 66, k, 13, yc + 97, "DUCT SCREW, SAME ON BOTH FANS (3:1)", look="top")
    f.cut(z + P, only=["b-duct", "b-flange", "band"])
    G = x + 68
    f.lead(X(D.LEG_T + D.SHEET + 4.5), yc + R + 1.5, G, y + 58, f"M4×8 pan head + {t.DUCT_LIP_WASHER_N} washers\n(91166A230) under the head", fs=6.2)
    f.lead(X(2.5), yc + R, G, y + 42, f"tapped M4 right through the {fmt_in(D.LEG_T)}\nflange: {fmt_mm(round(t.DUCT_LIP_THREAD, 1))} of thread, tip\nshort of the wall face", fs=6.2)
    f.lead(X(D.U0 + D.SHEET), yc + 102.6, G, y + 22, f"duct wall turned out {fmt_mm(t.DUCT_LIP_W)};\nsealant bead behind the lip,\nall round", fs=6.2)
    f.lead(8 + 6, yc + 100, x - 6, y + 12, "ply band (Fan B) /\nend wall (Fan A)", ha="right", fs=6.2)
    s.notes(["NOTES", f"1. FAN B — SAME FAN and FAN JOINT as Fan A, a SHORTER DUCT ({fmt_mm(q.depth)}, so the film's left edge and slides pass the fan in every position) and a DIFFERENT FIXING. Fan A (Sheet 2) fixes to the container END WALL with a bracket + drilling screws (no through-bolt).",
             f"2. Fan B is on the SWINGING cargo-door panel — its duct flange bolts to the panel's {fmt_mm(ply)} exterior PLYWOOD band with 2× M8 from the interior into captive TEE-NUTS in the ply, top + bottom of the flange.",
             "3. Both fans sit INSIDE at the duct's interior mouth; only the 5708N17 louver is on the exterior.",
             f"4. Fan B's louver rides on a {fmt_stock(t.FAN_B_ADAPT_T)} adapter plate (nuts in pockets) — 4 screws, duct untouched.",
             "5. In both sections the plate screws and duct-mouth bolts, which stand above and below the plane, are turned into it.",
             "6. DUCT → FLANGE, both fans: screw the duct to its flange on the bench, before the flange goes on the wall or the band. Four washers under each head keep the screw tip inside the flange."])
    return s


def sheet4():
    parts, J = D.assembly("a", on_wall=False)
    s = Sheet(4, "FAN-A LOUVER BOX FRAME", "FRONT VIEW 1:1.5 · SECTION A–A 1:1.5 · DETAIL 2:1", parts, J)
    s.MONO = True
    q, z, yc, k = D.FAN_A, t.FAN_A_H, t.FAN_A_YD, 1 / 1.5
    fl, fc, bd, bt = t.FAN_A_EXT_FRAME / 2, t.FAN_A_BOX_FACE / 2, t.FAN_A_BOX_D, t.FAN_A_BOX_T
    cw, ch = t.LOUVER_CUT_W / 2, t.LOUVER_CUT_H / 2
    px, pz, tek = t.LOUVER_STUD_PX / 2, t.LOUVER_STUD_PZ / 2, t.FAN_A_BOX_TEK
    x, y = 90, 100
    v = s.view(x, y, 262, 262, k, yc - 196.5, z - 196.5, None, look="left")
    s.title(x + 131, y + 284, "FRONT VIEW — EXTERIOR FACE (1:1.5)")
    v.see(["a-box"], fasteners=False, mono=True, lw=1.1)
    v.cl(yc - cw - 18, z, yc + cw + 18, z)
    v.cl(yc, z - ch - 18, yc, z + ch + 18)
    for a, b, py, txt in ((-fl, fl, 14, f"{fmt_mm(2 * fl)} (back flange)"), (-fc, fc, 3, f"{fmt_mm(2 * fc)} (face)")):
        v.dh(yc + a, yc + b, y + 262 + py, txt, ref=z + (fl if a == -fl else fc))
    for a, py, txt, ref in ((cw, 4, f"{fmt_mm(2 * cw)} OPENING", z - ch), (px, 16, f"{fmt_stock(2 * px)} STUDS", z - pz), (tek, 28, f"{fmt_mm(2 * tek)} TEK", z - tek)):
        v.dh(yc - a, yc + a, y - py, txt, ref=ref, above=False)
    v.dv(x - 16, z - ch, z + ch, fmt_mm(2 * ch), ref=yc - cw)
    v.dv(x - 30, z - pz, z + pz, fmt_mm(2 * pz), ref=yc - px)
    v.dv(x - 44, z - tek, z + tek, f"{fmt_mm(2 * tek)} TEK", ref=yc - tek)
    v.dv(x - 2, z, z + pz, fmt_mm(pz), ref=yc - px)
    v.lead(yc + px + 2.8, z + pz + 2, x + 270, y + 236, "6× Ø7 THROUGH — louver 1/4in studs\n(nuts inside the box)")
    v.lead(yc + tek, z - tek, x + 270, y + 22, f"4× 15/64in (Ø{D.TEK_D:.1f}) — #12 × 3/4in drilling screw →\ncorrugation crests (back flange corners)")
    ax = yc + cw - 30
    v.line([ax, ax], [z - fl - 7, z + fl + 6], lw=0.9, ls=(0, (9, 3, 2, 3)), clip=False, zorder=12)
    for e, va in ((fl + 3, "bottom"), (-fl - 3, "top")):
        v.text(ax - 5, z + e, "A", fs=9, bold=True, ha="right", va=va)
    X = q.x
    x2 = 440
    w = s.view(x2, y, 60, 262, k, X(-t.END_WALL_T) - 15, z - 196.5, None, look="far")
    s.title(x2 + 28, y + 284, "SECTION A–A (1:1.5)")
    w.cut(ax, ["a-box"], fasteners=False)
    wall = X(-t.END_WALL_T)
    w.line([wall, wall], [z - fl - 12, z + fl + 12], color="#777777", lw=0.9, ls=(0, (6, 3)), clip=False)
    w.text(wall - 3, z + fl + 10, "wall crests", fs=6.2, color=C_DIM, ha="right")
    w.dh(wall, wall + bd, y - 4, fmt_mm(bd), ref=(z - fl, z - fc), above=False)
    w.lead(wall + bt / 2, z + fl - 8, x2 + 40, y + 268, f"{fmt_stock(bt)} 5052-H32 Al, folded\n+ corners welded or riveted")
    k, x3, y3 = 2, 462, 190
    d = s.view(x3, y3, 72, 90, k, wall - 6, z + fl - 42, "DETAIL OF THE FOLD (2:1)", look="far")
    d.cut(yc + 40, ["a-box"], fasteners=False)
    pins(d, "Louver box screw")
    d.dv(x3 + 76, z + fc, z + fl, fmt_mm(fl - fc), ref=(wall + bd, wall + bt), right=True)
    d.dh(wall, wall + bt, y3 - 4, fmt_stock(bt), ref=z + fc, above=False)
    s.notes([f"Material: {fmt_stock(bt)} 5052-H32 aluminum sheet, hat section — {fmt_mm(2 * fl)} sq. back flange, {fmt_mm(bd)} walls, {fmt_mm(2 * fc)} sq. face. Deburr all edges.",
             f"Face: {fmt_num(2 * cw)} × {fmt_mm(2 * ch)} opening for the McMaster 5708N17 louver (its mesh filter sits in the box behind it); 6× Ø7 for the louver's 1/4in studs, nuts inside.",
             f"The studs ({fmt_mm(t.LOUVER_STUD_L)}) end {fmt_mm(bd - t.LOUVER_STUD_L)} short of the wall; the filter ({fmt_mm(t.LOUVER_FILTER_D)} deep) clears it by {fmt_mm(bd - t.LOUVER_FILTER_D)}.",
             "BOX → WALL: 4× #12 × 3/4in 410 SS flanged-hex drilling screws (#3 point) through the back flange corners into the corrugation crests; silicone bead over the valleys.",
             "Seen from outside the end wall: Yd increases to the right."])
    return s


def sheet5():
    parts, J = D.assembly("cooler")
    s = Sheet(5, "COOLER-INLET LIGHT-TRAP BAFFLE BOX", "SECTION + FRONT VIEW 1:2.5 · DETAIL 1.5:1", parts, J)
    s.HATCHED = True
    k, x, y = 1 / 2.5, 116, 74
    z0, z1, zi, xi = D.BZ0, D.BZ1, D.IN_Z, D.IN_X
    yb, d = t.EVAP_BOX_YD0, t.EVAP_BOX_D
    h = (D.BH + 180) * k
    v = s.view(x, y, 116, h, k, -85, z0 - 90, None, look="left", shop="section A-A")
    s.title(x + 58, y + h + 20, "SECTION A–A — AT THE INLET CENTER (1:2.5)")
    v.cut(xi, skip=("coupling",), fasteners=False)
    pins(v, "Cooler box bolt")
    v.hidden("coupling", lw=0.8, color=C_OUT)
    by = yb + t.EVAP_BAFFLE_YD
    air(v, (yb + 14, zi), (by - 8, zi))
    air(v, (yb + 40, zi - 120), (yb + 40, z0 + 45), (by + 40, z0 + 40))
    air(v, (by + 52, z0 + 90), (by + 52, z1 + 40))
    L, R = x - 6, x + 122
    v.text(by + 50, z1 + 56, "AIR OUT (top slot)", color=C_OUT, fs=6.6)
    v.dh(yb, yb + d, y - 6, fmt_mm(d), ref=z0, above=False)
    v.dh(0, t.EVAP_BOX_FRONT_YD, y - 18, f"{fmt_mm(t.EVAP_BOX_FRONT_YD)} WALL → FRONT", ref=(z0 - 40, z0), above=False)
    v.dh(yb, by, y + h + 2, fmt_mm(t.EVAP_BAFFLE_YD), ref=z1)
    slot = d - t.EVAP_BAFFLE_YD - 2 * t.EVAP_BOX_T
    v.dh(by + t.EVAP_BOX_T, yb + d - t.EVAP_BOX_T, y + h + 10, f"{fmt_mm(slot)} SLOT", ref=z1)
    v.dh(D.STUB_Y0, D.STUB_Y1, y + (zi - z0 + 90 + 150) * k, f"STUB {fmt_mm(t.EVAP_STUB_L)}", ref=zi + D.STUB_R, lbl_bg=True, shift=12)
    v.dv(R + 2, z0, z1, fmt_mm(D.BH), ref=yb + d, right=True)
    v.dv(x + 92, z0, z0 + t.EVAP_BAFFLE_GAP, fmt_mm(t.EVAP_BAFFLE_GAP), ref=by, right=True)
    v.dv(x - 62, z0, zi, fmt_mm(zi - z0), ref=yb)
    v.lead(by, z0 + 330, R + 18, y + 190, "BAFFLE — hung from the lid,\nstops above the floor")
    v.lead(D.STUB_Y1 - 4, zi - D.STUB_R, R + 18, y + 156, f"Ø{fmt_in(t.EVAP_STUB_OD)} GALV. DUCT STUB,\nseam-sealed into the back plate;\nits last {fmt_mm(t.EVAP_SEAT_L)} is the coupling's\ngasket seat")
    v.lead(-33, zi - D.STUB_R - 3, L, y + 130, f"SIKAFLEX-1a BEAD, FROM OUTSIDE\nstub → {fmt_dia(t.EVAP_WALL_HOLE_D)} wall hole\n(the light seal)", ha="right")
    v.lead(4, z1 + 20, L, y + h + 8, f"{fmt_in(t.EVAP_WALL_BAR_T)} × {fmt_in(t.EVAP_WALL_BAR_W)} A36 BAR, welded\nto the inner flats, tapped M8", ha="right")
    v.lead(-79.2, zi + 60, L, y + 224, "push-in coupling\n(on the duct, removable)", ha="right")
    v.lead(-1, z0 + 60, L, y + 62, f"CONTAINER WALL\n(corrugated, {fmt_mm(t.CONTAINER_CORRUGATION_DEPTH)}, cut at an inner flat)", ha="right")
    v.line([0, 0], [z0 - 70, z1 + 70], color="#777777", lw=0.8, ls=(0, (6, 3)))
    v.lead(0, z0 + 20, L, y + 40, "inner flats, where the bars are welded", ha="right", color="#666666")
    x = 330
    w = s.view(x, y, 146, h, k, D.BOX_X + 182.5, z0 - 90, None, look="near", shop="front")
    s.title(x + 73, y + h + 20, "FRONT VIEW — FROM THE ROOM (1:2.5)")
    w.see(skip=("c-wall", "c-bead", "coupling"))
    w.circle(xi, zi, D.STUB_R, ls=(0, (6, 3)), lw=0.9)
    w.cl(xi - D.STUB_R - 15, zi, xi + D.STUB_R + 15, zi)
    w.cl(xi, zi - D.STUB_R - 15, xi, zi + D.STUB_R + 15)
    w.text(xi, zi + 45, "INLET STUB Ø8in\n(behind)", bg=True)
    bar = (D.BOX_X + t.EVAP_WALL_BAR_L / 2, D.BOX_X - t.EVAP_WALL_BAR_L / 2)
    for q, va in ((z1 + 48, "bottom"), (z0 - 48, "top")):
        w.line([xi, xi], [q, q + (24 if va == "bottom" else -24)], lw=1.6, clip=False, zorder=12)
        w.text(xi + 8, q + (14 if va == "bottom" else -14), "A", fs=9, bold=True, ha="right")
    w.dh(D.BX1, xi, y - 4, fmt_mm(D.BX1 - xi), ref=(z0, zi - 100), above=False)
    w.dh(xi, D.BX0, y - 4, fmt_mm(xi - D.BX0), ref=(zi - 100, z0), above=False)
    w.dh(D.BX1, D.BX0, y - 15, fmt_mm(D.BW), ref=z0, above=False)
    w.dh(*bar, y - 26, f"{fmt_mm(t.EVAP_WALL_BAR_L)} WALL BAR", ref=z0 - 12, above=False)
    b = t.EVAP_WALL_BOLT_DX
    w.dh(D.BOX_X + b, D.BOX_X - b, y + h + 4, fmt_mm(2 * b), ref=z1 + 12)
    w.dv(x + 148, z0, zi, fmt_mm(zi - z0), ref=(D.BX0, xi - 100), right=True)
    w.dv(x + 148, z1, z1 + D.FL / 2, fmt_mm(D.FL / 2), ref=(D.BX0, D.BOX_X - b), right=True)
    w.dv(x + 160, z1, z1 + D.FL, f"{fmt_mm(D.FL)} FLANGE", ref=D.BX0, right=True)
    w.dv(x + 160, z0 - D.FL, z0 - D.FL / 2, fmt_mm(D.FL / 2), ref=(D.BX0, D.BOX_X - b), right=True)
    w.dv(x + 176, z0 - D.FL, z1 + D.FL, f"{fmt_mm(D.BH + 2 * D.FL)} BACK PLATE", ref=D.BX0, right=True)
    w.text(D.BOX_X, z1 - 30, f"TOP SLOT {fmt_num(D.BW - 2 * t.EVAP_BOX_T)} × {fmt_mm(slot)}\n(front half of the top)", color=C_OUT, bg=True)
    k, x3, y3 = 1.5, 246, 92
    e = s.view(x3, y3, 62, 58, k, -14, z0 - 33, "BOLT, 1.5:1", look="left")
    e.cut(xi, fasteners=False)
    pins(e, "Cooler box bolt")
    e.lead(yb + 8, z0 - 16, x3 + 14, y3 - 4, f"M8×{t.EVAP_WALL_BOLT_L} 8.8 + WASHER;\ntail {fmt_mm(round(t.EVAP_WALL_BOLT_TAIL, 1))} into a recess", fs=6.2)
    s.text(8 + 505, y + h - 60, f"Wall position (container):\nX{D.BX0}–{D.BX1}, Z{z0}–{z1}\n(back plate Z{z0 - D.FL}–{z1 + D.FL})\ninlet center X{xi}, Z{zi}\nbars X{fmt_num(bar[1])}–{fmt_num(bar[0])}", fs=6.4)
    T, W, H, FL = t.EVAP_BOX_T, D.BW, D.BH, D.FL
    s.notes([f"CUT LIST — {fmt_mm(T)} (20 ga) galvanized sheet, matte black inside:",
             f"1  Back plate  {W} × {fmt_num(H + 2 * FL)} ({fmt_mm(FL)} flange above the lid + below the floor), {fmt_dia(t.EVAP_PLATE_HOLE_D)} hole {fmt_mm(xi - D.BX0)} from the edge toward the cargo doors (right, seen from the room) / {fmt_mm(zi - z0 + FL)} up; 4× Ø9 match-drilled to the bar taps",
             f"2  Sides ×2  {fmt_num(d - T)} × {H}      3  Floor  {fmt_num(W - 2 * T)} × {fmt_num(d - 2 * T)}      4  Front  {fmt_num(W - 2 * T)} × {H}",
             f"5  Lid (over the back channel only)  {fmt_num(W - 2 * T)} × {t.EVAP_BAFFLE_YD}      6  Baffle  {fmt_num(W - 2 * T)} × {fmt_num(H - t.EVAP_BAFFLE_GAP)} (hangs from the lid, {fmt_mm(t.EVAP_BAFFLE_GAP)} above the floor)",
             f"7  Inlet stub  Ø8in galvanized duct × {fmt_mm(t.EVAP_STUB_L)}: spot-welded into the back-plate hole, seam-sealed all round; {fmt_mm(t.EVAP_SEAT_L)} inside the box, outer end {fmt_mm(t.EVAP_STUB_RECESS)} inside the outer crests",
             f"8  Wall bars ×2  {fmt_in(t.EVAP_WALL_BAR_T)} × {fmt_in(t.EVAP_WALL_BAR_W)} A36 flat bar × {fmt_mm(t.EVAP_WALL_BAR_L)} (≥ one corrugation pitch + one inner flat, so each spans a whole inner flat)"],
            [f"MOUNT: weld the bars level, {fmt_mm(H + FL)} apart (centers), stitch-welded to every inner flat they cross.",
             f"Tap each bar M8 twice, ≥40mm apart, where it bridges a recess (drawn at ±{fmt_mm(b)}; set over a recess on site); hang the box on 4× M8×{t.EVAP_WALL_BOLT_L} class 8.8 zinc + washer (tail {fmt_mm(round(t.EVAP_WALL_BOLT_TAIL, 1))} into the recess).",
             f"Seal the stub to the {fmt_dia(t.EVAP_WALL_HOLE_D)} wall hole from OUTSIDE with Sikaflex-1a — light-tight.",
             "TWO 180° TURNS: in at the back → DOWN the back channel → under the baffle → UP the front channel → out the top. No straight line from the inlet to the slot.",
             f"Fits the {t.SWING_LOCK_DEG}° transport swing of the hinged panel (front at Yd{t.EVAP_BOX_FRONT_YD}, ≥20mm; check_swing_sweep.py). Air path ≥ ~{t.EVAP_BAFFLE_YD * W / 32400:.0%} of the Ø8in duct area."])
    return s


def sheet1():
    parts, J = [], []
    for w in ("a", "b", "cooler"):
        p, j = D.assembly(w, on_wall=False)
        parts, J = parts + p, J + j
    parts += [P.Part(f"trunk-{i}", p.name, p.solid, None, "", p.color, make="context") for i, p in enumerate(TRUNK.build()[0]) if p.name.startswith("Cable")]
    T = 60                                                # the shell's drawn thickness
    hull = [("floor", K.box(0, 0, -T, t.C_LEN + t.END_WALL_T, t.C_WID, T)), ("roof", K.box(0, 0, t.C_HGT, t.C_LEN + t.END_WALL_T, t.C_WID, T)),
            ("panel", K.box(0, 0, 0, t.PANEL_FAN_PLY_T, t.C_WID, t.C_HGT)), ("end", K.box(t.C_LEN, 0, 0, t.END_WALL_T, t.C_WID, t.C_HGT))]
    parts += [P.Part("hull-" + n, n, b, "steel", "", "#C9C9C9", make="context") for n, b in hull]
    s = Sheet(1, "CONTAINER LONGITUDINAL SECTION — FANS, COOLER INLET, CABLE TRUNKING", "SECTION 1:17", parts, J)
    k, x, y = 1 / 17, 60, 130
    x0, z0 = t.DRUM_CX - t.DRUM_R - 40, -80
    v = s.view(x, y, 456, 153, k, x0, z0, None, look="far")
    s.title(x + 230, y + 184, "VENTILATION — LONGITUDINAL SECTION, LOOKING FROM THE PINHOLE WALL (1:17)")
    v.see(skip=("hull", "a-box", "a-louver"), fasteners=False)
    v.see(["a-box", "a-louver"], fasteners=False)
    v.cut(t.FAN_B_YD, ["hull"], fasteners=False)
    dr = t.DRUM_R
    v.rect(t.DRUM_CX - dr, 60, 2 * dr, t.C_HGT - 120, fill=False, ls=(0, (6, 3)), lw=1, zorder=3)
    v.text(t.DRUM_CX, 1500, "DRUM\nLIGHT\nTRAP", color="#2D6A2D", bold=True, fs=7)
    ax_, az, bx, bz, a, b = t.C_LEN, t.FAN_A_H, 0, t.FAN_B_H, D.FAN_A, D.FAN_B
    # the cooler and its duct stand outside the pinhole wall, on the viewer's side
    ghost = dict(color="#4A5A66", lw=1.1, ls=(0, (5, 2.5)), zorder=14)
    cx, r = D.IN_X, t.EVAP_DUCT_D / 2
    v.line([cx - t.EVAP_W / 2, cx + t.EVAP_W / 2, cx + t.EVAP_W / 2, cx - t.EVAP_W / 2, cx - t.EVAP_W / 2], [0, 0, t.EVAP_H, t.EVAP_H, 0], **ghost)
    v.line([cx - r, cx - r], [t.EVAP_H, D.IN_Z], **ghost)
    v.line([cx + r, cx + r], [t.EVAP_H, D.IN_Z], **ghost)
    v.circle(cx, D.IN_Z, r, ec="#4A5A66", lw=1.1, ls=(0, (5, 2.5)), zorder=14)
    v.text(cx, t.EVAP_H / 2, "EVAP COOLER\n(Cct E)\nOUTSIDE —\non ground", fs=6.4, bold=True, bg=True)
    v.text(4700, 760, f"CONTAINER INTERIOR\n{fmt_mm(t.C_LEN)} long × {fmt_mm(t.C_WID)} wide", color=C_DIM, fs=8.5, style="italic")
    # airflow
    f = lambda q: (b.x(b.u3) + 180 + q * (a.x(a.u3) - b.x(b.u3) - 360), bz + (az - bz) * (3 * q * q - 2 * q ** 3) - 420 * q * (1 - q) * (1 - q) * 4)
    path = [f(i / 40) for i in range(41)]
    v.line([p[0] for p in path[:-1]], [p[1] for p in path[:-1]], color=AIR, lw=4, alpha=0.5, zorder=6)
    air(v, path[-2], path[-1], lw=4)
    v.text(4050, 1250, "cross-ventilation\npath (low → high)", color=AIR, fs=7.5, style="italic")
    air(v, (-330, bz), (-40, bz), lw=2.6)
    v.text(-560, bz, "OUTSIDE\nAIR IN", color=AIR, bold=True, fs=7.5, bg=True)
    air(v, (a.x(D.BOX_FACE) + 30, az), (a.x(D.BOX_FACE) + 330, az), color=HOT, lw=2.6)
    v.text(a.x(D.BOX_FACE) + 500, az, "HOT AIR\nOUT", color=HOT, bold=True, fs=7.5)
    air(v, (cx + 40, D.BZ1 + 20), (cx + 40, D.BZ1 + 110), (cx + 330, D.BZ1 + 60), lw=1.6)
    v.text(b.x(b.u3) + 100, bz + 170, "B", fs=10, bold=True, bg=True)
    v.text(a.x(D.U0 + 150), az - 190, "A", fs=10, bold=True, bg=True)
    spec = f"{t.FAN_FRAME_W}×{t.FAN_FRAME_H}×{fmt_mm(t.FAN_BODY_D)}"
    clear = t.FAN_B_MARGIN
    X = lambda q: x + (q - x0) * k
    v.lead(b.x(b.u3), bz + 60, X(1700), y + 30, f"FAN B — LOW POSITION, {fmt_mm(t.FAN_B_H)} AFF\nCct B  |  Orion OD172SAP-12HHB axial fan\n{spec} · 10A / 12 AWG (16 AWG swing flex) / {t.FAN_DRAW_W:g}W / {t.FAN_CFM} CFM\n{fmt_mm(clear)} clear of the cone at Yd {fmt_mm(t.FAN_B_YD)}")
    v.lead(a.x(a.u3) + 25, az - 78, X(4250), y + 104, f"FAN A — HIGH POSITION, {fmt_mm(t.FAN_A_H)} AFF\nCct A  |  Orion OD172SAP-12HHB axial fan\n{spec} · 10A / 12 AWG / {t.FAN_DRAW_W:g}W / {t.FAN_CFM} CFM")
    v.lead(b.x(D.U0 + b.depth / 2), bz - 100, X(-60), y + 14, "BAFFLE DUCT, louver\noutside (Sheet 3)", ha="right")
    v.lead(a.x(D.U0 + 150), az + 100, X(4500), y + 168, "BAFFLE DUCT, louver box outside (Sheet 2)")
    v.lead(cx + 110, D.IN_Z - 60, X(2180), y + 132, f"Light-safe baffled intake\n({fmt_dia(t.EVAP_DUCT_D)}, HIGH — Z={fmt_mm(t.EVAP_DUCT_Z)}; Sheet 5)")
    v.lead(cx + r, 1000, X(2180), y + 112, "flex duct (up the exterior wall)", color="#4A5A66")
    v.lead(3000, (t.CEIL_TRUNK_Z0 + t.CEIL_TRUNK_Z1) / 2, X(2300), y + 168, "40 × 25mm PVC cable trunking (Circuits A, B, C1, D, F + E-AC)", ha="left", color="#666666")
    v.lead(t.DRUM_CX - 200, t.C_HGT - 60, x - 4, y + 178, f"SWING-OUT: CARGO PANEL + DRUM REVOLVE\n~{t.SWING_LOCK_DEG}° ABOUT THE PIVOT POST FOR TRANSPORT;\nLEFT film rail (TL+BL) lifts out to clear\nthe X={t.RAIL_X_L} plane", ha="left", color="#7A3A00", fs=6.2)
    cols = [0, 95, 190, 285]
    s.text(x + 10, y - 20, "FAN OPERATING MODES", fs=8.5, bold=True)
    s.table(x + 10, y - 32, cols, ["MODE", "FAN A — end wall (exhaust)", "FAN B — panel (intake)", "EVAP COOLER"],
            [["EXPOSURE", "OFF", "OFF", "OFF, at its own control"], ["LOADING / COATING (safelight)", "ON", "ON", "ON in a cooling month"], ["DEVELOPMENT / WASHING", "ON", "ON", "ON in a cooling month"],
             ["POST-SESSION VENTILATION", "ON", "ON", "OFF"], ["PRE-COOLING (before entry)", "ON", "ON", "ON in a cooling month (30 min minimum)"]], w=400)
    s.notes(["NOTES", "1. The fans have no speed control: each is on (full speed) or off.",
             f"2. TRANSPORT: strike the LEFT film rails + lift out the left walkway → cargo panel + drum SWING ~{t.SWING_LOCK_DEG}° about the pivot post, {fmt_mm(t.SWUNG_DOOR_CLEARANCE_MM)} clear of the closed doors.",
             "3. The cooler and its flex duct (dashed) stand outside the pinhole wall, on the viewer's side of this section; the light trap is outlined only.",
             "4. Fan assemblies: Sheets 2 and 3. Cooler inlet box: Sheet 5. The fans stand at different places across the container: "
             f"Fan A at Yd {fmt_mm(t.FAN_A_YD)}, Fan B at Yd {fmt_mm(t.FAN_B_YD)}."])
    return s


def sheet6():
    parts, J = D.assembly("b")
    s = Sheet(6, "FAN AND LOUVER ADAPTER PLATES", "FRONT VIEWS 1:2", parts, J)
    s.MONO = True
    z, yc, k, y = t.FAN_B_H, t.FAN_B_YD, 1 / 2, 140
    half, c = D.FLANGE / 2, D.CORNER
    x, w = 76, D.FLANGE * k
    v = s.view(x, y, w, w, k, yc - half, z - half, None, look="left")
    s.title(x + w / 2, y + w + 34, "FAN ADAPTER PLATE — 2 OFF, ONE FOR EACH FAN")
    s.text(x + w / 2, y + w + 27, f"Fan B's, seen from the fan's side · {fmt_stock(t.FAN_ADAPTER_T)} 6061 aluminum", fs=6.6, ha="center")
    v.see(["b-plate"], skip=("b-plate-",), fasteners=False, lw=1.1)
    taps = [h for h, r in K.holes(s.by["b-plate"].solid, 0) if r < 2]
    for h in taps:
        v.circle(h[1], h[2], next(r for c, r in K.holes(s.by["b-plate"].solid, 0) if c == h), lw=1.1)
    side = max(h[1] for h in taps) - yc
    low = min((h for h in taps if h[2] < z - 1), key=lambda h: h[1])
    v.cl(yc - half - 6, z, yc + half + 6, z)
    v.cl(yc, z - half - 6, yc, z + half + 6)
    v.dh(yc - half, yc + half, y + w + 14, fmt_mm(2 * half), ref=z + half)
    v.dh(yc - c, yc + c, y + w + 4, fmt_mm(2 * c), ref=z + c)
    v.dv(x - 26, z - half, z + half, fmt_mm(2 * half), ref=yc - half)
    v.dv(x - 14, z - c, z + c, fmt_mm(2 * c), ref=yc - c)
    v.dh(yc - side, yc + side, y - 14, f"{fmt_mm(2 * side)}, on the center line", ref=z, above=False)
    v.dh(low[1], yc, y - 4, fmt_mm(round(yc - low[1], 1)), ref=(low[2], z - half), above=False)
    for a, b in ((low[2], z), (z, 2 * z - low[2])):
        v.dv(x + w + 8, a, b, fmt_mm(round(b - a, 1)), ref=low[1], right=True)
    v.lead(yc + c + 2, z + c, x + w + 22, y + w - 6, f"4× {fmt_dia(round(2 * next(r for _, r in K.holes(s.by["b-plate"].solid, 0) if 2 < r < 5), 1))} THROUGH, countersunk\non this side for the M5\nflat-head bolts")
    v.lead(yc + side + 1.5, z, x + w + 22, y + w / 2 + 8, "4× M4 tapped right through,\nØ3.3 drill, on a\n" + f"{fmt_dia(2 * side)} circle")
    v.lead(yc + D.BORE * 0.7071, z - D.BORE * 0.7071, x + w + 22, y + 30, f"{fmt_dia(2 * D.BORE)} THROUGH")
    a, b = t.FAN_B_ADAPT_W / 2, t.FAN_B_ADAPT_H / 2
    cw, ch, sy, sz = t.LOUVER_CUT_W / 2, t.LOUVER_CUT_H / 2, t.FAN_B_ADAPT_SCR_Y, t.FAN_B_ADAPT_SCR_Z
    px, pz = t.LOUVER_STUD_PX / 2, t.LOUVER_STUD_PZ / 2
    x, w, h, y = 334, 2 * a * k, 2 * b * k, 132
    v = s.view(x, y, w, h, k, yc + a, z - b, None, look="right")
    s.title(x + w / 2, y + h + 34, "LOUVER ADAPTER PLATE — 1 OFF, FAN B")
    s.text(x + w / 2, y + h + 27, f"seen from outside · {fmt_stock(t.FAN_B_ADAPT_T)} 5052 aluminum", fs=6.6, ha="center")
    v.see(["b-adapter"], skip=("b-adapter-",), fasteners=False, lw=1.1)
    v.cl(yc - a - 6, z, yc + a + 6, z)
    v.cl(yc, z - b - 6, yc, z + b + 6)
    v.dh(yc - a, yc + a, y + h + 14, fmt_mm(2 * a), ref=z + b)
    v.dh(yc - sy, yc + sy, y + h + 4, fmt_mm(2 * sy), ref=z + sz)
    v.dh(yc - cw, yc + cw, y - 4, f"{fmt_mm(2 * cw)} opening", ref=z - ch, above=False)
    v.dh(yc - px, yc + px, y - 14, fmt_stock(2 * px), ref=z - pz, above=False)
    v.dv(x - 26, z - b, z + b, fmt_mm(2 * b), ref=yc + a)
    v.dv(x - 14, z - sz, z + sz, fmt_mm(2 * sz), ref=yc + sy)
    v.dv(x + w + 8, z - ch, z + ch, f"{fmt_mm(2 * ch)} opening", ref=yc - cw, right=True)
    v.dv(x + w + 20, z - pz, z + pz, fmt_mm(2 * pz), ref=yc - px, right=True)
    v.lead(yc - sy - 2, z + sz, x + w + 28, y + h - 2, f"4× {fmt_dia(t.SMS14_CLR_D)}\nTHROUGH")
    v.lead(yc - px - 2, z - pz, x + w + 28, y + 12, "6× Ø7\nTHROUGH")
    s.notes(["NOTES", "1. Everything is centered on the plate's two center lines except the fan plate's four taps: two are on the level line, two are to one side of the upright one.",
             "2. Fan plate: the bore is the fan's own. Its four corner holes take the M5 bolts of the duct's mouth (Sheets 2 and 3). Both plates are alike: Fan A's goes on turned half round, countersinks to the fan.",
             "3. Louver plate: the six Ø7 holes take the louver's 1/4in studs, the four corner holes the #14 screws into the plywood band (Sheet 3).",
             "4. Deburr all edges."])
    return s


def panel(s, x, y, k, depth, side, notch, name, sub):
    """One wall of a duct as a flat pattern: the lip for the wall plate at the left, the mouth flange at the right, across the duct up the page."""
    lip, fl, half = D.SHEET + t.DUCT_LIP_W, D.OVER, D.DW / 2 + D.SHEET * side
    a, b, end, ear, h, n = lip, lip + depth, lip + depth + fl, D.FLANGE / 2 if side else half, t.DUCT_LIP_HALF, t.DUCT_LIP_NOTCH
    v = s.view(x, y, end * k, D.FLANGE * k, k, 0, -D.FLANGE / 2, None)
    left = [(a, -half), (a, -h), (0, -h), *([(0, -n), (a, -n), (a, n), (0, n)] if notch else []), (0, h), (a, h), (a, half)]
    v.poly(left + [(b, half), (b, ear), (end, ear), (end, -ear), (b, -ear), (b, -half)], lw=1.1)
    for q, r in ((a, h), (b, half)):
        v.line([q, q], [-r, r], color="#555555", lw=0.7, ls=(0, (5, 2.5)))
    v.cl(-8, 0, end + 8, 0)
    edge, p = t.DUCT_LIP_HALF, t.DUCT_LIP_SCR_P
    tip = D.DW / 2 + lip - t.DUCT_LIP_SCR_R
    for z in (-p, p):
        v.circle(tip, z, 2.25, lw=0.9)
    v.dh(0, tip, y - 4, mm(tip), ref=(-edge, -p), above=False, shift=-3, fs=5.6)
    v.dh(0, a, y + D.FLANGE * k + 3, mm(lip), ref=h, shift=-3, fs=5.6)
    v.dh(a, b, y + D.FLANGE * k + 3, mm(depth), ref=half, fs=5.6)
    v.dh(b, end, y + D.FLANGE * k + 3, mm(fl), ref=(half, ear), shift=2, fs=5.6)
    v.dv(x - 5, -p, p, mm(2 * p), ref=tip, fs=5.6)
    v.dv(x - 12, -h, h, mm(2 * h), ref=0, fs=5.6)
    if side:
        for z in (-D.CORNER, D.CORNER):
            v.circle(end - fl / 2, z, 2.75, lw=0.9)
        v.dh(end - fl / 2, end, y - 4, mm(fl / 2), ref=(-D.CORNER, -ear), above=False, shift=3, fs=5.6)
        v.dv(x + end * k + 5, -D.CORNER, D.CORNER, mm(2 * D.CORNER), ref=end - fl / 2, right=True, fs=5.6)
        v.dv(x + end * k + 12, -ear, ear, mm(2 * ear), ref=end, right=True, fs=5.6)
        v.dv(x + (a + b) / 2 * k, -half, half, mm(2 * half), right=True, fs=5.6, shift=12)
    else:
        v.dv(x + end * k + 5, -half, half, mm(2 * half), ref=end, right=True, fs=5.6)
        for i, z0 in ((1, -half), (2, half - D.BAFFLE_W)):
            u = a + i * depth / 3
            v.line([u, u], [z0, z0 + D.BAFFLE_W], lw=1.0, ls=(0, (2, 1.5)))
            v.text(u + 3, z0 + D.BAFFLE_W / 2, f"BAFFLE {i}", fs=5.6, rotation=90, ha="left")
        v.dh(a, a + depth / 3, y + (D.FLANGE / 2 + half) * k - 5 - 50 * k, mm(depth / 3), fs=5.6)
        v.dh(a, a + 2 * depth / 3, y + (D.FLANGE / 2 - half) * k + 9 * k, mm(2 * depth / 3), fs=5.6, shift=-9)
        if notch:
            v.dv(x + (a + 7) * k, -n, n, mm(2 * n), right=True, fs=5.6, shift=9)
    s.title(x + end * k / 2, y + D.FLANGE * k + 13, name, fs=7.4)
    s.text(x + end * k / 2, y + D.FLANGE * k + 9, sub, fs=5.8, ha="center", va="bottom")
    return v


def wall_plate(s, x, y, k, key, look, yc, z, name, sub):
    """The 260mm square plate behind a duct, with its taps."""
    half, off, p, c = D.FLANGE / 2, t.DUCT_LIP_SCR_R, t.DUCT_LIP_SCR_P, D.CORNER
    m = 1 if S.LOOK[look][1] > 0 else -1
    w = D.FLANGE * k
    v = s.view(x, y, w, w, k, yc - m * half, z - half, None, look=look)
    v.see([key], fasteners=False, lw=1.1)
    for (_, a, b), r in K.holes(s.by[key].solid, 0):
        v.circle(a, b, r, lw=0.9)
    v.cl(yc - half - 8, z, yc + half + 8, z)
    v.cl(yc, z - half - 8, yc, z + half + 8)
    for q, line in ((p, 3), (off, 9.5)):
        v.dh(yc - m * q, yc + m * q, y + w + line, mm(2 * q), ref=z + (off if q == p else p), fs=5.6)
        v.dv(x + w + line + 1, z - q, z + q, mm(2 * q), ref=yc + m * (off if q == p else p), right=True, fs=5.6)
    v.dh(yc - m * half, yc + m * half, y - 10.5, mm(2 * half), ref=z - half, above=False, fs=5.6)
    v.dv(x - 11.5, z - half, z + half, mm(2 * half), ref=yc - m * half, fs=5.6)
    v.dv(x - 5, z - c, z + c, mm(2 * c), ref=yc - m * c if key == "a-bracket" else yc, fs=5.6)
    if key == "a-bracket":
        v.dh(yc - m * c, yc + m * c, y - 4, mm(2 * c), ref=z - c, above=False, fs=5.6)
    s.title(x + w / 2, y + w + 20, name, fs=7.4)
    s.text(x + w / 2, y + w + 16, sub, fs=5.8, ha="center", va="bottom")
    return v


def sheet7():
    (pa, ja), (pb, jb) = D.assembly("a"), D.assembly("b")
    s = Sheet(7, "FAN DUCTS, THEIR BAFFLES AND WALL PLATES", "1:3", pa + pb, ja + jb)
    s.MONO = True
    k, lip = 1 / 3, t.END_WALL_T + D.LEG_T
    G = f"22 ga ({D.SHEET:g}mm) galvanized"
    for y, q, who, edge, notch in ((300, D.FAN_A, "FAN A", "far", False), (170, D.FAN_B, "FAN B", "near", True)):
        v = panel(s, 58, y, k, q.depth, 1, False, f"{who} DUCT — SIDE WALL, 2 OFF", G)
        v = panel(s, 224, y, k, q.depth, 0, notch, f"{who} DUCT — TOP AND BOTTOM WALL, 2 OFF", f"{G} · lower edge here = the {edge} side")
    x = 412
    v = wall_plate(s, x, 296, k, "a-bracket", "right", t.FAN_A_YD, t.FAN_A_H, "FAN A WALL BRACKET — 1 OFF", f"from the container · {fmt_stock(D.LEG_T)} 6061 aluminum")
    yc, z, r = t.FAN_A_YD, t.FAN_A_H, D.BORE + D.LEG_T
    v.circle(yc, z, r, ls=(0, (4, 2.5)), lw=0.7)
    X = lambda q: x + 130 * k + (q - yc) * v.sx * k
    v.lead(yc + v.sx * 107, z + 60, x + 116, 368, "8× M4 tapped right\nthrough, Ø3.3 drill", fs=6)
    v.lead(yc + v.sx * D.CORNER, z - D.CORNER, x + 116, 306, f"4× 15/64in (Ø{D.TEK_D:.1f})\nTHROUGH", fs=6)
    v.lead(yc + v.sx * r * 0.94, z - r * 0.34, x + 116, 328, f"{fmt_dia(round(2 * r, 1))} THROUGH for the\nlip; {fmt_dia(t.FAN_DIAM)} inside it", fs=6)
    v = wall_plate(s, x, 166, k, "b-flange", "left", t.FAN_B_YD, t.FAN_B_H, "FAN B MOUNTING FLANGE — 1 OFF", f"from the container · {fmt_stock(D.LEG_T)} 6061 aluminum")
    yc, z = t.FAN_B_YD, t.FAN_B_H
    v.lead(yc + v.sx * 107, z + 60, x + 116, 238, "8× M4 tapped right\nthrough, Ø3.3 drill", fs=6)
    v.lead(yc + v.sx * 4.5, z - D.CORNER, x + 116, 176, "2× Ø9 THROUGH", fs=6)
    v.lead(yc + v.sx * D.BORE * 0.94, z - D.BORE * 0.34, x + 116, 198, f"{fmt_dia(t.FAN_DIAM)} THROUGH", fs=6)
    x, y = 58, 78
    v = s.view(x, y, D.BAFFLE_W * k, D.DW * k, k, 0, 0, None)
    v.rect(0, 0, D.BAFFLE_W, D.DW, lw=1.1)
    v.dh(0, D.BAFFLE_W, y - 4, mm(D.BAFFLE_W), ref=0, above=False, fs=5.6)
    v.dv(x - 5, 0, D.DW, mm(D.DW), ref=0, fs=5.6)
    s.title(x + D.BAFFLE_W * k / 2, y + D.DW * k + 7, "BAFFLE — 4 OFF", fs=7.4)
    s.text(x + D.BAFFLE_W * k / 2, y + D.DW * k + 3, G, fs=5.8, ha="center", va="bottom")
    x, y, long = 150, 104, math.pi / 2 * (t.FAN_DIAM + D.LEG_T)
    v = s.view(x, y, long * k, lip * k, k, 0, 0, None)
    v.rect(0, 0, long, lip, lw=1.1)
    v.dh(0, long, y - 4, f"{mm(long)}, before rolling", ref=0, above=False, fs=5.6)
    v.dv(x - 5, 0, lip, mm(lip), ref=0, fs=5.6)
    s.title(x + long * k / 2, y + lip * k + 8, "FAN A BRACKET LIP — 2 HALF-RINGS", fs=7.4)
    s.text(x + long * k / 2, y + lip * k + 4, f"{fmt_stock(D.LEG_T)} 6061 aluminum", fs=5.8, ha="center", va="bottom")
    s.notes(["NOTES", "1. Dashed lines are folds. Both folds of a wall turn outward, away from the air, 90°. Sizes are those of the folded wall, outside to outside: take your own bend allowance off at each fold.",
             "2. Every hole is placed from the free edge beside it and from the center line, so the bend allowance does not move it. Lip: Ø4.5 for the M4 screws. Mouth flange: Ø5.5 for the M5 bolts.",
             "3. The side walls carry the mouth flange's corners. The top and bottom walls stand between them. Weld the four long corners and the flange's corner seams light-tight."],
            ["ASSEMBLY",
             "4. Baffles: weld each to the top and the bottom wall on its dotted line, and to the side wall it stands against, light-tight. Baffle 1 is the one by the wall lip.",
             "5. Fan A's bracket: roll the two half-rings to Ø150 inside and weld them into the plate, flush with its container side. They go through the wall hole.",
             "6. Inside faces flat black (Sheet 2). Deburr all edges."])
    return s


SHEETS = {f"ventilation-sheet{n}.png": f for n, f in enumerate((sheet1, sheet2, sheet3, sheet4, sheet5, sheet6, sheet7), 1)}
