# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_sheets_c.py — the floor-anchor standard: where the two sub-plates and their feet stand over the container's cross-members,
and the three fastenings of the anchor stack in section."""
import math

import container_def as C
import container_draw as M
import ibc_def as I
import panel_def as PD
import part as P
import tbs_constants as t
import walkway_left_def as WL
from walkway_load import foot_check
from container_draw import L, W, WHITE
from tbs_constants import C_DIM
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

BLUE, ORANGE, GREEN = "#1F6FB2", "#C8541E", "#2E8B4A"                        # the three systems standing on the plates
PLATE, BAND, ASSUMED, ON, GAP, BOLT = "#A4AEB8", "#8496A4", "#C9A227", "#1A7D32", "#C21D1D", "#33363C"


def floor_parts():
    """Floor, cross-members, both sub-plates and everything bolted to them, with the sub-plates' own screws."""
    box, _ = C.build(frames=False)
    ibc, ji = I.build(with_arms=False)
    left, jl = WL.build()
    panel, jp = PD.build()
    keep = [p for p in box if p.key.startswith(("ply", "member"))]
    keep += [p for p in ibc if p.key == "sub" or p.key.startswith(("foot-", "up-"))]
    keep += [p for p in left if p.key == "sub-left" or p.key.startswith("lc")]
    keep += [p for p in panel if p.key in ("pv-floor", "pv-post", "ctx-plate")]
    for p in keep:
        if p.key.startswith("foot-"):
            p.color = BLUE
        elif p.key.startswith("lc") and p.key.endswith("foot"):
            p.color = ORANGE
        elif p.key == "pv-floor":
            p.color = GREEN
        elif p.key in ("sub", "sub-left", "ctx-plate"):
            p.color = PLATE
    js = [j for j in ji + jl + jp if j.name.startswith(("Foot bolt", "Pivot floor bolt"))]
    screws, own = C.anchors(), [j for j in jl if j.name.startswith("Sub-plate")]
    P.build([p for p in keep if p.key in ("sub", "ply") or p.key.startswith("member")], screws)
    return keep, js + screws + own


def bands(v, x0=0, x1=L):
    for m in C.MEMBERS:
        if x0 - 30 < m < x1 + 30:
            a, b = max(m - C.MEMBER_W / 2, 0), min(m + C.MEMBER_W / 2, L)
            v.rect(a, 0, b - a, W, fc=BAND, ec="none", alpha=0.42, zorder=3)
            v.line([m, m], [0, W], color=BAND, lw=0.6, ls=(0, (2, 3)), zorder=3.4)


def door_member(v):
    """The cross-member assumed under the walkway plate."""
    x, w = t.FLOOR_PLATE_MEMBER_X, C.MEMBER_W
    v.rect(x - w / 2, 0, w, W, fc=ASSUMED, ec="none", alpha=0.5, zorder=3)


def footprints(v):
    v.rect(I.SUB_X0, I.YN, I.SUB_X1 - I.SUB_X0, I.YF - I.YN, fc="none", ec=BLUE, lw=1.6, ls=(0, (6, 3)), zorder=9)
    v.rect(0, t.LEFT_SUBPLATE_YD0, t.PROC_TRAY_X_L, t.LEFT_SUBPLATE_YD1 - t.LEFT_SUBPLATE_YD0, fc="none", ec=ORANGE, lw=1.6, ls=(0, (6, 3)), zorder=9)


FLAT = ["ply", "sub", "foot-", "lc1-foot", "lc2-foot", "lc3-foot", "lc4-foot", "lc5-foot", "pv-floor"]


def dots(v, js, r, screw):
    """The feet's and the pivot plate's bolts, which end in the plate, at radius r; the plate's own screws, which need steel under them, at `screw`."""
    steel = [*C.MEMBERS, t.FLOOR_PLATE_MEMBER_X]
    for j in js:
        x, y = j.at[:2]
        if j.name.startswith("Sub-plate"):
            v.circle(x, y, screw, fill=True, fc=ON if any(abs(x - m) <= C.MEMBER_W / 2 for m in steel) else GAP, ec="white", lw=0.5, zorder=12)
        else:
            v.circle(x, y, r, fill=True, fc=BOLT, ec="white", lw=0.6, zorder=12)


