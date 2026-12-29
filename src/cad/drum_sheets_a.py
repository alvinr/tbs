# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_sheets_a.py — light-trap Sheets 1 to 6. Outlines are cut from the solids; only label positions are authored here."""
import math

import drum_def as D
import drum_notes as N
import kernel as K
import hole_table as HT
import tbs_constants as t
from drum_draw import GLUE, TITLE, WELD, Sheet, symbol
from tbs_constants import C_CL, C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock, fmt_tube

H, ZB, TT, HR, HB = D.H, D.ZB, D.TT, D.HR, D.HB
Z0, Z1, B0, B1 = t.LT_CAGE_BOT, t.LT_CAGE_TOP, t.LT_BBEAM_Z1, t.LT_TBEAM_Z0
EXT, INT, RED = "#5060A0", "#407040", "#A03020"
r1 = lambda v: fmt_mm(round(v, 1))


def sheet1(parts, js):
    s = Sheet(1, "GENERAL ARRANGEMENT — VERTICAL SECTION ON DRUM AXIS", "SECTION 1:8 · PLAN 1:10 · ALL DIMS IN mm", parts, js)
    v = s.view(200, 48, 150, 303, 1 / 8, -600, -140, hatch=False)
    v.rect(-600, -140, 200, 2424, fc="#EEF2F8", ec="none", zorder=0)
    v.rect(400, -140, 200, 2424, fc="#EEF6EE", ec="none", zorder=0)
    v.rect(-600, -140, 1200, 140, fc="#D8D0C0", ec="none", zorder=1)
    v.line([-600, 600], [0, 0], lw=1.6)
    v.cut(0, lw=0.6)
    v.cl(0, -110, 0, Z1 + 130)
    for e, sg in (("top", 1), ("bot", 1)):                                       # the angle runs behind the stile, which stands in its gap
        v.ghost(f"rim-{e}-a", 12)
    v.ghost("lock", 90, -t.LT_TLOCK_R, color=RED)
    v.text(-500, 1240, "EXTERIOR", fs=8, color=EXT, bold=True, rotation=90)
    v.text(500, 1240, "INTERIOR (DARKROOM / WALKWAY)", fs=8, color=INT, bold=True, rotation=90)
    v.text(-560, -75, "FLOOR LEVEL", fs=6.6, color=C_DIM, ha="left")
    zm = (ZB + H) / 2
    v.text(-HR - 25, zm + 250, f"{D.OPEN}° HOUSING OPENING", fs=6.2, color=C_DIM, rotation=90)
    v.text(HR + 25, zm - 480, f"{D.OPEN}° HOUSING OPENING", fs=6.2, color=C_DIM, rotation=90)
    v.text(-D.OR + 35, zm, f"DRUM OPENING ({D.OPEN}°), turned to the exterior", fs=6.2, color=C_DIM, rotation=90)
    # left column
    v.lead(0, B1 + 25, 172, 392, f"TOP AXLE BEAM {fmt_tube(t.LT_AXLE_BEAM_W, t.LT_AXLE_BEAM_H, t.LT_AXLE_BEAM_T)} (end-on)\non the {fmt_dia(t.LT_BRG_PLATE_OD)} mount plate\n(spans Yd — full span on Sheet 8)", ha="right", color=C_DIM)
    v.lead(t.LT_BRG_OD / 2, H + 34, 172, 372, f"UPPER: {fmt_stock(TT)} Al cap → {fmt_dia(t.LT_STUB_FLANGE_OD)} steel flange →\n{fmt_dia(t.LT_BRG_BORE)} stub shaft → SKF 6215-2RS1 C3 ({fmt_dia(t.LT_BRG_BORE)} bore)\n"
           f"HANGS below the top beam · hard-anodized\nAl ring, {N.RING_SCREWS} flat head · {fmt_dia(t.LT_RETAINER_OD)} end-retainer plate", ha="right")
    v.lead(-HR + 2, 2200, 216, 376, f"FIXED HOUSING\n{fmt_dia(t.DRUM_D)} · {fmt_mm(t.LT_HOUSING_T)} (3/16in)\nUV-HDPE, sill + header\nbands cut here", ha="right")
    grip = K.bounds(s.by["handle"].solid)
    v.dv(286, grip[0][2], grip[1][2], f"{fmt_stock(t.HP_PULL_HANDLE_L)} handle", lbl_bg=True)
    v.dv(296, ZB + D.TB, t.LT_DRUM_HANDLE_Z, f"{fmt_mm(t.LT_DRUM_HANDLE_Z - ZB - D.TB)} (cap inner edge → grip CL)", lbl_bg=True)
    x0 = K.bounds(s.by["stile"].solid)[0][0]
    v.dh(grip[0][0], x0, v.y + (grip[1][2] + 75 - v.z0) / 8, "")
    v.text(x0 - 20, grip[1][2] + 95, f"{fmt_stock(t.HP_PULL_HANDLE_STANDOFF)}\nstandoff", fs=6.2, color=C_DIM, ha="right", va="bottom")
    v.dv(178, ZB + D.TB, H - TT, f"{fmt_mm(t.LT_DRUM_CLEAR_H)} CLEAR", ref=-D.CR)
    v.lead(-HB + 8, ZB + 15, 170, 112, "DRUM-END FOAM SEAL (Sheet 7)", ha="right", color=C_DIM)
    v.lead(-17, ZB + D.TB + 50, 170, 94, f"DRUM LOCK (hidden — on the axle-beam line,\nR{fmt_mm(t.LT_TLOCK_R)} off the axis): retractable plunger in the\nbottom cap, receiver block each side on the bottom\nbeam — Sheet 8 DETAIL L", ha="right", color=RED)
    v.lead(-t.LT_BRG_OD / 2, t.LT_LBRG_Z0 + 12, 178, 64, f"LOWER: {fmt_stock(D.TB)} Al cap → plain {fmt_dia(t.LT_BRG_BORE)} stub (no flange: {fmt_dia(t.LT_LSTUB_SPIGOT_D)}\nspigot + {N.LSTUB_BOLTS} CSK) → SKF 6215-2RS1 C3 FLOATS\n"
           f"above the bottom beam · steel collar, {N.COLLAR_SCREWS} flat head", ha="right")
    # right column
    v.dh(-HR, HR, 366, f"{fmt_dia(t.DRUM_D)} HOUSING OD", ref=Z1)
    v.lead(x0 + 19, H - 20, 362, 330, f"STILE → CAP: M10×{t.LT_STILE_SCREW_L} countersunk\nscrew through each cap into a\nblind-tapped plug in the RHS\nend (+ 2× M6 set screws per\nplug, 4 in all) — Sheet 11", color=C_DIM)
    v.lead((D.OR + HB) / 2, 1960, 362, 300, f"≈{fmt_mm(t.LT_RUN_GAP)} radial running gap\n(drum OD → housing bore; sealed — Sheet 7)", color=C_DIM)
    v.lead(D.OR - 1, 1500, 362, 262, f"ROTATING DRUM\nØ{2 * D.OR} · {fmt_in(t.LT_DRUM_T)} HDPE\nsingle {D.OPEN}° opening")
    v.lead(grip[0][0] + 6, t.LT_DRUM_HANDLE_Z - 50, 362, 205, "PULL HANDLE — off-the-shelf 12\" round pull handle\n(McMaster 1871A65, Ø0.5\" bent rod, flat end tabs)\n— 4× M6 into rivnuts, 2 per tab, in a steel\n"
           f"STILE ({fmt_tube(t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_W, t.LT_HANDLE_STILE_T)} steel RHS)\nthat spans + bolts to the two Al caps — pull load\ninto the caps · see MOUNT DETAIL")
    s.text(362, 178, "PULL-HANDLE MOUNT — see SHEET 11\n(handle → stile → cap · plug joint, to scale)", fs=7.4, color=TITLE, bold=True)
    v.lead(D.CR - 1, ZB + D.TB + 20, 362, 125, f"RIM ANGLE (hidden): a {fmt_mm(t.LT_RIM_STILE_GAP)} gap\nlets the stile through — Sheet 4", color=C_CL)
    v.lead(470, Z0 + 25, 362, 98, f"DRUM CAGE RAIL {fmt_tube(t.LT_FRAME_RHS, t.LT_FRAME_RHS, t.LT_FRAME_T)}", color=C_DIM)
    a, b, T, L = t.LT_TIE_X0, t.LT_TIE_X1, t.LT_TIE_T, t.LT_TIE_LEG
    for _, z, d in D.rail_faces():                                               # the mullion ties lie behind the cut
        for q in (-1, 1):
            x, y = zip(*((q * u, z + d * w) for u, w in ((a, 0), (b, 0), (b, L), (b - T, L), (b - T, T), (a, T), (a, 0))))
            v.line(x, y, color=C_CL, lw=0.7, ls=(0, (4, 2)), zorder=9)
    v.lead(b, t.LT_CAGE_BOT + t.LT_FRAME_RHS + L - 4, 362, 80, f"MULLION TIE (hidden) {fmt_shape(L, L, T)}\naluminum (Sheets 8 + 9)", color=C_CL)
    v.dv(544, 0, H, f"{fmt_mm(t.DRUM_H_LT)} TOP AFF")
    v.line([D.CR, v.X(545)], [H, H], clip=False, color="#AEAEAE", lw=0.5, ls=(0, (1, 3)))
    v.line([600, v.X(545)], [0, 0], clip=False, color="#AEAEAE", lw=0.5, ls=(0, (1, 3)))
    p = s.view(432, 318, 84, 84, 1 / 10, -420, -420, hatch=False)
    p.level(1200, skip=("post", "rail", "beam"), fasteners=False, lw=0.6)
    for az, col, tag in ((180, EXT, "EXT"), (0, INT, "INT")):
        a = [math.radians(az - 40 + q) for q in range(81)]
        p.line([398 * math.cos(q) for q in a], [398 * math.sin(q) for q in a], color=col, lw=4, zorder=3)
        s.text(432 - 3 if az else 519, 360, tag, fs=6.6, color=col, ha="right" if az else "left", va="center")
    s.text(474, 314, f"PLAN — two {D.OPEN}° openings 180° apart,\ncut at mid-height · detail Sheets 2 & 3", fs=6.4, color=C_DIM, ha="center")
    return s


