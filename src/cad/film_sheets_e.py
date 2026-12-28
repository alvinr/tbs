# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets_e.py — Sheets E1–E3: the whole plane on its rails, from above, from the pinhole, and in its tilt and swing poses."""
import math

import film_def as D
import tbs_constants as t
from film_base import Sheet, about
from film_plane_poses import MID_DEPTH
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

RAIL, FLAT, GREEN, AMBER, RED = "#5A3E00", "#1F5FA8", "#1E7D22", "#B07010", "#CC2222"
X0, X1, Z0, Z1 = t.FP_FRAME_X_L, t.FP_FRAME_X_R, t.FP_FRAME_Z0, t.FP_FRAME_Z1
CX, CZ, TAGS = (X0 + X1) / 2, (Z0 + Z1) / 2, tuple(D.CORNERS)
GREY = "#C9C9CE"


def frame_at(tilt, swing, yd=MID_DEPTH):
    """The frame's four corners in a pose: {tag: (x, yd, z)}."""
    M, p, q, _ = D.pose(tilt, swing)
    out = {}
    for tag in TAGS:
        e = ((X0 if tag[1] == "L" else X1) - CX, 0, (Z0 if tag[0] == "B" else Z1) - CZ)
        d = [sum(M[r][n] * e[n] for n in range(3)) for r in range(3)]
        out[tag] = (CX + p + d[0], yd + d[1], CZ + q + d[2])
    return out


def skates_at(tilt, swing, yd=MID_DEPTH):
    """Where each corner's carriage stands on its rail in a pose: {tag: (rail X, yd, ball Z)}."""
    d = D.pose(tilt, swing)[3]
    return {tag: (D.Corner(tag).cx, yd + d[tag][1], D.Corner(tag).jz + d[tag][2]) for tag in TAGS}


def pinhole(v, x, z):
    v.circle(x, z, 48, fill=True, fc="#CC6600", ec="#1A1A1A", lw=1.2, zorder=20, clip_on=False)
    v.circle(x, z, 16, fill=True, fc="white", ec="#1A1A1A", lw=0.8, zorder=21, clip_on=False)


def walls(v, a0, a1, b0, b1, w=30):
    """The container's four sides as a band round the interior."""
    for x, z, dx, dz in ((a0 - w, b0 - w, a1 - a0 + 2 * w, w), (a0 - w, b1, a1 - a0 + 2 * w, w), (a0 - w, b0, w, b1 - b0), (a1, b0, w, b1 - b0)):
        v.rect(x, z, dx, dz, fc=GREY, ec="#1A1A1A", lw=0.8, zorder=1, clip_on=False)


POSES = [("Flat  0°", 0, 0, FLAT, "-"), ("Tilt  20°", 20, 0, GREEN, (0, (5, 2))), ("Swing 14°", 0, 14, AMBER, (0, (6, 2, 1, 2))), ("Tilt+Swing (limited)", 14, 10, RED, (0, (1.2, 1.4)))]


