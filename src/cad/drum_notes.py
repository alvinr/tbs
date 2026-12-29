# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_notes.py — the notes block of each light-trap sheet; every number comes from the constants or the definition."""
import math

import drum_def as D
from tbs_constants import (DRUM_CAGE_X0, DRUM_CAGE_X1, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, DRUM_D, DRUM_H_LT, HP_PULL_HANDLE_L, HP_PULL_HANDLE_SCREW_L,
                           HP_PULL_HANDLE_STANDOFF, HP_RIVNUT_DRILL_D, LT_AXLE_BEAM_H, LT_AXLE_BEAM_SPAN, LT_AXLE_BEAM_T, LT_AXLE_BEAM_W, LT_BBEAM_H,
                           LT_BEAM_NOTCH_DEG, LT_BEAM_NOTCH_GAP, LT_BEAM_NOTCH_SEAL_COMP_CUT, LT_BEAM_NOTCH_W, LT_BRG_BORE, LT_BRG_CHAMFER_R, LT_BRG_OD,
                           LT_BRG_PLATE_BORE_UP, LT_BRG_PLATE_OD, LT_BRG_PLATE_T, LT_BRG_PLATE_WELD_L, LT_BRG_W, LT_CAGE_BOT, LT_CAGE_TOP, LT_CAP_BOT_T,
                           LT_CAP_OD, LT_CAP_TOP_T, LT_CLIP_STACK, LT_COLLAR_BOLT_ENGAGE, LT_COLLAR_BOLT_L, LT_COLLAR_OD, LT_DRUM_CHAN_COPE, LT_DRUM_CHAN_LEG,
                           LT_DRUM_CHAN_N, LT_DRUM_CHAN_R_OUT, LT_DRUM_CHAN_RIVET_END, LT_DRUM_CHAN_RIVET_PITCH, LT_DRUM_CHAN_T, LT_DRUM_CHAN_W, LT_DRUM_FILL_L, LT_DRUM_HEIGHT,
                           LT_DRUM_OR, LT_DRUM_T, LT_DRUM_Z_BOT, LT_END_SEAL_R, LT_END_SEAL_STRIPS, LT_END_SEAL_T, LT_END_SEAL_W, LT_FRAME_MOUNT_BOLT_BOT,
                           LT_FRAME_MOUNT_BOLT_TOP, LT_FRAME_RHS, LT_FRAME_T, LT_FRAME_WELD, LT_HANDLE_STILE_PLUG_H, LT_HANDLE_STILE_T, LT_HANDLE_STILE_W,
                           LT_HBAR_CLIP_L, LT_HBAR_CLIP_RIVETS, LT_HBAR_END_BOLT, LT_HBAR_N, LT_HBAR_RIVET_PITCH, LT_HBAR_STACK, LT_HEADER_H,
                           LT_HOLDER_END_RIVET_N, LT_HOLDER_RIVET_STEP, LT_HOLDER_WASHER_T, LT_HOUSING_R, LT_HOUSING_RING_ARC, LT_HOUSING_RING_END_CLR, LT_HOUSING_RING_LEG,
                           LT_HOUSING_RING_N, LT_HOUSING_RING_R, LT_HOUSING_RING_T, LT_HOUSING_RING_WELD, LT_HOUSING_RIVETS_PER_ARC, LT_HOUSING_RIVET_N,
                           LT_HOUSING_T, LT_HOUSING_Z_BOT, LT_HOUSING_Z_TOP, LT_HUB_RUN_GAP, LT_LAP_H, LT_LSTUB_BOLT_N, LT_LSTUB_LIG,
                           LT_LSTUB_PCD, LT_LSTUB_SPIGOT_D, LT_LSTUB_SPIGOT_L, LT_OPENING_DEG, LT_PANEL_INSET, LT_RETAINER_CLR, LT_RETAINER_OD,
                           LT_RETAINER_SCREW_L, LT_RETAINER_T, LT_RETAINER_TAP_D, LT_RETAINER_TAP_DRILL, LT_RIM_LEG, LT_RIM_SEG_DEG, LT_RIM_STILE_CLR,
                           LT_RIM_STILE_GAP, LT_RIM_T, LT_RING_BOLT_PCD, LT_RIVET_D, LT_RIVET_HOLE, LT_RIVET_N, LT_RIVET_PITCH, LT_RUN_GAP, LT_SEAT_BOLT_CLR_D,
                           LT_SEAT_BOLT_D, LT_SEAT_CSK_D, LT_SHELL_ARC, LT_SHELL_BEAD_MAX, LT_SHELL_STACK, LT_SILL_H, LT_STILE_SCREW_L, LT_STILE_TAP_DEPTH,
                           LT_STUB_BAR_D, LT_STUB_BOT_L, LT_STUB_FILLET_R, LT_STUB_FLANGE_BOLT_D, LT_STUB_FLANGE_BOLT_N, LT_STUB_FLANGE_OD, LT_STUB_FLANGE_PCD,
                           LT_TIE_L, LT_TIE_L_SHORT, LT_TIE_MITER_CLR, LT_TIE_N, LT_TIE_RIVET_SF, LT_TLOCK_ENGAGE, LT_TLOCK_HANG, LT_TLOCK_HOLE_D,
                           LT_TLOCK_HOLE_DEPTH, LT_TLOCK_KNOB_D, LT_TLOCK_KNOB_TOP, LT_TLOCK_PIN_D, LT_TLOCK_R, LT_TLOCK_RUN_CLR, LT_TLOCK_THREAD_L,
                           LT_TLOCK_TRAVEL, LT_TOPRING_BOLT_ENGAGE, LT_TOPRING_BOLT_L, LT_TOPRING_OD, LT_TOPRING_SHOULDER_D, LT_WIPER_END_IN, LT_WIPER_HOLDER_H,
                           LT_WIPER_HOLDER_W, LT_WIPER_N, LT_WIPER_SPACING, LT_WIPER_SPACING_OPEN, LT_WIPER_TRIM)