def az_on(j, r):
    """Angle at which a joint's axis crosses the cylinder of radius r about the drum axis."""
    (x, y), (a, b) = j.at[:2], j.d[:2]
    m, k = x * a + y * b, a * a + b * b
    q = (-m - math.sqrt(m * m - k * (x * x + y * y - r * r))) / k
    return math.degrees(math.atan2(y + q * b, x + q * a))


def flat(v, body, r, mid, fc, dx=0, half=None):
    """Developed blank drawn at x = dx + arc length; returns its bounds. `half`: degrees to each side edge, where the edges are held flat."""
    for loops in K.unrolled(body, r, mid):
        if half:
            w, e = max(a for a, _ in loops[0]), math.radians(half) * r
            loops = [[(math.copysign(e, a) if abs(a) > w - 0.01 else a, b) for a, b in q] for q in loops]
        for i, q in enumerate(loops):
            v.poly([(a + dx, b) for a, b in q], fc="white" if i else fc, lw=0.7 if i else 1.4, zorder=5 if i else 4)
        xs, zs = [q[0] + dx for q in loops[0]], [q[1] for q in loops[0]]
    return min(xs), max(xs), min(zs), max(zs)


def sheet2(parts, js):
    s = Sheet(2, "HOUSING — CUT SHEET (2 ARC PANELS + BAND PIECES)", "FLAT PATTERNS 1:8 · ALL DIMS IN mm", parts, js)
    s.MONO = True
    n, p, PITCH = t.LT_HOUSING_RIVETS_PER_ARC, N.PW, math.radians(N.PANEL_DEG) * HR / t.LT_HOUSING_RIVETS_PER_ARC
    blue, tan = "#5B6E8C", "#8A6A20"
    for key, x, tag, mid in (("skin-near", 70, "NEAR-Yd (A)", 270), ("skin-far", 235, "FAR-Yd (B)", 90)):
        v = s.view(x, 118, 98, 268, 1 / 8, -392, Z0 - 25, hatch=False)
        x0, x1, z0, z1 = flat(v, s.by[key].solid, HR, mid, "#DDE4EC", half=D.PANEL_HALF)
        for z in (B0, B1):
            v.line([x0, x1], [z, z], color=tan, lw=0.9, ls=(0, (6, 4)))
        for j in js:                                                             # rivet rows to the ring, and the lines to the mullions
            if key in j.through:
                off = (j.az - mid + 180) % 360 - 180
                v.circle(math.radians(off) * HR, j.at[2], 9, fill=True, fc=C_OUT if j.name.startswith("Housing") else "white", lw=0.7, zorder=8)
        v.text(0, (z0 + z1) / 2, f"{tag}\nARC PANEL\n{N.PANEL_DEG}° · center {mid}°", fs=8.4, bold=True)
        for e, a in ((x0, mid - 50), (x1, mid + 50)):
            v.line([e, e], [z0, z1], color=blue, lw=2.6)
            v.text(e, z0 - 40, f"{a}°\n→ H-bar", fs=6.4, color=blue, bold=True, va="top")
        v.dh(x0, x1, 402, f"{fmt_mm(round(x1 - x0))} ({N.PANEL_DEG}° arc less {r1(t.LT_PANEL_INSET)} each edge)", ref=z1)
        v.dh(-N.ntw / 2, N.ntw / 2, 392, fmt_mm(N.ntw), ref=z1)
        m = sorted({round(j.at[2], 1) for j in js if j.name == "Mullion → housing panel"})
        clips = sorted({round(j.at[2], 1) for j in js if j.name == "L-clip → mullion"})
        for e, sg in ((x0, 1), (x1, -1)):                                        # the mullion rows, from the panel's side edges
            row = min(abs(math.radians((j.az - mid + 180) % 360 - 180) * HR - e) for j in js if j.name.startswith("Mullion") and key in j.through)
            q = v.y + (m[2] + t.LT_HBAR_RIVET_PITCH / 2 - v.z0) / 8
            v.dh(min(e, e + sg * row), max(e, e + sg * row), q, r1(row), shift=sg * 8)
        if key == "skin-near":
            rows = t.LT_HOUSING_RIVET_Z_BOT, t.LT_HOUSING_RIVET_Z_TOP
            v.dv(184, z0, rows[0], f"{r1(rows[0] - z0)}\nRIVET ROW", right=True, perpendicular=True, ref=x1)
            v.dv(184, rows[1], z1, f"{r1(z1 - rows[1])}\nRIVET ROW", right=True, perpendicular=True, ref=x1)
            zp = v.y + (rows[1] - 90 - v.z0) / 8
            first = min(math.radians((j.az - mid + 180) % 360 - 180) * HR for j in js if j.name.startswith("Housing") and key in j.through)
            v.dh(x0, first, zp, "", ref=rows[1])
            v.text(x0 - 14, rows[1] - 90, r1(first - x0), fs=6.2, color=C_DIM, ha="right")
            v.dh(first, first + PITCH, zp, f"{r1(PITCH)} PITCH\n({n}× per edge)", ref=rows[1], above=False)
            v.dv(46, z0, z1, f"{fmt_mm(N.FULL_H)} BLANK HT (beam outer→outer)", ref=x0)
            v.dv(58, B0, B1, f"{r1(B1 - B0)} (inner faces)", ref=x0)
        else:
            v.dv(222, m[-2], m[-1], f"{fmt_mm(t.LT_HBAR_RIVET_PITCH)} PITCH", ref=x0 + 9)
            v.dv(222, m[-1], z1, r1(z1 - m[-1]), ref=(x0 + 9, x0))
            v.dv(342, z0, clips[0], f"{r1(clips[0] - z0)}\nL-CLIP HOLE", right=True, perpendicular=True, ref=(x1, x1 - 6))
            v.dv(342, clips[1], z1, f"{r1(z1 - clips[1])}\nL-CLIP HOLE", right=True, perpendicular=True, ref=(x1 - 6, x1))
            v.lead(x1 - 9, m[9], 343, 330, f"4 EDGES → Al H-MULLION\n(Eagle H-divider; panel slides in\none slot, band in the other · SHEET 9);\n{len(m)}× {fmt_in(t.LT_RIVET_D)} rivets per edge", color=blue)
    s.text(193, 107, "(the mid-panel notch clears the axle beam; the panel edges slide into the opening H-mullions)", fs=6.2, color=C_DIM, ha="center")
    s.move(330, 132)
    s.title(35, 93, "SILL + HEADER BAND PIECES  (glued/riveted across each opening · ×2 openings)", fs=8, ha="left")
    for key, x, tag in (("sill-out", 55, "SILL"), ("header-out", 200, "HEADER")):
        s.move(390 - x, 132 if tag == "SILL" else 65)
        z = K.bounds(s.by[key].solid)
        v = s.view(x, 52, 78, 30, 1 / 8, -312, z[0][2] - 8, hatch=False)
        x0, x1, z0, z1 = flat(v, s.by[key].solid, HR, 180, "#DDE4EC", half=D.BAND_HALF)
        for e in (x0, x1):
            v.line([e, e], [z0, z1], color=blue, lw=2.2)
        edge = B0 if tag == "SILL" else B1
        v.line([x0, x1], [edge, edge], color=tan, lw=0.9, ls=(0, (6, 4)))
        v.text(0, (z0 + z1) / 2 + (18 if tag == "SILL" else -18), f"{tag} BAND", fs=7.4, bold=True)
        v.dh(x0, x1, 44, f"{fmt_mm(round(x1 - x0))} ({D.OPEN}° arc less {r1(t.LT_PANEL_INSET)} each edge)", above=False, ref=z0)
        v.dv(x - 14, z0, z1, r1(z1 - z0), ref=x0)
        own = sorted((math.radians((j.az - 180 + 180) % 360 - 180) * HR, j.at[2]) for j in js if key in j.through)
        for q, z in own:
            v.circle(q, z, 9, fill=True, fc="white", lw=0.7, zorder=8)
        (qa, za), (qb, _) = own
        top = v.y + (z1 - v.z0) / 8 + 6
        v.dh(x0, qa, top, r1(qa - x0), ref=(z1, za), shift=-9)
        v.dh(qb, x1, top, r1(x1 - qb), ref=(za, z1), shift=9)
        v.dv(x - 4, *((z0, za) if tag == "SILL" else (za, z1)), f"{r1(za - z0 if tag == 'SILL' else z1 - za)} HOLE", ref=x0)
        v.dv(x + 84, *((edge, z1) if tag == "SILL" else (z0, edge)), fmt_mm(t.LT_SILL_H if tag == "SILL" else t.LT_HEADER_H), right=True, ref=x1)
    s.notes(N.sheet2())
    s.move()
    s.text(362, 255, "Dashed line = the axle beams' inner faces (= rivet-ring faces).\n● = rivets to the rivet ring · ○ = rivets to the H-mullions; the outermost one\nat each end is the mullion's L-clip rivet (Sheet 9 Detail C).\nBoth panels are drilled alike.", fs=6.6, color=C_DIM)
    return s


