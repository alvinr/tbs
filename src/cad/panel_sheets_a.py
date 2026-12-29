# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_sheets_a.py — hinged-panel Sheets 1 to 7. Outlines are cut and projected from the solids; only label positions are authored here."""

import kernel as K
import panel_def as D
import tbs_constants as t
import vent_def as V
from part import beside
from sheet import symbol
from panel_draw import (C_CL, C_DIM, C_OUT, EXT, INT, RED, WARN, Sheet, arrow, fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock,
                        fmt_tube, r1, row, swung)

R, W, ZT, ZC, ZS = D.R, t.C_WID, t.PANEL_Z_TOP, t.PANEL_FLOOR_GAP, t.PANEL_FLOOR_GAP_SIDE
YL, YR = D.CENTER
PX = t.PIVOT_X
CUT, FAR = t.PANEL_CUT_YD, round(t.PIVOT_YD)
CY, CX = t.DRUM_CY, t.DRUM_CX
EPDM = f"{fmt_in(t.HP_EPDM_W)[:-2]} × {fmt_in(t.HP_EPDM_T)} ({round(t.HP_EPDM_W, 1)} × {round(t.HP_EPDM_T, 1)}mm)"
GAP = fmt_mm(t.HP_EPDM_GAP)
SKIN = "1/8″ HDPE"
THICK = fmt_mm(R + 2 * (t.HP_SKIN_STANDOFF + t.PANEL_SKIN_T))
PAST = t.DOOR_FRAME_X0 - (CX - t.LT_HOUSING_R)
AA = 1000                                                                    # the plan section's height
TOP_BRKT = t.HP_HINGE_BRKT_ZS[2]
AH = TOP_BRKT + t.HP_HINGE_BRKT_H / 2                                       # its height at the pivot corner: through the top hinge bracket and the top bushing
VIOLET, STEELY = "#5A5AA0", "#4A5A70"


def sheet1():
    s = Sheet(1, "FRONT ELEVATION — EXTERIOR VIEW", "SCALE 1:8", drum=True, extra=beside(V.assembly("b", on_wall=False), prefix="fn-"))
    s.text(279, 420, "EXTERIOR VIEW — near wall (Yd 0) at RIGHT, far wall at LEFT", fs=8, color=C_DIM, ha="center", style="italic")
    v = s.view(125, 62, 315, 322, 1 / 8, 2440, -110, look="right")
    top = t.C_HGT
    v.line([W, W], [0, top], lw=1, ls=(0, (6, 3)), color=C_DIM)
    v.line([0, 0], [0, top], lw=1, ls=(0, (6, 3)), color=C_DIM)
    for z, q in ((0, "FLOOR Z0"), (top, f"CEILING Z{top}")):
        v.line([W + 60, -60], [z, z], lw=1.2)
        v.text(-20, z - 34 if z else -62, q, fs=6, color=C_DIM, ha="left")
    v.see(skip=("ctx-", "df-", "w-df", "bn-back", "bn-sleeve", "st-", "w-st", "pv-", "ty-", "se-fix", "se-top", "ap-", "al-", "w-post", "w-collar", "w-ear"))
    for j in s.js:
        if j.name == "Adapter plate screw":
            v.circle(j.at[1], j.at[2], j.cat["head_d"] / 2)
    v.hidden("pv-post", color=VIOLET, lw=0.9)
    v.hidden("ph-handle", color="#1B3A80", lw=0.8)
    v.hidden("lf-jamb-near", color=C_OUT, lw=0.5)
    v.hidden("la-", color=C_DIM, lw=0.6)
    v.hidden("dr-handle", color=C_OUT, lw=0.8)
    for k in ("se-fix", "se-top"):
        v.ghost(k, color=D.SEAL, lw=1.1, ls=(0, (5, 2)), at=-7)
    v.hidden("se-fix", "se-top", color=D.SEAL, lw=1.1)
    for y in (CUT, FAR):
        v.line([y, y], [ZS - 40, ZT + 40], color="#A000A0", lw=1.6, ls=(0, (6, 3)), zorder=12)
        v.text(y, ZT + 180, f"CUT @ Yd{y}\n(fixed ↔ swing)", fs=6, color="#A000A0", bold=True, ha="right" if y > 1000 else "center")
    for y in (YL, YR):
        v.line([y, y], [ZC, ZT], color="#C05020", lw=0.9, ls=(0, (7, 3)), zorder=11)
    v.cl(CY, -90, CY, top + 60)
    v.text(CY - 30, top + 40, "CL", fs=6.6, color=C_CL)
    # zones
    v.text((YR + FAR) / 2, 2030, f"CORNER ZONE — swinging\n{THICK}", fs=6, color="#B04010", bg=True)
    v.text((D.YS1 + YL) / 2, 2030, f"CORNER ZONE — swinging\n{THICK} + fixed\nbox {fmt_mm(t.PANEL_CORNER_T)}", fs=6, color="#B04010", bg=True)
    v.text(CY - 160, 2284, f"{fmt_mm(t.PANEL_CENTER_T)} CENTER ZONE (DRUM HOUSING)", fs=6, bg=True)
    v.text((D.YS1 + YL) / 2, 1420, f"{SKIN}\nPLASTIC SKIN\n(U-channel set\nflat-black interior)", fs=6, bg=True)
    v.text((D.YS1 + YL) / 2, 1130, f"{fmt_mm(t.PANEL_FAN_PLY_T)} PLY\nFAN-MOUNT BAND", fs=6, color="#6B4A10", bg=True)
    v.text(CY + 130, 1180, f"SWINGING PANEL\n(Yd{CUT} → {FAR},\npivots {t.SWING_LOCK_DEG}°)", fs=6.4, color="#1763C8", bold=True, bg=True)
    v.text(CY + 130, 1290, "DRUM\nROTATES", fs=6.6, color=C_DIM, bg=True)
    # section arrows
    for x, sg in ((W + 40, 1), (-40, -1)):
        v.line([x, x + sg * 30], [AA, AA], color=C_CL, lw=1.4, clip=False)
    v.cl(W + 60, AA, -60, AA)
    for y, ha in ((W + 72, "right"), (-72, "left")):
        for q in (42, -42):
            v.text(y, AA + q, "A", fs=9, color=C_CL, bold=True, ha=ha)
    v.text(CY + 130, AA + 46, "SECTION A-A\n(plan cross-\nsection, Sheet 2)", fs=6.2, color=C_CL, bg=True)
    # dimensions
    v.dh(W, 0, 398, f"{fmt_mm(W)}  (CONTAINER INTERIOR WIDTH)", fs=7, ref=top)
    v.dh(YR, YL, 70, f"{fmt_mm(YR - YL)} CENTER ZONE ({fmt_dia(t.DRUM_D)} DRUM HOUSING + ITS CAGE)", ref=ZC, above=False, shift=35)
    v.dh(CY, 0, 60, f"{fmt_mm(CY)}  (PANEL CL — CENTERED)", ref=0)
    v.dh(CY + t.LT_HOUSING_R, CY - t.LT_HOUSING_R, v.y + (1870 + 110) / 8, f"{fmt_dia(t.DRUM_D)}mm DRUM", lbl_bg=True, shift=-16)
    v.dv(127, 0, ZC, f"{fmt_mm(ZC)}\ngap", ref=YR, right=False)
    v.dv(127, ZC, ZT, f"{fmt_mm(ZT - ZC)} center", ref=(YR, W), right=False)
    v.dv(127, ZT, top, f"{fmt_mm(top - ZT)}\ngap", ref=W, right=False)
    v.dv(116, ZS, ZT, f"{fmt_mm(ZT - ZS)} corner", ref=W, right=False)
    v.dv(v.x + (2440 - YL + 30) / 8, ZC, ZS, fmt_mm(ZS - ZC), ref=YL, right=True, lbl_bg=True)
    x = v.x + (2440 - (CY - 330)) / 8
    v.dv(x, *ends(s), f"{fmt_mm(round(t.LT_DRUM_CLEAR_H))} CLEAR HEIGHT", fs=6.6, lbl_bg=True)
    # left column
    L = 104
    v.lead(FAR + 44, 1900, L, 330, f"PIVOT POST\n3½in OD ({fmt_dia(t.PIVOT_POST_OD)}) tube\n(vertical swing axis)", ha="right", color=VIOLET)
    v.lead(W - 24, 1500, L, 268, f"{EPDM} EPDM GASKET,\ncompressed to {GAP} — ALL FOUR EDGES\n(top on the landing under the frame\ntop; bottom on the pull-out apron;\nSheets 3/12/16)", ha="right", color=D.SEAL)
    v.lead(t.HP_FAR_BOX_YD0 + 30, 1115, L, 218, f"FIXED FAR BOX (Yd{fmt_num(t.HP_FAR_BOX_YD0)}–{W})\nbolted to the door frame —\ndoes NOT swing", ha="right", color="#7A4A10")
    v.lead(FAR - 6, 740, L, 172, "OPENS INWARD ONLY\n(swings into the container;\na frame stop takes the\noutward direction — Sheet 12)", ha="right", color="#1B3A80")
    v.lead(CY + 140, t.LT_CAGE_TOP - 20, L, 368, "SKF 6215  UPPER BEARING\n(on the cage's top beam)", ha="right")
    v.lead(CY + 400, t.LT_CAGE_BOT + 20, L, 100, "SKF 6215  LOWER BEARING\n(on the cage's bottom beam)", ha="right")
    v.lead(*v.at("dr-handle", 0.5, 0.2), L, 136, "DRUM PULL HANDLE (McMaster 1871A65)\n(interior face — hidden; bolted to\nthe cap-to-cap stile, Light-Trap Sheet 11)", ha="right")
    # right column
    G = 452
    v.lead(*v.at("ph-handle", 0.5, 0.25), G, 243, "INTERIOR PULL HANDLE (§4.3)\nbolted to the drum-aperture jamb (frame) —\npull the panel open from inside", color="#1B3A80")
    v.lead(t.HP_JAMB_YD_L + 20, 1070, G, 216, "2×2 STEEL JAMB —\nhandle bolts to steel,\nnot the skin (Sheet 5/8)")
    s.text(G, 282, f"Panel + drum SWING {t.SWING_LOCK_DEG}°\nabout the far-edge pivot for\ntransport (no rails / no slide)\n— see Sheet 4", fs=6.6, color="#1763C8")
    v.lead(t.FAN_B_YD - 90, t.FAN_B_H + 60, G, 186, "FAN B (intake) louvre,\nMcMaster 5708N17 on its\nadapter plate (Sheet 11;\npanel exterior, swings\nwith the panel)", color=STEELY)
    v.lead(t.HP_LATCH_YD, t.HP_LATCH_ZS[0] + 10, G, 154, "CAM LATCH (McMaster 1619A74, ×2)\nOPENING EDGE, INTERIOR FACE — shown dashed\nEMERGENCY EGRESS: operate from inside\nif drum jams")
    v.lead(60, 380, G, 120, f"FIXED LEFT PANEL (Yd0–{CUT})\nbolted to the door frame —\ndoes NOT swing", color="#7A4A10")
    s.text(279, 47, f"BOTTOM STEPPED UP {fmt_mm(ZS - ZC)} AT BOTH CORNER ZONES — clears the bare walkway cantilever legs (walkway removed for transport, Sheet 15)", fs=6.8, color="#B00000", ha="center", bold=True)
    s.notes(["SAFETY", f"Interior-mounted cam latches (×{len(t.HP_LATCH_ZS)}, opening edge) allow emergency panel release from inside — operate if revolving drum jams. Panel opens INWARD about the pivot, clearing the door plane.",
             "The door frame in front of the panel and the pull-out apron under it are left out of this view (Sheets 12 and 16)."])
    return s


