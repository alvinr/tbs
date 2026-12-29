# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ply_cut.py — the plywood cut plan: every piece with its size and where it goes, packed onto the stock sheets, and each sheet's saw cuts in order."""
import math

import corridor_at as cp
import electrical_at as em
from tbs_constants import (APRON_B2_H, APRON_BASE_BLANK, APRON_FAR_BLANK, APRON_LIP_DROP, APRON_NEAR_BLANK, APRON_PIVOT_FIXED_BLANK, APRON_PIVOT_LAP,
                           APRON_PIVOT_LEAF, APRON_PIVOT_LEAF_BLANK, APRON_STRIP_FAR, BA_D, BA_H_LO, BA_PACK_W, BA_SHELF_FUSE_SLOT, BV05_Z,
                           CONTACTOR_BLOCK, CPANEL_CORNER_CUT, EP_COL_W, EP_FASCIA_CLR, EP_H_HI, EP_LIP_TOP_L, EP_LIP_TOP_R, EP_TONGUE_YD, EQPANEL_T,
                           FAN_B_BAND_H_CUT, FAN_B_BAND_W_CUT, FAN_SW_WINDOW_H, FAN_SW_WINDOW_W, FAN_XM_CUT_X, FAN_XM_H, HP_FIXED_BOX_YD1,
                           HP_JAMB_YD_L, HP_STILE_YD0, MPPT_XM_H, M6006_HOLE_D, PWP_JOINT_X, PWP_PANEL_H, PWP_PANEL_X0, PWP_PANEL_X1, SHELF_DEPTH, SHELF_W,
                           W7_PLY_CHAMFER, WALKWAY_NEAR_WIDE_W, math)
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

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
APR_BASE_W  = _r5up(APRON_BASE_BLANK[0])            # 2365 — fixed full-width base width (2362)
APR_BASE_H  = _r5up(APRON_BASE_BLANK[1])            # 125  — base height (122, sub-plate top → 10mm under the cage)
APR_NEAR_W  = _r5up(APRON_NEAR_BLANK[0])            # 655  — near pull-out strip width (653)
APR_FAR_W   = _r5up(APRON_FAR_BLANK[0])             # 455  — far pull-out strip width (453)
APR_STRIP_H = _r5up(APRON_NEAR_BLANK[1])            # 170  — pull-out strip height, chamfer bottom → leaf bottom, both strips
APR_LIP_H   = _r5up(APRON_LIP_DROP)                    # 40 — lip cleat B1 height (the 36mm downstand under the leaf; Sheet 16 Detail E)
APR_LIP_NEAR_W  = _r5up(HP_JAMB_YD_L - HP_STILE_YD0)   # 470 — near leaf lip cleat: free-edge stile → near jamb
APR_LIP_FIXED_W = _r5up(HP_FIXED_BOX_YD1)              # 175 — fixed lip cleat under the fixed left box
APR_LIP_FAR_W = _r5up(APRON_PIVOT_LEAF[1] - APRON_STRIP_FAR[0])   # 575 — far leaf lip cleat: far jamb → pivot line
APR_B2_FAR_W  = _r5up(APRON_FAR_BLANK[0] - APRON_PIVOT_LAP)  # 420 — far batten, short of the pivot corner's backing
APR_PIV_LEAF  = tuple(_r5up(v) for v in APRON_PIVOT_LEAF_BLANK)    # (125, 150) — pivot-corner plate on the leaf
APR_PIV_FIXED = tuple(_r5up(v) for v in APRON_PIVOT_FIXED_BLANK)   # (70, 155) — pivot-corner fixed plate + its cleat
APR_B2_H    = _r5up(APRON_B2_H)                         # 55 — strip batten B2 height (54, Z188–242; coplanar with B1, carries the span latches)

