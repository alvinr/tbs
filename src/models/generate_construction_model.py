#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the TBS-001 phased CONSTRUCTION model (logical model: construction).

Validates the BUILD ORDER (see construction-report.md). REUSES the Overview component
builders (generate_sketchup_model.py + corridor/pinhole water panels + walkway model) —
each build STEP is drawn on its own tag, and one SCENE per PHASE shows the model built up
CUMULATIVELY through that phase. Stepping the scenes 1→5 walks the install; toggling a
phase's step-tags on in order shows each step drop in.

v1 granularity note: several Overview builders draw more than one report-step's worth of
geometry and don't (yet) take a per-wall/subset argument (e.g. `ibc_stack()` draws all four
totes; `walkway_brackets()` draws near+far together; `film_plane_mechanism()` draws the rails
AND the moving plane). Where that happens the affected report-steps are GROUPED onto one
step-tag (noted in STEPS). Finer per-step splitting + the click-to-build Dynamic Component are
the next iteration.

Phase 2 (re-measure) adds no geometry — its scene shows the Phase-1 state (what you measure).

Usage:
    python3 src/models/generate_construction_model.py --save         # write construction.rb
    python3 src/models/generate_construction_model.py --save --send  # + send to the ACTIVE doc

NOTE: --send clears the ACTIVE SketchUp document. Open a NEW blank doc before sending, then
save the result as models/construction.skp.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov            # Overview helpers + component builders
import tbs_draw as draw                          # shared drawing/material primitives (live mute state)
import generate_electrical_model as em          # EP sub-builders (external panel box vs interior core + links)
import generate_corridor_water_panel as cp      # IBC corridor frame + plumbing
import generate_pinhole_water_panel as pw        # pinhole-wall kit + spray supply
import generate_walkway_model as wm
import generate_film_plane_mechanism_model as fp  # film_plane_mechanism (Phase 1)
import generate_lighttrap_model as lt   # panel_pivot (Phase 1)
import generate_ibc_model as ib
import generate_spraybar_model as sb        # owns spray_bar() (Phase 1)             # owns ibc_stack() (Phase 1)              # left floor-leg cantilevers


def _join(*parts):
    return '\n'.join(p if isinstance(p, str) else '\n'.join(p) for p in parts)


# The pinhole-wall ply backing, built as a SEMI-TRANSPARENT plywood-colored backdrop: you see the
# Phase-3 plumbing build THROUGH it, but it keeps its plywood hue (low mute) so it reads as more
# color / more present than the faint forced-gray prior-phase ghosts.  (Later phases still fully-ghost
# it via the static copy.)  alpha 0.35 = see-through; ghost is 0.15.
BACKDROP_MUTE, BACKDROP_ALPHA = 0.30, 0.35
def _wall_backing_backdrop():
    if draw._CTX_FORCE:                        # inside a prior-phase forced ghost — let the ghost win (don't un-mute it)
        return pw.backing() + "\n" + pw.solar_rest_rails()
    with draw.muted(BACKDROP_MUTE, BACKDROP_ALPHA):
        return pw.backing() + "\n" + pw.solar_rest_rails()


# ── Build steps, in install order ──────────────────────────────────────────────
# (phase, step_id, tag, label, body-thunk). tag == the step's own layer; the scene for
# phase N shows every tag whose phase <= N (cumulative). Report §4–§8 step ids in [].
TOTES = ("IBC-1", "IBC-2", "IBC-3", "IBC-4")   # each tote's cap plumbing goes in with the tote (tote_side), not the corridor step

