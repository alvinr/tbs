# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_b.py — Sheets 3 to 5: the right cantilever rectangle and the left floor legs."""
import spray_tray_def as TR
import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from sheet import W
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock
from walkway_base import GREEN, RED, WELD_C, WW, Sheet, about, arrow, container_floor, floor_beam, grate, grate_cut, spray_beam, subset, tray
from walkway_load import crank_pieces

FRAME, PLATE = "#4A5058", "#4F6072"
BOX = dict(bbox=dict(fc="none", ec="none", pad=1))


def sheet3():
    P, J = subset("deck-right", "rb-", "rc-", "arm-", "cj-", "w8-", "BR-", P=(q := D.build())[0], J=q[1])
    s = Sheet(3, "Detail A — right walkway cantilever support (IBC end)", "PLAN 1:7.5 · DETAIL G 1:3", P, J)
    k = 1 / 7.5
    x0, y0 = 118, 98
    v = s.view(x0, y0, 1130 * k, (t.C_WID + 90) * k, k, t.RWK_X_L - 60, -45, look="top")
    X, Z = (lambda q: x0 + (q - t.RWK_X_L + 60) * k), (lambda q: y0 + (q + 45) * k)
    xl, xr, w, up, rail = t.RWK_X_L, t.RWK_X_R, D.BW, t.RWK_X_UP, t.RAIL_X_R
    v.rect(t.IBC_COL_X, 0, t.IBC_W, t.C_WID, fc="#FFFAF0", ec="#B08040", lw=1, ls="--", zorder=0.6)
    v.text(t.IBC_COL_X + 230, t.C_WID / 2 + 560, "IBC 2×2 STACK\n(GHOST)", fs=8, color="#B08040", bold=True)
    for yd in (0, t.C_WID):
        v.line([xl - 60, xl + 1070], [yd, yd], lw=2.2, zorder=14)
    for side in ("deck-right-near", "deck-right-center", "deck-right-far"):
        grate(v, side, alpha=0.35, lw=0.4, zorder=1)
    v.see(skip=["deck", "w8-"])
    for y0_, y1_ in ((t.CORRIDOR_YD_NEAR, t.CORRIDOR_YD_NEAR + t.IBC_FRAME_RHS), (t.CORRIDOR_YD_FAR - t.IBC_FRAME_RHS, t.CORRIDOR_YD_FAR)):
        v.rect(up, y0_, t.IBC_FRAME_RHS, y1_ - y0_, fc="#C9A06A", lw=0.8, alpha=0.45, zorder=5)
    red = dict(fc="none", ec=RED, lw=1.1, ls=(0, (3, 2)), zorder=16)
    sx0, sx1 = t.RWK_GRATE_SLOT_X
    for a, b in t.RWK_GRATE_SLOT_YDS:
        v.rect(sx0, a, sx1 - sx0, b - a, **red)
    v.poly(t.RWK_OPEN_OUTLINE, **red)
    (cx0, cx1), (cy0, cy1) = t.RWK_COVER_X, t.RWK_COVER_YD
    v.rect(cx0, cy0, cx1 - cx0, cy1 - cy0, fc="none", ec="#2060A0", lw=1.1, zorder=16.5)
    v.rect(xl, t.RWK_CRANK_N0, t.RWK_CRANK_DX, t.RWK_CRANK_N1 - t.RWK_CRANK_N0, **red)
    v.ax.plot([xl + t.RWK_CRANK_DX / 2], [(t.RWK_CRANK_N0 + t.RWK_CRANK_N1) / 2], marker="v", color=RED, ms=8, zorder=17)
    yn, yf = (y + t.RWK_ARM_W / 2 for y in D.ARM_YDS)
    for y in (yn, yf):
        v.line([xl, xr], [y, y], lw=1, ls=(0, (4, 2)), zorder=16)
    bay0, bay1 = D.OUTER[0][1], D.OUTER[1][0]
    v.line([xr - w / 2] * 2, [bay0, bay1], color=RED, lw=1.2, ls=(0, (2, 2)), zorder=16)
    v.cl(rail, 0, rail, t.C_WID)
    v.text(rail + 28, t.C_WID * 0.8, "BOTTOM FILM RAIL (BR)", fs=6.2, color="#2060A0", rotation=90)
    v.text(xl + 900, -22, "NEAR WALL", fs=6.4)
    v.text(xl + 900, t.C_WID + 24, "FAR WALL", fs=6.4)
    # callouts, left column then right
    c = dict(ha="left", fs=6.2, relpos=(1, 0.5), **BOX)
    v.lead((xl + xr) / 2, D.END_YDS[1] + w / 2, 12, Z(2330), f"END BEAM (×2) — closes the\nrectangle · WW5 corners · {WW['WW5']}", color=FRAME, **c)
    v.lead(xl + w / 2, 2180, 12, Z(2150), f"LONG BEAM\n{N.RWK_TUBE} tube (inner cranked\nat the rod slot, 5 pieces; outer\nin 2 runs, X={xl}/{xr})", color=FRAME, **c)
    v.lead(xl + t.RWK_CRANK_DX / 2, t.RWK_CRANK_N0 + 6, 12, Z(1790), f"MUSLIN ROD DROPS HERE\n(inner beam CRANKED out {fmt_mm(t.RWK_CRANK_DX)}\nto clear the full notch —\n{fmt_num(t.RWK_CRANK_DEG)}° ramps either side of the\njog, mitered + welded: DETAIL G)", color=RED, **c)
    v.lead(xl + 130, yf - 8, 12, Z(1420), "CENTER CANTILEVER ARM (×2)\n2×1in solid flat bar off the IBC\ncorridor uprights", color=FRAME, **c)
    v.lead(xl + 120, yn, 12, Z(1000), "GRATE IN 3 SECTIONS\n(split at the arm centers;\ncenter section bridges the\nopen corridor bay)", **c)
    v.lead(D.CLEAT_X0, 12, 12, Z(270), f"WALL CLEAT (left corners;\ndetail on Sheet 10)\nback-plate + ext. plate + shelf,\n{t.RWK_CLEAT_WALL_BOLTS}× M12 through-bolts\nWF3 bolts · WW8 welds · {WW['WW8']}", color=PLATE, **c)
    c = dict(ha="left", fs=6.2, relpos=(0, 0.5), **BOX)
    px = X(4790)
    v.lead(xr - w / 2, yf + 10, px, Z(1560), "HALF-LAP JOINT\n(arm + long beam\ncross-halved, flush top)", **c)
    v.lead(xr - w / 2, (bay0 + bay1) / 2, px, Z(1180), f"OUTER BEAM OMITTED HERE\n(~{fmt_mm(round(bay1 - bay0))} open corridor bay\nbetween the arms — ribbon\npipes cross in the clear)", color=RED, **c)
    seat = t.RWK_DECK_SEAT_YD1 - bay0
    v.lead(xr - 8, t.RWK_DECK_SEAT_YD1 - 10, px, Z(1010), f"DECK SEAT\n{fmt_mm(round(seat))} of the beam tube,\nwelded to the arm (WW11)", color=FRAME, **c)
    v.lead(cx1, cy0 + 15, px, Z(830), f"PIPE OPENING under a\n{fmt_num(cx1 - cx0)} × {fmt_mm(cy1 - cy0)} stainless cover:\nthe 4 lanes step over the arm\n(Sheet 9, DETAIL H)", color=RED, **c)
    slot = t.RWK_GRATE_SLOT_YDS[0]
    v.lead(sx1, slot[1] - 4, px, Z(430), f"RIBBON PIPE SLOT\n{fmt_mm(sx1 - sx0)} (X) × {fmt_mm(slot[1] - slot[0])} (Yd): the lanes\nturn at the pinhole wall", color=RED, **c)
    v.lead(rail + 20, D.PLATE_T, px, Z(230), f"COMBINED CORNER PLATE\n(right corners) shared with the\nBR film rail — {fmt_in(D.PLATE_T)}, {t.FP_BR_PLATE_WALL_BOLTS}× M12,\npermanently bolted\nWF3 bolts · WW9 welds · {WW['WW9']}", color=PLATE, **c)
    # sizes
    v.dh(xl, xr, y0 - 6, fmt_mm(t.WALKWAY_RIGHT_W), ref=0, above=False)
    ends = D.crank_ends()
    ys = [ends[0][0][1], ends[1][0][1], ends[3][2][1], ends[4][2][1]]
    for a, b in zip(ys, ys[1:]):
        v.dv(X(xl - 35), a, b, fmt_mm(b - a), right=False, ref=xl, lbl_bg=True)
    for a, b in D.OUTER:
        v.dv(X(xl + 1000), a, b, f"{fmt_mm(b - a)} OUTER RUN", right=False, ref=xr)
    v.dv(X(xl + 1060), 0, t.C_WID, fmt_mm(t.C_WID), right=False)
    # DETAIL G
    kg, gx, gy = 1 / 3, 340, 150
    cy = (t.RWK_CRANK_N0 + t.RWK_CRANK_N1) / 2
    g = about(s, gx, gy, 150, 205, kg, xl + 90, cy, "DETAIL G — CRANKED INNER BEAM, MITERED + WELDED", "top", shop="cranked beam")
    g.see(["rb-in", "rb-w10"], fasteners=False)
    g.rect(xl, t.RWK_CRANK_N0, t.RWK_CRANK_DX, t.RWK_CRANK_N1 - t.RWK_CRANK_N0, **red)
    g.text(xl + t.RWK_CRANK_DX / 2, cy, "ROD\nSLOT", fs=6.6, color=RED)
    crank = t.rwk_crank_corners(xl)
    for a, b in crank:
        g.line([a[0], b[0]], [a[1], b[1]], color=WELD_C, lw=2.6, zorder=12)
    (_, l0, s0), (_, _, s1), (_, l2, s2), (_, _, s3), (_, l4, s4) = crank_pieces()
    mid = lambda i, j: tuple((p + q) / 2 for p, q in zip(crank[i][j], crank[i + 1][j]))
    c = dict(fs=6.4, **BOX)
    mitre = f"parallel {fmt_num(t.RWK_CRANK_MITER_DEG)}° cuts"
    g.lead(xl, cy + 285, gx - 2, gy + 197, f"FAR RUN: LONG PT {fmt_mm(round(l4))},\nSHORT PT {fmt_mm(round(s4))}", ha="right", relpos=(1, 0.5), **c)
    g.lead(xl, cy - 285, gx - 2, gy + 10, f"NEAR RUN: LONG PT {fmt_mm(round(l0))},\nSHORT PT {fmt_mm(round(s0))}", ha="right", relpos=(1, 0.5), **c)
    g.lead(*mid(2, 1), gx + 130, gy + 165, f"RAMP-IN {fmt_mm(round(s3))} each edge,\n{mitre}", relpos=(0, 0.5), **c)
    g.lead(*mid(1, 1), gx + 130, gy + 103, f"JOG: LONG PT {fmt_mm(round(l2))},\nSHORT PT {fmt_mm(round(s2))}", relpos=(0, 0.5), **c)
    g.lead(*mid(0, 1), gx + 130, gy + 45, f"RAMP-OUT {fmt_mm(round(s1))} each edge,\n{mitre}", relpos=(0, 0.5), **c)
    g.lead(*[(p + q) / 2 for p, q in zip(*crank[1])], gx + 28, gy + 62, f"WW10 (×4) · {WW['WW10'].split(' (')[0]}\nBUTT {fmt_num(t.RWK_CRANK_MITER_DEG)}° MITER OFF\nSQUARE, EVERY CUT\n({fmt_num(t.RWK_CRANK_DEG)}° BENDS)", ha="right", relpos=(1, 0.5), color=WELD_C, **c)
    s.notes(N.w3())
    return s


