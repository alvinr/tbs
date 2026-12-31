<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Complete Project Cost Breakdown

**Basis:** Ranges given where source documents provide them; midpoints used for totals. Costs marked † are from detailed procurement research in supporting documents; others are estimates.

**Related:** [Master Shopping List](master-shopping-list.md) (per-item procurement with suppliers and URLs) · [Funding Proposal](funding-proposal.md) (grant-ready summary at three funding levels)

---

## 1. Summary — Total Project Cost

<!-- BEGIN costing:scenario -->
| Category | Low | Mid | High |
|----------|-----|-----|------|
| **1. Container purchase & delivery** | $2,300 | $3,300 | $4,300 |
| **2. Interior conversion** | $205 | $235 | $255 |
| **3. Optics — pinhole wall interface** | $250 | $395 | $542 |
| **4. Film plane mechanism (4-corner U-channel + acetal skate + rod end, incl. wall-seat saddles)** | $4,652 | $5,006 | $5,370 |
| **5. Processing water system (incl. tray, spray bar, IBC stacking frame)** | $10,155 | $10,906 | $11,695 |
| **5a. Power & electrical system (solar · 1× LiFePO4 · MPPT · distribution · lighting · protection · master pump switch + drain-pump switches)** | $4,979 | $5,279 | $5,578 |
| **5b. Ventilation & cooling system (2 fans · evap cooler **+ 12V→120V inverter** · light-safe baffle-duct fab · shade canopy)** | $1,175 | $1,235 | $1,325 |
| **6. Housed revolving-door light lock (plastic-skin custom fabrication)** | $4,611 | $4,939 | $5,268 |
| **6a. Perimeter walkway (4 sections + drum-exit punch-out)** | $3,238 | $3,779 | $4,340 |
| **6b. Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays)** | $3,209 | $3,657 | $4,108 |
| **6c. Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + cam latches + B2 bay + pull handle)** | $2,714 | $2,724 | $2,733 |
| **6d. Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + TAP-01 trunk extension)** | $285 | $294 | $301 |
| **7. Printmaking — 50 prints (cyanotype; Low=Lean, Mid=Standard, High=Rich tier)** | $2,120 | $2,510 | $3,690 |
| **8. Transportation (per deployment)** | $300 | $750 | $2,000 |
| **9. Licenses & permits (per-deployment permits; High adds CDL)** | $10 | $300 | $7,320 |
| **TOTAL (excl. own transport, lens)** | **$40,203** | **$45,309** | **$58,825** |
<!-- END costing:scenario -->

*Line 7 (cyanotype printmaking) brackets the **Mike Ware New Cyanotype** concentration tiers — **Low = Lean ⅓-Ware, Mid = Standard ½-Ware, High = Rich full-Ware** — including the ~<!-- BEGIN costing:pcb-muslin-run -->$1,336<!-- END costing:pcb-muslin-run --> muslin substrate (§10.1). The [Sensitizer Trials](sensitizer-trials.md) pin the tier.*

*Optional additions that may apply — see individual sections:*

<!-- BEGIN costing:optional-additions -->
| Optional item | Low | Mid | High |
|---------------|-----|-----|------|
| Lens (Rodenstock / Nikkor, used) | $400 | $800 | $1,500 |
| Own transport vehicle (QuickLoadz trailer) | $30,000 | $35,000 | $40,000 |
<!-- END costing:optional-additions -->

---

## 2. Container Purchase & Delivery

**Source document:** [Container](container-report.md)

The 20 ft standard container is the camera body. Minimum acceptable grade is Wind & Watertight (WWT); Cargo Worthy (CW) is recommended.

<!-- BEGIN costing:container -->
| Item | Low | Mid | High | Notes |
|------|-----|-----|------|-------|
| 20 ft container — CW grade | $2,000 | $2,750 | $3,500 | From containermgt.com |
| Delivery — short haul (<50 miles) | $300 | $550 | $800 | Commercial tilt-bed hire |
| **Section total** | **$2,300** | **$3,300** | **$4,300** | |
<!-- END costing:container -->

**Grade comparison:**

| Grade | Price range | Notes |
|-------|-------------|-------|
| WWT (minimum viable) | $1,500–$3,000 | No holes; may need extensive light-sealing |
| Cargo Worthy (recommended) | $2,000–$3,500 | CSC-certified; fewest surprises |
| One-Trip (premium) | $3,500–$5,000 | Near-new condition; easiest light-sealing |

**If a long-distance delivery is required** (100–300 miles, semi flatbed): add <!-- BEGIN costing:pcb-delivery-long -->$1,200–$2,500<!-- END costing:pcb-delivery-long --> (§11.1).

---

## 3. Interior Conversion

**Source document:** [Container](container-report.md)

Converting the container interior from cargo hold to pinhole camera. Includes light-sealing, interior painting, and door upgrades. The itemized interior parts, with suppliers and prices, are in the [Master Shopping List](master-shopping-list.md?system=interior). The section roll-up:

### Section total

<!-- BEGIN costing:interior -->
| Category | Low | Mid | High |
|----------|-----|-----|------|
| Interior paint | $125 | $125 | $125 |
| Misc. conversion hardware | $80 | $110 | $130 |
| **Interior conversion total** | **$205** | **$235** | **$255** |
<!-- END costing:interior -->

---

## 4. Optics — Pinhole Wall Interface

**Source document:** [Pinhole Report](pinhole-report.md), [Pinhole Disc Holder](pinhole-disc-holder-report.md)

The pinhole/lens **mount** is the [pinhole disc holder](pinhole-disc-holder-report.md) in the front-board system. Its Ø80 carrier takes either the pinhole or a lens, and it carries the pinhole element, retaining ring and mount bolts. This section is the **wall interface** the front board bolts to.

### 4.1 Pinhole wall interface

<!-- BEGIN costing:optics -->
| Item | Low | Mid | High | Notes |
|------|-----|-----|------|-------|
| Wall-frame adapter plate stock — A36 1/4 × 14 × 14in | $52 | $85 | $120 | 2026-12-22: Metal Supermarkets $71.76 firm (S275 6mm → A36 1/4in, imperial stock). |
| Wall-frame adapter — cut Ø340, tap 4× M6, weld to the wall | $20 | $30 | $40 | flat 1/4in A36 adapter welded to the wall's inner flat; 4× M6 @ Ø150 datum, Ø120 aperture (2026-12-22: split from the plate stock) |
| Pinhole shutter — pipe, frame, dark slide, felt, transport screw and its bit | $138 | $220 | $302 | 2026-12-29: replaces the $15–30 dark slide / cap placeholder; estimates and search listings, no quotes yet. |
| Pinhole shutter — cut, weld and paint | $40 | $60 | $80 | shop and on-site welding |
| **Wall-interface total** | **$250** | **$395** | **$542** | |
<!-- END costing:optics -->

### 4.2 Optional large-format lens

**Source document:** [Lens Options](lens-options.md)

The disc holder takes a Copal/Compur **lens board** (0/1/3) in place of a pinhole board — for portrait or shorter-exposure work. Focus is set at the film plane (depth rail).

Used process lenses that cover the plane run ~<!-- BEGIN costing:pcb-lens-range -->$400–$1,500<!-- END costing:pcb-lens-range -->; the candidates and their coverage are compared in [Lens Options](lens-options.md).

*Lens is an optional upgrade — not required for pinhole operation. Not included in base total.*

---

## 5. Film Plane Mechanism (4-Corner Independent)

**Source document:** [Film Plane Mechanism](film-plane-mechanism-report.md)

A view-camera-style movable film plane: a **fixed-size rigid** plane with four independently set corners (TL, TR, BL, BR). Each corner rides an acetal skate in a U-channel depth rail, coupled to a 2-axis cross-slide through one ball-joint rod end. That gives tilt (±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°), swing (±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°) and limited compound movements.

