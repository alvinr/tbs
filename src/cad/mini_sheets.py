# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""mini_sheets.py — the TBS-002 classroom camera's sheet, from mini_def.py."""
import math

import mini_def as D
import mini_tbs_constants as m
import sheet as S
from tbs_constants import C_CL, C_DIM
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

GENERATOR = "generate_mini_tbs_diagram.py"
RED, MOVE, FLAP, HINGE, CONE = "#CC2020", "#B85C00", "#3E7D3E", "#6B4A2A", "#2F6FB5"


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 1, "TBS-002 MINI-TBS PROOF OF CONCEPT", "TBS-002 · Mini-TBS"


def ghost(key, **state):
    """The parts called `key` in another position, for dashed outlines."""
    out = [p for p in D.build(**state)[0] if p.key.startswith(key)]
    for p in out:
        p.key = "g-" + p.key
    return out


def dot(v, x, z):
    v.circle(x, z, 5, fc=RED, ec=RED, fill=True, zorder=12)
    v.line([x - 13, x + 13], [z, z], color=RED, lw=0.7, zorder=13)
    v.line([x, x], [z - 13, z + 13], color=RED, lw=0.7, zorder=13)


def side(s, x, y, k):
    v = s.view(x, y, 1170 * k, 652 * k, k, -112, -12, look="far")
    near = [p.key for p in s.parts if p.key.startswith("g-")]
    v.cut(D.CY, skip=near, beyond=True, hatch=False)
    v.hidden("g-top", color=FLAP)
    v.hidden("g-panel", color=MOVE)
    v.hidden("g-shutter")
    z0, z1, film = D.PZ - m.PAPER_H / 2, D.PZ + m.PAPER_H / 2, D.D - D.T - D.PAPER_T
    v.poly([(0, D.PZ), (film, z1), (film, z0)], fc="#CCE4FF", ec="none", alpha=0.45, zorder=6)
    for z in (z0, z1):
        v.line([0, film], [D.PZ, z], color=CONE, ls=(0, (6, 4)), zorder=8)
    v.cl(-40, D.PZ, film, D.PZ)
    dot(v, 0, D.PZ)
    v.text(200, D.PZ + 13, "Light cone", color=CONE, fs=7.5)
    for q, name in ((200, "CAMERA BOX"), (700, "PREP BOX")):
        v.text(q, D.H - 34, name, color=C_DIM, bold=True, fs=8)
    r = m.PANEL_H * 0.28
    arc = [math.radians(q) for q in range(4, 91, 4)]
    hx, hz = D.D, m.HINGE_Y_ABS
    v.line([hx + r * math.cos(q) for q in arc], [hz + r * math.sin(q) for q in arc], color=MOVE, lw=1.3, ls="--", zorder=14)
    v.ax.annotate("", xy=(hx + r, hz + 5), xytext=(hx + r - 1, hz + 14), arrowprops=dict(arrowstyle="->", color=MOVE, lw=1.3), zorder=15)
    v.text(hx + r + 8, hz + 38, "Panel folds down", color=MOVE, ha="left", fs=6.4)
    X = lambda q: x + (q + 112) * k
    v.lead(0, D.PZ, x - 6, y + 74, f"Pinhole  Ø{m.PH_D}mm\nf/{m.F_NO}", ha="right", color=RED)
    v.lead(-60, 263, x - 6, y + 94, "Shutter flap, lifted\n(dashed: closed)", ha="right")
    v.lead(D.PLATE_T + 1, D.PZ - 44, x - 6, y + 28, "Aluminum plate, taped\nover the 2×2in hole", ha="right")
    v.lead(film, D.PZ + 60, X(330), y + 86, "10×14\" paper\n(centered on panel)", ha="center", color=C_CL)
    v.lead(L_FOLD - 20, hz + 5, X(790), y + 50, "Panel folded down\n(horizontal —\npin + coat paper here)", ha="center", color=MOVE)
    v.lead(D.D + D.T + 1, hz - 10, X(560), y + 9, "Hinge — reinforced\nbottom edge of window", color=HINGE)
    v.lead(780, 1, X(800), y + 14, "Duct-tape drip liner\n(optional)", ha="center", color=HINGE)
    v.lead(1010, D.H / 2 + 47, X(1105), y + 90, f"Arm sleeves (×2) {fmt_dia(m.SLEEVE_D)}mm\n(on prep box end face)", color=D.FABRIC)
    v.lead(D.L, D.H + 150, X(945), y + 146, "Prep-box top flaps — the extraction opening\n(built flaps-up; open in daylight to remove\nthe print; masking-taped shut during coating + exposure)", color=FLAP)
    v.lead(D.D - 12, -5, X(300), y - 6, "Grey tape joins\nthe two boxes", ha="right", color=C_DIM)
    v.dh(0, D.D, y - 13, f"Camera box  {fmt_mm(m.BOX_D)}  (18\"  =  focal length)", ref=-4)
    v.dh(D.D, D.L, y - 13, f"Prep box  {fmt_mm(m.PREP_D)}  (18\")", ref=-4)
    v.dh(0, D.L, y - 21, f"Total length  {fmt_mm(m.TOTAL_D)}  (36\")", ref=-4)
    v.dv(X(1078), 0, D.H, f"{fmt_mm(m.BOX_H)} (16\")", ref=D.L, right=True)
    v.dv(X(505), z0, z1, f"Paper  {fmt_mm(m.PAPER_H)} (10\")", ref=film, color=C_CL, right=True)
    s.title(x + 585 * k, y + 652 * k + 7, "SIDE CROSS-SECTION (1:4)")
    s.text(x + 585 * k, y + 652 * k + 5, "Two-box design (built flaps-up, joined with grey tape) — film plane hinged at its bottom edge — arm sleeves on the end wall; print extracted through the prep-box top flaps",
           ha="center", color=C_DIM, fs=6.2)