STEPS = [
    # ── Phase 1 — Geometry set-out ──
    (1, "1.1", "P1 IBC Frame",     "IBC frame posts + bottom ring + plumbing-panel backing",   # [1.1] top ring/restraint deferred to 1.7 so the far totes can go in; the spine P-clips go in with their pipes (1.4)
        lambda: _join(cp.frame(part="posts"), cp.rear_panel(part="boards"))),
    (1, "1.2", "P1 IBC-3",         "IBC-3 (Brown, near column bottom) + its top-cap plumbing out to the corridor face — draw dip tube + bushing, recycle cap inflow, flex jumpers, citric-acid dosing plug",   # [1.2] the runs under the upper pallet can't go in once Blue #1 is stacked
        lambda: _join(ib.ibc_stack(alpha=0.85, cols="near-bottom"), ib.top_caps(fitted=cp.CAP_FITTED, fitted_out=cp.CAP_FITTED_OUT, cols="near-bottom"), cp.drains_ports(sump_on_skid=True, tote_side=("only", ("IBC-3",))),
                      pw.kit(part="ibc3-cap", p02_on_corridor=True, ibc3_cap_split=True), cp.dosing_plug())),
    (1, "1.3", "P1 Blue IBC-1",    "Blue IBC-1 stacked on IBC-3 + its top-cap plumbing out to the corridor face — draw dip tube + X1 fill inflow, bushings, flex jumpers",   # [1.3]
        lambda: _join(ib.ibc_stack(alpha=0.85, cols="near-top"), ib.top_caps(fitted=cp.CAP_FITTED, fitted_out=cp.CAP_FITTED_OUT, cols="near-top"), cp.plumbing(part="corridor", sump_on_skid=True, tote_side=("only", ("IBC-1",))),
                      cp.drains_ports(sump_on_skid=True, tote_side=("only", ("IBC-1",))))),
    (1, "1.4", "P1 IBC Plumbing",  "Corridor plumbing + equipment + NEAR support boards + drains + filter recycle/waste returns + Cct-C corridor wiring",  # [1.4] corridor plumbing (sump ribbon + skid ribbon legs→3.2), the DV-01 recycle→IBC-3 buffer + waste→IBC-4 returns, AND the purple Cct-C corridor pump wiring run to the pinhole wall (EP drop connected in Phase 4).  Only the NEAR-wall support boards land here; the FAR board is staged with Fan A (1.5)
        lambda: _join(cp.equipment(sump_on_skid=True, boards=("near", "near-upper")), cp.rear_panel(part="clips"), cp.plumbing(part="corridor", sump_on_skid=True, tote_side=("without", TOTES)), cp.drains_ports(sump_on_skid=True, tote_side=("without", TOTES)),
                      pw.kit(part="recycle", p02_on_corridor=True, ibc3_cap_split=True), pw.kit(part="waste", p02_on_corridor=True), pw.skid_plumbing(part="merge"),
                      pw.panel_power(include_switch=False, part="corridor"))),
    (1, "1.5", "P1 Fan A",         "Fan A (exhaust) + its Cct-A electrical run to the EP drop + far pump-run support boards",  # before the far IBCs bury it; Cct-A pre-run down the pinhole wall to the EP drop (EP in Phase 4).  The FAR-wall support board (DV-01/P-02/P-01 risers) reveals here, one click after its risers
        lambda: _join(em.fans(which="A"), ov.fan_wiring(which="A", a_to_ep=True), cp.support_boards(sides=("far", "far-upper")))),
    (1, "1.6", "P1 IBC-4",         "IBC-4 (Waste, far column bottom) + its top-cap plumbing out to the corridor face — draw dip tube + waste-merge cap inflow, bushings, flex jumpers",   # [1.6] the runs under the upper pallet can't go in once Blue #2 is stacked
        lambda: _join(ib.ibc_stack(alpha=0.85, cols="far-bottom"), ib.top_caps(fitted=cp.CAP_FITTED, fitted_out=cp.CAP_FITTED_OUT, cols="far-bottom"), cp.plumbing(part="corridor", sump_on_skid=True, tote_side=("only", ("IBC-4",))),
                      cp.drains_ports(sump_on_skid=True, tote_side=("only", ("IBC-4",))))),
    (1, "1.7", "P1 Blue IBC-2",    "Blue IBC-2 stacked on IBC-4 + its top-cap plumbing out to the corridor face (draw dip tube + X1 fill inflow), then the frame top ring + restraint bars",  # [1.7] the top ring + retaining bars trap all four totes
        lambda: _join(ib.ibc_stack(alpha=0.85, cols="far-top"), ib.top_caps(fitted=cp.CAP_FITTED, fitted_out=cp.CAP_FITTED_OUT, cols="far-top"), cp.plumbing(part="corridor", sump_on_skid=True, tote_side=("only", ("IBC-2",))),
                      cp.drains_ports(sump_on_skid=True, tote_side=("only", ("IBC-2",))), cp.frame(part="rails"), cp.tote_restraint())),
    (1, "1.8", "P1 Floor Sub-Plate", "Left-walkway floor-anchor sub-plate (strongback) — survey the cross-members, then lay + self-tap it before the pivot and framing bolt to it",  # before the hinge panel: the swing-pivot floor plate bolts to it (1.9); the Phase-3 floor-leg brackets (3.7) bolt to it too.  The IBC-frame sub-plate rides in with the frame posts (1.1).
        lambda: '\n'.join(wm.left_floor_cantilevers(part="plate"))),
    (1, "1.9", "P1 Hinge Panel",   "Hinge panel (excl. light-trap drum) — post, hub + leaf frame stood as one unit, then the pivot roof bracket and the door frame",
        lambda: _join(lt.door_frame(), lt.panel_pivot())),

    # ── Phase 3 — Framing (Phase 2 = re-measure, no geometry) ──
    (3, "3.1", "P3 Wall Backing",      "Pinhole-wall ply backing (semi-transparent backdrop for the plumbing build)",   # [3.1] the wall backing goes up first as a semi-transparent, plywood-colored backdrop so the skid/plumbing (3.4) reads through it; Phase 4+ it ghosts like all other prior geometry
        lambda: _wall_backing_backdrop()),
    (3, "3.2", "P3 Far+Right Cantilevers", "Cantilevers — far wall + right-end rectangle",   # [3.2]
        lambda: _join(wm.walkway_brackets(which="far"),
                      wm.right_walkway_cantilever(include_combined=True, include_grate=False))),
    (3, "3.3", "P3 Near Cantilevers",  "Cantilevers — near wall",           # [3.3] near-wall brackets go in before the ribbons/skid so the space is fully framed first
        lambda: wm.walkway_brackets(which="near")),
    (3, "3.4", "P3 Ribbons + Filter Skid", "Under-grate ribbons (sump + brown suction) + pipe supports + pinhole filter skid (F-1..F-3 + P-04/SV-02/DV-02 + ACC-02) + skid-side plumbing",  # [3.4] the over-walkway plumbing ribbons + supports AND the pinhole-wall filter skid (mounts to the 3.1 backing) — recycle→IBC-3 + waste returns are in 1.4 (their tote sides in 1.2 / 1.6); on-panel legs are P-04→DV-02, DV-02 recycle-feed→F1, ACC-02→BV-05
        lambda: _join(cp.plumbing(part="sump", sump_on_skid=True), pw.skid_plumbing(part="ribbon"), cp.ribbon_supports(),
                      pw.kit(part="skid", p02_on_corridor=True), pw.skid_row(), pw.skid_plumbing(part="skid"))),
    (3, "3.5", "P3 Pinhole Plumbing",  "Extend plumbing to the pinhole-wall panel",  # [3.5]
        lambda: pw.tap01_supply()),
    (3, "3.6", "P3 Processing Tray",   "Processing tray",                   # [3.6] (spray bar in Phase 5)
        lambda: pw.processing_tray()),
    (3, "3.7", "P3 Left Cantilevers",  "Left-walkway floor-leg cantilevers (bolt onto the Phase-1 sub-plate)",  # [3.7] brackets only — the sub-plate they bolt to was laid at 1.8
        lambda: '\n'.join(wm.left_floor_cantilevers(part="legs"))),
    (3, "3.8", "P3 Film-Plane Beams",  "Film-plane beams + combined corner plates",  # [3.8] (+ FP↔walkway corner plates)
        lambda: _join(fp.film_plane_mechanism(part="beams"), wm.fp_combined_corner_plates())),
    (3, "3.9", "P3 Walkway",           "Walkway grating (all sections)",     # [3.9] — grates only; supports are 3.2/3.3/3.8
        lambda: wm.walkways(include_right=True, include_right_hangers=False, grates_only=True)),

    # ── Phase 4 — Electrical ──
    (4, "4.1", "P4 External Panel",    "External power panel (yellow box)",      # shown by default = the click target (box only — no cables, E-stop, or PV disconnect)
        lambda: em.external_panel(include_estop=False, include_disconnect=False)),
    (4, "4.2", "P4 Electrical Panel",  "Interior EP + E-stop + PV disconnect + cables + batteries + inverter",  # first click: interior core, links, E-stop, PV disconnect, batteries, Cct-E inverter
        lambda: _join(em.ep_interior(external_links=True), em.external_estop(), em.pv_disconnect())),
    (4, "4.3", "P4 Corridor Wiring",   "Connect Cct-C corridor wiring to the EP (EP drop)",  # [4.3] the corridor run was pre-installed to the pinhole wall in Phase 1; this closes the EP drop
        lambda: pw.panel_power(include_switch=False, part="ep_link")),
    (4, "4.4", "P4 Lights",            "Lights",                                 # [4.4]
        lambda: ov.lighting_wiring()),
    (4, "4.5", "P4 Wiring + Fit-out",  "Fan B + its Cct-B wiring + shelf",  # [4.5] (Fan A + Cct-A in Phase 1; external cooler/solar excluded)
        lambda: _join(em.fans(which="B"), ov.fan_wiring(which="B"), ov.shelf())),

    # ── Phase 5 — Photo system ──
    (5, "5.1", "P5 Pinhole",           "Pinhole mechanism (wall adapter + O-ring + plate + ring + aperture)",    # shown by default = the click target (the minimal element)
        lambda: ov.pinhole_assembly()),
    (5, "5.2", "P5 Film Plane",        "Film plane + carriages (screen + frame)",  # beams already in 3.6
        lambda: fp.film_plane_mechanism(part="plane")),
    (5, "5.3", "P5 Drum Cage",         "Light-trap drum support cage + axle beams + SKF 6215 bearings + mount plates + floor HDPE",  # [5.3] the steel structure + its floor base
        lambda: _join(lt.drum_frame(), lt.light_trap_bay(part="floor"))),
    (5, "5.4", "P5 Drum Skins",        "Light-trap HDPE skins — rotating drum shell + fixed Ø800 housing panels + H-mullions",  # [5.4] the two HDPE cylinders hang on the cage
        lambda: lt.drum()),
    (5, "5.5", "P5 Surround",          "Light-trap outer HDPE surround/bay (walls + roof) + cage rivets",   # [5.5] the outer bay HDPE around the cage
        lambda: lt.light_trap_bay(part="rest")),
    (5, "5.6", "P5 Spray Bar",         "Spray bar (over the processing tray)",    # [5.6] moved from Phase 3
        lambda: sb.spray_bar()),
]

