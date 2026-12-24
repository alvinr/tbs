#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_sheets.py — drum fabrication sheets generated from drum_def.py. Every outline is cut from the solids and every
number is measured from them or read from the fastener catalog; only label positions are authored here.

    python drum_sheets.py --out DIR

A fastener's internals (thread, countersink, tapped hole, rivet nut, rivet tail) are not in the solids. symbol() draws them
from the joint's catalog entry at the joint's own position, so the 2D keeps detail the 3D view never shows.
"""
import argparse
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                             # noqa: E402
from matplotlib.patches import PathPatch, Polygon                           # noqa: E402
from matplotlib.path import Path                                            # noqa: E402

import drum_def as D                                                        # noqa: E402
import kernel as K                                                          # noqa: E402
import tbs_constants as t                                                   # noqa: E402
from tbs_constants import C_CL, C_DIM, C_OUT                                # noqa: E402
from tbs_drawing import draw_circle, draw_cl_v, draw_dim_h, draw_dim_v, draw_notes, fmt_dia, fmt_mm, fmt_num, leader   # noqa: E402
from tbs_title_block import title_block                                     # noqa: E402

FONT = {"fontfamily": "monospace"}
TITLE = "#0F2D5E"
HATCH = {"steel": "////", "6061": "\\\\\\\\", "6063": "\\\\\\\\"}
SCREW, RIVNUT = "#8A8F98", "#A8763A"
NEAR = 9                                                 # a fastener this close to the cut (deg) is turned into it


def cut_faces(ax, parts, az, skip=()):
    for p in parts:
        if p.key in skip:
            continue
        for loops in K.section(p.solid, az):
            v, c = [], []
            for q in loops:
                v += q + [q[0]]
                c += [Path.MOVETO] + [Path.LINETO] * (len(q) - 1) + [Path.CLOSEPOLY]
            weld = p.make == "weld"
            ax.add_patch(PathPatch(Path(v, c), fc=p.color, ec="#CC4422" if weld else C_OUT, lw=1.0, hatch=None if weld else HATCH.get(p.mat), zorder=4))


def in_view(js, parts, az):
    """[(joint, revolved?)]: of each pattern's row, the fastener nearest the cut, when the parts it passes through are in the cut."""
    cut = {p.key for p in parts if K.section(p.solid, az)}
    best = {}
    for j in js:
        off = 0 if math.hypot(*j.at[:2]) < 1 else abs((j.az - az + 180) % 360 - 180)
        row = (j.name, round(j.at[2]))
        if off <= NEAR and all(k in cut for k in j.through) and off < best.get(row, (99, None))[0]:
            best[row] = (off, j)
    return [(j, off > 0.3) for off, j in best.values()]


