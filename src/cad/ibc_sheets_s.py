# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_sheets_s.py — the stacking and securing sheets, from ibc_def.py, with the totes, their plumbing and the port box."""
import functools
import math
import re
from dataclasses import replace

import corridor_at as cp
import hose_def as H
import ibc_def as D
import ibc_frame_cutlist as cl
import ibc_layout as A
import ibc_notes as N
import kernel as K
import sheet as S
import tbs_constants as t
import tote_def as TD
import water_kit_def as WKIT
import water_parts as WP
import waterpanel_def as W
from ibc_sheets_a import BASE, BROWN, BX, FX, GREY, SQ, TOP, YF, YN, Z1, Z2, Z3, Z4
from part import PLY, Part
from shop_views import chain, face, mm, small
from tbs_constants import C_CL, C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num

STRAP, FLEX = "#9A6410", "#E0A800"
TOTE = {"IBC-1": "IBC Blue #1", "IBC-2": "IBC Blue #2", "IBC-3": "IBC Brown (developer)", "IBC-4": "IBC Waste"}
FAR_TOTES, NEAR_TOTES = ("IBC Blue #2", "IBC Waste"), ("IBC Blue #1", "IBC Brown")
NEAR_Y, FAR_Y, COL = t.BLUE_IBC_Y, t.IBC_FAR_Y, t.IBC_COL_X
SHELL = ("wall-", "floor", "roof")
RUN = re.compile(r"(IBC-[1-4]|BV-1[2-7]|3W-DV-01|CV-[1-3]|X1 (one-way|fill|riser|drop|port bushing)|X[34] (pipe|port bushing)|Fill tee|(Blue d|D)raw tee|DV-01 |Waste (merge|riser)|P-05 (->|discharge)|P-03 (->|discharge))")
NOT_RUN = re.compile(r"ghost|swing|P-clip|washer|bulkhead|camlock|dust cap|block \(18mm")
CAPS = (("IBC-1", NEAR_Y, 1, "X1 FILL in (BV-16)", "DRAW → BV-12 → P-01"), ("IBC-2", FAR_Y, 1, "X1 FILL in (BV-17)", "DRAW → BV-13 → P-01"),
        ("IBC-3", NEAR_Y, 0, "DV-01 RECYCLE in", "DRAW → BV-14 → P-02 / P-05"), ("IBC-4", FAR_Y, 0, "WASTE MERGE in\n(CV-2 / CV-3)", "DRAW → BV-15 → P-03"))
BLUE, RECYCLE, WASTE = t.C_PIPE_FRESH, t.C_PIPE_RECYCLE, t.C_PIPE_WASTE


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 7, "IBC STACKING & SECURING", "TBS-001"


def pale(parts, f):
    for q in parts:
        q.color = "#" + "".join(f"{round(255 - (255 - int(q.color[i:i + 2], 16)) * f):02X}" for i in (1, 3, 5))
    return parts


@functools.cache
def parts():
    P, J = D.build(True, with_arms=False)
    e, s, x0 = t.END_WALL_T, t.CONTAINER_WALL_SHEET_T, 4300
    P.append(Part("floor", "Container floor", K.box(x0, 0, -t.CONTAINER_FLOOR_PLY_T, t.C_LEN - x0, t.C_WID, t.CONTAINER_FLOOR_PLY_T), "plywood", "", PLY, make="context"))
    P.append(Part("roof", "Container ceiling", K.box(x0, 0, t.C_HGT, t.C_LEN + e - x0, t.C_WID, t.CONTAINER_ROOF_SHEET_T), "steel", "", D.SKIN, make="context"))
    P.append(Part("skin", "End wall, outer flat", K.box(t.C_LEN + e - s, -30, 0, s, t.C_WID + 60, t.C_HGT), "steel", "", "#E4E4E4", make="context"))
    return pale(TD.totes(), 0.5) + pale(TD.caps(), 0.8) + [p for p in WKIT.ports() if p.name.startswith("X-port box")] + P, J


@functools.cache
def plumbing():
    """(tote lines with their valves and hoses, the ports in the end wall, the corridor panel's boards, its pumps)"""
    everything = WP.lines(less=WP.BESIDE)
    lines = [p for p in everything if RUN.match(p.name) and not NOT_RUN.search(p.name)]
    for p in lines:
        if p.reg == "water-hose":
            p.color = FLEX
    ports = [p for p in everything if re.match(r"X[134] ", p.name) and re.search(r"bulkhead|camlock|dust cap", p.name)]
    boards = [p for p in W.corridor()[0] if p.name.startswith(("Rear panel", "Pump-mount"))]
    pumps = [p for p in everything if re.match(r"Pump P-0[1235]|ACC-01", p.name)]
    return lines, ports, boards, pumps


def draw_lines(v, lines, ports, lw=0.5):
    v.see([*[p.key for p in lines], *[p.key for p in ports]], fasteners=False, lw=lw, zorder=4)
    v.see([p.key for p in lines if p.reg == "water-hose"], fasteners=False, lw=lw, zorder=4.5)


def tote_labels(v, fs=7, dy=0, dy_low=0, up=0.6):
    zb, zt = t.IBC_Z0_BOT + t.IBC_H_1000 * up, t.IBC_Z0_TOP + t.IBC_H_1000 * up
    for y, z, s in ((NEAR_Y, zb, "IBC-3\nBROWN\n(recycled)"), (NEAR_Y, zt, "IBC-1\nBLUE\n(clean supply)"), (FAR_Y, zb, "IBC-4\nWASTE"), (FAR_Y, zt, "IBC-2\nBLUE\n(clean supply)")):
        v.text(y + t.IBC_D / 2 + (1 if y > YN else -1) * (dy if z > t.IBC_Z0_TOP else dy_low), z, s, fs=fs, color=GREY, bold=True)


def shell_labels(v, fs=6.6):
    v.text(t.C_WID / 2, -62, "CONTAINER FLOOR", fs=fs, color=C_DIM)
    v.text(-52, 1150, "NEAR WALL", fs=fs, color=C_DIM, rotation=90)
    v.text(t.C_WID + 52, 1150, "FAR WALL", fs=fs, color=C_DIM, rotation=90)


