<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Cost Savings Analysis Report

## 1. Purpose & Scope

A companion to the [Weight Distribution Report](weight-distribution-report.md): where the
weight study asks *where is the mass and where can it be cut*, this asks **where is the
cost and where can it be saved**. It breaks the build down by system, separates one-time
capital from recurring/consumable spend, and ranks the realistic savings levers.

All figures are the **mid-column** estimates from the
[Cost Breakdown](project-cost-breakdown.md) (the itemized source of truth); the build
mid-total is **~<!-- BEGIN costing:ca-mid-total -->$33,349<!-- END costing:ca-mid-total -->**.

---

## 2. Method — Capital vs Recurring

Just as the weight study set aside the fixed container shell to find the *addressable*
design, a cost study has to separate the one-time **capital build** from spend that
recurs or is consumed — savings strategy is different for each.

<!-- BEGIN costing:ca-buckets -->
| Bucket | Mid | What it is |
|---|--:|---|
| **Capital build** (one-time hardware) | **$30,639** | The systems you build once — this is where build-savings live |
| Consumable (per 50-print batch) | $1,660 | Cyanotype chemistry + substrate (Standard ½-Ware) — recurs every batch |
| Recurring (per deployment) | $750 | Commercial-hire transport |
| Soft / regulatory | $300 | Licenses & permits |
<!-- END costing:ca-buckets -->

Build-savings work on the **<!-- BEGIN costing:ca-capital -->$30,639<!-- END costing:ca-capital --> capital**. The <!-- BEGIN costing:ca-consumable -->$1,660<!-- END costing:ca-consumable --> consumable is attacked
separately (bulk chemistry, cheaper substrate) because it repeats every batch and
quickly dominates lifetime cost.

---

## 3. Where the Cost Is

Capital systems ranked by mid cost:

<!-- BEGIN costing:ca-ranking -->
| System | Mid | % of capital | Notes |
|---|--:|--:|---|
| **Processing water system** | $8,116 | 26% | Tray (304 SS) + IBC frame dominate |
| **Film-plane mechanism** | $4,159 | 14% | Carriages, Option-A 304 cross-slides, muslin spring clips, wall-seat saddles |
| **Light lock** | $3,803 | 12% | Plastic-skin custom fabrication |
| **Power & electrical** | $3,597 | 12% | Battery + solar + distribution + protection |
| **Container + delivery** | $3,300 | 11% | Grade-dependent (CW vs WWT) |
| **Perimeter walkway** | $2,722 | 9% | GRP grating + steel cantilevers |
| **Swing pivot** | $1,796 | 6% | Pivot post + bearings + cage + fixed RHS door frame |
| **Hinged panel structure** | $1,282 | 4% | Stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay |
| **Ventilation & cooling** | $1,032 | 3% | Fans + cooler + inverter + baffle-duct fab + canopy |
| **Interior conversion** | $505 | 2% | Insulation, sealing, safelight |
| **Chemistry prep shelf** | $275 | 0.9% | Fold-down UV-white ply board + hinge/stays + tap extension |
| **Optics — pinhole** | $52 | 0.2% | Trivial (it is a pinhole) |
<!-- END costing:ca-ranking -->

The **water system is <!-- BEGIN costing:ca-water-pct -->26<!-- END costing:ca-water-pct -->% of the capital build** and the **304 SS processing tray is its
single biggest line** (<!-- BEGIN costing:tray-low -->$1,473<!-- END costing:tray-low -->–<!-- BEGIN costing:tray-high -->$2,121<!-- END costing:tray-high -->) — the same item that topped the weight study.

---

## 4. Savings Opportunities

Ranked by dollar potential and ease.

