#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
calculate_energy_budget.py — TBS-001 per-session energy budget

Computes itemized energy consumption for one complete print session
based on circuit power ratings and operating-manual phase timings.
Outputs a markdown table suitable for the electrical report.

Run:  python3 calculate_energy_budget.py
"""

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from tbs_constants import (  # noqa: E402
    EVAP_COOLER_W_BUS, PUMP_DRAW_W, SAFELIGHT_W, BATTERY_AH_PER_PACK as _BATTERY_AH_PER_PACK, DC_BUS_V,
    FAN_DRAW_W, WHITE_LIGHT_W,
)

# ── Circuit power ratings (watts) ─────────────────────────────────────────────
# From electrical-report.md §3 Power Budget table

FAN_EXHAUST_W   = FAN_DRAW_W   # Circuit A — exhaust fan, sealed end wall high (Orion OD172SAP-12HHB, through its converter); source: tbs_constants
FAN_INTAKE_W    = FAN_DRAW_W   # Circuit B — intake fan, cargo door panel low (Orion OD172SAP-12HHB, through its converter)
PUMP_W          = PUMP_DRAW_W    # Circuit C — Shurflo 2088 datasheet peak current × 12V (one pump at a time); source: tbs_constants
COOLER_W        = EVAP_COOLER_W_BUS   # Circuit E — Hessaire MC18MT AC draw ÷ the inverter efficiency, on the 12V bus

# ── Battery bank ──────────────────────────────────────────────────────────────

# Standard build = 1× 100Ah pack (cost). The distribution busbar + fuse block are
# provisioned for a 2nd 100Ah in parallel as a plug-in expansion (no rewiring) —
# the autonomy model below reports both 1- and 2-pack reserves.
BATTERY_AH_PER_PACK = _BATTERY_AH_PER_PACK   # source: tbs_constants
STANDARD_PACKS      = 1     # fitted in the standard build (2nd is ghosted/optional)
BATTERY_AH      = STANDARD_PACKS * BATTERY_AH_PER_PACK
BATTERY_V       = DC_BUS_V   # nominal voltage; source: tbs_constants
DOD             = 1.0   # LiFePO4: 100% depth of discharge usable

# ── Solar array ───────────────────────────────────────────────────────────────

SOLAR_W         = 600   # 3× 200W panels
# Yield from NLR (ex-NREL) PVWatts v8 for THIS array — 0.6 kW, fixed 30° tilt, due south, standard module, 14% system
# losses (heat, soiling, wiring, mismatch) + 96% conversion — on NSRDB PSM V3 tmy-2020 weather (station 81645, Palm
# Springs, CA). Queried 2026-11-30 at developer.nlr.gov/api/pvwatts/v8. Annual output + the monthly plane-of-array sun.
PVWATTS_AC_KWH_YEAR = 1082.37
PVWATTS_POA_MONTHLY = (5.381, 5.767, 6.812, 7.305, 7.525, 7.547, 7.052, 7.201, 7.082, 6.920, 5.542, 5.024)  # kWh/m²/day
PVWATTS_POA_ANNUAL  = 6.597
SOLAR_WH_DAY     = PVWATTS_AC_KWH_YEAR * 1000 / 365                                  # annual-average day
SOLAR_WH_DAY_MIN = SOLAR_WH_DAY * min(PVWATTS_POA_MONTHLY) / PVWATTS_POA_ANNUAL     # worst month (December), scaled

# ── Season: the evaporative cooler runs only in months that need it ──────────────
# Palm Springs, CA 1991–2020 normals, average daily HIGH by month (°F), usclimatedata.com (location USCA0828).
# With the 70% shade canopy the container interior runs a few °C above ambient (ventilation-report §3); work needs it
# below 30°C, so the cooler is ON in any month whose average high exceeds COOLER_ON_C. Below that the fans alone ventilate.
MONTHS          = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
PS_HIGH_F       = (71, 74, 80, 88, 96, 104, 108, 107, 102, 91, 78, 69)
COOLER_ON_C     = 22
PS_HIGH_C       = tuple((f - 32) * 5 / 9 for f in PS_HIGH_F)
COOLER_MONTH    = tuple(c > COOLER_ON_C for c in PS_HIGH_C)
SOLAR_WH_MONTH  = tuple(SOLAR_WH_DAY * poa / PVWATTS_POA_ANNUAL for poa in PVWATTS_POA_MONTHLY)   # PVWatts, per month

# ── Phase durations (minutes) ─────────────────────────────────────────────────
# From operating-manual.md phase table and step-level timings.
# Only phases with electrical load are counted.
#
# Phase 0 (pre-departure) is at home — no battery draw.
# Phase 1.1–1.5 (mode conversion, light trap, water checks) draw negligible power.
# Electrical draw begins at Phase 1.6 (cooling warmup).

COOLING_WARMUP_MIN  = 30    # Phase 1.6: cooler + fans ON 30 min before entry
DARK_ADAPT_MIN      = 20    # Phase 1.7–1.8: ventilation check + dark adaptation
LOADING_MIN         = 45    # Phase 2: coat + dry under safelight
EXPOSURE_MIN        = 37.5  # Phase 3: midpoint of 30–45 min baseline
DEVELOPMENT_MIN     = 20    # Phase 4: 3× wash cycles + drain
CLEANUP_MIN         = 30    # Phase 5: ventilation flush + pack-down

# ── Pump runtimes per print (minutes) ─────────────────────────────────────────
# From water-system-report.md §6 electrical table.
# The SUPPLY pumps (P-01/P-02) still run one at a time; the tray drain P-04 now runs
# CONCURRENTLY with them — continuous flow-through wash enabled by the Circuit-C C1/C2
# split (operating-manual §4.2). So P-04's runtime ≈ the total supply time. Pump energy
# is additive (the model sums these regardless of overlap); the concurrency shows up only
# in the §3 peak (C1 + C2, peak_w()), not the per-pump Wh.

from tbs_constants import (BLUE_SUPPLY_L, BLUE_PER_PRINT_L, RECOVERED_L, COLLECTION_FILL_L, IBC_CAPACITY_L, TRAY_FLOOD_GAL,  # noqa: E402
                           BLUE_WASHES_PER_PRINT, WASHES_PER_PRINT, SPRAY_FLOW_GPM, PUMP_FLOW_10PSI_GPM, L_PER_GAL)

WASH_MIN        = TRAY_FLOOD_GAL / SPRAY_FLOW_GPM                       # one wash: its volume at the flow of the spray bar
P01_BLUE_MIN    = BLUE_WASHES_PER_PRINT * WASH_MIN
P02_BROWN_MIN   = (WASHES_PER_PRINT - BLUE_WASHES_PER_PRINT) * WASH_MIN
P04_DRAIN_MIN   = WASHES_PER_PRINT * WASH_MIN + 0.5                     # runs with the wash, and 30 s more to clear the sump

# ── Daily operating model ─────────────────────────────────────────────────────
# A pinhole exposure uses one film plane at a time, so prints are sequential
# (~3h cycle each). The container is cooled ONCE in the morning; fans + cooler
# then run continuously. The film plane is positioned manually (hand-slid corners),
# so there is no powered actuation load.

PRINTS_PER_DAY    = 3       # representative daylight field day (2 short / 4 pushed)

# Per-resupply Brown + Waste pump-out (P-05 Brown→X3, P-03 Waste→X4). X3/X4 sit above the
# bottom-tier totes, so each tote is pumped out entirely — no gravity drain. The pump-out energy
# depends on the run's collected total (RECOVERED_L), not the IBC-3/IBC-4 split.
PUMP_LPM          = PUMP_FLOW_10PSI_GPM * L_PER_GAL   # against about 10 PSI of lift, hose and fittings
DRAIN_LIGHT_MIN   = 10      # white light while the operator sets the valves inside

# ── Water supply (clean-water autonomy) ───────────────────────────────────────
# The binding endurance constraint for a disconnected (solar-only) deployment is
# usually the FRESH water supply, not power. SINGLE SOURCE: import the Blue supply and
# per-print consumption from tbs_constants (computed there from tray geometry + the report's
# wash model) rather than re-declaring the literals — see water-system-report.md §3-4.
WASTE_CAP_L = 600   # 1× Black (waste) tote — parallel out-flow constraint

# ── Phase-by-phase load matrix ────────────────────────────────────────────────
# Each phase specifies which circuits are ON and for how long.
# Pumps are itemized separately (they don't run for the full phase duration).

# Duty per ventilation-report §7: fans run whenever someone is inside or chemistry is handled; OFF for the exposure.
# The cooler (marked COOLER) runs only in a cooler month; it is off for the exposure and the post-session flush.
COOLER = "Evap cooler"
phases = [
    {"name": "1.6  Pre-cooling / pre-ventilation", "minutes": COOLING_WARMUP_MIN,
     "loads": {"Fan A (exhaust)": FAN_EXHAUST_W, "Fan B (intake)": FAN_INTAKE_W, COOLER: COOLER_W}},
    {"name": "1.7–1.8  Dark adaptation", "minutes": DARK_ADAPT_MIN,
     "loads": {"Fan A (exhaust)": FAN_EXHAUST_W, "Fan B (intake)": FAN_INTAKE_W, COOLER: COOLER_W, "Safelight": SAFELIGHT_W}},
    {"name": "2  Load image plane", "minutes": LOADING_MIN,
     "loads": {"Fan A (exhaust)": FAN_EXHAUST_W, "Fan B (intake)": FAN_INTAKE_W, COOLER: COOLER_W, "Safelight": SAFELIGHT_W}},
    {"name": "3  Exposure", "minutes": EXPOSURE_MIN,
     "loads": {}},
    {"name": "4  Development & wash", "minutes": DEVELOPMENT_MIN,
     "loads": {"Fan A (exhaust)": FAN_EXHAUST_W, "Fan B (intake)": FAN_INTAKE_W, COOLER: COOLER_W, "White light": WHITE_LIGHT_W}},
    {"name": "5  Cleanup / post-session flush", "minutes": CLEANUP_MIN,
     "loads": {"Fan A (exhaust)": FAN_EXHAUST_W, "Fan B (intake)": FAN_INTAKE_W, "White light": WHITE_LIGHT_W}},
]

# Standalone items that span multiple phases (runtime is total, not per-phase)
standalone_items = [
    ("Pumps (P-01 Blue)",       PUMP_W, P01_BLUE_MIN),
    ("Pumps (P-02 Brown)",      PUMP_W, P02_BROWN_MIN),
    ("Pumps (P-04 drain)",      PUMP_W, P04_DRAIN_MIN),
]


def compute():
    """Return (phase_rows, standalone_rows, total_wh, summary_dict)."""
    phase_rows = []
    total_wh = 0.0
    total_min = 0.0

    for ph in phases:
        hours = ph["minutes"] / 60.0
        phase_wh = 0.0
        load_names = []
        for name, watts in ph["loads"].items():
            wh = watts * hours
            phase_wh += wh
            load_names.append(name)
        phase_rows.append({
            "phase": ph["name"],
            "minutes": ph["minutes"],
            "loads": ", ".join(ph["loads"].keys()),
            "power": sum(ph["loads"].values()),
            "wh": phase_wh,
        })
        total_wh += phase_wh
        total_min += ph["minutes"]

    standalone_rows_out = []
    standalone_wh = 0.0
    for name, watts, mins in standalone_items:
        wh = watts * (mins / 60.0)
        standalone_rows_out.append({
            "name": name,
            "watts": watts,
            "minutes": mins,
            "wh": wh,
        })
        standalone_wh += wh
        total_wh += wh

    battery_wh = BATTERY_AH * BATTERY_V * DOD
    sessions_per_charge = battery_wh / total_wh
    solar_wh_day = SOLAR_WH_DAY

    summary = {
        "total_continuous_min": total_min,
        "total_continuous_h": total_min / 60.0,
        "standalone_wh": standalone_wh,
        "total_wh": total_wh,
        "total_kwh": total_wh / 1000.0,
        "battery_wh": battery_wh,
        "sessions_per_charge": sessions_per_charge,
        "solar_wh_day": solar_wh_day,
        "recharge_prints_day": solar_wh_day / total_wh,
    }

    return phase_rows, standalone_rows_out, total_wh, summary


# ── Daily roll-up + disconnected-endurance (autonomy) model ───────────────────

def _loads(ph, hot=True):
    """A phase's active loads — the cooler only in a cooler (hot) month."""
    return {n: w for n, w in ph["loads"].items() if hot or n != COOLER}


