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

    python3 src/generators/generate_plywood_cutsheets.py     # → docs/assets/plywood-cutsheets-sheet1/2/3.png
"""
import math
import os
import sys
import textwrap

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, ConnectionPatch, Rectangle

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
from tbs_constants import DIAGRAMS_DIR, DIAGRAM_DPI, FONT, C_OUT, C_DIM, C_WOOD, PWP_PANEL_X0, PWP_PANEL_X1, PWP_JOINT_X, W7_PLY_CHAMFER, CPANEL_CORNER_CUT, PWP_PANEL_H, SHELF_W, SHELF_DEPTH, FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT, EP_COL_W, EP_H_HI, BA_H_LO
import generate_corridor_water_panel as cwp                    # noqa: E402  (corridor ply piece dims — single source)
from tbs_constants import BA_PACK_W, BA_D  # noqa: E402
from tbs_constants import APRON_LIP_DROP, HP_JAMB_YD_L, HP_STILE_YD0, HP_FIXED_BOX_YD1  # noqa: E402
import generate_electrical_model as em                          # noqa: E402  (EP backboard notches — single source)
from tbs_constants import BA_SHELF_FUSE_SLOT, CONTACTOR_BLOCK, EP_FASCIA_CLR, M6006_HOLE_D
from tbs_constants import EQPANEL_T, EP_LIP_TOP_L, EP_LIP_TOP_R, EP_TONGUE_YD, FAN_XM_H, FAN_XM_CUT_X, FAN_SW_WINDOW_W, FAN_SW_WINDOW_H
from tbs_constants import BV05_Z, WALKWAY_NEAR_WIDE_W  # noqa: E402
import generate_lighttrap_model as lt                          # noqa: E402  (apron/stub bounding blanks — single source; 3D is authoritative)
from tbs_drawing import draw_notes, draw_dim_h, draw_dim_v, leader, fmt_mm, fmt_num, fmt_dia   # noqa: E402
from tbs_title_block import title_block                        # noqa: E402

TOTAL_SHEETS = 3
C_BG = "white"
C_STOCK = "#F0E9D8"      # stock-sheet ground
C_STUB = "#C7B48A"       # fixed piece (e.g. the apron base), distinguished from a removable pull-out strip
C_CUT = "#B0202A"        # guillotine saw-cut line (dashed red)

# Overlay boards (mount on a wall face with clearance) round their CUT BLANK UP to 5mm and are
# trimmed to the modeled finished extent — so the 3D keeps the exact size and no re-send is needed.
def _r5up(v): v = round(v); return v + (-v) % 5
def _r5dn(v): v = round(v); return v - v % 5   # between-members boards shrink DOWN into their opening

# ── derived cut dimensions (geometry-driven → from tbs_constants; cannot drift) ─────────────
PINHOLE_W = PWP_PANEL_X1 - PWP_PANEL_X0                  # 1740 — pinhole-wall panel width (X span)
PINHOLE_L = _r5up(PWP_JOINT_X - PWP_PANEL_X0)             # 690  — the wall backing's two butt-jointed pieces, joint clear of the blocks and standoffs
PINHOLE_R = _r5up(PWP_PANEL_X1 - PWP_JOINT_X)            # 1050
# Pull-out apron (lighttrap model = authoritative): a FIXED full-width base + 2 removable corner strips
# + 2 lip battens B1 + 2 strip battens B2. The cut sheet carries each bounding BLANK (rounded up); the 45° chamfer / lip
# lap / cam-latch holes are dimensioned on hingepanel Sheet 16.
APR_BASE_W  = _r5up(lt.APRON_BASE_BLANK[0])            # 2365 — fixed full-width base width (2362)
APR_BASE_H  = _r5up(lt.APRON_BASE_BLANK[1])            # 125  — base height (122, sub-plate top → 10mm under the cage)
APR_NEAR_W  = _r5up(lt.APRON_NEAR_BLANK[0])            # 655  — near pull-out strip width (653)
APR_FAR_W   = _r5up(lt.APRON_FAR_BLANK[0])             # 455  — far pull-out strip width (453)
APR_STRIP_H = _r5up(lt.APRON_NEAR_BLANK[1])            # 170  — pull-out strip height, chamfer bottom → leaf bottom, both strips
APR_LIP_H   = _r5up(APRON_LIP_DROP)                    # 40 — lip cleat B1 height (the 36mm downstand under the leaf; Sheet 16 Detail E)
APR_LIP_NEAR_W  = _r5up(HP_JAMB_YD_L - HP_STILE_YD0)   # 470 — near leaf lip cleat: free-edge stile → near jamb
APR_LIP_FIXED_W = _r5up(HP_FIXED_BOX_YD1)              # 175 — fixed lip cleat under the fixed left box
APR_LIP_FAR_W = _r5up(lt.APRON_PIVOT_LEAF[1] - lt._STRIP_FAR[0])   # 575 — far leaf lip cleat: far jamb → pivot line
APR_B2_FAR_W  = _r5up(lt.APRON_FAR_BLANK[0] - lt.APRON_PIVOT_LAP)  # 420 — far batten, short of the pivot corner's backing
APR_PIV_LEAF  = tuple(_r5up(v) for v in lt.APRON_PIVOT_LEAF_BLANK)    # (125, 150) — pivot-corner plate on the leaf
APR_PIV_FIXED = tuple(_r5up(v) for v in lt.APRON_PIVOT_FIXED_BLANK)   # (70, 155) — pivot-corner fixed plate + its cleat
APR_B2_H    = 46                                        # strip batten B2 height (Z196–242; coplanar with B1, carries the span latches)

# ── corridor plumbing-panel pieces — DERIVED from the 3D corridor water-panel model (single source:
#    the cut sizes TRACK the model and can't drift). yw = corridor clear Yd width; bw = board X length.
_YW = cwp.YW_CUT                                                # 165  — shirt + rear-panel board Yd width (single source: cwp.YW_CUT)
_BW = cwp.BW_CUT                                                # 395  — pump-run board length (single source: cwp.BW_CUT)
BACK_H = cwp.PH_CUT                                            # rear backing board height (single source: cwp.PH_CUT)
SHIRT_H = round(cwp.PANEL_TOP_Z - cwp.SHIRT_Z0)               # 1575 — shirt height (top at the Fan-A window)
SPINE_W = _r5up(cwp.SPINE_X_END - cwp.SPINE_X0)              # 615  — fin blank, rear-panel back face → end-wall end (rounds up, trimmed to fit)
SPINE_H = round(cwp.X1_TAB_Z1 - cwp.SPINE_Z0)                 # drain-riser UPPER spine blank height (to the top of its X1 riser tab)
LOWSP_W = _r5dn(cwp.LOW_SPINE_X[1] - cwp.LOW_SPINE_X[0])        # drain-riser LOWER spine length
LOWSP_H = round(cwp.LOW_SPINE_Z[1] - cwp.LOW_SPINE_Z[0])        # drain-riser LOWER spine height
SUPPORT_BOARDS = cwp.support_board_specs()                     # pump-run side boards — the 3D builder's own list
PUMPRUN_H = {b["side"]: round(b["z"][1] - b["z"][0]) for b in SUPPORT_BOARDS}
PAIR_BLOCK_W = max(math.ceil(k["block"][1] - k["block"][0]) for b in SUPPORT_BOARDS for c in b["clips"] + b["extra_clips"] + b["run_clips"] if (k := c["kw"]).get("block"))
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
                                       b1 - em.EP_PLY_Z0) for a0, a1, b0, b1 in em.ep_backing_notches() + em.ep_strap_slots()],
           **{_board_label(b): _board_cuts(b) for b in SUPPORT_BOARDS}}

# ── EP electrical backboard — DERIVED from the electrical model's ply extents (single source: the
#    gear-column geometry + a 12mm ply margin each side, matching generate_electrical_model.py).
EP_BACK_W = _r5up(EP_COL_W + 24)                         # 425  — overlay blank: EP column + 12mm margin each side (424), rounded up
EP_BACK_H = _r5up((EP_H_HI - BA_H_LO) + 24)              # 1425 — overlay blank: gear span + 12mm top/bottom (1424), rounded up
EP_LIP_L, EP_LIP_R = EP_LIP_TOP_L - em.EP_PLY_Z0, EP_LIP_TOP_R - em.EP_PLY_Z0   # the side lips run on past the backboard, for the fan converters' cross-member

STOCK_8x4 = (1219, 2438)     # nominal 4'×8' sheet
STOCK_HD = (1220, 2440)      # Home-Depot-stated 4'×8' for the SANDEPLY / UV-white lines

# ── the plywood registry ────────────────────────────────────────────────────────────────────
# Each GROUP shares one (grade, thickness) → its parts nest on the same stock. Each part lists its
# CUT PIECES: (label, W_mm, H_mm, qty, where-used). "D" flags a constant-derived dim in the schedule.
GROUPS = [
    dict(gid="A", thick=18, grade='23/32" RTD Southern Yellow Pine exterior sheathing',
         sku="Home Depot 303564747", stock=STOCK_8x4, parts=[
        dict(key="corridor-panel-ply-18", stock=STOCK_8x4, pieces=[
            ("Corridor rear backing board", _YW, BACK_H, 1, f"IBC-corridor plumbing panel rear face; both back edges chamfered {W7_PLY_CHAMFER}mm × 45°, both bottom corners cut {CPANEL_CORNER_CUT}mm × 45°; {len(cwp.REAR_HOLES)} drilled clearance holes (pipe {fmt_dia(2 * cwp.HOLE_R_PIPE)} / cable {fmt_dia(2 * cwp.HOLE_R_CABLE)}, positions on the panel-layout spine views)"),
            ("Drain-riser upper spine", SPINE_W, SPINE_H, 1, "X-port P-clip spine (P-05→X3 / P-03→X4 on its far face, the X1 fill beside them); stepped up at the rear-panel end into a tab for the X1 riser, top edge notched for the X1 check valve"),
            ("Drain-riser lower spine", LOWSP_W, LOWSP_H, 1, "IBC-4 draw riser + waste riser P-clip board (flush clips on its far face); cleated to the rear panel"),
            ("Drain-riser spine cleat", cwp.SPINE_CLEAT_W, 100, len(cwp.LOW_SPINE_CLEAT_Z + cwp.UP_SPINE_CLEAT_Z), "upper (3) + lower (2) spine → rear panel cleats"),
            *((_board_label(b), _BW, PUMPRUN_H[b["side"]], 1, _board_where(b)) for b in SUPPORT_BOARDS),
            ("Mouth spine board", MOUTH_W, MOUTH_H, 1, f"corridor-mouth crossings (DV-01 waste + ACC-01 Blue outlet) P-clip board; stands on the floor sub-plate, cleated to the rear panel; 1 drilled {fmt_dia(2 * cwp.HOLE_R_PIPE)} hole (P-02→ACC-02)"),
            ("Mouth spine rear cleat", cwp.MOUTH_CLEAT[0], cwp.MOUTH_CLEAT[1], 1, "mouth spine → rear panel cleat"),
        ]),
        dict(key="corridor-panel-shirt-ply", stock=STOCK_8x4, pieces=[
            ("Pump-mount shirt", _YW, SHIRT_H, 1, f"backs pumps P-01..P-05 on the corridor panel (vertical column); {len(cwp.SHIRT_HOLES)} drilled clearance holes + {len(cwp.ACC_SHIRT_SLOTS)} band-clamp slots"),
            ("Shirt standoff cleat strip", cwp.SHIRT_CLEAT_W, cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H, 1, f"one {cwp.SHIRT_CLEAT_W}×{cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H} strip, cut to {cwp.SHIRT_CLEAT_N}× {cwp.SHIRT_CLEAT_H}mm, glued in pairs into {cwp.SHIRT_CLEAT_N // cwp.SHIRT_CLEAT_PLIES} two-ply shirt-to-rear-panel spacer blocks"),
        ]),
        dict(key="pinhole-panel-ply-18", stock=STOCK_8x4, npieced=2, pieces=[
            ("Pinhole backing, EP side", PINHOLE_L, PWP_PANEL_H, 1, f"3× Big Blue filters + P-04/SV-02/DV-02 skid row + the low runs (sump suction, corridor drops); 2 pieces butt-jointed at X{PWP_JOINT_X} → the full {PINHOLE_W}×{PWP_PANEL_H} face (>1219 stock width)"),
            ("Pinhole backing, IBC side", PINHOLE_R, PWP_PANEL_H, 1, "the other piece of the wall backing: F-02, F-03, SV-02, DV-02 and ACC-02 mount on it"),
            ("Pipe-clip standoff blocks", *cwp.CLIP_BLOCK_FACE, 1, f"one {fmt_num(cwp.CLIP_BLOCK_FACE[0])}×{fmt_mm(cwp.CLIP_BLOCK_FACE[1])} block under each water-pipe P-clip that stands off its board, and one {fmt_num(PAIR_BLOCK_W)}×{fmt_mm(cwp.CLIP_BLOCK_FACE[1])} block under each two clips side by side (18mm, stacked or cut to depth for the wider standoffs) — cut from this group's OFFCUTS, no extra stock"),
        ]),
        dict(key="panel-bottom-apron", stock=STOCK_8x4, pieces=[
            ("Apron fixed base (full width)", APR_BASE_W, APR_BASE_H, 1, "FIXED full-width base Z8–130 (on the floor-anchor sub-plate), continuous across the door bottom — never moves; 18mm, flat-black interior; hingepanel Sheet 16"),
            ("Near pull-out apron strip", APR_NEAR_W, APR_STRIP_H, 1, "REMOVABLE corner strip, near corner — 170mm to the tip of its 45° bottom chamfer, top lip butt; profile on hingepanel Sheet 16"),
            ("Far pull-out apron strip", APR_FAR_W, APR_STRIP_H, 1, "REMOVABLE corner strip, far corner; profile on hingepanel Sheet 16"),
            ("Near leaf lip cleat B1", APR_LIP_NEAR_W, APR_LIP_H, 1, "ply downstand under the leaf, near corner (stile → jamb) — screwed up into the 2×2 bottom beam; Sheet 16 Detail E"),
            ("Fixed lip cleat", APR_LIP_FIXED_W, APR_LIP_H, 1, "ply downstand under the FIXED left box (Yd0 → box end) — screwed up into the box bottom; Sheet 16"),
            ("Far leaf lip cleat B1", APR_LIP_FAR_W, APR_LIP_H, 1, "ply downstand under the leaf, far corner, on to the pivot line; Sheet 16 Detail E"),
            ("Near strip batten B2", APR_NEAR_W, APR_B2_H, 1, "flat ply batten on the strip exterior face (coplanar with B1), near corner — carries the exterior span latches; Sheet 16 Detail F"),
            ("Far strip batten B2", APR_B2_FAR_W, APR_B2_H, 1, "flat ply batten on the strip exterior face, far corner; Sheet 16 Detail F"),
            ("Pivot-corner leaf plate", *APR_PIV_LEAF, 1, "swings on the far lip cleat B1 over the fixed base; trim to 146mm high; Sheet 16 Detail H"),
            ("Pivot-corner fixed plate + cleat", *APR_PIV_FIXED, 2, "two equal pieces past the pivot line: the plate on the base top, the cleat lapping both on the door side; Sheet 16 Detail H"),
        ]),
        dict(key="panel-fanb-ply", stock=STOCK_8x4, pieces=[
            ("Fan-B swinging mount panel", FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT, 1, "swinging near-corner panel carrying the fan (set into the near corner bay; travels with the hinge leaf)"),
        ]),
    ]),
    dict(gid="B", thick=18, grade="18mm UV-coated white hardwood (Swaner)",
         sku="Home Depot 302874373", stock=STOCK_HD, parts=[
        dict(key="shelf-phenolic-ply", stock=STOCK_HD, pieces=[
            ("Chem-prep shelf board", SHELF_W, SHELF_DEPTH, 1, "fold-down chemistry-prep work surface (pinhole wall)"),
        ]),
        dict(key="panel-fanb-ply", stock=STOCK_HD, pieces=[
            ("Cooler stowage base", 350, WALKWAY_NEAR_WIDE_W, 1, "evap-cooler transit stow base — sits on the near walkway at the pinhole wall, under the turned cooler, 2× ratchet straps (walkway Sheet 1); on the UV-white sheet so the SYP packs onto 3 sheets"),
        ]),
        dict(key="ep-backing-panel", stock=STOCK_HD, pieces=[
            ("EP electrical backboard", EP_BACK_W, EP_BACK_H, 1, "interior wall electrical backboard — MPPT / battery / inverter / disconnects / IP65 box (gear-column ply from the electrical model; finish-agnostic → shares the chem-shelf UV-white sheet); drill the wall-stud and lip-screw holes from Electrical Sheet 5" + _cuts_note(CUTOUTS["EP electrical backboard"][:len(em.ep_backing_notches())]).replace("valve cutout", "cantilever-plate notch") + "; 4 battery-strap slots, 2 grooves in the back (Electrical Sheet 5)"),
            ("EP side lip, shelf side (splash wall)", em.EP_SPLASH_D, EP_LIP_L, 1, f"−X side lip beside the chem shelf, as deep as the shelf — splash wall between the shelf chemistry and the DC gear; UV-white face toward the shelf, edges sealed; 9mm rebates for the two cross-members; above Z{fmt_num(em.EP_TOP_Z)} only a {EP_TONGUE_YD - EQPANEL_T}–{em.EP_LIP_D}mm tongue is left, measured from the back edge (Electrical Sheet 10)"),
            ("EP side lip, far side", em.EP_LIP_D, EP_LIP_R, 1, f"+X side lip; front edge cut back 18mm where the fascia laps it (Z{fmt_num(em.EP_FASCIA_Z0 - EP_FASCIA_CLR)}–{fmt_num(em.EP_FASCIA_Z0 + em.EP_FASCIA_H + EP_FASCIA_CLR)}); 9mm rebates for the two cross-members; {em.EP_LIP_VALVE_NOTCH_D}mm-deep relief on the front edge, Z{BV05_Z - em.EP_LIP_VALVE_NOTCH_HALF}–{BV05_Z + em.EP_LIP_VALVE_NOTCH_HALF} (BV-05 handle)"),
            ("EP fascia (switch panel)", em.EP_FASCIA_W, em.EP_FASCIA_H, 1, f"laps the far lip and butts against the splash wall, 2× #8 × 2in to each; carries the switch row (main · PV · Cct-E · pumps) in {len(em.EP_FASCIA_HOLES)}× Ø{M6006_HOLE_D} holes + the interior E-stop window and the fan switches' {FAN_SW_WINDOW_W} × {FAN_SW_WINDOW_H}mm window; pilot the switch screws, only 3mm of ply is left beside each hole"),
            ("EP contactor block", CONTACTOR_BLOCK[2], CONTACTOR_BLOCK[3], 1, "under the battery contactor: 4 M6 tee-nuts from its back, 4× #8 × 1-1/4in from the backboard's back"),
            ("EP MPPT cross-member", em.EP_XM_W, em.EP_MPPT_XM_H, 1, f"MPPT 100/50 + the D/F relay block surface-mount on it; seated 9mm into both lips; {len(em.MPPT_XM_HOLES)} drilled PV-lead holes"),
            ("EP fan converter cross-member", em.EP_XM_W, FAN_XM_H, 1, f"the two fan converters and their output fuses; seated 9mm into both lips; upper shelf-side corner cut away {FAN_XM_CUT_X - em.EP_PLY_X0 - 9} × {fmt_mm(EP_LIP_TOP_R - EP_LIP_TOP_L)} for the shore charger's AC line (Electrical Sheet 10)"),
            ("EP battery shelf", BA_PACK_W, BA_D, 1, f"carries the optional 2nd battery pack over pack 1; {BA_SHELF_FUSE_SLOT[1] - BA_SHELF_FUSE_SLOT[0]} × {BA_SHELF_FUSE_SLOT[3] - BA_SHELF_FUSE_SLOT[2]}mm slot over the main fuse"),
        ]),
    ]),
]

# dims that DERIVE from a tbs_constants value (shown with a ᴰ marker in the schedule)
_DERIVED = {APR_LIP_FAR_W, APR_B2_FAR_W, *APR_PIV_LEAF, *APR_PIV_FIXED, PINHOLE_W, PINHOLE_L, PINHOLE_R, PWP_PANEL_H, APR_BASE_W, APR_BASE_H, APR_NEAR_W, APR_FAR_W, APR_STRIP_H,
            SHELF_W, SHELF_DEPTH, EP_BACK_W, EP_BACK_H, em.EP_SPLASH_D, EP_LIP_L, EP_LIP_R, FAN_XM_H, em.EP_LIP_D, em.EP_XM_W, em.EP_FASCIA_W, em.EP_FASCIA_H, *CONTACTOR_BLOCK[2:], em.EP_MPPT_XM_H,
            BA_PACK_W, BA_D,
            _YW, _BW, BACK_H, SHIRT_H, SPINE_W, SPINE_H, LOWSP_W, LOWSP_H,
            cwp.SHIRT_CLEAT_W, cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H,
            *PUMPRUN_H.values(), MOUTH_W, MOUTH_H, FAN_B_BAND_W_CUT, FAN_B_BAND_H_CUT}

CUT_MARGIN = 6       # saw kerf reserved between adjacent pieces (mm)
BADGE_R = 40         # cut-order badge radius (mm on the sheet)
BADGE_MASK = dict(boxstyle="square,pad=0", fc="white", ec="none")   # numeral sits on the badge's white disc, not the cut line
FIT_TOL = 0          # a piece must fit its free rect exactly — any slack cuts it short at a sheet edge or into a
#                      neighbor. The saw blade is separate: CUT_MARGIN reserves the kerf between pieces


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

# A thin guillotine strip packed with small pieces is too dense to read at nesting scale (its cut badges and
# leaders pile up): Sheet 2 shows each such band as one offcut and Sheet 3 enlarges it with its own cuts.
BAND_SMALL = 4 * BADGE_R   # a band's short side and every piece in it at most this (two badges can't sit along it)


def _regions(w0, h0, segs):
    """Every guillotine region of a sheet as ((x0, y0, x1, y1), [cut numbers inside it]) — cut_plan lists the cuts
    depth-first, so a region's cuts are one contiguous run starting with the cut that splits it."""
    out = []

    def rec(x0, y0, x1, y1, i):
        start = i
        if i < len(segs):
            sx0, sy0, sx1, sy1 = segs[i]
            vert = abs(sx0 - sx1) < _E and x0 + _E < sx0 < x1 - _E and abs(sy0 - y0) < _E and abs(sy1 - y1) < _E
            hor = abs(sy0 - sy1) < _E and y0 + _E < sy0 < y1 - _E and abs(sx0 - x0) < _E and abs(sx1 - x1) < _E
            if vert:
                i = rec(x0, y0, sx0, y1, i + 1)
                i = rec(sx0, y0, x1, y1, i)
            elif hor:
                i = rec(x0, y0, x1, sy0, i + 1)
                i = rec(x0, sy0, x1, y1, i)
        out.append(((x0, y0, x1, y1), list(range(start + 1, i + 1))))
        return i

    rec(0, 0, w0, h0, 0)
    return out


