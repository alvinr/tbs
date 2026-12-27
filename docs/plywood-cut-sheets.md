<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Plywood Cut Sheets — TBS-001

## 1. Purpose

This document is the **single cut sheet** the buyer and fabricator work
from: every plywood part in one schedule, grouped by grade and thickness so same-stock parts nest on
one sheet.

Geometry-driven dimensions derive from `tbs_constants` and are marked ᴰ on the schedule; the rest
are spec literals. Cost, supplier and SKU live in `parts.py`, keyed on each part's registry entry.
Fabrication detail for a piece (hole positions, edge seal, hinge line) stays on its owning
subsystem sheet; this document is the stock and cut index.

## 2. Schedule

Every plywood cut piece, grouped by stock. The `parts.py` key under each part is where its cost and
supplier live.

![Plywood schedule](assets/plywood-cutsheets-sheet1.png)

## 3. Nesting Layout

A bin-packer nests all pieces of one grade and thickness onto the fewest 4×8 sheets, **mixing
pieces across subsystems**. Every layout is **guillotine-cuttable**: each cut is a straight 90°
edge-to-edge pass. The drawing numbers the cuts (dashed red) in
cutting order and gives the sheet and cut counts. Every piece must fit its space
exactly (no slack), and a 6mm saw-kerf allowance is kept between neighboring pieces, so no piece runs past a sheet edge or
into a neighbor. It minimizes the sheet count first, then the number of cuts. ↻ marks a piece rotated 90° to fit, and
shaded pieces are fixed.

![Plywood nesting](assets/plywood-cutsheets-sheet2.png)

Where small pieces pack into a thin strip, the strip is too tight to read at nesting scale. Sheet 2
shows each such band as one offcut, and Sheet 3 enlarges it with its own numbered cuts, which
continue its stock sheet's cutting order.

![Plywood nesting — bands enlarged](assets/plywood-cutsheets-sheet3.png)

## 4. Stock Sheets

| Sheets | Thickness | Grade | Parts |
|---|---|---|---|
| A–D | 18mm (23/32") | RTD Southern Yellow Pine exterior sheathing ([Home Depot 303564747](https://www.homedepot.com/p/23-32-in-x-4-ft-x-8-ft-RTD-Southern-Yellow-Pine-Wood-Sheathing-Plywood-129323/303564747)) | corridor plumbing panel (rear board, spine, four pump-run side boards — each one sheet with its valve windows routed out), pump-mount shirt, pipe-clip standoff blocks, pinhole-wall backing, pull-out corner apron (fixed base, corner strips, lip battens), Fan-B mount band |
| E | 18mm | UV-coated white hardwood, Swaner ([Home Depot 302874373](https://www.homedepot.com/p/302874373)) | chem-prep shelf board, the EP set (backboard, side lips — the shelf-side one a splash wall — fascia, the MPPT and fan-converter cross-members, battery shelf), cooler stowage base |
| | | **Total** | **5 sheets** |

Sheets A–D are one SKU, so their parts nest together across subsystems. The pinhole-wall backing is
wider than a sheet, so it is cut as two butt-jointed pieces, 690mm and 1,050mm wide. The joint falls between the F-01 and F-02
filter standoffs, clear of every block, standoff and pipe clip, and the two solar rest rails bridge it. Sheet E's UV-white stock yields the
chem-prep work surface, the whole EP ply set and the cooler stowage base: these need only a sealed,
wipeable face, which the UV coating gives — and the EP's shelf-side lip is the splash wall beside the chem shelf, and moving the base here keeps it off the pine sheets. The pine needs four sheets: the corridor rear board runs up to the
rear frame rail (so the Circuit-C busbar mounts on its corridor face) and the Blue valve-station side board is cut here too.
Sheet E is a different finish from A–D, so it cannot cross-nest. All plywood is
standard exterior grade; no part carries a water-immersion load, so none is marine or
pressure-treated.

## 5. Source References

- Cut geometry — [`tbs_constants.py`](https://github.com/alvinr/tbs/blob/main/src/generators/tbs_constants.py) (single source), drawn by
  [`generate_plywood_cutsheets.py`](https://github.com/alvinr/tbs/blob/main/src/generators/generate_plywood_cutsheets.py).
- Cost / supplier / SKU — [`parts.py`](https://github.com/alvinr/tbs/blob/main/src/generators/parts.py) (`timber-ply` registry entries).
- Fabrication detail per piece — the owning subsystem reports: [Plumbing](plumbing-report.md),
  [Electrical](electrical-report.md), [Hinged Light-Trap Panel](hinged-panel-report.md),
  [Chemistry Prep Shelves](chemistry-prep-shelves.md).