def _phase_wh(ph, hot=True):
    return sum(_loads(ph, hot).values()) * ph["minutes"] / 60.0


def peak_w():
    """§3 all-circuits-on peak: fans A+B, C1 + C2 pumps (P-04 may run with a supply pump), safelight, cooler, white LED."""
    return FAN_EXHAUST_W + FAN_INTAKE_W + 2 * PUMP_W + SAFELIGHT_W + COOLER_W + WHITE_LIGHT_W


def warmup_wh(hot=True):
    """One-time-per-day pre-cooling (pre-ventilation only in a cool month) — Phase 1.6."""
    return _phase_wh(phases[0], hot)


def per_print_wh(hot=True):
    """Energy for one print cycle EXCLUDING the one-time morning warmup."""
    cont = sum(_phase_wh(ph, hot) for ph in phases[1:])       # dark-adapt … cleanup
    pumps = sum(w * m / 60.0 for n, w, m in standalone_items)
    return cont + pumps


def resupply_drain_wh():
    """Per-RESUPPLY Brown (P-05→X3) + Waste (P-03→X4) dump run — both totes pumped out entirely.
    This runs at the resupply service (when clean water is replenished
    and the totes are emptied), NOT every operating day — so it is NOT part of compute_daily."""
    pump_wh = PUMP_W * (RECOVERED_L / PUMP_LPM) / 60.0
    light_wh = WHITE_LIGHT_W * DRAIN_LIGHT_MIN / 60.0
    return pump_wh + light_wh


