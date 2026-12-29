# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets_a.py — Sheets E7–E9: the rails and their lift-out, the far-left rail bracket, the muslin's magnets."""
import math

import film_def as D
import film_notes as N
import kernel as K
import tbs_constants as t
from film_base import Sheet, about
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

EDGE = dict(relpos=(0, 0.5), bbox=dict(fc="none", ec="none", pad=1))
GREY, POST = "#EAEAEE", "#C8C8D0"


def post(z0, z1):
    return K.rod((t.PIVOT_X, t.PIVOT_YD, z0), (0, 0, 1), t.PIVOT_POST_OD / 2, z1 - z0)


def bands(v, z0, z1):
    """The corrugated side walls in elevation, their full depth."""
    for y in (-t.WALL_T, t.C_WID):
        v.rect(y, z0, t.WALL_T, z1 - z0, fc=GREY, ec="#1A1A1A", lw=0.7, zorder=1)


def e7():
    P, J = D.build(("BL",))
    c = D.Corner("BL")
    s = Sheet("E7", "Rail mounting & transport drop-in — left split (stub + tool-free removable: near dowels, far L bracket, 2 thumb screws) · right rail fixed wall-to-wall", "RAILS 1:5 · DETAILS 1:1.8 (mm)", P, J)
    k, cut, near, end = 1 / 5, t.LEFT_CUT_YD, t.FP_SADDLE_RAIL_END, t.C_WID - t.FP_RAIL_END_FLANGE_T
    s.title(12, 402, "LEFT RAIL — TRANSPORT DROP-IN  (bottom rail shown, seen from the cargo-door side; the top rail splits the same way)", ha="left")
    s.text(12, 401, "REMOVABLE lifts out so the panel can fold; STUB stays", fs=6.6)
    v = s.view(24, 312, 500, 62, k, t.C_WID + 65, 60, look="right")
    bands(v, 60, 370)
    v.line([t.C_WID + 65, -70], [60, 60], lw=0.8, color="#8A8A8A")
    v.see(["BL-rl-"], fasteners=True, solids=[(post(60, c.zb - 45), POST)])
    v.text(-t.WALL_T / 2, 382, "PINHOLE WALL (Yd 0)", fs=6.4)
    v.text(t.C_WID + t.WALL_T / 2, 382, "FAR WALL", fs=6.4)
    v.line([cut, cut], [c.zb - 45, c.zt + 26], ls=(0, (4, 2)), lw=1.0, zorder=20)
    v.dh(cut, near, 304, f"REMOVABLE = {fmt_mm(cut - near)} (lifts out)", ref=c.zb, above=False)
    v.dh(end, cut, 304, f"STUB = {fmt_mm(end - cut)}\n(parks corner)", ref=c.zb, above=False)
    s.text(300, 326, "REMOVABLE lifts OUT (↑) for transport; the panel then folds about\nthe vertical pivot (a plan-view motion — see Sheet E1)", fs=6.6, color="#B02020", ha="center")
    v.ax.annotate("", xy=(1150, c.zt + 55), xytext=(1150, c.zt + 4), arrowprops=dict(arrowstyle="-|>", color="#B02020", lw=1.4))
    v.lead(t.PIVOT_YD, 90, 80, 326, "swing PIVOT POST (Ø3½in (88.9mm) CHS), beside\nthe rail — it carries no rail load")
    # the two joints
    k = 1 / 1.8
    s.title(24, 286, "FAR WALL + FAR JOINT", ha="left")
    q = s.view(24, 172, 192, 100, k, t.C_WID + 62, c.zb - 88, look="right")
    bands(q, c.zb - 88, c.zb + 95)
    q.see(["BL-rl-"], solids=[(post(0, c.zb - 45), POST)])
    q.lead(end + 5, c.zt - 30, 226, 268, "far-wall FLANGE BRACKET — flange + gusseted SEAT\n(stub on it, 2× M8 down) + 4× M12 from\ninside into the TAPPED EXTERIOR plate", **EDGE)
    q.lead(cut + 30, c.zb - 4, 226, 236, "FAR JOINT — 304 L BRACKET (2×2×¼in, 73mm) bolted\nunder the STUB (2× M6 flat-head, flush); the\nREMOVABLE's end rests on it: one M6 THUMB SCREW up\nthrough its bottom leg into the tapped bottom flange\nties it — no tools, no far dowel (F10). Nothing on\nthe top flange: the rail brake crosses the joint.", **EDGE)
    q.text(cut - 28, c.zc + 22, "REMOVABLE", fs=6)
    q.text(cut + 45, c.zc + 22, "STUB", fs=6, bg=True)
    s.title(400, 286, "NEAR END + PINHOLE WALL", ha="left")
    q = s.view(434, 172, 92, 100, k, 122, c.zb - 88, look="right")
    bands(q, c.zb - 88, c.zb + 95)
    q.see(["BL-rl-"])
    a = dict(relpos=(1, 0.5), ha="right", bbox=dict(fc="none", ec="none", pad=1))
    q.lead(62, c.zb + 14, 424, 262, "NEAR END — 2× Ø8 dowels in the\nsaddle seat LOCATE the section; an M6\nTHUMB SCREW from this side through a\nSIDE PLATE welded to the seat +\nupstand, into the tapped web\n(F9 View D)", **a)
    q.lead(12, c.zb - 40, 424, 204, "pinhole-wall SADDLE — seat +\ngusset + EXTERIOR plate + 4× M12\n(hex heads OUTSIDE, nuts inside)", **a)
    q = s.view(306, 176, 70, 100, k, c.wo - 74, -44, look="top")
    s.title(306, 286, "NEAR END FROM ABOVE\n(cargo doors on the left)", ha="left")
    q.see(["BL-rl-"], past=c.zb + t.FP_JOINT_TOP_H + 1)
    knob, bolts = (next(j.solid for j in J if j.name == "BL near thumb screw"), [j.solid for j in J if j.name == "BL wall bolt"])
    room = min(knob.distance(b) for b in bolts)
    if abs(room - t.FP_LIFT_THUMB_ROOM) > 0.5:
        raise ValueError(f"FP_LIFT_THUMB_ROOM says {t.FP_LIFT_THUMB_ROOM}mm, the solids {room:.1f}mm")
    _, u, w = knob.distance_to_with_closest_points(min(bolts, key=knob.distance))
    q.line([u.X, w.X], [u.Y, w.Y], color="#B02020", lw=1.6, zorder=30)
    q.lead((u.X + w.X) / 2, (u.Y + w.Y) / 2, 298, 214, f"{t.FP_LIFT_THUMB_ROOM}mm between\nknob and wall bolt", **a)
    # right rail
    P, J = D.build(("BR",))
    s.show(P, J)
    c = D.Corner("BR")
    s.title(12, 154, "RIGHT RAIL — FIXED WALL-TO-WALL  (BR shown, from the evaporator side; permanent, no transport split)", ha="left")
    v = s.view(24, 82, 500, 44, 1 / 5, -65, 105, look="left")
    bands(v, 105, 325)
    v.see(["BR-rl-"], fasteners=True)
    v.lead(-15, c.zc + 12, 80, 146, "wall plate + seat → wall — EXTERIOR plate + 4× M12 (hex heads OUTSIDE);\nBR = combined corner plate (F11) · TR = wall-seat saddle (F9)")
    v.hidden("BR-rl-stop", "BR-rl-stop-face", "BR-rl-stop-pack", "BR-rl-stop-packer")
    v.lead(t.FP_RACK_STOP_YD + 2, c.zc - 4, 350, 146, "RACK-BACK STOP at FP_Y (2262mm) — UHMW-faced block on the web (dashed,\ninside), packed out to the wall's steel, every rail's far end;\nthe carriage plate bears on it (F2 Detail S)")
    v.lead(t.C_WID - 25, c.zb - 8, 350, 80, "BR: no end flange — the rail end butts the plate and\n2× M8 flat-head screw it DOWN to the seat (F11)")
    s.notes(N.e7())
    return s


