#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the TBS-001 IBC Stack SketchUp model (logical model: ibc-stack).

Focused on the IBC tote stack, its steel support frame, and the plumbing +
plumbing panel. REUSES the helpers and component builders from the Overview
generator (generate_sketchup_model.py) — same component/tag/scene structure,
shared iso camera, and material-sharing-by-color. Subsystem tags grouped into scenes:
    1. IBC Tanks            (the four totes)
    2. IBC Frame            (the steel stacking frame/rack + the right-walkway support:
                             2 cantilever arms off the corridor uprights + the inner/outer
                             beams the corridor ribbon pipes cross past, rev12)
    3. Plumbing & Panel     (plumbing panel + pumps/filters + water plumbing + hookups)
    4. Combined             (all subsystems)

Usage (build into a SketchUp document — see --send note):
    python3 src/models/generate_ibc_model.py --save        # write ibc-stack.rb
    python3 src/models/generate_ibc_model.py --save --send # + send to the ACTIVE SketchUp doc

NOTE: --send builds into the ACTIVE SketchUp document (it clears it first). Open a
NEW blank SketchUp document before sending so the Overview model isn't overwritten,
then save the result as models/ibc-stack.skp.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov
import generate_walkway_model as wm   # walkway builders (Phase 1)   # helpers + component builders (Overview)
import tbs_draw as draw                          # shared drawing/material primitives (adds src/generators to path)
from tbs_constants import (IBC_PALLET_H, IBC_BOTTLE_INSET_X, IBC_BOTTLE_INSET_Y, IBC_H_1000, BROWN_IBC_Y,
                           BLUE_IBC_Y, WASTE_IBC_Y, IBC_FAR_Y, IBC_COL_X, IBC_W, IBC_D,
                           IBC_VALVE_Z, IBC_OUTLET_RECESS_W, IBC_OUTLET_RECESS_Z0,
                           IBC_OUTLET_RECESS_H, IBC_OUTLET_FIT_D, IBC_OUTLET_RECESS_DEPTH,
                           IBC_OUTLET_ADAPTER_L, IBC_OUTLET_ADAPTER_NUT_D,
                           IBC_OUTLET_ADAPTER_NUT_L, IBC_OUTLET_ADAPTER_GHT_D,
                           IBC_CAP_D, IBC_CAP_H, IBC_CAP_TOP_Z, IBC_CAP_PORT_D,
                           IBC_CAP_PORT_OFF, IBC_CAP_VENT_H, IBC_BOTTLE_TOP_Z,
                           IBC_PALLET_DECK_OFF, IBC_PALLET_RUNNER_W, IBC_BREATHER_HEAD_D, IBC_BREATHER_HEAD_H, IBC_BREATHER_OFF, IBC_BOTTLE_TOP_Z,
                           IBC_CAGE_RAIL_W, IBC_CAGE_INSET, IBC_CAGE_TUBE_D,
                           IBC_CUT_RAIL, IBC_CUT_POST_Z, IBC_CUT_TUBE, IBC_CUT_TUBE_Z, ibc_cut_tube,
                           IBC_Z0_BOT, IBC_Z0_TOP, IBC_MAT_T, IBC_MAT_STRIP_W, IBC_MAT_STRIP_L, IBC_MAT_PAD_XS)

TOTES = [
    ("IBC Brown (developer)", BROWN_IBC_Y, IBC_Z0_BOT, draw.C_IBC_BROWN),
    ("IBC Blue #1", BLUE_IBC_Y, IBC_Z0_TOP, draw.C_IBC_BLUE),
    ("IBC Waste", WASTE_IBC_Y, IBC_Z0_BOT, draw.C_IBC_WASTE),
    ("IBC Blue #2", IBC_FAR_Y, IBC_Z0_TOP, draw.C_IBC_BLUE),
]

TAGS = ["Context", "IBC Tanks", "IBC Frame", "Plumbing & Panel",
        "Walkway Cantilever", "Labels"]