def compute_daily(n=PRINTS_PER_DAY, hot=True):
    """Energy for one full operating day of `n` sequential prints: the once-daily morning
    cooling warmup + the n print cycles. The Brown/Waste dump is a per-resupply servicing
    event (resupply_drain_wh), not a daily one, so it is deliberately excluded here."""
    w = warmup_wh(hot)
    pp = per_print_wh(hot)
    return {"n": n, "warmup_wh": w, "per_print_wh": pp,
            "daily_wh": w + n * pp}


def monthly():
    """Per month: average high, cooler on/off, PVWatts solar, and the daily draw + solar net at 2/3/4 prints."""
    rows = []
    for m, hi, hot, sol in zip(MONTHS, PS_HIGH_C, COOLER_MONTH, SOLAR_WH_MONTH):
        draw = {n: compute_daily(n, hot)["daily_wh"] for n in (2, 3, 4)}
        rows.append({"month": m, "high_c": hi, "cooler": hot, "solar": sol,
                     "draw": draw, "net": {n: sol - draw[n] for n in draw}})
    return rows


def worst_month(n):
    """The month with the smallest solar surplus at n prints/day."""
    return min(monthly(), key=lambda r: r["net"][n])


def monthly_table():
    """Markdown table for the Daily Consumption report (§7) — generated, injected as energy-table:monthly."""
    c = lambda v: f"{round(v):,}"
    out = ["| Month | Avg high | Cooler | Solar (Wh/day) | Draw 2 / 3 / 4 prints | Net 2 / 3 / 4 prints |",
           "|---|--:|:-:|--:|--:|--:|"]
    for r in monthly():
        d, n = r["draw"], r["net"]
        sg = lambda v: ("+" if v >= 0 else "−") + c(abs(v))
        out.append(f"| {r['month']} | {r['high_c']:.1f}°C | {'on' if r['cooler'] else 'off'} | {c(r['solar'])} | "
                   f"{c(d[2])} / {c(d[3])} / {c(d[4])} | {sg(n[2])} / {sg(n[3])} / {sg(n[4])} |")
    return "\n".join(out)


