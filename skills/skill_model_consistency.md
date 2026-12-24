<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
---
name: model-consistency
description: Find and fix drift between the 2D diagram generators, the 3D SketchUp models, and the reports — failure-mode taxonomy, the check_consistency.py audit, and a judgment checklist
metadata:
  type: reference
---

## Purpose

The 2D diagrams (`src/generators/`), the 3D models (`src/models/`), and the
reports (`*.md`) describe the same machine three different ways. They drift.
You **cannot** diff a PNG against a `.skp`, but nearly every real anomaly traces
to one of five root causes — four of which are mechanical. Run this audit after
any geometry/design change, and whenever you're asked "does diagram X match the
3D model?"

**The governing rule:** *geometry lives only in `tbs_constants.py`. Everything
else — every generator, every model builder, every report — references it.* A
dimension written as a literal anywhere else is a latent stale value.

## The five failure modes (from real anomalies)

| # | Cause | Examples we hit | Caught by |
|---|-------|-----------------|-----------|
| 1 | **Hardcoded value** that should read a constant (label/comment/literal) | `Ø750mm` labels, `# = 375mm`, `Yd 806–1556`, `$1,200` drum cost | CHECK A |
| 2 | **Drawing logic didn't follow a design change** (shape, projection, presence of a feature) | 4-fin drum after it went finless; face-on fan vs horizontal axis; un-notched "fork" plate | CHECK D + judgment |
| 3 | **Change applied to one side only** (2D or 3D, not both) | zip-tie loops & top shelf in 3D only; aluminum colour; weight pin; spray-bar carriage, pivot corner, far joint, half-lap, drum cap joint | CHECK C + B; commit: *part views* gate + *one-sided* warning |
| 4 | **Doc / number staleness** | weights, costs, passage 625→555 | CHECK A |
| 5 | **Latent duplicate** — a constant nobody uses, or a bare literal equal to a constant's *current* value (matches today, the inverse of #1, waiting to drift) | 2D `N_NOZZLES = 26` vs computed `SPRAY_BAR_N_NOZZLES`; `PANEL_H = 2060` vs unused `EQPANEL_H` | CHECK E + `--literals` |
| 6 | **Divergent 3D builder** — a component re-implemented in >1 model (a copy, not a shared call) that can silently drift; worst when the copy uses a *different* label | overview re-drawing a sub-model's bracket; a relabeled same-part copy | CHECK G |

## The audit tool

```bash
python3 src/generators/check_consistency.py          # CHECK A–G
python3 src/generators/check_consistency.py --scan 750,375,1606   # hunt specific old values
python3 src/generators/check_consistency.py --literals           # latent duplicates (noisy)
```

**CHECK A — stale-value scan (the money check).** Recovers every *prior* value of
a changed constant (from `git log -p tbs_constants.py` and inline `was N`
comments), then flags those values appearing in **labels and comments** across
generators, models, `.rb`, and docs. It deliberately skips bare code literals
(a `W+750` offset is almost always coincidental) and skips lines that read as
history (`was`, `replaces the failed`, `rev N`, …) — those are *correct* and must
not be "fixed." Triage each hit: a current dimension that merely equals an old
value (e.g. an `1800mm` person height when `FAN_B_H` used to be 1800) is a false
positive; a label/comment describing the *changed* component is real drift.

**CHECK B — import asymmetry.** For each paired (2D generator, 3D builder), the
constants imported by one side but not the other. Often benign (different views
need different constants), but a *geometry* constant on one side only is worth a
look. Ignore `C_*` colours and `DIAGRAMS_DIR`.

**CHECK C — git divergence.** Commits touching the 3D builder but not its 2D
generator (and vice versa) since they last moved together. A 3D-only commit that
changed geometry/features is the classic "updated one side" drift — this is
exactly how the spray-bar zip-tie loops were found. Read the commit subjects: a
"fix"/"add"/"reflect" on one side with no twin on the other is the signal.

**CHECK D — part/label inventory.** The 3D `ruby_*` part names vs the 2D drawn
labels, side by side. Wording differs, so this is an eyeball aid, not a diff: a
3D part with no plausible 2D counterpart (or vice versa) is a candidate feature
gap. (`Carriage Plate L/R` in 3D vs a single un-notched plate in 2D was this.)

**CHECK E — dead constants (the inverse-drift seedbed).** Constants defined in
`tbs_constants.py` but referenced by no generator or model (and not used to derive
another constant). Each is either design intent nobody draws yet, or a value that
will get hand-copied as a literal later and then silently drift. Two remedies:
**wire it in** (import and use it — e.g. `EQPANEL_H` now feeds `panel_layout`'s
`PANEL_H`), or annotate the definition line `# reserved` (a spec/alias/history
value kept on purpose). CHECK E skips any line whose comment contains *reserved*,
so it only nags on genuinely new orphans.

