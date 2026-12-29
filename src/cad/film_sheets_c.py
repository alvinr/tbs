# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets_c.py — Sheets F2–F4: depth rail cut list and details, skate + brake seats + guide bracket, cross-slide bars."""
import dataclasses

import numpy as np

import film_def as D
import film_notes as N
import kernel as K
import tbs_constants as t
from film_base import HID, Sheet, about, corner
from film_sheets_d import tap
from sheet import FONT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_stock

GUIDE = "#1A1A1A"


def f2():
    P, J = D.build(muslin=False)
    s = Sheet("F2", "Depth rail (3×1½in 6061-T6 U-channel) — cut list: 6 pieces + dowel, tapped + countersunk screw holes", "A 1:5 · N/F/K 1:1.5 · S 1.2:1 · L 1:1.05 (mm)", P, J)
    s.MONO, s.HATCHED = False, True
    k, x = 1 / 5, 70
    s.title(x, 402, "A — CUT LIST  (1:5, near end at the left; right rails show the web face, left rails the open side; section = 795M51 catalog profile, no fab)", ha="left")
    csk = "BOTTOM flange, on its centerline, countersunk from INSIDE the channel (flush)"
    a, b = t.FP_BR_SEAT_SCREW_YD
    c0, c1 = t.FP_BRIDGE_SCREW_YD_BOT
    for n, (tag, key, name, count, both) in enumerate((("BR", "rail", "BR — bottom-right rail", 1, 1), ("TR", "rail", "TR — top-right rail", 1, 1), ("TL", "removable", "BL/TL — left REMOVABLE", 2, 0), ("TL", "stub", "BL/TL — left STUB", 2, 0))):
        c, g, y = D.Corner(tag), f"{tag}-rl-{key}", 372 - 36 * n
        lo, hi = K.bounds(next(p.solid for p in P if p.key == g))
        v = s.view(x, y, (hi[1] - lo[1]) * k + 4, 18, k, lo[1] - 10, c.zb - 5, look="left", shop=f"{tag} {key}")
        v.see([g], fasteners=False)
        s.text(12, y + 14, f"{name}\n{count} OFF", bold=True, fs=6.4)
        v.dh(lo[1], hi[1], y - 15 if both or key == "stub" else y - 12, f"CUT {fmt_mm(hi[1] - lo[1])}", ref=c.zb, above=False)
        v.dv(x - 5, c.zb, c.zt, fmt_stock(t.FP_RAIL_WEB), ref=lo[1])
        ends = [(lo[1], 1), (hi[1], -1)] if both else [(hi[1], -1)] if key == "stub" else []
        for e, q in ends:
            for m, d in enumerate((a, b)):
                v.cl(e + q * d, c.zb - 9, e + q * d, c.zb + 16)
                v.dh(*sorted((e, e + q * d)), y - 3 - 6 * m, fmt_mm(d), ref=c.zb, above=False, fs=5.8)
        if both:
            v.lead(lo[1] + b, c.zb, x + 60, y - 6, f"4× M8: Ø9, 90° csk Ø18 — {csk}")
        elif key == "removable":
            v.text((lo[1] + hi[1]) / 2, (c.zb + c.zt) / 2, "holes: see DETAIL N (near end) + DETAIL F (cut end) below", bg=True)
            v.cl(hi[1] + t.FP_LIFT_THUMB_YD, c.zb - 9, hi[1] + t.FP_LIFT_THUMB_YD, c.zb + 16)
            ys = sorted({j.at[1] for j in J if j.name == "TL lip screw" and j.at[1] < hi[1]})
            v.dh(lo[1], ys[0], y - 3, fmt_mm(ys[0] - lo[1]), ref=c.zb, above=False, fs=5.8)
            v.dh(ys[0], ys[-1], y - 3, f"{len(ys) - 1}× {fmt_mm((ys[-1] - ys[0]) / (len(ys) - 1))} = {fmt_mm(ys[-1] - ys[0])}, lip screw holes, both flanges (DETAIL L)", ref=c.zb, above=False, fs=5.8)
        else:
            for m, d in enumerate((c0, c1)):
                v.cl(lo[1] + d, c.zb - 9, lo[1] + d, c.zb + 16)
                v.dh(lo[1], lo[1] + d, y - 3 - 6 * m, fmt_mm(d), ref=c.zb, above=False, fs=5.8)
            v.lead(hi[1] - b, c.zb, x + 60, y + 14, f"2× M8: Ø9, 90° csk Ø18 — {csk}")
            v.lead(lo[1] + c1, c.zb, x + 60, y + 4, f"2× M6: Ø6.6, 90° csk Ø12.4 — {csk}")
    k, y = 1 / 1.5, 156
    tl, tr = D.Corner("TL"), D.Corner("TR")
    lo, hi = K.bounds(next(p.solid for p in P if p.key == "TL-rl-removable"))
    n0, cut, zb, zt = lo[1], hi[1], tl.zb, tl.zt
    # N: near end
    v = s.view(40, y, 74, 66, k, n0 - 8, zb - 12, look="left", shop="detail N")
    s.title(77, y + 72, "DETAIL N — REMOVABLE near end")
    v.see(["TL-rl-removable"], fasteners=False)
    pins = [t.FP_CORNER_SEAT_PLATE_T + q for q in t.FP_LIFT_NEAR_PIN_YD]
    r = t.FP_LIFT_PIN_D / 2 + 0.1
    for p in pins:
        for q in (-r, r):
            v.line([p + q] * 2, [zb, zb + t.FP_RAIL_WALL_T], zorder=8, **HID)
    ty, tz = t.FP_CORNER_SEAT_PLATE_T + t.FP_LIFT_NEAR_THUMB_YD, zb + t.FP_LIFT_THUMB_Z
    v.dh(n0, pins[0], y - 1, fmt_mm(pins[0] - n0), ref=zb, above=False)
    v.dh(n0, pins[1], y - 9, fmt_mm(pins[1] - n0), ref=zb, above=False)
    v.dh(n0, ty, y + 66, fmt_mm(ty - n0), ref=(zb + 50, tz))
    v.dv(38, zb, tz, fmt_mm(tz - zb), ref=(n0, ty))
    v.lead(ty + 2.5, tz + 1, 122, y + 52, "M6×1 tapped THRU the web\n(thumb screw, as Detail F)")
    v.lead(pins[1] + r, zb + 2, 122, y + 22, f"Ø{2 * r:g}\nTHRU the BOTTOM flange, {fmt_mm(t.FP_LIFT_PIN_DX)}\ninboard of its centerline\n(near end only)")
    # F: cut end
    v = s.view(200, y, 66, 66, k, cut - 85, zb - 12, look="left", shop="detail F")
    s.title(233, y + 72, "DETAIL F — REMOVABLE cut end")
    v.see(["TL-rl-removable"], fasteners=False)
    fy = cut + t.FP_LIFT_THUMB_YD
    for q in (-2.5, 2.5):
        v.line([fy + q] * 2, [zb, zb + t.FP_RAIL_WALL_T], zorder=8, **HID)
    v.dh(fy, cut, y - 1, fmt_mm(cut - fy), ref=zb, above=False)
    v.lead(fy + 2.5, zb + 2, 270, y + 44, f"M6×1 tapped THRU the BOTTOM\nflange (Ø5 drill), on its centerline —\nthe thumb screw comes up through the L\n(F10); no far dowel")
    # K: cope
    v = s.view(372, y, 66, 66, k, n0 - 8, zb - 12, look="left", shop="detail K")
    s.title(420, y + 72, "DETAIL K — END COPE, top rails only")
    v.see(["TL-rl-removable"], fasteners=False)
    cope = t.FP_RAIL_COPE_YD - n0
    v.line([n0, n0, n0 + cope], [zb + t.FP_JOINT_TOP_H, zt, zt], zorder=8, **HID)
    v.dh(n0, n0 + cope, y + 66, fmt_mm(cope), ref=zt)
    v.dv(368, zb, zb + t.FP_JOINT_TOP_H, fmt_mm(t.FP_JOINT_TOP_H), ref=n0)
    v.dv(368, zb + t.FP_JOINT_TOP_H, zt, fmt_mm(t.FP_RAIL_COPE_D), ref=n0)
    v.lead(n0 + cope, zb + t.FP_JOINT_TOP_H, 444, y + 40, f"Ø6 drill first, saw to it, file square.\n{fmt_mm(cope)} long at a saddle (TR both ends, TL\nremovable near end) · {fmt_mm(t.FP_RAIL_COPE_YD - t.FP_RAIL_END_FLANGE_T)} at the TL stub's\nfar end")
    # S: rack-back stop
    k, y = 1.2, 88
    g, by, bz = "TL-rl-stop", t.FP_RACK_STOP_YD, tl.zc + t.FP_RACK_STOP_ZC
    x0, x1 = tl.wi, tl.wi + t.FP_RACK_STOP_L
    s.title(12, y + 48, "DETAIL S — RACK-BACK STOP ×4", ha="left")
    v = s.view(34, y + 22, 76, 22, k, x0 - 4, bz - 9, shop="stop face")
    v.see([g], ["TL-rl-stop-face"], fasteners=False)
    for q in (-1, 1):
        tap(v, x0, bz + q * t.FP_RACK_STOP_SCREW_DZ, 3, t.FP_RACK_STOP_SCREW_TAP_D, t.FP_RACK_STOP_SCREW_DEPTH, dirx=1)
    v.dh(x0, x1, y + 43, fmt_mm(x1 - x0), ref=bz)
    v.dv(110, bz - t.FP_RACK_STOP_H / 2, bz + t.FP_RACK_STOP_H / 2, fmt_mm(t.FP_RACK_STOP_H), ref=x1, right=True)
    v.dv(28, bz - t.FP_RACK_STOP_SCREW_DZ, bz + t.FP_RACK_STOP_SCREW_DZ, fmt_mm(2 * t.FP_RACK_STOP_SCREW_DZ), ref=x0)
    v.dv(20, bz - t.FP_RACK_STOP_H / 2, bz - t.FP_RACK_STOP_SCREW_DZ, fmt_mm(t.FP_RACK_STOP_H / 2 - t.FP_RACK_STOP_SCREW_DZ), ref=x0)
    v = s.view(34, y - 8, 76, 28, k, x0 - 4, by - 3, look="top", shop="stop plan")
    v.see([g], fasteners=False)
    v.dv(110, by, by + t.XSLIDE_UHMW_T, fmt_mm(t.XSLIDE_UHMW_T), ref=x1, right=True)
    v.dv(122, by + t.XSLIDE_UHMW_T, by + t.XSLIDE_UHMW_T + t.FP_RACK_STOP_T, fmt_in(t.FP_RACK_STOP_T), ref=x1, right=True)
    p0 = by + t.XSLIDE_UHMW_T + t.FP_RACK_STOP_T
    tap(v, x0, p0 - t.FP_RACK_STOP_T / 2, 3, t.FP_RACK_STOP_SCREW_TAP_D, t.FP_RACK_STOP_SCREW_DEPTH, dirx=1)
    v.dv(28, p0 - t.FP_RACK_STOP_T, p0 - t.FP_RACK_STOP_T / 2, fmt_mm(t.FP_RACK_STOP_T / 2), ref=x0)
    v.dv(110, p0, p0 + t.FP_RACK_STOP_T, fmt_in(t.FP_RACK_STOP_T), ref=x1, right=True)
    v.lead(x0 + 24, p0 + t.FP_RACK_STOP_T + t.FP_RACK_PACKER_T / 2, 60, y + 21, "packer, 1/16in, filed to fit")
    ends, hole = {q: K.bounds(s.by[f"{q}-rl-rail"].solid)[1][1] for q in ("BR", "TR")}, by + t.XSLIDE_UHMW_T + t.FP_RACK_STOP_T / 2
    s.text(12, y - 11, f"S2 plan, pinhole at the bottom: UHMW, block (2× M3 tapped {t.FP_RACK_STOP_SCREW_DEPTH}mm deep),\n"
           f"second ¼in piece, packer. TR: packer only, {fmt_mm(tl.cx + t.FP_SADDLE_W / 2 - x0)} long, no second piece.\n"
           f"Their holes in the rail's web are match-drilled (note 4); for reference they come {fmt_mm(ends['BR'] - hole)} from the rail's far end\n"
           f"(TR {fmt_mm(ends['TR'] - hole)}), {fmt_mm(bz - t.FP_RACK_STOP_SCREW_DZ - zb)} and {fmt_mm(bz + t.FP_RACK_STOP_SCREW_DZ - zb)} above its bottom face", fs=6.2)
    # L: lips
    v = s.view(222, y - 30, 72, 84, 0.95, tl.wo - 8, zb - 6)
    s.title(210, y + 58, "DETAIL L — RAIL LIPS ×12 (2 per rail): section on a lip screw", ha="left")
    at_x, at, _ = next(j for j in J if j.name == "TL lip screw").at
    v.cut(at, ["TL-rl-removable", "TL-rl-lip"])
    gx = tl.cx + tl.cin * t.FP_GUIDE_X
    for z in (t.FP_GUIDE_Z_BOT, t.FP_GUIDE_Z_TOP):
        v.rect(gx - t.FP_GUIDE_OD / 2, tl.zc + z - t.FP_GUIDE_W / 2, t.FP_GUIDE_OD, t.FP_GUIDE_W, fc="none", ec=GUIDE, ls="--", zorder=9)
    v.dh(tl.toe - t.FP_LIP_BAR, tl.toe, y + 52, fmt_stock(t.FP_LIP_BAR), ref=zt)
    v.dh(tl.wi, tl.toe - t.FP_LIP_BAR, y - 31, f"{fmt_mm(round(tl.toe - t.FP_LIP_BAR - tl.wi, 3))} web → lip", ref=zb + 9, above=False)
    v.dh(at_x, tl.toe, y - 31, fmt_mm(tl.toe - at_x), ref=zb, above=False)
    s.text(300, y + 50, N.lips(), fs=6.2)
    s.notes(N.f2())
    return s


