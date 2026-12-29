# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_sheets_b.py — spray bar sheets 8–14: the tray's seam and pan, the station layout and the made parts."""
import math

import kernel as K
import part as P
import sheet as S
import spray_def as D
import spray_tray_def as T
import tbs_constants as t
from spray_sheets_a import BEAM, GRAY, HOSE, WARN, WATER, Sheet, arrow, block, broken, ground
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

GY, CX, OD = D.GY, D.CX, D.OD
IN = "⅛in"
TOL = "General linear ±0.5mm · hole position ±0.3mm · holes +0.2/0"
YN, YG, YB, YF, WX = T.YN, T.YG, T.YB, T.YF, T.WX


class Fab(Sheet):
    def __init__(self, n, title, *a, **k):
        self.TITLE, self.MONO = title, n > 9
        super().__init__(n, *a, **k)


def tall(parts, js=(), z=1):
    """Parts, and any fasteners as plain solids, with every height multiplied."""
    return [P.Part(p.key, p.name, K.stretch(p.solid, z=z), p.mat, p.reg, p.color) for p in parts] + [
        P.Part(f"pin-{i}", j.name, K.stretch(j.solid, z=z), None, "", "#8E939B") for i, j in enumerate(js)]


def sheet8():
    pan, js = T.build()
    s = Fab(8, "PROCESSING TRAY", "SEAM SHINGLE-LAP JOINT (×2 SEAMS)", "SECTION ACROSS 4:1 · ALONG 1.5:1 — TRUE THICKNESS", [*pan, ground(0, 5000)], js)
    (s0, s1), bx, gy = T.SEAMS[0], T.SEAM_X[0], T.YDS[0]
    gz = T.gutter(bx, gy)
    x, y, k = 66, 208, 4
    v = s.view(x, y, 420, 128, k, bx - 58, -8, None, look="far")
    s.title(x + 210, y + 152, "TRAY SEAM LAP JOINT (×2 SEAMS) — SECTION ACROSS SEAM 1 IN THE GUTTER\n(4:1, true thickness: the gutter plane at Yd 50mm, through the gutter bolt, looking from the near rim · SEAM 2 mirrors it)")
    v.cut(gy, ["panel-l", "panel-m", "bed-1", "shim-gutter-2", "shim-gutter-3", "ground"])
    top = lambda q: T.gutter(q, gy, True) + T.TS + T.BED
    v.dh(s0, s1, y + 110, f"{fmt_mm(t.PROC_TRAY_SEAM_LAP)} LAP", ref=(gz + 3, gz + 5))
    v.dh(bx, s1, y + 100, f"{fmt_mm(t.PROC_TRAY_SEAM_BOLT_EDGE)}", ref=(gz + 10, gz + 5))
    mz = T.gutter(bx + 40, gy)
    v.dv(x + 425, mz - T.TS, mz, fmt_mm(T.TS), ref=bx + 46, right=True)
    v.dv(x - 20, 0, gz, f"Z{gz:.1f}", ref=bx - 55)
    arrow(v, bx - 48, 25.4, bx + 40, 24.4, color=WATER, lw=1.8)
    run = T.gutter_run(0, 38, 60)
    v.poly(run + T.water_top(run)[::-1], fc="#A9C6EA", ec="none", zorder=3)
    v.dv(x - 6, T.gutter(bx - 58, gy, True), T.gutter(bx - 58, gy, False), f"{fmt_mm(t.PROC_TRAY_LAP_DROP)} STEP", ref=bx - 55)
    v.text(bx - 4, 27, "GUTTER WATER → toward the center pickup (1:400), over the lap and down off its edge: a weir, nothing stays behind it", color=WATER)
    v.lead(bx - 48, gz + 1.4, x + 20, y + 106, "END PANEL (outer)\nlaps OVER — shingle")
    v.lead(bx + 40, mz - T.TS + 0.2, x + 350, y + 46, "MIDDLE PANEL\n(laid first)")
    v.lead(s1 + 1.4, gz + 1.2, x + 350, y + 108, "SILICONE BED (lap)\n+ top bead (step)", color="#A04A38")
    v.lead(bx - 5, top(bx) + 2, x + 140, y + 116, "M6×16 316 SS, head UP + 316\nwasher + nyloc under — 12 per seam", ha="right")
    v.text(bx - 42, 4, "GUTTER SHIM", bg=True)
    v.text(bx + 38, -4, "CONTAINER FLOOR Z0", bg=True)

    x, y, k = 66, 62, 1.5
    w = s.view(x, y, 235 * k, 72 * k, k, YN - 6, -4, "SECTION ALONG SEAM 1, ON THE BOLT ROW (1.5:1) — near rim, gutter offset, first two bolts", look="left")
    w.cut(bx, ["panel-l", "panel-m", "bed-1", "shim-gutter-2", "shim-gutter-3", "ground"])
    a, b = T.YDS[0], T.YDS[1]
    w.dh(YN, a, y + 86, f"{fmt_mm(a - YN)}", ref=(60, 20))
    w.dh(YN, b, y + 96, f"{fmt_mm(b - YN)}", ref=(60, 30))
    w.dh(YN, YG, y - 11, f"{fmt_mm(t.PROC_TRAY_GUTTER_W)} GUTTER, MIDDLE PANEL", ref=8, above=False)
    w.dh(YN, T.YE, y - 4, f"{fmt_mm(t.PROC_TRAY_GUTTER_W_END)} END PANEL", ref=8, above=False)
    w.lead(YN + 1, 50, x + 14, y + 74, "MIDDLE PANEL'S RIM runs through;\nthe end panel's is notched at the lap", ha="left")
    w.lead(YG - 1, 14, x + 214, y + 62, f"{fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} OFFSET, both panels; the END panel's step\nis one sheet + the bed nearer the rim, so they nest")
    w.lead(YN + 200, T.floor(bx, YN + 200) - T.DIP, x + 290, y + 74, "1:200 floor →")
    w.lead(YN + 224, T.floor(bx, YN + 224) - 1.2, x + 290, y + 16, "no shim on the seam line:\nthe slope shims stand clear of it", color=GRAY)
    (a0, a1), (b0, b1) = T.SEAMS
    s.notes(["TRAY SEAM NOTES:",
             f"1. The pan is 3 × 16 ga (0.060in) 316 or 304 SS panels, each from one 60 × 120in sheet, joined in the field at 2 laps of {fmt_mm(t.PROC_TRAY_SEAM_LAP)}: SEAM 1 at container X{fmt_num(a0)}–{fmt_num(a1)}, SEAM 2 at X{fmt_num(b0)}–{fmt_num(b1)}.",
             f"2. Shingle lay-up: the MIDDLE panel goes down first and each END panel laps OVER it — in the gutter the water runs toward the center pickup and drops {fmt_mm(T.TS + T.BED)} off each lap's edge. The end panels, floor and gutter, lie {fmt_mm(t.PROC_TRAY_LAP_DROP)} higher than the middle one, on thicker shims, so the metal never rises on the water's way (Tray Slope Sheet 4). Step between the two gutter shims 3.0 ±0.3mm; bed 1.0 ±0.3mm, set with 1mm spacers. SEAM 2 mirrors SEAM 1 (right end panel over, water running right → left).",
             "3. On the main floor the 1:200 fall runs ALONG the seams (Yd, toward the near rim), so the lap edge is not a dam."],
            ["SEAL + BOLTS:", "4. Silicone bed through the full lap + a top bead along the lap edge = the seam seal; the bead is tooled flush, sloping down from the edge and never above it; the over-panel's rim notch at each seam end is silicone-filled.",
             f"5. 12× M6×16 316 SS per seam (24 total), head UP, 316 washer + nyloc underneath; Ø6.6 holes in a row {fmt_mm(t.PROC_TRAY_SEAM_BOLT_EDGE)} in from the over-panel's cut edge at Yd 50 (gutter floor), 140, 335 … 2090mm from the near rim (195mm pitch). Grip ≈ {fmt_mm(T.GRIP)} (2 × 1.5mm sheet + bed).",
             f"6. Gutter step: {fmt_mm(t.PROC_TRAY_GUTTER_W_END)} from the near edge on the END panels, {fmt_mm(t.PROC_TRAY_GUTTER_W)} on the MIDDLE one, so the two nest with silicone between. No joggle: the end panel is folded flat and its sheet bends down {fmt_mm(T.DIP)} onto the lap over its last {fmt_mm(t.PROC_TRAY_LAP_CLIMB)}, where the gutter shim is planed down as much."])
    return s


