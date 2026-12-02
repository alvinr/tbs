<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Right Walkway — Cantilever Support Study

**Status:** adopted. The right walkway is cantilevered off the IBC frame, with its corners on the
container walls. The as-built frame is in [Walkway Report §4](walkway-report.md); this record gives the
reason for a cantilever over a ceiling-hung walkway, and the load check behind it.

## 1. Why

A ceiling-hung walkway hangs the deck from the roof on vertical rod pairs. Those rods would stand inside
the film plane's footprint and in the volume it sweeps at full tilt (<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°) and swing
(<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°), and in the optical band, where they would cast shadows
([Film Plane Mechanism Report](film-plane-mechanism-report.md)).

The deck itself is not the problem: it sits below the film plane's bottom rail. Only the rods intrude.
Removing them clears the conflict with no loss of film size and the same swing range on both sides.

## 2. The Clearance That Makes a Cantilever Possible

The supports need room under the grate and beside the tray. Both exist: the spray-bar beam rides low on
the sloped tray floor, leaving a band under the grate for a 1in-deep frame (11.6mm over the beam at the
worst point; [Walkway Routing Sections §H-H](walkway-routing-sections.md)), and the deck sits below the
film plane's bottom rail ([Walkway Report §4.1](walkway-report.md)).

## 3. The Design — IBC Frame and Side Walls

The IBC stacking frame has uprights only at the corridor, nothing at the near and far walls, so the
support is split ([Walkway Report §4](walkway-report.md)):

- **Two center cantilever arms** off the IBC corridor uprights pick the walkway frame up at mid-span.
- **Corner supports** on the near and far container walls carry its ends: wall cleats on the left and
  the combined corner plates (shared with the bottom-right film rail) on the right.
- **No ceiling rods, nothing in the tray, nothing in the optical band above the deck.**

3D study model: `src/models/generate_right_cantilever_study.py`.

## 4. Load Check

From the IBC-frame load check (`src/generators/ibc_frame_load.py`, `arm_notch_check`):

| Quantity | Value | Notes |
|---|---|---|
| Arm load, worst case | ~1.2 kN | deck share + one person, at the arm tip |
| Arm length | 344mm | IBC upright to the arm tip |
| Root moment | ~0.42 kN·m | |
| Arm at the root (solid 2 × 1in bar, Z ≈ 5.5 cm³) | ~77 MPa | vs 250 MPa yield → **SF ≈ 3.3** |
| Arm at the post-end half-lap (keeps 16mm of depth) | 267 N·m | **SF ≈ 2.0**; the outer beam takes the rest of the notch as a bearing seat |
| Added stress on the IBC upright (2 × 2 × 0.120in tube, Z ≈ 8.8 cm³) | ~48 MPa | small against the frame's stack duty |

The IBC frame already carries the IBC stack and is anchored to the floor and walls; the added moment is
minor. The arm-to-upright connection needs a structural sign-off.

## 5. Comparison

| | Ceiling-hung | **Cantilever off the IBC frame (adopted)** |
|---|---|---|
| Rods in the film-plane sweep / optics | **yes** | **none** |
| Film size | reduced, unless the film plane narrows | **full width, symmetric swing** |
| Tray / spray-bar intrusion | none | none (frame above the spray beam) |
| Adds load to | roof ribs | IBC frame (2 arms) + near/far walls (corners); minor, needs connection sign-off |

## 6. Source References

1. [Walkway Report §4](walkway-report.md) — the as-built right-walkway cantilever frame and its supports.
2. [Film Plane Mechanism Report](film-plane-mechanism-report.md) — the film-plane sweep the walkway must clear.
3. [Walkway Routing Sections §H-H](walkway-routing-sections.md) — the clearance under the grate.
4. [Weight Distribution Report §3.2](weight-distribution-report.md) — the right-walkway mass.