def f3():
    P, J = D.build(("BL", "BR", "TR"), rails=False, muslin=False)
    s = Sheet("F3", "Acetal skate (4-wheel) — tapped Ø10 axles, carriage-plate hole coordinates, rail-brake seats + TR springs", "A 2:1 · B 1:1 · C 1.2:1 · G 1.2:1 (mm)", P, J)
    s.MONO, s.HATCHED = False, True
    c, r = D.Corner("BR"), t.SKATE_AXLE_OD / 2
    s.title(20, 402, "A — SKATE AXLES  (Ø10 304 bar, turned; 2:1) AND ROLLERS", ha="left")
    for n, (key, name, z, L) in enumerate((("BR-sk-load0-axle", "LOAD", c.zc + t.SKATE_LOAD_Z, t.SKATE_AXLE_LEN), ("BR-sk-keep0-axle", "KEEPER", c.zc + t.SKATE_KEEPER_Z, t.SKATE_KEEPER_AXLE_LEN))):
        y = 356 - 48 * n
        v = s.view(50, y, 110, 28, 2, c.pin - 5, z - 7, shop=f"{name} axle")
        v.see([key], fasteners=False, mono=True)
        g0 = c.pin + L - t.SKATE_AXLE_END - 1.1
        s.text(12, y + 17, f"{name} axle ×8", bold=True, fs=6.4)
        for q in (-1, 1):
            v.line([c.pin, c.pin + t.SKATE_AXLE_TAP_DEPTH], [z + q * 2.5] * 2, zorder=8, **HID)
        v.line([c.pin + t.SKATE_AXLE_TAP_DEPTH] * 2, [z - 2.5, z + 2.5], zorder=8, **HID)
        v.cl(c.pin - 3, z, c.pin + L + 3, z)
        v.dh(c.pin, c.pin + L, y - 2, fmt_mm(L), ref=z - r, above=False)
        v.dh(g0, c.pin + L, y + 29, f"groove {fmt_mm(c.pin + L - g0)} from end", ref=z + r)
        v.dv(162, z - r, z + r, f"{fmt_dia(t.SKATE_AXLE_OD)} h9", ref=c.pin + L, right=True)
        if n:
            v.lead(g0 + 0.5, z - r + 0.2, 90, y - 16, f"DIN 471 groove Ø{D.GROOVE_D} × 1.1mm (Ø10 circlip)")
        else:
            v.lead(c.pin + 6, z + 2.5, 40, y + 37, f"M6×1 tapped {t.SKATE_AXLE_TAP_DEPTH}mm deep (plate end)")
    for y, key, name, od, wide, up in ((356, "load0", "LOAD", t.SKATE_ROLLER_OD, t.SKATE_ROLLER_W, t.SKATE_LOAD_Z), (306, "keep0", "KEEPER", t.SKATE_KEEPER_OD, t.SKATE_KEEPER_W, t.SKATE_KEEPER_Z)):
        z = c.zc + up
        v = s.view(212, y - 4, 28, 36, 1, c.cx - 14, z - 18, shop=f"{name} roller")
        s.text(226, y + 40, f"{name} roller ×8 (1:1)", bold=True, fs=6.4, ha="center")
        v.cut(c.py - t.SKATE_ROLLER_SP / 2, [f"BR-sk-{key}-roller"], fasteners=False)
        v.cl(c.cx - wide / 2 - 3, z, c.cx + wide / 2 + 3, z)
        v.dh(c.cx - wide / 2, c.cx + wide / 2, y - 6, fmt_mm(wide), ref=z - od / 2, above=False)
        v.dv(210, z - od / 2, z + od / 2, fmt_dia(od), ref=c.cx - wide / 2)
        v.lead(c.cx + wide / 2, z + t.SKATE_ROLLER_BORE_D / 2, 246, y + 24, f"bore {fmt_dia(t.SKATE_ROLLER_BORE_D)}\n+{t.SKATE_ROLLER_BORE_TOL:g}/0")
    # C: brake seats
    q = D.Corner("TR")
    k, y, base = 1.2, 226, q.zt
    bx, by, low = q.brake_x, q.brake_y, q.zt - t.FP_BRAKE_SEAT_DROP
    stop = base + t.FP_TR_BRAKE_STACK_H + t.FP_TR_BRAKE_STUD
    v = s.view(40, y, 66, 44, k, q.pin - 8, low - 3, shop="C1")
    s.title(12, y + 56, "C1 — TR SEAT + CUP  (section on the stud)", ha="left")
    v.cut(by, ["TR-sk-brake-seat", "TR-sk-brake-cup"], fasteners=False)
    v.line([q.pin - 8, q.pin + 46], [base] * 2, clip=False, zorder=8, **HID)
    s.text(12, v.y + (base - v.z0) * k + 1.2, "flange top", fs=5.8, va="center")
    ox, lg, lt = bx + t.FP_TR_BRAKE_LEDGE_OVER, t.FP_TR_BRAKE_LEG_T, t.FP_TR_BRAKE_LEDGE_T
    v.cl(bx, low - 2, bx, stop + 4)
    v.dh(q.pin, ox, y + 48, fmt_mm(ox - q.pin), ref=stop)
    v.dh(q.pin, q.pin + lg, y - 4, fmt_mm(lg), ref=low, above=False)
    v.dh(q.pin, bx, y - 11, fmt_mm(bx - q.pin), ref=(low, base), above=False)
    v.dh(bx - t.FP_TR_BRAKE_CUP_OD / 2, bx + t.FP_TR_BRAKE_CUP_OD / 2, y - 18, fmt_dia(t.FP_TR_BRAKE_CUP_OD), ref=base + 1, above=False)
    v.dv(34, low, stop, fmt_mm(stop - low), ref=q.pin)
    v.dv(100, stop - lt, stop, fmt_mm(lt), ref=ox, right=True)
    v.dv(100, base + t.FP_TR_BRAKE_CUP_GAP, stop - lt, fmt_mm(stop - lt - base - t.FP_TR_BRAKE_CUP_GAP), ref=bx + t.FP_TR_BRAKE_CUP_OD / 2, right=True)
    v.lead(bx + 2.5, stop - 2, 112, y + 46, "M6×1\ntapped thru")
    v.lead(bx + t.FP_TR_BRAKE_CUP_OD / 2 - 1, base + 3, 84, y - 22, f"cup bore Ø{t.FP_TR_BRAKE_CUP_BORE} +0.1/0 thru,\nfillet-welded under the ledge")
    w = t.FP_TR_BRAKE_SEAT_W / 2
    v = s.view(136, y, 48, 44, k, by - 20, low - 3, look="left", shop="C2")
    s.title(160, y + 56, "C2 — TR leg face")
    v.see(["TR-sk-brake-seat"], fasteners=False, mono=True)
    e, up = t.FP_BRAKE_SEAT_SCREW_END, t.FP_BRAKE_SEAT_SCREW_UP
    v.dh(by - w, by + w, y + 48, fmt_mm(2 * w), ref=stop)
    v.dh(by - w, by - w + e, y - 4, fmt_mm(e), ref=(low, low + up), above=False)
    v.dh(by - w + e, by + w - e, y - 4, fmt_mm(2 * (w - e)), ref=low + up, above=False)
    v.dv(182, low, low + up, fmt_mm(up), ref=(by + w, by + w - e), right=True)
    v.cl(by, stop - 8, by, stop + 3)
    # C3
    low, led = c.zt - t.FP_BRAKE_SEAT_DROP, c.zt + t.FP_RAIL_BRAKE_LEDGE_H
    lo, hi = K.bounds(next(p.solid for p in P if p.key == "BR-sk-brake-seat"))
    v = s.view(196, y, 58, 44, k, c.pin - 5, low - 3, shop="C3 end")
    s.title(196, y + 56, "C3 — BL/BR TOGGLE SEAT", ha="left")
    v.see(["BR-sk-brake-seat"], fasteners=False, mono=True)
    for m in (-1, 1):
        for d in (-1.65, 1.65):
            v.line([c.brake_x + m * t.FP_CLAMP_HOLE_DX / 2 + d] * 2, [led - t.FP_BRAKE_SEAT_T, led], zorder=8, **HID)
    v.dh(c.pin, c.pin + t.FP_BRAKE_SEAT_LEG, y + 43, fmt_stock(t.FP_BRAKE_SEAT_LEG), ref=led)
    h0, h1 = sorted(c.brake_x + m * t.FP_CLAMP_HOLE_DX / 2 for m in (-1, 1))
    v.dh(c.pin, h0, y + 34, fmt_mm(h0 - c.pin), ref=led)
    v.dh(h0, h1, y + 34, fmt_mm(h1 - h0), ref=led)
    v.dv(194, low, led, fmt_mm(led - low), ref=c.pin)
    v2 = s.view(196, y - 44, 58, 28, k, lo[1] - 5, low - 3, look="left", shop="C3 face")
    v2.see(["BR-sk-brake-seat"], fasteners=False, mono=True)
    v2.dv(192, low, low + up, fmt_mm(up), ref=(lo[1], lo[1] + e))
    v2.dh(lo[1], hi[1], y - 11, fmt_mm(hi[1] - lo[1]), ref=led)
    hy = next(q[1] for q, r in K.holes(s.by["BR-sk-brake-seat"].solid, 2))
    v2.dh(lo[1], hy, y - 19, f"{fmt_mm(hy - lo[1])} (ledge M4)", ref=led)
    v2.dh(lo[1], lo[1] + e, y - 46, fmt_mm(e), ref=low + up, above=False)
    v2.dh(lo[1] + e, hi[1] - e, y - 46, fmt_mm(hi[1] - lo[1] - 2 * e), ref=low + up, above=False)
    s.text(196, y - 56, "1½ × 1½ × ⅛in 304 angle (8993K151), leg face\ntrimmed, ledge uncut; ledge tapped 2× M4 THRU\n"
           f"from the 5128A63 base (M4×12 hex, no nuts),\n{fmt_mm(t.FP_BRAKE_SEAT_LEG + c.pin - c.brake_x - t.FP_CLAMP_HOLE_DX / 2)} to edge", fs=6)
    chart(s, 40, 104, 140, 48)
    # B: carriage plate
    b, k, y = D.Corner("BL"), 1, 214
    v = s.view(296, y, 100, 182, k, b.py - 50, b.ptop - t.CARRIAGE_PLATE_H - 6, look="left", shop="carriage plate")
    s.title(346, 412, "B — CARRIAGE PLATE  (¼in 6061-T6; datum = bottom-left, all dims to hole centers)")
    v.see(["BL-sk-plate"], fasteners=False, mono=True)
    x0, x1, z0, z1 = b.py - t.CARRIAGE_PLATE_W / 2, b.py + t.CARRIAGE_PLATE_W / 2, b.ptop - t.CARRIAGE_PLATE_H, b.ptop
    ax, load, keep = (b.py - t.SKATE_ROLLER_SP / 2, b.py + t.SKATE_ROLLER_SP / 2), b.zc + t.SKATE_LOAD_Z, b.zc + t.SKATE_KEEPER_Z
    j1, gz = [b.spz + q for q in t.FP_J1_SCREW_Z], [b.zc + q for q in t.FP_GUIDE_SCREW_Z]
    for z in j1:
        v.circle(b.bc, z, 9, zorder=8, **HID)
    v.dh(x0, ax[0], y + 193, fmt_mm(ax[0] - x0), ref=(z1, keep))
    v.dh(*ax, y + 193, fmt_mm(ax[1] - ax[0]), ref=keep)
    seat = {q: sorted(j.at[1:] for j in J if j.name == f"{q} brake seat screw") for q in ("BL", "TR")}
    (b0, bz), (b1, _) = seat["BL"]
    v.dh(x0, b0, y + 184, fmt_mm(b0 - x0), ref=(z1, bz))
    v.dh(b0, b1, y + 184, fmt_mm(b1 - b0), ref=bz)
    v.dv(290, bz, z1, fmt_mm(z1 - bz), ref=(b0, x0))
    v.dh(x0, b.bc, y - 1, fmt_mm(b.bc - x0), ref=(z0, j1[0]), above=False)
    v.dh(x0, b.py, y - 9, f"{fmt_mm(b.py - x0)} (guide screws)", ref=(z0, gz[0]), above=False)
    v.dh(x0, x1, y - 17, fmt_mm(x1 - x0), ref=z0, above=False)
    v.dv(280, z0, z1, fmt_mm(z1 - z0), ref=x0)
    for p, u in zip([z0, *j1], j1):
        v.dv(290, p, u, fmt_mm(u - p), ref=(x0 if p == z0 else b.bc, b.bc))
    v.dv(414, z0, load, fmt_mm(load - z0), ref=(x1, ax[1]), right=True)
    v.dv(414, load, keep, fmt_mm(keep - load), ref=ax[1], right=True)
    v.dv(402, load, gz[0], fmt_mm(gz[0] - load), ref=(ax[1], b.py), right=True)
    v.dv(402, *gz, fmt_mm(gz[1] - gz[0]), ref=b.py, right=True)
    v.lead(ax[1] + 6, keep + 1, 432, 382, "4× Ø6.6, 90° csk Ø12.4 on the OUTER face\n(M6 flat-head → axle; 2 load + 2 keeper)")
    v.lead(b.py - 1.6, gz[0] - 1.6, v.x + (x0 + 4 - v.x0) * v.k, v.y + (load - 21 - v.z0) * v.k, f"2× {fmt_dia(t.FP_GUIDE_SCREW_CLR_D)} thru on\nthe plate center:\nguide bracket (M4×{t.FP_GUIDE_SCREW_L}\nflat-head → J1\nspacer, Detail G)", ha="left")
    v.lead(b.bc + 4.5, j1[1], 432, 258, "J1: 3× Ø9 in one column, 90° csk Ø18 on the RAIL-side\nface (M8×20 flat-head → J1 spacer, Sheet F4)")
    v.lead(*[(j.at[1] + 1.7, j.at[2]) for j in J if j.name == "BL brake seat screw"][1], 432, 398, f"2× M4 match-drilled for the rail-brake seat:\nBL + BR as shown; TR {fmt_mm(seat['TR'][0][0] - x0)} and {fmt_mm(seat['TR'][1][0] - x0)}\nfrom the same edge, same height; TL none", ha="right")
    # G: guide bracket
    k, y = 1.2, 94
    zlo, zhi, gx = c.zc + t.FP_GUIDE_Z_BOT, c.zc + t.FP_GUIDE_Z_TOP, c.cx + c.cin * t.FP_GUIDE_X
    z0, z1 = zlo + t.FP_GUIDE_W / 2 + t.FP_GUIDE_SHIM_T, zhi - t.FP_GUIDE_W / 2 - t.FP_GUIDE_SHIM_T
    v = s.view(296, y, 100, 82, k, c.pin - 30, c.zc - 34)
    s.title(296, y + 92, "G — GUIDE BRACKET + ROLLERS  (section on the pins, 1.2:1)", ha="left")
    v.cut(c.py, [f"BR-sk-{q}" for q in ("bracket", "guide", "pin", "shim", "plate", "spacer")])
    v.cl(gx, c.zc - 34, gx, c.zc + 34)
    end = gx + t.FP_GUIDE_ARM_W / 2
    v.dh(c.pin, gx, y + 84, f"{fmt_mm(round(gx - c.pin, 3))} to the pin", ref=(z1, zhi))
    v.dh(c.pin, c.pin + t.FP_GUIDE_SPINE_T, y - 1, fmt_in(t.FP_GUIDE_SPINE_T), ref=z0, above=False)
    v.dv(292, z0, z1, fmt_mm(z1 - z0), ref=c.pin)
    v.dv(388, z0, z0 + t.FP_GUIDE_ARM_T, fmt_mm(t.FP_GUIDE_ARM_T), ref=end, right=True)
    v.dv(388, z0 + t.FP_GUIDE_ARM_T, z1 - t.FP_GUIDE_ARM_T, fmt_mm(z1 - z0 - 2 * t.FP_GUIDE_ARM_T), ref=end, right=True)
    v.dv(372, c.zc + t.FP_GUIDE_SCREW_Z[0], c.zc + t.FP_GUIDE_SCREW_Z[1], fmt_mm(t.FP_GUIDE_SCREW_Z[1] - t.FP_GUIDE_SCREW_Z[0]), ref=c.pin + 8, right=True)
    v.dv(372, z0, c.zc + t.FP_GUIDE_SCREW_Z[0], fmt_mm(c.zc + t.FP_GUIDE_SCREW_Z[0] - z0), ref=(end, c.pin + 8), right=True)
    s.text(406, y + 82, f"6061-T6 C bracket ×4, a {t.FP_GUIDE_ARM_W}mm slice of 2 × 2in bar;\narm ends R8 about the pin bore.\nPin bores Ø12.00 +0.02/+0.05 thru the arms; Ø12 h9 304\n"
           f"pins {fmt_mm(t.FP_GUIDE_PIN_L)} long, bonded in (Loctite 638), flush with\nthe arm's far face.\nGuides 6001-2RS (12 × 28 × 8, 440C), inner ring bonded on\n"
           f"the pin (Loctite 641) over a {t.FP_GUIDE_SHIM_T:g}mm 12 × 18 shim\n(98089A344; drill the ID to Ø12.2 if tight).\nSpine: 2× {fmt_dia(t.FP_GUIDE_SCREW_CLR_D)}, 90° csk {fmt_dia(t.FP_GUIDE_SCREW_CSK)} on the channel face;\n"
           f"M4×{t.FP_GUIDE_SCREW_L} flat-heads through the plate into the J1 spacer,\ntapped M4 {t.FP_GUIDE_SCREW_TAP}mm deep, drilled {t.FP_GUIDE_SCREW_DRILL}mm (F4 View F).\n"
           f"Bottom guide {t.FP_GUIDE_BOT_GAP:g}mm over the bottom flange, top guide\n{t.FP_GUIDE_TOP_GAP:g}mm under the top flange (E5 A-A).", fs=6.2)
    v = s.view(406, y - 1, 60, 24, k, c.pin - 3, c.py - 10, look="top", shop="guide bracket")
    s.title(406, y + 32, "THE BRACKET FROM ABOVE (1.2:1)", ha="left", fs=7)
    v.see(["BR-sk-bracket"], fasteners=False, mono=True)
    w = t.FP_GUIDE_ARM_W / 2
    v.cl(c.pin - 3, c.py, end + 3, c.py)
    v.dh(c.pin, gx, y - 5, f"{fmt_mm(round(gx - c.pin, 3))}", ref=(c.py - w, c.py), above=False)
    v.dv(v.x + (end - v.x0) * k + 8, c.py - w, c.py, fmt_mm(w), ref=(end - w, gx), right=True)
    v.dv(v.x + (end - v.x0) * k + 16, c.py - w, c.py + w, fmt_mm(2 * w), ref=end - w, right=True)
    v.lead(gx - 4.2, c.py + 4.2, v.x + 5, y + 25, "Ø12 bore in both arms", ha="left")
    s.notes(N.f3())
    return s


