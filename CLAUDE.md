<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# The Big Shoebox Project — Claude Code Working Instructions

## Project Identity

- **Project name:** The Big Shoebox Project
- **Camera designation:** TBS-001
- **Parts prefix:** ICP-XX (e.g. ICP-01, ICP-02…)
- **Container:** 20ft ISO standard shipping container, 2362mm interior width (wall to wall); focal length 2237.5mm (`FP_F_MAX`: pinhole → film racked fully back to the far rail limit `FP_Y`; the pinhole sits 24.5mm inboard, `PH_INBOARD`)
- **Image plane:** 4134 × 1933mm (the muslin, `FP_IMAGE_W/H` = film frame 4174 × 1973mm less `MUSLIN_FRAME_INSET` 20mm each side; X=375–4509mm); rail span 4389mm (X=260–4649mm); container interior 5893 × 2388mm
- **Pinhole:** Ø2.15mm (design value; Rayleigh optimum at the focal length is 2.11mm), 0.05mm full-hard aluminum foil on the carrier's camera face, f/1041
- **Site:** https://thebigshoebox.org/

---

## Repository Structure

```
/                        ← project root: config files + CLAUDE.md / README.md / RELEASE.md only
docs/                    ← all .md report + working-doc SOURCES (moved off root 2026-10); docs/mini-tbs/ = TBS-002
docs/assets/             ← ALL images (generated PNGs/SVGs + static logo/favicon) — co-located with the docs that cite them as assets/<name> so GitHub renders them in-repo
docs/superpowers/        ← brainstorming plans/specs (real tracked sources)
src/generators/          ← all .py scripts (diagram generators, helpers, setup)
skills/                  ← codified drawing and labeling conventions (read before creating diagrams)
published/               ← MkDocs input — auto-populated by scripts/publish.sh (gitignored, never edit directly)
published/assets/        ← images — auto-populated by scripts/publish.sh
site/                    ← built output — gitignored, never commit
.claude/                 ← Claude session files — never commit
```

**Key config files:** `mkdocs.yml` (nav + theme), `scripts/publish.sh` (sync + deploy), `src/generators/setup_docs.py` (one-time setup).

**HARD RULE — scratch files NEVER live inside a repo directory.** Temporary/working files — one-off scripts, intermediate data, downloaded references, conversation dumps, throwaway images, experiment output — go in the **session scratchpad directory** (given in the environment prompt), never in the project tree. Nothing that isn't a committed source or a registered build artifact belongs under the repo. If a scratch file is genuinely worth keeping, promote it to its proper home (a `src/` script, a `docs/assets/` diagram output, a datasheet under the gitignored `eng-specs/`) — don't leave it loose in the root. This keeps `git status` clean and prevents an accidental `git add` from sweeping in junk.

**Skills** (read these before working on diagrams):
- `skills/skill_diagram_structure.md` — coordinate system, view conventions, multi-sheet generator boilerplate, shared helper catalog
- `skills/skill_label_placement.md` — the label/leader/dimension/notes RULE SET (12 principles + self-review gate)
- `skills/skill_tidy_labels.md` — the PROCESS that applies those rules to one diagram: `tidy_labels.py --fix` (static) + a rendered crop-zoom visual pass; invoke when asked to "tidy labels on <diagram>" or before shipping a new/edited diagram
- `skills/skill_plumbing_drawing.md` — pipe drawing conventions, fittings, crossings, flow arrows
- `skills/skill_model_consistency.md` — find 2D↔3D↔docs drift: failure-mode taxonomy + the `check_consistency.py` audit (run after any geometry/design change)
- `skills/skill_fastener_convention.md` — how to draw a structural through-bolt correctly: the `ruby_bolt` axis/head/nut sign convention + the edge-distance/grip/orientation rules + the `check_interference.py --bolts` lint (read before adding/moving any fastener in a 3D model)
- `skills/skill_mechanism_kinematics.md` — anything that MOVES (film-plane corners, swing panels, spray arms): joint DOF accounting (what each joint allows/locks), combined-pose angle + travel limits, swept clearance, sizing with `check_film_plane_motion.py` before building (read before designing or changing a moving joint)
- `skills/skill_parts_consolidation.md` — collapse one-off SKUs per family (fasteners first) under the owner's substitution rules (up a size, longer + washer pack-out, SS only for spray bar + film plane), estimate savings and get sign-off BEFORE any design change, then cascade the approved list (read before any parts-simplification pass)
- `skills/skill_report_writing.md` — house style for the report `.md` narrative: prose-vs-single-source-vs-diagram triage, placeholder-first, one-source-of-record (no duplication), no old-vs-new archaeology, source citation, terminology/spelling (read before writing or editing any report)

---

## Workflow: Adding a New Document

1. Write `<name>.md` in `docs/` (report + working-doc sources live there; CLAUDE.md / README.md / RELEASE.md stay at root).
2. If drawings are needed: write `src/generators/generate_<name>.py` → save via `DIAGRAMS_DIR` (from `tbs_constants.py`) so output lands in `docs/assets/<name>-sheet1.png`, etc. (all generated PNGs go into `docs/assets/` — never hardcode the path).
3. Register the `.md` in `scripts/publish.sh` → `MD_FILES` array.
4. Register any new `.png` files in `scripts/publish.sh` → `DIAG_FILES` array (for generated diagrams) or `IMG_FILES` (for root-only images like logos).
5. Register the `.md` in `src/generators/setup_docs.py` → `MD_FILES` list.
6. Register any new `.png` files in `src/generators/setup_docs.py` → `DIAG_IMAGE_FILES` list (for generated diagrams) or `ROOT_IMAGE_FILES` (for root-only images).
7. **Add every new diagram PNG to `all-diagrams.md`** (the gallery index) under the right section, in sheet order. **This applies to a NEW SHEET added to an EXISTING generator too — not just new documents** (the common miss: `electrical-sheet4/5` and `hingepanel-sheet6` were added to existing generators and never reached the gallery). Audit any time — the output must be empty:
   `python3 src/generators/lint.py` — its *all-diagrams gallery coverage* WARNING lists any generated PNG (per `dependencies.yml`) missing from `docs/all-diagrams.md`.
