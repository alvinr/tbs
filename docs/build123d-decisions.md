<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal: decisions for the build123d conversion on the `research` branch — NOT published. -->
# build123d conversion — decisions for review

Answer each with **Y** (take the recommendation) or **N** plus a word on what you want instead, on its `Answer:` line.
Nothing here has been applied beyond what its *Now* line says.

**Status:** in progress (started 2026-12-24). The summary of what is done is at the end.

## Decisions

| # | Question | Recommendation | Answer |
|---|---|---|---|
| 1 | Use the `bd_warehouse` parts library? | No. Keep the project's own catalog | |
| 2 | Close the gap between the pinhole adapter and the corrugated wall? | Yes: add a closure to the design (tidy-up) | |
| 3 | What thickness and size is the pinhole shim? | Set it from the shim you buy; drawn Ø20 × 0.1mm until then | |

## Details

### 1. `bd_warehouse` parts library

- **Problem:** the released package (0.4.0, on PyPI) accepts build123d 0.12 up to but not including 0.14; this project is pinned to 0.15.0.
  Its main branch on GitHub already accepts 0.14 up to 1.0, so it should work with 0.15.0, but that code is unreleased and has not been run here.
- **Choices:** (a) wait for its next release; (b) pin to one commit of its main branch now; (c) move build123d back below 0.14.
- **What it holds:** 31 of the 42 fasteners in `tbs_constants.FASTENERS` (metric hex, flat-head and pan-head screws, plain nuts, flat washers) and 4 of
  the 9 the drum added. Missing, on its main branch too: nylon-insert locknuts, split washers, weld nuts, self-drilling, wood and sheet-metal
  screws, blind rivets, rivet nuts, and any ball bearing over a 10mm bore. Nothing found says they are planned.
- **Recommendation:** none of these. It covers only the parts the project's catalog already describes in one line each, so waiting does not close the gap.
  Its size tables are still worth reading when a standard part needs checking.
- **Now:** not used. Fastener sizes come from the project's own catalog.

### 2. The pinhole adapter does not close against the wall

- **Problem:** drawn at true size, the Ø240 adapter touches the wall only on the inner flat, which is 72mm wide. The Ø150 cut removes that flat at pinhole height,
  so the two sides of the adapter stand up to 30mm off the wall, and daylight and rain can come in around it. Today's Sheet 3 draws the wall with its axial scale stretched and
  its folds shrunk, which hides this. No report describes a seal there.
- **Choices:** (a) weld two formed closure strips from the adapter's rim to the corrugation; (b) use a square adapter wide enough to reach the next inner flats
  (about 350mm) with foam or sealant in the folds; (c) measure the real container first, then choose.
- **Recommendation:** (a), after measuring where the folds fall at the pinhole. It keeps the adapter and everything bolted to it unchanged.
- **Now:** drawn as designed, with the gap showing in the plan view on the new Sheet 3.

### 3. Pinhole shim size

- **Problem:** the parts registry and report call for an SS-302 shim bonded to the carrier but give neither its thickness nor its outside size.
- **Choices:** (a) take both from the supplier's part; (b) set them now.
- **Recommendation:** (a), and add them to `tbs_constants.py`.
- **Now:** drawn Ø20 × 0.1mm. Nothing else depends on it.

## Errors found in today's drawings and models

Found while converting. None is fixed here: the fixes belong on `tidy-up`.

| # | Where | What is wrong |
|---|---|---|
| E1 | `walkway` model, "Cantilevers" scene | The combined corner plate's beam seat ignores the display offset, so it draws as a 2.3m bar out to X6874. The real corners are right |
| E2 | `walkway` and `overview` labels | "TRANSITION PLATE ×2 (40×500.475×4.762499999999999mm)": unrounded number |
| E3 | `film-plane-mechanism` and `overview` labels | "Film plane 4174 x 1985": the frame is 4174 × 1973mm |
| E4 | `electrical` model, Cct C2 feed | Two cable bends have a 3.5mm radius on a cable drawn 12mm thick, so they cannot be bent as drawn |
| E5 | `water` model, all scenes | The camera asks for a parallel view 52 units tall where a 52° lens was probably meant; the web viewer sizes the view to the parts instead |
| E6 | `pinhole-report.md`, wall aperture section | Says the Ø150 cut clears "the front board's Ø110 scene-side taper bore": the board now has a straight Ø72 bore |

## What is done

- **3D:** all 11 models open in the web viewer with their SketchUp scenes, tags, labels, cameras and click motions, read from each model's own generated script.
  Every part SketchUp draws is there as a solid; none fails or is missing. Labels no longer overlap, and repeats are shown once.
