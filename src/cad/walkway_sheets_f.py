# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_f.py — routing sections B-B, C-C, D-D and F-F: the four-lane pipe ribbon under and over the right walkway, cut with the
tray, the tote frame and the totes around it."""
import functools
import math

import borrow                                               # first: it records what the pipe builders below draw
import generate_corridor_water_panel as cp
import generate_pinhole_water_panel as pw
import ibc_def as I
import spray_tray_def as TR
import tbs_constants as t
import tote_def as TD
import walkway_def as D
import walkway_notes as N
from tbs_constants import C_DIM, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE, IBC_COL_X
from tbs_drawing import fmt_in, fmt_mm, fmt_num
from walkway_base import WATER, Section, floor_line, grate_cut, tray

BOX = dict(bbox=dict(fc="white", ec="none", pad=1))
TRAY_INK, FRAME_INK, FREE = "#3C5A6E", "#B03030", "#3C7A40"
OD, SOFFIT = 21, cp.RIBBON_SUP_TOP_Z
# lane, what it carries, name on the drawing, its pipe in the 3D model
LANES = list(zip(cp.RIBBON_LANE_X, (C_PIPE_RECYCLE, C_PIPE_FRESH, C_PIPE_WASTE, C_PIPE_RECYCLE),
                 ("P-02 → ACC-02 (brown)", "Blue trunk → TAP-01 (blue)", "DV-02 waste → IBC-4 (waste)", "SV-01 → DV-01 (filtered) (brown)"),
                 ("P-02 -> ACC-02", "Blue trunk:", "DV-02 waste ->", "SV-01 -> DV-01")))


def text(ruby):
    return ruby if isinstance(ruby, str) else "\n".join(ruby)


@functools.lru_cache(1)
def plumbing():
    """Every pipe, fitting, clip and pump of the corridor and its runs under the walkway, as the 3D model builds them."""
    out, seen = [], {}
    for b in (cp.plumbing, cp.drains_ports, cp.equipment, pw.kit, pw.skid_plumbing, pw.tap01_supply):
        for p in borrow.parts(text(b())):
            if "ghost" in p.name or "handle swing" in p.name:
                continue
            seen[p.name] = n = seen.get(p.name, 0) + 1
            p.key = p.name + (f" #{n}" if n > 1 else "")
            out.append(p)
    return out


@functools.lru_cache(1)
def scene():
    """Right walkway, tote frame, tray, totes, ribbon and its supports: the neighborhood these sections cut."""
    P, J = D.build()
    keep = ("rb-", "rc-", "deck-right", "deck-near-right", "arm-", "cj-", "w8-", "BR-", "cover", "rest-")
    P = [p for p in P if p.key.startswith(keep)]
    Q, L = I.build(with_arms=False)
    J = [j for j in J if (set(j.through) | {j.into}) & {p.key for p in P}] + L
    ribbon = [p for p in plumbing() if p.key.startswith(tuple(r[3] for r in LANES)) or "Blue Supply Trunk" in p.key]
    return P + Q + tray() + ribbon + borrow.parts(text(cp.ribbon_supports())), J, TD.totes()


def base(n, subtitle, note):
    P, J, T = scene()
    return Section(n, subtitle, note, P + T, J)


def tray_cut(v, yd, x0):
    """The pan cut across at `yd`: sheet and rim from the part, wash water on it, and the slope shims it stands on."""
    x1 = t.PROC_TRAY_X_R
    level = TR.floor(x0, yd) + 15
    v.poly([(x0, level), (x1, level), (x1, TR.floor(x1, yd)), (x0, TR.floor(x0, yd))], fc=WATER, ec="none", alpha=0.6, zorder=3)
    v.cut(yd, only=["panel-r", "shim-slope"], fasteners=False)


def lanes(v, tips, x, tops):
    for (_, color, name, _), tip, top in zip(LANES, tips, tops):
        v.lead(*tip, x, top, name, color=color, ha="right", relpos=(1, 0.5), fs=6.2, **BOX)


def ribbon_section(n, yd, letter, where, subtitle, notes):
    """B-B and C-C: the same cut at two depths."""
    s = base(n, subtitle, "1:1.3 · X–Z ELEVATION LOOKING ALONG +Yd")
    k, x0, y0, xa, za = 1 / 1.3, 50, 128, 4190, -14
    xb, zb = 4790, 262
    v = s.view(x0, y0, (xb - xa) * k, (zb - za) * k, k, xa, za, look="far")
    X, Z = (lambda q: x0 + (q - xa) * k), (lambda q: y0 + (q - za) * k)
    s.title(X(4490), Z(zb) + 14, f"SECTION {letter} — {where}")
    s.text(X(4490), Z(zb) + 9, f"Looking along +Yd at Yd≈{yd}", fs=6.6, ha="center", color=C_DIM)
    floor_line(v, xa, xb)
    v.text(xa + 70, -6, "container floor", fs=6, bg=True)
    names = tuple(r[3] for r in LANES)
    T = ["IBC"]
    v.see([*T, "bar-n-1", "wh-", "bc-", "up-nf", "foot-nf", "sub", "panel-r", "shim-slope", "rail-bot-x-n"], past=yd, fasteners=False, faint=True, zorder=1)
    inside = yd > t.PROC_TRAY_YD_NEAR
    if inside:
        tray_cut(v, yd, xa)
    station = min(cp.RIBBON_SUP_YD, key=lambda q: abs(q - yd))
    v.see(["Ribbon support"], past=station - 20, depth=60, fasteners=False, zorder=3)
    v.cut(yd, only=[*names, "rb-", "Ribbon support"], fasteners=False)
    v.cut(yd, only=T, fasteners=False, zorder=2)
    rx0, rx1 = t.WALKWAY_RIGHT_X, t.WALKWAY_RIGHT_X + t.WALKWAY_RIGHT_W
    a, b = t.RWK_GRATE_SLOT_X
    slot = any(q0 < yd < q1 for q0, q1 in t.RWK_GRATE_SLOT_YDS)
    for q0, q1 in ((rx0, a), (b, rx1)) if slot else ((rx0, rx1),):
        grate_cut(v, q0, q1, base=rx0)
    if yd < t.WALKWAY_W:
        grate_cut(v, xa, t.WALKWAY_RIGHT_X - 0.5)
        v.lead(xa + 60, t.WALKWAY_H, X(xa + 20), Z(172), "NEAR WALKWAY DECK\n(butts the right deck)", relpos=(0.4, 0), **BOX)
    if slot:
        tips = [(lx - 9, z) for (lx, *_), z in zip(LANES, (216, 74, 192, 176))]
        lanes(v, tips, X(4372), [Z(q) for q in (238, 158, 214, 190)])
        v.text(4600, 160, f"slot in the deck: three lanes turn\nup the wall here; the blue one drops\nto the trunk outside the tray rim", fs=6.2, ha="left")
    else:
        lanes(v, [(lx - 6, cp.RIBBON_Z + 6) for lx, *_ in LANES], X(4372), [Z(q) for q in (232, 214, 196, 178)])
    zt, zd = t.WALKWAY_H, D.GZ
    v.lead(4548, zt, X(4600), Z(182), "RIGHT WALKWAY GRATE DECK", relpos=(0, 0.3), **BOX)
    v.lead(cp.RIBBON_LANE_X[0] + 3, zd - 1, X(4606), Z(104), f"pipe crown FLUSH\nwith deck underside\n(Z{fmt_num(zd)})", relpos=(0, 0.6), color=C_DIM, fs=6.2, **BOX)
    v.lead(4452, SOFFIT + 5, X(4400), Z(16), f"4-lane ribbon\n({fmt_mm(N.RIBBON_PITCH)} pitch, crown Z{fmt_num(zd)} — flush)", relpos=(0.5, 1), fs=6.2, **BOX)
    sb = cp.RIBBON_SUP_BAR
    v.lead(4508, SOFFIT - sb[1], X(4500), Z(40), f"ribbon support cross-brace\n(welded {sb[0]}×{fmt_mm(sb[1])} flat bar — carries the ribbon)", relpos=(0.5, 1), va="top", color=C_DIM, fs=6.2, **BOX)
    v.lead(N.BEAM_XS[0] + 20, N.ARM_ZB + 2, X(4210), Z(74), f"{N.BEAM_TUBE} long beam\n(runs in Yd, cut) top Z{fmt_num(zd)}", relpos=(1, 0.6), color=C_DIM, fs=6.2, **BOX)
    rim = t.tray_rim_top_z(t.PROC_TRAY_X_R, yd if inside else t.PROC_TRAY_YD_NEAR)
    if inside:
        v.text(4330, 36 if inside else 46, "processing tray (raised pan CUT here, wash water)", fs=6, color=TRAY_INK, bg=True)
    else:
        v.text(4330, 46, f"processing tray — raised pan (behind the plane, Yd{t.PROC_TRAY_YD_NEAR}+)", fs=6, color=TRAY_INK, bg=True)
    v.dv(X(4606), rim, N.ARM_ZB, f"≈{fmt_mm(math.floor(N.ARM_ZB - rim))}", ref=(t.PROC_TRAY_X_R, N.CHAN_X1 + N.BEAM_W))
    v.dv(X(4672), 0, zt, fmt_mm(zt), ref=N.CHAN_X1 + N.BEAM_W)
    v.dh(t.PROC_TRAY_X_R, IBC_COL_X, Z(16), fmt_mm(IBC_COL_X - t.PROC_TRAY_X_R), above=False, ref=30, lbl_bg=True)
    v.text(4745, 205, "IBC-3\n(Brown)\n↑ tote", fs=7.5, bold=True, bg=True)
    s.notes(notes, fs=6.4)
    return s


def sheet1():
    return ribbon_section(1, 62, "B-B", "NEAR-END RIBBON UNDER THE RIGHT WALKWAY", "Walkway routing sections — B-B near-end ribbon", N.s1())


def sheet2():
    return ribbon_section(2, 450, "C-C", "MIDWAY (PINHOLE WALL ↔ CORRIDOR)", "Walkway routing sections — C-C midway", N.s2())


def frame_section(n, k_, yd, letter, title, subtitle, notes):
    """D-D and F-F: through a walkway arm, the upright it is bolted to and that upright's foot."""
    s = base(n, subtitle, "1:2 · X–Z ELEVATION LOOKING ALONG +Yd")
    k, x0, y0, xa, za, xb, zb = 1 / 2, 105, 78, 4230, -16, 4890, 590
    v = s.view(x0, y0, (xb - xa) * k, (zb - za) * k, k, xa, za, look="far")
    X, Z = (lambda q: x0 + (q - xa) * k), (lambda q: y0 + (q - za) * k)
    s.title(X(4560), Z(zb) + 13, f"SECTION {letter} — {title}")
    s.text(X(4560), Z(zb) + 8, f"Looking along +Yd at Yd≈{yd} ({'near' if k_ == 'n' else 'far'} cantilever arm / IBC upright)", fs=6.6, ha="center", color=C_DIM)
    floor_line(v, xa, xb)
    v.see(["IBC"], past=yd, fasteners=False, faint=True, zorder=1)
    tray_cut(v, yd, xa)
    bz, rz = t.IBC_BAR_ZS[0], N.FRAME_Z0 + cp.S
    v.rect(N.UP_X1, rz, xb - N.UP_X1, bz - rz, fc="#DCEFDD", ec="#6FAF72", lw=0.8, ls=(0, (4, 2)), alpha=0.6, zorder=3)
    names = tuple(r[3] for r in LANES)
    v.see([f"foot-{k_}f"], fasteners=True, faint=True, zorder=3.4)
    v.see([f"bar-{k_}-1"], fasteners=False, zorder=3.5)
    v.cut(yd, only=["rb-", f"arm-{k_}", f"cj-", f"w8-{k_}", f"up-{k_}f", f"rail-bot-x-{k_}", "sub", f"foot-{k_}f", f"bc-fp-{k_}-1", f"bc-pk-{k_}-1", *((*names, "cover") if k_ == "n" else ())], pull=9)
    left, right = t.WALKWAY_RIGHT_X, t.WALKWAY_RIGHT_X + t.WALKWAY_RIGHT_W
    for a, b in ((left, t.RWK_OPEN_X[0]), (t.RWK_OPEN_X[1], right)) if k_ == "n" else ((left, right),):
        grate_cut(v, a, b, base=left)
    s.notes(notes, fs=6.2)
    return s, v, X, Z