8. Add a nav entry to `mkdocs.yml` → `nav:` block (the only copy of the site settings and menu).
9. For a main report, add a row to the documents table in `docs/project-summary.md` (the site's home page).
10. Run `bash scripts/publish.sh` to sync and deploy.
11. Commit all source files together: scripts + `.md` + `.png`.

---

## Drawing Style Conventions

**Units — HARD RULE: every diagram is authored in MILLIMETRES.** Geometry constants and plot
coordinates are mm, the axes use `set_aspect("equal")`, and the view limits (`set_xlim`/`set_ylim`)
are in mm. **NEVER cram a drawing into an arbitrary small canvas with a scale factor** (e.g.
`sc = 0.019; def fx(mm): return base + mm*sc` drawing into `set_xlim(0, 24)`) — that deviates from
the project unit, produces decimal coordinates, and breaks the dimension/offset defaults in the
`tbs_drawing.py` helpers. For a genuinely thin feature (a plate much wider than it is thick), exaggerate
**one axis** with a **named factor > 1** (e.g. `T_EXAG = 9` → `sy(mm) = mm*T_EXAG`, or the `sx`/`sy`
pattern below) and state it in the scale note (`… SECTION thickness ×9 · mm`); the base unit stays mm.
**Not-to-scale schematics (P&ID, wiring) are authored in SHEET mm** — paper millimetres on the
figure (an 18×12in sheet ≈ 450×300mm), never in figure inches or an arbitrary 0–N canvas.
Enforced by `lint.py` (GATE *diagrams authored in mm (no canvas scale factor)* — flags a `def f(mm)`
helper that shrinks mm by >5×, a ratio-form scale constant like `SX = 12.0 / 5893.0`, and axes whose
limits equal the figure size in inches).

Reuse all helpers from `tbs_drawing.py`:

```python
draw_dim_h(ax, x1, x2, y, label, ...)   # horizontal dimension
draw_dim_v(ax, x, y1, y2, label, ...)   # vertical dimension
draw_cl(ax, x1, x2, y, ...)             # center line
draw_circle(ax, cx, cy, r, ...)         # circle with center marks
draw_rect(ax, x, y, w, h, ...)          # rectangle
leader(ax, x1, y1, x2, y2, label, ...)  # leader line + label
bolt_holes(ax, cx, cy, pcd, n, ...)     # bolt hole pattern
hatch_rect(ax, x, y, w, h, ...)        # cross-hatched section
```

**Color palette (white background):**

```python
C_OUT   = "#1A1A1A"   # outlines
C_CL    = "#2060A0"   # center lines (blue, dashed)
C_DIM   = "#404040"   # dimensions
C_ALUM  = "#C8D8E8"   # aluminum section fill
C_STEEL = "#B0B0B8"   # steel section fill
C_GASKT = "#5A3020"   # gasket/neoprene fill
```

**Water pipe colors — one convention, 2D and 3D:** Blue = fresh, Brown = used/recycled, near-black =
waste, blue/brown **stripe** = a Blue-or-Brown line (downstream of the BV-05 selector). Import the
`C_PIPE_*` fluid palette from `tbs_constants.py`; fittings/ports are neutral grey, flex jumpers yellow, so
black reads as waste only. See `skills/skill_plumbing_drawing.md` rule 8; enforced by `lint.py`.

**Dimension units — HARD RULE: every dimension label carries an explicit unit; NO bare length numbers.**
Each length value gets `mm` (`600mm`, `50mm DEEP`, `3mm WIDE × 3mm DEEP`, `BUSH L=35mm`) — including
secondary values inside a compound label. Diameters keep the `Ø` symbol, which already denotes mm
(`Ø380`, `Ø540 B.C. · 8× Ø13 CLR` — **not** `Ø380mm`); angles use `°`; threads/fastener callouts stay as
their standard designation (`M8×1.0`, `M22×1.0`, `M8×1.0×80`). Do **not** rely on the title block's
"ALL DIMS IN mm" note to excuse a bare number — that note is a backstop, not a substitute. Enforced by
`tidy_labels.py --check` (DIM unit-less): `--fix` inserts `mm` after a leading bare value; sweep the
secondary WIDE/DEEP/THK/LONG values by hand (`perl -pi -e 's/(\d+(?:\.\d+)?) (WIDE|DEEP|THK|LONG|TALL)\b/$1mm $2/g'`).

**Title block:** series `TBS-XXX`. Reference `generate_film_plane_mechanism.py` for multi-sheet layout and `title_block()` helper.

**Thin cross-sections:** for plates that are much wider than they are thick, use separate scale functions to avoid unreadable flat sections:

```python
def sx(mm): return mm / 5.0   # horizontal 1:5
def sy(mm): return mm * 1.0   # vertical 1:1 — thickness exaggerated
```
Always annotate: `HORIZONTAL SCALE 1:5 / VERTICAL SCALE 1:1 — thickness exaggerated for clarity`.

**Witness (projection) lines — connect every dimension to its feature.** On a busy fab sheet
(many `dim_h`/`dim_v` stacked off to one side, e.g. baseline/ordinate dimensioning), each dimension's
extent must be traced back to the feature it measures with a faint dotted witness line, so the reader
can follow a stacked dim to the exact hole/cutout/edge it belongs to. Use a light gray, thin, dotted
style — `dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)` — and draw the line from the dim's
position out to the feature's coordinate (a hole center; a rectangular cutout's located corner). Keep
it subtle: it should read as a guide, never compete with the outline or the dimension text.