# ── "Labeled" scene callouts (project rule: every .skp gets a Labeled scene) ──
# (instance name, text, leader Δx,Δy,Δz mm). Δy pulls toward the viewer (−Y).
IBC_LABELS = [
    ("IBC Frame", "IBC FRAME\n(restraint front portal)", -250, 750, 650),
    ("Right Walkway Support", "RIGHT-WALKWAY SUPPORT\n(2 cantilever arms off the IBC\ncorridor uprights + inner/outer\nbeams the ribbon pipes cross — rev12)", -350, -900, 700),
]
# Point-anchored callouts on specific geometry (totes, drain ports, panel kit).
IBC_POINT_LABELS = [
    # ── Near-column totes — container side (front / door end) ──
    (5284,  538,  579, "BROWN IBC\n(developer)",     -1550,  -900, -500),
    (5284,  538, 1589, "BLUE IBC #1\n(fresh water)", -1550,  -900,  550),
    # ── Far-column totes — pulled out the OTHER (sealed-end) side so they don't
    #    pile onto the near column ──
    (5284, 1824,  579, "WASTE IBC",                   1550,  -250,  250),
    (5284, 1824, 1589, "BLUE IBC #2\n(fresh water)",  1550,  -250,  400),
    # NB: the wet-end panel-equipment label anchors (P-01..P-05, F1-F3, ACC-01) were
    # removed with the corridor/pinhole-panel rewire (2026-07-01) — their old positions
    # no longer match cp.equipment()/pw.kit(). Re-anchor to the current part centers if
    # panel-equipment callouts are wanted again.
]


def ibc_labels():
    """Ruby that adds an in-model text callout (with leader) for each major part on
    the 'Labels' tag — instance-anchored at bounds top-centre + point-anchored."""
    rows = []
    import generate_corridor_water_panel as cp
    import generate_pinhole_water_panel as pw
    for name, text, dx, dy, dz in IBC_LABELS:
        rows.append(draw.ruby_component_label(name, text, dx, dy, dz))
    # Tips on the parts themselves: the tray-sump strainer foot, the Blue trunk's hand-off end toward the spray
    # bar, and the three end-wall ports (pw's tips, re-leadered out past the end wall for this view).
    port_tip = {t.split("\n")[0]: (x, y, z) for x, y, z, t, *_ in pw.LABEL_POINTS if t.startswith(("X1", "X3", "X4"))}
    point_labels = IBC_POINT_LABELS + [
        (ov.PROC_TRAY_DRAIN_X, pw.SROW_YD, ov.PROC_TRAY_FLOOR_Z_LOW - ov.PROC_TRAY_SUMP_Z + 21,
         "SUMP PICKUP\n(tray drain)", -650, -900, 950),
        (cp.BLUE_TRUNK_HANDOFF_X, cp.GAP_CORR_Y, cp.BLUE_TRUNK_HANDOFF_Z, "TO SPRAY BAR", -1250, -650, -150),
        (*port_tip["X1"], "X1 (fresh fill)", 1007, -400, 450),
        (*port_tip["X3"], "X3 (Brown drain-out)", 1007, -500, -50),
        (*port_tip["X4"], "X4 (Waste drain-out)", 1007, -500, -100),
    ]
    for x, y, z, text, dx, dy, dz in point_labels:
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    # Plumbing-panel callouts, single-sourced from pw.LABEL_POINTS (track the shared part/valve centers).
    # End-wall ports (X1/X3/X4) are re-leadered above; the drain switches and 12V block aren't in this model.  The CORRIDOR cluster (pump
    # column at Yd1181 + corridor valves at Yd1077, stacked in Z) is RE-LEADERED for this view: each text is
    # pulled −X into the open aisle and the texts are min-spaced in Z per Yd-column so they fan out instead of
    # stacking (pw's −X leaders, tuned for the water view, overlapped here).  Pinhole-wall labels keep pw's.
    from collections import defaultdict
    corridor, other = defaultdict(list), []
    for x, y, z, text, dx, dy, dz in pw.LABEL_POINTS:
        if text.lstrip().startswith(("X1", "X3", "X4", "S-05", "S-03", "12V DIST")):
            continue
        if 4700 <= x <= 5300:
            corridor[round(y / 60) * 60].append((x, y, z, text))
        else:
            other.append((x, y, z, text, dx, dy, dz))
    placed = list(other)
    for rank, gy in enumerate(sorted(corridor, reverse=True)):   # each Yd-column its own −X distance so
        dx = -850 - 300 * rank                                   #   the columns don't overlap on screen
        pz = None
        for x, y, z, text in sorted(corridor[gy], key=lambda r: r[2]):   # bottom→top
            tz = z if pz is None else max(z, pz + 180)           # ≥180mm between stacked texts (fan upward)
            pz = tz
            placed.append((x, y, z, text, dx, 0, tz - z))        # lead −X into the aisle, fanned Z
    for x, y, z, text, dx, dy, dz in placed:
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


