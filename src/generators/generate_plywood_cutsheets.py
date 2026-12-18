#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_plywood_cutsheets.py — the ONE plywood cut-sheet / nesting drawing for TBS-001.

Plywood is used in many subsystems (IBC-corridor plumbing panel, pump-mount shirt, pinhole-wall
filter-skid backing, the EP electrical backboard, the hinged panel's Fan-B mount band + pull-out
corner apron (base + strips + lip battens B1 + strip battens B2), and the chem-prep shelf). Each consumer sheet used to cut its own ad-hoc rectangle;
this generator is the SINGLE cut-sheet the buyer/fabricator works from — every plywood part in one
schedule + nesting layout, grouped by grade + thickness so same-stock parts nest on one sheet.

SINGLE SOURCE: the cut dimensions come from `tbs_constants` wherever the piece is geometry-driven
(pinhole panel width, apron widths/heights from the floor gap, chem-shelf) and are literals only where
the spec fixes them (EP backboard, pump-mount shirt, side boards, Fan-B band, cooler base). Cost /
supplier / SKU stay single-sourced in `parts.py` (cross-referenced by the `key` column). So the cut
figures can't drift from the geometry, and the money can't drift from the registry.

    python3 src/generators/generate_plywood_cutsheets.py     # → docs/assets/plywood-cutsheets-sheet1/2.png
"""
import os
import sys
import textwrap

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
from tbs_constants import DIAGRAMS_DIR, DIAGRAM_DPI, FONT, C_OUT, C_DIM, C_WOOD, PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_H, PWP_PANEL_NOTCH_BR, PWP_PANEL_NOTCH_TR, SHELF_W, SHELF_DEPTH, FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT, FAN_B_FIXED_W, FAN_B_FIXED_H_CUT, EP_COL_W, EP_H_HI, BA_H_LO
import generate_corridor_water_panel as cwp                    # noqa: E402  (corridor ply piece dims — single source)
from tbs_constants import BA_PACK_W, BA_D  # noqa: E402
from tbs_constants import APRON_LIP_DROP, HP_JAMB_YD_L, HP_STILE_YD0, HP_FIXED_BOX_YD1  # noqa: E402
import generate_electrical_model as em                          # noqa: E402  (EP backboard notches — single source)
from tbs_constants import BV05_Z  # noqa: E402
import generate_lighttrap_model as lt                          # noqa: E402  (apron/stub bounding blanks — single source; 3D is authoritative)
from tbs_drawing import draw_notes, leader, fmt_num, fmt_dia   # noqa: E402
from tbs_title_block import title_block                        # noqa: E402

TOTAL_SHEETS = 2
C_BG = "white"
C_STOCK = "#F0E9D8"      # stock-sheet ground
C_STUB = "#C7B48A"       # fixed piece (e.g. the apron base), distinguished from a removable pull-out strip
C_CUT = "#B0202A"        # guillotine saw-cut line (dashed red)

# Overlay boards (mount on a wall face with clearance) round their CUT BLANK UP to 5mm and are
# trimmed to the modeled finished extent — so the 3D keeps the exact size and no re-send is needed.
def _r5up(v): v = round(v); return v + (-v) % 5
def _r5dn(v): v = round(v); return v - v % 5   # between-members boards shrink DOWN into their opening

# ── derived cut dimensions (geometry-driven → from tbs_constants; cannot drift) ─────────────
PINHOLE_W = PWP_PANEL_X1 - PWP_PANEL_X0                  # 1795 — pinhole-wall panel width (X span)
PINHOLE_HALF = _r5up(PINHOLE_W / 2)                      # 900  — blank for each of 2 butt-jointed halves, trimmed to the 1795 face
# Pull-out apron (lighttrap model = authoritative): a FIXED full-width base + 2 removable corner strips
# + 2 lip battens B1 + 2 strip battens B2. The cut sheet carries each bounding BLANK (rounded up); the 45° chamfer / lip
# lap / cam-latch holes are dimensioned on hingepanel Sheet 16.
APR_BASE_W  = _r5up(lt.APRON_BASE_BLANK[0])            # 2365 — fixed full-width base width (2362)
APR_BASE_H  = _r5up(lt.APRON_BASE_BLANK[1])            # 125  — base height (122, sub-plate top → 10mm under the cage)
APR_NEAR_W  = _r5up(lt.APRON_NEAR_BLANK[0])            # 655  — near pull-out strip width (653)
APR_FAR_W   = _r5up(lt.APRON_FAR_BLANK[0])             # 455  — far pull-out strip width (453)
APR_STRIP_H = _r5up(lt.APRON_NEAR_BLANK[1])            # 155  — pull-out strip height (152), both strips
APR_LIP_H   = _r5up(APRON_LIP_DROP)                    # 40 — lip cleat B1 height (the 36mm downstand under the leaf; Sheet 16 Detail E)
APR_LIP_NEAR_W  = _r5up(HP_JAMB_YD_L - HP_STILE_YD0)   # 470 — near leaf lip cleat: free-edge stile → near jamb
APR_LIP_FIXED_W = _r5up(HP_FIXED_BOX_YD1)              # 175 — fixed lip cleat under the fixed left box
APR_B2_H    = 46                                        # strip batten B2 height (Z196–242; coplanar with B1, carries the span latches)

# ── corridor plumbing-panel pieces — DERIVED from the 3D corridor water-panel model (single source:
#    the cut sizes TRACK the model and can't drift). yw = corridor clear Yd width; bw = board X length.
_YW = cwp.YW_CUT                                                # 165  — shirt + rear-panel board Yd width (single source: cwp.YW_CUT)
_BW = cwp.BW_CUT                                                # 395  — pump-run board length (single source: cwp.BW_CUT)
BACK_H = cwp.PH_CUT                                            # rear backing board height (single source: cwp.PH_CUT)
SHIRT_H = round(cwp.PANEL_TOP_Z - cwp.SHIRT_Z0)               # 1575 — shirt height (top at the Fan-A window)
SPINE_W = _r5up(cwp.SPINE_X_END - cwp.BACK_X)                # 680  — overlay fin blank (rounds up, trimmed on the panel)
SPINE_H = round(cwp.X1_TAB_Z1 - cwp.SPINE_Z0)                 # drain-riser UPPER spine blank height (to the top of its X1 riser tab)
LOWSP_W = _r5dn(cwp.LOW_SPINE_X[1] - cwp.LOW_SPINE_X[0])        # drain-riser LOWER spine length
LOWSP_H = round(cwp.LOW_SPINE_Z[1] - cwp.LOW_SPINE_Z[0])        # drain-riser LOWER spine height
SUPPORT_BOARDS = cwp.support_board_specs()                     # pump-run side boards — the 3D builder's own list
PUMPRUN_H = {b["side"]: round(b["z"][1] - b["z"][0]) for b in SUPPORT_BOARDS}
MOUTH_W = _r5dn(cwp.MOUTH_SPINE_X[1] - cwp.MOUTH_SPINE_X[0])     # mouth spine board length
MOUTH_H = round(cwp.MOUTH_SPINE_Z[1] - cwp.MOUTH_SPINE_Z[0])      # mouth spine height (floor-standing)


def _board_label(b):
    return f"Pump-run side board ({b['tag']})"


def _board_cuts(b):
    """A side board's routed valve windows, relative to the piece (u along its length, v up its height)."""
    return [(a0 - b["x"][0], a1 - b["x"][0], c0 - b["z"][0], c1 - b["z"][0]) for a0, a1, c0, c1 in b["cutouts"]]