L_FOLD = D.D + m.PANEL_H


def plan(s, x, y, k):
    v = s.view(x, y, 1170 * k, 480 * k, k, -112, -11.5, look="top")
    v.cut(D.PZ, skip=[p.key for p in s.parts if p.key.startswith(("g-", "liner"))], beyond=True, hatch=False)
    v.hidden("liner")
    v.hidden("g-panel", color=MOVE)
    X = lambda q: x + (q + 112) * k
    film = D.D - D.T - D.PAPER_T
    v.poly([(0, D.CY), (film, D.CY + m.PAPER_W / 2), (film, D.CY - m.PAPER_W / 2)], fc="#CCE4FF", ec="none", alpha=0.45, zorder=6)
    v.cl(-30, D.CY, film, D.CY)
    dot(v, 0, D.CY)
    v.text(200, D.CY + 50, "CAMERA", color=C_DIM, bold=True, fs=8)
    v.text(880, D.CY, "PREP", color=C_DIM, bold=True, fs=8)
    v.text(-35, D.CY + 55, "PINHOLE\nFACE", color=RED, bold=True, fs=6.4)
    v.text(990, D.CY, "ARM-SLEEVE\nWALL", color=C_DIM, bold=True, fs=6.4)
    v.lead(D.D - 2, D.CY + 190, X(300), y + 104, "Panel (upright)\nfilm plane", ha="center", color=MOVE)
    v.lead(L_FOLD - 25, D.CY - 175, X(640), y + 40, "Panel folded\n(mount position)", ha="center", color=MOVE)
    v.dv(X(-90), 0, D.W, fmt_mm(m.BOX_W), ref=0)
    v.dh(0, D.D, y - 5, f"Camera  {fmt_mm(m.BOX_D)}", ref=-4)
    v.dh(D.D, D.L, y - 5, f"Prep  {fmt_mm(m.PREP_D)}", ref=-4)
    v.dh(0, D.L, y - 12, f"Total  {fmt_mm(m.TOTAL_D)}  (36\")", ref=-4)
    s.title(x + 585 * k, y + 480 * k + 6, "PLAN VIEW — LOOKING DOWN (1:4), cut at the pinhole")
    s.text(x + 585 * k, y + 480 * k + 4.5, "Two-box arrangement (built flaps-up) — panel hinged at its bottom edge; arm sleeves on the end wall; extraction via the prep-box top flaps", ha="center", color=C_DIM, fs=6.2)


def end(s, x, y, k):
    v = s.view(x, y, 480 * k, 430 * k, k, -11.5, -12, look="left")
    v.see(skip=["g-", "join", "seam"])
    a, b = D.ARMS
    r = m.SLEEVE_D / 2
    v.dh(a, b, y + 88, f"Armhole spacing  {fmt_mm(m.SLEEVE_SPACING)}", ref=D.H / 2)
    v.dh(a - r, a + r, y + 26, f"{fmt_dia(m.SLEEVE_D)}mm (4\")", ref=D.H / 2, above=False)
    v.dh(0, D.W, y - 5, f"End face width  {fmt_mm(m.BOX_W)}  (18\")", ref=-4)
    v.dv(x + 128, 0, D.H, f"End face height\n{fmt_mm(m.BOX_H)}  (16\")", ref=D.W, right=True)
    v.lead(a, D.H / 2 + 20, x + 4, y + 80, f"Armhole {fmt_dia(m.SLEEVE_D)}mm\n(fabric sleeve\n+ elastic at wrist)", bbox=dict(fc="white", ec="none", pad=1))
    v.lead(b + r + 12, D.H / 2 + 5, x + 76, y + 80, "Gaffer tape seal", bbox=dict(fc="white", ec="none", pad=1))
    s.title(x + 240 * k, y + 430 * k + 7, "END FACE — OPERATOR SIDE (1:4)")
    s.text(x + 240 * k, y + 430 * k + 5, "Solid end wall with armholes — sleeves project toward the operator", ha="center", color=C_DIM, fs=6.2)


