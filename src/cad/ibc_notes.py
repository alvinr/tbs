# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_notes.py — the notes on the tote frame's sheets, every number read from the constants, the cut list or the load check."""
import corridor_at as cp
import ibc_frame_cutlist as cl
import ibc_frame_load as fl
import ibc_layout as A
import tbs_constants as t
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock, fmt_tube

G = cl.geometry()
N_BAR, CORRIDOR_W, PLY_T = G["n_bars"], A.YD_FAR - A.YD_NEAR, A.EQT
N_W9 = 2                                                  # the narrow front bottom rail's ends
N_W1 = 2 * 2 * 4 - N_W9                                   # the other seven ring rails, two ends each
RHS_IN = fmt_tube(t.IBC_FRAME_RHS, t.IBC_FRAME_RHS, t.IBC_FRAME_T, mm=False)
BAR_STOCK = fmt_tube(t.IBC_FRONT_BAR_W, t.IBC_FRONT_BAR_D, t.IBC_FRONT_BAR_T)
BC_PLATE = f"{fmt_in(t.IBC_BC_CLEAT_T)} ({fmt_num(t.IBC_BC_CLEAT_T)}mm)"
WH_BACK = f"{fmt_in(t.IBC_WH_BACKING_T)} × {fmt_in(t.IBC_WH_BACKING_W)} flat bar × {fmt_num(G['wh_plate_h'])}mm"
BACK_BOLT_PITCH = G["wh_plate_h"] - 2 * cl.WH_EDGE
PRUN_HOLE_D = 6.6                                         # M6 clearance, ISO 273 medium
FRAME_WEIGHT = int(cl.frame_weight_kg() + 0.5)
SIDE_GAP = min(t.BLUE_IBC_Y, t.C_WID - (t.IBC_FAR_Y + t.IBC_D))
w4_dem, w4_cap = fl.weld_results()["W4"]
w1_sf, w2_sf, w9_sf = (c / d for d, c in fl.corner_weld_results().values())

# the walkway arm
REACH, GAP = t.RWK_X_UP - t.RWK_X_L, t.RWK_BEARER_XS[1] - t.RWK_BEARER_XS[0] - t.RWK_BEARER_W
STUB = t.RWK_X_UP - t.IBC_CJ_PLATE_T - t.RWK_BEARER_XS[1] - t.RWK_BEARER_W
ARM_KEEP = {"inner": t.RWK_HL_TIP - t.RWK_ARM_BOT, "outer": t.RWK_HL_POST - t.RWK_ARM_BOT}
BEAM_KEEP = {k: t.RWK_AH - v for k, v in ARM_KEEP.items()}
m_tip, m_post = ((fl.M_WK_ARM_KG * fl.G + fl.P_PERSON_N) * (x + t.RWK_BEARER_W / 2 - t.RWK_X_L) / 1e3 for x in t.RWK_BEARER_XS)
sf_post = fl._z_solid(t.RWK_ARM_W, ARM_KEEP["outer"]) * fl.FY_A36 / 1e3 / m_post

FRONT = [
    "FRONT ELEVATION NOTES:",
    f"1. RESTRAINT, not load-bearing: the totes DIRECT-STACK cage-on-cage on {fmt_in(t.IBC_MAT_T)} rubber friction mats (one under each tote, floor + between tiers; {fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} ceiling headroom, no deck between tiers). A DEEP 4-LEG BOX (front + back upright pairs, {A.DEPTH}mm apart, tied by top + bottom rings) at the IBC front restrains them.",
    f"2. Front retaining bars (×{N_BAR}, 2/tote face) stop the totes sliding out the front. Each end drops into a {fmt_in(t.IBC_BC_CLEAT_T)} plate L-cleat and is held by {t.IBC_BC_SCREW_N}× #12-14 self-drillers through its front plate into the bar's front wall: the corridor end on the upright (BC-C; its front plate is screwed to the upright's face after the totes are in, BC-U), the wall end on the wall hanger (BC-W).",
    f"3. IBC anatomy: Basco 275-gal caged tote, {t.IBC_W}×{t.IBC_D}×{t.IBC_H_1000}mm — {t.IBC_PALLET_H}mm pallet base + HDPE bottle + galvanized wire cage. Brown/Waste bottom, Blue on top.",
    f"4. Cage top rail ({t.IBC_CAGE_TUBE_D}mm Ø tube) is the highest point; the lashing straps bear on it.",
    f"5. Tote outlet: 2\" NPS male, with its own shutoff valve, shut and capped, centered on the {t.IBC_D:,}mm walkway (−X) face, CL Z={t.IBC_VALVE_Z}mm above each tote base. Every tote fills and draws by dip tube through its 6\" top cap.",
    f"6. Member cut list: Sheet 7 · lash rings + panel brackets: Sheet 8 · datums + tolerances, fabrication notes, corner-joint weld: Sheet {9}.",
]

