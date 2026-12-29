#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_walkway_sections.py — LONGITUDINAL sections showing how the corridor↔
pinhole-wall pipes thread BELOW the right walkway (IBC end) as the under-walkway RIBBON.

Companion to the across-width sections: this cut is at 90° to those — an X–Z elevation
looking along +Yd, taken at increasing Yd depths.  The four corridor↔pinhole-wall lines
(P-02→ACC-02, Blue trunk→TAP-01, DV-02 waste→IBC-4, filtered return SV-01→DV-01) run TOGETHER
as a flat RIBBON in the dead space UNDER the right-walkway grate, in the clear channel
BETWEEN the two walkway long beams (above the tray rim).  The sections show the ribbon in-
plane over the tray, its loop UP over the first cantilever, and its drop into the corridor
through the OPEN bay between the cantilever arms (the outer beam is omitted over the corridor,
so there is no beam to cross) — i.e. the vertical clearances the ribbon actually has.

    Sheet 1 — SECTION B-B · near-end ribbon transitions under the RIGHT walkway (X–Z)

Geometry is single-sourced: structure from tbs_constants.py; the ribbon lanes/loop-over
from generate_corridor_water_panel.py (module `cp` — RIBBON_LANE_X, RIBBON_Z,
RIBBON_SUP_YD, ribbon_supports()).

    /usr/bin/python3 src/generators/generate_walkway_sections.py
