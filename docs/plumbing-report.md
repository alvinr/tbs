<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Plumbing Report

<!-- brochure:skip -->
**Interactive 3D model** — the totes, both plumbing panels, the pipe runs, the tray and the spray bar. Drag to orbit, scroll to zoom.

<div style="position:relative;width:100%;height:clamp(420px,62vw,600px);">
  <iframe title="TBS-001 water system, interactive 3D model" style="position:absolute;inset:0;width:100%;height:100%;border:0" allowfullscreen loading="lazy" src="../models3d/viewer.html?m=water&amp;scene=Overview&amp;embed"></iframe>
</div>
<p style="font-size:13px;margin:5px"><a href="../models3d/viewer.html?m=water&amp;scene=Overview" target="_blank">Open the model full screen</a></p>
<!-- brochure:endskip -->

## 1. Purpose

The water-handling equipment mounts on **two plumbing panels**:

- The **Corridor Plumbing Panel** — two 18mm exterior-grade plywood boards recessed between the rear uprights of the
  deep-box corridor frame, facing the walkway across the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm corridor: the
  rear panel (<!-- BEGIN fact:corridor_panel_w_mm -->165<!-- END fact:corridor_panel_w_mm --> × <!-- BEGIN fact:corridor_panel_h_mm -->2,120<!-- END fact:corridor_panel_h_mm -->mm,
  front face at X<!-- BEGIN fact:corridor_panel_x_mm -->5,123<!-- END fact:corridor_panel_x_mm -->) and, 36mm in front of it, the pump-mount
  shirt (<!-- BEGIN fact:corridor_panel_w_mm -->165<!-- END fact:corridor_panel_w_mm --> × <!-- BEGIN fact:corridor_shirt_h_mm -->1,575<!-- END fact:corridor_shirt_h_mm -->mm)
  that the pumps and ACC-01 clamp to; the Circuit C cables run in the chase between them. It carries the transfer pumps
  (P-01 Blue supply, P-02 Brown recycle, P-03 waste, P-05 Brown drain), the pressure
  accumulator (ACC-01), and the pump-suction isolation valves.
- The **Pinhole Wall Filter Skid** — the filter train + the tray-drain skid mounted on the
  pinhole wall: the tray-drain pump P-04, the skid-row sample tap (SV-02) and diverter (DV-02),
  the 3-stage Big Blue filter (F1/F2/F3), the filter-output sample tap (SV-01) and diverter (DV-01),
  and the recycle-spray damper (ACC-02).

Each panel concentrates its part of the system in one accessible location. The panels serve
three functions:

1. **Structural mounting surface** — provides a rigid, flat substrate for
   equipment that would otherwise require individual mounting brackets on the
   corrugated container walls.
2. **Plumbing coordination** — all pump suction and discharge lines, filter
   connections, and valve positions are organized on one face, minimizing pipe
   runs and simplifying maintenance.
3. **Accessibility** — the panel faces the open end of the container. The operator approaches from the right walkway
   and reaches into the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm corridor to access the valves (the pumps are switched at the EP — §2.2).