SIDE = [
    "SIDE ELEVATION NOTES (RESTRAINT-ONLY FRAME):",
    f"1. DEEP 4-LEG BOX at the IBC front: a FRONT upright pair at the corridor mouth + a BACK pair {A.DEPTH}mm behind, tied by top + bottom rings. It carries the Corridor pump panel + drain-riser spine on the back uprights; the direct-stacked totes need only restraint.",
    f"2. Totes DIRECT-STACK cage-on-cage, each on a {fmt_in(t.IBC_MAT_T)} rubber friction mat (bottom tier on its floor mat, top tier at Z{fmt_num(t.IBC_Z0_TOP)}; no deck, {fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} ceiling headroom). Restraint = box + front retaining bars + lashing.",
    f"3. Each upright base (×4): {fmt_in(t.IBC_FOOT_PLATE)} × {fmt_in(t.IBC_FOOT_PLATE_D)} × {fmt_in(t.IBC_FOOT_PLATE_T)} foot plate, {t.IBC_FOOT_BOLT_N}× M12 (corridor-side tab) to the ONE corridor-only floor-anchor sub-plate (self-taps to the cross-members, §3.6); front feet clear the tray.",
    f"4. Front retaining bars (Z{t.IBC_BAR_ZS[0]}/{t.IBC_BAR_ZS[1]} + Z{t.IBC_BAR_ZS[2]}/{t.IBC_BAR_ZS[3]}) stop the totes sliding out the front; each wall end drops into its wall-hanger L-cleat (BC-W).",
    f"5. RIGHT-WALKWAY CANTILEVER ARMS: 2× {fmt_shape(t.RWK_ARM_W, t.RWK_AH)} SOLID steel bar project off the front to carry the walkway; each bolts to a FRONT box upright through a welded end-plate + rear backing plate (CJ, Sheet 5).",
]

PLAN = [
    "PLAN VIEW NOTES (RESTRAINT-ONLY FRAME):",
    f"1. DEEP 4-LEG BOX: 4 uprights (front + back pair, {A.DEPTH}mm apart) between Yd {A.YD_NEAR}/{A.YD_FAR} (outer faces) on {fmt_in(t.IBC_FOOT_PLATE)} × {fmt_in(t.IBC_FOOT_PLATE_D)} × {fmt_in(t.IBC_FOOT_PLATE_T)} floor feet ({t.IBC_FOOT_BOLT_N}× M12 each, corridor side), tied by top + bottom rings. It carries the Corridor pump panel + drain-riser spine on the back uprights; the totes need only restraint.",
    f"2. Front retaining bars ({BAR_STOCK} RHS) run in Yd at the IBC front (wall → upright per column), front face ¼in proud of the uprights' front face, and stop the totes sliding out the front; each end drops into an L-cleat whose front plate (dark, on the −X face) is screwed to the bar — the corridor end's plate laps the upright and is screwed to it (BC-C, BC-U), the wall end's is on the wall hanger (BC-W).",
    f"3. {t.CORRIDOR_W}mm plumbing corridor (Yd {A.YD_NEAR}-{A.YD_FAR}) stays clear between the IBC columns.",
    f"4. IBC ghost outline shows pallet footprint (brown), bottle inset (blue), cage corner tubes ({t.IBC_CAGE_TUBE_D}mm Ø, gray circles). Brown/Waste bottom, Blue top.",
    f"5. RIGHT-WALKWAY CANTILEVER ARMS: 2× {fmt_shape(t.RWK_ARM_W, t.RWK_AH)} SOLID steel bar project off the front (−X) to carry the right walkway; each bolts to a FRONT box upright through a welded end-plate + rear backing plate (CJ, Sheet 5).",
    f"6. Cut list: Sheet 7 · lashing-ring details: Sheet 8 · corner-joint weld + tolerances: Sheet {9}.",
]