def _detail_bands():
    """The dense bands: (sheet letter, group, sheet pieces, region, band pieces, band cuts as (cut number,
    segment), band name e.g. "C1"). A band is a guillotine region whose short side and every piece are
    at most BAND_SMALL, holding ≥2 pieces and ≥2 cuts, and not inside another band."""
    bands = []
    for g, bins in PACKED:
        w0, h0 = g["stock"]
        for i, pl in enumerate(bins):
            _n, segs = cut_plan(w0, h0, pl)
            taken = []
            for (x0, y0, x1, y1), nums in sorted(_regions(w0, h0, segs), key=lambda rg: -(rg[0][2] - rg[0][0]) * (rg[0][3] - rg[0][1])):
                pcs = [p for p in pl if p[0] < x1 and p[0] + p[2] > x0 and p[1] < y1 and p[1] + p[3] > y0]
                if (min(x1 - x0, y1 - y0) > BAND_SMALL or len(pcs) < 2 or len(nums) < 2
                        or max(max(p[2], p[3]) for p in pcs) > BAND_SMALL
                        or any(t[0] <= x0 and x1 <= t[2] and t[1] <= y0 and y1 <= t[3] for t in taken)):
                    continue
                over = [p for p in pcs if p[0] < x0 - _E or p[1] < y0 - _E
                        or p[0] + p[2] > x1 + FIT_TOL + _E or p[1] + p[3] > y1 + FIT_TOL + _E]
                assert not over, f"pieces {over} run past band {(x0, y0, x1, y1)} by more than FIT_TOL"
                taken.append((x0, y0, x1, y1))
                bands.append((_SHEET_LETTERS[g["gid"]][i], g, pl, (x0, y0, x1, y1), pcs,
                              [(n, segs[n - 1]) for n in nums]))
    return [b + (f"{b[0]}{sum(1 for o in bands[:k + 1] if o[0] == b[0])}",) for k, b in enumerate(bands)]