The body of the report covers what the plumbing is and why; the shop drawings for the fabricated pump-run support boards are in [Appendix A](#appendix-a-fabrication-drawings).

---

## 2. Equipment Layout

The **Pinhole Wall Filter Skid** carries the
3-stage filter train + the tray-drain skid row P-04·SV-02·DV-02 (§2.1); the **Corridor Plumbing
Panel** carries the four corridor pumps (P-01/P-02/P-03/P-05) and the accumulator (§2.2–§2.3). Each panel has its
own front-elevation drawing; the drain-riser spine behind the corridor panel is two side-section sheets (Spine
Views A and B, §2.2), and the corridor pump power is [Electrical Sheet 4](electrical-report.md#73-wiring-construction).

### 2.1 Pinhole Wall Filter Skid — Filter Train + Tray-Drain Row

Three 4.5"×20" Big Blue filter housings in a horizontal bank mounted on
the pinhole wall — the heads pinned just under the
container's top side rail (8mm clear of its underside), the sump bowls hanging below — so the walkway stays clear and the
operator reaches up to service them. The **tray drain** feeds the filters: tray sump
→ P-04 → SV-02 sample tap → 3W-DV-02 → pressure gauge → F-01 (5μm sediment) → F-02 (KDF-55) →
F-03 (carbon) → SV-01 sample tap → 3W-DV-01. The tray-drain skid row (P-04·SV-02·DV-02)
sits directly under the filters; ACC-02 (the recycle-spray damper for P-02) is at the
panel's center-bottom.

**Pinhole Wall Filter Skid — Front elevation**

![TBS-001 — Pinhole Wall Plumbing Panel Layout](assets/pinhole-panel.png)

| Stage | Media | Housing |
|-------|-------|---------|
| F-01 (sediment) | 5μm MPP melt-blown polypropylene | 4.5"×20" Big Blue |
| F-02 (heavy metal) | KDF-55 heavy-metal removal | 4.5"×20" Big Blue |
| F-03 (carbon) | CTO coconut-shell activated carbon | 4.5"×20" Big Blue |

Each housing has 1" NPT inlet and outlet on the head; the heads sit on a common
line and the sumps hang below, each housing carried in its own FM25W-KIT single-housing bracket.
Inter-housing piping connects F-01 OUT → F-02 IN and F-02 OUT → F-03 IN using
1" PVC pipe (threaded at the filter ports) with 90° elbows routed outside the housing
bodies. Each bracket machine-screws through 25mm plywood-offcut standoff blocks into back-face pronged
tee-nuts in the 18mm ply backing, giving sump-bowl clearance — no fabricated bracket (see the
**DETAIL — HOUSING MOUNT (section)** inset on the panel elevation above).

**Pressure gauge:** a 2" gauge, 0–60 PSI ([ProSense G20-BD60-4CB](https://cdn.automationdirect.com/static/specs/cutsheet/G20-BD60-4CB_cutsheet.pdf)), stands on the riser to F-01, 1.65m above the
floor and facing the walkway, in a 1/2" tee with a 1/4" threaded branch ([Spears 402-072](https://www.pvcfittingsonline.com/products/1-2-x-1-4-sch-40-pvc-reducing-tee-socket-x-fipt-402-072)). It shows how clogged the filters
are: change the sediment cartridge when it reads 12 PSI with P-04 running. Past that P-04 no longer keeps up with the spray, and water stands in the tray.

**Head clearance:** the 20" sumps hang at roughly shoulder height for the 1.75m scale operator. 10" cartridges would clear the head, but at half the change interval.

| Stage | Cartridge | Removes | Replace every |
|-------|-----------|---------|--------------|
| F-01 | 5μm MPP sediment | Gross sediment, fiber lint, Prussian blue particles | 12 PSI on the gauge, or ~50 prints |
| F-02 | KDF-55 | Dissolved iron from ferricyanide wash water | ~60 prints |
| F-03 | CTO carbon block | Residual organics, color | ~40 prints |

### 2.2 Corridor Plumbing Panel — Pump Zone

**Four** Shurflo 2088 pumps mount on the Corridor panel (P-04, the tray-drain pump, lives on
the Pinhole Wall filter skid, §2.1). The accumulator ACC-01 sits at the column foot (§2.3).

| Pump | Circuit | Function |
|------|---------|----------|
| P-01 | Blue | Clean water supply to spray bar (via ACC-01) |
| P-02 | Brown | Recycle spray — pulls the clean IBC-3 buffer → ACC-02 → BV-05 → BV-06 → spray bar |
| P-03 | Black | Waste evacuation (IBC-4 → external drain X4) |
| P-05 | Brown | Brown drain-out (IBC-3 → external drain X3) |

All pumps are identical Shurflo 2088-554-144 units: 12VDC, self-priming diaphragm,
3.5 GPM with an open outlet, less against pressure (2.5 GPM at 10 PSI, 2.1 GPM at 20 PSI), shutting off at 45 PSI. Vertical mount, ports at the head, 127mm body width ×
216mm body height × ~114mm protrusion. Each screws to the pump shirt through the
four Ø5 holes in its built-in rubber feet. They sit in a single vertical column in the <!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm corridor;
P-01 draws both top-tier Blue totes through dip tubes in their top caps, P-02 and P-05 share IBC-3's dip-tube draw (near
column), and P-03 draws IBC-4's dip tube (far column).

**Corridor Plumbing Panel — Front elevation: the four transfer pumps (P-01/P-02/P-03/P-05), ACC-01, and full pipe routing**

![TBS-001 — Corridor Plumbing Panel Layout](assets/panel-layout.png)

**Spine side-sections (corridor side section) — two sheets, opposite
faces of the drain-riser spine** (two 18mm ply pieces behind the panel). Pumps mount on
the front face; the drain runs hang on the spine in the corridor gap clear of
both tote columns. Circuit C1 feeds
the four corridor pumps; P-04 lives on the Pinhole Wall filter skid on its own
fuse, C2. The two views share all structure + fittings as landmarks; each face's
own pipe runs appear on its own sheet, projected from the 3D model.

**Spine View A — intake face:** the four pump suctions through BV-01/03/02/07
(P-01 off the Blue draw tee fed by the IBC-1/IBC-2 cap draws through BV-12/BV-13;
P-02 and P-05 off the IBC-3 cap draw through BV-14; P-03 off the IBC-4 cap draw
through BV-15, up the lower spine), the
DV-01 and DV-02 waste legs through CV-2 / CV-3 into the low IBC-4 merge tee under the lower spine, with one waste riser from there to IBC-4, the X1 fill running
along the upper spine to its riser, and the Blue supply trunk. The X1 run clamps flush to the upper spine's
far face beside the X3 / X4 lines, with CV-1 sitting in a notch in its top edge.

![TBS-001 — Corridor Plumbing Panel Spine View A (−Yd intake face)](assets/panel-spine-view-a.png)

**Spine View B — discharge face (a mirror of A):** the X3 brown (P-05) and X4
black (P-03) pump discharges running along the upper spine to the sealed end-wall
ports, P-01 → ACC-01, P-02 → ACC-02 (down the far board to the under-walkway
ribbon), the DV-01 recycle → IBC-3, and the IBC-2 fill.

![TBS-001 — Corridor Plumbing Panel Spine View B (+Yd discharge face)](assets/panel-spine-view-b.png)

#### Pump electrical — Circuit C1 (corridor) / C2 (tray drain)

The pump circuit is **dual-fused** off the Blue Sea fuse block, both legs under one **2-pole
master pump switch on the Electrical Panel (EP)** ([Electrical Report §7.2–7.3](electrical-report.md)):

- **C1** (15A fuse, 14 AWG) runs the ceiling trunk to a **12V DC distribution block**
  (positive + shared negative bus) on the front face of the corridor panel's rear board, above the
  pump shirt and facing the corridor, so it can be reached for service; its cables run down the gap
  between the shirt and the rear board, and a short 14 AWG marine-duplex branch through the shirt
  feeds each of the four corridor pumps.
- **C2** (10A fuse, 14 AWG) feeds P-04 on the Pinhole Wall filter skid (§2.1). It shares one 4-core cable with C1 as far as the
  ceiling trunk above P-04, where its two cores turn off.

| Item | Spec |
|------|------|
| Feed | One 14 AWG 4-core round boat cable: C1, 15A fuse (four corridor pumps) · C2, 10A fuse (P-04) |
| Master switch | 1 × Blue Sea 6010 dual-circuit (2-pole) m-Series switch, **switch 4 on the EP fascia** — one cutoff for both legs |
| Drain-pump switches | **S-05** (P-05) and **S-03** (P-03) — IP68 SPST toggles in sealed boxes on the near-upper side board, beside BV-02 / BV-07; OFF except during a pump-out |
| Distribution | 12V DC + / − bus block on the rear of the plumbing panel, fed from C1 |
| Branches | 14 AWG marine duplex, ~0.5–1m, block → pump, curved-elbow conduit (<!-- BEGIN fact:pump_current_a -->5.2<!-- END fact:pump_current_a -->A / <!-- BEGIN fact:pump_draw_w -->62<!-- END fact:pump_draw_w -->W per pump) |

The master switch energizes all four corridor pumps; one at a time does the work. During a wash,
the spray selector **BV-05** chooses Blue (P-01) or Brown (P-02). The selected pump delivers,
while the other's discharge is blocked, so it builds pressure and its Shurflo **internal
demand/pressure switch** holds it off (ACC-01 holds P-01's side). The drain pumps are kept out of
this by **S-05 / S-03**. With their suction valves (BV-02 / BV-07) closed they could not build
pressure, so their pressure switches would never stop them; the local switches keep them dead
until a pump-out, when the operator runs one at a time. P-04 on C2 runs **concurrently** with the
C1 supply pump, so the tray drains as fast as the spray bar fills it (the continuous flow-through
wash, [Water System Report §6](water-system-report.md)). C1's 15A fuse covers the one working
pump with margin; C2 carries P-04 alone.
The distribution block sits **above the spill line**, IP-rated and sealed, with drip
loops, per the wet-zone rules in [Electrical Report §7.5](electrical-report.md); the
master switch is on the EP, clear of the wet zone.

### 2.3 Accumulator

| Parameter | Value |
|-----------|-------|
| Model | SeaFlo SFAT-075-125-01, 0.75L (25.3 fl oz) |
| Dimensions | 127mm OD × 200mm length |
| Position | Corridor panel, at the column **foot** (below P-01, so the accumulator sits at the base) |
| Port | 1/2" NPT, bottom |
| Function | Smooths P-01 pump cycling, maintains pressure when the pump is off |

ACC-01 sits inline on the Blue discharge path between the P-01 outlet and the spray-bar supply trunk (to the selector BV-05).
The accumulator's air bladder absorbs pressure pulsations from the diaphragm
pump, providing steady flow to the spray bar.

---

## 3. Valves

### 3.1 Ball Valves (Isolation)

| Valve | Size | Panel | Function |
|-------|------|-------|----------|
| BV-01 | 1/2" | Corridor | P-01 (Blue supply) suction isolation |
| BV-02 | 1/2" | Corridor | P-05 (Brown drain) suction isolation |
| BV-03 | 1/2" | Corridor | P-02 (Brown recycle) suction isolation |
| BV-04 | 1/2" | supply | TAP-01 chemistry-tap isolation |
| BV-05 | 1/2" | supply | Spray Blue/Brown **SELECTOR** — 1/2″ 3-way divert (same valve as DV-01/02) |
| BV-06 | 1/2" | spray bar | Spray-bar **ON/OFF** — 1/2″ 2-way ball valve |
| BV-07 | 1/2" | Corridor | P-03 (waste evacuation) suction isolation |
| BV-12 | 1/2" | Blue valve station | IBC-1 draw (dip tube) — to the draw tee → BV-01 |
| BV-13 | 1/2" | Blue valve station | IBC-2 draw (dip tube) — to the draw tee → BV-01 |
| BV-14 | 1/2" | Near board | IBC-3 draw (dip tube) — to the P-02 / P-05 tee |
| BV-15 | 1/2" | IBC-4 | Waste dip-tube draw (pump-gap run at the corridor mouth, X4900 Z1690) — to P-03 |
| BV-16 | 1/2" | Blue valve station | IBC-1 fill — from the X1 fill tee |
| BV-17 | 1/2" | Blue valve station | IBC-2 fill — from the X1 fill tee |

BV-01/BV-02/BV-03/BV-07 are the Corridor panel pump-suction isolation valves; **BV-04**
isolates the TAP-01 chemistry tap. These five, BV-06 and BV-12 to BV-17 are 1/2" PVC quarter-turn **2-way** ball valves
(SMC PVC250-8F8F-B, [SMC 250 Series](https://www.specialtymfg.com/catalog/?page=product&cid=250&id=pvc250_8f8f_b_brkt_32939),
sold by [US Plastic as 22136](https://www.usplastic.com/catalog/item.aspx?itemid=36902)): 67mm long, a 41mm-square body
and a 67mm lever. The SMC valve's lugged body is wider than the riser
standoff on the support boards, so each board-backed valve (BV-02, BV-03, BV-07, BV-14, BV-15) sits in a through-notch in its board, and no riser
clip lands on a valve body: the clips either side hold each valve, so none needs its own bracket. Each handle is fitted so its quarter turn to closed swings toward the open side shown in
the 3D model: turned the other way, most handles would strike a neighboring riser, clip or frame upright.

**Tote outlets.** The totes are ordered with a bottom outlet valve ending in a 2" NPS male thread. The outlets
sit on the totes' walkway (−X) face, centered on the 1,000mm side, at Z140 — under the film plane's bottom edge (Z160),
where there is no room for a fitting run. Every tote draws by dip tube through its top cap instead, so each valve
stays shut and carries a 2" NPS dust cap ([CPP 2BC20N024](https://us.cpp.parts/products/2-npt-female-dust-cap-pp-blk)). The valve holds the liquid; the cap only protects the
thread and is not rated for pressure. IBC-3's and IBC-4's are maintenance clean-outs, opened to drain the residue and sediment below the dip tube's foot.

**IBC-4 draw.** A dip tube in IBC-4's outer cap port reaches to just above the bottle floor. Its hose leaves the cap
toward the corridor beside the waste inflow, without crossing it, runs over the bottle top at Z1109 and turns up onto a pipe
end behind the rear panel at Z1235. The pipe rises up the lower spine's far face to the
pump-gap wrap. It runs back toward the walkway at Z1640
through **BV-15** (X4900, at the corridor mouth beside BV-07), then up through BV-07 to P-03. P-03 pumps it out through X4. The dip tube leaves about 36 L in the tote at each pump-out.

**Tote top caps.** Every tote's inflow enters through its 6" top cap, a two-port cap with two 2" NPT
ports (Cary 26WA34): X1 feeds both Blue totes, DV-01's recycle feeds IBC-3 (whose second port carries its dip-tube draw), and the merged
DV-01/DV-02 waste feeds IBC-4. Each line port takes a 2" MNPT × 1/2" FNPT reducing bushing ([McMaster 4596K437](https://www.mcmaster.com/4596K437/)),
a threaded street elbow ([Spears 412-005](https://maxx-supply.com/elbow-90-degree-street-mpt-x-fpt-pvc-schedule-40-1-2-412-005/))
that turns the line level, and a hose barb. From there one hose per line runs to a barb in the corridor (§4.4): no glued pipe or elbow
sits over a tote, and a tote comes out with its hoses once two clamps are undone. The X1, X3 and X4 bulkheads (Banjo TF200, 2" FNPT through)
take the same 4596K437 bushing on the inside.
On the bottom tier (IBC-3, IBC-4) the upper tote's pallet sits on the cage, so the hoses run over the bottle top and pass out through the
cage mesh under its top rail at Z1109. On the top tier they pass between the cage rail and the corridor frame's top rail: 28mm of
room for a hose of 22.6mm, 2.4mm free above and 2.7mm below on paper. The gap is measured when the totes arrive, and the hose is looked
at for rubbing after the first move ([Build Checkpoints](build-checkpoints.md)).

**Dip tubes.** All four draw ports are made the same way inside the tote. The bushing is tapped ½" NPT from below as
well as from above. A ½" male adapter, sealed with thread tape, screws up into it, and the tube (½" Sch 40 PVC) is glued
into the adapter. The tube's foot stands 30mm above the bottle floor. The threads must be airtight: a leak above the water
lets the pump draw air. The bushing's underside is not shown on McMaster's drawing, so it is looked at before it is tapped
([Build Checkpoints §4](build-checkpoints.md#4-checkpoint-3-as-parts-arrive)). If it is hollow, a ½" tank fitting
([Banjo TF050](https://www.zoro.com/i/G2270107/)) in a cap without that 2" port takes its place. The tube is about 0.9m
long, so it goes in while there is room above the cap: on the upper totes, before the tote is lifted into place.

**Breathers.** Every tote breathes through a CPP HMVMN20MM027 2" straight-thread pressure/vacuum vent (opens at ~1.6 psi, ~0.02 psi vacuum; [CPP drawing + specification](https://us.cpp.parts/products/2-nps-bsp-male-ibc-vent-anti-vacuum-pressure?variant=49587242434908)) in its bottle top,
140mm from the cap center toward the outer wall. It sits in a 2-1/2in hole-saw cut, its gasket sealing on the outside
face, held by a 2" straight-thread (NPSL) locknut drawn up inside through the cap opening. It lets air out as the tote
fills and in as a pump draws it down, and stays shut in transport, so no vent is opened or closed by hand.

**IBC-3 draw.** A dip tube in IBC-3's outer cap port reaches to just above the bottle floor. Its hose runs under the upper pallet and out through the cage mesh
beside the DV-01 recycle hose, and turns down onto a barb in the top of **BV-14**, at the top of the near-lower board
(Z980, two P-clips on the pipe below it, handle turned toward the walkway). The pipe goes down the board, jogs −X clear of BV-03, and joins a
tee at the foot of the P-02 riser: the branch rises through BV-03 to P-02, the run continues +X to the P-05 riser.
Citric acid for pH correction goes in through a ½in hole in the bottle top at the walkway edge, closed by a rubber
stopper (McMaster 9277K33).

**Blue caps and valve station (IBC-1, IBC-2).** Both Blue cap ports carry a line: one takes the fill, the
other a dip tube that reaches to just above the bottle floor. A hose from each port runs level over the cage rail to a barb on top of
its pipe in the **Blue valve station**, on the
upper-far support board at the corridor front. The barbs stand about 2m up, 35 to 250mm in from the corridor mouth. X1 rises behind the panel; from the top of its riser a hose crosses over the rear panel and drops
to the station, where a pipe goes down to the fill tee; pipes go up from it through **BV-16** (IBC-1) and **BV-17** (IBC-2). The dip
tubes' hoses come down through **BV-12** (IBC-1) and **BV-13** (IBC-2) into the draw tee, which drops to BV-01 and P-01.
All five station risers share one plane, as close to the far-upper board as the corridor frame's far top rail lets them rise past it, which leaves the corridor clear in front of the station. The four valves sit side by side at hand height, each held by P-clips on the pipe beside it, clear of the valve body; the lanes are spaced so each valve's union nut clears the neighboring riser, BV-17 sits 90mm above BV-16, and BV-12 (nearest the corridor mouth) sits lowest, below BV-16, so it hides none of the valves behind it. BV-12 and BV-17 are fitted with the union at the top. All four
have their handles pointing straight at the operator, closing toward −X (out toward the corridor mouth).
The cap-to-ceiling gap (top tier, <!-- BEGIN fact:ibc_ceiling_clearance_mm -->55.3<!-- END fact:ibc_ceiling_clearance_mm -->mm) and the cap-to-pallet gap (bottom tier) are to be
confirmed on a measured tote.

**Spray selection uses two 1/2″ valves, BV-05 and BV-06,** rather than one 3-way L-port. Both the
Blue (fresh) and Brown (recycle) lines converge here, and the operator needs three states: Blue →
spray, Brown → spray, and off. A single 3-way that both selects *and* shuts off is only available
as an **L-port in 3/4″** (Banjo V075BL), which needs reducers to the 1/2″ lines and a verified OFF
detent, since some L-ports cross-connect the two inlets at the 4th quarter-turn. The design uses
**two plain 1/2″ valves** instead:

- **BV-05 — Blue/Brown selector:** the same 1/2″ 3-way valve as 3W-DV-02, plumbed **2 inlets → 1 outlet**, set at the panel to pick Blue or Brown.
- **BV-06 — spray on/off:** a 1/2″ 2-way ball valve at the **spray-bar feed**, where the operator
  controls flow during the wash pass.

This keeps everything **1/2″ (no reducers)**, avoids the L-port OFF-detent risk, costs less than the
3/4″ L-port, and puts the on/off where the operator's hand is.

### 3.2 Diverter Valves (3-Way)

| Valve | Size | Position | Function |
|-------|------|----------|----------|
| 3W-DV-01 | 1/2" FNPT | After the filter train + SV-01 sample tap (the line steps down to 1/2" after SV-01) | Routes filtered water to recycle (IBC-3 Brown buffer) or Black (IBC-4 waste) based on the SV-01 pH reading |
| 3W-DV-02 | 1/2" FNPT | Skid row, after SV-02 | Routes the tray-drain water into the filters (F-01, recycle) or straight to Black (IBC-4 waste), ahead of the filter train |

All three (3W-DV-01, 3W-DV-02 and the BV-05 spray selector) are the same 1/2" panel-mount SMC Series 639 3-way ball valve
([US Plastic 22365](https://www.usplastic.com/catalog/item.aspx?itemid=83635); 84mm side port to side port, 52mm lever).
It has two positions only, bottom port to one side port or to the other, so the two side lines never connect and there is no
OFF. Each diverter is fed through its bottom port and sends the flow out one side or the other (3W-DV-01: recycle or waste; 3W-DV-02: F-01 or waste). The ports of 3W-DV-02 and 3W-DV-01's bottom port take a 1/2" socket × MNPT male adapter ([McMaster 4880K61](https://www.mcmaster.com/4880K61/)); 3W-DV-01's two side ports take a threaded swivel elbow (§4.4), because its pipes turn straight away. The line carries only the P-04 drain-pump flow (about 3 gpm), which a 1/2" full-port ball passes easily.

**3W-DV-02** sits ahead of the filters so heavily contaminated drain water can bypass them and
the recycle loop entirely ([Water System Report §4.2](water-system-report.md)).
Its settings are in the [Operating Manual §4.2](operating-manual.md).

**3W-DV-01** is the pH-gated valve, set from the **SV-01** sample (below): filtered water at pH <!-- BEGIN fact:brown_ph_lo -->6.5<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> routes to
recycle (IBC-3 Brown buffer, which P-02 later sprays back); pH <<!-- BEGIN fact:brown_ph_lo -->6.5<!-- END fact:brown_ph_lo -->, ><!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> or discolored routes to Black (IBC-4).
Its settings are in the [Operating Manual §4.2](operating-manual.md).

### 3.3 Check Valves

| Valve | Size | Position | Function |
|-------|------|----------|----------|
| CV-1 | 1/2" | X1 bulkhead fill line | Prevents backflow from the Blue totes to the external fill port |
| CV-2 | 1/2" | DV-01 reject leg, just before the IBC-4 merge tee (foot of the drain-riser spine) | One-way into the merge — stops the IBC-4 riser draining back through DV-01 into the filter train |
| CV-3 | 1/2" | DV-02 waste leg, on its short rise into the IBC-4 merge tee (foot of the drain-riser spine) | One-way into the merge — stops the DV-01 reject leg back-feeding the DV-02 leg |

The Shurflo 2088 pumps carry integral check valves, but those sit upstream of the diverters. CV-1
guards the one non-pumped path, the X1 fresh fill from a pressurized supply. CV-2 and CV-3 make the two waste legs
one-way where they share the IBC-4 merge tee. All three are in the IBC zone, not on a panel.

CV-1, CV-2 and CV-3 are 1/2" SMC
Series 685 poppet checks ([US Plastic 22210](https://www.usplastic.com/catalog/item.aspx?itemid=36847); 64mm long,
Ø37, 1/3 psi cracking), threaded straight into the riser.

### 3.4 Sample Taps (SV-01, SV-02)

| Valve | Size | Panel | Function |
|-------|------|-------|----------|
| SV-01 | 1/2" | Pinhole Wall | Filtered-Brown line (F-03 outlet → 3W-DV-01) — pH sample before the Blue/Black diversion |
| SV-02 | 1/2" | Pinhole Wall (skid row) | P-04 tray-drain discharge (→ 3W-DV-02) — pH sample before the recycle/waste diversion |

**SV-01** gives the filter output a sampling point. It is an in-line PVC sampling valve
([McMaster 3525N13](https://www.mcmaster.com/3525N13/)): the line runs straight through it and never shuts off, and its
handle opens a 1/4" outlet. The valve is turned on its run so the outlet faces down and the lever faces the
operator; a straight 2" spout (a 1/4" Sch80 NPT-male pipe adapter, [McMaster 9173K31](https://www.mcmaster.com/9173K31/))
drops the sample into the cup. Its ends are 1/2" male NPT, so each side lands
on a 1/2" socket × FNPT female adapter ([McMaster 4880K81](https://www.mcmaster.com/4880K81/)). It sits on
the panel face **above the spill line**, with room under the spout for a cup held from the right walkway. SV-02 is the same valve on the 1/2" P-04 discharge, ahead of 3W-DV-02.

SV-01 draws while P-04 pressurizes the filtered line; a ~50 ml sample sets 3W-DV-01
(recycle-return at pH <!-- BEGIN fact:brown_ph_lo -->6.5<!-- END fact:brown_ph_lo -->–<!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi -->, Black-waste above pH <!-- BEGIN fact:brown_ph_hi -->7.5<!-- END fact:brown_ph_hi --> or on discoloration). The sampling
procedure is in the [Operating Manual §4.2](operating-manual.md).

---

## 4. Pipe Specifications

| Run | Schedule | Nominal Size | OD (mm) | Material | Notes |
|-----|----------|-------------|---------|----------|-------|
| Pump suction/discharge | Sch 40 | 1/2" | 21.3 | PVC Sch 40 | Matches Shurflo 2088 port thread |
| DV-02 outputs | Sch 40 | 1/2" | 21.3 | PVC Sch 40 | To F-01 (recycle) or IBC-4 (waste) |
| Filter outlet → SV-01 → DV-01, DV-01 outputs | Sch 40 | 1/2" | 21.3 | PVC Sch 40 | To Brown IBC-3 (recycle) or Black IBC-4 |
| Filter inter-stage | Sch 40 | 1" | 33.4 | PVC Sch 40 | F-01 → F-02 → F-03 only, matching the Big Blue 1" NPT ports |
| IBC fill/draw (internal) | Sch 40 | 1/2" | 21.3 | PVC Sch 40 | Tote cap lines, dip-tube draws, Blue valve station, X1 fill |
| IBC fill/drain (external bulkhead) | Sch 40 | 2" | — | PP (EPDM gaskets) | Bulkhead unions with camlock |
| Spray bar flex hose | — | 1/2" | — | Reinforced braided PVC | <!-- BEGIN fact:spray_bar_hose_m -->5.1<!-- END fact:spray_bar_hose_m -->m, coiled, BV-06 to beam center feed |

Every internal run is 1/2" pipe, matching the Shurflo 2088 pump ports (1/2"-14 male
parallel thread), except the filter-skid inter-stage, which stays 1" between the Big Blue
1" NPT ports. The line size changes only at the two ends of the skid: a 1"×1/2" reducer
bushing in the F-01 inlet and another in the F-03 outlet. The 2" tote-cap ports and the
X1/X3/X4 bulkheads step straight down to 1/2" through a 2" MNPT × 1/2" FNPT bushing.

### 4.1 Joint Convention

**Pipe joints are solvent-weld (slip socket) by default — the run is glued PVC.**
**Threaded (NPT) is used *only* where a run lands on a hard component that must be
removable for service:** pumps, filter housings, valves, check valves, tank
bulkheads, sample taps, and the accumulator. Each such interface uses a **slip×NPT
transition adapter** (a male adapter glued into the run, threaded into the
component's port). This keeps the run cheap and leak-free while every component
can be unscrewed for maintenance.

Classifying the BOM by this rule:

| Category | Connection | Parts |
|---|---|---|
| **Run joints — SLIP** | glued PVC socket | tees, elbows, couplings, pipe |
| **Component interfaces — THREADED** | NPT (via slip×NPT adapter) | ball/diverter/check valves, camlocks, tank bulkheads, pump & filter ports, sample taps, accumulator |

### 4.2 Material: PVC Schedule 40 (justification)

The run pipe is **PVC Sch-40, solvent-welded**. PVC is chosen over HDPE because for this
service the deciding factors are **buildability and cost**, not the toughness where HDPE leads:

- **Joining — decisive for a hand-built system.** PVC solvent-welds with primer + cement and
  hand tools; HDPE *cannot be glued* — it needs heat-fusion equipment or bulkier, costlier
  mechanical/barbed fittings. Solvent-weld is what makes the §4.1 slip convention practical.
- **Pressure.** At the 45 PSI where the Shurflo 2088 shuts off, Sch-40 (½" ≈ 600 PSI @ 73 °F) carries a
  ~13× margin — a non-issue for either material.
- **Chemistry.** Both are fully compatible with the dilute cyanotype wash (potassium
  ferricyanide, ferric ammonium oxalate, citric acid) — no advantage either way.
- **Cost & availability.** PVC pipe, fittings, and valves are the cheapest option and stocked
  everywhere (Home Depot); HDPE fittings are scarcer and pricier.

**The trade accepted:** HDPE's edge is toughness — impact, vibration, and freeze resistance
for a transported system. Both risks are mitigated operationally: the system is **drained for
transport** (no freeze-crack, less vibration mass), and every pump, accumulator, tote cap and the filter bank is joined to the rigid
pipe by a **hose** (§4.4), so pump vibration and a shifting tote
can't fatigue-crack a solvent-weld joint; rigid runs are clipped at
close intervals. Runs stay off the sunniest wall face — PVC softens near 60 °C, though it
retains > 200 PSI hot, far above service.

### 4.3 Pump-run supports

The corridor pump risers and the back-of-panel drain runs cantilever off the pump ports and
tote taps, so each is backed and clamped rather than left hanging on its solvent-weld joints.
The method mirrors the rear panel: **18mm exterior-ply boards recessed flush** into the window
between the IBC-frame front and rear side-posts, carried on **steel L-brackets** — each one piece of
1-1/4×1-1/4×3/16 angle, one leg screwed to the post inner face, the ply bolted to the other — with the runs held to the
board face by **cushioned P-clips** (1/2" EPDM-lined loop clamps). The board elevations and the L-bracket, P-clip and fabrication-schedule detail are Support Sheets 1 and 2 in [Appendix A](#appendix-a-fabrication-drawings).

- **Corridor side walls** — two boards per wall, a lower and an upper. Each lower board is tall enough
  to carry up to three clamp rows on its risers. The far-lower (film-plane) board backs the DV-01
  recycle and P-02 discharge pipes; the near-lower board carries the
  P-02 suction (BV-03) **and the P-01 suction (BV-01)**. BV-01 stands about 69mm off the
  board so it sits clear of the pipes on the board for hand access: the pipe from the draw tee steps off above it and
  the valve's body bears on a ply riser block. BV-03 sits back in a notch in the board. The near-upper board carries BV-02 / BV-07
  (P-05 / P-03 suction) and the S-05 / S-03 pump switches. The far-upper board backs the Blue valve-station
  risers (§3.1), each clipped to it on a standoff block; the X1 hose passes over its top edge. Each riser is pulled flush onto its board plane, and the DV-01 recycle
  line runs down the far-lower board between DV-01 and IBC-3. The near-lower board reaches down past the
  IBC-3 tee, so the lower legs of the P-02 suction, the IBC-3 draw and the P-05 inlet clamp to it
  below BV-03. Its bottom corner at the pump column is notched around the ACC-01 Blue outlet drop. The far-lower
  board reaches down level with the pump-mount shirt's bottom; the P-01 → ACC-01 hose stands in a closed slit at the pump
  column, so a strip of board below it ties the two halves together. The hose hangs between its two elbows and takes no clip.
- **Mouth spine** — an 18mm ply board on edge along the corridor floor at the mouth. The DV-01 waste
  crossing and the ACC-01 Blue outlet crossing share one lane 35mm apart and clamp to its face.
  It is one plain piece standing on the floor-anchor sub-plate, cleated to the rear panel. The DV-02
  waste run passes straight along its other face at the ribbon height, clipped to it, and out
  through the rear panel; P-02 → ACC-02 crosses over it through a drilled hole in the spine.
- **X1 fill riser** — where the X1 run climbs over the rear frame, it clamps flush to the far face of a tab
  the upper drain-riser spine carries up beside it at the rear-panel end. From its top a hose crosses over the rear
  panel, whose top stops just under it (no hole), to the valve station.
- **Clip spacers** — where a pump lane leaves only 1–3mm between a clip tab and its board (the
  corridor side boards, the lower spine and the upper spine's far face), the tab sits on nylon washers on its screw
  ([McMaster 90295A218](https://www.mcmaster.com/90295A218/), 1/4in, 0.375in OD): one on the side
  boards and the lower spine, two on the upper spine. Every other clip stands on a ply-offcut block; where two lines run side by side, one block carries both clips, with their tabs turned apart.
- **How a block is held** — on plywood, wood glue and one flat-head screw from the board's back, driven before the board is
  hung: #8 × 2in, or #8 × 1-1/4in where the block is under 33mm deep. On the container wall, the block's first 18mm layer goes on one M5 weld
  stud on an inner flat, its nut sunk, and the other layers are glued on over the nut, so nothing goes through the steel (Support Sheet 2, Details C and D).
  Behind the TAP-01 and BV-05 risers the wall folds away, so their first layer is a long strip reaching sideways to a flat, on two studs.
- **Drain-riser spine** — two pieces, so neither needs a hand reaching behind it past a tote. The **lower spine** stands on the near side of the IBC-4 draw riser and the single waste
  riser (one lane, the DV-01 lane, so DV-01 runs straight into the merge tee below it), cleated to the rear
  panel; both risers clamp flush to its far face. The waste riser stands where it turns straight into IBC-4 at the
  crossing height, so it has no run along the spine. The **upper spine**,
  cut just under the X3 line, carries the P-05→X3 and P-03→X4 lines on its far face toward the end wall and
  the X1 pipe beside them (CV-1 in a notch in its top edge), and is cleated to the rear panel at three heights. Every spine cleat,
  the mouth spine's included, takes two #8 × 2in screws through the rear panel and two #8 × 1-1/4in through the spine board, staggered in height so they pass each other.
- **Filter skid** — the vertical skid runs (DV-02→F1, tray-sump→P-04, F3→SV-01) are pulled onto
  the backing panel and clamped, with the ACC-02 / SV-01 / DV-02-row horizontals held to the panel.

The corridor ball valves (BV-01 / BV-03 on the near-lower board, BV-02 / BV-07 on the near-upper board) sit
below the clamp row above them, square to their risers: BV-01 / BV-03 / BV-14 handles point −X toward the
corridor mouth, BV-02 / BV-07 point into the corridor and close toward −X, clear of the S-05 / S-03 pump switches. Hardware: four side boards cut from the corridor ply sheet,
with their angle L-brackets, TEK screws and cushioned 1/2" P-clips counted in the Support Sheet 2
fabrication schedule (§8).

### 4.4 Hoses

Straight pipe is glued for the long runs. Every pump port, both accumulators, the filter bank's inlet and outlet, the sample tap SV-01
and all eight tote-cap lines are joined to it by a hose, 25 in all, made of the same few parts:

| Part | Where |
|---|---|
| Hose, ⅝in bore with steel wire inside ([Trident 163](https://tridentmarine.com/wp-content/uploads/2014/04/163-Specifications-Sheet.pdf): 22.6mm outside, least bend radius 33mm, 12.8 PSI vacuum, 77 PSI, drinking water) | all 25. The wire keeps a pump's suction from flattening it |
| Barb with a male thread ([McMaster 48315K91](https://www.mcmaster.com/48315K91/)) | into a valve, a tote-cap elbow, a filter's reducer, or a female adapter glued on a pipe end |
| Barb with a female thread ([McMaster 48315K98](https://www.mcmaster.com/48315K98/)) | onto a pump's swivel elbow, a sample tap or an accumulator |
| Swivel elbow ([Shurflo 244-3366](https://www.pentair.com/en-us/commercial-filtration/products/replacement-parts-and-accessories/elbow-fittings.244-3366.html)) | the pumps' ports, ACC-01 and 3W-DV-01's two side ports. Its nut goes on by hand |
| Hose clamp | one on every hose end |

- **The barbs are made for a ⅝in bore** (barb Ø16.5mm, "for ½ pipe size" on their drawings); ½in hose would have to stretch by 30%.
- **The tightest hose bends at 37.8mm** (IBC-3's draw), against the 33mm allowed.
- **A pump comes off without cutting:** back off its two swivel nuts and undo its four screws. The three filters come off as one piece after
  two hose clamps.
- **The swivel elbow's sizes are assumed.** Neither the maker nor the shops give any. The lines are drawn with a nut Ø32mm × 16mm and 13mm from port
  to center; a nut up to Ø38mm fits, and one of Ø44mm would touch at P-03 and P-05. One elbow is bought and measured before
  assembly ([Build Checkpoints](build-checkpoints.md)).

---

## 5. Flow Paths

### 5.1 Blue System — Clean Water Supply

```
IBC-1 + IBC-2 (Blue, in parallel: dip tubes → BV-12 / BV-13 → draw tee)
      │
    BV-01  (P-01 suction)
      │
    P-01
      │
   ACC-01
      │
    BV-05  (selector: Blue)
      │
    BV-06  (spray on/off)
      │
   spray bar (4m flex hose)
```

P-01 draws from the two Blue totes in parallel (a dip tube in each top cap, through BV-12 and BV-13
into the draw tee), pressurizes through ACC-01 (0.75L accumulator),
and delivers through the selector BV-05 and the on/off BV-06 on the pinhole wall. A 4m flexible hose
connects BV-06 to the spray bar center feed bulkhead.

### 5.2 Brown System — Used Water Recycling

```
Tray sump
    │
  P-04  (tray drain)
    │
  SV-02  (pH sample)
    │
 3W-DV-02 ──────────────→ IBC-4 waste (heavy contamination)
    │
  Pressure gauge  (0–60 PSI)
    │
 1/2"→1" bushing
    │
  F-01  (5μm sediment)
    │
  F-02  (KDF-55)
    │
  F-03  (carbon)
    │
  SV-01  (pH sample)
    │
 3W-DV-01 ──────────────→ IBC-4 waste (below pH 6.5, above 7.5, or discolored)
    │
 IBC-3  Brown buffer (pH 6.5–7.5)


IBC-3  Brown buffer             (recycle spray, wash 1)
    │
  BV-03  (P-02 suction)
    │
  P-02
    │
 ACC-02
    │
  BV-05  (selector: Brown)
    │
  BV-06  (spray on/off)
    │
 spray bar


IBC-3  Brown buffer             (drain-out at a pump-out)
    │
  BV-02  (P-05 suction)
    │
  P-05   (switched by S-05)
    │
 X3 end-wall port → hauler's tanker
```

P-04 lifts drain water from the processing tray sump up to the filter bank and, via 3W-DV-02,
sends it into the 3-stage filter train. The SV-01 sample tap after the filters feeds the
pH check that sets 3W-DV-01: recycle (IBC-3 Brown buffer) or Waste (IBC-4). **P-02** then recirculates the clean IBC-3 buffer to the spray bar (via
ACC-02, BV-05 and BV-06) — the recycle-spray loop.

### 5.3 Black System — Waste Containment

```
3W-DV-01 reject ──────┐
                      ├──→ IBC-4  (waste)
3W-DV-02 waste ───────┘       │
                            BV-07  (P-03 suction)
                              │
                            P-03   (switched by S-03)
                              │
                         X4 end-wall port → hauler's tanker
```

P-03 is dedicated to waste evacuation. X4 sits above the top of IBC-4, so the tote cannot drain
through it by gravity: P-03 pumps the waste up and out to the hauler's tanker
([Water System Report §4.3](water-system-report.md)). The same holds for X3 and P-05 on IBC-3. Each
port carries a tethered camlock dust cap whenever no hose is connected. The three ports sit in a
welded mild-steel recess box in the end wall, so nothing projects past the container's ISO envelope
([IBC Stacking Report §6](ibc-stacking-report.md#6-external-bulkhead-ports)).

---

## 6. Mounting and Structure

### 6.1 Panel Mounting

The **Corridor Plumbing Panel**'s rear panel is recessed into the back opening of the deep-box corridor frame, flush
with the rear uprights' inside faces, and screws to six 1×1×3/16in steel angle brackets welded to those uprights (three
per upright, at the shirt spacer-block heights). The pump shirt is tied back to the rear panel through two-ply 18mm
spacer blocks at both edges: the blocks are screwed to the rear panel on the bench, and the shirt screws to the blocks from the corridor, so it comes off alone. The frame provides rigid lateral restraint — neither board touches the container walls.

The **Pinhole Wall Filter Skid** uses no separate frame: each housing is carried in its own **FM25W-KIT
single-housing bracket** carrying the ~5kg filled housing. Each bracket fixes with **two M6 × <!-- BEGIN fact:filter_screw_l_mm -->45<!-- END fact:filter_screw_l_mm --> zinc pan-head machine screws** (+ an Ø18 oversized M6 washer spanning the 5/16-sized ear
bore) through its ears into **back-face pronged tee-nuts in the 18mm plywood backing** — a
re-torqueable joint, not wood or lag screws. The tee-nut flanges are counterbored flush and the screw tips stop inside the ply: the backing sits hard on the wall's inner flats, and the corrugation's position behind it is unknown until the wall is measured, so nothing may stand proud of its back face. One <!-- BEGIN fact:filter_standoff_mm -->18<!-- END fact:filter_standoff_mm -->mm plywood-offcut standoff block behind each ear
spaces the housing off the ply so the sump bowl hangs free, <!-- BEGIN fact:filter_wrench_gap_mm -->30<!-- END fact:filter_wrench_gap_mm -->mm off the backing, with room behind it for the Big Blue wrench at cartridge changes.

The board itself hangs on 18 M6 × 30 weld studs, three on each of the six inner flats behind it, each with an Ø18 washer and a nyloc nut. No hole goes
through the wall. Mark and drill the board after the flats are measured.

### 6.2 Pump Mounting

Each Shurflo 2088 screws to its board (the pump shirt; the filter-skid ply for P-04) through the four 0.188in (Ø5) holes
in its built-in rubber mounting feet ([Shurflo 2088-554-144 drawing](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf)) — no separate bracket: #8 × 1-1/4in zinc flat-head wood screws, a #8 finishing washer under each head so it bears on metal, not the rubber foot (the tip stands ~3mm proud of the shirt's back face, into the spacer gap). P-04 on the skid takes #8 × 1in so its tips stay inside the skid ply. Pump body orientation
is vertical with ports at the head (top), facing left and
right. This orientation keeps the column inside the <!-- BEGIN fact:corridor_panel_w_mm -->165<!-- END fact:corridor_panel_w_mm -->mm-wide
shirt and allows gravity to assist with priming.

### 6.3 Corridor Panel Protrusion Envelope

| Component | Front (−X) face | Proud of the pump shirt |
|-----------|-----------------|-------------------------|
| Pump body (Shurflo 2088) | X4953 | 116mm |
| Accumulator (ACC-01) | X4940 | 130mm |

The suction-valve loops and the valve-station risers come forward to about X4745 for reach from the walkway, still
inside the deep-box frame and clear of the film-plane right rail at X<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->.

---

## 7. Pipe Routing Conventions

All piping on the plumbing panel follows the parallel-wall drawing convention
used throughout TBS-001 engineering diagrams:

- **Blue pipes** — front layer (closest to viewer/operator)
- **Brown pipes** — middle layer
- **Black/waste pipes** — rear layer (closest to panel)

Pipe crossings use the gap-break method (rear pipe broken at crossing) for pipes
of different system colors, and the bridge-arc method for same-color crossings.

Pipes enter and exit the panel zone at the left and right panel edges:
- **Left edge** (near wall side) — Blue IBC suction, Blue discharge
  riser to pinhole wall
- **Right edge** (far wall side) — Brown/Waste IBC connections,
  external drain routing

### 7.1 Corridor ↔ pinhole-wall ribbon (under the right walkway)

The four lines that connect the corridor equipment to the pinhole-wall skid —
P-02 → ACC-02 (recycle spray), the DV-02 waste → IBC-4, the filtered return
(SV-01 → DV-01), and the Blue supply trunk → TAP-01/spray bar — run together as a flat
**ribbon** in the otherwise-dead space **under the right-walkway grate**, in the
clear channel between the two walkway long beams (hugged to the outer/IBC edge,
clear of the print zone). The lanes ride **3.6mm below the grate underside**, just clear of it at the elbows' hubs, so
the whole over-tray run clears the spray-bar carriage beneath it, and the two
middle lanes alternate (Blue trunk / Brown sump) so the blue and brown lines never
cross, and the ribbon stays out of the congested tray↔IBC gap.

At the near cantilever arm each line **steps up over the steel** on real 45° elbows, inside the depth of the
grating, and passes just below the top of the deck. P-02's line and the Blue trunk stay level from there into the
corridor; SV-01's line and DV-02's waste step down again. All four turn into the corridor through the **open bay**:
the outer long beam is omitted between the two cantilever arms, so there is no beam to cross. A stainless
**cover plate** closes the opening in the grating over the crossing
([Walkway Report §4.1](walkway-report.md#41-the-cantilever-rectangle), walkway Sheet 9, Detail H).

**Fitting the step.** Each step is a 45° street elbow (Spears 427-005) glued straight into a 45° elbow (Spears
417-005). Both must be Spears: Charlotte's 45° elbow is longer and stands too high for the cover. The elbows lie on the
arm with the cover just above them, and the maker allows the hubs ±1/16in and the lengths ±1/32in, so fit them to the parts in hand:

1. Measure the hubs of all eleven 417-005 elbows and of ten 90° elbows from the box. Use the six smallest 45° elbows for the steps, and
   the two smallest 90° elbows for the last turns of P-02's line and the Blue trunk, which lie under the same cover.
2. A hub up to <!-- BEGIN fact:rwk_hub_free_mm -->27.9<!-- END fact:rwk_hub_free_mm -->mm needs no work. Sand a larger one flat on top, never more than
   <!-- BEGIN fact:rwk_hub_sand_mm -->1.5<!-- END fact:rwk_hub_sand_mm -->mm. That leaves <!-- BEGIN fact:rwk_hub_wall_mm -->2.4<!-- END fact:rwk_hub_wall_mm -->mm of wall, good for over
   five times the pumps' 45 psi cut-off, with the glued pipe inside it as well.
3. Trim each street elbow's plug a little at a time, starting at 2mm off. It is right (about 4mm off) when, pushed together dry, the
   lower pipe lies on its support bar while the upper elbow lies on the arm. Leave at least 17mm of plug.
4. Lay the cover on its rubber strips. A 0.3mm feeler gauge must pass over every elbow. Only then glue.

The ribbon lies on four welded steel cross-braces between the walkway bearers; the one nearest the arm is 1.8mm higher, so the lines fall a little toward the pinhole wall. Sand 0.7mm off the side of
the blue trunk's elbow where it turns down at the pinhole wall: it touches the walkway's end beam there. P-04's
sump pickup rises straight out of the sump well and turns flat into its lane. The full set of cross-sections — routing
envelope, clearances, and the open-bay corridor entry — is in
[Walkway Pipe Routing](walkway-routing-sections.md); routing is verified
collision-free by `src/models/check_interference.py` (the ribbon is a sanctioned
exception to the processing-tray exclusion zone — it runs above the tray rim, under
the grate).

---

## 8. Parts List

See the **[Master Shopping List, filtered to the water system](master-shopping-list.md?system=water)** for the full water BOM with suppliers, current prices, and click-to-sort/filter.

The panel-mounted equipment for both plumbing panels is part of the water system — see the filtered master BOM above (and the [Water System Report](water-system-report.md) §8). The panel ply/backing and mounting hardware are sourced there and in the IBC stacking frame line.

---

## 9. Maintenance

The serviceable parts are designed to be reached and replaced in place. The filter cartridges are
the consumable: F-03 (carbon) lasts ~40 prints, F-01 (sediment) ~50 and F-02 (KDF-55) ~60 (§2.1).
Every component that needs service lands on a threaded interface (§4.1), the Big Blue sumps hang
clear of the backing ply for cartridge changes (§6.1), and ACC-01 holds a 30 PSI pre-charge. The
inspection schedule and service procedures are in the
[Operating Manual — Maintenance](operating-manual.md#10-maintenance).

---

## 10. Source References

1. [Shurflo 2088-554-144 datasheet](https://www.shurflo.com/products/2088-series) — 12VDC diaphragm pump, 3.5 GPM open flow, 45 PSI shut-off,
   self-priming. 127mm × 216mm × 114mm body dimensions, 1/2"-14 NPSM ports.
2. [Pentek Big Blue 4.5"×20" housing specifications](https://www.pentair.com/en-us/water-treatment-components/filter-housings/big_blue_heavy_duty_series.html) — 1" NPT inlet/outlet,
   184mm OD, ~594mm total height, polypropylene head.
3. [SeaFlo accumulator specifications](https://www.seaflo.com/products/accumulator-tank) — 0.75L capacity, 125 PSI max, 1/2" NPT
   port, 127mm OD × 200mm length.
4. [Purcooflow WHF2045B302](https://www.purcooflow.com/products/whf2045b302-3-stage-kdf-heavy-metal-water-filter) — 3-stage whole-house filter, 4.5"×20" Big Blue
   cartridges, 1" NPT inlet/outlet, integrated mounting bracket.
5. [Water System Report](water-system-report.md) — Flow circuits, chemistry, and waste
   handling.
6. [Equipment Layout Report](equipment-layout-report.md) — Component positions,
   IBC corridor dimensions, line-of-sight clearance.
7. [IBC Stacking Report](ibc-stacking-report.md) — IBC arrangement, stacking
   frame, external bulkhead ports, internal pipe routing.
8. [Processing Tray & Spray Bar Report](processing-tray-and-spray-bar.md) —
   Tray sump, P-04 suction pickup, spray bar connection to BV-06.
9. [Walkway Pipe Routing](walkway-routing-sections.md) — Cross-sections of the
   corridor↔pinhole-wall ribbon under the right walkway: routing envelope,
   clearances, the open-bay corridor entry, and the spray-carriage clearance (§7.1).

---

## Appendix A. Fabrication Drawings

Shop drawings for the pump-run support boards (§4.3). The panels, pumps, filters and valves are placed per the elevations in §2.

| Sheet | Part | What it gives the shop |
|-------|------|------------------------|
| Support 1 | Pump-run support boards (far-lower / far-upper / near-lower / near-upper) | Board elevations: 18mm ply board sizes, routed windows, L-bracket positions, every P-clip on its pipe, and the S-05 / S-03 switch-box positions on the near-upper board |
| Support 2 | L-bracket mount, P-clip and clip blocks | Plan section of the L-bracket flush mount, the P-clip detail, how a clip's block is held on ply and on the container wall, and the fabrication schedule (boards, L-brackets, P-clips, screws) |
| Support 3 | P-clip setting-out | Every P-clip screw hole and clip-block screw on each board, ordinate-dimensioned from the board's bottom-left corner |
| Support 4 | Pinhole wall backings | The two plywood backings, every hole in a table with its drill, place and use |
| Support 5 | Corridor boards, spines and blocks | Rear board, pump-mount shirt, the two spines, mouth board, cleats, spacer and clip blocks, valve blocks and the ACC-02 cradle |

![TBS-001 — Pump-Run Support Detail — Sheet 1: Board Elevations (far-lower / far-upper / near-lower / near-upper)](assets/support-detail-sheet1.png)

![TBS-001 — Pump-Run Support Detail — Sheet 2: L-bracket flush-mount section, P-clip detail, and fabrication schedule](assets/support-detail-sheet2.png)

![TBS-001 — Pump-Run Support Detail — Sheet 3: P-clip setting-out — every screw hole ordinate-dimensioned from each board's datum corner](assets/support-detail-sheet3.png)

![TBS-001 — Pump-Run Support Detail — Sheet 4: Pinhole Wall Backings (fabrication)](assets/support-detail-sheet4.png)

![TBS-001 — Pump-Run Support Detail — Sheet 5: Corridor Boards, Spines and Blocks (fabrication)](assets/support-detail-sheet5.png)