def ends(s):
    """Inner faces of the drum's two caps: the height an operator stands in."""
    return D.K.bounds(s.by["dr-cap-bot"].solid)[1][2], D.K.bounds(s.by["dr-cap-top"].solid)[0][2]


def sheet2():
    s = Sheet(2, f"PLAN CROSS-SECTION (SECTION A-A AT H={AA}mm) — HOUSED REVOLVING DOOR (HOUSING + C-SHELL DRUM, NO FINS)", "PLAN 1:7 · HINGE DETAILS 1:2 · RIVET DETAILS 3:4", drum=True)
    k, x0 = 1 / 7, 2455
    v = s.view(106, 172, 356, 205, k, x0, -985, look="deck")
    v.bands((x0, -40, 0, 450, "#EEF6EE"), (x0, -40, -985, 0, "#EEF1F8"))
    v.text(1181, 390, "INTERIOR", fs=9, color=INT, bold=True)
    v.text(330, -820, "EXTERIOR", fs=9, color=EXT, bold=True)
    v.text(1900, -820, "PUNCH-OUT BAY →", fs=8, bold=True)
    v.cut(AA, skip=("ty-", "bn-back", "bn-sleeve", "ctx-header", "ctx-roof", "ctx-rail", "hb-", "pv-"), pull=25)
    v.cut(AH, ["pv-post", "hb-"], fasteners=False)
    step = (D.PY + 76, D.PY - 76, t.HP_STILE_X0 + t.HP_STILE_W + 4, t.PIVOT_X + 76)
    v.line([step[0], step[0], step[1], step[1], step[0]], [step[2], step[3], step[3], step[2], step[2]], color=VIOLET, lw=0.9, ls=(0, (8, 3, 2, 3)), zorder=9)
    v.ghost("cg-beam-top", color="#777777")
    v.ghost("cg-rail-", color="#999999", at=t.LT_CAGE_TOP - 20)
    v.cl(CY, -960, CY, 200)
    v.cl(CY + 520, CX, CY - 520, CX)
    v.text(CY - 25, 215, "CL", fs=6.6, color=C_CL)
    arrow(v, (CY, -935), (CY, -90))
    v.text(CY + 20, -955, "exterior opening (ENTER)", fs=6.4, color=WARN, ha="right")
    v.text(CY - 20, 90, "interior opening → onto walkway", fs=6.4, color="#2E8B57", ha="center")
    v.text(CY - 90, CX - 170, f"Ø{t.LT_DRUM_BORE} bore\n~{fmt_mm(t.LT_PASSAGE_W)} passage", fs=6.6, color=C_DIM)
    # dimensions
    v.dh(W, YR, 389, f"{fmt_mm(W - YR)}", ref=60)
    v.dh(YR, YL, 389, f"{fmt_mm(YR - YL)} CENTER", ref=60)
    v.dh(YL, 0, 389, f"{fmt_mm(YL)}", ref=60)
    v.dh(CY + t.LT_HOUSING_R, CY - t.LT_HOUSING_R, 380, f"{fmt_dia(t.DRUM_D)}mm  DRUM DIAMETER", ref=CX)
    v.dh(W, 0, 168, f"{fmt_mm(W)}  (FULL PANEL WIDTH)", ref=0, above=False)
    v.dv(v.x + (x0 - 590) * k, CX - t.LT_HOUSING_R, t.DOOR_FRAME_X0, f"{r1(PAST)} PAST THE DOOR FRAME", ref=700, right=True)
    v.dv(v.x + (x0 - 1840) * k, -t.HP_SKIN_STANDOFF - t.PANEL_SKIN_T, R + t.HP_SKIN_STANDOFF + t.PANEL_SKIN_T, THICK, right=True)
    v.dv(v.x + (x0 - 1600) * k, 0, t.PANEL_CENTER_T, f"{fmt_mm(t.PANEL_CENTER_T)}", ref=YR, right=True, lbl_bg=True)
    # labels
    L, G = 100, 470
    v.lead(t.HP_FAR_BOX_YD0 - 3, 14, L, 344, "FAR CUT — EPDM CUT SEAL\n(bulb on the fixed far box\nswing face, Sheet 3 Detail D)", ha="right", color=D.SEAL)
    v.lead(FAR + 30, t.PIVOT_X + 32, L, 402, f"PIVOT POST Ø{round(t.PIVOT_POST_OD)} CHS\n(vertical swing axis)", ha="right", color=VIOLET)
    v.lead(step[1], t.PIVOT_X + 50, 262, 350, f"THE CUT STEPS UP TO Z{fmt_num(AH)} IN THIS BOX,\nthrough the top hinge bracket: frame stile →\nbracket → hub tube → bushing → post.\nDetails below, Sheets 14 and 10", color=VIOLET)
    v.lead(2060, R + 5, L, 366, "FAR BAY — ⅛in HDPE skins floating in\n9001K936 channels on both faces of the 2×2\nframe + an Al angle rib each,\n" + f"{THICK} skin to skin (Sheet 20)", ha="right")
    v.lead(2180, -5, L, 325, "OUTER SKIN — ⅛in HDPE", ha="right")
    v.lead(t.DOOR_FRAME_YD1 - 25, -28, L, 303, f"{fmt_tube(t.DOOR_FRAME_FACE, t.DOOR_FRAME_DEPTH, t.DOOR_FRAME_T)}\nRHS DOOR-FRAME STILE\n(X{t.DOOR_FRAME_X0}..{fmt_num(t.DOOR_STILE_X - 0) if t.DOOR_STILE_X < -30 else -15}; threshold beyond)\n{EPDM} EPDM, closed\nto {GAP} between it + the panel", ha="right")
    v.lead(*v.at("ctx-post-far", 0.5, 0.3), L, 268, "CONTAINER REAR CORNER POST\n(assumed): sealant gap only,\nno fixings (Sheet 19)", ha="right")
    v.lead(CY + 330, CX - 225, L, 216, "FIXED HOUSING Ø800 (2 × 80° openings)\n+ C-SHELL DRUM, 1 opening, no fins\nlight-tight by geometry", ha="right", color="#5A4A20")
    v.lead(CY + 440, CX - 25, L, 193, "DRUM CAGE CROSS-BEAM (top +\nbottom) carrying the central\nSKF 6215 bearing (Ø130 OD) in its\nØ240 ring", ha="right", color=C_DIM)
    s.text(8, 172, "Two 80° openings, 180° apart;\nthe housing's solid wall always\ncovers the opening the drum\nisn't aligned with → NO straight-\nline sight at any rotation.\nSee Light-Trap Sheet 7 (enter / transit / exit).", fs=6.4, color="#1E7A48")
    v.lead(t.HP_JAMB_YD_L + 25, R - 4, G, 392, "CENTER-ZONE JAMB — 2×2×0.120in RHS\n(Yd649.2–700), welded to the cage post")
    v.lead(440, 14, G, 372, "NEAR BAY — bare 18mm Fan-B ply band\n(this cut is below Z1225)", color="#6B4A10")
    v.lead(t.DOOR_FRAME_YD0 + 8, -7, G, 318, f"{EPDM} EPDM\nGASKET (PERIMETER SEAL — compressed to\n{GAP} on the door frame)", color=D.SEAL)
    v.lead(176, 12, G, 348, "NEAR CUT — EPDM CUT SEAL\n(bulb on the fixed left box edge,\nSheet 3 Detail D)", color=D.SEAL)
    v.lead(1640, CX + 5, L, 243, "DRUM SIDE LIGHT SEAL (both sides)\nEPDM baffle: housing → cage side wall\n— blocks the down-the-side light leak", color=D.SEAL, ha="right")
    v.lead(t.DRUM_CAGE_YD_L - 2, -720, G, 262, "1/8″ HDPE bay SIDE skin — sits FLAT on the\nOUTSIDE face of the cage post; blind-riveted\nSTRAIGHT THROUGH into the post (see DETAIL below)", color=STEELY)
    v.lead(725, -20, G, 290, "DRUM SUPPORT CAGE (4-wall 50×50 steel box)\n— WELDED to the frame: the center-zone jambs\nweld to the back corner posts' outboard faces\n(cage + frame = one weldment)", color=C_DIM)
    v.lead(1000, -865, G, 222, "CAGE TOP PERIMETER RAILS\n(2×2in SHS ring, above the\nH=1000 cut — shown hidden)", color=C_DIM)
    v.lead(t.DRUM_CAGE_YD_L - 3, t.BAY_FRONT_X + 4, G, 198, "EDGE L-ANGLE (1 × 1 × 1/8in 6061, 2×) — outside trim,\neach skin's MOUTH edge (detail below)")
    # details at a mouth post
    y0, b, only = 58, 124, ["pv-post", "hb-", "lf-pivot"]
    p = s.view(14, y0, b, 62, 0.5, 246, 2351, look="turned")
    s.title(14 + b / 2, 150, "FRAME → PIVOT POST, PLAN (1:2)")
    p.cut(AH, only, fasteners=False)
    s.text(14 + b / 2, 148.5, f"cut at Z{fmt_num(AH)}, top bracket", fs=5.8, ha="center", color=C_DIM)
    for key in ("w-brk-20", "w-hub-20"):
        p.ghost(key, color="#B03010", lw=1.3, at=TOP_BRKT - 0.1)
    p.lead(t.HP_STILE_X0 + t.HP_STILE_W + 3, D.PY - 6, 82, 74, "W6 FILLET WELDS (dashed),\nbracket → stile and bracket → hub:\nalong the bracket's top and bottom\nedges, above and below this cut", color="#B03010")
    p.lead(PX, D.PY + t.PIVOT_POST_OD / 2 - 3, 20, 130, "FIXED POST\n3½in (Ø88.9)", color=VIOLET)
    p.lead(PX - 30, D.PY - 36, 44, 141, "BUSHING JFM-9095-100", color="#7A6A00")
    p.lead(PX - 38, D.PY - 36, 62, 132, f"HUB TUBE Ø{t.PIVOT_HUB_OD}\n(swings)")
    p.lead(100, D.YP0, 88, 132, "HINGE BRACKET,\nsolid steel")
    p.lead(25, D.YP0, 116, 132, "LEAF PIVOT-EDGE\nSTILE, 2×2 RHS")
    q = s.view(150, y0, b, 62, 0.5, 246, TOP_BRKT - 27, look="near")
    s.title(150 + b / 2, 150, "FRAME → PIVOT POST, UPRIGHT SECTION (1:2)")
    q.cut(D.PY - 8, only + ["w-brk-", "w-hub-"], fasteners=False)
    s.text(150 + b / 2, 148.5, "8mm on the near-wall side of the pivot line, from the near wall", fs=5.8, ha="center", color=C_DIM)
    q.lead(t.HP_STILE_X0 + t.HP_STILE_W + 2, TOP_BRKT + t.HP_HINGE_BRKT_H + 2, 214, 136, "W6 FILLET WELD, bracket → stile\nand bracket → hub, along the\ntop and bottom edges", color="#B03010")
    q.lead(PX + 46, 2030, 152, 132, "BUSHING, one at\neach end of the hub", color="#7A6A00")
    q.dv(277, TOP_BRKT, TOP_BRKT + t.HP_HINGE_BRKT_H, fmt_mm(t.HP_HINGE_BRKT_H), ref=t.HP_STILE_X0 + t.HP_STILE_W, right=True)
    s.text(150, y0 - 2, "3 brackets, undersides at Z" + ", Z".join(fmt_num(z) for z in t.HP_HINGE_BRKT_ZS) + f". Bushings at Z{fmt_num(t.PIVOT_BUSH_Z[0])} and Z{fmt_num(t.PIVOT_BUSH_Z[1])}.\nBracket and welds: Sheet 14. Post, bushings, thrust bearing: Sheet 10.", fs=6.2, color=C_DIM)
    for x, z, title, n in ((296, t.LT_CAGE_BOT + 30, "HDPE SIDE SKIN → CAGE POST (3:4)", 0), (420, t.LT_CAGE_BOT + 60 + 13 * t.LT_RIVET_PITCH, "MOUTH EDGE — L-ANGLE → POST (3:4)", 1)):
        w = s.view(x, y0, 62, 62, 0.75, 757, -899, look="deck")
        s.title(x + 41, 130, title, fs=8)
        w.cut(z, ["cg-post", "by-near", "by-angle-near"])
        s.text(x + 41, y0 + 64.5, ("skin flat on the post's outside face — riveted straight through", "each angle leg has its own rivet; the skin's goes on through the post wall")[n], fs=5.8, ha="center", va="bottom", color=C_DIM)
        w.text(t.DRUM_CAGE_YD_L + 25, -865, "cage post\nRHS")
        w.lead(t.DRUM_CAGE_YD_L - 1.5, -822, x + 67, y0 + 56, "1/8″ HDPE skin\nflat on the post\noutside face", color=STEELY)
        if n == 0:
            w.lead(t.DRUM_CAGE_YD_L - 3.2, t.BAY_FRONT_X + 40, x + 67, y0 + 30, "blind rivet — straight\nthrough the skin into\nthe post outer wall")
        else:
            w.lead(t.DRUM_CAGE_YD_L - 5, t.BAY_FRONT_X + 20, x + 67, y0 + 38, "upstand laps the HDPE: one rivet through\nboth and the post wall (97525A435),\n½in (12.7mm) from the mouth")
            w.lead(t.DRUM_CAGE_YD_L + 9.5, t.BAY_FRONT_X - 5, x + 67, y0 + 16, "post leg riveted to the post's FRONT face\n— Sheet 6; the back edge stops at the panel\nplane against the jamb (DP8010 bead)")
    s.notes(["MATERIALS", f"{SKIN} skin + B2 bay (blue) · {fmt_mm(t.PANEL_FAN_PLY_T)} ply — Fan B mount band (tan) · Al corner stiffener rib · steel RHS frame (grey, hatched) · {EPDM} EPDM seal (brown)",
             f"FRONT-face HDPE riveted to the front cage frame: see Sheet 6 for the six skin pieces. Fasteners up to 25mm off the cut are turned into it."])
    return s