SWEEP = "#CC4422"
LEG_YD = t.LEFT_WK_CANT_LEG_YDS


def sheet4():
    """Detail D, the floor-leg bracket at its tightest leg, over Detail B, the joint with the near walkway and the panel's sweep over it."""
    s = Sheet(4, "Detail D — left floor-leg cantilever bracket (plates: Sheet 10) · Detail B — butt joint and panel clearance", "1:1.4 AND 1:3 · SECTIONS LOOKING ALONG Yd",
              *left_section(N.LEG_WORST_YD, 0, t.LEFT_WK_CANT_STD_REACH + 110, "deck-left", "lc5", "sub-left"), size=(W, 500))
    leg_bracket(s)
    s.parts, s.js = left_section(N.SEC4, -60, 1070, "deck-left", "deck-near-lift", "lc1", "sub-left", "cn1")
    s.by = {p.key: p for p in s.parts}
    butt_joint(s)
    s.notes(N.w4d(), N.w4b())
    return s


def left_section(yd, x0, x1, *keys):
    """→ (parts, joints) of the left walkway cut on Yd = yd, with the tray, the spray beam, the floor and its cross-member."""
    P, J = subset(*keys, P=(q := D.build())[0], J=q[1])
    return P + tray() + spray_beam(yd) + [container_floor(x0, x1, yd, [j.at[:2] for j in J if j.name.startswith("Foot")]), floor_beam(yd)], J