def anchor_map():
    parts, js = floor_parts()
    s = M.Sheet(1, 1, "FLOOR-ANCHOR SUB-PLATE STANDARD", "Floor Anchoring", "CROSS-MEMBER MAP + SUB-PLATE FOOTPRINTS + ANCHOR STACK", "PLAN 1:20 · CLUSTERS 1:12, 1:6 · SECTIONS 1:1.25", parts, js, number="TBS-240")
    s.text(s.w / 2, 427, "FLOOR-ANCHOR SUB-PLATE (STRONGBACK) STANDARD — cross-member map + sub-plate footprints + anchor stack", fs=9, bold=True, color="#0F2D5E", ha="center")
    # plan
    k, x, y = 1 / 20, 16, 291
    v = s.view(x, y, 6100 * k, 2440 * k, k, -100, -40, look="top")
    v.see(only=FLAT, lw=0.5, fasteners=False)
    v.rect(0, 0, L, W, fc="none", lw=1.4, zorder=6)
    bands(v)
    door_member(v)
    footprints(v)
    v.text(2700, 1100, "(no floor anchors in the central ~4.3 m)", fs=7.4, color="#555555", **WHITE)
    v.text(0, W + 70, "DOOR-END SILL", fs=6.2, color=C_DIM, ha="left")
    v.text(L, W + 70, "SEALED-END SILL", fs=6.2, color=C_DIM, ha="right")
    v.dh(C.MEMBERS[7], C.MEMBERS[8], y - 3, f"~{fmt_mm(C.MEMBER_P)}", ref=0)
    s.text(x + 200, y - 2, f"PLAN (looking down) — the two sub-plate footprints (dashed)\nover a REPRESENTATIVE ~{fmt_mm(C.MEMBER_P)} cross-member grid;\nstations vary by maker, verify on the box", fs=6.4, color=C_DIM)
    # sealed end
    k, x, y = 1 / 6, 16, 205
    v = s.view(x, y, 850 * k, 400 * k, k, 4580, 981, look="top")
    v.see(only=FLAT, lw=0.6, fasteners=False)
    bands(v, 4580, 5430)
    footprints(v)
    dots(v, js, 9, 6)
    s.title(x, y + 69, "SEALED-END CLUSTER — IBC: ONE plate under 4 feet (1:6)", fs=7.4, ha="left")
    v.dh(I.SUB_X0, I.SUB_X1, y - 4, f"{fmt_num(I.SUB_X1 - I.SUB_X0)}mm", ref=I.YN)
    v.dv(x + 850 * k + 5, I.YN, I.YF, f"{fmt_num(I.YF - I.YN)}mm", ref=I.SUB_X1, right=True)
    # legend
    gx, gy = 194, 262
    row = [(BAND, "nominal cross-member band"), (ASSUMED, "member assumed under the walkway plate"), ("dot" + BOLT, "M12 bolt, held by the plate"), ("dot" + ON, "plate screw ON a member"), ("dot" + GAP, "plate screw in a GAP"), (PLATE, "sub-plate footprint (dashed edge)"), (BLUE, "IBC feet"), (ORANGE, "walkway legs"), (GREEN, "pivot")]
    for i, (c, name) in enumerate(row):
        yy = gy - i * 6.6
        if c.startswith("dot"):
            s.ax.add_patch(M.S.Circle((gx + 3.5, yy), 1.8, fc=c[3:], ec="white", zorder=20))
        else:
            s.ax.add_patch(M.S.Rectangle((gx, yy - 1.8), 7, 3.6, fc=c, ec="#1A1A1A", lw=0.6, zorder=20))
        s.text(gx + 10, yy, name, fs=6.6, va="center")
    # door end
    k, x, y = 1 / 12, 372, 205
    v = s.view(x, y, 720 * k, 2440 * k, k, -130, -40, look="top")
    v.see(only=FLAT, lw=0.6, fasteners=False)
    v.rect(0, 0, 590, W, fc="none", lw=1.2, zorder=6)
    bands(v, 0, 590)
    door_member(v)
    footprints(v)
    dots(v, js, 11, 8)
    v.lead(t.FLOOR_PLATE_MEMBER_X, 1420, 440, y + (1420 + 40) * k, f"CROSS-MEMBER, ASSUMED at X{t.FLOOR_PLATE_MEMBER_X}:\n{len(t.LEFT_SUBPLATE_SCREW_YDS)} plate screws (WF4a)")
    s.title(x - 14, y + 207, "DOOR-END CLUSTER — walkway plate (sill → tray edge) under 5 legs + pivot (1:12)", fs=7.4, ha="left")
    ly = lambda q: y + (q + 40) * k
    v.lead(t.PIVOT_X + 70, t.PIVOT_YD, 440, ly(2290), f"Pivot floor plate {fmt_num(t.PIVOT_PLATE_W)} × {fmt_num(t.PIVOT_PLATE_D)}mm")
    for yd in t.LEFT_WK_CANT_LEG_YDS:
        v.lead(t.LEFT_WK_CANT_FOOT_X0 + 150, yd, 440, ly(yd) if yd < 2000 else ly(2110), f"Walkway leg foot, Yd{yd}")
    v.dh(0, t.PROC_TRAY_X_L, y - 4, fmt_mm(t.PROC_TRAY_X_L), ref=t.LEFT_SUBPLATE_YD0)
    v.dv(x - 6, t.LEFT_SUBPLATE_YD0, t.LEFT_SUBPLATE_YD1, fmt_mm(t.LEFT_SUBPLATE_YD1 - t.LEFT_SUBPLATE_YD0), ref=0)
    # the stack, at each kind of fastening
    k, y, z0, h = 0.8, 84, -86, 132
    top = y + h * k
    lz = lambda q: y + (q - z0) * k
    s.title(s.w / 2, top + 9, "SECTION — anchor stack, at each of its three fastenings (1:1.25, true thicknesses)")
    pt, ply = t.FLOOR_PLATE_T, C.PLY
    bx, by = t.PIVOT_X - t.PIVOT_PLATE_BOLT_DX, t.PIVOT_YD - t.PIVOT_PLATE_BOLT_DY
    v = s.view(88, y, 104 * k, h * k, k, bx - 48, z0, look="far")
    v.cut(by, only=["ply", "ctx-plate", "pv-floor", "member"], beyond=30)
    s.text(88 + 52 * k, y - 1, "PIVOT PLATE", bold=True, fs=7, ha="center")
    v.lead(bx - 18, pt + 9, 12, lz(42), f"PIVOT PLATE  M12×{t.PIVOT_FLOOR_BOLT_L} through\nthe plate's CLEARANCE hole into\nan M12 hex weld nut (93337A700)\nwelded under it, in a\n{fmt_dia(t.PIVOT_CBORE_D)} × {fmt_mm(t.PIVOT_CBORE_DEPTH)} COUNTERBORE\nin the ply")
    v.dv(82, -t.PIVOT_CBORE_DEPTH, 0, f"{fmt_mm(t.PIVOT_CBORE_DEPTH)}", ref=bx - 12)
    tek = next(j for j in js if j.name.startswith("Sub-plate"))
    tx, ty = tek.at[0], tek.at[1]
    v = s.view(264, y, 104 * k, h * k, k, tx - 52, z0, look="far")
    v.cut(ty, only=["ply", "sub", "member"], beyond=10)
    s.text(264 + 52 * k, y - 1, "SUB-PLATE SCREW", bold=True, fs=7, ha="center")
    c = t.FASTENERS["90822A536"]
    v.lead(tx - 3, -20, 204, lz(16), "FA1 / WF4a  winged #14×3½in\nTEK (90822A536)\n(self-taps the member;\nwings ream the ply)")
    v.lead(tx - 10, -ply - 2, 204, lz(-44), f"STEEL CROSS-MEMBER\n~{fmt_mm(C.MEMBER_T)} C-section, ~{fmt_mm(C.MEMBER_W)}\nflange, ~{fmt_mm(C.MEMBER_H)} high")
    v.lead(tx + 44, -14, 356, lz(-20), f"{fmt_mm(ply)} PLY")
    v.lead(tx + 44, pt / 2, 356, lz(6), f"SUB-PLATE ~{fmt_mm(round(pt, 1))} STEEL\n(5/16in)")
    v.dh(tx - c["d"] / 2, tx + c["d"] / 2, lz(26), f"Ø{fmt_num(round(c['d'], 1))}", ref=pt + c["head_h"])
    fb = next(j for j in js if j.name.startswith("Foot bolt nf"))
    fx, fy = fb.at[0], fb.at[1]
    v = s.view(420, y, 104 * k, h * k, k, fx - 52, z0, look="far")
    v.cut(fy, only=["ply", "sub", "foot-", "member"], beyond=10)
    s.text(420 + 52 * k, y - 1, "FOOT", bold=True, fs=7, ha="center")
    v.lead(fx + 40, pt + t.IBC_FOOT_PLATE_T / 2, 508, lz(26), f"FOOT\n{fmt_num(t.IBC_FOOT_PLATE_T)}mm (½in)")
    v.lead(fx + 5, 4, 508, lz(-2), f"FA2 / WF4b  M12×{t.FLOOR_BOLT_L}\ninto the plate's TAPPED\nhole (drive from above,\nno underside access)")
    v.lead(fx + t.FLOOR_RELIEF_D / 2, -t.FLOOR_RELIEF_DEPTH + 3, 508, lz(-40), f"{fmt_dia(t.FLOOR_RELIEF_D)} × {fmt_mm(t.FLOOR_RELIEF_DEPTH)} RELIEF\ndrilled in the ply\nunder each tapped\nhole BEFORE the\nplate is laid")
    s.notes(["PLATE DIMENSIONS ARE CONTAINER-DEPENDENT", "Container floor cross-members are NOT standardized:",
             "  - ISO 1496-1 only caps them ≤1,000mm apart",
             f"  - CIMC: C-section SPA-H Corten ~4-4.5mm, ~{fmt_mm(C.MEMBER_W)} flange, ~{fmt_mm(C.MEMBER_H)} high, but PITCH + STATIONS vary by maker (forklift pockets interrupt them).",
             "The feet/legs + tapped-boss pattern do NOT change — only the plate adapts to the box."],
            ["ON THE ACQUIRED CONTAINER, finalize:",
             "  1. plate length/width (span 3+ members; a ≥1,000mm plate always crosses ≥1 member)",
             "  2. TEK clearance-hole positions (drill to the surveyed member flanges)",
             "  3. TEK count (2-3 per member crossed)",
             f"  4. the walkway plate: a member must lie under its door side, no further than X{math.floor(foot_check()['far'])} from the door end; if none does, hold it to the door sill (Walkway report §5.2)"])
    return s