def sheet9():
    parts, js = D.build()
    s = Fab(9, "SPRAY BEAM + MANIFOLD LAYOUT", "FULL-LENGTH STATION LAYOUT (X ALONG BEAM)", "PLAN 1:5 (BROKEN AT CL) · END 1:2 · SECTION 1:1", parts, js)
    keep = ["beam", "manifold", "jet", "tie", "clamp", "cl-", "feed-tee", "joint-body"]
    a0, k = t.SPRAY_BEAM_TUBE_X_L, 0.2
    x, y = 54, 292
    v = s.view(x, y, 452, 56, k, a0 - 10, GY - 140, None, look="top", shop="stations")
    v.see(keep)
    X = lambda q: a0 + q
    broken(v, a0 + 2245, GY - 60, GY + 60)
    v.cl(CX, GY - 150, CX, GY + 190)
    v.text(CX, v.Z(y + 70), "CL  SYMMETRIC — RIGHT HALF MIRRORS", bold=True)
    e = GY + 125
    v.dh(a0, CX, y + 96, f"{fmt_mm(t.SPRAY_BEAM_TUBE_L)}  (FULL BEAM CUT LENGTH — BROKEN AT CL)", ref=(e, GY))
    v.dh(a0, CX, y + 84, f"{fmt_mm(t.SPRAY_BEAM_TUBE_L / 2)}  (BALL-JOINT @ CL)", ref=(e, GY))
    ties = t.spray_manifold_tie_xs()
    v.dh(ties[2], ties[3], y + 2, f"{fmt_mm(t.SPRAY_MANIFOLD_TIE_PITCH)}  (TIE PITCH — TYP, {t.SPRAY_MANIFOLD_TIES - 4} TIES, MID-GAP BETWEEN NOZZLES; + 2 BY THE TEE + 2 END TIES)", ref=GY - 20, above=False)
    v.dh(D.JETS[8], D.JETS[9], y + 50, f"{fmt_mm(t.SPRAY_BAR_NOZZLE_PITCH)}  (NOZZLE PITCH — TYP, {t.SPRAY_BAR_N_NOZZLES} NOZZLES)", ref=GY + 50)
    v.dh(ties[7], CX, y + 2, f"{fmt_mm(t.SPRAY_MANIFOLD_TIE_X0)}  (TIE OFF CL)", ref=GY - 20, above=False)
    v.lead(CX - 14, GY - 12, x + 396, y - 14, "BALL-JOINT MOUNT @ CL (beam center)\nigus GFSM-10 38mm flange ·\n4× #10 SS self-drill, 26mm square", ha="right")
    v.lead(CX - 4, GY + 72, x + 400, y + 68, "SINGLE CENTER FEED — barbed tee, branch up,\n1/2in hose onto its barb (Sheet 7)", ha="right", color=HOSE)

    x, y, k = 90, 62, 0.5
    w = s.view(x, y, 176, 136, k, a0 - 12, GY - 136, None, look="top", shop="left end")
    s.title(x + 88, y + 178, "THE LEFT END, ENLARGED (1:2)")
    w.see(keep)
    broken(w, a0 + 338, GY - 24, GY + 46)
    for i, (q, name) in enumerate(((t.SPRAY_MANIFOLD_END_IN_TUBE, "(MANIFOLD END — FOLD APEX)"), (ties[0] - a0, "(END TIE)"), (D.JETS[0] - a0, "(1ST NOZZLE)"), (ties[1] - a0, "(1ST PITCH TIE)"))):
        w.dh(a0, a0 + q, y + 142 + i * 10, f"{fmt_mm(q)}  {name}", ref=(e, GY + 50 if i in (0, 2) else GY - 20))
    w.dh(D.JETS[0], D.JETS[1], y + 116, f"{fmt_mm(t.SPRAY_BAR_NOZZLE_PITCH)}", ref=GY + 54)
    w.dh(a0, a0 + t.SPRAY_CARRIAGE_WING_W, y - 3, "2½in CHEEK + WING,\nFLUSH WITH THE TUBE END", ref=GY - 125, above=False)
    b = D.stations(t.SPRAY_BEAM_X_L, 1)[2]
    w.lead(b[1] + 3, GY - 23, x + 72, y + 44, f"WHEEL-CARRIAGE STATION — 304 cheeks (Sheet 12)\n2× Ø5.5 THRU BOTH WALLS, {fmt_mm(b[0] - a0)} + {fmt_mm(b[1] - a0)} from the tube end,\n{fmt_mm(D.ZT - D.FLOOR - t.SPRAY_CHEEK_BOLT_RISE)} under the beam top · carriage wings — Sheet 10")
    w.lead(a0, GY - 8, x - 6, y + 66, "DATUM A\nBEAM END (X0)", ha="right")

    x, y = 362, 188
    c = s.view(x, y, 76, 46, 1, GY - 25, D.ZB - 4, "SECTION A-A (1:1)", look="left")
    c.cut(D.JETS[3] + 30, ["beam", "manifold", "water"], fasteners=False)
    c.dh(GY - 19.05, GY + 19.05, y - 3, fmt_stock(D.B), ref=D.ZB, above=False)
    c.dv(x - 4, D.ZB, D.ZT, fmt_stock(D.B), ref=GY - 19)
    c.lead(GY + D.PY + 8, D.PZ + 7, x + 84, y + 40, f"{fmt_dia(OD)} LDPE\nMANIFOLD")
    c.lead(GY + 18.3, D.ZB + 8, x + 84, y + 12, "t=0.062in (1.6mm)")

    # the camber: a straight-line diagram, its rise drawn at thirty times
    x, y, k, f = 306, 86, 1 / 20, 30
    g = s.view(x, y, 230, 24, k, -140, -80, None, look="far")
    s.title(x + 115, y + 34, "PRE-CAMBER — COLD-SET ARCH (stress-free, = wet sag)\nBOTTOM FACE vs STRING LINE (X 1:20 · rise ×30)")
    L, c0 = t.SPRAY_BEAM_TUBE_L, t.SPRAY_BEAM_CAMBER
    rise = lambda q: f * c0 * (1 - (2 * q / L - 1) ** 2)
    qs = [L * i / 60 for i in range(61)]
    g.line(qs, [rise(q) for q in qs], clip=False, lw=2)
    g.line([0, L], [0, 0], clip=False, ls=(0, (4, 3)), lw=0.8)
    for q in (0, L):
        g.poly([(q, 0), (q - 60, -90), (q + 60, -90)], fc="#DDDDDD").set_clip_on(False)
    for q in (L / 4, L / 2, 3 * L / 4):
        g.dv(g.s.d[0] + x + (q + 140) * k, 0, rise(q), fmt_mm(rise(q) / f), right=True)
    g.dh(0, L, y - 6, f"{fmt_mm(L)} — ENDS ON BLOCKS", ref=0, above=False)
    s.text(x + 115, y - 14, f"rise = camber × (1 − (2x/L − 1)²) · cold-set in the jig, top face UP\nBENCH ACCEPTANCE: beam on its 2 carriage stations, dry, manifold fitted — mid-span rise to a\nstring line {t.SPRAY_BEAM_BENCH_RISE}mm ±{t.SPRAY_BEAM_CAMBER_TOL}mm (sag: dry {t.SPRAY_BEAM_SAG_DRY}mm, wet {t.SPRAY_BEAM_SAG_WET}mm over {t.SPRAY_BEAM_SPAN}mm)", ha="center", fs=6.4)
    s.notes(["DATUMS & TOLERANCES:", "1. A = left beam end (X0)   ·   datum axis = beam centerline", "2. general linear .......... ±1.0mm", "3. nozzle-station pitch .... ±0.5mm (non-cumulative)", "4. cut length (overall) .... ±1.5mm",
             "5. beam: 304 SS 1½×1½×0.062in sq. tube — both ends OPEN, flush with the carriages"],
            ["MANIFOLD + CAMBER:", f"6. manifold: 3/4\" LDPE (Ø{t.SPRAY_BAR_POLY_OD}/Ø{t.SPRAY_BAR_POLY_ID}), cut {fmt_mm(t.SPRAY_MANIFOLD_CUT_L)} — fold-back ends, figure-8 clamps", f"7. manifold held to the beam by {t.SPRAY_MANIFOLD_TIES} nylon ties (11in; {t.SPRAY_MANIFOLD_TIES - 4} at pitch, 1 each side of the tee, 1 at each end), head on the outboard face",
             f"8. NO beam-wall drilling — the jets screw into the EXTERNAL manifold (10-32); jet holes: start at {fmt_dia(t.SPRAY_JET_HOLE_D)}, the bench test settles the size",
             f"9. pre-camber: cold-set {t.SPRAY_BEAM_CAMBER}mm UP at mid-span · BENCH ACCEPT {t.SPRAY_BEAM_BENCH_RISE}mm ±{t.SPRAY_BEAM_CAMBER_TOL}mm rise — PRE-CAMBER detail"])
    return s