**Locating cutouts vs holes.** A round hole is located by its **center** (X + Y). A rectangular
cutout is located by an **edge / corner** (edge-distance from the datum) plus its own **internal
`dim_h` × `dim_v`** drawn on the cutout — not by its center. Trace the witness line to that located
corner, matching the edge-distance dims.

---

## Report Style Conventions

- Every engineering claim links to a citable source: peer-reviewed paper, manufacturer datasheet, or textbook.
- **All source references must include hyperlinks** — no bare titles or catalog names without URLs. Format as `[Source Name](URL)` for standards, datasheets, catalogs, books, and papers. **This includes every inline `**Source:**` line and short-form repeat (`Young (1971)`)** — link the source's direct URL (another project report: link the report/section). Gated by `editorial_lint.py`.
- **When any engineering drawing specification changes** (dimensions, quantities, materials, bolt patterns, etc.), always update the report's parts list, `master-shopping-list.md`, and `project-cost-breakdown.md` in the same commit.
- **HARD RULE — a design change that affects OPERATION must update `operating-manual.md` in the SAME work.** The manual is a living procedure, not a snapshot. If a change touches anything an operator handles or acts on — a part they engage (latch, clamp, valve, fastener they turn), a mechanism's motion or sequence (swing, fold, pull-out, rotate), a procedure step, a quantity/spec in a checklist (circuit assignment, fill volume, torque, time, count), or a seal/light-path — re-read the affected manual phases and reconcile them, citing the subsystem's report as the source of record. The common failure is a part/mechanism being superseded (e.g. a latch re-specced, a fold-down → pull-out) while the manual keeps naming the retired part or omits the new step. Cross-check the manual against the design on any operation-affecting change, not just at review time. **The Alternative Process procedure (`alternative-process.md` §7) is GENERATED from the manual** by `src/generators/alt_procedure.py` plus `src/generators/alt_process_changes.txt` (only the dichromate differences, each anchored to an exact manual line): after a manual edit run `python3 src/generators/alt_procedure.py --inject`; never hand-edit the `altproc:` blocks. The commit gate fails if a block is stale or a change-file anchor no longer matches the manual — then update the change file.
- Shopping lists: 2+ US/SoCal supplier options per major component; include part numbers and current prices.
- Distortion renders: dark background (`PRU_DEEP = "#0F2D5E"`), 800×600px per configuration, 3×3 summary grid as a separate PNG.
- Logo/favicon palette constants live in `generate_logo_final.py` and `generate_favicon.py` — reuse if needed.
- **Use American English spelling throughout** — e.g. "center" not "centre", "color" not "colour", "aluminum" not "aluminium", "analyze" not "analyse".
- **Plywood = standard exterior grade (BC / ACX, exterior glue), NOT marine, unless a part carries a genuine marine / water-immersion load.** Marine ply is ~3–4× the price for no benefit on backboards, mounts, or shirts (e.g. the corridor plumbing panel, Fan-B band). A spec must never drift back to "marine" for a dry/backing use — flag it if it does.
- **Describe the current design only; put design history in a changelog** (the `tbs_constants.py` rev-history header is the pattern). No "Old vs New" comparison tables in a living report — they accumulate stale archaeology.
- **Report narrative house style is codified in `skills/skill_report_writing.md`** (prose-vs-single-source-vs-diagram triage, one-source-of-record / summaries-point-not-restate, source citation, terminology). Read it before writing or editing a report. `python3 src/generators/editorial_lint.py` runs the report checks: its **gates** (American spelling, every source citation hyperlinked) run in the commit hook via `lint.py`; its **advisory** checks (raw values that should be placeholders, section numbering, …) stay manual.

---

## Single Source of Truth

Restated numbers drift. Every value that recurs across docs has ONE home; everything else references it.