from tbs_drawing import fmt_dia, fmt_in, fmt_mm, fmt_num, fmt_shape, fmt_stock, fmt_tube

FL_BOLTS = f"{LT_STUB_FLANGE_BOLT_N}×M{LT_STUB_FLANGE_BOLT_D}"
LSTUB_BOLTS = f"{LT_LSTUB_BOLT_N}×M{LT_STUB_FLANGE_BOLT_D}"
RING_SCREWS = f"{LT_FRAME_MOUNT_BOLT_TOP}× M{LT_SEAT_BOLT_D}×{LT_TOPRING_BOLT_L}"
COLLAR_SCREWS = f"{LT_FRAME_MOUNT_BOLT_BOT}× M{LT_SEAT_BOLT_D}×{LT_COLLAR_BOLT_L}"
SEAT_SCREW = "ISO 10642 hex-drive flat head, class 10.9 black-oxide (McMaster 91294A family)"
SEAT_CSK = f"Ø{fmt_num(LT_SEAT_BOLT_CLR_D)} thru + 90° csk Ø{fmt_num(LT_SEAT_CSK_D)}, head flush"
STUB_FAB = f"TURNED FROM ONE PIECE — 1045 Ø{LT_STUB_BAR_D} (5in) bar · R{fmt_num(LT_STUB_FILLET_R)} shoulder fillet (< SKF 6215 r1,2 min {fmt_num(LT_BRG_CHAMFER_R)})"
RIM_R, RHS, R = LT_CAP_OD / 2, LT_FRAME_RHS, LT_HOUSING_R

# developed blanks, cut to whole mm (Sheets 2 and 3)
PANEL_DEG = 180 - LT_OPENING_DEG
PW, BW = (round(math.radians(a) * R - 2 * LT_PANEL_INSET) for a in (PANEL_DEG, LT_OPENING_DEG))
RING_PITCH = fmt_mm(round(math.radians(PANEL_DEG) * R / LT_HOUSING_RIVETS_PER_ARC, 1))   # skin → rivet ring, along the arc
EXT_BOT, EXT_TOP, FULL_H = LT_HOUSING_Z_BOT - LT_CAGE_BOT, LT_CAGE_TOP - LT_HOUSING_Z_TOP, LT_CAGE_TOP - LT_CAGE_BOT
SILL_H, HEADER_H, ntw = LT_SILL_H, LT_HEADER_H, LT_BEAM_NOTCH_W
W_SHELL, SHELL_H = round(math.radians(LT_SHELL_ARC) * LT_DRUM_OR), LT_DRUM_HEIGHT
SEAM_X = W_SHELL / 2
SEAM_CLR = round(min(abs(SEAM_X - LT_WIPER_END_IN - k * LT_WIPER_SPACING / LT_SHELL_ARC * W_SHELL) for k in range(1, LT_WIPER_N - 1)), 1)
PLW, PLH = fmt_num(round(LT_HANDLE_STILE_W - 2 * LT_HANDLE_STILE_T, 1)), LT_HANDLE_STILE_PLUG_H
_X, _Y = DRUM_CAGE_X1 - DRUM_CAGE_X0, DRUM_CAGE_YD_R - DRUM_CAGE_YD_L
shs_total = 4 * FULL_H + 4 * (_X - 2 * RHS) + 5 * (_Y - 2 * RHS)

def sheet2():
    return [
        "HOUSING SKIN — FABRICATION  (no welded seam — a slide-together kit)",
        f"Material: {fmt_mm(LT_HOUSING_T)} (3/16in) UV-stabilized HDPE sheet (~7 m²).",
        f"1. Cut 2 arc panels {fmt_num(PW)} × {fmt_mm(FULL_H)} ({PANEL_DEG}° of arc each, less {fmt_mm(round(LT_PANEL_INSET, 1))} per edge); roll to R{fmt_num(R)}. Cut the center axle-beam "
        f"notch ({fmt_mm(ntw)}) in each, top ({fmt_mm(EXT_TOP)}) + bottom ({fmt_mm(EXT_BOT)}) extension band.",
        f"2. Cut 4 band pieces {fmt_num(BW)} × {fmt_num(SILL_H + EXT_BOT)}/{fmt_mm(HEADER_H + EXT_TOP)} (sill + header, ×2 openings): {SILL_H}/{fmt_mm(HEADER_H)} inside the beam inner faces plus the extension to the beam outer faces.",
        "3. Slide each panel edge into an opening H-mullion (4 total), stopping 1mm short of its web; the 4.8mm slot is close on 3/16in sheet, so try an offcut first and ease the edges if it binds. Glue/rivet the sill + header bands "
        "into the H's opposite slot + across the opening. Rivet the panels' top/bottom rows (●) to the rolled "
        f"steel RIVET RING behind the skin (Sheet 9) — drill #30 through skin + ring leg, {2 * LT_HOUSING_RIVET_N} rivets in all.",
        f"4. LIGHT-SEAL each axle-beam notch (4 total): 3/4in 8694K97 EPDM foam (off the drum-end seal roll's {fmt_in(LT_END_SEAL_W)} band) wrapped round the beam, "
        f"{fmt_mm(LT_BEAM_NOTCH_GAP)} gap each side of the {fmt_in(LT_AXLE_BEAM_W)} beam = {LT_BEAM_NOTCH_SEAL_COMP_CUT * 100:.0f}% compression, + a DP8010/silicone bead — static light-tight seal (the notch is otherwise a light leak).",
        "5. Interior face black-pigmented; exterior UV-stabilized — no primer.",
        "FLAT PATTERN · TRUE DEVELOPED SCALE · ALL DIMS IN mm",
    ]