BAR_ENDS = [
    "NOTES:",
    f"1. All welds E70xx per §3.5 (W1–W9, Sheet 6); grind zinc at weld zones. A36 plate; A500 Gr.B RHS. Deburr holes. Datums A/B/C + tolerances: Sheet {9} + §3.7.",
    f"2. Hanger (A): 2 through-bolts fix the HANGER to the wall (not the bar), 50mm wrench clearance; a crush sleeve spans the corrugation hollow and sealant beds every exterior penetration. The bar drops into the L-cleat welded to the inside plate (W5) — {t.IBC_BC_SCREW_N}× #12-14 self-drillers through its front plate into the bar's front wall (BC-W).",
    f"3. Cleat (B): the corridor end drops into a {BC_PLATE} plate L-cleat whose front plate runs on across the upright's front face over a {fmt_in(t.IBC_BAR_PACKER_T)} packer (the {fmt_in(t.IBC_FRONT_BAR_D)}-deep bar stands {fmt_in(t.IBC_FRONT_BAR_PROUD)} proud), screwed there after the totes are in, {t.IBC_BU_N}× #12-14 × {fmt_in(t.IBC_BU_SCREW_L)} self-drillers through Ø{cl.SCREW_CLR:g} holes in plate + packer (BC-U); {t.IBC_BC_SCREW_N}× #12-14 × {fmt_in(t.IBC_BC_SCREW_L)} self-drillers through Ø{cl.SCREW_CLR:g} holes in the front plate into the bar's front wall (BC-C) — nothing passes through the bar or past the tote face.",
    "4. Walkway arm: bolted end-plate, BEARING-TYPE (2× M12 both above the arm); the end-plate is welded to the arm (W8), no weld on the frame → fully detailed on Sheet 5. Straps → stacking Sheet 2 (ops).",
    f"5. Where used: A/B {N_BAR} retaining-bar ends each · lash rings, rear-panel + side-panel brackets → Sheet 8 · walkway-arm CJ ({cl.geometry()['n_cj_bolts']}× M12) → Sheet 5.",
]

ARM = [
    f"NOTES — WALKWAY CANTILEVER ARM (×2, one per IBC FRONT upright; {fmt_shape(t.RWK_ARM_W, t.RWK_AH)} SOLID steel bar):",
    f"1. Reach {fmt_mm(REACH)} = arm length (upright FACE → tip), INCL. the {fmt_in(t.IBC_CJ_PLATE_T)} end-plate; the arm-steel stub from the outer notch to the arm end = {fmt_mm(STUB)}.",
    f"2. Crosses BOTH long beams → TWO half-lap notches (X-located on VIEW A): outer {fmt_mm(t.RWK_X_UP - t.RWK_X_R)} from the post, inner at the tip, {fmt_mm(GAP)} clear.",
    f"3. Notch REBALANCED to the moment (solid bar): TIP (M≈{m_tip:.0f} N·m) arm keeps {fmt_mm(ARM_KEEP['inner'])} / beam {fmt_mm(BEAM_KEEP['inner'])};  POST (M≈{m_post:.0f} N·m) arm keeps {fmt_mm(ARM_KEEP['outer'])} (SF≈{sf_post:.1f}) — the beam's {fmt_mm(BEAM_KEEP['outer'])} notch is a BEARING SEAT, so the beam spans simply-supported on its full section.",
    f"4. HOLD-DOWN: 1× M{t.RWK_HL_SCREW_D}×{t.RWK_HL_SCREW_L} flat-head per lap (×4), DOWN from the top through the beam's top wall (countersunk flush) into an M{t.RWK_HL_SCREW_D} tap in the solid arm — installs in place. Datum = arm TOP Z{fmt_num(t.RWK_ARM_TOP)} (grate seat); the {fmt_in(t.RWK_AH)} bar hangs below it.",
    f"5. CJ (bearing-type): an end-plate WELDED to the arm end (W8, {t.IBC_WELD_LEG['W8']}mm all round) → 2× M12×{t.IBC_CJ_BOLT_L} Gr.8.8 (central column, BOTH above the arm; {fmt_dia(t.M12_CLR_D)} holes), flat washer each end, a {fmt_in(t.IBC_CJ_SLEEVE_OD)} OD × {fmt_dia(t.IBC_CJ_SLEEVE_ID)} bore DOM crush sleeve × {fmt_mm(t.IBC_CJ_SLEEVE_L)} inside the post (the WH sleeve stock), split washer + plain nut → REAR backing plate on the bottom-ring X-rail — drawn on the END-PLATE detail.",
]