def context():
    """Low-alpha stub of the container around the IBC end zone (X≈4300–5893):
    floor + the far side wall only (the pinhole-side wall is full length, `pinhole_wall`) — so the stack, frame and plumbing read in place
    without modeling the whole container (mirrors the lighttrap ghost context).
    The CEILING (roof) and the sealed END WALL are omitted: they boxed the model in
    and blocked a smooth Sketchfab orbit (2026-08-17); the fill/drain ports
    (X1/X3/X4) are their own geometry and still read at X=C_LEN."""
    x0 = 4300
    xlen = ov.C_LEN - x0
    t = ov.WALL_T
    return '\n'.join([
        draw.ruby_box("Floor (context)", x0, 0, -t, xlen, ov.C_WID, t,
                    color=draw.C_SHELL, alpha=0.25),
        draw.ruby_box("Side Wall far (context)", x0, ov.C_WID, 0, xlen, t, ov.C_HGT,
                    color=draw.C_SHELL, alpha=0.16),
    ])


def pinhole_wall():
    """Full-length ghost of the pinhole-side wall (X 0–C_LEN), kept out of the container stub so the
    opening camera still frames the IBC end."""
    return draw.ruby_box("Side Wall near (context)", 0, -ov.WALL_T, 0, ov.C_LEN, ov.WALL_T, ov.C_HGT,
                         color=draw.C_SHELL, alpha=0.16)


def spray_wall_trunk():
    """The blue spray-bar supply continuing LEFT along the pinhole wall (Yd≈0) from the
    right film rail toward the spray bar — drawn to the IBC-view edge (X=4300) so the
    feed doesn't appear to stop at the rail. (In the overview this run is the spray-bar
    supply trunk; here it's added only for the IBC-end view.)"""
    fz = ov.SPRAY_BAR_FEED_Z
    return draw.ruby_pipe("Blue Supply Trunk (along pinhole wall)",
                        (ov.RAIL_X_R, 12, fz), (4300, 12, fz),
                        ov.PUMP_PIPE_OD / 2, color=draw.C_BLUE)


def select_totes(cols="both"):
    """TOTES filtered by `cols` (see ibc_stack) — shared so the caps follow the totes step for step."""
    return {"both": TOTES, "near": TOTES[:2], "far": TOTES[2:], "near-bottom": TOTES[:1],   # near-bottom = IBC-3 Brown
            "near-top": TOTES[1:2], "far-bottom": TOTES[2:3], "far-top": TOTES[3:4]}[cols]  # far-bottom = IBC-4 Waste