PHASE_NAMES = {
    1: "Phase 1 — Geometry Set-Out",
    2: "Phase 2 — Re-measure",
    3: "Phase 3 — Framing",
    4: "Phase 4 — Electrical",
    5: "Phase 5 — Photo System",
}

SF_TITLE = "TBS-001 Construction Sequence"
SF_DESC = ("The TBS-001 build order — one scene per install phase (geometry set-out → IBC "
           "plumbing → hard install → electrical → photo system), each phase shown built up "
           "cumulatively, to validate the assembly sequence.")
SF_TAGS = "sketchup"


def context():
    """Minimal container datum so the build reads in place but stays easy to orbit — just the
    FLOOR. The roof, both side walls, and the (right) sealed end wall are omitted so nothing
    encloses the model or blocks the orbit."""
    t = ov.WALL_T
    return draw.ruby_box("Floor (context)", 0, 0, -t, ov.C_LEN, ov.C_WID, t, color=draw.C_SHELL, alpha=0.18)


def _phase_dc_ruby(pnum, p_steps):
    """Ruby for a phase's CLICK-TO-BUILD Dynamic Component: a parent 'Phase N Build' DC whose
    `onclick` cycles a `step` counter (ANIMATE 1→N→1); each sub-step is a child instance HIDDEN
    until `step` reaches its index, so clicking the assembly reveals the steps in install order
    (then wraps back to the first). `step` DEFAULTS TO 1, so a phase's scene opens with only its
    FIRST sub-step drawn and each click adds the next. The prior phases still read as complete in a
    later scene because they're shown there via their separate STATIC copy (not this DC). Since
    every sub-step is nested inside this parent onclick DC, clicking anywhere on the shown assembly
    advances it. Returns (ruby, parent_instance_var_name)."""
    da = "dynamic_attributes"
    n = len(p_steps)
    ref = f"Phase{pnum}Build"                       # ancestor-ref name used in child formulas
    var = f"p{pnum}_inst"
    L = [f'# ═══ Phase {pnum} Build — CLICK-TO-BUILD Dynamic Component ═══',
         f'p{pnum}_defn = model.definitions.add("Phase {pnum} Build")']
    for i, (sid, tag, label, body) in enumerate(p_steps, start=1):
        cdef = f'P{pnum}Step{sid.replace(".", "_")}'
        L += [f'child = model.definitions.add("{cdef}")',
              'ents = child.entities',
              body(),
              f'ci = p{pnum}_defn.entities.add_instance(child, Geom::Transformation.new)',
              f'ci.name = "Step {sid} — {label}"',
              f'ci.layer = model.layers["{tag}"]',
              f'ci.set_attribute("{da}", "_name", "{cdef}")',
              f'ci.set_attribute("{da}", "hidden", 1.0)',
              f'ci.set_attribute("{da}", "_hidden_formula", "{ref}!step<{i}")']
    anim = ",".join(str(k) for k in range(1, n + 1))   # 1,2,...,N (never 0 → always ≥1 sub-step drawn)
    L += [f'{var} = entities.add_instance(p{pnum}_defn, Geom::Transformation.new)',
          f'{var}.name = "Phase {pnum} Build"',
          f'{var}.set_attribute("{da}", "_name", "{ref}")',
          f'{var}.set_attribute("{da}", "step", 1.0)',   # default = only the first sub-step shown
          f'{var}.set_attribute("{da}", "_step_access", "VIEW")',
          f'{var}.set_attribute("{da}", "_step_label", "Build step")',
          f'''{var}.set_attribute("{da}", "onclick", 'ANIMATE("step",{anim})')''',
          f'{var}.set_attribute("{da}", "_onclick_access", "NONE")']
    return '\n'.join(L), var


