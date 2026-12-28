<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Design spec / scope — NOT a published TBS artifact (not registered in publish.sh). -->

# Chemistry Prep Shelf — Definitive Blueprint Spec

**Status:** **COMPLETE (2D) — 2026-09-07, closed out 2026-10-14.** Design locked; load case + dimensioned fab
sheets (shelf-sheet4/5) + fastener schedule + the full 2D cascade (constants/parts/costing/report) DONE. The
**datum + general-tolerance block is now on shelf-sheet4/5** (2026-10-14) and the four review-opens are resolved
(below); the 3D `shelf()` builder is current in the overview model. Current record = `chemistry-prep-shelves.md`. Follows the
[`ibc-frame-blueprint-spec.md`](ibc-frame-blueprint-spec.md) / `fp-corner-blueprint-spec.md` template:
promote the current arrangement-schematic shelf (`chemistry-prep-shelves.md` + `shelf-sheet1–3`) to a
dimensionally-exact, fabricator-ready package.

**Why now:** the fastener standardization (`fastener-standardization.md`) deferred the shelf's ply-attach
decision (M5×16 CSK into a thin wall) to this round. The round resolves it — and simplifies the whole shelf.

---

## Redesign — locked decisions (2026-09-07)

The schematic shelf was a welded 25×25×3 steel SHS perimeter frame with the ply captive inside it, attached
by M5×16 CSK from the frame underside. This round **removes the steel frame** and makes the **plywood the
primary structure**, with all attachments carried by **pronged tee-nuts in the ply** — the project's ply-mount
standard. This kills the M5 (no thin-wall countersink), removes the welded steelwork + powder coat, and lands
the shelf on the same M6 tee-nut family used everywhere else.