def _board_where(b):
    return "#29 pump-run pipe support" + _cuts_note(_board_cuts(b))


def _cuts_note(cuts):
    return (f"; ONE sheet with {len(cuts)} routed cutout{'s' if len(cuts) != 1 else ''} ("
            + ", ".join(f"{fmt_num(u1 - u0)}×{fmt_num(v1 - v0)}" for u0, u1, v0, v1 in cuts) + ")") if cuts else ""


# routed cutouts drawn on their piece in the nest (label -> [(u0, u1, v0, v1)])
CUTOUTS = {"EP electrical backboard": [(max(a0, em.EP_PLY_X0) - em.EP_PLY_X0, min(a1, em.EP_PLY_X1) - em.EP_PLY_X0, b0 - em.EP_PLY_Z0,
                                       b1 - em.EP_PLY_Z0) for a0, a1, b0, b1 in em.ep_backing_notches()],
           **{_board_label(b): _board_cuts(b) for b in SUPPORT_BOARDS}}

# ── EP electrical backboard — DERIVED from the electrical model's ply extents (single source: the
#    gear-column geometry + a 12mm ply margin each side, matching generate_electrical_model.py).
EP_BACK_W = _r5up(EP_COL_W + 24)                         # 425  — overlay blank: EP column + 12mm margin each side (424), rounded up
EP_BACK_H = _r5up((EP_H_HI - BA_H_LO) + 24)              # 1425 — overlay blank: gear span + 12mm top/bottom (1424), rounded up

STOCK_8x4 = (1219, 2438)     # nominal 4'×8' sheet
STOCK_HD = (1220, 2440)      # Home-Depot-stated 4'×8' for the SANDEPLY / UV-white lines

