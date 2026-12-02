<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Revolving Light Trap — Selection & Specification

## 1. Purpose

Operators enter and leave the darkened container through a revolving light trap built into the
cargo-door panel, so they can come and go during coating or an exposure without admitting daylight.
This report sets the requirements for that light trap and compares a commercial revolving darkroom door
with a custom build. The custom build is selected; its specification, light-path verification and
fabrication blueprints are in the [Hinged Panel Report §3](hinged-panel-report.md), which is the source
of record for the panel and the light lock.

---

## 2. Requirements

| Requirement | Value |
|-------------|-------|
| Clear passage diameter | ≥ 700mm (minimum comfortable single-person access) |
| Clear passage height | ≥ 1,900mm (full headroom) |
| Light exclusion | 100% — no straight-line optical path from exterior to interior |
| Durability | Repeated field deployment, transport vibration, outdoor exposure |
| Operability | Single operator, no tools required to enter/exit |
| Mounting | Flush-mounted into 120mm center zone of stepped panel — no permanent wall surround |
| Weatherproofing | Drum top and bottom sealed against rain ingress during setup |

---

## 3. Options Evaluated

### 3.1 Commercial Revolving Darkroom Door

| Parameter | Value |
|-----------|-------|
| Product | [Regal Arkay revolving darkroom door](https://www.adorama.com/dkd2w28.html), two-way: ABS drum with steel reinforcement and a solid floor |
| Sizes | For 28in (711mm) and 36in (914mm) wall openings; the 36in, 48in three-way and 54in models are listed as no longer available ([Adorama](https://www.adorama.com/dkd2w36.html)) |
| Mounting | Into a framed opening in a fixed interior wall |
| Shipping weight | 203 lb (92 kg) crated, 28in model |

**Assessment — not selected.** It is a darkroom fitting for a permanent interior wall:

- **Mounting.** It sits in a framed opening in a fixed wall. The TBS-001 light lock rides on a panel that swings ~56° for transport, so the drum needs its own bearings and cage; the custom design carries both.
- **Weather.** It is an interior product with no stated splash or rain protection.
- **Fit.** Its drum and floor are sized to its own frame, not to the 120mm center zone of the stepped panel.
- **Supply.** Most sizes are no longer listed.

### 3.2 Custom Fabrication — Selected

A custom housing and drum are built to the panel: the clear bore, the panel interface, the bearings, the
seals and the drum height are all set by the design ([Hinged Panel Report §3](hinged-panel-report.md)). The skin is HDPE: a 5mm (3/16in) UV-stabilized
fixed housing and a 1/8in revolving drum. Plastic suits this skin for three reasons:

1. **Weight.** The plastic skin keeps the housing and drum to ~60 kg ([Hinged Panel Report §2.4](hinged-panel-report.md),
   groups B and C); the steel shafts, bearings and handle set the floor. The whole assembly swings ~56° about
   the pivot post for transport, so a light shell keeps the cantilever moment on the post small.
2. **No galvanic couple.** Plastic against steel needs only nylon washers at the shaft, and has no
   outdoor-corrosion risk at the frame and bearing interfaces.
3. **Cost and fabrication.** HDPE sheet is inexpensive, and hot-air or extrusion welding a Ø800mm cylinder
   is simpler work than metal seam welding.

The cylinder, stiffened along its openings, stands without a surrounding wall frame and hangs from the
cage's mount plates ([Hinged Panel Report §3.2](hinged-panel-report.md)). UV-stabilized HDPE needs no primer. Its thermal expansion is taken up by the
<!-- BEGIN fact:lt_run_gap_mm -->16<!-- END fact:lt_run_gap_mm -->mm running gap between drum and housing. Black-pigmented sheet with flat-black
touch-in at the welds does not reflect visible light.

Estimated cost <!-- BEGIN costing:hp-housing-low -->$3,384<!-- END costing:hp-housing-low -->–<!-- BEGIN costing:hp-housing-high -->$4,220<!-- END costing:hp-housing-high --> from a local plastics shop, 2–3 weeks.

---

## 4. Comparison Summary

| | Regal Arkay two-way | **Custom (selected)** |
|---|---|---|
| Clear opening | For 28in or 36in wall openings | **Ø<!-- BEGIN fact:lt_drum_bore_mm -->752<!-- END fact:lt_drum_bore_mm -->mm bore / ~<!-- BEGIN fact:lt_passage_mm -->483<!-- END fact:lt_passage_mm -->mm passage** |
| Mounting | Framed opening in a fixed wall | **Hangs from the panel's cage, swings with the panel** |
| Weather | Interior product | **Foam end seals + silicone bead** |
| Transport | Static installation | **Sealed bearings, drum pinned for the move** |
| Supply | Most sizes no longer listed | **Local plastics shop, 2–3 weeks** |
| Cost (USD) | Not listed | **<!-- BEGIN costing:hp-housing-low -->$3,384<!-- END costing:hp-housing-low -->–<!-- BEGIN costing:hp-housing-high -->$4,220<!-- END costing:hp-housing-high -->** |

Custom fabrication is the only option that fits the swinging panel and survives transport.

---

## 5. Source References

1. [Regal Arkay revolving darkroom door, two-way, 28in (Adorama)](https://www.adorama.com/dkd2w28.html) and [36in](https://www.adorama.com/dkd2w36.html) — the commercial option in §3.1.
2. [Hinged Panel Report](hinged-panel-report.md) — the light-lock specification, light path, weights and fabrication blueprints (§2.4, §3), and the swing mechanism (§4–5).
