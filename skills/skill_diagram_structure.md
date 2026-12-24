<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
---
name: diagram-structure
description: Coordinate system, view conventions, multi-sheet patterns, shared helpers, and generator boilerplate for all TBS engineering diagrams
metadata:
  type: reference
---

## Coordinate System

All TBS diagrams use a right-hand coordinate system based on the 20ft ISO shipping container interior:

| Axis | Direction | Origin | Range |
|------|-----------|--------|-------|
| **X** | Along container length (left–right in elevation) | Left wall interior face | 0–5893mm |
| **Yd** | Depth from pinhole wall into container | Pinhole wall interior face | 0–2362mm |
| **Z** | Height above finished floor | Container floor | 0–2388mm |

**Key reference points:**
- Pinhole aperture: X=2399mm, Yd=0, Z≈1194mm (center of active film plane)
- Film plane active zone: X=150–4649mm (4499mm span)
- Walkway deck: Z=75–100mm (varies by section)

All constants live in `src/generators/tbs_constants.py` — never hardcode spatial positions.

## View Conventions

### Interior elevations (looking at pinhole wall from inside)

The standard interior elevation looks at the Yd=0 wall from inside the container. The viewer faces the pinhole wall, so high-X equipment appears on the LEFT. To achieve this:

```python
ax.invert_xaxis()
```

Call this **after** setting axis limits. All drawing code uses normal X coordinates; the axis flip handles the mirror. This convention is used by:
- Combined assembly elevation
- Filter skid elevation
- Pump manifold elevation
- Pinhole wall elevation

### Plan views (looking down)

Plan views show X (horizontal) vs Yd (vertical, Yd=0 at top). Near wall (pinhole) is at the top of the drawing.

### Cross-sections

Cross-sections specify the cut plane in their title. Common cuts:
- **Yd–Z sections**: cut perpendicular to X, show depth vs height
- **X–Z sections**: cut perpendicular to Yd, show length vs height
- **Along-axle sections**: cut along a component axis (e.g., sheet 5 spray bar)

## Shared Helper Libraries

### `tbs_constants.py` — Single source of truth

All spatial positions, dimensions, and colors. Import what you need:

```python
from tbs_constants import (
    C_LEN, C_WID, C_HGT,           # container interior dimensions
    RAIL_X_L, RAIL_X_R,             # film plane rail endpoints
    DIAGRAMS_DIR, SVG_DIR,          # output paths (absolute)
    C_OUT, C_CL, C_DIM,            # drawing palette
    C_ALUM, C_STEEL, C_GASKT,      # material fills
    C_PUMP, C_BLUE_IBC, C_WALL,    # component colors
)
```

Never hardcode positions or colors that exist in `tbs_constants.py`.

### `tbs_drawing.py` — Drawing primitives

| Function | Purpose |
|----------|---------|
| `draw_dim_h(ax, x1, x2, y, label)` | Horizontal dimension line with ticks; label a fixed gap off the line (points) |
| `draw_dim_v(ax, x, y1, y2, label)` | Vertical dimension line with ticks; label a fixed gap off the line (points) |
| `leader(ax, x_tip, y_tip, x_txt, y_txt, label)` | Leader line from component to label |
| `place_label(ax, x, y, label)` | Auto-positioned component label (collision-aware) |
| `register_pipe(x1, y1, x2, y2)` | Register pipe segment for label collision avoidance |
| `reset_label_registry()` | Clear pipe registry at start of each sheet |
| `draw_cl(ax, cx, cy, r)` | Center line cross |
| `draw_cl_h(ax, x1, x2, y)` | Horizontal center line |
| `draw_cl_v(ax, x, y1, y2)` | Vertical center line |
| `draw_circle(ax, cx, cy, r)` | Circle with center marks |
| `draw_rect(ax, x, y, w, h)` | Rectangle |
| `bolt_holes(ax, cx, cy, bc_r, n, d_r)` | Bolt hole pattern on PCD |
| `hatch_rect(ax, x, y, w, h)` | Cross-hatched section fill |
| `draw_notes(ax, notes, x, y_top, spacing)` | Formatted notes block with title; with a `width` it word-wraps to the box on the page at draw time |
| `draw_legend(ax, items, x, y)` | Color legend block |