def far_left_clear():
    """Plan distance from the X222 bolt's inside hex head to the pivot post and to its hub."""
    y = t.C_WID - t.FP_RAIL_END_FLANGE_T - t.M12_WASHER_T - t.M12_SPLIT_T - t.M12_HEAD_H
    d = math.hypot(max(t.RAIL_X_L + t.FP_FAR_BOLT_X[0] - t.M12_HEAD_AF / math.sqrt(3) - t.PIVOT_X, 0), max(y - t.PIVOT_YD, 0))
    return d - t.PIVOT_POST_OD / 2, d - t.PIVOT_HUB_OD / 2


def e8():
    y0b = 2160                                             # view B starts here: a screw just off its edge is not drawn on the edge
    P, J = D.build(("TL",))
    J = [j for j in J if j.at[1] > y0b]
    c = D.Corner("TL")
    s = Sheet("E8", "Far-left (rear) rail bracket → far-wall attachment, clear of the container top side rail", "A 1:1 · B 1:1.8 · C 1:1.3 (mm)", P, J)
    ft, et, yw = t.FP_RAIL_END_FLANGE_T, t.FP_FAR_EXT_T, t.C_WID
    yf, far = yw - ft, ["TL-rl-stub", "TL-rl-far-", "TL-rl-wall-sleeve"]
    fx = [t.RAIL_X_L + q for q in t.FP_FAR_FLANGE_X]
    bx = [t.RAIL_X_L + q for q in t.FP_FAR_BOLT_X]
    jt = c.zb + t.FP_JOINT_TOP_H
    bz = [jt - t.FP_JOINT_BOLT_EDGE - q for q in (t.FP_FAR_BOLT_DZ, 0)]
    # A: plan, cut on the upper bolts
    s.title(130, 402, "VIEW A — PLAN (looking down, rear-left corner; cut on the upper bolts)")
    v = s.view(20, 190, 236, 200, 1, 108, yw - 134, look="top")
    v.rect(108, yw, 240, t.WALL_T, fc=GREY, ec="#1A1A1A", lw=0.9, zorder=1)
    v.cut(bz[1], ["TL-rl-"], beyond=80)
    v.circle(t.PIVOT_X, t.PIVOT_YD, t.PIVOT_POST_OD / 2, fill=True, fc=POST, ec="#1A1A1A", lw=1.1, zorder=5)
    v.text(t.PIVOT_X, t.PIVOT_YD, f"Ø{fmt_in(t.PIVOT_POST_OD)}\nPIVOT\nPOST", fs=6.6)
    v.text(344, yw + 6, "FAR WALL", fs=6.4, ha="right")
    v.text(c.cx + 6, yw - 122, "FILM RAIL", fs=6.4)
    zz = lambda q: v.y + q - v.z0
    v.dh(*fx, zz(yw + t.WALL_T + et) + 18, fmt_mm(fx[1] - fx[0]), ref=yw + t.WALL_T + et)
    v.dh(*bx, 184, f"{fmt_mm(bx[1] - bx[0])} gauge", ref=yf, above=False)
    v.lead(bx[1] + 8, yf - 6, 262, zz(yf - 14), "M12 HEX HEADS inside (container)", **EDGE)
    v.lead(c.cx + 12, yf, 262, zz(yf - 36), "rail END butts the flange", **EDGE)
    v.lead(c.cx + 17, yf - 60, 262, zz(yf - 74), "SEAT under the stub (welded to\nthe flange, gusset below):\n2× M8 flat-head down", **EDGE)
    v.lead(fx[1] - 2, yw + t.WALL_T + 5, 262, zz(yw + t.WALL_T + 18), f"{fmt_in(et)} exterior plate, TAPPED\nM12 — nothing proud of it", **EDGE)
    v.lead(bx[0] - 10, yw + 14, 24, zz(yw + 58), f"M12×55 · CRUSH SLEEVE\nØ{fmt_in(t.WALL_SLEEVE_OD)}/{fmt_dia(t.WALL_SLEEVE_ID)}, cut to depth")
    # B: the top joint and the bottom joint, cut along the rail
    k = 1 / 1.8
    s.title(364, 402, "VIEW B — SECTION (broken; along the rail, toward the cargo doors)", ha="left")
    b = s.view(370, 278, 160, 122, k, y0b, t.C_HGT - 214, look="left")
    b.rect(yw, b.z0, t.WALL_T, b.z1 - b.z0, fc=GREY, ec="#1A1A1A", lw=0.7, zorder=1)
    b.cut(c.cx, far, beyond=60, pull=60)
    b.line([2160, 2445], [t.C_HGT] * 2, ls=(0, (6, 3)), lw=1.2, clip=False)
    b.text(2166, t.C_HGT - 10, "CEILING", fs=6.2, ha="left")
    dash = dict(fc="none", ec="#555555", lw=0.7, ls=(0, (3, 2)), zorder=9)
    y0, y1 = t.PIVOT_ROOF_CAP_YD
    b.rect(y0, t.PIVOT_ROOF_CAP_Z0, y1 - y0, t.PIVOT_ROOF_CAP_Z1 - t.PIVOT_ROOF_CAP_Z0, **dash)
    b.rect(t.PIVOT_ROOF_EAR_YD0, t.PIVOT_ROOF_CAP_Z1, t.PIVOT_ROOF_EAR_T, t.PIVOT_ROOF_EAR_Z1 - t.PIVOT_ROOF_CAP_Z1, **dash)
    b.rect(t.PIVOT_YD - t.PIVOT_POST_OD / 2, b.z0, t.PIVOT_POST_OD, t.PIVOT_ROOF_CAP_Z0 - b.z0, **dash)
    b.rect(t.TOP_RAIL_YD0, t.TOP_RAIL_Z0, t.CONTAINER_TOP_RAIL, t.CONTAINER_TOP_RAIL, **dash | dict(ec="#1A1A1A", lw=1.1))
    b.lead(t.TOP_RAIL_YD0, t.C_HGT - 30, 356, 372, "container TOP SIDE RAIL\n(assumed — measure)", ha="right")
    b.lead(t.PIVOT_ROOF_EAR_YD0, t.C_HGT - 45, 356, 356, "roof bracket (behind)", ha="right")
    b.lead(t.PIVOT_YD - t.PIVOT_POST_OD / 2, b.z0 + 16, 356, 286, f"{fmt_dia(round(t.PIVOT_POST_OD))} post (behind, X{t.PIVOT_X})", ha="right")
    b.text(2166, c.zb + 14, "TL rail", ha="left", bold=True)
    yc = yw - t.FP_RAIL_COPE_YD
    b.lead(yc - 2, jt + 12, 356, 338, f"COPE {fmt_mm(t.FP_RAIL_COPE_D)} deep × {fmt_mm(t.FP_RAIL_COPE_YD)}\nfrom the wall", ha="right")
    b.dv(536, jt, t.TOP_RAIL_Z0, fmt_mm(t.TOP_RAIL_Z0 - jt), ref=yw + t.WALL_T, right=True)
    b.dh(yc, t.TOP_RAIL_YD0, 274, fmt_mm(t.FP_COPE_RAIL_CLR), ref=(jt, t.TOP_RAIL_Z0), above=False)
    s.text(450, 266, f"┆   {fmt_dia(round(t.PIVOT_POST_OD))} pivot post continuous between the two views   ┆", fs=6.4, ha="center")
    P2, J2 = D.build(("BL",))
    s.show(P2, [j for j in J2 if j.at[1] > y0b])
    e = D.Corner("BL")
    b = s.view(370, 74, 160, 184, k, y0b, -14, look="left")
    b.rect(yw, b.z0, t.WALL_T, b.z1 - b.z0, fc=GREY, ec="#1A1A1A", lw=0.7, zorder=1)
    b.cut(e.cx, [q.replace("TL", "BL") for q in far], beyond=60, pull=60)
    b.rect(t.PIVOT_YD - t.PIVOT_POST_OD / 2, t.FLOOR_PLATE_T, t.PIVOT_POST_OD, b.z1 - t.FLOOR_PLATE_T, **dash)
    pz = t.FLOOR_PLATE_T + t.PIVOT_PLATE_T
    b.rect(t.PIVOT_YD - t.PIVOT_PLATE_D / 2, t.FLOOR_PLATE_T, t.PIVOT_PLATE_D, t.PIVOT_PLATE_T, fc="#A8A8B0", ec="#1A1A1A", lw=0.8, zorder=10)
    b.rect(2160, 0, yw - t.FLOOR_SUBPLATE_WALL_GAP - 2160, t.FLOOR_PLATE_T, fc="#A8A8B0", ec="#1A1A1A", lw=0.6, hatch="////", zorder=10)
    b.line([2160, 2445], [0, 0], lw=1.4, clip=False)
    b.text(2430, -8, "FLOOR", fs=6.2, ha="right")
    b.lead(t.PIVOT_YD - t.PIVOT_PLATE_D / 2 + 4, pz - 4, 356, 100, "floor mount plate", ha="right")
    b.lead(t.PIVOT_YD - t.PIVOT_POST_OD / 2, 110, 356, 130, f"{fmt_dia(round(t.PIVOT_POST_OD))} post (behind, X{t.PIVOT_X})", ha="right")
    b.text(2166, e.zb + 14, "BL rail", ha="left", bold=True)
    b.dv(536, pz, e.zb + t.FP_JOINT_TOP_H - t.FP_FAR_FLANGE_H, f"{fmt_mm(round(e.zb + t.FP_JOINT_TOP_H - t.FP_FAR_FLANGE_H - pz))} clr", ref=(t.PIVOT_YD + 40, yw + t.WALL_T), right=True)
    # C: from inside, cut across the rail
    k = 1 / 1.3
    s.title(20, 172, "VIEW C — VERTICAL SECTION (X–Z at the bolt plane)", ha="left")
    q = s.view(104, 54, 168, 114, k, t.PIVOT_X - 52, e.zb + t.FP_JOINT_TOP_H - t.FP_FAR_FLANGE_H - 10, look="far")
    q.cut(yf - 60, [n.replace("TL", "BL") for n in far], beyond=True)
    q.circle(t.PIVOT_X, e.zc, t.PIVOT_POST_OD / 2, fill=True, fc=POST, ec="#1A1A1A", lw=0.9, ls="--", alpha=0.6, zorder=9)
    q.text(t.PIVOT_X, e.zc, f"Ø{fmt_in(t.PIVOT_POST_OD)}\nPOST", fs=6.4)
    q.text(e.cx + 3, e.zc - 2, "RAIL\n(butts\nplate)", fs=6)
    f0 = e.zb + t.FP_JOINT_TOP_H - t.FP_FAR_FLANGE_H
    q.line([e.cx - 28, e.cx + 40], [e.zb + t.FP_JOINT_TOP_H] * 2, ls=(0, (4, 2)), lw=1.0, zorder=12)
    q.lead(e.cx + 38, e.zb + t.FP_JOINT_TOP_H, 278, 144, "TL + TR: COPED to here", **EDGE)
    q.lead(e.cx + t.FP_STUB_SEAT_W / 2, e.zb - 5, 278, 104, "seat + gusset", **EDGE)
    q.lead(fx[1] - 8, f0 + 12, 278, 76, "flange plate (behind)", **EDGE)
    q.dh(*bx, 54, f"{fmt_mm(bx[1] - bx[0])} gauge", ref=e.zb - 40, above=False)
    p1 = t.PIVOT_X + t.PIVOT_POST_OD / 2
    ov = p1 - (bx[0] - t.M12_D / 2)
    q.dh(p1 - ov, p1, 44, f"{fmt_mm(ov)} X overlap", ref=e.zc - 20, above=False)
    a, h = far_left_clear()
    s.text(12, 152, f"The {fmt_dia(round(t.PIVOT_POST_OD))} post overlaps the X{fmt_num(bx[0])}\nbolts in X but sits at another Yd.\nTrue clearance (plan; heads inside,\nwasher + hex head proud of the\nflange):\n  head → post {fmt_mm(a)}\n"
                    f"  head → {fmt_dia(t.PIVOT_HUB_OD)} hub {fmt_mm(h)}\n(BL; the TL bolts are above the hub)\nFlange, seat + plate fabrication:\nSheet F10", fs=6.4)
    s.notes(N.e8())
    return s