def chart(s, x, y, w, h):
    """C4: pad load against stack deflection, from the disc-spring formula."""
    n, stop = t.FP_TR_BRAKE_SPRING_N, t.FP_TR_BRAKE_SPRING_N * t.FP_TR_BRAKE_SPRING_S
    f = lambda d: t.disc_spring_force(t.FP_TR_BRAKE_SPRING_OD, t.FP_TR_BRAKE_SPRING_ID, t.FP_TR_BRAKE_SPRING_T, t.FP_TR_BRAKE_SPRING_H0, d / n, t.FP_TR_BRAKE_SPRING_E)
    top, tol = n * t.FP_TR_BRAKE_SPRING_H0, 0.3
    ax = s.fig.add_axes([x / s.w, y / s.h, w / s.w, h / s.h])
    d = np.linspace(0, top, 60)
    ax.plot(d, [f(q) for q in d], color="#1A1A1A", lw=1.2)
    ax.axvspan(stop - tol, stop + tol, color="#D8D8D8", zorder=0)
    ax.plot([stop], [f(stop)], "o", color="#1A1A1A", ms=4)
    ax.annotate(f"stop: {fmt_mm(stop)} → {t.FP_TR_BRAKE_FORCE} N", (stop, f(stop)), (0.12, 176), fontsize=6.2, arrowprops=dict(arrowstyle="-", lw=0.6), **FONT)
    ax.text(stop, 60, f"±{tol}mm stack-up →\n{f(stop - tol):.0f}–{f(top):.0f} N", fontsize=6, ha="center", **FONT)
    ax.set_xlabel("stack deflection (mm)", fontsize=6, **FONT)
    ax.set_ylabel("pad load (N)", fontsize=6, **FONT)
    ax.tick_params(labelsize=5.4, length=2)
    ax.set_ylim(-10, 218)
    s.title(x - 28, y + h + 3, f"C4 — TR SPRINGS: {n}× DIN 2093 C {t.FP_TR_BRAKE_SPRING_OD}×{t.FP_TR_BRAKE_SPRING_ID}×{t.FP_TR_BRAKE_SPRING_T}mm in series, 1.4310", ha="left")