WELDS = [
    "WELD SCHEDULE (E70xx; §3.5) — a fillet where there is a corner, a flush flare-groove weld where two faces line up:",
    f"W1 — Upright ↔ {fmt_in(t.IBC_FRAME_RHS)} SHS ring rail: {t.IBC_WELD_LEG['W1']}mm fillet in the corner inside the ring; flush flare-groove weld where the faces line up (×{N_W1} rail ends; SF {w1_sf:.1f} on the corner fillet alone).",
    f"W2 — Foot plate ↔ upright base: {t.IBC_WELD_LEG['W2']}mm fillet on the open side of the plate; flush flare-groove weld where the plate edge lines up with the upright (×4 feet; SF {w2_sf:.1f} on one side's fillet alone).",
    "W3 — not used: the corridor-end cleats are screwed to the uprights after the totes are in (BC-U).",
    f"W4 — Lashing ring ↔ front bar: {t.IBC_WELD_LEG['W4']}mm fillet, ALL-AROUND the ring base (×{cl.N_LASH_RINGS} rings; SF {w4_cap / w4_dem:.1f} vs strap WLL {w4_dem / 1000:.1f} kN).",
    f"W5 — Wall-hanger L-cleat ↔ inside plate: {t.IBC_WELD_LEG['W5']}mm fillet (×{N_BAR} hangers; the bar is SCREWED to the L-cleat's front plate — BC-W self-drillers — not welded).",
    f"W6 — Ribbon cross-beam ↔ walkway bearer: {t.IBC_WELD_LEG['W6']}mm fillet, both ends (×{G['n_ribbon']} — on the plumbing-corridor ribbon, not the tote frame).",
    f"W7 — Rear-panel L-bracket leg ↔ back upright inboard face: {t.IBC_WELD_LEG['W7']}mm fillet, both leg edges (×{G['n_rear_brk']}, at the shirt spacer-block heights; RP2).",
    f"W8 — Walkway-arm CJ end-plate ↔ arm end: {t.IBC_WELD_LEG['W8']}mm fillet, ALL ROUND (×{G['n_arms']}; the arm weldment, Sheet 5).",
    f"W9 — Front bottom rail ({fmt_in(t.IBC_FRONT_RAIL_W)[:-2]} × {fmt_in(t.IBC_FRONT_RAIL_H)} bar) ↔ front upright: {t.IBC_WELD_LEG['W9']}mm fillet on the top + walkway side; flush flare-groove weld on the side in line with the upright (×{N_W9} rail ends; SF {w9_sf:.1f} on the side fillet alone).",
    "Grind zinc back at all weld zones. The side-board L-brackets are screwed with countersunk thread-cutting screws (SP2 — no hot work on the finished frame).",
]

DATUMS = [
    "DATUMS + TOLERANCES (§3.7):",
    " A = 4-foot underside plane (primary)",
    f" B = front-upright front faces, X{fmt_num(A.FRONT_X)}",
    f" C = corridor CL, Yd{fmt_num((A.YD_NEAR + A.YD_FAR) / 2)}",
    " foot coplanarity ⟂A ............. ±1.5mm",
    " upright plumb ⟂A ................ ±2mm over full height",
    " frame diagonal square ........... ±3mm",
    f" foot M12 hole pitch ({t.IBC_FOOT_BOLT_PCD}mm) ...... ±0.5mm",
    " bar-seat / hanger L-cleat Z ...... ±2mm",
    " backing-plate M12 holes ......... ±1mm",
    " corridor clear width ............ +2 / −0mm",
    " rear-panel bracket Z ............ ±2mm",
    " pipe-run L-bracket landing ...... ±2mm",
    " Unspecified: ISO 13920 Class B. Welds: AWS D1.1.",
]

RINGS = [
    "NOTES:",
    f"1. All welds E70xx per §3.5 (W1–W9, Sheet 6); grind zinc at weld zones. A36 plate; A500 Gr.B RHS. Deburr holes. Datums A/B/C + tolerances: Sheet {9} + §3.7.",
    f"2. Weld-on lashing rings (×{cl.N_LASH_RINGS}, 2 per bar) on the top tier's lower front bar only (Details A + B) — the strap front ends; the bottom tier carries none. 2× 2\" ratchet straps over each stack, {t.STRAP_ASSY_WLL_KG:,} kg assembly WLL; their wall ends hook the end-wall D-rings (stacking Sheet 2).",
    f"3. Brackets: C rear-panel L welded to the back upright (RP2/W7); RP1 screws the upstand to the rear panel; RP3 screws the rear panel to the glued 2-ply blocks (on the bench), then the shirt to the blocks from the corridor. D side pipe-board L screwed (SP2, 2× 1/4in flat-head thread-cutting 92485A705 into a #1-drilled post wall, countersunk flush so the board butts the leg — no weld) → tee-nut + CSK (SP1).",
    f"4. Where used: A/B {cl.N_LASH_RINGS} lash rings · C {cl.geometry()['n_rear_brk']} rear-panel brackets · D {cl.geometry()['n_side_brk']} side-panel pipe-run brackets. Hanger + bar cleat → Sheet 4.",
]