def sheet1():
    P, J = parts()
    s = Sheet(1, "CROSS-SECTION — 2x2 DIRECT-STACK, RESTRAINT DEEP 4-LEG BOX", "1:8.5 — SECTION LOOKING +X (PINHOLE WALL AT RIGHT) · DETAIL 1:2", P, J)
    k = 1 / 8.5
    v = s.view(110, 92, 300, 294, k, 2456, -75, f"CONTAINER CUT AT THE WALL-BOLT LINE (X{fmt_num(D.WX)}), LOOKING +X TOWARD THE SEALED END", look="right")
    v.see(["IBC "], fasteners=False, faint=True, zorder=1)
    v.see(skip=("IBC ", "wall-", "floor", "roof", "skin", "X-port", "dr-", "w4e", "wh-back", "wh-sleeve", "wh-plate"), lw=0.6)
    v.cut(D.WX, only=(*SHELL, "wh-back", "wh-plate", "wh-sleeve"), skip=("wall-e",), lw=0.6)
    tote_labels(v, dy=275)
    shell_labels(v)
    v.text(t.C_WID / 2, t.C_HGT + 28, f"CONTAINER CEILING (Z={t.C_HGT}mm)", fs=6.6, color=C_DIM)
    v.text(1181, 700, f"PLUMBING\nCORRIDOR\n{N.CORRIDOR_W}mm", fs=7, color=C_CL, bold=True, bg=True)
    v.dh(t.C_WID, 0, 84, f"{fmt_mm(t.C_WID)}  INTERIOR WIDTH", ref=-28, above=False)
    z = t.IBC_Z0_TOP + 130
    y = v.y + (z + 75) * k
    for a, b, q in ((NEAR_Y, 0, f"{NEAR_Y}mm"), (YN, NEAR_Y, f"{t.IBC_D}mm IBC DEPTH"), (YF, YN, f"{N.CORRIDOR_W}mm")):
        v.dh(a, b, y, q, lbl_bg=True, fs=5.4 if a == NEAR_Y else 6.4)
    v.dv(104, t.IBC_Z0_BOT, t.IBC_Z0_BOT + t.IBC_H_1000, f"{t.IBC_H_1000}mm IBC HEIGHT", ref=t.C_WID + 25)
    v.dv(92, 0, t.IBC_H_STK_1000, f"{fmt_mm(t.IBC_H_STK_1000)} 2x STACK + 2 MATS", ref=t.C_WID + 25)
    v.dv(92, t.IBC_H_STK_1000, t.C_HGT, f"{fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} CLEARANCE", ref=t.C_WID + 25)
    s.text(260, 402, f"CEILING CLEARANCE: {fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} (transport safe ✔)", fs=7.4, color="#206020", bold=True, ha="center")
    x = 424
    v.lead(1181, TOP - 20, x, 378, f"TOP + BOTTOM RINGS\n{N.RHS_IN} SHS — tie the near +\nfar uprights (back pair too)", va="top")
    v.lead(500, Z4 + 25, x, 348, f"FRONT RETAINING BARS (x{N.N_BAR}, 2/tier)\nZ{Z1}/{Z2} + Z{Z3}/{Z4} — slide-stop +\nweld-on lash rings (top tier); wall ends\ndrop into the wall-hanger L-cleats", va="top")
    v.lead(t.IBC_LASH_RING_YDS[0], D.LASH_Z + 40, x, 312, "LASH RING, pulled up\nby its ratchet strap", color=STRAP, va="top")
    v.lead(YN + 10, 1290, x, 290, f"DEEP-BOX FRONT UPRIGHTS\n{N.RHS_IN} SHS (x2, full height)\non flange feet (back pair {fmt_mm(A.DEPTH)}\nbehind)", va="top")
    # the stack junction on its pads
    q = 1 / 2
    j = s.view(436, 118, 105, 112, q, 1112, t.IBC_Z0_TOP - 105, "STACK JUNCTION AT THE CORRIDOR (1:2)\nsection through the front pads", look="right")
    j.see(["up-nb"], fasteners=False, faint=True)
    j.cut(COL + 60, only=("IBC ",), beyond=60)
    j.lead(1010, t.IBC_Z0_TOP - 3, 470, 114, f"{fmt_in(t.IBC_MAT_T)} SBR friction pads,\n{fmt_in(t.IBC_MAT_STRIP_W)} wide, under each runner", va="top")
    j.text(960, t.IBC_Z0_TOP + 75, "TOP TOTE\npallet", fs=6.4, bg=True)
    j.text(960, t.IBC_Z0_TOP - 45, "BOTTOM TOTE\ncage top rail", fs=6.4, bg=True)
    j.text(1075, t.IBC_Z0_TOP + 60, "back\nupright", fs=6.4, color=C_DIM)
    s.notes(N.STACK_SECTION)
    return s