BANDS = _detail_bands()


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
_LBL_FS = 7.0              # in-box piece name
_DIM_FS = 6.5              # in-box W×H
_LEAD_FS = 7.0             # leader callout (name + W×H)
_BADGE_FS = 6.0            # cut-order number
_LBL_SHRINK = (1.0, 0.93, 0.86)   # in-box label font steps (7 → 6pt floor) when badges hem it in
_HEAD_FS, _SUB_FS = 11.0, 7.5
LEAD_WRAP = 20             # characters per leader-callout line (keeps the label column narrow)
LEAD_STUB_PT = 10          # leader run from the sheet edge out to its label column
LEAD_GAP_LINES = 1.0       # clear space between stacked leader callouts, in callout lines
SHEET_GAP_PT = 22          # clear space between a sheet (or its label column) and the next sheet
ROW_GAP_PT = 28            # clear space between rows of sheets
_PAD_PT = 6                # breathing room inside a box before a label is deemed not to fit
INF_COST = 1e9             # a leader crossing another leader outweighs any amount of leader length
BADGE_HIT_MM = 250         # a leader through a badge or cut-out costs as much as this much extra drop


def _txt_wh(renderer, s, fs):
    w, h, _dsc = renderer.get_text_width_height_descent(s, FontProperties(family="monospace", size=fs), False)
    return w, h


