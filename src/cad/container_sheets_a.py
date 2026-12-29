# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_sheets_a.py — the assembly overview: both long sides, and the door end shut for transport and open for use."""
import math

import container_all as A
import container_draw as M
import drum_def
import kernel as K
import panel_def as PD
import sheet as S
import tbs_constants as t
from matplotlib.patches import FancyArrowPatch
from container_draw import BLUE, BROWN, CONE, H, L, LEFT, PH, RAILC, RED, RIGHT, W, WASTE, WHITE
from tbs_constants import C_DIM
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

LAMP = "#7A5C00"
X0, X1 = -1050, 6150
BACKING = ("Plumbing Panel/Wall backing",)


def overview(n, subtitle, scale, parts, js):
    return M.Sheet(n, 3, "ASSEMBLY OVERVIEW", "Assembly Overview", subtitle, scale, parts, js)


def tanks(v, near):
    """Names on the two totes that stand in front."""
    x = t.IBC_COL_X + t.IBC_W / 2
    top, low = ("IBC-1 Blue", "IBC-3 Brown") if near else ("IBC-2 Blue", "IBC-4 Waste")
    M.chip(v, x, 1780, f"{top}\n(top, front)", BLUE)
    M.chip(v, x, 620, f"{low}\n(bottom, front)", BROWN if near else WASTE)


