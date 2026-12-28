#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_pinhole_disc_holder.py — Pinhole Disc Holder (front board), drawing series TBS-PDH.

Quick-change disc holder: a two-plate waterjet front plate on a neoprene gasket + light-seal washer +
interchangeable carrier + circular retaining ring + 4 star knobs, mounted to a wall-frame adapter welded to
the pinhole wall.

Sheet 1 — General arrangement: front view (camera side).
Sheet 2 — Fabrication: front plate (ICP-01A seat plate + ICP-01B aperture plate), retaining ring (ICP-03),
          carrier (ICP-02) + tolerances — all waterjet flat parts.
Sheet 3 — Section through the container wall (adapter, gasket, plates, carrier stack, light path).
Sheet 4 — Lens cross-section: how a Copal/Compur shutter fixes to the lens board.
Sheet 5 — Fabrication: wall-frame adapter + lens board (Copal 0/1/3 holes) + neoprene gasket and washer.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
from tbs_constants import (
    DIAGRAMS_DIR, DIAGRAM_DPI,
    PDH_PLATE_OD, PDH_PLATE_T, PDH_PLATE_A_T, PDH_PLATE_B_T, PDH_APERTURE, PDH_DISC_OD, PDH_DISC_T, PDH_DISC_PROUD,
    PDH_DISC_SEAT_D, PDH_DISC_SEAT_DEP, PDH_WASHER_OD, PDH_WASHER_ID, PDH_WASHER_T,
    PDH_RING_OD, PDH_RING_ID, PDH_RING_T, PDH_TS_N, PDH_TS_PCD, PDH_TS_D, PDH_TS_L, PDH_TS_KNOB_D, PDH_TS_KNOB_H, PDH_TS_HUB_D, PDH_TS_HUB_H, PDH_PINHOLE_D, PH_D_ALTS, PDH_CARRIER_CSK, PDH_CARRIER_CSK_D, PDH_CARRIER_BORE,
    PDH_MOUNT_BC as BOLT_BC, PDH_MOUNT_D as BOLT_D, PDH_MOUNT_N as BOLT_N,
    PDH_MOUNT_BOLT_L, PDH_GASKET_T_INST, PDH_GASKET_ID, PDH_TS_B_CLR, PDH_MOUNT_ENGAGE,
    PDH_ADAPT_OD, PDH_ADAPT_T, PDH_ADAPT_APT, PDH_WALL_APT,
    PDH_LENS_COPAL0, PDH_LENS_COPAL1, PDH_LENS_COPAL3,
)
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, draw_cl, draw_circle, leader, draw_notes_panel, fmt_mm, fmt_dia, fmt_num, fmt_stock

# ── Style ─────────────────────────────────────────────────────────────────────
LW_THICK, LW_MED, LW_THIN, LW_CUT = 1.8, 1.0, 0.5, 2.2
C_OUT   = '#000000'
C_HID   = '#888888'
C_DIM   = '#333333'
C_ALUM  = '#D8D8D8'
C_STEEL = '#B0B0B0'
C_GASKT = '#5A3020'   # neoprene washer + gasket
C_DISC  = '#707070'   # SS-302 disc
C_PIN   = '#101010'   # pinhole aperture
C_CUT_BLUE = '#2060A0' # section cutting-plane / center line


def dia_stack(ax, cx, edge_y, dias_labels, dirn, step=48, fs=5, off=5):
    """Stacked concentric-Ø dimensions, progressively offset so nothing overlaps."""
    for i, (d, lbl) in enumerate(dias_labels):
        y = edge_y + dirn * (30 + i * step)
        draw_dim_h(ax, cx - d / 2, cx + d / 2, y, lbl, above=(dirn > 0), fs=fs)


def _star_knob_positions(cx, cy, pcd, s):
    for i in range(PDH_TS_N):
        a = np.radians(45 + i * 360.0 / PDH_TS_N)
        yield cx + s(pcd / 2) * np.cos(a), cy + s(pcd / 2) * np.sin(a)


