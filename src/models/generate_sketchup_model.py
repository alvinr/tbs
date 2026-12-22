#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_sketchup_model.py — Generate Ruby code for the TBS-001 "Overview"
SketchUp model.

Reads spatial constants from tbs_constants.py and builds Ruby that creates the
model via the SketchUp MCP plugin (eval_ruby / sketchup_client).

Organization (chosen build convention):
  - Each subsystem is a **ComponentDefinition** placed as one instance.
  - Each instance lives on its own **Tag** (layer) for show/hide.
  - **Scenes** (pages) capture useful visibility states.
  - Re-runs are **idempotent**: ALL prior instances (groups, components, text) are
    erased and their definitions purged before rebuilding — including any manually
    placed 'Sree' scale figure (the person is no longer preserved).

Subsystems / tags:
  Container Shell      → Shell            (ceiling ghosted)
  Walkways             → Walkways
  Processing Tray      → Processing Tray
  Pinhole Assembly     → Pinhole          (wall adapter + O-ring + disc-holder plate + ring + aperture)
  Optical Axis         → Optical Axis     (pinhole → film-plane center)
  Film Plane Mechanism → Film Plane       (rails + framed muslin screen)

Usage
-----
    python3 src/models/generate_sketchup_model.py          # print Ruby
    python3 src/models/generate_sketchup_model.py --save   # write overview.rb
    python3 src/models/generate_sketchup_model.py --send    # push to SketchUp