def sheet3(parts, js):
    s = Sheet(3, "ROTATING DRUM SHELL — CUT SHEET (FLAT PATTERN)", "FLAT PATTERN 1:8 · DETAIL 3:1 · ALL DIMS IN mm", parts, js, size=(660.4, 431.8))
    s.HATCHED = True
    w, gold = N.W_SHELL, "#B08020"
    v = s.view(62, 118, 236, 244, 1 / 8, -944, ZB - 30, hatch=False, shop="flat pattern")
    x0, x1, z0, z1 = flat(v, s.by["shell"].solid, D.OR, 0, "#EADFCB")
    for e in (x0, x1):
        v.line([e, e], [z0, z1], color=gold, lw=2.6)
    marks = {"Channel → shell": "white", "Shell → rim angle": C_OUT, "Brush holder → shell": None}
    for j in js:
        if j.name in marks:
            x = math.radians((az_on(j, D.OR) + 180) % 360 - 180) * D.OR
            if marks[j.name]:
                v.circle(x, j.at[2], 6, fill=True, fc=marks[j.name], lw=0.6, zorder=8)
            else:
                for q in (-6, 6):
                    v.line([x - 6, x + 6], [j.at[2] - q, j.at[2] + q], lw=0.6, zorder=8)
    q = sorted({round(j.at[2], 2) for j in js if j.name == "Channel → shell"})
    v.dv(55, q[-1], z1, r1(z1 - q[-1]), ref=(x0 + 6, x0))
    v.dv(55, q[-2], q[-1], r1(q[-1] - q[-2]), ref=x0 + 6)
    v.dv(55, z0, q[0], r1(q[0] - z0), ref=(x0, x0 + 6))
    v.dv(38, z0, z1, f"{fmt_mm(t.LT_DRUM_HEIGHT)} SHELL HEIGHT", ref=x0)
    hold = [math.radians((a + 180) % 360 - 180) * D.OR for a in D.wiper_degs()]
    for x in hold:
        v.line([x, x], [z0, z1], color="#5A6A7A", lw=0.8, ls=(0, (10, 3, 2, 3)))
    hold = hold[1:-1]
    for x in hold:
        v.dh(min(0, x), max(0, x), 175.9, f"{r1(abs(x))} to holder CL")
    v.lead(hold[0], z1 - 175, 150, 340, "brush-holder CL\n(Sheet 4)", fs=6)
    v.line([0, 0], [z0, z1], lw=2.2)
    v.line([0, 0], [z0, z1], lw=0.6, color="white", ls=(0, (4, 4)), zorder=7.5)
    v.lead(0, z0 + 1230, 186, 285, "SEAM — EXTRUSION-\nWELDED BUTT (welded\nflat before rolling;\nbead dressed flush\non the OD)")
    v.dh(x0, 0, 372, f"HALF-BLANK A {fmt_mm(N.SEAM_X)}", ref=z1)
    v.dh(0, x1, 372, f"HALF-BLANK B {fmt_mm(w - N.SEAM_X)}", ref=z1)
    v.dh(x0, x1, 385, f"DEVELOPED WIDTH = {t.LT_SHELL_ARC}°·π·{fmt_dia(2 * D.OR)} = {fmt_mm(w)}", fs=7.4, ref=z1)
    s.text(180, 402, f"single {D.OPEN}° opening removed  ·  arc = {r1(math.radians(D.OPEN) * D.OR)}", fs=6.8, color=C_DIM, ha="center")
    v.text(-620, z0 + 760, f"ROTATING DRUM C-SHELL\n{fmt_in(t.LT_DRUM_T)} HDPE\n{t.LT_SHELL_ARC}° of {fmt_dia(2 * D.OR)} — roll to R{D.OR}", fs=8.4, bold=True)
    v.lead(x0, z0 + 1330, 78, 305, f"OPENING JAMB → riveted Al U-channel\n{fmt_shape(t.LT_DRUM_CHAN_W, t.LT_DRUM_CHAN_LEG, t.LT_DRUM_CHAN_T)}\n+ END BRUSH HOLDER — see DETAIL", color=gold)
    v.lead(x1, z0 + 1330, 236, 305, "OPENING JAMB → riveted Al\nU-channel + end brush\nholder (both edges)", color=gold)
    holes = {n: sorted({(round(math.radians((az_on(j, D.OR) + 180) % 360 - 180) * D.OR, 2), round(j.at[2], 2)) for j in js if j.name == n}) for n in marks}
    col = {x for n in ("Channel → shell", "Brush holder → shell") for x, _ in holes[n]}
    HT.along(s, v, (v, ("h", 0)), {*col, *(round(math.radians((a + 180) % 360 - 180) * D.OR, 2) for a in D.wiper_degs())}, x0, 112, lambda x: min([z for n in holes for a, z in holes[n] if a == x], default=z0))
    rim = [x for x, z in holes["Shell → rim angle"] if z > 1000]
    n, p = len(rim) // 2 - 1, rim[1] - rim[0]
    v.dh(x0, rim[0], 365, r1(rim[0] - x0), ref=(z1, z1 - 20))
    v.dh(rim[0], rim[n], 365, f"{n}× {r1(p)} = {r1(n * p)}", ref=z1 - 20)
    v.dh(rim[n], rim[n + 1], 365, r1(rim[n + 1] - rim[n]), ref=z1 - 20)
    v.dh(rim[n + 1], rim[-1], 365, f"{n}× {r1(p)} = {r1(n * p)}", ref=z1 - 20)
    v.dh(rim[-1], x1, 365, r1(x1 - rim[-1]), ref=(z1 - 20, z1))
    ends = sorted({z for _, z in holes["Shell → rim angle"]})
    v.dv(303, z0, ends[0], r1(ends[0] - z0), right=True, ref=(x1, rim[-1]))
    v.dv(303, ends[-1], z1, r1(z1 - ends[-1]), right=True, ref=(rim[-1], x1))
    rows = {}
    for x in sorted({x for x, _ in holes["Brush holder → shell"] if x > 0}):      # one dimension line per spacing: the holders' rows are staggered
        rows.setdefault(tuple(z for a, z in holes["Brush holder → shell"] if a == x), x)
    for k, (row, x) in enumerate(rows.items()):
        at = 312 + 9 * k
        n, p = len(row) - 1, (row[-1] - row[0]) / (len(row) - 1)
        for a, b, word in ((z0, row[0], r1(row[0] - z0)), (row[0], row[-1], f"{n}× {r1(p)} = {r1(n * p)}"), (row[-1], z1, r1(z1 - row[-1]))):
            v.dv(at, a, b, word, right=True, ref=x)
    s.text(62, 94, f"Across: from the left jamb. Rivet holes read from the solid: ○ = {len(q)} per opening-edge channel · ● = {t.LT_RIVET_N} per cap to the rim angles\n(Sheet 4) · × = the brush holders (Sheet 4).", fs=6.6, color=C_DIM)
    # detail: plan section of the edge, the jamb turned to face right
    j = next(j for j in js if j.name == "Channel → shell" and j.through[0] == "chan-a")
    C, lap, hole, cl = t.LT_DRUM_CHAN_T, t.LT_DRUM_CHAN_LAP, t.LT_DRUM_CHAN_RIVET_IN, t.LT_WIPER_END_IN
    ro, ri, e, turn = t.LT_DRUM_CHAN_R_OUT, t.LT_DRUM_CHAN_R_IN, D.EDGE_IN, 90 - D.wiper_degs()[-1]     # the end holder at the top of the page: x = 0 on its centerline
    s.move(dy=-20)
    d = s.view(425, 240, 150, 114, 3, -6 - e, 364, hatch=True)
    s.title(500, 384, "DETAIL — DRUM-OPENING EDGE  (plan section · 3:1)")
    d.level(j.at[2], only=("shell", "chan-a", "holder-3", "brush-3", "filler-a"), page=turn)
    x = [-4 - e + k * 0.5 for k in range(96)]
    d.line(x, [math.sqrt(HB * HB - q * q) for q in x], color=C_DIM, lw=1.1, ls=(0, (6, 3)))
    f = t.LT_WIPER_HOLDER_FL / 2
    d.line([-f, f], [D.OR, D.OR], color=GLUE, lw=2.4, zorder=7)
    j2 = next(q for q in js if q.name == "Brush holder → shell" and q.through[0] == "holder-3")
    a = math.radians(j2.az + turn)
    (x2, y2), (u2, w2) = (math.hypot(*j2.at[:2]) * f for f in (math.cos(a), math.sin(a))), (0, -1)
    symbol(d, j2, (x2, y2), (u2, w2), z=0.5)                                     # half a pitch behind the cut: head and tail show, the shank is hidden
    for q in (-1, 1):
        r = q * j2.cat["d"] / 2
        d.line([x2 + r * w2, x2 + r * w2 + u2 * j2.grip], [y2 - r * u2, y2 - r * u2 + w2 * j2.grip], lw=0.6, ls=(0, (4, 2.5)), zorder=8)
    d.lead(x2 + u2 * 7.5 + 2, y2 + w2 * 7.5, 543, 258, f"97525A425 through the INNER flange +\nHDPE, washer inside: {t.LT_HOLDER_END_RIVET_N} per holder,\nmidway between the channel's\n(beyond this cut)")
    for k, (u, word) in enumerate(((hole, "RIVET"), (lap, "LAP"), (t.LT_DRUM_FILL_W, "FILLER"), (cl, "BRUSH CL"), (x2 + e, "INNER ROW"))):
        d.dh(-e, u - e, 236 - 9 * k, f"{r1(u)} {word}", above=False, ref=ri)
    d.dv(418, ri, ro, f"{fmt_stock(t.LT_DRUM_CHAN_W)}", ref=-C - e)
    d.lead(-C - e, D.OR + 2, 400, 372, f"Al U-CHANNEL {fmt_shape(t.LT_DRUM_CHAN_W, t.LT_DRUM_CHAN_LEG, C)}\n6063-T5 (9001K428), {fmt_stock(t.LT_DRUM_CHAN_SLOT)} slot")
    d.lead(hole + 1.5 - e, ro + 1, 428, 356, f"{fmt_in(t.LT_RIVET_D)} SS BLIND RIVET (97525A440)\nthrough leg + flange + HDPE + filler +\nleg, {fmt_mm(t.LT_DRUM_CHAN_STACK)} drawn tight", ha="left")
    d.lead(5.9, D.OR + 8, 585, 340, "8813T426 HOLDER — flange\nDP8010-bonded to the drum OD\n(brown), its edge INSIDE the\nchannel's slot")
    d.lead(38 - e, D.OR - 1.7, 585, 292, f"{fmt_in(t.LT_DRUM_T)} drum HDPE")
    d.lead(36 - e, 394.4, 560, 352, "housing bore", color=C_DIM)
    d.lead(t.LT_DRUM_FILL_W - 1.5 - e, D.IR - t.LT_DRUM_FILL_T - 0.3, 497, 236, f"FILLER STRIP {fmt_in(t.LT_DRUM_FILL_T)[:-2]} × {fmt_in(t.LT_DRUM_FILL_W)}\n6061 Al (8975K111), on the bore\nside: shows {fmt_mm(t.LT_DRUM_FILL_W - lap)} past the leg")
    d.lead(-1 - e, ri, 414, 242, f"INNER leg (drum bore side):\ncut back {fmt_mm(t.LT_DRUM_CHAN_COPE)} at each end")
    s.notes(N.sheet3())
    return s