- **Short dimensions get their arrows OUTSIDE automatically** (ASME Y14.5 / ISO 129): `draw_dim_h` / `draw_dim_v` measure the span on the *page* at draw time; under `tbs_drawing.DIM_ARROW_MIN_PT` (16pt) the two heads would collide, so a short arrow sits outside each witness line pointing in. Tips always land exactly on the witness lines. Leave ~10pt clear beyond each end of a short dim (no text, no neighboring dim crossing). A raw two-headed `annotate("<->")` used as a DIMENSION should call `tbs_drawing.dim_arrows(ax, p1, p2)` instead so it gets the same rule (travel / motion arrows can stay as annotate).
- **Dimension labels and notes are laid out on the PAGE, not in mm.** `draw_dim_h/v` put the label `DIM_LABEL_GAP_PT` off the line with `DIM_TICK_PT` end ticks (there is no `offset=`); `right=`/`above=` are page sides, also on a mirrored axes. `draw_notes` with a `width` wraps each note to that width at draw time and grows its border, so a later limit change can't make text overrun the box. `leader()` returns its annotation and records its call site, which `tidy_labels --suggest/--apply` uses to name and rewrite the line.
- **`draw_dim_h` / `draw_dim_v` / `leader` take `lbl_bg=True`** → an opaque white rounded box behind the label (the shared `tbs_drawing.LBL_BG` style, single-sourced so it can't drift between helpers), for a dim/leader label sitting on hatch / ghost / a filled body. Prefer moving the label to a clear pocket first; use `lbl_bg=True` when the frame is full. (Raw `ax.text` uses `bbox=tbs_drawing.LBL_BG`.)

### `tbs_title_block.py` — Standard title block

`title_block` is the sheet FRAME and sizes itself at draw time (`_TitleFrame`): it spans everything drawn on the figure — every axes and figure text — never narrower than the axes it was called on, and drops below the lowest content, keeping its height. The drawing scale never changes; the saved page (`bbox_inches="tight"`) grows to fit. So no sheet needs limits or `PAD_*` tuned just to keep labels inside the frame or off the title block.

```python
from tbs_title_block import title_block

ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.045])
ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
title_block(ax_tb, "SHEET 1 OF 3",
            drawing_title="ASSEMBLY NAME",
            subtitle="VIEW DESCRIPTION",
            scale_note="SCALE 1:10 — ALL DIMS IN mm")
```

## Labels & callouts — write the code to be hand-editable

Every callout gets **hand-nudged** after generation — that's the "Tidy labels" round-trip. Structure the label code so a human can move ONE label without disturbing a formula or the others (unrolling label loops was the single biggest category of hand-work in the last label sweep):

- **One explicit call per callout.** Emit each label as its own `leader()` / `draw_dim_*` call with **literal, independently-editable text coords** — never a `for`/`enumerate` placement loop or an `ax.annotate` loop over a list. A loop couples every label's position to one expression, so nudging one shifts the rest; the fix repeatedly applied by hand is to unroll the loop into explicit calls. If a batch shares structure, still emit them as separate calls (copy-paste, then tune each).
- **No local label wrappers.** Don't wrap `leader()`/`draw_dim_*` in a per-generator forwarder (`llabel`, `dlbl`, `clbl`) — a pass-through that only reshapes args hides the real coords and blocks a direct nudge (CLAUDE.md "No pass-through wrappers"). Call the shared helper directly; put any default at the call site.
- **Always `leader()` for a callout line — never raw `ax.annotate()`/`ax.text()`+arrow.** Consistent dotted style, and `tidy_labels.py --overflow` can only measure a real `leader()`/`Text` artist. (See `skill_label_placement.md`.)
- **Anchor the tip to geometry, keep the text end a literal.** Prefer a geometry-anchored tip (a component-name list tracking `bb.center`/`bb.max.z`) so it tracks a moved part; the text END stays an explicit literal — that's the coordinate you tidy. (P3.)

## Drawing content — current design only, single-part monochrome

What the sheet shows follows the same house style as report prose:

- **No drawn archaeology.** Draw the as-built only. Never leave retired/superseded geometry on the sheet — no faint "for reference" ghost rails, no `RETIRED`/`(old)` label. Design history belongs in the changelog, exactly as for reports (CLAUDE.md house style). `tidy_labels.py --check` flags a `RETIRED`/`for reference`/`superseded` label string; delete that label **and** the ghost geometry it names.
- **Color: multi-part MAY use color; a single part is MONOCHROME.** A multi-component cross-section or assembly may use the material-fill palette to distinguish parts, but a **single-component dimensional sheet** (one part's fab/dims) is monochrome — white / no-fill + black line art, no ghost fills. (`feedback_color_sections_mono_single_part`.)
- **No hardcoded dimension in a label string.** A number baked into label text (`f"Ø900"`, `"R450"`) silently goes stale when its constant changes — write it as an f-expr against the constant (`f"Ø{DRUM_D}"`). `tidy_labels.py --check` flags a label literal that equals a `tbs_constants` value — the string-embedded case `lint.py`'s numeric-token scan can't see. Sweep label text for stale `SHEET N` cross-refs the same way after any renumber.

## Sheet layout — drawing on top, notes at the bottom

Every sheet reads top-down: **the drawing (views + dims) at the top, the notes block below it, the title block at the very bottom.** Never put a notes block above the drawing. In a single data axes, extend `Z_LO`/`set_ylim` downward and anchor `draw_notes(... y_top=Z_NOTES)` below the lowest dimension; on a multi-panel sheet use `draw_notes_panel(fig, [l, b, w, h], ...)` as a strip just above the title block. (IBC frame Sheets 1–2 were moved to this layout 2026-12-15.)

## Multi-Sheet Generator Pattern

Every diagram generator follows this structure:

```python
#!/usr/bin/env python3
import os, sys
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from tbs_constants import DIAGRAMS_DIR, ...
from tbs_drawing import draw_dim_h, draw_dim_v, leader, ...
from tbs_title_block import title_block

TOTAL_SHEETS = 3
C_BG = "#FAFAFA"
FONT = {"fontfamily": "monospace"}

def _save(fig, stem):
    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    png = os.path.join(DIAGRAMS_DIR, f"{stem}.png")
    fig.savefig(png, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"  {png} saved")

def draw_sheet1():
    fig = plt.figure(figsize=(20, 14))
    fig.patch.set_facecolor(C_BG)
    ax = fig.add_axes([0.05, 0.06, 0.90, 0.88])
    ax.set_facecolor(C_BG)
    ax.axis("off")
    # ... drawing code ...
    # Title block
    ax_tb = fig.add_axes([0.04, 0.005, 0.92, 0.045])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, f"SHEET 1 OF {TOTAL_SHEETS}", ...)
    _save(fig, "assembly-name-sheet1")

def draw_sheet2():
    ...

if __name__ == "__main__":
    draw_sheet1()
    draw_sheet2()
```

**Naming convention:** `generate_<name>_diagram.py` → outputs `docs/assets/<name>-sheet1.png`, `docs/assets/<name>-sheet2.png`, etc. (save via `DIAGRAMS_DIR`, never a hardcoded path).

**Every new diagram PNG goes into `all-diagrams.md`** (the gallery index), under the right
section in sheet order — **including a new sheet added to an existing generator**, not just a
new generator. This is the easiest step to forget (`electrical-sheet4/5`, `hingepanel-sheet6`
slipped because they were extra sheets on existing generators). It's enforced: `lint.py` warns
`all-diagrams gallery covers every generated diagram PNG` for any generated PNG (per
`dependencies.yml`) the gallery doesn't reference. Also register the PNG in `scripts/publish.sh` (`DIAG_FILES`) + `setup_docs.py`
(`DIAG_IMAGE_FILES`) so it syncs to `published/assets/` — see CLAUDE.md "Adding a New Document".

## Scale Functions

Most generators define local scale functions to convert mm to drawing units:

```python
SC = 10.0  # 1:10 scale
OX = 3.0   # origin offset X
OZ = 2.0   # origin offset Z

def sx(x_mm): return OX + x_mm / SC
def sz(z_mm): return OZ + z_mm / SC
```

For thin cross-sections where plate thickness would be invisible at uniform scale, use split scaling:

```python
def sx(mm): return mm / 5.0   # horizontal 1:5
def sy(mm): return mm * 1.0   # vertical 1:1 (exaggerated)
```

Always annotate exaggerated scales in the title block or subtitle.

## Pipe Drawing

`draw_pipe_path()` is defined locally in each generator that needs plumbing (not yet in `tbs_drawing.py`). It draws parallel-wall pipes with fill color and wall thickness. See `generate_filter_skid_diagram.py:285` for the reference implementation.

Pipe color conventions:
- Blue supply system: `"#2979B8"`
- Brown recycle system: `"#8B5E3C"`
- Black/waste system: `"#555555"`

See `skills/skill_plumbing_drawing.md` for detailed pipe crossing and fitting conventions.

## Registration Checklist

After creating a new diagram generator, register its outputs in:

1. `scripts/publish.sh` → `MD_FILES` (if new report) and `DIAG_FILES` (PNG names)
2. `src/generators/setup_docs.py` → `MD_FILES`, `DIAG_IMAGE_FILES`, `INDEX_MD`
3. `mkdocs.yml` → `nav:` block
4. `engineering-diagrams.md` → diagram index table