def compute_autonomy(battery_ah, prints_per_day=PRINTS_PER_DAY):
    """Disconnected (no AC charge) endurance: power vs clean-water limited."""
    daily = compute_daily(prints_per_day)["daily_wh"]
    battery_wh = battery_ah * BATTERY_V * DOD
    solar = SOLAR_WH_DAY
    prints_water = BLUE_SUPPLY_L / BLUE_PER_PRINT_L
    return {
        "battery_ah": battery_ah, "battery_wh": battery_wh,
        "prints_per_day": prints_per_day, "daily_wh": daily,
        "battery_only_days": battery_wh / daily,        # no sun at all
        "solar_wh_day": solar, "solar_net_wh": solar - daily,  # >0 ⇒ indefinite with sun
        "prints_water": prints_water,                    # ← usual binding limit
        "days_water": prints_water / prints_per_day,
    }


def print_daily_report():
    d = compute_daily()
    print("\n" + "=" * 72)
    print(f"DAILY MODEL — {d['n']} sequential prints/day (manual)")
    print("=" * 72)
    print(f"  Morning cooling warmup (once)   : {d['warmup_wh']:6.0f} Wh")
    print(f"  Per print (cycle + wash/drain)  : {d['per_print_wh']:6.0f} Wh  × {d['n']}"
          f" = {d['per_print_wh']*d['n']:6.0f} Wh")
    print(f"  ── Daily total                  : {d['daily_wh']:6.0f} Wh")
    print(f"\n  2 prints: {compute_daily(2)['daily_wh']:.0f} Wh   "
          f"4 prints: {compute_daily(4)['daily_wh']:.0f} Wh")
    print(f"  Resupply Brown+Waste dump run (per resupply): "
          f"{resupply_drain_wh():.0f} Wh")

    print("\n" + "=" * 72)
    print("DISCONNECTED ENDURANCE (no AC charge — solar top-up only)")
    print("=" * 72)
    prints_water = BLUE_SUPPLY_L / BLUE_PER_PRINT_L
    print(f"  CLEAN WATER (Blue {BLUE_SUPPLY_L}L / {BLUE_PER_PRINT_L:.0f}L net per print)"
          f" → {prints_water:.1f} prints"
          f" ≈ {prints_water/PRINTS_PER_DAY:.1f} days @ {PRINTS_PER_DAY}/day")
    print(f"  WASTE OUT (Black {WASTE_CAP_L}L) — must be emptied at resupply (parallel limit)\n")
    print(monthly_table() + "\n")
    for ah, label in [(100, "1 pack (100Ah)"), (200, "2 packs (200Ah)")]:
        a = compute_autonomy(ah)
        sun = "INDEFINITE (solar-positive)" if a["solar_net_wh"] > 0 else "solar-negative"
        print(f"  {label:18s}: battery {a['battery_wh']:.0f}Wh →"
              f" {a['battery_only_days']:.1f} day no-sun reserve;"
              f" with sun: {sun} (+{a['solar_net_wh']:.0f} Wh/day)")
    print("\n  ⇒ Endurance is CLEAN-WATER limited, not power limited. Battery count sets the"
          "\n    cloudy-day reserve + peak daily throughput, NOT the deployment length.")