FAB = [
    "MATERIAL + FABRICATION NOTES (IBC-CORRIDOR METAL FRAME):",
    f"1. All frame RHS: {RHS_IN} steel, A500 Grade B; plates A36. Fillet welds per §3.5, E70xx, continuous: W1 upright↔ring {t.IBC_WELD_LEG['W1']}mm, W2 foot↔upright {t.IBC_WELD_LEG['W2']}mm, W4 lashing ring {t.IBC_WELD_LEG['W4']}mm, W5 hanger L-cleat↔inside plate {t.IBC_WELD_LEG['W5']}mm, W7 rear-panel bracket {t.IBC_WELD_LEG['W7']}mm, W8 walkway-arm end-plate {t.IBC_WELD_LEG['W8']}mm, W9 front bottom rail {t.IBC_WELD_LEG['W9']}mm (map: Sheet 6).",
    f"2. Floor feet (×4): {fmt_in(t.IBC_FOOT_PLATE)} × {fmt_in(t.IBC_FOOT_PLATE_D)} × {fmt_in(t.IBC_FOOT_PLATE_T)} plate welded to each leg base, flush with its tote-side face; each bolts ({t.IBC_FOOT_BOLT_N}× M12 in the corridor-side tab, FA2) to the corridor-only floor-anchor sub-plate (FA1 → cross-members; §3.6). Front feet shift +{fmt_mm(t.IBC_FRONT_FOOT_DX)} clear of the tray.",
    f"3. Front retaining bars (×{N_BAR}, {BAR_STOCK} RHS, 2/tote face, front face ¼in proud of the uprights' front face): each end drops into a {BC_PLATE} plate L-cleat and is held by {t.IBC_BC_SCREW_N}× #12-14 × {fmt_in(t.IBC_BC_SCREW_L)} self-drillers through Ø{cl.SCREW_CLR:g} holes in its front plate into the bar's front wall — corridor end BC-C (front plate laps the upright, held by {t.IBC_BU_N}× BC-U screws driven after the totes are in), wall end BC-W (L welded to the {fmt_in(t.IBC_WH_HANGER_T)} inside wall plate, W5). Nothing passes through the bar or past the tote face.",
    f"4. Wall hangers (×{N_BAR}): the inside plate + a {WH_BACK} EXTERIOR backing plate clamp the container wall with 2× M12×{t.IBC_WH_BOLT_L} (WH, hex heads outside on a flat washer + {t.WALL_BOLT_HEAD_SHIMS} shims, {fmt_mm(BACK_BOLT_PITCH)} pitch); a steel crush sleeve on each bolt fills the corrugation hollow so the preload cannot collapse it.",
    f"5. Weld-on lashing rings (×{cl.N_LASH_RINGS}, 2 per bar) on the top tier's lower front bar only (Sheet 8, Details A + B) — the strap front ends; the bottom tier carries none. 2× 2\" ratchet straps over each stack, {t.STRAP_ASSY_WLL_KG:,} kg assembly WLL; their wall ends hook the end-wall D-rings (stacking Sheet 2).",
    "6. Grind zinc back at every weld zone. Deburr all holes; break sharp edges. Finish after welding + drilling: powder coat, flat black, one batch with the walkway (mask threads + faying faces); paint fallback (§3.8).",
    f"7. Total frame weight: ~{int(cl.frame_weight_kg() + 0.5)} kg — every frame member in the Sheet 7 cut list (section × length × {cl.RHO_STEEL:,} kg/m³) + M12 + BC self-driller hardware + 8% weld/primer + the {t.IBC_MAT_N_STRIPS} friction-mat strips; the walkway arm weldments are carried in the walkway weight.",
]

PLATES_1 = [
    "NOTES:",
    f"1. Holes {fmt_dia(cl.HOLE_CLR)} = M12 clearance (Plates 1–3); the L-cleat's Ø{cl.SCREW_CLR:g} = #12 clearance (Plate 7). Deburr both faces. A36 mild-steel plate.",
    f"2. Datums: hole centers ±1 mm, foot bolt pitch ±0.5 mm (§3.7). The backing plate (2) is cut from {fmt_in(t.IBC_WH_BACKING_T)} × {fmt_in(t.IBC_WH_BACKING_W)} ({fmt_mm(t.IBC_WH_BACKING_W)}) flat bar, the inside plate (3) from {fmt_in(cl.HANGER_T)} plate, {fmt_mm(cl.WH_PLATE_W)} wide; their WH holes line up through the wall.",
]

