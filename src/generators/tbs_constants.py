# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
tbs_constants.py — Single source of truth for TBS-001 geometry and equipment.

All generator scripts should import from this module:
    from tbs_constants import *

Redesign basis (2026-04-23 rev 2):
  Black-water drums (2× 55-gal) relocated from right end zone to left end zone
  (Y-stacked behind evap cooler).  IBC column right-justified to X=4674–5893mm.
  Film plane widens from 2920mm to 3549mm (X=1100–4649mm).
  Pinhole recenterd to X=2874mm.  Max swing decreases from 36.5° to 31.4°
  (same Y travel over wider 3549mm rail span).

Redesign basis (2026-04-23 rev 3):
  Evap cooler relocated to pinhole wall face (Yd=0) at X=930–1530mm — always
  shadow-free at Yd=0 regardless of X position.
  Drums repositioned to X=20–600mm, Yd=25–605mm (near cargo door end wall,
  Yd range entirely below light trap drum's Yd=806–1556mm band — no X-clearance
  conflict).  Zone left boundary moves from X=1100mm to X=625mm.
  Film plane widens from 3549mm to 4024mm (X=625–4649mm).
  Pinhole recenterd to X=2637mm.  Max swing decreases from 31.4° to 28.3°
  (wider rail span over same Y travel).

Redesign basis (2026-05-03 rev 4):
  Hinged panel redesigned as stepped profile: 40mm corners (18mm ply + 4mm
  steel plate + 18mm ply) flanking 120mm center zone (unchanged RHS frame
  construction housing the light trap drum).  Step transitions at Yd=756mm
  and Yd=1606mm (drum 750mm + 50mm clearance each side).
  Panel + drum SWING ~56° about the Ø89 pivot post for transport (rev10,
  supersedes the HGR20 slide) so the assembly clears the container exterior face,
  allowing standard ISO cargo doors to close. Fixed door frame with EPDM seal at X=0.

Redesign basis (2026-05-06 rev 5):
  Waste drums (2x 55-gal) eliminated.  Replaced by a 4th IBC (waste, 630L)
  in the right end zone.  4 IBCs in 2x2 stack: Blue #1 + Blue #2 on top
  (gravity feeds spray bar), Brown + Waste on bottom (receives by gravity).
  All V-groove dolly tracks, bridge sections, and drum slide mechanisms removed.
  Processing tray (304 SS, 50mm rim) permanently installed in optical zone
  with built-in 1:200 pitch (HDPE shim strips) and sump pickup.  No track/tray conflict.
  IBCs loaded empty via cargo doors; filled/drained remotely through 2" NPT
  bulkhead fittings in the far end wall (X=C_LEN face).
  Left end zone freed up (light trap drum remains in hinge panel).

Redesign basis (2026-05-06 rev 6):
  Film plane extended left from X=625mm to X=150mm (30mm clearance from panel
  center inner face at X=120mm).  Pinhole recentered on wider active plane.
  Width increases from 4024mm to 4499mm (+11.8%).  Active area from 9.61 m²
  to 10.74 m² (103→116 sqft).  Max swing decreases from 28.3° to 25.7°
  (wider rail span, same Y travel).  Left end zone shrinks to X=0–150mm.

Redesign basis (2026-05-20 rev 7 — walkway reorg):
  Near walkway (pinhole wall side) made usable by relocating wall-mounted
  equipment that blocked passage.  Evaporative cooler moved external with
  200mm duct penetration at X=1000, Z=1900.  EP raised to Z=1600–2200.
  Batteries switched to 120mm slim-profile depth.  Pump manifold
  (P-01/P-02/P-04), ACC-01, and 3× filter housings relocated from pinhole
  wall to equipment panel in IBC plumbing corridor (270mm gap between
  near/far IBC columns, Yd=1046–1316).  Panel: 18mm exterior ply, 780×1110mm
  at X=4800.  Near walkway widened to 500mm at X=1600–2310.  Corner
  triangle at right walkway/IBC junction.  Tray sump relocated to X=4550,
  Yd=80 (slope to IBC corner).  Filter housings reverted to 3× separate
  4.5"×10" Big Blue (combo unit Purcooflow WHF2045B302 does not fit corridor).

Redesign basis (2026-07-17 — film-plane top rail lowered):
  FP_H 2138→2094 — the film-plane top rail dropped 44mm (via new RAIL_OFF_TOP=144,
  split out of the overloaded RAIL_OFF=100) to win +25mm ceiling clearance for the
  top carriage/fittings.  Active image plane 4499×2138→4499×2094; area 104→101 sqft
  (9.62→9.42 m²).  Cascades IMAGE_AREA_SQFT, CLAMP_N_VERT (15→14) → clip count → parts/
  costing, XSLIDE_Z_TRAVEL (250→245), BRACE_Z_TOP (2288→2244), and chem/muslin consumables.

Redesign basis (2026-08-11 — film-plane LEFT edge pulled inboard of the pivot hub):
  FP_X_L 150→260 — the left film-plane corner (rail + carriage + frame) is relocated INBOARD of the
  swing-pivot HUB so the backing-side carriage clears it (the hub can't be relieved — strength — and the
  rail can't pass through it). Sized to the hub's r60 bearing (reaches X235), not just the Ø89 post edge
  (X219.5). Also PINNED PIVOT_X at 175 (it had derived from RAIL_X_L, so the post chased the rail inboard —
  why 244 didn't clear). Chosen over the outboard move (which re-buried the corner in the light-trap
  congestion). Costs ~110mm image width (2.4%): FP_W 4499→4389, active area 101→99 sqft. The plane is now
  asymmetric, so the CENTERED pinhole follows: PH_X 2399→2454 (+55mm). Cascades FP_W, PH_X, IMAGE_AREA_SQFT,
  RAIL_X_L, every film-plane 2D sheet + the 8 SketchUp models, and the pinhole-wall light-cone. NB: the
  removable-rail lift-out STAYS — the inboard move clears the pivot region, but the panel's long swing arc
  still sweeps the rail in the near/removable zone (Yd ~1950-2066), so that section must still lift out.
"""

import math
import os

from coil_path import coil_path, path_length

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.normpath(os.path.join(_THIS_DIR, "..", ".."))

# ── Container interior ────────────────────────────────────────────────────────
C_LEN  = 5893   # interior length, long axis X (mm)
C_WID  = 2362   # interior width = focal length = optical depth Y (mm)
C_HGT  = 2388   # interior height Z (mm)

# ── Film plane ────────────────────────────────────────────────────────────────
FP_H     = 2094   # film plane height (mm)          [film-plane-redesign: 2388→2138 — active height with the low-profile acetal-skate corner (BUILD 140→110); 2138→2094 — top edge lowered 44mm for +25mm ceiling clearance (top rail dropped via RAIL_OFF_TOP); ~C_HGT − RAIL_OFF_TOP(144) − RAIL_OFF_BOT(walkway)]
FP_X_L   = 260    # film plane left edge X (mm)     [2026-08-11: 150→260 — left corner pulled inboard clear of the FIXED pivot HUB (r60 bearing reaches X235, not just the Ø89 post); PIVOT_X pinned so the post no longer follows. crops ~110mm image, re-centers PH_X. rev6: was 625]
FP_X_R   = 4649   # film plane right edge X (mm)    [was 4019 → wider right zone]
FP_W     = FP_X_R - FP_X_L   # = 4389mm          [rev6: was 4024]
FP_Y     = 2262   # nominal depth from pinhole wall (mm)  [unchanged]
FP_Y_MIN = 100    # minimum carriage depth (mm)     [unchanged]

# ── Film-plane frame section + muslin (the muslin's magnetic mount is defined with the muslin cut, below) ──
FP_ANGLE_LEG  = 50.8   # angle leg size (mm) — 2" = 50.8mm
FP_ANGLE_T    = 3.175  # angle thickness (mm) — 1/8" = 3.175mm
DIBOND_T      = 3      # ACM (Dibond) backing sheet thickness (mm) — 3mm black ACM (Central Coast / TAP)
MUSLIN_T      = 0.5    # muslin fabric thickness (mm, approx)
# Pre-cut muslin is CUT TO FIT THE PROCESSING TRAY (it is washed flat in the tray), so it is NARROWER
# than the film-plane ACM+frame: MUSLIN_CUT_W/H (defined with the tray, below).  It mounts on the ACM
# INSIDE the frame (~70mm/side proud of the muslin edge) and is held on the ACM face by the magnetic
# mount (MAG_*, below) — NOT captured in the frame's L-channel.  Muslin < tray < film-plane (ACM+frame).
# Loading: the beam parks at the near/pinhole-wall end, the muslin is fed through the far drop-slot and
# pulled across to the beam, then the beam rolls back over the laid muslin to wash (see the tray report).

# ── Pinhole — centered on the IMAGE (PH_X / PH_H are defined with the image edges, below) ──
# PH_F / PH_D / PH_FNO are derived from the disc-holder stack below (the pinhole sits inboard of the wall).

# (The standard Ø600 pinhole wall frame + interchangeable pinhole/lens plate — PLATE_OD/PLATE_THK/
# WALL_FRAME_T/PINHOLE_DISC_* — is retired: the Ø80-carrier PINHOLE DISC HOLDER (PDH_* above) now
# does both the pinhole and the large-format lens, mounting to its own wall-frame adapter.)

# ── Film plane rails ──────────────────────────────────────────────────────────
RAIL_X_L  = FP_X_L   # left rail X  (mm)   [rev6: 150mm; was 625]
RAIL_X_R  = FP_X_R   # right rail X (mm)   [was 4019 → now 4649]
RAIL_SPAN = RAIL_X_R - RAIL_X_L   # = 4389mm  [rev6: was 4024]
RAIL_LEN  = 2200      # rail length  (mm)   [unchanged — same Y travel]
RAIL_OFF  = 100       # generic ceiling/floor offset (mm) — floor-standing equipment, drum, schematic rails  [unchanged]
RAIL_OFF_TOP = 144    # film-plane TOP rail ceiling offset (mm) — dropped 44mm from RAIL_OFF(100) to win +25mm ceiling clearance for the top carriage/fittings; drives BRACE_Z_TOP + every film-plane top-rail model site
RAIL_OFF_BOT = 160    # floor (BOTTOM) offset (mm) = WALKWAY_H 140 + 20mm so the film-plane bottom
                      # edge clears the raised Z140 walkway by 20mm as it travels in Yd (was 150 for the
                      # Z130 deck). Costs ~60mm of muslin height (~2.5% of the captured image).

# ── Film-plane RAIL Z-layout (web-vertical 3×1.5 6061 Al U-channel) — SINGLE SOURCE ─────────────
# The corner rework (2026-08, branch corner-eng-design) stood BOTH rails WEB-VERTICAL and OFFSET them
# ABOVE the film edges: the rigid plane HANGS from the rails — its bottom corner rides a BUILD_BOT
# weight-carriage stack BELOW the bottom rail; its top corner rides a GUIDE_GAP follower just below the
# top guide rail. Every 3D model that draws the corner rails (overview / walkway / lighttrap / water /
# construction, plus the film-plane-mechanism detail) reads these so the rail Z can't drift between
# them. Supersedes the old FLUSH rail-at-film-edge convention (C_HGT − RAIL_OFF_TOP for the top,
# a bare RAIL_OFF_BOT for the bottom) in the 3D models.  (2D sheets still use BRACE_Z_* — see TODO.)
FP_RAIL_WEB       = 76   # U-channel web depth, stood vertical (Z) — 3×1.5 section
FP_RAIL_FLANGE    = 38   # U-channel flange (X), opens toward the film
FP_RAIL_WALL_T    = 5.08 # U-channel LEG (flange) thickness (mm) = 0.2" — Grainger 795M51 3×1.5 6061-T6 Aluminum Association channel (parts.py fp-u-channel)
FP_RAIL_WEB_T     = 3.30 # U-channel BASE (web) thickness (mm) = 0.13" — 795M51 catalog: legs 0.2in, base 0.13in
FP_RAIL_STOCK_LEN = 2438 # purchased rail stock length (mm) = 8 ft — one uncut stick spans the C_WID(2362) wall-to-wall rail; RAIL_LEN(2200) = skate TRAVEL, not the cut
FP_RAIL_BUILD_BOT = 110  # film BOTTOM edge → bottom-rail web-centre (weight-carriage stack)
FP_RAIL_GUIDE_GAP = 10   # film TOP edge → just under the top guide-rail web (follower gap)
FP_RAIL_CEIL_CLR  = 50   # top-rail web-top → ceiling clearance
FP_RAIL_ZC_BOT = RAIL_OFF_BOT + FP_RAIL_BUILD_BOT                     # 270  — bottom rail WEB-centre Z
FP_RAIL_ZC_TOP = C_HGT - FP_RAIL_WEB // 2 - FP_RAIL_CEIL_CLR          # 2300 — top rail WEB-centre Z
FP_FILM_TOP    = FP_RAIL_ZC_TOP - FP_RAIL_WEB // 2 - FP_RAIL_GUIDE_GAP # 2252 — film TOP edge Z (bottom = RAIL_OFF_BOT)

# ── Movement ranges (OPTION A: fixed-size rigid plane on floating-corner slides) ──
# rev7 / Option A (2026-06-06): the film plane is a FIXED-SIZE rigid rectangle that
# rotates RIGIDLY about its centre — it no longer stretches/twists. Each corner's
# depth carriage gains a 2-axis X-Z cross-slide + rod-end that absorbs the rigid-
# rotation arc travel. The earlier ±42°/±25.7° figures were the *stretching*
# mechanism's stops; a rigid plane's limits are different:
#   tilt  — rails allow ~65° (asin(1081/(FP_H/2))); capped at 40° by cross-slide Z.
#   swing — rail-depth limited to asin(1081/(FP_W/2)) ≈ 28.7°; set to 28°.
#   combined tilt+swing is limited (the old C7 compound twist is DROPPED — a rigid
#   plane cannot form a ruled surface, and its corners would sweep ~3.4m of depth).
# (1081 = half the rail travel about the mid-rail centre: (FP_Y - FP_Y_MIN)/2.)
MAX_TILT_DEG  = 40.0   # design max single-axis tilt (cross-slide-Z limited)
MAX_SWING_DEG = 28.0   # design max single-axis swing (≈ rail-depth limit 28.7°)

# Cross-slide strokes that absorb the rigid-rotation arc travel at the corners (Option A).
# The Z-slide travel SETS the max tilt (see MAX_TILT_DEG) — dimensioned in FPM sheets 3/8/9.
XSLIDE_Z_TRAVEL = round((FP_H / 2) * (1 - math.cos(math.radians(MAX_TILT_DEG))))   # ≈ 245mm (tilt foreshortening at MAX_TILT, FP_H 2094)
XSLIDE_X_TRAVEL = round((FP_W / 2) * (1 - math.cos(math.radians(MAX_SWING_DEG))))  # ≈ 257mm (swing foreshortening at MAX_SWING, FP_W 4389)
XSLIDE_STROKE   = 300   # specified linear cross-slide travel per axis (mm) — covers both Z/X foreshortening with margin

# ── Film-plane CORNER mechanism — bolt-level firm dims (dimensioned in FPM sheets 3/4/8/9/10) ──
# Every value here is firm from the procurement BOM (parts.py film system) or a cited datasheet, so
# the corner blueprint is parametric and cannot drift.  Hole PCDs / edge distances / the L-plate bend
# are DESIGNED in Phase 2 and added below once drawn.
# Cross-slide flat bar — 304 SS 1/4"x1-1/2" (parts.py fp-cross-slide):
XSLIDE_BAR_W = 38.1    # cross-slide flat-bar width (mm) = 1-1/2"
XSLIDE_BAR_T = 6.35    # cross-slide flat-bar thickness (mm) = 1/4"
XSLIDE_Z_BAR_LEN = 530 # Z (tilt) slide bar cut length (mm) — max Z take-up inside the rail-depth combined limit (worst 40°+17°) + the 54mm carriage + the rest-end stop room + a free-end stop
XSLIDE_X_BAR_LEN = 390 # X (swing) slide bar cut length (mm) — max X take-up inside the rail-depth combined limit (worst ~8°+27.5°) + the 60mm carriage + its ~15mm rest gap to the Z carriage + a free-end stop
XSLIDE_UHMW_T = 3.2    # UHMW self-lube pad thickness (mm, 1/8") between carriage and bar bearing faces
XSLIDE_GIB_W  = 12.7   # adjustable gib width (mm) — ½ × ¼in 360 brass flat (McMaster 8954K411), on one bar edge
XSLIDE_GIB_T  = 6.35   # gib thickness (mm) = 1/4"
XSLIDE_CARR_WALL = 8   # cross-slide carriage wall thickness (mm) around the bar
# Corner KINEMATIC clearance (2026-12-12): the frame turns about each corner's U-joint, so every part that does
# not turn with it (green Z bar + Z carriage, purple X bar + X carriage) sits OUTSIDE the frame's swept footprint
# for full tilt AND full swing together — sized + gated by src/models/check_film_plane_motion.py. Sized 2026-12-13 for
# >=10mm worst-case clearance (box test, both take-up modes): covers the skate's +/-4mm float in its rail, frame
# squareness, deflection and thermal growth. The whole moving corner (frame, rod end, X carriage, purple bar,
# Z carriage) follows the frame edge; skates, green bars, rails and walkway stay put.
FP_FRAME_SIDE_CLR  = 62   # frame side edge inboard of the skate carriage line (mm) — the green Z bar + Z carriage live here; >=10mm to the green bar at full swing
FP_FRAME_BOT_RAISE = 107  # film BOTTOM edge above RAIL_OFF_BOT (mm) — the bottom purple X bar + X carriage live under it, above the walkway; >=10mm to the walkway cantilever plates at 40° tilt + 16° swing
FP_FRAME_TOP_DROP  = 12   # frame TOP edge below FP_FILM_TOP (mm) — symmetric with the bottom, so the image centre (and the pinhole) don't move
FP_XBAR_GAP        = 65   # film top/bottom edge → near face of the purple X bar (mm) — >=10mm to the frame sweep at tilt+swing
FP_LIFT_PIN_DX     = 9    # near dowels sit this far inboard (+X) of the rail's bottom-flange centerline (mm)
FP_LIFT_PIN_D      = 8    # left-rail lift-out: Ø8 304 dowels, pressed in, chamfered — locate the removable section at its near end (saddle seat) (mm)
FP_LIFT_NEAR_PIN_YD = (22, 62)  # near-end dowels in the saddle seat, from the back-plate inboard face (mm) — before the rollers' reach (Yd≈97)
FP_LIFT_NEAR_THUMB_YD = 59  # near-end M6 thumb screw (cargo-door side, through the seat's side plate into an M6 thread tapped in the web), from the back-plate inboard face (mm) — leaves a hand's room between its knob and the saddle's upper M12 (FP_LIFT_THUMB_ROOM)
FP_LIFT_L_T        = 6.35 # far-joint L bracket: 304 angle 2 × 2 × ¼in (mm)
FP_LIFT_L_W        = 44   # far-joint L bracket: horizontal leg trimmed to this from the vertical leg's outer face (mm) — 0.35mm short of the rail lip
FP_LIFT_L_YD       = (-28, 45)  # far-joint L bracket span about the cut (mm): the lap under the removable stops 10mm clear of the transport-swung leaf (strip batten, BL)
FP_LIFT_L_UP       = 40   # far-joint L bracket: vertical leg trimmed to this from the bottom face (mm) — 16mm under the swung bay-wall bottom beam (Z282)
LEFT_CUT_YD        = 2132 # left-rail cut Yd: removable (0..cut) lifts out, the stub (cut..far wall) stays. Set so everything left
                          # behind (stub, far-joint L + thumb-screw knob, BL + TL) clears the transport-swung panel by >=10mm (check_swing_sweep)
FP_LIFT_THUMB_YD   = -14  # far-joint M6 thumb screw, about the cut (mid-lap): up from below through the L's bottom leg into an M6 tap in the removable's bottom flange — the only far fixing (no far dowel; the near-end dowels locate) (mm)
FP_RAIL_STOW_X0    = 760  # transport: both removable left-rail sections lie flat on their webs on the far walkway grating from here (clear of the purple X-slide, X<=719), bungeed down (mm)
FP_RAIL_STOW_YD    = (2080, 2170)  # their two lanes (web edge nearest the pinhole wall), each 76mm wide — under the film frame's bottom edge (Z267), wall-bolt heads at Yd>=2346 (mm)
FP_LIFT_NEAR_PIN_L = 20   # near dowels Ø8 × 20: pressed through the 3/8in seat, ~5.4mm proud above the bottom flange (mm)
FP_LIFT_NEAR_LEG_T = 1/4 * 25.4   # 1/4in A36 (the door-header-plate bar's offcut) · near-end side plate: A36 rectangle FP_LIFT_NEAR_LEG_L × FP_JOINT_TOP_H standing on the seat at the cargo-door edge, welded bottom + upstand edge, inner face flush with the rail web (mm)
FP_LIFT_NEAR_LEG_L = 100  # side plate along the seat top, from the upstand face (fits the 102mm of seat) (mm)
FP_LIFT_THUMB_Z    = 21   # near thumb screw above the rail's bottom face (hole edge 17.7mm off the side plate's bottom edge) (mm)
FP_LIFT_THUMB_HEAD_D = 38    # thumb screw 96016A501: plastic knob Ø38 × 12.2, M6 × 10 thread (datasheet) (mm)
FP_LIFT_THUMB_HEAD_H = 12.2
FP_LIFT_THUMB_L    = 10   # thread length under the knob (mm)
FP_LIFT_THUMB_ROOM = 21   # near thumb screw: knob to the saddle's M12 wall bolt, screwed home (mm; measured on the solids, Sheet E7)
FP_LIFT_FAR_THUMB_X = 0   # far thumb screw: vertical, up through the L's bottom leg into a tap in the rail's bottom flange, ON the flange centerline (centered on the rail once the far dowel was dropped; the Ø38 knob then covers the flange width) — hole edge ~16mm from the L's free edge, > 1.5d (mm)
FP_ZSTOP_ROOM      = 13   # green bar beyond the Z carriage's rest end (mm) — room for the rest-end stop screw (bar end stays 2.9mm above the BR grating)
FP_GIB_SCREW_N     = 2    # M6×8 flat-tip set screws per gib (92605A127, the end-stop screw), through the X carriage's film-side wall onto the brass gib
FP_GIB_SCREW_X     = 18   # their stations, ± from the carriage centreline along its bar (mm)
FP_GIB_SCREW_L     = 8    # (mm) — stands 4.4mm out of the 3.6mm wall with the tip on the gib
FP_STOP_EDGE       = 9    # stop set-screw centre from its bar end (mm): M6 set screw through the 6.35mm bar, 2.5mm proud on the pad side
FP_STOP_PROUD      = 8 - 6.35  # M6×8 flat-tip set screw (92605A127) through the 6.35mm bar: 1.65mm proud into the carriage pad's path, flush behind (mm)
XSLIDE_CARR_LEN    = 60   # cross-slide carriage length along its bar (mm)
XSLIDE_CARR_H      = 54   # Z carriage height (Z) (mm) — the cut length off its ¾ × 2½in bar; from XSLIDE_CARR_WALL on the film side of the purple bar
XSLIDE_SLOT_CLR    = 0.05 # running clearance in each machined slot over the bar + its pads / gib (mm); slots toleranced +0.1/0
XSLIDE_X_SLOT_PLAY = (0.10, 0.20)   # room left in the X-carriage slot over the bar and its own two pads, measured before it is milled (mm): a pad is 3.2 ±0.3
XSLIDE_X_SLOT_W    = round(XSLIDE_BAR_T + 2 * XSLIDE_UHMW_T + sum(XSLIDE_X_SLOT_PLAY) / 2, 2)   # 12.9 — X-carriage through-slot across Y with nominal pads
XSLIDE_X_SLOT_H    = XSLIDE_BAR_W + XSLIDE_GIB_T + XSLIDE_SLOT_CLR        # 44.5 — X-carriage through-slot in Z: bar + the gib
XSLIDE_Z_SLOT_W    = XSLIDE_BAR_T + XSLIDE_UHMW_T + XSLIDE_SLOT_CLR       # 9.6 — Z-carriage open slot across X: edge-on green bar + one pad
# Carriages are cut from stock 304 bar and keep the bar's delivered section (no squaring to size): only the cut
# length, the slots / notch and the taps are machined (F5).
XSLIDE_X_STOCK_IN  = (2, 2)                       # X carriage: 304 square bar 2 × 2in, cut XSLIDE_CARR_LEN long
XSLIDE_X_CARR_D    = XSLIDE_X_STOCK_IN[0] * 25.4  # 50.8 — X carriage depth along Y, front face → back face (mm): the bar as delivered
XSLIDE_X_CARR_H    = XSLIDE_X_STOCK_IN[1] * 25.4  # 50.8 — X carriage height (Z) (mm), from XSLIDE_X_CARR_FILM on the film side
XSLIDE_X_CARR_FILM = 10   # X carriage film-side face → the purple bar's film-side edge (mm): the gib + slot clearance leave a
                          # 3.6mm wall under the gib, 5.9mm past the bar's far edge (F5)
XSLIDE_X_SLOT_WALL = 5    # X carriage front face → its through-slot (mm)
XSLIDE_X_NOTCH_FLOOR = 36 # hanger notch floor (the hanger seat) from the X carriage's front face (mm) — fixed: the spin-bushing flange bears on the U-joint input yoke
XSLIDE_X_NOTCH_D   = round(XSLIDE_X_CARR_D - XSLIDE_X_NOTCH_FLOOR, 2)   # 14.8 — notch depth from the back face; the 9.53 hanger sits 5.27 below the cheeks
XSLIDE_Z_STOCK_IN  = (0.75, 2.5)                  # Z carriage: 304 flat bar ¾ × 2½in, cut XSLIDE_CARR_H long
XSLIDE_Z_CARR_D    = XSLIDE_Z_STOCK_IN[1] * 25.4  # 63.5 — Z carriage depth along Y (mm): the bar width as delivered
XSLIDE_XBAR_Y      = 48   # purple X bar's front face, from the Z carriage's front face (mm) — the J2 weld station
J2_FILLET          = 6    # J2 fillet-weld leg (mm) — 6 since locks C2 put W/2 on each bottom corner (E10 C4): the purple X way welded all round to the Z carriage inboard face (304, 308L filler)
FP_UJ_INSET        = 26   # rod-end joint centre inboard of the frame corner, both ways (mm) — on the 2in frame leg; 26 (was 25) puts the 2in clevis U base 0.6mm inside the gusset heel (25 overhung it 0.4mm)
FP_BR_SEAT_DX      = (22, 30)   # BR rail seat's reach each side of the rail's centerline (−X, +X, mm): 8mm less on the −X side, where the BR carriage plate passes its edge
FP_BR_SEAT_W       = sum(FP_BR_SEAT_DX)   # 52 — BR rail seat width along X
FP_RAIL_X_R_TRIM   = 25   # right rail line pulled 25mm inboard of FP_X_R to clear the IBC frame (mm)
FP_CARRIAGE_INSET  = FP_RAIL_FLANGE // 2 + 14  # 33 — skate carriage line, inboard of the rail centre (mm)
FP_FRAME_X_L = FP_X_L + FP_CARRIAGE_INSET + FP_FRAME_SIDE_CLR                       # 355 — film-frame LEFT edge X
FP_RAIL_LINE_X_R = FP_X_R - FP_RAIL_X_R_TRIM   # 4624 — centerline of the right rails; the BR seat is centered here
FP_FRAME_X_R = FP_X_R - FP_RAIL_X_R_TRIM - FP_CARRIAGE_INSET - FP_FRAME_SIDE_CLR    # 4529 — film-frame RIGHT edge X
FP_FRAME_Z0  = RAIL_OFF_BOT + FP_FRAME_BOT_RAISE                                    # 267 — film-frame BOTTOM edge Z
FP_FRAME_Z1  = FP_FILM_TOP - FP_FRAME_TOP_DROP                                      # 2240 — film-frame TOP edge Z
FP_FRAME_W   = FP_FRAME_X_R - FP_FRAME_X_L                                          # 4174 — film-frame outer width
FP_FRAME_H   = FP_FRAME_Z1 - FP_FRAME_Z0                                            # 1973 — film-frame outer height
# The IMAGE is the sensitized muslin, face-mounted on the ACM inside the frame — the frame's in-plane leg + the
# magnet strip set its inset. FP_W/FP_H stay the RAIL span (rails, pinhole X); the image is FP_IMAGE_*.
MUSLIN_FRAME_INSET = 20                                                    # frame outer edge → muslin edge, all four sides (mm)
MUSLIN_CUT_W = FP_FRAME_W - 2 * MUSLIN_FRAME_INSET                         # 4134 — muslin cut width = image width
MUSLIN_CUT_H = FP_FRAME_H - 2 * MUSLIN_FRAME_INSET                         # 1933 — muslin cut height = image height
FP_IMAGE_W, FP_IMAGE_H = MUSLIN_CUT_W, MUSLIN_CUT_H                        # active image (mm)
FP_IMAGE_X_L = FP_FRAME_X_L + MUSLIN_FRAME_INSET                           # 375 — image left edge X
FP_IMAGE_X_R = FP_FRAME_X_R - MUSLIN_FRAME_INSET                           # 4509 — image right edge X
FP_IMAGE_Z_LO = FP_FRAME_Z0 + MUSLIN_FRAME_INSET                          # 287 — image bottom edge Z
FP_IMAGE_Z_HI = FP_FRAME_Z1 - MUSLIN_FRAME_INSET                          # 2220 — image top edge Z
PH_X   = (FP_IMAGE_X_L + FP_IMAGE_X_R) // 2  # 2442 — pinhole X on the image centre (2026-12-15; was the rail-span centre 2454)
PH_H   = (FP_IMAGE_Z_LO + FP_IMAGE_Z_HI) / 2 # 1253.5 — pinhole height on the image centre (2026-12-15; was half the container height 1194)
assert (FP_IMAGE_X_L + FP_IMAGE_X_R) % 2 == 0, "PH_X must land on a whole mm"
# Input-stub SPIN bearing (2026-12-12): the U-joint's input stub turns freely in the hanger, so each corner is a
# full 3-axis pivot (cross pins = tilt + swing, stub spin = the in-plane twist combined tilt + swing needs).
FP_HANGER_W = 45             # 304 hanger plate width (mm) — cut from the 3/8 × 6 × 12in plate; sets the X-carriage notch
FP_HANGER_T = 9.53           # 304 hanger plate thickness (mm) = 3/8in — square to the stub, carries the bushing
FP_HANGER_BOLT_X = 12        # hanger → X carriage M5 pair at ±this from the plate centreline (mm) — the Ø10.4 countersink rim stays 5.3mm off the 45mm plate's edge
SPIN_BUSH_FLANGE_OD = 15.875 # flanged acetal sleeve bearing 3/8in ID × 1/2in OD × 3/8in (McMaster 2705T55) — flange OD 5/8in (mm)
SPIN_BUSH_FLANGE_T  = 1.6    # bushing flange thickness (mm) = 1/16in — thrust face against the U-joint input yoke
SHAFT_COLLAR_OD = 19.05      # 3/8in set-screw shaft collar (McMaster 6462K14, eng-specs datasheet) — OD (mm) = 0.75in
SHAFT_COLLAR_W  = 9.65       # collar width (mm) = 0.38in — retains the stub axially behind the hanger
# Belden SSNBUJ750x3/8KB needle-bearing U-joint (Grainger 41D816; datasheet eng-specs/grainger-41d816.pdf):
UJOINT_BORE   = 9.53   # bore (mm) = 0.375" (3/8") keyway bore
UJOINT_OD     = 19.05  # yoke OD (mm) = 0.75" nominal (0.745" actual)
UJOINT_LEN    = 68.3   # overall length (mm) = 2.690"
UJOINT_YOKE_L = 34.2   # single-yoke length (mm) = 1.345" — reserved (catalog spec; the U-joint is shown in-assembly on Sheets 3/9, not as a standalone dimensioned part)
UJOINT_ANGLE  = 45     # max operating angle per side (deg)
# COMBINED tilt + swing limit (published 2026-12-12) — set by RAIL DEPTH: with the plane centred at mid-rail, every
# corner's skate must stay on its rail (FP_Y_MIN..FP_Y) for the rigid pose incl. its in-plane twist. The U-joint bend
# (UJOINT_ANGLE) stays below ~43° inside this range, so it never binds. Values are the 0.5° grid limit; the
# film_plane_poses.py gate recomputes them from the exact pose and fails if they drift.
MAX_SWING_AT_FULL_TILT = 17.0   # max swing (°) at MAX_TILT_DEG
MAX_TILT_AT_FULL_SWING = 7.0    # max tilt (°) at MAX_SWING_DEG
# With the plane's RIGHT side toward the pinhole the wall's equipment stops it first (filter F3 at the top, the solar rest rail at the
# bottom): {tilt °: (max swing with the top toward the pinhole, with the bottom toward it)}, plane centered at mid-rail. Each is 1° inside the
# last clear pose of a 1° sweep on the solids; src/cad/film_reach.py tests every row.
FP_RIGHT_FWD_SWING = {0: (28, 28), 5: (25, 26), 10: (23, 24), 15: (20, 21), 20: (18, 19), 25: (16, 20), 30: (15, 18), 35: (14, 17), 40: (12, 15)}
# With its LEFT side toward the pinhole nothing is in the way: the rails stop it first (the same table, whole degrees inside max_swing_at()).
FP_LEFT_FWD_SWING = {0: (28, 28), 5: (28, 28), 10: (26, 26), 15: (24, 24), 20: (22, 22), 25: (20, 20), 30: (18, 18), 35: (17, 17), 40: (17, 17)}
FP_FLAT_MIN = 330               # flat, the plane comes no nearer the pinhole wall than this (mm, joint depth): the lower frame angle stops 17mm short of battery 1's strap buckle
UJOINT_STUB_OD = 9.53  # 3/8" 304 stub-shaft OD (mm) — matches bore (parts.py fp-stub-shaft)
# RETENTION (J3/J4): 3/8" KEYWAY bore (3/32×3/64 key) + set screw — the stub is keyed (anti-rotation)
# and the joint's set screw locks it axially. Needle-bearing, stainless, 45° confirmed (2026-08-13).
# Boot: FACTORY-INTEGRAL (no separate part) — bulges the joint CENTER to UJOINT_BOOT_OD; the yoke OD
# stays UJOINT_OD and the overall length stays UJOINT_LEN.
UJOINT_BOOT_OD  = 32.54  # integral-boot center OD (mm) = 1-9/32"
# Acetal skate rollers on Ø10 304 axles (parts.py fp-skate-*):
SKATE_ROLLER_OD = 31.75  # load roller OD (mm) = 1-1/4" Delrin (rides the U-channel bottom flange)
SKATE_KEEPER_OD = 28.575 # keeper roller OD (mm) = 1⅛" Delrin (captive under the top flange) — big enough that the keeper row sits low and its axle + spacer clear the top lip by more than the keeper's lift (2026-12-20; was ¾")
SKATE_ROLLER_W  = 20     # roller width (mm, cut)
SKATE_AXLE_OD   = 10     # axle OD (mm) — Ø10 304 shaft, M6 tapped one end, DIN 471 circlip groove the other (F3)
SKATE_KEEPER_W  = 12     # keeper roller width (mm, cut)
SKATE_ROLLER_BORE_D, SKATE_ROLLER_BORE_TOL = 10.5, 0.1   # bore of the load and keeper rollers, +0.1/0 (mm): the acetal turns on the Ø10 h9 axle, as on the spray wheels
SKATE_AXLE_WASHER_T = 1.6   # DIN 433 M10 washer under the circlip (mm)
SKATE_AXLE_CLIP_T   = 1.0   # DIN 471 Ø10 external circlip (mm)
SKATE_AXLE_END_MIN  = 1.0   # least shaft left beyond the circlip groove (mm); SKATE_AXLE_END (below) tops it up to a whole-mm axle
SKATE_ROLLER_SP = 60     # load/keeper roller pitch along the rail (Yd) on the carriage plate (mm) — 60 (was 40, 2026-12-20) so the Ø28 guide roller fits between the load rollers
# Skate carriage plate — ¼in 6061-T6 bar (imperial stock); the MOVING part the 4-wheel skate + Z-slide + rail brake mount to
# (Sheet F3 View B). H needs ≥171 so the top keeper-axle row clears its ≥2×Ø10 edge distance (CARRIAGE_PLATE_H).
CARRIAGE_PLATE_W  = 88   # plate width along Yd (mm) — the axle holes at ±SKATE_ROLLER_SP/2 keep ≥2×Ø6.6 to the edges; cut from the 3½in (88.9) bar
CARRIAGE_PLATE_H  = 170  # plate height along Z (mm) — its bottom (Z145) clears the left walkway grating (top Z140) over the whole focus travel, the lowest J1 M8 keeping a 12mm (1.5d) edge (2026-12-20; was 173)
CARRIAGE_PLATE_T  = 6.35 # plate thickness (mm) = ¼in 6061-T6 (2026-12-20; was 6mm metric, never sourced)
SKATE_KEEPER_GAP = 2.4    # keeper roller → top-flange underside, the lift before it engages (mm)
CARRIAGE_AXLE_ROW_SP = round((FP_RAIL_WEB / 2 - FP_RAIL_WALL_T - SKATE_KEEPER_GAP - SKATE_KEEPER_OD / 2) - (-FP_RAIL_WEB / 2 + FP_RAIL_WALL_T + SKATE_ROLLER_OD / 2), 1)   # 33.3 — Z gap between the load-axle and keeper-axle rows (mm)
CARRIAGE_PLATE_KEEPER_EDGE = 29  # keeper-axle row → plate TOP edge (mm, Sheet F3 View B), >2×Ø10 — 29 keeps the plate bottom 5mm over the walkway grating with the lower keeper row. The plate's
# Skate axle lengths (mm): plate rail-side face → past the circlip on the free end (the axle butts the plate; the M6
# flat-head through the plate clamps it, head flush in the outer face). Load roller centred on the rail, keeper too.
# The shaft end past the groove takes up the plate's fractional thickness so both axles cut to whole mm.
_AXLE_TO_CLIP = FP_CARRIAGE_INSET - CARRIAGE_PLATE_T / 2 + SKATE_ROLLER_W / 2 + SKATE_AXLE_WASHER_T + SKATE_AXLE_CLIP_T
SKATE_AXLE_END   = round(math.ceil(_AXLE_TO_CLIP + SKATE_AXLE_END_MIN) - _AXLE_TO_CLIP, 3)   # 1.575 on the ¼in plate
_AXLE_CLIP_STACK = SKATE_AXLE_WASHER_T + SKATE_AXLE_CLIP_T + SKATE_AXLE_END
# Skate Z stack, from the rail WEB-CENTRE (mm): the load rollers bear on the bottom flange, the keeper row sits
# CARRIAGE_AXLE_ROW_SP above them, captive under the top flange; the carriage plate hangs off the keeper row.
SKATE_LOAD_Z         = -FP_RAIL_WEB / 2 + FP_RAIL_WALL_T + SKATE_ROLLER_OD / 2                     # -17.0 load-axle row
SKATE_KEEPER_Z       = SKATE_LOAD_Z + CARRIAGE_AXLE_ROW_SP                                         # 21.0 keeper-axle row
SKATE_KEEPER_CLR     = FP_RAIL_WEB / 2 - FP_RAIL_WALL_T - SKATE_KEEPER_Z - SKATE_KEEPER_OD / 2     # 2.4 keeper → top-flange underside (lift)
CARRIAGE_PLATE_TOP_Z = SKATE_KEEPER_Z + CARRIAGE_PLATE_KEEPER_EDGE                                 # 45.0 carriage-plate top edge
assert 0 < SKATE_KEEPER_CLR < 5, "keeper rollers no longer captive under the top flange"
SKATE_WEB_CLR        = (FP_RAIL_FLANGE - SKATE_ROLLER_W) / 2 - FP_RAIL_WEB_T                       # 5.7 load roller (centred on the rail) → web inner face
SKATE_AXLE_LEN        = FP_CARRIAGE_INSET - CARRIAGE_PLATE_T / 2 + SKATE_ROLLER_W / 2 + _AXLE_CLIP_STACK   # 44 load axle
SKATE_KEEPER_AXLE_LEN = FP_CARRIAGE_INSET - CARRIAGE_PLATE_T / 2 + SKATE_KEEPER_W / 2 + _AXLE_CLIP_STACK   # 40 keeper axle
assert abs(SKATE_AXLE_LEN - round(SKATE_AXLE_LEN)) < 1e-6 and abs(SKATE_KEEPER_AXLE_LEN - round(SKATE_KEEPER_AXLE_LEN)) < 1e-6, \
    "skate axles no longer cut to whole mm"
SKATE_AXLE_SCREW_L = 12    # M6 flat-head, outer face → tapped axle end (fp-axle-screw); overall length incl. the head (mm)
SKATE_AXLE_TAP_DEPTH = 10  # M6×1 tapped depth in the axle's plate end (mm, Sheet F3)
SKATE_AXLE_SCREW_ENGAGE = SKATE_AXLE_SCREW_L - CARRIAGE_PLATE_T   # 5.65 thread in the 304 axle (≥0.8d, a standard nut's height)
assert 0.8 * 6 <= SKATE_AXLE_SCREW_ENGAGE < SKATE_AXLE_TAP_DEPTH, "axle M6: thread engagement / tapped depth"
# Film-plane locks (C2): 3 rail brakes (BL, BR, TR) + 3 slide levers at the bottom (BL X, BL Z, BR Z).
FP_LOCK_LEVER_HUB_D = 16   # M6 adjustable clamping lever (McMaster 6267T43, 303 SS stud) — hub Ø (mm, est)
FP_LOCK_LEVER_HUB_H = 24.5 # hub projection proud of the face (mm) — McMaster 6267T43 drawing
FP_LOCK_LEVER_H     = 35   # overall projection at the handle tip (the handle rises toward its tip) (mm) — 6267T43 drawing
FP_TR_BRAKE_KNOB_D  = 32   # TR rail brake: DIN 6336 star knob (McMaster 2907T56) head Ø (mm)
FP_TR_BRAKE_KNOB_H  = 20   # knob head + hub height (mm) — 2907T56
FP_TR_BRAKE_HUB_D, FP_TR_BRAKE_HUB_H = 14, 10   # hub under the head: Ø, height (mm) — 2907T56
FP_TR_BRAKE_STUD    = 16   # knob stud length, M6 (mm) — 2907T56
FP_TR_BRAKE_LEDGE_T = 6    # TR seat ledge thickness, tapped M6 — the knob hub bottoms on it (the force stop) (mm)

def disc_spring_force(De, Di, t, h0, s, E=206000.0, nu=0.3):
    """Load (N) of ONE disc spring without flats at deflection s (mm) — the Almen–László relation of DIN EN 16983
    (ex-DIN 2093); it reproduces the DIN 2093 table loads (fasten.it DIN 2093 rows, 2026-12-15)."""
    d = De / Di
    K1 = (1 / math.pi) * ((d - 1) / d) ** 2 / ((d + 1) / (d - 1) - 2 / math.log(d))
    return 4 * E / (1 - nu ** 2) * t ** 4 / (K1 * De ** 2) * (s / t) * ((h0 / t - s / t) * (h0 / t - s / (2 * t)) + 1)


# TR brake disc springs: DIN 2093 series C 18 × 9.2 × 0.45 (h0 0.6, l0 1.05), stainless 1.4310 (E 190 GPa) — Belleville Springs
# S1892045, whose table gives 197 N at 0.75 h0 — 2 in SERIES (opposed, rims lightly greased; 2.1mm free, far inside the
# maker's 3 × De series limit), guided on their OD in the cup bore. Series C is degressive: 0.5–1.0 h0 spans only 171–206 N, so the stop
# sets the force within ±0.3mm of stack-up.
FP_TR_BRAKE_SPRING_OD = 18     # De (mm)
FP_TR_BRAKE_SPRING_ID = 9.2    # Di (mm)
FP_TR_BRAKE_SPRING_T  = 0.45   # t (mm)
FP_TR_BRAKE_SPRING_H0 = 0.6    # free cone height h0 (mm); free height l0 = t + h0 = 1.05
FP_TR_BRAKE_SPRING_N  = 2      # discs in series
FP_TR_BRAKE_SPRING_S  = 0.45   # deflection per disc at the stop (mm) = 0.75 h0
FP_TR_BRAKE_SPRING_E  = 190000 # 1.4310 stainless (MPa)
FP_TR_BRAKE_SPRING_H  = FP_TR_BRAKE_SPRING_N * (FP_TR_BRAKE_SPRING_T + FP_TR_BRAKE_SPRING_H0 - FP_TR_BRAKE_SPRING_S)  # 1.2 stack at the stop
FP_TR_BRAKE_FORCE     = round(disc_spring_force(FP_TR_BRAKE_SPRING_OD, FP_TR_BRAKE_SPRING_ID, FP_TR_BRAKE_SPRING_T,
                                                FP_TR_BRAKE_SPRING_H0, FP_TR_BRAKE_SPRING_S, FP_TR_BRAKE_SPRING_E))   # 197 N pad load at the stop
FP_TR_BRAKE_DISC_T    = 1.0    # 304 pressure disc (under the springs) + thrust disc (under the stud tip), Ø18 (mm)
FP_TR_BRAKE_PAD_H     = XSLIDE_UHMW_T + FP_TR_BRAKE_DISC_T   # 4.2 — UHMW pad (fp-pad-stock) + pressure disc under the springs (mm)
FP_TR_BRAKE_STACK_H   = FP_TR_BRAKE_PAD_H + FP_TR_BRAKE_SPRING_H + FP_TR_BRAKE_DISC_T   # 6.4 — top-flange top → stud tip at the stop (mm)
FP_TR_BRAKE_CUP_OD    = 22     # 304 spring cup (ring) OD (mm)
FP_TR_BRAKE_CUP_BORE  = 18.3   # cup bore: OD guide for the Ø18 discs + the Ø18 pad/discs — De + 0.30 total guide clearance (DIN 2093, De 16–20mm) (mm)
FP_TR_BRAKE_CUP_GAP   = 1      # cup bottom above the top-flange top (mm)
FP_TR_BRAKE_LEG_T     = 4      # TR seat leg (on the carriage plate's rail-side face) thickness (mm)
FP_TR_BRAKE_SEAT_W    = 30     # TR seat width along Yd (mm)
FP_TR_BRAKE_LEDGE_OVER = 14    # ledge end past the stud axis (mm)
FP_RAIL_BRAKE_PAD_X   = 8      # spindle / stud axis inboard of the rail center (mm) — over the top flange
FP_RAIL_BRAKE_SPINDLE_DY = 11  # spindle / stud Yd past the skate center, toward the far wall (mm)
FP_CLAMP_HOLE_DX      = 15.75  # 5128A63 toggle-clamp base slots: pitch across the base (0.62in, datasheet) (mm)
FP_CLAMP_BASE_W       = 0.93 * 25.4   # 5128A63 base width, across the rail (datasheet 0.93in) (mm)
FP_CLAMP_BASE_L       = 0.94 * 25.4   # 5128A63 base length, along the rail (datasheet 0.94in) (mm)
FP_CLAMP_BASE_T       = 0.06 * 25.4   # 5128A63 base thickness (datasheet 0.06in) (mm)
FP_CLAMP_SCREW_L      = 12     # clamp-base M4 hex screws (91287A113), into M4 taps through the ⅛in ledge (mm)
FP_BRAKE_SEAT_DROP    = 3      # seat leg bottom below the top-flange top (mm)
FP_BRAKE_SEAT_T       = 3.175  # BL/BR toggle seat: 304 angle 1½ × 1½ × ⅛in, the plate-face leg trimmed (mm)
FP_BRAKE_SEAT_SCREW_UP = 5     # seat-leg M4 flat-heads above the leg bottom (mm) — 2 per seat, match-drilled + tapped M4 into the plate
FP_BRAKE_SEAT_SCREW_END = 6    # seat-leg M4 flat-heads in from each seat end along Yd (mm)
FP_BRAKE_SEAT_SCREW_L = 8      # seat-leg M4 flat-head length (92125A188): through the ⅛in seat leg, 4.8mm thread in the ¼in carriage plate, tip 1.5mm short of its inboard face (mm)
# RACK-BACK HARD STOP (2026-12-15) — one per rail at the far end: a 6061 block across the channel (web inner face → past the
# carriage plate) with a bonded UHMW face; the carriage plate's far edge bears on it at FP_Y, so FP_Y is the repeatable
# focus datum. Sits on the web centreline, between the wall bolts at the rail end, and inside the channel opening.
FP_SKATE_YC         = 29       # skate (roller-pair + guide) centre past the corner's backing-side Y `ty` (mm) — with the 88mm plate it keeps the plate's far edge, so the rack-stop datum, at FP_Y
FP_RACK_STOP_T      = 6.35     # block thickness along Yd = ¼ × 1in 6061 flat bar (mm)
FP_RACK_STOP_H      = 15       # block height (Z), trimmed from the 1in bar; placed by FP_RACK_STOP_ZC between the load rollers' and keepers' reach at FP_Y
FP_RACK_STOP_OVER   = 2        # block end past the carriage plate's inboard face (mm)
FP_RACK_STOP_SCREW_DZ = 4.2    # 2× M3 flat-heads through the web into the block end, at ± this about the block centre (mm): 1.9mm between their countersinks. They only hold the block: the push goes into the packing
FP_RACK_STOP_SCREW_DEPTH = 10  # M3 tapped depth in the block end (mm)
FP_RACK_STOP_SCREW_L = 10      # rack-stop M3 flat-head length (92125A130): 6.7mm of thread past the 3.3mm web (mm)
FP_RACK_STOP_SCREW_CSK, FP_RACK_STOP_SCREW_CLR_D, FP_RACK_STOP_SCREW_TAP_D = 6.5, 3.4, 2.5   # countersink in the web · hole · tap drill (mm)
FP_RACK_PACKER_STOCK = 1/16 * 25.4   # 6061 strip behind the block, filed so the stack just fills the space to the steel at the wall (mm)
FP_RACK_STOP_YD = FP_Y + FP_SKATE_YC + CARRIAGE_PLATE_W / 2                    # 2335 — UHMW stop face Yd (= carriage-plate far edge at FP_Y)
FP_RACK_STOP_L  = FP_RAIL_FLANGE / 2 - FP_RAIL_WEB_T + FP_CARRIAGE_INSET + CARRIAGE_PLATE_T / 2 + FP_RACK_STOP_OVER   # 53.9 — block length along X (mm)
# RAIL LIPS + GUIDE ROLLERS (2026-12-20) — the skate's roll couple (the corner load acts ~121mm inboard of the rail) is
# reacted as a HORIZONTAL couple by two vertical-axis guide rollers inside the channel, at the skate centre between the
# load rollers: one just above the bottom flange, one just under the top flange. Each runs between the web and a ¼in
# square 6061 LIP bar at that flange's toe (bottom lip on the bottom flange, top lip hanging under the top flange), so the
# couple is held both ways with only the guide play. Lips: M3 flat-heads through the flange into the bar, heads flush on
# the flange's outer face (Sheet F2 Detail L), match-drilled at assembly with the guides in place to set the play.
FP_LIP_BAR        = 6.35   # lip bar section (mm) = ¼in square 6061-T6
FP_LIP_X_IN       = FP_RAIL_FLANGE / 2 - FP_LIP_BAR   # 12.65 — lip inner face, inboard of the rail centre (mm)
SKATE_LIP_CLR     = FP_LIP_X_IN - SKATE_ROLLER_W / 2  # 2.65 — load roller face → bottom lip
FP_LIP_SCREW_L    = 10     # M3 flat-head length incl. the head (mm): 4.9mm of thread in the bar, the tip inside it
FP_LIP_SCREW_PITCH = 300   # max screw pitch along the lip (mm)
FP_LIP_SCREW_END  = 25     # first / last screw from a lip end (mm)
FP_LIP_JOINT_GAP  = 1      # left rails: each lip piece stops this short of the removable/stub cut (mm)
FP_GUIDE_OD, FP_GUIDE_ID, FP_GUIDE_W = 28, 12, 8   # guide roller = 6001-2RS ball bearing, vertical axis (mm)
FP_GUIDE_EDGE_R   = 0.3    # outer-ring edge chamfer (6001 r_s min) — taken off the contact length (mm)
FP_GUIDE_C0       = 2360   # 6001 static load rating C0 (N, catalogue chrome steel; 440C ≈ 0.8×)
FP_GUIDE_BOT_GAP  = 2      # bottom guide above the bottom flange (mm)
FP_GUIDE_TOP_GAP  = 0.5    # top guide below the top flange (mm) — the flange keeps a lifted outer ring captive
FP_GUIDE_SHIM_T   = 0.5    # 98089A344 18-8 shim (12 × 18 × 0.5) between the arm and the guide's inner ring (mm)
FP_GUIDE_ARM_T    = 12     # bracket arm thickness (Z) — stiff enough that the pin tilt stays under the contact approach (mm)
FP_GUIDE_ARM_W    = 16     # bracket width along Yd = the slice of 2 × 2in bar (mm)
FP_GUIDE_SPINE_T  = 6.35   # bracket spine thickness (X), on the carriage plate's rail-side face (mm)
FP_GUIDE_PIN_D    = FP_GUIDE_ID
FP_GUIDE_PIN_L    = FP_GUIDE_ARM_T + FP_GUIDE_SHIM_T + FP_GUIDE_W   # 20.5 — Ø12 h9 304 pin (1272T43), bonded into the arm (Loctite 638), inner ring bonded on it (641) (mm)
FP_GUIDE_SCREW_L  = 20     # 2× M4 flat-head, spine → through the plate → J1 spacer tapped M4 (mm)
FP_GUIDE_SCREW_TAP = 8     # M4 tapped depth in the J1 spacer, from its back (mm)
FP_GUIDE_SCREW_DRILL = 9.5 # its drill depth, with a bottoming tap (mm)
FP_GUIDE_SCREW_D, FP_GUIDE_SCREW_CLR_D, FP_GUIDE_SCREW_TAP_D, FP_GUIDE_SCREW_CSK = 4, 4.5, 3.3, 8.4   # M4 screw · clearance hole · tap drill · countersink (mm)
FP_GUIDE_SCREW_Z  = (-5.0, 6.0)   # spine screws, Z from the web centre: between the arms, 2.6mm between the countersinks (mm)
FP_GUIDE_PLAY_SET = (0.1, 0.2)    # guide play set at assembly by match-drilling the lips with the guides in place (mm)
FP_GUIDE_GAP      = FP_LIP_X_IN - (-FP_RAIL_FLANGE / 2 + FP_RAIL_WEB_T)   # 28.35 — web inner face → lip inner face (mm)
FP_GUIDE_PLAY_NOM = FP_GUIDE_GAP - FP_GUIDE_OD                            # 0.35 — nominal play before match-drilling (mm)
FP_GUIDE_X        = -FP_RAIL_FLANGE / 2 + FP_RAIL_WEB_T + FP_GUIDE_OD / 2 + FP_GUIDE_PLAY_NOM / 2   # -1.5 — guide axis, from the rail centre (mm)
FP_GUIDE_Z_BOT    = -FP_RAIL_WEB / 2 + FP_RAIL_WALL_T + FP_GUIDE_BOT_GAP + FP_GUIDE_W / 2   # -26.9 — bottom guide centre (mm)
FP_GUIDE_Z_TOP    = FP_RAIL_WEB / 2 - FP_RAIL_WALL_T - FP_GUIDE_TOP_GAP - FP_GUIDE_W / 2    # 28.4 — top guide centre (mm)
FP_GUIDE_ARM      = FP_GUIDE_Z_TOP - FP_GUIDE_Z_BOT                       # 55.3 — couple arm (mm)
# contact length on each face = the band the guide shares with that face, less one edge chamfer (mm)
FP_GUIDE_L_WEB    = FP_GUIDE_W - 2 * FP_GUIDE_EDGE_R                      # 7.4 — on the web (full width)
FP_GUIDE_L_LIP    = FP_LIP_BAR - FP_GUIDE_TOP_GAP - FP_GUIDE_EDGE_R       # 5.55 — top guide on the top lip
FP_GUIDE_L_LIP_BOT = FP_LIP_BAR - FP_GUIDE_BOT_GAP - FP_GUIDE_EDGE_R      # 4.05 — bottom guide on the bottom lip (reverse couple)
_load_c = math.sqrt((SKATE_ROLLER_OD / 2) ** 2 - (FP_GUIDE_Z_BOT + FP_GUIDE_W / 2 - SKATE_LOAD_Z) ** 2)
FP_GUIDE_ROLLER_CLR = SKATE_ROLLER_SP / 2 - _load_c - FP_GUIDE_OD / 2     # 1.25 — bottom guide ↔ load roller, along Yd (mm)
assert FP_GUIDE_PLAY_NOM > max(FP_GUIDE_PLAY_SET) and FP_GUIDE_ROLLER_CLR >= 1, "guide rollers: play / fit between the load rollers"
assert FP_GUIDE_L_LIP > 0.6 * FP_GUIDE_W and FP_GUIDE_L_LIP_BOT > 0.4 * FP_GUIDE_W, "guide rollers: too little bearing on the lips"
_keep_c = math.sqrt((SKATE_KEEPER_OD / 2) ** 2 - (FP_GUIDE_Z_TOP - FP_GUIDE_W / 2 - SKATE_KEEPER_Z) ** 2)
FP_GUIDE_KEEPER_CLR = SKATE_ROLLER_SP / 2 - _keep_c - FP_GUIDE_OD / 2     # 4.3 — top guide ↔ keeper roller, along Yd (mm)
FP_LIP_KEEPER_CLR = (FP_RAIL_WEB / 2 - FP_RAIL_WALL_T - FP_LIP_BAR) - (SKATE_KEEPER_Z + 7)   # 3.3 — Ø14 keeper spacer ↔ top lip (mm)
assert FP_GUIDE_KEEPER_CLR >= 2, "top guide roller fouls the keepers"
assert FP_LIP_KEEPER_CLR > SKATE_KEEPER_CLR, "keeper spacer would reach the top lip before the keeper reaches the flange"
# UPLIFT: the top guide sits FP_GUIDE_TOP_GAP under the top flange, less than the keeper gap, so on uplift the guide's outer ring
# is the FIRST stop (its axial capacity is checked in fp_corner_load C5); the keepers are the backstop.
assert FP_GUIDE_TOP_GAP < SKATE_KEEPER_CLR
assert (SKATE_ROLLER_BORE_D + SKATE_ROLLER_BORE_TOL - SKATE_AXLE_OD) / 2 + 0.05 < FP_GUIDE_BOT_GAP   # the skate hangs that much lower on its rollers
# lips run over the guides' travel (the guide sits at the skate centre), 5mm past each end
FP_LIP_YD0 = math.floor(FP_Y_MIN + FP_SKATE_YC - FP_GUIDE_OD / 2) - 5    # 110
FP_LIP_YD1 = math.ceil(FP_Y + FP_SKATE_YC + FP_GUIDE_OD / 2) + 5         # 2310
FP_LIP_SPACER_CLR = SKATE_ROLLER_OD / 2 - 7 - FP_LIP_BAR   # 2.5 — Ø14 load-axle spacer (fp-axle-spacer) over the bottom lip's top
assert SKATE_LIP_CLR > 0 and FP_LIP_SPACER_CLR > 1 and FP_LIP_SCREW_L - FP_RAIL_WALL_T < FP_LIP_BAR, "rail lip: roller / spacer / screw fit"


def lip_pieces(left):
    """(Yd0, Yd1) of each lip bar on a rail (top and bottom lips alike) — the left rails split at the removable/stub cut."""
    if not left:
        return [(FP_LIP_YD0, FP_LIP_YD1)]
    return [(FP_LIP_YD0, LEFT_CUT_YD - FP_LIP_JOINT_GAP), (LEFT_CUT_YD + FP_LIP_JOINT_GAP, FP_LIP_YD1)]


def lip_screw_yds(y0, y1):
    """Screw stations along one lip piece: FP_LIP_SCREW_END in from each end, evenly at ≤ FP_LIP_SCREW_PITCH."""
    span = y1 - y0 - 2 * FP_LIP_SCREW_END
    n = max(1, math.ceil(span / FP_LIP_SCREW_PITCH))
    return [round(y0 + FP_LIP_SCREW_END + k * span / n, 1) for k in range(n + 1)]


FP_BRAKE_SEAT_SCREW_HOLE_D = 4.5   # M4 clearance hole in the seat leg (mm)
FP_BRAKE_SEAT_SCREW_CSK_D  = 8.4   # 90° countersink Ø for the M4 flat-head (ISO 10642 head Ø8.4) (mm)
FP_TR_BRAKE_STUD_X    = FP_CARRIAGE_INSET - CARRIAGE_PLATE_T / 2 - FP_RAIL_BRAKE_PAD_X   # 21.8 — stud axis from the plate's rail-side face (mm)
FP_BRAKE_SEAT_LEG     = 1.5 * 25.4   # BL/BR toggle seat: the ledge is the angle's 1½in leg left UNCUT (8993K151), heel on the plate face (mm)
FP_BRAKE_SEAT_TAP_EDGE = FP_BRAKE_SEAT_LEG - (FP_TR_BRAKE_STUD_X + FP_CLAMP_HOLE_DX / 2)   # 8.4 — outer M4 tap → the ledge's outboard edge (mm)
assert FP_BRAKE_SEAT_TAP_EDGE >= 2 * 4, "toggle seat ledge: the clamp's M4 taps keep >= 2D edge distance"
FP_RAIL_BRAKE_LEDGE_H = 13  # BL/BR toggle brake: seat-ledge top (= clamp base underside) above the top-flange top (mm) — the
                            # spindle's neoprene tip lifts ~6mm under the ledge on release; the ledge stands proud of the carriage-plate top
FP_LOCK_LEVER_ARM   = 45   # handle length (mm) — 6267T43
FP_BRIDGE_SCREW_YD_BOT = (10, 25)     # left-rail lift-out L bracket → the STUB's bottom flange: 2× M6 flat-head, Yd from the cut
FP_BRIDGE_SCREW_L      = 12           # their length (93395A354) (mm): down through the 5.08 flange into M6 taps in the ¼in L leg
FP_BRIDGE_SCREW_TAIL   = round(FP_BRIDGE_SCREW_L - FP_RAIL_WALL_T - FP_LIFT_L_T, 2)   # 0.57 — tip below the L leg: the leg is threaded full depth (mm)
assert 0 <= FP_BRIDGE_SCREW_TAIL < 2 and FP_LIFT_L_T >= 6, "lift-out L screws: full-depth thread ≥1d in the L leg"
FP_BR_SEAT_SCREW_YD    = (12, 37)     # rail end → seat: 2× M8 flat-head, Yd from the rail end
# J1 spacer (6061, between the carriage plate and the green Z way): the Z carriage's open face slides in the plane of the
# spacer's front face, so the spacer may be WIDER than the bar — wide enough for the 4× M8 J1 pattern.
FP_J1_SPACER_W         = 25.4         # spacer width along Yd (mm) — plain ¾ × 1in 6061 bar, centred on the green bar; narrower than the gap between the Z-carriage lips
FP_J1_SPACER_T         = 19.05        # spacer thickness along X (mm) — the bar's ¾in face, plate → green bar
FP_ZBAR_X              = CARRIAGE_PLATE_T / 2 + FP_J1_SPACER_T   # 22.2 — green bar's plate-side face from the carriage-plate centre (mm); the X stack of the cross-slides starts here
FP_J1_SCREW_L          = 20           # J1 M8 flat-head length incl. the head (mm): through the ¼in plate into the 6061 spacer
FP_J1_TAP_DEPTH        = 16           # J1 M8 tapped depth from the spacer's back face (mm)
FP_J1_SCREW_ENGAGE     = FP_J1_SCREW_L - CARRIAGE_PLATE_T   # 13.65 thread in the spacer
assert 1.5 * 8 <= FP_J1_SCREW_ENGAGE < FP_J1_TAP_DEPTH < FP_J1_SPACER_T, "J1 M8: ≥1.5d thread in 6061, blind in the spacer"
FP_ZBAR_SCREW_L        = 12           # green bar → spacer: M6 flat-head length incl. the head (mm)
FP_ZBAR_TAP            = 6.5          # its M6 thread in the spacer, from the bar's side (mm): the screw reaches 5.65
FP_ZBAR_DRILL          = 8            # its drill depth, with a bottoming tap (mm)
assert FP_ZBAR_SCREW_L - XSLIDE_BAR_T + 0.5 <= FP_ZBAR_TAP and FP_GUIDE_SCREW_L - FP_GUIDE_SPINE_T - CARRIAGE_PLATE_T + 0.5 <= FP_GUIDE_SCREW_TAP, "spacer taps: 0.5mm of thread past each screw's tip"
assert FP_J1_SPACER_T - FP_ZBAR_DRILL - FP_GUIDE_SCREW_DRILL >= 1.5, "J1 spacer: metal between the floors of the M6 and M4 holes, which stand 3mm apart at the top corners"
FP_ZBAR_YD             = 28           # green-bar centreline (= the J1 column) past the corner's backing-side Y `ty` (mm) — sets the whole Y stack of the cross-slides
FP_J1_COL_X            = FP_ZBAR_YD - FP_SKATE_YC + CARRIAGE_PLATE_W / 2   # 43 — J1 column from the carriage plate's frame-side edge (mm)
FP_J1_SPACER_L         = 148         # spacer length (mm) — 4 cut from ONE 24in bar (McMaster 8975K624: 4×148 + kerf = 601 < 610)
FP_ZKEEP_LIP_T         = 3.0          # Z carriage is a C: lips this thick behind the green bar's edges (mm)
FP_ZKEEP_LIP_W         = 5.0          # lip overlap behind each bar edge (mm)
FP_ZKEEP_CLR           = 0.4          # running clearance between the lips and the bar's back face (mm)
XSLIDE_Z_CARR_W = round(XSLIDE_Z_STOCK_IN[0] * 25.4 - FP_ZKEEP_CLR - FP_ZKEEP_LIP_T, 2)   # 15.65 — Z carriage body across X, from its open face (the green bar's
                                      # outboard face) to its inboard face (mm): the ¾in bar less the lips + their running clearance
assert XSLIDE_Z_CARR_W - XSLIDE_Z_SLOT_W >= 5, 'Z carriage inboard wall: room for the M6 Z-lock thread + the J2 fillet'
assert XSLIDE_X_CARR_H - XSLIDE_X_CARR_FILM - XSLIDE_BAR_W >= 2.5, 'X carriage far wall behind the purple bar'
assert XSLIDE_X_NOTCH_D > FP_HANGER_T, 'hanger seats inside the X-carriage notch'
FP_J1_SPACER_TRIM = 2   # J1 spacer bottom above the carriage-plate bottom (mm) — the spacer hangs level with the plate
FP_ZBAR_SCREW_Z        = (55, 97, 139)  # green bar → spacer: 3× M6 flat-head on the bar centerline, from the bar's outer end (inside the spacer at top AND bottom corners)
                                 # Z DATUM: it hangs from the keeper (the topmost feature) and extends DOWN
                                 # CARRIAGE_PLATE_H toward the film corner — the SAME part at all 4 corners;
                                 # at a TOP corner it grows into the film (not up past the rail), so the 185mm
                                 # plate clears the ceiling (top ~37mm under the lid). Single-sources the 2D
                                 # hole pattern (Sheet 3) + the 3D carriage-plate placement so they can't drift.
# 4 SHORT STUB axles (Ø SKATE_AXLE_OD) at ±SKATE_ROLLER_SP/2 (Yd) × 2 rows (load / keeper).
FP_J1_SCREW_Z = (18, 37, 74)    # J1: 3× M8 in ONE column on the bar centreline, from the spacer bottom (mm) — between the M6 bar screws at top and bottom corners alike (≥10mm between centres, the model asserts it), clear of the plate's lower axle row; the lowest 20mm from the plate edge so its Ø18 csk rim keeps 11mm
FP_ZLOCK_OFFSET = 11   # Z-lock stud offset from the green bar centreline (toward the pinhole), clear of the Ø12 M6 bar-screw heads (mm)
FP_ZLOCK_Y      = 16   # Z-lock M6 tap from the Z carriage's front face (mm, whole) — lands ~11mm off the green bar centreline
FP_XLOCK_FROM_FILM = 29  # X-lock M6 tap from the X carriage's film-side face (mm, whole) — on the purple bar's centre (29.1)
# The lever stud passes a hole in the UHMW pad and grips the bar. All three are cut to one length: the longer reach
# (carriage wall + pad) + 1mm, so the hub never bottoms on the carriage before the stud is tight.
FP_XLOCK_REACH = round(XSLIDE_X_SLOT_WALL + XSLIDE_UHMW_T, 2)    # 8.2 — X carriage face → purple bar (mm)
FP_ZLOCK_REACH = round(XSLIDE_Z_CARR_W - XSLIDE_BAR_T, 2)        # 9.3 — Z carriage inboard face → green bar (mm)
FP_LOCK_STUD_L = math.ceil(2 * (max(FP_XLOCK_REACH, FP_ZLOCK_REACH) + 1)) / 2   # 10.5 — stud cut from 16mm (mm)
FP_LOCK_PAD_HOLE_D = 7                                           # clearance hole in the pad (mm)
assert FP_LOCK_STUD_L < 16, "lock lever stud: longer than the 6267T43's"
# Corner U-joint mount — LASER/WATERJET-CUT ¼in 304 FLAT L-GUSSET, lying flat on the film-frame back,
# both arms coplanar in the frame plane (parts.py corner-l-plate; was a press-brake 6×8 L-plate until
# 2026-09-05, then a stock 4×4×¼ bent ANGLE until 2026-10-21 — the bent leg fouled the cross-slide/carriage
# packaging, so the mount is now a FLAT L-plate with both legs in the frame plane). LEG/CUT define the L: two
# 100mm arms, 150mm overall span, ¼in thick — a laser/waterjet DXF profile in metric (only the plate is imperial stock).
CORNER_PLATE_LEG = 100     # L-gusset arm width (mm)
CORNER_PLATE_CUT = 150     # L-gusset overall span along each frame member (mm)
CORNER_PLATE_T   = 6.35    # plate thickness (mm) = 1/4"
FP_ACM_SCREW_L    = 12     # ACM → frame M4 flat-head through-bolt (92010A222) (mm): flush in the ACM's image face, nyloc behind the ⅛in frame leg
FP_ACM_NUT_H      = 5      # M4 nyloc height (93625A150) (mm)
FP_ACM_HOLE_D     = 4.5    # clearance hole through the ACM + the frame leg, 90° countersunk in the ACM (mm)
FP_ACM_SCREW_TAIL = round(FP_ACM_SCREW_L - DIBOND_T - FP_ANGLE_T - FP_ACM_NUT_H, 2)   # tip past the nyloc (mm)
assert FP_ACM_SCREW_TAIL > 0, "ACM screw: the thread must run right through the nyloc"
FP_ACM_SCREW_IN   = 25     # ACM-screw hole row: from the angle's heel (outer face), on the flat leg behind the ACM, under the magnet strip (mm)
FP_ACM_SCREW_END  = 200    # first/last ACM-screw hole from each member end — clear of the corner gusset (CORNER_PLATE_CUT) (mm)
FP_ACM_SCREW_PITCH_MAX = 300   # ACM-screw spacing ceiling along each member (mm)
assert FP_ACM_SCREW_END > CORNER_PLATE_CUT


def fp_acm_screw_xs(member_l):
    """ACM-screw hole positions along one frame member, from its end (mm): evenly spaced, ≤ FP_ACM_SCREW_PITCH_MAX."""
    span = member_l - 2 * FP_ACM_SCREW_END
    n = math.ceil(span / FP_ACM_SCREW_PITCH_MAX) + 1
    return [round(FP_ACM_SCREW_END + i * span / (n - 1), 1) for i in range(n)]


FP_ACM_SCREW_N_TOP  = len(fp_acm_screw_xs(FP_FRAME_W))    # top member (the bottom member carries none)
FP_ACM_SCREW_N_SIDE = len(fp_acm_screw_xs(FP_FRAME_H))    # each side member
FP_ACM_SCREW_N      = FP_ACM_SCREW_N_TOP + 2 * FP_ACM_SCREW_N_SIDE
CORNER_PLATE_HOLE_EDGE = 25    # J5 bolts: from the gusset's outer (frame-heel) edge, on the 2in frame leg (mm) — 75mm to the arm's inner edge, 16mm end distance at the far bolt
CORNER_PLATE_HOLE_SP   = 38     # J5 bolt pair spacing along each arm (mm)
CORNER_PLATE_HOLE_P0   = 96     # J5 first bolt of each pair, from the frame corner along its arm (mm); 2nd at +HOLE_SP
FP_J5_SCREW_L, FP_J5_SUNK = 10, 0.5   # M6×10 flat-head (92125A234); its head sits this far below the gusset's back face (mm)
FP_J5_TIP = round(FP_J5_SCREW_L + FP_J5_SUNK - CORNER_PLATE_T - FP_ANGLE_T, 2)   # 0.97 — tip past the frame leg, into the ACM
# Relief for the tip: blind from the ACM's back, so the image-side skin stays whole and light-tight.
FP_J5_RELIEF_D, FP_J5_RELIEF_DEPTH = 8, 2
assert FP_J5_RELIEF_DEPTH >= FP_J5_TIP + 0.5 and FP_J5_RELIEF_DEPTH <= DIBOND_T - 1
# Corner joint = super-swivel ROD END (McMaster 6960T25, datasheet 6960T251) — replaces the Belden U-joint + spin bushing +
# collar + keyed stubs (2026-12-12). The bolt through the ball lies on the TILT axis (rotation about it is unlimited), so
# the ±32.5° ball cone only takes swing: max 28.0° over every on-rail pose. The joint centre stays FP_UJ_INSET in.
FP_ROD_END_SWIVEL    = 65      # max ball swivel, total (deg) → ±32.5°
FP_ROD_END_EYE_OD    = 38.1    # eye Ø (mm) = 1.500in
FP_ROD_END_HOUSING_T = 11.5    # housing thickness (mm) = 0.4531in
FP_ROD_END_BALL_OD   = 28.6    # ball Ø (mm) = 1.125in
FP_ROD_END_BALL_W    = 31.75   # ball width incl. the extended races (mm) = 1.250in
FP_ROD_END_RACE_OD   = 19.0    # extended-race Ø (mm, est — not on the datasheet)
FP_ROD_END_THREAD    = 12.7    # shank ½-20 UNF (mm)
FP_ROD_END_THREAD_START = 25.4 # thread start from the ball centre (mm) = 2.625 − 1.625in
FP_ROD_END_CTR_LEN   = 66.7    # ball centre → shank end (mm) = 2.625in
FP_ROD_END_BOOT_D    = 43.4    # boot 2435N203 Ø (mm) = 1.71in
FP_ROD_END_BOOT_W    = 39.1    # boot width (mm) = 1.54in — must fit between the clevis legs
FP_ROD_END_BOLT_D    = 12.7    # ½in bolt through the ball (on the tilt axis)
# Clevis = a 36mm ring of 2 × 2in × 0.18in 304 square tube (McMaster 89825K87) with one wall cut off → a U; its base
# bolts to the corner gusset (2× M6×20 flat-head from the image side, nylocs inside the U, clear under the boot).
FP_CLEVIS_W   = 50.8    # outside width (mm) = 2in
FP_CLEVIS_T   = 4.57    # wall (mm) = 0.18in
FP_CLEVIS_LEN = 36      # ring length = the clevis depth along Z (mm)
FP_CLEVIS_BOLT_H  = 36  # rod-end bolt (tilt axis) above the clevis base underside = the gusset's back face (mm); the shank's set in the hanger takes up the rest
FP_CLEVIS_SCREW_X = 13  # base screws at ±this from the joint centre (mm) — nylocs clear the rod-end housing (±5.75) and the legs (±20.8)
FP_CLEVIS_LEG_H   = 48  # legs cut down from the tube's 2in to this, from the base underside (mm) — with the R end, the leg tips clear the X-carriage hanger ≥10mm over the whole tilt × swing envelope (2026-12-14 true-shape sweep: 12mm)
FP_CLEVIS_END_R   = FP_CLEVIS_LEG_H - FP_CLEVIS_BOLT_H   # 12 — leg end radiused about the bolt-hole centre, blended tangent into the leg sides


def clevis_leg_profile(n=12):
    """The clevis leg outline in (height from the base underside, across the 36mm ring length from its centre):
    square sides up to the bolt centre, then straight lines tangent to the R end about the bolt-hole centre."""
    import math as _m
    h, r, half = FP_CLEVIS_BOLT_H, FP_CLEVIS_END_R, FP_CLEVIS_LEN / 2
    t = _m.asin(r / half) if half > r else _m.pi / 2              # tangent point angle off the leg axis (T·P = r²)
    pts = [(0, -half), (h, -half)]
    for k in range(n + 1):
        th = -t + 2 * t * k / n
        pts.append((h + r * _m.cos(th), r * _m.sin(th)))
    return pts + [(h, half), (0, half)]

# ── Pinhole disc holder (front board) — replaces the retired tilt-swing mechanism ─────────────
# The interchangeable Ø80 carrier is clamped against a neoprene light-seal washer by a circular
# retaining ring held with 4 flanged socket head screws. The SAME holder takes a pinhole board OR a large-format
# LENS BOARD: the Ø80 carrier + Ø65 aperture accept a Copal/Compur 0 (34.6mm), 1 (41.6mm) or 3
# (61.5mm) shutter board hole. Boards swap in seconds. No tilt/swing — tilting a pinhole board is
# optically inert (the image is a central projection through the pinhole POINT); all perspective
# control lives in the film-plane mechanism. The former FRONT_BOARD_*/TSB_* geometry are retired
# with it, and this holder supersedes the standard Ø600 interchangeable pinhole/lens plate.
# The FRONT PLATE is two WATERJET-CUT 6061-T6 flat plates from imperial stock (no lathe): an aperture plate (B,
# against the adapter) carrying the straight light bore, and a seat plate (A, camera side) whose through-hole IS the
# carrier seat — B's face is the seat floor. A full-face neoprene gasket seals B to the adapter (no O-ring groove).
# Remaining fab: tap A's 4 ring-screw holes, deburr, anodize.
PDH_PLATE_OD      = 7 * 25.4         # 177.8 — Ø7in round front plates (A + B), waterjet
PDH_PLATE_A_T     = 0.25 * 25.4      # 6.35 — seat plate (1/4in 6061-T6): its Ø82 hole is the carrier seat
PDH_PLATE_B_T     = 0.375 * 25.4     # 9.525 — aperture plate (3/8in 6061-T6): the straight light bore
PDH_PLATE_T       = PDH_PLATE_A_T + PDH_PLATE_B_T   # 15.875 — the two-plate front plate
PDH_MOUNT_BC      = 150   # mount bolt circle to the wall-frame adapter
PDH_MOUNT_N       = 4     # 4× M6 mount bolts
PDH_MOUNT_D       = 7     # M6 clearance hole (both plates + gasket)
PDH_GASKET_T      = 3 / 32 * 25.4    # 2.381 — full-face neoprene gasket, B → adapter (free thickness): conforms to the
                                     # as-welded adapter face
PDH_GASKET_SET    = 0.15             # installed compression under the 4 mount screws (McMaster 1370N342 50A neoprene, 0.094in ±0.016 = ±0.4mm sheet, ~1.3 MPa face
                                     # load) — an estimate: ±0.2mm here moves the pinhole by an optically irrelevant amount
PDH_GASKET_T_INST = round(PDH_GASKET_T * (1 - PDH_GASKET_SET), 2)   # 2.02 — as clamped: sets the pinhole position
PDH_GASKET_ID     = 125   # gasket bore — clears the adapter's Ø120 aperture, inside the Ø150 bolt circle's Ø7 holes
PDH_MOUNT_BOLT_L  = 25    # M6 pan-head screw length, plate → adapter (McMaster 92005A430, zinc — the ply-mount pack)
PDH_MOUNT_WASHER_T = 1.6  # M6 flat washer under each head (McMaster 93475A250)
PDH_MOUNT_WASHER_OD = 12
PDH_MOUNT_HEAD_D  = 12    # M6 pan head Ø × height (ISO 7045, 92005A430 datasheet)
PDH_MOUNT_HEAD_H  = 4.6
PDH_APERTURE      = 72    # Ø straight light bore in plate B — clears a Copal 3 (65mm) shutter barrel with margin
PDH_DISC_OD       = 80    # interchangeable carrier Ø — a pinhole board OR a Copal 0/1/3 lens board
PDH_DISC_SEAT_D   = 82    # Ø carrier seat — the through-hole in plate A (the Ø80 carrier has a 1mm radial gap; waterjet ±0.15 is ample)
PDH_DISC_SEAT_DEP = PDH_PLATE_A_T   # 6.35 — seat depth = plate A: positively locates the carrier and REACTS the
                          # cantilevered weight/moment of a large-format lens (the ring only clamps axially)
PDH_WASHER_OD     = 82    # neoprene light-seal washer OD — the carrier presses against it
PDH_WASHER_ID     = PDH_APERTURE  # washer bore = aperture — clears the shutter barrel; can't drift
PDH_WASHER_T      = 1 / 16 * 25.4   # 1.5875 — 1/16in neoprene washer (compresses to seal)
PDH_DISC_T        = 5     # carrier thickness: ALL carriers (pinhole board OR lens board) are this one Ø80×5 disc —
                          # uniform seating, positive clamp
PDH_SHIM_OD       = 20    # pinhole shim Ø, cut from 0.002in full-hard aluminum shim stock (McMaster 9708K52)
PDH_SHIM_T, PDH_SHIM_T_MAX = 0.05, 0.1   # shim thickness (mm), 0.002in stock, and the most accepted: a thicker one dims the edges of the picture
PDH_DISC_PROUD    = round(PDH_DISC_T + PDH_WASHER_T - PDH_DISC_SEAT_DEP, 2)   # 0.24 — the carrier stands proud of plate A
assert 0.1 <= PDH_DISC_PROUD <= 0.6, "carrier must stand just proud on the washer so the ring compresses the seal"
PDH_RING_OD       = 120   # circular retaining ring OD (6061-T6) — houses the screws on Ø100 with ~10mm outer edge margin
PDH_RING_ID       = 70    # ring bore — smaller than the carrier OD so it clamps the rim; clears the light path
PDH_RING_T        = 0.25 * 25.4   # 6.35 — 1/4in 6061-T6 ring, waterjet (straight Ø70 bore)
PDH_RS_N          = 4     # 4 screws hold the ring down
PDH_RS_PCD        = 100   # ring-screw bolt circle — taps 9mm clear of the Ø82 counterbore wall (≥1.5×M6 edge distance)
PDH_RS_D          = 6     # M6 flanged socket head screws, black-oxide alloy steel, class 12.9 (McMaster 92235A238)
PDH_RS_L          = 16    # length under the head (mm)
PDH_RS_HEAD_D, PDH_RS_HEAD_H, PDH_RS_FLANGE_D, PDH_RS_KEY = 10, 6, 12.5, 5    # head Ø · height with its flange · flange Ø · hex socket (mm), all off its drawing
PDH_RS_FLANGE_T   = 1.2   # flange thickness (mm): scaled off the drawing, which gives it no size
assert PDH_RS_FLANGE_D - (PDH_RS_D + 1) >= 4, "the flange bears on at least 2mm of the ring all round its hole"
PDH_RS_B_CLR      = 7     # Ø clearance holes in plate B under each ring-screw tap — the M6 × 16 screw runs past plate A
PDH_RS_STUD_IN_B  = round(PDH_RS_L - PDH_RING_T - PDH_DISC_PROUD - PDH_PLATE_A_T, 2)   # 3.06 — stud tail into plate B's clearance hole
assert 0 < PDH_RS_STUD_IN_B < PDH_PLATE_B_T and PDH_PLATE_A_T >= 0.8 * PDH_RS_D, "ring screw: full thread in plate A, tail inside plate B"
# Pinhole carrier light bore: the aluminum shim bonds over the bore on the carrier's CAMERA face; the bore is
# a countersink opening toward the scene, so the 5mm carrier does not clip the cone of light (a straight Ø6 bore cut off
# everything beyond ~21° off-axis). What the whole holder passes is traced by src/cad/image_light.py.
PDH_CARRIER_BORE  = 3     # Ø bore at the shim (camera) face — > the pinhole, inside the shim footprint
PDH_CARRIER_CSK   = 120   # countersink included angle (°), a stock cutter — wider than the holder's other parts pass, so it lights the most of a film rolled forward
PDH_CLEAR_CONE    = 100   # cone (°) that the screw heads, bores and wall cut must leave clear all round: 50° from the axis, past the 45.6° corners of the racked-back film
PDH_CARRIER_CSK_D = round(PDH_CARRIER_BORE + 2 * PDH_DISC_T * math.tan(math.radians(PDH_CARRIER_CSK / 2)))  # = 20 at the scene face (20.3 exact; the csk is called up to a whole Ø)
# The ring screws stand inboard of the ring's rim: the light must pass their inner edge.
PDH_RS_RAY_DEG    = math.degrees(math.atan((PDH_RS_PCD / 2 - PDH_RS_FLANGE_D / 2) / (PDH_RING_T + PDH_RS_HEAD_H + 0.5)))   # 73.6°, taking the flange's full Ø up to the head's top
assert PDH_CARRIER_CSK >= PDH_CLEAR_CONE, "the carrier clips the clear cone"
assert PDH_RS_RAY_DEG > 66, "the ring screws shade light that the carrier passes"
assert (PDH_MOUNT_BC - PDH_MOUNT_WASHER_OD - PDH_RS_PCD - PDH_RS_FLANGE_D) / 2 >= 2, "the ring screws foul the mount-screw heads"
# Wall-frame adapter — the flat steel plate welded to the interior crests of the corrugated pinhole wall (a long side wall); the Ø180 front plate
# bolts to it (4× M6 @ PDH_MOUNT_BC). It presents the machined flat datum; every alignment starts here.
PDH_ADAPT_OD      = 340   # adapter plate Ø (A36 steel, welded to the wall crests): the shutter's pipe stands on it, inside its rim
PDH_ADAPT_T       = 0.25 * 25.4   # 6.35 — 1/4in A36 hot-rolled plate (imperial stock)
PDH_ADAPT_APT     = 120   # adapter aperture Ø — clears the clear cone (pdh_ray_r)
PDH_WALL_APT      = 276   # aperture cut through the corrugated container wall: the shutter's pipe passes it with a welding gap
assert (PDH_WALL_APT - PDH_MOUNT_BC - 6) / 2 >= 5, "the wall cut stands at least 5mm clear of the adapter's M6 holes"
assert (PDH_ADAPT_OD - PDH_WALL_APT) / 2 >= 30, "at least 30mm of wall behind the adapter's rim"
# Mount-bolt grip: thread in the tapped adapter = length − washer − plates − gasket. It must reach ≥0.8·D (4.8mm for
# M6) with the gasket free, and must not pass the adapter's wall-side face with the gasket clamped.
PDH_MOUNT_ENGAGE  = round(PDH_MOUNT_BOLT_L - PDH_MOUNT_WASHER_T - PDH_PLATE_T - PDH_GASKET_T, 2)   # = 5.14 (gasket free)
PDH_MOUNT_ENGAGE_MAX = round(PDH_MOUNT_BOLT_L - PDH_MOUNT_WASHER_T - PDH_PLATE_T - PDH_GASKET_T_INST, 2)   # = 5.5 (clamped)
assert 0.8 * 6 <= PDH_MOUNT_ENGAGE and PDH_MOUNT_ENGAGE_MAX <= PDH_ADAPT_T, f"M6×{PDH_MOUNT_BOLT_L} mount bolt: {PDH_MOUNT_ENGAGE}–{PDH_MOUNT_ENGAGE_MAX}mm of thread in the {PDH_ADAPT_T}mm adapter"

# Pinhole optics — the pinhole sits in the shim on the carrier's camera face, inboard of the wall's interior
# face by the adapter + clamped gasket + plate B (the seat floor) + washer + carrier stack. Rounded to 0.1mm: the
# two neoprene layers compress, so a finer figure means nothing.
PH_INBOARD = round(PDH_ADAPT_T + PDH_GASKET_T_INST + PDH_PLATE_T - PDH_DISC_SEAT_DEP + PDH_WASHER_T + PDH_DISC_T, 1)   # = 24.5mm
PH_WALL_F = C_WID - PH_INBOARD                    # pinhole → far wall = 2337.5mm (geometry only; the film can't reach it)
PH_RAIL_DX     = PH_X - RAIL_X_L                           # 2182 — pinhole to either pair of film rails along X (it stands halfway)
PH_OVER_BOT_SEAT = PH_H - (FP_RAIL_ZC_BOT - FP_RAIL_WEB / 2)      # 1021.5 — pinhole above the bottom rails' seats
PH_UNDER_TOP_RAIL = FP_RAIL_ZC_TOP - PH_H                  # 1046.5 — pinhole below the top rails' center line
FP_F_MAX  = FP_Y - PH_INBOARD                     # pinhole → film surface with the plane racked to the far rail limit = 2237.5mm
PH_F   = FP_F_MAX                                 # optical focal length (film at the far rail limit)
PH_D   = 2.15                                     # pinhole Ø (mm) — design value
PH_D_RAYLEIGH = round(1.9 * math.sqrt(PH_F * 550e-6), 2)   # Rayleigh optimum d = 1.9√(fλ), λ=550nm, at PH_F → 2.11
PH_D_QUAD     = round(1.56 * math.sqrt(PH_F * 550e-6), 2)  # quadrature-minimum d = 1.56√(fλ) at PH_F → 1.73
PH_FNO = round(PH_F / PH_D)                       # f/1041
PDH_PINHOLE_D = PH_D                              # standard carrier pinhole Ø
PH_D_ALTS = (1.5, 3.0)                            # the interchangeable set's other two carriers: sharper · brighter (mm)
# Pinhole resolution (Young, "Pinhole Imagery," Am. J. Phys. 40:715, 1972): normalized focal length
# φ = fλ/s² (s = radius); the measured two-point resolution limit R (in units of s) is ≈0.8 near φ ≈ 1.
PH_PHI          = round(PH_F * 550e-6 / (PH_D / 2) ** 2, 2)                        # = 1.06
YOUNG_R_MIN     = 0.8    # measured normalized resolution limit at φ ≈ 1 (Young 1972, Fig. 7)
PH_RES_MM       = round(YOUNG_R_MIN * PH_D / 2, 2)                                 # = 0.86mm two-point limit at ∞
PH_SHARP_VIEW_M = round(PH_RES_MM * 3438 / 1000, 1)                                # = 3.0 m — nearer viewers resolve the blur (1 arcmin)
PH_RES_LPMM     = round(1 / (2 * PH_RES_MM), 2)                                    # = 0.58 lp/mm (line pair = 2 × limit)
FOV_H_DEG       = round(2 * math.degrees(math.atan((FP_IMAGE_W / 2) / PH_F)))     # horizontal field of view across the image
FOV_V_DEG       = round(2 * math.degrees(math.atan((FP_IMAGE_H / 2) / PH_F)))     # vertical field of view across the image
# Silver-gelatin RC paper reference exposure at the pinhole (the comparison baseline the lens/material
# reports scale from): Sunny-16 ISO 100 film time scaled to paper speed, then Schwarzschild-corrected.
PAPER_ISO          = 6      # Ilford Multigrade RC effective daylight speed (Stroebel et al. 2009)
SCHWARZ_P          = 0.85   # Schwarzschild exponent, RC paper at long exposures
PAPER_EXP_CALC_S   = (PH_FNO / 16) ** 2 / 100 * 100 / PAPER_ISO                    # = 769 s
PAPER_EXP_CALC_MIN = round(PAPER_EXP_CALC_S / 60, 1)                               # = 12.8 min
PAPER_EXP_CORR_S   = round(PAPER_EXP_CALC_S ** (1 / SCHWARZ_P))                    # = 2,484 s
PAPER_EXP_CORR_MIN = round(PAPER_EXP_CORR_S / 60)                                  # = 41 min
PAPER_RECIP_X      = round(PAPER_EXP_CORR_S / PAPER_EXP_CALC_S, 2)                 # = 3.23× reciprocity penalty
# Copal/Compur lens-board hole diameters (drilled in the Ø80 carrier for a large-format shutter)
PDH_LENS_COPAL0   = 34.6  # Copal / Compur 0 board hole
PDH_LENS_COPAL1   = 41.6  # Copal / Compur 1 board hole
PDH_LENS_COPAL3   = 65.0  # Copal / Compur 3 board hole (standard; Compur 3 = 65.0 too)

# ── Derived display figures (COMPUTED from their inputs so the prose figures can't drift) ────
# These appear hand-computed across many reports; deriving them here (and registering as facts)
# means a focal-length or film-size change ripples to every doc that restates them.
IMAGE_AREA_M2        = round(FP_IMAGE_W * FP_IMAGE_H / 1e6, 2)                     # active image (the muslin)
IMAGE_AREA_SQFT      = round(FP_IMAGE_W * FP_IMAGE_H / 1e6 * 10.7639)              # active image (the muslin)
XSLIDE_N        = 8     # 2 cross-slides (X + Z) per corner × 4 corners (firm per fp-corner-blueprint-spec; injected via component-dependency-map cdm:XSLIDE_N)

# ── Equipment zones ───────────────────────────────────────────────────────────
ZONE_L_END   = FP_X_L    # left zone right boundary X  (= 260mm)  [rev6: was 625]
ZONE_R_START = FP_X_R    # right zone left boundary X  (= 4649mm) [was 4019]

# ── Optical cone helper ───────────────────────────────────────────────────────
def cone_left(y):
    """X coordinate of cone left boundary at depth y from the pinhole wall (apex at the pinhole, PH_INBOARD)."""
    return PH_X - (PH_X - FP_X_L) * max(y - PH_INBOARD, 0) / (FP_Y - PH_INBOARD)

def cone_right(y):
    """X coordinate of cone right boundary at depth y from the pinhole wall (apex at the pinhole, PH_INBOARD)."""
    return PH_X + (FP_X_R - PH_X) * max(y - PH_INBOARD, 0) / (FP_Y - PH_INBOARD)

# ── Hinged panel — stepped profile (rev 8: housed revolving-door light lock) ──
# rev 8.1: drum, housing, and corner core plates switched from steel to 3mm
# 5052-H32 ALUMINUM to roughly halve the panel+drum mass (~488 → ~286 kg).
# Steel retained for the center RHS frame, seal lips, and bearing stub shafts.
# rev 11: the panel SKINS switched from 18mm marine plywood to HDPE plastic
# sheet (same material as the drum/housing), set in U-channels on the frame faces.
# The frame ENVELOPE is unchanged (40mm corner / 120mm center); only the skin
# material + thickness change, dropping ~44 kg (see hinged-panel-report §2.4–2.5).
# EXCEPTION: an 18mm plywood band stays on the Fan B corner (bottom up to
# PANEL_FAN_BAND_Z) for rigid fan/duct mounting + screw retention.
# Corner zones (Yd=0–653 and Yd=1709–2362): thin framed panel, HDPE skins.
# Center zone (Yd=653–1709): full RHS frame housing the Ø800 light-trap housing.
# rev (2026-07-22): skin firmed to 1/8" (3.18mm) black HDPE — US Plastics 46684
# (nearest imperial stock; all light-lock plastic now one weld-compatible material).
PANEL_CORNER_T    = 40    # FIXED left box + fixed ply depth (mm); the swinging corner bays are HP_CORNER_ENV_T (2×2 frame + floating skins)
PANEL_CENTER_T    = 120   # center zone ENVELOPE thickness (mm) — HDPE skin + 84mm RHS frame + HDPE skin
PANEL_STEP        = PANEL_CENTER_T - PANEL_CORNER_T  # = 80mm step depth
PANEL_SKIN_T      = 3.18  # panel skin thickness (mm) — 1/8" black HDPE (US Plastics 46684; rev11 was 18mm ply, nom 1/8″ HDPE), U-channel set
PANEL_FAN_PLY_T   = 18    # plywood fan-mount band thickness (mm) — local to the Fan B corner only — reserved (spec; band drawn with a literal)
PANEL_FAN_BAND_Z  = 1225  # ply band top Z (AFF) = FAN_B_H(700) + FAN_DIAM/2(75) + 450; literal — fan consts defined below (rises with the 2026-08-31 Fan B +100mm raise)
PANEL_CORNER_YD_L = 653   # corner-to-center transition, near side (mm) [rev8: widened]
PANEL_CORNER_YD_R = 1709  # center-to-corner transition, far side (mm)  [rev8: widened]
PANEL_CENTER_W    = PANEL_CORNER_YD_R - PANEL_CORNER_YD_L  # = 1056mm center zone width
# Container side-wall corrugation depth — the grip a wall through-bolt spans (peak-to-valley + skins).
# ISO side walls are ~25mm (1"), 25–30mm range; end walls ~36mm trapezium (1.6/2.0mm sheets). Wall
# through-bolts pass the long SIDE walls → design for the 30mm worst case and pad with flat washers
# if the actual container measures shallower. MEASURE the real container to confirm before ordering.
CONTAINER_CORRUGATION_DEPTH = 30   # mm — side-wall corrugation, conservative max of the 25–30mm ISO range
WALL_T            = CONTAINER_CORRUGATION_DEPTH   # container wall depth (mm) drawn as a solid block in the 3D models = the side-wall corrugation the wall bolts grip


# Pinhole shutter (pinhole disc holder Sheets 6 and 7): a pipe welded to the adapter passes the wall cut and ends level with the outer
# skin wherever the folds fall; a frame of three flat sheets on its outer end holds a dark slide that lifts out.
PSH_PIPE_OD, PSH_PIPE_T = 273.1, 4.19                     # 10in Schedule 10 steel pipe
PSH_PIPE_ID  = round(PSH_PIPE_OD - 2 * PSH_PIPE_T, 2)     # 264.72
PSH_PIPE_L   = CONTAINER_CORRUGATION_DEPTH                # cut to the fold depth measured on the container
PSH_PIPE_WELD = 3                                         # fillet leg, inside the pipe on the adapter
PSH_SHEET_T  = 1.52                                       # 16ga back and front sheets
PSH_GROOVE   = 3.18                                       # 1/8in spacer between them
PSH_SLIDE_T  = 2.03                                       # 0.080in 5052 aluminum
PSH_FELT_T   = 1.59                                       # 1/16in felt as bought
PSH_FELT_SET = round(PSH_GROOVE - PSH_SLIDE_T, 2)         # 1.15 — squeezed behind the slide
PSH_PROUD    = round(2 * PSH_SHEET_T + PSH_GROOVE, 2)     # 6.22 — how far the frame stands off the outer skin
PSH_BACK_D   = 269                                        # hole in the back sheet: a step on the pipe's end for the weld
PSH_OPEN_D   = 292                                        # hole in the front sheet and the felt
PSH_LAND, PSH_SPACER_W, PSH_HEAD = 15, 0.75 * 25.4, 30     # slide past the opening · 3/4in spacer bar · groove above the opening
PSH_PULL     = 60                                         # slide above the frame
PSH_SLIDE_W  = PSH_OPEN_D + 2 * PSH_LAND                  # 322
PSH_SLOT_W   = PSH_SLIDE_W + 2                            # 324 — between the side spacers
PSH_FRAME_W  = PSH_SLOT_W + 2 * PSH_SPACER_W              # 362.1
PSH_SLIDE_Z0 = -PSH_SLIDE_W / 2                           # heights from the optical axis: the slide's lower edge
PSH_FRAME_Z0 = PSH_SLIDE_Z0 - PSH_SPACER_W                # -180.05
PSH_FRAME_Z1 = PSH_OPEN_D / 2 + PSH_HEAD                  # 176
PSH_SLIDE_Z1 = PSH_FRAME_Z1 + PSH_PULL                    # 236
PSH_FRAME_H  = PSH_FRAME_Z1 - PSH_FRAME_Z0                # 356.05
PSH_SLIDE_H  = PSH_SLIDE_Z1 - PSH_SLIDE_Z0                # 397
PSH_LIFT     = PSH_FRAME_Z1 - PSH_SLIDE_Z0                # 337 — the slide is out
PSH_HAND_W, PSH_HAND_H, PSH_HAND_TOP = 90, 25, 15         # hand slot, and the metal left above it
PSH_SLIDE_R  = 5                                          # slide's corner radius
PSH_DRAIN    = 10                                         # gaps in the bottom spacer
PSH_SCREW_Z  = PSH_OPEN_D / 2 + PSH_HEAD / 2              # 161 — transport screw above the optical axis: in the groove above the opening, outside the light
PSH_SCREW_CLR = 5.5                                       # M5 clearance hole
PSH_SCREW_HEAD = (9.5, 2.75)                              # 31-MBI-5-12, M5 button head: diameter, height
PSH_HEAD_HOLE = 11                                        # hole in the front sheet: the screw's head passes it and bears on the slide
PSH_WELD_NUT = (10, 4)                                    # DIN 929 M5: across flats, height
PSH_NUT_HOLE = 7                                          # hole in the back sheet for the M5 weld nut's pilot (DIN 929)
PSH_LENS_ROOM = math.floor(PSH_PIPE_L + PSH_SHEET_T + PSH_FELT_SET + PDH_ADAPT_T + PDH_GASKET_T_INST + PDH_PLATE_B_T + PDH_WASHER_T)   # 52 — a lens in front of its board, slide shut
assert 2 <= PDH_WALL_APT - PSH_PIPE_OD <= 4, "the pipe passes the wall cut with a gap a weld can fill"
assert PSH_PIPE_ID / 2 - PSH_PIPE_WELD - (PDH_MOUNT_BC + PDH_MOUNT_D) / 2 >= 20, "the pipe's weld stands clear of the adapter's M6 holes"
assert PSH_PIPE_ID < PSH_BACK_D < PSH_PIPE_OD < PSH_OPEN_D, "the back sheet bears on the pipe's end; the felt and front sheet stand outside it"
assert PSH_FELT_SET < PSH_FELT_T, "the slide squeezes the felt"
assert PSH_SCREW_Z - PSH_WELD_NUT[0] >= PSH_PIPE_OD / 2 + PSH_PIPE_WELD, "the weld nut stands outside the pipe and its weld"
assert PSH_SCREW_Z - PSH_HEAD_HOLE / 2 - PSH_OPEN_D / 2 >= 5, "at least 5mm of front sheet below the transport screw's hole"

# Film flat: how far back it must stand for the pinhole to light the picture (Yd, mm; traced and checked by src/cad/image_light.py).
FP_LIT_FULL_YD, FP_LIT_CORNER_YD = 1300, 1100             # full light all over · no black corner


def pdh_ray_r(d):
    """Radius of the clear cone `d` mm scene-ward of the pinhole."""
    return PDH_CARRIER_BORE / 2 + d * math.tan(math.radians(PDH_CLEAR_CONE / 2))


# The straight bores of the waterjet holder pass the clear cone: plate B's Ø72 bore (its scene face), the gasket
# bore, the adapter aperture and the shutter's pipe and frame, each at its far (scene) end.
_PDH_D_B = PDH_DISC_T + PDH_WASHER_T + PDH_PLATE_B_T
for _d, _bore, _what in ((_PDH_D_B, PDH_APERTURE, "plate B bore"),
                         (_PDH_D_B + PDH_GASKET_T, PDH_GASKET_ID, "gasket bore"),
                         (_PDH_D_B + PDH_GASKET_T + PDH_ADAPT_T, PDH_ADAPT_APT, "adapter aperture"),
                         (_PDH_D_B + PDH_GASKET_T + PDH_ADAPT_T + PSH_PIPE_L, PSH_PIPE_ID, "shutter's pipe"),
                         (_PDH_D_B + PDH_GASKET_T + PDH_ADAPT_T + PSH_PIPE_L + PSH_PROUD, PSH_OPEN_D, "shutter's frame")):
    assert pdh_ray_r(_d) < _bore / 2, f"the clear cone clips the {_what}"
CONTAINER_WALL_SHEET_T = 1.6      # mm — side-wall Corten sheet; ONE sheet, folded into the corrugation
# Container top side rail + roof sheet — ASSUMED, MEASURE ON THE CONTAINER (docs/TODO.md): a 60 × 60 × 3 RHS along the top of
# each side wall, its outer face flush with the wall crests, the roof sheet lying on its top face (so the rail top is at
# the ceiling, the underside of the roof troughs). The square-tube rail + sheet-on-top arrangement: US 12,703,564 B2 Figs 1–2.
CONTAINER_TOP_RAIL, CONTAINER_TOP_RAIL_T = 60, 3
CONTAINER_ROOF_CORR_DEPTH, CONTAINER_ROOF_SHEET_T = 20, 2
# The rest of the container: NOMINAL until the container is measured (docs/build-checkpoints.md, checkpoint 2), then set here.
CONTAINER_EXT_L, CONTAINER_EXT_W, CONTAINER_EXT_H = 6058, 2438, 2591      # outside size, ISO 668 type 1CC (mm)
PSH_SKIN_TO_CASTING = (CONTAINER_EXT_W - C_WID) / 2 - CONTAINER_CORRUGATION_DEPTH      # 8 — outer skin to the line of the corner castings, assumed
assert PSH_PROUD < PSH_SKIN_TO_CASTING, "the shutter's frame stands inside the line of the corner castings"
CONTAINER_DOOR_END_X = -110                                               # outer face of the door end (mm)
CONTAINER_CAST_L, CONTAINER_CAST_W, CONTAINER_CAST_H = 178, 162, 118      # corner casting, ISO 1161 (mm)
CONTAINER_CAST_WALL, CONTAINER_CAST_PROUD = 28, 6                         # casting wall · its top above the roof (mm)
CONTAINER_MEMBER_PITCH = 305                                              # floor cross-member centers (mm)
CONTAINER_MEMBER_W, CONTAINER_MEMBER_H, CONTAINER_MEMBER_T = 45, 122, 4   # CIMC C-section: flange, height, sheet (mm)
CONTAINER_LOW_RAIL_H, CONTAINER_LOW_RAIL_T = 150, 4.5                     # bottom side rail (assumed, mm)
CONTAINER_POST_W, CONTAINER_POST_T = 50, 6                                # corner post across the container · its wall (assumed, mm)
TOP_RAIL_YD0 = C_WID + CONTAINER_CORRUGATION_DEPTH - CONTAINER_TOP_RAIL   # 2332 — far rail inner face (stands 30mm inboard of the wall flats)
TOP_RAIL_Z0  = C_HGT - CONTAINER_TOP_RAIL                                 # 2328 — rail underside
TOP_RAIL_NEAR_YD1 = C_WID - TOP_RAIL_YD0                                  # 30 — near (pinhole-wall) rail inner face, the mirror of the far rail
TOP_RAIL_NEAR_YD0 = TOP_RAIL_NEAR_YD1 - CONTAINER_TOP_RAIL                # -30 — near rail outer face (flush with the wall crests)
# Side-wall corrugation profile (ISO 20ft trapezoid, as electrical Sheet 9 draws it): outer crest flat · web (plan run) ·
# valley (the inner flat a wall bolt passes, its crush sleeve filling the hollow outside it). CONFIRM ON THE REAL WALL.
CONTAINER_CORR_CREST, CONTAINER_CORR_WEB, CONTAINER_CORR_VALLEY = 72, 68, 70
CONTAINER_CORR_PITCH = CONTAINER_CORR_CREST + 2 * CONTAINER_CORR_WEB + CONTAINER_CORR_VALLEY   # 278 — crest to crest
# Where the side walls' inner flats fall along X: PLACEHOLDER, one flat centered on the pinhole. MEASURE THE CONTAINER and set
# this before anything that lands on a wall is cut; the bracket stations below follow it.
CONTAINER_FLAT_X = PH_X
# Near + far walkway wall-bracket stations, each centered on an inner flat (its crush sleeves need a flat to bear on).
WALKWAY_BRACKET_XS = tuple(CONTAINER_FLAT_X + n * CONTAINER_CORR_PITCH for n in (-6, -5, -3, -1, 1, 3, 5, 6))   # 774 · 1052 · 1608 · 2164 · 2720 · 3276 · 3832 · 4110
WALKWAY_BRACKET_SPAN = max(b - a for a, b in zip(WALKWAY_BRACKET_XS, WALKWAY_BRACKET_XS[1:]))   # 556 — longest grate span between brackets
# Wall through-bolts cross the corrugation's hollow between the wall sheet and the exterior plate that
# bridges it. A steel crush sleeve fills that gap so the bolt preload clamps plate-sleeve-sheet-leg
# instead of collapsing the corrugation. Cut each sleeve to the MEASURED depth on install.
WALL_SLEEVE_OD = 25.4   # mm — 1in OD DOM steel tube
WALL_SLEEVE_ID = 15.9   # mm — 0.188in wall (SF ≥2 on the 90 N·m preload at mild-steel yield); clears the M12 shank
WALL_SLEEVE_L  = round(CONTAINER_CORRUGATION_DEPTH - CONTAINER_WALL_SHEET_T, 1)   # 28.4

# ── Rotating cargo-door panel — transport mode (rev 10: supersedes the B2 slide) ──
# The panel + drum + drum-cage assembly ROTATES ~56° about a VERTICAL pivot — the
# film-plane far-left upright, reused as a Ø89 CHS post — swinging the protruding Ø800
# light-trap bay inboard of the door plane so the ISO cargo doors can close. The panel
# is split into THREE zones: a FIXED LEFT strip (Yd0–PANEL_CUT_YD) + the SWINGING part
# (PANEL_CUT_YD→PIVOT_YD) + a FIXED FAR strip (PIVOT_YD→C_WID). The two LEFT film rails
# are removable (drop-in saddles) and the left walkway lifts out before the swing; a
# top+bottom wall-stay locks the swung assembly. Carried by the pivot post on a thrust
# collar + top/bottom hub bearings (no ceiling suspension, no slide).
# See docs/superpowers/specs/2026-06-08-cargo-door-rotating-panel-design.md.
# RETIRED with the slide: PANEL_SLIDE, HGR20 carriage rails, Destaco locks, the ceiling-
# rail suspension, the barrel hinges + swing-support caster.
SWING_LOCK_DEG = 56     # transport swing angle, locked (clears the door plane; the resulting
                        # clearance is computed as SWUNG_DOOR_CLEARANCE_MM, below)
PANEL_CUT_YD   = 180    # fixed-left-panel width / swing cut (mm) — 160 min to clear the near
                        # upright at Yd100, 180 for margin. Swinging part runs PANEL_CUT_YD→PIVOT_YD.
# Hinge-panel cam latches (McMaster 1619A74, ×2, interior face). Each mounts through a 6mm BRIDGE TAB
# welded (via a stand-off bar) to the leaf free-edge stile's interior face; the tab reaches back over the
# swing cut onto the fixed left box, so the cam hooks behind the box's interior flange (+ a strike doubler)
# through a vertical slot and draws the leaf outward onto its frame stop. 1619A74 grip ≤6mm, cam 45–55mm
# below the handle-side face (adjustable), 34mm reach (McMaster drawing).
HP_LATCH_YD      = PANEL_CUT_YD - 30   # 150 — latch axis Yd, over the fixed left box
HP_LATCH_ZS      = (500, 1900)         # latch heights (mm AFF) — comfortable standing operation
HP_LATCH_TAB_T   = 6                   # bridge tab thickness (within the 1619A74 0.24in grip)
HP_LATCH_STANDOFF = 13                 # stand-off bar thickness (X): stile interior face → bridge tab
HP_LATCH_CAM_D   = 50                  # face → cam bearing face (mid of the 45–55mm adjustment)
HP_LATCH_STRIKE_T = 4                  # strike doubler under the fixed box's interior flange
HP_LATCH_SLOT    = (18, 52)            # W × H vertical slot (ply + flange + doubler) the cam turns up into to release
# Transport-stay wall anchor (top + bottom): the near wall can't be welded to, so each stay eye
# reacts into an inside + outside plate pair bolted through the wall (4× M16). Shared by the 3D
# wall_anchors() and hingepanel Sheet 12 Detail D so the plate size + bolt pattern single-source.
LT_STAY_PLATE_HW = 75   # anchor plate half-width (mm) → 150×150 A36 plate (shrunk from 200×200 2026-09-28
                        # to clear the EP plywood backing at X1817; the stay force fell with the longer
                        # 1900mm couple arm, and the panel is vertically balanced, so 150×150 has ample margin)
LT_STAY_PLATE_T  = 12.7 # anchor plate thickness (mm) — 1/2in A36 flat bar (bending stress ~4 MPa; was 12mm S355)
LT_STAY_BOLT_OFF = 45   # M16 through-bolt offset from plate center (mm) → 90 square pattern (30mm edge dist kept)
LT_STAY_BOLT_D   = 16   # M16 through-bolt (mm)
LT_STAY_BOLT_HOLE_D = 17.5   # its hole in the anchor plates and the wall (mm)
LT_STAY_BOLT_L   = 90   # M16×90 — grip = 2 plates + sheet + crush sleeve; extra length absorbs corrugation-depth variation
LT_STAY_SLEEVE_OD = 34.9   # mm — 1-3/8in OD DOM steel tube (crush sleeve in the corrugation hollow)
LT_STAY_SLEEVE_ID = 22.2   # mm — 1/4in wall (SF ≥2 on the M16 preload at mild-steel yield); clears the M16 shank
# Stay EYE — ONE part, 4 off: an A36 mild-steel plate welded edge-on, lying HORIZONTAL (thin in Z) so the jaw pin stands
# vertical and the stay swings in plan about it. Two go on the CENTERS of the inside wall-anchor plates, two on the exterior
# face of the near bay top + bottom beams (Yd LT_STAY_PANEL_YD). A jaw is pinned at both ends, so each stay pushes as well as
# pulls. Sized to the 3001T514/714 jaw (5/8in pin, 0.938in inside width, 1.844in throat) and checked to AISC 360-16 D5
# (door_end_load.py, hingepanel report §5.2). Shared by the 3D frame_hooks()/wall_anchors()/stay_rods() and hingepanel Sheets 17/18.
LT_STAY_EYE_T    = 9.525   # 3/8in A36 flat bar: + two 1/4in spacer washers = 22.2mm in the 23.8mm jaw (1.6mm play)
LT_STAY_EYE_W    = 52      # eye width (X): hole center → side edge 26mm = 1.53× the hole Ø
LT_STAY_EYE_HOLE = 17      # Ø17 — clears the 5/8in (15.9mm) jaw pin (3001T714)
LT_STAY_TURN_L   = round(14.25 * 25.4)   # 362 — 2996T533 turnbuckle body length, 14-1/4in (datasheet) (mm)
LT_STAY_TURN_D   = 28      # turnbuckle body across, ~1-1/8in (mm)
LT_STAY_EYE_PIN  = 40      # pin center off the welded face: at the panel the jaw stands ~35° off the eye's axis and its ears still clear the face by ~15mm; short enough that 4 eyes nest in one 12in bar
LT_STAY_EYE_TIP  = 32      # pin center → eye tip (Yd): AISC D5.2 a ≥ 1.33·b_e (23.5 ≥ 23.3mm); inside the 46.8mm jaw throat
LT_STAY_EYE_L    = LT_STAY_EYE_PIN + LT_STAY_EYE_TIP   # 72 — projection off the welded face
LT_STAY_EYE_WELD = 6       # fillet leg (mm), all round the root onto the wall anchor's inside plate (E70, A36 → A36)
LT_STAY_EYE_WELD_PANEL = 3 # … and onto the bay beam: the most its 0.120in wall can take (E70)
assert 4 * LT_STAY_EYE_L + 3 * 3 <= 12 * 25.4, "the 4 stay eyes (3mm kerfs) no longer nest in one 12in bar"
# Wall-anchor heights (Z AFF, mm) — (bottom, top): the near-wall anchor plates + eyes (unchanged 2026-12-15 when the
# panel end moved to the bay beams; the stays slope a few mm to the beam centers, LT_STAY_Z).
LT_STAY_ANCHOR_Z = (310, 2210)
PIVOT_POST_OD  = 88.9   # pivot post OD (mm) — 3.500in OD × 0.250in wall welded mild-steel tube (Metal Supermarkets, 2026-12-17); carries the ~3.6kN·m swing cantilever, σ≈113 MPa
PIVOT_POST_T   = 6.35   # pivot post wall (mm) — 0.250in
PANEL_FLOOR_GAP   = 217   # gap between the center-zone leaf bottom edge and the floor (mm). RAISED 130→217
                          # (2026-08-29) to ride over the tallest FIXED obstacle in the swing path — the
                          # LEFT walkway's floor-leg cantilever POSTS (top Z115, bolted during the transport
                          # swing) — and the fixed tray rim (Z70). NOT tied to the drum: the drum cage limits
                          # (LT_CAGE_BOT / LT_CAGE_TOP) are their own inputs and the drum Z derives from them
                          # (2026-12-15). Derives PANEL_FLOOR_GAP_SIDE + the leaf frame / skins.
# (Derived swing geometry — PIVOT_X/PIVOT_YD/FAR_STRIP_YD0/DRUM_CAGE_* — is defined just
#  below, after the brace/drum/bay constants it reads from.)
# PANEL_SLIDE (the old 880mm slide travel) is fully retired (rev10) — all generators and
# models have migrated to the swing; no consumer remains.

# ── Left end zone — housed revolving-door light lock (rev 8) ─────────────────
# Personnel light lock in the hinge-panel center zone: a FIXED Ø800 housing with
# two opposed 80° openings (exterior face + interior face onto the walkway) and a
# single-opening C-shell drum (Ø864, ~Ø850 bore) rotating inside on SKF 6215
# bearings. No internal fins — light-tight by geometry (openings <90°, 180° apart,
# so the drum opening can never bridge both at once). Replaces the failed Ø750
# 4-fin drum. See light-trap-selection.md / hinged-panel-report.md §3.
DRUM_CX    = -420    # light-lock center X (mm) [rev9 B2: 0→-400; 2026-08-26: -400→-420 —
                     # re-centered in the FIXED drum cage (which is pinned by the walkway /
                     # swung-panel transport position / film-beam + cargo-door clearances).
                     # Housing interior edge now -20, clears the X=260 film-plane rail by ~170mm]
DRUM_D     = 800     # fixed housing OUTER diameter (mm) [rev8 Ø900; 2026-08-26: Ø900→Ø800 —
                     # REDUCED to fit inside the fixed cage with 31mm clearance (the Ø900 drum
                     # overhung the cage rails). Passage (80° sideways entry) ~555→~487mm; the
                     # interior loss is accepted; below the ≥700 aspiration, as before]
DRUM_R     = DRUM_D // 2                      # 400 — housing radius (visible footprint)
# (DRUM_H_LT — the drum cap-top Z — is DERIVED below, after the cage limits + hub stack:
#  the cage is the input, the drum fits inside it.)
LT_HOUSING_R   = DRUM_R   # 400 — fixed housing radius
LT_HOUSING_T   = 5        # housing wall (mm) — 3/16" UV-HDPE (US Plastics 46685, ≈5mm; modeled as 5) [rev9 B2: 3mm Al → 3/16" UV-HDPE plastic skin]
LT_RUN_GAP     = 16       # drum↔housing running gap (mm) — the 0.480in (12.2mm) 8813T426 brush holder + ≥3mm clearance
LT_DRUM_OR     = LT_HOUSING_R - LT_HOUSING_T - LT_RUN_GAP   # 379 — drum outer radius inside the housing bore (derived so it tracks the housing Ø)
LT_DRUM_T      = 3.18     # drum wall (mm) [rev9 B2: 3mm Al → 1/8″ HDPE; 2026-07-22: 1/8" HDPE, US Plastics 46684 — weld-compatible with the 3/16" HDPE housing]
LT_DRUM_OD     = 2 * LT_DRUM_OR                                   # 758 — drum outer diameter
LT_DRUM_BORE   = round(2 * (LT_DRUM_OR - LT_DRUM_T))              # 752 — clear standing bore
LT_OPENING_DEG = 80       # each opening arc, degrees (<90° for light-tightness). Drum = single 80° opening → a 280° C-shell (not a full cylinder).
LT_PASSAGE_W   = round(LT_DRUM_BORE * math.sin(math.radians(LT_OPENING_DEG / 2)))   # 483 — chord of the 80° opening
LT_SHELL_ARC   = 360 - LT_OPENING_DEG   # 280 — drum shell / rim-angle / rivet arc (the 80° egress slot has no shell there)
# (LT_CAP_T retired 2026-08-26 — the deprecated pre-split alias; all consumers migrated to LT_CAP_TOP_T / LT_CAP_BOT_T.)
# ── End caps — STRUCTURAL hub discs (carry the steel stub shafts into the SKF
# 6215 bearings). rev (2026-08-21): HDPE → METAL; then both caps → ALUMINUM
# (identical parts, lighter than the steel-bottom option). A steel stub shaft
# can't weld to an Al cap, so BOTH stub shafts are BOLTED via an integral flange (6×M8 CSK).
# Full Ø discs (the opening is in the cylindrical shell only, not the caps).
LT_CAP_TOP_T   = 7.94     # top cap: 5/16in (7.94mm) 6061-T651 aluminum plate stock
LT_CAP_BOT_T   = 7.94     # bottom cap: 5/16in 6061-T651 aluminum plate (identical to top)
LT_CAP_OD      = round(2 * (LT_DRUM_OR - LT_DRUM_T)) - 3   # cap nests INSIDE the shell (shell laps over the rim)
LT_OPERATOR_H  = 1780     # design operator height with shoes (mm)
# (LT_DRUM_HEIGHT / LT_DRUM_CLEAR_H / LT_OPERATOR_HEADROOM derive from the hub stack — below.)
# ── Shell → cap lap-and-fasten joint (2026-08-21; supersedes the extrusion weld).
# The rim angle + shell lap + rivets follow the drum's 280° C-shell arc (LT_SHELL_ARC) —
# NOT a full ring; the 80° operator opening has no shell/rim there.
LT_RIM_LEG     = 25.4     # rim-angle leg (mm) — 1in stock — rolled 280° arc at each cap rim, provides the rivetable lip
LT_RIM_T       = 3.175    # rim-angle thickness (mm); 1 × 1 × 1/8in 6061-T6 Al angle stock, riveted to both caps over the 280° arc
LT_LAP_H       = 25       # shell lap over each cap rim (mm)
LT_RIVET_D     = 3.18     # 1/8" 18-8 SS blind rivet, low-profile head (McMaster 97525A425 shell→cap / 97525A435 housing→frame)
LT_RIVET_HOLE  = 3.3      # drill hole Ø (mm) — #30 drill, 0.129–0.133" per the rivet datasheet
LT_RIVET_PITCH = 60       # rivet pitch around the cap rim (mm)
LT_RIM_RIVET_PITCH = 120  # rim-angle flat-leg → cap rivet pitch, maximum (mm; coarser than the shell rivets)
# The pull-handle stile stands against the shell opposite the opening, where the rim angle would run: each rolled ring
# has a gap there, so it is two equal segments, and each segment carries its own evenly spaced rivets (none at the stile).
LT_RIM_STILE_GAP = 48     # gap in each rim angle at the stile, across the rolled heel (mm)
LT_RIM_GAP_HALF_DEG = math.degrees(math.asin(LT_RIM_STILE_GAP / LT_CAP_OD))                       # 3.67° each side of the stile CL
LT_RIM_SEG_DEG = LT_SHELL_ARC / 2 - LT_RIM_GAP_HALF_DEG                                           # 136.3° — one segment
LT_RIM_SEG_L   = math.radians(LT_RIM_SEG_DEG) * LT_CAP_OD / 2                                     # 891 — its length at the heel (mm)
LT_RIVET_N     = 2 * math.ceil(LT_RIM_SEG_L / LT_RIVET_PITCH)                                     # 30 shell → lip rivets per cap
LT_RIM_RIVET_N = 2 * math.ceil(LT_RIM_SEG_L / LT_RIM_RIVET_PITCH)                                 # 16 flat leg → cap rivets per cap


def lt_rim_rivet_degs(n):
    """Angles (deg from the opening CL) of n rivets per cap, n/2 centered on each rim-angle segment."""
    k = n // 2
    side = [LT_OPENING_DEG / 2 + (i + 0.5) * LT_RIM_SEG_DEG / k for i in range(k)]
    return side + [-a for a in side]


# ── Housing (outer skin) → FRAME attachment. The skin extends to the top/bottom beam OUTER faces
# and its top + bottom edge rows blind-rivet to the rolled steel RIVET RING welded to the beams
# (LT_HOUSING_RING_*; opening edges carried by the Al H-mullions). Coarser pitch than the cap rim:
# a structural fix, not a light seal.
LT_HOUSING_ARC     = 360 - 2 * LT_OPENING_DEG   # 200 — housing material arc (two 100° arcs; two 80° openings)
LT_HOUSING_RIVET_PITCH   = 150   # housing skin → rivet-ring rivet pitch along each 100° arc (mm)
LT_HOUSING_RIVETS_PER_ARC = round((LT_HOUSING_ARC / 2 / 360) * math.pi * 2 * LT_HOUSING_R / LT_HOUSING_RIVET_PITCH) + 1  # 6 per arc; set half a pitch in from each mullion → 116.3mm developed (allowed deviation from the nominal 150)
LT_HOUSING_RIVET_N = 2 * LT_HOUSING_RIVETS_PER_ARC   # 12 per top/bottom edge (24 total)
# ── Running-gap light-seal WIPER (2026-08-24) — nylon strip brushes on the ROTATING drum.
# Vertical brush strips on the drum OD, bristles wiping the FIXED housing bore.
# Spaced ≤100° (the housing material-arc width) so a strip always sits in each 100° arc at
# every drum rotation → guaranteed gap-light block (hinged-panel-report §3.5, Light-Trap Sheet 7 study).
# McMaster 74405T126 tight-seal strip brush — 5/16in (7.94mm) square metal backing, 1in overall,
# 0.010in BLACK nylon; black bristles absorb stray light, the dense fill blocks it. Each strip
# slides into a McMaster 8813T426 center-channel aluminum holder: a 1.25in flat flange BONDED
# (DP8010) + blind-riveted to the drum OD (one row along one side of the channel), the channel hanging below
# it so the bristles exit at 90° to the flange, across the gap; bristles lay over onto the bore.
# 8 ft (2.44m) stock → ONE continuous piece per strip. The strips stop short of the end-seal
# bands (LT_END_SEAL_W) at the drum's top and bottom.
LT_WIPER_N         = 4      # brush strips around the drum (the end pair in the opening-edge channels: LT_WIPER_END_IN; spacing LT_WIPER_SPACING ≤ 100°)
LT_WIPER_TRIM      = 17.5   # bristle free length (mm) — 1in overall − 5/16in backing = 0.6875in
LT_WIPER_BRISTLE_D = 0.25   # bristle Ø (mm) — 0.010in (74405T126 datasheet)
LT_WIPER_BACKING   = 7.94   # brush backing (mm) — 5/16in square metal backing (74405T126)
LT_WIPER_HOLDER_W  = 1.27   # holder wall (mm) — 0.050in (8813T426)
LT_WIPER_HOLDER_H  = 12.19  # holder overall height, flange face → slot face (mm) — 0.480in (8813T426)
LT_WIPER_HOLDER_FL = 31.75  # holder flange width (mm) — 1.250in (8813T426)
LT_WIPER_HOLDER_CH = 11.43  # holder channel outer width (mm) — 0.450in (8813T426)
LT_HOLDER_RIVET_PITCH = 120 # holder flange → drum OD blind rivets, most mm between two in a row (as drilled: LT_HOLDER_RIVET_STEP); the DP8010 bond is primary
LT_HOLDER_RIVET_ROWS  = (1, 2, 2, 1)   # rows of 97525A425 per holder: the middle pair a row through each flange, half a pitch apart; the end pair one through
                                       # the INNER flange (LT_HOLDER_END_RIVET_N), as the outer one stands in the opening-edge channel and takes its row
LT_HOLDER_WASHER_T = 0.43  # #4 18-8 backup washer under each holder rivet's bulb, 0.017in (92141A005) — part of the rivet grip
# Drum-end light seal — a black closed-cell foam band bonded to the housing bore at the top and
# bottom of the drum, wiped by the drum OD; closes the ends of the running gap. Thicker than
# the gap so it stays compressed. A CONTINUOUS RING at each end: the housing's two 100° arcs plus
# an 80° arc across each opening on the sill (bottom) / header (top) band, so the space above the
# top cap and below the bottom cap reaches only the drum bore (round the cap edge at the drum
# opening) — never a housing opening — and the bore never faces both openings at once.
LT_END_SEAL_T      = 0.75 * 25.4    # 3/4in — one 8694K97 EPDM strip slit to the band width (the panel's roll); compressed ≈16% in the 16mm gap
LT_END_SEAL_W      = 31.75  # 1-1/4in band (along Z)
LT_WIPER_END       = 30.4   # drum end → brush + holder end: 1.35mm inside the foam band, so the two press together
LT_END_SEAL_R      = LT_HOUSING_R - LT_HOUSING_T                         # 395 — bonded on the housing / band bore
LT_END_SEAL_HOUS_L = math.radians(LT_HOUSING_ARC / 2) * LT_END_SEAL_R    # 689.4 — one 100° housing arc
LT_END_SEAL_OPEN_L = math.radians(LT_OPENING_DEG) * LT_END_SEAL_R        # 551.5 — one 80° arc across an opening
LT_END_SEAL_LEN    = 2 * (2 * LT_END_SEAL_HOUS_L + 2 * LT_END_SEAL_OPEN_L)   # 4963.7 — both rings, per foam layer
LT_END_SEAL_STOCK  = 7620   # 25 ft 8694K97 roll
LT_END_SEAL_STRIPS = math.ceil(LT_END_SEAL_LEN / LT_END_SEAL_STOCK)       # 1 roll, slit 1-1/4in + a 1/4in offcut
assert LT_END_SEAL_R - LT_END_SEAL_T > LT_CAP_OD / 2, "free foam face (drum opening passing) fouls the cap edge"

# ── B2 punch-out bay (rev9) — the hinge-panel center zone protrudes forward,
# enclosing the offset housing, so the film-plane rails stay internal.
# See docs/superpowers/specs/2026-06-05-lighttrap-punchout-bay-design.md.
BAY_FRONT_X = -890   # bay outer (exterior) face — FIXED (transport/swing envelope); decoupled from the drum Ø on the 2026-08-26 Ø900→Ø800 shrink so the swung-panel position + cargo-door clearance are unchanged (the smaller drum just has more room in the bay)
BAY_BACK_X  = 0                        # bay meets the panel side-zone door plane
BAY_WALL_T  = 3.18                     # bay box wall thickness (mm) — 1/8" HDPE, US Plastics 46684 (2026-07-22; was 6mm nom); 4-wall corner-welded box + EPDM lip gives the rigidity, not the skin gauge

# ── Film-plane demountable brace cage (rev: rigidity + drum + walkway) ────────
BRACE_RHS   = 50.8                   # brace member section 2×2×0.120in steel SHS (50.8mm; #26 — 50mm nominal isn't stock, 2in is)
HP_LATCH_FACE_X = BRACE_RHS + HP_LATCH_STANDOFF + HP_LATCH_TAB_T   # 69.8 — handle-side face of the bridge tab (X from the stile exterior face; the stile is 2in SHS)
# Container cargo-door frame section — 2 × 1 × 0.120in RHS, lighter than the old 2×2×0.120 tube: the frame is
# NO LONGER weight-bearing (the pivot post carries the hinge panel), it only takes seal-compression + cam-latch
# load. The 2in FACE = the seal landing.
DOOR_FRAME_FACE  = 50.8              # seal-landing face width (mm) — 2 × 1 × 0.120in RHS stock (= the leaf top-rail tube)
DOOR_FRAME_DEPTH = 25.4              # section depth (mm) — the 1in side of the 2 × 1 × 0.120in RHS
DOOR_FRAME_T     = 3.05              # wall (mm) — 0.120in stock
# Container cargo DOORWAY (clear opening between the header, sill and rear corner posts) — ASSUMED, MEASURE ON THE CONTAINER
# (docs/TODO.md). It is smaller than the interior: published 20ft figures are 2,292 × 2,340 (OIA) and 2,280 × 2,340 (SeaCube).
DOOR_OPENING_H, DOOR_OPENING_W = 2292, 2340
DOOR_REVEAL      = (C_WID - DOOR_OPENING_W) / 2      # 11 — corner-post reveal face, inboard of the side-wall line
DOOR_FRAME_FIT   = 4                                 # shim + sealant gap, stile → corner post, each side
DOOR_FRAME_YD0   = DOOR_REVEAL + DOOR_FRAME_FIT      # 15 — near stile outer face
DOOR_FRAME_YD1   = C_WID - DOOR_FRAME_YD0            # 2347 — far stile outer face
DOOR_FRAME_W     = DOOR_FRAME_YD1 - DOOR_FRAME_YD0   # 2332 — threshold length = header plate length
# Closed ISO cargo-door LEAF: ~40mm corrugation depth + peripheral tube frame ≈ 60mm thick, hung OUTBOARD of the panel plane
# (X0). Its inner face is what the door frame and the swung transport panel must clear. The real face isn't flat (docs/TODO.md).
CARGO_DOOR_LEAF_T = 60               # mm
DOOR_HINGE_X      = -85              # closed leaf mid-plane (X)
CARGO_DOOR_INNER_X = DOOR_HINGE_X + CARGO_DOOR_LEAF_T / 2    # −55 — closed leaf inner face
CARGO_DOOR_FOLD_GAP = 10              # open leaf folded back along the side wall: its gap to the container's outside face (mm)
CARGO_DOOR_FOLD_YD = (C_WID - CONTAINER_EXT_W) / 2 - CARGO_DOOR_FOLD_GAP      # −48 — folded near leaf's wall-side face (the far leaf mirrors it)
CARGO_DOOR_FOLD_X1 = CONTAINER_DOOR_END_X + DOOR_OPENING_W / 2 - 3      # 1057 — the folded leaf's free edge (X)
_pin_s, _pin_d = CARGO_DOOR_FOLD_YD + DOOR_HINGE_X - CARGO_DOOR_LEAF_T / 2, CONTAINER_DOOR_END_X - DOOR_REVEAL
CARGO_DOOR_PIN_X, CARGO_DOOR_PIN_YD = (_pin_s + _pin_d) / 2, (_pin_s - _pin_d) / 2   # −142 / −21 — the one line a leaf turns 270° about, closed → folded back
BRACE_Z_BOT = RAIL_OFF_BOT           # 150mm — bottom cross-beam Z (raised +50 to clear the Z130 walkway)
BRACE_Z_TOP = C_HGT - RAIL_OFF_TOP   # 2244mm — top cross-beam Z (dropped 44mm with the film-plane top rail)
# End portals sit at the rail travel limits (already defined): FP_Y_MIN, FP_Y.

DRUM_CY     = C_WID // 2             # 1181mm — light-lock center in Yd (= container width center)
# B2 (rev9): the drum is offset clear of the X=260 rail (via the punch-out bay), so the
# left film-plane rail is CONTINUOUS (one piece, no demountable mid-segment). rev10: that
# whole left rail pair (TL+BL) is REMOVABLE for transport — it lifts straight up out of
# drop-in saddles so the swinging drum cage can transition the X=260 rail plane, then
# re-seats to the film datum on tapered dowels.

# ── Rotating-panel swing geometry (derived — reads brace/drum/bay above) ─────
# The transport-mode policy constants (SWING_LOCK_DEG, PANEL_CUT_YD, PIVOT_POST_*) are up
# in the hinged-panel block; these are the derived positions.
PIVOT_X        = 175   # swing axis X — FIXED structural location (2026-08-11: decoupled from RAIL_X_L so the
                       # film rail can be pulled inboard clear of the post/hub WITHOUT the post chasing it;
                       # was RAIL_X_L + BRACE_RHS//2 = 175 when the rail was still at the film far-left)
PIVOT_YD       = FP_Y + BRACE_RHS // 2       # 2287 — swing axis Yd
FAR_STRIP_YD0  = PIVOT_YD                     # 2287 — fixed FAR strip spans PIVOT_YD..C_WID (~75mm);
                                             # ends the swinging panel AT the pivot so nothing swings
                                             # outboard of the door plane (#10)
# Drum support CAGE — steel box around the Ø800 drum; swings with the assembly and carries
# the drum revolve bearings. Full depth (Z LT_CAGE_BOT..LT_CAGE_TOP) to react the drum
# overturning moment. Fine hardware (bearing Ø, stay plates/bolts, saddle/dowel dims) lives
# in the lighttrap builder, cited from the design spec.
DRUM_CAGE_X0   = BAY_FRONT_X            # -890 — cage outer face (= bay front)
DRUM_CAGE_X1   = 50                     # cage inner face (just past the panel)
DRUM_CAGE_YD_L = 700    # cage near side — FIXED (walkway/transport envelope); decoupled from the drum Ø on the Ø900→Ø800 shrink. Clears the Ø800 housing (near edge 781) by 31mm at the rail inner face (750).
DRUM_CAGE_YD_R = 1662   # cage far side — FIXED (see YD_L); clears the Ø800 housing (far edge 1581) by 31mm.
APRON_FIX_W    = 200    # far-pivot FIXED region width (Yd): the pull-out strips stop here — a strip at the pivot would foul the Ø89 pivot post + its floor mount plate; the far-pivot bottom is the full-height far_leaf strip. (The far pull-out strip spans Yd PANEL_CORNER_YD_R..C_WID−APRON_FIX_W.)
# APRON_CAGE_GAP / APRON_IN_L / APRON_IN_R retired 2026-11-05 — the fold-down apron's cage-side brush gap +
# center baffle are gone (pull-out redesign, hingepanel Sheet 16): the fixed full-width base (Z0–130)
# spans the whole door bottom and the drum's own vertical cage seals the center; the corner strips end at
# the corner-zone step lines PANEL_CORNER_YD_L/R, not a brush gap off the cage.
# ── Light-trap SUPPORT FRAME (2026-08-21) — steel welded box cage, INTEGRATED with the
# swing-panel frame (one weldment). Carries both SKF 6215 bearings + the fixed housing
# (outer skin). Members = steel RHS matching the panel; top/bottom bearing plates. The
# two 80° openings' free HDPE edges are stiffened by bonded Al U-channels (below), NOT
# steel jamb posts (dropped 2026-08-23 — lighter, and the housing is one rolled sheet).
LT_FRAME_RHS       = 50.8  # cage post / rail section = 2 × 2 × 0.120in SHS stock (mm; matches the panel frame)
LT_FRAME_T         = 3.05  # RHS wall (mm) — 0.120in stock
LT_FRAME_PLATE_T   = 10    # top/bottom bearing-plate thickness (mm steel)
LT_TOPRING_OD      = 240   # upper bearing seat: isolated 6061-T6 Al top ring OD (mm); ID = bearing OD.
                           # Widened 200→240 (2026-08-27) so the ring→plate CSK bolt circle clears the
                           # stub flange (now Ø116, turned integral) — the drum flange can pass the bolt heads on
                           # assembly (ring bolted to the plate FIRST, then the drum stub inserted up).
LT_COLLAR_OD       = 240   # lower bearing seat: steel collar OD (mm) — widened 210→240 to match.
LT_RING_BOLT_PCD   = 200   # ring/collar → mount-plate CSK bolt circle (mm). Was 165/175 — pushed out
                           # clear of the Ø160 flange (head inner edge Ø180 > Ø160) so the flange passes.
LT_FRAME_MOUNT_BOLT_TOP = 6   # top-ring → mount-plate bolts (M10)
LT_FRAME_MOUNT_BOLT_BOT = 8   # collar → mount-plate bolts (M10)
# Axle-support BEAM — the cross-beam spanning the cage (Yd, at the drum axis X) at each end,
# carrying the SKF 6215 via a mount plate. 50×50×3 (= the perimeter RHS section): the 962mm
# span is barely stressed — δ ≈ 0.3mm under the ~69 kg hung drum (L/3200), so the old deep
# 100×50 was unnecessary. The bearing RING/collar (Ø240 OD, Ø200 bolt circle) is far
# wider than the 50mm beam, so it bolts to a BEARING MOUNT PLATE welded across the beam —
# NOT the beam wall (only 2 of 6 bolts would land on a 50mm beam).
LT_AXLE_BEAM_H     = 50.8  # TOP beam depth (mm) — 2 × 2 × 0.120in SHS stock (carries the ~330kg drum hang)
LT_BBEAM_H         = 38.1  # BOTTOM beam depth (mm) — 2 × 1-1/2 × 0.120in RHS stock, shallower than the top: the lower
                          # bearing FLOATS (radial-only, low load), so a shallower beam is fine, and it
                          # lifts the cage bottom 10mm to hold 25mm clearance over the Z115 floor-leg posts
LT_AXLE_BEAM_W     = 50.8  # beam width (mm) — 2in stock
LT_AXLE_BEAM_T     = 3.05  # beam wall (mm) — 0.120in stock
LT_AXLE_BEAM_SPAN  = DRUM_CAGE_YD_R - DRUM_CAGE_YD_L   # 962 — beam clear span (Yd)
LT_BRG_PLATE_OD    = 240   # bearing mount-plate OD (mm) — matches the ring/collar OD; carries the ring's Ø200 6×M10 circle across the 50mm beam
LT_BRG_PLATE_T     = 12.7  # mount-plate thickness (mm) — 1/2in A36 plate stock — steel, welded to the beam; ring/collar bolt into it
# Drum CAGE Z limits — the INPUTS (2026-12-15). The drum + hub stacks are derived to fit inside them
# (DRUM_H_LT / LT_DRUM_Z_BOT, below), not the other way round. The drum HANGS from the top SKF 6215
# (bearing below the top beam); the bottom bearing FLOATS above the bottom beam (radial locate only).
LT_CAGE_TOP_CLR  = 15    # cage top → hinged-panel top-rail underside (HP_TOP_RAIL_Z0, asserted there)
LT_CAGE_TOP      = 2234  # cage/top-beam TOP Z (mm) = HP_TOP_RAIL_Z0 2249.2 − ~15
LT_CAGE_BOT      = 140   # cage/bottom-beam BOTTOM Z (mm) — rides over the left-walkway floor-leg
                         # cantilever posts (top Z115) in the transport swing (check_swing_sweep.py)
LT_TBEAM_Z0      = LT_CAGE_TOP - LT_AXLE_BEAM_H          # 2183.2 — top-beam underside (= housing top)
LT_BBEAM_Z1      = LT_CAGE_BOT + LT_BBEAM_H              # 178.1 — bottom-beam top (the mount plate sits on it)
# Fixed housing (outer light-seal skin) spans BEAM-TO-BEAM (top-beam under face → bottom-beam top
# face): it rivets to the rolled rivet ring on the two beams (LT_HOUSING_RING_*) and skirts the hub gaps.
LT_HOUSING_Z_BOT = LT_BBEAM_Z1                  # 178.1 — bottom-beam top face (housing bottom)
LT_HOUSING_Z_TOP = LT_TBEAM_Z0                  # 2183.2 — top-beam under face (housing top)
# Housing OPENING-EDGE stiffener (2026-08-23; RIVET-ONLY 2026-09-08) — replaces the steel
# jamb posts. Each of the fixed housing's two openings (EXT+INT) leaves two free vertical
# HDPE edges; a 6063-T5 aluminum U-channel caps each edge (stiffener + rivet anchor) and
# its two ends bolt to the fixed top/bottom frame beams. RIVETED, no bond (the metal
# channel wraps the edge for light). (Nominal section — confirm stocked size at parts pass.)
# Opening-edge H-mullions (2026-09-09) — the four opening edges are vertical Al H-bars (double
# channel): the housing is built as TWO arc panels that SLIDE INTO the H-bar slots (no welded seam),
# and each H's second slot receives the sill/header band edge at top+bottom. One symmetric part per
# edge; the mullions carry the panels and their ends tie to the cage rails (LT_TIE_*). Eagle SGN-113, sized from
# the maker's drawing (eng-specs/SGN-113_Eagle H-Divider Dimensions.jpg).
LT_HBAR_W        = 1.375 * 25.4   # 34.9 — flange width
LT_HBAR_D        = 0.30 * 25.4    # 7.62 — overall depth, flange face to flange face
LT_HBAR_SLOT     = 0.19 * 25.4    # 4.83 — each slot, for the 3/16in (4.76mm) HDPE edge
LT_HBAR_WEB      = 0.20 * 25.4    # 5.08 — solid web between the two slots
LT_HBAR_FLG      = (LT_HBAR_D - LT_HBAR_SLOT) / 2   # 1.4 — flange wall
LT_HBAR_LEG      = LT_HBAR_W / 2  # 17.5 — flange reach either side of the web centerline
LT_HBAR_FACE_R   = LT_HOUSING_R - LT_HOUSING_T / 2 + LT_HBAR_D / 2   # 401.3 — outer flange face off the drum axis
LT_HBAR_RIVET_U  = (LT_HBAR_WEB / 2 + LT_HBAR_LEG) / 2   # 10.0 — rivet line, mid-slot, off the web centerline
LT_PANEL_WEB_CLR = 1.0            # panel / band edge stops this far short of the web (mm)
LT_PANEL_INSET   = LT_HBAR_WEB / 2 + LT_PANEL_WEB_CLR    # 3.5 — panel / band edge back from the opening-edge centerline
LT_HBAR_N        = 4    # H-mullions total (2 openings × 2 edges)
LT_HBAR_RIVET_PITCH = 120  # rivets up the flange (mm)
LT_HBAR_END_BOLT = 8    # M8 bolt each mullion end → its tie (via L-clip)
LT_HBAR_CLIP_L   = 40   # L-clip length (mm) — same 1×1×1/8in angle as the ties (ll-channel-strip)
LT_HBAR_CLIP_RIVETS = 2 # 1/8in SS blind rivets per L-clip, one per slot, right through clip + mullion

# Mullion TIES — 8 short 1×1×1/8in 6061-T6 angles, one per mullion end: the flat leg lies on the cage rail (bottom
# rails: on top; top rails: underneath) and reaches in to the mullion, mitered to its flange. The L-clip sits on the
# flat leg's other face, so the tie's upstand needs no notch; one M8 joins them.
LT_TIE_LEG = 25.4    # angle leg (mm), 1in
LT_TIE_T   = 3.2     # angle thickness (mm), 1/8in
LT_TIE_MITER_CLR = 1.0   # mitered end off the mullion's outer flange (mm)
_tie_c, _tie_s = math.cos(math.radians(LT_OPENING_DEG / 2)), math.sin(math.radians(LT_OPENING_DEG / 2))
LT_TIE_BOLT_R  = LT_HBAR_FACE_R + (LT_TIE_T + LT_TIE_LEG) / 2   # 415.6 — M8 on the mullion radius, mid clip leg
LT_TIE_BOLT_X, LT_TIE_BOLT_YD = LT_TIE_BOLT_R * _tie_c, LT_TIE_BOLT_R * _tie_s   # 318.4 / 267.2 off the drum axis
LT_TIE_X0      = LT_TIE_BOLT_X - (LT_TIE_LEG - LT_TIE_T) / 2    # 307.3 — flat-leg toe (drum side) off the drum axis
LT_TIE_X1      = LT_TIE_X0 + LT_TIE_LEG                         # 332.7 — heel; the upstand is on this side
LT_TIE_YD1     = (DRUM_CAGE_YD_R - DRUM_CAGE_YD_L) / 2          # 481 — outer end, flush with the rail's outer face
def lt_tie_yd(x):
    """Yd of the mitered end at X (both off the drum axis): parallel to the mullion's outer flange."""
    return (LT_HBAR_FACE_R + LT_TIE_MITER_CLR - x * _tie_c) / _tie_s
LT_TIE_L       = LT_TIE_YD1 - lt_tie_yd(LT_TIE_X1)              # 252 — cut length, long point
LT_TIE_L_SHORT = LT_TIE_YD1 - lt_tie_yd(LT_TIE_X0)              # 222 — short point
LT_TIE_N       = 2 * LT_HBAR_N
LT_TIE_RIVET_DX, LT_TIE_RIVET_DYD = 9.5, 28.0   # 4 rivets per tie, 2 × 2 on the rail's center (3D pitch across, 2D to the toe)
LT_TIE_RIVETS  = 4
LT_TIE_PUSH_N  = 100 * 4.448   # design push on an opening edge at mid-height, half to each end, the skin's help ignored
_tie_m  = LT_TIE_PUSH_N / 2 * (LT_TIE_YD1 - LT_FRAME_RHS / 2 - LT_TIE_BOLT_YD)
_tie_r2 = (LT_TIE_RIVET_DX / 2) ** 2 + (LT_TIE_RIVET_DYD / 2) ** 2
LT_TIE_RIVET_N = _tie_m / (4 * math.sqrt(_tie_r2)) + LT_TIE_PUSH_N / 2 / 4   # 765 N on the worst rivet
LT_TIE_RIVET_SF = 420 * 4.448 / LT_TIE_RIVET_N   # 2.4 — on the 97525A425 420 lbf shear rating
assert LT_TIE_RIVET_SF >= 2

# 97525A4xx material-thickness ranges (McMaster), mm, and the light-trap stacks they hold
LT_RIVET_GRIP_430 = (0.251 * 25.4, 0.312 * 25.4)
LT_RIVET_GRIP_440 = (0.376 * 25.4, 0.500 * 25.4)
LT_HBAR_STACK  = LT_HBAR_D                       # 7.62 — flange + panel + flange
LT_CLIP_STACK  = LT_TIE_T + LT_HBAR_D            # 10.8 — clip + the whole mullion
LT_SHELL_STACK = LT_DRUM_OR - LT_CAP_OD / 2 + LT_RIM_T   # 7.7 — shell + DP8010 bead + rim lip
LT_SHELL_BEAD_MAX = LT_RIVET_GRIP_430[1] - LT_DRUM_T - LT_RIM_T   # 1.6 — thickest bead 97525A430 still holds
assert all(LT_RIVET_GRIP_430[0] <= g <= LT_RIVET_GRIP_430[1] for g in (LT_HBAR_STACK, LT_SHELL_STACK))
assert LT_RIVET_GRIP_440[0] <= LT_CLIP_STACK <= LT_RIVET_GRIP_440[1]

# Housing RIVET RING (2026-12-15) — the skin's top + bottom rivet rows land on a rolled steel angle
# behind the skin. The axle beams meet the housing only at 90°/270° (mid-arc, where the skin is
# notched round them), so without it the arc rivets would grip nothing. One rolled segment per 100°
# arc per end (LT_HOUSING_RING_N): 1×1×1/8in A36 equal-leg angle rolled LEG-IN, heel on the skin
# bore; the top segments hang under the top axle beam, the bottom segments sit on the bottom beam,
# each fillet-welded to its beam at mid-arc. Segment ends stop short of the H-mullion inner flanges.
# Rivet grip = skin + leg = 8.2mm, inside the 97525A435 grip (7.9–9.5mm).
LT_HOUSING_RING_LEG = 25.4    # 1in leg
LT_HOUSING_RING_T   = 3.18    # 1/8in wall
LT_HOUSING_RING_R   = LT_HOUSING_R - LT_HOUSING_T   # 395 — heel radius = skin bore
LT_HOUSING_RING_END_CLR = 5.5   # segment end → H-mullion inner flange edge (tangential)
LT_HOUSING_RING_ARC = LT_HOUSING_ARC / 2 - 2 * math.degrees((LT_HBAR_LEG + LT_HOUSING_RING_END_CLR) / LT_HOUSING_RING_R)  # 93.3° per segment
LT_HOUSING_RING_N   = 4       # 2 arcs × (top + bottom)
LT_HOUSING_RING_SEG_L = math.radians(LT_HOUSING_RING_ARC) * LT_HOUSING_RING_R   # 643 — segment length on the heel
LT_HOUSING_RING_WELD = 3      # fillet leg: horizontal leg → beam underside/top, both beam sides + the toe
LT_HOUSING_RING_Z_TOP = LT_TBEAM_Z0   # 2167 — top segments' top face (on the top-beam underside)
LT_HOUSING_RING_Z_BOT = LT_BBEAM_Z1   # 180 — bottom segments' bottom face (on the bottom-beam top)
LT_HOUSING_RIVET_DZ = (LT_HOUSING_RING_T + LT_HOUSING_RING_LEG) / 2   # 14.3 — rivet row off the beam face (center of the leg flat)
LT_HOUSING_RIVET_Z_TOP = LT_HOUSING_RING_Z_TOP - LT_HOUSING_RIVET_DZ   # 2152.7
LT_HOUSING_RIVET_Z_BOT = LT_HOUSING_RING_Z_BOT + LT_HOUSING_RIVET_DZ   # 194.3

# Rotating DRUM OPENING-EDGE stiffener (2026-09-08) — the inner drum's own 80° egress slot
# leaves two free vertical HDPE edges (bare on the shell cut sheet until now). A smaller
# 6063-T5 Al U-channel finishes each. The END brush holder's flange lies on the shell INSIDE the channel's
# slot, so one rivet row goes through outer leg + flange + shell + filler strip + inner leg (light-trap Sheet 3
# DETAIL); a 1/16in strip on the bore side takes up the rest of the 1/4in slot.
LT_DRUM_CHAN_W        = 12.7 # U-channel outside width (mm) — McMaster 9001K428 6063-T5, 1/2 × 1/2 × 1/8in (eng-specs)
LT_DRUM_CHAN_LEG      = 12.7 # OVERALL leg height, web included (mm, 1/2in)
LT_DRUM_CHAN_T        = 3.175 # channel wall (mm, 1/8in)
LT_DRUM_CHAN_COPE     = 36   # inner leg cut back this far at each end (mm): clears the cap edge + the rim-angle lip, both inside the shell bore
LT_DRUM_CHAN_N        = 2    # channels total (1 drum opening × 2 edges)
LT_DRUM_CHAN_RIVET_PITCH = 120  # rivets up the leg (mm) — Ø3.18 SS blind, same family as the rim/housing joints
LT_DRUM_CHAN_SLOT     = LT_DRUM_CHAN_W - 2 * LT_DRUM_CHAN_T     # 6.35 — inside slot (datasheet 0.250in)
LT_DRUM_CHAN_LAP      = LT_DRUM_CHAN_LEG - LT_DRUM_CHAN_T       # 9.525 — leg past the jamb edge (datasheet 0.375in)
LT_DRUM_CHAN_RIVET_IN = LT_DRUM_CHAN_LAP / 2                    # 4.76 — rivet row in from the jamb edge (mid-leg)
LT_DRUM_CHAN_R_OUT    = LT_DRUM_OR + LT_WIPER_HOLDER_W + LT_DRUM_CHAN_T   # 383.4 — outer face: leg on the holder flange on the shell
LT_DRUM_CHAN_R_IN     = LT_DRUM_CHAN_R_OUT - LT_DRUM_CHAN_W     # 370.7 — inner leg's bore-side face
LT_DRUM_FILL_T, LT_DRUM_FILL_W = 25.4 / 16, 25.4 / 2            # filler strip, 1/16 × 1/2in Al bar (8975K111), shell bore → inner leg; shows past the leg tip
LT_DRUM_CHAN_STACK    = 2 * LT_DRUM_CHAN_T + LT_WIPER_HOLDER_W + LT_DRUM_T + LT_DRUM_FILL_T   # 12.4 — rivet grip, legs drawn up tight
LT_WIPER_END_IN       = 16.5   # end brush centerline in from the jamb edge (mm, on the drum OD)
LT_WIPER_END_CLR      = LT_WIPER_END_IN - LT_WIPER_HOLDER_CH / 2 - LT_DRUM_CHAN_LAP   # 1.26 — channel leg tip → holder's brush channel
LT_WIPER_END_DEG      = math.degrees(LT_WIPER_END_IN / LT_DRUM_OR)                    # 2.5°
LT_WIPER_SPACING      = (LT_SHELL_ARC - 2 * LT_WIPER_END_DEG) / (LT_WIPER_N - 1)      # 91.7° between strips on the drum wall
LT_WIPER_SPACING_OPEN = LT_OPENING_DEG + 2 * LT_WIPER_END_DEG                         # 85.0° between the end pair, across the opening
assert max(LT_WIPER_SPACING, LT_WIPER_SPACING_OPEN) < LT_HOUSING_ARC / 2, "a housing panel can stand between two brushes"
assert LT_WIPER_END_IN >= LT_WIPER_HOLDER_FL / 2, "end holder flange fouls the channel web"
assert LT_WIPER_END_CLR > 0.031 * 25.4, "channel leg (+0.031in tolerance) fouls the brush holder"
assert LT_DRUM_T + LT_WIPER_HOLDER_W + LT_DRUM_FILL_T < LT_DRUM_CHAN_SLOT, "shell + flange + filler overfill the slot"
assert 0.376 * 25.4 < LT_DRUM_CHAN_STACK < 0.500 * 25.4, "drum channel stack outside the 97525A440 grip"

# ── Light-trap hub / housing-band / pull-handle detail dims — shared by the light-trap 2D set
# (generate_lighttrap_diagram.py) and the 3D drum (generate_lighttrap_model.py). The SKF 6215 OD
# (LT_BRG_OD), the 1871A65 handle (HP_PULL_HANDLE_*) and the stile width (LT_HANDLE_STILE_W) are
# defined with the hinged-panel detail block.
LT_BRG_BORE  = 75    # SKF 6215-2RS1 bore Ø (mm) = the Ø75 h6 stub shaft (SKF datasheet, eng-specs)
LT_BRG_W     = 25    # SKF 6215-2RS1 width B (mm)
LT_RETAINER_OD = 90   # upper end-retainer plate Ø (mm) — bolted to the shaft end, clamps the inner race
LT_RETAINER_T  = 4    # end-retainer plate thickness (mm)
LT_TOPRING_SHOULDER_D = 122   # upper ring LOCATED seat: bore steps Ø130 → Ø122 (drum side) — the outer-race shoulder
LT_BRG_CHAMFER_R   = 1.5    # SKF 6215 inner-ring chamfer r1,2 min (0.0591in, eng-specs datasheet)
LT_CIRCLIP_GROOVE_W = 2.65  # DIN 471 Ø75 shaft groove width (90154A895: Ø72.0 × 2.65)
LT_CIRCLIP_LAND     = 2.0   # shaft land beyond a circlip groove
LT_DIN472_GROOVE_W  = 4.15  # DIN 472 Ø130 bore groove width (98455A170: Ø134.0 × 4.15)
LT_DIN472_GROOVE_D  = (134.0 - 130) / 2   # 2.0 — bore groove depth (Ø134 groove in the Ø130 seat)
LT_RING_LAND        = 2 * LT_DIN472_GROOVE_D   # 4.0 — ring land beyond the DIN 472 groove (≥ 2× groove depth)
LT_HUB_RUN_GAP      = 5     # rotating part (flange / cap / shaft circlip) → fixed ring/collar/plate running gap
# Bearing-seat stack (light-trap Sheets 5–6, mm from the bearing CENTER; + = toward the axle beam).
# UPPER ring: drum-side shoulder (located outer race) + beam-side DIN 472 groove and its land — no pocket:
# the end-retainer rises into the mount plate's centre hole instead. LOWER collar: ends flush with the
# bearing's drum face (lip trimmed); its beam side leaves the shaft circlip a full running gap to the plate.
LT_HUB_RING_BELOW    = 18   # upper ring drum-side face below the bearing center (Ø122 shoulder lip)
LT_HUB_RING_ABOVE_UP = LT_BRG_W / 2 + LT_DIN472_GROOVE_W + LT_RING_LAND   # 20.65 — upper ring beam-side face
assert LT_RING_LAND >= 2 * LT_DIN472_GROOVE_D
LT_HUB_RING_BELOW_LO = LT_BRG_W / 2                                        # 12.5 — collar ends at the bearing face
LT_HUB_RING_ABOVE_LO = LT_BRG_W / 2 + LT_CIRCLIP_GROOVE_W + LT_HUB_RUN_GAP  # 20.15 — collar beam-side face
LT_TOPRING_H = LT_HUB_RING_BELOW + LT_HUB_RING_ABOVE_UP      # 38.65 — upper Al ring height
LT_COLLAR_H  = LT_HUB_RING_BELOW_LO + LT_HUB_RING_ABOVE_LO   # 32.65 — lower steel collar height
# Ring/collar → mount-plate screws: M10×1.5 ISO 10642 hex-drive flat head, class 10.9 black-oxide (McMaster 91294A family),
# head flush in the drum-side face, through the seat into the tapped 1/2in plate; the tip stays inside the plate.
LT_SEAT_BOLT_D        = 10
LT_TOPRING_BOLT_L     = 50     # upper Al ring: 6× M10×50
LT_COLLAR_BOLT_L      = 45     # lower steel collar: 8× M10×45
LT_SEAT_BOLT_CLR_D    = 11     # clearance hole through the ring/collar
LT_SEAT_CSK_D         = 20.5   # 90° countersink Ø — the 91294A head is Ø20 × 5.5 (datasheet), seats flush
LT_SEAT_CSK_DEPTH     = (LT_SEAT_CSK_D - LT_SEAT_BOLT_CLR_D) / 2   # 4.75 — countersink depth
LT_TOPRING_BOLT_ENGAGE = LT_TOPRING_BOLT_L - LT_TOPRING_H          # 11.35 — thread in the 12.7 plate
LT_COLLAR_BOLT_ENGAGE  = LT_COLLAR_BOLT_L - LT_COLLAR_H            # 12.35
assert LT_SEAT_BOLT_D <= LT_TOPRING_BOLT_ENGAGE < LT_BRG_PLATE_T and LT_SEAT_BOLT_D <= LT_COLLAR_BOLT_ENGAGE < LT_BRG_PLATE_T
# UPPER stub + FLANGE — ONE PART, turned integral from a single bar (no weld: the Ø75 h6 bearing seat
# stays true, and the Ø116 flange is small enough to turn from stock). Bolted to the cap; the flange
# NESTS in the ring bore (inside the Ø122 shoulder) close under the bearing.
LT_STUB_BAR_D      = 127    # 5in 1045 round bar (Ø116 flange + ~5.5mm/side clean-up; 1045 for a hard, true h6 seat)
LT_STUB_FILLET_R   = 1.0    # stub → flange shoulder fillet, under the bearing chamfer so the race can't ride it
assert LT_STUB_FILLET_R < LT_BRG_CHAMFER_R
LT_STUB_FLANGE_CLR = 3      # flange OD → shoulder bore, radial (mm)
LT_STUB_FLANGE_OD  = LT_TOPRING_SHOULDER_D - 2 * LT_STUB_FLANGE_CLR   # 116
LT_STUB_FLANGE_T   = 15     # stub flange thickness (mm), integral with the stub
LT_STUB_FLANGE_BOLT_N = 6   # cap → flange M8 CSK, tapped into the flange (no nut)
LT_STUB_FLANGE_BOLT_D = 8
LT_STUB_FLANGE_PCD = (LT_BRG_BORE + LT_STUB_FLANGE_OD) / 2   # 95.5 — centered in the flange annulus
LT_STUB_FLANGE_LIG = min(LT_STUB_FLANGE_PCD / 2 - LT_BRG_BORE / 2, LT_STUB_FLANGE_OD / 2 - LT_STUB_FLANGE_PCD / 2) - LT_STUB_FLANGE_BOLT_D / 2   # 6.25
assert LT_STUB_FLANGE_LIG >= 4, LT_STUB_FLANGE_LIG
# LOWER stub — a plain Ø75 1045 turned shaft, NO flange (radial load only: the drum hangs from the upper
# hub). Its end face carries a SPIGOT into a bore in the bottom cap and 4× M8 CSK, driven through the
# cap, into tapped holes in that face. Inner race: DIN 471 circlips both sides.
LT_LSTUB_SPIGOT_D = 30      # spigot Ø (h7) into a Ø30 H7 blind bore in the 8mm bottom cap
LT_LSTUB_SPIGOT_L = 5       # spigot length (bore depth 5.5 in the 8mm cap)
LT_LSTUB_BOLT_N   = 4
LT_LSTUB_PCD      = (LT_LSTUB_SPIGOT_D + LT_BRG_BORE) / 2     # 52.5 — centered in the end-face annulus
LT_LSTUB_LIG      = min(LT_LSTUB_PCD / 2 - LT_LSTUB_SPIGOT_D / 2, LT_BRG_BORE / 2 - LT_LSTUB_PCD / 2) - LT_STUB_FLANGE_BOLT_D / 2   # 7.25
assert LT_LSTUB_LIG >= 4, LT_LSTUB_LIG
# UPPER mount plate becomes a RING: the rotating end-retainer + its M10 CSK head rise into the centre hole.
LT_BRG_PLATE_BORE_UP = 100  # Ø100 — 5mm radial running clearance round the rotating Ø90 retainer; well inside the Ø130 ring seat
LT_BRG_PLATE_BORE_LO = 80   # lower plate's clearance bore (the plain stub end sits over it)
LT_RETAINER_SCREW_K  = 6.4  # M10 hex head height (92314A787 datasheet) — stands on the 4mm retainer
LT_RETAINER_SCREW_L  = 25   # M10×25 18-8 hex-head retainer screw (ll-csk-m10x25, 92314A787) — length under the head
LT_RETAINER_SCREW_REACH = LT_RETAINER_SCREW_L - LT_RETAINER_T   # 21 — shank below the retainer into the shaft end
LT_RETAINER_TAP_D    = 24   # full-thread depth of the M10×1.5 hole in the upper stub-shaft end (tap drill Ø8.5 to ~28; 45mm of solid stub + flange behind it)
LT_RETAINER_TAP_DRILL = 8.5  # M10×1.5 tap drill
assert LT_RETAINER_TAP_D >= LT_RETAINER_SCREW_REACH + 2, (LT_RETAINER_TAP_D, LT_RETAINER_SCREW_REACH)
assert LT_RETAINER_OD < LT_BRG_PLATE_BORE_UP < 130
# Plate → beam fillet welds run along both beam edges; the Ø100 hole interrupts each over its chord.
LT_BRG_PLATE_WELD_L = 2 * (2 * math.sqrt((LT_BRG_PLATE_OD / 2) ** 2 - (LT_AXLE_BEAM_W / 2) ** 2)
                           - 2 * math.sqrt((LT_BRG_PLATE_BORE_UP / 2) ** 2 - (LT_AXLE_BEAM_W / 2) ** 2))   # 296 — remaining weld, both edges
# Hub stacks → drum Z (derived from the cage). Upper: beam → plate → ring → bearing → 5mm gap → flange →
# cap. Lower: beam → plate → collar → bearing → 5mm gap → cap (the stub's shoulder bears on the cap).
LT_UBRG_ZC   = LT_TBEAM_Z0 - LT_BRG_PLATE_T - LT_HUB_RING_ABOVE_UP   # 2151.35 — upper bearing center
LT_LBRG_ZC   = LT_BBEAM_Z1 + LT_BRG_PLATE_T + LT_HUB_RING_ABOVE_LO   # 212.15 — lower bearing center
LT_HUB_CAP_DZ    = LT_BRG_W / 2 + LT_HUB_RUN_GAP + LT_STUB_FLANGE_T  # 32.5 — upper bearing center → cap face
LT_HUB_CAP_DZ_LO = LT_BRG_W / 2 + LT_HUB_RUN_GAP                     # 17.5 — lower bearing center → cap face
DRUM_H_LT     = LT_UBRG_ZC - LT_HUB_CAP_DZ       # 2117.35 — drum CAP-TOP Z (top-cap top face)
LT_DRUM_Z_BOT = LT_LBRG_ZC + LT_HUB_CAP_DZ_LO    # 229.65 — drum BOTTOM Z (bottom-cap underside = drum sill)
LT_WIPER_Z    = (LT_DRUM_Z_BOT + LT_WIPER_END, DRUM_H_LT - LT_WIPER_END)   # the brushes and their holders, end to end
assert 0 < LT_END_SEAL_W - LT_WIPER_END <= 3
LT_HOLDER_RIVET_N    = math.ceil((LT_WIPER_Z[1] - LT_WIPER_Z[0]) / LT_HOLDER_RIVET_PITCH) + 1   # first row of each holder; a second row stands between them, one fewer
LT_HOLDER_RIVET_STEP = (LT_WIPER_Z[1] - LT_WIPER_Z[0]) / LT_HOLDER_RIVET_N   # 107.5 — the spacing as drilled, inside the LT_HOLDER_RIVET_PITCH limit
LT_BRG_STANDOFF  = LT_STUB_FLANGE_T + LT_HUB_RUN_GAP   # 20 — top cap → upper-bearing bottom
LT_BEAM_STANDOFF = LT_TBEAM_Z0 - DRUM_H_LT             # 65.15 — top cap → top-beam underside
LT_LBRG_Z0       = LT_LBRG_ZC - LT_BRG_W / 2           # 199.65 — lower-bearing bottom
LT_COLLAR_Z0     = LT_LBRG_ZC - LT_HUB_RING_ABOVE_LO   # 192 — lower collar bottom (on the mount plate)
LT_TOPRING_Z0    = LT_UBRG_ZC - LT_HUB_RING_BELOW      # 2133.35 — upper ring bottom
LT_STUB_SHAFT_L  = LT_HUB_RUN_GAP + LT_BRG_W           # 30 — upper stub, flange face → shaft end (flush with the inner race)
LT_STUB_BOT_L    = LT_HUB_RUN_GAP + LT_BRG_W + LT_CIRCLIP_GROOVE_W + LT_CIRCLIP_LAND   # 34.65 — lower stub, cap underside → shaft end (past the beam-side circlip groove; over the plate's Ø80 bore)
assert LT_HUB_RUN_GAP >= LT_CIRCLIP_GROOVE_W + LT_CIRCLIP_LAND   # each drum-side circlip groove fits in the running gap
assert LT_DRUM_Z_BOT - (LT_COLLAR_Z0 + LT_COLLAR_H) >= LT_HUB_RUN_GAP - 1e-9                       # rotating cap → collar top
assert (LT_LBRG_Z0 - LT_CIRCLIP_GROOVE_W) - LT_COLLAR_Z0 >= LT_HUB_RUN_GAP - 1e-9                   # beam-side circlip → plate
LT_RETAINER_CLR  = LT_TBEAM_Z0 - (LT_UBRG_ZC + LT_BRG_W / 2 + LT_RETAINER_T + LT_RETAINER_SCREW_K)   # retainer screw head top → top-beam underside (in the plate hole)
assert LT_RETAINER_CLR >= 3, LT_RETAINER_CLR
LT_DRUM_HEIGHT = DRUM_H_LT - LT_DRUM_Z_BOT                      # 1888.9 — drum overall: bottom-cap underside → top-cap top
LT_DRUM_CHAN_RIVET_N = int((LT_DRUM_HEIGHT - 2 * (LT_DRUM_CHAN_COPE + 2 * LT_RIVET_D)) / LT_DRUM_CHAN_RIVET_PITCH) + 1   # 16 per channel, the end ones clear of the coped inner leg
LT_DRUM_CHAN_RIVET_END = (LT_DRUM_HEIGHT - (LT_DRUM_CHAN_RIVET_N - 1) * LT_DRUM_CHAN_RIVET_PITCH) / 2   # 44.4 — first rivet from either end of the drum
LT_HOLDER_END_RIVET_N = LT_DRUM_CHAN_RIVET_N - 1   # 15 — an end holder's inner-flange row, each rivet midway between two of the channel's
LT_DRUM_FILL_L = LT_DRUM_HEIGHT - 2 * LT_DRUM_CHAN_COPE   # drum channel filler strip = the inner leg's length
LT_DRUM_CLEAR_H = LT_DRUM_HEIGHT - LT_CAP_TOP_T - LT_CAP_BOT_T  # 1873.2 — standing clear height, cap inner face → cap inner face
LT_OPERATOR_HEADROOM = LT_DRUM_CLEAR_H - LT_OPERATOR_H          # 93.2 — operator head → top-cap underside
LT_SILL_H      = 80   # housing SILL band height (mm) — closes each opening below the drum
LT_HEADER_H    = 150  # housing HEADER band height (mm) — closes each opening above the drum
# Axle-beam notch: the skin extension is notched round each beam and the gap filled with the panel's 3/4in 8694K97 EPDM
# (cut from the drum-end seal roll's 1-1/4in band), sized so the foam works mid-range (25–50% compression, aim 37.5%).
LT_BEAM_NOTCH_SEAL_T    = 0.75 * 25.4   # 19.05 — 8694K97 free thickness (= HP_EPDM_T)
LT_BEAM_NOTCH_SEAL_COMP = 0.375         # target compression in the notch gap
LT_BEAM_NOTCH_SEAL_L    = 300           # ~foam per penetration (wrap + both sides), 4 penetrations
LT_BEAM_NOTCH_DEG = math.degrees((LT_AXLE_BEAM_W + 2 * LT_BEAM_NOTCH_SEAL_T * (1 - LT_BEAM_NOTCH_SEAL_COMP)) / (2 * LT_HOUSING_R))   # 5.34 — half-angle (deg) of the skin-extension notch round each axle beam
LT_BEAM_NOTCH_W   = round(2 * math.radians(LT_BEAM_NOTCH_DEG) * LT_HOUSING_R)     # 75 — developed notch width, cut to whole mm
LT_BEAM_NOTCH_GAP = (LT_BEAM_NOTCH_W - LT_AXLE_BEAM_W) / 2                         # 12.1 — foam gap per side of the beam
LT_BEAM_NOTCH_SEAL_COMP_CUT = 1 - LT_BEAM_NOTCH_GAP / LT_BEAM_NOTCH_SEAL_T          # 0.365 — compression as cut
assert 0.25 <= LT_BEAM_NOTCH_SEAL_COMP_CUT <= 0.50, LT_BEAM_NOTCH_SEAL_COMP_CUT
assert LT_END_SEAL_LEN + 4 * LT_BEAM_NOTCH_SEAL_L <= LT_END_SEAL_STRIPS * LT_END_SEAL_STOCK   # the notch seals come off the drum-end roll's 1-1/4in band
# ── Drum LOCK — a retractable (rest-notch) spring plunger, McMaster 97158A120 (eng-specs drawing), screwed through
# the BOTTOM cap drops into a receiver block welded on the bottom axle beam. It sits on the beam line (90° off the
# opening centre), so one block each side of the hub locks the drum at EXIT (opening → walkway, the lock pose for
# every panel swing) or ENTER (the as-modelled pose). Captive — never removed. Its integral collar seats on the cap
# top (no jam nut: the 12mm thread can't take the cap + a nut) and the thread hangs below the cap; the retracted pin
# ends flush with the thread end. Design torque 3 × the 41 N·m swing-stop case (drum unbalance 3.5 kg·m,
# I ≈ 4.2 kg·m²) → ~380 N on the Ø8 pin at r320: ~8 MPa pin shear, ~10 MPa bearing in the 1018 block. The pin
# is a sliding fit along Z, so it adds no axial load to the hub.
LT_TLOCK_R        = 320    # plunger axis radius from the drum axis
LT_TLOCK_ANG      = 90     # drum-local angle (deg from +X, as-modelled ENTER pose: opening centred on 180°)
LT_TLOCK_YD       = (DRUM_CY - LT_TLOCK_R, DRUM_CY + LT_TLOCK_R)   # 861 / 1501 — the two receiver blocks
LT_TLOCK_PIN_D    = 8      # 97158A120 pin Ø8.000 −0.035
LT_TLOCK_TRAVEL   = 8      # pin projection beyond the thread end, extended (97158A120 drawing) = its travel
LT_TLOCK_THREAD   = 16     # M16×1.5 thread, tapped through the cap
LT_TLOCK_PITCH    = 1.5
LT_TLOCK_THREAD_L = 12     # thread length, collar face → thread start
LT_TLOCK_L        = 67.3   # thread start → knob end, pin extended
LT_TLOCK_COLLAR_D = 23     # integral collar Ø, seats on the cap top (scaled from the drawing — confirm at receipt)
LT_TLOCK_COLLAR_T = 2      # collar thickness (scaled — confirm at receipt)
LT_TLOCK_NECK_D   = 16     # neck Ø between collar and knob (scaled — confirm at receipt)
LT_TLOCK_KNOB_D   = 35     # knob Ø (97158A120 drawing)
LT_TLOCK_KNOB_L   = 29.7   # knob length to the end (scaled — confirm at receipt)
LT_TLOCK_SLEEVE_D = 26     # knob Ø below its head (scaled — confirm at receipt)
LT_TLOCK_HEAD_L   = 8.5    # knob head length, full Ø to the end (scaled — confirm at receipt)
LT_TLOCK_HANG     = LT_TLOCK_THREAD_L - LT_CAP_BOT_T                    # 4.06 — thread below the cap underside
LT_TLOCK_TIP_RUN  = LT_DRUM_Z_BOT - LT_TLOCK_HANG                       # 224.39 — retracted pin tip (= thread end)
LT_TLOCK_RUN_CLR  = 3      # retracted pin / thread end → block top, the running clearance
LT_TLOCK_KNOB_TOP = LT_TLOCK_L - LT_TLOCK_THREAD_L + LT_TLOCK_TRAVEL    # 63.3 — knob end above the drum floor, knob in the rest notch
LT_TLOCK_BLK_W    = 38.1   # receiver block along X — 1 × 1-1/2in 1018 flat bar, the 1-1/2in face across the beam
LT_TLOCK_BLK_L    = 25.4   # receiver block along Yd
LT_TLOCK_BLK_TOP  = LT_TLOCK_TIP_RUN - LT_TLOCK_RUN_CLR                # 221.39
LT_TLOCK_BLK_H    = LT_TLOCK_BLK_TOP - LT_BBEAM_Z1                     # 43.29 — welded on the bottom-beam top
LT_TLOCK_HOLE_D   = LT_TLOCK_PIN_D + 0.5                                # match-drilled through the cap's tap-drill hole, drum at the lock pose
LT_TLOCK_HOLE_DEPTH = 15
LT_TLOCK_ENGAGE   = LT_TLOCK_TRAVEL - LT_TLOCK_RUN_CLR                  # 5 — pin depth in the block
LT_TLOCK_WELD     = 3      # fillet leg, block → beam all round (the 0.120in wall limits it)
assert LT_TLOCK_ENGAGE >= 5, LT_TLOCK_ENGAGE
assert LT_TLOCK_TIP_RUN - LT_TLOCK_BLK_TOP >= 3, "retracted pin drags on the block"
assert LT_TLOCK_HANG > 0, "thread too short to pass the cap"
assert LT_TLOCK_HOLE_DEPTH >= LT_TLOCK_ENGAGE + 3, LT_TLOCK_HOLE_DEPTH
assert LT_TLOCK_R + max(LT_TLOCK_KNOB_D, LT_TLOCK_COLLAR_D) / 2 + 3 <= LT_CAP_OD / 2 - LT_RIM_LEG, "plunger hits the rim-angle flat leg"
assert LT_TLOCK_R + LT_TLOCK_BLK_L / 2 + 5 <= LT_HOUSING_RING_R - LT_HOUSING_RING_LEG, "block hits the housing rivet ring"
assert LT_TLOCK_R - LT_TLOCK_BLK_L / 2 >= LT_BRG_PLATE_OD / 2 + 20, "block crowds the bearing mount plate"
assert LT_TLOCK_BLK_W + 2 * LT_TLOCK_WELD <= LT_AXLE_BEAM_W, "no fillet room on the beam top"
LT_HANDLE_STILE_T      = 3.05 # handle stile wall (mm) — 1.500 × 1.500 × 0.120in mild-steel RHS stock
LT_HANDLE_STILE_PLUG_H = 50   # solid tapped plug in each stile end, depth (mm); section = the stile bore
LT_STILE_SCREW_L       = 50   # F4 stile → cap M10×50 flat head (ll-csk-m10x50, shared with F2), length overall (mm)
LT_HANDLE_STILE_BOLT_ENGAGE = LT_STILE_SCREW_L - LT_CAP_TOP_T   # 42.06 — M10 thread in the plug below the 5/16in cap (mm)
LT_STILE_TAP_DEPTH     = 45   # blind M10 full-thread depth in the plug: a solid floor under it, so the thread opens no light path into the stile (mm)
assert LT_HANDLE_STILE_BOLT_ENGAGE + 2 <= LT_STILE_TAP_DEPTH <= LT_HANDLE_STILE_PLUG_H - 5, "F4 screw bottoms or the tap breaks through the plug"
HP_PULL_HANDLE_FOOT_T = 6.86 # 1871A65 flat end-tab thickness, 0.27in (datasheet)
HP_PULL_HANDLE_FOOT_H = 56   # 1871A65 flat end-tab length on the mounting face (~2.2in, scaled from the McMaster drawing — confirm at receipt)
HP_PULL_HANDLE_RAMP   = 45   # 1871A65 bend: tab end → start of the straight grip, along the handle (~1.75in, scaled)
HP_PULL_HANDLE_HOLE_PITCH = 25.4  # 1871A65: 2 screw holes per tab, 1.00in apart (datasheet)
HP_PULL_HANDLE_SCREW_D    = 6     # M6×1.0 — the handle's 1/4in screw holes pass it
HP_PULL_HANDLE_SCREW_L    = 20    # M6 × 20 18-8 hex (91287A137, the spray pack): tab 6.86 + ⅛in skin + rivnut flange → ~9mm into the M6 rivnut
HP_PULL_HANDLE_SCREW_HEAD_D, HP_PULL_HANDLE_SCREW_HEAD_H = 11.5, 4.0   # ISO 4017 M6 hex head (across corners ≈ 11.5, k 4)
HP_RIVNUT_FLANGE_D, HP_RIVNUT_FLANGE_T, HP_RIVNUT_BODY_D, HP_RIVNUT_L = 12.7, 0.8, 9.9, 14.7   # M6×1.0 twist-resistant steel rivnut, 0.7–4.2mm grip (McMaster catalog row; confirm on the SKU drawing)
HP_RIVNUT_DRILL_D = 10    # M6 rivnut hole (catalog drill size)
LT_FRAME_WELD  = 6   # fillet leg (mm) — cage member junctions + bearing mount plate → beam

# Transport swung-panel door clearance — the bay front-right corner (BAY_FRONT_X, PANEL_CORNER_YD_R), the outermost point of
# the swept assembly, rotated SWING_LOCK_DEG about the pivot lands at this X (58.6mm inboard of the panel plane, X0). The
# closed cargo doors' inner face is outboard of that plane, so its offset adds. A design figure: the doors are measured at fit-up.
SWUNG_FRAME_MIN_X = (PIVOT_X + (BAY_FRONT_X - PIVOT_X) * math.cos(math.radians(SWING_LOCK_DEG))
                     - (PANEL_CORNER_YD_R - PIVOT_YD) * math.sin(math.radians(SWING_LOCK_DEG)))
SWUNG_DOOR_CLEARANCE_MM = round(SWUNG_FRAME_MIN_X - CARGO_DOOR_INNER_X)     # 114 — to the closed doors' inner face (the nearer door frame: SWUNG_HEADER_CLEARANCE_MM)

# Evaporative cooler — external mount (rev 7: was interior on pinhole wall)
# Cooler ground-placed outside container, connected via 200mm flex duct
# through pinhole wall, Z-centered with ext power panel, between the folded cargo door and the panel.
# PRODUCT (dimension-audit resolution): Hessaire MC18MT, 115V AC 82W / 1300 CFM
# (run on LOW to match the Ø200 duct), fed by an internal 12V→120V inverter on
# Circuit E.  Replaces the fictional "Portacool Jetstream 110 12V DC". 508×254×711.
EVAP_DUCT_X  = 1330    # duct penetration center X (mm) — past the free edge of the near cargo door when it is folded back
EVAP_DUCT_Z  = 1900    # duct penetration center Z (mm) — Z-centered with ext power panel
EVAP_DUCT_D  = 200     # duct outer diameter (mm)
# Cooler inlet = a fabricated light-trap BAFFLE BOX on the pinhole wall's inside face (Ventilation Sheet 5): the cooler flex
# plugs in from outside on a gasketed push-in coupling seated in the box's back plate; inside, air hits a baffle hung from the
# lid, runs DOWN the back channel, under the baffle and UP the front channel, out a slot in the top (two 180° turns — no line
# of sight for light). A gasketed push-in end cap closes the inlet flush for transport. Sized to stay clear of the hinged
# panel's 56° transport swing (check_swing_sweep.py): its tightest bands are Z1800–2000 and Z2200 up.
EVAP_BOX_X0, EVAP_BOX_X1 = 1185, 1475   # box width (X) — between the pull cords and the power panel's cover hood
EVAP_BOX_Z0, EVAP_BOX_Z1 = 1550, 2150   # box height (Z) — top 50mm under the Z2200 swing band
EVAP_BOX_T        = 1.0     # galvanized sheet (20 ga), matte black inside
# Box → wall fixing (2026-12-21): the back plate runs EVAP_BOX_FLANGE past the lid and the floor as two bolting flanges, each
# over a horizontal 5/16 × 1in A36 flat bar stitch-welded to the wall's inner flats. A bar one pitch + one inner flat long always
# spans a whole inner flat, wherever the corrugation phase falls; it is tapped M8 where it bridges a recess, so the bolt tail
# stands in the recess. The box stands off the wall by the bar thickness; its front stays at EVAP_BOX_FRONT_YD.
EVAP_BOX_FLANGE   = 25      # back-plate flange past the lid and the floor (Z)
EVAP_WALL_BAR_T   = 5 / 16 * 25.4   # 7.94 — wall bar thickness (Yd) = the box's standoff
EVAP_WALL_BAR_W   = 25.4    # wall bar width (Z), 1in
EVAP_WALL_BAR_L   = 350     # wall bar length (X), centered on the box
assert EVAP_WALL_BAR_L >= CONTAINER_CORR_PITCH + CONTAINER_CORR_VALLEY, "a cooler wall bar may miss a whole inner flat"
EVAP_WALL_BOLT_DX = 40      # M8 flange bolts drawn at box center ± this (taps located over a recess on site, ≥40mm apart)
EVAP_WALL_BOLT_D, EVAP_WALL_BOLT_L, EVAP_WALL_WASHER_T = 8, 20, 1.6   # M8×20 class 8.8 zinc + 16mm OD flat washer (91280A083 / 91166A270)
EVAP_WALL_BOLT_TAIL = EVAP_WALL_BOLT_L - EVAP_WALL_WASHER_T - EVAP_BOX_T - EVAP_WALL_BAR_T   # 9.46 — tail past the bar, into the recess
assert EVAP_WALL_BOLT_TAIL < CONTAINER_CORRUGATION_DEPTH - CONTAINER_WALL_SHEET_T, "cooler flange bolt tail hits the outer crest"
assert EVAP_BOX_FLANGE / 2 >= 1.5 * EVAP_WALL_BOLT_D, "cooler flange bolt under 1.5·D from the flange edge"
EVAP_BOX_YD0      = EVAP_WALL_BAR_T                        # back plate's wall face (Yd)
EVAP_BOX_FRONT_YD = 180                                    # box front face off the wall (Yd) — the swing-sweep clearance is set here
EVAP_BOX_D        = round(EVAP_BOX_FRONT_YD - EVAP_BOX_YD0)   # 172 — box depth (Yd), back plate to front
EVAP_BAFFLE_YD    = 75      # baffle plane off the back plate: back channel 0–75 (down), front channel 75–EVAP_BOX_D (up)
EVAP_BAFFLE_GAP   = 80      # baffle stops this far above the box floor (the turn under it)
EVAP_SEAT_L       = 20      # the stub's run inside the box past the back plate — the coupling's gasket seats here
# Wall sleeve: a Ø8in galvanized duct stub seam-sealed into the back plate, through the wall hole to just inside the outer
# crests. The light seal is at the hole: the stub → hole gap is sealed from outside (Sikaflex-1a), so no outside light runs
# along the corrugation recesses behind the back plate.
EVAP_STUB_OD      = 8 * 25.4   # 203.2 — 8in galvanized duct
EVAP_STUB_RECESS  = 2          # stub's outer end, inside the outer crest plane
EVAP_PLATE_HOLE_D = round(EVAP_STUB_OD) + 3   # 206 — back-plate hole the stub passes, fitted to the stub at fab
EVAP_STUB_L       = round(EVAP_SEAT_L + EVAP_BOX_T + EVAP_BOX_YD0 + CONTAINER_CORRUGATION_DEPTH - EVAP_STUB_RECESS)   # 57
EVAP_WALL_HOLE_D  = 210     # hole through the wall for the stub — confirm against the coupling on arrival (docs/TODO.md)
assert EVAP_WALL_HOLE_D > EVAP_STUB_OD, "cooler wall hole does not pass the stub"
EVAP_COUPLING_L     = 108   # gasketed 8in push-in coupling on the flex end (spiral coupling, 4-1/4in long)
EVAP_COUPLING_IN    = EVAP_STUB_L + EVAP_STUB_RECESS   # 59 — pushes in from the outer crest plane to the stub's inner end
# Physical dimensions (used for transport stowage sizing) — real Hessaire MC18M
EVAP_W     = 508     # cooler width, along X where it runs outside (mm)  — 20 in
EVAP_D     = 254     # cooler depth along Yd (mm) — 10 in
EVAP_H     = 711     # cooler height (mm)         — 28 in
EVAP_CFM_RATED = 1300  # Hessaire MC18M rated airflow (CFM); run on LOW to match the Ø200 duct (injected via facts.yml cooler_cfm_rated)
EVAP_WEIGHT_LB = 16    # Hessaire MC18M assembled/dry weight (lb) — datasheet; injected via facts.yml cooler_weight_lb
EVAP_WEIGHT_KG = round(EVAP_WEIGHT_LB * 0.4536)   # = 7 kg (derived; cooler_weight_kg)
# Transport stowage — on the widened near walkway, its narrow side along X, midway between the 2nd and 3rd wall brackets. It goes
# in after the panel is parked and comes out before the panel swings back. Clear of the bottom transport stay by over 200mm.
EVAP_STOW_L    = EVAP_D  # stowed size along X (mm)
EVAP_STOW_W    = EVAP_W  # stowed size along Yd (mm)
EVAP_STOW_X    = round((WALKWAY_BRACKET_XS[1] + WALKWAY_BRACKET_XS[2] - EVAP_STOW_L) / 2)   # 1203 — stowage left edge X (mm)
EVAP_STOW_YD   = 2       # off the pinhole wall (mm)
EVAP_STOW_Z    = 160     # sits on raised grating surface (WALKWAY_H 140 + 20mm pad) [+10 for 25mm grate]

# ── Inverter — Circuit E 12V→120V AC for the evaporative cooler ───────────────
# Victron Phoenix 12/375 (GFCI version): 235×120×72mm, ~2.3kg.  Wall-mounted
# INSIDE the container on the pinhole wall, below the electrical panel (EP) and
# above the battery bank — short DC run to the battery, GFCI AC out to the
# external power panel.  See electrical-report.md §AC isolation & safety.
# Victron Phoenix 12/375 120V VE.Direct GFCI (PIN123750510; eng-specs/Inverter-VE.Direct-12V-24V-48V-375VA-120V-GFCI.pdf):
# 181.3mm over the mounting feet (166 body) × 259.9mm long × 84.4mm deep; the DC terminals stand past that. Stands beside the battery
# stack, against the EP column's right lip, terminals UP (the processing tray is below).
INVERTER_Z   = 205     # bottom Z (mm) — clear of the near-walkway cantilever plate + M12 bolt (top Z200); top Z465, the terminals above it
INVERTER_W   = 181.3   # width along X (mm), over the feet
INVERTER_H   = 259.9   # height (mm), without the DC terminals on top
INVERTER_D   = 84.4    # protrusion from the backboard (Yd, mm)
EP_FACE_YD   = 18      # EP backboard front face: the 18mm board sits on the wall's inner flats (Yd 0); every board-mounted depth counts from here
INVERTER_X   = math.floor(1829 + 400 - 6 - INVERTER_W)   # 2041 — left edge X (mm): against the EP column's right lip (EP_X + EP_COL_W − 6 − W), down to whole mm (EP_X/EP_COL_W defined below; asserted there)
# Its two battery terminals, terminals up and seen from the room: near the right-hand (low-X) edge, − outside, + inside. Scaled off Victron's drawing.
INV_TERM_DX = {"-": 43.4, "+": 55.5}   # center from the INVERTER_X edge
INV_TERM_W, INV_TERM_YD, INV_TERM_UP = 12.1, (9, 50), 11.7   # each one's width · near and far face off the backboard · height past the case
INV_GND_DX, INV_GND_W, INV_GND_YD, INV_GND_UP = 138.6, 14, (5, 18), 11.7   # its case ground lug on the same end (screw clamp): center from the INVERTER_X edge · width · faces off the backboard · height. Scaled off Victron's drawing
INV_LED_DX, INV_LED_YD = (118, 129), 65.4   # its green and red lights on the same end: from the INVERTER_X edge · off the backboard. Scaled off Victron's drawing of the plain 12/375, whose end is the same

# Circuit E power — the Hessaire MC18MT draws 82W AC; on the 12V battery bus through the
# 12V→120V inverter that is 85 ÷ 0.88 efficiency = 97W. COMPUTED so the bus draw can't drift
# (was a literal COOLER_W=97 in calculate_energy_budget + restated raw in ~6 docs).
EVAP_COOLER_W_AC    = 82      # Hessaire MC18MT AC draw — 82 W, 0.7 A at 115 V (Home Depot spec listing, 2026-12-21; was 85 W from the MC18M)
INVERTER_EFFICIENCY = 0.88    # Victron Phoenix 12/375 pure-sine efficiency
EVAP_COOLER_W_BUS   = round(EVAP_COOLER_W_AC / INVERTER_EFFICIENCY)   # = 97 (12V-bus draw)

# ── External power panel (pinhole wall exterior, near EP) ─────────────────────
PWR_PANEL_X = 1528   # power panel left edge X (mm) — between the cooler's light-trap box and the EP
PWR_PANEL_W = 340    # face plate width (mm)
PWR_PANEL_H = 240    # face plate height (mm)
PWR_PANEL_Z = 1830   # face plate bottom Z (mm) — exterior; kept here (no beam clash). NOTE: the interior
                     # EP DROPPED 150 in rev11 for brace-beam clearance, so it's no longer co-centered.
PWR_PANEL_D = 3      # face plate thickness (mm) — fabricated steel plate carrying the devices
# The panel is a RECESSED steel pan so nothing projects past the ISO shipping envelope: the face plate sits just
# inside the room, four pan walls run from its edge out through the wall to the skin, and a flange laps the skin.
PWR_PANEL_PROUD    = 44.5  # room for the devices proud of the face plate in transport: the E-stop is the deepest (the cooler outlet's cover comes off)
PWR_PANEL_SKIN_CLR = 2.5   # that room ends this far inside the wall's outer skin
PWR_PANEL_FACE_Y   = round(-WALL_T + PWR_PANEL_PROUD + PWR_PANEL_SKIN_CLR)   # 17 — face plate EXTERIOR surface (Y; +Y = into the room)
PWR_PANEL_SHROUD_T = 3     # pan wall thickness (mm), welded round the face plate's edge
PWR_PANEL_BOX_D    = PWR_PANEL_FACE_Y + WALL_T     # 47 — pan wall depth: face plate → wall skin
PWR_PANEL_FLANGE   = 30    # exterior flange round the pan mouth, lapping the corrugation crests
PWR_PANEL_CLOSURE_T = 3    # steel valley closures welded into each valley the flange bridges, at its outer edge (cut to the measured profile)
PWR_PANEL_CUTOUT_W = PWR_PANEL_W + 2 * PWR_PANEL_SHROUD_T   # 346 — wall cutout (the pan's outside)
PWR_PANEL_CUTOUT_H = PWR_PANEL_H + 2 * PWR_PANEL_SHROUD_T   # 246
PWR_PANEL_COVER_D  = 90    # interior cover hood depth behind the face plate (encloses the device bodies + terminals)
PWR_PANEL_COVER_T  = 1.5   # hood sheet (16 ga), open at the bottom for the cable entries
# Hood fixing: 4 M6 threaded rods through the face plate's corners — a closed cap nut on a bonded sealing washer outside, washer +
# nyloc inside, then the hood's back on a washer + nyloc.
PWR_HOOD_ROD_D, PWR_HOOD_ROD_L = 6, 115   # M6 rod, cut length (mm)
PWR_HOOD_ROD_IN    = 15    # rod center from the plate's edges (mm)
PWR_HOOD_ROD_HOLE  = 6.6   # clearance hole, face plate + hood back (mm)
PWR_HOOD_SEAL_OD, PWR_HOOD_SEAL_T = 14, 2.5     # bonded sealing washer, M6 (mm)
PWR_HOOD_CAP_AF, PWR_HOOD_CAP_H, PWR_HOOD_CAP_IN = 10, 12, 8   # M6 cap nut: hex, height, rod depth inside it (mm)
PWR_HOOD_ROD_Y0    = PWR_PANEL_FACE_Y - PWR_HOOD_SEAL_T - PWR_HOOD_CAP_IN    # rod's outer end (Yd)
PWR_HOOD_WASHER_T, PWR_HOOD_NUT_H = 1.6, 6      # M6 washer (93475A250), M6 nyloc (93625A250)
PWR_HOOD_ROD_TAIL  = (PWR_HOOD_ROD_Y0 + PWR_HOOD_ROD_L) - (PWR_PANEL_FACE_Y + PWR_PANEL_D + PWR_PANEL_COVER_D + PWR_HOOD_WASHER_T + PWR_HOOD_NUT_H)
assert PWR_HOOD_ROD_TAIL >= 2, "hood rod too short for its nut"
assert PWR_PANEL_FACE_Y - PWR_HOOD_SEAL_T - PWR_HOOD_CAP_H > -WALL_T, "hood cap nut proud of the wall skin"
# Face-plate device layout (mm from the plate's lower-left corner, viewed from outside) — SINGLE SOURCE for the
# 3D model and the face-plate fabrication sheet (Electrical Sheet 8):
PP_MC4_XS   = (57, 83)              # + / − MC4 bulkhead columns (Ø17 holes)
PP_MC4_PITCH = 34                   # row pitch of the 3 string pairs, the middle pair on the plate's mid-height
PP_MC4_ZS   = tuple(PWR_PANEL_H // 2 + k * PP_MC4_PITCH for k in (-1, 0, 1))   # (86, 120, 154) — string-pair row heights
PP_MC4_VF   = tuple(z / PWR_PANEL_H for z in PP_MC4_ZS)                         # … as a fraction of PWR_PANEL_H (3D + lint)
PP_ESTOP_XY = (150, 100)            # E-stop center (22mm mount)
# McMaster 8382K265 22mm panel-mount E-stop, both E-stops (eng-specs/8382K265 drawing): Ø1-9/16in head 1-3/4in proud of the panel, body
# 1-3/16 × 1-11/16in and 1-13/16in deep behind it. Head length, collar Ø and the body's rise over the hole's center scaled from the drawing.
ESTOP_BTN_D, ESTOP_BTN_L, ESTOP_NECK_D, ESTOP_PROUD = 39.7, 28.6, 29.5, 44.5
ESTOP_BODY_W, ESTOP_BODY_H, ESTOP_BODY_D, ESTOP_BODY_UP = 30.2, 42.9, 46.0, 23.2   # its collar's locking lever is the highest point
ESTOP_HOLE_D = 22.3                 # standard 22mm operator cutout
ESTOP_PLATE_W, ESTOP_PLATE_H, ESTOP_PLATE_T = 44, 70, 3   # interior E-stop's steel plate over a window in the 18mm EP fascia
                                    # (a 22mm operator clamps ≤6mm; the exterior one mounts in the 3mm face plate)
ESTOP_WINDOW_W, ESTOP_WINDOW_H = ESTOP_BODY_W + 4, 50   # fascia window the body passes through
assert ESTOP_WINDOW_H >= 2 * ESTOP_BODY_UP + 3
# Shore inlet, lying on its side: Leviton 5278-CWP, NEMA 5-15P (eng-specs/leviton-5278-cwp-drawing.jpg; opening and screws: its instructions).
PP_INLET = (256, 201)               # its CENTER on the face plate: x, y
PP_INLET_HOLE = 58                  # round opening, 2.3in
PP_INLET_COVER, PP_INLET_COVER_D = (115.9, 72.2), 26.8      # flange with its flip cover, long side × short side · proud of the plate
PP_INLET_FLANGE_T, PP_INLET_LID_L = 11, 80                   # flange alone · open flip cover, both scaled from the drawing
PP_INLET_BODY, PP_INLET_SCREWS = (42.8, 42.1), (82.6, 47.6)  # body behind the plate, diameter × depth · its four #6-32 screws, tapped into the plate
# Cooler outlet, lying on its side: Leviton W5320 (eng-specs/w5320-dimensional-drawing-RS-en-leviton.pdf). Its strap lies on the plate's
# outside over a gasket; its two #6-32 screws, which hold the in-use cover too, are tapped into the plate either side of the opening.
OUTLET_L, OUTLET_W, OUTLET_D = 67.3, 33.6, 25.4      # body: along the strap, across it, overall depth
OUTLET_TERM_W, OUTLET_FACE = 40.4, 5.2               # over the terminal screws · faces proud of the strap
OUTLET_STRAP_L, OUTLET_STRAP_W, OUTLET_STRAP_T = 106.7, 33.3, 1.3   # strap (thickness scaled from the drawing)
OUTLET_SCREW_PITCH, OUTLET_SCREW_TAP = 83, 2.7       # its #6-32 mounting screws, through the plate into the box behind it · #6-32 tap drill
OUTLET_GASKET = (120, 56, 2.4)                       # neoprene gasket under the strap, w × h × thickness, cut close round the body
PP_DUPLEX   = (246, 79, 70, 43)     # its opening: CENTER x, y, w, h — passes the terminals, leaves steel for the two screws
# Leviton 5981-UCL in-use cover, horizontal (dealer sizes 5.38 × 5.56 × 3.08in). It stands past the wall skin, so it comes off for
# transport and a gasketed blank plate of the same outline goes on in its place.
PP_DUPLEX_COVER, PP_DUPLEX_COVER_D, PP_DUPLEX_COVER_T = (136.7, 141.2), 78.2, 3   # w × h · depth · wall (assumed)
PP_BLANK_T, PP_BLANK_GAP, PP_BLANK_FOAM_T, PP_BLANK_FOAM_W, PP_BLANK_HOLE = PWR_PANEL_COVER_T, 14, 3 / 4 * 25.4, 12.7, 4   # hood-sheet offcut · its height off the plate = the foam squeezed · foam strip as bought, slit width · #6-32 clearance
PP_COVER_GAP = 15                   # clear gap between the two covers (inlet above, outlet below)
assert PP_INLET[1] - PP_INLET_COVER[1] / 2 - PP_DUPLEX[1] - PP_DUPLEX_COVER[1] / 2 >= PP_COVER_GAP, "inlet and outlet covers too close"
assert PWR_PANEL_FACE_Y - PP_BLANK_GAP - PP_BLANK_T - 5 > -WALL_T, "blank plate or its screw heads proud of the wall skin"
# 120V side in fixed cable and closed boxes: 14/2 UF-B with ground between one-gang PVC boxes (Carlon E980DFN or equal).
AC_BOX, AC_BOX_WALL = (115.3, 71.1, 58.4), 3         # long side × short side × depth · wall (assumed)
AC_BOX_SCREW_PITCH = 83.3                            # the box's own two #6-32 screws: the one-gang device pitch, 3.28in
AC_HUB_D, AC_HUB_L = 26, 22                          # watertight 1/2in cable connector outside the box (assumed: no part chosen yet)
AC_CABLE = (10.7, 4.3)                               # the flat cable, wide × thick; drawn round at its wide side
AC_HUB_YD, AC_INLET_HUB_DX = 50, 40                  # the panel boxes' connectors: Yd of both · the shore box's, from its center toward the board
AC_CHARGER_AT, AC_INVERTER_AT = (171.55, 746.15), (88, 558)         # center (Yd, Z) of the open front: the charger's outlet box on the left side lip, facing the board; the inverter's inlet box on the right one, facing down
AC_CORD_PLUG, AC_CORD_SOCKET = (2147, 60, 176), (34, 50)             # inverter cord: flat plug under the inverter's outlet, X, Yd, bottom Z · socket diameter × length
# Solar joining busbars, on the plate's inner face: Blue Sea 2314 with cover (eng-specs/2314.jpg), one for + and one for −, upright.
PV_BUS_L, PV_BUS_W, PV_BUS_H, PV_BUS_TERM = 106.68, 22.86, 31.75, 15.88   # base · overall height with the cover · terminal level
PV_BUS_PITCH, PV_BUS_STUD, PV_BUS_MOUNT = 10.41, 64.77, 90.49             # #8-32 screws (5) · #10-32 studs · M5 mounting holes
PP_PV_BUS = ((15, 120.35), (106, 148))   # + / − busbar centers: beside the sockets; the − one stands up so its cables clear the E-stop body
PV_BUS_BOLT_HOLE = 5.5
PV_BUS_BASE_H, PV_BUS_BODY_L, PV_BUS_COVER_L, PV_BUS_COVER_T = 5, 79, 83, 6   # base flange, raised body and cover, scaled from the drawing
PV_PIGTAIL_SCREW = ((1, 2, 4), (1, 2, 3))   # busbar #8 screw taken by the PV1, PV2, PV3 pigtails, on the + and the − busbar (0 = the feed)
RING8_D = 0.38 * 25.4               # #8 ring terminal's ring (7113K459)
# Solar cable, 10 AWG: conductor 3.02 + 2 × (0.85 insulation + 1.08 sheath), Renogy's published 10 AWG figures.
PV_CABLE_OD = 6.9
PV_CABLE_HOLE = 13                  # its two holes through the 18mm MPPT cross-member
PV_HOOD_HOLE = 11                   # its hole in the hood's side, lined with a rubber grommet from the assortment
PV_HOOD_HOLE_YD, PV_HOOD_HOLE_UP = 32, 34   # that hole: distance off the wall's inner face, height above the hood's bottom edge
PV_PLUG_D, PV_PLUG_L = 19, 45       # cable plug in a bulkhead socket: assumed, no size published (docs/build-checkpoints.md)

# ── Pinhole wall face (Y = 0, shadow-free) ────────────────────────────────────
EP_X       = 1829    # electrical panel/column left edge X (mm). The column right edge (EP_X + EP_COL_W = 2229)
                     # sits inside the widened walkway band (WALKWAY_NEAR_WIDE_X_L–X_R); the BV-05 handle swing (X2252) is the
                     # next thing to the right, so the column can't grow past ~+20 more. Clears the pinhole (X2399).
                     # The transport-stay anchor follows: `wall_anchors()` clamps its right edge
                     # to ≤ EP_X−15 (X≤1814) so it stays clear of the column. [walkway-punchout fit]
EP_W       = 400     # electrical panel width (mm) — the column, = EP_COL_W (asserted below)
EP_H_LO    = 1150    # IP65 enclosure / fuse-busbar zone bottom Z (mm) — REACH RE-LAY: dropped from 1500
                     # so the Blue Sea 5026 fuse block sits at chest height (serviceable, no stool). The
                     # disconnect cluster is below (EP_DISC_Z), the MPPT above (to EP_H_HI). [was 1500/1650/900]
EP_H_HI    = 1560    # electrical panel top Z (mm) — REACH RE-LAY: MPPT top now no-stool reachable (was 2100)

BA_X       = EP_X + 6    # 1835 — battery stack left edge X (mm): against the EP column's left lip
# Battery bank: 2× Renogy RBT12100LFP-H Mini 100Ah (eng-specs/12V_20100Ah_20Self-Heating_20Mini_20Battery_20UM.pdf, p6/p20):
# 229 × 138 × 213mm (±0.5mm), 9.7kg, M8 posts on the TOP at diagonal corners. The two packs STACK at the left of the EP
# column, 138mm along X, 229mm deep from the wall: pack 1 on the floor pad, the optional pack 2 (standard build = 1) on an
# 18mm ply shelf with Renogy's 50mm clear over pack 1's posts. The inverter stands beside the stack.
BA_PACK_W, BA_PACK_KG = 138, 9.7   # one pack along X (mm) · mass (kg)
BA_W       = BA_PACK_W   # 138 — battery stack width along X (mm)
BA_H_LO    = 160     # battery stack bottom Z (mm) — pack 1 sits on a 20mm pad on the Z140 grate deck
BA_H_HI    = BA_H_LO + 213   # 373 — pack 1 top Z (mm)
BA_POST_CLR = 50     # clear space over a pack's posts (Renogy fitting drawing, 1.97in)
BA_SHELF_T = 18      # ply shelf carrying pack 2
BA_STACK_Z2  = BA_H_HI + BA_POST_CLR + BA_SHELF_T   # 441 — pack 2 bottom Z
BA_STACK_TOP = BA_STACK_Z2 + (BA_H_HI - BA_H_LO)    # 654 — battery stack top Z
BA_D       = 229     # battery pack depth (Yd, mm) — the pack's long side; its back stands on the EP backboard (EP_FACE_YD)
BA_FRONT_YD = EP_FACE_YD + BA_D   # 247 — pack front face
BA_TERM_INSET = (25, 28)   # M8 post center inset from the pack's short END (along BA_D) and from its long EDGE (along X) — scaled from the manual p6 drawing; + near the wall, − at the room end, diagonal
CABLE_CLIP_SP = 450   # max cable support spacing (mm) — ABYC E-11: conductors supported at least every 18in; every cable P-clip run uses this
CABLE_CLIP_STRAP = 4.0   # cable P-clip strap + cushion (mm): a clipped cable's center stands r + this off its backing
CABLE_CLIP_SHIM_MIN = 6.0   # a cable P-clip standing further than this off its backing gets a ply-offcut shim block (less: the cushioned strap takes it up)

# ── EP skinny-column layout (2026-07-06) — the EP is a tall NARROW column shifted left so it fits
# inside the cantilever-limited widened walkway (column right edge = cantilever X2069 + 100mm = X2169);
# the transport-stay anchor (X≤1814) follows it, the pinhole is at X2399. The packs stack at its foot, the inverter beside them.
EP_COL_W     = 400                         # EP column width (mm), 2026-12-11 widened 340 → 400 for working room (right edge X2229)
assert EP_W == EP_COL_W
EP_POST_Z    = 520                         # contactor bottom Z: over the inverter's terminals (Z416), right of the battery stack
CONTACTOR_X  = EP_X + 150                  # contactor left edge X
SHORE_CHG_W, SHORE_CHG_D, SHORE_CHG_H = 105, 60, 190   # Victron Blue Smart IP65 12/15 (eng-specs/Folder-A5-Blue-Smart-IP65-Charger-120V…pdf): 60 × 105 × 190mm
SHORE_CHG_X, SHORE_CHG_Z = EP_X + 6, BA_STACK_TOP + 14 + BA_POST_CLR   # over the stack, 50mm above pack 2's posts
assert EP_X + 6 <= BA_X and BA_X + BA_W < INVERTER_X and INVERTER_X + INVERTER_W <= EP_X + EP_COL_W - 6, "stack + inverter must sit between the EP side lips"
EP_DISC_Z    = 1080                        # fascia switch row Z — main · PV · Cct-E · pumps in start-up order, chest height
PV_DISC_Z    = EP_DISC_Z - 35               # PV array-disconnect mount Z (its body is centred at PV_DISC_Z + 35 = the row)
EP_CTRL_FACE_YD = EP_FACE_YD + 100         # 118 — EP access-panel (fascia) front face Yd: the E-stop + switches mount here (wired from behind)

# ── Solar array — 3× 200W mono on a 30° ground tilt frame (electrical 3D model) ──
# Ground-placed on the pinhole-wall exterior side (Yd<0), right edge held at SOLAR_ARRAY_X_R (clear of the pinhole
# sightline at X=2399) and running toward the door end. Renogy RSP200DC (24V-class, eng-specs/RSP200DC-G1_Datasheet.pdf):
# 1262 × 764 × 30mm, 10.6kg — portrait, 764 along X, 1262 up the tilt, each on a Renogy 50in tilt-mount kit + ground base.
# Consumed by generate_electrical_model.py.
SOLAR_PANEL_L  = 1262    # panel long dim (mm) — up the tilt
SOLAR_PANEL_W  = 764     # panel short dim (mm) — along X
SOLAR_PANEL_T  = 30      # panel thickness (mm)
SOLAR_N        = 3       # number of panels
SOLAR_PANEL_ISC = 6.85   # A, one panel (datasheet)
SOLAR_ARRAY_TXT = f"{SOLAR_N}×200W · 24V-class"
SOLAR_ARRAY_ISC_TXT = f"Isc {round(SOLAR_N * SOLAR_PANEL_ISC + 1e-6, 1)}A"
SOLAR_TILT_DEG = 30      # tilt from horizontal (facing away from the container)
SOLAR_GAP      = 30      # gap between panels along X (mm)
SOLAR_ARRAY_X_R = 2350   # array right edge X (mm) — held clear of the pinhole at X=2399
SOLAR_ARRAY_X  = SOLAR_ARRAY_X_R - (SOLAR_N * SOLAR_PANEL_W + (SOLAR_N - 1) * SOLAR_GAP)   # −2 — left edge, at the door end
SOLAR_ARRAY_YD = -900    # array near-edge stand-off from the pinhole wall (mm, exterior)
SOLAR_ARRAY_Z  = 0       # array base on the ground
# The six cables, a + and − pair per panel, go along the ground to the power panel's side of the cooler, then up the wall.
SOLAR_CABLE_X, SOLAR_CABLE_PITCH = 1640, 22   # first pair beside the cooler (56mm off it) · pair to pair
SOLAR_CABLE_TURN_YD, SOLAR_CABLE_WALL_YD = -400, -80   # they turn toward the wall in front of the cooler · their line up the wall
SOLAR_CABLE_CUT = (4.3, 3.6, 3.5)             # cut length (m) for panels 1, 2, 3: + and − alike
# Transport stowage: the 3 panels stand on their long edge on the near-walkway deck in front of the pinhole-wall filter
# skid, leaning against two timber REST RAILS fixed to the skid's ply backing (so the glass never touches the pipes), foam
# between panels, end chocks on the deck, straps round the rails + stack and down to the walkway cantilever arms.
SOLAR_STOW_X0      = 2950    # stack left edge X (mm) — clear of the transport swing (check_swing_sweep.py)
SOLAR_STOW_Z0      = 140     # stands on the near-walkway deck top (WALKWAY_H)
SOLAR_STOW_FOAM    = 6       # foam sheet between panels
SOLAR_REST_RAIL_Z  = (420, 780)   # rail centers — in the skid's clear band Z380–880 (pipes below, pumps/ACC-02 above)
SOLAR_REST_RAIL_T, SOLAR_REST_RAIL_H = 89, 38   # 2×4 timber ON EDGE, screwed straight to the ply: 89 deep (Yd) × 38 tall
SOLAR_REST_FACE_YD = 18 + SOLAR_REST_RAIL_T   # 107 — rail face on the 18mm skid ply (EQPANEL_T, defined later); 46mm proud of the deepest skid pipe clip (Yd61) below Z880
SOLAR_REST_RAIL_OVER = 50    # rail runs this far past each end of the stack
SOLAR_REST_LOW_X0  = 3225    # both rails start here — right of the vertical brown + tray-sump risers (X2960 / X3196) that run up the skid

# ── Main enclosure internals — shown in the electrical model's "Power Core" scene ──
# Placed within the EP volume (EP_X..EP_X+EP_W, Yd 0..ENCL_SHELL_D, EP_H_LO..EP_H_HI).
# Sizes only; positions computed in the builder. Consumed by generate_electrical_model.py.
ENCL_SHELL_D   = 165     # ghosted IP65 enclosure depth into the container (Yd, mm)
IP65_ENCL_W, IP65_ENCL_H, IP65_ENCL_D = 290, 190, 140   # Gratury stainless IP65 box 290×190×140mm (Amazon B08282SQPT), mounted wide
IP65_ENCL_X = 19                 # edge at the shelf-side lip, from EP_X: only the E-stop link and the fan switch cable pass between (13mm); its other edge, X2138, is clear of the light from the pinhole
IP65_ENCL_Z0 = EP_H_LO + 30      # 1180 — bottom: room over the fascia top (Z1145) for the floor glands
IP65_WASHER_N = 3                # M6 × Ø18 washers behind each corner of the box
IP65_WASHER_OD = 18
IP65_WASHER_T = 1.6              # filter-washer, nominal (1.4–1.8mm)
IP65_ENCL_YD = EP_FACE_YD + IP65_WASHER_N * IP65_WASHER_T   # 22.8 — back face, on the washers
IP65_SCREW_DROP = 14             # the upper screw behind the (+) busbar sits this much lower: clear of the tip of the busbar's upper screw
IP65_SCREWS = tuple((EP_X + IP65_ENCL_X + x, IP65_ENCL_Z0 + z) for x in (20, IP65_ENCL_W - 20) for z in (20, IP65_ENCL_H - 20 - (IP65_SCREW_DROP if x > 20 else 0)))   # the box's 4 M6 × 25 into tee-nuts in the backboard (hole pattern ASSUMED: drilled to suit)
# The box's removable internal back plate carries the fuse block and both busbars; nothing is screwed
# through the box wall. Plate size, thickness and standoff are ASSUMED (measure on arrival).
IP65_PLATE_YD = IP65_ENCL_YD + 13   # 35.8 — plate front face (Yd): the 5026 and the (−) busbar seat on it
IP65_PLATE_T = 2                 # plate thickness
IP65_PLATE_INSET = 5             # plate edge inset from the box's outer faces (X and Z)
# Ceiling-circuit wall riser: the circuits leave the 5026 as a ribbon behind the battery − cable, out through glands in
# the IP65 box top, back across the box top under the MPPT cross-member, and up a vertical 40×25 PVC trunk ON THE
# WALL (behind the MPPT) into the ceiling trunk — never a free span in the air.
EP_RISER_X = EP_X + 205                                  # vertical trunk centerline X (right of fuse F, left of the Cct E AC riser)
EP_RISER_W, EP_RISER_D = 25, 40                          # trunk X width × Yd depth (the ceiling trunk's 40×25 section)
EP_RISER_JOG_Z = 1412                                    # cables cross from their box-top glands (24mm tall) to the riser from this Z up, behind the MPPT cross-member
EP_RISER_Z1 = TOP_RAIL_Z0 - 40                           # 2288 — riser top, under the near top side rail: the cables leave its open top and bend forward under the rail into the ceiling trunk
# Ceiling cable trunk (40×25 PVC) on the NEAR top side rail's inner face: base against the rail (Yd30), 25 deep, 40 tall,
# fixed through its base into the closed tube with #12 drilling screws (no hole in the wall or roof sheet). It sits 5mm
# under the roof and 5mm over the film-plane top depth rails it crosses (TR U-rail top, FP_RAIL_ZC_TOP + FP_RAIL_WEB/2).
CEIL_TRUNK_YD0 = TOP_RAIL_NEAR_YD1                       # 30 — trunk base on the rail face
CEIL_TRUNK_YD1 = CEIL_TRUNK_YD0 + EP_RISER_W             # 55 — trunk lid (room) face
CEIL_TRUNK_Z1  = C_HGT - 5                               # 2383 — trunk top, 5mm under the roof
CEIL_TRUNK_Z0  = CEIL_TRUNK_Z1 - EP_RISER_D              # 2343 — trunk bottom
PUMP_CABLE_OD = 0.408 * 25.4                             # 10.4 — the pumps' 4-core 14 AWG round boat cable (awcwire B6W14T-4: 0.408in)
CEIL_TRUNK_SCREW_SP = 500                                # trunk-to-rail screw pitch (mm)
CEIL_TRUNK_SCREW_Z = TOP_RAIL_Z0 + CONTAINER_TOP_RAIL / 2   # 2358 — screw line, mid-height of the rail face
assert TOP_RAIL_Z0 <= CEIL_TRUNK_Z0 and CEIL_TRUNK_Z0 <= CEIL_TRUNK_SCREW_Z <= CEIL_TRUNK_Z1 <= C_HGT
assert CEIL_TRUNK_Z0 - (FP_RAIL_ZC_TOP + FP_RAIL_WEB / 2) >= 5    # clear of the TR top depth rail it crosses
LED_CH_W, LED_CH_H = 14.9, 6.86   # LED Profiles / Alberko 981ASL ceiling LED channel section (eng-specs/Spec_Sheet_981_Series_NEW_A.pdf)
MPPT_W, MPPT_D, MPPT_H          = 186, 71, 132   # Victron SmartSolar 100/50 MPPT, over its flange: the dimension drawing in the Victron manual §9.2.2
CABLE_8AWG_R = 0.22 * 25.4 / 2   # 2.79 — 8 AWG battery wire radius: McMaster 6948K891 / 6948K892, 0.22in OD (Cct-E inverter feed)
CABLE_2_0_BEND = 78              # tightest bend allowed in it, centerline (mm): 5 × its outside diameter
CABLE_2_0_R = 0.61 * 25.4 / 2    # 7.75 — 2/0 battery wire radius: McMaster 6948K851 / 6948K831, 0.61in OD (eng-specs)
ANL_BLK_L, ANL_BLK_W, ANL_BLK_H = 114.3, 38.1, 41.87   # Blue Sea 5005 ANL fuse block + cover: 4.500 × 1.500 × 1.649in (eng-specs/5005.jpg)
ANL_STUD_PITCH = 61.72          # 5005 stud centers, 5/16in-18 (M8) studs (eng-specs/5005.jpg)
ANL_HOLE_P, ANL_BASE_T = 98.43, 10.5   # its two #10 mounting holes · its base at them (scaled off the same picture)
ANL_WIRE_YD = 23                # its cables leave through the openings in its long sides, this far over its back (scaled from the side view)
# Battery-side fuse block, Blue Sea 5045 (maker's dimensioned drawing): 3.64 × 1.73 × 1.28in, 4 blade fuses. As drawn there the #10-32 feed
# stud is at the upper left and the 4 output screws along the lower edge; it stands on the board turned half round.
FUSE4_L, FUSE4_W, FUSE4_H = 92.5, 43.8, 32.5
FUSE4_BODY = (24.8, 81.4)       # the fuses' part of its length · below: scaled from the drawing
FUSE4_STUD_BOX = (2.5, 27.2)    # the feed stud's compartment, across the block from its upper edge
FUSE4_EAR_H, FUSE4_EAR_W = 12.4, 14   # its two mounting ears
FUSE4_HOLES, FUSE4_HOLE_IN = (20.6, 85.7), 27.5   # #8 mounting holes, 65.1mm apart
FUSE4_STUD, FUSE4_SCREW_X, FUSE4_SCREW_IN = (8.5, 10.7), (33, 46.2, 59.7, 73), 35.7   # feed stud · output screws, both from the upper left corner
FUSE4_STUD_YD, FUSE4_SCREW_YD = 10.6, 11.5        # cable centers over its back (bus 8.6mm, terminals 9.5mm)
FUSEBLK_W, FUSEBLK_D, FUSEBLK_H = 164, 39, 84    # Blue Sea 5026: 6.472×1.518×3.315" = 164(X)×39(Yd,proud)×84(Z), 12-circuit, flip cover + neg bus [datasheet]
# 5026 terminal layout, scaled from its dimensional drawing (eng-specs/5026.jpg), mounted long axis along X with the
# NEGATIVE-bus end at −X: offsets along the length are from that end, across the width from the TOP edge (mm).
FUSEBLK_SLOT_X = (69.6, 83.1, 96.5, 109.8, 123.1, 136.5)    # the 6 slot pairs (slots 1/2 … 11/12)
FUSEBLK_FUSE_IN = 26.5                                     # ATO fuse centers inset from the long edges
FUSEBLK_SCREW_IN = 8.1                                     # #8-32 output screws inset from the long edges (odd top, even bottom)
FUSEBLK_NEG_X = (28.6, 39.6, 50.8)                         # negative-bus #8-32 screw columns
FUSEBLK_NEG_Z = (8.1, 21.4, 62.1, 75.4)                    # … and rows (two groups of 6)
FUSEBLK_NEG_STUD = (11.1, FUSEBLK_H / 2)                   # negative stud
FUSEBLK_POS_STUD = (152.9, FUSEBLK_H / 2)                  # the one + stud
FUSEBLK_SLOT = {"A": 5, "B": 7, "D": 9, "F": 11, "C1": 6, "C2": 8}   # up circuits on the top edge, down circuits on the bottom; C1/C2 side by side so both drop straight onto the master switch. Cct E (40A) is NOT on the 5026 (30A/circuit max): its own 5005 ANL + 6006 branch off the (+) busbar
BUSBAR_L, BUSBAR_W, BUSBAR_H    = 155, 20, 31.75    # + / − distribution busbars — Blue Sea 2301 / 2307 base 154.94 × 31.75mm (eng-specs/2301.jpg, 2307.jpg)
BUSBAR_NEG_DX, BUSBAR_POS_DX = IP65_ENCL_X + 232, IP65_ENCL_X + 268   # both bars stand upright at the box's main-switch end: center X from EP_X
BUSBAR_DZ = 63                                     # their bottom end above EP_H_LO (Z1213): clear of the floor glands' nuts
BUSBAR_POS_SPACER = 20                             # the (+) bar stands on 20mm spacers, so the 2/0 main feed clears the fascia's back

BUSBAR_HOLE_PITCH = 133.35                         # the 2 mounting holes ("for #10 screws") c/c, both bars (eng-specs/2301.jpg, 2307.jpg)
BUSBAR_HOLE_INSET = (BUSBAR_L - BUSBAR_HOLE_PITCH) / 2   # 10.8 — hole center from each end
# Stud positions are scaled off the plan views (not dimensioned): 2301 at 2.39 px/mm puts both 1/4in studs 26mm in from the
# ends; the 2307 view is not to scale between its outline and its holes, so its 4 studs are scaled off the outline
# (24.8 / 59.2 / 93.5 / 129.7mm) → 35mm pitch, centered on the bar.
BUSBAR_POS_STUD_INSET = 26                         # (+) 2301: each 1/4in stud from its end
BUSBAR_NEG_STUD_PITCH = 35                         # (−) 2303: 4 × 1/4in studs, centered
BUSBAR_NEG_STUDS = tuple(BUSBAR_L / 2 + (k - 1.5) * BUSBAR_NEG_STUD_PITCH for k in range(4))   # 25, 60, 95, 130 from the −X end
# Mounting flange thickness and hole Ø are not dimensioned; the 2301 view scales Ø5.6 (#10 clearance). Flange ASSUMED.
BUSBAR_FLANGE_T = 6.4
BUSBAR_BODY_INSET = 18                             # raised stud body ends this far in from each end (scaled off 2301.jpg; the 2303 taken the same)
# Fixing: M5×0.8 pan head (ISO 7045, zinc) from the front through the flange + back plate, M5 washer + nylon-insert nut behind.
M5_PAN_HEAD_D, M5_PAN_HEAD_H = 9.5, 3.5
M5_WASHER_OD, M5_WASHER_T = 10, 1
M5_NYLOC_AF, M5_NYLOC_H = 8, 5
BUSBAR_STUD_PROUD = 14           # the 1/4in studs over the bar's face (ASSUMED: measure)
BUSBAR_POS_SPACER_D = 10         # round spacer, clear hole for M5
BUSBAR_SCREW_L_POS = 35         # (+) bar: flange 6.4 + spacer 20 + plate 2 + washer 1 + nyloc 5 = 34.4
BUSBAR_SCREW_L = 16             # (−) bar: flange 6.4 + plate 2 + washer 1 + nyloc 5 = 14.4 → 2 threads past the nut. A ×20 would stand 5.6mm past it
                                # and reach the box back (the plate sits ~10mm off it); use ×20 only if the flange measures over 6.5mm
# Blue Sea 6006 m-Series ON/OFF switch (main + PV disconnects), eng-specs/M_Switch_Knob.pdf + 6006_web_version.pdf:
M6006_FACE, M6006_BODY_D, M6006_KNOB_L = 74.93, 45.58, 38.76   # square face · body depth · knob proud of the body
M6006_HOLE_D = 67                # front-panel mounting: the round hole in the fascia (data sheet)
M6006_SCREW_P = 55.25            # its 4 corner screws, #10 × 1in, c/c both ways (data sheet)
M6006_FLANGE_T = 12              # front flange at the screw holes, ASSUMED (scaled): measure on delivery
M6006_REAR_D, M6006_STUD_YD = 24, 33   # its body behind the panel's face (scaled off the data sheet) · a cable's center on its studs, back from that face (ASSUMED: measure)
M6006_STUD_L = 40                 # its rear studs' length (scaled off the data sheet: measure)
M6006_STUD_DX = 22.7             # its 3/8in studs, each side of center
WS10_D, WS10_L, WS10_HEAD_D, WS10_HEAD_H = 4.83, 25.4, 9.5, 3   # #10 × 1in Phillips pan-head wood screw (head: no wider than this)
# EP fascia switch row (2026-12-11), one row in START-UP order read left → right facing the board (= −X): 1 main disconnect,
# 2 PV disconnect, 3 Cct-E (cooler) disconnect, 4 Cct-C master pump switch (Blue Sea 6010 dual-circuit — the same m-Series body);
# shut down 4 → 1. The E-stop sits alone below the row. Four 74.93mm bodies on whole mm: 2 to 4 at one pitch (≈20mm clear between
# bodies), the main one 13mm nearer to 2 (7mm clear), so that the 2/0 feed bends no tighter than CABLE_2_0_BEND on its way to the fuse box.
EP_SW_PITCH  = 95                                                  # switch center pitch
EP_MAIN_DX   = 329                                                 # 1 — main disconnect center X from EP_X
PV_DISC_DX   = 247                                                 # 2 — PV disconnect
PV_DISC_X    = EP_X + PV_DISC_DX
CCTE_DISC_DX = PV_DISC_DX - EP_SW_PITCH                            # 3 — Cct-E disconnect (152)
EP_ESTOP_DX  = PV_DISC_DX - 26                                     # interior E-stop, alone below the row (its trip line clear of the MRBF, its link clear of the AC line)
EP_ESTOP_Z   = EP_H_LO - 230                                       # interior E-stop center Z
M6006_DIAL_D, M6006_PADDLE_W = 50, 16                          # knob dial Ø + grip paddle width (scaled from the knob drawing)
DISCONNECT_D = M6006_FACE                                       # face size the 2D panel sheets draw
CONTACTOR_W, CONTACTOR_D, CONTACTOR_H = 95.25, 51.56, 138.94  # Blue Sea ML-RBS 7700 (eng-specs/7700_7702_7622_7623.jpg), studs down
MRBF_L, MRBF_W, MRBF_H = 60.9, 20.0, 44.5   # Blue Sea 5191 MRBF holder + 5187 200A fuse (eng-specs/5191.jpg, 5175-5190_Dimensions.jpg): length X · width Yd · stud height
MRBF_STUD_IN, MRBF_POST_IN = 14.5, 12.7      # its 3/8in stud from the raised end · its Ø9.5 post hole from the flat end
MRBF_TURN_DEG = 45                          # on the battery + post, turned this far toward the room: clears the battery shelf's two angles

# ── Plumbing-panel ply (both panels) + the corridor C1 endpoint ───────
# The corridor plumbing panel's boards (rear panel + pump shirt) are the CPANEL_* constants below
# (after the IBC frame); the pinhole-wall panel is PWP_PANEL_*.
EQPANEL_T       = 18      # plumbing-panel exterior ply thickness (mm) — rear panel, pump shirt, side boards, pinhole-wall backing

# IBC plumbing corridor dimensions (derived from IBC layout: Yd=30+1016=1046 to 1316)
CORRIDOR_YD_NEAR = 1046    # near IBC column far face Yd (mm) — BLUE_IBC_Y + IBC_D
CORRIDOR_YD_FAR  = 1316    # far IBC column near face Yd (mm) — IBC_FAR_Y
CORRIDOR_W       = CORRIDOR_YD_FAR - CORRIDOR_YD_NEAR  # = 270mm

# Panel Yd extent (spans full corridor, perpendicular to container walls)
EQPANEL_YD       = CORRIDOR_YD_NEAR     # = 1046 — near edge Yd
EQPANEL_YD_FAR   = CORRIDOR_YD_FAR      # reserved — = 1316, far edge Yd
EQPANEL_YD_SPAN  = CORRIDOR_W           # = 270mm — panel width in Yd

# Pump zone — near side of panel face (Yd=1046–1173)
# Pumps protrude from panel face toward open end (lower X).
PUMP_KG      = 2.18    # Shurflo 2088-554-144 net weight (kg) — datasheet 4.8 lb
ACC_KG       = 0.36    # SeaFlo SFAT-075-125-01 accumulator, empty (kg) — retailer item weight 360g
ACC_L        = 0.75    # accumulator water volume (L)
ACC_D        = 127     # SeaFlo SFAT-075-125-01 body Ø (mm) — 200×127×125 overall (component-dimension audit)
ACC_BODY_H   = 174     # body height to the head (mm)
ACC_CAP_H    = 26      # head / cap height (mm): body + cap = the 200mm overall
# Mounts on the pinhole-wall skid ply (it sits hard on the wall's inner flats, so nothing may stand proud of its back):
# each ply mounting / cradle block is glued and screwed from the ply's BACK face before the skid is hung — 2 × #8 × 2in
# flat-head wood screws, countersunk flush in the back face.  The accumulators are held by a worm-drive band clamp
# round the body, threaded through a slot in the cradle block (ACC-02) or the pump-shirt ply (ACC-01).
SKID_BLOCK_SCREW_L   = 2 * 25.4     # #8 × 2in flat-head wood screw (mm)
SKID_BLOCK_SCREW_D   = 0.164 * 25.4 # #8 shank (mm)
SKID_BLOCK_SCREW_IN  = 9            # screw center in from the block's top / bottom edge (mm)
SKID_BLOCK_SCREW_BITE = round(SKID_BLOCK_SCREW_L - EQPANEL_T, 1)   # 32.8 — thread in the block past the 18mm ply
SKID_BLOCK_SCREWS    = 2            # per block
assert SKID_BLOCK_SCREW_BITE >= 25, "skid block screws: >= 25mm bite in the block"
ACC_CRADLE_W, ACC_CRADLE_H = 64, 100   # ACC-02 cradle block footprint on the skid ply, X × Z (mm)
ACC_SLOT_H = 16                        # band-clamp slot height (the 1/2in band + ~1.5mm each side) in the cradle block and the pump shirt (mm)
ACC_CRADLE_SLOT_IN, ACC_CRADLE_SLOT_D = 8, 5   # cradle slot: ply left in front of it · its own depth, off the block's front face (mm)
HOSE_CLAMP_BAND_W, HOSE_CLAMP_BAND_T = 12.7, 0.8   # worm-drive band clamp, 1/2in band (mm)
PLY_RHO_KG_M3 = 600    # exterior plywood density (kg/m³)
PUMP_D       = 114     # pump protrusion from panel face in -X direction (mm) — real Shurflo 2088 height (4.5"); was 100
PUMP_YD_SPAN = 127     # pump width across the 1/2"-14 NPSM port tips (mm) — Shurflo 2088-554-144 datasheet 5.00in
PUMP_W       = PUMP_D               # = 100 — pump zone width in X for elevation views

# ── 12V DC house bus — electrical power ratings (single home; energy-budget imports these) ──
DC_BUS_V            = 12                                     # 12V DC house bus (pumps, lighting, cooler, battery)
PUMP_DRAW_A         = 5.2                                    # Shurflo 2088-554-144 peak current (A), at 30 PSI — datasheet "Typical Performance" (4.2A open … 5.2A peak)
PUMP_DRAW_W         = round(PUMP_DRAW_A * DC_BUS_V)          # = 62W — demand-pump draw, Circuit C, one pump at a time
FAN_RATED_A         = 4.20                                   # Orion OD172SAP-12HHB 12V DC fan (Fan A exhaust, Fan B intake): rated current — datasheet eng-specs/OD172SAP.pdf
FAN_RATED_W         = 50.4                                   # datasheet input power (W) each — 2-lead fan, no speed control: on = full speed
FAN_CFM             = 290                                    # datasheet free-air flow
FAN_DBA             = 56                                     # datasheet noise, one fan
FAN_SUPPLY_V        = 12.8                                   # each fan's converter is set to this, inside the fan's own range; the battery charges at up to 14.6V
FAN_V_MAX           = 13.2                                   # datasheet: the fan runs on 10–13.2V
FAN_CONV_EFF        = 0.87                                   # Victron Orion-Tr 12/12-9 datasheet efficiency
FAN_DRAW_W          = round(FAN_RATED_W / FAN_CONV_EFF, 1)   # = 57.9 — each fan's draw on the 12V bus, through its converter
SAFELIGHT_W_PER_FT  = 2.4                                    # SBL Even-Glow COB 12V red (STN-B-BRED-O12A-08F5M-12V) — cut sheet COB2-IP20-Color-5m: 2.4 W/ft, 201 mA/ft
SAFELIGHT_STRIP_M   = 5.0                                    # Circuit D: one 5m reel, all of it cut into the 3 ceiling runs
SAFELIGHT_W         = round(SAFELIGHT_W_PER_FT * SAFELIGHT_STRIP_M / 0.3048)   # = 39W (3.3A) — Circuit D safelight draw
BATTERY_AH_PER_PACK = 100                                    # LiFePO4 pack Ah (standard build = 1 pack; busbar provisioned for a 2nd parallel pack)
BATTERY_V           = DC_BUS_V                               # battery nominal = bus voltage
BATTERY_WH          = BATTERY_AH_PER_PACK * BATTERY_V        # = 1200 Wh usable per pack (LiFePO4 ~100% usable)
PUMP_YD      = CORRIDOR_YD_NEAR  # pump zone near edge Yd (mm) — near side of corridor
# P-01 (Blue supply), P-02 (Brown recycle), P-04 (Tray drain) on equipment panel.
# P-03 (waste evacuation) on X4 drain run in IBC plumbing corridor.
# ACC-01 accumulator mounted adjacent to P-01 on panel.

# ── Chemistry prep shelf — WALL-HINGED FOLD-DOWN (rev13) ──────────────────────
# Mixing-only shelf (cyanotype chemistry, BEFORE exposure), so it need not be
# permanently deployed.  A PIANO HINGE along the BACK edge on the pinhole wall (Yd0)
# carries it: IN USE it folds DOWN to horizontal at work height (Z=SHELF_H), held
# level by a pair of STAYS from the wall above (they carry the shelf + chemistry
# load).  For TRANSPORT / during exposure it folds UP flat against the wall (top at
# SHELF_STOW_TOP_Z).  Because it is only deployed while mixing (film plane parked),
# it is FULLY DECOUPLED from the film-plane swing — retiring the old ceiling-hung
# shelf and its swing/optics constraints.  Located in the WIDENED near walkway,
# LEFT of the battery bank (BA_X=1810); the evap cooler (stow top Z950) slides under
# the deployed shelf (underside Z1057).
SHELF_X_L      = 1180    # shelf left edge X (mm) — widened walkway, left of the batteries
SHELF_X_R      = 1780    # shelf right edge X (mm)
SHELF_W        = 600     # shelf width along X (mm)
SHELF_BACKING_T = 5 / 16 * 25.4  # 7.94 — the hinge's welded backing plate and the chains' anchor bar, tapped M8
SHELF_CLEAT_T  = 1 / 4 * 25.4    # 6.35 — hinge wall cleat
SHELF_WELD_LEG = 3        # plate-to-wall fillets, top and bottom edges only (mm); the wall sheet is CONTAINER_WALL_SHEET_T thick
SHELF_WELD_HINGE_L = 40   # backing plate and anchor bar: length on each wall flat they cross (mm)
SHELF_ANCHOR_L, SHELF_ANCHOR_H = 620, 80   # the chains' anchor bar: one bar across both eyes, which stand over hollows, welded on the flats between them (mm)
SHELF_LATCH_X, SHELF_LATCH_Z = 1410, 1322   # transport latch (4955N11), its axis: over a hollow, between the anchor bar's two welds (mm)
SHELF_LATCH_ANGLE = (2.5 * 25.4, 3 / 16 * 25.4, 60)   # its bracket, a piece of steel angle: leg, thickness, length along the wall (mm)
SHELF_LATCH_ANGLE_Z0 = 1310   # lower edge of the hanging leg (mm)
SHELF_LATCH_HOLE_CLR = 0.2    # latch body to its mounting hole, across (mm)
SHELF_LATCH_PAD = (30, 19, 1.5)   # felt under the board where the cam lands: along the wall × tape width × thickness (mm)
SHELF_LATCH_PAD_IN = 2        # pad's edge in from the front lip's face (mm)
SHELF_LATCH_PULL = 300        # N, assumed: somebody pulling at the folded board
SHELF_EYE_IN = (30, 20)   # corner eye bolts from the board's side and front edges; the wall eyes stand above them (mm)
SHELF_FLATS_X = tuple(x for x in (CONTAINER_FLAT_X + n * CONTAINER_CORR_PITCH for n in range(-6, 7))
                      if SHELF_X_L <= x - SHELF_WELD_HINGE_L / 2 and x + SHELF_WELD_HINGE_L / 2 <= SHELF_X_R)   # 1330, 1608
assert len(SHELF_FLATS_X) >= 2 and SHELF_WELD_HINGE_L <= CONTAINER_CORR_CREST
SHELF_HINGE_BARREL = 0.400 * 25.4   # 10.16 — piano-hinge knuckle Ø (14835A33 datasheet)
SHELF_YD_NEAR  = round(SHELF_BACKING_T + SHELF_CLEAT_T + SHELF_HINGE_BARREL / 2, 2)   # 19.37 — back edge = the hinge pin line, off the wall by the plate, the cleat and half the knuckle
SHELF_DEPTH    = 225     # shelf depth in Yd (deployed projection) — reduced 300→225 for more walk-around clearance at the chem shelf 
SHELF_YD_FAR   = round(SHELF_YD_NEAR + SHELF_DEPTH, 2)   # 244.37 — front edge when deployed
SHELF_H        = 1075    # deployed work-surface (board top) height AFF (mm) — 935mm above the Z140 walkway deck; ~36.8in, just over the 36in US counter standard
SHELF_STAY_RISE = 280    # chain wall-anchor height above the hinge line (mm): the folded board ends below it — chemistry-prep-shelves §3.2
SHELF_T        = 18      # shelf board thickness (mm) — 18mm ply, ply-primary (steel frame removed 2026-09-07, chem-shelf-blueprint-spec.md)
SHELF_LIP_T    = 3 / 16 * 25.4   # 4.76 — spill-lip HDPE strip thickness (offcut of the 3/16in ll-hdpe-housing sheet)
SHELF_LIP_H    = 15      # spill-lip height above the board top (mm)
SHELF_HINGE_LEAF = 38.1  # piano-hinge leaf, pin line to edge (McMaster 14835A33, 1½in) — the back lip butts it
# Spill lip: the front + both end lips are SHELF_LIP_T strips on the board's EDGE faces (underside flush, SHELF_LIP_H proud),
# fixed sideways into the ply edge; the back lip can't go on an edge (it butts the hinge leaf), so it is ½in HDPE standing
# on the board top, screwed up through the ply. HDPE takes no glue — the screws hold; a Sikaflex-1a bead under the back
# lip seals it.
SHELF_LIP_EDGE_H    = SHELF_T + SHELF_LIP_H   # 33 — edge-lip strip height (mm)
SHELF_BACK_LIP_T    = 1 / 2 * 25.4            # 12.7 — back lip (offcut of the ½in tray-gutter-shim HDPE sheet)
SHELF_LIP_SCREW_PITCH = 150                   # lip screws, max pitch (mm)
SHELF_LIP_SCREW_END = 25                      # first/last lip screw in from each lip end, end lips and back lip (mm)
SHELF_FRONT_LIP_SCREW_END = 55                # the same on the front lip: ~20mm to the side of the corner eye bolts' tee-nuts
SHELF_EDGE_LIP_SCREW_L = 5 / 8 * 25.4         # 15.9 — #6 × 5/8in rounded head (91070A252), sideways through the strip into the ply edge
SHELF_EDGE_LIP_BITE = round(SHELF_EDGE_LIP_SCREW_L - SHELF_LIP_T, 1)   # 11.1 — thread in the ply edge (mm)
SHELF_BACK_LIP_SCREW_L = 1.25 * 25.4          # 31.75 — #8 × 1-1/4in flat head (90031A201), up through the ply into the back lip
SHELF_BACK_LIP_BITE = round(SHELF_BACK_LIP_SCREW_L - SHELF_T, 2)       # 13.75 — thread in the back lip (mm)
assert SHELF_EDGE_LIP_BITE >= 3 * 0.138 * 25.4, "edge-lip screws: ≥3d of #6 thread in the ply edge"
assert 10 <= SHELF_BACK_LIP_BITE <= SHELF_LIP_H - 1, "back-lip screws: ≥10mm in the lip, tip ≥1mm below its top"
def lip_screw_xs(a, b, end=SHELF_LIP_SCREW_END):
    """Lip screw stations along a lip from a to b: `end` in from each end, evenly, no wider than SHELF_LIP_SCREW_PITCH."""
    n = math.ceil((b - a - 2 * end) / SHELF_LIP_SCREW_PITCH) + 1
    return [a + end + k * (b - a - 2 * end) / (n - 1) for k in range(n)]
SHELF_FRONT_LIP_L = SHELF_W + 2 * SHELF_LIP_T              # 609.5 — front strip laps the end strips' ends (mm)
SHELF_END_LIP_L   = SHELF_DEPTH - SHELF_HINGE_LEAF         # 186.9 — end strips run from the back lip to the front edge (mm)
SHELF_EDGE_LIP_SCREW_N = len(lip_screw_xs(0, SHELF_FRONT_LIP_L, SHELF_FRONT_LIP_SCREW_END)) + 2 * len(lip_screw_xs(0, SHELF_END_LIP_L))   # 9
SHELF_BACK_LIP_SCREW_N = len(lip_screw_xs(0, SHELF_W))              # 5
SHELF_EYE_CUT_BOARD = SHELF_T    # 18 — corner eye bolts (4843T13, 32mm thread as bought): cut flush with the board's underside
SHELF_EYE_CUT_WALL = 7           # wall eye bolts: cut so the tip stays inside the tapped backing plate
assert 0.8 * 8 <= SHELF_EYE_CUT_WALL < SHELF_BACKING_T, "wall eye bolts: ≥0.8d of thread, tip inside the plate"
SHELF_FOLD_YD = round(SHELF_YD_NEAR + SHELF_HINGE_BARREL / 2 + SHELF_T, 1)   # 42.5 — folded up, the board's outer face off the wall
SHELF_STAY_N   = 2       # support stays (wall-above to front corners; carry the load)
SHELF_STOW_TOP_Z = SHELF_H + SHELF_DEPTH  # 1300 — folded-up (transport) top; the tap top aligns here

# Ceiling pull-cord (light switches D/G) bottom Z — the cords hang in the chem-shelf
# footprint (X1180–1780), so they end ABOVE the deployed shelf top (SHELF_H + 15 lip)
# with clearance instead of dropping through it. Shared by the overview 3D model + the
# 2D pinhole-wall elevation + electrical Sheet 3 so the cord length stays in sync.
PULL_CORD_BOTTOM_Z = SHELF_H + 105   # 1180 — pull-cord bottom Z (clears the shelf)
PULL_SW_X  = (1070, 1150)  # ceiling pull-cord switches D / F, X of each switch body's left edge — the 3D model and every 2D sheet read this;
                           # left of the cooler's light-trap box (X≥1185), clear of the 56° transport swing
                           # (which passes within ~60–80mm of the wall at the ceiling left of X~900 — check_swing_sweep.py)
PULL_SW_YD = 95           # cord Yd − 20: each switch box is centered on its cord, ears along Yd, the inner ear 18mm clear of the ceiling trunk lid (CEIL_TRUNK_YD1)
# D + F lighting are RELAY-switched: each pull switch (McMaster 6969N11) only carries a relay coil (~0.155A), the relay
# carries the circuit. Each switch sits in its own McMaster 6515N11 box (the master switch's enclosure, MSW_BOX_*)
# on 2 CD-welded M4 studs on a roof flat (one per ear), cover down, the chain through a hole drilled in the cover.
# The 2 relays (McMaster 9672K112, 40A SPST-NO, tab mount, on 8228K14 wire-lead sockets — eng-specs/) are screwed to the MPPT cross-member's front face
# beside the MPPT, sockets down, each by its one tab.
CORD_GRIP_D, CORD_GRIP_L = 19, 21.1                     # McMaster 69915K47 PG-7 cord grip: hex across corners · length proud of the wall (eng-specs/)
SWITCH_LOOP_CABLE_OD = 5.0                               # Syston 5703-50WH 18/4 CMP loop cable OD (Zoro listing); the D → F jumper is cut from the same roll
RELAY_MOD_W, RELAY_MOD_D, RELAY_MOD_H = 77, 36, 49      # 2× 9672K112 in 8228K14 sockets side by side (socket 1.41×1.30in, relay+socket ~1.93in tall)
# 9672K112 mounting tab (datasheet): 0.47in wide, Ø0.23in hole, 0.79in past the body end opposite the pins, flush with one
# side face. The 8228K14 socket (1.30 × 1.41in) is larger than the 1.02in body, so with the socket on the board the tab
# face stands ~(1.41 − 1.02)/2in = 5mm off it: a packer of M5 washers fills that gap (measure the real offset).
RELAY_TAB_W, RELAY_TAB_HOLE_D, RELAY_TAB_L = 11.9, 5.8, 20.1
RELAY_TAB_HOLE_IN = 6.6                                 # hole center from the tab tip (scaled off the datasheet front view)
RELAY_TAB_T = 1                                         # ASSUMED (not dimensioned)
RELAY_PACKER_N = 5                                      # M5 washers under each tab (M5_WASHER_T each)
RELAY_CX = (19, 57)                                     # F, D relay centers from the block's −X end (their 30/87 pins straddle these)
RELAY_SCREW_L = 0.625 * 25.4                            # #6 × 5/8in rounded-head plywood screw
RELAY_SCREW_HEAD_D, RELAY_SCREW_HEAD_H = 0.270 * 25.4, 0.090 * 25.4   # 91070A252 datasheet
RELAY_SCREW_BITE = RELAY_SCREW_L - (1 + RELAY_PACKER_N) * M5_WASHER_T - RELAY_TAB_T   # 8.9 — into the 18mm cross-member
assert 8 <= RELAY_SCREW_BITE < 18, "relay tab screw: too little bite, or through the cross-member"
assert round(BUSBAR_SCREW_L - BUSBAR_FLANGE_T - IP65_PLATE_T - M5_WASHER_T - M5_NYLOC_H, 2) >= 2 * 0.8, "busbar screw: under 2 threads past the nyloc"
assert IP65_PLATE_YD + BUSBAR_FLANGE_T - BUSBAR_SCREW_L > IP65_ENCL_YD + 1, "busbar screw tail reaches the IP65 box back"
# 8002K-series IP68 toggles (drain S-05/S-03 = 8002K71/K43 SPST, master = 8002K77/K53 DPST — one envelope, McMaster drawing
# eng-specs/8002K43_Wet-Location Toggle Switch.pdf): body 0.62 × 1.12in, 1.16in behind the panel (screw terminals), 15/32in-32
# bushing 0.47in long (~0.35in proud of a 0.13in panel), toggle 0.68in × Ø0.24in. Max panel 0.13in (3.3mm).
TOGGLE_BUSH_D, TOGGLE_BUSH_L = 11.9, 9               # threaded bushing + nuts proud of the cover
TOGGLE_D, TOGGLE_L = 6.1, 17.3                       # toggle lever Ø × reach beyond the bushing
TOGGLE_BODY_W, TOGGLE_BODY_H, TOGGLE_BODY_D = 15.7, 28.4, 29.5   # body behind the panel (incl. terminal screws)
# Drain-pump switch boxes S-05 / S-03 (corridor near-upper board): McMaster 3831N13 IP68 polycarbonate box (McMaster drawing:
# 3.54 × 3.54in face, 3.56in deep) + toggle through the cover + 2 × 7310K53 M20 cord grips in the bottom face (drawing
# eng-specs/7310K53_Plastic Submersible Cord Grip.pdf: 25mm hex body, 1.457in overall incl. the inside locknut, ~1.10in outside).
DSW_BOX_W, DSW_BOX_H, DSW_BOX_D = 90, 90, 90.4       # box face width (X) × height (Z) × depth off the board (Yd)
DSW_GLAND_OD, DSW_GLAND_L = 25, 28                   # M20 cord grip body below the box (hex across flats × length outside)
DSW_GLAND_INSET = 22                                 # each gland's center this far in from the box's −X / +X edge
# Master pump switch (EP fascia, 4th in the switch row): McMaster 6515N11 IP67 polycarbonate box (drawing
# eng-specs/6515N11_Machine-Mount Submersible Enclosure.pdf: body 2.05 × 1.97in, 1.38in deep, 3.26in across the ears; inside
# 1.58 × 1.50 × 1.16in) turned ears UP/DOWN so it fits the 75mm gap. Inside depth = the toggle body depth, so the terminals
# reach the wiring through a window in the box back + fascia (C1/C2 feeds + the switched feed land behind the fascia).
MSW_DX = CCTE_DISC_DX - EP_SW_PITCH                    # 4 — master pump switch (Blue Sea 6010) center X from EP_X (57)
MSW_BOX_W, MSW_BOX_H, MSW_BOX_D = 50, 52, 35         # body width (X) × height (Z) × depth off the fascia (Yd)
MSW_BOX_EAR_SPAN, MSW_BOX_EAR_T = 83, 6              # ear-to-ear (Z) · ear plate thickness at the back (scaled from the 6515N11 side view)
MSW_BOX_ZC = EP_DISC_Z                               # master pump switch center Z — on the switch row
# Capacitor-discharge (CD) weld studs: every cable P-clip and pull-switch box on the bare wall or roof sheet sits on a stud
# welded to an inner flat (no hole through the sheet — light + water tight). ISO 13918 type PT, copper-flashed mild steel.
CD_STUD_M5_D, CD_STUD_M5_L = 5, 16                   # P-clip stud: clip tab (~1mm) + M5 serrated flange nut (5mm) + 4mm proud
CD_NUT_M5_FLANGE_D, CD_NUT_M5_H = 11.8, 5            # M5 serrated flange nut (ISO 4161): flange Ø × height
assert CD_STUD_M5_L >= 1.5 + CD_NUT_M5_H + 4         # through the trunk base (1.5mm PVC) or a clip tab, nut on, 4mm to spare
CD_STUD_M5_LONG_L = 40                               # the wall riser's two studs, on the bottom of a hollow of the wall
RISER_SLEEVE_OD, RISER_SLEEVE_ID = 15.9, 9.5         # the riser's sleeve over each of them, WALL_SLEEVE_L long: 5/8 × 3/8in acetal tube
assert CD_STUD_M5_LONG_L >= WALL_SLEEVE_L + 1.5 + CD_NUT_M5_H + 4 and RISER_SLEEVE_ID >= 7    # 4mm to spare past the nut · room for the stud's Ø6.5 flange
# A pipe clip's plywood block on the container's own wall: its first 18mm layer sits on one M5 stud, the nut sunk into it; the
# other layers are glued on over the nut.
CLIP_STUD_SEAT, CLIP_STUD_POCKET_D = 10, 16          # ply left under the nut · pocket Ø, for an 8mm socket
CLIP_STUD_HOLE_D = 5.5
assert CLIP_STUD_SEAT + CD_NUT_M5_H + 1 <= CD_STUD_M5_L <= EQPANEL_T, "clip block: the stud is short for its nut, or stands past the first layer"


def on_inner_flat(x, half):
    """Does a part reaching `half` to each side of x stand on one inner flat of a side wall?"""
    d = (x - CONTAINER_FLAT_X) % CONTAINER_CORR_PITCH
    return min(d, CONTAINER_CORR_PITCH - d) + half <= CONTAINER_CORR_VALLEY / 2


CD_STUD_M4_D, CD_STUD_M4_L = 4, 12                   # pull-switch box stud: the 6mm ear + washer + nut, 2mm proud
CD_STUD_M4_WASHER_D, CD_STUD_M4_WASHER_T = 9, 0.8    # M4 flat washer (ISO 7089)
CD_STUD_M4_NUT_AF, CD_STUD_M4_NUT_H = 7, 3.2         # M4 hex nut (ISO 4032)
assert MSW_BOX_EAR_T + CD_STUD_M4_WASHER_T + CD_STUD_M4_NUT_H < CD_STUD_M4_L

# ── Chemistry prep tap (pinhole wall, tees off blue supply line) ─────────────
TAP_X          = 1130    # tap X (mm) — relocated LEFT of the shelf (battery bank is to the right) [rev13; was 3729]
TAP_Z          = 1150    # spout outlet height AFF (mm) — ~75mm above the shelf; the riser tops at SHELF_STOW_TOP_Z
TAP_PIPE_OD    = 26.7    # branch pipe OD (mm) — 3/4" PVC Sch-40 (Charlotte / ASTM D1785)
TAP_WALL_T     = 3       # branch pipe wall thickness (mm) — reserved (spec; not yet drawn)


# ── Big Blue filter housings — physical dimensions (3× separate units) ──────
# Mounted on the PINHOLE-WALL panel (positions single-sourced in the PWP_* block below).
# Flow: IBC-3 → P-02 → F-01 → F-02 → F-03 → SV-01 → DV-01.

# Big Blue 4.5"×10" housings (physical dimensions — 3× separate units)
BB_OD          = 184     # housing outer diameter (mm) — real Big Blue 4.5x20 housing is Ø7.25"=184 (diameter is the same 10"↔20"; only length changes)
BB_H           = 594     # housing total height (mm) — head + sump bowl (4.5×20 Big Blue = 23⅜"; per component-dimension-audit); was 340 for the 10" housing.
BB_CAP_OD      = BB_OD + 6   # housing head/cap Ø (mm) — drawn 3mm proud of the sump all round
#   Heads are pinned under the near top side rail (Z2320), so the extra length hangs DOWN — the sump bottom drops to ~Z1726
#   (~1,596mm walkway headroom, shoulder height for the 1.75m operator). Doubles filter media / interval; revert to 340 if the head clearance becomes an operational issue.

# ── Pinhole Wall Plumbing Panel — wet-end filter loop positions (SINGLE SOURCE) ──────────────
# The pinhole-wall-mount refactor put the filter loop on the PINHOLE WALL (Yd≈0 side): the 3-stage
# Big Blue bank rides HIGH under the ceiling; P-02 sits to its left (low-X, furthest from the IBCs);
# SV-01 drops to waist.  These constants are the ONE home for those X/Z positions — consumed by
# generate_pinhole_water_panel.kit() (3D), generate_panel_layout (pinhole-panel 2D),
# generate_pinhole_wall_elevation (elevation) and generate_electrical_model (P-02 feed tap).
# (The FSKID_X/F1_Z/F2_Z/F3_Z block ABOVE is the OLD corridor layout — still consumed by the overview /
#  assembly-overview / electrical-diagram, which have NOT yet moved to the pinhole-wall design.)
PWP_FILTER_X1     = 3300                        # F-01 center X (mm)
PWP_FILTER_PITCH  = 338                         # F-01 -> F-02 -> F-03 center-to-center X spacing
PWP_FILTER_X2     = PWP_FILTER_X1 + PWP_FILTER_PITCH        # = 3638
PWP_FILTER_X3     = PWP_FILTER_X1 + 2 * PWP_FILTER_PITCH    # = 3976
PWP_FILTER_RAIL_CLR = 8                         # filter head top → near top side rail underside (the heads reach under the rail, Yd12–30)
PWP_FILTER_TOP_Z  = TOP_RAIL_Z0 - PWP_FILTER_RAIL_CLR      # = 2320 — filter head top, just under the near top side rail
PWP_FILTER_BOT_Z  = PWP_FILTER_TOP_Z - BB_H     # = 1726 — filter sump bottom
PWP_FILTER_HEAD_Z = PWP_FILTER_TOP_Z - 78       # = 2242 — head/sump split (cap height 78)
PWP_FILTER_CAP_Z  = PWP_FILTER_TOP_Z - 39       # = 2281 — in-line port centerline (cap_h/2)
FILTER_EAR_T      = 9                           # FM25W-KIT bracket ear (mm)
FILTER_STANDOFF_T = EQPANEL_T                   # 18 — one 18mm ply offcut behind each ear (mm); sets the sump-wrench gap only, not structural
FILTER_STANDOFF_H, FILTER_EAR_H = 55, 40        # standoff / ear heights (Z) at the head (mm) — nominal: the FM25W-KIT publishes no drawing
FILTER_BRACKET_W  = 200                         # standoff + ear span along X, centered on the housing (mm) — nominal, confirm at receipt
FILTER_WRENCH_GAP = FILTER_STANDOFF_T + FILTER_EAR_T + (BB_CAP_OD - BB_OD) / 2   # 30 — ply face → sump back: room for the Big Blue wrench (mm)
PWP_FILTER_YD     = EQPANEL_T + FILTER_STANDOFF_T + FILTER_EAR_T + BB_CAP_OD / 2   # = 140 — filter center Yd: ply face → 18mm standoff → 9mm ear → the head's back
PWP_P02_X         = PWP_FILTER_X1 - (BB_OD // 2 + 30) - 120  # = 3058 — P-02's old wall center; NOW the ACC-02 anchor (P-02 relocated to the corridor 2026-08-05)
PWP_P02_H         = 180                          # P-02 body height (matches cp.PVB_H)
PWP_P02_Z0        = PWP_FILTER_CAP_Z - (PWP_P02_H - 18)      # reserved — = 2119, P-02's old wall body bottom (P-02 relocated to the corridor 2026-08-05; kept as the vacated-spot reference)
PWP_SV01_X        = 4250                         # SV-01 pH sample tap X
PWP_WAIST_Z       = 1000                         # DV-01 reach height (waist); was also SV-01 before the skid reorg
PWP_SV01_Z        = 1610                          # SV-01 valve-center Z — raised beside F-3 in the 2026-08-04 skid reorg (was PWP_WAIST_Z)
# ── Filter-skid panel layout (2026-08-04 reorg) — single-sourced so the 2D panel diagrams match water.skp ──
PWP_PANEL_X0      = 2780                          # ply left edge (low X)
PWP_PANEL_X1      = 4520                          # ply right edge (high X, walkway side) — one straight edge, 3mm short of the BR combined corner plate (asserted below)
PWP_JOINT_X        = 3470         # butt joint between the wall backing's two halves: between the F-01 and F-02 standoffs, clear of every block and clip on the board
PWP_PANEL_Z0      = 200                           # ply bottom edge (Z AFF) — extended DOWN onto the near-walkway cantilever
#   wall-plate tops (Z200) so the low runs (tray-sump suction Z230, the corridor drops) clip to the ply, not the bare wall
PWP_PANEL_H       = TOP_RAIL_Z0 - PWP_PANEL_Z0    # 2128 — ply backing height (Z 200 → the near top side rail underside); full face, cut as 2 butt-jointed halves
PWP_SROW_Z0       = 1150                          # skid-row base Z (P-04·SV-02·DV-02 under the filters)
PWP_SV02_Z        = PWP_SROW_Z0 + 162             # 1312 — SV-02 valve-center Z (in-line ON the P-04→DV-02 row line; 60mm body, base 1282)
PWP_DV02_Z        = PWP_SROW_Z0 + 162             # 1312 — DV-02 valve-center Z (= P-04 OUT / row line)
PWP_ACC2_X        = 3857                          # ACC-02 (recycle-spray damper) center X — clears SV-02
PWP_ACC2_Z0       = 970                           # ACC-02 base Z — raised 50mm (2026-12-08) so the stowed solar panels (top Z904) clear it by 66mm

# Pump manifold pipe (1/2" PVC Sch-40)
# Sch40 PVC pipe OD by nominal size (Charlotte pressure dimensional catalog, eng-specs/charlotte-specs.pdf; ASTM D1785).
# Every pipe is drawn at its true OD (skill_plumbing_drawing rule 9).
PVC40_OD = {"1/2": 21.3, "3/4": 26.7, "1": 33.4}
PUMP_PIPE_OD   = PVC40_OD["1/2"]   # 1/2in water line OD (Sch40 PVC; the 1/2in IPS HDPE trunk shares it)
PUMP_PIPE_WALL = 3       # pipe wall thickness (mm)

# ���─ Right end zone — 4 IBCs in 2×2 stack (rev 5) ────────────────────────────
# Flush to the sealed end wall: X=4693–5893mm (Basco reference tote, 2026-11-26).
# Layout (view from pinhole wall):
#   TOP    Blue #1 (near)     Blue #2 (far)    ← gravity feeds spray bar
#   BOTTOM Brown   (near)     Waste   (far)    ← receives water by gravity
# Weight migrates top→bottom during session (stability improves).
IBC_W       = 1200   # IBC overall length along X (mm) — Basco 275-gal tote 47.24in (= Schütz MX 1000), includes cage
IBC_D       = 1000   # IBC overall depth along Yd (mm) — Basco 39.37in, includes cage
IBC_COL_X   = C_LEN - IBC_W   # = 4693mm — flush to the sealed end wall

# ── White work lighting (Circuit F) — 12V COB strips in ceiling channels ─────
# 2 N–S runs over the tray, parallel to the drum-side red safelights, + 2 E–W runs bracketing the
# 270mm plumbing corridor so the plumbing panel is lit from both sides. Each run sits on a 40mm lane.
WHITE_LED_LANE    = 40
SAFE_XS           = (500, 2250, 4150)                                  # Circuit D red safelight strips, X of each ceiling N–S run (100mm off the white tray lanes)
WHITE_LED_TRAY_X  = (600, 2350)                                       # tray-run lane left edge X
WHITE_LED_TRAY_YD = 100                                               # tray-run start Yd
WHITE_LED_TRAY_L  = C_WID - 2 * WHITE_LED_TRAY_YD                     # 2162 — tray-run length (Yd)
WHITE_LED_CORR_YD = (CORRIDOR_YD_NEAR - 20, CORRIDOR_YD_FAR - WHITE_LED_LANE)   # corridor-run lane near edge Yd
WHITE_LED_CORR_L  = C_LEN - IBC_COL_X - 43                            # 1157 — corridor-run length (X), clear of Fan A
WHITE_LED_RUN_M   = round((len(WHITE_LED_TRAY_X) * WHITE_LED_TRAY_L + len(WHITE_LED_CORR_YD) * WHITE_LED_CORR_L) / 1000, 2)   # 6.64 — lit length (m)
WHITE_LED_W_FT, WHITE_LED_LM_FT = 4.2, 426                            # HitLights L2712V-40D3-1630-U
WHITE_LIGHT_W     = round(WHITE_LED_RUN_M / 0.3048 * WHITE_LED_W_FT)  # 91 — Circuit F load (W)
WHITE_LIGHT_A     = round(WHITE_LIGHT_W / DC_BUS_V, 1)                # 7.6 — Circuit F current (A)
WHITE_LIGHT_LM    = int(round(WHITE_LED_RUN_M / 0.3048 * WHITE_LED_LM_FT, -2))   # 9,300 lm
WHITE_LIGHT_LUX   = int(round(WHITE_LIGHT_LM / (C_LEN * C_WID / 1e6) * 0.55 * 0.80, -1))  # maintained work-plane avg (CU 0.55 × LLF 0.80)
IBC_H_600   = 1010   # 640L IBC overall height (mm) — includes pallet base + cage + bottle
IBC_H_STK   = 2020   # 2× stacked height (mm)
DRING_3028T31_WLL_LB = 2000                                # McMaster 3028T31 weld-on D-ring 'weight capacity' (product page, checked 2026-12-20; the drawing gives none)
STRAP_WLL_LB = 3333                                        # 2" ratchet strap working load limit (Keeper 82827, lb)
STRAP_ASSY_WLL_LB = min(STRAP_WLL_LB, DRING_3028T31_WLL_LB)   # tie-down assembly WLL — the 2,000 lb D-ring governs (lb)
STRAP_ASSY_WLL_KG = round(STRAP_ASSY_WLL_LB * 0.45359237)  # = 1512 kg
# ibc-reconfig-v2 (2026-06): all four positions standardize on the 275-gal (≈1000 L)
# caged composite; a compatible 600 L tote does NOT exist, so "600 L"/"1000 L" are
# FILL LEVELS, not tote sizes. Reference tote (2026-11-26): Basco 275-gal UN-rated, 47.24×39.37×45.67in =
# 1200×1000×1160 mm (same envelope as the Schütz MX 1000; was the US 48×40×46in = 1219×1016×1168).
# The totes' own cage frames DIRECT-STACK cage-on-cage (friction pads under each tote) to IBC_H_STK_1000 under the
# 2388 mm ceiling (so the support frame is RESTRAINT-ONLY — no load-bearing deck between tiers).
# Layout is UNCHANGED from main: two Blue on top, Brown + Waste on the bottom.
IBC_H_1000  = 1160   # 275-gal (≈1000 L) caged tote overall height (mm) — Basco 45.67in (Schütz MX 1000: 1160)
# Rubber friction pads (parts.py ibcf-antislip-mat) under every tote interface — 2 on the container floor under the
# bottom totes + 2 on the bottom totes' cage tops under the top totes.
# The mat is ¼in SBR rubber sheet (McMaster 8634K14, 36in wide, sold by the foot) cut into 3 × 12in PADS, 3 under each
# long (X) pallet runner of a tote (both ends + the middle): only the pads touch, so the tote's whole weight bears on rubber
# and the friction credit is the same as a full mat (decided 2026-12-19; replaces ¾in full-length strips, which lifted the
# stack 38mm and put the top-tote cap pipes into the ceiling).
IBC_MAT_T         = 6.35    # ¼in SBR (mm)
IBC_MAT_STRIP_W   = 76.2    # pad width across the runner (Yd) — 3in (mm)
IBC_MAT_STRIP_L   = 304.8   # pad length along the runner (X) — 12in (mm)
IBC_MAT_PADS_PER_RUNNER = 3
IBC_MAT_PAD_XS    = (0.0, (IBC_W - IBC_MAT_STRIP_L) / 2, IBC_W - IBC_MAT_STRIP_L)   # pad X offsets from the tote front
IBC_MAT_N_STRIPS  = IBC_MAT_PADS_PER_RUNNER * 2 * 4   # 24 pads: 3 per runner × 2 runners × 4 tote interfaces
IBC_MAT_RHO       = 1500    # SBR rubber density (kg/m³) — ~1.5 g/cm³
IBC_Z0_BOT     = IBC_MAT_T                              # 6.35 — bottom-tote base Z (on its floor pads)
IBC_Z0_TOP     = IBC_Z0_BOT + IBC_H_1000 + IBC_MAT_T    # 1172.7 — top-tote base Z (on the pads over the bottom tote's cage top)
IBC_H_STK_1000 = IBC_Z0_TOP + IBC_H_1000                # 2332.7 — stack top: 2 totes + 2 pad layers
IBC_CEILING_CLEARANCE_MM = C_HGT - IBC_H_STK_1000   # = 55.3mm — direct-stack ceiling headroom (injected via facts.yml ibc_ceiling_clearance_mm)
IBC_FRAME_TOP_Z = 2 * IBC_H_1000 - 40                   # 2280 — restraint-frame top (upright top); frame-bound, it stays put under the mats
IBC_BOX_DEPTH = 450                                     # deep-box frame depth in X, front-upright face → rear-panel plane (≈⅓ tote depth)

# IBC cage/pallet anatomy (Basco 275-gal reference tote; sub-dimensions PLACEHOLDERS until a purchased tote is measured)
# Three parts: steel/plastic pallet base, HDPE blow-molded bottle, galvanized wire cage.
IBC_PALLET_H    = 150    # pallet base height including feet/runners (mm) — PLACEHOLDER, worst case (Basco doesn't state it)
IBC_CAGE_TUBE_D = 25     # cage corner upright tube OD (mm)
IBC_CAGE_RAIL_W = 25     # cage top rail tube OD (mm)
IBC_CAGE_INSET  = 15     # cage tube center inset from pallet edge (mm)
IBC_BOTTLE_L    = 1162   # inner bottle length along X (mm) — Basco replacement bottle 45.75in
IBC_BOTTLE_W    = 965    # inner bottle width along Yd (mm) — Basco 38in
IBC_BOTTLE_INSET_X = (IBC_W - IBC_BOTTLE_L) / 2   # 19 — bottle wall inset from the pallet edge along X (mm)
IBC_BOTTLE_INSET_Y = (IBC_D - IBC_BOTTLE_W) / 2   # 17.5 — along Yd (mm)
IBC_VALVE_Z     = 140    # DN50 outlet valve CL above the floor (mm) — Schütz MX 1000, both pallet types (confirmed 2026-11-25)
IBC_OUTLET_RECESS_W = 240  # D-shaped outlet recess in the walkway (-X) face: width (mm) — PLACEHOLDER, pending a Schütz MX 1000 drawing
IBC_OUTLET_RECESS_Z0 = 50  # recess flat bottom above the tote base (mm) — PLACEHOLDER
IBC_OUTLET_RECESS_H = 250  # recess height, flat bottom to the top of the round (mm) — PLACEHOLDER
IBC_OUTLET_FIT_D   = 90    # DN50 outlet valve/fitting body Ø (mm) — PLACEHOLDER
IBC_OUTLET_RECESS_DEPTH = 60  # recess depth into the bottle (mm) — PLACEHOLDER; the fitting stays inside the cage/pallet face
IBC_OUTLET_ADAPTER_L     = 51  # Uline H-12034 outlet adapter overall length (mm) — ~2in, estimated (Uline lists no dims)
IBC_OUTLET_ADAPTER_NUT_D = 75  # its 2in coarse-thread female coupling Ø (mm) — estimated
IBC_OUTLET_ADAPTER_NUT_L = 25  # coupling length along the outlet axis (mm) — estimated
IBC_OUTLET_ADAPTER_GHT_D = 27  # 3/4in male garden-hose thread OD (mm) — GHT 1.0625in major Ø
# Top cap — Cary 26WA34 6in fill cap with two 2in NPT ports (6in dia × 2in high per Cary). The cap sits ON the bottle's
# top surface, below the cage top rail (product photo, 2026-11-26). Position and the bottle-top height are PLACEHOLDERS
# until a tote is measured: cap centered on the tote top; bottle top = cage top − rail − cap − a small gap.
IBC_CAP_D        = 152   # cap OD (mm) — 6in
IBC_CAP_H        = 51    # cap height (mm) — 2in
IBC_CAP_RAIL_GAP = 4     # cap top → underside of the cage top rail (mm) — PLACEHOLDER
IBC_BOTTLE_TOP_Z = IBC_H_1000 - IBC_CAGE_RAIL_W - IBC_CAP_H - IBC_CAP_RAIL_GAP   # 1080 — bottle top surface above the tote base (mm)
IBC_CAP_TOP_Z    = IBC_BOTTLE_TOP_Z + IBC_CAP_H   # 1131 — cap top above the tote base (mm)
IBC_CAP_PORT_D   = 60    # 2in NPT port plug head OD (mm) — PLACEHOLDER
IBC_CAP_PORT_OFF = 38    # each port's offset from the cap center, along Yd (mm) — PLACEHOLDER
IBC_CAP_VENT_H   = 14    # manual-vent plug (Cary 26WA41) head height above the cap (mm) — PLACEHOLDER
IBC_DOSE_HOLE_D = 12.7  # 1/2in drilled citric-acid dosing hole in the IBC-3 bottle top (mm) — imperial drill; a 9277K33 rubber stopper closes it
IBC_DOSE_PLUG_D_TOP = 16.7  # 9277K33 tapered plug, large end Ø0.656in (McMaster drawing; small end Ø0.5in = the hole)
IBC_DOSE_PLUG_L     = 25.4  # 9277K33 plug length 1.000in — seated small end in the hole, it stands proud of the bottle top
# McMaster 4596K437 — 2in MNPT × 1/2in FNPT Sch80 PVC reducing bushing in each tote-cap port (eng-specs/4596K437...pdf):
# octagon head 2.430in across flats, 0.370in thick (proud of the port), 1.400in overall.
BUSH_4596K437 = {"AF": 61.7, "HEAD_T": 9.4, "L": 35.6}
# SMC PVC250-8F8F-B — 1/2in PVC two-way ball valve, FNPT x FNPT (eng-specs/PVC250-8F8F-B.pdf, inches -> mm). BV-01..BV-07.
# Held by the riser P-clips either side (no panel bracket). Labeled: length 2.63; center block (with the body's assembly
# lugs) 1.63 wide x 1.65 tall, 0.88 of it above the centerline, 0.88 long; handle reach 2.62 from the stem axis, handle
# top 1.39 above the centerline. Scaled from the 0.70-scale drawing (not dimensioned): hub Ø, handle section.
BV_SMC250 = {"L": 66.7, "D_BODY": 34.0, "BLK_L": 22.4, "BLK_W": 41.4, "BLK_UP": 22.4, "BLK_DN": 19.6,
             "H_TOP": 35.3, "REACH": 66.6, "HT": 6.4, "HW": 12.7}
# SMC Series 639 — 1/2in panel-mount 3-way ball valve, FNPT x3 (eng-specs/PVC639-8F8F8F-B_RED_HDL.pdf). 3W-DV-01,
# 3W-DV-02, BV-05. Labeled: side port to side port 3.31, inlet end to the stem axis 1.97, handle reach 2.06 from the
# stem axis, handle top 1.51 above the centerline. Scaled from the 0.484-scale drawing: hub Ø, body block, handle section.
DV_SMC639 = {"RUN_L": 84.0, "BR_L": 50.0, "HUB_D": 32.6, "BODY": 42.0, "H_TOP": 38.5, "REACH": 52.3, "HT": 8.5, "HW": 12.0}
# SMC Series 685 — 1/2in poppet check valve, FNPT x FNPT (eng-specs/PVDFCHK685-8F8F-B_0_33LB.pdf). CV-2, CV-3.
# Labeled: length 2.52, body Ø1.44, 1.12 hex ends (across flats; drawn as round across corners), body 0.84 long
# starting 0.99 from the inlet end.
CV_SMC685 = {"L": 64.0, "D": 36.6, "D_HEX": 32.8, "BODY_L": 21.3, "BODY_OFF": 25.1}
# Sch40 socket depth (min), Charlotte tapered-socket table (ASTM D2466).
PVC40_SOCK = {"1/2": 17.5, "3/4": 18.3, "1": 22.2}
# 1in Sch40 S x S x S tee (Charlotte 401-010): L 3-1/8in overall (run half 39.7), H 1-9/16in center to branch end.
TEE40_1IN = {"HALF": 39.7, "H": 39.7}
# 1/2in Sch40 S x S x S tee (Charlotte 401-005): L 2-1/2in overall (run half 31.75), H 1-1/4in center to branch end.
# Socket OD as the ½in adapter's (MA_4880K61, 1.08in): Charlotte prints none; body between the sockets ESTIMATED.
TEE40_HALF = {"HALF": 31.75, "H": 31.75, "D_SOCK": 27.4, "D_BODY": 25.4}
# Sch40 90° socket elbow, intersection of center lines to socket bottom (Charlotte G: 1/2in 406-005 1/2in, 1in 406-010 11/16in).
PVC40_EL90_G = {"1/2": 12.7, "1": 17.5}
# ... and center to hub end (Charlotte H: 1/2in 406-005 1-1/4in, 1in 406-010 1-19/32in): sets how close a fitting can sit to it.
PVC40_EL90_H = {"1/2": 31.8, "1": 40.5}
PVC40_EL90_PAIR = math.ceil(2 * PVC40_EL90_H["1/2"])      # 64 — least distance between two 1/2in elbows' corners: their hubs just meet (mm)
# McMaster vibration-damping loop clamps, 304 SS + EPDM cushion (eng-specs/3225T27, 3225T34, 3225T251 ...pdf). Labeled:
# ID, loop outside height H (the loop wall = (H - ID) / 2), overall length L, band width W, band thickness T, mounting hole
# Ø and its distance from the loop center. 3225T27 = 1/2in pipe, 3225T251 = 3/4in pipe, 3225T34 = 1in pipe + the 1in hose.
LC_3225T27 = {"ID": 22.2, "H": 28.9, "L": 43.1, "W": 12.7, "T": 0.8, "HOLE": 6.8, "HOLE_C": 22.2}
SB_CLIP_SCREW_EDGE_MIN = 19   # pump-run support board: P-clip screw hole center to the nearest ply edge, slit or window (~3 × the 6.8mm hole)
# McMaster 90295A218 nylon flat washer for 1/4in screw: ID 0.281in, OD 0.375in, 0.051-0.080in thick (25-pack).
# Spaces a loop-clamp tab off its backing where the gap is too thin for a ply block (1 or 2 per clip).
WASHER_90295A218 = {"ID": 7.14, "OD": 9.53, "T_MIN": 1.30, "T_MAX": 2.03}
# Spears CLIC-005 (CLIC TOP) pipe clip for 1/2in IPS pipe, PA12 nylon: one piece, snaps shut round the pipe, opened at its catch with a screwdriver. The maker's
# table (Pipe & Hangers Technical, page 6): foot A × D, foot to pipe center B, height C, ring width E, floor under the screw's head F, and the working
# load N (56.2 lbf at 73°F, their safety factor of about 3 in it). Its own fittings pass a 1/4in rod through the foot; the slot has no size given.
SNAP_CLIP = {"A": 25.4, "B": 25.4, "C": 39.7, "D": 19.8, "E": 16.7, "F": 7.9, "ROD": 6.35, "LOAD_N": 250}
LC_3225T251 = {"ID": 28.6, "H": 36.2, "L": 53.0, "W": 15.9, "T": 1.3, "HOLE": 10.3, "HOLE_C": 28.6}
LC_3225T34 = {"ID": 31.75, "H": 38.9, "L": 54.4, "W": 12.7, "T": 1.0, "HOLE": 6.7, "HOLE_C": 28.6}
# Lifegard R441008 ½in FIT low-profile strainer (tray-pickup-strainer): its spigot pushes into a ½in slip socket. Lifegard
# publishes no drawing — ESTIMATED from the product photo (grille disc ≈1.8× the spigot); measure at receipt.
LG_R441008 = {"DISC_D": 45.0, "DISC_T": 6.0, "SPIGOT_OD": 21.3, "SPIGOT_L": 19.0}
PICKUP_STRAINER_GAP = 3.0   # strainer face (down) off the pressed well floor — water enters round the grille rim (mm)
COUPLING_HALF = {"L": 42.0, "D": 27.4, "SOCK_DEPTH": 19.6}   # ½in Sch40 S×S coupling (coupling-half): socket OD + depth as MA_4880K61, ESTIMATED length
# McMaster 4880K61 — 1/2in Sch40 PVC straight adapter, cement socket female x NPT male (eng-specs/4880K61...pdf). 3W-DV-01
# ports. Labeled: 1.573in long, socket OD 1.08in, socket depth 0.77in, hex 1.111in. Scaled: socket body 0.655in, hex 0.26in.
MA_4880K61 = {"L": 40.0, "SOCK_L": 16.6, "D_SOCK": 27.4, "HEX_T": 6.6, "D_HEX": 28.2, "D_THR": 21.3, "SOCK_DEPTH": 19.6,
              "THR_ENG": 13.6}
# The dip tubes (decision 125): the draw cap's bushing is tapped 1/2in NPT from below too, and the tube hangs from a 1/2in male adapter
# screwed up into it. Under each bushing's head 26.2mm of 2in thread; the two 1/2in threads leave 8.4mm between them.
CAP_NPT_D = 60.3                                              # 2in NPT, major Ø (ASME B1.20.1)
BUSH_BODY_L = BUSH_4596K437["L"] - BUSH_4596K437["HEAD_T"]
BUSH_TAP_L = MA_4880K61["THR_ENG"]
BUSH_TAP_DRILL = 23 / 32 * 25.4                               # 1/2in NPT tap drill, Ø18.3
BUSH_BETWEEN = BUSH_4596K437["L"] - 2 * BUSH_TAP_L
assert BUSH_BETWEEN > 5, "the two threads of a draw cap's bushing nearly meet"
DIP_ADAPTER_HANG = MA_4880K61["L"] - MA_4880K61["THR_ENG"]    # the adapter below the bushing's underside
# McMaster 4880K81 — 1/2in Sch40 PVC straight adapter, cement socket female x NPT female (eng-specs/4880K81...pdf). SV-02
# each side. Labeled: 1.534in long, OD 1.094in, NPT end 0.750in deep; the socket takes the rest (SOCK_DEPTH = L - THR_L).
# THR_ENG = 1/2in NPT hand-tight + wrench make-up (ASME B1.20.1).
FA_4880K81 = {"L": 39.0, "D": 27.8, "THR_L": 19.05, "SOCK_DEPTH": 19.9, "THR_ENG": 13.6}
# The hoses at every pump, tank, filter and tote cap (decision 128). Trident 163, 5/8in bore, clear PVC with a steel wire inside: outside Ø,
# least bend at the centerline and vacuum from its data sheet (tridentmarine.com 163-Specifications-Sheet.pdf).
HOSE_163 = {"ID": 15.9, "OD": 22.6, "BEND": 33.0}
# McMaster 48315K91 (1/2in NPT male) and 48315K98 (1/2in NPT female) × 5/8in hose barb (eng-specs/48315K91…, 48315K98…pdf). Labeled: 2.406in
# long, barb OD 0.65in, the female one's nut Ø1.188in. Scaled: hex and barb lengths.
BARB_K91 = {"L": 61.1, "HEX_T": 6.3, "D_HEX": 27.0, "BARB_L": 42.0, "D_BARB": 16.5}
BARB_K98 = {"L": 60.4, "D_NUT": 30.2, "THR_ENG": 13.6, "BARB_L": 42.0, "D_BARB": 16.5}
HOSE_ON_BARB_D = 24.8                                         # the hose where a barb stretches it
HOSE_CLAMP = {"D": 27.0, "W": 13.0, "IN": 12.0}               # worm-drive clamp closed on it, IN from the barb's root — no sheet; scaled
# Shurflo 244-3366, 1/2in swivel elbow: nut on a pump's straight thread, 1/2in male thread on the other leg. ASSUMED, all of it: neither the maker nor
# five sellers publish a size. Measure one before assembly (docs/build-checkpoints.md). The lines still clear with a nut up to Ø38.
SWIVEL_ASSUMED = {"D_NUT": 32.0, "NUT_L": 16.0, "C": 13.0, "LEG": 18.0, "D": 21.0}
# Spears 412-005, 1/2in threaded street elbow, male × female (Spears Sch 40 fittings, p. 73): H center → end of the male thread, G center → its first
# thread, H1 center → female end, M1 Ø of that end. It stands on a tote cap's bushing.
EL90_STREET_NPT = {"H": 35.7, "G": 18.3, "H1": 27.0, "M1": 28.6, "THR_ENG": 13.6, "THR_L": 18.3}
EL90_STREET_UP = EL90_STREET_NPT["H"] - EL90_STREET_NPT["THR_ENG"]       # 22.1 — its center above the bushing
# Charlotte PVC021121800HD, 1in × 1/2in NPT bushing in the filters' first and last port (bushing-reducer). HEAD, its height outside the port, is estimated.
REDUCER_1_HALF = {"HEAD": 8.0, "D_HEAD": 38.0, "THR": 17.0, "D_THR": 33.4}
# Spears 402-072, 1/2in slip tee with a 1/4in FNPT branch (Spears Sch 40 dimension sheet: G 3/8, H 1-1/8, L 2-1/4, M 1-1/16, M1 13/16in; H1 1-1/8).
GAUGE_TEE = {"HALF": 28.6, "H": 28.6, "SOCK_DEPTH": 19.1, "D_BODY": 27.0, "D_BRANCH": 20.6}
# ProSense G20-BD60-4CB, 0-60 PSI gauge, 1/4in male NPT at the center of its back (maker's drawing): dial Ø54.8, case 28.1 deep, 46.9 over all, 14 flats.
GAUGE_G20 = {"D": 54.8, "CASE": 28.1, "L": 46.9, "FLATS": 14.0, "D_THR": 13.7, "THR_ENG": 10.2}
PWP_GAUGE_Z = 1650                                            # the gauge on the riser to filter F1, at eye height from the walkway
# McMaster 9173K31 — 1/4in Sch80 dark-gray PVC pipe adapter, NPT male x plain end, 2in long (eng-specs/9173K31...pdf).
# Sample spout in each 3525N13 sampling outlet. Labeled: OD 0.540in, 0.40in thread engagement.
NIP_9173K31 = {"L": 50.8, "D": 13.7, "THR_ENG": 10.2}
# McMaster 3525N13 — 1/2in PVC in-line sampling valve, MNPT x MNPT run, 1/4in FNPT sampling outlet (eng-specs/3525N13...pdf).
# SV-01, SV-02. Labeled: run end to end 2.5, handle top 1.02 above the centerline, outlet face to the far side of the body
# 2.17. Scaled from the drawing: body block, outlet boss Ø, handle section and length.
SV_3525N13 = {"L": 63.5, "D_THR": 21.3, "BODY_W": 28.3, "BODY_H": 25.4, "BACK": 12.7, "OUT_FACE": 42.4, "D_OUT": 25.4,
              "H_TOP": 25.9, "HT": 6.8, "HL": 31.8, "HW": 14.7}
# Grainger 367G78 (Banjo UV100FP) — 1in PP three-piece union ball valve, FNPT x FNPT union (eng-specs/grainger-367G78.pdf).
# BV-12..BV-17. Labeled: length 3.493, union nut Ø2-19/32, body Ø1-23/32, handle reach 2, handle top 2.602 above the
# centerline. NUT_L scaled from the 0.35-scale drawing.
BV_367G78 = {"L": 88.7, "D_NUT": 65.9, "D_BODY": 43.7, "NUT_L": 28.0, "H_TOP": 66.1, "REACH": 50.8}
IBC_BREATHER_HOLE_D = 63.5  # 2-1/2in hole-saw cut in each bottle top for the CPP HMVMN20MM027 2in straight-thread breather (≈60mm thread major Ø), its Ø67.5 washer sealing outside, locknut inside (mm)
IBC_BREATHER_HEAD_D = 74.6  # breather head max Ø (CPP HMVMN20MM027 drawing)
IBC_BREATHER_HEAD_H = 74.0 - 34.2   # 39.8 — head above the bottle top: overall 74 less the 34.2 thread + skirt below the washer seat (drawing)
IBC_BREATHER_OFF = 140   # breather hole center from the cap center, toward the outer wall (mm) — clear of the outer-port line and the cap
# Stacked clearance: a lower tote's cap top → the upper tote's pallet underside. PLACEHOLDER 50mm (≈2in, the figure IBC
# double-stack kit vendors require on steel pallets, e.g. willsgarden.com) until a stack is measured. The pallet is drawn as a
# perimeter runner frame (bearing on the lower cage rail) under a solid deck whose underside sets this gap.
IBC_STACK_CAP_CLEAR = 50
IBC_PALLET_DECK_OFF = IBC_CAP_TOP_Z + IBC_STACK_CAP_CLEAR - IBC_H_1000   # 21 — deck underside above the pallet base (mm)
assert IBC_BREATHER_HEAD_H < IBC_CAP_TOP_Z - IBC_BOTTLE_TOP_Z + IBC_STACK_CAP_CLEAR, "breather head reaches the upper pallet deck"
IBC_PALLET_RUNNER_W = 50   # pallet perimeter runner width (mm) — PLACEHOLDER
assert 0 < IBC_PALLET_DECK_OFF < IBC_PALLET_H

# Near column (Yd=46–1046mm): Blue #1 on top, Brown on bottom
BLUE_IBC_Y  = CORRIDOR_YD_NEAR - IBC_D   # 46 — near column Yd start (mm); the 270mm corridor holds, both columns slide inward
BROWN_IBC_Y = BLUE_IBC_Y   # Brown is directly below Blue #1 (same Y column)

# Far column (Yd=1316–2316mm): Blue #2 on top, Waste on bottom
IBC_FAR_Y   = CORRIDOR_YD_FAR   # 1316 — far column Yd start (mm); 46mm clear of the far wall
# Central plumbing corridor: Yd=1046–1316 (270mm wide)
WASTE_IBC_Y = IBC_FAR_Y   # Waste is directly below Blue #2 (same Y column)

# IBC right edge: IBC_COL_X + IBC_W = 4693 + 1200 = 5893mm = C_LEN ✓
# (legacy "600L" stack was 2 × 1010 = 2020mm — see IBC_H_600 / IBC_H_STK below)

# ── IBC stacking-frame structural securing (rev 10: simple-span retrofit) ─────
# The upper-tote platform cross-beams are SIMPLY SUPPORTED wall-to-wall: propped
# at the two corridor uprights AND at the container side walls via welded seat
# brackets (no longer cantilevered). Floor flange feet anchor the uprights down.
# The live model reads these in src/models/generate_corridor_water_panel.py → frame()/tote_restraint().
IBC_FRAME_RHS      = 50.8  # 2×2×0.120in steel SHS (50.8mm; #26 — 50mm nominal isn't stock, 2in is)
IBC_FRAME_T        = 0.120 * 25.4   # RHS wall thickness (mm): 0.120in = 3.048

# ── Corridor plumbing panel — REAR PANEL + PUMP SHIRT (built by src/models/generate_corridor_water_panel.py) ──
# Two 18mm exterior-ply boards recessed between the deep-box frame's REAR uprights: the rear panel (frame-bound,
# full height) and, 36mm in front of it, the pump-mount shirt the pumps + ACC-01 screw to. Equipment hangs −X
# toward the walkway; the Cct-C cables run in the chase between the two boards.
CPANEL_FRAME_X     = IBC_COL_X - 20                     # 4673 — deep-box frame FRONT uprights (on the wall-bar line)
CPANEL_X           = CPANEL_FRAME_X + IBC_BOX_DEPTH     # 5123 — rear panel FRONT face (the rear uprights' −X face)
CPANEL_CHASE_PLIES = 2                                  # shirt → rear-panel chase depth, in 18mm ply spacer layers (36mm)
CPANEL_SHIRT_X     = CPANEL_X - (1 + CPANEL_CHASE_PLIES) * EQPANEL_T   # 5069 — pump shirt FRONT face
CPANEL_YD          = CORRIDOR_YD_NEAR + IBC_FRAME_RHS    # 1096.8 — both boards' near edge (between the rear uprights)
CPANEL_W           = round(CORRIDOR_W - 2 * IBC_FRAME_RHS) // 5 * 5   # 165 — board Yd width, cut to 5mm under the 168.4 opening
CPANEL_YD_FAR      = CPANEL_YD + CPANEL_W                # 1261.8 — both boards' far edge
CPANEL_X1_BOARD_TOP_Z = 2200                             # X1 fill crossing underside, over the rear panel (the far-upper pump-run board stands past it so the crossing clips get screw edge distance)
CPANEL_TOP_CLEAR   = 5                                   # rear panel top under the X1 crossing's soffit
CPANEL_SHIRT_Z0    = 325                                 # pump shirt bottom (clears the brown P-05 inlet elbow at Z298–318)
CPANEL_SHIRT_Z1    = 1900                                # pump shirt top: under Fan A's baffle duct (the corridor stays open across the fan window)
CPANEL_SHIRT_H     = CPANEL_SHIRT_Z1 - CPANEL_SHIRT_Z0   # 1575 — pump shirt cut height
CPANEL_PUMP_CX     = CPANEL_X - 120                      # 5003 — pump column axis X (P-01/02/05/03 + ACC-01, upright, on the corridor center)
PUMP_X             = CPANEL_PUMP_CX - PUMP_D / 2         # 4946 — pump zone front (−X) edge for plan/elevation views (PUMP_W deep, centered on the column)
# Corridor pump column (built by generate_corridor_water_panel.py): ACC-01 at the foot, then the 4 pumps upward.
CPANEL_ACC_Z0      = 355                                # ACC-01 accumulator base Z (mm)
CPANEL_PUMP_BASE_Z = {"P-01": 615, "P-04": 940, "P-05": 1340, "P-03": 1740}   # pump base Z (mm)
PUMP_BODY_H, PUMP_CAP_H = 180, 30                       # Shurflo 2088 vertical body + head height as modeled (mm)
PUMP_H_LO          = CPANEL_ACC_Z0                      # 355 — pump zone bottom Z (the ACC-01 foot)
PUMP_H_HI          = max(CPANEL_PUMP_BASE_Z.values()) + PUMP_BODY_H + PUMP_CAP_H   # 1950 — top of P-03's head
CPANEL_ZONE_W      = CPANEL_X + EQPANEL_T - PUMP_X       # 195 — corridor-panel equipment footprint in X: pump front → rear panel back face
# Front transport-restraint bars (2 × 1 × 0.120in RHS, the stocked size) — TWO per tote face (upper + lower),
# between the front uprights and the tote face (IBC_COL_X). Two per face because a single weak-axis bar fails the
# loaded-transport case (49 CFR 393.102); two bars share the face load (SFs: ibc_frame_load.py). The 1in bar is
# deeper than the 20mm slot, so it stands IBC_FRONT_BAR_PROUD forward of the uprights' front face: its back face
# stays 0.95mm off the tote, and a 1/4in packer between each corridor-end cleat's front plate and the upright face
# keeps that plate flat across bar and upright.
IBC_FRONT_BAR_D    = 1 * 25.4   # 1in — bar depth in the -X (forward) load direction (mm)
IBC_BAR_PACKER_T   = 1/4 * 25.4   # 1/4in A36 packer, corridor-end cleat front plate → upright face (mm)
IBC_FRONT_BAR_PROUD = IBC_BAR_PACKER_T   # bar front face forward of the front uprights' front face (mm)
IBC_FRONT_BAR_X    = IBC_COL_X - 20 - IBC_FRONT_BAR_PROUD   # 4666.65 — bar front face (X)
assert 0.5 <= IBC_COL_X - (IBC_FRONT_BAR_X + IBC_FRONT_BAR_D) <= 2, "front bar back face just off the tote face"
IBC_FRONT_BAR_W    = 50.8   # 2in — bar width, vertical (mm)
IBC_FRONT_BAR_T    = 3.05   # 0.120in — bar wall thickness (mm)
IBC_FRONT_BAR_N_PER_TIER = 2   # bars per tote face (upper + lower) — R5
IBC_BAR_ZS         = (500, 950, 1500, 1950)   # front retaining bars, bottom Z: lower tier pair + upper tier pair, ~450 apart so each bar's own hanger has bolt wrench clearance
# Floor feet — one under each of the 4 corridor uprights
IBC_FOOT_PLATE     = 6 * 25.4   # foot plate length along X (mm) — 6in cut from 1/2 × 4in flat bar
IBC_FOOT_PLATE_T   = 1/2 * 25.4   # foot plate thickness (mm) — ½in plate
IBC_FOOT_PLATE_D   = 4 * 25.4   # foot plate depth along Yd (mm) — the plate runs from the upright's outer (tote-side)
                           # face inboard only, so nothing reaches under a bottom-tote pallet
IBC_FOOT_BOLT_EDGE = 25    # foot bolt row from the plate's CORRIDOR-side edge (mm) — Ø14 hole, ~1.8·d edge distance
IBC_FOOT_TAB       = IBC_FOOT_PLATE_D - IBC_FRAME_RHS   # 49.2 — corridor-side tab past the upright's inboard face (the 2in SHS sets it; reference only)
FLOOR_PLATE_T      = 5/16 * 25.4   # 5/16in plate · floor-anchor sub-plate (strongback) thickness (mm) — the shared steel plate the
                           # feet/legs bolt to and that self-taps into the cross-members (container floor
                           # members aren't standardized; ISO 1496-1). The feet sit ON this plate, so the
                           # upright base rises by FLOOR_PLATE_T and the post is cut shorter by the same
                           # amount — the frame TOP (TOP_Z, tote-stack-derived) and everything above are
                           # unchanged. Shared IBC + walkway. See ibc-stacking §3.6 / walkway §5.2.
CPANEL_Z0          = FLOOR_PLATE_T + IBC_FOOT_PLATE_T + IBC_FRAME_RHS   # 71.4 — rear panel bottom: ON the back bottom frame rail (sub-plate + foot plate + 2in RHS)
CPANEL_H           = round(CPANEL_X1_BOARD_TOP_Z - CPANEL_TOP_CLEAR - CPANEL_Z0) // 5 * 5   # 2120 — rear panel cut height
CPANEL_Z1          = CPANEL_Z0 + CPANEL_H                # 2191.4 — rear panel top
IBC_FOOT_BOLT_D    = 12    # M12 floor anchor bolt
FLOOR_BOLT_L       = 30    # M12×30 — the IBC foot (FA2) + walkway floor-leg (WF4b) bolts into the sub-plate's tapped holes
# Relief hole drilled in the container floor ply under each tapped sub-plate hole before the plate is laid: the
# M12×30 runs on through the plate's thread into the ply (thinnest foot: the 8mm walkway leg foot → 14mm past the
# plate underside), so it bottoms in the relief, not on the ply.
CONTAINER_FLOOR_PLY_T = 28 # container floor plywood thickness (mm) — the 28mm ISO floor deck over the steel cross-members
FLOOR_RELIEF_D     = 14    # Ø14 relief hole (mm)
FLOOR_RELIEF_DEPTH = 15    # relief depth into the floor ply (mm)
IBC_FOOT_BOLT_PCD  = 100   # X pitch of the foot's bolt pair (mm) — ±50mm from the plate CL, in the tab
IBC_FOOT_BOLT_N    = 2     # foot→sub-plate bolts per foot (one row, in the corridor-side tab)
IBC_FRONT_RAIL_H   = 1.5 * 25.4   # FRONT bottom Yd-rail height (mm, < the full RHS 50.8) — stays LOW on the foot plates;
                           # cut from 3/4 × 1-1/2in A36 flat bar (ibcf-front-rail), on edge
IBC_FRONT_RAIL_W   = 3/4 * 25.4   # FRONT bottom Yd-rail WIDTH in X (mm, < the full RHS 50.8) — narrowed + flush with the
                           # front uprights' +X face so it runs BETWEEN the front foot's two bolts (heads clear)
# Weld-on lashing rings — the strap front ends, on the TOP tier's lower front bar only (2 per bar, 4 in all; the bottom
# tier carries no strap, so no ring — 2026-12-19). Yd stations mirror generate_corridor_water_panel.tote_restraint(),
# policed by ibc_frame_cutlist.check_against_model(). Clear of the corridor-end L-cleats (near leg Yd956–1046, far
# Yd1316–1406); symmetric about the container CL.
IBC_LASH_RING_YD_OUT = 520     # outer ring, from each side wall (mm)
IBC_LASH_RING_YD_IN  = 800     # inner ring, from each side wall (mm) — far enough from the corridor edge that its strap
                               # crosses the top to the side edge PAST the deep-box rear frame (X5123), above its top
IBC_LASH_RING_YDS    = (IBC_LASH_RING_YD_OUT, IBC_LASH_RING_YD_IN, C_WID - IBC_LASH_RING_YD_IN, C_WID - IBC_LASH_RING_YD_OUT)
IBC_LASH_RING_BAR_Z  = IBC_BAR_ZS[2]   # the ring bar's bottom Z — the top tier's lower front bar
# Tote straps (ibc-stacking §4.2, decided 2026-12-19): each runs from a top-tier front-bar lash ring, up the tote front,
# over the top tote to a side edge, and down that side to a weld-on D-ring (McMaster 3028T31, the lash-ring part) on the
# sealed END WALL, beside the back corner — 2 per stack, one each side. The ring's 2in clip stands vertical in the 46mm
# gap (its 84mm-wide ring cannot lie across it), so the ring swings in plan and the strap pulls in the ring's plane.
# Clip center Z: the two side-gap rings at IBC_ENDWALL_DRING_Z; the two corridor rings lower, below the X-port recess box
# (IBC_ENDWALL_DRING_Z_CORR, ibc_endwall_ring_z). Clip CL centered in the 46mm wall gap, mirrored on the corridor side.
IBC_STRAP_W          = 50.8    # 2in webbing (Keeper 82827)
IBC_STRAP_T          = 2       # webbing thickness as drawn (mm)
IBC_ENDWALL_DRING_Z  = 1976    # side-gap rings: clip center Z (ring legs Z1934–2018)
IBC_ENDWALL_DRING_OFF = BLUE_IBC_Y / 2    # 23 — clip CL off the tote's side face
IBC_ENDWALL_DRING_YDS = (BLUE_IBC_Y - IBC_ENDWALL_DRING_OFF, BLUE_IBC_Y + IBC_D + IBC_ENDWALL_DRING_OFF,
                         IBC_FAR_Y - IBC_ENDWALL_DRING_OFF, IBC_FAR_Y + IBC_D + IBC_ENDWALL_DRING_OFF)   # 23, 1069, 1293, 2339
IBC_STRAP_FRAME_CLR  = 5       # strap clear of the deep-box frame's top-back corner it wraps (corridor straps)
IBC_STRAP_JOG_L      = 150     # the strap hugs the stack side to this far short of the ring, so on the corridor side it
                               # passes inside the Fan A mouth flange (3mm off it) before jogging out to the ring
IBC_STRAP_PAIRS = tuple(zip(IBC_LASH_RING_YDS, IBC_ENDWALL_DRING_YDS))   # (front ring Yd, end-wall ring Yd), one per strap
assert C_WID - (IBC_FAR_Y + IBC_D) == BLUE_IBC_Y   # the far stack's wall gap equals the near one


def ibc_strap_path(front_yd, ring_yd):
    """Strap centerline waypoints (X, Yd, Z): front lash ring → over the upper top-tier bar → cage top-front edge →
    across the top to the side edge → the end-wall D-ring's far rod. The top run and the side run are one straight line
    when the top and side faces are unfolded about the side edge, which is how a taut strap lies."""
    t = IBC_STRAP_T
    fx = IBC_FRONT_BAR_X                                       # front-bar front face (proud of RWK_X_UP)
    top = IBC_H_STK_1000
    edge_yd = min((BLUE_IBC_Y, BLUE_IBC_Y + IBC_D, IBC_FAR_Y, IBC_FAR_Y + IBC_D), key=lambda e: abs(e - ring_yd))
    out_s = 1 if ring_yd > edge_yd else -1                     # outward (off the tote) direction in Yd
    A = (fx - LT_STAY_RING_BASE_H / 2, front_yd, IBC_LASH_RING_BAR_Z + IBC_FRONT_BAR_W / 2 + LT_STAY_RING_H - LT_STAY_RING_ROD)   # the lash ring's far rod, pulled up
    B = (fx - t / 2, front_yd, IBC_BAR_ZS[3] + IBC_FRONT_BAR_W + t / 2)
    C = (IBC_COL_X + IBC_CAGE_INSET - IBC_CAGE_RAIL_W / 2, front_yd, top + t / 2)
    rz = ibc_endwall_ring_z(ring_yd)
    E = (ibc_endwall_ring_x(ring_yd) - LT_STAY_RING_BASE_H / 2 - (LT_STAY_RING_H - LT_STAY_RING_ROD), ring_yd, rz)
    w_c, w_e = abs(front_yd - edge_yd), -(top - rz)
    xd = C[0] + (E[0] - C[0]) * w_c / (w_c - w_e)
    sy = edge_yd + out_s * t / 2
    side = [(xd, sy, top + t / 2)]
    # On a corridor face the deep-box frame's upright stands against the tote: if the straight run would pass under the
    # frame's top-back corner, the taut strap wraps that corner instead (W), and the top run aims at it.
    wo = IBC_STRAP_FRAME_CLR + IBC_STRAP_W / 2                  # the band's edge, not its centerline, clears the corner
    wx, wz = IBC_COL_X - 20 + IBC_BOX_DEPTH + IBC_FRAME_RHS + wo, IBC_FRAME_TOP_Z + wo
    if edge_yd in (BLUE_IBC_Y + IBC_D, IBC_FAR_Y) and xd < wx and top + (rz - top) * (wx - xd) / (E[0] - xd) < wz:
        w_w = -(top - wz)
        xd = C[0] + (wx - C[0]) * w_c / (w_c - w_w)
        side = [(xd, sy, top + t / 2), (wx, sy, wz)]
    P = side[-1]
    xf = E[0] - IBC_STRAP_JOG_L                                # leaves the side face here and twists into the ring
    F = (xf, sy, P[2] + (E[2] - P[2]) * (xf - P[0]) / (E[0] - P[0]))
    return [A, B, C] + side + [F, E]


def ibc_strap_pull_deg(path):
    """Angle (deg) of the strap's pull on its end-wall D-ring above the ring's axis (−X, straight off the wall)."""
    F, E = path[-2], path[-1]
    return math.degrees(math.atan2(math.hypot(F[1] - E[1], F[2] - E[2]), E[0] - F[0]))
# Walkway-arm CJ end-plate + rear backing plate — mirror of generate_walkway_model.ibc_cantilever_arms() (ep_t, ep_w,
# ep_bz = arm top − drop), policed by ibc_frame_cutlist.check_against_model().
IBC_CJ_PLATE_T    = 5/16 * 25.4   # 5/16in plate · end-plate + rear backing-plate thickness (X, mm)
IBC_CJ_PLATE_W    = 65     # end-plate width (Yd, mm) — the 2in arm + weld toe each side
IBC_CJ_BACK_W     = IBC_FRAME_RHS   # rear backing-plate width (Yd, mm) — flush with the post, clear of the lower totes' pallets
IBC_CJ_PLATE_DROP = 78     # end-plate bottom below the arm top RWK_ARM_TOP (mm)
# Largest tote the frame takes as drawn: length from the end wall to the front bars; width between the walkway corner
# plate's bolt tails on the side wall and the corridor posts.
FP_BR_BOLT_TAIL   = 33     # tail of the M12×75 bolts, in from the side wall (mm) — checked by generate_walkway_model
IBC_TOTE_MAX_L    = math.floor(C_LEN - IBC_FRONT_BAR_X - IBC_FRONT_BAR_D)                                          # 1200
IBC_TOTE_MAX_W    = math.floor(CORRIDOR_YD_NEAR - FP_BR_BOLT_TAIL)          # 1013
assert IBC_TOTE_MAX_L >= IBC_W and IBC_TOTE_MAX_W >= IBC_D
# Bolt lengths (parts.py: bolt-m12x75 WH wall, bolt-m12x90 CJ)
IBC_WH_BOLT_L = 75   # M12×75 91280A734 — the one wall-bolt length (2026-12-20)
IBC_WH_HANGER_T  = 3/16 * 25.4   # 3/16in plate · wall-hanger inside plate (Yd) — the bars butt it
IBC_WH_BACKING_T = 5/16 * 25.4   # 5/16in · exterior wall backing plate thickness (Yd)
IBC_WH_BACKING_W = 2.5 * 25.4    # 2-1/2in · its width (X): cut to length from 5/16 × 2-1/2in A36 flat bar (as the end-wall backings)
IBC_WH_CLEAT_LEN = 65   # wall-end (BC-W) L-cleat length along the bar, from the inside plate's face (whole-mm cut)
WALL_BOLT_HEAD_SHIMS = 2   # M12 flat washers under the HEAD (exterior) of every M12×75 wall bolt whose grip the M12×70 suited, so the interior stick-out is unchanged
IBC_CJ_BOLT_L = 90
# CJ crush sleeve inside the front upright on each CJ bolt: cut from the WH wall-sleeve stock (1in OD × 0.188in wall DOM,
# McMaster 7767T236 — Ø15.9 bore slides over the M12), length = the upright's inside width, so the preload bears on
# the sleeve, not the 0.120in SHS walls.
IBC_CJ_SLEEVE_OD = WALL_SLEEVE_OD
IBC_CJ_SLEEVE_ID = WALL_SLEEVE_ID
IBC_CJ_SLEEVE_L  = round(IBC_FRAME_RHS - 2 * IBC_FRAME_T, 1)   # 44.8
assert IBC_CJ_SLEEVE_OD < IBC_FRAME_RHS - 2 * IBC_FRAME_T and IBC_CJ_SLEEVE_ID > IBC_FOOT_BOLT_D + 1   # fits the bore, clears the M12
# Bar-end L-cleats (BC-C at the corridor upright, BC-W at the wall hanger): a horizontal leg the bar sits on + a
# FRONT PLATE on the bar's −X face. At the corridor end the front plate runs on past the bar end across the
# upright's full front face (IBC_FRAME_RHS) and is screwed to it over the packer (BC-U), after the totes are in; at the
# wall end the L is welded to the hanger inside plate (W5). Each front plate is screwed to the bar's front wall —
# nothing runs through the bar, so nothing reaches past the tote face.
IBC_BC_CLEAT_T  = 7.94    # 5/16in plate — L leg + front plate
IBC_BC_CLEAT_LEN = 90    # corridor-end (BC-C) L length along the bar (Yd); its front plate adds the upright width
IBC_BC_SCREW_D  = 5.49    # #12-14 self-drilling, hex washer head, #3 point — #12 = 0.216in major Ø
IBC_BC_SCREW_L  = 19.05   # ¾in under the head: front plate (5/16in) + the bar's 0.120in front wall + the drill point
IBC_BC_SCREW_HEAD_D = round(0.432 * 25.4, 2)   # 10.97 — washer-face Ø, 90822A580 drawing (= FASTENERS["90822A580"] flange_d)
IBC_BC_SCREW_HEAD_H = round(0.194 * 25.4, 2)   # 4.93 — head height incl. the washer face, 90822A580 drawing
IBC_BC_SCREW_N  = 2       # screws per joint, side by side along the bar at its mid-height
IBC_BC_SCREW_PITCH = 40   # their spacing along the bar (Yd), centered on the L's length along the bar (mm)
# Corridor-end cleat → upright (BC-U): self-drillers in two columns through the front plate and its packer (clearance holes in both)
# into the upright's front wall. The bar bears on the plate's far end, so the plate pries about the upright's corridor edge.
IBC_BU_SCREW_L  = 1.25 * 25.4   # under the head: front plate 5/16in + packer 1/4in + the upright's 0.120in wall + the drill point
IBC_BU_COLS, IBC_BU_ROWS = 2, 3
IBC_BU_PITCH_YD = 30      # between the columns, centered on the upright (mm)
IBC_BU_PITCH_Z  = 20      # between the rows, centered on the front plate's height (mm)
IBC_BU_N = IBC_BU_COLS * IBC_BU_ROWS    # per cleat
# M12 hardware envelopes for the fastener stacks drawn in section (McMaster drawings in eng-specs/: 92800A481 +
# 91280A732 hex heads, 93475A290 + 91166A290 flat washers (2.3–2.7 thick), 91202A246 split washer, 90591A181 nut,
# 94645A230 zinc nyloc; the 18-8 nyloc 93625A400 has no drawing on file — it is the DIN 985 envelope, which the 93625A
# series matches where drawings are on file: 93625A200 M5 = 8 × 5, 93625A250 M6 = 10 × 6).
M12_D                       = 12
M12_HEAD_AF, M12_HEAD_H     = 19, 7.5
M12_WASHER_OD, M12_WASHER_T = 24, 2.5
M12_SPLIT_OD, M12_SPLIT_T   = 21.1, 2.5
M12_NUT_AF, M12_NUT_H       = 19, 10
M12_NYLOC_SS_AF, M12_NYLOC_SS_H = 18, 12   # DIN 985 M12: s 18, h 12
M12_NYLOC_ZN_AF, M12_NYLOC_ZN_H = 19, 12
# Fillet-weld legs (mm) per weld mark — the frame weld schedule (ibc-stacking-report §3.5; frame Sheet 6). W1/W2/W4/W9 join
# 0.120in (3mm) walls (upright base, ring rails, front bar), so their leg is the wall thickness. W8 = the walkway-arm
# CJ end-plate ↔ arm weld, W9 = the narrowed front bottom rail (3/4 × 1-1/2in bar) ↔ front upright (sized as the W1 ring welds).
IBC_WELD_LEG = {"W1": 3, "W2": 3, "W4": 3, "W5": 4, "W6": 4, "W7": 4, "W8": 5}
IBC_WELD_LEG["W9"] = IBC_WELD_LEG["W1"]
CPANEL_CORNER_CUT = 5    # 45° cut off the rear panel's two bottom corners, over the W1 welds of the back bottom rail (mm)
W7_PLY_CHAMFER = 6       # 45° chamfer down both back edges of the rear panel, over the W7 fillets (mm)
CJ_BACK_CHAMFER = 4      # 45° chamfer on the CJ rear backing plate's bottom edge, over the W1 fillet on the rail (mm)
# Film-plane CORNER SEAT — welded wall seat bracket that props each film-plane
# platform-beam OUTER end at the side wall (renamed from IBC_WBKT_* 2026-08-15:
# the name misread as the IBC wall hanger, but this is the film-plane corner seat;
# the IBC retaining-bar wall hanger is the separate 2-bolt / 60-wide unit in the
# corridor model + the plate schedule, NOT these 150-wide / 4-bolt values).
FP_RAIL_END_FLANGE_T     = 3/8 * 25.4   # 3/8in A36 · far-left flange plate thickness (mm), cut from the saddle-seat plate; the left stub butts it
FP_FAR_EXT_T             = 1/2 * 25.4   # 1/2in A36 · far-left exterior plate, tapped M12 through: no nuts, so the cargo door folds flat over it
FP_FARLEFT_BOLT_L        = 55    # far-left flange → tapped exterior plate, M12×55 (parts.py bolt-m12x55); head + split + flat washer inside
FP_FAR_BOLT_TORQUE       = 60    # N·m — below the 90 of the nutted wall bolts: the plate's own threads carry this preload (fp_corner_load C6)
# Rack-back stop block (¼in thick, FP_RACK_STOP_H tall): at FP_Y the far load roller and far keeper both reach past the stop
# face (it is the plate's far edge), so the block sits in the band between them — the load roller passes beneath, the keeper
# above — centred so both keep the same clearance. The wall bolts at the rail ends stand beside the block, not above it (FP_JOINT_BLOCK_CLR).
def _roller_gap(z, zc, r):
    """Roller (axis X, centre height zc, radius r) at FP_Y ↔ the block's corner at height z (mm)."""
    return math.hypot(_RS_ROOM, z - zc) - r


_RS_ROOM = FP_RACK_STOP_YD - (FP_Y + FP_SKATE_YC + SKATE_ROLLER_SP / 2)   # 14 — far roller station → stop face (mm)
_rz = [z / 100 for z in range(int(SKATE_LOAD_Z * 100), int(SKATE_KEEPER_Z * 100))]
FP_RACK_STOP_ZC = max(((z, min(_roller_gap(z - FP_RACK_STOP_H / 2, SKATE_LOAD_Z, SKATE_ROLLER_OD / 2),
                               _roller_gap(z + FP_RACK_STOP_H / 2, SKATE_KEEPER_Z, SKATE_KEEPER_OD / 2))) for z in _rz),
                      key=lambda t: t[1])[0]                                       # ≈1 — block centre above the web centre (mm)
FP_RACK_STOP_ROLLER_CLR = _roller_gap(FP_RACK_STOP_ZC - FP_RACK_STOP_H / 2, SKATE_LOAD_Z, SKATE_ROLLER_OD / 2)   # far load roller ↔ block (mm)
FP_RACK_STOP_KEEPER_CLR = _roller_gap(FP_RACK_STOP_ZC + FP_RACK_STOP_H / 2, SKATE_KEEPER_Z, SKATE_KEEPER_OD / 2)  # far keeper ↔ block (mm)
assert min(FP_RACK_STOP_ROLLER_CLR, FP_RACK_STOP_KEEPER_CLR) >= 1.5, "rack-back stop: block too close to a roller"
assert FP_RACK_STOP_H / 2 - FP_RACK_STOP_SCREW_DZ - FP_RACK_STOP_SCREW_TAP_D / 2 >= 1.2, "rack-back stop: M3 taps too near the block edge"
FP_CORNER_SEAT_PLATE_W   = 150   # back-plate width along X (mm)
FP_CORNER_SEAT_PLATE_T   = 5/16 * 25.4   # 5/16in A36 plate · back-plate / gusset web / exterior plate / upstand thickness (mm)
FP_CORNER_SEAT_PROJ = 110   # horizontal seat projection into container (mm)
FP_CORNER_SEAT_T    = 3/8 * 25.4    # 3/8in A36 plate · seat plate thickness (mm); its TOP is the rail datum, so the plate thins upward from below
FP_CORNER_SEAT_GUSSET_H  = 120   # triangular gusset web depth down the back-plate (mm) — single source for the 2D Sheet 17 + 3D gusset (parts 110×120)
FP_CORNER_SEAT_BOLT_D    = 12    # M12 wall anchor bolt — reserved (seat spec; not drawn per-feature)
FP_CORNER_SEAT_BOLT_N    = 4     # wall bolts per bracket — reserved (seat spec; not drawn per-feature)
# RAIL-END JOINTS (4 saddles + 2 far-left flanges): the TL and TR rail ends sit beside the container's top side rails, which stand
# inboard of both walls (TOP_RAIL_YD0 / TOP_RAIL_Z0, assumed). Every plate, upstand and bolt stops FP_JOINT_TOP_H above the
# rail's bottom face, and the top rails are coped to the same height over the last FP_RAIL_COPE_YD to the wall. One set of
# parts serves top and bottom, so the BL ends use it too; the bottom rails are not coped.
FP_JOINT_TOP_H     = 50    # top of every rail-end plate + upstand, above the rail's bottom face (mm)
FP_RAIL_COPE_D     = FP_RAIL_WEB - FP_JOINT_TOP_H    # 26 — top flange + web cut away at the TL / TR rail ends (mm)
FP_RAIL_COPE_YD    = 36    # the cope's reach from the wall's inner face (mm): short of the container rail, but past the far keeper's contact at FP_Y so the top flange still backs it
FP_SADDLE_RAIL_END = 2 * FP_CORNER_SEAT_PLATE_T      # 15.875 — wall's inner face → saddle upstand's inboard face, where the rail end butts (mm)
FP_SADDLE_W        = 48    # seat + upstand width along X, centred on the rail (mm)
FP_SADDLE_LEDGE    = 8     # the two left seats + upstands: this much wider on the cargo-door side, the ledge the side plate's weld stands on (mm)
FP_SADDLE_WELD     = 5     # saddle fillet leg (mm)
FP_SIDE_WELD_GAP   = 26    # the side plate's weld is left out this long under the thumb screw's knob (mm)
assert FP_SADDLE_W / 2 + FP_SADDLE_LEDGE - FP_RAIL_FLANGE / 2 - FP_LIFT_NEAR_LEG_T >= FP_SADDLE_WELD + 1, "left seat: no ledge for the side plate's weld"
# the rack-back stop is packed out to the steel at the wall: a second ¼in piece + a packer at the left rails and BR, the packer
# alone at TR, whose upstand stands closer
FP_RACK_PACKER_T = round(C_WID - FP_RAIL_END_FLANGE_T - (FP_RACK_STOP_YD + XSLIDE_UHMW_T + 2 * FP_RACK_STOP_T), 3)   # 1.575 — packer as filed (mm)
assert abs(C_WID - FP_SADDLE_RAIL_END - (FP_RACK_STOP_YD + XSLIDE_UHMW_T + FP_RACK_STOP_T) - FP_RACK_PACKER_T) < 0.01 and 0 < FP_RACK_PACKER_T <= FP_RACK_PACKER_STOCK, "rack-back stop: the packer doesn't fill the space to the steel at the wall"
FP_JOINT_BOLT_EDGE = 19    # plate top edge → upper M12 row (mm)
FP_SADDLE_BOLT_DX, FP_SADDLE_BOLT_DZ = 55, 100       # saddle M12s: ± about the rail centreline; row pitch (mm)
FP_SADDLE_EXT_H    = 140   # saddle exterior plate height (mm), top edge level with the back-plate's
FP_FAR_FLANGE_X    = (-60, 75)     # far-left flange + exterior plate edges about the rail centreline (mm)
FP_FAR_FLANGE_H    = 100   # far-left flange + exterior plate height (mm)
FP_FAR_BOLT_X      = (-38, 54)     # far-left M12s about the rail centreline (mm): inside the pivot post on one side, past the rack-back stop block on the other
FP_FAR_BOLT_DZ     = 60    # far-left M12 row pitch (mm)
FP_STUB_SEAT_W, FP_STUB_SEAT_L = 40, 80              # seat welded to the far-left flange, under the stub: X width, projection (mm)
FP_STUB_GUSSET_H   = FP_FAR_FLANGE_H - FP_JOINT_TOP_H - FP_CORNER_SEAT_T     # 40 — its gusset, down to the flange's bottom edge (mm)
FP_JOINT_RAIL_CLR  = TOP_RAIL_Z0 - (FP_RAIL_ZC_TOP - FP_RAIL_WEB / 2 + FP_JOINT_TOP_H)   # 16 — joint top → container top side rail underside (mm)
FP_COPE_RAIL_CLR   = FP_RAIL_COPE_YD - (C_WID - TOP_RAIL_YD0)                            # 6 — cope start → container top side rail inner face (mm)
FP_JOINT_RAIL_MIN  = 5     # least clearance to the MEASURED top side rail (mm)
FP_TOP_RAIL_Z_MIN  = TOP_RAIL_Z0 - (FP_JOINT_RAIL_CLR - FP_JOINT_RAIL_MIN)       # 2317 — lowest top-side-rail underside the joint takes unchanged (mm)
FP_TOP_RAIL_IN_MAX = C_WID - TOP_RAIL_YD0 + FP_COPE_RAIL_CLR - FP_JOINT_RAIL_MIN  # 31 — furthest its inner face may stand inboard of the wall (mm); reserved: the measure list reads it
_blk_x = FP_RACK_STOP_L - FP_RAIL_FLANGE / 2 + FP_RAIL_WEB_T                       # 38.2 — rack-back stop block end past the rail centreline (mm)
FP_JOINT_BLOCK_CLR = min(FP_SADDLE_BOLT_DX, FP_FAR_BOLT_X[1]) - M12_WASHER_OD / 2 - _blk_x   # 3.8 — M12 washer ↔ stop block (mm)
assert min(FP_JOINT_RAIL_CLR, FP_COPE_RAIL_CLR) >= FP_JOINT_RAIL_MIN, "rail-end joints: too close to the container top side rail"
assert FP_JOINT_RAIL_CLR - (FP_LIFT_NEAR_PIN_L - FP_CORNER_SEAT_T) >= FP_JOINT_RAIL_MIN, "TL removable: can't lift off its dowels under the container top side rail"
assert C_WID - FP_RAIL_COPE_YD >= FP_Y + FP_SKATE_YC + SKATE_ROLLER_SP / 2 + 4, "rail cope: the top flange no longer backs the far keeper at FP_Y"
assert C_WID - FP_RAIL_COPE_YD >= FP_LIP_YD1 and FP_RAIL_COPE_YD <= FP_LIP_YD0, "rail cope reaches the lip bars"
assert FP_JOINT_TOP_H - (FP_RAIL_WEB / 2 + FP_RACK_STOP_ZC + FP_RACK_STOP_SCREW_DZ) - FP_RACK_STOP_SCREW_CSK / 2 >= 2.5, "rail cope reaches the rack-stop screw countersinks"
FP_FAR_THREAD_ENG  = FP_FARLEFT_BOLT_L - M12_WASHER_T - M12_SPLIT_T - FP_RAIL_END_FLANGE_T - CONTAINER_CORRUGATION_DEPTH   # 10.5 — M12 thread in the tapped exterior plate (mm)
assert 0.8 * M12_D <= FP_FAR_THREAD_ENG <= FP_FAR_EXT_T - 1.5, "far-left bolt: thread in the exterior plate under 0.8D, or its tip under 1.5mm inside the plate"
assert FP_JOINT_BLOCK_CLR >= 2.5, "wall-bolt washers too near the rack-back stop block"
assert min(FP_JOINT_BOLT_EDGE, FP_FAR_FLANGE_H - FP_JOINT_BOLT_EDGE - FP_FAR_BOLT_DZ, FP_SADDLE_EXT_H - FP_JOINT_BOLT_EDGE - FP_SADDLE_BOLT_DZ, FP_CORNER_SEAT_PLATE_W / 2 - FP_SADDLE_BOLT_DX,
           FP_FAR_BOLT_X[0] - FP_FAR_FLANGE_X[0], FP_FAR_FLANGE_X[1] - FP_FAR_BOLT_X[1]) >= 1.5 * M12_D, "rail-end joints: M12 edge distance under 1.5D"
# BR COMBINED corner plate (near + far wall, X = RAIL_X_R): the BR rail seat plate widened inboard to back the walkway right
# beam (walkway model fp_combined_corner_plate, Sheet F11). Z positions hang off the walkway arm TOP (RWK_ARM_TOP, Z115).
FP_BR_PLATE_W        = 201   # plate width (mm): outboard edge RAIL_X_R + 75, inboard edge 0.2mm past the walkway beam's inboard face
PWP_PANEL_EDGE_CLR   = RAIL_X_R + FP_CORNER_SEAT_PLATE_W / 2 - FP_BR_PLATE_W - PWP_PANEL_X1   # 3 — pinhole-wall ply right edge → the near BR corner plate inboard edge (X4523)
assert PWP_PANEL_EDGE_CLR >= 3, "pinhole-wall ply edge runs into the BR combined corner plate"
FP_BR_PLATE_ARM_DROP = 73    # plate bottom below the walkway arm top (mm) — the low bolt pair clears under the beam seat
FP_BR_PLATE_BOLT_DROP = 55   # low wall-bolt row below the walkway arm top (mm) — 18mm above the plate bottom
FP_BR_CLEAT_UP_H = 25   # BR corner plate: walkway-beam cleat upstand height above its seat (mm, whole — 0.4 under the 1in beam's top)
FP_BR_RAIL_SEAT_T = 1/2 * 25.4   # ½in plate · BR film-rail seat block; its TOP is the rail datum (rail box bottom), so the plate grows downward
FP_BR_BEAM_SEAT_T = 1/2 * 25.4   # ½in plate · walkway-beam seat (the L cleat's shelf); its top is RWK_ARM_BOT
FP_BR_SEAT_D = 55   # both seats' projection off the corner plate (mm)
FP_BR_SEAT_WELD_GAP = 20   # the beam seat's underside weld is left out for this length at the wall bolt's washer below it (mm)
FP_BR_SEAT_FILLET = 6   # fillet leg (mm) of both seats on the corner plate (WW9) — under each and up its open ends, incl. the full upstand; nothing on top, where the beam and the rail lie

# Equipment-panel support frame — the wet-end panel is pushed back to butt the
# film-plane (-X) face of the MIDDLE corridor upright station, which is extended
# up to the panel top and closed into a rectangle (two corridor uprights + top
# rail + floor-level beam) that the panel bolts to. The live model reads these in
# src/models/generate_corridor_water_panel.py → frame().
PANEL_FRAME_X      = IBC_COL_X + IBC_W // 2 - IBC_FRAME_RHS // 2  # 5258 — middle corridor X-station (RHS -X edge)
PANEL_FRAME_TOP_Z  = IBC_FRAME_TOP_Z   # 2280 — corridor frame top (upright top / top ring)
PANEL_FRAME_YD_N   = CORRIDOR_YD_NEAR  # 1046 — near corridor upright — reserved (alias; code uses CORRIDOR_YD_NEAR)
PANEL_FRAME_YD_F   = CORRIDOR_YD_FAR   # 1316 — far corridor upright — reserved (alias; code uses CORRIDOR_YD_FAR)

# ── Processing tray — permanently installed in optical zone (rev 5) ──────────
PROC_TRAY_X_L  = FP_X_L + 20    # = 280mm — 20mm clearance from left rail [was 170 pre-260 left rail]
PROC_TRAY_X_R  = FP_X_R - 20    # = 4629mm — 20mm clearance from right rail
PROC_TRAY_W    = PROC_TRAY_X_R - PROC_TRAY_X_L   # = 4349mm [was 4459 pre-260 left rail]
PROC_TRAY_D    = 2200            # depth in Y direction (mm)
PROC_TRAY_YD_NEAR = 80           # tray near edge Yd (mm) — clearance from pinhole wall
PROC_TRAY_YD_FAR  = PROC_TRAY_YD_NEAR + PROC_TRAY_D  # = 2280mm
PROC_TRAY_RIM  = 50              # rim height (mm)
PROC_TRAY_PITCH = round(PROC_TRAY_D / 200)   # = 11mm — floor fall over the tray depth at 1:200 (= PROC_TRAY_FLOOR_Z_HIGH − LOW)
# The two FRONT corridor floor feet (under the film-plane-side uprights, FRONT_X) sit at the tray's
# right edge; the standard 150×150 plate + inboard anchors reach UNDER the basin (X4604) and foul it.
# Shift ONLY the front feet OUTBOARD so the plate + anchors clear the tray rim by IBC_FOOT_TRAY_GAP —
# the plate + bolt spec is unchanged, only the X station moves. Derived
# from PROC_TRAY_X_R so a tray-edge change carries the feet with it (can't drift back into the basin).
IBC_FOOT_TRAY_GAP    = 5    # front foot plate inboard edge → tray rim clearance (mm)
_IBC_FRONT_FOOT_X0_STD = (IBC_COL_X - 20 + IBC_FRAME_RHS / 2) - IBC_FOOT_PLATE / 2   # 4623.4 — std inboard edge (centered on FRONT_X upright)
IBC_FRONT_FOOT_DX    = math.ceil(max(0.0, (PROC_TRAY_X_R + IBC_FOOT_TRAY_GAP) - _IBC_FRONT_FOOT_X0_STD))  # 11 — outboard shift applied to the FRONT feet only; rounded UP to whole mm (tray gap 5.4 ≥ IBC_FOOT_TRAY_GAP) so the sub-plate + its holes come out whole
# Yd-ONLY drainage slope (rev 2026-08-03): the rigid pan falls 1:200 in Yd only (far rim → near
# rim) and is LEVEL across X.  Level-across-X keeps the full-width spray beam (which rides the
# floor) level so it clears the level walkway support arms — a dual-axis (to-a-corner) fall tilted
# the beam's left end ~24mm into them.  Lateral drainage is not lost: a near-rim GUTTER collects the
# Yd fall and falls INWARD (PROC_TRAY_GUTTER_FALL) to a single center pickup (self-draining, gravity toward the
# operator on the sweep — see the gutter block by PROC_TRAY_GUTTER_*).  The pan sits on tapered HDPE
# shim strips; the floor's near edge is RAISED to Z=PROC_TRAY_SUMP_Z so the gutter and its pressed well fit below it,
# the well bottom on the container floor (Z0).  See PROC_TRAY_FLOOR_Z_LOW / tray_floor_z() below (single source).
PROC_TRAY_SHIM_H   = PROC_TRAY_PITCH   # shim strip rise near → far rim (mm)
PROC_TRAY_SHIM_W   = 50         # shim strip width (mm) — HDPE flat bar
PROC_TRAY_SHIM_N   = 5          # number of shim strips across the tray
PROC_TRAY_SHIM_PITCH = (PROC_TRAY_W - PROC_TRAY_SHIM_W) / (PROC_TRAY_SHIM_N - 1)   # 1074.75 — even spacing, the outer strips flush with the tray's side bend lines
PROC_TRAY_SHIM_XS  = tuple(PROC_TRAY_X_L + k * PROC_TRAY_SHIM_PITCH for k in range(PROC_TRAY_SHIM_N))   # each strip's left edge (container X)
# Low LINE: the near-rim gutter (full width) collects the Yd-only fall and drains inward to a
# single CENTER pickup well at X=PROC_TRAY_DRAIN_X.  The P-04 suction rises through the walkway
# grate, turns to the pinhole wall, rises up the wall clear of the cantilever brackets, then runs
# along the wall to P-04 on the filter skid (height = SUMP_SUCTION_WALL_RUN_Z below).
PROC_TRAY_DRAIN_X  = 2386       # FIXED (2026-08-12: kept at 2386 when FP_X_L→260 moved PH_X to 2454 + the
                               # tray center to ~2454 — deliberately NOT re-centered; the 1:200 slope is
                               # fine with the well ~68mm left of center, and re-centering would re-cascade
                               # the tray/water models for no functional gain). Riser lands in a
#                                 clear walkway grate bay, clearing the X2526 cantilever bracket by 50mm
PROC_TRAY_DRAIN_YD = PROC_TRAY_YD_NEAR  # = 80mm — at the near rim (low edge of the Yd fall)

STEEL_ANGLE_LEG    = 25.4         # 1×1×3/16in steel equal-leg angle — leg (mm); the plywood mounting-bracket stock (bracket-angle-stock)
STEEL_ANGLE_T      = 4.8          # 1×1×3/16in steel angle — leg thickness (mm)
SIDE_ANGLE_LEG     = 31.75        # 1-1/4×1-1/4×3/16in equal-leg angle — leg (mm); the side-board L-brackets (side-bracket-angle), same thickness as STEEL_ANGLE_T
SP1_HOLE_IN        = 20           # SP1 hole center from the bracket's heel (the post face): the tee-nut flange sits wholly on the ply at both posts (mm)
# SP2 — IBC side-post L-bracket screws: McMaster 92485A705, 1/4in × 3/4in 82° flat-head thread-cutting (Type F, 410 SS) into a
# #1-drilled post wall, countersunk flush in the
# angle leg so the side board butts the leg (IBC frame Sheet 8 Detail D)
SP2_SCREW_D, SP2_SCREW_HEAD_D, SP2_SCREW_HEAD_H, SP2_SCREW_L = 6.35, 12.12, 3.89, 19.05   # 0.477in × 0.153in head (92485A705 listing)
SP2_PILOT_D, SP2_CLEAR_D = 5.79, 6.53   # #1 (0.228in) through leg + post wall; leg opened to F (0.257in) clearance before countersinking
assert SP2_SCREW_HEAD_H < STEEL_ANGLE_T
SP1_SCREW_L      = 20                                    # M6 flat-head (92125A240), side board → bracket: csk flush in the leg, into the tee-nut from the ply's corridor face (mm)
TEENUT_M6_L      = 12.1                                  # M6 pronged tee-nut (98965A320) installed length (mm)
SP1_SCREW_ENGAGE = round(SP1_SCREW_L - (STEEL_ANGLE_T + EQPANEL_T - TEENUT_M6_L), 1)     # 9.3 — thread in the tee-nut (mm)
assert 1.5 * 6 <= SP1_SCREW_ENGAGE <= TEENUT_M6_L, "SP1 screw: thread in the tee-nut / tip inside the ply"
TEENUT_M6_FLANGE_D, TEENUT_M6_FLANGE_T = 19, 1.2      # 98965A320 flange (datasheet) (mm)
TEENUT_M6_BARREL_D = 7.5                                  # its barrel (datasheet) (mm)
TEENUT_M6_CBORE_D, TEENUT_M6_CBORE_DEPTH = 20, 1.5    # pinhole-wall skid ply: every M6 tee-nut flange counterbored flush in the back face (mm)
assert TEENUT_M6_CBORE_D > TEENUT_M6_FLANGE_D and TEENUT_M6_CBORE_DEPTH >= TEENUT_M6_FLANGE_T
# Pinhole-wall skid ply sits hard on the wall's inner flats, and the corrugation phase is unknown until measured, so nothing
# may stand proud of its back face. Filter housings: M6 pan head + Ø18 washer → FM25W-KIT ear → 18mm ply-offcut standoff → 18mm ply → tee-nut.
FILTER_WASHER_T     = 1.8      # 91100A150 oversized M6 washer, thickest of its 1.4–1.8mm range (mm)
# Boards on the pinhole wall hang on M6 × 30 CD weld studs on the inner flats: board, Ø18 washer (91100A150), nyloc nut (93625A250).
# No hole through the wall sheet. The boards are drilled to the studs, after the flats are measured.
WALL_STUD_D, WALL_STUD_L = 6, 30
WALL_STUD_WASHER_OD, WALL_STUD_NUT_AF, WALL_STUD_NUT_H = 18, 10, 6
WALL_STUD_HOLE_D    = 8        # board hole: 1mm of float each way under the washer
WALL_STUD_TAIL      = round(WALL_STUD_L - EQPANEL_T - FILTER_WASHER_T - WALL_STUD_NUT_H, 1)   # 4.2 — stud past the nut (mm)
assert 1 <= WALL_STUD_TAIL <= 6, "wall stud length does not suit the 18mm board"
PWP_STUD_X = tuple(CONTAINER_FLAT_X + n * CONTAINER_CORR_PITCH for n in range(2, 8))   # 2998 · 3276 · 3554 · 3832 · 4110 · 4388
PWP_STUD_Z = (350, 1150, 2200)  # three rows, clear of the housings, pipes and clips
assert PWP_PANEL_X0 + 3 * WALL_STUD_HOLE_D < PWP_STUD_X[0] and PWP_STUD_X[-1] < PWP_PANEL_X1 - 3 * WALL_STUD_HOLE_D
FILTER_SCREW_L      = 45       # M6 × 45 pan head, zinc (filter-machine-screws) (mm)
FILTER_SCREW_TIP_IN = round(FILTER_WASHER_T + FILTER_EAR_T + FILTER_STANDOFF_T + EQPANEL_T - FILTER_SCREW_L, 1)   # 1.8 — tip inside the ply's back face
FILTER_SCREW_ENGAGE = round(TEENUT_M6_L - FILTER_SCREW_TIP_IN, 1)   # 10.3 — thread in the tee-nut barrel (mm)
assert FILTER_SCREW_TIP_IN > 0 and FILTER_SCREW_ENGAGE >= 6, "filter screws: flush back face, ≥1d in the steel tee-nut"
# P-04 on the skid: #8 flat-head wood screws through its rubber feet (+ a #8 finishing washer) into the 18mm ply.
P04_FOOT_STACK      = 10.4     # Shurflo 2088 rubber foot + finishing washer under the head (mm)
P04_FOOT_SCREW_L    = 25.4     # #8 × 1in flat-head wood screw (mm)
P04_FOOT_SCREW_TIP_IN = round(EQPANEL_T - (P04_FOOT_SCREW_L - P04_FOOT_STACK), 1)   # 3.0 — tip inside the ply's back face
assert P04_FOOT_SCREW_TIP_IN > 0 and P04_FOOT_SCREW_L - P04_FOOT_STACK >= 12, "P-04 feet: tip inside the skid ply, ≥12mm bite"
# Chem shelf: hinge wall leaf → ¼in cleat tapped M6, tail through a relief hole in the 5/16in backing plate welded to the wall
# crests; shelf leaf → ply tee-nut. Cleat → backing plate: M8 hex + washer into the tapped plate.
SHELF_HINGE_LEAF_T  = 1.9      # 14835A33 leaf (0.075in, datasheet) (mm)
SHELF_HINGE_SCREW_L = 16       # M6 × 16 18-8 hex, both leaves (mm)
SHELF_HINGE_TAIL    = round(SHELF_HINGE_SCREW_L - SHELF_HINGE_LEAF_T - SHELF_CLEAT_T - SHELF_BACKING_T, 2)   # -0.19 — tip inside the relief hole
SHELF_HINGE_ENGAGE  = round(SHELF_HINGE_SCREW_L - SHELF_HINGE_LEAF_T - (SHELF_T - TEENUT_M6_L), 1)            # 8.2 — shelf leaf, thread in the tee-nut
SHELF_HINGE_GAUGE   = 25       # shelf-leaf screws off the pin line: a full 25mm of ply behind the tee-nuts (mm)
SHELF_HINGE_GAUGE_WALL = 30    # wall-leaf screws below the pin line: their heads clear the board's back edge (mm)
SHELF_CLEAT_M8_UP   = 12       # cleat's M8 row above its bottom edge: the washers clear the wall leaf (mm)
SHELF_CLEAT_WASHER_T = 1.6     # 91166A270 M8 washer, nominal (1.4–1.8) (mm)
SHELF_CLEAT_WASHER_T_MIN = 1.4
SHELF_CLEAT_WASHER_N = 2       # two stacked under each head: worst-case tip still inside the plate
M8X16_LEN_TOL = 0.35           # ISO 4017 length tolerance at 16mm (mm)
SHELF_CLEAT_BOLT_L  = 16       # M8 × 16 class 8.8 hex, cleat → tapped backing plate (mm)
SHELF_CLEAT_BOLT_TAIL = round(SHELF_CLEAT_BOLT_L - SHELF_CLEAT_WASHER_N * SHELF_CLEAT_WASHER_T - SHELF_CLEAT_T - SHELF_BACKING_T, 2)   # -1.49 — tip inside the plate
SHELF_CLEAT_BOLT_TAIL_MAX = round(SHELF_CLEAT_BOLT_L + M8X16_LEN_TOL - SHELF_CLEAT_WASHER_N * SHELF_CLEAT_WASHER_T_MIN - SHELF_CLEAT_T - SHELF_BACKING_T, 2)   # -0.74 — longest bolt, thinnest washers
SHELF_CLEAT_BOLT_ENGAGE = round(SHELF_CLEAT_BOLT_L - SHELF_CLEAT_WASHER_N * SHELF_CLEAT_WASHER_T - SHELF_CLEAT_T, 2)   # 6.45 — thread in the tapped plate
assert SHELF_HINGE_TAIL <= 0 and SHELF_HINGE_ENGAGE >= 6 and SHELF_HINGE_SCREW_L - SHELF_HINGE_LEAF_T > SHELF_CLEAT_T, "shelf hinge screws"
assert SHELF_CLEAT_BOLT_TAIL_MAX <= 0 and SHELF_CLEAT_BOLT_ENGAGE >= 0.8 * 8, "shelf cleat M8: tip inside the plate at worst case, ≥0.8d in the plate"
# Shared screws into 18mm ply. #14 × 3/4in rounded-head sheet-metal, zinc (90190A313): P-clips, rear-panel brackets (RP1), Fan-B louver
# plate. #8 × 1-1/4in flat-head wood (90031A201): pump feet, shirt spacer blocks (RP3), apron battens, Fan-B cleat. Datasheet sizes (mm).
SMS14_D, SMS14_L, SMS14_HEAD_D, SMS14_HEAD_H = 6.15, 19.05, 12.1, 4.3
SMS14_CLR_D, SMS14_PILOT_D = 6.8, 4.4                    # clearance hole (= the P-clip tab's 0.266in) · 11/64in pilot in ply
WS10_PILOT_D = 3.2                                       # #10 wood screw's pilot in ply, 1/8in: the hardwood size of both charts the electrical report links
WS8_D, WS8_L, WS8_HEAD_D = 4.17, 31.75, 8.43
WS8_L_SHORT = 25.4   # #8 × 1in, same family (90031A199)
assert EQPANEL_T - (WS10_L - ANL_BASE_T) >= 3 and EQPANEL_T - (WS8_L_SHORT - FUSE4_EAR_H) >= 3   # the fuse blocks' screws stop inside the backboard
assert STEEL_ANGLE_LEG / 2 >= 2 * SMS14_D and SMS14_L - STEEL_ANGLE_T < EQPANEL_T - 2, "RP1: edge distance in the 1in leg / tip inside the rear panel"
# Electrical backboard: same studs on the two inner flats behind it (X · Z rows, clear of the gear and cables); #8 × 2in from its back into
# each side lip, glued; 1×1×3/16in angle clips with #14 × 3/4in screws, every screw through the steel into the ply.
EP_STUDS = tuple((x, z) for x, zs in ((CONTAINER_FLAT_X - 2 * CONTAINER_CORR_PITCH, (386, 690, 1000, 1385)), (CONTAINER_FLAT_X - CONTAINER_CORR_PITCH, (500, 690, 1000, 1385))) for z in zs)
EP_LIP_SCREW_Z = tuple(230 + 186 * i for i in range(8))
EP_LIP_SCREW_LOW = (2, 12)                        # the inlet box's lip: its third screw, this much lower, clear of the inlet box's own screw (mm)
EP_LIP_SCREW_Z_R = tuple(z - EP_LIP_SCREW_LOW[1] * (i == EP_LIP_SCREW_LOW[0]) for i, z in enumerate(EP_LIP_SCREW_Z))
EP_CLIP_L = 50                                    # cross-member clip length (Z, mm)
EP_XM_CLIP_Z = (1430, 1530)                       # cross-member clip centers
# Fascia: laps the far lip, whose front edge is cut back by the ply's thickness there, and butts against the shelf-side splash wall, which runs on
# past it; two #8 × 2in a side, from the room into the far lip's edge and through the splash wall into the fascia's edge.
EP_FASCIA_SCREW_Z = (880, 1030)                   # under the chem shelf (Z1057), so a driver reaches the splash wall's outside
EP_FASCIA_CLR = 1                                 # above and below it in the far lip's cut-back
EP_CLIP_SCREW_IN = round((STEEL_ANGLE_T + STEEL_ANGLE_LEG) / 2, 1)   # 15.1 — screw center from the angle's heel, mid-leg
EP_CLIP_LIP_DZ = 17                               # a clip's 2 lip screws either side of its one cross-member screw
EP_CLIP_BITE = round(SMS14_L - STEEL_ANGLE_T, 2)  # 14.25 — #14 thread in the ply
BA_SHELF_SIDE = (EP_FACE_YD + 10, 200)            # battery shelf's side angle: start Yd, length
BA_SHELF_BACK = (BA_X + 30, 100)                  # battery shelf's back angle: start X, length
# Gear on the EP boards. #6 × 5/8in + M5 washer through each foot into 18mm ply (inverter, MPPT); feet ASSUMED where no drawing dimensions them.
WS6_L = 5 / 8 * 25.4                              # 15.9 — #6 × 5/8in rounded head (91070A252)
WS6_PILOT_D = 1 / 16 * 25.4                       # 1.6 — its drill in plywood (91070A252 datasheet)
INV_FOOT_T, MPPT_FOOT_T = 2, 3                    # ASSUMED foot thicknesses
INV_SCREWS = tuple((INVERTER_X + INVERTER_W / 2 + sx * 83, INVERTER_Z + INVERTER_H / 2 + sz * 83) for sx in (-1, 1) for sz in (-1, 1))   # 5mm slots, 166 × 166mm centers (Victron drawing)
# The solar charger, terminals down, on a sheet of aluminum over its cross-member: it wants a surface that can't burn, and 100mm of free air above and below.
MPPT_AIR = 100
MPPT_X, MPPT_Z = EP_X + 15, IP65_ENCL_Z0 + IP65_ENCL_H + MPPT_AIR
MPPT_XC = MPPT_X + MPPT_W / 2
MPPT_XM_Z0, MPPT_XM_H = 1400, 200                 # its cross-member: bottom edge · height
MPPT_PLATE = (MPPT_XC - 99, 1456, 198, 144)       # x, z, width, height — off the Fan-B louver plate's 1/8in 5052 sheet
MPPT_PLATE_T = 3.175
MPPT_SCREWS = tuple((MPPT_XC + sx * 88, MPPT_Z + MPPT_H - z) for sx in (-1, 1) for z in (30.4, 101.9))   # its R4 slots (drawing)
MPPT_TERM_DX = {"BAT+": 15.6, "BAT-": 5.2, "PV-": -5.2, "PV+": -15.6}   # its terminals on the underside, from its middle: battery on the left as you face it (scaled off the drawing)
MPPT_TERM_YD = 41.6                               # ... and off its back (scaled)
MPPT_LED, MPPT_LED_PITCH = (32, 23), 7            # middle one of its three lights: from the −X edge · above the bottom · spacing (scaled off the drawing)
MPPT_COVER = (162, 37, 47, 26)                    # WireBox-M terminal cover (SCC950200000): width · drop below the charger · depth · its back off the plate; scaled off Victron's guide
# The contactor stands on an 18mm ply block: 4 #8 × 1-1/4in from the backboard's back, then 4 M6 × 25 into tee-nuts in the block's back.
CONTACTOR_BLOCK = (1977, 516, 102, 148)           # x, z, width, height
CONTACTOR_YD = EP_FACE_YD + EQPANEL_T             # 36 — the contactor's back
CONTACTOR_FOOT_T = 6                              # ASSUMED (the drawing gives neither the foot's thickness nor its hole size)
CONTACTOR_HOLES = tuple((CONTACTOR_X + CONTACTOR_W / 2 + sx * 38.1, EP_POST_Z + CONTACTOR_H / 2 + sz * 57.15) for sx in (-1, 1) for sz in (-1, 1))   # 76.2 × 114.3mm (7700 drawing)
CONTACTOR_BLOCK_SCREWS = tuple((x, z) for x in (1990, 2063) for z in (565, 614))
CONTACTOR_TIP_RELIEF = 5                          # the tee-nut holes run on this far into the backboard's face: a thinner foot lets the M6 tips through the block
assert CONTACTOR_YD + CONTACTOR_FOOT_T + 1.4 - 25 > EP_FACE_YD - CONTACTOR_TIP_RELIEF + 1, "contactor screws bottom in the backboard"
# The fans' converters stand above the solar charger, on a second cross-member between the two side lips, which run on up past the backboard for it: the
# far lip whole, the shelf-side one as a tongue in front of the E-stop cable that stops under the shore charger's 120V line; the member's corner is cut away there.
FAN_XM_Z0, FAN_XM_H = 1632, 188                   # its bottom edge, over the pull-switch cable · height
EP_LIP_TOP_R, EP_LIP_TOP_L = FAN_XM_Z0 + FAN_XM_H, 1688    # tops of the far and the shelf-side lip (Z)
EP_TONGUE_YD = 58                                 # the shelf-side lip's back edge above the backboard
FAN_XM_CUT_X = 1856                               # the member's cut-away corner: up to this X, above EP_LIP_TOP_L
FAN_XM_CLIP_Z = {"left": (1660,), "right": (1660, 1795)}    # its angle clips, as the charger's cross-member has
FAN_CONV_W, FAN_CONV_H, FAN_CONV_D = 113, 100, 47         # Victron Orion-Tr 12/12-9 (ORI121210110), datasheet (width × height × depth)
FAN_CONV_X, FAN_CONV_Z = {"A": 2100, "B": 1868}, 1712     # each converter's −X edge · their bottom, terminals down
FAN_CONV_HOLE_W, FAN_CONV_HOLE_H = 98.3, 83.9             # mounting-hole spacing, SCALED off the maker's photo — drill to the unit
FAN_CONV_FOOT_T = 3                                       # its mounting ears, scaled
FAN_CONV_TERM = {"OUT+": 20.3, "OUT-": 30, "IN-": 40, "IN+": 49.6, "REM-": 59.5, "REM+": 69.7}   # terminals from the −X edge, scaled off the photo
FAN_CONV_TERM_YD = 22                                     # ... and off the board's face, scaled
FAN_CONV_LED = (12.6, 23.9)                               # its green on/off light: from the −X edge · above the bottom (scaled)
FAN_HOLD_L, FAN_HOLD_W, FAN_HOLD_BASE = 50, 17.2, 12      # Littelfuse FHAC0002ZXJ in-line ATO fuse holder: length, width, base (datasheet)
FAN_HOLD_COVER_L, FAN_HOLD_COVER_H = 21.2, 20             # its cover, closed over the fuse (datasheet)
FAN_HOLD_YD = 124.5                                       # the holders' and output wires' line in front of the member
FAN_HOLD_AT = {"A": (2068, FAN_HOLD_YD, 1735), "B": (2044, FAN_HOLD_YD, 1735)}   # lower end of each holder, upright between the converters, fuse toward the room
assert FAN_CONV_Z - MPPT_Z - MPPT_H >= MPPT_AIR
assert all(FAN_CONV_X[c] + FAN_CONV_W < FAN_CONV_X[d] for c, d in (("B", "A"),)) and FAN_CONV_Z + FAN_CONV_H < EP_LIP_TOP_R
assert WS6_L - FAN_CONV_FOOT_T < EQPANEL_T
# The two fans' switches: 8002K71 toggles through a 3mm steel plate over a window in the fascia, under the pump switch and well clear of the E-stop.
FAN_SW_AT, FAN_SW_DX = (1915, 985), 20                    # middle of the plate (X, Z) · each toggle's center this far either side: A at the left as you face it
FAN_SW_PLATE_W, FAN_SW_PLATE_H, FAN_SW_PLATE_T = 84, 60, 3
FAN_SW_WINDOW_W, FAN_SW_WINDOW_H = 64, 36                 # the opening behind it
assert FAN_SW_PLATE_T <= 3.3 and 2 * FAN_SW_DX + TOGGLE_BODY_W + 4 <= FAN_SW_WINDOW_W and TOGGLE_BODY_H + 4 <= FAN_SW_WINDOW_H and 2 * FAN_SW_DX > TOGGLE_BODY_W + 4
# Five hoods of thin sheet keep the panel's lights off the film (electrical Sheet 12). Lengths are over the outside of the bends. The lights' places are scaled
# off the makers' pictures, so the hoods are cut after the units arrive, from the real ones.
HOOD_T, HOOD_BEND_R = 1.02, 1.0                           # 0.040in 5052-H32 · inside bend radius
HOOD_BEND_OFF = round(2 * (HOOD_BEND_R + HOOD_T) - math.pi / 2 * (HOOD_BEND_R + 0.42 * HOOD_T), 1)   # 1.8 — what a blank loses at each 90° bend
HOOD_TAPE_T, HOOD_TAPE_W = 1.1, 12.7                      # 3M VHB 5952, 0.045 × 1/2in
HOOD_LIP = 12                                             # the lip that carries the tape; with its wall's edge, as wide as the tape
HOOD_POCKET = (24, 22, 12, 26)                            # width · depth off the case · below the light · above it (open top)
HOOD_COLLAR_X, HOOD_COLLAR_YD, HOOD_COLLAR_H = (INVERTER_X + 112, INVERTER_X + 137), (75, 91), 23   # between its on/off switch, the case's edge and the AC cord
HOOD_SCREEN_X, HOOD_SCREEN_Z, HOOD_SCREEN_BACK = (SHORE_CHG_X + 1, 132), (690, 875), 28     # x, width · its height range, 25mm of it behind the fascia · the side bent back
HOOD_SCREW_X, HOOD_SCREW_Z = (1890, 1950), 862            # #10 × 1in from the room through the fascia: undone, the fascia comes off and the screen stays behind the outlet box
HOOD_SCREW_PILOT = 3.6                                    # in the screen: the screw cuts its own thread
assert HOOD_SCREEN_Z[1] - (EP_H_LO - 300) == 25 and WS10_L - EQPANEL_T - HOOD_T > 5
assert EP_FACE_YD + INV_LED_YD - 2.75 - HOOD_T > HOOD_COLLAR_YD[0] and EP_FACE_YD + INV_LED_YD + 2.75 + HOOD_T < HOOD_COLLAR_YD[1]
# The main fuse (5191) bolts to pack 1's + post; the battery shelf has a slot over it, so the nut, cable end and fuse lift off from above.
BA_SHELF_FUSE_SLOT = (1862, 1912, 49, 149)        # x0, x1, Yd0, Yd1
assert EP_FACE_YD + INV_FOOT_T + M5_WASHER_T - WS6_L > 1.5, "EP gear screws: tip inside the 18mm ply"
MPPT_SCREW_BITE = round(SMS14_L - MPPT_FOOT_T - MPPT_PLATE_T, 2)   # 12.88 — #14 thread in the cross-member, through the foot and the sheet
assert 10 <= MPPT_SCREW_BITE <= EQPANEL_T - 3 and SMS14_D < 8 < SMS14_HEAD_D, "solar charger screws: thread in the ply, head over its 8mm slots"
# One 1in cam-buckle strap round each pack at mid-height, through 2 slots in the backboard; 2mm grooves in the lip and the board's back take its thickness.
BA_STRAP_W, BA_STRAP_T, BA_STRAP_GROOVE = 25.4, 1.5, 2     # strap thickness ASSUMED
BA_STRAP_Z = tuple(z + (BA_H_HI - BA_H_LO) / 2 for z in (BA_H_LO, BA_STACK_Z2))     # 266.5, 547.5
BA_STRAP_SLOT_H = 28
BA_STRAP_SLOTS = ((BA_X - BA_STRAP_GROOVE, BA_X + 3), (BA_X + BA_PACK_W - 2, BA_X + BA_PACK_W + 3))   # X spans: 1833–1838, 1971–1976
assert BA_STRAP_SLOTS[1][1] < CONTACTOR_BLOCK[0], "strap slot under the contactor block"
assert EP_CLIP_BITE <= EQPANEL_T - 3, "EP clip screws: tip at least 3mm inside the 18mm ply"
assert EP_CLIP_SCREW_IN - SMS14_HEAD_D / 2 > STEEL_ANGLE_T + 3 and STEEL_ANGLE_LEG - EP_CLIP_SCREW_IN - SMS14_HEAD_D / 2 > 3, "EP clip screw heads on the 1in leg"
assert EP_CLIP_LIP_DZ - SMS14_HEAD_D > 3 and EP_CLIP_L / 2 - EP_CLIP_LIP_DZ >= 1.3 * SMS14_D, "EP clip screw spacing"
BV05_X             = PH_X - 150   # BV-05 selector + BV-06 on/off riser X on the pinhole wall — 150mm toward the EP of the pinhole centerline, clear of the tray-sump suction riser

# Two risers stand where the wall folds away behind them, so their blocks' first layer reaches sideways to a flat:
# (X from, X to, the studs' X). TAP-01's top one stops short of the chem shelf, whose end lip folds up to 9mm off the wall.
TAP_CLIP_ZS, BV05_CLIP_ZS = (250, 550, 850, 1150), (300, 500)          # BV-05's third clip follows BV-06


def wall_clip_strip(x, z):
    """The first layer of the clip block at height z on the riser at x."""
    left = CONTAINER_FLAT_X - 5 * CONTAINER_CORR_PITCH
    if x == BV05_X:
        return BV05_X - 47, CONTAINER_FLAT_X + CONTAINER_CORR_VALLEY / 2, (CONTAINER_FLAT_X - 22, CONTAINER_FLAT_X + 16)
    if z > SHELF_H:
        return left - 35, SHELF_X_L - 12, (left - 19, left + 19)
    return left - 25, left + CONTAINER_CORR_PITCH + 25, (left, left + CONTAINER_CORR_PITCH)


for _x, _zs in ((TAP_X, TAP_CLIP_ZS), (BV05_X, BV05_CLIP_ZS)):
    for _z in _zs:
        _a, _b, _studs = wall_clip_strip(_x, _z)
        assert all(on_inner_flat(q, CLIP_STUD_POCKET_D / 2) and _a + 15 <= q <= _b - 15 for q in _studs), "clip strip: a stud misses its flat or stands at the strip's end"
BV05_YD            = 0           # BV-05 spray selector on pinhole wall (Yd=0) — reserved (spec; not yet drawn)
BV05_Z             = 700         # BV-05 spray selector (Blue/Brown) height on the pinhole wall (mm AFF) — below the pinhole assembly (Z1024+)
BV06_Z             = 900         # BV-06 spray on/off height (mm AFF), directly above BV-05 on the same riser — waist height from the walkway deck
PROC_TRAY_SUMP_W   = 180        # center pickup well width in X (mm) — a local well at the gutter low point
#   (X=PROC_TRAY_DRAIN_X); hosts the brown P-04 suction strainer, well bottom on the container floor (Z0).
PROC_TRAY_SUMP_D   = 100        # pickup well extent in Yd (mm)
PROC_TRAY_PICKUP_YD = PROC_TRAY_DRAIN_YD + 31    # = 111 — sump foot-valve center Yd in the well (Yd80–180); the P-04 suction rises here, one elbow pair in front of its lane on the wall
PROC_TRAY_SUMP_Z   = 20         # floor height above the container floor at the near rim (mm) — the gutter + pressed well fit below it
SUMP_SUCTION_WALL_RUN_Z = 230   # P-04 suction along-wall horizontal height (mm) — ABOVE the near-walkway
                                # cantilever wall-plates (top Z200); the suction rises to this up the wall
                                # before running +X to P-04. SHARED by the 3D routing + the pinhole-wall
                                # elevation (single source so the 2D and 3D sump paths can't drift).
# The snap clip beside the suction's top elbow opens upward, so that the pipe lifts for the strainer: it stands on a ledge of 18mm ply, edge-screwed and
# glued to the back layer that the wall stud holds. Ledge width along the pipe, its front's Yd, and the two screws from behind, each side of the middle.
SNAP_LEDGE_W, SNAP_LEDGE_YD, SNAP_LEDGE_SCREW = 40, 64, 11

# ── Muslin in the tray — cut to the FRAME (MUSLIN_CUT_*, above); it must still wash flat in the tray, clear of
# the rims AND the near-rim sump well (asserted below).
MUSLIN_TRAY_CLEAR = 50                                                       # wash clearance, each edge (mm)
MUSLIN_YD_NEAR = PROC_TRAY_DRAIN_YD + PROC_TRAY_SUMP_D + MUSLIN_TRAY_CLEAR   # = 230mm — clears the sump well (Yd80..180)
MUSLIN_YD_FAR  = MUSLIN_YD_NEAR + MUSLIN_CUT_H                               # the frame-sized muslin laid flat from the near edge
assert MUSLIN_CUT_W <= PROC_TRAY_W - 2 * MUSLIN_TRAY_CLEAR and MUSLIN_YD_FAR <= PROC_TRAY_YD_FAR - MUSLIN_TRAY_CLEAR, "muslin no longer washes flat in the tray"
MUSLIN_AREA_SQFT = round(MUSLIN_CUT_W * MUSLIN_CUT_H / 1e6 * 10.7639)       # = 86 sq ft (captured print)

# ── Muslin magnetic mount (2026-12-02): magnets hold the muslin, which sits MUSLIN_FRAME_INSET inside the frame ──
# Rubber-faced magnetic-receptive strip (rubber + iron oxide sheet, cut to 2in) is bonded to the ACM face under
# all FOUR muslin edges; threaded, powder-coated-case ceramic disc magnets (knob on the stud) press the muslin onto it. Rubber strip + coated case keep bare steel out of the
# sensitizer. Face-mounted, nothing wraps the frame edge, so the bottom (walkway) edge is held too.
MAG_SPACING  = 150      # magnet pitch along each edge (mm)
MAG_D        = 42       # magnet OD (mm) — ceramic C8 in a powder-coated steel case, McMaster 5819K127 (21 lbf)
MAG_H        = 9        # magnet case thickness (mm) — standing proud of the muslin, before the stud + knob
MAG_STUD_L   = 10       # M6 × 1 stud length (mm) — the handling knob screws on
MAG_STUD_D   = 6        # stud thread (mm), M6
MAG_KNOB_W   = 29       # two-arm knob span (mm) — McMaster 65035K26, M6 × 1 blind thread 12mm deep
MAG_STUD     = (6, 10)  # the magnet's stud: M6 x 1, 10mm long (5819K127 drawing)
MAG_KNOB_DEEP = 12      # the knob's blind thread (65035K26 drawing)
MAG_KNOB_L   = 19       # knob length (mm) — seats on the magnet; magnet + knob = MAG_H + MAG_KNOB_L proud
MAG_INSET    = 19       # magnet center inboard of the muslin edge (mm) — centered on the strip (MAG_TAPE_W/2 − MAG_TAPE_OUT = 50/2 − 6)
MAG_TAPE_W   = 50       # receptive strip width (mm) — cut across the 24-3/8in sheet (the 42mm face sits on it)
MAG_TAPE_T   = 0.76     # receptive sheet thickness (mm) — 0.03in, McMaster 1086N12
MAG_TAPE_OUT = 6        # tape runs this far outboard of the muslin edge (cutting/placement tolerance)
MAG_N_LONG   = MUSLIN_CUT_W // MAG_SPACING + 1       # per top/bottom edge = 28
MAG_N_SHORT  = MUSLIN_CUT_H // MAG_SPACING + 1 - 2   # per side, corners counted on top/bottom
MAG_N_TOTAL  = 2 * MAG_N_LONG + 2 * MAG_N_SHORT
MAG_TAPE_LEN = 2 * (MUSLIN_CUT_W + MUSLIN_CUT_H)     # the four edges

# ── Tray floor surface — SINGLE SOURCE for the raised, Yd-sloped basin ────────
# The basin floor is NOT flat at Z0.  Its near edge is RAISED to Z=PROC_TRAY_SUMP_Z (the gutter and its
# pressed well fit below it), and from there it rises 1:200 in Yd only toward the far rim.  Every clearance
# (walkway deck, spray-bar carriage, corridor frame foot, hinged panel) is measured against tray_floor_z(x, yd)
# — the wheel track — or tray_sheet_z(x, yd) for the actual sheet near the gutter, NOT a flat Z0.
PROC_TRAY_FLOOR_Z_LOW = PROC_TRAY_SUMP_Z          # = 20mm — floor top at the low (sump) corner
PROC_TRAY_SLOPE       = 1.0 / 200                  # fall per mm of plan run, EACH axis (1:200)

def tray_floor_z(x, yd):
    """Top-of-floor Z (mm) at plan position (x, yd) for the Yd-only 1:200 drainage slope.
    The surface is LEVEL across X and falls from the far rim (high) to the NEAR rim (low,
    Z=PROC_TRAY_FLOOR_Z_LOW).  Level-across-X keeps the rigid spray beam (which rides the
    floor) level so it clears the level walkway arms.  Lateral drainage is handled OFF the
    surface by the near-rim gutter, which falls inward to a single center pickup — see
    the gutter block below and tray_gutter_floor_z().  The pan is rigid, so the rim top tilts
    with it: use tray_rim_top_z(x, yd)."""
    dyd = yd - PROC_TRAY_YD_NEAR          # 0 at the near/low rim, +D toward the far rim
    return PROC_TRAY_FLOOR_Z_LOW + dyd * PROC_TRAY_SLOPE

def tray_on_middle(x):
    """Whether the MIDDLE panel is the sheet on top at X: between the two end panels' cut edges."""
    return PROC_TRAY_SEAMS_X[0][1] < x < PROC_TRAY_SEAMS_X[1][0]

def tray_rim_top_z(x, yd):
    """Top-of-rim Z (mm) — each pan panel's 50mm wall rides on its own sloped floor (the middle panel's stands PROC_TRAY_LAP_DROP lower)."""
    return tray_floor_z(x, yd) + PROC_TRAY_RIM - (PROC_TRAY_LAP_DROP if tray_on_middle(x) else 0)

# Convenience extremes (for labels / quick clearance checks):
PROC_TRAY_FLOOR_Z_HIGH = PROC_TRAY_FLOOR_Z_LOW + PROC_TRAY_D * PROC_TRAY_SLOPE  # far rim ≈ 31mm (Yd-only fall)

# ── Near-rim collection gutter — self-draining to a SINGLE center pickup ──────────
# The Yd-only surface sheets to the near rim; a gutter along the near rim collects it and falls
# INWARD (from both ends) to one center pickup at X=PROC_TRAY_DRAIN_X.  The gutter is a press-brake
# OFFSET (joggle) of constant depth PROC_TRAY_GUTTER_OFFSET in each pan panel; the middle panel lies PROC_TRAY_LAP_DROP
# lower than the two end panels, so each seam lap is a weir: the water runs off the upper sheet's edge and never climbs.  Its fall comes from a
# tapered HDPE gutter shim beneath it, and the 16 ga sheet flexes to follow, so the floor edge beside
# the gutter dips with it toward the center and blends back to the Yd slope over PROC_TRAY_DIP_BLEND
# (tray_sheet_z).  At the tray ends the floor edge is the level Yd slope (where the carriage wheels run,
# on the gutter bridges).  A shallow well is PRESSED below the gutter low point, its bottom on the
# container floor (Z0).  See generate_tray_slope_diagram.py.
PROC_TRAY_GUTTER_W        = 100     # gutter width in Yd (mm) — the offset band along the near rim
PROC_TRAY_GUTTER_OFFSET   = 4       # brake offset depth (mm), constant along each panel — gutter floor below the floor edge
PROC_TRAY_LAP_DROP        = 3       # the middle panel, floor and gutter, lies this far below the end panels (mm): one sheet + the silicone bed + 0.5 for building errors
PROC_TRAY_GUTTER_FLOW     = 4       # depth of the water running over the seam laps with the spray jets on (mm), a plain-channel sum
PROC_TRAY_GUTTER_FALL     = 400     # the gutter falls 1:PROC_TRAY_GUTTER_FALL inward (each side → center); 1:400 leaves depth for the pressed well
PROC_TRAY_GUTTER_SLOPE    = 1.0 / PROC_TRAY_GUTTER_FALL
_GUTTER_RUN_MAX           = max(PROC_TRAY_DRAIN_X - PROC_TRAY_X_L, PROC_TRAY_X_R - PROC_TRAY_DRAIN_X)   # 2243mm — the longer end→pickup run
PROC_TRAY_GUTTER_Z_END    = round(tray_floor_z(PROC_TRAY_X_R, PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W) - PROC_TRAY_GUTTER_OFFSET, 2)   # 16.5 — gutter floor at the (right) tray end
PROC_TRAY_GUTTER_Z_CENTER = round(PROC_TRAY_GUTTER_Z_END - PROC_TRAY_LAP_DROP - _GUTTER_RUN_MAX * PROC_TRAY_GUTTER_SLOPE, 2)          # ≈ 7.9 — at the pickup
PROC_TRAY_SHEET_T         = 1.5     # pan sheet: 16 ga (0.0598in) 304 SS (parts tray-ss-sheet)
PROC_TRAY_WELL_DEPTH      = round(PROC_TRAY_GUTTER_Z_CENTER - PROC_TRAY_SHEET_T, 1)   # ≈ 6.4 — pressed well below the gutter low point, bottom on Z0
PROC_TRAY_SEAM_BED        = 1.0     # silicone between the two sheets of a seam lap (mm)
PROC_TRAY_SHIM_THICK_L    = 920     # the outer end of each gutter shim, thicker than ½in HDPE: a ⅛in strip bonded under it (mm)
PROC_TRAY_GUTTER_W_END    = PROC_TRAY_GUTTER_W - (PROC_TRAY_SHEET_T + PROC_TRAY_SEAM_BED)   # 97.5 — end panels: their step nests outside the middle panel's, one sheet + the bed nearer the rim
PROC_TRAY_LAP_CLIMB       = 60      # X run (mm) over which an end panel's flat sheet bends down PROC_TRAY_LAP_DIP onto the lap (no joggle)
PROC_TRAY_LAP_DIP         = PROC_TRAY_LAP_DROP - PROC_TRAY_SHEET_T - PROC_TRAY_SEAM_BED   # 0.5 — so the lap still falls when the shims are a little off
assert PROC_TRAY_LAP_DIP > 0, "the end panels climb onto the seam lap: it dams the gutter"
PROC_TRAY_DIP_BLEND       = 500     # Yd run (mm) over which the floor edge's dip beside the gutter blends back to the level Yd slope

def tray_gutter_w(x):
    """Gutter width (mm) of the panel on top at X: the end panels' step is bent nearer the rim than the middle panel's."""
    return PROC_TRAY_GUTTER_W if tray_on_middle(x) else PROC_TRAY_GUTTER_W_END


def tray_gutter_floor_z(x, middle=None):
    """Gutter floor Z (mm) along the near rim — falls inward (PROC_TRAY_GUTTER_SLOPE) from each end to the center pickup, and drops
    PROC_TRAY_LAP_DROP at each seam onto the middle panel. `middle` picks the panel under a lap; by default the sheet on top."""
    cx = PROC_TRAY_DRAIN_X
    return PROC_TRAY_GUTTER_Z_CENTER + abs(x - cx) * PROC_TRAY_GUTTER_SLOPE + (0 if (tray_on_middle(x) if middle is None else middle) else PROC_TRAY_LAP_DROP)


def tray_sheet_z(x, yd, middle=None):
    """Top of the pan SHEET (mm) at (x, yd): the gutter (+ pressed well) along the near rim, and the floor whose
    edge follows the gutter offset down toward the pickup, blending back to tray_floor_z over PROC_TRAY_DIP_BLEND. The middle
    panel lies PROC_TRAY_LAP_DROP lower; `middle` picks the panel under a lap, by default the sheet on top.
    tray_floor_z stays the level-across-X wheel track (the rigid spray beam rides it at the tray ends)."""
    yg = PROC_TRAY_YD_NEAR + PROC_TRAY_GUTTER_W
    if yd <= yg:
        if abs(x - PROC_TRAY_DRAIN_X) <= PROC_TRAY_SUMP_W / 2 and yd <= PROC_TRAY_YD_NEAR + PROC_TRAY_SUMP_D:
            return PROC_TRAY_SHEET_T
        return tray_gutter_floor_z(x, middle)
    drop = PROC_TRAY_LAP_DROP if (tray_on_middle(x) if middle is None else middle) else 0
    dip = tray_floor_z(x, yg) - drop - (tray_gutter_floor_z(x, middle) + PROC_TRAY_GUTTER_OFFSET)
    return tray_floor_z(x, yd) - drop - max(0.0, dip) * max(0.0, 1 - (yd - yg) / PROC_TRAY_DIP_BLEND)

# ── Pan panels — 3 sheets, field-bolted at 2 shingle laps (2026-12-20; re-split for 60in sheets 2026-12-23) ──
# Each panel is one 60 × 120in 304 sheet blank (the 120in length runs in Yd across the near/far rims); 72in-wide 16 ga
# is rarely stocked. All three BLANKS are the same width: an end panel's blank also carries its folded side rim, so the
# end panels are a rim narrower on the floor than the middle one. 2 laps keep both seams clear of the pickup well. In the
# gutter the water runs toward the well, so each END panel laps OVER the middle one (the middle panel goes down first).
# On the floor the fall runs ALONG the seams. The middle panel lies PROC_TRAY_LAP_DROP lower, so in the gutter the water drops off each lap's edge.
PROC_TRAY_PANEL_N       = 3
PROC_TRAY_SEAM_LAP_MIN  = 40
PROC_TRAY_SHEET_STOCK   = (60 * 25.4, 120 * 25.4)   # 304 sheet as purchased, W × L (mm)
PROC_TRAY_SHEET_TRIM    = 6                         # shear allowance to square a blank off the mill edge (mm)
_tray_blank0            = math.ceil((PROC_TRAY_W + (PROC_TRAY_PANEL_N - 1) * PROC_TRAY_SEAM_LAP_MIN + 2 * PROC_TRAY_RIM) / PROC_TRAY_PANEL_N)
PROC_TRAY_BLANK_W       = _tray_blank0 + (PROC_TRAY_PANEL_N * _tray_blank0 - 2 * PROC_TRAY_RIM - PROC_TRAY_W) % (PROC_TRAY_PANEL_N - 1)   # 1511 — every blank (whole-mm laps)
PROC_TRAY_PANEL_W_END   = PROC_TRAY_BLANK_W - PROC_TRAY_RIM   # 1461 — an end panel's floor (its blank also folds the side rim)
PROC_TRAY_PANEL_W_MID   = PROC_TRAY_BLANK_W                   # 1511
PROC_TRAY_PANEL_WS      = (PROC_TRAY_PANEL_W_END,) + (PROC_TRAY_PANEL_W_MID,) * (PROC_TRAY_PANEL_N - 2) + (PROC_TRAY_PANEL_W_END,)
PROC_TRAY_SEAM_LAP      = (sum(PROC_TRAY_PANEL_WS) - PROC_TRAY_W) / (PROC_TRAY_PANEL_N - 1)                # 42
PROC_TRAY_PANEL_X0      = tuple(PROC_TRAY_X_L + sum(PROC_TRAY_PANEL_WS[:k]) - k * PROC_TRAY_SEAM_LAP
                                for k in range(PROC_TRAY_PANEL_N))   # each panel's left edge (container X)
PROC_TRAY_SEAMS_X       = tuple((PROC_TRAY_PANEL_X0[k], PROC_TRAY_PANEL_X0[k] + PROC_TRAY_SEAM_LAP)
                                for k in range(1, PROC_TRAY_PANEL_N))     # each lap's X extent (container X)
PROC_TRAY_BLANK_D       = PROC_TRAY_D + 2 * PROC_TRAY_RIM   # 2300 — flat blank in Yd (near + far rims folded up)
assert all(x + PROC_TRAY_SHIM_W < a or x > b for x in PROC_TRAY_SHIM_XS for a, b in PROC_TRAY_SEAMS_X), "a slope shim sits under a seam's bolts"
assert PROC_TRAY_SEAM_LAP >= PROC_TRAY_SEAM_LAP_MIN and PROC_TRAY_SEAM_LAP == int(PROC_TRAY_SEAM_LAP)
assert PROC_TRAY_BLANK_W + PROC_TRAY_SHEET_TRIM <= PROC_TRAY_SHEET_STOCK[0] and PROC_TRAY_BLANK_D <= PROC_TRAY_SHEET_STOCK[1]
assert all(b < PROC_TRAY_DRAIN_X - PROC_TRAY_SUMP_W / 2 or a > PROC_TRAY_DRAIN_X + PROC_TRAY_SUMP_W / 2 for a, b in PROC_TRAY_SEAMS_X), "a seam lap runs through the pickup well"
# Seam bolts (M6×16 316, head up, 18-8 washer + nyloc under): one in the gutter floor, the rest in a row from clear of the
# gutter offset to the far rim. Yd measured from the near rim.
PROC_TRAY_SEAM_BOLT_GUTTER = PROC_TRAY_GUTTER_W // 2   # 50 — the gutter bolt (clamps the gutter lap where the water runs)
PROC_TRAY_SEAM_BOLT_Y0     = 140                       # first floor bolt, clear of the offset bend
PROC_TRAY_SEAM_BOLT_Y1     = PROC_TRAY_D - 110         # 2090 — last, 110 off the far rim
PROC_TRAY_SEAM_BOLT_N_FLOOR = 11
PROC_TRAY_SEAM_BOLT_YDS = (PROC_TRAY_SEAM_BOLT_GUTTER,) + tuple(
    PROC_TRAY_SEAM_BOLT_Y0 + i * (PROC_TRAY_SEAM_BOLT_Y1 - PROC_TRAY_SEAM_BOLT_Y0) / (PROC_TRAY_SEAM_BOLT_N_FLOOR - 1)
    for i in range(PROC_TRAY_SEAM_BOLT_N_FLOOR))       # 12 per seam: 50, 140, 335 … 2090 (195 pitch)
PROC_TRAY_SEAM_BOLT_N   = len(PROC_TRAY_SEAM_BOLT_YDS) * (PROC_TRAY_PANEL_N - 1)   # 24
PROC_TRAY_SEAM_BOLT_EDGE = 20                          # bolt row in from the over-panel's cut edge
SS304_RHO_KG_M3         = 7930                         # 304 stainless density (kg/m³) — 7.93 g/cm³
PROC_TRAY_PAN_AREA_M2   = round(PROC_TRAY_PANEL_N * PROC_TRAY_BLANK_W * PROC_TRAY_BLANK_D / 1e6, 2)   # 10.43 — the flat blanks, rims + dog-ears included
PROC_TRAY_PAN_KG        = round(PROC_TRAY_PAN_AREA_M2 * PROC_TRAY_SHEET_T / 1000 * SS304_RHO_KG_M3)   # 124 — empty pan; HDPE shims, gutter bridges and seam bolts excluded (~2 kg)

# ── Water throughput — prints per resupply (COMPUTED, never transcribed) ──────
# "~15 prints per resupply" (and the ~30 gal/print, ~114 L/print figures derived from it)
# is restated across the docs and was independently re-declared in calculate_energy_budget.py. Rather
# than copy any of those literals, derive them here from named inputs so they can't drift. The chain
# mirrors water-system-report.md §"Per-print water requirement" / §"Storage capacity vs. print count"
# EXACTLY, including the per-wash rounding (15.2 gal ≈ 15 gal), so every
# downstream published number stays stable:
#   tray flood at TRAY_FLOOD_DEPTH_MM over the real footprint -> ~15.2 gal, ROUNDED to 15 gal/wash
#   wash 1 recycles Brown; washes 2 + 3 draw clean Blue -> BLUE_WASHES_PER_PRINT × 15 = 30 gal
#   usable Blue supply / Blue-per-print -> prints between resupply runs (floor)
# facts.yml references PRINTS_PER_RESUPPLY via `constant:`; energy-budget imports these (one source).
L_PER_GAL             = 3.78541
BLUE_SUPPLY_L         = 1800    # usable clean-water (Blue) volume — 2× 900L gravity fill (~476 gal)
BLUE_FILL_PER_TOTE_L  = BLUE_SUPPLY_L // 2    # = 900L gravity fill per Blue tote (a FILL LEVEL, not the 1000L tote size)
MAX_BLUE_FILL_PER_TOTE_L = 950                  # optional topped-up Blue fill per tote (~1,900L total) — weight report max-fill study
TRAY_FLOOD_DEPTH_MM   = 6       # one process flood depth (¼") over the tray footprint
TRAY_FLOOD_L          = round(PROC_TRAY_W * PROC_TRAY_D * TRAY_FLOOD_DEPTH_MM / 1e6)   # 57 — one flood over the footprint (L)
PROC_TRAY_OPERATING_KG = PROC_TRAY_PAN_KG + TRAY_FLOOD_L   # 181 — pan + one flood (water 1 kg/L)
BLUE_WASHES_PER_PRINT = 2       # wash 1 recycles Brown (the leaching wash); washes 2 & 3 draw Blue
TRAY_FLOOD_GAL        = round(PROC_TRAY_W * PROC_TRAY_D * TRAY_FLOOD_DEPTH_MM / 1e6 / L_PER_GAL)  # 15.2 → 15 (injected via facts.yml tray_flood_gal)
BLUE_PER_PRINT_GAL    = BLUE_WASHES_PER_PRINT * TRAY_FLOOD_GAL   # = 30 gal net Blue/print (injected via facts.yml blue_per_print_gal)
BLUE_PER_PRINT_L      = BLUE_PER_PRINT_GAL * L_PER_GAL           # ≈ 114 L
BLUE_PER_PRINT_L_R    = round(BLUE_PER_PRINT_L)                 # = 114 L (injected via facts.yml blue_per_print_l)
PRINTS_PER_RESUPPLY   = int(BLUE_SUPPLY_L / BLUE_PER_PRINT_L)    # = 15
WASHES_PER_PRINT      = 3       # three wash baths per print (1 Brown-recycled, 2 & 3 Blue)
PRINTS_NO_RECYCLE     = int(BLUE_SUPPLY_L / (WASHES_PER_PRINT * TRAY_FLOOD_GAL * L_PER_GAL))  # = 10 (injected via facts.yml prints_no_recycle)
RECYCLE_SUPPLY_GAIN_PCT = round((WASHES_PER_PRINT / BLUE_WASHES_PER_PRINT - 1) * 100)      # = 50 (injected via facts.yml recycle_supply_gain_pct)
IBC_NOMINAL_GAL       = 275     # US 48×40 caged tote nominal size (Schütz Ecobulk MX 1000 is sold in the US as "275 gal")
IBC_NOMINAL_L         = round(IBC_NOMINAL_GAL * L_PER_GAL)   # = 1041 L brim volume
IBC_CAPACITY_L        = 1000    # design per-tote fill ceiling — held 41 L under the 275-gal brim
IBC_CAPACITY_MARGIN_L = IBC_NOMINAL_L - IBC_CAPACITY_L       # = 41 L
PRINTS_MAX_FILL       = int(2 * IBC_CAPACITY_L / BLUE_PER_PRINT_L)   # = 17 — both Blue totes filled to the brim (injected via facts.yml prints_max_fill)
BLUE_SUPPLY_GAL       = round(BLUE_SUPPLY_L / L_PER_GAL)         # = 476 gal (Blue supply in gallons) (injected via facts.yml blue_supply_gal)

# Water balance — of the Blue consumed per run, ~31 L/print is open-process loss (muslin carryout +
# evaporation + unrecovered residual; water-system-report §4); the rest is recovered into Brown+Waste.
# All COMPUTED so a supply/print change (e.g. the 1,600→1,800 L revision) re-derives them everywhere.
LOSS_PER_PRINT_L      = 31                                             # design est. — see water-system §3 (injected via facts.yml loss_per_print_l)
RECOVERED_PER_PRINT_L = round(BLUE_PER_PRINT_L) - LOSS_PER_PRINT_L     # ≈ 83 L recovered/print
RECOVERED_L           = PRINTS_PER_RESUPPLY * RECOVERED_PER_PRINT_L    # = 1245 L (Brown+Waste at exhaustion)
COLLECTION_FILL_L     = RECOVERED_L // 2                              # = 622 L per collection tote (injected via facts.yml collection_fill_l)
LOST_L                = PRINTS_PER_RESUPPLY * LOSS_PER_PRINT_L         # = 465 L lost over a run (injected via facts.yml lost_l)

# Sensitizer volume per print, and — for the Alternative Process ONLY (alternative-process.md; the
# design itself uses no dichromate) — the chromium it would put in the wash water. Ware dichromate is
# dosed as % w/v of the working sensitizer; the working volume is the sourced muslin coverage
# (240 ml/m²/print, two coats) over the active plane. The classification is run at the LOW dose
# (least chromium); evaporation, which would concentrate it, is not credited.
SENSITIZER_ML_PER_M2     = 240                                           # two wet-on-wet coats (sensitizer-trials T1)
SENSITIZER_ML_PER_M2_COAT_LO = 100                                       # plausible muslin coverage range per coat until T1
SENSITIZER_ML_PER_M2_COAT_HI = 180                                       #   measures it (sensitizer-trials; 120 is the sourced estimate)
SENSITIZER_L_PER_PRINT   = round(IMAGE_AREA_M2 * SENSITIZER_ML_PER_M2 / 1000, 1)   # = 2.2 L
SENSITIZER_PART_L        = round(SENSITIZER_L_PER_PRINT / 2, 2)                    # = 1.1 L each of Part A / Part B (mixed 1:1)
DICHROMATE_PCT_LO        = 0.1                                           # Ware baseline (0.1 g / 100 ml)
DICHROMATE_PCT_HI        = 0.4                                           # Alternative Process trial A1 upper
DICHROMATE_G_LO          = round(SENSITIZER_L_PER_PRINT * 10 * DICHROMATE_PCT_LO, 1)  # = 2.2 g/print
DICHROMATE_G_HI          = round(SENSITIZER_L_PER_PRINT * 10 * DICHROMATE_PCT_HI, 1)  # = 8.8 g/print
DICHROMATE_STOCK_PCT     = 20                                            # Ware's 20% w/v stock solution (avoids weighing powder per print)
DICHROMATE_STOCK_ML_LO   = round(DICHROMATE_G_LO * 100 / DICHROMATE_STOCK_PCT)       # = 11 ml stock/print
DICHROMATE_STOCK_ML_HI   = round(DICHROMATE_G_HI * 100 / DICHROMATE_STOCK_PCT)       # = 44 ml stock/print
CR_FRAC_DICHROMATE       = 2 * 51.996 / 252.07                           # Cr share of (NH4)2Cr2O7 by mass = 0.413
CR_G_LO                  = round(DICHROMATE_G_LO * CR_FRAC_DICHROMATE, 2)            # = 0.91 g Cr/print
CR_G_HI                  = round(DICHROMATE_G_HI * CR_FRAC_DICHROMATE, 2)            # = 3.63 g Cr/print
CR_TC_LIMIT_MG_L         = 5.0                                           # D007 (40 CFR 261.24) = CA STLC, Cr and Cr(VI)
CR_WASTE_MG_L_LO         = round(CR_G_LO * 1000 / RECOVERED_PER_PRINT_L, 1)          # = 11.0 mg/L
CR_WASTE_MG_L_HI         = round(CR_G_HI * 1000 / RECOVERED_PER_PRINT_L, 1)          # = 43.7 mg/L
CR_LIMIT_X_LO            = round(CR_WASTE_MG_L_LO / CR_TC_LIMIT_MG_L, 1)             # = 2.2× the limit
CR_LIMIT_X_HI            = round(CR_WASTE_MG_L_HI / CR_TC_LIMIT_MG_L, 1)             # = 8.7× the limit
CR_WASHOUT_BREAKEVEN_PCT = round(CR_TC_LIMIT_MG_L / CR_WASTE_MG_L_LO * 100)          # = 45 % washout reaches the limit
BROWN_PH_LO              = 6.5    # DV-01 accept band, low — filtered water at or above returns to the Brown buffer; the bottom of KDF-55's rated pH 6.5–8.5
BROWN_PH_HI              = 7.5    # DV-01 accept band, high — above it, filtered water goes to Waste; ferricyanide breaks down in alkaline water
WASH_L_PER_M2            = round(TRAY_FLOOD_GAL * L_PER_GAL / IMAGE_AREA_M2, 1)        # = 6.2 L/m² per wash — bench-test bath scale (sensitizer-trials T5; Alternative Process A2)
BROWN_IN_L_PER_PRINT     = round(2 * TRAY_FLOOD_GAL * L_PER_GAL - 2 * LOSS_PER_PRINT_L / WASHES_PER_PRINT)  # = 93 L washes 2–3 into Brown
BROWN_CR_MAX_G           = round(CR_TC_LIMIT_MG_L * BROWN_IN_L_PER_PRINT / 1000, 2)   # = 0.47 g Cr/print washes 2–3 may carry
BROWN_CR_MAX_PCT_LO      = round(BROWN_CR_MAX_G / CR_G_LO * 100)                       # = 52 % of the chromium at 0.1%
BROWN_CR_MAX_PCT_HI      = round(BROWN_CR_MAX_G / CR_G_HI * 100)                       # = 13 % at 0.4%
FIRST_PRINT_RECOVERED_L  = round(WASHES_PER_PRINT * TRAY_FLOOD_GAL * L_PER_GAL) - LOSS_PER_PRINT_L  # = 139 L (all-Blue first print)
CR_FIRST_PRINT_MG_L      = round(CR_G_LO * 1000 / FIRST_PRINT_RECOVERED_L, 1)        # = 6.5 mg/L
# Alternative Process: DV-02 sends wash 1 straight to IBC-4; washes 2–3 go to Brown. The open-process
# loss is shared evenly across the three washes.
WASH1_TO_WASTE_L         = round(TRAY_FLOOD_GAL * L_PER_GAL - LOSS_PER_PRINT_L / WASHES_PER_PRINT)  # = 46 L/print
WASTE_FILL_CR_L          = PRINTS_PER_RESUPPLY * WASH1_TO_WASTE_L                    # = 690 L IBC-4 over a run
BROWN_FILL_CR_L          = RECOVERED_L - WASTE_FILL_CR_L                             # = 555 L IBC-3 over a run
# Alternative Process — RCRA generator category by prints processed in one calendar month (waste ≈ 1 kg/L; 40 CFR 262.13).
# Both totes hazardous (Brown not yet measured) vs. IBC-4 alone (Brown measured below the limit).
PRINTS_SQG_MONTH         = math.floor(100 / RECOVERED_PER_PRINT_L) + 1               # = 2  (>100 kg)
PRINTS_LQG_MONTH         = math.ceil(1000 / RECOVERED_PER_PRINT_L)                   # = 13 (≥1,000 kg)
PRINTS_SQG_MONTH_W1      = math.floor(100 / WASH1_TO_WASTE_L) + 1                    # = 3
PRINTS_LQG_MONTH_W1      = math.ceil(1000 / WASH1_TO_WASTE_L)                        # = 22

# ── Perimeter walkway — removable grated sections around processing tray ─────
# 4 sections form a rectangular perimeter walk so the operator can access all
# working parts (valves, electrical panel, film plane, tilt-swing adjusters)
# without wading through the wet processing tray.
#
# Wall-cantilevered bracket design (rev 8, updated rev 9): triangular gusset
# brackets bolted to the container wall's inner flats (WALKWAY_BRACKET_XS).
# Each bracket is an 8mm steel plate right-triangle gusset: 150mm vertical leg
# bolted to wall rib, 300mm horizontal arm projecting inward, diagonal brace
# welded between.  Grating sits directly on bracket arms.  NO legs, NO beam,
# NO floor contact.  Entire tray interior is completely clear for film loading.
# Deck height 140mm (115mm bracket arm + 25mm grate) clears the 50mm tray rim.
# Material: molded GRP (fiberglass) grating, 15mm, vinyl-ester + grit top (all 4
# sections) — corrosion-proof in the chemistry zone; 15mm depth keeps the deck.
#
# Mounting varies by wall type:
#   Near/far walkways (long walls): brackets bolt to corrugated wall ribs.
#   Right walkway (IBC end):        cantilever rectangle (rev12, RWK_* block below) —
#       2 long beams + 2 end beams, picked up at mid-span by 2 arms off the IBC
#       corridor uprights; wall cleats + combined corner plates at the corners.
#       Zero tray contact.
#   Left walkway (cargo door end):  LIFT-OUT GRATE — no wall brackets.
#       Panel (hinged door) occupies the end wall at X=0 and SWINGS ~56° about
#       the pivot for transport.  The left walkway grate must be lifted out before the swing.
#       Left corners use butt joints (no miter) so near/far walkways start at
#       X=580 — clear of the door-end panel swing sweep.
#       Only the left walkway grate (X=280–580) is removed for transport; its floor-leg brackets stay.
#       Carried on 5 floor-standing CANTILEVER brackets (LEFT_WK_CANT_* block below):
#       posts on the bare container floor just outboard of the tray L edge, each arm
#       cantilevering 300mm over the tray to the grate inner edge (580); the drum-exit
#       span (Yd 800–1560) widens to 880 on 4×1 arms. Near/far ends butt-joint to the
#       near/far walkways. Zero processing tray contact — all supports outside or above the tray.
#       Right corners use standard 45° miters (no panel conflict).
WALKWAY_W       = 300    # walkway width (mm) — near/far grate depth (the wall arms reach WALKWAY_ARM_REACH = this + the wall gap)
WALKWAY_H       = 140    # deck height above floor (mm) = grate-underside Z115 + 25mm grate.
#       The 25mm MS-S-100 grate sits on the SAME Z115 arm (grate bottom Z115, deck top Z140).
#       The floor-leg cantilever arm (Z89.6–115, 1in deep) clears the 50mm tray rim AND the
#       spray-bar top (Z67.1 at the near rim, Z78.1 at the far rim) by ≥11.5mm. The tray, bath
#       and spray bar do NOT rise. Panel swing sweeps the bare Z115 brackets (walkway lifted out for
#       transport) → PANEL_FLOOR_GAP is NOT tied to this. Costs ~60mm film-plane bottom (was 130/15mm).
FAN_SW_REACH = FAN_SW_AT[1] - WALKWAY_H                    # 845 — the switches above the walkway deck
FAN_CONV_REACH = round((FAN_CONV_Z - WALKWAY_H) / 1000, 2) # 1.53m — the converters' terminals and voltage screws above it
assert 800 <= FAN_SW_REACH <= 1400
WALKWAY_GRATE_T = 25     # grating thickness (mm) — 1" McNichols MS-S-100 molded FRP (real product min; 15mm molded FRP doesn't exist, 2.60 lb/sf). Sits on the SAME Z115 arm → deck top 140.
WALKWAY_H_PREV  = 100    # original deck height (pre-lowering) — reserved (history; kept for reference)
WALKWAY_NEAR_LIFTOUT_X_R = WALKWAY_BRACKET_XS[1]   # 1052 — the NEAR deck's door-end piece (X580 to the left transition bracket)
                         # lifts out with the left walkway: the transport swing sweeps it to X≈896. The FAR deck is NOT swept.
# Wall-mounted cantilever brackets
WALKWAY_BOLT_GRATE_CLEAR = 25   # min clearance (mm) from the upper wall-bolt NUT bottom to the grate DECK top — the
                                # bolt is torqued before the grate drops in, so this is the deck-removed access margin
WALKWAY_BRACKET_UPPER_BOLT_Z = WALKWAY_H + WALKWAY_BOLT_GRATE_CLEAR + 10  # 175 — upper wall-bolt Z, SHARED by standard + widened brackets (2D sheets 2/7 + 3D _cantilever_parts). Bolt CENTER = grate top (WALKWAY_H) + clearance + 10 (M12 hex-nut circumradius, ruby_bolt 1.65·r6≈9.9) so the NUT bottom clears the deck by WALKWAY_BOLT_GRATE_CLEAR.
WALKWAY_BRACKET_H = WALKWAY_BRACKET_UPPER_BOLT_Z + 25  # 200 — bracket vertical leg height on wall (mm); holds the shared upper bolt with ≥1.5·D (25mm) top edge. Std + widened legs are now equal height.
WALKWAY_BRACKET_T = 5/16 * 25.4   # bracket plate thickness (mm) — 5/16in plate
# Hinged-panel bottom STEP — at the near/far side CORNER zones the swinging panel bottom sits ABOVE the
# BARE wall-cantilever bracket vertical legs so it clears them when the walkway grate is lifted out for
# transport. The transport swing is about the VERTICAL Ø89 pivot, so the panel bottom Z is static through
# the swing and any positive clearance over the leg TOP suffices. Held at 282 (82mm over the now-200mm leg) —
# DECOUPLED from WALKWAY_BRACKET_H: its 180→200 growth raised the upper WALL-BOLT for grate clearance, not
# the panel-leg clearance, so the panel must NOT step up with it. The max() guard only re-steps the panel up
# if a future leg comes within 50mm. Center zone (drum bay, Yd PANEL_CORNER_YD_L..R) stays at PANEL_FLOOR_GAP.
PANEL_FLOOR_GAP_SIDE = max(282, WALKWAY_BRACKET_H + 50)  # 282 — corner-zone stepped panel bottom (mm); see above
PANEL_BOTTOM_STEP    = PANEL_FLOOR_GAP_SIDE - PANEL_FLOOR_GAP                                  # corner step-up
# Fan B near corner — a SWINGING plywood mount band (carries the fan, travels with the leaf; FAN_B_BAND_*, after
# HP_CORNER_BAYS) and a FIXED plywood side part (stays on the pinhole side, floor-gap line → band top).
# Cantilever bracket ARM section — REDESIGNED to the US IBC/OSHA basis (60 psf + 300 lbf concentrated,
# IBC Table 1607.1; walkway_load.py). The as-drawn 8mm×10mm plate arm yielded at ~25 lbf; the governing
# case is the 300 lbf tip point load (M = 414 N·m std / 681 N·m widened). Arm DEPTH is capped at 25.4mm
# by the traveling spray bar (top Z67; arm underside Z89.6 clears it 22mm), so the widened bracket takes
# a WIDER section, not a deeper one (2026-08-19).
WALKWAY_BRACKET_ARM_W      = 50.8   # standard arm width in X (mm) — 2×1×0.120in steel tube (2in face); SF 2.03 on the 310mm cantilever (WALKWAY_ARM_REACH). Same stock as the left floor-leg + right RWK arms.
WALKWAY_BRACKET_ARM_W_WIDE = 76.2   # widened arm width in X (mm) — 3×1×0.120in tube (3in face); the 510mm cantilever (WALKWAY_ARM_REACH_WIDE) is deflection-governed (SF 1.80 strength, tip L/107 under the 300 lbf point).
WALKWAY_BRACKET_ARM_H      = 25.4   # arm depth in Z (mm) — 1in; spray-bar-capped (can't go deeper over the tray).
WALKWAY_BRACKET_ARM_T      = 3.05   # arm wall thickness (mm) — 0.120in
WALKWAY_BRACKET_ARM_Z0     = WALKWAY_H - WALKWAY_GRATE_T - WALKWAY_BRACKET_ARM_H  # 89.6 — arm underside (grate bottom Z115 − 25.4); clears the spray-bar top (Z67)
# Wall-cantilever bracket DETAIL blanks — single-sourced so the 3D builder
# (generate_walkway_model._cantilever_parts) AND the 2D fab sheets (View C reinforcing
# plate + sheet 7 bolt pattern) dimension the same part (Phase 1.2, 2026-08-18; these
# were duplicated 100/180/6 + gusset-70 literals in both files before promotion).
M12_CLR_D = 13.5        # M12 clearance hole Ø (mm) — ISO 273 medium; every walkway/steelwork M12 plate hole (2026-12-14)
WALKWAY_BRACKET_PLATE_W = 100       # interior mounting plate (bracket vertical leg) width (mm), standard bracket — the triangular bolt pattern
WALKWAY_BRACKET_PLATE_W_WIDE = 120  # widened-bracket mounting plate width (mm) — the 4-bolt rectangular pattern
# Exterior reinforcing plate (WW4, 2026-12-19): each bracket's bolt group sits on an outer-corrugation VALLEY (the inner
# flat its crush sleeves bear on), so a plate centered there that is one pitch + one crest wide spans BOTH neighboring
# outer crest flats in full — wherever the station falls on the wall — and the WW4 stitches (2 per crest, top + bottom
# edge) each get a whole crest flat. The upper bolts bend the plate between those crests, so its thickness follows the load
# (walkway_load.REINF_SF): 3/8in behind a standard bracket, 1/2in behind a widened one. Behind the folded near door, where the
# flush bolts and the door's gap rule 1/2in out, a taller 3/8in plate does it.
WALKWAY_WW4_STITCH_L = 50       # WW4 stitch-weld length (mm)
WALKWAY_WW4_STITCHES = 2        # stitches per crest (top + bottom plate edge)
WALKWAY_WW4_CRESTS = 2          # crests each plate is welded to
WALKWAY_REINF_W = CONTAINER_CORR_PITCH + CONTAINER_CORR_CREST   # 350 — exterior reinforcing-plate width (mm)
WALKWAY_REINF_Z0 = 10          # its bottom edge above the floor line (mm): clear of the container's bottom rail, so the lower WW4 can be made
WALKWAY_REINF_H = 8 * 25.4     # 8in flat bar · its height (mm)
WALKWAY_REINF_H_TALL = 10 * 25.4   # 10in flat bar — the one plate behind the folded near door
WALKWAY_REINF_T = 3/8 * 25.4   # 3/8in flat bar · its thickness (mm)
WALKWAY_REINF_T_WIDE = 1/2 * 25.4   # 1/2in flat bar — behind a widened bracket
WALKWAY_REINF_PAIR_W = WALKWAY_REINF_W + CONTAINER_CORR_PITCH   # 628 — one plate behind two brackets a single pitch apart (mm)


def behind_folded_door(x):
    """True where a wall fixing centered on station x is covered by a cargo door folded back along the side wall."""
    return x < CARGO_DOOR_FOLD_X1


def walkway_reinf_size(x, near):
    """(thickness, height) of the exterior plate behind the bracket at station x of the near or far wall."""
    if near and behind_folded_door(x):
        return WALKWAY_REINF_T, WALKWAY_REINF_H_TALL
    wide = near and WALKWAY_NEAR_WIDE_X_L <= x <= WALKWAY_NEAR_WIDE_X_R
    return (WALKWAY_REINF_T_WIDE if wide else WALKWAY_REINF_T), WALKWAY_REINF_H


def walkway_head_shims(reinf_t):
    """Shim washers under a bracket's hex heads: none behind the 1/2in plate, which takes up their length."""
    return 0 if reinf_t > WALKWAY_REINF_T else WALL_BOLT_HEAD_SHIMS


def walkway_reinf_span(x):
    """(x0, x1) of the exterior plate behind the bracket at station x, or None where the station before it, one wall pitch away,
    already carries it: two brackets one pitch apart share an outer crest, so they share one plate."""
    if x - CONTAINER_CORR_PITCH in WALKWAY_BRACKET_XS:
        return None
    last = x + CONTAINER_CORR_PITCH if x + CONTAINER_CORR_PITCH in WALKWAY_BRACKET_XS else x
    return x - WALKWAY_REINF_W / 2, last + WALKWAY_REINF_W / 2


def walkway_reinf_plates():
    """Every exterior plate as (near wall?, x0, x1, thickness, height)."""
    return [(near, *span, *walkway_reinf_size(x, near)) for near in (True, False) for x in WALKWAY_BRACKET_XS if (span := walkway_reinf_span(x))]


assert CONTAINER_CORR_CREST >= WALKWAY_WW4_STITCH_L, "a WW4 stitch no longer fits on one crest flat"
WALKWAY_GUSSET_REACH = 70    # gusset triangle reach from the wall face (mm) — < the 80mm tray-rim standoff so the gusset clears the rim
WALKWAY_BRACKET_BOLT_DX = 22        # wall-bolt X offset from CL (mm), both brackets — as far apart as the crush sleeves allow on one inner flat
assert WALKWAY_BRACKET_BOLT_DX + WALL_SLEEVE_OD / 2 <= CONTAINER_CORR_VALLEY / 2, "a bracket's crush sleeve runs off the inner flat"
WALKWAY_BRACKET_BOLT_Z_LO = 42       # standard bracket: lower-pair bolt Z (mm) — the 2 bolts flanking the gusset
WALKWAY_BRACKET_BOLT_Z_LO_WIDE = 35  # widened bracket:  lower-pair bolt Z (mm)
assert WALKWAY_BRACKET_BOLT_Z_LO_WIDE - WALKWAY_REINF_Z0 >= 2 * 12, "the lowest wall bolt is under 2 diameters from the exterior plate's edge"
# rev10: the panel + drum SWING ~56° about the pivot for transport and the swinging cage
# rides the Z130 floor gap — its underside passes OVER the Z115 door-end bracket tops, so
# NO walkway bracket is struck for transport (the old WALKWAY_BRACKET_DEMOUNT_X is retired).
# Right walkway (IBC end) — CANTILEVER RECTANGLE (rev 12).
# A closed 40×40×3mm SHS frame (2 long beams at X=4329/4629 + 2 end beams) picked
# up at mid-span by 2 arms cantilevering off the IBC corridor uprights (half-lapped
# where the long beams cross), on wall cleats at the left corners and combined
# corner plates (shared with the bottom film rail BR) at the right corners.  The
# geometry is single-sourced in src/models/generate_sketchup_model.py
# (right_walkway_cantilever() / fp_combined_corner_plate(), RWK_* constants) and the
# 2D plan in generate_walkway_diagram.py sheet3().  No floor contact, no roof
# penetrations.  The prior ceiling-hung bearer/hanger/ceiling-plate constants
# (WALKWAY_RIGHT_BEARER_*, _HANGER_*, _CEIL_*) are RETIRED.
# WALKWAY_RIGHT_W (the ACTUAL right-deck width, 245mm) is derived below with
# WALKWAY_RIGHT_X / _X_R — the right walkway is shortened to land on the combined-corner-plate
# face (F1, 2026-08-18), so it is no longer the same 300mm module as near/far.
# Near walkway (pinhole side): X=tray_L to tray_R, Yd=0 to WALKWAY_W
WALKWAY_NEAR_YD = 0                          # near edge against pinhole wall
# Far walkway (film plane side): X=tray_L to tray_R, Yd=C_WID-WALKWAY_W to C_WID
WALKWAY_FAR_YD  = C_WID - WALKWAY_W         # = 2062mm
# Left walkway (cargo door end): X=tray_L to tray_L+WALKWAY_W, Yd=0 to C_WID
# REMOVABLE — must be lifted out before the panel swings to its transport position.
# Supported by FLOOR-LEG CANTILEVER brackets on the cargo-door side (rev 2026-06-07,
# replaces the edge-beam-on-wall-seats): see the LEFT_WK_CANT_* block below + Sheet 5/6.
# Zero processing tray contact — all supports outside or above the tray/bath.
WALKWAY_LEFT_X  = PROC_TRAY_X_L             # = 280mm (starts at tray left edge; follows the 260 left rail)
WALKWAY_LEFT_SPAN = C_WID - 2 * WALKWAY_W   # = 1762mm — floor-leg span (outer edge)
# Left walkway DRUM-EXIT punch-out: the operator steps out of the revolving drum
# onto the left walkway over the drum-opening Yd span (WIDE_YD_L..R = 800..1560).
# The standard 300mm walkway (reach 580) gives too little landing there, so that
# span is deepened to 600mm (WIDE_REACH = 880) for a full step-out + margin. Clear
# of the door-end optical cone at this depth; the deeper section cantilevers ~300mm
# further over the tray on the wider 4×1 arms (3 of the 5 brackets land on it).
WALKWAY_LEFT_WIDE_W    = 600    # deepened walkway width here (mm) vs 300 normal
WALKWAY_LEFT_WIDE_YD_L = 800    # punch-out Yd start (near the drum opening)
WALKWAY_LEFT_WIDE_YD_R = 1560   # punch-out Yd end

# ── Left walkway support — FLOOR-LEG CANTILEVERS (rev 2026-06-07: supersedes the edge beam) ──
# A row of brackets bolted to the bare floor OUTSIDE the tray (X<280, leg CL ≈250): each = foot plate +
# vertical post (to the grate bottom) + a cantilever arm reaching IN under the grate, ABOVE the
# floor-level spray bar (possible only after the +50 walkway raise lifted the grate). Standard
# brackets carry the grate inner edge (X=580); brackets on the drum-exit punch-out (Yd 800-1560)
# get EXTENDED arms to X=880 (WIDE_REACH) so the widened section is supported, not cantilevered. Zero tray
# contact; only the grate lifts out for transport — the brackets stay bolted down. Validated in the cantilever-study exploration (retired 2026-06-07).
LEFT_WK_CANT_LEG_X    = WALKWAY_LEFT_X - 30           # leg centreline (bare floor, just outboard of the tray L edge = WALKWAY_LEFT_X)
LEFT_WK_CANT_LEG_YDS  = (250, 800, 1180, 1560, 2110)  # 5 brackets; 3 land on the punch-out (800/1180/1560)
LEFT_WK_CANT_POST     = 50.8  # post section (mm) — 2×2×0.120in steel SHS (#26 — 50mm nominal isn't stock, 2in is)
LEFT_WK_CANT_POST_T   = 1/4 * 25.4  # post wall thickness (mm): at the open top the arm pulls on the two side walls' ends
LEFT_WK_CANT_FOOT     = (165, 80, 5/16 * 25.4)  # foot plate L(X)×W(Yd)×T (mm), 5/16in plate — the post sits on its tray-side end; the 4 anchors stand door-side of it, clear of the post (X110–224.6)
# Foot LEFT edge DERIVED so the foot always sits under the post (inboard edge = post inboard edge; foot then runs outboard).
# Was hardcoded 38 (correct only while LEG_X=140); it got stranded when FP_X_L moved 150→260 (2026-08-11) cascaded LEG_X→250. (2026-08-16)
LEFT_WK_CANT_FOOT_X0  = round(LEFT_WK_CANT_LEG_X + LEFT_WK_CANT_POST / 2 - LEFT_WK_CANT_FOOT[0])   # ≈110; foot right edge ≈ post right edge, ~5mm clear of the tray L
LEFT_WK_CANT_FOOT_W_WIDE = 127  # the punch-out legs' foot, along Yd: 5in flat bar under their 4in post
LEFT_WK_CANT_CAP_T    = 1/4 * 25.4  # plate let into each post's open top, flush with it: it holds the two side walls apart against the arm's pull
LEFT_WK_CANT_CAP_WELD = 5     # its bevel weld all round, ground flush (WW13)
LEFT_WK_CANT_FOOT_BOLT_N = 4  # M12 bolts per foot, down into the floor-anchor sub-plate's tapped bosses (WF4b)
LEFT_WK_CANT_FOOT_BOLT_DX = (20, 60)  # anchor X offsets from the foot LEFT edge → X FOOT_X0+20/+60 (=130/170), OUTBOARD in the clear land: ~55mm clear of the post (X224.6) for driver access AND best-placed to react the cantilever's uplift (2026-08-18) [F3]
LEFT_WK_CANT_FOOT_BOLT_DY = 22        # anchor ±Yd from the bracket centerline: an M12 socket (Ø25) passes beside the rib and its weld; 18mm to the foot's edge
LEFT_WK_CANT_RIB      = (110, 80, 5/16 * 25.4)  # rib between foot and post, down the bracket's centerline: length (X) × height at the post × thickness (mm)
LEFT_WK_CANT_RIB_TIP_H = 12           # its height at the free end (mm)
LEFT_WK_CANT_RIB_SNIPE = 10           # its corner clipped over the post's own weld (mm)
LEFT_WK_CANT_ARM_Z0   = WALKWAY_H - WALKWAY_GRATE_T - WALKWAY_BRACKET_ARM_H  # 89.6 — arm underside Z (mm), derived: grate bottom Z115 − the 1in (25.4) tube depth; dimension the arm from its TOP (Z115). 11.5mm above the full-width 1½ spray-bar top (Z78.1 at the far-left); 25.4mm deep (2×1in × 0.120 steel). #26: 2×⅞ is non-stock — MetalsDepot/Metal Supermarkets carry only 2×1; Option B keeps the deck at 140, so the extra 3.4mm depth costs 3.4mm spray clearance (15→11.6mm). Deeper section ⇒ stronger arm (SF≈2.5 vs 2.1). Also single-sources the RIGHT frame arm (RWK_ARM_BOT).
LEFT_WK_CANT_ARM_W    = 50.8  # standard arm width in Yd (mm) — 2in of the 2×1in section (1in is the Z-depth)
LEFT_WK_CANT_ARM_W_WIDE = 101.6  # widened (drum-exit punch-out) arm — 4×1×0.120in tube (4in face in Yd × 25.4 Z). REDESIGNED to US IBC/OSHA: the 605mm punch-out cantilever at 2×1 was only SF 1.04 under the 300 lbf tip load; 4×1 → SF 1.99 (walkway_load.py). Depth spray-bar-capped, so wider not deeper (2026-08-19).
LEFT_WK_CANT_STD_REACH  = WALKWAY_LEFT_X + WALKWAY_W            # = 580 — standard arm tip (grate inner edge)
LEFT_WK_CANT_WIDE_REACH = WALKWAY_LEFT_X + WALKWAY_LEFT_WIDE_W  # = 880 — widened arm tip (punch-out inner edge)
# The punch-out TAB of the lift-out grate runs half an arm width past the end extended arms (Yd 800 / 1560 are
# their centerlines), so the grate covers those arms fully. WALKWAY_LEFT_WIDE_YD_L/R still locate the brackets.
LEFT_WK_CANT_POST_WIDE = LEFT_WK_CANT_ARM_W_WIDE  # the punch-out legs' post, along Yd: 4 × 2in tube, as wide as its arm, so the whole weld is backed
WALKWAY_LEFT_TAB_EAR  = LEFT_WK_CANT_ARM_W_WIDE / 2                 # 50.8
WALKWAY_LEFT_TAB_YD_L = WALKWAY_LEFT_WIDE_YD_L - WALKWAY_LEFT_TAB_EAR  # 749.2 — grate tab Yd start
WALKWAY_LEFT_TAB_YD_R = WALKWAY_LEFT_WIDE_YD_R + WALKWAY_LEFT_TAB_EAR  # 1610.8 — grate tab Yd end
# Left floor-anchor sub-plate (strongback): X0 → the tray near edge, Yd from just short of the first
# leg foot to just short of the far wall, so the pivot post bolts into the same plate as the 5 legs.
FLOOR_SUBPLATE_WALL_GAP = 5
LEFT_SUBPLATE_YD0 = min(LEFT_WK_CANT_LEG_YDS) - LEFT_WK_CANT_FOOT[1] // 2 - 20      # 190
LEFT_SUBPLATE_YD1 = C_WID - FLOOR_SUBPLATE_WALL_GAP                                  # 2357
# The steel the left sub-plate is screwed to: one floor cross-member under its door side. ASSUMED, the ideal place. It can't be nearer
# the doors than X91: the corner castings fill the first 68mm at both side walls. Its screws pass between the apron base (to X40) and
# the legs' feet (from X110), 185mm from the edge the plate tips on. Set it, and drill the plate, once the real members are found
# (docs/build-checkpoints.md, checkpoint 2). It is not one of the CONTAINER_MEMBER_PITCH stations.
FLOOR_PLATE_MEMBER_X = 95
assert FLOOR_PLATE_MEMBER_X - CONTAINER_MEMBER_W / 2 > CONTAINER_DOOR_END_X + CONTAINER_CAST_L
LEFT_SUBPLATE_SCREW_HOLE_D = 7        # clearance for the #14 self-driller (mm)
LEFT_SUBPLATE_SCREW_YDS = tuple(sorted(
    [y + q for y in LEFT_WK_CANT_LEG_YDS for q in ((-105, -35, 35, 105) if WALKWAY_LEFT_WIDE_YD_L <= y <= WALKWAY_LEFT_WIDE_YD_R else (-35, 35))]
    + [490, 1870]                     # one in each long gap, to keep the plate flat
    + [2175, 2205]))                  # beside the pivot post's floor plate
# Pivot-post floor mount plate: rectangular, since the post axis is only 75mm off the far wall
# (a round plate would run into it) and the floor plate must stay off the tray (X ≤ PROC_TRAY_X_L).
PIVOT_PLATE_W  = 170    # X (mm) — 2026-11-24: 200→170 so the tray-side edge sits 20mm off the tray (was 5mm)
PIVOT_PLATE_D  = 140    # Yd (mm) — wall-side edge at PIVOT_YD + 70 = 2357
PIVOT_PLATE_T  = 19.05   # ¾in A36 plate (20mm is not stocked metric in the US, 2026-12-17)
PIVOT_PLATE_BOLT_DX = 60   # 4× M12 at ±60 X / ±45 Yd (120×90 pattern; edge 25 / 25mm); head clears the Ø89 post by ~5mm
PIVOT_PLATE_BOLT_DY = 45
PIVOT_HUB_Z    = (180, 2050)   # moving hub tube bottom / top Z (mm)
PIVOT_BUSH_L   = 100           # iglide JFM-9095-100 flange bushing: Ø90 bore × Ø95 OD × Ø103 flange × 100 long (eng-specs/JFM-9095-100.pdf), pressed INSIDE the hub
PIVOT_BUSH_OD  = 95
PIVOT_BUSH_Z   = (PIVOT_HUB_Z[0], PIVOT_HUB_Z[1] - PIVOT_BUSH_L)   # bottom Z of the bottom / top bushing — one at each hub end (flange on the end face); their spacing is the hub's overturning couple
PIVOT_HUB_OD   = 112    # moving hub tube OD (mm, machined) — rides the Ø89 post on the iglide bushings; Ø112 keeps 10mm to the left rail stub's web (8.5mm wall over the Ø95 bushing bore)
PANEL_Z_TOP    = 2300   # swing-panel top edge Z (mm)
# The container's top corner castings hang into the panel's top corners. Their size and place are nominal: CONFIRM AFTER MEASURING
# (docs/build-checkpoints.md), then cut the notch and the box tops.
HP_CAST_Z0     = C_HGT + CONTAINER_ROOF_CORR_DEPTH + CONTAINER_CAST_PROUD - CONTAINER_CAST_H   # 2296 — casting underside
HP_CAST_YD     = CONTAINER_CAST_W - (CONTAINER_EXT_W - C_WID) / 2                                      # 124 — its reach in from the side wall's inner plane
# The two at the sealed end hang over the wall-side rear corner of each upper tote's cage: that corner is cut off and a square tube laps under
# the rail ends, across the corner, behind the casting. Nominal too: CONFIRM AFTER MEASURING the castings and the cages.
IBC_CUT_CAST_X = CONTAINER_DOOR_END_X + CONTAINER_EXT_L - CONTAINER_CAST_L   # 5770 — the casting's face toward the room
IBC_CUT_GAP    = 10     # casting corner → tube (mm)
IBC_CUT_TUBE   = 25.4   # 1in square tube (parts.py tote-corner-tube)
IBC_CUT_AT     = C_LEN - IBC_CUT_CAST_X + HP_CAST_YD + (IBC_CUT_GAP + IBC_CUT_TUBE / 2) * math.sqrt(2) - BLUE_IBC_Y - IBC_CAGE_INSET   # 218 — cage corner → where the tube crosses each rail
IBC_CUT_RAIL   = IBC_CUT_AT - 20                     # 198 — the two rails end this far short of the pallet's corner, 20mm past the tube for the clamp
IBC_CUT_POST_Z = IBC_BOTTLE_TOP_Z - 6                # the corner post is cut here, above the tote base
IBC_CUT_TUBE_Z = IBC_H_1000 - IBC_CAGE_RAIL_W - IBC_CUT_TUBE   # tube underside, above the tote base
IBC_CUT_TUBE_L = math.sqrt(2) * (IBC_CUT_AT - IBC_CAGE_INSET) + 2 * 3   # 293 — 3mm past each crossing: the end wall is close
def ibc_cut_tube(far, x0=0, y0=0):
    """Plan outline of the corner tube of an upper tote whose pallet starts at (x0, y0); `far` for the far column."""
    c, h, w = IBC_CAGE_INSET, IBC_CUT_TUBE_L / 2, IBC_CUT_TUBE / 2
    mx, my, q = IBC_W - (IBC_CUT_AT + c) / 2, (IBC_CUT_AT + c) / 2, math.sqrt(0.5)
    return [(x0 + mx + q * (a - b), y0 + (IBC_D - my - q * (a + b) if far else my + q * (a + b))) for a, b in ((-h, -w), (h, -w), (h, w), (-h, w))]
HP_CORNER_Z_TOP = 2290  # pivot-edge stile, both fixed boxes, the fixed ply and the seals over them stop here
HP_CAST_FOAM   = (50, 130, 3 / 8 * 25.4)   # closed-cell foam on each casting's underside: X depth · Yd from the side wall · free thickness
HP_CAST_FOAM_X0 = -22                      # it starts over the header plate's notched edge and runs back over the box; further in, light passes round its end
assert 0.2 <= 1 - (HP_CAST_Z0 - HP_CORNER_Z_TOP) / HP_CAST_FOAM[2] <= 0.5
HP_STILE_X0    = 0      # leaf pivot-edge stile (2×2 RHS) X: flush with the door plane, so the far bay-wall beams butt it full-face
HP_STILE_Z0    = 282    # stile bottom = the leaf's bottom edge (PANEL_FLOOR_GAP_SIDE, level with the bay-wall bottom beam): clears the walkway foot plates in the swing
HP_STILE_W     = 50     # stile section (mm, 2×2 RHS nominal); also the hinge-bracket width (Yd), on the near side of the pivot line
HP_HINGE_BRKT_ZS = (300, 1180, 1970)   # hinge-bracket bottom Z (mm), stile → hub — all on the hub tube (PIVOT_HUB_Z 180–2050)
HP_HINGE_BRKT_H  = 70   # hinge-bracket height (mm)
HP_HINGE_BRKT_L  = PIVOT_X - (HP_STILE_X0 + HP_STILE_W) - PIVOT_HUB_OD / 2   # 67 — stile face → hub OD on the pivot line; the end is saddle-cut to the tube
assert PIVOT_YD + PIVOT_PLATE_D / 2 <= C_WID - FLOOR_SUBPLATE_WALL_GAP
assert PIVOT_X + PIVOT_PLATE_W / 2 <= PROC_TRAY_X_L

# ── Hinged light-trap panel: detail values shared by the 2D set (generate_hingepanel_diagram.py) and the
#    3D light-trap model (generate_lighttrap_model.py). Each was the same literal in both; one home here. ──
PIVOT_PLATE_BOLT_D  = 12     # M12 — pivot floor plate → sub-plate bolts, and the roof bracket's cap → post-plug bolts
PIVOT_PLATE_HOLE_D  = 14     # clearance hole for the M12 (floor mount plate, Sheet 18)
# Floor plate → sub-plate: an 8mm plate holds only 8mm of M12 thread, so each of the 4 sub-plate holes is drilled to
# the weld nut's pilot diameter (Ø14.8) and an M12 HEX weld nut is fillet-welded under it, pilot up in the hole; the nut sits in a counterbore in the floor ply.
# Hex, not the DIN 928 square nut: the square's 25.5mm diagonal will not turn in a Ø24 counterbore; the hex's 21.9 does.
PIVOT_WELD_NUT_AF   = 19     # McMaster 93337A700 M12 hex weld nut: 19mm across flats (datasheet)
PIVOT_WELD_NUT_H    = 8.6    # 93337A700 body height under the sub-plate (datasheet)
PIVOT_WELD_NUT_PILOT_H, PIVOT_SUBPLATE_HOLE_D = 1.4, 14.8   # 93337A700 pilot up into the sub-plate hole, drilled to the nut's Ø14.8 (datasheet)
PIVOT_CBORE_D       = 24     # Ø24 counterbore in the floor ply under each sub-plate hole (hex across corners 21.9)
PIVOT_FLOOR_BOLT_L  = 45     # M12×45 (McMaster 91280A722): washer + plate + sub-plate + the full nut + ~3 pitches past it
PIVOT_FLOOR_BOLT_PAST = PIVOT_FLOOR_BOLT_L - (M12_SPLIT_T + PIVOT_PLATE_T + FLOOR_PLATE_T + PIVOT_WELD_NUT_H)   # 6.9 — tip past the nut
PIVOT_CBORE_DEPTH   = math.ceil(PIVOT_WELD_NUT_H + PIVOT_FLOOR_BOLT_PAST + 2)   # 18 — nut + tip + 2mm; leaves 10mm of ply over the cross-member
assert PIVOT_FLOOR_BOLT_PAST >= 2 * 1.75 and PIVOT_CBORE_DEPTH <= CONTAINER_FLOOR_PLY_T - 8
assert PIVOT_CBORE_D > PIVOT_WELD_NUT_AF / math.cos(math.radians(30)) + 1
PIVOT_COLLAR_OD     = 150    # thrust collar OD
PIVOT_COLLAR_H      = 25     # thrust collar height
PIVOT_COLLAR_WELD   = 5      # fillet leg, collar underside → post, all round; the bearing face on top stays free of weld
PIVOT_THRUST_OD     = 120    # 51118 thrust bearing (Ø90 × Ø120 × 22) — OD
PIVOT_THRUST_H      = 22     # 51118 thrust bearing height; it sits directly under the hub tube (PIVOT_HUB_Z[0])
PIVOT_COLLAR_Z0     = PIVOT_HUB_Z[0] - PIVOT_THRUST_H - PIVOT_COLLAR_H   # 133 — thrust collar bottom Z: its top carries the bearing's underside
HP_PULL_HANDLE_HOLE_SPAN = 308.1  # McMaster 1871A65: outer screw-hole centers 12.13in apart (datasheet) — both the panel + drum handles
HP_PULL_HANDLE_L    = 331    # 1871A65 overall tab-end to tab-end (~13.05in, scaled from the McMaster drawing)
HP_PULL_HANDLE_HOLE_IN = (HP_PULL_HANDLE_L - HP_PULL_HANDLE_HOLE_SPAN) / 2   # tab end → outer hole CL
HP_PULL_HANDLE_BAR_D = 12.7  # 1871A65 grip bar Ø (1/2in)
HP_PULL_HANDLE_STANDOFF = 52.32 # 1871A65 overall height off the mounting face, 2.06in (datasheet)
HP_PULL_HANDLE_Z    = 1300   # interior PANEL pull handle — grip center Z AFF
HP_APERTURE_R       = LT_HOUSING_R + 18                                  # 418 — panel aperture radius around the Ø800 housing
HP_JAMB_YD_L        = DRUM_CAGE_YD_L - BRACE_RHS   # 649.2 — near center-zone jamb (2×2×0.120 RHS) near face; butts + welds to the near cage post's outboard face
HP_JAMB_YD_R        = DRUM_CAGE_YD_R               # 1662 — far center-zone jamb near face (welded to the far cage post's outboard face)
HP_TOP_RAIL_Z0      = PANEL_Z_TOP - BRACE_RHS      # 2249.2 — leaf top rail underside (2×2 RHS, stile → pivot stile); the jambs butt under it
HP_HEADER_Z0        = LT_CAGE_TOP - LT_FRAME_RHS   # 2184 — drum header = the cage's back top rail (50×50), Z2184–2234
HP_PULL_HANDLE_YD   = 683    # interior PANEL pull handle — grip Yd, on the near center-zone jamb's interior face
HP_PULL_HANDLE_FOOT_W = 15   # 1871A65 end-tab width (~0.6in, scaled) — must land fully on the jamb
assert HP_JAMB_YD_L <= HP_PULL_HANDLE_YD - HP_PULL_HANDLE_FOOT_W / 2 and HP_PULL_HANDLE_YD + HP_PULL_HANDLE_FOOT_W / 2 <= HP_JAMB_YD_L + BRACE_RHS
assert abs(HP_TOP_RAIL_Z0 - LT_CAGE_TOP - LT_CAGE_TOP_CLR) < 1   # cage top ~15mm under the leaf top rail
# swinging-leaf 2×2×0.120 RHS frame cut list (hingepanel Sheet 8 member schedule; parts panel-rhs-frame)
HP_FRAME_VERT_L     = PANEL_Z_TOP - PANEL_FLOOR_GAP_SIDE                         # 2018 — free-edge stile
HP_FRAME_PIVOT_L    = HP_CORNER_Z_TOP - PANEL_FLOOR_GAP_SIDE                     # 2008 — pivot-edge stile, under the casting
HP_FRAME_TOP_L      = (PIVOT_YD - BRACE_RHS) - (PANEL_CUT_YD + BRACE_RHS)         # 2005.4 — top rail (2×1×0.120 on edge), between the verticals
HP_TOP_RAIL_D       = 25.4   # leaf top rail depth (X): 2×1×0.120 RHS standing on edge, 50.8 tall, exterior face flush with the frame — keeps the transport swing clear of the TL film-rail joint
HP_JAMB_Z0          = LT_CAGE_BOT                # center-zone jambs run down level with the cage posts they weld to
HP_TUBE_CAP_T       = 0.1196 * 25.4              # 11 ga (1/8in) plate cap welded on the open foot of both jambs and the cage's two back posts
HP_FRAME_JAMB_L     = HP_TOP_RAIL_Z0 - HP_JAMB_Z0                                # 2109.2 — center-zone jamb (each), under the top rail
HP_FRAME_NEAR_L     = HP_JAMB_YD_L - (PANEL_CUT_YD + BRACE_RHS)                  # 418.4 — near-corner bottom rail / top beam (each)
HP_FRAME_FAR_L      = (PIVOT_YD - BRACE_RHS) - (HP_JAMB_YD_R + BRACE_RHS)        # 523.4 — far-corner bottom rail / top beam (each)
HP_FRAME_RHS_TOTAL  = HP_FRAME_VERT_L + HP_FRAME_PIVOT_L + 2 * HP_FRAME_JAMB_L + 2 * (HP_FRAME_NEAR_L + HP_FRAME_FAR_L)   # ≈10.1 m of 2×2×0.120 (the 2×1 top rail is separate)
HP_STILE_CAP_T      = 1/4 * 25.4                                                 # plate let into each end of the pivot-edge stile, flush with it (W8)
HP_FRAME_WELD       = 3      # swinging-frame fillet (mm) — ≈ the 0.120in wall; ER70S-6 MIG (hingepanel Sheet 8 weld schedule)
HP_JAMB_STITCH_L, HP_JAMB_STITCH_P = 50, 200   # jamb → drum-cage back post: intermittent fillet, length @ pitch, both edges
HP_EPDM_W           = 38.1   # perimeter EPDM seal strip width (on the door-frame landing) — McMaster 8694K97, 1-1/2in
HP_EPDM_T           = 19.05  # perimeter EPDM strip FREE thickness — McMaster 8694K97, 3/4in
assert abs(HP_EPDM_T - LT_BEAM_NOTCH_SEAL_T) < 1e-9   # same 8694K97 strip
HP_EPDM_GAP         = 15     # closed (compressed) EPDM thickness = the frame face → panel exterior face gap, set by the box spacer sleeve (92871A844, 15mm)
assert 0.15 <= 1 - HP_EPDM_GAP / HP_EPDM_T <= 0.30   # closed-cell light seal: ~15–30% compression (21% here)
DOOR_FRAME_X0       = -(HP_EPDM_GAP + DOOR_FRAME_DEPTH)   # -40.4 — cargo-door frame exterior face; the perimeter EPDM compresses between the frame's landing face (X−HP_EPDM_GAP) and the panel exterior face (X0)
# HEADER PLATE: a ¼ × 4in flat bar across the top of the frame, its seal face in the frame's landing plane (X −HP_EPDM_GAP), so
# the panel's top EPDM strip compresses on it like the vertical edges. It hangs below the container's door header and bolts to
# the header's INSIDE face (hingepanel Sheets 3 Detail C, 12 Detail B, 19). As long as the frame is wide, so the frame passes
# the doorway in one piece and the plate clears corner posts that run further inboard than the header.
HEADER_PLATE_T      = 6.35     # ¼in
HEADER_PLATE_H      = 101.6    # 4in
HEADER_PLATE_Z0     = 2261     # bottom edge = stile top
HEADER_PLATE_Z1     = HEADER_PLATE_Z0 + HEADER_PLATE_H        # 2362.6
HEADER_PLATE_X0     = -(HP_EPDM_GAP + HEADER_PLATE_T)         # −21.35 — back face, toward the header
HEADER_PLATE_BOLT_Z = round((DOOR_OPENING_H + HEADER_PLATE_Z1) / 2)     # 2327 — mid-overlap with the header
HEADER_PLATE_BOLT_P, HEADER_PLATE_BOLT_N = 300, 8                       # M10×50 pitch and count, centered on the plate
HEADER_PLATE_BOLT_IN = 14                                                 # the two end bolts stand this much nearer the middle, clear of the corner notches
HEADER_PLATE_BOLT_YDS = tuple(C_WID / 2 + (i - (HEADER_PLATE_BOLT_N - 1) / 2) * HEADER_PLATE_BOLT_P + HEADER_PLATE_BOLT_IN * ((i == 0) - (i == HEADER_PLATE_BOLT_N - 1))
                              for i in range(HEADER_PLATE_BOLT_N))       # 145, 431 … 1931, 2217
HEADER_PLATE_NOTCH  = 114                                                 # each top corner cut off this long, from HP_CORNER_Z_TOP up
DOOR_FRAME_STILE_L  = HEADER_PLATE_Z0 - DOOR_FRAME_FACE       # 2210.2 — threshold top → plate bottom
assert HEADER_PLATE_Z0 <= PANEL_Z_TOP - HP_EPDM_W and HEADER_PLATE_Z0 >= LT_CAGE_TOP + 20   # covers the strip; clears the drum cage top
# Corner-zone skins (hingepanel Sheet 20, 2026-12-16): each corner is skinned both faces in 1/8in HDPE whose edges
# FLOAT in an Al U-channel bonded to the frame face; one vertical 1×1×1/8in Al angle rib per skin, on the corner's CL,
# riveted through short vertical slots (one round datum hole at mid-height) so the skin can grow — HDPE moves ~10×
# steel, and a skin pinned tight oil-cans between fixings. No horizontal ribs: the bays are >3:1, so they add <15%.
HP_SKIN_CTE        = 150e-6   # HDPE linear expansion (/K, typical 120–200e-6)
HP_SKIN_DT         = 30       # design temperature swing (K)
HP_SKIN_RIVET_P    = 300      # skin → rib rivet pitch (mm)
HP_RIB_W           = 25.4     # skin rib: 1×1×1/8in Al angle, leg (mm)
HP_RIB_T           = 3.175    # skin rib wall (mm)
HP_SKIN_SLOT_L     = 11       # vertical slot length for the skin → rib rivets (mm), Ø3.3 wide
HP_RIB_TOP_GAP     = 2        # each rib is cut this much shorter than its bay, the gap at the top, so it can grow (mm)
# Black felt tape on the channel's outer leg: takes up the play round the skin, so it can't rattle (FindTape FELT-065, 3/4in slit in two).
HP_FELT_T          = 1.5      # felt + adhesive (59 mil)
HP_FELT_W          = 9.525    # half of 3/4in; the leg is 10.3mm deep inside
# Edge channel, McMaster 9001K936 (6063, 2026-12-17): its inner leg is BONDED flat on the frame face (DP8010, full
# length) — a rivet through a leg would sit in the slot the skin slides in, and no tool reaches into a 3/16in slot.
HP_UCH_W           = 9.525    # 3/8in outside, across the skin
HP_UCH_H           = 12.7     # 1/2in outside, along the skin (leg)
# Center-zone face skins (hingepanel Sheet 6). The exterior one lies on the cage's back posts between the bay walls and under
# the roof cap, its two top corners notched for the cage's side rails; the interior one lies on the frame between the corner channels.
HP_FACE_SKIN_GAP    = 1        # clear of its neighbors all round (mm)
HP_FACE_SKIN_EXT_X  = DRUM_CAGE_X1 - BRACE_RHS - PANEL_SKIN_T                                  # -3.98 — outer face
HP_FACE_SKIN_EXT_YD = (DRUM_CAGE_YD_L + HP_FACE_SKIN_GAP, DRUM_CAGE_YD_R - HP_FACE_SKIN_GAP)     # (701, 1661)
HP_FACE_SKIN_EXT_Z1 = LT_CAGE_TOP - HP_FACE_SKIN_GAP                                            # 2233
HP_FACE_SKIN_NOTCH  = BRACE_RHS                                                                 # 50.8 square, each top corner
HP_FACE_SKIN_INT_YD = (HP_JAMB_YD_L + HP_UCH_H + HP_FACE_SKIN_GAP, HP_JAMB_YD_R + BRACE_RHS - HP_UCH_H - HP_FACE_SKIN_GAP)   # (662.9, 1699.1)
# Its rivets: a column down each jamb, clear of the pull handle's feet and rivet nuts, and a row into the cage's back top rail (the
# leaf top rail stands 25mm behind this skin).
HP_FACE_SKIN_INT_RIVET_N, HP_FACE_SKIN_INT_RIVET_P, HP_FACE_SKIN_INT_RIVET_ZN = 17, 120, 58     # a side · pitch · first one above the bottom edge
HP_FACE_SKIN_INT_RIVET_ZS = tuple(PANEL_FLOOR_GAP + HP_FACE_SKIN_INT_RIVET_ZN + i * HP_FACE_SKIN_INT_RIVET_P for i in range(HP_FACE_SKIN_INT_RIVET_N))   # 275 … 2195
HP_FACE_SKIN_INT_RIVET_YDS = ((HP_FACE_SKIN_INT_YD[0] + HP_JAMB_YD_L + BRACE_RHS) / 2, (HP_JAMB_YD_R + HP_FACE_SKIN_INT_YD[1]) / 2)                      # 681.5, 1680.6
HP_FACE_SKIN_TOP_RIVET_N, HP_FACE_SKIN_TOP_RIVET_P = 8, 118
HP_FACE_SKIN_TOP_RIVET_YDS = tuple((DRUM_CAGE_YD_L + DRUM_CAGE_YD_R) / 2 + (i - (HP_FACE_SKIN_TOP_RIVET_N - 1) / 2) * HP_FACE_SKIN_TOP_RIVET_P for i in range(HP_FACE_SKIN_TOP_RIVET_N))   # 768 … 1594
HP_FACE_SKIN_TOP_RIVET_Z = LT_CAGE_TOP - BRACE_RHS / 2                                           # 2208.6 — mid-face of the cage rail
HP_FACE_SKIN_INT_RIVETS = 2 * HP_FACE_SKIN_INT_RIVET_N + HP_FACE_SKIN_TOP_RIVET_N                # 42
HP_FACE_OPEN_W      = 514      # personnel opening: the drum's 80° passage chord (mm)
HP_FACE_OPEN_Z      = (PANEL_FLOOR_GAP + 430, PANEL_Z_TOP - 430)                                # (647, 1870)
# Slot strip (hingepanel Sheet 6): 1/8in HDPE on the exterior face over the 15mm between the corner beams / drum cage and the
# leaf top rail, stile to stile. Three pieces, butted over the jambs (solid steel behind each joint); the center one stands on
# the roof cap. Each piece grows from a round hole at its middle, the other holes are slots HP_SLOT_STRIP_SLOT_L long.
HP_SLOT_STRIP_Z     = (LT_CAGE_TOP - 25, PANEL_Z_TOP - HP_EPDM_W - 0.4)                          # (2209, 2261.5) — corner pieces: lap the beam, stop under the top EPDM
HP_SLOT_STRIP_CAP_Z = LT_CAGE_TOP + BAY_WALL_T + HP_FACE_SKIN_GAP                               # 2238.2 — center piece's bottom, on a sealant bead on the roof cap
HP_SLOT_STRIP_GAP   = 4        # joint between two pieces, sealed (mm)
HP_SLOT_STRIP_SLOT_L = 8       # its rivets' slots (mm), Ø3.3 wide
HP_SLOT_STRIP_RIVET_ZS = (LT_CAGE_TOP - 15, 2257)                                               # row on the beams · row on the top rail
HP_SLOT_STRIP_YDS   = (((PANEL_CUT_YD + 25 - BRACE_RHS / 2) + BRACE_RHS - 25, HP_JAMB_YD_L + BRACE_RHS / 2 - HP_SLOT_STRIP_GAP / 2),
                       (HP_JAMB_YD_L + BRACE_RHS / 2 + HP_SLOT_STRIP_GAP / 2, HP_JAMB_YD_R + BRACE_RHS / 2 - HP_SLOT_STRIP_GAP / 2),
                       (HP_JAMB_YD_R + BRACE_RHS / 2 + HP_SLOT_STRIP_GAP / 2, PIVOT_YD - BRACE_RHS + 25))   # near · center · far


def hp_slot_strip_rivets(y0, y1):
    """Rivet stations (Yd) along one strip piece: an odd count at ≤120mm, the middle one the round datum hole."""
    half = (y1 - y0) / 2 - 15
    n = math.ceil(half / 120)
    return [round((y0 + y1) / 2 + k * half / n, 1) for k in range(-n, n + 1)]



def hp_slot_strip_low_rivets(y0, y1):
    """The same stations for the row on the corner beams, with the one beside the transport eye's notch moved clear of it."""
    a, b, _ = HP_SLOT_STRIP_NOTCH
    return [y + HP_SLOT_STRIP_NUDGE if a - HP_SLOT_STRIP_NUDGE < y < b + HP_SLOT_STRIP_NUDGE / 2 else y for y in hp_slot_strip_rivets(y0, y1)]


HP_SLOT_STRIP_RIVET_N = sum((1 if i == 1 else 2) * len(hp_slot_strip_rivets(*p)) for i, p in enumerate(HP_SLOT_STRIP_YDS))   # 35
assert HP_SLOT_STRIP_RIVET_ZS[1] - LT_RIVET_HOLE / 2 >= HP_TOP_RAIL_Z0 + 2 * LT_FRAME_T - 0.1      # on the rail's flat, past its corner radius
assert HP_SLOT_STRIP_Z[0] > LT_CAGE_TOP - BRACE_RHS + HP_UCH_H + 5                                # clear of the corner skins' top channel
assert max(b - a for a, b in HP_SLOT_STRIP_YDS) / 2 * HP_SKIN_CTE * HP_SKIN_DT <= (HP_SLOT_STRIP_SLOT_L - LT_RIVET_HOLE) / 2   # the slots take the growth
BAY_CAP_RIVET_SHIFT = 19    # the first cap rivet beside each front corner post stands this much further along: the post is open-ended, so the rivet bites the rail


def bay_cap_rivets():
    """[(x, yd)] of the rivets that hold the bay's roof and floor sheet to the drum cage: along both sides, then along the front."""
    def row(a, b, shift):
        n = int((b - a - 80) // LT_RIVET_PITCH) + 1
        return [a + 40 + i * LT_RIVET_PITCH + (shift if i == 0 else 0) for i in range(n)]
    return ([(x, yd) for x in row(BAY_FRONT_X, BAY_BACK_X, BAY_CAP_RIVET_SHIFT) for yd in (DRUM_CAGE_YD_L + 8, DRUM_CAGE_YD_R - 8)]
            + [(BAY_FRONT_X + 8, yd) for yd in row(DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, BAY_CAP_RIVET_SHIFT)])


BAY_CAP_W           = DRUM_CAGE_YD_R - DRUM_CAGE_YD_L + 2 * BAY_WALL_T                          # 968.36 — roof + floor caps, across the two bay walls
HP_UCH_T           = 2.381    # 3/32in wall
HP_UCH_SLOT        = HP_UCH_W - 2 * HP_UCH_T                      # 3/16in slot the skin floats in
HP_UCH_LEG         = HP_UCH_H - HP_UCH_T                          # inside leg depth
HP_SKIN_STANDOFF   = HP_UCH_T + (HP_UCH_SLOT - HP_FELT_T - PANEL_SKIN_T) / 2  # 2.42 — frame face → skin, held toward the bonded leg by the felt
HP_CORNER_X0       = -(HP_SKIN_STANDOFF + PANEL_SKIN_T)             # -5.6 — swinging corner bay: exterior skin's outer face
HP_CORNER_X1       = BRACE_RHS + HP_SKIN_STANDOFF + PANEL_SKIN_T    # 56.4 — interior skin's outer face
HP_CORNER_ENV_T    = HP_CORNER_X1 - HP_CORNER_X0                    # 62.0 — swinging corner, skin to skin (PANEL_CORNER_T = the fixed left box + ply)
assert HP_UCH_SLOT > PANEL_SKIN_T + HP_FELT_T and HP_FELT_W < HP_UCH_LEG
LT_DRUM_HANDLE_Z    = 900    # interior DRUM pull handle — grip center Z AFF (hinged-panel report §3)
LT_HANDLE_STILE_W   = 38.1   # drum cap-to-cap handle stile section (mm) — 1.500in stock
LT_RIM_STILE_CLR    = (LT_CAP_OD / 2 - LT_RIM_LEG) * math.sin(math.radians(LT_RIM_GAP_HALF_DEG)) - LT_HANDLE_STILE_W / 2   # 3.3 — stile side → rim-angle end, at the flat leg's inner edge
assert LT_RIM_STILE_CLR >= 3, "the stile must pass through the rim-angle gap"
LT_HANDLE_STILE_L   = round((DRUM_H_LT - LT_CAP_TOP_T) - (LT_DRUM_Z_BOT + LT_CAP_BOT_T))   # stile cut length, cap inner face → cap inner face (mm)
HP_FIXED_BOX_T      = 4      # fixed left box (opening-edge member) welded plate thickness
HP_FIXED_PLY_T      = 12     # fixed left ply (12mm exterior BC) on the interior face of the 40mm corner zone
HP_CUT_SEAL_W       = 12     # vertical cut-seal EPDM width (Yd), centered on the fixed↔swing cut
HP_STILE_CL_YD      = PANEL_CUT_YD + 25    # 205 — leaf free-edge stile CL (Yd); its near face is HP_STILE_YD0
HP_STILE_YD0        = HP_STILE_CL_YD - BRACE_RHS / 2   # 179.6
# Corner-zone skin bays (hingepanel Sheet 20 + the 3D corner_skins): (name, Yd0, Yd1, Z0, Z1) = the clear opening between
# the frame members' inner edges; the U-channels bond on the frame round it. The near bay starts at the Fan-B ply band top.
HP_CORNER_BAYS = (("NEAR", HP_STILE_YD0 + BRACE_RHS, HP_JAMB_YD_L, PANEL_FAN_BAND_Z, LT_CAGE_TOP - BRACE_RHS),
                  ("FAR", HP_JAMB_YD_R + BRACE_RHS, PIVOT_YD - HP_STILE_W, PANEL_FLOOR_GAP_SIDE + BRACE_RHS, LT_CAGE_TOP - BRACE_RHS))
# Fan-B mount band: bare 18mm exterior ply set INTO the near corner bay below the skins (free-edge stile → near jamb,
# bottom beam → PANEL_FAN_BAND_Z), exterior face flush with the frame's (X0), on flat tabs welded to the stile + jamb
# (hingepanel Sheet 13 Detail B). 5mm cut sizes round DOWN into the opening; the band top sits at PANEL_FAN_BAND_Z.
FAN_B_BAND_Y0 = HP_STILE_YD0 + BRACE_RHS                  # 230.4 — opening near edge (stile face)
FAN_B_BAND_W = HP_JAMB_YD_L - FAN_B_BAND_Y0               # 418.8 — opening width
FAN_B_BAND_H = PANEL_FAN_BAND_Z - (PANEL_FLOOR_GAP_SIDE + BRACE_RHS)   # 892.2 — bottom beam top → band top
FAN_B_BAND_W_CUT = int(FAN_B_BAND_W // 5 * 5)                 # 415
FAN_B_BAND_H_CUT = int(FAN_B_BAND_H // 5 * 5)                 # 890
FAN_B_BAND_YC = FAN_B_BAND_Y0 + FAN_B_BAND_W / 2          # 439.8 — band CL (Yd), cut centered in the opening
# The near skins' bottom channels land on the band (Option A, Sheet 13 Detail C): the exterior one on the ply face, the
# interior one on a timber cleat glued + screwed along the ply's interior top edge, its face flush with the frame's.
HP_BAND_CLEAT_T = BRACE_RHS - PANEL_FAN_PLY_T             # 32.8 — X, ply interior face → frame interior face
HP_BAND_CLEAT_H = 38.1                                    # Z — a 2×4 ripped to width (1.5in actual)
# Band → frame: flat steel tabs welded edge-on to the stile + jamb bay faces, lying on the ply's interior face; one M8
# per tab from the interior into a pronged tee-nut set from the exterior face (Sheet 13 Detail B, Sheet 11 holes).
HP_BAND_TAB_T, HP_BAND_TAB_L, HP_BAND_TAB_H = 6, 36, 40   # thickness (X) · reach off the member face (Yd) · height (Z)
HP_BAND_TAB_BOLT = 25                                     # bolt CL off the member face (Yd)
HP_BAND_TAB_ZS = (120, 440, 760)                          # tab CLs up from the band bottom, each edge
TEENUT_M8_FLANGE_T, TEENUT_M8_FLANGE_D = 1.5, 22   # M8 4-prong tee-nut flange: counterbored flush in the ply face it is set from
TEENUT_M8_BARREL_L, TEENUT_M8_BARREL_D = 10, 11   # barrel behind the flange — stays inside the 18mm ply
assert TEENUT_M8_FLANGE_T + TEENUT_M8_BARREL_L < PANEL_FAN_PLY_T
assert HP_BAND_TAB_ZS[-1] + HP_BAND_TAB_H / 2 < FAN_B_BAND_H_CUT - HP_BAND_CLEAT_H   # clear of the top cleat


def hp_skin_gap(span):
    """End gap (mm) a floating skin edge keeps from the channel web over a span (bay + both slot depths): its growth and 1mm, but no
    more than half the slot, so that a shrinking edge stays in as far as a growing one stays off the web."""
    return min(math.ceil(HP_SKIN_CTE * span * HP_SKIN_DT / 2) + 1, int(HP_UCH_LEG / 2))

# The free edge swings on an arc about the pivot, so in the first ~1° it moves slightly −Yd before it clears the 40mm
# corner zone in X: HP_CUT_DIP = how far the stile's near face dips toward the fixed left box. The box + ply end
# HP_CUT_GAP short of the stile (≥ dip + 3mm running clearance); the EPDM cut-seal bulb spans the gap.
HP_CUT_DIP          = max(HP_STILE_YD0 - (PIVOT_YD + (x - PIVOT_X) * math.sin(math.radians(a / 20)) + (HP_STILE_YD0 - PIVOT_YD) * math.cos(math.radians(a / 20)))
                          for a in range(0, SWING_LOCK_DEG * 20 + 1) for x in (0, BRACE_RHS / 4, BRACE_RHS / 2, 3 * BRACE_RHS / 4, BRACE_RHS)
                          if PIVOT_X + (x - PIVOT_X) * math.cos(math.radians(a / 20)) - (HP_STILE_YD0 - PIVOT_YD) * math.sin(math.radians(a / 20)) <= PANEL_CORNER_T)   # ≈2.9
HP_CUT_GAP          = math.ceil(HP_CUT_DIP + 3)          # 6 — box/ply end → stile face, closed
HP_FIXED_BOX_YD1    = HP_STILE_YD0 - HP_CUT_GAP          # 173.6 — fixed left box + ply end (Yd)
HP_FAR_BOX_YD0      = PIVOT_YD + HP_CUT_GAP              # 2293 — fixed FAR box start (Yd); the leaf's pivot stile swings AWAY (−Yd), so the same gap holds
HP_FAR_BOX_D        = PANEL_CORNER_T - HP_FIXED_PLY_T     # 28 — same 4mm welded tube as the near box (no ply: no latch strike at the pivot end)
HP_LATCH_H          = 70     # cam-latch stand-off bar / bridge tab / strike doubler height (Z)
HP_LATCH_BAR_W      = 40     # stand-off bar width (Yd)
HP_LATCH_TAB_IN     = 30     # bridge tab starts this far below the latch axis (Yd)
HP_LATCH_STRIKE_IN  = 50     # strike doubler starts this far below the latch axis (Yd), runs to the box web
# Interior-face corner skins meet fittings welded to the stile faces their edge channel bonds to: the cam-latch stand-off bar
# (near, free-edge stile) and the hub hinge brackets (far, pivot stile). The interior channel stops HP_NOTCH_CLR short of each
# and the interior skin is notched round it (hingepanel Sheet 20). (z0, z1) per fitting on that corner's stile-side edge.
HP_NOTCH_CLR = 3
HP_NOTCH_CLR_Z = {"NEAR": HP_NOTCH_CLR, "FAR": 9}   # channel end → fitting, along Z: the hinge brackets carry a 6mm weld above and below
HP_SKIN_NOTCHES = {"NEAR": tuple((z - HP_LATCH_H / 2, z + HP_LATCH_H / 2) for z in HP_LATCH_ZS
                                 if z + HP_LATCH_H / 2 > HP_CORNER_BAYS[0][3] - HP_UCH_H),
                   "FAR": tuple((z, z + HP_HINGE_BRKT_H) for z in HP_HINGE_BRKT_ZS)}
HP_LATCH_HEAD_L     = 32     # 1619A74 head length (1.26in) — handle-side face → body
HP_LATCH_HEAD_D     = 20     # 1619A74 head Ø
HP_LATCH_SHANK_D    = 16     # 1619A74 shank Ø
HP_LATCH_CAM_REACH  = 34     # cam reach below the axis (Yd)
HP_LATCH_CAM_T      = 6      # cam plate thickness (X)
HP_LATCH_ARM_L      = 44     # L-handle arm length (X), starting 10mm inside the head's outer face
HP_LATCH_ARM_D      = 12     # L-handle arm Ø
LT_FRAME_ANCHOR_L     = 50     # M10×50 hex head, class 8.8 zinc (91280A642): length under the head — header-plate bolts
LT_FRAME_ANCHOR_D     = 10     # M10 shank
LT_FRAME_RIVNUT_BULGE = 1.6    # set rivet nut's collapsed bulge behind the wall (drawn)
LT_FRAME_ANCHOR_HEAD_K = 6.4   # hex head height (91280A642 datasheet)
LT_FRAME_ANCHOR_HEAD_S = 17    # hex head across flats
LT_FRAME_WASHER_OD    = 20     # M10 flat washer (91166A280)
LT_FRAME_WASHER_T     = 2
LT_FRAME_RIVNUT_FL_D  = 17.4   # M10 twist-resistant rivet nut (95105A207): flange Ø
LT_FRAME_RIVNUT_FL_T  = 0.9    # flange thickness — sits between the frame and the container steel
LT_FRAME_RIVNUT_BODY_D = 13.5  # body Ø = drill Ø
LT_FRAME_RIVNUT_SET_L = 10.8   # installed length under the flange (3.8–7.9mm grip)
LT_FRAME_POST_WALL    = 6      # container rear corner-post wall — nominal; MEASURE before drilling (3.8–7.9mm for 95105A207)
# The rest of the frame's fixings (hingepanel Sheet 19; loads: door_end_load.py). Nothing goes into the corner posts.
# TABS: a ¼in plate on the near side wall at each cam latch, welded to the fixed left box's room face at its wall-side edge, takes
# the latch pull into the wall in its own plane. 2× M12×75 through the wall as every other near-wall joint: a crush sleeve fills
# the corrugation hollow and a plate backs the outside, so either wall flat will do. The bolt line is set at install, anywhere in
# DOOR_TAB_BOLT_X_RANGE, where a flat is; lengthen the tab if the measured wall has none there.
DOOR_TAB_T, DOOR_TAB_H = HEADER_PLATE_T, HEADER_PLATE_H   # ¼ × 4in, from the header-plate bar
DOOR_TAB_ZS     = HP_LATCH_ZS
DOOR_TAB_X0     = PANEL_CORNER_T - HP_FIXED_PLY_T         # 28 — box room face
DOOR_TAB_L      = 152                                     # X28 → X180
DOOR_TAB_BOLT_DZ = 30                                     # bolts at ± this about the latch height
DOOR_TAB_BOLT_X  = 90                                     # as drawn
DOOR_TAB_BOLT_X_RANGE = (62, DOOR_TAB_X0 + DOOR_TAB_L - 18)   # (62, 162)
DOOR_TAB_WELD   = 4                                       # fillet leg, room side, ends returned
DOOR_TAB_BACK_W, DOOR_TAB_BACK_T = 100, 8                 # outside backing plate, 100 × 100 × 8
DOOR_TAB_PLY_NOTCH = (14, 114)                            # fixed-ply notch over each tab's weld: Yd from the wall, Z
# TIE BOLT: the latch pulls the box ~120mm off the wall, which twists it. The closed box carries the twist to its top, where one
# M10×50 through the header plate, beside the stile bolts' line, takes it out as a couple.
DOOR_TIE_YD, DOOR_TIE_Z = HP_LATCH_YD, 2276
DOOR_TIE_SPACER_N, DOOR_TIE_HEAD_N = 7, 4                 # M10 washers: across the EPDM gap (with the rivet-nut flange = the 15mm spacer) · under the head (keeps the tip off the box's room wall)
# SILL SCREWS: #14 × 3½in self-drillers (90822A536) down through the threshold into the door sill.
DOOR_SILL_SCREW_L, DOOR_SILL_SCREW_D, DOOR_SILL_SCREW_HEAD_D, DOOR_SILL_SCREW_HEAD_H = 88.9, 6.15, 13.2, 6.1   # datasheet
DOOR_SILL_SCREW_DRILL_MAX = 5.3                           # thickest steel its tip drills
DOOR_SILL_T     = 4.5                                     # container door-sill plate — ASSUMED, measure
DOOR_SILL_SCREW_N, DOOR_SILL_SCREW_END = 6, 75            # count; first and last, in from the threshold's ends
DOOR_SILL_SCREW_P = (DOOR_FRAME_W - 2 * DOOR_SILL_SCREW_END) / (DOOR_SILL_SCREW_N - 1)   # 436.4
DOOR_SILL_SCREW_YDS = tuple(DOOR_FRAME_YD0 + DOOR_SILL_SCREW_END + i * DOOR_SILL_SCREW_P for i in range(DOOR_SILL_SCREW_N))
DOOR_STILE_X    = DOOR_FRAME_X0 + DOOR_FRAME_DEPTH / 2    # −27.7 — stile + threshold centerline
DOOR_POST_X_MAX = 0                                       # the corner post must stop here: the fixed boxes start at X0
SWUNG_HEADER_CLEARANCE_MM = round(math.hypot(SWUNG_FRAME_MIN_X + HP_EPDM_GAP, HEADER_PLATE_Z0 - LT_CAGE_TOP))   # 78 — swung drum bay → header plate, the nearest fixed part (74 in X, 27 in Z)
DOOR_HEADER_X_MAX = HEADER_PLATE_X0 - LT_FRAME_RIVNUT_FL_T                   # −22.25 — the header's inside face must stop here or further out
LATCH_PULL_N = 1000            # cam-latch pull, each — ASSUMED (hand-turned latch; no rating published for the 1619A74)
assert DOOR_TAB_H / 2 - DOOR_TAB_BOLT_DZ >= 1.5 * M12_D and DOOR_TAB_X0 + DOOR_TAB_L - DOOR_TAB_BOLT_X_RANGE[1] >= 1.5 * M12_D
assert abs(DOOR_TIE_SPACER_N * LT_FRAME_WASHER_T + LT_FRAME_RIVNUT_FL_T - HP_EPDM_GAP) <= 0.2                          # the washer stack = the closed EPDM gap
assert LT_FRAME_ANCHOR_L - DOOR_TIE_HEAD_N * LT_FRAME_WASHER_T - HEADER_PLATE_T - HP_EPDM_GAP <= DOOR_TAB_X0 - HP_FIXED_BOX_T - 3   # tip clear of the box's room wall
assert LT_FRAME_ANCHOR_L - DOOR_TIE_HEAD_N * LT_FRAME_WASHER_T - HEADER_PLATE_T - HP_EPDM_GAP >= LT_FRAME_RIVNUT_SET_L + 5          # … and through the set nut
assert DOOR_TIE_Z - HEADER_PLATE_Z0 >= 1.5 * LT_FRAME_ANCHOR_D and DOOR_TIE_Z + LT_FRAME_WASHER_OD / 2 < DOOR_OPENING_H - 5          # edge distance; head below the container's header
assert DOOR_SILL_SCREW_L - DOOR_FRAME_FACE - DOOR_SILL_T >= 10 and DOOR_SILL_T <= DOOR_SILL_SCREW_DRILL_MAX
assert LT_FRAME_WASHER_T + HEADER_PLATE_T + LT_FRAME_RIVNUT_FL_T + LT_FRAME_RIVNUT_SET_L + 5 <= LT_FRAME_ANCHOR_L
assert HEADER_PLATE_BOLT_Z - LT_FRAME_WASHER_OD / 2 >= PANEL_Z_TOP + 10                      # heads clear the leaf top, closed and swinging
assert min(HEADER_PLATE_Z1 - HEADER_PLATE_BOLT_Z, HEADER_PLATE_BOLT_Z - DOOR_OPENING_H) >= 1.5 * LT_FRAME_ANCHOR_D
# Pivot-post ROOF bracket (hingepanel Sheet 18 Detail F): a cap bolted down onto the open end of the post + an upstanding ear
# bolted to the container's top side rail through blind M10 rivet nuts. Bolted, not welded, to the post: the hub, bearing and
# collar go on over the post top, and the post stands up under the ceiling without the bracket. The rail reaches 45mm short of
# the post axis, so a flat plate at the ceiling would run into it — the post stops short and only the ear reaches the rail.
# PINNED end: it holds the post top in plan (X + Yd), carries no weight and never touches the roof sheet.
PIVOT_ROOF_CAP_Z0   = 2281     # post top = cap underside (Z)
PIVOT_ROOF_CAP_T    = PIVOT_PLATE_T    # 19.05 — ¾in, from the second 9143K797 blank
PIVOT_ROOF_CAP_Z1   = PIVOT_ROOF_CAP_Z0 + PIVOT_ROOF_CAP_T    # 2300
PIVOT_ROOF_W        = 120      # cap + ear width (X), centered on the post axis
PIVOT_ROOF_CAP_YD   = (PIVOT_YD - 45, PIVOT_YD + 47)     # covers the Ø88.9 post end; the far side also lands the ear's outer fillet
PIVOT_ROOF_EAR_T    = 12.7     # ½in plate — the ll-mount-plates bearing-plate offcut
PIVOT_ROOF_EAR_WELD = 5        # fillet leg, ear → cap, both faces
PIVOT_ROOF_EAR_BOLT_H = round(TOP_RAIL_Z0 + CONTAINER_TOP_RAIL / 2 - PIVOT_ROOF_CAP_Z1)   # 58 — cap top → bolt line, at mid-height of the rail face
PIVOT_ROOF_EAR_H    = PIVOT_ROOF_EAR_BOLT_H + 20      # 78 — 2D of plate above the bolt line
PIVOT_ROOF_BOLT_Z   = PIVOT_ROOF_CAP_Z1 + PIVOT_ROOF_EAR_BOLT_H   # 2358
PIVOT_ROOF_BOLT_DXS = (-40, 0, 40)     # 3× M10 (X from the post axis); 20mm to each ear end
PIVOT_ROOF_BOLT_HOLE_D = 11
PIVOT_ROOF_EAR_Z1   = PIVOT_ROOF_CAP_Z1 + PIVOT_ROOF_EAR_H    # 2378 — 10mm under the ceiling
PIVOT_ROOF_SHIM_N   = 2        # M10 flat washers (91166A280) over each rivet-nut flange — the shim across the ear → rail gap; add or remove to the measured gap
PIVOT_ROOF_GAP      = LT_FRAME_RIVNUT_FL_T + PIVOT_ROOF_SHIM_N * LT_FRAME_WASHER_T    # 4.9 — ear face → rail face
PIVOT_ROOF_EAR_YD1  = TOP_RAIL_YD0 - PIVOT_ROOF_GAP           # 2327.1 — ear outer face
PIVOT_ROOF_EAR_YD0  = PIVOT_ROOF_EAR_YD1 - PIVOT_ROOF_EAR_T   # 2314.4
PIVOT_ROOF_BOLT_L   = LT_FRAME_ANCHOR_L        # M10×50 — the door-frame anchor bolt pack
PIVOT_ROOF_PLUG_D, PIVOT_ROOF_PLUG_T = 75.5, 12.7      # ½in disc welded flush in the post end (Ø76.2 bore), tapped M12 through
PIVOT_ROOF_CAP_BOLTS = ((0, -22), (-19, 5), (19, 5))   # 3× M12×45 (dX, dYd from the post axis), clear of the ear's inner fillet
assert PIVOT_ROOF_CAP_YD[0] <= PIVOT_YD - PIVOT_POST_OD / 2 and PIVOT_ROOF_CAP_YD[1] >= max(PIVOT_YD + PIVOT_POST_OD / 2, PIVOT_ROOF_EAR_YD1 + PIVOT_ROOF_EAR_WELD)
assert PIVOT_ROOF_CAP_Z1 < TOP_RAIL_Z0 - 10 and PIVOT_ROOF_EAR_Z1 <= C_HGT - 5
assert PIVOT_ROOF_W / 2 - PIVOT_ROOF_BOLT_DXS[-1] >= 1.5 * LT_FRAME_ANCHOR_D
assert LT_FRAME_WASHER_T + PIVOT_ROOF_EAR_T + PIVOT_ROOF_GAP + LT_FRAME_RIVNUT_SET_L + 5 <= PIVOT_ROOF_BOLT_L <= LT_FRAME_WASHER_T + PIVOT_ROOF_EAR_T + PIVOT_ROOF_GAP + CONTAINER_TOP_RAIL - CONTAINER_TOP_RAIL_T - 5   # through the set nut, short of the rail's outer wall
assert M12_SPLIT_T + PIVOT_ROOF_CAP_T + PIVOT_ROOF_PLUG_T <= PIVOT_FLOOR_BOLT_L                     # the M12×45 fills the plug's thread
assert math.hypot(PIVOT_ROOF_W / 2, PIVOT_ROOF_CAP_YD[1] - PIVOT_YD) + 25 < PIVOT_X - (HP_STILE_X0 + HP_STILE_W)   # bracket inside the swinging leaf's 125mm inner radius
assert PIVOT_X + PIVOT_ROOF_W / 2 + 5 <= FP_X_L - FP_RAIL_FLANGE / 2                                # clear of the film plane's top-left rail stub (web outer face X241)
# fixed left box → door-frame stile: M8 bolts through the stile + a spacer sleeve across the EPDM zone into a weld nut
# inside the box's exterior wall (welded in before the box is closed). On the stile CL.
HP_BOX_BOLT_D       = 8
HP_BOX_BOLT_L       = 60     # M8×60: stile (25.4) + sleeve (15) + box wall (4) + weld nut (6.5) = 50.9, + thread past the nut
HP_BOX_SLEEVE_OD    = 25.4   # spacer OD — cut from the 7767T236 1in OD × 0.188in DOM sleeve stock, 15 long (fits inside the HP_EPDM_W strip)
HP_BOX_SLEEVE_L     = HP_EPDM_GAP   # = the compressed-EPDM gap (frame face → panel exterior face); the sleeve is the compression stop
HP_BOX_NUT_H        = 6.5    # M8 square weld nut height — McMaster 93975A740
HP_BOX_NUT_W        = 14     # M8 square weld nut width
HP_BOX_BOLT_YD      = DOOR_FRAME_YD0 + DOOR_FRAME_FACE / 2   # 40.4 — stile CL
HP_BOX_BOLT_P       = 300
HP_BOX_BOLT_Z_MAX   = 5 * math.floor((HEADER_PLATE_Z0 - 2.5 * HP_BOX_BOLT_D) / 5)   # 2240 — top bolt ≥ 2.5·D below the stile's top end (the header plate)
HP_BOX_BOLT_ZS      = tuple(min(z, HP_BOX_BOLT_Z_MAX) for z in range(HP_BOX_BOLT_P * 3 // 2, PANEL_Z_TOP, HP_BOX_BOLT_P)
                            if all(abs(z - lz) > HP_LATCH_H * 2 for lz in HP_LATCH_ZS))   # (750, 1050, 1350, 1650, 2240) — clear of the strike doublers + tabs
assert HP_BOX_BOLT_L >= DOOR_FRAME_DEPTH + HP_BOX_SLEEVE_L + HP_FIXED_BOX_T + HP_BOX_NUT_H
assert HEADER_PLATE_Z0 - HP_BOX_BOLT_ZS[-1] >= 1.5 * HP_BOX_BOLT_D and HP_BOX_BOLT_ZS[-1] + HP_BOX_SLEEVE_OD / 2 <= HEADER_PLATE_Z0   # edge distance; sleeve bears on the stile only
assert HP_BOX_BOLT_YD + HP_BOX_NUT_W / 2 < C_WID - HP_FAR_BOX_YD0 - HP_FIXED_BOX_T - 5       # weld nuts clear the far box's swing-side web
assert HP_BOX_BOLT_YD + HP_BOX_SLEEVE_OD / 2 <= DOOR_FRAME_YD0 + HP_EPDM_W                   # sleeves stay inside the EPDM strip
LT_STAY_PANEL_YD    = 300      # panel eye CL (Yd) on the near bay top + bottom beams — inboard along the beam, clear of the fixed left box through the swing
HP_SLOT_STRIP_NOTCH = (LT_STAY_PANEL_YD - LT_STAY_EYE_W / 2 - 5, LT_STAY_PANEL_YD + LT_STAY_EYE_W / 2 + 5, 8)   # (269, 331, 8) — notch in the near slot strip's lower edge over the top eye: from · to (Yd) · height (mm)
HP_SLOT_STRIP_NUDGE = 10       # the beam rivet beside the notch moves this far from it (mm)
LT_STAY_EP_CLR      = 30       # wall-anchor plate edge → the EP plywood backboard (mm)
EP_PLY_MARGIN       = 12       # EP plywood backboard overhang past the electrical column each side (mm)
LT_STAY_ANCHOR_X    = EP_X - EP_PLY_MARGIN - LT_STAY_EP_CLR - LT_STAY_PLATE_HW   # 1712 — wall-anchor plate CL (X from the door-end frame): as far toward the panel's swung eye as the EP backboard allows
# Weld-on D-ring, McMaster 3028T31 (the IBC tote-strap rings, ibcf-dring)
LT_STAY_RING_BASE_L = 50.8     # 2in base
LT_STAY_RING_BASE_W = 23.8     # 15/16in base width
LT_STAY_RING_ROD    = 9.525    # 3/8in rod
LT_STAY_RING_W      = 84.1     # 3-5/16in ring width overall
LT_STAY_RING_H      = 68.3     # 2-11/16in ring height overall (base → far rod)
LT_STAY_RING_BASE_H = 19       # weld-on clip height off the mounting face (~3/4in, scaled from the McMaster drawing — confirm at receipt)
# End-wall D-ring mount (2026-12-19, option B): the ring's clip is shop-welded (W4) to an INSIDE plate that is
# through-bolted across the corrugated end wall to an EXTERIOR backing plate — the wall-hanger (WH) joint: 2× M12, hex
# heads outside, a crush sleeve on each bolt filling the corrugation hollow, sealant on the skin. The 2 bolts sit on the
# ring CL above + below the clip, each nut (washer) clear of the ring's rods. The plate is narrow enough for the 46mm
# side gap, so it bends between the bolts under the strap pull: 1in bar (ibc_frame_load.endwall_plate_check).
# All four rings take it. The corridor pair sits LOW (IBC_ENDWALL_DRING_Z_CORR): at the side-gap height the inside plate
# would fall in the 95mm between the X-port recess box and the Fan A bracket, and outside the wall the X-port box flange
# and the Fan A louver-box flange leave only 5mm — so the corridor plates go below the X-port box flange (2026-12-19).
CONTAINER_END_CORRUGATION_DEPTH = 36   # end-wall trapezium depth (mm) — MEASURE the real container
CONTAINER_END_WALL_SHEET_T = 2.0       # end-wall sheet (mm)
END_WALL_T = CONTAINER_END_CORRUGATION_DEPTH   # sealed end wall drawn as a solid block this deep in the 3D models (WALL_T is the side walls)
IBC_ENDWALL_PLATE_W = 38.1     # inside plate width in Yd (mm) — 1-1/2in flat bar, fits the 46mm side gap
IBC_ENDWALL_PLATE_T = 1 * 25.4  # inside plate thickness (mm) — 1in, 1 × 1-1/2in A36 flat bar (bending under the off-axis strap pull, ibc_frame_load); the ring stands this far off the wall
IBC_ENDWALL_BOLT_DZ = math.ceil(LT_STAY_RING_W / 2 + M12_WASHER_OD / 2 + 2)   # 57 — bolt above/below the clip center
IBC_ENDWALL_PLATE_EDGE = 20    # hole center to plate end (mm)
IBC_ENDWALL_PLATE_H = 2 * (IBC_ENDWALL_BOLT_DZ + IBC_ENDWALL_PLATE_EDGE)   # 154
IBC_ENDWALL_BACKING_W, IBC_ENDWALL_BACKING_T = 2.5 * 25.4, IBC_WH_BACKING_T   # exterior backing plate — 5/16 × 2-1/2in A36 flat bar, cut to length
IBC_ENDWALL_SLEEVE_L = CONTAINER_END_CORRUGATION_DEPTH - CONTAINER_END_WALL_SHEET_T   # 34 — crush sleeve, cut to the measured hollow
IBC_ENDWALL_BOLT_L = 100       # M12×100 (91280A739, partially threaded): grip 1in + 36 + 5/16in ≈ 69mm + 2 flat washers + split + nut + 2 pitches
IBC_ENDWALL_PLATED_YDS = IBC_ENDWALL_DRING_YDS   # all four rings
assert IBC_ENDWALL_PLATE_W < BLUE_IBC_Y and IBC_ENDWALL_PLATE_W / 2 >= 1.5 * IBC_FOOT_BOLT_D
assert IBC_ENDWALL_PLATE_T + CONTAINER_END_CORRUGATION_DEPTH + IBC_ENDWALL_BACKING_T + 2 * 2.5 + 2.5 + 10.8 + 2 * 1.75 <= IBC_ENDWALL_BOLT_L


def ibc_endwall_ring_x(ring_yd):
    """X of the end-wall D-ring's mounting face: the inside plate's face where it is plated, else the wall."""
    return C_LEN - (IBC_ENDWALL_PLATE_T if ring_yd in IBC_ENDWALL_PLATED_YDS else 0)
LT_STAY_RING_CORNER_R = 5      # D-ring rod-centerline radius at the two straight-leg corners (scaled from the McMaster drawing)
LT_STAY_Z = (PANEL_FLOOR_GAP_SIDE + LT_FRAME_RHS / 2, LT_CAGE_TOP - LT_FRAME_RHS / 2)   # (307.4, 2208.6) — the near bay bottom / top beam centers (half the 2in tube); drawings print them rounded — the eye is centered on the tube by eye
assert HP_SLOT_STRIP_Z[0] + HP_SLOT_STRIP_NOTCH[2] >= LT_STAY_Z[1] + LT_STAY_EYE_T / 2 + LT_STAY_EYE_WELD_PANEL + 0.5   # the notch clears the eye and its weld
assert LT_CAGE_TOP - HP_SLOT_STRIP_Z[0] - HP_SLOT_STRIP_NOTCH[2] >= 15                                                # and stays on the beam, below the slot it covers
assert LT_STAY_PANEL_YD - LT_STAY_EYE_W / 2 > HP_FIXED_BOX_YD1 + 50   # the panel eye clears the fixed left box with margin
LT_BAY_EDGE_L_LEG   = 25.4   # bay side-wall mouth-edge L-angle leg — 1 × 1 × 1/8in 6061-T6 (Grainger 2EYP1, the light trap's angle)
LT_BAY_EDGE_L_T     = 0.125 * 25.4   # 3.175 — its thickness
LT_BAY_EDGE_RIVET_IN = LT_BAY_EDGE_L_LEG / 2   # 12.7 — upstand → HDPE rivet row from the mouth (4D both ways)
# The angle is an OUTSIDE edge trim: the HDPE lies flat on the post's side face (as along the rails), the upstand
# laps the HDPE's outer face and the post leg wraps round the post's front face, capping the skin's front edge.
LT_BAY_EDGE_POST_LAP = LT_BAY_EDGE_L_LEG - BAY_WALL_T - LT_BAY_EDGE_L_T   # 19.05 — post leg's lap onto the post's front face
LT_BAY_EDGE_POST_RIVET_IN = LT_BAY_EDGE_POST_LAP / 2   # 9.5 — post-leg rivet row from the post's outboard face (mid-lap)
assert LT_BAY_EDGE_POST_RIVET_IN >= 2 * LT_RIVET_D                                  # ≥2D to the leg's end
assert LT_BAY_EDGE_POST_RIVET_IN - LT_RIVET_D / 2 >= 2 * LT_FRAME_T                 # hole clear of the RHS corner radius (~2t)
assert min(LT_BAY_EDGE_RIVET_IN, LT_BAY_EDGE_L_LEG - LT_BAY_EDGE_RIVET_IN) >= 2 * LT_RIVET_D
LT_RIVET_GRIP_425 = (0.188 * 25.4, 0.250 * 25.4)   # 97525A425 material-thickness range (datasheet), mm
LT_RIVET_GRIP_435 = (0.313 * 25.4, 0.375 * 25.4)   # 97525A435 material-thickness range (datasheet), mm
assert LT_RIVET_GRIP_435[0] <= LT_BAY_EDGE_L_T + BAY_WALL_T + LT_FRAME_T <= LT_RIVET_GRIP_435[1]   # upstand → HDPE → post side wall: 9.4
assert LT_RIVET_GRIP_425[0] <= LT_BAY_EDGE_L_T + LT_FRAME_T <= LT_RIVET_GRIP_425[1]          # post leg → post front wall: 6.22
LT_SIDE_SEAL_T      = 20     # drum side light-seal EPDM baffle thickness (X), centered on the drum axis
LT_SIDE_SEAL_Z0     = LT_CAGE_BOT + 50          # its bottom, on the cage rail (top: as far below LT_CAGE_TOP)
LT_SIDE_FOOT        = (DRUM_CY - LT_HOUSING_R - DRUM_CAGE_YD_L - BRACE_RHS, LT_SIDE_SEAL_Z0 - LT_BBEAM_Z1)   # 30.2 × 11.9 — foam block under each side seal, on the axle beam: Yd · Z
# Foam strips stood on edge in the side walls' folds beside the fixed boxes and the apron's ends, floor → box top; and a steel bar under
# the apron base's near end, where it stands past the floor plate. Where the folds fall is only known on the container.
def side_wall_fold(x):
    """Lining plane → the side wall sheet's inside face, at this X."""
    d = abs((x - CONTAINER_FLAT_X + CONTAINER_CORR_PITCH / 2) % CONTAINER_CORR_PITCH - CONTAINER_CORR_PITCH / 2)
    return min(max(d - CONTAINER_CORR_CREST / 2, 0) / CONTAINER_CORR_WEB, 1) * (CONTAINER_CORRUGATION_DEPTH - CONTAINER_WALL_SHEET_T)


HP_FOLD_FOAM_X      = 14                        # strip's exterior face (X): it backs both the box and the apron base
HP_FOLD_FOAM_T, HP_FOLD_FOAM_L = HP_EPDM_T, HP_CAST_Z0           # 8694K97 on edge · length each side, floor to the corner casting (stopped at the box top it leaves a slit)
APRON_PACK_W, APRON_PACK_T = 25.4, FLOOR_PLATE_T                 # 5/16 × 1in bar, bedded in sealant
HP_TOP_SEAL_PAST    = 8                         # the fixed box's top strip runs this far past the box, against the leaf's strip
LT_BRG_OD           = 130    # SKF 6215 drum bearing OD (Ø75 × Ø130 × 25)
APRON_BASE_TOP      = LT_CAGE_BOT - 10          # 130 — pull-out apron fixed base top, 10mm under the swept cage bottom
APRON_STRIP_T       = 18                        # 18mm exterior ply (apron base + strips + lip/B2 battens)
# Apron-base brush (drum-bay center): a 1in tight-seal strip brush (McMaster 74715T207, 1/8in SS backing) held in a
# straight side-flange aluminum holder (McMaster 8813T54, Style C) screwed to the base's INTERIOR face, bristles standing up
# past the base top into the swinging cage's back bottom rail (hingepanel Sheet 16 Detail G).
APRON_BRUSH_H       = 25.4     # brush overall, backing bottom → bristle tip (1in, 74715T2)
APRON_BRUSH_BACKING = 3.18     # 1/8in square stainless backing
APRON_BRUSH_REACH   = 2        # bristle tips this far past the cage bottom (light-tight sweep)
APRON_BRUSH_Z0      = LT_CAGE_BOT + APRON_BRUSH_REACH - APRON_BRUSH_H   # 116.6 — brush backing bottom
APRON_HOLDER_T      = 5.56     # holder width (depth off the base face) — 7/32in (8813T54)
APRON_HOLDER_H      = 22.2     # holder overall height — 7/8in (8813T54); the mounting flange is 5/8in of it
APRON_HOLDER_WALL   = 0.8      # holder wall / flange thickness — 1/32in (8813T54)
APRON_HOLDER_CH_H   = 6.35     # brush channel at the flange top: 7/8in overall − 5/8in flange
APRON_HOLDER_LIP    = APRON_HOLDER_CH_H - APRON_HOLDER_WALL - APRON_BRUSH_BACKING   # 2.37 — channel lip above the backing top
APRON_HOLDER_Z1     = APRON_BRUSH_Z0 + APRON_BRUSH_BACKING + APRON_HOLDER_LIP   # holder top
APRON_HOLDER_Z0     = APRON_HOLDER_Z1 - APRON_HOLDER_H                          # holder bottom
APRON_BRUSH_YD      = (HP_JAMB_YD_L, HP_JAMB_YD_R + BRACE_RHS)   # (649.2, 1712.8) — brush + holder, under both jambs: 1,064mm
APRON_BRUSH_SCREW_PITCH = 150  # #6 × 5/8in rounded-head screws (91070A252, the latch pack) through the holder flange into the ply face
APRON_BRUSH_SCREW_L = 15.9     # #6 × 5/8in
APRON_BRUSH_SCREW_Z = (APRON_HOLDER_Z0 + APRON_BRUSH_Z0 - APRON_HOLDER_WALL) / 2   # screw row, in the flange below the channel
APRON_CHAM          = APRON_STRIP_T             # 18 — 45° base↔strip chamfer across the thickness
APRON_LIP_DROP      = 36     # lip batten B1 downstand below the corner leaf bottom (the strip-top register)
APRON_B2_GAP        = 4      # strip batten B2 top sits this far under the lip downstand bottom
APRON_B2_H          = 54     # strip batten B2 height: the span latch's lower screw 12mm in from its lower edge
APRON_B2_SCREW_DN   = 23     # its screws to the strip, below its top edge
# Pivot corner (hingepanel Sheet 16): the far pull-out strip stops APRON_FIX_W short of the far wall, clear of the pivot post.
# A ply plate on the leaf and one on the fixed base close the rest, a 6mm EPDM strip between them and under the leaf plate.
# A thin backing on the leaf plate laps the strip's end joint from outside, so the strip still pulls out into the darkroom.
APRON_PIVOT_SEAL_T  = 6      # EPDM strip under + at the end of the leaf plate, compressed (mm)
APRON_PIVOT_LEAF    = (C_WID - APRON_FIX_W, PIVOT_YD)                         # (2162, 2287) — leaf plate Yd
APRON_PIVOT_FIXED   = (PIVOT_YD + APRON_PIVOT_SEAL_T, C_WID)                  # (2293, 2362) — fixed plate Yd
APRON_PIVOT_LAP     = 30     # backing laps this far over the strip's end and over the leaf plate (mm)
APRON_PIVOT_BACK_T  = 3.175  # 1/8in black HDPE, a panel-skin offcut (mm)
APRON_PIVOT_CLEAT_Z = (94, 246)   # fixed plate's cleat, lapping the base below and the plate above (mm)
APRON_STRIP_TOP     = PANEL_FLOOR_GAP_SIDE                                        # 282 — corner leaf bottom = pull-out strip top
APRON_STRIP_NEAR    = (0, HP_JAMB_YD_L)                                           # near corner zone Yd (0..649.2), to the near center-zone jamb
APRON_STRIP_FAR     = (HP_JAMB_YD_R + BRACE_RHS, C_WID - APRON_FIX_W)             # far corner zone Yd (1712.8..2162), from the far jamb
# The apron pieces as cut from the sheet: the plywood cut sheets and hingepanel Sheet 16 both read these.
APRON_BASE_BLANK    = (C_WID, APRON_BASE_TOP - FLOOR_PLATE_T)                     # (2362, 122) — fixed full-width base, on the 8mm sub-plate
APRON_NEAR_BLANK    = (APRON_STRIP_NEAR[1] - APRON_STRIP_NEAR[0], APRON_STRIP_TOP - APRON_BASE_TOP + APRON_CHAM)  # (649.2, 170), chamfer included
APRON_FAR_BLANK     = (APRON_STRIP_FAR[1] - APRON_STRIP_FAR[0], APRON_STRIP_TOP - APRON_BASE_TOP + APRON_CHAM)    # (449.2, 170)
APRON_PIVOT_LEAF_Z0 = APRON_BASE_TOP + APRON_PIVOT_SEAL_T                         # 136 — pivot-corner leaf plate bottom, on its seal
APRON_PIVOT_LEAF_BLANK  = (APRON_PIVOT_LEAF[1] - APRON_PIVOT_LEAF[0], APRON_STRIP_TOP - APRON_PIVOT_LEAF_Z0)      # (125, 146) — swings with the leaf
APRON_PIVOT_FIXED_BLANK = (APRON_PIVOT_FIXED[1] - APRON_PIVOT_FIXED[0], APRON_STRIP_TOP - APRON_BASE_TOP)         # (69, 152) — fixed, past the pivot line
APRON_PIVOT_CLEAT_BLANK = (APRON_PIVOT_FIXED_BLANK[0], APRON_PIVOT_CLEAT_Z[1] - APRON_PIVOT_CLEAT_Z[0])           # (69, 152) — its cleat
# 4955N11 miniature L-handle cam latch, off eng-specs/4955N11_Miniature L-Handle Cam Latch.pdf, the middle of its three cams swapped for the longest (mm).
# Depths run from the mounting face. The drawing gives no size for those marked *: scaled from it.
CAM_LATCH = dict(flange_d=0.87 * 25.4, flange_t=2.5, out=0.54 * 25.4, head_d=17, handle_w=0.31 * 25.4, handle_l=1.26 * 25.4, body_d=16, body_af=0.56 * 25.4,   # flange_t *, head_d *
                 body_in=11.5, boss_in=0.53 * 25.4, boss_d=12, nut_d=20.8, nut_t=3, grip_max=0.20 * 25.4,                                                    # body_in *, boss_d *, nut *
                 cam_l=0.94 * 25.4, cam_w=0.47 * 25.4, cam_t=0.08 * 25.4, cam_in=0.77 * 25.4, cam_far=0.92 * 25.4, screw_d=9, screw_in=0.85 * 25.4)          # cam_far *, screw *
APRON_LATCH_W       = 22     # 1590A13 draw latch width (0.87in)
APRON_LATCH_PRJ     = 13     # 1590A13 projection off the mounting face (0.50in)
APRON_LATCH_BODY_H  = 46     # 1590A13 lever body length (Z)
APRON_LATCH_KEEPER_H = 24    # 1590A13 keeper length (Z)
APRON_LATCH_KEEPER_T = 3     # 1590A13 keeper plate thickness
APRON_LATCH_GAP     = 2      # body / keeper stand-off from the joint they span
APRON_LATCH_IN_STILE = 110   # latch inset from the strip's door-frame (outboard) end — keeps it off the end stile
APRON_LATCH_IN_BAY  = 45     # latch inset from the strip's drum-bay (inboard) end
# Right walkway (IBC end): the deck's INNER (tray-facing) edge is anchored to the tray module
# (X4329); its OUTER edge lands on the shared COMBINED-CORNER-PLATE FACE (F1, 2026-08-18) —
# RAIL_X_R − FP_CORNER_SEAT_PLATE_W/2 = 4574 — so the cantilever rectangle no longer overruns the
# plate (the old 300mm deck ran to the tray edge X4629, 55mm into the plate → solid + bolt clashes).
WALKWAY_RIGHT_X   = PROC_TRAY_X_R - WALKWAY_W                 # = 4329mm — INNER (tray-facing) edge
WALKWAY_RIGHT_X_R = RAIL_X_R - FP_CORNER_SEAT_PLATE_W // 2    # = 4574mm — OUTER edge = combined-plate face
WALKWAY_RIGHT_W   = WALKWAY_RIGHT_X_R - WALKWAY_RIGHT_X       # = 245mm  — actual right-deck width (was 300)
# Near + far deck END SEATS: the deck overhangs its first and last wall bracket by about 200mm, so each deck end rests on a
# 2×1 tube seat (the arm section) welded to the walkway frame it meets — the tip of the end floor-leg arm at the left, the
# inner long beam at the right. Yd starts are for the near deck; the far deck's are their mirror.
WALKWAY_END_SEAT_W    = WALKWAY_BRACKET_ARM_W     # 50.8 — seat size along X, under the deck end (mm)
WALKWAY_END_SEAT_L    = 160                       # seat length along Yd (mm)
WALKWAY_END_SEAT_YD_L = 140                       # near-left seat start: covers the floor-leg arm at Yd 250
WALKWAY_END_SEAT_YD_R = 62                        # near-right seat start: past the wall cleat's shelf


def left_wk_leg(yd):
    """(post, foot) widths along Yd of the left walkway's floor leg at yd: a punch-out leg's post is as wide as its arm."""
    wide = WALKWAY_LEFT_WIDE_YD_L <= yd <= WALKWAY_LEFT_WIDE_YD_R
    return (LEFT_WK_CANT_POST_WIDE, LEFT_WK_CANT_FOOT_W_WIDE) if wide else (LEFT_WK_CANT_POST, LEFT_WK_CANT_FOOT[1])


def walkway_end_seats():
    """[(key, x0, yd0)] of the four seats, each WALKWAY_END_SEAT_W × WALKWAY_END_SEAT_L on plan."""
    out = []
    for side, x, y in (("left", WALKWAY_LEFT_X + WALKWAY_W, WALKWAY_END_SEAT_YD_L), ("right", WALKWAY_RIGHT_X - WALKWAY_END_SEAT_W, WALKWAY_END_SEAT_YD_R)):
        out += [(f"near-{side}", x, y), (f"far-{side}", x, C_WID - y - WALKWAY_END_SEAT_L)]
    return out
# Near walkway widened section — 500mm-wide access band for the chem shelf + EP column + spray-bar operating room, between
# the 2nd and 6th wall brackets (WALKWAY_BRACKET_XS). The slit cuts only to the tray lip (Yd=80), not the full depth.
WALKWAY_NEAR_WIDE_W   = 500             # widened section width (mm)
_NX0 = WALKWAY_LEFT_X + WALKWAY_W                       # near walkway start = 580
_SLIT_CX = (_NX0 + WALKWAY_RIGHT_X) // 2                # spray bar slit center X = 2454
SPRAY_BAR_SLIT_X = _SLIT_CX                              # 2454 — spray-bar pole slit centre X in the near walkway (NOT the pinhole X — 12mm right of PH_X since 2026-12-15)
SPRAY_BEAM_X_L  = PROC_TRAY_X_L + 30                    # = 310mm — left STATION DATUM (carriage/clamp X reference) — NOT the tube end: the tube runs SPRAY_CARRIAGE_OVERHANG past it (SPRAY_BEAM_TUBE_X_L)
SPRAY_BEAM_X_R  = 2 * _SLIT_CX - SPRAY_BEAM_X_L         # = 4598mm — right STATION DATUM, mirrors X_L about the slit CL so the span is even — NOT the tube end (SPRAY_BEAM_TUBE_X_R)
SPRAY_BEAM_SPAN = SPRAY_BEAM_X_R - SPRAY_BEAM_X_L       # = 4288mm — station-datum span (the support span for the sag check) — even, so the CL ball joint and nozzle stations land on whole mm; the jets span the manifold between the carriages (SPRAY_NOZZLE_X_L..X_R)
# The widened section is its OWN grate panel, butted on the outer widened brackets: each width change lands ON a
# bracket (2nd and 6th stations), carried by a transition bearing plate welded on that arm (rev 2026-12-11).
WALKWAY_NEAR_WIDE_X_L = WALKWAY_BRACKET_XS[1]          # 1052 — left transition bracket
WALKWAY_NEAR_WIDE_X_R = WALKWAY_BRACKET_XS[5]          # 3276 — right transition bracket
WALKWAY_TRANSITION_PLATE_W = 54     # transition bearing plate, X (flat bar on the arm top; the two grate ends butt on it): as wide as its side welds leave room for on the flat of the arm
WALKWAY_TRANSITION_PLATE_T = 3/16 * 25.4   # 3/16in plate · its thickness — the transition arm is set down by this so the deck stays level
# Molded GRP grating mesh (walkway-grp-panel: 1in deep, 1-1/2in square mesh). A narrow cut feature must hold two WHOLE
# bars (a hold-down clip's crown bears on two), each cut GRP_EDGE_CLR outside a bar face; the cut plan registers the
# pieces on the bar grid (datum: the panel's edge bars). Bar width from a distributor listing — check it on the panel.
GRP_MESH_P   = 1.5 * 25.4    # 38.1 — bar pitch, both ways
GRP_BAR_W    = 0.25 * 25.4   # 6.35 — bar top width (Zoro listing for 1in × 1-1/2in molded grating; verify)
GRP_EDGE_CLR = 1.0           # cut at least this far outside a bar face


def grp_strip_holds_two_bars(lo, hi, phase=GRP_BAR_W / 2):
    """Does the cut strip lo..hi (mm, along one mesh axis) hold two adjacent WHOLE bars, each with GRP_EDGE_CLR to the
    cut? Bar centers sit at phase + k·GRP_MESH_P (phase measured from the panel's edge-bar datum)."""
    k0 = math.ceil((lo + GRP_EDGE_CLR + GRP_BAR_W / 2 - phase) / GRP_MESH_P)
    c = phase + k0 * GRP_MESH_P
    return c - GRP_BAR_W / 2 - GRP_EDGE_CLR >= lo - 1e-9 and c + GRP_MESH_P + GRP_BAR_W / 2 + GRP_EDGE_CLR <= hi + 1e-9


def _near_ear():
    """Smallest ear (0.05mm steps) that covers half the transition arm and lets ONE placement of the widened piece give
    BOTH ears two whole bars — the joints are 1828mm apart, not a whole number of cells, so a one-cell ear only
    registers at one end. Returns (ear, x offset of the piece's ear edge from a bar-grid datum)."""
    span = WALKWAY_NEAR_WIDE_X_R - WALKWAY_NEAR_WIDE_X_L
    e = max(WALKWAY_BRACKET_ARM_W_WIDE / 2, GRP_MESH_P + GRP_BAR_W + 2 * GRP_EDGE_CLR)
    while True:
        L = span + 2 * e
        for i in range(int(GRP_MESH_P * 20)):
            o = i / 20
            if grp_strip_holds_two_bars(o, o + e) and grp_strip_holds_two_bars(o + L - e, o + L):
                return round(e, 2), o
        e += 0.05


# The widened piece's outer band (Yd past the standard depth) runs past each joint over the transition arm the narrow
# piece leaves bare — an EAR wide enough to hold two whole grating bars (see _near_ear) — and is notched
# EAR × WALKWAY_W where it butts the narrow piece. Its hold-down clips stay over the arm, not at the ear tip.
WALKWAY_NEAR_WIDE_EAR, WALKWAY_NEAR_WIDE_EAR_PHASE = _near_ear()   # 61.75 · 37.05
assert WALKWAY_NEAR_WIDE_EAR >= WALKWAY_BRACKET_ARM_W_WIDE / 2
WALKWAY_WIDE_BRACKET_T = 3/8 * 25.4     # widened bracket plate thickness (mm) — 3/8in, heavier than the std 5/16in
WALKWAY_WIDE_BRACKET_H = 200            # widened bracket vertical leg height (mm) — taller for 4-bolt pattern
# Every grate WALL edge stands off the wall by the widest wall plate (widened bracket / combined corner plate) so it
# clears the 8–10mm bracket plates. The near/far decks keep their full nominal depth and shift inboard by the gap,
# and the wall arms reach the gap further so the grate inner edge stays supported; the left/right decks run wall to
# wall in Yd and are trimmed.
WALKWAY_GRATE_WALL_GAP = math.ceil(WALKWAY_WIDE_BRACKET_T)       # 10 — whole mm, at least the widest wall plate
WALKWAY_NEAR_EDGE_YD, WALKWAY_FAR_EDGE_YD = WALKWAY_GRATE_WALL_GAP + WALKWAY_NEAR_WIDE_W, C_WID - WALKWAY_GRATE_WALL_GAP - WALKWAY_W      # inner edges of the decks at the spray bar's slit
SPRAY_SLIT_NEAR_L, SPRAY_SLIT_FAR_L = WALKWAY_NEAR_EDGE_YD - PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR - WALKWAY_FAR_EDGE_YD                  # = 430, 228 — edge to tray lip
SPRAY_SLIT_NEAR_REST, SPRAY_SLIT_FAR_REST = WALKWAY_NEAR_WIDE_W - SPRAY_SLIT_NEAR_L, WALKWAY_W - SPRAY_SLIT_FAR_L      # = 70, 72 — deck left whole behind it
WALKWAY_DECK_BEVEL     = 6    # 45° bevel under the wall edge of the near and far decks and the transition plates, over the weld on top of each bracket arm (mm)
WALKWAY_LR_GRATE_L     = C_WID - 2 * WALKWAY_GRATE_WALL_GAP      # 2342 — left/right deck length (Yd) between the plates
WALKWAY_ARM_REACH      = WALKWAY_GRATE_WALL_GAP + WALKWAY_W            # 310 — standard near/far wall-arm reach from the wall face (tip = grate inner edge)
WALKWAY_ARM_REACH_WIDE = WALKWAY_GRATE_WALL_GAP + WALKWAY_NEAR_WIDE_W  # 510 — widened (EP/battery) wall-arm reach
WALKWAY_FAR_INNER_YD   = C_WID - WALKWAY_ARM_REACH                     # 2052 — far deck inner (tray-facing) edge = far arm tips
# ── Muslin-drop notches (rev 2026-07-23) ──
# A grate notch bitten out of the INBOARD (open-tray-facing) edge of the LEFT and RIGHT walkways,
# at the far end (near the image plane), so the exposed muslin can be slid off the image plane
# (far wall) and dropped into the open wash tray. GRATE-ONLY — brackets, beams, and the shared
# film-rail corner plate are untouched.
WALKWAY_MUSLIN_NOTCH_DX = 100   # depth into the walkway from the tray-facing (inboard) edge (X, mm)
WALKWAY_MUSLIN_NOTCH_DY = 150   # width along the tray-facing edge (Yd, mm) = the open drop band in front of the far deck
WALKWAY_MUSLIN_NOTCH_YD0 = WALKWAY_FAR_INNER_YD - WALKWAY_MUSLIN_NOTCH_DY           # 1902 — notch Yd start; the notch ends at the far deck inner edge (YD0 + DY = 2052)
WALKWAY_MUSLIN_NOTCH_L_X1 = WALKWAY_LEFT_X + WALKWAY_W                              # 580 — left walkway INBOARD (tray) edge
WALKWAY_MUSLIN_NOTCH_L_X0 = WALKWAY_MUSLIN_NOTCH_L_X1 - WALKWAY_MUSLIN_NOTCH_DX     # 480 — left notch cut in from X580
WALKWAY_MUSLIN_NOTCH_R_X0 = WALKWAY_RIGHT_X                                        # 4329 — right walkway INBOARD (tray) edge
WALKWAY_MUSLIN_NOTCH_R_X1 = WALKWAY_MUSLIN_NOTCH_R_X0 + WALKWAY_MUSLIN_NOTCH_DX     # 4429 — right notch cut in from X4329

# ── Right walkway — CANTILEVER-RECTANGLE support (rev12; replaces the ceiling hangers) ──
# A closed rectangle (2 long beams + 2 end beams) under the deck, supported at mid-span by 2
# CENTER cantilever arms off the IBC corridor uprights (half-lapped where the long beams cross).
# LEFT corners on wall cleats; RIGHT corners on a COMBINED plate shared with the bottom film
# rail.  Single-sourced here so the 3D builders (overview / walkway / corridor-water) AND the 2D
# fab drawings dimension the right walkway from ONE place (promoted from generate_sketchup_model.py,
# Phase 1, 2026-08-18).
RWK_X_L = WALKWAY_RIGHT_X                              # 4329 — deck left edge
RWK_X_R = WALKWAY_RIGHT_X + WALKWAY_RIGHT_W            # 4574 — deck right edge (= WALKWAY_RIGHT_X_R, lands on the combined-plate seat; F1-shortened deck = 245mm)
RWK_GRATE_Z = WALKWAY_H - WALKWAY_GRATE_T              # 115 — grate bottom
RWK_ARM_BOT, RWK_ARM_TOP = LEFT_WK_CANT_ARM_Z0, RWK_GRATE_Z   # arm underside Z89.6 (matches the LEFT arm; single-sourced) — 11.5mm over the full-width 1½ spray beam
RWK_AH = RWK_ARM_TOP - RWK_ARM_BOT                     # 25.4 (2×1in section, 1in deep — #26)
RWK_ARM_W = 50.8                                       # 2in — arm width in Yd (2×1in section)
# Arm = SOLID 2×1 flat bar (a notched partial section must be solid to be strong — a notched HOLLOW
# tube opens into a weak channel; the un-notched LEFT cantilevers stay tube). Half-lap split REBALANCED
# to the moment: DEEP arm notch at the tip (low moment) and SHALLOW at the post end (high moment → the
# OUTER beam takes the deep notch). Sized in ibc_frame_load.arm_notch_check().
RWK_HL_TIP  = round(RWK_ARM_BOT + 6, 1)               # 95.6 — TIP crossing split: arm keeps 6 (M≈30 Nm); inner beam keeps 19.4 (1in bar: one side of each split is x.4; 2026-12-14, was 5.4/20)
RWK_HL_POST = round(RWK_ARM_TOP - 9, 1)              # 106.0 — POST crossing split: outer beam keeps 9; arm keeps 16.4 (M≈267 Nm, needs ≥15.9 for SF 2 — 10/15.4 gave SF 1.88) (2026-12-14, was 9.4/16)
RWK_HL_SCREW_D = 5    # half-lap hold-down: M5 flat-head DOWN from the top, countersunk flush in the long beam's 0.120 top wall
RWK_HL_SCREW_L = 25   # 18-8 SS hex-drive flat head, ISO 10642 (head Ø10 × 2.8, McMaster 92125A family drawing), threaded into an M5 tap in the solid arm — installs in place; tip 0.4 above the arm's underside
RWK_HL_SCREW_HEAD_D = 10
# WF3 — right-walkway wall anchors: each wall cleat (left corners) takes 2 horizontal M12 wall bolts (one below the
# shelf, one above the beam) and each combined corner plate (right corners) 4 (its corners); near + far wall.
RWK_CLEAT_WALL_BOLTS = 2
FP_BR_PLATE_WALL_BOLTS = 4
WF3_WALL_BOLTS = 2 * (RWK_CLEAT_WALL_BOLTS + FP_BR_PLATE_WALL_BOLTS)   # = 12
RWK_BEARER_W = 50.8                                    # 2in — long-beam width in X (2×1in section)
RWK_BEARER_XS = (RWK_X_L, RWK_X_R - RWK_BEARER_W)      # long-beam left edges
RWK_CLEAT_CX = RWK_X_L + int(RWK_BEARER_W) // 2        # 4354 — wall cleat: its two wall bolts, under the inner beam's middle
RWK_CLEAT_EXT_W = 90                                   # outside plate, centered on the bolts (mm)
RWK_CLEAT_X = (RWK_CLEAT_CX - RWK_CLEAT_EXT_W / 2, RWK_X_L + RWK_BEARER_W)   # 4309–4379.8 — inside plate + shelf: end at the inner beam's face, clear of the end beam
assert RWK_CLEAT_X[1] - RWK_CLEAT_CX >= 1.5 * 12, "wall cleat: M12 too near the cut edge"
RWK_BEARER_Z0 = RWK_ARM_TOP - RWK_AH                   # 89.6 — long-beam soffit (2×1in, 1in deep — #26: 2×⅞ non-stock). Deck kept at 140 (Option B), so 11.5mm spray-beam clearance. Stiffness held by the 2 mid-span center arms (built below).
RWK_X_UP = IBC_COL_X - 20                              # 4673 — deep-box FRONT upright (= cp.FRONT_X); reconciled from the stale +60/4734 portal (flag 4)
RWK_UP_YDS = (CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR - IBC_FRAME_RHS)   # 1046, 1266
# Grate hold-down clips (WF5): one at each corner of every clipped grate piece, no intermediates and no clip shared
# across a butt joint (2026-12-18). The left deck lifts out by gravity (no clips).
WALKWAY_GRP_PANEL_L = 3048            # 10 ft molded-GRP panel length (mm)
WALKWAY_RIGHT_GRATE_PIECES = len(RWK_UP_YDS) + 1                        # 3 — split at the cantilever-arm centers
WALKWAY_NEAR_GRATE_PIECES  = 3                                          # door-end lift-out band · widened · standard
WALKWAY_FAR_GRATE_PIECES   = math.ceil((WALKWAY_RIGHT_X - (WALKWAY_LEFT_X + WALKWAY_W)) / WALKWAY_GRP_PANEL_L)   # 2 — one seam
RWK_COVER_SCREW_N = 4                                    # corners held by the pipe cover's screws instead of clips
WALKWAY_GRATE_CLIP_N = 4 * (WALKWAY_RIGHT_GRATE_PIECES + WALKWAY_NEAR_GRATE_PIECES + WALKWAY_FAR_GRATE_PIECES) - RWK_COVER_SCREW_N   # 28
# Clip hold-down into a CLOSED tube (2026-12-19): the saddle (Type M) clip's crown bears on the grate top and one A4
# M6 screw drops between the bars into an M6 RIVET NUT set in the support tube's top wall — blind (no access inside
# the tube), a full machine thread the 0.120in wall can't give, and the screw comes out for a lift-out piece. The
# rivet nut is the shared McMaster 95105A183 (ll-rivnut-m6; eng-specs): Ø10 drill, flange Ø12.7 × 0.8, installed
# 9.7, grip 0.7–4.2mm. A solid support (the right-walkway flat-bar arms) is tapped M6 direct.
WALKWAY_CLIP_SCREW_D, WALKWAY_CLIP_SCREW_L = 6, 40
WALKWAY_CLIP_IN = 20                                     # clip screw, in from the end of its grate piece
WALKWAY_SEAM_CLIP_X = 15                                 # clip screw to the far deck's seam: the rivet nut clears the side walls of the 2in arm.
#   Also at both ends of the right deck's center section: 10mm in from the ends of the outer beam's two runs
WALKWAY_FILM_CLIP_IN = 6                                 # the right deck's two clips beside the film's BR tilt way (walkway_film_clips) stand this much further in on their beam
WALKWAY_JOINT_CLIP_X = 17.1                              # clip screw to the panel joint, on a transition plate
WALKWAY_JOINT_CLIP_YDS_WIDE = (120, WALKWAY_NEAR_WIDE_W - 80)    # the widened panel's pair (the outer one on its ear)
WALKWAY_JOINT_CLIP_YDS_STD = (170, WALKWAY_W - 40)               # the standard panel's pair
assert WALKWAY_TRANSITION_PLATE_W / 2 - WALKWAY_JOINT_CLIP_X >= 1.5 * WALKWAY_CLIP_SCREW_D, "transition plate: clip screw too near its edge"
assert WALKWAY_TRANSITION_PLATE_W / 2 + WALKWAY_TRANSITION_PLATE_T <= WALKWAY_BRACKET_ARM_W_WIDE / 2 - 2 * WALKWAY_BRACKET_ARM_T, "transition plate: side weld runs off the flat of the arm"


assert WALKWAY_BRACKET_ARM_W / 2 - WALKWAY_SEAM_CLIP_X - WALKWAY_BRACKET_ARM_T > 6.5, "far seam: a clip's rivet nut meets the side wall of the arm"


def walkway_film_clips():
    """{piece: (x, yd)} of the two clips moved in: either side of the right deck's far joint, corridor side."""
    x, joint = RWK_BEARER_XS[1] + RWK_BEARER_W / 2 - WALKWAY_FILM_CLIP_IN, RWK_UP_YDS[1] + RWK_ARM_W / 2
    return {"right-center": (x, joint - WALKWAY_SEAM_CLIP_X), "right-far": (x, joint + WALKWAY_CLIP_IN)}


def walkway_corner_points():
    """[(piece, x, yd)] of the hold-down screws: one at each corner of every fixed grate piece (the left deck has none). A deck
    end's clips stand on its tube seat; at a width transition the two pieces share one bearing plate."""
    g, a, b, m = WALKWAY_GRATE_WALL_GAP, WALKWAY_LEFT_X + WALKWAY_W, WALKWAY_RIGHT_X, WALKWAY_CLIP_IN
    seat = {key: (y + m, y + WALKWAY_END_SEAT_L - m) for key, _, y in walkway_end_seats()}
    j, std, wide = WALKWAY_JOINT_CLIP_X, WALKWAY_JOINT_CLIP_YDS_STD, WALKWAY_JOINT_CLIP_YDS_WIDE
    tl, tr = WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R
    seam = max(x for x in WALKWAY_BRACKET_XS if x - a <= WALKWAY_GRP_PANEL_L)
    far = (C_WID - g - WALKWAY_W + m, C_WID - g - m)
    beams = [x + RWK_BEARER_W / 2 for x in RWK_BEARER_XS]
    cuts = [g] + [y + RWK_ARM_W / 2 for y in RWK_UP_YDS] + [C_WID - g]
    ends = [("near-lift", a + m, seat["near-left"]), ("near-lift", tl - j, std), ("near-right", tr + j, std), ("near-right", b - m, seat["near-right"]),
            ("far-1", a + m, seat["far-left"]), ("far-1", seam - WALKWAY_SEAM_CLIP_X, far), ("far-2", seam + WALKWAY_SEAM_CLIP_X, far), ("far-2", b - m, seat["far-right"])]
    out = [(piece, x, y) for piece, x, ys in ends for y in ys]
    out += [("near-widened", x + s * e * j, y) for x, s in ((tl, 1), (tr, -1)) for e, y in zip((1, -1), wide)]
    out += [("right-" + piece, x, y) for piece, y0, y1 in zip(("near", "center", "far"), cuts, cuts[1:]) for x in beams for y in (y0 + (m if piece != "center" else WALKWAY_SEAM_CLIP_X), y1 - (m if piece != "center" else WALKWAY_SEAM_CLIP_X))]
    moved = {(piece, beams[1], y): (piece, x, y) for piece, (x, y) in walkway_film_clips().items()}
    return [moved.get(c, c) for c in out]


def rwk_cover_screws():
    """[(x, yd)] of the pipe cover's four screws: it stands on the corners where the near and center sections of the right deck meet,
    so its screws take those four clips' places and hold the grating there."""
    joint = RWK_UP_YDS[0] + RWK_ARM_W / 2
    return [(x, y) for piece, x, y in walkway_corner_points() if piece in ("right-near", "right-center") and abs(y - joint) < 2 * WALKWAY_CLIP_IN]


def walkway_clip_points():
    """[(piece, x, yd)] of the grate hold-down clips: every corner but the four under the pipe cover."""
    cover = rwk_cover_screws()
    return [p for p in walkway_corner_points() if p[1:] not in cover]


assert sum(q[1:] in walkway_film_clips().values() for q in walkway_clip_points()) == 2
assert RWK_BEARER_W / 2 - WALKWAY_FILM_CLIP_IN - WALKWAY_BRACKET_ARM_T > 6.5, "clip beside the film: its rivet nut meets the side wall of the beam"
assert len(walkway_clip_points()) == WALKWAY_GRATE_CLIP_N and len(rwk_cover_screws()) == RWK_COVER_SCREW_N
WALKWAY_CLIP_CROWN_T = 3        # saddle-clip crown thickness over the grate (est. — confirm on the clip at order)
WALKWAY_CLIP_RIVNUT_DRILL, WALKWAY_CLIP_RIVNUT_FLANGE_D, WALKWAY_CLIP_RIVNUT_FLANGE_T = 10, 12.7, 0.8
WALKWAY_CLIP_RIVNUT_BODY_D, WALKWAY_CLIP_RIVNUT_L = 9.9, 9.7
assert (WALKWAY_GRATE_T + WALKWAY_CLIP_CROWN_T - WALKWAY_CLIP_SCREW_L
        > -(WALKWAY_BRACKET_ARM_H - WALKWAY_BRACKET_ARM_T)), "clip screw bottoms out in the 1in support tube"
assert WALKWAY_GRATE_T + WALKWAY_CLIP_CROWN_T - WALKWAY_CLIP_SCREW_L < -(WALKWAY_CLIP_RIVNUT_L - WALKWAY_CLIP_RIVNUT_FLANGE_T), \
    "clip screw doesn't reach through the rivet nut"
# WF7 — right-walkway BEAM LOCKS (4), the grating-clip screw and the handle screw re-used. LEFT corners: M6×40 hex down through the
# inner long beam (Ø6.6 both walls) into an M6 tap in the wall cleat's shelf. RIGHT corners: M6×20 hex from the outboard side through the
# corner plate's upstand into an M6 rivet nut in the outer beam's side wall (blind), its flange in a spot-face on the upstand.
RWK_SHELF_T, RWK_UPSTAND_T = 3/8 * 25.4, 5/16 * 25.4   # wall-cleat shelf · corner-plate upstand (mm) — 3/8 · 5/16in plate
RWK_LOCK_TOP_L, RWK_LOCK_SIDE_L = WALKWAY_CLIP_SCREW_L, 20                 # 91280A342 · 91287A137 (mm)
RWK_LOCK_CLR_D = 6.6                                     # M6 clearance (ISO 273 medium)
RWK_LOCK_YD_CLEAT, RWK_LOCK_YD_PLATE = 45, 38            # screw stations off the wall's inner face (mm); the cleat's stands clear of the corner grating clip's rivet nut
RWK_LOCK_SPOT_D, RWK_LOCK_SPOT_DEPTH = 14, 1             # upstand spot-face for the rivet-nut flange (mm)
RWK_LOCK_POCKET_D, RWK_LOCK_POCKET_DEPTH = 14, 5         # pocket in the grating's underside over the cleat screw's head (mm)
RWK_LOCK_TAIL = round(RWK_LOCK_TOP_L - RWK_AH - RWK_SHELF_T, 1)            # 5.1 — left screw's tip below the shelf (mm)
assert 2 <= RWK_LOCK_TAIL <= 6, "left beam lock: full thread in the shelf, short tail below it"
assert RWK_LOCK_SIDE_L - (RWK_UPSTAND_T - RWK_LOCK_SPOT_DEPTH) >= WALKWAY_CLIP_RIVNUT_L, "right beam lock doesn't reach through the rivet nut"
assert WALKWAY_CLIP_RIVNUT_FLANGE_D <= RWK_AH - 4 * WALKWAY_BRACKET_ARM_T and WALKWAY_CLIP_RIVNUT_FLANGE_T < RWK_LOCK_SPOT_DEPTH, "rivet nut: flange on the flat of the beam's side wall / inside the spot-face"
# CJ BEARING-TYPE end-plate.  BOTH M12 sit ABOVE the arm weld toe (Z120) as a tension bolt group; the taller
# plate bears compression at the bottom against the upright.  This clears the 3-way corner congestion — the
# corridor bottom frame X-rail (Z12–63) runs below with NO bolt near it, and neither bolt fouls the welded
# arm (Z90–115).  A walkway support is DOWN-load only (no uplift), so the asymmetric bearing-type joint is
# appropriate (2026-08-17).  The plate top rises to Z227 (bottom unchanged at Z37).
RWK_J6_BOLT_ZS = (WALKWAY_BRACKET_UPPER_BOLT_Z, WALKWAY_BRACKET_UPPER_BOLT_Z + 30.0)   # Z175 / Z205 — lower bolt matches the cantilever grate-clearance rule (nut clears the deck by WALKWAY_BOLT_GRATE_CLEAR), upper 30mm above; both well above the arm (raised from Z140/Z170 so the nuts torque clear of the dropped-in grate)
RWK_J6_EP_H    = 190.0                                       # end-plate height: top (Z227) clears the raised upper bolt (Z205) by 22mm ≥ 1.5·D (M12 edge), and the base bears at Z37 — verified by check_interference.py --bolts
# ── Pipes across the near right-walkway arm ───────────────────────────────────────────────────────────
# The four under-walkway lines step up over the arm on real 45° elbows: a socket elbow (Spears 417-005) with a street
# elbow (Spears 427-005) pushed straight into it, its plug cut PVC45_PLUG_CUT shorter so the crest stays below the deck.
# mm, 1/2in Sch 40, Spears SCH40TECH p. 32: H center → socket end, J center → socket bottom, M hub Ø; the street elbow's
# H/J are its plug side, H1/J1 its socket side. Charlotte's 417-005 is longer and gives a rise too high for the cover.
PVC45_SOCKET = dict(H=1 * 25.4, J=1/4 * 25.4, M=(1 + 3/32) * 25.4)
PVC45_STREET = dict(H=(1 + 3/8) * 25.4, H1=(1 + 1/8) * 25.4, J=15/32 * 25.4, J1=1/4 * 25.4, M=(1 + 3/16) * 25.4)
PVC90_SOCKET = dict(H=PVC40_EL90_H["1/2"], J=PVC40_EL90_G["1/2"], M=(1 + 3/32) * 25.4)
PVC45_PLUG_CUT = 4
PVC40_SOCKET_HALF = (0.848 * 25.4, 0.836 * 25.4)         # 1/2in socket Ø at the mouth and at the bottom (ASTM D2466)
PVC40_BORE_HALF = 15.8                                   # 1/2in Sch 40 pipe bore Ø
RWK_PIPE_RISE = (PVC45_SOCKET["J"] + PVC45_STREET["H"] - PVC45_PLUG_CUT) * math.sqrt(0.5)      # 26.4 — one step, up and along
RWK_PIPE_Z0 = 102.55                                     # pipe center each side of the arm
RWK_PIPE_Z_WALL = round(RWK_PIPE_Z0 - 1.8, 2)            # 100.75 — the lanes fall to here toward the pinhole wall, so their elbows' hubs pass under the grating
RWK_PIPE_Z1 = RWK_PIPE_Z0 + RWK_PIPE_RISE                # 128.9 — over the arm: the pipe tops end 0.4mm under the deck
RWK_PIPE_CREST_YDS = (1038, 1105)                        # the socket elbows' centers, either side of the arm
RWK_PIPE_FOOT_YDS = (RWK_PIPE_CREST_YDS[0] - RWK_PIPE_RISE, RWK_PIPE_CREST_YDS[1] + RWK_PIPE_RISE)      # the street elbows' centers
RWK_PIPE_LEAN_YDS = (700, 950)                           # the lanes fall from RWK_PIPE_Z0 to RWK_PIPE_Z_WALL between these two support bars
RWK_PIPE_LEVEL = (0, 1)                                  # lanes that stay at the crest into the corridor (P-02, Blue trunk); the others step down again
assert RWK_PIPE_Z1 + PUMP_PIPE_OD / 2 < WALKWAY_H and RWK_PIPE_Z1 - PVC45_SOCKET["M"] / 2 >= RWK_ARM_TOP - 0.05, "pipes over the arm: out of the deck, or on the arm"
# The outer beam is OMITTED over the IBC-corridor bay between the two cantilever arms, so the lanes turn into the corridor in
# the clear at these Yds (index-matched to cp.RIBBON_LANE_X); lane 2 (DV-02 waste) runs on under the mouth spine, clear of its floor tab.
RWK_RIBBON_TURN_YDS = (1123, 1152.35, 1202, 1241)
RWK_NOTCH_FLOOR      = RWK_GRATE_Z - PUMP_PIPE_OD - 2  # 91.7 — generic open-top slot floor in _rwk_long_beam; never dimensioned

# ── The opening in the right deck over that crossing, and its cover ───────────────────────────────────
RWK_OPEN_X, RWK_OPEN_YD = (4384, 4520), (980, 1170)      # the opening over the elbows
RWK_OPEN_EXIT_YD = (1106, 1165)                          # it runs on to the deck's corridor edge for the two level lanes
RWK_ELBOW_POCKETS = ((4417, 1170, 4480, 1223), (4383, 1206, 4446, 1262))   # 3mm deep under the grating (x0, yd0, x1, yd1): the turning elbows of lanes 2 and 3, the first open to the opening
RWK_ELBOW_POCKET_DEPTH = 3
RWK_COVER_X, RWK_COVER_YD = (4329, 4558), (972, 1184)
RWK_COVER_T, RWK_COVER_RUBBER_T = 1/4 * 25.4, 1/8 * 25.4
RWK_COVER_T_MAX = 7.2                                    # a thicker plate (the seller allows 8.5) leaves the film's corner carriage too little: return it
RWK_COVER_BEVEL, RWK_COVER_BEVEL_EDGE = 5, 3             # all round · along the corridor edge, where the screws are
RWK_COVER_TAPE = (RWK_COVER_X[0] + 7, RWK_COVER_YD[0] + 7, RWK_COVER_X[1] - 20, RWK_COVER_YD[1] - 7)     # 1mm grip tape: stops short of the corridor edge, where the film's carriage passes lowest
RWK_COVER_TAPE_T = 1
RWK_COVER_RUBBER = [(RWK_COVER_X[0], RWK_COVER_YD[0]), (RWK_COVER_X[1], RWK_COVER_YD[0]), (RWK_COVER_X[1], RWK_OPEN_EXIT_YD[0]), (RWK_OPEN_X[1], RWK_OPEN_EXIT_YD[0]),
                    (RWK_OPEN_X[1], RWK_OPEN_YD[0]), (RWK_OPEN_X[0], RWK_OPEN_YD[0]), (RWK_OPEN_X[0], RWK_OPEN_YD[1]), (RWK_OPEN_X[1], RWK_OPEN_YD[1]),
                    (RWK_OPEN_X[1], RWK_OPEN_EXIT_YD[1]), (RWK_COVER_X[1], RWK_OPEN_EXIT_YD[1]), (RWK_COVER_X[1], RWK_COVER_YD[1]), (RWK_COVER_X[0], RWK_COVER_YD[1])]     # strips on the deck round the opening
RWK_OPEN_OUTLINE = [(RWK_OPEN_X[0], RWK_OPEN_YD[0]), (RWK_OPEN_X[1], RWK_OPEN_YD[0]), (RWK_OPEN_X[1], RWK_OPEN_EXIT_YD[0]), (RWK_X_L + WALKWAY_RIGHT_W, RWK_OPEN_EXIT_YD[0]),
                    (RWK_X_L + WALKWAY_RIGHT_W, RWK_OPEN_EXIT_YD[1]), (RWK_OPEN_X[1], RWK_OPEN_EXIT_YD[1]), (RWK_OPEN_X[1], RWK_OPEN_YD[1]), (RWK_OPEN_X[0], RWK_OPEN_YD[1])]
RWK_COVER_Z = (WALKWAY_H + RWK_COVER_RUBBER_T, WALKWAY_H + RWK_COVER_RUBBER_T + RWK_COVER_T)     # 143.2 – 149.5
# The makers allow the hubs ±1/16in and the center-to-face lengths ±1/32in. A hub lies on the arm, so a big one would lift the cover:
# pick the smallest, and sand the top of one over RWK_HUB_FREE. The lengths are taken up by trimming the street elbow's plug.
RWK_COVER_SAG = 0.23                                     # the cover's most bend under 300 lb
RWK_HUB_FREE = math.floor((RWK_COVER_Z[0] - RWK_ARM_TOP - RWK_COVER_SAG) * 10) / 10      # 27.9 — hub Ø that clears the bent cover as it is
RWK_HUB_MAX = round(PVC45_SOCKET["M"] + 1/16 * 25.4, 1)            # 29.4 — the largest the maker may send
RWK_HUB_SAND = round(RWK_HUB_MAX - RWK_HUB_FREE, 1)                # 1.5 — most to sand off the top of one
RWK_HUB_WALL = round(RWK_HUB_FREE - RWK_HUB_MAX / 2 - PVC40_SOCKET_HALF[0] / 2, 1)     # 2.4 — wall left on that one
assert 2 * 13.8 * RWK_HUB_WALL / (PVC40_SOCKET_HALF[0] + RWK_HUB_WALL) > 5 * 0.31, "a sanded hub is too thin for the pumps' 45 psi (PVC design stress 13.8MPa)"
RWK_COVER_SCREW_L = 45                                   # M6 flat head, flush in the cover, into the clip's own rivet nut
RWK_DECK_SEAT_YD1 = 1183.6                               # the deck seat on the near arm's corridor side: 2×1 tube, arm face → here
RWK_DECK_SEAT_REST_T = 1/8 * 25.4                        # rubber under the two level pipes on that seat
RWK_DECK_SEAT_REST = (4536, 1108, RWK_X_R, 1163)         # (x0, yd0, x1, yd1): past P-02's elbow, to the seat's edge
RWK_LAP_DRILL_Z = 102                                    # at the outer beam's laps the clips' Ø10 holes run on into the arm, to here: the nut and screw end in it


def rwk_deck_outlines():
    """[(suffix, outline)] of the right deck's three sections, split at the middle of each cantilever arm; the near joint steps
    round the opening over the pipe crossing, whose two halves the near and center sections carry."""
    x0, x1, (a, b), (c, d), (p, q) = RWK_X_L, RWK_X_L + WALKWAY_RIGHT_W, RWK_OPEN_X, RWK_OPEN_YD, RWK_OPEN_EXIT_YD
    near, far = (y + RWK_ARM_W / 2 for y in RWK_UP_YDS)
    y0, y1, n0, n1, nx = WALKWAY_GRATE_WALL_GAP, C_WID - WALKWAY_GRATE_WALL_GAP, WALKWAY_MUSLIN_NOTCH_YD0, WALKWAY_MUSLIN_NOTCH_YD0 + WALKWAY_MUSLIN_NOTCH_DY, WALKWAY_MUSLIN_NOTCH_R_X1
    return [("near", [(x0, y0), (x1, y0), (x1, p), (b, p), (b, c), (a, c), (a, near), (x0, near)]),
            ("center (corridor bridge)", [(x0, near), (a, near), (a, d), (b, d), (b, q), (x1, q), (x1, far), (x0, far)]),
            ("far", [(x0, far), (x1, far), (x1, y1), (x0, y1), (x0, n1), (nx, n1), (nx, n0), (x0, n0)])]


# ── Walkway grate pipe-clearance cutouts ──────────────────────────────────────────────────────────────
# RIGHT walkway: one slot across the four lanes at their drop beside the pinhole wall. NEAR walkway: the riser holes below.
RWK_GRATE_SLOT_X   = (4385, 4518)                        # X0..X1 — all 4 lanes' elbow hubs, 1.1mm clear each side
RWK_GRATE_SLOT_YDS = [(49, 86)]
# NEAR walkway: round holes for the 3 vertical risers that cross the deck near the pinhole wall — the
# tray-sump→P-04 suction, the TAP-01 fresh-water branch, and the BV-05 fresh-supply trunk.  (cx, cy, r);
# r = pipe OD/2 + ~6mm clearance.  X positions: tray-drain, TAP_X and the BV-05 riser (BV05_X) are constants.
TRUNK_WALL_YD      = PROC_TRAY_YD_NEAR - 16                   # 64 — the blue trunk, TAP-01 and BV-05 risers along the pinhole wall: 5mm off the tray's near rim, room for a clip between
NEAR_GRATE_HOLES   = [(PROC_TRAY_DRAIN_X, PROC_TRAY_PICKUP_YD, 16),          # tray-sump → P-04 suction riser (Ø21 → Ø32)
                      (TAP_X,             TRUNK_WALL_YD, 18),           # TAP-01 fresh-water branch riser (Ø25, 3/4in → Ø36)
                      (BV05_X,            TRUNK_WALL_YD, 16)]           # BV-05 fresh-supply trunk riser (Ø21 → Ø32)
# Inner long beam is CRANKED outboard around the muslin-drop rod slot: the rigid muslin batten drops
# straight down at the tray edge (X=RWK_X_L), which sits over the inner beam — so over the notch Yd the
# beam is jogged outboard by the full notch depth (its inboard face moves R_X0→R_X1) with angled ramps,
# vacating the entire notch footprint for the rod (5 mitered + welded tube pieces — see RWK_CRANK_MITER_DEG).
# Right walkway only — the left notch falls between floor-leg brackets, no beam under it. Tied to the
# muslin-notch constants so the crank can't drift from the notch it clears.
RWK_CRANK_N0   = WALKWAY_MUSLIN_NOTCH_YD0                              # 1902 — notch Yd start
RWK_CRANK_N1   = WALKWAY_MUSLIN_NOTCH_YD0 + WALKWAY_MUSLIN_NOTCH_DY    # 2052 — notch Yd end
RWK_CRANK_DX   = WALKWAY_MUSLIN_NOTCH_R_X1 - WALKWAY_MUSLIN_NOTCH_R_X0 # 100 — jog = notch depth (clears the full notch)
RWK_CRANK_RAMP = 100                                                  # angled ramp Yd length each side (centerline)
# MITERED AND WELDED (2026-12-19): five 2×1 tube pieces — near run · ramp-out · jog · ramp-in · far run — joined by
# full-penetration miter butt welds at the 4 bends (WW10). Each bend turns RWK_CRANK_DEG; every piece end is sawn
# RWK_CRANK_MITER_DEG off square (the bisector), so the ramps keep the full tube width. A miter corner sits
# RWK_CRANK_MITER_SET in Yd off its centerline bend; the jog's two bends are set that far OUTSIDE the notch so its
# inboard (inside) corners land exactly on N0/N1 and the notch stays fully clear.
RWK_CRANK_DEG       = math.degrees(math.atan2(RWK_CRANK_DX, RWK_CRANK_RAMP))                 # 45.0
RWK_CRANK_MITER_DEG = RWK_CRANK_DEG / 2                                                     # 22.5
RWK_CRANK_MITER_SET = RWK_BEARER_W / 2 * math.tan(math.radians(RWK_CRANK_MITER_DEG))       # 10.5
RWK_CRANK_Y0   = RWK_CRANK_N0 - RWK_CRANK_MITER_SET - RWK_CRANK_RAMP  # 1791.5 — ramp-out bend (centerline)
RWK_CRANK_Y1   = RWK_CRANK_N1 + RWK_CRANK_MITER_SET + RWK_CRANK_RAMP  # 2162.5 — ramp-in bend (centerline)
RWK_CRANK_BENDS = (RWK_CRANK_Y0, RWK_CRANK_N0 - RWK_CRANK_MITER_SET, RWK_CRANK_N1 + RWK_CRANK_MITER_SET, RWK_CRANK_Y1)


def rwk_crank_corners(x):
    """[(inboard, outboard)] miter corners (x, yd) at the 4 bends of the cranked inner long beam whose straight runs
    have their inboard face at X=x. The centerline (x + RWK_BEARER_W/2) jogs +RWK_CRANK_DX between the bends."""
    hw = RWK_BEARER_W / 2
    c = x + hw
    pts = [(c, RWK_CRANK_BENDS[0] - 1.0), (c, RWK_CRANK_BENDS[0]), (c + RWK_CRANK_DX, RWK_CRANK_BENDS[1]),
           (c + RWK_CRANK_DX, RWK_CRANK_BENDS[2]), (c, RWK_CRANK_BENDS[3]), (c, RWK_CRANK_BENDS[3] + 1.0)]
    out = []
    for p0, v, p1 in zip(pts, pts[1:], pts[2:]):
        a = (v[0] - p0[0], v[1] - p0[1]); b = (p1[0] - v[0], p1[1] - v[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        na, nb = (-a[1] / la, a[0] / la), (-b[1] / lb, b[0] / lb)       # inboard (left of travel, −X) normals
        m = (na[0] + nb[0], na[1] + nb[1])
        k = hw / (m[0] * na[0] + m[1] * na[1])
        out.append(((v[0] + m[0] * k, v[1] + m[1] * k), (v[0] - m[0] * k, v[1] - m[1] * k)))
    return out

# Open processing area (center, clear of walkways):
PROC_OPEN_X_L  = WALKWAY_LEFT_X + WALKWAY_W   # = 580mm
PROC_OPEN_X_R  = WALKWAY_RIGHT_X              # = 4329mm
PROC_OPEN_YD_N = WALKWAY_GRATE_WALL_GAP + WALKWAY_W   # = 310mm — near deck inner edge
PROC_OPEN_YD_F = WALKWAY_FAR_INNER_YD         # = 2052mm — far deck inner edge
PROC_OPEN_AREA = (PROC_OPEN_X_R - PROC_OPEN_X_L) * (PROC_OPEN_YD_F - PROC_OPEN_YD_N) / 1e6
                                               # = 6.53 m² open processing area

# ── Spray bar — gantry design: full-width 1½in-square beam (rev 11) ─────────
# The beam runs the FULL tray width (SPRAY_BEAM_X_L..X_R, 4,288mm) so its 90°
# down-jet nozzles cover the print edge-to-edge; wheel carriages roll on the tray
# floor beneath the walkway grating.  Section is 1½×1½×0.062in 304-SS SQUARE tube
# — the depth needed so the full-width span sags only ~11mm (L/395, flattened by
# ~12mm pre-camber), where the old 40×25 sagged 25mm.  The poly manifold is
# side-mounted on the beam's inboard face with the half-circle jets screwed into it, slot down.
# Ø32 acetal wheels keep the carriage low.  Beam-top-vs-walkway-arm clearance is
# resolved by the Yd-only tray slope (see spray-tray-redesign-plan.md / Commit B).
SPRAY_BAR_SPAN       = SPRAY_BEAM_SPAN  # beam span (4,288mm); the manifold + jets stop short of each carriage (SPRAY_MANIFOLD_X_L..X_R)
SPRAY_BAR_BEAM_W     = 38.1        # beam footprint in Yd (mm) — 1½×1½×0.062in 304-SS SQUARE tube
SPRAY_BAR_BEAM_H     = 38.1        # beam HEIGHT in Z (mm) — 1½in square; deep enough that the full-width 4,288mm span sags only ~11mm (L/395), flattened by ~12mm pre-camber
SPRAY_BAR_BEAM       = SPRAY_BAR_BEAM_W   # legacy alias → the square section (38.1)
SPRAY_BAR_BEAM_T     = 1.575       # wall thickness (mm) — 0.062in; single 17ft4in Metals Depot stick (no butt weld); wall barely affects sag (self-weight-dominated)
SPRAY_BAR_POLY_OD    = 23.9        # 3/4" LDPE irrigation poly pipe OD (mm) — DripDepot 3552, 0.940in; SIDE-mounted on the beam's inboard face
SPRAY_BAR_POLY_ID    = 20.8        # poly pipe ID (mm) — DripDepot 3552, 0.820in
SPRAY_BAR_POLY_WALL  = round((SPRAY_BAR_POLY_OD - SPRAY_BAR_POLY_ID) / 2, 2)   # = 1.55mm — the wall the jets screw into
SPRAY_BAR_POLY_BORE_MM2 = round(math.pi / 4 * SPRAY_BAR_POLY_ID ** 2, 1)    # = 339.8mm² — manifold bore area (flow)
# Beam self-weight sag, δ = 5wL⁴/384EI over the station span (processing-tray §3.7). w from the sections: 304 tube
# (7,930 kg/m³), LDPE manifold (920 kg/m³), and the water in its bore — spread over the full span (conservative).
SPRAY_BEAM_E   = 193000                                                        # 304 SS (MPa)
SPRAY_BEAM_I   = round((SPRAY_BAR_BEAM_W ** 4 - (SPRAY_BAR_BEAM_W - 2 * SPRAY_BAR_BEAM_T) ** 4) / 12)   # ≈ 51,250 mm⁴
_BEAM_A        = SPRAY_BAR_BEAM_W ** 2 - (SPRAY_BAR_BEAM_W - 2 * SPRAY_BAR_BEAM_T) ** 2
_POLY_A        = math.pi / 4 * (SPRAY_BAR_POLY_OD ** 2 - SPRAY_BAR_POLY_ID ** 2)
SPRAY_BEAM_W_BEAM = round(_BEAM_A * 7.93e-6 * 9.81 * 1000, 2)                       # N/m (≡ N/mm × 1000)
SPRAY_BEAM_W_DRY  = round(SPRAY_BEAM_W_BEAM + _POLY_A * 0.92e-6 * 9.81 * 1000, 2)    # beam + manifold
SPRAY_BEAM_W_WET  = round(SPRAY_BEAM_W_DRY + SPRAY_BAR_POLY_BORE_MM2 * 1.0e-6 * 9.81 * 1000, 2)
def _sag(w): return 5 * (w / 1000) * SPRAY_BEAM_SPAN ** 4 / (384 * SPRAY_BEAM_E * SPRAY_BEAM_I)
SPRAY_BEAM_SAG_BEAM = round(_sag(SPRAY_BEAM_W_BEAM), 1)
SPRAY_BEAM_SAG_DRY  = round(_sag(SPRAY_BEAM_W_DRY), 1)
SPRAY_BEAM_SAG_WET  = round(_sag(SPRAY_BEAM_W_WET), 1)
# Pre-camber: cold-set so the beam runs flat when full. It is specified by BENCH measurement — the beam resting on its two
# carriage stations, dry, manifold fitted, rise at mid-span to a string line: what is left of the set after the dry sag.
# Wet, the manifold water takes it to flat. Empty, the beam parks at the near (pinhole) end, the lowest floor.
SPRAY_BEAM_CAMBER       = round(SPRAY_BEAM_SAG_WET)                            # stress-free set at mid-span (mm)
SPRAY_BEAM_BENCH_RISE   = round(SPRAY_BEAM_SAG_WET - SPRAY_BEAM_SAG_DRY, 1)    # the bench target (mm)
SPRAY_BEAM_CAMBER_TOL   = 1                                                    # ± on the bench rise (mm)
SPRAY_BAR_WHEEL_DIA  = 32          # acetal wheel diameter (mm) — shrunk from 50 for grate clearance on the raised tray
SPRAY_BAR_WHEEL_W    = 20          # wheel width (mm)
SPRAY_BAR_WHEELS_PER_SIDE = 2      # wheels per carriage (spaced in Yd direction) — reserved (spec; 2D/3D draw wheels via WHEEL_SP)
SPRAY_BAR_WHEEL_SP   = 200         # wheel center-to-center spacing in Yd (mm)
SPRAY_BAR_TRAY_FLOOR = PROC_TRAY_SHEET_T   # tray sheet thickness (mm) — alias of the pan sheet
# Carriage vertical stack is now FLOOR-RELATIVE: the wheels ride the LOCAL (sloped) floor,
# so absolute Z = tray_floor_z(x, yd) + rise.  Use spray_beam_bot_z / spray_beam_top_z.
SPRAY_BAR_AXLE_RISE    = SPRAY_BAR_WHEEL_DIA // 2                        # = 16mm — axle CL above the local floor
SPRAY_BAR_BEAM_TOP_RISE = 53.45                                         # beam top above the local floor — the carriage's highest point, held where the retired top clamp plate's top was so the under-walkway clearance is unchanged (2026-12-16: beam raised 6.35mm when the cheeks replaced the clamp plates)
SPRAY_BAR_BEAM_BOT_RISE = round(SPRAY_BAR_BEAM_TOP_RISE - SPRAY_BAR_BEAM_H, 2)  # = 15.35mm — beam bottom above the local floor
SPRAY_BAR_BRACKET_DROP = round(SPRAY_BAR_AXLE_RISE - SPRAY_BAR_BEAM_BOT_RISE, 2)  # = 0.65mm — axle CL above the beam bottom

def spray_beam_bot_z(x, yd): return tray_floor_z(x, yd) + SPRAY_BAR_BEAM_BOT_RISE
def spray_beam_top_z(x, yd): return tray_floor_z(x, yd) + SPRAY_BAR_BEAM_TOP_RISE

SPRAY_PARK_YD        = (PROC_TRAY_YD_NEAR + PROC_TRAY_YD_FAR) // 2      # the bar's center line as the 3D models draw it, mid-tray
SPRAY_PARK_FLOOR_Z   = tray_floor_z(0, SPRAY_PARK_YD + SPRAY_BAR_WHEEL_SP / 2)   # the tray floor there, under the wheels nearer the far rim

# Legacy ABSOLUTE Z references, evaluated at the LOW (sump) corner (floor = PROC_TRAY_FLOOR_Z_LOW).
# The beam actually rides the local floor — these are the low-corner values for context/labels.
SPRAY_BAR_AXLE_Z     = PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_AXLE_RISE      # = 36mm (was 27)
SPRAY_BAR_Z_BOT      = PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_BEAM_BOT_RISE  # = 35.35mm beam bottom @ low corner
SPRAY_BAR_Z_TOP      = PROC_TRAY_FLOOR_Z_LOW + SPRAY_BAR_BEAM_TOP_RISE  # = 73.45mm beam top @ low corner
SPRAY_BAR_TRAVEL     = PROC_TRAY_D  # = 2200mm (Yd travel, near rim to far rim)
SPRAY_BAR_NOZZLE_PITCH = 104       # jet center-to-center pitch along the beam (mm) — the 40 jets' fans span the muslin edge to edge (SPRAY_NOZZLE_EDGE_*) with the end jets clear of the fold-back tails
SPRAY_BAR_FEED_Z     = RWK_PIPE_Z_WALL - PVC40_EL90_PAIR   # = 36.75mm — the blue trunk along the pinhole wall, one elbow pair below its lane under the right walkway
SPRAY_BAR_SLIT_W     = 48          # slit in both decks for the arm: 11.3mm each side of the tube, the bar's side play between the rims is 11 to 12mm; under 2in
# Spray-arm joint — igus igubal GFSM-10-AG-ES 4-hole flange bearing with a stainless M10 ball stud
# (eng-specs/IGU_DATA_GFSM-10-AG-ES_EN.pdf): flange h 38 square (= the 1.5in beam top), A1 6.5 thick, holes N Ø5.3 on an
# m 26 square (#10 self-drillers into the beam top wall), Ag 43.5 flange-bottom → stud tip, thread l6 16, 40° max pivot.
# The housing dome + ball sizes are not on the drawing — scaled from the product image.
SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T = 38, 6.5
SPRAY_JOINT_HOLE_PITCH, SPRAY_JOINT_HOLE_D = 26, 5.3
SPRAY_JOINT_H, SPRAY_JOINT_STUD_D, SPRAY_JOINT_THREAD_L = 43.5, 10, 16
SPRAY_JOINT_DOME_D, SPRAY_JOINT_BALL_Z = 24, 13                    # dome Ø · ball center above the flange bottom (scaled)
# Flange screws: McMaster 90415A129 #10 × 1in 18-8 Phillips rounded-head drilling screw (eng-specs drawing): head Ø0.373in ×
# 0.133in, thread Ø0.19in, 1in under the head.
SPRAY_JOINT_SCREW_HEAD_D, SPRAY_JOINT_SCREW_HEAD_H = 9.47, 3.38
SPRAY_JOINT_SCREW_D, SPRAY_JOINT_SCREW_L = 4.83, 25.4
# Wheel carriage (Sheet 5 arrangement): at each beam end two SEPARATE 6061 wings (a notched fork), one each side of
# the beam, each carrying one wheel that pokes UP through a slot in its wing. The Ø10 axle runs in X BELOW the wing
# and bears on its underside; two formed saddle straps (one each side of the wheel) cradle it, each bolted UP
# through the saddle foot and the wing by two M6 bolts straddling the axle (head under the foot, nyloc on the wing top).
SPRAY_CARRIAGE_AXLE_D     = 10                                       # Ø10 × 60 304 SS clevis pin (spray-axle-pin)
SPRAY_CARRIAGE_AXLE_L     = 60
SPRAY_CARRIAGE_PLATE_T    = 4.83                                     # 0.190in 6061-T6 sheet as purchased (spray-al-plate, Online Metals #1247)
SPRAY_CARRIAGE_PLATE_RISE = SPRAY_BAR_AXLE_RISE + SPRAY_CARRIAGE_AXLE_D // 2   # = 21mm — wing underside ON the axle top
# Carriage footprint (X from the beam station datum): the wing and its cheek share ONE X footprint, every outer edge
# flush. The footprint's inboard edge holds the manifold end (SPRAY_MANIFOLD_END_IN) where the jet layout needs it, so
# the footprint runs OUTBOARD past the station datum (SPRAY_CARRIAGE_X0); the beam tube runs out to it.
SPRAY_CARRIAGE_FOOT_W = 63.5   # X along the beam — wing + cheek length
SPRAY_CARRIAGE_X_IN   = 46     # station datum → wing/cheek INBOARD edge (X)
SPRAY_CARRIAGE_X0     = round(SPRAY_CARRIAGE_X_IN - SPRAY_CARRIAGE_FOOT_W, 2)   # = -17.5mm — wing/cheek OUTBOARD edge, past the station datum (10.5 / 11.5mm clear of the tray rim, left / right)
SPRAY_CARRIAGE_OVERHANG = -SPRAY_CARRIAGE_X0                            # = 17.5mm
# The beam TUBE runs out to the carriages' outboard edge, flush with the wings and cheeks (open at both ends).
SPRAY_BEAM_TUBE_X_L  = SPRAY_BEAM_X_L - SPRAY_CARRIAGE_OVERHANG    # = 292.5mm — tube left end (10.5mm off the tray rim)
SPRAY_BEAM_TUBE_X_R  = SPRAY_BEAM_X_R + SPRAY_CARRIAGE_OVERHANG    # = 4615.5mm — tube right end (11.5mm off the tray rim)
SPRAY_BEAM_TUBE_L    = SPRAY_BEAM_TUBE_X_R - SPRAY_BEAM_TUBE_X_L   # = 4323mm — beam tube cut length
SPRAY_BEAM_STOCK_L   = 5283                                        # one 17ft4in stick (spray-al-shs)
assert SPRAY_BEAM_TUBE_L <= SPRAY_BEAM_STOCK_L, "beam tube longer than the stock stick"
# Cheeks (Sheet 12; 2026-12-16 — replaces the top + bottom clamp plates, which left 2.65mm under the carriage): one 304
# angle per wing. Its vertical leg sits on the beam face and is THROUGH-BOLTED across the beam to the opposite cheek
# (2× M5 per carriage, a 304 crush tube inside the hollow beam); its horizontal leg lies on the wing top and is bolted
# to it (2× M5, head under the wing, nyloc on the leg top); the wing's inner edge runs to the beam face. Nothing sits under the beam: the axle saddles are the carriage's
# lowest part (SPRAY_CARRIAGE_BOTTOM_CLR).
SPRAY_CHEEK_LEG      = 25.4    # 304 angle 1 × 1 × 1/8in (spray-cheek-angle)
SPRAY_CHEEK_T        = 3.175
SPRAY_CHEEK_L        = SPRAY_CARRIAGE_FOOT_W                    # cut length along X = the footprint
SPRAY_CHEEK_Z0       = SPRAY_CARRIAGE_PLATE_RISE + SPRAY_CARRIAGE_PLATE_T   # = 25.83mm — horizontal-leg underside on the wing top (above the floor)
SPRAY_CHEEK_TOP      = round(SPRAY_CHEEK_Z0 + SPRAY_CHEEK_LEG, 2)          # = 51.23mm — vertical-leg top = the carriage top
SPRAY_CHEEK_HOLE_D   = 5.5     # M5 clearance — cheeks, beam walls, wing
SPRAY_CHEEK_BOLT_D   = 5
SPRAY_CHEEK_BOLT_EDGE = 12.7   # every cheek bolt CL in from each X end of the cheek
SPRAY_CHEEK_BOLT_XP  = round(SPRAY_CHEEK_L - 2 * SPRAY_CHEEK_BOLT_EDGE, 2)   # = 38.1mm — bolt pitch along X
SPRAY_CHEEK_BOLT_RISE = round((SPRAY_CHEEK_Z0 + SPRAY_CHEEK_T + SPRAY_CHEEK_TOP) / 2, 2)   # = 40.12mm — through-bolt CL above the floor: mid the vertical leg's flat
SPRAY_CHEEK_GRIP     = round(SPRAY_BAR_BEAM_W + 2 * SPRAY_CHEEK_T, 2)       # = 44.45mm — cheek + beam + cheek
SPRAY_CHEEK_BOLT_L   = 55      # M5×55 hex through-bolt: the grip + washer + nyloc
SPRAY_CRUSH_TUBE_OD, SPRAY_CRUSH_TUBE_ID = 7.94, 6.17                       # 5/16in OD × 0.035in wall 304 tube (spray-crush-tube)
SPRAY_CRUSH_TUBE_L   = math.floor((SPRAY_BAR_BEAM_W - 2 * SPRAY_BAR_BEAM_T - 0.1) * 10) / 10   # = 34.8mm — wall to wall inside the beam, 0.1 short
SPRAY_CHEEK_WING_Y   = 35      # wing bolts' Yd from the beam CL, on the horizontal leg
SPRAY_CHEEK_WING_BOLT_L = 16   # M5×16 flat head (92125A212, the film hanger pack), overall: countersunk flush in the wing's underside, up through wing + leg, nyloc on the leg top — ends where the old M5×16 hex (under-head) did
SPRAY_M5_FH_HEAD_D, SPRAY_M5_FH_HEAD_H = 10, 2.8   # ISO 10642 M5 flat head Ø × height (92125A212 datasheet); the wing takes a 90° csk Ø10.4
assert SPRAY_CARRIAGE_PLATE_T - SPRAY_M5_FH_HEAD_H >= 1.5, "wing too thin for the M5 flat-head countersink"
SPRAY_M5_AF, SPRAY_M5_HEAD_H, SPRAY_M5_NYLOC_H = 8, 3.5, 5        # M5 hex head / nyloc: 8mm A/F, head 3.5mm, nyloc 5mm (ISO 4017 / ISO 10511)
assert SPRAY_BAR_BEAM_BOT_RISE + SPRAY_BAR_BEAM_T + SPRAY_CRUSH_TUBE_OD / 2 < SPRAY_CHEEK_BOLT_RISE < SPRAY_BAR_BEAM_TOP_RISE - SPRAY_BAR_BEAM_T - SPRAY_CRUSH_TUBE_OD / 2
assert SPRAY_CHEEK_BOLT_RISE - SPRAY_CHEEK_HOLE_D / 2 > SPRAY_CHEEK_Z0 + SPRAY_CHEEK_T, "through-bolt hole runs into the horizontal leg"
assert SPRAY_CHEEK_BOLT_RISE + SPRAY_CHEEK_HOLE_D / 2 < SPRAY_CHEEK_TOP - SPRAY_CHEEK_HOLE_D, "through-bolt hole too near the cheek top"
assert SPRAY_BAR_BEAM_BOT_RISE < SPRAY_CHEEK_Z0, "the cheek's vertical leg must sit on the beam face"
# Carriage geometry (Sheets 2, 5, 6, 10; generate_spraybar_model._carriage). X from the beam end, Yd from the beam CL.
SPRAY_CARRIAGE_X_C        = round(SPRAY_CARRIAGE_X0 + SPRAY_CARRIAGE_FOOT_W / 2, 3)   # = 14.25mm — the one X station: wheel + axle CL (the wing's centerline)
# Gutter wheel BRIDGES (2026-12-20): the carriage wheels run along X stations at the tray ends, over the gutter's 7mm
# offset. A loose 16 ga 304 bridge at each end carries both wheels of its carriage across: its top laps onto the floor
# past the offset, its one leg stands in the gutter against the near rim, and the gutter water runs under it.
SPRAY_WHEEL_X_L = SPRAY_BEAM_X_L + SPRAY_CARRIAGE_X_C          # 324.25 — left wheel track CL
SPRAY_WHEEL_X_R = SPRAY_BEAM_X_R - SPRAY_CARRIAGE_X_C          # 4583.75 — right wheel track CL
PROC_TRAY_BRIDGE_W   = 60                                       # X (the 20mm wheel ± 20)
PROC_TRAY_BRIDGE_LAP = 27.5                                     # top laps onto the floor past the end panel's offset (Yd)
PROC_TRAY_BRIDGE_L   = PROC_TRAY_GUTTER_W_END - PROC_TRAY_SHEET_T + PROC_TRAY_BRIDGE_LAP   # 123.5 — top length in Yd (near rim inside face → past the offset)
SPRAY_CARRIAGE_SLOT_CLR   = 2                                        # wheel → slot edge, all round
SPRAY_CARRIAGE_SLOT_W     = SPRAY_BAR_WHEEL_W + 2 * SPRAY_CARRIAGE_SLOT_CLR     # = 24mm (X)
SPRAY_CARRIAGE_SLOT_L     = SPRAY_BAR_WHEEL_DIA + 2 * SPRAY_CARRIAGE_SLOT_CLR   # = 36mm (Yd)
SPRAY_CARRIAGE_STRAP_T    = 3.18                                     # saddle strap: 1/8 × 1/2in 304 flat bar
SPRAY_CARRIAGE_STRAP_W    = 12.7
SPRAY_CARRIAGE_STRAP_RI   = SPRAY_CARRIAGE_AXLE_D / 2 + 1            # = 6mm — hump inner radius, 1mm cradle clearance under the axle
SPRAY_CARRIAGE_HOLE_D     = 6.6                                      # M6 clearance — saddle bolts (bolt-m6x20)
SPRAY_CARRIAGE_BOLT_L     = 20                                       # M6×20 saddle bolt (bolt-m6x20)
SPRAY_CARRIAGE_NUT_AF, SPRAY_CARRIAGE_NUT_H = 10, 6                  # M6 nyloc, 10mm A/F × 6mm (nut-m6-nyloc)
M6_WASHER_OD, M6_WASHER_T = 12, 1.6                               # M6 flat washer, 18-8 (93475A250): Ø12 × 1.4–1.8mm
TRAY_SEAM_WASHER_OD, TRAY_SEAM_WASHER_T = 18, 1.6                 # M6 oversized washer, 316 (95211A160): Ø18 × 1.4–1.8mm — under each tray seam nyloc
SPRAY_CARRIAGE_BOLT_D, SPRAY_CARRIAGE_HEAD_H = 6, 4                 # M6 shank · hex head 4mm high, 10mm A/F (eng-specs/91287A137 drawing)
SPRAY_CARRIAGE_SADDLE_DX  = 18.5                                     # saddle (bolt) CL from the wheel CL, X: hole 3.2mm clear of the slot, strap 2.15mm clear of the wheel face, 6.9mm inside each wing edge
SPRAY_CARRIAGE_SADDLE_DY  = 16                                       # saddle bolt from the axle CL, Yd: the hole clears the strap's bend round the axle
SPRAY_CARRIAGE_STRAP_FOOT = 23                                       # saddle foot end from the axle CL (Yd)
SPRAY_CARRIAGE_WING_W     = SPRAY_CARRIAGE_FOOT_W                    # = 63.5mm — wing X = the carriage footprint, SPRAY_CARRIAGE_X0..SPRAY_CARRIAGE_X_IN
SPRAY_CARRIAGE_WING_L     = 106                                      # wing Yd
SPRAY_CARRIAGE_WING_Y0    = SPRAY_BAR_BEAM_W / 2                     # = 19.05mm — wing inner edge from the beam CL: on the beam face, flush with the cheek's beam-side face
SPRAY_CARRIAGE_WING_END   = round(SPRAY_CARRIAGE_WING_Y0 + SPRAY_CARRIAGE_WING_L - SPRAY_BAR_WHEEL_SP / 2, 2)   # = 25.05mm — wheel CL → wing outer end (Yd)
SPRAY_CARRIAGE_WINGS      = 2                                        # per carriage (4 total: 2 of each hand)
SPRAY_CARRIAGE_BOTTOM_CLR = round(SPRAY_BAR_AXLE_RISE - SPRAY_CARRIAGE_STRAP_RI - SPRAY_CARRIAGE_STRAP_T, 2)   # = 6.82mm — axle-saddle hump (the carriage's lowest part) above the tray floor
assert SPRAY_CARRIAGE_WING_Y0 >= SPRAY_BAR_BEAM_W / 2, "wing runs into the beam"

# Side manifold extent + jet stations (Sheets 4, 9). The 3/4in LDPE manifold stops short of each carriage so it never
# passes through a wing or cheek: its fold-back end (the fold apex) sits SPRAY_MANIFOLD_END_CLR inboard
# of the wing's inboard edge. The fold-back tail + figure-8 clamp (spray-retainer-clips) occupy the first
# SPRAY_MANIFOLD_FOLD_L of pipe; the end jets sit inboard of it. Jets are symmetric about the beam CL at the 100mm
# pitch, an EVEN count so no jet lands on the center feed tee.
SPRAY_MANIFOLD_END_CLR = 10                                          # carriage wing inboard edge → manifold fold apex (X)
SPRAY_MANIFOLD_END_IN  = SPRAY_CARRIAGE_X_IN + SPRAY_MANIFOLD_END_CLR     # = 56mm — station datum → fold apex
SPRAY_MANIFOLD_END_IN_TUBE = SPRAY_MANIFOLD_END_IN + SPRAY_CARRIAGE_OVERHANG   # = 73.5mm — tube end → fold apex
SPRAY_MANIFOLD_X_L     = SPRAY_BEAM_X_L + SPRAY_MANIFOLD_END_IN      # = 366mm
SPRAY_MANIFOLD_X_R     = SPRAY_BEAM_X_R - SPRAY_MANIFOLD_END_IN      # = 4542mm
SPRAY_MANIFOLD_L       = SPRAY_MANIFOLD_X_R - SPRAY_MANIFOLD_X_L     # = 4176mm — apex to apex
SPRAY_MANIFOLD_WATER_L = round(SPRAY_BAR_POLY_BORE_MM2 * SPRAY_MANIFOLD_L / 1e6, 2)   # = 1.42 L in the manifold, apex to apex
SPRAY_MANIFOLD_FOLD_L  = 25                                          # fold apex → figure-8 clamp (the doubled-back tail); est., DripDepot 1533 has no published drawing
SPRAY_MANIFOLD_CLIP_T  = 6                                           # figure-8 clamp thickness along the pipe (est., same)
SPRAY_MANIFOLD_CLIP_WALL = 3                                        # figure-8 wall round each leg (est., same); it bears on the beam face
SPRAY_MANIFOLD_TAIL    = SPRAY_MANIFOLD_FOLD_L + SPRAY_MANIFOLD_CLIP_T + 4   # = 35mm — fold apex → tail end (4mm through the clamp)
SPRAY_MANIFOLD_CUT_L   = SPRAY_MANIFOLD_L + 2 * SPRAY_MANIFOLD_TAIL  # = 4246mm — LDPE cut length: apex to apex + both fold-back tails
# Jet (DripWorks MSBL180-10, one piece; no drawing on file, sizes measured off the seller's photo, so check on arrival): its 10-32 tail
# screws into the manifold's wall at 3 o'clock, level with the pipe's CL, and the slot in its waist points straight down. The half-circle
# fan is a thin sheet of water along the beam.
SPRAY_JET_HEAD_D       = 9.4                                         # collar at the wall and cap at the end Ø (mm)
SPRAY_JET_THREAD_D     = 4.8                                         # 10-32 thread, major Ø (mm)
SPRAY_JET_TAIL_L       = 10.7                                        # threaded, pointed tail behind the pipe's outer face (mm)
SPRAY_JET_HOLE_D       = 4.0                                         # start size of the hole in the wall (the 10-32 tap drill); the bench test settles punch or drill
SPRAY_JET_SLOT_Y       = 8                                           # pipe's outer face → middle of the slot (mm)
SPRAY_JET_SLOT_W       = 2.4                                         # width of the slot between collar and cap (mm)
SPRAY_JET_CORE_D       = 4.6                                         # core inside the slot Ø (mm)
SPRAY_JET_L            = 12                                          # pipe's outer face → end of the cap (mm)
SPRAY_JET_Y_OFF        = SPRAY_BAR_POLY_OD / 2 + SPRAY_JET_SLOT_Y    # = 19.95mm — manifold CL → fan, Yd
SPRAY_JET_TIP_RISE     = SPRAY_BAR_BEAM_BOT_RISE + SPRAY_BAR_BEAM_H / 2   # = 34.4mm — slot (level with the manifold's CL) above the tray floor top
# Flow with BV-06 open: where 40 jets (4.8 GPH each at 15 PSI, flow ∝ √pressure) and 3 PSI of hose and fitting loss (est.) meet the pump's curve
# (Shurflo 2088-554-144 sheet: 3.50 GPM open, 2.54 at 10 PSI, 2.11 at 20 PSI)
SPRAY_FLOW_GPM         = 2.46                                        # the whole bar
SPRAY_JET_PSI          = 9                                           # at the jets
PUMP_FLOW_10PSI_GPM    = 2.54                                        # what the pump moves against 10 PSI: used for the tote pump-out times
SPRAY_NOZZLE_END_MIN   = math.ceil(SPRAY_MANIFOLD_TAIL + SPRAY_JET_HEAD_D / 2)  # = 40mm — fold apex → first jet CL: the jet clear of the outboard fold-back tail
_spray_n_fit           = int((SPRAY_MANIFOLD_L - 2 * SPRAY_NOZZLE_END_MIN) // SPRAY_BAR_NOZZLE_PITCH) + 1
SPRAY_BAR_N_NOZZLES    = _spray_n_fit - _spray_n_fit % 2   # = 40 — even, so no jet lands on the center feed tee at the CL
SPRAY_NOZZLE_X_L       = (SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_X_R) // 2 - (SPRAY_BAR_N_NOZZLES - 1) * SPRAY_BAR_NOZZLE_PITCH // 2  # = 426mm
SPRAY_NOZZLE_X_R       = SPRAY_NOZZLE_X_L + (SPRAY_BAR_N_NOZZLES - 1) * SPRAY_BAR_NOZZLE_PITCH                                    # = 4482mm
SPRAY_NOZZLE_END_INSET = SPRAY_NOZZLE_X_L - SPRAY_MANIFOLD_X_L       # = 60mm — fold apex → end jet
SPRAY_NOZZLE_IN_L      = SPRAY_NOZZLE_X_L - FP_IMAGE_X_L   # = 51mm — left end jet inside the muslin's edge
SPRAY_NOZZLE_IN_R      = FP_IMAGE_X_R - SPRAY_NOZZLE_X_R   # = 27mm — right end jet inside the muslin's edge
assert SPRAY_BAR_N_NOZZLES % 2 == 0, "odd jet count puts a jet on the center feed tee"
assert SPRAY_NOZZLE_END_INSET >= SPRAY_NOZZLE_END_MIN
assert max(SPRAY_NOZZLE_IN_L, SPRAY_NOZZLE_IN_R) <= SPRAY_BAR_NOZZLE_PITCH / 2, "end jets no longer cover the muslin edges"
# Manifold ties (Sheets 2, 4, 9): UV-black nylon cable ties round the beam + manifold, each at a mid-gap between two jets.
# The first pair sits two jet pitches either side of the CL, so the pipe can bow out round the feed tee (SPRAY_FEED_TEE_OFF); the rest sit on
# the SPRAY_MANIFOLD_TIE_PITCH grid out to the end jets, and one more at each end, between the fold-back tail and the end jet. Head on the beam's outboard (-Yd) face, clear of the jets and the tray.
SPRAY_MANIFOLD_TIE_PITCH = 3 * SPRAY_BAR_NOZZLE_PITCH        # = 312mm — every third mid-gap
SPRAY_MANIFOLD_TIE_X0    = 2 * SPRAY_BAR_NOZZLE_PITCH                # = 208mm — first tie off the beam CL
SPRAY_MANIFOLD_TIE_GRID0 = SPRAY_BAR_NOZZLE_PITCH                    # = 104mm — origin of the pitch grid the other ties sit on
SPRAY_MANIFOLD_TIES_SIDE = int(((SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_X_R) // 2 - SPRAY_MANIFOLD_TIE_GRID0 - SPRAY_NOZZLE_X_L)
                               // SPRAY_MANIFOLD_TIE_PITCH) + 1     # = 7 per side
SPRAY_MANIFOLD_TIE_END   = round((SPRAY_MANIFOLD_TAIL + SPRAY_NOZZLE_END_INSET - SPRAY_JET_HEAD_D / 2) / 2)   # = 45mm — fold apex → end tie
SPRAY_MANIFOLD_TIES      = 2 * (SPRAY_MANIFOLD_TIES_SIDE + 1)        # = 16
SPRAY_MANIFOLD_TIE_W, SPRAY_MANIFOLD_TIE_T = 4.8, 1.3                # band width × thickness (est. — tie SKU pending)
SPRAY_MANIFOLD_TIE_L     = 280                                       # 11in tie: the loop round beam + manifold is SPRAY_MANIFOLD_TIE_LOOP
assert SPRAY_MANIFOLD_TIE_PITCH % SPRAY_BAR_NOZZLE_PITCH == 0, "ties must land mid-gap between jets"


def spray_manifold_tie_xs():
    """X of every manifold tie, left to right (symmetric about the beam CL)."""
    cl = (SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_X_R) // 2
    side = [SPRAY_MANIFOLD_TIE_X0] + [SPRAY_MANIFOLD_TIE_GRID0 + k * SPRAY_MANIFOLD_TIE_PITCH for k in range(1, SPRAY_MANIFOLD_TIES_SIDE)]
    return sorted([cl - d for d in side] + [cl + d for d in side] + [SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_TIE_END, SPRAY_MANIFOLD_X_R - SPRAY_MANIFOLD_TIE_END])


SPRAY_MANIFOLD_BOW = (37, 104)                                       # fold apex → where the pipe starts back to the beam, and where it lies on its face (mm, est.)


SPRAY_FEED_TEE_L, SPRAY_FEED_TEE_D = 64, 30                          # center feed tee: run length × body Ø (est.)
SPRAY_FEED_TEE_OFF = max(0, (SPRAY_FEED_TEE_D - SPRAY_BAR_POLY_OD) / 2)   # = 3.05mm — the tee body is fatter than the pipe, so the manifold bows this far off the beam at the CL
SPRAY_FEED_TEE_BOW = (SPRAY_FEED_TEE_L / 2, SPRAY_MANIFOLD_TIE_X0 - SPRAY_MANIFOLD_TIE_W / 2)   # off the CL: where the pipe leaves the tee, and where it lies on the beam again


def spray_manifold_bow(x):
    """How far the manifold stands off the beam's face at x: at each end the clamp's wall is between them, at the center the feed tee's body."""
    q, (a, b) = min(x - SPRAY_MANIFOLD_X_L, SPRAY_MANIFOLD_X_R - x), SPRAY_MANIFOLD_BOW
    c, (d, e) = abs(x - (SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_X_R) / 2), SPRAY_FEED_TEE_BOW
    return SPRAY_MANIFOLD_CLIP_WALL * min(1, max(0, (b - q) / (b - a))) + SPRAY_FEED_TEE_OFF * min(1, max(0, (e - c) / (e - d)))


def spray_tie_loop(cy_beam, z_beam_bot, t=0.0, bow=0.0):
    """Section (Yd, Z) path of one manifold tie, a closed hull round the square beam (CL at Yd cy_beam, bottom at
    z_beam_bot) and the manifold on its +Yd face, or `bow` off it, offset outward by t. Shared by the 3D model and the 2D sections."""
    h, r = SPRAY_BAR_BEAM_H, SPRAY_BAR_POLY_OD / 2 + t
    y0, y1, z0, z1 = cy_beam - SPRAY_BAR_BEAM_W / 2 - t, cy_beam + SPRAY_BAR_BEAM_W / 2, z_beam_bot - t, z_beam_bot + h + t
    pcy, pcz = cy_beam + SPRAY_BAR_BEAM_W / 2 + bow + SPRAY_BAR_POLY_OD / 2, z_beam_bot + h / 2
    d = math.hypot(pcy - y1, z1 - pcz)
    a_t = math.atan2(z1 - pcz, y1 - pcy) - math.acos(r / d)          # upper tangent point angle on the manifold
    arc = [(pcy + r * math.cos(a_t - (2 * a_t) * i / 12), pcz + r * math.sin(a_t - (2 * a_t) * i / 12)) for i in range(13)]
    return [(y0, z0), (y0, z1), (y1, z1)] + arc + [(y1, z0)]


def _around(loop):
    return round(sum(math.dist(a, b) for a, b in zip(loop, loop[1:] + loop[:1])))


SPRAY_MANIFOLD_TIE_LOOP = _around(spray_tie_loop(0, 0))              # = 179mm
SPRAY_MANIFOLD_TIE_LOOP_END = _around(spray_tie_loop(0, 0, bow=spray_manifold_bow(SPRAY_MANIFOLD_X_L + SPRAY_MANIFOLD_TIE_END)))   # = 184mm — the two end ties
assert SPRAY_MANIFOLD_TIE_END - SPRAY_MANIFOLD_TIE_W / 2 - SPRAY_MANIFOLD_TAIL >= 5 and SPRAY_NOZZLE_END_INSET - SPRAY_JET_HEAD_D / 2 - SPRAY_MANIFOLD_TIE_END - SPRAY_MANIFOLD_TIE_W / 2 >= 5, "end tie: 5mm to the tail and to the jet"
# Center feed (Sheet 7): the manifold is cut at the beam CL and the 3/4×3/4×1/2in reducing barbed tee (spray-brass-barb)
# spliced in, its 1/2in branch pointing up; the 1/2in braided supply hose pushes straight down onto it.
# No drawing is on file for the tee — the body sizes below are estimates (confirm at fit-up).
SPRAY_FEED_HOSE_OD, SPRAY_FEED_HOSE_ID = 19.05, 12.7                 # 1/2in ID × 3/4in OD braided PVC (spray-braided-hose, UDP T12006003)
SPRAY_FEED_TEE_BRANCH  = 36                                          # manifold CL → 1/2in branch barb tip (est.)
SPRAY_FEED_BARB_IN     = 18                                          # hose pushed over each 1/2in barb
SPRAY_FEED_STUB_L      = 40                                          # 1/2in hose stub, tee branch → elbow (cut from spray-braided-hose)
SPRAY_FEED_ELBOW_LEG   = 30                                          # elbow corner → barb tip, each leg (est.)
SPRAY_FEED_ELBOW_D     = 16                                          # elbow body Ø (est.)
SPRAY_FEED_ELBOW_Y     = SPRAY_FEED_TEE_BRANCH - 2 * SPRAY_FEED_BARB_IN + SPRAY_FEED_STUB_L + SPRAY_FEED_ELBOW_LEG   # = 70mm — manifold CL → elbow corner (Yd)
assert SPRAY_FEED_TEE_L / 2 < SPRAY_BAR_NOZZLE_PITCH / 2 - 4, "feed tee runs into the two center jets"


def spray_saddle_profile(cy, cz, plate_z):
    """Section (Yd, Z) of one formed axle saddle, closed polygon: a hump cradling under the axle centered (cy, cz)
    with SPRAY_CARRIAGE_STRAP_RI clearance, straight legs up to the wing underside `plate_z`, a flat foot each side
    out to SPRAY_CARRIAGE_STRAP_FOOT. Shared by the 3D model and the 2D sections so the shape can't drift."""
    ri, t, foot = SPRAY_CARRIAGE_STRAP_RI, SPRAY_CARRIAGE_STRAP_T, SPRAY_CARRIAGE_STRAP_FOOT
    ro, zb = ri + t, plate_z - t
    arc = lambda r, a0, a1: [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / 12)),
                              cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / 12))) for i in range(13)]
    return (arc(ro, 180, 360)
            + [(cy + ro, zb), (cy + foot, zb), (cy + foot, plate_z), (cy + ri, plate_z)]
            + arc(ri, 360, 180)
            + [(cy - ri, plate_z), (cy - foot, plate_z), (cy - foot, zb), (cy - ro, zb)])


# Axle-saddle flat pattern (Sheet 13). The strap is a 180° hump (inside SPRAY_CARRIAGE_STRAP_RI round the axle) running
# straight into a 90° bend each side up to the foot: the bend's inside radius is what is left between the axle CL and
# the foot underside, so the formed part matches spray_saddle_profile. Developed by the neutral axis at K-factor
# SPRAY_CARRIAGE_STRAP_K (304 air bend, R/t 0.6–1.9 — confirm on a test piece before cutting all eight).
SPRAY_CARRIAGE_STRAP_K  = 0.4
SPRAY_CARRIAGE_STRAP_R2 = round(SPRAY_CARRIAGE_PLATE_RISE - SPRAY_BAR_AXLE_RISE - SPRAY_CARRIAGE_STRAP_T, 2)   # = 1.82mm — foot-bend inside radius


def spray_saddle_flat():
    """Flat blank of one axle saddle, measured from one blank end: the foot flats, the bend allowances, the developed
    length and the Ø6.6 hole CL (7mm in from each end — same in the flat and formed, as it sits on the foot flat)."""
    t, k = SPRAY_CARRIAGE_STRAP_T, SPRAY_CARRIAGE_STRAP_K
    foot = SPRAY_CARRIAGE_STRAP_FOOT - (SPRAY_CARRIAGE_STRAP_RI + t + SPRAY_CARRIAGE_STRAP_R2)
    ba90 = math.pi / 2 * (SPRAY_CARRIAGE_STRAP_R2 + k * t)
    ba180 = math.pi * (SPRAY_CARRIAGE_STRAP_RI + k * t)
    dev = 2 * foot + 2 * ba90 + ba180
    lines = [foot, foot + ba90, foot + ba90 + ba180, dev - foot]      # bend-zone tangent lines from the blank end
    return dict(foot=round(foot, 2), ba90=round(ba90, 2), ba180=round(ba180, 2), dev=round(dev, 1),
                lines=[round(v, 2) for v in lines], hole=round(SPRAY_CARRIAGE_STRAP_FOOT - SPRAY_CARRIAGE_SADDLE_DY, 2))


SPRAY_CARRIAGE_STRAP_DEV = spray_saddle_flat()["dev"]     # = 56.6mm — saddle blank length
# Acetal wheel (Sheet 13): a 20mm slug parted off 1-1/4in Delrin rod (spray-skate-wheel), OD left as purchased.
SPRAY_WHEEL_ROD_D      = 31.75      # 1-1/4in rod OD as purchased (McMaster 8576K232) — the Ø32 nominal wheel
SPRAY_WHEEL_BORE_D     = 10.5       # running-clearance bore on the Ø10 304 axle — the acetal bore IS the bearing
SPRAY_WHEEL_CHAMFER    = 0.5        # 45° edge break, OD + bore, both faces
SPRAY_WHEEL_W_TOL      = 0.2        # ± on the 20mm width (2mm slot clearance each side)
SPRAY_WHEEL_BORE_TOL   = 0.1        # +0.1/−0 on the bore
# Axle + cotter (Sheet 13): uxcell 10×60 304 clevis pin (spray-axle-pin), 14mm head, Ø3.2 cotter hole; the pin is
# centered on the wheel, so each end clears the outer saddle face by SPRAY_CARRIAGE_AXLE_OVER. The cotter hole must sit
# wholly outside that face: its CL no more than SPRAY_CARRIAGE_COTTER_MAX from the pin tip.
SPRAY_CARRIAGE_AXLE_HEAD_D = 14
SPRAY_CARRIAGE_AXLE_HEAD_T = 3          # head height (est. — the listing gives only the Ø)
SPRAY_WING_NOTCH_W = 16                 # notch in the wing's inboard edge round the axle head, on the wheel CL: Yd …
SPRAY_WING_NOTCH_D = 3                  # … and in from the edge (X)
SPRAY_WING_NOTCH_CLR = round(SPRAY_CARRIAGE_AXLE_L / 2 - (SPRAY_CARRIAGE_FOOT_W / 2 - SPRAY_WING_NOTCH_D), 2)   # 1.25 — notch bottom → head face
assert SPRAY_WING_NOTCH_CLR >= 1 and SPRAY_WING_NOTCH_W >= SPRAY_CARRIAGE_AXLE_HEAD_D + 2, "axle head runs into the wing"
SPRAY_CARRIAGE_COTTER_D    = 3.2
SPRAY_CARRIAGE_COTTER_L    = 19.05      # 1/8 × 3/4in zinc-plated cotter pin, 0.120in shank (McMaster 98338A175, spray-cotter-pin)
SPRAY_CARRIAGE_AXLE_OVER   = round(SPRAY_CARRIAGE_AXLE_L / 2 - SPRAY_CARRIAGE_SADDLE_DX - SPRAY_CARRIAGE_STRAP_W / 2, 2)  # = 5.15mm
SPRAY_CARRIAGE_COTTER_MAX  = round(SPRAY_CARRIAGE_AXLE_OVER - SPRAY_CARRIAGE_COTTER_D / 2, 2)   # = 3.55mm — tip → cotter-hole CL, max
assert SPRAY_CARRIAGE_COTTER_MAX > SPRAY_CARRIAGE_COTTER_D / 2, "no room for the cotter hole outside the saddle"
# Spray arm (Sheet 14): 6061-T6 1in × 0.065in tube (spray-arm-tube) held by a 5 × 24mm spring pin (spray-arm-pin)
# on the spigot of a turned adapter threaded onto the igus
# M10 ball stud and locked with the M10 jam nut (spray-arm-jamnut, 90710A125: 17mm A/F × 5mm). Along the arm axis, from
# the ball center: the stud tip at SPRAY_ARM_STUD_TIP, the adapter on its last SPRAY_ARM_STUD_ENGAGE of thread with the
# jam nut under it, the tube over the spigot butting the shoulder (generate_spraybar_model.build_feed_pole, Sheet 14).
SPRAY_FEED_HOSE_ARM_DY = 24     # supply hose leaves the arm this far -Yd of the ball center, then runs level over the beam (mm)
SPRAY_FEED_HOSE_RISE   = 20     # that level run's centerline above the ball center (mm)
SPRAY_POLE_HAND_YD     = 640    # operator's hand on the pole, Yd (mm) — pole raised ~25° steeper for coil separation
SPRAY_HOSE_LEAVE       = 120    # the feed hose leaves the pole this far below the T-handle bar, along the pole (mm)
SPRAY_POLE_HAND_Z      = 1300   # operator's hand height (mm); the arm + pole axis runs ball center → this point
SPRAY_ARM_TUBE_OD      = 25.4
SPRAY_ARM_TUBE_WALL    = 1.65
SPRAY_ARM_TUBE_ID      = round(SPRAY_ARM_TUBE_OD - 2 * SPRAY_ARM_TUBE_WALL, 1)   # = 22.1mm nominal (Ø21.0–23.2 by the OD tolerance)
SPRAY_ARM_TUBE_STOCK_L = 1219.2     # 4 ft stick as purchased (spray-arm-tube, 9056K756 — the 4 ft costs less than the 3 ft)
SPRAY_ARM_TUBE_L       = 640        # arm cut length, ball-joint adapter shoulder → pole joint (the 3D arm; Sheets 7, 14)
assert SPRAY_ARM_TUBE_L <= SPRAY_ARM_TUBE_STOCK_L, "arm tube longer than the stock stick"
# The pole (spray-pool-pole) has no data sheet: every size is assumed until it is measured (build-checkpoints §4).
SPRAY_POLE_OD          = 31.75      # 1-1/4in, the usual size
SPRAY_POLE_BORE        = 28.6       # 1-1/8in, the usual inner section
SPRAY_POLE_L           = 1219       # pushed right in (4 ft)
SPRAY_POLE_LAP         = 100        # arm tube inside the pole's lower end
SPRAY_POLE_CLIP_IN     = 50         # spring clip's hole from the arm tube's upper end, and from the pole's lower end
SPRAY_POLE_CLIP_D      = 6.35       # the clip's button
SPRAY_POLE_CLIP_HOLE_D = 6.6
assert SPRAY_POLE_CLIP_IN * 2 == SPRAY_POLE_LAP, "the two clip holes don't meet"
assert SPRAY_POLE_BORE > SPRAY_ARM_TUBE_OD, "the arm tube doesn't enter the pole"
SPRAY_ARM_PIN_D, SPRAY_ARM_PIN_L = 5, 24       # spring pin through tube and adapter (spray-arm-pin), inside the tube's outside
SPRAY_ARM_PIN_IN       = 11         # its hole from the tube's lower end: the middle of the spigot
assert SPRAY_ARM_PIN_L < SPRAY_ARM_TUBE_OD, "the pin stands out of the tube, into the slit's room"
SPRAY_FEED_HOSE_TIE_S  = 440        # first tie on the arm, from the ball center along the arm
SPRAY_FEED_HOSE_LOOP_L = 480        # hose between the tee's barb and that tie: slack for every lean
SPRAY_HOSE_STRAP_W, SPRAY_HOSE_STRAP_T, SPRAY_HOSE_STRAP_L = 12.7, 2, 203       # hook-and-loop strap, 1/2 × 8in (thickness est.)
SPRAY_LEAN_BACK, SPRAY_LEAN_FWD = 40, 15     # degrees from upright, toward the pinhole wall (the joint's limit) and away from it (the hose stays off the arm)
SPRAY_BAR_YD_NEAR, SPRAY_BAR_YD_FAR = 208, 2152  # the bar's center line at the two ends of its travel
# Only the old drawing scripts still use the next lines down to SPRAY_ARM_COLLAR_OD, and SPRAY_FEED_STUB_L, _ELBOW_*, _HOSE_ARM_DY and _HOSE_RISE.
SPRAY_ARM_SLIT_L       = 30         # pinch slit up from the tube bottom
SPRAY_ARM_SLIT_W       = 1.5        # one hacksaw kerf
SPRAY_ARM_COLLAR_W     = 12.7       # Ruland CL-16 width 0.500in (eng-specs/OF-CL-16-A.pdf)
SPRAY_ARM_COLLAR_OD    = 44.45      # Ruland CL-16 OD 1-3/4in (same datasheet)
SPRAY_ARM_STUD_TIP     = SPRAY_JOINT_H - SPRAY_JOINT_BALL_Z               # = 30.5mm — ball center → M10 stud tip, along the arm axis
SPRAY_ARM_JAMNUT_H     = 5          # 90710A125 M10 thin nut height (drawing)
SPRAY_ARM_JAMNUT_AF    = 17         # 90710A125 M10 thin nut across flats (drawing)
SPRAY_ARM_STUD_ENGAGE  = SPRAY_JOINT_THREAD_L - SPRAY_ARM_JAMNUT_H      # = 11mm of stud thread in the adapter (> 1d)
SPRAY_ARM_TAP_DRILL_D  = 8.5        # M10×1.5 tap drill
SPRAY_ARM_TAP_L        = SPRAY_ARM_STUD_ENGAGE + 3                       # = 14mm full thread (3mm past the stud tip)
SPRAY_ARM_ADAPTER_BODY_D = SPRAY_ARM_TUBE_OD                             # body flush with the tube OD
SPRAY_ARM_ADAPTER_BODY_L = SPRAY_ARM_TAP_L + 4                           # = 18mm — 4mm of solid past the thread
SPRAY_ARM_ADAPTER_SPIGOT_D = 22     # nominal; turned to a slip fit (−0.05/−0.15) on the MEASURED tube bore
SPRAY_ARM_ADAPTER_SPIGOT_L = 22     # carries the collar (12.7) with lead-in either side; the tube butts the shoulder
SPRAY_ARM_ADAPTER_CHAMFER  = 0.5
# Supply hose (spray-braided-hose), one length: coiled from the BV-06 riser's top elbow forward and low, a long droop for slack, up beside the pole
# and over to its back; then down behind pole and arm to the center tee.
SPRAY_HOSE_TOP_Z       = 1000       # the riser's top elbow, where the hose starts
SPRAY_HOSE_PTS         = [(BV05_X, TRUNK_WALL_YD + 2 * PUMP_PIPE_OD, SPRAY_HOSE_TOP_Z), (2380, 480, 720), (2330, 690, 440), (2330, 640, 1370), (2380, 625, 1430), (2438, 634, 1382), (2454, 672, 1291)]
SPRAY_HOSE_TURN_R, SPRAY_HOSE_TURN_PITCH, SPRAY_HOSE_STRAIGHT = 39.2, 126, 21     # its turns, and the least straight at each end of a leg (as drawn: a slack hose finds its own)
SPRAY_HOSE_SHORT       = 21.6       # the length on the arm ends this far short of the hand, where the coil begins
SPRAY_HOSE_COIL_L      = path_length(coil_path(SPRAY_HOSE_PTS, SPRAY_HOSE_TURN_R, SPRAY_HOSE_TURN_PITCH, SPRAY_HOSE_STRAIGHT))
SPRAY_HOSE_ARM_L       = (math.hypot(SPRAY_POLE_HAND_YD - SPRAY_PARK_YD, SPRAY_POLE_HAND_Z - SPRAY_PARK_FLOOR_Z - SPRAY_BAR_BEAM_TOP_RISE - SPRAY_JOINT_BALL_Z)
                          - SPRAY_HOSE_SHORT - SPRAY_FEED_HOSE_TIE_S + SPRAY_FEED_HOSE_LOOP_L + SPRAY_FEED_BARB_IN)      # tee → the coil
SPRAY_BAR_HOSE_L       = SPRAY_HOSE_COIL_L + SPRAY_HOSE_ARM_L        # = 5138mm, BV-06 → center tee, as drawn
SPRAY_BAR_HOSE_M       = f"{SPRAY_BAR_HOSE_L / 1000:.1f}"            # as the reports state it
SPRAY_BAR_HOSE_ROLL_L  = 20 * 304.8                                  # one 20ft roll
assert SPRAY_BAR_HOSE_L < SPRAY_BAR_HOSE_ROLL_L - 300, "the supply hose no longer comes out of one 20ft roll"
assert SPRAY_ARM_SLIT_L > SPRAY_ARM_ADAPTER_SPIGOT_L > SPRAY_ARM_COLLAR_W, "slit must run past the spigot, spigot carry the collar"

# ── External fill/drain ports — far end wall bulkhead fittings (rev 5) ───────
# 2" NPT bulkhead unions through container far end wall (X=C_LEN face).
# Flat steel reinforcing plate welded over corrugation before drilling.
# External bulkhead ports — 3 ports (X1/X3/X4) stacked vertically on end wall centerline
# X1 fill tees internally to BOTH Blue totes (parallel fill, no X2 port, no cross-connect)
EXT_PANEL_YD = C_WID // 2   # = 1181mm — panel centered on container width
# End-wall port hardware (per port, outward from the recess-box back plate) — validated vs the part drawings:
XPORT_BULK_FLANGE_D, XPORT_BULK_FLANGE_T = 100, 6.35   # Banjo TF200 2in tank flange: Ø100 (3-15/16in) flange, 1/4in thick (eng-specs/Banjo 32200.pdf)
XPORT_BULK_L, XPORT_BULK_NUT_T = 68.33, 19.05          # TF200 overall length 2-11/16in · nut 3/4in (same drawing)
XPORT_BULK_HOLE_D = 3 * 25.4                            # the hole it needs in the plate, 3in: suppliers' listings for the TF200 (the drawing gives none; its thread scales to ~Ø75)
XPORT_ADAPTER_L, XPORT_ADAPTER_D = 92.1, 66.7          # 2in male cam × MNPT adapter (US Plastic 30619 = Banjo 200F): 3-5/8in overall (1-3/16in NPT thread), Ø2-5/8in collar (eng-specs/30619 - S200F.pdf)
XPORT_NPT_ENGAGE = 19                                  # 2in NPT hand-tight + wrench engagement (~3/4in) of the adapter into the bulkhead
XPORT_CAP_D, XPORT_CAP_L = 99.2, 70.6                  # McMaster 5535K44 2in dust cap: Ø3-29/32in body, 2-25/32in long incl. the lanyard lug (eng-specs/5535K44)
XPORT_CAP_LEVER_SPAN = 194.5                           # its two cam levers swing open to 7-21/32in tip-to-tip (same drawing)
XPORT_PITCH = 160      # port-to-port pitch (Z): cam levers set VERTICAL, so an opening lever (half-span 97) must clear the next cap (r 49.6) — 147 + clearance
# Recess box (mild steel, welded into the sealed end wall) holding all three ports inside the ISO shipping envelope; no cover
XPORT_BOX_T = 0.1196 * 25.4   # 11 ga A36 sheet (0.1196in)
XPORT_BOX_FLANGE = 30  # exterior weld flange lapping the end-wall skin
XPORT_BOX_CLR = 6      # inner clearance past an opened lever tip / cap edge
EXT_DRAIN_3_H = 1502   # X3: Brown drain port height (mm) — P-05 discharge level; the run goes straight out along the spine far face to the wall (the bottom port)
EXT_DRAIN_4_H = EXT_DRAIN_3_H + XPORT_PITCH   # 1662 — X4: Waste drain port; the P-03 discharge drops to it at the end wall, on the spine far face
EXT_FILL_1_H = EXT_DRAIN_4_H + XPORT_PITCH    # 1822 — X1: Blue fill port (top); X1 camlock → CV-1 → IBC-2's top cap, the run passing under Fan A
XPORT_BOX_Z0 = EXT_DRAIN_3_H - XPORT_CAP_LEVER_SPAN / 2 - XPORT_BOX_CLR   # box inner bottom: X3's lower lever tip + clearance
XPORT_BOX_Z1 = EXT_FILL_1_H + XPORT_CAP_LEVER_SPAN / 2 + XPORT_BOX_CLR    # box inner top: X1's upper lever tip + clearance
# Corridor end-wall D-rings (the two beside the corridor faces of the stacks): their backing plate (outside) clears the
# X-port box flange's bottom edge by IBC_ENDWALL_CORR_CLR at least, rounded down to 5mm; the inside plate then clears the
# box's bottom wall by more (the flange laps the box by its width).
IBC_ENDWALL_CORR_CLR = 5
IBC_ENDWALL_DRING_Z_CORR = 5 * math.floor((XPORT_BOX_Z0 - XPORT_BOX_T - XPORT_BOX_FLANGE - IBC_ENDWALL_CORR_CLR
                                            - IBC_ENDWALL_PLATE_H / 2) / 5)   # 1280 (backing top Z1357, 8.75mm under the flange)


def ibc_endwall_ring_z(ring_yd):
    """Clip center Z of an end-wall D-ring: the corridor pair low, under the X-port box; the side-gap pair higher."""
    return IBC_ENDWALL_DRING_Z_CORR if ring_yd in IBC_ENDWALL_DRING_YDS[1:3] else IBC_ENDWALL_DRING_Z
# Legacy aliases for downstream code
EXT_FILL_H   = EXT_FILL_1_H
EXT_FILL_YD  = EXT_PANEL_YD
EXT_DRAIN_H  = EXT_DRAIN_4_H
EXT_DRAIN_YD = EXT_PANEL_YD

# ── Ventilation fans (150mm compact axial panel fans, interior-mounted) ───────
# Both fans are identical — one part number, same baffle duct assembly.
# Fan A: exhaust, sealed end wall (X = C_LEN face), in the 270mm plumbing corridor
#         directly BELOW the X1 fill port (Yd=1181, Z=2000) — the only full-height
#         clear channel past the v2 1000L direct-stack (totes reach Z=2336 in both
#         flanking columns). Baffle duct extends 300mm into the corridor from X=C_LEN.
# Fan B: intake, mounted on the swinging panel (near corner zone, Yd=365 — outboard of
#         the PANEL_CUT_YD swing cut, so it rides the swinging part), LOW position.
#         Baffle duct protrudes 300mm from the panel EXTERIOR face. Self-contained wall fan
#         (louver+baffle+fan in the panel) — nothing to disconnect when the panel swings.
#         Operational mode (panel shut at the door): duct draws outside air through the open
#         cargo doorway. Transport mode: swings ~56° inboard with the panel (X≈1838, fan off).
#         Wiring via a flexible cable loop from the fixed door frame.
FAN_DIAM    = 150    # duct bore + wall / panel cut-out diameter (mm) — clears the fan venturi
FAN_BODY_D  =  51    # fan body depth (mm) — Orion OD172SAP datasheet (eng-specs/OD172SAP.pdf)
FAN_FRAME_W = 172    # fan frame width (mm), across the duct — datasheet
FAN_FRAME_H = 150    # fan frame height (mm) — datasheet drawing (150 ±0.5)
FAN_VENTURI_D = 144.5  # fan venturi (bore) diameter (mm) — datasheet
FAN_HOLE_SP = 162    # c/c of the two mounting holes on the fan's horizontal centerline (mm), 8× Ø4.3 (4 per face) — datasheet
FAN_HOLE_PAIR_DX = 126.8   # offset pair: across from the farther centerline hole (mm) — datasheet
FAN_HOLE_PAIR_SP = 133.3   # offset pair: c/c up the frame (mm) — datasheet
FAN_HOLE_PAIR_X = FAN_HOLE_SP / 2 - FAN_HOLE_PAIR_DX   # -45.8: offset pair from the fan center, across
FAN_HOLES = ((-FAN_HOLE_SP / 2, 0), (FAN_HOLE_SP / 2, 0),
             (FAN_HOLE_PAIR_X, -FAN_HOLE_PAIR_SP / 2), (FAN_HOLE_PAIR_X, FAN_HOLE_PAIR_SP / 2))   # (across, up) from the fan center
assert all(abs(math.hypot(*h) - FAN_HOLE_SP / 2) < 0.5 for h in FAN_HOLES)   # all four on one Ø162 circle (datasheet ±0.5)
FAN_FLANGE_T = 3     # fan frame end-flange thickness (mm) carrying the Ø4.3 holes (4 per face) — datasheet side view
FAN_A_EXT_FRAME = 380   # Fan A exterior louver box frame: back flange, square (ventilation Sheet 4)
# McMaster 5708N17 weather-resistant louver (eng-specs/5708N17_Weather-Resistant Louvers for Enclosures.pdf): 10.308 × 8.998in
# plate (0.072in), for a 7.75 × 6.25in opening; 6× 1/4in plate studs on an 8.75 × 7.44in pattern (+ a mid stud each side);
# hood depth, stud length and filter depth scaled from its side view. Both fans.
LOUVER_W, LOUVER_H, LOUVER_T = 261.8, 228.6, 1.83   # plate (mm)
LOUVER_CUT_W, LOUVER_CUT_H = 197, 159               # opening it covers (mm) — the 7¾ × 6¼in (196.9 × 158.8) opening cut to whole mm; the plate laps it
LOUVER_STUD_PX, LOUVER_STUD_PZ = 222.25, 189.0      # stud pattern, horizontal × vertical (mm); mid studs at Z 0
LOUVER_STUD_D, LOUVER_STUD_L = 6.35, 24             # stud Ø · length behind the plate (scaled)
LOUVER_HOOD = 7                                     # louver hoods stand proud of the plate (scaled)
LOUVER_FILTER_D = 16                                # mesh filter + brackets behind the plate (scaled)
# Fan A box frame: hat section in 3mm 5052 aluminum — back flange (FAN_A_EXT_FRAME sq) on the corrugation crests, 25mm walls,
# a 340mm square face carrying the louver. Deep enough for the studs + nuts and the filter (1mm short of the wall).
FAN_A_BOX_D, FAN_A_BOX_T, FAN_A_BOX_FACE = 25, 1/8 * 25.4, 340   # 1/8in 5052-H32 hat section (fan-grille-al-plate)
FAN_A_BOX_TEK = 180     # #12 × 3/4in drilling-screw half-pitch through the back flange corners (mm)
assert LOUVER_STUD_L < FAN_A_BOX_D and LOUVER_FILTER_D < FAN_A_BOX_D   # studs (from the face front) + filter stay inside the box
# Fan B louver on the hinge-panel ply band (ventilation Sheet 3, hingepanel Sheet 11): the louver bolts to a
# 3mm 5052 adapter plate on the bench (studs trimmed, nuts behind the plate); the nuts drop into pockets routed
# into the band and the plate screws to the ply at its corners — removable from outside, duct untouched.
FAN_B_ADAPT_W, FAN_B_ADAPT_H, FAN_B_ADAPT_T = 320, 290, 1/8 * 25.4   # 1/8in 5052-H32 sheet (fan-b-louver-adapter)
FAN_ADAPTER_T = 3/16 * 25.4   # fan adapter plate on the duct mouth flange — 3/16in 6061-T6 (fan-adapter-plate): the M4×8 fan screws take its full 4.76mm of thread
FAN_B_ADAPT_SCR_Y, FAN_B_ADAPT_SCR_Z = 145, 130       # #14 sheet-metal-screw half-pitch (outside the louver plate)
FAN_B_ADAPT_SCR_L = SMS14_L                          # #14 × 3/4in: a 1in screw would come through the bare 18mm band
assert FAN_B_ADAPT_SCR_L - FAN_B_ADAPT_T < PANEL_FAN_PLY_T - 1
LOUVER_STUD_TRIM = 14                                # Fan B studs cut to this length behind the louver plate (mm)
FAN_B_POCKET_D, FAN_B_POCKET_DEPTH = 14, 12          # nut pockets in the band (clear a 1/4-20 nut's corners)
LOUVER_NUT_AF, LOUVER_NUT_H = 11.11, 5.56             # 1/4-20 hex nut: 7/16in across flats × 7/32in thick
assert LOUVER_NUT_AF / 0.866 < FAN_B_POCKET_D and FAN_B_ADAPT_T + LOUVER_NUT_H <= LOUVER_STUD_TRIM
assert LOUVER_STUD_TRIM - FAN_B_ADAPT_T < FAN_B_POCKET_DEPTH < PANEL_FAN_PLY_T   # the band is bare ply: the pocket stops inside it
assert FAN_B_ADAPT_SCR_Y > LOUVER_W / 2 + 5 and FAN_B_ADAPT_SCR_Z > LOUVER_H / 2 + 5
assert LOUVER_STUD_PX / 2 - FAN_B_POCKET_D / 2 - LOUVER_CUT_W / 2 >= 5   # ply web between a pocket and the cutout
FAN_A_H     = round(XPORT_BOX_Z1 + XPORT_BOX_T + XPORT_BOX_FLANGE + 5 + FAN_A_EXT_FRAME / 2)   # 2153 — fan A center height AFF (mm): its exterior grille frame sits 5mm above the X-port recess box flange, on the sealed end wall in the clear plumbing corridor
FAN_B_H     = 700    # fan B center height AFF (mm — LOW; intake near floor). Raised 600→700 (2026-08-31, +100mm).
# Yd (width) positions — cross-ventilation diagonal: low intake (cargo-door
# panel) to high exhaust (far end wall), diagonally across the volume.
# rev 9 / B2: Fan A and Fan B SWAP sides (mirror about the centerline) so the
# intake fan (Fan B, on the swinging panel) sits in the NEAR corner by the pinhole
# wall — its conduit then runs along that wall; only a flex whip (with swing slack)
# bridges to the swinging panel so it follows the ~56° transport rotation.
FAN_A_YD    = EXT_FILL_YD  # = 1181mm — directly ABOVE the X1 fill port, in the 270mm plumbing corridor (clear full-height of the 1000L stack; relocated from Yd1996, which the taller 1000L totes buried — see ibc-reconfig-v2)
FAN_B_YD    = (PANEL_CUT_YD + PANEL_CORNER_YD_L) // 2  # 416 — fan CL: the cut → near-jamb span center; 24mm toward the stile of the band CL (FAN_B_BAND_YC)
assert FAN_B_BAND_Y0 + 20 < FAN_B_YD - FAN_B_ADAPT_W / 2 and FAN_B_YD + FAN_B_ADAPT_W / 2 < FAN_B_BAND_Y0 + FAN_B_BAND_W - 20   # adapter plate inside the band

# Baffle duct (one per fan, welded galvanized steel)
# Fan A: duct extends into container interior from wall
# Fan B: duct protrudes from panel exterior face (into open doorway / container)
DUCT_DEPTH  = 300    # Fan A's baffle duct depth (mm)
FAN_B_DUCT_DEPTH = 225   # Fan B's: its fan stands clear of the film's left edge and its slides in every position the stops allow
DUCT_HEIGHT = 200    # baffle duct opening height (mm)
# Duct → its 5mm wall flange: the duct's wall end turned out into a lip, 8× M4×8 per fan into the flange's own threads
DUCT_SHEET_T    = 0.85                     # 22 ga galvanized
FAN_WALL_LEG_T  = FAN_ADAPTER_T            # wall bracket (Fan A) / duct mounting flange (Fan B): the same 3/16in 6061-T6 plate (fan-wall-plate)
DUCT_LIP_W      = 12                       # lip past the duct wall
DUCT_LIP_HALF   = 95                       # half-length of each side's lip: the corners are cut away for the #12 screws
DUCT_LIP_NOTCH  = 11                       # half-width of the cut-away at each Fan-B M8 bolt
DUCT_LIP_SCR_R  = 107                      # screw line off the fan's center line
DUCT_LIP_SCR_P  = 60                       # screws at ± this along each side
DUCT_LIP_SCR_L  = 8                        # M4×8 pan head (92005A218)
DUCT_LIP_WASHER_N, DUCT_LIP_WASHER_T = 4, 0.8   # M4 washers (91166A230) under each head
DUCT_LIP_THREAD = DUCT_LIP_SCR_L - DUCT_SHEET_T - DUCT_LIP_WASHER_N * DUCT_LIP_WASHER_T   # 3.95 — thread in the flange
assert 0.9 * 4 < DUCT_LIP_THREAD < FAN_WALL_LEG_T - 4 * 0.1       # about one diameter of thread; the tip stays inside the plate even with four thinnest washers

# Shadow margins — distance from fan assembly to nearest cone edge (at worst depth)
# Fan A: duct extends inward from X=C_LEN wall
FAN_A_MARGIN = C_LEN - ZONE_R_START - FAN_DIAM // 2 - DUCT_DEPTH   # = 869mm ✓
# Fan B: on the door-end panel at Yd FAN_B_YD; its baffle duct + fan body reach FAN_B_DUCT_DEPTH + FAN_BODY_D inboard of X0.
# Shadow margin = the image cone's left edge at that Yd, less that reach.
FAN_B_MARGIN = round(cone_left(FAN_B_YD) - FAN_B_DUCT_DEPTH - FAN_BODY_D)

# ── Output directories ────────────────────────────────────────────────────────
DIAGRAMS_DIR = os.environ.get("TBS_DIAGRAMS_DIR") or os.path.join(PROJECT_ROOT, "docs", "assets")  # co-located with the docs that cite them (assets/<name>) so GitHub renders them in-repo; env override: lint regenerates to a temp dir to byte-diff the cascade

# ── Raster resolution (savefig dpi) ───────────────────────────────────────────
# One knob for the whole diagram set so it can't drift across ~90 savefig calls.
DIAGRAM_DPI    = 300   # engineering diagrams — high DPI so text stays sharp when zoomed
DISTORTION_DPI = 150   # override for the dark full-bleed distortion renders (no fine text; keeps files smaller)

# ── Palette (shared drawing style) ───────────────────────────────────────────
# One home for the two style defaults every diagram repeats, so they can't drift
# across generators (dark distortion/portrait views set their own background locally).
FONT    = {"fontfamily": "monospace"}   # shared label font for the whole diagram set
BG      = "#FFFFFF"   # white page background
C_OUT   = "#1A1A1A"   # outlines
C_CL    = "#2060A0"   # center lines
C_DIM   = "#505050"   # dimensions (the lighter gray — unified from electrical's module value 2026-10)
C_ALUM  = "#C8D8E8"   # aluminum fill
C_STEEL = "#B0B0B8"   # steel fill
C_GASKT = "#5A3020"   # gasket/neoprene

# ── Unified component color palette ──────────────────────────────────────────
# Single source of truth for equipment colors across all diagrams.
C_LT_DRUM      = "#E8E0D0"   # light trap revolving drum
C_BLUE_IBC     = "#4A90D9"   # blue IBC tanks
C_BROWN_IBC    = "#9C7A3C"   # brown IBC tank
C_WASTE_IBC    = "#7A6B5A"   # waste IBC (rev 5: replaces C_WASTE_DRUM)
C_EVAP         = "#3DAA96"   # evaporative cooler
C_ELEC         = "#F5C518"   # electrical panel
C_BATT         = "#6A5ACD"   # battery bank
C_PUMP         = "#E8884A"   # pump manifold
C_WALL         = "#C0C0C8"   # container walls (lighter than C_STEEL so walls read distinct from steel)
C_HINGE_PANEL  = "#C8C8C0"   # hinge panel body (generic / schematic block)
C_WOOD         = "#C9A36B"   # plywood — fan-mount band + equipment panel (rev11 material legend)
C_PLASTIC      = "#6E8CA0"   # 1/8″ HDPE panel skins + B2 bay (rev11; differentiates plastic from wood)
# Film-plane corner mechanism — shared by the 3D model and the 2D sheets so the two read alike
C_FP_FRAME     = "#8FB0C8"   # film-plane 2x2 6061 angle frame
C_FP_TILT      = "#2E8B57"   # green Z (tilt) way
C_FP_SWING     = "#7B5EA7"   # purple X (swing) way
C_FP_CARRIAGE  = "#C04010"   # skate carriage plate, X + Z carriages, Z-bar spacer
C_FP_UJOINT    = "#FFC000"   # U-joint yokes (gold)
C_FP_UHMW      = "#C9B78F"   # polymer: spin bushing, UHMW pads
C_FILM         = "#2060A0"   # film plane / muslin
C_PINHOLE_EQ   = "#CC6600"   # pinhole aperture
C_FAN          = "#A0A0A8"   # fans (A and B)
C_PROC_ZONE    = "#E8F5E9"   # processing tray zone

# ── Water pipe FLUID palette — one convention for every 2D diagram AND 3D model ──
# A pipe's color says what it carries: Blue = fresh, Brown = recycled/used, near-black = waste.
# A line that carries either Blue or Brown (downstream of the BV-05 selector) is STRIPED in both.
# Fittings, port stubs, valves and flex jumpers are NOT fluid colors (neutral / their own), so black
# reads as waste only.  Enforced by lint.py (pipe runs in the water generators use only these).
C_PIPE_FRESH   = "#2979B8"   # Blue circuit — fresh water
C_PIPE_RECYCLE = "#6B4A2E"   # Brown circuit — used / filtered-recycled water
C_PIPE_WASTE   = "#2B2B2B"   # Black circuit — waste water
C_PIPE_FITTING = "#9AA0A8"   # neutral PVC fitting / port-stub grey
C_CCT_C1 = "#D81B7A"   # Circuit C1 (corridor pumps) cable — magenta: no water color is pink, so pump power never reads as a pipe
C_CCT_C2 = "#F06EAA"   # Circuit C2 (tray-drain P-04) — the light tint of C1
C_PV_POS = "#8B1A1A"        # solar + wires and connectors: the same red as the battery + cables
C_CCT_C_DK = "#9C1257" # darker magenta edge for Circuit C in 2D

# ── Convenience summary (printed on import in debug mode) ────────────────────
# ─── FASTENER CATALOG ─────────────────────────────────────────────────────────────────────────────────────────────
# Every fastener SKU the 3D models draw at true size, keyed by part number, read off the vendor drawing in eng-specs/
# (<part_no>_*.pdf; Grainger: grainger-<sku>.pdf).  tbs_draw.ruby_bolt(spec=…) / ruby_flat_head(spec=…) draw from it:
# hex / flanged-hex / pan / flat-countersunk heads, hex / nyloc / weld nuts, flat and split washers.  mm throughout;
# washer T is the (min, max) thickness range on the drawing — drawn at the mean.
#   kind: "hex" (ISO 4014/4017 head), "flange_hex" (drilling screw, washer face), "pan" (pan / rounded head),
#         "flat" (90° countersunk, hex drive), "hex_nut", "nyloc", "weld_nut", "washer", "split"
_IN = 25.4
FASTENERS = {
    # hex head bolts / screws
    "91280A716": dict(kind="hex", d=12, L=30, head_af=19, head_h=7.5),                 # M12×1.75 × 30, class 8.8 zinc
    "91280A722": dict(kind="hex", d=12, L=45, head_af=19, head_h=7.5),                 # M12 × 45
    "91263A945": dict(kind="flat", d=12, L=70, head_d=24, head_h=6.5, key=8),            # M12 × 70 countersunk, class 10.9: wall bolts behind the folded cargo doors
    "91280A727": dict(kind="hex", d=12, L=55, head_af=19, head_h=7.5),                 # M12 × 55, fully threaded (91280A727 drawing)
    "91280A734": dict(kind="hex", d=12, L=75, head_af=19, head_h=7.5, thread_min=30),   # M12 × 75, 30mm min thread (91280A734 drawing)
    "91280A737": dict(kind="hex", d=12, L=90, head_af=19, head_h=7.5),                 # M12 × 90
    "91280A739": dict(kind="hex", d=12, L=100, head_af=19, head_h=7.5, thread_min=30),  # M12 × 100 partially threaded, 30mm min thread (91280A739 drawing) — end-wall D-ring plates
    "91280A642": dict(kind="hex", d=10, L=50, head_af=17, head_h=6.4),                 # M10×1.5 × 50
    "91280A083": dict(kind="hex", d=8, L=20, head_af=13, head_h=5.4),                  # M8×1.25 × 20
    "91420A444": dict(kind="flat", d=6, L=45, head_d=11, head_h=3, drive="phillips"),   # M6×1.0 × 45 zinc: apron lip cleats, pipe cover
    "91280A342": dict(kind="hex", d=6, L=40, head_af=10, head_h=4),                    # M6×1.0 × 40, class 8.8
    "91287A137": dict(kind="hex", d=6, L=20, head_af=10, head_h=4),                    # M6×1.0 × 20, 18-8
    "92314A657": dict(kind="hex", d=5, L=55, head_af=8, head_h=3.5),                   # M5×0.8 × 55, 18-8
    "93635A210": dict(kind="hex", d=6, L=16, head_af=10, head_h=4),                    # M6×1.0 × 16, 316 — tray seam laps
    "22TL84":    dict(kind="hex", d=16, L=90, head_af=24, head_h=10),                  # M16×2 × 90, class 8.8 (Grainger)
    # drilling / sheet-metal screws (inch)
    "90822A580": dict(kind="flange_hex", d=0.216 * _IN, L=0.75 * _IN, head_af=5 / 16 * _IN, head_h=0.194 * _IN,
                      flange_d=0.432 * _IN),                                           # #12-14 × 3/4in, 410 SS
    "12-14x1-1/4": dict(kind="flange_hex", d=0.216 * _IN, L=1.25 * _IN, head_af=5 / 16 * _IN, head_h=0.194 * _IN,
                        flange_d=0.432 * _IN),                                         # the same screw, 1-1/4in long: no part number yet
    "90822A536": dict(kind="flange_hex", d=0.242 * _IN, L=3.5 * _IN, head_af=3 / 8 * _IN, head_h=0.24 * _IN,
                      flange_d=0.52 * _IN),                                            # #14 × 3-1/2in, 410 SS
    "90190A313": dict(kind="pan", d=0.242 * _IN, L=0.75 * _IN, head_d=0.476 * _IN, head_h=0.169 * _IN),   # #14 × 3/4in rounded head
    "91070A252": dict(kind="pan", d=0.138 * _IN, L=0.625 * _IN, head_d=0.270 * _IN, head_h=0.090 * _IN),  # #6 × 5/8in rounded head
    # pan heads (metric)
    "92005A430": dict(kind="pan", d=6, L=25, head_d=12, head_h=4.6),                   # M6 × 25, ISO 7045
    "92005A218": dict(kind="pan", d=4, L=8, head_d=8, head_h=3.1),                     # M4 × 8, ISO 7045
    # flat-head (90° countersunk) hex-drive
    "92125A188": dict(kind="flat", d=4, L=8, head_d=8, head_h=2.3, key=2.5),           # M4 × 8, 18-8
    "92125A130": dict(kind="flat", d=3, L=10, head_d=6, head_h=1.7, key=2),             # M3 × 10, 18-8
    "M4x20-flat": dict(kind="flat", d=4, L=20, head_d=8, head_h=2.3, key=2.5),          # M4 × 20, DIN 7991, A2: SKU to verify
    "92010A222": dict(kind="flat", d=4, L=FP_ACM_SCREW_L, head_d=7.5, head_h=2.2, key=None, drive="phillips"),   # M4 × 12 Phillips No. 2, 18-8 — ACM → frame
    "92125A212": dict(kind="flat", d=5, L=16, head_d=10, head_h=2.8, key=3),           # M5 × 16, 18-8
    "90031A199": dict(kind="flat", d=4.17, L=25.4, head_d=8.43, head_h=2.54, key=None, drive="phillips"),   # #8 × 1in, same family
    "90031A201": dict(kind="flat", d=4.17, L=31.75, head_d=8.43, head_h=2.54, key=None, drive="phillips"),   # #8 × 1-1/4in, same family
    "90031A205": dict(kind="flat", d=4.17, L=50.8, head_d=8.43, head_h=2.54, key=None, drive="phillips"),   # #8 × 2in Phillips FH wood screw, zinc (drawing: 0.164 / 2 / 0.332 / 0.1in)
    "92125A216": dict(kind="flat", d=5, L=25, head_d=10, head_h=2.8, key=3),           # M5 × 25, 18-8
    "92125A280": dict(kind="flat", d=8, L=12, head_d=16, head_h=4.4, key=5),           # M8 × 12, 18-8
    "92125A284": dict(kind="flat", d=8, L=20, head_d=16, head_h=4.4, key=5),           # M8 × 20, 18-8
    "92125A234": dict(kind="flat", d=6, L=10, head_d=12, head_h=3.3, key=4),           # M6 × 10, 18-8
    "92125A240": dict(kind="flat", d=6, L=20, head_d=12, head_h=3.3, key=4),           # M6 × 20, 18-8
    "92125A242": dict(kind="flat", d=6, L=25, head_d=12, head_h=3.3, key=4),           # M6 × 25, 18-8
    "93395A354": dict(kind="flat", d=6, L=12, head_d=12, head_h=3.3, key=4),           # M6 × 12, 316
    # nuts
    "90591A181": dict(kind="hex_nut", d=12, af=19, h=10),                              # M12 hex nut, zinc
    "93337A700": dict(kind="weld_nut", d=12, af=19, h=8.6),                            # M12 hex weld nut (+1.4mm pilot)
    "90576A815": dict(kind="nyloc", d=8, af=13, h=8),                                  # M8 nyloc, zinc
    "93625A250": dict(kind="nyloc", d=6, af=10, h=6),                                  # M6 nyloc, 18-8
    "93625A200": dict(kind="nyloc", d=5, af=8, h=5),                                   # M5 nyloc, 18-8
    "93625A150": dict(kind="nyloc", d=4, af=7, h=FP_ACM_NUT_H),                        # M4 nyloc, 18-8 — ACM → frame
    "94205A250": dict(kind="nyloc", d=6, af=10, h=6),                                  # M6 nyloc, 316 — tray seam laps
    "22UK56":    dict(kind="hex_nut", d=16, af=24, h=13),                              # M16 hex nut, class 8 (Grainger)
    # washers
    "91166A290": dict(kind="washer", d=12, od=24, id=13, t=(2.3, 2.7)),                # M12 flat, zinc
    "91202A246": dict(kind="split", d=12, od=21.1, id=12.7, t=(2.3, 2.7)),             # M12 split lock, zinc
    "91166A280": dict(kind="washer", d=10, od=20, id=10.5, t=(1.8, 2.2)),              # M10 flat, zinc
    "91166A270": dict(kind="washer", d=8, od=16, id=8.4, t=(1.4, 1.8)),                # M8 flat, zinc
    "91166A230": dict(kind="washer", d=4, od=9, id=4.3, t=(0.7, 0.9)),                 # M4 flat, zinc
    "93475A250": dict(kind="washer", d=6, od=12, id=6.4, t=(1.4, 1.8)),                # M6 flat, 18-8
    "91100A150": dict(kind="washer", d=6, od=18, id=6.4, t=(1.4, 1.8)),                # M6 oversized, zinc
    "93475A240": dict(kind="washer", d=5, od=10, id=5.3, t=(0.9, 1.1)),                # M5 flat, 18-8
    "95211A160": dict(kind="washer", d=6, od=18, id=6.4, t=(1.4, 1.8)),                # M6 oversized, 316 — tray seam laps
    "25DK62":    dict(kind="washer", d=16, od=30, id=17, t=(3.0, 3.0)),                # M16 flat (Grainger)
    "22UK12":    dict(kind="split", d=16, od=27.4, id=16.2, t=(3.5, 3.5)),             # M16 split lock (Grainger)
}


assert abs(FASTENERS["90822A580"]["flange_d"] - IBC_BC_SCREW_HEAD_D) < 0.01 and abs(FASTENERS["90822A580"]["head_h"] - IBC_BC_SCREW_HEAD_H) < 0.01
assert abs(FASTENERS["90190A313"]["head_d"] - SMS14_HEAD_D) < 0.1 and abs(FASTENERS["90190A313"]["head_h"] - SMS14_HEAD_H) < 0.1


def fastener_t(part_no):
    """Drawn thickness of a catalog washer: the mean of its (min, max) range."""
    lo, hi = FASTENERS[part_no]["t"]
    return (lo + hi) / 2



if __name__ == "__main__":
    print("TBS-001 Constants (rev 7)")
    print(f"  Container:      {C_LEN} × {C_WID} × {C_HGT}mm")
    print(f"  Film plane:     {FP_W} × {FP_H}mm  (X={FP_X_L}–{FP_X_R})")
    print(f"  Muslin mount:   {MAG_N_TOTAL} threaded encased magnets Ø{MAG_D} at {MAG_SPACING}mm on {MAG_TAPE_LEN/1000:.1f} m of receptive tape (all 4 edges)")
    print(f"  Pinhole:        X={PH_X}  H={PH_H}  Ø{PH_D}mm  f/{PH_FNO}")
    print(f"  Rails:          X={RAIL_X_L} – {RAIL_X_R}  span={RAIL_SPAN}mm")
    print(f"  Max tilt:       {MAX_TILT_DEG:.1f}°")
    print(f"  Max swing:      {MAX_SWING_DEG:.1f}°")
    print(f"  Left zone:      X=0–{ZONE_L_END}mm (light trap drum only)")
    print(f"  Right zone:     X={ZONE_R_START}–{C_LEN}mm")
    print(f"  Cone at Y=FP_Y: X={cone_left(FP_Y):.0f} – {cone_right(FP_Y):.0f}")
    print(f"  Hinge panel:    corner={PANEL_CORNER_T}mm  center={PANEL_CENTER_T}mm  step={PANEL_STEP}mm")
    print(f"  Panel zones:    corners Yd=0–{PANEL_CORNER_YD_L} / {PANEL_CORNER_YD_R}–{C_WID}  center Yd={PANEL_CORNER_YD_L}–{PANEL_CORNER_YD_R}")
    print(f"  Panel swing:    {SWING_LOCK_DEG}° about pivot (X={PIVOT_X}, Yd={PIVOT_YD})  cut Yd={PANEL_CUT_YD}  far strip Yd={FAR_STRIP_YD0}-{C_WID}")
    print(f"  Panel floor gap:{PANEL_FLOOR_GAP}mm (tray rim={PROC_TRAY_RIM}mm)  pivot post=Ø{PIVOT_POST_OD}×{PIVOT_POST_T}  drum cage Yd={DRUM_CAGE_YD_L}-{DRUM_CAGE_YD_R}")
    print(f"  IBC 2x2 stack:  X={IBC_COL_X}–{IBC_COL_X+IBC_W}  near Yd={BLUE_IBC_Y}  far Yd={IBC_FAR_Y}")
    print(f"  IBC corridor:   Yd={CORRIDOR_YD_NEAR}–{CORRIDOR_YD_FAR}  width={CORRIDOR_W}mm")
    print(f"  IBC stack H:    {IBC_H_STK}mm  (ceiling {C_HGT}mm → headroom {C_HGT - IBC_H_STK}mm)")
    print(f"  Corridor panel: rear X={CPANEL_X}  shirt X={CPANEL_SHIRT_X}  T={EQPANEL_T}mm  Z={CPANEL_Z0}–{CPANEL_Z1}  Yd={CPANEL_YD}–{CPANEL_YD_FAR}")
    print(f"  Pumps on panel: X={PUMP_X}–{PUMP_X + PUMP_W}  Z={PUMP_H_LO}–{PUMP_H_HI}  Yd={PUMP_YD}  depth={PUMP_D}mm  Yd_span={PUMP_YD_SPAN}mm")
    print(f"  Filters:        F1 Z={F1_Z}  F2 Z={F2_Z}  F3 Z={F3_Z}  Yd={FSKID_YD}  X protrusion={BB_OD}mm")
    print(f"  Filter housing: OD={BB_OD}mm  H={BB_H}mm (4.5\"×10\")")
    print(f"  Proc tray:      X={PROC_TRAY_X_L}–{PROC_TRAY_X_R}  Yd={PROC_TRAY_YD_NEAR}–{PROC_TRAY_YD_FAR}  rim={PROC_TRAY_RIM}mm")
    print(f"  Tray sump:      X={PROC_TRAY_DRAIN_X}  Yd={PROC_TRAY_DRAIN_YD}")
    print(f"  Walkway:        std={WALKWAY_W}mm  wide={WALKWAY_NEAR_WIDE_W}mm (X={WALKWAY_NEAR_WIDE_X_L}–{WALKWAY_NEAR_WIDE_X_R})")
    print(f"  Right walkway:  CANTILEVER RECTANGLE  (40×40 SHS frame + 2 IBC-upright arms + combined corner plates)")
    print(f"  Left walkway:   LIFT-OUT GRATE  span={WALKWAY_LEFT_SPAN}mm  ({len(LEFT_WK_CANT_LEG_YDS)} floor-leg cantilevers)")
    print(f"  Walkway open:   X={PROC_OPEN_X_L}–{PROC_OPEN_X_R}  Yd={PROC_OPEN_YD_N}–{PROC_OPEN_YD_F}  area={PROC_OPEN_AREA:.2f} m²")
    print(f"  Evap cooler:    EXTERNAL — duct Ø{EVAP_DUCT_D}mm at X={EVAP_DUCT_X} Z={EVAP_DUCT_Z}")
    print(f"  EP:             X={EP_X}–{EP_X+EP_W}  Z={EP_H_LO}–{EP_H_HI} [rev7: raised]")
    print(f"  Battery:        X={BA_X}–{BA_X+BA_W}  Z={BA_H_LO}–{BA_H_HI}  depth={BA_D}mm [rev7: slim]")
    print(f"  Spray bar:      GANTRY  span={SPRAY_BAR_SPAN}mm  beam Z={SPRAY_BAR_Z_BOT}–{SPRAY_BAR_Z_TOP}  wheels Ø{SPRAY_BAR_WHEEL_DIA}  {SPRAY_BAR_N_NOZZLES} nozzles @ {SPRAY_BAR_NOZZLE_PITCH}mm")
    print(f"  Ext fill port:  H={EXT_FILL_H}mm  Yd={EXT_FILL_YD}mm")
    print(f"  Ext drain port: H={EXT_DRAIN_H}mm  Yd={EXT_DRAIN_YD}mm")
    print(f"  Fan A (exhaust):far end wall  H={FAN_A_H}mm AFF  Ø{FAN_DIAM}mm  margin={FAN_A_MARGIN}mm")
    print(f"  Fan B (intake): door panel    H={FAN_B_H}mm AFF  Ø{FAN_DIAM}mm  margin={FAN_B_MARGIN}mm")
    print(f"  Baffle duct:    A {DUCT_DEPTH}mm, B {FAN_B_DUCT_DEPTH}mm deep × {DUCT_HEIGHT}mm H")