def print_report():
    phase_rows, standalone_rows, total_wh, s = compute()

    print("=" * 72)
    print("TBS-001 ENERGY BUDGET PER PRINT SESSION")
    print("=" * 72)

    # Phase table
    print("\n### Continuous loads by phase\n")
    print(f"| {'Phase':<28} | {'Min':>5} | {'Loads':<42} | {'W':>5} | {'Wh':>7} |")
    print(f"|{'-'*30}|{'-'*7}|{'-'*44}|{'-'*7}|{'-'*9}|")
    phase_total_wh = 0.0
    for r in phase_rows:
        mins = r["minutes"]
        mins_str = f"{mins:.0f}" if mins == int(mins) else f"{mins:.1f}"
        print(f"| {r['phase']:<28} | {mins_str:>5} | {r['loads']:<42} | {r['power']:>5} | {r['wh']:>7.1f} |")
        phase_total_wh += r["wh"]
    print(f"| {'**Subtotal (continuous)**':<28} | {s['total_continuous_min']:>5.0f} |"
          f" {'':<42} |       | {phase_total_wh:>7.1f} |")

    # Standalone items
    print(f"\n### Intermittent loads (total runtime per print)\n")
    print(f"| {'Item':<28} | {'W':>5} | {'Min':>5} | {'Wh':>7} |")
    print(f"|{'-'*30}|{'-'*7}|{'-'*7}|{'-'*9}|")
    for r in standalone_rows:
        print(f"| {r['name']:<28} | {r['watts']:>5} | {r['minutes']:>5} | {r['wh']:>7.1f} |")
    print(f"| {'**Subtotal (intermittent)**':<28} |       |       | {s['standalone_wh']:>7.1f} |")

    # Grand total
    print(f"\n**Total energy per session: {s['total_wh']:.0f} Wh ({s['total_kwh']:.2f} kWh)**\n")

    # Battery and solar
    print(f"### Battery and solar\n")
    print(f"| Parameter | Value |")
    print(f"|-----------|-------|")
    print(f"| Battery capacity | {BATTERY_AH} Ah × {BATTERY_V}V = {s['battery_wh']:.0f} Wh |")
    print(f"| Sessions per full charge | {s['sessions_per_charge']:.1f} |")
    print(f"| Solar generation | {SOLAR_W}W PVWatts = {s['solar_wh_day']:.0f} Wh/day (worst month {SOLAR_WH_DAY_MIN:.0f}) |")
    print(f"| Solar sessions/day | {s['recharge_prints_day']:.1f} |")