PLATES_2 = [
    "NOTES:",
    f"1. Holes: Plate 4 Ø{cl.SCREW_CLR:g} (#12 self-drillers), Plate 5 {fmt_dia(t.SMS14_CLR_D)} (#14 screw), Plate 6 {fmt_dia(PRUN_HOLE_D)} + 90° csk (M6 flat-head, SP1) and 2× {fmt_dia(t.SP2_CLEAR_D)} + 82° csk to {fmt_dia(t.SP2_SCREW_HEAD_D)} (SP2). Cut square, deburr all edges. A36.",
    "2. Each plate shown twice: L-section end + drilled-leg face. Attach: Plate 4 front plate screws to the upright's front face through its packer, after the totes are in (BC-U; the packer takes the same 6 holes); Plate 5 leg welds to the back upright (RP2/W7); Plate 6 screws to the post (SP2: 2× McMaster 92485A705 1/4in flat-head thread-cutting, holes drilled in place) — no weld.",
]

PLATES_3 = [
    "NOTES:",
    f"1. Plate 7 holes Ø{cl.SCREW_CLR:g} = #12 clearance; Plate 8 holes are TAPPED M12×1.75 for the foot bolts (FA2), each over a {fmt_dia(t.FLOOR_RELIEF_D)} × {fmt_mm(t.FLOOR_RELIEF_DEPTH)} relief drilled in the floor ply first. Deburr; break sharp edges. A36.",
    "2. Plate 8: hole positions from the FRONT edge and the NEAR-COLUMN edge, ±0.5mm on each foot's 2-hole pitch (§3.7). The FA1 TEK clearance holes are drilled on site to the surveyed cross-members — not located here (§3.6).",
    "3. Plate 7 is the Plate 4 L section, cut shorter (no upright lap); its holes are located from the plate (welded) end.",
    "4. Plate 9 ends weld to the long beams (W6); no holes.",
    f"5. Plate 10: 2× {fmt_dia(cl.HOLE_CLR)} (M12×{t.IBC_ENDWALL_BOLT_L}), same spacing on both plates; the backing plate's holes sit {fmt_mm(t.IBC_ENDWALL_DRING_OFF)} off its corner-side edge.",
]

STACK_SECTION = [
    "CROSS-SECTION NOTES:",
    "1. Section through IBC stack, looking +X toward sealed end (near/pinhole wall at right, far wall at left).",
    f"2. 4x identical 275-gal (~1000 L) caged composite IBCs. Each: {fl.TOTE_TARE}kg tare, {t.IBC_W}x{t.IBC_D}x{t.IBC_H_1000}mm, on {t.IBC_MAT_N_STRIPS // 4} rubber friction pads ({fmt_in(t.IBC_MAT_T)} SBR, {fmt_in(t.IBC_MAT_STRIP_W)} × {fmt_in(t.IBC_MAT_STRIP_L)}, 3 per pallet runner). Brown/Waste bottom, Blue on top (clean supply, {t.BLUE_SUPPLY_L} L total).",
    f"3. RESTRAINT-ONLY frame: a DEEP 4-LEG BOX (front + back upright pairs, {fmt_mm(A.DEPTH)} apart, tied by top + bottom rings) on {fmt_in(t.IBC_FOOT_PLATE)} x {fmt_in(t.IBC_FOOT_PLATE_D)} x {fmt_in(t.IBC_FOOT_PLATE_T)} floor feet "
    f"({t.IBC_FOOT_BOLT_N}x M12 each, in the corridor-side tab — nothing under a pallet). The totes DIRECT-STACK (no deck) so no platform/wall-seat brackets are needed. ~{FRAME_WEIGHT}kg.",
    f"4. {CORRIDOR_W}mm plumbing corridor between columns for internal pipe routing.",
    f"5. Front retaining bars (8x, 2/tote face, Z{t.IBC_BAR_ZS[0]}/{t.IBC_BAR_ZS[1]} + Z{t.IBC_BAR_ZS[2]}/{t.IBC_BAR_ZS[3]}) at the IBC front stop the totes sliding out; wall ends drop into the wall-hanger L-cleats.",
    f"6. Weld-on lashing rings on the front bars; ratchet straps over each stack tie down to them ({t.STRAP_ASSY_WLL_KG:,}kg assembly WLL).",
    "7. Corridor Plumbing Panel at the corridor mouth, reached from the right walkway (see Sheets 4-5).",
]