# ── corridor plumbing-panel pieces — DERIVED from the 3D corridor water-panel model (single source:
#    the cut sizes TRACK the model and can't drift). yw = corridor clear Yd width; bw = board X length.
_YW = cp.YW_CUT                                                # 165  — shirt + rear-panel board Yd width (single source: cp.YW_CUT)
_BW = cp.BW_CUT                                                # 395  — pump-run board length (single source: cp.BW_CUT)
BACK_H = cp.PH_CUT                                            # rear backing board height (single source: cp.PH_CUT)
SHIRT_H = round(cp.PANEL_TOP_Z - cp.SHIRT_Z0)               # 1575 — shirt height (top at the Fan-A window)
SPINE_W = _r5up(cp.SPINE_X_END - cp.SPINE_X0)              # 615  — fin blank, rear-panel back face → end-wall end (rounds up, trimmed to fit)
SPINE_H = round(cp.X1_TAB_Z1 - cp.SPINE_Z0)                 # drain-riser UPPER spine blank height (to the top of its X1 riser tab)
LOWSP_W = _r5dn(cp.LOW_SPINE_X[1] - cp.LOW_SPINE_X[0])        # drain-riser LOWER spine length
LOWSP_H = round(cp.LOW_SPINE_Z[1] - cp.LOW_SPINE_Z[0])        # drain-riser LOWER spine height
SUPPORT_BOARDS = cp.support_board_specs()                     # pump-run side boards — the 3D builder's own list
PUMPRUN_H = {b["side"]: round(b["z"][1] - b["z"][0]) for b in SUPPORT_BOARDS}
PAIR_BLOCK_W = max(math.ceil(k["block"][1] - k["block"][0]) for b in SUPPORT_BOARDS for c in b["clips"] + b["extra_clips"] + b["run_clips"] if (k := c["kw"]).get("block"))
MOUTH_W = _r5dn(cp.MOUTH_SPINE_X[1] - cp.MOUTH_SPINE_X[0])     # mouth spine board length
MOUTH_H = round(cp.MOUTH_SPINE_Z[1] - cp.MOUTH_SPINE_Z[0])      # mouth spine height (floor-standing)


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
            ("Corridor rear backing board", _YW, BACK_H, 1, f"IBC-corridor plumbing panel rear face; both back edges chamfered {W7_PLY_CHAMFER}mm × 45°, both bottom corners cut {CPANEL_CORNER_CUT}mm × 45°; {len(cp.REAR_HOLES)} drilled clearance holes (pipe {fmt_dia(2 * cp.HOLE_R_PIPE)}, the X3 hose's {fmt_dia(2 * cp.X3_HOLE_R)}; the X3 and X4 hoses' holes sawn open to the far edge; positions on Support detail Sheet 5)"),
            ("Drain-riser upper spine", SPINE_W, SPINE_H, 1, "X-port P-clip spine (P-05→X3 / P-03→X4 on its far face, the X1 fill beside them); stepped up at the rear-panel end into a tab for the X1 riser, top edge notched for the X1 check valve"),
            ("Drain-riser lower spine", LOWSP_W, LOWSP_H, 1, "IBC-4 draw riser + waste riser P-clip board (flush clips on its far face); cleated to the rear panel"),
            ("Drain-riser spine cleat", cp.SPINE_CLEAT_W, 100, len(cp.LOW_SPINE_CLEAT_Z + cp.UP_SPINE_CLEAT_Z), "upper (3) + lower (2) spine → rear panel cleats"),
            *((_board_label(b), _BW, PUMPRUN_H[b["side"]], 1, _board_where(b)) for b in SUPPORT_BOARDS),
            ("Mouth spine board", MOUTH_W, MOUTH_H, 1, f"corridor-mouth crossings (DV-01 waste + ACC-01 Blue outlet) P-clip board; stands on the floor sub-plate, cleated to the rear panel; 1 drilled {fmt_dia(2 * cp.HOLE_R_PIPE)} hole (P-02→ACC-02)"),
            ("Mouth spine rear cleat", cp.MOUTH_CLEAT[0], cp.MOUTH_CLEAT[1], 1, "mouth spine → rear panel cleat"),
        ]),
        dict(key="corridor-panel-shirt-ply", stock=STOCK_8x4, pieces=[
            ("Pump-mount shirt", _YW, SHIRT_H, 1, f"backs pumps P-01..P-05 on the corridor panel (vertical column); {len(cp.SHIRT_HOLES)} drilled clearance holes + {len(cp.ACC_SHIRT_SLOTS)} band-clamp slots + 1 notch in the far edge for the P-05 line, {fmt_mm(round(cp.X3_NOTCH[1] - cp.X3_NOTCH[0]))} deep × {fmt_mm(cp.X3_NOTCH[3] - cp.X3_NOTCH[2])} high, centered {fmt_mm(cp.EXT_DRAIN_3_H - cp.SHIRT_Z0)} above its foot"),
            ("Shirt standoff cleat strip", cp.SHIRT_CLEAT_W, cp.SHIRT_CLEAT_N * cp.SHIRT_CLEAT_H, 1, f"one {cp.SHIRT_CLEAT_W}×{cp.SHIRT_CLEAT_N * cp.SHIRT_CLEAT_H} strip, cut to {cp.SHIRT_CLEAT_N}× {cp.SHIRT_CLEAT_H}mm, glued in pairs into {cp.SHIRT_CLEAT_N // cp.SHIRT_CLEAT_PLIES} two-ply shirt-to-rear-panel spacer blocks"),
        ]),
        dict(key="pinhole-panel-ply-18", stock=STOCK_8x4, npieced=2, pieces=[
            ("Pinhole backing, EP side", PINHOLE_L, PWP_PANEL_H, 1, f"3× Big Blue filters + P-04/SV-02/DV-02 skid row + the low runs (sump suction, corridor drops); 2 pieces butt-jointed at X{PWP_JOINT_X} → the full {PINHOLE_W}×{PWP_PANEL_H} face (>1219 stock width)"),
            ("Pinhole backing, IBC side", PINHOLE_R, PWP_PANEL_H, 1, "the other piece of the wall backing: F-02, F-03, SV-02, DV-02 and ACC-02 mount on it"),
            ("Pipe-clip standoff blocks", *cp.CLIP_BLOCK_FACE, 1, f"one {fmt_num(cp.CLIP_BLOCK_FACE[0])}×{fmt_mm(cp.CLIP_BLOCK_FACE[1])} block under each water-pipe P-clip that stands off its board, and one {fmt_num(PAIR_BLOCK_W)}×{fmt_mm(cp.CLIP_BLOCK_FACE[1])} block under each two clips side by side (18mm, stacked or cut to depth for the wider standoffs) — cut from this group's OFFCUTS, no extra stock"),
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
            ("EP MPPT cross-member", em.EP_XM_W, MPPT_XM_H, 1, f"MPPT 100/50 + the D/F relay block surface-mount on it; seated 9mm into both lips; {len(em.MPPT_XM_HOLES)} drilled PV-lead holes"),
            ("EP fan converter cross-member", em.EP_XM_W, FAN_XM_H, 1, f"the two fan converters and their output fuses; seated 9mm into both lips; upper shelf-side corner cut away {FAN_XM_CUT_X - em.EP_PLY_X0 - 9} × {fmt_mm(EP_LIP_TOP_R - EP_LIP_TOP_L)} for the shore charger's AC line (Electrical Sheet 10)"),
            ("EP battery shelf", BA_PACK_W, BA_D, 1, f"carries the optional 2nd battery pack over pack 1; {BA_SHELF_FUSE_SLOT[1] - BA_SHELF_FUSE_SLOT[0]} × {BA_SHELF_FUSE_SLOT[3] - BA_SHELF_FUSE_SLOT[2]}mm slot over the main fuse"),
        ]),
    ]),
]

# dims that DERIVE from a tbs_constants value (shown with a ᴰ marker in the schedule)
_DERIVED = {APR_LIP_FAR_W, APR_B2_FAR_W, APR_B2_H, *APR_PIV_LEAF, *APR_PIV_FIXED, PINHOLE_W, PINHOLE_L, PINHOLE_R, PWP_PANEL_H, APR_BASE_W, APR_BASE_H, APR_NEAR_W, APR_FAR_W, APR_STRIP_H,
            SHELF_W, SHELF_DEPTH, EP_BACK_W, EP_BACK_H, em.EP_SPLASH_D, EP_LIP_L, EP_LIP_R, FAN_XM_H, em.EP_LIP_D, em.EP_XM_W, em.EP_FASCIA_W, em.EP_FASCIA_H, *CONTACTOR_BLOCK[2:], MPPT_XM_H,
            BA_PACK_W, BA_D,
            _YW, _BW, BACK_H, SHIRT_H, SPINE_W, SPINE_H, LOWSP_W, LOWSP_H,
            cp.SHIRT_CLEAT_W, cp.SHIRT_CLEAT_N * cp.SHIRT_CLEAT_H,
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