LAID = [[0, 0, 1], [-1, 0, 0], [0, -1, 0]]                # an upright bar laid down: Z runs along the page, the face toward the film faces the reader


def f4():
    c, P, J = corner("BL")
    way = next(p for p in P if p.key == "BL-sk-zway")
    P.append(dataclasses.replace(way, key="laid-zway", solid=K.place(way.solid, LAID, (c.gi, c.bc, c.g0), (0, 0, 0))))
    s = Sheet("F4", "Cross-slide parts — Z + X 304 flat bars, brass gib, UHMW pads, J1 spacer", "A/B 1:1.35 · C–E 1:1 · F 1.4:1 (mm)", P, J)
    k, W, h, e = 1 / 1.35, fmt_stock(t.XSLIDE_BAR_W), t.XSLIDE_BAR_W / 2, t.FP_STOP_EDGE
    stop = f"end-stop set screw\n(M6×8 flat tip 92605A127, {fmt_mm(t.FP_STOP_PROUD)} proud on the pad side)"
    L, y = t.XSLIDE_Z_BAR_LEN, 340
    v = s.view(44, y, 402, 36, k, -6, -24)
    s.title(44, 400, f"A — Z (TILT) SLIDE BAR  ·  304 flat ¼×1½in, {L}mm ×4 · 3× Ø6.6 csk (M6 → J1 spacer) · 2 end stops", ha="left")
    v.see(["laid-zway"], fasteners=False)
    v.cl(-4, 0, L + 4, 0)
    for u in (e, L - e):
        v.thread_end(u, 0, 6)
    z = [0, *t.FP_ZBAR_SCREW_Z]
    for a, b in zip(z, z[1:]):
        v.dh(a, b, y + 41, fmt_mm(b - a), ref=(h if a == 0 else 0, 0))
    v.dh(0, e, y - 1, fmt_mm(e), ref=(-h, 0), above=False)
    v.dh(L - e, L, y - 1, fmt_mm(e), ref=(0, -h), above=False)
    v.dh(0, L, y - 9, fmt_mm(L), ref=-h, above=False)
    v.dv(38, -h, h, W, ref=0)
    v.dv(448, -h, 0, f"{fmt_mm(h)} (on CL)", ref=L, right=True)
    v.lead(L - e, 3.4, 300, y + 50, f"2× M6 tapped THRU — {stop}")
    # B
    L, y, zc = t.XSLIDE_X_BAR_LEN, 256, sum(c.pz) / 2
    v = s.view(44, y, 300, 36, k, c.zin - 6, zc - 24, look="far")
    s.title(44, 316, f"B — X (SWING) SLIDE BAR  ·  304 flat ¼×1½in, {L}mm ×4 · J2-welded end at x=0 (F5) · free-end stop", ha="left")
    v.see(["BL-zc-xway"], fasteners=False)
    v.cl(c.zin - 4, zc, c.pend + 4, zc)
    v.thread_end(c.pend - e, zc, 6)
    v.dh(c.pend - e, c.pend, y - 1, fmt_mm(e), ref=(zc, zc - h), above=False)
    v.dh(c.zin, c.pend, y - 9, fmt_mm(L), ref=zc - h, above=False)
    v.dv(38, zc - h, zc + h, W, ref=c.zin)
    v.dv(346, zc - h, zc, f"{fmt_mm(h)} (on CL)", ref=c.pend, right=True)
    v.lead(c.pend - e, zc + 3.4, 200, y + 44, f"1× M6 tapped THRU — {stop}")
    # C–E
    y = 176
    for x, key, look, title in ((52, "BL-xc-gib", "top", f"C — GIB · brass flat {fmt_in(t.XSLIDE_GIB_W)} × {fmt_in(t.XSLIDE_GIB_T)} ×4"), (182, "BL-xc-pad-front", "far", f"D — X PAD · UHMW {fmt_mm(t.XSLIDE_UHMW_T)} ×8 (4 with the hole)"),
                                (312, "BL-zc-pad", "left", f"E — Z PAD · UHMW {fmt_mm(t.XSLIDE_UHMW_T)} ×4")):
        lo, hi = K.bounds(next(p.solid for p in P if p.key == key))
        a, b = {"top": (0, 1), "far": (0, 2), "left": (1, 2)}[look]
        v = about(s, x, y, 80, 60, 1, (lo[a] + hi[a]) / 2, (lo[b] + hi[b]) / 2, look=look)
        s.title(x + 40, y + 62, title, fs=8)
        v.see([key], fasteners=False)
        v.dh(lo[a], hi[a], y - 1, fmt_mm(hi[a] - lo[a]), ref=lo[b], above=False)
        v.dv(x - 2, lo[b], hi[b], fmt_mm(hi[b] - lo[b]), ref=lo[a])
        if "pad" in key:                                  # the lock lever's stud passes the pad
            u, w = (c.jx, c.xcz[1] - t.FP_XLOCK_FROM_FILM) if "xc" in key else (c.zy0 + t.FP_ZLOCK_Y, c.zcz[1] - D.ZLOCK_END)
            v.dh(lo[a], u, y + 58, fmt_mm(u - lo[a]), ref=(hi[b], w))
            v.dv(x + 80, w, hi[b], fmt_mm(hi[b] - w), ref=(u, hi[a]), right=True)
            v.lead(u + 2.5, w - 2.5, x + 86, y + 6, fmt_dia(t.FP_LOCK_PAD_HOLE_D))
    # F
    k, y, z0 = 1.4, 172, c.spz
    v = s.view(464, y, 44, 216, k, c.bc - 16, z0 - 3, look="left")
    s.title(552, 416, f"F — J1 SPACER · 6061, {fmt_stock(t.FP_J1_SPACER_T)} thick ×4", ha="right")
    v.see(["BL-sk-spacer"], fasteners=False)
    w = t.FP_J1_SPACER_W / 2
    v.cl(c.bc, z0 - 4, c.bc, z0 + t.FP_J1_SPACER_L + 4)
    m8, m6, m4 = [z0 + q for q in t.FP_J1_SCREW_Z], [c.g0 + q for q in t.FP_ZBAR_SCREW_Z], [c.zc + q for q in t.FP_GUIDE_SCREW_Z]
    for z in m8:
        v.circle(c.bc, z, 4, zorder=8, **HID)
    for z in m4:
        v.circle(c.py, z, t.FP_GUIDE_SCREW_D / 2, zorder=8, **HID | {"ec": GUIDE, "color": GUIDE})
    v.dv(462, z0, z0 + t.FP_J1_SPACER_L, fmt_mm(t.FP_J1_SPACER_L), ref=c.bc - w)
    v.dh(c.bc - w, c.bc, y - 1, fmt_mm(w), ref=z0, above=False)
    v.dh(c.bc - w, c.bc + w, y - 9, fmt_stock(2 * w), ref=z0, above=False)
    v.dh(c.bc - w, c.py, y + 218, f"{fmt_mm(c.py - c.bc + w)} (M4)", ref=(z0 + t.FP_J1_SPACER_L, m4[-1]))
    for px, run, note, name, color in ((510, m8, "", "M8 (J1)", "#404040"), (524, m6, " (ref)", "M6 (ref)", "#404040"), (538, m4, "", "M4 (G)", GUIDE)):
        for a, b in zip([z0, *run], run):
            v.dv(px, a, b, fmt_mm(b - a) + note, ref=(c.bc + w if a == z0 else c.bc, c.bc), right=True, fs=5.8)
        s.text(px, y - 2, name, fs=5.4, ha="center", color=color)
    s.text(424, 409, f"From the BACK (dashed): 3× M8 tapped {t.FP_J1_TAP_DEPTH}mm deep (J1); 2× M4 tapped {t.FP_GUIDE_SCREW_TAP}mm, drilled {t.FP_GUIDE_SCREW_DRILL}mm (guide bracket,\nF3 G). "
           f"From the BAR face (solid): 3× M6 through the bar's holes, tapped {t.FP_ZBAR_TAP}mm, drilled\n{t.FP_ZBAR_DRILL}mm deep, no deeper (note 4). Top corners: each M6 3mm lower than drawn", fs=5.6)
    s.notes(N.f4())
    return s