# ══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Assembly: front view + Section A-A
# ══════════════════════════════════════════════════════════════════════════════
def draw_sheet1():
    fig, axf = plt.subplots(1, 1, figsize=(7.8, 8.6))
    axf.set_aspect('equal'); axf.axis('off')
    fig.patch.set_facecolor('white')
    fig.subplots_adjust(bottom=0.12, left=0.04, right=0.96, top=0.98)

    # ── Front view (scene side), 2:1 ──
    SC = 0.5
    def s(mm): return mm / SC
    pw, ph = 560, 680
    axf.set_xlim(0, pw); axf.set_ylim(0, ph)
    cx, cy = pw / 2, ph / 2 + 70

    r = s(PDH_PLATE_OD / 2)
    draw_circle(axf, cx, cy, r, lw=LW_THICK, color=C_OUT, fill=True, fc=C_ALUM)          # round plate (A over B)
    for i in range(BOLT_N):                                                              # 4× M6 mount bolts @ Ø150 (45°)
        a = np.radians(45 + i * 360.0 / BOLT_N)
        draw_circle(axf, cx + s(BOLT_BC / 2) * np.cos(a), cy + s(BOLT_BC / 2) * np.sin(a),
                    s(BOLT_D / 2), lw=LW_MED, color=C_OUT, fill=True, fc='white')
    # retaining ring + disc + pinhole + star knobs
    draw_circle(axf, cx, cy, s(PDH_RING_OD / 2), lw=LW_THICK, color=C_OUT, fill=True, fc=C_ALUM)   # ring OD
    draw_circle(axf, cx, cy, s(PDH_RING_ID / 2), lw=LW_MED, color=C_OUT, fill=True, fc=C_DISC)     # ring bore → disc shows
    draw_circle(axf, cx, cy, s(PDH_PINHOLE_D / 2) + 1.5, lw=0.6, color=C_OUT, fill=True, fc=C_PIN)  # pinhole (enlarged to read)
    for tx, ty in _star_knob_positions(cx, cy, PDH_TS_PCD, s):
        draw_circle(axf, tx, ty, s(PDH_TS_KNOB_D / 2), lw=LW_MED, color=C_OUT, fill=True, fc='#404040')
        draw_circle(axf, tx, ty, s(PDH_TS_HUB_D / 2), lw=0.5, color='#888888', ls='--')
    draw_cl(axf, cx, cy, r * 1.1)

    dia_stack(axf, cx, cy - r, [
        (s(PDH_TS_PCD),  f'{fmt_dia(PDH_TS_PCD)} B.C. · {PDH_TS_N}× M{PDH_TS_D} STAR KNOB'),
        (s(PDH_RING_OD), f'{fmt_dia(PDH_RING_OD)} RETAINING RING'),
        (s(BOLT_BC),     f'{fmt_dia(BOLT_BC)} B.C. · {BOLT_N}× M6 MOUNT BOLT'),
    ], dirn=-1, step=s(26))
    draw_dim_v(axf, cx + r + 18, cy - r, cy + r, f'Ø{fmt_stock(PDH_PLATE_OD)}', right=True, fs=5)
    leader(axf, cx + s(PDH_TS_PCD + PDH_TS_KNOB_D) / 2 * 0.71, cy + s(PDH_TS_PCD + PDH_TS_KNOB_D) / 2 * 0.71, cx + r - 100, cy + r * 1.1,
           f'{PDH_TS_N}× M{PDH_TS_D} STAR KNOB {fmt_dia(PDH_TS_KNOB_D)}\n@ {fmt_dia(PDH_TS_PCD)}', fs=4.6, color=C_DIM, arrow_style='->', ha='left')
    leader(axf, cx - s(PDH_RING_ID / 2) + 1, cy + 2, cx - r - 6, cy + 95, f'Ø{PDH_PINHOLE_D} PINHOLE\n(in the disc)', fs=4.6, color=C_DIM, arrow_style='->', ha='right')
    axf.text(cx, cy - r - 182, 'FRONT VIEW — CAMERA SIDE (2:1)\nSection through the mount is on Sheet 3', ha='center', fontsize=6.5, style='italic', color='#333')

    tb = fig.add_axes([0.04, 0.02, 0.92, 0.10]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    title_block(tb, "SHEET 1 OF 5", drawing_title="PINHOLE DISC HOLDER — GENERAL ARRANGEMENT",
                subtitle="Two-plate front plate · washer · carrier · retaining ring · star knobs (section on Sheet 3)",
                scale_note="FRONT VIEW 2:1", doc_id="TBS-PDH-01", height=0.82)

    out = os.path.join(DIAGRAMS_DIR, 'pinhole-disc-holder-sheet1.png')
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"  → {out}  Done.")