def leg_bracket(s):
    yd, DEEP = N.LEG_WORST_YD, 92                                  # down to the floor screw's point
    std, legx, gz, top, az = t.LEFT_WK_CANT_STD_REACH, t.LEFT_WK_CANT_LEG_X, D.GZ, D.TOP, D.AZ
    XW = std + 110
    k, x0, y0 = 1 / 1.4, 32, 268
    v = s.view(x0, y0, XW * k, (DEEP + 189) * k, k, 0, -DEEP, look="far")
    X, Z = (lambda q: x0 + q * k), (lambda q: y0 + (q + DEEP) * k)
    s.title(x0 + XW * k / 2, y0 + (DEEP + 189) * k + 3, f"DETAIL D — FLOOR-LEG CANTILEVER BRACKET (section at the Yd{yd} bracket, looking along Yd, 1:1.4)")
    floor = lambda x: TR.floor(x, yd)
    v.poly([(t.PROC_TRAY_X_L, floor(0) + 15), (XW, floor(0) + 15), (XW, floor(XW)), (t.PROC_TRAY_X_L, floor(0))], fc="#BFE0F0", ec="none", alpha=0.6, zorder=3)
    v.see(["cl-"], fasteners=False, faint=True)
    v.cut(yd, skip=["deck", "cl-"], pull=40)
    grate_cut(v, t.WALKWAY_LEFT_X, std, color=D.LIFT)
    foot, fx0, fl = D.FOOT_TOP, D.FX0, D.FOOT_L
    c = dict(fs=6.6, **BOX)
    v.lead(legx - 26, 70, X(18), Z(158), f"{N.POST} STEEL SHS POST\n(on the foot plate, outside tray)\nWW7 post→foot · {WW['WW7'].replace(', ', ',\n')}", relpos=(0.8, 0), **c)
    v.lead(278, az + 24, X(222), Z(166), f"CANTILEVER ARM {N.LEG_TUBE}\n(top Z{fmt_num(gz)}, {fmt_in(t.WALKWAY_BRACKET_ARM_H)} deep); punch-out arms\nEXTEND to X{fmt_num(t.LEFT_WK_CANT_WIDE_REACH)} on a {fmt_in(t.LEFT_WK_CANT_ARM_W_WIDE)[:-2]}×{fmt_in(t.WALKWAY_BRACKET_ARM_H)[:-2]}\nWW6 arm→post · {WW['WW6'].replace(', ', ',\n').replace('; ', ';\n')}", relpos=(0.7, 0), **c)
    v.lead(legx - 12, gz - 2, X(196), Z(132), f"{N.CAP} TOP PLATE, let in flush\nWW13 · {WW['WW13'].replace(', ', ',\n')}", ha="right", relpos=(1, 0), **c)
    v.lead(420, top, X(395), Z(168), f"{fmt_mm(D.GT)} GRATE (lift-out)", relpos=(0.4, 0), **c)
    arrow(v, std - 20, top + 4, std - 20, top + 34, color=GREEN, lw=2.4)
    v.text(std - 14, top + 20, "LIFTS OUT", fs=6.4, color=GREEN, ha="left")
    rim = t.tray_rim_top_z(0, yd)
    v.lead(t.PROC_TRAY_X_L + 1, rim - 4, X(292), Z(101), f"PROCESSING TRAY RIM — top Z{fmt_num(rim)} on the raised pan,\n{fmt_mm(N.SOFFIT_RIM_LEG)} under the arm soffit", relpos=(0, 0.8), **c)
    v.lead(XW - 6, t.spray_beam_top_z(0, yd) - 1, X(XW - 40), Z(140), f"SPRAY BAR ({fmt_in(t.SPRAY_BAR_BEAM_W)} SQ SS)\n(rides the sloped floor;\nruns along X)", relpos=(0.6, 0), **c)
    v.dv(X(std + 12), t.spray_beam_top_z(0, yd), az, "", ref=std - 5, color=GREEN)
    v.text(std + 20, az + 5, f"SPRAY-BAR CLEARANCE {fmt_mm(N.SOFFIT_BEAM_LEG)} ABOVE\nTHE BAR (Yd{yd}, worst bracket)", fs=6.2, color=GREEN, bold=True, ha="left")
    v.lead(fx0 + t.LEFT_WK_CANT_FOOT_BOLT_DX[0], -t.FLOOR_RELIEF_DEPTH + 1, X(4), y0 - 6, f"WF4b M12×{t.FLOOR_BOLT_L} into the plate's tapped hole;\n{fmt_dia(t.FLOOR_RELIEF_D)} × {fmt_mm(t.FLOOR_RELIEF_DEPTH)} RELIEF in the ply under each", relpos=(0.6, 1), va="top", **c)
    beam = t.FLOOR_PLATE_MEMBER_X
    v.lead(beam + 2, -70, X(104), y0 - 6, f"WF4a · #14×3½in SELF-DRILLING SCREWS (×{len(t.LEFT_SUBPLATE_SCREW_YDS)}, Sheet 5) into a floor\nCROSS-MEMBER, ASSUMED at X{beam}: its real place is set, and\nthe plate drilled, after the container is bought", relpos=(0, 0.8), va="top", **c)
    v.dh(0, beam, y0 - 1, fmt_mm(beam), above=False, ref=0)
    v.lead(D.LX - D.LP / 2 - 40, foot + 44, X(62), Z(100), f"RIB {fmt_in(D.RIB_T)}, {fmt_num(D.RIB_L)} × {fmt_mm(D.RIB_H)}\nWW12 · {WW['WW12']}", ha="right", relpos=(1, 0.5), **c)
    v.text(4, D.SUB_T + 7, "← CARGO-DOOR SILL", fs=5.8, ha="left", color=t.C_DIM)
    v.lead(t.PROC_TRAY_X_L, 4, X(330), y0 - 6, "SUB-PLATE BUTTS THE TRAY", relpos=(0, 0.8), va="top", **c)
    v.dv(X(40), 0, gz, fmt_mm(gz), right=False, ref=(8, legx - 25))
    v.dv(X(legx), foot, gz, f"{fmt_mm(gz - foot)} POST", right=False)
    v.dh(legx, std, Z(az - 14), f"{fmt_mm(std - legx)} reach (post CL)", ref=az)
    v.dh(fx0, fx0 + fl, y0 - 1, f"{fmt_mm(fl)} FOOT", above=False, ref=0, lbl_bg=True)