def ibc_stack(alpha=0.55, mute=0.0, cols="both"):
    """Four IBC totes in a 2×2 stack: pallet base + translucent bottle each.

    Near column (Yd=30): Brown developer below, Blue #1 on top.
    Far column (Yd=1316): Waste below, Blue #2 on top. X spans 4693–5893.
    ibc-reconfig-v2: 1000L caged composite totes (1160mm), stacked on foot pads to 2333mm.
    `alpha` sets the bottle translucency (lower = more transparent).
    `mute` (0–1) desaturates the bottle/pallet colors toward neutral so the stack
    reads as quiet CONTEXT (a faint tint) rather than saturated volumes — used where
    the IBC stack is a backdrop to other key systems (e.g. the corridor plumbing view).
    `cols`: "both" (default), "near" (pinhole-wall column only), "far" (far column only), or one tote
    ("near-bottom" = IBC-3 Brown, "near-top" = Blue #1, "far-bottom" = IBC-4 Waste, "far-top" = Blue #2)
    — used by the construction model to install the two columns as separate build steps.

    OWNER: this model. Overview + the water/construction models draw it as context via
    `ib.ibc_stack(...)` (was `ov.ibc_stack`). Uses only tbs_draw + tbs_constants."""
    parts = []
    pal = IBC_PALLET_H
    bottle_h = IBC_BOTTLE_TOP_Z - pal

    totes = select_totes(cols)
    for nm, yd, z0, col in totes:
        parts.append(_mat(nm, yd, z0))
        parts.append(_pallet(nm, yd, z0, draw.mute_hex(draw.C_PALLET, mute), alpha if mute else None))
        parts.append(draw.ruby_box(f"{nm} bottle",
                              IBC_COL_X + IBC_BOTTLE_INSET_X, yd + IBC_BOTTLE_INSET_Y, z0 + pal,
                              IBC_W - 2 * IBC_BOTTLE_INSET_X, IBC_D - 2 * IBC_BOTTLE_INSET_Y, bottle_h,
                              color=draw.mute_hex(col, mute), alpha=alpha))
        parts.append(_outlet(nm, yd, z0))
        parts.append(_cage(nm, yd, z0, alpha))
    return '\n'.join(parts)


C_MAT = "#2B2B2B"   # black rubber


def _mat(nm, yd, z0):
    """The friction mat under a tote: 3 pads under each long (X) pallet runner (ends + middle),
    on the floor (bottom tier) or on the lower tote's cage top (top tier)."""
    w = IBC_MAT_STRIP_W
    return "\n".join(draw.ruby_box(f"{nm} friction mat pad {s} {i + 1}", IBC_COL_X + px, y0, z0 - IBC_MAT_T, IBC_MAT_STRIP_L, w,
                                    IBC_MAT_T, color=C_MAT)
                      for s, y0 in (("-Yd", yd), ("+Yd", yd + IBC_D - w))
                      for i, px in enumerate(IBC_MAT_PAD_XS))


def _pallet(nm, yd, z0, col, alpha):
    """Pallet: a solid deck on a perimeter runner frame. The open underside inside the runners is what leaves the
    lower tote's top cap reachable on a stack (IBC_STACK_CAP_CLEAR above the cap)."""
    w, dk = IBC_PALLET_RUNNER_W, IBC_PALLET_DECK_OFF
    box = lambda lbl, x, y, dx, dy, z, dz: draw.ruby_box(f"{nm} pallet {lbl}", x, y, z, dx, dy, dz, color=col, alpha=alpha)
    return "\n".join([box("deck", IBC_COL_X, yd, IBC_W, IBC_D, z0 + dk, IBC_PALLET_H - dk),
                      box("runner -Yd", IBC_COL_X, yd, IBC_W, w, z0, dk),
                      box("runner +Yd", IBC_COL_X, yd + IBC_D - w, IBC_W, w, z0, dk),
                      box("runner -X", IBC_COL_X, yd + w, w, IBC_D - 2 * w, z0, dk),
                      box("runner +X", IBC_COL_X + IBC_W - w, yd + w, w, IBC_D - 2 * w, z0, dk)])