def sheet10():
    parts, js = D.build()
    s = Fab(10, "WHEEL-CARRIAGE WING", "FABRICATION — 0.190in 6061-T6 (4 REQ)", "SCALE 2:1 — ALL DIMS IN mm", parts, js)
    key = "cl-wing-n"
    xc, sad, bolts, x0 = D.stations(t.SPRAY_BEAM_X_L, 1)
    A, W, L, k = GY - t.SPRAY_CARRIAGE_WING_Y0, t.SPRAY_CARRIAGE_WING_W, t.SPRAY_CARRIAGE_WING_L, 2
    x, y = 128, 100
    v = s.view(x, y, (W + 8) * k, (L + 8) * k, k, x0 - 4, A - L - 4, None, look="top")
    s.title(x + 72, y + 262, "PLAN, looking down (2:1) — the −Yd wing at the LEFT beam end\n(X → right, Yd outward ↓)")
    v.see([key], fasteners=False)
    yw = GY - t.SPRAY_BAR_WHEEL_SP / 2
    sl, sw, dy = t.SPRAY_CARRIAGE_SLOT_L, t.SPRAY_CARRIAGE_SLOT_W, t.SPRAY_CARRIAGE_SADDLE_DY
    r, w = t.SPRAY_BAR_WHEEL_DIA / 2, t.SPRAY_BAR_WHEEL_W / 2
    v.line([xc - w, xc + w, xc + w, xc - w, xc - w], [yw - r, yw - r, yw + r, yw + r, yw - r], ls=(0, (4, 2.5)), color=GRAY, zorder=8)
    v.cl(xc, A + 6, xc, A - L - 6)
    v.cl(x0 - 5, yw, x0 + W + 5, yw)
    for q in bolts:
        v.cross(q, GY - t.SPRAY_CHEEK_WING_Y, 5)
        v.circle(q, GY - t.SPRAY_CHEEK_WING_Y, 5.25, ls=(0, (3, 2)), color=GRAY, lw=0.6)
    for a in sad:
        for m in (-1, 1):
            v.cross(a, yw + m * dy, 5.5)
    top, left, right = y + (L + 4) * k, x + 8, x + (W + 4) * k
    v.dh(x0, x0 + W, top + 34, fmt_stock(W), ref=A)
    v.dh(x0, bolts[0], top + 12, fmt_mm(bolts[0] - x0), ref=(A, A - 16))
    v.dh(x0, bolts[1], top + 23, fmt_mm(bolts[1] - x0), ref=(A, A - 16))
    v.dh(*sad, y - 5, f"{fmt_mm(sad[1] - sad[0])} ON CL", ref=yw - dy, above=False)
    v.dh(xc - sw / 2, xc + sw / 2, v.s.d[1] + y + (yw - A + L + 4) * k - 8, " ")
    v.text(xc, v.Z(v.s.d[1] + y + (yw - A + L + 4) * k - 14), fmt_mm(sw), bg=True)
    for i, (q, ref) in enumerate(((t.SPRAY_CHEEK_WING_Y - t.SPRAY_CARRIAGE_WING_Y0, bolts[0]), (A - yw - sl / 2, xc - sw / 2), (A - yw - dy, sad[0]), (A - yw + dy, sad[0]), (L, x0))):
        v.dv(left - 14 - i * 12, A - q, A, fmt_mm(q), ref=(ref, x0))
    v.dv(right + 18, yw - sl / 2, yw + sl / 2, fmt_mm(sl), ref=xc + sw / 2, right=True)
    R = right + 46
    v.lead(x0 + W - 6, A, R, top + 14, "DATUM A (beam side, top edge)")
    v.lead(x0, A - 22, left - 8, top + 14, "DATUM B\n(outboard, left edge)", ha="right")
    v.lead(bolts[1] + 2, A - 14, R, top - 14, "2× Ø5.5 THRU (M5 CLR), 90° CSK Ø10.4 FROM BELOW\nCHEEK BOLTS (match-drill with the cheek)")
    v.lead(sad[1] + 3, yw + dy, R, top - 72, "4× Ø6.6 THRU (M6 CLR) — AXLE-SADDLE BOLTS")
    v.lead(xc + sw / 2, yw + 13, R, top - 124, "WHEEL SLOT\nØ32 × 20mm wheel\n+ 2mm all round")
    v.lead(xc, A - 40, R, top - 44, "WING CL = WHEEL CL (centered)")
    nw, nd = t.SPRAY_WING_NOTCH_W, t.SPRAY_WING_NOTCH_D
    v.dv(right + 6, yw - nw / 2, yw + nw / 2, fmt_mm(nw), ref=x0 + W, right=True)
    v.dv(right + 30, yw + nw / 2, A, fmt_mm(A - yw - nw / 2), ref=x0 + W, right=True)
    v.lead(x0 + W - nd, yw - nw / 2 + 1, right + 24, top - 206, f"AXLE-HEAD NOTCH, {fmt_mm(nd)} DEEP,\non the wheel CL (inboard edge only)")
    z0, th = D.PLATE_Z, D.PLATE_T
    for yy, at, name in ((206, xc, "SECTION ON THE SLOT CL (2:1, true thickness)  ·  6061-T6 SHEET"), (140, bolts[0], "SECTION ON A CHEEK-BOLT + SADDLE-BOLT LINE (2:1)")):
        xx = 312
        c = s.view(xx, yy, (L + 8) * k, 9 * k, k, A - L - 4, z0 - 2, None, look="left")
        s.title(xx + 114, yy + 24, name, fs=8)
        c.cut(at, [key], fasteners=False)
        if at == xc:
            c.dv(xx + 232, z0, z0 + th, f"0.190in\n({fmt_mm(th)})", ref=A, right=True)
        else:
            c.lead(GY - 38.9, z0 + 1.6, xx + 150, yy - 10, "Ø10.4 × 90° CSK, underside:\nflat head flush (Sheet 12)", ha="right")
            c.lead(yw + dy - 3.4, z0 + 0.5, xx + 60, yy - 10, "Ø6.6", ha="right")
        s.text(xx + 4, yy - 3, "OUTBOARD", fs=6, color=GRAY)
        s.text(xx + 208, yy - 3, "BEAM →", fs=6, color=GRAY)
    s.notes(["DATUMS & TOLERANCES:", "1. DATUM A = the beam-side (inner) edge, Yd0; DATUM B = the outboard edge, X0 (flush with the open beam end and the cheek angle, Sheet 12). The wing's inner edge sits on the beam face, flush with the cheek's beam-side face.",
             "2. General linear ±0.5mm · hole position ±0.3mm · holes +0.2/0 · slot +0.5/0 · deburr all edges, slot and holes.",
             "3. Material: 6061-T6 aluminum, 0.190in sheet (spray-al-plate). 4 REQUIRED, 2 of each hand: 2 as drawn (−Yd at the left beam end, +Yd at the right) and 2 MIRRORED (countersink on the other face)."])
    return s