def butt_joint(s):
    yd = N.SEC4
    k, x0, y0 = 1 / 3, 108, 122
    v = s.view(x0, y0, 1045 * k, 330 * k, k, -40, -42, look="far")
    s.title(x0 + 1045 * k / 2, y0 + 330 * k + 1, f"DETAIL B — BUTT JOINT AND PANEL CLEARANCE (section at Yd{fmt_num(yd)}, looking along Yd, 1:3)")
    X = lambda q: x0 + (q + 40) * k
    tip, gz, top, reach, gap = D.X_END, D.GZ, D.TOP, 1000, t.PANEL_FLOOR_GAP
    v.rect(0, gap, reach, 34, fc="#FBE9E4", ec=SWEEP, lw=1.6, ls="--", zorder=3)
    v.line([0, reach], [gap, gap], color=SWEEP, lw=2.4, ls="--", zorder=8)
    v.text(reach / 2, gap + 17, f"PANEL SWING SWEEP (rides Z={fmt_mm(gap)} over the Z{fmt_num(t.RWK_GRATE_Z)} brackets)", fs=7, color=SWEEP, bold=True)
    v.see(["cl-"], fasteners=False, faint=True)
    v.see(["lc1-rib"], fasteners=False)
    v.cut(yd, skip=["deck", "cl-", "lc1-w-rib"], pull=40)
    grate_cut(v, t.WALKWAY_LEFT_X, tip, color=D.LIFT)
    grate_cut(v, tip, t.WALKWAY_NEAR_LIFTOUT_X_R, base=tip, color=D.LIFT)
    v.line([tip, tip], [-22, top + 30], lw=2, ls=(0, (5, 3)), zorder=14)
    v.line([tip - 60, tip], [gz, gz], color=WELD_C, lw=3, zorder=14)
    v.line([reach, reach], [0, gap], color=SWEEP, lw=0.7, ls=":", zorder=3)
    b = dict(fs=6.4, **BOX)
    v.text((t.WALKWAY_LEFT_X + tip) / 2, top + 13, f"LEFT WALKWAY GRATING ({fmt_mm(D.GT)}) — REMOVABLE LIFT-OUT", fs=6.6, bold=True, color="#206020")
    v.text((tip + t.WALKWAY_NEAR_LIFTOUT_X_R) / 2, top + 13, f"NEAR WALKWAY ({fmt_mm(D.GT)} GRATE), door-end lift-out band", fs=6.4)
    v.text(tip, -33, f"BUTT JOINT X={fmt_mm(tip)}", fs=6.6, bold=True, bg=True)
    v.dh(t.WALKWAY_LEFT_X, tip, y0 + 214 * k, f"{fmt_mm(t.WALKWAY_W)} LEFT WALKWAY", ref=top)
    v.dh(tip, reach, y0 + 214 * k, f"{fmt_mm(reach - tip)} CAGE SWEEPS PAST X={tip} (LEFT WALKWAY REMOVED FIRST)", color=SWEEP, ref=top + 30)
    v.dv(X(48), 0, gap, f"{fmt_mm(gap)} PANEL BOTTOM", color=SWEEP, right=False)
    v.lead(t.LEFT_WK_CANT_LEG_X - 25, 74, X(62), y0 + 142 * k, f"FLOOR-LEG CANTILEVER\nBRACKET (x5) — 2×2 post\non the sub-plate + arm to\nX{t.LEFT_WK_CANT_STD_REACH} (Detail D)", color="#A06010", relpos=(1, 0.3), **b)
    rim = t.tray_rim_top_z(0, yd)
    v.lead(t.PROC_TRAY_X_L + 1, rim - 6, X(345), y0 + 124 * k, f"TRAY RIM {fmt_mm(t.PROC_TRAY_RIM)} (304 SS)", color="#4F6652", relpos=(0, 0.5), **b)
    v.dv(X(t.PROC_TRAY_X_L + 160), rim - t.PROC_TRAY_RIM, rim, fmt_mm(t.PROC_TRAY_RIM), color="#4F6652", ref=t.PROC_TRAY_X_L, shift=2)
    v.lead(tip - 30, gz - 0.5, X(440), y0 - 12, f"GRATE INNER EDGE BEARS ON THE\nARM TIP (Z={fmt_num(gz)}) X={tip} — LIFT TO REMOVE", color=WELD_C, relpos=(0.6, 1), **b)
    v.lead(860, spray_mid(yd), X(880), y0 + 142 * k, "SPRAY BAR BEAM, parked under\nthe section (it runs along X)", relpos=(0, 0.3), **b)
    v.lead(t.WALKWAY_BRACKET_XS[0] - t.WALKWAY_BRACKET_ARM_W / 2 + 1, gz - 14, X(640), y0 + 142 * k, "WALL BRACKET ARM (Sheet 2)", relpos=(1, 0.3), **b)
    v.lead(700, 20, X(690), y0 - 12, f"RAISED PAN on tapered support strips — floor Z{fmt_num(round(t.tray_floor_z(0, yd), 1))} here\n(Z{fmt_num(t.PROC_TRAY_FLOOR_Z_LOW)} at the near rim, 1:200 up to the far rim)", relpos=(0.1, 1), va="top", **b)
    v.dv(X(1044), 0, gz, f"{fmt_mm(gz)} LEDGE", ref=t.WALKWAY_NEAR_LIFTOUT_X_R)
    v.dv(X(1020), 0, top, f"{fmt_mm(top)} DECK", ref=t.WALKWAY_NEAR_LIFTOUT_X_R)