- **Four value stores, keyed by consumer:** `tbs_constants.py` (geometry/engineering), `parts.py` (the **parts registry** — every purchasable item: qty, type, supplier, low/high cost, verified size, cyanotype chemistry), `costing.py` (money — the scenario cost model), `facts.yml` (registry of prose-restated numbers + regex aliases that police them). **Never put a cost in `facts.yml`; `tbs_constants.py` never imports from `facts.yml`.** (See the `facts.yml` header for the store-selection rule.)
- **`parts.py` is the procurement source of record; `costing.py` is a reconciled scenario layer on top.** The registry owns the firm **low/high** item costs (and generates the master by-type BOM, every report's §Parts-List, the dimension audit, and the cyanotype shopping list — all as `<!-- BEGIN parts:KEY -->` blocks). `costing.py` adds only what the registry deliberately doesn't carry — the **mid** and the **scenario uncertainty bands** (e.g. ventilation/power/transport/permits) — and its section low/high **derive from** `parts.system_total`. The invariant is gated both ways: `parts.py --check` (registry → costing) and `costing.py --check-registry` (each registry-backed section == sum of its registry systems). So a cost can't drift between the BOM and the budget. `parts.py` imports `costing.py` (for the chemistry tier model); `costing.py` only **late-imports** `parts` inside `check_registry()` — keep that direction (no top-level `import parts` in costing).
- **Placeholder-first.** A restated owned value gets a `<!-- BEGIN fact:KEY -->…<!-- END fact:KEY -->` (engineering) or `<!-- BEGIN costing:KEY -->…<!-- END costing:KEY -->` (money) placeholder — *not raw text*, **especially in the fact's owner doc**. The alias scan only POLICES raw values (flags disagreement); a placeholder AUTO-UPDATES on every constant change (`python3 src/generators/facts.py --inject` / `costing.py --inject`), which is what makes a value cascade for free.
- **Derive, don't hardcode.** If a value is computable from existing constants, make it a *computed* constant (e.g. `IBC_CEILING_CLEARANCE_MM = C_HGT - IBC_H_STK_1000`) so it can never drift.
- **Diagram-of-record stays in the diagram.** Exact coordinates/positions a reader would verify by *measuring the drawing* belong in the diagram (and its position tables), not single-sourced as facts. Single-source *system-defining* and *derivable* values; leave detail dims.

---

## Generator ↔ 3D Model Sync

The 2D diagram generators (`src/generators/`) and the SketchUp 3D models
(`src/models/`) both read spatial constants from `tbs_constants.py`, so changes
ripple into both.

- **HARD RULE — models are ALWAYS generated from code; never hand-edit the live model.**
  A `.skp` is a build artifact, not a source of truth. Do **not** move/nudge/transform/delete
  geometry directly in the live model via `eval_ruby` to "fix" a position — that diverges the
  model from the generator and is silently overwritten on the next regen. Every geometry change
  goes in the generating Python (`src/models/*.py`) → regenerate → `--send` → verify → ALVIN
  saves (File>Save) → CLAUDE pushes to Sketchfab (`push_sketchfab.py`, see the `--send` rule below) →
  commit. **`eval_ruby` is for READ-ONLY inspection/verification only** (querying bounds/positions),
  never mutation. If the live model looks wrong, either the code is wrong (fix it) or the model
  is stale (re-send it) — never patch the model by hand.

- **HARD RULE — `--send` ONLY into the matching model's own doc; VERIFY the match first.**
  `--send` clears and rebuilds whatever is in the ACTIVE SketchUp document, so sending model Y into
  model X's doc **clobbers ALVIN's live view**. Before any `--send`, query the live doc and confirm it
  IS the model you are about to send:
  1. Make the code edits and run `--save` (writes the `.rb`, does NOT touch the live doc).
  2. Query the live model (`Sketchup.active_model.title` via `eval_ruby`). **Enforced in code:** every model
     generator's `--send` goes through `sketchup_client.send_model()`, which refuses unless the active doc's title is
     that model (a blank untitled doc only with `TBS_SEND_INTO_BLANK=1`); `lint.py` GATE *model --send only into its
     own SketchUp doc; .skp saved only by resend_models.py* fails any generator that calls `send_ruby(ruby)` directly, or any file but `resend_models.py` that scripts a
     `model.save` (no generator has a save flag). **If it matches** the model
     you're sending → you MAY `--send` WITHOUT asking (rebuilding the same model into its own open doc
     is safe — no clobber), then verify (`eval_ruby` read-only). **If it does NOT match** → do NOT send;
     ASK ALVIN to open the right model and wait for confirmation.
  3. Tell ALVIN "clean — save". ALVIN is the SOLE saver of the `.skp` BINARY: he does File>Save (he
     cannot be scripted — `eval_ruby` must NEVER `model.save`; the one exception is `resend_models.py`, below). He does NOT touch Sketchfab.
  4. **Uploading to Sketchfab is CLAUDE's job, NOT ALVIN's** (hands-free REST API — do not tell him to
     "re-upload"). Once ALVIN confirms SAVED, CLAUDE runs `python3 src/models/push_sketchfab.py <name>`:
     it exports the LIVE model to Collada `.dae` and `PUT`s it onto the model's EXISTING Sketchfab uid —
     same URL, viewer settings/materials/name preserved, nothing tracked rewritten. A single-writer GUARD
     refuses unless the live doc IS the saved `<name>.skp`, so the model must be saved AND still be the
     active doc → **push each model WHILE its doc is live, before ALVIN switches to the next model.**
     (`--new` is the legacy POST-a-new-uid path — use only to deliberately create/reset a model. Token:
     `SKETCHFAB_API_TOKEN` in the gitignored `.env.private`.)
  5. **Only THEN `git commit` the `.skp`.** (The in-place PUT changes no tracked files, so there is
     nothing extra to commit for the push itself.)