| Element | Decision |
|---|---|
| **Board** | 18 mm UV-coated white plywood (`BPI6WUV2I`), **600 × 225 mm** — chemical-resistant (cyanotype + pH 3–4 citric), wipe-clean, white for visibility. **Primary structure** (no steel frame). |
| **Perimeter frame** | **REMOVED.** The ply carries the load; the frame's only jobs were the lip + the M5 attach, both re-solved below. |
| **Spill lip** | **HDPE, 15 mm proud, all 4 sides** (closed tray). Front + ends: **3/16in × 33 mm strips on the ply edge faces**, underside flush, #6 × 5/8in rounded-head screws sideways into the ply edge. Back lip (butts the hinge leaf): **½in × 15 mm HDPE on the top**, #8 × 1-1/4in flat heads up through the ply on a Sikaflex-1a bead. HDPE is inert in the splash zone but takes no glue — the screws hold it. Offcuts only (no new SKU). |
| **Ply attachment** | **Pronged tee-nuts in the ply underside** (M6, `tnut-m6` standard). No M5 CSK. Wet-zone → M6 hardware in **SS** (a documented splash-zone exception, like the M8 film-plane SS exception). |
| **Piano hinge** | 600 mm **bolt-on** SS piano hinge, supplied **blank** (drill leaves to the tee-nut pitch) — **shelf leaf** machine-screwed (M6 into the ply tee-nut row); **wall leaf** to the ¼in cleat, its row 30 mm below the pin line (the shelf leaf's is 25 mm off it) so that the screw heads clear the board. *(Was weld-on; bolt-on because the ply attaches by tee-nut, not weld.)* |
| **Stays** | **2 × 304 SS chain** — an **M8 eye bolt** (4843T13) threaded into an M8 ply tee-nut at each front corner ↔ an **M8 eye bolt** in the wall's anchor bar (tapped M8) 280 mm above the hinge. Its 18 mm thread finishes flush with the ply underside (the tee-nut carries the thread), so nothing stands proud of the work surface. Length-adjustable by link + quick-link. Tension-only. |
| **Wall side** | Piano-hinge cleat + 2 chain-anchor points bolt to **two flat 5/16in steel pieces welded to the same two wall crests**, a backing plate for the hinge and one 620 × 80 mm bar across both eyes, which stand over hollows (M8×16 over two washers into the plates, tapped M8, the tips ending inside the plates' wall face even with the longest bolt and thinnest washers). |
| **Transport latch** | **Cam latch 4955N11** (L-handle, quarter turn) in a 60 mm piece of 2-1/2 × 2-1/2 × 3/16in steel angle welded under the anchor bar at X1,410 mm; its cam lies over the folded board's edge. |
| **M5×16 CSK** | **ELIMINATED** — the M5 family retires with this round (`fastener-standardization.md`). |

## Load basis

Design load **25 kg** (bottles, cylinders, roller tray, scale, staging), deployed horizontal. Load path:
**18 mm ply in bending** (simply supported: piano-hinge back edge + chain-held front edge, ~225 mm span) →
back edge to the **piano hinge** → front corners to the **2 chains** (tension) → **wall backing plates** →
crest welds. Elements to check (each demand → capacity → SF), in a driftproof `chem_shelf_load.py`:

- **Board bending / deflection** — 18 mm ply, 600 × 225, 25 kg UDL over the ~225 mm hinge-to-front span (SF 44).
- **Chain + shelf-corner tee-nut** — chain angle ≈ 51° (front corner → anchor 280 mm up over 225 mm) →
  tension **~83 N/chain** (chem_shelf_load.py, chain SF 64; corner eyebolt SF 14; wall eyebolt SF 4.8; tee-nut pull-out SF 20).
- **Piano-hinge back-edge reaction** — ~12.5 kg spread over 600 mm; per-tee-nut screw shear/pull-out.
- **Wall backing-plate group** — M8×16 into the tapped plates + crest-weld throat vs the hinge + chain reactions.

## Blueprint deliverables (phases)

1. **Structural validation** — `chem_shelf_load.py` → a computed demand/capacity/SF table into
   `chemistry-prep-shelves.md` §3.3 (replacing the qualitative text), authoritative voice, each cited.
2. **Dimensioned fab sheets** — upgrade `shelf-sheet1–3`: board + lip cut sheet (hole positions for the
   tee-nuts), the hinge + tee-nut row detail, the chain + eye + wall-anchor detail, the 5/16in backing-plate
   plate schedule (1:1, hole Ø/PCD), the transport latch and its steel angle.
3. **Fastener + weld schedule** — the tee-nut/hinge/chain/wall-bolt schedule + the crest-weld callouts.
4. **Datums + tolerances** — ✅ DONE (2026-10-14): a GENERAL-TOLERANCES + datum block on shelf-sheet4/5
   (datum A = board back/hinge edge, B = left edge; tee-nut PCD/pitch ±0.2, backing-plate holes ±0.2,
   deployed-level ±1mm over 225mm), matching the house tol-block style (PDH / IBC / film-plane).
5. **Cascade** — `tbs_constants` (SHELF_* + new tee-nut/chain constants), `parts.py` shelf system (drop the
   25×25×3 SHS + M5 CSK; add tee-nuts + machine screws + SS chain + eye bolts + wall eyes/hooks), `costing.py`
   shelf section, the **3D `chem_shelf()` builder in `generate_sketchup_model.py`** (overview — remove the
   frame, add the chain stays + lip; re-send overview + construction if it reuses the builder), and
   `all-diagrams.md` / `dependencies.yml`.

## Parts — standard-part reuse vs new to source

The whole **ply-side and wall-side** collapses onto hardware already in the registry — the payoff of the
tee-nut decision. Only the chain stays + the bolt-on hinge variant are genuinely new.

**Reuse (no new SKU — bump qty / material-exception only):**
- **Tee-nuts** → `shelf-tnut`, M6 pronged, 6 off (hinge row + 2 spare) + `shelf-tnut-m8`, M8 pronged 98965A106, 2 off (front-corner eye bolts, Ø9.5 hole).
- **Ply-attach machine screws** → the M6 ply-mount screw pattern (`bolt-m6x16-ss`, M6 × 16 18-8 hex, its own pack) — hinge screws on both leaves; the wall leaf's go into the cleat tapped M6, their tips ending inside Ø7 relief holes in the backing plate, so nothing stands behind it.
- **Wall side** → the M8 group: M8×16 (`bolt-m8x16-zinc`) + two zinc washers (91166A270), no nut, into the 5/16in backing
  plates (tapped M8) (hinge cleat + 2 chain wall anchors).
- **Spill lip** → 3/16in **HDPE offcuts** of the light-trap housing sheet (`ll-hdpe-housing`) for the edge strips and a ½in offcut of the tray shim sheet (`tray-gutter-shim`) for the back lip — no new material; screws from the existing #6 × 5/8in and #8 × 1-1/4in packs.
- **Board** (`BPI6WUV2I`), **5/16in backing plates** (local fab) — existing.

**New — SOURCED (2026-09-07):**
1. **Bolt-on piano hinge, 600 mm** — McMaster **14835A33** (304 SS extra-clearance, 3 ft cut to 600 mm), supplied BLANK (drill leaves to the tee-nut pitch).
2. **M8 eye bolt ×2** — McMaster **4843T13** ($7.80 ea) — front-corner chain anchors, into M8 ply tee-nuts (the same SKU as the wall anchors).
3. **M8 eye bolt ×2** — McMaster **4843T13** ($7.80 ea) — chain wall anchors into the anchor bar (tapped M8).
4. **304 SS chain** — McMaster **3392T51** ($23.79/3 ft) — about 0.5 m used.
5. **304 SS quick-links ×4** — McMaster **8947T25** ($2.90 ea).
6. **Transport latch ×1** — McMaster **4955N11** ($16.54), on a piece of 2-1/2in steel angle.

*Resolved:* the hinge-leaf screw is `bolt-m6x16-ss` on both leaves (8 off).

**Review opens — RESOLVED (2026-10-14):**
- **Lip material** → **HDPE on all 4 edges** (closed tray; inert in the splash zone — plywood would violate the dry/backing-only rule). Offcut of the light-trap HDPE stock, no new SKU.
- **Board face** → **UV-coated white ply** (`BPI6WUV2I`, already sourced, nests with the EP backboard) — adequate for pH 3–4 citric + cyanotype, and white for chemistry visibility. (Retires the stale "phenolic" prose.)
- **Tee-nut count** → **6** (4 hinge row + 2 front-corner eye bolts).
- **Transport latch** → **cam latch 4955N11** on a steel angle under the anchor bar (2026-12-28).

## Not in scope
The wall backing plates + tapped M8 group + the pinhole-wall crest welding are the existing wall interface
(unchanged). The tap/plumbing to the left of the shelf is a separate subsystem.