# ── the plywood registry ────────────────────────────────────────────────────────────────────
# Each GROUP shares one (grade, thickness) → its parts nest on the same stock. Each part lists its
# CUT PIECES: (label, W_mm, H_mm, qty, where-used). "D" flags a constant-derived dim in the schedule.
GROUPS = [
    dict(gid="A", thick=18, grade='23/32" RTD Southern Yellow Pine exterior sheathing',
         sku="Home Depot 303564747", stock=STOCK_8x4, parts=[
        dict(key="corridor-panel-ply-18", stock=STOCK_8x4, pieces=[
            ("Corridor rear backing board", _YW, BACK_H, 1, f"IBC-corridor plumbing panel rear face; {len(cwp.REAR_HOLES)} drilled clearance holes (pipe {fmt_dia(2 * cwp.HOLE_R_PIPE)} / cable {fmt_dia(2 * cwp.HOLE_R_CABLE)}, positions on the panel-layout spine views)"),
            ("Drain-riser upper spine", SPINE_W, SPINE_H, 1, "X-port P-clip spine (P-05→X3 / P-03→X4 on its far face, the X1 fill beside them); stepped up at the rear-panel end into a tab for the X1 riser, top edge notched for the X1 check valve"),
            ("Drain-riser lower spine", LOWSP_W, LOWSP_H, 1, "IBC-4 draw riser + waste riser P-clip board (flush clips on its far face); cleated to the rear panel"),
            ("Drain-riser lower spine cleat", 2 * cwp.EQT, 100, len(cwp.LOW_SPINE_CLEAT_Z), "lower spine → rear panel cleats"),
            *((_board_label(b), _BW, PUMPRUN_H[b["side"]], 1, _board_where(b)) for b in SUPPORT_BOARDS),
            ("Mouth spine board", MOUTH_W, MOUTH_H, 1, f"corridor-mouth crossings (DV-01 waste + ACC-01 Blue outlet) P-clip board; stands on the floor sub-plate, cleated to the rear panel; 1 drilled {fmt_dia(2 * cwp.HOLE_R_PIPE)} hole (P-02→ACC-02)"),
            ("Mouth spine rear cleat", cwp.MOUTH_CLEAT[0], cwp.MOUTH_CLEAT[1], 1, "mouth spine → rear panel cleat"),
        ]),
        dict(key="corridor-panel-shirt-ply", stock=STOCK_8x4, pieces=[
            ("Pump-mount shirt", _YW, SHIRT_H, 1, f"backs pumps P-01..P-05 on the corridor panel (vertical column); {len(cwp.SHIRT_HOLES)} drilled clearance holes"),
            ("Shirt standoff cleat strip", cwp.SHIRT_CLEAT_W, cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H, 1, f"one {cwp.SHIRT_CLEAT_W}×{cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H} strip, cut to {cwp.SHIRT_CLEAT_N}× {cwp.SHIRT_CLEAT_H}mm, glued in pairs into {cwp.SHIRT_CLEAT_N // cwp.SHIRT_CLEAT_PLIES} two-ply shirt-to-rear-panel spacer blocks"),
        ]),
        dict(key="pinhole-panel-ply-18", stock=STOCK_8x4, npieced=2, pieces=[
            ("Pinhole backing half", PINHOLE_HALF, PWP_PANEL_H, 2, f"3× Big Blue filters + P-04/SV-02/DV-02 skid row + the low runs (sump suction, corridor drops); 2 halves butt-jointed → the full {PINHOLE_W}×{PWP_PANEL_H} face (>1219 stock width); right half notched {PWP_PANEL_NOTCH_BR[0]}×{PWP_PANEL_NOTCH_BR[1]} bottom + {PWP_PANEL_NOTCH_TR[0]}×{PWP_PANEL_NOTCH_TR[1]} top corner (rail end flange / saddle plate)"),
            ("Pipe-clip standoff blocks", 40, 40, 1, "one 40×40mm block under EVERY water-pipe P-clip (18mm, stacked or cut to depth for the wider standoffs) — cut from this group's OFFCUTS, no extra stock"),
        ]),
        dict(key="panel-bottom-apron", stock=STOCK_8x4, pieces=[
            ("Apron fixed base (full width)", APR_BASE_W, APR_BASE_H, 1, "FIXED full-width base Z8–130 (on the floor-anchor sub-plate), continuous across the door bottom — never moves; 18mm, flat-black interior; hingepanel Sheet 16"),
            ("Near pull-out apron strip", APR_NEAR_W, APR_STRIP_H, 1, "REMOVABLE corner strip Z130–282, near corner — 45° bottom chamfer + top lip butt; profile on hingepanel Sheet 16"),
            ("Far pull-out apron strip", APR_FAR_W, APR_STRIP_H, 1, "REMOVABLE corner strip, far corner; profile on hingepanel Sheet 16"),
            ("Near leaf lip cleat B1", APR_LIP_NEAR_W, APR_LIP_H, 1, "ply downstand under the leaf, near corner (stile → jamb) — screwed up into the 2×2 bottom beam; Sheet 16 Detail E"),
            ("Fixed lip cleat", APR_LIP_FIXED_W, APR_LIP_H, 1, "ply downstand under the FIXED left box (Yd0 → box end) — screwed up into the box bottom; Sheet 16"),
            ("Far leaf lip cleat B1", APR_FAR_W, APR_LIP_H, 1, "ply downstand under the leaf, far corner; Sheet 16 Detail E"),
            ("Near strip batten B2", APR_NEAR_W, APR_B2_H, 1, "flat ply batten on the strip exterior face (coplanar with B1), near corner — carries the exterior span latches; Sheet 16 Detail F"),
            ("Far strip batten B2", APR_FAR_W, APR_B2_H, 1, "flat ply batten on the strip exterior face, far corner; Sheet 16 Detail F"),
        ]),
        dict(key="panel-fanb-ply", stock=STOCK_8x4, pieces=[
            ("Fan-B swinging mount panel", FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT, 1, "swinging near-corner panel carrying the fan (set into the near corner bay; travels with the hinge leaf)"),
            ("Fan-B fixed side part", FAN_B_FIXED_W, FAN_B_FIXED_H_CUT, 1, "fixed near-corner side part (stays on the pinhole side)"),
        ]),
    ]),
    dict(gid="B", thick=18, grade="18mm UV-coated white hardwood (Swaner)",
         sku="Home Depot 302874373", stock=STOCK_HD, parts=[
        dict(key="shelf-phenolic-ply", stock=STOCK_HD, pieces=[
            ("Chem-prep shelf board", SHELF_W, SHELF_DEPTH, 1, "fold-down chemistry-prep work surface (pinhole wall)"),
        ]),
        dict(key="panel-fanb-ply", stock=STOCK_HD, pieces=[
            ("Cooler stowage base", 600, 350, 1, "evap-cooler transit stow base — sits on the near walkway at the pinhole wall (X1450), 2× ratchet straps (walkway Sheet 1); on the UV-white sheet so the SYP packs onto 3 sheets"),
        ]),
        dict(key="ep-backing-panel", stock=STOCK_HD, pieces=[
            ("EP electrical backboard", EP_BACK_W, EP_BACK_H, 1, "interior wall electrical backboard — MPPT / battery / inverter / disconnects / IP65 box (gear-column ply from the electrical model; finish-agnostic → shares the chem-shelf UV-white sheet)" + _cuts_note(CUTOUTS["EP electrical backboard"]).replace("valve cutout", "cantilever-plate notch")),
            ("EP side lip, shelf side (splash wall)", em.EP_SPLASH_D, em.EP_LIP_H, 1, "−X side lip beside the chem shelf, as deep as the shelf — splash wall between the shelf chemistry and the DC gear; UV-white face toward the shelf, edges sealed; 9mm rebates for the fascia + MPPT cross-member"),
            ("EP side lip, far side", em.EP_LIP_D, em.EP_LIP_H, 1, f"+X side lip; 9mm rebates for the fascia + MPPT cross-member; {em.EP_LIP_VALVE_NOTCH_D}mm-deep relief on the front edge, Z{BV05_Z - em.EP_LIP_VALVE_NOTCH_HALF}–{BV05_Z + em.EP_LIP_VALVE_NOTCH_HALF} (BV-05 handle)"),
            ("EP fascia (switch panel)", em.EP_XM_W, em.EP_FASCIA_H, 1, f"carries the switch row (main · PV · Cct-E · pumps) + the interior E-stop; seated 9mm into both lips; {len(em.EP_FASCIA_HOLES)} drilled cable holes + the E-stop window"),
            ("EP MPPT cross-member", em.EP_XM_W, em.EP_MPPT_XM_H, 1, f"MPPT 100/50 + the D/F relay block surface-mount on it; seated 9mm into both lips; {len(em.MPPT_XM_HOLES)} drilled PV-lead holes"),
            ("EP battery shelf", BA_PACK_W, BA_D, 1, "carries the optional 2nd battery pack over pack 1"),
        ]),
    ]),
]