def _block_wh(renderer, text, fs, linespacing=1.3):
    lines = text.split("\n")
    lh = _txt_wh(renderer, "Ag", fs)[1]
    return max(_txt_wh(renderer, ln, fs)[0] for ln in lines), lh * (1 + linespacing * (len(lines) - 1))


def _wrap_fit(renderer, label, fs, avail_line_px, avail_stack_px, extra_lines=1):
    """Fewest-line wrap of `label` whose widest line fits `avail_line_px` and whose stack
    (lines + extra_lines for the dims) fits `avail_stack_px`. None if it can't fit at all."""
    pad = renderer.points_to_pixels(_PAD_PT)
    aw, ah = avail_line_px - pad, avail_stack_px - pad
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


def _label_plan(renderer, pl, mm_px):
    """Split one sheet's pieces at a scale of `mm_px` (mm per px) into in-box labels and leader callouts."""
    inside, leads = [], []
    for (x, yb, w, h, label, rot) in pl:
        short = ("↻ " if rot else "") + label.split(" (")[0]
        dims = f"{fmt_num(w)}×{fmt_num(h)}"
        rotate = h > w * 1.5
        bw, bh = w / mm_px, h / mm_px
        lines = _wrap_fit(renderer, short, _LBL_FS, bh if rotate else bw, bw if rotate else bh)
        if lines is None:
            leads.append((x + w, yb, h, "\n".join(textwrap.wrap(short, LEAD_WRAP, break_on_hyphens=False) + [dims])))
        else:
            inside.append((x, yb, w, h, lines, dims, rotate))
    return inside, leads