def sheet11():
    pan, js = T.build()
    blanks, bj = T.flat()
    f, k = 15, 1 / 15
    gut = [j for j in js if abs(j.at[1] - T.YDS[0]) < 1]
    s = Fab(11, "PROCESSING-TRAY PAN", "FABRICATION — 16 ga 316/304 SS, 3-PANEL (2 BOLTED LAPS)", "PLAN = FLAT PATTERN 1:15 · SECTIONS 1:15, HEIGHTS FULL SIZE (×15) · DETAIL B 1:1", [*blanks], bj)
    s.MONO, s.HATCHED = False, True
    base, xl, xr = T.YN - T.RIM, T.XL, T.XR
    x, y = 72, 228
    v = s.view(x, y, 310, 156, k, xl - T.RIM - 45, base - 20, None, look="top", shop="plan")
    s.title(x + 155, y + 192, "PLAN — FLAT PATTERN, PANELS LAID UP (looking down · X across · Yd up · near rim at the bottom · 1:15)")
    v.see(["panel"], fasteners=False)
    for q in bj:
        v.cross(q.at[0], q.at[1], 26)
    top, bot = T.YF + T.RIM, base
    (s0, s1), (r0, r1) = T.SEAMS
    for a, b in (((xl, T.YN), (xr, T.YN)), ((xl, T.YF), (xr, T.YF)), ((xl, T.YN), (xl, T.YF)), ((xr, T.YN), (xr, T.YF)), ((xl, T.YE), (s1, T.YE)), ((s1, T.YG), (r0, T.YG)), ((r0, T.YE), (xr, T.YE))):
        v.line([a[0], b[0]], [a[1], b[1]], ls=(0, (7, 2, 1.5, 2)), lw=0.8, zorder=9)
    for a, b in T.SEAMS:
        v.poly([(a, T.YN), (b, T.YN), (b, T.YF), (a, T.YF)], fc="none", ec=S.C_DIM, hatch="////", lw=0, zorder=8)
        e = a if a < T.WX else b
        v.line([e, e], [bot, top], ls=(0, (4, 2.5)), lw=0.7, zorder=9)
    for c, d in (((xl, T.YN), (-1, -1)), ((xr, T.YN), (1, -1)), ((xl, T.YF), (-1, 1)), ((xr, T.YF), (1, 1))):
        v.line([c[0], c[0] + d[0] * T.RIM], [c[1], c[1] + d[1] * T.RIM], ls=":", lw=0.8, zorder=9)
    v.rect(T.W0, T.YN, T.W1 - T.W0, t.PROC_TRAY_SUMP_D, fc="#8FA3B0", lw=1, zorder=9)
    for q in T.WHEELS:
        v.rect(q - t.PROC_TRAY_BRIDGE_W / 2, T.YN + T.TS, t.PROC_TRAY_BRIDGE_W, t.PROC_TRAY_BRIDGE_L, fc="#A9B0B8", lw=0.9, zorder=10)
    arrow(v, xl + 420, T.YN + 50, xl + 1250, T.YN + 50, color=WATER)
    arrow(v, xr - 420, T.YN + 50, xr - 1250, T.YN + 50, color=WATER)
    v.dh(xl, xr, y + 182, f"{fmt_mm(xr - xl)} OVERALL (bend line to bend line) · 3 PANELS, 2 BOLTED LAPS · each blank from one 60 × 120in sheet", ref=T.YF)
    v.dh(xl - T.RIM, s1, y + 174, "END BLANK 1511 × 2300mm", ref=top)
    v.dh(r0, xr + T.RIM, y + 174, "END BLANK 1511 × 2300mm", ref=top)
    v.dh(s0, r1, y + 167, "MIDDLE PANEL 1511mm = BLANK 1511 × 2300mm", ref=top)
    v.dh(xl, s1, y + 160, "END PANEL 1461mm", ref=T.YF)
    v.dh(r0, xr, y + 160, "END PANEL 1461mm", ref=T.YF)
    v.dv(x - 14, bot, top, f"{fmt_mm(top - bot)} BLANK", ref=xl - T.RIM)
    v.dv(x - 5, T.YN, T.YF, f"{fmt_mm(T.YF - T.YN)} (bend lines)", ref=xl)
    R = x + 310
    v.dv(R + 3, T.YF, top, "50mm RIM", ref=xr + T.RIM, right=True)
    v.dv(R + 3, T.YN, T.YE, f"{fmt_mm(t.PROC_TRAY_GUTTER_W_END)} GUTTER\n(END PANEL)", ref=xr, right=True)
    v.dh(xl, s0, y - 6, f"SEAM 1 LAP {fmt_mm(s0 - xl)} (container X{fmt_num(s0)}–{fmt_num(s1)})", ref=bot, above=False)
    v.dh(xl, T.SEAM_X[0], y - 14, f"SEAM 1 BOLT ROW {fmt_mm(T.SEAM_X[0] - xl)}", ref=T.YDS[0], above=False)
    v.dh(xl, T.SEAM_X[1], y - 38, f"SEAM 2 BOLT ROW {fmt_mm(T.SEAM_X[1] - xl)}", ref=T.YDS[0], above=False)
    v.dh(xl, r0, y - 30, f"SEAM 2 LAP {fmt_mm(r0 - xl)} (container X{fmt_num(r0)}–{fmt_num(r1)})", ref=bot, above=False)
    v.dh(xl, T.WX, y - 22, f"WELL CL {fmt_mm(T.WX - xl)} (container X{T.WX})", ref=T.YN, above=False)
    v.dh(T.W0, T.W1, y + 19, fmt_mm(T.W1 - T.W0), ref=T.YG)
    Y = T.YDS
    sx = T.SEAM_X[1]
    px = x + 226
    v.dv(px, T.YN, Y[0], " ", ref=sx, right=True)
    v.text(v.X(px - 7), Y[0] - 20, "50mm", bg=True, fs=6)
    v.dv(px + 9, T.YN, Y[1], " ", ref=sx, right=True)
    v.text(v.X(px + 17), Y[1] + 20, "140mm", bg=True, fs=6)
    v.dv(px, Y[2], Y[3], "195mm PITCH\n(TYP ×10)", ref=sx, right=True)
    v.dv(px, Y[-1], T.YF, "110mm", ref=sx, right=True)
    lead = lambda *a, **q: v.lead(*a, **q)
    lead(s0 + 20, T.YF + 25, x + 96, y + 136, "RIM NOTCH 42 × 50mm at each seam end (×4): the end\npanel's rim stops at the lap, the middle panel's\nrim runs through · silicone-filled", ha="right")
    lead(s0 + 10, 1500, x + 96, y + 104, "SEAM 1 — 42mm SHINGLE LAP: LEFT END panel\nOVER the middle · silicone bed + top bead\n12× M6×16 316 SS, head UP, 316\nwasher + nyloc under — SHEET 8", ha="right")
    lead(xl + 1370, T.YN + 80, x + 96, y + 60, f"NEAR-RIM GUTTER — {fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} OFFSET, press brake:\n{fmt_mm(t.PROC_TRAY_GUTTER_W_END)} on the END panels, {fmt_mm(t.PROC_TRAY_GUTTER_W)} on the MIDDLE · falls 1:400\nto the well on a tapered HDPE shim — SECTION C-C", ha="right")
    lead(T.WHEELS[0], T.YN + 60, x + 70, y + 36, f"GUTTER WHEEL BRIDGE ×2 (LOOSE), 60 × 123.5mm\ntop, one per wheel track · LEFT CL {T.WHEELS[0] - xl + 0.01:.1f}mm\nfrom the datum (container X{T.WHEELS[0] + 0.01:.1f}) — DETAIL B", ha="right")
    lead(T.W1 - 3, T.YN + 80, x + 121, y + 48, "PRESSED PICKUP WELL 180 × 100mm — MIDDLE PANEL\n6.4mm DEEP below the gutter floor, bottom on Z0\nCL 2106mm from the datum · Yd 0–100mm — SECTION A-A")
    lead(sx + 6, Y[-1], x + 240, y + 134, "Ø6.6 seam holes, 12 per\nseam (24 total), row 20mm\nin from the over-panel's\ncut edge (both seams)")
    lead(r1 - 10, 1500, x + 240, y + 104, "SEAM 2 — 42mm SHINGLE\nLAP: RIGHT END panel OVER\nthe middle · same seal +\nbolts (the middle panel\ngoes down FIRST)")
    lead(T.WHEELS[1], T.YN + 70, x + 246, y + 40, f"RIGHT BRIDGE CL {xr - T.WHEELS[1] + 0.01:.1f}mm in\nfrom the right bend line\n(container X{T.WHEELS[1]:.1f})")
    v.lead(xl, T.YN, x - 6, y - 8, "DATUM:\nnear-rim LEFT corner\n(rim bend lines)\ncontainer X280 / Yd80", ha="right")
    v.lead(xr + 25, T.YN - 25, x + 246, y - 6, "DOG-EAR (pinch) CORNER ×4 — the corner square\nfolds flat against the rim; no cut, no weld")
    v.lead(r1 + 500, T.YN, x + 205, y - 22, "RIM BEND LINES (dash-dot) — 50mm up-bend, all 4 sides;\nrims shown FOLDED FLAT · hidden (dashed) = the middle panel's edges")
    v.circle(T.WHEELS[1], T.YN + 60, 110, ls="--", zorder=15)
    mark = lambda px, py, q: s.text(px, py, q, ha="center", bold=True, fs=9)
    mark(x + (T.WX - v.x0) * k, y + 160.5, "A")
    mark(x + (T.WX - v.x0) * k, y - 1, "A")
    mark(x + 1, y + 13, "C")
    mark(R - 1, y + 13, "C")
    v.text(T.WHEELS[1] - 135, T.YN + 60, "B", bg=True, bold=True, fs=9)

    z = lambda q: q * f
    gz, ez = T.gutter(T.WX, 0), T.floor(T.WX, T.YG)
    sec = tall([p for p in pan if p.key.startswith(("panel", "shim"))], z=f)
    x, y = 392, 306
    a = s.view(x, y, 150, 86, k, T.YN - 25, z(-4), None, look="left", shop="section A-A")
    s.title(x + 72, y + 106, "SECTION A-A — Yd × Z AT THE PICKUP\n(container X2386 · Yd 1:15, Z ×15)")
    a.s = Only(s, sec)
    a.see(["shim-slope-2"], fasteners=False, faint=True)
    a.cut(T.WX, ["panel"], fasteners=False, breaks=False)
    a.line([T.YN - 25, T.YF + 25], [0, 0], lw=1.6)
    a.dv(x - 1, z(T.TS), z(gz), "6.4mm\nWELL", ref=T.YN)
    a.dh(T.YG, T.YB, y + 44, "500mm BLEND", ref=(z(ez), z(T.floor(T.WX, T.YB))))
    a.dv(x + 152, z(T.floor(T.WX, T.YF)), z(T.rim_z(T.WX, T.YF)), "50mm RIM", ref=T.YF, right=True)
    a.lead(T.YN + 2, z(66), x + 14, y + 90, f"NEAR RIM — top Z{T.rim_z(T.WX, T.YN):.0f} (50mm above the floor line;\nthe end panels' 3mm higher)")
    a.lead(1750, z(T.floor(T.WX, 1750)), x + 60, y + 66, "PAN FLOOR — 1:200 Yd fall toward the near rim,\nlevel across X (Z28 at the far rim, 3mm below the end panels)")
    a.lead(T.YG + 40, z(ez + 0.5), x + 26, y + 54, "FLOOR EDGE dips with the gutter (Z11.9 here)\nand blends back to the 1:200 floor")
    a.lead(1300, z(10), x + 60, y - 6, "TAPERED HDPE SLOPE SHIMS (×5) — set the floor fall")
    a.lead(T.YN + 60, z(1), x + 6, y - 14, "PRESSED WELL, bottom on Z0 · gutter floor Z7.9\n(line beyond the well) · CONTAINER FLOOR Z0")
    a.line([T.YN, T.YG], [z(gz)] * 2, ls="--", lw=0.8)

    x, y = 386, 178
    b = s.view(x, y, 164, 74, 1, T.YN - 10, -4, None, look="left")
    s.title(x + 78, y + 92, "DETAIL B — WHEEL BRIDGE at the right track (container X4583.8)\nYd × Z, TRUE SCALE (1:1) · left bridge identical", fs=8)
    b.s = Only(s, [p for p in pan if p.key.startswith(("panel-r", "bridge-r", "shim-gutter-6", "shim-slope-5"))])
    wx = T.WHEELS[1]
    b.cut(wx, fasteners=False)
    b.line([T.YN - 10, T.YN + 140], [0, 0], lw=1.4)
    go, fo = T.gutter(wx, 0), T.floor(wx, T.YG)
    r = t.SPRAY_BAR_WHEEL_DIA / 2
    b.circle(T.YG + 34, T.floor(wx, T.YG + 34) + r, r, ls="--")
    b.dv(x + 1, go, go + t.PROC_TRAY_GUTTER_OFFSET, f"{fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)}\nOFFSET", ref=T.YE)
    b.dh(T.YN, T.YE, y - 3, f"{fmt_mm(t.PROC_TRAY_GUTTER_W_END)} GUTTER (END PANEL)", ref=go, above=False)
    b.dh(T.YN + T.TS, T.YN + T.TS + t.PROC_TRAY_BRIDGE_L, y - 11, "123.5mm BRIDGE TOP", ref=fo, above=False)
    b.dh(T.YE, T.YE + t.PROC_TRAY_BRIDGE_LAP, y + 34, f"{fmt_mm(t.PROC_TRAY_BRIDGE_LAP)} LAP", ref=fo + 2)
    b.lead(T.YN + 1, 60, x + 20, y + 72, "NEAR RIM, top Z70 · 16 ga (0.060in) 316/304 SS, 1.5mm")
    b.lead(T.YN + 60, fo + 1.4, x + 20, y + 56, f"WHEEL BRIDGE (loose, ×2) — 16 ga 316/304 formed, 60mm\nwide (X) on the wheel track; ONE leg against the near rim:\n{fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} clear under the top (= the offset), {fmt_mm(t.PROC_TRAY_GUTTER_OFFSET + T.TS)} overall;\nfeather the floor-side lead edge")
    s.text(x + 144, y + 70, "Ø32 WHEEL climbs\nonly the 1.5mm sheet", ha="center", fs=6)
    b.lead(T.YN + 12, 6, x + 10, y - 20, "TAPERED HDPE GUTTER SHIM (1:400 in X), ½in on ⅛in here")
    b.lead(T.YN + 85, go, x + 84, y - 26, "gutter water flows UNDER the bridge\n(into the page → pickup)", color=WATER)

    x, y = 72, 92
    c = s.view(x, y, 310, 44, k, xl - T.RIM - 45, z(-3), None, look="far")
    s.title(x + 155, y + 60, "SECTION C-C — ALONG THE GUTTER (X × Z at Yd 50mm) · X 1:15, Z ×15 · side rims broken")
    cut = tall([p for p in pan if p.key.startswith(("panel", "shim-gutter", "bridge", "bed"))], gut, f)
    c.s = Only(s, cut)
    c.cut(T.YDS[0], ["panel", "shim", "bridge", "bed"], fasteners=False, breaks=False)
    c.see(["pin"], fasteners=False, zorder=6)
    c.line([xl - 60, xr + 60], [0, 0], lw=1.6)
    c.dv(x + 1, 0, z(T.gutter(xl, 0)), f"Z{T.gutter(xl, 0):.1f}", ref=xl)
    c.dv(x + 309, 0, z(T.gutter(xr, 0)), f"Z{T.gutter(xr, 0):.1f}", ref=xr, right=True)
    c.lead(T.WX, z(1.6), x + 128, y + 42, "WELL, 6.4mm below the\ngutter floor, bottom on Z0")
    arrow(c, xl + 420, z(24), xl + 1250, z(22), color=WATER)
    arrow(c, xr - 420, z(24), xr - 1250, z(22), color=WATER)
    c.lead(T.WHEELS[0], z(21), x + 20, y + 52, "BRIDGE (top, cut)")
    c.lead(xl + 800, z(T.gutter(xl + 800, 0)), x + 72, y + 50, "GUTTER FLOOR falls 1:400 from each\nend to the well (Z7.9 at the pickup)")
    c.lead(xr - 700, z(7), x + 214, y + 50, "TAPERED HDPE GUTTER SHIM\n(each side of the well)")
    c.lead(T.SEAM_X[0], z(12), x + 60, y - 5, "SEAM 1 lap + gutter bolt")
    c.lead(T.SEAM_X[1], z(12), x + 206, y - 5, "SEAM 2 lap + gutter bolt")
    s.notes(["DATUMS, TOLERANCES & FABRICATION:", "1. Datum: near-rim LEFT corner = the near + left rim bend lines (container X280 / Yd80); X along the near rim, Yd toward the far rim.",
             "2. Material: 16 ga (0.060in) 316 or 304 SS 2B (whichever quotes cheaper), 1.5mm — 3 blanks, each from one 60 × 120in sheet (the 120in in Yd): all 1511 × 2300mm (2 END + 1 MIDDLE), squared off the 1524mm sheet width.",
             "3. General linear ±1.0mm; bend lines, seam holes and well location ±0.5mm."],
            ["FORMING + LAY-UP:", f"4. Forming, each panel, in this order: press the well in the MIDDLE panel while the blank is flat; punch the seam holes; notch the END panels' rims 42 × 50mm at the seam ends; brake the {fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} gutter offset in from the near edge, {fmt_mm(t.PROC_TRAY_GUTTER_W_END)} on the END panels and {fmt_mm(t.PROC_TRAY_GUTTER_W)} on the MIDDLE one (SHEET 8); then the 50mm rims with dog-ear (pinch) corners — no cut, no weld.",
             f"5. Lay-up: MIDDLE panel first, both END panels lap 42mm OVER it and lie {fmt_mm(t.PROC_TRAY_LAP_DROP)} higher, bending down {fmt_mm(T.DIP)} onto the lap over the last {fmt_mm(t.PROC_TRAY_LAP_CLIMB)}: the gutter water drops off each lap's edge; silicone bed + top bead, 24× M6×16 316 SS head UP + 316 washer + nyloc under — SHEET 8.",
             f"6. Set on tapered HDPE shims: {t.PROC_TRAY_SHIM_N} slope shims at {fmt_mm(t.PROC_TRAY_SHIM_PITCH)} spacing give the 1:200 Yd floor fall, the one under the middle panel {fmt_mm(t.PROC_TRAY_LAP_DROP)} thinner; the gutter shims give the 1:400 gutter fall (Z{t.PROC_TRAY_GUTTER_Z_END:.1f} at the end → Z{t.PROC_TRAY_GUTTER_Z_CENTER:.1f} at the well, with the {fmt_mm(t.PROC_TRAY_LAP_DROP)} step at each seam); the sheet flexes to follow; the well bottom rests on Z0.",
             "7. Gutter wheel bridges ×2, LOOSE — one per wheel track (container X324.3 / X4583.8), DETAIL B."])
    return s