# dims that DERIVE from a tbs_constants value (shown with a ᴰ marker in the schedule)
_DERIVED = {PINHOLE_W, PINHOLE_HALF, PWP_PANEL_H, APR_BASE_W, APR_BASE_H, APR_NEAR_W, APR_FAR_W, APR_STRIP_H,
            SHELF_W, SHELF_DEPTH, EP_BACK_W, EP_BACK_H, em.EP_SPLASH_D, em.EP_LIP_H, em.EP_LIP_D, em.EP_XM_W, em.EP_FASCIA_H, em.EP_MPPT_XM_H,
            BA_PACK_W, BA_D,
            _YW, _BW, BACK_H, SHIRT_H, SPINE_W, SPINE_H, LOWSP_W, LOWSP_H,
            cwp.SHIRT_CLEAT_W, cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H,
            *PUMPRUN_H.values(), MOUTH_W, MOUTH_H, FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT, FAN_B_FIXED_W, FAN_B_FIXED_H_CUT}

CUT_MARGIN = 6       # saw kerf reserved between adjacent pieces (mm)
FIT_TOL = 5          # plywood cut tolerance — a piece up to 5mm over a free rect still fits (a full-width
#                      1220mm piece cuts from a 1219mm sheet; the 1mm is inside the tolerance)


def _group_pieces(g):
    """Flatten a group's parts into a piece pool (label, w, h), expanding qty — nesting mixes pieces
    across the group's subsystems (same grade+thickness stock)."""
    out = []
    for p in g["parts"]:
        for (label, w, h, q, _where) in p["pieces"]:
            for _ in range(q):
                out.append((label, float(w), float(h)))
    return out


def _overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (bx >= ax + aw - 1e-6 or bx + bw <= ax + 1e-6
               or by >= ay + ah - 1e-6 or by + bh <= ay + 1e-6)


def _contains(a, b):     # free-rect a fully contains b
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax <= bx + 1e-6 and ay <= by + 1e-6 and ax + aw >= bx + bw - 1e-6 and ay + ah >= by + bh - 1e-6


def _split_free(f, used):
    """MAXRECTS split — a free rect f minus the placed rect `used` → up to 4 maximal sub-rects."""
    if not _overlap(f, used):
        return [f]
    fx, fy, fw, fh = f
    ux, uy, uw, uh = used
    out = []
    if ux > fx:                              out.append((fx, fy, ux - fx, fh))                 # left
    if ux + uw < fx + fw:                    out.append((ux + uw, fy, fx + fw - ux - uw, fh))  # right
    if uy > fy:                              out.append((fx, fy, fw, uy - fy))                 # below
    if uy + uh < fy + fh:                    out.append((fx, uy + uh, fw, fy + fh - uy - uh))  # above
    return out


def _prune(rects):
    out = []
    for i, r in enumerate(rects):
        if r[2] <= 1e-6 or r[3] <= 1e-6:
            continue
        if any(j != i and _contains(q, r) and (q != r or j < i) for j, q in enumerate(rects)):
            continue
        out.append(r)
    return out


def _pack_maxrects(pieces, bin_w, bin_h, tol, kerf):
    """MAXRECTS (Best-Short-Side-Fit, 90° rotation) — tightest free-placement nesting, minimizing the
    number of stock sheets. The result is NOT guaranteed guillotine-cuttable; the caller verifies that
    (via cut_plan) and falls back to _pack_once if a sheet can't be cut edge-to-edge."""
    items = sorted(pieces, key=lambda p: -(p[1] * p[2]))
    bins = []

    def _try(free, w, h):
        best = None
        for ri, (fx, fy, fw, fh) in enumerate(free):
            for (pw, ph, rot) in ([(w, h, False)] if abs(w - h) < 1e-6 else [(w, h, False), (h, w, True)]):
                if pw <= fw + tol and ph <= fh + tol:
                    score = max(0.0, min(fw - pw, fh - ph))
                    if best is None or score < best[0]:
                        best = (score, ri, fx, fy, pw, ph, rot)
        return best

    for (label, w0, h0) in items:
        pick = None
        for bi, b in enumerate(bins):
            cand = _try(b["free"], w0, h0)
            if cand and (pick is None or cand[0] < pick[1][0]):
                pick = (bi, cand)
        if pick is None:
            bins.append({"free": [(0, 0, bin_w, bin_h)], "placed": []})
            bi = len(bins) - 1
            cand = _try(bins[bi]["free"], w0, h0)
            if cand is None:
                bins[bi]["placed"].append((0, 0, min(w0, bin_w), min(h0, bin_h), label + " ⚠OVERSIZE", False))
                bins[bi]["free"] = []
                continue
            pick = (bi, cand)
        bi, (_score, _ri, x, y, pw, ph, rot) = pick
        b = bins[bi]
        b["placed"].append((x, y, pw, ph, label, rot))
        used = (x, y, pw + kerf, ph + kerf)
        nf = []
        for f in b["free"]:
            nf.extend(_split_free(f, used))
        b["free"] = _prune(nf)
    return [b["placed"] for b in bins]