def sheet3():
    return [
        "ROTATING DRUM SHELL — CUT SHEET (flat pattern)",
        f"Shell: {fmt_in(LT_DRUM_T)} HDPE, blank {fmt_num(W_SHELL)} × {fmt_mm(SHELL_H)} — this developed blank is the shop's cutting/rolling template.",
        f"1. The blank is wider than a 48in sheet: cut 2 half-blanks {fmt_num(SEAM_X)} × {fmt_mm(SHELL_H)}, one per 48 × 96in sheet ({fmt_mm(SHELL_H)} along the 96in), and join them flat with an EXTRUSION-WELDED BUTT SEAM at mid-arc ({fmt_mm(SEAM_X)} from each jamb, {fmt_mm(SEAM_CLR)} clear of the brush-holder CLs); dress the bead flush on the OD, then roll to R{LT_DRUM_OR}. The two free edges are the {LT_OPENING_DEG}° opening jambs.",
        f"2. Cap each opening jamb with a riveted Al U-channel {fmt_shape(LT_DRUM_CHAN_W, LT_DRUM_CHAN_LEG, LT_DRUM_CHAN_T)} 6063-T5 ({LT_DRUM_CHAN_N} edges); at BOTH ends saw the INNER leg off flush with the shell bore for {fmt_mm(LT_DRUM_CHAN_COPE)}, so it clears the cap and rim angle (Sheet 14) — {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440) @ {fmt_mm(LT_DRUM_CHAN_RIVET_PITCH)} ({fmt_mm(round(LT_DRUM_CHAN_RIVET_END, 1))} from each end), right through (see DETAIL). Drill the shell's rivet line before rolling; match-drill the channel, flange and filler from it.",
        f"   Assembly: bond the end brush holder to the shell, brush CL {fmt_mm(LT_WIPER_END_IN)} in from the jamb; while the DP8010 is open, lay the filler strip on the bore side, push the channel over the jamb, the flange edge and the strip, and rivet; then set {LT_HOLDER_END_RIVET_N}× 97525A425 per holder through its INNER flange (×), a washer inside, midway between the channel's. DRY-FIT all four parts first, and set one rivet through an offcut of the stack: a tight slot is eased by thinning the strip.",
        f"3. Shell laps {fmt_mm(LT_LAP_H)} over each cap rim → {fmt_num(LT_RIVET_N)}× {fmt_in(LT_RIVET_D)} SS blind rivets/cap + DP8010 bead (see Sheet 4).",
        f"The end caps ({fmt_dia(LT_CAP_OD)} 6061-T6 Al, hub bore + {FL_BOLTS} flange + rim-rivet holes) are drawn on Sheet 6 with the other machined metal parts.",
        f"Running clearance to housing bore ≈ {fmt_mm(LT_RUN_GAP)} (radial) — see Sheet 7.",
        "FLAT PATTERN · TRUE DEVELOPED SCALE · ALL DIMS IN mm",
    ]


def sheet4():
    return [
        "SHELL → CAP LAP-AND-FASTEN JOINT  (both caps)",
        f"1. Rim: {fmt_shape(LT_RIM_LEG, LT_RIM_LEG, LT_RIM_T)} angle ring rolled to R{fmt_num(RIM_R)} — 6061-T6 Al, riveted to both Al caps. Cut a {fmt_mm(LT_RIM_STILE_GAP)} gap (across the heel) opposite the opening: the pull-handle stile stands in it, {fmt_mm(LT_RIM_STILE_CLR)} clear each side. Each ring becomes two {fmt_num(LT_RIM_SEG_DEG)}° segments, rivets spaced evenly on each.",
        f"2. The angle sits UNDER each cap (flat leg against the cap's inner face, lip toward the drum interior); the shell sleeves {fmt_mm(LT_LAP_H)} over the lip and ends FLUSH with the cap's outer face — nothing stands proud of the drum ends. Section shows the top cap; the bottom is mirrored.",
        "3. Apply 3M DP8010 bead to the lap (structural LSE bond + light seal); clamp. Fill the cap edge → shell joint across the stile gap too: there is no lip behind it there.",
        f"4. Drill #30 (Ø{fmt_num(LT_RIVET_HOLE)}), set {fmt_num(LT_RIVET_N)}× {fmt_in(LT_RIVET_D)} SS blind rivets per cap (McMaster 97525A430, grip 0.251–0.312in, low-profile head, ~{fmt_mm(LT_RIVET_PITCH)} pitch), wet in DP8010. The shell + bead + lip stack is {fmt_mm(round(LT_SHELL_STACK, 1))}: clamp the bead to {fmt_mm(math.floor(LT_SHELL_BEAD_MAX * 10) / 10)} or less, or the rivet runs out of grip.",
        "5. DP8010 (wet in the lap + the open mandrel bore) keeps the joint light-tight.",
        f"6. Rim flat leg → cap: {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets, grip 0.376–0.500in (McMaster 97525A440) — the {fmt_mm(LT_CAP_TOP_T + LT_RIM_T)} stack is past the 97525A430 range. Brush-holder flanges → shell (inset): McMaster 97525A425 (grip 0.188–0.250in; {fmt_mm(LT_WIPER_HOLDER_W + LT_DRUM_T + LT_HOLDER_WASHER_T)} stack incl. the 18-8 #4 backup washer inside, 92141A005); the end pair's outer flange rivets through the opening-edge channel, its inner one the same way as the middle pair's (Sheet 3).",
        "SECTION A–A + HOLDER PROFILE 5:2 · CAP PLAN 1:5 · rivet tails schematic · ALL DIMS IN mm",
    ]