class Only:
    """The same sheet, seen by one view as holding other parts: a section with stretched heights beside true ones."""

    def __init__(self, s, parts, js=()):
        self.__dict__.update(s=s, parts=parts, js=list(js))

    def __getattr__(self, name):
        return getattr(self.s, name)


def sheet12():
    parts, js = D.build()
    s = Fab(12, "CARRIAGE CHEEKS + CRUSH TUBES", "FABRICATION — 304 ANGLE 1in×1in×⅛in (4 REQ) · 304 TUBE (4 REQ)", "SCALE 3:1 — ALL DIMS IN mm", parts, js)
    key, k = "cl-cheek-f", 3
    _, _, bolts, x0 = D.stations(t.SPRAY_BEAM_X_L, 1)
    f, zb, leg, L = GY + D.B / 2, D.PLATE_TOP, t.SPRAY_CHEEK_LEG, t.SPRAY_CHEEK_L
    bz = D.FLOOR + t.SPRAY_CHEEK_BOLT_RISE
    x, y = 70, 226
    a = s.view(x, y, 30 * k, 30 * k, k, f - 2, zb - 2, None, look="left")
    s.title(x + 45, y + 104, "A  END VIEW")
    a.cut(x0 + 2, [key], fasteners=False)
    a.dh(f, f + leg, y + 90, fmt_in(leg), ref=zb + 3)
    a.dv(x - 14, zb, zb + leg, fmt_in(leg), ref=f)
    a.lead(f + t.SPRAY_CHEEK_T, zb + 20, x + 34, y + 62, "⅛in THICK, BOTH LEGS")
    a.dv(x - 2, zb, bz, fmt_mm(bz - zb), ref=f)
    a.dh(f, GY + t.SPRAY_CHEEK_WING_Y, y - 2, fmt_mm(t.SPRAY_CHEEK_WING_Y - D.B / 2), ref=zb, above=False)
    a.cl(f - 4, bz, f + 8, bz)
    a.cl(GY + 35, zb - 3, GY + 35, zb + 8)
    s.text(x + 45, y - 14, "vertical leg → beam face · horizontal leg → wing top", ha="center", fs=6.4)
    x = 230
    b = s.view(x, y, 70 * k, 30 * k, k, x0 - 3, zb - 2, None, look="far")
    s.title(x + 105, y + 110, "B  VERTICAL LEG, seen from the beam")
    b.see([key], fasteners=False)
    xs = [x0, *bolts, x0 + L]
    for q in bolts:
        b.cl(q, zb - 2, q, zb + leg + 3)
        b.cross(q, bz, 4.5)
    for m, n in zip(xs, xs[1:]):
        b.dh(m, n, y + 90, fmt_mm(n - m), ref=(zb + leg, zb + leg) if m == x0 else (bz, zb + leg))
    b.dh(x0, x0 + L, y + 99, f"{fmt_mm(L)} CUT", ref=zb + leg)
    b.dv(x + 212, zb, bz, fmt_mm(bz - zb), ref=(x0 + L, bolts[1]), right=True)
    b.lead(bolts[1] + 2.6, bz + 1, x + 226, y + 86, "2× Ø5.5 THRU —\nTHROUGH-BOLTS\n(match-drill with\nthe beam)")
    y = 106
    c = s.view(x, y, 70 * k, 30 * k, k, x0 - 3, f - 2, "C  HORIZONTAL LEG, looking down on the +Yd cheek at the LEFT beam end", look="top")
    c.see([key], fasteners=False)
    wy = GY + t.SPRAY_CHEEK_WING_Y
    for q in bolts:
        c.cross(q, wy, 4.5)
    c.dv(x + 212, f, wy, fmt_mm(wy - f), ref=(x0 + L, bolts[1]), right=True)
    c.dh(x0, x0 + L, y - 1, f"{fmt_mm(L)} CUT", ref=f, above=False)
    c.lead(bolts[1] + 2.4, wy + 1.6, x + 224, y + 78, "2× Ø5.5 THRU —\nWING BOLTS\n(same X as B)")
    s.text(x + 105, y - 9, "vertical-leg outer face (beam side) at the bottom edge", ha="center", fs=6.4)
    x, y, cl = 44, 118, t.SPRAY_CRUSH_TUBE_L
    d = s.view(x, y, 40 * k, 13 * k, k, GY - 20, bz - 6.5, None, look="left")
    s.title(x + 60, y + 52, "D  CRUSH TUBE ×4")
    d.cut(bolts[0], ["cl-crush-0"], fasteners=False)
    d.cl(GY - 20, bz, GY + 20, bz)
    d.dh(GY - cl / 2, GY + cl / 2, y + 41, fmt_mm(cl), ref=bz + 4)
    d.dv(x + 126, bz - t.SPRAY_CRUSH_TUBE_OD / 2, bz + t.SPRAY_CRUSH_TUBE_OD / 2, f"{fmt_dia(t.SPRAY_CRUSH_TUBE_OD)} OD", ref=GY + 17, right=True)
    s.text(x + 60, y - 3, "304 tube 5/16in OD × 0.035in wall (bore Ø6.2)", ha="center", fs=6.4)
    s.notes(["CARRIAGE CHEEKS — FABRICATION + ASSEMBLY NOTES:",
             "1. CHEEK: 304 angle 1in × 1in × ⅛in (spray-cheek-angle), cut square to 63.5mm; 4 REQ (one per wing). Deburr. Cut list: 4 × 63.5mm + kerfs from a 1 ft length.",
             "2. CRUSH TUBE: 304 tube 5/16in OD × 0.035in wall (spray-crush-tube), cut to 34.8mm (the beam's inside width less 0.1mm) and deburr; 4 REQ. It stops the through-bolt crushing the 1.6mm beam walls."],
            ["ASSEMBLY:", "3. ASSEMBLE: bolt each cheek's horizontal leg to its wing (2× M5×16 flat head, countersunk flush in the wing's underside (90° csk Ø10.4), nyloc on the leg top). Clamp both cheeks on the beam at the station, match-drill Ø5.5 through cheek, both beam walls and cheek in one pass; slide a crush tube in from the open beam end onto each hole (locate it with the bolt), then fit 2× M5×55 hex through-bolts, washers, nyloc. Snug, not crushed.",
             "4. General linear ±0.5mm · hole position ±0.3mm · holes +0.2/0. Assembly: Sheet 2 (section), Sheets 5–6 (plans)."])
    return s