def sheet4(parts, js):
    s = Sheet(4, "ROTATING DRUM — SECURE (SHELL → CAP LAP-AND-FASTEN JOINT)", "SECTION A–A + HOLDER PROFILE 5:2 · CAP PLAN 1:5 · ALL DIMS IN mm", parts, js)
    s.move(dy=-50)
    a = s.view(105, 212, 165, 170, 2.5, 334, H - 62)
    s.title(187, 392, "SECTION A–A  (shell → cap rim · 5:2)")
    shell, cap = s.joint("Shell → rim angle"), s.joint("Rim angle → cap")
    a.cut(D.wiper_degs()[2], only=("shell", "cap-top", "rim-top", "holder-2", "brush-2"))
    a.rect(D.CR, H - TT - t.LT_LAP_H, D.IR - D.CR, TT + t.LT_LAP_H, fc=GLUE, lw=0.4, zorder=5)
    zt = K.bounds(s.by["holder-2"].solid)[1][2]
    a.line([D.OR, D.OR], [H - 62, zt], color=GLUE, lw=2.4, zorder=9)
    zr, ri = shell.at[2], H - TT
    a.dv(242, ri - t.LT_LAP_H, ri, f"{fmt_mm(t.LT_LAP_H)} LAP", right=True, ref=(D.CR, D.CR))
    a.dv(230, zr, ri, r1(ri - zr), right=True, ref=D.OR)
    a.dh(D.IR, D.OR, 378, f"{fmt_in(t.LT_DRUM_T)} SHELL", ref=H, fs=6)
    a.dv(100, ri, H, f"{fmt_stock(TT)} CAP", perpendicular=True)
    xr = D.CR - t.LT_RIM_LEG / 2
    a.dh(xr, D.CR, a.y + (H - 38 - a.z0) * 2.5, r1(t.LT_RIM_LEG / 2), above=False, ref=(H - 15, H - 33))
    a.dv(136, H - cap.grip, H, f"{r1(cap.grip)} GRIP", shift=24)
    a.lead(D.CR - 5.4, zr, 98, 290, f"SS {fmt_in(t.LT_RIVET_D)} BLIND RIVET\n(radial, low-profile head)\nthrough shell + lip · ~{fmt_mm(t.LT_RIVET_PITCH)}\ncircumferential pitch", ha="right")
    a.lead(D.CR - 2, ri - 23, 98, 250, f"RIM ANGLE {fmt_shape(t.LT_RIM_LEG, t.LT_RIM_LEG, t.LT_RIM_T)},\nrolled to R{fmt_num(D.CR)}\n6061-T6 Al — UNDER the cap,\nlip toward the drum interior", ha="right")
    a.lead(xr - 2, H - cap.grip - 1, 98, 322, f"FLAT LEG → CAP rivet ({r1(cap.grip)} grip)\n(SS blind, {t.LT_RIM_RIVET_N} per cap, ≤{fmt_mm(t.LT_RIM_RIVET_PITCH)} apart)", ha="right", color=C_DIM)
    a.lead(D.OR, H - 3, 236, 376, f"HDPE SHELL {fmt_in(t.LT_DRUM_T)}\nlaps the lip; top FLUSH\nwith the cap's outer face")
    a.lead((D.CR + D.IR) / 2, ri - 1, 262, 347, "3M DP8010 bead\n(bond + light seal)", color=GLUE)
    a.lead(HB, H - 50, 270, 262, f"RUNNING-GAP BRUSH — 74405T126 strip\nbrush in an 8813T426 Al holder ({t.LT_WIPER_N} strips,\nSheet 7): the holder is DP8010-BONDED to\nthe HDPE shell (brown, PRIMARY) + backup\nblind rivets (washer inside); see HOLDER\nPROFILE →; runs clear BELOW the cap lap")
    s.scale_bar(110, 203, 20, 2.5, "20 mm  (SECTION 5:2)")
    s.move()
    # cap plan, from below the cap: rim angle, shell and stile cut just under the top cap
    c = s.view(372, 248, 158, 158, 1 / 5, -395, -395, title="CAP PLAN — 1:5  (cut through the lap, seen from above)", hatch=False)
    c.level(zr, only=("shell", "rim-top", "stile", "plug-top", "chan"), fasteners=False)
    c.circle(0, 0, D.CR, ec=C_DIM, ls=(0, (6, 3)))
    for q in D.rim_degs(t.LT_RIVET_N):
        x, y, _ = D.polar(D.OR, q, 0)
        c.circle(x, y, 7, fill=True, fc=WELD, ec=WELD, zorder=9)
    for q in (140, 220):
        x, y, _ = D.polar(D.CR, q, 0)
        c.line([0, x], [0, y], color="#B08020", lw=1.2)
    c.text(-215, 0, f"{D.OPEN}° OPENING\n(no rim / shell)", fs=6.4, color="#B08020")
    c.text(130, 0, f"{fmt_dia(t.LT_CAP_OD)}\ncap rim ({t.LT_SHELL_ARC}° arc)", fs=7, color=C_DIM)
    c.lead(D.CR - 8, 22, 462, 352, f"{fmt_mm(t.LT_RIM_STILE_GAP)} GAP in\nthe rim angle\nat the stile")
    s.text(451, 244, f"RIVET PATTERN — {t.LT_RIVET_N}× {fmt_in(t.LT_RIVET_D)} per cap @ ~{fmt_mm(t.LT_RIVET_PITCH)} pitch\n(BOTH caps · {2 * t.LT_RIVET_N} rivets total)", ha="center", fs=6.8)
    # developed rim: the first rivets after the opening, at their true spacing
    p = s.view(385, 211, 140, 12, 1 / 2.5, 0, -15, hatch=False, shop="developed rim")
    p.rect(0, -12.5, 400, 25, fc=D.AL)
    arc = [math.radians(q - 180 - 40) * D.CR for q in D.rim_degs(t.LT_RIVET_N)[:6]]
    for q in arc:
        p.circle(q, 0, 4, fill=True, fc="white")
    p.dh(arc[1], arc[2], 226, r1(arc[2] - arc[1]), ref=0)
    p.dh(0, arc[0], 226, r1(arc[0]), ref=0)
    s.text(455, 208, f"developed rim at the cap's radius ({fmt_mm(D.CR)}), from the opening edge — rivet pitch (1:2.5)", ha="center", fs=6.2, color=C_DIM)
    # holder profile, radial up
    j = min((j for j in js if j.name == "Brush holder → shell" and j.through[0] == "holder-2"), key=lambda j: abs(j.at[2] - 1200))
    h = s.view(378, 108, 160, 76, 2.5, -32, D.OR - 8, title="MIDDLE HOLDER PROFILE — section ⊥ brush  (5:2)")
    h.level(j.at[2], only=("shell", "holder-2", "brush-2", "skin", "sill"), page=90 - D.wiper_degs()[2])
    f, off = t.LT_WIPER_HOLDER_FL / 2, (t.LT_WIPER_HOLDER_CH + t.LT_WIPER_HOLDER_FL) / 4
    far = off * math.copysign(1, math.sin(math.radians(j.az - D.wiper_degs()[2])))
    symbol(h, j, (far, D.OR + t.LT_WIPER_HOLDER_W), (0, -1), z=0.5)               # half a pitch behind the cut: head and tail show, the shank is hidden
    for q in (-1, 1):
        h.line([far + q * j.cat["d"] / 2] * 2, [D.IR, D.OR + t.LT_WIPER_HOLDER_W], lw=0.6, ls=(0, (4, 2.5)), zorder=8)
    h.line([-f, f], [D.OR + 0.05] * 2, color=GLUE, lw=2.6, zorder=7)
    h.dv(371, D.OR, HB, f"{fmt_mm(t.LT_RUN_GAP)} GAP", ref=-28)
    h.dv(543, D.OR, D.OR + t.LT_WIPER_HOLDER_H, f"{fmt_mm(t.LT_WIPER_HOLDER_H)}\nHOLDER", right=True, ref=6)
    h.text(20, (HB + HR) / 2 - 0.4, "FIXED HOUSING (bore)", fs=6.4, bg=True)
    s.text(366, 122, "ROTATING\nDRUM OD", fs=6.4, color=C_DIM, ha="right")
    h.lead(-1, HB - 2.5, 362, 176, f"74405T126 STRIP BRUSH (5/16\" backing)\n0.010\" black nylon, {fmt_mm(t.LT_WIPER_TRIM)} trim", ha="right")
    h.lead(-f + 2, D.OR + 1, 378, 104, f"8813T426 CENTER-CHANNEL HOLDER (Al, 0.050\" wall, 1.25\" flange):\nflange DP8010-BONDED to the HDPE shell (brown — spreads the load,\nno pull-through) + 1/8in blind rivets @ {r1(t.LT_HOLDER_RIVET_STEP)}, backup washer inside")
    h.lead(far, D.OR + t.LT_WIPER_HOLDER_W + 1, 540, 176, "SECOND ROW, half a pitch along:\nthis rivet stands beyond the cut")
    s.text(378, 90, "Holders 2 and 3 (drawn): a row through EACH flange. Holders 1 and 4, at the opening edges: the outer\nflange is riveted inside the opening-edge channel, the inner one as here (Sheet 3 DETAIL).", fs=6.4)
    s.notes(N.sheet4())
    return s