def sheet2():
    P, J = parts()
    s = Sheet(2, "SECURING ARRANGEMENT — LASH POINTS + STRAP ROUTING", "ELEVATIONS 1:11 · DETAIL A 1:2", P, J)
    k, y0, h = 1 / 11, 186, 226
    v = s.view(24, y0, 228, h, k, 2432, -40, "FRONT ELEVATION (looking +X at the stack fronts)", look="right")
    v.see(["IBC "], fasteners=False, faint=True, zorder=1)
    v.see(["bar-", "lash-", "strap", "dr-"], fasteners=False, lw=0.6)
    v.cut(D.WX, only=("wall-n", "wall-f", "floor", "roof"), fasteners=False, lw=0.6)
    for y, q in ((FAR_Y, "FAR COLUMN\n(Blue top / Waste bottom)"), (NEAR_Y, "NEAR COLUMN\n(Blue top / Brown bottom)")):
        v.text(y + 500, 700, q, fs=6.8, color=GREY, bold=True)
        v.text(y + 500, t.IBC_Z0_TOP + 75, "— direct-stack junction (on the pads) —", fs=5.8, color=C_DIM, bg=True)
    x = 264
    yds = t.IBC_LASH_RING_YDS
    v.lead(yds[0], 2200, x, 404, f'2× 2" ratchet strap / stack: top-tier\nfront ring → up the face → over the top\n→ down the side to an end-wall D-ring\n({t.STRAP_ASSY_WLL_KG:,} kg WLL each)', color=STRAP, va="top")
    v.lead(yds[0], D.LASH_Z + 40, x, 350, f"{len(yds)} lash rings (top tier — the\nstrap front ends)", color=STRAP, va="top")
    v.lead(t.IBC_ENDWALL_DRING_YDS[0], t.IBC_ENDWALL_DRING_Z - 40, x, 376, f"4 END-WALL D-RINGS (3028T31),\nbeside each back corner: side\ngaps Z{t.IBC_ENDWALL_DRING_Z}, corridor pair Z{t.IBC_ENDWALL_DRING_Z_CORR}\n(under the X-port box) — Side\nelevation + Detail A", color=STRAP, va="top")
    v.lead(60, Z2 + 25, x, 262, f"8 front retaining bars\n(2/tote face, Z{Z1}/{Z2} + Z{Z3}/{Z4})\nconstruction → Frame Sheet 4", color=GREY)
    v.lead(2, 330, x, 226, f"SIDE WALL ({fmt_mm(N.SIDE_GAP)} gap —\nlateral trap)", color=C_DIM)
    x0 = 4560
    e = s.view(344, y0, 128, h, k, x0, -40, "SIDE ELEVATION (from the near side wall)", look="far")
    e.see([*NEAR_TOTES], fasteners=False, faint=True, zorder=1)
    outer = [f"strap-{i}" for i, (f, r) in enumerate(t.IBC_STRAP_PAIRS, 1) if r == t.IBC_ENDWALL_DRING_YDS[0]]
    inner = [f"strap-{i}" for i, (f, r) in enumerate(t.IBC_STRAP_PAIRS, 1) if r == t.IBC_ENDWALL_DRING_YDS[1]]
    e.see(["bar-n", "lash-clip-1", "lash-ring-1", *outer, "dr-clip-1", "dr-ring-1", "dr-plate-1", "dr-back-1"], fasteners=False, lw=0.6)
    e.cut(5, only=("wall-e", "floor", "roof", "skin"), fasteners=False, lw=0.8)
    e.hidden("up-n", "rail-top-x-n", "rail-bot-x-n", "X-port box", color=C_DIM)
    e.hidden("dr-clip-2", "dr-ring-2", "dr-plate-2", "dr-back-2", color=C_DIM)
    e.hidden(*inner, color=STRAP, lw=1.1)
    fz = t.FAN_A_H
    e.line([t.C_LEN - t.DUCT_DEPTH, t.C_LEN, t.C_LEN, t.C_LEN - t.DUCT_DEPTH, t.C_LEN - t.DUCT_DEPTH], [fz + q * t.DUCT_HEIGHT / 2 for q in (-1, -1, 1, 1, -1)], color=C_DIM, lw=0.6, ls=(0, (4, 2.5)))
    paths = [t.ibc_strap_path(*q) for q in t.IBC_STRAP_PAIRS]
    out, cor = (next(p for p, q in zip(paths, t.IBC_STRAP_PAIRS) if q[1] == t.IBC_ENDWALL_DRING_YDS[i]) for i in (0, 1))
    x = 488
    rz, rc = t.IBC_ENDWALL_DRING_Z, t.IBC_ENDWALL_DRING_Z_CORR
    lx = t.C_LEN + 60
    e.dv(481, 0, rz, f"{rz}mm", ref=lx, right=True)
    e.dv(474, 0, rc, f"{rc}mm", ref=lx, right=True)
    e.lead(COL + 700, t.C_HGT - 1, x, 420, f"{fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} headroom over the\nstrap's top run", color=C_DIM, va="top")
    m = [(a + b) / 2 for a, b in zip(out[-3], out[-2])]
    e.lead(m[0], m[2], x, 396, f"OUTER STRAP — down the tote\nside in the {fmt_mm(N.SIDE_GAP)} wall gap\n(pulls {t.ibc_strap_pull_deg(out):.0f}° above the ring's axis)", color=STRAP, va="top")
    e.lead(t.C_LEN + 30, 60, x, 200, "SEALED END WALL", color=C_DIM)
    e.lead(t.C_LEN - 70, rz - 30, x, 374, f"END-WALL D-RING 3028T31\n(clip vertical) on its through-\nbolted inside plate (Detail A):\nside gaps Z{rz}; corridor pair\nZ{rc} (hidden), under the\nX-port box (Z{t.XPORT_BOX_Z0 - t.XPORT_BOX_T:.0f}) and its outside\nflange", va="top")
    e.lead(A.XPORT_BACK_X + 40, 1500, x, 326, "X-port recess box\n(corridor, hidden)", color=C_DIM, va="top")
    m = [(a + b) / 2 for a, b in zip(cor[-3], cor[-2])]
    e.lead(m[0], m[2], x, 308, f"CORRIDOR-SIDE STRAP (hidden)\n— wraps the deep-box frame's\ntop-back corner, then down the\ntote face below Fan A to the\nlow ring ({t.ibc_strap_pull_deg(cor):.0f}°)", color=STRAP, va="top")
    e.lead(BX + SQ, 900, x, 268, "deep-box frame\n(corridor, hidden)", color=C_DIM, va="top")
    e.lead(t.C_LEN - 60, fz + t.DUCT_HEIGHT / 2, x, 403, "Fan A duct (hidden)", color=C_DIM)
    e.lead(D.LEG_X, D.LASH_Z + 10, 340, 292, "top-tier front\nlash ring", color=STRAP, ha="right")
    # detail A
    yd, dz = t.IBC_ENDWALL_DRING_YDS[0], t.IBC_ENDWALL_BOLT_DZ
    z = t.ibc_endwall_ring_z(yd) + dz
    q, xa = 1 / 2, 5570
    a = s.view(66, 76, 205, 92, q, xa, -36, "DETAIL A — END-WALL D-RING MOUNT, TYPICAL ×4 (side gap shown; plan at the upper bolt, 1:2)", look="top")
    a.see([outer[0]], fasteners=False)
    a.see(["dr-clip-1", "dr-ring-1", "w4e-1"], past=z, fasteners=False)
    a.cut(z, only=("wall-e", "wall-n", "dr-plate-1", "dr-back-1", "dr-sleeve-1", "skin"))
    a.cut(z, only=("IBC Blue #1 cage", "IBC Blue #1 bottle"), fasteners=False)
    a.line([xa, t.C_LEN], [NEAR_Y] * 2, color=GREY, lw=0.8)
    w = sum(t.FASTENERS[D.WASHER]["t"]) / 2 * (1 + t.WALL_BOLT_HEAD_SHIMS)
    a.text(xa + 60, -14, "SIDE WALL", fs=6.4, color=C_DIM)
    a.text(xa + 160, 118, "TOTE (cage)", bg=True, fs=6.4, color=C_DIM)
    a.dv(48, 0, NEAR_Y, fmt_mm(N.SIDE_GAP), ref=xa)
    a.dv(60, 0, yd, fmt_mm(yd), ref=xa)
    a.dh(t.C_LEN, t.C_LEN + t.END_WALL_T, 70, fmt_mm(t.END_WALL_T), ref=-20, above=False)
    xb = t.C_LEN + t.END_WALL_T + t.IBC_ENDWALL_BACKING_T
    xm = t.ibc_endwall_ring_x(yd)
    a.lead(xm + 10, yd + 18, 296, 166, f"INSIDE PLATE {fmt_in(t.IBC_ENDWALL_PLATE_W)} × {fmt_in(t.IBC_ENDWALL_PLATE_T)} × {fmt_mm(t.IBC_ENDWALL_PLATE_H)} A36;\n3028T31 clip ({fmt_in(t.LT_STAY_RING_BASE_L)} side VERTICAL) welded W4", va="top")
    a.lead(t.C_LEN + 18, yd + t.WALL_SLEEVE_OD / 2 - 1, 296, 148, f"CRUSH SLEEVE {fmt_in(t.WALL_SLEEVE_OD)} OD DOM × ≈{fmt_mm(t.IBC_ENDWALL_SLEEVE_L)},\ncut to the measured end-wall hollow", va="top")
    a.lead(xb - 1, 55, 296, 130, f"BACKING PLATE {fmt_in(t.IBC_ENDWALL_BACKING_T)} × {fmt_in(t.IBC_ENDWALL_BACKING_W)} BAR × {fmt_mm(t.IBC_ENDWALL_PLATE_H)} (exterior, WH stock);\nsealant on the skin + round each head", va="top")
    a.lead(xb + w + 4, yd, 296, 110, f"2× M12×{t.IBC_ENDWALL_BOLT_L} Gr 8.8, {fmt_mm(2 * dz)} apart above + below the clip:\nhead outside on a flat washer + {t.WALL_BOLT_HEAD_SHIMS} shims; flat washer +\nsplit lock + nut inside", va="top")
    a.lead(xm - 60, yd - 3, 170, 66, "ring pulled out −X, swings in plan", ha="center", va="top")
    a.lead(xa + 40, NEAR_Y - 3, 44, 158, "strap on the tote\nside → hook on\nthe ring", color=STRAP, ha="right")
    s.notes(N.STRAPS)
    return s