def e9():
    P, J = D.build((), rails=False)
    s = Sheet("E9", "Muslin magnetic mount — ACM on the frame, receptive strip + threaded encased ceramic magnets with knobs (section, corner elevation, spec)", "VIEW A 1.5:1 · VIEW B 1:3 (mm)", P, J)
    k, x0, zt = 1.5, t.FP_FRAME_X_L, t.FP_FRAME_Z1
    mz = next(z for x, z in D.magnets() if x < x0 + 60 and z > t.FP_FRAME_Z0 + 900)
    screw = min((j for j in J if "ACM" in j.name and j.at[0] < x0 + 60), key=lambda j: abs(j.at[2] - mz))
    s.title(12, 402, "VIEW A — SIDE EDGE AT A MAGNET (SECTION from above, 1.5:1; pinhole side up)", ha="left")
    ty = D.PARK
    v = s.view(40, 230, 210, 120, k, x0 - 5, ty + 14, look="plan")
    v.cut(mz, ["frame-fr-"], beyond=6, pull=abs(screw.at[2] - mz) + 1)
    zz = lambda q: v.y + (v.z0 - q) * k
    mu, face = t.FP_IMAGE_X_L, K.bounds(s.by["frame-fr-muslin"].solid)[0][1]
    v.dh(mu - t.MAG_TAPE_OUT, mu, 220, fmt_mm(t.MAG_TAPE_OUT), ref=face, above=False)
    v.dh(mu, mu + t.MAG_INSET, 220, fmt_mm(t.MAG_INSET), ref=face, above=False)
    v.dh(x0, mu, 208, fmt_mm(mu - x0), ref=(ty, face), above=False)
    v.lead(x0 + 1.5, ty - 45, 60, 386, "frame angle (2×2×1/8in Al)", **EDGE)
    v.lead(mu + t.MAG_INSET + 14, face - t.MAG_H - 14, 160, 380, "two-arm knob on the M6 stud\n(65035K26, 29×19mm)", **EDGE)
    v.lead(mu + t.MAG_INSET + 20, face - 8, 160, 350, f"encased ceramic magnet\n{fmt_dia(t.MAG_D)} × {fmt_mm(t.MAG_H)}", **EDGE)
    v.lead(mu + 42.5, face + 0.9, 160, 330, "receptive strip, rubber + iron oxide (50mm)", **EDGE)
    v.lead(mu + 80, face, 228, 310, "muslin", **EDGE)
    v.lead(mu + 78, face + 2.5, 216, 244, f"ACM backing ({t.DIBOND_T}mm)", **EDGE)
    v.lead(screw.at[0] + 1.6, ty + 1.2, 118, 246, f"M4×{t.FP_ACM_SCREW_L} 18-8 flat-head, ACM → frame ({t.FP_ACM_SCREW_N}, top + sides): head flush\nunder the strip, THROUGH the flat leg (Sheet F8 C) into an M4\nnyloc behind it, tip {fmt_mm(t.FP_ACM_SCREW_TAIL)} past the nut (turned into this cut)")
    s.title(330, 402, "VIEW B — TOP-LEFT CORNER (FRONT ELEVATION, FROM THE PINHOLE, 1:3)", ha="left")
    k = 1 / 3
    b = s.view(346, 214, 190, 160, k, x0 - 2, zt + 2 - 160 / k, look="far")
    b.see(["frame-fr-"], fasteners=False)
    m = sorted(D.magnets(), key=lambda q: (-q[1], q[0]))
    (a0, z1), (a1, _) = m[:2]
    side = sorted((z for x, z in D.magnets() if x < x0 + 60), reverse=True)[:2]
    b.dh(x0, mu, 384, fmt_mm(mu - x0), ref=zt)
    b.dh(a0, a1, 384, fmt_mm(t.MAG_SPACING), ref=z1)
    b.dv(340, side[1], side[0], fmt_mm(t.MAG_SPACING), ref=mu + t.MAG_INSET)
    b.hidden("frame-fr-strip-top", "frame-fr-strip-left")
    b.lead(a1 + 220, zt - 60, 470, 394, "strip under the muslin edge (dashed)")
    b.text(x0 + 330, zt - 300, "muslin (cut to the frame less 20mm a side)", bg=True)
    b.lead(x0 + 8, zt - 420, 380, 226, "frame edge / ACM", bbox=dict(fc="white", ec="none", pad=1))
    s.notes(N.e9())
    return s