def spray_mid(yd):
    return (t.spray_beam_bot_z(0, yd) + t.spray_beam_top_z(0, yd)) / 2 - 17.5


def sheet5():
    P, J = subset("deck-left", "lc", "sub-left", P=(q := D.build())[0], J=q[1])
    s = Sheet(5, "Detail C — left walkway floor-leg support + drum-exit punch-out", "1:5 · PLAN (looking down)", P, J)
    k, x0, y0 = 1 / 5, 34, 130
    v = s.view(x0, y0, t.C_WID * k, 985 * k, k, t.C_WID, -5, look="top-turned")
    s.title(x0 + t.C_WID * k / 2, y0 + 985 * k + 2, "DETAIL C — LEFT WALKWAY SUPPORT + DRUM-EXIT PUNCH-OUT (plan, looking down)")
    X, Z = (lambda y: x0 + (t.C_WID - y) * k), (lambda x: y0 + (x + 5) * k)
    std, wide, lwx, legx = t.LEFT_WK_CANT_STD_REACH, t.LEFT_WK_CANT_WIDE_REACH, t.WALKWAY_LEFT_X, t.LEFT_WK_CANT_LEG_X
    tyl, tyr, wyl, wyr = t.WALKWAY_LEFT_TAB_YD_L, t.WALKWAY_LEFT_TAB_YD_R, t.WALKWAY_LEFT_WIDE_YD_L, t.WALKWAY_LEFT_WIDE_YD_R
    v.rect(0, lwx, t.C_WID, 985 - lwx, fc="#EAF2FA", ec="none", zorder=0.5)
    v.see(["lc", "sub-left"])
    grate(v, "deck-left", alpha=0.4, lw=0.4)
    v.line([0, t.C_WID], [lwx, lwx], color="#6F8A73", lw=2, zorder=15)
    for yd in (0, t.C_WID):
        v.line([yd, yd], [-5, 980], lw=2.4, zorder=15)
    v.text(2010, (std + wide) / 2 + 40, "SPRAY BAR travels here\n(under the grate, on the sloped floor)", fs=7, color="#3A7AB0", style="italic")
    c = dict(fs=6.6, **BOX)
    v.lead(480, std - 25, X(520), Z(std + 70), f"LEFT WALKWAY GRATE\n({fmt_mm(t.WALKWAY_W)}, removable lift-out)", color="#206020", relpos=(0.3, 0), **c)
    v.lead(tyl + 20, wide - 70, X(tyl - 60), Z(wide - 60), f"DRUM-EXIT PUNCH-OUT {t.WALKWAY_LEFT_WIDE_W}×{fmt_mm(tyr - tyl)}\n(lift-out landing at the light-lock exit)", color="#206020", relpos=(0, 0.5), **c)
    v.lead(LEG_YD[0] - 25, legx + 8, X(175), Z(150), f"FLOOR-LEG CANTILEVER\nBRACKET (x5): 2×2 post,\n2×1 arm to X{fmt_num(std)}", color="#A06010", relpos=(0, 0.8), **c)
    v.lead(1180 - t.LEFT_WK_CANT_ARM_W_WIDE / 2, 330, X(1080), Z(190), f"{fmt_in(t.LEFT_WK_CANT_ARM_W_WIDE)[:-2]}×{fmt_in(t.WALKWAY_BRACKET_ARM_H)[:-2]} arm + post (punch-out)\nSF {N.ARM_SF['leg_wide']:.2f}", color="#A06010", relpos=(0, 0.8), **c)
    v.lead(1985, lwx, X(2020), Z(190), f"TRAY RIM (X{fmt_num(lwx)})\ntray + spray bar STAY\nat floor level", color="#4F6652", relpos=(0, 0.8), **c)
    mx, mw = t.FLOOR_PLATE_MEMBER_X, t.CONTAINER_MEMBER_W
    for q in (mx - mw / 2, mx + mw / 2):
        v.line([0, t.C_WID], [q, q], color="#5A6A76", lw=0.8, ls=(0, (6, 3)), zorder=9)
    v.lead(1790, 130, X(1800), Z(160), "FLOOR-ANCHOR SUB-PLATE", **c)
    v.lead(1960, mx - mw / 2, X(1990), Z(30), "FLOOR CROSS-MEMBER, ASSUMED (dashed, under the ply)", color="#5A6A76", relpos=(0, 0.5), **c)
    stops = [0, *LEG_YD, t.C_WID]
    for a, b in zip(stops, stops[1:]):
        v.dh(a, b, y0 - 7, fmt_mm(round(b - a)), above=False, ref=0)
    s.text(X(1181), y0 - 16, f"BRACKET Yd SPACING (3 land on the punch-out: {wyl} / {LEG_YD[2]} / {wyr})", ha="center", fs=6.6)
    v.dv(X(0) + 9, legx, std, f"{fmt_mm(std - legx)} std (post CL)", ref=0)
    v.dv(X(0) + 20, legx, wide, f"{fmt_mm(wide - legx)} wide (post CL)", ref=0)
    v.dh(tyl, tyr, Z(wide + 62), f"{fmt_mm(tyr - tyl)} punch-out tab", ref=wide)
    for a, b, q in ((tyl, wyl, -5.5), (wyr, tyr, 5.5)):
        v.dh(a, b, Z(wide + 18), fmt_stock(t.WALKWAY_LEFT_TAB_EAR), shift=q, ref=wide)
    s.notes(N.w5())
    return s
