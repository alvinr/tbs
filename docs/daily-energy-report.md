<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Daily Electrical Consumption Report

## 1. Purpose & Scope

The [Electrical Report §3.1](electrical-report.md) budgets energy **per print session**.
This report rolls that up into **one full day of daylight operation** — multiple prints,
the continuous cooling/ventilation load, and the print-wash pumping — and checks it
against the battery and the solar recharge. The **Brown/Waste tote dump** is handled
separately (§6): it is a per-resupply servicing event, *not* a daily one.

---

## 2. The Operating Day

A pinhole exposure uses one film plane at a time, so prints are **sequential**: load →
expose → develop & wash → cleanup, then the next. One cycle is ~182 min (~3 h), of which
the **exposure is 37.5 min**. A realistic daylight field day is therefore **~3 prints**
(≈ 9 h of cycles + setup/teardown); 4 is achievable when pushing, 2 on a short/poor-light
day. The container is cooled **once** in the morning and the fans + evaporative cooler
then run **continuously** through the operating day.

> **The film plane is positioned manually** (hand-slid corners — no powered actuation load).
> Per-**session** energy (one print cycle incl. the morning cooling warmup) is ~**<!-- BEGIN energy:wh-session -->842<!-- END energy:wh-session --> Wh**; the cooler runs through
> the AC inverter (~<!-- BEGIN fact:evap_cooler_w_bus -->97<!-- END fact:evap_cooler_w_bus --> W on the 12 V bus).

---

## 3. Per-Print Energy (from the session budget)

| Phase / load | W | Min | Wh |
|---|--:|--:|--:|
| Dark adaptation (fans + cooler + safelight) | <!-- BEGIN energy:phase1-w -->256<!-- END energy:phase1-w --> | 20 | <!-- BEGIN energy:phase1-wh -->85<!-- END energy:phase1-wh --> |
| Load image plane (fans + cooler + safelight) | <!-- BEGIN energy:phase2-w -->256<!-- END energy:phase2-w --> | 45 | <!-- BEGIN energy:phase2-wh -->192<!-- END energy:phase2-wh --> |
| **Exposure** (fans + cooler) | <!-- BEGIN energy:phase3-w -->217<!-- END energy:phase3-w --> | 37.5 | <!-- BEGIN energy:phase3-wh -->136<!-- END energy:phase3-wh --> |
| Development & **wash** (fans + cooler + white light) | <!-- BEGIN energy:phase4-w -->323<!-- END energy:phase4-w --> | 20 | <!-- BEGIN energy:phase4-wh -->108<!-- END energy:phase4-wh --> |
| Cleanup (fans + cooler + white light) | <!-- BEGIN energy:phase5-w -->323<!-- END energy:phase5-w --> | 30 | <!-- BEGIN energy:phase5-wh -->162<!-- END energy:phase5-wh --> |
| Wash pump P-01 (Blue, 3× fills) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | 15 | <!-- BEGIN energy:pump-p01-wh -->15.5<!-- END energy:pump-p01-wh --> |
| Wash pump P-02 (Brown recycled) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | 10 | <!-- BEGIN energy:pump-p02-wh -->10.3<!-- END energy:pump-p02-wh --> |
| Tray-drain pump P-04 (continuous drain across the wash) | <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> | 25 | <!-- BEGIN energy:pump-p04-wh -->25.8<!-- END energy:pump-p04-wh --> |
| **Per print (manual)** | | | **~<!-- BEGIN energy:per-print-wh -->734<!-- END energy:per-print-wh -->** *(excl. one-time morning warmup)* |

The **continuous fans + evaporative cooler (<!-- BEGIN energy:phase3-w -->217<!-- END energy:phase3-w --> W)** dominate — they are on the whole
cycle, so most of the energy is *climate control*, not imaging or pumping. The cooler
runs through the 12V→120V inverter (~<!-- BEGIN fact:evap_cooler_w_bus -->97<!-- END fact:evap_cooler_w_bus --> W on the bus).

---