def sheet5():
    return [
        "BEARING HUB — SPECIFICATION",
        f"Bearing ×2: SKF 6215-2RS1 — {fmt_dia(LT_BRG_BORE)}×{fmt_dia(LT_BRG_OD)}×{fmt_mm(LT_BRG_W)}, sealed 2RS, C3, −40 to +120°C, 68.9 kN dyn / 49 kN static.",
        f"Caps ×2: {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al. TOP: drum → cap → {FL_BOLTS} → one-piece stub + {fmt_dia(LT_STUB_FLANGE_OD)} flange (nested in the ring bore, {fmt_mm(LT_HUB_RUN_GAP)} short of the bearing) → bearing. BOTTOM: drum → cap → {LSTUB_BOLTS} + {fmt_dia(LT_LSTUB_SPIGOT_D)} spigot → plain {fmt_dia(LT_BRG_BORE)} stub (no flange) → bearing; the lower bearing carries RADIAL load only, and the bottom cap's flex under an operator (~2mm at center for 1kN, {fmt_dia(LT_CAP_OD)}×{fmt_stock(LT_CAP_BOT_T)} 6061, simply supported) is the same with or without a flange.",
        f"Bearing mounts: each SKF 6215 seats in a ring/collar that bolts into a {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel MOUNT PLATE fillet-welded across the {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_FRAME_T)} beam — the ring's {fmt_dia(LT_RING_BOLT_PCD)} bolt circle is far wider than the beam, and the {fmt_in(LT_BRG_PLATE_T)} plate taps directly (no rivet-nuts). Screws: {SEAT_SCREW} — upper ring {RING_SCREWS}, lower collar {COLLAR_SCREWS}; {SEAT_CSK}; {fmt_mm(LT_TOPRING_BOLT_ENGAGE)} (ring) / {fmt_mm(LT_COLLAR_BOLT_ENGAGE)} (collar) of thread in the {fmt_stock(LT_BRG_PLATE_T)} plate, tips inside it. The upper Al ring is hard-anodized (Type III) and assembled with a PTFE barrier compound (Tef-Gel) on its plate face + screws; the lower collar floats. Cap→flange: countersunk bolt in the cap, threading into the TAPPED steel flange (no nut). Full fastening on Sheet 6.",
        f"Axial retention — INNER race: a DIN 471 circlip on the stub shaft each side of each bearing, except the UPPER bearing's beam side, where a {fmt_dia(LT_RETAINER_OD)}×{LT_RETAINER_T} steel END-RETAINER PLATE bolted to the shaft end (M10×25 hex head, 92314A787) clamps the inner-race face, so the hanging load runs through a bolted member, not a lone circlip; it (with its hex head) rises into the mount plate's {fmt_dia(LT_BRG_PLATE_BORE_UP)} center hole, {fmt_mm(LT_RETAINER_CLR)} clear of the fixed beam; the ring keeps only the DIN 472 groove + a land above the bearing. The hole leaves {fmt_mm(round(LT_BRG_PLATE_WELD_L))} of plate→beam fillet weld — far beyond the hanging drum + an operator. OUTER race: the UPPER bearing is LOCATED — the outer race seats on a machined shoulder (bore steps {fmt_dia(LT_BRG_OD)}→{fmt_dia(LT_TOPRING_SHOULDER_D)}, drum side) that carries the hanging load, captured by a DIN 472 retaining ring on the beam side; the LOWER bearing FLOATS (plain {fmt_dia(LT_BRG_OD)} H7 bore, outer race free to slide) so it can't fight thermal growth.",
        f"Shaft seat: the stub shaft seats ONLY in the {fmt_dia(LT_BRG_BORE)} h6 bearing bore — the SKF 6215 IS the 'socket' (off-the-shelf; shaft blueprint on Sheet 6). It TERMINATES just below the beam underside — it does NOT penetrate the beam and needs NO clearance bore; the bearing (in the ring below the beam) carries + locates the drum, and the load goes to the beam through the ring bolts.",
        f"ASSEMBLY SEQUENCE: the ring/collar → mount-plate CSK bolt circle ({fmt_dia(LT_RING_BOLT_PCD)}) sits CLEAR of the {fmt_dia(LT_STUB_FLANGE_OD)} stub flange (turned integral with the stub), so the drum flange passes the bolt heads on assembly. Bolt the ring to the plate FIRST (mount plate + ring + bearing on the beam), THEN insert the drum stub up into the bearing. The {fmt_dia(LT_CAP_OD)} cap (shown broken — it spans well past the bolt circle) then covers the bolts, so servicing them means un-hanging the drum.",
        "This sheet is the hub ASSEMBLY (how the parts stack). Single-part blueprints + bolt patterns: bearing seats + stub-shaft + end cap on SHEET 6; frame members on SHEET 8.",
        "SECTIONS 3:4 · MOUNT-PLATE DETAIL 1:1 · ALL DIMS IN mm",
    ]