def _cage(nm, yd, z0, alpha):
    """Ghost of the cage's frame as a cube: the top perimeter rail (inset IBC_CAGE_INSET from the pallet edges, no
    cross bars, as on the Schütz MX) plus the four vertical corner bars from the pallet top up to the rail. The upper totes'
    wall-side rear corner is cut off under the container's corner casting, with a square tube across it."""
    r, ci = IBC_CAGE_RAIL_W / 2, IBC_CAGE_INSET
    zc = z0 + IBC_H_1000 - r
    x0, x1, y0, y1 = IBC_COL_X + ci, IBC_COL_X + IBC_W - ci, yd + ci, yd + IBC_D - ci
    a = max(alpha, 0.5)
    cyl = lambda lbl, x, y, L, ax: draw.ruby_cylinder(f"{nm} cage {lbl}", x, y, zc, r, L, color=draw.C_STEEL, alpha=a, n=12, axis=ax)
    upper, far = z0 == IBC_Z0_TOP, yd == IBC_FAR_Y
    cut = IBC_CUT_RAIL - ci if upper else 0
    lost = {True: 4, False: 2}[far] if upper else None
    tube = [draw.ruby_prism(f"{nm} cage corner tube", ibc_cut_tube(far, IBC_COL_X, yd), z0 + IBC_CUT_TUBE_Z, IBC_CUT_TUBE,
                            color=draw.C_STEEL)] if upper else []
    return "\n".join(tube + [cyl("top rail -Yd", x0, y0, x1 - x0 - (0 if far else cut), "x"), cyl("top rail +Yd", x0, y1, x1 - x0 - (cut if far else 0), "x"),
                      cyl("top rail -X", x0, y0, y1 - y0, "y"), cyl("top rail +X", x1, y0 + (0 if far else cut), y1 - y0 - cut, "y")] +
                     [draw.ruby_cylinder(f"{nm} cage corner bar {i}", cx, cy, z0 + IBC_PALLET_H, IBC_CAGE_TUBE_D / 2,
                                         (IBC_CUT_POST_Z if i == lost else IBC_H_1000 - r) - IBC_PALLET_H, color=draw.C_STEEL, alpha=a, n=12, axis="z")
                      for i, (cx, cy) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1)), 1)])


OUTLET_FACE_X = IBC_COL_X + 6     # outlet valve face — inside the cage/pallet vertical face


def outlet_adapters(plugged=()):
    """Uline H-12034 adapter on each tote's outlet valve: the 2in coarse-thread coupling on the valve face,
    then the 3/4in male garden-hose stub toward the walkway. Totes in `plugged` (the Blue top tier, which
    fill and draw through their caps) carry no outlet fitting — their outlet is plugged."""
    parts = []
    for nm, yd, z0, _ in TOTES:
        if nm in plugged:
            continue
        yc, zc = yd + IBC_D / 2, z0 + IBC_VALVE_Z
        x_nut = OUTLET_FACE_X - IBC_OUTLET_ADAPTER_NUT_L
        parts.append(draw.ruby_cylinder(f"{nm} outlet adapter coupling (Uline H-12034)", x_nut, yc, zc,
                                        IBC_OUTLET_ADAPTER_NUT_D / 2, IBC_OUTLET_ADAPTER_NUT_L, color="#2F5D8A", axis="x"))
        ght_l = IBC_OUTLET_ADAPTER_L - IBC_OUTLET_ADAPTER_NUT_L
        parts.append(draw.ruby_cylinder(f"{nm} outlet adapter 3/4in GHT", x_nut - ght_l, yc, zc,
                                        IBC_OUTLET_ADAPTER_GHT_D / 2, ght_l, color="#B08D57", axis="x"))
    return "\n".join(parts)


def cap_ports(yd, z0):
    """(inflow-port, vent-port) centers (x, y, z_top) on a tote's top cap. The inflow port faces the corridor
    (+Yd on the near column, −Yd on the far column), the vent port the outer wall."""
    xc, yc, zt = IBC_COL_X + IBC_W / 2, yd + IBC_D / 2, z0 + IBC_CAP_TOP_Z
    to_corr = 1 if yd < IBC_FAR_Y else -1
    return (xc, yc + to_corr * IBC_CAP_PORT_OFF, zt), (xc, yc - to_corr * IBC_CAP_PORT_OFF, zt)