## 4. Daily Roll-Up — Representative 3-Print Day

| Item | Wh |
|---|--:|
| Morning cooling warmup (once: fans + cooler, 30 min) | <!-- BEGIN energy:warmup-wh -->108<!-- END energy:warmup-wh --> |
| 3 prints × <!-- BEGIN energy:per-print-wh -->734<!-- END energy:per-print-wh --> Wh (cycle + wash/drain pumps) | <!-- BEGIN energy:prints-wh-3 -->2,201<!-- END energy:prints-wh-3 --> |
| **Daily total (3 prints)** | **~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 --> Wh** |

| Day | Prints | Daily Wh |
|---|--:|--:|
| Short / poor light | 2 | ~<!-- BEGIN energy:daily-wh-2 -->1,576<!-- END energy:daily-wh-2 --> |
| **Representative** | **3** | **~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 -->** |
| Pushed | 4 | ~<!-- BEGIN energy:daily-wh-4 -->3,044<!-- END energy:daily-wh-4 --> |

---

## 5. Print-Washing Load (called out)

Each print is washed by **P-01 (Blue fresh, 15 min)** + **P-02 (Brown recycled, 10 min)**
— 25 min of pumping at <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> W = **<!-- BEGIN energy:wash-wh-print -->25.8<!-- END energy:wash-wh-print --> Wh of wash pumping per print** (P-04 adds <!-- BEGIN energy:pump-p04-wh -->25.8<!-- END energy:pump-p04-wh --> Wh of
tray-sump drain, running across the wash). Over a 3-print day that is **~<!-- BEGIN energy:wash-wh-3 -->78<!-- END energy:wash-wh-3 --> Wh of wash pumping** plus the white
light during the wash/develop phase. All pumping together is a **small fraction (~<!-- BEGIN energy:pump-pct-day -->7<!-- END energy:pump-pct-day -->%)** of the daily
energy — the cooling load is the real consumer.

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
drains by gravity. Over a resupply run each collection tote holds ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L:

| Pump | Tank | Volume pumped | Min @ 3.5 GPM | Wh @ <!-- BEGIN energy:pump-w -->62<!-- END energy:pump-w --> W |
|---|---|--:|--:|--:|
| P-05 | Brown IBC-3 → X3 | ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L | ~<!-- BEGIN energy:drain-min-tote -->47<!-- END energy:drain-min-tote --> | ~<!-- BEGIN energy:drain-pump-wh-tote -->49<!-- END energy:drain-pump-wh-tote --> |
| P-03 | Waste IBC-4 → X4 | ~<!-- BEGIN energy:drain-l-tote -->622<!-- END energy:drain-l-tote --> L | ~<!-- BEGIN energy:drain-min-tote -->47<!-- END energy:drain-min-tote --> | ~<!-- BEGIN energy:drain-pump-wh-tote -->49<!-- END energy:drain-pump-wh-tote --> |
| | + white light while setting the valves inside (~10 min) | | | ~<!-- BEGIN energy:drain-light-wh -->18<!-- END energy:drain-light-wh --> |
| **Per-dump-run drain total** | | | | **~<!-- BEGIN energy:drain-wh -->115<!-- END energy:drain-wh --> Wh** |

The pump-out energy is **small — ~<!-- BEGIN energy:drain-wh -->115<!-- END energy:drain-wh --> Wh per dump run**, about <!-- BEGIN energy:drain-pct-day -->5<!-- END energy:drain-pct-day -->% of a single
operating day's ~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 --> Wh, and incurred once per resupply, not daily. The ceiling is two
full <!-- BEGIN energy:drain-full-l -->1,000<!-- END energy:drain-full-l --> L totes: ~<!-- BEGIN energy:drain-full-min -->76<!-- END energy:drain-full-min --> min each, ~<!-- BEGIN energy:drain-full-wh -->157<!-- END energy:drain-full-wh --> Wh for both. Brown is normally
*recycled* through the filter for the first wash; this line covers draining it off.

---

## 7. Solar Balance & Battery Autonomy