def generate_markdown():
    """Return the markdown text for the energy budget section."""
    phase_rows, standalone_rows, total_wh, s = compute()

    lines = []

    lines.append("### 3.1 Itemized Energy Budget (per print session)\n")
    lines.append("*Generated by `calculate_energy_budget.py` — rerun after any specification change.*\n")

    # Phase table
    lines.append("**Continuous loads by phase:**\n")
    lines.append("| Phase | Min | Active circuits | W | Wh |")
    lines.append("|-------|----:|-----------------|--:|---:|")
    phase_total_wh = 0.0
    for r in phase_rows:
        mins = r["minutes"]
        mins_str = f"{mins:.0f}" if mins == int(mins) else f"{mins:.1f}"
        lines.append(f"| {r['phase']} | {mins_str} | {r['loads']} | {r['power']} | {r['wh']:.0f} |")
        phase_total_wh += r["wh"]
    lines.append(f"| **Subtotal** | **{s['total_continuous_min']:.0f}** | | | **{phase_total_wh:.0f}** |")

    # Standalone items
    lines.append("\n**Intermittent loads (total runtime per print):**\n")
    lines.append("| Item | W | Min | Wh |")
    lines.append("|------|--:|----:|---:|")
    for r in standalone_rows:
        lines.append(f"| {r['name']} | {r['watts']} | {r['minutes']} | {r['wh']:.1f} |")
    lines.append(f"| **Subtotal** | | | **{s['standalone_wh']:.0f}** |")

    lines.append(f"\n**Total energy per session: {s['total_wh']:.0f} Wh ({s['total_kwh']:.2f} kWh)**")

    lines.append(f"\n**Battery bank capacity:** {BATTERY_AH} Ah × {BATTERY_V}V"
                 f" = {s['battery_wh']:.0f} Wh (LiFePO4, 100% DoD)"
                 f" → **{s['sessions_per_charge']:.1f} full sessions per charge**.")

    lines.append(f"\n**Solar recharge:** {SOLAR_W}W array, PVWatts (Palm Springs, 30° tilt, 14% losses)"
                 f" = {s['solar_wh_day']:.0f} Wh/day average, {SOLAR_WH_DAY_MIN:.0f} Wh/day in December"
                 f" → supports {s['recharge_prints_day']:.1f} sessions/day from solar alone.")

    return "\n".join(lines)


# ── Doc-block injection — single-source the §3.1/§3.2 summary figures ──────────
# Mirrors costing.py's inline-block injector: the report carries
# <!-- BEGIN energy:KEY -->value<!-- END energy:KEY --> placeholders that THIS script
# fills, so the computed figures cannot drift from the doc (a key may repeat / span docs).
import re as _re