**CHECK F — re-inlined pipe-path copies.** Flags any generator that re-implements the
canonical `tbs_drawing` pipe-elbow geometry inline instead of keeping a thin delegating
wrapper (a copy that drifts from the plumbing skill). See `skill_plumbing_drawing.md`.

**CHECK G — cross-file duplicate 3D emitters (one owning builder per part).** The models
are partial VIEWS of ONE design, so every component must have ONE owning builder each model
*calls* — never a divergent copy. CHECK G mirrors the commit-time emitter ratchet into the
audit, reusing `lint` (no reinvention): **Layer 1** the literal name-match
(`lint._cross_file_emitter_dups` + the `_EMITTER_DUP_ALLOW` allowlist); **Layer 2** the
`_DUP_PAIRS` geometry-equality harness for same-part copies built in different frames/labels
(`accepted` pairs shown as expected-LOD, not drift); **Layer 3** the name-alias net
(`_EMITTER_ALIASES`) so a same part under a DIFFERENT label can't slip the literal match.
When a real duplicate appears, give it one shared builder the models call (or allowlist with
a reason); when a part is legitimately relabeled across models, add an alias group.

**`--literals` (opt-in, noisy) — bare literal == a current constant.** The inverse
of CHECK A: a number hardcoded in a generator/model that *equals* a constant's
value **today**. Matches now, drifts on the next geometry change. Most hits are
coincidental (padding, axis limits, RGB tuples, `/1000` unit conversions, `1800mm`
person heights) — triage by line. The real ones are literals that *position, size,
or label that constant's own feature*: those were `N_NOZZLES = 26` (should read
`SPRAY_BAR_N_NOZZLES`) and the `EQPANEL_X`/`C_LEN` values baked into drawn labels
(now `f"…(X={int(EQPANEL_X)})"`). Not run by default because the signal-to-noise
is low; reach for it when hunting a suspected duplicate.

Findings are heuristics, never failures — the script always exits 0.

## Commit-time safeguards — one change reaches every view

**Rule:** one change updates EVERY view of the part — the 3D builder, every 2D sheet that draws it, the
report, `parts.py` — in the SAME commit. Check a design proposal against the physical part (datasheet /
true geometry) before drawing it. The root cause these catch: each view holds its own typed-in numbers,
and a change reaches some copies but not others. All run in `lint.py` (staged-file based, sub-second
unless a registered view must be regenerated):

| Safeguard | Tier | What it checks |
|---|---|---|
| *part views move together* | GATE | `dependencies.yml` → `part_views:` (part → `model.py::def` builders, `generator.py::def` sheets, PNGs, report). A staged hunk inside any listed def needs every listed PNG staged, or byte-identical when regenerated (index blob compare). Also fails registry rot: a listed def/PNG/report that no longer exists. |
| *one-sided part change* | WARNING | CHECK C on the staged change: a registered part's 3D builder def moved but none of its sheet defs did (or the reverse). Update the other side, or confirm it is unaffected. |
| *literal-geometry ratchet* | GATE | Per file, the count of drawing calls (`ruby_*`, `draw_*`, matplotlib patches, `ax.plot`/`fill`, leader tips, dim extents) fed a bare multi-digit literal may only fall. Strings, style keywords, 0/1/2, single-digit ints and 25.4/90/180/270/360/1000 don't count. |
| *purchased-part gaps* | GATE + WARNING | A purchased part (part_no + supplier) drawn in 3D (part_no in a model source, or a `modeled_const`) needs `modeled_const` naming a `tbs_constants` value and `datasheet="eng-specs/<file>"` that exists (eng-specs/ absent locally = unverifiable, not a gap). The warning lists the gaps; the gate holds the count. |

Baselines: `src/generators/ratchet_baselines.json`. `python3 src/generators/lint.py --ratchet-baseline`
locks in a drop (never raises); `--admit <file>|purchased-part-gaps` raises an entry deliberately (a new
generator, a justified exception) — say why in the commit. Register a part in `part_views:` the moment it
is drawn in 3D and on a 2D sheet (or on several sheets).

**Offline clash check** — `python3 src/models/check_interference.py --offline <model>` regenerates the
model's `.rb` and reads it with `rb_geometry.py` (no SketchUp): the pipe-vs-solid, crossing, butt-corner,
sub-plate, valve, electrical, cable and span passes run as live. Limits: generous boxes for revolves and
un-oriented faces; DC formulas not evaluated; no scenes; the cantilever / film-walkway notch tests fall
back to box overlap; label tips skipped. Advisory only — `--write` (the committed report) needs the live model.