def symbol(ax, j, z=8):
    """The fastener in section, thread and all, from its catalog sizes."""
    c, r = j.cat, j.cat["d"] / 2
    R, a = math.hypot(*j.at[:2]), math.radians(j.az if math.hypot(*j.at[:2]) > 1 else 0)
    dr, dz = j.d[0] * math.cos(a) + j.d[1] * math.sin(a), j.d[2]

    def T(u, v):
        return R + u * dr - v * dz, j.at[2] + u * dz + v * dr

    def poly(pts, fc, lw=0.8, zo=z):
        ax.add_patch(Polygon([T(*p) for p in pts], closed=True, fc=fc, ec=C_OUT, lw=lw, zorder=zo))

    def line(u0, v0, u1, v1, lw=0.5, ls="-", color=C_OUT, zo=z + 2):
        (x0, y0), (x1, y1) = T(u0, v0), T(u1, v1)
        ax.plot([x0, x1], [y0, y1], color=color, lw=lw, ls=ls, zorder=zo)

    def block(u0, u1, w, fc, **k):
        poly([(u0, -w), (u1, -w), (u1, w), (u0, w)], fc, **k)

    if c["kind"] == "rivet":
        hd, hh = c["head_d"] / 2, c["head_h"]
        n, w = D.tail(j)
        body = j.grip
        if j.washer:
            block(j.grip - j.washer, j.grip, 0.312 * 25.4 / 2, D.ST)
        block(0, body, r, D.SS)
        poly([(0, -hd)] + [(-hh * math.sin(math.pi * k / 12), -hd * math.cos(math.pi * k / 12)) for k in range(13)] + [(0, hd)], D.SS, zo=z + 1)
        poly([(body, -r)] + [(body + n * math.sin(math.pi * k / 12), -w / 2 * math.cos(math.pi * k / 12)) for k in range(13)] + [(body, r)], D.SS, zo=z + 1)
        for q in (-1, 1):                                # the broken mandrel left in the hollow body
            line(0, q * c["mandrel"] / 2, body + n * 0.6, q * c["mandrel"] / 2, lw=0.4)
        return T
    tip, minor = c["L"], r - 0.6134 * D.PITCH[c["d"]]
    if j.into and not j.nut:                             # tapped hole: thread major diameter past the screw's tip
        deep = j.tap or {p.key: K.bounds(p.blank)[1][2] - K.bounds(p.blank)[0][2] for p in PARTS}[j.into]
        if j.into == "stub-top" and not j.tap:
            deep = t.LT_STUB_FLANGE_T
        for q in (-1, 1):
            line(j.grip, q * r, j.grip + deep, q * r, lw=0.5, zo=z - 1)
    if j.nut:
        n, u = D.CATALOG[j.nut], j.grip
        wall = u + n["flange_t"] + t.LT_HANDLE_STILE_T
        end, b = u + n["flange_t"] + n["set_L"], n["body_d"] / 2
        poly([(u, -n["flange_d"] / 2), (u + n["flange_t"], -n["flange_d"] / 2), (u + n["flange_t"], -b), (wall, -b), (wall, -b * 1.35), (wall + 2.4, -b * 1.35), (wall + 2.4, -b),
              (end, -b), (end, b), (wall + 2.4, b), (wall + 2.4, b * 1.35), (wall, b * 1.35), (wall, b), (u + n["flange_t"], b), (u + n["flange_t"], n["flange_d"] / 2), (u, n["flange_d"] / 2)], RIVNUT)
    if c["kind"] == "flat":
        h, cone = c["head_d"] / 2, c["head_d"] / 2 - r
        poly([(0, -h), (cone, -r), (tip, -r), (tip, r), (cone, r), (0, h)], SCREW, zo=z + 1)
        socket, start = 0.55 * c["head_h"], cone
    elif c["kind"] == "hex":
        block(0, tip, r, SCREW, zo=z + 1)
        block(-c["head_h"], 0, c["head_af"] / 2, D.ST, zo=z + 1)
        socket, start = 0, 0
    else:
        block(0, tip, r, SCREW, zo=z + 1)
        socket, start = 0.45 * tip, 0
    for q in (-1, 1):
        line(start, q * minor, tip, q * minor)           # thread root
        if socket:
            line(0, q * c["key"] / 2, socket, q * c["key"] / 2, ls=(0, (3, 2)))
    if socket:
        line(socket, -c["key"] / 2, socket, c["key"] / 2, ls=(0, (3, 2)))
    line(-c.get("head_h", 0) - 3, 0, tip + 4, 0, lw=0.6, ls="-.", color=C_CL)
    return T


def bearing(ax, p):
    """Sealed deep-groove bearing in section: races, ball, seals. The solid is its datasheet envelope."""
    (_, _, z0), (r1, _, z1) = K.bounds(p.solid)
    r0, m = t.LT_BRG_BORE / 2, (z0 + z1) / 2
    for a, b in ((r0, r0 + 7.5), (r1 - 7.5, r1)):
        ax.add_patch(Polygon([(a, z0), (b, z0), (b, z1), (a, z1)], closed=True, fc=D.ST, ec=C_OUT, lw=0.8, hatch="////", zorder=6))
    draw_circle(ax, (r0 + r1) / 2, m, 8, lw=0.8, fill=True, fc="white", zorder=7)
    for z in (z0 + 1.2, z1 - 1.2):
        ax.plot([r0 + 7.5, r1 - 7.5], [z, z], color="#1A1A1A", lw=1.6, zorder=6)


