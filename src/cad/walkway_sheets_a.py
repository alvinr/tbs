# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_a.py — Sheets 1 and 2: the walkway in plan, and the section through a standard bracket."""
import math

import tbs_constants as t
import walkway_def as D
import walkway_notes as N
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock
from walkway_base import ARM_TUBE, EDGE, GREEN, ORANGE, RED, SUPPORT, WELD_C, WW, Sheet, bracket, bracket_section, drilled, grate, legend, tray, typical


def sheet1():
    P, J = D.build()
    s = Sheet(1, "Plan view — bracket layout + left walkway support", f"1:12.5 — {len(D.STATIONS)} BRACKETS PER WALL, ON THE WALL FLATS", P, J)
    k = 1 / 12.5
    x0, y0 = 50, 208
    v = s.view(x0, y0, t.C_LEN * k + 8, (t.C_WID + 110) * k, k, -50, -55, look="top")
    v.rect(0, 0, t.C_LEN, t.C_WID, fc="#F8F8F8", ec="#1A1A1A", lw=2, zorder=0.5)
    v.rect(t.PROC_TRAY_X_L, t.PROC_TRAY_YD_NEAR, t.PROC_TRAY_W, t.PROC_TRAY_D, fc="#E8F0FF", ec=t.C_DIM, lw=0.8, ls="--", zorder=1)
    # transport sweep of the panel, about the pivot post
    turn = lambda x, y, deg: (t.PIVOT_X + (x - t.PIVOT_X) * math.cos(math.radians(deg)) - (y - t.PIVOT_YD) * math.sin(math.radians(deg)),
                              t.PIVOT_YD + (x - t.PIVOT_X) * math.sin(math.radians(deg)) + (y - t.PIVOT_YD) * math.cos(math.radians(deg)))
    arc = [turn(0, t.PANEL_CUT_YD, t.SWING_LOCK_DEG * q / 30) for q in range(31)]
    v.poly([(t.PIVOT_X, t.PIVOT_YD)] + arc, fc="#FF0000", ec="none", alpha=0.07, zorder=1.5)
    v.line(*zip(*arc), color="#CC0000", lw=1.2, ls=(0, (4, 3)), zorder=16)
    v.circle(t.PIVOT_X, t.PIVOT_YD, t.PIVOT_POST_OD / 2, fill=True, fc="#CC0000", zorder=16)
    v.text(t.PIVOT_X + 62, t.PIVOT_YD, fmt_in(t.PIVOT_POST_OD) + " PIVOT", fs=5.8, color="#CC0000", ha="left", bg=True)
    v.see(["cn", "cf", "lc", "sub-left", "rb-", "rc-", "arm-", "cj-", "BR-"], skip=[q for p in P if p.make == "weld" for q in [p.key]])
    for i, x in enumerate(D.STATIONS, 1):                      # wall plates colored by type
        for near in (True, False):
            wide = near and x in D.WIDE
            key = f"c{'n' if near else 'f'}{i}-plate"
            a, b, c, d = v.ext(key)
            v.rect(a, c, b - a, d - c, fc="#CC6644" if wide else "#B0B0B8", lw=0.6, zorder=13)
    for key in D.DECKS:
        grate(v, key, alpha=0.38, lw=0.35)
    # what the plan has to say about the pieces: lift-outs, the punch-out, notches, slits, the far seam
    dash = dict(fc="none", lw=1.8, zorder=17)
    y1, y2 = D.GAP, t.C_WID - D.GAP
    v.rect(t.WALKWAY_LEFT_X, y1, t.WALKWAY_W, y2 - y1, ec=ORANGE, ls=(0, (8, 4)), **dash)
    v.rect(D.X_END, y1, t.WALKWAY_NEAR_LIFTOUT_X_R - D.X_END, t.WALKWAY_W, ec=ORANGE, ls=(0, (8, 4)), **dash)
    ta, tb = t.WALKWAY_LEFT_TAB_YD_L, t.WALKWAY_LEFT_TAB_YD_R
    v.rect(D.X_END, ta, t.WALKWAY_LEFT_WIDE_W - t.WALKWAY_W, tb - ta, ec="#408040", ls=(0, (5, 3)), **dash)
    for x in (t.WALKWAY_MUSLIN_NOTCH_L_X0, t.WALKWAY_MUSLIN_NOTCH_R_X0):
        v.rect(x, t.WALKWAY_MUSLIN_NOTCH_YD0, t.WALKWAY_MUSLIN_NOTCH_DX, t.WALKWAY_MUSLIN_NOTCH_DY, ec=RED, ls=(0, (4, 2)), **dash)
    for a, b in ((t.PROC_TRAY_YD_NEAR, t.WALKWAY_ARM_REACH_WIDE), (t.WALKWAY_FAR_INNER_YD, t.PROC_TRAY_YD_FAR)):
        v.rect(D.SLIT[0], a, D.SLIT[1] - D.SLIT[0], b - a, fc="#FF4444", ec="#CC0000", lw=1, alpha=0.65, zorder=15)
    v.line([D.FAR_SEAM] * 2, [t.WALKWAY_FAR_INNER_YD, y2], color=RED, lw=1.5, ls=(0, (4, 2)), zorder=17)
    v.rect(t.PROC_OPEN_X_L, t.PROC_OPEN_YD_N, t.PROC_OPEN_X_R - t.PROC_OPEN_X_L, t.PROC_OPEN_YD_F - t.PROC_OPEN_YD_N, fc="none", ec=GREEN, lw=1.2, ls=(0, (6, 3)), zorder=16)
    # equipment and transport stowage on the near deck
    ghost = dict(fc="none", ec="#707070", lw=0.9, ls="--", zorder=14)
    v.rect(t.EP_X, 0, t.EP_W, 120, **ghost)
    v.rect(t.BA_X, t.EP_FACE_YD, t.BA_W, t.BA_D, **ghost)
    v.text(t.EP_X + t.EP_W - 30, 95, "EP", fs=5.2, color="#606060", bg=True)
    v.text(t.BA_X + 60, 190, "BATT", fs=5.2, color="#606060", bg=True)
    ex, ey = t.EVAP_STOW_X, t.EVAP_STOW_YD
    v.rect(ex, ey, t.EVAP_STOW_L, t.EVAP_STOW_W, fc="#3DAA96", ec="#1A1A1A", lw=1.2, alpha=0.45, zorder=14)
    for q in (ey + 100, ey + t.EVAP_STOW_W - 100):
        v.line(D.STATIONS[1:3], [q, q], color="#CC6600", lw=1.8, ls=(0, (3, 2)), zorder=18)
    v.text(ex + t.EVAP_STOW_L / 2, ey + t.EVAP_STOW_W / 2, f"EVAP COOLER\nTRANSPORT\nSTOW\n{t.EVAP_STOW_L}×{fmt_mm(t.EVAP_STOW_W)}", fs=5.4, bold=True, bg=True)
    sy, sd = t.SOLAR_REST_FACE_YD, t.SOLAR_N * t.SOLAR_PANEL_T + (t.SOLAR_N - 1) * t.SOLAR_STOW_FOAM
    for n in range(t.SOLAR_N):
        v.rect(t.SOLAR_STOW_X0, sy + n * (t.SOLAR_PANEL_T + t.SOLAR_STOW_FOAM), t.SOLAR_PANEL_L, t.SOLAR_PANEL_T, fc="#3A4A6A", lw=0.8, alpha=0.75, zorder=14)
    v.rect(t.SOLAR_REST_LOW_X0, sy - t.SOLAR_REST_RAIL_T, t.SOLAR_STOW_X0 + t.SOLAR_PANEL_L + t.SOLAR_REST_RAIL_OVER - t.SOLAR_REST_LOW_X0, t.SOLAR_REST_RAIL_T, fc="#E8D9B5", lw=0.7, zorder=14)
    # names
    run = t.WALKWAY_RIGHT_X - D.X_END
    b = dict(fs=6.2, bold=True, bg=True)
    v.text(2620, 2200, f"FAR WALKWAY\n{run}×{fmt_mm(t.WALKWAY_W)}", **b)
    v.text(3170, 372, f"NEAR WALKWAY {run}×{fmt_mm(t.WALKWAY_W)}\n(WIDENED TO {fmt_mm(t.WALKWAY_NEAR_WIDE_W)} AT EP/BATT ZONE)", ha="left", **b)
    v.text(430, 1180, f"LEFT WALKWAY\n{t.WALKWAY_LR_GRATE_L}×{fmt_mm(t.WALKWAY_W)}\nREMOVABLE LIFT-OUT", rotation=90, **b)
    v.text(4455, 640, f"RIGHT WALKWAY\n{t.WALKWAY_LR_GRATE_L}×{fmt_mm(t.WALKWAY_RIGHT_W)}\nCANTILEVER", rotation=90, **b)
    v.text(D.X_END + 150, 1370, f"DRUM-EXIT\nPUNCH-OUT\n{fmt_mm(t.WALKWAY_LEFT_WIDE_W)} DEEP", fs=5.6, bold=True, bg=True, color="#204820")
    v.text(2050, 420, f"WIDENED TO {fmt_mm(t.WALKWAY_NEAR_WIDE_W)}\n(EP + BATTERY ZONE)", **b)
    v.text(2450, 1360, f"PROCESSING TRAY\n{t.PROC_TRAY_W}×{fmt_mm(t.PROC_TRAY_D)}", fs=8, color="#9AA0A8")
    v.text(2450, 1080, f"OPEN PROCESSING AREA\n{t.PROC_OPEN_X_R - t.PROC_OPEN_X_L}×{fmt_mm(t.PROC_OPEN_YD_F - t.PROC_OPEN_YD_N)} = {t.PROC_OPEN_AREA:.1f} m²", fs=7, color=GREEN)
    v.text(1700, 890, f"PANEL SWING SWEEP {fmt_num(t.SWING_LOCK_DEG)}°\n(keep clear — left walkway lifts out)", fs=6.4, bold=True, color="#CC0000", bg=True)
    v.text(5300, -36, "PINHOLE WALL", fs=6.4, color=t.C_DIM)
    v.text(5300, t.C_WID + 36, "FAR WALL", fs=6.4, color=t.C_DIM)
    v.text(-30, 1000, "CARGO DOOR END", fs=6.4, color=t.C_DIM, rotation=90)
    v.text(t.C_LEN + 34, 1181, "FAR END", fs=6.4, color=t.C_DIM, rotation=90)
    v.text(120, 700, "FLOOR-ANCHOR SUB-PLATE", fs=5.6, rotation=90, bg=True)
    # callouts
    X, Z = (lambda q: x0 + (q + 50) * k), (lambda q: y0 + (q + 55) * k)
    c = dict(ha="center", **EDGE | {"relpos": (1, 0.5)})
    v.lead(t.WALKWAY_LEFT_X, 1420, 24, Z(1750), f"LEFT WALKWAY\nLIFT-OUT SECTION\nREMOVE FOR TRANSPORT\n(panel + drum swing\n{t.SWING_LOCK_DEG}° about the pivot)", color=ORANGE, fs=6, **c)
    v.lead(t.LEFT_WK_CANT_LEG_X - 25, t.LEFT_WK_CANT_LEG_YDS[0], 24, Z(560), f"FLOOR-LEG CANTILEVER\nBRACKETS (x{len(t.LEFT_WK_CANT_LEG_YDS)}) on\nBARE FLOOR (X{t.LEFT_WK_CANT_LEG_X});\narms reach to X{t.LEFT_WK_CANT_STD_REACH}\n({len(D.TAB_LEGS)} extend to X{t.LEFT_WK_CANT_WIDE_REACH})", color=SUPPORT, fs=6, **c)
    v.lead(D.X_END, 60, 50, y0 - 13, f"BUTT JOINT AT X={D.X_END}\n(LEFT WALKWAY + NEAR DOOR-END\nBAND LIFT OUT FOR THE\nPANEL TRANSPORT SWING)", fs=6, ha="center", relpos=(1, 0.8), bbox=dict(fc="white", ec="none", pad=1))
    v.lead(t.LEFT_WK_CANT_WIDE_REACH, 1450, X(1330), Z(1640), f"INTEGRAL TAB OF THE LEFT GRATE,\non the 3 extended floor-leg\narms to X{t.LEFT_WK_CANT_WIDE_REACH} (Sheet 5)", color="#408040", fs=6, **EDGE)
    v.lead(t.WALKWAY_MUSLIN_NOTCH_R_X1, t.WALKWAY_MUSLIN_NOTCH_YD0 + 60, X(4830), Z(1830), f"MUSLIN-DROP NOTCH ({t.WALKWAY_MUSLIN_NOTCH_DX}×{fmt_mm(t.WALKWAY_MUSLIN_NOTCH_DY)})\ntray-facing edge, L + R walkways —\nslide muslin from image plane into tray", color=RED, fs=6, **EDGE)
    v.lead(D.FAR_SEAM, t.WALKWAY_FAR_INNER_YD, X(3640), Z(1680), f"FAR-DECK GRP SEAM AT X={D.FAR_SEAM}\n(one {fmt_mm(run)} run > the 3'×10'\nsheet; seam lands on a bracket)", color=RED, fs=6, **EDGE)
    v.lead(t.RWK_X_UP - 20, t.RWK_UP_YDS[1] + 25, X(4900), Z(1290), "CANTILEVER RECTANGLE\n(2 arms off the IBC uprights +\ncombined corner plates — see Sheet 3)", color="#505058", fs=6, **EDGE)
    v.lead(D.SLIT[1], 470, X(2620), Z(730), f"{fmt_mm(t.SPRAY_BAR_SLIT_W)} SLIT (NEAR + FAR)\nSPRAY BAR POLE PASSAGE\n(SEE SPRAY BAR ASSEMBLY)", color="#CC0000", fs=6, **EDGE)
    v.lead(t.SOLAR_STOW_X0 + t.SOLAR_PANEL_L * 0.88, sy + sd, X(3740), Z(800), f"SOLAR PANELS TRANSPORT STOW\n{t.SOLAR_N}× on edge {t.SOLAR_PANEL_L}×{fmt_mm(t.SOLAR_PANEL_W)},\nfoam between, against 2\nrest rails on the filter-skid ply", fs=6, relpos=(0.55, 0), bbox=dict(fc="white", ec="none", pad=1))
    v.lead(ex + t.EVAP_STOW_L + 60, ey + t.EVAP_STOW_W - 100, X(1300), Z(690), "RATCHET STRAPS (×2)\nTO BRACKET ARMS", color="#CC6600", fs=6, relpos=(0.6, 0), bbox=dict(fc="white", ec="none", pad=1))
    # dimensions
    q = y0 - 5
    v.dv(X(110), y1, y1 + t.WALKWAY_W, fmt_mm(t.WALKWAY_W), ref=t.WALKWAY_LEFT_X, right=False, lbl_bg=True)
    v.dv(X(t.WALKWAY_NEAR_WIDE_X_L - 110), y1, t.WALKWAY_ARM_REACH_WIDE, fmt_mm(t.WALKWAY_NEAR_WIDE_W), right=False, lbl_bg=True)
    v.dh(*D.TRANS, Z(560), f"{fmt_mm(D.TRANS[1] - D.TRANS[0])} BUMP-OUT", ref=t.WALKWAY_ARM_REACH_WIDE, lbl_bg=True)
    v.dh(D.STATIONS[2], D.STATIONS[3], q, f"{fmt_mm(D.STATIONS[3] - D.STATIONS[2])} (2 WALL PITCHES, TYP.)", ref=0, above=False)
    # legend + datums, clear of the plan
    legend(s, 215, 190, [(D.GRP, "box", f"Walkway (grated deck) — deck top Z={fmt_mm(t.WALKWAY_H)}"), (ORANGE, (0, (4, 2)), "Transport lift-out — left + near door-end band (dashed)"),
                         ("#E8F0FF", "box", "Processing tray"), ("#B0B0B8", "box", f"Wall bracket ({fmt_in(t.WALKWAY_BRACKET_T)} std)"),
                         ("#CC6644", "box", f"Widened bracket ({fmt_in(t.WALKWAY_WIDE_BRACKET_T)}, {fmt_mm(t.WALKWAY_ARM_REACH_WIDE)} arm)")])
    legend(s, 322, 190, [(D.DARK, "box", "Floor-leg cantilever bracket (x5, removable grate)"), ("#3DAA96", "box", f"Evap cooler transport stowage ({t.EVAP_STOW_L}×{fmt_mm(t.EVAP_STOW_W)})"),
                         ("#FF4444", "box", f"Spray bar slit ({fmt_mm(t.SPRAY_BAR_SLIT_W)}, near + far)"), ("#CC0000", (0, (4, 3)), "Panel swing sweep (transport keep-clear)"),
                         ("#CC6600", (0, (3, 2)), "Ratchet strap (transport securing)")], title="")
    s.text(425, 193, "\n".join(["DATUMS & TOLERANCES", "A  floor plane (all Z)   ·   B  the two long wall faces (all Yd)", f"C  film-plane rail datum  X{fmt_num(t.RAIL_X_L)} / X{fmt_num(t.RAIL_X_R)}  (right corner + combined plate)",
                                "GENERAL: ISO 13920 Class B   ·   WELDS: AWS D1.1", "Functional: deck coplanarity (A) ±2mm  ·  wall-bolt pattern (B) ±0.5mm",
                                f"  combined corner seat Z (A+C) ±1mm  ·  arm/beam top Z{D.GZ} (A) +2/−0mm", "  spray-bar slit (C) ±2mm  ·  foot-anchor pattern (A) ±1mm   ·   §10.3"]), fs=6, linespacing=1.45)
    s.notes(N.w1())
    return s