def top_caps(fitted=(), fitted_out=(), cols="both"):
    """Cary 26WA34 two-port top cap on every tote. Each port carries a line fitting (named in `fitted` for the
    corridor-side port, `fitted_out` for the outer port) or a plug (the outer one is the Cary 26WA41, its manual vent
    kept shut). Every tote breathes through a CPP HMVMN20MM027 pressure/vacuum vent in a hole cut in the bottle top
    beside the cap, toward the outer wall, held by a locknut inside."""
    parts = []
    for nm, yd, z0, _ in select_totes(cols):
        (ix, iy, zt), (vx, vy, _) = cap_ports(yd, z0)
        parts.append(draw.ruby_cylinder(f"{nm} top cap (Cary 26WA34)", ix, yd + IBC_D / 2, zt - IBC_CAP_H,
                                        IBC_CAP_D / 2, IBC_CAP_H, color="#2F6FB5", axis="z"))
        to_corr = 1 if yd < IBC_FAR_Y else -1
        parts.append(draw.ruby_cylinder(f"{nm} breather (CPP HMVMN20MM027)", ix,
                                        yd + IBC_D / 2 - to_corr * IBC_BREATHER_OFF, z0 + IBC_BOTTLE_TOP_Z,
                                        IBC_BREATHER_HEAD_D / 2, IBC_BREATHER_HEAD_H, color="#202020", axis="z"))
        if nm not in fitted_out:
            parts.append(draw.ruby_cylinder(f"{nm} cap vent plug (Cary 26WA41)", vx, vy, zt,
                                            IBC_CAP_PORT_D / 2, IBC_CAP_VENT_H, color="#3E8E41", axis="z"))
        if nm not in fitted:
            parts.append(draw.ruby_cylinder(f"{nm} cap inflow-port plug", ix, iy, zt,
                                            IBC_CAP_PORT_D / 2, 4, color="#1F4E80", axis="z"))
    return "\n".join(parts)


def _outlet(nm, yd, z0):
    """Native outlet on the walkway (-X) face, centered on the 1,000mm face: the D-shaped recess
    (flat bottom, round top) marked on the bottle face, and the DN50 fitting set back in it."""
    import math
    r = IBC_OUTLET_RECESS_W / 2
    yc, zb = yd + IBC_D / 2, z0 + IBC_OUTLET_RECESS_Z0
    zc = zb + IBC_OUTLET_RECESS_H - r
    pts = [(yc - r, zb), (yc + r, zb)] + [(yc + r * math.cos(math.radians(a)), zc + r * math.sin(math.radians(a)))
                                          for a in range(0, 181, 10)]
    bottle_x = IBC_COL_X + IBC_BOTTLE_INSET_X
    fit_x0 = OUTLET_FACE_X
    return "\n".join([
        draw.ruby_prism(f"{nm} outlet recess (D)", pts, bottle_x - 2, 2, color="#3A3A3A", axis="x"),
        draw.ruby_cylinder(f"{nm} outlet fitting DN50", fit_x0, yc, z0 + IBC_VALVE_Z,
                           IBC_OUTLET_FIT_D / 2, bottle_x + IBC_OUTLET_RECESS_DEPTH - fit_x0,
                           color=draw.C_STEEL, axis="x")])