PARTS = []


def view(ax, js, az, x, z, title=None):
    ax.set_xlim(*x)
    ax.set_ylim(*z)
    ax.set_aspect("equal")
    ax.axis("off")
    cut_faces(ax, PARTS, az, skip=("bearing-top", "bearing-bot"))
    for p in PARTS:
        if p.key.startswith("bearing"):
            bearing(ax, p)
    turned = set()
    for j, rev in in_view(js, PARTS, az):
        if x[0] - 5 < math.hypot(*j.at[:2]) < x[1] + 5 and z[0] - 5 < j.at[2] < z[1] + 5:
            symbol(ax, j)
            if rev:
                turned.add(j.name)
    for a in ax.patches + ax.lines:
        a.set_clip_on(True)
    if title:
        ax.set_title(title, fontsize=8.5, color=TITLE, fontweight="bold", pad=8, **FONT)
    return turned


def ext(key, i, hi):
    p = next(p for p in PARTS if p.key == key)
    return K.bounds(p.solid)[hi][i]


def frame(fig, sheet, sub, scale):
    b = fig.add_axes([0.02, 0.01, 0.96, 0.06])
    b.axis("off")
    title_block(b, sheet, drawing_title="REVOLVING LIGHT-TRAP", subtitle=sub, scale_note=scale, doc_id="TBS-001 · Revolving Light-Trap", height=0.98, scale=0.8)


def L(ax, x, y, tx, ty, s, **k):
    leader(ax, x, y, tx, ty, s, **{"fs": 6.8, "color": C_OUT, "ha": "left", "arrow_style": "->", "font": FONT} | k)


def by(js, name):
    return next(j for j in js if j.name == name)