"""

import os
import sys
import math
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "generators"))
from tbs_constants import BA_PACK_W, EP_CTRL_FACE_YD, EP_ESTOP_DX, EP_ESTOP_Z, ESTOP_PLATE_T, ESTOP_PROUD, ESTOP_BTN_L, C_LEN, C_WID, C_HGT, WALL_T, PP_ESTOP_XY, PWR_PANEL_FACE_Y, PWR_PANEL_X, PWR_PANEL_Z, FAN_A_YD, FAN_A_H, DUCT_DEPTH, FAN_BODY_D, PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, PROC_TRAY_RIM, PROC_TRAY_FLOOR_Z_LOW, tray_floor_z, WALKWAY_W, WALKWAY_H, WALKWAY_GRATE_T, WALKWAY_RIGHT_X, WALKWAY_RIGHT_W, WALKWAY_LEFT_X, WALKWAY_BRACKET_T, WALKWAY_BRACKET_H, CONTAINER_RIB_SPACING, WALKWAY_NEAR_WIDE_W, WALKWAY_NEAR_WIDE_X_L, WALKWAY_NEAR_WIDE_X_R, WALKWAY_LEFT_WIDE_W, WALKWAY_LEFT_WIDE_YD_L, WALKWAY_LEFT_WIDE_YD_R, PH_X, PH_H, PH_D, FP_X_L, FP_X_R, FP_H, FP_Y, RAIL_X_R, FP_RAIL_WEB, FP_RAIL_FLANGE, FP_RAIL_BUILD_BOT, FP_RAIL_GUIDE_GAP, FP_RAIL_ZC_BOT, FP_RAIL_ZC_TOP, FP_FILM_TOP, BAY_FRONT_X, BAY_WALL_T, PANEL_CENTER_T, PANEL_CORNER_T, PANEL_FLOOR_GAP, PANEL_CORNER_YD_L, PANEL_CORNER_YD_R, PIVOT_X, PIVOT_YD, SWING_LOCK_DEG, PANEL_CUT_YD, FAR_STRIP_YD0, PIVOT_POST_OD, DRUM_CAGE_X0, DRUM_CAGE_X1, DRUM_CAGE_YD_L, DRUM_CAGE_YD_R, WALKWAY_NEAR_LIFTOUT_X_R, BB_OD, BB_H, EQPANEL_T, IBC_COL_X, IBC_H_1000, IBC_PALLET_H, BLUE_IBC_Y, IBC_FRAME_RHS, IBC_FRONT_BAR_D, IBC_FOOT_PLATE, IBC_FOOT_PLATE_T, IBC_FOOT_PLATE_D, FLOOR_PLATE_T, IBC_FOOT_BOLT_PCD, IBC_FRONT_FOOT_DX, IBC_FRONT_RAIL_H, IBC_FRONT_RAIL_W, FP_CORNER_SEAT_PLATE_T, DRUM_CX, DRUM_CY, DRUM_R, DRUM_H_LT, LT_HOUSING_R, LT_HOUSING_T, LT_DRUM_OR, LT_DRUM_T, LT_OPENING_DEG, EP_X, EP_H_HI, SOLAR_ARRAY_X, SOLAR_ARRAY_YD, SHELF_X_L, SHELF_X_R, SHELF_W, SHELF_H, SHELF_T, SHELF_DEPTH, SHELF_YD_NEAR, SHELF_YD_FAR, SHELF_STOW_TOP_Z, EVAP_W, EVAP_D, EVAP_H, EVAP_DUCT_X, INVERTER_X, INVERTER_Z, INVERTER_W, INVERTER_H, INVERTER_D, FAN_BODY_D, FAN_A_YD, FAN_A_H, FAN_B_YD, FAN_B_H, DUCT_DEPTH, DUCT_HEIGHT, BV05_X, BV05_Z, BV06_Z, TAP_X, TAP_Z, TAP_PIPE_OD, PUMP_PIPE_OD, SPRAY_BAR_FEED_Z, SPRAY_BAR_TRAY_FLOOR, PROC_TRAY_DRAIN_X, PROC_TRAY_SUMP_Z, SUMP_SUCTION_WALL_RUN_Z, PWP_FILTER_X1, PWP_FILTER_X2, PWP_FILTER_X3, PWP_FILTER_TOP_Z, PWP_FILTER_YD, PWP_P02_X, PWP_SV01_X, PWP_WAIST_Z, PWP_SV01_Z, PWP_PANEL_X0, PWP_PANEL_X1, PWP_PANEL_Z0, PWP_PANEL_H, PWP_SROW_Z0, PWP_ACC2_X, PWP_ACC2_Z0, RWK_X_L, RWK_X_R, RWK_ARM_BOT, RWK_ARM_TOP, RWK_AH, RWK_ARM_W, RWK_BEARER_W, RWK_X_UP, RWK_J6_BOLT_ZS, RWK_J6_EP_H, RWK_RIBBON_NOTCH_YDS, PDH_PLATE_OD, PDH_RING_OD, PDH_PLATE_T, PDH_RING_T, PDH_ADAPT_OD, PDH_ADAPT_T, PDH_MOUNT_BC, PDH_MOUNT_N, PDH_SEAL_D, PDH_SEAL_GROOVE_W, PDH_SEAL_GROOVE_DEP, PH_INBOARD, PDH_MOUNT_BOLT_L, PDH_MOUNT_WASHER_T, PDH_MOUNT_WASHER_OD, PDH_MOUNT_HEAD_D, PDH_MOUNT_HEAD_H, BA_X, BA_D, BA_H_LO, BA_H_HI, SOLAR_ARRAY_Z, SOLAR_PANEL_W, SOLAR_PANEL_L, SOLAR_GAP, SOLAR_TILT_DEG
from tbs_constants import SHELF_STAY_RISE, SHELF_LIP_T, SHELF_LIP_H, SHELF_HINGE_LEAF
from tbs_constants import HP_EPDM_W, HP_EPDM_GAP, PANEL_Z_TOP, DOOR_FRAME_YD0, DOOR_FRAME_YD1
from generate_pinhole_disc_holder_model import ruby_annulus  # noqa: E402

from tbs_draw import *            # shared drawing/material primitives (Phase 0 extraction)


# Subsystem → tag map (also drives tag creation order).
TAGS = ["Shell", "Shell Floor", "Shell Far", "Walkways", "Processing Tray",
        "Pinhole", "Optical Cone", "Image Cone", "Film Plane", "Combined Plate",
        "Pivot Axle", "Spray Bar", "Plumbing Panel",
        "IBC Stack", "IBC Rack", "Light Trap", "Electrical", "Shelf",
        "Light Seal", "Lighting", "Evap Cooler", "Water Hookups", "Fans",
        "Water Plumbing", "Solar Array", "Fan Wiring", "EP Ext Wiring", "Labels"]


# Major system components to call out in the "Labeled" scene.
# (component instance name, label text, leader Δx mm, leader Δz mm) — the leader is
# anchored at the component's bounds top-centre and fanned out so labels don't pile up.
# (component name, text, leader Δx, Δy, Δz mm). Δy pulls the label OUT of a wall
# toward the viewer (the camera looks from the −Y / pinhole-wall side).
OVERVIEW_LABELS = [
    ("Pinhole Assembly",      f"PINHOLE  Ø{PH_D}mm",                 -140, -1120,  630),
    ("Processing Tray",       "PROCESSING TRAY",                  -250,     0,  650),
    ("Corridor Equipment",    "CORRIDOR PLUMBING PANEL",          520,     0,  820),
    ("IBC Stack",             "IBC WATER STORAGE\n4x tote",        600,     0, 1300),
    ("Light-Trap Drum",       "LIGHT-TRAP DRUM\n(entry)",         -650,     0, 1050),
    ("Electrical",            "ELECTRICAL PANEL",                  500,     0,  560),
    # rev13: the fold-down shelf lost its ceiling hanger rods, so a bounds-top anchor
    # now lands on the shelf assembly (not the roof) — anchor on the component so the
    # leader TRACKS the shelf wherever it's positioned (was a stale explicit point).
    ("Chemistry Shelf",       "CHEMISTRY SHELF",                  -200,  -850,  700),
]

# Labels anchored at an explicit point (mm) — for items NOT represented by a single
# component instance: the two fans live in one "Fans A & B" component that spans both
# ends of the container (so its bounds-centre lands in the empty middle), and the
# battery bank lives inside the "Electrical" component.
# (x, y, z, text, leader Δx, Δy, Δz mm)
OVERVIEW_POINT_LABELS = [
    (2399, 2400, 1200, "FILM PLANE\ntilt / swing", 0, 600, 400),  # tip ON the plane; label OUTSIDE far wall (Yd>2410)
    (PWP_FILTER_X2, PWP_FILTER_YD, PWP_FILTER_TOP_Z - BB_H, "3-STAGE FILTER SKID", -300, -750, 350),  # ON the middle filter sump
    (SOLAR_ARRAY_X + SOLAR_PANEL_W + SOLAR_GAP + SOLAR_PANEL_W / 2,         # center of the middle panel's tilted face
     SOLAR_ARRAY_YD - SOLAR_PANEL_L / 2 * math.cos(math.radians(SOLAR_TILT_DEG)),
     SOLAR_ARRAY_Z + 120 + SOLAR_PANEL_L / 2 * math.sin(math.radians(SOLAR_TILT_DEG)), "SOLAR ARRAY\n3× 200W (30° tilt)",
     -200, -700, 700),
    ((C_LEN - DUCT_DEPTH) + FAN_BODY_D / 2, FAN_A_YD, FAN_A_H, "FAN A\n(exhaust, IBC end)",  400,    0,  450),
    (275,   365,  680, "FAN B\n(intake, door end)", -820, -200,   80),  # out the cargo-door end (⊥ door), clear of drum
    (BA_X + BA_PACK_W / 2, BA_D, (BA_H_LO + BA_H_HI) / 2, "BATTERY 1× 100Ah\n(2nd pack ghosted = plug-in)",    -300, -600,  900),
    # Cct-E inverter (Electrical component, on the pinhole wall beside the battery stack): explicit-point label
    # at its top-centre; fan up-left + pulled toward the viewer, clear of the battery/E-stop.
    (INVERTER_X + INVERTER_W // 2, INVERTER_D // 2, INVERTER_Z + INVERTER_H,
     "CCT-E INVERTER\n12->120V AC (cooler)", -430, -820, 480),
    (PWR_PANEL_X + PP_ESTOP_XY[0], PWR_PANEL_FACE_Y - 25, PWR_PANEL_Z + PP_ESTOP_XY[1], "EMERGENCY E-STOP\n(external panel — kills all DC)", -550, -450,  350),
    (EP_X + EP_ESTOP_DX, EP_CTRL_FACE_YD + ESTOP_PLATE_T + ESTOP_PROUD - ESTOP_BTN_L / 2, EP_ESTOP_Z,   # the button's center
     "INTERIOR E-STOP\n(EP face — parallel)", 360, -500, -180),
    # Walkways span paired/perimeter parts, so their bounds-centre would land in the
    # empty middle — anchor on the actual NEAR member instead.
    (EVAP_DUCT_X - EVAP_W / 4, -WALL_T - EVAP_D - 100, EVAP_H * 0.7, "EVAP COOLER", -300, -500, 500),  # cooler front face (the component also holds its cord + duct, so a bounds anchor misses the body)
    (2400,  150,   65, "WALKWAYS",                   -200, -850,  750),  # near walkway strip
    # Spray Bar: the push pole inflates the component bbox up to Z~970, so a bounds
    # top-centre anchor floats the leader tip into mid-air above the beam (reads as the
    # tray below). Anchor on the beam itself — top-centre at the print centre X=2400,
    # gantry Yd=1180, beam top Z=60. Leader is 30% shorter than the prior version.
    (2400, 1180,   60, "SPRAY BAR",                   315, -1890,  910),
    ( 175, 2287, 1700, "PIVOT POST Ø89\n(panel swing axis)", 500, -200, 600),  # the swing pivot
    (5099, 1190, 2095, "12V DIST BLOCK\n(Cct C)", 300, 0, 450),  # top face of pw "12V distribution block (Cct C, rear)" (X = pw.DIST_BLOCK_X; pw imports ov, so not importable here)
]


# Sub-model callouts that anchor on geometry only their own model has (context doors, an off-panel arrow, the film
# plane in its sub-model pose, a bottle tag placed for that model's camera) — left out of the overview scenes.
SCENE_LABEL_SKIP = ("CARGO DOORS", "TO SPRAY BAR", "IBC-3 citric-acid", "UPPER rails (ceiling)", "HORIZONTAL slide (X")


def scene_label_tag(scene):
    return f"Labels {scene}"


def image_cone_geom():
    """(apex, circle center, radius) of the image cone: the pinhole to the circle on the film plane that just
    circumscribes the film rectangle — the image circle the film actually needs (the pinhole's full image circle
    is larger and fades at its edge)."""
    apex = (PH_X, PH_INBOARD, PH_H)
    corners = [(FP_X_L, 0), (FP_X_R, 0), (FP_X_R, FP_H), (FP_X_L, FP_H)]
    r = max(math.hypot(x - PH_X, z - PH_H) for x, z in corners)
    return apex, (PH_X, FP_Y, PH_H), r


def image_cone(n=96, dash=120, r=5):
    """Dashed ORANGE wireframe cone (Film Plane scene only) — the image circle on the film plane + 4 generator lines
    from the pinhole — drawn as thin tubes so its color always reads (edge colors depend on the viewer's style) and it
    stands apart from the black dashed optical pyramid. Its own "Image Cone" tag."""
    apex, (cx, cy, cz), rad = image_cone_geom()
    pts = [(cx + rad * math.cos(2 * math.pi * i / n), cy, cz + rad * math.sin(2 * math.pi * i / n)) for i in range(n)]
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(0, n, 2)]            # every other arc chord = a dash
    for q in pts[::n // 4]:                                                  # 4 generators, dashed
        L = math.dist(apex, q)
        k = max(1, int(L // (2 * dash)))
        for m in range(k):
            t0, t1 = (2 * m) * dash / L, min(1.0, (2 * m + 1) * dash / L)
            segs.append((tuple(a + (b - a) * t0 for a, b in zip(apex, q)), tuple(a + (b - a) * t1 for a, b in zip(apex, q))))
    return "\n".join(ruby_pipe("IMAGE CIRCLE cone", a, b, r, color="#E07A10") for a, b in segs)


def scene_labels(scene_groups):
    """{scene: ruby} — each grouped scene's own callouts, on its OWN tag so a scene names only what it shows. Reuses
    each sub-model's label list (part- and point-anchored callouts land on the same geometry here; a sub-model's
    instance-anchored callout whose instance doesn't exist in the overview is skipped by its own guard)."""
    import generate_electrical_model as em
    import generate_pinhole_water_panel as pw
    import generate_ibc_model as ibc
    import generate_spraybar_model as sb
    import generate_lighttrap_model as lt
    import generate_walkway_model as wk
    import generate_film_plane_mechanism_model as fp

    def pts(rows):
        return '\n'.join(f'anc = Geom::Point3d.new({mm(x)}, {mm(y)}, {mm(z)})\n'
                         f'txt = entities.add_text("{t}", anc, Geom::Vector3d.new({leader_vec(dx, dy, dz)}))\n'
                         f'txt.layer = model.layers["Labels"] rescue nil' for x, y, z, t, dx, dy, dz in rows)
    _, cone_c, cone_r = image_cone_geom()
    vent = [r for r in OVERVIEW_POINT_LABELS if r[3].startswith(("FAN A", "FAN B", "EVAP COOLER", "CCT-E INVERTER"))]
    src = {
        "Film Plane & Pinhole": [fp.labels(), ruby_component_label(*OVERVIEW_LABELS[0]), pts(OVERVIEW_POINT_LABELS[:1]),
                                 pts([(cone_c[0], cone_c[1], cone_c[2] + cone_r, f"IMAGE CIRCLE (cone) — Ø{2 * cone_r:.0f}mm\\ncircumscribes the film; the pinhole's full\\nimage circle is larger + fades at its edge", 0, -300, 350)])],
        "Water Systems": [pw.labels_ruby(), ibc.ibc_labels(), sb.spraybar_labels()],
        "Electrical Systems": [em.elec_labels()],
        "Hinge Panel & Drum": [lt.lighttrap_labels()],
        "Ventilation": [pts(vent)],
        "Walkways": [wk.walkway_labels()],
    }
    assert set(src) == {n for n, _ in scene_groups}, "every grouped scene names its components"

    def keep(block):   # drop the callouts that anchor on geometry only their own sub-model has
        return not any(f'"{t}' in block for t in SCENE_LABEL_SKIP)

    def blocks(rb):    # one callout = one block: an anchor line … its add_text / layer lines
        out, cur = [], []
        for ln in rb.split('\n'):
            if ln.startswith(("anc = ", "_g = nil", "inst = ")) and cur:
                out.append('\n'.join(cur)); cur = []
            cur.append(ln)
        return out + (['\n'.join(cur)] if cur else [])
    return {n: '\n'.join(b for b in blocks('\n'.join(src[n])) if keep(b))
            .replace('model.layers["Labels"]', f'model.layers["{scene_label_tag(n)}"]') for n in src}


def overview_labels():
    """Ruby that adds an in-model text callout (with leader) for each major system
    component, on the 'Labels' tag. Component labels anchor at the instance's bounds
    top-centre (tracking the geometry), snapped by a downward raytest onto the
    component's own first surface below it, so the tip never floats in empty space. Point
    labels anchor at an explicit coordinate (for parts with no single representative
    instance, e.g. paired/perimeter members where even the snap has nothing at centre).
    The leader (Δx,Δy,Δz) fans the text out above/clear of the model."""
    rows = []
    for name, text, dx, dy, dz in OVERVIEW_LABELS:
        rows.append(ruby_component_label(name, text, dx, dy, dz))
    for x, y, z, text, dx, dy, dz in OVERVIEW_POINT_LABELS:
        rows.append(
            f'anc = Geom::Point3d.new({mm(x)}, {mm(y)}, {mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


# In-model copyright + license credit — matches the 2D drawing/title-block footer and
# the SPDX header. © 2026 Alvin Richards, GNU AGPLv3.






# Near-identical colors collapsed onto ONE representative each (tight greys/near-blacks at Δ≤6, plus a
# few same-hue grey/blue/yellow pairs at Δ≤10 — all imperceptible) so they SHARE a material.  Holds the
# overview's unique-material count near ~87 (from 100), well under Sketchfab's upload ceiling.




# Neutral that muted "context" colors blend toward — a light blue-grey matching the
# GhostEquip ghost so faded context reads as a quiet wash, not a saturated volume.





# Web viewers (e.g. Sketchfab) cap material count at ~100. Dozens of elements
# share a color, so materials are keyed by color+alpha and reused — the first
# group to use a given color+alpha names the shared material. This collapses
# ~130 per-element materials down to the number of distinct color+alpha combos.




# Build-time MUTE CONTEXT.  Every drawing helper below takes `mute`/`alpha` that DEFAULT to `None`
# and resolve against the current muted() context (below) — so wrapping a builder in
# `with muted(MUTE_DESAT, MUTE_ALPHA): ...` builds all its geometry desaturated + translucent AT
# SOURCE (color run through mute_hex(color, mute)).  Outside a context the defaults are 0.0 / opaque,
# byte-identical to before.  This replaces the old post-build "mute_groups" re-coloring pass +
# MUTE_TAGS allow-list that generate_pinhole_water_panel.py used to maintain.






















# ── Container shell ──────────────────────────────────────────────────────────

def container_shell(floor=True, walls=True):
    """Container as 4 panels — floor + 3 walls (NO ceiling: removed for clear top-down
    orbiting; also no cargo-door end wall — that's the hinged light-trap panel).

    Off-white shell so the systems and their placement read clearly against it.
    """
    w = C_SHELL
    parts = []

    if floor:
        parts.append(ruby_box("Container Floor",
                              0, 0, -WALL_T,
                              C_LEN, C_WID, WALL_T,
                              color=w, both_sides=True))
    if not walls:
        return '\n'.join(parts)

    # (Container ceiling intentionally omitted — cleaner top-down orbiting without it.)

    # Three shell walls — translucent so the systems read
    # through them from any side.
    parts.append(ruby_box("Pinhole Wall (Yd=0)",
                          0, -WALL_T, 0,
                          C_LEN, WALL_T, C_HGT,
                          color=w, alpha=0.2, both_sides=True))
    import generate_electrical_model as em
    parts.append(em.near_top_rail())

    # (Film Plane Wall (Yd=max) — the wall OPPOSITE the pinhole — lives in its own component/tag
    #  (far_wall / "Shell Far") so a scene can hide it; the overview camera sits on the far-wall side
    #  looking in, so it otherwise occludes whatever is on the pinhole wall, e.g. the electrical panel.)

    parts.append(ruby_box("Far End Wall (IBC end)",
                          C_LEN, 0, 0,
                          WALL_T, C_WID, C_HGT,
                          color=w, alpha=0.2, both_sides=True))

    return '\n'.join(parts)


def far_wall():
    """The container wall OPPOSITE the pinhole (Film Plane Wall, Yd=max), on its own 'Shell Far' tag
    so the Electrical scene can hide it — the overview camera looks in from the far-wall side, so this
    wall sits between the camera and the pinhole-wall-mounted electrical panel."""
    return ruby_box("Film Plane Wall (Yd=max)",
                    0, C_WID, 0, C_LEN, WALL_T, C_HGT,
                    color=C_SHELL, alpha=0.2, both_sides=True)


# ── Processing tray ──────────────────────────────────────────────────────────



# ── Walkways ─────────────────────────────────────────────────────────────────

# ── Right walkway — CANTILEVER-RECTANGLE support (rev12; replaces the ceiling hangers) ──
# The right-walkway geometry constants (RWK_*) were PROMOTED to tbs_constants.py (Phase 1,
# 2026-08-18) and are imported above — so the 2D fab drawings dimension the right walkway from
# the SAME source as this builder (no more hardcoded ARM_X / edge literals in the diagram).
# A closed rectangle (2 long beams + 2 end beams) under the deck, supported at mid-span by 2
# CENTER cantilever arms off the IBC corridor uprights; LEFT corners on wall cleats, RIGHT corners
# on a COMBINED plate shared with the bottom film rail.  The builder below reads the RWK_* imports.




# ── Pinhole assembly ─────────────────────────────────────────────────────────

def pinhole_assembly():
    """Pinhole disc holder on the wall's INTERIOR face: a Ø240 steel wall-frame adapter welded to the
    interior crests, the Ø180 disc-holder plate bolted to it (4× M6 @ Ø150), the retaining ring on the
    plate's camera face, and a true-size pinhole marker at the shim (PH_INBOARD)."""
    parts = []
    adapt_in = PDH_ADAPT_T                     # adapter interior face — the plate seats here
    plate_in = adapt_in + PDH_PLATE_T          # plate camera face — the ring clamps here
    parts.append(ruby_cylinder("Wall-frame adapter (welded)", PH_X, 0, PH_H,
                               PDH_ADAPT_OD / 2, PDH_ADAPT_T, axis="y", color=C_STEEL))
    parts.append(ruby_cylinder("Pinhole disc-holder plate", PH_X, adapt_in, PH_H,
                               PDH_PLATE_OD / 2, PDH_PLATE_T, axis="y", color=C_ALUM))
    # plate → adapter O-ring, compressed into the plate's face groove (held just clear of both faces)
    parts.append(ruby_annulus("Plate O-ring (170 × 2.5 NBR)", PH_X, adapt_in + 0.05, PH_H,
                              (PDH_SEAL_D + PDH_SEAL_GROOVE_W) / 2, (PDH_SEAL_D - PDH_SEAL_GROOVE_W) / 2,
                              PDH_SEAL_GROOVE_DEP - 0.1, axis="y", color="#141414", n=96))
    parts.append(ruby_cylinder("Disc-holder retaining ring", PH_X, plate_in, PH_H,
                               PDH_RING_OD / 2, PDH_RING_T, axis="y", color=C_STEEL))
    a = PH_D
    parts.append(ruby_box(f"Pinhole Aperture (Ø{PH_D})",
                          PH_X - a / 2, PH_INBOARD, PH_H - a / 2,
                          a, 1, a,
                          color=C_PINHOLE))
    # 4× M6×PDH_MOUNT_BOLT_L pan-head screws (zinc), driven from the camera side through a flat washer and the
    # plate into the tapped adapter; the tip stops short of the wall face (PDH_MOUNT_ENGAGE of thread).
    head_y = plate_in + PDH_MOUNT_WASHER_T             # underside of the head
    for i in range(PDH_MOUNT_N):
        a = math.radians(45 + i * 360.0 / PDH_MOUNT_N)
        bx = PH_X + (PDH_MOUNT_BC / 2) * math.cos(a)
        bz = PH_H + (PDH_MOUNT_BC / 2) * math.sin(a)
        nm = f"M6×{PDH_MOUNT_BOLT_L} mount bolt {i+1}"
        parts.append(ruby_bolt(nm, bx, head_y - PDH_MOUNT_BOLT_L, bz, PDH_MOUNT_BOLT_L, radius=3,
                               axis="y", color="#3B3B42", head=None, nut=None))
        parts.append(ruby_cylinder(f"{nm} head", bx, head_y, bz, PDH_MOUNT_HEAD_D / 2, PDH_MOUNT_HEAD_H,
                                   axis="y", color="#3B3B42"))
        parts.append(ruby_annulus(f"{nm} washer", bx, plate_in + 0.05, bz, PDH_MOUNT_WASHER_OD / 2, 3.2,
                                  PDH_MOUNT_WASHER_T - 0.1, axis="y", color="#B8BCC2", n=24))

    return '\n'.join(parts)


# ── Optical cone ─────────────────────────────────────────────────────────────

def optical_cone():
    """Ghosted projection cone: pinhole apex → full film-plane rectangle.

    The rectangular pyramid from the pinhole (Yd=PH_INBOARD) expanding to the film plane
    (Yd=FP_Y) shows the light cone filling the container interior. Kept very
    faint — it is guidance geometry, not a hard system.
    """
    apex = (PH_X, PH_INBOARD, PH_H)
    base = [(FP_X_L, FP_Y, 0), (FP_X_R, FP_Y, 0),
            (FP_X_R, FP_Y, FP_H), (FP_X_L, FP_Y, FP_H)]
    return ruby_cone_wire("Optical Cone", apex, base, "Optical Cone")


# ── Cargo-door panel + swing pivot (rev10 — supersedes the ceiling-rail slide) ─



# ── Spray bar (processing-tray wash gantry) ──────────────────────────────────

# spray_bar() moved to generate_spraybar_model.py (sb.spray_bar()) — the single owner; overview,
# water, and construction all draw it via sb.spray_bar() (was duplicated here + in pw).


# ── Plumbing panel (pumps · filters · accumulator) ──────────────────────────
#
# RESOLVED (2026-07-01): overview + ibc-stack were rewired in generate_ruby() to reuse
# the CURRENT water builders — cp.frame/tote_restraint/rear_panel/equipment/plumbing/
# drains_ports + pw.kit/other_equipment/tap01_supply (the water.skp source) — so they
# now render the split Corridor / Pinhole-Wall panel design and stay in sync with
# water.skp.  The OLD pre-corridor-refactor builders (equipment_panel / water_hookups /
# spray_bar_plumbing / water_plumbing) + the legacy FSKID_X/F1_Z/F2_Z/F3_Z corridor-filter
# constants were DELETED 2026-07-05.  ibc_rack() (old single-portal frame, X4734) was RELOCATED
# 2026-08-17 out of this live module into its sole consumer, the ARCHIVED right-cantilever study
# (src/models/archive/generate_right_cantilever_study.py), so the live module can't accidentally
# re-wire it — the live models use the deep-box cp.frame() (X4654).


# ── IBC stack (4× totes, 2×2) + support rack ─────────────────────────────────

# ibc_stack() moved to generate_ibc_model.py (its owner); overview draws it via ib.ibc_stack().


# ── Film plane mechanism ─────────────────────────────────────────────────────





# ── Light-trap drum (revolving entry) ────────────────────────────────────────










# ── Solar array (ground tilt frame, exterior) ────────────────────────────────





# ── Electrical (panel + battery, pinhole wall) ───────────────────────────────

def electrical():
    """EP + battery bank + external power panel. DELEGATES to the electrical model's builders
    (generate_electrical_model.power_core / battery / external_panel) so the overview's EP is IDENTICAL
    to electrical.skp by construction — no more hand-maintained duplicate that drifts (the skinny-column
    reorg made two copies untenable). em.ep_interior() is the one EP list shared with construction step 4.2; the Cct-E
    inverter + its branch ride on the Electrical tag (the Electrical Systems scene hides the Evap Cooler tag)."""
    import generate_electrical_model as em
    return '\n'.join([em.ep_interior(external_links=False), em.external_panel()])


def ep_external_wiring():
    """The two EP circuits that run OUT to the external panel — green PV feed (-> array/MPPT) and
    grey E-stop link (interior -> exterior). A SEPARATE component on the 'EP Ext Wiring' tag so the
    Ventilation scene can hide them and show only the evap-cooler (Cct E) circuit at the panel."""
    import generate_electrical_model as em
    return em.power_core(links_only=True)


# ── Chemistry prep shelf (ceiling-hung) ──────────────────────────────────────

def shelf():
    """Chemistry prep shelf — WALL-HINGED FOLD-DOWN, shown DEPLOYED (ply-primary redesign 2026-09-07).

    An 18mm plywood board (600×225mm) hinged on the pinhole wall (Yd0) at work height
    Z=SHELF_H, in the widened walkway LEFT of the batteries. PLY-PRIMARY: no steel frame;
    a bolt-on piano hinge along the back edge (into ply tee-nuts) + 2 SS chain stays from
    wall eye bolts above the hinge down to eye bolts at the front corners hold it level in
    tension. It folds UP flat against the wall for transport (top Z=SHELF_STOW_TOP_Z);
    only deployed while mixing (film plane parked), so it never meets the film-plane swing.
    """
    parts = []
    z0 = SHELF_H - SHELF_T
    parts.append(ruby_box("Chem Shelf (board, deployed)",
                          SHELF_X_L, SHELF_YD_NEAR, z0,
                          SHELF_W, SHELF_DEPTH, SHELF_T, color=C_SHELF))
    # spill lip — 4 edges: front + back run the full width (the back one butts the hinge leaf), the ends between them
    lt, back = SHELF_LIP_T, SHELF_YD_NEAR + SHELF_HINGE_LEAF
    for nm, yd in (("front", SHELF_YD_FAR - lt), ("back", back)):
        parts.append(ruby_box(f"Chem Shelf lip ({nm})",
                              SHELF_X_L, yd, SHELF_H, SHELF_W, lt, SHELF_LIP_H, color=C_SHELF))
    for ex in (SHELF_X_L, SHELF_X_R - lt):
        parts.append(ruby_box("Chem Shelf lip (end)",
                              ex, back + lt, SHELF_H, lt, SHELF_YD_FAR - lt - back - lt, SHELF_LIP_H, color=C_SHELF))
    # piano hinge along the back edge on the pinhole wall
    parts.append(ruby_cylinder("Chem Shelf piano hinge",                    # knuckle on the board's top back corner; wall leaf hangs down
                               SHELF_X_L, SHELF_YD_NEAR + 6, SHELF_H + 6, 6, SHELF_W,
                               color=C_STEEL, axis="x"))
    # two SS chain stays — wall eye bolt (above the hinge) down to a front-corner eye bolt (tension)
    stay_z = SHELF_H + SHELF_STAY_RISE
    for sx in (SHELF_X_L + 30, SHELF_X_R - 30):
        parts.append(ruby_pipe("Chem Shelf chain stay (SS)",
                               (sx, SHELF_YD_NEAR, stay_z), (sx, SHELF_YD_FAR - 10, SHELF_H),
                               2.5, color=C_STEEL))
        parts.append(ruby_box("Chem Shelf chain wall anchor (M8 eye bolt)",
                              sx - 10, SHELF_YD_NEAR, stay_z - 10, 20, 8, 20, color=C_STEEL))
    return '\n'.join(parts)


# ── Light sealing (EPDM perimeter seal + hinges) ─────────────────────────────

def light_seal():
    """EPDM perimeter light seal + hinges for the cargo-door light-trap panel.

    The hinged panel (cargo-door end, X≈0, with the revolving drum in its
    center) light-seals against the container opening. The EPDM gasket runs as
    a frame around the opening perimeter on the panel's EXTERIOR face,
    SANDWICHED against the fixed door frame (interface 1 — hinge panel → frame,
    compressed by the cam latches); matches the light-trap model. (rev10: the
    panel pivots on the Ø89 post — no left-edge barrel hinges.)
    """
    parts = []
    gw, gt = HP_EPDM_W, HP_EPDM_GAP    # gasket face width, closed thickness in X
    x0 = -gt                           # panel EXTERIOR face, gasket X=-gt..0,
                                       # sandwiched against the door frame
    z_bot, z_top = PANEL_FLOOR_GAP, PANEL_Z_TOP   # panel bottom … panel top
    y0, y1 = DOOR_FRAME_YD0, DOOR_FRAME_YD1       # the strips lie on the stiles + header plate: outer edge = the frame's

    # Perimeter gasket frame — 4 strips around the opening (YZ plane at X≈0,
    # panel exterior face).
    parts.append(ruby_box("EPDM Seal Bottom",
                          x0, y0, z_bot, gt, y1 - y0, gw, color=C_GASKT))
    parts.append(ruby_box("EPDM Seal Top",
                          x0, y0, z_top - gw, gt, y1 - y0, gw, color=C_GASKT))
    parts.append(ruby_box("EPDM Seal Left",
                          x0, y0, z_bot, gt, gw, z_top - z_bot, color=C_GASKT))
    parts.append(ruby_box("EPDM Seal Right",
                          x0, y1 - gw, z_bot, gt, gw, z_top - z_bot,
                          color=C_GASKT))

    # (rev10: the left-edge barrel hinges + swing-support caster are retired — the panel
    # now pivots on the Ø89 post at the far-left upright, see panel_pivot(). Only the
    # cam-latch-compressed EPDM perimeter seal remains here.)

    return '\n'.join(parts)


# ── Lighting & wiring (trunking, LEDs, safelights, switches, conduit) ─────────

def lighting_wiring():
    """Ceiling cable trunking + white LED strips (Cct F) + red safelight strips
    (Cct D) + pull-cord switches + conduit drops.

    Trunking runs the pinhole-wall ceiling line (Yd≈0, outside the optical
    cone); white strips run parallel to the two cargo-door-side safelights +
    over the plumbing panel; safelights span the width; pull switches hang from
    the pinhole wall near the EP.
    """
    parts = []

    # Cable trunking — 40×25 PVC ceiling channel. OWNED by the electrical model (em.cable_trunking),
    # which fits it to the circuit range (no dead-end stub past the last drop); call it so the trunk
    # can't diverge between overview + electrical (was a full-length copy here).
    import generate_electrical_model as em
    parts.append(em.cable_trunking())

    # White LED strips (Cct F) + red safelight strips (Cct D) + the two ceiling pull-cord switches.
    # SINGLE OWNER — em.light_fixtures() (from the shared LED_PANELS/SAFE_XS/PULL_SW_* data), so the
    # fixtures can't drift between overview + electrical.
    parts.append(em.light_fixtures())

    # Colour-coded branch circuits — OWNED by the electrical model (em's per-circuit routing), so the
    # overview matches electrical.skp instead of re-drawing grey conduits. Each circuit leaves the TOP of
    # its own coloured fuse's output screw and routes to its load. D (safelight) + F (white LED) are the ceiling-lighting
    # circuits; A/B (fans) are on the Fan-Wiring tag, C (pumps) via the master switch + pw.panel_power,
    # E (cooler/inverter) on the Electrical tag.
    parts.append(em._multi_run("F", em.LED_ENDS))      # 4× white LED
    parts.append(em._multi_run("D", em.SAFE_ENDS))     # 3× safelight
    # Cct C: connect fuse C DOWN to the master switch (the switched feed onward to the pumps is drawn by
    # pw.panel_power), so fuse C isn't left unconnected. SINGLE OWNER — shared with the electrical model.
    parts.append(em.cct_c_feed())
    parts.append(em.circuit_returns())   # − returns + bus links onto the 5026 (SINGLE OWNER — shared with the electrical model)

    return '\n'.join(parts)


def fan_wiring(which="both", a_to_ep=False):
    """Power conduits to the two ventilation fans — Cct-A rigid run to Fan A (exhaust, far end)
    and Cct-B rigid run + wall box + flexible jumper to Fan B (intake, near end). On its OWN tag
    so the Ventilation scene shows the fan cables without the rest of the Lighting & Wiring.
    `which`: "both" (default), "A", or "B" — the construction model installs Fan A's conduit early
    (with Fan A, before the far IBC column) and Fan B's later. The shared EP feeds are drawn only
    for "both" (they connect back to the EP, installed in the electrical phase).
    a_to_ep=True (construction Phase 1, which="A"): also run Cct-A along the pinhole-wall ceiling
    trunk and DOWN to the EP drop point, so it's pre-run and waiting for the Phase-4 EP."""
    parts = []
    cz = C_HGT
    # Conduits to the ventilation fans (orthogonal runs off the ceiling trunking,
    # per skill_plumbing_drawing — ruby_pipe_run with elbows, right-angle entry).
    import generate_electrical_model as em           # em owns the ceiling trunk lanes + the wall-drop step under the top side rail
    fcr = 7                                          # conduit radius (Ø14)
    czr, wdz = em.TRUNK_Z, em.WALL_DROP_Z - 2 * fcr  # run height in the ceiling trunk · wall drops step back under the rail here (the Ø14's bends clear it)
    tya = tyb = (em.CEIL_TRUNK_YD0 + em.CEIL_TRUNK_YD1) / 2   # the Ø14 stand-in conduits run down the trunk's middle (clear of the rail face)
    # → Fan A (exhaust, Cct A): fixed on the far/sealed end wall (now far-Yd side,
    #   rev9/B2 swap), high near the ceiling. Tap the trunking, cross in Yd over the
    #   IBC stack (no moving parts at the sealed end), drop onto the fan-frame top
    #   (perpendicular entry). Rigid all the way — Fan A doesn't move.
    fa_x = (C_LEN - DUCT_DEPTH) + FAN_BODY_D / 2     # fan-body center X (5618)
    fa_top = FAN_A_H + DUCT_HEIGHT / 2               # fan-housing top Z (2300)
    if which == "A":   # construction phase draws the grey load-side conduit; the overview ("both") uses em._run("A")
        parts.append(ruby_pipe_run("Conduit to Fan A (exhaust, Cct A)",
                                   [(fa_x, tya, czr),
                                    (fa_x, FAN_A_YD, czr),
                                    (fa_x, FAN_A_YD, fa_top)],
                                   fcr, color=C_TRUNK))
    if which == "A" and a_to_ep:
        # Pre-run Cct-A along the pinhole-wall ceiling trunk from the Fan A tap to the EP column,
        # then DOWN the pinhole wall to the EP drop point (the EP itself lands in Phase 4).
        ep_x, ep_yd = em.LOOP_X + 20, fcr + 4          # just +X of the pull-switch loop's wall rise (it runs −X under the rail from there)
        parts.append(ruby_pipe_run("Fan A feed (Fan A tap -> pinhole-wall trunk to EP, Cct A)",
                                   [(fa_x, tya, czr), (ep_x, tya, czr)], fcr, color=C_TRUNK))
        parts.append(ruby_pipe_run("Fan A EP drop (down the pinhole wall to the EP, Cct A)",
                                   [(ep_x, tya, czr), (ep_x, tya, wdz), (ep_x, ep_yd, wdz), (ep_x, ep_yd, EP_H_HI)], fcr, color=C_TRUNK))   # out of the trunk bottom, back under the rail, down the wall
    # → Fan B (intake, Cct B): in the NEAR corner by the pinhole wall (rev9/B2 swap).
    #   The rigid conduit taps the ceiling trunking and DROPS STRAIGHT DOWN THE PINHOLE
    #   WALL (Yd≈18) at X≈300 (near the door end, by Fan B) to a wall-mounted electrical
    #   box at the fan's height (FAN_B_H). Cct B terminates in that box — on the FIXED
    #   wall, clear of the swing arc. A short FLEXIBLE CONNECTOR jumps from the box to
    #   Fan B on the swing panel (electrical-report §Circuit B, Deutsch DT — NOT
    #   modeled); it is UNPLUGGED before the panel swings ~56° for transport, so no
    #   wiring crosses the moving joint.
    fb_drop_x = em._FANB_BOX_X                        # 420 — box X, shifted to clear the film-plane beams (em is the single source)
    fb_wall_yd = fcr + 4                             # conduit hugs the pinhole wall
    fb_box_z = FAN_B_H                               # wall electrical box at the fan's height
    if which in ("both", "B"):
        if which == "B":   # construction: the rigid Cct-B conduit to the wall box (overview uses em._run("B"))
            parts.append(ruby_pipe_run("Conduit to Fan B (intake, Cct B)",
                                       [(fb_drop_x, tyb, czr), (fb_drop_x, tyb, wdz),
                                        (fb_drop_x, fb_wall_yd, wdz),
                                        (fb_drop_x, fb_wall_yd, fb_box_z + 45)],
                                       fcr, color=C_TRUNK))
        import generate_lighttrap_model as lt
        parts.append(lt.fan_b_box())   # OWNED by lighttrap (the cargo-door end)
        # The short FLEXIBLE CONNECTOR from the fixed wall box out to Fan B on the swing panel —
        # a SOFT coil cord (the jumper unplugged before the panel swings). SINGLE-SOURCED from em
        # (the Cct-B owner): was a drifting copy here (overview at 420, em at 300 → disconnected).
        parts.append(em.fan_b_flex())

    if which == "both":
        # Overview: the full colour-coded Cct-A / Cct-B circuits from their fuses to the fans —
        # OWNED by the electrical model (em's per-circuit routing), matching electrical.skp.
        parts.append(em._run("A", em.LOADS["A"]))   # fuse A -> ceiling trunk -> Fan A (end wall)
        parts.append(em._run("B", em.LOADS["B"]))   # fuse B -> ceiling trunk -> Fan B wall box
    return '\n'.join(parts)


# ── Evaporative cooler + vent duct (exterior) ────────────────────────────────

def evap_cooler():
    """External evaporative cooler + supply duct through the pinhole wall.

    The cooler sits on the exterior of the pinhole wall; a Ø200 duct passes
    through the wall penetration (X=1000, Z=1900) into the container.
    """
    parts = []
    ext = -WALL_T
    cw, cd, ch = EVAP_W, EVAP_D, EVAP_H          # 508 × 254 × 711 (Hessaire MC18M)
    # Cct-E chain — all SINGLE-SOURCED from the electrical model (em), so the overview can't drift
    # from electrical.skp. (It HAD drifted: the overview's copy ran the AC line + cooler cord to a
    # stale GFCI height 0.325·PWR_PANEL_H vs em's _OUTLET_VF, so they didn't reach the real outlet.)
    import generate_electrical_model as em
    parts.append(em.cooler())      # cooler body + Cct-E cooler cord (panel GFCI -> cooler)

    parts.append(em.cooler_inlet())   # light-trap baffle box + push-in coupling + flex duct (owned by em, like the fans)

    return '\n'.join(parts)


# ── Water / waste hookups (IBC-end wall, exterior) ───────────────────────────


# ── Ventilation fans (cargo-door end wall) ───────────────────────────────────





# ── Spray-bar plumbing (Blue supply + BV-05 + TAP-01) ────────────────────────


# ── Water / waste plumbing network ───────────────────────────────────────────







# ── Orthogonal pipe routing with swept-torus elbow fittings ──────────────────











# ── Assemble full Ruby script ────────────────────────────────────────────────

def generate_ruby():
    """Build the complete Ruby script for the Overview model."""
    # Reuse the CURRENT water-system builders (water.skp source) so overview stays in
    # sync with the corridor + pinhole-wall panel design (late import — cp/pw import ov).
    import generate_corridor_water_panel as cp
    import generate_pinhole_water_panel as pw
    import generate_ibc_model as ib                 # owns ibc_stack() (Phase 1)
    import generate_spraybar_model as sb            # owns spray_bar() (Phase 1)
    import generate_walkway_model as wm             # owns walkways/cantilever/combined-plates (Phase 1)
    import generate_film_plane_mechanism_model as fp  # owns film_plane_mechanism/saddles (Phase 1)
    import generate_lighttrap_model as lt           # owns panel_pivot() (Phase 1)
    import generate_electrical_model as em          # owns fans()/fan_duct() (Phase 1)
    comps = [
        component("Container Shell", "Shell", container_shell(floor=False)),
        component("Container Floor", "Shell Floor", container_shell(walls=False)),
        component("Container Far Wall", "Shell Far", far_wall()),
        component("Walkways", "Walkways", wm.walkways()),
        component("Processing Tray", "Processing Tray", pw.processing_tray()),
        component("Pinhole Assembly", "Pinhole", pinhole_assembly()),
        component("Optical Cone", "Optical Cone", optical_cone()),
        component("Image Cone", "Image Cone", image_cone()),
        component("Film Plane Mechanism", "Film Plane", fp.film_plane_mechanism()),
        component("FP Combined Corner Plates", "Combined Plate", wm.fp_combined_corner_plates()),
        component("Panel & Pivot Axle", "Pivot Axle", lt.panel_pivot()),
        component("Spray Bar", "Spray Bar", sb.spray_bar()),
        component("Corridor Frame (deep box)", "IBC Rack", cp.frame()),
        component("IBC Tote Restraint", "IBC Rack", cp.tote_restraint()),
        component("Corridor Rear Panel", "Plumbing Panel", cp.rear_panel()),
        component("Corridor Equipment", "Plumbing Panel", cp.equipment(sump_on_skid=True)),
        component("Wall backing (ply)", "Plumbing Panel", pw.backing() + "\n" + pw.solar_rest_rails()),
        component("Pinhole-Wall Kit", "Plumbing Panel", pw.kit(p02_on_corridor=True)),
        component("Skid row (P-04 · SV-02 · DV-02)", "Plumbing Panel", pw.skid_row()),
        component("Skid plumbing", "Plumbing Panel", pw.skid_plumbing()),
        component("IBC Stack", "IBC Stack", ib.ibc_stack()),
        component("Light-Trap Cage", "Light Trap", lt.drum_frame()),
        component("Light-Trap Drum", "Light Trap", lt.drum()),
        component("Light-Trap Bay", "Light Trap", lt.light_trap_bay()),
        component("Electrical", "Electrical", electrical()),
        component("EP External Wiring (PV + E-stop)", "EP Ext Wiring", ep_external_wiring()),
        component("Corridor Pump Wiring (Cct C)", "Lighting", pw.panel_power(include_switch=False)),
        component("Solar Array", "Solar Array", em.solar_array()),
        component("Chemistry Shelf", "Shelf", shelf()),
        component("Light-Trap Door Frame", "Light Seal", lt.door_frame()),
        component("Light Seal & Hinges", "Light Seal", light_seal()),
        component("Lighting & Wiring", "Lighting", lighting_wiring()),
        component("Fan Wiring", "Fan Wiring", fan_wiring()),
        component("Evap Cooler & Duct", "Evap Cooler", evap_cooler()),
        component("Corridor Drains + X-ports", "Water Hookups", cp.drains_ports(sump_on_skid=True)),
        component("Fans A & B", "Fans", em.fans()),
        component("TAP-01 + Spray Supply", "Spray Bar", pw.tap01_supply()),
        component("Corridor Plumbing", "Water Plumbing", cp.plumbing(sump_on_skid=True)),
        component("Ribbon Support Cross-beams", "Water Plumbing", cp.ribbon_supports()),
    ]
    body = '\n'.join(comps)

    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)

    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    # Grouped scenes — related subsystems together (Shell shown as context).
    scene_groups = [
        ("Film Plane & Pinhole", ["Pinhole", "Optical Cone", "Image Cone", "Film Plane", "Combined Plate"]),
        ("Water Systems", ["Processing Tray", "Spray Bar", "Plumbing Panel",
                           "IBC Stack", "IBC Rack", "Shelf", "Water Hookups",
                           "Water Plumbing"]),
        ("Electrical Systems", ["Electrical", "Lighting", "Solar Array", "Fan Wiring", "EP Ext Wiring"]),
        ("Hinge Panel & Drum", ["Light Trap", "Light Seal", "Pivot Axle"]),
        ("Ventilation", ["Evap Cooler", "Fans", "Electrical", "Fan Wiring"]),
        ("Walkways", ["Walkways", "Combined Plate"]),
    ]
    scene_groups_ruby = '[' + ', '.join(
        '["%s", [%s]]' % (n, ', '.join(f'"{t}"' for t in tags + [scene_label_tag(n)]))
        for n, tags in scene_groups) + ']'
    label_tags = [scene_label_tag(n) for n, _ in scene_groups]
    scene_label_ruby = '\n'.join(scene_labels(scene_groups).values())
    tags_ruby += '\n' + '\n'.join(f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in label_tags)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS + label_tags) + ']'
    hide_scene_labels = ' '.join(f'model.layers["{t}"].visible = false if model.layers["{t}"];' for t in label_tags)

    sf_meta = sketchfab_meta_ruby(
        "TBS-001 Overview",
        "A fully operational pinhole camera built inside a standard 20-foot ISO shipping "
        "container. It makes photographs — real, large-format photographs — on contact-scale "
        "cyanotype prints measuring approximately 15 feet wide by 8 feet tall. It is transportable, "
        "deployable in remote locations, and self-sufficient for water and processing. It is not an "
        "installation that resembles a camera. It is a camera.",
        model_uid("overview"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Overview", true)
entities = model.active_entities

# Display in millimeters (LengthUnit 2 = mm, LengthFormat 0 = decimal).
# SketchUp stores geometry in inches internally; this only sets the UI readout.
opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# ── Idempotent rebuild: erase ALL prior instances (incl. any 'Sree' scale figure —
# the person is no longer kept), then purge unused definitions so names don't collide.
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
# ── Tags (layers) ──
{tags_ruby}

# Dashed line style for the optical cone wireframe (guidance, not a solid).
begin
  ds = model.line_styles["Dash"] || model.line_styles["Dot"]
  model.layers["Optical Cone"].line_style = ds if ds
  model.layers["Image Cone"].line_style = ds if ds
rescue StandardError
end

# ── Subsystems (each a component on its tag) ──
{body}

# rev11: the brace cage is retired (rail ends now sit on wall-seat saddles), so the old
# "FP Brace Vert L (film)" duplicate-strike for the Ø89 swing pivot post is no longer needed.

# ── Major-component callouts (Labels tag — shown only in the "Labeled" scene) ──
{overview_labels()}

# ── Per-scene callouts: each grouped scene labels the components it shows (its own tag) ──
{scene_label_ruby}

{license_note()}

model.definitions.purge_unused
model.materials.purge_unused

# ── Remove stale tags from earlier generator versions ──
keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── Scenes ──
# One camera for EVERY scene (incl. Labeled) — switching scenes only toggles visibility, never the viewpoint.
# Framed on the CONTAINER, not model.bounds (the exterior array + far callouts made the bounds ~3× the box).
model.layers.each {{ |l| l.visible = true }}
ctr = Geom::Point3d.new({mm(C_LEN / 2)}, {mm(C_WID / 2)}, {mm(C_HGT / 2)})
dir = Geom::Vector3d.new(-0.72, 0.7, 0.5); dir.normalize!   # eye on the FAR-WALL side, looking INTO the container
eye = ctr.offset(dir, {mm(1.55 * math.hypot(C_LEN, C_WID, C_HGT))})
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)

# Overview — everything visible, every label tag OFF; listed first.
model.layers["Labels"].visible = false if model.layers["Labels"]
{hide_scene_labels}
model.layers["Image Cone"].visible = false   # the image cone shows in the Film Plane scene only
ovp = model.pages.add("Overview"); ovp.use_camera = true

# Grouped scenes — just the group's subsystems: no container walls or floor (Overview + Labeled show the box).
{scene_groups_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  page = model.pages.add(name)
  page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}
{hide_scene_labels}

# Labeled — Overview view + callouts on the major system components, listed LAST.
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.layers["Labels"].visible = true if model.layers["Labels"]
model.layers["Image Cone"].visible = false
olp = model.pages.add("Labeled"); olp.use_camera = true
model.layers["Labels"].visible = false if model.layers["Labels"]

model.commit_operation
{{ success: true, model: "Overview",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


# ── CLI ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Ruby code for the TBS-001 Overview SketchUp model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/overview.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby straight to the running SketchUp")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "overview.rb")
        with open(out, "w") as f:
            f.write(ruby)
        print(f"  {out} saved ({len(ruby)} bytes)")

    if args.send:
        from sketchup_client import send_model, SketchupError
        try:
            print(f"  SketchUp: {send_model(ruby)}")
        except SketchupError as e:
            print(f"  error: {e}", file=sys.stderr)
            sys.exit(1)

    if not args.save and not args.send:
        print(ruby)
