<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Daily Consumption Report

## 1. Purpose & Scope

What a day of printing consumes, and what that sets for a deployment: **power** and **water**.
The [Electrical Report §3.1](electrical-report.md) budgets energy **per print session**; this report rolls
that up into **one full day of daylight operation** — multiple prints, the cooling/ventilation load and
the print-wash pumping — and checks it month by month against the battery and the solar recharge (§7).
It then sets power against the **clean-water and waste limits** that actually bound a deployment (§8).
The **Brown/Waste tote dump** is a per-resupply servicing event, not a daily one (§6).

---

## 2. The Operating Day

A pinhole exposes one print at a time, so prints are **sequential**: load →
expose → develop & wash → cleanup, then the next. One cycle is ~182 min (~3 h), of which
the **exposure is 37.5 min**. A realistic daylight field day is therefore **~3 prints**
(≈ 9 h of cycles + setup/teardown); 4 is achievable when pushing, 2 on a short/poor-light
day. The fans run whenever someone is inside or chemistry is handled, and stop for the
exposure; the evaporative cooler runs alongside them only in a month that needs cooling
(§7). Both follow the duty table in [Ventilation Report §7](ventilation-report.md).

> **The film plane is positioned manually** (hand-slid corners — no powered actuation load).
> Per-**session** energy (one print cycle incl. the morning pre-cooling) is ~**<!-- BEGIN energy:wh-session -->615<!-- END energy:wh-session --> Wh** in a
> cooling month. The fans are 12V DC (Orion OD172SAP-12HHB, <!-- BEGIN energy:fan-w -->57.9<!-- END energy:fan-w --> W each on the 12 V bus, through their converters, no speed control); the cooler
> runs through the AC inverter (~<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus --> W on the 12 V bus).

---

## 3. Per-Print Energy (from the session budget)

Shown for a cooling month; in a month with no cooling the cooler rows drop out (§7).

| Phase / load | W | Min | Wh |
|---|--:|--:|--:|
| Dark adaptation (fans + cooler + safelight) | <!-- BEGIN energy:phase1-w -->248<!-- END energy:phase1-w --> | 20 | <!-- BEGIN energy:phase1-wh -->83<!-- END energy:phase1-wh --> |
| Load image plane (fans + cooler + safelight) | <!-- BEGIN energy:phase2-w -->248<!-- END energy:phase2-w --> | 45 | <!-- BEGIN energy:phase2-wh -->186<!-- END energy:phase2-wh --> |
| **Exposure** (fans and cooler off) | <!-- BEGIN energy:phase3-w -->0<!-- END energy:phase3-w --> | 37.5 | <!-- BEGIN energy:phase3-wh -->0<!-- END energy:phase3-wh --> |
| Development & **wash** (fans + cooler + white light) | <!-- BEGIN energy:phase4-w -->300<!-- END energy:phase4-w --> | 20 | <!-- BEGIN energy:phase4-wh -->100<!-- END energy:phase4-wh --> |
| Cleanup / post-session flush (fans + white light) | <!-- BEGIN energy:phase5-w -->207<!-- END energy:phase5-w --> | 30 | <!-- BEGIN energy:phase5-wh -->103<!-- END energy:phase5-wh --> |
| Wash pump P-01 (Blue, 2 washes) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | <!-- BEGIN energy:p01-min -->12<!-- END energy:p01-min --> | <!-- BEGIN energy:pump-p01-wh -->12.6<!-- END energy:pump-p01-wh --> |
| Wash pump P-02 (Brown recycled) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | <!-- BEGIN energy:p02-min -->6<!-- END energy:p02-min --> | <!-- BEGIN energy:pump-p02-wh -->6.3<!-- END energy:pump-p02-wh --> |
| Tray-drain pump P-04 (continuous drain across the wash) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | <!-- BEGIN energy:p04-min -->19<!-- END energy:p04-min --> | <!-- BEGIN energy:pump-p04-wh -->19.4<!-- END energy:pump-p04-wh --> |
| **Per print, cooling month** | | | **~<!-- BEGIN energy:per-print-wh -->510<!-- END energy:per-print-wh -->** *(excl. the morning pre-cooling)* |
| **Per print, no cooling** | | | **~<!-- BEGIN energy:per-print-wh-cool -->378<!-- END energy:per-print-wh-cool -->** |

