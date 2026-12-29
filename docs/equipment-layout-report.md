<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Equipment Layout — Shadow-Free End-Zone Design

## 1. Design Principle — Shadow-Free End Zones

The optical cone from the pinhole narrows toward the pinhole wall and widens toward the
film plane. Any equipment standing inside the cone casts a shadow on the film plane — an
unexposed void in the image. The layout follows one governing rule: **keep the cone clear,
and put everything else outside of the cone.**

Holding the active film plane to a <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm -->mm
span inside the <!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm -->mm
container width opens two **provably shadow-free end zones**, one at each end of the container, where
equipment sits at any depth without entering the cone. The pinhole wall face is shadow-free
too — the cone collapses to a point there. Those three surfaces, plus the floor beneath the
cone, carry all the equipment; the optical zone itself holds only the film-plane rails.

### Zone Definitions

| Zone | X range | Shadow-free? | What it holds — and why |
|------|---------|--------------|--------------------------|
| **Left end zone** | 0–<!-- BEGIN fact:film_plane_left_x_mm -->260<!-- END fact:film_plane_left_x_mm -->mm | Yes, at all depths | Hinged panel + revolving-drum light lock — the door-end entry, kept clear for egress |
| **Pinhole wall face** | Y=0 surface | Yes (cone collapses to a point) | Electrical panel, battery, inverter, chemistry prep shelf, cable + pipe runs — the service wall, shortest runs |
| **Optical zone** | <!-- BEGIN fact:film_plane_left_x_mm -->260<!-- END fact:film_plane_left_x_mm -->–<!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->mm | No | Film plane + its two depth rails; floor-level tray and walkway only, below the cone |
| **Right end zone** | <!-- BEGIN fact:film_plane_right_x_mm -->4,649<!-- END fact:film_plane_right_x_mm -->–<!-- BEGIN fact:container_interior_length_mm -->5,893<!-- END fact:container_interior_length_mm -->mm | Yes, at all depths | 2×2 IBC stack + plumbing corridor + pump/filter panel — the tall, heavy water plant, clear of the cone |

---

## 2. Zone-by-Zone Layout

The floor plan is the layout of record — it carries every position, the optical cone, and
the zone boundaries to scale. This section gives only *what* goes in each zone and *why*;
read the positions off the drawing.

**Floor plan**

![TBS-001 Container Floor Plan — End-Zone Layout](assets/container-floorplan.png)

### 2.1 Left End Zone — the door-end entry

The cargo-door end holds the hinged light-trap panel and, in its center, the revolving drum
that provides the camera's light-tight entry and exit. For transport the panel + drum swing ~<!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->° inboard about the shared
film-plane pivot post, clearing the cargo door plane. The panel construction, swing pivot, seals,
the emergency-egress assessment and the drum light lock (§3) are in the
[Hinged Panel Report](hinged-panel-report.md).

### 2.2 Pinhole Wall Face — the service wall

The pinhole wall carries the services: the electrical panel and battery bank, the cooler inverter, the full-length cable trunking, and the Blue
supply pipe running to the spray-bar feed. Mounting them on this wall keeps every cable and
pipe run short and out of the optical zone. The evaporative cooler sits on the ground
outside, ducted through a wall stub. The fold-down chemistry prep shelf mounts here too; deployed,
it stays outside the narrow end of the cone ([Chemistry Prep Shelves §2.1](chemistry-prep-shelves.md)). Circuit and wiring detail is in the
[Electrical Report](electrical-report.md); the supply pipe in the
[Plumbing Report](plumbing-report.md).

### 2.3 Optical Zone — the cone's footprint

This is the span the optical cone fills, so nothing may rise into it. It holds the film
plane, carried on a depth rail at each edge, and, under the cone, only floor-level items
that stay below its lower boundary: the processing tray and the perimeter walkway. Tray
and walkway detail are in the [Processing Tray Report](processing-tray-and-spray-bar.md)
and the [Walkway Report](walkway-report.md).

### 2.4 Right End Zone — the water plant

Shadow-free at all depths, the right end zone takes the tall, heavy water plant: the four
IBC totes, the plumbing corridor, and the pump/filter panel. The zone is one tote wide, so
the totes stand against the end wall in two columns across the container's depth, two tiers
high. The columns are separated by a
<!-- BEGIN fact:corridor_width_mm -->270<!-- END fact:corridor_width_mm -->mm plumbing
corridor, which carries the Corridor Plumbing Panel (pumps + filters) on the IBC frame's
back uprights. The restraint frame, tote roles, stacking, and water balance are in the
[IBC Stacking Report](ibc-stacking-report.md) and the
[Water System Report](water-system-report.md); the pumps and filters in the
[Plumbing Report](plumbing-report.md).

---

## 3. Line-of-Sight Verification

**Optical line-of-sight**

![TBS-001 Optical Line-of-Sight Clearance](assets/line-of-sight.png)

No equipment stands in the optical cone. In the side elevation the electrical panel, chemistry prep shelf and
battery bank overlap the cone only because they are seen through it: they stand 200mm or more to the side of the
axis, where the plan shows them clear. The shadow-free claim is geometry-limited — an exact cone fit at the
film-plane edges.

A film rolled forward takes light from a wider angle, out to the limit of what the pinhole holder passes (the purple
line on the plan). No equipment shades a lit part of the picture at any film position traced, except the
recycled-water pipe below the pinhole, which takes 0.1% of the picture with the film fully forward. What the holder
itself lights at each film position is in the [Pinhole Disc Holder Report §4](pinhole-disc-holder-report.md#image-coverage).

---

## 4. Source References

1. [ISO 668:2020](https://www.iso.org/standard/76912.html) — Series 1 freight containers: Classification, dimensions and ratings.
2. [Schütz Ecobulk MX 1000L](https://www.schuetz-packaging.net/schuetz-usa/en/ibcs/ecobulk/ecobulk-mx/) — 1,000L caged composite IBC tote specifications and cage dimensions (~65 kg tare).
3. [Hinged Panel Report §3](hinged-panel-report.md) — revolving drum light lock: specification and panel integration.
4. [Hinged Panel Report](hinged-panel-report.md) — Stepped panel construction, swing pivot, and emergency-egress assessment.
5. [Water System Report](water-system-report.md) — tote roles and water balance.
6. [Walkway System Report](walkway-report.md) — Perimeter walkway dimensions and cantilever bracket design.
7. [Plumbing Report](plumbing-report.md) — Pumps, filters, and the Corridor Plumbing Panel.
8. [Chemistry Prep Shelves](chemistry-prep-shelves.md) — Shelf position and cone clearance.