def swatches(s, x, y, rows):
    """Legend: each row's symbol is the part itself."""
    for i, (key, look, scale, words, color) in enumerate(rows):
        yy = y - sum(3 + 3 * max(2, 1 + q[3].count("\n")) for q in rows[:i])
        if look:
            v = s.view(x, yy - 4, 14, 8, scale, 0, 0, look=look)
            cx, cz = v.at(key)
            v.ax.remove()
            v = s.view(x, yy - 4, 14, 8, scale, cx - v.sx * 7 / scale, cz - v.sz * 4 / scale, look=look)
            v.see([key], fasteners=False, lw=0.6)
        else:
            s.view(x, yy - 1.4, 14, 2.8, 1, 0, 0).rect(0, 0, 14, 2.8, fc=color, lw=0.8)
        s.text(x + 17, yy, words, fs=6.6, va="center", color=C_DIM if color in (None, FLEX) else color)


def pipe_legend(s, x, y, blue, brown, waste, valves=""):
    swatches(s, x, y, [(None, None, 0, blue, BLUE), (None, None, 0, brown, RECYCLE), (None, None, 0, waste, WASTE),
                       (None, None, 0, "HOSE — 5/8in clear PVC, steel wire inside, clamped on barbs:\nboth lines of every cap, and every pump", FLEX),
                       ("BV-14", "near", 0.07, f"BALL VALVE — SMC PVC250 1/2in, quarter-turn{valves}", None),
                       ("X1 one-way valve", "near", 0.12, "CHECK VALVE — CV-1 X1 fill, CV-2 / CV-3 waste merge", None),
                       ("IBC Blue #1 top cap", "top", 0.045, "TOP CAP — Cary 26WA34 (2× 2in NPT, each a 2in × 1/2in bushing)", None)])


def valve_tags(v, places, corner=None):
    for tag, (px, py, ha) in places.items():
        key = "X1 one-way valve" if tag == "CV-1" else next(p.key for p in v.s.parts if p.key.startswith(tag) and p.key.endswith(("body block", "merge)")))
        at = v.at(key)
        if corner and key.endswith("body block"):               # a hose hangs over the middle of the valve
            lo, hi = K.bounds(next(p.solid for p in v.s.parts if p.key == key))
            at = (lo[0] + 4, hi[1] - 4) if at[1] > corner else (lo[0] + 4, lo[1] + 4)
        v.lead(*at, px, py, tag, ha=ha, fs=6.6)