def sheet6():
    return [
        "MACHINED COMPONENTS  (end cap + bearing seats + stub-shaft — assembled on Sheet 5)",
        f"Bearing seat bores {fmt_dia(LT_BRG_OD)} H7 for the SKF 6215 OD. Stub shaft {fmt_dia(LT_BRG_BORE)} h6, circlip groove Ø72 × 2.65 (INNER-race retention; McMaster 90154A895, ext, Ø75). LOWER shaft (NO flange — radial load only): plain {fmt_dia(LT_BRG_BORE)} h6 × {fmt_mm(LT_STUB_BOT_L)} 1045, {fmt_dia(LT_LSTUB_SPIGOT_D)} × {fmt_mm(LT_LSTUB_SPIGOT_L)} spigot into the bottom cap, {LSTUB_BOLTS} tapped in its end face on {fmt_dia(LT_LSTUB_PCD)} PCD (ligament {fmt_mm(LT_LSTUB_LIG)}); a groove each side of the bearing (2 clips). UPPER shaft (carries the hang): drum-side groove only — the beam-side clip is REPLACED by a bolted END-RETAINER PLATE ({fmt_dia(LT_RETAINER_OD)} × {LT_RETAINER_T} mild steel, central Ø11 thru for an M10×{LT_RETAINER_SCREW_L} hex-head screw, 92314A787) into an M10 × {fmt_mm(LT_RETAINER_TAP_D)} full-thread hole (Ø{fmt_num(LT_RETAINER_TAP_DRILL)} tap drill) in the beam-side shaft end; its rim clamps the inner-race face, so the hang is on a bolted member, not one circlip. OUTER race — UPPER ring LOCATED: the bore steps {fmt_dia(LT_BRG_OD)}→{fmt_dia(LT_TOPRING_SHOULDER_D)} to form a ~4mm-high shoulder (drum end, outer-race abutment) + a retaining-ring groove Ø134 × 4.15 (beam end; McMaster 98455A170, int, Ø130). LOWER collar: plain {fmt_dia(LT_BRG_OD)} H7 bore, FLOATING (outer race free to slide — the upper bearing is the located one).",
        f"FASTENING — cap → flange: M8 countersunk bolt in the cap (Ø9 clearance) threading into the TAPPED stub-shaft flange on the {fmt_dia(LT_STUB_FLANGE_PCD)} PCD — the flange is a machined steel part, so it is tapped directly (no nut; bolt ends flush in the flange). Ring + collar → MOUNT PLATE: {SEAT_SCREW} — ring {RING_SCREWS}, collar {COLLAR_SCREWS} ({SEAT_CSK}; {fmt_mm(LT_TOPRING_BOLT_ENGAGE)} / {fmt_mm(LT_COLLAR_BOLT_ENGAGE)} of thread in the {fmt_stock(LT_BRG_PLATE_T)} plate, tips inside it) — tapped into the {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel plate that is fillet-welded across the {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_FRAME_T)} beam (steel↔steel — part of the cage weldment); the {fmt_in(LT_BRG_PLATE_T)} plate is thick enough to tap directly, so no rivet-nuts, and the wide plate catches the {fmt_dia(LT_RING_BOLT_PCD)} bolt circle the {fmt_stock(LT_AXLE_BEAM_W)} beam cannot.",
        f"UPPER RING FINISH: HARD-ANODIZE the 6061 ring all over, MIL-A-8625 Type III (~50µm). The coating grows ~25µm per surface, so machine the {fmt_dia(LT_BRG_OD)} H7 bore, the {fmt_dia(LT_TOPRING_SHOULDER_D)} shoulder and the DIN 472 groove +0.05mm on Ø before anodizing so the fits hold after coating. Assemble with Tef-Gel (or an equivalent PTFE barrier compound) on the ring↔plate face and on the {LT_FRAME_MOUNT_BOLT_TOP} screws — the anodize + compound keep the Al ring off the steel plate and bearing (no pad, no geometry change).",
        "Sections show the fasteners in place; face views show the bare holes · RINGS 1:2 · STUBS 3:4 · CAPS 1:7 · CIRCLIP 5:2 · ALL DIMS IN mm",
    ]


def sheet7():
    return [
        "SEALS & LIGHT-PATH",
        "Amber rays = the light path — daylight enters an aligned opening and is stopped by the drum's opaque wall before it can reach the far opening; at mid-rotation both openings are blocked at entry.",
        f"Running-gap wiper: {LT_WIPER_N}× vertical McMaster 74405T126 strip brushes (5/16\" backing, 0.010\" BLACK nylon, {fmt_mm(LT_WIPER_TRIM)} trim) slid into 8813T426 center-channel Al holders bonded + FLANGE-RIVETED to the rotating drum OD at {LT_WIPER_SPACING:.1f}° spacing, the end pair with their flanges inside the opening-edge channels ({fmt_in(LT_RIVET_D)} blind rivets: McMaster 97525A425 @ {LT_HOLDER_RIVET_STEP:.1f}mm, one row through EACH flange of the 2 middle holders; on the end pair 97525A440 @ {fmt_mm(LT_DRUM_CHAN_RIVET_PITCH)} through the channel and the outer flange, 97525A425 @ {fmt_mm(LT_DRUM_CHAN_RIVET_PITCH)} through the inner one, Sheet 3); the {fmt_mm(LT_WIPER_HOLDER_H)} holder clears the bore by {fmt_mm(LT_RUN_GAP - LT_WIPER_HOLDER_H)} and the bristles lay over onto it across the {fmt_mm(LT_RUN_GAP)} gap. 8 ft stock → each line is ONE continuous piece, stopping short of the end-seal bands.",
        f"Strip count: {LT_WIPER_SPACING:.1f}° spacing on the drum wall and {LT_WIPER_SPACING_OPEN:.0f}° across the drum opening, both ≤ the {int(round(180 - LT_OPENING_DEG))}° housing material arc, so ≥1 strip always sits in each arc between the openings at every rotation → the annular gap can never carry light EXT↔INT.",
        f"Top + bottom ends: a {fmt_in(LT_END_SEAL_T)} black EPDM foam RING at each end — the two {int(round(180 - LT_OPENING_DEG))}° arcs on the fixed housing bore + a {LT_OPENING_DEG}° arc across each opening on the sill / header band — compressed by the drum OD, closes the running gap so a ray can't bypass the brushes over the top/bottom — SEE SHEET 12. The brushes seal the gap circumferentially; the foam rings seal its ends.",
        f"End spaces (above the top cap, below the bottom cap): the ring shuts them off both housing openings, so each reaches only the drum bore, round the cap edge where the drum opening passes ({fmt_mm(LT_END_SEAL_R - LT_END_SEAL_T - LT_CAP_OD / 2)} clear of the free foam face) — and the bore faces at most one opening. No EXT↔INT path runs through them at any rotation.",
        f"Light-tight by geometry: each opening {LT_OPENING_DEG}° (<90°); the drum's {LT_SHELL_ARC}° wall bridges the two 180°-apart housing openings at every rotation. Interior flat-black; residual scatter killed at the matte wall. ALL DIMS IN mm.",
    ]