STRAPS = [
    "SECURING NOTES:",
    "1. Fastening + weld CONSTRUCTION details (cleat, wall hanger, lash-ring weld, brackets) → see IBC SUPPORT FRAME fabrication set, Sheets 4 + 8.",
    f"2. The {cl.N_LASH_RINGS} weld-on lash rings sit on the top tier's lower retaining bar (2 per bar, Yd {', '.join(fmt_num(y) for y in t.IBC_LASH_RING_YDS)}) — one per strap; the bottom tier carries no ring.",
    f"3. Each strap: ratchet on its front ring, up the tote face, over the top tote to a side edge, down that side to a 3028T31 D-ring on the END WALL beside the back corner (side gaps Z{t.IBC_ENDWALL_DRING_Z}, corridor pair Z{t.IBC_ENDWALL_DRING_Z_CORR}; clip CL {fmt_mm(t.IBC_ENDWALL_DRING_OFF)} off the tote side) — the corridor straps wrap the deep-box frame's top-back corner; 2 per stack, one each side. Hook the wall end before the top tote goes in; tension only at the front ratchet, snug, with an edge protector on the cage's front top rail; re-check after 50 km.",
    f"4. All 4 end-wall D-rings: clip welded (W4) to an inside plate through-bolted across the end wall to an exterior backing plate (2× M12×{t.IBC_ENDWALL_BOLT_L}, crush sleeves, sealant — Detail A); fit them before the totes go in. The corridor pair sits at Z{t.IBC_ENDWALL_DRING_Z_CORR}, its backing plates clear under the X-port box flange outside the wall.",
    f"5. The totes are otherwise trapped by the side walls ({fmt_mm(SIDE_GAP)} gap each side) + the sealed end wall; friction pads under each tote.",
]

PORTS = [
    "EXTERNAL BULKHEAD PORT NOTES:",
    f"1. 3x 2\" PP bulkheads (Banjo TF200) clamp through the recess box's back plate, ~{fmt_mm(round(t.C_LEN - A.XPORT_BACK_X + t.XPORT_BOX_T))} inside the wall's interior face.",
    f"2. Recess box: 11 ga ({t.XPORT_BOX_T / 25.4:.4f}in) mild steel, welded into a cut opening in the end wall, flange lapping the skin; paint to match. No cover.",
    "3. 2\" PP camlock male adapters + tethered dust caps sit INSIDE the box — nothing projects past the wall skin (ISO envelope).",
    f"4. Ports on the X-port lane at a {t.XPORT_PITCH}mm pitch: set each cap's cam levers VERTICAL so they open clear of the next cap.",
    "5. X1 fill tees to BOTH Blue totes through their TOP CAPS (BV-16 / BV-17). "
    "X3/X4 drains are PUMP-driven by design (P-05->X3, P-03->X4) — see Water System Report §7.",
    "6. Interior connections routed through the plumbing corridor (see Sheet 4).",
]

PIPES_PLAN = [
    "INTERNAL PLUMBING PLAN NOTES:",
    "1. 4x 275-gal (1000L) caged composite IBCs in 2x2 direct-stack "
    "(Brown/Waste bottom, Blue top). Top tier visible; bottom "
    "tier lies directly under it. Pipe routes are projected from the 3D model.",
    "2. Every tote connects through its TOP CAP only (Cary 26WA34, "
    "two 2in NPT ports, each a 2in MNPT × 1/2in FNPT bushing): "
    "a dip-tube draw + one inflow. No tote-wall penetrations; "
    "each bottom outlet is capped (clean-out only).",
    "3. Each tote breathes through a CPP HMVMN20MM027 vent in the "
    "bottle top beside the cap (passive, no vent valve).",
    "4. A 5/8in hose joins each of a cap's two ports to the corridor's 1/2in Sch-40 PVC and takes up the tote's movement: "
    "a threaded elbow and a barb on the cap, a barb on the pipe, a clamp on each.",
    "5. Ball valves SMC PVC250 1/2in at the corridor valve station "
    "(BV-12/13 draws, BV-16/17 fills) and down the near board "
    "(BV-14 IBC-3 draw, BV-15 IBC-4 draw).",
    f"6. Hoses cross under the upper pallet to the {t.CORRIDOR_W}mm corridor; "
    "the bottom tier's hoses go on before its Blue tote stacks on.",
    f"7. Corridor plumbing panel: {PLY_T}mm exterior-ply rear panel at X={fmt_num(t.CPANEL_X)} + pump shirt at X={fmt_num(t.CPANEL_SHIRT_X)}: pumps "
    "P-01/P-02/P-03/P-05 + ACC-01 (filters + P-04 on the Pinhole Wall panel).",
    f"8. Deep 4-leg box frame: 4 uprights (front X{int(A.FRONT_X)} + back X{int(A.BACK_X)}) "
    f"+ top/bottom rings + 4 flange feet. ~{FRAME_WEIGHT}kg.",
]