def generate_ruby():
    """Build the Ruby script for the IBC Stack model, reusing Overview parts."""
    # Current water-system builders (water.skp source) — corridor + pinhole-wall panels
    import generate_corridor_water_panel as cp
    import generate_pinhole_water_panel as pw
    comps = [
        draw.component("Container (ghost)", "Context", context()),
        draw.component("Pinhole Wall (ghost)", "Context", pinhole_wall()),
        draw.component("IBC Tanks", "IBC Tanks", ibc_stack(alpha=0.25)),
        draw.component("Corridor Frame (deep box)", "IBC Frame", cp.frame()),
        draw.component("IBC Tote Restraint", "IBC Frame", cp.tote_restraint()),
        draw.component("Corridor Rear Panel", "Plumbing & Panel", cp.rear_panel()),
        draw.component("Corridor Equipment", "Plumbing & Panel", cp.equipment()),
        draw.component("Wall backing (ply)", "Plumbing & Panel", pw.backing()),
        draw.component("Pinhole-Wall Kit", "Plumbing & Panel", pw.kit()),
        draw.component("Skid row (P-04 · SV-02 · DV-02)", "Plumbing & Panel", pw.skid_row()),
        draw.component("Skid plumbing", "Plumbing & Panel", pw.skid_plumbing()),
        # NB: "Pinhole-Wall Equipment" (ov.electrical() — EP + external power panel + batteries)
        #     removed from this model — electrical is not of interest in the IBC/plumbing view.
        draw.component("Corridor Plumbing", "Plumbing & Panel", cp.plumbing()),
        draw.component("Corridor Drains + X-ports", "Plumbing & Panel", cp.drains_ports()),
        draw.component("TAP-01 + Spray Supply", "Plumbing & Panel", pw.tap01_supply()),
        # The 4 welded under-grate ribbon cross-beams carry the DV-02 waste run under the right deck — kept so the
        # span check sees them here too.
        draw.component("Ribbon Support Cross-beams", "Plumbing & Panel", cp.ribbon_supports()),
        # Full right-walkway support (inner + 2 outer beam segments + end beams + cantilever
        # arms + wall cleats) — the SAME shared builder the overview/walkway models use, so the
        # corridor/ribbon pipes can be clash-checked against the beams they thread past IN THIS
        # focus model (the blue-trunk × outer-beam clash previously only surfaced downstream at
        # water).  Grate + combined corner plates omitted to keep the plumbing view readable.
        draw.component("Right Walkway Support", "Walkway Cantilever",
                     wm.right_walkway_cantilever(include_combined=False, include_grate=False)),
    ]
    body = '\n'.join(comps)

    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    # Focused subsystems, a combined view, then a fully-labeled view (per rule).
    comp_tags = [t for t in TAGS if t != "Labels"]
    scenes = [
        ("Overview", comp_tags),  # combined view of all subsystems — listed first
        ("IBC Tanks", ["IBC Tanks"]),
        ("IBC Frame", ["IBC Frame", "Walkway Cantilever"]),  # frame + the attached walkway cantilever arms
        ("Plumbing & Panel", ["Plumbing & Panel"]),
        ("Labeled", TAGS),  # all components + the Labels tag
    ]
    scenes_ruby = '[' + ', '.join(
        '["%s", [%s]]' % (n, ', '.join(f'"{t}"' for t in tags))
        for n, tags in scenes) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 IBC Model",
        "Details of the IBC stack, frame and plumbing panel.",
        draw.model_uid("ibc-stack"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 IBC Stack", true)
entities = model.active_entities

# Display in millimeters (UI readout only).
opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# ── Idempotent rebuild: erase all prior groups/instances (incl. any template
# scale figure) so this focused model frames tightly on the IBC assembly. ──
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
# ── Tags (layers) ──
{tags_ruby}

# ── Subsystems (each a component on its tag) ──
{body}

# ── In-model labels (on the 'Labels' tag; visible only in the "Labeled" scene) ──
{ibc_labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

# ── Remove stale tags from earlier versions ──
keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

# ── Scenes ── opening camera looks at the FILTER SKID PANEL (pinhole wall) from INSIDE the container.
# Frame on geometry only — hide the Labels tag so Text bounds don't skew extents.
model.layers.each {{ |l| l.visible = (l.name != "Labels") }}
# Frame the CONTAINER/IBC mass DIRECTLY — not model.bounds + zoom_extents. The TAP-01/spray-supply
# run + the skid plumbing reach far toward the pinhole wall, so the full extent is much wider than the
# dense mass; zoom_extents then centers that wide extent and pushes the container off to the side.
# Aiming at the Container-ghost bounds with a fixed fit keeps the container centered (the thin supply
# run just extends into the margin).
cont = model.entities.grep(Sketchup::ComponentInstance).find {{ |i| i.name == "Container (ghost)" }}
fb = cont ? cont.bounds : model.bounds
ctr = fb.center
dir = Geom::Vector3d.new(0.5, 0.72, 0.45); dir.normalize!   # corner iso, eye on the IBC (+X) side
eye = ctr.offset(dir, fb.diagonal * 1.45)
cam = Sketchup::Camera.new(eye, ctr, Z_AXIS); cam.fov = 38
model.active_view.camera = cam

{scenes_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == default_layer || l.name == "Context" || tags.include?(l.name)) }}
  page = model.pages.add(name)
  page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}

model.commit_operation
{{ success: true, model: "IBC Stack",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the TBS-001 IBC Stack SketchUp model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/ibc-stack.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby to the ACTIVE SketchUp document "
                             "(clears it first - open a NEW doc before sending)")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "ibc-stack.rb")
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
