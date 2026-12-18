<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
---
name: Tidy labels
description: The repeatable "tidy labels" pass for one diagram/generator — runs the static fixer (tidy_labels.py) for the source-detectable rules, then a rendered crop-zoom pass for the visual rules in skill_label_placement.md, auto-applies both, regenerates, and shows before/after. Invoke when asked to "tidy labels on <diagram>" or before shipping a new/edited diagram.
type: feedback
---

**What this automates:** the round-trip that used to be "I draw → the user hand-fixes labels → I extract a rule." Given one diagram (or its generator), it applies the label-placement rules and shows the result. It has two halves because the rules split two ways — **source-detectable** (deterministic, `tidy_labels.py`) and **visual** (needs a rendered look, done by you). Read `skills/skill_label_placement.md` first — that's the rule set; this skill is the *procedure* that applies it.

**Mode:** auto-apply + show. Apply the safe static fixes and the confident visual fixes, regenerate, then present the before/after render and a summary for review — don't stop for approval on each edit.

**Scope discipline:** one diagram/generator per pass. Regenerating a generator rewrites *its* PNGs only; `git checkout -- docs/assets/` any PNG you didn't intend to change (generators that share an output, render-noise). Always drive matplotlib with `python3`.

---

## The pipeline

### 1. Static half — `tidy_labels.py`
```
python3 src/generators/tidy_labels.py --check <generator.py>   # see findings
python3 src/generators/tidy_labels.py --fix   <generator.py>   # auto-apply the safe ones
```
`--fix` auto-applies, offset-free and formatting-preserving:
- **DIM range-suffix** — strips a redundant `(X=a–b)`/`(Yd=…)`/`(Z=n)` from a `draw_dim_*` label (the extension lines already show the span — P7).
- **DIM unit-less** — a bare `f"{expr}"` `draw_dim_*` label → `f"{expr}mm"` (P7).

It **flags** (does not touch) the ones that need judgement — carry these into the visual pass:
- **LEADER range-suffix** — a `(X=…)` on a leader may be a legit part id; decide per case.
- **LEADER spec-sheet** — a ≥3-line leader; move secondary specs (material, size, profile) to the notes block (P1).
- **NOTES hand-wrapped** — a notes list with `"   "` continuation items → pass logical one-string notes + `wrap=` (P8). **The highest-frequency notes fix by far — give every `draw_notes` an explicit `wrap=` and let it break the text; don't hand-wrap with leading-space continuation strings.**
- **DIM label-literal** — a dimension baked into a label string (`Ø900`) whose value == a `tbs_constants` value → rewrite as an f-expr (`f"Ø{DRUM_D}"`) so it can't go stale. This is the string-embedded hardcode `lint.py`'s numeric-token scan can't see (they complement). Advisory — same distinctive-value filter as lint, so a coincidental match (a Ø matching an unrelated coord) is on you to dismiss.
- **ARCHAEOLOGY label** — a `RETIRED`/`for reference`/`superseded` callout on retired geometry → delete the label **and** the ghost geometry it names (current design only; history → changelog).

**What the helpers now do for you (2026-12-17 — automated from two weeks of "Tidy labels" commits):** a review of 48 commits found ~45% were leader-text nudges, ~23% dimension `offset` tuning, ~8% notes `width`/`wrap`/`spacing` re-tuning and ~6% page-frame fixes. Three of those classes are now handled at draw time and no longer appear in a tidy:
- **Dimension label gap** — `draw_dim_h/v` place the label `DIM_LABEL_GAP_PT` off the line and draw `DIM_TICK_PT` end ticks, both in points. There is no `offset=` argument; the label never touches its line and never drifts as the scale changes.
- **Notes wrap** — a `draw_notes` with a `width` word-wraps every note to that width *as measured on the page at draw time*, floors the line pitch at the font's line height, and grows the border to fit. Pass logical one-string notes; `wrap=` only matters for a borderless block.
- **Sheet frame** — the title block sizes itself at draw time: it widens to span everything on the sheet (never narrower than its axes) and drops below the lowest content, so no label hangs past the frame and nothing sits behind the block. The drawing scale never changes; the page grows. (Moving the labels in by widening the view limits was tried first and rejected — it shrank the drawing against its text and collapsed a tall sheet.)