def sheet_top(js, path):
    """Same view as light-trap Sheet 10: radial half-section at 90°, along the axle beam."""
    H = D.H
    fig = plt.figure(figsize=(17, 11.5), facecolor="white")
    ax = fig.add_axes([0.02, 0.27, 0.96, 0.68])
    x, z = (-150, 720), (H - 195, H + 190)
    # clip the metal, not the labels: the drawing stops at the break
    brk = H - 120
    turned = view(ax, js, 90, x, z)
    ax.add_patch(Polygon([(x[0], z[0]), (x[1], z[0]), (x[1], brk), (x[0], brk)], closed=True, fc="white", ec="white", zorder=12))
    ax.add_patch(Polygon([(x[0], z[0]), (0, z[0]), (0, z[1]), (x[0], z[1])], closed=True, fc="white", ec="white", zorder=12))
    k = dict(zorder=16)
    ax.set_title("TOP-END ASSEMBLY  (radial half-section at 90°, along the axle beam)", fontsize=10, color=TITLE, fontweight="bold", **FONT)
    draw_cl_v(ax, 0, brk - 10, H + 150, zorder=14)
    ax.text(-6, H + 150, "DRUM\nAXIS", ha="right", va="top", fontsize=7, color=C_CL, zorder=16, **FONT)
    b0, hr = ext("beam-top", 2, 0), t.LT_HOUSING_R
    r_in, r_out = next((q[0][1], q[1][1]) for q in (K.bounds(p.solid) for p in PARTS if p.name == "Cage rail") if q[0][1] > 0 and q[1][2] > H and q[0][0] < 0 < q[1][0])
    f, rng, ret, riv, sh = by(js, "Cap → stub flange"), by(js, "Bearing ring → mount plate"), by(js, "End retainer"), by(js, "Housing panel → rivet ring"), by(js, "Shell → rim angle")
    L(ax, 6, ret.at[2] + 4, -30, H + 95, f"M{ret.cat['d']}×{ret.cat['L']} HEX HEAD holds the Ø{t.LT_RETAINER_OD}\nretainer on the inner race, tapped {fmt_mm(ret.tap)}", ha="right", **k)
    L(ax, t.LT_BRG_BORE / 2 - 8, H + 22, -30, H + 40, "UPPER STUB + FLANGE\none turned part, 1045", ha="right", **k)
    L(ax, t.LT_STUB_FLANGE_PCD / 2, f.at[2], -30, H - 45, f"{t.LT_STUB_FLANGE_BOLT_N}× M{f.cat['d']}×{f.cat['L']} FLAT HEAD, cap → flange\ntip {fmt_mm(t.LT_STUB_FLANGE_T - f.cat['L'] + f.grip)} inside the far face", ha="right", **k)
    L(ax, rng.cat["d"] / 2 + t.LT_RING_BOLT_PCD / 2, rng.at[2] + 26, 140, H + 34, f"{t.LT_FRAME_MOUNT_BOLT_TOP}× M{rng.cat['d']}×{rng.cat['L']} FLAT HEAD\nring → {fmt_mm(t.LT_BRG_PLATE_T)} mount plate, tapped through", **k)
    L(ax, 51, H + 33, 140, H + 160, "SKF 6215-2RS1, located by the\nring shoulder + DIN 472 ring", **k)
    L(ax, D.CR - 14, H - D.TT - 3, 180, H - 60, f"RIM ANGLE under the cap\nrivets: {fmt_num(32)}× to the caps, {fmt_num(60)}× to the shell", **k)
    L(ax, D.HB - 18, riv.at[2] + 12, 300, H + 22, "RIVET RING welded\nunder the axle beam", **k)
    L(ax, r_out, b0 + 25, 520, H + 135, "CAGE RAIL 50.8 × 50.8 × 3.05mm,\nthe beam butts its inner wall", **k)
    L(ax, hr, H - 60, 440, H - 60, f"FIXED HOUSING {fmt_dia(2 * hr)}, notched\nround the beam", **k)
    L(ax, D.OR, H - 95, 440, H - 100, f"DRUM SHELL {fmt_dia(2 * D.OR)}", **k)
    draw_dim_h(ax, 0, D.CR, H - 140, f"R{fmt_num(D.CR)}mm CAP", fs=7, above=False, font=FONT, zorder=16)
    draw_dim_h(ax, 0, D.OR, H - 160, f"R{fmt_num(D.OR)}mm DRUM", fs=7, above=False, font=FONT, zorder=16)
    draw_dim_h(ax, 0, hr, H - 180, f"R{fmt_num(hr)}mm HOUSING", fs=7, above=False, font=FONT, zorder=16)
    draw_dim_h(ax, hr, r_in, H + 30, fmt_mm(round(r_in - hr, 1)), fs=7, above=False, font=FONT, zorder=16)
    draw_dim_v(ax, 500, H, b0, f"{fmt_mm(round(b0 - H, 2))} CAP → BEAM", fs=7, right=True, font=FONT, zorder=16)
    n = fig.add_axes([0.02, 0.085, 0.96, 0.17])
    n.set_xlim(0, 432)
    n.set_ylim(0, 50)
    n.axis("off")
    draw_notes(n, ["TOP END:", "Outlines are cut from the drum's solids; fastener threads, countersinks and rivet tails are drawn from the catalog sizes.",
                   f"Turned into the section from up to {NEAR}° away: {', '.join(sorted(turned)).lower()}.", "Rivet tails are schematic. The brushes are not at this angle; see Sheet 7."],
               4, 46, 6, fs=7.5, font=FONT, width=300, title_color=TITLE)
    frame(fig, "SHEET 10 (GENERATED)", "COMBINED TOP-END ASSEMBLY", "HALF-SECTION · ALL DIMS IN mm")
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def sheet_joints(js, path):
    """The four fastened joints at large scale: each view is the same solids, cut and cropped."""
    H = D.H
    fig = plt.figure(figsize=(17, 14), facecolor="white")
    a = fig.add_axes([0.03, 0.55, 0.45, 0.39])
    s, c = by(js, "Shell → rim angle"), by(js, "Rim angle → cap")
    view(a, js, 90, (318, 418), (H - 52, H + 16), "A · SHELL → CAP LAP  (section at 90°)")
    lap, inner = s.at[2], H - D.TT
    stack = D.OR - D.CR + t.LT_RIM_T
    draw_dim_v(a, 402, lap, inner, fmt_mm(round(inner - lap, 1)), fs=7, right=True, font=FONT, zorder=16)
    draw_dim_h(a, D.CR - t.LT_RIM_LEG / 2, D.CR, H + 9, fmt_mm(round(t.LT_RIM_LEG / 2, 1)), fs=7, font=FONT, zorder=16)
    draw_dim_v(a, 334, H - c.grip, H, f"{fmt_mm(round(c.grip, 1))} GRIP", fs=7, font=FONT, lbl_bg=True, zorder=16)
    draw_dim_h(a, D.CR - t.LT_RIM_T, D.OR, H - 40, f"{fmt_mm(round(stack, 1))} GRIP", fs=7, above=False, font=FONT, lbl_bg=True, zorder=16)
    L(a, D.CR - t.LT_RIM_T - 2, lap, 322, H - 28, f"30× PER CAP, Ø{fmt_num(round(s.cat['d'], 2))} blind\nrivet, hole Ø{t.LT_RIVET_HOLE}", zorder=16)
    L(a, D.CR + 0.6, H - 3, 379, H + 7, f"{fmt_mm(round(D.IR - D.CR, 1))} glue gap", zorder=16)

    b = fig.add_axes([0.52, 0.55, 0.46, 0.39])
    view(b, js, 90, (-6, 175), (H - 24, H + 88), "B · BEARING HUB  (section at 90°)")
    f, g, r = by(js, "Cap → stub flange"), by(js, "Bearing ring → mount plate"), by(js, "End retainer")
    p2, q2 = t.LT_STUB_FLANGE_PCD / 2, t.LT_RING_BOLT_PCD / 2
    draw_dim_h(b, 0, p2, H - 14, f"R{p2:g}mm", fs=7, above=False, font=FONT, zorder=16)
    draw_dim_h(b, 0, q2, H - 20, f"R{fmt_num(q2)}mm", fs=7, above=False, font=FONT, zorder=16)
    L(b, p2 + 4, H + 10, 126, H + 7, f"M{f.cat['d']}×{f.cat['L']}: {fmt_mm(round(f.cat['L'] - f.grip, 1))} of\nthread in the flange", zorder=16)
    L(b, q2 + 5, g.at[2] + 20, 126, H + 32, f"M{g.cat['d']}×{g.cat['L']}: {fmt_mm(round(g.cat['L'] - g.grip, 2))} of\nthread in the plate", zorder=16)
    L(b, 2, r.at[2] + 6, 12, H + 80, f"M{r.cat['d']}×{r.cat['L']} hex head, tapped {fmt_mm(r.tap)}", zorder=16)

    e = fig.add_axes([0.03, 0.12, 0.45, 0.39])
    view(e, js, 0, (288, 418), (H - 72, H + 16), "C · STILE → CAP PLUG  (section at 0°)")
    v = by(js, "Cap → stile plug")
    x0 = ext("stile", 0, 0)
    draw_dim_v(e, 405, H - D.TT - t.LT_HANDLE_STILE_PLUG_H, H - D.TT, f"{fmt_mm(t.LT_HANDLE_STILE_PLUG_H)} PLUG", fs=7, right=True, lbl_bg=True, font=FONT, zorder=16)
    draw_dim_h(e, x0, ext("stile", 0, 1), H - 68, fmt_mm(t.LT_HANDLE_STILE_W), fs=7, font=FONT, lbl_bg=True, zorder=16)
    L(e, v.at[0] - 9, H - 1, 292, H + 9, f"M{v.cat['d']}×{v.cat['L']} flat head, tapped {fmt_mm(v.tap)} blind", zorder=16)
    L(e, x0, H - D.TT - 16, 290, H - 26, "2× M6×8 flat tip\nthrough the wall\ninto Ø5 spots", zorder=16)

    h = fig.add_axes([0.52, 0.12, 0.46, 0.39])
    w = by(js, "Handle → stile")
    zs = sorted(j.at[2] for j in js if j.name == "Handle → stile")[-2:]
    view(h, js, 0, (270, 420), (zs[0] - 36, zs[1] + 28), "D · HANDLE → STILE RIVET NUTS  (section at 0°)")
    draw_dim_v(h, 390, *zs, fmt_mm(round(zs[1] - zs[0], 1)), fs=7, right=True, font=FONT, zorder=16)
    n = D.CATALOG[w.nut]
    L(h, w.at[0] - 4, zs[1] + 2, 274, zs[1] + 17, f"M{w.cat['d']}×{w.cat['L']} hex", zorder=16)
    L(h, w.at[0] + w.grip + 9, zs[0] - 5, 384, zs[0] - 16, f"M6 rivet nut, Ø{n['drill']} hole,\n{fmt_mm(n['set_L'])} installed", zorder=16)
    L(h, w.at[0] + 3, zs[0] - 14, 274, zs[0] - 24, "1871A65 handle, flat tab", zorder=16)
    frame(fig, "FASTENED JOINTS (GENERATED)", "RIM LAP · BEARING HUB · STILE PLUG · HANDLE", "FOUR SECTIONS, EACH TO ITS OWN SCALE · ALL DIMS IN mm")
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def sheet_cap(js, path):
    """Top cap as a single part: the plan and hole table are read back from the finished solid."""
    cap = next(p for p in PARTS if p.key == "cap-top")
    H, T = D.H, D.TT
    sets = {}
    for x, y, r, _, _ in K.bores(cap.solid):
        sets.setdefault((round(math.hypot(x, y), 2), round(2 * r, 2)), []).append(round(math.degrees(math.atan2(y, x)) % 360, 2))
    fig = plt.figure(figsize=(17, 12), facecolor="white")
    ax = fig.add_axes([0.02, 0.09, 0.56, 0.86])
    R = K.bounds(cap.solid)[1][0]
    ax.set_xlim(-R - 90, R + 60)
    ax.set_ylim(-R - 90, R + 60)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("TOP CAP, PLAN  (outer face, drum opening to the left)", fontsize=10, color=TITLE, fontweight="bold", **FONT)
    for loops in K.section_level(cap.solid, H - T + 0.5):
        for q in loops:
            ax.add_patch(Polygon(q, closed=True, fc=D.AL if q is loops[0] else "white", ec=C_OUT, lw=1.6 if q is loops[0] else 1.0, zorder=4 if q is loops[0] else 6))
    mark = "ABCDEFG"
    rows = []
    csk = {round(math.hypot(*j.at[:2]), 2): j.cat for j in js if j.cat["kind"] == "flat" and "cap-top" in j.through}
    for m, ((pr, dia), degs) in zip(mark, sorted(sets.items())):
        degs = sorted(set(degs))
        c = csk.get(pr)
        for d in degs:
            x, y, _ = D.polar(pr, d, 0)
            if c:
                inner = pr < 100
                draw_circle(ax, x, y, (c["head_d"] + 0.5) / 2, lw=0.9, color=C_OUT, ls="-" if not inner else (0, (3, 2)), zorder=6)
            ax.plot([x - 9, x + 9], [y, y], color=C_CL, lw=0.5, zorder=7)
            ax.plot([x, x], [y - 9, y + 9], color=C_CL, lw=0.5, zorder=7)
        x, y, _ = D.polar(pr, degs[len(degs) // 4], 0)
        ax.text(x * (1 - 26 / max(pr, 60)), y * (1 - 26 / max(pr, 60)), m, fontsize=10, color=TITLE, fontweight="bold", ha="center", va="center", zorder=8, **FONT)
        side = "outer face" if c and pr > 100 else "drum face"
        gaps = {round((b - a) % 360, 1) for a, b in zip(degs, degs[1:])}
        where = f"{fmt_num(degs[0])}°, then every {fmt_num(min(gaps))}°" if len(gaps) == 1 else f"{fmt_num(degs[0])}°" if not gaps else "see angles below"
        rows.append((m, str(len(degs)), f"Ø{fmt_num(dia)} thru", f"R{pr:g}mm", where, f"Ø{fmt_num(c['head_d'] + 0.5)} × 90°, {side}" if c else "-", degs if len(gaps) > 1 else None))
    for a, s in ((0, "0°"), (90, "90°"), (180, "180°"), (270, "270°")):
        x, y, _ = D.polar(R + 16, a, 0)
        ax.text(x, y, s, ha="center", va="center", fontsize=8, color=C_CL, **FONT)
    ax.plot([-R - 8, R + 8], [0, 0], color=C_CL, lw=0.6, ls="-.", zorder=5)
    ax.plot([0, 0], [-R - 8, R + 8], color=C_CL, lw=0.6, ls="-.", zorder=5)
    draw_dim_h(ax, -R, R, -R - 45, f"Ø{fmt_num(2 * R)}", fs=8, above=False, font=FONT)

    d = fig.add_axes([0.60, 0.62, 0.38, 0.30])
    d.set_xlim(20, 84)
    d.set_ylim(H - T - 12, H + 12)
    d.set_aspect("equal")
    d.axis("off")
    d.set_title("HOLE A, SECTION", fontsize=9, color=TITLE, fontweight="bold", **FONT)
    cut_faces(d, [cap], 90)
    (pr, dia), f = min(sets), by(js, "Cap → stub flange")
    h2 = (f.cat["head_d"] + 0.5) / 2
    draw_dim_h(d, pr - dia / 2, pr + dia / 2, H + 4, f"Ø{fmt_num(dia)}", fs=7.5, font=FONT)
    draw_dim_h(d, pr - h2, pr + h2, H - T - 4, f"Ø{fmt_num(2 * h2)} × 90°", fs=7.5, above=False, font=FONT)
    d.add_patch(Polygon([(68, H - T - 3), (90, H - T - 3), (90, H + 3), (68, H + 3)], closed=True, fc="white", ec="white", zorder=8))
    draw_dim_v(d, 74, H - T, H, f"{fmt_mm(round(T, 2))}", fs=7.5, right=True, font=FONT)
    d.set_clip_on(True)

    b = fig.add_axes([0.60, 0.09, 0.38, 0.50])
    b.axis("off")
    tab = b.table(cellText=[r[:6] for r in rows], colLabels=["HOLE", "QTY", "SIZE", "RADIUS", "ANGLE", "COUNTERSINK"], loc="upper center", cellLoc="left", colWidths=[0.07, 0.06, 0.15, 0.14, 0.25, 0.33])
    tab.auto_set_font_size(False)
    tab.set_fontsize(7.2)
    tab.scale(1, 1.7)
    for cell in tab.get_celld().values():
        cell.get_text().set_fontfamily("monospace")
        cell.set_linewidth(0.6)
    lines = []
    for r in rows:
        if r[6]:
            lines += [f"HOLE {r[0]} angles:"] + ["  " + "  ".join(f"{q:.1f}°" for q in r[6][k:k + 6]) for k in range(0, len(r[6]), 6)]
    kg = K.volume(cap.solid) * 1e-9 * D.RHO[cap.mat]
    lines += ["", "6061-T651 plate, waterjet; drill and countersink after.", f"Finished weight {kg:.1f}kg."]
    b.text(0.0, 0.62, "\n".join(lines), va="top", fontsize=7.5, color=C_DIM, transform=b.transAxes, **FONT)
    frame(fig, "TOP CAP (GENERATED)", "SINGLE-PART FABRICATION", "HOLE TABLE READ FROM THE SOLID · ALL DIMS IN mm")
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    parts, js = D.build()
    PARTS[:] = parts
    for fn, name in ((sheet_top, "drum-top-end.png"), (sheet_joints, "drum-joints.png"), (sheet_cap, "drum-top-cap.png")):
        fn(js, os.path.join(a.out, name))
        print(os.path.join(a.out, name))


if __name__ == "__main__":
    main()