def sheet3():
    s = Sheet(3, "DRUM ELEVATION — SECTION A-A: VERTICAL DRUM, WALKING HEIGHT", "SECTION 1:9 · DETAILS 1:2, 1:2.4 AND 1:2.8", drum=True)
    s.text(14, 424, "SECTION A-A (looking along panel width direction)", fs=8, color=C_CL, bold=True)
    k, x0, z0 = 1 / 9, -1330, -150
    v = s.view(14, 100, 224, 300, k, x0, z0)
    v.bands((x0, 0, 0, 2550, "#EEF1F8"), (0, 700, 0, 2550, "#EEF6EE"), (x0, 0, -150, 0, "#D8D0C0"))
    v.cut(CY, skip=("ty-", "ctx-wall", "ctx-post", "ctx-rail", "bn-", "bf-", "st-"), beyond=700)
    v.ghost("dr-handle", at=CY + 5, color=C_OUT)
    v.rect(t.WALKWAY_LEFT_X, t.WALKWAY_H - t.WALKWAY_GRATE_T, t.WALKWAY_LEFT_WIDE_W * 0.6, t.WALKWAY_GRATE_T, fc="#E8B050", hatch="xxx")
    v.line([x0, 700], [0, 0], lw=1.4)
    v.cl(CX, -120, CX, 2480)
    bot, up = ends(s)
    px, r = CX, 110
    top = bot + t.LT_OPERATOR_H
    body = [(-70, top - 2 * r - 20), (-125, top - 320), (-140, top - 620), (-115, top - 900), (-105, bot + 60), (-105, bot), (150, bot), (120, bot + 70), (60, bot + 80), (90, top - 900), (130, top - 620), (125, top - 320), (70, top - 2 * r - 20)]
    v.poly([(px + a, z) for a, z in body], fc="#A9CBE8", ec="#1A4D80", zorder=12)                 # from the side, walking in
    v.circle(px, top - r, r, fill=True, fc="#A9CBE8", ec="#1A4D80", lw=0.8, zorder=12)
    v.dv(v.x + (px - 200 - x0) * k, bot + t.LT_OPERATOR_H, up, f"{fmt_mm(round(t.LT_OPERATOR_HEADROOM))}\nHEADROOM", color="#208020", right=False, lbl_bg=True)
    v.text(px + 215, 1150, f"{fmt_mm(t.LT_OPERATOR_H)}\noperator\n(shoes)", color="#1A4D80")
    for a, z, q, c in ((-1140, 2330, "EXTERIOR", EXT), (565, 1720, "INTERIOR\n(DARKROOM)", INT)):
        v.text(a, z, q, fs=8.5, color=c, bold=True)
    v.text(-1130, -80, "FLOOR LEVEL", color=C_DIM)
    arrow(v, (-1310, 1500), (-900, 1500))
    v.text(-1310, 1640, "ENTER\n(from exterior)", color="#C06010", ha="left")
    arrow(v, (110, 1500), (560, 1500), color="#20A060")
    v.text(120, 1660, "EXIT\n(to interior /\ndarkroom)", color="#20A060", ha="left")
    v.lead(CX - t.LT_DRUM_OR, 1950, v.x + 3, v.y + (2100 - z0) * k, f"Single-opening C-shell\n~Ø{t.LT_DRUM_BORE} clear bore\nFlat black interior", color=C_DIM)
    v.text(-1310, 760, "DRUM REVOLVES ABOUT\nTHE VERTICAL AXIS —\nPUSH WALL TO\nENTER/EXIT", color=C_DIM, ha="left")
    v.text(CX + 25, -100, "CL DRUM AXIS (VERTICAL)", color=C_CL, ha="left")
    v.dv(v.x + (420 - x0) * k, bot, up, f"{fmt_mm(round(t.LT_DRUM_CLEAR_H))} CLEAR WALKING HEIGHT\n(cap to cap)", ref=(-50, -50))
    lo, hi = D.K.bounds(s.by["dr-handle"].solid)
    zh = round((lo[2] + hi[2]) / 2)
    v.dv(v.x + (640 - x0) * k, 0, zh, f"{zh}mm\nHANDLE CL", ref=-100)
    v.dv(v.x + (-1000 - x0) * k, 0, bot, f"{r1(bot)}\nDRUM\nFLOOR", ref=CX - 300, right=False)
    v.dv(v.x + (235 - x0) * k, 0, t.WALKWAY_H, f"{fmt_mm(t.WALKWAY_H)}\nDECK", ref=t.WALKWAY_LEFT_X, right=False)
    v.dh(CX - 400, CX + 400, 393, f"Ø{t.DRUM_D} HOUSING", ref=2234)
    v.dh(CX - 400, t.DOOR_FRAME_X0, 104, f"{r1(PAST)} PAST THE DOOR FRAME", ref=140, above=False)
    v.dh(0, t.PANEL_CENTER_T, 403, f"{fmt_mm(t.PANEL_CENTER_T)} PANEL\n(envelope)", ref=2234)
    G = 246
    v.text(-900, 2440, f"DRUM BODY TOP H={r1(up)}\nCLEAR WALKING HT={fmt_mm(round(t.LT_DRUM_CLEAR_H))}", color="#208020", ha="center")
    v.lead(0, 2312, G, 408, "door HEADER +\nheader plate\n(Detail C)")
    v.lead(CX + 100, up + 4, G, 350, "TOP CAP 5/16in (7.9mm) Al —\nSKF 6215 upper hub above")
    v.lead(CX + 120, bot - 4, G, 142, "BOTTOM CAP 5/16in (7.9mm) Al —\nSKF 6215 lower hub below")
    v.lead(-95, 960, G, 212, "INT. HANDLE (1871A65)\n(bolted to the\ncap-to-cap stile)")
    v.lead(24, 2208, G, 326, f"⅛in\nHDPE each face\n{r1(t.PANEL_CENTER_T - 2 * t.PANEL_SKIN_T)} CORE (ref)")
    v.lead(-28, 25, G, 122, "door-frame threshold\n(stile beyond)")
    v.lead(t.WALKWAY_LEFT_X + 340, t.WALKWAY_H - 8, G, 178, f"WALKWAY DECK — REMOVABLE\n(lifts out for transport;\nno swing interference)\n{fmt_mm(t.WALKWAY_GRATE_T)} grate at Z={fmt_mm(t.WALKWAY_H)}", color="#9A6A10")
    s.text(14, 96, f"PANEL SWINGS {t.SWING_LOCK_DEG}° ABOUT THE PIVOT (no slide) — see Sheet 4", fs=7, color="#1763C8", bold=True)
    # detail C: top seal
    X, G = 330, 452
    y, h, k = 306, 84, 0.42
    s.text(436, y + h + 2.5, "section at a corner zone  ·  EPDM on the header plate", fs=6, ha="center", va="bottom", color=C_DIM)
    s.title(436, y + h + 6, "DETAIL C — PANEL TOP SEAL (1:2.4)")
    c = s.view(X, y, 104, h, k, -132, 2192)
    c.cut(t.HEADER_PLATE_BOLT_YDS[1], skip=("sk-", "uc-", "ft-", "rib-"), pull=60)
    c.text(-110, 2212, "EXTERIOR", color=EXT, bold=True, ha="left")
    c.text(108, 2222, "INTERIOR", color=INT, bold=True)
    arrow(c, (-104, 2275), (-28, 2275))
    c.text(-124, 2252, "ext. light stopped\nby the plate", fs=5.8, color=WARN, ha="left")
    c.dv(442, ZT, t.C_HGT, fmt_mm(t.C_HGT - ZT), ref=30, right=False)
    c.lead(-52, 2374 + 4.8 / k, G, 388, "Container door header (assumed, measure)")
    c.lead(-18, 2350, G, 380, f"HEADER PLATE — ¼ × 4in flat bar,\nZ{fmt_num(t.HEADER_PLATE_Z0)}–{fmt_num(t.HEADER_PLATE_Z0 + t.HEADER_PLATE_H)} (Sheet 12 Detail B)")
    c.lead(-9, t.HEADER_PLATE_BOLT_Z, G, 362, f"M10×50 + rivet nut, {len(t.HEADER_PLATE_BOLT_YDS)} along the header")
    c.lead(-7, 2280, G, 350, f"{EPDM} EPDM,\ncompressed to {GAP}")
    c.lead(20, 2262, G, 335, "Leaf top rail — 2×1×0.120in RHS on edge (Sheet 8)")
    c.lead(-1, 2243, G, 325, "SLOT STRIP — ⅛in HDPE, riveted + sealed (Sheet 6)")
    c.lead(R - 1.5, 2205, G, 312, "Corner bay top beam — 2×2×0.120in RHS; the skins'\n9001K936 channels end just below (Sheet 20)")
    # detail D: cut seal
    y, h = 226, 58
    s.text(436, y + h + 2.5, f"plan section at the fixed↔swing joint (Yd{CUT} / Yd{FAR})", fs=6, ha="center", va="bottom", color=C_DIM)
    s.title(436, y + h + 6, "DETAIL D — VERTICAL CUT SEAL (1:2)")
    d = s.view(X, y, 104, h, k, -112, 122, look="top")
    d.cut(1000, skip=("ctx-", "se-fix", "df-", "la-", "bn-strike"), fasteners=False)
    d.text(-70, 180, "EXTERIOR", color=EXT, bold=True)
    d.text(98, 160, "INTERIOR", color=INT, bold=True)
    d.lead(48, 215, G, 282, "Free-edge STILE, 2×2×0.120in RHS —\nswings (the joint opens)")
    d.lead(30, 176.6, G, 264, "EPDM cut-seal bulb across the 6mm running\ngap — bonded to the fixed edge, compressed\nby the shut stile (the stile dips 2.9mm\nin the first degree)", color=D.SEAL)
    d.lead(34, 140, G, 236, "FIXED left box — 4mm welded tube\n+ 12mm ply (bolted to the door frame)")
    # detail B: bottom seal
    y, h, k = 72, 132, 0.36
    s.text(436, y + h + 2.5, "section through the near corner bay (Yd 230.4–649.2)  ·  pull-out apron in place", fs=6, ha="center", va="bottom", color=C_DIM)
    s.title(436, y + h + 6, "DETAIL B — PANEL BOTTOM SEAL (1:2.8)")
    b = s.view(X, y, 104, h, k, -130, -20)
    b.cut(440, skip=("al-", "ctx-wall", "pv-", "ph-"), fasteners=False)
    b.text(-70, 262, "EXTERIOR", color=EXT, bold=True)
    b.text(80, 100, "INTERIOR", color=INT, bold=True)
    arrow(b, (-108, 222), (2, 222))
    b.text(-108, 178, "ext. light\nstopped by the\npull-out strip", fs=5.8, color=WARN, ha="left")
    b.dv(425, 0, ZS, f"{fmt_mm(ZS)}\ncorner gap", ref=30, right=False, lbl_bg=True)
    b.lead(10, 338, G, 200, "Fan-B ply band (18mm, bare)\non the beam (Sheet 13)", color="#6B4A10")
    b.lead(R - 1.5, 308, G, 186, "Leaf bottom beam — 2×2×0.120in RHS\n(corner bay bottom at the step line)")
    b.lead(12, 264, G, 170, "LIP cleat B1 (ply) — downstand under the\nleaf; the strip top butts it (Sheet 16)")
    b.lead(12, 215, G, 154, "B2 batten on the strip — door-side span\nlatches bridge B1 ↔ B2 (Sheet 16)")
    b.lead(33, 175, G, 138, "PULL-OUT strip (removable) — lifts out\nof the chamfer for the transport swing")
    b.lead(33, 118, G, 122, "FIXED apron base — 45° chamfer\nseat + EPDM (never moves)")
    b.lead(-26 + 3.6 / k, 25, G, 104, "Door-frame threshold (2×1×0.120in RHS,\nX-40.4..-15) — no seal lip")
    return s