def sheet3():
    P, J = parts()
    _, ports, _, _ = plumbing()
    s = Sheet(3, "EXTERNAL BULKHEAD PORTS — END WALL ELEVATION", "1:8.5 — VIEW FROM OUTSIDE · PORT BOX 1:4", P + ports, J)
    k = 1 / 8.5
    v = s.view(60, 92, 300, 294, k, -94, -75, None, look="left")
    v.rect(0, 0, t.C_WID, t.C_HGT, fc="#ECECEC", lw=1.6, zorder=1)
    for y in range(t.CONTAINER_CORR_PITCH // 2, t.C_WID, t.CONTAINER_CORR_PITCH):
        for q in (-t.CONTAINER_CORR_CREST / 2, t.CONTAINER_CORR_CREST / 2):
            v.line([y + q] * 2, [0, t.C_HGT], color="#C4C4C8", lw=0.5, zorder=1.5)
    ghost = dict(ls=(0, (6, 3)), zorder=2)
    for name, c in (("IBC Blue #1", BLUE), ("IBC Blue #2", BLUE), ("IBC Brown (developer)", RECYCLE), ("IBC Waste", "#777777")):
        v.hidden(f"{name} cage", f"{name} pallet deck", color=c, lw=0.7, **ghost)
    v.hidden("up-nb", "up-fb", "rail-top-y-b", "rail-bot-y-b", color="#8A8A90", lw=0.7, **ghost)
    v.see(["dr-back"], lw=0.7, zorder=5)
    v.see(["X-port", *[p.key for p in ports]], fasteners=False, lw=0.6, zorder=6)
    f = t.FAN_A_EXT_FRAME / 2
    v.rect(t.FAN_A_YD - f, t.FAN_A_H - f, 2 * f, 2 * f, fc="none", ec=C_DIM, lw=0.8, ls=(0, (2, 2)), zorder=5)
    v.text(t.FAN_A_YD - f - 130, t.FAN_A_H + 60, "Fan A louver\n(ventilation)", fs=6, color=C_DIM)
    for y, z0, q, c in ((NEAR_Y, t.IBC_Z0_BOT, "IBC-3\nBROWN", RECYCLE), (NEAR_Y, t.IBC_Z0_TOP, "IBC-1\nBLUE", BLUE), (FAR_Y, t.IBC_Z0_BOT, "IBC-4\nWASTE", "#666666"), (FAR_Y, t.IBC_Z0_TOP, "IBC-2\nBLUE", BLUE)):
        v.text(y + t.IBC_D / 2, z0 + 560, q, fs=7, color=c, bold=True)
    s.title(210, 398, "SEALED END WALL — EXTERIOR VIEW")
    s.text(210, 392.5, "dashed = GHOST OUTLINE — IBCs & STACKING FRAME (BEHIND WALL)", fs=6.4, color=GREY, ha="center")
    s.text(72, 392, "NEAR WALL (PINHOLE)", fs=6.6, color=C_DIM, bold=True)
    s.text(348, 392, "FAR WALL", fs=6.6, color=C_DIM, bold=True, ha="right")
    mid = t.C_WID / 2
    v.cl(mid, -40, mid, t.C_HGT + 10)
    v.text(mid + 8, 250, "CL", fs=6.4, color=C_CL, bold=True, ha="left")
    v.text(mid, -75, f"CL = CENTERLINE, Yd={fmt_mm(mid)}", fs=6.4, color=C_CL)
    v.text(mid, -30, "GROUND / CONTAINER FLOOR", fs=6.4, color=C_DIM)
    v.dh(0, t.C_WID, 84, f"{t.C_WID}mm  CONTAINER WIDTH", ref=0, above=False)
    v.dv(56, 0, t.C_HGT, f"{t.C_HGT}mm\nCONTAINER HEIGHT", ref=0)
    v.lead(t.IBC_ENDWALL_DRING_YDS[1], t.IBC_ENDWALL_DRING_Z_CORR - 60, 98, 186, f"4 D-RING BACKING PLATES {fmt_in(t.IBC_ENDWALL_BACKING_T)} ×\n{fmt_in(t.IBC_ENDWALL_BACKING_W)} BAR × {fmt_mm(t.IBC_ENDWALL_PLATE_H)},\n2× M12×{t.IBC_ENDWALL_BOLT_L} heads each\n(Sheet 2 Detail A)")
    # the port box
    y0, y1, z0, z1, g = A.XPORT_BOX_Y0, A.XPORT_BOX_Y1, t.XPORT_BOX_Z0, t.XPORT_BOX_Z1, t.XPORT_BOX_T + t.XPORT_BOX_FLANGE
    py, q = A.COL_R, 1 / 4
    d = s.view(412, 150, 80, 170, q, y0 - 70, z0 - 75, "X-PORT RECESS BOX (1:4)", look="left")
    d.see(["X-port", *[p.key for p in ports], "dr-back"], lw=0.8)
    d.cl(mid, z0 - 65, mid, z1 + 65)
    for tag, z, c, words in (("X1", t.EXT_FILL_1_H, BLUE, "FILL — BLUE\nIBC-1 + IBC-2\n(CLEAN SUPPLY,\nTOP TIER)"), ("X4", t.EXT_DRAIN_4_H, WASTE, "DRAIN — WASTE\nIBC-4 (WASTE,\nBOTTOM FAR)"), ("X3", t.EXT_DRAIN_3_H, RECYCLE, "DRAIN — BROWN\nIBC-3 (RECYCLED,\nBOTTOM NEAR)")):
        half = t.XPORT_CAP_LEVER_SPAN / 2
        d.line([py, py], [z - half, z + half], color=c, lw=1.0, ls=(0, (4, 3)), zorder=9)
        d.text(py, z, tag, fs=8, bold=True, bg=True, color=c)
        d.lead(py + t.XPORT_CAP_D / 2 - 6, z + 14, 508, d.y + (z - z0 + 75) * q + 9, f"{words}\n2in CAMLOCK\nZ={z}mm", color=c, va="top")
    for z in (t.EXT_DRAIN_3_H, t.EXT_DRAIN_4_H, t.EXT_FILL_1_H):
        v.dv(368 + (z - 1500) / 16, 0, z, f"{z}mm", ref=py + 60, right=True)
    d.dv(404, z0, z1, fmt_mm(z1 - z0), ref=y0)
    d.dh(y0, y1, 142, fmt_mm(y1 - y0), ref=z0, above=False)
    d.dh(mid, py, 330, f"{fmt_mm(abs(mid - py))} OFF CL", ref=(z1 + 60, t.EXT_FILL_1_H))
    s.text(412, 128, f"X-PORT RECESS BOX — 11 ga ({t.XPORT_BOX_T / 25.4:.4f}in) MILD STEEL, WELDED IN\n{fmt_num(y1 - y0)} x {fmt_mm(z1 - z0)} OPENING, its bottom edge at Z{fmt_num(z0)}\n{fmt_mm(t.XPORT_BOX_FLANGE)} WELD FLANGE · NO COVER\ndashed line = cam levers, vertical, swung open", fs=6.8)
    s.notes(N.PORTS)
    return s


def sheet4():
    P, J = parts()
    lines, ports, boards, pumps = plumbing()
    s = Sheet(4, "INTERNAL PLUMBING PLAN — IBC LAYOUT, TOP-CAP CONNECTIONS & VALVES", "1:8 — VIEW LOOKING DOWN · CORRIDOR AND CORNER 1:5", P + lines + ports + boards + pumps, J)
    k, x0 = 1 / 8, 4185
    top = ("IBC Blue",)
    v = s.view(40, 92, 222, 308, k, x0, -50, "PLAN — LOOKING DOWN (top tier; the lines of both tiers drawn over it)", look="top")
    v.see(top, fasteners=False, faint=True, zorder=1)
    v.cut(D.LASH_Z, only=("wall-", "skin"), fasteners=False, lw=0.6)
    v.see(["up-", "rail-", "bar-n-3", "bar-f-3", "lash-"], fasteners=False, lw=0.5)
    v.see([b.key for b in boards], fasteners=False, lw=0.5, zorder=2.5)
    v.hidden("IBC Brown (developer) top cap", "IBC Waste top cap", color=GREY)
    draw_lines(v, lines, ports)
    w0 = t.WALKWAY_RIGHT_X
    v.rect(w0, 0, t.WALKWAY_W, t.C_WID, fc="#E8F0E8", ec="#A0A0A8", lw=0.7, ls="--", zorder=0.5)
    v.text(w0 + 110, 700, f"RIGHT WALKWAY (X={w0}–{w0 + t.WALKWAY_W}mm)", fs=6.4, color="#6A6A72", rotation=90)
    v.text(x0 + 60, t.C_WID / 2, "← CARGO\nDOOR\nEND", fs=6, color=C_DIM)
    mid = t.C_WID / 2
    v.cl(COL - 60, mid, t.C_LEN, mid)
    for y, z, tote in ((NEAR_Y, 0, "IBC-1\nBLUE\n(top, near)"), (FAR_Y, 0, "IBC-2\nBLUE\n(top, far)")):
        v.text(5680, y + 150 if y == NEAR_Y else y + t.IBC_D - 150, tote, fs=7, color=GREY, bold=True)
    v.text(4960, NEAR_Y + 230, "below it: IBC-3 BROWN\n(bottom, near)", fs=6, color=RECYCLE)
    v.text(4960, FAR_Y + t.IBC_D - 230, "below it: IBC-4 WASTE\n(bottom, far)", fs=6, color=GREY)
    v.text(5690, mid - 60, f"PLUMBING CORRIDOR\n{N.CORRIDOR_W}mm", fs=6.6, color=C_CL, bold=True)
    v.text(x0 + 130, 14, "NEAR WALL (PINHOLE, Yd=0)", fs=6.4, color=C_DIM)
    v.text(x0 + 130, t.C_WID + 22, f"FAR WALL (Yd={t.C_WID})", fs=6.4, color=C_DIM)
    v.text(t.C_LEN + 18, 1600, f"SEALED END WALL (X={t.C_LEN}mm)", fs=5.8, color=C_DIM, rotation=90)
    v.lead(*v.at("lash-ring-1", 0), 66, v.y + (t.IBC_LASH_RING_YDS[0] - 90 - v.z0) * k, f"LASH RING\n(TYP. {len(t.IBC_LASH_RING_YDS)}x)", fs=6, color=STRAP)
    for a, b in ((0, NEAR_Y), (NEAR_Y, YN), (YN, YF), (YF, YF + t.IBC_D)):
        v.dv(33, a, b, fmt_mm(b - a), ref=COL)
    v.dv(24, 0, t.C_WID, f"{t.C_WID}mm (WALL TO WALL)", ref=x0)
    v.dh(COL, COL + t.IBC_W, 86, f"{t.IBC_W}mm IBC WIDTH", ref=NEAR_Y, above=False)
    x = 276
    for (tote, y, up, inflow, draw), py in zip((CAPS[1], CAPS[3], CAPS[2], CAPS[0]), (384, 352, 150, 106)):
        cx, cy = v.at(f"{TOTE[tote]} top cap")
        v.lead(cx + 40, cy + (10 if up else -10), x, py, f"{tote} TOP CAP (Cary 26WA34)\n{inflow}\n{draw}", va="center")
    v.lead(A.XPORT_BACK_X + 60, A.COL_R + 20, x, 296, f"END-WALL PORTS (camlock bulkheads)\nX1 FILL  Z{t.EXT_FILL_1_H}mm\nX3 BROWN DRAIN  Z{t.EXT_DRAIN_3_H}mm\nX4 WASTE DRAIN  Z{t.EXT_DRAIN_4_H}mm", color="#506070", va="center")
    # the corridor, enlarged
    c = s.view(290, 196, 250, 62, 1 / 5, 4650, 1026, None, look="top")
    s.title(415, 279, "PLUMBING CORRIDOR (1:5) — the valve station and the runs to the ports")
    c.see(["up-", "rail-"], fasteners=False, faint=True, zorder=1)
    c.see([b.key for b in boards], fasteners=False, faint=True, lw=0.5, zorder=1.5)
    c.see([p.key for p in pumps], fasteners=False, faint=True, lw=0.5, zorder=2)
    c.see(["X-port"], fasteners=False, lw=0.6, zorder=3)
    draw_lines(c, lines, ports, 0.6)
    c.cut(D.LASH_Z, only=("wall-e", "skin"), fasteners=False)
    valve_tags(c, {"BV-12": (300, 268, "center"), "BV-16": (318, 268, "center"), "BV-17": (336, 268, "center"), "BV-13": (356, 268, "center"), "CV-1": (498, 268, "center"),
                   "BV-14": (312, 188, "center"), "BV-15": (340, 188, "center"), "CV-2": (456, 188, "center")}, corner=t.C_WID / 2)
    c.lead(A.SHIRT_X + 9, 1110, 366, 188, "CORRIDOR PLUMBING PANEL\n"
           f"Rear panel + pump shirt ({A.EQT}mm exterior ply)\nP-01/P-02/P-03/P-05 pumps (Shurflo 2088)\nACC-01 accumulator (125 PSI)\n(filters, P-04, SV-02, DV-02 → Pinhole Wall panel)", color="#7A6A38", va="top")
    c.lead(FX + 15, YN + 6, 290, 172, f"DEEP 4-LEG BOX FRAME\n{N.RHS_IN} SHS — 4 uprights +\ntop/bottom rings (front X{FX}\n+ back X{BX}, {A.DEPTH}mm deep)", va="top")
    pipe_legend(s, 372, 392, "BLUE — X1 fill into IBC-1/IBC-2 caps; their dip-tube draws →\nBV-12/BV-13 → P-01", "BROWN — DV-01 recycle into IBC-3's cap; IBC-3 draw → BV-14 →\nP-02 / P-05 → X3",
                "WASTE — merge (CV-2 / CV-3) into IBC-4's cap; IBC-4 draw →\nBV-15 → P-03 → X4", " (BV-12…BV-17)")
    y0, xe = NEAR_Y, COL + t.IBC_W
    d = s.view(398, 74, 74, 62, 1 / 5, 5560, -30, None, look="top")
    s.title(435, 146, "CUT CAGE CORNER, BOTH UPPER TOTES (1:5; far tote = mirror)")
    s.text(435, 141, "CONFIRM AFTER MEASURING the castings and the cages", fs=6.4, ha="center", color="#A03020")
    d.see(("IBC Blue #1",), fasteners=False, faint=True, zorder=1)
    d.see(["IBC Blue #1 cage corner tube"], fasteners=False, zorder=2)
    d.see(["IBC Blue #1 cage top rail"], fasteners=False, zorder=3)
    d.rect(t.IBC_CUT_CAST_X, 0, t.C_LEN - t.IBC_CUT_CAST_X, t.HP_CAST_YD, fc="#C9A66B", ec=C_OUT, lw=0.8, ls="--", alpha=0.75, zorder=5)
    d.cut(D.LASH_Z, only=("wall-", "skin"), fasteners=False, lw=0.6)
    d.dh(xe - t.IBC_CUT_RAIL, xe, 71, f"{t.IBC_CUT_RAIL:.0f}mm", ref=y0 + t.IBC_CAGE_INSET, above=False)
    d.lead(t.IBC_CUT_CAST_X + 20, t.HP_CAST_YD - 20, 345, 88, f"container's corner casting\n(nominal): underside Z{t.HP_CAST_Z0:g},\nbelow the cage top Z{t.IBC_H_STK_1000:.0f}", va="top")
    x, y = (sum(q) / 4 for q in zip(*t.ibc_cut_tube(False, COL, y0)))
    d.lead(x + 40, y + 40, 484, 108, f"{fmt_in(t.IBC_CUT_TUBE)} square tube, {t.IBC_CUT_TUBE_L:.0f}mm, under\nthe rail ends, {fmt_mm(t.IBC_CUT_GAP)} behind the\ncasting; clamped to each rail", va="top")
    d.lead(xe - t.IBC_CAGE_INSET, y0 + t.IBC_CUT_RAIL, 484, 134, f"both top rails end {t.IBC_CUT_RAIL:.0f}mm short of\nthe pallet's corner; corner post cut\n{t.IBC_CUT_POST_Z:.0f}mm above the pallet's underside", va="top")
    s.notes(N.PIPES_PLAN)
    return s


def sheet5():
    P, J = parts()
    lines, ports, boards, pumps = plumbing()
    s = Sheet(5, "INTERNAL PLUMBING ELEVATION — TOP-CAP CONNECTIONS", "1:9.5 — VIEW FROM INSIDE · CORRIDOR 1:4.9", P + lines + ports + boards + pumps, J)
    k = 1 / 9.5
    v = s.view(40, 118, 260, 262, k, 2416, -55, "SEALED END WALL — INTERNAL PLUMBING ELEVATION\n(FROM INSIDE, LOOKING +X · NEAR/PINHOLE WALL AT RIGHT, FAR WALL AT LEFT)", look="right")
    v.see(["IBC "], fasteners=False, faint=True, zorder=1)
    v.see(["up-", "rail-", "sub", "foot"], fasteners=False, faint=True, zorder=1.5)
    v.see(["X-port", *[p.key for p in ports]], fasteners=False, lw=0.5, zorder=2.5)
    v.hidden(*[p.key for p in pumps if p.name.endswith(("body", "Accumulator"))], color="#8A6A3A", lw=0.6, zorder=5)
    draw_lines(v, lines, [])
    v.cut(D.WX, only=("wall-n", "wall-f", "floor", "roof"), fasteners=False, lw=0.6)
    tote_labels(v, dy=250, dy_low=250, up=0.4)
    v.text(t.C_WID / 2, -45, "CONTAINER FLOOR", fs=6, color=C_DIM)
    v.dh(t.C_WID, 0, 110, f"{t.C_WID}mm  INTERIOR WIDTH", ref=0, above=False)
    s.text(33, 240, f"FAR WALL (Yd={t.C_WID})", fs=6.4, color=C_DIM, rotation=90, va="center", ha="center")
    s.text(307, 240, "NEAR WALL (Yd=0)", fs=6.4, color=C_DIM, rotation=90, va="center", ha="center")
    for (tote, y, up, inflow, draw) in CAPS:
        a, b = v.at(f"{TOTE[tote]} top cap")
        near = y == NEAR_Y
        v.lead(a, b - 20, v.x + (2416 - (150 if near else t.C_WID - 150)) * k, v.y + (b - 310) * k, f"{tote} TOP CAP\n{inflow}\n{draw}", ha="right" if near else "left", fs=6.2, va="top")
    for key, tag, px, ha in (("3W-DV-01 branch", "DV-01", 130, "right"), ("CV-3 (DV-02 waste, one-way into the IBC-4 merge)", "CV-3", 202, "left")):
        v.lead(*v.at(key), px, 158, tag, ha=ha, fs=6.2)
    # the corridor, enlarged: upper part
    z0, q = 925, 1 / 4.9
    c = s.view(372, 96, 68, 302, q, 1348, z0, "PLUMBING CORRIDOR\n(1:4.9, above the lower totes)", look="right")
    c.see(["up-", "rail-"], fasteners=False, faint=True, zorder=1)
    c.see(["X-port", *[p.key for p in ports]], fasteners=False, lw=0.6, zorder=2.5)
    c.hidden(*[p.key for p in pumps if p.name.endswith("body")], color="#8A6A3A", lw=0.8, zorder=5)
    for pump, yd, z in (("P-02", 1202, 1040), ("P-05", 1188, 1420), ("P-03", 1202, 1880)):
        c.text(yd, z, pump, fs=6.2, color="#8A6A3A", bold=True, bg=True)
    draw_lines(c, lines, [], 0.6)
    c.cl(1181, z0, 1181, TOP + 20)
    c.dh(YF, YN, 90, f"{N.CORRIDOR_W}mm CORRIDOR", ref=z0, above=False)
    Y = lambda z: c.y + (z - z0) * q                                           # noqa: E731
    valve_tags(c, {"BV-13": (364, Y(1620), "right"), "BV-17": (364, Y(1545), "right"), "BV-16": (364, Y(1450), "right"), "BV-12": (364, Y(1330), "right"), "BV-15": (450, Y(1640), "left"), "BV-14": (450, Y(985), "left")})
    for tag, z, word, col in (("X1", t.EXT_FILL_1_H, "X1 FILL IN\n(CV-1 in line)", BLUE), ("X4", t.EXT_DRAIN_4_H, "X4 WASTE DRAIN OUT", WASTE), ("X3", t.EXT_DRAIN_3_H, "X3 BROWN DRAIN OUT", RECYCLE)):
        c.lead(A.COL_R - 34, z + 12, 450, Y(z) + (6 if tag != "X4" else 10), f"{word}\n{tag}: {z}mm", color=col)
    pipe_legend(s, 450, 205, "BLUE — X1 → CV-1 → BV-16 / BV-17 →\nIBC-1 / IBC-2 caps; cap draws →\nBV-12 / BV-13 → draw tee → P-01", "BROWN — DV-01 recycle → IBC-3 cap;\nIBC-3 draw → BV-14 → tee → P-02\n(spray) / P-05 (drain → X3)",
                "WASTE — DV-01 fail + DV-02 waste →\nmerge (CV-2 / CV-3) → IBC-4 cap;\nIBC-4 draw → BV-15 → P-03 → X4")
    s.notes(N.PIPES_FRONT)
    return s


def sheet6():
    P, J = parts()
    lines = list(plumbing()[0])
    cx, cy, top = COL + t.IBC_W / 2, NEAR_Y + t.IBC_D / 2, t.IBC_Z0_BOT + t.IBC_CAP_TOP_Z
    draw, tube, own = cy - t.IBC_CAP_PORT_OFF, "IBC-3 dip tube (in the tote)", t.BUSH_4596K437
    bush = next(p for p in lines if p.name.startswith("IBC-3 cap draw bushing"))
    i, pipe = next((i, p) for i, p in enumerate(lines) if p.name == tube)
    lines[i] = replace(pipe, solid=K.cut(pipe.solid, K.rod((cx, draw, 0), (0, 0, 1), t.PVC40_BORE_HALF / 2, 2 * top)))
    ends = []                                                    # each port's elbow, barb and hose, turned so that the cut runs along them
    for name, y, way in (("draw", draw, -1), ("recycle", cy + t.IBC_CAP_PORT_OFF, 1)):
        end = H.on_cap(f"IBC-3 {name} hose cap", (cx, y, top + own["HEAD_T"]), (0, way, 0))
        far = H.End([], H.go(end.root, end.way, 160), H.back(end.way))
        ends += [replace(p, key=f"turned-{name}-{i}", color=FLEX if p.reg == "water-hose" else p.color) for i, p in enumerate(H.hose(f"IBC-3 {name} hose", end, far))]
    blank = Part("tapped", bush.name, bush.solid, "6061", "ibc-npt-bushing", "#FFFFFF", make="bought")
    s = Sheet(6, "TOTE CAP — BUSHINGS AND DIP TUBE", "SECTION A 1:1 · B 1:8 · C 1.5:1", P + lines + ends + [blank], J)
    # A: the cap
    a = s.view(60, 226, 250, 160, 1, cy + 125, top - 104, "A — TOP CAP CUT THROUGH BOTH PORTS (1:1; IBC-3 shown, all four alike; hoses turned into the cut)", look="right")
    inside = [p.key for p in lines if p.name.startswith(tube)]
    a.cut(cx, only=("IBC Brown",), skip=("IBC Brown (developer) breather",), fasteners=False, lw=0.6)
    a.cut(cx, only=[p.key for p in lines if p.name.startswith("IBC-3 cap")] + ["turned-"] + inside, fasteners=False)
    for y in (draw, cy + t.IBC_CAP_PORT_OFF):
        a.cl(y, top - 98, y, top + 14)
    under, z = top - t.BUSH_BODY_L, top - t.BUSH_BODY_L - t.DIP_ADAPTER_HANG
    a.rect(draw - t.PVC40_BORE_HALF / 2, under, t.PVC40_BORE_HALF, t.BUSH_TAP_L, fc="white", ec="none", zorder=4.3)
    a.lead(cy + t.IBC_CAP_PORT_OFF + 28, top - 2, 64, 310, "INFLOW PORT:\nbushing as bought", va="top")
    a.lead(cy + 72, top - 40, 20, 288, "TOP CAP, Cary 26WA34\n(drawn solid: the maker\ngives no inside sizes)", va="top")
    a.lead(cy + 100, top - 85, 20, 252, "bottle and\nits water", va="top")
    x0, z0 = draw - t.EL90_STREET_NPT["H1"], top + own["HEAD_T"] + t.EL90_STREET_UP
    a.lead(x0 + 14, z0 + 12, 238, 383, "THREADED ELBOW,\nSpears 412-005", ha="right", va="center")
    a.lead(x0 - t.BARB_K91["HEX_T"] / 2, z0 + 10, 243, 383, "HOSE BARB, McMaster\n48315K91 (bore not drawn)", va="center")
    a.lead(x0 - t.BARB_K91["HEX_T"] - 22, z0 + 13, 284, 383, "CLAMP", va="center")
    a.lead(cy - 116, z0, 318, 358, "HOSE, 5/8in (Trident 163-0586),\npushed on to the barb's root", va="top")
    a.lead(draw - 28, top - 2, 318, 338, "DRAW PORT: 2in × 1/2in bushing\n(McMaster 4596K437), tapped from\nbelow too (C)", va="top")
    a.lead(draw - 11, under - 6, 318, 312, "1/2in male adapter (Charlotte\nPVC021090600HD), thread tape,\nscrewed up into the bushing", va="top")
    a.lead(draw - 11, z - 20, 318, 284, "DIP TUBE, 1/2in Sch 40 PVC,\nglued into the adapter", va="top")
    a.dv(272, under, top, fmt_mm(t.BUSH_BODY_L), ref=cy - 76)
    # B: the tube in its tote
    k = 1 / 8
    b = s.view(396, 212, 134, 158, k, NEAR_Y + t.IBC_D + 40, -20, "B — THE TUBE IN ITS TOTE (1:8)", look="right")
    b.see(["IBC Brown"], fasteners=False, faint=True, zorder=1)
    b.cut(cx, only=("IBC Brown (developer) bottle", "IBC Brown (developer) top cap"), fasteners=False, lw=0.6)
    b.see([bush.key, *inside], fasteners=False, lw=0.5, zorder=5)
    foot, end = t.IBC_Z0_BOT + cp.DIP_FOOT_DZ, t.IBC_Z0_BOT + cp.DIP_TOP_DZ
    b.dv(536, foot, end, f"TUBE {fmt_mm(cp.DIP_TUBE_L)}, CUT", ref=draw)
    b.dv(388, t.IBC_Z0_BOT + t.IBC_PALLET_H, foot, f"{fmt_mm(cp.DIP_FOOT_DZ - t.IBC_PALLET_H)}", ref=draw, shift=10)
    # C: the one cut part
    q = 1.5
    c = s.view(70, 104, 100, 62, q, draw + 34, under - 3, "C — DRAW PORT'S BUSHING, 4 OFF: TAP THE UNDERSIDE (1.5:1)", look="right")
    c.cut(cx, only=("tapped",), fasteners=False)
    c.cl(draw, under - 3, draw, top + own["HEAD_T"] + 2)
    c.dv(54, under, under + t.BUSH_TAP_L, fmt_mm(t.BUSH_TAP_L), ref=draw + t.CAP_NPT_D / 2)
    c.dv(42, under, top + own["HEAD_T"], fmt_mm(own["L"]), ref=draw + own["AF"] / 2)
    c.lead(draw - 11, under + 7, 180, 122, "TAP 1/2-14 NPT FROM BELOW,\n" + f"{fmt_mm(t.BUSH_TAP_L)} deep, hole {fmt_dia(t.BUSH_TAP_DRILL)}", va="top")
    c.lead(draw - 11, top + own["HEAD_T"] - 6, 180, 160, "1/2-14 NPT as bought", va="top")
    c.lead(draw - t.CAP_NPT_D / 2, top - 6, 180, 152, "2in NPT as bought", va="top")
    c.lead(draw - 9.5, under + t.BUSH_TAP_L + t.BUSH_BETWEEN / 2, 180, 144, f"at least 5mm left between\nthe two threads ({fmt_mm(t.BUSH_BETWEEN)} drawn)", va="top")
    c.lead(draw - 24, under + 1, 180, 104, "LOOK HERE FIRST: tap it only if it is\nsolid round the hole", color="#A03020", va="top")
    # the order
    s.title(410, 180, "ORDER OF WORK, EACH DRAW PORT")
    s.table(296, 172, (0, 8), ("", ""), N.DIP_ORDER, w=232)
    s.notes(N.DIP)
    return s


def sheet7():
    P, J = parts()
    s = Sheet(7, "X-PORT RECESS BOX — SHOP SHEET", "1:2.5", P, J)
    s.MONO = True
    k, y, th, f, name = 1 / 2.5, 104, t.XPORT_BOX_T, t.XPORT_BOX_FLANGE, "X-port box "
    y0, y1, z0, z1 = A.XPORT_BOX_Y0 - th, A.XPORT_BOX_Y1 + th, t.XPORT_BOX_Z0 - th, t.XPORT_BOX_Z1 + th
    top, back, skin = y + (z1 - z0 + 2 * f) * k, A.XPORT_BACK_X, t.C_LEN + t.END_WALL_T
    G = f"11 ga ({t.XPORT_BOX_T / 25.4:.4f}in) A36 sheet"
    v = small(s, 76, y + f * k, k, name + "back plate", "left", "BACK PLATE — 1 OFF", "from outside · " + G)
    v.lead(A.COL_R + t.XPORT_BULK_HOLE_D / 2 * 0.94, t.EXT_DRAIN_4_H + 13, 148, 262, f"3× {fmt_dia(t.XPORT_BULK_HOLE_D)} (3in)\nTHROUGH", fs=6)
    x, mid = 212, 212 + (y1 - y0 + 2 * f) * k / 2
    v = face(s, x, y, k, name + "flange", "left", None, under=14, side=14)
    s.title(mid, top + 8, "WELD FLANGE — 4 STRIPS", fs=7.6)
    s.text(mid, top + 4, "from outside · " + G, fs=5.8, ha="center", va="bottom")
    for q in (y0, y1):
        for a, b in ((z0 - f, z0), (z1, z1 + f)):
            v.line([q, q], [a, b], lw=0.9)
    chain(v, [y0 - f, y0, y1, y1 + f], y - 6, z0 - f, above=False)
    chain(v, [z0 - f, z0, z1, z1 + f], x - 6, y0 - f, up=True)
    x = 344
    v = s.view(x, y - 2, (skin + th - back + th + 20) * k, top - y + 4, k, back - th - 10, z0 - f - 5, None, look="far")
    v.cut(A.COL_R, only=["X-port box"], fasteners=False)
    for x0, z, q in ((back, z0 + th, 1), (back, z1 - th, -1), (skin, z0, -1), (skin, z1, 1)):
        e = 4 if x0 == back else -4
        v.poly([(x0, z), (x0 + e, z), (x0, z + 4 * q)], fc=S.WELD, lw=0.5, zorder=9)
    v.dh(back - th, skin + th, y - 14, mm(skin + 2 * th - back), ref=(z0, z0 - f), above=False, fs=5.4)
    v.dh(back, skin, y - 6, mm(skin - back), ref=(z0, z0 - f), above=False, fs=5.4)
    s.title(x + 27, top + 8, "THE BOX WELDED UP", fs=7.6)
    s.text(x + 27, top + 4, "section through the holes", fs=5.8, ha="center", va="bottom")
    v.lead(back - 1, (t.EXT_FILL_1_H + t.EXT_DRAIN_4_H) / 2, x + 60, 296, "back plate", fs=6)
    v.lead(back + 60, z1 - 1.5, x + 60, 326, "top wall", fs=6)
    v.lead(skin + 1.5, z0 - 12, x + 60, 116, "flange strip", fs=6)
    x, w = 436, (skin - back) * k
    face(s, x, y + (f + th) * k, k, name + "wall (near)", "far", None, under=6, side=5)
    s.title(x + w / 2, top - (f + th) * k + 8, "SIDE WALL — 2 OFF", fs=7.6)
    s.text(x + w / 2, top - (f + th) * k + 4, G, fs=5.8, ha="center", va="bottom")
    x, y = 505, 230
    v = s.view(x, y, w, (y1 - y0) * k, k, back, y0, None, look="top")
    v.rect(back, y0, skin - back, y1 - y0, lw=1.0)
    v.dh(back, skin, y - 6, mm(skin - back), ref=y0, above=False)
    v.dv(x - 5, y0, y1, mm(y1 - y0), ref=back)
    s.title(x + w / 2 - 2, y + (y1 - y0) * k + 8, "TOP AND BOTTOM\nWALL — 2 OFF", fs=7.6)
    s.text(x + w / 2 - 2, y + (y1 - y0) * k + 4, G, fs=5.8, ha="center", va="bottom")
    s.notes(["NOTES", "1. Hole positions are to the hole's center. The holes take the Banjo TF200 bulkhead fittings: 3in is from suppliers' listings, the maker's drawing gives none. Check it on the fitting before you cut.",
             "2. The row of holes stands off the plate's middle line, as dimensioned: keep the plate the right way round, seen from outside.",
             "3. All pieces, the flange strips too, come out of one 24 × 24in sheet."],
            ["WELDING",
             "4. The side walls stand between the top and the bottom wall. Weld the walls to the back plate and to each other, watertight. The back plate stays flat round the holes: the gaskets sit there.",
             f"5. The flange strips lap the end wall's skin {fmt_mm(f)} all round. Weld them to the walls, then to the skin all round; paint to match (Sheet 3)."])
    return s