The full itemized parts list is the [Film Plane Mechanism report Parts List](film-plane-mechanism-report.md), held in the parts registry. The cost roll-up is the [Section total](#section-total) below.

**Wall-seat saddles** — each of the 8 rail ends anchors to the container: **4 on a standalone wall-seat saddle**, the **2 far-left ends on flange brackets through-bolted to the far wall beside the pivot post**, and the **2 bottom-right (BR) ends on a corner plate shared with the right walkway**. The **right** rails are permanently bolted; the **left** rails drop into their saddles on knurled thumb screws so they lift out for the drum swing.

### Section total

Line items (Option A, manual handwheel actuation) — **generated from `costing.py`; do not hand-edit the numbers**:

<!-- BEGIN costing:film -->
| Item | Low | Mid | High |
|------|-----|-----|------|
| 6061 Al U-channel depth rails 3×1½" (×4 wall-to-wall) | $327 | $328 | $327 |
| Corner joints — 6960T25 super-swivel rod ends (×4) + 2435N203 boots + install tool + 2×2 304 tube clevises + ½in bolts, jam nuts, spacers, M6 base screws | $312 | $312 | $312 |
| X-carriage hanger plates (×4, 3/8in 304, tapped ½-20 for the rod end) + 2× M5 flat-head each + slide-lock levers (×3, C2) | $91 | $91 | $91 |
| Acetal skates (×4) — Ø32/Ø20 acetal rollers + tapped Ø10 304 axles (M6 flat-head, spacer, washer, circlip) + fab carriage plates | $237 | $289 | $344 |
| Skate guide rollers — 6001-2RS 440C ×10 (4648K202) on bonded Ø12 304 pins in milled 6061 C brackets (9008K53 + fab), M4 flat-heads, Loctite 641/638, shims; top rail lips (+4 × 8 ft 9008K76 + fab); rack-stop bars ¼ × 1in (2× 8975K596) + 1/16in packer strip | $503 | $572 | $643 |
| Rail lips (¼in square 6061 bar, 4 × 8 ft + M3 flat-heads, also in the rack stops + fab, F2 Detail L) + J1 M8×20 flat-heads (split from the rail-seat M8×12 pack) | $98 | $119 | $140 |
| 304 flat-bar Z/X cross-slides (×4) + J1 spacers + UHMW pads + gibs + way end-stop set screws | $192 | $193 | $193 |
| McMaster 5128A63 hold-down toggle clamps (×2, BL + BR) + seat angles, lengthened M4 spindles, M4×8 seat screws; TR star-knob brake (2907T56 + 6mm seat + cup + disc springs) | $86 | $98 | $117 |
| Left-rail tool-free lift-out + transport stowage (304 L brackets + welded seat side plates, bungees, Ø8 near dowels, 4× M6 thumb screws — near into the tapped web, far up into the tapped bottom flange, 4× M6×12 flat-head into the tapped L); rail-seat screws (12× M8×12 flat-head) | $93 | $93 | $93 |
| Corner fab — X + Z carriages (304 bar at its stock section + slot/notch/tap + J2 weld, ×4 each), J1 spacer machining (×4), lift-out L-bracket fab (×2), rack-back stops + packing (6061 bar + fab, ×4) | $570 | $759 | $948 |
| Corner gusset, ¼" 304 flat L-plate (×4) — cut from one ¼ × 6in 304 flat bar, 2 ft | $88 | $88 | $88 |
| Corner mechanism fasteners — M4×12 toggle-clamp screws (×4) + M4×8 flat-heads, one 100-pack (brake seats ×6) + ACM→frame M4×12 flat-heads + nylocs (×28) + J5 gusset→frame M6×10 flat-head + M6 flush nut (×16) | $58 | $58 | $58 |
| Aluminum angle 2×2×1/8 (6061-T6 plain, expendable) 16 ft (×3) — weld-free frame | $528 | $528 | $528 |
| Dibond ACM 3mm 4×8 black sheets (×4, Option A strips) — single rigid plane | $380 | $380 | $380 |
| Rounding — cent fractions of the registry film-plane items | $1 | $1 | $1 |
| Muslin magnets — threaded ceramic disc 42mm, M6 stud, powder-coated case ×86 (McMaster 5819K127, 78 + 8 spare) | $482 | $482 | $482 |
| Muslin magnet knobs — two-arm, M6 female ×86 (McMaster 65035K26) | $155 | $155 | $155 |
| Muslin magnet receptive tape — rubber + iron-oxide sheet, 4 ft cut to 50mm strips (McMaster 1086N12) | $40 | $40 | $40 |
| Wall-seat saddles ×4 — 5/16in + 3/8in A36 plate, cut (weld by owner) (ICP-11) | $228 | $228 | $228 |
| Far-left exterior plates ×2 — 1/2in A36, tapped 4× M12 | $24 | $24 | $24 |
| Saddle + far-left-bracket fasteners — 12× M12×75 (91280A734) + 8× M12×70 countersunk (91263A945), shared, + 8× M12×55 (91280A727, 10-pack) + nuts/washers/splits | $93 | $92 | $92 |
| Film wall-bolt crush sleeves, 1in OD × 0.188in DOM tube (3 ft → 24 sleeves) | $39 | $39 | $39 |
| Exterior wall-bolt sealant — film-plane share (24 of 121 bolts: 16 saddle + 8 far-left bracket, 2 polyurethane cartridges + primer) | $17 | $17 | $17 |
| Wall-seat saddles + far-left brackets — powder coat, flat black (share of the one batch with the walkway + IBC frame) | $10 | $20 | $30 |
| **Section total — film plane mechanism (U-channel + rod end, incl. saddles)** | **$4,652** | **$5,006** | **$5,370** |
<!-- END costing:film -->


---

## 6. Processing Water System

**Source document:** [Processing System](water-system-report.md)

Self-contained three-circuit water system for remote/off-grid cyanotype processing. Provides ~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> full-size prints (~<!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> sq ft each) between water resupply runs, with Brown wash-1 recycling (~<!-- BEGIN fact:prints_no_recycle -->10<!-- END fact:prints_no_recycle --> on fresh Blue alone).

<!-- BEGIN costing:water -->
| Category | Low† | High† |
|----------|------|-------|
| Tote top caps ×4 (Cary 26WA34 6in cap with two 2in NPT ports) + 4× CPP HMVMN20MM027 2in pressure/vacuum breathers (~1.6 psi, ~0.02 psi vacuum) with inside locknuts + dosing-hole stopper (McMaster 9277K33 10-pack) | $254 | $254 |
| Water storage (4× IBC totes @ $150, 3× PP bulkhead fittings @ $21.14 ea, X1 fill tee) | $664 | $664 |
| X-port recess box (11 ga mild steel, welded into the sealed end wall; material — fab firmed at build) | $30 | $60 |
| IBC stacking frame (RHS deep 4-leg box + 4 feet + floor-anchor sub-plate + 8 retaining bars (2/tote face) + 8 identical 2-bolt hangers + 8 backing plates + 4 weld-on lashing rings (top tier) + 4 end-wall D-ring plate sets (7/8 × 1-1/2in inside plate + 60×154×8 backing plate + 2× M12×90 + crush sleeves each) + 4× 2" transport straps + 24 ¼in SBR friction pads + the 2 walkway center cantilever arms + CJ end/backing plates + crush sleeves + M12×90 + half-lap screws + 8 bar-end L-cleats + 16 wall-bolt crush sleeves + CJ nylocs + washers + 80 BC self-drillers + wall-bolt sealant + the upper totes' corner tubes + clamps + strap edge protectors + fab) | $2,470 | $3,104 |
| Pumps and accumulators (P-01..P-05 + ACC-01 + ACC-02; mount bracket ships with each pump) | $572 | $572 |
| Corridor plumbing panel structure (23/32" exterior ply backing + drain-riser spine, pump-mount shirt, mount brackets + fasteners, #8 pump-foot + spacer-block screws + finishing washers) | $121 | $116 |
| Pinhole-wall filter-skid backing ply (23/32" exterior, pieced from 2 sheets) | $58 | $58 |
| Under-walkway pipe-ribbon supports (4× welded cross-braces) | $18 | $18 |
| Pump-run support boards + L-brackets + P-clips + bracket screws + SP1 board screws + P-clip screws (#29 — corridor side boards, spine, skid, Blue valve station) | $136 | $135 |
| Filter skid (3× Big Blue 4.5×20 separate housings on mounting brackets + cartridges) | $574 | $590 |
| Captive tee-nut ply-mount hardware (#30 — M6 pronged tee-nuts incl. the SP1 16 + M6 machine screws + washers, all ply interfaces) | $82 | $87 |
| Valves and fittings (all 1/2in: BV ball valves incl. Blue station BV-12/13/16/17 + bottom-tier outlet shutoffs BV-14/15, CV-1 + CV-2/CV-3, SV-01 + SV-02 taps, PVC slip tees/elbows/couplings/transition adapters, 3× X-port camlock dust caps, the pressure gauge before F-01 and its tee) | $658 | $658 |
| IBC tote connections (11× 2in MNPT×1/2in FNPT bushings — 8 tote-cap ports + the X1/X3/X4 bulkheads, 4× CPP 2in NPS outlet dust caps, 34× M / 16× F hose barbs for every hose of the water system, 8 threaded cap elbows; 4 male adapters + a pipe tap for the dip tubes) | $313 | $313 |
| Hoses (#29 — 25 hoses at the pumps, accumulators, filters and tote caps: 50ft of 5/8in wire-reinforced PVC, 13 swivel elbows, 50 SS clamps) | $280 | $280 |
| Pipe (PVC Sch-40 — spray bar + ½" runs + the 1" filter-skid inter-stage, firm at Home Depot) | $82 | $82 |
| Processing tray (3× 304 SS panels + fabrication, shim strips + gutter shims + DP8010 lamination + floor bond, well pickup, gutter bridges, hardware) | $2,905 | $3,741 |
| Spray bar assembly (1½×1½ SS square beam full-width, side LDPE manifold, 40 jets, single center feed, 4 Ø32 wheels, ball joint, arm + turned adapter + spring pin, pool pole + clip, hose + straps) | $587 | $612 |
| Electrical (wiring only — fuse block in Electrical Report) | $94 | $94 |
| Processing consumables (6-mil poly, pH meter, citric acid, pH buffers, GHS labels, nitrile gloves) | $257 | $257 |
| **Water system total** | **$10,155** | **$11,695** |
<!-- END costing:water -->

*The budget prices used IBC totes, sourced locally (Container Exchanger CA), well below new.*

---

## 7. Housed Revolving-Door Light Lock — Custom Fabrication

**Source document:** [Hinged Panel Report §3](hinged-panel-report.md)

Personnel enter through a **Ø800 fixed housing + single-opening C-shell drum** in the hinged cargo-door panel. It is light-tight by geometry: the housing's two 80° openings sit 180° apart, so the drum opening can never bridge both. The drum turns on two SKF 6215 bearings; housing and drum are HDPE skins (5mm UV-HDPE housing, 1/8" drum). It is custom-built because commercial revolving darkroom doors fit a fixed interior wall and are not built for weather, transport or a swinging panel ([Light Trap Selection](light-trap-selection.md)).

<!-- BEGIN costing:lightlock -->
| Item | Low | Mid | High | Notes |
|------|-----|-----|------|-------|
| 3/16" UV-stab HDPE — Ø800 housing shell (2× 4×8 ft: two 100° arc panels) | $370 | $370 | $370 | rolled + extrusion-welded; US Plastics 46685 @ $184.99/sheet |
| 1/8" HDPE — Ø758 drum C-shell (2× 4×8 ft: two half-blanks, extrusion-welded seam) | $247 | $247 | $247 | 2026-12-18m: 3 → 2 sheets — two 926mm half-blanks joined at mid-arc (light-trap Sheet 3). US Plastics 46684 @ $123.34/sheet |
| 5/16in 6061-T651 Al plate, 2 × 30 × 30in — 2 drum caps (Ø749) | $885 | $885 | $885 | 2026-12-17: $884.76 firm (Metal Supermarkets), material only — waterjet on the fab quote |
| 1 × 1 × 1/8in 6061-T6 Al angle — 2 rim rings, 2× 8 ft Grainger 2EYP1 (rolled R374.5) | $25 | $25 | $25 | shell→cap lap lip; material + roll; est. |
| 6215-2RS1/C3 sealed bearing ×2 (Ø75×130×25, C3 clearance) | $121 | $121 | $121 | 2026-12-18m: ordered C3 (light-trap Sheet 5) — listed $60.59 ea for the 6215-2RS, confirm the C3 suffix at order. Bearings Direct; alt McMaster 6138K125 $394.88 |
| Bearing retaining rings + upper end-retainer plate — 3× external Ø75 + 1× internal Ø130 + Ø90×4 plate | $19 | $19 | $19 | upper hub hang on a bolted end plate (not a lone circlip); outer race located (shoulder + DIN 472), lower floats; firm |
| 1045 Ø5in × 6in round bar — both drum stubs (McMaster 8924K526) | $137 | $137 | $137 | 2026-12-17: one length turns both stubs; price pending |
| SS blind rivets, grip 0.251–0.312in (McMaster 97525A430, 2× 100-pack) — shell→cap, H-mullion flanges | $31 | $31 | $31 | 2 × $15.64; 128 used |
| SS blind rivets — housing skin → rivet ring + bay mouth edges (McMaster 97525A435, 100-pack) | $15 | $15 | $15 | $14.59/100; 90 used |
| SS blind rivets, grip 0.376–0.500in (97525A440, 2× 50-pack) — rim angle → cap, drum opening channels, H-mullion L-clips | $28 | $28 | $28 | 2026-12-19: firm 3 × $13.90 (+10/+2/−6) |
| 3M Scotch-Weld DP8010 structural adhesive (green, 45 mL) ×3 | $192 | $192 | $192 | $76.29 firm, McMaster 7467A36; LSE bond + light-seal for the HDPE laps |
| Drum lock — sanitary retractable spring plunger M16×1.5, Ø8 pin (McMaster 97158A120, bottom cap) | $136 | $136 | $136 | 2026-12-20: firm $135.90 (owner-sourced; was est. 45/68/90) |
| Drum lock — 1018 bar 1 × 1-1/2in, 1 ft (McMaster 8910K838; 2 receiver blocks on the bottom axle beam) | $35 | $35 | $35 | 2026-12-20: firm $34.85 (owner-sourced; was est. 15/20/25) |
| Drum lock — fit-up: weld blocks, drill + tap the cap, transfer-drill the blocks | $40 | $65 | $90 | 2026-12-20: ~1 hr local fab, est.; firm at the fab quote |
| Al H-mullion opening-edge stiffeners (×4, Eagle SGN-113) | $152 | $152 | $152 | housing opening-edge H-mullions — the two arc panels slide into the H slots (no welded seam); Eagle H-divider $38/12 ft ×4 = $152. |
| Al U-channel 1/2 × 1/2 × 1/8in (McMaster 9001K428), 2× 8 ft — rotating-drum opening edges, over the end brush-holder flanges | $53 | $53 | $53 | 2026-12-17: 2× $26.39 firm; rivet-only |
| 6061 Al bar 1/16 × 1/2in (McMaster 8975K111), 2× 6 ft — drum opening-edge channel filler strips | $13 | $13 | $13 | 2026-12-25: 2 × $6.64 firm; takes up the channel's loose slot |
| 1×1×1/8in 6061-T6 Al angle — H-mullion ties (×8) + L-clips (×8), 1× 8 ft Grainger 2EYP1 | $13 | $13 | $13 | 1 × $12.47 |
| 1×1×1/8in A36 steel angle, 10 ft — housing rivet ring (4 rolled segments) | $53 | $53 | $53 | 2026-12-15: rolled leg-in to the R395 skin bore, welded to the axle beams at mid-arc, so every housing skin rivet lands on steel; raw material est. (Metal Supermarkets / Metals Depot), SKU pending |
| Roll + fit the housing rivet ring (roll leg-in, cut 4 segments, weld to the axle beams) | $60 | $105 | $150 | 2026-12-15: local roll shop + weld-in; est., firm at the fab quote |
| Running-gap wiper — McMaster 74405T126 black-nylon strip brush ×4 (8 ft) | $115 | $115 | $115 | $28.88/8 ft, firm (2026-11-23) |
| Center-channel Al holders for the wiper brush ×4 (McMaster 8813T426, 8 ft) | $141 | $141 | $141 | $35.15/8 ft, firm (2026-11-23); bonded + riveted to the drum OD |
| 3/4in EPDM foam — drum-end light seals (one 8694K97 roll slit to 1-1/4in, a continuous ring top + bottom) | $58 | $58 | $58 | 2026-12-21: $58.33, carried at 59 so the section rounds to the registry. one 8694K97 3/4in EPDM roll ($58.33, the panel's strip) replaces the 1/2in + 1/4in neoprene stack (−221/−221/−221) |
| Closed-cell EPDM foam — axle-beam wall-penetration light-seals (×4), cut from the drum-end 8694K97 roll | $0 | $0 | $0 | 2026-12-21: notch widened to ±5.34° so the 3/4in 8694K97 offcut seals it at ~36% compression; 8694K88 ($29.48) retired (−29) |
| Silicone bead sealant (bearing housing) | $20 | $20 | $20 | Maxisil black 10.5 oz $19.91, Home Depot |
| 12" round pull handle — McMaster 1871A65 | $6 | $6 | $6 | $6.43 firm; off-the-shelf, BOLTED to the stile (1/4" tapped), not welded |
| 1.500 × 1.500 × 0.120in mild-steel RHS pull-handle stile (cap→cap), 76in | $40 | $55 | $70 | 2026-12-21: stainless → mild steel, dry zone, est. $40–70 (−59/−44/−29). Carries the pull load into the Al caps (not the HDPE wall); the stainless was $99.73 firm (Metal Supermarkets, 2026-12-17). |
| Matte-black weld touch-in — 2× Rust-Oleum 7776830 flat black aerosol | $14 | $14 | $14 | 2026-12-18: firm $6.98/can (Home Depot 100670370); the HDPE is pre-pigmented, so only the welds are painted. Was a $40–70 placeholder. |
| Light-trap fasteners — F1 M8×20 (film J1 pack) + F2/F4 M10×50 + F3 M10×45 flat heads + retainer M10×25, M6 set screws (film pack), M6 rivet nuts (handles + apron B1), H-mullion M8 bolts/nuts/washers, handle M6×20 | $75 | $75 | $75 | 2026-12-18m: the lot split into real lines — F2/F3 M10×35 (91294A334) could not reach through the 38.65/32.65mm seats → M10×50 / M10×45 ISO 10642 10.9 (SKU pending); the F7 housing→panel M10 + nuts (orphan) and the nylon washers (can't sit under a CSK head) removed; H-mullion M8 nuts/washers added (+2/+15/+28) |
| Bearing mount plates ×2 — 1/2 × 12 × 24in A36 plate (Online Metals #9612) | $173 | $173 | $173 | 2026-08-26: REPLACES the ring/collar rivet-nuts (−$53) — the ring's Ø165 bolt circle is far wider than the 50mm axle beam, so it taps into a Ø230×12 steel plate fillet-welded across the beam (the 12mm plate taps directly). ~3.4 kg ea; est. material + cut. |
| Blind rivets + backup washers — brush-holder → drum OD, H-mullion ties → cage rails (2 packs 97525A425 + 2 packs 92141A005 #4 SS washers) | $34 | $34 | $34 | $13.83 rivets + 2 × $3.20 backup washers (blind side, no pull-through in the soft HDPE); the holder is primary-bonded with DP8010. |
| Upper bearing ring blank — 6061-T651 plate 1-3/4 × 12 × 12in | $311 | $311 | $311 | 2026-12-18m: NEW — material for the Ø240 × 38.65 ring (was unregistered); est. |
| Lower bearing collar blank — A36 plate 1-1/2 × 10 × 10in | $70 | $95 | $120 | 2026-12-18m: NEW — material for the Ø240 × 32.65 collar; est. |
| Hard anodize (Type III) — upper Al bearing ring | $75 | $112 | $150 | 2026-12-18m: NEW — galvanic isolation of the ring from the steel plate/screws/race (replaces the nylon washers); local anodizer, est. |
| Tef-Gel barrier compound — ring/plate face + steel screws in Al | $18 | $24 | $30 | 2026-12-18m: NEW — est. |
| Stile end-plug stock — 1-1/4in square bar, 1 ft (9143K221) | $36 | $36 | $36 | 2026-12-18m: NEW — the 2 tapped stile plugs (was unregistered); est. |
| Fabrication — roll + weld 2 cylinders, roll rim-angle, fit metal caps/bearings (16–22 hrs) | $800 | $975 | $1,150 | Local plastic + metal fab |
| **Housing + drum total** | **$4,611** | **$4,939** | **$5,268** | |
<!-- END costing:lightlock -->

*Note: the hinged panel that the housing mounts into (2×2×0.120in steel frame, 1/8" HDPE plastic skins (18mm-ply Fan-B mount band), EPDM perimeter gasket) is part of the interior conversion covered in Section 2.*

---

## 8. Perimeter Walkway

**Source documents:** [Engineering Diagrams §14](engineering-diagrams.md), `generate_walkway_diagram.py`

Four removable grated walkway sections surround the processing tray. The near walkway widens to <!-- BEGIN fact:walkway_near_wide_w_mm -->500<!-- END fact:walkway_near_wide_w_mm -->mm at the EP/battery/slit zone. The 140mm deck clears the tray and spray bar, and no section touches the tray, so its whole interior stays clear for loading the muslin.

Near/far walkways: wall-cantilevered brackets bolted to corrugated wall ribs (13 standard 8mm + 5 widened 10mm).

Right walkway: cantilever rectangle — a closed 2×1×0.120in steel frame on 2 center arms off the IBC corridor uprights, left corners on wall cleats, right corners on combined corner plates shared with the bottom film rail.

Left walkway: removable lift-out grate on 5 floor-leg cantilever brackets bolted to a steel floor plate outside the tray. The arms extend further in the middle punch-out section to ease egress. Grate lifts out for transport. Butt joints at all corners.

<!-- BEGIN costing:walkway -->
| Item | Low | Mid | High | Notes |
|------|-----|-----|------|-------|
| Molded GRP grating (American Grating cut-to-size) | $830 | $940 | $1,050 | 2026-07-23: PRIMARY American Grating public list ~$830 (2×3'×10' @ $415) + freight/cut band to $1,050; McNichols $1,700.51 held as secondary ceiling. +$5/$10 walkway reconcile rounding |
| GRP grating edge-seal kit (Fibergrate) | $40 | $50 | $60 | field-seal molded FRP cut edges (epoxy, not snap-trim) |
| Standard wall brackets, 5/16in steel plate (×11) | $112 | $143 | $175 | Near/far walls; 150mm vert × 300mm arm |
| Widened wall brackets, 3/8in steel plate (×5) | $84 | $102 | $134 | EP/battery/slit zone; 200mm vert × 500mm arm (bump extended a 2nd rib toward IBC, X1055–3083 = 5 bays) |
| Reinforcing plates, 3/8 + 1/2in flat bar, 8in high (×8 at 350mm, ×4 at 628mm behind the end pairs, one of them 10in high) | $376 | $412 | $449 | 2026-12-26: thicker, sized for bending between the wall folds; priced per pound (+252/+252/+252) |
| M12×75 + M12×70 countersunk wall bolts + nuts + washers (×53) + WF4b leg-bolt split washers (×20) | $173 | $173 | $172 | 2026-12-25: the 13 bolts behind the folded cargo doors → M12×70 countersunk 91263A945; M12×75 11 → 9 packs, re-based shares (+4/+4/+4) |
| Wall-bolt crush sleeves, 1in OD × 0.188in DOM tube (9 ft → 65 sleeves, WF6) | $116 | $116 | $117 | 2026-11-22: one per walkway wall through-bolt, cut to the measured corrugation hollow; McMaster 7767T236 $103.50/8 ft (registry walkway-wall-sleeve) |
| Transition bearing plates, 3/16in plate 54×500mm (×2) | $5 | $8 | $10 | Welded to arm top at width transitions |
| Right walkway cantilever frame (long + end beams), 2×1×0.120in steel (~5.4m) | $125 | $139 | $153 | rev12: closed rectangle (2 long + 2 end beams); the 2 center arms are IBC-owned (see the IBC frame §5) |
| Right walkway wall cleats, 8mm steel (×2) | $20 | $28 | $35 | Left corners — through-bolted to the wall |
| Combined corner plates, 10mm steel (×4 — interior + exterior pair per right corner) | $100 | $130 | $160 | Right corners — shared with the bottom film rail |
| WF3 wall bolts — 12× M12×75 91280A734 (shared) + nuts/washers | $32 | $32 | $32 | 2026-12-20: fastener consolidation — all 12 on the one M12×75 SKU (the 91280A734 10-pack absorbed), re-based shares (-5/-5/-5) |
| Grating clip fixings — 28× zinc 8.8 M6×40 (91280A342) + M6 rivet nuts (2× 25-pack 95105A183) + M6 rivet-nut tool (96349A764) | $68 | $67 | $66 | 2026-12-21: M6 rivet-nut tool firm 96349A764 $36.62 (+11/+1/-8) |
| 316 SS hold-down clips (Fibergrate 710200 Type M2, Zoro 2 × 25-pack, 28 used) | $326 | $326 | $325 | Near/far/right walkway GRP grating retention |
| Pipe cover over the near-arm crossing — 1/4in 304 plate (McMaster 8983K361) + 1/8in rubber + grip tape | $90 | $100 | $109 | 2026-12-26: plate firm $74.09; rubber and tape estimated |
| Right-walkway beam locks (WF7) — 2× M6×40 (clip pack) + 2× M6×20 (91287A137, shared) into M6 rivet nuts | $1 | $1 | $0 | 2026-12-21: screws consolidation — #12 × 2in pack retired — M6×40 from the clip pack, M6×20 from the spray pack + rivet nuts (-10/-10/-11) |
| Walkway finish — powder-coat batch share (room-side steel) + flat-black quart for the exterior plates + sub-plate + touch-up aerosol | $76 | $126 | $176 | 2026-12-21: powder coat (0.5 of the one $100–300 batch with the IBC frame + film saddles) for the room-side walkway steel; exterior plates + sub-plate painted with the panel's Clean Metal Primer + 7776502 flat black (+1 qt), 7776830 touch-up can; the 7769830 rusty-metal primer line retires (+46/+86/+126) |
| Exterior wall-bolt sealant — walkway share (65 of 121 bolts, 2 polyurethane cartridges + primer) | $42 | $43 | $45 | 2026-12-18: new — weather-seal on every exterior M12 wall penetration; SKU pending, est. |
| Left floor-leg cantilever brackets (×5) | $120 | $140 | $175 | 1/4in-wall posts (2×2in, or 4×2in under the 3 punch-out arms) with a top plate + arms + foot plates + ribs |
| Floor-anchor sub-plate (strongback) + self-drilling TEKs + leg bolts | $133 | $179 | $224 | One continuous self-tapped sub-plate under the 5-leg line (the legs sit at ~one X; cross-member pitch not standardized). ~1,900×350×8 steel (material est) + #14×3½″ TEKs (×20) + 20× M12×30 leg bolts into tapped bosses; finalized on the acquired container |
| Deck end seats, 2×1×0.120in tube × 160mm (×4) | $24 | $36 | $48 | 2026-12-25: NEW — a support under each end of the near and far decks |
| Fabrication (brackets, cantilever frame, install) | $345 | $488 | $625 | 11 std + 5 widened brackets, right cantilever frame, 5 left floor-leg brackets, install |
| **Perimeter walkway total** | **$3,238** | **$3,779** | **$4,340** | |
<!-- END costing:walkway -->

---

## 9. Panel Swing Pivot

**Source documents:** [Hinged Light-Trap Panel §4–5](hinged-panel-report.md)

The panel + drum SWING ~56° about a vertical Ø89×8mm CHS pivot post, carrying the punch-out bay inboard of the door plane so the cargo doors close. See the rotation-hardware detail in [Master Shopping List](master-shopping-list.md?system=swing).

<!-- BEGIN costing:swingpivot -->
| Item | Low | Mid | High | Notes |
|------|-----|-----|------|-------|
| 3.500in OD × 0.250in wall welded tube pivot post (2,273mm) | $368 | $368 | $368 | carries ~3.6 kN·m swing cantilever; 2026-12-17: tube $368.23 firm (Metal Supermarkets 96in) + hub/collar est.; Metal Supermarkets / local fab |
| Pivot hub tube — 4-1/2in OD × 1/2in wall DOM, 76in (Ø112 finished) | $250 | $335 | $420 | 2026-12-18m: NEW — was lumped in the post line; est. |
| Pivot thrust collar blank — 1 × 6in A36 flat bar, 6in (Online Metals #12880, Ø150 × 25) | $29 | $29 | $29 | 2026-12-18m: NEW — est. |
| Machine the pivot hub + thrust collar + post journal bands | $250 | $375 | $500 | 2026-12-18m: NEW — hub OD + Ø95 H7 bores, collar, journal polish; est., firm at quote |
| Hub hinge-bracket blocks — 2 × 3in bar, 1 ft (8910K105, 3 blocks) | $100 | $100 | $99 | 2026-12-18m: NEW — est. |
| Pivot fasteners — 7× M12×45 (91280A722, 10-pack): 4 floor plate into weld nuts (93337A700), 3 roof-bracket cap; + split locks (shared) + 3 M10 rivet nuts (95105A199, 10-pack) | $33 | $33 | $33 | 2026-12-21: + M10 rivet nuts 95105A199 $8.12/10 for the roof bracket (its M10×50 bolts + washers come from the door-frame packs); M12×45 pack 7 of 10 |
| Pivot floor mount plate + roof bracket + 3 hinge brackets — cut, drill, weld (fab) | $70 | $95 | $120 | 170×140mm × ¾in floor plate into the left floor-anchor sub-plate; roof bracket (¾in cap, ½in ear, tapped post plug) from stock already bought; 3 welded hub brackets; local fab — Sheets 10/18 |
| Thrust ball bearing, 51118 (Ø90 bore, single-direction) | $80 | $80 | $80 | Bearings Direct $80.03 firm; SF>50 on the 3.24 kN axial |
| iglide J flange bushings, Ø90 bore (×2) | $261 | $261 | $261 | igus JFM-9095-100 $130.53 ea, ships in days (replaced the $211/ea 3-mo-lead GGB DU) |
| Drum support cage — cut + weld (2×2 SHS on the panel frame order) | $70 | $95 | $120 | Local fab |
| Bottom axle beam — 2 × 1-1/2 × 0.120in RHS, 36in | $82 | $82 | $82 | 2026-12-17: $81.91 firm (Metal Supermarkets) |
| Top + bottom wall stays (3/4in turnbuckle + 3001T514 / 3001T714 jaws + jam nuts + spacers) + 4-bolt anchor plates + 4× A36 stay eyes | $376 | $392 | $410 | 2026-11-23: 2× McMaster 2996T533 + 3001T514/714 jaws + 2995T902 jam nuts (firm) + spacers / lugs + anchor plates (est) — was a 5/8in jaw-eye (JETBGV58X6) + eye rods est $90–120; the stay spans 883mm pin to pin, which a 6in turnbuckle could not reach |
| Pivot mount plate material — 2× 3/4 × 7 × 6in low-carbon steel bar (McMaster 9143K797) | $109 | $109 | $109 | 2026-12-17: firm $54.59 each; finished 170 × 140mm |
| Wall-anchor plate material — 1/2 × 6in A36 flat bar, 3 ft (4× 150 × 150) | $40 | $60 | $80 | 2026-12-17: firm $312.55; 12mm is stocked metric in the US as S355, so the design stays 12mm |
| Stay wall-anchor bolts — 8× M16×90 Gr.8.8 + nuts + 16 washers + 8 split locks + exterior sealant + primer share (8 of 121 wall bolts) | $60 | $60 | $61 | 2026-12-18m: NEW — were fab-lot prose; SKU pending, est. |
| Stay-anchor crush sleeves, 1-3/8in OD × 1/4in DOM tube (1 ft → 8 sleeves) | $36 | $36 | $36 | 2026-11-22: one per M16 stay-anchor wall bolt, cut to the measured corrugation hollow; McMaster 7767T761 $35.88/ft firm |
| Fixed door frame — 2×1×0.120in RHS, 2× 240in sticks (also yields the leaf top rail) | $357 | $357 | $357 | Metal Supermarkets $212.47 each, firm; threshold + 2 stiles, not weight-bearing (seal + latch load only) |
| Fixed door frame — header plate + 2 wall tabs, 1/4 × 4in A36 flat bar, 9 ft (door-header-plate) | $100 | $100 | $100 | est., SKU pending; bolts to the container's door header and takes the panel's top EPDM |
| Fixed door frame — welding/fabrication + BOLTED wall attachment (M10 into the container door header, wall tabs, sill screws) + opening-edge U-channel + fixed far box | $255 | $340 | $425 | Local fab |
| Fixed door frame — fixings: 8 M10×50 header bolts + 1 tie bolt, washers, 10 M10 rivet nuts (95105A207) + setting tool (96349A866), 4 M12×70 countersunk tab bolts (91263A945, shared), 6 sill screws (spares) | $73 | $73 | $73 | 2026-12-21: 8 stile anchors into the corner posts → 2 wall tabs + tie bolt + sill screws: −91280A652 11.11, −1 rivet-nut pack 11.43, +1 M12×75 pack 17.93 (−5) |
| Fixed door frame — Sikaflex-1a black polyurethane, stile gaps + header-plate bed (1 cartridge) | $14 | $14 | $14 | 2026-12-21: Sikaflex-1a 6937T93 $14.12 replaces the Maxisil silicone $19.91 (paintable, one sealant product for all steel) (-6/-6/-6) |
| Fixed door frame — 3/8in closed-cell black foam strip under the two corner castings | $10 | $17 | $25 | 2026-12-26: new, estimate (door-casting-foam); order after checkpoint 2 |
| Fixed door frame — fixed-box plate (8 ga A36, 24 × 96in) + 12mm fixed-left ply sheet | $155 | $215 | $275 | 2026-12-18m: NEW — box/doubler plate stock + the 12mm ply (both unregistered); est. |
| Fixed door frame — fixed-left-box bolts: M8×60 (91280A550 25-pack) + washers (shared 91166A270) + weld nuts + compression sleeves cut from the DOM sleeve stock | $31 | $31 | $31 | 2026-12-15: the box seals on the EPDM 20mm off the moved frame; est., SKU pending |
| **Panel swing pivot + door frame total** | **$938.5** | **$1,208.5** | **$1,478.5** | |
<!-- END costing:swingpivot -->

---

## 10. Printmaking — 50 Prints (Cyanotype)

**Source document:** [Chem Shopping List](chemistry-shopping-list.md)

Cyanotype is the chosen process: no silver, no DEA registration, no hazmat shipping, processing in plain water. Cost is lowest of all processes evaluated at this scale.

### 10.1 Chemistry and substrate (50 prints)

> **⚠ Chemistry is a RANGE — pending [Sensitizer Trials](sensitizer-trials.md).** The
> **Mike Ware New Cyanotype** formula: ferric ammonium oxalate and potassium ferricyanide,
> **3:1 ratio by mass**, and **two wet-on-wet coats** over the <!-- BEGIN fact:image_area_m2 -->7.99<!-- END fact:image_area_m2 --> m² active plane.
> Per-print ferric ammonium oxalate is **<!-- BEGIN costing:pcb-amfe-g-range -->194–580<!-- END costing:pcb-amfe-g-range --> g** by concentration tier (Lean ⅓-Ware / Standard ½-Ware / Rich full-Ware —
> operating-manual §0.2), so the chemistry cost spans a wide band until a tier is trialed. **Standard
> (½-Ware) is the working default.**

<!-- BEGIN costing:chemistry-7-1 -->
| Item (50 prints) | Lean (⅓-Ware) | **Standard (½-Ware) — default** | Rich (full-Ware) | Source |
|---|---|---|---|---|
| Ferric ammonium oxalate | 9.7 kg / ~$620 | **14.5 kg / ~$930** | 29 kg / ~$1,860 | Artcraft Chemicals (~$64/kg) |
| Potassium ferricyanide (3:1 ratio) | 3.2 kg / ~$163 | **4.8 kg / ~$245** | 9.7 kg / ~$495 | Artcraft Chemicals ($51/kg) |
| Unbleached cotton muslin, 90″ — 18 × 15-yd bolts (~260 yd) | ~$1,336 | **~$1,336** | ~$1,336 | Marshall Dry Goods ($74.25/bolt) |
| **Cyanotype total — 50 prints** | **~$2,120** | **~$2,510** | **~$3,690** | |
<!-- END costing:chemistry-7-1 -->

*Note: development requires only plain cold water — no darkroom chemistry. The §6 water system provides all wash water.*

*Muslin sizing: one seamless piece per print, <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm -->mm along a 90″ bolt (<!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm across it); 50 prints + 15% waste = ~<!-- BEGIN costing:pcb-muslin-yd -->260<!-- END costing:pcb-muslin-yd --> yd = **<!-- BEGIN costing:pcb-muslin-rolls -->18 × 15-yd bolts<!-- END costing:pcb-muslin-rolls --> ≈ <!-- BEGIN costing:pcb-muslin-run -->$1,336<!-- END costing:pcb-muslin-run --> (~<!-- BEGIN costing:pcb-pp-muslin -->$27<!-- END costing:pcb-pp-muslin -->/print)**.*

### 10.2 Per-print cost (cyanotype — Standard ½-Ware tier; range locked by trial)

| Component | Cost per print (Standard) |
|-----------|---------------|
| Ferric ammonium oxalate (Part A) | ~<!-- BEGIN costing:pcb-pp-amfe -->$19<!-- END costing:pcb-pp-amfe --> |
| Potassium ferricyanide (Part B) | ~<!-- BEGIN costing:pcb-pp-ferri -->$5<!-- END costing:pcb-pp-ferri --> |
| Muslin substrate (~<!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> sq ft, one piece of 90″ cloth + 15% waste) | ~<!-- BEGIN costing:pcb-pp-muslin -->$27<!-- END costing:pcb-pp-muslin --> |
| Water & consumables (6-mil liner, gloves) | ~<!-- BEGIN costing:pcb-pp-consumables -->$3<!-- END costing:pcb-pp-consumables --> |
| **Total per print (Standard)** | **~<!-- BEGIN costing:pcb-pp-total -->$53<!-- END costing:pcb-pp-total -->** |

*Across tiers, chemistry moves the per-print total to ~**<!-- BEGIN costing:pcb-pp-range -->$45 (Lean) – $77 (Rich)<!-- END costing:pcb-pp-range -->**; the [Sensitizer Trials](sensitizer-trials.md) lock the tier. Muslin is ~<!-- BEGIN costing:pcb-pp-muslin -->$27<!-- END costing:pcb-pp-muslin -->/print (see §10.1), so the §10.1 totals = this per-print × 50, less the ~<!-- BEGIN costing:pcb-pp-consumables -->$3<!-- END costing:pcb-pp-consumables -->/print consumables that §10.1 excludes.*

### 10.3 Alternative process cost comparison

The alternatives are materials only; the quantities and shopping lists behind them are in the [Process Comparison](process-comparison.md).

| Process | 50-print total† | Per print | Key constraint |
|---------|----------------|-----------|----------------|
| **Cyanotype** | **~<!-- BEGIN costing:s73-50run-range -->$2,250–3,850<!-- END costing:s73-50run-range -->** (Std ~<!-- BEGIN costing:s73-50run-std -->$2,650<!-- END costing:s73-50run-std -->)‡ | **~<!-- BEGIN costing:s73-pp-range -->$45–77<!-- END costing:s73-pp-range -->** (Std ~<!-- BEGIN costing:s73-pp-std -->$53<!-- END costing:s73-pp-std -->)‡ | None — easiest |
| Gum bichromate, single coat | ~<!-- BEGIN costing:alt-gum-run -->$2,590<!-- END costing:alt-gum-run --> | ~<!-- BEGIN costing:alt-gum-pp -->$52<!-- END costing:alt-gum-pp --> | Hazmat shipping (dichromate); full density takes 4–8 coats, ~<!-- BEGIN costing:alt-gum4-pp -->$127<!-- END costing:alt-gum4-pp --> per print at four |
| Van Dyke Brown | ~<!-- BEGIN costing:alt-vandyke-run -->$7,230<!-- END costing:alt-vandyke-run --> | ~<!-- BEGIN costing:alt-vandyke-pp -->$145<!-- END costing:alt-vandyke-pp --> | DEA form; silver nitrate price volatility |
| Ilford RC paper | ~<!-- BEGIN costing:alt-rc-run -->$14,640<!-- END costing:alt-rc-run --> | ~<!-- BEGIN costing:alt-rc-pp -->$293<!-- END costing:alt-rc-pp --> | Paper rolls very expensive at this size |
| Liquid Light on muslin | ~<!-- BEGIN costing:alt-liquid-run -->$14,560<!-- END costing:alt-liquid-run --> | ~<!-- BEGIN costing:alt-liquid-pp -->$291<!-- END costing:alt-liquid-pp --> | Contact Rockland for bulk pricing |
| Salt print | ~<!-- BEGIN costing:alt-salt-run -->$17,810<!-- END costing:alt-salt-run --> | ~<!-- BEGIN costing:alt-salt-pp -->$356<!-- END costing:alt-salt-pp --> | 3× more silver than Van Dyke — not recommended |

*Silver nitrate is the cost driver for Van Dyke, salt print, and Liquid Light. Cyanotype and single-coat gum bichromate are the only processes under $5,000 for a 50-print run.*

*‡ Cyanotype chemistry is a **range** pending [Sensitizer Trials](sensitizer-trials.md) — the per-print ferric ammonium oxalate (and the 50-print chemistry cost) spans the concentration tier (Lean → Rich, <!-- BEGIN costing:pcb-tier-x -->3<!-- END costing:pcb-tier-x -->×) times the unmeasured muslin coverage (<!-- BEGIN costing:pcb-cov-range -->100–180<!-- END costing:pcb-cov-range --> ml/m²/coat, <!-- BEGIN costing:pcb-cov-x -->1.8<!-- END costing:pcb-cov-x -->×): up to ~<!-- BEGIN costing:pcb-chem-x -->5.4<!-- END costing:pcb-chem-x -->× end to end. Muslin is ~<!-- BEGIN costing:pcb-muslin-run -->$1,336<!-- END costing:pcb-muslin-run --> a run, ~<!-- BEGIN costing:pcb-pp-muslin -->$27<!-- END costing:pcb-pp-muslin --> per print (§10.1). The Standard (½-Ware) tier is the working default.*

---

## 11. Transportation

**Source document:** [Transportation](container-transport-options.md)

Costs are **per deployment** (one move). The container requires no oversize/overweight permit when empty on Interstate highways.

### 11.1 Commercial hire (no CDL required)

| Move type | Option | Per-move cost |
|-----------|--------|--------------|
| Local (<30 miles) | Tilt-bed delivery truck | <!-- BEGIN costing:pcb-delivery-local -->$300–$500†<!-- END costing:pcb-delivery-local --> |
| Short haul (30–100 miles) | Tilt-bed delivery truck | <!-- BEGIN costing:pcb-delivery-short -->$500–$1,200†<!-- END costing:pcb-delivery-short --> |
| Long distance (100–300 miles) | Semi flatbed | <!-- BEGIN costing:pcb-delivery-long-row -->$1,200–$2,500†<!-- END costing:pcb-delivery-long-row --> |
| Cross-country (>1,000 miles) | Semi flatbed | <!-- BEGIN costing:pcb-delivery-xc -->$3,500–$6,000†<!-- END costing:pcb-delivery-xc --> |

*If no forklift at destination: add $200–$1,200 for crane truck or forklift rental.*

### 11.2 Self-haul (capital investment, requires CDL)

| Equipment | Purchase cost | Notes |
|-----------|--------------|-------|
| QuickLoadz 20k trailer (self-loading, no crane needed) | <!-- BEGIN costing:pcb-trailer -->$30,000–$40,000†<!-- END costing:pcb-trailer --> | F-250+ pickup required |
| Container chassis 20 ft (used gooseneck) | $5,000–$15,000† | Requires crane/forklift at destination |
| Used Class 7 tilt-bed truck | $65,000–$100,000† | Class B CDL required |

*Self-haul only makes economic sense if the container will be moved 60–80+ times (break-even vs. hire at ~$600/move).*

### 11.3 Chassis + semi rental (frequent repositioning, CDL required)

| Item | Day rate† | Week rate† |
|------|----------|-----------|
| Container chassis (FlexiVan FlexiDay) | $30–$60 | $175–$350 |
| Semi tractor (Penske/Ryder) | $200–$400 | $1,000–$1,800 |
| **Combined** | **$230–$460/day** | **$1,175–$2,150/wk** |

---

## 12. Licenses & Permits

**Source document:** [Transportation](container-transport-options.md); location permit costs are estimates not covered by existing research.

### 12.1 CDL (if self-hauling)

<!-- BEGIN costing:cdl -->
| Item | Cost† |
|------|-------|
| DOT medical examination | $75–$150 |
| DMV fees (CLP + CDL + tests) | $170–$220 |
| CDL training — budget private school (Class A) | $2,000–$3,000 |
| CDL training — mid-range / community college (Class A) | $4,000–$6,200 |
| **CDL all-in (community college + medical + DMV)** | **~$4,245–$6,570** |
<!-- END costing:cdl -->

*CDL Class A is recommended — covers both tilt-bed truck operation (Class B) and semi tractor operation (Class A). El Camino College Torrance: $5,995 all-inclusive including DMV fees. WIOA funding may cover full tuition for eligible applicants.*

*CDL is only required if self-hauling. Commercial hire (§11.1) requires no license from the customer.*

### 12.2 Location / filming permits

Permit requirements vary by jurisdiction. Estimates below are based on general knowledge — no specific research document covers this.

| Location type | Permit | Typical cost | Notes |
|---------------|--------|-------------|-------|
| Public road / street (California) | City/county film permit | $0–$500/day | Many small cities waive fees for non-commercial art |
| LA County parks | Parks filming permit | $250–$500/day | Recreation & Parks Dept |
| California State Parks | State filming permit | $200–$500/day | CDPR Film Office |
| Private land | Negotiated with landowner | $0–$2,000/day | Most affordable for rural locations |
| Federal land (BLM, Forest Service) | Special Use Permit | $50–$150 processing fee + $150–$1,500/day | Site-specific |
| Commercial operation (selling prints) | Business license | $50–$200/year | City of operation |

*For a non-commercial art/documentary deployment at a single location: budget <!-- BEGIN costing:pcb-permit-range -->$0–$500<!-- END costing:pcb-permit-range --> for permit costs. For regular commercial touring: budget $500–$2,000/deployment.*

### 12.3 Section total

<!-- BEGIN costing:licenses-permits -->
| Item | Low | Mid | High |
|------|-----|-----|------|
| CDL Class A — training + DOT medical + DMV (High only: self-haul; one-time, §12.1) | $0 | $0 | $6,570 |
| Location permit (§12.2) | $0 | $200 | $500 |
| Business license (annual, prorated) | $10 | $25 | $50 |
| Misc. (insurance certificate, site access) | $0 | $75 | $200 |
| **9. Licenses & permits total** | **$10** | **$300** | **$7,320** |
<!-- END costing:licenses-permits -->

*The baseline is commercial hire (§11.1), which needs no CDL, so Low and Mid carry permits only. High carries the one-time CDL for self-hauling. The permit lines recur per deployment (non-commercial art use).*

---

## 13. Ongoing Operating Costs (After Build)

### Per print (cyanotype, after initial capital spent)

<!-- BEGIN costing:running-per-print -->
| Item | Cost |
|------|------|
| Muslin substrate | ~$27 |
| Sensitizer chemistry (Standard tier) | ~$24 |
| Water (30 gal Blue, tanker at ~$0.01/gal) | ~$0.30 |
| Processing consumables (liner, gloves, citric acid, pH) | ~$3 |
| Filter cartridges, amortized (est.) | ~$5 |
| Roller, brush and glove restock (one printing session) | ~$50 |
| **Per-print running cost** | **~$109** |
<!-- END costing:running-per-print -->

### Per deployment

<!-- BEGIN costing:running-per-deployment -->
| Item | Cost |
|------|------|
| Transport (short haul, commercial hire — §2 delivery line) | $300–$800 |
| Water resupply (tanker) | $25–$50 |
| Location permit (§12.3) | $0–$500 |
| Waste-water collection (licensed hauler, one pickup) | TBC |
| **Per-deployment overhead, before waste collection** | **~$325–$1,350** |
<!-- END costing:running-per-deployment -->

---

## 14. Complete Budget Scenarios

### Scenario A — Minimum viable build, local use, commercial hire transport

<!-- BEGIN costing:scenario-a -->
| Item | Cost |
|------|------|
| Container (WWT) + delivery | $1,800 |
| Interior conversion (minimal) | $205 |
| Pinhole plate | $250 |
| Film plane mechanism (4-corner U-channel + rod end, incl. wall-seat saddles) | $4,652 |
| Water system (incl. processing tray, spray bar, IBC stacking frame) | $10,155 |
| Power & electrical system (solar · 1× LiFePO4 · distribution · lighting · protection · master pump switch) | $4,979 |
| Ventilation & cooling system (2 fans · evap cooler + inverter · light-safe baffle-duct fab · shade canopy) | $1,175 |
| Revolving drum light trap (plastic-skin custom fabrication) | $4,611 |
| Perimeter walkway (4 sections, removable, GRP grating) | $3,238 |
| Panel swing pivot + fixed door frame (Ø89 pivot + bearings + cage + wall stays + door frame) | $3,209 |
| Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle) | $2,714 |
| Chemistry prep shelf (fold-down board + tap trunk extension) | $285 |
| Cyanotype chemistry + substrate (50 prints) | $2,120 |
| Transport per deployment (local) | $400 |
| Permits (minimal) | $50 |
| **Scenario A total** | **~$39,843** |
<!-- END costing:scenario-a -->

### Scenario B — Recommended build, regional deployment

<!-- BEGIN costing:scenario-b -->
| Item | Cost |
|------|------|
| Container (CW) + delivery | $3,150 |
| Interior conversion (full) | $235 |
| Pinhole plate | $395 |
| Film plane mechanism (4-corner U-channel + rod end + wall-seat saddles) | $5,006 |
| Water system (incl. processing tray, spray bar, IBC stacking frame) | $10,906 |
| Power & electrical system (solar · 1× LiFePO4 · distribution · lighting · protection · master pump switch) | $5,279 |
| Ventilation & cooling system (2 fans · evap cooler + inverter · light-safe baffle-duct fab · shade canopy) | $1,235 |
| Revolving drum light trap (plastic-skin custom fabrication) | $4,939 |
| Perimeter walkway (4 sections, removable, GRP grating) | $3,779 |
| Panel swing pivot + fixed door frame (Ø89 pivot + bearings + cage + wall stays + door frame) | $3,657 |
| Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle) | $2,724 |
| Chemistry prep shelf (fold-down board + tap trunk extension) | $294 |
| Cyanotype chemistry + substrate (50 prints) | $2,510 |
| Rodenstock Apo-Ronar 1,200mm lens | $800 |
| Transport per deployment (50–100 miles) | $900 |
| Permits (typical public land) | $300 |
| **Scenario B total (excl. CDL)** | **~$46,109** |
<!-- END costing:scenario-b -->

### Scenario C — Full production, own transport, CDL

<!-- BEGIN costing:scenario-c -->
| Item | Cost |
|------|------|
| Scenario B build (less the $900 commercial transport, replaced here by owned transport) | $45,209 |
| CDL Class A training + medical + DMV | $6,570 |
| QuickLoadz self-loading trailer | $35,000 |
| Ford F-350+ pickup (if needed) | $50,000–$80,000 (new) |
| **Scenario C total** | **~$136,779–$166,779** |
<!-- END costing:scenario-c -->

*Own transport only makes sense if the camera will be deployed frequently. For fewer than 60 moves, commercial hire is cheaper.*

---

## 15. Cost Confidence

Most lines are firm registry prices ([Master Shopping List](master-shopping-list.md)). These remain
estimates, and the scenario bands in §14 carry them:

| Item | Basis | Status |
|------|-------|--------|
| Wall-seat saddle plate (ICP-11, 4 saddles) | 5/16in + 3/8in A36 plate, cut; welded by the owner | Estimate; firmed by a fab quote once the blueprints are final |
| Pinhole carrier set | 0.05mm aluminum shim on 6061 discs; $20–40 each if a laser shop drills the holes | Open: who makes the holes is not decided |
| Location permit fees (§12) | Typical jurisdiction fees | Varies by jurisdiction |
| Commercial photography insurance | General liability + inland marine, ~$800–$2,000/year | Not in the budget; not researched |
| Site preparation (leveling, power, fencing) | $0–$5,000 | Not in the budget; site-specific |

The alternative-process figures in §10.3 (Liquid Light and the silver-nitrate processes) are
comparison estimates only. They are not part of the budget.

## 16. See Also

- [Master Shopping List](master-shopping-list.md) — the itemized by-type BOM
- [Cost Analysis](cost-analysis-report.md) — scenario cost modeling and levers
- [Proposal](funding-proposal.md) — the funding case