def _seg_hits(rect, p, q):
    """True if segment p→q passes through rect (x0, y0, x1, y1) — Liang–Barsky clip."""
    (x0, y0, x1, y1), (px, py), (dx, dy) = rect, p, (q[0] - p[0], q[1] - p[1])
    t0, t1 = 0.0, 1.0
    for d, lo, hi, v in ((dx, x0, x1, px), (dy, y0, y1, py)):
        if d == 0:
            if not lo <= v <= hi:
                return False
            continue
        a, b = sorted(((lo - v) / d, (hi - v) / d))
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1:
            return False
    return True


def _clash(rect, rects, segs):
    """How badly `rect` is blocked: summed overlap area with `rects` plus a full-area penalty per crossing segment."""
    x0, y0, x1, y1 = rect
    area = sum(max(0, min(x1, a1) - max(x0, a0)) * max(0, min(y1, b1) - max(y0, b0)) for a0, b0, a1, b1 in rects)
    return area + sum((x1 - x0) * (y1 - y0) for p, q in segs if _seg_hits(rect, p, q))


def _slide_spot(box, bw, bh, rects, segs):
    """(clash, cx, cy) for a bw×bh label inside piece `box`: the clearest spot, nearest the piece center first."""
    x, y, w, h = box
    sx, sy = max(0, w - bw), max(0, h - bh)
    steps = (0, 0.08, -0.08, 0.16, -0.16, 0.25, -0.25, 0.33, -0.33, 0.42, -0.42, 0.5, -0.5)
    cands = sorted(((fx, fy) for fx in steps for fy in steps), key=lambda f: abs(f[0] * sx) + abs(f[1] * sy))
    best = None
    for fx, fy in cands:
        cx, cy = x + w / 2 + fx * sx, y + h / 2 + fy * sy
        c = _clash((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), rects, segs)
        if best is None or c < best[0]:
            best = (c, cx, cy)
        if c == 0:
            break
    return best


def _crosses(p1, p2, q1, q2):
    o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, q1) * o(p1, p2, q2) < 0 and o(q1, q2, p1) * o(q1, q2, p2) < 0


def _stack_leaders(stack, lx, gap, rects):
    """Stack leader labels down the column at `lx`: each level with its piece where it can be, the tip slid along the
    piece's edge to miss the badges, and the label order shuffled until no leader crosses another."""
    def place(order):
        out, prev, cost = [], INF, 0
        for tipx, yb, h, txt, half in order:
            best = None
            for f in (0.5, 0.3, 0.7, 0.15, 0.85, 0.05, 0.95):
                tip = (tipx, yb + f * h)
                ly = min(tip[1], prev - half)
                on_tip = sum(_seg_hits(b, tip, tip) for b in rects)
                hits = sum(_seg_hits(b, tip, (lx, ly)) for b in rects) - on_tip
                c = (hits + on_tip / 2) * BADGE_HIT_MM + (tip[1] - ly)
                if best is None or c < best[0]:
                    best = (c, tip, ly)
            c, tip, ly = best
            prev = ly - half - gap
            cost += c + sum(_crosses(tip, (lx, ly), t, (lx, y)) for t, y, _ in out) * INF_COST
            out.append((tip, ly, txt))
        return cost, out
    order = sorted(stack, key=lambda t: -(t[1] + t[2] / 2))
    cost, out = place(order)
    improved = True
    while improved:                                             # move any one label to any other slot while it helps
        improved = False
        for i in range(len(order)):
            for j in range(len(order)):
                rest = order[:i] + order[i + 1:]
                trial = rest[:j] + [order[i]] + rest[j:]
                c, o = place(trial)
                if c < cost:
                    order, cost, out, improved = trial, c, o, True
    return out