PIPES_FRONT = [
    "INTERNAL PLUMBING ELEVATION NOTES:",
    "1. Sealed end wall internal plumbing, from inside looking +X (near/pinhole wall at right, far wall at left). Pipe routes are projected "
    "from the 3D model; runs at different depths overlap in this view (see Sheet 4 for the plan).",
    "2. Every tote connects through its TOP CAP only — Cary 26WA34, two 2in NPT ports, each a 2in MNPT × 1/2in FNPT bushing (McMaster 4596K437): "
    "a dip-tube draw + one inflow per tote. No tote-wall penetrations; each bottom outlet is capped (clean-out only).",
    "3. Each tote breathes through a CPP HMVMN20MM027 pressure/vacuum vent in the bottle top beside the cap — no vent valves.",
    "4. A 5/8in hose joins each of a cap's two ports to the corridor's 1/2in Sch-40 PVC.",
    "5. The bottom tier's hoses run under the upper pallet's open underside to the corridor; fit them before the Blue tote stacks on. The top tier's run between the cage rail and the frame's top rail.",
    "6. Blue: X1 → CV-1 → fill tee → BV-16 (IBC-1) / BV-17 (IBC-2) → caps. Draws: IBC-1 / IBC-2 → BV-12 / BV-13 → draw tee → BV-01 → P-01.",
    "7. Brown: DV-01 pH-pass recycle → IBC-3 cap. IBC-3 draw → BV-14 → tee → P-02 (recycled spray) and P-05 (drain → X3).",
    "8. Waste: DV-01 pH-fail + DV-02 heavy-contam legs → merge tee, each one-way (CV-2 / CV-3) → IBC-4 cap. IBC-4 draw → BV-15 → P-03 → X4.",
    f"9. Drains are PUMPED: P-05 → X3 (Z={t.EXT_DRAIN_3_H}mm), P-03 → X4 (Z={t.EXT_DRAIN_4_H}mm). The Shurflo 2088 pumps carry integral checks.",
    "10. Ball valves SMC PVC250 1/2in, quarter-turn, hand-operated. CV-1 (1/2in) on the X1 fill.",
]

DIP_ORDER = [
    ("1", "Look at the bushing's underside. Hollow round the hole: stop, see note 3."),
    ("2", f"Tap it from below, {fmt_mm(t.BUSH_TAP_L)} deep (C). Rinse out the chips."),
    ("3", f"Cut the tube {fmt_mm(cp.DIP_TUBE_L)} long, end square. Glue it {fmt_mm(t.MA_4880K61['SOCK_DEPTH'])} deep into the adapter."),
    ("4", "Tape the adapter's thread. Screw it up into the bushing."),
    ("5", "Tape the bushing. Lower the tube through the port and screw the bushing in."),
    ("6", "Tape the threaded elbow (Spears 412-005). Screw it into the bushing's top, its outlet toward the corridor (Sheet 4)."),
    ("7", "Tape the barb (McMaster 48315K91). Screw it into the elbow."),
    ("8", "Push the hose on to the barb's root. Tighten its clamp. The inflow port: the same elbow, barb, hose and clamp."),
    ("9", "Thread each hose's free end out under the cage rail, fold it back, tie it on top of the cage."),
    ("10", "All four totes: do steps 1 to 9 on the ground, before the tote is lifted."),
    ("11", "Lower totes: check both clamps before an upper tote goes on; its pallet covers this cap."),
    ("12", "Tote in place: push the free ends on their barbs in the corridor and clamp them. IBC-4's before IBC-2 goes up."),
]

DIP = [
    "TOTE CAP NOTES:",
    f"1. All four totes are the same inside. The tube hangs from its adapter; its foot stands {fmt_mm(cp.DIP_FOOT_DZ - t.IBC_PALLET_H)} above the bottle's floor.",
    f"2. Fit the tube before the space above the cap is closed: it is {fmt_mm(cp.DIP_TUBE_L)} long, and there is {fmt_mm(t.IBC_CEILING_CLEARANCE_MM)} between an upper tote and the ceiling "
    f"and {fmt_mm(t.IBC_STACK_CAP_CLEAR)} between a lower cap and the pallet above it. It can't be drawn out with the totes in place.",
    "3. McMaster's sheet does not show the bushing's underside. If it is hollow, do not tap it: use a 1/2in tank fitting (Banjo TF050) in a cap without the 2in port instead.",
    "4. Seal every thread with tape: a leak above the water lets the pump draw air. Thread depths are hand-tight plus wrench make-up (ASME B1.20.1).",
    "5. The cap's sizes are not published. Measure the cap, its ports and their thread on arrival (docs/build-checkpoints.md).",
]