def sheet4():
    s = Sheet(4, "ROTATING TRANSPORT + SWING CLEARANCE vs FILM-PLANE LEFT MECHANISM (PLAN)", f"PLAN VIEW 1:9 · CUT AT Z{AA}, AT THE PIVOT Z{fmt_num(AH)}", drum=True)
    k, x0, y0 = 1 / 9, -1000, -110
    v = s.view(96, 70, 340, 300, k, x0, y0, "SWING CLEARANCE vs FILM-PLANE LEFT MECHANISM  (plan, looking down)", look="top")
    v.bands((0, 1880, 0, W, "#EEF6EE"))
    v.cut(AA, ["ctx-wall", "bn-", "bf-", "df-stile", "ctx-post"], skip=("bn-back", "bn-sleeve"), fasteners=False, zorder=8)
    v.line([0, 0], [-40, W + 40], color=C_CL, lw=1.2, ls=(0, (6, 4)), zorder=9)
    for y in (t.FP_Y_MIN, t.FP_Y):
        v.rect(t.RAIL_X_L, y - 17, 1880 - t.RAIL_X_L, 34, fc="#B0B0B8", lw=0.7, zorder=3)
    v.rect(t.RAIL_X_L - 27, t.FP_Y_MIN - 27, 54, 54, fc="#5A5A62", zorder=7)
    v.rect(t.RAIL_X_L - 13, t.FP_Y_MIN, 26, t.FP_Y + 38 - t.FP_Y_MIN, fc="#D09050", ls=(0, (4, 2)), alpha=0.7, zorder=5)
    leafs = [q for q in s.parts if q.moves and not q.key.startswith(("ctx-", "ty-", "w-", "ph-", "se-side"))]
    for q in leafs:
        lo, hi = D.K.bounds(q.solid)
        z = AH if q.key.startswith("hb-") else AA
        if lo[2] < z < hi[2]:
            for loops in D.K.slice(q.solid, 2, z, 0, 1):
                v.face(q, loops, hatch=False, lw=0.6, zorder=4)
                for loop in loops[:1]:
                    v.poly([swung(*a, t.SWING_LOCK_DEG) for a in loop], fc="#9DB8E0", ec="#1763C8", lw=0.7, alpha=0.75, zorder=6)
    v.cut(AH, ["pv-post"], fasteners=False, zorder=10)
    arc = [swung(0, D.YS0, a) for a in range(t.SWING_LOCK_DEG + 1)]
    v.line(*zip(*arc), color="#1763C8", lw=1.2, ls=(0, (4, 2)), zorder=11)
    c = swung(CX, CY, t.SWING_LOCK_DEG)
    v.text(*c, f"SWUNG {t.SWING_LOCK_DEG}°\n(door clears +{fmt_mm(t.SWUNG_DOOR_CLEARANCE_MM)})", fs=7.5, color="#1763C8", bold=True)
    v.text(CX, CY, "CAMERA\n(deployed)", fs=7.5, color=C_DIM, bg=True)
    for x, y, n in ((t.RAIL_X_L, 500, 1), (t.RAIL_X_L, 1990, 1), (45, CY, 2)):
        v.circle(x, y, 48, fill=True, fc="white", ec="#1763C8", lw=2, zorder=14)
        v.text(x, y, str(n), fs=10, color="#1763C8", bold=True)
    v.text(1000, -60, "near wall (Yd=0)", color=C_DIM)
    v.text(1000, W + 90, f"far wall (Yd={W})", color=C_DIM)
    v.text(-130, W + 60, "door plane X=0", fs=7, color=C_CL, ha="right")
    v.text(1500, t.FP_Y_MIN + 50, "brace-cage beam →", color=C_DIM)
    v.lead(t.RAIL_X_L - 10, 720, 90, 140, f"left rails X={t.RAIL_X_L}\nREMOVABLE\n(struck for transport —\ndrop-in saddles)", ha="right", color="#8A5A10")
    v.lead(t.PIVOT_X + 30, FAR + 30, 260, 366, "PIVOT POST Ø89 (= film far-left post)", color=VIOLET)
    v.lead(PX - 90, D.PY - 25, 90, 356, f"HINGE BRACKET, 3 up the post, shown\ndeployed and swung: welded to the\nleaf's pivot-edge stile and to the\nhub tube that turns on the post.\nCut here at Z{fmt_num(AH)}, through the top\none (Sheets 2 and 14)", ha="right")
    low = min(swung(x, y, t.SWING_LOCK_DEG)[0] for x in (t.BAY_FRONT_X,) for y in (t.DRUM_CAGE_YD_L, t.DRUM_CAGE_YD_R))
    v.dh(t.CARGO_DOOR_INNER_X, low, 364, f"door clears {fmt_mm(t.SWUNG_DOOR_CLEARANCE_MM)}", ref=(300, swung(t.BAY_FRONT_X, t.DRUM_CAGE_YD_R, t.SWING_LOCK_DEG)[1]))
    v.lead(t.CARGO_DOOR_INNER_X, 330, 90, 96, "inner face of the\nclosed cargo doors", ha="right", color=C_DIM)
    s.notes(["ROTATION TRANSPORT",
             f"The panel + drum SWING ~{t.SWING_LOCK_DEG}° about the vertical pivot (the film far-left post), pulling the punch-out bay inboard of the door plane so the cargo doors close (clears the closed doors' inner face by +{fmt_mm(t.SWUNG_DOOR_CLEARANCE_MM)} and the nearest fixed part, the door frame's header plate, by {fmt_mm(t.SWUNG_HEADER_CLEARANCE_MM)}).",
             f"1. The swinging cage transitions the X={t.RAIL_X_L} rail plane, so the two LEFT film rails (TL+BL) are REMOVABLE — lifted out (drop-in saddles) for the swing, re-seated to datum after. The far-left film post IS the Ø89 pivot.",
             f"2. The swing clears the door-end walkway brackets at Z (cage underside Z{t.LT_CAGE_BOT} over the Z{t.WALKWAY_H - t.WALKWAY_GRATE_T} bracket tops); the left walkway + door-end near-deck section lift out.",
             "OPERATING: full symmetric film-plane travel is restored.",
             f"TEARDOWN: strike the left rails → lift the left walkway + near-deck section → unlatch → swing {t.SWING_LOCK_DEG}° → engage top+bottom wall stays → close doors."])
    return s