def sheet8():
    return [
        "SUPPORT FRAME — INTEGRATED STEEL WELDED BOX CAGE (part of the swing-panel weldment)",
        f"Box: {fmt_tube(RHS, RHS, LT_FRAME_T)} steel RHS — 4 corner posts + perimeter rails (welded). No jamb posts: the two HDPE arc panels slide into 4 Al H-mullions at the opening edges (below).",
        f"Axle beams: top {fmt_tube(LT_AXLE_BEAM_W, LT_AXLE_BEAM_H, LT_AXLE_BEAM_T)} steel SHS (= the perimeter section), bottom {fmt_tube(LT_AXLE_BEAM_W, LT_BBEAM_H, LT_AXLE_BEAM_T)} (shallower: the lower bearing floats, and it holds the cage clear of the walkway floor-leg posts) — the {fmt_mm(LT_AXLE_BEAM_SPAN)} span is barely stressed, δ≈0.3mm under the hung drum, span Yd ({fmt_mm(LT_AXLE_BEAM_SPAN)}) at the drum axis; carry the SKF 6215 at midspan (drum hangs from the top beam).",
        f"Bearing mount plate: {fmt_dia(LT_BRG_PLATE_OD)} × {fmt_stock(LT_BRG_PLATE_T)} steel disc welded across each beam — the ring/collar bolt to THIS, not the beam wall (their {fmt_dia(LT_RING_BOLT_PCD)} bolt circle is far wider than the {fmt_stock(LT_AXLE_BEAM_W)} beam). Seats: upper hard-anodized 6061-T6 Al ring ({fmt_dia(LT_TOPRING_OD)}, {RING_SCREWS}); lower steel collar ({fmt_dia(LT_COLLAR_OD)}, {COLLAR_SCREWS}) — flat heads, Sheet 6.",
        f"Housing = TWO 100° HDPE arc panels (no welded seam) that slide into {LT_HBAR_N}× Al H-mullions (Eagle SGN-113 H-divider) at the opening edges + sill/header band pieces; the panels' top/bottom rows blind-rivet to a rolled steel RIVET RING welded to the beams (Sheet 9). The H-mullion ends bolt (M{LT_HBAR_END_BOLT} via L-clip) to {LT_TIE_N} short 1×1×1/8in Al angle MULLION TIES (plan) that blind-rivet to the near + far cage rails: on top of the bottom rails, under the top ones — Sheet 9 Detail C. Drum rotates free inside.",
        "The cage is welded into the panel top/bottom rails → one structure, swings together. Panel frame owned by the hinged-panel report.",
        f"WELDS (solid black triangles; red in Detail L): {fmt_mm(LT_FRAME_WELD)} fillet weld all-round at every member junction — each corner post to the top/bottom axle beams + perimeter rails, and the axle beam ends to the rails (typ., both views).",
        "ALL DIMS IN mm · everything drawn to scale",
    ]


def sheet8b():
    return [
        "DETAIL L — DRUM LOCK — engaged for every panel swing (the transport move and the overnight close-up)",
        "INSIDE: lifting the knob draws the pin up against the spring; twisting it rests it in its notch (RUN). Twisted back, the spring drives the pin down into the block (LOCKED). The maker's drawing gives the outline, pin, thread and travel only; the inside is drawn as a typical spring plunger.",
        f"The plunger is tapped through the BOTTOM cap at R{fmt_mm(LT_TLOCK_R)}, 90° off the opening centerline (Sheet 6), so it sits over a block at EXIT (opening → walkway, the lock pose for every swing) and at ENTER. Pin {fmt_dia(LT_TLOCK_PIN_D)}, {fmt_mm(LT_TLOCK_TRAVEL)} travel, split {fmt_mm(LT_TLOCK_RUN_CLR)} running clearance + {fmt_mm(LT_TLOCK_ENGAGE)} engagement; {fmt_dia(LT_TLOCK_KNOB_D)} knob, {fmt_mm(LT_TLOCK_KNOB_TOP)} above the drum floor in the rest notch ({fmt_mm(LT_TLOCK_KNOB_TOP - LT_TLOCK_TRAVEL)} locked).",
        f"FIT-UP: weld both blocks undrilled → drill the cap Ø14.5 (M16×1.5 tap drill) → set the drum at EXIT and transfer-drill {fmt_dia(LT_TLOCK_HOLE_D)} × {fmt_mm(LT_TLOCK_HOLE_DEPTH)} into the near block through a Ø14.5/{fmt_dia(LT_TLOCK_HOLE_D)} drill bushing; turn 180° and drill the far block → tap the cap → screw the plunger in until its collar seats on the cap top, bedded in DP8010 (the {fmt_mm(LT_TLOCK_THREAD_L)} thread hangs {fmt_mm(LT_TLOCK_HANG)} below the cap).",
        "LOAD: design 122 N·m (3 × the swing-stop case) → ~380 N on the pin — ~8 MPa shear, ~10 MPa bearing in the block. The pin slides along Z in its hole, so it adds no axial load to the hub.",
        "LIGHT: the sealed body is the only penetration; the space under the cap reaches only the drum bore (round the cap edge — the foam end-seal ring shuts it off both openings, Sheet 7), so the hole opens no new path.",
    ]