"""
import math
import os, re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from tbs_title_block import title_block
from tbs_drawing import draw_dim_h, draw_dim_v, leader, draw_notes, draw_pipe_path, fmt_dia, fmt_mm, fmt_num, fmt_shape, fmt_in, fmt_tube
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "models"))
import generate_corridor_water_panel as cp   # ribbon geometry (single source)
import generate_pinhole_water_panel as pw    # P-02/DV-01/SV-01 + ribbon corridor ends (water.skp build)
from tbs_constants import IBC_COL_X, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_RIGHT_X, WALKWAY_RIGHT_W, WALKWAY_LEFT_X, WALKWAY_W, RWK_BEARER_W, RWK_BEARER_XS, RWK_BEARER_Z0, PROC_TRAY_X_R, PROC_TRAY_X_L, PROC_TRAY_RIM, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, PROC_TRAY_SUMP_D, PROC_TRAY_DRAIN_X, PROC_TRAY_FLOOR_Z_LOW, PROC_TRAY_GUTTER_W, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_GUTTER_SLOPE, PROC_TRAY_WELL_DEPTH, PROC_TRAY_SHEET_T, PROC_TRAY_SLOPE, tray_floor_z, tray_sheet_z, tray_rim_top_z, spray_beam_top_z, DIAGRAMS_DIR
from tbs_constants import IBC_FRONT_BAR_D, IBC_FRONT_BAR_X, IBC_Z0_BOT
from tbs_constants import PUMP_PIPE_OD, PVC45_SOCKET, PVC45_STREET, PVC90_SOCKET, RWK_ARM_W, RWK_COVER_RUBBER_T, RWK_COVER_T, RWK_COVER_TAPE_T, RWK_COVER_X, RWK_COVER_YD, RWK_COVER_Z, RWK_ELBOW_POCKETS
from tbs_constants import RWK_ELBOW_POCKET_DEPTH, RWK_HUB_FREE, RWK_HUB_SAND, RWK_HUB_WALL, RWK_OPEN_X, RWK_OPEN_YD, RWK_PIPE_CREST_YDS, RWK_PIPE_FOOT_YDS, RWK_PIPE_Z0, RWK_PIPE_Z1, RWK_RIBBON_TURN_YDS, RWK_UP_YDS
from tbs_constants import RWK_X_UP, RWK_ARM_BOT, RWK_ARM_TOP, IBC_BAR_ZS, IBC_FRONT_BAR_W, SPRAY_BAR_WHEEL_DIA, SPRAY_BAR_BEAM_W, SPRAY_BAR_BEAM_H
from tbs_constants import SPRAY_BAR_TRAY_FLOOR, RWK_AH, IBC_FRAME_RHS, WALKWAY_BRACKET_ARM_T
from tbs_constants import FLOOR_PLATE_T, IBC_FOOT_PLATE, IBC_FOOT_PLATE_D, IBC_FOOT_PLATE_T, IBC_FOOT_BOLT_PCD, IBC_FOOT_BOLT_N, IBC_FOOT_TRAY_GAP, IBC_FRONT_FOOT_DX
from tbs_constants import DIAGRAM_DPI, FONT, BG, C_OUT, C_DIM, C_STEEL, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE

# ── Palette (C_OUT/C_DIM from tbs_constants) ─────────────────────────────────────
C_GHOST = "#9AA0A8"
C_FLOOR = "#E0DDD8"
C_GRATE = "#8C8C94"   # grate deck
C_RUBBER, C_STAINLESS = "#2E2E32", "#C9CCD2"   # pipe cover: strips, plate
C_TRAY  = "#A6B4A6"
C_IBC_B = "#6B4A2E"
C_BLUE  = C_PIPE_FRESH
C_BROWN = C_PIPE_RECYCLE
C_WASTE = C_PIPE_WASTE   # black — DV-01/DV-02 waste → IBC-4 merge line

LBL_BG   = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0)

OD = 21.0
PIPE_WALL = 2.5   # OD21 HDPE wall for draw_pipe_path (parallel-sided pipe + elbow fittings)
CORR_X_LO, CORR_X_HI = 4580, 5480   # E-E corridor-elevation X window (pump column + end-wall ports)

# Right-walkway support (long beams run in Yd → cut as boxes at these X, Z RWK_BEARER_Z0–RWK_ARM_TOP).
BEAM_XS = list(RWK_BEARER_XS)                # (4329, 4523.2) — the 2×1×0.120in inner + outer long beams
BEAM_W  = RWK_BEARER_W                        # 50.8 (2×1×0.120in RHS width)
BEAM_Z_BOT = RWK_BEARER_Z0                    # 89.6 soffit (2×1 tube spans Z89.6–DECK_ZB=115, 25.4 deep)
DECK_ZB = WALKWAY_H - WALKWAY_GRATE_T        # 115
GAPX    = PROC_TRAY_X_R + 12                  # 4641 — under-beam crossing in the tray↔IBC gap

# ── Under-walkway pipe RIBBON (single-sourced from generate_corridor_water_panel `cp`) ──
# Four lanes side-by-side in X (RIBBON_PITCH) in the clear channel BETWEEN the two long beams,
# at Z=cp.RIBBON_Z, the pipe crown a little below the deck underside, under the grate (Z115-130),
# above the tray rim (Z50).  Lane order (from the outer/IBC beam inward) + which line each carries +
# its color, matching the water.skp ribbon_run() lanes.
RIBBON_LANES = [   # (X, color, tag)  — index-matched to cp.RIBBON_LANE_X
    (cp.RIBBON_LANE_X[0], C_BROWN, "P-02 → ACC-02"),
    (cp.RIBBON_LANE_X[1], C_BLUE,  "Blue trunk → TAP-01"),
    (cp.RIBBON_LANE_X[2], C_WASTE, "DV-02 waste → IBC-4"),
    (cp.RIBBON_LANE_X[3], C_BROWN, "SV-01 → DV-01 (filtered)"),
]
RIBBON_Z      = cp.RIBBON_Z            # under the grate, the elbows' hubs just clear of it
RIBBON_PITCH  = round((cp.RIBBON_LANE_X[0] - cp.RIBBON_LANE_X[-1]) / (len(cp.RIBBON_LANE_X) - 1))
BEAM_TUBE = fmt_tube(RWK_BEARER_W, RWK_AH, WALKWAY_BRACKET_ARM_T, mm=False)
CHAN_X0 = BEAM_XS[0] + BEAM_W          # 4369 — inner edge of the channel (inner beam)
CHAN_X1 = BEAM_XS[1]                   # 4534 — outer edge of the channel (outer beam)
# Outer-beam Yd extent: the beam is in TWO runs that stop at the cantilever arms, leaving the
# corridor bay (Yd RWK_UP_YDS[0]+arm .. RWK_UP_YDS[1], ~1097-1266) OPEN — the ribbon lanes cross
# there in the clear (no beam, no notch).
UNDER_BEAM_Z = 65                      # corridor-entry Z where the EXISTING corridor routing picks up (reached
#                                        via the tray-edge slot drop from the ribbon)


def _ribbon_circles(ax, z=None, r=None, z0=12, label=False, fs=5.4):
    """Draw the four ribbon lanes end-on (cross-section circles) at height z (default RIBBON_Z)."""
    z = RIBBON_Z if z is None else z
    r = OD / 2 if r is None else r
    for (xx, col, tag) in RIBBON_LANES:
        ax.add_patch(Circle((xx, z), r, facecolor=col, edgecolor=C_OUT, lw=0.8, zorder=z0))
        ax.add_patch(Circle((xx, z), r * 0.42, facecolor="white", edgecolor=col, lw=0.5, zorder=z0 + 1))


def _bar(ax, p, q, d, z0):
    """A pipe or hub of Ø d from p to q, seen from the side."""
    n = math.dist(p, q)
    ux, uz = (q[0] - p[0]) / n * d / 2, (q[1] - p[1]) / n * d / 2
    ax.add_patch(Polygon([(p[0] - uz, p[1] + ux), (q[0] - uz, q[1] + ux), (q[0] + uz, q[1] - ux), (p[0] + uz, p[1] - ux)], closed=True, fc=C_BROWN, ec=C_OUT, lw=0.8, zorder=z0))


def _lane_profile(ax, px, pz):
    """The filtered line seen from the side at the near arm, drawn at (px, pz): up over it on a street elbow and an elbow, and down again."""
    y0, y1, (b1, b2), (a1, a2), turn = 925, 1262, RWK_PIPE_CREST_YDS, RWK_PIPE_FOOT_YDS, RWK_RIBBON_TURN_YDS[3]
    r45, z0, z1, sup, pocket = math.sqrt(0.5), RWK_PIPE_Z0, RWK_PIPE_Z1, cp.RIBBON_SUP_BAR, RWK_ELBOW_POCKETS[1]

    def at(yd, z):
        return px + yd - y0, pz + z

    def hub(c, u, n, d, z):
        _bar(ax, at(*c), at(c[0] + u[0] * n, c[1] + u[1] * n), d, z)
    ax.text(px + (y1 - y0) / 2, pz + RWK_COVER_Z[1] + 26, "ALONG A LANE — SV-01 → DV-01 stepping over the near arm · 1:1", fontsize=6.2, ha="center", va="bottom", color=C_OUT, fontweight="bold", zorder=13, **FONT)
    _rect(ax, *at(RWK_UP_YDS[0], ARM_ZB), RWK_ARM_W, ARM_ZT - ARM_ZB, C_STEEL, lw=1.0, z0=6, hatch="////")
    _rect(ax, *at(cp.RIBBON_SUP_YD[-1] - sup[0] / 2, cp.RIBBON_SUP_TOPS[-1] - sup[1]), sup[0], sup[1], C_STEEL, lw=0.8, z0=6)
    _rect(ax, *at(y0, DECK_ZB), RWK_OPEN_YD[0] - y0, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=5)
    _rect(ax, *at(RWK_OPEN_YD[1], DECK_ZB + RWK_ELBOW_POCKET_DEPTH), y1 - RWK_OPEN_YD[1], WALKWAY_GRATE_T - RWK_ELBOW_POCKET_DEPTH, C_GRATE, lw=1.0, z0=5)
    _rect(ax, *at(RWK_OPEN_YD[1], DECK_ZB), pocket[1] - RWK_OPEN_YD[1], RWK_ELBOW_POCKET_DEPTH, C_GRATE, lw=1.0, z0=5)
    for a, b in ((RWK_COVER_YD[0], RWK_OPEN_YD[0]), (RWK_OPEN_YD[1], RWK_COVER_YD[1])):
        _rect(ax, *at(a, WALKWAY_H), b - a, RWK_COVER_RUBBER_T, C_RUBBER, lw=0.5, z0=8)
    _rect(ax, *at(RWK_COVER_YD[0], RWK_COVER_Z[0]), RWK_COVER_YD[1] - RWK_COVER_YD[0], RWK_COVER_T, C_STAINLESS, lw=1.0, z0=8, hatch="////")
    for p, q, z in ((y0, a1, z0), (b1, b2, z1), (a2, turn, z0)):
        _bar(ax, at(p, z), at(q, z), PUMP_PIPE_OD, 9)
    for b, a, s in ((b1, a1, 1), (b2, a2, -1)):                                   # s = the way toward the arm's middle
        hub((a, z0), (-s, 0), PVC45_STREET["H1"], PVC45_STREET["M"], 10)
        hub((a, z0), (s * r45, r45), PVC45_STREET["J"], PVC45_STREET["M"], 10)
        hub((b, z1), (s, 0), PVC45_SOCKET["H"], PVC45_SOCKET["M"], 11)
        hub((b, z1), (-s * r45, -r45), PVC45_SOCKET["H"], PVC45_SOCKET["M"], 11)
        for c, d in (((b, z1), PVC45_SOCKET["M"]), ((a, z0), PVC45_STREET["M"])):
            ax.add_patch(Circle(at(*c), d / 2 - 0.4, fc=C_BROWN, ec="none", zorder=11.5))
    hub((turn, z0), (-1, 0), PVC90_SOCKET["H"], PVC90_SOCKET["M"], 10)
    ax.add_patch(Circle(at(turn, z0), PVC90_SOCKET["M"] / 2, fc=C_BROWN, ec=C_OUT, lw=0.8, zorder=10))
    note = dict(fs=5.2, arrow_style="-|>", font=FONT)
    over, under = RWK_COVER_Z[1] + 13, ARM_ZB - 16                                # label heights above the cover and below the arm
    spots = [at(y0 + 12, over), at(y0 + 2, under), at(b2 + 22, under), at(b2 + 95, over)]
    leader(ax, *at(b1, z1 + PVC45_SOCKET["M"] / 3), *spots[0], "45° ELBOW, Spears 417-005", ha="left", va="center", **note)
    leader(ax, *at(a1 - 4, z0 - PVC45_STREET["M"] / 3), *spots[1], "45° STREET ELBOW, Spears 427-005, its plug\ntrimmed about 4mm, glued into the elbow above", ha="left", va="top", **note)
    leader(ax, *at(RWK_UP_YDS[0] + RWK_ARM_W - 8, ARM_ZB), *spots[2], "near arm, 2 × 1in solid bar", ha="left", va="top", **note)
    leader(ax, *at(turn - PVC90_SOCKET["M"] / 2, DECK_ZB + RWK_ELBOW_POCKET_DEPTH - 1), *spots[3], f"{fmt_mm(RWK_ELBOW_POCKET_DEPTH)} pocket over\nthe turning elbow", ha="left", va="center", **note)
    draw_dim_v(ax, px - 5, pz + z0, pz + z1, f"{fmt_mm(round(z1 - z0, 1))} step", fs=5.2, right=False, font=FONT)


# ── Cantilever-zone members (diagram-of-record detail dims, verified against live water.skp) ──
# water.skp restraint = cp.frame() DEEP 4-leg box: FRONT upright X RWK_X_UP; the front foot is shifted +X
# (IBC_FRONT_FOOT_DX) so its left edge clears the tray right edge by IBC_FOOT_TRAY_GAP.
ARM_X0, ARM_X1, ARM_ZB, ARM_ZT = WALKWAY_RIGHT_X, RWK_X_UP, RWK_ARM_BOT, RWK_ARM_TOP   # RWK cantilever arm — clamps to the deep-box upright
UP_X0, UP_X1 = cp.FRONT_X, cp.FRONT_X + cp.S                     # corridor deep-box FRONT upright (2×2 SHS)
SUB_ZT = FLOOR_PLATE_T                                             # floor-anchor sub-plate Z0–7.9 (feet + rails sit on it)
FRAME_Z0 = cp.FRAME_BASE_Z                                         # upright + bottom-rail base Z20.6 (on the foot plate)
_FOOT_CX = cp.FRONT_X + cp.S / 2 + IBC_FRONT_FOOT_DX
FOOT_X0, FOOT_X1 = _FOOT_CX - IBC_FOOT_PLATE / 2, _FOOT_CX + IBC_FOOT_PLATE / 2   # front floor foot, Z7.9–20.6
SUB_X0, SUB_X1 = FOOT_X0, cp.BACK_X + cp.S / 2 + IBC_FOOT_PLATE / 2 + 30          # sub-plate X span (= the 3D)
M12_XS = [_FOOT_CX - IBC_FOOT_BOLT_PCD / 2, _FOOT_CX + IBC_FOOT_BOLT_PCD / 2]   # the foot's bolts (corridor-side tab, beyond the cut)
BRAIL_X0, BRAIL_Z = UP_X1, FRAME_Z0 + cp.S                        # deep-box BOTTOM ring rail (X), Z20.6–71.4 — BRAIL_Z = its top
RAIL_X0, RAIL_X1, RAIL_ZB, RAIL_ZT = IBC_FRONT_BAR_X, IBC_FRONT_BAR_X + IBC_FRONT_BAR_D, IBC_BAR_ZS[0], IBC_BAR_ZS[0] + IBC_FRONT_BAR_W   # lowest front retaining bar (front face 1/4in proud of the upright)


def _rect(ax, x, z, w, h, fc, ec=C_OUT, lw=0.9, hatch=None, z0=5, alpha=1.0, ls="-"):
    ax.add_patch(Rectangle((x, z), w, h, facecolor=fc, edgecolor=ec,
                            linewidth=lw, hatch=hatch, zorder=z0, alpha=alpha, linestyle=ls))


def _tray_cut(ax, x_lo, yd, ghost=False):
    """The RAISED processing-tray pan cut (or, `ghost`, seen beyond the plane) at plan depth `yd`: its support
    (Z0 → pan underside), the 1.5mm pan floor at tray_floor_z, the wash water and the right-end rim standing
    PROC_TRAY_RIM above the local floor — as the 3D (generate_pinhole_water_panel.processing_tray).
    Returns (floor Z, rim-top Z)."""
    fz, rt = tray_floor_z(PROC_TRAY_X_R, yd), tray_rim_top_z(PROC_TRAY_X_R, yd)
    pan_t, rim_t = SPRAY_BAR_TRAY_FLOOR, 4
    xl = max(x_lo, PROC_TRAY_X_L)
    kw = dict(ec=C_GHOST, alpha=0.5, ls="--") if ghost else dict(ec=C_OUT)
    _rect(ax, xl, 0, PROC_TRAY_X_R - xl, fz - pan_t, "#E6E0D2", lw=0.5, hatch=None if ghost else "xx", z0=3, **kw)
    _rect(ax, xl, fz - pan_t, PROC_TRAY_X_R - xl, pan_t, C_TRAY, lw=0.9, z0=4, **kw)
    if not ghost:
        _rect(ax, xl, fz, PROC_TRAY_X_R - rim_t - xl, PROC_TRAY_RIM - 8, "#BFD8EA", ec="none", z0=3, alpha=0.55)
    _rect(ax, PROC_TRAY_X_R - rim_t, fz - pan_t, rim_t, rt - (fz - pan_t), C_TRAY, lw=1.0, z0=5, **kw)
    return fz, rt


def _frame_base(ax, x_hi, z_top):
    """Deep-box frame base in a cut at an upright's Yd: sub-plate on the floor, foot plate on it, upright +
    bottom ring rail standing on the foot, the foot bolts (in the corridor-side tab, beyond the cut)."""
    _rect(ax, SUB_X0, 0, min(SUB_X1, x_hi) - SUB_X0, SUB_ZT, C_STEEL, lw=0.9, z0=8, hatch="////")      # sub-plate
    _rect(ax, FOOT_X0, SUB_ZT, FOOT_X1 - FOOT_X0, IBC_FOOT_PLATE_T, C_STEEL, lw=0.9, z0=8)           # foot plate
    _rect(ax, UP_X0, FRAME_Z0, UP_X1 - UP_X0, z_top - FRAME_Z0, C_STEEL, lw=1.0, z0=6)               # upright
    _rect(ax, BRAIL_X0, FRAME_Z0, x_hi - BRAIL_X0, BRAIL_Z - FRAME_Z0, C_STEEL, lw=0.9, z0=5)        # bottom ring rail
    for mx in M12_XS:                                                     # bolt heads beyond the cut, hidden by the upright/rail
        _rect(ax, mx - 9, FRAME_Z0, 18, 8, "none", ec=C_OUT, lw=0.7, z0=10, ls=(0, (2, 1.5)))



def _crossing_gaps(a, b, obstacles, gap):
    """Scalar gap-intervals along the axis-aligned segment a->b where a (perpendicular)
    obstacle segment crosses its interior — the rear pipe breaks here (plumbing skill)."""
    horiz = a[1] == b[1]
    out = []
    for oa, ob in obstacles:
        if (oa[1] == ob[1]) == horiz:
            continue                                    # parallel runs don't cross
        if horiz:
            hz, (hx0, hx1) = a[1], sorted((a[0], b[0]))
            vx, (vz0, vz1) = oa[0], sorted((oa[1], ob[1]))
            if hx0 < vx < hx1 and vz0 < hz < vz1:
                out.append((vx - gap, vx + gap))
        else:
            vx, (vz0, vz1) = a[0], sorted((a[1], b[1]))
            hz, (hx0, hx1) = oa[1], sorted((oa[0], ob[0]))
            if vz0 < hz < vz1 and hx0 < vx < hx1:
                out.append((hz - gap, hz + gap))
    return out


def _merge_gaps(ivals, slack):
    """Coalesce gap intervals that are closer than *slack* (drops sub-OD visible stubs)."""
    out = []
    for lo, hi in sorted(ivals):
        if out and lo <= out[-1][1] + slack:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def _split_run(pts, obstacles, gap):
    """Break a polyline into contiguous sub-polylines wherever a front obstacle crosses it,
    preserving its real corners (so each sub-run still draws its elbow fittings)."""
    subs, cur = [], [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        horiz = a[1] == b[1]
        s0, s1 = (a[0], b[0]) if horiz else (a[1], b[1])
        lo, hi, fwd = min(s0, s1), max(s0, s1), s1 > s0
        mk = (lambda s: (s, a[1])) if horiz else (lambda s: (a[0], s))
        gaps = _merge_gaps([(max(g0, lo), min(g1, hi)) for g0, g1 in
                            _crossing_gaps(a, b, obstacles, gap) if lo < (g0 + g1) / 2 < hi], OD)
        for g0, g1 in sorted(gaps, reverse=not fwd):
            near, far = (g0, g1) if fwd else (g1, g0)
            cur.append(mk(near))
            if len(cur) >= 2:
                subs.append(cur)
            cur = [mk(far)]
        cur.append(b)
    if len(cur) >= 2:
        subs.append(cur)
    return subs


def _draw_lanes(ax, runs):
    """Draw pipe runs with elbow fittings AND legible over/under crossings: runs are listed
    BACK->FRONT, each rear run breaks flush at every front run's wall (house crossing convention,
    gray->brown->blue layering)."""
    segs = [list(zip(pts[:-1], pts[1:])) for pts, _ in runs]
    for i, (pts, col) in enumerate(runs):
        obstacles = [s for j in range(i + 1, len(runs)) for s in segs[j]]   # higher index = in front
        for sub in _split_run(pts, obstacles, OD / 2):
            draw_pipe_path(ax, [p[0] for p in sub], [p[1] for p in sub], OD, PIPE_WALL,
                           fc=col, ec=C_OUT, bore_fc=col, zorder=8 + 2 * i)


# ── Faithful corridor routing: the REAL 3D pipe paths, projected into the E-E X–Z plane ──────────
# Captured LIVE from the water.skp builders (generate_corridor_water_panel + generate_pinhole_water_panel,
# as the water model builds them) so the section can never drift from the 3D.
# Each 3D waypoint (X,Yd,Z) projects to (X,Z); pure-Yd moves collapse (they're "into the page").
_LAYER = {"#777777": 0, "#8A8A90": 0, C_PIPE_WASTE: 0,                # waste → back
          "#6B4A2E": 1, "#8A6A3E": 1, "#3A6EA5": 1,                     # brown (incl. the filtered line) → middle
          "#2979B8": 2, "#2060A0": 2}                                   # blue → front
_CORRIDOR_COL = {"#6B4A2E": C_BROWN, "#8A6A3E": C_BROWN, "#3A6EA5": C_BROWN,
                 "#2979B8": C_BLUE, "#2060A0": C_BLUE,
                 "#777777": C_WASTE, "#8A8A90": C_WASTE, C_PIPE_WASTE: C_WASTE, "#B8B840": "#B8B840"}


def _project_xz(way):
    """3D (X,Yd,Z) waypoints → X–Z polyline with pure-Yd (into-page) moves collapsed."""
    out = []
    for x, _yd, z in way:
        p = (round(x, 1), round(z, 1))
        if not out or p != out[-1]:
            out.append(p)
    return out


def _capture_corridor_pipes():
    """Run the water.skp pipe builders with a capturing shim and return the corridor runs as
    (name, xz_pts, matplotlib_color), ordered BACK->FRONT (gray, brown, blue) for _draw_lanes."""
    cap, built = [], set()
    orig, split = cp.draw.ruby_pipe_run, cp.fitted                 # draw is shared by cp + pw
    cp.fitted = lambda way: [("run", way)]                         # one entry per line: not cut at its 45° elbows
    # each captured run returns a unique token; only runs whose token reaches the builder's OUTPUT are
    # kept — a builder may construct a run it then drops (e.g. the wall-P-02 suction when P-02 is in the corridor)
    cp.draw.ruby_pipe_run = lambda nm, way, *a, **k: (
        cap.append((nm, [tuple(c for c in p) for p in way], k.get("color"))) or f"#CAP{len(cap) - 1}#")
    try:
        for fn in (lambda: cp.plumbing(),
                   lambda: cp.drains_ports(),
                   lambda: cp.equipment(),
                   pw.tap01_supply, lambda: pw.kit(),
                   pw.skid_row, pw.skid_plumbing, pw.other_equipment):
            try:
                out = fn()
            except Exception:
                continue                                          # a builder we don't need may need SU; skip it
            built.update(int(t) for t in re.findall(r"#CAP(\d+)#", out if isinstance(out, str) else "\n".join(out)))
    finally:
        cp.draw.ruby_pipe_run, cp.fitted = orig, split
    cap = [c for i, c in enumerate(cap) if i in built]
    # IBC tote-top FILL + equalization lines belong to the IBC stack (ghosted here) and the
    # IBC-stacking diagram — they'd only float sparse tags in the upper band, so omit them from
    # the corridor pump-bay elevation.
    SKIP = ("x1 ", "equalization")
    seen, runs = set(), []
    for nm, way, col in cap:
        key = (nm, tuple(way))
        if key in seen or any(s in nm.lower() for s in SKIP):
            continue
        seen.add(key)
        xz = _project_xz(way)
        if len(xz) < 2 or max(p[0] for p in xz) < CORR_X_LO:       # fully off toward the pinhole wall
            continue
        runs.append((nm, xz, col))
    runs.sort(key=lambda r: _LAYER.get(r[2], 1))                   # gray → brown → blue (back → front)
    return runs


def sheet1():
    """SECTION B-B — near-end ribbon transitions under the right walkway (X–Z, looking +Yd)."""
    X_CUT = 62
    X_LO, X_HI = 4185, 4770
    Z_LO, Z_HI = -75, 475   # taller header band so the notes box clears the centered subtitle

    fig = plt.figure(figsize=(13.5, 10.2))
    ax = fig.add_axes([0.07, 0.07, 0.89, 0.86])
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((X_LO + X_HI) / 2, Z_HI - 6,
            "SECTION B-B · NEAR-END RIBBON UNDER THE RIGHT WALKWAY",
            ha="center", va="top", fontsize=11, fontweight="bold", color=C_OUT, **FONT)
    ax.text((X_LO + X_HI) / 2, Z_HI - 34,
            f"X–Z elevation, looking along +Yd at Yd≈{X_CUT} (near the pinhole-wall end of the ribbon) · 1:1",
            ha="center", va="top", fontsize=7.5, color=C_DIM, **FONT)

    # ── Floor ────────────────────────────────────────────────────────────────
    _rect(ax, X_LO, -40, X_HI - X_LO, 40, C_FLOOR, lw=1.0, hatch="////", z0=2)
    ax.text(X_LO + 12, -52, "container floor", fontsize=6, ha="left", va="top", color=C_DIM, **FONT)

    # ── Processing tray near rim (basin behind the plane at Yd80 — ghost) ─────
    tray_fz, rim_top = _tray_cut(ax, X_LO, PROC_TRAY_YD_NEAR, ghost=True)
    ax.text(X_LO + 40, rim_top + 6, f"processing tray — raised pan (behind plane, Yd{PROC_TRAY_YD_NEAR}+)", fontsize=5.8,
            ha="left", va="bottom", color=C_GHOST, **FONT)

    # ── IBC-3 tote (beyond the gap, X≥4674 — cut here, rises out of frame) ────
    _rect(ax, IBC_COL_X, IBC_Z0_BOT, X_HI - IBC_COL_X, Z_HI - Z_LO, C_IBC_B, ec=C_OUT, lw=1.0, z0=6, alpha=0.42)
    ax.text((IBC_COL_X + X_HI) / 2, 330, "IBC-3\n(Brown)\n↑ tote", fontsize=8, ha="center", va="center",
            color="white", fontweight="bold", zorder=8, **FONT)

    # ── RIGHT WALKWAY grate deck + its two Yd-running support beams (cut) ─────
    _rect(ax, WALKWAY_RIGHT_X, DECK_ZB, WALKWAY_RIGHT_W, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=8)
    # grate bar ticks
    xg = WALKWAY_RIGHT_X + 12
    while xg < WALKWAY_RIGHT_X + WALKWAY_RIGHT_W - 6:
        ax.plot([xg, xg], [DECK_ZB + 2, WALKWAY_H - 2], color="#6F6F77", lw=0.5, zorder=9)
        xg += 24
    for bx in BEAM_XS:
        _rect(ax, bx, BEAM_Z_BOT, BEAM_W, DECK_ZB - BEAM_Z_BOT, C_STEEL, lw=0.9, z0=7)
    leader(ax, WALKWAY_RIGHT_X + 150, WALKWAY_H, WALKWAY_RIGHT_X + 150, 200,
           f"RIGHT WALKWAY GRATE DECK",
           color=C_OUT, fs=6.4, ha="center", va="bottom", arrow_style="-|>", font=FONT)
    leader(ax, BEAM_XS[0] + BEAM_W / 2, 97, BEAM_XS[0] + 60, 40,
           f"{BEAM_TUBE} long beam\n(runs in Yd, cut) top Z{DECK_ZB}", color=C_DIM, fs=6, ha="right",
           va="center", arrow_style="-|>", font=FONT)

    # ── Ribbon support cross-brace (welded flat bar butted between the beams; the ribbon rests on it) ──
    _rect(ax, cp.RIBBON_SUP_X[0], cp.RIBBON_SUP_TOP_Z - cp.RIBBON_SUP_BAR[1], cp.RIBBON_SUP_X[1] - cp.RIBBON_SUP_X[0],
          cp.RIBBON_SUP_BAR[1], C_STEEL, lw=0.7, z0=6)
    leader(ax, (CHAN_X0 + CHAN_X1) / 2, cp.RIBBON_SUP_TOP_Z - cp.RIBBON_SUP_BAR[1], (CHAN_X0 + CHAN_X1) / 2 + 70, +60,
           f"ribbon support cross-brace\n(welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat bar — carries the ribbon)",
           color=C_DIM, fs=5.6, ha="right", va="top", arrow_style="-|>", font=FONT)

    # ── The four ribbon lanes IN-PLANE here, in the channel between the beams ──
    # At the near end the lines are still in the ribbon; each drops off-section to its wall feature.
    _ribbon_circles(ax, z=RIBBON_Z, z0=12)
    for (xx, col, tag), lz in zip(RIBBON_LANES, (170, 150, 130, 110)):
        cn = {C_BLUE: "blue", C_BROWN: "brown", C_WASTE: "waste"}[col]
        leader(ax, xx, RIBBON_Z, CHAN_X0 - 60, lz, f"{tag} ({cn})", color=col, fs=5.6,
               ha="right", va="center", arrow_style="-|>", font=FONT)
    ax.text((CHAN_X0 + CHAN_X1) / 2 - 20, RIBBON_Z + 40,
            f"4-lane ribbon\n({fmt_mm(RIBBON_PITCH)} pitch, crown Z{fmt_num(round(RIBBON_Z + OD / 2, 1))})", fontsize=5.4, ha="center", va="bottom",
            color=C_OUT, zorder=13, **FONT)

    # ── Clearance dimensions (the point of the section) ──────────────────────
    # the pipe crown's small gap to the deck underside — a leader, not a dim (label rule 7).
    leader(ax, CHAN_X1 - 6, (RIBBON_Z + OD / 2 + DECK_ZB) / 2, CHAN_X1, 175,
           f"pipe crown {fmt_mm(round(DECK_ZB - RIBBON_Z - OD / 2, 1))} under\ndeck underside (Z{fmt_num(DECK_ZB)})", color=C_DIM, fs=5.4,
           ha="left", va="center", arrow_style="-|>", font=FONT)
    draw_dim_v(ax, X_HI - 97, 0, WALKWAY_H, f"{fmt_mm(WALKWAY_H)}", fs=5.6, font=FONT)
    draw_dim_v(ax, PROC_TRAY_X_R, rim_top, BEAM_Z_BOT, f"≈{fmt_mm(math.floor(BEAM_Z_BOT - rim_top))}", fs=5.4, font=FONT)
    draw_dim_h(ax, PROC_TRAY_X_R+3, IBC_COL_X, 20, f"{fmt_mm(IBC_COL_X - PROC_TRAY_X_R)}", fs=5.4,
               above=False, font=FONT)

    # ── Notes ────────────────────────────────────────────────────────────────
    notes = [
        "SECTION B-B NOTES",
        "1. X–Z elevation looking +Yd near the pinhole-wall END of the ribbon (Yd≈62), where the four corridor↔pinhole-wall lines run TOGETHER as a flat ribbon under the right-walkway grate.",
        f"2. The four lanes ({fmt_mm(RIBBON_PITCH)} pitch, pipe crown {fmt_mm(round(DECK_ZB - cp.RIBBON_Z - PUMP_PIPE_OD / 2, 1))} under the deck underside Z{fmt_num(DECK_ZB)}, so the elbows' hubs clear the grating) sit in the clear channel BETWEEN the two {BEAM_TUBE} long beams (≈X{fmt_num(round(CHAN_X0))}–{fmt_num(round(CHAN_X1))}), above the tray rim (Z{fmt_num(rim_top)} at the near rim — the pan is raised), tucked under the grate.",
        f"3. A welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat-bar cross-brace butted between the beams (top Z{fmt_num(cp.RIBBON_SUP_TOP_Z)} = the pipe soffit) carries the ribbon at each support station; the bar at Yd{cp.RIBBON_SUP_YD[-1]} is {fmt_mm(round(cp.RIBBON_SUP_TOPS[-1] - cp.RIBBON_SUP_TOP_Z, 1))} higher (top Z{fmt_num(cp.RIBBON_SUP_TOPS[-1])}).",
        "4. Lane order (outer → inner): brown P-02 → ACC-02, blue trunk → TAP-01, gray DV-02 waste → IBC-4, brown SV-01 → DV-01 filtered return.",
        "5. Off-section (−Yd) each lane turns up the pinhole wall to its skid connection: ACC-02, TAP-01 + the spray valves, DV-02, SV-01. Sand 0.7mm off the side of the blue trunk's elbow, where it touches the end beam.",
    ]
    draw_notes(ax, notes, X_LO + 8, Z_HI - 60, 6.6, fs=6.2,
               font=FONT, width=225, wrap=72, border_color=C_DIM, border_lw=0.7)

    title_block(ax, "SHEET 1 OF 6",
                drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — B-B NEAR-END RIBBON")

    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet1.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway section B-B (near-end ribbon) → {out}")


def sheet2():
    """SECTION C-C — midway between the pinhole wall and the corridor (Yd≈450), X–Z, looking +Yd.

    The SAME cut as B-B, moved to mid-tray depth, at a ribbon support station (Yd450).  The
    four ribbon lanes run IN-PLANE here (four cross-section circles in the channel between the
    walkway long beams, the crown just below the deck underside — above the tray/wash water, under the grate), carried by a
    welded cross-brace.  Confirms the sanctioned routing: the ribbon passes ABOVE the tray,
    under the grate, clear of the print/water — it never sits in the basin.
    """
    from tbs_constants import PROC_TRAY_X_R as TXR
    Y_CUT = 450   # on a ribbon support station (cp.RIBBON_SUP_YD)
    X_LO, X_HI = 4185, 4770
    Z_LO, Z_HI = -75, 475   # taller header band so the notes box clears the centered subtitle

    fig = plt.figure(figsize=(13.5, 10.2))
    ax = fig.add_axes([0.07, 0.07, 0.89, 0.86])
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text((X_LO + X_HI) / 2, Z_HI - 6,
            "SECTION C-C · MIDWAY (PINHOLE WALL ↔ CORRIDOR)",
            ha="center", va="top", fontsize=11, fontweight="bold", color=C_OUT, **FONT)
    ax.text((X_LO + X_HI) / 2, Z_HI - 34,
            f"X–Z elevation, looking along +Yd at Yd≈{Y_CUT} (mid-tray, halfway to the corridor) · 1:1",
            ha="center", va="top", fontsize=7.5, color=C_DIM, **FONT)

    # floor
    _rect(ax, X_LO, -40, X_HI - X_LO, 40, C_FLOOR, lw=1.0, hatch="////", z0=2)
    ax.text(X_LO + 12, -52, "container floor", fontsize=6, ha="left", va="top", color=C_DIM, **FONT)

    # processing tray — CUT here (basin floor + wash water + right end wall)
    tray_fz, rim_top = _tray_cut(ax, X_LO, Y_CUT)
    ax.text(X_LO + 250, tray_fz + 10, "processing tray  (raised pan CUT here, wash water)", fontsize=6,
            ha="left", va="center", color="#3C5A6E", **FONT)

    # right walkway grate deck + support beams (overhead, same as B-B)
    _rect(ax, WALKWAY_RIGHT_X, DECK_ZB, WALKWAY_RIGHT_W, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=8)
    xg = WALKWAY_RIGHT_X + 12
    while xg < WALKWAY_RIGHT_X + WALKWAY_RIGHT_W - 6:
        ax.plot([xg, xg], [DECK_ZB + 2, WALKWAY_H - 2], color="#6F6F77", lw=0.5, zorder=9)
        xg += 24
    for bx in BEAM_XS:
        _rect(ax, bx, BEAM_Z_BOT, BEAM_W, DECK_ZB - BEAM_Z_BOT, C_STEEL, lw=0.9, z0=7)
    leader(ax, WALKWAY_RIGHT_X + 150, WALKWAY_H, WALKWAY_RIGHT_X + 150, 200,
           f"RIGHT WALKWAY GRATE DECK",
           color=C_OUT, fs=6.4, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # IBC-3 tote (beyond the gap)
    _rect(ax, IBC_COL_X, IBC_Z0_BOT, X_HI - IBC_COL_X, Z_HI - Z_LO, C_IBC_B, ec=C_OUT, lw=1.0, z0=6, alpha=0.42)
    ax.text((IBC_COL_X + X_HI) / 2, 330, "IBC-3\n(Brown)\n↑ tote", fontsize=8, ha="center", va="center",
            color="white", fontweight="bold", zorder=8, **FONT)

    # ── Ribbon support cross-brace (welded flat bar butted between the beams; the ribbon rests on it — this cut is on a station) ──
    _rect(ax, cp.RIBBON_SUP_X[0], cp.RIBBON_SUP_TOP_Z - cp.RIBBON_SUP_BAR[1], cp.RIBBON_SUP_X[1] - cp.RIBBON_SUP_X[0],
          cp.RIBBON_SUP_BAR[1], C_STEEL, lw=0.7, z0=6)
    leader(ax, (CHAN_X0 + CHAN_X1) / 2, cp.RIBBON_SUP_TOP_Z - cp.RIBBON_SUP_BAR[1], (CHAN_X0 + CHAN_X1) / 2 + 70, +60,
           f"ribbon support cross-brace\n(welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat bar — carries the ribbon)",
           color=C_DIM, fs=5.6, ha="right", va="top", arrow_style="-|>", font=FONT)

    # ── The four ribbon lanes IN-PLANE here (they run the length under the grate) ──
    _ribbon_circles(ax, z=RIBBON_Z, z0=12)
    # Labels pulled LEFT into the clear zone above the tray, never over the IBC-3 tote.
    for (xx, col, tag), lz in zip(RIBBON_LANES, (170, 150, 130, 110)):
        cn = {C_BLUE: "blue", C_BROWN: "brown", C_WASTE: "waste"}[col]
        leader(ax, xx, RIBBON_Z, CHAN_X0 - 60, lz, f"{tag} ({cn})", color=col, fs=5.6,
               ha="right", va="center", arrow_style="-|>", font=FONT)
    ax.text((CHAN_X0 + CHAN_X1) / 2 - 20, RIBBON_Z + 40,
            f"4-lane ribbon\n({fmt_mm(RIBBON_PITCH)} pitch, crown Z{fmt_num(round(RIBBON_Z + OD / 2, 1))})", fontsize=5.4, ha="center", va="bottom",
            color=C_OUT, zorder=13, **FONT)

    # the pipe crown's small gap to the deck underside — a leader, not a dim (label rule 7).
    leader(ax, CHAN_X1 - 6, (RIBBON_Z + OD / 2 + DECK_ZB) / 2, CHAN_X1, 175,
           f"pipe crown {fmt_mm(round(DECK_ZB - RIBBON_Z - OD / 2, 1))} under\ndeck underside (Z{fmt_num(DECK_ZB)})", color=C_DIM, fs=5.4,
           ha="left", va="center", arrow_style="-|>", font=FONT)
    draw_dim_v(ax, PROC_TRAY_X_R, rim_top, BEAM_Z_BOT, f"≈{fmt_mm(math.floor(BEAM_Z_BOT - rim_top))}", fs=5.4, font=FONT)
    draw_dim_v(ax, X_HI - 97, 0, WALKWAY_H, f"{fmt_mm(WALKWAY_H)}", fs=5.6, font=FONT)
    draw_dim_h(ax, TXR+3, IBC_COL_X, 20, f"{fmt_mm(IBC_COL_X - TXR)}", fs=5.4, above=False, font=FONT)

    notes = [
        "SECTION C-C NOTES",
        "1. SAME cut as B-B (X–Z, looking +Yd), moved to mid-depth (Yd≈450), halfway between the pinhole wall and the plumbing corridor, at a ribbon support station.",
        "2. Here the plane is INSIDE the processing tray — the basin + wash water are cut; the walkway deck spans over the tray.",
        f"3. The four ribbon lanes (crown Z{fmt_num(round(cp.RIBBON_Z + PUMP_PIPE_OD / 2, 1))}, {fmt_mm(RIBBON_PITCH)} pitch) run IN-PLANE here, in channel BETWEEN the long beams (≈X{fmt_num(round(CHAN_X0))}–{fmt_num(round(CHAN_X1))}) — a SANCTIONED pass ABOVE the tray rim, under the grate, clear of the print/water.",
        f"4. A welded {cp.RIBBON_SUP_BAR[0]}×{cp.RIBBON_SUP_BAR[1]} flat-bar cross-brace (top Z{fmt_num(cp.RIBBON_SUP_TOP_Z)}) carries the ribbon at this station — the lanes rest on it.  The lanes read as RUNS the length of B-B → C-C → D-D.",
    ]
    draw_notes(ax, notes, X_LO + 8, Z_HI - 66, 6.6, fs=6.2,
               font=FONT, width=225, wrap=72, border_color=C_DIM, border_lw=0.7)

    title_block(ax, "SHEET 2 OF 6",
                drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — C-C MIDWAY")

    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet2.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway section C-C (midway) → {out}")


def sheet3():
    """SECTION D-D — through the NEAR cantilever (Yd≈1066), X–Z looking +Yd.

    Cut through the near cantilever arm + IBC corridor upright + floor foot, to read the
    AVAILABLE SPACE the corridor pipes have: the clear zone above the walkway deck up to
    the IBC ring rail.  The corridor pipe lanes (Yd1101-1241) sit just beyond this plane
    and are ghosted at their heights so the used-vs-free space is legible.
    """
    X_LO, X_HI = 4245, 4880
    Z_LO, Z_HI = -80, 720

    fig = plt.figure(figsize=(12.5, 12.5))
    ax = fig.add_axes([0.07, 0.06, 0.89, 0.87])
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")

    # Here the deep-box uprights + IBC ghost rise to the top of the drawing area, so an
    # in-axes title (at Z_HI) would be overlapped by the geometry. Place title/subtitle in
    # the figure margin ABOVE the axes instead (axes top = 0.06 + 0.87 = 0.93).
    _tcx = 0.07 + 0.89 / 2   # horizontal center of the axes in figure coords
    fig.text(_tcx, 0.972, "SECTION D-D · THROUGH THE NEAR CANTILEVER",
             ha="center", va="top", fontsize=11, fontweight="bold", color=C_OUT, **FONT)
    fig.text(_tcx, 0.945, "X–Z elevation, looking along +Yd at Yd≈1066 (near cantilever arm / IBC upright) · 1:1",
             ha="center", va="top", fontsize=7.5, color=C_DIM, **FONT)

    # floor
    _rect(ax, X_LO, -40, X_HI - X_LO, 40, C_FLOOR, lw=1.0, hatch="////", z0=2)

    # processing tray — CUT here (Yd1066 is inside the tray Yd80-2280): basin floor + wash water + RIGHT-END RIM
    tray_fz, rim_top = _tray_cut(ax, X_LO, 1066)                                            # raised pan + RIGHT-END RIM (inner face of X4629)
    leader(ax, PROC_TRAY_X_R - 2, tray_fz + 10, PROC_TRAY_X_R - 25, -58,
           f"processing tray right-end rim (raised pan, floor Z{fmt_num(round(tray_fz, 1))})", color="#3C5A6E",
           fs=5.8, ha="right", va="center", arrow_style="-|>", font=FONT)

    # IBC-3 tote (behind this plane, Yd≤1046) — ghost
    _rect(ax, IBC_COL_X, IBC_Z0_BOT, X_HI - IBC_COL_X, Z_HI - Z_LO, C_IBC_B, ec=C_GHOST, lw=0.9, z0=1, alpha=0.10, ls="--")
    ax.text((IBC_COL_X + X_HI) / 2, 660, "IBC-3 tote", fontsize=6, ha="center",
            va="center", color=C_GHOST, zorder=2, **FONT)

    # ── AVAILABLE ROUTING SPACE — the corridor volume PAST the front upright, above the bottom rail ──
    _rect(ax, UP_X1, BRAIL_Z, X_HI - UP_X1, RAIL_ZB - BRAIL_Z, "#DCEFDD",
          ec="#6FAF72", lw=0.8, z0=3, alpha=0.5, ls=(0, (4, 2)))
    ax.text((UP_X1 + X_HI) / 2, 340, f"AVAILABLE ROUTING\nSPACE (corridor,\nX{fmt_num(UP_X1)}→{fmt_num(cp.BACK_X)} between\nthe frame uprights)",
            fontsize=6.0, ha="center", va="center", color="#3C7A40", fontweight="bold", zorder=4, **FONT)

    # ── Walkway support (cantilever arm + long bearers) + grate deck ─────────
    _rect(ax, ARM_X0, ARM_ZB, ARM_X1 - ARM_X0, ARM_ZT - ARM_ZB, C_STEEL, lw=1.0, z0=6)     # cantilever arm
    for bx in BEAM_XS:                                                                      # long bearers (Yd-running, cut)
        _rect(ax, bx, BEAM_Z_BOT, BEAM_W, DECK_ZB - BEAM_Z_BOT, C_STEEL, ec="#3A3A40", lw=1.0, z0=6, hatch="\\\\\\\\")
    right = WALKWAY_RIGHT_X + WALKWAY_RIGHT_W
    for a, b in ((WALKWAY_RIGHT_X, RWK_OPEN_X[0]), (RWK_OPEN_X[1], right)):      # deck, each side of the pipe opening
        _rect(ax, a, DECK_ZB, b - a, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=7)
        _rect(ax, a, WALKWAY_H, min(b, RWK_COVER_X[1]) - a, RWK_COVER_RUBBER_T, C_RUBBER, lw=0.5, z0=8)
    _rect(ax, RWK_COVER_X[0], RWK_COVER_Z[0], RWK_COVER_X[1] - RWK_COVER_X[0], RWK_COVER_T, C_STAINLESS, lw=1.0, z0=8, hatch="////")
    leader(ax, 4500, ARM_ZB, 4358, 66,
           f"walkway support: cantilever arm\n+ long bearers (hatched), tops Z{fmt_num(ARM_ZT)}, {fmt_in(RWK_AH)} deep\n[arm clamps to the deep-box upright X{fmt_num(UP_X0)}]",
           color="#3A3A40", fs=5.2, ha="left", va="top", arrow_style="-|>", font=FONT)
    leader(ax, WALKWAY_RIGHT_X + 30, WALKWAY_H, 4200, 185, "right walkway grate deck",
           color=C_OUT, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)

    # ── Deep-box FRONT upright + front foot (extends UNDER the tray) + M12 + bottom rail + retaining bar ──
    _frame_base(ax, X_HI, Z_HI - Z_LO)
    _rect(ax, RAIL_X0, RAIL_ZB, RAIL_X1 - RAIL_X0, RAIL_ZT - RAIL_ZB, C_STEEL, lw=0.9, z0=7)  # retaining bar Z560
    leader(ax, (UP_X0 + UP_X1) / 2, 500, UP_X1 + 22, 540, f"corridor deep-box FRONT upright\n({fmt_in(IBC_FRAME_RHS)[:-2]}×{fmt_in(IBC_FRAME_RHS)} SHS, X{fmt_num(UP_X0)})",
           color=C_DIM, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, FOOT_X1 - 45, SUB_ZT + IBC_FOOT_PLATE_T / 2, UP_X1 + 10, 190,
           f"front floor foot {fmt_in(IBC_FOOT_PLATE)} × {fmt_in(IBC_FOOT_PLATE_D)} × {fmt_in(IBC_FOOT_PLATE_T)}\n(on the sub-plate, top Z{fmt_num(FRAME_Z0)}); left edge\n{fmt_mm(IBC_FOOT_TRAY_GAP)} clear of the tray;\n{IBC_FOOT_BOLT_N}× M12 beyond the cut (dashed)",
           color="#B03030", fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0, 0))
    leader(ax, FOOT_X1 + 6, SUB_ZT / 2, UP_X1 + 25, 125,
           f"floor-anchor sub-plate {fmt_in(SUB_ZT)}\n(Z0–{fmt_num(SUB_ZT)}), corridor only (FA1)",
           color=C_DIM, fs=5.2, ha="left", va="center", arrow_style="-|>", font=FONT, relpos=(0.5, 0))
    ax.text(X_HI - 45, (FRAME_Z0 + BRAIL_Z) / 2, f"bottom ring rail\n(Z{fmt_num(FRAME_Z0)}–{fmt_num(BRAIL_Z)})",
            fontsize=5.6, ha="center", va="center", color=C_OUT, zorder=12, **FONT)
    leader(ax, (RAIL_X0 + RAIL_X1) / 2, RAIL_ZT, RAIL_X1 + 45, RAIL_ZT + 40,
           f"retaining bar Z{RAIL_ZB}–{RAIL_ZT}", color=C_DIM, fs=6, ha="left", va="center",
           arrow_style="-|>", font=FONT)

    # ── The four lanes step over the arm inside the deck's depth, under the cover ──
    _ribbon_circles(ax, z=RWK_PIPE_Z1, z0=12)
    leader(ax, RWK_BEARER_XS[1], RWK_COVER_Z[1], CHAN_X1 + 30, 215, f"PIPE COVER, {fmt_in(RWK_COVER_T)} 304 stainless\non {fmt_in(RWK_COVER_RUBBER_T)} rubber, grip tape on top",
           color=C_OUT, fs=5.6, ha="left", va="bottom", arrow_style="-|>", font=FONT)
    for (xx, col, tag), lz in zip(RIBBON_LANES, (278, 254, 230, 206)):
        cn = {C_BLUE: "blue", C_BROWN: "brown", C_WASTE: "waste"}[col]
        leader(ax, xx, RWK_PIPE_Z1, CHAN_X0 + 30, lz, f"{tag} ({cn})", color=col, fs=5.4,
               ha="right", va="center", arrow_style="-|>", font=FONT, relpos=(1, 0.5))
    cover_top = RWK_COVER_Z[1] + RWK_COVER_TAPE_T
    draw_dim_v(ax, CHAN_X1 + 60, WALKWAY_H, cover_top, "", fs=5.2, right=True, font=FONT)
    ax.text(CHAN_X1 + 68, (WALKWAY_H + cover_top) / 2, f"{fmt_mm(round(cover_top - WALKWAY_H, 1))}\nover the deck",
            fontsize=5.2, ha="left", va="center", color=C_DIM, zorder=13, **FONT)
    ax.text((UP_X1 + X_HI) / 2 - 20, 245, "(past the arm the lanes turn\ninto the corridor through the\nOPEN bay, no outer beam\nbetween the arms — in-plane\nin E-E)",
            fontsize=5.0, ha="center", va="center", color=C_DIM, zorder=10, **FONT)
    _lane_profile(ax, X_LO + 22, 244)

    # ── Dimensions ───────────────────────────────────────────────────────────
    draw_dim_v(ax, X_HI - 34, BRAIL_Z, RAIL_ZB, f"{fmt_mm(RAIL_ZB - BRAIL_Z)}\n(rail→rail)", fs=5.4, right=True, font=FONT)
    draw_dim_v(ax, ARM_X0 - 22, 0, ARM_ZT, f"{fmt_mm(ARM_ZT)}\nto arm top", fs=5.4, font=FONT)
    draw_dim_h(ax, PROC_TRAY_X_R, UP_X0, 40, f"{fmt_mm(UP_X0 - PROC_TRAY_X_R)} gap\n(rim→upright)", fs=5.2, above=True, font=FONT)

    notes = [
        "SECTION D-D NOTES  (frame = water.skp deep-box cp.frame())",
        f"1. X–Z cut through the NEAR cantilever (Yd≈1066).  The corridor restraint is the DEEP 4-leg box: FRONT upright X{fmt_num(UP_X0)}, front foot X{fmt_num(FOOT_X0)}–{fmt_num(FOOT_X1)} (Z{fmt_num(SUB_ZT)}–{fmt_num(FRAME_Z0)}) on the {fmt_in(SUB_ZT)} floor-anchor sub-plate, its left edge {fmt_mm(IBC_FOOT_TRAY_GAP)} clear of the tray; the upright and bottom ring rail stand on the foot at Z{fmt_num(FRAME_Z0)}.",
        f"2. The four lanes STEP OVER the arm here, inside the deck's depth. Each step is a 45° street elbow glued straight into a 45° elbow (both Spears): from Z{fmt_num(RWK_PIPE_Z0)} at Yd{fmt_num(round(RWK_PIPE_FOOT_YDS[0]))} to Z{fmt_num(round(RWK_PIPE_Z1, 1))} at Yd{RWK_PIPE_CREST_YDS[0]}. Over the arm (top Z{fmt_num(ARM_ZT)}) the pipe tops end {fmt_mm(round(WALKWAY_H - RWK_PIPE_Z1 - PUMP_PIPE_OD / 2, 1))} under the deck top and the elbows {fmt_mm(round(RWK_PIPE_Z1 + PVC45_SOCKET['M'] / 2 - WALKWAY_H, 1))} above it, under the cover (walkway Sheet 9, DETAIL H).",
        f"3. SV-01 and DV-02's waste pipe step down again past the arm (Yd{RWK_PIPE_CREST_YDS[1]}–{fmt_num(round(RWK_PIPE_FOOT_YDS[1]))}); P-02 and the blue trunk stay level into the corridor. No pipe threads the tray-rim↔upright gap at this plane.",
        f"4. Past the arm the lanes turn into the corridor at Yd{', '.join(fmt_num(round(q)) for q in RWK_RIBBON_TURN_YDS)} (from the corridor side inward), through the OPEN bay (Yd~1097–1266): the outer beam is omitted between the two cantilever arms, so there is no beam to cross — in-plane in E-E. The first two rest on rubber on the deck seat.",
        f"5. STATUS: (a) front foot + sub-plate clear the tray; (b) RWK cantilever arm reconciled to the deep-box upright (X{fmt_num(UP_X0)}); (c) the pipes pass {fmt_mm(round(RWK_PIPE_Z1 - PUMP_PIPE_OD / 2 - ARM_ZT, 1))} over the arm top; (d) the ribbon (soffit Z{fmt_num(cp.RIBBON_SUP_TOP_Z)}) clears the spray-beam top (≤Z{fmt_num(spray_beam_top_z(0, PROC_TRAY_YD_FAR))}) by ≥{fmt_mm(math.floor(cp.RIBBON_SUP_TOP_Z - spray_beam_top_z(0, PROC_TRAY_YD_FAR)))}.",
        f"6. FIT: the maker allows the hubs ±1/16in and the lengths ±1/32in. Pick the smallest hubs; one over {fmt_dia(RWK_HUB_FREE)} is sanded flat on top, at most {fmt_mm(round(RWK_HUB_SAND, 1))} ({fmt_mm(round(RWK_HUB_WALL, 1))} of wall stays), until the cover lies free of it. Trim each street elbow's plug until the lower pipe lies on its support bar.",
    ]
    draw_notes(ax, notes, X_LO + 8, Z_HI - 20, 7.6, fs=6.2,
               font=FONT, width=285, wrap=72, border_color=C_DIM, border_lw=0.7)

    title_block(ax, "SHEET 3 OF 6",
                drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — D-D NEAR CANTILEVER")

    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet3.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway section D-D (near cantilever) → {out}")


def _clean_name(nm):
    """Tidy a captured 3D pipe name for the legend."""
    nm = nm.replace(" (off-panel)", "").replace(" entry", "").replace(" (in)", " IN")
    nm = nm.replace(" -> ", " → ").replace("(single filtered line)", "(filtered)")
    return nm.strip()


def sheet4():
    """CORRIDOR PLUMBING ELEVATION E-E — the REAL 3D corridor routing (every pipe in the pump-column
    bay) projected into the X–Z plane, looking +Yd.  Paths are captured LIVE from the water.skp
    builders, so the elevation can never drift from the 3D model; pure-Yd (into-page) moves collapse."""
    X_LO, X_HI = CORR_X_LO, CORR_X_HI
    runs = _capture_corridor_pipes()                                     # REAL 3D paths, projected (captured live)
    _zmax = max(p[1] for _n, xz, _c in runs for p in xz)
    Z_LO, Z_HI = -60, _zmax + 110      # floor hatch at −40..0; top margin above the tallest riser (the title block sits in its own full-width strip below, not reserved inside the drawing)
    fig = plt.figure(figsize=(16.5, 12.0))
    ax = fig.add_axes([0.035, 0.11, 0.60, 0.84])     # drawing on the left; legend/notes in the right margin; a full-width title-block strip spans below both
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI); ax.set_ylim(Z_LO, Z_HI); ax.set_aspect("equal"); ax.axis("off")
    fig.text(0.035, 0.975, "ELEVATION E-E · CORRIDOR PLUMBING (pump-column bay)",
             ha="left", va="top", fontsize=13, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.035, 0.955, "X–Z projection looking +Yd · every real corridor run, captured from the 3D model · 1:1",
             ha="left", va="top", fontsize=8, color=C_DIM, **FONT)

    # ── structural context ──
    _rect(ax, X_LO, -40, X_HI - X_LO, 40, C_FLOOR, lw=1.0, hatch="////", z0=2)                 # floor
    _rect(ax, X_LO, DECK_ZB, PROC_TRAY_X_R - X_LO, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=3)      # walkway deck edge (−X)
    _BASE, _RHS = cp.FRAME_BASE_Z, cp.ov.IBC_FRAME_RHS
    _FRW, _FRH = cp.ov.IBC_FRONT_RAIL_W, cp.ov.IBC_FRONT_RAIL_H
    _rect(ax, cp.FRONT_RAIL_CX - _FRW / 2, _BASE, _FRW, _FRH, C_STEEL, lw=0.9, z0=4)            # front bottom Yd-rail
    _rect(ax, cp.BACK_X, _BASE, _RHS, _RHS, C_STEEL, lw=0.9, z0=4)                              # back bottom Yd-rail (top Z70.8)
    # frame uprights + rear panel + pump-column envelope, ghosted (just outside / behind the pipes)
    for ux in (UP_X0, cp.BACK_X):
        _rect(ax, ux, _BASE, _RHS, Z_HI - 120 - _BASE, C_GHOST, ec=C_GHOST, lw=0.8, z0=1, alpha=0.14, ls="--")
    _ghost_top = Z_HI - 110
    _rect(ax, cp.BACK_X, _BASE, 18, _ghost_top - _BASE, C_GHOST, ec="none", z0=1, alpha=0.08)   # rear panel ply
    _rect(ax, 4934, _BASE, 100, _ghost_top - _BASE, C_GHOST, ec=C_GHOST, lw=0.8, z0=1, alpha=0.10, ls="--")  # pump column (P-01/02/05/03 + ACC)
    ax.text(UP_X0 - 4, _ghost_top, "front\nupright", fontsize=4.8, ha="right", va="top", color=C_GHOST, **FONT)
    ax.text(cp.BACK_X + 60, _ghost_top - 40, "back\nupright +\nrear panel", fontsize=4.8, ha="left", va="top", color=C_GHOST, **FONT)

    # ── the REAL corridor pipe routing, projected from the 3D (captured live) ──
    _draw_lanes(ax, [(xz, _CORRIDOR_COL.get(col, C_DIM)) for _nm, xz, col in runs])
    # pumps + ACC-01 drawn solid: each one's IN/OUT ports sit at opposite Yd on the same Z, so in this
    # projection the suction and discharge runs meet at a point that only reads as the unit
    for key, zb in cp.PSTACK.items():
        _rect(ax, cp.PXC - cp.PVB_R, zb, 2 * cp.PVB_R, cp.PVB_H + cp.PCAP_H, "#E0D0C0", ec="#806040", lw=0.9, z0=50)
        ax.text(cp.PXC, zb + (cp.PVB_H + cp.PCAP_H) / 2, {"P-04": "P-02"}.get(key, key),
                fontsize=5.0, ha="center", va="center", color=C_OUT, fontweight="bold", zorder=51, **FONT)
    _rect(ax, cp.PXC - cp.ACC_R, cp.ACC_Z0, 2 * cp.ACC_R, 200, "#5A9ACC", ec="#2C5C8A", lw=0.9, z0=50)
    ax.text(cp.PXC, cp.ACC_Z0 + 100, "ACC-01", fontsize=5.0, ha="center", va="center", color=C_OUT,
            fontweight="bold", zorder=51, **FONT)

    # number runs in LEGEND order (blue → brown → gray) so both the tags and the legend read 1..N
    order = {C_BLUE: 0, C_BROWN: 1, C_WASTE: 2}
    leg = sorted(range(len(runs)), key=lambda j: (order.get(_CORRIDOR_COL.get(runs[j][2], C_DIM), 3), j))
    numof = {j: k + 1 for k, j in enumerate(leg)}

    # numbered callouts: anchor each tag at the MIDPOINT of its run's longest in-window segment
    # (its most prominent length), falling back to shorter segments if that collides with a placed tag
    placed = []
    for j, (nm, xz, col) in enumerate(runs):
        segs = sorted(zip(xz[:-1], xz[1:]),
                      key=lambda s: -((s[0][0] - s[1][0]) ** 2 + (s[0][1] - s[1][1]) ** 2))
        mids = []
        for a, b in segs:                                   # each segment CLIPPED to the window, then its midpoint
            lo, hi = max(min(a[0], b[0]), X_LO + 14), min(max(a[0], b[0]), X_HI - 14)
            if lo > hi:
                continue
            if abs(b[0] - a[0]) < 1e-6:
                mids.append((a[0], (a[1] + b[1]) / 2))
            else:
                xm = (lo + hi) / 2
                mids.append((xm, a[1] + (b[1] - a[1]) * (xm - a[0]) / (b[0] - a[0])))
        mids = mids or [xz[len(xz) // 2]]
        anchor = next((m for m in mids if all((m[0] - q[0]) ** 2 + (m[1] - q[1]) ** 2 > 30 ** 2 for q in placed)), mids[0])
        placed.append(anchor)
        ax.text(anchor[0], anchor[1], str(numof[j]), fontsize=5.0, ha="center", va="center", zorder=100,
                color="white", fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.16", fc=_CORRIDOR_COL.get(col, C_DIM), ec="white", lw=0.5), **FONT)

    # ── legend (right margin): numbered 1..N, grouped by color/system ──
    lx = 0.555
    fig.text(lx, 0.93, "CORRIDOR RUNS (→ pump column / end wall)", fontsize=8.5,
             fontweight="bold", color=C_OUT, **FONT)
    y = 0.905
    for j in leg:
        nm, xz, col = runs[j]
        mc = _CORRIDOR_COL.get(col, C_DIM)
        fig.text(lx, y, "●", fontsize=8, color=mc, va="center", **FONT)
        fig.text(lx + 0.016, y, f"{numof[j]}. {_clean_name(nm)}", fontsize=6.3, color=C_OUT, va="center", **FONT)
        y -= 0.0185
    y -= 0.010
    for line in [
        "HOW TO READ THIS SHEET",
        "• X–Z projection looking +Yd: a run going INTO the page (a pure-Yd",
        "  move, e.g. a riser stepping to its port lane) collapses to a point,",
        "  so a vertical here is a real Z rise and a horizontal a real X run.",
        "• Crossings read as over/unders (rear pipe breaks at the front wall);",
        "  blue in front, then brown, then black waste — a drawing convention,",
        "  NOT a depth statement (true depth is the Yd the projection drops).",
        "• Captured live from the water.skp builders — this elevation tracks",
        "  the 3D model automatically and cannot drift from it.",
        "• Pumps + ACC-01 are drawn solid: a unit's IN and OUT ports sit at",
        "  opposite Yd on the same Z, so its two runs meet at a point on it.",
        "• The uprights + rear panel are ghosted context; the",
        f"  bottom Yd-rails float on the Z{fmt_num(FRAME_Z0)} sub-plate + foot-plate stack.",
    ]:
        bold = not line.startswith(("•", " "))
        fig.text(lx, y, line, fontsize=7.2 if bold else 6.4, fontweight="bold" if bold else "normal",
                 color=C_OUT if bold else C_DIM, va="top", **FONT)
        y -= 0.019 if bold else 0.016

    # Title block on its OWN full-width strip so it spans the used width (drawing + legend),
    # rather than shrinking to the tall-narrow drawing axes and stranding the key beside it.
    tb_ax = fig.add_axes([0.035, 0.015, 0.825, 0.075]); tb_ax.axis("off")
    tb_ax.set_xlim(0, 1); tb_ax.set_ylim(0, 1)
    title_block(tb_ax, "SHEET 4 OF 6", drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — E-E CORRIDOR PLUMBING ELEVATION", height=0.62)
    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet4.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway elevation E-E (corridor plumbing) → {out}")


def sheet5():
    """SECTION F-F — through the FAR cantilever (Yd≈1286), X–Z looking +Yd.  Mirror of D-D:
    the far cantilever arm + far upright + far foot (also under the tray).  The ribbon loops
    over the NEAR cantilever only; the brown SV-01 → DV-01 return corridor lane (Yd1241) is the
    nearest line, ghosted just -Yd."""
    X_LO, X_HI = 4245, 4880
    Z_LO, Z_HI = -80, 720
    fig = plt.figure(figsize=(12.5, 12.5))
    ax = fig.add_axes([0.07, 0.06, 0.89, 0.87])
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(X_LO, X_HI); ax.set_ylim(Z_LO, Z_HI); ax.set_aspect("equal"); ax.axis("off")
    # Far upright + IBC ghost rise to the top of the drawing area, so place the title/
    # subtitle in the figure margin ABOVE the axes (axes top = 0.06 + 0.87 = 0.93).
    _tcx = 0.07 + 0.89 / 2   # horizontal center of the axes in figure coords
    fig.text(_tcx, 0.972, "SECTION F-F · THROUGH THE FAR CANTILEVER",
             ha="center", va="top", fontsize=11, fontweight="bold", color=C_OUT, **FONT)
    fig.text(_tcx, 0.945, "X–Z elevation, looking along +Yd at Yd≈1286 (far cantilever arm / IBC upright) · 1:1",
             ha="center", va="top", fontsize=7.5, color=C_DIM, **FONT)

    _rect(ax, X_LO, -40, X_HI - X_LO, 40, C_FLOOR, lw=1.0, hatch="////", z0=2)                 # floor
    # tray — CUT here too (Yd1286 is inside the tray Yd80-2280): basin + wash water + right rim
    tray_fz, rim_top = _tray_cut(ax, X_LO, 1286)
    ax.text(max(X_LO, PROC_TRAY_X_L) + 60, tray_fz + 20, "processing tray (raised pan cut) + right-end rim", fontsize=5.6, ha="left", va="center", color="#3C5A6E", **FONT)
    # IBC-4 (Waste, far column) tote just beyond the gap — ghost
    _rect(ax, IBC_COL_X, IBC_Z0_BOT, X_HI - IBC_COL_X, Z_HI - Z_LO, "#777777", ec=C_GHOST, lw=0.9, z0=1, alpha=0.12, ls="--")
    ax.text((IBC_COL_X + X_HI) /2, 680, "IBC-4 tote", fontsize=6, ha="center", va="center", color=C_GHOST, zorder=2, **FONT)
    # available routing space (corridor past the upright)
    _rect(ax, UP_X1, BRAIL_Z, X_HI - UP_X1, RAIL_ZB - BRAIL_Z, "#DCEFDD", ec="#6FAF72", lw=0.8, z0=3, alpha=0.5, ls=(0, (4, 2)))
    ax.text((UP_X1 + X_HI) / 2, 340, "AVAILABLE ROUTING\nSPACE (corridor)", fontsize=6.2, ha="center", va="center", color="#3C7A40", fontweight="bold", zorder=4, **FONT)
    # far cantilever arm + long bearers + deck
    _rect(ax, ARM_X0, ARM_ZB, ARM_X1 - ARM_X0, ARM_ZT - ARM_ZB, C_STEEL, lw=1.0, z0=6)
    for bx in BEAM_XS:
        _rect(ax, bx, BEAM_Z_BOT, BEAM_W, DECK_ZB - BEAM_Z_BOT, C_STEEL, ec="#3A3A40", lw=1.0, z0=6, hatch="\\\\\\\\")
    _rect(ax, WALKWAY_RIGHT_X, DECK_ZB, WALKWAY_RIGHT_W, WALKWAY_GRATE_T, C_GRATE, lw=1.0, z0=7)
    leader(ax, 4500, ARM_ZB, 4358, 60, f"walkway support: far cantilever arm (Z{fmt_num(ARM_ZB)}–{fmt_num(ARM_ZT)})\n+ long bearers (Z{fmt_num(BEAM_Z_BOT)}–{fmt_num(DECK_ZB)}, hatched)", color="#3A3A40", fs=5.2, ha="left", va="top", arrow_style="-|>", font=FONT)
    leader(ax, WALKWAY_RIGHT_X + 90, WALKWAY_H, 4358, 175, f"right walkway grate deck (Z{WALKWAY_H - WALKWAY_GRATE_T}–{WALKWAY_H})", color=C_OUT, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    # far upright + far foot (also under tray) + M12 + bottom rail + retaining bar
    _frame_base(ax, X_HI, Z_HI - Z_LO)
    _rect(ax, RAIL_X0, RAIL_ZB, RAIL_X1 - RAIL_X0, RAIL_ZT - RAIL_ZB, C_STEEL, lw=0.9, z0=7)   # retaining bar
    leader(ax, (UP_X0 + UP_X1) / 2, 500, UP_X1 + 22, 540, f"corridor deep-box FAR upright\n({fmt_in(IBC_FRAME_RHS)[:-2]}×{fmt_in(IBC_FRAME_RHS)} SHS)", color=C_DIM, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(ax, FOOT_X0 + 10, SUB_ZT + IBC_FOOT_PLATE_T, PROC_TRAY_X_R - 150, 35, f"far floor foot {fmt_in(IBC_FOOT_PLATE)} × {fmt_in(IBC_FOOT_PLATE_D)} × {fmt_in(IBC_FOOT_PLATE_T)} —\nLEFT EDGE {fmt_mm(IBC_FOOT_TRAY_GAP)} CLEAR OF THE TRAY", color="#B03030", fs=5.5, ha="left", va="top", arrow_style="-|>", font=FONT)
    leader(ax, (RAIL_X0 + RAIL_X1) / 2, RAIL_ZT, RAIL_X1 + 54, RAIL_ZT + 40, "retaining bar (ring rail)", color=C_DIM, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    # nearest corridor lane (brown SV-01 → DV-01 return, Yd1241) — ghost, -Yd of this plane
    ax.add_patch(Circle((4772, 235), OD / 2, facecolor="none", edgecolor=C_BROWN, lw=1.4, ls="--", zorder=9))
    ax.text(4772, 219, f"brown SV-01 → DV-01 return\n(Yd{cp.COL_R}, ghost, −Yd)", fontsize=4.8, ha="center", va="top", color=C_BROWN, zorder=10, **FONT)

    notes = [
        "SECTION F-F NOTES",
        f"1. Far cantilever (Yd≈1286) — mirrors D-D on the far side of the corridor: arm off the FAR IBC upright (X{UP_X0}); foot X{fmt_num(FOOT_X0)}–{fmt_num(FOOT_X1)} on the {fmt_in(SUB_ZT)} floor-anchor sub-plate, {fmt_mm(IBC_FOOT_TRAY_GAP)} clear of the tray.",
        f"2. The lanes step over the NEAR arm only and turn into the corridor by Yd{RWK_RIBBON_TURN_YDS[-1]} — no line crosses this far cantilever.",
        f"3. The nearest corridor lane is the brown SV-01 → DV-01 return (Yd{cp.COL_R}), just −Yd of this plane — ghosted.  See E-E for the lanes in-plane.",
    ]
    draw_notes(ax, notes, X_LO + 8, Z_HI - 60, 7.4, fs=6.0,
               font=FONT, width=280, wrap=72, border_color=C_DIM, border_lw=0.7)
    title_block(ax, "SHEET 5 OF 6", drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — F-F FAR CANTILEVER")
    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet5.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway section F-F (far cantilever) → {out}")


def sheet6():
    """SECTION G-G / H-H — tray drainage slope, pan support, and the
    spray-carriage clearance under the walkway on the raised/sloped floor."""
    EXAG = 6.0                                    # vertical exaggeration (slopes ~1:200)
    def zx(z): return z * EXAG

    fig = plt.figure(figsize=(13.5, 12.0))
    fig.patch.set_facecolor(BG)

    # ── Panel A — LONGITUDINAL Yd–Z through the pickup well (slope + support) ──
    axA = fig.add_axes([0.07, 0.55, 0.90, 0.40]); axA.set_facecolor(BG); axA.axis("off")
    YL, YH = -80, 2380
    axA.set_xlim(YL, YH); axA.set_ylim(zx(-30), zx(122))
    Xd = PROC_TRAY_DRAIN_X
    axA.text((YL + YH) / 2, zx(120), "SECTION G-G · TRAY DRAINAGE SLOPE & PAN SUPPORT",
             ha="center", va="top", fontsize=10.5, fontweight="bold", color=C_OUT, **FONT)
    axA.text((YL + YH) / 2, zx(110),
             f"longitudinal Yd–Z through the pickup well (X≈{Xd}) · vertical exaggeration {fmt_num(EXAG)}× · floor 1:{round(1 / PROC_TRAY_SLOPE)} in Yd, gutter 1:{round(1 / PROC_TRAY_GUTTER_SLOPE)} in X",
             ha="center", va="top", fontsize=7, color=C_DIM, **FONT)
    axA.add_patch(Rectangle((YL, zx(-25)), YH - YL, zx(25), fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="////", zorder=2))
    axA.text(YL + 20, zx(-14), "container floor", fontsize=6, ha="left", va="center", color=C_DIM, bbox=LBL_BG, **FONT)
    YG = PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W
    yds = sorted({PROC_TRAY_YD_NEAR, YG, YG + 1e-6} | {YG + i * (PROC_TRAY_YD_FAR - YG) / 60 for i in range(1, 61)})
    ptop = [tray_sheet_z(Xd, y) for y in yds]
    pbot = [t - PROC_TRAY_SHEET_T for t in ptop]
    axA.fill_between(yds, [zx(0)] * len(yds), [zx(b) for b in pbot], fc="#E6E0D2", ec=C_OUT, lw=0.4, hatch="xx", zorder=3)
    axA.fill_between(yds, [zx(b) for b in pbot], [zx(t) for t in ptop], fc=C_TRAY, ec=C_OUT, lw=0.6, zorder=4)
    axA.fill_between(yds, [zx(t) for t in ptop], [zx(t + 4) for t in ptop], fc="#BFD8EA", ec="none", alpha=0.6, zorder=4.1)
    axA.add_patch(Rectangle((PROC_TRAY_YD_NEAR - 6, zx(pbot[0])), 6, zx(tray_rim_top_z(Xd, PROC_TRAY_YD_NEAR) - pbot[0]), fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=5))
    axA.add_patch(Rectangle((PROC_TRAY_YD_FAR, zx(ptop[-1])), 6, zx(PROC_TRAY_RIM), fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=5))
    axA.add_patch(Rectangle((PROC_TRAY_YD_NEAR, zx(PROC_TRAY_SHEET_T)), PROC_TRAY_SUMP_D, zx(PROC_TRAY_WELL_DEPTH),
                            fc="#BFD8EA", ec=C_OUT, lw=1.0, zorder=6))
    # the joggle: the same sheet folds down from the floor edge to the well bottom (drawn 6mm wide, like the rims)
    z_edge = tray_sheet_z(Xd, YG + 1e-6)
    z_gut = PROC_TRAY_SHEET_T + PROC_TRAY_WELL_DEPTH
    riser_w = 6
    axA.add_patch(Rectangle((YG - riser_w, zx(0)), riser_w, zx(z_edge), fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=7))
    axA.add_patch(Rectangle((YG - 2 * riser_w, zx(z_gut)), riser_w, zx(z_edge + 4 - z_gut), fc="#BFD8EA", ec="none", alpha=0.6, zorder=6.5))
    axA.add_patch(Rectangle((YG - 2 * riser_w, zx(z_edge)), 2 * riser_w, zx(4), fc="#BFD8EA", ec="none", alpha=0.6, zorder=4.1))
    leader(axA, YG, zx(z_edge - 1), YG + 3.3 * PROC_TRAY_GUTTER_W, zx(42),
           f"ONE FOLDED SHEET: the floor turns down {fmt_mm(round(z_edge - PROC_TRAY_SHEET_T, 1))} into the well\n({fmt_mm(PROC_TRAY_GUTTER_OFFSET)} gutter offset + {fmt_mm(PROC_TRAY_WELL_DEPTH)} well). No lip and no open edge:\nwater runs down the riser face, never underneath",
           color=C_OUT, fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(axA, PROC_TRAY_YD_NEAR + PROC_TRAY_SUMP_D / 2, zx(PROC_TRAY_SHEET_T + PROC_TRAY_WELL_DEPTH / 2), PROC_TRAY_YD_NEAR + 20, zx(66),
           f"pickup WELL at the gutter low point — pressed {fmt_mm(PROC_TRAY_WELL_DEPTH)} below the gutter,\nbottom rests ON the container floor (Z0)",
           color="#2A6", fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)
    leader(axA, 1500, zx(tray_sheet_z(Xd, 1500) - 1), 1500, zx(tray_sheet_z(Xd, 1500) + 22),
           "tapered HDPE shim ramp\n(carries the pan)", color=C_DIM, fs=6, ha="center", va="top",
           arrow_style="-|>", font=FONT)
    leader(axA, 1900, zx(tray_sheet_z(Xd, 1900) + 2), 1900, zx(tray_sheet_z(Xd, 1900) + 34),
           f"304-SS pan floor plane rises\nZ{fmt_num(PROC_TRAY_FLOOR_Z_LOW)} (near rim) → Z{fmt_num(tray_floor_z(Xd, PROC_TRAY_YD_FAR))} (far)",
           color="#3C5A6E", fs=6, ha="center", va="bottom", arrow_style="-|>", font=FONT)

    # ── Panel B — CROSS X–Z at the FAR rim: worst spray-carriage clearance ──
    axB = fig.add_axes([0.07, 0.06, 0.90, 0.42]); axB.set_facecolor(BG); axB.axis("off")
    XL, XH = 40, 4780
    axB.set_xlim(XL, XH); axB.set_ylim(zx(-30), zx(155))
    ydc = PROC_TRAY_YD_FAR
    axB.text((XL + XH) / 2, zx(153), "SECTION H-H · SPRAY-CARRIAGE CLEARANCE AT THE FAR RIM (X–Z)",
             ha="center", va="top", fontsize=10.5, fontweight="bold", color=C_OUT, **FONT)
    axB.text((XL + XH) / 2, zx(143),
             f"far rim (Yd{ydc}) — the high rim of the Yd slope · vertical exaggeration {fmt_num(EXAG)}×",
             ha="center", va="top", fontsize=7, color=C_DIM, **FONT)
    axB.add_patch(Rectangle((XL, zx(-25)), XH - XL, zx(25), fc=C_FLOOR, ec=C_OUT, lw=1.0, hatch="////", zorder=2))
    xs = [PROC_TRAY_X_L + i * (PROC_TRAY_X_R - PROC_TRAY_X_L) / 60 for i in range(61)]
    ttop = [tray_floor_z(x, ydc) for x in xs]
    tbot = [t - 2 for t in ttop]
    axB.fill_between(xs, [zx(0)] * len(xs), [zx(b) for b in tbot], fc="#E6E0D2", ec=C_OUT, lw=0.4, hatch="xx", zorder=3)
    axB.fill_between(xs, [zx(b) for b in tbot], [zx(t) for t in ttop], fc=C_TRAY, ec=C_OUT, lw=0.6, zorder=4)
    axB.add_patch(Rectangle((PROC_TRAY_X_L, zx(ttop[0])), 6, zx(PROC_TRAY_RIM), fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=5))
    axB.add_patch(Rectangle((PROC_TRAY_X_R - 6, zx(ttop[-1])), 6, zx(PROC_TRAY_RIM), fc=C_TRAY, ec=C_OUT, lw=1.0, zorder=5))
    # level walkway grate decks at both tray edges
    for (wx0, ww) in [(WALKWAY_LEFT_X, WALKWAY_W), (WALKWAY_RIGHT_X, WALKWAY_RIGHT_W)]:
        axB.add_patch(Rectangle((wx0, zx(DECK_ZB)), ww, zx(WALKWAY_GRATE_T), fc=C_GRATE, ec=C_OUT, lw=0.8, zorder=7))
    axB.text(WALKWAY_LEFT_X + WALKWAY_W / 2, zx(DECK_ZB + WALKWAY_GRATE_T + 3), "LEFT WALKWAY GRATE (LEVEL Z%d)" % DECK_ZB,
             fontsize=5.6, ha="center", va="bottom", color=C_DIM, **FONT)
    # spray carriage under the LEFT walkway (worst case) — envelope box floor→beam-top
    cx = WALKWAY_LEFT_X + WALKWAY_W                      # beam inner end at the walkway edge
    fz = tray_floor_z(cx, ydc)
    top_new = spray_beam_top_z(cx, ydc)
    axB.add_patch(Rectangle((cx - 40, zx(fz)), 150, zx(top_new - fz), fc="#C9D6E4", ec=C_OUT, lw=1.1, zorder=9))
    axB.text(cx + 125, zx(fz + (top_new - fz) / 2), f"Ø{SPRAY_BAR_WHEEL_DIA} wheels +\n{fmt_shape(SPRAY_BAR_BEAM_W, SPRAY_BAR_BEAM_H)} SS beam", fontsize=5.6,
             ha="left", va="center", color=C_OUT, **FONT)
    # clearance dimension (new)
    draw_dim_v(axB, cx, zx(top_new), zx(DECK_ZB), f"{fmt_mm(DECK_ZB - top_new)} CLEAR", fs=7, right=True, font=FONT)
    leader(axB, PROC_TRAY_X_L + 3, zx(ttop[0] + PROC_TRAY_RIM), PROC_TRAY_X_L + 480, zx(ttop[0] + PROC_TRAY_RIM + 26),
           f"pan/rim highest at the far-left corner\n(floor Z{fmt_num(ttop[0])}, rim top Z{fmt_num(tray_rim_top_z(PROC_TRAY_X_L, ydc))})",
           color="#3C5A6E", fs=6, ha="left", va="center", arrow_style="-|>", font=FONT)

    axTB = fig.add_axes([0.07, 0.005, 0.90, 0.05])
    axTB.set_xlim(0, 1); axTB.set_ylim(0, 1); axTB.axis("off")
    # title_block's `height` is an axes-FRACTION; this is a dedicated thin axes, so fill it
    # (default 0.045 would be 0.045 of an already-thin axes and collapse the block).
    title_block(axTB, "SHEET 6 OF 6", height=0.9,
                drawing_title="THE BIG SHOEBOX PROJECT · TBS-001",
                subtitle="WALKWAY ROUTING SECTIONS — G-G TRAY SLOPE/SUPPORT · H-H CARRIAGE CLEARANCE")
    out = os.path.join(DIAGRAMS_DIR, "walkway-sections-sheet6.png")
    fig.savefig(out, dpi=DIAGRAM_DPI, facecolor=BG, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"Walkway section G-G/H-H (tray slope + carriage clearance) → {out}")


def main():
    sheet1()
    sheet2()
    sheet3()
    sheet4()
    sheet5()
    sheet6()


if __name__ == "__main__":
    main()