def _pack_once(pieces, bin_w, bin_h, order, split, fit, tol, kerf):
    """One GUILLOTINE packing pass (90° cuts only, so every sheet is panel-saw cuttable). `order` keys
    the piece sort, `split` picks the guillotine axis rule, `fit` the free-rect score. A piece may
    overhang a free rect by up to `tol` (5mm cut tolerance → full-width pieces cut to the edge); each
    placed piece reserves `kerf` before its free rect is split by ONE cut into a right strip + top strip."""
    key = {"area": lambda p: -(p[1] * p[2]), "maxside": lambda p: -max(p[1], p[2]),
           "height": lambda p: -p[2], "width": lambda p: -p[1]}[order]
    items = sorted(pieces, key=key)
    bins = []

    def _try(free, w, h):
        best = None
        for ri, (fx, fy, fw, fh) in enumerate(free):
            for (pw, ph, rot) in ([(w, h, False)] if abs(w - h) < 1e-6 else [(w, h, False), (h, w, True)]):
                if pw <= fw + tol and ph <= fh + tol:
                    sss = max(0.0, min(fw - pw, fh - ph))                   # short-side leftover
                    score = sss if fit == "sss" else max(0.0, fw * fh - pw * ph)  # or best-area
                    if best is None or score < best[0]:
                        best = (score, ri, fw, fh, pw, ph, rot)
        return best

    def _guillotine(fx, fy, fw, fh, pw, ph):
        horiz = (fw - pw) <= (fh - ph) if split == "shorter" else (fw - pw) > (fh - ph)
        if horiz:                        # TOP strip kept full-width, right strip piece-high
            parts = ((fx + pw + kerf, fy, fw - pw - kerf, ph), (fx, fy + ph + kerf, fw, fh - ph - kerf))
        else:                            # RIGHT strip kept full-height, top strip piece-wide
            parts = ((fx + pw + kerf, fy, fw - pw - kerf, fh), (fx, fy + ph + kerf, pw, fh - ph - kerf))
        return [r for r in parts if r[2] > 1 and r[3] > 1]

    for (label, w0, h0) in items:
        pick = None
        for bi, b in enumerate(bins):
            cand = _try(b["free"], w0, h0)
            if cand and (pick is None or cand[0] < pick[1][0]):
                pick = (bi, cand)
        if pick is None:
            bins.append({"free": [(0, 0, bin_w, bin_h)], "placed": []})
            bi = len(bins) - 1
            cand = _try(bins[bi]["free"], w0, h0)
            if cand is None:
                bins[bi]["placed"].append((0, 0, min(w0, bin_w), min(h0, bin_h), label + " ⚠OVERSIZE", False))
                bins[bi]["free"] = []
                continue
            pick = (bi, cand)
        bi, (_score, ri, fw, fh, pw, ph, rot) = pick
        b = bins[bi]
        fx, fy, _fw, _fh = b["free"].pop(ri)
        b["placed"].append((fx, fy, pw, ph, label, rot))
        b["free"].extend(_guillotine(fx, fy, fw, fh, pw, ph))
    return [b["placed"] for b in bins]


def _total_cuts(bin_w, bin_h, bins):
    return sum(cut_plan(bin_w, bin_h, pl)[0] for pl in bins)


def pack_group(pieces, bin_w, bin_h, tol=FIT_TOL, kerf=CUT_MARGIN):
    """Pack a group onto the fewest stock sheets, keeping every sheet panel-saw cuttable (edge-to-edge
    90° cuts). The tight MAXRECTS nest is used when every one of its sheets is guillotine-cuttable (it is
    for the current pieces, and it packs one sheet fewer than a pure guillotine greedy); otherwise the
    packer falls back to the guillotine strategy that gives the fewest sheets, then fewest cuts. Among
    equally-good options the fewest total cuts wins. Returns bins of (x, y, w, h, label, rotated)."""
    mr = _pack_maxrects(pieces, bin_w, bin_h, tol, kerf)
    mr_cuts = _total_cuts(bin_w, bin_h, mr)
    best = (len(mr), mr_cuts, mr) if mr_cuts < INF else None
    for order in ("area", "maxside", "height", "width"):
        for split in ("shorter", "longer"):
            for fit in ("sss", "area"):
                bins = _pack_once(pieces, bin_w, bin_h, order, split, fit, tol, kerf)
                cand = (len(bins), _total_cuts(bin_w, bin_h, bins), bins)
                if best is None or cand[:2] < best[:2]:
                    best = cand
    return best[2]


_E = 0.5                                                          # mm epsilon for cut-plan edge tests
INF = float("inf")                                                # a sheet that is not guillotine-cuttable


def cut_plan(bin_w, bin_h, placed):
    """Minimum guillotine (edge-to-edge 90°) cuts to free every piece on a sheet, + the cut segments.
    Recurse: a region holding >1 piece (or 1 piece not filling it) is split by a full-span cut on a
    piece edge that crosses no piece; take the fewest-cut choice. Memoized — a few pieces per sheet."""
    R = [(x, y, x + w, y + h) for (x, y, w, h, _l, _r) in placed]
    memo = {}

    def rec(x0, y0, x1, y1, idxs):
        if not idxs:
            return 0, []
        if len(idxs) == 1:
            a = R[idxs[0]]
            if abs(a[0] - x0) < _E and abs(a[1] - y0) < _E and abs(a[2] - x1) < _E and abs(a[3] - y1) < _E:
                return 0, []
        key = (round(x0), round(y0), round(x1), round(y1), idxs)
        if key in memo:
            return memo[key]
        best = None
        xs = {round(e, 2) for i in idxs for e in (R[i][0], R[i][2]) if x0 + _E < e < x1 - _E}
        for xc in xs:
            if any(R[i][0] < xc - _E and R[i][2] > xc + _E for i in idxs):
                continue
            left = tuple(i for i in idxs if R[i][2] <= xc + _E)
            right = tuple(i for i in idxs if R[i][0] >= xc - _E)
            if len(left) + len(right) != len(idxs):
                continue
            cl, sl = rec(x0, y0, xc, y1, left)
            cr, sr = rec(xc, y0, x1, y1, right)
            if best is None or 1 + cl + cr < best[0]:
                best = (1 + cl + cr, [(xc, y0, xc, y1)] + sl + sr)
        ys = {round(e, 2) for i in idxs for e in (R[i][1], R[i][3]) if y0 + _E < e < y1 - _E}
        for yc in ys:
            if any(R[i][1] < yc - _E and R[i][3] > yc + _E for i in idxs):
                continue
            bot = tuple(i for i in idxs if R[i][3] <= yc + _E)
            top = tuple(i for i in idxs if R[i][1] >= yc - _E)
            if len(bot) + len(top) != len(idxs):
                continue
            cb, sb = rec(x0, y0, x1, yc, bot)
            ct, st = rec(x0, yc, x1, y1, top)
            if best is None or 1 + cb + ct < best[0]:
                best = (1 + cb + ct, [(x0, yc, x1, yc)] + sb + st)
        if best is None:
            best = (0, []) if len(idxs) <= 1 else (INF, [])     # >1 piece, no cut → not guillotine-cuttable
        memo[key] = best
        return best

    return rec(0, 0, bin_w, bin_h, tuple(range(len(R))))