def far_side():
    parts, js = A.container()
    parts = parts + M.contents()
    s = overview(1, "Side elevation — near long wall (+Y direction), the pinhole wall taken away", "1:15", parts, js)
    k, x, y = 1 / 15, 39, 168
    v = s.view(x, y, (X1 - X0) * k, 184, k, X0, -250, look="far")
    skip = ["c-near", "c-rail-top-near", "c-rail-low-near", "c-door", *BACKING]
    v.see(skip=skip, past=-29, lw=0.35, fasteners=False)
    v.cut(1, only=["c-ply", "c-roof", "c-end"], fasteners=False)
    px = lambda q: x + (q - X0) * k
    M.zones(v, y + 187)
    M.pinhole(v, (t.PH_X, t.PH_H))
    tanks(v, True)
    v.cl(t.DRUM_CX, 60, t.DRUM_CX, 2330)
    top, low = y + 212, y - 6
    v.dh(0, L, y + 205, f"Container length  {fmt_mm(L)}", ref=H)
    v.dh(t.FP_X_L, t.FP_X_R, y + 199, f"Optical zone  {fmt_mm(t.RAIL_SPAN)}  = the film-plane rails", color=t.C_CL)
    v.dh(t.FP_IMAGE_X_L, t.FP_IMAGE_X_R, y - 5, f"Film plane  {fmt_mm(t.FP_IMAGE_W)} image on a {fmt_mm(t.FP_FRAME_W)} frame", ref=t.FP_IMAGE_Z_LO, color=t.C_CL)
    v.dh(0, t.ZONE_L_END, y - 12, f"L zone\n{fmt_mm(t.ZONE_L_END)}", ref=-30, color=LEFT, above=False)
    v.dh(t.ZONE_R_START, L, y - 12, f"R zone  {fmt_mm(L - t.ZONE_R_START)}", ref=-30, color=RIGHT)
    v.dv(px(6120), 0, H, f"H={fmt_mm(H)}", ref=L, right=True)
    v.dv(px(6040), 0, t.PH_H, f"PH H={fmt_num(t.PH_H)}mm", ref=t.PH_X, right=True)

    up, dn = y + 219, y - 26
    v.lead(t.DRUM_CX, 2100, 40, up, f"Hinged panel +\nRevolving drum  VERTICAL AXIS\n{fmt_dia(t.DRUM_D)} × {fmt_num(t.LT_DRUM_HEIGHT)}mm H,\ninside the panel's bay")
    v.lead(t.EVAP_DUCT_X, t.EVAP_DUCT_Z + 60, 100, up, f"Evap duct penetration\n{fmt_dia(t.EVAP_DUCT_D)} (external unit)\nand its baffle box")
    v.lead(t.PWR_PANEL_X + 250, t.PWR_PANEL_Z + 200, 152, up, "Ext pwr panel\n[exterior: opens on\nthe far side of this wall]")
    v.lead(t.EP_X + 170, 1520, 206, up, f"Electrical panel (wall-mount, Yd=0 face)\nX={t.EP_X}–{fmt_mm(t.EP_X + t.EP_W)}")
    v.lead(t.PWP_FILTER_X2, 2150, 334, up, f"Pinhole-wall filter panel  [Yd≈0]\n(F1/F2/F3 + P-04, its ply not shown)\nX={t.PWP_FILTER_X1 - 92}–{fmt_mm(t.PWP_FILTER_X3 + 92)}")
    v.lead(t.IBC_COL_X + 960, 2200, 464, up, f"4× IBC 2×2 stack  X={t.IBC_COL_X}–{fmt_mm(L)}\nNear: Blue #1 top + Brown bottom\nFar: Blue #2 top + Waste bottom (behind)")
    v.lead(-890 + 60, 700, 14, dn, "Bay skins and mouth of\nthe light trap", ha="left")
    v.lead(200, t.FAN_B_H, 66, dn, "FAN IN\n(Fan B, on the panel)", ha="left", color="#205C38")
    v.lead(t.BA_X + 60, 260, 172, dn, f"Battery bank\nX={t.BA_X}–{fmt_mm(t.BA_X + t.BA_W)}")
    v.lead(t.PH_X + 60, t.PH_H - 60, px(2620), y + 72, f"Pinhole  {PH}  f/{t.PH_FNO}\n(X={t.PH_X}, H={fmt_num(t.PH_H)}mm)\nOptical axis (into page)\nFocal length {fmt_num(t.PH_F)}mm", color=RED, **WHITE)
    v.lead(2820, 700, 304, dn, f"Film plane, racked back  Yd={fmt_mm(t.FP_Y)}\n(frame Z{fmt_num(t.FP_FRAME_Z0)}–{fmt_mm(t.FP_FRAME_Z1)})", color="#205080")
    v.lead(4990, 1150, 392, dn, f"Corridor plumbing panel  (pumps + ACC-01),\nbehind the near totes: Yd={fmt_num(t.CPANEL_YD)}–{fmt_mm(t.CPANEL_YD_FAR)}\nX={t.PUMP_X:.0f}–{fmt_mm(t.CPANEL_X + 18)}")
    v.lead(5925, t.FAN_A_H, 520, y + 154, "FAN\nOUT", ha="left", color="#205C38")
    v.text(3140, 2300, "Overhead safelight strip (Circuit D)", fs=6, color=LAMP, bbox=dict(fc="#FFF6CC", ec="none", pad=1))
    yy = M.legend(s, 14, 96, [(BLUE, "Blue IBC ×2 (top tier)"), (BROWN, "Brown IBC ×1 (bottom near)"), (WASTE, "Waste IBC ×1 (bottom far)"),
                              ("#8090A0", "Evap duct penetration (ext unit)"), ("#9C7C4C", "Plumbing panels (corridor pumps + pinhole-wall filters)"), ("#C82820", "Electrical panel"),
                              ("#6A5ACD", "Battery bank"), (M.LOOKS["Muslin"], "Film plane"), (RED, f"Pinhole {PH}"),
                              ("#4A6C8A", "Hinged panel + drum"), ("#C8D8E8", "Ventilation fan"), ("#B0B0B8", "Ext power panel")])
    s.text(s.w / 2, yy - 1, f"All equipment in shadow-free end zones (X<{t.ZONE_L_END}mm or X>{fmt_mm(t.ZONE_R_START)}), on pinhole wall (Yd=0), or in IBC corridor", ha="center", color="#004020", fs=7)
    return s