def sheet5(parts, js):
    s = Sheet(5, "BEARING HUB & STUB-SHAFT — ASSEMBLY", "SECTIONS 3:4 · MOUNT-PLATE DETAIL 1:1 · ALL DIMS IN mm", parts, js)
    r = 132
    u = s.view(48, 245, 2 * r * .75, 106, .75, -r, H - 14)
    u.cut(90, skip=("rail", "post", "shell", "rim", "skin", "ring-top", "foam", "weld-ring"))
    u.cl(0, H - 25, 0, Z1 + 12)
    s.title(147, 398, "UPPER HUB — DRUM TOP")
    y = lambda z: u.y + (z - u.z0) * .75
    u.lead(-110, B1 - 6, 14, 402, f"MOUNT PLATE — {t.LT_FRAME_MOUNT_BOLT_TOP}×M{t.LT_SEAT_BOLT_D} tapped, {fmt_dia(t.LT_BRG_PLATE_BORE_UP)} center hole\n({fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)} steel, welded to\nthe beam; {fmt_mm(round(t.LT_BRG_PLATE_WELD_L))} of weld)")
    u.lead(-41, H + 47, 84, 402, f"END-RETAINER PLATE —\n{fmt_dia(t.LT_RETAINER_OD)}×{t.LT_RETAINER_T} steel,\nM10×{t.LT_RETAINER_SCREW_L} hex head into the shaft end")
    u.lead(39.5, H + 18.5, 160, 400, "DRUM-SIDE CIRCLIP (DIN 471) +\nBEAM-SIDE END-RETAINER PLATE —\ntogether fix the bearing on the shaft")
    u.lead(-118, H + 30, 10, 234, f"ALUMINUM TOP RING (bearing seat\n{fmt_dia(t.LT_BRG_OD)} H7) — LOCATED: outer race on\na SHOULDER (drum side, {fmt_dia(t.LT_TOPRING_SHOULDER_D)}) + a\nDIN 472 RETAINING RING (beam side);\nhard-anodized + barrier compound", fs=6.2)
    u.lead(-54, H + 6, 105, 234, f"STEEL FLANGE {fmt_dia(t.LT_STUB_FLANGE_OD)}\n— bolt from cap into\nTAPPED {N.FL_BOLTS} · {fmt_mm(t.LT_HUB_RUN_GAP)} gap\nto the bearing", fs=6.2)
    u.lead(-6, H + 12, 143, 206, "STUB + FLANGE = ONE PART\n" + N.STUB_FAB.replace(" · ", "\n"), ha="right", fs=6.2, relpos=(1, 1))
    u.lead(-88, H - 5, 63, 234, f"TOP CAP {fmt_stock(TT)}\n6061-T6 Al, {fmt_dia(t.LT_CAP_OD)}\n(shown BROKEN — spans\nwell past the ring;\nblueprint Sheet 6)", fs=6.2)
    for py, d, q, z in ((236, t.LT_BRG_BORE, "SHAFT (h6)", H + 16), (227, t.LT_STUB_FLANGE_OD, "STEEL FLANGE", H), (218, t.LT_BRG_OD, "BEARING OD", H + 22), (209, t.LT_TOPRING_OD, "Al TOP RING OD", t.LT_TOPRING_Z0)):
        u.dh(0, d / 2, py, f"{fmt_dia(d)} {q}", above=False, ref=(H - 14, z), fs=6)
    b0 = H + t.LT_BRG_STANDOFF
    e = K.bounds(s.by["ring-seat"].solid)
    for px, a, b, q, x in ((252, H - TT, H, f"{fmt_stock(TT)} Al CAP T", 130), (252, b0, b0 + t.LT_BRG_W, f"{fmt_mm(t.LT_BRG_W)} BRG W", 65), (262, H, H + t.LT_STUB_FLANGE_T, f"{fmt_mm(t.LT_STUB_FLANGE_T)} FLANGE T", 58),
                           (286, e[0][2], e[1][2], f"{r1(e[1][2] - e[0][2])} RING H", 120), (286, B1, Z1, f"{fmt_stock(t.LT_AXLE_BEAM_H)} BEAM H", 130), (274, H + t.LT_STUB_FLANGE_T, H + t.LT_STUB_FLANGE_T + t.LT_STUB_SHAFT_L, f"{fmt_mm(t.LT_STUB_SHAFT_L)} SHAFT L", 37)):
        u.dv(px, a, b, q, right=True, ref=x, fs=5.8, perpendicular=b - a < 20)
    lo = s.view(335, 258, 2 * r * .75, 93, .75, -r, Z0 - 6)
    lo.cut(90, skip=("rail", "post", "shell", "rim", "skin", "ring-bot", "foam", "weld-ring", "block", "lock"))
    lo.cl(0, Z0 - 16, 0, ZB + 22)
    s.title(434, 398, "LOWER HUB — DRUM BOTTOM")
    lo.lead(66, ZB + 4, 440, 379, f"BOTTOM CAP {fmt_stock(D.TB)} 6061-T6 Al — {fmt_dia(t.LT_LSTUB_SPIGOT_D)} spigot bore +\n{N.LSTUB_BOLTS} CSK into the stub end face (ligament {fmt_mm(t.LT_LSTUB_LIG)})")
    lo.lead(110, B0 + 6, 478, 246, f"MOUNT PLATE — {t.LT_FRAME_MOUNT_BOLT_BOT}×M{t.LT_SEAT_BOLT_D} tapped\n({fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)} steel,\nwelded to the beam)")
    lo.lead(100, t.LT_COLLAR_Z0 + 14, 400, 246, f"COLLAR → MOUNT PLATE: {N.COLLAR_SCREWS}\nflat head, tapped (plate welded to beam)")
    lo.lead(-85, t.LT_COLLAR_Z0 + 20, 318, 232, f"STEEL FLOOR COLLAR (BOLTED, not welded) — FLOATING bearing:\nthe outer race is deliberately NOT axially retained. The plain {fmt_dia(t.LT_BRG_OD)} H7\nbore locates it radially + it slides freely for thermal growth; the bearing\n"
            "is a captive unit held on the shaft by DIN 471 circlips BOTH sides (upper = located).\nLOWER STUB = plain Ø75 1045 shaft, NO flange (radial load only); collar ends at the bearing face")
    lo.dh(-t.LT_COLLAR_OD / 2, t.LT_COLLAR_OD / 2, 366, f"{fmt_dia(t.LT_COLLAR_OD)} COLLAR OD", ref=t.LT_COLLAR_Z0 + t.LT_COLLAR_H)
    lo.dv(328, t.LT_COLLAR_Z0, t.LT_COLLAR_Z0 + t.LT_COLLAR_H, f"{r1(t.LT_COLLAR_H)} COLLAR H", ref=-120, fs=5.8)
    lo.dv(318, Z0, B0, f"{fmt_stock(t.LT_BBEAM_H)} BEAM H", ref=-r, fs=5.8)
    s.text(434, 395, "plain stub (no flange) · collar ends at the bearing face", fs=6.2, color=C_DIM, ha="center")
    # across the beam, on the plane of the bolt that sits under it
    s.move(-160, 26)
    m = s.view(415, 60, 106, 112, 1, -53, B1 - 58, title="MOUNT-PLATE DETAIL  (1:1, section across the beam at R100mm)")
    m.cut(0, off=t.LT_RING_BOLT_PCD / 2, only=("beam-top", "plate-top", "ring-seat", "weld-plate-top"), fasteners=False)
    j = next(j for j in js if j.name == "Bearing ring → mount plate" and abs(j.az - 90) < 1)
    symbol(m, j, (0, j.at[2]), (0, 1))
    m.lead(-6, j.at[2] + 1, 330, 92, f"M{t.LT_SEAT_BOLT_D}×{t.LT_TOPRING_BOLT_L} flat head — flush in the\nring underside (driven from below)")
    m.lead(4, B1 - 6, 525, 114, f"M{t.LT_SEAT_BOLT_D} TAPPED into the {fmt_dia(t.LT_BRG_PLATE_OD)} ×\n{fmt_stock(t.LT_BRG_PLATE_T)} SOLID steel plate\n— {fmt_mm(t.LT_TOPRING_BOLT_ENGAGE)} of thread, tip inside")
    m.lead(-27, B1 + 1, 330, 145, "PLATE fillet-WELDED to the beam\n(steel↔steel — cage weldment)", color=C_DIM)
    s.text(468, 55, "ring → tapped plate → welded beam", fs=6.4, color=C_DIM, ha="center")
    s.scale_bar(330, 70, 50, .75, "50 mm  (SECTIONS 3:4)")
    s.move(35, -60)
    s.text(425, 172, f"MACHINED COMPONENTS (Al top ring · steel floor collar · stub-shaft + flange) —\nfully dimensioned single-part blueprints incl. bolt patterns on SHEET 6.\nEnd cap ({fmt_dia(t.LT_CAP_OD)} 6061-T6 Al, {N.FL_BOLTS} hub flange) — SHEET 6.", fs=6.8, color=TITLE, bold=True, ha="center")
    s.notes(N.sheet5())
    return s