# ══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Fabrication: front plate, retaining ring, disc
# ══════════════════════════════════════════════════════════════════════════════
def draw_sheet2():
    fig, axes = plt.subplots(1, 4, figsize=(16, 6.6))
    for ax in axes:
        ax.set_aspect('equal'); ax.axis('off')
    fig.patch.set_facecolor('white')
    fig.subplots_adjust(bottom=0.30, wspace=0.05, left=0.02, right=0.98, top=0.98)
    axa, axb, axr, axd = axes

    def mount_holes(ax, cx, cy, s):
        for i in range(BOLT_N):
            a = np.radians(45 + i * 360.0 / BOLT_N)
            draw_circle(ax, cx + s(BOLT_BC / 2) * np.cos(a), cy + s(BOLT_BC / 2) * np.sin(a), s(BOLT_D / 2), lw=0.7, color=C_OUT)

    # ── Panel A: seat plate (ICP-01A), camera side — its Ø82 through-hole is the carrier seat, ~1.15:1 ──
    S = 1.15
    def s(mm): return mm / S
    for ax in (axa, axb):
        ax.set_xlim(0, 300); ax.set_ylim(0, 330)
    cx, cy = 140, 195
    r = s(PDH_PLATE_OD / 2)
    draw_circle(axa, cx, cy, r, lw=LW_THICK, color=C_OUT)
    mount_holes(axa, cx, cy, s)
    draw_circle(axa, cx, cy, s(PDH_DISC_SEAT_D / 2), lw=LW_MED, color=C_OUT)          # carrier seat (through)
    for tx, ty in _star_knob_positions(cx, cy, PDH_TS_PCD, s):
        draw_circle(axa, tx, ty, s(PDH_TS_D / 2), lw=0.7, color=C_OUT)
    draw_cl(axa, cx, cy, r * 1.08)
    dia_stack(axa, cx, cy - r, [
        (s(PDH_DISC_SEAT_D), f'{fmt_dia(PDH_DISC_SEAT_D)} THRU — CARRIER SEAT'),
        (s(PDH_TS_PCD),      f'{fmt_dia(PDH_TS_PCD)} B.C. · {PDH_TS_N}× M{PDH_TS_D} TAP THRU (STAR KNOBS)'),
        (s(BOLT_BC),         f'{fmt_dia(BOLT_BC)} B.C. · {BOLT_N}× {fmt_dia(BOLT_D)} THRU (MOUNT)'),
    ], dirn=-1, step=s(20), fs=4.4)
    draw_dim_v(axa, cx + r + 16, cy - r, cy + r, f'Ø{fmt_stock(PDH_PLATE_OD)} OD', right=True, fs=5)
    axa.text(cx, cy - r - 96, f'PANEL A — ICP-01A SEAT PLATE (camera side)\n6061-T6 {fmt_stock(PDH_PLATE_A_T)} plate · waterjet · tap {PDH_TS_N}× M{PDH_TS_D}',
             ha='center', fontsize=5, style='italic', color='#333')

    # ── Panel B: aperture plate (ICP-01B), on the gasket — the straight light bore, ~1.15:1 ──
    draw_circle(axb, cx, cy, r, lw=LW_THICK, color=C_OUT)
    mount_holes(axb, cx, cy, s)
    draw_circle(axb, cx, cy, s(PDH_APERTURE / 2), lw=LW_MED, color=C_OUT)             # Ø72 light bore
    for tx, ty in _star_knob_positions(cx, cy, PDH_TS_PCD, s):
        draw_circle(axb, tx, ty, s(PDH_TS_B_CLR / 2), lw=0.7, color=C_OUT)           # stud-tail clearance
    draw_cl(axb, cx, cy, r * 1.08)
    dia_stack(axb, cx, cy - r, [
        (s(PDH_APERTURE), f'{fmt_dia(PDH_APERTURE)} THRU — LIGHT BORE (straight)'),
        (s(PDH_TS_PCD),   f'{fmt_dia(PDH_TS_PCD)} B.C. · {PDH_TS_N}× {fmt_dia(PDH_TS_B_CLR)} THRU (STAR-KNOB STUD TAIL)'),
        (s(BOLT_BC),      f'{fmt_dia(BOLT_BC)} B.C. · {BOLT_N}× {fmt_dia(BOLT_D)} THRU (MOUNT)'),
    ], dirn=-1, step=s(20), fs=4.4)
    draw_dim_v(axb, cx + r + 16, cy - r, cy + r, f'Ø{fmt_stock(PDH_PLATE_OD)} OD', right=True, fs=5)
    axb.text(cx, cy - r - 96, f'PANEL B — ICP-01B APERTURE PLATE (scene side, on the gasket)\n6061-T6 {fmt_stock(PDH_PLATE_B_T)} plate · waterjet · its face is the seat floor',
             ha='center', fontsize=5, style='italic', color='#333')

    # ── Panel C: retaining ring (ICP-03) 1:1.5 ──
    S2 = 1.5
    def s2(mm): return mm / S2
    axr.set_xlim(0, 220); axr.set_ylim(0, 300)
    rx, ry = 110, 175
    draw_circle(axr, rx, ry, s2(PDH_RING_OD / 2), lw=LW_THICK, color=C_OUT)
    draw_circle(axr, rx, ry, s2(PDH_RING_ID / 2), lw=LW_MED, color=C_OUT)
    for tx, ty in _star_knob_positions(rx, ry, PDH_TS_PCD, s2):
        draw_circle(axr, tx, ty, s2(PDH_TS_D / 2 + 0.5), lw=0.7, color=C_OUT)   # M6 clearance
    draw_cl(axr, rx, ry, s2(PDH_RING_OD / 2) * 1.1)
    dia_stack(axr, rx, ry - s2(PDH_RING_OD / 2), [
        (s2(PDH_RING_ID), f'{fmt_dia(PDH_RING_ID)} BORE (clamps disc rim)'),
        (s2(PDH_TS_PCD),  f'{fmt_dia(PDH_TS_PCD)} B.C. · {fmt_num(PDH_TS_N)}× {fmt_dia(PDH_TS_D + 1)} CLR'),
        (s2(PDH_RING_OD), f'{fmt_dia(PDH_RING_OD)} OD'),
    ], dirn=-1, step=s2(30), fs=4.6)
    axr.text(rx, ry - s2(PDH_RING_OD / 2) - 130, f'PANEL C — ICP-03 RETAINING RING (1:1.5)\n6061-T6 {fmt_stock(PDH_RING_T)} plate · waterjet',
             ha='center', fontsize=5, style='italic', color='#333')

    # ── Panel D: disc (ICP-02) 2:1 ──
    S3 = 0.5
    def s3(mm): return mm / S3
    axd.set_xlim(0, 220); axd.set_ylim(0, 300)
    dx, dy = 110, 175
    draw_circle(axd, dx, dy, s3(PDH_DISC_OD / 2), lw=LW_THICK, color=C_OUT, fill=True, fc='#EDEDED')
    draw_circle(axd, dx, dy, s3(PDH_CARRIER_CSK_D / 2), lw=LW_MED, color=C_OUT)   # countersink rim (scene face)
    draw_circle(axd, dx, dy, s3(PDH_CARRIER_BORE / 2), lw=LW_THIN, color=C_OUT)   # bore at the shim (camera) face
    draw_circle(axd, dx, dy, 4.0, lw=0.8, color=C_OUT, fill=True, fc=C_PIN)   # pinhole (enlarged to read)
    draw_cl(axd, dx, dy, s3(PDH_DISC_OD / 2) * 1.15)
    draw_dim_v(axd, dx + s3(PDH_DISC_OD / 2) + 14, dy - s3(PDH_DISC_OD / 2), dy + s3(PDH_DISC_OD / 2),
               f'{fmt_dia(PDH_DISC_OD)}', right=True, fs=5)
    leader(axd, dx, dy, dx + s3(PDH_DISC_OD * 0.4), dy - 120, f'Ø{PDH_PINHOLE_D} PINHOLE\n(SS-302 shim, camera face)', fs=5, color=C_DIM, arrow_style='->', ha='left')
    leader(axd, dx - s3(PDH_CARRIER_CSK_D / 2), dy, dx - s3(PDH_DISC_OD * 0.88), dy + 96, f'{fmt_dia(PDH_CARRIER_BORE)} BORE · {PDH_CARRIER_CSK}° CSK TO {fmt_dia(PDH_CARRIER_CSK_D)}\n(scene face; shim bonds on the camera face)', fs=5, color=C_DIM, arrow_style='->', ha='left')
    axd.text(dx, dy - s3(PDH_DISC_OD / 2) - 70,
             f'PANEL D — ICP-02 CARRIER (2:1) · 6061-T6 {fmt_dia(PDH_DISC_OD)} × {fmt_mm(PDH_DISC_T)}\nInterchangeable: Ø{PDH_PINHOLE_D} (std) · Ø{PH_D_ALTS[0]} (sharper) · Ø{PH_D_ALTS[1]} (brighter) · or a Copal/Compur lens board (Sheet 5)',
             ha='center', fontsize=5, style='italic', color='#333')

    _tol_block(fig, [0.03, 0.125, 0.94, 0.15], [
        f"Waterjet profiles: OD + bores ±0.15 · {fmt_dia(PDH_DISC_SEAT_D)} seat +0.2/0 (the {fmt_dia(PDH_DISC_OD)} carrier has a 1mm radial gap) · {fmt_dia(PDH_APERTURE)} bore +0.2/0 · {fmt_dia(PDH_RING_ID)} ring bore ±0.15",
        f"PCDs: {fmt_dia(BOLT_BC)} mount ±0.15 positional (A + B drilled as a pair) · {fmt_dia(PDH_TS_PCD)} star-knob tap ±0.2 positional · taps ⊥ to face 0.1",
        "Plates: mill-flat 6061-T6 stock, no facing · deburr all waterjet edges, break 0.3×45° · no other machining",
        f"Datum A = plate B camera face (the seat floor) · B = {fmt_dia(PDH_DISC_SEAT_D)} seat axis · finish: black anodize after deburr",
    ])
    tb = fig.add_axes([0.03, 0.02, 0.94, 0.09]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    title_block(tb, "SHEET 2 OF 5", drawing_title="PINHOLE DISC HOLDER — FABRICATION (WATERJET)",
                subtitle="Seat plate · aperture plate · retaining ring · interchangeable carrier",
                scale_note="A/B ~1.15:1 / C 1:1.5 / D 2:1", doc_id="TBS-PDH-02", height=0.82)

    out = os.path.join(DIAGRAMS_DIR, 'pinhole-disc-holder-sheet2.png')
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"  → {out}  Done.")