def sheet9():
    return [
        "HOUSING → FRAME ATTACHMENT  (fixed outer skin — does NOT rotate)",
        f"1. The skin extends to the beam OUTER faces; its top + bottom rows BLIND-RIVET to a rolled steel RIVET RING behind it (SECTION A-A): {fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_LEG)}×{fmt_in(LT_HOUSING_RING_T)} A36 angle rolled leg-in, heel R{fmt_num(LT_HOUSING_RING_R)} on the bore, {LT_HOUSING_RING_N} segments of {LT_HOUSING_RING_ARC:.1f}° (one per 100° arc per end). Top segments hang under the top beam, bottom ones sit on the bottom beam; each is welded to its beam at mid-arc ({fmt_mm(LT_HOUSING_RING_WELD)} fillet). The beams meet the skin only at the notches, so the ring is what the rivets grip. 97525A435 Ø1/8\" 18-8 SS, {fmt_mm(LT_HOUSING_T)} HDPE + {fmt_mm(LT_HOUSING_RING_T)} leg; set from outside.",
        f"2. The two central axle beams PASS THROUGH the wall at 90° + 270° (beam half-span {fmt_num(LT_AXLE_BEAM_SPAN / 2)} > housing R{int(DRUM_D // 2)}), so each extension band is NOTCHED around the beam (≈{fmt_mm(round(2 * LT_BEAM_NOTCH_DEG / 360 * 2 * math.pi * LT_HOUSING_R))} — see Sheet 2). A closed-cell EPDM foam LIGHT-SEAL wraps the beam at each of the 4 notches + a DP8010/silicone bead — a STATIC light-tight seal (beam + housing both fixed). WITHOUT it the notch is a light leak.",
        f"3. Drill #30 (Ø{fmt_num(LT_RIVET_HOLE)}) through skin + ring leg, {LT_HOUSING_RIVET_N}× {fmt_in(LT_RIVET_D)} SS blind rivets per edge ({LT_HOUSING_RIVETS_PER_ARC} per arc at an even pitch, half a pitch in from each H-mullion — all on the ring and clear of the beam weld; Sheet 2); light-tightness is carried by the drum + running-gap wipers (the skin edge is a structural fix, not a light seal).",
        f"4. NO WELDED SEAM — the housing is TWO 100° arc panels that SLIDE into {LT_HBAR_N} opening-edge Al H-MULLIONS (DETAIL B; Eagle SGN-113 H-divider). One slot takes the arc-panel edge (full height); the sill/header BAND pieces (glued/riveted) take the opposite slot at top + bottom. Riveted thru the flange + HDPE @ ~{fmt_mm(LT_HBAR_RIVET_PITCH)} — {fmt_in(LT_RIVET_D)} 18-8 SS blind, McMaster 97525A430 (grip 0.251–0.312in; flange + panel + flange {fmt_mm(round(LT_HBAR_STACK, 1))}).",
        f"5. The 4 H-mullions run full height and each end is tied to the near or far cage rail by a short MULLION TIE (DETAIL C): {LT_TIE_N} off, {fmt_mm(round(LT_TIE_L))} (short point {fmt_mm(round(LT_TIE_L_SHORT))}) of 1×1×1/8in 6061-T6 angle, inner end mitered {LT_OPENING_DEG // 2}° off square to stand {fmt_mm(LT_TIE_MITER_CLR)} off the mullion. Flat leg on TOP of the bottom rails and UNDER the top rails, upstand away from the drum. L-CLIP: {fmt_mm(LT_HBAR_CLIP_L)} of the same angle on the mullion's OUTER flange, {LT_HBAR_CLIP_RIVETS}× {fmt_in(LT_RIVET_D)} 18-8 SS blind rivets right through clip + mullion + panel / band ({fmt_mm(round(LT_CLIP_STACK, 1))}, McMaster 97525A440), one each side of the web; 1× M{LT_HBAR_END_BOLT}×20 (91280A083), a washer each side and a nyloc nut join it to the tie. Tie rivets hold a 100 lbf push at mid-height of the opening edge at SF {LT_TIE_RIVET_SF:.1f}, the skin's own help ignored.",
        f"6. MID-HEIGHT STIFFENER (optional — field-confirm): each ~{fmt_mm(LT_HOUSING_Z_TOP - LT_HOUSING_Z_BOT)}-tall 100° arc panel is edge-supported only (its two H-mullions + the rivet rings). If the built panel reads floppy, add a mid-height Al angle ring (arc'd to R{int(DRUM_D // 2)}, blind-riveted across the panel, ends on the X-near/far frame rails). Not currently fitted.",
        "SECTION A–A 5:2 · DETAIL B 5:2 · DETAIL C 3:2 · HOUSING PLAN 1:6 · rivet tails schematic · ALL DIMS IN mm",
    ]


def sheet10():
    return [
        "COMBINED TOP-END ASSEMBLY  (drawn to scale — see 100mm bar)",
        "The rotating drum (cap + shell on the stub shaft) hangs from the central bearing and turns inside the fixed housing; the two never touch — a brush-sealed running gap separates them (4× vertical 74405T126 strip brushes on the drum OD, Sheets 4 & 7).",
        "INNER joint (rotating), DETAIL A: drum shell laps the cap rim-angle — SS blind rivets + DP8010; full detail on Sheet 4.",
        "OUTER joint (fixed), DETAIL B: the housing skin blind-rivets to a rolled steel RIVET RING welded under the axle beam (the beam itself meets the skin only at the notch); full detail on Sheet 9.",
        "The two joints sit at different heights (drum joint at the cap, housing joint at the rivet ring under the beam) and on opposite walls of the running gap, so the rotating rivets always clear the fixed ones.",
        f"Drum + housing continue below the break lines to the floor (drum {fmt_mm(DRUM_H_LT - LT_DRUM_Z_BOT)}, bottom-cap underside → cap top; housing skin {fmt_mm(LT_CAGE_TOP - LT_CAGE_BOT)}, beam outer face to outer face). Bottom end mirrors this, with the lower bearing in a welded steel floor collar (Sheet 5). ALL DIMS IN mm.",
    ]


