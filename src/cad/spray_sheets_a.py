# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_sheets_a.py — spray bar assembly sheets 1–7, from spray_def.py and spray_tray_def.py."""
import math
from dataclasses import replace

import kernel as K
import part as P
import sheet as S
import spray_def as D
import spray_tray_def as T
import tbs_constants as t
import walkway_def as W
import water_parts as WP
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num

GRAY, WATER, WARN, GREEN, HOSE = "#707078", "#2979B8", "#CC2020", "#2E7D32", "#2979B8"
GY, CX, PZ = D.GY, D.CX, D.PZ
FL = t.tray_floor_z(CX, GY)                               # the floor under the bar at mid-tray
FM = FL - t.PROC_TRAY_LAP_DROP                             # the middle panel's, under mid-beam
UP = FL - D.FLOOR                                         # the bar as drawn, lifted onto it
BEAM = f"{fmt_in(D.B)[:-2]}×{fmt_in(D.B)[:-2]}×0.062in 304-SS square"
TUBE0, TUBE1 = t.SPRAY_BEAM_TUBE_X_L, t.SPRAY_BEAM_TUBE_X_R
WING = "0.190in AL"


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 14, "SPRAY BAR ASSEMBLY", "TBS-001"


def bar(skip=(), floor=FL, yd=GY):
    """The bar on the tray floor where it stands, without the parts a sheet leaves out."""
    parts, js = D.at(*D.build(), yd=yd, floor=floor)
    return [p for p in parts if not p.key.startswith(tuple(skip) or "?")], js


def on_slope(parts, js):
    """The bar tipped with the tray's fall, so its near and far wheels both stand on the floor."""
    a = math.atan(t.PROC_TRAY_SLOPE)
    m, c = ((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))), (CX, GY, FL)
    spot = lambda q: tuple(c[i] + sum(m[i][k] * (q[k] - c[k]) for k in range(3)) for i in range(3))              # noqa: E731
    for p in parts:
        p.solid, p.blank = K.place(p.solid, m, c, c), None
    for j in js:
        j.solid, j.at = K.place(j.solid, m, c, c), spot(j.at)
    return parts, js


def tray(*only):
    parts, js = T.build()
    keep = [p for p in parts if p.key.startswith(only or "")]
    return keep, js


def block(key, name, solid, color="#E0E0D8", alpha=1.0):
    return P.Part(key, name, solid, None, "", color, make="context", alpha=alpha)


def ground(x0, x1, y0=-40, y1=2400):
    return block("ground", "Container floor", K.box(x0, y0, -30, x1 - x0, y1 - y0, 30))