**Climate control** — the fans + evaporative cooler, <!-- BEGIN energy:climate-w -->209<!-- END energy:climate-w --> W together — is the largest
load whenever it runs; the cooler alone is ~<!-- BEGIN fact:evap_cooler_w_bus -->93<!-- END fact:evap_cooler_w_bus --> W of it, so a month without cooling
drops the per-print energy by about a quarter.

---

## 4. Daily Roll-Up — Representative 3-Print Day (cooling month)

| Item | Wh |
|---|--:|
| Morning pre-cooling (once: fans + cooler, 30 min) | <!-- BEGIN energy:warmup-wh -->104<!-- END energy:warmup-wh --> |
| 3 prints × <!-- BEGIN energy:per-print-wh -->510<!-- END energy:per-print-wh --> Wh (cycle + wash/drain pumps) | <!-- BEGIN energy:prints-wh-3 -->1,530<!-- END energy:prints-wh-3 --> |
| **Daily total (3 prints)** | **~<!-- BEGIN energy:daily-wh-3 -->1,635<!-- END energy:daily-wh-3 --> Wh** |

| Day | Prints | Daily Wh |
|---|--:|--:|
| Short / poor light | 2 | ~<!-- BEGIN energy:daily-wh-2 -->1,125<!-- END energy:daily-wh-2 --> |
| **Representative** | **3** | **~<!-- BEGIN energy:daily-wh-3 -->1,635<!-- END energy:daily-wh-3 -->** |
| Pushed | 4 | ~<!-- BEGIN energy:daily-wh-4 -->2,145<!-- END energy:daily-wh-4 --> |

In a month with no cooling a 3-print day is ~<!-- BEGIN energy:daily-wh-3-cool -->1,193<!-- END energy:daily-wh-3-cool --> Wh.

---

## 5. Print-Washing Load (called out)