### 1b. Render-based half — `--overflow` (automates the "off-frame / collision" check)
```
python3 src/generators/tidy_labels.py --overflow <generator.py>                  # render + measure
python3 src/generators/tidy_labels.py --overflow --leader-cross <generator.py>   # + leader lines through labels
```
This RENDERS every sheet (monkeypatched `Figure.savefig`, no files written) and measures each text bbox against the figure canvas, the sheet frame, the drawing and its neighbours — after the title block has sized itself and the notes have wrapped, so what it lists is what they could not fix. It reports, in priority order:
- **OVERFLOW** — a label off the canvas **LEFT/RIGHT/TOP/BOTTOM** by >`--tol`% (default 2; a `bbox_inches="tight"` save can't clip, so those sheets skip this scan). This is the deterministic version of the "leaders over-reach — pull the end IN" work in step 3 — fix each by shortening/relocating the leader, wrapping the label narrower, or (for a notes line off the right edge) narrowing the notes `width`/`wrap`.
- **CROWDED** — two DIFFERENT labels whose **text** boxes overlap ≥60% of the smaller (`--no-collisions` to skip). A `leader()` label is measured on its text alone — the leader line/arrow is not label ink, so a leader merely passing near another label is not CROWDED. What remains is real: labels stacked on one spot (often one hidden under another's white `lbl_bg` box or a balloon). A multi-line label's whitespace can still over-report — confirm on the crop-zoom.
- **OUTSIDE-FRAME / ON-TITLE-BLOCK** — a label past the title block's left/right edge, or over the title block. Guards: the block sizes itself to the sheet, so either means a sheet built without `title_block` or with artists added after it was drawn.
- **NOTES-OVERRUN / NOTES-ON-GEOM** — a notes line still wider than its box (one unbreakable word), or a notes box drawn over outline ink — move the block to a clear margin (P8).
- **ON-GEOMETRY** — heavy solid outline ink (lw ≥ 1.0) through the core of a label. Move it to white space, or mask it with `lbl_bg=True` when the frame is full (P9).
- **ARROW-X** — a short dimension's outside arrow running through a label.
- **LEADER-X** (opt-in, `--leader-cross`) — a leader line running through the inner 60% of another label's text (a graze of the edge doesn't count). Fix by re-routing the leader or moving the crossed label.
- **DENSE** — text covers more than `DENSE_FRAC` (22%) of one view: split the view into its own axes before nudging (P12 density budget).

**`--suggest` / `--apply` — the nudge loop, automated.** `--suggest` searches a clear spot for every flagged *leader* label (inside the frame, clear of other labels, notes boxes and outline ink, its leader crossing no label; least move plus shortest leader wins) and prints the call's `file:line` with the new `(x_txt, y_txt)`. `--apply` writes them into the source where that is unambiguous — one label per call line, a position the wrapper passed through unchanged, and an argument that is a number, `expr ± number` (the literal absorbs the shift) or a plain expression (`LX` → `LX + 22`); everything else is printed and skipped. Re-render and crop-zoom after an `--apply`: the search knows the boxes, not the reading order.
```
python3 src/generators/tidy_labels.py --overflow --leader-cross --suggest <generator.py>   # print clear spots
python3 src/generators/tidy_labels.py --overflow --leader-cross --apply   <generator.py>   # write them in
```

Run it before the manual crop-zoom: it hands you the exact labels to fix, so step 3 is spent on *judgement* (which clear pocket, which side) rather than *hunting*. Re-run after fixes until the OVERFLOW list is empty (or every remainder is a deliberate margin note). It needs matplotlib (the activated venv).

### 2. Regenerate
```
python3 src/generators/<generator.py>
```

### 3. Visual half — render, crop-zoom, apply (this is the part that used to be the "Tidy labels" commits)
Open the PNG and **crop-zoom every label cluster at 2.5–3×** (PIL crop — never judge from the full-frame thumbnail). Walk `skill_label_placement.md`'s self-review gate; the recurring, high-yield checks, in priority order:

1. **Notes box over the drawing?** (P8) — the #1 issue (`NOTES-ON-GEOM` lists the ones over outline ink). If it overlaps geometry/ghost, move it to a clear margin; if the frame is full, extend the axis (`Z_LO`/`X_HI`/`PAD_*`) to open a band. The text can no longer overrun the border — the block wraps to its `width` at draw time — so a notes fit has two levers: (a) **position** (the `x,y` origin — move it into the clear band); (b) **width**, which trades against height: *widen* to pack each note onto fewer lines and make the block **shorter** (a real tidy widened one block `2400→3600` to lower it out of a collision), or *narrow* it where the column is tight and pay for it in height. `spacing` only matters above the font's line height.
2. **Title block** clear of the diagram and notes? (P12)
3. **Leaders** each shortest into the *nearest clear pocket*, tip on the specific material edge, crossing the fewest bodies (P1/P3). Sweep the opposite side before keeping a long one. In practice the machine-placed targets **over-reach** — default long throws that sail past the nearby white space — so most of a tidy is **pulling label ends IN** to land just clear of the feature/neighbours (a real tidy trimmed leader throws `250→200`, `300→150`, `700→575`); occasionally push one **further OUT** to reach a genuinely clear pocket when the near side collides. "Shortest" means *shortest that clears*, not shortest possible.
4. **Text on a hatch/ghost/fill** → opaque white box: **`lbl_bg=True`** on a `draw_dim_*`/`leader` (the shared `tbs_drawing.LBL_BG`), or `bbox=tbs_drawing.LBL_BG` on raw `ax.text` — not just high zorder (P9). **A clear pocket beats the box** — move the label into white space if you can; reach for the mask only when the frame is full (on spray-bar the real fix was to relocate the leader *and* drop the box).
5. **Dimensions** on the open side (`right=`/`above=` toward white space — page sides, also on a mirrored axes), no `<30mm` gap dimensioned between extension lines (P7). The label gap is fixed in points; in a **dense dim chain keep `fs` uniform** — a mixed stack reads as misalignment.
6. **Collisions / clipping** — labels overlapping each other or running off the frame (**auto-surfaced by `--overflow` in step 1b** — resolve every OVERFLOW / OUTSIDE-FRAME; run `--suggest`/`--apply` for the leader ones; confirm each CROWDED on the crop).
6b. **Density** — if a view keeps needing nudge rounds, or `--overflow` reports DENSE, stop nudging and split the view into its own axes (P12). Film-plane F5/E6 each took several nudge rounds before being split; split on the first sign.
7. Resolve the **flags** from step 1 (spec-sheet leaders → notes; hand-wrapped notes → `wrap=`).
8. **Content riding along** (a tidy is where these surface). Not placement, but caught in the same crop-zoom: a **hardcoded dimension** in label text that should be an f-expr (`--check` flags the ones matching a constant — the `Ø900`→`f"Ø{DRUM_D}"` class); a stale **`SHEET N` cross-ref** after a renumber; **drawn archaeology** — retired/ghost geometry + its `RETIRED`/"for reference" label — to delete (current design only). See `skill_diagram_structure.md` "Drawing content"; cross-ref `check_consistency.py` for constant-drift.

### 4. Re-render and verify
Regenerate, crop-zoom the same clusters again. Fix-then-eyeball — never ship the "final" unlooked-at.

### 5. Show + commit
Present a before/after crop (or the full render) and a one-line summary of what changed. Commit the generator + only its regenerated PNG(s):
```
git add src/generators/<generator.py> docs/assets/<its-pngs>.png
git commit -m "tidy labels: <diagram> — <what changed>"
```

---

## Notes
- The static tool is a *floor*, not a ceiling — most of a real tidy is the visual pass. Don't skip step 3 because `--fix` reported "0 flagged."
- If the visual pass keeps hitting a pattern the static tool *could* catch deterministically, add a rule to `tidy_labels.py` (and cross-reference it in `skill_label_placement.md`) so the next pass gets it for free — that's how this pair improves.
- This does not replace `lint.py`/`check_consistency.py`; run those separately for constant/cascade drift.