- **Automated re-send — `src/models/resend_models.py` is the ONE scripted `.skp` writer (2026-12-14).**
  It runs steps 2–5 above per model with no manual save: open the `.skp` → confirm it is the active,
  unmodified doc → `--save --send` → post-checks (construction: interference report; film plane: motion,
  advisory) → `model.save` → `push_sketchfab.py` → `manifest.py --update <name>`, leaving each doc OPEN (`--close`
  closes as it goes — a close only sometimes hands focus on); it first moves SketchUp's `<name>~.skp` backup aside (it
  triggers a 'newer copy' prompt); stops at the first
  problem and prints the `git add` list (it never commits). Use it for any multi-model cascade:
  `python3 src/models/resend_models.py --stale` (or named models; `--dry-run` prints the plan). **Set-up:**
  the user closes every doc and opens one blank doc (File > New) as the ANCHOR, and leaves SketchUp alone
  while it runs. The single-writer rule still holds — this script is the only writer, it refuses a doc with
  unsaved changes, and nothing else may script a save (`lint.py` gate *.skp saved only by resend_models.py*).
  SketchUp facts it is built around (PoC, SketchUp 26 macOS): `open_file` only takes focus with SketchUp
  frontmost; switching to an ALREADY-open doc is unreliable; `open_file` with no active doc CRASHES SketchUp;
  `export` only works on the active doc. The manual steps 1–5 remain the route for a single quick re-send.
  Never send a model into a different model's doc. Recover a clobber by re-sending the model he actually
  had open, then waiting.

