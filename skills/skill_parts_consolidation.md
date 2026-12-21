<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
---
name: parts-consolidation
description: How to run a parts-family consolidation pass (fasteners first, then other families) — collapse one-off SKUs onto shared ones under the owner's substitution rules, estimate the material and pack-utilization savings, get sign-off, then cascade the approved changes through constants, 2D, 3D, parts and costing
metadata:
  type: reference
---

## Purpose

Every subsystem was designed on its own, so the parts list drifts toward one SKU per joint: M6×16, M6×20 and
M6×25 of three head styles in two materials, each bought as its own pack and mostly unused. That costs money
(partial packs), inventory space, and build time (the wrong screw in the wrong hole). A consolidation pass
collapses those onto a short list of shared SKUs without changing what the design does.

Run it per family — **bolts, screws, nuts and washers first**; then rivets and pins; stock bar, angle and tube;
seals and adhesives — never all at once. It is two phases with a hard gate between them:

1. **Analysis → savings estimate → owner sign-off.** No design file changes.
2. **Cascade** of the approved list only.

---

## Substitution rules (owner, 2026-12-20)

1. **Honor the design.** A hole may change size if the nominal edge distance still holds: ≥1.5·D for structural
   bolts, ≥2·D for small holes in thin plate (check the constants' asserts).
2. **Up one size is always acceptable** (M5 → M6), but check the hole, the edge distance, the head and
   countersink fit, and the **mating thread**: a tapped hole, nut, rivnut, tee-nut or press-fit nut may have
   to change too.
3. **Down a size only if the design isn't compromised.** Show the check: the joint's SF where the project has
   one, edge distance, thread engagement.
4. **Longer is fine** (65 → 70mm). If the extra length bottoms in a blind hole, pokes into something or
   protrudes, pack it out with a thick or oversized washer from the owner's list instead of keeping a
   separate length.
5. **Material.** Stainless only for the **spray bar** and the **film-plane mechanism**; everything else
   zinc-plated steel. Parts immersed in or splashed by process chemistry outside those two systems (e.g. the
   tray seam bolts) are flagged for the owner, not decided.
6. **Share before you add.** If the exact spec is already bought in stainless for spray/film, another system
   that wants it in zinc re-uses the stainless pack rather than adding a zinc SKU.

Standing project rules still apply: metric machine fasteners; wood screws, purchased-part studs and
thread-forming screws into steel stay inch; whole packs are costed, and a shared pack is split across its
systems.

---

## Phase 1 — analysis (no design changes)

1. **Inventory.** Pull every bolt, screw, nut and washer from `src/generators/parts.py`; grep all `type`s, not
   just `fasteners-hardware`. One SKU is often several lines (one per system). For each SKU record: thread,
   head/drive, length, material, pack size, packs bought, low/high $, used quantity, systems, and the joint(s)
   it serves.
2. **Group by family** (thread × head style), then propose merges: lengths up to a common length, near sizes
   up one size, head styles onto one style where the joint allows, washers and nuts onto one per size.
3. **Check each merge against the design.** Use the joint's stack in `tbs_constants.py`, the part spec, and the
   2D fastener notes:
   - grip and thread engagement;
   - bottoming in a blind tap, and tip clearance;
   - edge distance and countersink fit;
   - the mating thread;
   - the safety factor, where the project computes one.

   Name any washer pack-out, hole change or mating-part change.
4. **Apply the material rules** (5, 6) separately from the size merges, and list the flagged exceptions.
5. **Estimate savings**, with the confidence of each figure (firm registry price vs estimate), as:
   - SKUs before → after;
   - packs before → after;
   - low/high $ before → after.

   Split the $ into eliminated SKUs, pack utilization and SS → zinc, per family and per system.
6. **Blast radius.** List the constants, sheets, 3D builders and parts lines each approved change would touch.

Deliver a decision-ready report (headline table first) and stop for sign-off.

## Phase 2 — cascade (approved list only)

For each approved merge, in one pass:
- **Constants:** lengths, hole Ø and asserts.
- **3D builders** (bolt lengths, washers); run `check_interference.py --bolts` / `--offline`.
- **Every 2D sheet** that calls the fastener out: fastener schedules, notes, section stacks.
- **Parts:** retire the merged lines, re-point specs to the shared SKU and recount the "N used".
- **Costing:** reconcile both ways (`parts.py --check`, `costing.py --check-registry`, the costing
  self-check), then `--inject`.
- **Reports and manual:** any torque, washer or step that names the old part.

Then `lint.py` (the literal-geometry and inch-first ratchets only fall), `manifest.py --check`, and re-send the
stale models with `resend_models.py`. Record the before/after SKU, pack and $ figures in the commit message and
under RELEASE `[Unreleased]`.