DC_PHASES = (1, 3, 4, 5)    # phases rendered as click-to-build Dynamic Components
SCENE_PHASES = (1, 3, 4, 5)  # Phase 2 (re-measure) has no geometry → no scene
GHOST_MUTE, GHOST_ALPHA = 0.65, 0.15   # prior-phase static context: collapses to one faint GHOST_HEX gray at this alpha (uniform ghost = easiest to read)


def generate_ruby():
    step_tags = [tag for (_p, _s, tag, _l, _b) in STEPS]
    # Each DC phase gets a STATIC (flat, non-clickable) GHOST copy on its own tag, shown as built
    # context in LATER scenes — so clicking a later phase can only ever hit that later phase's DC.
    # The LAST scene phase gets no static copy: it's never a "prior" phase, so its ghost would only
    # overlap its own clickable DC (e.g. a ghost drum cage sitting under the Phase-5 build).
    last_scene_phase = max(SCENE_PHASES)
    static_tag = {pn: f"P{pn}-static" for pn in DC_PHASES if pn < last_scene_phase}
    TAGS = ["Context"] + step_tags + list(static_tag.values())

    comps = [draw.component("Container (ghost)", "Context", context())]
    dc_blocks, dc_vars, dc_info = [], [], []
    for pn in SCENE_PHASES:
        p_steps = [(sid, tag, label, body) for (p, sid, tag, label, body) in STEPS if p == pn]
        if pn in DC_PHASES:
            block, var = _phase_dc_ruby(pn, p_steps)
            dc_blocks.append(block)
            dc_vars.append(var)
            dc_info.append((var, len(p_steps)))
            # static built copy (non-clickable) for use as prior context in later scenes —
            # GHOSTED (desaturated + translucent) so the CURRENT phase's new geometry reads clearly
            # against the already-installed context. Skipped for the last phase (no later scene).
            if pn in static_tag:
                for (sid, tag, label, body) in p_steps:
                    with draw.muted(GHOST_MUTE, GHOST_ALPHA, force=True):
                        static_body = body()
                    comps.append(draw.component(f"[built] Step {sid} — {label}", static_tag[pn], static_body))
        else:
            for (sid, tag, label, body) in p_steps:
                comps.append(draw.component(f"Step {sid} — {label}", tag, body()))
    body_ruby = '\n'.join(comps) + '\n' + '\n'.join(dc_blocks)
    dc_redraw = ''.join(f'    cls.redraw_with_undo({v}) rescue nil\n' for v in dc_vars)
    # Re-assert the step-1 default AFTER the DC redraw (the ANIMATE redraw can leave the first DC's
    # step unstable): step = 1, only the FIRST sub-step shown. A live Interact click re-evaluates the
    # hidden formulas, so click-to-build is unaffected.
    dc_fixup = ''.join(
        f'{v}.set_attribute("dynamic_attributes", "step", 1.0)\n'
        f'{v}.definition.entities.grep(Sketchup::ComponentInstance).each_with_index {{ |c, i| '
        f'c.set_attribute("dynamic_attributes", "hidden", i == 0 ? 0.0 : 1.0); c.visible = (i == 0) }}\n'
        for (v, n) in dc_info)

    tags_ruby = '\n'.join(f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'

    # Scenes: for phase N show Context + the CURRENT phase's clickable geometry + every PRIOR phase
    # as built context (DC phases → their static tag; flat phases → their step tags).
    def scene_tags(N):
        vis = ["Context"]
        for pk in SCENE_PHASES:
            if pk > N:
                continue
            ptags = [tag for (p, _s, tag, _l, _b) in STEPS if p == pk]
            if pk == N:
                vis += ptags                       # current phase: clickable DC (or flat) tags
            elif pk in DC_PHASES:
                vis.append(static_tag[pk])         # prior DC phase: static built copy
            else:
                vis += ptags                       # prior flat phase: its step tags
        return vis
    scenes = [(PHASE_NAMES[pn], scene_tags(pn)) for pn in SCENE_PHASES]
    scenes_ruby = '[' + ', '.join(
        '["%s", [%s]]' % (n, ', '.join(f'"{t}"' for t in tags)) for n, tags in scenes) + ']'

    sf_meta = draw.sketchfab_meta_ruby(SF_TITLE, SF_DESC, draw.model_uid("construction"), SF_TAGS, force_name=True)

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Construction Sequence", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
# ── Tags (one per build step) ──
{tags_ruby}

# ── Steps (each on its own tag, drawn in install order) ──
{body_ruby}

# ── Drop the external evap cooler UNIT + its cord (ov.electrical() draws them) — not part of
#    the container construction. The panel provisions (Fuse E, Cct-E GFCI outlet) stay.
model.definitions.each {{ |d| d.entities.grep(Sketchup::Group).each {{ |g| g.erase! if g.valid? && g.name =~ /Evap Cooler|cooler cord/ }} }}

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

# ── Camera: one shared iso, framed on the whole container ──
model.layers.each {{ |l| l.visible = true }}
bb = model.bounds
ctr = bb.center
dir = Geom::Vector3d.new(0.72, -0.7, 0.5); dir.normalize!
eye = ctr.offset(dir, bb.diagonal * 1.5)
model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
model.active_view.zoom_extents

model.commit_operation

# Register the phase click-to-build DCs with the Dynamic Components engine so the Interact tool
# drives them (skipped silently if the DC extension isn't loaded).
if defined?($dc_observers) && $dc_observers.respond_to?(:get_latest_class)
  cls = $dc_observers.get_latest_class
  if cls
{dc_redraw}  end
end

# Re-assert the fully-built default: rest EVERY phase DC at step 1 (only its first sub-step drawn).
# The ANIMATE redraw can leave a DC — especially the LAST one redrawn — at its end step.
{dc_fixup}

# ── Cumulative phase scenes — created AFTER the fixup so each scene captures the step-1 RESTING
#    state (else a phase's scene restores every sub-step visible — e.g. the drum showing at Phase-5
#    open instead of on the 5.3 click). ──
{scenes_ruby}.each {{ |name, tags|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  page = model.pages.add(name)
  page.use_camera = true
}}
# open on the LAST scene (the whole build: prior phases ghosted, the final phase live) — every tag on would
# stack each phase's live first step over its own ghost, and Sketchfab exports what is visible
model.pages.selected_page = model.pages[model.pages.count - 1]
{{ success: true, model: "Construction Sequence",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate the TBS-001 phased construction model")
    parser.add_argument("--save", action="store_true", help="Write Ruby to src/models/construction.rb")
    parser.add_argument("--send", action="store_true", help="Send to the ACTIVE SketchUp doc (clears it first — open a NEW doc)")
    args = parser.parse_args()

    ruby = generate_ruby()

    if args.save:
        out = os.path.join(os.path.dirname(__file__), "construction.rb")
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