def _tol_block(fig, rect, rows):
    """A shop tolerance/notes block (figure-anchored) at `rect` [l,b,w,h]."""
    rows = ["GENERAL TOLERANCES (unless noted)",
            "Linear ≤6mm ±0.1 · ≤30mm ±0.2 · >30mm ±0.3    Angular ±0.5°"] + rows
    draw_notes_panel(fig, rect, rows, fs=4.6, width=0.97, font={"fontfamily": "monospace"})


# ══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Wall-frame adapter + section through the container wall
# ══════════════════════════════════════════════════════════════════════════════
def draw_sheet3():
    fig, axsec = plt.subplots(1, 1, figsize=(10, 6.2))
    axsec.set_aspect('equal'); axsec.axis('off')
    fig.patch.set_facecolor('white')
    fig.subplots_adjust(bottom=0.14, left=0.02, right=0.98, top=0.98)

    # ── Panel B: SECTION through the container wall (scene ← left, interior → right) ──
    def sx(mm): return mm * 3.0      # through-wall (axial) — exaggerated
    def sy(mm): return mm / 1.35     # radial — compressed
    axsec.set_xlim(0, 760); axsec.set_ylim(0, 400)
    ry = 200
    rad = sy(130)
    xw0 = 190; wt = sx(2)                       # corrugated wall
    xa0 = xw0 + wt; at = sx(PDH_ADAPT_T)        # adapter (welded on the interior face)
    xg0 = xa0 + at; gt = sx(PDH_GASKET_T_INST)  # full-face neoprene gasket, as clamped
    xp0 = xg0 + gt; pt = sx(PDH_PLATE_T)        # disc-holder plate (B then A), bolted to the adapter
    pbt = sx(PDH_PLATE_B_T)                     # plate B; plate A from xp0 + pbt
    apt = sy(PDH_APERTURE / 2)
    # corrugated wall drawn as a trapezoid flute (flat crests + sloped webs + flat valleys); pitch/depth
    # compressed for this small wall segment. The Ø240 adapter welds to the INTERIOR crests (interior
    # face at xa0) and bridges the valleys. (The to-scale corrugation profile is on electrical Sheet 9.)
    CD = sx(8)                        # corrugation depth in the section (compressed)
    CRv, WBv, VLv = 10.0, 9.0, 10.0   # crest / web / valley along Y (compressed pitch)
    def corr_sheet(ya, yb):
        ylo, yhi = sorted((ya, yb))
        steps = [(CRv, xw0), (WBv, xw0 - CD), (VLv, xw0 - CD), (WBv, xw0)]   # (dy, exterior-face x at end)
        ext, y, i = [(xw0, ylo)], ylo, 0
        while y < yhi:
            dy, xend = steps[i % 4]; x0 = ext[-1][0]
            if y + dy <= yhi:
                ext.append((xend, y + dy))
            else:
                ext.append((x0 + (xend - x0) * (yhi - y) / dy, yhi)); break
            y += dy; i += 1
        inner = [(x + wt, yy) for (x, yy) in reversed(ext)]
        axsec.add_patch(mpatches.Polygon(ext + inner, closed=True, fc='#C9C9C9', ec=C_OUT, lw=1.0, hatch='xx', zorder=3))
    for sgn in (-1, 1):
        # corrugated wall, cut PDH_WALL_APT — trapezoid flute; adapter welds to the interior crests
        y0, y1 = (ry + sgn * sy(PDH_WALL_APT / 2), ry + sgn * rad)
        corr_sheet(y0, y1)
        # adapter (Ø120 aperture) — steel, welded
        y0, y1 = (ry + sgn * sy(PDH_ADAPT_APT / 2), ry + sgn * sy(PDH_ADAPT_OD / 2))
        axsec.add_patch(mpatches.Rectangle((xa0, min(y0, y1)), at, abs(y1 - y0), fc=C_STEEL, ec=C_OUT, lw=1.2, hatch='///', zorder=3))
        axsec.add_patch(mpatches.Polygon([(xa0, ry + sgn * sy(PDH_ADAPT_OD / 2)), (xa0 + sx(3), ry + sgn * sy(PDH_ADAPT_OD / 2)),
                        (xa0, ry + sgn * (sy(PDH_ADAPT_OD / 2) - sy(10)))], closed=True, fc=C_OUT, ec=C_OUT, zorder=5))
        # full-face gasket (B → adapter)
        y0, y1 = (ry + sgn * sy(PDH_GASKET_ID / 2), ry + sgn * sy(PDH_PLATE_OD / 2))
        axsec.add_patch(mpatches.Rectangle((xg0, min(y0, y1)), gt, abs(y1 - y0), fc=C_GASKT, ec=C_OUT, lw=0.5, zorder=4))
        # plate B (straight Ø72 bore) and plate A (Ø82 seat hole) — two waterjet plates
        y0, y1 = (ry + sgn * apt, ry + sgn * sy(PDH_PLATE_OD / 2))
        axsec.add_patch(mpatches.Rectangle((xp0, min(y0, y1)), pbt, abs(y1 - y0), fc=C_ALUM, ec=C_OUT, lw=1.4, hatch='\\\\', zorder=3))
        y0, y1 = (ry + sgn * sy(PDH_DISC_SEAT_D / 2), ry + sgn * sy(PDH_PLATE_OD / 2))
        axsec.add_patch(mpatches.Rectangle((xp0 + pbt, min(y0, y1)), pt - pbt, abs(y1 - y0), fc=C_ALUM, ec=C_OUT, lw=1.4, hatch='////', zorder=3))
        # carrier + washer + ring on the interior face
        seat0 = xp0 + pt - sx(PDH_DISC_SEAT_DEP)
        yws = (ry + sgn * sy(PDH_WASHER_ID / 2), ry + sgn * sy(PDH_WASHER_OD / 2))
        axsec.add_patch(mpatches.Rectangle((seat0, min(yws)), sx(PDH_WASHER_T), abs(yws[1] - yws[0]), fc=C_GASKT, ec=C_OUT, lw=0.5, zorder=6))
        ycar = (ry + sgn * sy(2), ry + sgn * sy(PDH_DISC_OD / 2))
        axsec.add_patch(mpatches.Rectangle((seat0 + sx(PDH_WASHER_T), min(ycar)), sx(PDH_DISC_T), abs(ycar[1] - ycar[0]), fc=C_DISC, ec=C_OUT, lw=0.6, zorder=7))
        yrg = (ry + sgn * sy(PDH_RING_ID / 2), ry + sgn * sy(PDH_RING_OD / 2))
        xr0 = xp0 + pt + sx(PDH_DISC_PROUD)        # the ring bears on the carrier, just proud of plate A
        axsec.add_patch(mpatches.Rectangle((xr0, min(yrg)), sx(PDH_RING_T), abs(yrg[1] - yrg[0]), fc=C_ALUM, ec=C_OUT, lw=0.9, hatch='\\\\', zorder=6))
        # M6 star knob holding the ring to the plate (Ø_TS_PCD) — to scale, as Sheet 1: hub on the ring, star head beyond
        yts = ry + sgn * sy(PDH_TS_PCD / 2)
        axsec.add_patch(mpatches.Rectangle((xr0 + sx(PDH_RING_T - PDH_TS_L), yts - sy(PDH_TS_D / 2)), sx(PDH_TS_L), sy(PDH_TS_D),
                        fc=C_STEEL, ec=C_OUT, lw=0.5, zorder=8))                     # Ø6 stud: ring → plate A tap → tail in plate B's clearance hole
        for d_, h0, h1 in ((PDH_TS_HUB_D, 0, PDH_TS_HUB_H), (PDH_TS_KNOB_D, PDH_TS_HUB_H, PDH_TS_KNOB_H)):
            axsec.add_patch(mpatches.Rectangle((xr0 + sx(PDH_RING_T + h0), yts - sy(d_ / 2)), sx(h1 - h0), sy(d_),
                            fc='#404040', ec=C_OUT, lw=0.4, zorder=8))
        # M6 mount bolt through plate into adapter (at Ø150)
        yb0 = ry + sgn * sy(BOLT_BC / 2)
        axsec.add_patch(mpatches.Rectangle((xp0 + pt, yb0 - sy(5)), sx(3), sy(10), fc='#3B3B42', ec=C_OUT, lw=0.4, zorder=8))
        axsec.add_patch(mpatches.Rectangle((xg0 - sx(PDH_MOUNT_ENGAGE), yb0 - sy(3)), (xp0 + pt) - (xg0 - sx(PDH_MOUNT_ENGAGE)), sy(6), fc='#3B3B42', ec=C_OUT, lw=0.3, zorder=8))
    axsec.plot([xw0 - 80, xp0 + pt + 170], [ry, ry], color=C_CUT_BLUE, lw=0.7, ls=(0, (10, 4, 2, 4)), zorder=1)
    leader(axsec, xg0 + gt / 2, ry - sy((PDH_GASKET_ID + PDH_PLATE_OD) / 4), xg0 - 40, ry - rad - 22, f'3/32in NEOPRENE GASKET\n(full face, {fmt_dia(PDH_GASKET_ID)} bore)', fs=4.8, color=C_DIM, arrow_style='->', ha='right')
    leader(axsec, xp0 + pt - sx(2), ry + sy(PDH_PLATE_OD / 2) - 4, xp0 + pt + 110, ry + rad + 12, f'PLATE B 3/8in ({fmt_dia(PDH_APERTURE)} bore)\n+ PLATE A 1/4in ({fmt_dia(PDH_DISC_SEAT_D)} seat)', fs=4.8, color=C_DIM, arrow_style='->', ha='left')
    axsec.annotate('', xy=(xw0 - 14, ry), xytext=(xw0 - 84, ry), arrowprops=dict(arrowstyle='-|>', color='#C08000', lw=1.7))
    axsec.text(xw0 - 86, ry + 24, 'LIGHT\n(scene)', fontsize=5, color='#8a5a00', ha='left')
    leader(axsec, xw0 + wt / 2, ry + sy(PDH_WALL_APT / 2) + 8, xw0 - 30, ry + rad + 8, f'CORRUGATED WALL\n{fmt_dia(PDH_WALL_APT)} CUT', fs=4.8, color=C_DIM, arrow_style='->', ha='right')
    leader(axsec, xa0 + at / 2, ry + sy(PDH_ADAPT_OD / 2) - 8, xa0 + 46, ry + rad + 22, f'WALL-FRAME ADAPTER (welded)\n{fmt_dia(PDH_ADAPT_APT)} apt · {BOLT_N}× M6 TAP @ {fmt_dia(BOLT_BC)}', fs=4.8, color=C_DIM, arrow_style='->', ha='left')
    leader(axsec, xp0 + pt, ry - sy(BOLT_BC / 2), xp0 + pt + 120, ry - rad - 6, f'{BOLT_N}× M6×{PDH_MOUNT_BOLT_L} PAN HEAD + WASHER\n(plates + gasket → adapter, {fmt_mm(PDH_MOUNT_ENGAGE)} of thread)', fs=4.8, color=C_DIM, arrow_style='->', ha='left')
    leader(axsec, xp0 + pt + sx(PDH_RING_T), ry + sy(PDH_RING_ID / 2), xp0 + pt + 140, ry + rad - 80, 'RETAINING RING + CARRIER\n(pinhole / lens · swapped from inside)', fs=4.8, color=C_DIM, arrow_style='->', ha='left')
    leader(axsec, xp0 + pt + sx(PDH_RING_T + PDH_TS_KNOB_H), ry - sy(PDH_TS_PCD / 2), xp0 + pt + 150, ry - rad + 34, f'{PDH_TS_N}× M{PDH_TS_D} STAR KNOB (2907T56)\n(ring → plate A tap @ {fmt_dia(PDH_TS_PCD)})', fs=4.8, color=C_DIM, arrow_style='->', ha='left')
    axsec.text((xw0 + xp0) / 2 + 30, ry - rad - 46, 'SECTION THROUGH THE PINHOLE WALL\n(axial scale exaggerated · scene left → interior right)', ha='center', fontsize=5.5, style='italic', color='#333')

    tb = fig.add_axes([0.04, 0.02, 0.92, 0.10]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    title_block(tb, "SHEET 3 OF 5", drawing_title="PINHOLE DISC HOLDER — CONTAINER-WALL SECTION",
                subtitle="Wall-frame adapter · gasket · two-plate front plate · carrier stack · light path (adapter fab on Sheet 5)",
                scale_note="AXIAL SCALE EXAGGERATED", doc_id="TBS-PDH-03", height=0.82)
    out = os.path.join(DIAGRAMS_DIR, 'pinhole-disc-holder-sheet3.png')
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor='white'); plt.close(fig)
    print(f"  → {out}  Done.")