| | Value |
|---|--:|
| Solar generation, annual-average day (600 W array, PVWatts) | ~<!-- BEGIN energy:solar-wh-day -->2,965<!-- END energy:solar-wh-day --> Wh/day |
| Solar generation, December (the worst month) | ~<!-- BEGIN energy:solar-wh-day-min -->2,258<!-- END energy:solar-wh-day-min --> Wh/day |
| Battery usable (200 Ah × 12 V LiFePO4, 100% DoD) | <!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh |

Solar yield is NLR (formerly NREL) PVWatts for this array: 600 W, fixed 30° tilt facing south, 14% system losses
(heat, dust, wiring, mismatch) on the NSRDB typical-year weather for Palm Springs. December is the worst month;
its yield is the annual figure scaled by December's share of the sun on the panels.

| Day | Daily draw | Solar net (average day) | Solar net (December) | Within a 2-pack charge? |
|---|--:|--:|--:|---|
| 2 prints | ~<!-- BEGIN energy:daily-wh-2 -->1,576<!-- END energy:daily-wh-2 --> | **<!-- BEGIN energy:solar-net-2 -->1,389<!-- END energy:solar-net-2 -->** | **<!-- BEGIN energy:solar-net-min-2 -->682<!-- END energy:solar-net-min-2 -->** | Yes, with a wide margin |
| 3 prints | ~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 --> | **<!-- BEGIN energy:solar-net-3 -->656<!-- END energy:solar-net-3 -->** | **<!-- BEGIN energy:solar-net-min-3 -->-52<!-- END energy:solar-net-min-3 -->** | Yes |
| 4 prints | ~<!-- BEGIN energy:daily-wh-4 -->3,044<!-- END energy:daily-wh-4 --> | **<!-- BEGIN energy:solar-net-4 -->-78<!-- END energy:solar-net-4 -->** | **<!-- BEGIN energy:solar-net-min-4 -->-785<!-- END energy:solar-net-min-4 -->** | No — over by ~<!-- BEGIN energy:over-battery-4 -->644<!-- END energy:over-battery-4 --> Wh |

**Conclusions:**
- **2 prints a day is solar-positive all year. 3 prints a day is solar-positive on an average day and
  about break-even in December.** A 4-print day draws more than the panels make even on an average
  day, so it runs down the battery.
- A **3-print day fits within a 2-pack charge** (<!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh), a full day of operation from the
  battery alone on a fully overcast day. **The standard build is 1 pack** (<!-- BEGIN energy:battery-wh-1pack -->1,200<!-- END energy:battery-wh-1pack --> Wh, ~<!-- BEGIN energy:sessions-1pack -->1.4<!-- END energy:sessions-1pack -->
  prints battery-alone), relying on daytime solar for the rest; §8 analyzes the optional 2nd pack.
- A **4-print day is an occasional push, not a sustained rate**: the day's solar covers most of it,
  and the battery makes up the rest, to be recovered on lighter days. A fully overcast day supports ~3 prints.
- The dominant load is **climate control** — the fans + evaporative cooler draw <!-- BEGIN energy:phase3-w -->217<!-- END energy:phase3-w --> W the
  whole day — not imaging or pumping. The biggest lever on daily energy is *cooling runtime*.

---

## 8. Disconnected Endurance — How Long Off-Grid?

The question: with **no AC charge** (a remote deployment running on solar top-up + the
battery alone), how long can the system operate — and does adding the **second battery
pack** extend it? Two limits compete: **power** and **clean water**.

### 8.1 Power is not the limit at 3 prints a day (with sun)

Solar generates ~<!-- BEGIN energy:solar-wh-day -->2,965<!-- END energy:solar-wh-day --> Wh/day; a 3-print day draws ~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 --> Wh — a **+<!-- BEGIN energy:solar-net-3 -->656<!-- END energy:solar-net-3 --> Wh/day surplus**
on an average day, about break-even in December. At that rate the battery does not run down over
a deployment. The battery rides out *cloudy* days, and the pack count sets that reserve:

| Battery | Usable | No-sun reserve (at ~<!-- BEGIN energy:daily-wh-3 -->2,310<!-- END energy:daily-wh-3 --> Wh/day) | With sun, 3 prints/day |
|---|--:|--:|---|
| **1 pack** (1×100 Ah) | <!-- BEGIN energy:battery-wh-1pack -->1,200<!-- END energy:battery-wh-1pack --> Wh | ~<!-- BEGIN energy:reserve-1pack-day -->0.5<!-- END energy:reserve-1pack-day --> day (≈ <!-- BEGIN energy:sessions-1pack -->1.4<!-- END energy:sessions-1pack --> prints) | Indefinite (solar-positive) |
| **2 packs** (2×100 Ah) | <!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh | ~<!-- BEGIN energy:reserve-2pack-day -->1.0<!-- END energy:reserve-2pack-day --> day (≈ 3 prints) | Indefinite (solar-positive) |

So the **second pack does not lengthen the deployment** — it buys a **cloudy-day buffer**
(ride out ~1 fully-overcast day instead of half a day) and the headroom for a 4-print day
(which exceeds a single 100 Ah pack). On solar, one pack sustains 3 prints a day.

### 8.2 Clean water *is* the limit

Power being effectively unlimited on sun, the binding constraint is the **fresh (Blue)
water supply**. Each print consumes **~<!-- BEGIN fact:blue_per_print_gal -->30<!-- END fact:blue_per_print_gal --> gal (<!-- BEGIN fact:blue_per_print_l -->114<!-- END fact:blue_per_print_l --> L) of net Blue water** even with Brown
recycling ([Water System Report §3–4](water-system-report.md)), so:

| Constraint | Capacity | Per print | Endurance |
|---|--:|--:|---|
| **Clean water (Blue, in)** | <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l --> L (<!-- BEGIN fact:blue_supply_gal -->476<!-- END fact:blue_supply_gal --> gal) | <!-- BEGIN fact:blue_per_print_l -->114<!-- END fact:blue_per_print_l --> L (<!-- BEGIN fact:blue_per_print_gal -->30<!-- END fact:blue_per_print_gal --> gal) | **~<!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> prints ≈ 5 days** @ 3/day |
| Power, 2 packs + sun | — | ~<!-- BEGIN energy:per-print-wh -->734<!-- END energy:per-print-wh --> Wh | Indefinite at 3/day |
| Power, 2 packs, no sun | <!-- BEGIN energy:battery-wh-2pack -->2,400<!-- END energy:battery-wh-2pack --> Wh | ~<!-- BEGIN energy:per-print-wh -->734<!-- END energy:per-print-wh --> Wh | ~3 prints (~<!-- BEGIN energy:reserve-2pack-day -->1.0<!-- END energy:reserve-2pack-day --> day) |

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
- **One vs two battery packs does not change that** — both sustain 3 prints a day on sun. The second
  pack buys a **~1-day cloudy-weather reserve** (vs half a day) and enables 4-print days: a
  resilience upgrade, not an endurance one.

---

## 9. Source References

1. [Electrical Report §3](electrical-report.md) — power budget and the per-session itemized energy.
2. [Water System Report §3, §6–7](water-system-report.md) — wash cycles, the flow-through wash, and the Brown/Waste drain-out ports.
3. [Plumbing Report §5.3](plumbing-report.md) — P-03 (Waste evac) and P-05 (Brown drain); the ports sit above the totes, so both are pumped out entirely.
4. [Cost Analysis](cost-analysis-report.md) — the capital build cost and savings levers.
5. NLR (formerly NREL) [PVWatts v8](https://developer.nlr.gov/api/pvwatts/v8.json?api_key=DEMO_KEY&lat=33.83&lon=-116.55&system_capacity=0.6&azimuth=180&tilt=30&array_type=0&module_type=0&losses=14) — annual yield of the 600 W array (30° tilt, south, 14% losses) on NSRDB PSM V3 typical-year weather for Palm Springs, and its monthly sun on the panels.