def film_side():
    parts, js = A.container()
    parts = parts + M.contents()
    s = overview(2, "Film plane side elevation — looking toward pinhole, the film-plane wall and the film plane's boards taken away", "1:15", parts, js)
    k, x, y = 1 / 15, 39, 168
    v = s.view(x, y, (X1 - X0) * k, 184, k, X1, -250, look="near")
    v.see(skip=["c-far", "c-rail-top-far", "c-rail-low-far", "c-door", "Film Plane/ACM", "Film Plane/Muslin", "Film Plane/Film frame"], past=W + 29, lw=0.35, fasteners=False)
    v.cut(W - 1, only=["c-ply", "c-roof", "c-end"], fasteners=False)
    px = lambda q: x + (X1 - q) * k
    v.poly([(t.PH_X, t.PH_H)] + [(a, b) for a, b in ((t.FP_IMAGE_X_L, t.FP_IMAGE_Z_LO), (t.FP_IMAGE_X_L, t.FP_IMAGE_Z_HI))], fc="#CCE4FF", ec="none", alpha=0.28, zorder=7)
    v.poly([(t.PH_X, t.PH_H)] + [(a, b) for a, b in ((t.FP_IMAGE_X_R, t.FP_IMAGE_Z_LO), (t.FP_IMAGE_X_R, t.FP_IMAGE_Z_HI))], fc="#CCE4FF", ec="none", alpha=0.28, zorder=7)
    for a in (t.FP_IMAGE_X_L, t.FP_IMAGE_X_R):
        for b in (t.FP_IMAGE_Z_LO, t.FP_IMAGE_Z_HI):
            v.line([t.PH_X, a], [t.PH_H, b], color=CONE, lw=0.8, ls=(0, (6, 4)), zorder=8)
    v.rect(t.FP_FRAME_X_L, t.FP_FRAME_Z0, t.FP_FRAME_W, t.FP_FRAME_H, fc="none", ec=RAILC, lw=1.1, ls=(0, (7, 3)), zorder=9)
    M.zones(v, y + 187, ("LEFT END ZONE", "OPTICAL ZONE", "RIGHT END ZONE"), ("(cargo door)", "", "(far end)"))
    M.pinhole(v, (t.PH_X, t.PH_H))
    tanks(v, False)
    v.cl(t.DRUM_CX, 60, t.DRUM_CX, 2330)
    v.dh(L, 0, y + 205, f"Container length  {fmt_mm(L)}", ref=H)
    v.dh(t.RAIL_X_R, t.RAIL_X_L, y + 199, f"Rail span  {fmt_mm(t.RAIL_SPAN)}", color=RAILC)
    v.dh(t.FP_FRAME_X_R, t.FP_FRAME_X_L, y - 5, f"Film frame  {fmt_mm(t.FP_FRAME_W)}  (image {fmt_mm(t.FP_IMAGE_W)} × {fmt_mm(t.FP_IMAGE_H)})", ref=t.FP_FRAME_Z0, color=t.C_CL)
    v.dh(L, t.ZONE_R_START, y - 12, f"IBC zone  {fmt_mm(L - t.ZONE_R_START)}", ref=-30, color=RIGHT)
    v.dh(t.ZONE_L_END, 0, y - 12, f"Drum zone\n{fmt_mm(t.ZONE_L_END)}", ref=-30, color=LEFT, above=False)
    v.dv(px(6040), 0, H, f"H={fmt_mm(H)}", ref=L)
    up, dn = y + 219, y - 26
    v.lead(5300, 2280, 12, up, f"4× IBC 2×2 stack  X={t.IBC_COL_X}–{fmt_mm(L)}\n(far end, left in this view)")
    v.lead(t.RAIL_X_R - 20, 2290, 108, up, f"Floor and ceiling rails  X={fmt_mm(t.RAIL_X_R)}\n(right rail, far-end side)", color=RAILC)
    v.lead(3640, 2150, 188, up, "Pinhole-wall filter panel\n(F1/F2/F3 + P-04)")
    v.lead(2030, 1330, 306, up, "Elec panel\n[Yd=0 wall]")
    v.lead(t.PWR_PANEL_X + 170, t.PWR_PANEL_Z + 200, 325, up, "Ext pwr panel\n[exterior]")
    v.lead(t.EVAP_DUCT_X, t.EVAP_DUCT_Z + 60, 370, up, f"Evap duct inlet {fmt_dia(t.EVAP_DUCT_D)}\n(cooler outside)")
    v.lead(t.RAIL_X_L + 20, 2290, 404, up, f"Floor and ceiling rails  X={fmt_mm(t.RAIL_X_L)}\n(left rail, cargo-door side)", color=RAILC)
    v.lead(t.DRUM_CX, 500, 474, dn, f"Hinged panel +\nRevolving drum  {fmt_dia(t.DRUM_D)} ×\n{fmt_num(t.LT_DRUM_HEIGHT)}mm H (cargo\ndoor, right in this view)")
    v.lead(5000, 1160, 96, dn, f"Equip panel (corridor pumps)\n[Yd={fmt_num(t.CPANEL_YD)}], behind the far totes")
    v.lead(4100, 60, 148, dn, f"Processing tray (304 SS)  —  {fmt_mm(t.PROC_TRAY_RIM)} rim")
    v.lead(t.PH_X, t.PH_H - 90, 208, dn, f"Pinhole  {PH}  (X={t.PH_X}, H={fmt_num(t.PH_H)}mm)\n[in the wall behind]\nOptical axis (out of page)\nFocal length {fmt_num(t.PH_F)}mm", color=RED)
    v.lead(1900, 260, 316, dn, "Battery bank\n[Yd=0]")
    v.lead(1450, 1080, 354, dn, "Chem shelf\n(deployed)")
    v.lead(230, t.FAN_B_H, 396, dn, "FAN IN\n(Fan B, on the panel)", color="#205C38")
    v.lead(5925, t.FAN_A_H, 14, y + 172, "FAN\nOUT", color="#205C38")
    v.text(3650, 900, f"Optical cone — f={fmt_num(t.PH_F)}mm,  f/{t.PH_FNO}", color=CONE, fs=7, **WHITE)
    v.add(FancyArrowPatch((400, t.FAN_B_H + 60), (5500, t.FAN_A_H), connectionstyle="arc3,rad=-0.18", arrowstyle="-|>,head_length=9,head_width=5", color="#2E8B57", lw=2, alpha=0.75, zorder=11, mutation_scale=1.4))
    v.text(5094, 1489, "Cross-ventilation diagonal\nlow IN → high OUT", color="#205C38", fs=6.6, **WHITE)
    v.text(3250, 2350, "Overhead safelight strip (Circuit D)", fs=6, color=LAMP, bbox=dict(fc="#FFF6CC", ec="none", pad=1))
    yy = M.legend(s, 14, 96, [("#CCE4FF", "Optical cone (shadow-free projection)"), ("#C8D8E8", "Film plane rail (floor & ceiling)"), ("#E04818", "Film plane carriages, at the rear stop"),
                              (BLUE, "Blue IBC stack ×2 (1,000L totes, 1,800L total)"), (BROWN, "Brown IBC ×1 (1000L), hidden behind the waste tote"), ("#4A6C8A", "Hinged panel, and the revolving light-trap drum in its bay"),
                              ("#C8D8E8", "Ventilation fan (IN / OUT)"), (RED, f"Pinhole {PH}"), ("#B0B0B8", "Ext power panel"), ("#E6DCC8", f"Processing tray (304 SS, {fmt_mm(t.PROC_TRAY_RIM)} rim)")], cols=3)
    s.text(s.w / 2, yy - 1, f"Optical cone lights the full {fmt_mm(t.FP_IMAGE_W)} × {fmt_mm(t.FP_IMAGE_H)} image on the film plane  (X={t.FP_IMAGE_X_L}–{fmt_mm(t.FP_IMAGE_X_R)})  from pinhole at X={fmt_mm(t.PH_X)}", ha="center", color=CONE, fs=7)
    return s