# ══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — Copal / Compur lens board (interchangeable carrier)
# ══════════════════════════════════════════════════════════════════════════════
def draw_sheet4():
    fig, axsec = plt.subplots(1, 1, figsize=(10, 6.0))
    axsec.set_aspect('equal'); axsec.axis('off')
    fig.patch.set_facecolor('white')
    fig.subplots_adjust(bottom=0.16, left=0.02, right=0.98, top=0.98)

    # ── SECTION — how the Copal/Compur shutter is FIXED to the board ──
    # (front lens cell + shutter body flange on the SUBJECT face; threaded barrel through the hole;
    #  the retaining ring screws on from the FILM side and clamps the board — per S.K. Grimes.)
    def sx(mm): return mm * 5.1
    def sy(mm): return mm / 1.0
    axsec.set_xlim(90, 790); axsec.set_ylim(60, 410)
    ry = 235; bx = 430; bt = sx(4)
    br = sy(PDH_LENS_COPAL1 / 2)                    # barrel radius = board-hole radius (straight tube through the hole)
    fr = sy(PDH_LENS_COPAL1 / 2 + 13)              # flange / retaining-ring OD (wider than the hole)
    od = sy(PDH_DISC_OD / 2)
    wallt = sy(2.5)
    xfe = bx - sx(26)                              # front element — LEFT end of the barrel (subject)
    xre = bx + bt + sx(11)                         # rear element — RIGHT end, past the ring (film)
    for s1 in (-1, 1):
        # lens board (hole → OD) — hatched
        axsec.add_patch(mpatches.Rectangle((bx, min(ry + s1 * br, ry + s1 * od)), bt, abs(od - br),
                        fc='#EDEDED', ec=C_OUT, lw=1.3, hatch='\\\\', zorder=4))
        # LENS BARREL with an INTEGRAL FLANGE (one piece): the straight tube wall + the subject-side
        # shoulder that seats on the board front face
        axsec.add_patch(mpatches.Polygon([
            (xfe, ry + s1 * (br - wallt)), (xfe, ry + s1 * br), (bx - sx(3), ry + s1 * br),
            (bx - sx(3), ry + s1 * fr), (bx, ry + s1 * fr), (bx, ry + s1 * br),
            (xre, ry + s1 * br), (xre, ry + s1 * (br - wallt))],
            closed=True, fc='#C7CCD2', ec=C_OUT, lw=0.9, zorder=5))
        # RETAINING RING on the FILM face (half the flange thickness) — threads onto the barrel, clamps the board
        axsec.add_patch(mpatches.Rectangle((bx + bt, ry + s1 * br), sx(1.5), s1 * (fr - br), fc='#7A8088', ec=C_OUT, lw=0.6, zorder=5))
    # front + rear lens ELEMENTS (biconvex glass at the barrel ends; rear protrudes past the opening)
    axsec.add_patch(mpatches.Ellipse((xfe + sx(4), ry), width=sx(3.2), height=sy(34), fc='#BFE0FF', ec=C_OUT, lw=1.0, alpha=0.75, zorder=6))
    axsec.add_patch(mpatches.Ellipse((xre, ry), width=sx(2.6), height=sy(30), fc='#BFE0FF', ec=C_OUT, lw=1.0, alpha=0.75, zorder=6))
    axsec.text(xfe + sx(4), ry - sy(17) - 8, 'FRONT\nELEMENT', fontsize=5.2, ha='center', va='top', color='#2060A0')
    axsec.text(xre, ry - sy(15) - 8, 'REAR\nELEMENT', fontsize=5.2, ha='center', va='top', color='#2060A0')
    axsec.text((xfe + bx) / 2, ry - br - sy(5), 'LENS BARREL', fontsize=5.4, ha='center', va='top', color='#333')
    # optical axis (light) — subject → film
    axsec.annotate('', xy=(xre + sx(6), ry), xytext=(xfe - sx(8), ry), arrowprops=dict(arrowstyle='-|>', color='#C08000', lw=1.4))
    axsec.text(xfe - sx(8), ry + 40, 'SUBJECT', fontsize=6.0, color='#8a5a00', ha='left')
    axsec.text(xre + sx(4), ry + 40, 'FILM', fontsize=6.0, color='#8a5a00', ha='right')
    leader(axsec, bx - sx(3), ry + fr, bx - 150, ry + od + 46, 'BARREL FLANGE —\nseats on the SUBJECT face', fs=5.2, color=C_DIM, arrow_style='->', ha='right')
    leader(axsec, bx + bt / 2, ry - br + sy(1), bx - 40, ry - od - 34, f'{fmt_dia(PDH_LENS_COPAL1)} board hole\n(barrel through)', fs=5.2, color=C_DIM, arrow_style='->', ha='right')
    leader(axsec, bx + bt + sx(2), ry + fr, bx + 150, ry + od + 46, 'RETAINING RING — threads on\nfrom the BACK, clamps the board', fs=5.2, color=C_DIM, arrow_style='->', ha='left')
    leader(axsec, bx + bt / 2, ry - od, bx + 96, ry - od - 52, f"board ({fmt_dia(PDH_DISC_OD)}) then seats + clamps in the\nholder's {fmt_dia(PDH_DISC_SEAT_D)} counterbore (Sheets 1/2)", fs=5.0, color=C_DIM, arrow_style='->', ha='left')
    axsec.text((xfe + xre) / 2, ry - od - 84, 'LENS CROSS-SECTION (Copal 1 shown · straight barrel · flange + retaining ring clamp the board)', ha='center', fontsize=6.0, style='italic', color='#333')
    axsec.text((xfe + xre) / 2, ry - od - 108, 'FRONT / REAR ELEMENT = the glass lens elements at the ends of the barrel', ha='center', fontsize=5.2, color='#555')

    tb = fig.add_axes([0.04, 0.02, 0.92, 0.11]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    title_block(tb, "SHEET 4 OF 5", drawing_title="PINHOLE DISC HOLDER — COPAL/COMPUR LENS MOUNT",
                subtitle=f"How the shutter fixes to the {fmt_dia(PDH_DISC_OD)} lens board (board fab on Sheet 5)", scale_note="AXIAL SCALE EXAGGERATED", doc_id="TBS-PDH-04", height=0.82)
    out = os.path.join(DIAGRAMS_DIR, 'pinhole-disc-holder-sheet4.png')
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor='white'); plt.close(fig)
    print(f"  → {out}  Done.")