def e1():
    P, J = D.build(muslin=False, yd=MID_DEPTH)
    s = Sheet("E1", "Plan view — 4-corner rail layout", "1:14 (mm)", P, J)
    s.title(279, 400, "PLAN VIEW  (TOP DOWN, LOOKING AT CONTAINER FLOOR)", fs=11)
    s.text(279, 398, "4 CORNER SLIDE-AND-CLAMP CARRIAGES (acetal skates on 6061 Al U-channel + UHMW-pad cross-slides, RIGID PLANE, COORDINATED PAIRS)  ·  TILT = CEILING vs FLOOR  ·  SWING = LEFT vs RIGHT", fs=6.6, ha="center")
    s.text(279, 393, "IN THIS VIEW: SWING IS VISIBLE AS DIAGONAL  ·  TILT IS HIDDEN (HEIGHT AXIS = INTO PAGE)", fs=6.6, ha="center")
    k, L, W = 1 / 14, t.C_LEN, t.C_WID
    v = s.view(74, 180, 480, 178, k, -60 - 200, -65, look="top")
    walls(v, 0, L, 0, W)
    v.see(skip=["wall-", "frame-fr-acm"], fasteners=False, lw=0.45)
    for n, (name, a, b, col, ls) in enumerate(POSES):
        F, K_ = frame_at(a, b), skates_at(a, b)
        for q in ("T", "B") if a else ("T",):
            v.line([F[q + "L"][0], F[q + "R"][0]], [F[q + "L"][1], F[q + "R"][1]], color=col, ls=ls, lw=2.0 if n == 0 else 1.5, zorder=12)
        for tag in TAGS:
            x, y, _ = K_[tag]
            v.circle(x, y, 42, fill=True, fc=col, ec="#1A1A1A", lw=0.6, alpha=0.6, zorder=13)
    yy = lambda q: v.y + (q - v.z0) * k
    xx = lambda q: v.x + (q - v.x0) * k
    v.dh(0, L, yy(W) + 14, f"INTERIOR LENGTH  {L:.0f}mm  (19 ft 4 in)", ref=W + 30)
    s.text(xx(L / 2), yy(W) + 8, "FAR WALL", fs=7, ha="center")
    s.text(xx(3400), yy(-30) - 3, "PINHOLE WALL  (20ft LONG SIDE)", fs=7, ha="center")
    pinhole(v, t.PH_X, 0)
    v.text(t.PH_X + 90, 110, f"PINHOLE  X={t.PH_X:g}mm  Ø{t.PH_D}mm", color="#CC6600", ha="left", fs=7)
    cl, cr = D.Corner("BL").cx, D.Corner("BR").cx
    c = dict(ref=-30, above=False)
    v.dh(0, cl, 164, f"{fmt_mm(cl)}\n(left end zone)", **c)
    v.dh(cl, cr, 164, f"RAIL SPAN  {fmt_mm(cr - cl)} between rail centers (frame {fmt_mm(t.FP_FRAME_W)})", **c)
    v.dh(cr, L, 164, f"{fmt_mm(L - cr)}\n(right end zone)", **c)
    v.dv(xx(125), t.FP_Y_MIN, t.FP_Y, f"{t.FP_Y - t.FP_Y_MIN}mm travel", ref=cl + 40)
    for tag, x, y, ha in (("TL", 70, W - 130, "center"), ("BL", 70, 130, "center"), ("TR", cr + 170, W - 130, "center"), ("BR", cr + 170, 130, "center")):
        v.text(x, y, tag, bold=True, fs=8)
    d = v.circle(t.DRUM_CX, t.DRUM_CY, t.DRUM_R, fill=True, fc="#F3EBD6", ec="#C8A860", ls="--", lw=1.1, zorder=2)
    d.set_clip_on(False)
    v.text(t.DRUM_CX, t.DRUM_CY, f"LIGHT-TRAP\nDRUM\n({fmt_dia(t.DRUM_D)})", color="#8A6A20", fs=7)
    # left column
    v.lead(cl - 12, 1950, 70, 332, "CEILING RAIL  (LEFT)", ha="right", color=RAIL)
    v.lead(cl - 12, 1700, 70, 322, "FLOOR RAIL  (LEFT),\nright below it", ha="right", color=RAIL)
    v.lead(cl - 12, 420, 70, 214, "LEFT RAIL — continuous in FILM MODE\n(drum offset out via panel bay,\nno drum gap); lifts out for\nTRANSPORT (Sheet E7)", ha="right", color=RAIL)
    v.lead(cl, skates_at(20, 0)["TL"][1], 70, 190, "TILT moves both rails\nat same end", ha="right", color=GREEN)
    v.lead(cl + 30, 60, 146, 212, "RAIL END SEATS at both walls\nRIGHT rails fixed wall-to-wall;\nLEFT rails = transport drop-in (Sheet E7)")
    v.lead(cr - 30, 60, 330, 204, "BR rail ends sit on the combined corner plates,\nshared with the right walkway beam")
    v.lead(cr + 15, 2050, 442, 342, "CEILING RAIL  (RIGHT)", color=RAIL)
    v.lead(cr + 15, 1850, 442, 330, "FLOOR RAIL  (RIGHT), right below it", color=RAIL)
    v.lead(cr + 40, skates_at(0, 14)["BR"][1], 442, 298, "SWING moves\nthis edge", color=AMBER)
    for n, (name, a, b, col, ls) in enumerate(POSES):
        v.text(cr + 200, 1400 - 150 * n, name, color=col, ha="left", fs=7.4)
        x = 40 + n * 130
        s.ax.plot([x, x + 24], [132, 132], color=col, ls=ls, lw=2)
        s.text(x + 28, 137, f"{name}\n  tilt={a}°  swing={b}°", color=col, fs=7)
    s.text(12, 146, "LEGEND  (each pose about the plane's center at mid-rail; a tilted plane shows two edges, top and bottom)", bold=True, fs=7.4)
    s.text(40, 122, f"ALU FRAME HEIGHT {fmt_mm(t.FP_FRAME_H)}  (into page — REF)", color=FLAT, fs=7)
    return s