def swung(body):
    """The leaf and drum turned about the pivot post to their transport stop."""
    a = math.radians(t.SWING_LOCK_DEG)
    c, q, at = math.cos(a), math.sin(a), (t.PIVOT_X, t.PIVOT_YD, 0)
    return K.place(body, ((c, -q, 0), (q, c, 0), (0, 0, 1)), at, at)


def door_parts(stand):
    """Container, fixed door frame, hinged panel and drum, with the leaf shut or swung to its transport stop."""
    box, js = A.container("closed" if stand == "transport" else "open")
    leaf, _ = PD.build()
    drum = [S.P.Part("dr-" + p.key, p.name, K.shift(p.solid, (t.DRUM_CX, t.DRUM_CY, 0)), p.mat, p.reg, p.color, moves=True, alpha=p.alpha) for p in drum_def.build()[0]]
    out = [p for p in leaf + drum if not p.key.startswith("ctx-") or p.key == "ctx-plate"]
    if stand == "transport":
        for p in out:
            if p.moves:
                p.solid = swung(p.solid)
        out = [p for p in out if not p.key.startswith("ap-")]
    if stand == "open":
        out = [p for p in out if not p.key.startswith("ty-")]
    rails = [p for p in A.contents() if p.key.startswith("Film Plane/Depth rail") and K.bounds(p.solid)[0][0] < 400 and K.bounds(p.solid)[1][2] < 1000]
    for p in rails:
        p.alpha, p.key = 1.0, "rail " + p.key
    return box + out + ([] if stand == "transport" else rails), js