def sheet13():
    parts, js = D.build()
    flat = t.spray_saddle_flat()
    dev, w, th = flat["dev"], t.SPRAY_CARRIAGE_STRAP_W, t.SPRAY_CARRIAGE_STRAP_T
    blank = K.cut(K.box(0, 0, 0, dev, w, th), *(K.rod((q, w / 2, -1), (0, 0, 1), t.SPRAY_CARRIAGE_HOLE_D / 2, th + 2) for q in (flat["hole"], dev - flat["hole"])))
    s = Fab(13, "CARRIAGE SMALL PARTS", "FABRICATION — AXLE SADDLE (8 REQ) · ACETAL WHEEL (4 REQ) · AXLE + COTTER", "A, B, C 3:1 · D 2:1 — ALL DIMS IN mm", [*parts, P.Part("blank", "", blank, "stainless", "", P.SS)], js)
    xc, sad, *_ = D.stations(t.SPRAY_BEAM_X_L, 1)
    yw, k = GY - t.SPRAY_BAR_WHEEL_SP / 2, 3
    foot, dy, ri = t.SPRAY_CARRIAGE_STRAP_FOOT, t.SPRAY_CARRIAGE_SADDLE_DY, t.SPRAY_CARRIAGE_STRAP_RI
    x, y = 60, 256
    a = s.view(x, y, 50 * k, 20 * k, k, yw - 25, D.PLATE_Z - 17, None, look="left")
    s.title(x + 75, y + 82, "A  AXLE SADDLE — AS FORMED (section, 3:1)")
    a.cut(sad[0], ["cl-saddle-n0"], fasteners=False)
    pz, bot = D.PLATE_Z, D.AXLE_Z - ri - th
    a.circle(yw, D.AXLE_Z, 5, ls=(0, (4, 2.5)), color=GRAY)
    a.cl(yw, pz + 3, yw, bot - 3)
    for q in (-dy, dy):
        a.cl(yw + q, pz + 3, yw + q, pz - 7)
    a.dh(yw - foot, yw + foot, y + 70, f"{fmt_mm(2 * foot)} OVER FEET", ref=pz)
    a.dh(yw - dy, yw + dy, y + 60, "32mm — 2× Ø6.6", ref=pz)
    a.dv(x - 6, bot, pz, fmt_mm(pz - bot), ref=(yw, yw - foot))
    a.dv(x + 156, pz - th, pz, "⅛in (3.2mm)", ref=yw + foot, right=True)
    a.lead(yw - 4.2, D.AXLE_Z - 4.3, x + 24, y - 4, "R6 INSIDE, 180° — over a Ø12 mandrel\n(axle Ø10 + 1mm clearance)")
    a.lead(yw + ri + th + 0.4, pz - th - 0.3, x + 118, y + 14, "R1.8 INSIDE, 90° ×2")

    x, y = 272, 262
    b = s.view(x, y, 60 * k, 16 * k, k, -1.7, -1.6, None, look="top")
    s.title(x + 90, y + 76, "B  AXLE SADDLE — FLAT BLANK ×8 (3:1)")
    b.see(["blank"], fasteners=False)
    for q in flat["lines"]:
        b.line([q, q], [0, w], ls=(0, (6, 2, 1, 2)), color=S.C_CL, lw=0.8, zorder=9)
    ls = flat["lines"]
    for q, name in (((ls[0] + ls[1]) / 2, "UP 90°\nR1.8"), (dev / 2, "DOWN 180° R6"), ((ls[2] + ls[3]) / 2, "UP 90°\nR1.8")):
        b.text(q, w + 3.6, name, fs=6)
    for q in (flat["hole"], dev - flat["hole"]):
        b.cross(q, w / 2, 4.6)
    b.dh(0, dev, y + 66, f"{fmt_mm(dev)} DEVELOPED", ref=w)
    b.dh(0, flat["hole"], y - 1, fmt_mm(flat["hole"]), ref=(0, w / 2), above=False)
    b.dh(dev - flat["hole"], dev, y - 1, fmt_mm(flat["hole"]), ref=(w / 2, 0), above=False)
    for i, q in enumerate(ls):
        b.dh(0, q, y - 8 - 6.5 * i, fmt_mm(q), ref=0, above=False)
    b.dv(x + 184, 0, w, "½in (12.7mm)", ref=dev, right=True)
    b.dv(x - 5, 0, w / 2, "¼in (6.4mm)", ref=(0, flat["hole"]))
    b.lead(dev - flat["hole"] + 2, w / 2 - 2.6, x + 170, y - 18, "2× Ø6.6\n(drill after forming)")
    s.text(x + 90, y - 37, "bend-zone tangent lines from the left end · K = 0.4 · ⅛in (3.2mm) × ½in 304 flat bar", fs=6.2, ha="center")

    x, y = 70, 92
    c = s.view(x, y, 26 * k, 38 * k, k, xc - 13, D.AXLE_Z - 19, None, look="far")
    s.title(x + 92, y + 131, "C  ACETAL WHEEL ×4 (3:1)")
    c.cut(yw, ["cl-wheel-n"], fasteners=False)
    hatch_wheel(c, xc)
    c.cl(xc - 13, D.AXLE_Z, xc + 13, D.AXLE_Z)
    c.dh(xc - 10, xc + 10, y + 118, "20mm ±0.2mm", ref=D.AXLE_Z + 15)
    r = t.SPRAY_WHEEL_ROD_D / 2
    c.dv(x - 4, D.AXLE_Z - r, D.AXLE_Z + r, "1¼in (31.8mm)\nROD AS PURCHASED", ref=xc - 10)
    c.lead(xc + 9.7, D.AXLE_Z + r - 0.3, x + 92, y + 112, "0.5mm × 45° — OD + BORE,\nBOTH FACES")
    e = s.view(x + 92, y + 8, 100, 100, k, yw - 16.7, D.AXLE_Z - 16.7, None, look="left")
    e.see(["cl-wheel-n"], fasteners=False)
    e.cl(yw - 18, D.AXLE_Z, yw + 18, D.AXLE_Z)
    e.cl(yw, D.AXLE_Z - 18, yw, D.AXLE_Z + 18)
    e.lead(yw + 3.6, D.AXLE_Z - 3.8, x + 160, y - 2, "Ø10.5 +0.1/0 BORE")
    s.text(x + 39, y - 3, "SECTION ON THE AXIS", ha="center", fs=6.4)

    x, y, k = 318, 74, 2
    d = s.view(x, y, 76 * k, 58 * k, k, t.SPRAY_BEAM_TUBE_X_L - 4, yw - 29, None, look="top")
    s.title(x + 76, y + 134, "D  AXLE + COTTER PIN ×4 — PLAN AT ONE WHEEL\n(looking down, wing removed: its edge dashed, 2:1)")
    d.see(["cl-saddle-n", "cl-wheel-n", "cl-axle-n", "cl-cotter-n"], fasteners=False)
    d.hidden("cl-wing-n")
    tip, half = xc - t.SPRAY_CARRIAGE_AXLE_L / 2, w / 2
    d.dh(tip, sad[0] - half, y + 122, f"{fmt_mm(t.SPRAY_CARRIAGE_AXLE_OVER)} PAST THE SADDLE", ref=yw)
    d.dh(tip, tip + t.SPRAY_CARRIAGE_COTTER_D, y - 3, f"≤ {math.floor(t.SPRAY_CARRIAGE_COTTER_MAX * 10) / 10:g}mm TIP → COTTER-HOLE CL", ref=yw - 8, above=False)
    d.dh(tip, tip + t.SPRAY_CARRIAGE_AXLE_L, y - 13, "Ø10 × 60mm 304 CLEVIS PIN", ref=yw - 4, above=False)
    R = x + 156
    d.lead(tip + t.SPRAY_CARRIAGE_AXLE_L + 2, yw - 4, R, y + 34, "HEAD Ø14 —\nINBOARD SIDE")
    d.lead(sad[1] + 4, yw + 18, R, y + 92, "SADDLE (A/B)")
    d.lead(tip + 3, yw + 6, x - 6, y + 92, "Ø3.2 COTTER PIN,\n⅛in × ¾in ZINC\n(98338A175)", ha="right")
    s.notes(["CARRIAGE SMALL PARTS — FABRICATION NOTES:",
             "1. SADDLE: 304 SS ⅛in × ½in flat bar (spray-saddle-clamp), cut 56.6mm. Form the 180° hump over a Ø12 mandrel, then the two 90° foot bends (inside R1.8). Bend allowance at K = 0.4: form ONE first and trim the blank so the feet measure 46mm over. The Ø6.6 holes sit on the foot flats — drill after forming, through the wing as a jig (Sheet 10), so they line up with its holes.",
             "2. WHEEL: part 20mm slugs off the 1¼in acetal rod (spray-skate-wheel); OD left as purchased; faces square to the bore within 0.1mm; bore Ø10.5 +0.1/0 — it runs on the Ø10 axle with no bearing. The wheel floats 2.2mm each side between the saddles."],
            ["AXLE:", "3. AXLE + COTTER: the clevis pin (spray-axle-pin) is centered on the wheel; its tip runs 5.2mm past the outer saddle face, so the Ø3.2 cotter hole must have its CL no more than 3.5mm from the tip. Check on receipt (the listing gives no hole position); if it sits further in, cross-drill Ø3.2 at 3.2mm from the tip. Cotter pin: spray-cotter-pin, legs bent back. Fit the pin HEAD INBOARD and the cotter at the OUTBOARD (tray-rim) end: the pin tip is 12.8mm from the left rim, so a head there would leave less than 10mm.",
             "4. General linear ±0.5mm · holes +0.2/0 · deburr all edges."])
    return s