def e2():
    P, J = D.build(yd=MID_DEPTH)
    s = Sheet("E2", "System elevation — four-corner frame front elevation", "1:14 (mm)", P, J)
    s.title(279, 400, "SYSTEM ELEVATION, TO SCALE  (FRONT — LOOKING FROM PINHOLE SIDE)", fs=11)
    s.text(279, 398, "4 CORNER ACETAL SKATES (4-wheel on 6061 Al U-channel, COORDINATED PAIRS)  ·  RAIL BRAKE (BL, BR, TR) + ROD END + X-Z UHMW-PAD CROSS-SLIDES AT EACH CORNER", fs=6.6, ha="center")
    k, L, H = 1 / 14, t.C_LEN, t.C_HGT
    v = s.view(64, 196, 432, 180, k, -70, -65, look="far")
    walls(v, 0, L, 0, H)
    v.see(skip=["wall-"], fasteners=False, lw=0.45)
    yy = lambda q: v.y + (q - v.z0) * k
    xx = lambda q: v.x + (q - v.x0) * k
    s.text(xx(L / 2), yy(H) + 7, "CONTAINER CEILING", fs=6.6, ha="center")
    s.text(xx(L / 2), yy(-30) - 2, "CONTAINER FLOOR", fs=6.6, ha="center")
    for n in range(4):
        x = X0 + D.STRIP_W * n
        if n:
            v.line([x, x], [Z0 + 30, Z1 - 30], ls=(0, (5, 3)), color="#6A8AA8", lw=1.0, zorder=14)
    v.rect(t.FP_IMAGE_X_L, t.FP_IMAGE_Z_LO, t.FP_IMAGE_W, t.FP_IMAGE_H, fc="none", ec=RED, ls="--", lw=0.8, zorder=13)
    f = dict(bg=True)
    v.text(CX, 1500, f"BACKING: 4× vertical {t.DIBOND_T}mm black Dibond ACM strips (3× {D.STRIP_W}mm + 1× {fmt_mm(t.FP_FRAME_W - 3 * D.STRIP_W)}) — butt seams (×3), splice-batten behind", fs=6.8, **f)
    v.text(CX, 1640, f"MUSLIN (dashed) held by {t.MAG_N_TOTAL}× {fmt_dia(t.MAG_D)} encased magnet @ {t.MAG_SPACING}mm on all four edges (receptive strip on the ACM) — Sheet E9", fs=6.8, color=RED, **f)
    v.text(CX, 1290, "FILM PLANE FRAME", fs=11, bold=True, color=FLAT, **f)
    v.text(CX, 1180, f"{fmt_num(t.FP_FRAME_W)}mm wide  ×  {fmt_mm(t.FP_FRAME_H)} tall", fs=8.6, color=FLAT, **f)
    v.text(CX, 1080, "ROD END + X-Z cross-slides each corner", fs=8, color=GREEN, **f)
    v.text(CX + 500, 700, "CORNER JOINT (typ. 4): 45° miter, TIG fillet both legs\n— fabrication detail on Sheet F8 (frame weldment)", fs=6.8, color=FLAT, **f)
    c = {q: D.Corner(q) for q in TAGS}
    w = dict(bbox=dict(fc="white", ec="none", pad=1))
    v.lead(c["TL"].jx, c["TL"].jz, 120, 330, "ROD END — McMaster 6960T25 (behind the frame)\n(bolt = tilt, ball ±32.5° = swing)", color=GREEN, relpos=(0, 0.5), **w)
    v.lead(c["TL"].cx + 10, c["TL"].zb + 10, 120, 346, "DEPTH RAIL — 3×1.5 6061 Al U-channel\nwall-to-wall (runs into page)\nacetal skate + rail brake", color=RAIL, **w)
    v.lead(c["BL"].cx, c["BL"].zb - 5, 130, 232, "RAIL END SEATS — RIGHT rails fixed wall-to-wall;\nLEFT rails = transport drop-in (Sheet E7)", **w)
    for tag, y, name, brake in (("TL", 384, "CEIL RAIL — LEFT", None), ("BL", 186, "FLOOR RAIL — LEFT", "TOGGLE BRAKE C"), ("TR", 384, "CEIL RAIL — RIGHT", "KNOB BRAKE B"), ("BR", 186, "FLOOR RAIL — RIGHT", "TOGGLE BRAKE D")):
        q, left = c[tag], tag[1] == "L"
        v.lead(q.cx, q.zt if tag[0] == "T" else q.zb, 58 if left else 440, y, name, ha="right" if left else "left", color=RAIL)
        v.text(q.wo - q.cin * (170 if tag == "BR" else 130), q.zc, tag, fs=9, bold=True, color=GREEN)
        if brake:
            v.lead(q.brake_x, q.zt + 22, 58 if left else 420, 262 if left else yy(q.zt + (0 if tag == "TR" else 330)), brake, ha="right" if left else "left")
    v.lead(c["TR"].wi - 5, c["TR"].zb + 3, 420, 322, "3×1.5 6061 Al U-CHANNEL RAIL\n(into page)", color=RAIL, relpos=(0, 0.5))
    v.lead(c["TR"].cx, c["TR"].zc - 10, 420, 342, "acetal SKATE\n(4-wheel, depth,\nper corner)", color=GREEN)
    v.lead(X1 - 2, 1250, 420, 296, '2"×2"×1/8"\n6061 Al ANGLE\n(welded frame)', color=FLAT)
    v.dh(0, L, 162, f"INTERIOR LENGTH  {L:.0f}mm", ref=-30, above=False)
    v.dh(0, c["BL"].cx, 174, fmt_mm(c["BL"].cx), ref=-30, above=False)
    v.dh(X0, X1, 174, f"ALU FRAME WIDTH  {fmt_mm(t.FP_FRAME_W)}  (rail span {fmt_mm(c['BR'].cx - c['BL'].cx)} between rail centers)", ref=Z0, above=False)
    v.dh(c["BR"].cx, L, 174, fmt_mm(L - c["BR"].cx), ref=-30, above=False)
    v.dv(36, 0, H, f"INTERIOR HEIGHT {fmt_mm(H)}", ref=-30)
    v.dv(512, Z0, Z1, f"ALU FRAME HEIGHT {fmt_mm(t.FP_FRAME_H)}", ref=X1, right=True)
    corners4(s, P, J)
    return s