def sheet5():
    k = 0.8
    s = Sheet(5, "INTERIOR PULL HANDLE — McMASTER 1871A65 ON THE JAMB (SECTION + FACE VIEW)", "SECTION + FACE VIEW 1:1.25 · DETAIL 2:1 (inch stock inch-first)")
    s.title(279, 420, "INTERIOR PULL HANDLE — McMaster 1871A65, AS BOUGHT", fs=11)
    s.text(279, 417, "off-the-shelf · the same handle as the interior drum handle · no fabrication — 4 rivnuts in the jamb", fs=7, ha="center", color=C_DIM)
    Y, Z, L, FT, FW = t.HP_PULL_HANDLE_YD, t.HP_PULL_HANDLE_Z, t.HP_PULL_HANDLE_L, t.HP_PULL_HANDLE_FOOT_T, t.HP_PULL_HANDLE_FOOT_W
    face, z0 = R + t.PANEL_SKIN_T, Z - 208
    zs = sorted(D.handle_zs(), reverse=True)
    v = s.view(118, 66, 116, 332, k, -14, z0, "VIEW A — SECTION ALONG THE JAMB")
    v.cut(Y, ["lf-jamb-near", "cs-int", "ph-"])
    v.lead(R - 6, zs[0], 100, 374, "M6 RIVNUT (0.7–4.2mm grip)\n(set in the RHS wall from outside,\nbefore the skin goes on)", ha="right")
    v.lead(face - 1, Z + 40, 178, 284, f"⅛in ({round(t.PANEL_SKIN_T, 1)}mm)\nHDPE interior\nskin", color=STEELY)
    v.lead(1.5, Z - 160, 100, 120, f"near center-zone JAMB\n{fmt_tube(R, R, t.LT_FRAME_T)}\nsteel RHS (hollow)", ha="right")
    v.lead(face + FT + 4, zs[1], 262, 384, f"M6 × {fmt_mm(t.HP_PULL_HANDLE_SCREW_L)} hex, 18-8\n2 per tab = 4 per handle")
    v.lead(face + FT, Z + L / 2 - 50, 262, 322, f"flat end tab {FT / 25.4:.2f}in ({round(FT, 1)}mm) thick")
    v.lead(face + t.HP_PULL_HANDLE_STANDOFF - 3, Z + 20, 262, 254, "McMaster 1871A65\nØ½in steel rod, bent,\nflat end tabs — matte black")
    v.dv(222, zs[1], zs[0], fmt_stock(t.HP_PULL_HANDLE_HOLE_PITCH), ref=face + FT + 6, right=True, lbl_bg=True)
    v.dh(face, face + t.HP_PULL_HANDLE_STANDOFF, 86, f"{fmt_stock(t.HP_PULL_HANDLE_STANDOFF)} off the face", ref=(Z - 170, Z - 60), above=False)
    y0, y1 = t.HP_JAMB_YD_L, t.HP_JAMB_YD_L + R
    w = s.view(398, 66, 88, 332, k, 620, z0, "VIEW B — FROM THE INTERIOR", look="left")
    w.see(["cs-int", "ph-", "lf-jamb-near"], fasteners=True)
    w.hidden("lf-jamb-near", color=C_OUT)
    w.dv(386, Z - t.HP_PULL_HANDLE_HOLE_SPAN / 2, Z + t.HP_PULL_HANDLE_HOLE_SPAN / 2, f"{fmt_stock(t.HP_PULL_HANDLE_HOLE_SPAN)} outer holes", ref=Y, right=False)
    w.dv(374, Z - L / 2, Z + L / 2, f"{fmt_stock(L)} overall (scaled)", ref=Y - FW / 2, right=False)
    w.dh(y0, Y, 66, r1(Y - y0), ref=Z - 200, above=False)
    w.dh(y0, y1, 59, f"{fmt_stock(R)} jamb", ref=Z - 200, above=False)
    w.dh(Y - FW / 2, Y + FW / 2, 391, f"{fmt_mm(FW)} tab (scaled)", ref=Z + L / 2, lbl_bg=True)
    w.lead(Y + 3, zs[1], 494, 350, "4× screw heads on\nthe two flat tabs —\nboth tabs land on the\njamb, 8.4mm from its CL")
    d = s.view(262, 96, 84, 130, 2, 34, zs[1] - 20, "ONE TAB, 2:1")
    d.cut(Y, ["lf-jamb-near", "cs-int", "ph-"])
    d.lead(R + 0.8, zs[1] - 9, 352, 112, "skin drilled clear of\nthe rivnut flange", color=STEELY)
    s.notes(["PULL HANDLE — FIT + LOAD PATH",
             "1. Bought, not made: McMaster 1871A65 (unthreaded-through-hole-mount round pull handle) — the same part as the drum handle (Light-Trap Sheet 11). The 12.13in hole span, 1.00in pitch, 0.27in tab and 2.06in height are from the McMaster drawing; the overall length and tab width are scaled from it — confirm at receipt.",
             f"2. Set 4× M6×1.0 twist-resistant steel rivnuts (0.7–4.2mm grip) in the jamb's interior RHS wall ({fmt_dia(t.HP_RIVNUT_DRILL_D)} drill) at the handle's hole pattern BEFORE the {fmt_stock(t.PANEL_SKIN_T)} skin goes on; drill the skin clear of each rivnut flange.",
             f"3. Screw the handle on with 4× M6 × {fmt_mm(t.HP_PULL_HANDLE_SCREW_L)} hex-head screws (ISO 4017, 18-8 — the spray/electrical pack) ({fmt_mm(round(t.HP_PULL_HANDLE_SCREW_L - FT - t.PANEL_SKIN_T - t.HP_RIVNUT_FLANGE_T))} of thread in each rivnut). The pull load goes tab → screws → rivnuts → the STEEL jamb, never the HDPE skin.",
             "4. Matte black keeps the interior optically dead (stray-light control for the pinhole)."])
    return s


