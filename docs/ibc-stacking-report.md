<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# IBC Stacking System

## 1. Purpose

TBS-001's three-circuit water system requires four 1,000 L caged composite totes arranged in a
2×2 stack in the right end zone of the container. Two Blue supply
totes (IBC-1 and IBC-2) sit on top; one Brown recycle tote (IBC-3) and one Waste tote
(IBC-4) sit on the bottom. A welded mild steel **restraint-only** frame restrains all four direct-stacked totes for transport, and maintains a <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor
between the near and far columns for internal pipe routing, valves, and the Corridor
Plumbing Panel.

The body of the report covers what the stacking system is and why; the shop drawings for every fabricated part are in [Appendix A](#appendix-a-fabrication-drawings).

**Design goals:**

- Restrain 4× 1,000 L caged totes in a 2×2 direct-stack (2 columns × 2 tiers)
- Restrain all totes for road transport with weld-on lashing rings
- Maintain a central plumbing corridor for pipe routing and valve access
- Enable external fill and drain without opening cargo doors
- Fit within the <!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm -->mm container ceiling height with adequate clearance

<!-- brochure:skip -->
**Interactive 3D model** — the four IBC totes, the welded stacking frame, and the plumbing corridor. Drag to orbit, scroll to zoom.

<div class="sketchfab-embed-wrapper">
  <div style="position:relative;width:100%;padding-bottom:56.25%;">
    <iframe title="TBS-001 IBC Model" frameborder="0" allowfullscreen mozallowfullscreen="true" webkitallowfullscreen="true" allow="autoplay; fullscreen; xr-spatial-tracking" execution-while-out-of-viewport execution-while-not-rendered web-share src="https://sketchfab.com/models/8d091c60e93848f38e26c9c89a08cbc8/embed" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"></iframe>
  </div>
  <p style="font-size: 13px; font-weight: normal; margin: 5px; color: #4A4A4A;"><a href="https://sketchfab.com/3d-models/tbs001-ibc-model-8d091c60e93848f38e26c9c89a08cbc8?utm_medium=embed&utm_campaign=share-popup&utm_content=8d091c60e93848f38e26c9c89a08cbc8" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">TBS001 - IBC Model</a> by <a href="https://sketchfab.com/alvin91403?utm_medium=embed&utm_campaign=share-popup&utm_content=8d091c60e93848f38e26c9c89a08cbc8" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">alvin91403</a> on <a href="https://sketchfab.com?utm_medium=embed&utm_campaign=share-popup&utm_content=8d091c60e93848f38e26c9c89a08cbc8" target="_blank" rel="nofollow" style="font-weight: bold; color: #1CAAD9;">Sketchfab</a></p>
</div>
<!-- brochure:endskip -->

---

## 2. IBC Totes

### 2.1 Specification

| Parameter | Value |
|-----------|-------|
| Model | Basco 275-gal UN-rated caged tote (the reference tote; same envelope as the Schütz Ecobulk MX 1000), sold in the US as **<!-- BEGIN fact:ibc_nominal_gal -->275<!-- END fact:ibc_nominal_gal --> gal** |
| Capacity | <!-- BEGIN fact:ibc_nominal_gal -->275<!-- END fact:ibc_nominal_gal --> US gal = <!-- BEGIN fact:ibc_nominal_l -->1,041<!-- END fact:ibc_nominal_l --> L brim per tote, about 4% more than the European 1,000 L size. The design caps each fill at <!-- BEGIN fact:ibc_capacity_l -->1,000<!-- END fact:ibc_capacity_l --> L, leaving <!-- BEGIN fact:ibc_capacity_margin_l -->41<!-- END fact:ibc_capacity_margin_l --> L of headspace. All four totes are identical; working fills are set in the [Water System Report](water-system-report.md) §1 |
| Overall dimensions | 1,200 × 1,000 × 1,160mm (L × D × H) — Basco 47.24 × 39.37 × 45.67" ([Basco 275-gal tote](https://bascousa.com/275-gallon-hdpe-ibc-tote-2-inch-ball-valve-un-rated.html)), the same as the Schütz MX 1000 ([Schütz Ecobulk MX datasheet, 08/2023](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/)). **Largest tote that fits: <!-- BEGIN fact:ibc_tote_max_l_mm -->1,200<!-- END fact:ibc_tote_max_l_mm -->mm long × <!-- BEGIN fact:ibc_tote_max_w_mm -->1,013<!-- END fact:ibc_tote_max_w_mm -->mm wide**, set by the front bars and by the walkway corner bolts opposite the walkway arm's back plate. A true 48 × 40" pallet (1,219 × 1,016mm) does not fit. Many US listings round 1,200 × 1,000mm up to 48 × 40", so measure the tote, not the listing (§11) |
| Inner bottle | 1,162 × 965 × 1,010mm (Basco replacement bottle, 45.75 × 38 × 39.75" — [Basco](https://bascousa.com/275-gallon-natural-ibc-replacement-bottle-un-rated.html)); the top cap sits on its top surface, below the cage top rail |
| Pallet format | Galvanized steel-frame pallet, four-way entry (Basco) |
| Pallet base height | 150mm, worst-case placeholder (not published); measure on a purchased tote |
| Cage upright tube | Ø25mm |
| Cage top rail | 25mm OD |
| Bottom outlet | Ordered with an outlet valve ending in a 2" NPS male thread, bottom center of the 1,000mm face (the walkway face here). Every tote draws by dip tube through its top cap (the top-tier outlets also sit inside the film plane's travel envelope), so all four valves stay shut and capped; IBC-3's and IBC-4's double as maintenance clean-outs ([Plumbing Report §3.1](plumbing-report.md)). Factory valve options for reference: S60×6 coarse on the Schütz, 2" NPS male on ULINE H-3886, and Schütz DN80 butterfly, DN150 screw-on butterfly and DN50 ball valves ([datasheet](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/)). Outlet height above the base (`IBC_VALVE_Z`) is confirmed by Schütz |
| Top fill cap | DN150 / 6" opening; fitted with a two-port cap (two 2" NPT ports). One port takes the inflow (IBC-1, IBC-2: the X1 fill; IBC-3: the DV-01 recycle; IBC-4: the waste), the other the dip-tube draw. Every tote breathes through a 2" NPS pressure/vacuum vent in the bottle top beside the cap ([Plumbing Report §3.1](plumbing-report.md)) |
| Stacking rating | 2-high in transport for contents up to density 1.5; 4-high static ([Schütz datasheet](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/)) |
| Fill | **through the top cap**; top tier: the cage top sits <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm under the ceiling; bottom tier: the design takes 50mm from the cap top to the upper tote's pallet underside (the gap IBC double-stack kits require on steel pallets, e.g. [Willsgarden](https://willsgarden.com/ibc-tote-double-stack-kit-standard-flow)). Both to be confirmed on a supplied tote |
| Tare weight | 65 kg per tote, design value. Published: 56 kg (steel pallet) / 59 kg (plastic pallet) for the Schütz MX 1000 ([datasheet](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/)), 128 lb / 58 kg for ULINE H-3886 |
| Full weight (at the <!-- BEGIN fact:ibc_capacity_l -->1,000<!-- END fact:ibc_capacity_l --> L design ceiling) | ~1,065 kg per tote |
| Total tare (4 totes) | ~260 kg; water load see [weight-distribution report](weight-distribution-report.md) |

**Cut cage corner, both upper totes.** The container's two corner castings at the sealed end reach 124mm in from the side wall, 123mm in from the end wall and down to Z2,296mm, below the top of the upper cages (Z2,333mm). So each upper tote has the wall-side rear corner of its cage cut off before it goes in: the two top rails end 198mm short of the corner, the corner post is cut 1,074mm above the pallet's underside (just under the bottle's top), and a 293mm piece of 1in square tube is clamped across under the two rail ends, 10mm behind the casting (Stacking Sheet 4). Only the bottle is then under the casting, 43mm below it. The cut does not raise the stress in the cage under the straps. A cut cage has no stacking rating: nothing may stand on it, and an upper tote must not be used as a lower one. These are nominal sizes: measure the castings and the cages before cutting ([Build Checkpoints](build-checkpoints.md)).

### 2.2 Tote Assignments

| Tote | Position | Circuit | Function |
|------|----------|---------|----------|
| IBC-1 | Top tier, near column | Blue (clean supply) | Clean water for the spray bar; filled through BV-16 and drawn by dip tube through BV-12 |
| IBC-2 | Top tier, far column | Blue (clean supply) | Clean water; filled through BV-17 and drawn by dip tube through BV-13 |
| IBC-3 | Bottom tier, near column | Brown (recycled) | Filtered wash-water buffer, reused for the first wash (pumped out through X3) |
| IBC-4 | Bottom tier, far column | Black (waste) | Contaminated water held for off-site disposal (pumped out through X4) |

### 2.3 Layout

| Parameter | Value |
|-----------|-------|
| Near column Yd | 46–1,046mm (46mm off the near/pinhole wall) |
| Far column Yd | 1,316–2,316mm (46mm off the far wall) |
| Column X range | 4,693–5,893mm (flush to the sealed end wall) |
| Plumbing corridor | Yd=1,046–1,316mm (<!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm gap between columns) |
| Single IBC height | 1,160mm |
| Stacked height (2 totes, direct-stack cage-on-cage) | <!-- BEGIN fact:ibc_stack_height_mm -->2,333<!-- END fact:ibc_stack_height_mm -->mm (2 × 1,160mm totes + 2 layers of ¼in friction pads, §4.4 — no deck between tiers) |
| Ceiling clearance | <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm (<!-- BEGIN fact:container_height_mm -->2,388<!-- END fact:container_height_mm --> − <!-- BEGIN fact:ibc_stack_height_mm -->2,333<!-- END fact:ibc_stack_height_mm -->mm) — tight but transport-validated (see [weight report](weight-distribution-report.md)) |

---

## 3. Stacking Frame — Restraint-Only Deep 4-Leg Box

### 3.1 General Arrangement

The 1,000L caged totes **direct-stack cage-on-cage** — the upper tote's pallet runners
bear on ¼in friction pads laid on the lower tote's cage top (§4.4), leaving only <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm of ceiling headroom.
There is no room for (and no need for) a load-bearing platform deck between tiers, so
the frame is **restraint-only**: it carries no vertical service load, it only keeps the
totes from moving during transport.

The frame is a **deep 4-leg box** at the IBC front, spanning the plumbing corridor: a
**front pair** of full-height 2×2×0.120in uprights at the corridor mouth and a **back pair**
~450mm behind, tied by butt-jointed top and bottom rings, on four floor-flange feet (the
front pair shifted toward the sealed end so their plates clear the processing-tray rim). Transport restraint is provided by:

- **front retaining bars** across each column at the IBC front that stop
  the totes sliding out the open front, each end dropped into an L-cleat — screwed to the
  upright at the corridor end, on a wall hanger bolted through the side wall at the wall end. Cleats, hangers and bars go on
  after the totes: they stand 90mm and 24mm into each tote's way in;
- **Weld-on lashing rings** on the front bars, with ratchet straps over each stack;
- the totes are otherwise trapped by the container side walls (46mm gap) and sealed end wall.

The box carries the **Corridor Plumbing Panel** (pumps) and its **drain-riser backing spine**
on the back uprights, and gives the right-walkway cantilever arms their bolt-on point on the
front uprights — so it is the **shared metal structure of the IBC plumbing corridor**, not just a
tote-restraint frame. The panel brackets, the side-panel pipe-run L-brackets, the ribbon cross-beams,
and the walkway-arm connection are validated and scheduled in §3.4–3.5 alongside the tote restraint.

![TBS-001 IBC Stacking — Sheet 1: Cross-Section Elevation](assets/ibc-stacking-sheet1.png)

![TBS-001 IBC Frame — Sheet 1: Front Elevation](assets/ibc-frame-sheet1.png)

### 3.2 Frame Specification

| Parameter | Value |
|-----------|-------|
| Material | 2×2×0.120in RHS mild steel (A500 Grade B) |
| Uprights | 4 full-height (deep 4-leg box: front pair at the corridor mouth + back pair ~450mm behind), tied by butt-jointed top + bottom rings |
| Floor anchorage | 4 × 6 × 4 × ½in (152 × 102 × 12.7mm) flange-plate feet (the upright plus a corridor-side tab), each bolting (2 × M12 in the tab) to a shared steel **floor-anchor sub-plate** that self-taps into the container's cross-members (§3.6); the two front feet are shifted toward the sealed end so the plate clears the processing-tray rim |
| Front retaining bars | **8 × 2 × 1 × 0.120in RHS** (50.8 × 25.4 × 3mm) — **two per tote face** (upper + lower), wall → upright per column, standing ¼in proud of the front uprights (a ¼in packer behind each corridor-end cleat) so the back face stays 0.95mm off the tote. Two per face so the loaded-transport case passes (§3.4) |
| Friction pads | **¼in SBR rubber pads** under the tote interfaces (2 on the floor + 2 on the lower-tote cage tops): 3 pads under each long pallet runner, 24 in all — resists half the tote weight against the forward thrust (§3.4) |
| Wall joist hangers | **8 × identical 2-bolt wall hanger** — a 3/16in inside plate with the bar's 5/16in L-cleat welded to it (W5) — one per bar, each **through-bolted (2 × M12×75) to an exterior backing plate** (M12×75 spans the 8mm plate + corrugation + 4mm hanger grip, two shim washers under the head), each with a steel **crush sleeve** filling the corrugation hollow; 16 wall penetrations in all |
| Exterior backing plates | 8 × 5/16 × 2-1/2in (63.5mm) A36 flat bar × 205.8mm (one per hanger), on the **outside** of the container side walls (hex heads outside) — spread the totes' transport thrust into the thin corrugated wall so the bolts can't pull through |
| Weld-on lashing rings | 4 on the top tier's lower front bars (the strap front ends) + 4 on the end wall; 2,000 lb (~<!-- BEGIN fact:strap_assembly_wll_kg -->907<!-- END fact:strap_assembly_wll_kg --> kg) assembly WLL (2" strap-limited), 2 straps per stack |
| Panel mount | the box carries the Corridor (pump) Plumbing Panel + drain-riser spine on the back uprights, and the right-walkway cantilever arms on the front uprights |
| Frame weight | ~<!-- BEGIN weight:wt-c-ibc-restraint-frame -->145<!-- END weight:wt-c-ibc-restraint-frame --> kg — every cut member in the [cut list](#39-member-cut-list) (section × length × 7,850 kg/m³) + the M12 hardware + 8% weld/primer + the 24 friction pads; see the [weight report](weight-distribution-report.md) |
| Joints | Welded (fillet weld throughout — sizes scheduled in §3.5); the front bars are screwed into their L-cleats and the corridor-end cleats to the uprights (BC), and the walkway-arm connection is a bolted end-plate (CJ), not frame welds |

![TBS-001 IBC Frame — Sheet 2: Side Elevation](assets/ibc-frame-sheet2.png)

![TBS-001 IBC Frame — Sheet 3: Plan View at Platform Level](assets/ibc-frame-sheet3.png)

### 3.3 Direct-Stack Junction

The upper tote's pallet runners bear on the lower tote's galvanized cage top rail through
three ¼in friction pads per runner (§4.4) — no platform or lip. This is the totes' normal
warehouse cage-on-cage stacking interface, rated for a full upper tote.

### 3.4 Structural Validation (transport restraint) — FMCSA 49 CFR 393.102

The frame carries **no vertical service load** (the totes stack on themselves), so there is no
platform-beam bending case. The governing case is **transport restraint**: the totes must not shift
when the container is moved by road — and, because the camera is designed to run **self-contained**, it deploys with the **Blue totes full**. The restraint is
therefore designed for the loaded case, not just the drained one.

**Load basis — [FMCSA 49 CFR 393.102](https://www.law.cornell.edu/cfr/text/49/393.102)** (the US federal cargo-securement performance criteria for commercial road transport). Two criteria, each applied separately: the **breaking-strength** case, **0.8 g forward** (braking), 0.5 g rearward and 0.5 g lateral, must not exceed the restraint's breaking strength; the **working-load-limit** case, 0.435 g forward, 0.5 g rearward and 0.25 g lateral, must not exceed its working load limit. Steel members are checked against **yield** in both cases, which is conservative for a breaking-strength criterion; no further safety factor is applied, so the reported SF is capacity over demand. A blocking (positive-restraint) device must carry **BC ≥ m · g · (c − mat credit)**. Part 393 credits **no friction** for bare surfaces; an unrated friction mat resists **50% of the weight** on it ([49 CFR 393.108(g)](https://www.law.cornell.edu/cfr/text/49/393.108)). Tiedowns must have an aggregate working load limit of at least **half the cargo weight** ([49 CFR 393.106(d)](https://www.law.cornell.edu/cfr/text/49/393.106)). Forward (0.8 g) governs: it is the only direction with no wall to trap the totes (the side walls trap laterally, the sealed end wall rearward). The design mass is a full top-tier Blue tote, **965 kg** (65 kg tare + <!-- BEGIN fact:blue_fill_per_tote_l -->900<!-- END fact:blue_fill_per_tote_l --> L). Computed in [`ibc_frame_load.py`](https://github.com/alvinr/tbs/blob/main/src/generators/ibc_frame_load.py).

The forward thrust is blocked by the **front retaining bars**, seated in front of the tote face, ¼in proud of the front uprights and standing ¼in proud of the uprights, which gives each bar a **1in (25.4mm) depth in the load direction** (weak-axis bending). A single bar per tote face fails this case (bending SF **<!-- BEGIN ibcload:single_bar_sf -->1.07<!-- END ibcload:single_bar_sf -->**). The design therefore uses **two bars per tote face** sharing the thrust, plus friction matting to cut the demand:

<!-- BEGIN ibcload:transport_table -->
| Element | Demand (loaded, 0.8 g) | Capacity | SF (bar-alone) | SF (+ friction mat) |
|---|---|---|---|---|
| Front retaining bar — bending (2 × 2 × 1 × 0.120in (50.8 × 25.4 × 3mm), weak-axis) | 495 N·m | 1,063 N·m | **2.15** | **5.73** |
| Front retaining bar — WLL case (0.435 g) | 269 N·m | 1,063 N·m | 3.95 | — |
| Wall-hanger bolts (2 × M12×75 Gr.8.8 per bar) | 1,893 N | 80,900 N | 43 | — |
| Wall bearing (5/16in × 2½in × 205.8mm plate, 1.6mm wall, 2 holes) | 1,893 N | 15,400 N | 8.1 | — |
| Bar → upright cleat (worst of 6 screws BC-U, pull-out of the 3mm wall) | 2,063 N | 5,690 N | 2.8 | 7.4 |
| Cleat front plate — bending at the upright's edge, breaking | 170 N·m | 370 N·m | 2.2 | 5.8 |
| Tiedown straps — aggregate WLL vs ½ tote weight (2 straps/stack) | 4,733 N | 17,800 N | 3.8 | — |
<!-- END ibcload:transport_table -->

The two bars give **defense in depth**: as positive blocking they pass on their own (**SF <!-- BEGIN ibcload:bar_sf -->2.15<!-- END ibcload:bar_sf -->**, pads degraded or absent); the friction pads' 50% credit lifts the margin to **SF <!-- BEGIN ibcload:bar_mat_sf -->5.73<!-- END ibcload:bar_mat_sf -->**. Everything downstream of the bars is comfortably strong — the wall-hanger bolts, the corrugated-wall bearing (backing-plate-spread), the cleat screws and plates, and the tiedown straps all clear SF ≥ <!-- BEGIN ibcload:downstream_min_sf -->2<!-- END ibcload:downstream_min_sf -->. On the return trip, with the Blue totes **drained**, every element clears SF ≥ <!-- BEGIN ibcload:drained_min_sf -->31<!-- END ibcload:drained_min_sf -->.

- **Front retaining bars** (two per tote face, 2 × 1 × 0.120in RHS, ~1,046mm span) share each tote's forward thrust into the floor feet + wall hangers.
- **Wall joist hangers** — **one identical 2-bolt hanger per bar**, each **through-bolted (2 × M12×75) to a 5/16 × 2-1/2in (63.5mm) flat-bar exterior backing plate, 205.8mm long** on the outside of each side wall — the plate spreads the bolt load so the thin corrugated wall cannot pull through. That is 16 wall penetrations in all (8 hangers × 2 bolts). M12×75 (91280A734, partial thread — the one zinc wall-bolt length across the IBC frame, film plane and walkway) spans the ~42mm sandwich (8mm plate + corrugation + 4mm hanger), with two shim washers under the head on the outside so the nut and tail inside sit where a 70mm bolt's would. The wall is one 1.6mm corrugated sheet, so a 1in OD × 0.188in wall steel **crush sleeve** on each bolt fills the corrugation hollow behind the backing plate; without it the bolt preload would collapse the corrugation. Each sleeve is cut to the hollow measured on the purchased container (see [Walkway §3.1](walkway-report.md#31-cantilever-bracket-design) for the shared detail and check). **Both ends of the bar use the same L-cleat** — the corridor-end **BC-C** and the wall-end **BC-W** each seat the bar on a 5/16in L whose front plate lies on the bar's front face, and 2 × #12-14 × ¾in self-drilling screws fix the front plate to the bar's front wall. The L carries the thrust; the screws only keep the bar in the L, and nothing passes through the bar toward the tote. At the corridor end the front plate runs on across the upright's front face and is screwed there through the packer (BC-U, 6 × #12-14 × 1¼in per cleat).
- **Corridor-end cleat, check** — each bar end pushes with <!-- BEGIN ibcload:bar_end_n -->1,893<!-- END ibcload:bar_end_n --> N. The bar bows and bears on the plate's far end, 90mm out from the upright, so the plate pries at the screws and the column nearest the bar pulls hardest. One screw's pull-out from the upright's 3mm wall follows [AISI S100-16 Eq. J4.4.1-1](https://cfsei.memberclicks.net/assets/docs/research_report/RP19-1_Strength%20of%20Steel-To-Steel%20Screw%20connections%20-%20Update%20to%20Provisions_s.pdf). Bent over the upright's edge, the front plate reaches yield at <!-- BEGIN ibcload:plate_yield_sf -->0.9<!-- END ibcload:plate_yield_sf --> of this load without the friction pads (<!-- BEGIN ibcload:plate_yield_mat_sf -->2.4<!-- END ibcload:plate_yield_mat_sf --> with them) and does not break, which is what the 0.8 g case asks.
- **Friction pads** under each tote interface are the primary friction lever — they resist half the tote weight, lifting the bar margin about 2.7× and directly answering the "totes must not shift" requirement.
- **Weld-on lashing rings + 2 straps/stack** (2,000 lb / ~<!-- BEGIN fact:strap_assembly_wll_kg -->907<!-- END fact:strap_assembly_wll_kg --> kg per tie-down, ring-limited) provide vertical tie-down against the forward-tipping mode of the tall loaded stack (CG Z≈1,345mm) and supplement lateral restraint; the totes are otherwise wall-trapped.
- **Floor feet** (6 × 4 × ½in, 2 × M12 each) bolt to a shared floor-anchor sub-plate (§3.6) that self-taps into the steel cross-members, anchoring the uprights against uplift and transferring loads into the container structure.

**Service + walkway load cases** (the same frame also carries the plumbing panel and the walkway — both **non-governing** vs the transport case):

- **Plumbing panel + pumps** — the panel mass is summed from its parts (ply, pumps, ACC-01, water-filled pipe, valves and clips — [`plumbing_panel_mass.py`](https://github.com/alvinr/tbs/blob/main/src/generators/plumbing_panel_mass.py), ~50 kg). Taken entirely on the 6 rear-panel brackets it is under 100 N per bracket, static — trivial (SF ≫ 10).
- **Right-walkway cantilever** — each of the 2 arms carries ~22 kg dead + a 1 kN person point load at the deck edge (<!-- BEGIN ibcload:arm_reach_mm -->344<!-- END ibcload:arm_reach_mm --> mm out from the upright) = a **<!-- BEGIN ibcload:arm_moment_nm -->418<!-- END ibcload:arm_moment_nm --> N·m moment into the front upright**: the 50.8 RHS upright bends at **SF <!-- BEGIN ibcload:upright_sf -->6.6<!-- END ibcload:upright_sf -->**, and the arm→upright connection — a **bolted end-plate**, **bearing-type** (a plate welded to the arm end, then 2× M12 **both above the arm** through the upright into a **rear backing plate**, CJ): the top bolt group takes the tension while the plate bears compression at the bottom against the upright. Over the ~<!-- BEGIN ibcload:endplate_lever_mm -->100<!-- END ibcload:endplate_lever_mm --> mm lever (bolt-group centroid to the arm underside) the two bolts share **~<!-- BEGIN ibcload:endplate_bolt_kn -->2.1<!-- END ibcload:endplate_bolt_kn --> kN each** (**SF ≈ <!-- BEGIN ibcload:endplate_sf -->29<!-- END ibcload:endplate_sf -->** on the M12), and the backing plate spreads the reaction so the hollow RHS wall can't dish. **Both bolts sit above the arm** — this clears the 3-way corner congestion at the front upright: the corridor's bottom frame X-rail runs behind the plate's lower edge (ghost-marked on Sheet 5) with **no bolt near it**, and neither bolt fouls the welded arm. A walkway support carries **down-load only** (deck + people; the grate lifts out without loading the arm up), so the asymmetric bearing-type joint is appropriate. The arm itself is a **solid 2×1 flat bar** : each arm half-laps over *both* walkway long beams, and a notched hollow tube opens into a weak channel — a notched partial section has to be solid to keep its strength. The half-lap is **rebalanced to the moment**: a deep arm notch at the tip (M ≈ <!-- BEGIN ibcload:notch_tip_nm -->31<!-- END ibcload:notch_tip_nm --> N·m, arm keeps 5.4 mm), and at the post end (M ≈ <!-- BEGIN ibcload:notch_post_nm -->267<!-- END ibcload:notch_post_nm --> N·m) the **outer beam** takes the deep notch so the arm keeps 16 mm (**SF ≈ <!-- BEGIN ibcload:notch_post_sf -->2.1<!-- END ibcload:notch_post_sf -->** on the solid bar). The outer beam's thin 9.4 mm notch sits at an arm support, but a thin channel can't carry that support's hogging — so the half-lap is a **bearing seat** (the beam's upper 9.4 mm rests on the arm's lower 16 at ~0.2 MPa), i.e. a pinned support. The beam therefore spans **simply-supported on its full 25.4 mm section** — **SF ≈ <!-- BEGIN ibcload:beam_sf -->7.3<!-- END ibcload:beam_sf -->** and **~<!-- BEGIN ibcload:beam_defl_mm -->1.8<!-- END ibcload:beam_defl_mm --> mm** deflection under a person (`ibc_frame_load.outer_beam_frame_check`; the light grate load and person-share are estimates to firm with the full walkway-frame model). Each half-lap is **positively secured** by one **M5×25 18-8 stainless flat-head screw** (4 total) driven **down from the top** through a Ø5.5 hole + 90° countersink in the long beam's top wall (head flush, so the grating lies flat) into an M5 tap in the solid arm — an anti-lift/anti-slide locator that installs in place, with nothing below the arm to foul the traveling spray beam. The arm's fabrication (including the hold-down section) is drawn on Sheet 5.

The load path, the 49 CFR 393.102 method, and the full demand/capacity/SF matrix (driven from `ibc_frame_load.py`) are drawn on the load-case sheet:

![TBS-001 IBC Frame — Load Case (49 CFR 393.102)](assets/ibc-frame-load-case.png)

### 3.5 Fastener + Weld Schedule (fabrication)

Every bolted and welded joint in the restraint frame, for the fabricator. Weld sizes are computed in
[`ibc_frame_load.py`](https://github.com/alvinr/tbs/blob/main/src/generators/ibc_frame_load.py); torques
are the standard values for the grade.

**Fastener schedule**

| ID | Joint | Fastener | Grade | Qty | Torque | Washers | Locking |
|----|-------|----------|-------|-----|--------|---------|---------|
| FA1 | Floor-anchor sub-plate → cross-members (self-tap) — a shared steel plate (§3.6) spanning the members the 4 feet cross; self-drillers fix it down through the plate + ply into each member flange, driven from above | #14×3½″ hex-washer-head self-driller | 410 stainless | container-dependent (~12; 2–3 per member spanned) | driven to seat — no torque (self-drilling) | bonded washer | thread-forming, self-locking |
| FA2 | Foot-plate → sub-plate (tapped boss) — each 6 × 4 × ½in welded foot bolts down through its corridor-side tab into tapped bosses on the sub-plate (drive from above, no underside access); the bolt tip runs on past the plate into a Ø<!-- BEGIN fact:floor_relief_d_mm -->14<!-- END fact:floor_relief_d_mm --> × <!-- BEGIN fact:floor_relief_depth_mm -->15<!-- END fact:floor_relief_depth_mm -->mm relief hole drilled in the floor ply under each tapped hole, so it never bottoms on the ply | M12×30 into tapped boss | Gr.8.8 zinc | 2 per foot × 4 = 8 | snug + locker (near-zero uplift demand) | split-lock under head | thread-locker (tapped boss) |
| BC-C | Front-bar corridor end → upright **L-cleat** — the bar sits on the L's leg; the cleat's front plate laps the bar's front face and runs on across the upright over a ¼in packer (screwed there, BC-U). The L carries the load; the screws keep the bar in the L | #12-14 × ¾in hex-washer-head self-drilling screw, #3 point (ibcf-bc-screws), through a Ø5.95 clearance hole in the front plate into the bar's 0.120in front wall | 410 stainless | 2 per cleat × 8 = 16 | driven to seat — no torque (self-drilling) | — (washer head) | thread-forming |
| BC-U | Corridor-end L-cleat → front upright, driven after the totes are in: two columns of three, 30mm apart, the rows 20mm apart, through Ø5.95 clearance holes in the front plate and its ¼in packer into the upright's 0.120in wall | #12-14 × 1¼in hex-washer-head self-drilling screw, #3 point (ibcf-bc-post-screws) | 410 stainless | 6 per cleat × 8 = 48 | driven to seat — no torque (self-drilling) | — (washer head) | thread-forming |
| WH | Wall hanger → side wall → exterior backing plate | M12×75 through-bolt (91280A734) | Gr.8.8 zinc | 16 | **~90 N·m** (85–95 band) | flat + 2 shims (head, outside) + flat + split-lock (nut, inside) | plain nut + split-lock washer; exterior hole + head bedded in polyurethane sealant |
| EW | End-wall D-ring inside plate → end wall → exterior backing plate (all 4 rings) | M12×100 partially threaded through-bolt (91280A739), crush sleeve on each | Gr.8.8 zinc | 2 per plate × 4 = 8 | ~90 N·m | flat (head, outside) + flat + split-lock (nut, inside) | plain nut + split-lock; exterior hole + head bedded in polyurethane sealant |
| RP1 | Rear panel → L-bracket upstand (off the back upright) — driven from the sealed-end side through the upstand into the rear panel | #14 × 3/4in rounded-head sheet-metal screw ([90190A313](https://www.mcmaster.com/90190A313/)) through a Ø6.8 hole in the upstand | zinc | 1 per bracket × 6 = 6 | driven to seat (light static load) | — | — |
| RP3 | Pump-mount shirt → 2-ply spacer block (from the corridor) and rear panel → block (from the sealed-end side, on the bench) | #8 × 1-1/4in flat-head wood screw ([90031A201](https://www.mcmaster.com/90031A201/)), 13.75mm into one ply of the glued block | zinc | 2 per face × 2 faces × 6 = 24 | driven to seat | — | — |
| SP1 | Side-panel pipe-run boards → L-brackets | M6 × 20 ISO 10642 flat-head ([92125A240](https://www.mcmaster.com/92125A240/), 90° countersunk in the leg) into a captive M6 pronged tee-nut | 18-8 | 16 brackets | snug | — | pronged tee-nut (self-locking in ply) |
| CJ | Walkway cantilever arm → front upright (arm end-plate → **rear backing plate**, bolted through the upright, its bottom edge chamfered 4mm × 45° on the post side to sit over the W1 weld; **bearing-type — both bolts above the arm**, clear of the corridor bottom rail + the welded arm; internal crush sleeve per bolt) | M12×90 hex through-bolt (91280A737) | Gr.8.8 zinc | 2 arms × 2 bolts = 4 | **~90 N·m** (85–95 band) | flat both ends | plain nut + split-lock |
| HL | Walkway long beam → cantilever arm at each half-lap (holds the beam down on its seat) — driven DOWN through the beam's top wall into a tapped hole in the solid arm | M5×25 ISO 10642 flat head, 18-8 (walkway-arm-holddown) | A2 | 1 per half-lap × 4 = 4 | snug (~4 N·m) | — (countersunk flush so the grating lies flat) | — |
| BC-W | Front-bar wall end → wall-hanger **L-cleat** — the SAME joint as the post end: the bar sits on the L's leg and the front plate is screwed to the bar's front wall. The L is welded to the inside wall plate (W5); the inside + outside plates clamp the container wall via WH | #12-14 × ¾in hex-washer-head self-drilling screw, #3 point (ibcf-bc-screws) | 410 stainless | 2 per cleat × 8 = 16 | driven to seat — no torque (self-drilling) | — (washer head) | thread-forming |
| RP2 | Rear-panel L-bracket → back upright (the leg, toward the sealed end) | shop weld **W7** (no fastener) | — | 6 brackets | — | — | — |
| SP2 | Side-panel pipe-run L-bracket → side post (screw leg) | 1/4in-20 × 3/4in 82° flat-head thread-cutting screw (Type F; [McMaster 92485A705](https://www.mcmaster.com/92485A705/)), into a #1 (0.228in) hole through leg + post wall, leg opened to F (0.257in) and countersunk flush so the side board butts it | 410 stainless | 2 per bracket × 16 = 32 | driven to seat — no torque spec (light pipe load) | — (flush CSK head) | thread-cutting, self-locking |

**Marks** (grouped by the part each joint belongs to): **FA** floor-anchor (1 sub-plate self-tap · 2 foot→boss) · **BC** front bar-cleat (**-C** corridor end · **-W** wall end, same detail · **-U** corridor-end cleat → upright) · **WH** wall-hanger · **EW** end-wall D-ring plate · **HL** half-lap hold-down · **CJ** cantilever-arm joint (walkway arm → upright, IBC-owned) · **RP** rear panel (1 panel→bracket · 2 bracket→post, welded W7 · 3 shirt→block→panel) · **SP** side-panel pipe-run (1 panel→bracket · 2 bracket→post). Welds carry their own **W1–W9** marks (below); W3 is not used.

Straps: 2 × 2″ ratchet strap per stack, ratcheted snug; the tie-down assembly WLL is 2,000 lb (~<!-- BEGIN fact:strap_assembly_wll_kg -->907<!-- END fact:strap_assembly_wll_kg --> kg, ring-limited) — no torque.

Torque sources: M12 8.8 zinc/dry ≈ 88 N·m ([Fastenal torque-tension, K = 0.20](https://crafter.fastenal.com/static-assets/pdfs/technical-resources/Torque-Tension-Relationship-for-Metric-Fasteners-Property-Class-4.6-8.8-10.9-12.9.pdf)) to 93 N·m ([Bossard preload/torque, µ = 0.14](https://assets.eu.ctfassets.net/0vp0u5uh75zd/3S40LEUM235Qk3rJk2phR1/c715f9f45232756c12b59aa681c7fede/060_074_Preload_tightening_torques_Fastening_EN_01_2025.pdf)); #12 and #14 self-drillers are driven to seat, not torqued ([ITW Buildex TEKS technical guide](https://www.tannerbolt.com/media/akeneo_connector/media_files/T/e/Teks_Select_Technical_Guide_Steel_to_Steel_4_5_56b0.pdf)).

**Weld schedule** (E70xx electrode; frame welds carry small restraint loads → set by the AWS D1.1 minimum practical fillet for ≤6 mm plate, except the load-checked W4). A fillet goes wherever the parts make a corner. Where their faces line up there is no corner, so the joint gets a flare-groove weld finished flush. The groove is not counted: W1, W2 and W9 are each checked with one corner fillet alone taking a front upright's whole forward reaction (<!-- BEGIN ibcload:corner_weld_demand_kn -->7.6<!-- END ibcload:corner_weld_demand_kn --> kN)

| ID | Joint | Fillet leg | Extent | SF |
|----|-------|-----------|--------|-----|
| W1 | Upright ↔ top/bottom ring (×14 SHS rail ends) | <!-- BEGIN ibcload:w1_leg -->3 mm<!-- END ibcload:w1_leg --> | fillet in the corner inside the ring; flush flare-groove weld where the faces line up | **<!-- BEGIN ibcload:w1_sf -->4.1<!-- END ibcload:w1_sf -->** |
| W2 | Floor foot-plate ↔ upright base | <!-- BEGIN ibcload:w2_leg -->3 mm<!-- END ibcload:w2_leg --> | fillet on the open side of the plate; flush flare-groove weld where its edge lines up with the upright | **<!-- BEGIN ibcload:w2_sf -->4.1<!-- END ibcload:w2_sf -->** |
| W4 | Weld-on lashing ring ↔ front bar (×4), and each end-wall D-ring clip ↔ its inside plate (×4) | <!-- BEGIN ibcload:w4_leg -->3 mm<!-- END ibcload:w4_leg --> | all-around the ring base | **<!-- BEGIN ibcload:w4_sf -->4.5<!-- END ibcload:w4_sf -->** (demand = strap WLL <!-- BEGIN ibcload:w4_demand_kn -->14.8<!-- END ibcload:w4_demand_kn --> kN) |
| W5 | Wall-hanger L-cleat ↔ inside plate (the hanger weldment — the bar is *screwed* to the L via BC-W, not welded) | <!-- BEGIN ibcload:w5_leg -->4 mm<!-- END ibcload:w5_leg --> | — | min fillet |
| W6 | Ribbon cross-beam ↔ walkway bearer (×4 ends) | <!-- BEGIN ibcload:w6_leg -->4 mm<!-- END ibcload:w6_leg --> | both ends | min fillet |
| W7 | Rear-panel L-bracket leg ↔ back upright inboard face (RP2, ×6 — at the shirt spacer-block heights Z410–470 / 950–1010 both edges, Z1590–1650 near · Z1370–1430 far) | <!-- BEGIN ibcload:w7_leg -->4 mm<!-- END ibcload:w7_leg --> | both leg edges | min fillet |
| W8 | Walkway cantilever arm ↔ CJ end plate (×2) | <!-- BEGIN ibcload:w8_leg -->5 mm<!-- END ibcload:w8_leg --> | all-around | min fillet |
| W9 | Narrowed front bottom rail (3/4 × 1-1/2in bar) ↔ front uprights (×2 rail ends) | <!-- BEGIN ibcload:w9_leg -->3 mm<!-- END ibcload:w9_leg --> | fillet on the top + walkway side; flush flare-groove weld on the side in line with the upright | **<!-- BEGIN ibcload:w9_sf -->3.1<!-- END ibcload:w9_sf -->** |

The rear-panel bracket (**RP2**) is **shop-welded** (W7): its leg runs toward the sealed end, flat on the back upright's inboard face, and the upstand stands behind the rear panel at a shirt spacer-block height, so RP1 screws the upstand to the rear panel from the sealed-end side. RP3 screws the rear panel to the glued 2-ply spacer blocks on the bench (above and below each bracket), then the shirt to the blocks from the corridor, so the shirt comes off alone. The side-panel pipe-run L-bracket (**SP2**) is **not welded** — it attaches to the post with **two 1/4in flat-head thread-cutting screws** ([McMaster 92485A705](https://www.mcmaster.com/92485A705/), countersunk flush in the leg) so it can be added to the finished, painted frame with no hot work and stays adjustable; both carry only light static loads (panel ~33 N/bracket; pipe runs lighter).

The wall hangers are weldments (the 5/16in L-cleat welded to the 3/16in inside plate, W5); the exterior backing plates are loose (bolted, not welded). The corridor-panel brackets are single pieces of 1×1×3/16 angle, welded (W7); the rear panel's two back edges are chamfered 6mm × 45° so it lies flat over those fillets. The side-board brackets are single pieces of 1-1/4×1-1/4×3/16 angle, screwed (SP2): the SP1 hole is 20mm from the post face, so the tee-nut's flange sits wholly on the board, and the leg holds SF <!-- BEGIN ibcload:side_brk_sf -->8.8<!-- END ibcload:side_brk_sf --> with the whole corridor panel's weight on one board at 3 g. The corridor-panel + side-panel pipe-run brackets and the ribbon cross-beams are the **plumbing-corridor metal** that shares this frame; the walkway cantilever arms **bolt** to the front uprights (CJ, an end-plate welded to the arm + a rear backing plate, 4× M12 through-bolts — not a frame weld) and are fabricated per Sheet 5.

The joint details (Sheet 4), the walkway cantilever arm (Sheet 5) and the weld map (Sheet 6) are in [Appendix A](#appendix-a-fabrication-drawings).

### 3.6 Floor Anchoring — Sub-Plate (Strongback) Standard

The four feet do **not** bolt straight to the container floor. They bolt to a shared steel **floor-anchor sub-plate** (a strongback) that lies flat on the floor, self-taps down into the steel cross-members it spans (FA1), and carries tapped bosses the feet bolt up into (FA2). This is the project-wide standard for every floor-fastened component (the walkway floor-legs use the same approach).

The sub-plate exists because the container floor cross-members are **not dimensionally standardized**. [ISO 1496-1](https://law.resource.org/pub/us/cfr/ibr/004/iso.1496-1.1990.pdf) — the series-1 freight-container standard — fixes only that intermediate transverse members sit **≤1,000mm apart** (or the container has a flat underside); it never prescribes a pitch or station. In practice the largest builder, [CIMC](https://www.cimc-equilink.com/media/3659.html), uses a stamped C-section SPA-H Corten member ~4–4.5mm thick with a ~45mm top flange at ~300mm pitch, but [the pitch, count, and stations vary by maker](https://www.discovercontainers.com/shipping-container-components-classifications/) and any forklift pockets interrupt the pattern. Bolting the fixed foot pattern (2 bolts at 100mm pitch per foot) straight down therefore cannot guarantee a member under each bolt — mapped on Sheet 1, the feet land in the gaps. The strongback decouples the foot pattern from the unknown pitch: a plate longer than the member pitch is certain to cross a member — the 619mm IBC plate spans two at CIMC's ~300mm pitch, though ISO alone guarantees only ≤1,000mm, so its length is confirmed against the acquired container (note below) — and self-drillers ([#14×3½″, 410 SS](https://www.cedengineering.com/userfiles/D06-006%20-%20Shipping%20Containers%20-%20US.pdf) — the point drills the ~4mm member flange) fix it down wherever the members fall. Each screw develops ~5.3 kN pull-out in 4mm steel, far above the near-zero FA uplift demand.

Both the sub-plate and the feet stay inside the corridor. Each foot runs from its upright's tote-side face inboard: the upright sits on the outer part of the plate and a corridor-side tab carries the two bolts, 25mm in from its edge. The sub-plate spans only between the uprights' outer faces (Yd 1,046–1,316). Nothing sits under a bottom-tote pallet, so the totes stand on their friction pads on the floor (§4.4).

Each FA2 M12×30 runs through the foot and the sub-plate's thread and on past the plate's underside, so a **Ø<!-- BEGIN fact:floor_relief_d_mm -->14<!-- END fact:floor_relief_d_mm --> × <!-- BEGIN fact:floor_relief_depth_mm -->15<!-- END fact:floor_relief_depth_mm -->mm relief hole** is drilled into the 28mm container floor ply under every tapped hole before the plate is laid. The bolt tip ends in the relief rather than bottoming on the ply, so the bolt pulls the foot down instead of jacking the plate up. The walkway floor legs (WF4b) use the same relief ([Walkway §5.2](walkway-report.md#52-floor-anchoring-sub-plate-strongback)); the anchor stack is drawn on the floor-anchor map below and in section on Plate 8.

> **Plate dimensions are container-dependent.** The sub-plate outline (§3.9 cut list, Plate 8), the number of members spanned, and the TEK count are **finalized against the actual acquired container** — survey the cross-member stations (and any forklift pockets) on receipt, then cut the plate and drill its TEK clearance holes to the surveyed members. The feet and their bolt pattern (2 per foot, 100mm pitch) do **not** change — only the plate adapts to the box.

![Floor Anchoring — Sub-Plate (Strongback) Standard: cross-member map + plate footprints + anchor stack](assets/floor-anchor-map.png)

### 3.7 Datum + Tolerance Scheme

The frame is a welded structure, so tolerances follow **ISO 13920 Class B** (general tolerances for welded
constructions) for linear/angular, and **AWS D1.1** for the welds; the values below are the functional
tolerances that actually matter for fit-up.

**Datums:**

- **A (primary)** — the common plane of the four floor-foot undersides. The frame is set and shimmed to A; everything references off it (it sits on the container floor).
- **B (secondary)** — the front-upright front faces (the corridor mouth). References the retaining-bar / hanger X positions and the walkway-arm end-plate point.
- **C (tertiary)** — the corridor centerline (midway between the two tote columns). Symmetry reference for the columns and the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor.

**Functional tolerances:**

| Feature | Tolerance | Why |
|---------|-----------|-----|
| Foot-underside coplanarity (flatness ⟂ A) | ±1.5 mm | frame sits flat on the floor, minimal shim |
| Upright plumb (perpendicularity to A) | ±2 mm over the full upright height (≈0.05°) | totes + corridor stay square |
| Frame diagonal square (Δ of the two diagonals) | ±3 mm | a true rectangular box |
| Foot-plate M12 hole pitch (2 holes, 100 mm) | ±0.5 mm | floor-anchor clearance |
| Front-bar seat / hanger-pocket Z position | ±2 mm | bars seat cleanly + the wall holes align |
| Exterior backing-plate M12 holes (to its hanger) | ±1 mm | M12×75 through-bolt clearance |
| Corridor clear width (between the inner uprights) | +2 / −0 mm | the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor must not pinch |
| Rear-panel bracket Z position (on the back uprights) | ±2 mm | lines up with the shirt spacer blocks |
| Side-panel pipe-run L-bracket landing (post inner face) | ±2 mm | the support boards seat flush |

General (unspecified) dimensions: ISO 13920 Class B. Break sharp edges; deburr all drilled holes. The datums and tolerances are drawn for the shop on Frame Sheet 9 ([Appendix A](#appendix-a-fabrication-drawings)).

### 3.8 Assembly + Weld Sequence

The frame is **shop-welded and bolts out in the field**. All hot work is done in the shop (§3.5, W1–W9): the
deep 4-leg box itself, plus the welded sub-parts — the lashing rings on
the front bars (W4), the wall-hanger weldments (W5) and the ribbon cross-beams on the walkway bearers (W6).
Everything is then joined with fasteners (FA–SP2) — the wall hangers to the walls, the bar-end cleats and retaining bars, the
corridor-panel and pipe-run brackets — so the fit-out and the tote loading happen on a **finished, painted frame
with no welding on-site.** Build in four phases:

**Phase 1 — Shop-weld the deep 4-leg box and the welded sub-parts.**

1. **Fit-up in a jig** referencing the datums (§3.7): the four foot undersides on the flat table = datum A, the
   front-upright faces = B, the corridor centerline = C. Clamp the four uprights + the top/bottom rings; set
   the box square.
2. **Tack, then check square before finish-welding** — verify the diagonals and upright plumb are inside the
   §3.7 tolerances while the joints are still only tacked and correctable. A weldment pulls toward each bead,
   so distortion is controlled by *balanced, symmetric* welding, not by fixing it afterward
   ([TWI — distortion control](https://www.twi-global.com/technical-knowledge/job-knowledge/distortion-control-prevention-by-fabrication-035)).
3. **Finish-weld in a balanced order:** ring-to-upright joints in a back-step / alternate-corner pattern so heat
   input stays symmetric about datum C; weld the four feet with the frame held down on the flat table so the
   undersides stay coplanar to A (the frame's seat). Then add the smaller weldments —
   the weld-on lash-ring bases (W4), the ribbon cross-beams (W6) and the rear-panel brackets (W7).
4. **Grind the zinc back at every weld zone** (galvanized/primed stock burns dirty), welds per §3.5 (E70xx).
5. **Post-weld: re-check the §3.7 tolerances**, drill every hole, then coat: one powder-coat batch, flat black, with the walkway steel and the film-plane wall saddles (build the frame as bolt-up subassemblies that fit the coater's oven; mask the tapped threads and faying faces). If it will not fit the oven, prime with Rust-Oleum Stops Rust Clean Metal Primer and topcoat with 7776502 flat-black enamel, as the hinged panel.

**Phase 2 — Bolt-on fit-out (no hot work, on the finished frame).** Screw the pipe-run L-brackets to the posts
(SP2), then hang the side boards (SP1). Screw the spacer blocks to the rear panel on the bench (RP3), screw the panel to its welded brackets (RP1), then the shirt to the blocks (RP3). Because
the SP2 screws are thread-cutting screws into a drilled post wall, those brackets can be located, adjusted, or replaced on the coated
frame without touching a welder.

**Phase 3 — Install + anchor in the container.** Survey the floor cross-member stations (§3.6), lay the floor-anchor
sub-plate, mark and drill the Ø<!-- BEGIN fact:floor_relief_d_mm -->14<!-- END fact:floor_relief_d_mm --> × <!-- BEGIN fact:floor_relief_depth_mm -->15<!-- END fact:floor_relief_depth_mm -->mm relief holes into the floor ply under its tapped holes, drill its TEK
clearance holes to the located members, and self-tap it down (FA1). Set the box on the
plate, shim to datum A, and bolt the four feet into the plate's tapped bosses (FA2). Leave the wall
hangers and the bar-end cleats off: a tote needs the full width to pass.

**Phase 4 — Load the totes + secure.** Lay three friction pads under each pallet runner's line on the floor, set
the bottom totes, lay three pads per runner on each bottom tote's cage top and set the top totes (§4.4) — before each top tote goes in, hook and mouse its two straps' wall ends on the end-wall D-rings and lay the straps along the ceiling. Cut the corner of the two upper cages first (§2.1). Every tote goes in with its cap, dip tube and two hoses already on, the hose
ends threaded under the cage rail, folded back and tied on top of the cage; once it stands, cut the ties and drop the ends into the corridor.
The bottom totes' hoses are clamped on before the top totes go on. Lift each upper tote
in empty: clear of the lower cage and its pads, then back to the end wall, then down. With all four totes in,
through-bolt each wall hanger to the side wall via its exterior backing plate (WH; the plate spreads the load into the thin
corrugated wall), and screw each corridor-end cleat, with its packer behind it, to the upright (BC-U, 6 screws). Drop the
front retaining bars into their L-cleats and drive 2 self-drilling screws through each cleat's front plate into the
bar — the corridor end at its upright cleat (BC-C), the wall end at its hanger cleat (BC-W). Then lash down per §4. Transport
removes nothing from the frame; only the tote straps are released at the destination.

**Swapping a tote later.** Drain it, undo the clamps of its two hoses in the corridor, pull the hoses off their barbs and tie their ends up on top of the
cage; nothing is cut. IBC-4's two clamps are behind the rear panel and are reached from above, once the upper tote is off. Release its straps, then take off that column's front bars, corridor-end cleats and
wall hangers. An upper tote also needs the film plane's top right rail and its wall seat off. Refit in the order of Phase 4, and start
each self-drilling screw by hand in its old thread before driving it.

### 3.9 Member Cut List

Every cut member of the restraint frame, with its fabrication cut size and quantity. Computed from the
geometry constants by `src/generators/ibc_frame_cutlist.py`; regenerate with `python3 src/generators/ibc_frame_cutlist.py --inject`.
Cut sizes are member-to-member butt lengths — add saw kerf per shop practice.

<!-- BEGIN cutlist -->
| Member | Section / plate | Material | Cut size | Qty | Note |
|--------|-----------------|----------|----------|-----|------|
| Corner upright | 50.8×50.8×3 SHS (2×2×0.120in) | A500 Gr.B | 2,259 mm | 4 | full height; stands on the foot plate (which sits on the floor sub-plate) |
| Ring rail — Yd (cross) | 50.8×50.8×3 SHS (2×2×0.120in) | A500 Gr.B | 168 mm | 3 | top ring ×2 + back bottom rail; butts between uprights |
| Front bottom rail — Yd (narrowed) | ¾ × 1½in (19 × 38.1mm) bar | A36 | 168 mm | 1 | on edge, ¾in wide × 1½in tall (¾in × 1½in flat bar), flush with the front uprights' +X face — runs between the front foot bolts |
| Ring rail — X (deep) | 50.8×50.8×3 SHS (2×2×0.120in) | A500 Gr.B | 399 mm | 4 | 2 rings × 2 Yd-faces; ties front↔back uprights |
| Front retaining bar | 2 × 1 × 0.120in (50.8 × 25.4 × 3mm) RHS | A500 Gr.B | 1,041 mm | 8 | 2 per tote face; inside wall plate → upright (near + far columns identical length) |
| Foot plate | ½in plate | A36 | 152.4×101.6 mm × ½in | 4 | 2× Ø14 holes, 100mm apart, 25mm in from the corridor-side edge (Plate 1) |
| Floor-anchor sub-plate | 5/16in plate | A36 | 620.4×270 mm × 5/16in | 1 | 8× M12 tapped (FA2); TEK holes drilled to the surveyed cross-members (FA1, Plate 8) |
| Exterior wall backing plate | 5/16in × 2½in flat bar | A36 | 205.8 mm long | 8 | one per wall hanger, outside the side wall; spreads the M12×75 (WH) load into the corrugated wall (Plate 2) |
| Wall-hanger inside plate | 3/16in plate | A36 | 60×205.8 mm × 3/16in | 8 | inside the side wall; the wall-end L-cleat is welded to it (W5) (Plate 3) |
| Bar-end L-cleat — corridor (BC-C) | 5/16in (7.9 mm) plate L (33.3×58.7) | A36 | leg 90 mm, front plate 140.8 mm | 8 | bar drops into the L; the front plate runs on across the upright's front face over the ¼in packer, screwed there after the totes are in: 6× Ø6 for #12-14 × 1¼in self-drillers (BC-U); 2× Ø5.95 (15/64in drill) for #12-14 × ¾in self-drillers at 25 / 65 mm from the upright end (Plate 4) |
| Bar-cleat packer (BC-C) | ¼in × 2in flat bar | A36 | 58.7 mm long | 8 | between each corridor-end front plate and the upright's front face, so the 1in-deep bar stands ¼in proud and its back face stays off the tote; the plate's 6 BC-U clearance holes run on through it |
| Bar-end L-cleat — wall (BC-W) | 5/16in (7.9 mm) plate L (33.3×58.7) | A36 | 65 mm long | 8 | starts at the inside plate's face; bar drops into the L; 2× Ø5.95 (15/64in drill) for #12-14 × ¾in self-drillers at 12.5 / 52.5 mm from the plate end; welded to the inside plate (W5) (Plate 7) |
| Rear-panel bracket (RP) | 1×1×3/16 angle (25.4×25.4×4.8) | A36 | 60 mm long | 6 | leg welded to the back upright (RP2 / W7), upstand drilled Ø6.8 for the RP1 screw (Plate 5) |
| Side-panel L-bracket (SP) | 1-1/4×1-1/4×3/16 angle (31.8×31.8×4.8) | A36 | 50 mm long | 16 | 2 per post per side board; screwed to the post with 2× 1/4in flat-head thread-cutting screws (SP2, 92485A705), board bolts to the landing leg (SP1) (Plate 6) |
| Ribbon cross-beam | 25×3 flat bar | A36 | 143 mm | 4 | butts between the right-walkway long beams' inner faces under the pipe ribbon (the lines rest on it), welded W6 both ends (Plate 9); the one at Yd950 sits 1.8mm higher |
| Weld-on lashing ring | forged ring + base | — | purchased | 4 | not a cut member — on the top tier's lower front bar (the strap front ends), W4 |
| End-wall D-ring (3028T31) | forged ring + clip | — | purchased | 4 | not a cut member — beside each stack's back corner on the sealed END WALL, clip vertical (side gaps Z1976, corridor pair Z1280), each welded (W4) to its inside plate; the tote strap's wall end (ibc-stacking Sheet 2) |
| End-wall D-ring inside plate | 1½in × 1in flat bar | A36 | 154 mm long | 4 | on the end wall beside each stack's back corner; the D-ring clip welded (W4) at mid-length; 2× Ø14 on the CL, 114 mm apart, 20 mm from each end |
| End-wall D-ring backing plate | 5/16in plate | A36 | 63.5×154 mm × 5/16in | 4 | outside the end wall behind each inside plate (WH backing stock), 2× Ø14; M12×100 heads outside |
| End-wall bolt crush sleeve | 1in OD DOM tube | steel | 34 mm | 8 | one per end-wall D-ring bolt, across the end-wall corrugation hollow; cut each to the MEASURED depth (ibc-wall-sleeve) |
| WH wall-bolt crush sleeve | 1in OD DOM tube | steel | 28.4 mm | 16 | Ø25.4/Ø15.9 (1in × 0.188in wall); one per WH through-bolt, across the corrugation hollow (plate → sleeve → wall sheet); cut each to the MEASURED hollow depth (ibc-wall-sleeve) |
| Walkway cantilever arm | 2×1in bar (50.8×25.4) | A36 | 336.1 mm | 2 | solid bar; tip at the inner long beam → the CJ end-plate; 2 half-lap notches (frame Sheet 5); counted in the walkway weight |
| CJ end-plate | 5/16in plate | A36 | 65×190 mm × 5/16in | 2 | welded to the arm end (W8); 2× Ø13.5 on the CL (frame Sheet 5) |
| CJ rear backing plate | 5/16in plate | A36 | 50.8×155.6 mm × 5/16in | 2 | behind the front upright, rests on the bottom-ring X-rail, its post-side bottom edge chamfered 4 mm × 45° over the W1 weld; 2× Ø13.5 (frame Sheet 5) |
| CJ crush sleeve | 1in OD DOM tube | steel | 44.7 mm | 4 | Ø25.4/Ø15.9 (1in × 0.188in wall, the WH sleeve stock); inside the front upright on each CJ bolt, cut to the upright's inside bore (walkway-arm-sleeves) |

**Stock (buy sticks; nested first-fit with a 3mm kerf per cut):**

| Section | Total cut length | Sticks | Nesting |
|---------|------------------|--------|---------|
| 50.8×50.8×3 SHS (uprights + rings) | 11.14 m (36.5 ft) | 2 × 20 ft (240 in) | 2× 2,259 + 3× 399 + 2× 168; 2× 2,259 + 1× 399 + 1× 168 |
| 2 × 1 × 0.120in (50.8 × 25.4 × 3mm) RHS (front bars) | 8.33 m (27.3 ft) | 2 × 20 ft (240 in) | 5× 1,041; 3× 1,041 |
| 1×1×3/16 angle (rear-panel brackets; bracket-angle-stock) | 0.36 m (1.2 ft) | 1 × 5 ft (60 in) | 6× 60 |
| 1-1/4×1-1/4×3/16 angle (side-panel brackets; side-bracket-angle) | 0.80 m (2.6 ft) | 1 × 3 ft (36 in) | 16× 50 |
| 25×3 flat bar (ribbon cross-beams) | 0.57 m (1.9 ft) | 1 × 3 ft (36 in) | 4× 143 |
| 2 × 1in (50.8 × 25.4mm) solid bar (walkway cantilever arms) | 0.67 m (2.2 ft) | 1 × 3 ft (36 in) | 2× 336 |
<!-- END cutlist -->

Frame Sheet 7 carries this cut list and the stock summary for the shop; the fabrication notes and the corner-joint weld detail are on Frame Sheet 9 and the lashing-ring details on Frame Sheet 8 ([Appendix A](#appendix-a-fabrication-drawings)). The fabricated (non-stick) parts are dimensioned 1:1 with their hole patterns and J/W callouts on the Plate Fabrication Schedule (Plates 1–9, [Appendix A](#appendix-a-fabrication-drawings)); each cut-list row names its plate.

---

## 4. Securing for Transport

### 4.1 Weld-On Lashing Rings

| Parameter | Value |
|-----------|-------|
| Quantity | 8: 4 on the front bars (top tier's lower bar — the strap front ends) + 4 on the end wall |
| Type | Weld-on D-ring, 3/8in rod, 3-5/16 × 2-11/16in on a 2 × 15/16in clip, zinc-plated steel |
| Working load limit | 2,000 lb ring (McMaster weight capacity) — governs the tie-down assembly at 2,000 lb (~<!-- BEGIN fact:strap_assembly_wll_kg -->907<!-- END fact:strap_assembly_wll_kg --> kg) |
| Mounting | Fillet-welded all round — the front ring's integrated clip to its bar (W4). On the end wall, beside each stack's back corner, clip vertical — the 2 side-gap rings at Z1976, the 2 corridor rings at Z1280 (below the X-port recess box, their backing plates 8.75mm under its outside flange). Every end-wall ring is welded (W4) to a 7/8 × 1-1/2in inside plate, 154mm long, through-bolted (2× M12×90, 114mm apart, above and below the clip) across the corrugated end wall to a 60 × 154mm × 5/16in exterior backing plate — the WH joint, with ~34mm crush sleeves and sealant; fit all four before the totes go in |
| Supplier | McMaster-Carr #3028T31 |

### 4.2 Ratchet Straps

| Parameter | Value |
|-----------|-------|
| Type | 2" (50mm) ratchet strap (Keeper 82827) |
| Working load limit | 3,333 lb strap; the tie-down assembly is limited to 2,000 lb (~<!-- BEGIN fact:strap_assembly_wll_kg -->907<!-- END fact:strap_assembly_wll_kg --> kg) by the D-ring |
| Routing | Top-tier front lash ring → up the tote face → over the top tote to a side edge → down that side to an end-wall D-ring beside the back corner (Sheet 2). The outer strap runs in the 46mm wall gap to the Z1976 ring (pulls 37° above the ring's axis); the corridor strap wraps the deep-box frame's top-back corner (13mm clear) and runs down the tote face below Fan A to the Z1280 ring (pulls 60°) |
| Total straps | 4 (2 per stack, one each side) |
| Install | Bolt all 4 end-wall D-ring plates before the bottom totes go in. Hook and mouse each strap's wall end on its D-ring before the top tote goes in; tension and release only at the front ratchet |
| Tension | Snug, no more, with an edge protector on the cage's front top rail under each strap: that bend is the most heavily loaded spot of the cage |
| Pre-transport | Checked snug before every move ([Operating Manual §5.5](operating-manual.md)) |

### 4.3 Wall Trapping

There is no anti-rotation lip. The direct-stacked totes are trapped
laterally by the container side walls (46mm gap each side) and the sealed end wall;
the front retaining bars + lashing-ring ratchet straps restrain the open front and
provide vertical tie-down. Together these restrain both tiers in all six DOF.

### 4.4 Friction Matting

| Parameter | Value |
|-----------|-------|
| Quantity | 24 pads, 6 under each tote (2 totes on the container floor, 2 on the lower-tote cage tops): 3 under each long pallet runner, at both ends and the middle |
| Type | ¼in (6.35mm) SBR rubber sheet ([McMaster 8634K14](https://www.mcmaster.com/8634K14/), 36in wide), cut into 3 × 12in pads — 2 ft of sheet |
| Why pads | Only the pads touch, so each tote's whole weight bears on rubber and the friction credit equals a full mat. The ¼in pads lift the stack 12.7mm, leaving <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm ceiling headroom so the top-tote cap pipes clear the ceiling |
| Purpose | An unrated friction mat resists 50% of the weight on it ([49 CFR 393.108(g)](https://www.law.cornell.edu/cfr/text/49/393.108)), which lifts the front-bar margin from SF <!-- BEGIN ibcload:bar_sf -->2.15<!-- END ibcload:bar_sf --> to <!-- BEGIN ibcload:bar_mat_sf -->5.73<!-- END ibcload:bar_mat_sf --> (§3.4) — the primary "totes don't shift" lever |
| Note | A manufacturer-rated mat may be credited at its rating; the design takes only the 50% unrated value |

![TBS-001 IBC Stacking — Sheet 2: Securing Arrangement](assets/ibc-stacking-sheet2.png)

---

## 5. Drain Valve Access

IBC-3's draw valve BV-14 sits on the corridor's near support board; IBC-4's draw valve BV-15 sits at the corridor mouth beside BV-07, in the gap between P-05 and P-03. The Blue fill and draw valves (BV-16, BV-17, BV-12, BV-13) sit at hand height on the Blue valve station at the corridor front; the corridor connections are reached directly from the **open corridor front**: the Corridor Plumbing Panel sits at the corridor mouth
and there is no load-bearing base frame, so no access gates are needed. The operator reaches in
from the right walkway.

---

## 6. External Bulkhead Ports

Three 2" NPT bulkhead ports penetrate the sealed end wall on the container
centerline — **X1** (Blue fill), **X3** (Brown drain), and **X4** (Waste drain) —
so all four totes fill and drain without opening the cargo doors. X1 takes a pressurized supply
hose to a fill tee at the Blue valve station, whose valves BV-16 and BV-17 fill each Blue tote through its top cap, so one external hose
fills both. The three ports sit in a **recess box** welded into the end wall: an 11 ga (0.120in) mild-steel
box whose flat back plate (about 70mm inside the wall) carries the bulkheads, so the camlock
adapters and dust caps stay behind the wall's outer skin and the container keeps its ISO shipping
envelope. The ports stack on one lane at a 160mm pitch, so each cap's cam levers open vertically
without fouling the next cap or the tote cages. Each port takes a tethered dust cap when no hose is
connected.

The port elevations are the diagram-of-record (Sheet 3, below).
The bulkhead fittings, camlock, and seals are specified in the
[Water System Report](water-system-report.md) §7; the bulkhead BOM,
including the recess box, is in the
[master shopping list](master-shopping-list.md). (These end-wall ports are
distinct from the two equipment **Plumbing Panels** — Corridor and Pinhole Wall —
in [§7](#7-internal-plumbing).)

![TBS-001 IBC Stacking — Sheet 3: External Bulkhead Ports Elevation](assets/ibc-stacking-sheet3.png)

---

## 7. Internal Plumbing

All internal supply and return lines route through the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing corridor
between the near and far IBC columns, reaching each tote through its top cap (the inflow and the dip-tube draw),
each by a hose from the cap to a barb in the corridor. The pipe specification, the per-circuit routing
(X1 Blue pressurized fill into both Blue top caps, X3 Brown and X4 Waste pumped drains,
and the recycle returns), and the valve schedule are specified in the
[Water System Report](water-system-report.md) §4 and §7. The corridor pumps on the
**Corridor Plumbing Panel** (plywood, at the cargo-door mouth of the corridor, bolted to the
deep-box frame, see [§3.2](#32-frame-specification)) and the filter train on the
**Pinhole Wall Filter Skid** are specified in the [Plumbing Report](plumbing-report.md). This report treats the corridor plumbing
and both panels only as loads the stacking frame carries.

![TBS-001 IBC Stacking — Sheet 4: Internal Plumbing Plan View](assets/ibc-stacking-sheet4.png)

![TBS-001 IBC Stacking — Sheet 5: Internal Plumbing Elevation](assets/ibc-stacking-sheet5.png)

---

## 8. Parts List

See the **[Master Shopping List, filtered to this report's systems](master-shopping-list.md?system=ibc-frame,water)** for the same parts — the frame hardware plus the 4 IBC totes (a water-system line) — with suppliers, current prices, and click-to-sort/filter.

The corridor and bulkhead **plumbing parts** (pipe, valves, fittings, camlock,
bulkhead unions, the recess box) are budgeted in the
[Water System Report](water-system-report.md) §8 and the
[master shopping list](master-shopping-list.md), not here — this BOM covers only
the stacking structure and the totes it restrains.

---

## 9. Cost Summary

| Assembly | Low estimate | High estimate |
|----------|------------|--------------|
| Stacking frame (restraint deep 4-leg box) | <!-- BEGIN costing:ibc-frame-low -->$2,470<!-- END costing:ibc-frame-low --> | <!-- BEGIN costing:ibc-frame-high -->$3,104<!-- END costing:ibc-frame-high --> |
| IBC totes (4×) | <!-- BEGIN costing:ibc-totes -->$600<!-- END costing:ibc-totes --> | <!-- BEGIN costing:ibc-totes -->$600<!-- END costing:ibc-totes --> |
| **Total** | **<!-- BEGIN costing:ibc-total-low -->$3,070<!-- END costing:ibc-total-low -->** | **<!-- BEGIN costing:ibc-total-high -->$3,704<!-- END costing:ibc-total-high -->** |

---

## 10. Maintenance Schedule

The frame is a powder-coated, shop-welded box whose field joints are all bolted or screwed (§3.8), so its upkeep is
inspection and re-torque to the §3.5 schedule rather than rework. The wear items are the ratchet
straps, the friction pads, the tote top-cap gaskets, the tote outlet caps and the camlock gaskets. The inspection schedule and procedures are in
the [Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 11. Source References

| Item | Source |
|------|--------|
| Schütz Ecobulk MX 1000 (275 gal) IBC | [Schütz USA — Ecobulk MX](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/) and its datasheet (08/2023) — 1,200 × 1,000 × 1,160mm, 56–59 kg, outlet and fill-opening options, UN 31HA1/Y, 2-high dynamic / 4-high static stacking |
| US 275-gal tote (48 × 40 × 46") | [ULINE H-3886](https://www.uline.com/Product/Detail/H-3886/) — steel pallet, 2" butterfly valve with male NPS outlet, 6" fill cap, 128 lb, UN 31HA1/Y. **Does not fit at its published size;** whether that size is rounded is not stated, so measure one before buying |
| Other US 275-gal totes, published length × width | Fit: Basco 47.24 × 39.37" (§2) · [Greif GC275](https://www.zoro.com/zoro-select-liquid-storage-tank-275-gal-gc275/i/G9927233) 47-1/4 × 39-1/4". Published as 48 × 40", measure first: [Vestil IBC-275](https://www.webstaurantstore.com/vestil-48-x-40-x-46-1-2-white-high-density-polyethylene-intermediate-bulk-container-ibc-275-275-gallon-capacity/736IBC275.html) · [Schütz Ecobulk MX at U.S. Plastic](https://datasheets.globalspec.com/ds/u-s-plastic/8897/38e78a31-314d-44e7-b120-eae90e1e607a), which Schütz itself gives as 1,200 × 1,000mm |
| Weld-on lashing ring | [McMaster-Carr #3028T31](https://www.mcmaster.com/3028t31/) — 3/8in rod D-ring on a 2 × 15/16in clip, 2,000 lb weight capacity |
| Floor cross-member structure + non-standardization (§3.6) | [ISO 1496-1](https://law.resource.org/pub/us/cfr/ibr/004/iso.1496-1.1990.pdf) (intermediate members ≤1,000mm, or flat underside) · [CED Engineering D06-006 — Shipping Containers](https://www.cedengineering.com/userfiles/D06-006%20-%20Shipping%20Containers%20-%20US.pdf) (box/C/Z/I members) · [CIMC cross-member spec](https://www.cimc-equilink.com/media/3659.html) (C-section SPA-H Corten ~4–4.5mm, ~45mm flange) · [Discover Containers](https://www.discovercontainers.com/shipping-container-components-classifications/) (spacing not standardized, varies by maker) |
| Plumbing fittings, pipe, valves, camlock, pumps | Specified in the [Plumbing Report](plumbing-report.md); sourced in the [Master Shopping List](master-shopping-list.md?system=water) |
| Water system architecture | [Water System Report](water-system-report.md) §4 |
| IBC layout and placement | [Equipment Layout Report](equipment-layout-report.md) §2.4 (right end zone) |
| Frame fabrication drawings | [Appendix A — Fabrication Drawings](#appendix-a-fabrication-drawings) (this report) · [All Diagrams](all-diagrams.md) |
| Plumbing panel specification | [Plumbing Report](plumbing-report.md) |

---

## Appendix A. Fabrication Drawings

Shop drawings for the restraint frame: joint details, the walkway cantilever arm, the weld map, the cut list with tolerances and the 1:1 plate schedule. The assembly views (Frame Sheets 1–3) sit with §3.1–3.2; every sheet is also in the [diagram gallery](all-diagrams.md).

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| Frame Sheet 4 | Retaining-bar ends | DETAIL A wall hanger (section at a WH bolt line), B bar→upright L-cleat (end section + front view of the front plate) — each with its weld (W) and fastener callouts |
| Frame Sheet 5 | Walkway cantilever arm (×2) | VIEW A side elevation with the two half-lap notches dimensioned, PLAN VIEW with the plate→post through-bolts, the END-PLATE + rear backing plate (2× M12 both above the arm, 5 mm fillet all round), and the half-lap M5 flat-head hold-down section |
| Frame Sheet 6 | Frame weldment | Weld map: W1–W9 ticked on a schematic front elevation, with the weld schedule (size, extent, qty, SF) |
| Frame Sheet 7 | Frame members | Member cut list and stock summary |
| Frame Sheet 8 | Lash rings + corridor-panel brackets | DETAIL A front-bar lash rings (end section + bar face), B weld-on lashing ring (W4), C rear-panel bracket (plan), D side-panel pipe-run L-bracket — each with its weld (W) and fastener callouts |
| Frame Sheet 9 | Datums + welds | Datums A/B/C and functional tolerances, DETAIL A corner joint (W1), material + fabrication notes |
| Plate Schedule Sheet 1 | Plates 1–3 | 1:1 PLATE 1 floor foot, PLATE 2 wall-hanger exterior backing plate, PLATE 3 wall hanger (inside plate + welded L-cleat) — outline dims, hole Ø + centers, thickness, material, qty |
| Plate Schedule Sheet 2 | Plates 4–6 | 1:1 PLATE 4 bar-end L-cleat (corridor, BC-C), PLATE 5 rear-panel tab, PLATE 6 side-panel L-bracket — L-section end + drilled-leg face for each |
| Plate Schedule Sheet 3 | Plates 7–9 | 1:1 PLATE 7 bar-end L-cleat (wall, BC-W), PLATE 8 floor-anchor sub-plate (tapped FA2 holes located off its edges, with the FA2 anchor section through the floor-ply relief hole), PLATE 9 ribbon cross-beam |

![TBS-001 IBC Frame — Sheet 4: Fabrication Details — Wall Hanger + Bar Cleat](assets/ibc-frame-sheet4.png)

![TBS-001 IBC Frame — Sheet 5: Walkway Cantilever Arm Fabrication](assets/ibc-frame-sheet5.png)

![TBS-001 IBC Frame — Sheet 6: Weld Map](assets/ibc-frame-sheet6.png)

![TBS-001 IBC Frame — Sheet 7: Member Cut List + Stock](assets/ibc-frame-sheet7.png)

![TBS-001 IBC Frame — Sheet 8: Fabrication Details — Lash Rings + Panel Brackets](assets/ibc-frame-sheet8.png)

![TBS-001 IBC Frame — Sheet 9: Datums, Tolerances, Corner Joint + Fabrication Notes](assets/ibc-frame-sheet9.png)

![TBS-001 IBC Frame — Plate Schedule Sheet 1: Structural Plates](assets/ibc-plate-schedule-sheet1.png)

![TBS-001 IBC Frame — Plate Schedule Sheet 2: Bar-End L-Cleat + Angle Brackets](assets/ibc-plate-schedule-sheet2.png)

![TBS-001 IBC Frame — Plate Schedule Sheet 3: Wall L-Cleat, Sub-Plate + Ribbon Cross-Beam](assets/ibc-plate-schedule-sheet3.png)