def sheet3():
    s, v, X, Z = frame_section(3, "n", 1066, "D-D", "THROUGH THE NEAR CANTILEVER", "Walkway routing sections — D-D near cantilever", N.s3())
    common(v, X, Z, "n", 1066)
    rim, xr = t.tray_rim_top_z(t.PROC_TRAY_X_R, 1066), t.PROC_TRAY_X_R
    v.text(4808, 572, "IBC-4 tote beyond\n(IBC-3 tote stands just\nin front of the plane)", fs=6, color="#666666", bg=True)
    v.text(4805, 380, f"AVAILABLE ROUTING\nSPACE (corridor,\nX{fmt_num(N.UP_X1)}→{fmt_num(cp.BACK_X)} between\nthe frame uprights)", fs=6.6, bold=True, color=FREE)
    v.text(4800, 285, "(past the arm the lanes turn\ninto the corridor through the\nOPEN bay, no outer beam\nbetween the arms — in-plane\nin E-E)", fs=5.8, color=C_DIM)
    over, top = t.RWK_PIPE_Z1, t.RWK_COVER_Z[1] + t.RWK_COVER_TAPE_T
    lanes(v, [(lx - 5, over + 7) for lx, *_ in LANES], X(4390), [Z(q) for q in (280, 256, 232, 208)])
    v.lead(t.RWK_COVER_X[1] - 30, t.RWK_COVER_Z[1], X(4545), Z(215), f"PIPE COVER, {fmt_in(t.RWK_COVER_T)} 304 stainless\non {fmt_in(t.RWK_COVER_RUBBER_T)} rubber, grip tape on top", relpos=(0.3, 0), fs=6.2, **BOX)
    v.dv(X(4598), t.WALKWAY_H, top, "", ref=(4575, t.RWK_COVER_X[1]))
    v.text(4604, (t.WALKWAY_H + top) / 2, f"{fmt_mm(round(top - t.WALKWAY_H, 1))} over the deck", fs=6, ha="left", color=C_DIM)
    profile(s, 52, 292)
    v.lead(xr - 1, rim - 14, X(4230), Z(14), f"processing tray right-end rim\n(raised pan, floor\nZ{fmt_num(round(TR.floor(xr, 1066), 1))})", color=TRAY_INK, fs=6, ha="right", relpos=(1, 0.5), **BOX)
    v.dh(xr, N.UP_X0, Z(52), f"{fmt_mm(N.UP_X0 - xr)} gap\n(rim→upright)", ref=(rim, 60), fs=6, lbl_bg=True)
    return s