_REPO = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_ENERGY_DOCS = ["electrical-report.md", "daily-consumption-report.md"]


def _energy_values() -> dict:
    """key -> filled string (comma-grouped integers; 1-dp for ratios/days)."""
    _, _, _, s = compute()
    a1, a2 = compute_autonomy(100), compute_autonomy(200)
    d2, d3, d4 = compute_daily(2), compute_daily(3), compute_daily(4)
    batt_2pack = 2 * BATTERY_AH_PER_PACK * BATTERY_V * DOD
    c = lambda v: f"{round(v):,}"                    # comma integer
    f1 = lambda v: f"{v:.1f}"                        # one decimal
    pwh = lambda m: PUMP_W * m / 60.0
    wash = pwh(P01_BLUE_MIN) + pwh(P02_BROWN_MIN)
    pumps = wash + pwh(P04_DRAIN_MIN)
    tote_min = COLLECTION_FILL_L / PUMP_LPM
    full_min = IBC_CAPACITY_L / PUMP_LPM
    return {
        "pump-w":             c(PUMP_W),
        "peak-w":             c(peak_w()),
        **{f"phase{i}-w": c(sum(ph["loads"].values())) for i, ph in enumerate(phases)},
        "fan-w":              f1(FAN_DRAW_W),
        "climate-w":          c(FAN_EXHAUST_W + FAN_INTAKE_W + COOLER_W),
        "cooler-on-c":        c(COOLER_ON_C),
        "per-print-wh-cool":  c(per_print_wh(False)),
        "daily-wh-3-cool":    c(compute_daily(3, False)["daily_wh"]),
        "worst-month-3":      worst_month(3)["month"],
        "worst-net-3":        c(worst_month(3)["net"][3]),
        "worst-month-4":      worst_month(4)["month"],
        "worst-net-4":        c(worst_month(4)["net"][4]),
        "worst-month-2":      worst_month(2)["month"],
        "worst-net-2":        c(worst_month(2)["net"][2]),
        **{f"phase{i}-wh": c(_phase_wh(ph)) for i, ph in enumerate(phases)},
        "wash-min":           c(WASH_MIN),
        "p01-min":            c(P01_BLUE_MIN),
        "p02-min":            c(P02_BROWN_MIN),
        "p04-min":            c(P04_DRAIN_MIN),
        "supply-min":         c(P01_BLUE_MIN + P02_BROWN_MIN),
        "pump-out-gpm":       f1(PUMP_FLOW_10PSI_GPM),
        "pump-p01-wh":        f1(pwh(P01_BLUE_MIN)),
        "pump-p02-wh":        f1(pwh(P02_BROWN_MIN)),
        "pump-p04-wh":        f1(pwh(P04_DRAIN_MIN)),
        "wash-wh-print":      f1(wash),
        "wash-wh-3":          c(3 * wash),
        "pump-pct-day":       c(100 * 3 * pumps / d3["daily_wh"]),
        "prints-wh-3":        c(3 * per_print_wh()),
        "drain-l-tote":       c(COLLECTION_FILL_L),
        "drain-full-l":       c(IBC_CAPACITY_L),
        "drain-min-tote":     c(tote_min),
        "drain-pump-wh-tote": c(pwh(tote_min)),
        "drain-full-min":     c(full_min),
        "drain-full-wh":      c(2 * pwh(full_min)),
        "over-battery-4":     c(d4["daily_wh"] - batt_2pack),
        "wh-session":         c(s["total_wh"]),
        "battery-wh-1pack":   c(s["battery_wh"]),
        "battery-wh-2pack":   c(batt_2pack),
        "sessions-1pack":     f1(s["sessions_per_charge"]),
        "sessions-2pack":     f1(batt_2pack / s["total_wh"]),
        "solar-wh-day":       c(s["solar_wh_day"]),
        "solar-sessions-day": f1(s["recharge_prints_day"]),
        "daily-wh-3":         c(d3["daily_wh"]),
        "daily-wh-2":         c(d2["daily_wh"]),
        "daily-wh-4":         c(d4["daily_wh"]),
        "drain-wh":           c(resupply_drain_wh()),
        "drain-light-wh":     c(WHITE_LIGHT_W * DRAIN_LIGHT_MIN / 60.0),
        "drain-pct-day":      c(100 * resupply_drain_wh() / d3["daily_wh"]),
        "per-print-wh":       c(per_print_wh()),
        "warmup-wh":          c(warmup_wh()),
        "solar-net-2":        c(s["solar_wh_day"] - d2["daily_wh"]),
        "solar-net-3":        c(a1["solar_net_wh"]),
        "solar-net-4":        c(s["solar_wh_day"] - d4["daily_wh"]),
        "solar-wh-day-min":   c(SOLAR_WH_DAY_MIN),
        "solar-net-min-2":    c(SOLAR_WH_DAY_MIN - d2["daily_wh"]),
        "solar-net-min-3":    c(SOLAR_WH_DAY_MIN - d3["daily_wh"]),
        "solar-net-min-4":    c(SOLAR_WH_DAY_MIN - d4["daily_wh"]),
        "reserve-1pack-day":  f1(a1["battery_only_days"]),
        "reserve-2pack-day":  f1(a2["battery_only_days"]),
    }