def hatch_wheel(v, xc):
    """The wheel's cut faces, hatched: acetal has no pattern of its own."""
    w, c, r, b, z = t.SPRAY_BAR_WHEEL_W / 2, t.SPRAY_WHEEL_CHAMFER, t.SPRAY_WHEEL_ROD_D / 2, t.SPRAY_WHEEL_BORE_D / 2, D.AXLE_Z
    for q in (-1, 1):
        v.poly([(xc - w, z + q * (b + c)), (xc - w, z + q * (r - c)), (xc - w + c, z + q * r), (xc + w - c, z + q * r), (xc + w, z + q * (r - c)), (xc + w, z + q * (b + c)), (xc + w - c, z + q * b), (xc - w + c, z + q * b)],
               fc="#E9E6DE", hatch="\\\\\\", lw=1, zorder=5)
        for e in (-w, w):
            v.line([xc + e] * 2, [z - b, z + b], lw=0.6)


def sheet14():
    u, o = (0.0, -1.0, 0.0), (0.0, 0.0, 0.0)
    parts = D.arm_head(o, u)
    lone = [P.Part("lone-tube", "", D.arm_tube(o, u), "6061", "", P.AL), P.Part("lone-adapter", "", D.adapter(o, u), "6061", "", "#C9D2DE")]
    up = (0.0, 1.0, 0.0)                                                        # view E: the pole on top, as in use
    clip = P.move(o, up, D.S_TOP - t.SPRAY_POLE_CLIP_IN)
    top = [P.Part("top-tube", "", D.arm_tube(P.move(o, up, D.S_SH), up), "6061", "", P.AL), P.Part("top-pole", "", D.pole(P.move(o, up, D.S_POLE), up), None, "", "#E3E9EE"),
           P.Part("top-clip", "", D.spring_clip(clip, up, (0.0, 0.0, 1.0)), None, "", "#C9CDD3")]
    s = Fab(14, "SPRAY ARM", "FABRICATION — ARM TUBE (CUT + CROSS HOLES) · TURNED ARM ADAPTER", "A, E 1:1 · B, D 2:1 · C 3:1 — ALL DIMS IN mm", [*parts, *lone, *top], [])
    s.MONO, s.HATCHED = False, True
    r, L, pn, cl = t.SPRAY_ARM_TUBE_OD / 2, t.SPRAY_ARM_TUBE_L, t.SPRAY_ARM_PIN_IN, t.SPRAY_POLE_CLIP_IN
    pin = f"Ø{t.SPRAY_ARM_PIN_D} (+0.12/0)"
    x, y = 40, 296
    a = s.view(x, y, 200, 34, 1, 6, -17, None, look="right", shop="arm tube")
    a.see(["lone-tube"], fasteners=False)
    s.given["lone-tube", 0] = s.given["lone-tube", 2] = {0.0}                   # bore and cross holes: on the tube's own axis
    a.cl(9, 0, -186, 0)
    a.circle(-pn, 0, t.SPRAY_ARM_PIN_D / 2, fill=True, fc="white", lw=1)
    a.cl(-pn, -7, -pn, 7)
    b = s.view(x + 214, y, 110, 34, 1, -(L - 104), -17, None, look="right", shop="arm tube end")
    b.see(["lone-tube"], fasteners=False)
    b.cl(-(L - 96), 0, -L - 3, 0)
    b.circle(-L + cl, 0, t.SPRAY_POLE_CLIP_HOLE_D / 2, fill=True, fc="white", lw=1)
    b.cl(-L + cl, -8, -L + cl, 8)
    s.title(x + 162, y + 52, "A  ARM TUBE ×1 — ELEVATION (1:1, broken; adapter end left, pole end right)")
    broken(a, -194, -r - 3, r + 3)
    broken(b, -(L - 104), -r - 3, r + 3)
    s.text(x + 207, y + 32, "BREAK", ha="center", fs=6)
    a.dh(0, -pn, y - 1, fmt_mm(pn), ref=(-r, 0), above=False)
    a.lead(-pn - 2, 1, x + 60, y + 40, f"{pin} THROUGH BOTH WALLS, ON THE AXIS,\nDRILLED WITH THE ADAPTER IN (NOTE 3)")
    b.dh(-L + cl, -L, y - 1, fmt_mm(cl), ref=(0, -r), above=False)
    b.lead(-L + cl + 2.5, 2, x + 256, y + 40, f"{fmt_dia(t.SPRAY_POLE_CLIP_HOLE_D)} THROUGH BOTH WALLS, IN LINE\nWITH THE PIN HOLE (NOTE 4)")
    py = y - 12
    s.ax.annotate("", xy=(x + 6, py), xytext=(x + 318, py), arrowprops=dict(arrowstyle="<->", color=S.C_DIM, lw=0.8), zorder=20)
    s.text(x + 162, py - 1.5, f"{fmt_mm(L)} CUT LENGTH", fs=6.4, ha="center", color=S.C_DIM)
    b.dv(x + 330, -r, r, fmt_stock(2 * r), ref=-L, right=True)
    s.text(x + 162, y - 20, "6061-T6 1in OD × 0.065in wall (spray-arm-tube, 4 ft stick, 9056K756) · bore Ø22.1 nominal — measure it, the adapter spigot is turned to it", fs=6.4, ha="center")

    x, y, k = 430, 288, 2
    c = s.view(x, y, 60, 60, k, -15, -15, "B  SECTION AT THE PIN (2:1)", look="far")
    c.cut(-D.S_PIN, ["arm-tube", "arm-adapter", "arm-pin"], fasteners=False)
    c.cl(-17, 0, 17, 0)
    c.cl(0, -15, 0, 14)
    c.dh(-t.SPRAY_ARM_PIN_L / 2, t.SPRAY_ARM_PIN_L / 2, y - 3, f"{fmt_mm(t.SPRAY_ARM_PIN_L)} PIN", ref=0, above=False)
    c.lead(8, 7.6, x + 66, y + 56, "Ø22.1 BORE (nom.)")
    c.lead(9, -1, x + 66, y + 22, "PIN ENDS INSIDE\nTHE TUBE'S OUTSIDE")

    x, y = 50, 130
    bl, spl, tap = t.SPRAY_ARM_ADAPTER_BODY_L, t.SPRAY_ARM_ADAPTER_SPIGOT_L, t.SPRAY_ARM_TAP_L
    k = 3
    d = s.view(x, y, 46 * k, 30 * k, k, 3, -15, None, look="right", shop="adapter")
    s.title(x + 69, y + 112, "C  ARM ADAPTER ×1 — SECTION (3:1; turned 6061-T6, anodized)")
    d.cut(0, ["lone-adapter"], fasteners=False)
    d.cl(3, 0, -44, 0)
    d.cl(-bl - pn, -7, -bl - pn, 7)
    d.thread((0, 0), (-tap, 0), 10, hole=True, zorder=8)
    d.dh(0, -bl, y + 92, f"{fmt_mm(bl)} BODY", ref=r)
    d.dh(-bl, -bl - spl, y + 92, f"{fmt_mm(spl)} SPIGOT", ref=(r, 11))
    d.dh(0, -bl - spl, y + 101, f"{fmt_mm(bl + spl)} OVERALL", ref=(r, 11))
    d.dv(x - 4, -r, r, fmt_stock(2 * r), ref=0)
    d.dh(0, -tap, y + 2, f"{fmt_mm(tap)} THREAD", ref=-5, above=False)
    d.dh(-bl, -bl - pn, y + 2, fmt_mm(pn), ref=(-r, 0), above=False)
    d.lead(-bl - spl + 1, 7, x + 144, y + 72, "Ø22 SLIP FIT\non the MEASURED tube bore")
    d.lead(-bl - pn - 2, 1, x + 144, y + 52, f"{pin} THROUGH,\nDRILLED WITH THE TUBE ON")
    d.lead(-tap + 1, -4.6, x + 84, y - 12, f"M10×1.5 × {fmt_mm(tap)} FULL THREAD (tap drill Ø8.5)")
    d.lead(-bl - spl, -10.8, x + 144, y + 14, "0.5mm × 45° all edges")

    x, y, k = 286, 120, 2
    g = s.view(x, y, 78 * k, 50 * k, k, 10, -25, None, look="right")
    s.title(x + 78, y + 118, "D  ASSEMBLY ON THE BALL STUD (2:1)")
    g.cut(0, ["arm", "joint"], fasteners=False)
    g.cl(10, 0, -68, 0)
    tip = t.SPRAY_ARM_STUD_TIP
    g.thread((-tip, 0), (-D.S_ADP - tap, 0), 10, hole=True)
    g.thread((16 - tip, 0), (-tip, 0), 10)
    g.dh(-D.S_SH, -D.S_PIN, y + 101, fmt_mm(pn), ref=(r, 0))
    g.dh(-D.S_ADP, -t.SPRAY_ARM_STUD_TIP, y + 90, f"{fmt_mm(t.SPRAY_ARM_STUD_ENGAGE)} STUD IN", ref=(12, 3))
    g.lead(-D.S_NUT - 2.5, -7, x + 40, y + 10, "M10 JAM NUT (5mm)", ha="right")
    g.lead(-8, 3, x + 12, y + 84, "igus M10 BALL STUD\n(16mm thread)", ha="right")
    g.lead(-D.S_SH - 0.6, -12, x + 90, y + 8, "ARM TUBE butts the shoulder")
    g.lead(-D.S_PIN - 1.5, 1.5, x + 118, y + 84, f"{t.SPRAY_ARM_PIN_D} × {t.SPRAY_ARM_PIN_L}mm SPRING PIN,\nend on")

    x, y = 478, 118
    e = s.view(x, y, 42, 130, 1, -21, D.S_TOP - 115, None, look="top")
    s.title(x + 21, y + 144, "E  POLE JOINT, SECTION\n(1:1; pole and clip sizes assumed)")
    e.cut(0, ["top"], fasteners=False)
    e.cl(0, D.S_TOP - 115, 0, D.S_TOP + 12)
    s.given["top-tube", 2] = s.given["top-pole", 2] = {0.0}                     # their clip holes: on the axis
    e.dv(x - 3, D.S_POLE, D.S_TOP, f"{fmt_mm(t.SPRAY_POLE_LAP)} IN THE POLE", ref=-13)
    e.dv(x + 46, D.S_TOP - cl, D.S_TOP, fmt_mm(cl), ref=17, right=True)
    e.lead(17, D.S_TOP - cl - 1, x + 46, y + 48, "SPRING CLIP'S\nBUTTONS")
    e.lead(15, D.S_TOP + 6, x + 46, y + 122, "POOL POLE")
    e.lead(12, D.S_POLE - 8, x + 46, y + 4, "ARM TUBE")
    s.notes(["SPRAY ARM — FABRICATION NOTES:", "1. TUBE: cut 640mm from the 4 ft stick (the rest is a spare arm), square and deburr both ends.",
             "2. ADAPTER: turn the spigot 0.05–0.15mm under the measured bore (slip fit); tap M10×1.5 14mm full thread; anodize (Type II clear).",
             f"3. PIN: tube over the spigot to the shoulder, clamp, drill Ø{t.SPRAY_ARM_PIN_D} through both in one pass, {fmt_mm(pn)} from the tube's end, and mark which way round they go. Jam nut on the stud, adapter on (11mm of thread), lock the nut; "
             "tube on; press the pin in until both ends are inside the tube's outside."],
            ["POLE JOINT:", f"4. MEASURE THE POOL POLE FIRST: its outside, its bore, and the size and place of its clip holes. The Ø{t.SPRAY_POLE_CLIP_HOLE_D} holes {fmt_mm(cl)} from the end, the clip and the pole on this sheet are assumed. "
             f"At the assumed {fmt_dia(t.SPRAY_POLE_BORE)} bore the tube is {t.SPRAY_POLE_BORE - 2 * r:.1f}mm loose, {t.SPRAY_POLE_BORE / 2 - r:.1f}mm all round: sleeve it to suit."])
    return s


SHEETS = {f"spray-bar-sheet{n}.png": f for n, f in ((8, sheet8), (9, sheet9), (10, sheet10), (11, sheet11), (12, sheet12), (13, sheet13), (14, sheet14))}