def door_end():
    tr, js = door_parts("transport")
    op, _ = door_parts("open")
    s = overview(3, "Plan view — cargo door end", "1:11", tr, js)
    k, Y0 = 1 / 11, 2560
    for col, (title, sub, stand, parts) in enumerate((("TRANSPORT MODE", f"Panel + drum swung {t.SWING_LOCK_DEG}° about the pivot  |  Doors closed", "transport", tr),
                                                      ("OPERATIONAL MODE", "Panel at X=0  |  Doors open", "open", op))):
        s.parts = parts
        x, y = 14 + col * 272, 78
        v = s.view(x, y, 256, 278, k, Y0, -930, look="down")
        v.see(skip=["c-roof", "c-header", "c-rail-top", "c-end", "c-member", "c-rail-low", "c-cast", "df-head"], past=1500, lw=0.4, fasteners=False)
        s.title(x + 128, y + 286, title)
        s.text(x + 128, y + 284.5, sub, ha="center", color=C_DIM, fs=7)
        py = lambda q, y=y: y + (q + 930) * k
        px = lambda q, x=x: x + (Y0 - q) * k
        hub = (t.PIVOT_YD, t.PIVOT_X)
        v.circle(*hub, t.PIVOT_HUB_OD / 2, lw=1.2, zorder=12)
        v.circle(*hub, t.PIVOT_POST_OD / 2, fill=True, fc="#CC4422", zorder=12)
        v.lead(hub[0] - 40, hub[1] + 45, px(1900), py(1760 if stand == "open" else 1890), f"Ø{t.PIVOT_POST_OD:.0f} PIVOT POST in the {fmt_dia(t.PIVOT_HUB_OD)} HUB;\n{len(t.HP_HINGE_BRKT_ZS)} hinge brackets weld the hub\nto the leaf's pivot stile", **WHITE)
        v.line([-60, W + 60], [t.RAIL_X_L] * 2, color="#CC4422", lw=0.8, ls=(0, (8, 3)), zorder=11)
        v.text(1560 if stand == "open" else 560, t.RAIL_X_L + 60, f"Film plane floor rail  X={fmt_mm(t.RAIL_X_L)}" + ("" if stand == "open" else "\n(near length lifted out)"), fs=6.2, color="#8A3010", **WHITE)
        inner = t.DOOR_HINGE_X + t.CARGO_DOOR_LEAF_T / 2
        v.line([-60, W + 60], [inner] * 2, color=RED, lw=0.9, ls=(0, (6, 3)), zorder=12)
        if stand == "transport":
            a = math.radians(t.SWING_LOCK_DEG)
            dx, dy = t.DRUM_CX - t.PIVOT_X, t.DRUM_CY - t.PIVOT_YD
            c = (t.PIVOT_YD + dx * math.sin(a) + dy * math.cos(a), t.PIVOT_X + dx * math.cos(a) - dy * math.sin(a))
            ghost = [(t.PANEL_CUT_YD, 0), (t.DRUM_CAGE_YD_L, 0), (t.DRUM_CAGE_YD_L, t.BAY_FRONT_X), (t.DRUM_CAGE_YD_R, t.BAY_FRONT_X), (t.DRUM_CAGE_YD_R, 0), (t.PIVOT_YD, 0),
                     (t.PIVOT_YD, t.HP_CORNER_X1), (t.PANEL_CUT_YD, t.HP_CORNER_X1)]
            v.poly(ghost, fc="none", ec="#7A7A88", lw=0.9, ls=(0, (5, 3)), zorder=6)
            v.circle(t.DRUM_CY, t.DRUM_CX, t.DRUM_R, ec="#7A7A88", ls=(0, (5, 3)), zorder=6)
            v.text(t.DRUM_CY, t.DRUM_CX, "Operational position", fs=6.4, color="#55555F")
            v.text(W / 2, t.DOOR_HINGE_X - 80, "ISO CONTAINER DOORS (CLOSED)", bold=True, fs=6.6, **WHITE)
            v.lead(-30, inner, px(60), py(-330), "Door closure\nplane", color=RED)
            r = t.PIVOT_YD - t.DRUM_CY
            arc = [(t.PIVOT_YD + r * math.sin(q) * -1, t.PIVOT_X + r * math.cos(q)) for q in (math.radians(e) for e in range(95, 95 - t.SWING_LOCK_DEG, -2))]
            v.line([q[0] for q in arc], [q[1] for q in arc], color="#1763C8", lw=1.6, ls=(0, (5, 3)), zorder=14)
            v.ax.annotate("", arc[-1], arc[-2], arrowprops=dict(arrowstyle="-|>", color="#1763C8", lw=1.6), zorder=14)
            v.text(arc[8][0] + 634, arc[8][1] + 698, f"SWING {t.SWING_LOCK_DEG}°", color="#1763C8", bold=True, fs=8, **WHITE)
        else:
            c = (t.DRUM_CY, t.DRUM_CX)
            v.dv(px(1800), t.DRUM_CX - t.DRUM_R, 0, f"Drum extends {fmt_mm(t.DRUM_R - t.DRUM_CX)}\npast exterior face", ref=t.DRUM_CY, color=RED)
            v.dv(px(2060), t.BAY_FRONT_X, 0, f"Bay {fmt_mm(-t.BAY_FRONT_X)}", ref=t.DRUM_CAGE_YD_R, color=C_DIM, right=True)
            v.lead(-60, 1040, px(200), py(1560), "DOORS OPEN\nfolded back along\nthe side walls", ha="center", color=C_DIM, **WHITE)
            v.lead(200, -18, px(330), py(-330), "Fixed door\nframe (X=0)", **WHITE)
            v.lead(1900, -7, px(2300), py(-240), "EPDM seal", color="#5A3020")
            v.lead(470, 30, px(620), py(760), f"Corner zone {fmt_mm(t.HP_CORNER_ENV_T)}\nskin to skin", **WHITE)
            v.lead(t.HP_LATCH_YD, t.HP_LATCH_FACE_X, px(560), py(1120), f"Cam latches ×{len(t.HP_LATCH_ZS)} (McMaster 1619A74,\ninterior face, Z{' + Z'.join(str(z) for z in t.HP_LATCH_ZS)})", color=RED, **WHITE)
        v.line([c[0] - 60, c[0] + 60], [c[1]] * 2, color=t.C_CL, lw=0.7, zorder=13)
        v.line([c[0]] * 2, [c[1] - 60, c[1] + 60], color=t.C_CL, lw=0.7, zorder=13)
        v.text(c[0], c[1] - 170, f"Light trap\n{fmt_dia(t.DRUM_D)}mm", fs=6.8, bold=True, **WHITE)
        v.dh(0, W, y - 7, f"{fmt_mm(W)} inside", ref=-110)
    M.legend(s, 14, 60, [("#4A6C8A", f"Panel corner zone (swinging {fmt_mm(t.HP_CORNER_ENV_T)}, fixed box {fmt_mm(t.PANEL_CORNER_T)})"), ("#B0B0B8", f"Panel center zone ({fmt_mm(t.PANEL_CENTER_T)} at the drum's door)"),
                        ("#C8D8E8", "Revolving light trap drum"), ("#9CA0A8", "ISO container door"), ("white", "Ghost, dashed (operational position)")], cols=2)
    return s