def _energy_pat(key: str):
    return _re.compile(r"(<!-- BEGIN energy:" + _re.escape(key) + r" -->)([^\n]*?)"
                       r"(<!-- END energy:" + _re.escape(key) + r" -->)")


def inject(write: bool = True) -> list:
    """Fill every energy block. Returns (doc, key, 'ok'|'updated'|'STALE'|'missing')."""
    vals = _energy_values()
    out = []
    for rel in _ENERGY_DOCS:
        path = _os.path.join(_REPO, "docs", rel)
        text = open(path, encoding="utf-8").read()
        changed = False
        for key, sval in vals.items():
            pat = _energy_pat(key)
            matches = list(pat.finditer(text))
            if not matches:
                continue                              # key simply not used in this doc
            if all(m.group(2) == sval for m in matches):
                out.append((rel, key, "ok")); continue
            if write:
                text = pat.sub(lambda m: m.group(1) + sval + m.group(3), text)
                changed = True
                out.append((rel, key, "updated"))
            else:
                out.append((rel, key, "STALE"))
        if write and changed:
            open(path, "w", encoding="utf-8").write(text)
    return out


_TABLE_PAT = _re.compile(r"(<!-- BEGIN energy-table:monthly -->\n)(.*?)(\n<!-- END energy-table:monthly -->)", _re.S)


def _inject_table(write: bool = True) -> list:
    out, table = [], monthly_table()
    for rel in _ENERGY_DOCS:
        path = _os.path.join(_REPO, "docs", rel)
        text = open(path, encoding="utf-8").read()
        m = _TABLE_PAT.search(text)
        if not m:
            continue
        if m.group(2) == table:
            out.append((rel, "table:monthly", "ok")); continue
        if write:
            open(path, "w", encoding="utf-8").write(text[:m.start(2)] + table + text[m.end(2):])
            out.append((rel, "table:monthly", "updated"))
        else:
            out.append((rel, "table:monthly", "STALE"))
    return out


def check_blocks() -> list:
    """Linter helper: list of stale energy blocks (run --inject to fix)."""
    return [f"{rel}  energy:{key} -> {st}" for rel, key, st in inject(write=False) + _inject_table(write=False) if st != "ok"]


if __name__ == "__main__":
    if "--inject" in _sys.argv:
        for rel, key, st in inject(write=True) + _inject_table(write=True):
            print(f"  [{st:>7}] {rel}  energy:{key}")
        _sys.exit(0)
    if "--check-blocks" in _sys.argv:
        probs = check_blocks()
        if probs:
            print("✗ energy blocks out of sync (run: calculate_energy_budget.py --inject):")
            for p in probs:
                print("   -", p)
            _sys.exit(1)
        print("✓ energy blocks in sync")
        _sys.exit(0)
    print_report()
    print_daily_report()
    print("\n" + "=" * 72)
    print("MARKDOWN OUTPUT (for electrical-report.md §3.1):")
    print("=" * 72 + "\n")
    print(generate_markdown())