def stations(v, key):
    """A dot on every rivet of this skin: its hole is too small to see at the sheet's scale."""
    h, up = v.look[0], v.look[2]
    for j in v.s.js:
        if key in j.through and j.cat["kind"] == "rivet":
            v.circle(j.at[h], j.at[up], 7, fill=True, fc=C_OUT, ec="none")


def sheet6():
    k = 1 / 12
    s = Sheet(6, "HDPE SURROUND — FLAT-PATTERN CUT SHEETS (9 PIECES)", "DRAWN TO SCALE 1:12 (isotropic) · SCALE OFF THE 500mm BAR")
    s.MONO = True
    s.title(279, 416, "HDPE SURROUND — FLAT-PATTERN CUT SHEETS  (developed flat; not the assembled bay)", fs=10.5)
    y, H2, half = 208, ZT - ZC, D.OPEN_W / 2
    for x, key, look, q in ((30, "cs-ext", "right", "EXTERIOR FACE SKIN"), (170, "cs-int", "left", "INTERIOR FACE SKIN")):
        a = YR + 40 if look == "right" else YL - 40
        v = s.view(x, y, (YR - YL + 80) * k, (H2 + 40) * k, k, a, ZC - 20, look=look)
        v.see([key], fasteners=False)
        lo, hi = t.HP_FACE_OPEN_Z
        sg = v.sx
        (e0, e1), top = (t.HP_FACE_SKIN_EXT_YD, t.HP_FACE_SKIN_EXT_Z1) if key == "cs-ext" else (t.HP_FACE_SKIN_INT_YD, ZT)
        l, m = (e1, e0) if sg < 0 else (e0, e1)
        s.text(x + 47, y + 186, q, fs=8, bold=True, ha="center", va="bottom")
        s.text(x + 47, y + 184.5, '1/8" HDPE · center zone', fs=6.4, ha="center", color=C_DIM)
        v.text(CY, (lo + hi) / 2, "PERSONNEL OPENING\n(trim to housing\n— Sheet 2 / 7)", color=C_DIM)
        v.dh(CY - sg * half, CY + sg * half, v.y + (hi + 60 - ZC) * k, f"{D.OPEN_W}mm personnel opening", lbl_bg=True)
        v.text(CY, hi + 200, f"≥ drum 80° passage (~{fmt_mm(t.LT_PASSAGE_W)}, §3.1)\n— operator fits", fs=6, bg=True, color=C_DIM)
        v.dv(v.x + abs(m - a) * k - 14, lo, hi, f"{fmt_mm(hi - lo)} opening ht", right=True, lbl_bg=True)
        v.dv(v.x + abs(m - a) * k - 26, ZC, lo, f"{D.OPEN_MARGIN}mm btm margin", right=True, lbl_bg=True)
        v.dh(l, CY - sg * half, v.y + 26, f"{fmt_mm(abs(l - CY) - half)}", lbl_bg=True, shift=-2 if key == "cs-int" else 0)
        v.dv(x - 6, ZC, top, fmt_mm(top - ZC), ref=l, right=False)
        v.dh(l, m, y - (11 if key == "cs-ext" else 4), fmt_mm(round(e1 - e0, 1)), ref=ZC, above=False)
        stations(v, key)
        if key == "cs-ext":
            n = t.HP_FACE_SKIN_NOTCH
            v.dh(l, l + sg * n, y + (top - ZC + 60) * k, fmt_mm(n), ref=top)
            v.dv(v.x + abs(m - a) * k + 5, top - n, top, f"{fmt_mm(n)}\nnotch", ref=m - sg * n, right=True)
            s.text(x + 47, y - 18, f"2× {len([j for j in s.js if 'cs-ext' in j.through]) // 2} rivets Ø{t.LT_RIVET_HOLE} @ {fmt_mm(t.LT_RIVET_PITCH)}, into the cage's back posts", fs=6, ha="center", color="#7A5A20")
            zs = sorted({j.at[2] for j in s.js if key in j.through})
            v.dv(v.x + abs(m - a) * k + 5, ZC, zs[0], r1(zs[0] - ZC), ref=m, right=True)
            v.dv(v.x + abs(m - a) * k + 5, zs[0], zs[-1], row(zs), ref=m, right=True)
            ys = sorted({round(j.at[1], 2) for j in s.js if key in j.through}, key=lambda q: abs(q - l))
            for p, q in ((l, ys[0]), (ys[1], m)):
                v.dh(p, q, y - 3, r1(abs(p - q)), ref=ZC, above=False)
        else:
            ys, zs, zr = t.HP_FACE_SKIN_INT_RIVET_YDS, t.HP_FACE_SKIN_INT_RIVET_ZS, t.HP_FACE_SKIN_TOP_RIVET_Z
            v.dv(v.x + abs(m - a) * k + 5, ZC, zs[0], fmt_mm(zs[0] - ZC), ref=m, right=True)
            v.dv(v.x + abs(m - a) * k + 5, zr, ZT, fmt_mm(round(ZT - zr, 1)), ref=m, right=True)
            v.dh(ys[0] if sg > 0 else ys[1], l, y + (H2 + 60) * k, fmt_mm(round(ys[0] - e0, 1)), ref=ZT)
            v.dh(ys[0], ys[1], y + (H2 + 60) * k, r1(ys[1] - ys[0]), ref=ZT)
            v.dv(v.x + abs(m - a) * k + 5, zs[0], zs[-1], row(zs), ref=m, right=True)
            top_row = sorted(j.at[1] for j in s.js if key in j.through and abs(j.at[2] - zr) < 0.1)
            for p, q, txt in ((l, top_row[0], r1(top_row[0] - l)), (top_row[0], top_row[-1], row(top_row))):
                v.dh(p, q, v.y + (zr - 70 - ZC + 20) * k, txt, ref=zr, shift=1 if p == l else 0)
            grip = sorted((c for c, r in K.holes(s.by[key].solid, 0) if r > 5), key=lambda c: c[2])
            gz = [c[2] for c in grip]
            for p, q in zip([ZC, *gz], gz):
                v.dv(v.x + (gz and grip[0][1] - a) * k + 14, p, q, r1(q - p), ref=grip[0][1], right=False, perpendicular=q - p < 100, fs=5.8)
            v.dh(l, grip[0][1], v.y + (sum(gz) / 4 - ZC + 20) * k, r1(grip[0][1] - l), ref=(gz[1], gz[2]), shift=7)
            for c, r in K.holes(s.by[key].solid, 0):
                if r > 5:                                  # Ø13 at 1:12: the hidden-line view loses it
                    v.circle(c[1], c[2], r, fc="white", ec=C_OUT, lw=0.8, zorder=9)
            v.lead(grip[0][1], gz[2], x - 10, y + 128, f"4× {fmt_dia(round(2 * K.holes(s.by[key].solid, 0)[[c for c, _ in K.holes(s.by[key].solid, 0)].index(grip[0])][1], 1))}, pull-handle\nbolts, {r1(grip[0][1] - l)} in", fs=6, ha="right")
            s.text(x + 47, y - 13, f"2× {len(zs)} rivets Ø{t.LT_RIVET_HOLE} @ {fmt_mm(t.HP_FACE_SKIN_INT_RIVET_P)} into the jambs · {t.HP_FACE_SKIN_TOP_RIVET_N} @ {fmt_mm(t.HP_FACE_SKIN_TOP_RIVET_P)} into the cage's back rail", fs=6, ha="center", color="#7A5A20")
    c0, c1 = t.LT_CAGE_BOT, t.LT_CAGE_TOP
    dep = -t.BAY_FRONT_X
    for x, key, q in ((320, "by-near", "BAY NEAR\nYd WALL"), (440, "by-far", "BAY FAR\nYd WALL")):
        v = s.view(x, y, (dep + 60) * k, (c1 - c0 + 40) * k, k, t.BAY_FRONT_X - 30, c0 - 20)
        v.see([key], fasteners=False)
        stations(v, key)
        v.text(t.BAY_FRONT_X / 2, 1260, q, fs=8, bold=True, bg=True)
        v.text(t.BAY_FRONT_X / 2, 1090, '1/8" HDPE · punch-out bay', color=C_DIM, bg=True)
        v.dh(t.BAY_FRONT_X, t.BAY_FRONT_X + t.LT_BAY_EDGE_RIVET_IN, y + (c1 - c0 + 100) * k, fmt_stock(t.LT_BAY_EDGE_RIVET_IN), ref=c1)
        v.lead(t.BAY_FRONT_X + t.LT_BAY_EDGE_RIVET_IN, 1820, x + 22, y + 148, "MOUTH EDGE — rivet\nthrough the edge angle\nand the post", bbox=dict(fc="white", ec="none", pad=1))
        v.dv(x - 6, c0, c1, fmt_mm(c1 - c0), ref=t.BAY_FRONT_X, right=False)
        v.dh(t.BAY_FRONT_X, t.BAY_BACK_X, y - 11, f"{fmt_mm(dep)} (bay depth)", ref=c0, above=False)
        at = [j.at for j in s.js if key in j.through]
        zs = sorted({q[2] for q in at if abs(q[0] - t.BAY_FRONT_X - t.LT_BAY_EDGE_RIVET_IN) < 0.1})
        lo, hi = min(q[2] for q in at), max(q[2] for q in at)
        xs = sorted(q[0] for q in at if q[2] == lo)
        for p, q, txt in ((t.BAY_FRONT_X, xs[0], r1(xs[0] - t.BAY_FRONT_X)), (xs[0], xs[-1], row(xs))):
            v.dh(p, q, y - 3, txt, ref=c0, above=False)
        side = x + (dep + 30) * k
        for p, q in ((c0, lo), (hi, c1)):
            v.dv(side + 4, p, q, r1(q - p), ref=xs[-1], right=True)
        for p, q, txt in ((c0, zs[0], r1(zs[0] - c0)), (zs[0], zs[-1], row(zs))):
            v.dv(side + 13, p, q, txt, ref=t.BAY_BACK_X, right=True)
    y = 93
    cw = (t.DRUM_CAGE_YD_L - D.SK, t.DRUM_CAGE_YD_R + D.SK)
    for x, key, q, at in ((30, "by-roof", "UPPER (ROOF) CAP", "top"), (170, "by-floor", "LOWER (FLOOR) CAP", "bottom")):
        v = s.view(x, y, (cw[1] - cw[0] + 80) * k, (dep + 40) * k, k, cw[1] + 40, t.BAY_FRONT_X - 20, look="deck")
        v.see([key], fasteners=False)
        stations(v, key)
        mid = x + (cw[1] - cw[0] + 80) * k / 2
        s.text(mid, y + (dep + 40) * k + 7, q, fs=8, bold=True, ha="center", va="bottom")
        s.text(mid, y + (dep + 40) * k + 5.5, '1/8" HDPE · plain plate', fs=6.4, ha="center", color=C_DIM)
        v.circle(CY, CX, t.LT_HOUSING_R, ls=(0, (2, 3)), color="#333333")
        v.text(CY, CX, "NO CUT-OUT\nhousing skin butts\nthe cap underside\n(caulk seal)", color=C_DIM, bg=True)
        v.dv(x - 6, t.BAY_FRONT_X, 0, fmt_mm(dep), ref=cw[1], right=False)
        v.dh(cw[1], cw[0], y - 11, r1(cw[1] - cw[0]), ref=t.BAY_FRONT_X, above=False)
        at = [j.at for j in s.js if key in j.through]
        front, side = min(q[0] for q in at), (min(q[1] for q in at), max(q[1] for q in at))
        ys = sorted((q[1] for q in at if q[0] == front), reverse=True)
        xs = sorted(q[0] for q in at if q[1] == side[0])
        for p, q, txt in ((cw[1], ys[0], r1(cw[1] - ys[0])), (ys[0], ys[-2], row(ys[:-1])), (ys[-2], ys[-1], r1(ys[-2] - ys[-1])), (ys[-1], cw[0], r1(ys[-1] - cw[0]))):
            v.dh(p, q, y - 3, txt.replace("-", ""), ref=t.BAY_FRONT_X, above=False, shift=3 if q == cw[0] else 0)
        px = x + (cw[1] - cw[0] + 40) * k
        v.dv(px + 4, t.BAY_FRONT_X, front, r1(front - t.BAY_FRONT_X), ref=ys[-1], right=True)
        for p, q, txt in ((t.BAY_FRONT_X, xs[0], r1(xs[0] - t.BAY_FRONT_X)), (xs[0], xs[1], r1(xs[1] - xs[0])), (xs[1], xs[-1], row(xs[1:]))):
            v.dv(px + 12, p, q, txt, ref=cw[0], right=True, shift=-2 if q == xs[0] else 0)
        for p, q in ((cw[1], side[1]), (side[0], cw[0])):
            v.dh(p, q, y + (dep + 20) * k + 3, r1(p - q), ref=0)
    x = 326
    for q, (p0, p1) in zip(("far", "center", "near"), reversed(t.HP_SLOT_STRIP_YDS)):
        zb, sta = t.HP_SLOT_STRIP_CAP_Z if q == "center" else t.HP_SLOT_STRIP_Z[0], t.hp_slot_strip_rivets(p0, p1)
        v = s.view(x, 116, (p1 - p0 + 24) * k, 8, k, p1 + 12, zb - 12, look="right")
        v.see([f"ss-{q}"], fasteners=False)
        mid = x + (p1 - p0 + 24) * k / 2
        v.dh(p1, p0, 103, fmt_mm(round(p1 - p0, 1)), ref=zb, above=False)
        zs = [z for z in t.HP_SLOT_STRIP_RIVET_ZS if z > zb]
        for u, w in zip([t.HP_SLOT_STRIP_Z[1], *reversed(zs)], reversed(zs)):
            v.dv(x + (p1 - p0 + 12) * k + 4, w, u, r1(u - w), ref=p0, right=True, shift=0 if u in zs else 6)
        for u, w, txt in ((p1, sta[-1], r1(p1 - sta[-1])), *([] if q == "near" else [(sta[-1], sta[0], row(sta))])):
            v.dh(u, w, 111, txt, ref=zb, above=False)
        mid_hole = sta[len(sta) // 2]
        v.cl(mid_hole, zb - 8, mid_hole, t.HP_SLOT_STRIP_Z[1] + 8)
        v.dv(x - 4, zb, t.HP_SLOT_STRIP_Z[1], fmt_mm(round(t.HP_SLOT_STRIP_Z[1] - zb, 1)), ref=p1, right=False)
        if q == "near":
            a, b, up = t.HP_SLOT_STRIP_NOTCH
            v.dh(a, p0, 111, fmt_mm(round(a - p0, 1)), ref=zb, above=False)
            v.lead(b - 10, zb + up, x + (p1 - b + 22) * k, 93, f"notch {fmt_mm(b - a)} × {fmt_mm(up)}\n(transport eye)", fs=5.8, ha="center", va="top", relpos=(0.5, 1))
        s.text(mid, 131, f"SLOT STRIP, {q.upper()}", fs=7, bold=True, ha="center")
        s.text(mid, 127, f"{len(sta)} a row @ {fmt_mm(round(sta[1] - sta[0], 1))}, {1 if q == 'center' else 2} row{'' if q == 'center' else 's'}", fs=5.8, ha="center", color="#7A5A20")
        x += (p1 - p0 + 24) * k + 20
    s.scale_bar(330, 88, 500, k, "0        250       500 mm")
    s.text(320, 150, f"Holes: Ø{t.LT_RIVET_HOLE} @ {fmt_mm(t.LT_RIVET_PITCH)} — caps and walls into the cage rails and posts,\nmouth edge through the angle's upstand and the post.", fs=6.6)
    s.notes(["HDPE SURROUND — FABRICATION NOTES",
             "1. Material: ⅛in black UV-HDPE sheet — US Plastics 46684; interior face flat-black.",
             "2. 9 pieces: 2 center-zone face skins · 2 bay Yd side walls · upper + lower floor/roof caps · 3 slot-strip pieces (from offcuts).",
             "3. Bay = 4-wall corner-welded box (extrusion-welded seams); caps close the top + bottom.",
             f"4. Side walls + caps stop at the panel plane ({fmt_mm(dep)} deep): each side wall's back edge butts its center-zone jamb (SHEET 8) with a DP8010 bead.",
             f"5. Rivet each wall/skin lap to the drum CAGE posts/rails (welded into the panel frame) — FRONT + SIDE faces — with 1/8\" 18-8 SS blind rivets @ {fmt_mm(t.LT_RIVET_PITCH)} (drill Ø{t.LT_RIVET_HOLE}). Cage/rivet lap detail → SHEET 7. Each bay wall's MOUTH edge rivets through the 1 × 1 × 1/8in edge-angle upstand and the cage post's side wall, ½in (12.7mm) in (angle + HDPE + wall = {r1(t.LT_BAY_EDGE_L_T + t.BAY_WALL_T + t.LT_FRAME_T)}mm, the longer 97525A435); the angle's post leg rivets to the post's front face on the same stations (Sheet 2).",
             f"6. Caps are PLAIN plates (no cut-out): they sit on the OUTSIDE of the top/bottom frame beams and blind-rivet to them; the housing outer skin's top/bottom edge butts the cap underside + a caulk bead seals it (Detail A, SHEET 7). The caps are riveted, not extrusion-welded; no neoprene. At the two open front corner posts the first rivet of each row stands {fmt_mm(40 + t.BAY_CAP_RIVET_SHIFT)} from the corner, on the rail, not over the post.",
             "7. Personnel opening trimmed to the housing at assembly — align to SHEET 2 (plan).",
             f"8. Exterior face skin: between the bay walls and under the roof cap, 1mm clear all round, flat on the cage's back posts; both top corners notched for the cage's side rails. Interior face skin: flat on the frame, 1mm clear of the corner-skin channels. {t.HP_FACE_SKIN_INT_RIVETS} rivets as note 5: {t.HP_FACE_SKIN_INT_RIVET_N} down each jamb @ {fmt_mm(t.HP_FACE_SKIN_INT_RIVET_P)}, {t.HP_FACE_SKIN_TOP_RIVET_N} into the cage's back top rail @ {fmt_mm(t.HP_FACE_SKIN_TOP_RIVET_P)} (Z{fmt_num(t.HP_FACE_SKIN_TOP_RIVET_Z)}; the leaf top rail stands behind). One unbroken DP8010 bead up both jambs and across the back posts and rail. Press the skin to the rail while they set. Fit it before the pull handle.",
             f"9. Slot strip: on the exterior face over the {t.LT_CAGE_TOP_CLR}mm slot under the leaf top rail, stile to stile, below the top EPDM. Rivets as note 5: top row Z{fmt_num(t.HP_SLOT_STRIP_RIVET_ZS[1])} into the rail, lower row Z{fmt_num(t.HP_SLOT_STRIP_RIVET_ZS[0])} into the corner beams. "
             f"Middle hole of each row Ø{t.LT_RIVET_HOLE}, the others slots {t.HP_SLOT_STRIP_SLOT_L}mm long. Bed on black silicone, not DP8010 (the strip slides on its slots); the same bead along the roof cap and in the {t.HP_SLOT_STRIP_GAP}mm joints over the jambs. The near piece's lower edge is notched {fmt_mm(t.HP_SLOT_STRIP_NOTCH[1] - t.HP_SLOT_STRIP_NOTCH[0])} × {fmt_mm(t.HP_SLOT_STRIP_NOTCH[2])} round the transport eye, and the beam rivet beside the notch sits {fmt_mm(t.HP_SLOT_STRIP_NUDGE)} further along."])
    return s


def sheet7():
    k = 2
    s = Sheet(7, "HDPE SURROUND — HOUSING JOIN & FRAME RIVET DETAILS", "ENLARGED SECTIONS 2:1, TRUE THICKNESS", drum=True)
    top, x0 = t.LT_CAGE_TOP, t.BAY_FRONT_X
    y = 130
    v = s.view(84, y + 40, 170, 190, k, x0 - 4, top - 84)
    s.title(164, y + 247, "DETAIL A — CAP → FRAME + SKIN JOIN")
    s.text(164, y + 243, "vertical section (roof shown) · looking along the bay's mouth", fs=6.6, ha="center", color=C_DIM)
    at = t.DRUM_CAGE_YD_L + 40 + 7 * t.LT_RIVET_PITCH
    v.cut(at, ["by-roof", "cg-rail-y-", "dr-header-out"], pull=1)
    xs = sorted(x for loops in D.K.slice(s.by["dr-header-out"].solid, 1, at, 0, 2) for q in loops for x, z in q)
    for x, sg in ((xs[0], -1), (xs[-1], 1)):
        v.poly([(x, top), (x + sg * 5, top), (x, top - 5)], fc="#8A6A2B", zorder=9)
    v.dv(80, top, top + t.BAY_WALL_T, "⅛in", ref=x0, right=False)
    v.lead(x0 + 30, top + t.BAY_WALL_T, 150, 362, "plain floor/roof CAP ⅛in HDPE\n(no cut-out — sits on the frame)", color=STEELY)
    v.lead(x0 + 8, top - 4.5, 74, 326, f"1/8\" 18-8 SS blind rivet · cap → beam OUTER wall\n(blind head sets inside the RHS hollow) @ {fmt_mm(t.LT_RIVET_PITCH)}", ha="right")
    v.lead(x0 + 1, top - 40, 74, 290, "frame top/bottom BEAM 2×2×0.120in SHS\n(HOLLOW — cap rivets to its outer wall)", ha="right")
    v.lead(xs[-1] + 2, top - 2, 260, 326, "silicone CAULK fillet\n(skin edge ↔ cap seal)", color="#8A5A2B")
    v.lead(xs[-1], top - 40, 260, 280, "Ø800 housing OUTER SKIN 3/16in HDPE\nextends to the beam outer face (Sheet 2/9)\n— top/bottom edge BUTTS the cap")
    v.lead(xs[-1], top - 76, 260, 222, "housing skin is SECURED lower down —\nlapped + riveted to the drum cage\n(SEE DETAIL B · plan Sheet 2)")
    # B: the two faces of the lap
    X = 374
    s.title(X + 61, y + 247, "DETAIL B — SURROUND → FRAME RIVET LAP")
    s.text(X + 61, y + 243, "plan sections, exterior at the foot · face skin on the back post, side skin on the front post", fs=6.6, ha="center", color=C_DIM)
    yl = t.DRUM_CAGE_YD_L
    b = s.view(X, y + 132, 122, 104, k, yl + 52, -20, look="deck")
    z = ZC + 60 + 12 * t.LT_RIVET_PITCH
    b.cut(z, ["cs-ext"], zorder=3, fasteners=False)
    b.cut(z, ["cg-post", "by-near", "lf-jamb-near"], pull=1)
    for j in s.js:
        if j.name == "Surround rivet" and abs(j.at[2] - z) < 1 and j.at[1] < CY:
            symbol(b, j, (j.at[1], j.at[0]), (j.d[1], j.d[0]))
    b.lead(yl + 40, -2, X - 8, y + 150, "HDPE surround lap\n⅛in skin/wall", ha="right", color=STEELY)
    b.lead(yl + 8, -5, 500, y + 172, f"1/8\" 18-8 SS blind rivet\nMcMaster 97525A425\ndrill Ø{t.LT_RIVET_HOLE} @ {fmt_mm(t.LT_RIVET_PITCH)}")
    b.lead(yl + R - 1.5, 24, X - 8, y + 196, "drum-CAGE post 2×2×0.120in SHS\n(welded into the panel frame)", ha="right")
    b.lead(yl - 1.5, 25, 500, y + 214, "center-zone jamb, welded to the\ncage post (Sheet 8 W5)")
    b.lead(yl - 1.6, -8, 500, y + 144, "bay side wall stops at the panel\nplane against the jamb", color=STEELY)
    w = s.view(X, y + 8, 122, 104, k, yl + 52, x0 - 4, look="deck")
    z = t.LT_CAGE_BOT + 30
    w.cut(z, ["cg-post", "by-near", "by-angle-near"], pull=1)
    w.poly([(yl - 2 * D.SK, x0 + t.LT_BAY_EDGE_L_LEG), (yl - D.SK, x0 + t.LT_BAY_EDGE_L_LEG), (yl - D.SK, x0 + t.LT_BAY_EDGE_L_LEG + 3.2)], fc=D.SEAL, zorder=9)
    w.lead(yl - D.SK - 1, x0 + t.LT_BAY_EDGE_L_LEG + 1, 500, y + 66, "DP8010 sealant fillet\n(seals the skin↔skin butt)", color=D.SEAL)
    w.lead(yl - D.SK - 0.6, x0 + 40, 500, y + 96, "HDPE also laps + rivets into\nthe STEEL SIDE face of the post\n(fasten FRONT + SIDE faces —\nnot the front only)")
    w.lead(yl + 9, x0 - 3, 500, y + 22, "edge angle: post leg on the\nFRONT face (its rivets are at\nother stations, Sheet 2)")
    b.text(yl + 44, -13, "continues\n←", fs=6, color=C_DIM, bg=True)
    w.text(yl + 25, x0 + 40, "continues ↑", fs=6, color=C_DIM)
    s.notes(["SURROUND ASSEMBLY",
             f"The HDPE surround (bay walls, floor/roof caps, face skins) laps the drum CAGE (2×2×0.120in RHS, welded into the panel frame) and is blind-riveted @ {fmt_mm(t.LT_RIVET_PITCH)} + DP8010 bead (interior face skin @ about {fmt_mm(t.HP_FACE_SKIN_INT_RIVET_P)}, same rivet and bead, Sheet 6). The floor/roof caps are PLAIN plates riveted to the frame outside; the housing skin's top/bottom edge butts the cap + a caulk bead (Detail A). Flat patterns → SHEET 6."])
    return s