**Solid clash check (all materials, true shapes)** — `python3 src/models/check_solid_clash.py [model]` reads each part's
real shape from the `.rb` (extrusions with their holes, slots and bores) and reports every pair sharing more than ~1mm of
material, whatever the colors. No SketchUp needed; about 10s for all 11 models. Fasteners and pipe runs are left to the
other passes. A lint gate runs it on overview, construction and the subsystem models. Triage each NEW pair: fix it, or add a
line to `src/models/solid_clash_allowlist.txt` with the reason (start it `OPEN:` when it is a real clash waiting for a
decision, and put it on `docs/TODO.md`). The depth is to the nearest surface: a 3mm sheet passed right through reads 1.5mm.

## Readability seam audits (`check_interference.py --solids / --pipes`)

A separate class of defect from drift: two distinct parts that render as **one fused piece** because no
seam line shows between them. This is a *drawing* problem (the geometry is intentional), not a clash, so
it lives in the interference tool's two READ-ONLY, advisory passes against the **live** model:

```bash
python3 src/models/check_interference.py --solids   # same-color solid<->solid interpenetrations
python3 src/models/check_interference.py --pipes     # pipes driven THROUGH a thin surface slab
python3 src/models/check_interference.py --seams      # both
```

**`--solids`** lists SAME-color solid pairs that interpenetrate on all three axes (a member run
*through* another — a butted joint only touches on one axis, so it doesn't flag) above a volume
threshold, sorted by overlap. It tags each `weld` or `BUTT?` (the latter when one part is a
cleat/plate/bracket/tab/gusset/saddle/hanger — a bolted connection). **`--pipes`** lists pipes whose
centerline crosses the FULL thickness of a panel/wall/plate and emerges the far side with no drilled-hole
seam.

**The convention (semantic, not geometric — you must triage each hit):**

- **Welded / cast / formed joints MAY overlap** — a weld fuses the members, so a continuous read is
  *correct*. Leave them (a U-rail's web+flange are one formed channel; a frame corner weld; a post
  welded to its foot plate). Fasteners sunk into the parts they clamp are likewise correct (excluded
  from `--solids` by name).
- **Bolted / cleated / drilled joints must BUTT** — the member ends at the mating face so a seam shows.
  A backing plate bolted behind a rail, a cleat bolted to a beam, a bar bolted (not welded) to a post:
  end it at the face, don't run it through.
- **A pipe through a surface** gets either (a) a short collar/grommet ring drawn at the face (the visible
  hole + seam), or (b) the pipe split at the surface so each side butts it.

Not an auto-fix — "Intersect Faces" everywhere over-draws and mangles the generated geometry. The passes
are a review list; the fix is a generator edit (butt the member / add a collar) then a re-send.

## Judgment checklist (what grep can't see — failure mode 2)

For the component under review, open the 2D sheet(s) and the 3D model and confirm:

- [ ] **Projection / axis.** A face-on circle in a *plan/section* implies a
      vertical axis; a horizontal-axis part must read **edge-on** in that view.
      (The fan sheets drew the axial fan face-on in a section — wrong.)
- [ ] **Feature presence.** Every distinct 3D feature (a fork notch, a shelf, a
      clamp, zip-ties, a seal) appears in at least one 2D sheet, and vice versa.
- [ ] **Shape, not just label.** If a 2D label says "NOTCHED" / "C-shell" /
      "no fins", the *drawing* actually shows it (the fork plate was labelled
      notched but drawn solid).
- [ ] **Material / finish.** Colour and callouts agree (2D aluminium vs a
      steel-toned 3D drum).
- [ ] **Orientation / mirror.** End-wall views, near/far, exterior/interior all
      point the right way.

## When you find drift

1. **Fix at the source.** If a literal should be a constant, replace it with the
   constant reference so it can't drift again (e.g. `f"Ø{DRUM_D}mm"`, not `"Ø900mm"`;
   import the computed `SPRAY_BAR_N_NOZZLES` rather than re-typing `26`). For a dead
   constant (CHECK E), either wire it in or mark its line `# reserved`.
2. **Keep history notes.** "Replaces the failed Ø750 / 4-fin drum" and dated
   `Redesign basis (rev N)` blocks are correct — leave them.
3. **Regenerate + verify visually.** Re-run the generator; read the PNG. For 3D,
   re-send to SketchUp and confirm in the window.
4. **Cascade per CLAUDE.md.** A geometry/material/spec change updates the report
   parts list, `master-shopping-list.md`, `project-cost-breakdown.md`, and
   `component-dependency-map.md` in the same commit; re-run every model that
   contains the affected component.

See also: [[skill_diagram_structure]], [[skill_label_placement]],
[[skill_plumbing_drawing]], and `component-dependency-map.md` (the 2D↔3D index).