def arrow(v, x0, z0, x1, z1, color=S.C_OUT, style="-|>", lw=1.2, rad=0):
    v.ax.annotate("", xy=(x1, z1), xytext=(x0, z0), arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"), zorder=25, annotation_clip=False)


def fan(v, x, z, floor, edge=False):
    """The half-circle sheet of water leaving a jet: from the front as far as the next jet on each side, or its thin edge."""
    a, w = (0.8, 2) if edge else (0, t.SPRAY_BAR_NOZZLE_PITCH)
    v.poly([(x - a, z), (x + a, z), (x + w, floor), (x - w, floor)], fc=WATER, ec=WATER, lw=0.4, alpha=0.35 if edge else 0.16, zorder=3)


def jet_thread(v, y, m, down):
    """The 10-32 thread on a jet's tail where it is cut: crest strokes each side of its bore, from the collar at `y` to the point; `m` is the jet's axis."""
    r, c, n = t.SPRAY_JET_THREAD_D / 2, D.JET_BORE / 2, t.SPRAY_JET_TAIL_L - D.JET_POINT
    for i in range(1, 7):
        q = y - n * i / 7
        for a, b in ((-r, -c), (c, r)):
            v.line(*(([m + a, m + b], [q, q]) if down else ([q, q], [m + a, m + b])), color="white", lw=0.7, zorder=14)


def zigzag(v, pts, lw=1.0):
    v.line([p[0] for p in pts], [p[1] for p in pts], clip=False, lw=lw, zorder=25)


def broken(v, x, z0, z1):
    """Break line where a long part runs out of the view."""
    m, a = (z0 + z1) / 2, 3 / v.k
    v.line([x, x, x + a, x - a, x, x], [z0, m - 2 * a, m - a, m + a, m + 2 * a, z1], clip=False, lw=0.9, zorder=26)


# ── 2 ──
def sheet2():
    parts, js = on_slope(*bar())
    base, tj = tray("panel-r", "panel-m", "shim-slope-5", "shim-slope-3", "shim-gutter")
    deck, _ = P.beside(W.build(), "deck-near-widened")
    wall = block("wall", "Pinhole wall", K.box(CX - 200, -t.WALL_T, 0, 400, t.WALL_T, 1500), "#C9C9C9")
    s = Sheet(2, "CROSS SECTION — BEAM ASSEMBLY (LOOKING ALONG X, TOWARD THE CARGO DOORS)", "A + B 1:1 · CONTEXT 1:8", [*parts, *base, *deck, wall, ground(0, 5000)], js + tj)
    bz, bt, cl = D.ZB + UP, D.ZT + UP, FL + t.SPRAY_CHEEK_BOLT_RISE

    # A: at the right-hand carriage, through its outer saddle and bolt line
    x, y = 112, 34
    a = s.view(x, y, 300, 108, 1, GY - 150, -14, "A — SECTION AT A CARRIAGE, THROUGH THE SADDLE AND THE CHEEK BOLTS (1:1)", look="left")
    at = D.stations(t.SPRAY_BEAM_X_R, -1)[2][0]
    a.cut(at, ["cr-", "beam"], beyond=40, pull=1)
    a.cut(at, ["panel-r", "shim-slope-5", "ground"], fasteners=False)
    n, f = GY - 100, GY + 100
    zw = FL + t.SPRAY_BAR_AXLE_RISE
    for q in (n, f):
        a.cl(q, FL - 6, q, FL + 48)
    a.circle(n, zw, 31, ec=GREEN, lw=1.2, ls="--", zorder=20)
    a.text(n, zw + 35, "C", color=GREEN, bold=True, fs=9)
    a.dh(n, f, y - 5, f"{fmt_mm(t.SPRAY_BAR_WHEEL_SP)} WHEEL SPACING", ref=FL)
    a.dh(GY - D.B / 2, GY + D.B / 2, y + 100, f"{fmt_in(D.B)} ({fmt_mm(D.B)})", ref=bt)
    a.dv(x + 300 + 26, FL, bt, f"{fmt_mm(bt - FL)}\nCARRIAGE HT", ref=GY + D.B / 2, right=True)
    a.dv(x + 146, FL, bz, f"{fmt_mm(t.SPRAY_BAR_BEAM_BOT_RISE)}\nBEAM CLR", right=True)
    a.dv(x - 8, FL, FL + t.SPRAY_BAR_WHEEL_DIA, f"Ø{t.SPRAY_BAR_WHEEL_DIA}", ref=n - 6)
    L, R = x - 18, x + 300 + 40
    a.lead(f + 4, FL + 4, R, y + 25, f"{fmt_mm(t.SPRAY_CARRIAGE_BOTTOM_CLR)} CARRIAGE CLR (saddle to floor)")
    a.lead(n - 12, FL + 4, L, y + 22, f"Ø{t.SPRAY_BAR_WHEEL_DIA}\nACETAL WHEEL", ha="right", color=GRAY)
    a.lead(n - 9, zw - 6, L, y + 74, "SS AXLE SADDLE\n(M6×20 UP, NYLOC ON TOP)", ha="right", color=GRAY)
    a.lead(n + 1, zw + 2, L, y + 86, f"{fmt_dia(t.SPRAY_CARRIAGE_AXLE_D)} SS\nAXLE PIN", ha="right", color=GRAY)
    a.lead(n + 38, FL + 24, L, y + 96, f"CARRIAGE WING ×2\n({WING}, WHEEL SLOT)", ha="right")
    a.lead(GY + 24, cl, R, y + 104, "M5×55 THROUGH-BOLT + NYLOC\n(304 CRUSH TUBE INSIDE)")
    a.lead(GY + D.B / 2 + 1.5, bz + 28, R, y + 86, "304 ANGLE CHEEK 1in×1in×⅛in\n(EACH SIDE, SHEET 12)")
    a.lead(GY + 35, FL + 32, R, y + 56, "M5×16 FLAT HEAD\nCHEEK → WING (CSK FLUSH\nUNDER, NYLOC ON TOP)")
    a.lead(GY + 140, FL - 0.4, R, y + 41, "FORMED 316/304-SS PAN (rims up-bent,\ndog-ear corners) — set on the tapered shim ramp", color=GRAY)
    a.lead(GY + 132, 9, R, y + 8, "TAPERED HDPE SHIM RAMP\n(tilts the whole pan · Yd-only 1:200)", color=GRAY)

    # B: at mid-beam, the manifold and a jet stepped forward to the jet's own plane
    x, y = 326, 184
    b = s.view(x, y, 124, 178, 1, GY - 62, 10, "B — STEPPED SECTION AT MID-BEAM: BALL JOINT + ARM ON THE\nBEAM CENTER, MANIFOLD AT A JET (1:1)", look="left")
    b.see(["feed-"], past=CX + 60, fasteners=False, faint=True)
    b.cut(CX, ["joint", "arm"], pull=14, leave=["Ball-joint screw"])
    jet = "jet-24"
    b.cut(D.JETS[23], ["beam", "manifold", "water", jet], fasteners=False)
    b.see(["tie-09"], fasteners=False)
    b.cut(CX, ["panel-m", "ground"], fasteners=False)
    b.cut(t.PROC_TRAY_SHIM_XS[2] + 5, ["shim-slope-3"], fasteners=False)
    for j in s.js:
        if j.name == "Ball-joint screw" and j.at[0] > CX:
            S.symbol(b, j, (j.at[1], j.at[2]), (0, -1), z=1.5)      # behind the cut, so the joint and the beam cover them
    jy, jz = GY + D.PY + t.SPRAY_JET_Y_OFF, D.PZ + UP
    fan(b, jy, jz, FM, edge=True)
    ball = D.BALL_Z + UP
    pin = P.move((CX, GY, ball), D.U, D.S_PIN)
    b.dv(x + 28, bt, bt + t.SPRAY_JOINT_H, f"{fmt_mm(t.SPRAY_JOINT_H)}\nJOINT", ref=GY - 10)
    clr = t.WALKWAY_H - t.WALKWAY_GRATE_T - (D.ZT)
    b.dv(x + 122, FM, jz, f"{fmt_mm(t.SPRAY_JET_TIP_RISE + FL - FM)}\nSLOT", ref=jy, right=True)
    L, R = x - 24, x + 124 + 8
    b.lead(*P.move(P.move((CX, GY, ball), D.U, 88), (0, D.U[2], -D.U[1]), -11.9)[1:], L, y + 166, "1in OD AL TUBE\n(0.065in WALL)", ha="right")
    b.lead(*pin[1:], L, y + 150, f"{t.SPRAY_ARM_PIN_D} × {t.SPRAY_ARM_PIN_L}mm\nSPRING PIN\n(Sheet 14)", ha="right", color=GRAY)
    b.lead(GY - 19, 124, L, y + 122, "TURNED AL ADAPTER\nM10 female → Ø22 spigot\n+ M10 jam nut", ha="right")
    b.lead(GY - 11, bt + 15, L, y + 94, "igus GFSM-10-AG-ES\nFLANGE BALL JOINT (M10 SS stud)", ha="right")
    b.lead(GY - 14, bt + 9, L, y + 74, "4× #10 SELF-DRILLING SCREW\n(FLANGE → BEAM TOP WALL)", ha="right", color=GRAY)
    b.lead(GY + 46, bt + 72, R, y + 150, f"1/2\" FLEX HOSE, {fmt_dia(t.SPRAY_FEED_HOSE_OD)} from\nthe center tee's top barb,\nfree here: its first tie is\n{t.SPRAY_FEED_HOSE_TIE_S}mm up the arm", color=HOSE)
    b.lead(GY + 10, bt - 1, R, y + 116, BEAM)
    b.lead(GY + D.PY + 6, D.PZ + UP + 10, R, y + 92, "3/4\" LDPE POLY MANIFOLD\n(SIDE-MOUNTED)")
    b.lead(jy + 3, jz + 2, R, y + 70, f"HALF-CIRCLE JET ×{t.SPRAY_BAR_N_NOZZLES}\n(SCREWED INTO THE PIPE)", color=GREEN)
    b.lead(jy + 1, FM + 30, R + 6, y + 46, "SPRAY FAN\n(ON EDGE)", color=WATER)
    e = P.move((CX, GY, ball), D.U, 62)
    arrow(b, GY - 42, ball + 40, GY + 12, ball + 60, color=WARN, style="<->", rad=-0.35)
    b.text(GY + 11, ball + 45, "MULTI-AXIS\nARTICULATION", color=WARN, fs=6)
    q = P.move((CX, GY, ball), D.U, 112)
    arrow(b, q[1] + 22, 168, q[1] + 14, 185)
    b.text(q[1] + 44, 178, "ARM CONTINUES\nTO THE OPERATOR", bg=True)

    # context
    x, y, k = 24, 182, 1 / 8
    c = s.view(x, y, 176, 180, k, -60, -40, "WHERE IT STANDS (1:8)", look="left")
    c.see(["arm", "feed", "joint", "cl-", "jet-01", "manifold"], fasteners=False)
    c.cut(CX - 90, ["beam", "panel-m", "ground", "wall"], fasteners=False, breaks=False)
    c.see(["wk-deck-near"], fasteners=False, faint=True, zorder=1)
    g = t.WALKWAY_GRATE_WALL_GAP
    c.dh(g, g + t.WALKWAY_W, y + 34, f"{t.WALKWAY_W}mm WALKWAY", ref=t.WALKWAY_H)
    c.dv(x + 88, 0, t.WALKWAY_H, f"{t.WALKWAY_H}mm\nDECK HGT", ref=520, right=True)
    c.lead(400, 130, x + 60, y + 58, f"NEAR WALKWAY\n(widened to {t.WALKWAY_NEAR_WIDE_W}mm here)", color=GRAY)
    c.lead(872, 740, x + 86, y + 112, "ARM + POLE\nto the operator's hand", ha="right")
    first, slack = P.move((CX, GY, ball), D.U, t.SPRAY_FEED_HOSE_TIE_S), t.SPRAY_FEED_HOSE_LOOP_L
    c.lead(first[1] + 33, first[2] + 12, x + 153, y + 80, f"FIRST TIE, {t.SPRAY_FEED_HOSE_TIE_S}mm up\nfrom the ball joint")
    c.lead(GY + 46, 290, x + 172, y + 56, f"FREE LOOP, {slack}mm of hose:\nthe slack that lets the arm tip\n{t.SPRAY_LEAN_BACK}° to the wall, {t.SPRAY_LEAN_FWD}° away", color=HOSE)
    c.text(50, 1000, "PINHOLE WALL", rotation=90)
    c.lead(80, 60, x + 24, y + 12, "RIM", fs=6)
    s.notes(["CROSS SECTION:", f"1. Beam rides on Ø{t.SPRAY_BAR_WHEEL_DIA} acetal wheels through slots in the wings; the axle bears on the wing underside, a saddle each side retains it.",
             "2. A 304 angle cheek per wing: vertical leg through-bolted across the beam (crush tube inside), horizontal leg bolted down onto the wing. Nothing under the beam.",
             "3. Ball joint on the beam top → arm → pole through walkway slit."],
            ["WATER + TRAY:", "4. Water: SIDE poly manifold → 10-32 half-circle jet, slot down → a thin fan along the beam (Sheet 7).",
             "5. Tray = formed 316/304-SS pan (3 bolted panels — Sheet 11) on the tapered shim ramp (slope = pan tilt).",
             f"6. Beam top to the walkway arms, at the near rim: {fmt_mm(t.WALKWAY_BRACKET_ARM_Z0 - D.ZT)} (Tray slope Sheet 3); to the grate above it, ≈{fmt_num(round(clr))}mm CLR."])
    return s


def sheet1():
    parts, js = bar()
    pan, tj = tray()
    deck = P.beside(W.build(), "deck-near", "deck-left")[0]
    arms, bolts = P.beside(W.build(), "cn")
    for p in arms:
        p.color = P.ST
    feed, _ = P.beside((WP.lines("TAP-01 + spray-bar supply"), ()), "BV-06", "BV-05", "3W-BV-05", "Spray-bar supply hose")
    wall = block("endwall", "Container end wall", K.box(-t.WALL_T, -30, 0, t.WALL_T, 2400, 1960), "#C9C9C9")
    s = Sheet(1, "GANTRY ELEVATION — X-Z SECTION FROM FILM PLANE", "ELEVATION 1:6 · DETAILS 1:2", [*parts, *pan, *deck, *arms, *feed, wall, ground(-60, 5000)], js + tj + bolts)
    x, y, k = 34, 44, 1 / 6
    x0 = 2790
    v = s.view(x, y, 2850 * k, 1985 * k, k, x0, -35, None, look="near")
    s.title(250, y + 336, "GANTRY ELEVATION — VIEW FROM FILM PLANE\n(1:6, true scale: cut along the tray inboard of the bar, looking toward the pinhole wall; X runs right to left)")
    v.see(["wk-deck", "wk-cn", "wk-BV-0", "wk-3W-", "wk-Spray-bar supply"], faint=True, zorder=1)
    v.see(["beam", "manifold", "jet", "tie", "cl-", "clamp", "joint", "arm", "feed", "wk-Spray-bar supply"], zorder=2)
    v.cut(GY + 200, ["panel", "shim", "ground", "endwall"], fasteners=False)
    z = t.WALKWAY_H
    op = 1640
    body(v, op, z, 1780)
    broken(v, x0 - 6, -30, 330)
    v.cl(CX, -60, CX, 1500)
    v.dv(x + 470, 0, z, f"{t.WALKWAY_H}mm\nDECK", ref=290, right=True)
    v.dv(x + 116, 0, t.BV06_Z, f"{t.BV06_Z}mm BV-06", ref=t.BV05_X)
    v.dh(TUBE0, x0, y - 6, f"{fmt_mm(t.SPRAY_BEAM_TUBE_L)} BEAM (CONTINUES →, TOWARD THE IBC END)", ref=(35, 20), above=False)
    v.text(CX, v.Z(y - 11), "CL BEAM CENTER", color=S.C_CL)
    v.lead(op - 60, 1100, x + 238, y + 214, "1780mm\noperator\n(shoes)", color=WATER)
    v.lead(CX + 12, 1450, x + 6, y + 240, "ARM + POLE\n(THROUGH WALKWAY SLIT)", color="#8A6A00", ha="left")
    v.lead(t.BV05_X, t.BV06_Z + 20, x + 108, y + 196, f"BV-06 @ Z={t.BV06_Z}mm\n(1/2\" BALL VALVE)\nWAIST HEIGHT", color=WATER)
    v.lead(CX - 124, 475, x + 121, y + 104, f"1/2\" FLEX HOSE\n→ CENTER FEED\n({t.SPRAY_BAR_HOSE_M}m, COILED)", color=HOSE)
    v.lead(1100, z - 14, x + 246, y + 48, f"NEAR WALKWAY (PROJECTED, BEHIND THE BAR)", color=GRAY)
    v.lead(430, z - 6, x + 392, y + 48, "LEFT WK", color=GRAY)
    v.lead(-t.WALL_T / 2, 1500, x + 452, y + 270, "CONTAINER\nWALL (X=0)", ha="right", color=GRAY)
    v.lead(1500, 12, x + 200, y - 2, "PROCESSING TRAY (316/304 SS) ON TAPERED HDPE SHIMS", color=GRAY)
    v.circle(TUBE0 + 60, 50, 95, ec=WARN, lw=1.4, ls="--", zorder=20)
    v.text(TUBE0 + 60, 175, "DETAIL A", color=WARN, bold=True, bg=True)

    dx, dy = 342, 178
    a = s.view(dx, dy, 124, 78, 0.5, 520, -4, "DETAIL A — LEFT END (1:2)", look="near")
    a.cut(GY + 200, ["panel", "shim", "ground"], beyond=None, fasteners=False)
    a.see(["beam", "manifold", "jet", "tie", "cl-", "clamp"])
    a.see(["wk-deck-left"], fasteners=False, faint=True, zorder=1)
    a.lead(326, FL + 8, dx + 128, dy + 6, "CARRIAGE\n(SEE CROSS\nSECTION)")
    a.dv(dx - 5, FL, D.ZB + UP, f"{fmt_mm(t.SPRAY_BAR_BEAM_BOT_RISE)}\nBEAM CLR", ref=516, right=False)
    a.lead(480, D.ZT + UP - 2, dx - 6, dy + 66, f"{BEAM} — {fmt_mm(t.SPRAY_BEAM_TUBE_L)} LONG\n— SIDE 3/4\" LDPE MANIFOLD + {t.SPRAY_BAR_N_NOZZLES} NOZZLES", ha="right")
    for q in D.JETS[:1]:
        fan(a, q, D.PZ + UP, FL)

    dx, dy = 342, 86
    c = s.view(dx, dy, 124, 74, 0.5, CX + 124, -4, "AT THE BEAM CENTER (1:2)", look="near")
    c.cut(GY + 200, ["panel", "shim", "ground"], fasteners=False)
    c.see(["beam", "manifold", "jet", "tie", "joint", "arm", "feed"])
    c.see(["wk-deck-near"], fasteners=False, faint=True, zorder=1)
    for q in D.JETS[18:22]:
        fan(c, q, D.PZ + UP, FM)
    c.lead(CX + 14, z - 10, dx - 6, dy + 72, f"{t.SPRAY_BAR_SLIT_W}mm SLIT (NEAR WALKWAY\nAT POLE POSITION)", ha="right")
    c.lead(CX - 10, D.PZ + UP, dx + 128, dy + 22, "SINGLE CENTER\nFEED (TEE,\nBRANCH UP)", color=GREEN)
    s.notes(["GANTRY ELEVATION — SECTION THROUGH NEAR WALKWAY:", f"1. {BEAM} beam, {fmt_mm(t.SPRAY_BEAM_TUBE_L)} long, open ends flush with the carriages. 3/4\" LDPE poly SIDE-mounted.",
             f"2. {t.SPRAY_BAR_SLIT_W}mm slit in walkway at beam center X for pole passage."],
            ["WATER:", f"3. BV-06 on pinhole wall above the BV-05 selector, 150mm toward the EP of the pinhole centerline, waist height → flex hose → single center feed into the side poly manifold.",
             f"4. {t.SPRAY_BAR_N_NOZZLES}× half-circle jets screwed into the poly, slot down: each fan runs along the beam past the next jet."])
    return s


def body(v, x, z, tall):
    """A standing person, for scale."""
    h = tall
    r = h * 0.055
    half = [(0.03, 0), (0.045, 0.015), (0.042, 0.25), (0.068, 0.47), (0.06, 0.6), (0.1, 0.79), (0.085, 0.825), (0.03, 0.845), (0.027, 0.9)]
    pts = [(x + a * h, z + b * h) for a, b in half] + [(x - a * h, z + b * h) for a, b in reversed(half)]
    v.poly(pts, fc="#CFE0F0", ec=WATER, lw=0.9, zorder=3)
    v.circle(x, z + h - r, r, fill=True, fc="#CFE0F0", ec=WATER, lw=0.9, zorder=3.1)


SLITS = ((t.PROC_TRAY_YD_NEAR, t.WALKWAY_GRATE_WALL_GAP + t.WALKWAY_NEAR_WIDE_W), (t.C_WID - t.WALKWAY_GRATE_WALL_GAP - t.WALKWAY_W, t.PROC_TRAY_YD_FAR))


def sheet3():
    parts, js = bar()
    pan, tj = tray("panel")
    deck = P.beside(W.build(), "deck")[0]
    for p in deck:
        p.color = "#EAD9C2" if "lift-out" in p.name else "#CDD0D4"
    s = Sheet(3, "PLAN VIEW — WALKWAYS & SLIT POSITIONS", "PLAN 1:12 · SLIT DETAIL 1:5", [*parts, *pan, *deck], js + tj)
    x, y, k = 34, 60, 1 / 12
    v = s.view(x, y, t.C_LEN * k, t.C_WID * k, k, 0, 0, None, look="top")
    s.title(x + t.C_LEN * k / 2, y + t.C_WID * k + 10, "PLAN VIEW — WALKWAYS & SLIT POSITIONS\n(LOOKING DOWN, 1:12)")
    v.rect(0, 0, t.C_LEN, t.C_WID, fc="none", lw=2, zorder=20)
    v.see(["panel"], fasteners=False, zorder=1)
    v.see(["beam", "manifold", "jet", "cl-", "cr-", "arm", "joint", "feed"], fasteners=False, zorder=3)
    v.see(["wk-deck"], fasteners=False, zorder=4, alpha=0.3)
    w = t.SPRAY_BAR_SLIT_W
    for a, b in SLITS:
        v.rect(CX - w / 2, a, w, b - a, fc="#FF6666", ec=WARN, lw=1.2, alpha=0.55, zorder=12)
    v.cl(CX, -40, CX, t.C_WID + 40)
    v.dh(0, t.C_LEN, y - 9, f"{t.C_LEN}mm CONTAINER", ref=0, above=False)
    v.dv(x - 9, 0, t.C_WID, f"{t.C_WID}mm", ref=0)
    arrow(v, 1100, t.PROC_TRAY_YD_NEAR, 1100, t.PROC_TRAY_YD_FAR, color=WATER, style="<->")
    v.text(1130, GY + 350, f"TRAVEL\n{t.SPRAY_BAR_TRAVEL}mm\n(rim to rim)", color=WATER, ha="left", bg=True)
    v.text(3500, GY - 420, "PROCESSING TRAY", bg=True)
    v.text(3500, 160, "NEAR WALKWAY", bg=True)
    v.text(3500, t.WALKWAY_FAR_YD + 150, "FAR WALKWAY", bg=True)
    v.text(430, GY + 500, "LEFT\nWALKWAY", bg=True)
    v.text(4452, GY + 500, "RIGHT\nWALKWAY", bg=True)
    v.text(1500, -70, "PINHOLE WALL (Yd=0)")
    v.lead(3300, GY + 6, x + 290, y + 122, "BEAM (EXAMPLE POSITION)")
    for px, qx, ha in ((D.stations(t.SPRAY_BEAM_X_L, 1)[0], x + 96, "left"), (D.stations(t.SPRAY_BEAM_X_R, -1)[0], x + 350, "right")):
        v.lead(px, GY - 128, qx, y + 74, "WHEEL CARRIAGE, under the walkway\n(walkways drawn see-through)", ha=ha)
    v.lead(CX + 50, 1000, x + 214, y + 66, "ARM + POLE, to the\noperator on the near\nwalkway")
    (n0, n1), (f0, f1) = SLITS
    v.lead(CX - w / 2, 300, x + 186, y + 58, f"{w}mm SLIT @ BEAM CENTER\n(WALKWAY EDGE TO TRAY LIP —\nNEAR {fmt_mm(n1 - n0)}, FAR {fmt_mm(f1 - f0)})", ha="right", color=WARN)
    for i, (a, b, name) in enumerate(((n0, n1, "NEAR"), (f0, f1, "FAR"))):
        dx, dy = 90 + 250 * i, 292
        z0 = 0 if i == 0 else t.C_WID - 560
        q = s.view(dx, dy, 120, 112, 0.2, CX - 300, z0, f"{name} WALKWAY SLIT (1:5)", look="top")
        q.see(["panel"], fasteners=False, zorder=1)
        q.see(["wk-deck"], fasteners=False, zorder=4)
        q.rect(CX - w / 2, a, w, b - a, fc="#FF6666", ec=WARN, lw=1, alpha=0.45, zorder=12)
        q.cl(CX, z0 + 5, CX, z0 + 555)
        q.dv(dx + 128, a, b, fmt_mm(b - a), ref=CX + w / 2, right=True)
        q.dh(CX - w / 2, CX + w / 2, dy - 5, f"{w}mm SLIT", ref=a, above=False)
        lip = t.PROC_TRAY_YD_NEAR if i == 0 else t.PROC_TRAY_YD_FAR
        q.lead(CX - 200, lip, dx - 6, dy + (20 if i == 0 else 88), "TRAY LIP\n(under the deck)", ha="right", color=GRAY)
        q.lead(CX - 200, b if i == 0 else a, dx - 6, dy + (100 if i == 0 else 30), "DECK\nINNER EDGE", ha="right")
        q.line([CX - 300, CX + 300], [lip, lip], color=GRAY, ls="--", lw=0.8, zorder=13)
    s.notes(["NOTES", f"1. The slit runs from the deck's inner edge out to the tray lip, {w}mm wide on the beam's center line (X{CX}).",
             f"2. The near deck is the widened piece here ({t.WALKWAY_NEAR_WIDE_W}mm, X{t.WALKWAY_NEAR_WIDE_X_L}–{t.WALKWAY_NEAR_WIDE_X_R}), so its slit is the longer one. Both decks stand {t.WALKWAY_GRATE_WALL_GAP}mm off the wall."])
    return s


def sheet7():
    parts, js = bar()
    base, tj = tray("panel-m", "shim-slope-3")
    straight = [replace(p, key=f"up-{p.key}", solid=K.shift(p.solid, (0, 0, UP))) for p in D.arm(0) + D.feed(0)]
    s = Sheet(7, "DETAIL B — CENTER FEED · NOZZLE · ARM-TUBE HOSE BUNDLING", "FEED 1.5:1 · NOZZLE 2:1 · ARM 1:4", [*parts, *base, *straight], js + tj)
    bz, bt, cz, my = D.ZB + UP, D.ZT + UP, D.PZ + UP, GY + D.PY
    ty = my + t.SPRAY_FEED_TEE_OFF

    x, y, k = 60, 196, 1.5
    v = s.view(x, y, 184 * k, 128 * k, k, GY - 60, 21, "CENTER FEED CONNECTION (×1) — SECTION AT THE BEAM CL, LOOKING ALONG X (1.5:1; fitting sizes est.)", look="left")
    v.see(["tie-08"], fasteners=False, faint=True)
    v.see(["arm-tube", "arm-pin", "arm-jamnut", "arm-adapter", "joint"], zorder=2.6)
    v.cut(CX, ["beam", "feed-tee", "feed-hose", "feed-stripe"], fasteners=False)
    v.line([GY - 60, GY + 124], [FM, FM], lw=1.2)
    tip = cz + t.SPRAY_FEED_TEE_BRANCH
    arrow(v, ty + 0.5, tip + 34, ty, tip + 4, color="#7FC4F0", lw=1.6)
    v.dv(x + 176, cz, tip, f"{fmt_mm(t.SPRAY_FEED_TEE_BRANCH)}", ref=ty, right=True)
    L, R = x - 6, x + 184 * k + 4
    v.lead(GY - 32, 146, L, y + 184, "ARM (SHEET 14)", ha="right")
    pin = P.move((CX, GY, D.BALL_Z + UP), D.U, D.S_PIN)
    v.lead(pin[1] - 2, pin[2], L, y + 158, f"{t.SPRAY_ARM_PIN_D} × {t.SPRAY_ARM_PIN_L}mm\nSPRING PIN", ha="right")
    v.lead(GY - 21, cz + 8, L, y + 84, f"NYLON TIE BEYOND\n(±{fmt_mm(t.SPRAY_MANIFOLD_TIE_X0)} OFF CL)", ha="right")
    v.lead(GY - 19, bz + 6, L, y + 40, "1½×1½×0.062in\n304-SS square", ha="right")
    v.lead(GY - 14, bt + 8, L, y + 120, "igus GFSM-10\nBALL JOINT\n4× #10 SELF-DRILLERS\n→ BEAM TOP", ha="right")
    v.lead(ty + 12, tip + 30, x + 186, y + 160, "1/2in BRAIDED SUPPLY HOSE (FROM BV-06),\nSTRAIGHT DOWN ONTO THE TEE", color=HOSE)
    v.lead(ty + 8, cz - 13, x + 186, y + 26, f"3/4×3/4×1/2in BARBED TEE\n(DRIPDEPOT 14683), BRANCH UP;\nBODY ON THE BEAM, PIPE\nBOWS {fmt_mm(round(t.SPRAY_FEED_TEE_OFF))} ROUND IT")
    v.text(GY + 100, FM + 3, "TRAY FLOOR", color=GRAY)

    x, y, k = 112, 44, 2
    n = s.view(x, y, 88 * k, 62 * k, k, GY - 24, FL - 5, "NOZZLE CONNECTION — SECTION AT A JET, LOOKING ALONG X (2:1; TYP. ×40; JET SIZES FROM ITS PHOTO)", look="left")
    n.cut(D.JETS[23], ["beam", "manifold", "water", "jet-24"], fasteners=False)
    n.cut(D.JETS[23], ["panel-m"], fasteners=False)
    jy, jz = my + t.SPRAY_JET_Y_OFF, cz
    fan(n, jy, jz, FM, edge=True)
    jet_thread(n, my + D.OD / 2, cz, False)
    arrow(n, my + 2, cz, jy - 1, cz, color="#BFE4FA", lw=1.6)
    n.dh(my, jy, y + 112, fmt_mm(t.SPRAY_JET_Y_OFF), ref=(cz, cz))
    n.dv(x + 88 * k + 4, FM, jz, f"{fmt_mm(t.SPRAY_JET_TIP_RISE + FL - FM)}\nSLOT", ref=jy, right=True)
    n.dv(x - 5, FM, bz, f"{fmt_mm(t.SPRAY_BAR_BEAM_BOT_RISE + FL - FM)}\nBEAM CLR", ref=GY - 19)
    n.lead(GY - 10, bt - 1, x - 8, y + 108, BEAM.replace("304-SS", "\n304-SS"), ha="right")
    R = x + 88 * k + 22
    n.lead(my + 5, cz + 11, R, y + 118, "3/4\" LDPE POLY\nMANIFOLD")
    n.lead(jy + 3, cz + 1, R, y + 92, "HALF-CIRCLE JET MSBL180-10\nAT 3 O'CLOCK, SLOT DOWN", color=GREEN)
    n.lead(my + D.OD / 2 - 4, cz - t.SPRAY_JET_THREAD_D / 2 + 0.3, x + 97, y + 29, "10-32 TAIL SCREWED IN UNTIL\nTHE COLLAR MEETS THE PIPE", ha="right", color=GREEN)
    n.lead(my + D.OD / 2 - 0.8, cz + 3, R, y + 106, f"JET HOLE IN THE {fmt_mm(t.SPRAY_BAR_POLY_WALL)} WALL:\nSTART AT {fmt_dia(t.SPRAY_JET_HOLE_D)}, PUNCHED OR DRILLED;\nTHE BENCH TEST SETTLES IT", color=WARN)
    n.lead(GY - 14, FM - 0.3, x - 8, y + 4, f"MIDDLE PANEL'S FLOOR;\nEND PANELS' {fmt_mm(FL - FM)} HIGHER", ha="right", color=GRAY)

    x, y, k = 440, 44, 0.25
    a = s.view(x, y, 75, 332, k, GY - 60, 0, None, look="left")
    s.title(x + 34, y + 346, "ARM, POLE AND HOSE (1:4)\n(seen along X · shown upright)")
    a.see(["beam", "manifold", "jet"], fasteners=False)
    a.see(["up-"], fasteners=False)
    at = lambda q: D.BALL_Z + UP + q                       # noqa: E731
    top = at(1238)
    zigzag(a, [(GY - 24, top), (GY - 2, top), (GY + 2, top + 12), (GY + 8, top - 12), (GY + 12, top), (GY + 46, top)])
    a.dv(x - 4, at(D.S_SH), at(D.S_TOP), f"ARM {fmt_mm(t.SPRAY_ARM_TUBE_L)} (SHEET 14)", ref=GY - 12)
    a.dv(x + 6, at(D.S_POLE), at(D.S_TOP), f"{fmt_mm(t.SPRAY_POLE_LAP)}", ref=GY - 14)
    q, r = x + 52, GY + D.ON_POLE
    a.lead(GY - 10, at(1100), x - 4, y + 306, "TELESCOPING\nPOOL POLE", ha="right")
    a.lead(GY - 14, at(D.S_TOP - t.SPRAY_POLE_CLIP_IN), x - 4, y + 200, "SPRING CLIP\nTHROUGH BOTH", ha="right")
    a.lead(r + 8, at(D.STRAPS[1]), q, y + 268, "HOOK-AND-LOOP\nSTRAP ×3, ON\nTHE POLE")
    a.lead(r + 6, at(900), q, y + 234, "1/2\" FEED HOSE\n(BEHIND THE ARM)", color=HOSE)
    a.lead(GY + D.ON_ARM + 8, at(D.TIES[1]), q, y + 176, "UV-BLACK CABLE\nTIE ×2, ON THE\nARM TUBE")
    a.lead(GY + 128, at(210), q, y + 84, f"{fmt_mm(t.SPRAY_FEED_HOSE_LOOP_L)} OF HOSE\nFREE BELOW THE\nFIRST TIE", color=HOSE)
    a.lead(GY + 14, at(-44), q, y + 8, "BALL JOINT +\nMANIFOLD")
    return s


def sheet4():
    parts, js = bar(skip=("arm", "feed", "joint"))
    s = Sheet(4, "DETAIL A — MANIFOLD END (FOLD-BACK CLOSURE)", "PLAN 1:1 · FOLD + CLAMP SECTIONS 2:1", parts, js)
    x, y = 66, 50
    v = s.view(x, y, 180, 266, 1, TUBE0 - 6, GY - 133, "DETAIL A — MANIFOLD END (FOLD-BACK CLOSURE)\n(PLAN, LOOKING DOWN — LEFT BEAM END 1:1; RIGHT END MIRRORS)", look="top")
    v.see()
    broken(v, TUBE0 + 174, GY - 26, GY + 50)
    end, apex, wing = TUBE0, t.SPRAY_MANIFOLD_X_L, TUBE0 + t.SPRAY_CARRIAGE_WING_W
    clamp, jet = apex + t.SPRAY_MANIFOLD_FOLD_L, D.JETS[0]
    top = GY + 72
    v.cl(jet, GY + 10, jet, top + 6)
    for i, (a, b, q) in enumerate(((end, apex, f"{fmt_mm(t.SPRAY_MANIFOLD_END_IN_TUBE)} BEAM END → APEX"), (wing, apex, f"{fmt_mm(t.SPRAY_MANIFOLD_END_CLR)} CLR"), (apex, jet, f"{fmt_mm(t.SPRAY_NOZZLE_END_INSET)} END JET"))):
        v.dh(a, b, y + 258 - i * 12 if i else y + 252 + 9, q, ref=(GY + 125, GY + 40) if i == 0 else GY + 45, shift=1.5 if i == 1 else 0)
    v.lead(wing - 8, GY + 60, x - 8, y + 250, "CARRIAGE WING\n(SHEET 10)", ha="right")
    v.lead(end + 6, GY + 32, x - 8, y + 176, "CHEEK\n(SHEET 12)", ha="right")
    v.lead(end + 30, GY, x - 8, y + 130, BEAM.replace("304-SS", "\n304-SS"), ha="right")
    v.lead(jet + 4, GY + D.PY + 20, x + 150, y + 206, "END JET, 10-32 TAIL\nSCREWED INTO THE PIPE", color=GREEN)
    v.lead(t.spray_manifold_tie_xs()[0], GY - 16, x + 130, y + 72, "END TIE: ONE MORE NYLON TIE\nBETWEEN CLAMP AND END JET")
    v.lead(jet + 34, GY + D.PY, x + 130, y + 96, "3/4\" LDPE MANIFOLD")
    x, y = 300, 226
    w = s.view(x, y, 236, 132, 2, apex - 14, GY + 14, "THE FOLD, CUT ON THE PIPE'S CENTER LINE (2:1)", look="top")
    w.cut(PZ + UP, beyond=True, pull=0)
    w.dh(apex, clamp, y + 124, f"{fmt_mm(t.SPRAY_MANIFOLD_FOLD_L)} CLAMP", ref=GY + 45)
    w.lead(apex + 1, GY + D.PY + 13, x - 4, y + 112, "180° FOLD-BACK — LEVEL,\nTAIL AWAY FROM THE BEAM", ha="right")
    w.lead(clamp + 3, GY + 73, x + 122, y + 124, "FIGURE-8 END CLAMP\n(DRIPDEPOT 1533)")
    tie = t.spray_manifold_tie_xs()[0]
    w.dh(apex, tie, y - 6, f"{fmt_mm(t.SPRAY_MANIFOLD_TIE_END)} END TIE", ref=(GY + D.PY, GY + D.PY - D.OD / 2), above=False)
    w.lead(tie, GY + D.PY + D.OD / 2 + 4, x + 124, y + 92, "END TIE")
    w.lead(jet + 2.3, GY + D.PY + D.OD / 2 - 5, x + 178, y + 30, "JET TAIL: 10-32 thread through\nthe pipe wall (sizes from its photo)", color=GREEN)
    jet_thread(w, GY + D.PY + D.OD / 2 + t.spray_manifold_bow(jet), jet, True)
    w.lead(jet + 3, GY + D.PY + D.OD / 2 + 6, x + 178, y + 96, "JET", color=GREEN)
    w.text(apex + 36, GY + D.PY - 3, "WATER", bg=True)
    x, y = 322, 84
    c = s.view(x, y, 206, 96, 2, GY - 23, PZ + UP - 24, None, look="left")
    s.title(x + 103, y + 108, "SECTION AT THE CLAMP\n(LOOKING ALONG X, 2:1)")
    c.cut(clamp + 3, ["beam", "manifold", "clamp"], fasteners=False)
    c.cut(clamp + 3, ["water"], fasteners=False)
    c.dv(x - 5, D.ZB + UP, D.ZT + UP, f"{fmt_in(D.B)} ({fmt_mm(D.B)})", ref=GY - 19)
    c.dh(GY + D.B / 2 + 3, GY + D.B / 2 + 3 + D.OD, y - 5, f"{fmt_mm(D.OD)} OD", ref=PZ + UP, above=False)
    c.lead(GY + D.PY - 4, PZ + UP + 11, x + 88, y + 100, "MANIFOLD")
    c.lead(GY + D.PY + D.OD + 9, PZ + UP - 10.6, x + 168, y + 2, "TAIL (FOLDED BACK)")
    c.lead(GY + D.PY + D.OD + 10, PZ + UP + 12.4, x + 172, y + 94, "FIGURE-8 CLAMP")
    s.notes(["DETAIL A — MANIFOLD END:", f"1. The manifold ends {fmt_mm(t.SPRAY_MANIFOLD_END_IN_TUBE)} in from each beam end — {fmt_mm(t.SPRAY_MANIFOLD_END_CLR)} clear of the carriage wing — so it never passes the carriage.",
             "2. Fold the pipe 180° back on itself, LEVEL and away from the beam (a downward fold would hit the tray floor, an upward one the walkway arms); slide the figure-8 clamp over both legs, its wall bearing on the beam face."],
            ["END JET + CLAMP:", f"3. The end jet sits {fmt_mm(t.SPRAY_NOZZLE_END_INSET)} in from the apex, inboard of the clamp, with one cable tie between them ({fmt_mm(t.SPRAY_MANIFOLD_TIE_END)} in); the jets then run every {fmt_mm(t.SPRAY_BAR_NOZZLE_PITCH)} (Sheet 9).",
             "4. Figure-8 clamp size is not published (DripDepot 1533) — the fold + clamp are drawn to estimate; check the fold fits inside the end-jet station at fit-up."])
    return s


def sheet5():
    parts, js = bar(skip=("arm", "feed", "joint"))
    s = Sheet(5, "DETAIL C — WHEEL ATTACHMENT PLAN (LOOKING DOWN)", "SCALE 1:1", parts, js)
    x, y, X0, Y0 = 108, 40, TUBE0 - 8, GY - 135
    v = s.view(x, y, 270, 270, 1, X0, Y0, None, look="top")
    s.title(x + 135, y + 288, "DETAIL C — WHEEL ATTACHMENT PLAN\n(LOOKING DOWN FROM ABOVE — LEFT END 1:1)")
    v.see()
    broken(v, X0 + 270, GY - 26, GY + 50)
    xc = D.stations(t.SPRAY_BEAM_X_L, 1)[0]
    end, wing = TUBE0, TUBE0 + t.SPRAY_CARRIAGE_WING_W
    v.cl(xc, GY - 131, xc, GY + 131)
    v.cl(end - 6, GY, end + 262, GY)
    for q in (-100, 100):
        v.cl(end - 5, GY + q, wing + 5, GY + q)
    v.dv(x - 12, GY - 100, GY + 100, f"{fmt_mm(t.SPRAY_BAR_WHEEL_SP)} WHEEL SPACING", ref=end)
    v.dh(end, t.SPRAY_MANIFOLD_X_L, y + 272, f"{fmt_mm(t.SPRAY_MANIFOLD_END_IN_TUBE)} MANIFOLD END", ref=(GY + 125, GY + 30))
    v.dh(wing, t.SPRAY_MANIFOLD_X_L, y + 258, f"{fmt_mm(t.SPRAY_MANIFOLD_END_CLR)} CLR", ref=(GY + 125, GY + 30), shift=4)
    v.dh(end, wing, y + 3, f"{fmt_mm(t.SPRAY_CARRIAGE_WING_W)}", ref=GY - 125, above=False)
    v.text(xc, v.Z(y - 9), "WHEEL CL = WING CL")
    v.lead(end, GY - 12, x - 26, y + 92, "BEAM END (open,\nflush)", ha="right")
    R = x + 128
    v.lead(xc + 8, GY + 104, R, y + 238, f"Ø{t.SPRAY_BAR_WHEEL_DIA} WHEEL THROUGH SLOT\nIN WING ({fmt_mm(t.SPRAY_BAR_WHEEL_W)} TREAD)")
    v.lead(wing - 4, GY + 62, R, y + 214, f"CARRIAGE WING ×2\n({WING})")
    v.lead(end + 6, GY + 36, x - 16, y + 196, "304 CHEEK ×2 —\n2× M5 THROUGH-BOLTS\n+ 4× M5 WING BOLTS", ha="right")
    v.lead(end + 226, GY + D.PY + 6, x + 196, y + 206, f"{BEAM}\n+ SIDE 3/4\" LDPE MANIFOLD")
    first, tie = t.spray_manifold_tie_xs()[:2]
    v.lead(tie, GY - 16, x + 196, y + 86, f"NYLON TIE ×{t.SPRAY_MANIFOLD_TIES - 4} @ {fmt_mm(t.SPRAY_MANIFOLD_TIE_PITCH)}\n+ 2 BY THE TEE + 2 END TIES (SHEET 9)")
    v.lead(first, GY - 22, x + 128, y + 66, "END TIE, between the pipe's\nclamp and the end jet")
    v.dh(t.SPRAY_MANIFOLD_X_L, first, y + 258, fmt_mm(t.SPRAY_MANIFOLD_TIE_END), ref=(GY + 30, GY + D.PY + 14))
    v.lead(end + 51, GY - 17, x + 112, y + 86, "BEAM RUNS BETWEEN\nTHE TWO WINGS")
    v.lead(xc + t.SPRAY_CARRIAGE_SADDLE_DX + 3, GY - 100 + 16, R, y + 48, "AXLE-SADDLE M6 NYLOC NUTS\n(M6×20 UP FROM UNDER THE FOOT)\n2 each side of the wheel —\naxle + saddles are under the wing")
    k, x, y = 0.5, 402, 60
    cut = (D.JETS[-3] + D.JETS[-2]) / 2 - 0.1                                 # between two jets; the 0.1 keeps their edges off a pixel boundary
    w = s.view(x, y, math.ceil((TUBE1 + 4 - cut) * k), 130, k, cut, GY - 130, None, look="top")
    s.title(x + (TUBE1 - cut) * k / 2, y + 137, "DETAIL C — THE RIGHT-HAND END (1:2)")
    w.see()
    broken(w, cut, GY - 26, GY + 50)
    s.notes(["DETAIL C — CARRIAGE ARRANGEMENT:", "1. Two separate 0.190in 6061 wings per carriage (Sheet 10), one each side of the beam, 0mm off the beam face, under a 304 angle cheek, flush with the beam end.",
             f"2. Each wheel pokes up through a {fmt_mm(t.SPRAY_CARRIAGE_SLOT_W)} × {fmt_mm(t.SPRAY_CARRIAGE_SLOT_L)} slot ({fmt_mm(t.SPRAY_CARRIAGE_SLOT_CLR)} clear all round); the Ø10 axle bears on the wing underside."],
            ["SADDLES + MANIFOLD:", "3. A formed 304 saddle each side of the wheel holds the axle up; M6 bolts up from under the foot (head under, Sheet 6), nyloc on the wing top.",
             f"4. The side manifold ends {fmt_mm(t.SPRAY_MANIFOLD_END_IN_TUBE)} in from the beam end, {fmt_mm(t.SPRAY_MANIFOLD_END_CLR)} clear of the wing: a fold-back closure held by a figure-8 clamp (Sheet 4); nylon ties hold it to the beam every {fmt_mm(t.SPRAY_MANIFOLD_TIE_PITCH)}, and one at each end (Sheet 9)."])
    return s


def sheet6():
    parts, js = bar(skip=("arm", "feed", "joint"))
    s = Sheet(6, "DETAIL D — WHEEL ATTACHMENT PLAN, REFLECTED (LOOKING UP FROM THE TRAY)", "SCALE 1:1", parts, js)
    x, y = 108, 40
    v = s.view(x, y, 270, 270, 1, TUBE0 - 8, GY + 135, None, look="bottom")
    s.title(x + 135, y + 288, "DETAIL D — WHEEL ATTACHMENT PLAN — REFLECTED (LOOKING UP)\n(SEEN FROM BELOW 1:1 — X runs as in Detail C, Yd runs down the page)")
    v.see()
    broken(v, TUBE0 + 262, GY - 26, GY + 50)
    xc, sad, *_ = D.stations(t.SPRAY_BEAM_X_L, 1)
    end, wing = TUBE0, TUBE0 + t.SPRAY_CARRIAGE_WING_W
    v.dv(x - 12, GY + 100, GY - 100, f"{fmt_mm(t.SPRAY_BAR_WHEEL_SP)} WHEEL SPACING", ref=end)
    v.dv(x - 3, GY - 100 + t.SPRAY_CARRIAGE_SADDLE_DY, GY - 100 - t.SPRAY_CARRIAGE_SADDLE_DY, fmt_mm(2 * t.SPRAY_CARRIAGE_SADDLE_DY), ref=sad[0])
    v.dh(*sad, y + 272, f"{fmt_mm(2 * t.SPRAY_CARRIAGE_SADDLE_DX)} SADDLES", ref=GY - 116)
    v.dh(xc - 10, xc + 10, y + 3, fmt_mm(t.SPRAY_BAR_WHEEL_W), ref=GY + 116, above=False)
    v.cl(end - 6, GY, end + 262, GY)
    for q in (-100, 100):
        v.cl(end - 5, GY + q, wing + 6, GY + q)
    R = x + 128
    v.lead(xc + 6, GY - 104, R, y + 250, f"Ø{t.SPRAY_BAR_WHEEL_DIA} ACETAL WHEEL\n({fmt_mm(t.SPRAY_BAR_WHEEL_W)} WIDE) — 2 PER CARRIAGE", color=GRAY)
    v.lead(sad[1] + 5, GY - 92, R, y + 228, "AXLE SADDLE ×2 PER WHEEL\n(⅛in × ½in 304, FORMED)")
    v.lead(wing - 4, GY - 62, R, y + 206, f"CARRIAGE WING ×2\n({WING}, WHEEL SLOT)")
    v.lead(end + 51, GY - 35, R, y + 184, "M5 BOLT HEADS — CHEEK → WING\n(NOTHING UNDER THE BEAM)")
    v.lead(end + 206, GY - 8, x + 204, y + 174, BEAM)
    v.lead(end + 226, GY + D.PY + 8, x + 188, y + 80, "3/4\" LDPE POLY\n(SIDE MANIFOLD)")
    v.lead(sad[1] + 2, GY + 100 - 15, R, y + 62, "M6×20 HEADS (BOLTED UP;\nNYLOC ON THE WING TOP) — 2 PER SADDLE", color=GRAY)
    v.lead(end + 3, GY + 97, x - 14, y + 62, f"Ø{t.SPRAY_CARRIAGE_COTTER_D}\nCOTTER PIN", ha="right", color=GRAY)
    v.lead(wing + 0.5, GY + 101, R, y + 36, f"{fmt_dia(t.SPRAY_CARRIAGE_AXLE_D)} × {fmt_mm(t.SPRAY_CARRIAGE_AXLE_L)} SS AXLE PIN, HEAD INBOARD\n+ Ø{t.SPRAY_CARRIAGE_COTTER_D} COTTER PIN (SHEET 13)", color=GRAY)
    k, x, y = 2, 392, 208
    w = s.view(x, y, 156, 92, k, TUBE0 - 8, FL - 3, "SECTION ON THE AXLE (2:1, looking toward the far wall)", look="far")
    w.cut(GY - 100, ["cl-", "beam"], beyond=30, fasteners=False)
    w.line([TUBE0 - 8, TUBE0 + 70], [FL, FL], lw=1.4)
    zw = FL + t.SPRAY_BAR_AXLE_RISE
    w.cl(TUBE0 - 6, zw, TUBE0 + 69, zw)
    w.dh(sad[0] - 6.35, sad[1] + 6.35, y - 6, f"{fmt_mm(2 * t.SPRAY_CARRIAGE_SADDLE_DX + t.SPRAY_CARRIAGE_STRAP_W)} OVER SADDLES", ref=FL + 7, above=False)
    w.lead(xc + 6, FL + 28, x + 84, y + 82, "WHEEL")
    w.lead(sad[0] + 5, FL + 8, x + 46, y + 1, "SADDLE")
    w.lead(wing - 3, FL + 24, x + 124, y + 74, "WING")
    w.lead(end + 4, zw - 1.2, x + 6, y + 14, "COTTER")
    w.lead(wing + 0.6, zw - 6.8, x + 126, y + 16, "PIN HEAD\n(SHEET 13)")
    s.notes(["DETAIL D — AXLE RETENTION:", "1. The Ø10 axle bears on the wing underside; each saddle cradles it with 1mm clearance and keeps the wheel centered in its slot.",
             "2. Saddle bolts M6×20 304 up through Ø6.6 holes, head under the saddle foot, nyloc on the wing top (Sheet 5), 4 N·m.",
             f"3. End jet {fmt_mm(t.SPRAY_NOZZLE_END_INSET)} in from the manifold's fold-back apex, then every {fmt_mm(t.SPRAY_BAR_NOZZLE_PITCH)} (Sheet 9)."])
    return s


SHEETS = {f"spray-bar-sheet{n}.png": f for n, f in ((1, sheet1), (2, sheet2), (3, sheet3), (7, sheet7), (4, sheet4), (5, sheet5), (6, sheet6))}
