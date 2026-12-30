<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal decision record — NOT published (not registered in publish.sh). -->
# Fastener Standardization — Decision Record (TBS-001)

**Goal:** build and maintain the camera from the fewest distinct fastener
**size × length × material × head** combinations, without compromising any load path.
Fewer thread *families* first; then the fewest *lengths* within each family.

Source of record: `parts.py`. Compiled 2026-09-04 from the `fasteners-hardware` category
plus threads bundled in structural / labor lots. Companion analysis (length ladders +
redesign levers): the [Fastener Standardization artifact](https://claude.ai/code/artifact/3819bc01-d4d8-42a7-8d58-4e90a25fb3d2).

**Status:** decisions made (2026-09-04). Most require blueprint-level re-engineering and are
**gated on the owning drawing set** — see the per-family gate. Executed now on branch `fastener-rework`:
the **M6 nut consolidation** (3 → 2 — the one change needing no new geometry). Every other decision, and the
itemization of the BOM gaps, is captured here for its blueprint round (each blocked on a length dim we should
confirm, not assume).

---

## Current standard — consolidation passes (2026-12-20 bolts, 2026-12-21 screws)

Run per `skills/skill_parts_consolidation.md` (owner's six substitution rules) and cascaded through `parts.py`,
`costing.py`, the 2D sheets and the 3D builders. **Pass 1 (metric bolts, nuts, washers): 94 → 71 fastener SKUs, 134 → 110 packs, registry −$356/−$345.
Pass 2 (screws): 10 more SKUs and 12 more packs retired, all onto packs already bought, registry −$143.**
The shared SKUs that now carry several systems (one key per physical part, each system its per-each share):

| Family | Shared SKU | Carries |
|---|---|---|
| M12 wall bolt | **M12×75 Gr.8.8 zinc PT, 91280A734** (8 × 10-pack) — the one nutted hex wall-bolt length | IBC WH 16, film saddles 12, walkway WF1/WF2 40 + WF3 12; 2 shim washers under the head (exterior) where the grip suits a 70 so the inside stick-out is unchanged (`WALL_BOLT_HEAD_SHIMS`) |
| M12 flush wall bolt | **M12×70 countersunk, class 10.9 zinc, 91263A945** (5 × 5-pack) | every wall bolt behind the folded cargo doors: light-trap wall tabs 4, near left film saddles 8, walkway brackets 13 |
| M12 far-rail bolt | **M12×55 Gr.8.8, fully threaded, 91280A727** (1 × 10-pack) | far-left film-rail brackets 8, into their tapped ½in exterior plates |
| M12 nut lock | plain nut 90591A181 + split 91202A246 | every M12 through-bolt incl. the CJ (the class-10 nyloc retired) |
| M12 pivot | M12×45 91280A722 | pivot floor plate 4 + roof-bracket cap 3 (the M12×40 25-pack retired) |
| M10 hex | M10×50 Gr.8.8 zinc 91280A642 | door-frame header plate 8 + tie bolt 1 + pivot roof bracket 3 |
| M10 CSK | M10×50 91294A337 | light-trap F2 + F4 (stile plug 40 → 50mm, blind tap 45) |
| M8 CSK | M8×20 18-8 FH 92125A284 | film J1 + light-trap F1 |
| M8 hex | M8×20 Gr.8.8 zinc 91280A083 | mullion L-clips, Fan-B band, cooler box flanges (the shelf hinge cleat takes M8×16, own pack) |
| M8 washer | zinc 16 OD 91166A270 | mullions, door box bolts, shelf, Fan-B, cooler box |
| M6 hex | M6×20 18-8 91287A137 (38 of 50) | spray saddles 16, shelf hinge both leaves 8, power panel 4, pull handles 8, right beam locks 2 |
| M6 hex | M6×40 Gr.8.8 zinc 91280A342 (38 of 50) | grating clips 36, left beam locks 2 |
| M6 pan | M6×25 zinc 92005A430 (16 of 50) | ply-mount joints 12, pinhole-plate mount 4 |
| M6 FH | M6×20 18-8 92125A240 (16 of 25) | SP1 side boards 16 |
| M6 FH | M6×25 18-8 92125A242 (8 of 25) | film clevis bases 8 |
| M6 FH | M6×12 316 93395A354 (32 of 50) | skate axles 16, Z bars 12, lift-out L brackets (tapped) 4 |
| M6 set | M6×8 flat-tip 18-8 92605A127 (24 of 25) | film way stops 12, X-carriage gibs 8, light-trap stile-plug locks 4 |
| M6 knob | star knob M6×16 2907T56 | film TR rail brake 1 |
| M6 flanged socket head | M6×16 black-oxide class 12.9, flange Ø12.5, 92235A238 (4 of 10) | pinhole retaining ring 4 |
| M6 tee-nut | 98965A320, one 50-pack (38 used) | SP1 16, filters 6, SV-02/DV-02 4, ACC-01/02 4, EP enclosure 4, shelf 4 |
| M4 FH | M4×8 18-8 92125A188 (6 of 100) | brake seats 6 |
| M4 FH + nyloc | M4×12 18-8 92010A222 + 93625A150 (28 of 100 each) | ACM → film frame, through-bolted |
| M4 FH | M4×20 18-8 92125A198 (8 of 100) | film guide brackets 8 |
| M3 FH | M3×10 18-8 92125A130 (84 of 100) | film rail lips 76, rack-back stops 8 |
| M6 nyloc / washer | 93625A250 / 93475A250 (18-8) | spray, electrical, film |
| M6 nyloc / washer, 316 | 94205A250 nyloc (24 of 50) / 95211A160 Ø18 oversized washer (24 of 25) | tray seam (with the 316 M6×16 bolt: the wet joint all 316) |
| M5 FH | M5×16 18-8 92125A212; M5×25 92125A216 | film hanger, spray wing (csk), fan adapter plates; walkway half-laps |
| #8 wood FH | #8×1-1/4 90031A201 (67 of 100) | pump feet 20, shirt spacer blocks 24, apron battens + Fan-B cleat 13, solar rest rails 10 |
| #14 rounded | #14×3/4 zinc sheet-metal 90190A313 (183 of 200) | pipe P-clips 94, snap clip 1, rear-panel brackets 6, Fan-B louver plate 4, cable clips, cross-members and battery shelf on ply 77 |
| #6 rounded | #6×5/8 91070A252 (83 of 100) | apron latches + brush holder 34, switch boxes and plates, relays, inverter, fan converters, 120V boxes and cable riser 40, chem-shelf lips 9 |
| #12 drill, long | #12-14×1¼ 410 SS hex washer head, #3 point (48 of 50, SKU pending) | front-bar cleats → uprights 48 (through plate + packer) |
| #12 drill | #12×3/4 410 SS flanged hex drilling 90822A580 (41 of 50) | front-bar cleats 32, bonding lug 1, Fan-A louver box 4 + wall bracket 4 |

Material rule: stainless only for the spray bar and film plane, plus a stainless pack another system shares at no
extra cost; the tray seam (immersed) stays stainless by owner decision. The self-drilling and thread-cutting screws
(90822A536, 90822A580, 92485A705) and the M8 compression spacer (92871A844) are stainless because the zinc or
aluminum equivalent costs more or is not sold in the size.

Looked at in pass 2 and left alone: the filter brackets keep the Ø18 washer (their screw is now M6×50, 2026-12-21, so its tip stays inside the skid ply); the film rail ends stay M8×12; the igus flange
keeps its #10 self-drillers (opening the maker's Ø5.3 holes leaves under 1mm to the ball housing). The sections below are the earlier decision history.

## Target end state

Metric thread families **now 5** — **M4 · M6 · M8 · M10 · M12** — **M5 retired** via the chem-shelf design
(2026-09-07); **M10 KEPT** as a justified single-CSK family (the light-trap's thin hosts preclude M12, see below).
Metric bolt lengths **~12 → ~7** as the grip-stack standardizations land.

## Per-family decisions

### M12 — wall joints unified to one zinc length: M12×70 — DONE (2026-09-07, via Lever A)
The zinc wall through-bolts split ×65 / ×70. The deepest joint (walkway cleats/corner plates, ~54 mm through
the 10 mm corner plate) genuinely needs ×70 — at ~54 mm an M12×65 leaves ~0 thread past the nut. So rather than
the Lever-B geometry route (thin the load-bearing 10 mm corner plate, which carries the walkway right beam +
the bottom film rail — not worth a re-check + 3D re-send for 5 mm), **Lever A**: buy the longer ×70 everywhere
and pad the shorter 48–50 mm grips (IBC WH, film wall-sandwich, walkway brackets) with a washer.
**Decision (2026-09-07):** all **123 zinc wall through-bolts → M12×70** (`91280A732`); retired the zinc M12×65
(`91280A728`). Keep **M12×100** for the deep CJ arm joint. The **×65/×70 material "unify"** was resolved
separately — the split is duty-based (18-8 SS wet-corridor BC-C/BC-W vs Gr.8.8 zinc dry wall), kept + annotated,
NOT merged. The **BC-C/BC-W cleat stays M12×65 18-8 SS** — a different member (cleat-leg grip ~36–58 mm), material,
and thread line from the wall-through bolts; the crush-through of the horizontal bolt through the hollow bar is
a fab-review item (TODO.md), not a length change. Free (Lever A), no geometry, no 3D re-send. *(−1 zinc SKU.)*
**Update (2026-12-19):** the CJ arm joint is **M12×90** (`91280A737`; the ×80 is short, the ×100 overlong), and the
BC-C/BC-W M12×65 18-8 bolts are gone — each cleat's front plate is screwed to the bar with 2 × #12-14 × ¾in
self-drillers, so the 18-8 M12 family, its nylocs and the anti-seize leave the IBC frame.

### M10 — KEEP as a justified single-CSK family (2026-09-07 host check reversed the earlier "eliminate → M12")
The earlier plan was to bump every M10 → M12. A host-by-host countersink-depth check (2026-09-07) reversed it:
the light-trap's M10 CSK screws seat in **thin hosts that can't take an M12 flat head** —
- **F1 cap→flange (8×) + F4 stile→cap (2×):** flush CSK in the **8 mm 6061-T6 cap** — an M12 CSK (~6.8 mm sink)
  leaves only ~1 mm of aluminum under the cone (M10 leaves ~2.5 mm). Heads MUST be flush — the shell laps over the rim.
- **F7 housing→panel (8×):** CSK in the **5 mm UV-HDPE housing** (M12 CSK sink > host).
- **Bearing end-retainer (1×):** **Ø90 × 4 mm disc**.

Only **F2/F3 (14× ring/collar → 12 mm steel plate)** could take M12 — but bumping just those would NOT remove M10
(F1/F4/F7/bearing all stay) AND would put **two CSK sizes in one bearing-mount subsystem**, which is *worse* than
the current uniform M10. (TBS-001's premise that M10 was "our free choice" holds for the ring/collar, but the
cap/housing/disc hosts are physically sized for M10.)

**Decision (2026-09-07):** **KEEP M10** as the light-trap's single CSK size — a justified family (like M4),
forced by the thin hosts, not a free size to delete. One CSK driver/tap across F1–F7. The metric-family target
is therefore **5, not 4** (with M5 now retired, the five kept families are M4·M6·M8·M10·M12).

### M8 — one hex length, zinc standard with a wet-zone SS exception
The hex M8 is already **×25** everywhere; the only split is material.
**Decision:** **zinc M8×25** as the standard (shelf, stays, edge-channel); **304 SS exception for the wet
film-plane zone** — the **carriage** *and* the ICP-14 **rail-fixing** (`bolt-m8-fixing`, already SS-upgraded
2026-08-13 for the same "film plane wets" reason). The spray-saddle **thumbscrew** and stile-plug **grub
set-screws** are different head classes — they stay.
- **Gate:** film-plane blueprint (carriage material + confirm edge-channel/carriage land on ×25).
- **SKU merge (2026-11-09 pass):** the two M8×25 **304 SS** rows now share **one** SKU — the ICP-14 rail-fixing (`bolt-m8-fixing`, ×8) folded onto the cross-slide SKU **92314A711** (SS, pack of 50), retiring the duplicate **91310A535** (which was the steel part — the fixing is wet-zone, so SS); 32+8 = 40 on a single 50-pack. Likewise the dry **M8 flat washer** (`washer-m8-flat-shelf`, ×4) folded onto the film SS washer **98689A673** (both SS; 32+4 = 36 on one 50-pack), retiring **91166A270**. **−2 fastener SKUs** (64 → 62); net cost −$7 (film −$8 / shelf +$1). *(Verify $10.60 is the 92314A711 50-pack price — the registry had it mislabeled pack-of-25.)*

### M6 — consolidate the easy axes (Option A) — DONE (2026-09-04, via fastener-rework)
**Decision:** nuts **3 → 2** — the 4× plain (electrical panel mount) → **nyloc**; keep the serrated **flange**
nut on the tray (it spreads clamp load on the thin 1.5 mm panel). Keep **both lengths** (×16 tray 4 mm lap /
×20 carriage-clamp) and the **316/304 material split** (tray 316 was a deliberate keep — the wash is
chloride-free). (The earlier plan to absorb the retired M5 at ×16 was moot — the chem-shelf redesign retired M5
by moving the ply attachment to pronged tee-nuts (now M6), not a fold into M6 CSK; see M5 below.)
- **Landed:** the nut merge was a registry change (no geometry) — the 4× plain electrical-panel M6 nuts are now `nut-m6-nyloc` (`parts.py`), leaving two M6 nut families (serrated flange on the tray + nyloc everywhere else).

### M5 — family RETIRED via the chem-shelf design (2026-09-07)
The muslin is now held by magnets ([Muslin Magnetic Mount](film-clamp-mechanism-report.md)), which use no screws, leaving
M5×16 CSK on only the **chem-shelf ply-panel attachment** (8 off, countersunk from the old steel shelf frame).
The chem-shelf blueprint then removed that frame entirely — the redesign is **plywood-primary**, so the panel
attachments land in **M6 pronged tee-nuts** (the ply-mount standard), not a countersunk screw into a thin
frame leg. The predicted flange-bolt direction was overtaken by the tee-nut standard.
**Decision (2026-09-07):** **M5 retired.** With its last use gone, the metric families are **M4 · M6 · M8 · M10 ·
M12 (5)**. No M5 SKU remains in `parts.py`.
- **Gate:** none — landed with the chem-shelf blueprint.

### M4 — itemize and keep — itemization blueprint-gated (see BOM gaps below)
M4 is not a free choice: the toggle-clamp (rail brake) base holes are **vendor-fixed** at M4×0.7 (McMaster 5128A63) and the
pinhole grubs are an optical-precision detail. Not worth a vendor swap + optical redesign for ~31 tiny screws.
**Decision:** close the BOM gap (itemize) and keep the family; merge the two M4 lengths if the grub + cam
screw can share one.
- **Gate:** both lengths are blueprint dims — the grub firms with the optics/pinhole ring counterbore, the
  toggle-clamp mount screws with the film-plane carriage mount detail. Itemize per those sheets.

---

## Redesign levers (how a length actually collapses)
- **A · Shim up** *(free)* — buy the longer length, pad thinner joints with washers to a common grip. Already
  the M12 wall-bolt plan ("pad 1–2 washers").
- **B · Standardize the stack** — make clamped members a common thickness so a family lands on one grip.
- **C · Fold a lone size into a neighbor** *(no new part)* — e.g. ⁵⁄₁₆″ → ¼″ (done). (M5 instead retired by a
  member redesign — lever D — when the chem-shelf lost its steel frame.)
- **D · Resize a member** — thicken a plate / add a boss / shorten a tube so its bolt hits the standard.

## Related (from the opportunity list, outside the metric thread families)
- **Ply-mount ⁵⁄₁₆″ → ¼″-20 — DONE (2026-09-07).** The ⁵⁄₁₆″ tee-nut + machine screw existed only for the 3
  filter housings. The bracket ear already passes ⁵⁄₁₆″, so a ¼″ screw + a ¼″ flat washer (spanning the ear
  bore) clamps fine — retired the ⁵⁄₁₆″-18 family into the ¼″-20 ply-mount standard (¼-20 × 2½″ + washer,
  screw SKU pending). *(−1 SKU; the 5/16 thread family gone.)*
- **Ply-mount + rivnut joints ¼″-20 / #10-24 → M6 (2026-12-19).** Metric by preference: every pronged tee-nut ply joint, the filter housings (M6 × 60 + M6 washer), the chem shelf, the pull-handle and apron-B1 rivet nuts (one M6 twist-resistant rivnut) moved to M6. Wood screws and thread-forming screws into steel stay inch.
- **#14 self-drillers — the two 410-SS *structural* anchors are grip-justified, NOT merged** (the IBC foot
  needs 3¼″ through 6mm plate + 28mm ply + steel; the walkway leg needs 2″ — different stacks, like the M12
  wall lengths). The side-board bracket screws (`bracket-tek-screws`) are McMaster 92485A705 1/4in × 3/4in 82° flat-head thread-cutting screws (410 SS) into a drilled post wall, countersunk flush in the angle leg; the walkway
  half-lap hold-down (`walkway-arm-holddown`) is an M5×25 18-8 flat-head into a tapped arm (2026-12-15), so it no longer shares it.
- **⅛″ blind rivets — consolidation EVALUATED, INFEASIBLE (2026-09-07; stacks corrected 2026-12-24).** No single 1/8″ grip spans the laps:
  the panel surround, brush holders and mullion ties need 0.188–0.25″ (97525A425), the shell→cap lap and H-mullion
  flanges 0.251–0.312″ (97525A430), the housing→ring rows 0.313–0.375″ (97525A435), the rim→cap, drum channels and
  mullion clips 0.376–0.500″ (97525A440),
  and the candidate multigrip 97525A420 is only 0.126–0.187″ (too thin for any). **All four SKUs stay** — the
  grips are duty-separated, like the M12 wall lengths.
- **Optical-plate mounting bolt — BOM gap CLOSED + head standardized to hex (2026-09-07).** The Optical Plate
  System Item 8 (8× M12×40 on a Ø540 circle) lived only as a drawing label — never in the registry (the survey
  missed it because it wasn't in `parts.py`). Itemized as `optical-plate-bolt` (92314A744) + `optical-plate-washer`
  (93475A290), and its **socket head → hex** to match the structural standard (resolves the optical-plate half of
  the socket-vs-hex question; the tilt-swing board's socket heads are covered below).
- **Front board — tilt-swing RETIRED, now the pinhole disc holder (2026-09-22).** The tilt-swing board was
  eliminated (a pinhole board is optically inert). Its front-board fasteners are now the disc holder's: **4× M6
  mount bolts** (Ø150, plate → wall-frame adapter) + **4× M6 flanged socket head screws** (retaining ring, 92235A238 — `PDH_RS_*`, `pdh-ring-screw`).
  Firm-costed in the `parts.py` `front-board` registry system (no standalone BOM). The former M12×45 mount /
  M8×1.0 adjustment / M16 retention / dowels are gone with the mechanism.

## Itemization — BOM gaps (fasteners used but not discrete SKUs)
Every gap is blocked on the same thing: the **length is a blueprint dim** we should confirm, not assume
(house rule — validate dims vs the datasheet). So itemization firms per its owning sheet; captured here so
the count/cost gap is tracked, not fabricated.

| Thread | Where | Length blocked on |
|--------|-------|-------------------|
| M4 grub ×3 | pinhole retaining ring | the ring counterbore depth (optics detail) |
| M12 ×6 | pivot hinge brackets → jamb | likely an existing M12 length — confirm at blueprint |
| M10 (all) | light-trap + door | **KEPT** (2026-09-07) — the light-trap's single CSK size; itemized as `ll-csk-m10x50` / `-x45` / `-x35` / `-x25` (ring, collar, stile, retainer) |

## The model to copy
The M12 *fasteners* are already single-SKU across the whole camera — one plain nut (127 off), one flat washer
(508), one lock washer (127) — because the grips were made to match. Apply that discipline to the lengths and
the end state is ~7 metric bolt lengths (from ~12), ≈ −7 SKUs, with the **M5** family already gone (the
chem-shelf blueprint retired it) and **M10** kept (its thin light-trap hosts justify it) — every change a
grip/load check away, none of it touching a load path it shouldn't.