def sheet11():
    return [
        "PULL-HANDLE MOUNT  (interior face only — no fastener pierces the drum wall / no light leak)",
        f"1. Stile: {fmt_tube(LT_HANDLE_STILE_W, LT_HANDLE_STILE_W, LT_HANDLE_STILE_T)} mild-steel RHS (primed + flat black), spans + fastens between the two {fmt_stock(LT_CAP_TOP_T)} 6061-T6 Al caps (top + bottom ends identical).",
        f"2. Each open RHS end takes a SOLID STEEL PLUG (~{PLW}×{PLW}×{PLH}), TAPPED, locked in the tube by 2× M6×8 flat-tip set screws (18-8, film pack) through the wall into Ø5 spots — anti-rotation; the open section gets a solid fastening body.",
        f"3. A single M10×{LT_STILE_SCREW_L} COUNTERSUNK screw (the F2 SKU, 91294A337) is driven from the cap's OUTSIDE face (wrench-accessible), THROUGH the cap into the plug, BLIND-tapped {LT_STILE_TAP_DEPTH}mm so a solid floor stays under the thread — sealed with DP8010 for light-tightness. Pull load path: handle → tube → set screws → plug → cap bolt → cap (lands in the structural cap, not the thin HDPE wall).",
        f"4. Off-the-shelf pull handle McMaster 1871A65 (Ø0.5\" bent rod, {fmt_stock(HP_PULL_HANDLE_L)} long, {fmt_stock(HP_PULL_HANDLE_STANDOFF)} high) screws on through its two flat end tabs — 4× M6 × {fmt_mm(HP_PULL_HANDLE_SCREW_L)} hex screws, 18-8 (the spray/electrical pack; 2 per tab, 1.00in apart) into M6 twist-resistant RIVET-NUTS (0.7–4.2mm grip, {fmt_dia(HP_RIVNUT_DRILL_D)} drill) set in the hollow RHS wall (View B). No welds anywhere.",
    ]


def sheet12():
    return [
        "TOP-END SEAL DETAIL  (enlarged from Sheet 7)",
        f"Top + bottom ends of the running gap: a {fmt_in(LT_END_SEAL_T)} black EPDM foam band — McMaster 8694K97 (the panel's strip) slit to {fmt_in(LT_END_SEAL_W)} wide — PSA-bonded to the FIXED bore at the drum's top and bottom as a continuous RING (each end: the two 100° housing arcs + an 80° arc across each opening on the sill / header band — 8 arcs in all, from {LT_END_SEAL_STRIPS} × 25 ft roll) + a silicone bead along its edges. The ring also shuts the spaces beyond the caps off both openings (Sheet 7, panel C). The rotating drum OD compresses it ~{100 * (LT_END_SEAL_T - LT_RUN_GAP) / LT_END_SEAL_T:.0f}% as it turns, closing the gap so a ray can't bypass the brushes over the top or under the bottom.",
        f"The {LT_WIPER_N}× strip brushes stop short of the foam bands; their radial section (8813T426 holder on the drum OD) is the HOLDER PROFILE inset on Sheet 4 — not duplicated here.",
        f"DRAWN TO SCALE — the {fmt_mm(LT_RUN_GAP)} running gap is shown at its true size. See Sheet 4 for the holder profile and Sheet 7 for the rotation/light-path plans A–C.",
    ]


def sheet13():
    return [
        "CUT-LIST NOTES:",
        f"1. Cage section {fmt_tube(RHS, RHS, LT_AXLE_BEAM_T)} SHS stock. Square cuts ±0.5mm; posts full height, rails butt between "
        f"the posts, axle beams butt between the X rails; weld every junction all round (Sheet 8). 2×2 SHS total ≈ {shs_total / 1000:.1f} m.",
        f"2. Rivet-ring arc is measured on the heel (R{fmt_num(LT_HOUSING_RING_R)}); roll long and trim each segment to {LT_HOUSING_RING_ARC:.1f}° — "
        f"the ring ends stop {fmt_mm(LT_HOUSING_RING_END_CLR)} clear of the H-mullion flanges (Sheet 9).",
        "3. H-mullions, ties and L-clips (Sheet 14): drill the M8 end bolts and the 1/8in rivet lines at assembly, matched to "
        f"the arc panels (rivet pitch {RING_PITCH} along each arc, Sheets 2 + 9).",
        "4. HDPE skins and the drum shell are cut from Sheets 2 and 3; the caps and stubs are machined to Sheet 6.",
    ]


def sheet14():
    return [
        "MULLION TIES · L-CLIPS · CHANNEL · FILLER",
        f"7. Ties: cut {LT_TIE_N} from one 8 ft stick with the {LT_TIE_N} clips; miter one end {LT_OPENING_DEG // 2}° off square. Clamp each tie to its rail {fmt_mm(LT_TIE_MITER_CLR)} off the mullion and drill the rail through it.",
        "8. Clips: drill the M8 hole, clamp the clip to the mullion under (top end: over) the tie, then drill the mullion and the panel or band through its two rivet holes.",
        f"9. Channel, {fmt_mm(LT_DRUM_HEIGHT)}: saw the inner leg off flush with the shell bore for {fmt_mm(LT_DRUM_CHAN_COPE)} at both ends; the outer leg and the {fmt_mm(round(LT_DRUM_CHAN_R_OUT - LT_DRUM_OR + LT_DRUM_T, 1))} of web beside it stay full length. Filler strip: {fmt_mm(round(LT_DRUM_FILL_L, 1))}, between the two cuts. Match-drill both from the shell (Sheet 3): the sizes here are where the holes should fall.",
    ]