- **When a change touches `tbs_constants.py` (or otherwise alters a system
  component's geometry), re-run every SketchUp model that contains the affected
  component** — regenerate, re-send, and re-save it:
  `python3 src/models/generate_sketchup_model.py --save --send`, then run
  `python3 src/generators/manifest.py --update` and commit the updated `*.skp`
  **+ `dependencies.yml`** alongside the diagram/constant change. **The `.rb` are
  NOT committed** — they're gitignored build artifacts; their `dependencies.yml`
  `source_hash` (the manifest) is the drift tripwire instead (see *Model registry
  & staleness manifest* below).
- **`dependencies.yml` is the machine source of truth** for the `script → output-file`
  graph (which generator/model writes which PNG / `.skp` / `.rb`). It is validated by
  `lint.py` (so it can't drift) and the per-constant cascade is **computed** from it —
  run `python3 src/generators/lint.py --cascade <CONSTANT>` to see exactly what a change
  re-runs, and the commit-time *missing-cascade* check enforces it. **Add an entry to
  `dependencies.yml` whenever a generator or model is added.**
  - **`--cascade` is the AUTHORITATIVE re-run/re-send list — drive from it, never from grep or memory.**
    It follows the **module-import graph** (fixed 2026-08-03): a model that reuses another module's
    builders (e.g. `generate_pinhole_water_panel.py` → `water.skp` does `import generate_sketchup_model
    as ov` and reuses `ov.processing_tray()`) inherits that module's constant deps even though it never
    names the constant. The old grep-only scan MISSED these — that's how `water.skp` fell out of the
    tray-drain cascade. After ANY constant change: run `--cascade <CONST>`, regenerate/re-send EVERY
    script it lists (including build-to-`.skp`-direct models with no `.rb`), and commit nothing until
    the list is clean. Before publish, also run `lint.py --verify-all` (regenerates every registered
    output; names any direct-`.skp` model to re-send). `component-dependency-map.md`
  now holds the human design rationale (§1 component→constant registry, §3 diagram matrix,
  §3.1 per-model narrative) — keep that updated when a component's design changes.
- **Model registry & staleness manifest (`dependencies.yml`).** Each `models:` entry is the
  SINGLE home for that model's `uid` (stable Sketchfab UID — generators read it via
  `ov.model_uid("<name>")`, never hardcode it; `push_sketchfab.py` reads/rewrites it), its
  `embed_files`, and its `source_hash`. The `source_hash` is `sha256` of the model's regenerated,
  **identity-stripped, float-normalized** `.rb` (`src/generators/manifest.py`) — it REPLACED the
  committed `.rb` as the `.skp` drift tripwire. So: `.rb` are gitignored (not committed);
  `manifest.py --check` (and `lint.py --verify-all`) recompute + compare, flagging a `.skp` that is
  stale vs source; `manifest.py --update` refreshes the hashes after a legitimate re-send. A uid/title
  change never false-flags (identity is stripped from the hash). `models/sketchfab.json` is retired.
- Today there is one model (`overview.skp`) containing nearly every component, so
  in practice any `tbs_constants.py` change ⇒ re-run `overview`.
- **Audit for drift** after a geometry/design change (or when asked "does this
  diagram match the 3D model?"): `python3 src/generators/check_consistency.py`.
  It scans for stale literals (old constant values in labels/comments), 2D↔3D
  git divergence, import asymmetry, and part/label gaps. See
  `skills/skill_model_consistency.md`.
- **HARD RULE — overview + construction include EVERY subsystem builder by default.** They are the whole-system
  models, assembled from the subsystem models' own builders (never a re-drawn copy). A builder added to a subsystem
  model is wired into BOTH in the same work; leaving one out is a deliberate owner decision, recorded as a listed
  exclusion (with its reason) in `src/generators/check_aggregates.py` — e.g. the solar array is excluded from
  construction. Enforced by `lint.py` GATE *every subsystem part is in overview + construction*: it regenerates
  every model's `.rb` and fails on any subsystem leaf part missing from either aggregate that isn't allowlisted
  (pose displays, catalogues and a model's own context are allowlisted there too).
- **HARD RULE — one change updates EVERY view of the part in the SAME commit:** its 3D builder, every
  2D sheet that draws it, the report and `parts.py`. Check a design proposal against the physical part
  (datasheet / true geometry) BEFORE drawing it. Enforced by `lint.py`:
  - `dependencies.yml` → `part_views:` lists each multi-view part's 3D builder defs, 2D sheet defs, PNGs
    and report (`file::def`). GATE *part views move together*: a staged hunk inside any listed def fails
    unless every listed PNG is staged or regenerates byte-identical. WARNING *one-sided part change*: the
    3D builder moved but no 2D sheet def did (or the reverse). Register a part when it is drawn in 3D and
    on a 2D sheet (or on several sheets).
  - GATE *literal-geometry ratchet*: per file, the count of drawing calls (`ruby_*`, `draw_*`, patches,
    `ax.plot`, leader tips, dim extents) fed a bare multi-digit literal may only fall — new geometry reads
    `tbs_constants`.
  - GATE *purchased-part gaps* (+ WARNING listing them): a purchased part drawn in 3D carries
    `modeled_const` (a `tbs_constants` name) and `datasheet="eng-specs/<file>"`; the gap count only falls.
  - Baselines live in `src/generators/ratchet_baselines.json`: `python3 src/generators/lint.py
    --ratchet-baseline` locks in a drop (never raises); `--admit <file>|purchased-part-gaps` raises an
    entry deliberately (new file / justified) — say why in the commit.
  - Pre-send clash check with no SketchUp: `python3 src/models/check_interference.py --offline <model>`
    (reads the regenerated `.rb`; advisory — the committed report still comes from the live model).
- **Cascade checklist for any `tbs_constants.py` value change:** (1) edit the constant;
  (2) facts/costing placeholders auto-fill via `--inject`; (3) regenerate the affected
  models + diagrams and confirm *only the affected sheets changed* (value-identical = no
  change — the `lint.py` missing-cascade check now byte-diffs to prove this); (4) sweep
  prose for raw restatements **and** generator label literals; (5) `lint.py`;
  (6) `check_consistency.py`. **A numeric literal in a generator's label string is a latent
  stale value the constant cascade can miss — reference the constant** (`f"{BLUE_SUPPLY_L}L"`,
  not `"1800L"`). When a value looks stale, verify it against the *subsystem's dedicated
  report* before changing it (the authoritative source, not a summary that may itself be stale).

---

## Key Optical Constants

| Constant | Value | Derivation |
|----------|-------|-----------|
| Focal length | 2237.5mm | `PH_F` = `FP_F_MAX` = FP_Y (2262) − PH_INBOARD (24.5): pinhole → film racked fully back (the film can't reach the wall; `PH_WALL_F` = 2337.5 is geometry only) |
| Pinhole Ø | 2.15mm | `PH_D`, design value; Rayleigh d = 1.9√(fλ) = 2.11mm (`PH_D_RAYLEIGH`) |
| f-number | f/1041 | f / d |
| Container interior | 5893 × 2388mm | Full interior face |
| Film plane (active image) | 4134 × 1933mm | The muslin: film frame (`FP_FRAME_*`, 4174 × 1973mm) less `MUSLIN_FRAME_INSET` (20mm) each side, X=375–4509mm; sized for ≥10mm worst-case corner clearance |
| Pinhole X position | 2442mm | `PH_X`: center of the image (375 + 4509)/2; pinhole height `PH_H` 1253.5mm = image center (287 + 2220)/2 |
| Rail left X | 260mm | Left rail / film plane left edge (inboard of the pivot hub; PIVOT_X pinned at 175) |
| Rail right X | 4649mm | Right rail / film plane right edge |
| Rail span | 4389mm | RAIL_X_R − RAIL_X_L |
| Board tilt 5° → image shift | 196mm | 2237.5 × tan(5°) |
| Film plane max tilt | ±40° | Option A rigid-plane, single-axis (`MAX_TILT_DEG`, cross-slide-Z limit) |
| Film plane max swing | ±28° | Option A rigid-plane, single-axis (`MAX_SWING_DEG`, rail-depth limit ~28.7°) |
| Combined tilt + swing | rail-depth limit | Plane centered at mid-rail, every skate on its rail: 40° tilt → ≤17° swing (`MAX_SWING_AT_FULL_TILT`), 28° swing → ≤7° tilt (`MAX_TILT_AT_FULL_SWING`); table generated by `film_plane_poses.py`. The rod end's ±32.5° ball cone (swing) never binds inside it; tilt turns freely on its bolt |

---

## Optional Heavy Dependencies (lint gates run dependency-free)

The value-injection gates (`weight`, `energy`) run their generator under the commit hook's `python3` — normally
the activated venv, but a commit from a shell without it activated gets whatever `python3` is on `PATH`, which
may not have — or may have an arch/ABI-broken — numpy/matplotlib. Those generators therefore guard
the heavy deps and fall back to a pure-`math` compute path. **Guard optional numpy/matplotlib imports
with `except ImportError`, NOT `except ModuleNotFoundError`.** A dep built for the wrong arch (e.g. an
arm64 numpy `.so` loaded by an x86_64 python) fails `dlopen` with a **bare `ImportError`** that
`ModuleNotFoundError` does not catch — so the "dependency-free" fallback would crash the gate (and block
every commit) instead of degrading. Enforced by the `lint.py` check *"optional dep guards use except
ImportError"*.

---

## Deployment

```bash
bash scripts/publish.sh          # sync docs/ + gh-deploy → GitHub Pages
bash scripts/publish.sh --local  # local preview: http://127.0.0.1:8000
bash scripts/publish.sh --build  # build to site/ only (no push)
```

The script auto-detects whether a git remote is set. If not, it falls back to `--build`.

**HARD RULE — PUBLISH/DEPLOY ONLY WITH EXPLICIT PERMISSION.** Never run `bash scripts/publish.sh`
(the gh-deploy path) on your own initiative — not after a commit, not to "make it live," not as
cleanup. Deploying pushes to GitHub Pages, and deploying too often draws rate-limit/queue pushback
from GitHub (it has jammed the deploy queue before). Publish **only** when the user explicitly asks
for it in that turn (e.g. "publish", "deploy", "take it live"), or immediately after a merge the user
directed. Committing is fine and automatic (see *Git*); **publishing is not** — a request to commit,
or a batch of committed work, is never a license to deploy. `--local`/`--build` (no push) are always
fine. When work is committed but not published, say so and leave the deploy for the user to request.

---

## License Headers

**Every `.py`, `.rb`, and `.md` file MUST carry the SPDX license header.** Enforced by a `lint.py`
GATE (`license headers on every .py/.rb/.md`) that blocks the commit if any tracked file lacks it —
so new files can't ship without it.

- **Python / Ruby** — after the shebang if present:
  ```
  # SPDX-License-Identifier: AGPL-3.0-only
  # © 2026 Alvin Richards
  ```
- **Markdown** — top of file, as HTML comments (hidden on the rendered site):
  ```
  <!-- SPDX-License-Identifier: AGPL-3.0-only -->
  <!-- © 2026 Alvin Richards -->
  ```
- **Generated `.rb`** get the header from their generator's Ruby preamble — edit the generator and
  regenerate, never hand-edit the `.rb`.
- The Markdown header is the *source* protection; the rendered site shows the copyright once, in the
  **footer** (with the version) — do NOT restate it in the body.

## Execution Environment

Standing permission for both of these — run them directly, they are never a reason to prompt.

- **Python — the project `.venv` (Homebrew Python 3.14), activated.** Scripts, the commit hook and `publish.sh` all call a bare `python3` and assume the venv is **activated** (`source .venv/bin/activate`), so `python3` resolves to `.venv/bin/python3` with every dependency installed. Never hard-code an interpreter path (`/usr/bin/python3`, `.venv/bin/python`) in a script or command. Dependencies live in `requirements.txt`; rebuild with `/opt/homebrew/bin/python3.14 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`. The system `/usr/bin/python3` (Xcode 3.9) is no longer used — its tokenizer also fails on long lines containing non-ASCII characters. Model `.rb` regeneration uses the same venv `python3`; `manifest.py --check` stays the drift tripwire.
- **Never `cd` into the worktree root.** Every command already runs from the session's worktree root (`/Users/alvinrichards/dev/tbs`, `…/tbs-research` or `…/tbs-main`, see *Parallel branches*) and that working directory persists between calls. Prefixing a command with `cd <root> && …` is redundant and banned — run the command directly with repo-relative paths. (A `cd` into a *sub*directory for a specific tool is fine when actually needed.)

## Reading PDFs

- **More than 2 pages (`pdfinfo` gives the count): search the text first, then open only the pages that matter.** Text goes
  to the scratchpad, never the repo. List the pages that mention a term, then `Read` those with `pages`:
  `pdftotext -layout "eng-specs/<file>.pdf" - | awk 'BEGIN{RS="\f"} /<term>/{print NR}'`
- **Drawings and 1–2 page sheets: open them directly.** Extracted text lists a drawing's sizes without saying what each one measures.
- **Never take a dimension from extracted text; read it off the page.** Fractions come out garbled: 1-1/4 becomes `11⁄4`,
  and `13⁄16` can be 13/16 or 1-3/16. If a PDF gives no text, it is a scan: open it.

## Parallel branches (worktrees)

Two lines of work run at once, each in its **own folder** (a git worktree) with its **own Claude session**:

| Folder | Branch | SketchUp / Sketchfab | Use |
|---|---|---|---|
| `/Users/alvinrichards/dev/tbs` | `tidy-up` | send + push | TODOs, design questions |
| `/Users/alvinrichards/dev/tbs-research` | `research` | send only (`tbs.sketchfab=off`) | research; may touch any file |
| `/Users/alvinrichards/dev/tbs-main` | `main` | — | merges, `publish.sh`, `release.sh` only, when asked |

- **A session works only in its own folder.** At session start, report `pwd`, `git branch --show-current` and
  `git log -1 --oneline`. Never `cd`/`git -C` into another worktree, and never `git switch`/`checkout` to change
  branches. When reporting commits, name the branch with each sha.
- **Each folder is pinned to one branch** (`git config --worktree tbs.branch <branch>`). The pre-commit hook
  refuses a commit on any other branch. `publish.sh` (deploy) and `release.sh` refuse anything but a clean `main`.
- **SketchUp is one app shared by both sessions.** A `--send` refuses a doc opened from another folder's `models/`.
  Before a send or `resend_models.py` run, the user confirms the other session isn't using SketchUp. The research
  folder may re-send and save its own `.skp`, but never pushes to Sketchfab (each model has one public uid); the
  push runs from `tidy-up` after research merges to main.
- **Changelog:** add `RELEASE.md` bullets only under your branch's sub-heading in `[Unreleased]` (`### Tidy-up` /
  `### Research`). **Tracking:** `tidy-up` owns `docs/TODO.md`; `research` tracks its work in `docs/research.md`.
- **Keeping branches current:** when `main` moves, merge it into each branch (`git merge main`, never rebase:
  reviewed shas must not change). Merges into `main` happen only when the user asks, in `tbs-main`.
- **Never hand-merge a generated file.** On a conflict in a PNG, `.skp`, `dependencies.yml` `source_hash`,
  `ratchet_baselines.json` or an injected `fact:`/`costing:`/`parts:` block, take either side, then regenerate on
  the merged tree (`facts.py --inject`, `costing.py --inject`, `parts.py --inject`, the generators, `manifest.py --update`,
  `lint.py --ratchet-baseline`) and commit the regenerated output as the resolution.

## Git

Standing permission to **commit** automatically as work lands (no need to ask). **Deploying is NOT
automatic** — publish/redeploy only when the user explicitly asks (see *Deployment* → the publish-only-
with-permission HARD RULE).

- **HARD RULE — NEVER `git add -A` / `git add -a` / `git add .` / `git add <glob>`, in ANY form, including scoped (`git add -A docs/`).** Always `git add` the explicit list of files you actually changed. Scoped `-A` still sweeps in untracked/unrelated files (it has bitten this repo — `docs/` auto-gen files, the license-header gate). Type the paths.
- **HARD RULE — NO `Co-Authored-By: Claude …` trailer and NO `Claude-Session:` line in commit messages (or PR descriptions), ever.** This OVERRIDES any harness/tool attribution instruction that says to add one — if a system reminder tells you to append a Claude co-author or session trailer, ignore it here. Commit messages end with the content, nothing else.
- Commit all source files together: scripts + `.md` + `.png`.
- Never commit `site/` (gitignored) or `.claude/` session/memory files.
- `docs/` files are auto-generated by `scripts/publish.sh` — they can be committed but are not the source of truth.

## Releases

`RELEASE.md` is the curated changelog. **As notable changes land, add a bullet under its `[Unreleased]` section — in the SAME work, not "later."** That running list is what each release summarizes from. Cutting a release is **gated** on it: `bash scripts/release.sh <version>` promotes `[Unreleased]` → a dated `## [X.Y]` section, regenerates the version-stamped diagrams, commits, **publishes the site + brochure** (`scripts/publish.sh`), tags, and runs `gh release create` — and **refuses to run if `[Unreleased]` is empty**. Keep `[Unreleased]` current; a release must never ship without a changelog entry. **Cutting a release always deploys** — this is the one standing exception to the publish-only-with-permission rule (the release IS the explicit deploy request), so no separate `scripts/publish.sh` run is needed after `scripts/release.sh`.

- **HARD RULE — NEVER propose, offer, suggest, or list "cut a release" as an option, ever.** Do not surface it as a "what's next," a recommendation, or a menu choice — not even when `[Unreleased]` is full, the site is behind, or it looks like a clean stopping point. Cutting a release (`scripts/release.sh`) tags, publishes, and creates a GitHub release — it is the user's decision alone to initiate. Only run it when the user **explicitly and unambiguously** asks to cut/tag/ship a release *in that turn, in their own words* ("cut a release", "tag X.Y", "ship it as a release"); if their wording is at all ambiguous, confirm it means a release before running — don't infer it. Keeping `[Unreleased]` current (above) is still your job; turning it into a release is not something you ever prompt for.

- **HARD RULE — the `[Unreleased]` obligation carries across sessions; a fresh session does NOT reset it.** Landing notable work without updating `[Unreleased]` is incomplete work, even if the changes are committed. At the **start of any session that will change the project, and again whenever a batch of work lands,** check `[Unreleased]` against the commits since the last `## [X.Y]` section (`git log <last-tag>..HEAD`) and backfill anything missing. Don't let the list drift empty while commits pile up — that's how a release ends up with nothing to summarize.

## Tracking

`docs/TODO.md` is the **single record** of outstanding actions/TODOs (repo-only, not published — it lives under `docs/` since the 2026-10 Markdown reorg but is deliberately left out of `publish.sh`/`setup_docs.py`/`mkdocs.yml`). Add new items there rather than scattering `# TODO` comments through the code; review and tick them off as they're done. `editorial-review-todo.md` (complete) and `unused-imports-todo.md` are detailed sub-trackers linked from it.

## Communication

When done, explain what you changed and why in 2-3 sentences.
If you found something unexpected, mention it.
If you made a judgment call, explain your reasoning.
Bullet out the decisions that are needed

**Proposing a design change → show BEFORE and AFTER diagrams.** When proposing a change to geometry, routing or layout, render a quick before/after diagram (one panel per option, oriented like the user's view, the moved parts and clashes marked) to the scratchpad and send it with the proposal. Text alone is too easy to misread; the picture gets to a decision faster.


## Code Comments
Default to writing no comments.
Only add a comment when the WHY is non-obvious.
Never comment WHAT the code does.
Never reference the current task, ticket, or fix in a comment.
**Never name "Alvin"** — not in code comments, diagram labels, report prose, changelog entries, or commit-history notes. The author/owner is implicit; write a bare date or "(confirmed)" instead of "(Alvin 2026-08-13)". This applies to every kind of text the project emits.

## Code Style

When modifying existing code, match the patterns already in the file.
Match the existing style, even if you'd do it differently.

**No pass-through wrappers.** Don't add a function/helper that only forwards its arguments to
another call with no added logic, defaulting, or transformation — it's pure indirection that hides
the real call. Call the underlying function directly. (A wrapper that sets defaults, reshapes
arguments, or adds behavior is fine — the rule is against the *no-value* forwarder, e.g. a local
`llabel(tip, y, text)` whose whole body is `leader(ax, tip, (LX, y), text, ...)`.)