def corners4(s, P, J):
    """The four corners enlarged: what the elevation is too small to show."""
    s.title(279, 144, "THE FOUR CORNERS, SAME VIEW, beyond a cut across the rails  (1:7)")
    k = 1 / 7
    for n, tag in enumerate(("TL", "BL", "TR", "BR")):
        c = D.Corner(tag)
        w, h = 116, 74
        cx, cz = c.wo + c.cin * 330, c.zc + c.sz * 100
        v = about(s, 20 + n * 132, 62, w, h, k, cx, cz)
        v.see([tag + "-", "frame-fr-"], ["frame-fr-acm", "frame-fr-strip", "frame-fr-muslin", "frame-fr-magnet", "frame-fr-knob"], fasteners=True, past=MID_DEPTH - 250)
        note = {"TL": "TL — no brake", "BL": "BL — toggle brake C", "TR": "TR — star-knob brake B", "BR": "BR — toggle brake D"}[tag]
        s.text(20 + n * 132 + w / 2, 60, note, fs=7, ha="center", bold=True)


def arc(v, x, z, r, a0, a1, color, text):
    pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * n / 30)), z + r * math.sin(math.radians(a0 + (a1 - a0) * n / 30))) for n in range(31)]
    v.line([p[0] for p in pts], [p[1] for p in pts], color=color, lw=1.0, zorder=22)
    v.text(*pts[18], text, color=color, bg=True, fs=7)