# ══════════════════════════════════════════════════════════════════════════════
# SHEET 5 — Fabrication: wall-frame adapter + lens board
# ══════════════════════════════════════════════════════════════════════════════
def draw_sheet5():
    fig, (axa, axl, axg) = plt.subplots(1, 3, figsize=(15, 7.4), gridspec_kw={'width_ratios': [1, 1.2, 1.1]})
    for ax in (axa, axl, axg):
        ax.set_aspect('equal'); ax.axis('off')
    fig.patch.set_facecolor('white')
    fig.subplots_adjust(bottom=0.30, wspace=0.08, left=0.02, right=0.98, top=0.98)

    # ── Panel A: wall-frame adapter, front view 1:2 ──
    S = 2.0
    def s(mm): return mm / S
    axa.set_xlim(0, 200); axa.set_ylim(0, 300)
    cx, cy = 100, 175
    r = s(PDH_ADAPT_OD / 2)
    draw_circle(axa, cx, cy, r, lw=LW_THICK, color=C_OUT)
    draw_circle(axa, cx, cy, s(PDH_ADAPT_APT / 2), lw=LW_MED, color=C_OUT)
    draw_circle(axa, cx, cy, s(PDH_WALL_APT / 2), lw=LW_THIN, color=C_HID, ls='--')
    for i in range(BOLT_N):
        a = np.radians(45 + i * 360.0 / BOLT_N)
        tx, ty = cx + s(BOLT_BC / 2) * np.cos(a), cy + s(BOLT_BC / 2) * np.sin(a)
        draw_circle(axa, tx, ty, s(3.4), lw=0.7, color=C_OUT)
        axa.plot([tx - s(6), tx + s(6)], [ty, ty], color=C_OUT, lw=0.4)
        axa.plot([tx, tx], [ty - s(6), ty + s(6)], color=C_OUT, lw=0.4)
    draw_cl(axa, cx, cy, r * 1.12)
    dia_stack(axa, cx, cy - r, [
        (s(PDH_ADAPT_APT), f'{fmt_dia(PDH_ADAPT_APT)} APERTURE'),
        (s(BOLT_BC),       f'{fmt_dia(BOLT_BC)} B.C. · {BOLT_N}× M6 TAP'),
        (s(PDH_ADAPT_OD),  f'{fmt_dia(PDH_ADAPT_OD)} OD'),
    ], dirn=-1, step=s(22), fs=4.6)
    axa.text(cx, cy - r - 88, f'PANEL A — WALL-FRAME ADAPTER (1:2)\nA36 steel plate · {fmt_dia(PDH_ADAPT_OD)} × {fmt_stock(PDH_ADAPT_T)} · welded to the corrugation',
             ha='center', fontsize=5, style='italic', color='#333')

    # ── Panel B: lens board front view (Ø80) — ONE real drilled hole (Copal 1 shown) + alternates ──
    S = 0.9
    def s(mm): return mm / S
    axl.set_xlim(0, 240); axl.set_ylim(0, 320)
    cx, cy = 120, 200
    draw_circle(axl, cx, cy, s(PDH_DISC_OD / 2), lw=LW_THICK, color=C_OUT, fill=True, fc='#EDEDED')          # Ø80 board
    draw_circle(axl, cx, cy, s(PDH_LENS_COPAL1 / 2), lw=LW_MED, color=C_OUT, fill=True, fc='white')          # the actual drilled hole (open bore)
    draw_circle(axl, cx, cy, s(PDH_LENS_COPAL0 / 2), lw=LW_THIN, color=C_HID, ls='--')                       # alt: Copal 0
    draw_circle(axl, cx, cy, s(PDH_LENS_COPAL3 / 2), lw=LW_THIN, color=C_HID, ls='--')                       # alt: Copal 3
    draw_cl(axl, cx, cy, s(PDH_DISC_OD / 2) * 1.15)
    draw_dim_v(axl, cx + s(PDH_DISC_OD / 2) + 16, cy - s(PDH_DISC_OD / 2), cy + s(PDH_DISC_OD / 2), f'{fmt_dia(PDH_DISC_OD)} CARRIER', right=True, fs=5)
    dia_stack(axl, cx, cy - s(PDH_DISC_OD / 2), [
        (s(PDH_LENS_COPAL0), f'{fmt_dia(PDH_LENS_COPAL0)} COPAL 0'),
        (s(PDH_LENS_COPAL1), f'{fmt_dia(PDH_LENS_COPAL1)} COPAL 1 (shown)'),
        (s(PDH_LENS_COPAL3), f'{fmt_dia(PDH_LENS_COPAL3)} COPAL 3'),
    ], dirn=-1, step=s(19), fs=4.4)
    axl.text(cx, cy - s(PDH_DISC_OD / 2) - 122, f'PANEL B — LENS BOARD (1:0.9) · drill ONE hole to suit the shutter\n6061-T6 {fmt_dia(PDH_DISC_OD)} × {fmt_mm(PDH_DISC_T)} — same carrier envelope as a pinhole board (fills the seat)',
             ha='center', fontsize=5, style='italic', color='#333')

    # ── Panel C: neoprene gasket (3/32in) + light-seal washer (1/16in), cut from sheet, 1:1.2 ──
    S = 1.2
    def s(mm): return mm / S
    axg.set_xlim(0, 230); axg.set_ylim(0, 320)
    cx, cy = 115, 200
    r = s(PDH_PLATE_OD / 2)
    draw_circle(axg, cx, cy, r, lw=LW_THICK, color=C_OUT, fill=True, fc='#6B4A3A')
    draw_circle(axg, cx, cy, s(PDH_GASKET_ID / 2), lw=LW_MED, color=C_OUT, fill=True, fc='white')
    for i in range(BOLT_N):
        a = np.radians(45 + i * 360.0 / BOLT_N)
        draw_circle(axg, cx + s(BOLT_BC / 2) * np.cos(a), cy + s(BOLT_BC / 2) * np.sin(a), s(BOLT_D / 2), lw=0.7, color=C_OUT, fill=True, fc='white')
    draw_circle(axg, cx, cy, s(PDH_WASHER_OD / 2), lw=LW_MED, color=C_OUT, fill=True, fc=C_GASKT)      # washer, shown nested
    draw_circle(axg, cx, cy, s(PDH_WASHER_ID / 2), lw=LW_MED, color=C_OUT, fill=True, fc='white')
    draw_cl(axg, cx, cy, r * 1.1)
    dia_stack(axg, cx, cy - r, [
        (s(PDH_WASHER_ID), f'{fmt_dia(PDH_WASHER_ID)} WASHER ID'),
        (s(PDH_WASHER_OD), f'{fmt_dia(PDH_WASHER_OD)} WASHER OD (1/16in)'),
        (s(PDH_GASKET_ID), f'{fmt_dia(PDH_GASKET_ID)} GASKET BORE'),
        (s(BOLT_BC),       f'{fmt_dia(BOLT_BC)} B.C. · {BOLT_N}× {fmt_dia(BOLT_D)}'),
        (s(PDH_PLATE_OD),  f'Ø{fmt_stock(PDH_PLATE_OD)} GASKET OD'),
    ], dirn=-1, step=s(15), fs=4.2)
    axg.text(cx, cy - r - 104, 'PANEL C — NEOPRENE GASKET + LIGHT-SEAL WASHER (1:1.2)\ngasket: 3/32in neoprene sheet · washer: 1/16in neoprene sheet (shown nested)\ncut with a knife / punch to a printed template',
             ha='center', fontsize=5, style='italic', color='#333')

    _tol_block(fig, [0.04, 0.125, 0.92, 0.15], [
        f"PCD: {fmt_dia(BOLT_BC)} adapter M6 tap ±0.15 positional (matches the front plates) · tapped holes ⊥ to face 0.1",
        "Surfaces: mating faces Ra 1.6 · bores Ra 3.2 · others Ra 6.3 · break sharp edges 0.3×45°",
        "Finish: black hard-anodize (Al) after machining",
    ])
    tb = fig.add_axes([0.04, 0.02, 0.92, 0.09]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    title_block(tb, "SHEET 5 OF 5", drawing_title="PINHOLE DISC HOLDER — FABRICATION: ADAPTER, LENS BOARD & GASKETS",
                subtitle=f"Wall-frame adapter ({fmt_dia(PDH_ADAPT_OD)} × 1/4in A36) · {fmt_dia(PDH_DISC_OD)} lens board (Copal 0/1/3 hole options) · neoprene gasket + washer",
                scale_note="A 1:2 · B 1:0.9 · C 1:1.2", doc_id="TBS-PDH-05", height=0.82)
    out = os.path.join(DIAGRAMS_DIR, 'pinhole-disc-holder-sheet5.png')
    fig.savefig(out, dpi=DIAGRAM_DPI, bbox_inches='tight', facecolor='white'); plt.close(fig)
    print(f"  → {out}  Done.")


draw_sheet1()
draw_sheet2()
draw_sheet3()
draw_sheet4()
draw_sheet5()