def sheet2():
    x = D.STATIONS[-3]
    P, J = bracket(x=x, high=235)
    typical(P, J, "b", x)
    P, J = drilled(P, J)
    P += tray()
    s = Sheet(2, "Cross-section — standard near/far walkway bracket (plate face: Sheet 11)", "1:1", P, J)
    v = s.view(95, 150, 440, 262, 1.0, -88, -20, look="left")
    s.title(95 + 88 + 160, 414, "CROSS-SECTION AT BRACKET (LOOKING ALONG X)")
    gap, w, z = D.GAP, t.WALKWAY_W, t.WALKWAY_H
    pan = bracket_section(v, x, w, 352)
    arm, bot, reach, plate = D.GZ, D.AZ, t.WALKWAY_ARM_REACH, t.WALKWAY_BRACKET_T
    corr, rt = D.WALL, t.WALKWAY_REINF_T
    rim = t.tray_rim_top_z(0, t.PROC_TRAY_YD_NEAR)
    lo, hi = t.WALKWAY_BRACKET_BOLT_Z_LO, t.WALKWAY_BRACKET_UPPER_BOLT_Z
    # outside the wall
    c = dict(fs=6.2, **EDGE | {"relpos": (1, 0.5)}, ha="right")
    v.lead(-1, 226, 118, 398, f"CORRUGATED WALL — ONE {fmt_mm(D.SHEET)}\nCORTEN SHEET (OUTER CRESTS\nOUT OF PLANE)", **c)
    v.lead(-14, hi + t.WALL_SLEEVE_OD / 2 - 1, 118, 377, f"CRUSH SLEEVE {fmt_stock(t.WALL_SLEEVE_OD)} OD DOM,\n{fmt_dia(t.WALL_SLEEVE_ID)} BORE, ×≈{fmt_mm(round(t.WALL_SLEEVE_L))}\n— CUT TO MEASURED DEPTH", **c)
    v.lead(-corr - rt - 14, hi, 92, 336, f"1× M12×{N.M12_BOLT_L}\nAT Z={hi}\n(ON GUSSET CL\nIN X — SHEET 11);\nNUT SIDE: FLAT +\nSPLIT LOCK + NUT", **c)
    v.lead(-corr - rt, 112, 92, 282, f"REINFORCING PLATE\n{t.WALKWAY_REINF_W}×{t.WALKWAY_REINF_H}×{fmt_in(rt)}\n(EXTERIOR; {fmt_in(t.WALKWAY_REINF_FLUSH_T)}\nBEHIND CARGO DOORS)\nWW4 {WW['WW4'].split(',')[0]}", **c | {"color": "#A06010"})
    v.lead(-corr - rt - 14, lo, 92, 232, f"WF1 · 2× M12×{N.M12_BOLT_L}\nGr 8.8 + 3 WASHERS\nAT Z={lo}\n(STRADDLE GUSSET\nIN X — SHEET 11;\nTURNED INTO THE CUT)", **c)
    # over the deck
    e = dict(fs=6.4, bbox=dict(fc="white", ec="none", pad=1))
    v.lead(gap + 62, z - 8, 258, 347, f"MOLDED GRP (FIBERGLASS) GRATING\n{fmt_mm(D.GT)} · VINYL-ESTER · GRIT TOP", ha="left", relpos=(0.1, 0), **e)
    v.lead(gap + w - D.CLIP_IN + 5, z + 4, 430, 347, f"WF5 · 316 SS SADDLE CLIP\n8.8 ZINC M{t.WALKWAY_CLIP_SCREW_D}×{t.WALKWAY_CLIP_SCREW_L} INTO M{t.WALKWAY_CLIP_SCREW_D} RIVET NUT\nIN THE ARM TOP WALL", ha="left", relpos=(0.4, 0), **e)
    v.text(gap + w / 2, z + 21, "OPERATOR STANDING — US 9 SHOE PAIR (270mm LONG × 100mm WIDE)", fs=5.8)
    v.dh(gap, gap + w, 368, f"{fmt_mm(w)} GRATE ({fmt_mm(gap)} OFF WALL)", ref=z)
    v.dh(0, reach, 382, f"{fmt_mm(reach)} ARM REACH ({fmt_mm(reach - plate)} TUBE)", ref=(hi + 22, arm))
    # bracket and tray
    b = dict(fs=6.2, bbox=dict(fc="white", ec="none", pad=1))
    v.lead(plate, bot + 7, 196, 270, f"WW1 · {WW['WW1']}", color=WELD_C, relpos=(0, 0.5), **b)
    v.lead(60, bot - 1.5, 251, 246, f"WW3 · {WW['WW3']}", color=WELD_C, relpos=(0, 0.6), **b)
    v.lead(230, bot + 0.5, 404, 249, f"CANTILEVER BRACKET\n{fmt_in(plate)} PLATE (vert leg + gusset)\n+ {ARM_TUBE} TUBE ARM\n(welded on, top Z{arm})", relpos=(0, 0.6), **b)
    v.lead(30, 38, 222, 208, f"GUSSET ({fmt_mm(t.WALKWAY_GUSSET_REACH)})\nSTOPS BEFORE\nTRAY RIM", relpos=(0, 0.5), **b)
    v.lead(t.PROC_TRAY_YD_NEAR, rim - 6, 283, 226, f"TRAY RIM {fmt_mm(t.PROC_TRAY_RIM)} (304 SS, {fmt_mm(t.SPRAY_BAR_TRAY_FLOOR)})", relpos=(0, 0.5), color="#4F6652", **b)
    v.lead(130, t.PROC_TRAY_GUTTER_Z_END - 2, 268, 146, f"NEAR-RIM GUTTER {fmt_mm(t.PROC_TRAY_GUTTER_W_END)} WIDE — floor Z{fmt_num(t.PROC_TRAY_GUTTER_Z_END)} at the tray ends →\n"
           f"Z{fmt_num(t.PROC_TRAY_GUTTER_Z_CENTER)} at the X{t.PROC_TRAY_DRAIN_X} pickup (near wall only)", color="#4F6652", relpos=(0.15, 1), va="top", **b)
    v.lead(300, 9, 460, 146, "RAISED PAN SUPPORT\n(sections Sheet 6, G-G)", relpos=(0.4, 1), va="top", **b)
    v.text(262, pan(262) + 7, f"PROCESS WATER (~15mm depth)", fs=6.2, color="#2F6FA8")
    # heights
    v.dv(515, 0, z, f"{fmt_mm(z)} DECK TOP", ref=gap + w)
    v.dv(503, 0, arm, f"{fmt_mm(arm)} ARM TOP", ref=reach)
    v.dv(503, arm, z, f"{fmt_mm(D.GT)} DECK\nHEIGHT", ref=reach)
    v.dv(30, 0, t.WALKWAY_BRACKET_H, f"{fmt_mm(t.WALKWAY_BRACKET_H)} VERT LEG", ref=-corr - rt, right=False)
    q = 150
    v.dv(95 + 88 + q, bot, rim, f"{fmt_mm(bot - rim)}\nCLR", color=GREEN, ref=t.PROC_TRAY_YD_NEAR)
    v.dv(95 + 88 + q, rim, rim - t.PROC_TRAY_RIM, fmt_mm(t.PROC_TRAY_RIM), color="#4F6652")
    v.dv(95 + 88 + 210, pan(210), bot, f"{fmt_mm(bot - pan(210))} HERE, {fmt_mm(bot - t.tray_floor_z(0, 210))}\nAT THE TRAY ENDS", color=GREEN)
    v.text(262, 58, "CLEAR AIR (NO LEGS, NO BEAM —\nFILM LAYS FLAT HERE)", fs=6.2, color=GREEN)
    v.dh(-corr, 0, 158, f"{fmt_mm(corr)} CORR", ref=0, above=False)
    v.dh(0, t.PROC_TRAY_YD_NEAR, 158, fmt_mm(t.PROC_TRAY_YD_NEAR), ref=0, above=False)
    s.text(95 + 88, 137, "Yd  (container width, 0 = pinhole wall)  →", fs=6.6, style="italic")
    s.notes(N.w2())
    return s