def profile(s, px, py):
    """The filtered line cut lengthwise at the near arm: the step up over it and down again, inside the deck's depth."""
    x, a, b, za, zb, k = cp.RIBBON_LANE_X[3], 925, 1262, 80, 160, 1 / 1.8
    v = s.view(px, py, (b - a) * k, (zb - za) * k, k, a, za, look="left")
    X, Z = (lambda q: px + (q - a) * k), (lambda q: py + (q - za) * k)
    s.title((X(a) + X(b)) / 2, Z(zb) + 13, "ALONG A LANE — SV-01 → DV-01 stepping over the near arm · 1:1.8", fs=7.6)
    v.see([LANES[3][3]], past=x + 14, fasteners=False, zorder=6)
    v.cut(x, only=["arm-n", "cover", "Ribbon support"], fasteners=False)
    for y0, y1 in ((a, t.RWK_OPEN_YD[0]), (t.RWK_OPEN_YD[1], b)):
        grate_cut(v, y0, y1)
    _, p0, _, p1 = t.RWK_ELBOW_POCKETS[1]
    v.rect(p0, D.GZ, p1 - p0, t.RWK_ELBOW_POCKET_DEPTH, fc="white", lw=0.8, zorder=5)
    c = dict(fs=6.2, **BOX)
    y1, y2, z0, z1 = t.RWK_PIPE_FOOT_YDS[0], t.RWK_PIPE_CREST_YDS[0], t.RWK_PIPE_Z0, t.RWK_PIPE_Z1
    v.lead(y2, z1 + 10, X(960), Z(zb) + 5, "45° ELBOW, Spears 417-005", relpos=(0.7, 0), **c)
    v.lead(y1 - 4, z0 - 10, X(935), Z(za) - 10, "45° STREET ELBOW, Spears 427-005, its plug trimmed about\n4mm and glued straight into the elbow above it", relpos=(0.6, 1), va="top", **c)
    v.lead(t.RWK_UP_YDS[0] + t.RWK_ARM_W / 2, D.GZ - 18, X(1100), Z(za) - 10, "near arm, 2 × 1in solid bar", relpos=(0.2, 1), va="top", **c)
    v.lead(1200, z0 + 9, X(1190), Z(zb) + 5, f"{fmt_mm(t.RWK_ELBOW_POCKET_DEPTH)} pocket over\nthe turning elbow", relpos=(0.4, 0), **c)
    v.dv(X(a) - 5, z0, z1, f"{fmt_mm(round(z1 - z0, 1))} step", right=False, ref=(y1 - 60, y2))