def _layout(renderer, sheets, mm_px, nrows, pt_px):
    """Lay the sheets out in `nrows` rows at `mm_px`, each followed by its leader-label column;
    returns (width, height, header band, origins, label plans), all in mm."""
    pt_mm = pt_px * mm_px
    plans = [_label_plan(renderer, s[3], mm_px) for s in sheets]
    col_mm = [(LEAD_STUB_PT * pt_mm + max(_block_wh(renderer, t, _LEAD_FS)[0] for *_box, t in leads) * mm_px)
              if leads else 0 for _inside, leads in plans]
    head_mm = (_HEAD_FS + _SUB_FS) * 1.6 * pt_mm
    per_row = -(-len(sheets) // nrows)
    row_h = max(s[2][1] for s in sheets) + head_mm
    origins, width = [], 0
    for i, s in enumerate(sheets):
        if i % per_row == 0:
            x = 0
        origins.append((x, -(i // per_row) * (row_h + ROW_GAP_PT * pt_mm)))
        x += s[2][0] + col_mm[i] + SHEET_GAP_PT * pt_mm
        width = max(width, x)
    height = nrows * row_h + (nrows - 1) * ROW_GAP_PT * pt_mm
    return width, height, head_mm, origins, plans


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — OPTIMIZED NESTING (bin-packed stock sheets, pieces mixed across subsystems)
# ═══════════════════════════════════════════════════════════════════════════════
def draw_sheet2():
    fig = plt.figure(figsize=(22, 9))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.035, 0.11, 0.93, 0.82])
    ax.set_facecolor(C_BG)
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")

    # every physical sheet, in group order, with its sequential buyer letter (A, B, C…)
    #    — the detailed band drawn as ONE offcut, its own cuts left to Sheet 3
    sheets = []
    for g, bins in PACKED:
        letters = _SHEET_LETTERS[g["gid"]]
        for i, pl in enumerate(bins):
            shown, skip = pl, set()
            for b_letter, _g, _pl, (x0, y0, x1, y1), pcs, band_cuts, name in BANDS:
                if b_letter == letters[i]:
                    label = f"Band {name}: {len(pcs)} pieces, see Sheet 3"
                    shown = [p for p in shown if p not in pcs] + [(x0, y0, x1 - x0, y1 - y0, label, False)]
                    skip |= {n for n, _sg in band_cuts}
            sheets.append((letters[i], g["thick"], g["stock"], shown, (pl, skip)))

    # 1) scale: the largest that fits the axes — the label columns are sized in points, so iterate to a fixed point,
    #    and take the row count (1–3) that gives the biggest drawing
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    pt_px = fig.dpi / 72
    ax_w, ax_h = ax.bbox.width, ax.bbox.height
    best = None
    for nrows in range(1, min(3, len(sheets)) + 1):
        mm_px = sum(s[2][0] for s in sheets) / ax_w
        for _ in range(8):
            width, height, head_mm, origins, plans = _layout(r, sheets, mm_px, nrows, pt_px)
            fit = max(width / ax_w, height / ax_h)
            if abs(fit - mm_px) < 1e-3 * mm_px:
                break
            mm_px = fit
        if best is None or mm_px < best[0]:
            best = (mm_px, width, height, head_mm, origins, plans)
    mm_px, width, height, head_mm, origins, plans = best
    pt_mm = pt_px * mm_px
    top = max(s[2][1] for s in sheets) + head_mm
    xl = (width - ax_w * mm_px) / 2 - SHEET_GAP_PT * pt_mm / 2
    yt = top + (ax_h * mm_px - height) / 2
    ax.set_xlim(xl, xl + ax_w * mm_px)
    ax.set_ylim(yt - ax_h * mm_px, yt)

    # 2) grounds + piece rectangles + guillotine cut lines + sheet headers
    total_cuts = 0
    obstacles = []                                              # per sheet: badge + cut-out boxes an in-box label must dodge
    for (letter, thick, stock, pl, (pl_cut, skip)), (ox, oy) in zip(sheets, origins):
        w0, h0 = stock
        rects = []
        obstacles.append(rects)
        used = sum(w * h for (_x, _y, w, h, _l, _r) in pl)
        util = 100 * used / (w0 * h0)
        ncuts, segs = cut_plan(w0, h0, pl_cut)
        total_cuts += ncuts
        ax.add_patch(Rectangle((ox, oy), w0, h0, fc=C_STOCK, ec=C_OUT, lw=1.6, zorder=2))
        for (x, yb, w, h, label, rot) in pl:
            fc = C_STUB if _is_fixed(label) else C_WOOD
            ax.add_patch(Rectangle((ox + x, oy + yb), w, h, fc=fc, ec=C_OUT, lw=1.0, zorder=3))
            for u0, u1, v0, v1 in CUTOUTS.get(label, ()):          # routed valve windows (white = removed)
                cx0, cy0, cw, ch = (v0, u0, v1 - v0, u1 - u0) if rot else (u0, v0, u1 - u0, v1 - v0)
                ax.add_patch(Rectangle((ox + x + cx0, oy + yb + cy0), cw, ch, fc=C_STOCK, ec=C_OUT, lw=0.7,
                                       ls=(0, (3, 1.5)), zorder=4))
                rects.append((ox + x + cx0, oy + yb + cy0, ox + x + cx0 + cw, oy + yb + cy0 + ch))
        placed_badges = []                                      # nudge a badge off any already placed on this sheet
        for n, (sx0, sy0, sx1, sy1) in enumerate(segs, 1):      # guillotine saw cuts, in cut order
            if n in skip:
                continue
            ax.plot([ox + sx0, ox + sx1], [oy + sy0, oy + sy1], color=C_CUT, lw=0.9,
                    ls=(0, (5, 2)), zorder=6)
            vert = abs(sx1 - sx0) < 1                            # slide the badge ALONG its own cut (stays on-sheet)
            lo, hi = (min(sy0, sy1), max(sy0, sy1)) if vert else (min(sx0, sx1), max(sx0, sx1))
            cands = [lo + f * (hi - lo) for f in (0.5, 0.35, 0.65, 0.22, 0.78, 0.1, 0.9, 0.04, 0.96)]
            spots = [(ox + sx0, oy + c) if vert else (ox + c, oy + sy0) for c in cands]
            off = 2 * BADGE_R + 6                                # second tier: just beside the cut, still on its line's side
            spots += [(sx + d, sy) if vert else (sx, sy + d) for sx, sy in spots[:3] for d in (off, -off)]
            end = BADGE_R + 6                                    # third tier: just past either end, on the cut's own line
            spots += [(ox + sx0, oy + v) if vert else (ox + v, oy + sy0) for v in (lo - end, hi + end)
                      if 0 <= v <= (h0 if vert else w0)]
            gap = lambda s: min(((s[0] - px) ** 2 + (s[1] - py) ** 2 for px, py in placed_badges), default=INF)
            bx, by = next((s for s in spots if gap(s) > (2 * BADGE_R + 8) ** 2), max(spots, key=gap))
            placed_badges.append((bx, by))
            rects.append((bx - BADGE_R, by - BADGE_R, bx + BADGE_R, by + BADGE_R))
            ax.add_patch(Circle((bx, by), BADGE_R, fc="white", ec=C_CUT, lw=0.8, zorder=7))
            ax.text(bx, by, str(n), ha="center", va="center", fontsize=_BADGE_FS,
                    fontweight="bold", color=C_CUT, zorder=8, bbox=BADGE_MASK, **FONT)
        sub_y = oy + h0 + _SUB_FS * 0.6 * pt_mm
        ax.text(ox + w0 / 2, sub_y, f"{thick}mm · {w0}×{h0} · {util:.0f}% used · {ncuts} cuts",
                ha="center", va="bottom", fontsize=_SUB_FS, color=C_DIM, **FONT)
        ax.text(ox + w0 / 2, sub_y + _SUB_FS * 1.5 * pt_mm, f"SHEET {letter}", ha="center", va="bottom",
                fontsize=_HEAD_FS, fontweight="bold", color=C_OUT, **FONT)

    # 3) piece labels — leaders first (to the sheet's label column), then the in-box labels slid clear of the
    #    badges, the routed cut-outs and those leader lines
    lh = _txt_wh(r, "Ag", _LBL_FS)[1] * 1.3 * mm_px
    for (letter, thick, stock, _pl, _cut), (ox, oy), (inside, leads), rects in zip(sheets, origins, plans, obstacles):
        w0, h0 = stock
        lx = ox + w0 + LEAD_STUB_PT * pt_mm
        stack = [(ox + tipx, oy + yb, h, txt, _block_wh(r, txt, _LEAD_FS)[1] * mm_px / 2) for tipx, yb, h, txt in leads]
        segs = []
        for tip, ly, txt in _stack_leaders(stack, lx, _LEAD_FS * LEAD_GAP_LINES * pt_mm, rects):
            segs.append((tip, (lx, ly)))
            leader(ax, *tip, lx, ly, txt, fs=_LEAD_FS, color=C_OUT, ha="left",
                   va="center", arrow_style="-", lw=0.6, font=FONT, relpos=(0, 0.5))
        for (x, yb, w, h, lines, dims, rotate) in inside:
            body = "\n".join(lines)
            pad = _PAD_PT * pt_mm
            for k in _LBL_SHRINK:                               # a label boxed in by badges steps its font down
                lfs, dfs = _LBL_FS * k, _DIM_FS * k
                tw = max(_block_wh(r, body, lfs)[0], _txt_wh(r, dims, dfs)[0]) * mm_px + pad
                body_h, dims_h = len(lines) * lh * k, lh * k * _DIM_FS / _LBL_FS
                th = body_h + dims_h + pad
                c, cx, cy = _slide_spot((ox + x, oy + yb, w, h), th if rotate else tw, tw if rotate else th, rects, segs)
                if c == 0:
                    break
            split = (body_h - dims_h) / 2                       # name block above the split, W×H line below it
            if rotate:
                ax.text(cx - split, cy, body, rotation=90, ha="left", va="center",
                        linespacing=1.3, fontsize=lfs, color=C_OUT, **FONT)
                ax.text(cx - split, cy, dims, rotation=90, ha="right", va="center",
                        fontsize=dfs, color=C_DIM, **FONT)
            else:
                ax.text(cx, cy - split, body, ha="center", va="bottom",
                        linespacing=1.3, fontsize=lfs, color=C_OUT, **FONT)
                ax.text(cx, cy - split, dims, ha="center", va="top",
                        fontsize=dfs, color=C_DIM, **FONT)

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


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — ENLARGED BANDS (thin guillotine strips of small pieces, each cut apart in its sheet's order)
# ═══════════════════════════════════════════════════════════════════════════════
_D_FS, _D_DIM_FS, _D_BADGE_FS = 9.0, 8.0, 8.0
D_BADGE_PT = 9             # enlarged-detail badge radius
D_SIDE_IN = 1.1            # detail axes margin either side of the band (room for the height dim)
D_BAND_FRAC = 0.4          # an enlarged band fills at most this share of its panel's height
D_BREAK_FRAC = 0.6         # a band whose pieces fill less than this share of its length is drawn broken past them
D_BREAK_TAIL = 0.25        # waste shown past the last piece before the break, as a share of the pieces' run


def _band_panel(fig, band, row, notes):
    """One enlarged band in the figure-fraction rectangle `row` (left, bottom, width, height): the band with its
    cuts, badges and dims on the right, a locator of its stock sheet on the left, level with the band."""
    letter, g, pl, (ox0, oy0, ox1, oy1), opcs, ocuts, name = band
    w0, h0 = g["stock"]
    rl, rb, rw, rh = row
    turned = oy1 - oy0 > ox1 - ox0              # a tall band is drawn turned 90° so its long side runs across the panel
    if turned:
        x0, y0, x1, y1 = 0.0, 0.0, oy1 - oy0, ox1 - ox0
        pcs = [(yb - oy0, ox1 - (x + w), h, w, label, rot) for (x, yb, w, h, label, rot) in opcs]
        cuts = [(n, (sy0 - oy0, ox1 - sx0, sy1 - oy0, ox1 - sx1)) for n, (sx0, sy0, sx1, sy1) in ocuts]
    else:
        x0, y0, x1, y1, pcs, cuts = ox0, oy0, ox1, oy1, opcs, ocuts
    run = max(p[0] + p[2] for p in pcs) - x0
    xb = x0 + run * (1 + D_BREAK_TAIL) if run < D_BREAK_FRAC * (x1 - x0) else x1   # drawn length (break past the pieces)
    cuts = [(n, (sx0, sy0, min(sx1, xb), sy1)) if abs(sy1 - sy0) < _E else (n, (sx0, sy0, sx1, sy1)) for n, (sx0, sy0, sx1, sy1) in cuts]
    ax = fig.add_axes([rl + rw * 0.22, rb, rw * 0.78, rh])
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    aw_in, ah_in = ax.bbox.width / fig.dpi, ax.bbox.height / fig.dpi
    bw, bh = x1 - x0, y1 - y0
    mm_in = max((xb - x0) / (aw_in - 2 * D_SIDE_IN), bh / (ah_in * D_BAND_FRAC))
    pt_mm = mm_in / 72
    mm_px = mm_in / fig.dpi
    top = max(y1, max(p[1] + p[3] for p in pcs))
    ax.set_xlim((x0 + xb) / 2 - aw_in * mm_in / 2, (x0 + xb) / 2 + aw_in * mm_in / 2)
    ax.set_ylim(top - ah_in * mm_in, top)

    ax.add_patch(Rectangle((x0, y0), xb - x0, bh, fc=C_STOCK, ec=C_OUT if xb == x1 else "none", lw=1.6, zorder=2))
    if xb < x1:                                 # broken band: three outline sides + a zigzag break at the drawn end
        ax.plot([xb, x0, x0, xb], [y0, y0, y1, y1], color=C_OUT, lw=1.6, zorder=2)
        zz = bh / 4
        ax.plot([xb, xb, xb + zz / 2, xb - zz / 2, xb, xb], [y0, y0 + bh / 2 - zz, y0 + bh / 2 - zz / 3,
                                                            y0 + bh / 2 + zz / 3, y0 + bh / 2 + zz, y1],
                color=C_OUT, lw=1.0, zorder=2)
    for (x, yb, w, h, label, rot) in pcs:
        ax.add_patch(Rectangle((x, yb), w, h, fc=C_STUB if _is_fixed(label) else C_WOOD, ec=C_OUT, lw=1.2, zorder=3))
        name_txt = ("↻ " if rot else "") + label
        rotate = h > w * 1.5
        fit = _wrap_fit(r, name_txt, _D_FS, (h if rotate else w) / mm_px, (w if rotate else h) / mm_px)
        lines = fit or textwrap.wrap(name_txt, LEAD_WRAP)
        cx, cy = x + w / 2, yb + h / 2
        if rotate:
            ax.text(cx, cy, "\n".join(lines), rotation=90, ha="left", va="center", linespacing=1.2,
                    fontsize=_D_FS, color=C_OUT, **FONT)
            ax.text(cx, cy, f"{fmt_num(w)}×{fmt_num(h)}", rotation=90, ha="right", va="center",
                    fontsize=_D_DIM_FS, color=C_DIM, **FONT)
        else:
            ax.text(cx, cy, "\n".join(lines), ha="center", va="bottom", linespacing=1.2,
                    fontsize=_D_FS, color=C_OUT, **FONT)
            ax.text(cx, cy, f"{fmt_num(w)}×{fmt_num(h)}", ha="center", va="top",
                    fontsize=_D_DIM_FS, color=C_DIM, **FONT)

    # cuts, numbered in the sheet's own order; each badge sits just past an end of its cut — alternate ends by
    # position so cuts one kerf apart never share a side
    br = D_BADGE_PT * pt_mm
    lo_y, hi_x = y0 - 2 * br, xb
    for k, (n, (sx0, sy0, sx1, sy1)) in enumerate(sorted(cuts, key=lambda c: (c[1][0], c[1][1]))):
        ax.plot([sx0, sx1], [sy0, sy1], color=C_CUT, lw=1.4, ls=(0, (6, 2)), zorder=6)
        vert = abs(sx1 - sx0) < _E
        far = k % 2 == 0
        if vert:
            end = max(sy0, sy1, top) if far else min(sy0, sy1)
            bx, by = sx0, end + (1.5 * br if far else -1.5 * br)
            ax.plot([sx0, bx], [max(sy0, sy1) if far else end, by], color=C_CUT, lw=0.8, ls=(0, (2, 2)), zorder=6)
        else:
            end = max(sx0, sx1) if far else min(sx0, sx1)
            bx, by = end + (1.5 * br if far else -1.5 * br), sy0
            ax.plot([end, bx], [sy0, by], color=C_CUT, lw=0.8, ls=(0, (2, 2)), zorder=6)
        ax.add_patch(Circle((bx, by), br, fc="white", ec=C_CUT, lw=1.0, zorder=7))
        ax.text(bx, by, str(n), ha="center", va="center", fontsize=_D_BADGE_FS, fontweight="bold",
                color=C_CUT, zorder=8, bbox=BADGE_MASK, **FONT)
        lo_y, hi_x = min(lo_y, by - br), max(hi_x, bx + br)

    # dimensions along the band's long side (each piece, then the band), the short side beside it
    dim_y = lo_y - _D_DIM_FS * 1.5 * pt_mm
    if bw >= bh:
        for (x, yb, w, h, label, rot) in sorted(pcs):
            draw_dim_h(ax, x, x + w, dim_y, f"{fmt_num(w)}mm", fs=_D_DIM_FS, above=False, font=FONT)
        dim_y -= _D_DIM_FS * 3.5 * pt_mm
        draw_dim_h(ax, x0, xb, dim_y, f"{fmt_num(bw)}mm BAND" + (" (broken — waste past the pieces)" if xb < x1 else ""),
                   fs=_D_DIM_FS, above=False, font=FONT)
        draw_dim_v(ax, hi_x + _D_DIM_FS * 3 * pt_mm, y0, y1, f"{fmt_num(bh)}mm", fs=_D_DIM_FS, right=True, font=FONT)
    else:
        dim_x = hi_x + _D_DIM_FS * 1.5 * pt_mm
        for (x, yb, w, h, label, rot) in sorted(pcs, key=lambda p: p[1]):
            draw_dim_v(ax, dim_x, yb, yb + h, f"{fmt_num(h)}mm", fs=_D_DIM_FS, right=True, font=FONT)
        draw_dim_v(ax, dim_x + _D_DIM_FS * 5 * pt_mm, y0, y1, f"{fmt_num(bh)}mm BAND", fs=_D_DIM_FS, right=True,
                   font=FONT)
        draw_dim_h(ax, x0, x1, dim_y, f"{fmt_num(bw)}mm", fs=_D_DIM_FS, above=False, font=FONT)

    if notes:
        draw_notes(ax, notes, min(x0, (x0 + xb) / 2 - aw_in * mm_in * 0.35), dim_y - _D_DIM_FS * 4 * pt_mm,
                   _D_FS * 1.5 * pt_mm, fs=7.5, title_fs=8.0, width=max(xb - x0, aw_in * mm_in * 0.7), color=C_OUT,
                   title_color=C_OUT, border_color=C_DIM, font=FONT)

    # center the panel's content in its axes
    fig.canvas.draw()
    frame = {ax.patch, ax.xaxis, ax.yaxis, ax.title, ax._left_title, ax._right_title, *ax.spines.values()}
    ext = [a.get_window_extent(r) for a in ax.get_children() if a not in frame]
    lo, hi = min(e.y0 for e in ext), max(e.y1 for e in ext)
    shift = ((ax.bbox.y0 + ax.bbox.y1) / 2 - (lo + hi) / 2) * mm_px
    ax.set_ylim(ax.get_ylim()[0] - shift, ax.get_ylim()[1] - shift)
    ax.set_title(f"BAND {name} — SHEET {letter}, cuts {cuts[0][0]}–{cuts[-1][0]} of {len(cut_plan(w0, h0, pl)[1])} "
                 f"· {fmt_num(ox1 - ox0)}×{fmt_num(oy1 - oy0)}mm offcut" + (" (shown turned 90°)" if turned else ""), fontsize=_HEAD_FS, fontweight="bold", color=C_OUT,
                 y=(hi + shift / mm_px - ax.bbox.y0) / ax.bbox.height, pad=_HEAD_FS, **FONT)

    # locator: the whole stock sheet, the band picked out, its callout box level with the enlarged band
    m = BADGE_R * 2
    loc_top = ax.transData.transform((x0, top))[1] / fig.bbox.height
    ax_l = fig.add_axes([rl, rb, rw * 0.18, loc_top - rb], anchor="NW")
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.axis("off")
    ax_l.add_patch(Rectangle((0, 0), w0, h0, fc=C_STOCK, ec=C_OUT, lw=1.2, zorder=2))
    for (x, yb, w, h, label, _rot) in pl:
        if (x, yb, w, h, label, _rot) not in opcs:
            ax_l.add_patch(Rectangle((x, yb), w, h, fc=C_STUB if _is_fixed(label) else C_WOOD, ec=C_OUT, lw=0.6,
                                     zorder=3))
    ax_l.add_patch(Rectangle((ox0, oy0), ox1 - ox0, oy1 - oy0, fc=C_CUT, ec=C_CUT, lw=1.2, zorder=4))
    ax_l.add_patch(Rectangle((ox0 - m / 2, oy0 - m / 2), ox1 - ox0 + m, oy1 - oy0 + m, fill=False, ec=C_CUT, lw=1.0,
                             ls=(0, (4, 2)), zorder=5))
    ax_l.set_xlim(-m, w0 + m)
    ax_l.set_ylim(-m, max(h0, oy1 + m / 2))
    ax_l.set_title(f"SHEET {letter} — LOCATOR\n{g['thick']}mm · {w0}×{h0}", fontsize=_HEAD_FS - 1,
                   fontweight="bold", color=C_OUT, **FONT)
    fig.add_artist(ConnectionPatch(xyA=(ox1 + m / 2, oy1 + m / 2), coordsA=ax_l.transData, xyB=(x0, top),
                                   coordsB=ax.transData, color=C_CUT, lw=0.8, ls=(0, (4, 3)), zorder=1))


def draw_sheet3():
    fig = plt.figure(figsize=(22, 9))
    fig.patch.set_facecolor(C_BG)
    rows = len(BANDS)
    band_top, band_bot = 0.89, 0.13
    rh = (band_top - band_bot) / rows
    notes = [
        "CUTTING A BAND:",
        "1. Each band is an offcut freed by its stock sheet's earlier cuts (Sheet 2). Saw it apart in the numbered "
        "order; the numbers continue that sheet's sequence.",
        f"2. Cuts paired {CUT_MARGIN}mm apart bracket the saw-kerf allowance between neighboring pieces.",
    ]
    for k, band in enumerate(BANDS):
        _band_panel(fig, band, (0.035, band_top - (k + 1) * rh, 0.93, rh), notes if k == rows - 1 else None)

    names = ", ".join(b[6] for b in BANDS)
    fig.text(0.5, 0.975, "PLYWOOD NESTING — ENLARGED BANDS",
             ha="center", fontsize=14, fontweight="bold", color=C_OUT, **FONT)
    fig.text(0.5, 0.952, f"thin strips of small pieces shown on Sheet 2 as one offcut each ({names}) · "
             f"dashed red = saw cut, circled number = cutting order · shaded = FIXED piece",
             ha="center", fontsize=8.5, color=C_DIM, **FONT)

    ax_tb = fig.add_axes([0.035, 0.02, 0.93, 0.08])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 3 OF {TOTAL_SHEETS}", drawing_title="PLYWOOD CUT SHEETS",
                subtitle=f"ENLARGED BANDS — {names}",
                scale_note="ENLARGED DETAIL · PIECES TO SCALE · ALL DIMS IN mm",
                doc_id="TBS-001 · Plywood Cut Sheets", height=0.92)
    _save(fig, "plywood-cutsheets-sheet3.png", tight=False)

if __name__ == "__main__":
    print("Generating plywood cut sheets...")
    draw_sheet1()
    draw_sheet2()
    if BANDS:
        draw_sheet3()
    print("Done.")