def e3():
    P, J = D.build(("BL", "TL"), muslin=False, yd=MID_DEPTH)
    s = Sheet("E3", "Tilt elevation & Swing cross-section", "A 1:10 · B 1:34 (mm)", P, J)
    s.title(279, 404, "TILT ELEVATION (left)  &  SWING CROSS-SECTION (right)", fs=11)
    k, H, W, mid = 1 / 10, t.C_HGT, t.C_WID, MID_DEPTH
    s.title(12, 386, "VIEW A — SIDE ELEVATION  (TILT)", ha="left")
    s.text(12, 385, "Section through centerline, toward the left corners · vertical bridge = Z cross-slide (304 flat bar + UHMW pads; gib preload holds\ngravity, absorbs tilt foreshorten) · slide-and-clamp, moved in coordinated pairs (rigid plane)", fs=6.4)
    v = s.view(62, 98, 246, 250, k, -50, -60, look="left")
    walls(v, 0, W, 0, H)
    v.see(["BL-", "TL-", "frame-fr-left"], fasteners=False, lw=0.45)
    tilts = [("Flat  0°", 0, FLAT, "-"), ("Tilt 20°", 20, GREEN, (0, (5, 2))), ("Tilt 40°", 40, RED, (0, (1.2, 1.4)))]
    for name, a, col, ls in tilts:
        F, K_ = frame_at(a, 0), skates_at(a, 0)
        v.line([F["TL"][1], F["BL"][1]], [F["TL"][2], F["BL"][2]], color=col, ls=ls, lw=2.2, zorder=15)
        for tag in ("TL", "BL"):
            c, (_, y, z) = D.Corner(tag), K_[tag]
            if a:
                v.line([y, y], [c.zc, z], color=col, lw=1.3, zorder=14)
            v.rect(y - 40, c.zc - 26, 80, 52, fc=col, ec=col, alpha=0.45, zorder=16)
            if a:
                v.text(y, c.zc, tag[0], fs=7, bold=True, color=col, bg=True)
    arc(v, mid, CZ, 380, 90, 110, GREEN, "20°")
    arc(v, mid, CZ, 560, 90, 130, RED, "40°")
    f = lambda a: frame_at(a, 0)["TL"]
    v.text(f(40)[1] - 30, f(40)[2] - 40, "Tilt 40°", color=RED, ha="right", fs=7.4, bg=True)
    v.text(f(20)[1] - 30, f(20)[2] - 130, "Tilt 20°", color=GREEN, ha="right", fs=7.4, bg=True)
    v.text(mid + 40, Z1 - 480, "Flat  0°", color=FLAT, ha="left", fs=7.4, bg=True)
    yy = lambda q: v.y + (q - v.z0) * k
    pinhole(v, 0, t.PH_H)
    v.text(70, t.PH_H, f"PINHOLE\nØ{t.PH_D}mm", color="#CC6600", ha="left", fs=7)
    v.text(W / 4 - 40, 620, f"FLAT shown at mid-rail (axis tilt)\nback-focus {t.FP_Y_MIN}–{t.FP_Y}mm\nmax f = {fmt_mm(t.FP_F_MAX)} at the far rail limit", color=FLAT, fs=6.6)
    v.ax.annotate("", xy=(0, 480), xytext=(mid, 480), arrowprops=dict(arrowstyle="<|-|>", color=FLAT, lw=1.0), zorder=20)
    s.text(48, yy(700), "PINHOLE\nWALL", fs=7, ha="center")
    s.text(312, yy(H / 2), "FAR\nWALL", fs=7, ha="center")
    v.dh(0, W, 358, f"INTERIOR WIDTH (OPTICAL AXIS)  {fmt_mm(W)}", ref=H + 30)
    v.dv(334, 0, H, f"INTERIOR HEIGHT\n{fmt_mm(H)}", ref=W + 30, right=True)
    v.dh(0, t.FP_Y_MIN, 92, fmt_mm(t.FP_Y_MIN), ref=-30, above=False)
    v.dh(t.FP_Y, W, 92, fmt_mm(W - t.FP_Y), ref=-30, above=False)
    v.dh(t.FP_Y_MIN, t.FP_Y, 78, f"RAIL TRAVEL  {fmt_mm(t.FP_Y - t.FP_Y_MIN)}", ref=-30, above=False)
    zt, zb = D.Corner("TL").zt, D.Corner("BL").zb
    v.lead(1500, zt - 12, 356, 344, "CEILING DEPTH RAIL  3×1.5 6061 Al U-channel + acetal skate  ×2\n(TL  +  TR — roll, TR knob brake, moved as a pair)", color=RAIL)
    v.lead(1900, zb + 10, 356, 118, "FLOOR DEPTH RAIL  3×1.5 6061 Al U-channel + acetal skate  ×2\n(BL  +  BR — roll, toggle rail brakes, moved as a pair)", color=RAIL)
    v.lead(W - 30, zb - 15, 356, 100, "RAIL END SEATS at both walls: RIGHT rail fixed\nwall-to-wall; LEFT rail = transport drop-in (Sheet E7)")
    # B: the ceiling rails from above, through swing
    P, J = D.build(("TL", "TR"), muslin=False, yd=mid)
    s.show(P, J)
    k, L = 1 / 34, t.C_LEN
    s.title(356, 306, "VIEW B — CEILING CROSS-SECTION  (SWING)", ha="left")
    s.text(356, 305, "Section at ceiling height · horizontal bridge = X cross-slide (304 flat bar +\nUHMW pads; floats then lever-locks, absorbs swing foreshorten)\n· left/right slide-and-clamp as pairs (rigid single-axis swing)", fs=6.4)
    v = s.view(366, 176, 178, 74, k, -45, -65, look="top")
    walls(v, 0, L, 0, W)
    v.see(["TL-", "TR-", "frame-fr-top"], fasteners=False, lw=0.35)
    for name, a, col, ls in (("Flat  0°", 0, FLAT, "-"), ("Swing 14°", 14, AMBER, (0, (6, 2, 1, 2))), ("Swing 28°", 28, RED, (0, (1.2, 1.4)))):
        F, K_ = frame_at(0, a), skates_at(0, a)
        v.line([F["TL"][0], F["TR"][0]], [F["TL"][1], F["TR"][1]], color=col, ls=ls, lw=1.8, zorder=15)
        for tag in ("TL", "TR"):
            x, y, _ = K_[tag]
            v.line([x, F[tag][0]], [y, F[tag][1]], color=col, lw=1.0, zorder=14)
            v.rect(x - 38, y - 44, 76, 88, fc=col, ec=col, alpha=0.5, zorder=16)
        v.text(D.Corner("TR").cx + 110, K_["TR"][1], name, color=col, ha="left", fs=6.8)
    arc(v, CX, mid, 700, 0, 14, AMBER, "14°")
    arc(v, CX, mid, 1050, 0, 28, RED, "28°")
    pinhole(v, t.PH_X, 0)
    v.dh(0, L, 262, f"INTERIOR LENGTH  {L:.0f}mm", ref=W + 30)
    v.dv(550, 0, W, f"OPTICAL AXIS  {fmt_mm(W)}", ref=L + 30, right=True)
    v.dv(360, t.FP_Y_MIN, t.FP_Y, f"RAIL TRAVEL  {fmt_mm(t.FP_Y - t.FP_Y_MIN)}", ref=100)
    s.text(455, 256, "FAR WALL", fs=6.6, ha="center")
    s.text(455, 174, "PINHOLE WALL", fs=6.6, ha="center")
    v.lead(D.Corner("TL").cx, 300, 380, 160, "CEIL RAIL LEFT", color=RAIL)
    v.lead(D.Corner("TR").cx, 300, 500, 160, "CEIL RAIL RIGHT", color=RAIL)
    return s