# pack every group once (module-level, so Sheet 1's count and Sheet 2's layout agree)
PACKED = [(g, pack_group(_group_pieces(g), g["stock"][0], g["stock"][1])) for g in GROUPS]
_BINS = {g["gid"]: bins for g, bins in PACKED}
OPT_TOTAL = sum(len(bins) for _g, bins in PACKED)

# every physical stock sheet gets ONE sequential letter A, B, C… across all groups (the buyer's
# sheet list), so the schedule and the nesting layout name the same sheet. A grade group maps to a
# contiguous run of letters (SYP → A–C, UV-white → D, PT → E).
_SHEET_LETTERS = {}          # gid -> [letters, one per bin]
_gi = 0
for _g, _bins in PACKED:
    _SHEET_LETTERS[_g["gid"]] = [chr(ord("A") + _gi + _i) for _i in range(len(_bins))]
    _gi += len(_bins)


def _letter_span(gid):
    ls = _SHEET_LETTERS[gid]
    return ls[0] if len(ls) == 1 else f"{ls[0]}–{ls[-1]}"


def _is_fixed(label):
    return any(k in label for k in ("Fixed", "stub", "baffle"))


def _save(fig, fname, tight=True):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, fname)
    fig.savefig(png, dpi=DIAGRAM_DPI, bbox_inches="tight" if tight else None, facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")


def _d(v):
    """format a mm value, tagging ᴰ if it derives from a constant."""
    return f"{fmt_num(v)}ᴰ" if v in _DERIVED else fmt_num(v)


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — PLYWOOD SCHEDULE (one row per cut piece; grouped by stock)
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet1():
    fig = plt.figure(figsize=(20, 14))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.88])
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 98, "PLYWOOD SCHEDULE — ALL SUBSYSTEMS", ha="center", fontsize=14,
            fontweight="bold", color=C_OUT, **FONT)
    ax.text(50, 95.3, "one cut list, grouped by grade + thickness · ᴰ = dimension derived from a "
            "tbs_constants value (cannot drift) · cost/SKU per parts.py key",
            ha="center", fontsize=8, color=C_DIM, **FONT)

    # columns
    CX = {"grp": 2, "piece": 8, "wh": 41, "qty": 55, "where": 60}
    HDR_Y = 91
    ax.text(CX["grp"], HDR_Y, "SHEET", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["piece"], HDR_Y, "CUT PIECE", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["wh"], HDR_Y, "W × H (mm)", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["qty"], HDR_Y, "QTY", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.text(CX["where"], HDR_Y, "WHERE USED", fontsize=8, fontweight="bold", color=C_OUT, **FONT)
    ax.plot([1, 99], [HDR_Y - 0.9, HDR_Y - 0.9], color=C_OUT, lw=1.1)

    y = HDR_Y - 2.6
    n_rows = sum(1 + sum(len(p["pieces"]) + 0.85 for p in g["parts"]) for g in GROUPS)
    ROW = min(1.95, (y - 31) / n_rows)          # shrink the pitch so the last row stays above the notes box
    for g in GROUPS:
        # group band
        ax.plot([1, 99], [y + 1.1, y + 1.1], color=C_DIM, lw=0.5)
        span = _letter_span(g["gid"])
        ax.text(CX["grp"], y, span, fontsize=9, fontweight="bold", color=C_OUT, **FONT)
        opt = len(_BINS[g["gid"]])
        npieces = len(_group_pieces(g))
        ax.text(CX["piece"], y, f"{g['grade']}  ·  {g['sku']}  ·  "
                f"{npieces} pieces → sheet{'s' if opt != 1 else ''} {span} "
                f"({opt}× {g['stock'][0]}×{g['stock'][1]})",
                fontsize=7.4, fontweight="bold", color=C_DIM, **FONT)
        y -= ROW
        for p in g["parts"]:
            for (label, w, h, q, where) in p["pieces"]:
                ax.text(CX["piece"], y, label, fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["wh"], y, f"{_d(w)} × {_d(h)}", fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["qty"], y, f"{q}", fontsize=7.2, color=C_OUT, **FONT)
                ax.text(CX["where"], y, (where[:52] + "…") if len(where) > 53 else where,
                        fontsize=6.8, color=C_DIM, **FONT)
                ax.text(CX["piece"] - 3.4, y, f"({p['key']})" if False else "", fontsize=5, color=C_DIM, **FONT)
                y -= ROW
            # parts.py key line (cost/supplier source)
            ax.text(CX["piece"], y + ROW * 0.02, f"        └ parts.py: {p['key']}",
                    fontsize=6.0, color="#7A7A7A", **FONT)
            y -= ROW * 0.85

    draw_notes(ax, [
        "READ THIS SHEET:",
        f"• Buy the sheet count in each group band — {OPT_TOTAL} stock sheets total. Pieces from different subsystems share a sheet within one grade+thickness; you can't cut across grades.",
        "• ᴰ dims derive from tbs_constants and update with the geometry; plain dims are spec/report literals. Cost, supplier and SKU live in parts.py (the key on each part's └ line).",
        "• The optimized cut LAYOUT (which pieces nest on each sheet) is Sheet 2. Fabrication detail for a piece (hole positions, edge seal, hinge line) stays on its owning subsystem sheet.",
    ], 2, 27, spacing=2.6, fs=7.2, title_fs=8.0, width=96, wrap=150,
       color=C_OUT, title_color=C_OUT, border_color=C_DIM, font=FONT)

    ax_tb = fig.add_axes([0.03, 0.012, 0.94, 0.055])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle="PLYWOOD SCHEDULE — ALL SUBSYSTEMS",
                scale_note="SCHEDULE · ALL DIMS IN mm", doc_id="TBS-001 · Plywood Cut Sheets",
                height=0.92)
    _save(fig, "plywood-cutsheets-sheet1.png", tight=False)