def holes(v, key, js):
    """Plan extras read from the joints: countersinks on the near face, thread circles, center marks."""
    for j in js:
        if key in j.through or j.into == key:
            x, y = j.at[:2]
            if abs(j.d[2]) < 0.9:
                continue
            v.cross(x, y, 4 / v.k / 2)
            if j.into == key:
                v.thread_end(x, y, j.cat["d"])
            elif j.cat["kind"] == "flat":
                v.circle(x, y, (j.cat["head_d"] + 0.5) / 2, lw=0.7, zorder=8)


def sheet6(parts, js):
    s = Sheet(6, "MACHINED COMPONENTS — END CAP + BEARING SEATS + STUB-SHAFT", "RINGS 1:2 · STUBS 3:4 · CAPS 1:7 · CIRCLIP 5:2 · ALL DIMS IN mm", parts, js)
    s.HATCHED = True
    Q = t.LT_RING_BOLT_PCD
    for x, key, title, zc, n, L, fc in ((22, "ring-seat", "UPPER BEARING RING  (1:2)", t.LT_TOPRING_Z0 + 0.3, t.LT_FRAME_MOUNT_BOLT_TOP, t.LT_TOPRING_BOLT_L, D.AL),
                                       (168, "collar", "LOWER BEARING COLLAR  (1:2)", t.LT_COLLAR_Z0 + t.LT_COLLAR_H - 0.3, t.LT_FRAME_MOUNT_BOLT_BOT, t.LT_COLLAR_BOLT_L, D.ST)):
        p = s.by[key]
        od, thk = 240, K.bounds(p.solid)[1][2] - K.bounds(p.solid)[0][2]
        v = s.view(x, 290, 122, 122, .5, -122, -122, hatch=False, shop=key)
        s.title(x + 61, 421, title)
        v.level((K.bounds(p.solid)[0][2] + K.bounds(p.solid)[1][2]) / 2, only=(key,), fasteners=False)
        if key == "ring-seat":
            v.circle(0, 0, t.LT_TOPRING_SHOULDER_D / 2, lw=0.8)
        holes(v, key, js)
        v.circle(0, 0, Q / 2, ec=C_CL, ls=(0, (6, 3)))
        v.cl(-126, 0, 126, 0)
        v.cl(0, -126, 0, 126)
        v.dh(-od / 2, od / 2, 414, f"{fmt_dia(od)} OD")
        v.text(0, 0, f"{fmt_dia(t.LT_BRG_OD)}\nH7", fs=7.4, color=C_DIM, bg=True)
        s.text(x + 61, 287, f"{n}× M{t.LT_SEAT_BOLT_D}×{L} FLAT HEAD on {fmt_dia(Q)} PCD\n{N.SEAT_CSK} in the drum-side face", ha="center", fs=6.4)
        lo = K.bounds(p.solid)[0][2]
        if key == "ring-seat":
            q = s.view(x, 240, 122, 29, .5, -122, lo - 3, shop=f"{key} section")
            q.cut(90, only=(key, "plate-top"))
            q.lead(-t.LT_BRG_OD / 2 - 1, t.LT_BRG_STANDOFF + H + t.LT_BRG_W + 2, x + 38, 235, "LOCATED seat: shoulder (drum end)\n+ ring groove (beam end) — spec in notes", fs=6)
            txt = (f"6061-T6 Al · {fmt_dia(t.LT_BRG_OD)} H7 seat + {fmt_dia(t.LT_TOPRING_SHOULDER_D)} shoulder + DIN 472\ngroove — LOCATED · HARD-ANODIZED (Type III) · {r1(thk)} tall")
        else:
            q = s.view(x, 240, 122, 26, .5, -122, B0 - 2, shop=f"{key} section")
            q.cut(90, only=("collar", "plate-bot"))
            q.dv(x + 142, B0, B0 + t.LT_BRG_PLATE_T, fmt_stock(t.LT_BRG_PLATE_T), right=True, ref=120, perpendicular=True, fs=6)
            q.dh(-120, 120, 236, f"{fmt_dia(t.LT_BRG_PLATE_OD)} MOUNT PLATE", above=False, ref=B0)
            txt = (f"A36 steel · plain {fmt_dia(t.LT_BRG_OD)} H7 bore — FLOATING (outer race slides)\n{fmt_dia(t.LT_BRG_PLATE_OD)} × {fmt_stock(t.LT_BRG_PLATE_T)} STEEL MOUNT PLATE (fillet-welded to the\nbottom beam; collar taps in — {N.COLLAR_SCREWS})")
        q.cl(0, q.z0 - 4, 0, q.z1 + 4)
        q.dv(x + 126, lo, lo + thk, f"{r1(thk)}\nTHK", right=True, ref=120)
        q.dh(-t.LT_BRG_OD / 2, t.LT_BRG_OD / 2, 254, f"{fmt_dia(t.LT_BRG_OD)} BORE", lbl_bg=True)
        s.text(x + 61, 225, f"{txt}\nM{t.LT_SEAT_BOLT_D}×{L} → tapped M{t.LT_SEAT_BOLT_D} in the {fmt_stock(t.LT_BRG_PLATE_T)} mount plate:\n{fmt_mm(round(L - thk, 2))} of thread, tip stays inside the plate", ha="center", fs=6.2)
    for x, key, title, z in ((318, "cap-top", "END CAP — TOP  (1:7, outer face)", H - TT + 1), (440, "cap-bot", "END CAP — BOTTOM  (1:7, drum face)", ZB + 1)):
        v = s.view(x - 4, 292, 114, 114, 1 / 7, -399, -399, hatch=False, shop=key)
        s.title(x + 52, 421, title, fs=8)
        v.level(z, only=(key,), fasteners=False)
        holes(v, key, js)
        rr = D.CR - t.LT_RIM_LEG / 2
        v.circle(0, 0, rr, ec=C_CL, ls=(0, (6, 3)))
        v.cl(-400, 0, 400, 0)
        v.cl(0, -400, 0, 400)
        v.dh(-D.CR, D.CR, 414, f"{fmt_dia(t.LT_CAP_OD)} OD")
        v.text(-268, 24, "OPENING CL", fs=6, color=C_DIM, bg=True)
        if key == "cap-top":
            v.circle(0, 0, t.LT_STUB_FLANGE_OD / 2, ls=(0, (3, 2)))
            v.lead(t.LT_STUB_FLANGE_PCD / 2 + 4, 0, x + 52, 318, f"{fmt_dia(t.LT_STUB_FLANGE_OD)} flange\nfootprint", fs=6, lbl_bg=True)
        else:
            v.dv(x + 40, 0, t.LT_TLOCK_R, f"R{fmt_mm(t.LT_TLOCK_R)}", lbl_bg=True)
            v.lead(6, t.LT_TLOCK_R - 6, x + 60, 370, f"M16×1.5 THRU at R{fmt_mm(t.LT_TLOCK_R)}\n— drum-lock plunger,\nSheet 8 DETAIL L", fs=6, color=C_CL)
            v.thread_end(0, t.LT_TLOCK_R, t.LT_TLOCK_THREAD)
    s.text(428, 281, f"TOP: {t.LT_STUB_FLANGE_BOLT_N}× Ø9 CSK (drum face) on {fmt_dia(t.LT_STUB_FLANGE_PCD)} PCD (→ tapped flange) · BOTTOM: {fmt_dia(t.LT_LSTUB_SPIGOT_D)} H7 spigot bore + {t.LT_LSTUB_BOLT_N}× Ø9 CSK on {fmt_dia(t.LT_LSTUB_PCD)} PCD\n"
           f"(→ stub end face) + M16×1.5 lock hole, 90° off the opening centerline · BOTH: Ø11 CSK (outer face) for the stile screw\nat R{r1(D.IR - t.LT_HANDLE_STILE_W / 2)} · {fmt_stock(TT)} 6061-T6 Al · "
           f"{t.LT_RIM_RIVET_N}× {fmt_dia(t.LT_RIVET_HOLE)} rim-rivet holes at R{r1(D.CR - t.LT_RIM_LEG / 2)}, {t.LT_RIM_RIVET_N // 2} per\nrim-angle segment @ {r1(t.LT_RIM_SEG_L / (t.LT_RIM_RIVET_N / 2))} on the heel (none at the stile)", ha="center", fs=6.4)
    # stubs: section above, end view below
    u = s.view(345, 190, 92, 57, .75, -61, H - TT - 4.4, shop="stub-top section")
    s.title(391, 252, "UPPER STUB-SHAFT + FLANGE  (3:4)", fs=8)
    u.cut(90, only=("stub-top", "cap-top", "retainer"))
    u.cl(0, H - 8, 0, H + 52)
    FT, SL, B = t.LT_STUB_FLANGE_T, t.LT_STUB_SHAFT_L, t.LT_BRG_BORE / 2
    u.dv(340, H + FT, H + FT + SL, f"{fmt_mm(SL)} LG\n({fmt_dia(2 * B)})", ref=-B)
    u.dv(440, H, H + FT, f"{fmt_mm(FT)}\nTHK", right=True, ref=58)
    u.dh(-58, 58, 186, f"{fmt_dia(t.LT_STUB_FLANGE_OD)} FLANGE", above=False, ref=H)
    u.lead(-B - .4, H + FT + .4, 318, 205, f"R{fmt_num(t.LT_STUB_FILLET_R)} FILLET\n(< bearing\nr1,2 {fmt_num(t.LT_BRG_CHAMFER_R)})", fs=6)
    u.lead(4, H + 34, 447, 243, f"M10 × {fmt_mm(t.LT_RETAINER_TAP_D)} FULL THREAD, Ø{fmt_num(t.LT_RETAINER_TAP_DRILL)} drill\n(beam end, UPPER shaft) — M10×{t.LT_RETAINER_SCREW_L}\nretainer screw reaches {fmt_mm(t.LT_RETAINER_SCREW_REACH)}", fs=6.2)
    w = s.view(467, 187, 62, 42, .75, -41, K.bounds(s.by["stub-bot"].solid)[0][2] - 3, shop="stub-bot section")
    w.cut(90, only=("stub-bot", "cap-bot"))
    lb = K.bounds(s.by["stub-bot"].solid)
    w.cl(0, lb[0][2] - 6, 0, lb[1][2] + 6)
    w.dv(533, lb[0][2], ZB, f"{r1(ZB - lb[0][2])}\nLG", right=True, ref=B)
    w.dh(-15, 15, 229, f"{fmt_dia(t.LT_LSTUB_SPIGOT_D)} × {fmt_mm(t.LT_LSTUB_SPIGOT_L)}", fs=6)
    s.text(498, 183, f"LOWER STUB  (3:4) — plain {fmt_dia(2 * B)} h6\n{N.LSTUB_BOLTS} tapped, {fmt_dia(t.LT_LSTUB_PCD)} PCD", ha="center", fs=6.4)
    s.move(dy=-6)
    v = s.view(355, 118, 62, 62, .5, -62, -62, hatch=False, shop="stub-top face")
    v.level(H + 7, only=("stub-top",), fasteners=False)
    v.circle(0, 0, B, fill=True, fc="#9BA0A8")
    holes(v, "stub-top", [j for j in js if j.name.startswith("Cap →")])
    v.circle(0, 0, t.LT_STUB_FLANGE_PCD / 2, ec=C_CL, ls=(0, (6, 3)))
    v.cl(-64, 0, 64, 0)
    s.text(386, 115, f"{N.FL_BOLTS} TAPPED on {fmt_dia(t.LT_STUB_FLANGE_PCD)} PCD  (1:2)\n(cap bolt threads in — no nut)", ha="center", fs=6.4)
    s.text(386, 106, f"{fmt_dia(2 * B)} h6 stub · circlip groove Ø72 × {t.LT_CIRCLIP_GROOVE_W} (90154A895) — LOWER\nshaft: each end (2 clips) · UPPER shaft: drum end only +\nM10 tapped beam end", ha="center", fs=6, color=C_DIM)
    b0 = H + t.LT_BRG_STANDOFF
    s.move(-345, 28)
    c = s.view(472, 72, 58, 84, 2.5, 22, b0 - 20)
    s.title(498, 163, "CIRCLIP DETAIL (5:2)\nDIN 471 IN SHAFT GROOVE", fs=7.6)
    c.cut(90, only=("stub-top", "circlip-top"))
    c.rect(B, b0, 7.5, 25, fc=D.ST, zorder=6)
    c.line([B, B], [b0 - 20, b0 + 14], color=C_CL, lw=0.7, ls="--", zorder=9)
    g = t.LT_CIRCLIP_GROOVE_W
    c.dv(465, b0 - g, b0, f"{g}mm\n(DIN 471)", ref=36, fs=6)
    c.lead(41, b0 - 1.2, 536.77, 106.11, "DIN 471 EXTERNAL CIRCLIP (McMaster 90154A895) —\nseated in the Ø72 × 2.65 shaft groove, projecting past the\nØ75 OD to retain the bearing inner race", fs=6)
    c.lead(B + 6, b0 + 5, 533, 128, "BEARING INNER\nRACE (end face\nbutts the circlip)", fs=6, color=C_DIM)
    c.lead(27, b0 - 12, 440, 90, f"SHAFT {fmt_dia(2 * B)} h6\n(groove Ø72)", fs=6, color=C_DIM)
    s.move()
    s.text(236, 150, "UPPER STUB:\n" + N.STUB_FAB.replace(" · ", "\n"), fs=6.4)
    s.notes(N.sheet6())
    return s


SHEETS = {1: sheet1, 2: sheet2, 3: sheet3, 4: sheet4, 5: sheet5, 6: sheet6}
