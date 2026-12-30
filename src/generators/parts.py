#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""parts.py — the UNIFIED PARTS REGISTRY (drift-reduction Phase 5).

The single source of every purchasable item: quantity, type, supplier, unit-cost band, the
verified physical SIZE (folds in component-dimension-audit), and the cyanotype chemistry tiers.

From this ONE source, GENERATED views:
  • master-shopping-list.md — by TYPE, qty summed across systems, grouped by SUPPLIER (procurement).
  • each report's §Parts-List — by SYSTEM (emit_system).
  • component-dimension-audit.md — real-vs-modeled size reconciliation (emit_dimension_audit).
  • chemistry-shopping-list.md — cyanotype-only shopping (emit_chemistry).
costing.py's section totals reconcile to system_total() (lint-gated via costing.py --check-registry).

parts.py is the PROCUREMENT SOURCE OF RECORD (firm low/high item costs); costing.py is the scenario
layer (mid + budgeting bands) on top. Every system here must sum to its costing reconcile target.

# ─────────────────────────────────────────────────────────────────────────────────────────────
# PRICING STATUS: the Aug-2026 full re-price SWEEP IS COMPLETE and CLOSED (2026-10-07) — every system is
# firm on its material drivers, and prices were re-verified on each part touched since. What remains is
# build-time only: firm-at-order fab/bulk-steel quotes (material-now/fab-later rule) + the identity/SKU
# backfill below. Use the worklist workflow when firming a specific row; no standing "re-price all" task.
# The bands below are an April-2026 basis (indicative low/high, pre-quote), and many hardware rows also
# lack a verified identity — no part number, the fit-critical dim (bore/thread/Ø) buried in `spec`, and
# a few carry a SKU whose format doesn't match the named supplier (a McMaster number under a Grainger
# row). Those can't be priced or ordered as-is. The `parts identity` lint advisory surfaces them.
# Workflow for the JS-/account-gated suppliers the web pass can't read (McMaster/Roton/Grainger/…):
# 1. python3 src/generators/build_parts_worklist.py → (re)generates parts-worklist.csv (merges fills)
# 2. fill the new_* columns from your logged-in supplier session (SKU, URL, fit dims, price)
# 3. python3 src/generators/apply_parts_csv.py src/generators/parts-worklist.csv → writes them back here, scoped
# 4. python3 src/generators/parts.py --inject + costing.py --inject + lint.py → cascade + prove
# A band edit cascades automatically (master/report/cost blocks regenerate; costing reconciliation
# gate proves consistency). Update the master header's "Basis:" line when the refresh completes.
# ─────────────────────────────────────────────────────────────────────────────────────────────
"""
from __future__ import annotations
import argparse
import math
import os
import re
from dataclasses import dataclass

import ibc_frame_cutlist as _cut  # the wall hanger's plate sizes
import costing # reconciliation guardrail (EXPECTED) + the cost cascade it still owns
from tbs_constants import PROC_TRAY_LAP_DROP, PROC_TRAY_LAP_DIP, PROC_TRAY_LAP_CLIMB, PROC_TRAY_SHIM_THICK_L, PROC_TRAY_GUTTER_Z_END, PROC_TRAY_SEAMS_X, PROC_TRAY_X_L
from tbs_constants import SPRAY_BAR_N_NOZZLES, SPRAY_BAR_NOZZLE_PITCH, SPRAY_JET_HOLE_D
from tbs_constants import M6006_FLANGE_T, M6006_HOLE_D, M6006_SCREW_P
from tbs_constants import MAG_N_TOTAL, MAG_TAPE_LEN # muslin magnetic mount
from tbs_constants import PDH_PINHOLE_D, PH_D_ALTS, PH_D_RAYLEIGH, LG_R441008, PICKUP_STRAINER_GAP, SNAP_CLIP
from tbs_constants import SKID_BLOCK_SCREW_BITE, IBC_TOTE_MAX_L, IBC_TOTE_MAX_W, IBC_CUT_TUBE_L
from tbs_constants import FILTER_STANDOFF_T, FILTER_STANDOFF_H, FILTER_BRACKET_W, PWP_FILTER_YD, FILTER_WRENCH_GAP
from tbs_constants import PWP_STUD_X, PWP_STUD_Z, WALL_STUD_TAIL, FILTER_SCREW_L, FILTER_SCREW_TIP_IN, FILTER_SCREW_ENGAGE, TEENUT_M6_CBORE_D, TEENUT_M6_CBORE_DEPTH, P04_FOOT_SCREW_TIP_IN, SHELF_HINGE_SCREW_L, SHELF_HINGE_GAUGE, SHELF_HINGE_GAUGE_WALL, SHELF_HINGE_TAIL, SHELF_HINGE_ENGAGE, SHELF_CLEAT_BOLT_L, SHELF_CLEAT_BOLT_TAIL, SHELF_CLEAT_BOLT_TAIL_MAX, SHELF_CLEAT_BOLT_ENGAGE, SHELF_CLEAT_WASHER_N  # flush backs on the pinhole wall
from tbs_constants import SHELF_EDGE_LIP_SCREW_N, SHELF_BACK_LIP_SCREW_N, SHELF_EDGE_LIP_BITE, SHELF_BACK_LIP_BITE, SHELF_LIP_SCREW_PITCH, SHELF_LIP_SCREW_END, SHELF_FRONT_LIP_SCREW_END, SHELF_ANCHOR_L, SHELF_ANCHOR_H
from tbs_constants import FP_ACM_SCREW_N, FP_ACM_SCREW_N_TOP, FP_ACM_SCREW_N_SIDE, FP_ACM_SCREW_PITCH_MAX, FP_ACM_SCREW_END, FP_ACM_SCREW_IN, FP_ACM_SCREW_L, FP_ACM_NUT_H, FP_ACM_HOLE_D  # ACM → frame through-bolt row (Sheet F8 C)
from tbs_constants import C_HGT, FP_BR_SEAT_W, FP_RAIL_ZC_TOP, FP_RAIL_WEB, XSLIDE_UHMW_T, XSLIDE_CARR_LEN, XSLIDE_X_CARR_D, XSLIDE_CARR_H, XSLIDE_Z_CARR_W, XSLIDE_X_CARR_H, FP_ZKEEP_CLR, FP_ZKEEP_LIP_T, FP_J1_SPACER_L, FP_LIFT_L_YD, FP_LIFT_L_W, FP_LIFT_L_UP, FP_TR_BRAKE_LEG_T, FP_TR_BRAKE_STACK_H, FP_TR_BRAKE_STUD, FP_TR_BRAKE_KNOB_H, FP_BRAKE_SEAT_DROP, FP_TR_BRAKE_LEDGE_T, FP_TR_BRAKE_STUD_X, FP_TR_BRAKE_LEDGE_OVER, FP_TR_BRAKE_SEAT_W, FP_TR_BRAKE_CUP_OD, FP_TR_BRAKE_CUP_BORE, FP_TR_BRAKE_CUP_GAP, FP_TR_BRAKE_SPRING_OD, FP_TR_BRAKE_DISC_T, FP_TR_BRAKE_SPRING_N, FP_TR_BRAKE_SPRING_H, FP_TR_BRAKE_FORCE, FP_RACK_STOP_L, FP_RACK_STOP_H, FP_RACK_STOP_SCREW_DZ, FP_RACK_STOP_SCREW_DEPTH
from tbs_constants import LT_HANDLE_STILE_L, LT_HANDLE_STILE_PLUG_H, LT_STILE_TAP_DEPTH, LT_HANDLE_STILE_BOLT_ENGAGE  # handle stile cut + end plugs
from tbs_constants import LT_BEAM_NOTCH_DEG, LT_BEAM_NOTCH_W, LT_BEAM_NOTCH_GAP, LT_BEAM_NOTCH_SEAL_COMP_CUT, LT_BEAM_NOTCH_SEAL_L  # axle-beam notch seal
from tbs_constants import LT_TLOCK_R, LT_TLOCK_YD, LT_TLOCK_PIN_D, LT_TLOCK_TRAVEL, LT_TLOCK_THREAD_L, LT_TLOCK_L, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_TOP, LT_TLOCK_HANG, LT_TLOCK_ENGAGE, LT_TLOCK_RUN_CLR, LT_TLOCK_BLK_W, LT_TLOCK_BLK_L, LT_TLOCK_BLK_H, LT_TLOCK_HOLE_D, LT_TLOCK_HOLE_DEPTH, LT_TLOCK_WELD  # drum lock
from tbs_constants import APRON_BRUSH_YD, HEADER_PLATE_BOLT_IN, HEADER_PLATE_NOTCH, HP_CAST_FOAM, HP_CAST_Z0, HP_CORNER_Z_TOP, HP_FOLD_FOAM_L, HP_FRAME_PIVOT_L, LT_SIDE_FOOT, LT_WIPER_Z
from tbs_constants import LT_END_SEAL_STRIPS, LT_END_SEAL_LEN, LT_END_SEAL_HOUS_L, LT_END_SEAL_OPEN_L, LT_END_SEAL_STOCK  # drum-end foam rings
from tbs_constants import CORNER_PLATE_T, FP_ANGLE_T  # J5 grip
from tbs_constants import PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_H, PWP_PANEL_EDGE_CLR  # pinhole-wall backing ply
from tbs_constants import CPANEL_W, CPANEL_H  # corridor rear backing board
from tbs_constants import WHITE_LED_TRAY_X, WHITE_LED_TRAY_L, WHITE_LED_CORR_YD, WHITE_LED_CORR_L, WHITE_LED_RUN_M, WHITE_LIGHT_W, WHITE_LIGHT_LM, WHITE_LIGHT_LUX  # Circuit F white runs
from tbs_constants import IBC_CJ_SLEEVE_L  # CJ crush sleeve cut
from tbs_constants import FP_RACK_STOP_SCREW_CLR_D, FP_RACK_STOP_SCREW_CSK, FP_RACK_STOP_SCREW_L, FP_RACK_PACKER_T, FP_SADDLE_W, FP_RAIL_FLANGE, FP_RAIL_WEB_T, FP_GUIDE_SCREW_CSK, FP_GUIDE_SCREW_CLR_D
from tbs_constants import SKATE_ROLLER_SP, SKATE_KEEPER_W, SKATE_KEEPER_CLR, FP_RACK_STOP_ZC, FP_GUIDE_PLAY_SET, FP_GUIDE_C0, FP_GUIDE_PIN_L, FP_GUIDE_ARM_W, FP_GUIDE_ARM_T, FP_GUIDE_SCREW_L, FP_GUIDE_SCREW_TAP  # skate guide rollers
from tbs_constants import FP_GUIDE_SCREW_TAP, FP_ZBAR_TAP, CARRIAGE_PLATE_W, CARRIAGE_PLATE_H, CARRIAGE_PLATE_T, SKATE_AXLE_END, FP_J1_SCREW_L, FP_J1_TAP_DEPTH, FP_J1_SCREW_ENGAGE, FP_LIP_YD0, FP_LIP_YD1, FP_LIP_SCREW_L, FP_LIP_SCREW_END, FP_LIP_SCREW_PITCH, FP_LIP_SPACER_CLR, FP_RAIL_WALL_T, lip_pieces, lip_screw_yds  # film-plane skate plate, J1, rail lip
from tbs_constants import IBC_BREATHER_HOLE_D, IBC_BREATHER_HEAD_D, IBC_BREATHER_HEAD_H, IBC_BREATHER_OFF
from tbs_constants import (PROC_TRAY_PANEL_W_END, PROC_TRAY_PANEL_W_MID, PROC_TRAY_BLANK_W, PROC_TRAY_BLANK_D, PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_GUTTER_W, PROC_TRAY_SUMP_W, PROC_TRAY_SUMP_D, PROC_TRAY_WELL_DEPTH, PROC_TRAY_SEAM_BOLT_N, PROC_TRAY_SEAM_LAP, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, PROC_TRAY_GUTTER_Z_CENTER, PROC_TRAY_SHEET_T, PROC_TRAY_GUTTER_SLOPE)  # tray pan
from tbs_constants import LT_LSTUB_SPIGOT_D, LT_LSTUB_SPIGOT_L, LT_LSTUB_BOLT_N, LT_LSTUB_PCD, LT_STUB_BOT_L, LT_BRG_PLATE_BORE_UP, LT_BRG_PLATE_BORE_LO, LT_STUB_BAR_D, LT_STUB_FILLET_R, LT_STUB_FLANGE_OD, LT_STUB_FLANGE_T, LT_STUB_FLANGE_PCD, LT_STUB_FLANGE_BOLT_N, LT_STUB_FLANGE_BOLT_D, LT_DRUM_HEIGHT  # drum hub
from tbs_constants import LT_HOUSING_RING_R, LT_HOUSING_RING_N, LT_HOUSING_RING_ARC, LT_HOUSING_RING_END_CLR, LT_HOUSING_RING_SEG_L  # housing rivet ring
from tbs_constants import LT_HOUSING_R, LT_CAGE_TOP, LT_CAGE_BOT, LT_DRUM_OR, LT_SHELL_ARC, LT_CAP_OD, LT_TOPRING_H, LT_COLLAR_H, LT_TOPRING_BOLT_L, LT_COLLAR_BOLT_L, LT_TOPRING_BOLT_ENGAGE, LT_COLLAR_BOLT_ENGAGE, LT_SEAT_CSK_D, LT_FRAME_MOUNT_BOLT_TOP
from tbs_constants import LT_FRAME_MOUNT_BOLT_BOT, LT_HANDLE_STILE_PLUG_H, PIVOT_HUB_Z, PIVOT_HUB_OD, PIVOT_ROOF_CAP_Z0, PIVOT_ROOF_W, PIVOT_ROOF_CAP_YD, PIVOT_ROOF_CAP_Z1, PIVOT_ROOF_EAR_Z1, PIVOT_ROOF_PLUG_D, PIVOT_ROOF_BOLT_DXS, PIVOT_ROOF_SHIM_N, FLOOR_PLATE_T, PIVOT_COLLAR_OD
from tbs_constants import PIVOT_COLLAR_H, PIVOT_COLLAR_WELD, PIVOT_COLLAR_Z0, HP_HINGE_BRKT_H, HP_HINGE_BRKT_L, HP_HINGE_BRKT_ZS, HP_FIXED_PLY_T, HP_FIXED_BOX_YD1, RWK_COVER_SCREW_N, RWK_COVER_T_MAX, WALKWAY_GRATE_CLIP_N, LT_RETAINER_TAP_D, LT_RETAINER_CLR, LT_RETAINER_SCREW_REACH
from tbs_constants import LT_WIPER_N, LT_WIPER_HOLDER_FL, LT_HOLDER_RIVET_N, LT_HOLDER_RIVET_STEP, LT_HOLDER_END_RIVET_N, LT_DRUM_CHAN_RIVET_PITCH, APRON_BRUSH_H, APRON_BRUSH_REACH, APRON_BRUSH_Z0, APRON_HOLDER_Z0, APRON_HOLDER_Z1, APRON_BASE_TOP, LT_LAP_H, LT_SIDE_SEAL_T, DRUM_CY
from tbs_constants import DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, HP_EPDM_W, LT_HBAR_CLIP_L, LT_HBAR_CLIP_RIVETS, FP_J5_RELIEF_D, FP_J5_RELIEF_DEPTH, SP1_HOLE_IN, PWP_JOINT_X, ACC_CRADLE_SLOT_D, ACC_SLOT_H, SHELF_EYE_CUT_BOARD, SHELF_EYE_CUT_WALL, PROC_TRAY_GUTTER_W_END
from tbs_constants import FP_LOCK_STUD_L, FP_LOCK_PAD_HOLE_D, PDH_SHIM_OD, PDH_SHIM_T_MAX, PSH_HEAD_HOLE, PSH_NUT_HOLE, FP_ACM_SCREW_TAIL, SP1_SCREW_ENGAGE, PDH_RS_PCD, PDH_RS_FLANGE_D, PDH_RS_FLANGE_T, PDH_RS_KEY, PDH_RS_HEAD_H, PDH_RS_RAY_DEG, PDH_CARRIER_CSK, PDH_CARRIER_CSK_D, PDH_WALL_APT
from tbs_constants import PDH_ADAPT_OD, PSH_PIPE_OD, PSH_PIPE_T, PSH_PIPE_L, PSH_FRAME_W, PSH_FRAME_H, PSH_FRAME_Z1, PSH_BACK_D, PSH_OPEN_D, PSH_SLOT_W, PSH_DRAIN, PSH_SLIDE_T, PSH_SLIDE_W, PSH_SLIDE_H, PSH_SLIDE_Z0, PSH_SLIDE_R, PSH_HAND_W, PSH_HAND_H, PSH_FELT_T, PSH_FELT_SET
from tbs_constants import PDH_MOUNT_BOLT_L, PDH_MOUNT_HEAD_D, PDH_MOUNT_HEAD_H, PDH_MOUNT_WASHER_T, PDH_PLATE_T, PDH_ADAPT_T, PDH_MOUNT_ENGAGE, PDH_MOUNT_ENGAGE_MAX, EP_FASCIA_SCREW_Z, EP_STUDS, EP_LIP_SCREW_Z, LT_RIM_STILE_GAP, LT_RIM_RIVET_N, LT_RIVET_N
from tbs_constants import LT_DRUM_CHAN_SLOT, LT_DRUM_CHAN_STACK, LT_DRUM_FILL_L, LT_DRUM_FILL_W, LT_DRUM_CHAN_LAP, LT_HBAR_STACK, LT_SHELL_STACK, LT_CLIP_STACK, LT_TIE_L, LT_TIE_L_SHORT, LT_TIE_N, LT_TIE_RIVETS, LT_TIE_T, LT_FRAME_T
from tbs_constants import LT_SHELL_BEAD_MAX
from tbs_constants import PDH_APERTURE, PDH_DISC_SEAT_D, PDH_GASKET_ID, PDH_GASKET_T, PDH_MOUNT_BC, PDH_MOUNT_D, PDH_RING_ID, PDH_RING_OD, PDH_RS_B_CLR, PDH_RS_STUD_IN_B, PH_INBOARD  # waterjet disc holder
from tbs_constants import SPRAY_BAR_HOSE_M, SPRAY_HOSE_COIL_L, SPRAY_HOSE_ARM_L, SPRAY_MANIFOLD_END_IN_TUBE, SPRAY_MANIFOLD_END_CLR, SPRAY_MANIFOLD_FOLD_L, SPRAY_NOZZLE_END_INSET, SPRAY_ARM_PIN_D, SPRAY_ARM_PIN_L, SPRAY_POLE_OD, SPRAY_POLE_BORE, SPRAY_POLE_LAP, SPRAY_POLE_CLIP_D, SPRAY_POLE_CLIP_HOLE_D, SPRAY_POLE_CLIP_IN, SPRAY_HOSE_STRAP_L, SPRAY_MANIFOLD_TIE_LOOP_END, SPRAY_MANIFOLD_TIES, SPRAY_MANIFOLD_TIE_LOOP, SPRAY_MANIFOLD_TIE_X0, SPRAY_MANIFOLD_TIE_PITCH, SPRAY_BAR_HOSE_L, SP2_SCREW_HEAD_H, STEEL_ANGLE_T, WF3_WALL_BOLTS, RWK_CLEAT_WALL_BOLTS, FP_BR_PLATE_WALL_BOLTS, HP_FRAME_VERT_L, HP_FRAME_TOP_L, HP_FRAME_JAMB_L, HP_FRAME_NEAR_L, HP_FRAME_FAR_L, HP_FRAME_RHS_TOTAL, HP_BOX_BOLT_D, HP_BOX_BOLT_L, HP_BOX_SLEEVE_OD, HP_BOX_SLEEVE_L, HP_BOX_BOLT_ZS, HP_BOX_NUT_H, HP_EPDM_T, DOOR_FRAME_W, DOOR_FRAME_STILE_L, DOOR_TAB_L, DOOR_TAB_ZS, DOOR_TIE_Z, DOOR_TIE_SPACER_N, DOOR_TIE_HEAD_N, DOOR_SILL_SCREW_N, LT_STAY_EYE_L, LT_STAY_EYE_PIN, LT_STAY_PLATE_T, HEADER_PLATE_BOLT_N, HEADER_PLATE_BOLT_P, HEADER_PLATE_BOLT_Z, HP_FRAME_TOP_L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ── The part record ──────────────────────────────────────────────────────────
_WH_LONG = f"{_cut.geometry()['wh_plate_h']:.1f}mm"
_WH_BACK = f"{_cut.k.IBC_WH_BACKING_T / 25.4 * 16:g}/16 × {_cut.k.IBC_WH_BACKING_W / 25.4:g}in ({_cut.k.IBC_WH_BACKING_W:g}mm) flat bar × {_WH_LONG}"


@dataclass(frozen=True)
class Part:
    key: str # stable identity — the SAME physical part shares one key across systems,
    desc: str # so the by-type view sums its qty (e.g. 'm12x90-ss-bolt').
    type: str # taxonomy category (see TYPES)
    system: str # owning report section ('ventilation', 'water', 'electrical', …)
    qty: float # quantity in this system
    unit: str # 'ea' | 'm' | 'sheet' | 'roll' | 'lot' | 'job' | 'kg' | …
    low: float # UNIT cost band (line cost = qty × unit band)
    high: float
    supplier: str = "" # primary supplier
    supplier_alt: str = "" # fallback supplier
    url: str = ""
    part_no: str = ""
    spec: str = ""
    note: str = ""
    # sizing — folded-in component-dimension-audit (optional; sized/clash-relevant components only)
    dims: str = "" # verified physical envelope from the datasheet, e.g. '330×172×214'
    datasheet: str = "" # datasheet / catalog source
    modeled_const: str = "" # tbs_constants name(s) holding the modeled size (real-vs-modeled check)
    audit_status: str = "" # ✅ FIXED | ⚠ OPEN | confirm
    # chemistry — folded-in cyanotype shopping (optional)
    tier: str = "" # '' | 'lean' | 'standard' | 'rich'
    # plumbing-panel split (water system only) — keyword-only so existing positional calls are unaffected
    panel: str = "" # '' | 'Corridor' | 'Pinhole Wall' — drives the per-panel sub-lists in plumbing-report.md


def line(p: Part) -> tuple[float, float]:
    """(low, high) line cost = qty × unit band."""
    return (p.qty * p.low, p.qty * p.high)


# Taxonomy — the procurement TYPE buckets the master pivots on.
TYPES = [
    "container", "steel-structural", "stainless-sheet", "aluminum", "plastics-sheet",
    "timber-ply", "fasteners-hardware", "bearings-motion", "plumbing-fittings", "water-equipment",
    "electrical-power", "electrical-distribution", "seals-gaskets", "adhesives-finishes",
    "fabric-textile", "ducting-ventilation", "chemistry-reagents", "substrate-fabric",
    "tools-safety", "fabrication-labor",
]


# ── The registry ─────────────────────────────────────────────────────────────
# Populated system-by-system. Each system's line-cost sum must equal costing.EXPECTED[system]
# (the migration guardrail, asserted by self_check()).
#
# ── STAINLESS-GRADE POLICY (reconciled 2026-08-13) ───────────────────────────
# The cyanotype wash is ferric­ammonium­citrate / ferricyanide + citric acid — NO CHLORIDE. So 316's
# only advantage (chloride-pitting resistance) is UNUSED here. Grade selection is therefore:
#   • 304 (A2) — the DEFAULT for all wet/splash structural stainless (rails, plates, cross-slides,
#     skate, tray, and wet-zone fasteners). 316 is NOT metallurgically justified anywhere in this build.
#   • 316 — used ONLY by deliberate choice, not necessity: `bolt-m6-tray` (standing-wash tray seam, a
#     belt-and-suspenders call). Do NOT spec new 316 for corrosion alone — 304 covers it.
#   • 410 (martensitic) — self-drilling screws ONLY (`*-floor-anchor`, `walkway-floor-anchors`); needed to
#     self-drill steel (304 can't). Functional, not corrosion.
#   • Grade 8.8 ZINC — kept ONLY for the M12 structural through-bolts (`bolt-m12x75` wall + `bolt-m12x90` CJ): strength
#     (800 MPa) is the driver and the heads sit OUTSIDE the container (inspectable/replaceable), shank in
#     the wall (not immersed). Going stainless without a strength loss would need A4-80 (=316) — not worth
#     it here (2026-08-13). Small M6/M8 wet-zone fasteners went zinc→304 (modest load, A2-70 fine).
#   • Chrome-steel bearing (`sp-thrust-bearing` 51118) — bearing steel + annual grease; stainless S51118
#     is an optional humidity upgrade. `filter-machine-screws` stay zinc (dry, behind the housings).
# Light-trap DP8010 demand. A flat 1.25in holder flange on the R379 drum gaps ~0.33mm at its edges, so both bonds are
# budgeted at a 0.3mm mean line; DP8010's ~3 min work life splits each ~1.8m joint into 2 batches, each a fresh nozzle (~2 mL lost).
_LT_DP_BOND_LINE = 0.3
_LT_DP_CART_ML = 45
_LT_FOLD_M = 2 * HP_FOLD_FOAM_L / 1000   # side-wall fold strips
_LT_HOLDER_BOND_L = LT_WIPER_Z[1] - LT_WIPER_Z[0]
# the 2 middle holders, a row through each flange; the end pair one through the inner flange, its outer one goes with the drum channels (ll-rivets-long)
_LT_HOLDER_RIVETS = (LT_WIPER_N - 2) * (2 * LT_HOLDER_RIVET_N - 1) + 2 * LT_HOLDER_END_RIVET_N
_LT_DP_HOLDER_ML = LT_WIPER_N * LT_WIPER_HOLDER_FL * _LT_HOLDER_BOND_L * _LT_DP_BOND_LINE / 1000
_LT_DP_LAP_ML = 2 * math.radians(LT_SHELL_ARC) * LT_CAP_OD / 2 * LT_LAP_H * _LT_DP_BOND_LINE / 1000
_LT_DP_BATCHES = 2 * (LT_WIPER_N + 2)
_LT_DP_NOZZLE_ML = _LT_DP_BATCHES * 2
_LT_DP_MISC_ML = 5
_LT_DP_ML = _LT_DP_HOLDER_ML + _LT_DP_LAP_ML + _LT_DP_NOZZLE_ML + _LT_DP_MISC_ML
_LT_DP_N = math.ceil(_LT_DP_ML / _LT_DP_CART_ML)
# Drum side light-seal baffles (lighttrap drum_side_light_seals): the cage-wall → housing gap is filled edge-to-edge
# with the 8694K97 strip — whole widths plus one slit 1/2in strip, so the foam stands a few mm compressed across it.
_LT_BAFFLE_GAP = DRUM_CY - LT_HOUSING_R - DRUM_CAGE_YD_L
assert _LT_BAFFLE_GAP == DRUM_CAGE_YD_R - (DRUM_CY + LT_HOUSING_R)
_LT_BAFFLE_H = LT_CAGE_TOP - LT_CAGE_BOT - 2 * 50
_LT_BAFFLE_FULL = int(_LT_BAFFLE_GAP // HP_EPDM_W)
_LT_BAFFLE_M = 2 * _LT_BAFFLE_H * (_LT_BAFFLE_FULL + 1 / 3) / 1000

PARTS: list[Part] = [
    # ═══ ventilation (§5b) — proves the schema; sums to EXPECTED['ventilation'] = 824 ═══
    Part("axial-fan-150", "Orion Fans OD172SAP-12HHB 12V DC axial fan, 172×150×51mm", "ducting-ventilation",
         "ventilation", 2, "ea", 92.85, 92.85, "Onlinecomponents", part_no="OD172SAP-12HHB",
         url="https://www.onlinecomponents.com/en/productdetail/orion-fans/od172sap12hhb-49233505.html",
         spec="Fan A (exhaust) + Fan B (intake). Orion OD172SAP series datasheet (eng-specs/OD172SAP.pdf, rev 9/11/2026): 12V DC (10–13.2V), 50.4W input, 4.20A, 3,800 rpm, 290 CFM max, 0.95in H2O max static pressure, 56 dBA; die-cast aluminum frame 172×150×51mm, venturi Ø144.5, 8× Ø4.3 holes; dual ball bearings, 2× 20 AWG leads (no speed control); −25 to +65°C; 1.8 lb. Never straight off the battery, which charges at up to 14.6V: each runs from its own converter (fan-converter) at 12.8V. Onlinecomponents $92.85 (checked 2026-12-26).",
         dims="150×150×50", modeled_const="FAN_DIAM/FAN_BODY_D", audit_status="✅ FIXED",
         datasheet="eng-specs/OD172SAP.pdf"),
    Part("evap-cooler-mc18m", "Evaporative cooler", "ducting-ventilation",
         "ventilation", 1, "ea", 109, 109, "Home Depot", part_no="MC18MT", url="https://www.homedepot.com/p/321429692",
         spec="Hessaire MC18M, 120V AC, {{fact:cooler_cfm_rated}} CFM (run low), {{fact:evap_cooler_w_ac}}W",
         dims="508×254×711", datasheet="listing: Home Depot MC18MT specifications — H28 × W10 × D20in, 16 lb, 82 W, 0.7 A, 115 V, 5 gal, 1,300 CFM (owner, 2026-12-21); no manufacturer sheet on file", modeled_const="EVAP_W/EVAP_D/EVAP_H",
         audit_status="✅ RESOLVED"),
    Part("cooler-inverter", "Cooler inverter — Victron Phoenix 12/375 GFCI", "electrical-power", "ventilation", 1, "ea", 132.60, 132.60,
         "Inverter Supply", "PKYS", part_no="PIN123750510", dims="181.3×84.4×259.9", datasheet="eng-specs/Inverter-VE.Direct-12V-24V-48V-375VA-120V-GFCI.pdf", modeled_const="INVERTER_W/INVERTER_D/INVERTER_H", url="https://www.invertersupply.com/index.php?main_page=product_info&products_id=200695",
         spec="Victron Phoenix 12/375 120V VE.Direct GFCI (12V→120V, 375VA/300W) — GFCI in the faceplate outlet satisfies the wet-cooler requirement (no separate GFCI needed). Firm $132.60."),
    Part("shade-cloth-80", "Shade cloth — 70% (10×20 ft)", "fabric-textile",
         "ventilation", 1, "ea", 30.50, 30.50, "Amazon", "Farm supply", part_no="B075J93DTJ", url="https://www.amazon.com/dp/B075J93DTJ",
         spec="Perfect Sunblock 10×20 ft 70% shade cloth with grommets (B075J93DTJ), $30.50 firm (2026-07-30). 80% grade is uncommon; 70% chosen (any 70–90% works for the cooler/canopy shade)."),
    # Shade-canopy frame (20×10 ft), itemized 2026-07-27 from the $120 "Canopy frame" lot:
    Part("canopy-emt-conduit", '1" EMT conduit, 10 ft', "steel-structural",
         "ventilation", 6, "stick", 21.86, 21.86, "Home Depot", part_no="550210000", url="https://www.homedepot.com/p/304229415", spec='Shade-canopy frame legs + top rails. 1" EMT, 6× 10-ft sticks (downsized from 1.5" 2026-07-27 — adequate for a shade-cloth canopy).'),
    Part("canopy-emt-fittings", "EMT canopy fittings (couplings, corner ells, connectors)", "steel-structural",
         "ventilation", 8, "ea", 1.45, 1.45, "Home Depot", part_no="12210", url="https://www.homedepot.com/p/100135091", spec="1\" EMT set-screw couplings joining the straight frame runs (×8). Corner turns handled by the 1\" pull elbows (canopy-emt-elbows)."),
    Part("canopy-emt-base", "1in black-iron floor flange, 4-pack — EMT canopy leg bases (PIPE DECOR PDB-F-1-4)", "steel-structural",
         "ventilation", 1, "4-pack", 16.29, 16.29, "Home Depot", part_no="PDB-F-1-4", url="https://www.homedepot.com/p/317889187", spec="PIPE DECOR 1\" black-iron floor flange 4-pack — one per leg base (×4). Add ground stakes/guys if free-standing."),
    Part("canopy-emt-elbows", "EMT canopy corner pull elbows (×4)", "steel-structural",
         "ventilation", 4, "ea", 11.85, 11.85, "Home Depot", part_no="94510", url="https://www.homedepot.com/p/203776547", spec="Halex 1\" EMT rigid pull elbow at the 4 top-frame corners (chose bought elbows over field-bending)."),
    Part("baffle-metal-fan", "Baffle duct sheet metal (fans)", "steel-structural",
         "ventilation", 1, "lot", 30, 30, "Local fab", "Home Depot", spec="22 ga galvanized, one 300mm stub (Fan A) and one 225mm (Fan B); the wall end of each turned out 12mm into a lip, 190mm long a side, corners cut away, 8× Ø4.5 on ±107 / ±60mm (Fan B's also cut away 22mm at its two M8 bolts) — flat patterns on ventilation Sheet 7"),
    Part("baffle-metal-cooler", "Cooler-inlet light-trap baffle box (fabricated)", "steel-structural",
         "ventilation", 1, "lot", 35, 75, "Local fab", "Home Depot", spec="290 × 600 × 172mm box, 1mm (20 ga) galvanized, matte black inside — back plate 290 × 650 (25mm bolting flange above the lid + below the floor, Ø206 stub hole, 4× Ø9 match-drilled), sides, floor, front, lid over the back channel, baffle hung from the lid (80mm above the floor); a Ø8in galvanized duct stub × 57mm spot-welded + seam-sealed into the back plate (its last 20mm inside the box is the push-in coupling's gasket seat; outer end 2mm inside the outer crests); 2 wall bars 5/16 × 1in A36 flat bar × 350mm, stitch-welded level to the pinhole wall's inner flats behind the flanges and tapped M8 twice each over a recess (the box hangs on 4× ll-mullion-bolt-m8 + washers). Two 180° turns, top outlet. Ventilation Sheet 5 (cut list). ~0.75 m² sheet + 0.7m of 5/16 × 1in bar + a 57mm length of 8in duct; material now, fab at build.",
         note="2026-12-21: + the wall fixing — flanged back plate (600 → 650mm), 2 welded tapped wall bars and the Ø8in wall stub that replaces the 20mm seat collar (+5/+15, est.)"),
    Part("ll-mullion-bolt-m8", "M8×1.25 × 20 hex head, class 8.8 zinc (McMaster 91280A083) — cooler baffle box → wall bars", "fasteners-hardware",
         "ventilation", 4, "ea", 11.17 / 20, 11.17 / 20, "McMaster-Carr", part_no="91280A083", url="https://www.mcmaster.com/91280A083/",
         spec="4 used: 2 through each back-plate flange of the cooler baffle box into its welded, TAPPED 5/16in wall bar (Ventilation Sheet 5), one zinc M8 washer under each head (ll-mullion-washer-m8; one, confirmed 2026-12-22). Grip = 1.6mm washer + 1mm flange, so the M8×20 engages the full 7.94mm bar and the tail stands 9.5mm behind it — each tap is located over a corrugation recess (28.4mm deep), ≥40mm apart. From the shared 91280A083 50-pack (20 used: lightlock 8 / panel 8 / ventilation 4), 2026-12-21.",
         modeled_const="EVAP_WALL_BOLT_L", datasheet="eng-specs/91280A083_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("ll-mullion-washer-m8", "M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270) — cooler baffle box flange bolts", "fasteners-hardware",
         "ventilation", 4, "ea", 3.32 / 40, 3.32 / 40, "McMaster-Carr", part_no="91166A270", url="https://www.mcmaster.com/91166A270/",
         spec="One under each cooler baffle-box flange bolt head (ll-mullion-bolt-m8), spreading the load on the 1mm galvanized flange. From the shared 91166A270 100-pack (40 used: lightlock 16 / door 10 / shelf 8 / panel 2 / ventilation 4), 2026-12-21.",
         modeled_const="EVAP_WALL_WASHER_T", datasheet="eng-specs/91166A270_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("wall-bolt-sealant", "Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (from the 2 shared cartridges' surplus)", "adhesives-finishes",
         "ventilation", 1, "lot", 0, 0, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Cooler inlet: a bead from OUTSIDE closing the gap between the Ø8in stub and the Ø210 wall hole (the inlet's light seal, ~0.66m round × ~5 × 5mm ≈ 20 mL) + the stub → back-plate seam inside (~10 mL). ~30 mL of the 2 cartridges' ~245 mL surplus (the wall bolts use ~355 of 600 mL) — no extra cartridge; costed with the bolt shares (see the ibc-frame wall-bolt-sealant line). Also a bead behind each fan duct's wall lip (~0.8m round × 2 fans × 3 × 3mm ≈ 15 mL). Sikaflex-1a 6937T93, $14.12/cartridge (checked 2026-12-21).",
         note="2026-12-21: new — the cooler inlet stub seals (Ventilation Sheet 5)"),
    Part("sikaflex-primer", "Sikaflex primer, 3.4 fl oz bottle (from the shared bottle)", "adhesives-finishes",
         "ventilation", 1, "lot", 0, 0, "McMaster-Carr", part_no="7442A31", url="https://www.mcmaster.com/7442A31/",
         spec="Cooler inlet: wipe-on primer on the galvanized Ø8in duct stub where the Sikaflex-1a bead meets it (outside, round the Ø210 wall hole; inside, the stub → back-plate seam). McMaster lists Sikaflex-1a as needing primer on galvanized steel, aluminum, stainless and plastic. From the one shared bottle (see the ibc-frame sikaflex-primer line), no extra bottle.",
         note="2026-12-22: new — primer under the Sikaflex-1a beads on galvanized / zinc surfaces"),
    Part("flex-duct-200", "200mm insulated flex duct", "ducting-ventilation",
         "ventilation", 1, "coil", 62.68, 62.68, "Home Depot", part_no="23-183-08-25", url="https://www.homedepot.com/p/314398619", datasheet="no sheet published", spec='Rubber-Cal 8" × 25 ft flexible ducting coil (one coil covers the cooler riser run with margin)'),
    Part("duct-elbow-200", "200mm 90° duct elbow", "ducting-ventilation",
         "ventilation", 1, "ea", 14.69, 14.69, "Home Depot", part_no="MF-90E8", url="https://www.homedepot.com/p/100187427", datasheet="no sheet published", spec='Master Flow 8" 90° adjustable galvanized elbow (model 90E8), cooler riser to wall stub'),
    Part("duct-collar-clamp", "Hose clamp (cooler flex → push-in coupling)", "ducting-ventilation",
         "ventilation", 1, "ea", 7.25, 7.25, "McMaster-Carr", part_no="4866N35", url="https://www.mcmaster.com/4866N35/", spec="Worm-drive band clamp holding the Ø8in cooler flex onto its gasketed push-in coupling.",
         datasheet="eng-specs/4866N35_301 Stainless Steel Worm-Drive Clamps for Firm Hose and Tube.pdf"),
    Part("duct-cap-200", "8in gasketed push-in end cap (cooler inlet closure)", "ducting-ventilation",
         "ventilation", 1, "ea", 10, 20, "ECMDI", spec="8in spiral-duct end cap with an EPDM lip gasket, pushed from outside through the Ø210 wall hole into the baffle box's gasket seat — closes the cooler inlet (weather + light) for transport and whenever the cooler is not connected, sitting within the wall thickness (zero projection). Same gasket family as the duct coupling; the box's seat is sized to it. SKU pending. Est."),
    Part("duct-coupling-gasket-200", "8in gasketed push-in coupling (flex duct end)", "ducting-ventilation",
         "ventilation", 1, "ea", 10, 20, "ECMDI", part_no="351924A", url="https://www.ecmdi.com/8-spiral-coupling-with-gasket-351924a/", spec="8in spiral coupling with EPDM gaskets, 4in long (listing: 4 × 8 × 8in): the cooler flex clamps over one end; the other pushes from outside through the Ø210 wall hole into the baffle box's Ø8in gasket seat (sized to this coupling) — the flex plugs in and pulls out by hand; price pending. Lindab Safe NPU 200 is the metric equivalent."),
    Part("fan-louver-grille", "Weather-resistant louver with aluminum mesh filter, McMaster 5708N17 (Fan A + Fan B exterior vents)", "ducting-ventilation",
         "ventilation", 2, "ea", 94.07, 94.07, "McMaster-Carr", part_no="5708N17", modeled_const="LOUVER_W/LOUVER_H/LOUVER_T", url="https://www.mcmaster.com/5708N17/",
         spec="McMaster 5708N17 gray powder-coated steel surface-mount louver, NEMA 3R, with gasket sealing kit, aluminum mesh filter and two mounting brackets: for a 7-3/4 × 6-1/4in opening (197 × 159mm, covers the Ø150 wall bore), overall 10-5/16 × 9in (262 × 229mm), 0.07in blades, 6× 1/4in plate studs on 222.25 × 189mm. ×2: Fan A on its box frame (ventilation Sheet 4), Fan B on a 3mm adapter plate on the ply band with the studs cut to 14mm (ventilation Sheet 3, hingepanel Sheet 11). Replacement filter 5708N717 ($48.27). $94.07 (checked 2026-12-09). The mesh filter's pressure drop is to be checked against the ≥10 ACH through-flow (ventilation-report §7).",
         datasheet="eng-specs/5708N17_Weather-Resistant Louvers for Enclosures.pdf"),
    Part("fan-grille-al-plate", "Fan-A louver box frame — 1/8 × 24 × 24in 5052-H32 aluminum sheet, folded hat section over the corrugated wall", "ducting-ventilation",
         "ventilation", 1, "ea", 20, 40, "Metal Supermarkets", "Amazon",
         dims="ORDER: 5052-H32 Al sheet 1/8 × 24 × 24in. CUT: 1 blank 19-11/16in × 19-11/16in (500 × 500mm), folded to the hat section", spec="1/8in (3.18mm) 5052-H32 aluminum, folded hat section on the EXTERIOR face of the Fan-A end-wall penetration (ventilation Sheet 4): 380mm sq. back flange on the corrugation crests, 25mm walls, 340mm sq. face with the McMaster 5708N17's 196.9 × 158.8mm opening and 6× Ø7 for its 1/4in plate studs (nuts inside the box; the 24mm studs end 1mm short of the wall, the 16mm mesh filter sits in the box). BOX→WALL: 4× #12 × 3/4in drilling screws (ibcf-bc-screws, electrical share) through the back flange corners into the crests + a silicone bead over the valleys. Fan B uses a flat adapter plate (fan-b-louver-adapter). Raw material: one 1/8 × 24 × 24in sheet (the ~500 × 500mm blank); folding + corner weld/rivet priced at fab. 2026-12-22: 3mm → 1/8in (US stock)."),
    Part("fan-b-louver-adapter", "Fan-B louver adapter plate — 1/8 × 12 × 24in 5052-H32 aluminum sheet, cut 320 × 290mm", "ducting-ventilation",
         "ventilation", 1, "ea", 10, 20, "Metal Supermarkets", "Amazon",
         dims="ORDER: 5052-H32 Al sheet 1/8 × 12 × 24in. CUT: 1 × 12-5/8in × 11-7/16in (320 × 290mm) + from the other end the solar charger's backing sheet, 7-13/16 × 5-11/16in (198 × 144mm)", spec="1/8in (3.18mm) 5052-H32 aluminum, 320 × 290mm cut from a 12 × 24in sheet (290 across the 12in), with the McMaster 5708N17's 196.9 × 158.8mm opening and 6× Ø7 for its 1/4in plate studs (cut to 14mm). The louver bolts to it on the bench; the nuts drop into 6× Ø14 × 12mm pockets in the Fan-B ply band and the plate fixes with 4× #14 × 3/4in zinc rounded-head sheet-metal screws (pclip-screws, Ø6.8 holes) at its corners (290 × 260mm), so the louver comes off from outside without touching the duct (ventilation Sheet 3, hingepanel Sheet 11). Raw material; cut + drill priced at fab. 2026-12-22: 3mm → 1/8in (US stock)."),
    Part("fan-adapter-plate", "Fan adapter plate — 3/16 × 12 × 12in 6061-T6 aluminum plate, one per fan (Fan A + Fan B)", "ducting-ventilation",
         "ventilation", 2, "ea", 15, 25, "Metal Supermarkets", "Amazon",
         dims="ORDER: 6061-T6 Al plate 3/16 × 12 × 12in, 2 off. CUT: 1 × 10-1/4in × 10-1/4in (260 × 260mm) from each", spec="260 × 260mm blank from a 3/16 × 12 × 12in (4.76 × 305 × 305mm) 6061-T6 plate, with a Ø150 bore, one per fan, butting the baffle duct's turned-out 30mm mouth flange (ventilation Sheets 2/3/6/7). PLATE→FLANGE: 4× M5×16 flat-head (fp-hanger-screw) countersunk in the plate's fan face + M5 nyloc (spray-cheek-hardware-m5-locknut) on the flange side. FAN→PLATE: 4× M4×8 pan head (fan-screw-m4x8) through the fan's 3mm front-flange Ø4.3 holes into M4 taps in the plate — its full 4.76mm of thread; the tip stands 0.24mm past the plate's duct face, inside the duct's 200mm square mouth, clear of its flange. TAPS (datasheet pattern, all four on a Ø162 circle): two on the horizontal centerline 162mm apart, two 133.3mm apart vertically, 126.8mm across from the farther centerline tap. Raw material + countersinks/taps; $15–25 ea est; SKU pending — confirm at order. 2026-12-22: 5mm → 3/16in (US stock)."),
    Part("fan-wall-plate", "Fan wall plate — 3/16 × 12 × 12in 6061-T6 aluminum plate, one per fan (Fan A wall bracket, Fan B duct mounting flange)", "ducting-ventilation",
         "ventilation", 2, "ea", 15, 25, "Metal Supermarkets", "Amazon",
         dims="ORDER: 6061-T6 Al plate 3/16 × 12 × 12in, 2 off (the fan-adapter-plate stock). CUT: 1 × 10-1/4in × 10-1/4in (260 × 260mm) from each + Fan A's lip, 2 × 1-5/8in × 9-9/16in (41 × 243mm) from the 45mm offcuts", spec=f"260 × 260mm, Ø150 bore, one behind each baffle duct, 8× M4 tapped right through on ±107 / ±60mm for the duct lip (fan-screw-m4x8). FAN A: wall bracket on the end wall's inside face, 4× Ø{_cut.SCREW_CLR:g} at ±115mm for the #12 drilling screws (ibcf-bc-screws), with a lip through the wall hole: two half-rings rolled to Ø150 inside and welded into the plate's bore. FAN B: duct mounting flange on the ply band, 2× Ø9 at ±115mm for the M8 × 20 bolts (ll-mullion-bolt-m8). Raw material; roll, weld, drill and tap priced at fab. $15–25 ea is an ESTIMATE, the same as fan-adapter-plate; SKU pending, confirm at order. Ventilation Sheets 2/3/7."),
    Part("fp-hanger-screw", "M5×0.8 × 16 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A212) — fan adapter plate → duct flange", "fasteners-hardware",
         "ventilation", 8, "ea", 9.86 / 24, 9.86 / 24, "McMaster-Carr", part_no="92125A212", datasheet="eng-specs/92125A212_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf", modeled_const='FASTENERS["92125A212"]', url="https://www.mcmaster.com/92125A212/",
         spec="8 used: 4 per fan adapter plate, through the 5mm plate (90° csk, head flush) + the duct's mouth flange, M5 nyloc behind. From the film hanger-screw 50-pack (24 used) — no ventilation SKU of its own (2026-12-20; was unregistered inside the plate estimate)."),
    Part("spray-cheek-hardware-m5-locknut", "M5×0.8 nylon-insert locknut, 18-8 SS (McMaster 93625A200) — fan adapter plate", "fasteners-hardware",
         "ventilation", 8, "ea", 9.02 / 28, 9.02 / 28, "McMaster-Carr", part_no="93625A200", modeled_const='FASTENERS["93625A200"]', url="https://www.mcmaster.com/93625A200/", datasheet="eng-specs/93625A200_18-8 Stainless Steel Nylon-Insert Locknut.PDF",
         spec="8 used: on the fan adapter plates' M5 flat-heads, duct-flange side. From the spray M5 nyloc 100-pack (28 used: spray 12 / ventilation 8 / electrical 8)."),
    Part("fan-screw-m4x8", "M4×0.7 × 8 pan-head Phillips machine screw, zinc (100-pack) — fans → adapter plates, ducts → wall flanges", "fasteners-hardware",
         "ventilation", 1, "pack-100", 5.80, 5.80, "McMaster-Carr", part_no="92005A218", modeled_const='FASTENERS["92005A218"]', url="https://www.mcmaster.com/92005A218/",
         datasheet="eng-specs/92005A218_Steel Pan Head Phillips Screw.pdf",
         spec="24 used. 16 fix the two baffle ducts: 8 per fan through the duct's turned-out wall lip into M4 threads tapped right through the 3/16in wall bracket / mounting flange (fan-wall-plate), 4 M4 washers (cd-stud-washer-m4) under each head so the tip stops inside the plate (ventilation Sheets 2/3). 8 fix the fans: 4 per fan, through the Orion OD172SAP's 3mm die-cast front flange (Ø4.3 holes, four on a Ø162 circle) into M4 taps in the 3/16in (4.76mm) fan adapter plate — the tip stands 0.24mm past the plate's duct face, inside the duct mouth. Zinc-plated steel, ISO 7045 pan head Ø8 × 3.1mm. McMaster 92005A218, $5.80/100 (checked 2026-12-21). 2026-12-20: new (was unregistered inside the plate estimate).",
         note="2026-12-21: 92005A218 firm"),
    Part("louver-stud-nut", "1/4-20 hex nut, zinc steel (100-pack) — 5708N17 louver plate studs", "fasteners-hardware",
         "ventilation", 1, "pack-100", 4.43, 4.43, "McMaster-Carr", part_no="95462A029", url="https://www.mcmaster.com/95462A029/",
         datasheet="eng-specs/95462A029_Zinc-Plated Medium-Strength Steel Hex Nut.pdf",
         spec="12 used: 6 per louver on the 5708N17's 1/4in plate studs (inch — a purchased part's studs) — Fan A inside the Al box frame, Fan B in the 6× Ø14 × 12mm pockets of the ply band. The 5708N17 drawing shows the studs only and does not list nuts; DROP this line if the louver ships with them (check the gasket/bracket kit at receipt). Zinc-plated steel, grade 2/5, 7/16in hex. McMaster 95462A029, $4.43/100 (checked 2026-12-21). 2026-12-20: new (was unregistered).",
         note="2026-12-20: new; 2026-12-21: 95462A029 firm; drop if the louver includes nuts"),
    Part("deutsch-dt-2pin", "Deutsch DT 2-pin connectors (Amphenol AT2PS-CKIT)", "electrical-distribution",
         "ventilation", 2, "set", 4, 4, "Waytek Wire", part_no="AT2PS-CKIT", url="https://www.waytekwire.com/product/amphenol-sine-systems-at2ps-ckit-2-pin", datasheet="eng-specs/40064.pdf",
         spec="Amphenol AT2PS-CKIT 2-pin connector kit (DT-compatible), IP67 — Fan B flex connector (×2 sets). Same part as deutsch-dt-2pin-elec. $4/set est — confirm at order."),
    Part("coiled-cable-16awg", "16 AWG coiled (retractile) cable, 2-cond", "electrical-distribution",
         "ventilation", 1, "ea", 25.99, 25.99, "Amazon", "Grainger", part_no="B0GYFNXM9Z", url="https://www.amazon.com/dp/B0GYFNXM9Z",
         spec="MECCANIXITY retractable coiled cable, 16 AWG 2-conductor, 10 ft extended (B0GYFNXM9Z), $25.99 firm (2026-07-30). Fan B's cord, from its box on the pinhole wall to the fan on the hinged panel; unplugged at the box before the panel swings. Proper 2-conductor. Deutsch DT 2-pin ends."),
    Part("ratchet-strap-25", "Ratchet straps, 25mm", "fasteners-hardware",
         "ventilation", 1, "4-pack", 9.97, 9.97, "Home Depot", part_no="FH0829", url="https://www.homedepot.com/p/312994495", spec='Cooler stowage. Husky 12 ft × 1" ratchet tie-downs, S-hook, 4-pack — design uses 2, 2 spare'),
    # plywood-base-12 RETIRED 2026-07-27 — the cooler stowage base plate (350×500) is now cut from the
    # full panel-fanb-ply 4×8 sheet (use panel-fanb-ply instead); a separate ½" panel line was
    # redundant given the leftover from that sheet. See panel-fanb-ply.

    # ═══ water family (split per owning report; reconciled to costing.WATER lines — water-system §8
    # item-sums after the 2026 reconciliation). The §8 group ("water") = storage+pumps+filter+valves+
    # pipe+wiring+consumables; the frame/tray/spray are SEPARATE systems (their own reports). ═══
    # — storage (395–720) —
    Part("ibc-tote-1000l", "IBC tote (1,000 L caged)", "water-equipment",
         "water", 4, "ea", 150, 150, "SoCal reconditioner", "Repackify",
         url="https://www.repackify.com/buy-ibc-totes/california",
         spec=f"Reconditioned food-grade (prior-food-contents) 275-gal/1,000L caged composite tote, ordered with a bottom outlet valve (2in NPS male end) and a 6in top fill opening that takes the two-port cap (ibc-top-cap). All four: inflow and draw both through the cap (draw by dip tube), bottom outlet valve kept shut and capped (ibc-outlet-cap; on IBC-3 and IBC-4 a maintenance clean-out). No cuts through the tote wall. SIZE LIMIT: {IBC_TOTE_MAX_L:,} × {IBC_TOTE_MAX_W:,}mm (length × width, pallet and cage); a true 48 × 40in (1,219 × 1,016mm) tote does not fit, and listings round, so measure before buying. ~$150/ea local SoCal (Container Exchanger food-grade lots have a ~12-tote min; buy 4 local). Firm ~$150.",
         dims="1,200×1,000×1,160", modeled_const="IBC_W/IBC_D/IBC_H_1000", audit_status="✅ FIXED (v2)"),
    Part("xport-recess-box", "X-port recess box — 11 ga A36 sheet (0.1196in), 24 × 24in, welded into the sealed end wall", "plumbing-fittings",
         "water", 1, "ea", 30, 60, "Metal Supermarkets", "OnlineMetals",
         spec="Open-front box holding the X1/X3/X4 ports inside the ISO shipping envelope (no cover): 150 × 526mm inner opening, back plate ~70mm inside the wall's interior face (3× bulkhead holes on the X-port lane at 160mm pitch, cam levers set vertical), 4 walls out through the end wall to its skin, 30mm exterior weld flange lapping the skin; ~0.23 m² of 11 ga (0.1196in, 3.04mm) A36 hot-rolled sheet, ~5.5 kg — buy one 11 ga × 24 × 24in sheet (0.37 m²: back plate, 4 walls and the 4 flange strips nest in it); 4 caps 2 × 2in from the offcut close the feet of the light trap's two back posts and both panel jambs (hingepanel Sheet 8). Cut a matching opening in the end wall, weld the flange all round and paint to match the container. Material only here — cutting/welding firmed at build (water plumbing report §5).", dims="ORDER: A36 HR sheet 11 ga (0.1196in) × 24 × 24in. CUT: back plate + 4 walls + 4 flange strips nested (150 × 526mm opening = 5-7/8in × 20-11/16in)"),
    Part("bulkhead-2in", 'Bulkhead fitting 2" NPT (polypropylene)', "plumbing-fittings",
         "water", 3, "ea", 21.14, 21.14, "US Plastic Corp", part_no="32200", url="https://www.usplastic.com/catalog/item.aspx?itemid=32200",
         spec="X1/X3/X4 external fill/drain ports — 2\" PP bulkhead tank fitting with EPDM gaskets, clamped through the flat back plate of the welded X-port recess box (xport-recess-box) — flange on the box side, nut inside the corridor, so the camlock adapter and dust cap sit inside the box, within the ISO envelope. PP matches the FRPP camlocks it mates. US Plastic 32200 (alt listing itemid 65995), $21.14 firm (2026-07-29) — SS (McMaster 4464K115 $136.70) was over-spec for a plain water port. UV: end wall largely shaded; use brass if long direct-sun exposure.",
         note="Price verified 2026-07-12 (McMaster 4464K115, $136.70 ea).",
         datasheet="eng-specs/Banjo 32200.pdf"),
    # — pumps (315–345) —
    Part("shurflo-2088", "Shurflo 2088-554-144 pump (×5 — P-01 Blue supply / P-02 Brown recycle-spray / P-03 waste evac / P-04 tray drain / P-05 Brown drain)", "water-equipment",
         "water", 5, "ea", 100, 100, "Amazon", "Fresh Water Systems",
         part_no="B00C1M6B1C",
         url="https://www.amazon.com/dp/B00C1M6B1C",
         spec='12VDC, 3.5 GPM open flow (2.54 at 10 PSI), shuts off at 45 PSI, 1/2" NPSM ports; 5 identical pumps, one per water-system duty (P-01..P-05). 2026-07-27: consolidated from 5 lines; firm $100 ea (Amazon B00C1M6B1C)',
         dims="216×127×114", datasheet="eng-specs/Shurflow-2088-554-144.pdf", modeled_const="PUMP_D×PUMP_YD_SPAN×Z",
         audit_status="✅ FIXED (minor) — protrusion PUMP_D 100→114", panel="Corridor"),
    Part("seaflo-accumulator", "SeaFlo accumulator (0.75 L)", "water-equipment",
         "water", 2, "ea", 35.99, 35.99, "Amazon",
         url="https://www.amazon.com/dp/B01MUYL8F8",
         spec='0.75 L, 125 PSI, 1/2" MNPT', part_no="SFAT-075-125-01",
         dims="200×127×125", datasheet="eng-specs/1-220Z5092110458.pdf", modeled_const="ACC_D/ACC_BODY_H/ACC_CAP_H",
         note="Two: ACC-01 damps the main filter loop (corridor); ACC-02 damps the recycle-spray pump P-02 on the filter skid.",
         audit_status="✅ FIXED — cylinder 150→200", panel="Corridor"),
    # shurflo-bracket RETIRED 2026-07-31 — the mounting bracket ships with the Shurflo 2088-554-144 pump (confirmed); −$50.
    # — corridor plumbing-panel structure (3D-derived exterior ply; previously uncosted) —
    Part("corridor-panel-ply-18", "Corridor plumbing-panel ply (23/32\" exterior)", "timber-ply",
         "water", 2, "sheet", 29.30, 29.30, "Home Depot", part_no="303564747",
         url="https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747",
         spec=f'4×8 ft 23/32\" (18mm) RTD Southern Yellow Pine exterior sheathing — rear backing board ({CPANEL_W}×{CPANEL_H:,}, its top just under the X1 crossing; the Cct-C busbar sits on its front face above the pump shirt) + drain-riser spine + 4× pump-run side support boards (far, near-lo, near-hi, far-hi — each ONE sheet with its valve windows routed out; Plywood Cut Sheets) + spacer offcuts. 2 sheets: the taller rear board and the far-hi board push the SYP nest from 3 to 4 sheets (2026-11-30). STANDARD exterior per project rule. Firm $29.30 (Home Depot 2026-07-23). Seal cut edges.',
         panel="Corridor"),
    Part("wood-screw-8x1-25", "#8 × 1-1/4in Phillips flat-head wood screw (McMaster 90031A201) — Shurflo 2088 feet + pump-shirt spacer blocks (RP3)", "fasteners-hardware",
         "water", 59, "ea", 8.51 / 97, 8.51 / 97, "McMaster-Carr", part_no="90031A201", modeled_const="WS8_D, WS8_L", url="https://www.mcmaster.com/90031A201/", datasheet="eng-specs/90031A201_Phillips Flat Head Screws for Wood.pdf",
         spec="59 used. CLIP BLOCKS, 7: one from the board's back into each pipe-clip block under 33mm deep, before the board is hung (support-detail Sheet 2, Detail C). SPINE CLEATS, 12 = 6 cleats × 2: through the spine board, 13.75mm into the cleat (the panel side is wood-screw-8x2). PUMP FEET, 16 = 4 per pump × 4 (P-01/02/03/05 on the pump shirt; P-04 on the pinhole-wall skid takes #8 × 1in, wood-screw-8x1): through the 4 × Ø0.188in (Ø4.8) holes in each Shurflo 2088's built-in rubber feet (2088-554-144 drawing) into the 18mm exterior ply, a #8 finishing washer under each head (corridor-pump-washers). #8 (0.164in) clears the Ø0.188 holes. Foot + washer ≈ 10.4mm, so 1-1/4in bites 21.4mm: the tip stands ~3.4mm proud of the ply's back face. SPACER BLOCKS (RP3), 24 = 6 blocks × 2 faces × 2: shirt → block from the corridor and rear panel → block from the sealed-end side (on the bench), each biting 13.75mm into one ply of the glued 2-ply block (IBC frame Sheet 8 Detail C). Zinc per the material rule. $8.51/100 (checked 2026-12-18). From one 90031A201 100-pack (99 used: water 61 / panel 19 / electrical 14 / shelf 5).",
         panel="Corridor"),
    Part("wood-screw-8x1", "#8 × 1in Phillips flat-head wood screw, zinc — P-04 feet → pinhole-wall skid ply", "fasteners-hardware",
         "water", 1, "pack-100", 14.72, 14.72, "McMaster-Carr", part_no="90031A199", modeled_const="WS8_D, WS8_L_SHORT", url="https://www.mcmaster.com/90031A199/", panel="Pinhole Wall",
         datasheet="eng-specs/90031A199_Phillips Flat Head Screws for Wood.pdf", dims="#8 × 1in, 82° flat head Ø0.332in",
         spec=f"$14.72/100 (checked 2026-12-21). 6 used: 2 hold the 4-circuit fuse block (battery-fuse-block) to the EP backboard; 4 P-04's four rubber feet → the 18mm skid ply, a #8 finishing washer under each head (corridor-pump-washers). Foot + washer ≈ 10.4mm, so the 1in screw bites 15mm and its tip stops {P04_FOOT_SCREW_TIP_IN:g}mm inside the ply's back face — the skid ply sits hard on the wall's inner flats, so nothing may stand proud of it. Same family as the 1-1/4in pump screws (90031A201) — part number to confirm at order; est. $6–10/100.",
         note="2026-12-21: P-04 off the #8 × 1-1/4in (tip 3.4mm proud of the skid ply)"),
    Part("corridor-pump-washers", "#8 18-8 stainless finishing (countersunk) washers (McMaster 90333A009, 100-pack) — under the pump-foot screw heads (20)", "fasteners-hardware",
         "water", 1, "pack-100", 6.79, 6.79, "McMaster-Carr", "Home Depot", part_no="90333A009", url="https://www.mcmaster.com/90333A009/",
         datasheet="eng-specs/90333A009_18-8 Stainless Steel Finishing Washer.pdf",
         spec="20 used: one under each #8 flat-head pump-foot screw (wood-screw-8x1-25, 5 pumps × 4) so the countersunk head bears on metal, not the Shurflo 2088's rubber foot. 18-8, 82° seat, 0.609in OD × 0.125in tall, for No. 8 (datasheet). $6.79/100 (checked 2026-12-20)."),
    Part("corridor-panel-shirt-ply", "Pump-mount shirt ply (23/32\" exterior)", "timber-ply",
         "water", 1, "cut from the shared SYP sheets", 0.0, 0.0, "shared (Plywood Cut Sheets)", part_no="303564747",
         url="https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747",
         spec='23/32\" (18mm) RTD Southern Yellow Pine exterior sheathing, cut from the shared SYP sheets A–D (the cooler base moved to the UV-white sheet, so all SYP pieces nest on 4 sheets: corridor-panel-ply-18 ×2 + pinhole-panel-ply-18 ×2) — pump-mount shirt (~168×1,575 cut, a tall vertical column in the 168mm-clear corridor) behind P-01..P-05 + 6× spacer blocks. Same SKU as ply-18; 5× Shurflo 2088 (2.18 kg each per the 2088-554-144 datasheet, ~10.9 kg total) need no more than 3/4\". STANDARD exterior per project rule. No sheet of its own. Double-layer locally if extra pump-rail stiffness wanted.',
         panel="Corridor"),
    Part("pinhole-panel-ply-18", "Pinhole-wall filter-skid backing ply (23/32\" exterior)", "timber-ply",
         "water", 2, "sheet", 29.30, 29.30, "Home Depot", part_no="303564747",
         url="https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747",
         spec=f'4×8 ft 23/32\" (18mm) RTD Southern Yellow Pine exterior sheathing — pinhole-wall backing panel ({PWP_PANEL_X1 - PWP_PANEL_X0:,}×{PWP_PANEL_H:,} — extended down to Z200 so the low runs clip to the ply; one straight right edge, {PWP_PANEL_EDGE_CLR:g}mm short of the BR corner plate) that the 3× Big Blue filters + SV-02/DV-02 + ACC-02 machine-screw to (M6 into back-face pronged tee-nuts, tnut-m6), and P-04 screws to by its feet (#8 wood screws). PIECED from 2 sheets (butt-jointed at X{PWP_JOINT_X}, clear of every block and standoff): the {PWP_PANEL_X1 - PWP_PANEL_X0:,}×{PWP_PANEL_H:,} face exceeds a single 4×8 sheet 1,219mm width. Same SKU as the corridor panels; STANDARD exterior per project rule (dry mounting backboard, NOT marine). Firm $29.30 (Home Depot 2026-07-23). Seal cut edges.',
         panel="Pinhole Wall"),
    Part("wall-stud-m6", "M6 × 30 capacitor-discharge weld stud, ISO 13918 type PT, copper-plated mild steel (100-pack)", "fasteners-hardware",
         "water", 1, "pack-100", 20, 35, "Stud-welding supplier", supplier_alt="Amazon", panel="Pinhole Wall", modeled_const="WALL_STUD_D, WALL_STUD_L",
         dims="M6 × 30mm", spec=f"{len(PWP_STUD_X) * len(PWP_STUD_Z) + len(EP_STUDS)} used: the pinhole-wall filter board {len(PWP_STUD_X) * len(PWP_STUD_Z)}, {len(PWP_STUD_Z)} on each of {len(PWP_STUD_X)} inner flats; the electrical backboard {len(EP_STUDS)}, 4 on each of 2 (electrical Sheet 5). Each takes an Ø18 washer (filter-washer) and a nyloc nut (nut-m6-nyloc); {WALL_STUD_TAIL:g}mm of stud stands past the nut. No hole through the wall sheet. Pull-test one on scrap 1.6mm sheet first. Weld before the interior black coat, with the rented welder (cd-stud-welder-rental). SKU TO VERIFY. Est. $20-35 / 100."),
    Part("nut-m6-nyloc", "M6×1.0 nylon-insert locknut, 18-8 SS, 10mm × 6mm", "fasteners-hardware",
         "water", len(PWP_STUD_X) * len(PWP_STUD_Z), "ea", 11.25 / 58, 11.25 / 58, "McMaster-Carr", part_no="93625A250", datasheet="eng-specs/93625A250_18-8 Stainless Steel Nylon-Insert Locknut.pdf", modeled_const='FASTENERS["93625A250"]', url="https://www.mcmaster.com/93625A250/", panel="Pinhole Wall",
         spec="One on each wall stud of the pinhole-wall filter board (wall-stud-m6), over an Ø18 washer. From the shared pack of 100 (58 used)."),
    Part("wood-screw-8x2", "#8 × 2in Phillips flat-head wood screw, zinc (McMaster 90031A205, 100-pack) — skid-ply mounting blocks, driven from the ply's back", "fasteners-hardware",
         "water", 1, "pack-100", 21.17, 21.17, "McMaster-Carr", panel="Pinhole Wall", modeled_const="SKID_BLOCK_SCREW_L",
         part_no="90031A205", url="https://www.mcmaster.com/90031A205/", datasheet="eng-specs/90031A205_Phillips Flat Head Screws for Wood.pdf",
         dims="#8 × 2in, 82° flat head Ø0.332in × 0.100in, No. 2 Phillips, 1.333in thread",
         spec=f"{57 + 2 * len(EP_LIP_SCREW_Z) + 2 * len(EP_FASCIA_SCREW_Z)} used. CLIP BLOCKS, 37: one from the board's back into each pipe-clip block 33mm deep or more, on the filter board, the corridor side boards and the rear panel (support-detail Sheet 2, Detail C). ELECTRICAL FASCIA, {2 * len(EP_FASCIA_SCREW_Z)}: 2 from the room into the far lip, 2 through the splash wall. ELECTRICAL SIDE LIPS, {2 * len(EP_LIP_SCREW_Z)} = {len(EP_LIP_SCREW_Z)} per lip, from the backboard's back into the lip's edge before the board is hung (electrical Sheet 5). SPINE CLEATS, 12 = 6 cleats × 2, through the corridor rear panel, 32.8mm into the cleat's end grain. SNAP CLIP LEDGE, 2, through its back layer into the ledge (snap-clip-half). SKID BLOCKS, 6 = 2 per block — the SV-02 and 3W-DV-02 mounting blocks and the ACC-02 cradle — driven from the skid ply's BACK face before the skid is hung, countersunk flush (the ply sits hard on the wall's inner flats), {SKID_BLOCK_SCREW_BITE:g}mm into the glued block. McMaster 90031A205: #8 (0.164in) × 2in, 82° head Ø0.332in × 0.100in, 1.333in of thread (datasheet) — the full thread length sits in the block past the 18mm ply. $21.17/100 (checked 2026-12-22).",
         note="2026-12-25: + 16 for the electrical side lips. 2026-12-22: sourced 90031A205 $21.17/100. 2026-12-22: new — skid-ply mounting blocks back-screwed (owner pick)"),
    Part("acc-band-clamp", "Worm-drive clamp with smooth band, 127–165mm (5 to 6-1/2in) ID, 1/2in band (McMaster 45945K37) — accumulator body → cradle / pump shirt", "fasteners-hardware",
         "water", 2, "ea", 13.73, 13.73, "McMaster-Carr", part_no="45945K37", panel="Corridor", modeled_const="HOSE_CLAMP_BAND_W/HOSE_CLAMP_BAND_T",
         url="https://www.mcmaster.com/45945K37/", datasheet="eng-specs/45945K37_Worm-Drive Clamp with Smooth Band.pdf",
         spec=f"2 used: one round each SeaFlo accumulator body (Ø127) at mid-height, the band threaded behind its backing — through the {ACC_CRADLE_SLOT_D} × {ACC_SLOT_H}mm slot across the ACC-02 cradle block on the pinhole-wall skid (equivalent closed Ø135mm / 5.3in), through two slots in the corridor pump shirt for ACC-01 (Ø142mm / 5.6in; 2.5mm off the shirt; tightening the band pulls it home). SAE size 96, clamp ID 127–165mm, band 0.5 × 0.031in, slotted / 7mm (9/32in) hex screw, turned from the front with a 7mm nut driver (datasheet). $13.73 ea, sold singly (2026-12-25).",
         note="2026-12-25: McMaster 45945K37 (was an unsourced estimate)"),
    # Corridor plumbing-panel mount, itemized 2026-07-27 from the $25–50 hardware lot:
    Part("corridor-panel-brackets", "6× rear-panel brackets, 60mm lengths of 1×1×3/16 steel angle (corridor panel → IBC uprights)", "fasteners-hardware",
         "water", 6, "ea", 0, 0, "(cut from bracket-angle-stock)",
         spec="L-brackets fixing the corridor plumbing panel to the IBC-frame back uprights — the upstand behind the rear panel, the leg running toward the sealed end flat on the upright's inboard face and shop-WELDED to it (RP2 / W7), one piece of angle at each shirt spacer-block height; the upstand is drilled Ø6.8 for the #14 RP1 screw into the rear panel, per ibc-stacking-report §3.5. Cut from the 60in bracket-angle-stock stick — its cost is carried there.",
         panel="Corridor"),
    Part("pclip-screws", "#14 × 3/4in Phillips rounded-head sheet-metal screw, zinc (McMaster 90190A313) — pipe + cable clips on ply, rear-panel brackets (RP1), Fan-B louver plate", "fasteners-hardware",
         "water", 6, "ea", 2 * 13.89 / 183, 2 * 13.89 / 183, "McMaster-Carr", part_no="90190A313", modeled_const='FASTENERS["90190A313"]', url="https://www.mcmaster.com/90190A313/", datasheet="eng-specs/90190A313_Phillips Rounded Head Screws for Sheet Metal.pdf",
         spec="6 used: one per rear-panel bracket, from the sealed-end side through the upstand's Ø6.8 hole into the 18mm rear panel (14.3mm bite; IBC frame Sheet 8 Detail C). From the P-clip packs, 3 × 100 (213 used: water 131 / panel 4 / electrical 78).",
         panel="Corridor"),
    Part("bracket-tek-screws", "32× 1/4in × 3/4in flat-head thread-cutting screws, 410 SS (side-board bracket → post, SP2) — 2× 25-pack (McMaster 92485A705)", "fasteners-hardware",
         "water", 32, "ea", 2 * 8.89 / 32, 2 * 8.89 / 32, "McMaster-Carr", part_no="92485A705", url="https://www.mcmaster.com/92485A705/",
         spec=(f"1/4in-20 Type F (ASME) Phillips 82° flat-head thread-cutting screw for metal, 3/4in long, standard head 0.477in × 0.153in "
               f"({SP2_SCREW_HEAD_H}mm — flush in the {STEEL_ANGLE_T}mm angle leg, so the side board butts the leg; IBC frame "
               f"Sheet 4 Detail E). 2 per bracket × 16 = 32 (SP2). Drill #1 (0.228in) through leg + post wall, open the leg to F (0.257in) clearance, "
               f"countersink 82°, drive — the 3/4in length leaves ~11mm past the 7.8mm grip inside the hollow post. No weld; goes onto the finished frame. "
               "McMaster 92485A705, 410 stainless: $8.89/25 × 2 packs (checked 2026-12-18); dims + #1 drill confirmed on its drawing."),
         note="2026-12-21: stays 410 SS — the zinc 92365A472 is $15.20/25",
         panel="Corridor", datasheet="eng-specs/92485A705_Phillips Flat Head Thread-Cutting Screw for Metal.pdf"),
    Part("bracket-angle-stock", "Steel angle 1×1×3/16in, 60in — rear-panel bracket + skid standoff stock", "steel-structural",
         "water", 1, "ea", 40.06, 40.06, "Metal Supermarkets", "Metals Depot",
         dims="ORDER: A36 angle 1 × 1 × 3/16in × 60in. CUT: 6 × 2-3/8in (60mm) + 4 skid standoffs + 7 × 50mm + 200mm + 100mm", spec="1×1×3/16in (25.4×25.4×4.8mm) A36 steel equal-leg L-angle, one 60in (1,524mm) length: 6× 60mm rear-panel brackets (corridor-panel-brackets) + 4 skid standoff brackets (pump-support-brackets), + on the electrical backboard 4× 50mm clips for the MPPT cross-member and 3× for the fan converters', and one 200mm + one 100mm angle under the battery shelf (electrical Sheet 5), with the rest spare. The side-board brackets are the wider side-bracket-angle. Metal Supermarkets 60in $40.06 firm (2026-12-14).",
         panel="Corridor"),
    Part("side-bracket-angle", "Steel angle 1-1/4×1-1/4×3/16in, 3 ft — side-board L-brackets (16 × 50mm)", "steel-structural",
         "water", 1, "ea", 13.45, 13.45, "Online Metals", "Metal Supermarkets", part_no="9909", url="https://www.onlinemetals.com/en/buy/carbon-steel/1-25-x-1-25-x-0-1875-carbon-steel-angle-a36-hot-rolled/pid/9909",
         modeled_const="SIDE_ANGLE_LEG/STEEL_ANGLE_T", datasheet="none published: Online Metals #9909 listing (A36 hot-rolled, legs 1.25 × 1.25in, 0.1875in)",
         dims="ORDER: A36 angle 1-1/4 × 1-1/4 × 3/16in × 36in. CUT: 16 × 1-15/16in (50mm)",
         spec=f"A36 hot-rolled equal-leg angle, 31.75 × 31.75 × 4.8mm: 16 × 50mm + kerfs ≈ 850mm of the 914mm length. The leg is wide enough to put the SP1 hole {SP1_HOLE_IN}mm from the post face, so the tee-nut's Ø19 flange sits wholly on the board at both posts. $13.45 per 36in (checked 2026-12-25).",
         panel="Corridor"),
    Part("fp-clevis-screw", "M6×1 × 20 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A240) — SP1 side boards, 25-pack", "fasteners-hardware",
         "water", 16, "ea", 8.04 / 16, 8.04 / 16, "McMaster-Carr", part_no="92125A240", modeled_const='FASTENERS["92125A240"]', url="https://www.mcmaster.com/92125A240/", datasheet="eng-specs/92125A240_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec=f"SP1: one per side-board L-bracket (16). ISO 10642 90° flat head (Ø12 × 3.3mm), 4mm hex — countersunk flush in the 3/16in (4.8mm) landing leg (Ø6.6 + 90° csk), through the 18mm board into a captive M6 pronged tee-nut (tnut-m6) seated from the corridor face: {SP1_SCREW_ENGAGE}mm of thread, the tip inside the ply. One 25-pack (9 spare). $8.04/25 (checked 2026-12-13).",
         panel="Corridor"),
    Part("tnut-m6", "M6 pronged tee-nut, zinc — every ply-mount machine-screw joint (#30) + SP1", "fasteners-hardware",
         "water", 1, "pack-50", 15.54, 15.54, "McMaster-Carr", part_no="98965A320", url="https://www.mcmaster.com/98965A320/", datasheet="eng-specs/98965A320_Zinc-Plated Steel Tee Nut Inserts for Wood.pdf",
         spec=f"Captive re-torqueable M6 anchor seated from the BACK of the 18mm ply: McMaster 98965A320 zinc-plated steel 4-prong tee-nut, M6×1.0, 12.1mm installed length (Ø7.5 × 10.9mm barrel, Ø19 × 1.2mm flange), Ø7.9 drill — the longest that stays inside the 18mm ply, for 12mm of thread engagement. On the pinhole-wall skid every flange is counterbored Ø{TEENUT_M6_CBORE_D} × {TEENUT_M6_CBORE_DEPTH:g}mm flush in the ply's back face (the ply sits hard on the wall's inner flats). 34 of 50 used: SP1 side-board brackets 16 (fp-clevis-screw), 3× filter housings 6 (filter-machine-screws), and with panel-machine-screws the IP65 fuse box → backboard 4 and the battery contactor → its block 4; the chem shelf's 4 (shelf-tnut) come from the same pack. The pumps take #8 wood screws, the ball valves hang on their P-clips and the Fan-B band is M8, so none of them needs an M6 tee-nut. The EP and shelf pieces are minor cross-system, carried on this one line. $15.54/50 (checked 2026-12-19).",
         note="2026-12-19: inch → metric (metric preference): replaces the 1/4-20 tnut-quarter (Home Depot 825001)",
         panel="Corridor"),
    Part("pclip-screws", "#14 × 3/4in Phillips rounded-head sheet-metal screw, zinc (McMaster 90190A313) — one per 3225T27 P-clip (94) + the snap clip", "fasteners-hardware",
         "water", 95, "ea", 2 * 13.89 / 183, 2 * 13.89 / 183, "McMaster-Carr", "Home Depot", part_no="90190A313", modeled_const='FASTENERS["90190A313"]', url="https://www.mcmaster.com/90190A313/",
         datasheet="eng-specs/90190A313_Phillips Rounded Head Screws for Sheet Metal.pdf",
         spec="One per 3225T27 cushioned loop clamp water-wide (94 used, pipe-support-clips) and one through the foot of the snap clip (snap-clip-half) into its ledge, 11mm of thread in the ply: the loop clamp's mounting hole is 0.266in (6.8mm) and a #14 (0.242in) fills it, so no washer (one size up from the #12 + #12 washer, 2026-12-20). The rounded head (0.476in) covers the hole. 3/4in: after the two-layer ~0.8mm clip tab (+ the nylon spacer where fitted) the tip stays inside the 18mm board (support detail Sheet 2, Detail B). Pipe restraint only — no tee-nut. Zinc per the material rule — the Pinhole-Wall panel clips may see spray mist (owner accepted zinc 2026-12-20). McMaster 90190A313, head 0.476 × 0.169in (datasheet); a sheet-metal thread holds in the ply. $13.89/100 × 2 packs (checked 2026-12-21; 183 used: water 101 / panel 4 / electrical 78).",
         note="2026-12-20: #12 18-8 + washer → #14 zinc, no washer (consolidation); 2026-12-21: 90190A313 firm",
         panel="Corridor"),
    Part("pump-support-brackets", "16× steel L-brackets (side-panel pipe-run boards) + 4 skid standoff clamps", "fasteners-hardware",
         "water", 1, "lot", 0, 0, "(cut from side-bracket-angle)",
         spec="16× steel L-brackets screwed to the IBC side-post inner faces (2 per post × 2 posts × 4 side-panel boards: far, near-lower, near-upper, far-upper) — the side-wall boards carry the PIPE runs (P-clips), NOT pumps; the boards bolt to the landing legs (rear-panel method); + 4 short standoff brackets carrying the forward SV-01/DV-02 skid lines. The L-brackets are 50mm lengths of 1-1/4×1-1/4×3/16 steel angle (side-bracket-angle), the standoffs 1×1×3/16 (bracket-angle-stock) — attached SP2 (2× McMaster 92485A705 1/4in × 3/4in 82° flat-head thread-cutting screws per bracket, countersunk flush, no weld — bracket-tek-screws), boards fastened SP1 (M6 × 20 flat-head into a captive M6 tee-nut — fp-clevis-screw + tnut-m6), per ibc-stacking-report §3.5. MATERIAL est.; FAB (cut) = shop quote (material-now rule). (Registry key kept as 'pump-support-brackets' for cost continuity; they support the pump-run PIPING.)",
         panel="Corridor"),
    Part("pipe-support-clips", "Cushioned loop clamp, 7/8in ID (1/2in pipe), 304 SS / EPDM — 25-pack", "fasteners-hardware",
         "water", 4, "25-pack", 15.54, 15.54, "McMaster-Carr", part_no="3225T27", modeled_const="LC_3225T27", url="https://www.mcmaster.com/3225T27/",
         spec="Every clip on a 1/2in pipe but the snap clip over the tray sump (94, counted in the 3D model; Blue-trunk wall clips one per cantilever rib bay): the pipes on the corridor side boards, the two drain-riser spines, the mouth spine, the skid panel, the corridor-drop risers, the Blue trunk and the spray riser; the hoses hang free between their ends and take none; each on a ply-offcut standoff block (glued, one #8 screw from the board's back, or an M5 weld stud on the bare wall). McMaster 3225T27: 304 stainless loop clamp, EPDM cushion, 7/8in ID (for 1/2in pipe), 1/2in wide, 17/64in mounting hole, outdoor-rated, -40 to 210°F. 4× 25-pack = 100 (94 used, 6 spare). McMaster $15.54/25 (2026-11-30).",
         panel="Corridor",
         datasheet="eng-specs/3225T27_Vibration-Damping Loop Clamp.pdf"),
    Part("snap-clip-half", '1/2" IPS snap-shut pipe clip, one piece, gray PA12 nylon (Spears CLIC-005) — tray-sump suction', "fasteners-hardware",
         "water", 1, "ea", 3.99, 3.99, "Midwest Supply", "Cooney Brothers", part_no="CLIC-005", modeled_const="SNAP_CLIP", url="https://midwestsupplyus.com/products/spears-clic-005",
         spec=f"Holds the suction beside its top elbow, on a ledge of 18mm ply, open side up: opened at its catch with a screwdriver, it lets the pipe rise for the strainer (tray-pickup-strainer); pressed down, the pipe shuts it again. Pipe {25.4 * 49 / 64:.1f} to {25.4 * 27 / 32:.1f}mm, foot {SNAP_CLIP['A']:g} × {SNAP_CLIP['D']:g}mm, foot to pipe center {SNAP_CLIP['B']:g}mm, {SNAP_CLIP['C']:g}mm tall, working load 56.2 lbf (250 N) at 73°F with the maker's safety factor of about 3; long-term -40 to 230°F (-40 to 110°C), UV resistant, indoors or out; no load is given above 73°F. One pclip-screws screw through its foot: the slot's size is not published, try the screw at receipt. $3.99 (checked 2026-12-28); Cooney Brothers $4.22.",
         datasheet="eng-specs/Spears_CLIC_Pipe_Clamps_PIPETECH_TID-T.pdf"),
    Part("clip-spacer-washer", "Nylon flat washer, 1/4in screw, 0.375in OD — loop-clamp tab spacer (McMaster 90295A218) — 25-pack", "fasteners-hardware",
         "water", 2, "25-pack", 5.88, 5.88, "McMaster-Carr", part_no="90295A218", modeled_const="WASHER_90295A218", url="https://www.mcmaster.com/90295A218/",
         spec="Spaces a 3225T27 clip tab off its backing where the pipe lane leaves a gap too thin for a ply block (1.2-3.2mm): 48 in the 3D model, one or two under a tab: on the far side board (1 clip), the near / near-upper side boards (13), the mouth spine and the two drain-riser spines (2 spare). Nylon, ID 0.281in, OD 0.375in (inside the clip's 1/2in tab), 0.051-0.080in thick, -40 to 300°F. McMaster $5.88/25 (2026-11-30).",
         datasheet="eng-specs/90295A218_Nylon Plastic Washer.pdf"),
    Part("pipe-support-clips-3q", "Cushioned loop clamp, 1-1/8in ID (3/4in pipe), 304 SS / EPDM — 5-pack", "fasteners-hardware",
         "water", 1, "5-pack", 10.14, 10.14, "McMaster-Carr", part_no="3225T251", modeled_const="LC_3225T251", url="https://www.mcmaster.com/3225T251/",
         spec="The 4 wall-standoff clips on the 3/4in TAP-01 branch. McMaster 3225T251: 304 stainless loop clamp, EPDM cushion, 1-1/8in ID (for 3/4in pipe), 5/8in wide, 13/32in hole. McMaster $10.14/5 (2026-11-30).",
         panel="Corridor",
         datasheet="eng-specs/3225T251_Vibration-Damping Loop Clamp.pdf"),
    Part("bigblue-housing", 'Big Blue filter housing 4.5"×20" (separate)', "water-equipment",
         "water", 3, "ea", 83.30, 83.30, "Amazon", part_no="B0137680E6", url="https://www.amazon.com/dp/B0137680E6", dims="Ø184×594",
         spec='Ø184×594mm/housing (4.5×20), 1" NPT ports, accepts standard 20"×4.5" cartridges (verified 2026-07-27) — three SEPARATE Pentair Pentek 150234 high-flow PP housings on the mounting brackets',
         datasheet="listing: Pentek product page — 7 × 7 × 21in, no spec sheet published (owner, 2026-12-21); the model keeps 594mm overall (23-3/8in): 21in is short for a 20in cartridge + head, measure one on arrival", modeled_const="BB_OD/BB_H",
         audit_status="3-separate design of record (2026-07): combo → 3 separate housings + frame per plumbing-report §3.1/§7.2. Prices indicative — firm at the Aug-2026 re-price.", panel="Pinhole Wall"),
    Part("ibc-top-cap", "6in top fill cap with two 2in NPT ports, HDPE (Cary 26WA34)", "plumbing-fittings",
         "water", 4, "ea", 16.62, 16.62, "The Cary Company", part_no="26WA34", modeled_const="IBC_CAP_D/IBC_CAP_H",
         url="https://www.thecarycompany.com/6-inch-blue-top-fill-port-cap-two-2-inch-npt-plugs-for-ibc-totes", datasheet="eng-specs/6_Inch_Fill_Cap_for_IBC_Tanks_HDPE.pdf",
         spec="One per tote (IBC-1 to IBC-4), replacing the tote's own top cap. Both ports carry a line on every tote (IBC-1/2: the X1 fill through BV-16/BV-17 and the dip-tube draw to BV-12/BV-13; IBC-3: the DV-01 recycle in and the dip-tube draw to BV-14; IBC-4: the waste-merge inflow and the dip-tube draw to BV-15), each through ibc-npt-bushing. Every tote breathes through a CPP HMVMN20MM027 vent (ibc-breather) in the bottle top beside the cap, not through the cap. 6in dia × 2in (51mm) high per Cary; fit on the chosen tote's 6in opening to be confirmed with the supplier.",
         note="price 2026-11-26 (Cary 26WA34, $16.62 ea at qty 1)"),
    Part("ibc-breather", "2in straight-thread pressure/vacuum relief vent, glass-filled PP, 316 spring, IBC top (CPP HMVMN20MM027)", "plumbing-fittings",
         "water", 4, "ea", 32.11, 32.11, "CPP", "The Cary Company", part_no="HMVMN20MM027", modeled_const="IBC_BREATHER_HOLE_D/IBC_BREATHER_HEAD_D/IBC_BREATHER_HEAD_H",
         url="https://us.cpp.parts/products/2-nps-bsp-male-ibc-vent-anti-vacuum-pressure?variant=49587242434908", datasheet="eng-specs/HMVMN20MM027_CPP Pressure Vacuum Relief Vent_Drawing.pdf",
         spec=f"One per tote (IBC-1 to IBC-4): fitted from above through a 2-1/2in ({IBC_BREATHER_HOLE_D}mm) hole-saw cut in the bottle top, {IBC_BREATHER_OFF}mm from the cap center toward the outer wall, its Ø67.5 sealing washer on the outside face and an ibc-breather-locknut drawn up inside (reached through the 6in cap opening). CPP HMVMN20MM027 (drawing + specification, 2026-12-05): 2in male straight thread (CAD G2 × 11.5 TPI, for BSP/NPS IBC vent ports), 74mm overall, Ø{IBC_BREATHER_HEAD_D} head standing {IBC_BREATHER_HEAD_H:.1f}mm above the bottle top (34.2mm of thread + skirt below the washer); glass-filled polypropylene body, TPV vacuum flap, 316 stainless spring. Passive: opens at ~1.6 psi (110 mbar) pressure and ~0.02 psi (1.4 mbar) vacuum — preliminary CAD figures, not production-tested — and admits ~75 L/min of air at 0.145 psi vacuum against the pumps' ~13 L/min draw, so the totes need no vent action in service or for transport. 4 bought, no spare. TEST-FIT one vent + locknut before cutting the holes (the thread is quoted for both BSP and NPS ports).",
         note="2026-12-23: Cary 26BX34 ($152.74, 1.0 / 0.5 psi, no spec sheet) → CPP HMVMN20MM027 (owner). Order of 4: $128.44 delivered = $114.08 items ($31.68 list less CPP's 10% discount on 2–4 units ≈ $28.52 ea) + $14.36 shipping, carried as $32.11 ea landed (owner 2026-12-23); confirm the sealing washer is included"),
    Part("ibc-breather-locknut", "2in straight pipe-thread (NPSL) plastic locknut", "plumbing-fittings",
         "water", 4, "ea", 10.92, 10.92, "McMaster-Carr", part_no="3185K117", url="https://www.mcmaster.com/3185K117/",
         spec="Holds each breather (CPP HMVMN20MM027) in its bottle-top hole from inside the tote. McMaster 3185K117: 2in black nylon locknut for plastic pipe fittings, straight 11-1/2 TPI thread (fits the vent's 2in straight thread, 11.5 TPI on its drawing — test-fit at receipt). McMaster $10.92 (2026-11-30).",
         datasheet="eng-specs/3185K117_2 NPT Black Locknut for Continuous-Flex Plastic Conduit Fitting.pdf"),
    Part("ibc-cap-vent-stopper", "Tapered rubber plug for the ½in IBC-3 citric-acid dosing hole (McMaster 9277K33 high-temperature tapered plug)", "plumbing-fittings",
         "water", 1, "10-pack", 15.86, 15.86, "McMaster-Carr", part_no="9277K33", modeled_const="IBC_DOSE_PLUG_D_TOP/IBC_DOSE_PLUG_L", url="https://www.mcmaster.com/9277K33/",
         spec="Closes IBC-3's ½in (12.7mm) citric-acid dosing hole (bottle top, walkway edge); pulled only to dose. Sold only in packs of 10 and used only here, so the whole pack is costed: 1 used, 9 spare. Fits a hole ID of 0.5–0.656in, 1.000in (25.4mm) long — confirmed vs the 9277K33 drawing (eng-specs/9277K33_High-Temperature Tapered Plug.pdf), so the ½in hole seats it at the small end of its range.",
         datasheet="eng-specs/9277K33_High-Temperature Tapered Plug.pdf", dims="Ø0.5–0.656in taper × 1.000in", note="price 2026-11-27 (McMaster 9277K33, $15.86/10, owner-sourced)"),
    Part("ibc-npt-bushing", "2in MNPT × 1/2in FNPT reducing bushing, PVC Sch80 (McMaster 4596K437)", "plumbing-fittings",
         "water", 11, "ea", 12.93, 12.93, "McMaster-Carr", part_no="4596K437", modeled_const="BUSH_4596K437", url="https://www.mcmaster.com/4596K437/",
         spec="Every 2in port steps down to the 1/2in lines: one per tote-cap port (IBC-1/IBC-2 fill + dip-tube draw, IBC-3 recycle in + dip-tube draw, IBC-4 waste inflow + dip-tube draw = 8; a cap-street-elbow threads into each; the 4 on the draw ports are tapped 1/2in NPT from below too, with npt-tap-half, for the dip tube's adapter) and the inside of the X1 / X3 / X4 bulkheads (3; the Banjo TF200 is 2in FNPT through). McMaster 4596K437 thick-wall PVC bushing, 2in MNPT × 1/2in FNPT, 1.400in long, 2.430in hex × 0.370in. McMaster $12.93 (2026-11-30).",
         datasheet="eng-specs/4596K437_Thick-Wall Plastic Pipe Fitting for Water.pdf"),
    Part("npt-tap-half", "Pipe tap, 1/2-14 NPT, carbon steel (Drill America DWTPT1/2)", "tools-safety",
         "water", 1, "ea", 9.19, 9.19, "Zoro", part_no="DWTPT1/2", url="https://www.zoro.com/drill-america-12-14-npt-carbon-steel-pipe-tap-dwtpt12/i/G1924556/",
         spec="Cuts the thread in the underside of the 4 draw ports' bushings (ibc-npt-bushing), 13.6mm deep, for the dip tubes' adapters. Buy it only after a bushing has been looked at: a hollow underside can't be tapped. SKU TO VERIFY.",
         note="price 2026-12-27 as a search result gave it; the page itself was not opened"),
    Part("ibc-outlet-cap", "IBC outlet dust cap, 2in NPS female, black PP (CPP 2BC20N024)", "plumbing-fittings",
         "water", 4, "ea", 4.91, 4.91, "CPP", part_no="2BC20N024",
         url="https://us.cpp.parts/products/2-npt-female-dust-cap-pp-blk",
         spec="Covers the 2in NPS male end of each tote's bottom outlet valve (IBC-1 to IBC-4). The valve is the liquid seal; the cap keeps the thread clean and is not rated for pressure. IBC-3 and IBC-4 are clean-outs: cap off, valve open, only at maintenance. 2in NPS female: does not fit BSPP or IBC buttress threads, so confirm the tote valve's thread at purchase. Black polypropylene. No gasket, OD or height published: measure at receipt.",
         note="price 2026-12-24 (CPP list $4.91 ea, before shipping)"),
    Part("filter-skid-frame", "Big Blue housing mounting bracket kits (×3)", "water-equipment",
         "water", 3, "ea", 11.95, 11.95, "Fresh Water Systems", "Amazon", part_no="FM25W-KIT", modeled_const="FILTER_EAR_T/FILTER_EAR_H/FILTER_BRACKET_W",
         url="https://www.freshwatersystems.com/products/mounting-bracket-with-hardware-for-10-20-large-diameter-filter-housing?variant=13249745158187", datasheet="none published: Fresh Water Systems FM25W-KIT product page (no drawing; measure the bracket at receipt)",
         spec="FM25W-KIT single-housing mounting bracket with hardware for 10/20in large-diameter (4.5in Big Blue) housings, one per 4.5×20 Big Blue (×3), machine-screwed to the 18mm ply backing via back-face pronged tee-nuts (#30, re-torqueable) — the kit's own screws are not used (we supply M6 × 60 machine screws, filter-machine-screws). Replaces the bracket-only Pentair 244718, no longer listed. Fresh Water Systems $11.95 each, firm (owner-sourced 2026-11-23)."),
    # filter-ubracket RETIRED 2026-07-22 — Big Blue housings have mounting-hole ears; lag-screw straight to the ply backing
    # ── #30 captive-tee-nut conversion (2026-08-07): every REMOVABLE ply-mount joint moves from a
    #    wood/lag screw to a machine screw into a back-face 4-prong tee-nut (re-torqueable, no thread-strip).
    Part("filter-machine-screws", f"M6×1.0 × {FILTER_SCREW_L} pan-head machine screws (coarse, to the M6×1.0 tee-nuts), zinc — filter housings to ply tee-nuts", "fasteners-hardware",
         "water", 1, "pack-50", 15.56, 15.56, "McMaster-Carr", part_no="92005A444", url="https://www.mcmaster.com/92005A444/", datasheet="eng-specs/92005A444_Steel Pan Head Phillips Screw.pdf",
         spec=f"2 per housing × 3 = 6 needed (+2 spare): M6×1.0 × {FILTER_SCREW_L}mm Phillips pan head (ISO 7045), zinc, Ø12 × 4.6mm head, with the Ø18 washer under the head (filter-washer), through the 9mm bracket ear + {FILTER_STANDOFF_T:g}mm standoff + 18mm ply into a back-face M6 tee-nut (tnut-m6, flange counterbored flush). The tip stops {FILTER_SCREW_TIP_IN:g}mm inside the ply's back face (with the thickest washer), {FILTER_SCREW_ENGAGE:g}mm into the tee-nut — nothing stands proud of the skid ply, which sits hard on the wall's inner flats. McMaster 92005A444 (12mm × 4.6mm head, No. 3 Phillips — datasheet), $15.56 / 50 (checked 2026-12-22).",
         note="2026-12-22: sourced 92005A444 $15.56/50. 2026-12-22: M6 × 50 → × 45 with the 18mm standoff (tip 1.8mm inside the ply back, 10.3mm in the tee-nut). 2026-12-21: M6 × 60 → × 50 so the skid ply's back is flush (was 92005A450, tip 6.4mm proud). 2026-12-19: inch → metric (metric preference): was 1/4-20 × 2½in 90272A552",
         panel="Pinhole Wall"),
    Part("filter-washer", "M6 oversized flat washer Ø18, zinc (McMaster 91100A150) — filter-housing machine screws", "fasteners-hardware",
         "water", 1, "pack-100", 8.40, 8.40, "McMaster-Carr", part_no="91100A150", url="https://www.mcmaster.com/91100A150/", modeled_const="IP65_WASHER_OD, IP65_WASHER_T", datasheet="eng-specs/91100A150_Zinc-Plated Steel Oversized Washer.pdf",
         spec="50 used: 26 under the wall-stud nuts of the filter board (18) and the electrical backboard (8) (wall-stud-m6) + 16 at the IP65 fuse box (3 behind each corner to hold it 4.8mm off the board, 1 under each screw head; seal the four holes) + one under each filter-machine-screw head (8 = 2/housing × 3 + 2 spare): McMaster 91100A150 zinc-plated oversized M6 washer, Ø18 OD × 6.4mm ID × 1.4–1.8mm (datasheet) — spans the Big Blue bracket ear bore (sized for 5/16) so the M6 screw clamps without slop. $8.40/100 (checked 2026-12-19).",
         note="2026-12-19: Ø18 oversized 91100A150 (Ø12 91166A250 too small for the ear bore)",
         panel="Pinhole Wall"),
    Part("panel-machine-screws", "M6 × 25 pan-head machine screws (ISO 7045 / ISO 7380 button), zinc — ply-mount joints", "fasteners-hardware",
         "water", 8, "ea", 9.69 / 12, 9.69 / 12, "McMaster-Carr", part_no="92005A430", modeled_const='FASTENERS["92005A430"]', url="https://www.mcmaster.com/92005A430/", datasheet="eng-specs/92005A430_Steel Pan Head Phillips Screw.pdf",
         spec="8 used, into tnut-m6 pronged tee-nuts: 4 hold the IP65 fuse box to the electrical backboard through 3 Ø18 washers behind each corner (filter-washer), 4 hold the battery contactor to its 18mm ply block (electrical Sheet 5) (SV-02 / 3W-DV-02 / ACC-02 sit on back-screwed ply blocks and ACC-01 on a band clamp, wood-screw-8x2 / acc-band-clamp): M6×1.0 × 25mm pan head (ISO 7045) or button head (ISO 7380), zinc (dry backboard mounts). 25mm passes bracket + 18mm ply into the full tee-nut barrel. Own brackets drilled Ø6.6; purchased brackets keep their ¼in holes (M6 passes). McMaster 92005A430: M6 × 25 Phillips pan head, Ø12 × 4.6mm head (datasheet). One 50-pack shared with the pinhole-plate mount screws (front-board 4): 12 used. $9.69/50 (checked 2026-12-19).",
         note="2026-12-22: SV-02 / DV-02 / ACC-01 / ACC-02 joints retired (blocks back-screwed, accumulators band-clamped) — 12 → 4. 2026-12-19: inch → metric (metric preference): was Everbilt 1/4-20 × 1in truss head 826771",
         panel="Pinhole Wall"),
    Part("filter-hdpe-spacer", "Plywood offcut standoff blocks, 18mm (filter skid)", "water-equipment",
         "water", 1, "lot", 0, 0, "offcuts", spec=f"One standoff block per housing (3), {FILTER_BRACKET_W} × {FILTER_STANDOFF_H} × {FILTER_STANDOFF_T}mm, behind the FM25W-KIT bracket ears: the head stands off the ply so the sump hangs clear of the backing (housing center Yd{PWP_FILTER_YD:g}, {FILTER_WRENCH_GAP:g}mm behind each sump for the Big Blue wrench; one layer of the 18mm skid ply offcut, no extra stock); the housing machine-screws through them into the back-face tee-nuts. Cut from PLYWOOD OFFCUTS (2026-07-25 — no need for HDPE; dry standoff, not a wet-immersion part).", panel="Pinhole Wall",
         note="2026-12-22: 25mm → one 18mm ply offcut (the standoff only sets the wrench gap). 2026-12-22: the 3D model now draws the standoff + ear (the housings had been drawn inside the ply)"),
    # filter-jumper RETIRED 2026-07-27 — the F-01→F-02→F-03 inter-housing jumpers are now itemized as
    # 1" PVC stock (pvc-1in) + 1" slip elbows (elbow-el100) + slip×NPT adapters (pvc-transition-adapters);
    # keeping the bundled "lot" line double-counted the pipe/elbows/adapters.
    Part("cartridge-sediment", 'MPP 5-micron sediment cartridge 4.5"×20"', "water-equipment",
         "water", 2, "ea", 30.83, 30.83, "Amazon", part_no="B0CJCVZ1L5", url="https://www.amazon.com/dp/B0CJCVZ1L5", spec="Pentek DGD-5005-20 dual-gradient-density 5-micron sediment cartridge (F-1 stage); ~50-print interval. $61.66/2-pack = $30.83 ea.", panel="Pinhole Wall"),
    Part("cartridge-kdf", 'KDF-55 heavy-metal cartridge 4.5"×20"', "water-equipment",
         "water", 1, "ea", 79.83, 79.83, "Amazon", part_no="B0DY1ZK47Z", url="https://www.amazon.com/dp/B0DY1ZK47Z", spec="KDF-55 media for dissolved iron/metal removal (F-2 stage); ~60-print interval. Aquaboon 20×4.5 KDF whole-house cartridge (proper KDF media — supersedes the earlier VEVOR chlorine-only cartridge).", panel="Pinhole Wall"),
    Part("cartridge-carbon", 'CTO carbon block cartridge 4.5"×20"', "water-equipment",
         "water", 2, "ea", 39.90, 39.90, "Amazon", part_no="B07ZHPB6MB", url="https://www.amazon.com/dp/B07ZHPB6MB", spec="Coconut shell activated carbon block (F-3 stage); ~40-print interval. Aquaboon CTO, $79.79/2-pack = $39.90 ea (same brand as the KDF/sediment cartridges).", panel="Pinhole Wall"),
    # — valves & fittings (333–567) —
    Part("valve-v050fp-corridor", 'Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)', "plumbing-fittings",
         "water", 9, "ea", 20.60, 20.60, "US Plastic Corp", spec="Corridor 1/2in two-way valves (9): BV-01/02/07 pump-suction isolation + BV-12/13/16/17 Blue valve station + BV-14/15 bottom-tier dip-tube draws (BV-03 is valve-v050fp-wall; BV-04/BV-06 are valve-v050fp-supply). SMC PVC250-8F8F-B: PVC two-way ball valve, 1/2\" FNPT × FNPT, Buna-N seals, 125 psi, 140°F; 66.7mm end to end, lugged center block 41.4 × 41.9mm, lever reaches 66.6mm from the stem with its top 35.3mm above the centerline (SMC drawing, eng-specs/PVC250-8F8F-B.pdf). No panel bracket: the riser P-clips either side hold it. US Plastic 22136 $20.60 (checked 2026-11-29). Pump-suction isolation BV-01 (P-01), BV-02 (P-05), BV-07 (P-03).", panel="Corridor", part_no="22136", url="https://www.usplastic.com/catalog/item.aspx?itemid=36902",
         datasheet="eng-specs/PVC250-8F8F-B.pdf"),
    Part("valve-v050fp-wall", 'Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)', "plumbing-fittings",
         "water", 1, "ea", 20.60, 20.60, "US Plastic Corp", spec="SMC PVC250-8F8F-B: PVC two-way ball valve, 1/2\" FNPT × FNPT, Buna-N seals, 125 psi, 140°F; 66.7mm end to end, lugged center block 41.4 × 41.9mm, lever reaches 66.6mm from the stem with its top 35.3mm above the centerline (SMC drawing, eng-specs/PVC250-8F8F-B.pdf). No panel bracket: the riser P-clips either side hold it. US Plastic 22136 $20.60 (checked 2026-11-29). Pump-suction isolation BV-03 (P-02).", panel="Corridor", part_no="22136", url="https://www.usplastic.com/catalog/item.aspx?itemid=36902",
         datasheet="eng-specs/PVC250-8F8F-B.pdf"),
    Part("valve-v050fp-supply", 'Ball valve 1/2" PVC two-way lever, FNPT (SMC PVC250-8F8F-B)', "plumbing-fittings",
         "water", 2, "ea", 20.60, 20.60, "US Plastic Corp", spec="SMC PVC250-8F8F-B: PVC two-way ball valve, 1/2\" FNPT × FNPT, Buna-N seals, 125 psi, 140°F; 66.7mm end to end, lugged center block 41.4 × 41.9mm, lever reaches 66.6mm from the stem with its top 35.3mm above the centerline (SMC drawing, eng-specs/PVC250-8F8F-B.pdf). No panel bracket: the riser P-clips either side hold it. US Plastic 22136 $20.60 (checked 2026-11-29). BV-04 (TAP-01 chem-tap isolation) + BV-06 (spray-bar ON/OFF, at the spray-bar feed). Spray selection is split into this 2-way for on/off + the 1/2\" 3-way Blue/Brown selector BV-05 (valve-3way-half).", part_no="22136", url="https://www.usplastic.com/catalog/item.aspx?itemid=36902",
         datasheet="eng-specs/PVC250-8F8F-B.pdf"),
    Part("valve-3way-half", '3-way ball valve 1/2" FNPT, panel-mount body (SMC Series 639)', "plumbing-fittings",
         "water", 2, "ea", 25.67, 25.67, "US Plastic Corp", spec="SMC Series 639 three-way ball valve, 1/2\" FNPT × FNPT × FNPT, panel-mount body, Buna-N seals, 125 psi, 140°F. Two positions, no OFF and no all-open: bottom port 1 to side port 2, or (handle turned 90°) port 1 to port 3, so the two side lines never connect. 84.0mm side port to side port, 42.0mm from the center to the inlet end, body 23.4mm deep, lever 52.3mm from the stem with its top 38.5mm above the centerline (SMC drawing of the PVC body, eng-specs/PVC639-8F8F8F-B_RED_HDL.pdf). 3W-DV-02 (tray drain: Brown or Waste) + BV-05 (spray selector: Blue or Brown in, 1 outlet to BV-06). US Plastic 22365 (polypropylene body, blue handle) $25.67 (checked 2026-11-29).", panel="Corridor", part_no="22365", url="https://www.usplastic.com/catalog/item.aspx?itemid=83635",
         datasheet="eng-specs/PVC639-8F8F8F-B_RED_HDL.pdf"),
    Part("valve-3way-1in", '3-way ball valve 1/2" FNPT, panel-mount body (SMC Series 639) — 3W-DV-01', "plumbing-fittings",
         "water", 1, "ea", 25.67, 25.67, "US Plastic Corp", spec="3W-DV-01 (filter output: Brown or Waste). The same SMC Series 639 as 3W-DV-02 (see valve-3way-half; drawing eng-specs/PVC639-8F8F8F-B_RED_HDL.pdf), on the 1/2\" filtered line with a 1/2\" male adapter (dv01-male-adapter) at each port: DV-01 carries only the P-04 drain-pump flow (Shurflo 2088, ~3 gpm), well within a 1/2\" full-port ball. US Plastic 22365 $25.67 (checked 2026-11-29).", panel="Pinhole Wall", part_no="22365", url="https://www.usplastic.com/catalog/item.aspx?itemid=83635",
         datasheet="eng-specs/PVC639-8F8F8F-B_RED_HDL.pdf"),
    Part("sample-tap-sv01", 'pH sample valve (SV-01) — McMaster 3525N13 in-line sampling valve', "plumbing-fittings",
         "water", 1, "ea", 13.42, 13.42, "McMaster-Carr", part_no="3525N13", modeled_const="SV_3525N13", url="https://www.mcmaster.com/3525N13/", spec="Filtered-water sample draw before 3W-DV-01, in-line on the 1/2\" filtered line with a 1/2\" female adapter each side. McMaster 3525N13 in-line sampling valve: PVC body, ball, Buna-N seat, 1/2\" MNPT × MNPT through-run, 1/4\" FNPT sampling outlet, T-pattern (the line never shuts off; the handle opens the outlet), Cv 4, 125 psi @ 140°F, 2-1/2\" end to end. A straight 2\" spout (sv-spout) carries the sample clear of the body to the cup. McMaster $13.42 (2026-11-29).", panel="Pinhole Wall",
         datasheet="eng-specs/3525N13_Sampling Valve for Water.pdf"),
    Part("sample-tap-sv02", 'pH sample valve (SV-02) — McMaster 3525N13 in-line sampling valve', "plumbing-fittings",
         "water", 1, "ea", 13.42, 13.42, "McMaster-Carr", part_no="3525N13", modeled_const="SV_3525N13", url="https://www.mcmaster.com/3525N13/", spec="pH sample on the P-04 tray-drain discharge, before 3W-DV-02, in-line on the 1/2\" line with a 1/2\" female adapter each side. McMaster 3525N13 in-line sampling valve: PVC body, ball, Buna-N seat, 1/2\" MNPT × MNPT through-run, 1/4\" FNPT sampling outlet, T-pattern (the line never shuts off; the handle opens the outlet), Cv 4, 125 psi @ 140°F, 2-1/2\" end to end. A straight 2\" spout (sv-spout) carries the sample clear of the body to the cup. McMaster $13.42 (2026-11-29).", panel="Pinhole Wall",
         datasheet="eng-specs/3525N13_Sampling Valve for Water.pdf"),
    Part("sv-spout", '1/4" MNPT sample spout (SV-01 / SV-02 sampling outlet)', "plumbing-fittings",
         "water", 2, "ea", 3.48, 3.48, "McMaster-Carr", part_no="9173K31", modeled_const="NIP_9173K31", url="https://www.mcmaster.com/9173K31/", spec="Threads into the 3525N13's 1/4\" FNPT sampling outlet and carries the sample clear of the valve body to the cup. McMaster 9173K31: 1/4\" Sch80 PVC pipe adapter, NPT male × plain (cement-socket male) end, 2\" long, dark gray, 565 psi @ 72°F. McMaster $3.48 (2026-11-30).",
         datasheet="eng-specs/9173K31_Thick-Wall Dark Gray PVC Pipe Nipple for Water.pdf"),
    Part("pvc-female-adapter-half", '1/2" PVC socket×FNPT female adapter', "plumbing-fittings",
         "water", 21, "ea", 0.71, 0.71, "McMaster-Carr", part_no="4880K81", modeled_const="FA_4880K81", url="https://www.mcmaster.com/4880K81/", spec="Turns a pipe's end into a threaded port, so that a hose barb (ibc-flex-barb-m) screws into it: 19 at the pipe ends of the hoses, 1 on sample tap SV-02's outlet (the 3525N13 has male NPT ends) and 1 on ACC-02's outlet = 21. McMaster 4880K81: 1/2\" Sch40 PVC straight adapter, cement socket female × NPT female, round body, white, NSF/ANSI 61. McMaster $0.71 (2026-11-30).",
         datasheet="eng-specs/4880K81_Standard-Wall PVC Pipe Fitting for Water.pdf"),
    Part("camlock-2in", '2" polypropylene camlock female coupler (Banjo FRPP, EPDM) — US Plastic 30754', "plumbing-fittings",
         "water", 4, "ea", 16.23, 16.23, "US Plastic Corp", spec="External bulkhead connections (X1/X3/X4 + spare): the female coupler of each 2in camlock pair, US Plastic 30754 $16.23 (2026-07-27); the male adapter is camlock-2in-male (30619).", part_no="30754", url="https://www.usplastic.com/catalog/item.aspx?itemid=30754",
         datasheet="eng-specs/30754 - S200D.pdf", note="2026-12-22: split — one orderable item per row: the M+F pair ($22.93) → this female coupler + camlock-2in-male"),
    Part("camlock-2in-male", '2" polypropylene camlock male adapter (Banjo FRPP) — US Plastic 30619', "plumbing-fittings",
         "water", 4, "ea", 6.70, 6.70, "US Plastic Corp", part_no="30619", url="https://www.usplastic.com/catalog/item.aspx?itemid=30619",
         datasheet="eng-specs/30619 - S200F.pdf",
         spec="The male half of each external bulkhead camlock (X1/X3/X4 + spare), mating camlock-2in (30754). $6.70 (2026-07-27).",
         note="2026-12-22: split — one orderable item per row: split from camlock-2in"),
    Part("camlock-dust-cap-2in", '2" polypropylene camlock dust cap (fits the 2" male adapter)', "plumbing-fittings",
         "water", 3, "ea", 16.53, 16.53, "McMaster-Carr", part_no="5535K44", url="https://www.mcmaster.com/5535K44/",
         spec="Closes X1/X3/X4 whenever no hose is connected (transport, storage, between pump-outs): stops residual line water dripping out and keeps rain, dust and insects out of the ports. McMaster 5535K44: 2in polypropylene female cam-and-groove cap, 2-1/2in socket ID, two 304 SS levers, 200 psi @ 72°F, Fed. Spec. A-A-59326, mates the 2in male adapter on each bulkhead (camlock-2in). Tether each cap to its port. McMaster $16.53 (2026-11-30).",
         datasheet="eng-specs/5535K44_Plastic Cam-and-Groove Hose Couplings for Water.pdf"),
    Part("elbow-half", '1/2" PVC Sch-40 slip 90° elbow', "plumbing-fittings",
         "water", 61, "ea", 0.74, 0.74, "Home Depot", part_no="PVC023000600HD", url="https://www.homedepot.com/p/203812033", datasheet="eng-specs/charlotte-specs.pdf", spec="Every 90° bend of the ½in pipes: 49 in the 3D model + 12 for the short branches the model leaves out and for spoiled joints. Charlotte PVC Sch-40 90° S×S — CONFIRMED slip / solvent-cement (2026-07-28), NOT threaded."),
    Part("elbow-45-half", '1/2" PVC Sch-40 45° elbow, socket × socket (Spears 417-005)', "plumbing-fittings",
         "water", 11, "ea", 0.66, 0.66, "PVC Fittings Online", part_no="417-005", modeled_const="PVC45_SOCKET", url="https://www.pvcfittingsonline.com/products/417-005-1-2-schedule-40-pvc-45-ell", datasheet="eng-specs/Spears_417_005_Specification_Sheet.pdf",
         spec="9 used + 2 spare: 6 as the upper elbow of each step where the four under-walkway pipes cross the near cantilever arm (walkway Sheet 9, Detail H), 2 where the IBC-3 draw steps sideways to its tee, 1 between CV-3 and the waste merge tee. SPEARS ONLY: Charlotte's 417-005 is longer and stands too high for the pipe cover. Hub Ø27.8mm, ±1.6mm by the maker: measure all 11 and use the smallest six under the cover. $0.66 each, sold singly (checked 2026-12-26)."),
    Part("street-elbow-45-half", '1/2" PVC Sch-40 45° street elbow, plug × socket (Spears 427-005)', "plumbing-fittings",
         "water", 8, "ea", 0.63, 0.63, "PVC Fittings Online", part_no="427-005", modeled_const="PVC45_STREET", url="https://www.pvcfittingsonline.com/products/1-2-sch-40-pvc-45-street-elbow-spig-x-soc-427-005", datasheet="eng-specs/Spears_427_005_Specification_Sheet.pdf",
         spec="6 used + 2 spare: the lower elbow of each step, its plug trimmed about 4mm and glued straight into the 417-005 above it. SPEARS ONLY, as its partner. $0.63 each, sold singly (checked 2026-12-26)."),
    Part("tee-half", '1/2" PVC Sch-40 slip tee', "plumbing-fittings",
         "water", 6, "ea", 0.81, 0.81, "Home Depot", part_no="PVC024000600HD", url="https://www.homedepot.com/p/203812195", datasheet="eng-specs/charlotte-specs.pdf", spec="5 used + 1 spare: the X1 fill tee (→ BV-16 / BV-17), the Blue draw tee (BV-12 + BV-13 → BV-01), the IBC-3 draw tee (→ BV-03 / BV-02), the IBC-4 waste merge tee, and the trunk tee under 3W-BV-05 (→ selector / TAP-01). The sample taps SV-01 / SV-02 are in-line valves and need none. Charlotte PVC Sch-40 S×S×S — CONFIRMED slip / solvent-cement (2026-07-28), NOT threaded."),
    Part("tee-gauge", '1/2" PVC Sch-40 tee with a 1/4" FNPT branch (Spears 402-072)', "plumbing-fittings",
         "water", 1, "ea", 1.40, 1.40, "PVC Fittings Online", part_no="402-072", modeled_const="GAUGE_TEE", url="https://www.pvcfittingsonline.com/products/1-2-x-1-4-sch-40-pvc-reducing-tee-socket-x-fipt-402-072",
         spec="In the riser to filter F-01, its threaded branch toward the walkway: takes the pressure gauge. Slip x slip x 1/4in FNPT, 57mm along the pipe. $1.40 each, sold singly (listing opened 2026-12-28).", datasheet="eng-specs/Spears_Sch40_White_Fittings_Weights_Dimensions.pdf"),
    Part("pressure-gauge", 'Pressure gauge, 2" dial, 0-60 PSI, 1/4" MNPT back mount (ProSense G20-BD60-4CB)', "plumbing-fittings",
         "water", 1, "ea", 12.00, 12.00, "AutomationDirect", part_no="G20-BD60-4CB", modeled_const="GAUGE_G20", url="https://cdn.automationdirect.com/static/specs/cutsheet/G20-BD60-4CB_cutsheet.pdf",
         spec="On the riser to filter F-01, 1.65m above the floor, facing the walkway: the sediment filter is changed at 12 PSI. Brass and phosphor-bronze wetted parts, dry steel case, dial 54.8mm, 46.9mm long over its thread. Thread sealed with PTFE tape. $12.00 in the maker's price list (opened 2026-12-28).", datasheet="eng-specs/ProSense_G20-BD60-4CB_Dimensions.pdf"),
    Part("pvc-adapter-half", '1/2" PVC slip×MNPT male adapter', "plumbing-fittings",
         "water", 38, "ea", 0.79, 0.79, "Home Depot", part_no="PVC021090600HD", url="https://www.homedepot.com/p/203811636", datasheet="eng-specs/charlotte-specs.pdf", spec="A pipe's end into a threaded port: 33 in the 3D model — the ball valves BV-01/02/03/07/12–17, 3W-DV-02, 3W-DV-01's two swivel elbows, CV-1 to CV-3, the X3 / X4 bushings and one on top of each of the 4 dip tubes, screwed up into the draw caps' bushings — + 5 at 3W-BV-05 and BV-06 = 38. Charlotte PVC021090600HD."),
    Part("dv01-male-adapter", '1/2" PVC socket×MNPT male adapter (3W-DV-01)', "plumbing-fittings",
         "water", 1, "ea", 0.57, 0.57, "McMaster-Carr", part_no="4880K61", modeled_const="MA_4880K61", url="https://www.mcmaster.com/4880K61/", spec='3W-DV-01, the inlet port: threaded into the 1/2" FNPT port of the SMC 639; the 1/2" pipe glues into its socket. The valve\'s other two ports take a pump-swivel-elbow each. McMaster 4880K61: 1/2" Sch40 PVC straight adapter, cement socket female × NPT male, 1.573" long, 1.08" socket OD, 0.77" socket depth, hex 1.111", NSF/ANSI 61. McMaster $0.57 (2026-11-30).',
         datasheet="eng-specs/4880K61_Standard-Wall PVC Pipe Fitting for Water.pdf"),
    Part("pvc-adapter-1in", '1" PVC slip×MNPT male adapter', "plumbing-fittings",
         "water", 4, "ea", 1.16, 1.16, "Home Depot", part_no="PVC021091000HD", url="https://www.homedepot.com/p/203811640", datasheet="eng-specs/charlotte-specs.pdf", spec='1" landings (4, 2026-11-30 all-1/2in): the filter-skid inter-stage F1 OUT, F2 IN/OUT, F3 IN — threaded into the Big Blue 1in NPT ports; the F1 inlet and F3 outlet take a 1×1/2 bushing-reducer instead.'),
    # Joint convention §5.1 — Option C hybrid (2026-07-27): permanent slip couplings on the run,
    Part("coupling-half", '1/2" PVC Sch-40 slip coupling', "plumbing-fittings",
         "water", 5, "ea", 0.74, 0.74, "Home Depot", part_no="PVC021000600HD", url="https://www.homedepot.com/p/203811331", datasheet="eng-specs/charlotte-specs.pdf", spec="Permanent solvent-weld run joins (4×) + the tray-sump strainer socket (1×, the R441008 spigot pushes in). Charlotte PVC Sch40 S×S coupling."),
    Part("bushing-reducer", '1/2"×1" NPT bushing reducer', "plumbing-fittings",
         "water", 2, "ea", 2.86, 2.86, "Home Depot", part_no="PVC021121800HD", url="https://www.homedepot.com/p/204836713", datasheet="eng-specs/charlotte-specs.pdf", spec="A hose barb (ibc-flex-barb-m) into a filter's 1in port, threaded on both sides. Charlotte PVC Sch40 1×½ reducer bushing. 2: one into the F1 inlet, one into the F3 outlet (the filter-skid inter-stage stays 1in at the Big Blue ports; the hoses either side are on 1/2in barbs)."),
    # A hose at every pump, accumulator and tote cap and at the filter bank, straight glued pipe for the long runs: the hose takes up
    # the side steps too short for two elbows, keeps pump vibration and a shifting tote off the glued joints, and comes off with a
    # screwdriver. The barbs are made for a 5/8in bore ("for 1/2 pipe size", barb OD 0.65in).
    Part("water-hose", '5/8" ID wire-reinforced clear PVC hose, FDA (Trident 163)', "plumbing-fittings",
         "water", 50, "ft", 2.64, 2.64, "Fisheries Supply", part_no="163-0586", modeled_const="HOSE_163", url="https://www.fisheriessupply.com/trident-marine-series-163-clear-wire-reinforced-pvc-hose-fda-approved",
         spec="All 25 hoses of the water system, 44.3ft in the 3D model with the ends on the barbs; the rest is for trimming. Steel wire inside, so a pump's suction can't flatten it: 22.6mm outside, least bend radius 33mm (the tightest hose here is 37.8mm), vacuum 12.8 PSI, 77 PSI working, drinking-water grade. Sold by the foot; price from the shop's page 2026-12-28.",
         datasheet="eng-specs/Trident_163_Series_Wire_Reinforced_PVC_Hose.pdf"),
    Part("pump-swivel-elbow", '1/2" swivel elbow, FNPT nut × MNPT (Shurflo 244-3366)', "plumbing-fittings",
         "water", 13, "ea", 5.35, 5.35, "Fisheries Supply", part_no="244-3366", modeled_const="SWIVEL_ASSUMED", url="https://www.fisheriessupply.com/shurflo-pump-fittings-adapters/244-3366",
         spec="The pump maker's own elbow: its loose nut goes on the pump's male port by hand and an ibc-flex-barb-f screws on its other end, so a pump comes off without tools on the pipe. 9 at the pumps (all ten ports but P-04's outlet, which takes an ibc-flex-barb-f straight), 2 on ACC-01, 2 in 3W-DV-01's recycle and waste ports (there the elbow's thread goes into the valve and its nut takes a male adapter) = 13. ITS SIZES ARE ASSUMED (no drawing found): measure one before assembly — a nut up to Ø38mm fits, Ø44mm touches at P-03 and P-05 (build checkpoints).",
         datasheet="none published: Pentair / Shurflo elbow page and Fisheries Supply listing, no dimensions"),
    Part("cap-street-elbow", '1/2" PVC Sch-40 threaded street elbow, MNPT × FNPT (Spears 412-005)', "plumbing-fittings",
         "water", 8, "ea", 0.87, 0.87, "Maxx Supply", part_no="412-005", modeled_const="EL90_STREET_NPT", url="https://maxx-supply.com/elbow-90-degree-street-mpt-x-fpt-pvc-schedule-40-1-2-412-005/",
         spec="One on each tote-cap port: screwed into the ibc-npt-bushing, it turns the hose level under the cage of the tote above; an ibc-flex-barb-m screws into its other end. $0.87 (2026-12-28).",
         datasheet="eng-specs/Spears_Sch40_White_Fittings_Weights_Dimensions.pdf"),
    Part("ibc-flex-barb-m", '1/2" MNPT × 1/2" hose barb (McMaster 48315K91)', "plumbing-fittings",
         "water", 34, "ea", 1.63, 1.63, "McMaster-Carr", part_no="48315K91", url="https://www.mcmaster.com/48315K91/", spec='The hose end at a female thread: valves, tote-cap elbows (cap-street-elbow), the filters\' reducers and the female adapters on the pipe ends (34). McMaster 48315K91 high-pressure plastic barb, 1/2in NPT male × 1/2in hose (barb OD 0.65in, for the 5/8in bore), 2.406in long. McMaster $1.63 (2026-11-30).',
         datasheet="eng-specs/48315K91_High-Pressure Plastic Pipe Fitting for Water.pdf"),
    Part("ibc-flex-barb-f", '1/2" FNPT × 1/2" hose barb (McMaster 48315K98)', "plumbing-fittings",
         "water", 16, "ea", 4.83, 4.83, "McMaster-Carr", part_no="48315K98", url="https://www.mcmaster.com/48315K98/", spec='The hose end at a male thread: the swivel elbows on the pumps and ACC-01, P-04\'s outlet, the sample taps and ACC-02 (16). McMaster 48315K98 high-pressure plastic barb, 1/2in NPT female × 1/2in hose (barb OD 0.65in, for the 5/8in bore), 2.406in long, Ø1.188in nut. McMaster $4.83 (2026-11-30).',
         datasheet="eng-specs/48315K98_High-Pressure Plastic Pipe Fitting for Water.pdf"),
    Part("check-valve-half", '1/2" NPT poppet check valve (SMC Series 685) — CV-1 (X1 fill) + CV-2 / CV-3 (waste legs into the IBC-4 merge)', "plumbing-fittings",
         "water", 3, "ea", 11.07, 11.07, "US Plastic Corp", part_no="22210", url="https://www.usplastic.com/catalog/item.aspx?itemid=36847",
         spec='CV-1 in-line on the X1 fill just after the camlock (stops the Blue totes back-feeding the external fill). CV-2/CV-3 in-line on each inbound waste leg just before the low IBC-4 merge tee (foot of the drain-riser spine; the poppet check works in any orientation): CV-2 on the DV-01 reject leg, CV-3 on the DV-02 waste leg. Each leg is one-way into the tee, so one leg cannot back-feed the other and the IBC-4 riser column cannot drain back through DV-01 into the filter train (the pumps\' integral checks sit upstream of the diverters and do not cover this). SMC Series 685 poppet check, 1/2" FNPT × FNPT, stainless spring, 1/3 psi cracking, 125 psi, 140°F; 64.0mm long, Ø36.6 body, 28.4mm hex ends (SMC drawing of the PVDF body, eng-specs/PVDFCHK685-8F8F-B_0_33LB.pdf). No unions: unscrew from the leg for service. US Plastic 22210 (polypropylene body, FKM seals) $11.07 (checked 2026-11-29).',
         datasheet="eng-specs/PVDFCHK685-8F8F-B_0_33LB.pdf"),
    Part("ribbon-support-beam", "Steel flat bar 25×3mm — ribbon support cross-brace", "steel-structural",
         "water", 1, "3ft bar", 17.57, 17.57, "McMaster-Carr", part_no="6775T373", url="https://www.mcmaster.com/6775T373/", dims="25×3mm × 3 ft", spec="Low-carbon steel flat bar 25×3mm × 3 ft. Welded between the two right-walkway long bearers at 4 stations to carry the under-walkway pipe ribbon (four corridor↔pinhole lines); 4 braces 143mm (centered in the 143.4 gap) each, butted between the long beams' inner faces = cut from 1× 3-ft bar.", panel="Corridor",
         datasheet="eng-specs/6775T373_Low-Carbon Steel Bar.pdf"),
    Part("ptfe-tape", "Thread seal tape (PTFE)", "adhesives-finishes",
         "water", 1, "5-pack", 2.36, 2.36, "Home Depot", part_no="178523", url="https://www.homedepot.com/p/202280392", spec='Harvey 178523 PTFE thread-seal tape, 1/2in × 260in, 5 rolls per pack. Home Depot $2.36 (2026-11-30).'),
    # — pipe (80–114) —
    Part("pvc-half", '1/2" PVC Sch-40 pipe', "plumbing-fittings",
         "water", 14, "stick", 4.81, 4.81, "Home Depot", part_no="30-05010HD",
         url="https://www.homedepot.com/p/319692959",
         spec="All ½in runs: 35.1m in the 3D model, in 95 lengths that nest on 12 sticks, + 2 sticks for spoiled cuts = 14× 10-ft sticks. The Blue supply trunk's 3.3m length is joined with a coupling-half. PVC Sch-40 solvent-weld (IPEX potable-pressure)."),
    Part("pvc-1in", '1" PVC Sch-40 pressure pipe', "plumbing-fittings",
         "water", 1, "stick", 8.65, 8.65, "Home Depot", part_no="22405", url="https://www.homedepot.com/p/319692953", spec="IPEX 1\"×10 ft white PVC Sch-40 POTABLE PRESSURE water pipe (model 22405); 1 stick: the filter-skid inter-stage F1 → F2 → F3 and the port stubs (0.4m in the 3D model, 2026-11-30) — every other line is 1/2in."),
    Part("pvc-three-quarter", '3/4" PVC Sch-40 pipe', "plumbing-fittings",
         "water", 1, "stick", 5.76, 5.76, "Home Depot", part_no="PVC-04007-0600", url="https://www.homedepot.com/p/100348472", spec="TAP-01 chem-tap branch (the only ¾in run): 1.45m in the 3D model (2026-12-11) up the pinhole wall over the chem shelf to BV-04 → one 10-ft stick. PVC Sch-40 pressure pipe (plain end), $5.76/stick."),
    Part("pump-flex-clamp", '1/2"–1 1/4" SS hose clamp (water hoses)', "fasteners-hardware",
         "water", 5, "10-pack", 17.98, 17.98, "Home Depot", part_no="202262870", url="https://www.homedepot.com/p/Everbilt-1-2-1-1-4-in-Stainless-Steel-Hose-Clamp-10-Pack-671255E/202262870", spec="Everbilt 671255E ½–1¼\" SS hose clamp — one on each hose end, 25 × 2 = 50 → 5× 10-pack, no spare. Firm $17.98/10-pack (Home Depot 2026-08-07)."),
    # — electrical, wiring only (35) —
    Part("water-wire-14awg", "14 AWG duplex marine wire", "electrical-distribution",
         "water", 25, "ft", 0.68, 0.68, "Waytek Wire", part_no="MCB14-2", url="https://www.waytekwire.com/product/multi-conductor-marine-cable-mcb14-2", datasheet="eng-specs/mc16-2_Datasheet.pdf", spec="Tinned-copper 2-conductor marine cable, cut to 25 ft (block → pump branches in the corridor, 5.3m, and their ends). A jacketed duplex CABLE (distinct product from the dry hook-up spools), so it is left at 14 AWG and is not part of the single dry-distribution gauge; bump to MCB12-2 only if a zero-14-AWG BOM is wanted."),
    Part("pump-cable-14-4", "Round boat cable, 14 AWG 4-core, tinned copper, UL 1426 — pump feed", "electrical-distribution",
         "water", 30, "ft", 2.35, 2.35, "Nassau National Cable", "awcwire (Cobra B6W14T-4)", url="https://nassaunationalcable.com/products/14-awg-4-conductor-white-jacket-round-boat-cable",
         modeled_const="PUMP_CABLE_OD", datasheet="eng-specs/awcwire-B6W14T-4_4-core_14AWG.html",
         spec="Pump switch on the power panel → through the fuse box (one 3/8in gland in, one out) → riser and ceiling trunk → 12V distribution block in the corridor: 6.9m in one length, both pump circuits (C1 and C2, a + and a − core each). No splices. Its jacket starts just under the box's bottom gland, is taken off between the two glands (the two − cores join the fuse block there) and between the top gland and the riser (the turns there are too tight for the jacket), and is opened in the ceiling trunk above P-04, where C2's two cores turn off and drop to P-04 in split loom (corrugated-conduit); leave 2m of those two cores when cutting. About Ø10.4 (0.408in, [Cobra B6W14T-4](https://www.awcwire.com/product/b6w14t-4)): check that the 3/8in glands close on the cable bought."),
    Part("water-blade-fuses", "Blade fuses — 15A (C1) + 10A (C2)", "electrical-distribution",
         "water", 1, "pack", 7.99, 7.99, "Amazon", part_no="B07WP5FWJJ", url="https://www.amazon.com/dp/B07WP5FWJJ", spec="ATC/ATO blade fuse assortment (incl. 15A + 10A) — Circuit C is dual-fused on the Blue Sea 5026: **C1** 15A (corridor pumps P-01/02/03/05 feed, one at a time) + **C2** 10A (tray-drain P-04, its own feed). Both gated by the 2-pole master pump switch. Also the 10A fuses of the two fan circuits (A and B, one at the 5026 and one in each fan-fuse-holder) and the contactor's own in the 5045: six 10A in use, so check the pack holds that many and spares. +spares for D/F."),
    # — processing consumables (241) —
    Part("ldpe-sheeting", "6-mil black LDPE sheeting", "tools-safety",
         "water", 1, "roll", 54.85, 54.85, "Home Depot", part_no="59803", url="https://www.homedepot.com/p/332821399", spec="Film-Gard 8 ft × 100 ft × 6-mil black poly (800 sq ft). Water splash/light-proof sheeting + the tray liners are cut from this same roll (tray-liner line retired 2026-07-27 — same material, ~10 liners/roll). Re-count area if the water use alone exceeds 800 sq ft."),
    Part("ph-meter", "Apera Instruments AI311 PH60 pH meter", "tools-safety",
         "water", 1, "ea", 79.76, 79.76, "Amazon", part_no="B01ENFOIQE",
         url="https://www.amazon.com/dp/B01ENFOIQE",
         spec="Waterproof, 0–16 range, ±0.01 accuracy"),
    Part("ph-calibration", "pH calibration solution set", "tools-safety",
         "water", 1, "set", 7.99, 7.99, "Amazon", part_no="B09DCP4HNH", url="https://www.amazon.com/dp/B09DCP4HNH", spec="BOJACK pH 4.00 + 6.86 + 9.18 buffer powder sachets — meter recalibration"),
    Part("citric-acid", "Citric acid, food grade, 6 lb", "tools-safety",
         "water", 2, "bag", 29.98, 29.98, "Amazon", part_no="B0F1CKRT7G", url="https://www.amazon.com/dp/B0F1CKRT7G", spec="pH adjustment (acidifier), 6 lb/bag"),
    Part("ghs-labels", "Chemical-resistant labels (GHS)", "tools-safety",
         "water", 1, "pack", 23.99, 23.99, "Amazon", part_no="B0BWFW5481", url="https://www.amazon.com/dp/B0BWFW5481", spec="GHS pre-printed pictogram secondary-container labels, perforated — for the 4 IBC totes (pictograms pre-printed; hand-write the reagent name). Amazon B0BWFW5481 $23.99 firm (2026-08-01)."),
    Part("nitrile-gloves", "Nitrile gloves, box of 100", "tools-safety",
         "water", 2, "box", 14.99, 14.99, "Amazon", part_no="B0CMZ5VXMS", url="https://www.amazon.com/dp/B0CMZ5VXMS", spec="TitanFlex nitrile, textured, box of 100 (size M/L)."),
    # — printmaking tools (print-tools) + operator safety (safety) — master-shopping-list §2; costing TOOLS/SAFETY —
    Part("print-foam-roller", "Foam roller, 18in wide", "tools-safety",
         "print-tools", 3, "ea", 10, 10, "Home Depot", part_no="00R2320180", url="https://www.homedepot.com/p/204329821", supplier_alt="art supply", spec="Sensitizer application — two wet-on-wet coats; operating manual §0.4.6. Candidate: Wooster 18in × 1/4in Epoxy Glide cover 00R2320180 (HD 204329821, ~$10) + Wooster 18in Big Ben frame 0BR0450180 (~$22) — no 18in foam cover at Home Depot (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-foam-brush", "Foam brush, 4in wide", "tools-safety",
         "print-tools", 6, "ea", 2.5, 2.5, "Home Depot", part_no="4259", url="https://www.homedepot.com/p/205034219", supplier_alt="art supply", spec="Edge and detail work after rolling. Candidate: Jen 4in poly foam brush #4259, sold as a 24-case ($26.88; HD 205034219) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-uv-glasses", "UV-blocking safety glasses", "tools-safety",
         "print-tools", 2, "pair", 10, 10, "Amazon", part_no="B08B78Z4SQ", url="https://www.amazon.com/dp/B08B78Z4SQ", supplier_alt="safety supply", spec="Worn while handling sensitizer. Candidate: Klein Tools 60171 safety glasses 2-pack, Z87.1+, 99.9% UV ($17.98) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-apron", "Chemical-resistant apron, full length", "tools-safety",
         "print-tools", 2, "ea", 15, 15, "Amazon", part_no="B0DGGB21R7", url="https://www.amazon.com/dp/B0DGGB21R7", supplier_alt="safety supply", spec="Sensitizer and wash handling. Candidate: VICOGARD 47in heavy-duty PVC apron 2-pack (price not seen) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-red-headlamp", "Red LED safelight headlamp", "tools-safety",
         "print-tools", 2, "ea", 15, 15, "Amazon", part_no="B0D6XXZMCG", url="https://www.amazon.com/dp/B0D6XXZMCG", supplier_alt="", spec="Wearable red light for loading inside the container (separate from the Circuit-D strips). Candidate: Chemailon headlamp 2-pack with red mode ($18.04; alt Energizer B0GYV9PM6H) — check red turns on without a white flash (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-timer", "Digital timer", "tools-safety",
         "print-tools", 1, "ea", 15, 15, "Amazon", part_no="B08P576W9F", url="https://www.amazon.com/dp/B08P576W9F", supplier_alt="camera store", spec="Exposure timing. Candidate: Kyzistn stainless magnetic loud-alarm timer ($9.99) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-step-stool", "Folding step stool", "tools-safety",
         "print-tools", 1, "ea", 25, 25, "Home Depot", part_no="GLS-2CS-2", url="https://www.homedepot.com/b/Tools-Ladders-Step-Stools/N-5yc1vZc5ts", supplier_alt="", spec="Reach to the top of the image plane. Candidate: Gorilla Ladders GLS-2CS-2 2-step steel stool, 225 lb ($26.97–32.97) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-spray-bottle", "Spray bottle, 1 liter", "tools-safety",
         "print-tools", 2, "ea", 7.5, 7.5, "Amazon", part_no="B07VKBVDLP", url="https://www.amazon.com/dp/B07VKBVDLP", supplier_alt="garden supply", spec="Misting in low-humidity conditions. Candidate: Uineko 32oz HDPE spray bottle 2-pack ($8.07) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-consumables-restock", "Consumables restock — foam rollers, brushes, gloves", "tools-safety",
         "print-tools", 1, "session", costing.CONSUMABLES_RESTOCK_PER_SESSION, costing.CONSUMABLES_RESTOCK_PER_SESSION, "Home Depot", supplier_alt="Amazon", spec="Replacement rollers, brushes and gloves worn out in a printing session; recurs each session — the build budget carries one; the recurring cost is in project-cost-breakdown §13 (per print).", note="Estimate (2026-11-23), per session"),
    Part("print-roller-tray", "Paint roller tray, 18in", "tools-safety",
         "print-tools", 2, "ea", 5, 5, "Home Depot", part_no="MHT 18", url="https://www.homedepot.com/p/100670850", supplier_alt="", spec="Holds the working sensitizer for the 18in foam rollers — one per coat pass (manual §0.4.6). Candidate: 18in deep-well plastic tray MHT 18 (HD 100670850, $18.97 each — over the $5 budget) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-mixing-jug", "Mixing jug, 2 L, graduated, HDPE/PP", "tools-safety",
         "print-tools", 3, "ea", 8, 8, "Amazon", part_no="B08HNCWLQ7", url="https://www.amazon.com/dp/B08HNCWLQ7", supplier_alt="lab supply", spec="Part A, Part B, and the mixing jug for the working sensitizer (manual §0.4.3, §2.4.2); chemical-resistant plastic, never metal. Candidate: TCP Global 2L PP graduated pitcher 4-pack (price not seen; lab alt EISCO B0GGGZC78Q) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-funnel-rod", "Funnel + stirring rod set", "tools-safety",
         "print-tools", 1, "set", 8, 8, "Amazon", supplier_alt="lab supply", spec="Decanting Part A/B into dark bottles and stirring (manual §0.4.4).", note="SKU pending — estimate (2026-11-23), source at build"),
    Part("print-paper-filters", "Paper coffee filters, #4 cone (100-pack)", "tools-safety",
         "print-tools", 1, "pack", 4, 4, "Amazon", part_no="B00KOAPUKQ", url="https://www.amazon.com/dp/B00KOAPUKQ", supplier_alt="grocery", spec="Filtering crystals out of the mixed sensitizer into the roller tray, in the funnel (manual §2.4.5). Candidate: Melitta 624102 #4 white filters, 100 ct ($7.56) (search listing 2026-12-11 — confirm at order).", note="SKU pending — estimate (2026-12-02), source at build"),
    Part("print-scale", "Digital scale, 1 g resolution, ≥2 kg", "tools-safety",
         "print-tools", 1, "ea", 25, 25, "Amazon", part_no="B07FWSZ56T", url="https://www.amazon.com/dp/B07FWSZ56T", supplier_alt="", spec="Weighing the reagents per print (manual §0.4.5). Candidate: Etekcity 5kg / 1g stainless scale (~$12–14) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-thermo-hygrometer", "Digital thermometer-hygrometer", "tools-safety",
         "print-tools", 1, "ea", 12, 12, "Amazon", part_no="B01H1R0K68", url="https://www.amazon.com/dp/B01H1R0K68", supplier_alt="", spec="Humidity check before coating (manual §2.2) and interior temperature before entry (heat safety, §1.6). Candidate: ThermoPro TP50 ($10.99) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-spirit-level", "Spirit level, 24in", "tools-safety",
         "print-tools", 1, "ea", 15, 15, "Home Depot", part_no="00146", url="https://www.homedepot.com/b/Tools-Measuring-Tools-Levels/N-5yc1vZc254", supplier_alt="", spec="Container floor level on site (manual §1.1.1); chem-shelf level. Candidate: Husky 00146 24in aluminum + 9in torpedo level set ($24.97; single-level alt Empire E75.24) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-gaffer-tape", "Gaffer tape, black, 2in", "tools-safety",
         "print-tools", 1, "roll", 15, 15, "Amazon", part_no="B00GZE3UJ8", url="https://www.amazon.com/dp/B00GZE3UJ8", supplier_alt="B&H", spec="Light-leak repair alongside black silicone (manual §0.4.23, §1.8), and the cover over each fan converter's green light. Candidate: Gaffer Power black 2in × 30yd (~$19.83) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("print-ph-strips", "pH test strips", "tools-safety",
         "print-tools", 1, "pack", 10, 10, "Amazon", part_no="B07CZ1X7SB", url="https://www.amazon.com/dp/B07CZ1X7SB", supplier_alt="", spec="Quick wash-water check between pH-meter readings. Candidate: ESEE pH 0–14 strips, 100 ct ($9.99) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("trial-step-tablet", "Step tablet, 21-step transmission, calibrated (Stouffer T2115C)", "tools-safety",
         "print-tools", 1, "ea", 24.25, 24.25, "Stouffer", supplier_alt="Freestyle Photo", part_no="T2115C",
         url="https://www.stouffer.net/Productlist.htm", datasheet="http://www.stouffer.net/TransPage.htm",
         spec="Sensitizer-trial contact target (sensitizer-trials.md §3, Appendix A): 21 steps, 0.15 density per step to 3.05, 1/2 × 5in; calibrated, so each step's measured density is supplied.",
         note="Firm $24.25 (Stouffer direct, calibrated T2115C, checked 2026-12-02); clears Stouffer's $20 minimum order on its own."),
    Part("trial-gray-scale", "Reflection gray scale, Kodak/Tiffen Q-13", "tools-safety",
         "print-tools", 1, "ea", 58.5, 58.5, "B&H", supplier_alt="Adorama", part_no="041771527655",
         url="https://www.bhphotovideo.com/c/product/26662-REG/Kodak_1527654_Color_Separation_Guide_and.html",
         datasheet="https://www.kodak.com/en/motion/page/color-separation-guides-and-gray-scales",
         spec="Sensitizer-trial density reference for the flatbed-scan reading (sensitizer-trials.md §3.0): 20 steps, 0.10 density per step, 0.0–1.90.",
         note="Firm $58.50 (B&H, Kodak 1527654 Color Separation Guide and Gray Scale, UPC 041771527655, checked 2026-12-02)"),
    Part("safety-first-aid", "First aid kit, ANSI Class A", "tools-safety",
         "safety", 1, "ea", 35, 35, "Staples", part_no="91324", url="https://www.staples.com/product_24542379", supplier_alt="safety supply", spec="Remote deployment. Candidate: First Aid Only 91324, ANSI 2021 Class A, 25-person ($31.59–34.29) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("safety-extinguisher", "Fire extinguisher, ABC, 5 lb", "tools-safety",
         "safety", 1, "ea", 40, 40, "Home Depot", part_no="FX340SC-2", url="https://www.homedepot.com/p/303567108", supplier_alt="Costco", spec="Electrical and general fire. Candidate: Kidde FX340SC-2, 3-A:40-B:C, 5.5 lb (HD 303567108, $52.47 — over the $40 budget) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("safety-gfci-tester", "GFCI outlet tester", "tools-safety",
         "safety", 1, "ea", 12, 12, "Home Depot", part_no="RT210", url="https://www.homedepot.com/p/206517824", supplier_alt="Amazon", spec="Verify GFCI protection on shore power and the Circuit-E outlet. Candidate: Klein RT210 GFCI tester ($12.97–14.97; budget alt Gardner Bender GFI-3501 $4.99) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("safety-voltage-tester", "Non-contact voltage tester", "tools-safety",
         "safety", 1, "ea", 25, 25, "Amazon", part_no="B099SJ6469", url="https://www.amazon.com/dp/B099SJ6469", supplier_alt="Fluke", spec="Before any electrical work. Candidate: Klein NCVT1P 50–1000V non-contact tester pen (~$9.49) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("safety-sunscreen", "Sunscreen SPF 50+, pump bottle", "tools-safety",
         "safety", 2, "ea", 10, 10, "Amazon", part_no="B004CDV7EY", url="https://www.amazon.com/dp/B004CDV7EY", supplier_alt="Costco", spec="Exterior deployment in hot climate. Candidate: Banana Boat Sport SPF 50, 12oz (not a pump; no SPF 50 pump bottle found) ($9.32) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    Part("safety-water-jug", "Insulated drinking water jug, 1 gal", "tools-safety",
         "safety", 2, "ea", 15, 15, "Amazon", part_no="B0D53GX8J1", url="https://www.amazon.com/dp/B0D53GX8J1", supplier_alt="REI", spec="Operator hydration in desert heat. Candidate: Igloo Laguna 1 gal 00031381 (price not seen) (search listing 2026-12-11 — confirm at order).", note="SKU candidate 2026-12-11 (search listing) — confirm at order"),
    # — ibc-frame (ibc-stacking-report §9 Cost Summary) — itemized, sums to costing frame (955–1,455) —
    Part("ibcf-rhs", "2×2×0.120in steel SHS, A500, 20 ft (240in) sticks — uprights + rings", "steel-structural",
         "ibc-frame", 2, "20 ft stick", 232.01, 232.01, "Online Metals", "Metal Supermarkets", part_no="10343", url="https://www.onlinemetals.com/en/buy/carbon-steel/2-x-0-12-carbon-steel-square-tube-a500-a513-hot-rolled/pid/10343", dims="ORDER: A500 square tube 2 × 2 × 0.120in, 2 × 240in sticks. CUT: per stick 2 × 88-15/16in (2,259mm) uprights + the ring rails (§3.9 nesting: 3 × 15-11/16in + 2 × 6-5/8in / 1 × 15-11/16in + 1 × 6-5/8in)", spec="Deep 4-leg box: 4 uprights + the top/bottom ring rails (cut list §3.9: 11.14 m of 50.8×50.8×3 SHS → 2 × 20 ft sticks: each carries 2 uprights (2,259mm) + the rings, nested by ibc_frame_cutlist — Metal Supermarkets' longest is 240in). MATERIAL = 2×2×⅛in A500 square tube (US equiv, confirmed 2026-08-01). Online Metals #10343 2 × 2 × 0.120in A500/A513, $232.01 per 240in stick (checked 2026-12-22; LA will-call pickup; Metal Supermarkets $304.86). Full 20–24 ft sticks ship only by freight or yard pickup.",
         note="2026-12-22: Metal Supermarkets → Online Metals #10343, $232.01 per 240in, LA pickup (was $304.86) (−146). 2026-12-22: 24 ft → 20 ft (240in) sticks, Metal Supermarkets' longest; still 2 sticks (was 2 × 24 ft at $15.24/ft). 2026-12-21: re-priced at the panel's retail $/ft pending the bulk tube quote (was est. $30–45 per stick)"),
    Part("ibcf-front-bar-rhs", "2 × 1 × 0.120in steel RHS, A500, 20 ft (240in) sticks — front retaining bars", "steel-structural",
         "ibc-frame", 2, "20 ft stick", 178.80, 178.80, "Online Metals", "Metal Supermarkets", part_no="10125", url="https://www.onlinemetals.com/en/buy/carbon-steel/1-x-2-x-0-12-carbon-steel-rectangle-tube-a500-a513-hot-rolled/pid/10125", note="2026-12-22: Metal Supermarkets → Online Metals #10125, $178.80 per 240in, LA pickup (was $283.29) (−209). 2026-12-22: 2 × ¾ → 2 × 1 × 0.120in, the size Metal Supermarkets and Grainger stock: mounted 1/4in proud of the uprights on packers (ibcf-bar-packer) so its back face stays 0.95mm off the tote; same 2 sticks. 2026-12-22: 24 ft → 20 ft (240in) sticks, Metal Supermarkets' longest; still 2 (5 + 3 bars). 2026-12-21: re-priced at the door frame's 2 × 1 retail $/ft pending the bulk tube quote (was est. $30–45 per stick)", dims="ORDER: A500 rect. tube 2 × 1 × 0.120in, 2 × 240in sticks. CUT: 8 × 41in (1041mm) (5 on one stick, 3 on the other)", spec="The 8 front retaining bars (2 per tote face, 1,041mm each; cut list §3.9: 8.33 m → 2 × 20 ft sticks, 5 + 3 bars), US stock 2 × 1 × 0.120in (50.8 × 25.4 × 3.05mm) A500 RHS. The 1in depth is deeper than the 20mm slot in front of the totes, so the bar stands 1/4in (6.35mm) proud of the front uprights' front face — its back face 0.95mm off the tote — with a 1/4in packer (ibcf-bar-packer) between each corridor-end cleat front plate and the upright (ibc-frame Sheet 4 Det B). Bar SF 2.15 bar-alone in the loaded-transport case (ibc_frame_load.py; the ¾in bar was 1.42, marginal). Online Metals #10125 2 × 1 × 0.120in A500/A513, $178.80 per 240in stick (checked 2026-12-22; LA will-call pickup; Metal Supermarkets $283.29). Split out of ibcf-rhs 2026-12-18."),
    Part("ibcf-feet", "Foot plates — 1/2 × 4in A36 flat bar, 3 ft (4 × 6in)", "steel-structural",
         "ibc-frame", 1, "3 ft bar", 25, 40, "Metal Supermarkets", dims="ORDER: A36 HR flat bar 1/2 × 4in × 3 ft. CUT: 4 × 6in (152.4mm)", note="2026-12-22: imperial stock — 6 × 4in feet from 1/2 × 4in flat bar (was 150 × 100mm cut plate, est. $5–10 ea)", spec="Deep-box upright floor feet (one per leg), 6 × 4in (152.4 × 101.6mm) cut from a 3 ft length of 1/2 × 4in A36 flat bar (4 × 6in + kerfs is just over 2 ft): the upright welds flush with the plate's tote-side edge and a corridor-side tab carries the 2 foot bolts (25mm in from its edge) — nothing reaches under a bottom-tote pallet; front feet shift +X clear of the tray"),
    Part("ibcf-hangers", f"Wall-hanger inside plate — 3/16in steel plate, {_cut.WH_PLATE_W} × {_WH_LONG} (the wall-end L-cleat welds to it, W5)", "steel-structural",
         "ibc-frame", 8, "ea", 7.5, 12.5, "Local fab", spec=f"Wall hangers — a 3/16in (4.76mm) A36 inside plate with a 5/16in L-cleat welded to it (W5) — 8 IDENTICAL 2-bolt hangers, one per front retaining bar (the pair uses identical hangers for fab simplicity — 2026-08-14). Each through-bolted (2× M12×{_cut.k.IBC_WH_BOLT_L}, bolt-m12x75) to its own exterior backing plate, {_WH_BACK} (ibcf-wall-backing), on the outside of the container side wall; 16 wall penetrations in all (8 hangers × 2). The wall-end L-cleat (ibcf-bar-cleat) is fillet-welded to the inside plate (W5)."),
    Part("ibcf-dring", "Weld-on D-ring, 3/8in rod (McMaster 3028T31)", "fasteners-hardware",
         "ibc-frame", 8, "ea", 4.95, 4.95, "McMaster-Carr", part_no="3028T31",
         url="https://www.mcmaster.com/3028t31/",
         spec="Zinc-plated steel weld-on D-ring, McMaster 3028T31: 3/8in (9.5mm) rod bent to a 3-5/16 × 2-11/16in D on a 2 × 15/16in weld clip, 2,000 lb weight capacity (McMaster product page, checked 2026-12-20 — the drawing gives no rating); fillet-welded to the top tier's lower front retaining bars (2 per bar × 2 columns = 4) — the strap front ends; the bottom tier carries none. Integrated weld base — no separate mount plate. The ring (2,000 lb) governs the tie-down assembly WLL, below the 3,333 lb strap. Also 4 on the sealed END WALL beside each stack's back corner (clip vertical, clip CL 23mm off the tote side; side gaps Z1976, corridor pair Z1280 under the X-port box) — the tote straps' wall ends, each shop-welded (W4) to its through-bolted inside plate (ibcf-endwall-plate) (ibc-stacking Sheet 2).",
         note="Confirm weld-base footprint fits the 50mm front-bar face at order; grind zinc plating back at the weld zone before welding.",
         datasheet="eng-specs/3028T31_Weld-on Tie-Down Ring.PDF", modeled_const="LT_STAY_RING_W"),
    Part("ibcf-endwall-plate", "End-wall D-ring inside plates — A36 flat bar 1 × 1-1/2in, 3 ft", "steel-structural",
         "ibc-frame", 1, "3 ft bar", 116.93, 116.93, "Metal Supermarkets", "Metals Depot", part_no="a36-flat-1x1.5x36", url="https://www.metalsupermarkets.com/",
         dims="ORDER: A36 HR flat bar 1 × 1-1/2in × 3 ft. CUT: 4 × 6-1/16in (154mm)", spec="Metal Supermarkets $116.93 for 3 ft (checked 2026-12-22; no spec sheet): the 4 pieces × 154mm need 625mm with 3 saw kerfs, so a 2 ft bar is 15mm short. The 4 end-wall D-ring inside plates: the 3028T31 clip welded at mid-length (W4), 2× Ø14 on the CL 114mm apart, 20mm from each end (plate schedule Plate 10). 1in for bending under the off-axis strap pull (ibc_frame_load: 96 MPa side-gap / 119 MPa corridor at strap WLL, SF 2.61 / 2.10 on A36 yield; 3/4in would give SF 1.18 on the corridor rings). Through-bolted (2× M12×100, bolt-m12x100) across the corrugated end wall to ibcf-endwall-backing (the WH joint).",
         note="2026-12-22: firm, Metal Supermarkets 3 ft $116.93. 2026-12-22: 7/8 × 1-1/2in → 1 × 1-1/2in (Metal Supermarkets has no 7/8in); the front rail moves to its own 3/4in bar (ibcf-front-rail). 2026-12-19: new — end-wall D-ring mount option B"),
    Part("ibcf-front-rail", "Narrowed front bottom rail — A36 flat bar 3/4 × 1-1/2in, 1 ft", "steel-structural",
         "ibc-frame", 1, "1 ft bar", 20, 40, "Metal Supermarkets", "Metals Depot", dims="ORDER: A36 HR flat bar 3/4 × 1-1/2in × 1 ft. CUT: 1 × 6-5/8in (168mm)",
         spec="The deep box's FRONT bottom Yd rail, one 168mm piece set on edge (3/4in wide in X × 1-1/2in tall), flush with the front uprights' +X face so it runs between the front foot bolts; welded W9 between the front uprights (ibc-stacking-report §3.9 cut list). Carries no strap load. Metal Supermarkets stocks 3/4 × 1-1/2in — quote it; est. $20–40.",
         note="2026-12-22: own row, 3/4 × 1-1/2in (was cut from the 7/8in end-wall plate bar)"),
    Part("ibcf-endwall-backing", "Steel backing plate — 5/16 × 2-1/2in A36 flat bar, cut 154mm (end wall, exterior)", "steel-structural",
         "ibc-frame", 1, "3 ft bar", 15, 25, "Metal Supermarkets", dims="ORDER: A36 HR flat bar 5/16 × 2-1/2in × 3 ft. CUT: 4 × 6-1/16in (154mm)",
         spec="Exterior backing plate behind each end-wall D-ring plate — 5/16 × 2-1/2in (7.94 × 63.5mm) A36 flat bar, 4 pieces × 154mm from a 3 ft length (2 ft is 6mm short with kerfs), 2× Ø14 holes on the ring CL (23mm off the corner-side edge at the two side-gap rings); sealant on the skin + round each head (wall-bolt-sealant). Est. $15–25 the 3 ft bar.",
         note="2026-12-22: imperial stock — 5/16 × 2-1/2in flat bar (was a 60mm-wide cut plate, est. $4–7 ea). 2026-12-19: new — end-wall D-ring mount option B"),
    Part("ibcf-strap", '2" (50mm) ratchet strap, 3,333 lb WLL', "fasteners-hardware",
         "ibc-frame", 4, "ea", 16.98, 16.98, "Home Depot", part_no="82827", url="https://www.homedepot.com/p/331257450", spec="Transport securing: top-tier front lash ring → over the top tote → end-wall D-ring (2 per stack × 2 stacks). Keeper 82827 heavy-duty 2\"×27ft, 3,333 lb (~1,512 kg) WLL / 10,000 lb break — width corrected 25mm→50mm (a 1\" strap can't hold the 1,100 kg the restraint needs). Aggregate WLL vs the 49 CFR 393.106(d) half-weight rule: SF 6.3 loaded (ibc_frame_load.py)."),
    Part("tote-corner-tube", "Steel square tube 1 × 1 × 0.120in, 6 ft — across the upper totes' cut cage corners", "steel-structural",
         "ibc-frame", 1, "6 ft stick", 38.59, 38.59, "Zoro", url="https://www.zoro.com/zoro-select-carbonsteelsquaretube-6ft-l-1in-w-htsq11120-72/i/G914563353/", modeled_const="IBC_CUT_TUBE",
         dims=f"ORDER: steel square tube 1 × 1 × 0.120in × 6 ft. CUT: 2 × {IBC_CUT_TUBE_L:.0f}mm",
         spec=f"The container's two corner castings at the sealed end hang over the wall-side rear corner of each upper tote's cage. That corner is cut off (two top rails and the corner post) and one {IBC_CUT_TUBE_L:.0f}mm piece is clamped across it, under the rail ends (IBC Stacking Sheet 4). Zoro HTSQ11120-72, $38.59 (checked 2026-12-26). Order after checkpoint 3: the castings and the cages are measured first."),
    Part("tote-corner-clamps", "Tube clamp, zinc-plated steel, for a 1in tube crossing a cage rail at 45° — cut cage corners", "fasteners-hardware",
         "ibc-frame", 4, "ea", 5, 10, "McMaster-Carr",
         spec="One at each end of the two corner tubes: it holds the 1in square tube tight under the cage's top rail where they cross at 45°. Pick the clamp once the cage's own rail is measured (round or flattened, about 1in): two U-bolts through a small plate do the same. SKU pending; est. $5–10 each."),
    Part("strap-edge-protectors", "Corner protector for 2in straps, plastic or rubber (4-pack) — upper totes' front top rails", "fasteners-hardware",
         "ibc-frame", 1, "4-pack", 8, 15, "Home Depot",
         spec="One under each of the 4 tote straps where it turns over the cage's front top rail: spreads the bend on the thin cage tube. Any protector for a 2in (50mm) strap. SKU pending; est. $8–15 the 4-pack."),
    Part("ibcf-antislip-mat", "SBR rubber sheet ¼in × 36in, sold by the foot (McMaster 8634K14) — friction pads under the totes", "seals-gaskets",
         "ibc-frame", 2, "ft", 32.05, 32.05, "McMaster-Carr", part_no="8634K14", url="https://www.mcmaster.com/8634K14/", datasheet="eng-specs/8634K14_Economical Abrasion-Resistant SBR Rubber.pdf",
         spec="Friction pads under every tote at the 4 interfaces (2 on the container floor + 2 on the lower-tote cage tops): 3 pads under each long pallet runner (both ends + middle), 6 per tote, 24 in all, each 3 × 12in (IBC_MAT_*). Only the pads touch, so each tote's whole weight bears on rubber and the friction credit equals a full mat: an unrated mat resists 50% of the weight on it (49 CFR 393.108(g)), cutting the front-bar forward-blocking demand (ibc_frame_load.py). ¼in (6.35mm) SBR, 36in wide: 24 pads of 3 × 12in nest in 2 ft (12 across the width × 2 rows). The ¼in pads lift the stack only 12.7mm (headroom 55mm; the ¾in stall-mat strips lifted it 38mm and put the top-tote cap pipes into the ceiling). $32.05/ft (checked 2026-12-19).",
         note="2026-12-19: ¾in stall mat MATT1006 → ¼in SBR 8634K14 pads (cost + ceiling clearance)"),
    Part("ibcf-floor-plate", "Floor-anchor sub-plate (strongback) — 5/16in A36 HR plate, 25 × 11in blank (cut 619 × 270mm), 8× M12 tapped", "steel-structural",
         "ibc-frame", 1, "ea", 25, 50, "Metal Supermarkets", dims="ORDER: A36 HR plate 5/16in, cut to 24-3/8in × 10-5/8in (619 × 270mm)",
         spec="Drill a Ø14 × 15mm relief in the container floor ply under each tapped M12 hole before laying the plate (the M12×30 tip runs ~7mm past the plate — floor-anchor map). ONE sub-plate (strongback) under all four feet (FA1/FA2), CORRIDOR-ONLY: it spans between the uprights' outer faces (Yd 1,046–1,316) so it never runs under a bottom-tote pallet. The plate lies flat on the container floor spanning the steel cross-members the 4 feet cross; it is self-tapped down into every member flange it crosses (FA1 — see ibcf-floor-tek), and the four welded feet bolt UP into tapped holes on the plate (FA2 — see ibcf-foot-bolt). This decouples the fixed foot bolt pattern (2 per foot, 100mm pitch) from the UNKNOWN cross-member pitch: container floor cross-members are NOT standardized (ISO 1496-1 only caps them ≤1,000mm apart; CIMC ~300mm but varies by maker), so bolting feet straight to the floor cannot guarantee a member under each bolt. PLATE SIZE + the number of members spanned + the TEK count are FINALIZED AGAINST THE ACTUAL ACQUIRED CONTAINER (619×270×8 is the cut-list size: spans the ~600mm foot X-run over 2 members at a ~305mm pitch). Raw plate MATERIAL only; cut + 8 tapped holes + on-site TEK clearance holes = fab (deferred to shop quote, material-now rule).",
         note="Final plate dimensions + tapped-boss positions + TEK count depend on the acquired container's cross-member stations (survey on receipt). Size/price are representative material estimates."),
    Part("ibcf-floor-tek", "Self-drilling screw, #14×3½″ 410 SS (McMaster 90822A536) (sub-plate → cross-members)", "fasteners-hardware",
         "ibc-frame", 12, "ea", 4 * 12.97 / 32, 4 * 12.97 / 32, "McMaster-Carr", part_no="90822A536", modeled_const='FASTENERS["90822A536"]', url="https://www.mcmaster.com/90822A536/",
         datasheet="eng-specs/90822A536_410 Stainless Steel Flanged Hex Head Drilling Screw.pdf",
         spec="Fix the IBC floor sub-plate (ibcf-floor-plate) DOWN into the steel cross-members it crosses (FA1), driven from above — no underside access needed. #14×3½″ self-driller: drills+threads the ~4mm Corten member flange through an on-site clearance hole in the 8mm plate + the 28mm floor ply. Stack = 8mm plate (clearance) + 28mm ply + 4mm member ≈ 40mm engaged. ~5.3 kN pull-out/screw in 4mm steel >> the near-zero FA uplift demand. QTY container-dependent (~12 incl. spares). McMaster 90822A536: 410 stainless #14 × 3-1/2in flanged hex head (3/8in hex), #3 drill point, drills up to 0.21in (5.3mm) of steel (datasheet). $12.97/10 × 4 packs, shared (32 used: ibc-frame 12 / walkway 20; checked 2026-12-21).",
         note="Count finalized on the acquired container (members located by survey). Self-drills the steel members through the floor ply.",),
    Part("ibcf-foot-bolt", "M12×30 hex bolt, Gr.8.8 zinc (foot → sub-plate tapped hole)", "fasteners-hardware",
         "ibc-frame", 8, "ea", 42.24 / 28, 42.24 / 28, "McMaster-Carr", part_no="91280A716", modeled_const='FASTENERS["91280A716"]', url="https://www.mcmaster.com/91280A716/",
         spec="Bolt each welded foot DOWN to the floor sub-plate (FA2) — 4 feet × 2 (one row in the corridor-side tab, 100mm pitch) = 8. Threads into a tapped hole on the plate (no underside nut — drive-from-above), blue thread-locker + a split-lock washer under each head. Grip = 12mm foot plate + boss engagement → M12×30. McMaster 91280A716 M12×1.75 × 30 hex cap, class 8.8 zinc, $21.12/pack of 25 firm (2026-11-07) — the SAME SKU as walkway-leg-bolt (one bolt, 28 total across both lines, 2 packs). Dry corridor-floor interior (zinc OK). ~$0.85 ea.",
         note="firmed 2026-11-07 — McMaster 91280A716 (M12×30 class 8.8 zinc); thread-locker in lieu of a nut (tapped hole).",
         datasheet="eng-specs/91280A716_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("bolt-m12x75", "M12×75 hex through-bolt, class 8.8 zinc, partial-thread (McMaster 91280A734)", "fasteners-hardware",
         "ibc-frame", 16, "ea", 8 * 17.93 / 80, 8 * 17.93 / 80, "McMaster-Carr", part_no="91280A734", modeled_const='FASTENERS["91280A734"]',
         url="https://www.mcmaster.com/91280A734/",
         spec=f"IBC wall-hanger through-bolts (2 each × 8 hangers = 16) — through the corrugated side wall to the exterior backing plate, {_WH_BACK} (hex heads outside, 2 shim washers under each head). Grip = 5/16in plate + ~30mm corrugation (crush sleeve) + 3/16in hanger plate ≈ 43mm. M12×75 (McMaster 91280A734), the ONE wall-bolt length (2026-12-20 consolidation; the M12×70 91280A732 and the fully-threaded M12×75 91280A010 retired): every M12 wall through-bolt clear of the folded cargo doors is M12×1.75 × 75, class 8.8 zinc, ISO 4014 partial thread (30mm thread, so the thread starts 45mm under the head), 19mm hex × 7.5mm. The two shim washers budgeted per bolt sit UNDER THE HEAD (the exterior side, where the heads are) so the interior stick-out of nut + tail is exactly the M12×70's — nothing moves inside the container. $17.93/10 → 8 packs for the 80 (shared ibc-frame 16 / film 20 / walkway 52), 2 spare.",
         datasheet="eng-specs/91280A734_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("ibc-wall-sleeve", "Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube", "fasteners-hardware",
         "ibc-frame", 4, "ft", 103.50 / 8, 103.50 / 8, "McMaster-Carr", part_no="7767T236",
         url="https://www.mcmaster.com/7767T236/",
         spec="Low-carbon steel DOM mechanical tube, 1in OD × 0.188in wall (Ø15.9mm bore clears M12). Cut into 16 WH sleeves (~28.4mm) + the 4 CJ crush sleeves (44.8mm, walkway-arm-sleeves) + 8 end-wall D-ring sleeves (~34mm = 36mm end-wall depth − 2mm sheet) — ~0.96m with kerf, so 4 ft is allocated here, one on every IBC wall-hanger (WH) wall through-bolt, each cut to the MEASURED corrugation hollow (~28.4mm = 30mm depth − 1.6mm sheet) so the 90 N·m preload clamps plate-sleeve-sheet instead of collapsing the corrugation. McMaster 7767T236, $103.50 per 8 ft (2026-11-22): 2 sticks (16 ft) cover all 121 sleeves (IBC 28, film 24, walkway 65, door-frame tabs 4; ~12.3 ft incl. kerf); 4 ft of that is allocated here.",
         datasheet="eng-specs/7767T236_Low-Carbon Steel Round Tube.pdf"),
    Part("nut-m12-plain", "M12 hex nut, plain", "fasteners-hardware",
         "ibc-frame", 28, "ea", 38.34 / 113, 38.34 / 113, "McMaster-Carr", part_no="90591A181", modeled_const='FASTENERS["90591A181"]', url="https://www.mcmaster.com/90591A181/", spec="Plain hex nut (inside the container) — 16 for the M12×75 wall-hanger through-bolts (WH) + 8 for the M12×90 end-wall D-ring bolts + 4 for the CJ M12×90 arm bolts (plain nut + split, the house wall-bolt lock — the class-10 nyloc retired 2026-12-20), each with a split lock washer. (The FA floor feet bolt into tapped holes on the sub-plate — no underside nut.) Shared 3× 50-pack ($12.78/50; 113 used: ibc-frame 28 / film 20 / walkway 65). Pitch M12×1.75 coarse — confirmed vs 90591A181 PDF 2026-07-29.",
         datasheet="eng-specs/90591A181_Zinc-Plated Steel Hex Nut.pdf"),
    Part("washer-m12-flat", "M12 flat washer, zinc", "fasteners-hardware",
         "ibc-frame", 104, "ea", 38.84 / 373, 38.84 / 373, "McMaster-Carr", part_no="91166A290", modeled_const='FASTENERS["91166A290"]', url="https://www.mcmaster.com/91166a290/", spec="Flat washers — 64 for the 16 WH bolts (1 functional each end + 2 shims under the head — two shims under the head (exterior) on the M12×75 wall bolts, so the interior stick-out is the M12×70's; add a third only if the measured corrugation is shallower) + 8 for the CJ M12×90 bolts (flat both ends) + 32 for the 8 end-wall D-ring bolts (2 functional + 2 shim each). Shared 4× 100-pack ($9.71/100; 373 used: ibc-frame 104 / film 80 / walkway 189).",
         datasheet="eng-specs/91166A290_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("washer-m12-split", "M12 split lock washer, zinc", "fasteners-hardware",
         "ibc-frame", 36, "ea", 23.94 / 156, 23.94 / 156, "McMaster-Carr", part_no="91202A246", modeled_const='FASTENERS["91202A246"]', url="https://www.mcmaster.com/91202A246/", spec="Split lock washer — 16 under the WH wall-hanger nuts + 8 under the end-wall D-ring nuts + 4 under the CJ arm-bolt nuts (plain nut + split = locked) + 8 under the FA2 foot→sub-plate bolt heads (with thread-locker, into the plate's tapped hole). Shared 2× 100-pack ($11.97/100; 156 used: ibc-frame 36 / film 28 / walkway 85 / swing 7).",
         datasheet="eng-specs/91202A246_Zinc-Plated Steel Split Lock Washer.PDF"),
    Part("wall-bolt-sealant", "Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (2 cartridges, shared)", "adhesives-finishes",
         "ibc-frame", 24, "bolt", 2 * 14.12 / 121, 2 * 14.12 / 121, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Weather-seals every exterior wall through-bolt penetration of the IBC frame, walkway, film plane and transport stays: the 113 M12 (16 WH + 8 end-wall D-ring + 53 WF1/WF2 + 12 WF3 + the film plane's 16 saddle + 8 far-left bracket bolts, bolt-m12x75) + the 8 M16 stay wall-anchor bolts (sp-stay-wall-bolt) = 121 — a bead round each hole on the exterior skin before the backing plate goes on, and round the head + washer after torquing. Sikaflex-1a one-part moisture-cure polyurethane (McMaster 6937T93), paintable, UV-stable, black, 10.1 fl oz (300 mL) cartridge; joint movement ±35%, -40 to 170°F. McMaster lists its primer (7442A31) for galvanized and stainless steel, not painted steel: the seal is the bead on the painted skin under the plate, so no primer is bought — solvent-wipe the zinc washer before the head bead — ~3 mL per M12 + ~5 mL per M16 ≈ 355 mL, + ~30 mL for the cooler-inlet stub seals (ventilation, uncosted) + ~40 mL for the power-panel flange weld toes (power-panel-flashing, no cost share) ≈ 425 mL, so 2 cartridges incl. gun waste; standard caulking gun. Cost shared by bolt count (ibc-frame 16 / walkway 65 / film 24 / swing 8). Sikaflex-1a 6937T93, $14.12/cartridge (checked 2026-12-21).",
         note="2026-12-19: + the film plane's 24 M12 wall bolts (89 → 113 shared, still 2 cartridges). 2026-12-18: + the 8 M16 stay wall bolts (81 → 89 shared). 2026-12-21: Sikaflex-1a 6937T93 firm $14.12 × 2 (was est. $10–15)"),
    Part("sikaflex-primer", "Sikaflex primer, 3.4 fl oz bottle (1 bottle, shared)", "adhesives-finishes",
         "ibc-frame", 24, "bolt", 52.53 / 121, 52.53 / 121, "McMaster-Carr", part_no="7442A31", url="https://www.mcmaster.com/7442A31/",
         spec="Primer for the Sikaflex-1a wall-bolt beads where they land on zinc: McMaster lists Sikaflex-1a as needing primer on galvanized steel, aluminum, stainless and plastic. Wipe a thin coat on each zinc-plated bolt head + washer (and any galvanized or aluminum face the bead touches) and let it flash off before the bead goes round the head; the bead on the painted Corten skin needs none. One 3.4 fl oz (100 mL) bottle covers all 121 exterior wall bolts (113 M12 + 8 M16 stay bolts) + the cooler-inlet stub; costed as a per-bolt share. McMaster 7442A31, $52.53 (checked 2026-12-21). Construction report §3 (sealing exterior wall penetrations).",
         note="2026-12-22: new — primer under the Sikaflex-1a beads on galvanized / zinc surfaces"),
    Part("ibcf-wall-backing", "Wall-hanger exterior backing plates — A36 flat bar 5/16 × 2-1/2in, 6 ft (8 × 205mm)", "steel-structural",
         "ibc-frame", 1, "6 ft bar", 30, 50, "Metal Supermarkets", dims="ORDER: A36 HR flat bar 5/16 × 2-1/2in × 6 ft. CUT: 8 × 8-1/16in (205mm)", note="2026-12-22: 60mm-wide cut plate → 5/16 × 2-1/2in flat bar cut to length (one Metal Supermarkets item, like ibcf-endwall-backing); est. $30–50 the 6 ft bar (8 × 205mm + 7 kerfs = 1.66 m)", spec="Exterior wall backing plates — 8 identical, one per 2-bolt hanger — 5/16 × 2-1/2in (7.94 × 63.5mm) A36 flat bar cut 205mm long, on the OUTSIDE of the container side wall (hex heads outside), 2× M12 holes; spreads the totes' transport thrust into the thin corrugated wall so the through-bolts can't pull through."),
    Part("ibcf-bar-cleat", "Front-bar L-cleat front plates — A36 HR plate 5/16 × 12 × 24in (BC-C/BC-W)", "steel-structural",
         "ibc-frame", 1, "ea", 25, 50, "Metal Supermarkets", dims="ORDER: A36 HR plate 5/16 × 12 × 24in. CUT: 8 × 5-9/16in × 2-5/16in + 8 × 2-9/16in × 2-5/16in (140.8 / 65 × 58.7mm)",
         note="2026-12-22: split — one orderable item per row: the cleat legs' 5/16 × 1in bar moved to ibcf-bar-cleat-leg",
         spec="16 cleats, 5/16in (7.94mm) A36 — 8 corridor-end (BC-C): a 90mm horizontal leg the bar sits on + a FRONT PLATE on the bar's front face that runs 140.8mm along Yd, lapping across the 2in front upright over a 1/4in packer (ibcf-bar-packer), plate + packer screwed to the upright's front face after the totes are in (BC-U: 6 × Ø5.95 clearance holes, ibcf-bc-post-screws); 8 wall-end (BC-W): the 66mm L welded to the wall-hanger inside plate (W5). Each front plate takes 2 × #12-14 self-drilling screws (ibcf-bc-screws) through Ø5.95 (15/64in) clearance holes into the bar's front wall — nothing behind the bar (the old M12 through-bolt + backing plate reached into the tote cage; changed 2026-12-19). STOCK TO BUY (2026-12-22): 32 pieces, all 5/16in A36 — the 16 L LEGS (the bar seat) from 5/16 × 1in flat bar, whose 1in width IS the front bar's depth (2026-12-22: was 3/4in with the ¾in bar): 8 × 90mm (BC-C) + 8 × 65mm (BC-W) = 1,240mm + kerfs → one 5 ft length; the 16 FRONT PLATES, 58.7mm tall (the 2in bar face + the 5/16in leg): 8 × 140.8mm (BC-C) + 8 × 65mm (BC-W), cut from one 5/16 × 12 × 24in plate (≈0.1 m² of parts in the 0.19 m² plate; the 58.7mm height is not a stock flat-bar width). Legs weld to the front plates to form the L's (ibc-frame drawings Sheet 4 Det B, Plates 3/4/7). This row = the plate (est. $25–50); the legs' bar is ibcf-bar-cleat-leg."),
    Part("ibcf-bar-cleat-leg", "Front-bar L-cleat legs — A36 HR flat bar 5/16 × 1in × 5 ft (BC-C/BC-W bar seats)", "steel-structural",
         "ibc-frame", 1, "5 ft bar", 15, 25, "Metal Supermarkets", dims="ORDER: A36 HR flat bar 5/16 × 1in × 5 ft. CUT: 8 × 3-9/16in (90mm) + 8 × 2-9/16in (65mm) + 1 × 7-1/2in (190mm)",
         spec="The 16 L-cleat LEGS (the front bar's seat) — the 1in width IS the front bar's depth: 8 × 90mm (BC-C) + 8 × 65mm (BC-W) = 1,240mm + kerfs → one 5 ft length; 190mm of the offcut packs the near end of the hinged panel's apron base (hingepanel Sheet 16). Welded to the front plates (ibcf-bar-cleat). Est. $15–25 (quote).",
         note="2026-12-22: split — one orderable item per row: split from ibcf-bar-cleat"),
    Part("ibcf-bar-packer", "Front-bar cleat packers — A36 flat bar 1/4 × 2in, 2 ft (8 × 58.7mm)", "steel-structural",
         "ibc-frame", 1, "2 ft bar", 10, 20, "Metal Supermarkets", "Metals Depot", dims="ORDER: A36 HR flat bar 1/4 × 2in × 2 ft. CUT: 8 × 2-5/16in (58.7mm) + 2 × 1-3/4in (44.7mm square)",
         spec="8 packers, 1/4in (6.35mm) × 2in (the upright width) × 58.7mm (the corridor-end front plate height): one between each corridor-end (BC-C) cleat front plate and its upright's front face, so the 2 × 1 front bar stands 1/4in proud and its back face stays off the tote; drilled with the plate, 6 × Ø5.95 (BC-U). The offcut gives the 2 end plates of the hinged panel's pivot-edge stile (44.7mm square). 8 × 58.7mm + 2 × 44.7mm + kerfs = 0.59 m → one 2 ft length. Est. $10–20.",
         note="2026-12-22: new — the 2 × 1 front bar stands 1/4in proud of the uprights"),
    Part("ibcf-bc-screws", "#12 × 3/4in 410 SS flanged hex-head drilling screw, #3 point (McMaster 90822A580, 50-pack) — front-bar cleats", "fasteners-hardware",
         "ibc-frame", 32, "ea", 2 * 12.26 / 52, 2 * 12.26 / 52, "McMaster-Carr", part_no="90822A580", modeled_const='FASTENERS["90822A580"]', url="https://www.mcmaster.com/90822A580/",
         datasheet="eng-specs/90822A580_410 Stainless Steel Flanged Hex Head Drilling Screw.pdf",
         spec="32 used: 2 per front-bar cleat (16 cleats), through the 5/16in front plate's Ø5.95 clearance hole into the 0.120in front wall of the 2 × 1in bar — the #3 point drills the 3.05mm wall; the tip stops inside the bar (nothing past the tote face). McMaster 90822A580: 410 stainless, 5/16in flanged hex, drills up to 0.187in (datasheet). Two 50-packs shared with the electrical bonding lug, Fan-A fixings and the ceiling cable trunk's rail screws (52 used: ibc-frame 32 / electrical 20). $12.26/50 (checked 2026-12-20).",
         note="2026-12-21: a second 50-pack for the 11 ceiling-trunk rail screws (electrical). 2026-12-21: stays 410 SS — the zinc equivalent 90064A580 is $27.17/100. 2026-12-19: new — replaces the BC M12×65 18-8 bolts, 18-8 washers + nylocs, backing plates and anti-seize"),
    Part("ibcf-bc-post-screws", "#12-14 × 1-1/4in flanged hex-head drilling screw, #3 point — front-bar cleats → uprights", "fasteners-hardware",
         "ibc-frame", 1, "50-pack", 15, 25, "McMaster-Carr",
         spec="48 used: 6 per corridor-end cleat (8 cleats, BC-U), two columns of three, driven after the totes are in: through Ø5.95 clearance holes in the 5/16in front plate and its 1/4in packer into the front upright's 0.120in wall. Spec to match: #12-14 thread, 1-1/4in under the head, hex washer head (5/16in hex, washer face about 0.43in), #3 drill point, 410 stainless like the 3/4in ones; a zinc one does as well here. Not a longer one: the tip ends 14mm inside the upright. 48 of 50 leaves 2 spare. SKU pending; est. $15–25 the 50-pack.",
         note="2026-12-26: new — the cleats go on after the totes, so they are screwed, not welded"),
    Part("ibcf-fabrication", "Welding / fabrication (frame assembly)", "fabrication-labor",
         "ibc-frame", 1, "lot", 688, 1018, "Local fab", spec="~14–20 hrs labor (deep 4-leg box — the ring/back-upright welds sit at the upper end of the range)"),
    Part("powder-coat-batch", "Powder coat, flat black — one batch (lot charge) — IBC frame share", "adhesives-finishes",
         "ibc-frame", 0.4, "lot", 100, 300, "Local powder coater",
         spec="ONE powder-coat batch, flat black (or texture black), for the dry mild steel that is shop-welded, drilled and then bolted in: the walkway (16 cantilever brackets, reinforcing/transition plates on the room side, the right cantilever frame + arms, wall cleats + combined corner plates, 5 floor-leg brackets), the film-plane wall-seat saddles + far-left flange brackets (A36), and the IBC frame (uprights, rings, front bars, cleats, hangers, feet) if it is shop-built as bolt-up subassemblies that fit the coater's oven (otherwise the IBC frame is primed + painted like the panel: panel-primer / panel-paint). Every hole drilled and every weld done BEFORE coating; mask the tapped threads, the M6 rivet-nut holes and the M12 bearing/faying faces. Touch up site-drilled holes, chips and the #12 self-driller heads with the 7776830 flat-black aerosol. Painted instead (Rust-Oleum Clean Metal Primer + 7776502 flat black): the hinged-panel leaf frame + drum cage (its W5 stitch gaps are Sikaflex-filled before priming, which a ~400°F cure would destroy), the door frame + boxes and the pivot (cut/match-drilled and fitted on site), the walkway's exterior reinforcing plates + floor sub-plates, the stay anchor plates, the light-trap rivet ring + mount plates, the shelf backing plates and the power-panel pan. Lot charge est. $100–300 (one batch, local powder coater; quote at fab). Shares: walkway 0.5, IBC frame 0.4, film saddles 0.1.",
         note="2026-12-21: new (owner pick, paint vs powder) — est., quote at fab"),
    # — tray (processing-tray-and-spray-bar §5) — itemized, sums to costing tray (1,300–2,015) —
    Part("tray-ss-sheet", "316 or 304 SS sheet, 16 ga (0.0598in), 60 × 120in, 2B mill finish (whichever quotes cheaper)", "stainless-sheet",
         "tray", 3, "ea", 350, 490, "Online Metals", spec=f"One 60 × 120in sheet per pan panel (3 panels: the 2 end panels {PROC_TRAY_PANEL_W_END}mm on the floor + their folded side rim, the middle {PROC_TRAY_PANEL_W_MID}mm; every flat blank {PROC_TRAY_BLANK_W} × {PROC_TRAY_BLANK_D}mm, squared off the 1,524mm sheet width). 72in-wide 16 ga is rarely stocked (owner quotes 2026-12-23: Online Metals 60 × 120in $438.25, its widest; Metal Supermarkets 48 × 60in $482.49; Industrial Metal Supply 48 × 120in $585.65; True Steel quoting 72in). Est. — firm at a 2B quote (2026-12-23: 72 → 60in sheets; 2026-12-20: 2 → 3 sheets). 2B mill finish (dropped from #4 brushed 2026-08-02 — the brush is a cosmetic upcharge, unneeded for a drain pan; ~15% est saving vs #4, keeps 16-ga rigidity). ALLOY (owner 2026-12-23): 316 or 304, whichever quotes cheaper — the wash has no chloride so 304 is enough, and 316's molybdenum adds crevice resistance at the bolted laps (the seam bolts are 316 already); 316 was quoted below 304. Firm at a 2B quote. See tray-research.md."),
    Part("tray-fabrication", "Fabrication (shear, brake, press well, punch)", "fabrication-labor",
         "tray", 1, "lot", 500, 900, "Local fab", spec=f"3 panels from the 60 × 120in sheets: shear the blanks square; press the {PROC_TRAY_SUMP_W} × {PROC_TRAY_SUMP_D}mm pickup well ({PROC_TRAY_WELL_DEPTH}mm) in the middle panel while it is flat; punch {PROC_TRAY_SEAM_BOLT_N} × Ø6.6 seam holes (2 laps of {PROC_TRAY_SEAM_LAP:g}mm); notch the over-panel rims at each seam lap; brake the {PROC_TRAY_GUTTER_OFFSET}mm gutter offset (the same on all three panels) in from the near edge ({PROC_TRAY_GUTTER_W_END:g}mm on the 2 end panels, {PROC_TRAY_GUTTER_W}mm on the middle one), then the 50mm rims with folded dog-ear corners (no weld). Plus 2 gutter wheel bridges ({PROC_TRAY_BRIDGE_W} × {PROC_TRAY_BRIDGE_L:g}mm top + one leg, {PROC_TRAY_GUTTER_OFFSET + PROC_TRAY_SHEET_T:g}mm overall) formed from the sheet offcut. Spray-bar Sheets 8 + 11. Est. (2026-12-20: was 2 panels + a welded/pressed 20mm sump, 450–850)."),
    Part("tray-hdpe-shim", "HDPE sheet 3/4in × 24 × 48in, white — slope-shim top layer (US Plastic 46039)", "plastics-sheet",
         "tray", 1, "ea", 177.58, 177.58, "US Plastic Corp", part_no="46039",
         url="https://www.usplastic.com/catalog/item.aspx?itemid=46039", datasheet="listing: US Plastic 46039 — white HDPE 3/4in × 24 × 48in, 33.1 lb (catalog spec, no drawing)",
         note="2026-12-22: split — one orderable item per row: the 1/2in bottom layer (42591) is bought on tray-gutter-shim (same sheet SKU, qty 2)",
         spec=f"5 tapered slope shims (2\"×86.6\" = 50×2,200mm, 20→30mm taper; the one under the middle panel {PROC_TRAY_LAP_DROP}mm thinner all along). US Plastic max sheet = 1\", so LAMINATE two 24×48 sheets to 1-1/4\" then taper-cut (Option B: 1 mid-length butt splice/strip — fine for a floor-bonded compression shim). The finished shims bond to the container floor with the same DP8010 (ll-dp8010, tray line). This row = the 3/4\" top layer (US Plastic 46039 $177.58); the 1/2\" bottom layer (42591 $118.38) is on tray-gutter-shim; the 3/4\"+1/2\" split keeps the taper cut inside the 3/4\" top layer so the glue line stays buried (the 1\"+1/4\" combo, same price, would cut through the seam). LAMINATION = 3M DP8010 structural acrylic (ll-dp8010, tray line — an HDPE-rated low-surface-energy adhesive; construction adhesive does not bond HDPE to HDPE): rip both sheets into the 10 matching ~50mm strips first, then bond each 3/4\" + 1/2\" strip pair one at a time so each bond line is laid and clamped inside the adhesive's open time, cure, then taper-cut. Taper-cut bundles with the tray fab. Catalog checked 2026-12-09: 46039 = white HDPE 3/4in × 24 × 48in (33.1 lb), 42591 = white HDPE 1/2in × 24 × 48in (20 lb); US Plastic publishes no drawing — the catalog spec is the record."),
    Part("tray-gutter-shim", "HDPE sheet 1/2in × 24 × 48in, white (US Plastic 42591) — gutter shims + the slope-shim bottom layer", "plastics-sheet",
         "tray", 2, "ea", 118.38, 118.38, "US Plastic Corp", part_no="42591", url="https://www.usplastic.com/catalog/item.aspx?itemid=31840",
         datasheet="listing: US Plastic 42591 — white HDPE 1/2in × 24 × 48in, 20 lb (catalog spec, no drawing)",
         spec=f"The tapered gutter shims under the near-rim gutter, {PROC_TRAY_GUTTER_W}mm wide, planed so the gutter falls 1:{round(1 / PROC_TRAY_GUTTER_SLOPE)}: under each end panel {PROC_TRAY_SEAMS_X[0][0] - PROC_TRAY_X_L:g}mm, from {PROC_TRAY_GUTTER_Z_END - PROC_TRAY_SHEET_T:.1f}mm at the tray end, in two lengths — the outer {PROC_TRAY_SHIM_THICK_L}mm on a 1/8in (3.2mm) black HDPE strip bonded under it (2 strips {PROC_TRAY_GUTTER_W} × {PROC_TRAY_SHIM_THICK_L}mm from the ~259 × 2,438mm remainder of a face-skin sheet, panel-pp-skins), the last {PROC_TRAY_LAP_CLIMB}mm before the seam planed down {PROC_TRAY_LAP_DIP:g}mm; under the middle panel one each side of the well, {PROC_TRAY_LAP_DROP}mm lower at the seam (±0.3mm) and {PROC_TRAY_GUTTER_Z_CENTER - PROC_TRAY_SHEET_T:.1f}mm at the well. All cut from five {PROC_TRAY_GUTTER_W}mm strips of sheet 1. Sheet 2 of 2 is the 1/2in bottom layer of the laminated slope shims (tray-hdpe-shim). Sheet 1's offcut also gives the chem-shelf back lip (½in × 15 × 600mm). Bonded to the floor with DP8010 (ll-dp8010). $118.38 each.",
         note="2026-12-22: qty 1 → 2 — takes the slope shims' 1/2in layer (was bundled in tray-hdpe-shim). 2026-12-20: new — the gutter fall moved from a formed recess to a brake offset on a tapered shim"),
    Part("ll-dp8010", "3M Scotch-Weld DP8010 structural acrylic adhesive (1.52 fl oz / 45 mL cartridge)", "adhesives-finishes",
         "tray", 10, "ea", 64.26, 64.26, "Haus of Tools", "McMaster-Carr", part_no="3M 7100036717", url="https://hausoftools.com/products/3m-scotch-weld-structural-plastic-adhesive-dp8010-blue-45-mlduo-pak",
         spec="The tray's one adhesive (tray-hdpe-shim, tray-gutter-shim). GUTTER SHIMS: ~0.42 m² to the floor at ~0.25mm ≈ 105 mL + the two 1/8in strips under the end shims, 0.18 m² at ~0.2mm ≈ 37 mL → 3 more cartridges (9: ~392 of 405 mL), and a tenth in reserve for what stays in the nozzles and squeezes out. LAMINATION: the HDPE slope-shim strip pairs, 10 pairs × ~50 × 1,100mm ≈ 0.55 m² at a ~0.2mm bond line ≈ 110 mL + a mixing nozzle per pair → 3 cartridges. FLOOR BOND: the 5 finished shims' bottom faces (5 × 50 × 2,200mm ≈ 0.55 m²) to the container floor at a ~0.25mm line (uneven floor) ≈ 140 mL + a nozzle per strip → 3 more cartridges. Abrade + clean every HDPE face and the floor; clamp/weight flat to cure. Same SKU as the light-trap / panel HDPE laps. Dispensed with dp8010-applicator + dp8010-nozzles. Haus of Tools $64.26 each, free shipping (checked 2026-12-22; McMaster 7467A36 $76.29, Gluegun.com $66 each by the case of 12).",
         note="2026-12-27: 9 → 10, a reserve. 2026-12-22: McMaster 7467A36 $76.29 → Haus of Tools $64.26 (3M 7100036717, same 45 mL Duo-Pak). 2026-12-18: 3 → 6 — the shim-to-floor bond moves from PL Premium to DP8010 (one adhesive)"),
    Part("dp8010-applicator", "Manual dispensing gun for 3M Scotch-Weld 45/50 mL Duo-Pak cartridges, 10:1 plunger (DP8010)", "tools-safety",
         "tray", 1, "ea", 158.16, 158.16, "McMaster-Carr", "3M", part_no="7467A41", url="https://www.mcmaster.com/7467A41/",
         spec="Dispenses every 3M DP8010 cartridge in the build (7467A36, 45 mL Duo-Pak, 10:1 mix ratio — the light-trap laps, the panel U-channel bond and the tray shims; one gun, shared, carried here on the biggest user). 3M EPX-type manual applicator for 50 mL / 45 mL Duo-Pak cartridges fitted with the 10:1 plunger (a 1:1 / 2:1 plunger will not drive the 10:1 pack evenly). McMaster 7467A41, $158.16 (checked 2026-12-21; no spec sheet on file).",
         note="2026-12-21: 7467A41 firm $158.16 (was est. $25–40)"),
    Part("dp8010-nozzles", "Static mixing nozzles for 3M 45/50 mL 10:1 Duo-Pak cartridges (McMaster 7467A13, sold each)", "tools-safety",
         "tray", 27, "ea", 2.38, 2.38, "McMaster-Carr", "3M", part_no="7467A13", url="https://www.mcmaster.com/7467A13/",
         spec="DP8010's work life is ~3 minutes, so every bond batch needs a fresh nozzle: ~10 shim pairs + 5 floor strips + 6 gutter shims + the 2 strips under the end ones + ~6 panel channel runs + ~12 light-trap batches (holder flanges + shell laps) ≈ 41 batches against the 15 nozzles that come with the 15 cartridges (lightlock 3, panel 2, tray 10) → 26 more needed, 27 bought, McMaster 7467A13, $2.38 each (checked 2026-12-21; no spec sheet on file — confirm it fits the 7467A36 cartridge outlet). Shared, carried on the tray. SKU pending — McMaster default; est. $20–40.",
         note="2026-12-27: 22 → 27, the gutter shims' bonds counted. 2026-12-21: 7467A13 firm, 22 × $2.38 (was est. one ~24-pack $20–40)"),
    Part("tray-pickup-strainer", 'Lifegard R441008 ½" FIT low-profile strainer — tray-sump pickup', "plumbing-fittings",
         "tray", 1, "ea", 4.99, 4.99, "SaltwaterAquarium.com", "Lifegard Aquatics", part_no="R441008", url="https://www.saltwateraquarium.com/low-profile-suction-strainer-1-2-slip-lifegard/", modeled_const="LG_R441008", datasheet="listing: Lifegard product page 2026-12-22 (no drawing published)",
         spec=f"Tray-sump pickup on P-04's ½in Sch40 suction: the grille lies face-down {PICKUP_STRAINER_GAP:g}mm off the pressed well floor, so P-04 draws the well down to ~{PICKUP_STRAINER_GAP:g}mm instead of sucking air past a tall screen. Its spigot pushes into a ½in slip coupling (coupling-half) glued on the suction pipe end; to clean it, open the snap clip beside the pipe's top elbow (snap-clip-half), lift the pipe about 20mm and pull it out. P-04 self-primes and has integral checks, so no foot valve. Size not published — modeled at the photo estimate (Ø{LG_R441008['DISC_D']:g} grille); measure at receipt. $4.99 (SaltwaterAquarium.com, 2026-12-23).",
         note="2026-12-23: SaltwaterAquarium.com '1/2in Slip' listing $4.99, in stock (their item LFG31459; Lifegard R441008 = the 1/2in slip version, UPC 788379314590 per Big Al's). 2026-12-22: replaces the Boshart 17FVSS-050 foot valve (US Plastic 20155, $23.77) — its 50.8mm screen stood mostly in air once the tray drained to the 6.4mm well"),
    Part("tray-silicone-gasket", "Aquarium silicone sealant, 10 oz — tray seam beds + bead", "seals-gaskets",
         "tray", 2, "ea", 17, 25, "CountryMax (Aqueon)", datasheet="no sheet published", spec="Silicone sealant bed in the 2 seam laps (between the overlapped panels) + a top bead — the seam seal. ~180 mL per 2,200mm × 41mm bed → 2 × 10 oz (2026-12-20: 1 → 2 for the second seam)", part_no="015952", url="https://www.countrymax.com/aqueon-silicone-clear-aquarium-sealant-10oz-bottle/"),
    Part("bolt-m6-tray", "M6×1.0 × 16 hex bolt, 316 SS — tray seam lap joints", "fasteners-hardware",
         "tray", PROC_TRAY_SEAM_BOLT_N, "ea", 15.86 / PROC_TRAY_SEAM_BOLT_N, 15.86 / PROC_TRAY_SEAM_BOLT_N, "McMaster-Carr", part_no="93635A210", modeled_const='FASTENERS["93635A210"]', url="https://www.mcmaster.com/93635A210/", spec="Tray seam LAP-joint bolts, 12 per seam × 2 seams, head up (316 SS, wet zone) + a 316 M6 nyloc over a 316 washer underneath (nut-m6-nyloc-316 + washer-m6-flat-316, 2026-12-22: the joint all 316). Through both overlapped 1.5mm panels + silicone bed. Grip ≈ 4mm → M6×16. Pitch M6×1.0 coarse. $15.86/pack of 25. Whole pack costed: 1× 25-pack = $15.86 (2026-12-11 pack audit).",
         datasheet="eng-specs/93635A210_316 Stainless Steel Hex Head Screw.PDF"),
    Part("nut-m6-nyloc-316", "M6×1.0 nylon-insert locknut, 316 SS — tray seam laps", "fasteners-hardware",
         "tray", 1, "pack-50", 13.02, 13.02, "McMaster-Carr", part_no="94205A250", modeled_const='FASTENERS["94205A250"]', url="https://www.mcmaster.com/94205A250/",
         datasheet="eng-specs/94205A250_Corrosion-Resistant 316 Stainless Steel Nylon-Insert Locknut.pdf", dims="M6×1.0, 10mm hex × 6mm",
         spec="On every tray seam bolt (bolt-m6-tray, {PROC_TRAY_SEAM_BOLT_N} used), under the pan over a 316 M6 flat washer (washer-m6-flat-316) — the wet cyanotype zone, so the whole seam joint is 316 (bolt, nut and washer). Same 10mm hex × ~6mm height as the 18-8 93625A250 it replaces, so the bolt tail and the under-pan gap are unchanged. McMaster 94205A250, $13.02/50 (checked 2026-12-22; 24 of 50 used).",
         note="2026-12-22: 18-8 93625A250 → 316 (the seam joint all one grade, matching the 316 bolt)"),
    Part("washer-m6-flat-316", "M6 oversized washer, 316 SS, Ø6.4 × Ø18 — tray seam laps", "fasteners-hardware",
         "tray", 1, "pack-25", 6.67, 6.67, "McMaster-Carr", part_no="95211A160", modeled_const='FASTENERS["95211A160"]', url="https://www.mcmaster.com/95211A160/",
         datasheet="eng-specs/95211A160_Super-Corrosion-Resistant 316 Stainless Steel Oversized Washer.pdf", dims="M6: Ø6.4 × Ø18 × 1.4–1.8mm",
         spec="One under each tray seam nyloc (24 used), spreading it on the 1.5mm sheet — 316 to match the seam bolt and nut in the wet zone. Oversized Ø18 OD (vs Ø12 general-purpose) spreads the nyloc further on the 1.5mm sheet; the bolt row is 20mm in from the lap edge, so it stays on the sheet. McMaster 95211A160, $6.67/25 (checked 2026-12-22; 24 of 25 used).",
         note="2026-12-22: 18-8 93475A250 (shared pack) → 316, own pack"),
    # tray-liner RETIRED 2026-07-27 — the per-session containment liner is cut from the same
    # 6-mil black poly roll as ldpe-sheeting (Film-Gard 8 ft × 100 ft, ~10 liners/roll); a
    # separate $8 line double-counted the material. See ldpe-sheeting.
    # — spray (processing-tray-and-spray-bar §5) — itemized, sums to costing spray (287–375;
    # the $1/$3 report-subtotal rounding is absorbed into the AL-plate estimate so the block total
    # matches the canonical figure) —
    Part("spray-al-shs", '304 SS square tube 1½×1½×0.062in, single 17ft4in *', "steel-structural",
         "spray", 1, "ea", 183.00, 183.00, "Metals Depot",
         url="https://www.metalsdepot.com/stainless-steel-products/304-stainless-steel-square-tube",
         spec="1½×1½×0.062in (38×38×1.6mm) 304-SS SQUARE tube. SINGLE 17ft4in (5,283mm) length covers the 4,323mm tube (cut to run flush with the carriages' outboard edges, SPRAY_BEAM_TUBE_L) with margin — NO butt weld. The 1½in square depth (up from the old 40×25) holds the full-width span to ~11mm wet sag (L/395), flattened by 12mm ±2mm pre-camber (Sheet 9); wall barely affects sag (self-weight-dominated). Both ends left OPEN — no end caps. Metals Depot $183 confirmed 2026-08-03. (Metric 40×25/40×40 nominals are NOT stock — see the beam re-source TODO.)",
         note="* pre-camber ~12mm up at mid-span so it deflects flat under the wet load (SS beam ~1.9 kg/m; raw wet sag ~L/395)",
         dims="38×38×1.6", modeled_const="SPRAY_BAR_BEAM_W/SPRAY_BAR_BEAM_H"),
    Part("spray-al-plate", '6061-T6 AL sheet 0.190in (4.83mm) — carriage wings', "aluminum",
         "spray", 1, "ea", 104.33, 104.33, "Online Metals", "Metal Supermarkets", part_no="1247", url="https://www.onlinemetals.com/en/buy/aluminum/0-19-aluminum-sheet-6061-t6/pid/1247", datasheet="none published: Online Metals #1247 listing (6061-T6 sheet, 0.190in)", dims="ORDER: 6061-T6 Al sheet 0.190 × 12 × 24in. CUT: 4 wings 2-1/2in × 4-3/16in (63.5 × 106mm)", modeled_const="SPRAY_CARRIAGE_PLATE_T/_WING_W/_WING_L", spec="The 4 carriage wings (2 per carriage, 63.5 × 106mm each — the cheek footprint, inner edge on the beam face — with a 24 × 36mm wheel slot, Sheet 10) cut from one 12 × 24in × 0.190in sheet (they use about a quarter of it). Online Metals #1247 $104.33 (checked 2026-12-22, LA will-call pickup; Metal Supermarkets 3/16 × 12 × 20in $124.88).", note="2026-12-22: 3/16in (4.76mm) Metal Supermarkets → 0.190in (4.83mm) Online Metals #1247, owner OK; SPRAY_CARRIAGE_PLATE_T 4.83 from 2026-12-23"),
    Part("spray-ldpe-pipe", '3/4" LDPE irrigation poly pipe, 100 ft', "plumbing-fittings",
         "spray", 1, "100ft roll", 31.24, 31.24, "DripDepot", part_no="3552", url="https://www.dripdepot.com/polyethylene-tubing-size-three-quarter-inch-0-820-inch-inside-diameter-by-0-940-inch-od-length-100-feet", spec="Side-mounted spray manifold, tied to the beam's inboard face (spray-manifold-ties). DripDepot 3552 ¾\" poly tubing (0.820\" ID × 0.940\" OD ≈ 20.8×23.9mm); 100 ft roll, one 4,246mm (≈14 ft) cut used — 4,176mm fold apex to fold apex, ending 56mm in from each beam end clear of the carriages, + a 35mm fold-back tail each end (SPRAY_MANIFOLD_CUT_L, processing-tray §3.3, Sheet 9); balance spare. $31.24 firm 2026-07-28."),
    Part("spray-nozzles", "Half-circle spray jets, 10-32 thread (Mini-Jet, black, 180°)", "plumbing-fittings",
         "spray", 5, "10-pack", 2.25, 2.25, "DripWorks", part_no="MSBL180-10", url="https://www.dripworks.com/mini-jet-black-10-pack", spec=f"DripWorks MSBL180-10, 10-pack ×5 = 50 ({SPRAY_BAR_N_NOZZLES} used, 10 spare): one piece, 10-32 threaded tail, a flat half-circle (180°) spray, 4.8 GPH at 15 PSI, 5–30 PSI. Screwed by hand into the side of the poly manifold at 3 o'clock, slot straight down, {SPRAY_BAR_N_NOZZLES} at {SPRAY_BAR_NOZZLE_PITCH}mm pitch, symmetric about the beam CL, the end jets {SPRAY_NOZZLE_END_INSET}mm in from each manifold fold-back end (processing-tray §3.3, Sheets 7, 9). No drawing published: sizes taken from the seller's photo; plastic not stated. Bench-test one pack before the pipe is made (build-checkpoints §4). $2.25 a pack on the page 2026-12-27.",
         note="2026-12-27: DIG 110B → MSBL180-10. The 110B throws a flat quarter circle that leaves 35mm dry between jets, and 40 of them would get about 2.5 PSI where its maker asks for 15"),
    Part("spray-hole-punch", "Hole punch for 1/4in barbed drip fittings (jet holes in the 3/4in poly manifold)", "tools-safety",
         "spray", 1, "ea", 14.97, 14.97, "Home Depot", part_no="16-035R", url="https://www.homedepot.com/p/Deluxe-Hole-Punch-16-035R/100201515",
         spec=f"Tried first for the 40 jet holes (Sheets 7, 9): a hand hole punch for 1/4in barbed drip fittings, rated for 1/2–3/4in polyethylene tubing (the 0.940in-OD DripDepot 3552 manifold, 1.55mm wall). Whether its hole holds the jets' 10-32 thread is not known: the bench test decides, else drill Ø{SPRAY_JET_HOLE_D} (No. 21). DIG Deluxe Hole Punch 16-035R. Home Depot $14.97 firm (2026-12-15, owner-quoted).",
         ),
    # spray-manifold + spray-feed-tube + spray-barbed-feed RETIRED 2026-07-28 (— Option 1,
    # single center feed). The ¾" side manifold (ID ~20mm) is hugely over-bored for the flow of
    # 40 small jets — pressure is uniform end-to-end (~0.1 PSI drop over 3.86m) from a single center
    # feed, so the distribution manifold, the 7 ¼" feed tubes, and their barbed-tee taps aren't needed.
    # The ½" flex hose now feeds the manifold center through one inlet tee (spray-brass-barb).
    Part("spray-retainer-clips", 'Figure-8 end clamps, 3/4in poly', "fasteners-hardware",
         "spray", 1, "10-pack", 4.20, 4.20, "DripDepot", part_no="1533", url="https://www.dripdepot.com/figure-8-tubing-end-clamp-size-three-quarter-inch",
         spec=f'Figure-8 fold-back end closures that hold the 3/4" poly manifold ends shut — DripDepot #1533, 10-pack (2 used), $4.20 firm (2026-07-30). Each manifold end stops {SPRAY_MANIFOLD_END_IN_TUBE}mm in from the beam end, {SPRAY_MANIFOLD_END_CLR}mm clear of the carriage wing; the pipe folds back level, away from the beam, and the clamp sits {SPRAY_MANIFOLD_FOLD_L}mm in from the fold apex (Sheet 4). DripDepot publishes no dimensions for the 1533 — the fold + clamp are drawn to estimate; check they fit inside the {SPRAY_NOZZLE_END_INSET}mm to the end jet at fit-up.'),
    # spray-manifold-clips (Ancor 403892 cushion clamps + #10 self-drillers into the beam) RETIRED 2026-12-15 — the
    # manifold is held to the beam by nylon cable ties (spray-manifold-ties), no beam drilling.
    Part("spray-manifold-ties", "UV-black nylon cable ties, 11in (280mm), 50 lb — spray manifold to beam", "fasteners-hardware",
         "spray", 1, "100-pack", 6, 10, "Home Depot", "Harbor Freight",
         spec=f"{SPRAY_MANIFOLD_TIES} used (SPRAY_MANIFOLD_TIES, processing-tray §3.3, Sheet 9): each tie wraps the 1-1/2in beam and the 3/4in LDPE manifold on its inboard face — a {SPRAY_MANIFOLD_TIE_LOOP}mm loop (SPRAY_MANIFOLD_TIE_LOOP), so an 11in (280mm) tie; the 8in arm-hose ties (spray-zip-ties) are too short. One pair {SPRAY_MANIFOLD_TIE_X0}mm either side of the beam CL (the pipe bows 3mm off the beam round the feed tee between them), the next pair {SPRAY_MANIFOLD_TIE_X0}mm further out, then every {SPRAY_MANIFOLD_TIE_PITCH}mm to the end jets, each mid-gap between two jets, and one at each end between the pipe's clamp and the end jet (a {SPRAY_MANIFOLD_TIE_LOOP_END}mm loop, the pipe stands off the beam there); head on the beam's outboard (-Yd) face. UV-stabilized black nylon 6/6 — the wash has no solvent that attacks nylon. SKU pending: any 11in UV-black 50 lb 100-pack; est. $6–10.",
         note="SKU pending — 11in UV-black nylon tie 100-pack, est. $6–10 (2026-12-15).", modeled_const="SPRAY_MANIFOLD_TIE_*"),
    Part("spray-skate-wheel", "Acetal roller wheels ×4 (Delrin rod stock, Ø32×20, Ø10.5 bore)", "bearings-motion",
         "spray", 1, "1 ft rod", 10.97, 10.97, "McMaster-Carr", part_no="8576K232",
         url="https://www.mcmaster.com/8576K232/",
         spec='Solid acetal (Delrin), flat tread. Cut from 1-1/4" (31.75mm) Delrin rod into 4 × 20mm slugs; drill Ø10.5 running-clearance bore — the acetal plain bore IS the bearing (self-lubricating on the Ø10 304 SS axle; no ball bearing — the ferricyanide/citric wash rules steel bearings out). One 1 ft (305mm) rod yields all 4 (parting/facing waste). Light-duty ~2.6 kg/wheel wet; 2 per carriage, low-profile for grate clearance. OD Ø31.75 = Ø32 nominal (−0.25mm).',
         dims="Ø31.75 rod → 4× Ø32×20, Ø10.5 bore",
         note="One 1 ft (305mm) 1-1/4in Delrin rod (McMaster 8576K232) makes all 4 wheels; price verified 2026-07-12.",
         datasheet="eng-specs/8576K232_Black Delrin® Acetal Resin Rod.PDF"),
    Part("spray-brass-barb", "3/4 × 3/4 × 1/2in reducing barbed tee (flex hose → manifold center feed)", "plumbing-fittings",
         "spray", 1, "ea", 1.52, 1.52, "DripDepot", part_no="14683", url="https://www.dripdepot.com/pvc-barbed-reducing-tee-left-three-quarter-inch-right-three-quarter-inch-center-half-inch",
         spec="The SINGLE center-feed inlet, spliced into the manifold at the beam CL: 3/4in run barbs into the 0.820in-ID poly manifold, ½in branch barb pointing straight up: the ½in-ID braided supply hose pushes straight down onto it (Sheet 7). DripDepot 14683, $1.52 firm (owner-sourced 2026-11-23). No drawing on file — modeled body size is an estimate (SPRAY_FEED_TEE_*)."),
    Part("spray-pool-pole", "Telescoping aluminum pool pole, 4–8 ft", "aluminum",
         "spray", 1, "ea", 15, 15, "Amazon", part_no="B0FHPSPD4T", url="https://www.amazon.com/dp/B0FHPSPD4T",
         spec=f"Standard pool skimmer handle — POOLPURE telescopic aluminum, 4–8 ft (B0FHPSPD4T, exact). ~$15–20 est — confirm. The arm tube slides {SPRAY_POLE_LAP}mm into its lower end, held by a spring clip through both (spray-pole-clip); the operator uses the pole's own grip. The listing gives no sizes: Ø{SPRAY_POLE_OD:g} outside is common for these poles, the Ø{SPRAY_POLE_BORE:g} bore is assumed. Measure both, and the clip holes, before the arm tube is drilled (Build Checkpoints §4).", modeled_const="SPRAY_POLE_OD/_BORE/_L", datasheet="listing: Amazon B0FHPSPD4T — 4–8 ft; outside, bore and clip holes not given, all assumed: measure the pole (Build Checkpoints §4)"),
    Part("spray-braided-hose", '1/2" ID × 3/4" OD reinforced braided PVC hose, 20 ft coil', "plumbing-fittings",
         "spray", 1, "20ft coil", 20, 28, "Home Depot", "McMaster-Carr",
         spec=f'BV-06 → beam feed: one continuous {SPRAY_BAR_HOSE_M} m run (SPRAY_BAR_HOSE_L: {SPRAY_HOSE_COIL_L / 1000:.1f} m coiled, {SPRAY_HOSE_ARM_L / 1000:.1f} m down the pole and arm), its end pushed onto the top barb of the center tee — a 10 ft (3.05 m) roll is too short and a splice mid-run is not wanted, so one 20 ft (6.1 m) coil. Clear braided vinyl, 1/2in ID × 3/4in OD (same size as the UDP T12006003 10 ft roll, $12.99, 2026-07-30). SKU pending — 20 ft coil of the same hose; est. $20–28.',
         note=f"SKU pending — estimate (a 10 ft roll is about {SPRAY_BAR_HOSE_L / 1000 - 3.05:.0f} m short)"),
    Part("spray-axle-pin", "10mm × 60mm 304 SS axle pin (4-pack)", "fasteners-hardware",
         "spray", 1, "pack", 5, 5, "Amazon", part_no="B0816MQ5T6",
         url="https://www.amazon.com/uxcell-Single-Hole-Clevis-Pins/dp/B0816MQ5T6", spec="Wheel axle pins — uxcell 10×60mm 304 SS clevis pins, 4-pack (B0816MQ5T6, exact: 14mm head, 3.2mm cotter hole). Centered on the wheel, the tip runs 5.15mm past the outer saddle face, so the cotter-hole CL must be ≤3.55mm from the tip (Sheet 13) — the listing gives no hole position: check on receipt, cross-drill Ø3.2 at 3.2mm from the tip if it sits further in."),
    Part("spray-cotter-pin", "Cotter pins, zinc-plated steel, 1/8 × 3/4in — McMaster 98338A175 (pack of 100)", "fasteners-hardware",
         "spray", 1, "100-pack", 4.98, 4.98, "McMaster-Carr", part_no="98338A175", url="https://www.mcmaster.com/98338A175/",
         datasheet="eng-specs/98338A175_Zinc-Plated Carbon Steel Cotter Pins.pdf",
         spec="One per wheel axle (4 used + spares): through the Ø3.2 cross hole at the tip of each 10×60mm clevis pin (spray-axle-pin), outside the outer saddle face (Sheet 13), legs bent back. 98338A175 drawing: 0.120in (3.05mm) shank, 0.750in (19.05mm) long, 0.250in eye. Zinc-plated carbon steel by choice (2026-12-15): cheap and easy to replace if it rusts in the wet zone — inspect at each wash-down. McMaster $4.98/100 firm (2026-12-15, owner-quoted).",
         modeled_const="SPRAY_CARRIAGE_COTTER_D/_COTTER_L"),
    Part("spray-saddle-clamp", "Axle saddle clamps ×8 (304 SS 1/8 × 1/2in flat-bar stock, McMaster 8992K113, 2 ft)", "fasteners-hardware",
         "spray", 1, "2 ft bar", 8.27, 8.27, "McMaster-Carr", part_no="8992K113", url="https://www.mcmaster.com/8992K113/", datasheet="eng-specs/8992K173_Multipurpose 304 Stainless Steel Bar.pdf",
         spec='Axle retention (Sheets 2, 5, 6) — formed from 1/8" (3.18mm) × 1/2" (12.7mm) 304 SS flat bar: a hump cradling under the Ø10 axle (1mm clearance) with a flat foot each side, bolted UP through its feet and the carriage wing by 2× M6 (bolt-m6x20, Ø6.6 holes 32mm apart) — head under the foot, nyloc on the wing top. The axle bears on the wing underside; the saddle retains it. One each side of each wheel, 18.5mm off the wheel CL, so the 1/2in width clears the wheel face by 2mm (a 3/4in bar would foul it). 56.6mm blank per saddle (flat pattern, Sheet 13); all 8 cut from one 2 ft (610mm) length. McMaster 8992K113, 304 multipurpose bar 0.125 × 0.500in × 2 ft (8992K173 family drawing). $8.27 (checked 2026-12-19).', dims="3.18×12.7 flat bar, 56.6mm blank/pc", modeled_const="SPRAY_CARRIAGE_STRAP_T/_STRAP_W", note="2026-12-19: SKU 8992K113 $8.27 (was est. at the 3/4in bar's $9.84)."),
    Part("bolt-m6x20", "M6×1.0 × 20 hex bolt, 304 SS (A2-70)", "fasteners-hardware",
         "spray", 16, "ea", 17.77 / 30, 17.77 / 30, "McMaster-Carr", part_no="91287A137", modeled_const='FASTENERS["91287A137"]', url="https://www.mcmaster.com/91287A137/", spec="Axle-saddle fasteners, 16 = 8 saddles × 2 feet (the beam is held by the carriage cheeks — spray-cheek-hardware) (M6×1.0): up through the 1/8in saddle foot and the Ø6.6 hole in the 0.190in carriage wing, head under the foot, nyloc (nut-m6-nyloc) on the wing top (grip 8.0mm + 6mm nut, 6mm of thread proud). 304 SS A2-70 — upgraded from zinc 2026-08-13 (the spray is in the WET cyanotype zone; 304 is corrosion-adequate — the wash has no chloride → 316 unneeded; A2-70 700 MPa ample for the clamp load). McMaster 91287A137 $17.77/pack of 50 firm (2026-08-13) — one pack shared (30 used: spray 16 / electrical 4 / lightlock 4 / panel 4 / walkway 2).",
         datasheet="eng-specs/91287A137_18-8 Stainless Steel Hex Head Screw.pdf"),
    Part("nut-m6-nyloc", "M6×1.0 nylon-insert locknut, 18-8 SS, 10mm × 6mm", "fasteners-hardware",
         "spray", 16, "ea", 11.25 / 58, 11.25 / 58, "McMaster-Carr", part_no="93625A250", datasheet="eng-specs/93625A250_18-8 Stainless Steel Nylon-Insert Locknut.pdf", modeled_const='FASTENERS["93625A250"]', url="https://www.mcmaster.com/93625A250/", spec="Nyloc nut — M6×20 spray fasteners. Pitch M6×1.0 coarse — confirmed vs 90576A115 PDF 2026-07-29 (matches the M6×1.0 bolt). $11.25/pack of 100."),
    Part("spray-self-tap", "#10 × 1in 18-8 SS self-drilling screws (25-pack)", "fasteners-hardware",
         "spray", 1, "25-pack", 6.23, 6.23, "McMaster-Carr", "Lowe's (Hillman)", part_no="90415A129",
         url="https://www.mcmaster.com/90415A129/",
         spec="Ball-joint flange to the beam top wall (4 used). McMaster 90415A129: #10 × 1in 18-8 SS Phillips rounded-head drilling screw, No. 3 drill point, drills up to 0.140in (90415A129 datasheet) — clears the 1.6mm beam wall. $6.23/25 firm (2026-11-23).",
         datasheet="eng-specs/90415A129_18-8 Stainless Steel Phillips Rounded Head Drilling Screws.pdf"),
    Part("spray-ball-joint", "Flange ball joint — igus igubal GFSM-10-AG-ES (4-hole flange, M10 stainless ball stud)", "bearings-motion",
         "spray", 1, "ea", 26.91, 26.91, "igus", part_no="GFSM-10-AG-ES", url="https://www.igus.com/product/igubal_GFSM?artnr=GFSM-10-AG-ES",
         dims="38×38 flange × 43.5", datasheet="eng-specs/IGU_DATA_GFSM-10-AG-ES_EN.pdf", modeled_const="SPRAY_JOINT_*",
         spec="Multi-axis spray-arm articulation on the beam top (processing-tray §4.4). igus igubal GFSM-10-AG-ES (drawing on file): igumid G polymer housing (corrosion-free, no grease), stainless M10 ball stud with 16mm of thread (SW13), 40° max pivot; 38mm square flange 6.5mm thick (= the 1.5in beam top), 4× Ø5.3 holes on a 26mm square for the #10 self-drilling screws (spray-self-tap); 43.5mm flange-bottom → stud tip. Ratings: 600 N long-term / 1,200 N short-term compression, but only 70 N long-term / 140 N short-term TENSION along the stud — ease the bar, don't yank it. Chosen 2026-12-11 over a stainless rod end on a clevis (McMaster 2988K15, 3,900 lb). $26.91 (igus 2026-12-11)."),
    Part("spray-cheek-angle", "304 SS angle 1 × 1 × 1/8in, 1 ft — carriage cheeks (4 × 63.5mm)", "steel-structural",
         "spray", 1, "1 ft", 11.70, 11.70, "McMaster-Carr", "Online Metals", part_no="8993K131", url="https://www.mcmaster.com/8993K131/", datasheet="eng-specs/8993K131_Multipurpose 304 Stainless Steel 90 Degree Angle.pdf",
         spec="McMaster 8993K131: 304 stainless 90° angle, 1 × 1 × 1/8in (25.4 × 25.4 × 3.175mm), 1 ft. $11.70 (checked 2026-12-19). Four cheeks (Sheet 12), one per carriage wing, each cut to 63.5mm (the carriage footprint): vertical leg on the beam face (2× Ø5.5 through-bolt holes, match-drilled with the beam), horizontal leg on the wing top (2× Ø5.5 wing-bolt holes). 4 × 63.5 + kerfs ≈ 262mm of 305mm. Replaces the top + bottom beam-clamp plates (2026-12-16): nothing of the carriage now sits under the beam.",
         modeled_const="SPRAY_CHEEK_LEG/_T/_L"),
    Part("spray-crush-tube", "304 SS tube 5/16in OD × 0.035in wall, 1 ft — cheek crush tubes (4 × 34.8mm)", "steel-structural",
         "spray", 1, "1 ft", 5.04, 5.04, "McMaster-Carr", "Online Metals", part_no="8989K741", url="https://www.mcmaster.com/8989K741/", datasheet="eng-specs/8989K743_Welded 304 Stainless Steel Tubing.pdf",
         spec="McMaster 8989K741: welded 304 stainless round tube 5/16in OD × 0.035in wall (bore 6.2mm, clears M5), 1 ft (8989K743 family drawing). $5.04 (checked 2026-12-19). Four crush tubes (Sheet 12), cut 34.8mm (the beam's inside width less 0.1mm), one per cheek through-bolt inside the hollow beam so the bolt clamps the cheeks without caving the 1.6mm beam walls.",
         modeled_const="SPRAY_CRUSH_TUBE_OD/_L"),
    Part("spray-cheek-hardware-m5-55", "M5×0.8 × 55 hex head, 18-8 SS (McMaster 92314A657, 50-pack) — carriage cheek through-bolts", "fasteners-hardware",
         "spray", 1, "pack-50", 16.28, 16.28, "McMaster-Carr", part_no="92314A657", url="https://www.mcmaster.com/92314A657/", datasheet="eng-specs/92314A657_18-8 Stainless Steel Hex Head Screws.pdf",
         spec="4 used: the cheek through-bolts, 2 per carriage (spray-bar Sheet 2). M5×0.8 × 55mm, 8mm hex × 3.5mm (datasheet). Replaces the M5×50 flat-head clamp screws. $16.28/50 (checked 2026-12-19).",
         modeled_const="SPRAY_CHEEK_BOLT_L"),
    Part("fp-hanger-screw", "M5×0.8 × 16 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A212) — spray cheek → wing", "fasteners-hardware",
         "spray", 8, "ea", 9.86 / 24, 9.86 / 24, "McMaster-Carr", part_no="92125A212", datasheet="eng-specs/92125A212_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf", modeled_const='FASTENERS["92125A212"]', url="https://www.mcmaster.com/92125A212/",
         spec="8 used: cheek → wing, 2 per wing, from UNDER the wing — head (Ø10 × 2.8mm) countersunk flush in the wing's underside (90° csk Ø10.4 in the 4.83mm (0.190in) 6061 wing, 2mm land), up through wing + the cheek's horizontal leg, M5 nyloc on the leg top. A flat-head's length is overall, so the flush ×16 ends where the retired ×16 hex (under-head) did — ~3mm past the nyloc — and nothing hangs under the wing (spray-bar Sheet 2). From the film hanger-screw pack (one 50-pack, 24 used: film 8 / spray 8 / ventilation 8) — rule 6 share 2026-12-20; replaces the M5×16 hex 100-pack (part number never confirmed)."),
    Part("spray-cheek-hardware-m5-locknut", "M5×0.8 nylon-insert locknut, 18-8 SS (McMaster 93625A200, 100-pack) — carriage cheeks", "fasteners-hardware",
         "spray", 12, "ea", 9.02 / 28, 9.02 / 28, "McMaster-Carr", part_no="93625A200", modeled_const='FASTENERS["93625A200"]', url="https://www.mcmaster.com/93625A200/", datasheet="eng-specs/93625A200_18-8 Stainless Steel Nylon-Insert Locknut.PDF",
         spec="12 used: one on every cheek bolt (4 through-bolts + 8 wing bolts). 8mm hex × 5mm (datasheet). Shared 100-pack $9.02 (28 used: spray 12 / ventilation 8 / electrical 8; checked 2026-12-19)."),
    Part("spray-cheek-hardware-m5-washer", "M5 flat washer, 18-8 SS, 5.3 × 10 × 1mm (McMaster 93475A240, 100-pack) — carriage cheeks", "fasteners-hardware",
         "spray", 8, "ea", 4.24 / 32, 4.24 / 32, "McMaster-Carr", part_no="93475A240", modeled_const='FASTENERS["93475A240"]', url="https://www.mcmaster.com/93475A240/", datasheet="eng-specs/93475A240_18-8 Stainless Steel General Purpose Washer.pdf",
         spec="8 used: both ends of each cheek through-bolt. 5.3mm ID × 10mm OD × 0.9–1.1mm (datasheet). Shared 100-pack $4.24 (32 used: spray 8 / electrical 24; checked 2026-12-19)."),
    Part("spray-arm-tube", "6061-T6 AL round tube 1in OD × 0.065in wall (25.4 × 1.65mm), 4 ft", "aluminum",
         "spray", 1, "4 ft", 27.63, 27.63, "McMaster-Carr", part_no="9056K756", url="https://www.mcmaster.com/9056K75-9056K756/",
         spec="Arm tube — cold-drawn 6061-T6 (ASTM B210), 1.000in OD × 0.065in wall, ID 0.870in (Ø22.1); cut to 640mm (SPRAY_ARM_TUBE_L, Sheet 14), two cross holes in line: Ø5 for the spring pin through the adapter's Ø22 spigot (spray-arm-pin), Ø6.6 at the pole end for the pole's clip (spray-pole-clip). Closest McMaster 6061 wall to 2mm (0.083in exists only in 2024, which corrodes in the wash chemistry; the 1/8in-wall 9056K36 has a Ø19 bore that will not pass the spigot). Bought as the 4 ft (1,219mm) length — it costs less than the 3 ft ($29.61) and the 2 ft ($22.58) is shorter than the arm; the ~580mm left over is a spare arm. $27.63/4 ft (owner-quoted 2026-12-15). Drawing 9056K754 (the 2 ft of the same tube): 1.000 ±0.035in OD × 0.065 ±0.004in wall, 0.870in nominal ID — the bore can run Ø21.0–23.2mm, so the adapter spigot is turned to the measured bore.",
         datasheet="eng-specs/9056K754_Multipurpose 6061 Aluminum Round Tube.pdf",
         note="owner-quoted SKU 2026-12-15; confirm it is the 4ft length at order. Checked 2026-12-15 ($27.63/4 ft). 2026-12-15: 2 ft (9056K754) → 4 ft (9056K756) — the 640mm arm is longer than 2 ft. 2026-12-09: 9056K36 (1in × 1/8in wall, Ø19 bore) → 9056K75 (0.065in wall, Ø22.1 bore) to match the 2mm-wall design + the spigot.",
         modeled_const="SPRAY_ARM_TUBE_OD/_TUBE_L"),
    Part("spray-arm-adapter", "Arm-to-stud adapter, turned 6061-T6 AL (anodized)", "aluminum",
         "spray", 1, "ea", 12, 18, "Local fab", spec="Reducer coupling: M10×1.5 tapped bore (onto the igus GFSM-10 ball stud's 16mm thread, locked with an M10 jam nut) → Ø22 nominal male spigot the arm tube (Ø22.1 nominal bore) slips over, drilled Ø5 through with the tube on for the spring pin — turned to a slip fit on the MEASURED tube bore (9056K754 OD ±0.035in puts the bore anywhere in Ø21.0–23.2mm). ~40mm long; anodized to match the AL tube (galvanic). Turned one-off / est."),
    Part("spray-arm-jamnut", "M10×1.5 jam nut, SS — McMaster 90710A125 (pack of 25)", "fasteners-hardware",
         "spray", 1, "pack of 25", 9.36, 9.36, "McMaster-Carr", part_no="90710A125", url="https://www.mcmaster.com/90710A125/",
         datasheet="eng-specs/90710A125_18-8 Stainless Steel Thin-Profile Hex Nut.pdf",
         spec="Locks the arm adapter on the igus GFSM-10 ball stud. McMaster 90710A125: 18-8 SS thin-profile (jam) hex nut, M10×1.5 coarse. $9.36 / 25 (checked 2026-12-11); 1 used."),
    Part("spray-arm-pin", "Slotted spring pin, 5 × 24mm, 18-8 stainless (pack of 10)", "fasteners-hardware",
         "spray", 1, "pack of 10", 5.12, 5.12, "McMaster-Carr", part_no="91610A611", url="https://www.mcmaster.com/91610A611/",
         datasheet="eng-specs/91610A611_18-8 Stainless Steel Slotted Spring Pin.pdf",
         spec=f"Holds the arm tube on the adapter's spigot (Sheet 14). Slotted spring pin, {SPRAY_ARM_PIN_D} × {SPRAY_ARM_PIN_L}mm, 1mm wall, 18-8, for a Ø5.0–5.2mm hole (datasheet). A substitute must not be longer than {SPRAY_ARM_PIN_L}mm, or it stands out of the Ø25.4 tube into the walkway slit. 1 used, the rest spares. $5.12/10 firm (2026-12-29).",
         modeled_const="SPRAY_ARM_PIN_D/_L"),
    Part("spray-pole-clip", "Double-button spring clip for the pool pole, stainless", "fasteners-hardware",
         "spray", 1, "pack", 6, 12, "", spec=f"V-shaped spring clip inside the arm tube (Ø22.1 bore), its two buttons out through the arm tube and the pole. Drawn with Ø{SPRAY_POLE_CLIP_D:g} buttons in Ø{SPRAY_POLE_CLIP_HOLE_D:g} holes, {SPRAY_POLE_CLIP_IN}mm from the tube's end: both assumed. Sized once the pole is in hand.",
         note="STILL TO BE SOURCED, once the pole is measured; $6–12 is a budget. Clips for 1-1/4in pool poles are sold in packs (Lowe's 5022778610, 6-pack, no price seen; from a search 2026-12-28).",
         modeled_const="SPRAY_POLE_CLIP_D/_HOLE_D/_IN"),
    Part("spray-hose-straps", "Hook-and-loop strap, 1/2 × 8in, black, reusable (pack of 50)", "fasteners-hardware",
         "spray", 1, "pack of 50", 12.78, 13.99, "Zoro", "Quill", part_no="95172", url="https://www.zoro.com/velcro-brand-velcro-one-wrap-pre-cut-thin-ties-05in-x-8in-black-50pk-95172/i/G010778477/",
         spec=f"Hold the supply hose to the pole, 3 used, so the pole comes off without cutting a tie. VELCRO Brand ONE-WRAP 95172: {SPRAY_HOSE_STRAP_L}mm long, about 140mm round the pole and hose. [Quill](https://www.quill.com/velcro-brand-one-wrap-cable-ties-1-2-x-8-reusable-hook-loop-fastener-black-50-pack-95172/cbs/53431576.html) $13.99.",
         note="Prices from a search, 2026-12-28. Zoro lists it at $6.39, sold in twos: $12.78.", modeled_const="SPRAY_HOSE_STRAP_W/_L", datasheet="listing: Zoro and Quill, VELCRO 95172 — 1/2 × 8in, black, pack of 50 (from a search, 2026-12-28)"),
    Part("spray-zip-ties", "Nylon zip ties, 8in (200mm)", "fasteners-hardware",
         "spray", 1, "100-pack", 2.68, 2.68, "Harbor Freight", part_no="34635", url="https://www.harborfreight.com/8-inch-black-cable-ties-pack-of-100-34635.html", spec="Hose to arm tube — 8in UV-resistant black nylon, 100-pack (2 used + spares; the pole has reusable straps, spray-hose-straps). Harbor Freight $2.68 firm (2026-08-01)."),

    # ═══ electrical (§6) — fully itemized from master §6; point estimates summing to ~$2,345
    # (reconciles to EXPECTED['power'] $2,350 within tolerance). Demonstrates the procurement-real
    # granularity the by-type/by-supplier BOM needs. ═══
    # — Solar & battery (primary power), ≈$1,329 —
    Part("solar-panel-200w", "Solar panel, 200W N-type monocrystalline 24V (Renogy RSP200DC)", "electrical-power",
         "electrical", 3, "ea", 179.99, 179.99, "Renogy", "Off Grid Stores", part_no="RSP200DC-US",
         spec="Renogy RSP200DC (eng-specs/RSP200DC-G1_Datasheet.pdf): 1262 × 764 × 30mm, 10.6kg; Vmp 31.03V / Imp 6.45A, Voc 37.44V / Isc 6.85A, max series fuse 15A, 700mm 14 AWG leads with solar connectors. 24V-class so the Victron MPPT keeps its ~5V start-up headroom over a LiFePO4 bank in desert heat; 3 in parallel = ~20.6A Isc, Voc ~41V cold (< the MPPT's 100V). Renogy $179.99 (2026-12-08).",
         url="https://renogy.com/products/200w-n-type-high-efficiency-solar-panel",
         datasheet="eng-specs/RSP200DC-G1_Datasheet.pdf"),
    Part("mppt-100-50", "Victron SmartSolar MPPT 100/50 charge controller", "electrical-power",
         "electrical", 1, "ea", 193.80, 193.80, "Powerwerx", "altE Store", part_no="SCC110050210",
         url="https://powerwerx.com/victron-scc110050210-smartsolar-mppt-10050",
         dims="186×71×132", datasheet="eng-specs/SCC110050210_Victron SmartSolar MPPT 100-30 100-50 Datasheet.pdf",
         modeled_const="MPPT_W/MPPT_D/MPPT_H"),
    Part("mppt-wirebox", "Victron MPPT WireBox-M — cover over the solar charger's terminals", "electrical-power",
         "electrical", 1, "ea", 27, 45, "US Solar Supplier", "The Solar Store", part_no="SCC950200000",
         url="https://ussolarsupplier.com/products/victron-scc950200000-wirebox-m-for-models-with-h-130mm",
         modeled_const="MPPT_COVER", datasheet="listing: Victron quick install guide, outline scaled — https://www.victronenergy.com/upload/documents/Quick-Install-Guide-MPPT-Wire-Box-M.pdf",
         spec="Victron asks for the battery and solar terminals to be guarded against touch. Steel base and plastic cover for the SmartSolar 100/30 and 100/50, fixed to the charger before it is hung; the wires enter from below. Outline scaled off Victron's guide: 162mm wide, drops 37mm below the charger, 47mm deep. BUDGET $27–45: listings seen in a web search 2026-12-26, no price firm."),
    Part("mppt-ground-wire", "Ground wires of the solar charger and the inverter: 10 AWG green stranded copper wire, 7ft, + two 12–10 AWG ring terminals for a 1/4in screw", "electrical-distribution",
         "electrical", 1, "lot", 8, 16, "McMaster-Carr",
         spec="ORDER: 10 AWG single conductor, stranded tinned copper, green, 600V, 105°C, 7ft (0.43m + 1.24m as routed + ends); two ring terminals, 12–10 AWG, 1/4in screw, nylon-insulated. CHARGER: from the ground screw on the charger's left foot, which also holds its aluminum sheet, to the bonding cable's screw on the container (ibcf-bc-screws). 10 AWG copper is the ground size for a 60A fuse (NEC Table 250.122). The charger's end takes a #8 ring from ring-term-8-12awg. INVERTER: from the ground lug on its upper end (bare end in the screw clamp) to the same screw; Victron asks for at least half the battery wire's cross-section, and 10 AWG (5.3mm²) is 63% of 8 AWG. Budget, SKU TO VERIFY: Ancor 1083-FT, 10 AWG green tinned, is sold by the foot at $0.90–1.60 (search listings 2026-12-28; its 105°C and 600V not confirmed)."),
    Part("lifepo4-100ah", "LiFePO4 battery, 100Ah 12V (Renogy Mini, self-heating)", "electrical-power",
         "electrical", 1, "ea", 356.99, 356.99, "Renogy", part_no="RBT12100LFP-H-US",
         url="https://www.renogy.com/collections/100ah-batteries",
         dims="138×229×213", datasheet="eng-specs/12V_20100Ah_20Self-Heating_20Mini_20Battery_20UM.pdf",
         modeled_const="BA_PACK_W/BA_D/BA_H_HI", audit_status="✅ FIXED",
         spec="Renogy Mini 12.8V 100Ah self-heating (RBT12100LFP-H): 229 × 138 × 213mm ±0.5mm, 9.7kg, M8 posts on the top at diagonal corners, IP65, 100A continuous charge/discharge (300A 10s), charges −30 to 55°C, 5,000 cycles at 80% DOD. $356.99 (checked 2026-12-09).",
         note="Standard build = 1 pack; the optional 2nd (+$357, plug-in parallel) stacks above it on an 18mm ply shelf with 50mm clear over the posts, the inverter beside the stack. Chosen over the cheaper trolling-motor pack because two of those (168mm wide) don't fit side by side and their top posts rule out stacking."),
    Part("shore-charger", "Victron Blue Smart IP65 12/15 shore backup charger", "electrical-power",
         "electrical", 1, "ea", 175.95, 175.95, "Powerwerx", "Inverter Service Center", part_no="BPC121531104R",
         dims="105×60×190", datasheet="eng-specs/Folder-A5-Blue-Smart-IP65-Charger-120V_EN_web_cc7c9504-f902-4faa-bd63-15ced99cad67.pdf", modeled_const="SHORE_CHG_*", url="https://powerwerx.com/victron-bpc121531104r-bluesmart-ip65-1215", note="Powerwerx $175.95 firm (2026-11-23)"),
    Part("nema-inlet", "Leviton 5278-CWP power inlet, 15A 125V, NEMA 5-15P male, with flip cover — shore power + inverter line", "electrical-distribution",
         "electrical", 2, "ea", 29.85, 30.77, "Home Depot", "SupplyHouse", part_no="5278-CWP", modeled_const="PP_INLET_COVER, PP_INLET_BODY",
         url="https://www.homedepot.com/p/Leviton-15-Amp-125-Volt-Straight-Blade-Grounding-Power-Inlet-Outlet-Gray-5278-CWP-001-05278-CWP/301304898", datasheet="eng-specs/leviton-5278-cwp-drawing.jpg",
         spec="2 used: the shore inlet on the power panel's face plate, on its side, and the inlet over the inverter that its short cord plugs into (electrical Sheets 5, 6, 8). Male blades, so a cord's socket end plugs in. Ø58 hole; its own four #6-32 screws, 82.6 × 47.6mm apart, into tapped holes in the steel. Cover 116 × 72mm, 27mm proud; 42mm behind the plate. The maker's instructions (eng-specs/leviton-5278-cwp-instructions.pdf) give the wells for up to 10 AWG stranded wire: the electrician confirms the cable's solid wire in them, or adds stranded pigtails. $29.85 Home Depot, $30.77 SupplyHouse (search listings, checked 2026-12-26)."),
    Part("cooler-ac-outlet", "Leviton W5320-T0W 15A/125V tamper + weather-resistant duplex receptacle — cooler outlet + shore charger's outlet", "electrical-distribution",
         "electrical", 2, "ea", 5.43, 5.43, "Home Depot", part_no="W5320-T0W", url="https://www.homedepot.com/p/202078774", datasheet="eng-specs/w5320-dimensional-drawing-RS-en-leviton.pdf",
         spec="Circuit-E cooler outlet on the ep-ext-enclosure — the cooler plugs in here; covered by cooler-ac-cover. NOT a GFCI receptacle — the GFCI is upstream at the Victron inverter. Mounted on its side: body through a 70 × 43mm opening in the power panel's face plate, its strap on a neoprene gasket cut from the pinhole gasket's sheet (pdh-gasket), held with its cover and the box behind it (ac-box) by one pair of #6-32 × 1in screws (ac-box-screws) through Ø4 holes 83mm apart. The second one is the shore charger's own outlet, in a box on the electrical board's side lip (Sheet 5). $5.43.",
         note="2026-12-22: split — one orderable item per row: the in-use cover moved to cooler-ac-cover"),
    Part("cooler-ac-cover", "Leviton 5981-UCL raintight while-in-use device-mount cover, 1-gang — cooler outlet + shore charger's outlet", "electrical-distribution",
         "electrical", 2, "ea", 19.08, 19.08, "Home Depot", part_no="5981-UCL", modeled_const="PP_DUPLEX_COVER", url="https://www.homedepot.com/s/5981-UCL", datasheet="listing: Home Depot / Leviton 5981-UCL (no drawing on file)",
         spec="Raintight while-in-use cover over the cooler receptacle (cooler-ac-outlet); device-mount, on the outlet's own two screws; the second one covers the shore charger's outlet on the board. Dealer sizes 5.38 × 5.56 × 3.08in (136.7 × 141.2 × 78.2mm); it stands proud of the wall skin, so it comes off for transport and the travel plate (power-panel-box) goes on. NO DRAWING ON FILE: get Leviton's before the face plate is cut. $19.08.",
         note="2026-12-22: split — one orderable item per row: split from cooler-ac-outlet"),
    Part("ac-box", "One-gang PVC FS box, 18 cu in, one 1/2in hub (Carlon E980DFN or equal) — 120V lines", "electrical-distribution",
         "electrical", 4, "ea", 5.56, 12.61, "DK Hardware", "Walmart", part_no="E980DFN", url="https://dkhardware.com/1-gang-18-cu-in-one-1-2-in-hub-type-fse-fs-box-e980dfn-ctn-product-3156989.html", modeled_const="AC_BOX", datasheet="listing: 4.54 × 2.80 × 2.30in (no drawing on file)",
         spec="4 used, one at each end of the two 120V lines: behind the shore inlet and behind the cooler outlet (power panel), the shore charger's outlet and the inverter's inlet (electrical board's side lips, 4 #6 × 5/8in screws each through the box's back). The two on the power panel are held by the device screws. 115.3 × 71.1 × 58.4mm; a cable connector in every hub. Buy singles: some dealers sell packs of 12. $5.56 to $12.61 (search listings, checked 2026-12-26)."),
    Part("ac-cable-connector", "1/2in watertight nonmetallic cable connector for flat 14/2 UF-B — 120V boxes", "electrical-distribution",
         "electrical", 4, "ea", 3, 8, "Elliott Electric", "Home Depot", modeled_const="AC_HUB_D, AC_HUB_L", datasheet="part to be chosen",
         spec="One in the hub of each 120V box; clamps the cable. SPEC: 1/2in NPT, nonmetallic, watertight, with a flat (oval) grommet for 14/2 UF-B, 4.3 × 10.7mm: a round grommet does not seal a flat cable. At most Ø26 × 22mm outside the box. SKU TO VERIFY. Est. $3 to 8 each."),
    Part("ac-box-screws", "#6-32 machine screws, 18-8 stainless: 4 × 1/2in flat head + 2 × 1in pan head — 120V boxes", "fasteners-hardware",
         "electrical", 1, "set", 4, 10, "Home Depot", "McMaster-Carr",
         spec="4 flat heads hold the two inlet boxes to their steel plates (Ø4 countersunk holes, 83.3mm apart; the inlet's flange covers them); 2 pan heads hold the cooler outlet's cover, the outlet and the box behind it as one. Into the boxes' own #6-32 bosses. SKU TO VERIFY (smallest packs). Est. $4 to 10 for both sizes."),
    Part("ufb-cable-14-2", "14/2 UF-B cable with ground, solid copper, 50 ft (Southwire 13054222) — both 120V lines", "electrical-distribution",
         "electrical", 1, "50 ft", 58.00, 59.99, "Home Depot", "Ace Hardware", part_no="13054222", modeled_const="AC_CABLE", url="https://www.homedepot.com/p/Southwire-50-ft-14-2-Gray-Solid-CU-UF-B-W-G-Wire-13054222/202316407",
         datasheet="listing: 4.3 × 10.7mm flat (Southwire UF-B 14/2)",
         spec="Fixed 120V wiring, rated for wet and corrosive places: shore inlet box to the charger's outlet box and inverter's inlet box to the cooler outlet box, 1.4m and 1.7m on the 3D model's routes; the rest is spare. The ground wire goes on every device. $58.00 Home Depot, $59.99 Ace (search listings, checked 2026-12-26)."),
    Part("inverter-cord", "2 ft extension cord, 14 AWG 3-core, flat angled plug 5-15P to one 5-15R, 15A 125V — inverter to its inlet box", "electrical-distribution",
         "electrical", 1, "ea", 9.29, 15.99, "Newegg", "Zoro", modeled_const="AC_CORD_PLUG, AC_CORD_SOCKET", datasheet="listing only",
         spec="Whole and uncut, 0.4m on the 3D model's route, not fastened to anything. The plug must be flat: the inverter's outlet faces down, 65mm above the walkway. $15.99 Newegg, 2 ft; $9.29 Zoro (Tripp Lite), 3 ft (search listings, checked 2026-12-26)."),
    Part("shore-gfci-cord", "In-line GFCI on a 2 ft cord, 15A 120V, outdoor rated — site end of the shore line", "electrical-distribution",
         "electrical", 1, "ea", 25.31, 59.75, "Home Depot", "Mars Supply", datasheet="listing only",
         spec="First in the shore line, at the site's outlet, so it also covers the extension cord; the inverter's own GFCI does not cover this line. SPEC: 15A 120V, 5-15P to 5-15R, outdoor (rainproof), trips at 5mA. Listings: Tower 30438024, three-way end, automatic reset, $25.31 Home Depot; Southwire 26020002-6, $59.75 Mars Supply (checked 2026-12-26)."),
    Part("shore-extension-cord", "Outdoor extension cord, 14 AWG 3-core, 25 ft or longer, 5-15P to 5-15R — shore power", "electrical-distribution",
         "electrical", 1, "ea", 20, 40, "Home Depot", "Lowe's", datasheet="any listed outdoor cord",
         spec="From the GFCI at the site's outlet to the shore inlet. SPEC: SJTW or better, 14/3, 15A, 25 ft minimum. SKU TO VERIFY. Est. $20 to 40."),
    Part("pv-string-fuse", "In-line MC4 PV fuse holder + 15A fuse (per string)", "electrical-power",
         "electrical", 3, "ea", 8, 15, "Home Depot", "Off Grid Stores", part_no="RNG-CNCT-FUSE15", url="https://www.homedepot.com/p/303158837", spec="Renogy RNG-CNCT-FUSE15 in-line MC4 fuse holder with 15A fuse, 1000V DC, IP67 (search listings 2026-12-11: Home Depot $15.38, Off Grid Stores $14.65, Best Buy $15.99 — confirm at order; band kept until confirmed). One per panel on its + lead at the array: with 3 strings in parallel a faulted panel can be back-fed ~17A (2 × Isc × 1.25) by the others, above the RSP200DC's 15A max series fuse rating, so each string is fused at 15A (NEC 690.9). "),
    Part("solar-stow-kit", "2×4 SPF stud, 8 ft — solar-panel transport rest rails (2 × 1,037mm)", "timber-sheet",
         "electrical", 1, "ea", 4, 8, "Home Depot", spec="Transport stowage of the 3 panels on edge in front of the pinhole-wall filter skid (walkway Sheet 1): 2 rest rails = one 8ft 2×4 cut to 2 × 1037mm (X3225–4262), screwed on edge to the skid ply at Z420 / Z780 (5× #8 × 1-1/4in each, from the ply's back before the board is hung — wood-screw-8x1-25) (face 89mm proud, clear of the skid pipe clips; starts right of the risers at X2960/X3196). The rest of the stowage: solar-stow-foam, solar-stow-chocks, solar-stow-straps. ~$5 (search listing 2026-12-11).",
         note="2026-12-22: split — one orderable item per row: the stowage lot split into rails / foam / chocks / straps"),
    Part("solar-stow-foam", "Closed-cell polyethylene foam sheet ½ × 39 × 78in — Rubber-Cal 02-236-0500 (panel separators)", "plastics-sheet",
         "electrical", 2, "ea", 20.61, 20.61, "Home Depot", part_no="314709702", url="https://www.homedepot.com/p/314709702", datasheet="listing: Home Depot 314709702 / Rubber-Cal 02-236-0500 (no sheet)",
         spec="Transport stowage of the 3 panels on edge in front of the pinhole-wall filter skid (walkway Sheet 1): 2 closed-cell foam separators between the panels, one 764 × 1262mm piece + offcut per sheet. $20.61 ea (search listing 2026-12-11 — confirm at order).",
         note="2026-12-22: split — one orderable item per row: split from solar-stow-kit"),
    Part("solar-stow-chocks", "Rubber wheel chocks with strap eyelets, 2-pack — MaxxHaul 50011 (panel end chocks)", "electrical-power",
         "electrical", 1, "2-pack", 13.99, 13.99, "Amazon", part_no="50011", url="https://www.amazon.com/s?k=MaxxHaul+50011", datasheet="listing: MaxxHaul 50011 (no sheet)",
         spec="Transport stowage of the 3 panels on edge in front of the pinhole-wall filter skid (walkway Sheet 1): 2 rubber end chocks with strap eyelets. $13.99 (search listing 2026-12-11 — confirm at order).",
         note="2026-12-22: split — one orderable item per row: split from solar-stow-kit"),
    Part("solar-stow-straps", "Cam-buckle straps 1in × 10ft, 4-pack — Husky FH0898T (panel stack tie-down + battery straps)", "electrical-power",
         "electrical", 2, "4-pack", 10.98, 10.98, "Home Depot", part_no="FH0898T", url="https://www.homedepot.com/s/FH0898T", datasheet="listing: Husky FH0898T (no sheet)",
         spec="Transport stowage of the 3 panels on edge in front of the pinhole-wall filter skid (walkway Sheet 1): 4 cam-buckle straps (gentler on the glass than ratchets): 2 round the rails + stack, 2 down through the grating to the cantilever arms. Second pack: one strap round each battery pack at mid-height, through 2 slots in the EP backboard, buckle in front (2 used, 2 spare); at 2g sideways a strap carries about 80N, so check the label's working load is above that. $10.98 (search listing 2026-12-11 — confirm at order).",
         note="2026-12-22: split — one orderable item per row: split from solar-stow-kit"),
    Part("solar-mount-frame", "Solar panel tilt mount kit, 50in (per panel) + ground base", "electrical-power",
         "electrical", 3, "ea", 60, 90, "Renogy", "Off Grid Stores", part_no="RNG-MTS-TMB (50in)",
         url="https://www.renogy.com/collections/mounts-brackets/products/rv-tilt-mount-brackets", datasheet="Renogy listing (2026-12-11)", spec="Renogy listing 50in: tilt bracket 22.64 × 1.18 × 0.79in, fixed bracket 50 × 1.97 × 0.98in, 7.2 lb. One Renogy RV tilt-mount kit per panel, 50in length (4 fixed + 2 tilt L-brackets, M8 knobs/wing nuts, M6 bolts; 0–90° portrait) — the 28in kit's manual lists only ≤100W panels as compatible; Renogy lists the 50in for panels up to 550W — FIT CHECKED 2026-12-11: the RSP200DC(-ASR) is 1262 × 764 × 30mm, 10.8 kg (Renogy datasheet), inside the 50in kit's stated range; the 50in fixed rails run along the panel's 49.69in long edges and the 22.64in tilt legs prop it, one kit per panel; large panels lose some of the 0–90° tilt. Confirm the frame holes line up with the bracket slots on the real parts before drilling (Renogy doesn't publish the hole spacing). The kit is made for an RV roof (no surface bolts), so each panel also gets a ground base (2 × aluminum angle runners the brackets bolt to). 3 kits. Kit price pending (~$35–50) + base ~$25–40 est."),
    Part("pv-cable-10awg", "PV cable 10 AWG, 40 ft MC4-terminated (black) — Renogy RNG-EXTCB-40FT-10-US ×2", "electrical-distribution",
         "electrical", 2, "ea", 40, 60, "Renogy", part_no="RNG-EXTCB-40FT-10-US", url="https://www.renogy.com/products/10awg-solar-extension-cable",
         spec="Array → wall MC4 bulkheads: the 3 strings stay separate, so 6 conductors (+ and − per panel), routed round the pinhole side of the evaporative cooler (2.9–3.6m in the 3D model). Two Renogy 40 ft 10 AWG single black cables, MC4-terminated (RNG-EXTCB-40FT-10-US, chosen 2026-12-11) cut into the 6 runs: 4.3, 3.6 and 3.5m from each cable (11.4 of its 12.2m), the longest pair to the panel farthest from the power panel; the 4 factory ends + 8 field-crimped MC4s (mc4-connectors) terminate them. Cable about Ø6.9 over its jacket. Mark every + run with red heat-shrink at both ends (the cable is black only). Price est. $40–60 each — confirm at order. Replaces the Signature Solar 1534034 11 ft pair."),
    Part("mc4-connectors", "MC4 male/female connector pairs, 10 AWG (field-crimped)", "electrical-distribution",
         "electrical", 1, "pack", 10, 18, "Renogy", "Amazon",
         spec="Terminates the cut ends of the two 40 ft PV cables: 6 runs × 2 ends = 12 terminations − 4 factory ends = 8 field-crimped, plus one on each of the 6 pigtails inside the power panel (pv-wire-10awg) = 14 = 7 pairs; one 10-pair pack, 10 AWG (4–6 mm²) contacts, 1000V, IP67. Crimped with an MC4 crimper (mc4-crimp-tool) — the lug crimper does not take MC4 contacts. SKU pending — est."),
    Part("pv-wire-10awg", "10 AWG solar wire (PV wire), black, 25 ft — power-panel pigtails + feeds", "electrical-distribution",
         "electrical", 1, "25 ft", 12, 25, "Renogy", "Amazon",
         spec="Inside wiring from the power panel: 6 pigtails, MC4 bulkhead → solar busbar (~0.2m each with their ends), and three feeds: + busbar → PV disconnect 1.76m, disconnect → MPPT 1.07m, − busbar → MPPT 1.15m. 5.2m of 7.6m. Stranded tinned copper, 600V or more, 90°C, about Ø6.9 over the jacket so it takes the same MC4 contacts as pv-cable-10awg. Mark + wires with red heat-shrink at both ends. SKU pending — est."),
    Part("pv-busbar-2314", "Blue Sea 2314 common busbar with cover, 100A, 5 × #8-32 screws + 2 studs — solar + and − in the power panel", "electrical-distribution",
         "electrical", 2, "ea", 13.89, 13.89, "Powerwerx", part_no="2314-BSS", url="https://www.bluesea.com/products/2314/Common_100A_Mini_BusBar_-_5_Gang_with_Cover", datasheet="eng-specs/2314.jpg", modeled_const="PV_BUS_*",
         spec="Joins the three panels' + leads on one bar and the three − leads on the other, on the inner face of the power panel's face plate: three pigtails and one feed on four of the five #8 screws of each. Fixed from outside with 2× M5 × 35mm each (busbar-screw-m5x35) on 90.5mm centers. Leave its snap-on cover fitted. $13.89 each (checked 2026-12-25)."),
    Part("mc4-crimp-tool", "MC4 crimp tool + disconnect spanners", "tools-safety",
         "electrical", 1, "kit", 25, 40, "Amazon",
         spec="Ratcheting MC4 crimper for 2.5/4/6 mm² (14–10 AWG) solar contacts + 2 MC4 assembly/disconnect spanners — for the 14 field-crimped PV ends (mc4-connectors). SKU pending — est."),
    Part("pv-array-disconnect", "PV array disconnect — Blue Sea 6006 DC battery switch (NEC 690.13)",
         "electrical-power", "electrical", 1, "ea", 33.60, 33.60, "Waytek Wire", part_no="6006",
         url="https://www.waytekwire.com/product/blue-sea-systems-6006-m-series-battery-switch",
         spec="Blue Sea 6006 m-Series single-circuit ON/OFF DC battery switch — load-break disconnect on the PV array + (array → MPPT). 300A / 48V DC (≫ our ~37V Voc / ~21A Isc; the array is 3× 200W 24V-class panels in PARALLEL, not a high-V string). 2× M10 tin-copper studs (ring lugs), 55×55mm face × 64mm deep, isolating cover with snap-off sides = wire access any direction. Mounts on the EP backboard's IP65 disconnect cluster (with the main disconnect + master pump switch) — the array cables run from the power-panel-box MC4 bulkheads to here.",
         datasheet="eng-specs/M_Switch_Knob.pdf"),
    # power-panel-plate + power-panel-gasket RETIRED 2026-07-28 — the external power panel is now a proper
    # IP-rated McMaster enclosure (ep-ext-enclosure) with its own sealed lid + gasket, superseding the
    # flush aluminum face plate + neoprene gasket. See ep-ext-enclosure.
    # power-panel-plate/gasket/frame + the McMaster ep-ext-enclosure + power-panel-wall-gland all RETIRED
    # 2026-07-28 — final design is a FABRICATED flanged penetration box (below): the 4 weatherproof
    # exterior interfaces (MC4/inlet/outlet/E-stop) surface-mount + seal to its front face and are exposed
    # (all IP65-67), the box opens to the container interior for wiring, and its flange seals to the ribbed
    # wall with steel valley closures + a polyurethane bead. No IP enclosure needed (components are already weatherproof); the
    # non-weatherproof gear (Blue Sea disconnect + terminals) lives on the EP backboard's IP65 area instead.
    Part("power-panel-box", "Fabricated recessed wall pan (face plate + pan walls + flange) + interior cover hood + the two fascia switch plates", "steel-structural",
         "electrical", 1, "lot", 70, 120, "Local fab",
         spec="Mild-steel RECESSED PAN welded into a 346×246mm pinhole-wall cutout so nothing projects past the ISO shipping envelope: 340×240×3mm face plate 17mm inside the room, cut for the 4 weatherproof interfaces — 3× MC4 bulkhead pairs, shore NEMA inlet, cooler outlet (1-gang), 22mm E-stop — each surface-mounted + gasket-sealed; 4× 3mm pan walls 47mm deep welded round its edge out to the skin; 30mm flange welded to the corrugation crests. Interior cover hood (1.5mm, 90mm deep, back + top + sides, open bottom for the cable entries) on 4 M6 rods bolted through the plate (hood-rod-m6), with one Ø11 grommeted hole in its pinhole side for the + solar feed. Two 3mm plates from the same sheet for the EP fascia: the interior E-stop's 44 × 70mm and the fan switches' 84 × 60mm (2× Ø12.7, 4× Ø4; electrical Sheet 10). Travel plate for the cooler outlet, 137 × 141 × 1.5mm from the hood sheet's offcut, 2× Ø4 holes, faced with 1/2in EPDM foam strips (panel-epdm-gasket). Plate also drilled 4× Ø5.5 for the solar busbars and tapped 2× #6-32 for the outlet. Gasketed opaque devices + flashed flange + hood = light-tight (pinhole camera). Electrical Sheets 6, 8, 9. Local fab (cut/brake/weld + cutouts)."),
    Part("power-panel-flashing", "Power-panel wall seal — steel valley closures + polyurethane bead", "seals-gaskets",
         "electrical", 1, "lot", 0, 10, "Local fab",
         spec="Seals the pan flange to the ribbed wall WATER-tight AND LIGHT-tight (any perimeter gap = light into the container), all steel: where the flange's top and bottom runs bridge a corrugation valley, a 3mm mild-steel closure cut to the measured valley profile (from the pan's plate offcut) is welded into the valley at the flange's outer edge, closing it off; then a Sikaflex-1a bead along every weld toe (flange-to-crest and closure seams, ~1.6 m, ~40 mL) from the wall-bolt-sealant cartridges' surplus (6937T93). Electrical Sheets 6 (View B) and 9 (Panel B). $0 material; up to $10 if the fab charges the closures separately.",
         note="2026-12-21: replaces the butyl flashing tape (Typar BUTYL-001, discontinued) + GE silicone ($15–30)"),
    Part("bolt-m6x20", "M6×1.0 × 20 hex bolt, 304 SS (A2-70)", "fasteners-hardware",
         "electrical", 4, "ea", 17.77 / 30, 17.77 / 30, "McMaster-Carr", part_no="91287A137", modeled_const='FASTENERS["91287A137"]', url="https://www.mcmaster.com/91287A137/", spec="Power-panel bolt: face plate 3mm + gasket 3mm into the welded raised frame's M6 weld-nut (~12mm grip → M6×20). 304 SS A2-70 — upgraded from zinc 2026-08-13 (the panel face is exterior/weather-facing; 304 is adequate, no chloride). McMaster 91287A137 $17.77/pack of 50 firm (2026-08-13) — one pack shared (30 used: spray 16 / electrical 4 / lightlock 4 / panel 4 / walkway 2).",
         datasheet="eng-specs/91287A137_18-8 Stainless Steel Hex Head Screw.pdf"),
    Part("hood-rod-m6", "M6×1.0 threaded rod, 18-8 SS, 0.5m", "fasteners-hardware",
         "electrical", 1, "ea", 3, 6, "", "", modeled_const="PWR_HOOD_ROD_L",
         spec="External power panel: 4 rods × 115mm (460mm + 3 saw cuts), through the face plate's corners and the cover hood's back. Any supplier; estimated price."),
    Part("hood-cap-nut-m6", "M6×1.0 closed cap (acorn) nut, 18-8 SS", "fasteners-hardware",
         "electrical", 4, "ea", 1, 2, "", "", modeled_const="PWR_HOOD_CAP_H",
         spec="One on the outside end of each hood rod: closes the thread to rain and light. 10mm hex, 12mm tall (DIN 1587 size), rod 8mm in. Any supplier; estimated price, small pack."),
    Part("hood-seal-washer-m6", "M6 bonded sealing washer, SS + EPDM", "fasteners-hardware",
         "electrical", 8, "ea", 1.5, 3, "", "", modeled_const="PWR_HOOD_SEAL_T",
         spec="8 used on the face plate's outside, closing each hole to rain and light: 4 under the hood rods' cap nuts (Ø6.6 holes) and 4 under the M5 heads of the solar busbars' screws (Ø5.5 holes). Drawn Ø14 × 2.5mm. Any supplier; estimated price, small pack."),
    Part("nut-m6-nyloc", "M6×1.0 nylon-insert locknut, 18-8 SS, 10mm × 6mm", "fasteners-hardware",
         "electrical", 8 + len(EP_STUDS), "ea", 11.25 / 58, 11.25 / 58, "McMaster-Carr", part_no="93625A250", datasheet="eng-specs/93625A250_18-8 Stainless Steel Nylon-Insert Locknut.pdf", modeled_const='FASTENERS["93625A250"]', url="https://www.mcmaster.com/93625A250/", spec=f"{8 + len(EP_STUDS)} used: 8 on the external power panel's 4 hood rods (hood-rod-m6), one on the face plate and one on the hood's back each; {len(EP_STUDS)} on the backboard's wall studs (wall-stud-m6), over an Ø18 washer. From the shared pack of 100 (58 used)."),
    Part("washer-m6-flat", "M6 flat washer, SS", "fasteners-hardware",
         "electrical", 12, "ea", 6.19 / 16, 6.19 / 16, "McMaster-Carr", part_no="93475A250", modeled_const='FASTENERS["93475A250"]', url="https://www.mcmaster.com/93475A250/", spec="12 used: 8 on the external power panel's hood rods, one under each nut, and 4 under the battery contactor's screw heads. 18-8 SS, for M6: Ø6.4 ID × Ø12 OD × 1.4–1.8mm (datasheet). One 100-pack shared with pdh-mount-washers (16 used: electrical 12 / front-board 4; the tray seam moved to 316, 2026-12-22): $6.19/100 (checked 2026-12-20).",
         datasheet="eng-specs/93475A250_18-8 Stainless Steel General Purpose Washer.pdf"),
    Part("mc4-bulkhead", "MC4 bulkhead passthrough pairs, IP67 panel-mount", "electrical-distribution",
         "electrical", 3, "pair", 2.99, 2.99, "Powerwerx", part_no="MC4-Bulkhead", url="https://powerwerx.com/mc4-bulkhead-passthrough-solar-input", datasheet="no sheet published",
         spec="Powerwerx MC4 bulkhead passthrough (+/− pair), threaded panel-mount into the ep-ext-enclosure wall — one pair per panel (3× 200W parallel array enters on 3 separate MC4 pairs, each ~7A, within the 30A MC4 rating; combined inside on the solar busbars, NOT on one over-rated MC4). Passthrough = MC4 both sides, so short MC4→ring pigtails (pv-wire-10awg) run inside to the two solar busbars (pv-busbar-2314)."),
    # — Distribution & wiring, ≈$1,016 —
    Part("fuse-block-5026", "Blue Sea 5026 fuse block, 12-circuit ST-blade", "electrical-distribution",
         "electrical", 1, "ea", 59.40, 59.40, "Off Grid Stores", "West Marine", part_no="5026",
         url="https://offgridstores.com/products/blue-sea-5026-st-blade-fuse-block-w-cover-12-circuit-w-negative-bus",
         datasheet="eng-specs/5026.jpg"),
    Part("panel-light-hoods", "5052-H32 aluminum sheet, 0.040 × 12 × 12in — five hoods over the electrical panel's lights", "aluminum",
         "electrical", 1, "ea", 6.55, 6.55, "Speedy Metals", "Online Metals", modeled_const="HOOD_T/HOOD_POCKET/HOOD_COLLAR_X/HOOD_SCREEN_X", url="https://www.speedymetals.com/p-1937-004-5052-h32-aluminum-sheet.aspx", datasheet="none published: Speedy Metals .040in 5052-H32 listing",
         dims="ORDER: 5052-H32 Al sheet 0.040 × 12 × 12in. CUT: 1 × 6-1/4in × 7-5/16in (158 × 185mm) + 3 × 2-15/16in × 2-5/16in (75 × 59mm) + 1 × 3-1/2in × 1-5/16in (89 × 34mm)",
         spec="Folded hoods that keep the units' lights off the film (electrical Sheet 12): 3 pockets (solar charger, both fan converters), a collar on the inverter, a screen in front of the shore charger. 0.040in (1.02mm) 5052-H32, mill finish, no PVC film; 90° folds at 1mm inside radius; flat black aerosol off the walkway's can (ll-matte-finish). Cut after the units arrive, from the lights' measured places. ALTERNATE: Online Metals #7126, the same sheet with PVC film on one side (peel it before painting). Price from Speedy Metals' listing 2026-12-27, before shipping."),
    Part("light-hood-tape", "3M VHB 5952 foam mounting tape, black, 0.045in × 1/2in × 5 yd", "adhesives-finishes",
         "electrical", 1, "roll", 23.75, 31.45, "Zoro", "McMaster-Carr", part_no="5952", modeled_const="HOOD_TAPE_T/HOOD_TAPE_W", url="https://www.zoro.com/k/3m-vhb-tape-5952/", datasheet="eng-specs/3M-VHB-5952-tape.pdf",
         spec="Holds the pockets and the collar to the units' cases, so no maker's case is drilled: about 6in of the roll. SPEC: permanent double-sided acrylic foam tape, black, 1.1mm thick, 12.7mm wide, modified acrylic adhesive for painted metal and plastic; 93°C long-term, 149°C for hours; applied at 10°C or warmer. The solar charger is rated for air up to 60°C and cuts its own output from 40°C; Victron gives no case temperature, so it is measured once (build checkpoints). SKU TO VERIFY: search listings gave Zoro G915188777 at $23.75 and G5852826 at $31.45 (2026-12-27); neither page was opened and a second search did not find them, so confirm black, 1/2in and 5 yd before relying on the price."),
    Part("fan-converter", "Isolated DC-DC converter — Victron Orion-Tr 12/12-9 (110W), one per fan", "electrical-distribution",
         "electrical", 2, "ea", 63.75, 63.75, "US Solar Supplier", part_no="ORI121210110", modeled_const="FAN_CONV_W/FAN_CONV_H/FAN_CONV_D",
         url="https://ussolarsupplier.com/products/victron-energy-orion-tr-12-12-9a-110w-isolated-dc-dc-converter-ori121210110",
         spec="Holds each fan (axial-fan-150, rated 10–13.2V) at 12.8V while the battery charges at up to 14.6V. 8–17V in, 10–15V out (adjustable, ±0.2V), 9A continuous, 12.5A for 10 seconds, 87% efficient; 113 × 100 × 47mm, 0.42kg. Switched on its remote on/off terminals, in place of the wire bridge it comes with. Set 12.8V on a meter before a fan is connected; cover its green light with black gaffer tape (print-gaffer-tape). $63.75 (checked 2026-12-26).",
         datasheet="eng-specs/Victron-Orion-Tr-isolated-DC-DC-datasheet.pdf"),
    Part("fan-fuse-holder", "In-line ATO fuse holder, 12 AWG leads, 30A — Littelfuse FHAC0002ZXJ, one per fan", "electrical-distribution",
         "electrical", 2, "ea", 2.96, 2.96, "Waytek Wire", part_no="46292", modeled_const="FAN_HOLD_L/FAN_HOLD_W/FAN_HOLD_COVER_H", url="https://waytekwire.com/product/littelfuse-ato-atc-in-line-fuse-holder-orange",
         spec="On each fan converter's output, with a 10A blade fuse from the assortment (water-blade-fuses): a shorted converter gives up to 32A, too much for fan B's 16 AWG coiled cord. Rated 30A at 32V DC. $2.96 (checked 2026-12-26).",
         datasheet="eng-specs/Littelfuse-FHA-FHAC-inline-fuse-holders.pdf"),
    Part("mrbf-200a", "200A MRBF terminal fuse — Blue Sea 5187", "electrical-distribution",
         "electrical", 1, "ea", 23.19, 23.19, "Powerwerx", "Defender Marine", part_no="5187-BSS",
         datasheet="eng-specs/5175-5190_Dimensions.jpg", url="https://powerwerx.com/blue-sea-5187-mrbf-terminal-fuse-200a", spec="Battery main: one 200A MRBF terminal fuse (Blue Sea 5187, $23.19) in the single MRBF terminal block (mrbf-holder). ABYC E-11. Powerwerx firm 2026-11-23.",
         note="2026-12-22: split — one orderable item per row: fuse here, the terminal block on mrbf-holder"),
    Part("mrbf-holder", "Single MRBF terminal fuse block, 3/8in stud — Blue Sea 5191", "electrical-distribution",
         "electrical", 1, "ea", 41.99, 41.99, "Powerwerx", "Defender Marine", part_no="5191-BSS",
         dims="60.9×20×44.5", datasheet="eng-specs/5191.jpg + 5175-5190_Dimensions.jpg", modeled_const="MRBF_L/MRBF_W/MRBF_H", url="https://powerwerx.com/mrbf-terminal-fuse-block-300a",
         spec="Holds the 200A battery-main MRBF fuse (mrbf-200a); bolts straight onto the battery + post, turned 45° toward the room to clear the battery shelf's brackets; the shelf has a slot over it so the fuse lifts out. Blue Sea 5191, $41.99, Powerwerx firm 2026-11-23.",
         note="2026-12-22: split — one orderable item per row: split from mrbf-200a"),
    Part("battery-disconnect", "Battery main disconnect — Blue Sea 6006 m-Series (300A)", "electrical-distribution",
         "electrical", 1, "ea", 36.26, 36.26, "Off Grid Stores", "West Marine", part_no="6006",
         url="https://offgridstores.com/products/blue-sea-6006-m-series-mini-battery-switch-single-circuit-on-off-red",
         datasheet="eng-specs/M_Switch_Knob.pdf"),
    Part("ml-rbs-contactor", "Remote battery switch — Blue Sea ML-RBS 500A magnetic-latch (E-stop trip)",
         "electrical-distribution", "electrical", 1, "ea", 263.84, 263.84, "Inverter Supply", "Powerwerx", part_no="7700",
         dims="95.25×51.56×138.94", datasheet="eng-specs/7700_7702_7622_7623.jpg", modeled_const="CONTACTOR_W/CONTACTOR_D/CONTACTOR_H", url="https://www.invertersupply.com/index.php?main_page=product_info&products_id=5288"),
    Part("estop-external", "External emergency cut-off — red E-stop push button", "electrical-distribution",
         "electrical", 1, "ea", 53.15, 53.15, "McMaster-Carr", part_no="8382K265", url="https://www.mcmaster.com/8382K265/",
         spec="McMaster 8382K265 22mm metal panel-mount push button: red head 1-9/16in, 1-3/4in proud of the panel, turn to release; body 1-3/16in wide × 1-11/16in high × 1-13/16in deep, its locking lever 23mm above the hole's center. 1 push-to-make + 1 push-to-break contact, 2.5A at 24V DC; IP66 / NEMA 4 / NEMA 13, contact blocks IP20. Only the push-to-make contact is wired: the two buttons stand side by side on a 2A fuse. Mounted in the 3mm face plate of the recessed exterior power panel; the button stops 2.5mm inside the wall skin. $53.15 (checked 2026-12-26).",
         datasheet="eng-specs/8382K265_Metal 22 mm Panel-Mount Push-Button Switch.pdf", modeled_const="ESTOP_*"),
    # estop-external-enclosure RETIRED 2026-07-28 — the exterior E-stop is now a 22mm button mounted directly
    # on the ep-ext-enclosure door, so its own separate control-station box is redundant.
    Part("estop-internal", "Interior emergency cut-off — red E-stop push button, side by side with the exterior one", "electrical-distribution",
         "electrical", 1, "ea", 53.15, 53.15, "McMaster-Carr", part_no="8382K265", url="https://www.mcmaster.com/8382K265/",
         spec="McMaster 8382K265 22mm metal panel-mount push button: red head 1-9/16in, 1-3/4in proud of the panel, turn to release; body 1-3/16in wide × 1-11/16in high × 1-13/16in deep, its locking lever 23mm above the hole's center. 1 push-to-make + 1 push-to-break contact, 2.5A at 24V DC; IP66 / NEMA 4 / NEMA 13, contact blocks IP20. Only the push-to-make contact is wired: the two buttons stand side by side on a 2A fuse. Mounted in a 44 × 70 × 3mm steel plate screwed (4× #6 × 5/8in, panel-apron-latch-screws) over a 34 × 50mm window in the 18mm EP fascia (a 22mm operator clamps a thin panel only). $53.15 (checked 2026-12-26).",
         datasheet="eng-specs/8382K265_Metal 22 mm Panel-Mount Push-Button Switch.pdf", modeled_const="ESTOP_*"),
    Part("estop-cable-14-2", "14 AWG duplex marine cable — both E-stops", "electrical-distribution",
         "electrical", 10, "ft", 0.68, 0.68, "Waytek Wire", part_no="MCB14-2", url="https://www.waytekwire.com/product/multi-conductor-marine-cable-mcb14-2", datasheet="eng-specs/mc16-2_Datasheet.pdf",
         spec="The same cable as water-wire-14awg: cut both from one length. Battery-side fuse block → interior E-stop → exterior E-stop → the contactor's orange wire: 1.8m in the 3D model + ends. On the 2A fuse; the contactor asks for 16 AWG or thicker. $0.68/ft."),
    Part("estop-terminals", "16–14 AWG #8 ring terminals + insulated butt splices — contactor and E-stop wires", "electrical-distribution",
         "electrical", 1, "lot", 5, 12, "McMaster-Carr", spec="ORDER: nylon-insulated ring terminals, 16–14 AWG, #8 stud, 2 used (contactor's red wire and the E-stop cable on the 5045); butt splices with heat-shrink jacket: 1 for 16–14 AWG both sides (the cable to the contactor's orange wire) and 1 step-down 12–10 to 16–14 AWG (its black wire to the 12 AWG ground). The gauge of the contactor's own wires is not published: check it on the part. SKU TO VERIFY, est."),
    Part("battery-fuse-block", "4-circuit blade fuse block + cover — Blue Sea 5045 (battery side of the contactor)", "electrical-distribution",
         "electrical", 1, "ea", 30.59, 37.99, "Hamilton Marine", "Performance Fishing Electronics", part_no="5045",
         url="https://shop.hamiltonmarine.com/products/fuse-block-st-blade-compact-4-circ-w-cover-46422.html", datasheet="eng-specs/5045.pdf",
         modeled_const="FUSE4_L/FUSE4_W/FUSE4_H", spec="Three of its four fuses are used: shore charger 20A (shore-output-fuse), the contactor's own supply 10A and the E-stops 2A. Fed from the lower stud of the MPPT's 60A fuse block by 6 AWG. 2× #8 × 1in screws into the backboard. $30.59 (checked 2026-12-26)."),
    Part("estop-fuse", "2A ATO blade fuse — E-stops", "electrical-distribution",
         "electrical", 5, "ea", 0.35, 0.60, "Waytek Wire", part_no="", spec="ORDER: ATO/ATC blade fuse, 2A, 32V DC or more (Littelfuse 0287002 or equal). 1 used, 4 spare. Not needed if the assortment bought as water-blade-fuses holds 2A fuses. SKU TO VERIFY.",
         datasheet="eng-specs/Littelfuse-Datasheet-287-ATOF-r4-2.pdf"),
    Part("mppt-charge-fuse", "ANL fuse 60A, 3-pack — MPPT charge line (BOJACK ANL-60)", "electrical-distribution",
         "electrical", 1, "3-pack", 6.99, 6.99, "Amazon", part_no="B08JPH6Q5H", url="https://www.amazon.com/dp/B08JPH6Q5H", datasheet="listing: Amazon B08JPH6Q5H — BOJACK ANL-60 (no sheet)",
         spec="1 used, 2 spare. Sits in an ANL fuse block (anl-fuse-block) on the backboard, linked to the contactor's battery stud, and protects the MPPT->battery 6 AWG charge lead from its battery end (§7.5). $6.99 firm (2026-07-31).",
         note="2026-12-22: split — one orderable item per row: the 5005 block moved to anl-fuse-block"),
    Part("anl-fuse-block", "ANL fuse block + cover — Blue Sea 5005", "electrical-distribution",
         "electrical", 2, "ea", 36.39, 36.39, "Powerwerx", part_no="5005-BSS", url="https://powerwerx.com/blue-sea-5005-anl-fuse-block-cover", datasheet="eng-specs/5005.jpg",
         spec="2 used: the MPPT charge fuse (mppt-charge-fuse, 60A) and the Circuit-E inverter feed fuse (inverter-dc-protection, 40A). Each on 2 #10 × 1in screws, 3-7/8in apart. Powerwerx 5005-BSS $36.39 each (firm 2026-07-31).",
         note="2026-12-22: split — one orderable item per row: split from mppt-charge-fuse + inverter-dc-protection (same SKU, one row)"),
    Part("shore-output-fuse", "Shore-charger output fuse — 20A ATO blade in the battery-side fuse block", "electrical-distribution",
         "electrical", 1, "ea", 0.17, 0.17, "Waytek Wire", part_no="47020", url="https://www.waytekwire.com/item/47020/", datasheet="eng-specs/Littelfuse-Datasheet-287-ATOF-r4-2.pdf",
         spec="Waytek 47020 20A ATOF blade fuse (Littelfuse 0287020, $0.17). The charger's red factory lead lands (cut, #8 ring) on its output screw in the Blue Sea 5045 (battery-fuse-block), so the fuse sits at the end the battery feeds — no in-line holder or splices; the black lead lands on a 5026 negative-bus screw. $0.17 (2026-07-30)."),
    Part("inverter-dc-protection", "ANL fuse 40A, 3-pack — Circuit-E inverter feed (BOJACK ANL-40)", "electrical-distribution",
         "electrical", 1, "3-pack", 6.99, 6.99, "Amazon", datasheet="listing: Amazon BOJACK ANL-40 3-pack — ASIN pending (no sheet)",
         spec="The 40A fuse in its ANL block (anl-fuse-block) on the inverter's 12V DC feed (Circuit E, 8 AWG); ~$6.99, ASIN to confirm. Isolation is inverter-dc-disconnect.",
         note="2026-12-22: split — one orderable item per row: was fuse + 5005 block + 6006 switch in one set; block → anl-fuse-block, switch → inverter-dc-disconnect"),
    Part("inverter-dc-disconnect", "Blue Sea 6006 m-Series mini battery switch, on/off, single circuit — inverter feed isolation", "electrical-distribution",
         "electrical", 1, "ea", 36.26, 36.26, "Off Grid Stores", part_no="6006",
         url="https://offgridstores.com/products/blue-sea-6006-m-series-mini-battery-switch-single-circuit-on-off-red", datasheet="eng-specs/6006_web_version.pdf",
         spec="Protects AND isolates the cooler inverter's 12V DC feed (Circuit E, 40A, 8 AWG) per the Electrical Safety Report §7.6 rule 4. Same hardware as the MPPT charge fuse and the battery main switch: the 40A fuse (inverter-dc-protection) in a Blue Sea 5005 ANL block (anl-fuse-block) on the backboard in the open slot just below the EP fascia, so the fuse is replaced from the front; then THIS Blue Sea 6006 m-Series mini on/off switch (Off Grid Stores, $36.26) so the inverter can be isolated for service without dropping the whole battery. Circuit E (40A) is too large for the Blue Sea 5026 ST-blade block, so it has its own fused/switched branch. 2026-11-23 (match the existing MPPT fuse + main switch hardware).",
         note="2026-12-22: split — one orderable item per row: split from inverter-dc-protection"),
    Part("battery-terminal-covers", "Battery terminal covers (pair), insulating boots", "electrical-distribution",
         "electrical", 1, "pair", 2.88, 2.88, "Waytek Wire", part_no="23501", url="https://www.waytekwire.com/product/23501-straight-in-battery", datasheet="no sheet published",
         spec="Waytek 23501 (VTE 415N6V02) red + 23500 (VTE 415N6V14) black straight-in battery boots, 6-4 Ga — insulate the +/− post terminals. $1.44 ea × 2 = $2.88 firm (2026-07-30). Black mate: waytekwire.com/product/23500-straight-in-battery-boot."),
    Part("wet-zone-connectors", "Amphenol AT 2-way receptacle (pin housing), blue, 10-pack — AT04-2P-BLU", "electrical-distribution",
         "electrical", 1, "10-pack", 9.04, 9.04, "Waytek Wire", "buyDeutsch", part_no="AT04-2P-BLU", url="https://www.waytekwire.com/product/amphenol-sine-systems-at04-2p-blu-2-way-connector", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Receptacle half (6 used). Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("wet-zone-plug", "Amphenol AT 2-way plug (socket housing), blue, 10-pack — AT06-2S-BLU", "electrical-distribution",
         "electrical", 1, "10-pack", 9.68, 9.68, "Waytek Wire", "buyDeutsch", part_no="AT06-2S-BLU", url="https://www.waytekwire.com/", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Plug half (6 used). Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("wet-zone-wedge-p", "Amphenol AT wedgelock for the 2-way receptacle, 50-pack — AW2P", "electrical-distribution",
         "electrical", 1, "50-pack", 4.1, 4.1, "Waytek Wire", "buyDeutsch", part_no="AW2P", url="https://www.waytekwire.com/", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Receptacle wedgelocks (6 used). Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("wet-zone-wedge-s", "Amphenol AT wedgelock for the 2-way plug, 50-pack — AW2S", "electrical-distribution",
         "electrical", 1, "50-pack", 3.25, 3.25, "Waytek Wire", "buyDeutsch", part_no="AW2S", url="https://www.waytekwire.com/", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Plug wedgelocks (6 used). Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("wet-zone-pins", "Amphenol AT size-16 pin contacts, 14–16 AWG, 20-pack — AT60-202-16141", "electrical-distribution",
         "electrical", 1, "20-pack", 8.02, 8.02, "Waytek Wire", "buyDeutsch", part_no="AT60-202-16141", url="https://www.waytekwire.com/product/amphenol-sine-systems-at60-202-16141-at-ahd", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Pins for the receptacles (12 used), matching the 14 AWG wet-zone run. Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("wet-zone-sockets", "Amphenol AT size-16 socket contacts, 14–16 AWG, 15-pack — AT62-201-16141", "electrical-distribution",
         "electrical", 1, "15-pack", 7.98, 7.98, "Waytek Wire", "buyDeutsch", part_no="AT62-201-16141", url="https://www.waytekwire.com/product/amphenol-sine-systems-at62-201-16141-at-ahd", datasheet="eng-specs/39841_technicaldrawing_2026.pdf",
         spec="Wet-zone pump connectors: 6 sealed Amphenol AT (Deutsch DT-compatible) 2-pin pairs — one per Shurflo 2088 pump (P-01..P-05, Circuit C) + 1 spare, so each pump unplugs in the wet zone. Sockets for the plugs (12 used), matching the 14 AWG wet-zone run. Waytek firm 2026-11-23. Separate from deutsch-dt-2pin-elec (exterior) + deutsch-dt-2pin (Fan B).",
         note="2026-12-22: split — one orderable item per row: split from the wet-zone-connectors lot"),
    Part("pump-switches", "Master pump switch (Circuit C) — Blue Sea 6010 m-Series dual-circuit ON/OFF battery switch", "electrical-distribution",
         "electrical", 1, "ea", 46.09, 46.09, "Powerwerx", part_no="6010-BSS", url="https://powerwerx.com/bluesea-6010-dual-battery-switch",
         datasheet="eng-specs/6010-M_Switch_Knob.pdf",
         spec="One manual cutoff for the whole pump circuit, 4th in the EP fascia switch row; the supply pumps run on their internal pressure switches, the drain pumps also on local switches S-05/S-03 (drain-pump-switches). TWO circuits on one knob (no combine position — the 6011 'Dual Circuit Plus' would tie C1 to C2) so the single turn kills BOTH pump fuses: circuit 1 gates C1 (corridor pumps P-01/02/03/05, 15A), circuit 2 gates C2 (tray-drain P-04, 10A). Same m-Series body + red knob as the main, PV and Cct-E disconnects (Blue Sea drawing 6010-M_Switch_Knob.pdf covers 6006/6007/6010/6011: 74.93mm face, 45.58mm body, knob 38.76mm proud), set through a Ø67 hole in the fascia on 4 #10 screws (switch-screw-10x1); rated far above the 25A it carries. Rear studs assumed 3/8in (M10) like the 6006 — the drawing doesn't state it; confirm on arrival (12 AWG on 7113K464 rings). Powerwerx 6010-BSS $46.09 (2026-12-11; replaces the McMaster 8002K77 toggle + 6515N11 box)."),
    Part("drain-pump-switches", "Drain-pump switches S-05 / S-03 — McMaster 8002K71 wet-location toggle, SPST On-Off maintained, IP68", "electrical-distribution",
         "electrical", 2, "ea", 18.01, 18.01, "McMaster-Carr", part_no="8002K71", modeled_const="TOGGLE_BUSH_D/TOGGLE_D/TOGGLE_L", url="https://www.mcmaster.com/8002K71-8002K43/",
         spec="Local ON/OFF in the + lead of each drain pump (S-05 → P-05 Brown drain, S-03 → P-03 Waste drain), so the drain pumps are dead during a wash (the 2-pole EP master switch energizes all of C1; a drain pump with its suction valve closed cannot build pressure, so its pressure switch would never stop it). McMaster 8002K71: 2-position rounded toggle, SPST-NO On-Off, maintained, IP68 / NEMA 4 / NEMA 13 (silicone seal), 15A @ 125V AC / 12A @ 28V DC (pump ~5.2A), 1/2in panel cutout, 15/32in-32 bushing, max panel 0.13in (3.3mm), mounting hardware included; screw-terminal option (12 AWG clamps direct). $18.01 (checked 2026-12-08). Mounted through the lid of a sealed surface box on the corridor near-upper side board beside BV-02 / BV-07, wet zone above the spill line, in a pump-switch-enclosure (McMaster 3831N13).",
         datasheet="eng-specs/8002K43_Wet-Location Toggle Switch.pdf"),
    Part("fan-switches", "Fan switches FAN A / FAN B — McMaster 8002K71 toggle, SPST On-Off maintained, IP68", "electrical-distribution",
         "electrical", 2, "ea", 18.01, 18.01, "McMaster-Carr", part_no="8002K71", modeled_const="TOGGLE_BUSH_D/TOGGLE_D/TOGGLE_L", url="https://www.mcmaster.com/8002K71-8002K43/",
         spec="The drain pumps' toggle again (drain-pump-switches). Each closes its fan converter's two remote on/off terminals (fan-converter), a signal and not the fan's current. Both sit in one 3mm steel plate over a window in the EP fascia, under the pump switch: FAN A on the left, FAN B on the right. The 3mm plate is inside the toggle's 3.3mm panel limit. Its lowest working current isn't published: try each ten times on its converter (build checkpoints). $18.01 (checked 2026-12-08).",
         datasheet="eng-specs/8002K43_Wet-Location Toggle Switch.pdf"),
    Part("pump-switch-enclosure", "Drain-pump switch enclosures (S-05 / S-03) — McMaster 3831N13 polycarbonate submersible box, IP68", "electrical-distribution",
         "electrical", 2, "ea", 18.15, 18.15, "McMaster-Carr", part_no="3831N13", modeled_const="DSW_BOX_W/DSW_BOX_H/DSW_BOX_D", url="https://www.mcmaster.com/3831N13/",
         spec="One per drain-pump switch (8002K71, drain-pump-switches). McMaster 3831N13: impact-resistant polycarbonate, blank lift-off cover, screw closure, gasketed, NEMA 6P / NEMA 4X / IP68 / IP66, no knockouts; outside 3.54 × 3.54 × 3.56in deep (90mm), inside 3.23 × 3.07 × 3.33in (85mm deep); 4× Ø0.16in mounting holes at 3.03 × 2.24in outside the gasket (#8 / M4 screws into the corridor near-upper side board); projects ~107mm from the board with the toggle (McMaster drawing). Fit-out: drill 1/2in in the cover center for the toggle (its own seal); step-drill 2 × Ø20.5mm in the bottom face for the M20 cable glands (pump-switch-gland). Check on arrival: cover thickness at the switch <= 3.3mm (8002K71 max panel; else 7172K21, 4.1mm max) and that the center circle on the base is a boss, not an open hole. $18.15 (checked 2026-12-08).",
         datasheet="eng-specs/3831N13_Polycarbonate Submersible Enclosure.pdf"),
    Part("panel-apron-latch-screws", "#6 × 5/8in rounded-head screw for plywood (McMaster 91070A252) — drain-pump switch enclosures, E-stop and fan switch plates, relay tabs, inverter + fan converter feet, 120V boxes", "fasteners-hardware",
         "electrical", 40, "ea", 2 * 6.88 / 83, 2 * 6.88 / 83, "McMaster-Carr", part_no="91070A252", modeled_const='FASTENERS["91070A252"]', url="https://www.mcmaster.com/91070A252/", datasheet="eng-specs/91070A252_Rounded Head Screws for Plywood and OSB.pdf",
         spec="40 used: 8 = 4 per 3831N13 enclosure through its Ø0.16in (4.06mm) mounting holes (3.03 × 2.24in, outside the gasket) into the corridor near-upper side board — a #6 (0.138in) passes, a #8 (0.164in) does not. 5/8in = the flange + ~12mm in the 18mm ply. 4 = the interior E-stop's 44 × 70 × 3mm plate, one per corner (Ø4 holes 5mm in from its edges) into the 18mm EP fascia round the 34 × 50mm window. 2 = one through each lighting relay's tab (relay-12v-iso) into the 18mm MPPT cross-member: M5 washer under the head, tab, 5 packer washers — ~8.9mm in the ply. 4 = the inverter's 4 feet into the 18mm EP backboard (166 × 166mm, its 5mm slots), an M5 washer under each head. 8 = the two 120V boxes on the board's side lips, 4 each through the box (ac-box). 8 = the two fan converters' mounting ears into their cross-member (mark the holes from the units). 4 = the fan switches' 84 × 60 × 3mm plate, one per corner, into the fascia round its 64 × 36mm window. 2 = the wall riser's 2 fixings into the EP backboard, each through a Ø4mm hole drilled in the PVC base (the head is Ø6.9mm), the tip 3.6mm inside the board. From the panel latch-screw 50-packs (2 packs, 83 used: panel 34 / electrical 40 / shelf 9)."),
    Part("wood-screw-8x1-25", "#8 × 1-1/4in Phillips flat-head wood screw (McMaster 90031A201) — solar rest rails → skid ply", "fasteners-hardware",
         "electrical", 14, "ea", 8.51 / 97, 8.51 / 97, "McMaster-Carr", part_no="90031A201", modeled_const="WS8_D, WS8_L", url="https://www.mcmaster.com/90031A201/", datasheet="eng-specs/90031A201_Phillips Flat Head Screws for Wood.pdf",
         spec="14 used. CONTACTOR BLOCK, 4: from the electrical backboard's back into the 18mm ply block under the battery contactor, before the board is hung (electrical Sheet 5). SOLAR REST RAILS, 10: 5 per 1,037mm 2×4 rest rail at ~260mm (solar-stow-kit), driven from the BACK of the 18mm skid ply before the board is hung, 13.75mm into the rail. The panels stand on the walkway and only lean on the rails. From one 90031A201 100-pack (99 used: water 61 / panel 19 / electrical 14 / shelf 5)."),
    Part("pclip-screws", "#14 × 3/4in Phillips rounded-head sheet-metal screw, zinc (McMaster 90190A313) — cable clips on ply", "fasteners-hardware",
         "electrical", 78, "ea", 2 * 13.89 / 183, 2 * 13.89 / 183, "McMaster-Carr", part_no="90190A313", modeled_const='FASTENERS["90190A313"]', url="https://www.mcmaster.com/90190A313/", datasheet="eng-specs/90190A313_Phillips Rounded Head Screws for Sheet Metal.pdf",
         spec="78 used (3D model 2026-12-27): one per conduit-support-clip on 18mm ply — electrical panel 28, the pinhole-wall skid ply 4 (Cct-C P-04 branch), the corridor panel 11 (one Cct-C cable per pump) — plus 12 in the MPPT cross-member's clips, 9 in the fan converters' cross-member's, 10 in the battery shelf's two angles and 4 through the solar charger's slots and its aluminum sheet into the cross-member, ~12.9mm in the ply (electrical Sheet 5; check the head against the slots, assumed 8mm wide). The clip's 17/64in hole takes the #14 as on the plumbing clips. The clips on the bare wall and roof sheet sit on CD-welded studs (cd-weld-stud-m5), never a screw through the sheet. From the P-clip packs, 3 × 100 (213 used: water 131 / panel 4 / electrical 78)."),
    Part("pump-switch-gland", "Drain-pump switch box cable glands — McMaster 7310K53 M20 nylon cord grip, IP68", "electrical-distribution",
         "electrical", 4, "ea", 4.42, 4.42, "McMaster-Carr", part_no="7310K53", url="https://www.mcmaster.com/7310K53/",
         spec="2 per pump-switch-enclosure (S-05, S-03): the 14 AWG duplex pump branch (water-wire-14awg) comes IN from the 12V distribution block and goes OUT to the drain pump; the + core breaks through the 8002K71, the − core splices straight through. McMaster 7310K53: straight, M20 metric thread, nylon, for ROUND cord 0.15–0.39in (3.8–9.9mm), IP66 / IP68 / IP69, NEMA 6 / NEMA 12, 0–175°F, rubber O-ring + nylon locknut; UL/C-UL listed. Fit in the 3831N13's bottom face through a Ø20.5mm step-drilled hole. Confirm the cable OD (round 14/2 marine ≈ 7–9mm) — if over 9.9mm use 7310K33 (6–13mm, $4.49). $4.42 (checked 2026-12-08).",
         datasheet="eng-specs/7310K53_Plastic Submersible Cord Grip.pdf"),
    Part("pump-dist-block", "Pump distribution block — Blue Sea 2312 Common 150A BusBar", "electrical-distribution",
         "electrical", 2, "ea", 28.89, 28.89, "Powerwerx", "Amazon", part_no="2312-BSS", url="https://powerwerx.com/blue-sea-2312-common-150a-busbar",
         spec="Blue Sea 2312 Common 150A BusBar ×2 — the Circuit-C pump distribution on the corridor rear panel's front face, above the pump shirt (§7.3): one positive bus (switched 12 AWG C1 feed in, 14 AWG branches to each corridor pump) + one shared negative bus (2026-12-11: 1 → 2 to match the report). Powerwerx $28.89 firm (2026-11-23). CONFIRM the terminal count covers the feed + the column-pump branches (the Powerwerx page could not be read automatically).",
         datasheet="eng-specs/2302.jpg"),
    Part("dielectric-grease", "Dielectric grease, marine-grade (terminal protection)", "adhesives-finishes",
         "electrical", 1, "ea", 8.99, 8.99, "Amazon", part_no="B0D6R543V2",
         url="https://www.amazon.com/dp/B0D6R543V2",
         spec="BTAS marine-grade dielectric grease — connector/terminal corrosion protection. $8.99 firm (2026-07-31)."),
    # tinned-marine-wire RETIRED 2026-07-30 → folded into the per-gauge wire-<ga>awg-<color> spools
    # (all tinned hook-up; its $30 is absorbed into the $110 re-distributed wire budget).
    Part("cable-grommets", "Cable grommets / glands — steel-shell penetrations", "electrical-distribution",
         "electrical", 1, "lot", 27.86, 27.86, "Amazon", part_no="B09K5GNFHF",
         url="https://www.amazon.com/YUFANNET-Assortment-Grommets-Automotive-Electrical/dp/B09K5GNFHF",
         spec="200-pc rubber grommet assortment (8 sizes, B09K5GNFHF $8.88) to protect wires through drilled steel (one lines the + solar feed's Ø11 hole in the power panel's hood) + a strain-relief NPT cable-gland kit (B08R84YJ7X, nylon IP68, $18.98) for sealed wall/enclosure entries: 21 on the IP65 fuse box, one per cable — 2× 3/4in (of 2 in the kit), 4× 3/8in (of 10), 15× 1/4in (of 18). The kit publishes no outside sizes: measure body and nut before drilling the box. $27.86 both kits."),
    Part("bonding-lug", "4 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K51 (bonding cable, both ends)", "electrical-distribution",
         "electrical", 2, "ea", 3.49, 3.49, "McMaster-Carr", part_no="6926K51", url="https://www.mcmaster.com/6926K51/", datasheet="eng-specs/6926K51_Tin-Plated Copper Compression Lug.pdf",
         spec="Equipotential bond (§7.6), made up on site: ~0.4m cut from the ground-wire-4awg spool (4 AWG green/yellow, ~17ft spare after the stake run) with one lug crimped at each end, heat-shrink over each barrel. Busbar end on a 1/4in-20 stud of the (−) busbar (dc-busbar-neg); container end on a bare-metal spot of the pinhole wall just above the backboard (X2140, Z1604; ground off, star washer, re-painted over after) on one #12 × 3/4in drilling screw (ibcf-bc-screws). McMaster 6926K51: straight single-crimp, 1 hole, for 4 AWG stranded copper, 1/4in screw, 1.420 × 0.480in, tin-plated copper, UL/CSA. $3.49 (checked 2026-12-10).",
         note="2026-12-10 — replaces the Panduit 21WJ56 kit (factory lug one end only, H-tap unused)"),
    Part("dc-busbar-neg", "(−) DC busbar — Blue Sea 2303, 150A, 4 × 1/4in-20 studs", "electrical-distribution",
         "electrical", 1, "ea", 32.64, 32.64, "Waytek Wire", part_no="2303", url="https://www.waytekwire.com/product/blue-sea-systems-2303-common-busbar",
         spec="Battery-negative busbar in the IP65 enclosure: battery − (2/0), the 5026 negative-stud link (6 AWG), MPPT − (6 AWG) and the 4 AWG bonding cable each on their own 1/4in-20 stud (battery − + inverter − on the +X stud, the 5026 link on the −X stud; studs ~25 / 60 / 95 / 130mm from the end, scaled off the drawing). 154.94 × 31.75mm base, 2× #10 mounting holes on 133.35mm, 36.42mm high with the cover; fixed to the IP65 box's back plate by 2× M5×16 zinc pan head + washer + nyloc (busbar-screw-m5x16). Datasheet = the 2307 drawing: Blue Sea 2307 is this 2303 bar + the 2715 cover sold as one; Waytek lists the two separately. $32.64 (checked 2026-12-10).",
         datasheet="eng-specs/2307.jpg"),
    Part("dc-busbar-cover", "Blue Sea 2715 busbar cover", "electrical-distribution",
         "electrical", 1, "ea", 4.53, 4.53, "Waytek Wire", part_no="2715", url="https://www.waytekwire.com/product/blue-sea-systems-2715-common-busbar-cover",
         datasheet="eng-specs/2307.jpg",
         spec="Insulating cover for the 4-stud busbar (dc-busbar-neg) — the 2303 + 2715 pair is the Blue Sea 2307 (eng-specs/2307.jpg). $4.53 (checked 2026-12-10)."),
    Part("dc-busbar-pos", "(+) DC busbar — Blue Sea 2301, 150A, 2 × 1/4in-20 studs + 10 × #8 screws", "electrical-distribution",
         "electrical", 1, "ea", 24.48, 24.48, "Waytek Wire", part_no="2301", url="https://www.waytekwire.com/product/blue-sea-systems-2301-common-busbar",
         spec="Positive busbar in the IP65 enclosure: the main 2/0 feed from the disconnect and the 4 AWG jumper to the 5026 + stud on the two 1/4in-20 studs; the 6 AWG charge line and smaller feeds on the #8 screws. 154.94 × 31.75mm, 2× #10 mounting holes on 133.35mm (eng-specs/2301.jpg), the studs ~26mm in from each end (scaled); standing on 20mm spacers (busbar-spacer-20) so the main feed clears the fascia's back, fixed to the IP65 box's back plate by 2× M5×35 zinc pan head + washer + nyloc (busbar-screw-m5x35). $24.48 (checked 2026-12-10).",
         datasheet="eng-specs/2301.jpg"),
    Part("busbar-screw-m5x16", "M5×0.8 × 16 Phillips pan head, zinc-plated steel (ISO 7045), 100-pack — busbars → IP65 back plate", "fasteners-hardware",
         "electrical", 1, "pack-100", 9.68, 9.68, "McMaster-Carr", part_no="92005A326", url="https://www.mcmaster.com/92005A326/",
         datasheet="eng-specs/92005A326_Steel Pan Head Phillips Screw.pdf", dims="M5×0.8 × 16, head Ø10 × 3.8",
         spec="$9.68/100 (checked 2026-12-21). 2 used on the (−) busbar (dc-busbar-neg; the (+) bar stands on spacers and takes busbar-screw-m5x35), from the front through the #10 mounting holes (Ø5.6 scaled) and the IP65 box's removable back plate (drill Ø5.5), M5 washer + nylon-insert nut (18-8, spray-cheek-hardware-m5-washer / -locknut, shared packs) behind; nothing passes through the box wall. Stack: flange 6.4 (scaled, measure) + plate 2 (assumed) + washer 1 + nut 5 = 14.4mm, so ×16 leaves 2 threads past the nut and the tail clears the box back. Use ×20 instead if the flange measures over 6.5mm. McMaster 92005A family (the zinc pan heads already used: 92005A218, 92005A430) — part number to confirm at order; est. $6–10/100.",
         note="2026-12-21: new — the busbar fixing was not sized"),
    Part("busbar-screw-m5x35", "M5×0.8 × 35 Phillips pan head, zinc-plated steel (ISO 7045) — (+) busbar, solar busbars", "fasteners-hardware",
         "electrical", 1, "pack", 8, 13, "McMaster-Carr", url="https://www.mcmaster.com/products/screws/phillips-pan-head-screws~/",
         spec="6 used. 2 on the (+) busbar (dc-busbar-pos): through its #10 mounting holes, the 20mm spacers (busbar-spacer-20) and the IP65 box's back plate, M5 washer + nylon-insert nut behind. Stack: flange 6.4 (scaled, measure) + spacer 20 + plate 2 (assumed) + washer 1 + nut 5 = 34.4mm. 4 on the two solar busbars (pv-busbar-2314), put in from outside through the power panel's 3mm face plate with a bonded sealing washer (hood-seal-washer-m6) under each head, M5 washer + nylon-insert nut on the bar's flange. SKU TO VERIFY; est. $8-13 a pack.", panel="Pinhole Wall"),
    Part("busbar-spacer-20", "Unthreaded spacer for M5, 20mm long, about 10mm OD, zinc-plated steel or aluminum — under the (+) busbar", "fasteners-hardware",
         "electrical", 2, "ea", 1, 4, "McMaster-Carr", url="https://www.mcmaster.com/products/spacers/unthreaded-spacers~/",
         spec="2 used, one round each (+) busbar screw (busbar-screw-m5x35) between the bar and the IP65 box's back plate. Lifts the (+) bar 20mm so the 2/0 main feed goes straight from the main switch to it. SKU TO VERIFY; est. $1-4 each.", panel="Pinhole Wall"),
    Part("switch-screw-10x1", "#10 × 1in Phillips pan-head (rounded-head) wood screw, zinc — four battery switches → fascia, two fuse blocks → backboard, shore charger's light screen", "fasteners-hardware",
         "electrical", 1, "pack", 8, 15, "McMaster-Carr", url="https://www.mcmaster.com/products/wood-screws/screw-size~no-10/",
         spec=f"22 used: 2 through the fascia into the shore charger's light screen (electrical Sheet 12); 2 per Blue Sea 5005 fuse block, 4 per Blue Sea m-Series switch (main, PV, inverter, pumps), through the corner holes of its front flange on {M6006_SCREW_P}mm centers into the 18mm fascia, round its Ø{M6006_HOLE_D} hole (electrical Sheet 5). Head no wider than 9.5mm. Drill pilot holes: 3mm of ply is left between each screw and the round hole. The flange scales to about {M6006_FLANGE_T}mm at the screw: measure it on delivery; under 8mm take 3/4in, over 14mm take 1-1/4in. SKU TO VERIFY; est. $8-15 a pack.", panel="Pinhole Wall"),
    Part("spray-cheek-hardware-m5-locknut", "M5×0.8 nylon-insert locknut, 18-8 SS (McMaster 93625A200) — busbar + solar busbar screws", "fasteners-hardware",
         "electrical", 8, "ea", 9.02 / 28, 9.02 / 28, "McMaster-Carr", part_no="93625A200", modeled_const='FASTENERS["93625A200"]', url="https://www.mcmaster.com/93625A200/", datasheet="eng-specs/93625A200_18-8 Stainless Steel Nylon-Insert Locknut.PDF",
         spec="8 used: 4 behind the IP65 back plate, one on each busbar screw (busbar-screw-m5x16, busbar-screw-m5x35), and 4 on the solar busbars' screws (pv-busbar-2314), each over an M5 washer. 8mm hex × 5mm (datasheet). From the spray M5 nyloc 100-pack (28 used: spray 12 / ventilation 8 / electrical 8) — no electrical SKU of its own.",
         note="2026-12-21: rule-6 share of the spray 18-8 pack (was a zinc 100-pack, nut-m5-nyloc-zinc, retired)"),
    Part("spray-cheek-hardware-m5-washer", "M5 flat washer, 18-8 SS, 5.3 × 10 × 1mm (McMaster 93475A240) — busbar screws, relay tabs, inverter feet", "fasteners-hardware",
         "electrical", 24, "ea", 4.24 / 32, 4.24 / 32, "McMaster-Carr", part_no="93475A240", modeled_const='FASTENERS["93475A240"]', url="https://www.mcmaster.com/93475A240/", datasheet="eng-specs/93475A240_18-8 Stainless Steel General Purpose Washer.pdf",
         spec="24 used: 4 = one under each inverter foot screw; 4 = one under each solar-busbar nyloc in the power panel; 4 = one under each busbar nyloc behind the IP65 back plate; 2 = one under each relay-tab screw head (the #6 head, Ø6.9, only just covers the tab's Ø5.8 hole); 10 = the relay-tab packers, 5 under each tab to fill the ~5mm the 8228K14 socket holds the tab off the cross-member (add or remove washers to the measured gap). 5.3mm ID × 10mm OD × 0.9–1.1mm (datasheet). From the spray M5 washer 100-pack (32 used: spray 8 / electrical 24) — no electrical SKU of its own.",
         note="2026-12-21: rule-6 share of the spray 18-8 pack (was a zinc 100-pack, washer-m5-zinc, retired)"),
    Part("dc-lug-2-0", "2/0 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K324", "electrical-distribution",
         "electrical", 2, "ea", 7.37, 7.37, "McMaster-Carr", part_no="6926K324", url="https://www.mcmaster.com/6926K324/", datasheet="eng-specs/6926K324_Tin-Plated Copper Compression Lug.pdf",
         spec="Busbar ends of the two 2/0 runs: battery − onto the (−) busbar, main-disconnect load onto the (+) busbar. Straight single-crimp, 1 hole, 1/4in screw, 2.060 × 0.810in, tin-plated copper, UL/CSA. Crimped onto the bulk 6948K76 2/0. $7.37 (checked 2026-12-10)."),
    Part("dc-lug-6awg", "6 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K75", "electrical-distribution",
         "electrical", 2, "ea", 3.03, 3.03, "McMaster-Carr", part_no="6926K75", url="https://www.mcmaster.com/6926K75/", datasheet="eng-specs/6926K75_Tin-Plated Copper Compression Lug.pdf",
         spec="Busbar ends of the 6 AWG runs: the 5026 negative-stud link and MPPT −, both on the (−) busbar. Straight single-crimp, 1 hole, 1/4in screw, 1.670 × 0.410in, tin-plated copper, UL/CSA. $3.03 (checked 2026-12-10)."),
    Part("dc-lug-4awg", "4 AWG tinned-copper compression lug, 1/4in stud — McMaster 6926K51 (+ busbar → 5026 jumper)", "electrical-distribution",
         "electrical", 1, "ea", 3.49, 3.49, "McMaster-Carr", part_no="6926K51", url="https://www.mcmaster.com/6926K51/", datasheet="eng-specs/6926K51_Tin-Plated Copper Compression Lug.pdf",
         spec="Busbar end of the 4 AWG jumper from the (+) busbar to the 5026 + stud (the 5026 end is the #10 6926K309). $3.49 (checked 2026-12-10)."),
    Part("ring-term-8-12awg", "12–10 AWG ring terminal, #8 stud, nylon-insulated w/ brass sleeve — McMaster 7113K459 (25-pack)", "electrical-distribution",
         "electrical", 1, "25-pack", 13.54, 13.54, "McMaster-Carr", part_no="7113K459", modeled_const="RING8_D", url="https://www.mcmaster.com/7113K459/", datasheet="eng-specs/7113K459_Tin-Plated Copper Ring Terminals.pdf",
         spec="Every #8-32 screw termination in the IP65 enclosure: the 12 AWG circuit outputs and − returns on the 5026 fuse block (12), the shore charger's factory red/black leads on the 5045 + the 5026 negative bus (2; lead gauge not published — assumed 12–10 AWG, confirm at install), the contactor's ground on the 5026 negative bus (1) and the 10 AWG solar wires on the two solar busbars' #8 screws (8: three pigtails + one feed each, pv-busbar-2314), and the solar charger's ground screw (1, mppt-ground-wire; screw size to be checked on the unit): 24 of the 25. McMaster 7113K459: straight, nylon insulation with brass internal sleeve (strain relief — the container is trucked), yellow, for 12–10 AWG stranded Al/Cu, #8 screw, 0.38in ring, tin-plated copper, 600V AC, UL/CSA. Whole pack costed (used only here). $13.54 / 25 (checked 2026-12-10)."),
    Part("ring-term-10awg-3-8", "12–10 AWG ring terminal, 3/8in stud, nylon-insulated w/ brass sleeve — McMaster 7113K464 (25-pack, PV disconnect)", "electrical-distribution",
         "electrical", 1, "25-pack", 16.25, 16.25, "McMaster-Carr", part_no="7113K464", url="https://www.mcmaster.com/7113K464/", datasheet="eng-specs/7113K464_Tin-Plated Copper Ring Terminals.pdf",
         spec="10 AWG PV leads on the PV array disconnect's Blue Sea 6006 M10 studs (array + in, MPPT + out) — 2 used (the inverter disconnect is 8 AWG, 7113K442). McMaster 7113K464: straight, nylon insulation with brass internal sleeve (same family as 7113K459), yellow, for 12–10 AWG stranded Al/Cu, 3/8in screw (passes M10), 0.59in ring, tin-plated copper, 600V AC, UL/CSA. Whole pack costed (used only here). $16.25 / 25 (checked 2026-12-10)."),
    Part("dc-lug-6awg-5-16", "6 AWG compression lug, 5/16in hole — McMaster 6926K307", "electrical-distribution",
         "electrical", 3, "ea", 3.57, 3.57, "McMaster-Carr", part_no="6926K307", url="https://www.mcmaster.com/6926K307/", datasheet="eng-specs/6926K307_Tin-Plated Copper Compression Lug.pdf",
         spec="At the Blue Sea 5005 block of the 60A charge fuse: the MPPT line on the upper stud; the link to the contactor and the feed to the 5045 on the lower one. 5/16in-18 (M8) studs per eng-specs/5005.jpg. Straight single-crimp, 1 hole, 5/16in screw, 1.780 × 0.450in, blue stripe, tin-plated copper, UL/CSA — same family as the 1/4in 6926K75 busbar-end lugs. $3.57 ea (checked 2026-12-10)."),
    Part("dc-lug-4awg-no10", "4 AWG compression lug, #10 hole — McMaster 6926K309", "electrical-distribution",
         "electrical", 1, "ea", 3.49, 3.49, "McMaster-Carr", part_no="6926K309", url="https://www.mcmaster.com/6926K309/", datasheet="eng-specs/6926K309_Tin-Plated Copper Compression Lug.pdf",
         spec="5026 end of the 4 AWG (+) busbar → fuse-block jumper, on the Blue Sea 5026 #10-32 positive bus stud (Blue Sea 5026 spec). Straight single-crimp, 1 hole, #10 screw, 1.610 × 0.480in, gray stripe, tin-plated copper, UL — same family as the 1/4in 6926K51 busbar end. $3.49 (checked 2026-12-10)."),
    Part("dc-lug-6awg-no10", "6 AWG compression lug, #10 hole — McMaster 6926K306", "electrical-distribution",
         "electrical", 2, "ea", 3.31, 3.31, "McMaster-Carr", part_no="6926K306", url="https://www.mcmaster.com/6926K306/", datasheet="eng-specs/6926K306_Tin-Plated Copper Compression Lug.pdf",
         spec="5026 end of the 6 AWG (−) busbar → fuse-block negative link, on the Blue Sea 5026 #10-32 negative bus stud (Blue Sea 5026 spec); and the feed's end on the #10-32 stud of the battery-side fuse block (Blue Sea 5045). Straight single-crimp, 1 hole, #10 screw, 1.510 × 0.410in, blue stripe, tin-plated copper, UL/CSA — same family as the 1/4in 6926K75 busbar end. $3.31 (checked 2026-12-10)."),
    Part("dc-lug-6awg-3-8", "6 AWG compression lug, 3/8in hole", "electrical-distribution",
         "electrical", 1, "ea", 4.38, 6.20, "Platt", "Elliott Electric", part_no="CCL-6-38 (Ilsco)", url="https://www.platt.com/p/0758788/ilsco/compression-lug-1-hole-copper-6-awg-3-8-stud-size/783669031164/ilsccl638",
         spec="ORDER: tin-plated copper compression lug, 6 AWG, one 3/8in hole, tongue 1.8mm or thinner and at most 19mm from the hole to the barrel. The charge link's end on the contactor's battery stud, under the 2/0 lug. Alternate NSI L638, $6.20, Elliott Electric. $4.38 (checked 2026-12-26)."),
    Part("charge-cable-6awg-red", "6 AWG battery cable, red, tinned — by the foot", "electrical-distribution",
         "electrical", 8, "ft", 2.66, 2.84, "The Outdoor Warehouse", "Explosive Powersports", part_no="Ancor 1125-FT", url="https://www.explosivepowersports.com/ancor-red-6-awg-battery-cable-sold-by-the-foot-1125-ft",
         spec="ORDER: 6 AWG single conductor, stranded tinned copper, red PVC, 600V, 105°C, at most 8mm over the jacket (as drawn). MPPT + → 60A fuse 1.27m, fuse → contactor 0.20m, fuse → 5045 0.20m: 1.7m + ends. $2.84/ft (checked 2026-12-26)."),
    Part("charge-cable-6awg-black", "6 AWG battery cable, black, tinned — by the foot", "electrical-distribution",
         "electrical", 4, "ft", 2.66, 2.84, "The Outdoor Warehouse", "Explosive Powersports",
         spec="ORDER: as charge-cable-6awg-red, black. MPPT − → (−) busbar 0.40m, (−) busbar → 5026 negative stud 0.36m: 0.8m + ends. Price as the red one (checked 2026-12-26). SKU TO VERIFY."),
    Part("inverter-feed-8awg-red", "8 AWG battery wire, red, 10 ft — McMaster 6948K892", "electrical-distribution",
         "electrical", 1, "10 ft", 12.10, 12.10, "McMaster-Carr", part_no="6948K892", url="https://www.mcmaster.com/6948K892/",
         datasheet="eng-specs/6948K892_Battery Wire.pdf",
         spec="Cct-E inverter DC feed (+): (+) busbar +X stud → 5005 40A ANL → 6006 inverter disconnect → inverter +. 8 AWG meets Victron's 6 mm² recommendation for ≤1.5m (Inverter VE.Direct 120V manual; terminal ≤10 mm²). SAE J1128 PVC battery wire, 19/21 stranding, 57A @ 86°F, 0.22in OD, −40 to 190°F, 60V DC. $1.21/ft (checked 2026-12-10)."),
    Part("inverter-feed-8awg-black", "8 AWG battery wire, black, 10 ft — McMaster 6948K891", "electrical-distribution",
         "electrical", 1, "10 ft", 12.10, 12.10, "McMaster-Carr", part_no="6948K891", url="https://www.mcmaster.com/6948K891/",
         datasheet="eng-specs/6948K891_Battery Wire.pdf",
         spec="Cct-E inverter DC feed (−): (−) busbar → inverter −. Same wire as 6948K892 in black. $1.21/ft (checked 2026-12-10)."),
    Part("ring-term-8awg-1-4", "8 AWG ring terminal, 1/4in stud, nylon-insulated — McMaster 7113K444 (25-pack)", "electrical-distribution",
         "electrical", 1, "25-pack", 16.1, 16.1, "McMaster-Carr", part_no="7113K444", url="https://www.mcmaster.com/7113K444/", datasheet="eng-specs/7113K444_Tin-Plated Copper Ring Terminals.pdf",
         spec="Cct-E 8 AWG inverter leads at the (+) busbar +X stud (stacked on the 5026 jumper + charge line) and the (−) busbar stud — the two busbar ends of the inverter leads — 2 used. McMaster 7113K444: straight, nylon insulation (red), for 8 AWG stranded Al/Cu, 1/4in screw, tin-plated copper, 600V AC/DC, UL/CSA (no brass-sleeve option at 8 AWG). Whole pack costed (used only here). $16.10 / 25 (checked 2026-12-10)."),
    Part("ring-term-8awg-5-16", "8 AWG ring terminal, 5/16in stud, nylon-insulated — McMaster 7113K443 (25-pack)", "electrical-distribution",
         "electrical", 1, "25-pack", 17.63, 17.63, "McMaster-Carr", part_no="7113K443", url="https://www.mcmaster.com/7113K443/", datasheet="eng-specs/7113K443_Tin-Plated Copper Ring Terminals.pdf",
         spec="Cct-E 8 AWG inverter leads at the inverter 5005 40A ANL block's in + out studs (5/16in-18, eng-specs/5005.jpg) — 2 used. McMaster 7113K443: straight, nylon insulation (red), for 8 AWG stranded Al/Cu, 5/16in screw, tin-plated copper, 600V AC/DC, UL/CSA (no brass-sleeve option at 8 AWG). Whole pack costed (used only here). $17.63 / 25 (checked 2026-12-10)."),
    Part("ring-term-8awg-3-8", "8 AWG ring terminal, 3/8in stud, nylon-insulated — McMaster 7113K442 (25-pack)", "electrical-distribution",
         "electrical", 1, "25-pack", 18.23, 18.23, "McMaster-Carr", part_no="7113K442", url="https://www.mcmaster.com/7113K442/", datasheet="eng-specs/7113K442_Tin-Plated Copper Ring Terminals.pdf",
         spec="Cct-E 8 AWG inverter leads at the inverter 6006 disconnect's in + out M10 studs — 2 used. McMaster 7113K442: straight, nylon insulation (red), for 8 AWG stranded Al/Cu, 3/8in screw, tin-plated copper, 600V AC/DC, UL/CSA (no brass-sleeve option at 8 AWG). Whole pack costed (used only here). $18.23 / 25 (checked 2026-12-10)."),
    Part("ferrule-8awg", "8 AWG insulated wire ferrule, 0.71in pin — McMaster 7950K143 (10-pack)", "electrical-distribution",
         "electrical", 1, "10-pack", 7.92, 7.92, "McMaster-Carr", part_no="7950K143", url="https://www.mcmaster.com/7950K143/", datasheet="eng-specs/7950K143_Insulated Wire Ferrules.pdf",
         spec="The inverter end of the Cct-E 8 AWG + and − leads: the Victron Phoenix 12/375 GFCI DC input is a screw-clamp terminal (≤10 mm², Victron Inverter VE.Direct 120V manual), so the stranded lead takes a crimped ferrule, not a ring lug (the crimper has a ferrule die). McMaster 7950K143: single-wire, polypropylene-insulated (red), tin-plated copper, 0.71in pin, 600V AC/DC, UL/C-UL, DIN 46228-4. If the clamp turns out shallower than the 18mm pin, swap to 7950K51 (0.47in pin, 100-pack $22.41). $7.92 / 10 (checked 2026-12-10)."),
    Part("ibcf-bc-screws", "#12 × 3/4in 410 SS flanged hex-head drilling screw, #3 point (McMaster 90822A580) — bonding lug + Fan-A louver box + wall bracket + ceiling trunk → top side rail", "fasteners-hardware",
         "electrical", 20, "ea", 2 * 12.26 / 52, 2 * 12.26 / 52, "McMaster-Carr", part_no="90822A580", modeled_const='FASTENERS["90822A580"]', url="https://www.mcmaster.com/90822A580/",
         datasheet="eng-specs/90822A580_410 Stainless Steel Flanged Hex Head Drilling Screw.pdf",
         spec=f"20 used: 11 fix the 40×25 ceiling cable trunk to the near top side rail, through the trunk base (1.5mm PVC) at ~500mm centres into the rail's 3mm wall at mid-face (the tip ends in the tube's hollow; no hole through the wall or roof sheet; electrical Sheet 3 Detail A) + 1 fixes the bonding cable's container-end lug to the shell steel at a ground-to-bare-metal spot (#12 = 0.216in passes the lug's 1/4in hole) + 4 fix the Fan-A louver box frame's back flange to the wall crests from outside (3mm Al + 1.6mm crest, inside the #3 point's 0.187in; ventilation Sheet 4) + 4 fix the Fan-A duct's interior wall bracket, one per corner through Ø{_cut.SCREW_CLR:g} holes in its 5mm leg (ventilation Sheet 2). From the front-bar-cleat packs, 2 × 50 (52 used: ibc-frame 32 / electrical 20)."),
    Part("ep-backing-panel", "EP plywood set (18mm): backboard ~425×1,425mm + 2 side lips, fascia, MPPT and fan-converter cross-members, battery shelf, contactor block", "timber-ply",
         "electrical", 1, "cut from the shelf sheet", 0.0, 0.0, "shared (Plywood Cut Sheets)", part_no="302874373", url="https://www.homedepot.com/p/302874373",
         spec='18mm UV-coated white hardwood ply, all cut from the chem-shelf sheet (Plywood Cut Sheets, Sheet E): the ~425×1,425mm backboard, the two side lips (the shelf-side one 225mm deep, a splash wall beside the chem shelf), the fascia, the cross-members for the MPPT and for the fan converters, the pack-2 battery shelf and the 102 × 148mm block under the battery contactor. The backboard is the wall-mounted surface every EP '
              'component fixes to (MPPT on its forward sub-panel, battery bank, inverter, main + PV disconnects); '
              'the DC-distribution terminals (fuse block + busbars) sit in a small IP65 enclosure bolted to it. '
              'Add DIN rail + standoffs for the DIN gear. A backboard is finish-agnostic, so it is CUT FROM THE '
              'CHEM-SHELF UV-white sheet (shelf-phenolic-ply) — no separate sheet purchased (Plywood Cut Sheets, '
              'sheet E). The UV-coated face is already sealed/wipeable (better than the former SANDEPLY).'),
    Part("ip65-enclosure", "IP65 enclosure 290×190×140mm, stainless (fuse block + busbars, on the plywood)", "electrical-distribution",
         "electrical", 1, "ea", 24.99, 24.99, "Amazon", part_no="B08282SQPT", url="https://www.amazon.com/dp/B08282SQPT", datasheet="listing: Amazon B08282SQPT — 11.4 × 7.5 × 5.5in (290 × 190 × 140mm, mounted landscape); no spec sheet (owner, 2026-12-21)",
         spec='Gratury stainless-steel IP65 waterproof electrical box, 290×190×140mm, mounted wide on the plywood '
              'backboard (IP65_ENCL_*). Seals the DC-distribution terminals (Blue Sea 5026 fuse block + the +/- '
              'busbars + charge-line fuse) against splash/dust; one cable gland per cable, 9 in the floor and 12 in the top (cable-grommets); held to the backboard by 4× M6×25 into tee-nuts (panel-machine-screws, tnut-m6). Metal box: bond it '
              'to the main-panel ground. $24.99 firm (2026-11-24).'),
    # — Circuit wiring: tinned hook-up primary, per-gauge red+black 100ft spools (§7.3 conductor
    # schedule). 2026-07-30: retired the wiring-kit + tinned-marine-wire catch-alls → per-gauge
    # SKUs, ALL tinned hook-up (Waytek has no marine <14AWG anyway). The $110
    # catch-all budget is re-distributed by run length (cost-neutral); confirm each spool price at order.
    Part("wire-12awg-red", "12 AWG tinned hook-up wire, red — 100ft (ALL 12V DC distribution)", "electrical-distribution",
         "electrical", 2, "spool", 13, 13, "Waytek Wire", part_no="WRT12-2", url="https://www.waytekwire.com/product/wrt12-2-hook-up-wire-tinned-copper", datasheet="no sheet published",
         spec="Single rationalized distribution gauge — every load circuit is wired in 12 AWG for install simplicity (deliberately over-rated for the low-current ones): A/B fans, D safelight and F white-LED. The 120V lines are their own cable (ufb-cable-14-2). (Circuit E's 40A DC inverter feed is 8 AWG; battery main 2/0; MPPT charge 6 AWG; the portable exterior cooler cord stays SJOOW.) The pumps have their own 14 AWG cables (pump-cable-14-4, water-wire-14awg). ~28m red in the 3D model + ends → 2× 100ft spools (61m). Tinned copper UL-1015. WRT12-2 (red); confirm spool count at order."),
    Part("wire-12awg-blk", "12 AWG tinned hook-up wire, black — 100ft (ALL 12V DC distribution)", "electrical-distribution",
         "electrical", 2, "spool", 13, 13, "Waytek Wire", part_no="WRT12-0", url="https://www.waytekwire.com/product/wrt12-0-hook-up-wire-tinned-copper", datasheet="no sheet published",
         spec="Return/neutral for the single 12 AWG distribution gauge (see wire-12awg-red) — A/B/D/F returns + the contactor's ground. ~28m black → 2× 100ft spools. Tinned copper UL-1015. WRT12-0 (black); confirm spool count at order."),
    Part("battery-cable-2-0-red", "2/0 AWG battery wire, red, 10 ft — McMaster 6948K851", "electrical-distribution",
         "electrical", 1, "10 ft", 73.10, 73.10, "McMaster-Carr", part_no="6948K851", url="https://www.mcmaster.com/6948K851/",
         datasheet="eng-specs/6948K851_Battery Wire.pdf",
         spec="Bulk 2/0 battery wire (+), cut + crimped to length (the crimper handles 2/0). Runs from the 3D model: main fuse on the battery + post → contactor 463mm, contactor → main disconnect 752mm, main disconnect → (+) busbar 162mm (~1.4m). Lay it with no bend tighter than 78mm (5 × its diameter). SAE J1127 PVC, 133/20 stranding, 233A @ 86°F, 0.61in OD, −40 to 190°F, 60V DC. $7.31/ft (checked 2026-12-10)."),
    Part("battery-cable-2-0-black", "2/0 AWG battery wire, black, 10 ft — McMaster 6948K831", "electrical-distribution",
         "electrical", 1, "10 ft", 73.10, 73.10, "McMaster-Carr", part_no="6948K831", url="https://www.mcmaster.com/6948K831/",
         datasheet="eng-specs/6948K831_Battery Wire.pdf",
         spec="Bulk 2/0 battery wire (−): battery − → (−) busbar 1,069mm from the 3D model, cut + crimped. Same wire as 6948K851 in black. $7.31/ft (checked 2026-12-10)."),
    Part("dc-lug-2-0-5-16", "2/0 compression lug, 5/16in hole — McMaster 6926K325", "electrical-distribution",
         "electrical", 2, "ea", 7.91, 7.91, "McMaster-Carr", part_no="6926K325", url="https://www.mcmaster.com/6926K325/", datasheet="eng-specs/6926K325_Tin-Plated Copper Compression Lug.pdf",
         spec="Battery ends of the two 2/0 runs: on the main fuse's 5/16in stud (mrbf-holder), and on the battery − post (Renogy Mini, M8). Straight single-crimp, 1 hole, 5/16in screw, 2.060 × 0.810in, black stripe, tin-plated copper, UL/CSA — same family as the 1/4in 6926K324. $7.91 (checked 2026-12-10)."),
    Part("dc-lug-2-0-3-8", "2/0 compression lug, 3/8in hole — McMaster 6926K56", "electrical-distribution",
         "electrical", 4, "ea", 7.00, 7.00, "McMaster-Carr", part_no="6926K56", url="https://www.mcmaster.com/6926K56/", datasheet="eng-specs/6926K56_Tin-Plated Copper Compression Lug.pdf",
         spec="3/8in-stud ends of the + chain: contactor in and out (3/8in-16 studs, 30mm clear for the ring end: maker's instructions, eng-specs/7700_installation-instructions.pdf), main disconnect Blue Sea 6006 M10 (×2). Straight single-crimp, 1 hole, 3/8in screw, 2.110 × 0.810in, black stripe, tin-plated copper, UL/CSA. $7.00 (checked 2026-12-10)."),
    Part("pvc-trunking", "40×25mm PVC cable trunking, 5m", "electrical-distribution",
         "electrical", 2, "ea", 74.07, 74.07, "Amazon", "Home Depot (Wiremold)", part_no="B0DK6GMHGL",
         url="https://www.amazon.com/GenSDH-Raceway-Speaker-Concealer-Coffee-Width/dp/B0DK6GMHGL",
         spec="40mm PVC raceway + snap cover, 5 m channel ($74.07, B0DK6GMHGL) ×2: the 5.2 m ceiling trunk, its base screwed to the near top side rail's inner face (ibcf-bc-screws), + the 0.9 m wall riser trunk from the EP IP65 box (3D model 2026-12-21). Cheaper electrical-grade alt if cost matters: Legrand Wiremold NMW1 $13.57/5 ft (Home Depot)."),
    Part("corrugated-conduit", "10mm split corrugated wire loom, drop runs", "electrical-distribution",
         "electrical", 10, "m", 29.98 / 10, 29.98 / 10, "Amazon", part_no="B017L3GWIW",
         url="https://www.amazon.com/Split-Wire-Loom-Tubing-Polyethylene/dp/B017L3GWIW",
         spec="Electriduct 3/8\" (10mm ID) pre-slit PE convoluted loom — $14.99/20 ft roll ($2.46/m); buy 2× 20 ft for the ~10 m of drop runs and the 0.5m over the unfused charge link and feed at the contactor. Whole rolls costed: 2× 20 ft roll = $29.98 (2026-12-11 pack audit)."),
    Part("conduit-support-clips", "Cushioned (EPDM) loop clamp, zinc-plated steel, 1/2in ID, 17/64in hole — cable P-clips (25-pack)", "fasteners-hardware",
         "electrical", 3, "25-pack", 8.75, 17.50, "McMaster-Carr", supplier_alt="Grainger",
         spec="67 cable P-clips (3D model 2026-12-30) on the out-of-trunk runs: on the bare wall sheet 13 (Fan B wall drop 4, the Cct-E AC line 2, the shore AC line 1, the solar cables 4, the pull-switch loop up the wall 2), on the power panel's face plate 2 (solar +, E-stop link), on the roof 9 (Fan A cross 3, Cct-C feed corridor traverse 3, Cct-F corridor-light drop 3), on 18mm ply 43 (electrical panel 28, skid ply 4, corridor panel 11). Horizontal wall runs are clipped at every corrugation inner flat (278mm, inside the 450mm ABYC E-11 support spacing). FIXING: on ply a #14 × 3/4in screw (pclip-screws); on the wall or roof sheet over a CD-welded M5 stud with a serrated flange nut (cd-weld-stud-m5, cd-stud-nut-m5) — no hole through the sheet. SPEC: cushioned loop clamp, zinc-plated steel band, EPDM cushion, 1/2in (12.7mm) ID for one 12 AWG duplex in 3/8in loom (or a bare 10-12 AWG cable), 1/2in band, mounting hole 17/64in (6.7mm, ≥ Ø5.5 for the M5 stud), -40 to 250°F. SKU TO VERIFY (McMaster cushioned loop clamp family, zinc, 1/2in ID). Fallback: the plumbing clips' McMaster 3225T family (3225T27 is 304 SS / EPDM, 7/8in ID) in its 1/2in ID size, 304 SS instead of zinc. 3 × 25 = 75 (8 spare). Est. $0.35-0.70 ea.",
         note="2026-12-21: re-specced from HD 100172548 (a 1/2in EMT one-hole strap, owner-checked — wrong fit) to a cushioned zinc loop clamp; the 11 ceiling-trunk saddle straps and 6 riser saddles dropped (the trunk screws to the top side rail, the riser through its base); count 64 → 47 from the 3D model (2 duplicate Cct-F drop clips removed; the 2 Cct-E AC clips that floated 74mm off the wall moved with the line onto the wall)"),
    Part("cd-weld-stud-m5", "M5 × 16 capacitor-discharge weld stud, ISO 13918 type PT, copper-plated mild steel (100-pack)", "fasteners-hardware",
         "electrical", 1, "100-pack", 15, 30, "Stud-welding supplier", supplier_alt="Amazon",
         spec="45 used (3D model 2026-12-30): 21 in the first layers of the pipe-clip blocks on the bare wall (one each on 7, two each on the TAP-01 and BV-05 risers' 7; support-detail Sheet 2, Detail D), one under each cable P-clip on the bare pinhole-wall sheet and the power panel's face plate (15) and the roof sheet (9). CD-welded to an inner flat (wall) or roof flat — seconds per stud, minimal marking on the reverse of 1.6-2mm sheet; no hole through the sheet, so no light or water leak. M5 × 16mm: the clip tab (~1mm) + flange nut (5mm) + 4mm proud. ISO 13918 type PT (CD stud with ignition tip), low-carbon steel, copper-plated. Weld before the interior black coat; touch up the outside paint. SKU TO VERIFY (stud-welding supplier, e.g. a 100-pack listing); spare studs for weld tests on scrap. Est. $15-30 / 100.",
         dims="M5 × 16mm, flange Ø6.5", modeled_const="CD_STUD_M5_D, CD_STUD_M5_L"),
    Part("cd-weld-stud-m5-long", "M5 × 40 capacitor-discharge weld stud, ISO 13918 type PT, copper-plated mild steel (pack) — wall riser trunk", "fasteners-hardware",
         "electrical", 1, "pack", 8, 16, "Stud-welding supplier", supplier_alt="Amazon",
         spec="2 used: the wall riser's fixings above the EP backboard. The riser stands over a hollow of the wall, so each stud is welded to the bottom of the hollow, through a 28mm acetal sleeve (cut from the fp-axle-spacer tube) and the trunk's base; the flange nut (cd-stud-nut-m5) goes on inside. 28.4mm hollow + 1.5mm base + 5mm nut leaves 5mm. M5 × 0.8, 40mm under the flange, the same kind and welder as cd-weld-stud-m5. Measure the hollow before ordering (Build Checkpoints §3.1). SKU TO VERIFY (the smallest pack offered); est. $8-16.",
         dims="M5 × 40mm, flange Ø6.5", modeled_const="CD_STUD_M5_D, CD_STUD_M5_LONG_L"),
    Part("cd-stud-nut-m5", "M5×0.8 serrated flange nut (coarse, to the M5×0.8 CD studs), zinc-plated steel (100-pack) — CD studs", "fasteners-hardware",
         "electrical", 1, "100-pack", 6.50, 6.50, "McMaster-Carr", part_no="96194A202", url="https://www.mcmaster.com/96194A202/", datasheet="eng-specs/96194A202_Medium-Strength Steel Serrated Flange Nut.pdf",
         spec="47 used: one per M5 CD weld stud (cd-weld-stud-m5) over the P-clip tab, sunk in a pipe-clip block or inside the riser base. M5 × 0.8, ISO 4161 serrated flange (Ø11.8 flange, 5mm high), zinc-plated steel — the serrations lock it on a stud with no washer. McMaster 96194A202 medium-strength steel (Ø11.80 flange, 8mm AF, 5.00mm high — datasheet), $6.50 / 100 (checked 2026-12-22).",
         modeled_const="CD_NUT_M5_FLANGE_D, CD_NUT_M5_H", note="2026-12-22: sourced 96194A202 $6.50/100"),
    Part("cd-weld-stud-m4", "M4 × 12 capacitor-discharge weld stud, ISO 13918 type PT, copper-plated mild steel (pack) — pull-switch boxes", "fasteners-hardware",
         "electrical", 1, "pack", 10, 20, "Stud-welding supplier", supplier_alt="Amazon",
         spec="4 used: 2 per 6515N11 pull-switch box, one through each ear's Ø4.6 (0.18in) hole, CD-welded to a roof flat — a permanent fixing for a box whose cord is tugged, with no hole through the roof. M4 × 12mm: the 6mm ear + washer + nut, 2mm proud. Same welder and day as the M5 studs. SKU TO VERIFY (the smallest pack offered). Est. $10-20.",
         modeled_const="CD_STUD_M4_D, CD_STUD_M4_L"),
    Part("cd-stud-nut-m4", "M4×0.7 hex nut, ISO 4032, zinc-plated steel, 100-pack — pull-switch box CD studs", "fasteners-hardware",
         "electrical", 1, "100-pack", 3.39, 3.39, "McMaster-Carr", part_no="90591A255", url="https://www.mcmaster.com/90591A255/", datasheet="eng-specs/90591A255_Zinc-Plated Steel Hex Nut.pdf",
         spec="4 used: an ISO 4032 M4 × 0.7 hex nut (7mm AF, 3.2mm) over an M4 flat washer (cd-stud-washer-m4) under each pull-switch box ear on its CD stud (cd-weld-stud-m4). Zinc-plated steel (the film-plane M4 hardware is stainless). McMaster 90591A255 (7.00mm AF × 3.20mm — datasheet), $3.39 / 100 (checked 2026-12-22).",
         modeled_const="CD_STUD_M4_NUT_AF", note="2026-12-22: sourced 90591A255 $3.39/100. 2026-12-22: split — one orderable item per row: the M4 washer moved to cd-stud-washer-m4"),
    Part("cd-stud-washer-m4", "M4 flat washer, ISO 7089, zinc-plated steel, Ø9 × 0.8mm, 100-pack — pull-switch box CD studs + fan-duct screws", "fasteners-hardware",
         "electrical", 1, "100-pack", 3.13, 3.13, "McMaster-Carr", part_no="91166A230", url="https://www.mcmaster.com/91166A230/", datasheet="eng-specs/91166A230_Zinc-Plated Steel General Purpose Washer.pdf",
         spec="68 used: 64 under the 16 fan-duct screws, 4 each (fan-screw-m4x8), and 4 at the pull-switch boxes: an ISO 7089 M4 flat washer (Ø9 × 0.8mm) under each pull-switch box ear, below the cd-stud-nut-m4 nut on its CD stud. Zinc-plated steel. McMaster 91166A230 (Ø9, 4.3mm ID, 0.7–0.9mm thick — datasheet), $3.13 / 100 (checked 2026-12-22).",
         modeled_const="CD_STUD_M4_WASHER_D", note="2026-12-22: sourced 91166A230 $3.13/100. 2026-12-22: split — one orderable item per row: split from cd-stud-nut-m4"),
    Part("cd-stud-welder-rental", "Capacitor-discharge stud welder, M3-M8 — 1-day rental", "tools-safety",
         "electrical", 1, "day", 60, 120, "Tool / welding-supply hire",
         spec="One day: the 26 M5, 4 M4 and 18 M6 CD studs on the pinhole-wall and roof sheet, plus test studs on scrap sheet to set the charge. Hot work: done before the interior black coat, sheet cleaned to bare metal at each stud; touch up the exterior paint over each weld. Rental est. $60-120/day — confirm locally."),
    Part("wire-label-kit", "Brady M210 wire label printer kit", "electrical-distribution",
         "electrical", 1, "ea", 194, 194, "Amazon", "DigiKey", part_no="M210-KIT",
         spec="Also prints the label beside each E-stop: battery fire: switch 2 off and shore cord out.",
         url="https://www.digikey.com/en/products/detail/brady-corporation/M210-KIT/16643735"),
    Part("led-strip", "HitLights 12V COB LED strip 4000K, 16.4ft reel (Circuit F, ×2)", "electrical-distribution",
         "electrical", 2, "reel", 37.28, 42.28, "HitLights", part_no="L2712V-40D3-1630-U",
         url="https://hitlights.com/products/premium-12v-cob-led-strip-light-single-color-ul-listed-16-4ft-ip-20-white-pcb",
         spec=f"12V DC COB LED strip, 4000K neutral, 16.4ft reel — 426 lm/ft, 4.2 W/ft, CRI 90+, dimmable, cuttable. Circuit F white work lighting = {len(WHITE_LED_TRAY_X) + len(WHITE_LED_CORR_YD)} ceiling runs: {len(WHITE_LED_TRAY_X)}× {WHITE_LED_TRAY_L:,}mm over the tray (X={'/'.join(str(x) for x in WHITE_LED_TRAY_X)}, parallel to the drum-side red safelights) + {len(WHITE_LED_CORR_YD)}× {WHITE_LED_CORR_L:,}mm along the IBC/plumbing corridor, one each side of the 270mm aisle so the plumbing panel is lit from both sides (~{WHITE_LED_RUN_M:.1f}m total → ~{WHITE_LIGHT_LM:,} lm → ~{WHITE_LIGHT_LUX} lux maintained work-plane avg: lumens/area × CU≈0.55 × LLF≈0.80, the matte-black interior adding no inter-reflected gain — inside the 250–300 lux target; ~{WHITE_LIGHT_W}W/{WHITE_LIGHT_W / 12:.1f}A). 2 reels cover the runs (~{WHITE_LED_RUN_M / 0.3048:.0f} ft of 32.8). Circuit F fed in 12 AWG on a 15A fuse — a 10A/14 AWG feed would sit at its 8A continuous limit. PRIMARY: L2712V-40D3-1630-U premium UL-listed white PCB $42.28; cheaper alt L0512V-403-1630-U-BLK standard black PCB $37.28 (both 4000K, confirmed 2026-07-30). Mounts in led-channel; COB = even, hot-spot-free; dimmable."),
    Part("led-channel", "LED Profiles 981 slimline channel + diffuser, 8 ft (×6)", "electrical-distribution",
         "electrical", 6, "8ft length", 27.00, 27.00, "LED Profiles", part_no="981ASL", modeled_const="LED_CH_W/LED_CH_H", url="https://ledprofiles.com/collections/all-led-channels/products/slimline-ultra-low-profile-led-channel-981-series",
         spec="Alberko/LED Profiles 981ASL Ultra-Low-Profile aluminum LED channel (6063-T5 clear-anodized, 14.9×6.86mm) with snap-in FROSTED diffuser (D34) — houses BOTH the Circuit-F white strips AND the Circuit-D red COB safelights (8mm strips fit the ≤12.70mm slot; the diffuser disperses the COB for an even wash). 6× 8 ft (2.44m) sticks: one per tray run (2 white ~2.16m + 3 red safelight ~1.67m) + one cut in two for the 2 corridor runs (~1.16m each). $27.00 ea ($25.65 @5+). Each pack is complete: the 94in channel, the 94in frosted cover/lens, 2 end caps and 3 mounting brackets (confirmed 2026-12-22).",
         datasheet="eng-specs/Spec_Sheet_981_Series_NEW_A.pdf"),
    Part("led-connectors", "Solderless clamp-on LED strip → pigtail connector, 8mm single-color, 22 AWG", "electrical-distribution",
         "electrical", 8, "ea", 1.49, 1.49, "Super Bright LEDs", url="https://www.superbrightleds.com/", datasheet="listing: Super Bright LEDs 8mm single-color strip-to-wire connector (part no. to confirm)",
         spec="~8 solderless clamp-on strip->pigtail connectors (8mm single-color strip, 22 AWG), $1.49 ea — Circuit-F white + Circuit-D red runs. Part number to confirm at order (firm price 2026-07-31).",
         note="2026-12-22: split — one orderable item per row: the dimmers moved to led-dimmer"),
    Part("led-dimmer", "12/24V PWM single-color LED dimmer — Super Bright LEDs LDK-8A", "electrical-distribution",
         "electrical", 2, "ea", 9.99, 9.99, "Super Bright LEDs", part_no="LDK-8A",
         url="https://www.superbrightleds.com/ldk-8a-12-24-volt-dc-single-color-led-dimmer", datasheet="eng-specs/LDK-8A 12-24 Volt DC Single Color LED Dimmer Switch - Single Color LED Dimming Switch _ Super Bright LEDs.pdf",
         spec="2 used — Circuit-F white + Circuit-D red, both dimmable. $9.99 ea (firm 2026-07-31).",
         note="2026-12-22: split — one orderable item per row: split from led-connectors"),
    Part("safelight-strip", "SBL COB 12V red LED safelight strip, 5m reel (Circuit D)", "electrical-distribution",
         "electrical", 1, "reel", 89.99, 89.99, "Super Bright LEDs", part_no="STN-B-BRED-O12A-08F5M-12V",
         url="https://www.superbrightleds.com/led-strips-and-bars/5m-rgb-single-color-cob-led-strip-light-cob-series-led-tape-light-ip20-24v-red-green-blue+color-red+volts-12~vdc",
         spec="Super Bright LEDs Even-Glow COB 12V red (620nm), 5m reel — 2.4 W/ft (7.87 W/m), 40W/reel (39W = 16.4ft × 2.4 W/ft, `SAFELIGHT_W`), 3.3A, 8mm wide, cuttable every 25mm, PWM-dimmable, IP20 (dry — ceiling, away from splash), UL-2108 (cut sheet COB2-IP20-Color-5m). Circuit-D safelight: 3 ceiling runs (X=520/2270/4170) cut from ONE reel → ~1,667mm each (5m total, ~39W). Red is cyanotype-safe (UV/blue only). In 981 channels + frosted diffuser (disperses the COB, matching the white). Circuit D stays 5A/12AWG — 39W=3.3A splits across 3 branches, no wire bump. $89.99 firm (2026-07-30). NOTE: the 3D models still show the reds at their nominal ~2.16m coverage; they're cut to ~1.67m to fit the one reel.",
         datasheet="eng-specs/COB2-IP20-Color-5m_Cut_Sheet_BV.pdf"),
    Part("pullcord-switch", "Pull-chain ceiling switch — McMaster 6969N11 (one per lighting relay coil)", "electrical-distribution",
         "electrical", 2, "ea", 9.64, 9.64, "McMaster-Carr", part_no="6969N11", url="https://www.mcmaster.com/6969N11/",
         spec="McMaster 6969N11 pull-chain switch (eng-specs/6969N11_Pull Chain Switch.pdf): 0.88in body, 1.38in incl. the threaded neck, 3× 18 AWG 6in leads, 2in chain, 6A @ 125V AC. One per circuit (D safelight, F white): each switches only its relay coil (~0.155A at 12V DC), so the AC-only rating is not a constraint. Mounted in its own 6515N11 box, neck through a hole drilled in the cover (drill to the switch's nut). $9.64 (checked 2026-12-09).",
         datasheet="eng-specs/6969N11_Pull Chain Switch.pdf", modeled_const="MSW_BOX_W/MSW_BOX_H/MSW_BOX_D (drawn as its 6515N11 box)"),
    Part("relay-12v-iso", "Lighting relay — McMaster 9672K112 (12V, 40A SPST-NO, tab mount, partial surge suppression)", "electrical-distribution",
         "electrical", 2, "ea", 13.86, 13.86, "McMaster-Carr", part_no="9672K112", modeled_const="RELAY_MOD_W/RELAY_MOD_D/RELAY_MOD_H", url="https://www.mcmaster.com/9672K112/",
         spec="McMaster 9672K112 ISO vehicle relay (eng-specs/9672K112_High-Starting-Current Vehicle Relay.pdf): 12V coil 155mA, 40A @ 12V DC NO, partial surge suppression (turn-off spike clamped to 100V), 1.02 × 1.02 × 0.94in with a screw-mount tab. One per lighting circuit (D, F), plugged into its socket and screwed by its one tab (0.47in wide, Ø0.23in hole, 0.79in past the body end opposite the pins) to the front face of the EP's MPPT cross-member beside the MPPT, sockets down: one #6 × 5/8in rounded-head screw (panel-apron-latch-screws) with an M5 washer under the head, 5 M5 washers packing the tab out to the socket face (spray-cheek-hardware-m5-washer). Fuse output → 30, 87 → the lights, 86 → 30, 85 → its pull switch → negative bus. $13.86 (checked 2026-12-09).",
         datasheet="eng-specs/9672K112_High-Starting-Current Vehicle Relay.pdf"),
    Part("relay-socket", "Relay socket with 5 wire leads — McMaster 8228K14", "electrical-distribution",
         "electrical", 2, "ea", 12.71, 12.71, "McMaster-Carr", part_no="8228K14", modeled_const="RELAY_MOD_W/RELAY_MOD_D/RELAY_MOD_H", url="https://www.mcmaster.com/8228K14/",
         spec="McMaster 8228K14 socket for 0.25in quick-disconnect relays (eng-specs/8228K14_Socket with 5 Wire Leads...pdf): 1.30 × 1.41 × 1.42in, 12in wire leads — one per 9672K112 relay, no crimping on the relay side. $12.71 (checked 2026-12-09).",
         datasheet="eng-specs/8228K14_Socket with 5 Wire Leads for High-Starting-Current Vehicle Relay.pdf"),
    Part("pullswitch-box", "Pull-switch box — McMaster 6515N11", "electrical-distribution",
         "electrical", 2, "ea", 14.77, 14.77, "McMaster-Carr", part_no="6515N11", modeled_const="MSW_BOX_W/MSW_BOX_H/MSW_BOX_D", url="https://www.mcmaster.com/6515N11/",
         spec="McMaster 6515N11 machine-mount submersible enclosure (eng-specs/6515N11...pdf), one per pull switch, held by its two ears (Ø0.18in holes) on CD-welded M4 studs on a roof flat (cd-weld-stud-m4, washer + nut under each ear), cover down: the 6969N11 neck through a hole drilled in the cover (chain hangs straight), 69915K47 PG-7 cord grips for the loop cable (D box outer side) and the F jumper (room-side faces). Inside 1.58 × 1.50 × 1.16in takes the switch body (0.88in, 0.79in deep) with the neck through the cover.",
         datasheet="eng-specs/6515N11_Machine-Mount Submersible Enclosure.pdf"),
    Part("pullswitch-glands", "PG-7 cord grip — McMaster 69915K47 (pull-switch boxes)", "electrical-distribution",
         "electrical", 3, "ea", 3.79, 3.79, "McMaster-Carr", part_no="69915K47", modeled_const="CORD_GRIP_D/CORD_GRIP_L", url="https://www.mcmaster.com/69915K47/",
         spec="McMaster 69915K47 nylon PG-7 cord grip (eng-specs/69915K47_Plastic Submersible Cord Grip.pdf): cord OD 0.12–0.26in (3–6.6mm), IP68 / IP69K / NEMA 4X, 19mm hex, 21mm long, 0.49in thread — 12.5–13mm hole. 3 per pair of switch boxes: the loop cable into the D box's outer side, and the F jumper out of the D box / into the F box on their room-side faces. $3.79 (checked 2026-12-09).",
         datasheet="eng-specs/69915K47_Plastic Submersible Cord Grip.pdf"),
    Part("switch-loop-cable", "18/4 AWG CMP alarm cable, 50 ft — Syston 5703-50WH (relay coils ↔ pull switches)", "electrical-distribution",
         "electrical", 1, "50 ft roll", 10, 20, "Zoro", "Home Depot", part_no="5703-50WH", url="https://www.zoro.com/syston-cable-technology-184-fire-alarm-security-cable-100-stranded-copper-plenum-cmp-unshielded-low-voltage-use-50-ft-5703-50wh/i/G121723021/", spec="Syston 5703-50WH 18/4 unshielded stranded, CMP-rated (covers CL2/CL3R), 50ft, OD 0.197in (5.0mm) per the Zoro listing. Price to confirm at order. One thin 4-conductor 18 AWG CL2 cable (5–6mm OD, inside the 69915K47 grip range) carries both relay-coil loops from the EP IP65 enclosure up the wall (X2100) and along the ceiling trunk's floor into the D switch box (~2.2m); the short jumper that carries F's loop on to the F box is cut from the same roll — 2 of its 4 conductors, the spare pair folded back and taped at both ends. CMP covers the jumper's CL2 duty and the 5.0mm OD sits inside the 69915K47 grip, so one roll covers both. ~1.3m of it runs from the fan switches in the EP fascia to the two fan converters: two conductors per switch.",
         note="2026-12-22: the D → F jumper is cut from this roll (separate 18/2 roll dropped)"),
    Part("ground-stake", 'Copper-bonded ground rod, 5/8" × 8ft — ERICO 615880UPC', "electrical-distribution",
         "electrical", 1, "ea", 22.78, 22.78, "Home Depot", part_no="615880UPC",
         url="https://www.homedepot.com/p/ERICO-5-8-in-x-8-ft-Copper-Ground-Rod-615880UPC/202195738", datasheet="no sheet published", spec="ERICO 615880UPC 5/8\"×8ft copper-bonded rod, $22.78; its clamp is ground-rod-clamp.",
         note="2026-12-22: split — one orderable item per row: the acorn clamp moved to ground-rod-clamp"),
    Part("ground-rod-clamp", 'Bronze acorn ground-rod clamp, 5/8" — GOEC5/8LDB', "electrical-distribution",
         "electrical", 1, "ea", 3.78, 3.78, "Home Depot", part_no="GOEC5/8LDB", url="https://www.homedepot.com/s/GOEC5%2F8LDB", datasheet="no sheet published",
         spec="Clamps the grounding conductor to the ground-stake rod. $3.78.",
         note="2026-12-22: split — one orderable item per row: split from ground-stake"),
    Part("ground-wire-4awg", "4 AWG ground wire, green/yellow, 20ft", "electrical-distribution",
         "electrical", 1, "lot", 52, 52, "AutomationDirect", part_no="MTW4GYL-1",
         url="https://www.automationdirect.com/adc/shopping/catalog/bulk_wire_-a-_cable/single_conductor_wire_-a-_cable/mtw4gyl-1", datasheet="eng-specs/afmtwcable.pdf",
         spec="20ft AutomationDirect MTW4GYL-1 (4 AWG MTW, green/yellow) — the main panel -> 8ft ground stake earth conductor (§7.6, ~3m used) + ring-lug terminal; ~0.4m of the spare makes up the equipotential bonding cable (bonding-lug). $52 firm (2026-07-31, 20ft min buy)."),

    # ═══ container (§1) — mirrors costing.CONTAINER → exact $2,300–$4,300 ═══
    Part("container-20ft", "20 ft ISO container — CW (cargo-worthy) grade", "container",
         "container", 1, "ea", 2000, 3500, "containermgt.com", "local depot"),
    Part("container-delivery", "Delivery — short haul (<50 miles), tilt-bed", "fabrication-labor",
         "container", 1, "job", 300, 800, "Commercial tilt-bed hire"),

    # ═══ interior (§2) — mirrors costing.INTERIOR → exact $950–$1,350 ═══
    Part("interior-paint", "Interior matte-black paint", "adhesives-finishes",
         "interior", 5, "gal", 24.98, 24.98, "Home Depot", part_no="PR31301", url="https://www.homedepot.com/p/316173659", spec="BEHR PRO Jet Black Dead Flat interior (ECC-10-2), ~400 sq ft/gal. 5 gal = 2 coats over the ~53 m² interior blackout + film wall + margin — re-count coverage at paint-out."),
    # image-plane-backing RETIRED 2026-07-22 — the same ACM backing as film 'dibond-acm-film'
    # (bonded to the moveable film-plane frame); the old fixed-wall backing line was a double-count.
    # interior-ventilation RETIRED 2026-10-02 — a vestigial $80–130 placeholder that double-counted
    # the darkroom ventilation. The real hardware is fully itemized in the 'ventilation' system
    # (axial-fan-150 ×2 = Fan A + Fan B, baffle-metal-fan, baffle-metal-cooler, cooler + ducting),
    # and that cross-flow also serves operator comfort / fresh-air exchange — no separate interior vent.
    # Personnel-door hardware, itemized 2026-07-27 from the $50–100 "Door & access upgrades" lot:
    Part("misc-conversion-hw", "Misc. conversion hardware (contingency buffer)", "fasteners-hardware",
         "interior", 1, "lot", 80, 130, "Home Depot", spec="Deliberate contingency allowance for unforeseen conversion hardware — NOT itemized by design. Draw down as real needs surface during build."),

    # ═══ optics (§3) — the pinhole-WALL interface (mirrors costing.OPTICS). The pinhole ELEMENT,
    # retaining ring and mount bolts moved to the "front-board" disc-holder system; the standard Ø600
    # pinhole/lens plate + its 8× M12 hardware is retired. What remains is the container-wall interface:
    # the flat wall-frame adapter the disc holder bolts to, and a dark slide over the aperture. ═══
    Part("wall-frame-adapter", "Wall-frame adapter plate stock — A36 plate 1/4 × 14 × 14in", "steel-structural",
         "optics", 1, "ea", 51.31, 120, "Online Metals", "Metal Supermarkets", part_no="mp-00064672", url="https://www.onlinemetals.com/en/buy/carbon-steel/1-4-inch-carbon-steel-square-shape-blank-a36/pid/mp-00064672", modeled_const="PDH_ADAPT_OD/PDH_ADAPT_T", datasheet="none published: Online Metals mp-00064672 listing (A36 square blank, 1/4 × 14 × 14in)",
         dims=f"ORDER: A36 HR plate 1/4 × 14 × 14in. CUT: Ø13-3/8in disc (Ø{PDH_ADAPT_OD}mm), waterjet/plasma", spec=f"Ø{PDH_ADAPT_OD} × 1/4in (6.35mm) A36 flat steel adapter — cut (waterjet/plasma) from a 1/4 × 14 × 14in A36 plate — welded to the inner flat of the corrugated pinhole wall (long side wall) with the shutter's pipe on its back; 4× M6 tapped @ Ø150 (matches the disc holder) + Ø120 aperture (clears the pinhole's widest ray); sits over a Ø{PDH_WALL_APT} aperture cut through the corrugation. Pinhole disc holder Sheet 5.",
         note="Price band: a search listing of the 14 × 14in blank at Online Metals ($51.31, 2026-12-29) to an estimate for a local cut. 2026-12-29: 10 × 10 → 14 × 14in, the adapter grew from Ø240 to Ø340 for the shutter's pipe"),
    Part("wall-frame-adapter-fab", f"Wall-frame adapter — cut Ø{PDH_ADAPT_OD}, tap 4× M6, weld to the wall", "steel-structural",
         "optics", 1, "lot", 20, 40, "Local fab", spec=f"Cut the Ø{PDH_ADAPT_OD} disc + Ø120 aperture from wall-frame-adapter (waterjet / plasma), tap 4× M6 @ Ø150, and weld it to the pinhole wall's inner flat over the Ø{PDH_WALL_APT} corrugation cut (pinhole disc holder Sheet 5), on site at construction step 3.10; the welder brings welding blankets. Est. $20–40 (the shutter's cutting and welding are shutter-fab).",
         note="2026-12-22: split from wall-frame-adapter (stock now firm)"),
    Part("shutter-pipe", "Pinhole shutter pipe — 10in Schedule 10 steel pipe, short offcut", "steel-structural",
         "optics", 1, "ea", 30, 80, "Local steel yard", "Speedy Metals", modeled_const="PSH_PIPE_OD/PSH_PIPE_T/PSH_PIPE_L",
         dims=f"ORDER: 10in Sch 10 plain (black) steel pipe, Ø10.75 × 0.165in wall, 2in or longer. CUT: 1 × {PSH_PIPE_L}mm, or the fold depth measured on the container",
         spec=f"Ø{PSH_PIPE_OD} × {PSH_PIPE_T}mm pipe through the pinhole wall: welded square to the adapter's back, all round the Ø{PDH_WALL_APT} wall cut, and to the shutter's frame outside (pinhole disc holder Sheets 6, 7). Plain steel, not galvanized: it is welded. Ask a steel yard or a fire-sprinkler shop for an offcut; est. $30–80. Schedule 40 (10.02in bore) also serves, and Speedy Metals cuts it to length; so does a ring rolled from flat bar with a bore of 254mm or more. A smaller bore shades the picture.",
         note="2026-12-29: new — the shutter's pipe, in place of two closure strips"),
    Part("shutter-sheet", "Pinhole shutter frame — 16ga cold-rolled steel sheet, 24 × 36in", "steel-structural",
         "optics", 1, "ea", 25, 60, "Online Metals", "Metal Supermarkets", part_no="12782", url="https://www.onlinemetals.com/en/buy/carbon-steel/16-ga-0-0598-carbon-steel-sheet-a1008-cold-roll/pid/12782", modeled_const="PSH_SHEET_T/PSH_FRAME_W/PSH_FRAME_H", datasheet="none published: Online Metals #12782 listing (A1008 cold-rolled sheet, 16ga, 0.0598in)",
         dims=f"ORDER: A1008 CR steel sheet 16ga (0.0598in) × 24 × 36in. CUT: 2 × {PSH_FRAME_W:.0f} × {PSH_FRAME_H:.0f}mm (14-1/4 × 14in)",
         spec=f"Back sheet (Ø{PSH_BACK_D} hole, and Ø{PSH_NUT_HOLE} above it for the transport screw's nut) and front sheet (Ø{PSH_OPEN_D} hole, and Ø{PSH_HEAD_HOLE} for the screw's head) of the frame that holds the dark slide on the outside of the pinhole wall (pinhole disc holder Sheet 7). The pair does not fit a 24 × 24in sheet. Est. $25–60.",
         note="2026-12-29: new"),
    Part("shutter-spacer", "Pinhole shutter frame spacers — 1/8 × 3/4in steel flat bar, 4 ft", "steel-structural",
         "optics", 1, "4 ft bar", 9, 18, "Metals Depot", "Metal Supermarkets", modeled_const="PSH_GROOVE/PSH_SPACER_W",
         dims=f"ORDER: A36 HR flat bar 1/8 × 3/4in × 4 ft. CUT: 2 × {PSH_FRAME_H:.0f}mm + 1 × {PSH_SLOT_W - 2 * PSH_DRAIN:.0f}mm",
         spec="Between the frame's two sheets, on three sides: they make the groove the slide runs in, and the bottom one is its stop (pinhole disc holder Sheet 7). Est. $9–18.",
         note="2026-12-29: new"),
    Part("shutter-slide", "Pinhole dark slide — 5052-H32 aluminum sheet, 0.080 × 24 × 24in", "aluminum",
         "optics", 1, "ea", 50, 81, "Speedy Metals", "Online Metals", url="https://speedymetals.com/p-1940-008-5052-h32-aluminum-sheet.aspx", modeled_const="PSH_SLIDE_T/PSH_SLIDE_W/PSH_SLIDE_H",
         dims=f"ORDER: 5052-H32 Al sheet 0.080 × 24 × 24in (16 × 16in is enough). CUT: 1 × {PSH_SLIDE_W} × {PSH_SLIDE_H:.0f}mm (12-11/16 × 15-5/8in)",
         spec=f"The plate that covers the pinhole from outside: {PSH_SLIDE_W} × {PSH_SLIDE_H:.0f} × {PSH_SLIDE_T}mm, corners R{PSH_SLIDE_R}, a {PSH_HAND_W} × {PSH_HAND_H}mm hand slot, matte black both sides (pinhole disc holder Sheet 7). Lifts right out to expose. Est. $50–81: twice Speedy Metals' $25.41 for 12 × 24in, to $80.85 for a 24 × 36in sheet at Zoro (search listings 2026-12-29; no price found for this size).",
         note="2026-12-29: replaces the aperture dark slide / cap placeholder ($15–30, no size)"),
    Part("shutter-felt", "Black synthetic felt, 1/16 × 18 × 18in, adhesive-backed — behind the dark slide", "seals-gaskets",
         "optics", 1, "ea", 12, 30, "McMaster-Carr", "Zoro", modeled_const="PSH_FELT_T",
         dims=f"1/16in ({PSH_FELT_T}mm) × 18 × 18in. CUT: 1 × {PSH_SLIDE_W} × {PSH_FRAME_Z1 - PSH_SLIDE_Z0:.0f}mm with a Ø{PSH_OPEN_D} hole",
         spec=f"Light seal between the dark slide and its frame's back sheet, squeezed from {PSH_FELT_T} to {PSH_FELT_SET}mm (pinhole disc holder Sheets 6, 7). Must be black, polyester or acrylic (wool holds water), rated for outdoors, peel-and-stick. No one listing found yet that has all four; else plain felt with a sheet of outdoor transfer adhesive. SKU pending; est. $12–30.",
         note="2026-12-29: new"),
    Part("shutter-weld-nut", "M5×0.8 hex weld nut, plain steel, DIN 929 — shutter transport screw", "fasteners-hardware",
         "optics", 1, "pack", 5, 12, "McMaster-Carr", "Fabory", url="https://www.fabory.com/en/hexagon-weld-nut-din-929-steel-max-0%2c25%25c-plain-m5/p/14020050001", datasheet="Fabory listing: 10mm across flats, 4mm high, Ø7mm hole",
         dims="M5×0.8, 10mm across flats × 4mm, pilot for a Ø7mm hole", spec="1 used, welded behind the shutter frame's back sheet, above the pipe (pinhole disc holder Sheets 6, 7). SKU pending; est. $5–12 a pack.", modeled_const="PSH_WELD_NUT",
         note="2026-12-29: new"),
    Part("shutter-screw", "M5×0.8 × 12 button-head security screw, pin-in Torx, 18-8 SS — holds the dark slide shut", "fasteners-hardware",
         "optics", 1, "25-pack", 4.39, 13.17, "Zoro", "McMaster-Carr", part_no="31-MBI-5-12", url="https://www.zoro.com/zoro-select-m5x080-x-12-mm-torx-button-tamper-resistant-screw-passivated-stainless-steel-25-pk-31-mbi-5-12/i/G916462609/",
         dims="M5×0.8 × 12mm, head Ø9.5 × 2.75mm (ISO 7380)", spec="1 used: through the dark slide into the weld nut, whenever the camera is not shooting: overnight and in transport. Out on shooting days, spares in the pack. Zoro listing 31-MBI-5-12 at $4.39 a pack, sold three packs at a time (search listing 2026-12-29; confirm on the page).", modeled_const="PSH_SCREW_HEAD", datasheet="none published: Zoro 31-MBI-5-12 listing; head to ISO 7380",
         note="2026-12-29: new"),
    Part("shutter-bit", "Security Torx (pin-in) bit T25, 1/4in hex — for the shutter's transport screw", "tools-safety",
         "optics", 1, "ea", 3, 8, "Home Depot", "Zoro", spec="Drives the M5 button-head security screw that holds the dark slide shut (Operating Manual 1.3.36 and 5.2.9). T25 is the usual size for this head: check it against the screws bought. SKU pending; est. $3–8.",
         note="2026-12-29: new"),
    Part("shutter-fab", "Pinhole shutter — cut, weld and paint", "steel-structural",
         "optics", 1, "lot", 40, 80, "Local fab", spec="Cut the frame sheets, slide and spacers, weld the frame, weld the pipe to the adapter in the shop, then on site weld the pipe to the wall cut and the frame to the pipe (pinhole disc holder Sheet 7, construction step 3.10). Est. $40–80.",
         note="2026-12-29: new"),

    # ═══ film (film-plane-mechanism-report §7) — itemized; structural+frame+saddles, sums to costing
    # FILM minus the muslin-mount lines. The muslin mount is the separate 'clamp' system below. ═══
    # — Structural & Rails (6061 Al U-channel + acetal skate + 304 cross-slide + Belden U-joint corner mechanism) —
    # Replaced the superseded Option-A leadscrew drive (HGR20/Acme/handwheel/rod-end) 2026-07-19.
    Part("fp-u-channel", '6061-T6 Al U-channel depth rail 3×1½"×0.2" (76×38mm), 8 ft', "aluminum",
         "film", 4, "ea", 81.99, 81.99, "Grainger", part_no="795M51", modeled_const="FP_RAIL_WEB/FP_RAIL_FLANGE/FP_RAIL_WALL_T", url="https://www.grainger.com/product/795M51",
         spec="4 depth rails, one per corner, running wall-to-wall (~2,362mm, Yd0→C_WID) along the optical axis — an acetal skate rides inside each to set that corner's depth/focus. 6061-T6 aluminum, SAME 76×38 section (Aluminum Association channel: legs 0.2in, base 0.13in — Grainger catalog checked 2026-12-09). Structural check: 6061-T6 yield (~276 MPa) EXCEEDS annealed 304 (~215 MPa) so strength is fine; the ~3× lower E gives ~1mm sag vs ~0.4mm over the 2.36m span — optically irrelevant at f/1041, and flatness is carried by the ACM backing (same logic as the Al frame). Also ~34 kg lighter across the 4 rails. SOURCING: each rail must be ONE continuous piece ≥2,362mm (the skate can't cross a splice). Grainger 795M51 (6061 Al U-channel, 3×1½×0.2\" wall) is stocked in 8 ft (2,438mm) lengths — one uncut stick spans the 2,362mm rail with margin, so 4 sticks = 4 rails, no splice. $81.99/8ft firm (2026-07-29).",
         datasheet="eng-specs/795M51_6061 Aluminum U-Channel (Grainger catalog).png"),
    Part("fp-rod-end", "Super-swivel ball joint rod end, ½-20 male shank, ½in bore, 65° swivel, PTFE-lined (zinc-plated alloy steel)", "bearings-motion",
         "film", 4, "ea", 23.65, 23.65, "McMaster-Carr", part_no="6960T25", modeled_const="FP_ROD_END_EYE_OD/FP_ROD_END_HOUSING_T/FP_ROD_END_CTR_LEN", url="https://www.mcmaster.com/6960T25/",
         datasheet="eng-specs/6960T251_Super-Swivel Ball Joint Rod End.pdf",
         spec="One per corner, replacing the Belden U-joint + spin bushing + collar + keyed 17-4PH stubs (2026-12-12). The bolt through the ball lies on the TILT axis (rotation about it is unlimited); the ±32.5° ball cone takes swing — max 28.0° over every on-rail pose. Static radial 16,200 lb vs ~277 N per bottom corner. Eye Ø1.500 × 1.250in ball, centre → shank end 2.625in; the shank threads through the hanger (tapped ½-20) with a jam nut. Zinc-plated (no stainless super-swivel reaches ±30°) — shielded by the boot, inspected with the frame, $24 to replace."),
    Part("fp-rod-end-boot", "Ball joint rod end cover, neoprene, for ½in bore (Ø1.71 × 1.54in)", "bearings-motion",
         "film", 4, "ea", 10.98, 10.98, "McMaster-Carr", part_no="2435N203", modeled_const="FP_ROD_END_BOOT_D/FP_ROD_END_BOOT_W", url="https://www.mcmaster.com/2435N203/", datasheet="none published: McMaster gives no drawing for 2435N203 (owner, confirmed 2026-12-21)",
         spec="Stretches over the rod end; side collars sit on the ball's extended races (opening 0.551in), so the clevis gap is 41.7mm with a ~5mm spacer each side. Keeps the cyanotype splash off the zinc-plated joint."),
    Part("fp-rod-end-boot-tool", "Joint cover installation tool (for the 2435N203 boots)", "tools-safety",
         "film", 1, "ea", 38.91, 38.91, "McMaster-Carr", part_no="2435N401", url="https://www.mcmaster.com/2435N401/",
         spec="McMaster: the covers install with lubricant and this tool."),
    Part("fp-clevis-tube", "304/304L square tube 2 × 2in × 0.18in wall (7 ga), 1 ft — corner clevises", "steel-structural",
         "film", 1, "1 ft tube", 66.29, 66.29, "McMaster-Carr", part_no="89825K87", url="https://www.mcmaster.com/89825K87/",
         spec="Four 36mm rings (FP_CLEVIS_LEN), one wall sawn off each (take the WELD-SEAM wall) → a U: base 4.57mm, inside 41.7mm, legs cut down to 48mm (Sheet F12). Ø12.9 bolt hole through both legs in one pass, then each leg end radiused R12 about the hole; 2× Ø6.6 countersunk in the base. ASTM A554 welded tube."),
    Part("fp-rod-end-bolt", "½-13 × 2½in hex head screw, Grade 5 zinc-plated steel, 1¼in min thread — rod end → clevis (tilt axis), 10-pack", "fasteners-hardware",
         "film", 1, "pk", 12.89, 12.89, "McMaster-Carr", part_no="91247A722", url="https://www.mcmaster.com/91247A722/",
         spec="One per corner (4 of 10): through both clevis legs, the two boot spacers and the ball — stack 50.9mm (2× 4.57 leg + 2× 4.76 spacer + 31.75 ball). Plain shank 31.75mm, so the ball's last ~9mm sits on thread (it's clamped by the spacers, never turns on the bolt). 2½in (not 2¾) with the THIN locknut keeps the nut side ~10mm clear of the walkway, saddle and wall-bolt parts. Zinc to match the zinc rod end. The bolt IS the tilt axis. $12.89 / 10 (checked 2026-12-13).",
         datasheet="eng-specs/91247A722_Medium-Strength Grade 5 Steel Hex Head Screw.pdf"),
    Part("fp-rod-end-nut", "½-13 THIN nylon-insert locknut, 18-8 SS, ¾in wide × 5/16in — rod-end bolt, 10-pack", "fasteners-hardware",
         "film", 1, "pk", 6.56, 6.56, "McMaster-Carr", part_no="90101A252", url="https://www.mcmaster.com/90101A252/",
         spec="One per corner (4 of 10), outside a clevis leg. 7.94mm tall: the 2½in bolt protrudes 4.7mm (2+ threads) past it. Thin profile for clearance at the corner (the standard 15.1mm nut came within ~1mm of the walkway / saddle parts). (checked 2026-12-13)"),
    Part("fp-rod-end-jam-nut", "½-20 thin hex jam nut, Grade 8 zinc-plated steel, ¾in wide × 5/16in — rod-end shank lock, 10-pack", "fasteners-hardware",
         "film", 1, "pk", 8.18, 8.18, "McMaster-Carr", part_no="92053A130", url="https://www.mcmaster.com/92053A130/",
         spec="Two per corner (8 of 10): one each side of the hanger plate (Ø13 clearance hole) clamp the rod-end shank; slide the shank to set the corner depth, then torque both with Loctite 243. Zinc steel like the shank (no stainless-on-zinc couple). (checked 2026-12-13)"),
    Part("fp-threadlocker", "Loctite 243 medium-strength (removable) threadlocker, 10 mL (0.34 fl oz)", "adhesives-finishes",
         "film", 1, "bottle", 18.42, 18.42, "McMaster-Carr", part_no="91458A115", url="https://www.mcmaster.com/91458A115/",
         datasheet="none published: McMaster lists no spec sheet (2026-12-21)",
         spec="$18.42 (checked 2026-12-21). On the rod-end jam nuts (both sides of each hanger), the tapped film-plane screws (toggle-clamp bases, lift-out L brackets, gib + end-stop set screws) and the right-walkway beam locks — removable with hand tools, oil-tolerant. The same bottle also locks the M12×30 foot/leg bolts into their tapped sub-plate bosses (FA2 ×8, ibcf-foot-bolt; WF4b ×20, walkway-leg-bolt): ~0.2 mL each ≈ 6 mL, inside the 10 mL bottle."),

    Part("fp-rod-end-spacer", "Unthreaded spacer, zinc-plated low-carbon steel, ½in screw (0.508in ID) × 23/32in OD × ½in — boot spacers (cut to 3/16in), 10-pack", "fasteners-hardware",
         "film", 1, "pk", 10.73, 10.73, "McMaster-Carr", part_no="93441A473", url="https://www.mcmaster.com/93441A473/",
         spec="Two per corner, one each side of the ball: fills the clevis gap (41.7mm inside − 31.75 ball = 9.95mm → 2× 4.76 + 0.4mm play). No stock ½in-ID spacer is shorter than ½in, so cut each into two 3/16in (4.76mm) pieces and face the ends square — 4 spacers → 8. OD 18.3mm ≤ the 19mm ball race, so it bears on the ball, not the housing. (checked 2026-12-13)"),

    Part("fp-clevis-screw", "M6×1 × 25 flat-head (90° countersunk) hex-drive screw, 18-8 SS — clevis base → gusset, 25-pack", "fasteners-hardware",
         "film", 8, "ea", 8.56 / 8, 8.56 / 8, "McMaster-Carr", part_no="92125A242", modeled_const='FASTENERS["92125A242"]', url="https://www.mcmaster.com/92125A242/", datasheet="eng-specs/92125A242_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec="2 per corner (8 of 25), uncut: from the IMAGE side through the frame leg (3.2mm) + gusset (6.35) + clevis base (4.57), M6 nyloc inside the U, 4.9mm of thread past it, 1.1mm from the boot at 28° of swing (Build Checkpoints §7). Head Ø12 × 3.3mm — deeper than the ⅛in leg, so countersink leg + gusset together (the cone runs 0.1mm into the gusset). ×25, not ×20 — a 20 ends level with the top of the nut. $8.56/25 (checked 2026-12-12)"),

    Part("fp-hanger-screw", "M5×0.8 × 16 flat-head (90° countersunk) hex-drive screw, 18-8 SS — hanger plate → X-carriage boss, 50-pack", "fasteners-hardware",
         "film", 8, "ea", 9.86 / 24, 9.86 / 24, "McMaster-Carr", part_no="92125A212", datasheet="eng-specs/92125A212_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf", modeled_const='FASTENERS["92125A212"]', url="https://www.mcmaster.com/92125A212/",
         spec="2 per corner (8 of the one 50-pack shared with the spray wing bolts 8 + the fan adapter plates 8): through the 3/8in hanger plate, countersunk FLUSH in its back face (head Ø10 × 2.8mm), into M5 tapped holes in the X carriage's notch floor (Sheet E6); 6.5mm thread engagement. (checked 2026-12-13)"),

    Part("fp-hanger-plate", "304/304L SS plate 3/8in × 6 × 12in — hanger plates (×4 + 2 spare)", "steel-structural",
         "film", 1, "plate", 53.60, 53.60, "McMaster-Carr", part_no="8983K222", url="https://www.mcmaster.com/8983K222/",
         spec="Cut across into six 45mm strips, each 150mm long (the plate's 6in width; 2.4mm to trim): Ø13 clearance hole for the rod-end shank + 2× countersunk M5 (Sheet F6). Hot-rolled, ASTM A240. (A 3/8 × 1¾in 304 flat bar would cut waste if stocked.)",
         datasheet="eng-specs/8983K222_Multipurpose 304 Stainless Steel Sheet.pdf"),
    Part("fp-lock-lever", "Adjustable handle (clamping lever), nylon, 303 SS stud M6×1 × 16mm — X + Z slide locks (C2)", "fasteners-hardware",
         "film", 3, "ea", 11.60, 11.60, "McMaster-Carr", part_no="6267T43", url="https://www.mcmaster.com/6267T43/",
         spec="Locks C2: 3 levers — X at BL, Z at BL + BR (all at the bottom). Handle 45mm, projection 35mm, hub projection 25mm (catalog page 2026-12-12); lift to reposition the handle, release to tighten. 303 SS stud for the wet zone (the steel-stud 6324K13 is $6.60). The two Z levers hold the plane weight by friction (263 N each): ~4 N·m by hand ≈ 825 N grip, SF ~3. "
              f"Cut the 16mm stud to {FP_LOCK_STUD_L}mm: it passes a Ø{FP_LOCK_PAD_HOLE_D} hole in the pad and grips the bar before the hub reaches the carriage (Sheet F5).",
         datasheet="eng-specs/6267T432_Nylon Adjustable Handle.pdf"),
    # fp-skate DECOMPOSED 2026-07-22 → off-the-shelf rollers/axles + fab carriage plate (mirrors the spray skate)
    Part("fp-skate-roller", "1-1/4\" OD acetal load rollers — Delrin rod (cut ×8)", "bearings-motion",
         "film", 1, "1 ft rod", 10.97, 10.97, "McMaster-Carr", part_no="8576K232",
         url="https://www.mcmaster.com/8576K232/",
         spec="Load rollers — 2 per skate × 4 = 8, cut 20mm wide from one 1 ft 1-1/4\" OD (Ø31.75 ≈ Ø32) Delrin rod (8576K232, same stock as the spray skate), each bored Ø10.5 +0.1/0 to turn on the Ø10 h9 axle. Gravity-seated on the U-channel bottom flange.",
         datasheet="eng-specs/8576K232_Black Delrin® Acetal Resin Rod.PDF"),
    Part("fp-skate-keeper", "1⅛\" OD black Delrin keeper rollers — acetal rod, 1 ft (cut ×8)", "bearings-motion",
         "film", 1, "1 ft rod", 9.81, 9.81, "McMaster-Carr", "Online Metals", part_no="8576K22", url="https://www.mcmaster.com/8576K22/",
         datasheet="eng-specs/8576K221_Black Delrin® Acetal Resin Rod.pdf",
         spec=f"Keeper rollers — 2 per skate × 4 = 8, cut {SKATE_KEEPER_W}mm wide from 1⅛in (Ø28.6, +0.005/−0in) black Delrin (acetal) rod — same family as the 8576K232 load-roller stock — each bored Ø10.5 +0.1/0; captive {SKATE_KEEPER_CLR:.1f}mm under the U-channel top flange. "
              "8 × 12 + kerfs ≈ 115 of 305mm. The keepers carry no static load (the guide rollers take the roll couple; the top guide is the uplift stop). "
              "1⅛in (was ¾in 8497K273, retired 2026-12-20) so the keeper row sits low enough that its axle and spacer clear the top rail lip. McMaster 8576K22 $9.81/ft (checked 2026-12-20)."),
    Part("fp-skate-axle", "Ø10mm 304 SS rod, −0.036/0 (h9), 1½ ft — skate axles (fab: tapped M6 one end, DIN 471 groove the other)", "fasteners-hardware",
         "film", 2, "1.5 ft rod", 26.28, 26.28, "McMaster-Carr", part_no="1272T41", url="https://www.mcmaster.com/1272T41/",
         spec=f"16 axles: rod 1 → 8× load (SKATE_AXLE_LEN 44mm), rod 2 → 8× keeper (SKATE_KEEPER_AXLE_LEN 40mm), ~2mm kerf each, both < 457mm. Cold-worked 304, Rockwell B80, ASTM A276. FAB (lathe): face, drill + tap M6×1 × 10mm deep on the plate end, cut the Ø9.6 × 1.1 DIN 471 groove {SKATE_AXLE_END:g}mm from the free end (Sheet F3; the end length takes up the ¼in plate so both axles cut to whole mm). 2× 1½ ft ($52.56) beats one 3 ft ($57.35).", dims="Ø10 × 457mm ×2",
         datasheet="eng-specs/1272T412_Multipurpose 304 Stainless Steel Rod.pdf"),
    Part("fp-axle-screw", "M6×1 × 12 flat-head (90° countersunk) hex-drive screw, 316 SS — axle → plate + Z bar → J1 spacer + stub → lift-out L", "fasteners-hardware",
         "film", 32, "ea", 18.60 / 32, 18.60 / 32, "McMaster-Carr", part_no="93395A354", modeled_const='FASTENERS["93395A354"]', url="https://www.mcmaster.com/93395A354/",
         datasheet="eng-specs/93395A354_316 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec="16 axle screws (from the carriage plate's outer face, head flush, into the axle's M6 tapped end) + 12 Z-bar screws (3 per bar, from the bar face into the J1 spacer, Sheet F4) + 4 left-rail lift-out screws (2 per L bracket, DOWN from inside the stub, head flush in its 5.08mm bottom flange, into M6 taps through the ¼in L leg — 6.35mm of thread, tip 0.6mm below; Loctite 243; Sheet F10). Head Ø12 × 3.3mm, 4mm hex (datasheet). $9.30/25 → 2 packs (32 of 50)."),
    Part("fp-axle-circlip", "DIN 471 external retaining ring for Ø10 shaft, 1.4122 stainless — skate axle free end", "fasteners-hardware",
         "film", 16, "ea", 13.59 / 16, 13.59 / 16, "McMaster-Carr", part_no="90154A238", url="https://www.mcmaster.com/90154A238/",
         spec="Groove Ø9.6 × 1.1mm, ring 1mm thick, 890 lbf thrust (catalog 2026-12-12). $13.59/100 (cheaper than 4× the 5-pack 90967A160). Install with ring pliers (5449A79 if not on hand).",
         datasheet="eng-specs/90154A238_External Retaining Ring.pdf"),
    Part("fp-axle-washer", "M10 small-OD washer (DIN 433 class), 316 SS, Ø10.5 × Ø18 × 1.6mm — under the axle circlip", "fasteners-hardware",
         "film", 16, "ea", 7.77 / 16, 7.77 / 16, "McMaster-Carr", part_no="98690A115", url="https://www.mcmaster.com/98690A115/",
         spec="Ø18 OD (not the Ø20 general-purpose) so the washer stays inside the roller faces and clear of the top flange. $7.77/50.",
         datasheet="eng-specs/98690A115_316 Stainless Steel Undersized Washer.pdf"),
    Part("fp-axle-spacer", "Acetal tube 5/8in OD × 3/8in ID, 2 ft — axle spacer sleeves (16, lathe: bore Ø10.1, turn OD Ø14)", "fasteners-hardware",
         "film", 1, "2 ft tube", 8.76, 8.76, "McMaster-Carr", part_no="1808T192", url="https://www.mcmaster.com/1808T192/",
         spec=f"Wear-resistant acetal (POM-C). 8× load (20mm) + 8× keeper (24mm). Bore to Ø10.1 (slip on the axle) and turn the OD to Ø14 — it then clears the rail-lip bar by {FP_LIP_SPACER_CLR:.1f}mm (at the full 5/8in only {FP_LIP_SPACER_CLR - 0.9375:.1f}mm). 5/8in OD × 3/8in ID × 1/8in wall, 2 ft (datasheet). About 200mm is left over: the wall riser trunk's two 28mm stud sleeves come from it, as bought, not turned (electrical Sheet 3, Detail A). $8.76 per 2 ft (checked 2026-12-19).",
         datasheet="eng-specs/1808T192_Wear-Resistant Easy-to-Machine Acetal Tube.pdf"),
    Part("fp-carriage-plate-bar", "6061 aluminum bar ¼ × 3½in, 3 ft — skate carriage plates (×4)", "aluminum",
         "film", 1, "3 ft bar", 39.09, 39.09, "McMaster-Carr", "Metal Supermarkets", part_no="8975K612", url="https://www.mcmaster.com/8975K612/",
         datasheet="eng-specs/8975K839_Multipurpose 6061 Aluminum Bar.pdf",
         dims="ORDER: 6061 Al flat bar 1/4 × 3-1/2in × 3 ft (McMaster 8975K612). CUT: 4 × 6-11/16in (170mm), ripped to 3-7/16in (88mm) wide", spec=f"Stock for the 4 carriage plates (fp-carriage-plate): {CARRIAGE_PLATE_H}mm lengths cut across the bar ({4 * CARRIAGE_PLATE_H}mm + kerfs of the 914mm), each ripped from 3½in to {CARRIAGE_PLATE_W}mm. "
              "0.250 ±0.012in × 3.500 ±0.034in × 36 +1/−0in, flatness 0.004in/in (datasheet). $39.09 (checked 2026-12-20)."),
    Part("fp-carriage-plate", "Skate carriage plate (×4) — fab (cut, rip, drill)", "steel-structural",
         "film", 4, "ea", 24, 49, "Local fab",
         spec=f"One carriage plate per corner — carries the 4 rollers on their axles; the cross-slide stack bolts to it (J1). The only fab piece of the skate. FIRM DESIGN (Sheet F3 View B): {CARRIAGE_PLATE_W}×{CARRIAGE_PLATE_H}mm cut from ¼in ({CARRIAGE_PLATE_T}mm) 6061-T6 (its bottom clears the left walkway grating over the whole focus travel, the lowest J1 M8 keeping a 12mm edge). Hole pattern: 4× Ø6.6 axle-screw holes (csk outer face) on a {SKATE_ROLLER_SP}(Yd)×38(Z) grid + 3× Ø9 J1 (one column, csk rail-side face) + 2× Ø5.5 guide-bracket holes on the plate centre + the M4 seat-screw taps; all holes ≥2×Ø from the edges. STOCK (imperial, 2026-12-20; was a 6mm metric plate, never sourced): 6061-T6511 rectangular bar ¼ × 3½in (6.35 × 88.9mm), 3 ft — 4 × {CARRIAGE_PLATE_H}mm + kerf ≈ 700 of 914mm; trim the width to {CARRIAGE_PLATE_W}mm. McMaster 'Multipurpose 6061 Aluminum' rectangular bar, ¼in thick × 3½in wide × 3 ft, ±0.010in thickness, T6511 — SKU TO CONFIRM (8975K-series; not queryable here); alternates Metal Supermarkets / Online Metals cut-to-size. ~$25–40 of bar inside this line's band. Est. cost — firm at fab quote."),
    Part("fp-cross-slide", "304 SS flat bar ¼ × 1½in, 8 ft — Z (tilt) + X (swing) cross-slide ways", "steel-structural",
         "film", 2, "8 ft bar", 66.90, 66.90, "Online Metals", "Metal Supermarkets", part_no="4411", url="https://www.onlinemetals.com/en/buy/stainless-steel/0-25-x-1-5-stainless-rectangle-bar-304-304l/pid/4411", datasheet="no sheet published",
         dims="ORDER: 304 SS flat bar 1/4 × 1-1/2in, 2 × 8 ft. CUT: bar 1 — 4 × 20-7/8in (530mm); bar 2 — 4 × 15-3/8in (390mm)", spec="The 304 flat-bar ways of the 2-axis cross-slide stack at each corner — Z (tilt) + X (swing) slides; the gib + pad stock are fp-gib-stock / fp-pad-stock. MOUNT DEEP: the 38.1mm bar dimension runs in the gravity/load direction, NOT flat (Sheet E10 load case at W/2 per bottom corner — deep SF≈4.7, 2.4 at 2×; flat SF 0.8 — fails even statically (fp_corner_load)). FLAT-BAR STOCK: 304 SS ¼\"×1½\" (6.35×38.1mm); 8 pieces (4× 530mm Z-tilt + 4× 390mm X-swing, XSLIDE_*_BAR_LEN) ≈ 3.68m cut length; each way carries M6 set-screw end stops (2 green, 1 purple) → order 2× 8ft lengths (Online Metals #4411 304/304L $66.90 per 8 ft, checked 2026-12-22, LA will-call pickup — Metal Supermarkets $80.07; 4 × 530 on one, 4 × 390 on the other) (sized to the corner travel inside the rail-depth combined tilt+swing limit, 2026-12-12). 304 (not 316) — the cyanotype wash has no chloride, so 316's pitting resistance is unused; 304 is adequate in the splash zone. The X + Z carriages are separate lines (fp-xz-carriage-stock / -fab). The Z carriage is a C (T-slot): 3mm lips hook 5mm behind the green bar edges (F5)."),
    Part("fp-gib-stock", "360 brass flat bar ½ × ¼in, 2 ft — cross-slide gibs (4 × 60mm)", "steel-structural",
         "film", 1, "2 ft bar", 19.29, 19.29, "McMaster-Carr", part_no="8954K411", url="https://www.mcmaster.com/8954K411/",
         datasheet="eng-specs/8954K405_Ultra-Machinable 360 Brass Bar.pdf",
         spec="12.7 × 6.35mm (XSLIDE_GIB_W × XSLIDE_GIB_T), one per X carriage on the film-side bar edge (Sheet F4 View C), pressed by 2× M6×8 set screws each (fp-way-stop-screw, Sheet F5). Datasheet is the 1 ft sibling 8954K405 (same section)."),
    Part("fp-way-stop-screw", "M6×1 × 8 set screw, flat tip, 18-8 SS, 3mm hex — cross-slide end stops + X-carriage gib screws", "fasteners-hardware",
         "film", 20, "ea", 5.01 / 24, 5.01 / 24, "McMaster-Carr", part_no="92605A127", url="https://www.mcmaster.com/92605A127/",
         spec="20 used, from one 25-pack shared with the light-trap stile-plug locks (24 used, one spare). GIB SCREWS, 2 per X carriage (8): through M6 taps in the carriage's 3.6mm film-side wall onto the brass gib (Sheet F5), standing 4.4mm out; set the drag, then Loctite 243. END STOPS, 3 per corner (12): tapped through the 304 ways (Sheet F4) — green: rest end (the plane rests on it with the Z levers off, 1mm below the carriage at tilt 0) + free end (9mm past full take-up); purple: free end (4mm past full swing). 8mm long: 1.65mm proud on the pad side, flush behind; flat tip = the stop face; Loctite 243. (The drawing's 'M6 x 10mm' thread callout reads as M6×1 — 8 threads in 8mm.) (checked 2026-12-13)",
         datasheet="eng-specs/92605A127_Stainless Steel Flat-Tip Set Screw.pdf"),
    Part("fp-pad-stock", "UHMW strip ⅛in × 6in × 1 ft, adhesive-ready (etched one side) — cross-slide pads", "plastics-sheet",
         "film", 1, "1 ft strip", 11.44, 11.44, "McMaster-Carr", part_no="4196A14", url="https://www.mcmaster.com/4196A14/",
         spec="8 X pads 60 × 38.1 + 4 Z pads 54 × 38.1 (Sheet F4 D/E; the 4 front X pads and the 4 Z pads drilled for the lock studs) + 4 rack-back stop faces 53.9 × 15 (F2 Detail S) + the TR brake pad Ø18 (F3 View C) from one 152 × 305mm strip. Etched face bonds to the part. The strip is 1/8in ±0.0125in (±0.3mm), so each X carriage's slot is milled to its own two pads, measured (Sheet F5).",
         datasheet="eng-specs/4196A14_Slippery UHMW Polyethylene Strip.pdf"),
    Part("fp-j1-spacer", "6061 aluminum bar ¾ × 1in, 2 ft — J1 spacers (4 × 148mm, plain)", "aluminum",
         "film", 1, "2 ft bar", 24.32, 24.32, "McMaster-Carr", part_no="8975K14", url="https://www.mcmaster.com/8975K14/",
         datasheet="eng-specs/9140T147_Multipurpose 6061 Aluminum Bar.pdf",
         spec=f"4 spacers 19.05 × 25.4 × 148mm (FP_J1_SPACER_W / _L, Sheet F4 View F) from one 610mm bar (4 × 148 + kerf = 601) — plain stock, no milling: narrower than the gap between the Z-carriage lips. 3× M8 tapped {FP_J1_TAP_DEPTH}mm deep from the back (J1, one column) + 3× M6 transfer-tapped through the Z bar. (checked 2026-12-13)"),
    Part("fp-xz-carriage-stock", "304 stainless square bar 2 × 2in, 1 ft — X cross-slide carriages (×4), used at its delivered section (Sheet F5)", "steel-structural",
         "film", 1, "1 ft bar", 144.03, 144.03, "Online Metals", "McMaster-Carr", part_no="440", url="https://www.onlinemetals.com/en/buy/stainless-steel/2-stainless-square-bar-304-304l-annealed-cold-finish/pid/440",
         datasheet="eng-specs/89415K391_Multipurpose 304 Stainless Steel Bar.pdf",
         dims=f"ORDER: 304/304L SS square bar, annealed cold finish, 2 × 2in × 12in (Online Metals #440). CUT: 4 × 2-3/8in ({XSLIDE_CARR_LEN}mm)",
         spec=f"X carriages ×4 at the bar's DELIVERED section ({XSLIDE_X_CARR_D:g} × {XSLIDE_X_CARR_H:g}mm) — no squaring; only the cut length, the slot / notch and the taps are machined (fp-xz-carriage-fab, Sheet F5). Online Metals #440 304/304L annealed cold finish (ASTM A276/A479), $144.03 (checked 2026-12-23, LA will-call pickup; McMaster 89415K391 $199.29, whose datasheet sets the ±0.012in section tolerance used here — confirm at order).",
         note="2026-12-23: McMaster 89415K391 $199.29 → Online Metals #440 $144.03. 2026-12-22: split — one orderable bar per row; the Z carriages' flat bar is fp-z-carriage-stock. Carriages keep the stock section (was 2 × 2½in rect squared to 46 × 54)"),
    Part("fp-z-carriage-stock", "304 stainless flat bar ¾ × 2½in, 1 ft — Z cross-slide carriages (×4), used at its delivered section (Sheet F5)", "steel-structural",
         "film", 1, "1 ft bar", 76.79, 76.79, "McMaster-Carr", part_no="8992K837", url="https://www.mcmaster.com/8992K837/",
         datasheet="eng-specs/8992K837_Multipurpose 304 Stainless Steel Bar.pdf",
         dims=f"ORDER: 304 SS flat bar 0.750 ± 0.02 × 2.500 ± 0.062in × 1 ft. CUT: 4 × 2-1/8in ({XSLIDE_CARR_H}mm)",
         spec=f"Z carriages ×4 at the bar's delivered section (the ¾in thickness = the {XSLIDE_Z_CARR_W:g}mm body + the {FP_ZKEEP_CLR:g}mm lip clearance + the {FP_ZKEEP_LIP_T:g}mm lips) — no squaring; slots and taps only (fp-xz-carriage-fab, Sheet F5). McMaster 8992K837 (the 1 ft length of the 8992K145 listing), $76.79 (checked 2026-12-22).",
         note="2026-12-22: split from fp-xz-carriage-stock; was ⅝ × 2½in squared to size"),

    Part("fp-xz-carriage-fab", "X + Z cross-slide carriages — slot, notch, tap 8 + J2 weld (Sheet F5)", "fabrication-labor",
         "film", 8, "ea", 30, 65, "Local fab",
         spec="X carriage far wall is 2.7mm behind the way slot (stock 2 × 2in bar, option A, 2026-12-22): tell the shop — finish the slot with a light pass or wire-EDM so the thin wall isn't pushed out. Fab, est. — quote pending. Saw each carriage to length and face the two cut ends only — the bar's rolled faces stay as delivered (no squaring). X carriage ×4: hanger notch across the back face, the through-slot for the purple way + pads + gib (+0.1/0), 2× M5 tapped in the notch floor (hanger), M6 lock tap, 2× M6 gib set-screw taps through the film-side wall (F5). Z carriage ×4: the C slot with 3mm lips for the green way + pad, M6 lock tap; J2 — TIG-weld the purple way to its inboard face (6mm fillet all round, 308L), then finish the green slot square to the bar (F5 note 4).",
         note="2026-12-22: no squaring to size (stock section kept) — est. $40–80 → $30–65 a carriage"),
    Part("fp-j1-spacer-fab", "J1 spacers — cut 4 + drill/tap (Sheet F4 View F)", "fabrication-labor",
         "film", 4, "ea", 10, 20, "Local fab",
         spec=f"Fab, est. — quote pending. Cut 4 × {FP_J1_SPACER_L}mm from fp-j1-spacer, face the ends; 3× M8 tapped {FP_J1_TAP_DEPTH}mm deep from the back (J1, one column), 2× M4 tapped {FP_GUIDE_SCREW_TAP}mm from the back (guide bracket) and 3× M6 tapped {FP_ZBAR_TAP}mm through the Z bar's holes at assembly."),
    Part("fp-liftout-bracket-fab", "Left-rail lift-out L brackets — cut 2 + trim + drill (Sheet F10)", "fabrication-labor",
         "film", 2, "ea", 15, 30, "Local fab",
         spec=f"Fab, est. — quote pending. From fp-liftout-angle: cut 2 × {FP_LIFT_L_YD[1] - FP_LIFT_L_YD[0]}mm, trim the horizontal leg to {FP_LIFT_L_W}mm and the vertical leg to {FP_LIFT_L_UP}mm, "
              "tap 2× M6 through for the stub screws (countersunk in the stub's flange, not the bracket) + drill 1× Ø6.6 for the far thumb screw, deburr (F10 A–C). With them: tap M6 in each removable's bottom flange (thumb) and drill + countersink the stub flanges."),
    Part("fp-rack-stop", "6061 aluminum flat bar ¼ × 1in, 1 ft (McMaster 8975K596) — rack-back stop blocks (4) + their packing (3), 53.9mm each, trimmed to 15mm", "aluminum",
         "film", 2, "1 ft bar", 5.19, 5.19, "McMaster-Carr", "Metal Supermarkets", part_no="8975K596", url="https://www.mcmaster.com/8975K596/",
         datasheet="eng-specs/8975K768_Multipurpose 6061 Aluminum Bar.pdf", modeled_const="FP_RACK_STOP_T",
         dims="ORDER: 2 × 6061 Al flat bar 1/4 × 1in × 1 ft (McMaster 8975K596). CUT: 7 × 2-1/8in (53.9mm), 5 from the first bar, 2 from the second", spec=f"$5.19 (checked 2026-12-20; the 8975K768 sheet is the family drawing). 4 blocks × {FP_RACK_STOP_L:g}mm, and 3 pieces the same size that pack out the space behind the blocks of BL, TL and BR to the steel at the wall, "
              f"each trimmed to {FP_RACK_STOP_H:g}mm tall and set {FP_RACK_STOP_ZC:.1f}mm above the web centreline so the 60mm-pitch load rollers pass beneath and the keepers above (Sheet F2 Detail S). "
              f"Replaces the ¼ × 1¼in 8975K597 (2026-12-20, skate guide rollers). UHMW face from fp-pad-stock; 2× fp-rail-lip-screw (M3×10) each. The packer behind them is fp-rack-packer."),
    Part("fp-rack-packer", "6061 aluminum strip 1/16 × 3/4in or wider, 1 ft — rack-back stop packers (4, filed to fit)", "aluminum",
         "film", 1, "1 ft strip", 3, 8, "Online Metals", "McMaster-Carr", modeled_const="FP_RACK_PACKER_T",
         dims=f"ORDER: 6061 Al strip 1/16 × 3/4in or wider × 1 ft. CUT: 3 × 2-1/8in ({FP_RACK_STOP_L:.1f}mm) + 1 × 1-9/16in ({FP_RAIL_FLANGE / 2 - FP_RAIL_WEB_T + FP_SADDLE_W / 2:.1f}mm), trimmed to {FP_RACK_STOP_H:g}mm",
         spec=f"Fills the last {FP_RACK_PACKER_T:.1f}mm between each rack-back stop and the steel at the wall, so the stop's push goes into the wall and not into its screws (Sheet F2 Detail S). Filed to the space measured at the build. 5052 or 6063 will do. SKU TO VERIFY, est. $3 to 8."),
    Part("fp-rack-stop-fab", "Rack-back stops — cut 7, drill/tap 4, bond UHMW, match-drill the webs, fit the packers (Sheet F2 Detail S)", "fabrication-labor",
         "film", 4, "ea", 8, 15, "Local fab",
         spec=f"Fab, est. — quote pending. Cut + square the blocks and their packing, 2× M3×0.5 tapped {FP_RACK_STOP_SCREW_DEPTH}mm deep in the web end at ±{FP_RACK_STOP_SCREW_DZ}mm, bond a {FP_RACK_STOP_L:g} × {FP_RACK_STOP_H:g} × {XSLIDE_UHMW_T:g}mm UHMW face; "
              "at install rack the skate to FP_Y, butt the face on the carriage plate's far edge, match-drill 2× Ø3.4 through the web and countersink its outer face; file the packer to the space left at the wall, then bond the packing to the block's back (a few mL of the tray's ll-dp8010)."),
    Part("fp-cam-clamp", "McMaster 5128A63 low-profile hold-down toggle clamp (rail brake)", "fasteners-hardware",
         "film", 2, "ea", 12.93, 12.93, "McMaster-Carr", part_no="5128A63", url="https://www.mcmaster.com/5128A63/",
         spec="Toggle rail-brake — ONE per corner at BL + BR = 2 (TR has only 50mm to the ceiling: a star-knob brake, fp-tr-brake-*; TL has none: three corners fix the plane, locks C2 2026-12-12). Low-profile hold-down toggle clamp: base 23.6 × 23.9mm (4 slots for M4, 15.7 × 16mm apart; 2 used), ~7.6mm profile closed, ~69mm handle, hold-down reach ~22mm, adjustable spindle. Screws to the 304 seat ledge on the carriage plate (fp-brake-seat; 2× M4×12 into the tapped ledge, bolt-m4x12); the UHMW-padded spindle pinches DOWN on the U-channel TOP FLANGE to lock the skate at depth for the shot + transport (self-reacting — load rollers react on the bottom flange, Section A-A / Sheet E5). $12.93 ea firm (2026-07-30). Handle needs swing clearance vs the rail/ACM — verify at the bench.",
         datasheet="eng-specs/5128A63_Low-Profile Hold-Down Toggle Clamp.PDF", modeled_const="FP_CLAMP_BASE_W/FP_CLAMP_BASE_L/FP_CLAMP_BASE_T/FP_CLAMP_HOLE_DX"),
    Part("fp-brake-seat", "304 stainless angle 1½ × 1½ × ⅛in, 1 ft — rail-brake seat angles (2 × 28mm, plate-face leg trimmed to 16mm, ledge leg uncut)", "steel-structural",
         "film", 1, "1 ft stick", 14.70, 14.70, "McMaster-Carr", part_no="8993K151", url="https://www.mcmaster.com/8993K151/", datasheet="eng-specs/8993K151_Multipurpose 304 Stainless Steel 90 Degree Angle.pdf",
         spec="McMaster 8993K151, $14.70 (checked 2026-12-19): 304 stainless 90° EQUAL angle, 1½ × 1½ × ⅛in (38.1 × 38.1 × 3.175mm), 1 ft (McMaster has no unequal 1½ × ¾ in 304 — 2026-12-19; the short leg is trimmed to 16mm anyway, so the seat is unchanged). One per toggle rail brake (BL, BR), Sheet F3 View C3: the clamp runs ALONG the rail, its 24 × 24mm base on the 1½in leg left uncut as the ledge (38.1mm; the outer M4 tap 8.4mm = 2.1D from its edge), its underside 9.8mm over the rail's top flange (tapped 2× M4 through, spotted from the clamp base); the other 1½in leg trimmed to 16mm, 2× M4 countersunk 6mm from each end, 5mm up, screwed to the carriage plate's rail-side face. 2 × 28mm + kerf from 1 ft."),
    Part("fp-tr-brake-knob", "Star knob DIN 6336, Ø32, M6×1 × 16mm 18-8 stud — TR rail brake", "fasteners-hardware",
         "film", 1, "ea", 3.46, 3.46, "McMaster-Carr", part_no="2907T56", modeled_const="FP_TR_BRAKE_KNOB_D/FP_TR_BRAKE_KNOB_H", url="https://www.mcmaster.com/2907T56/", datasheet="eng-specs/2907T56_Plastic Seven Arm Grip Knob.pdf",
         spec=f"TR rail brake (50mm to the ceiling — no toggle clamp or lever fits): knob head Ø32 × ~10mm + hub Ø14 × ~10mm; screws down until its hub bottoms on the 6mm tapped ledge, compressing the 2 disc springs (fp-tr-brake-springs) to {FP_TR_BRAKE_FORCE} N on the UHMW pad (keeps the Ø19 acetal keeper roller under its contact limit). Top {C_HGT - FP_RAIL_ZC_TOP - FP_RAIL_WEB / 2 - FP_TR_BRAKE_STACK_H - FP_TR_BRAKE_STUD - FP_TR_BRAKE_KNOB_H:g}mm under the ceiling. (checked 2026-12-13)"),
    Part("fp-tr-brake-seat", "TR rail-brake seat + spring cup + 2 discs — 304 fab (Sheet F3 View C)", "fabrication-labor",
         "film", 1, "ea", 20, 45, "Local fab",
         spec=f"Fab, est. — quote pending. SEAT: {FP_TR_BRAKE_LEG_T}mm leg ({FP_TR_BRAKE_STACK_H + FP_TR_BRAKE_STUD + FP_BRAKE_SEAT_DROP:g}mm tall) + {FP_TR_BRAKE_LEDGE_T}mm ledge "
              f"({FP_TR_BRAKE_STUD_X + FP_TR_BRAKE_LEDGE_OVER:g}mm from the leg back), {FP_TR_BRAKE_SEAT_W}mm wide, 304, welded; ledge tapped M6 through on the stud axis "
              f"{FP_TR_BRAKE_STUD_X:g}mm from the leg back. CUP: Ø{FP_TR_BRAKE_CUP_OD} 304 bar bored Ø{FP_TR_BRAKE_CUP_BORE:g} +0.1/0 through, "
              f"fillet-welded under the ledge (bottom {FP_TR_BRAKE_CUP_GAP}mm above the top flange). DISCS: 2× Ø{FP_TR_BRAKE_SPRING_OD} × {FP_TR_BRAKE_DISC_T:g}mm 304 "
              f"(pressure disc under the springs, thrust disc under the stud tip). The UHMW pad Ø{FP_TR_BRAKE_SPRING_OD} × {XSLIDE_UHMW_T:g}mm comes from fp-pad-stock. "
              f"Material: 304 offcuts (hanger plate + Ø22 bar end). Leg → TR carriage plate: 2× fp-brake-seat-screw, match-drilled + tapped M4."),
    Part("fp-tr-brake-springs", "Disc spring DIN 2093 (EN 16983) series C, 18 × 9.2 × 0.45mm, stainless 1.4310 (Belleville Springs S1892045) — TR brake force limit", "fasteners-hardware",
         "film", 1, "pk", 6, 12, "Belleville Springs", "Springmasters", part_no="S1892045", url="https://www.bellevillesprings.com/products/s1892045/",
         spec=f"NEEDS A QUOTE — Belleville Springs (UK) S1892045, X12CrNi 17 7 / 1.4310 stainless: De 18, Di 9.2, t 0.45, cone 0.6, total 1.05 — the exact size; "
              f"maker's table 163 / 185 / 197 / 203 N at 45 / 60 / 75 / 90% deflection (matches the Almen–László calc, E 190 GPa). Quote-only (no price, pack or MOQ shown) — "
              f"enquire for 4 ({FP_TR_BRAKE_SPRING_N} used + a spare pair). Fallback: the same size in phosphated spring steel (Belleville D1892045 / Springmasters "
              f"D1892045, 214 N at 75%, 186–223 N on the stack-up — wax/oil it). {FP_TR_BRAKE_SPRING_N} used, stacked in SERIES (opposed), rims lightly greased, guided on "
              f"the OD in the Ø{FP_TR_BRAKE_CUP_BORE:g} cup bore (De + the maker's 0.30 DIN 2093 guide clearance); the knob hub bottoms on the ledge with the stack at "
              f"{FP_TR_BRAKE_SPRING_H:g}mm = {FP_TR_BRAKE_FORCE} N (0.75 h0 per disc); ±0.3mm stack-up gives 171–206 N (Sheet F3 View C4). DIN Group 1 load tolerance "
              f"is +25 / −7.5% at 0.75 h0, so check at the bench with a scale and shim the pad to set (F3 note 6). McMaster 96445K452/K241 and Lee Spring "
              f"(nearest M00620-0050 ×4) were checked and rejected 2026-12-19. Est. $6–12 until quoted.",
         note="NEEDS A QUOTE — 2026-12-19: Belleville Springs S1892045 (stainless) chosen; Springmasters / Belleville D1892045 (steel) the fallback"),
    Part("fp-brake-spindle", "M4×0.7 threaded rod, 18-8 SS, 300mm (McMaster 90024A221) — lengthened rail-brake spindles (2 × 40mm)", "fasteners-hardware",
         "film", 1, "300mm rod", 6.24, 6.24, "McMaster-Carr", part_no="90024A221", url="https://www.mcmaster.com/90024A221/", datasheet="eng-specs/90024A221_18-8 Stainless Steel Threaded Rod.pdf",
         spec="$6.24 (checked 2026-12-19); 2 × 40mm cut from the 300mm rod. The 5128A63's own spindle is too short once the base sits on the seat ledge (its tip only reaches the base plane; the flange is 13mm below). Replace with a 40mm length of M4 rod, reusing the clamp's two nuts and neoprene tip."),
    Part("fp-brake-seat-screw", "M4×0.7 × 8 flat-head (90° countersunk) hex-drive screw, 18-8 SS — brake seats", "fasteners-hardware",
         "film", 6, "ea", 9.27 / 6, 9.27 / 6, "McMaster-Carr", part_no="92125A188", modeled_const='FASTENERS["92125A188"]', url="https://www.mcmaster.com/92125A188/", datasheet="eng-specs/92125A188_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec="6 of 100. BRAKE SEATS (6): 2 per seat (BL, BR, TR), head (Ø8 × 2.3mm, 2.5mm hex) flush in the seat leg, 4.8mm of thread in the ¼in carriage plate, tip 1.5mm short of its inboard face (Sheet F3 View C). $9.27/100 firm (2026-12-16)."),
    Part("fp-acm-screw", f"M4×0.7 × {FP_ACM_SCREW_L} flat-head (90° countersunk) Phillips screw, 18-8 SS — ACM → frame", "fasteners-hardware",
         "film", FP_ACM_SCREW_N, "ea", 10.47 / FP_ACM_SCREW_N, 10.47 / FP_ACM_SCREW_N, "McMaster-Carr", part_no="92010A222", modeled_const='FASTENERS["92010A222"]', url="https://www.mcmaster.com/92010A222/", datasheet="eng-specs/92010A222_18-8 Stainless Steel Phillips Flat Head Screw.pdf",
         spec=f"ACM → film frame, {FP_ACM_SCREW_N} of 100: top {FP_ACM_SCREW_N_TOP} + {FP_ACM_SCREW_N_SIDE} per side at ≤{FP_ACM_SCREW_PITCH_MAX}mm, first + last {FP_ACM_SCREW_END}mm from each member end, the row {FP_ACM_SCREW_IN}mm from the heel. From the IMAGE side, head (Ø7.5 × 2.2mm, No. 2 Phillips) flush in the 3mm ACM under the steel magnet strip, through Ø{FP_ACM_HOLE_D} clearance holes in the ACM + the 1/8in 6061 frame leg into a nyloc (fp-acm-nut), {FP_ACM_SCREW_TAIL:.1f}mm of tail past the nut. No tapping, no threadlocker (Sheets E9 A / F8 C). $10.47/100 (checked 2026-12-24), whole pack costed."),
    Part("fp-acm-nut", "M4×0.7 nylon-insert locknut, 18-8 SS — ACM → frame", "fasteners-hardware",
         "film", FP_ACM_SCREW_N, "ea", 7.03 / FP_ACM_SCREW_N, 7.03 / FP_ACM_SCREW_N, "McMaster-Carr", part_no="93625A150", modeled_const='FASTENERS["93625A150"]', url="https://www.mcmaster.com/93625A150/", datasheet="eng-specs/93625A150_18-8 Stainless Steel Nylon-Insert Locknut.pdf",
         spec=f"One behind the frame leg on every fp-acm-screw, {FP_ACM_SCREW_N} of 100. 7mm hex × {FP_ACM_NUT_H}mm (datasheet). $7.03/100 (checked 2026-12-24), whole pack costed."),
    Part("bolt-m4x12", "M4×0.7 × 12 hex screw, 18-8 SS — toggle-clamp bases → seat ledges", "fasteners-hardware",
         "film", 4, "ea", 11.36 / 4, 11.36 / 4, "McMaster-Carr", part_no="91287A113", url="https://www.mcmaster.com/91287A113/", datasheet="eng-specs/91287A113_18-8 Stainless Steel Hex Head Screw.pdf",
         spec="2 per clamp × 2 (BL, BR): through the 5128A63 base's slots into M4 taps through the 1/8in 304 seat ledge — 3.2mm of thread, as much as a standard nut; the tail stands 7.3mm under the ledge, 2.5mm clear of the rail flange. Loctite 243, no nuts (Sheet F3 View C3). 7mm hex, 2.8mm head (datasheet). $11.36/pack of 100 (checked 2026-12-20), whole pack costed."),
    Part("fp-liftout-angle", "304/304L stainless angle 2 × 2 × ¼in, 1 ft — left-rail lift-out L brackets (2 × 73mm)", "steel-structural",
         "film", 1, "1 ft stick", 36.28, 36.28, "McMaster-Carr", part_no="8993K69", url="https://www.mcmaster.com/8993K69/",
         spec="One 73mm L bracket per left rail (BL, TL), screwed under the STUB (2× M6×12 flat-head into its tapped leg), lapping 28mm under the removable's end; horizontal leg trimmed to 44mm (flush with the rail lip), vertical leg trimmed to 40mm (passes 16mm under the transport-swung bay-wall beam) and against the web's cargo-door face; a Ø6.6 hole in the bottom leg takes the far thumb screw — no far dowel (F10 A–C). 146mm + kerf from the 305mm stick. 2026-12-13: $36.28 / 1 ft.",
         datasheet="eng-specs/8993K691_Multipurpose 304 Stainless Steel 90 Degree Angle.pdf"),
    Part("fp-rail-stow-bungee", "Bungee cord, hook ends, ~10in — removable left-rail sections stowed on the far walkway", "fasteners-hardware",
         "film", 2, "ea", 1.37, 1.37, "McMaster-Carr", part_no="3891T13", url="https://www.mcmaster.com/3891T13/",
         spec="2 used: stretched across BOTH rail sections (flat on their webs, side by side on the far walkway grating from FP_RAIL_STOW_X0), one about 300mm in from each end, hooks under a grating bar each side (~300–320mm hook to hook, ~25% stretch on a 10in cord). No datasheet downloaded — confirm the 10in hook-to-hook length at order. 2026-12-14: $1.37 ea."),
    Part("fp-liftout-dowel", "Dowel pin Ø8 × 20mm, 18-8 stainless, +0.006/+0.015 oversize — left-rail lift-out location, 10-pack", "fasteners-hardware",
         "film", 1, "10-pack", 9.72, 9.72, "McMaster-Carr", part_no="91595A558", url="https://www.mcmaster.com/91595A558/",
         spec="4 of 10: 2 per left rail, pressed through the near saddle seat (4.9mm proud — the rollers never reach Yd<97); none at the far joint (the thumb screw holds it). Ø8.2 holes in the removable's bottom flange at its near end (F2 Detail N, F9 D). 2026-12-13: $9.72 / 10.",
         datasheet="eng-specs/91595A558_Dowel Pin.pdf"),
    Part("fp-liftout-thumb-screw", "Plastic-head thumb screw M6 × 10, knob Ø38 — left-rail near + far ties, 10-pack", "fasteners-hardware",
         "film", 1, "10-pack", 10.34, 10.34, "McMaster-Carr", part_no="96016A501", modeled_const="FP_LIFT_THUMB_HEAD_D/FP_LIFT_THUMB_HEAD_H", url="https://www.mcmaster.com/96016A501/",
         spec="4 of 10: 2 per left rail — near end from the cargo-door side through the saddle seat's welded side plate (1/4in) into an M6 tap in the 3.3mm web (0.35mm passes inside, F9 View D); far end UP through the L bracket's bottom leg (6.35mm) into an M6 tap in the 5.08mm bottom flange, tip 1.4mm under the roller track — the only far fixing (F10). Hand-tight, no tools. 2026-12-13: $10.34 / 10.",
         datasheet="eng-specs/96016A501_Plastic-Head Thumb Screws.pdf"),
    Part("nut-m6-nyloc", "M6×1.0 nylon-insert locknut, 18-8 SS, 10mm × 6mm", "fasteners-hardware",
         "film", 8, "ea", 11.25 / 58, 11.25 / 58, "McMaster-Carr", part_no="93625A250", modeled_const='FASTENERS["93625A250"]', url="https://www.mcmaster.com/93625A250/",
         spec="Nyloc on the clevis-base screws (8). Shared 100-pack (93625A250, 18-8, 10mm × 6mm, $11.25, checked 2026-12-13 — replaces the medium-strength-steel 90576A115) with water, spray and electrical (58 used; the tray seam moved to 316, 2026-12-22).",
         datasheet="eng-specs/93625A250_18-8 Stainless Steel Nylon-Insert Locknut.pdf"),
    Part("fp-br-rail-screw", "M8×1.25 × 12 flat-head (90° countersunk) hex-drive screw, 18-8 SS — rail ends → seats", "fasteners-hardware",
         "film", 12, "ea", 16.99 / 12, 16.99 / 12, "McMaster-Carr", part_no="92125A280", modeled_const='FASTENERS["92125A280"]', url="https://www.mcmaster.com/92125A280/",
         datasheet="eng-specs/92125A280_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec="12 rail→seat (2 per seated rail end: BR + TR both ends, BL + TL stubs on their far-left flange seats; the left removables drop onto dowels), through the bottom flange, head flush, into the tapped seat — 12mm keeps the thread inside the 10mm seat. Head Ø16 × 4.4mm, 5mm hex. $16.99/25 → 1 pack (the J1 screws moved to the longer fp-j1-screw, 2026-12-20)."),
    Part("fp-j1-screw", f"M8×1.25 × {FP_J1_SCREW_L} flat-head (90° countersunk) hex-drive screw, 18-8 SS — J1 carriage plate → J1 spacer, 25-pack", "fasteners-hardware",
         "film", 12, "ea", 19.42 / 22, 19.42 / 22, "McMaster-Carr", "Bolt Depot", part_no="92125A284", modeled_const='FASTENERS["92125A284"]', url="https://www.mcmaster.com/92125A284/",
         datasheet="eng-specs/92125A284_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec=f"12 (3 per corner) of the one 25-pack shared with the light-trap F1 cap screws (10): from the carriage plate's rail side, head flush in its 90° csk, into the 6061 J1 spacer tapped M8 {FP_J1_TAP_DEPTH}mm deep. "
              f"{FP_J1_SCREW_L}mm (was 12) gives {FP_J1_SCREW_ENGAGE:g}mm of thread in the aluminum (≥1.5d) through the ¼in plate; the 12mm left only ~0.7d. "
              "McMaster 92125A284: head Ø16 × 4.4mm, 5mm hex (datasheet). $19.42/25 (checked 2026-12-20)."),
    Part("fp-rail-lip-bar", "6061-T6 aluminum square bar ¼ × ¼in, 8 ft — rail lips (one stick per lip, 2 lips per rail)", "aluminum",
         "film", 8, "8 ft bar", 12.12, 12.12, "McMaster-Carr", "Metal Supermarkets", part_no="9008K76", url="https://www.mcmaster.com/9008K76/",
         datasheet="eng-specs/9008K101_Multipurpose 6061 Aluminum Bar.pdf",
         dims="ORDER: 6061-T6 Al square bar 1/4 × 1/4in, 8 × 8 ft (McMaster 9008K76). CUT: BR/TR 2 × 86-5/8in (2200mm) each; BL/TL 79-9/16in (2021mm) + 6-15/16in (177mm) each", spec=f"Two lips per rail — one on the bottom flange at the toe, one hanging under the top flange — the faces the skate's guide rollers bear on (with the web) to react the roll couple both ways "
              f"(F2 Detail L, E5 Sections A-A/B-B). Pieces per lip: BR, TR {FP_LIP_YD1 - FP_LIP_YD0}mm; BL, TL removable {lip_pieces(True)[0][1] - lip_pieces(True)[0][0]}mm + stub {lip_pieces(True)[1][1] - lip_pieces(True)[1][0]}mm "
              f"— one 8 ft (2,438mm) stick per lip, 8 sticks (4 bought 2026-12-20 for the bottom lips; 4 more for the top lips). McMaster 9008K76 multipurpose 6061 square bar ¼in (+0.012/−0.008in), 96in +0.125/−0 (datasheet). $12.12 per 8 ft (checked 2026-12-20)."),
    Part("fp-rail-lip-screw", f"M3×0.5 × {FP_LIP_SCREW_L} flat-head (90° countersunk) hex-drive screw, 18-8 SS — rail lips → flanges, rack-back stops → webs, 100-pack", "fasteners-hardware",
         "film", 1, "pk", 8.77, 8.77, "McMaster-Carr", "Bolt Depot", part_no="92125A130", url="https://www.mcmaster.com/92125A130/",
         datasheet="eng-specs/92125A130_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf", modeled_const='FP_LIP_SCREW_L FASTENERS["92125A130"]',
         spec=f"{4 * sum(len(lip_screw_yds(a, b)) for left in (False, True) for a, b in lip_pieces(left)) + 8} of 100. RAIL LIPS ({4 * sum(len(lip_screw_yds(a, b)) for left in (False, True) for a, b in lip_pieces(left))}; 2 lips × top + bottom rail each side): "
              f"through each flange from its outer face (Ø3.4, 90° csk Ø6.5, head flush — up from below on the bottom lips, down from the top on the top lips) into the lip bar tapped M3 thru, the tip inside the bar; {FP_LIP_SCREW_END}mm from each piece end, ≤{FP_LIP_SCREW_PITCH}mm apart. "
              f"{FP_LIP_SCREW_L - FP_RAIL_WALL_T:.1f}mm of thread in the bar. RACK-BACK STOPS (8): 2 per stop, head flush in the rail web's outer face (Ø{FP_RACK_STOP_SCREW_CLR_D}, csk Ø{FP_RACK_STOP_SCREW_CSK}), {FP_RACK_STOP_SCREW_L - FP_RAIL_WEB_T:.1f}mm of thread in the block (Sheet F2 Detail S). Loctite 222. McMaster 92125A130 $8.77/100 (checked 2026-12-20)."),
    Part("fp-rail-lip-fab", "Rail lips — cut 12, match-drill at assembly with the guides fitted, countersink, tap (Sheet F2 Detail L)", "fabrication-labor",
         "film", 12, "ea", 8, 15, "Local fab",
         spec=f"Fab, est. — or by owner. Cut the 12 pieces. With the skate on its rail and both guide rollers fitted, clamp each lip against its guide over a feeler (guide play {FP_GUIDE_PLAY_SET[0]:g}–{FP_GUIDE_PLAY_SET[1]:g}mm), "
              "drill Ø2.5 through flange + bar together, open the flange to Ø3.4 + csk Ø6.5 on its outer face, tap the bar M3 thru, deburr, screw on; move the skate along and repeat."),
    Part("fp-guide-bearing", "Ball bearing 6001-2RS, 12mm bore × 28mm OD × 8mm wide, double sealed, stainless (KSM SS6001-2RS, Japan) — skate guide rollers", "bearings-motion",
         "film", 10, "ea", 12.75, 12.75, "MRO Supply", "McMaster-Carr", part_no="KSM SS6001-2RS", url="https://www.mrosupply.com/bearings/96617898_ss6001-2rs_ksm/",
         datasheet="eng-specs/4648K202_440C Stainless Steel Ball Bearing for Food and Beverage.pdf", modeled_const="FP_GUIDE_OD/FP_GUIDE_ID/FP_GUIDE_W", dims="Ø12 −0.008 × Ø28 −0.009 × 8 −0.005",
         spec=f"2 per skate (8) + 2 spare. Vertical axis, inside the channel between the web and a lip — they carry the roll couple (≈600 N each; static rating C0 ≈ {0.8 * FP_GUIDE_C0 / 1000:.1f} kN in 440C, fp_corner_load C5). "
              "Bore 12.000 −0.008, OD 28.000 −0.009, width 8.000 −0.005mm (datasheet; no load rating on it — C0 is the generic 6001 figure ×0.8 for 440C). KSM SS6001-2RS (made in Japan) at MRO Supply $12.75 each (checked 2026-12-22; McMaster 4648K202 $32.90) — same ISO 6001 envelope; the listing states stainless but not the grade, and an ISO normal-class width tolerance (0/−0.12) rather than McMaster's −0.005: confirm 440C at order.", note="2026-12-22: McMaster 4648K202 $32.90 → MRO Supply KSM SS6001-2RS $12.75 (−202)"),
    Part("fp-guide-pin-rod", "304 stainless rod Ø12mm, 1 ft (McMaster 1272T43) — guide-roller pins (8 × 20.5mm)", "fasteners-hardware",
         "film", 1, "1 ft rod", 31.95, 31.95, "McMaster-Carr", "Online Metals", part_no="1272T43", url="https://www.mcmaster.com/1272T43/",
         datasheet="eng-specs/1272T431_Multipurpose 304 Stainless Steel Rod.pdf", modeled_const="FP_GUIDE_PIN_D/FP_GUIDE_PIN_L",
         spec=f"8 pins {FP_GUIDE_PIN_L:g}mm long. Ø12.000 / −0.043 (h9) — too loose to press, so each pin is BONDED into its arm bore (Ø12.00 +0.02/+0.05, Loctite 638) and the guide's inner ring bonded on it (Loctite 641). $31.95 (checked 2026-12-20)."),
    Part("fp-guide-shim", "18-8 stainless shim washer 12mm ID × 18mm OD × 0.5mm, 25-pack — under each guide's inner ring", "fasteners-hardware",
         "film", 1, "pk", 8.58, 8.58, "McMaster-Carr", "Bolt Depot", part_no="98089A344", url="https://www.mcmaster.com/98089A344/",
         spec="8 of 25: between the bracket arm and the guide's inner ring, so the outer ring and seals run clear of the arm. 0.5 ±0.064mm thick, ID 12 ±0.3mm, OD 18 ±0.05mm (catalog). "
              "An ID at the low end will not pass the Ø12 pin — open it with a 12.2mm drill at assembly. The 18mm OD reaches past the 6001 inner-ring land (~16.7mm): check at assembly that the shim face does not rub the seal; if it does, turn the OD to 16mm. $8.58/25 (checked 2026-12-20)."),
    Part("fp-guide-bracket-bar", "6061 aluminum square bar 2 × 2in, 1 ft (McMaster 9008K53) — skate guide brackets (4 × 16mm slices)", "aluminum",
         "film", 1, "1 ft bar", 55.83, 55.83, "McMaster-Carr", "Metal Supermarkets", part_no="9008K53", url="https://www.mcmaster.com/9008K53/",
         datasheet="eng-specs/9008K531_Multipurpose 6061 Aluminum Bar.pdf", modeled_const="FP_GUIDE_ARM_W/FP_GUIDE_ARM_T",
         dims="ORDER: 6061 Al square bar 2 × 2in × 1 ft (McMaster 9008K53). CUT: 4 × 5/8in (16mm) slices", spec=f"4 C brackets, each a {FP_GUIDE_ARM_W}mm slice milled to the Sheet F3 Detail G profile (two {FP_GUIDE_ARM_T}mm arms off a ¼in spine). $55.83 (checked 2026-12-20)."),
    Part("fp-guide-bracket-fab", "Skate guide brackets — mill 4 C profiles, bore the pin holes, bond pins + guides (Sheet F3 Detail G)", "fabrication-labor",
         "film", 4, "ea", 25, 50, "Local fab",
         spec=f"Fab, est. — quote pending. Mill the C from the slice, bore 2× Ø12.00 +0.02/+0.05 pin holes square to the spine, drill + csk 2× Ø{FP_GUIDE_SCREW_CLR_D} in the spine; bond the pins in (Loctite 638), then each 6001-2RS inner ring on its pin over the shim (Loctite 641)."),
    Part("fp-guide-screw", f"M4×0.7 × {FP_GUIDE_SCREW_L} flat-head (90° countersunk) hex-drive screw, 18-8 SS — guide bracket → plate → J1 spacer, 100-pack", "fasteners-hardware",
         "film", 8, "ea", 14.53 / 8, 14.53 / 8, "McMaster-Carr", part_no="92125A198", modeled_const='FP_GUIDE_SCREW_L FASTENERS["M4x20-flat"]',
         url="https://www.mcmaster.com/92125A198/", datasheet="eng-specs/92125A198_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec=f"8 of 100 (2 per skate): through the bracket spine (csk Ø{FP_GUIDE_SCREW_CSK}, head Ø8 × 2.3mm flush) and the carriage plate into the J1 spacer, tapped M4 {FP_GUIDE_SCREW_TAP}mm deep with a bottoming tap (F4 View F). Loctite 243. 2.5mm hex, fully threaded. $14.53/100 firm (2026-12-29)."),
    Part("fp-retaining-compound-641", "Loctite 641 medium-strength retaining compound, 10 mL (0.34 fl oz)", "adhesives-finishes",
         "film", 1, "bottle", 33.78, 33.78, "McMaster-Carr", part_no="91458A520", url="https://www.mcmaster.com/91458A520/",
         spec="Bonds each guide roller's inner ring on its Ø12 pin (removable with heat). $33.78 (checked 2026-12-21).",
         datasheet="none published: McMaster lists no spec sheet (2026-12-21)"),
    Part("fp-retaining-compound-638", "Loctite 638 high-strength retaining compound, 10 mL (0.34 fl oz)", "adhesives-finishes",
         "film", 1, "bottle", 25.36, 25.36, "McMaster-Carr", part_no="91458A433", url="https://www.mcmaster.com/91458A433/",
         spec="Bonds the h9 pins into the bracket arms (slip fit, Sheet F3 Detail G). $25.36 (checked 2026-12-21).",
         datasheet="none published: McMaster lists no spec sheet (2026-12-21)"),
    Part("corner-l-plate", "Corner gusset 304 SS (clevis mount) — ¼in flat L-plate", "steel-structural",
         "film", 1, "2 ft bar", 88.23, 88.23, "Online Metals", "Metal Supermarkets", part_no="4418", url="https://www.onlinemetals.com/en/buy/stainless-steel/0-25-x-6-stainless-rectangle-bar-304-304l/pid/4418", dims="ORDER: 304/304L flat bar 1/4 × 6in × 2 ft (Online Metals #4418). CUT: 4 flat L's, 5-7/8in overall × 3-15/16in arms (150 × 100mm)",
         note="2026-12-22: Metal Supermarkets → Online Metals #4418 304/304L 1/4 × 6in, 2 ft, $88.23, LA pickup (−54). 2026-12-22: Metal Supermarkets 304 True Bar 0.250 × 6.000in, 2 ft, $142.29 firm (4 L's nested; was est. $60–110)",
         spec='LASER/WATERJET-CUT ¼" 304 SS FLAT L-GUSSET (two 100mm arms, 150mm overall) — the frame-corner ↔ clevis mount, lying FLAT on the film-frame back and bolting to BOTH frame members (both legs coplanar in the frame plane). Supersedes the stock 4×4×¼ bent ANGLE (2026-10-21): the angle\'s second leg fouled the cross-slide/carriage packaging, so the mount is a FLAT plate in the frame plane. Carries the concentrated corner load in STEEL, not aluminum; stainless for the cyanotype splash zone + galvanic match to the stainless clevis. NOT expendable (the perimeter angle stays expendable 6061). Cut J5 (2× M6 to the frame, per member) + J4 (the clevis mount). MATERIAL est: a ~152×152 blank of ¼" 304 plate ≈ 0.25 ft² (MetalsDepot ¼" 304 ≈ $30/ft² → ~$8/pc) + 2D laser/waterjet cut — re-quote the cut at purchase (fab deferred).'),
    # — Film Plane Frame (1,046) —
    Part("alu-angle-2x2", 'Aluminum angle 2"×2"×1/8" (6061-T6, plain) — 16 ft lengths', "aluminum",
         "film", 3, "16 ft length", 176.06, 176.06, "Online Metals", "Metal Supermarkets",
         url="https://www.onlinemetals.com/en/buy/aluminum/2-x-2-x-0-125-aluminum-angle-6061-t6/pid/987",
         dims="ORDER: 6061-T6 Al angle 2 × 2 × 1/8in, 3 × 16 ft. CUT: 2 × 164-5/16in (4174mm) (one per length) + 2 × 77-11/16in (1973mm) (from the third)", spec="6061-T6 angle (NOT 2024/7075 — corrosion + weldability). PLAIN mill finish (NOT anodized) — the film-plane PERIMETER FRAME, EXPENDABLE (inspect-annually / replace-on-pitting; bare 6061 pits sooner than anodized in the splash zone, so a shorter interval — anodizing is an option for longer life). 1/8in wall — frame sag is optically irrelevant at f/1041 and the ACM backing carries flatness, so only the wall is thinned; the 2in leg (the capture channel) is kept. SPLICE-FREE cut plan from 3× 16 ft (192\") lengths: 2 lengths → the two horizontal edges (4,174mm each, one per length, ~700mm offcut); 1 length → both vertical edges (1,973mm ×2 from one 16 ft). No mid-span splices — only the 4 corner joints are welded/bolted. Metal Supermarkets 192\" @ $176.06 (2026-07-31). One frame — re-order to replace.",
         note="2026-12-22: Online Metals 2 × 2 × 1/8in 6061-T6, 16 ft, $176.06 (Grainger 897KP0 is 12 ft — too short for the 164-5/16in members; Metal Supermarkets 16 ft is 1/4in wall). Expendable plain-6061; add 16ft lengths if pre-buying spares."),
    Part("dibond-acm-film", "Dibond ACM panel 3mm (black), 4×8 sheet", "plastics-sheet",
         "film", 4, "sheet", 95, 95, "Central Coast Plastics", "TAP Plastics",
         spec="4× 48×96\" black 3mm ACM sheets as full-height VERTICAL STRIPS (Option A) — 3 vertical butt seams, splice-battened behind; no horizontal seam (the 1,973mm frame height fits one 2,438mm sheet). 16 blind relief holes, 8mm dia × 2mm deep, in the back at the J5 screw tips (Sheet F8 D). Covers the {{fact:film_frame_width_mm}}×{{fact:film_frame_height_mm}}mm frame (4,174 ÷ 1,219 → 4 strips). 3mm (the black-stocked thickness) is slightly less stiff but flatness is carried by the 6061 frame + clamps and is optically irrelevant at f/1041. SUPPLIER: Curbell Plastics does NOT stock black ACM/Dibond (confirmed 2026-08-03 — cannot supply; do not re-source there); black via Central Coast Plastics / TAP Plastics. Price TBC ($95/sheet placeholder, qty 4)."),
    Part("fp-j5-screw", "M6×1.0 × 10 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A234, 50-pack) — J5 corner gusset → frame (16)", "fasteners-hardware",
         "film", 1, "pack-50", 10.90, 10.90, "McMaster-Carr", "Bolt Depot", part_no="92125A234", modeled_const='FASTENERS["92125A234"]', url="https://www.mcmaster.com/92125A234/",
         datasheet="eng-specs/92125A234_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",
         spec=f"J5, 4 per corner × 4 = 16: from the gusset (back) side, head (Ø12 × 3.3mm, 4mm hex — datasheet) countersunk in the {CORNER_PLATE_T}mm ¼in 304 gusset to sit 0.5mm below the plate face, through the {FP_ANGLE_T}mm 6061 in-plane frame leg into an M6 press-fit nut (fp-j5-nut). "
              f"Plate {CORNER_PLATE_T} + leg {FP_ANGLE_T} = {CORNER_PLATE_T + FP_ANGLE_T:.2f}mm, so the 10mm screw sunk 0.5mm stands {10 + 0.5 - CORNER_PLATE_T - FP_ANGLE_T:.1f}mm past the leg's image-side face, into a blind relief hole in the ACM ({FP_J5_RELIEF_D}mm dia × {FP_J5_RELIEF_DEPTH}mm deep, from its back; Sheet F8 D). $10.90/50 (checked 2026-12-20)."),
    Part("fp-j5-nut", "M6×1.0 flush-profile press-fit nut, 18-8 SS, for ≥3.18mm panel (McMaster 94674A609, PEM F-M6-3, 10-pack) — J5 frame leg (16)", "fasteners-hardware",
         "film", 2, "pack-10", 11.00, 11.00, "McMaster-Carr", "PennEngineering", part_no="94674A609", url="https://www.mcmaster.com/94674A609/",
         datasheet="eng-specs/94674A609_Flush-Mount Press-Fit Nut for Sheet Metal.pdf",
         spec=f"16 used (J5): pressed into the {FP_ANGLE_T}mm (1/8in) 6061 in-plane frame leg from the image side — hex head 9.5mm across × 0.8mm, 3.05mm overall, so it sits flush on both faces of the leg (catalog); 8.7mm hole; 6061-T6 is under the B70 max panel hardness. "
              "The leg is the nominal 1/8in, equal to the 3.18mm minimum panel. The J5 M6×10 flat-head (fp-j5-screw) threads in from the gusset side. 2 × 10-packs at $11.00 (checked 2026-12-20; the non-flush 92002A620 was rejected — its collar stands 1.87mm proud)."),
    Part("wall-seat-saddle-8mm", "Wall-seat saddle 8mm A36 plate (ICP-11)", "steel-structural",
         "film", 1, "sheet", 160, 160, "Metal Supermarkets",
         dims="ORDER: A36 HR plate 5/16 × 24 × 22in. CUT (laser/plasma): 4 back-plates 5-7/8in × 7-1/16in, 4 exterior plates 5-7/8in × 5-1/2in, 2 upstands 1-7/8in × 1-15/16in + 2 at 2-3/16in × 1-15/16in (left), 4 gusset triangles 4-5/16in × 4-3/4in, 2 stub gussets 3-1/8in × 1-9/16in",
         spec="8mm A36 mild-steel plate, 610×560mm (24×22in) — nests all 4 saddles' back-plates (150×180), exterior plates (150×140), upstands (2 at 48×50, 2 left at 56×50) and gusset triangles (110×120) + the stub-seat gusset triangles (80×40) (Sheets F9, F10). Laser/plasma cut to the piece dims; weld by owner ($0 labor). QUOTE NEEDED — local metal/fab shop, not online. $160 placeholder (4 saddles + 2 far-left brackets nest in one sheet) pending quote."),
    Part("wall-seat-saddle-10mm", "Wall-seat saddle 10mm A36 plate (ICP-11)", "steel-structural",
         "film", 1, "sheet", 68, 68, "Metal Supermarkets",
         dims="ORDER: A36 HR plate 3/8 × 24 × 7in. CUT (laser/plasma): 2 seats 1-7/8in × 4-5/16in + 2 left seats 2-3/16in × 4-5/16in, 2 far-left flanges 5-5/16in × 3-15/16in, 2 stub seats 3-1/8in × 1-9/16in",
         spec="10mm A36 mild-steel plate, 610×170mm (24×7in) — nests the 4 saddle seats (2 at 48×110, 2 left at 56×110) + the 2 far-left flanges (135×100) and their stub seats (80×40) (Sheets F9, F10). Cut to size; weld by owner ($0 labor). QUOTE NEEDED — local metal/fab shop, not online. $68 placeholder (scaled from the 6-saddle $102 line at 4/6) pending quote."),
    Part("powder-coat-batch", "Powder coat, flat black — one batch (lot charge) — film-plane wall saddles + far-left brackets", "adhesives-finishes",
         "film", 0.1, "lot", 100, 300, "Local powder coater",
         spec="ONE powder-coat batch, flat black (or texture black), for the dry mild steel that is shop-welded, drilled and then bolted in: the walkway (16 cantilever brackets, reinforcing/transition plates on the room side, the right cantilever frame + arms, wall cleats + combined corner plates, 5 floor-leg brackets), the film-plane wall-seat saddles + far-left flange brackets (A36), and the IBC frame (uprights, rings, front bars, cleats, hangers, feet) if it is shop-built as bolt-up subassemblies that fit the coater's oven (otherwise the IBC frame is primed + painted like the panel: panel-primer / panel-paint). Every hole drilled and every weld done BEFORE coating; mask the tapped threads, the M6 rivet-nut holes and the M12 bearing/faying faces. Touch up site-drilled holes, chips and the #12 self-driller heads with the 7776830 flat-black aerosol. Painted instead (Rust-Oleum Clean Metal Primer + 7776502 flat black): the hinged-panel leaf frame + drum cage (its W5 stitch gaps are Sikaflex-filled before priming, which a ~400°F cure would destroy), the door frame + boxes and the pivot (cut/match-drilled and fitted on site), the walkway's exterior reinforcing plates + floor sub-plates, the stay anchor plates, the light-trap rivet ring + mount plates, the shelf backing plates and the power-panel pan. Lot charge est. $100–300 (one batch, local powder coater; quote at fab). Shares: walkway 0.5, IBC frame 0.4, film saddles 0.1.",
         note="2026-12-21: new (owner pick, paint vs powder) — est., quote at fab"),
    Part("bolt-m12x70-flush", "M12×70 countersunk socket screw, class 10.9 alloy steel, zinc (McMaster 91263A945)", "fasteners-hardware",
         "film", 8, "ea", 5 * 10.60 / 25, 5 * 10.60 / 25, "McMaster-Carr", part_no="91263A945", modeled_const='FASTENERS["91263A945"]',
         url="https://www.mcmaster.com/91263A945/", datasheet="eng-specs/91263A945_Zinc-Plated Alloy Steel Hex Drive Flat Head Screw.pdf",
         spec="ICP-12 wall-seat saddles at the two near left corners, 4 per saddle. Grip 8 + 30 + 8 = 46mm. Head flush in a 90° countersink in the 5/16in or 8mm outside plate, so the cargo door folds right back; nut inside. Head Ø24 × 6.5mm, 8mm hex key; 90 N·m at the nut. Class 10.9 is from the McMaster product page (2026-12-25), not the drawing. $10.60/5 (checked 2026-12-25) → 5 packs for the 25 (door 4 / film 8 / walkway 13), no spares."),
    Part("bolt-m12x75", "M12×75 hex through-bolt, class 8.8 zinc, partial-thread (McMaster 91280A734)", "fasteners-hardware",
         "film", 12, "ea", 8 * 17.93 / 80, 8 * 17.93 / 80, "McMaster-Carr", part_no="91280A734", modeled_const='FASTENERS["91280A734"]',
         url="https://www.mcmaster.com/91280A734/",
         spec="ICP-12 wall-seat saddle through-bolts at the right-hand end (4/saddle × 2 + 4 spare = 12; grip 8 + 30 + 8 = 46mm, head outside with the 2 shims under it, nut inside ~5.7mm past it as before). The far-left flange brackets use bolt-m12x55. " + "M12×75 (McMaster 91280A734), the ONE wall-bolt length (2026-12-20 consolidation; the M12×70 91280A732 and the fully-threaded M12×75 91280A010 retired): every M12 wall through-bolt clear of the folded cargo doors is M12×1.75 × 75, class 8.8 zinc, ISO 4014 partial thread (30mm thread, so the thread starts 45mm under the head), 19mm hex × 7.5mm. The two shim washers budgeted per bolt sit UNDER THE HEAD (the exterior side, where the heads are) so the interior stick-out of nut + tail is exactly the M12×70's — nothing moves inside the container. $17.93/10 → 8 packs for the 80 (shared ibc-frame 16 / film 20 / walkway 52), 2 spare.",
         datasheet="eng-specs/91280A734_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("bolt-m12x55", "M12×1.75 × 55 hex head, class 8.8, fully threaded (McMaster 91280A727, 10-pack)", "fasteners-hardware",
         "film", 1, "pack-10", 13.90, 13.90, "McMaster-Carr", part_no="91280A727", modeled_const='FASTENERS["91280A727"]',
         url="https://www.mcmaster.com/91280A727/", datasheet="eng-specs/91280A727_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf",
         spec="8 used, 2 spare: the 2 far-left flange brackets → far wall, 4 each, from INSIDE into the tapped exterior plate (far-ext-plate-13mm), so nothing stands behind the folded cargo door. Split + flat washer under the head; 3/8in flange + 30mm wall, then 10.5mm of thread in the plate, tip 2.2mm short of its outer face. Loctite 243, 60 N·m. Head 19mm hex × 7.5mm, class 8.8 and full thread from the drawing. Finish NOT on the drawing: the other 91280A parts are listed as zinc, so confirm zinc when ordering. $13.90 per 10 (checked 2026-12-25)."),
    Part("far-ext-plate-13mm", "Far-left exterior plate, 1/2in A36, tapped 4× M12 (2 off)", "steel-structural",
         "film", 1, "lot", 24, 24, "Metal Supermarkets",
         dims="ORDER: A36 HR plate 1/2 × 6 × 9in. CUT: 2 plates 5-5/16in × 3-15/16in",
         spec="One behind each far-left flange bracket (Sheet F10): 135×100×12.7mm, 4× M12×1.75 tapped through, zinc-rich primed (keep the threads clean). MEASURE the gap behind the folded far cargo door before cutting: 5mm is left as drawn. QUOTE NEEDED — $24 placeholder, scaled by weight from the 3/8in saddle plate."),
    Part("wall-bolt-sealant", "Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (2 cartridges, shared)", "adhesives-finishes",
         "film", 24, "bolt", 2 * 14.12 / 121, 2 * 14.12 / 121, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Film-plane share (the 16 saddle + 8 far-left bracket bolts = 24 of the 121 exterior wall bolts; at the far-left plates it also fills the open thread ends) of the 2 sealant cartridges: a bead round each hole on the exterior skin before the exterior plate goes on, and round the head + washer after torquing — see the ibc-frame wall-bolt-sealant line for the full spec. Sikaflex-1a 6937T93, $14.12/cartridge (checked 2026-12-21).",
         note="2026-12-19: new share (the film-plane wall bolts were not sealed). 2026-12-21: Sikaflex-1a 6937T93 firm $14.12 × 2 (was est. $10–15)"),
    Part("sikaflex-primer", "Sikaflex primer, 3.4 fl oz bottle (1 bottle, shared)", "adhesives-finishes",
         "film", 24, "bolt", 52.53 / 121, 52.53 / 121, "McMaster-Carr", part_no="7442A31", url="https://www.mcmaster.com/7442A31/",
         spec="Film-plane share (24 of the 121 exterior wall bolts) of the one primer bottle, wiped on the zinc bolt head + washer before the Sikaflex-1a bead — see the ibc-frame sikaflex-primer line. McMaster 7442A31, $52.53 (checked 2026-12-21).",
         note="2026-12-22: new — primer under the Sikaflex-1a beads on galvanized / zinc surfaces"),
    Part("film-wall-sleeve", "Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube", "fasteners-hardware",
         "film", 3, "ft", 103.50 / 8, 103.50 / 8, "McMaster-Carr", part_no="7767T236",
         url="https://www.mcmaster.com/7767T236/",
         spec="Low-carbon steel DOM mechanical tube, 1in OD × 0.188in wall (Ø15.9mm bore clears M12). Cut into 24 sleeves, one on every film-plane wall through-bolt (16 saddle + 8 far-left flange), each cut to the MEASURED corrugation hollow (~28.4mm = 30mm depth − 1.6mm sheet) so the 90 N·m preload clamps plate-sleeve-sheet instead of collapsing the corrugation. McMaster 7767T236, $103.50 per 8 ft (2026-11-22): 2 sticks (16 ft) cover all 121 sleeves (IBC 28, film 24, walkway 65, door-frame tabs 4; ~12.3 ft incl. kerf); 3 ft of that is allocated here (24 × ~30mm with kerf = 0.72 m).",
         datasheet="eng-specs/7767T236_Low-Carbon Steel Round Tube.pdf"),
    Part("nut-m12-plain", "M12 hex nut, plain", "fasteners-hardware",
         "film", 20, "ea", 38.34 / 113, 38.34 / 113, "McMaster-Carr", part_no="90591A181", modeled_const='FASTENERS["90591A181"]', url="https://www.mcmaster.com/90591A181/", spec="Plain hex nut — the 20 film saddle wall bolts (12 M12×75 incl. 4 spare, 8 M12×70 countersunk), + split lock washer; the far-left bolts thread into their exterior plate. Shared 3× 50-pack ($12.78/50; 113 used: ibc-frame 28 / film 20 / walkway 65). Pitch M12×1.75 coarse — confirmed vs 90591A181 PDF 2026-07-29.",
         datasheet="eng-specs/90591A181_Zinc-Plated Steel Hex Nut.pdf"),
    Part("washer-m12-flat", "M12 flat washer, zinc", "fasteners-hardware",
         "film", 80, "ea", 38.84 / 373, 38.84 / 373, "McMaster-Carr", part_no="91166A290", modeled_const='FASTENERS["91166A290"]', url="https://www.mcmaster.com/91166a290/", spec="Flat washers, the 28 film wall-sandwich bolts — 1 under the nut of each of the 8 countersunk saddle bolts, 1 under the head of each of the 8 far-left M12×55, 4/bolt on the other 12 (saddles: 1 functional each end + two shims under the head (exterior) on the M12×75 wall bolts, so the interior stick-out is the M12×70's; add a third only if the measured corrugation is shallower). Shared 4× 100-pack ($9.71/100; 373 used: ibc-frame 104 / film 80 / walkway 189).",
         datasheet="eng-specs/91166A290_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("washer-m12-split", "M12 split lock washer, zinc", "fasteners-hardware",
         "film", 28, "ea", 23.94 / 156, 23.94 / 156, "McMaster-Carr", part_no="91202A246", modeled_const='FASTENERS["91202A246"]', url="https://www.mcmaster.com/91202A246/", spec="Split lock washer — under each nut of the 20 film saddle bolts, and under the head of the 8 far-left M12×55. Shared 2× 100-pack ($11.97/100; 156 used: ibc-frame 36 / film 28 / walkway 85 / swing 7).",
         datasheet="eng-specs/91202A246_Zinc-Plated Steel Split Lock Washer.PDF"),
    # Every M12 through-bolt (wall bolts + CJ) locks with a plain nut + split washer; the front-bar cleats are screwed (ibcf-bc-screws).
    # ═══ clamp (film-clamp-mechanism-report §4) — the muslin MAGNETIC MOUNT; split out of FILM; itemized,
    # sums to the FILM muslin-mount lines. SKUs owner-sourced (estimate bands until firmed). ═══
    Part("muslin-magnet", "Threaded encased ceramic disc magnet, 42mm OD × 9mm, M6 × 1 stud, powder-coated steel case (McMaster 5819K127)", "fasteners-hardware",
         "clamp", MAG_N_TOTAL + 8, "ea", 5.61, 5.61, "McMaster-Carr", "Total Element", part_no="5819K127", url="https://www.mcmaster.com/5819K127/",
         note="price 2026-12-02 (McMaster 5819K127, $5.61 ea). Backup supplier (owner 2026-12-23): Total Element 43 × 6.1mm rubber-coated N52 pot magnet, M6 × 15mm stud, 33.5 lb, $37.23 per 8-pack at 5–9 packs ($4.65 ea) — a different magnet (Ø43 × 6, neodymium), so a geometry + pull-test change if adopted",
         spec=f"Holds the muslin to the receptive strip — {MAG_N_TOTAL} on all four edges + 8 spares. Ceramic C8 in a powder-coated steel case (no bare metal in the sensitizer), 21 lbf max pull on bare iron in direct contact, 120 °F max. The M6 stud points toward the pinhole and takes a handling knob (muslin-magnet-knob). Requirement: ≥7 N (1.6 lbf) on the receptive strip THROUGH one layer of muslin (film-clamp-mechanism-report §3.3) — pull-test a sample first; the 32mm 5819K118 (9 lbf, $4.06) only if the test shows margin.",
         datasheet="eng-specs/5819K127_Encased Ceramic Magnet.pdf"),
    Part("muslin-magnet-knob", "Two-arm knob, M6 × 1 female thread (McMaster 65035K26)", "fasteners-hardware",
         "clamp", MAG_N_TOTAL + 8, "ea", 1.80, 1.80, "McMaster-Carr", part_no="65035K26", url="https://www.mcmaster.com/65035K26/",
         note="price 2026-12-02 (McMaster 65035K26, $1.80 ea)",
         spec="Screws onto each magnet's M6 stud (10mm) — blind M6 × 1 thread 12mm deep, 29mm two-arm span, 19mm long (McMaster drawing). Places and lifts the magnet by feel under the safelight.",
         datasheet="eng-specs/65035K26_Two Arm Knob.pdf"),
    Part("muslin-magnet-tape", "Magnet-receptive sheet, rubber + iron oxide, adhesive back, 0.03in × 24-3/8in (McMaster 1086N12)", "adhesives-finishes",
         "clamp", 4, "ft", 10.05, 10.05, "McMaster-Carr", part_no="1086N12", url="https://www.mcmaster.com/1086N12/",
         note="price 2026-12-02 (McMaster 1086N12, $10.05/ft)",
         spec=f"Cut with scissors into 50mm strips across the 24-3/8in width (one foot of sheet = 6 strips × 619mm; 4 ft = 24 strips); ~21 strips laid end to end cover the {MAG_TAPE_LEN/1000:.1f} m of muslin edge on the ACM. Smooth black rubber face (nonmetallic) — no steel in the sensitizer. Indoor-rated, 0–160 °F. 2 ft = 24 strips. $10.05/ft (checked 2026-12-09, catalog spec: 0.03 ±0.002in × 24-3/8in, black, adhesive back, 50 ft max continuous).",
         datasheet="eng-specs/1086N12_Magnet-Receptive Sheet (catalog page).png"),

    # ═══ lightlock (hinged-panel §8 housing + drum row) — housing + drum + metal caps + lap joints + seals + handle;
    # sums to costing.LIGHTLOCK. Metal-cap / lap-joint / edge-channel / drum-brush redesign 2026-08 —
    # the Al-plate / rim-angle / DP8010 / edge-channel / stile prices are flagged ESTIMATES (firm at
    # the Aug-2026 re-price); rivets + drum-brush are confirmed SKUs. ═══
    Part("ll-hdpe-housing", "3/16\" UV-stab HDPE sheet, black — 48×96 (×2)", "plastics-sheet",
         "lightlock", 2, "sheet", 184.99, 184.99, "US Plastic Corp", "TAP Plastics", part_no="46685",
         url="https://www.usplastic.com/catalog/item.aspx?itemid=136962&catid=705",
         spec=f"Ø800 fixed housing shell, 3/16\" (≈5mm) UV-stab HDPE — NOT a welded tube: two 100° arc panels ({math.radians(100) * LT_HOUSING_R:.0f} developed × {LT_CAGE_TOP - LT_CAGE_BOT:.0f}mm, beam outer face to outer face) that slide into the 4 H-mullions, one panel per 4×8 ft sheet (light-trap Sheet 2); the sill/header band pieces cut lengthwise from the two ~{48 * 25.4 - math.radians(100) * LT_HOUSING_R:.0f}mm offcuts, which also give the chem-shelf edge-lip strips (3/16in × 33mm: 1 × 610 + 2 × 187mm). 2 sheets. US Plastics 46685 $184.99/sheet. Catalog checked 2026-12-09: black HDPE 3/16in × 48 × 96in, 30 lb (the listing does not state UV stabilization — confirm at order)."),
    Part("ll-pp-drum", "1/8\" black HDPE sheet — 48×96 (×2)", "plastics-sheet",
         "lightlock", 2, "sheet", 123.34, 123.34, "US Plastic Corp", "TAP Plastics", part_no="46684",
         url="https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705",
         spec=f"Ø{2 * LT_DRUM_OR:.0f} revolving drum C-shell (280° blank {math.radians(LT_SHELL_ARC) * LT_DRUM_OR:.0f} × {LT_DRUM_HEIGHT:,.0f}mm) — the blank is wider than a 48in sheet, so it is cut as two {math.radians(LT_SHELL_ARC) * LT_DRUM_OR / 2:.0f}mm half-blanks, one per 4×8 ft sheet, joined by an extrusion-welded butt seam at mid-arc (clear of the brush-holder lines; welded flat before rolling, light-trap Sheet 3). A light-tight cover over the steel/Al structure; its 1/8\" is non-structural (lighter = easier revolve, less bearing load). The 2 end caps are 5/16in 6061-T651 aluminum (ll-caps-al), since they carry the stub-shaft hubs into the SKF 6215 bearings. US Plastics 46684 $123.34/sheet. Catalog checked 2026-12-09: black HDPE 1/8in × 48 × 96in, 20 lb."),
    Part("ll-caps-al", "5/16in (0.313in) 6061-T651 aluminum plate, 2 pieces 30 × 30in — 2 drum caps (Ø749)", "aluminum",
         "lightlock", 1, "lot", 884.76, 884.76, "Metal Supermarkets", "Online Metals",
         dims="ORDER: 6061-T651 Al plate 5/16 × 30 × 30in, 2 pieces. CUT: 2 × Ø29-1/2in discs (Ø749mm), waterjet", spec=f"Both drum end caps (5/16in = 7.94mm 6061-T651, Ø749) — waterjet 2 discs from the two 30 × 30in (762mm) plates; TOP cap: {LT_STUB_FLANGE_BOLT_N}× Ø9 countersunk on Ø{LT_STUB_FLANGE_PCD:g} PCD (stub flange); BOTTOM cap: Ø{LT_LSTUB_SPIGOT_D} H7 spigot bore + {LT_LSTUB_BOLT_N}× Ø9 countersunk on Ø{LT_LSTUB_PCD:g} PCD (plain stub end face) + the 280° rim-angle rivet holes. STRUCTURAL: carry the bolted stub-shaft flanges into the SKF 6215 bearings. MATERIAL firm: Metal Supermarkets T651 0.313in, 2 pieces $884.76 (owner quote 2026-12-17); the waterjet cut is NOT in this line — quote it with ll-fabrication.", note="PRICE-VERIFY (Aug-2026 re-price)"),
    Part("ll-rim-angle", f"1 × 1 × 1/8in 6061-T6 Al angle, 8 ft (Grainger 2EYP1) — ORDER 2 (one per rolled rim ring, R{LT_CAP_OD / 2:g})", "aluminum",
         "lightlock", 2, "ea", 12.47, 12.47, "Grainger", "Metal Supermarkets", part_no="2EYP1", url="https://www.grainger.com/product/2EYP1", datasheet="listing: Grainger 2EYP1 (mfr 61A.125X1-96) — 6061-T6 Al equal-leg angle 1 × 1 × 1/8in, 8 ft, round leg edges, inside legs 7/8in, yield 40 ksi, AMS QQ-A-200 / ASTM B308; no PDF (2026-12-22)", dims="ORDER: 6061-T6 Al angle 1 × 1 × 1/8in × 8 ft (Grainger 2EYP1), 2 sticks. CUT: 1 × ~80-11/16in (2050mm) per stick, rolled to R14-3/4in",
         spec=f"2 rolled rim-angle rings (1 × 1 × 1/8in = 25.4 × 25.4 × 3.2mm 6061-T6, R{LT_CAP_OD / 2:g} = cap OD/2) — the shell→cap lap-joint standing lip, riveted to both Al caps over the 280° arc, less a {LT_RIM_STILE_GAP}mm gap at the pull-handle stile that is cut after rolling (light-trap Sheet 4). Each ring is a 280° arc ≈ 1,845mm plus ~200mm of straight lead-in/tail for the roller ≈ 2,050mm, so one 8 ft (2,438mm) stick per ring (~390mm more roller lead than needed). The SAME section and alloy as the channel strips (ll-channel-strip) and the corner-zone ribs (panel-corner-stiffener): all seven sticks are one Grainger 2EYP1 order (6061-T6, 1 × 1 × 1/8in, 8 ft, mfr 61A.125X1-96, ASTM B308; catalog checked 2026-12-09, no drawing published). $12.20 per 8 ft (checked 2026-07-29; re-check at order). An 8 ft stick is oversize to ship: store pickup. Rolling on ll-fabrication.",
         note="2026-12-21: one 2EYP1 order for all 1 × 1 × 1/8in Al angle (was Metal Supermarkets 2 × 84in @ $56.46)"),
    Part("ll-bearing-rings", "External retaining ring for Ø75mm shaft, pack — McMaster 90154A895 (SKF 6215 inner races)", "fasteners-hardware",
         "lightlock", 1, "pack", 8.11, 8.11, "McMaster-Carr", part_no="90154A895", url="https://www.mcmaster.com/90154A895/",
         spec="Axial retention for the 2× SKF 6215. INNER race — EXTERNAL retaining rings on the Ø75 stub shafts (McMaster 90154A895, for OD 75mm, $8.11/pack (checked 2026-12-18) — shaft groove Ø72.0 × 2.65mm, ring 2.5mm): 3 total = 2 on the LOWER shaft (both sides, floating bearing captive) + 1 drum-side on the UPPER shaft. The UPPER shaft's beam-side clip is REPLACED by an END-RETAINER PLATE (Ø90 × 4mm mild-steel disc, ≈$3 blank, central Ø10.5 c'bore) bolted by 1× M10×25 hex-head screw (ll-csk-m10x25) into a tapped hole in the shaft end — its rim clamps the inner-race face so the drum's hanging load runs through a bolted member, not a lone circlip (transport-shock robust). OUTER race — 1× INTERNAL retaining ring in the Ø130 upper-ring bore (LOCATED upper bearing, beam side; McMaster 98455A170, for ID 130mm, $7.59/pack (checked 2026-12-18) — bore groove Ø134.0 × 4.15mm, ring 4.0mm). The LOWER bearing FLOATS (plain Ø130 H7 bore, no ring). This row = the external rings ($8.11/pack); the internal ring is ll-bearing-ring-int, the end-retainer plate ll-end-retainer-plate.", note="2026-12-22: split — one orderable item per row: the internal ring + end-retainer plate moved to their own rows. confirmed 2026-08-25 (SKUs 90154A895 + 98455A170, verified vs datasheets)",
         datasheet="eng-specs/90154A895_External Retaining Ring.pdf"),
    Part("ll-bearing-ring-int", "Internal retaining ring for Ø130mm bore, pack — McMaster 98455A170 (upper SKF 6215 outer race)", "fasteners-hardware",
         "lightlock", 1, "pack", 7.59, 7.59, "McMaster-Carr", part_no="98455A170", url="https://www.mcmaster.com/98455A170/", datasheet="eng-specs/98455A170_Internal Retaining Ring.pdf",
         spec="1 used: locates the upper bearing's outer race in the Ø130 upper-ring bore (beam side) — bore groove Ø134.0 × 4.15mm, ring 4.0mm. $7.59/pack (checked 2026-12-18).",
         note="2026-12-22: split — one orderable item per row: split from ll-bearing-rings"),
    Part("ll-end-retainer-plate", "Upper end-retainer plate blank — mild steel Ø90 × 4mm disc (Ø10.5 c'bore)", "steel-structural",
         "lightlock", 1, "ea", 3, 3, "Local fab",
         spec="Replaces the upper shaft's beam-side clip: a Ø90 × 4mm mild-steel disc with a central Ø10.5 counterbore, bolted by 1× M10×25 (ll-csk-m10x25) into the tapped shaft end so its rim clamps the inner race. ≈$3 blank (cut from shop offcut).",
         note="2026-12-22: split — one orderable item per row: split from ll-bearing-rings"),
    Part("ll-skf-bearing", "SKF 6215-2RS1/C3 sealed bearing (C3 internal clearance)", "bearings-motion",
         "lightlock", 2, "ea", 60.59, 60.59, "Bearings Direct", "McMaster-Carr", part_no="6215-2RS", url="https://bearingsdirect.com/6215-2rs-ball-bearing-75x130x25-sealed-6215-2nse/", datasheet="eng-specs/6215-2RS1 - Deep groove ball bearings _ SKF.pdf", spec="Top and bottom (drum rotation). Ø75 bore × Ø130 OD × 25mm wide, C=68.9 kN dyn / C0=49 kN static, both-sides sealed (6215-2RS / 6215-2NSE; SKF designation 6215-2RS1). ORDER C3 internal clearance (6215-2RS1/C3), as light-trap Sheet 5 specifies: the bearings sit in a steel collar and an aluminum ring on a long steel cage, so the extra radial play takes up the thermal and fit differences; Normal (P0) running accuracy is enough for a hand-rotated drum. Listed $60.59 ea at Bearings Direct 2026-07-18 for the 6215-2RS — confirm the C3 suffix and price at order. ALT: McMaster 6138K125 @ $394.88 ea — a heavy commodity-bearing premium, prefer the distributor."),
    Part("ll-stub-shafts", "1045 steel round bar Ø5in × 6in long — BOTH drum stubs (upper stub+flange + plain lower stub)", "steel-structural",
         "lightlock", 1, "ea", 137.85, 137.85, "McMaster-Carr", "Metal Supermarkets", part_no="8924K526", url="https://www.mcmaster.com/8924K526/", datasheet="eng-specs/8924K526_High-Strength 1045 Carbon Steel.pdf", dims="ORDER: 1045 steel round bar Ø5in × 6in (McMaster 8924K526). CUT: ~2-3/16in (55mm) + ~1-9/16in (40mm) slugs", spec=f"STOCK (2026-12-17): ONE 6in (152mm) length of Ø5in (127mm) 1045 round bar turns both stubs (upper ~55mm + lower ~40mm + chucking/parting) — NOT McMaster 8924K52 — that is a Ø5.000 × 0.5in (12.7mm) disc (eng-specs drawing), and the finished upper stub is 45mm long (15 flange + 30 stub), the lower 39.65mm (34.65 + 5 spigot). McMaster 8924K526 (Ø5in × 6in, 1045), $137.85 firm (owner quote 2026-12-17). UPPER: Ø75 h6 stub + Ø{LT_STUB_FLANGE_OD}×{LT_STUB_FLANGE_T} flange TURNED FROM ONE PIECE (no weld, so the h6 bearing seat stays true) — a ~55mm slug of 1045 Ø{LT_STUB_BAR_D} (5in) round bar; R{LT_STUB_FILLET_R:g} shoulder fillet (< SKF 6215 r1,2 1.5); flange tapped {LT_STUB_FLANGE_BOLT_N}× M{LT_STUB_FLANGE_BOLT_D} on Ø{LT_STUB_FLANGE_PCD:g} PCD; drum-side DIN 471 groove; end tapped M10 for the retainer. LOWER (no flange — radial load only): plain Ø75 h6 × {LT_STUB_BOT_L:g} 1045 (from Ø80 bar) with a Ø{LT_LSTUB_SPIGOT_D} × {LT_LSTUB_SPIGOT_L} spigot, {LT_LSTUB_BOLT_N}× M{LT_STUB_FLANGE_BOLT_D} tapped in the end face on Ø{LT_LSTUB_PCD:g} PCD, DIN 471 groove each side (light-trap Sheet 6). Material est.; turning on the ll-fabrication line — quote pending.", note="SKU/quote pending — 2026-12-15 (integral turned stub, was a welded flange)"),
    Part("ll-rivets-shell", "1/8\" 18-8 SS blind rivets, grip 0.251–0.312in (McMaster 97525A430, 100-pack ×2) — shell→cap lap, H-mullion flanges", "fasteners-hardware",
         "lightlock", 2, "pack-100", 15.64, 15.64, "McMaster-Carr", part_no="97525A430",
         url="https://www.mcmaster.com/97525A430/",
         spec=f"{2 * LT_RIVET_N + 68} used of the 200: shell→cap lap rivets ({LT_RIVET_N}/cap ×2 = {2 * LT_RIVET_N}; 1/8in HDPE + the ~1.3mm DP8010 bead + 1/8in rim leg = {LT_SHELL_STACK:.1f}mm — keep the bead under {LT_SHELL_BEAD_MAX:.1f}mm, light-trap Sheet 4) + the housing H-mullions, right through flange + panel + flange ({LT_HBAR_STACK:.1f}mm; ~17 per mullion at 120mm = 68, Sheet 9 Detail B). 1/8\" (Ø3.18) 18-8 SS domed head, grip 0.251–0.312in (6.38–7.92mm), drill #30 (Ø3.3). Shell rivets wet in DP8010 for light-tightness. $15.64/100 (McMaster listing 2026-12-24).", note="2026-12-24: 97525A425 → 97525A430, 2 packs (true stacks 7.6–7.7mm)",
         datasheet="eng-specs/97525A4xx_blind rivets listing _ McMaster-Carr.pdf"),
    Part("ll-rivets-housing", "1/8\" 18-8 SS blind rivets — housing skin → rivet ring + bay mouth edges (100-pack)", "fasteners-hardware",
         "lightlock", 1, "pack-100", 14.59, 14.59, "McMaster-Carr", part_no="97525A435",
         url="https://www.mcmaster.com/97525A435/",
         spec="90 used of the 100. HINGED PANEL, 66: the bay walls' two mouth-edge rows of 33, through the edge angle, the HDPE and the cage post's wall, 9.4mm (hinged-panel Sheets 2/6). HOUSING, 24: the skin's top + bottom rows (12 per edge, 6 per 100° arc, ~150mm pitch) riveted to the rolled steel RIVET RING behind the skin (ll-housing-ring) — the axle beams meet the skin only at the 90°/270° notches, so the ring is what the rivets grip. Set from outside. Grip 5mm HDPE + 3.2mm ring leg = 8.2mm, inside this rivet's 0.313–0.375in (7.95–9.53mm). 1/8\" (Ø3.18) 18-8 SS, drill #30 (light-trap Sheets 2/9). $14.59/100 (checked 2026-12-09: catalog row — 0.5in long, #30 drill, Ø0.262in × 0.036in domed head, 420 lbf shear).", note="datasheet price 2026-08-22",
         datasheet="eng-specs/97525A435_18-8 Stainless Steel Blind Rivets.pdf"),
    Part("ll-rivets-long", "1/8\" 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440, 50-pack ×2) — rim angle → cap, drum opening channels + end brush holders, H-mullion L-clips", "fasteners-hardware",
         "lightlock", 2, "pack-50", 13.90, 13.90, "McMaster-Carr", part_no="97525A440", url="https://www.mcmaster.com/97525A440/", datasheet="eng-specs/97525A440_18-8 Stainless Steel Blind Rivets.pdf",
         spec=f"The three light-trap joints too thick for 97525A430/435: rim angle → cap (1/8in rim leg + 5/16in cap = 11.1mm; {LT_RIM_RIVET_N} per cap = {2 * LT_RIM_RIVET_N}, light-trap Sheet 4), drum opening-edge U-channel (through both 1/8in legs, the end brush holder's flange, the 1/8in shell and the filler strip = {LT_DRUM_CHAN_STACK:.1f}mm; 16 per channel = 32, Sheet 3) and the H-mullion L-clips (right through the clip + the whole mullion = {LT_CLIP_STACK:.1f}mm; {LT_HBAR_CLIP_RIVETS} per clip = {LT_TIE_N * LT_HBAR_CLIP_RIVETS}, Sheet 9 Detail C) — {2 * LT_RIM_RIVET_N + 32 + LT_TIE_N * LT_HBAR_CLIP_RIVETS} used of the 100. 1/8in (Ø3.18) 18-8 stainless blind rivet, stainless mandrel, standard domed head, grip 0.376–0.500in (9.55–12.7mm), drill #30 (Ø3.3), Ø0.250in domed head (datasheet); the drum-channel stack is near the top of the range — set one through an offcut first. $13.90/50 (checked 2026-12-19).",
         note="2026-12-24: 3 → 2 packs (mullion flanges → 97525A430; L-clips in). 2026-12-19: SKU 97525A440"),
    Part("ll-dp8010", "3M Scotch-Weld DP8010 structural acrylic adhesive (1.52 fl oz / 45 mL cartridge)", "adhesives-finishes",
         "lightlock", _LT_DP_N, "ea", 64.26, 64.26, "Haus of Tools", "McMaster-Carr", part_no="3M 7100036717",
         url="https://hausoftools.com/products/3m-scotch-weld-structural-plastic-adhesive-dp8010-blue-45-mlduo-pak",
         spec=f"Structural LSE acrylic for the light-trap bonds. DEMAND (bond area × a {_LT_DP_BOND_LINE}mm mean line — a flat 1.25in flange on the R{LT_DRUM_OR} drum stands ~0.33mm off at its edges): the {LT_WIPER_N} brush-holder flanges → drum OD, {LT_WIPER_N} × {LT_WIPER_HOLDER_FL}mm × {_LT_HOLDER_BOND_L:,.0f}mm (drum height less the two end-seal bands) ≈ {_LT_DP_HOLDER_ML:.0f} mL; the shell → cap rim laps, 2 × {LT_SHELL_ARC}° × R{LT_CAP_OD / 2:g} × {LT_LAP_H}mm ≈ {_LT_DP_LAP_ML:.0f} mL; a fresh mixing nozzle per batch (~3 min work life — each of the {LT_WIPER_N + 2} joints in 2 batches, {_LT_DP_BATCHES} × ~2 mL) = {_LT_DP_NOZZLE_ML} mL; rivet mandrel bores, the handle-cap bolt and the beam-notch beads ≈ {_LT_DP_MISC_ML} mL → ≈{_LT_DP_ML:.0f} mL = {_LT_DP_N} × 45 mL cartridges. NOT bonded: the drum opening-edge channels (the end holder flanges inside them are) and the housing skin → rivet ring (rivet-only, Sheets 3/9). 45 mL (1.52 fl oz) cartridge, dispensed with dp8010-applicator + dp8010-nozzles. Haus of Tools $64.26 (3M 7100036717, checked 2026-12-22; McMaster 7467A36 $76.29). McMaster publishes no drawing for 7467A36 — the catalog spec is the record (confirmed 2026-12-09).", note="2026-12-18: 1 → 3 cartridges (demand counted from the bond areas: holder flanges + shell laps + nozzle waste)"),
    Part("ll-edge-channel", "Eagle Al H-divider — opening-edge H-mullions (×4)", "aluminum",
         "lightlock", 4, "12ft", 38, 38, "Eagle Aluminum", "Orange Aluminum", part_no="SGN-113", modeled_const="LT_HBAR_W/LT_HBAR_D/LT_HBAR_SLOT/LT_HBAR_WEB", datasheet="eng-specs/SGN-113_Eagle H-Divider Dimensions.jpg",
         url="https://eagle-aluminum.com/product/aluminum-h-divider-1-38-for-316-material/",
         spec="4× Al H-mullion (Eagle Aluminum SGN-113 'H-divider 1-3/8\" for 3/16\" material', mill finish, 12 ft) — one at each of the 4 housing opening edges. The housing is built as TWO arc panels that SLIDE into the H slots (no welded seam): one slot takes the arc-panel edge (full height), the other the sill/header band edge (top+bottom). 1.375in (34.9mm) wide × 0.30in (7.6mm) deep, 0.19in (4.8mm) slots, 0.20in (5.1mm) web (maker's drawing). Riveted right through flange + HDPE + flange @120mm (97525A430, ll-rivets-shell); each end tied to the cage rail (ll-channel-strip: tie + L-clip, M8 on ll-mullion-bolt-m8). One 12 ft stick per mullion (~82\" each). $38/12 ft. Confirm the alloy (likely 6063) on order; try a 3/16in HDPE offcut in the 4.8mm slot before cutting the panels.", note="confirmed 2026-09-09 (Eagle SGN-113 H-divider, $38/12 ft ×4)"),
    Part("ll-drum-channel", "1/2 × 1/2 × 1/8in 6063-T5 Al U-channel, 8 ft — rotating-drum opening-edge stiffeners (×2)", "aluminum",
         "lightlock", 2, "ea", 26.39, 26.39, "McMaster-Carr", "Online Metals", part_no="9001K428", url="https://www.mcmaster.com/9001K428/", datasheet="eng-specs/9001K428_Architectural 6063 Aluminum U-Channel.pdf",
         spec="2× RIVETED Al U-channel (McMaster 9001K428 = the 9001K42 section in 96in lengths: 1/2in overall legs (3/8in past the web) × 1/2in outside, 1/8in wall, 0.25in = 6.35mm slot; 2× 8 ft $26.39 each, one 1,890mm cut from each = the drum height, inner leg cut back 36mm at both ends to clear the caps and rim angles, LT Sheets 3/13) capping the ROTATING DRUM's two free HDPE opening-jamb edges and holding the end brush holders: each holder's flange (ll-wiper-holder) lies on the shell inside the slot, with a filler strip (ll-drum-channel-filler) on the bore side, and one row of 1/8in SS blind rivets @120mm (ll-rivets-long) goes through leg + flange + shell + strip + leg (LT Sheet 3 DETAIL). The outer leg stands 4.4mm proud of the drum OD in the 16mm running gap. Stock section chosen 2026-12-17 (the narrowest-slot McMaster U-channel — the thinner-wall ones are ≥ 0.31in inside).", note="PRICE-VERIFY (Aug-2026 re-price)"),
    Part("ll-drum-channel-filler", "1/16 × 1/2in 6061 aluminum bar, 6 ft (McMaster 8975K111) — drum opening-edge channel filler strips (×2)", "aluminum",
         "lightlock", 2, "6 ft bar", 6.64, 6.64, "McMaster-Carr", part_no="8975K111", url="https://www.mcmaster.com/8975K111/", modeled_const="LT_DRUM_FILL_T/LT_DRUM_FILL_W", datasheet="eng-specs/8975K821_Multipurpose 6061 Aluminum Bar.pdf",
         dims=f"ORDER: 6061 Al bar 1/16 × 1/2in × 6 ft (McMaster 8975K111), 2 off. CUT: 1 × 71-1/2in ({LT_DRUM_FILL_L:.0f}mm) from each",
         spec=f"One strip per drum opening-edge channel (ll-drum-channel), between the shell bore and the inner leg: the shell (3.18mm) + the end brush holder's flange (1.27mm) leave 1.9mm of the {LT_DRUM_CHAN_SLOT:.2f}mm slot empty, and the strip takes up 1.59mm of it so the rivets draw the legs up tight ({LT_DRUM_CHAN_STACK:.1f}mm). Used at its stock width: it shows {LT_DRUM_FILL_W - LT_DRUM_CHAN_LAP:.1f}mm past the inner leg, flat on the shell bore. 0.063in ± 0.009 × 0.500in × 72in ± 0.5 (McMaster family drawing 8975K821; order number confirmed); at the thick limit (1.83mm) the slot and the 97525A440 grip still take it. Riveted through with the channel; light-trap Sheets 3/13. $6.64 per 6 ft (checked 2026-12-25).", note="2026-12-25: 8975K111 firm, 3/8 → 1/2in wide (stock width)"),
    Part("ll-channel-strip", "1×1×1/8in 6061-T6 Al angle, 8 ft (Grainger 2EYP1) — H-mullion ties (×8) + L-clips (×8)", "aluminum",
         "lightlock", 1, "ea", 12.47, 12.47, "Grainger", "Metal Supermarkets", part_no="2EYP1", url="https://www.grainger.com/product/2EYP1", modeled_const="LT_TIE_LEG/LT_TIE_T", datasheet="listing: Grainger 2EYP1 (mfr 61A.125X1-96) — 6061-T6 Al equal-leg angle 1 × 1 × 1/8in, 8 ft, round leg edges, inside legs 7/8in, yield 40 ksi, AMS QQ-A-200 / ASTM B308; no PDF (2026-12-22)", dims=f"ORDER: 6061-T6 Al angle 1 × 1 × 1/8in × 8 ft (Grainger 2EYP1), 1 stick. CUT: {LT_TIE_N} × 9-15/16in ({LT_TIE_L:.0f}mm long point, one end mitered 40°) + {LT_TIE_N} × 1-9/16in ({LT_HBAR_CLIP_L}mm) L-clips",
         spec=f"{LT_TIE_N} short ties, one per H-mullion end: each lies on the near or far cage rail (on top of the bottom rails, under the top ones) and reaches in to the mullion, its inner end mitered 40° parallel to the mullion flange ({LT_TIE_L:.0f}mm long point, {LT_TIE_L_SHORT:.0f}mm short point). {LT_TIE_RIVETS}× 97525A425 per tie into the rail (ll-holder-rivets pack), 1× M8 into the L-clip (ll-mullion-bolt-m8). The {LT_TIE_N} L-CLIPS are {LT_HBAR_CLIP_L}mm lengths of the same angle, riveted right through the mullion (ll-rivets-long). Light-trap Sheet 9 Detail C. {LT_TIE_N} ties + {LT_TIE_N} clips + saw cuts ≈ 2,380mm of the 2,438mm stick — cut the ties nose to tail on the miter. Same 2EYP1 order as the rim rings (ll-rim-angle) and the corner ribs (panel-corner-stiffener). $12.47 per 8 ft (checked 2026-12-22).",
         note="2026-12-24: 4 full-width strips → 8 ties on the cage rails, 2 → 1 stick"),
    Part("ll-housing-ring", "1×1×1/8in A36 steel angle, 10 ft — housing rivet ring (4 rolled segments)", "steel-structural",
         "lightlock", 1, "10ft", 52.79, 52.79, "Metal Supermarkets", "Metals Depot",
         dims="ORDER: A36 angle 1 × 1 × 1/8in × 10 ft. CUT: 4 × ~25-5/16in (643mm) segments after rolling to R15-9/16in", spec=f"Rolled steel RIVET RING behind the fixed housing skin, so every top + bottom skin rivet lands on steel (the axle beams meet the skin only at the 90°/270° notches). 1×1×1/8in (25.4×25.4×3.2) A36 hot-rolled equal-leg angle, rolled LEG-IN to a R{LT_HOUSING_RING_R} heel (= the skin bore), cut into {LT_HOUSING_RING_N} segments of {LT_HOUSING_RING_ARC:.1f}° (~{LT_HOUSING_RING_SEG_L:.0f}mm on the heel, {LT_HOUSING_RING_N * LT_HOUSING_RING_SEG_L / 1000:.2f} m total) — one per 100° arc at each end, ends {LT_HOUSING_RING_END_CLR}mm clear of the H-mullion flanges. Metal Supermarkets mild-steel 120in $52.79 firm (owner quote 2026-12-17). One 10 ft stick rolled as a single coil leaves the rolling flats to cut off. Top segments hang under the top axle beam, bottom segments sit on the bottom beam, each fillet-welded to its beam at mid-arc (light-trap Sheet 9). Rivet grip skin + leg = 8.2mm, inside the 97525A435 range. Material est.; SKU pending — confirm stock + price at order.", note="SKU pending — est. 2026-12-15 (raw material)"),
    Part("ll-housing-ring-fab", "Roll + fit the housing rivet ring — roll leg-in to R395, cut 4 segments, weld to the axle beams", "fabrication-labor",
         "lightlock", 1, "lot", 60, 150, "Local fab", spec="Roll the 1×1×1/8in angle leg-in to the R395 heel at a local roll shop (one coil), cut the 4 segments, fit them inside the housing line and fillet-weld each flat leg to its axle beam at mid-arc (3mm, both beam sides + toe); prime + flat-black. The rivet holes are match-drilled #30 through the skin at assembly. Est.; firm at the fab quote.", note="est. 2026-12-15 (fab, firm at quote)"),
    Part("ll-wiper-brush", "Tight-seal strip brush, 5/16in backing, black nylon — running-gap light-seal wiper (×4 lines)", "seals-gaskets",
         "lightlock", 4, "8ft", 28.88, 28.88, "McMaster-Carr", part_no="74405T126", modeled_const="LT_WIPER_BACKING", url="https://www.mcmaster.com/74405T126/",
         spec="4 vertical strip brushes — the running-gap light seal (drum↔housing). McMaster 74405T126: 5/16in square metal backing, 1in overall (0.6875in / 17.5mm bristle), 0.010in BLACK nylon, 8 ft (74405T126 datasheet). Each slides into an 8813T426 holder (ll-wiper-holder) on the rotating drum OD; bristles cross the 16mm gap and lay over onto the fixed bore. One 8 ft piece per line, cut to stop short of the drum-end seal bands. $28.88 firm (2026-11-23).",
         datasheet="eng-specs/74405T126_Tight-Seal Strip Brush with Nylon Bristles.PDF"),
    Part("ll-wiper-holder", "Center-channel aluminum holder for 5/16in strip brush (×4 lines)", "seals-gaskets",
         "lightlock", 4, "8ft", 35.15, 35.15, "McMaster-Carr", part_no="8813T426", modeled_const="LT_WIPER_HOLDER_W/LT_WIPER_HOLDER_H/LT_WIPER_HOLDER_FL/LT_WIPER_HOLDER_CH", url="https://www.mcmaster.com/8813T42-8813T426/",
         spec="McMaster 8813T426 holder for tight-seal brushes (0.313in backing): 1.250in flat flange, 0.450in channel centered below it, 0.480in (12.2mm) overall, 0.050in wall, 8 ft (8813T426 datasheet). The flange is DP8010-BONDED (primary) + blind-riveted to the drum OD through BOTH flanges: the 2 middle holders through the shell with backup washers inside (ll-holder-rivets), the 2 end holders the same way through the inner flange and right through the drum's opening-edge channel at the outer one, whose slot takes the flange edge (ll-drum-channel); the channel hangs into the 16mm running gap (3.8mm clear of the bore). $35.15 firm (2026-11-23).",
         datasheet="eng-specs/8813T426_Holder for Tight-Seal Conveyor Brushes.pdf"),
    Part("ll-wiper-seal", "Drum-end light seal — 3/4in × 1-1/2in blended EPDM foam strip, 25 ft, adhesive back, slit to 1-1/4in", "seals-gaskets",
         "lightlock", LT_END_SEAL_STRIPS, "25 ft roll", 58.33, 58.33, "McMaster-Carr", part_no="8694K97", modeled_const="LT_END_SEAL_T/LT_END_SEAL_W", url="https://www.mcmaster.com/8694K97/",
         spec=f"The drum-end light seal: one McMaster 8694K97 roll (the panel's EPDM, panel-epdm-gasket), 3/4in (19.05mm) thick, slit lengthwise to a 1-1/4in (31.75mm) band. Bonded to the fixed bore at the drum's top and bottom as a continuous ring at each end — the two 100° housing arcs + an 80° arc across each opening on the sill / header band ({LT_END_SEAL_LEN / 1000:.2f} m in all, 8 arcs: 4 × {LT_END_SEAL_HOUS_L:.0f} + 4 × {LT_END_SEAL_OPEN_L:.0f}mm, from the one 7.62 m roll) + silicone bead; compressed ~16% by the drum OD in the 16mm running gap. The band laps 1.35mm over both ends of the drum's brushes and their holders. The 1/4in slit-offs are scrap; the band's remainder supplies the 4 axle-beam notch seals (ll-beam-notch-seal, ~{4 * LT_BEAM_NOTCH_SEAL_L / 1000:.1f} m). $58.33 per 25 ft (checked 2026-12-18).",
         note="2026-12-21: one 8694K97 strip replaces the 1/2in + 1/4in neoprene stack (93375K29 + 93375K27 retired)",
         datasheet="eng-specs/8694K97_Light Duty Blended EPDM Foam Strip.pdf"),
    Part("ll-beam-notch-seal", "Closed-cell EPDM foam — axle-beam wall-penetration light-seals (×4), cut from the drum-end seal roll", "seals-gaskets",
         "lightlock", 1, "lot", 0, 0, "McMaster-Carr", part_no="8694K97", url="https://www.mcmaster.com/8694K97/", modeled_const="LT_BEAM_NOTCH_DEG/LT_BEAM_NOTCH_SEAL_T",
         spec=f"Light-seal at the 4 axle-beam penetrations of the FIXED housing wall (top + bottom beams × 90°/270°): the beam half-span (481) exceeds the housing R (400), so each beam passes THROUGH the skin and the skin is NOTCHED around it (Sheets 2/9/10). The notch (±{LT_BEAM_NOTCH_DEG:.2f}°, {LT_BEAM_NOTCH_W}mm developed) leaves {LT_BEAM_NOTCH_GAP:.1f}mm each side of the 2in beam, which the 3/4in (19.05mm) 8694K97 EPDM fills at {LT_BEAM_NOTCH_SEAL_COMP_CUT * 100:.0f}% compression (working range 25–50%), wrapped round the beam + bedded with a DP8010 (ll-dp8010) / silicone (ll-silicone-sealant) bead for light-tightness. STATIC joint (beam + housing both fixed — only the drum rotates), so a foam gasket + sealant suffices, no brush. ~4 × {LT_BEAM_NOTCH_SEAL_L / 1000:.1f} m off the drum-end seal roll's 1-1/4in band (ll-wiper-seal: {LT_END_SEAL_LEN / 1000:.2f} m of {LT_END_SEAL_STRIPS * LT_END_SEAL_STOCK / 1000:.2f} m used by the end rings) — no roll of its own.",
         note="2026-12-21: 8694K88 (1/2in, $29.48) retired — the notch widened from ±4° (2.5mm gap, 80% compression) so the 3/4in roll's offcut seals it (owner pick)",
         datasheet="eng-specs/8694K97_Light Duty Blended EPDM Foam Strip.pdf"),
    Part("ll-drum-lock-plunger", "Sanitary retractable spring plunger, M16×1.5, Ø8 pin, Ø35 knob (McMaster 97158A120) — drum lock", "fasteners-hardware",
         "lightlock", 1, "ea", 135.90, 135.90, "McMaster-Carr", part_no="97158A120", url="https://www.mcmaster.com/97158A120/",
         datasheet="eng-specs/97158A120_Sanitary Retractable Spring Plunger.pdf", modeled_const="LT_TLOCK_L",
         spec=f"Locks the drum against rotation for every panel swing — the transport move and the overnight close-up (hinged-panel report §3.4; light-trap Sheet 8 Detail L). McMaster 97158A120 retractable spring plunger (pull and twist the knob to hold it in its rest notch): M16×1.5 × {LT_TLOCK_THREAD_L}mm thread, integral collar, pin Ø{LT_TLOCK_PIN_D}.000 −0.035 standing {LT_TLOCK_TRAVEL}mm beyond the thread end when extended (the travel), Ø{LT_TLOCK_KNOB_D} knob, {LT_TLOCK_L}mm thread start → knob end (drawing). Screwed through the BOTTOM cap (tapped M16×1.5) at R{LT_TLOCK_R}, 90° off the opening centerline, the collar seated on the cap top and bedded in DP8010 (ll-dp8010) for light-tightness — no jam nut; the thread hangs {LT_TLOCK_HANG:.2f}mm below the cap. The pin drops {LT_TLOCK_ENGAGE}mm into a receiver block on the bottom axle beam (ll-drum-lock-block) and clears it by {LT_TLOCK_RUN_CLR}mm retracted; the knob stands {LT_TLOCK_KNOB_TOP:g}mm above the drum floor in the rest notch. $135.90 (checked 2026-12-20)."),
    Part("ll-drum-lock-block", "1018 steel bar, 1 × 1-1/2in, 1 ft (McMaster 8910K838) — drum-lock receiver blocks (×2)", "steel-structural",
         "lightlock", 1, "1 ft bar", 34.85, 34.85, "McMaster-Carr", "Metal Supermarkets", part_no="8910K838", url="https://www.mcmaster.com/8910K838/",
         datasheet="eng-specs/8910K839_Low-Carbon Steel Bar.pdf",
         dims="ORDER: 1018 steel bar 1 × 1-1/2in × 1 ft (McMaster 8910K838). CUT: 2 × 1-11/16in (43.3mm)", spec=f"The 2 receiver blocks of the drum lock: each {LT_TLOCK_BLK_L} × {LT_TLOCK_BLK_W} × {LT_TLOCK_BLK_H:.1f}mm cut from 1 × 1-1/2in low-carbon (1018) steel bar (1-1/2in face across the beam), fillet-welded {LT_TLOCK_WELD}mm all round on the bottom axle-beam top at Yd {LT_TLOCK_YD[0]} and {LT_TLOCK_YD[1]}; Ø{LT_TLOCK_HOLE_D:g} × {LT_TLOCK_HOLE_DEPTH}mm hole match-drilled through the cap (ll-drum-lock-fab). 2 × ~44mm + kerfs from 1 ft. McMaster 8910K838 $34.85 (checked 2026-12-20); the datasheet on file is 8910K839 (1.000 × 1.500 × 12.00in)."),
    Part("ll-drum-lock-fab", "Fit the drum lock — weld 2 receiver blocks, drill + tap the bottom cap, transfer-drill the blocks", "fabrication-labor",
         "lightlock", 1, "lot", 40, 90, "Local fab",
         spec="Weld both blocks to the bottom axle beam undrilled; drill the bottom cap Ø14.5 (M16×1.5 tap drill) at the Sheet 6 position; with the drum hung and set at EXIT, transfer-drill the near block Ø8.5 × 15mm through a Ø14.5/Ø8.5 drill bushing in the cap hole, turn the drum 180° and drill the far block; tap the cap M16×1.5; screw the plunger in until its collar seats on the cap top, bedded in DP8010 (light-trap Sheet 8 Detail L). ~1 hr. Est.; firm at the fab quote.",
         note="est. 2026-12-20 (fab, firm at quote)"),
    Part("ll-silicone-sealant", "Silicone bead sealant (black, UV-stable)", "adhesives-finishes",
         "lightlock", 1, "ea", 19.91, 19.91, "Home Depot", part_no="RDX1001bl",
         url="https://www.homedepot.com/p/331895623",
         spec="Bearing-housing / light-trap seam seal. Maxisil black natural-stone silicone, 10.5 oz (weather/UV grade, neutral-cure — not a mildewcide bath caulk)."),
    Part("ll-grab-rail", "12\" round pull handle — McMaster 1871A65", "fasteners-hardware",
         "lightlock", 1, "ea", 6.43, 6.43, "McMaster-Carr", part_no="1871A65", modeled_const="HP_PULL_HANDLE_L/HP_PULL_HANDLE_BAR_D/HP_PULL_HANDLE_STANDOFF",
         url="https://www.mcmaster.com/1871A65/",
         spec="Interior handle — off-the-shelf unthreaded-through-hole-mount round pull handle: a bent Ø0.5\" rod with a flat 0.27in end tab each end (12.13in between the outer holes, ~13.05in overall, 2.06in high). Screwed to the handle stile (ll-handle-stile) through its two tabs — 2× M6 × 20 hex screws per tab (bolt-m6x20) into M6 rivet nuts (ll-rivnut-m6) set in the hollow 0.120in RHS wall (a blind insert gives full thread engagement + can't strip the thin wall) — NOT welded, and not to the drum wall. $6.43 firm.", note="confirmed 2026-08-24 (SKU+URL+price)",
         datasheet="eng-specs/1871A65_Unthreaded-Through-Hole-Mount Round Pull Handle.pdf"),
    Part("ll-handle-stile", "1.500 × 1.500 × 0.120in (38.1 × 38.1 × 3.05mm) mild-steel RHS pull-handle stile (cap→cap), 76in length", "steel-structural",
         "lightlock", 1, "ea", 40, 70, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A500 square tube 1-1/2 × 1-1/2 × 0.120in × 76in. CUT: 1 × 73-3/4in (1873mm)", spec=f"Steel stile (1.500 × 1.500 × 0.120in A500 mild-steel RHS stock — dry zone, so mild steel in place of stainless, 2026-12-21; primed + flat black with the light-trap steel). ORDER 76in (1,930mm), est. $40–70 (the stainless was $99.73) — ONE {LT_HANDLE_STILE_L}mm cut, cap inner face → cap inner face (6 ft = 1,829mm is too short). Spanning + bolted between the two Al caps — carries the pull-handle load into the structural caps, NOT the thin HDPE wall. The open RHS is closed at each end by a SOLID TAPPED STEEL PLUG (2× 1-1/4in square × {LT_HANDLE_STILE_PLUG_H}mm, ll-stile-plug-stock, locked in the tube by 2× M6 flat-tip set screws each — fp-way-stop-screw, anti-rotation); an M10×50 countersunk screw driven from the cap's OUTSIDE face, through the cap into the blind-tapped plug (sealed DP8010), secures each end — wrench-accessible, unlike a bolt buried in the tube. The off-the-shelf pull handle (ll-grab-rail, McMaster 1871A65) fixes to the stile with M6×20 hex screws (bolt-m6x20) into M6 rivet nuts (ll-rivnut-m6) set in the hollow RHS wall. Est.; firm at order.", note="2026-12-21: stainless → mild steel (dry zone); price est., firm at order"),
    Part("ll-matte-finish", "Flat black aerosol, 12 oz — Rust-Oleum Stops Rust Protective Enamel 7776830 (light-trap weld touch-in)", "adhesives-finishes",
         "lightlock", 2, "can", 6.98, 6.98, "Home Depot", "Lowe's", part_no="7776830", url="https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-12-oz-Protective-Enamel-Flat-Black-Spray-Paint-7776830/100670370",
         spec="The light trap's HDPE is black-pigmented (no paint, no etch-prime); this is the flat-black touch-in at the steel welds inside the darkroom, scuffed first. Oil-based enamel, recoat after 24 h, apply at 50–90°F (Rust-Oleum SRT-02 data sheet). Home Depot Internet # 100670370, $6.98; Lowe's item 99045, $6.98 (checked 2026-12-18)."),
    Part("fp-j1-screw", "M8×1.25 × 20 flat-head (90° countersunk) hex-drive screw, 18-8 SS (McMaster 92125A284) — light-trap F1 cap → stub", "fasteners-hardware",
         "lightlock", 10, "ea", 19.42 / 22, 19.42 / 22, "McMaster-Carr", part_no="92125A284", modeled_const='FASTENERS["92125A284"]', url="https://www.mcmaster.com/92125A284/",
         spec="F1 cap → stub, 10 used: 6 through the top cap into the TAPPED stub flange (Ø95.5 PCD) + 4 through the bottom cap into the TAPPED lower-stub end face (Ø52.5 PCD) — Ø9 countersunk clearance in the cap, no nut. ISO 10642 90° CSK, Ø16 × 4.4 head, 5mm hex (datasheet) — identical geometry to the retired black-oxide 91294A284. 18-8 A2-70 is ample for the cap → stub dead load; Tef-Gel on the threads and under the heads (ll-barrier-compound). From the film J1 pack (fp-j1-screw, one 25-pack, 22 used: film 12 / lightlock 10) — rule 6 share, 2026-12-20.",
         datasheet="eng-specs/92125A284_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf", note="2026-12-20: black-oxide 91294A284 (50-pack, 10 used) retired onto the film J1 pack"),
    Part("ll-csk-m10x50", f"M10×1.5 × {LT_TOPRING_BOLT_L} hex-drive flat head, ISO 10642 class 10.9 black-oxide (McMaster 91294A337, 10-pack) — F2 upper Al ring → mount plate + F4 stile → cap", "fasteners-hardware",
         "lightlock", 1, "pack-10", 12.82, 12.82, "McMaster-Carr", part_no="91294A337", url="https://www.mcmaster.com/91294A337/", datasheet="eng-specs/91294A337_Black-Oxide Alloy Steel Hex Drive Flat Head Screw.pdf",
         spec=f"{LT_FRAME_MOUNT_BOLT_TOP + 2} of 10. F2, {LT_FRAME_MOUNT_BOLT_TOP} used: through the {LT_TOPRING_H}mm hard-anodized 6061 upper bearing ring into the M10-tapped 1/2in steel mount plate, head flush in the ring's drum-side face (90° countersink Ø{LT_SEAT_CSK_D:g}) — {LT_TOPRING_BOLT_ENGAGE:.2f}mm of thread in the 12.7mm plate, tip inside it. Tef-Gel on the threads and under the heads (ll-barrier-compound). Ø20 × 5.5 head (light-trap Sheets 5/6). F4, 2 used: one at each end of the pull-handle stile, driven from the cap's OUTSIDE face through the 5/16in cap into the {LT_HANDLE_STILE_PLUG_H}mm solid end plug, blind-tapped {LT_STILE_TAP_DEPTH}mm ({LT_HANDLE_STILE_BOLT_ENGAGE:.0f}mm engagement, a {LT_HANDLE_STILE_PLUG_H - LT_STILE_TAP_DEPTH}mm solid floor so the thread opens no light path into the stile), DP8010 in the thread (light-trap Sheet 11) — the F4 screws moved here from the M10×35 91294A334 10-pack (retired 2026-12-20) with the plug lengthened 40 → 50mm. $12.82/10 (checked 2026-12-19).",
         note="2026-12-19: SKU 91294A337 (flush flat head — the 92314A792 hex head was rejected: it stands 6.4mm in the 5mm drum running gap). 2026-12-18: replaces the 91294A334 M10×35, which could not reach through the 38.65mm ring"),
    Part("ll-csk-m10x45", f"M10×1.5 × {LT_COLLAR_BOLT_L} hex-drive flat head, ISO 10642 class 10.9 black-oxide (McMaster 91294A336, 10-pack) — F3 lower steel collar → mount plate", "fasteners-hardware",
         "lightlock", 1, "pack-10", 12.32, 12.32, "McMaster-Carr", part_no="91294A336", url="https://www.mcmaster.com/91294A336/", datasheet="eng-specs/91294A336_Black-Oxide Alloy Steel Hex Drive Flat Head Screw.pdf",
         spec=f"F3, {LT_FRAME_MOUNT_BOLT_BOT} used: through the {LT_COLLAR_H}mm A36 lower bearing collar into the M10-tapped 1/2in steel mount plate, head flush in the collar's drum-side face (90° countersink Ø{LT_SEAT_CSK_D:g}) — {LT_COLLAR_BOLT_ENGAGE:.2f}mm of thread in the 12.7mm plate, tip inside it (light-trap Sheets 5/6). Ø20 × 5.5mm head, 6mm hex drive (datasheet). $12.32/10 (checked 2026-12-19).",
         note="2026-12-19: SKU 91294A336. 2026-12-18: replaces the 91294A334 M10×35, which could not reach through the 32.65mm collar"),
    Part("ll-csk-m10x25", "M10×1.5 × 25 hex head, black-oxide 18-8 stainless, fully threaded (McMaster 92314A787, 10-pack) — upper end-retainer plate screw", "fasteners-hardware",
         "lightlock", 1, "pack-10", 10.41, 10.41, "McMaster-Carr", part_no="92314A787", url="https://www.mcmaster.com/92314A787/", datasheet="eng-specs/92314A787_18-8 Stainless Steel Hex Head Screws.pdf",
         spec=f"1 used: the Ø90 × 4mm end-retainer plate → the M10 hole tapped {LT_RETAINER_TAP_D}mm deep in the upper stub-shaft end (ll-bearing-rings; light-trap Sheets 5/6). 17mm hex head × 6.4mm standing on the plate, {LT_RETAINER_CLR:.1f}mm under the top beam; {LT_RETAINER_SCREW_REACH}mm of shank into the shaft. $10.41/10 (checked 2026-12-19).",
         note="2026-12-19: SKU 92314A787 — hex head (was a flat head est.); tap 22 → 24mm"),
    Part("fp-way-stop-screw", "M6×1 × 8 set screw, flat tip, 18-8 SS (McMaster 92605A127) — stile end-plug locks", "fasteners-hardware",
         "lightlock", 4, "ea", 5.01 / 24, 5.01 / 24, "McMaster-Carr", part_no="92605A127", url="https://www.mcmaster.com/92605A127/", datasheet="eng-specs/92605A127_Stainless Steel Flat-Tip Set Screw.pdf",
         spec="4 used: 2 through the stile wall into each solid end plug (ll-stile-plug-stock), anti-rotation only — the M10×50 F4 screw retains the plug (light-trap Sheet 11). M6×1.0 tapped in the 3.05mm SS stile wall gives 3 threads; the flat tip bears in a Ø5 spot drilled in the plug. Loctite 243. From the film way-stop 25-pack (24 used: film 20 / lightlock 4)."),
    Part("ll-rivnut-m6", "M6 twist-resistant rivet nut, zinc yellow-chromate steel, 0.7–4.2mm grip (25-pack) — pull-handle feet + apron lip cleats", "fasteners-hardware",
         "lightlock", 1, "pack-25", 9.79, 9.79, "McMaster-Carr", part_no="95105A183", url="https://www.mcmaster.com/95105A183/", datasheet="eng-specs/95105A183_Zinc Yellow-Chromate-Plated Steel Twist-Resistant Rivet Nut.pdf",
         spec="17 used from one 25-pack: 8 for the two 1871A65 pull handles (4 per handle, 2 per end tab — the drum handle on its SS stile, the panel handle on the near center-zone jamb, hingepanel Sheet 5) + 9 for the B1 apron lip cleats (4 near, 5 far, in the leaf's 2×2×0.120 bottom-beam wall, Sheet 16 Detail E). M6×1.0, 0.7–4.2mm grip covers the 0.120in (3.05mm) RHS wall; Ø10 drill; 12.7mm × 0.8mm flange; 14.7mm long; hand-set with a draw bolt. McMaster 95105A183 (datasheet: 0.7–4.2mm grip, 12.70mm × 0.80mm flange, 9.90mm body, 14.70mm installed). $9.79/25 (checked 2026-12-19).",
         note="2026-12-19: inch → metric (metric preference): one M6 rivnut replaces the 1/4-20 95105A143 (handles) + #10-24 95105A127 (apron)"),
    Part("bolt-m6x20", "M6×1.0 × 20 hex bolt, 18-8 SS (A2-70, McMaster 91287A137) — pull handle", "fasteners-hardware",
         "lightlock", 4, "ea", 17.77 / 30, 17.77 / 30, "McMaster-Carr", part_no="91287A137", modeled_const='FASTENERS["91287A137"]', url="https://www.mcmaster.com/91287A137/", datasheet="eng-specs/91287A137_18-8 Stainless Steel Hex Head Screw.pdf",
         spec="4 used: the drum pull handle (1871A65) on its SS stile — 2 per end tab into the M6 rivet nuts (ll-rivnut-m6). Fully threaded, 10mm hex × 4mm head. From the spray/electrical 18-8 pack (38 used)."),
    Part("ll-mullion-bolt-m8", "M8×1.25 × 20 hex head, class 8.8 zinc (McMaster 91280A083, 50-pack) — H-mullion L-clip → tie", "fasteners-hardware",
         "lightlock", 8, "ea", 11.17 / 20, 11.17 / 20, "McMaster-Carr", part_no="91280A083", modeled_const='FASTENERS["91280A083"]', url="https://www.mcmaster.com/91280A083/",
         spec="8 used: one at each end of the 4 housing H-mullions, through its L-clip and its 1×1×1/8in tie (ll-channel-strip) — grip 3.2 + 3.2mm + washer + nut (light-trap Sheets 8/9). With ll-mullion-nut-m8 + ll-mullion-washer-m8. Shared 50-pack $11.17 (20 used: lightlock 8 / panel 8 / ventilation 4).",
         datasheet="eng-specs/91280A083_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("ll-mullion-nut-m8", "M8×1.25 nylon-insert locknut, zinc steel (McMaster 90576A815, 100-pack) — H-mullion L-clips", "fasteners-hardware",
         "lightlock", 1, "pack-100", 11.89, 11.89, "McMaster-Carr", part_no="90576A815", modeled_const='FASTENERS["90576A815"]', url="https://www.mcmaster.com/90576A815/", datasheet="eng-specs/90576A815_Medium-Strength Steel Nylon-Insert Locknut.pdf",
         spec="8 used, one per H-mullion end bolt (ll-mullion-bolt-m8) — the cage vibrates in transport, so a locking nut. Medium-strength (class 8) zinc-plated steel nylon-insert hex locknut, M8×1.25, 13mm across flats × 8mm (datasheet). $11.89/100 (checked 2026-12-19).",
         note="2026-12-19: SKU 90576A815 (was est. $6–10)"),
    Part("ll-mullion-washer-m8", "M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270, 100-pack) — H-mullion L-clips", "fasteners-hardware",
         "lightlock", 16, "ea", 3.32 / 40, 3.32 / 40, "McMaster-Carr", part_no="91166A270", modeled_const='FASTENERS["91166A270"]', url="https://www.mcmaster.com/91166A270/",
         spec="16 used: under each H-mullion end bolt head and its nut (8 bolts). Zinc-plated steel, 16mm OD × 8.4mm ID × 1.4–1.8mm (datasheet). The one M8 flat washer SKU — shared 100-pack $3.32 (40 used: lightlock 16 / door 10 / shelf 8 / panel 2 / ventilation 4; checked 2026-12-19).",
         datasheet="eng-specs/91166A270_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("ll-mount-plates", "Bearing mount plates — A36 hot-rolled steel plate 1/2 × 12 × 24in (Online Metals #9612), both Ø240 discs", "steel-structural",
         "lightlock", 1, "ea", 172.96, 172.96, "Online Metals", "McMaster-Carr", part_no="9612", url="https://www.onlinemetals.com/en/buy/carbon-steel/0-5-carbon-steel-plate-a36-hot-rolled/pid/9612", datasheet="none published: Online Metals #9612 listing (A36 hot-rolled plate, 1/2in)",
         spec=f"Ø240 × 1/2in (12.7mm) A36 steel disc, one per hub (both from ONE Online Metals #9612 A36 hot-rolled plate, 1/2 × 12 × 24in: the two discs side by side in 610mm, leaving a ~120 × 305mm strip for the pivot roof-bracket ear + plug; $172.96 checked 2026-12-23, LA will-call pickup — McMaster 7702N733 1/2 × 10in × 3 ft bar $208.90; mill scale is cut through, the faces need no finish) — welded (fillet, both sides) across each axle beam; the SKF 6215 ring/collar bolt (M10 tapped) into it, since the ring's Ø200 bolt circle is far wider than the 50mm beam (only 2 of 6 bolts would land on the beam). Waterjet/laser the disc + the centre hole (UPPER Ø{LT_BRG_PLATE_BORE_UP}: the rotating end-retainer + its M10 CSK head rise into it; LOWER Ø{LT_BRG_PLATE_BORE_LO} clearance bore) + the 6/8× M10 tap-drill holes on the Ø200 PCD; tap M10. ~3.4 kg ea. Est. material + cut (Online Metals plate + SendCutSend), firm at order.", note="NEW 2026-08-26 — replaces the ring/collar→beam rivet-nuts (retired); (mount plate to carry the wide bolt circle)"),
    Part("ll-ring-stock", "6061-T651 aluminum plate, 1-3/4 × 12 × 12in — upper bearing ring blank (Ø240)", "aluminum",
         "lightlock", 1, "ea", 310.92, 310.92, "Online Metals", "Metal Supermarkets", part_no="12499", url="https://www.onlinemetals.com/en/buy/aluminum/1-75-aluminum-plate-6061-t651/pid/12499", datasheet="no sheet published",
         dims="ORDER: 6061-T651 Al plate 1-3/4 × 12 × 12in. Turned to Ø9-7/16in × 1-1/2in (Ø240 × 38.65mm)", spec=f"Blank for the upper bearing seat ring: finished Ø240 × {LT_TOPRING_H}mm 6061-T6, Ø130 H7 bore stepping to the Ø122 shoulder, DIN 472 groove, {LT_FRAME_MOUNT_BOLT_TOP}× Ø11 countersunk on the Ø200 PCD (light-trap Sheet 6) — 1-3/4in (44.45mm) leaves ~5.8mm to face. Hard-anodized after machining (ll-ring-anodize). Material only; turning on the fab quote (ll-fabrication). Online Metals #12499 12 × 12in $310.92 (checked 2026-12-22, LA will-call pickup; Metal Supermarkets 10 × 10in $430.93; no spec sheet).",
         note="2026-12-22: firm, Metal Supermarkets $430.93 (was est. $150–230)"),
    Part("ll-collar-stock", "A36 steel plate, 1-1/2 × 10 × 10in — lower bearing collar blank (Ø240)", "steel-structural",
         "lightlock", 1, "ea", 70, 120, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A36 plate 1-1/2 × 10 × 10in. Turned to Ø9-7/16in × 1-5/16in (Ø240 × 32.65mm)", spec=f"Blank for the lower bearing seat collar: finished Ø240 × {LT_COLLAR_H}mm A36, plain Ø130 H7 bore (floating bearing), {LT_FRAME_MOUNT_BOLT_BOT}× Ø11 countersunk on the Ø200 PCD (light-trap Sheet 6) — 1-1/2in (38.1mm) leaves ~5.5mm to face. Material only; turning on the fab quote (ll-fabrication). SKU pending; est. $70–120.",
         note="SKU pending — material est. 2026-12-18"),
    Part("ll-ring-anodize", "Hard anodize, MIL-A-8625 Type III (~50µm) — upper 6061 bearing ring", "fabrication-labor",
         "lightlock", 1, "lot", 75, 150, "Local anodizer",
         spec="Galvanic isolation of the 6061 upper ring from the steel mount plate, its steel screws and the bearing's steel outer race: hard-anodize the finished ring all over, MIL-A-8625 Type III, ~50µm (2 mil), undyed or black. The coating grows ~25µm per surface, so the Ø130 H7 bore, the Ø122 shoulder and the DIN 472 groove are machined +0.05mm on Ø before anodizing (light-trap Sheet 6 fab note). No pad, no geometry change. One small part — usually a shop's minimum lot charge. Est. $75–150; firm at the anodizer's quote.",
         note="est. 2026-12-18 (local anodizer, firm at quote)"),
    Part("ll-barrier-compound", "Tef-Gel (or equivalent PTFE anti-galling / dielectric barrier compound), 1 oz tube", "adhesives-finishes",
         "lightlock", 1, "ea", 18, 30, "McMaster-Carr", "Ultra Safety Systems",
         spec="Barrier between dissimilar metals at assembly: the hard-anodized Al ring ↔ steel mount-plate face and the 6 ring screws (threads + under the heads), and the steel screws in the Al caps (F1, F4). A thin film on every faying surface and thread. PTFE in a non-curing paste, salt-spray resistant. SKU pending — McMaster default (or Ultra Safety Systems Tef-Gel direct); est. $18–30.",
         note="SKU pending — McMaster default (estimate, 2026-12-18)"),
    Part("ll-stile-plug-stock", "Low-carbon steel square bar, 1-1/4in (31.75mm), 1 ft (McMaster 9143K22) — pull-handle stile end plugs (×2)", "steel-structural",
         "lightlock", 1, "1 ft bar", 35.94, 35.94, "McMaster-Carr", "Metal Supermarkets", part_no="9143K22", url="https://www.mcmaster.com/9143K22/", datasheet="eng-specs/9143K221_Low-Carbon Steel Bar.pdf",
         dims="ORDER: 1018 steel square bar 1-1/4in × 1 ft (McMaster 9143K22). CUT: 2 × 1-15/16in (50mm)", spec=f"The 2 solid end plugs closing the pull-handle stile (ll-handle-stile): each a {LT_HANDLE_STILE_PLUG_H}mm length of 1-1/4in square cold-finished 1018 bar — a slip fit in the 32.0mm stile bore — drilled + blind-tapped M10 {LT_STILE_TAP_DEPTH}mm deep for the M10×50 cap screw (ll-csk-m10x50, {LT_HANDLE_STILE_BOLT_ENGAGE:.0f}mm engagement, a solid floor left under it) and spotted Ø5 for the 2 M6 flat-tip set screws (fp-way-stop-screw) (light-trap Sheet 11). 2 × {LT_HANDLE_STILE_PLUG_H}mm + kerfs from 1 ft. McMaster 9143K22 $35.94/ft (checked 2026-12-20)."),
    Part("ll-holder-rivets", "1/8\" 18-8 SS blind rivets, grip 0.188–0.250in (McMaster 97525A425, 100-pack) — brush-holder flange → drum OD, H-mullion ties → cage rail", "fasteners-hardware",
         "lightlock", 2, "pack-100", 13.83, 13.83, "McMaster-Carr", part_no="97525A425", url="https://www.mcmaster.com/97525A425/",
         spec=f"{_LT_HOLDER_RIVETS + LT_TIE_N * LT_TIE_RIVETS} used: the {LT_TIE_N} H-mullion ties → cage rails ({LT_TIE_RIVETS} per tie = {LT_TIE_N * LT_TIE_RIVETS}, tie + rail wall {LT_TIE_T + LT_FRAME_T:.1f}mm, light-trap Sheet 9 Detail C) and {_LT_HOLDER_RIVETS} fastening the Al brush-holder flanges to the rotating drum OD: the {LT_WIPER_N - 2} middle holders, a row through each flange, {LT_HOLDER_RIVET_N} + {LT_HOLDER_RIVET_N - 1} half a pitch apart @ {LT_HOLDER_RIVET_STEP:.1f}mm, and the 2 end ones a row through the inner flange, {LT_HOLDER_END_RIVET_N} each @ {LT_DRUM_CHAN_RIVET_PITCH}mm, midway between the ll-rivets-long that hold the outer flange in the drum channel (light-trap Sheets 3/4). {_LT_HOLDER_RIVETS + LT_TIE_N * LT_TIE_RIVETS - 100} more than one pack; with panel-surround-rivets' 4 packs, 600 bought, {369 + _LT_HOLDER_RIVETS + LT_TIE_N * LT_TIE_RIVETS} used, the rest spare. Grip = 1.27mm holder flange + 3.18mm HDPE + the 0.43mm backup washer (ll-holder-washers) = 4.88mm (0.192in), inside this rivet's 0.188–0.250in (4.78–6.35mm) range (datasheet: drill #30, low-profile domed head). Backup washer on the blind (inside) face (ll-holder-washers) so the bulb can't pull through the soft HDPE. The rivets are the mechanical backup — the flange is PRIMARY-BONDED to the shell with DP8010 (ll-dp8010). $13.83/100 (checked 2026-12-17).",
         note="2026-12-29: 1 → 2 packs, 3 spare was too few. 2026-12-19: 97525A420 → 97525A425 (the 92141A005 backup washer takes the stack to 0.192in, past 0.187). 2026-12-18: 97447A015 (grip 0.063–0.125in, too short for the 4.45mm stack) → 97525A420",
         datasheet="eng-specs/97525A425_18-8 Stainless Steel Blind Rivets.pdf"),
    Part("ll-holder-washers", "#4 18-8 SS flat washer, 0.125in ID × 0.312in OD × 0.017in (McMaster 92141A005, 100-pack) — holder-rivet backup washers", "fasteners-hardware",
         "lightlock", 2, "pack-100", 3.20, 3.20, "McMaster-Carr", part_no="92141A005", url="https://www.mcmaster.com/92141A005/", datasheet="eng-specs/92141A005_18-8 Stainless Steel Washer.pdf",
         spec=f"{_LT_HOLDER_RIVETS} used of the 200: one on the blind (inside) face of every brush-holder rivet of ll-holder-rivets so the rivet bulb bears on steel, not the 1/8in HDPE. #4 screw size 18-8 stainless flat washer, 0.125in (3.2mm) ID — slips over the Ø3.18 rivet body before it is set — × 0.312in (7.9mm) OD × 0.017in (0.43mm) thick (datasheet). It adds to the rivet grip: 1.27 flange + 3.18 HDPE + 0.43 washer = 4.88mm (0.192in) — so the holder rivet is 97525A425 (0.188–0.250in, see ll-holder-rivets). $3.20/100 (checked 2026-12-19).",
         note="2026-12-27: 1 → 2 packs, a second rivet row on the middle holders takes the whole first pack. 2026-12-19: SKU 92141A005 (was est. $5–9)"),
    Part("ll-fabrication", "Fabrication — roll + weld 2 HDPE cylinders, roll rim-angle, fit metal caps/bearings", "fabrication-labor",
         "lightlock", 1, "lot", 800, 1150, "Local fab", spec="~16–22 hrs: cut + extrusion-weld the drum's two half-blanks and roll the drum C-shell, roll the 2 housing arc panels, roll the Al rim-angle rings, turn the upper Al ring + lower steel collar (bores, shoulder, groove, countersunk bolt circle — quote pending; anodize on ll-ring-anodize), make the 2 stile end plugs, fit the metal caps + SKF 6215 bearings + stub shafts (turn the 2 one-piece stub+flange parts from bar: face, turn the h6 seat + R1 fillet, groove, drill/tap — quote pending), rivet the lap joints, rivet the 8 mullion ties to the cage rails, mount the drum brush holders + edge channels + pull-handle stile."),

    # ═══ swing (hinged-panel §8 swing-pivot row) — swing pivot hardware; sums to SWINGPIVOT minus door ($520–$880) ═══
    Part("sp-pivot-post", f"3.500in OD × 0.250in wall welded steel tube, 96in — fixed pivot post (1× {PIVOT_ROOF_CAP_Z0 - FLOOR_PLATE_T:,.0f}mm)", "steel-structural",
         "swing", 1, "ea", 368.23, 368.23, "Metal Supermarkets", "Speedy Metals",
         dims="ORDER: welded steel tube 3.500in OD × 0.250in wall × 96in. CUT: 1 × 89-1/2in (2273mm)", spec=f"Upgrades the reused film far-left upright; carries the ~3.6 kN·m swing cantilever. 3.500in OD × 0.250in wall welded mild-steel tube (Ø88.9 × 6.35mm), Metal Supermarkets $368.23 for 96in firm (owner quote 2026-12-17). σ ≈ 113 MPa, SF ≈ 3.1 at the 3.6 kN·m cantilever. The 3.5in NPS pipes quoted (4.000in OD) do not fit the Ø90 bushings / 51118 thrust bearing. ONE {PIVOT_ROOF_CAP_Z0 - FLOOR_PLATE_T:,.0f}mm cut (sub-plate top Z{FLOOR_PLATE_T} → post top Z{PIVOT_ROOF_CAP_Z0}) from the 96in length; it stops short of the ceiling and the roof bracket ties it to the container's top side rail (hingepanel Sheet 18 Detail F). The 2 journal bands the iglide bushings run on (Ra ~0.4 µm) are polished on sp-pivot-machining; the moving hub and thrust collar are sp-pivot-hub + sp-thrust-collar (hingepanel Sheet 10)."),
    Part("sp-pivot-hub", f"4-1/2in OD × 1/2in wall DOM steel tube, 76in — moving pivot hub (Ø{PIVOT_HUB_OD} finished)", "steel-structural",
         "swing", 1, "ea", 250, 420, "Metal Supermarkets", "Speedy Metals",
         dims="ORDER: DOM steel tube 4-1/2in OD × 1/2in wall × 76in. CUT: 1 × 73-5/8in (1870mm) (+ facing)", spec=f"The moving hub that rides the fixed post (hingepanel Sheet 10): finished Ø{PIVOT_HUB_OD} OD × {PIVOT_HUB_Z[1] - PIVOT_HUB_Z[0]}mm (Z{PIVOT_HUB_Z[0]}–{PIVOT_HUB_Z[1]}), each end bored Ø95 H7 × 100mm deep for a pressed JFM-9095-100 iglide bushing; the 3 hinge brackets weld to it. Stock: 4-1/2in (114.3mm) OD × 1/2in wall DOM mechanical tube (3.5in = 88.9mm ID, bored out to Ø95 at the ends; the OD turned to Ø{PIVOT_HUB_OD}, 8.5mm wall over the bushing bore), one 76in (1,930mm) length. A 3/8in wall (3.75in ID) is already past the Ø95 press bore, so 1/2in. Material only; machining on sp-pivot-machining. SKU pending; est. $250–420.",
         note="SKU pending — material est. 2026-12-18 (was lumped in sp-pivot-post)"),
    Part("sp-thrust-collar", f"A36 hot-rolled flat bar, 1 × 6in × 6in long — pivot thrust collar blank (Ø{PIVOT_COLLAR_OD} × {PIVOT_COLLAR_H})", "steel-structural",
         "swing", 1, "ea", 28.65, 28.65, "Online Metals", "McMaster-Carr", part_no="12880", url="https://www.onlinemetals.com/en/buy/carbon-steel/1-x-6-carbon-steel-rectangle-bar-a36-hot-rolled/pid/12880", datasheet="none published: Online Metals #12880 listing (A36 hot-rolled 1 × 6in rectangle bar)",
         dims="ORDER: A36 hot-rolled flat bar 1 × 6in, cut 6in (Online Metals #12880). Turned to Ø5-7/8in × 1in (Ø150 × 25mm)", spec=f"The thrust collar welded to the post at Z{PIVOT_COLLAR_Z0} ({PIVOT_COLLAR_WELD}mm fillet all round its underside, bearing face free of weld) that the 51118 thrust bearing (and so the whole ~330 kg movable assembly) rests on (hingepanel Sheet 10): finished Ø{PIVOT_COLLAR_OD} × {PIVOT_COLLAR_H}mm with a Ø89 bore, faced square to the bore for the bearing's shaft washer. Blank: Online Metals #12880 A36 hot-rolled 1 × 6in flat bar cut 6in long, mill finish, $28.65 (owner quote 2026-12-23, LA will-call pickup; McMaster 1388K511 ground ±0.003in $68.02). Hot-rolled 1in bar is not held to a ground tolerance (ASTM A6), so facing the bearing face clean leaves the collar ~25mm. Material only; machining on sp-pivot-machining.",
         note="2026-12-23: McMaster 1388K511 $68.02 → Online Metals #12880 $28.65. 2026-12-19: SKU 1388K511 (was est. $20–40). 2026-12-18: was lumped in sp-pivot-post"),
    Part("sp-pivot-machining", "Machine the pivot hub, thrust collar + post journal bands", "fabrication-labor",
         "swing", 1, "lot", 250, 500, "Local machine shop",
         spec=f"Turn the hub OD to Ø{PIVOT_HUB_OD} over its {PIVOT_HUB_Z[1] - PIVOT_HUB_Z[0]}mm, bore both ends Ø95 H7 × 100mm and press the 2 iglide bushings; turn + bore + face the thrust collar; polish the 2 journal bands on the post to Ra ~0.4 µm where the bushings run (hingepanel Sheet 10). Est. $250–500; firm at the shop quote.",
         note="est. 2026-12-18 (fab, firm at quote)"),
    Part("sp-thrust-bearing", "Thrust ball bearing, 51118 (Ø90 bore, single-direction)", "bearings-motion",
         "swing", 1, "ea", 80.03, 80.03, "Bearings Direct", "Amazon / VXB", part_no="51118", modeled_const="PIVOT_THRUST_OD/PIVOT_THRUST_H",
         url="https://bearingsdirect.com/51118-thrust-ball-bearing-90x120x22-grooved-ubc-usbc/", datasheet="eng-specs/51118 - Thrust ball bearings _ SKF.pdf",
         spec="Carries the ~330 kg (3.24 kN) vertical load at the post base; thrust-only (radial + moment taken by the iglide sleeves). 51118 = 90 × 120 × 22mm, static Cₒ ≈190 kN → SF >50; single-direction (gravity-down). Ø90 bore matches the Ø89 post — the machined thrust collar bears on the shaft washer. Commodity part: generic ~$25–40, branded FAG/SKF ~$50–85 (do NOT buy at Motion/Applied industrial list ~$430). Chrome steel: grease + wipe annually (humid darkroom); stainless S51118 available ~$100+ if preferred."),
    Part("sp-sleeve-bearings", "iglide J flange bushing, Ø90 bore (JFM-9095-100)", "bearings-motion",
         "swing", 2, "ea", 130.53, 130.53, "igus", part_no="JFM-9095-100",
         url="https://www.igus.com/iglide-ibh/flange-bearings/product-details/iglide-j-m?artnr=JFM-9095-100", datasheet="eng-specs/JFM-9095-100.pdf",
         spec="Top + bottom radial location of the post. igus iglide J self-lubricating polymer, Ø90 ID × Ø95 OD × Ø103 flange × 100 mm long. The FLANGE gives axial location against the hub face; the OD is a light press into the hub bore. Axial load is on the 51118 thrust bearing. Maintenance-free, no oil; inert plastic — chemical-resistant (iglide J passed the igus chemical filter; iglide X isn't offered at Ø90). Service pressure ≈1.3 N/mm² vs ≈35 N/mm² allowable (>25× margin); runs on the unhardened S355 post. $130.53/ea, ships in days."),
    Part("sp-pivot-plate", "Low-carbon steel bar 3/4 × 7 × 6in (McMaster 9143K797) — pivot floor mount plate + roof-bracket cap, ×2", "steel-structural",
         "swing", 2, "ea", 54.59, 54.59, "McMaster-Carr", part_no="9143K797", url="https://www.mcmaster.com/9143K797/",
         spec=(f"Two blanks (hingepanel Sheets 10/18): the floor mount plate, finished 170 × 140mm × 3/4in (19.05mm), so its 7 × 6in "
               f"(177.8 × 152.4mm) blank leaves ~8 × 12mm to square up; and the roof bracket's cap, {PIVOT_ROOF_W} × {PIVOT_ROOF_CAP_YD[1] - PIVOT_ROOF_CAP_YD[0]:.0f}mm. "
               "3/4in because 20mm plate isn't stocked metric in the US. "
               "$54.59 each, firm 2026-12-17 (owner quote; datasheet 9143K797 = 7.000 × 6 × 0.750in). Cutting and the M12 clearance holes "
               "(4 floor, 3 cap) on sp-pivot-mounts (fab)."),
         datasheet="eng-specs/9143K797_Low-Carbon Steel Bar.pdf"),
    Part("sp-pivot-mounts", "Pivot floor mount plate + roof bracket + 3 hinge brackets — cut, drill, weld", "steel-structural",
         "swing", 1, "lot", 70, 120, "Local fab", "McMaster-Carr",
         spec=f"FAB ONLY. FLOOR mount plate 170×140mm × ¾in (19.05mm) — material on sp-pivot-plate (McMaster 9143K797): 4× Ø14 M12 clearance on a 120×90 pattern (rectangular because the post axis is 75mm off the far wall), fillet-welded to the post foot; it bolts through the left floor-anchor sub-plate into 4 M12 weld nuts welded under it (sp-pivot-weld-nut; welding the nuts is part of this lot) (walkway-floor-plate). ROOF bracket (Sheet 18 Detail F): the ¾in cap {PIVOT_ROOF_W} × {PIVOT_ROOF_CAP_YD[1] - PIVOT_ROOF_CAP_YD[0]:.0f}mm (the second sp-pivot-plate blank, 3× Ø14) with a ½in ear {PIVOT_ROOF_W} × {PIVOT_ROOF_EAR_Z1 - PIVOT_ROOF_CAP_Z1:.0f}mm ({len(PIVOT_ROOF_BOLT_DXS)}× Ø11) fillet-welded on it, and a ½in × Ø{PIVOT_ROOF_PLUG_D} plug, 3× tapped M12, welded flush in the post's top end — ear + plug from the bearing-plate bar's offcut (ll-mount-plates, Online Metals #9612). The bracket stays loose: it bolts to the post (sp-pivot-floor-bolts) after the hub is on, and to the container's top side rail (sp-pivot-roof-rivnut). Set the ear's position from the MEASURED rail before welding it to the cap. Plus the 3 hinge brackets (material sp-hinge-bracket-stock): saddle-cut each block to the hub tube and FILLET-WELD it to the hub and the leaf's pivot-edge stile — all-welded, no bolts through the closed stile (hingepanel Sheet 14). Est.; firm at the fab quote (the pivot needs a structural sign-off). Hingepanel Sheets 10/14/18.", note="NEW 2026-08-28 (hingepanel-bp) — pivot mount/bracket fab; 2026-12-18 brackets all-welded (Sheet 14), bolts + bracket stock split out"),
    Part("sp-hinge-bracket-stock", f"Low-carbon steel bar, 2 × 3in, 1 ft (McMaster 8910K105) — 3 hub hinge-bracket blocks", "steel-structural",
         "swing", 1, "1 ft bar", 99.55, 99.55, "McMaster-Carr", "Metal Supermarkets", part_no="8910K105", url="https://www.mcmaster.com/8910K105/", datasheet="eng-specs/8910K898_Low-Carbon Steel Bar.pdf",
         dims="ORDER: 1018 steel flat bar 2 × 3in × 1 ft (McMaster 8910K105). CUT: 3 × 2-11/16in (69mm)", spec=f"The 3 solid hinge-bracket blocks tying the hub to the leaf's pivot-edge stile (hingepanel Sheets 10/14, at Z{', '.join(str(z) for z in HP_HINGE_BRKT_ZS)}): each 50.8mm (the stile width) × {HP_HINGE_BRKT_H}mm × {HP_HINGE_BRKT_L:.0f}mm, the hub end saddle-cut to the Ø{PIVOT_HUB_OD} tube. Cut from 2 × 3in (50.8 × 76.2mm) cold-finished 1018 flat bar, the 3in side milled to {HP_HINGE_BRKT_H}mm; 3 × {HP_HINGE_BRKT_L:.0f}mm + saddle + kerfs from 1 ft. McMaster 8910K105 $99.55/ft (checked 2026-12-20)."),
    Part("sp-pivot-floor-bolts", "M12×1.75 × 45 hex head, class 8.8 zinc (McMaster 91280A722, 10-pack) — pivot floor plate + roof-bracket cap", "fasteners-hardware",
         "swing", 1, "pack-10", 8.97, 8.97, "McMaster-Carr", part_no="91280A722", modeled_const='FASTENERS["91280A722"]', url="https://www.mcmaster.com/91280A722/", datasheet="eng-specs/91280A722_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf",
         spec="7 of 10. FLOOR (4): through the ¾in floor mount plate and the left sub-plate's Ø14 clearance holes into the 93337A700 weld nuts under it (split lock + blue thread-locker). Stack 2.5 + 19.05 + 8 + the 8.6mm weld nut; tip ~7mm past the nut, in the Ø24 × 18mm floor-ply counterbore, clear of the cross-member under the ply (hingepanel Sheet 18 Detail E). ROOF (3): down through the bracket's ¾in cap + split lock into the ½in tapped plug in the post end (Sheet 18 Detail F), 10.8mm past it inside the hollow post; blue thread-locker. 19mm hex × 7.5mm, 30mm thread (datasheet). $8.97/10 (checked 2026-12-20).",
         note="2026-12-21: roof end → 3 bolts into the post-end plug (bracket on the top side rail). 2026-12-20: + the 4 roof-plate bolts (M12×40 91280A720 retired). 2026-12-19: new — pivot floor plate option C (weld nuts)"),
    Part("sp-pivot-weld-nut", "M12×1.75 hex weld nut, steel (McMaster 93337A700, 25-pack) — pivot floor plate", "fasteners-hardware",
         "swing", 1, "pack-25", 14.75, 14.75, "McMaster-Carr", "Fastenal", part_no="93337A700", modeled_const='FASTENERS["93337A700"]', url="https://www.mcmaster.com/93337A700/",
         datasheet="eng-specs/93337A700_Steel Hex Weld Nut.pdf",
         spec="4 used: one fillet-welded (3mm, 3 flats) under each of the left sub-plate's 4 pivot holes, its 1.4mm pilot up in the hole, which is drilled Ø14.8 to suit, sitting in a Ø24 × 18mm counterbore drilled in the floor ply before the plate is laid. McMaster 93337A700: 19mm A/F × 8.6mm body + 1.4mm pilot for a Ø14.8 hole (datasheet). Hex, not square — a square nut's diagonal won't turn in Ø24. $14.75/25 (checked 2026-12-20).",
         note="2026-12-19: new — pivot floor plate option C"),
    Part("washer-m12-split", "M12 split lock washer, zinc", "fasteners-hardware",
         "swing", 7, "ea", 23.94 / 156, 23.94 / 156, "McMaster-Carr", part_no="91202A246", modeled_const='FASTENERS["91202A246"]', url="https://www.mcmaster.com/91202A246/", spec="Split lock washer under each pivot floor-plate + roof-bracket-cap M12×45 head (sp-pivot-floor-bolts). Shared 2× 100-pack ($11.97/100; 156 used: ibc-frame 36 / film 28 / walkway 85 / swing 7).",
         datasheet="eng-specs/91202A246_Zinc-Plated Steel Split Lock Washer.PDF"),
    Part("sp-pivot-roof-rivnut", "M10×1.5 twist-resistant rivet nut, zinc yellow-chromate steel, 0.7–3.8mm grip (McMaster 95105A199, 10-pack) — pivot roof bracket → container top side rail", "fasteners-hardware",
         "swing", 1, "pack-10", 8.12, 8.12, "McMaster-Carr", part_no="95105A199", url="https://www.mcmaster.com/95105A199/", datasheet="eng-specs/95105A199_Zinc Yellow-Chromate-Plated Steel Twist-Resistant Rivet Nut.pdf",
         spec=f"{len(PIVOT_ROOF_BOLT_DXS)} used: blind threads in the inner face of the container's far top side rail for the pivot post's roof bracket (hingepanel Sheet 18 Detail F). The rail is a closed tube, assumed 60 × 60 × 3mm — MEASURE its wall first: over 3.8mm take the 3.8–7.9mm sibling already bought for the door frame (door-frame-anchor-rivnut). Bolts, head washers + shim washers come from the door-frame packs (door-frame-anchor-bolt, door-frame-anchor-washer), set with door-frame-rivnut-tool. Drawing (eng-specs): grip 0.7–3.8mm, drill Ø13.5, body Ø13.5 × 17.5mm, flange Ø17.4 × 0.9mm, installed length 11.9mm; the joint carries under 1 kN per nut (report §2.4). $8.12/10 (listing checked 2026-12-19)."),
    Part("sp-bottom-axle-beam", "2 × 1-1/2 × 0.120in mild-steel RHS, 36in — bottom axle beam (one 860mm cut)", "steel-structural",
         "swing", 1, "ea", 81.91, 81.91, "Metal Supermarkets",
         dims="ORDER: rect. tube 2 × 1-1/2 × 0.120in × 36in. CUT: 1 × 33-7/8in (860mm)", spec="The drum cage's BOTTOM axle beam (LT Sheet 13): one 860mm cut from 36in (914mm). $81.91 firm (owner quote 2026-12-17). The rest of the cage (2 × 2 × 0.120in SHS) is sp-drum-cage."),
    Part("sp-drum-cage", "Drum support cage, 2×2×0.120in steel SHS", "steel-structural",
         "swing", 1, "lot", 70, 120, "Local fab", spec="FAB ONLY (cut + weld) — the 2 × 2 × 0.120in SHS is ordered with the leaf frame on panel-rhs-frame (one cutting plan). Steel welded box cage carrying the Ø800 housing + drum on the swinging leaf — 4 corner posts + perimeter rails + the TOP axle beam at the drum axis in 2 × 2 × 0.120in (50.8 × 50.8 × 3.05mm) steel SHS stock ( the 962mm span is barely stressed, δ≈0.3mm); the BOTTOM axle beam is 2 × 1-1/2 × 0.120in (50.8 × 38.1 × 3.05mm) steel RHS (shallower — the lower bearing floats, and it holds the cage clear of the walkway floor-leg posts; bought as sp-bottom-axle-beam). The 2× Ø240×12 bearing mount plates (ll-mount-plates) are fillet-welded across the beams (steel↔steel) — the SKF 6215 ring/collar tap into them. Material inside the local-fab lot, so no separate per-ft line."),
    Part("sp-wall-stays", "Wall-stay 4-bolt anchor plates + stay eyes (fab, ×2 stays)", "fasteners-hardware",
         "swing", 2, "set", 15, 30, "Local fab", spec="Transport lock steelwork per stay: profiling 2 of the A36 stay eyes (material: sp-stay-eye) and welding one to the near bay beam (3mm E70 fillet all round) and one to the inside anchor plate (6mm) + inside/outside wall anchor plates (150 × 150 × 1/2in A36 pair — material on sp-stay-anchor-plate, 4× M16×90 Gr.8.8 through-bolts per anchor @ 90mm square, 225 N·m (sp-stay-wall-bolt + nut/washers), each with a crush sleeve — sp-stay-wall-sleeve); hingepanel Sheets 17–18. The stay itself is sp-stay-turnbuckle + sp-stay-jaw-rh (panel eye) + sp-stay-jaw-lh (wall eye). Est. (material + fab), firm at fab quote."),
    Part("sp-stay-anchor-plate", "1/2 × 6in A36 hot-rolled flat bar, 3 ft — 4 wall-anchor plates 150 × 150mm", "steel-structural",
         "swing", 1, "3 ft bar", 40, 80, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A36 HR flat bar 1/2 × 6in × 3 ft. CUT: 4 × 5-7/8in (150mm)", spec=(f"Material for the 4 near-wall anchor plates (2 stays × inside + outside pair; hingepanel Sheet 18 Detail C): 150 × 150 × {LT_STAY_PLATE_T}mm (1/2in), "
               "4× Ø17.5 holes @ 90mm square, cut from one 1/2 × 6in (152.4mm) A36 flat bar: 4 × 150mm + 3 kerfs = 609mm of the 914mm bar. "
               "Bending in the plate is ~4 MPa against A36's 250 MPa yield (door_end_load.py), so the 12mm S355 it replaces (2026-12-21) bought nothing. "
               "SKU pending; est. $40–80. Cutting + drilling on sp-wall-stays."),
         note="2026-12-21: 12mm S355 ($312.55, Online Metals) → 1/2in A36"),
    Part("sp-stay-eye", "Stay eye stock — 3/8 × 2-1/2in A36 hot-rolled flat bar, 1 ft (4 eyes)", "fasteners-hardware",
         "swing", 1, "1 ft bar", 8, 12, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A36 HR flat bar 3/8 × 2-1/2in × 1 ft. CUT: 4 × 2-13/16in (72mm)", spec=f"Material for the 4 identical stay eyes, 2 on the wall anchors and 2 on the near bay beams (hingepanel Sheet 18 Details B + D): each {LT_STAY_EYE_L} × 52mm with an R26 D-end and a Ø17 pin hole {LT_STAY_EYE_PIN}mm off the root, profiled (waterjet / saw + grind) from 3/8in (9.5mm) A36 bar — 4 × {LT_STAY_EYE_L}mm + 3 kerfs = {4 * LT_STAY_EYE_L + 9}mm of the 305mm bar. 3/8in so two 1/4in spacer washers fill the 0.938in 3001T514/714 jaw. Welded edge-on (E70 fillet all round: 6mm on the inside anchor plate, 3mm on the beam), primed + painted with the stays; fab in sp-wall-stays. Dry zone, so mild steel in place of the 304 (2026-12-21): A36 (Fy 250 / Fu 400 MPa) still bears 68 kN at the pin (AISC J7), above the 23 kN turnbuckle rating at Ω = 2. SKU pending; est. $8–12.",
         note="2026-12-21: 304 (McMaster 8992K537, $39.42) → A36 mild steel",
         modeled_const="LT_STAY_EYE_*"),
    Part("sp-stay-turnbuckle", "Turnbuckle, 3/4in-10, 12in take-up (body; stub ends replaced by jaws)", "fasteners-hardware",
         "swing", 2, "ea", 74.14, 74.14, "McMaster-Carr", part_no="2996T533", url="https://www.mcmaster.com/2996T533/",
         spec="Forged steel turnbuckle, 3/4in-10 RH/LH, 14-1/4in body, 12in max adjustment, 5,200 lb, ASTM F1145 Type 1 (2996T533 datasheet). Its two 4in stub studs are unscrewed and replaced by the jaw end fittings (sp-stay-jaw-rh / -lh); keep the studs as spares. With 3001T514/714 jaws the stay spans ~27.2–39.2in pin to pin; the 37.2in (946mm) stay sits each jaw ~2.1in into the body. $74.14 firm (2026-11-23).",
         datasheet="eng-specs/2996T533_Forged Steel Turnbuckle-Not for Lifting.pdf", modeled_const="LT_STAY_TURN_L/LT_STAY_TURN_D"),
    Part("sp-stay-jaw-rh", "Turnbuckle jaw end fitting, 3/4in-10 RH, 5/8in pin", "fasteners-hardware",
         "swing", 2, "ea", 37.67, 37.67, "McMaster-Carr", part_no="3001T514", url="https://www.mcmaster.com/3001T514/",
         spec="Forged galvanized steel jaw end, 3/4in-10 right-hand, 10.5in thread, 14.375in overall, 5/8in cotter-pin clevis pin, 0.938in inside width, 1.844in throat (3001T514 datasheet) — the PANEL-EYE end of each stay; the pin passes the Ø17 eye hole with a 1/4in spacer washer each side. Pinned at both ends, the stay pushes as well as pulls. $37.67 firm (2026-11-23).",
         datasheet="eng-specs/3001T514_Forged Galvanized Steel Turnbuckle-Not for Lifting.pdf"),
    Part("sp-stay-jaw-lh", "Turnbuckle jaw end fitting, 3/4in-10 LH, 5/8in pin", "fasteners-hardware",
         "swing", 2, "ea", 37.67, 37.67, "McMaster-Carr", part_no="3001T714", url="https://www.mcmaster.com/3001T714/",
         spec="Forged galvanized steel jaw end, 3/4in-10 LEFT-hand, 10.5in thread, 14.375in overall, 5/8in clevis pin, 0.938in inside width (3001T714 datasheet) — the WALL-EYE end of each stay (sp-stay-jaw-rh is its right-hand twin at the panel); the pin passes the Ø17 eye hole with a 1/4in spacer washer each side. $37.67 firm (2026-11-23).",
         datasheet="eng-specs/3001T714_Forged Galvanized Steel Turnbuckle-Not for Lifting.pdf"),
    Part("sp-stay-jam-nut", "Jam nut pair, 3/4in-10 (1 RH + 1 LH), galvanized, turnbuckle lock", "fasteners-hardware",
         "swing", 2, "pair", 10.32, 10.32, "McMaster-Carr", part_no="3000T757", url="https://www.mcmaster.com/3000T757/",
         spec="Grade 2 galvanized steel jam nuts, 1-1/8in wide × 27/64in high, sold as one left-hand + one right-hand pair — one pair per stay, locking each jaw against the turnbuckle body once the stay is tensioned. The galvanized pair to match the hot-dip galvanized 3001T514/714 jaws they thread onto (McMaster lists 3000T757 for its 3/4in-10 galvanized jaw turnbuckles; 2995T902 is the plain-steel pair). $10.32 per pair (catalog page 2026-12-22).",
         note="2026-12-22: 2995T902 plain-steel pair ×4 → 3000T757 galvanized pair ×2 (each SKU is already an RH + LH pair)",
         datasheet="eng-specs/3000T757_Jam Nuts.pdf"),
    Part("sp-stay-spacer", "Spacer washer, 5/8in bore × 1/4in thick steel", "fasteners-hardware",
         "swing", 8, "ea", 2.19, 2.19, "Zoro", part_no="Z9186", url="https://www.zoro.com/ampg-flat-washer-for-screw-size-58-in-steel-plain-finish-z9186/i/G8766646/",
         spec="AMPG Z9186 plain steel flat washer for 5/8in: 1/4in thick × 1-1/4in OD, $2.19 ea (search listing 2026-12-11 — confirm the ID ≥16mm at order). Four per stay, one each side of the 3/8in (9.5mm) eye in each jaw's 0.938in (23.8mm) clevis, so the eye sits centered on the 5/8in pin. 2 stays × 2 jaws × 2 = 8. 5/8in (≥16mm) bore, ~1/4in (6mm) thick, ≥1-1/4in OD.", note="2026-12-21: 4 → 8 (a jaw at both ends)"),
    Part("sp-stay-wall-sleeve", "Stay-anchor crush sleeve stock — 1-3/8in OD × 1/4in wall DOM steel tube", "fasteners-hardware",
         "swing", 1, "ft", 35.88, 35.88, "McMaster-Carr", part_no="7767T761",
         url="https://www.mcmaster.com/7767T761/",
         spec="Low-carbon steel DOM mechanical tube, 1-3/8in (34.9mm) OD × 1/4in wall (Ø22.2mm bore clears the M16 shank). Cut into 8 sleeves, one on every transport-stay wall-anchor M16 through-bolt (2 anchors × 4), each cut to the MEASURED corrugation hollow (~28.4mm = 30mm depth − 1.6mm sheet) so the 225 N·m M16 Gr.8.8 preload (70.7 kN) clamps plate-sleeve-sheet instead of collapsing the corrugation: sleeve 124 MPa → SF 2.02 at 250 MPa mild-steel yield; sheet bearing SF 2.78 on Corten (345 MPa). 8 × 28.4mm + kerf ≈ 250mm fits in a 1 ft length. McMaster 7767T761, $35.88 per 1 ft (2026-11-22).",
         datasheet="eng-specs/7767T761_Low-Carbon Steel Round Tube.pdf"),
    Part("sp-stay-wall-bolt", "M16×2 × 90 hex head cap screw, class 8.8 zinc (Grainger 22TL84, 10-pack) — transport-stay wall anchors", "fasteners-hardware",
         "swing", 1, "pack-10", 34.06, 34.06, "Grainger", part_no="22TL84", modeled_const='FASTENERS["22TL84"]', url="https://www.grainger.com/product/22TL84", datasheet="eng-specs/grainger-22TL84.pdf",
         spec="8 used: 4 per near-wall anchor (2 anchors), through the inside 1/2in plate, the crush sleeve across the corrugation hollow, the 1.6mm wall sheet and the outside plate, 225 N·m (hingepanel Sheet 18 Detail C, report §5.2). The 90mm length covers the 55mm grip plus 2 washers, the split lock, the nut and two threads. Exterior penetration — bed in sealant. $34.06/10 (checked 2026-12-19).",
         note="2026-12-19: SKU Grainger 22TL84 (was est. $22–38). 2026-12-18: was fab-lot prose on sp-wall-stays"),
    Part("sp-stay-wall-nut", "M16×2 hex nut, class 8 zinc (Grainger 22UK56, 25-pack) — transport-stay wall anchors", "fasteners-hardware",
         "swing", 1, "pack-25", 11.08, 11.08, "Grainger", part_no="22UK56", modeled_const='FASTENERS["22UK56"]', url="https://www.grainger.com/product/22UK56", datasheet="eng-specs/grainger-22uk56.pdf",
         spec="8 used, one per stay-anchor M16 bolt (sp-stay-wall-bolt), on the outside plate. Class 8 zinc-plated steel, 24mm across flats × 13mm (datasheet). $11.08/25 (checked 2026-12-19).",
         note="2026-12-19: SKU Grainger 22UK56 (was est. $6–12/10)"),
    Part("sp-stay-wall-washer", "M16 flat washer, zinc steel, 30mm OD (Grainger 25DK62, 25-pack) — transport-stay wall anchors", "fasteners-hardware",
         "swing", 1, "pack-25", 5.96, 5.96, "Grainger", part_no="25DK62", modeled_const='FASTENERS["25DK62"]', url="https://www.grainger.com/product/25DK62", datasheet="eng-specs/grainger-25dk62.pdf",
         spec="16 used: under each M16 head and each nut (8 bolts). Zinc-plated 200HV steel, 17mm ID × 30mm OD × 3mm (datasheet). $5.96/25 (checked 2026-12-19).",
         note="2026-12-19: SKU Grainger 25DK62 (was est. $8–14)"),
    Part("sp-stay-wall-lock", "M16 split lock washer, zinc steel (Grainger 22UK12, 25-pack) — transport-stay wall anchors", "fasteners-hardware",
         "swing", 1, "pack-25", 3.96, 3.96, "Grainger", part_no="22UK12", modeled_const='FASTENERS["22UK12"]', url="https://www.grainger.com/product/22UK12", datasheet="eng-specs/grainger-22uk12.pdf",
         spec="8 used, one under each nut (sp-stay-wall-nut). Zinc-plated spring steel, 16.2mm ID × 27.4mm OD × 3.5mm (datasheet). $3.96/25 (checked 2026-12-19).",
         note="2026-12-19: SKU Grainger 22UK12 (was est. $6–12)"),
    Part("wall-bolt-sealant", "Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (2 cartridges, shared)", "adhesives-finishes",
         "swing", 8, "bolt", 2 * 14.12 / 121, 2 * 14.12 / 121, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Swing share (the 8 M16 stay wall-anchor bolts, sp-stay-wall-bolt, of the 113 exterior wall bolts) of the 2 sealant cartridges: a bead round each hole on the exterior skin before the outside anchor plate goes on, and round the head + washer after torquing — see the ibc-frame wall-bolt-sealant line for the full spec. Sikaflex-1a 6937T93, $14.12/cartridge (checked 2026-12-21).",
         note="2026-12-18: new share (the stay wall bolts were not sealed). 2026-12-21: Sikaflex-1a 6937T93 firm $14.12 × 2 (was est. $10–15)"),
    Part("sikaflex-primer", "Sikaflex primer, 3.4 fl oz bottle (1 bottle, shared)", "adhesives-finishes",
         "swing", 8, "bolt", 52.53 / 121, 52.53 / 121, "McMaster-Carr", part_no="7442A31", url="https://www.mcmaster.com/7442A31/",
         spec="Swing share (the 8 M16 stay wall-anchor bolts of the 121) of the one primer bottle, wiped on the zinc bolt head + washer before the Sikaflex-1a bead — see the ibc-frame sikaflex-primer line. McMaster 7442A31, $52.53 (checked 2026-12-21).",
         note="2026-12-22: new — primer under the Sikaflex-1a beads on galvanized / zinc surfaces"),
    Part("sp-door-frame-rhs", "2.000 × 1.000 × 0.120in mild-steel welded RHS, 240in sticks — fixed door frame + leaf top rail", "steel-structural",
         "door", 2, "240in stick", 178.80, 178.80, "Online Metals", "Metal Supermarkets", part_no="10125", url="https://www.onlinemetals.com/en/buy/carbon-steel/1-x-2-x-0-12-carbon-steel-rectangle-tube-a500-a513-hot-rolled/pid/10125",
         dims="ORDER: rect. tube 2 × 1 × 0.120in, 2 × 240in sticks. CUT: stick 1 — 2 × 87in (2210mm); stick 2 — 91-13/16in (2332mm) + 78-15/16in (2005mm)", spec=(f"Door-frame threshold + stiles (hingepanel Sheet 19) and the leaf top rail (panel-top-rail), all 2 × 1 × 0.120in steel RHS (the 2in face = the seal landing). "
               f"CUTTING PLAN, two 240in (6,096mm) sticks, 1/8in kerf: STICK 1 — 2 stiles {DOOR_FRAME_STILE_L:.0f}mm = {2 * DOOR_FRAME_STILE_L:,.0f}mm; STICK 2 — threshold {DOOR_FRAME_W:.0f} + leaf top rail {HP_FRAME_TOP_L:.0f} = {DOOR_FRAME_W + HP_FRAME_TOP_L:,.0f}mm. "
               f"The {6096 - 2 * DOOR_FRAME_STILE_L - 3.2:.0f}mm and {6096 - DOOR_FRAME_W - HP_FRAME_TOP_L - 3.2:.0f}mm left over go to the MEASURED doorway. Measure the container's doorway before cutting (Sheet 19 note 7). "
               "Not weight-bearing: seal compression + cam-latch pull only. Online Metals #10125, $178.80 per 240in stick (checked 2026-12-22, LA will-call pickup) — cheaper than Metal Supermarkets' 180in at $212.74.")),
    Part("door-header-plate", "A36 hot-rolled flat bar, 1/4 × 4in × 9 ft — door-frame header plate + 2 wall tabs", "steel-structural",
         "door", 1, "ea", 99.62, 99.62, "Metal Supermarkets", "Online Metals", part_no="a36-flat-0.25x4x108", url="https://www.metalsupermarkets.com/", datasheet="no sheet published",
         dims="ORDER: A36 HR flat bar 1/4 × 4in × 9 ft. CUT: 1 × 91-13/16in (2332mm) + 2 × 6in (152mm) wall tabs; the ~3-15/16in offcut, ripped down the middle, gives the 2 film-plane near side plates (3-15/16 × 1-15/16in)", spec=(f"ONE piece {DOOR_FRAME_W:.0f}mm + {len(DOOR_TAB_ZS)} wall tabs {DOOR_TAB_L}mm (hingepanel Sheet 19) from a 9 ft (2,743mm) length (cut to order). The plate: {HEADER_PLATE_BOLT_N}× Ø11 at {HEADER_PLATE_BOLT_P}mm, the end bays {HEADER_PLATE_BOLT_P - HEADER_PLATE_BOLT_IN}mm (hingepanel Sheets 12 Detail B / 19); its two top corners notched {HEADER_PLATE_NOTCH}mm long from Z{HP_CORNER_Z_TOP} up, round the corner castings (cut after checkpoint 2). Welded across the stile tops and bolted to the "
               "inside face of the container's door header; the panel's top EPDM compresses on it. Metal Supermarkets $99.62 for 9 ft (checked 2026-12-22; no spec sheet)."),
         note="2026-12-22: firm, Metal Supermarkets $99.62 / 9 ft (was est. $56–101)"),
    Part("door-frame-sealant", "Paintable sealant — one-part polyurethane, Sikaflex-1a black, 10.1 fl oz cartridge — door frame", "adhesives-finishes",
         "door", 1, "ea", 14.12, 14.12, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Light and weather seal round the fixed door frame (hingepanel Sheet 19): the 4mm gap between each stile and its corner post, full height, plus a bed under the header plate and round its ends, and a bead up the 5mm gap between each notch and its corner casting, about 250 mL of the 10.1 fl oz (300 mL) cartridge. Sikaflex-1a (McMaster 6937T93, $14.12 checked 2026-12-21) — the same product as the wall-bolt and W5 seam sealant, a third cartridge: polyurethane bonds the primed steel and takes the flat-black paint over it (silicone can't be painted).",
         note="2026-12-21: Sikaflex-1a replaces the Maxisil silicone cartridge (ll-silicone-sealant door share retired; -$5.79)"),
    Part("sp-door-fab", "Welding / fabrication", "fabrication-labor",
         "door", 1, "lot", 255, 425, "Local fab", spec="The leaf's pivot-edge stile gets a 1/4in plate, 44.7mm square, let into each end, 3mm bevel weld all round, ground flush (W8, hingepanel Sheet 14; plates from ibcf-bar-packer; $5, estimate). Frame weldment (threshold, 2 stiles, header plate, stile-top caps; hingepanel Sheet 19), bolted into the container's doorway (8× M10 into the door header, 6 self-drilling screws into the sill, 2 wall tabs on the fixed left box — door-frame-anchor-* + door-tab / door-sill lines; reversible, no hot work on the container) + the fixed FAR box at the pivot end (the same 4mm welded tube, 28 × 69mm, Z282–2290, bolted to the far stile, EPDM cut seal on its swing face; hingepanel Sheets 8/9) + the fixed left BOX (closed 28 × 180 × 4mm welded plate tube, Yd0–180, Z282–2290) that carries the 2 cam-latch strike doublers and seals on the perimeter EPDM against the door-frame left stile (one compressed-EPDM gap out from the panel). Plate stock on door-box-plate, the 12mm ply on door-fixed-left-ply."),
    Part("door-frame-anchor-bolt", "M10×1.5 × 50 hex head, class 8.8 zinc (McMaster 91280A642, 25-pack) — door-frame header plate + pivot roof bracket", "fasteners-hardware",
         "door", 1, "pack-25", 10.19, 10.19, "McMaster-Carr", part_no="91280A642", modeled_const='FASTENERS["91280A642"]', url="https://www.mcmaster.com/91280A642/", datasheet="eng-specs/91280A642_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf",
         spec=f"{HEADER_PLATE_BOLT_N + 1 + len(PIVOT_ROOF_BOLT_DXS)} used: {HEADER_PLATE_BOLT_N} hold the door frame's header plate to the container's door header at Z{HEADER_PLATE_BOLT_Z}, {HEADER_PLATE_BOLT_P}mm apart ({HEADER_PLATE_BOLT_P - HEADER_PLATE_BOLT_IN}mm at each end), heads in the room (hingepanel Sheets 12 Detail B / 19); 1 ties the header plate to the fixed left box at Z{DOOR_TIE_Z} (Sheet 19); {len(PIVOT_ROOF_BOLT_DXS)} hold the pivot post's roof bracket to the container's top side rail (Sheet 18 Detail F). All into M10 rivet nuts. Threaded to the head, so the short grip is fine; 17mm hex × 6.4mm (datasheet). $10.19/25 (checked 2026-12-19).",
         note="2026-12-21: header plate 8 + tie bolt 1 + roof bracket 3"),
    Part("bolt-m12x70-flush", "M12×70 countersunk socket screw, class 10.9 alloy steel, zinc (McMaster 91263A945)", "fasteners-hardware",
         "door", 4, "ea", 5 * 10.60 / 25, 5 * 10.60 / 25, "McMaster-Carr", part_no="91263A945", modeled_const='FASTENERS["91263A945"]',
         url="https://www.mcmaster.com/91263A945/", datasheet="eng-specs/91263A945_Zinc-Plated Alloy Steel Hex Drive Flat Head Screw.pdf",
         spec="The fixed left box → near side wall at the cam latches, 2 per wall tab (hingepanel Sheet 19). Grip 6.35 + 30 + 8 = 44mm. The nuts, washers, split locks, crush sleeves and sealant for these 4 are spares of the shared packs already bought (90591A181, 91166A290, 91202A246, 7767T236, wall-bolt-sealant); the 2 outside plates (100 × 100 × 8mm) are offcuts of wall-seat-saddle-8mm. Head flush in a 90° countersink in the 5/16in or 8mm outside plate, so the cargo door folds right back; nut inside. Head Ø24 × 6.5mm, 8mm hex key; 90 N·m at the nut. Class 10.9 is from the McMaster product page (2026-12-25), not the drawing. $10.60/5 (checked 2026-12-25) → 5 packs for the 25 (door 4 / film 8 / walkway 13), no spares."),
    Part("door-sill-screw", "Self-drilling screw, #14×3½″ 410 SS (McMaster 90822A536) — door-frame threshold → container door sill", "fasteners-hardware",
         "door", DOOR_SILL_SCREW_N, "ea", 0, 0, "McMaster-Carr", part_no="90822A536", modeled_const='FASTENERS["90822A536"]', url="https://www.mcmaster.com/90822A536/", datasheet="eng-specs/90822A536_410 Stainless Steel Flanged Hex Head Drilling Screw.pdf",
         spec=f"{DOOR_SILL_SCREW_N} of the 8 spares in the 4 shared packs (ibcf-floor-tek + walkway-floor-tek use 32 of 40): down through both threshold walls (Ø7 clearance) into the sill plate; hold the foot of the door frame (hingepanel Sheet 19). The tip drills up to 5.3mm of steel; the sill is assumed 4.5mm, MEASURE.",
         note="2026-12-21: new — no cost, from the floor-screw packs' spares"),
    Part("door-frame-anchor-washer", "M10 flat washer, zinc steel, 20mm OD (McMaster 91166A280, 100-pack) — door-frame anchors", "fasteners-hardware",
         "door", 1, "pack-100", 6.11, 6.11, "McMaster-Carr", part_no="91166A280", modeled_const='FASTENERS["91166A280"]', url="https://www.mcmaster.com/91166A280/", datasheet="eng-specs/91166A280_Zinc-Plated Steel General Purpose Washer.pdf",
         spec=f"{HEADER_PLATE_BOLT_N + DOOR_TIE_SPACER_N + DOOR_TIE_HEAD_N + len(PIVOT_ROOF_BOLT_DXS) * (1 + PIVOT_ROOF_SHIM_N)} used: {HEADER_PLATE_BOLT_N} under the header-plate bolt heads, {DOOR_TIE_SPACER_N} as the tie bolt's spacer + {DOOR_TIE_HEAD_N} under its head, and the pivot roof bracket's {len(PIVOT_ROOF_BOLT_DXS)} heads + {len(PIVOT_ROOF_BOLT_DXS) * PIVOT_ROOF_SHIM_N} shims ({PIVOT_ROOF_SHIM_N} per bolt nominal; spares for the measured gaps are in the pack). Zinc-plated steel, 10.5mm ID × 20mm OD × 1.8–2.2mm (datasheet). $6.11/100 (checked 2026-12-19).",
         note="2026-12-19: SKU 91166A280 (was est. $6–10)"),
    Part("door-frame-anchor-rivnut", "M10×1.5 twist-resistant rivet nut, zinc yellow-chromate steel, 3.8–7.9mm grip (McMaster 95105A207, 10-pack) — blind anchors in the container door-opening steel", "fasteners-hardware",
         "door", 1, "pack-10", 11.43, 11.43, "McMaster-Carr", part_no="95105A207", url="https://www.mcmaster.com/95105A207/",
         spec=f"{HEADER_PLATE_BOLT_N + 1} used: {HEADER_PLATE_BOLT_N} in the inside face of the container's door header, 1 in the fixed left box's exterior wall (tie bolt), each in a match-drilled hole at install — closed sections with no access behind, so a blind threaded insert. Drill Ø13.5; body Ø13.5 × 20.5mm, flange Ø17.4 × 0.9mm, installed length 10.8mm; ribbed body so it can't spin when the anchor is torqued. Grip 3.8–7.9mm — MEASURE the header's wall before drilling; under 3.8mm use the 0.7–3.8mm sibling 95105A199 ($8.12/10). Zinc steel to match the zinc class 8.8 bolt and the Corten post (stainless would be the cathode in the steel). Set with door-frame-rivnut-tool. $11.43/10 (checked 2026-12-19).",
         note="2026-12-19: SKU chosen (was 25-pack estimate $25–45). 2026-12-18: rivet nuts decided (no direct tap)"),
    Part("door-frame-rivnut-tool", "Wrench-drive rivet nut installation tool, M10×1.5 (McMaster 96349A866)", "tools-safety",
         "door", 1, "ea", 36.62, 36.62, "McMaster-Carr", part_no="96349A866", url="https://www.mcmaster.com/96349A866/",
         spec="Sets the 9 M10 steel door-frame rivet nuts (door-frame-anchor-rivnut) and the 3 for the pivot roof bracket (sp-pivot-roof-rivnut): thread the nut onto the mandrel, hold the 7/8in hex body with a wrench and turn the 11/16in hex drive nut with a ratchet. A draw bolt alone can spin an M10 steel nut in the hole before it collapses. $36.62 (checked 2026-12-19).",
         datasheet="eng-specs/96349A866_Wrench-Drive Rivet Nut Installation Tool.pdf"),
    Part("door-box-plate", "A36 hot-rolled steel sheet, 8 ga (0.164in ≈ 4.2mm), 24 × 96in — fixed left + far boxes, strike doublers (+ bridge-tab / stand-off offcuts)", "steel-structural",
         "door", 1, "ea", 120, 220, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A36 HR sheet 8 ga (0.164in) × 24 × 96in. CUT: strips 79-1/16in long (2008mm): 2 × 6-13/16in + 2 × 2-11/16in walls + 4 × 13/16in webs, + 2 strike doublers 2-3/4in tall", spec=f"Plate for the two fixed boxes (hingepanel Sheets 8/9/12): each a closed welded tube {HP_CORNER_Z_TOP - 282}mm tall (Z282–{HP_CORNER_Z_TOP}, under the corner casting: cut after checkpoint 2) — LEFT 28 × {HP_FIXED_BOX_YD1:g}: 2 walls {HP_FIXED_BOX_YD1:g} wide + 2 webs 20 wide; FAR 28 × 69: 2 walls 69 wide + 2 webs 20 wide — ≈565mm of strips side by side + kerfs, fits a 24in (610mm) width; + the 2 cam-latch strike doublers (70 tall) from the offcut. 8 ga is the nearest US stock to the drawn 4mm wall. The 2 bridge tabs (6mm — keep ≤0.24in, the 1619A74's grip, so 3/16in plate, not 1/4in) and the 2 stand-off bars (13 × 40 × 70mm, 1/2in flat bar) are shop offcuts. SKU pending; est. $120–220.",
         note="2026-12-22: Metal Supermarkets stocks the 8 ga sheet but gives no online quote — request one in store / by phone. SKU pending — material est. 2026-12-18 (was in the sp-door-fab lot prose)"),
    Part("door-fixed-left-ply", f"15/32in (12mm) BC/ACX exterior sanded plywood, 4×8 sheet — fixed left ply", "timber-ply",
         "door", 1, "sheet", 35, 55, "Home Depot", "Lowe's",
         spec=f"ONE piece {HP_FIXED_BOX_YD1:g} × {HP_CORNER_Z_TOP - 282}mm × {HP_FIXED_PLY_T}mm on the interior face of the fixed left box (Yd0→{HP_FIXED_BOX_YD1:g}, Z282–{HP_CORNER_Z_TOP}), its inboard edge chamfered 45° across the ply where the swing cut's EPDM seals; cam-latch release slots cut through it (hingepanel Sheets 8/12, 3D near_leaf). Standard exterior grade (BC/ACX), sealed edges + flat black. No 12mm sheet is otherwise bought; the rest of the sheet is spare. SKU pending; est. $35–55.",
         note="SKU pending — 2026-12-18 (was unregistered; the 18mm 'Fan-B fixed side part' it replaces is removed from the cut sheets)"),
    Part("door-box-bolts-m8", f"Fixed left box → door-frame stile bolt — M{HP_BOX_BOLT_D}×{HP_BOX_BOLT_L} Class 8.8 hex head (McMaster 91280A550, 25-pack, {2 * len(HP_BOX_BOLT_ZS)} used — near + far box)", "fasteners-hardware",
         "door", 1, "pack-25", 12.62, 12.62, "McMaster-Carr", part_no="91280A550", url="https://www.mcmaster.com/91280A550/",
         spec=(f"{2 * len(HP_BOX_BOLT_ZS)} used, one per box bolt, near + far box (hingepanel Sheet 8): M8 × 1.25 × 60mm Class 8.8 zinc-plated hex head, 22mm min thread, "
               f"from the door frame's exterior face through the 2×1×0.120in stile, the spacer (door-box-bolts-spacer) across the EPDM zone and the box wall "
               f"into the weld nut (door-box-bolts-weldnut). Grip: stile 25.4 + spacer {HP_BOX_SLEEVE_L:.0f} + box wall 4 + nut {HP_BOX_NUT_H} + washer 1.6 = {25.4 + HP_BOX_SLEEVE_L + 4 + HP_BOX_NUT_H + 1.6:.1f}mm. On the stile CL, "
               "clear of the cam-latch strike doublers. 2026-12-17 owner pick."),
         datasheet="eng-specs/91280A550_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("ll-mullion-washer-m8", f"M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270) — door-box bolt heads ({2 * len(HP_BOX_BOLT_ZS)})", "fasteners-hardware",
         "door", 2 * len(HP_BOX_BOLT_ZS), "ea", 3.32 / 40, 3.32 / 40, "McMaster-Carr", part_no="91166A270", modeled_const='FASTENERS["91166A270"]', url="https://www.mcmaster.com/91166A270/",
         spec="Under each box-bolt head on the door frame's exterior face. General-purpose ISO 7089 200 HV washer — the class ISO 7089 assigns to bolts up to property class 8.8, so it suits the M8 8.8 box bolts; replaces the hardened class-8.8 washer 91455A130 (100-pack, 10 used) on 2026-12-20. Same 16mm OD. From the shared 91166A270 100-pack (40 used: lightlock 16 / door 10 / shelf 8 / panel 2 / ventilation 4).",
         datasheet="eng-specs/91166A270_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("door-box-bolts-weldnut", f"M8 square weld nut, unfinished steel, 14mm wide × {HP_BOX_NUT_H}mm (McMaster 93975A740, 100-pack, {2 * len(HP_BOX_BOLT_ZS)} used)", "fasteners-hardware",
         "door", 1, "pack-100", 18.12, 18.12, "McMaster-Carr", part_no="93975A740", url="https://www.mcmaster.com/93975A740/",
         spec=(f"Projection-welded inside each fixed box's exterior wall before the box is closed, one per box bolt; Ø8.4 hole in the 4mm wall. "
               f"Square (four projections) for the strongest hold; unfinished steel to weld to the uncoated box plate. Chosen from the McMaster M8 weld-nut range 2026-12-17."),
         datasheet="eng-specs/93975A740_Square Weld Nuts.pdf"),
    Part("door-box-bolts-spacer", f"M8 box-bolt compression sleeves, {HP_BOX_SLEEVE_OD}mm OD × {HP_BOX_SLEEVE_L:.0f}mm (cut from the 7767T236 DOM sleeve stock)", "fasteners-hardware",
         "door", 2 * len(HP_BOX_BOLT_ZS), "ea", 0, 0, "Local fab", modeled_const="HP_BOX_SLEEVE_OD/HP_BOX_SLEEVE_L",
         spec=(f"The compression stop: one per box bolt through the perimeter EPDM between the stile and the box — its {HP_BOX_SLEEVE_L:.0f}mm length is the "
               f"closed EPDM gap, compressing the {HP_EPDM_T}mm (3/4in) 8694K97 strip {(1 - HP_BOX_SLEEVE_L / HP_EPDM_T) * 100:.0f}%. Cut from the ibc-wall-sleeve stock (1in OD × 0.188in wall DOM, McMaster 7767T236, Ø15.9 bore over the M8): "
               f"{2 * len(HP_BOX_BOLT_ZS)} × ({HP_BOX_SLEEVE_L:.0f}mm + kerf) ≈ {2 * len(HP_BOX_BOLT_ZS) * (HP_BOX_SLEEVE_L + 3):.0f}mm, ends faced square. The {HP_BOX_SLEEVE_OD}mm OD lands its outer edge on the EPDM strip's edge (tbs_constants assert). "
               "The M8 8.8 preload (~16 kN) on the ~308 mm² ring is ~52 MPa. Dry zone, painted with the frame."),
         note="2026-12-21: 18-8 92871A844 ($5.88 ea) → cut from the DOM sleeve stock"),
    Part("panel-rhs-frame", "2.000 × 2.000 × 0.120in mild-steel SHS — 240in STICK ×4 (swing-leaf frame + drum cage, sticks 1–4)", "steel-structural",
         "panel", 4, "ea", 232.01, 232.01, "Online Metals", "Metal Supermarkets", part_no="10343", url="https://www.onlinemetals.com/en/buy/carbon-steel/2-x-0-12-carbon-steel-square-tube-a500-a513-hot-rolled/pid/10343",
         dims="ORDER: A500 square tube 2 × 2 × 0.120in, 4 × 240in sticks. CUT: see the per-stick plan (2109 = 83-1/16in, 2094 = 82-7/16in, 2018 = 79-7/16in, 2008 = 79-1/16in, 860 = 33-7/8in, 838 = 33in mm)", spec=(f"Swinging-leaf frame (hingepanel Sheet 8 member schedule): free-edge stile {HP_FRAME_VERT_L:.0f}, pivot-edge stile {HP_FRAME_PIVOT_L:.0f} (under the corner casting), "
               f"2× center-zone jambs {HP_FRAME_JAMB_L:.0f} (welded to the drum-cage back posts), "
               f"corner bottom rails + top beams 2× {HP_FRAME_NEAR_L:.0f} + 2× {HP_FRAME_FAR_L:.0f} = {HP_FRAME_RHS_TOTAL / 1000:.1f} m"
               ". The drum header + sill are the cage's own back rails (lightlock); the top rail is 2×1 (panel-top-rail). "
               "ONE ORDER with the drum cage (sp-drum-cage, LT Sheet 13: 4× 2094 posts, 4× 838 + 4× 860 rails, 1× 860 top axle beam) — 26.2 m of 2×2, "
               "ordered as 4× 240in (this line) + 1× 120in (panel-rhs-frame-120). "
               "CUTTING PLAN (1/8in kerf): STICK 1 — 2094 + 2094 + 860 + 860 (≈175 offcut); STICK 2 — 2094 + 2094 + 860 + 860 (≈175); "
               "STICK 3 — 2109 + 2018 + 860 + 838 (≈258); STICK 4 — 2109 + 2008 + 838 + 838 (≈290). Online Metals #10343 $232.01 per 240in (checked 2026-12-22, LA will-call pickup; Metal Supermarkets $304.86).")),
    Part("panel-rhs-frame-120", "2.000 × 2.000 × 0.120in mild-steel SHS — 120in STICK 5 (drum-cage + leaf-frame shorts)", "steel-structural",
         "panel", 1, "ea", 116.02, 116.02, "Online Metals", "Metal Supermarkets", part_no="10343", url="https://www.onlinemetals.com/en/buy/carbon-steel/2-x-0-12-carbon-steel-square-tube-a500-a513-hot-rolled/pid/10343",
         dims="ORDER: A500 square tube 2 × 2 × 0.120in × 120in. CUT: 33in (838mm) + 2 × 20-9/16in (523mm) + 2 × 16-7/16in (418mm)", spec=("STICK 5 of the 2×2 order (see panel-rhs-frame): 838 + 523 + 523 + 418 + 418 (≈310 offcut, 1/8in kerf). "
               "Online Metals #10343 $116.02 for 120in (checked 2026-12-22, LA will-call pickup; Metal Supermarkets $175.53).")),
    Part("panel-top-rail", "2×1×0.120in steel tube — leaf top rail, on edge", "steel-structural",
         "panel", 1, "ea", 0, 0, "Online Metals", "Metal Supermarkets",
         dims="FROM sp-door-frame-rhs stick 2 (2 × 1 × 0.120in): 1 × 78-15/16in (2005mm)", spec=(f"CUT FROM the door-frame stick 2 (sp-door-frame-rhs carries the cost). Leaf top rail (hingepanel Sheet 8): 2×1×0.120in rectangular tube standing ON EDGE (50.8 tall × 25.4 deep, exterior face flush "
               f"with the frame), 1 × {HP_FRAME_TOP_L:.0f} between the free-edge stile and the pivot-edge vertical. The 25.4 depth keeps the "
               "transport swing clear of the TL film-rail joint. Carries the skin + frame tie only (no hinge/stay loads). Same section as the "
               "walkway cantilever frame (walkway-cantilever-frame, bought as its own lot). Est. one ~2.1 m cut length; SKU pending.")),
    Part("panel-pp-skins", "1/8\" black HDPE sheet (48×96)", "plastics-sheet",
         "panel", 4, "sheet", 123.34, 123.34, "US Plastic Corp", "TAP Plastics", part_no="46684",
         url="https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705",
         spec="The panel's face skins (hingepanel Sheets 6/20), 4 sheets: the 2 center-zone face skins (exterior 960 × 2,016mm with two 50.8mm corner notches, interior 1,036 × 2,083mm, one per sheet); the 4 corner skins — the FAR pair (539 × 1,861mm) side by side on the third sheet, the NEAR pair (435 × 971mm) one, on its side, in that sheet's ~577mm remainder and one in the fourth sheet's remainder after the 2 B2 caps (968.4 × 890mm each, cut on it); the 3 slot-strip pieces (467 + 572 × 52.5mm, 1,009 × 23.3mm) from the ~250 × 1,780mm strip beside those caps. 1/8\" HDPE (weld-compatible with the HDPE housing/drum); the corner skins float in the bonded U-channel with one vertical Al rib each. US Plastics 46684 $123.34/sheet. Catalog checked 2026-12-09: black HDPE 1/8in × 48 × 96in, 20 lb."),
    Part("panel-fanb-ply", "Fan B swinging mount band ply (from the SYP sheets A–D offcut; cooler base from the UV-white sheet E)", "timber-ply",
         "panel", 1, "cut from the SYP sheets A–D", 0.0, 0.0, "shared (Plywood Cut Sheets)", part_no="303564747", url="https://www.homedepot.com/p/303564747",
         spec='23/32" (18mm) RTD Southern Yellow Pine exterior sheathing. The Fan B near corner is ply in two places: '
              'the SWINGING fan-mount band (415×890 cut, set into the near corner bay stile → near jamb on the bottom beam, '
              'exterior face flush with the frame; carries the fan, travels with the hinge leaf; bare ply, edges sealed + '
              'painted — hingepanel Sheets 11/13) and the pull-out corner apron '
              '(base + strips + lip cleats, billed separately as panel-bottom-apron). The band NESTS INTO THE SYP OFFCUT (Plywood Cut Sheets, sheets A–D) and the cooler stowage '
              'base plate (350×500) is cut from the UV-white sheet E, so no separate sheet is bought '
              '(was a dedicated ¾" PT sheet, retired 2026-09-30). STANDARD exterior per the project rule — PT was '
              'over-spec for a dry, vented mount. Seal cut edges.'),
    Part("panel-corner-stiffener", '1"×1"×1/8" Al angle, 8 ft — corner-zone skin ribs', "aluminum",
         "panel", 3, "ea", 12.47, 12.47, "Grainger", part_no="2EYP1", url="https://www.grainger.com/product/2EYP1", datasheet="listing: Grainger 2EYP1 (mfr 61A.125X1-96) — 6061-T6 Al equal-leg angle 1 × 1 × 1/8in, 8 ft, round leg edges, inside legs 7/8in, yield 40 ksi, AMS QQ-A-200 / ASTM B308; no PDF (2026-12-22)", dims="1 × 1 × 1/8in (25.4 × 25.4 × 3.18mm), 8 ft (2438mm); inside legs 7/8in",
         spec="Corner-zone skin ribs (hingepanel Sheet 20, 2026-12-16) — light-tightness is carried by the two black HDPE skins and the latch/fan load by the RHS frame + ply band, so each skin only needs stiffening against oil-can. ONE vertical rib per skin on the corner CL (2 per corner, 4 total; no horizontals — the bays are >3:1 tall, so they would cut the mid-bay deflection by under 15%): far 2× 1,848mm, near 2× 956mm (above the Fan-B ply band), standing on the bottom beam or band, 2mm short of the beam above so they can grow. Skin riveted to the rib at 300mm through vertical slots (round datum hole mid-height) so the HDPE can grow. 3× 8 ft (2,438mm) sticks: one per far rib + both near ribs from the third. Grainger 2EYP1 $12.20/8ft firm (2026-07-29) — the same order as the light-trap rim rings + channel strips (7 sticks). Catalog checked 2026-12-09: 6061-T6, 1 × 1 × 1/8in, 7/8in inside legs, 8 ft, mfr 61A.125X1-96 (ASTM B308); Grainger publishes no drawing."),
    Part("door-casting-foam", "Closed-cell EPDM or neoprene foam strip, black, 3/8in thick × 2in wide, adhesive back — under the two corner castings", "seals-gaskets",
         "door", 1, "strip", 10, 25, "McMaster-Carr",
         spec=f"Two pads {HP_CAST_FOAM[0]} × {HP_CAST_FOAM[1]}mm (300mm used) stuck to the underside of the container's two top corner castings at the cargo doors, from the header plate's notched edge back over the box, one corner cut away round the door post; the closed fixed boxes and the pivot-edge stile press them from 3/8in (9.5mm) to {HP_CAST_Z0 - HP_CORNER_Z_TOP:g}mm (hingepanel Sheet 19). Any soft closed-cell black strip of this section, 1 ft or longer. Order after checkpoint 2 (the castings are measured first). SKU pending; est. $10–25."),
    Part("panel-epdm-gasket", "Blended EPDM foam strip, 3/4in thick × 1-1/2in wide × 25 ft, adhesive back", "seals-gaskets",
         "panel", 4, "25 ft roll", 58.33, 58.33, "McMaster-Carr", part_no="8694K97", modeled_const="HP_EPDM_W/HP_EPDM_GAP", url="https://www.mcmaster.com/8694K97/", datasheet="eng-specs/8694K97_Light Duty Blended EPDM Foam Strip.pdf",
         spec=f"The 20mm (3/4in) compression light seals. Full 1-1/2in (38mm) width: perimeter seal (~10 m). Slit lengthwise into three 1/2in strips: the 2× vertical cut seals at Yd180/2287 (~5 m, HP_CUT_SEAL_W) + the pull-out apron joints (~3 m: base↔strip 45° chamfers, strip↔lip butts, strip ends↔jambs, pivot corner ~0.3 m — Sheet 16) = 8 m, from ~2.7 m of roll. Plus the 2 drum-side light-seal BAFFLES (light-trap model drum_side_light_seals; hingepanel Sheet 2): each fills the {_LT_BAFFLE_GAP}mm cage-wall → housing gap × {LT_SIDE_SEAL_T}mm × {_LT_BAFFLE_H:,}mm (between the cage beams) with {_LT_BAFFLE_FULL} full-width strips + one slit 1/2in strip laid edge to edge ({_LT_BAFFLE_FULL * HP_EPDM_W + 12.7:.1f}mm, ~{_LT_BAFFLE_FULL * HP_EPDM_W + 12.7 - _LT_BAFFLE_GAP:.0f}mm compressed across the gap), with a {LT_SIDE_FOOT[0]:.0f} × {LT_SIDE_SEAL_T} × {LT_SIDE_FOOT[1]:.0f}mm block of offcut under it on the axle beam, ≈ {_LT_BAFFLE_M:.1f} m of roll. The power panel's travel plate takes 0.7m of slit 1/2in strip (0.25 m of roll). The side walls' folds beside the fixed boxes and the apron's ends take one full-width strip each side, stood on edge from the floor to Z{HP_FOLD_FOAM_L}, cut to the measured fold (nominally up to 24mm deep) and bedded in black sealant (hingepanel Sheet 19) = {_LT_FOLD_M:.1f} m. Total ≈ {10 + 2.95 + _LT_BAFFLE_M + _LT_FOLD_M:.1f} m → 4 rolls = 30.5 m (~{30.48 - 10 - 2.95 - _LT_BAFFLE_M - _LT_FOLD_M:.1f} m spare). $58.33 per 25 ft (checked 2026-12-18).",
         note="2026-12-27: 5 → 4 rolls — no ring round the light trap's housing. 2026-12-26: 4 → 5 rolls — the side-wall fold strips. 2026-12-18: 3 → 4 rolls — the 2 drum-side light-seal baffles"),
    Part("panel-u-channel", "Aluminum U-channel, 3/16in slot (McMaster 9001K936, 8 ft)", "aluminum",
         "panel", 7, "ea", 18.77, 18.77, "McMaster-Carr", part_no="9001K936", url="https://www.mcmaster.com/9001K936/", modeled_const="HP_UCH_W", datasheet="eng-specs/9001K936_Architectural 6063 Aluminum U-Channel.pdf",
         spec="Corner-skin edge retention (hingepanel Sheet 20): one channel round every edge of the 4 corner skins — the skins float in it. SECTION: Architectural 6063 aluminum U-channel, 3/32in wall, 1/2in high × 3/8in wide outside → 0.19in (4.8mm) inside slot × 0.41in (10.3mm) inside leg: 1.6mm round the 3.18mm PANEL_SKIN_T skin, taken up by 1.5mm felt on the outer leg (panel-skin-felt), so the skin slides but can't rattle (hingepanel Sheet 20 note 2). Its inner leg is BONDED flat on the frame face with DP8010 (panel DP8010 line), open end flush with the frame's bay edge — no rivets (a rivet head would sit in the slot the skin slides in); the skin stands HP_SKIN_STANDOFF (2.4mm) off the face. TOTAL LENGTH: ≈15.0m — NEAR bay 418.8 × 958mm and FAR bay 524.2 × 1,850mm, both faces. CUTTING PLAN (8 ft = 2,438mm): 4 sticks carry one FAR vertical each (+ one FAR horizontal from each offcut); 2 sticks carry two NEAR verticals each (+ one NEAR horizontal from each offcut); 1 stick the last 2 NEAR horizontals → 7 sticks. $18.77 per 8 ft stick (checked 2026-12-17)."),
    Part("panel-skin-felt", "Black polyester felt tape, 1.5mm thick × 3/4in × 50 ft, adhesive back (JVCC FELT-065)", "seals-gaskets",
         "panel", 1, "50 ft roll", 15.73, 15.73, "FindTape", part_no="FELT-065/07550B", modeled_const="HP_FELT_T", url="https://www.findtape.com/JVCC-FELT-065-Polyester-Felt-Tape/p668/",
         datasheet="listing: FindTape FELT-065 — 59 mil (1.5mm) total, needle-punched polyester, synthetic rubber adhesive, -30 to 150°F, 130 oz/in adhesion (2026-12-27)",
         dims="1.5mm × 3/4in (19mm) × 50 ft (15.2m); slit lengthwise in two: 9.5mm × 30.5m, 15.2m used",
         spec="Also 30mm of the full width under the chemistry shelf, where its transport latch's cam lands (shelf Sheet 4), from the 50 ft roll's end: slit 15.17m. On the inside of each corner-skin channel's outer leg (hingepanel Sheet 20): takes up the play round the skin so it can't rattle, and still lets it slide as it grows. Polyester, so damp doesn't rot it. Stick it on at 16°C or warmer, before the channel is glued. Rated to 66°C: an exterior channel in full summer sun behind the closed cargo doors may come near that. Try it on an offcut of skin and channel first (Build Checkpoints §4)."),
    Part("panel-fanb-band-fix", "Fan-B band top cleat — one 8 ft 2×4 (ripped) + the 6 welded frame tabs from offcut", "fasteners-hardware",
         "panel", 1, "lot", 5, 8, "Home Depot",
         spec="Hingepanel Sheet 13 Details B/C. Band → frame: 6 flat tabs 6 × 36 × 40mm cut from steel flat-bar offcut ($0), welded edge-on to the free-edge stile + near jamb bay faces (3 each), lying on the ply's interior face. Top cleat: one 8 ft 2×4 ripped to 33 × 38mm × 415mm (the near interior skin's bottom channel bonds to it), glued (panel-gflex). This line is the 2×4 only (est. $5–8); the band's fasteners come from packs already bought (2026-12-20): 8× M8×20 hex class 8.8 (ll-mullion-bolt-m8; 6 tabs + 2 duct-flange bolts, a 91166A270 washer under the 2 duct-flange heads) into 8× M8 pronged tee-nuts set from the ply's exterior face, flange counterbored flush (shelf-tnut-m8, one more 10-pack); 4× #8 × 1-1/4in flat-head wood screws from the ply's exterior face into the 33mm cleat (wood-screw-8x1-25 — a 13.75mm bite, enough for a glued cleat); 4× #14 × 3/4in sheet-metal screws fixing the Fan-B louver adapter plate (pclip-screws).",
         note="2026-12-20: fasteners drawn from shared packs (fastener consolidation); was an est. $25–40 lot incl. the hardware"),
    Part("ll-mullion-bolt-m8", "M8×1.25 × 20 hex head, class 8.8 zinc (McMaster 91280A083) — Fan-B band tabs + duct flange", "fasteners-hardware",
         "panel", 8, "ea", 11.17 / 20, 11.17 / 20, "McMaster-Carr", part_no="91280A083", modeled_const='FASTENERS["91280A083"]', url="https://www.mcmaster.com/91280A083/",
         spec="8 used: 6 from the interior through the welded frame tabs + 2 through the duct mounting flange, into the M8 pronged tee-nuts set from the ply's exterior face (hingepanel Sheets 11/13). 6mm tab + 18mm ply: the 20mm bolt engages 14mm of the 17.3mm tee-nut barrel, tip inside the ply. From the shared 91280A083 50-pack (20 used: lightlock 8 / panel 8 / ventilation 4).",
         datasheet="eng-specs/91280A083_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("ll-mullion-washer-m8", "M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270) — Fan-B duct-flange bolts", "fasteners-hardware",
         "panel", 2, "ea", 3.32 / 40, 3.32 / 40, "McMaster-Carr", part_no="91166A270", modeled_const='FASTENERS["91166A270"]', url="https://www.mcmaster.com/91166A270/",
         spec="Under the 2 Fan-B duct-flange M8×20 heads (the hex-flange bolts they replace carried their own washer face). From the shared 91166A270 100-pack (40 used).",
         datasheet="eng-specs/91166A270_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("shelf-tnut-m8", "M8 pronged tee-nut, zinc (McMaster 98965A106, 10-pack) — Fan-B band", "fasteners-hardware",
         "panel", 1, "pack-10", 5.78, 5.78, "McMaster-Carr", part_no="98965A106", url="https://www.mcmaster.com/98965A106/", datasheet="eng-specs/98965A106_Zinc-Plated Steel Tee Nut Inserts for Wood.pdf",
         spec="8 of 10: the Fan-B band anchors (6 tabs + 2 duct flange), set from the ply's exterior face, flange counterbored flush (hingepanel Sheets 11/13). McMaster 98965A106 4-prong M8×1.25, 17.3mm installed length, 9.5mm drill. The shelf's 2 come from its own pack. $5.78/10 (checked 2026-12-19)."),
    Part("pclip-screws", "#14 × 3/4in Phillips rounded-head sheet-metal screw, zinc (McMaster 90190A313) — Fan-B louver adapter plate", "fasteners-hardware",
         "panel", 4, "ea", 2 * 13.89 / 183, 2 * 13.89 / 183, "McMaster-Carr", part_no="90190A313", modeled_const='FASTENERS["90190A313"]', url="https://www.mcmaster.com/90190A313/", datasheet="eng-specs/90190A313_Phillips Rounded Head Screws for Sheet Metal.pdf",
         spec="4 used: the Fan-B louver adapter plate's corners (290 × 260mm) through Ø6.8 holes into Ø4.4 pilots in the ply band, 16mm deep (ventilation Sheet 3, hingepanel Sheet 11). From the P-clip packs, 3 × 100 (213 used: water 131 / panel 4 / electrical 78)."),
    Part("panel-gflex", "West System G/flex 650-8 toughened epoxy (two 4 fl oz bottles)", "adhesives-finishes",
         "panel", 1, "ea", 32.14, 35.74, "Aircraft Spruce", "Zoro", part_no="650-8", url="https://www.aircraftspruce.com/catalog/cspages/gflex3.php",
         spec="Aluminum → wood bonds DP8010 is not specified for: the two near-corner skin bottom channels (9001K936) onto the Fan-B ply face and the top cleat face, and the cleat → ply glue line (hingepanel Sheet 13 Detail C, Sheet 20 note 7). West System lists aluminum, metals and difficult-to-bond woods; 1:1 mix. The surplus (~1 fl oz) also seals the chem-shelf ply edges (2026-12-21). $35.74 Aircraft Spruce / $32.14 Zoro (search listing, checked 2026-12-17 — confirm at order)."),
    Part("ll-dp8010", "3M Scotch-Weld DP8010 structural acrylic adhesive (1.52 fl oz / 45 mL cartridge)", "adhesives-finishes",
         "panel", 2, "ea", 64.26, 64.26, "Haus of Tools", "McMaster-Carr", part_no="3M 7100036717", url="https://hausoftools.com/products/3m-scotch-weld-structural-plastic-adhesive-dp8010-blue-45-mlduo-pak",
         spec="Bonds the 9001K936 edge channel's inner leg (12.7mm wide) flat on the frame face, ≈15m (panel-u-channel): a ~0.2mm bond line ≈ 40 mL, plus a mixing nozzle per batch (short work life) → 2 cartridges. Clean + prime the steel. Same SKU as the light-trap laps (lightlock line). Haus of Tools $64.26 (checked 2026-12-22; was McMaster $76.29).", note="2026-12-18: 3 → 2 with the U-channel cut to the drawn ≈15m"),
    Part("panel-cam-latch", "Lift-and-turn tight-hold cam latch (McMaster 1619A74)", "fasteners-hardware",
         "panel", 2, "ea", 30.57, 30.57, "McMaster-Carr", part_no="1619A74", modeled_const="HP_LATCH_HEAD_D/HP_LATCH_SHANK_D", url="https://www.mcmaster.com/1619A74/",
         spec="TWO interior-mounted latches on the OPENING (free) edge of the swinging panel — top + bottom — clamping it to the fixed door frame (the pivot edge is hinged; a frame stop takes the outward direction, so only the free edge needs latching). Turns from the INTERIOR face. Each mounts through a 6mm steel BRIDGE TAB (11/16in hole) welded via a stand-off bar to the leaf free-edge stile, reaching back over the swing cut onto the fixed left box; the cam bears on a 4mm strike doubler behind the box's interior flange and draws the leaf outward onto its stop; released, it turns up into an 18 × 52mm slot (hingepanel Sheet 12 Detail A). Panel opens INWARD only. 150 lbf max clamp; ADJUSTABLE latching distance 1-3/4 to 2-1/8in (44-54mm); 0.24in max panel thk; Ø1.65in (41.9mm) mounting through-hole per the 1619A74 datasheet (the 6mm bridge tab is 70mm tall, so ~14mm of tab each side); black-painted zinc; mounting fasteners incl. Lift-and-turn = vibration-resistant for transport + hand-releasable from inside for egress. Tab, stand-off bar + doubler are steel offcuts (frame fab). $30.57 ea firm.", note="NEW 2026-08-28 — replaces the recessed Southco C2-33; qty 2 (opening edge only, was 4 corners); adjustable 150 lbf cam latch, welded stub-wall keeper",
         datasheet="eng-specs/1619A74_Lift-and-Turn Tight-Hold Cam Latch.pdf"),
    Part("panel-b2-bay", "1/8\" black HDPE sheet (48×96, ×2)", "plastics-sheet",
         "panel", 2, "sheet", 123.34, 123.34, "US Plastic Corp", "TAP Plastics", part_no="46684",
         url="https://www.usplastic.com/catalog/item.aspx?itemid=136961&catid=705",
         spec="B2 punch-out bay — the 2 bay side walls (890 × 2,094mm, cage bottom → cage top), one per 4×8 sheet (hingepanel Sheet 6); the floor + roof caps come from the fourth panel-pp-skins sheet. 1/8\" HDPE (weld-compatible with the HDPE housing/drum). US Plastics 46684 $123.34/sheet. Catalog checked 2026-12-09: black HDPE 1/8in × 48 × 96in, 20 lb."),
    Part("panel-bay-edge-angle", "1 × 1 × 1/8in 6061-T6 Al angle, 8 ft (Grainger 2EYP1) — B2 bay-wall mouth-edge L-angles (×2)", "aluminum",
         "panel", 2, "ea", 12.47, 12.47, "Grainger", "Metal Supermarkets", part_no="2EYP1", url="https://www.grainger.com/product/2EYP1", modeled_const="LT_BAY_EDGE_L_LEG/LT_BAY_EDGE_L_T", datasheet="listing: Grainger 2EYP1 (mfr 61A.125X1-96) — 6061-T6 Al equal-leg angle 1 × 1 × 1/8in, 8 ft, round leg edges, inside legs 7/8in, yield 40 ksi, AMS QQ-A-200 / ASTM B308; no PDF (2026-12-22)",
         dims="ORDER: 6061-T6 Al angle 1 × 1 × 1/8in × 8 ft (Grainger 2EYP1), 2 sticks. CUT: 2 × 82-7/16in (2094mm)", spec="The 2 L-angle fixing rails on the MOUTH (front) vertical edges of the near/far B2 bay side walls, each cage bottom → cage top (2,094mm, one per 8 ft stick — no offcut of the other 2EYP1 sticks is that long): an outside edge trim — the HDPE lies flat on the post's side face, the upstand laps the skin's outer face and the post leg wraps round the post's FRONT face, capping the skin edge; the post leg rivets to the post's front face mid-lap (1/8in leg + 0.120in wall = 0.245in, 97525A425), the upstand rivets to the HDPE ONLY, 12.7mm (4D) in from the mouth (1/8in HDPE + 1/8in angle = 0.250in, 97525A425), with a Ø8 clearance drilled through the post's side wall behind each rivet so the tail sets in it (3D bay_wall_edge_l_strips + bay_wall_cage_rivets; hingepanel Sheets 2 and 6). Same angle as the light trap's rim, channel-strip and rib sticks — one Grainger order. $12.20 (2026-07-29; 8 ft ships oversize — store pickup).",
         note="2026-12-21: 1-1/2 × 1-1/2 → 1 × 1 × 1/8in 2EYP1 (owner pick: HDPE riveted to the angle only; was est. $20–35 per stick, drawn 40 × 40 × 3mm)"),
    Part("panel-surround-rivets", "1/8\" 18-8 SS blind rivets, grip 0.188–0.250in — HDPE surround + corner-skin ribs (100-pack ×4)", "fasteners-hardware",
         "panel", 4, "pack", 13.83, 13.83, "McMaster-Carr", part_no="97525A425", url="https://www.mcmaster.com/97525A425/",
         spec="Fasten the HDPE surround (B2 bay walls + upper/lower floor caps + center-zone face skins) to the steel center-zone frame and drum cage — 270 as drawn in 3D (62 surround lap + 2× 28 bay wall → cage + 2× 43 roof/floor cap + 2× 33 edge-angle post leg → post front face) — plus 22 corner-zone skin → rib rivets (Sheet 20) + 35 slot-strip rivets + 42 for the interior face skin (Sheet 6) → 369 → 4× 100-pack (with the ones of ll-holder-rivets, inside the 600 bought). The bay walls' 66 mouth-edge rivets go on through the post wall and are the longer ll-rivets-housing. The corner-skin edge channels are BONDED, not riveted. GRIP: 1/8in HDPE + 0.120in RHS wall = 0.245in, HDPE + 1/8in rib = 0.250in and 1/8in edge-angle post leg + 0.120in RHS wall = 0.245in, all inside this rivet's 0.188–0.250in range (the 97525A435 of ll-rivets-housing grips 0.313–0.375in and would not set tight here). 1/8\" (Ø3.18) 18-8 SS low-profile head, drill #30 (Ø3.3), set with a DP8010 sealant bead for light-tightness at the surround lap. Same SKU as ll-holder-rivets. Hingepanel Sheets 7/20. $13.83/100 (checked 2026-12-17).", note="2026-12-28: the 66 mouth-edge rivets go to ll-rivets-housing (5 → 4 packs). 2026-12-25: + the interior face skin's 42 (4 → 5 packs). 2026-12-21: bay mouth edges recounted (stale 2× 31 post rows dropped, 2× 33 edge-angle post-leg rivets added; 358 → 362, same 4 packs). 2026-12-18: 2 → 4 packs (recounted from the 3D: 336 surround/cage rivets + 22 rib rivets). 2026-12-17: 97525A435 → 97525A425 (grip matched to the 0.21–0.25in stacks)",
         datasheet="eng-specs/97525A425_18-8 Stainless Steel Blind Rivets.pdf"),
    Part("panel-paint", "Flat black enamel, 1 qt ×2 — Rust-Oleum Stops Rust Protective Enamel 7776502 (brush)", "adhesives-finishes",
         "panel", 2, "qt", 18.48, 18.48, "Home Depot", "Lowe's", part_no="7776502", url="https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-1-Qt-Protective-Enamel-Flat-Black-Interior-Exterior-Paint-7776502/100186061",
         spec="Topcoat over panel-primer on the welded steel — leaf frame + drum cage (2×2 SHS, ~5.3 m²), fixed door frame + boxes (~2 m²) and the pivot hub/brackets — plus two coats on the bare Fan-B ply band (both faces + sealed edges, ~1.6 m² a coat); the HDPE skins are pre-pigmented black. 2 quarts. Oil-based interior/exterior enamel for wood and metal; practical coverage 4.5–10 m² per quart flat, recoat after 24 h, apply at 50–90°F (Rust-Oleum SRT-02 data sheet). Home Depot Internet # 100186061 (model 7776502), $18.48 (checked 2026-12-18); Lowe's does not stock 7776502 — its flat black quart is model 353586 (item 1931135)."),
    Part("panel-primer", "Rust-inhibiting metal primer, 1 qt ×2 — Rust-Oleum Stops Rust Clean Metal Primer (brush)", "adhesives-finishes",
         "panel", 2, "qt", 16, 22, "Home Depot", "Lowe's",
         spec="One coat on all the hinged-panel steel before the flat-black enamel (panel-paint): leaf frame + drum cage, fixed door frame + the two fixed boxes, pivot hub, brackets and mount plates (~8 m²) — degrease, scuff, prime the same day. Rust-Oleum Stops Rust Clean Metal Primer — the ONE primer for all the dry mild steel that is painted rather than powder-coated (the panel, door frame + boxes, pivot, stay anchor plates, the walkway exterior plates + floor sub-plates; see powder-coat-batch); the 2 quarts cover ~9–18 m² against ~9 m². Skip the faces the U-channel DP8010 bonds to (they take the adhesive's own primer). SKU pending — confirm the quart model at order; est. $16–22.",
         note="SKU pending — est. 2026-12-18"),
    Part("panel-seam-sealer", "Paintable seam sealer — one-part polyurethane, 10.1 fl oz cartridge", "adhesives-finishes",
         "panel", 1, "ea", 14.12, 14.12, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Hingepanel Sheet 8 weld W5: the jambs → drum-cage back posts are stitch-welded (50 @ 200mm, both edges, ×2); the gaps between stitches are filled with paintable seam sealer before priming so the joint is light-tight and doesn't wick water (~6.4 m of 150mm gaps). The same Sikaflex-1a as wall-bolt-sealant (McMaster 6937T93, black, 10.1 fl oz, $14.12 checked 2026-12-21); standard caulking gun. SKU pending — McMaster default; est. $10–15.",
         note="2026-12-21: Sikaflex-1a 6937T93 firm (was est. $10–15)"),
    Part("panel-bottom-apron", "Pull-out corner apron — fixed full-width base + 2 removable corner strips + leaf lip battens (B1) + 2 strip battens (B2) + the pivot-corner plates (18mm ext ply, from the SYP sheets A–D offcut) + CSK wood screws", "timber-ply",
         "panel", 1, "lot", 0, 0, "(SYP offcut + wood-screw-8x1-25)",
         spec="Closes the under-leaf floor gap at the two corner zones (hingepanel Sheet 16). A FIXED full-width BASE (Z0–130, continuous across the door bottom, never moves) + two REMOVABLE pull-out STRIPS at the corner zones (near Yd0–649, far Yd1713–2162 — each ends at a center-zone jamb; Z130–282, 18mm ply) that are simply ABSENT for the transport swing — the strip lifts OUT of the leaf's horizontal sweep (no fold arc; this is why it clears where the reverted fixed apron could not). Each strip LOCATES in a 45° chamfer in the base at the bottom (ext-low → int-high) and BUTTS a ply LIP cleat (B1) — a 36mm downstand UNDER the leaf at the top (no lap); B1 is screwed UP into the leaf's 2×2 bottom beam (M6 × 45 flat-heads into M6 rivet nuts @ ~150mm pitch); the near B1 starts at the free-edge stile, and a short FIXED cleat of the same section is screwed up under the fixed left box (Yd0 → box end). A SECOND ply batten (B2) is lapped on each strip's EXTERIOR face, coplanar with B1 — the two battens carry the exterior span draw latches (one at each strip end) that clamp the strip up to the leaf/lip on the door side (clear of the darkroom film beam). The drum-bay center (jamb to jamb, Yd649–1713) has NO pull-out — the fixed base closes Z0–130 and the drum's own vertical cage seals Z130→217. PIVOT CORNER (Yd2162–2362): a 125 × 146mm plate swings with the leaf on the far B1 (extended to the pivot line, Yd2287) over a 6mm EPDM strip on the base, backed on the door side by a 60 × 110mm lap of 1/8in black HDPE (skin offcut); past the pivot line a fixed 69 × 152mm plate and cleat stand on the base under the far box, with EPDM between the two plates and black sealant along the top. 18mm exterior SYP plywood, flat-black interior — the ~0.7 m² of ply (base + 2 strips + 2 lip battens B1 + 2 strip battens B2) NESTS INTO THE SYP OFFCUT (Plywood Cut Sheets, sheets A–D), so no separate apron sheet is bought. The B2 batten → strip joint: 9× #8 × 1-1/4in Phillips flat-head wood screws @ ~150mm (wood-screw-8x1-25), glued with wood-glue. The B1 fasteners are panel-bottom-apron-rivnut + panel-bottom-apron-screws. Draw latches + stow straps billed separately (panel-apron-draw-latch, panel-apron-strap); joint EPDM from the panel-epdm roll. Est.",
         note="REDESIGNED 2026-11-05 — fold-down apron → PULL-OUT corner apron (fixed base + removable strips + leaf lip + cam latches). Retires the 2× piano hinges / closed-cell foam labyrinth / 3mm-steel lapping board / over-center hold-up catches."),
    Part("wood-screw-8x1-25", "#8 × 1-1/4in Phillips flat-head wood screw (McMaster 90031A201, 100-pack) — apron B2 battens + Fan-B cleat", "fasteners-hardware",
         "panel", 19, "ea", 8.51 / 97, 8.51 / 97, "McMaster-Carr", part_no="90031A201", modeled_const="WS8_D, WS8_L", url="https://www.mcmaster.com/90031A201/", datasheet="eng-specs/90031A201_Phillips Flat Head Screws for Wood.pdf",
         spec="19 used here: 9 B2 batten → strip @ ~150mm + 6 at the pivot corner (2 leaf plate → B1, 4 fixed plate + base → its cleat; hingepanel Sheet 16) + 4 Fan-B top cleat from the ply's exterior face (Sheet 13). No. 8 (0.164in), 82° head Ø0.332in, 1-1/4in; 5/64in softwood pilot (datasheet). One 100-pack shared (99 used: water 61 / panel 19 / electrical 14 / shelf 5). Finish per the catalog page (confirm zinc at order). $8.51/100 (checked 2026-12-18)."),
    Part("panel-bottom-apron-screws", "M6 × 45 flat-head machine screws (ISO 10642, 90°), zinc — apron lip cleats B1", "fasteners-hardware",
         "panel", 1, "pack-50", 9.60, 9.60, "McMaster-Carr", modeled_const='FASTENERS["91420A444"]', part_no="91420A444", url="https://www.mcmaster.com/91420A444/", datasheet="eng-specs/91420A444_Steel Phillips Flat Head Screws.pdf",
         spec="15 used: 4 hold the right walkway's pipe cover down (walkway Sheet 9, Detail H) and 11 the apron: up through each B1 lip cleat, countersunk (90°, Ø6.6 through the 36mm ply) so the strip's register face stays flat — 9 into the M6 rivet nuts (ll-rivnut-m6, ~8mm of thread), 2 into tapped M6 holes in the fixed left box's 4mm bottom plate. McMaster 91420A444: M6 × 45 Phillips 90° flat head, Ø11 × 3mm head (datasheet). $9.60/50 (checked 2026-12-19).",
         note="2026-12-19: inch → metric (metric preference): was #10-24 × 1-3/4in 90273A423"),
    Part("panel-apron-brush", "Corrosion-resistant tight-seal strip brush, 1/8in SS backing, 1in overall, 0.008in black nylon, 7 ft (McMaster 74715T207) — apron-base brush", "seals-gaskets",
         "panel", 1, "7 ft", 30.24, 30.24, "McMaster-Carr", part_no="74715T207", url="https://www.mcmaster.com/74715T207/",
         datasheet="eng-specs/74715T207_Corrosion-Resistant Tight-Seal Brush.pdf",
         spec=f"One {APRON_BRUSH_YD[1] - APRON_BRUSH_YD[0]:,.0f}mm length under the drum cage and both jambs (Yd{APRON_BRUSH_YD[0]:.0f}–{APRON_BRUSH_YD[1]:,.0f}), cut with wire cutters from the 7 ft brush (spare left for a replacement), its 1/8in stainless backing (bottom Z{APRON_BRUSH_Z0:.1f}) in the side-flange holder (panel-apron-brush-holder) on the INTERIOR face of the fixed apron base; bristles stand up past the base top (Z{APRON_BASE_TOP}) {APRON_BRUSH_REACH}mm into the swinging cage's back bottom rail (Z{LT_CAGE_BOT}) to close the center floor gap (hingepanel Sheet 16 Detail G; 3D apron_base_geom). {APRON_BRUSH_H}mm (1in) overall, 0.008in black nylon, binding wire. Stainless backing for the door-threshold floor. $30.24 / 7 ft (checked 2026-12-19). Decided 2026-12-19 (Option A, face mount — replaces the 74405T126 + 8813T426 that could not fit the 10mm gap).",
         note="2026-12-19: 74715T207 sourced (1in, 1/8in SS backing, 7 ft) — was a 3/4in flanged brush est."),
    Part("panel-apron-brush-holder", "Bolt-on aluminum holder for 1/8 × 1/8in-backing tight-seal brush, Style C straight flange, 4 ft (McMaster 8813T54) — apron-base brush", "seals-gaskets",
         "panel", 1, "4 ft", 16.58, 16.58, "McMaster-Carr", part_no="8813T54", url="https://www.mcmaster.com/8813T54/",
         spec=f"Holds the apron-base brush (panel-apron-brush): one {APRON_BRUSH_YD[1] - APRON_BRUSH_YD[0]:,.0f}mm cut (hacksaw), its 5/8in mounting flange screwed flat to the INTERIOR face of the fixed apron base (Z{APRON_HOLDER_Z0:.0f}–{APRON_HOLDER_Z1:.0f}), the brush channel along the flange's top edge so the brush stands vertically (hingepanel Sheet 16 Detail G). Style C: 7/32in wide × 7/8in high, 1/32in thick, for 1/8 × 1/8in backing, one brush, 212°F; drilled Ø4.5 for the #6 screws. $16.58 / 4 ft (checked 2026-12-19, catalog table — Styles A/D/H rejected: A lays the brush flat, D's flange is shorter, H is push-on PVC).",
         note="2026-12-19: 8813T54 chosen (was SKU pending)"),
    Part("wood-glue", "Titebond II Premium wood glue, 16 oz", "adhesives-finishes",
         "panel", 1, "16 oz", 8.98, 8.98, "Home Depot", part_no="5004", url="https://www.homedepot.com/p/Titebond-II-16-oz-Premium-Wood-Glue-5004/100144210",
         spec="Water-resistant PVA (ANSI Type II) for the apron's B2 battens → strips (with the 90031A201 screws) and the pipe-clip blocks: layer to layer, and block to board. Home Depot store SKU 107209, $8.98 (checked 2026-12-18)."),
    Part("panel-apron-draw-latch", "Draw latch — apron pull-out strips (McMaster 1590A13, 10-pack — 8 used)", "fasteners-hardware",
         "panel", 1, "10-pack", 9.85, 9.85, "McMaster-Carr", part_no="1590A13", modeled_const="APRON_LATCH_W/APRON_LATCH_PRJ/APRON_LATCH_BODY_H", url="https://www.mcmaster.com/1590A13/",
         spec="FOUR per pull-out strip — TWO BOTTOM latches on the INTERIOR (darkroom) face (one at each strip END, strip↔base joint) + TWO EXTERIOR SPAN latches on the DOOR side (one at each strip END) — so near strip ×4 + far strip ×4 = 8 installed. McMaster 1590A13 surface-mounted toggle DRAW LATCH (58mm long, 1.063in=27mm latching distance, No.5/6 mounting screws), SOLD IN A 10-PACK for $9.85 — one pack covers the 8 (2 spare). The bottom pair clamps the strip DOWN onto its 45° chamfer seat (keeper on the fixed base). The span pair BRIDGES the leaf lip batten (B1) and a second coplanar batten (B2) added to the strip's exterior face — keeper on B1/leaf, body on B2/strip — and draws the strip UP against the leaf/lip; it mounts + operates on the DOOR side (cargo doors open in use) so NOTHING projects into the darkroom, clearing the film-plane beam that an interior top latch fouled. Released, NOTHING passes through the strip or lip, so the strip slips straight out of the chamfer (the chamfer allows removal — hingepanel Sheet 16 Detail F). Light-duty and cheap — suits a light-seal strip. $9.85/10-pack.",
         note="2026-11-06 — apron latch 1619A74 cam → 1590A13 draw latch; 2 bottom (interior, ends) + 2 exterior SPAN latches bridging batten B1↔B2 on the door side = 8 installed (1× 10-pack $9.85). Span pair replaces the interior top latch that fouled the left film beam. 2D Sheet 16 + 3D lighttrap reconciled.",
         datasheet="eng-specs/1590A13_Draw Latch.pdf"),
    Part("panel-apron-latch-screws", "#6 × 5/8in rounded-head screw for plywood, Phillips/square drive (McMaster 91070A252, 50-pack) — 1590A13 draw latches", "fasteners-hardware",
         "panel", 34, "ea", 2 * 6.88 / 83, 2 * 6.88 / 83, "McMaster-Carr", part_no="91070A252", modeled_const='FASTENERS["91070A252"]', url="https://www.mcmaster.com/91070A252/", datasheet="eng-specs/91070A252_Rounded Head Screws for Plywood and OSB.pdf",
         spec="Fix the 8 apron draw latches (panel-apron-draw-latch) and their keepers to the 18mm ply base, strips and battens B1/B2 (hingepanel Sheet 16), a 1/16in pilot hole for each: the 1590A13 takes No. 5 or No. 6 screws (datasheet; 0.130in + 0.144in holes) — 2 through each latch body + 1 through each keeper (confirmed 2026-12-20) = 24, + 8 through the apron-base brush holder's flange (panel-apron-brush-holder; drilled Ø4.5, @ 150mm into the 18mm ply base's interior face, one ~10mm in from each end — moved here from the #8 × 5/8 91555A118 100-pack 2026-12-20: the holder is light-duty and the #6 head Ø0.270in covers the Ø4.5 hole) + 2 through the pivot-corner backing into the leaf plate = 34 used here. #6 × 5/8in (16mm, inside the 18mm ply) rounded-head screws for plywood, Ø0.270in head, #2 Phillips / #1 square (datasheet); one 50-pack × 2, 73 used with the drain-pump-switch enclosure, E-stop plate, relay-tab, inverter, MPPT and 120V box screws (electrical 30) and the chem-shelf edge lips (shelf 9). Material per the catalog page (the drawing doesn't state it). $6.88/50 (checked 2026-12-19).",
         note="2026-12-19: SKU 91070A252 (was est. 18-8 SS pan-head $6–10/100)"),
    Part("panel-apron-strap", "Cam-buckle stow strap, 1in × 4ft, S-hook + loop (2-pack) — pull-out strips", "fasteners-hardware",
         "panel", 1, "2-pack", 19.99, 19.99, "Global Industrial", part_no="WBB3143311", url="https://www.globalindustrial.com/p/s-hook-loop-cam-tie-down-strap-1500-lb-capacity-1-x-4-pack-of-2?q=WBB3143311",
         spec="Snap-Loc SLTHS104CLR2 (Global Industrial WBB3143311): 1in × 4ft polyester cam-buckle strap, 2-pack — one per pull-out strip. Stows the two removed strips flat inside the darkroom for the transport swing, anchored to the interior wall or floor. Light duty. $19.99 / 2-pack (checked 2026-12-18).",
         note="NEW 2026-11-05 — pull-out apron stowage (replaces the fold-flat-in-place stow of the old apron)."),
    Part("panel-grab-handle", "12\" round pull handle — McMaster 1871A65 (same as the drum handle) + M6 screws into rivnuts, matte-black", "fasteners-hardware",
         "panel", 1, "ea", 6.43, 6.43, "McMaster-Carr", part_no="1871A65", modeled_const="HP_PULL_HANDLE_L/HP_PULL_HANDLE_BAR_D/HP_PULL_HANDLE_STANDOFF", url="https://www.mcmaster.com/1871A65/",
         spec="Interior panel-swing pull handle (§4.3) — the SAME off-the-shelf part as the interior drum handle (ll-grab-rail): a bent Ø0.5\" rod with a flat 0.27in end tab each end, 2.06in high. Screwed through its two tabs — 2× M6 × 20 hex screws per tab (bolt-m6x20) — into 4 M6 rivet nuts set in the near center-zone jamb's RHS wall before the 1/8in skin goes on (hingepanel Sheet 5); the swing load reacts into the STEEL frame, not the HDPE skin (rivnuts because the 3mm tube wall can't be tapped, and there is no back-access to a nut). Matte-black powder-coat (optically dead). $6.43 firm.", note="2026-08-28: swap the D-grab → the same 1871A65 pull handle as the drum handle; mount = rivnuts not through-bolt+backing plate",
         datasheet="eng-specs/1871A65_Unthreaded-Through-Hole-Mount Round Pull Handle.pdf"),
    Part("bolt-m6x20", "M6×1.0 × 20 hex bolt, 18-8 SS (A2-70, McMaster 91287A137) — pull handle", "fasteners-hardware",
         "panel", 4, "ea", 17.77 / 30, 17.77 / 30, "McMaster-Carr", part_no="91287A137", modeled_const='FASTENERS["91287A137"]', url="https://www.mcmaster.com/91287A137/", datasheet="eng-specs/91287A137_18-8 Stainless Steel Hex Head Screw.pdf",
         spec="4 used: the panel pull handle (1871A65) on the near center-zone jamb — 2 per end tab into the M6 rivet nuts (ll-rivnut-m6; ~9mm of thread: tab 6.86 + skin 3.2 + flange 0.8). Fully threaded, 10mm hex × 4mm head. From the spray/electrical 18-8 pack (38 used)."),

    # ═══ shelf (§7 chem-prep) — mirrors costing.SHELF → exact $203 ═══
    Part("shelf-phenolic-ply", "UV-coated white plywood (work surface)", "timber-ply",
         "shelf", 1, '4\'×8\' 18mm sheet', 73.28, 73.28, "Home Depot", part_no="BPI6WUV2I", url="https://www.homedepot.com/p/302874373",
         spec='Swaner 18mm × 4\'×8\' UV-coated white hardwood ply (1,220×2,440mm), cut to 600×225 (W×deployed depth). UV-coated face gives a sealed, wipeable work surface — substitute for the phenolic concrete-form sheet (same purpose, readily stocked). This ONE sheet ALSO yields the EP electrical backboard (ep-backing-panel, ~425×1,425mm) — the two nest on the single UV-white sheet (Plywood Cut Sheets, sheet D), so no separate backboard sheet is bought.'),
    # Steel perimeter frame, folding stays, M5 CSK + corner gussets REMOVED — ply-primary redesign
    # (2026-09-07, chem-shelf-blueprint-spec.md): the plywood is the structure; attachments land in
    # ply tee-nuts (M6 ply-mount standard); stays are SS chain. M5 family eliminated.
    Part("shelf-piano-hinge", "Extra-clearance continuous (piano) hinge, 600 mm, SS", "fasteners-hardware",
         "shelf", 1, "ea", 55.58, 55.58, "McMaster-Carr", part_no="14835A33", url="https://www.mcmaster.com/14835A33/", spec=f"304 SS extra-clearance continuous hinge, 3in open / 1½in leaf, 0.400in barrel, 0.075in thick (14835A33 datasheet), 3ft stock cut to 600, supplied BLANK (undrilled) — drill both leaves to the 150mm pitch (4 bolts), so the hinge, the ply tee-nuts and the cleat all align: the shelf leaf's row {SHELF_HINGE_GAUGE}mm off the pin line, the wall leaf's {SHELF_HINGE_GAUGE_WALL}mm, so that its screw heads clear the board. The 3in-open leaf lets the tee-nut row sit at a full 25mm ply edge distance (flange fully on-board). Both leaves take M6 × 16 hex screws (bolt-m6x16-ss): the shelf leaf's into the ply M6 tee-nut row, the wall leaf's into the ¼in cleat tapped M6. $55.58/3ft (14835A33) — upsized from the 1in-open 1582A457 so the plywood tee-nut gets real edge distance.",
         datasheet="eng-specs/14835A33_Extra-Clearance Piano Hinge.pdf"),
    Part("shelf-chain", "304 SS chain — 2 tension stays", "fasteners-hardware",
         "shelf", 1, "3ft", 23.79, 23.79, "McMaster-Carr", part_no="3392T51", url="https://www.mcmaster.com/3392T51-3392T512/", spec="304 SS 3/16in (5mm) trade-size chain (0.2in wire, ~13 links/ft), 1,200 lb WLL, 2 tension stays (front corner → wall anchor 280mm above the hinge), about 230mm of chain in each between its quick links, 0.5m of the 3ft; trimmed to set the deployed level. WLL >> the ~83N tension demand (chem_shelf_load.py). $23.79/3ft.",
         datasheet="eng-specs/3392T51_Medium Duty Chain.pdf"),
    Part("shelf-eye-bolt", "M8 galvanized steel eye bolt (McMaster 4843T13) — shelf front-corner chain anchor", "fasteners-hardware",
         "shelf", 2, "ea", 7.80, 7.80, "McMaster-Carr", part_no="4843T13", url="https://www.mcmaster.com/4843T13/", datasheet="eng-specs/4843T13_Galvanized Steel Eyebolt - for Lifting.pdf",
         spec=f"The same M8 eye bolt as the chain's wall anchor (shelf-wall-eye-bolt), threaded down into an M8 pronged tee-nut (shelf-tnut-m8) at each front corner; its 32mm thread is cut to {SHELF_EYE_CUT_BOARD}mm, flush with the ply underside, and the cut end touched up with zinc paint. Rated 900 lb vertical (McMaster product page), taken at 30% for the stay pull, 39° off its axis (chem_shelf_load.py). $7.80 ea (checked 2026-12-19).",
         note="2026-12-19: M8 4843T13 (was 1/4-20 3014T45; M6 shoulder eye bolt rejected)"),
    Part("shelf-tnut-m8", "M8 pronged tee-nut, zinc (shelf front-corner eye bolts)", "fasteners-hardware",
         "shelf", 1, "pack-10", 5.78, 5.78, "McMaster-Carr", part_no="98965A106", url="https://www.mcmaster.com/98965A106/", datasheet="eng-specs/98965A106_Zinc-Plated Steel Tee Nut Inserts for Wood.pdf",
         spec="2 used: the front-corner eye-bolt anchors, seated from the ply underside in a Ø9.5 hole (shelf Sheet 4). McMaster 98965A106 zinc-plated steel 4-prong M8×1.25, 17.3mm installed length (Ø9.4 × 15.9mm barrel, Ø22 × 1.4mm flange, 9.5mm drill) — the longest that stays inside the 18mm ply, so the eye bolt's thread, cut to 18mm, engages ~17mm. $5.78/10 (checked 2026-12-19).",
         note="2026-12-19: new — M8 front-corner eye bolts"),
    Part("shelf-wall-eye-bolt", "M8 galvanized steel eye bolt — chain wall anchor", "fasteners-hardware",
         "shelf", 2, "ea", 7.80, 7.80, "McMaster-Carr", part_no="4843T13", url="https://www.mcmaster.com/4843T13/", spec=f"Galvanized steel M8 eye bolt (4843T13 datasheet), its 32mm thread cut to {SHELF_EYE_CUT_WALL}mm so the tip stays inside the tapped M8 anchor bar 280mm above the hinge (reuses the M8 wall standard) — the chain's top anchor. $7.80 ea.",
         datasheet="eng-specs/4843T13_Galvanized Steel Eyebolt - for Lifting.pdf"),
    Part("shelf-quick-links", "304 SS quick-links", "fasteners-hardware",
         "shelf", 4, "ea", 2.90, 2.90, "McMaster-Carr", part_no="8947T25", url="https://www.mcmaster.com/8947T25/", spec="304 SS 3/16in quick-links (0.297in gate, takes the 0.2in chain wire) — chain ends + length adjustment (2 per stay). $2.90 ea.",
         datasheet="eng-specs/8947T25_Oval Quick Link.pdf"),
    Part("shelf-tnut", "M6 pronged tee-nut, zinc (chem-shelf ply attach)", "fasteners-hardware",
         "shelf", 4, "ea", 0, 0, "McMaster-Carr", part_no="98965A320", url="https://www.mcmaster.com/98965A320/", datasheet="eng-specs/98965A320_Zinc-Plated Steel Tee Nut Inserts for Wood.pdf",
         spec="M6 4-prong tee-nut (the ply-mount standard 98965A320, as tnut-m6) seated in the ply underside — the 4-screw hinge row; the front corners take M8 (shelf-tnut-m8). Drawn from the tnut-m6 50-pack (38 of 50 used), so $0 here.",
         note="2026-12-19: inch → metric (metric preference): was 1/4-20 825001"),
    Part("bolt-m6x16-ss", f"M6×1.0 × {SHELF_HINGE_SCREW_L} hex screw, 18-8 SS (A2-70) — shelf hinge, both leaves", "fasteners-hardware",
         "shelf", 1, "pack-50", 16.99, 16.99, "McMaster-Carr", part_no="91287A136", url="https://www.mcmaster.com/91287A136/",
         datasheet="eng-specs/91287A136_18-8 Stainless Steel Hex Head Screw.pdf", dims="M6×1.0 × 16, 10mm hex × 4",
         spec=f"8 used (hinge-leaf holes Ø6.6, shelf Sheet 5): 4 shelf leaf → the ply tee-nut row ({SHELF_HINGE_ENGAGE:g}mm into the tee-nut); 4 wall leaf → the ¼in cleat tapped M6 (full ¼in of thread), the tip ending {-SHELF_HINGE_TAIL:g}mm inside the Ø7 relief hole in the 5/16in backing plate — nothing behind the plate, which is welded to the wall crests. M6×1.0 × {SHELF_HINGE_SCREW_L}mm fully threaded hex, 18-8, 10mm hex. McMaster 91287A136, $16.99/50 (checked 2026-12-22; 8 of 50 used). Alt: 92314A665, the same 18-8 M6×1.0 × 16 hex, $18.88/100.",
         note="2026-12-22: firm, 91287A136 $16.99/50 (was est. $10–16). 2026-12-21: M6 × 20 → × 16 so no tail stands behind the backing plate (was 3.8mm; split off the shared 91287A137 pack)"),
    Part("shelf-wall-cleat", "Hinge wall cleat, ¼in steel flat bar", "steel-structural",
         "shelf", 1, "lot", 10, 10, "Local fab", spec="¼in (6.35mm) A36 steel flat-bar cleat, 600mm (the hinge length), behind the piano-hinge wall leaf (bolts to the backing plate via M8). The 2 chain wall anchors are M8 eye bolts into the anchor bar, not slotted stay anchors."),
    Part("shelf-wall-backing", "Shelf hinge-backing plate and chain-anchor bar, 5/16in steel (welded)", "steel-structural",
         "shelf", 2, "ea", 9, 15, "Local fab", spec=f"Two flat 5/16in (7.94mm) A36 pieces welded to the pinhole wall's inner flats: the 600 × 60mm plate behind the hinge cleat, and one {SHELF_ANCHOR_L} × {SHELF_ANCHOR_H}mm bar across both chain eye bolts, which stand over hollows. Both sit on the same two flats; 3mm fillets on the top and bottom edges only, 40mm on each flat (shelf Sheet 5). TAPPED M8 (the 5/16in plate gives ~1×D of thread — no weld-nut, no loose nut behind the wall-welded plate)."),
    Part("bolt-m8x16-zinc", f"M8×1.25 × {SHELF_CLEAT_BOLT_L} hex head, class 8.8 zinc — shelf hinge cleat", "fasteners-hardware",
         "shelf", 1, "pack-50", 17.39, 17.39, "McMaster-Carr", part_no="91280A526", url="https://www.mcmaster.com/91280A526/",
         datasheet="eng-specs/91280A526_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf", dims="M8×1.25 × 16, 13mm hex × 5.3",
         spec=f"$17.39/50 (checked 2026-12-21). Clamps the shelf hinge cleat (¼in) to its welded, TAPPED 5/16in backing plate — 1 per hinge bolt (4 at the 150mm hinge pitch), two zinc M8 washers stacked under each head (ll-mullion-washer-m8). The 5/16in plate taps M8 directly (no weld-nut, no loose nut — the plate is wall-welded, no access behind). Grip = ¼in cleat + two 1.6mm washers, so the M8 × {SHELF_CLEAT_BOLT_L} engages {SHELF_CLEAT_BOLT_ENGAGE:g}mm of the 7.94mm plate (0.8d) and its tip ends {-SHELF_CLEAT_BOLT_TAIL:g}mm inside the plate's wall face (nominal; {-SHELF_CLEAT_BOLT_TAIL_MAX:g}mm with the longest bolt, +0.35mm, and the thinnest washers, 1.4mm). Class 8.8 zinc hex, ISO 4017. McMaster 91280A family (the × 20 is 91280A083) — part number to confirm at order; est. $8–14 a pack.",
         note="2026-12-21: M8 × 20 → × 16 so no tail stands behind the backing plate (was 4.1mm; split off the shared 91280A083 pack); a second washer under each head puts the tip inside the plate at worst-case tolerance (was +0.11mm nominal)"),
    Part("ll-mullion-washer-m8", "M8 flat washer, zinc steel, 16mm OD × 8.4mm ID (McMaster 91166A270) — shelf hinge-cleat bolts", "fasteners-hardware",
         "shelf", 4 * SHELF_CLEAT_WASHER_N, "ea", 3.32 / 40, 3.32 / 40, "McMaster-Carr", part_no="91166A270", modeled_const='FASTENERS["91166A270"]', url="https://www.mcmaster.com/91166A270/", spec="Two stacked under each shelf hinge-cleat M8 bolt head (dry), so the M8 × 16 tip stays inside the tapped plate even with the longest bolt and the thinnest washers (2026-12-21). The one M8 flat washer SKU (2026-12-20): replaces the 18-8 98689A673 50-pack, whose shared film partner had been retired so only 4 of its 50 were ever billed. From the shared 91166A270 100-pack (40 used: lightlock 16 / door 10 / shelf 8 / panel 2 / ventilation 4).",
         datasheet="eng-specs/91166A270_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("shelf-transport-latch", "Transport latch — miniature L-handle cam latch (McMaster 4955N11)", "fasteners-hardware",
         "shelf", 1, "ea", 16.54, 16.54, "McMaster-Carr", part_no="4955N11", modeled_const="CAM_LATCH", url="https://www.mcmaster.com/4955N11/",
         datasheet="eng-specs/4955N11_Miniature L-Handle Cam Latch.pdf",
         spec="$16.54 ea (catalog page, 2026-12-28). Holds the folded chemistry shelf: on a steel angle under the chain-anchor bar (shelf-latch-angle), handle toward the room. Comes with three cams; fit the one with the 0.77in latching distance, pointing the same way as the handle. M16 × 1 body with flats, for panels 0.02 to 0.20in thick (shelf Sheet 3)."),
    Part("shelf-latch-angle", "Steel angle 2-1/2 × 2-1/2 × 3/16in, one piece 60mm long — shelf transport latch", "steel-structural",
         "shelf", 1, "ea", 2, 6, "Speedy Metals", url="https://www.speedymetals.com/p-3939-2-12-x-2-12-x-316-angle-a-36-1020-hot-rolled-steel.aspx",
         dims="ORDER: A36 angle 2-1/2 × 2-1/2 × 3/16in × 3in. CUT: 60mm, one leg trimmed to 59.4mm",
         spec="Sold by the inch from $0.50 (product page, 2026-12-28); the estimate allows for a longer smallest piece. Welded to the chain-anchor bar, 3mm fillet above and below its level leg (shelf Sheet 5)."),
    Part("panel-apron-latch-screws", "#6 × 5/8in rounded-head screw for plywood (McMaster 91070A252) — chem-shelf edge lips", "fasteners-hardware",
         "shelf", SHELF_EDGE_LIP_SCREW_N, "ea", 2 * 6.88 / 83, 2 * 6.88 / 83, "McMaster-Carr", part_no="91070A252", modeled_const='FASTENERS["91070A252"]', url="https://www.mcmaster.com/91070A252/", datasheet="eng-specs/91070A252_Rounded Head Screws for Plywood and OSB.pdf",
         spec=f"{SHELF_EDGE_LIP_SCREW_N} used: sideways through the 3/16in HDPE edge strips (front + both ends) into the 18mm ply edge, {SHELF_EDGE_LIP_BITE}mm of thread in the ply, at ≤{SHELF_LIP_SCREW_PITCH}mm; the first and last screw {SHELF_FRONT_LIP_SCREW_END}mm in from the ends of the front strip, {SHELF_LIP_SCREW_END}mm on the end strips (shelf Sheet 4). Drill the strip Ø4 clearance; pilot the ply edge. From the panel latch-screw 50-packs (2 packs, 83 used: panel 34 / electrical 40 / shelf 9)."),
    Part("wood-screw-8x1-25", "#8 × 1-1/4in Phillips flat-head wood screw (McMaster 90031A201) — chem-shelf back lip", "fasteners-hardware",
         "shelf", SHELF_BACK_LIP_SCREW_N, "ea", 8.51 / 97, 8.51 / 97, "McMaster-Carr", part_no="90031A201", modeled_const="WS8_D, WS8_L", url="https://www.mcmaster.com/90031A201/", datasheet="eng-specs/90031A201_Phillips Flat Head Screws for Wood.pdf",
         spec=f"{SHELF_BACK_LIP_SCREW_N} used: up through the 18mm board, countersunk in its underside, {SHELF_BACK_LIP_BITE}mm into the ½in HDPE back lip (15mm tall, so the tip stops below its top), at ≤{SHELF_LIP_SCREW_PITCH}mm (shelf Sheet 4). From one 90031A201 100-pack (99 used: water 61 / panel 19 / electrical 14 / shelf 5)."),
    Part("shelf-lip-sealant", "Sikaflex-1a bead under the chem-shelf back lip (from the door-frame cartridge surplus)", "adhesives-finishes",
         "shelf", 1, "lot", 0, 0, "McMaster-Carr", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="A ~5mm bead along the board top under the ½in HDPE back lip, about 10 mL of the ~50 mL left in the door-frame Sikaflex-1a cartridge (door-frame-sealant). The lip screws hold the lip; the bead compresses into a gasket and seals the joint (no adhesion to the HDPE needed). No shelf SKU of its own."),
    Part("panel-gflex", "West System G/flex 650-8 toughened epoxy — chem-shelf ply edge seal (from the panel kit)", "adhesives-finishes",
         "shelf", 1, "lot", 0, 0, "Aircraft Spruce", "Zoro", part_no="650-8", url="https://www.aircraftspruce.com/catalog/cspages/gflex3.php",
         spec="Seals the chem-shelf board's cut ply edges (chemical-resistant; epoxy resists the cyanotype splash better than a spar urethane), about 1 fl oz of the 8 fl oz kit the hinged panel already buys (panel-gflex; the panel uses a few oz). No shelf SKU of its own.",
         note="2026-12-21: replaces shelf-edge-sealer (Varathane spar urethane 250041H, budgeted $10 but listed $25.98–29.98)"),
    Part("walkway-grp-panel", "Molded GRP grating (American Grating, cut-to-size)", "plastics-sheet",
         "walkway", 1, "lot", 830, 1050, "American Grating", "McNichols",
         spec="1\" MS-S-100 vinyl-ester grit, ~48 ft² cut to the walkway sections. PRIMARY: American Grating public list ≈ $830 (2× 3'×10' @ $415); band to $1,050 covers freight + edge cut — firm cut quote + SoCal freight still to confirm. SECONDARY (firm, shipped): McNichols 2× 48\"×144\" @ $796.77 = $1,593.54 + freight → $2,049.98 shipped (firm 2026-07-24) — ~2× the American list; held as the firm fallback while the American quote is pending. NB McNichols' sheet is 4'×12' (bigger than the American 3'×10'), so switching to it would re-nest the cut plan. Cut plan: grp-grating-quote.md."),
    Part("walkway-grp-sealant", "GRP grating edge-seal kit", "adhesives-finishes",
         "walkway", 1, "kit", 40, 60, "Fibergrate", spec="Fibergrate Sealing & Bonding Kit — molded FRP cut edges are field-SEALED (epoxy), not snap-trimmed; ½-pint kit seals ~20–40 linear ft of cut edge."),
    Part("walkway-std-brackets", "Cantilever bracket — standard (near/far)", "steel-structural",
         "walkway", 11, "ea", 30, 50, "Local fab",
         spec="5/16in steel plate (200mm vert leg + 70mm gusset) + a 310mm-reach 2×1×0.120in steel tube arm (10mm wall stand-off + 300mm grate), welded — REDESIGNED to US IBC/OSHA (60 psf + 300 lbf concentrated, IBC Table 1607.1): a plate-only arm yields at ~25 lbf; the 2×1 tube arm carries the 300 lbf tip load at SF 2.03 (walkway_load.py). 3 near + 8 far, each on an inner flat of the wall at X774 · 1,052 · 1,608 · 2,164 · 2,720 · 3,276 · 3,832 · 4,110 (stations follow the measured container; the middle five near ones are widened brackets). Lower bolt pair ±22mm. ~0.31 m of 2×1 tube/bracket (same stock as the floor-leg + RWK arms)."),
    Part("walkway-wide-brackets", "Cantilever bracket — widened (near)", "steel-structural",
         "walkway", 5, "ea", 40, 70, "Local fab",
         spec="3/8in steel plate (200mm vert leg + 70mm gusset) + a 510mm-reach 3×1×0.120in steel tube arm, welded — US IBC/OSHA redesign: the 510mm cantilever is deflection-governed (SF 1.80 strength, tip L/107 under the 300 lbf point; arm depth is spray-bar-capped at 25.4mm so the widened bracket takes a WIDER 3×1 section, not deeper). EP/battery/slit zone, X1,052–3,276 = 5 brackets, the end two set down for the transition plate. Bolt pairs ±22mm. ~0.51 m of 3×1 tube/bracket."),
    Part("bolt-m12x70-flush", "M12×70 countersunk socket screw, class 10.9 alloy steel, zinc (McMaster 91263A945)", "fasteners-hardware",
         "walkway", 13, "ea", 5 * 10.60 / 25, 5 * 10.60 / 25, "McMaster-Carr", part_no="91263A945", modeled_const='FASTENERS["91263A945"]',
         url="https://www.mcmaster.com/91263A945/", datasheet="eng-specs/91263A945_Zinc-Plated Alloy Steel Hex Drive Flat Head Screw.pdf",
         spec="WF1/WF2 bolts of the brackets behind the folded cargo doors: near X774 (3) and X1052 (4), far X774 and X1052 (3 each). Grip 46–48mm. Head flush in a 90° countersink in the 5/16in or 8mm outside plate, so the cargo door folds right back; nut inside. Head Ø24 × 6.5mm, 8mm hex key; 90 N·m at the nut. Class 10.9 is from the McMaster product page (2026-12-25), not the drawing. $10.60/5 (checked 2026-12-25) → 5 packs for the 25 (door 4 / film 8 / walkway 13), no spares."),
    Part("bolt-m12x75", "M12×75 hex through-bolt, class 8.8 zinc, partial-thread (McMaster 91280A734)", "fasteners-hardware",
         "walkway", 40, "ea", 8 * 17.93 / 80, 8 * 17.93 / 80, "McMaster-Carr", part_no="91280A734", modeled_const='FASTENERS["91280A734"]',
         url="https://www.mcmaster.com/91280A734/",
         spec="Cantilever-bracket wall bolts WF1/WF2 of the brackets clear of the folded cargo doors (3 per std × 8 + 4 per widened × 4 = 40), ~48–50mm grip, head outside with 2 shims under it. M12×75 (McMaster 91280A734), the ONE wall-bolt length (2026-12-20 consolidation; the M12×70 91280A732 and the fully-threaded M12×75 91280A010 retired): every M12 wall through-bolt clear of the folded cargo doors is M12×1.75 × 75, class 8.8 zinc, ISO 4014 partial thread (30mm thread, so the thread starts 45mm under the head), 19mm hex × 7.5mm. The two shim washers budgeted per bolt sit UNDER THE HEAD (the exterior side, where the heads are) so the interior stick-out of nut + tail is exactly the M12×70's — nothing moves inside the container. $17.93/10 → 8 packs for the 80 (shared ibc-frame 16 / film 20 / walkway 52), 2 spare.",
         datasheet="eng-specs/91280A734_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("walkway-wall-sleeve", "Wall-bolt crush sleeve stock — 1in OD × 0.188in wall DOM steel tube", "fasteners-hardware",
         "walkway", 9, "ft", 103.50 / 8, 103.50 / 8, "McMaster-Carr", part_no="7767T236",
         url="https://www.mcmaster.com/7767T236/",
         spec="Low-carbon steel DOM mechanical tube, 1in OD × 0.188in wall (Ø15.9mm bore clears M12). Cut into 65 sleeves, one on every walkway (WF1–WF3: 53 + 12) wall through-bolt, each cut to the MEASURED corrugation hollow (~28.4mm = 30mm depth − 1.6mm sheet) so the 90 N·m preload clamps plate-sleeve-sheet instead of collapsing the corrugation. McMaster 7767T236, $103.50 per 8 ft (2026-11-22): 2 sticks (16 ft) cover all 121 sleeves (IBC 28, film 24, walkway 65, door-frame tabs 4; ~12.3 ft incl. kerf); 9 ft of that is allocated here (65 × ~30mm with kerf = 1.95 m, plus the 4 door-frame tab sleeves and the spare).",
         datasheet="eng-specs/7767T236_Low-Carbon Steel Round Tube.pdf"),
    Part("nut-m12-plain", "M12 hex nut, plain", "fasteners-hardware",
         "walkway", 53, "ea", 38.34 / 113, 38.34 / 113, "McMaster-Carr", part_no="90591A181", modeled_const='FASTENERS["90591A181"]', url="https://www.mcmaster.com/90591A181/", spec="Plain hex nut — M12×75 cantilever bolts (+ split lock washer), 1/bolt (3/std × 11 + 4/widened × 5 = 53). Shared 3× 50-pack ($12.78/50; 113 used: ibc-frame 28 / film 20 / walkway 65). Pitch M12×1.75 coarse — confirmed vs 90591A181 PDF 2026-07-29.",
         datasheet="eng-specs/90591A181_Zinc-Plated Steel Hex Nut.pdf"),
    Part("washer-m12-flat", "M12 flat washer, zinc", "fasteners-hardware",
         "walkway", 141, "ea", 38.84 / 373, 38.84 / 373, "McMaster-Carr", part_no="91166A290", modeled_const='FASTENERS["91166A290"]', url="https://www.mcmaster.com/91166a290/", spec="Flat washers, the 53 WF1/WF2 bolts — 1 under the nut of each of the 13 countersunk bolts behind the folded doors, 4/bolt on 24 of the other 40 (1 functional each end + two shims under the head (exterior); a third only if the measured corrugation is shallower), and 2/bolt on the 16 behind the 1/2in exterior plates, which need no shims. Shared 4× 100-pack ($9.71/100; 373 used: ibc-frame 104 / film 80 / walkway 189).",
         datasheet="eng-specs/91166A290_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("washer-m12-split", "M12 split lock washer, zinc", "fasteners-hardware",
         "walkway", 73, "ea", 23.94 / 156, 23.94 / 156, "McMaster-Carr", part_no="91202A246", modeled_const='FASTENERS["91202A246"]', url="https://www.mcmaster.com/91202A246/", spec="Split lock washer — under each nut of the 53 WF1/WF2 M12×75 bolts (plain nut + split = locked) + under each WF4b M12×30 leg-bolt head (20, with thread-locker into the sub-plate's tapped hole). Shared 2× 100-pack ($11.97/100; 156 used: ibc-frame 36 / film 28 / walkway 85 / swing 7).",
         datasheet="eng-specs/91202A246_Zinc-Plated Steel Split Lock Washer.PDF"),
    Part("walkway-reinf-plates", "Reinforcing plate (exterior)", "steel-structural",
         "walkway", 12, "ea", 33, 41, "Metal Supermarkets", "Online Metals",
         dims="ORDER: A36 hot-rolled flat bar: 3/8 × 8in, 12 ft (4 × 350mm + 3 × 628mm); 1/2 × 8in, 5 ft (4 × 350mm); 3/8 × 10in, 25in (1 × 628mm). CUT to length", spec="A36 flat bar cut to length, bottom edge 10mm above the floor line. 3/8 × 8in: 4 × 350mm behind the far wall's single brackets (5.3kg each) + 3 × 628mm (9.5kg) behind the right-hand end pairs and the far pair behind the cargo door. 1/2 × 8in: 4 × 350mm (7.1kg) behind the widened brackets at X1,608 to 3,276. 3/8 × 10in: 1 × 628mm (11.9kg) behind the near pair at the cargo door. The two behind the doors are countersunk outside for flush bolt heads. 90kg in all. Centered on the bracket's bolt valley each spans both neighboring outer crest flats (278mm pitch + 72mm crest); WW4 stitch-welded 2 × 50mm on each crest (top + bottom edge); 3 or 4 M12 holes on its CL per bracket type (walkway Sheet 10). Estimate at $2.00–2.50 a pound for the bar ([Online Metals 3/8 × 8in A36](https://www.onlinemetals.com/buy/hot-roll-steel/0-375-x-8-mild-steel-rectangle-bar-a36-hot-rolled/pid/10068), checked 2026-12-25), freight not included. Measure the wall's folds before cutting."),
    Part("walkway-end-seats", "Deck end seat (near + far deck ends)", "steel-structural",
         "walkway", 4, "ea", 6, 12, "Local fab",
         dims="ORDER: rect. tube 2 × 1 × 0.120in, from the bracket-arm sticks. CUT: 4 × 6-5/16in (160mm)", spec="2×1×0.120in steel tube, 160mm long in Yd, under each end of the near and far decks: the last wall bracket stands up to 219mm short of the deck end. Left pair welded (WW11, 5mm) to the end floor legs' arm tips, right pair to the side of the inner long beam. Each carries the two corner clips of its deck end (walkway Sheet 1)."),
    Part("walkway-transition-plates", "Transition bearing plate", "steel-structural",
         "walkway", 2, "ea", 2.5, 5, "Local fab", spec="3/16in steel plate, 54×500mm, welded to bracket arm top at width transitions"),
    Part("walkway-cantilever-frame", "Right walkway cantilever frame (long + end beams)", "steel-structural",
         "walkway", 1, "lot", 125, 153, "Metals Depot", "Metal Supermarkets",
         dims="ORDER: rect. tube 2 × 1 × 0.120in, ~16.5 ft. CUT: inner long beam ~95-5/8in (2429mm) developed + 2 × ~42-13/16in (1087mm) + 2 × 5-5/8in (143mm)", spec=f"2×1×0.120in steel tube — a continuous inner long beam (Yd 8 to 2,354, cranked 100mm round the muslin slot: ~2,429mm developed, mitred + welded at the 4 bends) + an outer long beam in 2 runs of ~1,087mm (an open corridor bay ~170mm between the cantilever arms, so the ribbon pipes cross clear of any beam) + 2 end beams (143mm between the long beams, across the 245mm right deck) that make the cantilever frame, + an 87mm deck seat welded to the near arm beside the pipe opening: ~5.1 m (16.8 ft) of tube. The 2 center cantilever ARMS are a SEPARATE part (walkway-cantilever-arms) — a SOLID 2×1 flat bar, because each arm is half-lapped over both long beams and a notched HOLLOW tube opens into a weak channel (a notched partial section must be solid). Firm: MetalsDepot 2×1×0.120 $76.20/12ft stick ($6.35/ft) — 2 sticks (24 ft) cover the beams with spare; retail cut-to-size runs ~3× ($16.72/ft, Metal Supermarkets) so bulk-stick it. 2026-08-07."),
    Part("walkway-cantilever-arms", "Right walkway center cantilever arms (solid bar)", "steel-structural",
         "ibc-frame", 2, "ea", 45.66, 45.66, "Metal Supermarkets",   # IBC-owned (off the IBC uprights) — reconciled from 'walkway' 2026-08-19
         dims="ORDER: A36 solid flat bar 2 × 1in × 36in. CUT: 2 × 13-1/4in (336mm)", spec="SOLID 2×1in (50.8×25.4mm) mild-steel flat bar, 336mm each — the 2 arms that pick the walkway rectangle up at mid-span off the IBC front uprights. Solid (not tube) so the half-lap notch keeps its strength: notch REBALANCED to the moment — deep arm notch at the tip (M≈31 Nm, arm keeps 6mm), shallow at the post end (M≈267 Nm, arm keeps 16.4mm, SF≈2.1 — the outer beam takes the deep notch as a bearing SEAT and spans simply-supported on its full section; ibc_frame_load.arm_notch_check + outer_beam_frame_check). FIRM: Metal Supermarkets 2×1 solid bar $91.32 / 36in cut (one stick covers both arms + spare), $45.66/arm — checked 2026-08-16. Retail cut-to-size; a steel-yard bulk stick would be cheaper but the min-cut is fine for 2 short pieces."),
    Part("walkway-right-cleats", "Wall cleat (left corners)", "steel-structural",
         "walkway", 2, "ea", 10, 17.5, "Local fab", spec="5/16in steel back-plate + 5/16in exterior plate + a 90 × 55mm × 3/8in shelf the long beam lands on, through-bolted to the wall (3D rwk wall cleat)"),
    Part("walkway-corner-plates", "Combined corner plate (right corners) — interior + exterior pair", "steel-structural",
         "walkway", 4, "ea", 25, 40, "Local fab",
         spec=f"3/8in steel plate, ~201 × 271mm (widened inboard by one bearer width to back the walkway right beam) — 2 per right corner: the interior plate carries the walkway right beam (1/2in seat + 5/16in upstand, 55mm deep) AND the bottom film rail (1/2in seat, {FP_BR_SEAT_W}mm wide), the exterior plate sandwiches the wall on the same 4 M12 through-bolts (3D fp_combined_corner_plate).",
         note="2026-12-19: 2 → 4 (the exterior plate of each pair was missing)"),
    Part("bolt-m12x75", "M12×75 hex through-bolt, class 8.8 zinc, partial-thread (McMaster 91280A734)", "fasteners-hardware",
         "walkway", WF3_WALL_BOLTS, "ea", 8 * 17.93 / 80, 8 * 17.93 / 80, "McMaster-Carr", part_no="91280A734", modeled_const='FASTENERS["91280A734"]',
         url="https://www.mcmaster.com/91280A734/",
         spec=f"WF3 — right-walkway wall cleats (left corners, {RWK_CLEAT_WALL_BOLTS} per cleat × 2, grip 8 + 30 + 8 = 46mm, 2 shims under the head) + the combined corner plates (right corners, {FP_BR_PLATE_WALL_BOLTS} per plate × 2, grip 10 + 30 + 10 = 50mm, no shims, ~6.7mm past the nut — walkway_load wall-bolt check) = {WF3_WALL_BOLTS}. (The 2 center arms bolt via the CJ end-plate, see bolt-m12x90.) " + "M12×75 (McMaster 91280A734), the ONE wall-bolt length (2026-12-20 consolidation; the M12×70 91280A732 and the fully-threaded M12×75 91280A010 retired): every M12 wall through-bolt clear of the folded cargo doors is M12×1.75 × 75, class 8.8 zinc, ISO 4014 partial thread (30mm thread, so the thread starts 45mm under the head), 19mm hex × 7.5mm. The two shim washers budgeted per bolt sit UNDER THE HEAD (the exterior side, where the heads are) so the interior stick-out of nut + tail is exactly the M12×70's — nothing moves inside the container. $17.93/10 → 8 packs for the 80 (shared ibc-frame 16 / film 20 / walkway 52), 2 spare.",
         datasheet="eng-specs/91280A734_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("bolt-m12x90", "M12×90 hex through-bolt, Grade 8.8 zinc, partially threaded (McMaster 91280A737, 10-pack)", "fasteners-hardware",
         "ibc-frame", 1, "pack-10", 20.86, 20.86, "McMaster-Carr", part_no="91280A737", modeled_const='FASTENERS["91280A737"]', url="https://www.mcmaster.com/91280A737/", datasheet="eng-specs/91280A737_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf",   # CJ through-bolt — IBC-owned, reconciled from 'walkway' 2026-08-19
         spec="CJ walkway-arm end-plate joint — 2 per arm × 2 arms, a CENTRAL vertical column (Yd centerline) through the front upright into the rear backing plate: BEARING-TYPE, both bolts ABOVE the arm (30mm apart) as a tension group with the plate bearing compression at its base — clears the welded arm + the corridor bottom rail; the central column keeps max edge distance on both the plate and the post. Runs with a flat washer each end (washer-m12-flat), a plain nut + split lock washer (nut-m12-plain + washer-m12-split, the house wall-bolt lock — the class-10 nyloc retired 2026-12-20) + an internal crush sleeve so torque can't dish the hollow upright. Stack: washer 2.5 + end plate 8 + 2in post 50.8 + backing plate 8 + washer 2.5 = 71.8mm, + split 2.5 + nut 10 = 84.3mm, so M12×90 leaves 5.7mm past the nut; the M12×80 (91280A735) is 7mm short and the M12×100 leaves ~16mm. CJ 4 → 1 pack (the 8 end-wall D-ring bolts are M12×100, bolt-m12x100, since 2026-12-22). 19mm hex × 7.5mm, 30mm minimum thread (datasheet). $20.86/10 (checked 2026-12-19).",
         note="2026-12-22: 2 → 1 pack — the end-wall D-ring bolts move to M12×100 with the 1in plate. 2026-12-19: SKU 91280A737; M12×100 → M12×90 (M12×80 91280A735 checked and rejected — too short)"),
    Part("bolt-m12x100", "M12×100 hex through-bolt, class 8.8 zinc, partially threaded (McMaster 91280A739, pack of 5) — end-wall D-ring plates", "fasteners-hardware",
         "ibc-frame", 2, "pack-5", 11.12, 11.12, "McMaster-Carr", part_no="91280A739", modeled_const='FASTENERS["91280A739"]', url="https://www.mcmaster.com/91280A739/",
         datasheet="eng-specs/91280A739_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf", dims="M12×1.75 × 100, 19mm hex × 7.5mm",
         spec="The 8 end-wall D-ring through-bolts (2 per plate × 4), head outside on 1 + 2 shim washers, nut + split + flat inside: grip 1in plate + ~36mm end-wall corrugation + 5/16in backing ≈ 69mm, + 2 flat washers + split + nut + 2 pitches = 91.1mm, so M12×100 leaves ~8.9mm past the nut (the M12×90 is 1.1mm short with the 1in plate). Partially threaded: the 70mm shank spans both shear planes (backing/wall and wall/plate) and ends ~7mm inside the 1in plate, so the nut runs on full thread with ~12mm of thread below it. 2 packs of 5 = 10 for 8 used, $11.12 / 5 (checked 2026-12-22).",
         note="2026-12-22: 91280A770 (fully threaded, pack of 5 — not 10, $18.64) → 91280A739 partially threaded $11.12/5 × 2. 2026-12-22: new — the 1 × 1-1/2in end-wall plate needs M12×100 (M12×90 short)"),
    Part("walkway-arm-endplates", "Walkway-arm end + backing plates (CJ)", "steel-structural",
         "ibc-frame", 4, "ea", 3, 6, "Local fab",   # CJ plates — IBC-owned, reconciled from 'walkway' 2026-08-19
         spec="5/16in mild-steel plate, 65×190mm (arm 50.8 wide + weld toe; 190 tall so the raised upper bolt keeps ≥1.5·D edge to the plate top), 2× Ø13.5 for M12 (M12_CLR_D) in a central column, both above the arm at 30mm pitch — 2 end-plates (welded to the arm ends, 5mm fillet all round) + 2 rear backing plates (plain, 2in wide × 155.6mm, flush with the post's sides so the totes slide past), one set per arm. Cut+drill from A36 flat plate."),
    Part("walkway-arm-sleeves", "Walkway-arm CJ crush sleeves", "steel-structural",
         "ibc-frame", 4, "ea", 0, 0, "Local fab",   # CJ sleeves — IBC-owned, reconciled from 'walkway' 2026-08-19
         spec=f"4 × {IBC_CJ_SLEEVE_L:g}mm cut from the ibc-wall-sleeve stock (1in OD × 0.188in wall DOM, McMaster 7767T236, Ø15.9 bore over the M12) — one per CJ through-bolt, inside the front upright, length = the upright's inside width (IBC_CJ_SLEEVE_L)."),
    Part("walkway-arm-holddown", "Half-lap hold-down screws (M5×25 flat-head, 18-8 SS, McMaster 92125A216, 50-pack)", "fasteners-hardware",
         "ibc-frame", 4, "ea", 12.71 / 4, 12.71 / 4, "McMaster-Carr", part_no="92125A216", url="https://www.mcmaster.com/92125A216/", datasheet="eng-specs/92125A216_18-8 Stainless Steel Hex-Drive Flat Head Screw.pdf",   # arm half-lap fixing — IBC-owned
         spec="4 used (1 per half-lap: 2 arms × 2 crossings): 18-8 stainless hex-drive flat-head screw, M5×0.8 × 25mm, ISO 10642 90° head Ø10 × 2.8mm, 3mm hex — driven DOWN from the top through a Ø5.5 hole + 90° countersink in the long beam's 0.120in top wall, drilled in place, into an M5 tap in the solid arm (shop); the head sits flush so the grating lies flat, and the tip stops 0.4mm above the arm's underside. 18-8 (not 316): the corridor deck sees no chloride. Ø10 × 2.8mm 90° head, 3mm hex (datasheet). One 50-pack, 4 used. $12.71/50 (checked 2026-12-19).",
         note="2026-12-19: SKU 92125A216 (was est. $6–10)", modeled_const='RWK_HL_SCREW_L FASTENERS["92125A216"]'),
    Part("nut-m12-plain", "M12 hex nut, plain", "fasteners-hardware",
         "walkway", WF3_WALL_BOLTS, "ea", 38.34 / 113, 38.34 / 113, "McMaster-Carr", part_no="90591A181", modeled_const='FASTENERS["90591A181"]', url="https://www.mcmaster.com/90591A181/", spec="Plain hex nut — the WF3 M12×75 bolts (+ split lock washer), 1/bolt. Shared 3× 50-pack ($12.78/50; 113 used: ibc-frame 28 / film 20 / walkway 65). Pitch M12×1.75 coarse — confirmed vs 90591A181 PDF 2026-07-29.",
         datasheet="eng-specs/90591A181_Zinc-Plated Steel Hex Nut.pdf"),
    Part("washer-m12-flat", "M12 flat washer, zinc", "fasteners-hardware",
         "walkway", 4 * WF3_WALL_BOLTS, "ea", 38.84 / 373, 38.84 / 373, "McMaster-Carr", part_no="91166A290", modeled_const='FASTENERS["91166A290"]', url="https://www.mcmaster.com/91166a290/", spec="Flat washers, the WF3 M12×75 bolts — 4/bolt (cleats: 1 functional each end + two shims under the head (exterior) on the M12×75 wall bolts, so the interior stick-out is the M12×70's; add a third only if the measured corrugation is shallower; corner plates: 2 functional + 2 spare). Shared 4× 100-pack ($9.71/100; 373 used: ibc-frame 104 / film 80 / walkway 189).",
         datasheet="eng-specs/91166A290_Zinc-Plated Steel General Purpose Washer.PDF"),
    Part("washer-m12-split", "M12 split lock washer, zinc", "fasteners-hardware",
         "walkway", WF3_WALL_BOLTS, "ea", 23.94 / 156, 23.94 / 156, "McMaster-Carr", part_no="91202A246", modeled_const='FASTENERS["91202A246"]', url="https://www.mcmaster.com/91202A246/", spec="Split lock washer under each nut — the WF3 M12×75 bolts (plain nut + split = locked). Shared 2× 100-pack ($11.97/100; 156 used: ibc-frame 36 / film 28 / walkway 85 / swing 7).",
         datasheet="eng-specs/91202A246_Zinc-Plated Steel Split Lock Washer.PDF"),
    Part("walkway-floor-legs", "Floor-leg cantilever bracket (left walkway, ×5)", "steel-structural",
         "walkway", 5, "ea", 24, 35, "Metals Depot", "Local fab",
         spec="Post, 99mm, on its 5/16in foot plate: 2×2×1/4in SHS for the 2 standard legs, 4×2×1/4in tube for the 3 punch-out legs (Speedy Metals, $37.17 for 12in, enough for the three: https://www.speedymetals.com/showproduct.aspx?productid=4714), a 1/4in plate let into each open top, 5mm bevel weld all round, ground flush (WW13; walkway report §9). Short posts + plates are an estimate, $10–$20 together. + arm: 2×1×0.120in for the 2 standard legs (reach X580, SF 2.06) / 4×1×0.120in for the 3 drum-exit punch-out legs (extended to X880 — REDESIGNED to US IBC/OSHA, the 2×1 was only SF 1.04, 4×1 → SF 1.99; walkway_load.py) + 165×80mm × 5/16in foot plate, 165×127mm under a punch-out leg, its 4 anchor holes clear of the post, 44mm apart + 110×80mm × 5/16in rib between foot and post (WW12), corner clipped 10mm. Foot + rib stock is an estimate (+$2 ea). #26: post 50→50.8 (2in). Material firm (MetalsDepot 2×1 $6.35/ft + 2×2 $22.99/ft ret); cut/weld fab deferred to a shop quote."),
    Part("walkway-floor-plate", "Floor-anchor sub-plate (strongback) — 5/16in A36 steel plate ~2,170×280mm", "steel-structural",
         "walkway", 1, "ea", 90, 180, "Metal Supermarkets",
         dims="ORDER: A36 HR plate 5/16in, cut to 85-7/16in × 11in (2,170 × 280mm)", spec="Drill a Ø14 × 15mm relief in the container floor ply under each tapped M12 hole before laying the plate (the M12×30 tip runs ~7mm past the plate — floor-anchor map). ONE continuous sub-plate (strongback) under the whole 5-leg line (WF4a/WF4b), run on to 5mm short of the far wall so the hinged-panel pivot post's 170×140mm × ¾in floor plate bolts to it too (4 Ø14 clearance holes, a DIN 929 M12 weld nut welded under each — sp-pivot-weld-nut — over a Ø24 × 18mm counterbore in the floor ply instead of the Ø14 relief). The 5 floor-legs sit near one cross-member station (all at ~one X, parallel to the members), so bolting them straight to the floor is a single coin-flip — if that X lands in a gap, ALL five miss. The plate lies flat on the floor spanning from the door-end sill / bottom-end-rail (guaranteed steel) across the first cross-members; it is screwed down through the ply into one cross-member under its door side, 20 × Ø7 in one row at X95 (WF4a — see walkway-floor-tek); that member's place is ASSUMED, so find the real one before drilling, and all 5 legs bolt UP into tapped holes on the plate (WF4b — see walkway-leg-bolt). Decouples the fixed leg positions from the UNKNOWN cross-member pitch (not standardized — ISO 1496-1 caps members ≤1,000mm; varies by maker). PLATE LENGTH/WIDTH + members spanned + TEK count are FINALIZED AGAINST THE ACTUAL ACQUIRED CONTAINER (~2,170×280×8 is representative — X0 to the tray edge (280) × Yd 190 to 2,357: ~1,860mm leg-line span × wide enough in X to reach the sill + first member). Raw plate MATERIAL only; cut + tapped holes + on-site TEK clearance holes = fab (deferred, material-now rule).",
         note="Final plate dimensions + tapped-boss positions + TEK count depend on the acquired container's cross-member stations + door-sill geometry (survey on receipt). Size/price are representative material estimates."),
    Part("walkway-floor-tek", "Self-drilling screw, #14×3½″ 410 SS (McMaster 90822A536) (sub-plate → sill/cross-members)", "fasteners-hardware",
         "walkway", 20, "ea", 4 * 12.97 / 32, 4 * 12.97 / 32, "McMaster-Carr", part_no="90822A536", modeled_const='FASTENERS["90822A536"]', url="https://www.mcmaster.com/90822A536/",
         datasheet="eng-specs/90822A536_410 Stainless Steel Flanged Hex Head Drilling Screw.pdf",
         spec="Fix the walkway floor sub-plate (walkway-floor-plate) DOWN into the floor cross-member under its door side (WF4a), driven from above. SAME #14×3½″ self-driller as the IBC sub-plate (ibcf-floor-tek): through the 8mm plate (Ø7) and the 28mm ply, it drills and threads the ~4mm member flange. 20: 4 to each punch-out leg, 2 to each end leg, 2 beside the pivot post, 2 between. 1.1 kN each against 6.5 kN pull-out, worked out for 4mm steel from ICC-ES ESR-1976 Table 2 (walkway report §5.2). McMaster 90822A536: 410 stainless #14 × 3-1/2in flanged hex head (3/8in hex), #3 drill point, drills up to 0.21in (5.3mm) of steel (datasheet). $12.97/10 × 4 packs, shared (32 used: ibc-frame 12 / walkway 20; checked 2026-12-21).",
         note="Count finalized on the acquired container. Shares the IBC floor-TEK SKU.",),
    Part("walkway-leg-bolt", "M12×30 hex bolt, Gr.8.8 zinc (leg foot → sub-plate tapped hole)", "fasteners-hardware",
         "walkway", 20, "ea", 42.24 / 28, 42.24 / 28, "McMaster-Carr", part_no="91280A716", modeled_const='FASTENERS["91280A716"]', url="https://www.mcmaster.com/91280A716/",
         spec="Bolt each floor-leg foot DOWN to the continuous sub-plate (WF4b) — 5 legs × 4 (the 165×80 foot's anchor pattern) = 20. Threads into a tapped hole on the plate (no underside nut — drive-from-above), blue thread-locker + split-lock under each head. Grip = 8mm foot plate + boss → M12×30. McMaster 91280A716 M12×1.75 × 30 hex cap, class 8.8 zinc, $21.12/pack of 25 firm (2026-11-07) — the SAME SKU as ibcf-foot-bolt (one bolt, 28 total across both lines, 2 packs). ~$0.85 ea.",
         note="firmed 2026-11-07 — McMaster 91280A716 (M12×30 class 8.8 zinc); thread-locker in lieu of a nut (tapped hole). Foot anchor holes open up #14→M12 clearance (foot plate re-drilled at fab).",
         datasheet="eng-specs/91280A716_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf"),
    Part("walkway-holddown-clips", "Grating clips", "fasteners-hardware",
         "walkway", -(-WALKWAY_GRATE_CLIP_N // 25), "25-pack", 162.99, 162.99, "Zoro", "US Plastic Corp", part_no="710200/25", url="https://www.zoro.com/search?q=Grate+clips",
         spec=f"Fibergrate 710200 Type M2 316 SS hold-down clip, 25-pack (Zoro G2771358, mfr # 710200/25, $162.99, checked 2026-12-22; US Plastic 49307 sells it singly at $11.27) — {WALKWAY_GRATE_CLIP_N} to clip the molded GRP grating to its bearers: one at each corner of every clipped grate piece (near 3 + far 2 + right 3 pieces × 4, less the 4 corners the pipe cover's screws hold), no intermediates, none shared across a joint (walkway Sheet 9, WF5). The supports are closed 2×1 tubes, so the clip's own flange hardware is not used: each clip's crown bears on two bars and one M6×40 class 8.8 zinc hex screw (walkway-clip-screw; zinc since 2026-12-20) drops between them into an M6 rivet nut in the tube's top wall (walkway-clip-rivnut; tapped M6 at the solid flat-bar arms and the Sheet 7 bearing plates). The Zoro listing (2026-12-22) gives 316 SS and a 1-1/2in bearing-bar spacing, matching the 1-1/2in square mesh; it states no dimensions or grating depth, and lists both 'Clip Only' and 'Includes M2 clip, nut and bolt' (immaterial, the clip's own hardware isn't used). Measure the crown thickness at receipt (WALKWAY_CLIP_CROWN_T, est. 3mm, sets the M6 × 40 reach).", datasheet="none published: Zoro G2771358 listing (316, 1-1/2in bearing-bar spacing)", note="2026-12-22: US Plastic 49307 36 × $11.27 → Zoro Fibergrate 710200/25, 2 × 25-pack $162.99 (22 spare) (−80). 2026-12-19: fixing → M6 screw into a rivet nut (closed-tube supports). 2026-12-18: 30 → 36, corners only (owner pick)"),
    Part("walkway-pipe-cover-plate", "Pipe cover, right walkway — 1/4 × 12 × 12in multipurpose 304 stainless plate", "stainless-sheet",
         "walkway", 1, "plate", 74.09, 74.09, "McMaster-Carr", part_no="8983K361", modeled_const="RWK_COVER_T", url="https://www.mcmaster.com/8983K361/",
         datasheet="eng-specs/8983K361_Multipurpose 304 Stainless Steel Sheet.pdf", dims="ORDER: 304 plate 1/4 × 12 × 12in. CUT: 1 × 229 × 212mm",
         spec=f"Covers the opening where the four pipes cross the near arm (walkway Sheet 9, Detail H): 4 countersunk Ø6.6 holes, edges beveled. Held by 4 × M6×45 flat heads (panel-bottom-apron-screws) into M6 rivet nuts (walkway-clip-rivnut). MEASURE ON ARRIVAL: the seller allows 6.1 to 8.5mm; return one over {RWK_COVER_T_MAX}mm, the film carriage passes over it. $74.09 (checked 2026-12-26)."),
    Part("walkway-pipe-cover-rubber", "Rubber sheet, 1/8 × 12 × 12in, 70A — strips under the pipe cover", "seals-gaskets",
         "walkway", 1, "sheet", 8, 15, modeled_const="RWK_COVER_RUBBER_T",
         spec="Strips on the grating round the opening, under the cover, and a pad on the deck seat under the two level pipes. SPEC: 1/8in (3.2mm) SBR or EPDM sheet, 70A, plain back, at least 9 × 9in. SKU TO VERIFY. Est. $8 to 15."),
    Part("walkway-pipe-cover-tape", "Anti-slip grit tape, about 1mm thick — top of the pipe cover", "adhesives-finishes",
         "walkway", 1, "roll", 8, 20, modeled_const="RWK_COVER_TAPE_T",
         spec="SPEC: outdoor mineral-grit tape, self-adhesive, black, at most 1mm thick (the film carriage passes 7.9mm over it), enough for 200 × 205mm: 2in × 5ft, or 4in × 2ft. SKU TO VERIFY. Est. $8 to 20."),
    Part("walkway-clip-screw", "M6 × 40 hex head screw, class 8.8 zinc (McMaster 91280A342, 50-pack) — grating clip fixings (WF5) + left beam locks (WF7)", "fasteners-hardware",
         "walkway", 1, "pack-50", 11.46, 11.46, "McMaster-Carr", part_no="91280A342", modeled_const='FASTENERS["91280A342"]', url="https://www.mcmaster.com/91280A342/",
         datasheet="eng-specs/91280A342_Medium-Strength Class 8.8 Steel Hex Head Screw.pdf",
         spec=f"One per grating clip ({WALKWAY_GRATE_CLIP_N}), through the clip crown between two grate bars into an M6 rivet nut (walkway-clip-rivnut) in the 2×1 tube top wall, or tapped M6 at solid bars / bearing plates (walkway Sheets 2/6/7, WALKWAY_CLIP_* checks: reaches through the rivet nut without bottoming in the tube). ISO 4017 10mm hex × 4mm head; removable for the lift-out band. Zinc per the material rule (a zinc screw in the zinc rivet nut is the better galvanic pair; the walkway's splash exposure accepted 2026-12-20). McMaster 91280A342, $11.46/50 (checked 2026-12-21). + 2 beam locks (WF7): down through the inner long beam into M6 taps in the left wall-cleat shelves (walkway Sheet 10). 30 of 50.",
         note="2026-12-20: 18-8 → zinc 8.8 (consolidation); 2026-12-21: 91280A342 firm"),
    Part("walkway-clip-rivnut", "M6 twist-resistant rivet nut, 0.7–4.2mm grip (McMaster 95105A183, 25-pack) — grating clip anchors + right beam locks", "fasteners-hardware",
         "walkway", 2, "pack-25", 9.79, 9.79, "McMaster-Carr", part_no="95105A183", url="https://www.mcmaster.com/95105A183/", datasheet="eng-specs/95105A183_Zinc Yellow-Chromate-Plated Steel Twist-Resistant Rivet Nut.pdf",
         spec=f"Up to {WALKWAY_GRATE_CLIP_N + RWK_COVER_SCREW_N} used: the grating-clip and pipe-cover anchors in the 2×1×0.120in tube top walls (Ø10 drill; 0.7–4.2mm grip covers the 3.05mm wall); fewer where a clip lands on a solid bar or bearing plate (tapped M6). + 2 in the outer long beam's side wall for the right beam locks (WF7, film-plane Sheet F11). 34 of 50. Same SKU as ll-rivnut-m6. $9.79/25 (checked 2026-12-19).",
         note="2026-12-19: new — grating clip anchors"),
    Part("walkway-rivnut-tool", "Wrench-drive rivet nut installation tool, M6×1.0 (McMaster 96349A764)", "tools-safety",
         "walkway", 1, "ea", 36.62, 36.62, "McMaster-Carr", part_no="96349A764", url="https://www.mcmaster.com/96349A764/",
         spec="Sets the ~51 M6 rivet nuts (32 grating-clip anchors + 2 beam locks + the 17 light-trap handle/apron rivnuts, ll-rivnut-m6) — the M10 tool (door-frame-rivnut-tool, 96349A866) doesn't take M6. Takes ribbed steel nuts; 7/8in wrench + 11/16in ratchet, the same pair as the M10 tool. $36.62 (checked 2026-12-21).",
         note="2026-12-19: new"),
    Part("bolt-m6x20", "M6×1.0 × 20 hex bolt, 18-8 SS (A2-70, McMaster 91287A137) — right beam locks (WF7)", "fasteners-hardware",
         "walkway", 2, "ea", 17.77 / 30, 17.77 / 30, "McMaster-Carr", part_no="91287A137", modeled_const='FASTENERS["91287A137"]', url="https://www.mcmaster.com/91287A137/", datasheet="eng-specs/91287A137_18-8 Stainless Steel Hex Head Screw.pdf",
         spec="2 used, one per combined corner plate: from the outboard side through the 8mm upstand (Ø6.6, spot-faced for the nut's flange) into an M6 rivet nut (walkway-clip-rivnut) in the outer long beam's side wall, so nothing has to cross the 2in beam (film-plane Sheet F11). From the spray/electrical 18-8 pack — one pack shared (30 used: spray 16 / electrical 4 / lightlock 4 / panel 4 / walkway 2)."),
    Part("powder-coat-batch", "Powder coat, flat black — one batch (lot charge) — walkway share", "adhesives-finishes",
         "walkway", 0.5, "lot", 100, 300, "Local powder coater",
         spec="ONE powder-coat batch, flat black (or texture black), for the dry mild steel that is shop-welded, drilled and then bolted in: the walkway (16 cantilever brackets, reinforcing/transition plates on the room side, the right cantilever frame + arms, wall cleats + combined corner plates, 5 floor-leg brackets), the film-plane wall-seat saddles + far-left flange brackets (A36), and the IBC frame (uprights, rings, front bars, cleats, hangers, feet) if it is shop-built as bolt-up subassemblies that fit the coater's oven (otherwise the IBC frame is primed + painted like the panel: panel-primer / panel-paint). Every hole drilled and every weld done BEFORE coating; mask the tapped threads, the M6 rivet-nut holes and the M12 bearing/faying faces. Touch up site-drilled holes, chips and the #12 self-driller heads with the 7776830 flat-black aerosol. Painted instead (Rust-Oleum Clean Metal Primer + 7776502 flat black): the hinged-panel leaf frame + drum cage (its W5 stitch gaps are Sikaflex-filled before priming, which a ~400°F cure would destroy), the door frame + boxes and the pivot (cut/match-drilled and fitted on site), the walkway's exterior reinforcing plates + floor sub-plates, the stay anchor plates, the light-trap rivet ring + mount plates, the shelf backing plates and the power-panel pan. Lot charge est. $100–300 (one batch, local powder coater; quote at fab). Shares: walkway 0.5, IBC frame 0.4, film saddles 0.1.",
         note="2026-12-21: new (owner pick, paint vs powder) — est., quote at fab"),
    Part("panel-paint", "Flat black enamel, 1 qt — Rust-Oleum Stops Rust Protective Enamel 7776502 (brush) — walkway exterior plates + sub-plate", "adhesives-finishes",
         "walkway", 1, "qt", 18.48, 18.48, "Home Depot", "Lowe's", part_no="7776502", url="https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-1-Qt-Protective-Enamel-Flat-Black-Interior-Exterior-Paint-7776502/100186061",
         spec="A third quart of the panel's flat black (panel-paint): topcoat for the walkway steel that is NOT powder-coated — the exterior reinforcing plates (stitch-welded on site, over the container's paint system) and the TEK-screwed floor sub-plates, ~1–1.5 m² — and the spare for touching up the panel. Primer from the panel's Clean Metal Primer quarts (panel-primer). $18.48 (checked 2026-12-18).",
         note="2026-12-21: replaces walkway-paint (7769830 rusty-metal primer + unnamed enamel, est. $30–50); the room-side walkway steel goes in the powder batch"),
    Part("ll-matte-finish", "Flat black aerosol, 12 oz — Rust-Oleum Stops Rust Protective Enamel 7776830 — powder-coat touch-up", "adhesives-finishes",
         "walkway", 1, "can", 6.98, 6.98, "Home Depot", "Lowe's", part_no="7776830", url="https://www.homedepot.com/p/Rust-Oleum-Stops-Rust-12-oz-Protective-Enamel-Flat-Black-Spray-Paint-7776830/100670370",
         spec="One more can of the light trap's flat-black touch-in aerosol (ll-matte-finish): touches up the powder-coated walkway, IBC-frame and film-saddle steel after site drilling, at the self-driller heads and at any chips. $6.98 (checked 2026-12-18).",
         note="2026-12-21: new — the powder batch's touch-up can"),
    Part("wall-bolt-sealant", "Exterior wall-bolt sealant — one-part polyurethane, 10.1 fl oz cartridge (2 cartridges, shared)", "adhesives-finishes",
         "walkway", 65, "bolt", 2 * 14.12 / 121, 2 * 14.12 / 121, "McMaster-Carr", "Home Depot", part_no="6937T93", url="https://www.mcmaster.com/6937T93/",
         spec="Walkway share (53 WF1/WF2 + 12 WF3 = 65 of the 113 exterior wall bolts) of the 2 sealant cartridges — see the ibc-frame wall-bolt-sealant line for the full spec. Sikaflex-1a 6937T93, $14.12/cartridge (checked 2026-12-21).",
         note="2026-12-21: Sikaflex-1a 6937T93 firm $14.12 × 2 (was est. $10–15)"),
    Part("sikaflex-primer", "Sikaflex primer, 3.4 fl oz bottle (1 bottle, shared)", "adhesives-finishes",
         "walkway", 65, "bolt", 52.53 / 121, 52.53 / 121, "McMaster-Carr", part_no="7442A31", url="https://www.mcmaster.com/7442A31/",
         spec="Walkway share (65 of the 121 exterior wall bolts) of the one primer bottle, wiped on the zinc bolt head + washer before the Sikaflex-1a bead — see the ibc-frame sikaflex-primer line. McMaster 7442A31, $52.53 (checked 2026-12-21).",
         note="2026-12-22: new — primer under the Sikaflex-1a beads on galvanized / zinc surfaces"),


    # ═══ front-board (pinhole-disc-holder-report.md) — the quick-change PINHOLE DISC HOLDER (Ø180 plate +
    # Standalone module (not one of the numbered SECTIONS); reconciles to EXPECTED['front-board']. Shop/
    # custom items carry "SKU pending — source" (raw material + fab/finishing services still to be quoted). ═══
    Part("pdh-plate-stock", "ICP-01B aperture plate stock — 6061-T6 plate 3/8 × 8 × 8in", "aluminum",
         "front-board", 1, "ea", 105.21, 105.21, "Metal Supermarkets", "McMaster-Carr", part_no="6061-plate-0.375x8x8", url="https://www.metalsupermarkets.com/",
         dims="ORDER: 6061-T6 Al plate 3/8 × 8 × 8in. CUT: Ø7in aperture plate, waterjet",
         spec=f"6061-T6 aluminum plate 3/8in × 8 × 8in, cut-to-size — waterjet to the Ø7in aperture plate (ICP-01B, pinhole disc holder Sheet 2 Panel B): straight Ø{PDH_APERTURE} light bore, 4× Ø{PDH_MOUNT_D} mount @ Ø{PDH_MOUNT_BC}, 4× Ø{PDH_RS_B_CLR} ring-screw clearance @ Ø{PDH_RS_PCD}. No lathe work. SKU pending — quote; est. $30–40.",
         note="2026-12-22: firm, Metal Supermarkets $105.21 (checked 2026-12-22; no spec sheet). 2026-12-22: Ø190 × 22 round bar (turned plate) → waterjet flat plates from inch stock"),
    Part("pdh-ring-stock", "ICP-01A seat plate + ICP-03 ring stock — 6061-T651 plate 1/4 × 12 × 12in", "aluminum",
         "front-board", 1, "ea", 73.46, 73.46, "Online Metals", "Metal Supermarkets", part_no="1248", url="https://www.onlinemetals.com/en/buy/aluminum/0-25-aluminum-plate-6061-t651/pid/1248",
         dims="ORDER: 6061-T651 Al plate 1/4 × 12 × 12in. CUT: Ø7in seat plate + Ø4-3/4in ring (Ø120mm), waterjet",
         spec=f"6061-T651 aluminum plate 1/4in × 12 × 12in — waterjet BOTH the Ø7in seat plate (ICP-01A, Sheet 2 Panel A: Ø{PDH_DISC_SEAT_D} through-hole = the carrier seat, 4× Ø{PDH_MOUNT_D} mount @ Ø{PDH_MOUNT_BC}, 4× M6 tap @ Ø{PDH_RS_PCD}) and the Ø{PDH_RING_OD} × Ø{PDH_RING_ID} retaining ring (ICP-03, Panel C, 4× Ø7 @ Ø{PDH_RS_PCD}) side by side. Online Metals #1248 $73.46 (checked 2026-12-22, LA will-call pickup; Metal Supermarkets 8 × 12in $100.31).",
         note="2026-12-22: Metal Supermarkets → Online Metals #1248 12 × 12in $73.46, LA pickup (−27). 2026-12-22: firm, Metal Supermarkets $100.31 (checked 2026-12-22; no spec sheet). 2026-12-22: turned ring stock → one 1/4in plate for the seat plate + ring (waterjet)"),
    Part("pdh-washer", "Neoprene light-seal washer (Ø82×Ø72×1/16in) — cut from sheet", "seals-gaskets",
         "front-board", 1, "6x6 sheet", 2.13, 2.13, "Grainger", part_no="398ZW9", url="https://www.grainger.com/product/Rubber-Strip-Neoprene-398ZW9", datasheet="no sheet published",
         spec="Neoprene washer Ø82 OD × Ø72 ID × 1/16in (1.59mm) — the carrier presses against it under the retaining ring, sealing the aperture. CUT from a Grainger 398ZW9 6in×6in neoprene sheet ($2.13, confirmed 2026-10-02) — one sheet yields the washer + spares. Thickness 1/16in (1.6mm) confirmed = PDH_WASHER_T. Catalog checked 2026-12-09: 1/16in neoprene, 70 Shore A, 6 × 6in, ADHESIVE-backed (−20 to 170 °F)."),
    Part("pdh-gasket", "Neoprene rubber sheet, 3/32 × 12 × 12in — full-face adapter gasket", "seals-gaskets",
         "front-board", 1, "ea", 9.23, 9.23, "McMaster-Carr", "Grainger", part_no="1370N342", url="https://www.mcmaster.com/1370N342/",
         datasheet="eng-specs/1370N342_Multipurpose Neoprene Rubber Sheet.pdf",
         dims="0.094in ±0.016 (3/32in, 2.38 ±0.4mm) × 12.000in (+0.500/−0.125) × 12.000in multipurpose neoprene, industrial grade, smooth, no adhesive back, black, -20 to 170°F, outdoor-rated, Durometer 50A",
         spec=f"Full-face gasket between the aperture plate and the wall-frame adapter (pinhole disc holder Sheet 5 Panel C): Ø7in OD × Ø{PDH_GASKET_ID} bore with 4× Ø{PDH_MOUNT_D} on Ø{PDH_MOUNT_BC}, knife/punch-cut from a printed template — the light + weather seal of the plate-to-adapter joint (replaces the O-ring and its machined groove). The 120 × 56mm gasket under the cooler outlet's strap (cooler-ac-outlet) is cut from the same sheet. 3/32in (not 1/16in) so it takes up the as-welded adapter face; with the 1/16in light-seal washer it holds the pinhole {PH_INBOARD}mm inboard. Solid (not foam) black neoprene, plain back. Part number to confirm at order; est. $12–20.",
         note="2026-12-22: firm, McMaster 1370N342 (the 50A variant, datasheet on file) $9.23 each (checked 2026-12-22). 2026-12-22: new — replaces pdh-oring (93125K132 170 × 2.5 NBR O-ring in a machined face groove)"),
    Part("pdh-pinhole-discs", f"Pinhole carrier set — Ø80×5 6061, drilled aluminum shim on each (Ø{PDH_PINHOLE_D} / Ø{PH_D_ALTS[0]} / Ø{PH_D_ALTS[1]})", "optics",
         "front-board", 3, "ea", 20, 40, "Lenox Laser", "Edmund Optics", url="https://lenoxlaser.com/",
         spec=f"Ø80 × 5mm 6061 carrier discs, each with a pinhole shim (`pdh-shim-stock`) bonded on the camera face over a {PDH_CARRIER_CSK}° countersunk bore (Ø3 → Ø{PDH_CARRIER_CSK_D}, §4 of the report gives what it lights) — Ø{PDH_PINHOLE_D} (within 2% of the Rayleigh optimum, Ø{PH_D_RAYLEIGH}), Ø{PH_D_ALTS[0]} (sharper), Ø{PH_D_ALTS[1]} (brighter). The 5mm carrier fills the seat (same envelope as the lens board) so the retaining ring clamps + seals it. 3 off (the interchangeable set). OPEN: who makes the holes in the shims, a laser shop drilling this stock or the owner. The price is an estimate for discs and drilled holes, to be quoted."),
    Part("pdh-shim-stock", "Aluminum shim stock 0.002in (0.05mm) × 6 × 50in roll, full hard — pinhole shims", "aluminum",
         "front-board", 1, "roll", 29.20, 29.20, "McMaster-Carr", part_no="9708K52", modeled_const="PDH_SHIM_T", url="https://www.mcmaster.com/9708K52/", datasheet="eng-specs/9708K52_Aluminum Shim Stock.pdf",
         dims="0.002in ±0.0001 (0.051 ±0.0025mm) × 6in ±0.005 × 50in ±0.0625, full hard, ASTM B209, with a paper material certificate",
         spec=f"CUT: 3 × Ø{PDH_SHIM_OD}mm, one for each pinhole carrier (pinhole disc holder Sheet 2 Panel D). A thin shim lights the edges of the picture best: {PDH_SHIM_T_MAX}mm is the most to accept (§4 of the report). Full hard stays flat where annealed foil creases. $29.20 a roll (McMaster catalog page, 2026-12-29).",
         note="2026-12-29: replaces the stainless (SS-302) shim"),
    Part("pdh-lens-board", "Ø80 lens board — Copal/Compur 0/1/3 (optional)", "optics",
         "front-board", 1, "ea", 10, 30, "SK Grimes", "Local fab",
         spec="Ø80 × 5mm 6061 lens board (fills the seat) drilled for a Copal/Compur 0 (34.6), 1 (41.6) or 3 (65.0) shutter — drops into the holder to run the camera as a lens optic. The large-format LENS itself is user-supplied (out of BOM). Optional. SKU pending — source."),
    Part("pdh-ring-screw", "Flanged socket head screw M6×1 × 16mm, black-oxide alloy steel class 12.9, head Ø10, flange Ø12.5, 6mm high, 10-pack — pinhole retaining ring", "fasteners-hardware",
         "front-board", 1, "10-pack", 5.45, 5.45, "McMaster-Carr", part_no="92235A238", modeled_const="PDH_RS_HEAD_D/PDH_RS_HEAD_H/PDH_RS_FLANGE_D/PDH_RS_L", url="https://www.mcmaster.com/92235A238/", datasheet="eng-specs/92235A238_Flanged Socket Head Screw.pdf",
         spec=f"4 used, 6 spare. They clamp the retaining ring over the carrier (pinhole disc holder Sheets 1/3): through the ring's Ø7 holes into the seat plate's M6 taps at Ø{PDH_RS_PCD}, tails {PDH_RS_STUD_IN_B}mm into the aperture plate's Ø{PDH_RS_B_CLR} clearance holes. {PDH_RS_KEY}mm hex key. At least 14.5mm of the 16mm is threaded; the plain part sits inside the ring. The Ø{PDH_RS_FLANGE_D} flange bears on the ring all round the hole, and the {PDH_RS_HEAD_H}mm high head shades none of the picture: its inner edge stands {PDH_RS_RAY_DEG:.0f}° off the axis. The flange has no thickness on the drawing: {PDH_RS_FLANGE_T}mm is scaled off it. Black oxide is for dry places, and rusts when wet: keep water and chemistry off the ring. $5.45 a pack of 10 (McMaster catalog page, 2026-12-29).",
         note="2026-12-29: replaces four star knobs (2907T56), which shaded the picture's diagonals. Option if the pinhole is changed often: thumb screw 96016A576 fits the same holes (disc holder report §2)"),
    Part("panel-machine-screws", f"M6 × {PDH_MOUNT_BOLT_L} pan-head machine screw (ISO 7045), zinc (McMaster 92005A430) — pinhole plate → adapter, 4×", "fasteners-hardware",
         "front-board", 4, "ea", 9.69 / 12, 9.69 / 12, "McMaster-Carr", part_no="92005A430", modeled_const='FASTENERS["92005A430"]', url="https://www.mcmaster.com/92005A430/", datasheet="eng-specs/92005A430_Steel Pan Head Phillips Screw.pdf",
         spec=f"4 off — mount the two-plate front plate (over its 3/32in neoprene gasket) to the wall-frame adapter at Ø150. M6×1.0 × {PDH_MOUNT_BOLT_L} Phillips pan head, zinc (Ø{PDH_MOUNT_HEAD_D} × {PDH_MOUNT_HEAD_H}mm head — datasheet), with one M6 flat washer under each head (pdh-mount-washers). Grip: {PDH_MOUNT_WASHER_T} washer + {PDH_PLATE_T:.2f} plates + {PDH_GASKET_T:.2f} gasket leaves {PDH_MOUNT_ENGAGE}–{PDH_MOUNT_ENGAGE_MAX}mm of thread (gasket free to clamped) in the {PDH_ADAPT_T}mm (1/4in) tapped steel adapter; the tip stops short of the wall, whose Ø150 cut edge lies on the bolt circle (length checked in tbs_constants). Exterior face — zinc per the material rule (2026-12-20; replaces the 18-8 SHCS 91292A138 50-pack, 4 used). From the ply-mount 50-pack (12 used: water 8 / front-board 4)."),
    Part("pdh-mount-washers", "M6 flat washer, 18-8 SS, 4× (under the mount-bolt heads)", "fasteners-hardware",
         "front-board", 4, "ea", 6.19 / 36, 6.19 / 36, "McMaster-Carr", part_no="93475A250", modeled_const='FASTENERS["93475A250"]', url="https://www.mcmaster.com/93475A250/",
         spec="One under each M6×25 pan-head mount screw (sets the thread engagement; see panel-machine-screws). 18-8 SS, Ø6.4 × Ø12 × 1.4–1.8mm. Shared 100-pack (36 used: electrical 8 / front-board 4 / tray 24). $6.19/pack of 100 (checked 2026-12-20).",
         datasheet="eng-specs/93475A250_18-8 Stainless Steel General Purpose Washer.pdf"),
    Part("pdh-waterjet", "Waterjet cutting — seat plate + aperture plate + retaining ring (service)", "fabrication-labor",
         "front-board", 1, "job", 60, 120, "Local waterjet shop", "SendCutSend",
         spec=f"Waterjet the three 6061-T6 flat parts from the two plates (pdh-plate-stock, pdh-ring-stock): Ø7in seat plate (Ø{PDH_DISC_SEAT_D} hole, 4× Ø5.0 tap drill + 4× Ø{PDH_MOUNT_D}), Ø7in aperture plate (Ø{PDH_APERTURE} bore, 4× Ø{PDH_RS_B_CLR} + 4× Ø{PDH_MOUNT_D}), Ø{PDH_RING_OD} ring (Ø{PDH_RING_ID} bore, 4× Ø7) — DXF from Sheet 2. Drill the Ø{PDH_MOUNT_BC} mount holes through A + B clamped as a pair. In-house after: tap 4× M6 in the seat plate, deburr. SKU pending — shop quote.",
         note="2026-12-22: replaces pdh-cnc (turned/milled plate + ring, $150–350)"),
    Part("pdh-anodise", "Anodize — seat plate + aperture plate + ring (service)", "adhesives-finishes",
         "front-board", 1, "job", 40, 80, "Pac-Nor Anodizing",
         spec="Black anodize the seat plate, aperture plate + retaining ring after deburr (matte, non-reflective at the aperture). SKU pending — shop quote."),]


# ── Chemistry (cyanotype, tier-tagged) — PRELIMINARY (subject to sensitizer-trials.md) ──
# Built from costing's tier model + price constants so they can never drift from the cost source.
# Only the cyanotype (chosen) process is in the registry; the alt-process comparison is the
# process-comparison.md Research doc. Each reagent is tagged by tier; only the DEFAULT tier (+ the
# tier-less muslin) enters the build views (master / grand) — the other tiers are alternatives.
def _chem_parts() -> list[Part]:
    out = []
    for t in costing.TIERS:
        out.append(Part(f"amfe-{t.key}", "Ferric ammonium oxalate", "chemistry-reagents",
                        "chemistry", t.amfe_kg, "kg", costing.PRICE_AMFE_PER_KG, costing.PRICE_AMFE_PER_KG,
                        "Artcraft Chemicals", "Photographers' Formulary",
                        url="https://artcraftchemicals.com/products/ferric-ammonium-oxalate-part-1684?variant=42896857825527",
                        spec="Part A (Ware New Cyanotype sensitizer); warm water to dissolve. $29.12/1 lb (Artcraft Chemicals, confirmed 2026-07-26) = $64.20/kg (Class 6.1, UPS Ground only; bulk quote likely lower than 1-lb packs).", tier=t.key))
        out.append(Part(f"ferri-{t.key}", "Potassium ferricyanide", "chemistry-reagents",
                        "chemistry", t.ferri_kg, "kg", costing.PRICE_FERRI_PER_KG, costing.PRICE_FERRI_PER_KG,
                        "Artcraft Chemicals", url="https://artcraftchemicals.com/products/potassium-ferricyanide-part-1275",
                        spec="Part B (Ware New Cyanotype). $104.12/4.5 lb (Artcraft Chemicals, firm 2026-07-26) = $51.01/kg.", tier=t.key))
    out.append(Part("muslin", f'Unbleached muslin, {costing.MUSLIN_ROLL_W_IN}" wide', "substrate-fabric",
                    "chemistry", costing.MUSLIN_ROLLS, "bolt", costing.MUSLIN_ROLL_PRICE, costing.MUSLIN_ROLL_PRICE,
                    "Marshall Dry Goods", url="https://marshalldrygoods.com/product/90-vintage-muslin-natural-1-bolt-15-yards-4-50-yd/",
                    spec=f"Natural 100% cotton, {costing.MUSLIN_ROLL_YD}-yd bolt; ~{costing.MUSLIN_YARDS} yd for {costing.PRINTS} prints (+15% waste), {costing.MUSLIN_CUTS_PER_ROLL} one-piece prints per bolt. Listing showed 5 bolts in stock (2026-12-28): order ahead. Wider alternative: Marshall 120in unbleached, by the yard at $7.99."))
    return out


PARTS.extend(_chem_parts())


# ── Roll-ups ─────────────────────────────────────────────────────────────────
def _in_build(p: Part) -> bool:
    """Tier-tagged alternatives (lean/rich) are NOT in the build — only the default tier + tier-less."""
    return (not p.tier) or p.tier == costing.DEFAULT_TIER


def systems() -> list[str]:
    return sorted({p.system for p in PARTS if _in_build(p)})


def by_system(sys: str) -> list[Part]:
    return [p for p in PARTS if p.system == sys and _in_build(p)]


def system_total(sys: str) -> tuple[int, int]:
    lo = sum(line(p)[0] for p in by_system(sys))
    hi = sum(line(p)[1] for p in by_system(sys))
    return (round(lo), round(hi))


def grand() -> tuple[int, int]:
    return (round(sum(line(p)[0] for p in PARTS if _in_build(p))),
            round(sum(line(p)[1] for p in PARTS if _in_build(p))))


# ── Zones — WHERE in the container each part lives, so the BOM can be pulled per work area ──────────
# The container splits at its walkways: the pinhole wall (between the left + right walkways, along Yd0), the left
# (door) end up to the left walkway, the right (IBC) end up to the right walkway, the far (film-plane) wall up to
# the far walkway, and the center (the processing tray + spray bar). "whole-container" is for what belongs to no
# single area (the box itself, interior finishes, ceiling lighting + trunking, safety kit, generic walkway parts).
ZONES = ("pinhole-wall", "left", "right", "far-walkway", "center", "whole-container")
_ZONE_BY_SYSTEM = {
    "electrical": "pinhole-wall", "shelf": "pinhole-wall", "optics": "pinhole-wall", "front-board": "pinhole-wall",
    "chemistry": "pinhole-wall", "lightlock": "left", "panel": "left", "swing": "left", "door": "left",
    "ibc-frame": "right", "water": "right", "film": "far-walkway", "clamp": "far-walkway", "tray": "center",
    "spray": "center", "print-tools": "center", "ventilation": "whole-container", "walkway": "whole-container",
    "container": "whole-container", "interior": "whole-container", "safety": "whole-container",
}
_ZONE_BY_KEY = {
    # electrical parts that are not on the EP / pinhole wall
    **{k: "whole-container" for k in ("led-strip", "led-channel", "led-connectors", "safelight-strip", "pullcord-switch",
                                       "pullswitch-box", "pullswitch-glands", "switch-loop-cable", "wire-label-kit",
                                       "pvc-trunking", "corrugated-conduit", "conduit-support-clips")},
    **{k: "right" for k in ("drain-pump-switches", "pump-switch-enclosure", "pump-switch-gland", "pump-dist-block")},
    # ventilation: Fan A at the sealed (right) end, Fan B on the hinged panel (left), the cooler at the pinhole wall
    **{k: "right" for k in ("fan-grille-al-plate",)},
    **{k: "left" for k in ("fan-b-louver-adapter", "coiled-cable-16awg")},
    **{k: "pinhole-wall" for k in ("evap-cooler-mc18m", "cooler-inverter", "baffle-metal-cooler", "flex-duct-200",
                                    "duct-elbow-200", "duct-collar-clamp", "duct-cap-200", "duct-coupling-gasket-200",
                                    "cooler-power-cable", "ratchet-strap-25", "shade-cloth-80", "canopy-emt-conduit",
                                    "canopy-emt-fittings", "canopy-emt-base", "canopy-emt-elbows")},
    # walkway sections that sit in one zone
    **{k: "left" for k in ("walkway-floor-legs", "walkway-floor-plate", "walkway-floor-tek", "walkway-leg-bolt")},
    **{k: "right" for k in ("walkway-cantilever-frame", "walkway-right-cleats", "walkway-corner-plates")},
    # the muslin goes on the film plane; the under-walkway ribbon + process consumables are not at the corridor
    "muslin": "far-walkway",
    "ribbon-support-beam": "pinhole-wall",
    **{k: "center" for k in ("ldpe-sheeting", "ph-meter", "ph-calibration", "citric-acid", "ghs-labels", "nitrile-gloves",
                              "trial-step-tablet", "trial-gray-scale")},
}


def zone(p: Part) -> str:
    if p.key in _ZONE_BY_KEY:
        return _ZONE_BY_KEY[p.key]
    if p.system == "water" and p.panel == "Pinhole Wall":
        return "pinhole-wall"
    return _ZONE_BY_SYSTEM.get(p.system, "whole-container")


def by_zone(z: str) -> list[Part]:
    return [p for p in PARTS if _in_build(p) and zone(p) == z]


def emit_zone(z: str) -> str:
    """One zone's buy list (the BOM filtered to a work area): item, qty, supplier, system, cost + a zone total."""
    rows = [f"### {z}\n", "| Item | Qty | Supplier | System | Est. cost |", "|------|-----|----------|--------|-----------|"]
    lo_t = hi_t = 0.0
    for p in sorted(by_zone(z), key=lambda q: (q.type, q.desc.lower())):
        lo, hi = line(p); lo_t += lo; hi_t += hi
        cost = _money(lo) if round(lo) == round(hi) else f"{_money(lo)}–{_money(hi)}"
        rows.append(f"| {_item_cell(p)} | {p.qty:g} {p.unit} | {canon_supplier(p.supplier)} | {p.system} | {cost} |")
    tot = _money(lo_t) if round(lo_t) == round(hi_t) else f"{_money(lo_t)}–{_money(hi_t)}"
    rows.append(f"| **{z} total** | | | | **{tot}** |")
    return "\n".join(rows)


def emit_zone_summary() -> str:
    """Cost by zone — where the money goes, area by area (sums to the registry grand total)."""
    rows = ["| Zone | Where | Line items | Est. cost |", "|------|-------|-----------|-----------|"]
    where = {"pinhole-wall": "along the pinhole wall, between the left + right walkways (EP, chem shelf, filter skid, optics)",
             "left": "the door end, up to the left walkway (light trap, hinged panel, swing pivot)",
             "right": "the IBC end, up to the right walkway (totes, frame, corridor plumbing)",
             "far-walkway": "the film-plane wall, up to the far walkway",
             "center": "the processing tray + spray bar, print tools + process consumables",
             "whole-container": "the box itself, interior finishes, lighting, safety kit, common walkway parts"}
    for z in ZONES:
        items = by_zone(z)
        lo = sum(line(p)[0] for p in items); hi = sum(line(p)[1] for p in items)
        cost = _money(lo) if round(lo) == round(hi) else f"{_money(lo)}–{_money(hi)}"
        rows.append(f"| {z} | {where[z]} | {len(items)} | {cost} |")
    lo, hi = grand()
    rows.append(f"| **Total** | | **{sum(len(by_zone(z)) for z in ZONES)}** | **{_money(lo)}–{_money(hi)}** |")
    return "\n".join(rows)


def by_type() -> dict[str, list[Part]]:
    out: dict[str, list[Part]] = {}
    for p in PARTS:
        if _in_build(p):
            out.setdefault(p.type, []).append(p)
    return out


# Canonical supplier names — fold case/spelling variants so the by-supplier consolidation aggregates
# correctly. The distinct local shops (structural fab / sheet-metal / plastic fab) stay separate —
# they're different vendors a buyer quotes independently.
_SUPPLIER_CANON = {
    "Local fab": "Local fab", "Home Depot": "Local fab",
    "Local fab": "Local fab", "lumber yard": "Lumber yard",
    "Metal Supermarkets": "Steel service center", "local depot": "Local depot",
}


def canon_supplier(s: str) -> str:
    return _SUPPLIER_CANON.get(s, s)


def by_supplier() -> dict[str, list[Part]]:
    out: dict[str, list[Part]] = {}
    for p in PARTS:
        if _in_build(p):
            out.setdefault(canon_supplier(p.supplier) or "—", []).append(p)
    return out


def chemistry_parts() -> list[Part]:
    return [p for p in PARTS if p.system == "chemistry"]


def emit_chemistry() -> str:
    """The cyanotype shopping table — per-tier reagents + substrate, computed from costing's tiers."""
    by = {(p.tier, p.desc): p for p in chemistry_parts()}
    muslin = next(p for p in chemistry_parts() if p.key == "muslin")
    tiers = costing.TIERS
    hdr = "| Reagent | Supplier | " + " | ".join(
        f"{t.label}{' (default)' if t.key == costing.DEFAULT_TIER else ''}" for t in tiers) + " |"
    rows = [hdr, "|" + "---|" * (len(tiers) + 2)]
    for desc, sup in (("Ferric ammonium oxalate", "Artcraft Chemicals"),
                      ("Potassium ferricyanide", "Artcraft Chemicals")):
        cells = []
        for t in tiers:
            p = by[(t.key, desc)]
            lo = line(p)[0]
            cells.append(f"{p.qty:g} {p.unit} / {_money(lo)}" if p.unit == "kg" else _money(lo))
        rows.append(f"| {desc} | {sup} | " + " | ".join(cells) + " |")
    chem = [f"**{_money(costing.tier_costs(t)['chem_subtotal'])}**" for t in tiers]
    rows.append("| **Chemistry subtotal** | | " + " | ".join(chem) + " |")
    rows.append(f"| Unbleached muslin (substrate) | {muslin.supplier} | "
                + " | ".join(_money(line(muslin)[0]) for _ in tiers) + " |")
    tot = [f"**{_money(costing.tier_costs(t)['section_total'])}**" for t in tiers]
    rows.append("| **Total (50 prints)** | | " + " | ".join(tot) + " |")
    pp = [f"**{_money(costing.tier_costs(t)['per_print'])}**" for t in tiers]
    rows.append("| **Per print** | | " + " | ".join(pp) + " |")
    return "\n".join(rows)


# ── Emitters (markdown) ──────────────────────────────────────────────────────
def _money(v: float) -> str:
    return f"${round(v):,}"


import facts as _facts # live fact-marker expansion inside generated spec cells

_FACT_TOKEN = re.compile(r"\{\{fact:([a-z0-9_]+)\}\}")


def _expand(text: str) -> str:
    """Expand {{fact:KEY}} tokens to a live fact marker carrying the CURRENT value, so a generated
    parts block can restate a single-sourced fact without freezing it: parts.py --inject and
    facts.py --inject then write the identical string, and both lint gates stay consistent."""
    return _FACT_TOKEN.sub(
        lambda m: f"<!-- BEGIN fact:{m.group(1)} -->{_facts._fmt(_facts.FACTS[m.group(1)])}"
                  f"<!-- END fact:{m.group(1)} -->", text)


def _item_cell(p: Part) -> str:
    """Item name, hyperlinked to the part URL when the registry carries one; part_no appended."""
    name = f"[{p.desc}]({p.url})" if p.url else p.desc
    return f"{name} ({p.part_no})" if p.part_no else name


def emit_system(sys: str) -> str:
    """A report's §Parts-List (by-system view). Registry insertion order (faithful to the report);
    renders spec + URL-linked item + qty + supplier(+alt) + cost band + a system-total row."""
    rows = ["| Item | Spec | Qty | Supplier | Est. cost |", "|------|------|-----|----------|-----------|"]
    for p in by_system(sys): # insertion order, not type-sorted
        lo, hi = line(p)
        cost = _money(lo) if round(lo) == round(hi) else f"{_money(lo)}–{_money(hi)}"
        sup = canon_supplier(p.supplier) + (f" / {canon_supplier(p.supplier_alt)}" if p.supplier_alt else "")
        rows.append(f"| {_item_cell(p)} | {_expand(p.spec) or '—'} | {p.qty:g} {p.unit} | {sup} | {cost} |")
    lo, hi = system_total(sys)
    tot = _money(lo) if lo == hi else f"{_money(lo)}–{_money(hi)}"
    rows.append(f"| **{sys.title()} total** | | | | **{tot}** |")
    return "\n".join(rows)


def emit_panel(panel: str) -> str:
    """plumbing-report.md per-panel §Parts-List — the water-system equipment tagged to this plumbing
    panel (Corridor / Pinhole Wall). Panel-mounted equipment only; the full water BOM (pipe, totes,
    external ports, consumables) lives in water-system-report.md's §Parts-List."""
    items = [p for p in by_system("water") if p.panel == panel]
    rows = ["| Item | Spec | Qty | Supplier | Est. cost |", "|------|------|-----|----------|-----------|"]
    lo_t = hi_t = 0.0
    for p in items:
        lo, hi = line(p); lo_t += lo; hi_t += hi
        cost = _money(lo) if round(lo) == round(hi) else f"{_money(lo)}–{_money(hi)}"
        sup = canon_supplier(p.supplier) + (f" / {canon_supplier(p.supplier_alt)}" if p.supplier_alt else "")
        rows.append(f"| {_item_cell(p)} | {_expand(p.spec) or '—'} | {p.qty:g} {p.unit} | {sup} | {cost} |")
    tot = _money(lo_t) if round(lo_t) == round(hi_t) else f"{_money(lo_t)}–{_money(hi_t)}"
    rows.append(f"| **{panel} Plumbing Panel total** | | | | **{tot}** |")
    return "\n".join(rows)


def emit_master() -> str:
    """The by-TYPE procurement BOM + the supplier-consolidation headline. Type sections and the rows
    within each are ordered ALPHABETICALLY (the table cuts across systems, so name is easiest to scan;
    the published tables are also click-sortable by any column)."""
    bt = by_type()
    out = []
    for t in sorted(bt): # type sections A–Z
        items = bt[t]
        out.append(f"### {t}\n")
        out.append("| Item | Qty | Supplier | Systems | Zones | Est. cost |")
        out.append("|------|-----|----------|---------|-------|-----------|")
        # aggregate the same key across systems (identity fields — desc/url/part_no/supplier — are
        # shared by every row of a key, so keep a representative Part `p` to render the item cell)
        agg: dict[str, dict] = {}
        for p in items:
            a = agg.setdefault(p.key, {"p": p, "qty": 0.0, "unit": p.unit,
                                       "sup": canon_supplier(p.supplier), "sys": set(), "zones": set(), "lo": 0.0, "hi": 0.0})
            a["qty"] += p.qty
            a["sys"].add(p.system)
            a["zones"].add(zone(p))
            lo, hi = line(p); a["lo"] += lo; a["hi"] += hi
        sub_lo = sub_hi = 0.0
        # Fasteners read as a purchasing block: bolts (by size×length) → washers → nuts → other
        # hardware, each by thread size (M5<M6<…). Other type sections stay A–Z by item name.
        def _fsort(x):
            k = x["p"].key
            cls = 0 if k.startswith("bolt-") else 1 if k.startswith("washer-") else 2 if k.startswith("nut-") else 3
            mm = re.search(r"m(\d+)", k)
            return (cls, int(mm.group(1)) if mm else 999, k)
        order = (sorted(agg.values(), key=_fsort) if t == "fasteners-hardware"
                 else sorted(agg.values(), key=lambda x: x["p"].desc.lower()))
        for a in order: # rows A–Z by item name (fasteners: by class/size)
            cost = _money(a["lo"]) if round(a["lo"]) == round(a["hi"]) else f"{_money(a['lo'])}–{_money(a['hi'])}"
            out.append(f"| {_item_cell(a['p'])} | {a['qty']:g} {a['unit']} | {a['sup']} | "
                       f"{', '.join(sorted(a['sys']))} | {', '.join(z for z in ZONES if z in a['zones'])} | {cost} |")
            sub_lo += a["lo"]; sub_hi += a["hi"]
        st = _money(sub_lo) if round(sub_lo) == round(sub_hi) else f"{_money(sub_lo)}–{_money(sub_hi)}"
        out.append(f"| **{t} subtotal** | | | | | **{st}** |\n")
    # supplier consolidation
    out.append("### Supplier consolidation (largest orders first)\n")
    out.append("| Supplier | Line items | Types | Est. cost |")
    out.append("|----------|-----------|-------|-----------|")
    sup_rows = []
    for sup, items in by_supplier().items():
        lo = sum(line(p)[0] for p in items); hi = sum(line(p)[1] for p in items)
        types = sorted({p.type for p in items})
        sup_rows.append((sup, len(items), types, lo, hi))
    for sup, n, types, lo, hi in sorted(sup_rows, key=lambda r: -r[4]):
        cost = _money(lo) if round(lo) == round(hi) else f"{_money(lo)}–{_money(hi)}"
        out.append(f"| {sup} | {n} | {', '.join(types)} | {cost} |")
    return "\n".join(out)


# ── Block injection (docs ← registry) ────────────────────────────────────────
# Each generated view lives in a doc wrapped in `<!-- BEGIN parts:KEY -->` / `<!-- END parts:KEY -->`.
# Whole-block style: the table is regenerated entirely from the emitter. inject() rewrites it;
# the lint gate (check_blocks) blocks a commit if any block ever diverges from the registry.
_DOC_MASTER = "master-shopping-list.md"

# system → the report doc that carries its §Parts-List `parts:<system>` block.
# EMPTY (2026-11-18): every engineering report's §Parts-List was consolidated to a reference into the
# filtered Master Shopping List (`master-shopping-list.md?system=<sys>`) — the electrical-§8 pattern,
# swept across all reports — so no report embeds a per-system parts table any more. The registry still
# OWNS every part's cost (reconciled via self_check / check_registry); the per-report BOM view is just
# the master BOM, filtered. Repopulate this map only to re-embed a per-report `parts:<system>` block.
SYSTEM_DOC: dict[str, str] = {}
# Deliberately NOT block-generated (every system lives in the master BOM only, reached per report via
# the filtered `master-shopping-list.md?system=<sys>` link — no per-report §Parts table). Formerly
# noted here: container + interior (project-level rollups), optics (pinhole §9 is an optical-ASSEMBLY
# spec — H7 bores / g6 fits / weld notes + an optional lens add-on, not a procurement table),
# electrical (§8 is a curated cross-system electrical+cooling summary, not a pure parts list), and
# ventilation (§9 refers out to the filtered master BOM; the authoritative cost band is costing §5b).


# component-dimension-audit.md §1 findings — generated from the parts carrying size data, in this
# order. The registry IS the single source of the verified real-vs-modeled sizes; the doc's §2 detail
# (sources, reasoning) + §3 catalog checklist + §4 decision log stay hand-maintained narrative.
_AUDIT_ORDER = ["ibc-tote-1000l", "lifepo4-100ah", "shurflo-2088", "bigblue-housing",
                "axial-fan-150", "evap-cooler-mc18m", "seaflo-accumulator", "spray-al-shs"]


def emit_dimension_audit() -> str:
    by_key = {p.key: p for p in PARTS}
    rows = ["| # | Component | Real product (datasheet) | Modeled | Verdict |",
            "|---|-----------|--------------------------|---------|---------|"]
    for i, key in enumerate(_AUDIT_ORDER, 1):
        p = by_key[key]
        real = p.dims + (f" — {p.datasheet}" if p.datasheet else "")
        rows.append(f"| {i} | {p.desc} | {_expand(real)} | `{p.modeled_const}` | {_expand(p.audit_status)} |")
    return "\n".join(rows)


def _block_pat(key: str) -> "re.Pattern":
    return re.compile(r"(<!-- BEGIN parts:" + re.escape(key) + r" -->\n)(.*?)"
                      r"(\n<!-- END parts:" + re.escape(key) + r" -->)", re.DOTALL)


def _blocks() -> dict:
    """key -> (doc, emitter_fn). Only WIRED blocks are registered (added incrementally per phase)."""
    b = {"master": (_DOC_MASTER, emit_master),
         "zones": (_DOC_MASTER, emit_zone_summary),
         "dimension-audit": ("component-dimension-audit.md", emit_dimension_audit),
         "chemistry": ("chemistry-shopping-list.md", emit_chemistry)}
    # per-system §Parts-List blocks: none are placed in a doc any more (reports reference the filtered
    # master BOM instead). SYSTEM_DOC is empty; this loop is a no-op kept for re-embedding a block later.
    for sys, doc in SYSTEM_DOC.items():
        b[sys] = (doc, lambda s=sys: emit_system(s))
    return b


def inject(write: bool = True) -> list:
    """Regenerate every marked parts: block. Returns (file, key, 'ok'|'updated'|'STALE'|'missing')."""
    out = []
    for key, (rel, fn) in _blocks().items():
        path = os.path.join(ROOT, "docs", rel)
        text = open(path, encoding="utf-8").read()
        pat = _block_pat(key)
        matches = list(pat.finditer(text))
        if not matches:
            out.append((rel, key, "missing"))
            continue
        body = fn()
        if all(m.group(2) == body for m in matches):
            out.append((rel, key, "ok"))
        elif write:
            open(path, "w", encoding="utf-8").write(
                pat.sub(lambda m: m.group(1) + body + m.group(3), text))
            out.append((rel, key, "updated"))
        else:
            out.append((rel, key, "STALE"))
    out += _inject_inline_costs(write)
    return out


# Inline cost quotes: `<!-- BEGIN parts:cost:KEY+KEY -->$N<!-- END parts:cost:KEY+KEY -->` anywhere in a doc is
# replaced by the registry sum (qty × unit price) of the listed part keys — "$N", or "$LO–HI" for a range — so a
# price quoted in prose can never drift from the BOM.
_INLINE_COST = re.compile(r"(<!-- BEGIN parts:cost:([a-z0-9+\-]+) -->)(.*?)(<!-- END parts:cost:\2 -->)")


def cost_quote(keys: str) -> str:
    by = {p.key: p for p in PARTS}
    missing = [k for k in keys.split("+") if k not in by]
    if missing:
        raise KeyError(f"parts:cost: unknown part key(s) {missing}")
    lo = round(sum(by[k].qty * by[k].low for k in keys.split("+")))
    hi = round(sum(by[k].qty * by[k].high for k in keys.split("+")))
    return f"${lo:,}" if lo == hi else f"${lo:,}–{hi:,}"


def _inject_inline_costs(write: bool) -> list:
    out = []
    docs = os.path.join(ROOT, "docs")
    for name in sorted(os.listdir(docs)):
        if not name.endswith(".md"):
            continue
        path = os.path.join(docs, name)
        text = open(path, encoding="utf-8").read()
        if "parts:cost:" not in text:
            continue
        new = _INLINE_COST.sub(lambda m: m.group(1) + cost_quote(m.group(2)) + m.group(4), text)
        for m in _INLINE_COST.finditer(text):
            st = "ok" if m.group(3) == cost_quote(m.group(2)) else ("updated" if write else "STALE")
            out.append((name, "cost:" + m.group(2), st))
        if write and new != text:
            open(path, "w", encoding="utf-8").write(new)
    return out


def check_blocks() -> list:
    """Linter helper: list of placed parts: blocks that are stale (a missing marker is not an error —
    blocks are wired incrementally, so a doc without its marker yet is simply skipped)."""
    return [f"{rel} parts:{key} -> {st}" for rel, key, st in inject(write=False)
            if st not in ("ok", "missing")]


# ── Self-check (the migration guardrail) ─────────────────────────────────────
# reconciliation key: registry system → the costing.EXPECTED entry it must sum to.
# Defaults to the same name; only electrical maps to the differently-named 'power' rollup.
_RECONCILE = {"electrical": "power"}


def reconcile_key(sys: str) -> str:
    return _RECONCILE.get(sys, sys)


# costing's monolithic WATER list spans four reports; the registry splits it into four systems, each
# reconciled to its slice of WATER (the §8 group = WATER minus frame/tray/spray).
_WATER_SPLIT = {"ibc-frame": "IBC stacking frame", "tray": "Processing tray", "spray": "Spray bar"}
# costing.FILM bundles the muslin mount (which physically lives in film-clamp-mechanism-report); the
# registry splits them into a 'clamp' system, leaving 'film' = FILM minus these two lines.
_CLAMP_LINES = ("Muslin magnets", "Muslin magnet knobs", "Muslin magnet receptive tape")  # the FILM lines that make up the "clamp" (muslin mount) system


def _split_sum(lst, prefixes, keep: bool):
    sel = [li for li in lst if any(li.label.startswith(p) for p in prefixes) == keep]
    return (sum(li.low for li in sel), sum(li.high for li in sel))


def reconcile_target(sys: str):
    """The (low, high) the registry system must sum to."""
    if sys in _WATER_SPLIT:
        li = next(l for l in costing.WATER if l.label.startswith(_WATER_SPLIT[sys]))
        return (li.low, li.high)
    if sys == "water": # WATER minus the three split-out lines
        return _split_sum(costing.WATER, _WATER_SPLIT.values(), keep=False)
    if sys == "clamp": # the two clamp lines of FILM
        return _split_sum(costing.FILM, _CLAMP_LINES, keep=True)
    if sys == "film": # FILM minus the clamp lines
        return _split_sum(costing.FILM, _CLAMP_LINES, keep=False)
    if sys == "door": # the "Fixed door frame" lines of SWINGPIVOT
        return _split_sum(costing.SWINGPIVOT, ("Fixed door frame",), keep=True)
    if sys == "swing": # SWINGPIVOT minus the door lines
        return _split_sum(costing.SWINGPIVOT, ("Fixed door frame",), keep=False)
    if sys == "chemistry": # build = the DEFAULT tier total (+ muslin)
        tot = costing.EXPECTED[costing.DEFAULT_TIER]["total"]
        return (tot, tot)
    exp = costing.EXPECTED[reconcile_key(sys)]
    return (exp[0], exp[2]) if len(exp) == 3 else exp


def _check_chemistry() -> list[str]:
    """Each tier's reagents must sum to costing.EXPECTED[tier]['chem']; muslin to EXPECTED['muslin']."""
    errs = []
    for t in costing.TIERS:
        chem = round(sum(line(p)[0] for p in chemistry_parts() if p.tier == t.key))
        exp = costing.EXPECTED[t.key]["chem"]
        if abs(chem - exp) > 2:
            errs.append(f"chemistry {t.key}: registry ${chem} != costing.EXPECTED ${exp}")
    muslin = round(line(next(p for p in chemistry_parts() if p.key == "muslin"))[0])
    if muslin != costing.EXPECTED["muslin"]:
        errs.append(f"chemistry muslin: registry ${muslin} != ${costing.EXPECTED['muslin']}")
    return errs


def self_check() -> list[str]:
    """Every migrated system must sum to its costing reconcile target (±$10 absorbs rounding)."""
    special = set(_WATER_SPLIT) | {"water", "clamp", "film", "swing", "door", "chemistry"}
    errs = []
    for sys in systems():
        key = reconcile_key(sys)
        if sys not in special and key not in costing.EXPECTED:
            errs.append(f"{sys}: no costing.EXPECTED['{key}'] to reconcile against")
            continue
        tgt = reconcile_target(sys)
        got = system_total(sys)
        if abs(got[0] - tgt[0]) > 10 or abs(got[1] - tgt[1]) > 10:
            errs.append(f"{sys}: registry {got} != costing target {tgt}")
    return errs + _check_chemistry()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="reconcile each migrated system vs costing")
    ap.add_argument("--system", help="print a system's parts table")
    ap.add_argument("--master", action="store_true", help="print the by-type procurement BOM")
    ap.add_argument("--inject", action="store_true", help="rewrite every placed parts: doc block")
    ap.add_argument("--check-blocks", action="store_true", help="list any stale parts: doc block")
    ap.add_argument("--zone", choices=list(ZONES) + ["all"], help="print one zone's buy list (or 'all': the by-zone summary)")
    args = ap.parse_args()
    if args.inject:
        for rel, key, st in inject(write=True):
            print(f" [{st:>7}] {rel} parts:{key}")
        raise SystemExit(0)
    if args.check_blocks:
        probs = check_blocks()
        print("\n".join(f" STALE: {p}" for p in probs) if probs else "✓ all parts: doc blocks current")
        raise SystemExit(1 if probs else 0)
    if args.zone:
        print(emit_zone_summary() if args.zone == "all" else emit_zone(args.zone))
        raise SystemExit(0)
    if args.check or not (args.system or args.master):
        errs = self_check()
        if errs:
            print("✗ parts registry reconciliation FAILED:")
            [print(" -", e) for e in errs]
            raise SystemExit(1)
        print(f"✓ parts registry reconciles with costing ({len(systems())} system(s): {', '.join(systems())})")
    if args.system:
        print(emit_system(args.system))
    if args.master:
        print(emit_master())