# ── Sheet-2 label helpers (measure real text extents so a label wraps to fit its box, else leads out) ──
_LBL_FS = 5.4
LEAD_STEP = 170            # min vertical spacing between leader labels in a sheet's label column (mm)
BADGE_R = 40               # cut-order badge radius (mm on the sheet)
_PX_PAD = 12               # px breathing room inside a box before a label is deemed not to fit


def _txt_wh(renderer, s, fs):
    w, h, _dsc = renderer.get_text_width_height_descent(s, FontProperties(family="monospace", size=fs), False)
    return w, h


def _data_per_px(ax):
    inv = ax.transData.inverted()
    o = inv.transform((0, 0))
    return abs(inv.transform((1, 0))[0] - o[0]), abs(inv.transform((0, 1))[1] - o[1])


def _box_px(ax, x0, y0, w, h):
    p0 = ax.transData.transform((x0, y0))
    p1 = ax.transData.transform((x0 + w, y0 + h))
    return abs(p1[0] - p0[0]), abs(p1[1] - p0[1])


def _wrap_fit(renderer, label, fs, avail_line_px, avail_stack_px, extra_lines=1):
    """Fewest-line wrap of `label` whose widest line fits `avail_line_px` and whose stack
    (lines + extra_lines for the dims) fits `avail_stack_px`. None if it can't fit at all."""
    aw, ah = avail_line_px - _PX_PAD, avail_stack_px - _PX_PAD
    if aw < 14 or ah < 14:
        return None
    lh = _txt_wh(renderer, "Ag", fs)[1] * 1.35
    chosen = None
    for ncols in range(4, len(label) + 1):
        lines = textwrap.wrap(label, ncols) or [label]
        if max(_txt_wh(renderer, ln, fs)[0] for ln in lines) <= aw:
            chosen = lines                                     # keep the widest (fewest-line) fit
    if chosen is None or (len(chosen) + extra_lines) * lh > ah:
        return None
    return chosen


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — OPTIMIZED NESTING (bin-packed stock sheets, pieces mixed across subsystems)
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet2():
    fig = plt.figure(figsize=(22, 9))              # wide, to match the row-of-sheets content aspect
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.035, 0.11, 0.93, 0.80])
    ax.set_facecolor(C_BG)
    ax.set_aspect("equal", adjustable="datalim")   # keep the axes box put (don't shrink onto the title block)
    ax.axis("off")

    # every physical sheet, in group order, with its sequential buyer letter (A, B, C…)
    sheets = []
    for g, bins in PACKED:
        letters = _SHEET_LETTERS[g["gid"]]
        for i, pl in enumerate(bins):
            sheets.append((letters[i], g["thick"], g["stock"], pl))

    COLS = 4
    GAPX, GAPY = 720, 1050
    CELLW, CELLH = 1220, 2440
    origins = []
    for idx in range(len(sheets)):
        origins.append((idx % COLS * (CELLW + GAPX), -(idx // COLS) * (CELLH + GAPY)))

    # 1) grounds + piece rectangles + guillotine cut lines + sheet headers
    total_cuts = 0
    for (letter, thick, stock, pl), (ox, oy) in zip(sheets, origins):
        w0, h0 = stock
        used = sum(w * h for (_x, _y, w, h, _l, _r) in pl)
        util = 100 * used / (w0 * h0)
        ncuts, segs = cut_plan(w0, h0, pl)
        total_cuts += ncuts
        ax.add_patch(Rectangle((ox, oy), w0, h0, fc=C_STOCK, ec=C_OUT, lw=1.6, zorder=2))
        for (x, yb, w, h, label, rot) in pl:
            fc = C_STUB if _is_fixed(label) else C_WOOD
            ax.add_patch(Rectangle((ox + x, oy + yb), w, h, fc=fc, ec=C_OUT, lw=1.0, zorder=3))
            for u0, u1, v0, v1 in CUTOUTS.get(label, ()):          # routed valve windows (white = removed)
                cx0, cy0, cw, ch = (v0, u0, v1 - v0, u1 - u0) if rot else (u0, v0, u1 - u0, v1 - v0)
                ax.add_patch(Rectangle((ox + x + cx0, oy + yb + cy0), cw, ch, fc=C_STOCK, ec=C_OUT, lw=0.7,
                                       ls=(0, (3, 1.5)), zorder=4))
        placed_badges = []                                      # nudge a badge off any already placed on this sheet
        for n, (sx0, sy0, sx1, sy1) in enumerate(segs, 1):      # guillotine saw cuts, in cut order
            ax.plot([ox + sx0, ox + sx1], [oy + sy0, oy + sy1], color=C_CUT, lw=0.9,
                    ls=(0, (5, 2)), zorder=6)
            vert = abs(sx1 - sx0) < 1                            # slide the badge ALONG its own cut (stays on-sheet)
            lo, hi = (min(sy0, sy1), max(sy0, sy1)) if vert else (min(sx0, sx1), max(sx0, sx1))
            cands = [lo + f * (hi - lo) for f in (0.5, 0.35, 0.65, 0.22, 0.78, 0.1, 0.9, 0.04, 0.96)]
            spots = [(ox + sx0, oy + c) if vert else (ox + c, oy + sy0) for c in cands]
            off = 2 * BADGE_R + 6                                # second tier: just beside the cut, still on its line's side
            spots += [(sx + d, sy) if vert else (sx, sy + d) for sx, sy in spots[:3] for d in (off, -off)]
            gap = lambda s: min(((s[0] - px) ** 2 + (s[1] - py) ** 2 for px, py in placed_badges), default=INF)
            bx, by = next((s for s in spots if gap(s) > (2 * BADGE_R + 8) ** 2), max(spots, key=gap))
            placed_badges.append((bx, by))
            ax.add_patch(Circle((bx, by), BADGE_R, fc="white", ec=C_CUT, lw=0.8, zorder=7))
            ax.text(bx, by, str(n), ha="center", va="center", fontsize=4.4,
                    fontweight="bold", color=C_CUT, zorder=8, **FONT)
        ax.text(ox + w0 / 2, oy + h0 + 120, f"SHEET {letter}", ha="center", fontsize=9.0,
                fontweight="bold", color=C_OUT, **FONT)
        ax.text(ox + w0 / 2, oy + h0 + 34, f"{thick}mm · {w0}×{h0} · {util:.0f}% used · {ncuts} cuts",
                ha="center", fontsize=6.4, color=C_DIM, **FONT)

    # 2) fix the view so transData/renderer are valid for text measurement
    maxx = max(ox + s[2][0] for s, (ox, oy) in zip(sheets, origins))
    minx = min(ox for ox, oy in origins)
    maxy = max(oy + s[2][1] for s, (ox, oy) in zip(sheets, origins))
    miny = min(oy for ox, oy in origins)
    ax.set_xlim(minx - 80, maxx + 780)                         # right pad holds the leader-label column
    ax.set_ylim(miny - 100, maxy + 330)                        # top pad holds the per-sheet header labels
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    dpp_x, dpp_y = _data_per_px(ax)

    # 3) piece labels — wrap inside the box; if it still won't fit, defer to a leader (one per piece)
    for (letter, thick, stock, pl), (ox, oy) in zip(sheets, origins):
        w0, h0 = stock
        leads = []
        for (x, yb, w, h, label, rot) in pl:
            short = ("↻ " if rot else "") + label.split(" (")[0]
            dims = f"{fmt_num(w)}×{fmt_num(h)}"
            cx, cy = ox + x + w / 2, oy + yb + h / 2
            bw, bh = _box_px(ax, ox + x, oy + yb, w, h)
            rotate = h > w * 1.5
            lines = _wrap_fit(r, short, _LBL_FS, bh if rotate else bw, bw if rotate else bh)
            if lines is None:
                leads.append((ox + x + w, cy, f"{short}\n{dims}"))
                continue
            # center the (label block + dims line) as one stack; label above, dims one line below
            lh = _txt_wh(r, "Ag", _LBL_FS)[1] * 1.3 * (dpp_x if rotate else dpp_y)
            n = len(lines)
            body = "\n".join(lines)
            lbl_off, dim_off = lh / 2, n * lh / 2               # label center up ½ line; dims center down n/2 lines
            if rotate:
                ax.text(cx + lbl_off, cy, body, rotation=90, ha="center", va="center",
                        linespacing=1.3, fontsize=_LBL_FS, color=C_OUT, **FONT)
                ax.text(cx - dim_off, cy, dims, rotation=90, ha="center", va="center",
                        fontsize=_LBL_FS - 0.6, color=C_DIM, **FONT)
            else:
                ax.text(cx, cy + lbl_off, body, ha="center", va="center",
                        linespacing=1.3, fontsize=_LBL_FS, color=C_OUT, **FONT)
                ax.text(cx, cy - dim_off, dims, ha="center", va="center",
                        fontsize=_LBL_FS - 0.6, color=C_DIM, **FONT)
        # leader column down the sheet's right gap
        lx = ox + w0 + 80
        leads.sort(key=lambda t: -t[1])
        prev = INF
        for i, (tipx, tipy, txt) in enumerate(leads):
            ly = min(tipy, prev - LEAD_STEP)                    # level with its piece where it can be → short, near-horizontal leaders
            prev = ly
            leader(ax, tipx, tipy, lx, ly, txt, fs=5.0, color=C_OUT, ha="left",
                   va="center", arrow_style="-", lw=0.6, font=FONT)

    fig.text(0.5, 0.975, "PLYWOOD NESTING — OPTIMIZED CUT LAYOUT",
             ha="center", fontsize=14, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.952, f"guillotine nest (every cut is a 90° edge-to-edge panel-saw cut) · "
             f"{OPT_TOTAL} stock sheets · {total_cuts} cuts total · ↻ = rotated · "
             f"dashed red = saw cut, circled number = cutting order · shaded = FIXED piece",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_tb = fig.add_axes([0.035, 0.02, 0.93, 0.08])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 2 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle=f"GUILLOTINE NESTING — {OPT_TOTAL} SHEETS · {total_cuts} CUTS",
                scale_note="PIECES TO SCALE ON 4×8 STOCK · ALL DIMS IN mm",
                doc_id="TBS-001 · Plywood Cut Sheets", height=0.92)
    _save(fig, "plywood-cutsheets-sheet2.png", tight=False)


if __name__ == "__main__":
    print("Generating plywood cut sheets...")
    draw_sheet1()
    draw_sheet2()
    print("Done.")