| # | Lever | System | Saves | Ease / risk | Status |
|---|---|---|--:|---|---|
| 1 | **Container grade CW → WWT** (wind-water-tight used vs cargo-worthy — fine for a stationary darkroom) | Container | ~<!-- BEGIN costing:ca-lever-container -->$1,350<!-- END costing:ca-lever-container --> | Easy, low risk | Available |
| 2 | **Solar 3 → 2 panels** (if the power budget allows) | Power | ~<!-- BEGIN costing:ca-lever-solar -->$133<!-- END costing:ca-lever-solar --> | Easy | Available |
| 3 | **Valves / fittings value-engineering** | Water | ~<!-- BEGIN costing:ca-lever-valves-low -->$100<!-- END costing:ca-lever-valves-low -->–<!-- BEGIN costing:ca-lever-valves-high -->$200<!-- END costing:ca-lever-valves-high --> | Medium | Available |
| 4 | **Processing tray: 304 SS → poly** | Water | ~<!-- BEGIN costing:ca-lever-tray-low -->$600<!-- END costing:ca-lever-tray-low -->–<!-- BEGIN costing:ca-lever-tray-high -->$1,000<!-- END costing:ca-lever-tray-high --> | Medium | **Not taken** — 304 SS is kept (§5) |

Levers 1 and 2 together save **~<!-- BEGIN costing:ca-savings-low -->$1,500<!-- END costing:ca-savings-low -->** off the <!-- BEGIN costing:ca-capital -->$30,639<!-- END costing:ca-capital --> capital build (**~<!-- BEGIN costing:ca-savings-pct-low -->5<!-- END costing:ca-savings-pct-low -->%**), plus ~<!-- BEGIN costing:ca-lever-valves-low -->$100<!-- END costing:ca-lever-valves-low -->–<!-- BEGIN costing:ca-lever-valves-high -->$200<!-- END costing:ca-lever-valves-high --> from lever 3.
The battery is not a lever: the standard is already one 100 Ah pack, which suffices because a deployment
is limited by clean water, not power ([Electrical Report §3](electrical-report.md)); a second pack is a +<!-- BEGIN costing:ca-lever-battery -->$375<!-- END costing:ca-lever-battery --> upgrade.

The container, solar and roll-up figures are computed in `costing.py` from the cost model, so they
follow any price change. The tray saving is an estimate band for an option that will not be built.

---

## 5. The Cost–Weight Tension

Cost and weight do not always move together:

- **Walkway grating.** The walkway uses molded GRP grating, <!-- BEGIN costing:ca-grp-low -->$835<!-- END costing:ca-grp-low -->–<!-- BEGIN costing:ca-grp-high -->$1,060<!-- END costing:ca-grp-high -->
  (American Grating list price, with the firm McNichols quote as the fallback). It is chosen for its low
  weight and its immunity to corrosion in the chemistry zone ([Walkway Report](walkway-report.md)).
- **Processing tray.** Poly would cut both cost and weight, but over the 4.5 m span it needs a support
  frame that erodes the saving, plus poly-weld fabrication. 304 SS is self-supporting and durable, so it
  is kept.

---

## 6. What Is Effectively Fixed

- **Container shell** — already the cheapest large steel box; only the *grade* is a lever (#1).
- **Light lock** — the custom build is the only option that fits the swinging panel
  ([Light Trap Selection](light-trap-selection.md)); <!-- BEGIN costing:ca-lightlock-mid -->$3,803<!-- END costing:ca-lightlock-mid --> mid.
- **Swing pivot, ventilation, optics** — small absolute spend; diminishing returns.
- **IBC frame, pumps, filters** — load-bearing or commodity; little to cut safely.

---

## 7. Source References

1. [Cost Breakdown](project-cost-breakdown.md) — itemized build cost, three scenarios, all sources cited (the figures this report summarizes).
2. [Weight Distribution Report](weight-distribution-report.md) — the companion mass study; the tray is the shared top lever.
3. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — the manual tilt/swing film-plane mechanism (§3 system ranking).
6. [Walkway Report](walkway-report.md) — the molded GRP grating (§5).
7. [Light Trap Selection](light-trap-selection.md) — the light-lock options (§6).
4. [Water System Report](water-system-report.md) — processing tray (304 SS) (§4, §5).
5. [Electrical Report](electrical-report.md) — power-system sizing (the battery note and lever 2).