def sheet5():
    s, v, X, Z = frame_section(5, "f", 1286, "F-F", "THROUGH THE FAR CANTILEVER", "Walkway routing sections — F-F far cantilever", N.s5())
    common(v, X, Z, "f", 1286)
    v.text(4800, 575, "IBC-4 tote", fs=6.4, color="#666666", bg=True)
    v.text(4805, 390, "AVAILABLE ROUTING\nSPACE (corridor)", fs=6.8, bold=True, color=FREE)
    v.text(4350, 45, "processing tray (raised pan cut) + right-end rim", fs=6, color=TRAY_INK, bg=True)
    v.circle(4800, 270, OD / 2, fc="none", ec=C_PIPE_RECYCLE, lw=1.4, ls="--", zorder=9)
    v.text(4800, 238, f"brown SV-01 → DV-01 return\n(Yd{cp.COL_R}, ghost, −Yd)", fs=6, color=C_PIPE_RECYCLE)
    return s


def common(v, X, Z, k_, yd):
    """What D-D and F-F both name: the arm, the frame, its foot and the retaining bar."""
    c = dict(fs=6.2, relpos=(0, 0.5), **BOX)
    near = k_ == "n"
    right = X(4890) + 6
    bz, h = t.IBC_BAR_ZS[0], t.IBC_FRONT_BAR_W
    v.lead(t.IBC_FRONT_BAR_X + t.IBC_FRONT_BAR_D, bz + h - 8, right, Z(545), f"retaining bar Z{fmt_num(bz)}–{fmt_num(bz + h)}" + ("" if near else "\n(ring rail)"), color=C_DIM, **c)
    v.lead(N.UP_X1 - 1, 470, right, Z(478), f"corridor deep-box {'FRONT' if near else 'FAR'} upright\n({fmt_in(cp.S)[:-2]}×{fmt_in(cp.S)} SHS, X{fmt_num(N.UP_X0)})", color=C_DIM, **c)
    rz, fz = N.FRAME_Z0 + cp.S, N.FRAME_Z0
    v.lead(4850, fz + 30, right, Z(96), f"bottom ring rail\n(Z{fmt_num(fz)}–{fmt_num(rz)})", color=C_DIM, **c)
    foot = f"{fmt_in(t.IBC_FOOT_PLATE)} × {fmt_in(t.IBC_FOOT_PLATE_D)} × {fmt_in(t.IBC_FOOT_PLATE_T)}"
    v.lead(N.FOOT_X1 - 4, fz - 5, right, Z(52), f"{'front' if near else 'far'} floor foot {foot}\n(on the sub-plate, top Z{fmt_num(fz)}); left edge\n{fmt_mm(t.IBC_FOOT_TRAY_GAP)} clear of the tray;\n{t.IBC_FOOT_BOLT_N}× M12 beyond the cut", color=FRAME_INK, **c)
    v.lead(4870, 4, right, Z(4), f"floor-anchor sub-plate {fmt_in(N.SUB_ZT)}\n(Z0–{fmt_num(N.SUB_ZT)}), corridor only (FA1)", color=C_DIM, **c)
    left = X(4230) - 4
    b = dict(fs=6.2, ha="right", **BOX)
    v.lead(4335, t.WALKWAY_H - 6, left, Z(172), f"right walkway grate deck\n(Z{fmt_num(D.GZ)}–{fmt_num(t.WALKWAY_H)})", relpos=(1, 0.4), **b)
    v.lead(4350, N.ARM_ZB + 8, left, Z(108), f"walkway support:\n{'near' if near else 'far'} cantilever arm\n+ long bearers (cut),\ntops Z{fmt_num(N.ARM_ZT)}, {fmt_in(t.RWK_AH)} deep\n[arm bolts to the deep-\nbox upright X{fmt_num(N.UP_X0)}]", relpos=(1, 0.5), color="#3A3A40", **b)
    v.dv(X(4875), rz, bz, f"{fmt_mm(bz - rz)}\n(rail→rail)", right=False)
    v.dv(X(4268), 0, N.ARM_ZT, f"{fmt_mm(N.ARM_ZT)}\nto arm top", ref=4329)