def magnet_layout():
    """The muslin's magnets in placing order, for the operating manual."""
    P, J = D.build((), rails=False)
    s = Sheet("E9 (LAYOUT)", "Muslin magnet layout — placing order (Operating Manual)", "1:10 (mm)", P, J)
    s.title(279, 376, f"MUSLIN MAGNET LAYOUT — {t.MAG_N_TOTAL} MAGNETS AT {t.MAG_SPACING}mm: {t.MAG_N_LONG} TOP + {t.MAG_N_SHORT} LEFT + {t.MAG_N_SHORT} RIGHT + {t.MAG_N_LONG} BOTTOM (corners counted on the top + bottom)", fs=10)
    k, x0, x1, z0, z1 = 1 / 10, t.FP_IMAGE_X_L, t.FP_IMAGE_X_R, t.FP_IMAGE_Z_LO, t.FP_IMAGE_Z_HI
    v = about(s, 60, 126, 438, 206, k, (x0 + x1) / 2, (z0 + z1) / 2)
    v.see(["frame-fr-"], fasteners=False)
    v.hidden("frame-fr-strip-top", "frame-fr-strip-left", "frame-fr-strip-right", "frame-fr-strip-bottom")
    v.text((x0 + x1) / 2, (z0 + z1) / 2, "MUSLIN on the ACM\n(receptive strip under all four edges, dashed)", fs=9)

    def badge(x, y, n, text, below=False):
        px, pz = v.X(x), v.Z(y)
        v.circle(px, pz, 70, fc="white", ec="#1A1A1A", lw=1.6, clip_on=False, zorder=30)
        v.text(px, pz, str(n), fs=12, bold=True)
        v.text(px + (0 if below else 100), pz - (95 if below else 0), text, fs=9, ha="center" if below else "left", va="top" if below else "center")
    badge(190, 354, 1, f"TOP — {t.MAG_N_LONG}, from the center out")
    for q in (-1, 1):
        v.ax.annotate("", xy=((x0 + x1) / 2 + q * 1700, v.Z(340)), xytext=((x0 + x1) / 2, v.Z(340)), arrowprops=dict(arrowstyle="-|>", color="#1A1A1A", lw=1.2), annotation_clip=False)
    badge(34, 236, 2, f"LEFT\n{t.MAG_N_SHORT}", True)
    badge(524, 236, 3, f"RIGHT\n{t.MAG_N_SHORT}", True)
    badge(210, 104, 4, f"BOTTOM — {t.MAG_N_LONG}")
    a, b = sorted(x for x, z in D.magnets() if z < z0 + 60)[:2]
    v.dh(a, b, 118, fmt_mm(b - a), ref=z0 + t.MAG_INSET, above=False)
    s.text(279, 92, f"To scale · muslin {fmt_num(t.MUSLIN_CUT_W)} × {fmt_mm(t.MUSLIN_CUT_H)} · magnets {fmt_dia(t.MAG_D)}, {t.MAG_INSET}mm in from the muslin edge (Sheet E9) · place in the numbered order, pulling the fabric taut outward", ha="center", fs=8)
    return s