def detail(s, x, y, k):
    cy, cz, w0 = D.ARMS[0], D.H / 2, D.L - D.T
    v = s.view(x, y, 212 * k, 226 * k, k, w0 - 62, cz - 113, look="far")
    v.cut(cy, ["prep-end", "sleeve-1", "arm-tape-in-1", "arm-tape-out-1", "band-1"], hatch=False)
    r, X, Y = m.SLEEVE_D / 2, lambda q: x + (q + 62) * k, lambda q: y + (q + 113) * k
    v.cl(w0 - 55, cz, w0 + 145, cz)
    v.text(w0 - 34, cz + 14, "INSIDE\nBOX", color=C_DIM, bold=True)
    v.text(w0 + 70, cz + 14, "OUTSIDE\n(OPERATOR)", color=C_DIM, bold=True)
    v.dv(X(-53), cz - r, cz + r, f"{fmt_dia(m.SLEEVE_D)}mm\n(4\")", ref=w0)
    v.dv(X(-20), cz + r, cz + r + D.FOLD, f"Fold-back\n{fmt_mm(D.FOLD)}", ref=w0 - 2)
    v.dh(w0, w0 + D.T, Y(116), f"{fmt_mm(m.WALL_T)} wall", ref=cz + 112)
    v.dh(w0 + D.T, w0 + D.T + D.BAND_X, Y(-104), "Sleeve ~450mm (18\")\n(shown truncated)", ref=(cz - 80, cz - 45), above=False)
    v.lead(w0 + 3, cz + 100, X(24), Y(104), "Cardboard wall\n(end face)")
    v.lead(w0 + 5.2, cz + r + 18, X(24), Y(84), "Duct tape ring outside:\n25mm on the wall and the sleeve", color=HINGE)
    v.lead(w0 - 3, cz - r - 40, X(-24), Y(-100), "Duct tape\nseal (inside)", ha="right", color=HINGE)
    v.lead(w0 - 1, cz - r - 22, X(-24), Y(-74), "Fabric fold-back", ha="right", color=D.FABRIC)
    v.lead(w0 + 62, cz + r - 1, X(72), Y(66), "Black fabric sleeve\n(cotton knit)", color=D.FABRIC)
    v.lead(w0 + D.T + D.BAND_X, cz - r + 5, X(78), Y(-72), "Rubber band\n(cinch at wrist)", color=RED)
    s.title(x + 106 * k, y + 226 * k + 12, "ARMHOLE DETAIL (1:2)")
    s.text(x + 106 * k, y + 226 * k + 10.5, "Cross-section through sleeve attachment", ha="center", color=C_DIM, fs=6.2)


def sheet1():
    parts = D.build()[0] + ghost("top", top=1) + ghost("panel", panel=1) + ghost("shutter", shutter=0)
    s = Sheet(1, "Two-box camera (built flaps-up) — film-plane panel hinged at its bottom edge; arm sleeves on the end wall; extraction via the prep-box top flaps",
              "VIEWS 1:4 · DETAIL 1:2", parts, [])
    side(s, 54, 246, 0.25)
    end(s, 402, 262, 0.25)
    plan(s, 54, 84, 0.25)
    detail(s, 420, 88, 0.5)
    s.notes(["SPECIFICATION", f"Focal length:  {fmt_mm(m.FOCAL)} (18\")", f"Pinhole:  Ø{m.PH_D}mm (1/32in drill)", f"f-number:  f/{m.F_NO}",
             f"Print (paper):  10 × 14\" ({fmt_num(m.PAPER_H)} × {fmt_mm(m.PAPER_W)})", "Exposure:  ~10 min (full sun)", "Substrate:  Watercolor paper 300 gsm",
             "Process:  Ware New Cyanotype", "Wash tray:  Paterson 12×16\" (×1)"],
            ["WORKFLOW", "1.  Prepare Part A / B stock solutions (daylight OK).", "2.  Pin dry paper to panel; load chemicals (top flaps open).",
             "3.  Seal box; mix + coat via arm sleeves (dark).", "4.  Tack-dry, then fold panel up (dark, sealed).", "5.  Expose (sunlight through pinhole).",
             "6.  Open prep-box top flaps (daylight) — remove print.", "7.  Wash 3× in fresh cold water, 5 min each (daylight)."])
    return s


SHEETS = {"mini-tbs-sheet1.png": sheet1}
