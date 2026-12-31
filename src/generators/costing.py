# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""costing.py — single source of truth for TBS-001 cost line items + derived totals.

WHY THIS EXISTS
---------------
Cost figures were hand-transcribed into project-cost-breakdown.md, master-shopping-list.md,
chemistry-shopping-list.md and funding-proposal.md, and the totals were summed by hand. So a
single change (e.g. the muslin feet-as-yards correction) drifted across docs, and the totals
fell out of sync with their line items. This module OWNS the line items; the markdown tables
are GENERATED from it, and `check()` asserts the values are internally consistent. Once the
docs are regenerated from here, the commit-time linter (see drift-reduction-plan.md, Phase 3)
re-checks the published tables against `costing.py` so the user never has to read for drift.

STATUS: Phase 1 vertical slice — the Printmaking / cyanotype block (the most-drifted section).
The same data->derive->emit->check pattern extends section-by-section to the whole build.

USAGE: python3 src/generators/costing.py # print the tables + run the self-check
        python3 src/generators/costing.py --check # check only (exit 1 on mismatch)
"""
from __future__ import annotations

import math
import os
import re
import sys
from dataclasses import dataclass

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from tbs_constants import RECOVERED_PER_PRINT_L, IMAGE_AREA_M2, MUSLIN_AREA_SQFT, SENSITIZER_ML_PER_M2_COAT_LO, SENSITIZER_ML_PER_M2_COAT_HI, BLUE_PER_PRINT_GAL, MUSLIN_CUT_W, MUSLIN_CUT_H  # noqa: E402 — chemistry tiers derive from the active-plane area

# ── Run basis ────────────────────────────────────────────────────────────────
PRINTS = 50 # edition size every per-run figure is based on
CONSUMABLES_RESTOCK_PER_SESSION = 50  # rollers, brushes, gloves worn out per printing session (= one print); parts.py print-consumables-restock
PER_PRINT_CONSUMABLES = 3 # §7.3 all-in basis: water/citric/pH per print BEYOND §7.1 chem+substrate

# ── Unit prices (USD) — each carries its source for traceability ─────────────
PRICE_AMFE_PER_KG = 64.20 # Artcraft Chemicals — ferric ammonium oxalate (AmFe), $29.12/1 lb (firm 2026-07-26) ÷ 0.4536 kg/lb (bulk alt-process source; was $218.16/kg at the retail 1-lb photo pack — a ~3.4× overcharge)
PRICE_FERRI_PER_KG = 51.01 # Artcraft Chemicals — potassium ferricyanide, $104.12/4.5 lb (firm 2026-07-26) = $51.01/kg (was $60.80/kg Bostick — consolidated cyanotype chemistry to one supplier, Artcraft)
DICHROMATE_RUN = 25.00 # ammonium dichromate — Alternative Process ONLY (alternative-process.md), not in the design or its budget. Artcraft Chemicals $33.66/0.5 lb (firm 2026-07-26); ~$25/run allowance at trace use.
MUSLIN_ROLL_PRICE = 74.25 # Marshall Dry Goods — 90" x 15-yd natural 100% cotton muslin bolt ($4.95/yd; product page 2026-12-28)
MUSLIN_ROLL_W_IN = 90     # bolt width (in): one seamless piece per print, image height across the bolt
MUSLIN_ROLL_YD = 15       # bolt length (yd)
MUSLIN_SHRINK = 0.07      # hot pre-wash shrinkage allowed for, both ways (est.; wash-test one bolt before buying the run)
MUSLIN_WASTE = 1.15 # cutting + handling allowance on the run's muslin
MUSLIN_SQFT_RUN = round(PRINTS * MUSLIN_AREA_SQFT * MUSLIN_WASTE)   # muslin cut to the washable tray area, × waste
MUSLIN_YARDS = round(PRINTS * MUSLIN_CUT_W / 914.4 * MUSLIN_WASTE)     # image width runs along the bolt
MUSLIN_ROLLS = -(-MUSLIN_YARDS // MUSLIN_ROLL_YD)                      # whole bolts
MUSLIN_CUTS_PER_ROLL = int(MUSLIN_ROLL_YD * 914.4 * (1 - MUSLIN_SHRINK) // MUSLIN_CUT_W)
assert MUSLIN_ROLL_W_IN * 25.4 * (1 - MUSLIN_SHRINK) >= MUSLIN_CUT_H, "muslin bolt too narrow for a one-piece print after the pre-wash"
assert MUSLIN_ROLLS * MUSLIN_CUTS_PER_ROLL >= PRINTS, "not enough muslin bolts for the run"


# ── Ware New Cyanotype concentration tiers (per 50-print run) ────────────────
# AmFe : ferricyanide is held at Ware's 3:1 by weight; the tier sets the strength.
# The production tier is pinned by sensitizer-trials.md; Standard ½-Ware is the default.
@dataclass(frozen=True)
class Tier:
    key: str
    label: str
    amfe_kg: float
    ferri_kg: float


# AmFe/ferri kg for a 50-print run — DERIVED from the live active-plane area so they can never
# drift from it. Full-Ware = 72.6 g AmFe/m²/print (240 ml/m²/print double-coat × 30 g AmFe/100 ml);
# the tier strength (⅓ / ½ / full) scales it; ferricyanide is Ware's 3:1 by weight.
_FULL_WARE_AMFE_G_PER_M2 = 72.6
_TIER_SPEC = [("lean", "Lean ⅓-Ware", 1 / 3), ("standard", "Standard ½-Ware", 1 / 2), ("rich", "Rich full-Ware", 1.0)]


def _tier_amfe_kg(frac: float) -> float:
    return _FULL_WARE_AMFE_G_PER_M2 * frac * IMAGE_AREA_M2 * PRINTS / 1000.0


TIERS = [Tier(k, lbl, round(_tier_amfe_kg(f), 1), round(_tier_amfe_kg(f) / 3.0, 1)) for k, lbl, f in _TIER_SPEC]
DEFAULT_TIER = "standard"


# ── Derived figures (computed once, never transcribed) ───────────────────────
def muslin_cost() -> float:
    return MUSLIN_ROLLS * MUSLIN_ROLL_PRICE


# The processes TBS-001 doesn't use, priced in process-comparison.md §3-§8 (50 prints):
# everything but the muslin, and whether the print is on muslin.
GUM_COATS = 3   # priced basis; allow three to four on muslin (process-comparison.md §3)
_GUM_DICHROMATE_G, _GUM_ARABIC_G, _GUM_PIGMENT_G = 167, 525, 40   # per print, per coat


def gum_materials(coats: int) -> float:
    """Whole packs for the run: dichromate 1 kg, gum arabic 25 kg, pigment 1 kg."""
    return sum(math.ceil(g * PRINTS * coats / pack_g) * price for g, pack_g, price in (
        (_GUM_DICHROMATE_G, 1000, 79.95), (_GUM_ARABIC_G, 25000, 217.50), (_GUM_PIGMENT_G, 1000, 47.50)))


_ALT_PROCESSES = {"gum": (gum_materials(GUM_COATS), True), "gum1": (gum_materials(1), True), "gum4": (gum_materials(4), True), "vandyke": (5890, True), "salt": (16472, True),
                  "liquid": (880 + 12340, True), "rc": (1141 + 13500, False)}


def alt_process_run(key: str) -> float:
    materials, on_muslin = _ALT_PROCESSES[key]
    return materials + (muslin_cost() if on_muslin else 0)


def tier_costs(t: Tier) -> dict:
    amfe = t.amfe_kg * PRICE_AMFE_PER_KG
    ferri = t.ferri_kg * PRICE_FERRI_PER_KG
    chem = amfe + ferri
    total = chem + muslin_cost()
    return {
        "amfe": amfe, "ferri": ferri,
        "chem_subtotal": chem, "muslin": muslin_cost(),
        "section_total": total, "per_print": total / PRINTS,
    }


def _r(x: float, base: int) -> int:
    """Round to the nearest `base` — one rounding rule, applied consistently."""
    return int(round(x / base) * base)


def dollars(x: float, base: int = 1) -> str:
    return f"${_r(x, base):,}"


def by_key(key: str) -> dict:
    return tier_costs(next(t for t in TIERS if t.key == key))


# ── Emitters (markdown the docs should contain — never hand-typed) ───────────
def emit_cost_breakdown_7_1() -> str:
    """The project-cost-breakdown.md §10.1 three-tier 'Chemistry and substrate' table."""
    c = {t.key: tier_costs(t) for t in TIERS}
    L, S, R = c["lean"], c["standard"], c["rich"]
    rows = [
        "| Item (50 prints) | Lean (⅓-Ware) | **Standard (½-Ware) — default** | Rich (full-Ware) | Source |",
        "|---|---|---|---|---|",
        f"| Ferric ammonium oxalate | {TIERS[0].amfe_kg:g} kg / ~{dollars(L['amfe'],10)} "
        f"| **{TIERS[1].amfe_kg:g} kg / ~{dollars(S['amfe'],10)}** | {TIERS[2].amfe_kg:g} kg / ~{dollars(R['amfe'],10)} "
        f"| Artcraft Chemicals (~${PRICE_AMFE_PER_KG:.0f}/kg) |",
        f"| Potassium ferricyanide (3:1 ratio) | {TIERS[0].ferri_kg:g} kg / ~{dollars(L['ferri'])} "
        f"| **{TIERS[1].ferri_kg:g} kg / ~{dollars(S['ferri'])}** | {TIERS[2].ferri_kg:g} kg / ~{dollars(R['ferri'])} "
        f"| Artcraft Chemicals (${PRICE_FERRI_PER_KG:.0f}/kg) |",
        f"| Unbleached cotton muslin, {MUSLIN_ROLL_W_IN}″ — {MUSLIN_ROLLS} × {MUSLIN_ROLL_YD}-yd bolts (~{MUSLIN_YARDS} yd) "
        f"| ~{dollars(muslin_cost())} | **~{dollars(muslin_cost())}** | ~{dollars(muslin_cost())} | Marshall Dry Goods (${MUSLIN_ROLL_PRICE:.2f}/bolt) |",
        f"| **Cyanotype total — 50 prints** | **~{dollars(L['section_total'],10)}** "
        f"| **~{dollars(S['section_total'],10)}** | **~{dollars(R['section_total'],10)}** | |",
    ]
    return "\n".join(rows)


def printmaking_scenario() -> tuple[int, int, int]:
    """The cost-breakdown line-7 scenario row + master §9 headline: Low=Lean / Mid=Std / High=Rich."""
    return (_r(by_key("lean")["section_total"], 10),
            _r(by_key("standard")["section_total"], 10),
            _r(by_key("rich")["section_total"], 10))


# ── Per-section line items (migrating in section by section; total is COMPUTED) ──
@dataclass(frozen=True)
class LineItem:
    label: str
    low: int
    mid: int
    high: int
    note: str = ""


def total(items: list[LineItem]) -> tuple[int, int, int]:
    return (sum(i.low for i in items), sum(i.mid for i in items), sum(i.high for i in items))


def point(label: str, cost: int, note: str = "") -> LineItem:
    """A single-value BOM item (low=mid=high) — for report BOMs that are point estimates."""
    return LineItem(label, cost, cost, cost, note)


# §6a Perimeter walkway — line items own the truth; the section total sums them (was hand-typed
# at $1,801/$2,186/$2,572, $25–35 low). Source: project-cost-breakdown.md §8 / generate_walkway_diagram.
WALKWAY = [
    LineItem("Molded GRP grating (American Grating cut-to-size)", 830, 940, 1050, "2026-07-23: PRIMARY American Grating public list ~$830 (2×3'×10' @ $415) + freight/cut band to $1,050; McNichols $1,700.51 held as secondary ceiling."),
    LineItem("GRP grating edge-seal kit (Fibergrate)", 40, 50, 60, "field-seal molded FRP cut edges (epoxy, not snap-trim)"),
    LineItem("Standard wall brackets, 5/16in steel plate (×11)", 112, 143, 175, "Near/far walls; 150mm vert × 300mm arm"),
    LineItem("Widened wall brackets, 3/8in steel plate (×5)", 84, 102, 134, "EP/battery/slit zone; 200mm vert × 500mm arm (X1052–3276)"),
    LineItem("Reinforcing plates, 3/8 + 1/2in flat bar, 8in high (×8 at 350mm, ×4 at 628mm behind the end pairs, one of them 10in high)", 376, 412, 449, "2026-12-26: thicker, sized for bending between the wall folds; priced per pound (+252/+252/+252). 2026-12-19: widened to span 2 corrugation crests (278mm pitch + 72mm crest) so WW4 always stitches 2 × 50mm on each (+77/+100/+124). Welded to wall exterior behind each bracket"),
    LineItem("M12×75 + M12×70 countersunk wall bolts + nuts + washers (×53) + WF4b leg-bolt split washers (×20)", 173, 173, 172, "2026-12-26: 32 fewer shim washers behind the 1/2in plates, M12 washers 5 → 4 packs (-6/-6/-6). 2026-12-25: the 13 bolts behind the folded cargo doors → M12×70 countersunk 91263A945; M12×75 11 → 9 packs, re-based shares (+4/+4/+4). 2026-12-20: fastener consolidation — M12×75 91280A734 shared (11 packs, 109) + nut/washer/split re-based on today's use (-9/-9/-9). 2026-12-18: +$15/+$15/+$14 (low/mid carry the registry's cent rounding) — shared-pack re-spread (the WF3 set now pays the shared rate, not its own packs) + 20 split-lock washers under the WF4b leg-bolt heads (were uncounted). 2026-12-11 shared packs: +$28 — share of whole M12 + floor-TEK + leg-bolt packs. 91280A732 $1.736 + plain nut 90591A181 $0.256 + 4 flat 91166A290 + split 91202A246 /bolt; 3 per std bracket (33) + 4 per widened (20). 2026-11-17: −$5 — nuts/split-washers 59→53 + flat washers 236→212 to match the corrected 53-bolt count (were left at the old 59-bolt count when the std-bracket count was corrected 13→11). 2026-09-07: → M12×70, the single standardized zinc wall length (was ×65 91280A728)."),
    LineItem("Wall-bolt crush sleeves, 1in OD × 0.188in DOM tube (9 ft → 65 sleeves, WF6)", 116, 116, 117, "2026-11-22: one per walkway wall through-bolt, cut to the measured corrugation hollow; McMaster 7767T236 $103.50/8 ft (registry walkway-wall-sleeve)"),
    LineItem("Transition bearing plates, 3/16in plate 54×500mm (×2)", 5, 8, 10, "Welded to arm top at width transitions"),
    LineItem("Right walkway cantilever frame (long + end beams), 2×1×0.120in steel (~5.4m)", 125, 139, 153, "#26 (2026-08-07): 2×⅞ non-stock → 2×1×0.120 (MetalsDepot $76.20/12ft = $6.35/ft; 2 sticks). The closed rectangle (2 long + 2 end beams). The 2 center arms are now a SEPARATE solid-bar line (a notched hollow tube opens into a weak channel). Old $28-40 was a guess for the non-stock section."),
    # The 2 center cantilever arms (solid 2×1 bar) + CJ end-plate hardware + half-lap screws are
    # IBC-owned (they mount on the IBC uprights) — moved to the "IBC stacking frame" aggregate in
    # WATER/§5 (reconciled 2026-08-19). ~$116/$125/$135 shifted from this section to §5.
    LineItem("Right walkway wall cleats, 8mm steel (×2)", 20, 28, 35, "Left corners — through-bolted to the wall"),
    LineItem("Combined corner plates, 10mm steel (×4 — interior + exterior pair per right corner)", 100, 130, 160, "2026-12-19: ×2 → ×4 — the exterior plate of each pair was missing (+50/+65/+80). Right corners — shared with the bottom film rail"),
    LineItem("WF3 wall bolts — 12× M12×75 91280A734 (shared) + nuts/washers", 32, 32, 32, "2026-12-26: M12 washers 5 → 4 packs, shares re-based (-1/-1/-1). 2026-12-25: M12×75 and washer shares re-based (88 bolts, 413 washers) (+1/+1/+1). 2026-12-20: fastener consolidation — all 12 on the one M12×75 SKU (the 91280A734 10-pack absorbed), re-based shares (-5/-5/-5). 2026-12-19: corner-plate bolts → M12×75 (+3). 2026-12-18: −$19 — WF3 20 → 12 bolts (2 per wall cleat + 4 per combined corner plate, as modeled) at the shared-pack rate (it had carried its own pack prices on top of the shared packs). 91280A732 + plain nut + 4 flat + split /bolt; wall cleats + combined plates (the 2 center arms bolt via the CJ end-plate — now in the IBC-frame §5 aggregate, −4 bolts)"),
    LineItem("Grating clip fixings — 28× zinc 8.8 M6×40 (91280A342) + M6 rivet nuts (2× 25-pack 95105A183) + M6 rivet-nut tool (96349A764)", 68, 67, 66, "2026-12-21: M6 rivet-nut tool firm 96349A764 $36.62 (+11/+1/-8). 2026-12-21: M6×40 clip screw firm 91280A342 $11.46/50 (+3/+1/-1). 2026-12-20: fastener consolidation — clip screws 18-8 → zinc 8.8 M6×40, est. $9–12/50 (−8.51/−5.51) (-9/-7/-6). 2026-12-20: clip screw firm 92314A673 $17.51/50 (+3/−5/−13). 2026-12-19: NEW — clips fix by M6 screw into a rivet nut in the closed-tube top wall; screws + tool SKU pending (+60/+77/+94)."),
    LineItem("316 SS hold-down clips (Fibergrate 710200 Type M2, Zoro 2 × 25-pack, 28 used)", 326, 326, 325, "2026-12-22: US Plastic 49307 36 × $11.27 → Zoro 710200/25 2 × $162.99 (−80/−80/−80). 2026-12-18m: 30 → 36 — one at each corner of every clipped grate piece (9 × 4), owner pick (+68; 406/405 = registry rounding). Near/far/right walkway GRP grating retention. 2026-12-11: firmed — 30 × $11.27 (was an est. $25–40 for 20)"),
    LineItem("Pipe cover over the near-arm crossing — 1/4in 304 plate (McMaster 8983K361) + 1/8in rubber + grip tape", 90, 100, 109, "2026-12-26: plate firm $74.09; rubber and tape estimated"),
    LineItem("Right-walkway beam locks (WF7) — 2× M6×40 (clip pack) + 2× M6×20 (91287A137, shared) into M6 rivet nuts", 1, 1, 0, "2026-12-21: flush backs on the pinhole wall — the shared M6×20 18-8 pack loses the shelf's 8 (38 → 30 used), shares re-spread (+1/+1/+1). 2026-12-21: screws consolidation — #12 × 2in pack retired — M6×40 from the clip pack, M6×20 from the spray pack + rivet nuts (-10/-10/-11). 2026-12-19: firm $11.24 — #5 point for the 11–13mm stack (+3/0/−3). 2026-12-18: new — one per wall cleat + combined corner plate (modeled, unregistered); SKU pending, est."),
    LineItem("Walkway finish — powder-coat batch share (room-side steel) + flat-black quart for the exterior plates + sub-plate + touch-up aerosol", 76, 126, 176, "2026-12-21: powder coat (0.5 of the one $100–300 batch with the IBC frame + film saddles) for the room-side walkway steel; exterior plates + sub-plate painted with the panel's Clean Metal Primer + 7776502 flat black (+1 qt), 7776830 touch-up can; the 7769830 rusty-metal primer line retires (+46/+86/+126). 2026-12-18: new — no finish was specified for the walkway steel; same products as ibcf-paint, est."),
    LineItem("Exterior wall-bolt sealant — walkway share (65 of 121 bolts, 2 polyurethane cartridges + primer)", 42, 43, 45, "2026-12-22: + Sikaflex primer share (McMaster 7442A31, $52.53, 1 bottle across the 121 wall bolts) (+28/+28/+28). 2026-12-21: Sikaflex-1a 6937T93 firm $14.12 × 2 (+4/+1/−1). 2026-12-19: 121-bolt share (−1/0/0). 2026-12-19: the film plane's 24 M12 wall bolts join the shared count (89 → 113), −3/−4/−4. 2026-12-18o: the 8 M16 stay wall bolts join the shared count (81 → 89), −2. 2026-12-18: new — weather-seal on every exterior M12 wall penetration; SKU pending, est."),
    LineItem("Left floor-leg cantilever brackets (×5)", 120, 140, 175, "2026-12-28: posts 1/4in wall, 4×2in under the 3 punch-out arms, a 1/4in top plate each (+45/+50/+60; the 4×2 tube $37.17/ft, the rest an estimate). 2026-12-27: foot 80mm wide + a 110×80mm rib each (+10/+10/+10, estimate). #26: 2×2×0.120in SHS posts + 2×1×0.120in arms (was 50×50×3 + 40×40×3) + foot plates; material firm MetalsDepot, fab deferred"),
    LineItem("Floor-anchor sub-plate (strongback) + self-drilling TEKs + leg bolts", 133, 179, 224, "2026-12-21: floor TEKs firm 90822A536 410 SS, 4 × $12.97/10 shared (+20/+17/+14). 2026-12-20: fastener consolidation — floor TEKs 410 SS → zinc, est. $10–15/25 (−19.93/−13.68) (-20/-16/-13). 2026-11-13: +$6 — floor-anchor self-driller re-sourced F14C325FDC → McMaster 90822A536 (#14×3½″ 410 SS, $12.97/pack of 10 = $1.30 ea, was $1.02; ×20 ≈ $26). 2026-11-07: +$7 — 20× M12×30 leg→plate bolts firmed to McMaster 91280A716 ($21.12/pack of 25 = $0.85 ea, was ~$0.50 est). 2026-10-12: #14 floor screws → one continuous self-tapped sub-plate. The 5 legs sit at ~one X (parallel to the members), so direct floor screws are a single coin-flip; the plate (~1,900×350×8 steel, material est $90–180) spans the door-end sill + first cross-members, #14×3½ TEKs (90822A536, ×20 ≈ $26) fix it down, 20× M12×30 leg→plate bolts into tapped bosses (≈ $10). Plate size/TEK count finalized on the acquired container (cross-member pitch not standardized — ISO 1496-1 caps ≤1,000mm)"),
    LineItem("Deck end seats, 2×1×0.120in tube × 160mm (×4)", 24, 36, 48, "2026-12-25: NEW — a support under each end of the near and far decks"),
    LineItem("Fabrication (brackets, cantilever frame, install)", 345, 488, 625, "11 std + 5 widened brackets, right cantilever frame, 5 left floor-leg brackets, install; bracket scope matches the walkway-report §10 all-in figures; trimmed to reconcile with the parts registry after the std-bracket count corrected 13→11 (3 near + 8 far) + M12 bolts firmed to real flat prices"),
]


# §5 Processing water system — the §5 sub-table is Low/High only; the scenario column needs Mid,
# computed here as the per-item midpoint. Line items own the truth (the hand-typed sub-table total
# $4,128/$6,201 and scenario $4,143/$5,180/$6,216 both drifted from the items, which sum to
# $4,063/$6,104). Source: project-cost-breakdown.md §6.
IBC_TOTES_COST = 4 * 150   # 4× reconditioned food-grade 1,000 L totes @ $150 firm (parts.py ibc-tote) — inside the Water storage line below
WATER = [
    LineItem("Tote top caps ×4 (Cary 26WA34 6in cap with two 2in NPT ports) + 4× CPP HMVMN20MM027 2in pressure/vacuum breathers (~1.6 psi, ~0.02 psi vacuum) with inside locknuts + dosing-hole stopper (McMaster 9277K33 10-pack)", 254, 254, 254, "2026-12-23: breathers Cary 26BX34 $152.74 → CPP HMVMN20MM027, $128.44 delivered for 4 ($32.11 ea landed) (−483/−483/−483). 2026-12-04: +$404/+$405/+$405 — breathers 5× Cary 26WA46 (4.0 psi, $41.31) → 4× Cary 26BX34 ($152.74), preset 1.0 psi pressure / 0.5 psi vacuum so a fill or draw-down can't bulge or pull in the bottle; no spare. 2026-11-30c: +$32/+$23/+$12 — breather locknuts firmed (4× McMaster 3185K117 2in nylon, $10.92). 2026-11-28c: −$8 — IBC-4 draws through its cap, so its 26WA41 plug is retired. 2026-11-28: +$218/$227/$238 — every tote breathes through a Cary 26WA46 pressure/vacuum vent in its bottle top (5 at the $41.31 qty-5 tier) held by a 2in NPSL locknut (SKU pending, $3–8 est); the stoppers stay only for the IBC-3 dosing hole. 2026-11-27d: −$8 — IBC-3 draws through its cap and vents through a drilled hole, so vent plugs 2→1. 2026-11-27b: +$16 — rubber stoppers close the Blue caps' ½in vent holes for transport (whole 10-pack: single-system part). 2026-11-27: −$16 — the Blue caps (IBC-1/2) carry a line in both ports and vent through a drilled hole, so vent plugs 4→2. 2026-11-26: new — every tote fills through its top cap and breathes through the vent plug; replaces the tote-wall vents BV-08–BV-11 ($86) and the outlet hose adapters ($60). Cary list price at qty 1."),
    LineItem("Water storage (4× IBC totes @ $150, 3× PP bulkhead fittings @ $21.14 ea, X1 fill tee)", 664, 664, 664, "2026-11-19: −$8/$14/$20 — IBC-2 low-level float switch dropped (not part of the design). 2026-11-17: +$8/$14/$20 — IBC-2 Blue-supply low-level float switch (float-switch-ibc2; named in §4.1, absent from the registry). 2026-07-23: IBC totes firm ~$150/ea (reconditioned food-grade SoCal). 2026-07-29 SS audit: 2\" bulkheads 304 SS $136.70 → PP ~$18-35 (plain water port, SS over-spec) −$330."),
    LineItem("X-port recess box (11 ga mild steel, welded into the sealed end wall; material — fab firmed at build)", 30, 45, 60, "2026-12-08: new — holds X1/X3/X4 inside the ISO envelope (xport-recess-box)"),
    LineItem("IBC stacking frame (RHS deep 4-leg box + 4 feet + floor-anchor sub-plate + 8 retaining bars (2/tote face) + 8 identical 2-bolt hangers + 8 backing plates + 4 weld-on lashing rings (top tier) + 4 end-wall D-ring plate sets (7/8 × 1-1/2in inside plate + 60×154×8 backing plate + 2× M12×90 + crush sleeves each) + 4× 2\" transport straps + 24 ¼in SBR friction pads + the 2 walkway center cantilever arms + CJ end/backing plates + crush sleeves + M12×90 + half-lap screws + 8 bar-end L-cleats + 16 wall-bolt crush sleeves + CJ nylocs + washers + 80 BC self-drillers + wall-bolt sealant + the upper totes' corner tubes + clamps + strap edge protectors + fab)", 2470, 2769, 3104, "2026-12-27: half-lap screws M5×25 no longer share their pack with the film guides (+9/+9/+9). 2026-12-26: upper totes' cut cage corners + strap edge protectors (+66/+80/+93). 2026-12-26: 48 screws hold the front-bar cleats to the uprights, no weld (+15/+20/+25). 2026-12-26: M12 washers 5 → 4 packs, shares re-based (-1/-1/-1). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): 2 × 2 × 0.120in sticks #10343 $232.01 (was $304.86) + 2 × 1 × 0.120in front-bar sticks #10125 $178.80 (was $283.29) (−355/−355/−355). 2026-12-22: end-wall bolts → 91280A739 partially threaded, 2 packs of 5 at $11.12 (was 1 × 91280A770 at $18.64, a pack of 5 not 10) (+4/+4/+4). 2026-12-22: wall-hanger backings → one 5/16 × 2-1/2in × 6 ft flat bar (est.) (−2/−4/−6). 2026-12-22: end-wall D-ring plate bar firm, Metal Supermarkets 1 × 1-1/2in × 3 ft $116.93 (+22/−2/−25). 2026-12-22: front bars 2 × ¾ → 2 × 1 × 0.120 on 1/4in packers (ibcf-bar-packer, cleat legs 5/16 × 1in); end-wall D-ring plates 7/8 → 1 × 1-1/2in (Metal Supermarkets $94.52/2 ft; 26in needed) with M12×100 (bolt-m12x100), the front rail on its own 3/4 × 1-1/2in bar (ibcf-front-rail) (+92/+119/+145). 2026-12-22: Metal Supermarkets' 240in max — the 2×2 and 2 × ¾ tube bought as 2 + 2 × 20 ft sticks (−122/−113); end-wall backing 5/16 × 2-1/2in flat bar, feet 1/2 × 4in flat bar, bar cleats 5/16 × 3/4in bar + 12 × 24in plate (+32) (−203/−203/−203). 2026-12-22: + Sikaflex primer share (McMaster 7442A31, $52.53, 1 bottle across the 121 wall bolts), 24 of 121 bolts (+10/+10/+10). 2026-12-21: end-wall 7/8 × 1-1/2in bar 2 → 3 ft, the narrowed front rail cut from it (ibcf-front-rail retired) (+5/+6/+8). 2026-12-21: frame finish → powder coat (0.4 of the one batch; paint fallback if it doesn't fit the oven), ibcf-paint (7769830 rusty-metal primer) retired (+10/+40/+70). 2026-12-21: frame tube re-priced at the hinged-panel / door-frame retail $/ft (2×2 $15.24, 2×¾ at the 2×1 $14.16) × 2 × 24 ft each, pending the one bulk 0.120-tube quote; the $1.50–2.50/ft 'bulk' figure was never a quote (+1291/+1261/+1231). 2026-12-21: the #12 drilling-screw packs 1 → 2 (the ceiling trunk's 11 rail screws), re-spread across the 52 used (+6/+6/+6). 2026-12-21: wall-bolt sealant share firm, Sikaflex-1a (0/0/−2). 2026-12-21: screws consolidation — #12 drilling-screw pack re-spread (-1/-1/-1). 2026-12-21: floor TEKs firm 90822A536; front-bar cleat screws stay 90822A580 $12.26/50 (+19/+15/+12). 2026-12-20: fastener consolidation — M12×75 wall bolts (−1.30), CJ nyloc → plain nut + split (−10.08), M5×25 half-lap screws from the film pack (−8.47), floor TEKs + BC drilling screws → zinc, est. (−19.90/−13.55), nut/washer re-spread (-41/-37/-34). 2026-12-20: front-bar cleat screws firm 90822A580 $12.26/50 (+5/+1/−2). 2026-12-19: corridor end-wall D-rings to Z1280 with the same plate joint; inside plate 5/8 → 7/8in (off-axis pull check); 2nd M12×90 pack, 4 ft sleeve stock (+58/+48/+73). 2026-12-19: −4 lash rings (bottom tier carries no strap); side-gap end-wall D-rings through-bolted on inside + backing plates (option B) (0/+7/+14). 2026-12-19: +4 end-wall D-rings 3028T31 for the tote straps (+$20); CJ sleeves cut from the wall-sleeve stock (−3/−6) (+17/+14/+14). 2026-12-19: friction mat → ¼in SBR pads, 2 ft of McMaster 8634K14 $64.10 (was the ¾in MATT1006 stall mat $58.98) (+5/+5/+5). 2026-12-19: CJ bolt M12×90 91280A737 $20.86 firm (+3/0/−3). 2026-12-19: half-lap hold-down screws firm 92125A216 $12.71/50 (+7/+5/+3). 2026-12-19: front-bar cleats screwed (32 self-drillers) — the 16 BC M12×65 18-8 bolts, 18-8 washers + nylocs, backing plates and anti-seize removed; bar → 2×¾×0.120; CJ bolt → M12×90 est. (−74/−80/−86). 2026-12-19: M12 18-8 nylocs firm — 93625A400 2 × $7.75 (−4/−14/−24). 2026-12-19: wall-bolt sealant share re-spread over 113 bolts (16 of 113; −1/−1/−1). 2026-12-18o: wall-bolt sealant share re-spread over 89 bolts (16 of 89; 0/0/−1). 2026-12-18: +49/+70/+91 — parts-coverage audit: BC-C/BC-W 18-8 M12 nylocs ×16 + 18-8 flat washers ×32 (93475A290) + anti-seize, CJ zinc nylocs (94645A230 10-pack) + 8 more zinc flat washers, wall-bolt sealant share (16 of 81 bolts); half-lap screws 316 93395A313 → 18-8 M5×25 (est. $6–10); ibcf-rhs split into the 2×2 SHS + 50×20×3 RHS lines (same band); shared M12 packs re-spread once the right-walkway set stopped carrying its own pack rates. 2026-12-15: +7/+6/+7 — half-lap hold-down → 1 pack of 25 McMaster 93395A313 M5×25 316 flat-heads $9.73 (was a 4-screw share of the TEK pack). 2026-12-14: cut list follows the 3D — 16 L-cleats (8 wall-end added) + narrowed front rail. 2026-12-11 shared packs: +$32/+$12/−$8 — share of whole M12 + TEK + foot-bolt packs; anti-slip mat → one Home Depot MATT1006 stall mat cut into runner strips ($58.98, was 4× $10–20 Uline). 2026-12-11 pack audit: +$12 — M12×65 SS (4× 5-pack) + M12×100 (5-pack) whole. 2026-11-25: −$23/−$33/−$43 — feet → corridor-only: each foot plate runs from the upright's tote-side face inboard (150×101, a 50mm corridor tab carrying 2 bolts) and the sub-plate spans only between the uprights (~600×270×8, was ~650×450×8, material $25–50 was $40–85) so nothing sits under a bottom-tote pallet; foot→plate bolts 16→8 + 8 fewer split-locks. 2026-11-22: +$39 — 3 ft of McMaster 7767T236 1in × 0.188 DOM tube ($103.50/8 ft) cut into 16 crush sleeves for the WH wall-hanger bolts (ibc-wall-sleeve). 2026-11-17: +$6/$13/$20 — 8 front-bar L-cleat angles (ibcf-bar-cleat; the bar seat, in the §3.7 cut list + Plate Schedule Sheet 2, but only its nut-backing plate was itemized). 2026-11-13: +$3 — IBC floor-anchor self-driller re-sourced F14C325FDC → McMaster 90822A536 (#14×3½″ 410 SS, $1.30 ea, was $1.02; ×12 ≈ $16). 2026-11-07: +$5 — 16× M12×30 foot→plate bolts (J1b) firmed to McMaster 91280A716 ($21.12/pack of 25 = $0.85 ea, was ~$0.50 est). 2026-10-12: +$46/$68/$90 vs the original self-driller feet — J1 floor anchoring redesigned to a self-tapped sub-plate (strongback): one steel plate spanning the cross-members the 4 feet cross, #14×3¼ TEKs (F14C325FDC) into the members (J1a) + M12×30 foot→plate bolts into tapped bosses (J1b), replacing the floor through-bolt — container-floor cross-members aren't standardized (ISO 1496-1 caps them ≤1,000mm apart), so a member can't be guaranteed under each foot bolt; plate size/TEK count finalized on the acquired container. 2026-10-01: M12×100 (J6) SKU firmed — McMaster 91280A770 $18.64/5-pack ($3.73 ea, was est $1.9–2.4) +$7/$6. 2026-09-07: half-lap hold-down TEK firmed (4× 90822A620 + 4× 92141A223 washers = $2.60, was est $2–4). 2026-08-19: +$116/$125/$135 — the IBC-owned walkway center arms + J6 connection reconciled here from walkway §6a (they mount on the IBC uprights). 2026-08-18b: +$10/$20 — 16 L-cleat nut backing plates (8 J2 + 8 J7). 2026-08-18: −16 — J2 cleat → L-angle + 1 horizontal bolt. Earlier cost history: RELEASE.md + git log."),
    LineItem("Pumps and accumulators (P-01..P-05 + ACC-01 + ACC-02; mount bracket ships with each pump)", 572, 572, 572, "2026-08-04: 2nd accumulator ACC-02 added (recycle-spray damper on the filter skid, SeaFlo 0.75L $35.99) +$36. 2026-07-27: 5× Shurflo 2088 consolidated → 1 line, firm $100 ea (Amazon B00C1M6B1C, was $80–89). 2026-07-31: shurflo-bracket retired — integral to the 2088 pump (−$50)"),
    LineItem("Corridor plumbing panel structure (23/32\" exterior ply backing + drain-riser spine, pump-mount shirt, mount brackets + fasteners, #8 pump-foot + spacer-block screws + finishing washers)", 121, 119, 116, "2026-12-21: P-04 #8 × 1in wood screws 90031A199 $14.72/100 firm (+9/+7/+5). 2026-12-21: screws consolidation — #10 × 3/4 + #10 × 2-1/2 packs retired onto the #14 P-clip + #8 packs (−18.2) (-18/-18/-18). 2026-12-20: fastener consolidation — pump-to-shirt #8×1 316 screws → zinc #8×1-1/4 from the 90031A201 pack (−13.48), rounding (-14/-14/-14). 2026-12-20c: washers firm 90333A009 $6.79/100 (+2/0/−2). 2026-12-20b: pump screws 93360A245 $18.18/50 firm + #8 finishing washers est. (+15/+14/+13). 2026-12-20: + pump-to-shirt #8 wood screws + washers (16, est., +8/+11/+14). 2026-12-19: panel-mount wood screws firm — 90294A245 + 90294A255 $20.22 (was est. $10–11), +10/+10/+10. 2026-12-18: +$40 — the 60in 1×1×3/16 bracket-angle stick (Metal Supermarkets $40.06) moved here from the walkway (its 192in grating-bearer stick was an orphan — the right deck's clips land on the rectangle beams). 2026-11-30k: +$29 — 2nd SYP sheet: the rear backing board now runs up to the rear frame rail (busbar on its front face) and the far-hi Blue valve-station board joins the cut list, pushing the SYP nest from 3 to 4 sheets. 2026-11-23: −$30 — the shirt no longer buys its own sheet; with the cooler base on the UV-white sheet, every SYP piece nests on 3 sheets (Plywood Cut Sheets). 2026-11-20: −$15/$26/$39 — the 6 rear-panel brackets are cut from the walkway 1×1×3/16 angle (cost carried in the walkway line). 2026-07-23: both ply parts firm 23/32\" RTD $29.30 (Home Depot); shirt confirmed 3/4\" (5× Shurflo 2088, ~6.5 kg — no need for 1\"). Brackets $25-50 est."),
    LineItem("Pinhole-wall filter-skid backing ply (23/32\" exterior, pieced from 2 sheets)", 58, 58, 58, "2026-08-05: F1-F3 filters + P-04/SV-02/DV-02 skid row + ACC-02 lag-screw to a ~1795×1440 backing that exceeds a single 4×8 sheet 1219mm width — 2× $29.30 (Home Depot 303564747, same SKU as the corridor panels). Previously uncosted."),
    LineItem("Under-walkway pipe-ribbon supports (4× welded cross-braces)", 18, 18, 18, "2026-12-15: −$10 — no ribbon clips (the lines rest on the braces, the grating caps them); braces cut 143mm, centered in the 143.4 gap. 2026-12-14: 4 braces butted between the beams → 1× 3ft bar. 2026-12-11 pack audit: +$2 — the 20-pack of clips whole. 2026-07-27: cross-brace bar firm — McMaster 6775T373 25×3mm×3ft $17.57 ×2 (4 braces cut from 2 bars). 2026-07-31: cushioned ½\" pipe clips firm Amazon B01HPE188Q 20-pack $9.99 ($0.50/ea) — line now firm"),
    LineItem("Pump-run support boards + L-brackets + P-clips + bracket screws + SP1 board screws + P-clip screws (#29 — corridor side boards, spine, skid, Blue valve station)", 136, 136, 135, "2026-12-28: a snap clip CLIC-005 on the tray-sump suction, $3.99 (+4/+4/+4). 2026-12-28: hoses take no clips: loop clamps 5 → 4 packs, spacer washers 3 → 2, #14 screws 3 → 2 packs (−32/−32/−32). 2026-12-27: side-board screws on their own 25-pack (+3/+3/+3). 2026-12-26: shared #14 screw packs spread wider (-1/-1/-1). 2026-12-26: third #14 screw pack, shares re-based (+8/+8/+8). 2026-12-26: clip-screw shares re-based, 12 fewer in the fascia (+1/+1/+1). 2026-12-25: clip-screw, nut and washer shares re-based (-3/-3/-3). 2026-12-25: side-board L-brackets on 1-1/4 × 1-1/4 × 3/16in angle, Online Metals #9909 $13.45 per 36in (+14/+14/+14, rounded). 2026-12-21: screws consolidation — P-clip pack shared with the brackets, Fan-B plate + cable clips; SP1 M6×25 → M6×20 from the film clevis pack (−7.2) (-8/-8/-8). 2026-12-21: SP2 screws stay 92485A705 2 × $8.89/25; P-clip screws firm 90190A313 2 × $13.89/100 (+20/+14/+8). 2026-12-20: fastener consolidation — SP2 thread-cutting screws → zinc est. (−9.78/−5.78), P-clip #12 + washer → #14 zinc est. (−12/−24), SP1 onto the film M6×25 FH pack (−0.21) (-22/-26/-30). 2026-12-19: SP1 M6×25 flat heads firm 91263A840 $7.06/50 (+2/0/−3). 2026-12-19: inch → metric fasteners. SP1 tee-nuts moved to the ply-mount tee-nut line (−6/−8/−12). 2026-12-19: SP1 → M6 flat heads + M6 pronged tee-nuts (16), 1/4-20 tee-nuts 16 → 12 packs (+1/+3/+7). 2026-12-19: P-clip screws #14 → #12 + #12 flat washer, 2× 100-packs of each (+12/+16/+20). 2026-12-18c: +24/+32/+40 — SP1 16× 1/4-20 × 1in flat-head machine screws (est. $4–9) + #14 × 3/4in pan-head P-clip screws ×123 (2× 100-pack, est. $18–30), both SKU pending; +$2/+$1 registry cent rounding. 2026-12-18b: bracket screws firm — McMaster 92485A705 1/4 × 3/4in flat-head thread-cutting, 2× $8.89/25. 2026-12-18: bracket screws → flat-head CSK. 2026-12-14: four side boards (far-upper added) → 16 L-brackets + 32 TEK screws (shared 2-pack now split over 37). 2026-12-11 shared packs: +$9 — share of whole TEK-screw packs. 2026-12-07: −$6 — rear-panel brackets welded (RP2/W7), 12 fewer #14 TEK screws. 2026-12-07: −$15 — the tray-sump suction is 1/2in Sch40 on the standard clips; the 1in clip pack goes. 6-12-07: +$6 — nylon clip-spacer washers 2→3× 90295A218 25-pack (53: the lower drain-riser spine's flush clips). 2026-12-06: +$15 — 1/2in clips 4→5× 3225T27 25-pack (109 clips: mouth spine, near-board extension, X1 riser, corridor-drop and F1-feed clips). 2026-11-30o: +$12 — the 1.2-3.2mm ply shims under 32 clips become nylon washers (McMaster 90295A218, 41 off, 2× $5.88/25). 2026-11-30l: −$30 — all-1/2in: clips 4× 3225T27 25-pack on 1/2in, 1× 3225T34 10-pack for the tray-sump hose + filter-skid stubs. 2026-11-30h: −$1 — clips re-split from the drawn clamps: 73 on 1/2in (3× 3225T27 25-pack), 31 on 1in incl. the 1.29in-OD tray-sump hose (4× 3225T34 10-pack). 2026-11-30f: +$59/+$37/+$16 — pipe clips firmed at McMaster by pipe size (304 SS / EPDM loop clamps): 4× 25-pack 3225T27 7/8in for the 76 on 1/2in lines, 3× 10-pack 3225T34 1-1/4in for the 29 on 1in lines, 1× 5-pack 3225T251 1-1/8in for the 4 on the 3/4in TAP-01 branch ($117.72, was 107 × $0.55–0.95 est). 2026-11-27d: +$2/$3/$4 — P-clips 103→107 (the IBC-3 draw riser on the near board). 2026-11-27: +$9/$12/$15 — P-clips 87→103 (Blue valve station: 17 clips below/above BV-12/13/16/17 + risers + X1 drop; the Blue#1→P-01 suction loop-back clip retired). 2026-11-20: −$12/$18/$24 — the L-brackets are cut from the walkway 1×1×3/16 angle (cost carried in the walkway line). 2026-10-04: +$1/$2/$2 — P-clips 85→87 (corridor blue frame clips: the Blue#1→P-01 suction loop-back + the ACC-01→spray-bar trunk crossing the corridor mouth, each clamped to an IBC frame upright). 2026-10-03c: +$3/$5/$6 — P-clips 80→86 (drain-riser spine extended ~220mm toward the sealed end wall → 6 clips on the P-05→X3/P-03→X4 end-port runs + drop). 2026-10-03b: +$19/$26/$32 — P-clips 46→80 (pinhole-panel audit). 2026-10-03: +$4/$5/$7 — P-clips 39→46 (far+near-lower each gained a 3rd clamp row on the raised corridor boards, +2 straddling the P-01 suction valve). 2026-09-07: TEK screws firmed — 36× #14×1 HWH 410-SS self-drilling TEK, McMaster 90822A620 $12.88/25 = $18.55 firm (was est $11–20). 2026-08-15: +$11/$20 — 36× #14 self-drilling TEK screws (bracket→post, J8+J9; the corridor-panel + pipe-run L-brackets are now TEK-screwed to the posts, no weld). 2026-08-08 (#29): 3 ply side support boards (far + near-lower + near-upper, cut from the corridor 4×8 sheet — no added ply cost) + 12 steel L-brackets (side-post inner faces, material est.) + 46 cushioned 3/4\" P-clips (corridor 24 + spine 10 + skid 12). Fab (cut) deferred to blueprint; clips/bracket material est."),
    LineItem("Filter skid (3× Big Blue 4.5×20 separate housings on mounting brackets + cartridges)", 574, 583, 590, "2026-12-25: 18 M6 weld studs + nuts for the filter board, spine cleat screws (+22/+30/+37). 2026-12-19: Ø18 oversized washers 91100A150 $8.40/100 (was Ø12 91166A250 $3.06) (+6/+6/+6). 2026-12-19: M6×60 pan heads 92005A450 $14.81/50 + M6 washers 91166A250 $3.06/100 firm (+14/+12/+9). 2026-12-19: inch → metric fasteners. filter screws M6×60 + M6 washers, SKU pending (−13/−11/−9). 2026-12-11 pack audit: +$15 — filter machine screws (100-pack) + washers (50-pack) whole. 2026-11-23: brackets → 3× FM25W-KIT, Fresh Water Systems $11.95 ea (the bracket-only 244718 is no longer listed). 2026-08-07 (#30): filter lag screws replaced by machine-screw + back-face tee-nut joint — that hardware moved to the 'Captive tee-nut ply-mount hardware' line below (−$14 lag out of here). 2026-07-22: U-bracket retired. 2026-07-25: housing standoff spacers → plywood offcuts. 2026-07-27: skid frame → 3× Pentair 150061 zinc single-housing brackets $10.50 (was the $116.76 McMaster angle − $85). 2026-07-29: housings, cartridges, brackets, offcut standoffs all firm."),
    LineItem("Captive tee-nut ply-mount hardware (#30 — M6 pronged tee-nuts incl. the SP1 16 + M6 machine screws + washers, all ply interfaces)", 82, 84, 87, "2026-12-25: accumulator band clamps firm, McMaster 45945K37 2 × $13.73 (+21/+18/+15). 2026-12-22: #8 × 2in skid-block screws sourced, McMaster 90031A205 $21.17/100 (+11/+8/+5). 2026-12-22: skid mounts — SV-02 / 3W-DV-02 / ACC-02 ply blocks back-screwed (#8 × 2in, est. pack), both accumulators on worm-drive band clamps (2), 2 more loop clamps on DV-02's pipes; M6×25 joints 12 → 4 (+14/+20/+26). 2026-12-22: filter screws sourced, McMaster 92005A444 M6 × 45 $15.56/50 (+3/+1/−1). 2026-12-21: flush backs on the pinhole wall — filter screws M6×60 → ×50 (est. pack $12–16, part no. to confirm), P-04 feet on #8 × 1in (est. $6–10/100), #8 × 1-1/4in pack re-spread 67 → 63 (+3/+7/+11). 2026-12-21: screws consolidation — tee-nuts recounted, 38 drawn → one 50-pack (−15.54); M6×25 pan re-spread (−1.28) (-17/-17/-17). 2026-12-20: fastener consolidation — phantom pump-shirt M6 joints removed; M6×25 pan pack shared with the pinhole plate (−1.14) (-1/-1/-1). 2026-12-19: M6×25 pan heads firm 92005A430 $9.69/50 (+5/+2/0). 2026-12-19: M6 tee-nuts firm 98965A320 2 × $15.54/50 (+12/+2/−7). 2026-12-19: inch → metric fasteners. 1/4-20 Home Depot tee-nuts + screws → M6, SKU pending (−12/+1/+13). 2026-12-18: +$6 — tee-nuts 12 → 16 4-packs (+16 for the side-board SP1 joints). 2026-08-07 (#30): every REMOVABLE ply-mount joint converts from a wood/lag screw to a machine screw into a back-face 4-prong tee-nut (re-torqueable, no thread-strip). Home Depot/McMaster: tnut-quarter 825001 $1.57/4pk ×12 + panel-machine-screws ¼-20×1\" 826771 $1.57/4pk ×10 + filter-machine-screws ¼-20×2½\" 90272A552 $9.93/100 ×8 + filter-washer 90850A100 $7.47/50 ×8. Interfaces: skid row, ACC-01/02, 5× pump shirt, valve brackets, EP, shelf, Fan-B band, 3× filter housings. 2026-09-07: 5/16 tee-nut retired — filter mount folded into the 1/4-20 ply-mount standard (bracket ear passes 5/16, so 1/4 + washer clamps); filter screw SKU firmed (was $1.57 placeholder → $0.10/ea)."),
    LineItem("Valves and fittings (all 1/2in: BV ball valves incl. Blue station BV-12/13/16/17 + bottom-tier outlet shutoffs BV-14/15, CV-1 + CV-2/CV-3, SV-01 + SV-02 taps, PVC slip tees/elbows/couplings/transition adapters, 3× X-port camlock dust caps, the pressure gauge before F-01 and its tee)", 658, 658, 658, "2026-12-28: the two service unions and their four male adapters dropped, every pump and the filters come off at a hose (-13/-13/-13). 2026-12-28: pressure gauge G20-BD60-4CB $12.00 and a 402-072 tee $1.40 (+14/+14/+14). 2026-12-28: hoses replace the short legs: 90° elbows 139 → 61, 45° 14 → 11, male adapters 54 → 44, female adapters 4 → 21 (-55/-55/-55). 2026-12-27: 45° elbows 8 → 14, 90° elbows 145 → 139 (-1). 2026-12-26: 1/2in tees 10 → 6 (5 in the design + 1 spare; -4/-4/-4). 2026-12-26: 16 fewer 90° elbows, 8 + 8 Spears 45° elbows for the pipes' step over the walkway arm (-1/-1/-1). 2026-12-07: +$4 — tray-sump suction in 1/2in Sch40: 5 elbows + the foot-valve male adapter. 6-12-07: −$2 — the X1 drop's two 45° elbows dropped (the crossing rests on the far-upper board and steps onto the valve-station plane with 90° elbows). 2026-11-30n: +$3 — 4 more 1/2in elbows for the BV-03 stand-off jog. 2026-11-30m: ±$1 — 1/2in 45° elbow firmed (Charlotte PVC023090600HD, Home Depot $1.36 ×2). 2026-11-30l: −$84/−$82 — all-1/2in water lines: 6× 1in 367G78 → SMC PVC250, CV-1 → SMC 685 1/2in, 1in reducers/elbows/tees/adapters and the SV-01 reducing adapters out; 1/2in elbows recounted from the model (153), tees 10, male adapters 47; a 2nd 1in×1/2in bushing-reducer at F3 OUT. 2026-11-30j: −$55 — CV-1 → McMaster 45275K44 1in swing check ($26.72, was the 4721K15 true-union ball check $81.62). 2026-11-30e: +$8 — 4880K001 1in×1/2in reducers 3→7 (the 1in tote draws step down at the four pump suctions, the recycle and waste-merge cap lines step up to 1in, the filtered line steps down after SV-01 instead of at 3W-DV-01). 2026-11-30d: −$1/±$0/±$0 — 3W-DV-01's three ½in male adapters → McMaster 4880K61 ($0.57, was Charlotte $0.79). 2026-11-30c: +$27/+$10/−$3 — X-port dust caps firmed (3× McMaster 5535K44 2in PP female cam-and-groove cap, $16.53), 1in 45° elbows firmed (2× Charlotte PVC023091000HD, $1.83) and PTFE tape → one Harvey 178523 5-pack ($2.36, was 4 rolls × $2). 2026-11-30b: +$4/+$1/−$2 — SV-02 female adapters firmed (2× McMaster 4880K81, $0.71) and the ¼in sample spouts firmed (2× McMaster 9173K31 ¼in Sch80 NPT male × plain 2in, $3.48). 2026-11-30: +$1/−$2/−$6 — reducers firmed at McMaster: 3W-DV-01 on 3× 4880K001 1in×½in socket reducers ($1.91, then a ½in stub and male adapter), SV-01 on 2× 4880K083 1in socket × ½in FNPT adapters ($1.30); the 5 estimated reducing bushings and 2 of the 4 ½in female adapters go. 2026-11-29g: −$5/±$0/+$5 — SV-01/SV-02 → McMaster 3525N13 in-line sampling valves ($13.42, was $19.26) + ¼in spouts, ½in female adapters and 2 more reducing bushings (SKU pending). 2026-11-29f: −$34/−$32/−$31 — 3W-DV-01 → the ½in SMC 639 (US Plastic 22365 $25.67, was an unverified 1in $61.31) on 3× 1in×½in reducing bushings (SKU pending, $1–2 est); ½in adapters +3, 1in adapters −3. 2026-11-29e: −$107 — SMC valves with drawings: 6× ½in BV → PVC250-8F8F-B-BRKT (US Plastic 22136 $20.60, was Grainger 803HZ1 $23.64), 3W-DV-02 + BV-05 → SMC 639 (US Plastic 22365 $25.67, was $23.99), CV-2/CV-3 → SMC 685 (US Plastic 22210 $11.07, was McMaster 4721K13 $57.38). 2026-11-29c: +$152/+$143/+$133 — check valves → McMaster PVC true-union ball checks with drawings: CV-1 4721K15 $81.62 (was US Plastic 31415 $23.66), CV-2/CV-3 4721K13 $57.38 ea (was $10–20 est). 2026-11-29b: −$79/−$80/−$80 — 6× 1in valves → Grainger 367G78 $36.16 (was US Plastic V100FP $49.45). 2026-11-29: −$3 — 6× Grainger 803HZ1 re-priced $24.14 → $23.64. 2026-11-28c: +$2 — 1in elbows 32→33 (IBC-4 dip-tube draw). 2026-11-28: +$3 — 1in elbows 30→32 (the P-05 lead lifts over the Blue trunk drop). 2026-11-27d: +$11 — 1in elbows 23→30 (the IBC-3 dip-tube draw). 2026-11-27: +$140/$141/$143 — Blue cap lines (C2): V100FP 4→6 (BV-16/BV-17 fill, +$99), 1in elbows 4→23 + 2× 1in 45° (BV-16 offset, est), 1in tees 3→4 (X1 fill tee back + draw tee), 1in slip×MNPT adapters 26→32. 2026-11-26c: −$2 — X1 fill tee dropped (X1 fills IBC-2 only). 2026-11-26: −$124 — Blue equalization tie dropped (the shared outlet manifold levels the two Blue totes, −$25); 1in V100FP valves 6→4, now the tote outlet shutoffs BV-12–BV-15 (−$99). 2026-11-20: +$18/$32/$45 — 3× 2\" camlock dust caps for X1/X3/X4 (SKU pending, $6–15 ea est). 2026-11-18b: +$20/$30/$40 — CV-2 + CV-3 ½\" check valves on the two waste legs into the IBC-4 merge (SKU pending). 2026-11-18: −$4 — X1 fill 4-way cross ($5.99) → a 4th 1\" slip tee ($2.13); the recycle no longer joins Blue. 2026-08-07: BV-05 selector = a 2nd 1/2\" 3-way divert #22365 (+$24) + a 2-way on/off (replaces the 3/4\" L-port). 2-way BVs re-sourced Banjo V050FP → Grainger 803HZ1 $24.14 (was US Plastic $44.27), −$121 across 6. BV-05 spray selector still a 2-way placeholder (real 3/4\" 3-way L-port V075BL price TBC). 2026-08-04: +2× ½\" adapters for ACC-02's inline IN+OUT landings (+$2). 2026-07-27: Banjo valves/tees/elbows/3-ways sourced firm at US Plastic. 1\" PVC slip tees (PVC024001000HD $2.13) + elbows (PVC023001000HD $1.52) + slip×NPT transition adapters (PVC021090600HD $0.79/PVC021091000HD $1.16) firm at Home Depot; filter-jumper bundle retired into itemized pipe/elbows/adapters. 2026-07-28: transition-adapter P&ID takeoff — ½\" 18→22, 1\" 22→26 (+$8). 2026-07-29: the S60×6 IBC-tote adapters moved to their own 'IBC tote flexible connections' line (below); line firmed"),
    LineItem("IBC tote connections (11× 2in MNPT×1/2in FNPT bushings — 8 tote-cap ports + the X1/X3/X4 bulkheads, 4× CPP 2in NPS outlet dust caps, 34× M / 16× F hose barbs for every hose of the water system, 8 threaded cap elbows; 4 male adapters + a pipe tap for the dip tubes)", 313, 313, 313, "2026-12-24: outlet caps Snyder GEM $42.76 → CPP 2BC20N024 $4.91, totes ordered with an outlet valve (−151/−151/−151). 2026-12-28: barbs for every hose, 8 → 34 male and 8 → 16 female, 8 cap elbows, the #20 clamps dropped (+48/+48/+48). 2026-12-27: +$12 — dip tubes hang from male adapters under tapped bushings (4 adapters, a 1/2-14 NPT tap). 2026-11-30l: +$46 — all-1/2in: bushings → McMaster 4596K437 2in×1/2in ($12.93, ×11 incl. the 3 bulkhead ports), barbs → McMaster 48315K91 M ($1.63) / 48315K98 F ($4.83). 2026-11-30i: +$3 — flex-jumper hose clamps → 16× Everbilt 6720595 3/4–1-3/4in (Home Depot $2.48 ea; the Apollo #12 is discontinued and too small for the 1.29in hose). 2026-11-30c: +$70 — top-cap bushings firmed (8× Charlotte PVC 08200 4400 2in×1in Sch80 MPT×FPT, Home Depot $13.74, was $5 est). 2026-11-28c: +$24 — IBC-4 draws through its top cap (dip tube): +1 cap bushing, its outlet capped as a clean-out (+1 Snyder GEM), Cary 26WN2H retired. 2026-11-27d: +$23 — IBC-3 draws through its top cap (dip tube): +1 cap bushing, its outlet capped as a clean-out (+1 Snyder GEM), −1 Cary 26WN2H. 2026-11-27c: +$7 — outlet adapter → Cary 26WN2H (CPP HMFNHR/7520M/027, dimensioned drawing, gasket included, $24.31 ×2), replacing the CPP HMFN1020M027 (no published length; min 5) + separate gaskets. 2026-11-27: +$104 — Blue totes fill and draw through the cap (C2): bushings 3→6, barb pairs 7→8, outlet gaskets 5→3; top-tier outlets capped with 2× Snyder GEM 34700795 ($42.76 ea). 2026-11-26c: −$22 — outlet adapter firmed: CPP HMFN1020M027 Easy Seal ($7.79, min 5) + PE gaskets ($0.83), its 1in male NPT takes the shutoff directly (close nipples dropped); X1 fills IBC-2 only, so IBC-1's cap needs no inflow fitting (−1 bushing, −1 barb pair). 2026-11-26b: +$28 — the outlet is 2in NPS male (tote spec): 4 outlet bushings → 4 NPS-female × 1in NPT adapters (est $12). 2026-11-26: −$75 — totes fill through the top cap and drain through a threaded 2in NPT outlet: the 7 tote-wall bulkheads and the IBC-4 GHT elbow go; 8 reducing bushings + 4 close nipples added (est); barbs 9M/10F → 8/8, clamps 3→2 packs. Earlier history: RELEASE.md + git log."),
    LineItem("Hoses (#29 — 25 hoses at the pumps, accumulators, filters and tote caps: 50ft of 5/8in wire-reinforced PVC, 13 swivel elbows, 50 SS clamps)", 280, 280, 280, "2026-12-28: 50ft of wire-reinforced hose, 13 swivel elbows and 50 clamps replace the braided jumpers and their couplings (+213/+213/+213). 2026-11-30l: +$12 — 2 more 6ft braided lengths (60703) for the 8 tote-cap flex jumpers, now 1/2in. 2026-08-07 (#29): extend vibration-isolation flex to the discharge side of every pump (was inlet-only) — 9 ½\" braided jumpers (P-04 suction is the 1\" tray hose). Firm: braided-hose 60703 3rd 6ft length $5.94 + Rain Bird BC50-20 barb couplings $12.48/20pk + Everbilt 671255E SS clamps $17.98/10pk ×2. Base 2 braided lengths carried in the existing fittings bundle."),
    LineItem("Pipe (PVC Sch-40 — spray bar + ½\" runs + the 1\" filter-skid inter-stage, firm at Home Depot)", 82, 82, 82, "2026-12-28: ½in sticks 24 → 14, hoses in place of the short legs (-48/-48/-48). 2026-12-11 reconcile: +$4 — ½in +2 sticks for the Blue supply trunk (5.5m, was costed nowhere), ¾in 2 → 1 stick (TAP-01 branch 1.45m only). 2026-12-07: +$5 — 1/2in sticks 21→22 (tray-sump suction). 6-11-30l: −$31 — all-1/2in: ½\" 13→21 sticks (67.9m from the model + offcut), 1\" 9→1 stick (filter-skid inter-stage only). 2026-11-30g: +$24 — ½\" 8→13 sticks: recounted from the 3D model (34.0m of ½\" water line + 10% offcut). 2026-11-27d: +$9 — 1\" 8→9 sticks (the IBC-3 dip-tube draw, ≈ 3m). 2026-11-27: +$35 — 1\" 4→8 sticks: the Blue cap lines (X1 to both caps + both dip-tube draws ≈ 12.3m, 3D model) replace the equalization tie. 2026-07-27: all three sizes firm — ½\" IPEX 30-05010HD $4.81×8 + ¾\" PVC-04007-0600 $5.76×2. 2026-07-29: 1\" recount 2→4 sticks (IPEX 22405 $8.65×4 = $34.60) — the IBC-zone 1\" internal fill/drain manifold (§5 pipe table, ~39 ft) was omitted from the old 20 ft est; +$17"),
    LineItem("Processing tray (3× 304 SS panels + fabrication, shim strips + gutter shims + DP8010 lamination + floor bond, well pickup, gutter bridges, hardware)", 2905, 3323, 3741, "2026-12-27: a tenth DP8010 cartridge in reserve (+64/+64/+64). 2026-12-27: five more mixing nozzles, the gutter shims' bonds counted (+12/+12/+12). 2026-12-22: DP8010 McMaster $76.29 → Haus of Tools $64.26, 9 cartridges (−108/−108/−108). 2026-12-22: well pickup → Lifegard R441008 low-profile strainer $5.17 (was the Boshart foot valve $23.77) (−19/−19/−19). 2026-12-22: seam nylocs + washers → 316 own packs, 94205A250 $13.02/50 + 95211A160 $6.67/25 (+12/+12/+12). 2026-12-21: DP8010 applicator 7467A41 $158.16 + 22 × 7467A13 nozzles $2.38 firm (+166/+148/+131). 2026-12-20: fastener consolidation — seam flange nuts → 18-8 nyloc + washer from the shared packs (−6.09 + 8.63 share) (+2/+2/+2). 2026-12-20b: +2 — seam nuts → 18-8 SS 97400A101 ($6.09/50). 2026-12-20: +854/+948/+1,042 — the pan is 3 panels from 72 × 120in sheets (no stock sheet fits the old 2-panel blanks; 3 × est. $350–490), fab re-scoped to a 7mm brake-offset gutter + pressed well + dog-ear corners + 2 gutter wheel bridges (est. $500–900), tapered gutter shims (US Plastic 42591 $118.38) + 3 more DP8010 cartridges, 24 seam bolts (same packs), a second silicone tube. 2026-12-18m: +262/+280/+297 — shim-to-floor bond PL Premium → DP8010 (+3× 7467A36, PL Premium 2-pack dropped), + DP8010 dispensing gun (10:1) + mixing-nozzle pack (both est., shared by every DP8010 user). 2026-12-18: +229 — the HDPE shim strip pairs laminate with 3M DP8010 (3× 7467A36 cartridges $76.29; construction adhesive does not bond HDPE to HDPE). 2026-12-11 pack audit: +$12 — M6 tray bolts (25-pack) + flange nuts (100-pack) whole. 2026-12-07: −$56 — sump pickup → Boshart 17FVSS-050 1/2in 304SS foot valve ($23.77, was a $14.23 1in brass one) on 1/2in Sch40; the 1in HYDROMAXX hose coil ($65.65) goes. 6-08-01: SS sheet finish #4 brushed → 2B mill (drain pan needs no brush; ~15% est −$110/−$150, firm at quote — see tray-research.md). 2026-07-23: slope shims firmed to the 1-1/4\" HDPE plate route ($210–300, from the $40–75 flat-bar est). 2026-07-27: tray liner folded into ldpe-sheeting roll (−$8) + Loctite PL Premium 2-pack $11.94 (−$3). 2026-07-28: sump pickup firmed +$45 — foot valve → Meclube 95953 brass/SS $14.23 (−$6) + suction hose → HYDROMAXX 1\"×25ft $65.65 (+$51, stocked coil vs 6ft est)"),
    LineItem("Spray bar assembly (1½×1½ SS square beam full-width, side LDPE manifold, 40 jets, single center feed, 4 Ø32 wheels, ball joint, arm + turned adapter + spring pin, pool pole + clip, hose + straps)", 587, 597, 612, "2026-12-29: spring pin McMaster 91610A611 $5.12/10 firm (+1/+1/+1). 2026-12-28: spring pin and straight feed hose in place of the clamp collar and 90° elbow, reusable straps and a clip for the pole (−6/−6/−6). 2026-12-27: half-circle jets, DripWorks MSBL180-10 5 × $2.25 (−6/−6/−6). 2026-12-26: M5 nut and washer shares re-based (-1/-1/-1). 2026-12-22: carriage-wing sheet → Online Metals #1247 0.190 × 12 × 24in $104.33 (was Metal Supermarkets 3/16 × 12 × 20in $124.88) (−20/−20/−20). 2026-12-22: shared 18-8 M6 nyloc pack re-spread after the tray seam moved to 316 (+2/+2/+2). 2026-12-21: M5 washer + nyloc packs shared with electrical (busbars, relay tabs; zinc packs retired), spray's share re-spread (-4/-4/-4). 2026-12-21: flush backs on the pinhole wall — the shared M6×20 18-8 pack loses the shelf's 8, spray's 16 re-spread (+2/+2/+2). 2026-12-20: fastener consolidation — cheek→wing M5×16 hex 100-pack retired onto the film M5×16 FH pack (−15.47 + 3.29), M6/M5 pack re-spreads (-23/-23/-23). 2026-12-19: cheek angle 8993K131 $11.70 + crush tube 8989K741 $5.04 firm (−6/−17/−23). 2026-12-19: cheek hardware firm — M5×55 92314A657 + M5×16 + 93625A200 nylocs + 93475A240 washers (whole packs $45.01, was est. $15–25); saddle bar 8992K113 $8.27 (+28/+23/+18). 2026-12-18: +7/+11/+15 — feed hose 10 ft roll → one 20 ft coil (the ~4 m run needs one continuous length; est. $20–28). 2026-12-16: −$3/+$6/+$11 — cheek angles + crush tubes + M5 cheek hardware (est.) replace the beam-clamp plates, M5×50 screws and spacer bar. 2026-12-15i: −$2/−$10/−$17 — clamp bar firmed: McMaster 8992K591 1/4 × 2-1/2in 304, $27.66/ft (was SKU pending $30–45). 2026-12-15h: −$1/−$4/−$7 — axle cotter pins firmed: McMaster 98338A175 zinc-plated 1/8 × 3/4in, $4.98/100 (was 18-8 SS SKU pending $6–12). 2026-12-15g: +$5 — beam-clamp bar 1/4 × 2-1/2in (1/4 × 2-1/4in is not made; SKU pending $30–45, was $25–40). 2026-12-15f: +$10/+$5/±$0 — jet-hole punch firmed: DIG Deluxe Hole Punch 16-035R, Home Depot $14.97 (was SKU pending $5–15). 2026-12-15e: +$5 — arm tube bought as the 4 ft 9056K756 ($27.63, owner-quoted; was the 2 ft $22.58, shorter than the 639mm arm). 2026-12-15d: +$5/+$10/+$15 — 1/4in barb hole punch for the 42 jet holes (spray-hole-punch, SKU pending $5–15; the jet hole is set by the tool, no nozzle drawing). 2026-12-15c: +$13/+$24/+$34 — beam-clamp plates from 1/4 × 2-1/4in 304 bar (SKU pending $25–40, was the 1-1/2in 8992K581 $17.97) so plates and carriage wing share one footprint; + 18-8 cotter pins for the four axle pins (SKU pending $6–12). 2026-12-15b: −$19/−$20/−$21 — the manifold is held to the beam by 14 nylon cable ties (11in 100-pack, SKU pending $6–10) in place of the Ancor cushion clamps ($25.99–33.99); + a 1/2in × 1/2in 90° barbed feed elbow (SKU pending $1–3). 2026-12-15: +$13/+$20/+$26 — beam clamp re-specced (Sheet 12): M5×50 flat-head screw pack (8 used, down into a tapped bottom plate, no nut) + 1/2in square 6061 bar for the 16 split spacers (both SKU pending, est). 2026-12-12: −$1 — nyloc 100-pack now also covers the film clevis screws. 2026-12-12: +$5 — the shared M6×20 + nyloc packs now split with spray + electrical only (the film skate saddles are retired). 2026-12-11 shared packs: +$6 — share of whole M6 bolt/nut packs. 2026-12-11d: +$3/+$3/−$1 — M10 jam nut firmed (McMaster 90710A125, $9.36/25). 2026-12-11c: −$38/−$36/−$34 — arm joint → igus GFSM-10-AG-ES flange ball joint ($26.91; was the 2988K15 rod end $69.85) + M10 jam nut (SKU pending, est.). 2026-12-11b: +$51 — rod end firmed to McMaster 2988K15 (303 SS, PTFE-lined, $69.85; was the uxcell SA12TK 4-pack $19.59). 2026-12-11: +$18/$18/$19 — manifold clips firmed: Ancor 403892 1in SS cushion clamp 10-pack ($25.99–33.99, was est $8–15). 2026-12-09: −$38 — arm tube 9056K75 in a 2 ft length ($22.58, was 8 ft $60.22). 2026-12-09: −$17 — beam clamp plates from 1 ft of 1/4 × 1-1/2in 304 bar (8992K508 $17.97, was 2 ft of 2in bar $35.33). 2026-12-09: −$4 — arm tube 9056K75 ($60.22, was 9056K36 $64.03). 2026-11-23b: center-feed tee DripDepot 14683 $1.52 (3/4×3/4×1/2 reducing). 2026-11-23: +$4/$4/$3 — ball-joint self-drillers firmed (McMaster 90415A129 $6.23/25). 2026-11-17: +$8/$11/$15 — cushioned pipe clips (spray-manifold-clips) mount the LDPE manifold to the beam; named in §3.3, absent from the registry. 2026-08-03: beam → 1½×1½×0.062 single 17ft4in Metals Depot $183 (was 40×25 $153.80) + nozzles 4→5×10-pk (43 used, full beam width) = +$34. 2026-07-28: Option 1 single center feed −$8 — ¾\" LDPE over-bored for the flow. 2026-08-01: carriage plate firm Metal Supermarkets 12×20×3/16 6061 $124.88. 2026-08-13: +3 — the carriage/beam-clamp/saddle M6 fasteners (bolt-m6x20) upgraded zinc→304 A2 (91287A137 $17.77/50)."),
    LineItem("Electrical (wiring only — fuse block in Electrical Report)", 94, 94, 94, "2026-12-26: 4-core pump feed cable, 30ft (+70/+70/+70). 2026-12-11 reconcile: −$7 — pump Powerpoles dropped (the sealed AT wet-zone connectors do the job). 2026-07-31: powerpole 30A firm Powerwerx 10-pair pack $12.99 ($1.30/pair); blade fuse firm Amazon B07WP5FWJJ 100-pack $7.99; 14 AWG duplex firm Waytek MCB14-2 $0.68/ft × 25 ft = $17"),
    LineItem("Processing consumables (6-mil poly, pH meter, citric acid, pH buffers, GHS labels, nitrile gloves)", 257, 257, 257, "2026-07-27: 6-mil poly firm Film-Gard $54.85; pH meter Apera AI311 $79.76. 2026-07-28: nitrile gloves firm TitanFlex $14.99 ×2. 2026-07-31: citric acid re-priced Amazon B0F1CKRT7G 6 lb $29.98 ×2; pH buffers firm BOJACK $7.99. 2026-08-01: GHS labels firm Amazon B0BWFW5481 $23.99 (pictogram perforated)"),
]

# §1 Container — clean 2-item table; the scenario Mid was $3,150 but the items give $3,300.
CONTAINER = [
    LineItem("20 ft container — CW grade", 2000, 2750, 3500, "containermgt.com"),
    LineItem("Delivery — short haul (<50 miles)", 300, 550, 800, "Commercial tilt-bed hire"),
]

# §6 Housed revolving-door light lock (plastic-skin) — detail already = scenario.
# §6 = hinged-panel-report.md §8 housing + drum row (housing + drum). Line items mirror that BOM.
LIGHTLOCK = [
    LineItem("3/16\" UV-stab HDPE — Ø800 housing shell (2× 4×8 ft: two 100° arc panels)", 370, 370, 370, "2026-12-18m: 3 → 2 sheets — the housing is two 100° arc panels (one per sheet) + band pieces from the offcuts, not a welded tube. US Plastics 46685 @ $184.99/sheet"),
    LineItem("1/8\" HDPE — Ø758 drum C-shell (2× 4×8 ft: two half-blanks, extrusion-welded seam)", 247, 247, 247, "2026-12-18m: 3 → 2 sheets — two 926mm half-blanks joined at mid-arc (light-trap Sheet 3). US Plastics 46684 @ $123.34/sheet"),
    LineItem("5/16in 6061-T651 Al plate, 2 × 30 × 30in — 2 drum caps (Ø749)", 885, 885, 885, "2026-12-17: $884.76 firm (Metal Supermarkets), material only — waterjet on the fab quote"),
    LineItem("1 × 1 × 1/8in 6061-T6 Al angle — 2 rim rings, 2× 8 ft Grainger 2EYP1 (rolled R374.5)", 25, 25, 25, "2026-12-22: 2EYP1 firm $12.47 (was $12.20). 2026-12-21: rim rings → 2 × Grainger 2EYP1 8 ft @ $12.20 (one order for all 1 × 1 × 1/8in Al angle; was Metal Supermarkets 2 × 84in @ $56.46) (-89/-89/-89). shell→cap lap lip; 2× $56.46 firm (Metal Supermarkets, 2026-12-17)."),
    LineItem("6215-2RS1/C3 sealed bearing ×2 (Ø75×130×25, C3 clearance)", 121, 121, 121, "2026-12-18m: ordered C3 (light-trap Sheet 5) — listed $60.59 ea for the 6215-2RS, confirm the C3 suffix at order. Bearings Direct; alt McMaster 6138K125 $394.88"),
    LineItem("Bearing retaining rings + upper end-retainer plate — 3× external Ø75 + 1× internal Ø130 + Ø90×4 plate", 19, 19, 19, "2026-12-18: re-priced 90154A895 $8.11 + 98455A170 $7.59 (checked 2026-12-18). 2026-08-25: axial retention — upper outer race LOCATED, lower FLOATS. Firm: McMaster 90154A895 (ext Ø75) + 98455A170 (int Ø130) + ≈$3 Ø90×4 end-retainer plate blank (upper hub — replaces the beam-side clip; M10 CSK screw from the F1 pack)."),
    LineItem("1045 Ø5in × 6in round bar — both drum stubs (McMaster 8924K526)", 137, 137, 137, "2026-12-17: $137.85 firm; one length turns both stubs"),
    LineItem("SS blind rivets, grip 0.251–0.312in (McMaster 97525A430, 2× 100-pack) — shell→cap, H-mullion flanges", 31, 31, 31, "2 × $15.64; 128 used. 2026-12-24: was 1 × 97525A425 (+17/+17/+17)"),
    LineItem("SS blind rivets — housing skin → rivet ring + bay mouth edges (McMaster 97525A435, 100-pack)", 15, 15, 15, "$14.59/100; 90 used"),
    LineItem("SS blind rivets, grip 0.376–0.500in (97525A440, 2× 50-pack) — rim angle → cap, drum opening channels, H-mullion L-clips", 28, 28, 28, "firm 2 × $13.90; 80 used. 2026-12-24: 3 → 2 packs (−14/−14/−14)"),
    LineItem("3M Scotch-Weld DP8010 structural adhesive (green, 45 mL) ×3", 192, 192, 192, "2026-12-22: DP8010 McMaster $76.29 → Haus of Tools $64.26 (−36/−36/−36). 2026-12-18o: 1 → 3 cartridges — demand counted from the bond areas (4 brush-holder flanges ≈70 mL + 2 shell→cap laps ≈27 mL at a 0.3mm line + 12 nozzle batches ≈24 mL + bores/beads ≈5 mL ≈ 126 mL); 3 × $76.29 = $228.87 (228 so the section reconciles to the registry rounding). $76.29 firm, McMaster 7467A36; LSE bond + light-seal for the HDPE laps"),
    LineItem("Drum lock — sanitary retractable spring plunger M16×1.5, Ø8 pin (McMaster 97158A120, bottom cap)", 136, 136, 136, "2026-12-20: firm $135.90 (owner-sourced; was est. 45/68/90)"),
    LineItem("Drum lock — 1018 bar 1 × 1-1/2in, 1 ft (McMaster 8910K838; 2 receiver blocks on the bottom axle beam)", 35, 35, 35, "2026-12-20: firm $34.85 (owner-sourced; was est. 15/20/25)"),
    LineItem("Drum lock — fit-up: weld blocks, drill + tap the cap, transfer-drill the blocks", 40, 65, 90, "2026-12-20: ~1 hr local fab, est.; firm at the fab quote"),
    LineItem("Al H-mullion opening-edge stiffeners (×4, Eagle SGN-113)", 152, 152, 152, "housing opening-edge H-mullions — the two arc panels slide into the H slots (no welded seam); Eagle H-divider $38/12 ft ×4 = $152."),
    LineItem("Al U-channel 1/2 × 1/2 × 1/8in (McMaster 9001K428), 2× 8 ft — rotating-drum opening edges, over the end brush-holder flanges", 53, 53, 53, "2026-12-17: 2× $26.39 firm"),
    LineItem("6061 Al bar 1/16 × 1/2in (McMaster 8975K111), 2× 6 ft — drum opening-edge channel filler strips", 13, 13, 13, "2026-12-25: 2 × $6.64 firm; takes up the channel's loose slot"),
    LineItem("1×1×1/8in 6061-T6 Al angle — H-mullion ties (×8) + L-clips (×8), 1× 8 ft Grainger 2EYP1", 13, 13, 13, "1 × $12.47. 2026-12-24: 4 full-width strips → 8 ties on the cage rails, 2 → 1 stick (−12/−12/−12)"),
    LineItem("1×1×1/8in A36 steel angle, 10 ft — housing rivet ring (4 rolled segments)", 53, 53, 53, "2026-12-15: rolled leg-in to the R395 skin bore, welded to the axle beams at mid-arc, so every housing skin rivet lands on steel; raw material est. (Metal Supermarkets / Metals Depot), SKU pending"),
    LineItem("Roll + fit the housing rivet ring (roll leg-in, cut 4 segments, weld to the axle beams)", 60, 105, 150, "2026-12-15: local roll shop + weld-in; est., firm at the fab quote"),
    LineItem("Running-gap wiper — McMaster 74405T126 black-nylon strip brush ×4 (8 ft)", 115, 115, 115, "2026-11-23: firm $28.88/8 ft (was #4 est $22–40); 5/16in backing"),
    LineItem("Center-channel Al holders for the wiper brush ×4 (McMaster 8813T426, 8 ft)", 141, 141, 141, "2026-11-23: firm $35.15/8 ft (was est $18–40); bonded + riveted to the drum OD"),
    LineItem("3/4in EPDM foam — drum-end light seals (one 8694K97 roll slit to 1-1/4in, a continuous ring top + bottom)", 58, 58, 58, "2026-12-21: one 8694K97 3/4in EPDM roll ($58.33, the panel's strip) replaces the 1/2in + 1/4in neoprene stack (−221/−221/−221). 2026-12-20: 2 strips of each layer — the rings now run across both openings on the sill / header bands (4.96 m per layer). 2026-11-23: firm — McMaster 93375K29 $87.14 + 93375K27 $51.91 (10 ft each); closes the ends of the 16mm running gap on the housing bore (was the 12mm cap↔frame neoprene, est $25–40)"),
    LineItem("Closed-cell EPDM foam — axle-beam wall-penetration light-seals (×4), cut from the drum-end 8694K97 roll", 0, 0, 0, "2026-12-21: notch widened to ±5.34° so the 3/4in 8694K97 offcut seals it at ~36% compression; 8694K88 ($29.48) retired (−29). 2026-11-23: firm — McMaster 8694K88 EPDM foam strip 1×½in adhesive, 25 ft $29.48. the 4 beam-through-wall notches (top + bottom beams × 90°/270°) sealed light-tight — EPDM foam gasket round each beam + DP8010/silicone bead; static joint (beam + housing both fixed). Canal Rubber / McMaster; est."),
    LineItem("Silicone bead sealant (bearing housing)", 20, 20, 20, "Maxisil black natural-stone silicone 10.5 oz $19.91, Home Depot"),
    LineItem("12\" round pull handle — McMaster 1871A65", 6, 6, 6, "$6.43 firm; off-the-shelf, BOLTED to the stile (1/4\" tapped), not welded"),
    LineItem("1.500 × 1.500 × 0.120in mild-steel RHS pull-handle stile (cap→cap), 76in", 40, 55, 70, "2026-12-21: stainless → mild steel, dry zone, est. $40–70 (−59/−44/−29). Carries the pull load into the Al caps (not the HDPE wall); the stainless was $99.73 firm (Metal Supermarkets, 2026-12-17)."),
    LineItem("Matte-black weld touch-in — 2× Rust-Oleum 7776830 flat black aerosol", 14, 14, 14, "2026-12-18: firm $6.98/can (Home Depot 100670370); the HDPE is pre-pigmented, so only the welds are painted. Was a $40–70 placeholder."),
    LineItem("Light-trap fasteners — F1 M8×20 (film J1 pack) + F2/F4 M10×50 + F3 M10×45 flat heads + retainer M10×25, M6 set screws (film pack), M6 rivet nuts (handles + apron B1), H-mullion M8 bolts/nuts/washers, handle M6×20", 75, 75, 75, "2026-12-21: flush backs on the pinhole wall — the shared M6×20 / M8×20 packs lose the shelf's share (+1/+1/+1). 2026-12-21: the shared M8 packs gain the cooler box (bolts 20 → 24, washers 32 → 36 used) (-1/-1/-1). 2026-12-20: fastener consolidation — F1 → film J1 pack (−5.39), F4 → the F2 M10×50 pack (−5.22), M8 grubs → film M6 set screws (−15.79), mullion M8 bolt/washer packs shared (−8.36), handle M6×20 from the spray pack (+2.22) (-33/-33/-33). 2026-12-19: M6 rivnut firm 95105A183 $9.79/25 (−2/−5/−8). 2026-12-19: inch → metric fasteners. M6 rivnut 25-pack est. $12–18 (was 1/4-20 95105A143 $10.44) (+1/+4/+7). 2026-12-19: H-mullion nylocs 90576A815 $11.89 + washers 91166A270 $3.32 firm (+5/+1/−3). 2026-12-19: F2 ring screws firm — 91294A337 M10×50 flat head $12.82/10 (+4/−1/−3). 2026-12-19: F3 collar screws firm — 91294A336 M10×45 flat head $12.32/10 (+5/+3/−2). 2026-12-19: retainer screw firm — 92314A787 M10×25 hex head $10.41/10 (+5/+3/+1). 2026-12-18m: the lot split into real lines — F2/F3 M10×35 (91294A334) could not reach through the 38.65/32.65mm seats → M10×50 / M10×45 ISO 10642 10.9 (SKU pending); the F7 housing→panel M10 + nuts (orphan) and the nylon washers (can't sit under a CSK head) removed; H-mullion M8 nuts/washers added (+2/+15/+28). 2026-12-18: 90272A537 pan-head pack dropped with the door top brush (−$7). ≈$95 firm, McMaster (F1–F7 + W; one pack per line). 2026-08-25: F5 handle feet → 1/4\" rivet-nuts in the hollow wall (+$8); F2/F3 ring/collar→beam → CSK M10 91294A334 (−$6)."),
    LineItem("Bearing mount plates ×2 — 1/2 × 12 × 24in A36 plate (Online Metals #9612)", 173, 173, 173, "2026-12-23: McMaster 7702N733 bar $208.90 → Online Metals #9612 plate $172.96 (−36/−36/−36). 2026-08-26: REPLACES the ring/collar rivet-nuts (−$53) — the ring's Ø165 bolt circle is far wider than the 50mm axle beam, so it taps into a Ø230×12 steel plate fillet-welded across the beam (the 12mm plate taps directly). ~3.4 kg ea; est. material + cut."),
    LineItem("Blind rivets + backup washers — brush-holder → drum OD, H-mullion ties → cage rails (2 packs 97525A425 + 2 packs 92141A005 #4 SS washers)", 34, 34, 34, "2026-12-29: second rivet pack, so there are spares (+14/+14/+14). 2026-12-27: second washer pack, the middle holders' second rivet row (+3/+3/+3). 2026-12-19: 97525A420 → 97525A425 for the washer-inclusive 0.192in grip (+1). 2026-12-19: washers firm 92141A005 $3.20 (−2/−4/−6). 2026-12-19: 97525A420 firm $12.59/100 (+1/−1/−3). 2026-12-18m: 97447A015 (grip to 0.125in) → 97525A420 (0.126–0.187in, the 4.45mm stack) + specced #4 18-8 washers, both est. (+1/+5/+9). The holder is primary-bonded with DP8010."),
    LineItem("Upper bearing ring blank — 6061-T651 plate 1-3/4 × 12 × 12in", 311, 311, 311, "2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): #12499 12 × 12in $310.92 (was Metal Supermarkets 10 × 10in $430.93) (−120/−120/−120). 2026-12-22: firm — Metal Supermarkets $430.93 (+281/+241/+201). 2026-12-18m: NEW — material for the Ø240 × 38.65 ring (was unregistered); est."),
    LineItem("Lower bearing collar blank — A36 plate 1-1/2 × 10 × 10in", 70, 95, 120, "2026-12-18m: NEW — material for the Ø240 × 32.65 collar; est."),
    LineItem("Hard anodize (Type III) — upper Al bearing ring", 75, 112, 150, "2026-12-18m: NEW — galvanic isolation of the ring from the steel plate/screws/race (replaces the nylon washers); local anodizer, est."),
    LineItem("Tef-Gel barrier compound — ring/plate face + steel screws in Al", 18, 24, 30, "2026-12-18m: NEW — est."),
    LineItem("Stile end-plug stock — 1-1/4in square bar, 1 ft (9143K221)", 36, 36, 36, "2026-12-19: firm $35.94 (+24/+19/+14). 2026-12-18m: NEW — the 2 tapped stile plugs (was unregistered); est."),
    LineItem("Fabrication — roll + weld 2 cylinders, roll rim-angle, fit metal caps/bearings (16–22 hrs)", 800, 975, 1150, "Local plastic + metal fab"),
]

# §6b = hinged-panel-report.md §8 swing-pivot row (swing pivot) + §8 door-frame row (fixed door frame). Line items mirror both.
SWINGPIVOT = [
    # §8 swing-pivot row swing pivot hardware
    LineItem("3.500in OD × 0.250in wall welded tube pivot post (2,273mm)", 368, 368, 368, "2026-12-18m: tube only ($368.23 firm, Metal Supermarkets 96in) — the hub, collar and machining are their own lines now. Carries ~3.6 kN·m swing cantilever"),
    LineItem("Pivot hub tube — 4-1/2in OD × 1/2in wall DOM, 76in (Ø112 finished)", 250, 335, 420, "2026-12-18m: NEW — was lumped in the post line; est."),
    LineItem("Pivot thrust collar blank — 1 × 6in A36 flat bar, 6in (Online Metals #12880, Ø150 × 25)", 29, 29, 29, "2026-12-23: McMaster 1388K511 $68.02 → Online Metals $28.65 (−39/−39/−39). 2026-12-19: firm $68.02 (+48/+38/+28). 2026-12-18m: NEW — est."),
    LineItem("Machine the pivot hub + thrust collar + post journal bands", 250, 375, 500, "2026-12-18m: NEW — hub OD + Ø95 H7 bores, collar, journal polish; est., firm at quote"),
    LineItem("Hub hinge-bracket blocks — 2 × 3in bar, 1 ft (8910K105, 3 blocks)", 100, 100, 99, "2026-12-19: firm $99.55 (+65/+50/+34). 2026-12-18m: NEW — est."),
    LineItem("Pivot fasteners — 7× M12×45 (91280A722, 10-pack): 4 floor plate into weld nuts (93337A700), 3 roof-bracket cap; + split locks (shared) + 3 M10 rivet nuts (95105A199, 10-pack)", 33, 33, 33, "2026-12-21: roof bracket on the container top side rail — + M10 rivet nuts 95105A199 $8.12/10 (+8/+8/+8); its M10×50 bolts + washers come from the door-frame packs. 2026-12-20: fastener consolidation — roof bolts onto the floor M12×45 10-pack (8 of 10; the 91280A720 25-pack retired −21.91) + the swing share of the split-lock pack (+1.22) (-20/-21/-21). 2026-12-20: floor bolts 91280A722 $8.97/10 + weld nut 93337A700 $14.75/25 firm (−5/−14/−24). 2026-12-19: pivot floor plate option C: M12×45 pack + weld nuts est. (+28/+38/+48). 2026-12-19: firm $21.91 (+2/−2/−6). 2026-12-18m: NEW — were fab-lot prose; price pending"),
    LineItem("Pivot floor mount plate + roof bracket + 3 hinge brackets — cut, drill, weld (fab)", 70, 95, 120, "2026-12-21: roof plate → bracket (¾in cap + ½in ear + tapped post plug, all from stock already bought), no change to the lot estimate. 2026-11-22: 200×140×20 rectangular plates (post 75mm off the wall), floor plate into the left floor-anchor sub-plate, 8× M12; 2026-08-28: + 3 welded hub brackets (previously uncosted); local fab / McMaster — Sheet 10"),
    LineItem("Thrust ball bearing, 51118 (Ø90 bore, single-direction)", 80, 80, 80, "Bearings Direct $80.03 firm; SF>50 on the 3.24 kN axial"),
    LineItem("iglide J flange bushings, Ø90 bore (×2)", 261, 261, 261, "igus JFM-9095-100 $130.53 ea, ships in days (replaced the $211/ea 3-mo-lead GGB DU)"),
    LineItem("Drum support cage — cut + weld (2×2 SHS on the panel frame order)", 70, 95, 120, "Local fab"),
    LineItem("Bottom axle beam — 2 × 1-1/2 × 0.120in RHS, 36in", 82, 82, 82, "2026-12-17: $81.91 firm (Metal Supermarkets)"),
    LineItem("Top + bottom wall stays (3/4in turnbuckle + 3001T514 / 3001T714 jaws + jam nuts + spacers) + 4-bolt anchor plates + 4× A36 stay eyes", 376, 392, 410, "2026-12-22: jam nuts 4× 2995T902 → 2× 3000T757 galvanized RH + LH pair, $10.32 — each SKU is already a pair (−3/−3/−3). 2026-12-21: stay eyes 304 8992K537 ($39.42) → A36 3/8 × 2-1/2in bar, est. $8–12 (−31/−29/−27). 2026-12-21: rigid stays, a jaw at both ends — hook end + D-ring → 3001T514 + 4 spacers; the 4 eyes nest in the one bar (−46/−47/−46). 2026-12-18m: spacers 8 → 4 at the $2.19 listing (+1). 2026-12-18b: anchor-eye bar → McMaster 8992K537 3/8 × 2-1/2 × 12in $39.42 firm (+8). 2026-12-18: anchor-eye bar 8992K724 $32.02 (was est $35–55). 2026-12-15: panel end lug + RH jaw → weld-on D-ring (2× $4.95) + 3022T875 316 SS hook end (2× $60.51 firm); −2× 3001T514 ($37.67), +$56. 2026-12-14: + 304 stay-eye bar stock (sp-stay-eye, est $35–55). 2026-11-23: 2× McMaster 2996T533 + 3001T514/714 jaws + 2995T902 jam nuts (firm) + spacers / lugs + anchor plates (est) — was a 5/8in jaw-eye (JETBGV58X6) + eye rods est $90–120; the stay spans 883mm pin to pin, which a 6in turnbuckle could not reach"),
    LineItem("Pivot mount plate material — 2× 3/4 × 7 × 6in low-carbon steel bar (McMaster 9143K797)", 109, 109, 109, "2026-12-17: firm $54.59 each; finished 170 × 140mm"),
    LineItem("Wall-anchor plate material — 1/2 × 6in A36 flat bar, 3 ft (4× 150 × 150)", 40, 60, 80, "2026-12-21: 12mm S355 → 1/2in A36 (plate bending ~4 MPa), est. $40–80 (−272/−252/−232). Was: 2026-12-17: firm $312.55; 12mm is stocked metric in the US as S355, so the design stays 12mm"),
    LineItem("Stay wall-anchor bolts — 8× M16×90 Gr.8.8 + nuts + 16 washers + 8 split locks + exterior sealant + primer share (8 of 121 wall bolts)", 60, 60, 61, "2026-12-22: + Sikaflex primer share (McMaster 7442A31, $52.53, 1 bottle across the 121 wall bolts) (+4/+4/+4). 2026-12-19: Grainger 22TL84 bolts + 22UK56 nuts + 25DK62 washers + 22UK12 locks firm (+13/−4/−21). 2026-12-19: sealant share re-spread over 113 bolts (−1/−1/0). 2026-12-18o: + the wall-bolt sealant share (+2). 2026-12-18m: NEW — were fab-lot prose; SKU pending, est."),
    LineItem("Stay-anchor crush sleeves, 1-3/8in OD × 1/4in DOM tube (1 ft → 8 sleeves)", 36, 36, 36, "2026-11-22: one per M16 stay-anchor wall bolt, cut to the measured corrugation hollow; McMaster 7767T761 $35.88/ft firm"),
    # §8 door-frame row fixed door frame
    LineItem("Fixed door frame — 2×1×0.120in RHS, 2× 240in sticks (also yields the leaf top rail)", 357, 357, 357, "2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): #10125 240in $178.80, cheaper than the 180in at $212.74 (−68/−68/−68). 2026-12-21: frame fits the 2,292 × 2,340 doorway, no top rail: 288in + 180in → 2 × 180in $212.47 firm (−82). 2026-12-17: Metal Supermarkets, firm"),
    LineItem("Fixed door frame — header plate + 2 wall tabs, 1/4 × 4in A36 flat bar, 9 ft (door-header-plate)", 100, 100, 100, "2026-12-22: firm — Metal Supermarkets $99.62 / 9 ft (+44/+21/−1). 2026-12-21: 8 → 9 ft for the wall tabs (+6/+9/+11). 2026-12-21: replaces the 3×1 RHS top seal landing ($155.11); est., SKU pending"),
    LineItem("Fixed door frame — welding/fabrication + BOLTED wall attachment (M10 into the container door header, wall tabs, sill screws) + opening-edge U-channel + fixed far box", 255, 340, 425, "2026-12-28: a 1/4in plate welded into each end of the leaf's pivot-edge stile (+5/+5/+5, estimate). 2026-12-18: + the fixed far box at the pivot end (4mm welded tube, mirror of the near box) +50/+60/+70. Local fab"),
    LineItem("Fixed door frame — fixings: 8 M10×50 header bolts + 1 tie bolt, washers, 10 M10 rivet nuts (95105A207) + setting tool (96349A866), 4 M12×70 countersunk tab bolts (91263A945, shared), 6 sill screws (spares)", 73, 73, 73, "2026-12-25: tab bolts M12×75 (own pack) → M12×70 countersunk 91263A945 (4 of 25) (-9/-9/-9). 2026-12-21: 8 stile anchors into the corner posts → 2 wall tabs + tie bolt + sill screws: −91280A652 11.11, −1 rivet-nut pack 11.43, +1 M12×75 pack 17.93 (−5). 2026-12-21: + M10×75 91280A652 $11.11/10 firm (+11); 14 → 16 anchors in the same packs. 2026-12-19: 91280A642 $10.19/25, washers 91166A280 $6.11/100, 2 × 95105A207 $22.86, setting tool $36.62, all firm"),
    LineItem("Fixed door frame — Sikaflex-1a black polyurethane, stile gaps + header-plate bed (1 cartridge)", 14, 14, 14, "2026-12-21: Sikaflex-1a 6937T93 $14.12 replaces the Maxisil silicone $19.91 (paintable, one sealant product for all steel) (-6/-6/-6). 2026-12-21: NEW — a second Maxisil cartridge, $19.91 firm"),
    LineItem("Fixed door frame — 3/8in closed-cell black foam strip under the two corner castings", 10, 17, 25, "2026-12-26: new, estimate (door-casting-foam); order after checkpoint 2"),
    LineItem("Fixed door frame — fixed-box plate (8 ga A36, 24 × 96in) + 12mm fixed-left ply sheet", 155, 215, 275, "2026-12-18m: NEW — box/doubler plate stock + the 12mm ply (both unregistered); est."),
    LineItem("Fixed door frame — fixed-left-box bolts: M8×60 (91280A550 25-pack) + washers (shared 91166A270) + weld nuts + compression sleeves cut from the DOM sleeve stock", 31, 31, 31, "2026-12-21: compression spacers 18-8 92871A844 → cut from the 7767T236 DOM stock already bought (−59/−59/−59). 2026-12-21: compression spacers firm 92871A844 18-8 $5.88 ea (+43/+38/+33). 2026-12-20: fastener consolidation — washers → the shared zinc 91166A270 (−7.76), compression spacers 18-8 → 6061 Al est. $1.50–2.50 ea (−43.80/−33.80) (-51/-46/-41). 2026-12-18b: far box adds 5 bolts/nuts/spacers (spacers 10-up $5.88). 2026-12-18: spacers → 92871A844 15mm $6.90 (21% EPDM compression). 2026-12-17: firm — owner picks, whole packs. 2026-12-15: the box seals on the EPDM 20mm off the moved frame"),
]

# §6c = hinged-panel-report.md §8 panel-structure row (panel structure). Line items mirror that BOM. This section was
# MISSING from the model — the stepped panel itself (frame, skins, EPDM, latches, B2 bay, handle) had
# no home, so the grand total undercounted the hinged panel by its full cost.
PANEL = [
    LineItem("2×2×0.120in steel — leaf frame + drum cage, 4× 240in + 1× 120in", 1044, 1044, 1044, "2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): #10343 4 × 240in $232.01 + 120in $116.02 (was $304.86 / $175.53) (−351/−351/−351). Metal Supermarkets 2026-12-17: firm — 4× 240in $304.86 + 120in $175.53 (supplier max 240in; was est. 134–179 at Metals Depot $/m). 2026-12-15: 4→2 lengths — the Sheet 8 2×2 cut list is ~10.0 m (panel to Z2300, header/sill = cage rails, top rail now 2×1)"),
    LineItem("2×1×0.120in steel — leaf top rail, on edge (cut from the door-frame stick 2)", 0, 0, 0, "2026-12-15: est., SKU pending — 25.4 deep keeps the transport swing clear of the TL film-rail joint"),
    LineItem("1/8\" HDPE — panel skins both faces (4× 4×8 ft)", 493, 493, 493, "US Plastics 46684 1/8\" black HDPE @ $123.34/sheet"),
    LineItem("Fan B mount band ply (SYP sheets A–D offcut) + cooler base (UV-white sheet E)", 0, 0, 0, "2026-09-30: dedicated ¾\" PT sheet retired (−$70) — the band rotates 90° and, with the cooler base, nests into the SYP sheets A–C offcut within the 5mm cut tolerance (Plywood Cut Sheets); PT was over-spec for a dry vented mount"),
    LineItem("1\"×1\"×1/8\" Al angle — corner-zone skin ribs (3× 8 ft; vertical only, 2026-12-16)", 37, 37, 38, "2026-12-22: 2EYP1 firm $12.47 (was $12.20). 2026-07-29: SS/weight audit dropped the redundant solid 3mm 5052 Al core ($586) for a light 1×1×1/8 Al angle rib grid (−~22 kg). Firm: Grainger 2EYP1 $12.20/8ft ×4 = $48.80"),
    LineItem("Black felt tape for the corner skins' channels (1× FindTape FELT-065, 1.5mm × 3/4in × 50 ft)", 15, 16, 16, "2026-12-27: takes up the play round the skins"),
    LineItem("20mm EPDM gasket — perimeter + cut seals + pull-out apron joints + the 2 drum-side light-seal baffles + the side-wall fold strips (4× McMaster 8694K97, 3/4 × 1-1/2in × 25 ft; 1/2in strips slit from it)", 234, 233, 232, "2026-12-27: 5 → 4 rolls (−58/−59/−59), no ring round the light trap's housing. 2026-12-26: 4 → 5 rolls (+59/+59/+58), the foam strips in the side walls' folds. 2026-12-18o: 3 → 4 rolls (+58) — the 2 drum-side baffles (81 × 20 × 1,994mm each, ≈9.3 m of roll). 2026-12-18: firm $58.33/roll. The old line priced a 1/8in-thick tape (B089GJQ96Z) — the wrong thickness for the 20mm seal."),
    LineItem("Aluminum U-channel — corner-skin edge retention, McMaster 9001K936 (7 × 8 ft)", 131, 131, 132, "2026-12-18m: 17 → 7 sticks — the drawn channel is ≈15m (Sheet 20), not 40m (−188; 131/132 = registry rounding). 2026-12-17: firm — 3/16in slot (skin floats), $18.77 per 8 ft stick; was est. 120–200 at Online Metals"),
    LineItem("Lift-and-turn cam latch — McMaster 1619A74 (×2)", 62, 62, 62, "2026-08-29: qty 4→2 (opening edge only; pivot edge hinged + frame stop). 2026-08-28: replaced recessed Southco C2-33 → adjustable 150 lbf cam latch $30.57 ea firm (2×$30.57=$61.14, rounded to match the registry aggregate)"),
    LineItem("1/8\" HDPE — B2 punch-out bay (4-wall tube ~890mm, 2× 4×8 ft)", 247, 247, 247, "US Plastics @ $123.34/sheet; EPDM lip from perimeter roll"),
    LineItem("1/8\" 18-8 SS blind rivets, grip 0.188–0.250in — HDPE surround + corner-skin ribs (4× 100-pack)", 55, 55, 55, "2026-12-28: the 66 mouth-edge rivets come from the housing's pack, 5 → 4 packs (−13/−14/−14). 2026-12-25: 5th rivet pack for the interior face skin's 42 (+13/+14/+14). 2026-12-18m: 2 → 4 packs — 358 drawn (336 surround/cage in 3D + 22 rib) (+28). 2026-12-17: 97525A435 → 97525A425 ($13.83/100, grip matched to the 0.245in HDPE + RHS lap); 3 → 2 packs, the edge channels are bonded"),
    LineItem("3M DP8010 (45 mL, Haus of Tools) — corner-skin edge channel bond, ≈15m (×2)", 129, 129, 129, "2026-12-22: DP8010 McMaster $76.29 → Haus of Tools $64.26 (−24/−24/−24). 2026-12-18m: 3 → 2 cartridges with the channel at ≈15m (−76). 2026-12-17: 3× $76.29; the 9001K936 inner leg bonded flat on the frame face (Sheet 20)"),
    LineItem("Fan-B band fixings — 2×4 top cleat + shared-pack M8×20 bolts, washers, M8 tee-nuts, wood screws", 17, 19, 19, "2026-12-28: shared screw packs re-spread (−1/+0/+0). 2026-12-25: shared #8 screw pack spread wider (+0/+0/−1). 2026-12-25: +6 #8 screws at the pivot corner (+1/+1/+1). 2026-12-21: flush backs on the pinhole wall — the shared M8×20 pack loses the shelf's 4 (24 → 20 used) (+1/+1/+1). 2026-12-21: the shared M8 packs gain the cooler box (bolts 20 → 24, washers 32 → 36 used) (-1/-1/-1). 2026-12-21: screws consolidation — #10 × 3/4 → #14 × 3/4 from the P-clip pack (-3/-3/-4). 2026-12-20: fastener consolidation — fasteners from shared packs: M8×20 + washers, M8 tee-nut 10-pack, #8×1-1/4 + #10×3/4 wood screws (+14.83); lot = the 2×4 only, est. $5–8 (−20/−32) (-5/-11/-17). 2026-12-18m: + 4× #10 × 3/4in SS wood screws, 2 M8 tee-nuts + 2× M8×20 flange bolts (hingepanel Sheet 11) (+10/+12/+15). 2026-12-17: est. — band set into the near bay (hingepanel Sheet 13 B/C)"),
    LineItem("West System G/flex 650-8 — near skin channels → Fan-B ply + cleat", 32, 34, 35, "2026-12-17: $35.74 Aircraft Spruce / $32.14 Zoro (search listing — confirm at order)"),
    LineItem("Flat-black enamel, 2 qt (Rust-Oleum 7776502) — panel/door/pivot steel + Fan-B ply band", 37, 37, 37, "2026-12-18m: 1 → 2 qt to topcoat all the frame steel (+18). 2026-12-18: firm $18.48 (Home Depot 100186061)."),
    LineItem("Metal primer, 2 qt (Rust-Oleum Stops Rust Clean Metal) — panel/door/pivot steel", 32, 38, 44, "2026-12-18m: NEW — est."),
    LineItem("Paintable seam sealer (one-part polyurethane, 1 cartridge) — W5 jamb stitch gaps", 14, 14, 15, "2026-12-21: Sikaflex-1a 6937T93 firm $14.12 (+4/+2/0). 2026-12-18m: NEW — hingepanel Sheet 8 W5; est."),
    LineItem("Apron-base brush — 74715T207 1in strip brush (7 ft) + 8813T54 Style C holder (4 ft); screws from the latch pack", 47, 47, 47, "2026-12-20: fastener consolidation — holder screws → #6×5/8 from the latch pack (−10.12) (-10/-10/-10). 2026-12-19: all firm — $30.24 + $16.58 + $10.12 (+19/+12/+5). 2026-12-19: 74715T2 $17.28 + holder est. $10–25 + screws $10.12 firm (+18/+11/+4). 2026-12-19: face-mounted 3/4in brush (SKU pending, est. $15–40) + screws replaces the 74405T126 + 8813T426 that could not fit the 10mm gap (−44/−30/−16). 2026-12-18m: NEW — drawn in 3D + named on Sheets 8/9, was unbought"),
    LineItem("B2 bay-wall mouth-edge L-angles — 1 × 1 × 1/8in 6061 angle (Grainger 2EYP1), 2× 8 ft", 25, 25, 25, "2026-12-22: 2EYP1 firm $12.47 (was $12.20). 2026-12-21: 1-1/2in → 1in 2EYP1, HDPE riveted to the angle only, 2 × $12.20 = $24.40, low carried at 25 so the section rounds to the registry (−15/−30/−46). 2026-12-18m: NEW — drawn in 3D + Sheet 2, was unregistered; est."),
    LineItem("1590A13 draw-latch screws — #6 × 5/8in rounded-head plywood screws (91070A252, 50-pack)", 5, 5, 6, "2026-12-26: shared #6 screw pack spread wider (-1/-1/0). 2026-12-26: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-22: the chem-shelf edge lips take 9 more from the pack — 55 used, a second 50-pack, split by use (+3/+3/+3). 2026-12-21: screws consolidation — pack also feeds the E-stop plate (44 used) (-1/-1/-1). 2026-12-20: fastener consolidation — pack shared with the brush holder + pump-switch enclosures (48 used) (-1/-1/-1). 2026-12-19: firm $6.88 (+1/−1/−3). 2026-12-18m: NEW — 32 used (8 latches + keepers); est."),
    LineItem("12\" round pull handle — McMaster 1871A65 (same as drum handle) + rivnuts", 8, 8, 8, "2026-12-20: fastener consolidation — handle M6×20 hex from the spray 18-8 pack (+2.22) (+2/+2/+2). 2026-08-28: D-grab → the 1871A65 pull handle ($6.43 firm), rivnut-mounted; §4.3"),
    LineItem("Pull-out corner apron — fixed base + 2 removable strips + leaf lip cleats B1 + 2 strip battens B2 (18mm SYP offcut) + B1 screws/rivnuts + 8× 1590A13 draw latches (1× 10-pack) + 2× stow straps", 50, 50, 49, "2026-12-21: screws consolidation — #8 pack re-spread (-1/-1/-1). 2026-12-20t: latch keepers take 1 screw (−1/0/0). 2026-12-20: fastener consolidation — #8×1-1/4 pack shared with the pump-to-shirt screws (−5.87) (-6/-6/-6). 2026-12-19: M6×45 flat heads firm 91420A444 $9.60/50 (+7/+5/+3). 2026-12-19: inch → metric fasteners. B1 #10-24 rivnut pack retired (M6 rivnuts on the light-trap line) + M6×45 flat heads est. (was 90273A423 $19.08) (−23/−22/−20). 2026-12-18b: firm McMaster — 95105A127 rivnuts $7.00/25 + 90273A423 #10-24 × 1-3/4 flat-head $19.08/100 + 90031A201 #8 wood screws $8.51/100 + Titebond II $8.98 + 1590A13 latches $9.85 + WBB3143311 strap 2-pack $19.99 = $73.41 (74/73 = registry rounding). 2026-12-18: fastener lot specced, $24–40 (was $6–12). 2026-11-06d: apron draw latches = 8 installed (2 bottom interior at ends + 2 exterior SPAN latches bridging batten B1↔B2 on the door side, per strip) — the span pair replaces the interior top latch that fouled the left film beam; adds a 2nd ply batten B2 (nests in the SYP offcut, no cost change). Still ONE 10-pack = $9.85 total (the 10-pack price, not per-each). 2026-11-06c: was 2 bottom + 1 top center = 6. 2026-11-06: apron latch 1619A74 cam latch → McMaster 1590A13 surface-mounted DRAW LATCH (was 4× $30.57 = $122). The draw latch clamps the strip DOWN onto its 45° chamfer seat; the chamfer (kept) is what lets the strip slip out on release. 2026-11-05: fold-down apron → PULL-OUT corner apron (Sheet 16). Fixed full-width base (Z0–130) + removable corner strips (Z130–282) that lift out for the swing; ply nests into the SYP sheets A–C; this is the CSK screws ($6–12) + 4× 1590A13 draw latches ($39.40) + 2 stow straps ($16–22). Retires the piano hinges / foam labyrinth / steel lapping board / hold-up catches."),
]

# §6d = chemistry-prep-shelves.md §7 (fold-down chemistry prep shelf). Point estimates.
# Ply-primary redesign (2026-09-07, chem-shelf-blueprint-spec.md): steel SHS frame + folding stays
# + M5 CSK + gussets + paint REMOVED; SS chain stays + tee-nut ply attach + bolt-on hinge + cam latch added.
SHELF = [
    point("UV-coated white plywood, 18mm (4×8 sheet, cut to 300×600)", 72, "2026-12-21: −$1 rounding to the registry after the ply edge-sealer line retired (edges sealed with the panel G/flex surplus). Swaner UV-White ply $73.28, Home Depot"),
    point("Extra-clearance piano hinge, 600mm 304 SS", 56, "McMaster 14835A33 $55.58/3ft — 3in open so the ply tee-nut row gets a full 25mm edge distance"),
    point("304 SS chain — 2 tension stays", 24, "McMaster 3392T51 $23.79/3ft"),
    LineItem("M8 eye bolts ×2 (4843T13) + M8 tee-nuts — front-corner chain anchors", 22, 22, 22, "2026-12-19: M8 tee-nuts firm 98965A106 $5.78/10 (+5/+4/+3). 2026-12-19: M8 4843T13 $7.80 ea firm + M8 tee-nuts est. (+7/+3/−1). 2026-12-19: inch → metric fasteners. was 1/4-20 3014T45 $4.16 ea; SKU pending, est. $5–10 ea"),
    point("M8 galvanized eye bolts ×2 — chain wall anchors", 16, "McMaster 4843T13 $7.80 ea"),
    point("304 SS quick-links ×4", 12, "McMaster 8947T25 $2.90 ea"),
    LineItem("M6 pronged tee-nuts — ply attach (×4)", 0, 0, 0, "2026-12-19: drawn from the water tee-nut 50-packs (98965A320) (−2/−4/−5). 2026-12-19: inch → metric fasteners. was 1/4-20 825001 ×2 4-pack; est. $0.30–0.60 ea"),
    LineItem("M6 machine screws — hinge, both leaves (×8 M6×16 18-8 hex, own pack)", 17, 17, 17, "2026-12-22: firm, 91287A136 18-8 M6×16 $16.99/50 (+7/+4/+1). 2026-12-21: flush backs on the pinhole wall — M6×20 → ×16 so no tail stands behind the backing plate; own 18-8 pack, est., part no. to confirm (+7/+10/+13). 2026-12-21: screws consolidation — M6×8 pan 100-pack retired, wall leaf on the same M6×20 hex (-14/-14/-14). 2026-12-20: fastener consolidation — shelf leaf M6×20 pan 100-pack → M6×20 18-8 hex from the spray pack (−15.55) (-16/-16/-16). 2026-12-19: M6×20 92005A428 $17.77/100 + M6×8 92005A418 $15.14/100 firm (+31/+30/+28). 2026-12-19: inch → metric fasteners. was the 1/4-20 90272A540 100-pack $14.46 (−13/−12/−10). 2026-12-11 pack audit: +$14 — the 100-pack is used only here. 4× shelf leaf → tee-nuts + 4× wall leaf → tapped cleat; SS wet-zone exception to the zinc ply-mount screw. McMaster 90272A540 $14.46/100 → ~$0.14 ea (2026-10-01)"),
    point("Hinge wall cleat, 6mm steel", 10, "local fab"),
    LineItem("Wall backing plates, 8mm steel welded + tapped M8 (×2: hinge plate + one bar across both chain anchors)", 17, 24, 29, "flat load anchors on the corrugated end wall; tapped M8 (no weld-nut)"),
    LineItem("M8 hinge-cleat bolts + washers (×4) — M8×16 8.8 zinc (own pack) + zinc washer from the shared light-trap pack", 18, 18, 18, "2026-12-21: M8×16 8.8 zinc 91280A526 $17.39/50 firm (+10/+7/+4). 2026-12-21: flush backs on the pinhole wall — M8×20 → ×16, tip flush with the backing plate; own pack, est., part no. to confirm (+5/+8/+11). 2026-12-20: fastener consolidation — M8×25 50-pack → M8×20 from the mullion pack, 18-8 washer → shared zinc 91166A270 (−17.38) (−17). 2026-12-11 pack audit: +$17 — the M8 wall-bolt 50-pack is used only here. M8×25 91280A534 + washer 98689A673 into the tapped backing plate — 1 per hinge bolt (no loose nut). 2026-11-09: washer merged onto the film SS M8-flat pack 98689A673 (retired the duplicate 91166A270; 4 come from the shared 50-pack, +$1)."),
    LineItem("Transport latch — cam latch 4955N11 on a piece of 2-1/2in steel angle welded to the anchor bar", 19, 21, 23, "2026-12-28: 1619A74 $30.57 → 4955N11 $16.54 + 60mm of angle, $2–6 est. (−12/−10/−8)"),
    LineItem("Spill-lip screws — 9× #6 × 5/8in (edge strips, latch-screw pack) + 5× #8 × 1-1/4in (back lip, 90031A201 pack); Sikaflex-1a bead from the door cartridge", 2, 2, 2, "2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-22: lips fixed by screws (HDPE takes no glue): edge strips sideways into the ply edge, the ½in back lip up through the ply (+3/+3/+3)"),
]


# §2 Interior conversion — the detail "Section total" category breakdown is correct ($950/$1,138/
# $1,350); the SCENARIO row ($970/$1,140/$1,310) was the drifted one.
INTERIOR = [
    LineItem("Interior paint", 125, 125, 125, "2026-07-27: firm — BEHR PRO Jet Black Dead Flat $24.98/gal ×5 (coverage est, re-count at paint-out)"),
    # Image-plane flat backing RETIRED 2026-07-22 — same ACM as film 'Dibond ACM 4×8 sheets' (double-count)
    # Ventilation RETIRED 2026-10-02 — double-counted the 'ventilation' system (axial-fan-150 ×2 + baffle
    # ducts + cooler); the darkroom cross-flow also serves interior comfort/fresh-air. See parts.py.
    LineItem("Misc. conversion hardware", 80, 110, 130),
]

# §3 Optics — the pinhole-WALL interface only. The pinhole/lens carriers + the mount are in the
# front-board disc-holder system; the standard Ø600 pinhole/lens plate + its 8× M12 hardware is retired
# (that fixed the pinhole double-count — the element now lives once, in front-board).
OPTICS = [
    LineItem("Wall-frame adapter plate stock — A36 1/4 × 14 × 14in", 52, 85, 120, "2026-12-29: 10 × 10 → 14 × 14in for the Ø340 adapter; a search listing and an estimate, no quote yet."),
    LineItem("Wall-frame adapter — cut Ø340, tap 4× M6, weld to the wall", 20, 30, 40, "flat 1/4in A36 adapter welded to the wall's inner flat; 4× M6 @ Ø150 datum, Ø120 aperture (2026-12-22: split from the plate stock)"),
    LineItem("Pinhole shutter — pipe, frame, dark slide, felt, transport screw and its bit", 138, 220, 302, "2026-12-29: replaces the $15–30 dark slide / cap placeholder; estimates and search listings, no quotes yet."),
    LineItem("Pinhole shutter — cut, weld and paint", 40, 60, 80, "shop and on-site welding"),
]


# §4 Film plane mechanism (4-corner U-channel + acetal skate + 304 cross-slide + rod end).
# Line items own the truth; the section total sums them. The rod-end corner joints
# and 6061 Al U-channel rails are firm-priced; the Low/High spread comes from the muslin spring clips
# ($3/$5.50/$8 ea) + the estimated skate / cross-slide / rail-brake fab lines + the wall-seat saddle
# plate. Source: project-cost-breakdown.md §5 / film-plane-mechanism-report.md.
FILM = [
    # 4.1 Structural & rails (6061 Al U-channel + acetal skate + 304 cross-slides + rod ends)
    LineItem("6061 Al U-channel depth rails 3×1½\" (×4 wall-to-wall)", 327, 328, 327, "SS audit 2026-07-29: 304 @ McMaster $362/6ft×6 = $2,172 → 6061-T6 Al same 76×38 section. Grainger 795M51 8ft stick spans the 2,362mm rail uncut (no splice); 4× $81.99 = $328 firm (−~$1,845 + ~34 kg). 6061-T6 yield > annealed 304; ~1mm sag optically irrelevant at f/1088, flatness via ACM"),
    LineItem("Corner joints — 6960T25 super-swivel rod ends (×4) + 2435N203 boots + install tool + 2×2 304 tube clevises + ½in bolts, jam nuts, spacers, M6 base screws", 312, 312, 312, "2026-12-27: clevis base screws M6×25, own 25-pack 92125A242 $8.56 (+6/+6/+6). 2026-12-21: Loctite 243 threadlocker 91458A115 $18.42 firm (was est. $8–14) (+10/+7/+4). 2026-12-21: screws consolidation — M6×20 flat-head pack shared with the SP1 side boards (-5/-5/-5). 2026-12-13: +Loctite 243, 2nd jam nut per corner (same pack). 2026-12-13: M6 nylocs → 18-8 93625A250. 2026-12-13: hardware SKUs firm (91247A723, 97135A250, 92053A130, 93441A473, 92125A240). 2026-12-12: rod end replaces the Belden SSNBUJ750x3/8KB U-joint ($1,010 with keys) + spin bushing + collar + 17-4PH stubs. SKUs pending: bolts, jam nuts, spacers, M6×20 flat-heads."),
    LineItem("X-carriage hanger plates (×4, 3/8in 304, tapped ½-20 for the rod end) + 2× M5 flat-head each + slide-lock levers (×3, C2)", 91, 91, 91, "2026-12-20: fastener consolidation — M5×16 FH pack shared with the spray wing + fan adapter plates (−6.57) (-7/-7/-7). 2026-12-13: M5 flat-heads 92125A212. 2026-12-12: spin bushing, collar + 17-4PH stub rod retired (rod-end corner). 2026-12-12: spin bushing firm — 2705T55 acetal. 2026-12-12: firm SKUs — 6267T43 levers, 9755N13 17-4PH H1025 rod, 8983K222 hanger plate. 2026-12-12: −$52–66 — locks C2: 3 M6 clamping levers (BL X, BL/BR Z) replace 8 thumb screws + 4 twist locks. 2026-12-12: +$95–141 — 17-4PH stubs replace the 316 keyed rod (stub-bending SF at 2× dynamic ≈ 1.0 → 3.6, E10) + X/Z/twist lock thumb screws. 2026-12-12: +$8–12 — hanger → X-carriage M5 flat-head 25-pack. 2026-12-12: the 4040N12 clamps (−$232) become a spin bearing so each corner is a full 3-axis pivot — bushings $8–24 (SKU pending) + collars $12–32 (est) + hanger plate material $12–20. $58 ea support + $51.58 pre-keyed rod (Grainger 822UN5, 2026-10-02; continuous factory keyway replaces per-stub keyseat milling, +$39 vs the plain 89535K87 rod)"),
    LineItem("Acetal skates (×4) — Ø32/Ø20 acetal rollers + tapped Ø10 304 axles (M6 flat-head, spacer, washer, circlip) + fab carriage plates", 237, 289, 344, "2026-12-22: shared 18-8 M6 nyloc pack re-spread after the tray seam moved to 316 (+1/+1/+1). 2026-12-20: keepers → 1⅛in Delrin rod, SKU to source (−5/−3/+2). 2026-12-19: axle-spacer acetal tube firm 1808T192 $8.76 (+4/+2/0). 2026-12-12: firm SKUs — 1272T41 axle rod ×2, 93395A354 flat-heads (shared with the Z-bar screws), 90154A238 circlips, 98690A115 washers, 1808T19 spacer tube. 2026-12-12: axles = Ø10 304 bar tapped M6 + DIN 471 groove (fab), flat-head flush in the plate, spacer + washer + circlip — retire the clevis pins, saddle bar and 32 M6 saddle bolts/nylocs. 2026-07-22: decomposed; axle = spray 304 pins (B0816MQ5T6) $20 (was $176 316 rod). +$33 axle-saddle retention itemized: 16× 1/8×3/4 304 flat-bar saddles (8992K797, 2 bars) + 32× M6×20 (91287A137) + 32× M6 nyloc (90576A115) — retires the M5 onto the shared M6 family"),
    LineItem("Skate guide rollers — 6001-2RS 440C ×10 (4648K202) on bonded Ø12 304 pins in milled 6061 C brackets (9008K53 + fab), M4 flat-heads, Loctite 641/638, shims; top rail lips (+4 × 8 ft 9008K76 + fab); rack-stop bars ¼ × 1in (2× 8975K596) + 1/16in packer strip", 503, 572, 643, "2026-12-29: guide screws McMaster 92125A198 $14.53/100 firm (+12/+12/+12). 2026-12-27: guide screws M4×20, own 50-pack; second rack-stop bar and packer strip (+3/+5/+8). 2026-12-22: guide rollers McMaster 4648K202 $32.90 → MRO Supply KSM SS6001-2RS $12.75 (−201/−201/−201). 2026-12-21: Loctite 641 91458A520 $33.78 + 638 91458A433 $25.36 firm (was est. $15–25 each) (+29/+19/+9). 2026-12-20: fastener consolidation — M5×25 FH pack shared with the walkway half-laps (−4.24) (-4/-4/-4). 2026-12-20i: shim 98089A344 $8.58 + keeper rod 8576K22 $9.81 firm. 2026-12-20: option B — the skate roll couple (~33 N·m per bottom corner) taken by two guide rollers between the web and a lip at each flange toe. Shims + fab + compounds estimated; the rest firm (checked 2026-12-20)."),
    LineItem("Rail lips (¼in square 6061 bar, 4 × 8 ft + M3 flat-heads, also in the rack stops + fab, F2 Detail L) + J1 M8×20 flat-heads (split from the rail-seat M8×12 pack)", 98, 119, 140, "2026-12-20: fastener consolidation — J1 pack shared with the light-trap F1 screws (−8.83) (-9/-9/-9). 2026-12-20c: lip bar 9008K76 $12.12 × 4, J1 92125A284 $19.42, carriage-plate bar 8975K612 split from the fab line (−4/−28/−51). 2026-12-20b: M3 lip screws firm 92125A130 $8.77 (+4/+2/0). 2026-12-20: the plain 795M51 channel has no lip — the skate's inboard stop is a screwed-on bar; J1 lengthened 12→20 for ≥1.5d thread in the 6061 spacer through the ¼in plate. SKUs to confirm."),
    LineItem("304 flat-bar Z/X cross-slides (×4) + J1 spacers + UHMW pads + gibs + way end-stop set screws", 192, 193, 193, "2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): #4411 304/304L $66.90 per 8 ft (was $80.07) (−27/−27/−27). 2026-12-22: the 304 ¼ × 1½in flat bar firm — 2 × 8 ft at Metal Supermarkets $80.07 (−156/−255/−356). 2026-12-20: fastener consolidation — M6×8 set-screw pack shared with the light-trap stile plugs (−1.25) (-1/-1/-1). 2026-12-13: + M6×8 flat-tip set-screw end stops (92605A127, 25-pack $5.01). 2026-12-13: J1 spacer → plain ¾×1in 8975K14 (−$31). 2026-12-12: J1 spacer bar firm — 8975K624 (4 × 148mm from one 24in bar). 2026-12-12: + gib stock 8954K411, pad stock 4196A14, J1 spacers (6061, est). 2026-08-10 (corner blueprint): bars grown ~250→~345mm(Z)/~365mm(X) to hold ±40°/±28° (cross-slide stroke needs travel+carriage) — 304 ¼×1½ now 2× 8ft $269.46 (was 1× $134.73, +$135); UHMW pad + gib + fab still est. 2-axis stack per corner."),
    LineItem("McMaster 5128A63 hold-down toggle clamps (×2, BL + BR) + seat angles, lengthened M4 spindles, M4×8 seat screws; TR star-knob brake (2907T56 + 6mm seat + cup + disc springs)", 86, 98, 117, "2026-12-21: screws consolidation — rack-stop M4×10 pack retired onto the M4×8 pack, clamp nuts dropped (tapped ledge) (-10/-10/-10). 2026-12-19: brake seat angle firm 8993K151 $14.70 (0/−5/−10). 2026-12-19: M4 spindle rod firm 90024A221 $6.24 (+3/+2/0). 2026-12-16: M4 flat-heads split + firmed — seat 92125A188 M4×8 $9.27/100, rack stop 92125A190 M4×10 $10.46/100 (+$13/+$12/+$11). 2026-12-15: TR seat + cup + discs as one fab line ($20–45, was $12–25); springs = 2× DIN 2093 C 18×9.2×0.45 (SKU pending). 2026-12-13: TR → star knob + spring-limited pad (+$9/+$27). 2026-12-13: 9 → 3 clamps (one per corner), −$78. 2026-12-13: brake turned along the rail on a seat angle (+$24–40, SKUs pending). 2026-12-12: −$39 — no brake at TL (locks C2). 3 per corner; 5128A63 low-profile hold-down toggle clamp $12.93 ea firm (2026-07-30)"),
    LineItem("Left-rail tool-free lift-out + transport stowage (304 L brackets + welded seat side plates, bungees, Ø8 near dowels, 4× M6 thumb screws — near into the tapped web, far up into the tapped bottom flange, 4× M6×12 flat-head into the tapped L); rail-seat screws (12× M8×12 flat-head)", 93, 93, 93, "2026-12-21: screws consolidation — M6×25 flat-heads + nylocs → M6×12 into the tapped L (-3/-3/-3). 2026-12-20: fastener consolidation — M6×25 FH pack shared with the SP1 side-board screws (−6.85) (-7/-7/-7). 2026-12-14: + 2 transport bungees 3891T13 (rails stowed on the far walkway). 2026-12-13: thumb screws thread into the TAPPED web (press-fit nut dropped; stale duplicate thumb-screw/nut entries removed). near end → welded side plate + thumb screw (the draw latch, keeper clip, tab + M4/M3 hardware dropped). Lift-out SKUs firm (8993K69, 91595A558, 96016A505, 94674A609). + keeper clips, M4/M3 screws, 12mm far dowels. joint bridges → L brackets + dowels + thumb screws + 1590A13 near latches (latches in the apron 10-pack); SKUs pending. 2026-12-12: firm — 8992K545 bar, 92125A242 + 92125A280 flat-heads (the M8×12 also covers the 16 J1 screws). 2026-12-12: new — bridges 304 bolted (was A36 welded to the 6061 rail); BR end flange dropped, rail screwed to its seat"),
    LineItem("Corner fab — X + Z carriages (304 bar at its stock section + slot/notch/tap + J2 weld, ×4 each), J1 spacer machining (×4), lift-out L-bracket fab (×2), rack-back stops + packing (6061 bar + fab, ×4)", 570, 759, 948, "2026-12-23: X carriage bar McMaster 89415K391 $199.29 → Online Metals #440 $144.03 (−56/−56/−56, registry rounding). 2026-12-22: carriage bar firm — McMaster 89415K391 304 2 × 2in × 1 ft $199.29 + 8992K837 304 ¾ × 2½in × 1 ft $76.79 (+188/+158/+128). 2026-12-22: carriages keep the stock bar section (X 2 × 2in square, Z ¾ × 2½in flat) — no squaring to size, fab $40–80 → $30–65 each (−80/−100/−120). 2026-12-19: rack-stop bar firm 8975K775 $5.65 (−2/−6/−9). 2026-12-15: + rack-back hard stops at FP_Y (fp-rack-stop + -fab) +40/+58/+75. 2026-12-15: new — the carriages, J1 spacer and lift-out brackets drawn on F4/F5/F10 had no fab line (registry fp-xz-carriage-stock/-fab, fp-j1-spacer-fab, fp-liftout-bracket-fab); est., quote pending"),
    LineItem("Corner gusset, ¼\" 304 flat L-plate (×4) — cut from one ¼ × 6in 304 flat bar, 2 ft", 88, 88, 88, "2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): #4418 304/304L $88.23 (−54/−54/−54). 2026-12-22: Metal Supermarkets 304 True Bar 0.250 × 6.000in, 2 ft, $142.29 firm (+81/+56/+31). 2026-12-22: stock = one 304 ¼ × 6in × 2 ft flat bar (4 L's nested), est. $60–110 to quote (−40/−44/−50). U-joint mount — steel, not aluminum. Laser/waterjet-cut ¼in 304 flat L-gusset, two 4in arms, both legs coplanar on the frame back (re-spec 2026-10-21 from a bent 4×4 angle — the angle's 2nd leg fouled the cross-slide/carriage packaging). ~$25–40/pc material — re-quote the cut at purchase"),
    LineItem("Corner mechanism fasteners — M4×12 toggle-clamp screws (×4) + M4×8 flat-heads, one 100-pack (brake seats ×6) + ACM→frame M4×12 flat-heads + nylocs (×28) + J5 gusset→frame M6×10 flat-head + M6 flush nut (×16)", 58, 58, 58, "2026-12-25: shared M6 nyloc pack spread wider (−1/−1/−1). 2026-12-24: ACM→frame tapped M4×8 → M4×12 92010A222 $10.47 + nyloc 93625A150 $7.03 through-bolts (+18/+18/+18). 2026-12-21: screws consolidation — ACM M4×6 → the M4×8 pack into the tapped frame leg, 30 press nuts dropped (−19.20), M4 clamp nuts dropped (−7.25) (-38/-38/-38). 2026-12-20: fastener consolidation — M6 nyloc pack also feeds the tray seam (−2.00) (-2/-2/-2). 2026-12-20c: J5 nut firm 94674A609 2 × $11.00 (+6/0/−6). 2026-12-20b: J5 screw firm 92125A234 $10.90/50 (+3/0/−3). 2026-12-20: + J5 M6×10 flat-heads + M6 flush press-fit nuts (16 each, est., +24/+33/+42). 2026-12-12: J1 through-bolts/washers/nuts retired (M8 flat-heads in the bridges line); ACM screws firm 92125A186. 2026-12-12: +$8–12 — ACM TEK drilling screws (they broke through the image face) → M4×6 flat-head from the image side + 94674A603 flush nuts. 2026-12-11 pack audit: +$24 — M4 bolts/nuts, M8 split washers + the M8×25 50-pack costed as whole packs. 2026-09-06: itemized the last film-fab fastener gaps, all SKUs sourced firm. M4×12 91280A134 + M4 nut 91828A231; M8×25 92314A711 THROUGH-BOLT + M8 nut 90591A161 (J1/J2, sized for the 14mm grip) + M8 flat 98689A673 + M8 split 91111A132; SS self-drilling ACM screw 90599A716. 2026-11-09: M8×25 92314A711 pack count corrected 25→50 (−$7, per-each halves) — now the single M8×25 304 SKU carrying the ×8 right-rail fixing too (40 on one 50-pack)."),
    # 4.2 Film plane frame & backing
    point("Aluminum angle 2×2×1/8 (6061-T6 plain, expendable) 16 ft (×3) — weld-free frame", 528, "Online Metals 192\" @ $176.06; 2 horizontals + 1 for both verticals; 1 frame"),
    LineItem("Dibond ACM 3mm 4×8 black sheets (×4, Option A strips) — single rigid plane", 380, 380, 380, "Curbell 3mm black $95/sheet firm; 4 full-height vertical strips, 3 vertical seams"),
    LineItem("Rounding — cent fractions of the registry film-plane items", 1, 1, 1, "the whole-dollar lines above round down; the parts registry sum carries ~$0.60 of cents"),
    LineItem("Muslin magnets — threaded ceramic disc 42mm, M6 stud, powder-coated case ×86 (McMaster 5819K127, 78 + 8 spare)", 482, 482, 482, "2026-12-13: −$12 — image 4134×1933 (corner clearance resize), 78 magnets. 2026-12-12: +$23 — muslin inset 20mm (4146×1957), 80 on the edges. 2026-12-12: −$34 — muslin cut to the frame (4046×1862), 76 on the edges. 2026-12-02: firm — $5.61 ea; replaces the 58 nylon spring clamps (they could not reach the muslin, which sits inside the frame)"),
    LineItem("Muslin magnet knobs — two-arm, M6 female ×86 (McMaster 65035K26)", 155, 155, 155, "2026-12-13: −$3 — 86 magnets. 2026-12-12: +$6 — 88 magnets. 2026-12-12: −$11 — 84 magnets. 2026-12-02: firm — $1.80 ea"),
    LineItem("Muslin magnet receptive tape — rubber + iron-oxide sheet, 4 ft cut to 50mm strips (McMaster 1086N12)", 40, 40, 40, "2026-12-14: 4 ft — 2 ft gave only 12 of the ~20 strips needed. 2026-12-02: firm — $10.05/ft; replaces the HDPE L-channel filler"),
    # 4.3 Wall-seat saddles (rev 11, ICP-11–14) — estimates, confirm at procurement
    point("Wall-seat saddles ×4 — 5/16in + 3/8in A36 plate, cut (weld by owner) (ICP-11)", 228, "2026-08-19: 6→4 saddles (2 far-LEFT ends land on flange brackets with their own stub seat → no saddle; 2 BR ends are the walkway combined plates). 4 = BL-near + TL-near + TR-near + TR-far. Back-plates lengthened 200→243 for a full gusset weld. Split 8mm ($160) + 10mm ($68) plate lines to quote separately; both need a local fab quote (not online)"),
    LineItem("Far-left exterior plates ×2 — 1/2in A36, tapped 4× M12", 24, 24, 24, "2026-12-25: new: 1/2in tapped plate behind the folded far door, estimate (+24/+24/+24). "),
    LineItem("Saddle + far-left-bracket fasteners — 12× M12×75 (91280A734) + 8× M12×70 countersunk (91263A945), shared, + 8× M12×55 (91280A727, 10-pack) + nuts/washers/splits", 93, 92, 92, "2026-12-26: M12 washers 5 → 4 packs, shares re-based (-2/-2/-2). 2026-12-25: far-left bolts → M12×55 into a tapped plate, no nuts (-4/-4/-4). 2026-12-25: 8 near-left saddle bolts → M12×70 countersunk 91263A945, shares re-based (+2/+2/+2). 2026-12-20: fastener consolidation — the one wall-bolt length M12×75 91280A734 (11 packs shared ibc-frame/film/walkway) + nuts/washers/splits re-based on today's use; absorbs the retired far-left M12×75 premium line (8) (-4/-4/-4). 2026-12-18: +$4.46 (rounds +5/+4) — the shared M12 bolt/nut/washer packs re-spread once the right-walkway WF3 set stopped carrying its own pack rates. 2026-12-12: −$71 — the 6 DIN 464 thumb screws + 8 M8 hex fixing bolts are replaced by the M8 flat-head rail→seat screws (in the corner-fasteners line). 2026-12-11 shared packs: +$19 — this system's share of whole M12/M6 hardware packs bought across systems. 2026-12-11 pack audit: +$5 — M8 plain nuts as a whole 100-pack. ICP-12/13/14; M12×70 91280A732 + plain nut 90591A181 + 4 flat 91166A290 + split 91202A246 per bolt; M8×25 fixing 92314A711. 2026-09-07: → M12×70 (single zinc wall length, was ×65 91280A728). 2026-08-19: ×20→×28 (+8 = the 2 far-left flange brackets, 4 bolts each). 6→4 saddles: M8 thumbscrews ×12→×6 (only the 2 left saddles are thumb-screw drop-in; the 2 TR saddles + 2 far-left brackets are permanent-bolt). 2026-11-09: M8 fixing (bolt-m8-fixing, ×8) merged onto the SS cross-slide SKU 92314A711 — retired the duplicate steel 91310A535 (−$1)."),
    LineItem("Film wall-bolt crush sleeves, 1in OD × 0.188in DOM tube (3 ft → 24 sleeves)", 39, 39, 39, "2026-12-21: allocation 4 → 3 ft: the three shares summed 17 ft against the 2 × 8 ft sticks bought; 24 sleeves need 0.72 m (-13/-13/-13). 2026-11-22: one per saddle/far-left-flange wall bolt, cut to the measured corrugation hollow; McMaster 7767T236 $103.50/8 ft (registry film-wall-sleeve)"),
    LineItem("Exterior wall-bolt sealant — film-plane share (24 of 121 bolts: 16 saddle + 8 far-left bracket, 2 polyurethane cartridges + primer)", 17, 17, 17, "2026-12-22: + Sikaflex primer share (McMaster 7442A31, $52.53, 1 bottle across the 121 wall bolts) (+11/+11/+11). 2026-12-21: Sikaflex-1a 6937T93 firm (+2/+1/0). 2026-12-19: new — the film-plane wall bolts were not sealed."),
    LineItem("Wall-seat saddles + far-left brackets — powder coat, flat black (share of the one batch with the walkway + IBC frame)", 10, 20, 30, "2026-12-21: NEW — owner pick: powder for the shop-welded dry steel (0.1 of the $100–300 lot); the saddles had no finish line."),
]


# §5b Ventilation & cooling — single-value BOM (point estimates). Source: ventilation-report.md.
# Items sum to $824; the report total was STALE at $769 (the last 4 items were added without
# updating it). The cost-breakdown §5b scenario ($770/$830/$920) is a budget band around this.
VENTILATION = [
    point("Orion OD172SAP-12HHB 12V DC axial fans ×2", 186),
    LineItem("Evaporative cooler (Hessaire MC18MT)", 109, 109, 109, "2026-07-27: firm $109 Home Depot MC18MT Ice Blue (was $185–230 est)"),
    LineItem("Cooler inverter (Victron Phoenix 12/375 GFCI, PIN123750510)", 133, 133, 133, "2026-07-23: firm $132.60 Inverter Supply"),
    point("Shade canopy — 70% shade cloth (10×20 ft, B075J93DTJ)", 30),
    LineItem("Canopy frame (1\" EMT — 6× conduit $21.86 + 8× couplings $1.45 + 4× floor flanges + 4× pull elbows $11.85)", 206, 206, 206, "2026-07-27: firm at 1\" EMT — conduit 550210000, couplings 12210, PIPE DECOR flange 4-pack PDB-F-1-4, Halex 94510 elbows (was $339 at 1.5\")"),
    point("Baffle duct sheet metal (fans)", 30),
    LineItem("Cooler-inlet light-trap baffle box (fabricated, 1mm galvanized, flanged back plate + Ø8in wall stub + 2 welded 5/16 × 1in wall bars; Ventilation Sheet 5)", 35, 55, 75, "2026-12-21: + the wall fixing — 25mm bolting flanges, 2 tapped wall bars, Ø8in stub replaces the seat collar; est. (+5/+10/+15). 2026-12-08: replaces the 300mm Ø200 baffle stub + the ATTO8 take-off — two-turn box, top outlet; material now, fab at build"),
    point("200mm insulated flex duct", 63), # 2026-07-27: Rubber-Cal 8"×25ft coil $62.68
    point("200mm 90° duct elbow", 15), # 2026-07-27: Master Flow 90E8 $14.69
    LineItem("Cooler baffle box → wall-bar bolts — 4× M8×20 8.8 zinc + 4 washers from the shared light-trap packs (91280A083 / 91166A270)", 2, 2, 2, "2026-12-21: new — the box hangs on its 2 welded wall bars; the stub seals come out of the wall-bolt sealant surplus (uncosted)"),
    LineItem("Hose clamp (cooler flex → push-in coupling)", 7, 7, 7, "2026-12-08: the ATTO8 take-off is replaced by the fabricated baffle box; only the McMaster 4866N35 clamp remains ($7.25)"),
    LineItem("Cooler inlet gasketed push-in end cap (8in, EPDM lip)", 10, 15, 20, "2026-12-08: replaces the 8DC duct cap — pushes into the ATTO8 collar from outside, flush; price pending"),
    LineItem("Cooler flex gasketed push-in coupling (8in, EPDM, ECMDI 351924A)", 10, 15, 20, "2026-12-08: new — the flex plugs into the ATTO8 collar and pulls out by hand; price pending"),
    LineItem("Weather-resistant louvers ×2, McMaster 5708N17 with mesh filter (Fan A + Fan B exterior vents)", 188, 188, 188, "2026-12-09: McMaster 5708N17 $94.07 ea firm. 2026-12-04: 6in → 8in (≥10 air changes per hour, ventilation §7), $15–25 ea est. 2026-11-17: new — louvered weatherproof wall vents on each fan's exterior face (ventilation §4.2/§4.3/§4.4, the fans' only external component); named in prose, absent from the registry. SKU pending."),
    LineItem("Fan adapter plates ×2 + fan wall plates ×2 (3/16in 6061-T6)", 60, 80, 100, "2026-12-25: the two fan wall plates get a parts line (+30/+40/+50). 2026-12-20: fastener consolidation — M5/M4 hardware moved to its own line (+0/+0/+0). 2026-12-04: new — the fan screws to a 260×260×5mm Al adapter plate (4× M4 into taps through its Ø4.3 front-flange holes), the plate bolts to the duct mouth flange (4× M5 + nut); ventilation Sheets 2/3. SKU pending."),
    LineItem("Fan + louver fasteners — 8× M5×16 FH (film pack) + 8× M5 nylocs (spray pack), M4×8 pan zinc 100-pack + 1/4-20 louver stud nuts 100-pack", 17, 17, 17, "2026-12-21: M4×8 92005A218 $5.80 + 1/4-20 nuts 95462A029 $4.43 firm (+3/+1/-2). 2026-12-20: fastener consolidation — the fan-adapter M5/M4 hardware (was inside the plate estimate) + the louver stud nuts (unregistered) get registry lines (+14/+16/+19)."),
    LineItem("Fan-A louver box frame (3mm 5052 hat section over the corrugated wall + TEK + sealant)", 20, 30, 40, "2026-12-09: box frame (ventilation Sheet 4) carries the 5708N17. 2026-11-18: new — a flat louver can't seat on corrugations; TEK-screwed to the crests + sealed over the valleys. SKU pending."),
    LineItem("Fan-B louver adapter plate (3mm 5052, 320×290mm + 4× #14 sheet-metal screws)", 10, 15, 20, "2026-12-09: new — the 5708N17 bolts to it on the bench (studs cut to 14mm, nuts in pockets in the ply band), the plate screws to the band; ventilation Sheet 3, hingepanel Sheet 11. SKU pending."),
    point("Deutsch DT 2-pin connectors (Fan B flex ×2)", 8),
    point("16 AWG coiled cable (Fan B flex)", 26),
    point("Ratchet straps ×2 (cooler stowage)", 10), # 2026-07-27: Husky FH0829 4-pack $9.97 (2 used, 2 spare)
    # Plywood base plate (cooler stowage) RETIRED 2026-07-27 — cut from the panel-fanb-ply 4×8 sheet
]

# §5a Power & electrical — owned at the AUTHORITATIVE subtotal level. The electrical-report §8 BOM
# states the electrical system total $2,265 (= master-shopping-list §6 Solar & battery $1,295 +
# Distribution & wiring $970; = the scenario §5a Mid). The full 43-row combined BOM overlaps the
# §5b ventilation items, so we own the two authoritative subtotals rather than re-entering it.
POWER = [
    LineItem("Solar & battery (3× 200W 24V-class panels (RSP200DC), 3× 15A string fuses, MPPT 100/50, 1× 100Ah LiFePO4, shore charger, 3× tilt mounts, PV cabling, PV disconnect, panel, solar busbars + inside wire)", 1719, 1814, 1909, "2026-12-26: 2× Blue Sea 2314 solar busbars and 25 ft of 10 AWG solar wire (+40/+46/+53). 2026-12-25: second Husky strap pack for the battery straps, inverter + MPPT foot screws and washers from the shared packs (+13/+13/+12). 2026-12-22: stowage lot split into rails / foam / chocks / straps at their listing prices (−1/−3/−6). 2026-12-11: +$85/+$148 — PV run → 2× Renogy 40 ft 10 AWG cables cut into the 6 string runs + MC4 connector pack + MC4 crimp tool (was one 11 ft pair, short by 2 pairs). 2026-12-11: +$26 low — solar stowage kit firmed. 2026-12-08: +$45/+$63/+$80 — solar-panel transport stowage kit (rest rails on the filter skid, foam, chocks, straps). 2026-12-08: +$126/+$181/+$237 — panels → Renogy RSP200DC 24V-class ($179.99, was RSP200D $169.99), tilt mounts → 50in kits + ground bases ($60–90/panel est), + 3× 15A in-line string fuses. 2026-11-23: +$24 — shore charger moved to Powerwerx ($175.95, was $152.15 Inverter Service Center). 2026-07-23: fully firmed. 2026-07-26: shore charger Victron BPC121531104R re-sourced Powerwerx $175.95 → Inverter Service Center $152.15 (−$24)"),
    LineItem("Distribution & wiring (plywood backboard from the chem-shelf sheet + IP65 enclosure, fuse block, disconnect, contactor, 2× 8382K265 E-stop, battery-side fuses, protection, inverter DC fuse + disconnect, conduit, LED, master pump switch, external power-panel IP enclosure + wall gland), 2× drain-pump switches S-05/S-03, 2× fan converter + output fuse + switch, solar charger terminal cover + ground wire", 3260, 3465, 3669, "2026-12-30: 2 ft less black 6 AWG cable (-5/-5/-6). 2026-12-28: two M5 × 40 weld studs for the cable riser (+8/+12/+16, estimate). 2026-12-28: the inverter's ground wire, from the solar charger's length (+3/+2/+1). 2026-12-27: five hoods over the panel's lights: one 5052 sheet and a roll of VHB tape (+31/+35/+38). 2026-12-26: the solar charger's terminal cover and ground wire, its feet on #14 screws (+32/+46/+60). 2026-12-26: a converter, a second fuse and a switch per fan (decision 106): 2× ORI121210110, 2× fuse holder, 2× 8002K71, third #14 screw pack (+177/+178/+178). 2026-12-26: battery-side fuses and new E-stops (decision 99): 2× 8382K265, 5045 fuse block, 6 AWG cable + lugs, 14/2 cable, terminals (+100/+110/+119). 2026-12-26: both 120V lines wired as fixed cable in boxes (decision 100): 2 real 5-15P inlets, second outlet + cover, 4 boxes + connectors, UF-B cable, inverter cord, GFCI cord, extension cord (+226/+286/+346). 2026-12-26: 12 AWG spools 3 → 2 of each color, the pumps have their own cable (-27/-27/-27). 2026-12-26: third 25-pack of cable clips, P-01 and P-02 each on their own cable (+9/+13/+18). 2026-12-26: power-panel sealing washers 4 → 8, M5 nut and washer shares (+7/+10/+12). 2026-12-26: 20mm busbar spacers, longer busbar screws and #10 switch screws in, copper link bar out (+13/+22/+32). 2026-12-25: backboard fixings: 8 weld studs and nuts, 24 more #14 screws from the shared packs (+4/+4/+5). 2026-12-25: power-panel hood rods, cap nuts and sealing washers (+21/+26/+31). 2026-12-22: CD-stud nuts + washers sourced — McMaster 96194A202 M5 flange $6.50/100, 90591A255 M4 hex $3.39/100, 91166A230 M4 washer $3.13/100 (+1/−5/−11). 2026-12-22: the D → F switch-loop jumper is cut from the 18/4 roll — the separate 18/2 roll is dropped (−13/−13/−13). 2026-12-22: one orderable item per registry row — the 18/2 switch-loop jumper is its own 50 ft roll (Syston 5602-SB-GY-50, $13.30), no longer inside the 18/4 cable estimate (+13/+13/+13). 2026-12-21: busbar/relay M5 washers + nylocs from the spray 18-8 packs (zinc 100-packs retired) (-1/-5/-9). 2026-12-21: EP fixings — busbar M5×16 screws + zinc M5 nylocs + washers, relay-tab screws, power-panel valley closures (-2/0/+3). 2026-12-21: ceiling trunk on the near top side rail + cable clips on CD-welded studs — conduit clips 64 → 47 cushioned zinc P-clips (2 × 25-pack, saddle straps dropped), M5 + M4 CD weld studs, flange nuts, M4 nuts + washers, 1-day CD stud-welder rental, a second #12 drilling-screw pack for the 11 trunk screws, 2 more ply clip screws (+93/+140/+185). 2026-12-21: screws consolidation — registered: Fan-A wall-bracket + E-stop-plate + solar-rail + ply cable-clip screws, all from packs already bought (+7/+7/+7). 2026-12-20: fastener consolidation — bonding + Fan-A box #14 TEK 25-pack → the zinc #12 drilling pack (−12.88 + 0.68/1.08), enclosure screws from the latch pack (+1.15), M6 pack re-spreads (-15/-15/-15). 2026-12-20: led-channel 7 → 6 (tray-center run back to the corridor; the 2 corridor runs share a stick), M6 panel washers 18-8 (−26). 2026-12-18: bonding TEK carries its whole 90822A620 25-pack ($12.88; +13/+13/+14). 2026-12-11 reconcile: −$56 — Anderson Powerpole kit + 10 exterior DT kits dropped (no circuit uses them), +1 Blue Sea 2312 (separate + and − pump buses). 2026-12-11 shared packs: +$5/+$4 — share of whole M6 packs. 2026-12-11 pack audit: +$5/+$6 — split loom as 2 whole 20 ft rolls. 2026-12-11: −$5 — master pump switch → Blue Sea 6010 dual-circuit ($46.09) replaces the 8002K77 toggle + 6515N11 box ($51.12). 2026-12-10: −7 — shore-charger 20A fuse moves into the 5026's spare slot 10 (the Waytek 46047 in-line holder, $7.13, dropped). 2026-12-10: +24/+23/+23 — Cct-E 8 AWG ring terminals (McMaster nylon 25-packs 7113K444 1/4in $16.10, 7113K443 5/16in $17.63, 7113K442 3/8in $18.23) replace the 10 AWG 7113K462 + 7113K208; 8 AWG wire split 6948K892 red / 6948K891 black. 2026-12-10: +24/+25/+25 — Cct-E inverter feed 8 AWG wire (McMaster 6948K89, 10 ft red + 10 ft black, $24.20). 2026-12-10: +8 — 8 AWG ferrules (McMaster 7950K143 10-pack $7.92) for the inverter screw-clamp DC terminal (Cct-E → 8 AWG). 2026-12-10: −7/−7/−7 net vs the 2/0 lot change — contactor → MRBF hop = McMaster 8964K505 C110 1/8 × 3/4in copper bar, 1/2 ft ($7.44), 2 fewer 3/8in 2/0 lugs; 2/0 wire split into 6948K851 red + 6948K831 black. 2026-12-10: +178 — 2/0 battery cabling → bulk McMaster 6948K76 (10 ft red + 10 ft black, $73.10 each) + 2× 6926K325 5/16in + 6× 6926K56 3/8in 2/0 lugs, replacing the $25.99 pre-lugged Amazon B0B3HD7CWP lot. 2026-12-10: +7 — 5026 #10-32 stud ends: 6926K309 4 AWG + 6926K306 6 AWG compression lugs. 2026-12-10: +21/+21/+21 — 5005 ANL stud ends: 7113K208 5/16in 10 AWG ring terminals (25-pack, inverter fuse) + 2× 6926K307 5/16in 6 AWG lugs (MPPT charge fuse). 2026-12-10: +16/+16/+16 — 7113K464 3/8in 10 AWG ring terminals (25-pack) for the 6006 M10 studs (inverter + PV disconnects). 2026-12-10: +15/+14/+14 — 7113K462 1/4in 10 AWG ring terminals (25-pack) for the inverter − busbar end. 2026-12-10: +13/+14/+14 — 7113K459 #8 ring terminals (25-pack) for the 5026 / busbar screw terminations. 2026-12-10: +90/+86/+82 — DC busbars registered (Blue Sea 2303 4-stud (−) + 2715 cover, 2301 (+), Waytek) + McMaster 1/4in compression lugs (2× 2/0, 3× 6 AWG, 3× 4 AWG). 2026-12-10: −94/−92/−90 — Panduit bonding kit dropped; the bond is a made-up cable from the spare 4 AWG spool + 2 ring lugs + a TEK screw. 2026-12-09: +12 — bonding kit re-priced $99.11 (RGCBNJ660P22, factory lug one end) + a 6 AWG ring lug for the busbar end. 2026-12-09: +73/+64/+55 — lighting relays firmed: 2× McMaster 9672K112 ($13.86) + 2× 8228K14 sockets ($12.71), 2× 6969N11 + 2× 6515N11 switch boxes ($14.77) + gland/nipple. 2026-12-09: −201/−185/−169 — D + F lighting relay-switched: 2× CPM-1 NEMA-4 6A pull switches ($121.99 ea, under-rated for Cct F's 8.8A) → 1× McMaster 6969N11 $9.64 switching 2× 12V ISO relays + IP65 switch box + 18/4 loop cable. 2026-12-09: +77/+78/+79 — 2nd 5m PVC trunk channel (the EP wall riser trunk; the ceiling trunk alone is 5.2m) + 6 riser saddle straps. 2026-12-08: +15 — master pump switch enclosure (McMaster 6515N11 $14.77). 2026-12-08: +23 — master pump switch firm (McMaster 8002K77 $36.35, was $12.99 est). 2026-12-08: +18 — drain-pump switch box cable glands (McMaster 7310K53 4× $4.42). 2026-12-08: +36 — drain-pump switch enclosures (McMaster 3831N13 2× $18.15). 2026-12-08: +16/+6/−4 — drain-pump switches S-05/S-03 firm (McMaster 8002K71 2× $18.01; box pending). 2026-12-08: +$10/+$15/+$20 — external power panel → recessed wall pan + interior cover hood (inside the ISO envelope). 2026-11-24: −$17 (rounded) — IP65 enclosure now the Gratury 290×190×140 stainless box, $24.99 (was Polycase $46.93). 2026-11-23c: +$40 — inverter DC protection specified as Blue Sea 5005 ANL holder + 40A ANL + Blue Sea 6006 ($79.64, was $40 est). 2026-11-23b: +$15 — wet-zone connectors moved to Waytek (Amphenol AT, $42.07 for 6 pairs). 2026-11-23: +$34/$33/$33 — MRBF fuse + holder and the pump busbar (now Blue Sea 2312) moved to Powerwerx. 2026-11-20: +$20/$30/$40 — drain-pump switches S-05/S-03 (SPST IP67, SKU pending). 2026-11-17: +$40 — inverter DC protection (40A ANL fuse + holder + dedicated DC disconnect, Circuit-E feed) backfilled: it was in the electrical-report §8 BOM but absent from parts.py, so the electrical total under-counted a part required by the Electrical Safety Report §7.6 rule 4. 2026-11-16b: −$32 — AWG rationalization (Option C): all DC distribution standardized to ONE 12 AWG hook-up gauge (retired the 14/16/18 AWG spools, −$84; 12 AWG qty 2→6 spools, +$52). 2026-11-16: +$5 — Circuit-C split (B′): master pump switch single-pole → 2-pole DPST ($7.99→$12.99) so one throw still kills both pump fuses after the tray-drain pump P-04 moved to its own fuse (C2); the C2 10A fuse + 16 AWG feed are within the existing fuse-pack/spool. 2026-10-07: +$27 led-channel 6→7 (Circuit-G 4th run over the tray center; strip stays 2 reels; the 12 AWG/15A rewire is cost-neutral — the 12 AWG spool was already in the BOM, 15A fuses are the Circuit-C pack). 2026-09-30: EP backboard no longer buys its own sheet (−$69) — a finish-agnostic backboard now nests on the chem-shelf UV-white sheet (Plywood Cut Sheets, group B). 2026-07-31: bonding-kit Panduit 6AWG jumper $95.79; wet-zone-connectors 6x DT pairs $27.42; ground-wire-4awg 20ft MTW $52; mppt-charge-fuse Powerwerx 5005 block $36.39 + Amazon BOJACK ANL60 3pk $6.99 = $43.38; led-connectors firm $31.90 (8 clamps + 2 LDK-8A dimmers); dielectric-grease $8.99; powerpole 100 housings $55, dielectric-grease $8.99, powerpole housings 100×$0.55. 2026-07-23: fuse block/MRBF/disconnect/ground-rod firmed. 2026-07-25: 2× E-stop → uxcell $12.74 + ext weatherproof box (IP65) −$56. 2026-07-26: ML-RBS contactor re-sourced Powerwerx $348.59 → Inverter Supply $263.84 (−$85). 2026-07-27: pull-cord switch sourced americandoorsupply NEMA-4 $121.99 ×2 +$228. 2026-07-28: external power panel → IP-rated McMaster enclosure 7335K231+plate+hw $291.91, retired the flush Al plate+gasket (+$253/+$232)"),
]


FRONT_BOARD_MID = 399  # pinhole disc holder BOM low — DERIVED: = parts.system_total('front-board')[0] (reconciled by parts.self_check → EXPECTED['front-board'])  (2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): ring + seat plate stock #1248 1/4 × 12 × 12in $73.46 (was $100.31), −25/−25/−25. 2026-12-22: gasket firm, McMaster 1370N342 3/32 × 12 × 12in neoprene $9.23 (was est. $12–20), −3/−3/−11. 2026-12-22: plate stock firm, Metal Supermarkets 3/8 × 8 × 8in $105.21 + 1/4 × 8 × 12in $100.31 (est. was $60–85), +146/+146/+121. 2026-12-22: turned Ø180 plate + O-ring → waterjet 3/8 + 1/4in 6061 plates + 3/32in neoprene gasket; CNC $150–350 → waterjet $60–120, −59/−59/−166. 2026-12-21: retaining-ring screws → 4 star knobs 2907T56, −19/−19/−19. 2026-10-01: pdh thumb-screws/mount-bolts SKUs firmed)
FRONT_BOARD_HIGH = 579 # BOM high = parts.system_total('front-board')[1] (waterjet seat + aperture plates + ring, gasket + washer, anodize, pinhole board set, Copal lens board, hardware)


def _sec(sid: str) -> Section:
    return next(s for s in SECTIONS if s.sid == sid)


def emit_funding_level1() -> str:
    """funding-proposal.md Level 1 — Core Build: each section's Mid + the (separate) front board,
    plus 10% contingency. A 2nd VIEW of the same costing source (so it can't drift)."""
    rows = [
        ("20ft container (Cargo Worthy grade) + delivery", _sec("1").mid),
        ("Interior conversion (light-seal, paint, ventilation, door)", _sec("2").mid),
        ("Pinhole plate (0.05mm aluminum shim, interchangeable frame)", _sec("3").mid),
        ("Film plane mechanism (4-corner U-channel + acetal skate + ball-joint rod end)", _sec("4").mid),
        ("Pinhole disc holder (front board)", FRONT_BOARD_MID),
        ("Housed revolving-door light trap (plastic-skin Ø800 housing + C-shell drum, bearings, seals, fabrication)", _sec("6").mid),
        ("Processing water system (tray, spray bar, 3-stage filtration, IBC stacking frame)", _sec("5").mid),
        ("Power & electrical (600W solar · LiFePO4 · MPPT · distribution · protection · lighting)", _sec("5a").mid),
        ("Ventilation & cooling (2 fans · evap cooler + 12V→120V inverter · light-safe ducting)", _sec("5b").mid),
        ("Perimeter walkway (4 sections + drum-exit punch-out)", _sec("6a").mid),
        ("Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays + door frame)", _sec("6b").mid),
        ("Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle)", _sec("6c").mid),
        ("Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + tap trunk extension)", _sec("6d").mid),
        ("Cyanotype chemistry + muslin substrate (50-print run, Standard tier)", _sec("7").mid),
    ]
    sub = sum(v for _, v in rows)
    cont = _r(sub * 0.10, 10)
    out = ["| Item | Cost |", "|------|------|"]
    out += [f"| {label} | ${v:,} |" for label, v in rows]
    out.append(f"| Contingency (10%) | ~${cont:,} |")
    out.append(f"| **Level 1 total** | **~${sub + cont:,}** |")
    return "\n".join(out)


def emit_master_summary() -> str:
    """master-shopping-list.md summary — 3rd VIEW (Low/High, the master's groupings) from costing.
    Excludes transport/permits (master = base build + 50-print run); adds tools + safety (§10/§11)."""
    rows = [
        ("1. Container & delivery", _sec("1")),
        ("2. Interior conversion (light-seal, paint, ventilation)", _sec("2")),
        ("3. Pinhole optics plate", _sec("3")),
        ("4. Film plane mechanism (4-corner U-channel + acetal skate + 304 cross-slide + rod end, incl. wall-seat saddles)", _sec("4")),
        ("5. Print washing — water system (incl. IBC stacking frame)", _sec("5")),
        ("6. Electrical — power, circuits, wiring", _sec("5a")),
        ("7. Housed revolving-door light lock (plastic-skin custom fabrication)", _sec("6")),
        ("7a. Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays + door frame)", _sec("6b")),
        ("7b. Perimeter walkway (4 sections + drum-exit punch-out)", _sec("6a")),
        ("7c. Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + cam latches + B2 bay + pull handle)", _sec("6c")),
        ("7d. Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + TAP-01 trunk extension)", _sec("6d")),
        ("8. Cooling & ventilation", _sec("5b")),
        ("9. Printmaking chemistry — cyanotype, 50 prints (Low = Lean, High = Rich tier)", _sec("7")),
        ("10. Printmaking tools & consumables", TOOLS),
        ("11. Safety & PPE", SAFETY),
    ]
    out = ["| Area | Low | High |", "|------|-----|------|"]
    lo = hi = 0
    for label, s in rows:
        out.append(f"| {label} | ${s.low:,} | ${s.high:,} |")
        lo, hi = lo + s.low, hi + s.high
    out.append(f"| **TOTAL (base build + 50-print run)** | **~${lo:,}** | **~${hi:,}** |")
    return "\n".join(out)


def master_total() -> tuple:
    ids = ("1", "2", "3", "4", "5", "5a", "6", "6b", "6c", "6d", "6a", "5b", "7")
    lo = sum(_sec(i).low for i in ids) + TOOLS.low + SAFETY.low
    hi = sum(_sec(i).high for i in ids) + TOOLS.high + SAFETY.high
    return (lo, hi)


def funding_level1_total() -> int:
    sub = (_sec("1").mid + _sec("2").mid + _sec("3").mid + _sec("4").mid + FRONT_BOARD_MID
           + _sec("6").mid + _sec("5").mid + _sec("5a").mid + _sec("5b").mid + _sec("6a").mid
           + _sec("6b").mid + _sec("6c").mid + _sec("6d").mid + _sec("7").mid)
    return sub + _r(sub * 0.10, 10)


# Funding-proposal Level 2/3 ranges (deployment + documentation — funding-doc-specific, not in the
# 13 build sections). The combined first-year band is computed from them + Level 1.
FUNDING_DEPLOYMENTS = 3   # public deployments in the funded year (Timeline §7, Dissemination §8)
FUNDING_L2_ITEMS = (      # (row label, low, high) for ONE deployment
    ("Commercial transport (short haul, 30–100 miles, round trip)", 1000, 2400),
    ("Location permit (public land, non-commercial art use)", 0, 300),
    ("Water resupply (one fill of the clean-water tanks)", 25, 50),
)
WASTE_COLLECTION = "Waste-water collection (licensed hauler, one pickup)"   # unpriced: no quote yet, shown as TBC
FUNDING_L2 = tuple(FUNDING_DEPLOYMENTS * sum(r[i] for r in FUNDING_L2_ITEMS) for i in (1, 2))   # all deployments
FUNDING_L3 = (2000, 5000) # videography ($1,000–2,500) + photography ($500–1,000) + publication ($500–1,500)


def emit_funding_level2() -> str:
    """funding-proposal.md Level 2 — the per-deployment items and the total for every funded deployment."""
    n = FUNDING_DEPLOYMENTS
    out = [f"| Item | One deployment | {n} deployments |", "|------|------|------|"]
    out += [f"| {label} | ${lo:,}–{hi:,} | ${n * lo:,}–{n * hi:,} |" for label, lo, hi in FUNDING_L2_ITEMS]
    out.append(f"| {WASTE_COLLECTION} | TBC | TBC |")
    one = tuple(sum(r[i] for r in FUNDING_L2_ITEMS) for i in (1, 2))
    out.append(f"| **Level 2 total, before waste collection** | **~${one[0]:,}–{one[1]:,}** | **~${FUNDING_L2[0]:,}–{FUNDING_L2[1]:,}** |")
    return "\n".join(out)


def funding_combined() -> tuple[int, int]:
    l1 = funding_level1_total()
    return (l1 + FUNDING_L2[0] + FUNDING_L3[0], l1 + FUNDING_L2[1] + FUNDING_L3[1])


# ── §11 Complete Budget Scenarios — the build rows are pulled from the costing sections (Low for A,
# Mid for B) so they can't drift; the grade/transport/permit/lens choices that AREN'T a section
# midpoint are explicit editorial picks. Totals are computed. (Generating this corrected a couple of
# hand-maintained drifts: scenario-B light trap 1,800 -> the §6 Mid 1,802, and the derived C figures.)
SCEN_A = {"container": 1800, "transport": 400, "permits": 50} # WWT grade, local deployment
SCEN_B = {"container": 3150, "lens": 800, "transport": 900, "permits": 300}
SCEN_C = {"trailer": 35000, "truck_lo": 50000, "truck_hi": 80000}


def _scenario_a_rows() -> list:
    return [
        ("Container (WWT) + delivery", SCEN_A["container"]),
        ("Interior conversion (minimal)", _sec("2").low),
        ("Pinhole plate", _sec("3").low),
        ("Film plane mechanism (4-corner U-channel + rod end, incl. wall-seat saddles)", _sec("4").low),
        ("Water system (incl. processing tray, spray bar, IBC stacking frame)", _sec("5").low),
        ("Power & electrical system (solar · 1× LiFePO4 · distribution · lighting · protection · master pump switch)", _sec("5a").low),
        ("Ventilation & cooling system (2 fans · evap cooler + inverter · light-safe baffle-duct fab · shade canopy)", _sec("5b").low),
        ("Revolving drum light trap (plastic-skin custom fabrication)", _sec("6").low),
        ("Perimeter walkway (4 sections, removable, GRP grating)", _sec("6a").low),
        ("Panel swing pivot + fixed door frame (Ø89 pivot + bearings + cage + wall stays + door frame)", _sec("6b").low),
        ("Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle)", _sec("6c").low),
        ("Chemistry prep shelf (fold-down board + tap trunk extension)", _sec("6d").low),
        ("Cyanotype chemistry + substrate (50 prints)", _sec("7").low),
        ("Transport per deployment (local)", SCEN_A["transport"]),
        ("Permits (minimal)", SCEN_A["permits"]),
    ]


def _scenario_b_rows() -> list:
    return [
        ("Container (CW) + delivery", SCEN_B["container"]),
        ("Interior conversion (full)", _sec("2").mid),
        ("Pinhole plate", _sec("3").mid),
        ("Film plane mechanism (4-corner U-channel + rod end + wall-seat saddles)", _sec("4").mid),
        ("Water system (incl. processing tray, spray bar, IBC stacking frame)", _sec("5").mid),
        ("Power & electrical system (solar · 1× LiFePO4 · distribution · lighting · protection · master pump switch)", _sec("5a").mid),
        ("Ventilation & cooling system (2 fans · evap cooler + inverter · light-safe baffle-duct fab · shade canopy)", _sec("5b").mid),
        ("Revolving drum light trap (plastic-skin custom fabrication)", _sec("6").mid),
        ("Perimeter walkway (4 sections, removable, GRP grating)", _sec("6a").mid),
        ("Panel swing pivot + fixed door frame (Ø89 pivot + bearings + cage + wall stays + door frame)", _sec("6b").mid),
        ("Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay + handle)", _sec("6c").mid),
        ("Chemistry prep shelf (fold-down board + tap trunk extension)", _sec("6d").mid),
        ("Cyanotype chemistry + substrate (50 prints)", _sec("7").mid),
        ("Rodenstock Apo-Ronar 1,200mm lens", SCEN_B["lens"]),
        ("Transport per deployment (50–100 miles)", SCEN_B["transport"]),
        ("Permits (typical public land)", SCEN_B["permits"]),
    ]


def _scen_table(rows: list, total_label: str) -> str:
    out = ["| Item | Cost |", "|------|------|"]
    for lbl, v in rows:
        out.append(f"| {lbl} | ${v:,} |")
    out.append(f"| **{total_label}** | **~${sum(v for _, v in rows):,}** |")
    return "\n".join(out)


def emit_scenario_a() -> str:
    return _scen_table(_scenario_a_rows(), "Scenario A total")


def emit_scenario_b() -> str:
    return _scen_table(_scenario_b_rows(), "Scenario B total (excl. CDL)")


def emit_scenario_c() -> str:
    b_less = sum(v for _, v in _scenario_b_rows()) - SCEN_B["transport"] # B build, owned transport
    base = b_less + cdl_band()[2] + SCEN_C["trailer"]
    rows = [
        (f"Scenario B build (less the ${SCEN_B['transport']:,} commercial transport, replaced here by owned transport)", f"${b_less:,}"),
        ("CDL Class A training + medical + DMV", f"${cdl_band()[2]:,}"),
        ("QuickLoadz self-loading trailer", f"${SCEN_C['trailer']:,}"),
        ("Ford F-350+ pickup (if needed)", f"${SCEN_C['truck_lo']:,}–${SCEN_C['truck_hi']:,} (new)"),
    ]
    out = ["| Item | Cost |", "|------|------|"]
    for lbl, v in rows:
        out.append(f"| {lbl} | {v} |")
    out.append(f"| **Scenario C total** | **~${base + SCEN_C['truck_lo']:,}–${base + SCEN_C['truck_hi']:,}** |")
    return "\n".join(out)


# ── cost-analysis-report.md — §2 capital/recurring buckets + §3 system ranking, both DERIVED from the
# section Mids (this report summarises the Mid column), so they can't drift. Generating §3 + the
# water-% inline also retired the stale '28%' the prose carried from the old water/capital figures.
_CA = "cost-analysis-report.md"
_OM = "operating-manual.md"
_IBC = "ibc-stacking-report.md"
_PT = "processing-tray-and-spray-bar.md"
_ELEC = "electrical-report.md"
_VENT = "ventilation-report.md"
_FPM = "film-plane-mechanism-report.md"
_FC = "film-clamp-mechanism-report.md"
_HP = "hinged-panel-report.md"
_LTS = "light-trap-selection.md"


def capital_mid() -> int:
    """One-time build capital = grand Mid − consumable (§7) − recurring transport (§8) − permits (§9)."""
    return grand_total()[1] - _sec("7").mid - _sec("8").mid - _sec("9").mid


def _pct(mid: int, cap: int) -> str:
    p = mid / cap * 100
    return f"{round(p)}%" if p >= 1 else f"{p:.1f}%"


# ── §4 (cost-analysis-report.md) savings levers ──────────────────────────────
# Each lever's saving is a DELTA (as-built − alternative). Bucket A (done): the container-grade
# lever is a true computed subtraction (CW − WWT, straight off the scenario layer), and the §4
# roll-up + percentage are computed sums of the levers below; the remaining bands are single-
# sourced here as declared estimates (they were hand-typed in the report). This ends the
# duplication and lets the roll-up cascade.
# Bucket B (COMPLETE 2026-07-05): solar is now a computed subtraction (drop 1×
# solar-panel-200w), and modeling against the BOM showed the battery "lever" was phantom — the
# standard is ALREADY 1×100Ah — so it was dropped from the roll-up (see the SAVINGS_LEVERS note
# below). The roll-up (the figure that drives the report) and both still-available levers
# (container, solar) derive. The decided levers (tray, battery, valves) keep their declared estimate
# bands BY DESIGN — each is a path NOT taken (decided against or already standard), so pricing a full
# alternative BOM (poly tray) would single-source
# numbers for options that will never be built. Nothing here is pending.
def _lever_container() -> int:
    return SCEN_B["container"] - SCEN_A["container"] # CW − WWT grade delta (computed)


# (id, low, high, in_rollup) — only levers that are STILL AVAILABLE feed the §4 roll-up.
# Bucket B (2026-07-05): modeling the battery against the as-built BOM showed it is NOT an available
# saving, so it was dropped from the roll-up (it was double-counting):
# • battery — the costed standard is already 1×100Ah ($350); there is no 200→100Ah drop to make. A
# 2nd pack is a +$375 optional UPGRADE (parts.py lifepo4-100ah note), i.e. an ADD, not a save.
# The available levers: container (computed CW−WWT), solar (computed = drop 1× solar-panel-200w), and
# tray (still a declared band — a chem-compatible poly-tray alternative isn't costed yet).
SAVINGS_LEVERS = [
    ("container", _lever_container(), _lever_container(), True),
    ("tray", 600, 1000, False), # #2 DECIDED 2026-07-05: KEEP 304 SS (poly needs a support frame over the 4.5m span + poly-weld fab; SS is self-supporting + durable) — declined, out of the roll-up
    ("battery", 375, 375, False), # #3 standard is 1×100Ah; the 2nd pack is a +$375 UPGRADE, not a saving
    ("solar", 133, 133, True), # #4 computed: drop 1× solar-panel-200w ($133 low=high, parts.py)
    ("valves", 100, 200, False), # #5 estimate — no specced alternative
]


def _lever(name: str) -> tuple:
    return next((lo, hi) for n, lo, hi, _ in SAVINGS_LEVERS if n == name)


def _savings_rollup() -> tuple:
    lo = sum(lo for _, lo, _, inc in SAVINGS_LEVERS if inc)
    hi = sum(hi for _, _, hi, inc in SAVINGS_LEVERS if inc)
    return (round(lo / 50) * 50, round(hi / 50) * 50) # ~rounded to $50 (levers are estimates)


def _savings_pct() -> tuple:
    lo = sum(lo for _, lo, _, inc in SAVINGS_LEVERS if inc)
    hi = sum(hi for _, _, hi, inc in SAVINGS_LEVERS if inc)
    cap = capital_mid()
    return (round(100 * lo / cap), round(100 * hi / cap))


def emit_ca_buckets() -> str:
    return "\n".join([
        "| Bucket | Mid | What it is |",
        "|---|--:|---|",
        f"| **Capital build** (one-time hardware) | **${capital_mid():,}** | The systems you build once — this is where build-savings live |",
        f"| Consumable (per 50-print batch) | ${_sec('7').mid:,} | Cyanotype chemistry + substrate (Standard ½-Ware) — recurs every batch |",
        f"| Recurring (per deployment) | ${_sec('8').mid:,} | Commercial-hire transport |",
        f"| Soft / regulatory | ${_sec('9').mid:,} | Licenses & permits |",
    ])


# (system label, section id, note) — the §3 ranking, sorted by Mid descending in the emitter.
_CA_SYSTEMS = [
    ("Processing water system", "5", "Tray (304 SS) + IBC frame dominate"),
    ("Film-plane mechanism", "4", "Carriages, Option-A 304 cross-slides, muslin spring clips, wall-seat saddles"),
    ("Container + delivery", "1", "Grade-dependent (CW vs WWT)"),
    ("Power & electrical", "5a", "Battery + solar + distribution + protection"),
    ("Perimeter walkway", "6a", "GRP grating + steel cantilevers"),
    ("Light lock", "6", "Plastic-skin custom fabrication"),
    ("Swing pivot", "6b", "Pivot post + bearings + cage + fixed RHS door frame"),
    ("Hinged panel structure", "6c", "Stepped frame + HDPE skins + Al core + EPDM + latches + B2 bay"),
    ("Chemistry prep shelf", "6d", "Fold-down UV-white ply board + hinge/stays + tap extension"),
    ("Interior conversion", "2", "Insulation, sealing, safelight"),
    ("Ventilation & cooling", "5b", "Fans + cooler + inverter + baffle-duct fab + canopy"),
    ("Optics — pinhole", "3", "Trivial (it is a pinhole)"),
]


def emit_ca_ranking() -> str:
    cap = capital_mid()
    rows = sorted(((lbl, _sec(sid).mid, note) for lbl, sid, note in _CA_SYSTEMS), key=lambda r: -r[1])
    out = ["| System | Mid | % of capital | Notes |", "|---|--:|--:|---|"]
    for lbl, mid, note in rows:
        out.append(f"| **{lbl}** | ${mid:,} | {_pct(mid, cap)} | {note} |")
    return "\n".join(out)


def emit_section_table(items: list[LineItem], total_label: str) -> str:
    """Generate a Low/Mid/High line-item table with a COMPUTED total row."""
    rows = ["| Item | Low | Mid | High | Notes |", "|------|-----|-----|------|-------|"]
    for i in items:
        rows.append(f"| {i.label} | ${i.low:,} | ${i.mid:,} | ${i.high:,} | {i.note} |")
    lo, mid, hi = total(items)
    rows.append(f"| **{total_label}** | **${lo:,}** | **${mid:,}** | **${hi:,}** | |")
    return "\n".join(rows)


# ── Sourced research quotes (project-cost-breakdown.md §2, §4.2, §11–§13) ──────────────────────
# Not line items: market quotes the budget cites but does not buy. Each is restated more than once
# in the cost breakdown, so it lives here once and is injected everywhere (low, high[, mid]).
LENS_OPT = (400, 800, 1500)            # used large-format lens, low/mid/high — lens-options.md
DELIVERY_LOCAL = (300, 500)            # commercial tilt-bed hire, <30 miles — container-transport-options.md
DELIVERY_SHORT = (500, 1200)           # 30–100 miles
DELIVERY_LONG = (1200, 2500)           # 100–300 miles, semi flatbed
DELIVERY_XC = (3500, 6000)             # >1,000 miles
TRAILER_QUICKLOADZ = (30000, 40000)    # QuickLoadz 20k self-loading trailer
CDL_MEDICAL = (75, 150)                # DOT medical examination
CDL_DMV = (170, 220)                   # CLP + CDL + test fees
CDL_SCHOOL_BUDGET = (2000, 3000)       # budget private school, Class A
CDL_SCHOOL_MID = (4000, 6200)          # mid-range / community college, Class A
PERMIT_LOCATION = (0, 200, 500)        # location permit per deployment, low/mid/high (estimate)
BUSINESS_LICENSE = (10, 25, 50)        # annual business license, prorated per deployment
PERMIT_MISC = (0, 75, 200)             # insurance certificate, site access
WATER_RESUPPLY = (25, 50)              # Blue resupply per deployment, tanker
TANKER_PER_GAL = 0.01                  # tanker water, $/gal
FILTER_PER_PRINT = 5                   # est. — F-1..F-3 cartridge wear amortized (~40–60 print lives)


def cdl_allin(school: tuple[int, int]) -> tuple[int, int]:
    return (school[0] + CDL_MEDICAL[0] + CDL_DMV[0], school[1] + CDL_MEDICAL[1] + CDL_DMV[1])


def cdl_band() -> tuple[int, int, int]:
    """Low = budget school all-in; Mid/High = community-college all-in range."""
    return (cdl_allin(CDL_SCHOOL_BUDGET)[0], cdl_allin(CDL_SCHOOL_MID)[0], cdl_allin(CDL_SCHOOL_MID)[1])


def licenses_permits_rows() -> list:
    return [("CDL Class A — training + DOT medical + DMV (High only: self-haul; one-time, §12.1)", (0, 0, cdl_band()[2])),
            ("Location permit (§12.2)", PERMIT_LOCATION),
            ("Business license (annual, prorated)", BUSINESS_LICENSE),
            ("Misc. (insurance certificate, site access)", PERMIT_MISC)]


def licenses_permits() -> tuple[int, int, int]:
    rows = licenses_permits_rows()
    return tuple(sum(t[i] for _, t in rows) for i in range(3))


def _rng(t: tuple, sep: str = "–") -> str:
    return f"${t[0]:,}{sep}${t[-1]:,}"


def emit_optional_additions() -> str:
    """Summary 'optional additions' — derived from the sourced quotes above."""
    trailer = (TRAILER_QUICKLOADZ[0], (TRAILER_QUICKLOADZ[0] + TRAILER_QUICKLOADZ[1]) // 2, TRAILER_QUICKLOADZ[1])
    rows = ["| Optional item | Low | Mid | High |", "|---------------|-----|-----|------|"]
    for lbl, (lo, mid, hi) in (("Lens (Rodenstock / Nikkor, used)", LENS_OPT),
                               ("Own transport vehicle (QuickLoadz trailer)", trailer)):
        rows.append(f"| {lbl} | ${lo:,} | ${mid:,} | ${hi:,} |")
    return "\n".join(rows)


def emit_cdl_table() -> str:
    rows = ["| Item | Cost† |", "|------|-------|"]
    for lbl, t in (("DOT medical examination", CDL_MEDICAL), ("DMV fees (CLP + CDL + tests)", CDL_DMV),
                   ("CDL training — budget private school (Class A)", CDL_SCHOOL_BUDGET),
                   ("CDL training — mid-range / community college (Class A)", CDL_SCHOOL_MID)):
        rows.append(f"| {lbl} | {_rng(t)} |")
    rows.append(f"| **CDL all-in (community college + medical + DMV)** | **~{_rng(cdl_allin(CDL_SCHOOL_MID))}** |")
    return "\n".join(rows)


def emit_licenses_permits() -> str:
    out = ["| Item | Low | Mid | High |", "|------|-----|-----|------|"]
    out += [f"| {lbl} | ${t[0]:,} | ${t[1]:,} | ${t[2]:,} |" for lbl, t in licenses_permits_rows()]
    lo, mid, hi = licenses_permits()
    out.append(f"| **9. Licenses & permits total** | **${lo:,}** | **${mid:,}** | **${hi:,}** |")
    return "\n".join(out)


def _std_chem_per_print() -> float:
    c = by_key("standard")
    return (c["amfe"] + c["ferri"]) / PRINTS


def emit_running_per_print() -> str:
    water = BLUE_PER_PRINT_GAL * TANKER_PER_GAL
    rows = [("Muslin substrate", muslin_cost() / PRINTS),
            ("Sensitizer chemistry (Standard tier)", _std_chem_per_print()),
            (f"Water ({BLUE_PER_PRINT_GAL} gal Blue, tanker at ~${TANKER_PER_GAL:.2f}/gal)", water),
            ("Processing consumables (liner, gloves, citric acid, pH)", PER_PRINT_CONSUMABLES),
            ("Filter cartridges, amortized (est.)", FILTER_PER_PRINT),
            ("Roller, brush and glove restock (one printing session)", CONSUMABLES_RESTOCK_PER_SESSION)]
    out = ["| Item | Cost |", "|------|------|"]
    out += [f"| {lbl} | ~${v:.2f} |" if v < 1 else f"| {lbl} | ~${v:.0f} |" for lbl, v in rows]
    out.append(f"| **Per-print running cost** | **~${sum(v for _, v in rows):.0f}** |")
    return "\n".join(out)


def emit_running_per_deployment() -> str:
    d = next(i for i in CONTAINER if i.label.startswith("Delivery"))
    tr = (d.low, d.high)
    rows = [("Transport (short haul, commercial hire — §2 delivery line)", tr),
            ("Water resupply (tanker)", WATER_RESUPPLY),
            ("Location permit (§12.3)", (PERMIT_LOCATION[0], PERMIT_LOCATION[-1]))]
    out = ["| Item | Cost |", "|------|------|"]
    out += [f"| {lbl} | {_rng(t)} |" for lbl, t in rows]
    out.append(f"| {WASTE_COLLECTION} | TBC |")
    out.append(f"| **Per-deployment overhead, before waste collection** | **~{_rng((sum(t[0] for _, t in rows), sum(t[1] for _, t in rows)))}** |")
    return "\n".join(out)


# ── Whole-build scenario table (project-cost-breakdown.md "Executive Cost Summary") ──
# Each section's (Low, Mid, High). §7 Printmaking is COMPUTED from the tiers above; the others
# are section totals owned here as data (sub-line-item ownership migrates in section by section).
# The grand TOTAL is *summed*, so it can never drift from its rows — the re-sum is automatic.
@dataclass(frozen=True)
class Section:
    sid: str
    label: str
    low: int
    mid: int
    high: int


def _printmaking_section() -> Section:
    lo, mid, hi = printmaking_scenario()
    return Section("7", "Printmaking — 50 prints (cyanotype; Low=Lean, Mid=Standard, High=Rich tier)", lo, mid, hi)


# Labels match the cost-breakdown "Executive Cost Summary" EXACTLY, so emit_scenario_table()
# regenerates that table verbatim — it is INJECTED into the <!-- costing:scenario --> block, and
# the linter gate fails if the doc block ever diverges. (Computed totals where a line-item list
# owns the section; direct values for the estimate/BOM sections 4/5a/8/9.)
SECTIONS = [
    Section("1", "Container purchase & delivery", *total(CONTAINER)),
    Section("2", "Interior conversion", *total(INTERIOR)),
    Section("3", "Optics — pinhole wall interface", *total(OPTICS)),
    Section("4", "Film plane mechanism (4-corner U-channel + acetal skate + rod end, incl. wall-seat saddles)", *total(FILM)),
    Section("5", "Processing water system (incl. tray, spray bar, IBC stacking frame)", *total(WATER)),
    Section("5a", "Power & electrical system (solar · 1× LiFePO4 · MPPT · distribution · lighting · protection · master pump switch + drain-pump switches)", 4979, 5279, 5578), # KEEP IN SYNC WITH EXPECTED["power"] / total(POWER) — grand_total() sums this Section, not the POWER line items
    Section("5b", "Ventilation & cooling system (2 fans · evap cooler **+ 12V→120V inverter** · light-safe baffle-duct fab · shade canopy)",
            total(VENTILATION)[0], total(VENTILATION)[0] + 60, total(VENTILATION)[0] + 150),
    Section("6", "Housed revolving-door light lock (plastic-skin custom fabrication)", *total(LIGHTLOCK)),
    Section("6a", "Perimeter walkway (4 sections + drum-exit punch-out)", *total(WALKWAY)),
    Section("6b", "Panel swing pivot + fixed door frame (Ø89 post + bearings + cage + wall stays)", *total(SWINGPIVOT)),
    Section("6c", "Hinged panel structure (stepped frame + HDPE skins + Al core + EPDM + cam latches + B2 bay + pull handle)", *total(PANEL)),
    Section("6d", "Chemistry prep shelf (fold-down UV-white ply board + hinge/stays + TAP-01 trunk extension)", *total(SHELF)),
    _printmaking_section(),
    Section("8", "Transportation (per deployment)", 300, 750, 2000),
    Section("9", "Licenses & permits (per-deployment permits; High adds CDL)", *licenses_permits()),
]

# Master-shopping-list-only sections (not in the cost-breakdown's 13). Low/Mid/High estimates.
# Both reconcile to the parts registry (systems print-tools / safety); their SKUs are still pending.
TOOLS_ITEMS = [LineItem("Printmaking tools — foam rollers + brushes, UV glasses, aprons, red headlamps, timer, step stool, spray bottles, pH strips, roller trays, mixing jugs, funnel, paper filters, scale, thermo-hygrometer, level, gaffer tape + one session's consumables restock", 353, 353, 353, "2026-12-02: +$4 paper filters (sensitizer crystals, manual §2.4.5). 2026-11-23b: +$109 — the manual §0.4 checklist tools added to the registry (SKU pending). 2026-11-23: registry-backed (print-tools), estimates pending SKUs; +$50 consumables restock (one session); was a $350–500 band incl. a consumables contingency"),
               LineItem("Sensitizer-trial test targets — 21-step transmission step tablet + Q-13 reflection gray scale (sensitizer-trials.md Appendix A)", 83, 83, 83, "2026-12-02e: step tablet → calibrated T2115C $24.25 (Stouffer). 2026-12-02d: step tablet firmed $9.25 Stouffer direct ($20 minimum order = high). 2026-12-02b: Q-13 firmed $58.50 (B&H); step tablet est $15.50–20. 2026-12-02: registry-backed (print-tools)")]
SAFETY_ITEMS = [LineItem("Safety & PPE — first aid kit, ABC extinguisher, GFCI + voltage testers, sunscreen, water jugs", 162, 162, 162, "2026-11-23: registry-backed (safety), estimates pending SKUs; was a $120–180 band")]
TOOLS = Section("10", "Printmaking tools & consumables", *total(TOOLS_ITEMS))
SAFETY = Section("11", "Safety & PPE", *total(SAFETY_ITEMS))


def grand_total() -> tuple[int, int, int]:
    return (sum(s.low for s in SECTIONS),
            sum(s.mid for s in SECTIONS),
            sum(s.high for s in SECTIONS))


# ── Registry reconciliation (parts.py is the procurement source of record) ───────────────────────
# Each registry-backed section's firm low/high must equal the sum of its constituent registry
# systems' parts.system_total. The mid + the scenario bands on 5a/5b/7/8/9 are costing-only (a thin
# budgeting layer the procurement registry deliberately doesn't carry), so those are not asserted here.
_SECTION_SYSTEMS = {
    "1": ["container"], "2": ["interior"], "3": ["optics"], "4": ["film", "clamp"],
    "5": ["water", "ibc-frame", "tray", "spray"], "6": ["lightlock"], "6a": ["walkway"],
    "6b": ["swing", "door"], "6c": ["panel"], "6d": ["shelf"],
}


def check_registry() -> list[str]:
    """Linter helper: every registry-backed section's (low, high) == sum of its registry systems."""
    import parts # late import — parts imports costing
    errs = []
    for sid, syss in _SECTION_SYSTEMS.items():
        sec = _sec(sid)
        lo = sum(parts.system_total(s)[0] for s in syss)
        hi = sum(parts.system_total(s)[1] for s in syss)
        if (sec.low, sec.high) != (lo, hi):
            errs.append(f"§{sid} {syss}: costing ({sec.low}, {sec.high}) != registry ({lo}, {hi})")
    return errs


def emit_scenario_table() -> str:
    rows = ["| Category | Low | Mid | High |", "|----------|-----|-----|------|"]
    for s in SECTIONS:
        rows.append(f"| **{s.sid}. {s.label}** | ${s.low:,} | ${s.mid:,} | ${s.high:,} |")
    lo, mid, hi = grand_total()
    rows.append(f"| **TOTAL (excl. own transport, lens)** | **${lo:,}** | **${mid:,}** | **${hi:,}** |")
    return "\n".join(rows)


# ── Block injector — make the doc cost tables true OUTPUTS of costing.py ──────
# Each doc wraps a table in `<!-- BEGIN costing:KEY -->` / `<!-- END costing:KEY -->`. Two styles:
# WHOLE — the table is regenerated entirely from a generator fn (scenario, §7.1).
# DETAIL — NUMBERS-ONLY: rewrite just the value cells (cols 1..len(fields)) from the line items,
# preserving the doc's labels / Notes / format. Handles Low/Mid/High and Low/High
# tables, with or without a Notes column. inject() regenerates; the linter gate
# (check_blocks) blocks a commit if any block ever diverges from costing.py.
_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_F = "project-cost-breakdown.md"


def _whole_blocks() -> dict:
    return {"scenario": (_F, emit_scenario_table), "chemistry-7-1": (_F, emit_cost_breakdown_7_1),
            "scenario-a": (_F, emit_scenario_a), "scenario-b": (_F, emit_scenario_b),
            "scenario-c": (_F, emit_scenario_c),
            "ca-buckets": (_CA, emit_ca_buckets), "ca-ranking": (_CA, emit_ca_ranking),
            "funding-level1": ("funding-proposal.md", emit_funding_level1),
            "funding-level2": ("funding-proposal.md", emit_funding_level2),
            "master-summary": ("master-shopping-list.md", emit_master_summary),
            "optional-additions": (_F, emit_optional_additions), "cdl": (_F, emit_cdl_table),
            "licenses-permits": (_F, emit_licenses_permits),
            "running-per-print": (_F, emit_running_per_print),
            "running-per-deployment": (_F, emit_running_per_deployment),
            "ct-mass-balance": ("chemistry-toxicology-report.md", emit_mass_balance)}


def _detail_blocks() -> dict:
    lmh = ("low", "mid", "high")
    return {
        "container": (_F, CONTAINER, lmh), "interior": (_F, INTERIOR, lmh),
        "optics": (_F, OPTICS, lmh), "film": (_F, FILM, lmh), "water": (_F, WATER, ("low", "high")),
        "lightlock": (_F, LIGHTLOCK, lmh), "walkway": (_F, WALKWAY, lmh),
        "swingpivot": (_F, SWINGPIVOT, lmh),
    }


def _block_pat(key: str) -> "re.Pattern":
    return re.compile(r"(<!-- BEGIN costing:" + re.escape(key) + r" -->\n)(.*?)"
                      r"(\n<!-- END costing:" + re.escape(key) + r" -->)", re.DOTALL)


def _inline_pat(key: str) -> "re.Pattern":
    # INLINE block — a single generated value embedded mid-sentence (no surrounding newlines), so a
    # prose figure (e.g. the funding Level-1 total) is a true OUTPUT of costing.py while the pitch
    # prose stays hand-edited. The HTML-comment markers render invisibly in MkDocs.
    return re.compile(r"(<!-- BEGIN costing:" + re.escape(key) + r" -->)([^\n]*?)"
                      r"(<!-- END costing:" + re.escape(key) + r" -->)")


_FUND = "funding-proposal.md"
_PC = "process-comparison.md"


def _inline_blocks() -> dict:
    """key -> (file, fn) where fn() returns the exact inline string (the generated cost figure)."""
    lo, _mid, hi = grand_total()
    cl, ch = funding_combined()
    alt_docs = {"gum": [_PC, _F, _FUND], "gum1": _PC, "gum4": _PC}
    return {
        **{f"alt-{k}-run": ([_PC, _F], lambda k=k: f"${_r(alt_process_run(k), 10):,}") for k in _ALT_PROCESSES if k not in ("gum1", "gum4")},
        **{f"alt-{k}-pp": (alt_docs.get(k, [_PC, _F]), lambda k=k: f"${_r(alt_process_run(k) / PRINTS, 1)}") for k in _ALT_PROCESSES},
        "fund-l1-total": (_FUND, lambda: f"${funding_level1_total():,}"),
        "fund-scenario-span": (_FUND, lambda: f"${round(lo, -3):,}–${round(hi, -3):,}"),
        "fund-perprint": (_FUND, lambda: f"${_r(by_key('standard')['per_print'], 1):,}"),
        "fund-perprint-range": (_FUND, lambda: f"${_r(by_key('lean')['per_print'], 1)}–{_r(by_key('rich')['per_print'], 1)}"),
        "fund-50run": (_FUND, lambda: f"${_r(by_key('standard')['section_total'], 10):,}"),
        "fund-combined": (_FUND, lambda: f"${cl:,}–{ch:,}"),
        "fund-l2-total": (_FUND, lambda: f"${FUNDING_L2[0]:,}–{FUNDING_L2[1]:,}"),
        "alt-gum-chem": (_PC, lambda: f"${_r(gum_materials(GUM_COATS), 10):,}"),
        "alt-gum-dichromate-kg": (_PC, lambda: f"{_GUM_DICHROMATE_G * PRINTS * GUM_COATS / 1000:.1f}"),
        "alt-gum-arabic-kg": (_PC, lambda: f"{_GUM_ARABIC_G * PRINTS * GUM_COATS / 1000:.1f}"),
        # project-summary.md (the home page) spec table — was a stale $38 / $1,900 pair.
        "summary-perprint": ("project-summary.md", lambda: f"${_r(by_key('standard')['per_print'], 1):,}"),
        "summary-50run": ("project-summary.md", lambda: f"${_r(by_key('standard')['section_total'], 10):,}"),
        # project-cost-breakdown §10.3 process comparison — Cyanotype ALL-IN row (§10.1 per-print +
        # PER_PRINT_CONSUMABLES), so it stays tied to §7.1 instead of drifting.
        "s73-pp-std": ([_F, "photosensitive-plane-options.md"], lambda: f"${_pp('standard')}"),
        "s73-pp-range": ([_F, "photosensitive-plane-options.md"], lambda: f"${_pp('lean')}–{_pp('rich')}"),
        "s73-50run-std": (_F, lambda: f"${_pp('standard') * PRINTS:,}"),
        "s73-50run-range": (_F, lambda: f"${_pp('lean') * PRINTS:,}–{_pp('rich') * PRINTS:,}"),
        # cost-analysis-report.md prose figures.
        "ca-mid-total": (_CA, lambda: f"${grand_total()[1]:,}"),
        "ca-capital": (_CA, lambda: f"${capital_mid():,}"),
        "ca-consumable": (_CA, lambda: f"${_sec('7').mid:,}"),
        "ca-water-pct": (_CA, lambda: f"{round(_sec('5').mid / capital_mid() * 100)}"),
        # operating-manual.md §0.2/§0.3 chemistry tier masses (from the TIERS).
        "om-amfe-g-lean": (_OM, lambda: f"{_amfe_g('lean')}"),
        "om-amfe-g-standard": (_OM, lambda: f"{_amfe_g('standard')}"),
        "om-amfe-g-rich": (_OM, lambda: f"{_amfe_g('rich')}"),
        "om-amfe-kg-lean": ([_OM, "process-comparison.md"], lambda: _kg_fmt(_tier('lean').amfe_kg)),
        "pc-ferri-kg-lean": ("process-comparison.md", lambda: _kg_fmt(_tier('lean').ferri_kg)),
        "om-amfe-kg-standard": (_OM, lambda: _kg_fmt(_tier('standard').amfe_kg)),
        "om-amfe-kg-rich": (_OM, lambda: _kg_fmt(_tier('rich').amfe_kg)),
        "om-ferri-g-lean": (_OM, lambda: f"{_ferri_g('lean')}"),
        "om-ferri-g-standard": (_OM, lambda: f"{_ferri_g('standard')}"),
        "om-ferri-g-rich": (_OM, lambda: f"{_ferri_g('rich')}"),
        # project-cost-breakdown.md §10.1 tier masses + §10.2 per-print table (Standard tier).
        "pcb-muslin-run": (["project-cost-breakdown.md", "process-comparison.md"], lambda: f"${muslin_cost():,.0f}"),
        "run-lean":       (["process-comparison.md", "master-shopping-list.md"], lambda: f"${_r(by_key('lean')['section_total'], 10):,}"),
        "run-standard":   (["process-comparison.md", "master-shopping-list.md"], lambda: f"${_r(by_key('standard')['section_total'], 10):,}"),
        "run-rich":       ("master-shopping-list.md", lambda: f"${_r(by_key('rich')['section_total'], 10):,}"),
        "run-lean-chem":  ("process-comparison.md", lambda: f"${_r(by_key('lean')['section_total'] - muslin_cost(), 10):,}"),
        "pp-lean":        ("process-comparison.md", lambda: f"${int(by_key('lean')['section_total'] / PRINTS + 0.5)}"),
        "pp-standard":    ("process-comparison.md", lambda: f"${int(by_key('standard')['section_total'] / PRINTS + 0.5)}"),
        "pcb-muslin-rolls": ("project-cost-breakdown.md", lambda: f"{MUSLIN_ROLLS} × {MUSLIN_ROLL_YD}-yd bolts"),
        "pcb-muslin-yd": (["project-cost-breakdown.md", "chemistry-shopping-list.md", "process-comparison.md"], lambda: f"{MUSLIN_YARDS}"),
        "csl-muslin-sqft": ("process-comparison.md", lambda: f"{MUSLIN_SQFT_RUN:,}"),
        "csl-muslin-sqft-print": (["chemistry-shopping-list.md", "process-comparison.md"], lambda: f"{MUSLIN_AREA_SQFT}"),
        "csl-muslin-rolls": ("chemistry-shopping-list.md", lambda: f"{MUSLIN_ROLLS}"),
        "pcb-delivery-long": ("project-cost-breakdown.md", lambda: _rng(DELIVERY_LONG)),
        "pcb-delivery-local": ("project-cost-breakdown.md", lambda: f"{_rng(DELIVERY_LOCAL)}†"),
        "pcb-delivery-short": ("project-cost-breakdown.md", lambda: f"{_rng(DELIVERY_SHORT)}†"),
        "pcb-delivery-long-row": ("project-cost-breakdown.md", lambda: f"{_rng(DELIVERY_LONG)}†"),
        "pcb-delivery-xc": ("project-cost-breakdown.md", lambda: f"{_rng(DELIVERY_XC)}†"),
        "pcb-trailer": ("project-cost-breakdown.md", lambda: f"{_rng(TRAILER_QUICKLOADZ)}†"),
        "pcb-lens-range": ("project-cost-breakdown.md", lambda: _rng((LENS_OPT[0], LENS_OPT[2]))),
        "pcb-permit-range": ("project-cost-breakdown.md", lambda: _rng((PERMIT_LOCATION[0], PERMIT_LOCATION[2]))),
        "pcb-tier-x": ("project-cost-breakdown.md", lambda: f"{_TIER_SPEC[-1][2] / _TIER_SPEC[0][2]:g}"),
        "pcb-cov-range": ("project-cost-breakdown.md", lambda: f"{SENSITIZER_ML_PER_M2_COAT_LO}–{SENSITIZER_ML_PER_M2_COAT_HI}"),
        "pcb-cov-x": ("project-cost-breakdown.md", lambda: f"{SENSITIZER_ML_PER_M2_COAT_HI / SENSITIZER_ML_PER_M2_COAT_LO:g}"),
        "pcb-chem-x": ("project-cost-breakdown.md", lambda: f"{_TIER_SPEC[-1][2] / _TIER_SPEC[0][2] * SENSITIZER_ML_PER_M2_COAT_HI / SENSITIZER_ML_PER_M2_COAT_LO:.1f}"),
        "pcb-amfe-g-range": ("project-cost-breakdown.md", lambda: f"{_amfe_g('lean')}–{_amfe_g('rich')}"),
        "pcb-pp-amfe": ("project-cost-breakdown.md", lambda: f"${by_key('standard')['amfe'] / PRINTS:.0f}"),
        "pcb-pp-ferri": ("project-cost-breakdown.md", lambda: f"${by_key('standard')['ferri'] / PRINTS:.0f}"),
        "alt-dichromate-run": ("alternative-process.md", lambda: dollars(DICHROMATE_RUN)),
        "alt-dichromate-pp": ("alternative-process.md", lambda: f"${DICHROMATE_RUN / PRINTS:.2f}"),
        "pcb-pp-muslin": ("project-cost-breakdown.md", lambda: f"${muslin_cost() / PRINTS:.0f}"),
        "pcb-pp-consumables": ("project-cost-breakdown.md", lambda: f"${PER_PRINT_CONSUMABLES}"),
        "pcb-pp-total": ("project-cost-breakdown.md", lambda: f"${_pp('standard')}"),
        "pcb-pp-range": ("project-cost-breakdown.md", lambda: f"${_pp('lean')} (Lean) – ${_pp('rich')} (Rich)"),
        # ibc-stacking-report.md §9 frame cost (low/high split for the two-column BOM tables).
        "ibc-frame-low": (_IBC, lambda: f"${_ibc_frame().low:,}"),
        "ibc-frame-high": (_IBC, lambda: f"${_ibc_frame().high:,}"),
        "ibc-totes":      (_IBC, lambda: f"${IBC_TOTES_COST:,}"),
        "ibc-total-low":  (_IBC, lambda: f"${_ibc_frame().low + IBC_TOTES_COST:,}"),
        "ibc-total-high": (_IBC, lambda: f"${_ibc_frame().high + IBC_TOTES_COST:,}"),
        # processing-tray-and-spray-bar.md §5 BOM subtotals (from the WATER line items).
        # Shared across the dedicated report + the two docs that summarize/point to it.
        "tray-low": ([_PT, _CA, "tray-research.md"], lambda: f"${_pt_line('Processing tray').low:,}"),
        "tray-high": ([_PT, _CA, "tray-research.md"], lambda: f"${_pt_line('Processing tray').high:,}"),
        # cost-analysis-report.md §4 savings levers (bucket A — see SAVINGS_LEVERS) + §6 light lock
        "ca-lever-container": (_CA, lambda: f"${_lever('container')[0]:,}"),
        "ca-lever-tray-low": (_CA, lambda: f"${_lever('tray')[0]:,}"),
        "ca-lever-tray-high": (_CA, lambda: f"${_lever('tray')[1]:,}"),
        "ca-lever-battery": ([_CA, "electrical-report.md"], lambda: f"${_lever('battery')[0]:,}"),
        "ca-lever-solar": (_CA, lambda: f"${_lever('solar')[0]:,}"),
        "ca-lever-valves-low": (_CA, lambda: f"${_lever('valves')[0]:,}"),
        "ca-lever-valves-high":(_CA, lambda: f"${_lever('valves')[1]:,}"),
        # roll-up is flat now (container + solar, both fixed values) — low==high, so a single emitter
        "ca-savings-low": (_CA, lambda: f"${_savings_rollup()[0]:,}"),
        "ca-savings-pct-low": (_CA, lambda: f"{_savings_pct()[0]}"),
        "ca-lightlock-mid": (_CA, lambda: f"${total(LIGHTLOCK)[1]:,}"),
        "ca-grp-low": (_CA, lambda: f"${next(li for li in WALKWAY if li.label.startswith('Molded GRP grating')).low:,}"),
        "ca-grp-high": (_CA, lambda: f"${next(li for li in WALKWAY if li.label.startswith('Molded GRP grating')).high:,}"),
        "spray-low": ([_PT], lambda: f"${_pt_line('Spray bar').low:,}"),
        "spray-high": ([_PT], lambda: f"${_pt_line('Spray bar').high:,}"),
        "tray-spray-total-low": (_PT, lambda: f"${_pt_line('Processing tray').low + _pt_line('Spray bar').low:,}"),
        "tray-spray-total-high": (_PT, lambda: f"${_pt_line('Processing tray').high + _pt_line('Spray bar').high:,}"),
        # electrical-report.md §8 system totals (1-pack standard build).
        "elec-system-total": (_ELEC, lambda: f"${_sec('5a').mid:,}"),
        "elec-canopy-total": (_ELEC, lambda: f"${_elec_canopy():,}"),
        "elec-cooling-total": (_ELEC, lambda: f"${_elec_cooling():,}"),
        "elec-grand-total": (_ELEC, lambda: f"${_elec_grand():,}"),
        # ventilation-report.md §3/§4 strategy costs (the §9 parts-list total now lives in the
        # generated parts:ventilation block) — all from §5b VENTILATION.
        "vent-fans": (_VENT, lambda: f"${_vent_line('Orion OD172SAP-12HHB 12V DC axial fans').mid:,}"),
        "vent-shade": (_VENT, lambda: f"${_vent_line('Shade canopy').mid + _vent_line('Canopy frame').mid:,}"),
        "vent-cooler-inverter": (_VENT, lambda: f"${_vent_line('Evaporative cooler').mid + _vent_line('Cooler inverter').mid:,}"),
        # film-plane-mechanism-report.md §7 materials total — the §4 FILM BOM low (base estimate;
        # the old hand-set ~$3,100 sat below this BOM).
        "film-total": (_FPM, lambda: f"${total(FILM)[0]:,}"),
        # film-clamp-mechanism-report.md §4 — magnetic-mount band (magnets + receptive tape).
        "clamp-system-low": (_FC, lambda: f"${_clamp_system('low'):,}"),
        # (The front-board total is single-sourced in pinhole-disc-holder-report.md §9 via the
        # parts:front-board block; FRONT_BOARD_MID/HIGH remain the scenario model's EXPECTED['front-board'].)
        # hinged-panel-report.md §8 rows — the panel's four assemblies (§6c / §6 / §6b-split) + total.
        "hp-panel-low": (_HP, lambda: f"${total(PANEL)[0]:,}"),
        "hp-panel-high": (_HP, lambda: f"${total(PANEL)[2]:,}"),
        # LIGHTLOCK total (= §6) — owned by hinged-panel §8 housing + drum row; also single-sources the custom-fab
        # cost restated in light-trap-selection.md §3.2/§4 (a key may live in several docs).
        "hp-housing-low": ((_HP, _LTS), lambda: f"${total(LIGHTLOCK)[0]:,}"),
        "hp-housing-high": ((_HP, _LTS), lambda: f"${total(LIGHTLOCK)[2]:,}"),
        "hp-swing-low": (_HP, lambda: f"${_swing_only('low'):,}"),
        "hp-swing-high": (_HP, lambda: f"${_swing_only('high'):,}"),
        "hp-doorframe-low": (_HP, lambda: f"${_door_only('low'):,}"),
        "hp-doorframe-high": (_HP, lambda: f"${_door_only('high'):,}"),
        "hp-total-low": (_HP, lambda: f"${_panel_grand('low'):,}"),
        "hp-total-high": (_HP, lambda: f"${_panel_grand('high'):,}"),
    }


def _pp(tier: str) -> int:
    """All-in per-print for §7.3 = §7.1 chem+substrate per-print + the processing consumables."""
    return _r(by_key(tier)['per_print'], 1) + PER_PRINT_CONSUMABLES


# operating-manual.md §0.2/§0.3 chemistry tier tables — the AmFe/ferricyanide masses restate the
# TIERS, so they fill from there (per-print g = tier kg ÷ PRINTS; 50-print = tier kg).
def _tier(key: str) -> Tier:
    return next(t for t in TIERS if t.key == key)


def _amfe_g(key: str) -> int:
    return round(_tier(key).amfe_kg * 1000 / PRINTS)


def _ferri_g(key: str) -> int:
    return round(_tier(key).ferri_kg * 1000 / PRINTS)


# chemistry-toxicology-report.md §2.3 mass balance — mass fractions from the molecular formulas, applied to the
# tier masses and spread over the water recovered per print (upper bounds: the whole load leaves the print).
_AW = {"H": 1.008, "C": 12.011, "N": 14.007, "O": 15.999, "K": 39.098, "Fe": 55.845}
_FAO_MW = 3 * (_AW["N"] + 4 * _AW["H"]) + _AW["Fe"] + 3 * (2 * _AW["C"] + 4 * _AW["O"]) + 3 * (2 * _AW["H"] + _AW["O"])
_FERRI_MW = 3 * _AW["K"] + _AW["Fe"] + 6 * (_AW["C"] + _AW["N"])
N_FRAC_FAO = 3 * _AW["N"] / _FAO_MW                                  # ammonium nitrogen in (NH4)3[Fe(C2O4)3]·3H2O
OX_FRAC_FAO = 3 * (2 * _AW["C"] + 4 * _AW["O"]) / _FAO_MW           # oxalate in the same
CN_FRAC_FERRI = 6 * (_AW["C"] + _AW["N"]) / _FERRI_MW               # cyanide in K3[Fe(CN)6]


def emit_mass_balance() -> str:
    keys = ("lean", "standard", "rich")
    L = RECOVERED_PER_PRINT_L
    def row(label, grams, conc):
        return f"| {label} | " + " | ".join(f"{round(g):,} g → {conc(g)}" for g in grams) + " |"
    n = [_amfe_g(k) * N_FRAC_FAO for k in keys]
    ox = [_amfe_g(k) * OX_FRAC_FAO for k in keys]
    cn = [_ferri_g(k) * CN_FRAC_FERRI for k in keys]
    rows = ["| Per print | Lean | Standard (default) | Rich |", "|---|---|---|---|",
            "| Ferric ammonium oxalate | " + " | ".join(f"{_amfe_g(k):,} g" for k in keys) + " |",
            "| Potassium ferricyanide | " + " | ".join(f"{_ferri_g(k):,} g" for k in keys) + " |",
            row("Ammonium nitrogen → in the recovered water", n, lambda g: f"{round(g * 1000 / L):,} mg/L"),
            row("Oxalate → in the recovered water", ox, lambda g: f"{g / L:.1f} g/L"),
            row("Complexed (iron-bound) cyanide → in the recovered water", cn, lambda g: f"{round(g * 1000 / L):,} mg/L"),
            "| Chromium (Alternative Process only) → in the recovered water | [Alternative Process §4](alternative-process.md) | | |"]
    return "\n".join(rows)


def _kg_fmt(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:g}"


# equipment-layout-report.md §5 — the IBC stacking frame line item owns its own price band.
def _ibc_frame() -> LineItem:
    return next(li for li in WATER if li.label.startswith("IBC stacking frame"))


# processing-tray-and-spray-bar.md §5 — the tray + spray-bar line items own their price bands.
def _pt_line(prefix: str) -> LineItem:
    return next(li for li in WATER if li.label.startswith(prefix))


# electrical-report.md §8 — the cooler/canopy groupings are subsets of the §5b VENTILATION BOM.
def _vent_line(prefix: str) -> LineItem:
    return next(li for li in VENTILATION if li.label.startswith(prefix))


# film-clamp-mechanism-report.md §4 — the muslin magnetic mount = the FILM magnet line + its receptive-tape line.
def _film_line(prefix: str) -> LineItem:
    return next(li for li in FILM if li.label.startswith(prefix))


def _clamp_system(which: str) -> int: # which = 'low' | 'high'
    return sum(getattr(_film_line(p), which) for p in ("Muslin magnets", "Muslin magnet knobs", "Muslin magnet receptive tape"))


# hinged-panel-report.md §8 swing-pivot row/§8 door-frame row — §6b SWINGPIVOT bundles the swing pivot (§8 swing-pivot row) + door frame (§8 door-frame row);
# split them out for the report's separate §8 rows rows.
def _swing_only(which: str) -> int:
    return sum(getattr(li, which) for li in SWINGPIVOT if not li.label.startswith("Fixed door frame"))


def _door_only(which: str) -> int:
    return sum(getattr(li, which) for li in SWINGPIVOT if li.label.startswith("Fixed door frame"))


def _panel_grand(which: str) -> int: # §8 total row total = §6 + §6b + §6c
    return getattr(_sec("6"), which) + getattr(_sec("6b"), which) + getattr(_sec("6c"), which)


def _elec_canopy() -> int: # shade cloth + frame
    return _vent_line("Shade canopy").mid + _vent_line("Canopy frame").mid


def _elec_cooling() -> int: # cooler + inverter(+DC/outlet)
    return (_vent_line("Evaporative cooler").mid + _vent_line("Cooler inverter").mid
)


def _elec_grand() -> int: # electrical system + canopy + cooling
    return _sec("5a").mid + _elec_canopy() + _elec_cooling()


def _reformat_cell(cell: str, value: int) -> str:
    """Replace the number in a value cell, preserving its whitespace / $ / ~ / ** formatting."""
    m = re.match(r"^(\s*\**~?\$?)([\d,]+)(\**\s*)$", cell)
    return f"{m.group(1)}{value:,}{m.group(3)}" if m else cell


def _render_detail(content: str, items: list, fields: tuple) -> str:
    """Rebuild a detail table's item rows FROM the items (label + value cells), keeping each row's hand-written trailing
    cells (Notes) when the item label still matches, and rewrite the total row's values. Labels come from the items too,
    so a line added to or dropped from the cost model can never leave the doc's prices shifted against the wrong rows."""
    tot = total(items)
    fidx = {"low": 0, "mid": 1, "high": 2}
    lines = content.split("\n")

    def cells(ln):
        return [c.strip() for c in ln.split("|")[1:-1]]

    head, rows, tail = [], [], []
    for ln in lines:
        c = cells(ln) if ln.count("|") >= 3 else None
        if c is None or all(x == "" or set(x) <= set("-:") for x in c) or (not rows and not re.match(r"^\**~?\$?[\d,]+\**$", c[1] if len(c) > 1 else "")):
            (tail if rows else head).append(ln)
        elif "total" in c[0].lower():
            tail.append(ln)
        else:
            rows.append(c)
    ncol = max((len(cells(h)) for h in head if h.count("|") >= 3), default=1 + len(fields))
    extra = ncol - 1 - len(fields)
    old = {r[0]: r[1 + len(fields):] for r in rows}

    def keep(label):
        if label in old:
            return old[label]
        hits = [v for k, v in old.items() if k[:30] == label[:30]]
        return hits[0] if len(hits) == 1 else None

    body = []
    for it in items:
        rest = keep(it.label)
        if rest is None:
            rest = [(it.note or "").split(". 20")[0]] + [""] * (extra - 1)
        rest = (list(rest) + [""] * extra)[:extra]
        vals = [f"${getattr(it, f):,}" for f in fields]
        body.append("| " + " | ".join([it.label, *vals, *rest]) + " |")
    out_tail = []
    for ln in tail:
        c = ln.split("|")
        inner = [x.strip() for x in c[1:-1]]
        if ln.count("|") >= 3 and inner and "total" in inner[0].lower():
            for k, f in enumerate(fields):
                if 2 + k < len(c) - 1:
                    c[2 + k] = _reformat_cell(c[2 + k], tot[fidx[f]])
            ln = "|".join(c)
        out_tail.append(ln)
    return "\n".join(head + body + out_tail)


def _apply(rel: str, key: str, regen, write: bool) -> tuple:
    path = os.path.join(_REPO, "docs", rel)
    text = open(path, encoding="utf-8").read()
    pat = _block_pat(key)
    matches = list(pat.finditer(text))
    if not matches:
        return (rel, key, "missing")
    if all(m.group(2) == regen(m.group(2)) for m in matches): # every occurrence current
        return (rel, key, "ok")
    if write:
        open(path, "w", encoding="utf-8").write(
            pat.sub(lambda m: m.group(1) + regen(m.group(2)) + m.group(3), text))
        return (rel, key, "updated")
    return (rel, key, "STALE")


def _apply_inline(rel: str, key: str, fn, write: bool) -> tuple:
    path = os.path.join(_REPO, "docs", rel)
    text = open(path, encoding="utf-8").read()
    pat = _inline_pat(key)
    matches = list(pat.finditer(text))
    if not matches:
        return (rel, key, "missing")
    new = fn()
    if all(m.group(2) == new for m in matches): # every occurrence current
        return (rel, key, "ok")
    if write:
        open(path, "w", encoding="utf-8").write(
            pat.sub(lambda m: m.group(1) + new + m.group(3), text))
        return (rel, key, "updated")
    return (rel, key, "STALE")


def inject(write: bool = True) -> list:
    """Regenerate every marked block. Returns (file, key, 'ok'|'updated'|'STALE'|'missing')."""
    out = []
    for key, (rel, fn) in _whole_blocks().items():
        out.append(_apply(rel, key, lambda cur, fn=fn: fn(), write))
    for key, (rel, items, fields) in _detail_blocks().items():
        out.append(_apply(rel, key, lambda cur, it=items, fl=fields: _render_detail(cur, it, fl), write))
    for key, (rel, fn) in _inline_blocks().items():
        for r in ((rel,) if isinstance(rel, str) else rel): # a key may live in several docs
            out.append(_apply_inline(r, key, fn, write))
    return out


def check_blocks() -> list:
    """Linter helper: list of problems (a doc block that is stale or missing its markers)."""
    return [f"{rel} costing:{key} -> {st}" for rel, key, st in inject(write=False) if st != "ok"]


# ── Self-check (regression guard — the canonical numbers, asserted) ──────────
EXPECTED = { # the figures the docs are reconciled to (this session)
    "muslin": 1336, # 2026-12-28: muslin 60in × 150-yd rolls → 90in × 15-yd bolts, one seamless piece per print (+1,036)
    "lean": {"chem": 786, "total": 2120, "per_print": 42}, # 2026-12-28: muslin 60in × 150-yd rolls → 90in × 15-yd bolts, one seamless piece per print. 2026-12-13: image 4134×1933 (7.99 m², 86 sqft) — corner clearance resize. 2026-12-12: muslin inset 70→20mm, image 8.11 m² (87 sqft). 2026-12-12: muslin cut to the frame, image 7.51 m² (81 sqft) — chem tiers derive from IMAGE_AREA_M2. 2026-11-29: −$25 — ammonium dichromate allowance removed (Alternative Process only). 2026-10-22: active plane 9.42→9.19 m² (101→99 sqft); chem tiers now DERIVE from IMAGE_AREA_M2. Artcraft bulk — AmFe $64.20/kg + ferricyanide $51.01/kg
    "standard": {"chem": 1176, "total": 2510, "per_print": 50}, # 2026-12-28: muslin 60in × 150-yd rolls → 90in × 15-yd bolts, one seamless piece per print. 2026-12-13: image 7.99 m². 2026-12-12: muslin inset 70→20mm, image 8.11 m² (87 sqft). 2026-12-12: muslin cut to the frame, image 7.51 m² (81 sqft) — chem tiers derive from IMAGE_AREA_M2. 2026-11-29: −$25 — dichromate allowance removed. 2026-10-22: 9.19 m² derived. Artcraft bulk — AmFe $64.20/kg + ferricyanide $51.01/kg
    "rich": {"chem": 2357, "total": 3690, "per_print": 74}, # 2026-12-28: muslin 60in × 150-yd rolls → 90in × 15-yd bolts, one seamless piece per print. 2026-12-13: image 7.99 m². 2026-12-12: muslin inset 70→20mm, image 8.11 m² (87 sqft). 2026-12-12: muslin cut to the frame, image 7.51 m² (81 sqft) — chem tiers derive from IMAGE_AREA_M2. 2026-11-29: −$25 — dichromate allowance removed. 2026-10-22: 9.19 m² derived. Artcraft bulk — AmFe $64.20/kg + ferricyanide $51.01/kg
    # 2026-10-22: chem tiers rescaled to the 9.19 m2 (99 sqft) active plane (now derived from IMAGE_AREA_M2) -> grand total -$20/$30/$60.
    # 2026-10-27: +$12/$16/$20 — beam-penetration EPDM foam light-seals (ll-beam-notch-seal, 4 notches).
    "grand_total": (40203, 45309, 58825), # 2026-12-30: 2 ft less black 6 AWG cable (-5/-5/-6). 2026-12-29: 10in shutter pipe (+64/+94/+129). 2026-12-29: external pinhole shutter designed (+79/+177/+271). 2026-12-29: spring pin (+1/+1/+1) and guide screws (+12/+12/+12) firm. 2026-12-29: second pack of holder rivets (+14/+14/+14). 2026-12-28: muslin 60in × 150-yd rolls → 90in × 15-yd bolts, one seamless piece per print (+1,030/+1,030/+1,030). 2026-12-25: drum channel filler strips, 8975K111 (+13/+13/+13). 2026-12-24: light-trap rivet packs + mullion ties (−9/−9/−9). 2026-12-24: outlet caps → CPP (−151/−151/−151). 2026-12-24: ACM through-bolts (+18/+18/+18). 2026-12-28: spray arm on a spring pin, no collar or elbow; a clip and straps for the pool pole (-6/-6/-6). 2026-12-28: two pipe unions and their adapters dropped, one snap clip (-9/-9/-9). 2026-12-28: end plates in the panel's pivot-edge stile (+5/+5/+5, estimate). 2026-12-28: pressure gauge before filter F-01 (+14/+14/+14). 2026-12-28: water hoses (+125/+126/+126). 2026-12-28: left walkway posts thicker, the long ones wider (+45/+50/+60). 2026-12-28: surround rivets 5 → 4 packs (−13/−14/−14). 2026-12-28: two M5 × 40 weld studs for the cable riser (+8/+12/+16). 2026-12-28: shelf latch 1619A74 → 4955N11 on a steel angle (−12/−10/−8). 2026-12-28: the inverter's ground wire, from the solar charger's length (+3/+2/+1). 2026-12-27: floor-leg ribs, wider feet (+10/+10/+10). 2026-12-27: tenth DP8010 cartridge, half-circle jets (+58/+58/+58). 2026-12-27: film guide screws M4×20 on their own pack, rack stops packed out (+12/+14/+17). 2026-12-27: dip tubes' adapters and pipe tap (+12/+12/+12). 2026-12-27: five hoods over the panel's lights: one 5052 sheet and a roll of VHB tape (+31/+35/+38). 2026-12-27: six 90° pipe elbows swapped for 45° (-1/-1/-1). 2026-12-27: film clevis screws M6×25, own pack (+9/+9/+9). 2026-12-27: felt tape for the corner skins (+15/+16/+16). 2026-12-27: no foam ring round the light trap housing (-58/-59/-59). 2026-12-27: second pack of holder-rivet washers (+3/+3/+3). 2026-12-26: shared #14 screw packs spread wider (-1/-1/-1). 2026-12-26: the solar charger's terminal cover and ground wire, its feet on #14 screws (+32/+46/+60). 2026-12-26: third #14 screw pack, shares re-based (+8/+8/+8). 2026-12-26: shared #6 panel screw pack spread wider (-1/-1/-1). 2026-12-26: a converter, a second fuse and a switch per fan (decision 106): 2× ORI121210110, 2× fuse holder, 2× 8002K71, third #14 screw pack (+177/+178/+178). 2026-12-26: fans 12HB → 12HHB (-48/-48/-48). 2026-12-26: 1/2in tees 10 → 6 (-4/-4/-4). 2026-12-26: battery-side fuses and new E-stops (decision 99): 2× 8382K265, 5045 fuse block, 6 AWG cable + lugs, 14/2 cable, terminals (+100/+110/+119). 2026-12-26: pipe cover +90/+100/+109, pipe elbows -1/-1/-1. 2026-12-26: 120V fixed wiring (decision 100) +226/+286/+346, shared screw pack -1/-1/-1. 2026-12-26: 4-core pump feed cable in, two 12 AWG spools out (+43/+43/+43). 2026-12-26: clip-screw shares re-based (+1/+1/+1). 2026-12-26: third 25-pack of cable clips, P-01 and P-02 each on their own cable (+9/+13/+18). 2026-12-26: upper totes' cage corners (+66/+80/+93). 2026-12-26: front-bar cleat screws (+15/+20/+25). 2026-12-26: thicker outside plates behind the walkway brackets, M12 washers 5 → 4 packs (+242/+242/+242). 2026-12-26: fifth foam roll and the casting foam strip (+69/+76/+83). 2026-12-26: two solar busbars, 25 ft of solar wire for the power panel's inside, sealing washers (+47/+56/+65), shares re-based (-1/-1/-1). 2026-12-26: electrical board spacers and screws (+13/+22/+32). 2026-12-25: the two fan wall plates get a parts line (+30/+30/+30: the total takes the ventilation low). 2026-12-25: 5th rivet pack for the interior face skin's 42 (+13/+14/+14). 2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-25: second Husky strap pack for the battery straps, inverter + MPPT foot screws and washers from the shared packs (+13/+13/+12). 2026-12-25: new: 1/2in tapped plate behind the folded far door, estimate (+24/+24/+24). 2026-12-25: far-left bolts → M12×55 into a tapped plate, no nuts (-4/-4/-4). 2026-12-25: tab bolts M12×75 (own pack) → M12×70 countersunk 91263A945 (4 of 25) (-9/-9/-9). 2026-12-25: backboard fixings: 8 weld studs and nuts, 24 more #14 screws from the shared packs (+4/+4/+5). 2026-12-25: clip-screw, nut and washer shares re-based (-3/-3/-3). 2026-12-25: 8 near-left saddle bolts → M12×70 countersunk 91263A945, shares re-based (+2/+2/+2). 2026-12-25: M12×75 and washer shares re-based (88 bolts, 413 washers) (+1/+1/+1). 2026-12-25: the 13 bolts behind the folded cargo doors → M12×70 countersunk 91263A945; M12×75 11 → 9 packs, re-based shares (+4/+4/+4). 2026-12-25: power-panel hood rods, cap nuts and sealing washers (+21/+26/+31). 2026-12-25: filter-board weld studs + spine cleat screws, shared packs (+21/+29/+35). 2026-12-25: accumulator band clamps firm, McMaster 45945K37 2 × $13.73 (+21/+18/+15). 2026-12-25: side-board bracket angle 1-1/4in (+14/+14/+14). 2026-12-23: tote breathers → CPP HMVMN20MM027, $128.44 delivered for 4 (−483/−483/−483). 2026-12-23: thrust collar blank → Online Metals (−39/−39/−39). 2026-12-23: X carriage bar + bearing mount plates → Online Metals (−92/−92/−92). 2026-12-22: grating clips → Zoro Fibergrate 710200/25 (−80/−80/−80). 2026-12-22: DP8010 → Haus of Tools, guide rollers → MRO Supply KSM, spray wing sheet → Online Metals 0.190in (−389/−389/−389). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): 2 × 2 / 2 × 1 × 0.120in tube, 304 flat bar, 6061 plate (−975/−975/−975). 2026-12-22: #8 × 2in skid-block screws sourced 90031A205 (+11/+8/+5). 2026-12-22: tray pickup → Lifegard R441008 strainer (−19). 2026-12-22: skid mounts back-screwed + accumulator band clamps (+14/+20/+26). 2026-12-22: chem-shelf spill lips screwed — second latch-screw pack (+6). 2026-12-22: end-wall bolts 91280A739 × 2 packs (+4). 2026-12-22: filter screws + CD-stud nuts/washers sourced (+4/−4/−12). 2026-12-22: stay jam nuts → 2× 3000T757 galvanized pairs (−3), switch-loop jumper cut from the 18/4 roll (−13). 2026-12-22: registry split to one orderable item per row — 18/2 switch-loop jumper roll now its own line (+$13), solar stowage at listing prices (+12/+10/+7). 2026-12-22: corner-gusset bar + carriage bars firm (Metal Supermarkets True Bar $142.29; McMaster 89415K391 $199.29 + 8992K837 $76.79) (+269/+214/+159). 2026-12-22: cross-slide carriages keep the stock bar section, no squaring (fab −$10–15 each) (−80/−100/−120). 2026-12-22: wall-frame adapter plate firm, Metal Supermarkets A36 1/4 × 10 × 10in $71.76 (stock split from the fab line) (+72/+72/+72). 2026-12-22: wall-hanger backings → one 5/16 × 2-1/2in × 6 ft flat bar (est.) (−2/−4/−6). 2026-12-22: end-wall D-ring plate bar firm, Metal Supermarkets 1 × 1-1/2in × 3 ft $116.93 (+22/−2/−25). 2026-12-22: IBC front bars 2 × 1 × 0.120 on 1/4in packers; end-wall D-ring plates 1 × 1-1/2in (Metal Supermarkets) + M12×100; front rail 3/4 × 1-1/2in (+92/+119/+145). 2026-12-22: corner gussets from one 304 ¼ × 6in × 2 ft flat bar (est.) (−40/−44/−50). 2026-12-22: Grainger 2EYP1 1 × 1 × 1/8in angle firm $12.47 (was $12.20) (+2/+1/+3). 2026-12-22: Metal Supermarkets quotes (ring blank, header plate, cross-slide bar) + 20 ft tube sticks + imperial IBC plate stock (−34/−196/−359). 2026-12-22: tray seam joint all 316 (94205A250 nylocs + 95211A160 Ø18 washers), shared 18-8 nyloc pack re-spread (+15/+15/+15). 2026-12-22: Sikaflex primer (McMaster 7442A31) under the wall-bolt beads + shelf M6×16 firm, 91287A136 (+61/+58/+55). 2026-12-21: sourced — 92005A326 M5×16 busbar screws, 91280A526 M8×16, 90031A199 #8 × 1in (+19/+14/+9). 2026-12-21: Loctite 641/638 retaining compounds + 243 threadlocker firm (McMaster 91458A520/A433/A115) (+39/+26/+13). 2026-12-21: bay mouth-edge angles 1in 2EYP1 + axle-beam notch seals from the 8694K97 roll, 8694K88 retired (-45/-60/-76). 2026-12-21: shared 91166A270 M8 washer pack now 40 used (shelf cleat bolts take two each), shares re-spread (-1/-1/-1). 2026-12-21: IBC end-wall bar 3 ft, front rail cut from it (+5/+6/+8). 2026-12-21: parts simplification, light trap + panel — drum-end seal one 8694K97 roll, handle stile + stay eyes mild steel, stay anchor plates 1/2in A36, door-box sleeves from the DOM stock (−643/−606/−569). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (+20/+30/+40). 2026-12-21: DOM sleeve stock allocations re-summed to the 16 ft bought (film 4 → 3 ft) (-13/-13/-13). 2026-12-21: dry-zone finish: one powder-coat batch (walkway, IBC frame, film saddles); everything else Clean Metal Primer + 7776502 flat black; 7769830 retired (+66/+146/+226). 2026-12-21: chem-shelf ply edges sealed with the panel's G/flex surplus; spar-urethane edge-sealer line retired (-10/-10/-10). 2026-12-21: door-frame seal → Sikaflex-1a (paintable; Maxisil now light-trap seams only) (-6/-6/-6). 2026-12-21: IBC frame tube re-priced at the panel/door retail $/ft pending the bulk tube quote (+1291/+1261/+1231). 2026-12-21: one Grainger 2EYP1 order for all seven 1 × 1 × 1/8in 6061 Al angle sticks (rim rings, channel strips + L-clips, corner ribs) (-322/-322/-322). 2026-12-21: busbar/relay M5 washers + nylocs from the spray 18-8 packs, zinc packs retired (-5/-9/-13). 2026-12-21: ceiling trunk on the near top side rail, cable clips + pull-switch boxes on CD-welded studs, a second #12 drilling-screw pack (+99/+146/+191). 2026-12-21: sourced — Sikaflex-1a 6937T93 sealant, DP8010 applicator 7467A41 + 7467A13 nozzles (+176/+152/+128). 2026-12-21: rigid transport stays + door-frame tabs (−45/−43/−40). 2026-12-21: screws consolidation — 10 more SKUs retired onto packs already bought (−122/−122/−124; front board a further −19). 2026-12-21: M6 rivet-nut tool firm (+11/+1/-8). 2026-12-21: door frame for the real doorway (header plate, 2 × 180in RHS, M10×75 anchors, sealant; −156/−136/−116). 2026-12-21: consolidation screws + spacers firm (+108/+88/+69). 2026-12-21: pivot roof bracket M10 rivet nuts (+8/+8/+8). 2026-12-20t: latch keepers 1 screw (−1/0/0). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-342/-338/-336). 2026-12-20r: pump washers firm (+2/0/−2). 2026-12-20q: J5 flush nut firm (+6/0/−6). 2026-12-20p: J5 screw firm (+3/0/−3). 2026-12-20o: drum-lock plunger + block bar firm (+111/+83/+56). 2026-12-20m: pump screws + washers (+15/+14/+13). 2026-12-20n: drum-end foam rings across the openings (+139/+139/+139). 2026-12-20m: drum transport lock designed (+75/+111/+145). 2026-12-20l: pump-to-shirt screws (+8/+11/+14). 2026-12-20k: J5 M6 screws + flush nuts (+24/+33/+42). 2026-12-20j: IBC cleat screws, pivot floor bolts + weld nuts, walkway clip screws firm (+3/−18/−39). 2026-12-20i: guide shim 98089A344 + keeper rod 8576K22 firm (+3/−4/−10). 2026-12-20h: skate keepers ¾in → 1⅛in Delrin rod (est., −5/−3/+2). 2026-12-20g: film-plane skate guide rollers + top lips (+661/+745/+829). 2026-12-20f: film lip bar, J1 screw, carriage-plate bar firm (−4/−28/−51). 2026-12-20e: M3 lip screws firm (+4/+2/0). 2026-12-20d: film-plane rail lips + J1 M8×20 (+107/+154/+200). 2026-12-20c: led-channel 7 → 6, washers 18-8 (−26). 2026-12-20b: tray seam nuts 18-8 (+2). 2026-12-20: tray 3 panels from 72 × 120in sheets, brake-offset gutter + gutter shims, pressed well, wheel bridges (+854/+948/+1042). 2026-12-19: corridor end-wall D-ring plates (+57/+48/+73). 2026-12-19: 350mm walkway plates; end-wall D-ring plates (+77/+107/+138). 2026-12-19: pivot weld nuts; strap D-rings (+45/+52/+62). 2026-12-19: grating clip M6 fixings (+60/+77/+94). 2026-12-19: Ø18 filter washers (+6/+6/+6). 2026-12-19: M6 screws/washers + M8 tee-nuts firm (+62/+53/+43). 2026-12-19: M6 rivnut firm; M8 shelf eye bolts (+5/−2/−9). 2026-12-19: SP1 screws + M6 tee-nuts firm (+12/−2/−15). 2026-12-19: inch → metric fasteners. (−65/−40/−17). 2026-12-19: friction mat → ¼in SBR pads (+5/+5/+5). 2026-12-19: brake seat angle firm (0/−5/−10). 2026-12-19: SP1 → M6; CJ bolt, thrust collar, spray cheek angle + crush tube firm (+46/+24/+9). 2026-12-19: hold-down screws, stile plug bar, hinge-bracket bar firm (+96/+74/+51). 2026-12-19: IBC BC joint screwed, bolt hardware removed (−74/−80/−86). 2026-12-19: spray cheek hardware + saddle bar firm, CJ M12×80 (+28/+23/+18). 2026-12-19: stay wall hardware + pivot plate bolts firm (+15/−6/−27). 2026-12-19: P-clip #12 + washers (+12/+16/+20). 2026-12-19: WF3 corner bolts M12×75 (+3). 2026-12-19: walkway combined corner plates ×4 (+50/+65/+80). 2026-12-19: M12 SS nylocs firm, holder rivets → 97525A425 (−3/−13/−23). 2026-12-19: walkway beam-lock screws firm (+3/0/−3). 2026-12-19: six sourced fastener SKUs firmed (+14/−2/−18). 2026-12-19: apron brush + holder firm (+19/+12/+5). 2026-12-19: apron brush chosen + holder est., F2 screws firm (+22/+10/+1). 2026-12-19: F3 collar screws firm (+5/+3/−2). 2026-12-19: retainer screw firm (+5/+3/+1). 2026-12-19: sourced SKUs firmed (+14/0/−15). 2026-12-19: apron-base brush → face-mounted 3/4in brush (−44/−30/−16). 2026-12-19: door-frame rivet nut chosen + M10 setting tool, film-plane wall bolts join the shared sealant (+34/+24/+16). 2026-12-18o: small-items pass +235/+252/+269 (light-trap DP8010 1 → 3 + drum transport pin est., drum-side baffle EPDM roll, stay-bolt sealant share). 2026-12-18n: tray DP8010 floor bond + gun/nozzles +262/+280/+297, grating clips corners-only (36) +68/+68/+67. 2026-12-18m: hinged-panel / light-trap parts-coverage audit +761/+1195/+1633 (light trap +52/+190/+329, swing + door +771/+1042/+1313, panel −56/−29/+1). 2026-12-18l: IBC/walkway/tray/spray parts-coverage audit +262/+310/+362 (water §5 +355/+387/+421: tray DP8010 shim lamination +229, IBC nylocs/SS washers/anti-seize/sealant +49/+70/+91, SP1 + P-clip screws + tee-nuts + bracket-angle stick moved from the walkway +70/+78/+86, spray 20 ft hose +7/+11/+15; walkway −98/−81/−63: orphan 192in bearer stick −107, WF3 20→12 at the shared-pack rate, + beam-lock TEKs, paint, sealant; film +5/+4/+4 shared M12 pack re-spread). 2026-12-18k: fixed far box +74/+84/+94. 2026-12-18j: SP2 screws firm 92485A705 −8/−18/−28. 2026-12-18i: seal landing firm +65/+40/+15. 2026-12-18h: SP2 flat-head screws +3/+13/+23, bonding TEK pack +13/+13/+14. 2026-12-18g: top brush → seal landing +22/+48/+72, fasteners −7. 2026-12-18f: anchor-eye bar → 8992K537 +8. 2026-12-18e: anchor-eye bar firm −3/−13/−23. 2026-12-18d: channel angle +189, EPDM −35. 2026-12-18c: apron fasteners firm +24/+13/+1. 2026-12-18b: EPDM/paint/apron fasteners/weld touch-in sourced +183/+153/+122. 2026-12-18: bearing rings re-priced +2/+2/+1. 2026-12-17n: Fan-B band fixings + G/flex +47/+54/+60. 2026-12-17m: panel rivets → 97525A425 ×2, edge-channel DP8010 ×3 +213/+212/+213. 2026-12-17l: U-channel firm +199/+159/+119. 2026-12-17k: pivot plates +109, handle-screw line dropped −7/−9/−10. 2026-12-17j: pull-handle screws +7/+9/+10. 2026-12-17i: 2×2 SHS firm +1261/+1238/+1216, anchor plate material +312. 2026-12-17h: fixed-box bolt hardware firm +65/+61/+58. 2026-12-17g: mount-plate bar −45. 2026-12-17f: mount plates ×2 + 2×2 combined order +201/+214/+226. 2026-12-17e: stub bar firm +97/+82/+67. 2026-12-17d: light-trap stock firm (caps plate dominates) +731/+553/+376. 2026-12-17c: handle stile firm +49/+26/+4. 2026-12-17b: rim angle + door-frame sticks firm +50/+27/+5. 2026-12-17: rim angle 2× 84in +60/+45/+30. 2026-12-17: Metal Supermarkets quotes — door frame/top-rail sticks + pivot tube +578/+571/+563. 2026-12-16: corner-zone skins (Sheet 20) +2/+3/+3. 2026-12-16: stale rail saddles removed −80/−105/−130. 2026-12-16: spray carriage cheeks replace the clamp plates −3/+6/+11. 2026-12-16: film-plane M4 flat-heads split + firmed (92125A188 / 92125A190) +13/+12/+11. 2026-12-15: rack-back stops +40/+58/+75. 2026-12-15: film-plane corner fab lines + TR brake seat/cup +488/+719/+950. 2026-12-15: clamp bar 8992K591 −2/−10/−17 + door top brush 3in +3/+2/+2. 2026-12-15: +56 stay D-ring + hook end. # 2026-12-15: −65 bottom door brush retired. 2026-12-15: hinged-panel top rail 2×1 + 2×2 RHS 3→2 lengths (0/+2/+5) + fixed-box bolts (+10/+14/+17). 2026-12-15: spray cotter pins firmed (98338A175 $4.98) −1/−4/−7. 2026-12-15: spray beam-clamp bar 1/4 × 2-1/2in +5. 2026-12-15: spray jet-hole punch firmed (DIG 16-035R $14.97) +10/+5/0. 2026-12-15: spray jet-hole punch +5/+10/+15 + 4 ft arm tube +5. 2026-12-15: hinged-panel frame RHS 4→3 × 6m −30/−35/−40. 2026-12-15: spray beam-clamp bar 1/4 × 2-1/4in (plates = wing width) + axle cotter pins +13/+24/+34. 2026-12-15: spray manifold ties replace the cushion clamps + 90° feed elbow −19/−20/−21. 2026-12-15: half-lap M5 flat-heads firmed (93395A313 $9.73/25). 2026-12-15: housing rivet ring (rolled 1×1×1/8 steel angle + roll/weld-in) +85/+140/+195. 2026-12-15: beam-clamp M5×50 flat heads + 1/2in spacer bar +13/+20/+26. 2026-12-15: ribbon clips dropped −10. 2026-12-14: 304 wall-anchor stay-eye bar stock +35/+45/+55. 2026-12-13: chemistry on the 7.99 m² image. 2026-12-12: rod-end corners replace the Belden U-joints + spin bushings + stubs −852/−847/−840. 2026-12-12: J1 spacer bar 8975K624 + spin bushing 2705T55 firm +49/+32/+14. 2026-12-12: film SKUs firmed (McMaster picks; 17-4PH H1025 rod, hanger plate, bridge bar, gib/pad/spacer stock), J1 → flat-heads +198/+142/+84. 2026-12-12: rail ends screwed to seats (thumb screws + hex fixing bolts out), ACM M4 flat-head + flush nuts −63/−61/−59. 2026-12-12: corner rework (C2 locks, tapped axles, bolted bridges, BR seat screws) −79/−37/+1. 2026-12-12: muslin inset 70→20mm (image 8.11 m²) chemistry +60/+90/+170, magnets + knobs +29. 2026-12-12: 17-4PH stubs + corner lock thumb screws +95/+118/+141. 2026-12-12: hanger M5 flat-head pack +8/+10/+12. 2026-12-12: 4040N12 clamps → spin bearing −200/−178/−156. 2026-12-12: muslin cut to the frame (image 7.51 m²) — chemistry −164/−255/−493 by tier, magnets + knobs −44. 2026-12-11: PV cables/MC4 +85/+116/+148. 2026-12-11 reconcile (stragglers removed): −255/−266/−276. 2026-12-11: personnel-door parts removed −84/−102/−130. 2026-12-11 shared packs (whole packs bought across systems, each system its share) + IBC mat → Home Depot: +99/+79/+58. 2026-12-11: solar stowage kit firmed +26 low. 2026-12-11 pack audit (single-system packs costed whole): +110. 2026-12-11e: M10 jam nut 90710A125 +3/+3/−1. 2026-12-11d: spray-arm joint igus GFSM-10 −38/−36/−34. 2026-12-11c: master pump switch → Blue Sea 6010 −5. 2026-12-11b: rod end 2988K15 +51. 2026-12-11: grating hold-down clips firmed (Fibergrate 710200 ×30) +308/+301/+288 + spray-manifold clips (Ancor 403892) +18/+18/+19. 2026-12-10: shore-charger in-line fuse holder dropped −7. 2026-12-10: 8 AWG inverter ring terminals +24/+23/+23. 2026-12-10: 8 AWG inverter feed wire +24/+25/+25. 2026-12-10: 8 AWG inverter ferrules +8. 2026-12-10: contactor→MRBF link bar 8964K5 −7/−7/−7 (net of 2 fewer 2/0 lugs). 2026-12-10: 2/0 bulk cable + lugs +178. 2026-12-10: 5026 #10 stud lugs +7. 2026-12-10: 5005 stud-end lugs +21. 2026-12-10: 3/8in 10 AWG ring terminals +16. 2026-12-10: 1/4in 10 AWG ring terminals +15/+14/+14. 2026-12-10: #8 ring terminals +13/+14/+14. 2026-12-10: DC busbars + lugs +90/+86/+82. 2026-12-10: bonding kit → made-up cable −94/−92/−90. 2026-12-09: bonding kit + lug +12. 2026-12-09: arm tube 2 ft −38. 2026-12-09: beam clamp bar 8992K508 −17. 2026-12-09: spray arm tube 9056K75 −4. 2026-12-09: lighting relays firmed +73/+64/+55. 2026-12-09: relay-switched lighting −201/−185/−169. 2026-12-09: EP wall riser trunk +78. 2026-12-09: Fan-B louver adapter plate +10. 2026-12-09: louvers → McMaster 5708N17 ×2 +158. 2026-12-09: battery → Renogy Mini RBT12100LFP-H-US +38. 2026-12-09: E-stops → McMaster 6741K41 +64, battery → Renogy RBT12100LFP-TM-BT-US +13. 2026-12-08: master pump switch enclosure +15. 2026-12-08: master pump switch firm +23. 2026-12-08: drain-pump switch glands +18. 2026-12-08: drain-pump switch enclosures +36. 2026-12-08: drain-pump switches firm +16/+6/−4. 2026-12-08: solar stowage kit +45/+63/+80. 2026-12-08: solar → RSP200DC + 50in mounts + string fuses +126/+181/+237. 2026-12-08: cooler-inlet baffle box −5. 2026-12-08: cooler flex push-in coupling +10. 2026-12-08: cooler inlet take-off + cover plate +4/+4/+4. 2026-12-08: external power-panel recessed pan + hood +10/+15/+20. 2026-12-08: X-port recess box +30/+45/+60. 2026-12-07: rear-panel brackets welded, 12 fewer TEK screws (−$6). 2026-12-07: tray-sump suction → 1/2in Sch40 + Boshart 1/2in foot valve + P-04 suction flex jumper −62. 2026-12-07: waste merge riser turns straight into IBC-4, one 1/2in elbow fewer −1. 2026-12-07: X1 drop's two 45° elbows dropped −2. 2026-12-07: nylon clip-spacer washers 2→3 packs +6 (lower drain-riser spine). 2026-12-06: 1/2in loop clamps 4→5 packs +15. 2026-12-04b: fan adapter plates ×2 +30. 2026-12-04: louver grilles 6in → 8in +10. 2026-12-04: breathers → 4× Cary 26BX34 1.0 psi +405. 2026-12-02: magnet knobs firmed (65035K26 $1.80 ×90) +72/+27/−18. 2026-12-02: muslin clamps + HDPE filler → magnetic mount (90× McMaster 5819K127 threaded ceramic magnets $505 + knobs $90–180 + 2 ft 1086N12 receptive sheet $20) +470/+466/+462. 2026-11-30p: ventilation fans → Orion OD172SAP-12HB ×2 +184. 2026-11-30o: clip spacer washers +12. 2026-11-30n: BV-03 jog elbows +3. 2026-11-30m: 45° elbow firmed +1/−1. 2026-11-30l: all-1/2in water lines -87/-85. 2026-11-30k: +$29 — 2nd corridor SYP sheet (taller rear board + far-hi board). 2026-11-30j: −$55 — CV-1 → McMaster 45275K44 swing check ($26.72). 2026-11-30i: +$3 — flex-jumper hose clamps → Everbilt 6720595 (16 ea). 2026-11-30h: −$1 — clips re-split from the drawn clamps (73 × 1/2in, 31 × 1in incl. the tray-sump hose). 2026-11-30g: +$24 — ½in pipe 8→13 sticks (recounted from the 3D model). 2026-11-30e: +$67/+$45/+$24 — 1in lines drawn at true size: 4880K001 reducers 3→7 (+$8) and pipe clips firmed per pipe size at McMaster (+$59/+$37/+$16). 2026-11-30d: −$1/±$0/±$0 — 3W-DV-01's three ½in male adapters → McMaster 4880K61 ($0.57, was Charlotte $0.79). 2026-11-30c: +$129/+$103/+$78 — water parts firmed: 8× 2in×1in Sch80 top-cap bushings (Charlotte PVC 08200 4400, $13.74), 4× breather locknuts (McMaster 3185K117, $10.92), 3× X-port camlock dust caps (McMaster 5535K44, $16.53), 2× 1in 45° elbows (Charlotte PVC023091000HD, $1.83), PTFE tape as one 5-pack ($2.36). 2026-11-30b: +$4/+$1/−$2 — SV-02 female adapters firmed (2× McMaster 4880K81, $0.71) and the ¼in sample spouts firmed (2× McMaster 9173K31 ¼in Sch80 NPT male × plain 2in, $3.48). 2026-11-30: +$1/−$2/−$6 — reducers firmed at McMaster: 3W-DV-01 on 3× 4880K001 1in×½in socket reducers ($1.91, then a ½in stub and male adapter), SV-01 on 2× 4880K083 1in socket × ½in FNPT adapters ($1.30); the 5 estimated reducing bushings and 2 of the 4 ½in female adapters go. 2026-11-29g: −$5/±$0/+$5 — SV-01/SV-02 → McMaster 3525N13 in-line sampling valves ($13.42, was $19.26) + ¼in spouts, ½in female adapters and 2 more reducing bushings (SKU pending). 2026-11-29f: −$34/−$32/−$31 — 3W-DV-01 → the ½in SMC 639 (US Plastic 22365 $25.67, was an unverified 1in $61.31) on 3× 1in×½in reducing bushings (SKU pending, $1–2 est); ½in adapters +3, 1in adapters −3. 2026-11-29e: −$107 — SMC valves with drawings: 6× ½in BV → PVC250-8F8F-B-BRKT (US Plastic 22136 $20.60, was Grainger 803HZ1 $23.64), 3W-DV-02 + BV-05 → SMC 639 (US Plastic 22365 $25.67, was $23.99), CV-2/CV-3 → SMC 685 (US Plastic 22210 $11.07, was McMaster 4721K13 $57.38). 2026-11-29d: +$152/+$143/+$133 — check valves → McMaster 4721K13/4721K15. 2026-11-29c: −$79/−$80/−$80 — 1in valves → Grainger 367G78. 2026-11-29b: −$3 — 803HZ1 re-priced $23.64. 2026-11-29: −$30/−$20/−$30 — ammonium dichromate allowance removed from the chemistry (Alternative Process only). 2026-11-28c: +$17 — IBC-4 draws through its top cap (dip tube, BV-15 on the spine riser, outlet a capped clean-out). 2026-11-28b: +$218/$227/$238 — Cary 26WA46 breathers on all four totes. 2026-11-28: +$3 — P-05 lead lifts over the Blue trunk (2 elbows). 2026-11-27d: +$37/$38/$39 — IBC-3 draws through its top cap. 2026-11-27c: +$7 — Cary 26WN2H outlet adapters. 2026-11-27b: +$16 — Blue-cap vent stoppers (10-pack). 2026-11-27: +$271/$275/$280 — Blue totes fill and draw through the top cap (C2: BV-16/17, dip tubes, outlet caps, valve-station clips). 2026-11-26c: −$24 — outlet adapter firmed (CPP Easy Seal), X1 fills IBC-2 only. 2026-11-26b: +$28 — NPS outlet adapters. 2026-11-26: −$246 — top-cap fill + threaded-outlet tote connections (vents, outlet adapters, tote-wall bulkheads and the Blue equalization tie removed; caps, bushings, nipples added; 1in valves 6→4). 2026-11-25c: −$6 — X4 pickup to the IBC-4 outlet (bulkhead + barb out, GHT elbow in). 2026-11-25b: +$60 — IBC outlet hose adapters (Uline H-12034, 4×). 2026-11-25: −$23/−$33/−$43 — IBC frame feet → corridor-only (smaller sub-plate, 16→8 foot bolts). 2026-11-24: −$5 — tote-wall bulkheads replace the S60 adapters. 2026-11-24: +$86 — tote vents. 2026-11-23j: +$270 — wall stays re-specified. 2026-11-23i: +$40 — inverter DC protection hardware. 2026-11-23h: +$2 — Big Blue bracket kits FM25W-KIT. 2026-11-23g: filter brackets + center tee. 2026-11-23f: +$4/$4/$3 — spray self-drillers. 2026-11-23e: +$15 — wet-zone connectors (Waytek). 2026-11-23d: +$115/$107/$100 — drum-end foam seal firmed. 2026-11-23c: +$96/$16/−$64 — light-trap wiper brush + holder firmed. 2026-11-23b: +$75/$70/$66 — Powerwerx MRBF/busbar/charger + McMaster 8694K88 beam-notch seal firmed. 2026-11-23: −$29/$30/$30 — pump-mount shirt shares the SYP sheets (3 SYP sheets). 2026-11-22f: stay-anchor sleeve tube firmed (7767T761). 2026-11-22e: +$20/$30/$40 — stay-anchor M16 crush sleeves. 2026-11-22d: crush-sleeve tube firmed (McMaster 7767T236, 2× 8 ft). 2026-11-22c: M12×75 firmed.2026-11-22b: +$30/$47/$65 — film crush sleeves + M12×75. 2026-11-22: +$100/$149/$198 — wall-bolt crush sleeves (walkway + IBC hangers). 2026-11-21c: −$100 blackout poly + tape removed. 2026-11-21b: −$113 film-plane edge seal removed. 2026-11-21: drum-exit GRP grating dropped. 2026-11-20d: walkway angle firm + plywood brackets from it. 2026-11-20c: +$20/$30/$40 — drain-pump switches S-05/S-03. 2026-11-20b: Merged with the EP fixings + cooler box (38790/43729/57080 before).
    # +$18/$32/$45 — X-port camlock dust caps. 2026-11-20: −$210/−$490/+$5,700 — §9 Licenses & permits computed from its lines (permits; CDL in
    # High only, baseline is commercial hire), was a fixed $220/$790/$1,620. 2026-11-19c: −$8/$14/$20 — IBC-2 float switch dropped. 2026-11-19b:
    # +$19 — flex-jumper SS clamps 2→3 10-packs. 2026-11-19: +$9 — flex jumpers on both ends of the Blue equalization tie (barbs 8→10).
    # 2026-11-18d: +$20/$30/$40 — CV-2/CV-3. 2026-11-18c: −$4 — X1 fill cross → tee. 2026-11-18b: +$5 — Fan-A grille frame widened (320×5mm).
    # 2026-11-18: +$15 — Fan-A grille mounting plate (3mm Al over the corrugation; §5b band derives from the ventilation low). 2026-11-17c: −$5 —
    # walkway std-bracket count 13→11 propagated to its nuts/washers (pre-existing stale fastener count). 2026-11-17b: +$67/$108/$150 —
    # report-reconciliation sweep backfilled 5 parts named in reports but absent from the registry: spray manifold clips + IBC-2 Blue float switch
    # + IBC bar-end L-cleats (§5), fan louver grilles ×2 (§5b), right-walkway grating-bearer L-angle (§6a). 2026-11-17: +$40 — inverter DC
    # protection backfilled into the electrical registry (was in §8 BOM, missing from parts.py). 2026-11-16b: −$32 — AWG rationalization (single
    # 12 AWG distribution). 2026-11-16: +$5 — Circuit-C split (B′): master pump switch → 2-pole DPST. 2026-11-13: +$9 — floor-anchor self-driller
    # re-sourced (F14C325FDC → McMaster 90822A536, $1.30 ea was $1.02): walkway +$6, ibc-frame +$3. 2026-11-09: −$7 — M8 fastener standardization
    # (film −$8 / shelf +$1): M8×25 304 SS onto one SKU 92314A711 (50-pack, retired steel dup 91310A535), M8 flat washer onto 98689A673 (retired
    # dup 91166A270). 2026-11-07: +$12 — M12×30 foot/leg bolts (×36) firmed to McMaster 91280A716 ($0.85 ea, was ~$0.50): ibc-frame +$5, walkway
    # +$7. # 2026-11-06b: apron draw latches 8 installed as ONE 10-pack = $9.85 total (10-pack price). 2026-11-06: −$83 panel apron latch 1619A74
    # cam → 1590A13 draw latch. 2026-11-06: −$83/$83/$83 panel apron latch 1619A74 cam → 1590A13 draw latch (4× $9.85). 2026-11-05b: +$74/$62/$50
    # panel apron latch → reuse 1619A74 (handle INSIDE, convention-matched; 2D+3D reconciled). 2026-11-05: −$11/$20/$26 panel apron fold-down →
    # pull-out corner apron (Sheet 16 redesign). 2026-10 reconcile: −$79/$102/$125 (walkway std-bracket count 13→11 corrected to the 3D).
    # 2026-10-12: +$138/$204/$270 — floor anchoring redesigned to self-tapped sub-plates (strongbacks) for the IBC feet (+$46/$68/$90) + the
    # walkway floor-legs (+$113/$156/$199): container-floor cross-members aren't standardized, so feet/legs bolt to a plate that self-taps into
    # whatever members it spans. 2026-10-10: +$21/$21/$20 — IBC J1 foot anchors reconciled to 4× M12/foot (owner-confirmed) + spray $1 rounding
    # realign. 2026-10-07: +$20/$36 electrical conduit-support-clips. # 2026-10-07: +$27 led-channel 6→7 (Circuit-G 4th run over the tray center).
    # 2026-10-04: +$1/$2/$2 — P-clips 85→87 (corridor blue frame clips). 2026-10-03c: +$3/$5/$6 — P-clips 80→86 (drain-riser spine extended toward
    # the end wall). 2026-10-03b: +$19/$26/$32 — P-clips 46→80 (pinhole-panel audit). 2026-10-03: +$4/$5/$7 — P-clips 39→46 (3rd clamp rows on the
    # raised corridor boards + P-01 straddle clamps). (earlier cost history, 2026-09 and before: RELEASE.md + git log).
    "walkway": (3238, 3779, 4340), # 2026-12-28: left walkway posts thicker, the long ones wider (+45/+50/+60). 2026-12-27: floor-leg ribs, wider feet (+10/+10/+10). 2026-12-26: pipe cover (+90/+100/+109). 2026-12-26: outside plates 3/8 + 1/2in, fewer M12 shim washers (+245/+245/+245). 2026-12-25: M12×75 and washer shares re-based (88 bolts, 413 washers) (+1/+1/+1). 2026-12-25: the 13 bolts behind the folded cargo doors → M12×70 countersunk 91263A945; M12×75 11 → 9 packs, re-based shares (+4/+4/+4). 2026-12-25: 4 deck end seats (+24/+36/+48). 2026-12-22: grating clips → Zoro Fibergrate 710200/25, 2 × 25-pack (−80/−80/−80). 2026-12-22: Sikaflex primer (McMaster 7442A31) under the wall-bolt beads (+28/+28/+28). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (0/0/0 after rounding). 2026-12-21: dry-zone finish: one powder-coat batch (walkway, IBC frame, film saddles); everything else Clean Metal Primer + 7776502 flat black; 7769830 retired (+46/+86/+126). 2026-12-21: sourced — Sikaflex-1a 6937T93 sealant, DP8010 applicator 7467A41 + 7467A13 nozzles (+4/+1/−1). 2026-12-21: screws consolidation (-10/-10/-11). 2026-12-21: M6 rivet-nut tool firm (+11/+1/-8). 2026-12-21: consolidation screws + spacers firm (+23/+18/+13). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-43/-37/-33). 2026-12-20: clip screw 92314A673 firm (+3/−5/−13). 2026-12-19: sealant re-spread to 121 bolts (−1/0/0). 2026-12-19: reinforcing plates widened to 350mm (+77/+100/+124). 2026-12-19: grating clip M6 fixings + rivnuts + tool (+60/+77/+94). 2026-12-19: WF3 corner bolts → M12×75 91280A734 (+3/+3/+3). 2026-12-19: combined corner plates ×2 → ×4 (+50/+65/+80). 2026-12-19: beam-lock screws 90420A612 firm (+3/0/−3). 2026-12-19: wall-bolt sealant shared over 113 bolts (the film plane's 24 join), −3/−4/−4. 2026-12-18o: small-items pass: wall-bolt sealant shared over 89 bolts (the 8 M16 stay bolts join), −2/−2/−2. 2026-12-18n: grating clips 30 → 36, corners only (+68/+68/+67). 2026-12-18: −98/−81/−63 — parts-coverage audit: orphan 192in grating-bearer stick deleted + the 60in bracket stick moved to water (−148/−148/−146); WF3 20→12 bolts priced once, at the shared-pack rate (−19); WF4b split washers + shared re-spread (+15/+15/+14); new beam-lock TEKs (+8/+11/+14), walkway paint (+30/+40/+50), wall-bolt sealant share (+16/+20/+24). 2026-12-14: angle re-quoted as 192in + 60in. 2026-12-11 shared packs (whole packs bought across systems, each system its share) + IBC mat → Home Depot: +28. 2026-12-11: +$308/$301/$288 — hold-down clips firmed (Fibergrate 710200 Type M2, US Plastic 49307, 30 × $11.27); the GRP-grating rounding pad (+5/+10) removed. 2026-11-22b: crush-sleeve tube firmed (McMaster 7767T236). 2026-11-22: +$80/$119/$158 — wall-bolt crush sleeves (WF6). 2026-11-21: −$50/$57/$65 — separate drum-exit GRP grating dropped (the punch-out is integral to the left lift-out and nests on the 2 stock panels). 2026-11-20: +$69/$44/$18 — 1×1×3/16 angle firm $93.56 (20 ft; also the plywood brackets). 2026-11-17b: −$5 — std-bracket count 13→11
    # propagated to its nuts/washers (nuts/split 59→53, flat 236→212). 2026-11-17: +$25/$50/$75 — right-walkway grating-bearer L-angle
    # (walkway-right-bearer; §8.1, absent from cut list + registry). 2026-11-13: +$6 — floor-anchor self-driller re-sourced (F14C325FDC → McMaster
    # 90822A536, #14×3½ 410 SS $1.30 ea, was $1.02). 2026-11-07: +$7 — 20× M12×30 leg bolts firmed (91280A716 $0.85 ea). # 2026-10 reconcile:
    # −$79/$102/$125 — std cantilever brackets corrected 13→11 (3 near + 8 far; the 5 near-wide bays are widened brackets) + reinf ×13→×11 + M12
    # ×59→53, matching the 3D station math. 2026-10-12: +$113/$156/$199 — floor-leg anchoring → one continuous self-tapped sub-plate (strongback)
    # + self-drilling TEKs + leg→plate bolts (replaces 20× #14 floor screws; cross-member pitch not standardized). 2026-09-07: +$9 — M12 wall
    # bolts standardized to ×70 (single zinc wall length). 2026-08-19: −$116/$125/$135 — IBC-owned center arms + J6 hardware + half-lap screws
    # moved to ibc-frame (§5), per the ownership boundary. 2026-08-16d: +$55/+$43/+$31 — arm FIRM price (Metal Supermarkets $91.32/36in cut vs the
    # $36-60 est). 2026-08-16c: −$10/−$13/−$15 — J6 4→2 bolts/arm (central column) less 4 M12×100 + 4 crush sleeves. 2026-08-16b: +$2/+$3/+$4 — 4×
    # #14 TEK half-lap hold-down screws. 2026-08-16: +$62/+$85/+$108 — RWK center arms hollow tube → SOLID 2×1 flat bar (split out) + J6 end-plate
    # hardware (8× M12×100 + 4 plates + 8 crush sleeves) less 4 arm-clamp M12×70. # 2026-08-07 (#26): +$107/+$123 — RWK frame 2×⅞ (non-stock) →
    # 2×1×0.120 real MetalsDepot price + floor-leg arms 2×1. # 2026-07-23b: bump extended 2nd rib toward IBC — 1 near bracket std->widened
    # (+$12/$22)
    "water": (10155, 10906, 11695), # 2026-12-29: spring pin firm (+1/+1/+1). 2026-12-24: outlet caps → CPP (−151/−151/−151). 2026-12-28: spray arm on a spring pin, no collar or elbow; a clip and straps for the pool pole (-6/-6/-6). 2026-12-28: two pipe unions and their adapters dropped, one snap clip (-9/-9/-9). 2026-12-28: pressure gauge before filter F-01 (+14/+14/+14). 2026-12-28: hoses at every pump, tank, filter and tote cap (+126/+126/+126). 2026-12-27: tenth DP8010 cartridge (+64), half-circle jets (−6). 2026-12-27: five more mixing nozzles for the gutter shims (+12/+12/+12). 2026-12-27: half-lap screws on their own pack (+9/+9/+9). 2026-12-27: dip tubes' adapters and pipe tap (+12/+12/+12). 2026-12-27: six 90° pipe elbows swapped for 45° (-1/-1/-1). 2026-12-27: side-board screws on their own 25-pack (+3/+3/+3). 2026-12-26: shared #14 screw packs spread wider (-1/-1/-1). 2026-12-26: third #14 screw pack, shares re-based (+8/+8/+8). 2026-12-26: 1/2in tees 10 → 6 (-4/-4/-4). 2026-12-26: elbows at the walkway arm (-1/-1/-1). 2026-12-26: 4-core pump feed cable (+70/+70/+70). 2026-12-26: clip-screw shares re-based (+1/+1/+1). 2026-12-26: upper totes' cage corners (+66/+80/+93). 2026-12-26: front-bar cleat screws (+15/+20/+25). 2026-12-26: M12 washer shares re-based (-1/-1/-1). 2026-12-26: M5 nut and washer shares re-based (-1/-1/-1). 2026-12-25: clip-screw, nut and washer shares re-based (-3/-3/-3). 2026-12-25: filter-board weld studs + spine cleat screws (+22/+30/+37). 2026-12-25: accumulator band clamps firm, McMaster 45945K37 2 × $13.73 (+21/+18/+15). 2026-12-25: side-board bracket angle 1-1/4in, Online Metals #9909 (+14/+14/+14). 2026-12-23: tote breathers → CPP HMVMN20MM027, $128.44 delivered for 4 (−483/−483/−483). 2026-12-22: tray DP8010 → Haus of Tools (−108) + spray wing sheet → Online Metals (−20) (−128/−128/−128). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): IBC frame tube (−355/−355/−355). 2026-12-22: #8 × 2in skid-block screws sourced 90031A205 $21.17/100 (+11/+8/+5). 2026-12-22: tray pickup → Lifegard R441008 strainer (−19/−19/−19). 2026-12-22: skid mounts back-screwed + accumulator band clamps (+14/+20/+26). 2026-12-22: end-wall bolts 91280A739 × 2 packs (+4/+4/+4). 2026-12-22: filter screws sourced, 92005A444 $15.56/50 (+3/+1/−1). 2026-12-22: wall-hanger backings → one 5/16 × 2-1/2in × 6 ft flat bar (est.) (−2/−4/−6). 2026-12-22: end-wall D-ring plate bar firm, Metal Supermarkets 1 × 1-1/2in × 3 ft $116.93 (+22/−2/−25). 2026-12-22: IBC front bars 2 × 1 × 0.120 on 1/4in packers; end-wall D-ring plates 1 × 1-1/2in (Metal Supermarkets) + M12×100; front rail 3/4 × 1-1/2in (+92/+119/+145). 2026-12-22: IBC frame tube bought as 20 ft (240in) sticks, Metal Supermarkets' max; end-wall backing, feet, bar cleats to imperial stock (−203/−203/−203). 2026-12-22: tray seam nylocs + washers → 316, 94205A250 + 95211A160 firm; shared 18-8 nyloc pack re-spread (+14/+14/+14). 2026-12-22: Sikaflex primer (McMaster 7442A31) under the wall-bolt beads (+11/+11/+11). 2026-12-21: P-04 #8 × 1in wood screws firm, 90031A199 $14.72 (+9/+7/+5). 2026-12-21: end-wall flat bar 2 → 3 ft, the narrowed front rail cut from it (ibcf-front-rail retired) (+5/+6/+8). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (+5/+9/+13). 2026-12-21: dry-zone finish: one powder-coat batch (walkway, IBC frame, film saddles); everything else Clean Metal Primer + 7776502 flat black; 7769830 retired (+10/+40/+70). 2026-12-21: IBC frame tube re-priced at the panel/door retail $/ft pending the bulk tube quote (+1291/+1261/+1231). 2026-12-21: busbar/relay M5 washers + nylocs from the spray 18-8 packs, zinc packs retired (-4/-4/-4). 2026-12-21: #12 drilling screws 2 packs, IBC-frame share re-spread (+6/+6/+6). 2026-12-21: sourced — Sikaflex-1a 6937T93 sealant, DP8010 applicator 7467A41 + 7467A13 nozzles (+166/+148/+129). 2026-12-21: screws consolidation (-44/-44/-44). 2026-12-21: consolidation screws + spacers firm (+39/+29/+20). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-99/-99/-100). 2026-12-20m: pump washers 90333A009 firm (+2/0/−2). 2026-12-20l: pump screws firm + finishing washers (+15/+14/+13). 2026-12-20k: pump-to-shirt screws (est., +8/+11/+14). 2026-12-20: IBC front-bar cleat screws 90822A580 firm (+5/+1/−2). 2026-12-20b: tray seam nuts 18-8 (+2). 2026-12-20: tray 3 panels from 72 × 120in sheets, brake-offset gutter + gutter shims, pressed well, wheel bridges (+854/+948/+1042). 2026-12-19: corridor end-wall D-ring plates, 7/8in inside plates (+58/+48/+73). 2026-12-19: end-wall D-ring plates, −4 lash rings (0/+7/+14). 2026-12-19: end-wall strap D-rings; CJ sleeves from stock (+17/+14/+14). 2026-12-19: Ø18 filter washers (+6/+6/+6). 2026-12-19: M6 screws + washers firm (+19/+14/+9). 2026-12-19: SP1 screws + M6 tee-nuts firm (+14/+2/−10). 2026-12-19: inch → metric fasteners. (−31/−18/−8). 2026-12-19: friction mat → ¼in SBR pads 8634K14 (+5/+5/+5). 2026-12-19: SP1 → M6, CJ M12×90, spray cheek angle + crush tube firm (−2/−14/−19). 2026-12-19: IBC hold-down screws firm (+7/+5/+3). 2026-12-19: IBC front-bar BC joint screwed — bolt hardware removed (−74/−80/−86). 2026-12-19: spray cheek hardware + saddle bar firm (+28/+23/+18); CJ bolt → M12×80 91280A735 (≈0). 2026-12-19: P-clip screws → #12 + washers (+12/+16/+20). 2026-12-19: IBC-frame M12 18-8 nylocs firm 93625A400 (−4/−14/−24). 2026-12-19: corridor panel-mount wood screws firm (90294A245 + 90294A255) +10/+10/+9. 2026-12-19: IBC-frame wall-bolt sealant share re-spread over 113 bolts (−1/−1/−1). 2026-12-18o: small-items pass: IBC-frame wall-bolt sealant share re-spread over 89 bolts (0/0/−1). 2026-12-18n: tray shim-to-floor bond PL Premium → DP8010 + DP8010 gun + nozzles (+262/+280/+297). 2026-12-18c: +355/+387/+421 — parts-coverage audit (tray DP8010 lamination +229; IBC frame +49/+70/+91; SP1 + P-clip screws, tee-nuts, bracket-angle stick +70/+78/+86; spray hose +7/+11/+15). 2026-12-18b: SP2 screws firm 92485A705 2× $8.89 (−8/−18/−28). 2026-12-18: side-board bracket screws → flat-head CSK (est) +3/+13/+23. 2026-12-16: −3/+6/+11 spray — carriage cheeks replace the clamp plates. 2026-12-15: −2/−10/−17 spray — clamp bar 8992K591. 2026-12-15: −1/−4/−7 spray — cotter pins firmed (98338A175). 2026-12-15: +5 spray — beam-clamp bar 1/4 × 2-1/2in. 2026-12-15: +10/+5/0 spray — jet-hole punch firmed (DIG 16-035R $14.97). 2026-12-15: +5 spray — 4 ft arm tube. 2026-12-15: +5/+10/+15 spray — jet-hole punch. 2026-12-15: +13/+24/+34 spray — beam-clamp bar 1/4 × 2-1/4in + axle cotter pins. 2026-12-15: −19/−20/−21 spray — manifold ties replace the cushion clamps + 90° feed elbow. 2026-12-15: half-lap M5 flat-heads firmed (93395A313 $9.73/25). 2026-12-15: +13/+20/+26 spray — beam-clamp M5×50 flat heads + 1/2in spacer bar. 2026-12-15: ribbon clips dropped (−$10). 2026-12-14: ribbon braces 1× 3ft bar. 2026-12-14: IBC cut list = 3D (16 L-cleats, front rail). 2026-12-14: 4th pump-support board (+4 brackets, +8 TEK). 2026-12-13: +3 spray — M6 nylocs → 18-8 93625A250. 2026-12-12: −1 spray — nyloc pack re-split. 2026-12-12: +5 spray — shared M6 packs re-split. 2026-12-11 reconcile (stragglers removed): Powerpoles dropped −7, ½in trunk +2 sticks / ¾in −1 stick +4. 2026-12-11 shared packs (whole packs bought across systems, each system its share) + IBC mat → Home Depot: +47/+27/+7. 2026-12-11 pack audit (single-system packs costed whole): +41 (filter screws/washers, ribbon clips, IBC M12×65/×100, tray M6). 2026-12-11d: M10 jam nut 90710A125 +3/+3/−1. 2026-12-11c: −$38/−$36/−$34 — spray-arm joint igus GFSM-10-AG-ES. 2026-12-11b: +$51 — spray-arm rod end McMaster 2988K15 (stainless). 2026-12-11: +$18/$18/$19 — spray-manifold clips firmed (Ancor 403892). 2026-12-09: −$38 — arm tube 2 ft. 2026-12-09: −$17 — beam clamp bar 8992K508. 2026-12-09: −$4 — spray arm tube 9056K75 ($60.22, was 9056K36 $64.03). 2026-12-08: +$30/+$45/+$60 — X-port recess box (3mm mild steel, material). 2026-12-07: −$6 — rear-panel brackets welded (RP2/W7): 12 fewer #14 TEK screws (36 → 24). 2026-12-07: −$62 — tray-sump suction → 1/2in Sch40 on a Boshart 17FVSS-050 foot valve with a P-04 suction flex jumper (1in hose coil + 1in clip pack gone). 2026-12-07: −$1 — waste merge riser turns straight into IBC-4 (one 1/2in elbow fewer). 2026-12-07: −$2 — the X1 drop's two 45° elbows dropped. 2026-12-07: +$6 — nylon clip-spacer washers 2→3 packs (53: the lower drain-riser spine's flush clips). 2026-12-06: +$15 — 1/2in loop clamps 4→5 packs (109 clips: mouth spine, near-board extension, X1 riser, corridor-drop and F1-feed clips). 2026-12-04: breathers → 4× Cary 26BX34 1.0 psi +405. 2026-11-30o: clip spacer washers +12. 2026-11-30n: BV-03 jog elbows +3. 2026-11-30m: 45° elbow firmed +1/−1. 2026-11-30l: -87/-85 — all-1/2in water lines (1in valves/CV/reducers/tees/elbows out; 4596K437 bushings, 48315K91/K98 barbs, 1/2in valves/fittings up; filter-skid inter-stage stays 1in). 2026-11-30k: +$29 — 2nd corridor SYP sheet (taller rear board + far-hi board). 2026-11-30j: −$55 — CV-1 → McMaster 45275K44 swing check ($26.72). 2026-11-30i: +$3 — flex-jumper hose clamps → Everbilt 6720595 (16 ea). 2026-11-30h: −$1 — clips re-split from the drawn clamps (73 × 1/2in, 31 × 1in incl. the tray-sump hose). 2026-11-30g: +$24 — ½in pipe 8→13 sticks (recounted from the 3D model). 2026-11-30e: +$67/+$45/+$24 — 1in lines drawn at true size: 4880K001 reducers 3→7 (+$8) and pipe clips firmed per pipe size at McMaster (+$59/+$37/+$16). 2026-11-30d: −$1/±$0/±$0 — 3W-DV-01's three ½in male adapters → McMaster 4880K61 ($0.57, was Charlotte $0.79). 2026-11-30c: +$129/+$103/+$78 — water parts firmed: 8× 2in×1in Sch80 top-cap bushings (Charlotte PVC 08200 4400, $13.74), 4× breather locknuts (McMaster 3185K117, $10.92), 3× X-port camlock dust caps (McMaster 5535K44, $16.53), 2× 1in 45° elbows (Charlotte PVC023091000HD, $1.83), PTFE tape as one 5-pack ($2.36). 2026-11-30b: +$4/+$1/−$2 — SV-02 female adapters firmed (2× McMaster 4880K81, $0.71) and the ¼in sample spouts firmed (2× McMaster 9173K31 ¼in Sch80 NPT male × plain 2in, $3.48). 2026-11-30: +$1/−$2/−$6 — reducers firmed at McMaster: 3W-DV-01 on 3× 4880K001 1in×½in socket reducers ($1.91, then a ½in stub and male adapter), SV-01 on 2× 4880K083 1in socket × ½in FNPT adapters ($1.30); the 5 estimated reducing bushings and 2 of the 4 ½in female adapters go. 2026-11-29g: −$5/±$0/+$5 — SV-01/SV-02 → McMaster 3525N13 in-line sampling valves ($13.42, was $19.26) + ¼in spouts, ½in female adapters and 2 more reducing bushings (SKU pending). 2026-11-29f: −$34/−$32/−$31 — 3W-DV-01 → the ½in SMC 639 (US Plastic 22365 $25.67, was an unverified 1in $61.31) on 3× 1in×½in reducing bushings (SKU pending, $1–2 est); ½in adapters +3, 1in adapters −3. 2026-11-29e: −$107 — SMC valves with drawings: 6× ½in BV → PVC250-8F8F-B-BRKT (US Plastic 22136 $20.60, was Grainger 803HZ1 $23.64), 3W-DV-02 + BV-05 → SMC 639 (US Plastic 22365 $25.67, was $23.99), CV-2/CV-3 → SMC 685 (US Plastic 22210 $11.07, was McMaster 4721K13 $57.38). 2026-11-29c: +$152/+$143/+$133 — check valves → McMaster 4721K13/4721K15. 2026-11-29b: −$79/−$80/−$80 — 1in valves → Grainger 367G78. 2026-11-29: −$3 — 803HZ1 re-priced $23.64. 2026-11-28c: +$17 — IBC-4 draws through its top cap. 2026-11-28b: +$218/$227/$238 — Cary 26WA46 breathers on all four totes. 2026-11-28: +$3 — P-05 lead lifts over the Blue trunk (2 elbows). 2026-11-27d: +$37/$38/$39 — IBC-3 draws through its top cap. 2026-11-27c: +$7 — Cary 26WN2H outlet adapters. 2026-11-27b: +$16 — Blue-cap vent stoppers (10-pack). 2026-11-27: +$271/$275/$280 — C2 Blue cap lines. 2026-11-26c: −$24 — outlet adapter firmed, X1 fills IBC-2 only. 2026-11-26b: +$28 — NPS outlet adapters. 2026-11-26: −$246 — top-cap fill + threaded-outlet tote connections. 2026-11-25c: −$6 — X4 pickup to the IBC-4 outlet (bulkhead + barb out, GHT elbow in). 2026-11-25b: +$60 — IBC outlet hose adapters (Uline H-12034, 4×). 2026-11-25: −$23/−$33/−$43 — IBC frame feet → corridor-only (smaller sub-plate, 16→8 foot bolts). 2026-11-24: −$5 — tote-wall bulkheads replace the S60 adapters. 2026-11-24: +$86 — tote vents (4×). 2026-11-23d: +$2 — Big Blue brackets 3× FM25W-KIT. 2026-11-23c: filter brackets Amazon, center tee DripDepot 14683. 2026-11-23b: +$4/$4/$3 — spray self-drillers firmed. 2026-11-23: −$29/$30/$30 — pump-mount shirt shares the SYP sheets. 2026-11-22b: crush-sleeve tube firmed. 2026-11-22: +$20/$30/$40 — IBC wall-hanger crush sleeves. 2026-11-20b: −$27/$44/$63 — plywood brackets cut from the walkway angle. 2026-11-20: +$18/$32/$45 — 3× X-port camlock dust caps.
    # 2026-11-19c: −$8/$14/$20 — IBC-2 float switch dropped. 2026-11-19b: +$19 — flex-jumper SS clamps 2→3 10-packs. 2026-11-19: +$9 — Blue
    # equalization tie flex jumpers (ibc-flex-barb-m/f 8→10). 2026-11-18b: +$20/$30/$40 — CV-2/CV-3 waste-leg checks. 2026-11-18: −$4 — X1 cross →
    # tee. 2026-11-17: +$22/$38/$55 — spray manifold clips +$8/$11/$15, IBC-2 float switch +$8/$14/$20, IBC bar-end L-cleats +$6/$13/$20 (all
    # named in-report, absent from the registry). 2026-11-13: +$3 — IBC floor-anchor self-driller re-sourced (F14C325FDC → McMaster 90822A536).
    # 2026-11-07: +$5 — 16× M12×30 IBC foot bolts firmed (91280A716 $0.85 ea). # 2026-10-12: +$25/$48/$71 — IBC J1 floor anchoring → self-tapped
    # sub-plate + self-drilling TEKs + foot→plate bolts (replaces the M12×70 floor thru-bolts; cross-member pitch not standardized). 2026-10-10:
    # +$21/$21/$20 — IBC J1 foot anchors #14 self-driller → M12×70 thru-bolt + nuts/washers (owner-confirmed 4× M12/foot) + spray high $1 rounding
    # realign. 2026-10-04: +$1/$2/$2 — pipe-support-clips 85→87 (corridor blue frame clips: suction loop-back + supply-trunk mouth crossing).
    # 2026-10-03c: +$3/$5/$6 — pipe-support-clips 80→86 (spine extended toward the end wall → end-port clips). 2026-10-03b: +$19/$26/$32 —
    # pipe-support-clips 46→80 (pinhole-panel audit). 2026-10-03: +$4/$5/$7 — pipe-support-clips 39→46 (far+near-lower each gained a 3rd clamp row
    # on the raised corridor boards, +2 straddling the P-01 suction valve). 2026-09-07: +$2 ibc-frame — J3 wall-hanger bolts ×65→×70 (single zinc
    # wall length). 2026-09-07: filter ply-mount 5/16→1/4 firmed (screw 90272A552 + washer 90850A100, −$10 net) + #14 TEK firmed (90822A620).
    # 2026-08-19: +$116/$125/$135 ibc-frame — the IBC-owned walkway center arms + J6 connection reconciled from walkway §6a. 2026-08-18b:
    # +$10/$15/$20 ibc-frame (16 L-cleat nut backing plates). 2026-08-18: −$16/$15/$16 ibc-frame (J2 corridor cleat → L-angle + 1 horizontal
    # bolt). ... (earlier cost history: RELEASE.md + git log).
    "container": (2300, 3300, 4300),
    "lightlock": (4611, 4939, 5268), # 2026-12-29: second pack of holder rivets (+14/+14/+14). 2026-12-25: drum channel filler strips, 8975K111 (+13/+13/+13). 2026-12-24: rivet packs matched to true stacks + mullion ties from one angle stick (−9/−9/−9). 2026-12-27: second pack of holder-rivet washers (+3/+3/+3). 2026-12-23: bearing mount plates → Online Metals #9612 (−36/−36/−36). 2026-12-22: DP8010 → Haus of Tools $64.26 (−36/−36/−36). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): ring blank #12499 (−120/−120/−120). 2026-12-22: Grainger 2EYP1 1 × 1 × 1/8in angle firm $12.47 (was $12.20) (+1/+1/+1). 2026-12-22: upper bearing ring blank firm, Metal Supermarkets $430.93 (+281/+241/+201). 2026-12-21: axle-beam notch widened to ±5.34° and sealed from the 8694K97 roll; 8694K88 retired (-30/-30/-30). 2026-12-21: shared 91166A270 M8 washer pack now 40 used (shelf cleat bolts take two each), shares re-spread (-1/-1/-1). 2026-12-21: drum-end seal → one 8694K97 roll (−221), handle stile → mild steel (−59/−44/−29) (-280/-265/-250). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (+1/+1/+1). 2026-12-21: one Grainger 2EYP1 order for all seven 1 × 1 × 1/8in 6061 Al angle sticks (rim rings, channel strips + L-clips, corner ribs) (-322/-322/-322). 2026-12-21: shared M8 bolt/washer packs now also feed the cooler box (-1/-1/-1). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-33/-33/-33). 2026-12-20: drum-lock plunger 97158A120 + block bar 8910K838 firm (+111/+83/+56). 2026-12-20: drum-end foam rings run across both openings — 2 strips per layer (+139/+139/+139). 2026-12-20: drum transport lock designed — plunger + block bar + fit-up replace the pin est. (+75/+111/+145). 2026-12-19: M6 rivnut firm (−2/−5/−8). 2026-12-19: inch → metric fasteners. (+1/+4/+7). 2026-12-19: stile plug bar 9143K221 firm (+24/+19/+14). 2026-12-19: holder rivets → 97525A425 (+1/+1/+1). 2026-12-19: long rivets 97525A440, holder washers 92141A005, mullion nylocs + washers firm (+13/−1/−15). 2026-12-19: F2 ring screws 91294A337 firm (+4/−1/−3). 2026-12-19: F3 collar screws 91294A336 firm (+5/+3/−2). 2026-12-19: retainer screw 92314A787 firm (+5/+3/+1). 2026-12-19: holder rivets 97525A420 firm (+1/−1/−3). 2026-12-18o: small-items pass (+177/+194/+212): DP8010 1 → 3 cartridges from the bond-area count (+152), drum transport lock pin + receiver est. — design pending (+25/+42/+60); 16 L-clip → mullion rivets from the existing 97525A425 pack (0). 2026-12-18m: hinged-panel/light-trap parts-coverage audit (+52/+190/+329): housing + drum HDPE 3 → 2 sheets each (−308), bearing ring + collar blanks, Type III anodize + Tef-Gel, stile-plug bar, long-grip rivets, holder rivets → 97525A420 + washers, fastener lot split into real lines (F2/F3 M10×50/×45). 2026-12-18e: brush-holder pan-head pack dropped (−7). 2026-12-18c: channel-support angle → Metal Supermarkets $64.44/48in ×4 (+189). 2026-12-18b: weld touch-in → 2× 7776830 aerosol $13.96 (−26/−41/−56). 2026-12-18: bearing rings re-priced $8.11 + $7.59 (+2/+2/+1). 2026-12-17k: pull-handle screws come from the shelf 90272A540 pack (the j est. line dropped). 2026-12-17g: mount plates → one 7702N731 bar $208.90 (−45). 2026-12-17f: mount plates 2× 1388K331 10×10in (+127). 2026-12-17e: stub bar McMaster 8924K526 $137.85 firm (+97/+82/+67). 2026-12-17d: firm caps plate $884.76, housing ring $52.79, mount plate 1388K331 $126.91, drum channel 9001K42 2× $26.39; stub bar est. (+649/+471/+294). 2026-12-17c: handle stile firm 76in $99.73 (+49/+26/+4). 2026-12-17b: rim angle firm 2× $56.46 (+8/0/−7). 2026-12-17: rim angle → 1 × 1 × 1/8in, 2× 84in (a ring is ~2,050mm with rolling allowance; owner quote $48.63/6 ft) +60/+45/+30. 2026-12-15: +$85/$140/$195 — housing rivet ring (ll-housing-ring + ll-housing-ring-fab). 2026-12-11 reconcile (stragglers removed): rim rivets → 97525A435 from the housing pack −14. 2026-11-23c: +$115/$107/$100 — drum-end foam seal firmed (93375K29 + 93375K27). 2026-11-23b: +$96/$16/−$64 — wiper brush 74405T126 + holder 8813T426 firmed (running gap 13→16mm). 2026-11-23: +$17/$13/$9 — beam-notch EPDM foam firmed (McMaster 8694K88). 2026-10-27: +$12/$16/$20 — beam-penetration EPDM foam light-seals (ll-beam-notch-seal, 4 notches). 2026-09-09: +$97/$69/$42 — opening-edge
    # U-channels → Eagle H-divider mullions (SGN-113, $38/12ft ×4 = $152 firm, was est $55/$83/$110); the housing is now 2 arc panels sliding into
    # the H slots (weld-free seam). 2026-09-08b: channel-support strips FIRMED — Metals Depot 1×1×1/8 6061-T6 Al angle $17.20/4ft ×4 = $68.80 (was
    # est $20/$32/$45); +$49/$37/$24. 2026-09-08: +$20/$32/$45 — 4 formed-Al channel-support strip beams (ll-channel-strip; one across each
    # housing opening top+bottom, rail-to-rail so the U-channels rivet to a member) + housing rim-angle dropped (skin fixes directly to the outer
    # beam face; rim-rivets label change, no cost). 2026-09-08: +$30/$43/$55 — rotating-drum opening-edge Al U-channels (ll-drum-channel, riveted;
    # mirrors the housing openings). Housing opening channels moved bonded→rivet-only (no cost change). 2026-08-26: −$29/−$19/−$9 — bearing
    # ring/collar → TAPPED Ø230×12 mount plates (ll-mount-plates 2× $12–22) REPLACE the ring/collar rivet-nuts (ll-rivet-nuts $53 retired — the
    # 12mm plate taps directly); axle beam 100×50→50×50. 2026-08-25h: +$13 — handle feet → 1/4" rivet-nuts in the hollow stile wall (+$8) +
    # brush-holder backup washers for the HDPE (+$5). 2026-08-25g: +$6/$4/$2 — rim-angle→beam TEK → SS blind rivet (97525A425, $14 firm, was est
    # $8–12; 97447A015 holder rivets are the aluminum ones). 2026-08-25f: +$3/$3/$4 — upper END-RETAINER PLATE (Ø90×4, replaces the beam-side
    # circlip on the located hub) + retention re-count (ll-bearing-rings $14→$17/$18). 2026-08-25e: −$4 fasteners lot ($91→$87) — F4 stile→cap M12
    # dropped for M10 CSK (from F1) + M8 grub screws (plug redesign). 2026-08-25d: bearing retaining rings FIRMED $14 (90154A895 + 98455A170).
    # 2026-08-25c: +$8/$11/$15 bearing retaining rings (outer-race retention). 2026-08-25b: +$8/$10/$12 rim-angle→beam TEK screws (weld→TEK,
    # Sheets 9/10). 2026-08-25: −$6 fasteners lot ($97→$91) — F2/F3 ring/collar→beam CSK M10 firmed to McMaster 91294A334 ($5.22/10, was hex
    # 91280A634 $16.64/25). 2026-08-24d: fastener/hardware batch firmed — DP8010 7467A36 $76.29 (was est 48–68); fasteners lot → $97 firm (F1–F7
    # SS bolts/nuts/washers, McMaster SKUs); NEW ll-rivet-nuts $53 (20× M10 twist-resist 95105A199 + setting tool 96349A866); NEW ll-holder-rivets
    # $11 (97447A015 ×250). Was (2799, 3334, 3864). Brush/holder + edge-channel still est (researching alt). 2026-08-24c: interior handle →
    # McMaster 1871A65 12" round pull handle ($6.43 firm), was a $25–45 marine grab bar. 2026-08-24b: drum-brush/holder re-spec + off-the-shelf
    # handle — wiper 74715T2→#4 strip brush (4× $22–40) + NEW Al straight-flange holders (4× $18–40); handle bolted (not welded); stile
    # 40×40×3→×5. Was (2818, 3363, 3902); before that (2761, 3223, 3681). Earlier 2026-08-24: metal-cap / lap-joint / edge-channel / drum-brush /
    # stile batch — added Al caps (est $400–700), rim-angle (est $45–90), SS rivets, DP8010, Al edge channels, handle stile; caps HDPE→Al, wiper
    # felt→brush. Al-plate/rim-angle/DP8010/edge/stile/brush/holder prices are ESTIMATES (firm at the Aug-2026 re-price). Was (2046, 2280, 2516)
    "swingpivot": (3209, 3657, 4108), # 2026-12-28: end plates in the pivot-edge stile (+5/+5/+5, estimate). 2026-12-25: tab bolts M12×75 (own pack) → M12×70 countersunk 91263A945 (4 of 25) (-9/-9/-9). 2026-12-23: thrust collar blank → Online Metals $28.65 (−39/−39/−39). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): door frame 240in sticks #10125 (−68/−68/−68). 2026-12-22: stay jam nuts → 2× 3000T757 galvanized pairs (−3/−3/−3). 2026-12-22: door header plate firm, Metal Supermarkets $99.62 / 9 ft (+44/+21/−1). 2026-12-22: Sikaflex primer (McMaster 7442A31) under the wall-bolt beads (+4/+4/+4). 2026-12-21: stay anchor plates 12mm S355 → 1/2in A36 (−272/−252/−232), stay eyes 304 → A36 (−32/−30/−28), door-box sleeves from the DOM stock (−59) (-363/-341/-319). 2026-12-21: door-frame seal → Sikaflex-1a (paintable; Maxisil now light-trap seams only) (-6/-6/-6). 2026-12-21: rigid transport stays (−46/−47/−46) + door-frame wall tabs, tie bolt, sill screws (+1/+4/+6). 2026-12-21: door frame for the real doorway (header plate, 2 × 180in RHS, M10×75 anchors, sealant; −156/−136/−116). 2026-12-21: consolidation screws + spacers firm (+43/+38/+33). 2026-12-21: pivot roof bracket M10 rivet nuts 95105A199 (+8/+8/+8). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-71/-67/-62). 2026-12-20: pivot floor bolts 91280A722 + weld nut 93337A700 firm (−5/−14/−24). 2026-12-19: pivot floor weld nuts + M12×45 (+28/+38/+48). 2026-12-19: thrust collar blank 1388K511 firm (+48/+38/+28). 2026-12-19: hinge-bracket bar 8910K105 firm (+65/+50/+34). 2026-12-19: stay wall hardware (Grainger) + pivot plate bolts firm (+15/−6/−27). 2026-12-19: door-frame anchor bolts + washers firm (−2/−7/−12). 2026-12-19: door-frame rivet nut chosen (95105A207) + M10 setting tool 96349A866 (+35/+25/+15); stay sealant share over 113 bolts (−1/−1/0). 2026-12-18o: small-items pass: stay wall-bolt sealant share, 8 of 89 (+2/+2/+2). 2026-12-18m: parts-coverage audit (+771/+1042/+1313): pivot post line split — hub DOM tube, thrust-collar blank, hub/collar/journal machining, hinge-bracket bar, M12×40 plate bolts, M16 stay wall-bolt set, stay spacers 8 → 4; door frame + 14× M10 anchors (bolt/washer/rivet nut), fixed-box 8 ga plate + 12mm fixed-left ply. 2026-12-18e: fixed far box at the pivot end (+74/+84/+94). 2026-12-18d: landing firm $155.11 (+65/+40/+15). 2026-12-18c: top brush → 3×1 seal landing (est 90–140, +22/+48/+72), spacers 92871A844. 2026-12-18b: anchor-eye bar → 8992K537 $39.42 (+8). 2026-12-18: anchor-eye bar firm 8992K724 $32.02 (−3/−13/−23). 2026-12-17k: pivot plate material 2× McMaster 9143K797 $54.59 firm (+109). 2026-12-17i: wall-anchor plate material 12mm S355 $312.55 firm (+312). 2026-12-17h: fixed-box bolt hardware firm (4 McMaster picks, whole packs) +65/+61/+58. 2026-12-17d: bottom axle beam split out, $81.91 firm (+82). 2026-12-17b: door-frame sticks firm 288in $294.45 + 180in $212.47 (+42/+27/+12). 2026-12-17: owner quotes (Metal Supermarkets) — door frame + leaf top rail 2×1×0.120in 288in $295.45 + 180in est. (+375/+375/+375), pivot post 3.500 × 0.250in welded tube $368.23 + hub est. (+233/+233/+233). 2026-12-16: −$80/−$105/−$130 drop-in rail saddles removed (stale — the left film rails lift out onto L brackets, costed under film). 2026-12-15: door top brush 74405T157 (3in) +3/+2/+2. 2026-12-15: +$56 stay panel end lug/jaw → D-ring + hook. # 2026-12-15: −$65 bottom door brush + holder retired; holder 8813T426. 2026-12-15: +$10/$14/$17 fixed-box → door-frame bolts + spacer sleeves. 2026-12-14: +$35/$45/$55 — 304 wall-anchor stay-eye bar stock (sp-stay-eye). 2026-11-23: +$270 — wall stays re-specified (3/4in 12in-take-up turnbuckle + jaw ends). 2026-11-22b: stay-anchor sleeve tube firmed (McMaster 7767T761 $35.88/ft). 2026-11-22: +$20/$30/$40 — stay-anchor crush sleeves. 2026-08-28: +$70/$95/$120 pivot mount plates + anchor bolts + 3 hinge brackets (hingepanel-bp, previously uncosted). 2026-07-22: journal bushings → igus iglide J JFM-9095-100 $130.53/ea (from GGB DU $211.25) −$162/pair. §6b = hinged-panel §8 swing-pivot + door-frame rows # 2026-07-22: MB9060DU DU journal bushings firmed $211.25/ea (made-to-order, ~3-mo lead) — +$363/pair over the placeholder. §6b = hinged-panel §8 swing-pivot + door-frame rows line items
    "panel": (2714, 2724, 2733), # 2026-12-28: shared screw packs re-spread (−1/+0/+0). 2026-12-28: surround rivets 5 → 4 packs (−13/−14/−14). 2026-12-27: black felt tape for the corner skins' channels (+15/+16/+16). 2026-12-27: no foam ring round the light trap housing, 5 → 4 rolls (-58/-59/-59). 2026-12-26: shared #6 screw pack spread wider (-1/-1/0). 2026-12-26: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-26: fifth foam roll for the side-wall folds (+59/+59/+58). 2026-12-25: 5th rivet pack for the interior face skin's 42 (+13/+14/+14). 2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-25: shared #8 screw pack (+0/+0/−1). 2026-12-25: pivot-corner screws (+1/+1/+1). 2026-12-22: DP8010 → Haus of Tools $64.26 (−24/−24/−24). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): 2 × 2 × 0.120in tube #10343 (−351/−351/−351). 2026-12-22: second #6 × 5/8in latch-screw pack, shared with the chem-shelf lips (+3/+3/+3). 2026-12-22: Grainger 2EYP1 1 × 1 × 1/8in angle firm $12.47 (was $12.20) (+1/0/+2). 2026-12-21: bay mouth-edge angles → 1 × 1 × 1/8in Grainger 2EYP1, HDPE riveted to the angle only (-15/-30/-46). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (+1/+1/+1). 2026-12-21: shared M8 bolt/washer packs now also feed the cooler box (-1/-1/-1). 2026-12-21: sourced — Sikaflex-1a 6937T93 sealant, DP8010 applicator 7467A41 + 7467A13 nozzles (+4/+2/0). 2026-12-21: screws consolidation (-5/-5/-6). 2026-12-20t: latch keepers 1 screw (−1/0/0). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-20/-26/-32). 2026-12-19: M6×45 flat heads firm (+7/+5/+3). 2026-12-19: inch → metric fasteners. (−23/−22/−20). 2026-12-19: latch screws 91070A252 firm (+1/−1/−3). 2026-12-19: apron brush 7 ft + 8813T54 holder firm (+19/+12/+5). 2026-12-19: apron brush 74715T2 + holder + 91555A118 screws (+18/+11/+4). 2026-12-19: apron-base brush → face-mounted 3/4in flanged brush + screws (−44/−30/−16). 2026-12-18o: small-items pass: EPDM 3 → 4 rolls for the 2 drum-side light-seal baffles (+58/+58/+58). 2026-12-18m: parts-coverage audit (−56/−29/+1): U-channel 17 → 7 sticks + DP8010 3 → 2 (−264), surround rivets 2 → 4 packs, enamel 1 → 2 qt + primer + seam sealer, apron-base brush + holder, bay-wall edge angles, Fan-B Sheet 11 hardware, 1590A13 latch screws. 2026-12-18c: EPDM → 3× McMaster 8694K97 $58.33 (−35). 2026-12-18b: apron fasteners + glue + straps firm (+24/+13/+1). 2026-12-18: EPDM → 6× OKAYASU 3/4×2in slit (+182/+167/+150; the old price was a 1/8in tape), paint firm 7776502 $18.48, apron fasteners specced $24–40 (+209/+194/+178 total). # 2026-12-17n: Fan-B band fixings lot (tabs, M8 bolts + tee-nuts, 2×4 cleat, screws) + G/flex 650-8 for the near skin channels on wood (+47/+53/+60). 2026-12-17m: edge channel bonded — rivets 97525A425 ×2 (−15/−16/−15) + DP8010 ×3 (+228). 2026-12-17l: U-channel firm, McMaster 9001K936 17 × 8 ft $18.77 (+199/+159/+119). 2026-12-17i: 2×2 SHS firm 4× 240in $304.86 + 120in $175.53 (+1261/+1238/+1216). 2026-12-17f: 2×2 SHS now ONE order for leaf frame + drum cage, 3× 288in + 1× 192in (+74/+87/+99). 2026-12-17: leaf top rail now cut from the door-frame stick (−30/−37/−45). 2026-12-16: corner skins — ribs vertical only (4→3 sticks −11) + a 3rd rivet pack for the corner skins (+15). 2026-12-15: top rail 2×1 (+30/37/45), 2×2 RHS 3→2 × 6m (−30/35/40). 2026-12-15: −$30/$35/$40 frame RHS 4→3 × 6m (panel to the 3D height; header/sill = cage rails). 2026-11-06b: apron draw latches = 8 installed (2 top + 2 bottom per strip), bought as ONE 10-pack = $9.85 total (10-pack price). 2026-11-06:
    # −$83 apron latch 1619A74 cam ($122) → 1590A13 draw latch. 2026-11-06: −$83/$83/$83 apron latch 1619A74 cam ($122) → 1590A13 draw latch.
    # 2026-11-05b: +$74/$62/$50 apron latch → reuse 1619A74 (4× $30.57 firm, handle INSIDE; was est $48–72 allen-key — 2D Sheet 16 + 3D
    # reconciled). 2026-11-05: −$11/$20/$26 apron fold-down → pull-out (retires piano hinges/foam/lapping-board; adds CSK screws + 4 cam latches +
    # 2 straps + 3m EPDM). 2026-09-30: −$70 Fan-B PT sheet retired (band rotates + nests into the SYP sheets A–C offcut; PT→SYP). 2026-09-30: −$10
    # apron ply re-graded 12mm→18mm and nested into the SYP sheets A–C (no own sheet). 2026-08-30: +$95/123/150 fold-down light aprons (Sheet 16).
    # 2026-08-29: −$61 cam latch qty 4→2 (opening edge only). 2026-08-28: −$64/$74/$84 pull handle D-grab → McMaster 1871A65 ($6.43, same as drum
    # handle). +$47/$33/$19 cam latch Southco C2-33 → McMaster 1619A74 ($30.57 ea ×4). +$29 surround→frame blind rivets (2× 100-pack 97525A435;
    # hingepanel-bp surround round). 2026-07-27: Fan B ply → full ¾" PT 4×8 sheet $69.68 (+$40/+$20, also yields cooler base — plywood-base-12
    # retired). 2026-07-23: corner core plates 5052-H32 $293.16/sheet ×2. §6c = hinged-panel §8 panel-structure row
    "print-tools": (436, 436, 436), # 2026-12-02e: calibrated T2115C $24.25. 2026-12-02d: step tablet firmed $9.25–20 (Stouffer). 2026-12-02c: +$4 paper filters. 2026-12-02b: Q-13 firmed $58.50 (B&H). 2026-12-02: +$58/$68/$79 sensitizer-trial test targets (step tablet + Q-13). 2026-11-23: registry-backed tools (SKUs pending) + $50 consumables restock.
    "safety": (162, 162, 162), # 2026-11-23: registry-backed safety & PPE (SKUs pending).
    "shelf": (285, 294, 301), # 2026-12-28: transport latch 1619A74 → 4955N11 on a steel angle (−12/−10/−8). 2026-12-25: shared #6 screw pack spread wider (-1/-1/-1). 2026-12-22: spill-lip screws from the shared packs (+3/+3/+3). 2026-12-22: M6×16 18-8 hinge screws firm, 91287A136 $16.99/50 (+7/+4/+1). 2026-12-21: M8×16 cleat bolts firm, 91280A526 $17.39 (+10/+7/+4). 2026-12-21: flush backs on the pinhole wall — filter M6×50, P-04 #8 × 1in, shelf M6×16 + M8×16 own packs (est.), shared M6×20/M8×20/#8 × 1-1/4in packs re-spread (+12/+18/+24). 2026-12-21: chem-shelf ply edges sealed with the panel's G/flex surplus; spar-urethane edge-sealer line retired (-10/-10/-10). 2026-12-21: screws consolidation (-14/-14/-14). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-33/-33/-33). 2026-12-19: M6 hinge screws + M8 tee-nuts firm (+36/+34/+31). 2026-12-19: M8 front-corner eye bolts (+7/+3/−1). 2026-12-19: tee-nuts from the water packs (−2/−4/−5). 2026-12-19: inch → metric fasteners. (−12/−4/+4). 2026-12-11 reconcile (stragglers removed): TAP-01 trunk pipe merged into the water ½in pipe −5. 2026-12-11 pack audit (single-system packs costed whole): +31 (hinge screws 100-pack, M8 wall bolts 50-pack). 2026-11-09: +$1 — M8 hinge-cleat washer merged onto the film SS M8-flat pack 98689A673 (retired dup 91166A270). 2026-09-08: piano hinge
    # upsized 1582A457→14835A33 extra-clearance (3in open) so the ply tee-nut row gets 25mm edge distance — +$50 ($6→$56). 2026-09-08: hinge
    # screws 4→8 (both leaves drilled 4× — Sheet 6; +4 wall-leaf → tapped cleat) +$1/$2/$3. 2026-09-08: tapped backing plate — loose M8 nut
    # (nut-m8-plain ×4) dropped, plate taps M8 directly (−$1 high). 2026-09-08: cleat→backing M8 bolts 6→4 (1 per hinge bolt;
    # drawing/registry/schedule reconciled) −$1. 2026-09-07: hinge 6→4 bolts (fab-sheet feedback) — hinge screws ×8→×4, ply tee-nuts ×3→×2 4-pack
    # (−$3/$3/$4). 2026-09-07: ply-primary redesign — steel frame/stays/M5/gussets out, SS chain stays + tee-nut attach + bolt-on hinge + cam
    # latch in. 2026-07-27: piano hinge firm Würth LSN8-32-600 weld-on $23.56 (was $22.68–35.72). Earlier: Swaner UV-White work surface $73.28.
    "interior": (205, 235, 255), # 2026-12-11 reconcile (stragglers removed): vague light-sealing lot removed −157/−178. 2026-12-11: −$84/−$102/−$130 — the personnel-door parts (hinges, lockset, pull handle, weatherseal) removed: there is no personnel door (access is through the light-trap drum opening). 2026-07-27: door pull handle firm McMaster 3570N12 $39.10 (was $5–9 lot, +$34/+$30). Earlier: BEHR Jet Black paint firm.
    "optics": (250, 395, 542), # 2026-12-29: 10in shutter pipe, so a bigger adapter, frame, slide and felt (+64/+94/+129). 2026-12-29: external pinhole shutter designed (+79/+177/+271). 2026-12-22: wall-frame adapter plate firm, Metal Supermarkets A36 1/4 × 10 × 10in $71.76 (stock split from the fab line) (+72/+72/+72). 2026-09-23: retired the standard Ø600 pinhole/lens plate (superseded by the Ø80-carrier disc holder). §3 Optics is now the pinhole-WALL interface only (wall-frame adapter + dark slide); the pinhole element + retaining ring + mount bolts moved to front-board (fixes the pinhole double-count).
    "film": (4652, 5006, 5370), # 2026-12-29: guide screws firm (+12/+12/+12). 2026-12-24: ACM through-bolts (+18/+18/+18). 2026-12-27: film guide screws M4×20 on their own pack, rack stops packed out (+3/+5/+8). 2026-12-27: clevis screws M6×25, own pack (+6/+6/+6). 2026-12-26: M12 washer shares re-based (-2/-2/-2). 2026-12-25: new: 1/2in tapped plate behind the folded far door, estimate (+24/+24/+24). 2026-12-25: far-left bolts → M12×55 into a tapped plate, no nuts (-4/-4/-4). 2026-12-25: 8 near-left saddle bolts → M12×70 countersunk 91263A945, shares re-based (+2/+2/+2). 2026-12-25: shared nyloc pack (−1/−1/−1). 2026-12-23: X carriage bar → Online Metals #440 (−56/−56/−56). 2026-12-22: guide rollers → MRO Supply KSM SS6001-2RS $12.75 (−201/−201/−201). 2026-12-22: Metal Supermarkets → Online Metals (LA will-call pickup): cross-slide bar #4411 + gusset bar #4418 (−81/−81/−81). 2026-12-22: corner-gusset bar + carriage bars firm (Metal Supermarkets True Bar $142.29; McMaster 89415K391 $199.29 + 8992K837 $76.79) (+269/+214/+159). 2026-12-22: cross-slide carriages keep the stock bar section, no squaring (fab −$10–15 each) (−80/−100/−120). 2026-12-22: corner gussets from one 304 ¼ × 6in × 2 ft flat bar (est.) (−40/−44/−50). 2026-12-22: cross-slide 304 flat bar firm, 2 × 8 ft at $80.07 (−156/−255/−356). 2026-12-22: shared 18-8 M6 nyloc pack re-spread (+1/+1/+1). 2026-12-22: Sikaflex primer (McMaster 7442A31) under the wall-bolt beads (+11/+11/+11). 2026-12-21: Loctite 641/638 retaining compounds + 243 threadlocker firm (McMaster 91458A520/A433/A115) (+39/+26/+13). 2026-12-21: DOM sleeve stock allocations re-summed to the 16 ft bought (film 4 → 3 ft) (-13/-13/-13). 2026-12-21: dry-zone finish: one powder-coat batch (walkway, IBC frame, film saddles); everything else Clean Metal Primer + 7776502 flat black; 7769830 retired (+10/+20/+30). 2026-12-21: sourced — Sikaflex-1a 6937T93 sealant, DP8010 applicator 7467A41 + 7467A13 nozzles (+2/+1/0). 2026-12-21: screws consolidation (-56/-56/-56). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-42/-42/-42). 2026-12-20n: J5 flush nut 94674A609 firm (+6/0/−6). 2026-12-20m: J5 screw 92125A234 firm (+3/0/−3). 2026-12-20k: J5 gusset→frame M6 screws + flush nuts (est., +24/+33/+42). 2026-12-20i: guide shim 98089A344 + keeper rod 8576K22 firm (+3/−4/−10). 2026-12-20e: keepers ¾in 8497K273 → 1⅛in Delrin rod, SKU to source (−5/−3/+2). 2026-12-20d: skate roll couple → 2 guide rollers per skate (4648K202 ×10, 1272T43 pins, 9008K53 brackets + fab, 92125A216 screws, 641/638, shims), top rail lips (9008K76 ×4 more + fab), rack-stop bar 8975K596 (+661/+745/+829). 2026-12-20c: lip bar, J1 screw, carriage-plate bar firm (−4/−28/−51). 2026-12-20b: M3 lip screws firm (+4/+2/0). 2026-12-20: rail lips (¼in square 6061 bar + M3 flat-heads + fab, +107/+154/+200 incl. the J1 M8×20 split from the rail-seat M8×12 pack). 2026-12-19: brake seat angle 8993K151 firm (0/−5/−10). 2026-12-19: axle-spacer tube, M4 spindle rod, rack-stop bar firm (+5/−2/−9). 2026-12-19: wall-bolt sealant film-plane share, 24 of 113 bolts (+4/+5/+6). 2026-12-18: +5/+4/+4 — shared M12 pack re-spread (the right-walkway WF3 set no longer pays its own pack rates). 2026-12-16: M4 flat-heads split + firmed (M4×8 seat, M4×10 rack stop) +13/+12/+11. 2026-12-15: rack-back stops +40/+58/+75. 2026-12-15: corner fab lines (X/Z carriages, J1 spacer, lift-out brackets) +480/+705/+930; TR seat + cup + discs fab +8/+14/+20. 2026-12-14: magnet strip 4 ft. 2026-12-14: rail-stow bungees (3891T13 ×2). 2026-12-13: tapped web (no press-fit nut). 2026-12-13: near-end thumb screw replaces the draw latch. 2026-12-13: M3 locknut firm. 2026-12-13: lift-out SKUs firm. 2026-12-13: lift-out keeper clips + small fasteners. 2026-12-13: left-rail tool-free lift-out. 2026-12-13: set screws firm (92605A127). 2026-12-13: way end-stop set screws. 2026-12-13: 78 magnets (image 4134×1933). 2026-12-13: J1 spacer 8975K14. 2026-12-13: TR star-knob brake. 2026-12-13: rail brakes 9 → 3 clamps. 2026-12-13: Loctite 243. 2026-12-13: rail-brake seat angles + spindles. 2026-12-13: M6 nylocs → 18-8. 2026-12-13: rod-end hardware SKUs firm. 2026-12-12: rod-end corner joints (6960T25 + boots + tube clevises) replace the U-joints, spin bushings, collars + 17-4PH stubs. 2026-12-12: J1 spacer bar + spin bushing firm. 2026-12-12: SKUs firmed from the McMaster picks; J1 flat-heads into a 56mm spacer; gib + pad stock itemized. 2026-12-12: rail→seat M8 flat-heads replace thumb screws + hex bolts; ACM M4 + press-fit nuts. 2026-12-12: C2 locks (3 levers, 9 brakes), tapped axles + circlips, bolted 304 bridges, BR seat screws. 2026-12-12: muslin inset 20mm — 88 magnets + knobs +29. 2026-12-12: 17-4PH stubs + X/Z/twist lock thumb screws +95/+118/+141. 2026-12-12: hanger M5 flat-head pack +8/+10/+12. 2026-12-12: 4040N12 clamps → spin bearing (bushing + collar + hanger plate) −200/−178/−156. 2026-12-12: muslin cut to the frame — 84 magnets + knobs −44. 2026-12-11 shared packs (whole packs bought across systems, each system its share) + IBC mat → Home Depot: +19. 2026-12-11 pack audit (single-system packs costed whole): +33 (M4/M8 hardware, M12×75 5-packs). 2026-12-02: knobs firmed. 2026-12-02: muslin magnetic mount replaces the clamps + filler (McMaster 5819K127 + knobs + 1086N12). 2026-11-22d: crush-sleeve tube firmed. 2026-11-22c: M12×75 firmed (91280A010 $2.28 ea).2026-11-22: +$30/$47/$65 — film wall-bolt crush sleeves + 8× M12×75 flange bolts. 2026-11-21: −$213 — blackout poly + Gorilla tape also removed (no use); −$113 — film-plane EPDM edge strip + Duvetyne curtains removed (no light path to seal). 2026-11-09: −$8 — M8×25 fastener standardization: SS SKU 92314A711 pack 25→50 (per-each halves, −$7) + the ×8 right-rail fixing merged onto
    # it (retired dup steel 91310A535, −$1). 2026-09-07: +$4 — wall-sandwich bolts ×65→×70 (single zinc wall length). 2026-09-06: −$1 — M8 J1/J2
    # bolt firmed M8×20→M8×25 (92314A711, cheaper pack). 2026-09-06: +$2 — M8 J1/J2 → through-bolt + nut (32 M8 nuts added). 2026-09-06: +$11 — M4
    # nut/M8 bolt/M8 flat washer SKUs firmed (up from est). 2026-09-06: +$40 — corner mechanism fasteners itemized (M4 cam-clamp ×24 + M8 J1/J2
    # ×32 + ACM→frame TEK ×30; several SKUs est pending). 2026-09-05: +$32 — skate axle-saddle retention itemized (16× 8992K797 saddles + 32×
    # M6×20 91287A137 + 32× M6 nyloc; retires the M5 onto the shared M6 family). 2026-09-05: −$76 to −$135 — corner L-plate re-spec'd from a
    # formed ¼ 6×8 plate ($58.90 ea firm ×4=$236) to stock 4×4×¼ 304 angle cut to length ($25–40/pc, re-quote); cheaper, no press-brake.
    # 2026-08-20: −$161 — film-plane wall-seat saddles reconciled 6→4 (far-LEFT ends land on the pivot post; back-plate lengthened for the gusset;
    # +2 far-left flange brackets w/ 8 M12). 2026-08-13: −1 — the M8 wall-fixing (bolt-m8-fixing) moved to the firm 304 A2 SKU 91310A535
    # $13.91/50, below the retired zinc placeholder. 2026-08-13: Belden SSNBUJ750x3/8KB needle-bearing keyed+booted U-joint (Grainger 41D816
    # $252.13 ea) replaces the plain UJ-SS750x375 + separate 806VF1 boot -> +~$403. # 2026-08-10 (corner blueprint): +$135 — cross-slide bars
    # grown ~250→~345/365mm to hold ±40°/±28° (2× 8ft 304 bar, was 1×). 2026-08-01: corner L-plates firm Metal Supermarkets $58.90 ea ×4 = $236
    # (was $152-208 est). 2026-07-31: Ruland->Belden U-joint -$653 # 2026-07-27: blackout poly → Film-Gard 10ft 4-mil $40.12 (was 6-mil $66–70,
    # −$26/−$30); Gorilla tape firm $9.94 ×6; saddle M8 thumbscrews ×12 McMaster $11.80. (2026-07-22: clamp → off-the-shelf nylon spring clamps +
    # HDPE filler.)
    "front-board": (FRONT_BOARD_MID, FRONT_BOARD_MID, FRONT_BOARD_HIGH), # pinhole disc holder BOM — reconciles to parts.system_total('front-board'); standalone module (not a numbered SECTION), so not in _SECTION_SYSTEMS.
    "ventilation": (1175, 1240, 1305), # 2026-12-26: fans 12HB → 12HHB, $92.85 each (-48/-48/-48). 2026-12-25: the two fan wall plates get a parts line (+30/+40/+50). 2026-12-21: cooler baffle box wall fixing — flanges, welded wall bars, Ø8in stub, 4× M8 from the shared packs (+7/+12/+17). 2026-12-21: consolidation screws + spacers firm (+3/+1/-2). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (+14/+16/+19). 2026-12-11 reconcile (stragglers removed): DC cooler power cable removed −20 (cooler is AC). 2026-12-09: +10/+15/+20 — Fan-B louver adapter plate. 2026-12-09: +158/+148/+138 — louvers → McMaster 5708N17 ×2 ($94.07 ea). 2026-12-08: −$5/+$5/+$15 — cooler inlet → fabricated two-turn baffle box (ATTO8 + Ø200 stub out). 2026-12-08: +$10/$15/$20 — gasketed push-in coupling for the cooler flex. 2026-12-08: +$4/$14/$24 — cooler inlet → ATTO8 take-off on the inside face + flush exterior cover plate (stub + cap gone). 2026-12-04b: +$30/$40/$50 — fan adapter plates ×2 (fan retention, Sheets 2/3). 2026-12-04: +$10 — louver grilles 6in → 8in ($15–25 ea). 2026-11-30: +$184 — fans → Orion OD172SAP-12HB ×2 at $116.88 (was a $25 Amazon listing with a wrong ASIN and no datasheet). 2026-11-18b: +$5 — Fan-A grille frame widened to 320×5mm (M4 taps + outboard TEK). 2026-11-18: +$15/$22/$30 — Fan-A grille mounting plate (3mm Al over the corrugation + TEK + sealant; a flat grille can't seat on corrugations). 2026-11-17: +$20/$30/$40 — weatherproof louver grilles ×2 (fan-louver-grille; §4.2/§4.3/§4.4, absent from the registry). 2026-07-27: canopy 1" EMT firm ($206 — conduit $21.86×6, couplings $1.45×8, flange 4-pack $16.29, Halex 94510 elbows $11.85×4); evap cooler MC18MT $109; duct collar+clamp $16.23.
    "power": (4979, 5279, 5578), # 2026-12-30: 2 ft less black 6 AWG cable (-5/-5/-6). 2026-12-28: two M5 × 40 weld studs for the cable riser (+8/+12/+16). 2026-12-28: the inverter's ground wire, from the solar charger's length (+3/+2/+1). 2026-12-27: five hoods over the panel's lights: one 5052 sheet and a roll of VHB tape (+31/+35/+38). 2026-12-26: the solar charger's terminal cover and ground wire, its feet on #14 screws (+32/+46/+60). 2026-12-26: a converter, a second fuse and a switch per fan (decision 106): 2× ORI121210110, 2× fuse holder, 2× 8002K71, third #14 screw pack (+177/+178/+178). 2026-12-26: battery-side fuses and new E-stops (decision 99): 2× 8382K265, 5045 fuse block, 6 AWG cable + lugs, 14/2 cable, terminals (+100/+110/+119). 2026-12-26: both 120V lines wired as fixed cable in boxes (decision 100): 2 real 5-15P inlets, second outlet + cover, 4 boxes + connectors, UF-B cable, inverter cord, GFCI cord, extension cord (+226/+286/+346). 2026-12-26: two 12 AWG spools fewer (-27/-27/-27). 2026-12-26: third 25-pack of cable clips, P-01 and P-02 each on their own cable (+9/+13/+18). 2026-12-26: two solar busbars, 25 ft of solar wire for the power panel's inside, sealing washers (+47/+56/+65). 2026-12-26: 20mm busbar spacers, longer busbar screws and #10 switch screws in, copper link bar out (+13/+22/+32). 2026-12-25: second Husky strap pack for the battery straps, inverter + MPPT foot screws and washers from the shared packs (+13/+13/+12). 2026-12-25: backboard fixings: 8 weld studs and nuts, 24 more #14 screws from the shared packs (+4/+4/+5). 2026-12-25: power-panel hood rods, cap nuts and sealing washers (+21/+26/+31). 2026-12-22: CD-stud nuts + washers sourced (+1/−5/−11). 2026-12-22: switch-loop jumper cut from the 18/4 roll, 18/2 roll dropped (−13/−13/−13). 2026-12-22: registry split to one orderable item per row — 18/2 switch-loop jumper roll now its own line (+$13), solar stowage at listing prices (+12/+10/+7). 2026-12-21: busbar/relay M5 washers + nylocs from the spray 18-8 packs, zinc packs retired (-1/-5/-9). 2026-12-21: EP fixings (-2/0/+3). 2026-12-21: ceiling trunk on the top side rail + clips on CD studs (+93/+140/+185). 2026-12-21: screws consolidation (+7/+7/+7). 2026-12-20s: fastener consolidation — 94 → 71 SKUs, 134 → 110 packs (-15/-15/-15). 2026-12-20: white LED tray-center run back to the corridor — led-channel 7 → 6 (−27); M6 panel washers → 18-8 93475A250 (+1). 2026-12-18: bonding TEK whole pack +13/+13/+14. 2026-12-11: PV run → 2× Renogy 40 ft cables + MC4 connectors + crimp tool +85/+116/+148. 2026-12-11 reconcile (stragglers removed): Powerpole kit + 10 DT kits removed, +1 pump bus −56. 2026-12-11 shared packs (whole packs bought across systems, each system its share) + IBC mat → Home Depot: +5/+5/+4. 2026-12-11: +26 low — solar stowage kit firmed (foam 02-236-0500 ×2, MaxxHaul 50011 chocks, Husky FH0898T cam straps). 2026-12-11 pack audit: +5/+5/+6 split-loom rolls. 2026-12-11: −5 master pump switch → Blue Sea 6010 (toggle + box dropped). 2026-12-10: −7 shore-charger fuse into 5026 slot 10 (holder dropped). 2026-12-10: +24/+23/+23 8 AWG inverter ring terminals (7113K444/K443/K442) replace 7113K462 + 7113K208. 2026-12-10: +24/+25/+25 8 AWG inverter feed wire (6948K89). 2026-12-10: +8 8 AWG inverter ferrules (7950K143). 2026-12-10: −7/−7/−7 contactor→MRBF copper link bar 8964K5 ($7.44), 2 fewer 2/0 lugs. 2026-12-10: +178 2/0 bulk cable (6948K76) + 2/0 lugs (6926K325 ×2, 6926K56 ×6). 2026-12-10: +7 5026 #10 stud lugs (6926K309 + 6926K306). 2026-12-10: +21 5005 stud-end lugs (7113K208 + 2× 6926K307). 2026-12-10: +16 3/8in 10 AWG ring terminals. 2026-12-10: +15/+14/+14 1/4in 10 AWG ring terminals. 2026-12-10: +13/+14/+14 #8 ring terminals. 2026-12-10: +90/+86/+82 DC busbars + lugs. 2026-12-10: −94/−92/−90 bonding kit → made-up 4 AWG cable. 2026-12-09: +12 bonding kit + busbar lug. 2026-12-09: +73/+64/+55 relays + sockets + 2 switches in 6515N11 boxes. 2026-12-09: −201/−185/−169 relay-switched lighting (6969N11 + 2 relays replace 2× CPM-1). 2026-12-09: +77/+78/+79 EP wall riser trunk + saddles. 2026-12-09: +38 battery (Renogy Mini RBT12100LFP-H-US $356.99). 2026-12-09: +64 E-stops (2× 6741K41 $47.93), +13 battery (RBT12100LFP-TM-BT-US $318.99). 2026-12-08: +15 master pump switch enclosure (6515N11). 2026-12-08: +23 master pump switch firm (8002K77 $36.35). 2026-12-08: +18 drain-pump switch glands (7310K53 4× $4.42). 2026-12-08: +36 drain-pump switch enclosures (3831N13 2× $18.15). 2026-12-08: drain-pump switches firm (McMaster 8002K71 2× $18.01; box pending) +16/+6/−4. 2026-12-08: +$45/+$63/+$80 — solar stowage kit. 2026-12-08: +$126/+$181/+$237 — RSP200DC panels, 50in tilt kits + bases, 15A string fuses. 2026-12-08: +$10/+$15/+$20 — external power panel → recessed pan + hood. 2026-11-24: −$17 — IP65 enclosure → Gratury 290×190×140 stainless ($24.99). 2026-11-23c: +$40 — inverter DC protection hardware. 2026-11-23b: +$15 — wet-zone connectors (Waytek Amphenol AT). 2026-11-23: +$58/$57/$57 — MRBF, pump busbar 2312 and shore charger moved to Powerwerx. 2026-11-20: +$20/$30/$40 drain-pump switches S-05/S-03. 2026-11-17: +$40 inverter DC protection (40A ANL fuse + holder + dedicated DC
    # disconnect) backfilled — was in electrical-report §8 but missing from parts.py (required by safety-report §7.6 rule 4). 2026-11-16b: −$32
    # AWG rationalization (single 12 AWG distribution gauge). 2026-11-16: +$5 Circuit-C split (B′) — master pump switch → 2-pole DPST
    # ($7.99→$12.99). 2026-10-07: +$20/$36 conduit-support-clips (45 electrical P-clips/saddles). # 2026-10-07: +$27 led-channel 6→7 (Circuit-G
    # 4th run, tray-center; strip stays 2 reels, rewire 12AWG/15A cost-neutral). 2026-09-30: −$68 EP backboard now nests on the chem-shelf
    # UV-white sheet (no own sheet). 2026-07-31: mppt-charge-fuse itemized (Powerwerx 5005 block + ANL60), dielectric-grease $8.99, powerpole
    # housings $0.55. 2026-07-28: external power panel FINAL — fabricated flanged wall-penetration box + flashing (weatherproof components exposed
    # on the face, wired from inside), disconnect relocated to the EP. McMaster IP enclosure + wall gland retired (−$229/−$182). §5a authoritative
    # subtotal
}


def check() -> list[str]:
    errs = []
    if _r(muslin_cost(), 1) != EXPECTED["muslin"]:
        errs.append(f"muslin {_r(muslin_cost(),1)} != {EXPECTED['muslin']}")
    for t in TIERS:
        c, e = tier_costs(t), EXPECTED[t.key]
        if _r(c["chem_subtotal"], 1) != e["chem"]:
            errs.append(f"{t.key} chem {_r(c['chem_subtotal'],1)} != {e['chem']}")
        if _r(c["section_total"], 10) != e["total"]:
            errs.append(f"{t.key} total {_r(c['section_total'],10)} != {e['total']}")
        if _r(c["per_print"], 1) != e["per_print"]:
            errs.append(f"{t.key} per-print {_r(c['per_print'],1)} != {e['per_print']}")
    if total(WALKWAY) != EXPECTED["walkway"]:
        errs.append(f"walkway {total(WALKWAY)} != {EXPECTED['walkway']}")
    if total(WATER) != EXPECTED["water"]:
        errs.append(f"water {total(WATER)} != {EXPECTED['water']}")
    for key, items in (("container", CONTAINER), ("lightlock", LIGHTLOCK), ("swingpivot", SWINGPIVOT),
                       ("panel", PANEL), ("shelf", SHELF), ("interior", INTERIOR), ("optics", OPTICS), ("film", FILM),
                       ("ventilation", VENTILATION), ("power", POWER),
                       ("print-tools", TOOLS_ITEMS), ("safety", SAFETY_ITEMS)):
        if total(items) != EXPECTED[key]:
            errs.append(f"{key} {total(items)} != {EXPECTED[key]}")
    # §5a is a hardcoded Section that grand_total() sums (NOT the POWER line items); it must mirror
    # the power subtotal, else power edits silently miss the grand total. total(POWER)==EXPECTED["power"]
    # is checked above, so pin §5a to it here to close the loop.
    s5a = _sec("5a")
    if (s5a.low, s5a.mid, s5a.high) != EXPECTED["power"]:
        errs.append(f"§5a Section {(s5a.low, s5a.mid, s5a.high)} != EXPECTED['power'] {EXPECTED['power']} "
                    f"(keep the Section('5a') literal in sync with the power subtotal)")
    if grand_total() != EXPECTED["grand_total"]:
        errs.append(f"grand total {grand_total()} != {EXPECTED['grand_total']}")
    return errs


def money_values(floor: int = 100) -> set[int]:
    """Every dollar figure the cost model owns, for lint's 'hand-typed money' check: section and
    grand totals, the tier run costs, and every generated inline figure. Values below `floor` are
    dropped — small amounts recur by coincidence and would only add noise."""
    vals: set[int] = set()
    for sec in SECTIONS:
        vals |= {sec.low, sec.mid, sec.high}
    vals |= set(grand_total())
    for t in TIERS:
        c = tier_costs(t)
        vals |= {_r(c["section_total"], 10), _r(c["section_total"], 1)}
    for _key, (_file, fn) in _inline_blocks().items():
        for m in re.findall(r"\$(\d[\d,]*)", fn()):
            vals.add(int(m.replace(",", "")))
    return {v for v in vals if v >= floor}


def main(argv: list[str]) -> int:
    if "--money-values" in argv:
        print("\n".join(str(v) for v in sorted(money_values())))
        return 0
    if "--inject" in argv:
        for rel, key, st in inject(write=True):
            print(f" [{st:>7}] {rel} costing:{key}")
        return 0
    if "--check-blocks" in argv:
        probs = check_blocks()
        if probs:
            print("✗ doc blocks out of sync with costing.py (run: costing.py --inject):")
            for p in probs:
                print(" -", p)
            return 1
        print("✓ all costing blocks match the docs")
        return 0
    if "--check-registry" in argv:
        probs = check_registry()
        if probs:
            print("✗ section totals diverge from the parts registry (the source of record):")
            for p in probs:
                print(" -", p)
            return 1
        print("✓ every registry-backed section reconciles with parts.system_total")
        return 0
    errs = check()
    if "--check" in argv:
        if errs:
            print("✗ costing self-check FAILED:")
            for e in errs:
                print(" -", e)
            return 1
        print("✓ costing self-check passed")
        return 0
    print("# Printmaking — cyanotype §7.1 (generated by costing.py)\n")
    print(emit_cost_breakdown_7_1())
    print("\n# §6a Perimeter walkway — line items (generated by costing.py)\n")
    print(emit_section_table(WALKWAY, "Perimeter walkway total"))
    print("\n# Executive Cost Summary — whole build (generated by costing.py)\n")
    print(emit_scenario_table())
    print("\nSelf-check:", "✓ passed" if not errs else "✗ FAILED -> " + "; ".join(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