Each print is washed by **P-01 (Blue fresh, <!-- BEGIN energy:p01-min -->12<!-- END energy:p01-min --> min)** + **P-02 (Brown recycled, <!-- BEGIN energy:p02-min -->6<!-- END energy:p02-min --> min)**:
<!-- BEGIN fact:tray_flood_gal -->15<!-- END fact:tray_flood_gal --> gal a wash at the <!-- BEGIN fact:spray_flow_gpm -->2.46<!-- END fact:spray_flow_gpm --> GPM the spray bar passes ([Processing Tray & Spray Bar §4.1](processing-tray-and-spray-bar.md#41-flow-analysis)). That is <!-- BEGIN energy:supply-min -->18<!-- END energy:supply-min --> min of pumping at <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> W = **<!-- BEGIN energy:wash-wh-print -->18.9<!-- END energy:wash-wh-print --> Wh of wash pumping per print** (P-04 adds <!-- BEGIN energy:pump-p04-wh -->19.4<!-- END energy:pump-p04-wh --> Wh of
tray-sump drain, running across the wash). Over a 3-print day that is **~<!-- BEGIN energy:wash-wh-3 -->57<!-- END energy:wash-wh-3 --> Wh of wash pumping** plus the white
light during the wash/develop phase. All pumping together is a **small fraction (~<!-- BEGIN energy:pump-pct-day -->7<!-- END energy:pump-pct-day -->%)** of the daily
energy — climate control is the real consumer.

---

## 6. Resupply Brown & Waste Pump-Out (per dump run — not daily)

The Brown (IBC-3) and Waste (IBC-4) totes are evacuated to the sealed end-wall ports —
**Brown → X3 via P-05**, **Waste → X4 via P-03** ([Plumbing
Report §5.3](plumbing-report.md), [Water System Report §7](water-system-report.md))
— only at a **resupply / dump run**, when the clean-water supply is replenished. That
service interval is set by the Blue water (~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints ≈ 5 days at 3/day, §8.2), so the
totes are emptied roughly **every ~5 days, not every evening** — the camera can sit on
site for several days between dump runs.

X3 and X4 sit above the bottom-tier totes, so each tote is **pumped out entirely** — nothing
drains by gravity, by design ([Water System Report §7](water-system-report.md)). Over a resupply run each collection tote holds ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L:

| Pump | Tank | Volume pumped | Min @ <!-- BEGIN energy:pump-out-gpm -->2.5<!-- END energy:pump-out-gpm --> GPM | Wh @ <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> W |
|---|---|--:|--:|--:|
| P-05 | Brown IBC-3 → X3 | ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L | ~<!-- BEGIN energy:drain-min-tote -->65<!-- END energy:drain-min-tote --> | ~<!-- BEGIN energy:drain-pump-wh-tote -->67<!-- END energy:drain-pump-wh-tote --> |
| P-03 | Waste IBC-4 → X4 | ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L | ~<!-- BEGIN energy:drain-min-tote -->65<!-- END energy:drain-min-tote --> | ~<!-- BEGIN energy:drain-pump-wh-tote -->67<!-- END energy:drain-pump-wh-tote --> |
| | + white light while setting the valves inside (~10 min) | | | ~<!-- BEGIN energy:drain-light-wh -->15<!-- END energy:drain-light-wh --> |
| **Per-dump-run drain total** | | | | **~<!-- BEGIN energy:drain-wh -->149<!-- END energy:drain-wh --> Wh** |

The rate is what the pump moves against 10 PSI ([data sheet](https://www.pumpagents.com/pdf/ShurfloPumps/2088-554-144.pdf)), an allowance for the lift, the hose and the fittings.

The pump-out energy is **small — ~<!-- BEGIN energy:drain-wh -->149<!-- END energy:drain-wh --> Wh per dump run**, about <!-- BEGIN energy:drain-pct-day -->9<!-- END energy:drain-pct-day -->% of a single
operating day's ~<!-- BEGIN energy:daily-wh-3 -->1,635<!-- END energy:daily-wh-3 --> Wh, and incurred once per resupply, not daily. The ceiling is two
full <!-- BEGIN energy:drain-full-l -->1,000<!-- END energy:drain-full-l --> L totes: ~<!-- BEGIN energy:drain-full-min -->104<!-- END energy:drain-full-min --> min each, ~<!-- BEGIN energy:drain-full-wh -->215<!-- END energy:drain-full-wh --> Wh for both. Brown is normally
*recycled* through the filter for the first wash; this line covers draining it off.

---

## 7. Solar Balance by Month

The day's draw changes with the season because the cooler only runs in a month that needs it, and solar
changes with the sun. The cooler runs in any month whose average high is above <!-- BEGIN energy:cooler-on-c -->22<!-- END energy:cooler-on-c -->°C: with the shade
canopy the container sits a few degrees above ambient, and work needs it below 30°C
([Ventilation Report §2–3](ventilation-report.md)). Below that the fans alone ventilate.

<!-- BEGIN energy-table:monthly -->
| Month | Avg high | Cooler | Solar (Wh/day) | Draw 2 / 3 / 4 prints | Net 2 / 3 / 4 prints |
|---|--:|:-:|--:|--:|--:|
| Jan | 21.7°C | off | 2,419 | 815 / 1,193 / 1,571 | +1,604 / +1,226 / +847 |
| Feb | 23.3°C | on | 2,592 | 1,125 / 1,635 / 2,145 | +1,468 / +958 / +447 |
| Mar | 26.7°C | on | 3,062 | 1,125 / 1,635 / 2,145 | +1,937 / +1,427 / +917 |
| Apr | 31.1°C | on | 3,284 | 1,125 / 1,635 / 2,145 | +2,159 / +1,649 / +1,139 |
| May | 35.6°C | on | 3,383 | 1,125 / 1,635 / 2,145 | +2,258 / +1,748 / +1,238 |
| Jun | 40.0°C | on | 3,392 | 1,125 / 1,635 / 2,145 | +2,268 / +1,758 / +1,248 |
| Jul | 42.2°C | on | 3,170 | 1,125 / 1,635 / 2,145 | +2,045 / +1,535 / +1,025 |
| Aug | 41.7°C | on | 3,237 | 1,125 / 1,635 / 2,145 | +2,112 / +1,602 / +1,092 |
| Sep | 38.9°C | on | 3,183 | 1,125 / 1,635 / 2,145 | +2,059 / +1,549 / +1,039 |
| Oct | 32.8°C | on | 3,111 | 1,125 / 1,635 / 2,145 | +1,986 / +1,476 / +966 |
| Nov | 25.6°C | on | 2,491 | 1,125 / 1,635 / 2,145 | +1,367 / +856 / +346 |
| Dec | 20.6°C | off | 2,258 | 815 / 1,193 / 1,571 | +1,444 / +1,065 / +687 |
<!-- END energy-table:monthly -->

Average highs are the Palm Springs 1991–2020 normals. Solar is NLR PVWatts for this array —
600 W, fixed 30° tilt facing south, 14% system losses (heat, dust, wiring, mismatch) on NSRDB typical-year
weather — spread across the months by the sun on the panels.

**Conclusions:**
- **Every month is solar-positive, even at 4 prints a day.** The tightest month is <!-- BEGIN energy:worst-month-3 -->Nov<!-- END energy:worst-month-3 -->: cooling
  still runs while the days shorten, leaving +<!-- BEGIN energy:worst-net-3 -->856<!-- END energy:worst-net-3 --> Wh/day at 3 prints and +<!-- BEGIN energy:worst-net-4 -->346<!-- END energy:worst-net-4 --> Wh/day at 4.
  December and January are cooler-off months, so their lower sun is more than offset by the lighter load.
- **Battery alone:** the standard 1 pack (<!-- BEGIN energy:battery-wh-1pack -->1,200<!-- END energy:battery-wh-1pack --> Wh) carries ~<!-- BEGIN energy:sessions-1pack -->2.0<!-- END energy:sessions-1pack --> sessions on a fully
  overcast day; 2 packs (<!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh) carry a full 3- or 4-print day (§8).
- **Climate control is the biggest lever** on daily energy: a cooling month's 3-print day is
  ~<!-- BEGIN energy:daily-wh-3 -->1,635<!-- END energy:daily-wh-3 --> Wh against ~<!-- BEGIN energy:daily-wh-3-cool -->1,193<!-- END energy:daily-wh-3-cool --> Wh without the cooler.

---

## 8. Disconnected Endurance — How Long Off-Grid?

The question: with **no AC charge** (a remote deployment running on solar top-up + the
battery alone), how long can the system operate — and does adding the **second battery
pack** extend it? Two limits compete: **power** and **clean water**.

### 8.1 Power is not the limit (with sun)

Every month makes more than a 3-print day draws — at least +<!-- BEGIN energy:worst-net-3 -->856<!-- END energy:worst-net-3 --> Wh/day (§7) — so with sun the battery does
not run down over a deployment. The battery runs out *cloudy* days, and the pack count sets that reserve:

| Battery | Usable | No-sun reserve (at ~<!-- BEGIN energy:daily-wh-3 -->1,635<!-- END energy:daily-wh-3 --> Wh/day) | With sun, 3 prints/day |
|---|--:|--:|---|
| **1 pack** (1×100 Ah) | <!-- BEGIN energy:battery-wh-1pack -->1,200<!-- END energy:battery-wh-1pack --> Wh | ~<!-- BEGIN energy:reserve-1pack-day -->0.7<!-- END energy:reserve-1pack-day --> day | Indefinite (solar-positive) |
| **2 packs** (2×100 Ah) | <!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh | ~<!-- BEGIN energy:reserve-2pack-day -->1.5<!-- END energy:reserve-2pack-day --> days | Indefinite (solar-positive) |

So the **second pack does not lengthen the deployment** — it buys a **cloudy-day buffer**: about
a day and a half without sun instead of two thirds of a day. On solar, one pack sustains even a 4-print day.

### 8.2 Clean water *is* the limit

Power being effectively unlimited on sun, the binding constraint is the **fresh (Blue)
water supply**. Each print consumes **~<!-- BEGIN fact:blue_per_print_gal -->30<!-- END fact:blue_per_print_gal --> gal (<!-- BEGIN fact:blue_per_print_l -->114<!-- END fact:blue_per_print_l --> L) of net Blue water** even with Brown
recycling ([Water System Report §3–4](water-system-report.md)), so:

| Constraint | Capacity | Per print | Endurance |
|---|--:|--:|---|
| **Clean water (Blue, in)** | <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l --> L (<!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal) | <!-- BEGIN fact:blue_per_print_l -->114<!-- END fact:blue_per_print_l --> L (<!-- BEGIN fact:blue_per_print_gal -->30<!-- END fact:blue_per_print_gal --> gal) | **~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints ≈ 5 days** @ 3/day |
| Power, 2 packs + sun | — | ~<!-- BEGIN energy:per-print-wh -->510<!-- END energy:per-print-wh --> Wh | Indefinite |
| Power, 2 packs, no sun | <!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh | ~<!-- BEGIN energy:per-print-wh -->510<!-- END energy:per-print-wh --> Wh | ~<!-- BEGIN energy:reserve-2pack-day -->1.5<!-- END energy:reserve-2pack-day --> days at 3/day |

A disconnected deployment therefore runs **~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints (≈ 5 days at 3/day)** before it needs
a **resupply run** — which is fundamentally a *water* event (refill Blue), not a charging
event.

### 8.3 The waste side is a second limit

The endurance is bounded on **both ends of the water loop**. The **Waste tote (IBC-4) collects
~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L per resupply run** — a parallel out-flow limit. In fully self-contained field use (no
sewer; waste pumped out to a hauler), it can fill before the Blue totes empty, so a resupply run
**empties Waste as well as refilling Blue**. If waste cannot be disposed at
all, that — not power or fresh water — becomes the hard stop.

### 8.4 Verdict

- **The deployment length is set by clean water (~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints / ≈ 5 days), not power.**
- **One vs two battery packs does not change that** — both run indefinitely on sun, every month. The
  second pack doubles the cloudy-weather reserve (~<!-- BEGIN energy:reserve-2pack-day -->1.5<!-- END energy:reserve-2pack-day --> days vs ~<!-- BEGIN energy:reserve-1pack-day -->0.7<!-- END energy:reserve-1pack-day -->): a resilience
  upgrade, not an endurance one.

---

## 9. Source References

1. [Electrical Report §3](electrical-report.md) — power budget and the per-session itemized energy.
2. [Water System Report §3, §6–7](water-system-report.md) — wash cycles, the flow-through wash, and the Brown/Waste drain-out ports.
3. [Plumbing Report §5.3](plumbing-report.md) — P-03 (Waste evac) and P-05 (Brown drain); the ports sit above the totes, so both are pumped out entirely.
4. [Cost Analysis](cost-analysis-report.md) — the capital build cost and savings levers.
5. [Palm Springs, CA climate normals 1991–2020](https://usclimatedata.com/climate.php?location=USCA0828) — monthly average high temperatures (the cooler-month rule, §7).
6. [Ventilation Report §2–3, §7](ventilation-report.md) — the shade + cooler interior temperatures and the fan/cooler duty per phase.
7. National Laboratory of the Rockies (NLR) [PVWatts v8](https://developer.nlr.gov/api/pvwatts/v8.json?api_key=DEMO_KEY&lat=33.83&lon=-116.55&system_capacity=0.6&azimuth=180&tilt=30&array_type=0&module_type=0&losses=14) — annual yield of the 600 W array (30° tilt, south, 14% losses) on NSRDB PSM V3 typical-year weather for Palm Springs, and its monthly sun on the panels.
