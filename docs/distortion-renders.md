<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
# Film Plane Distortion

## 1. Purpose

How tilting or swinging the film plane changes the image, with ray-traced renders of each pose. All
perspective and keystone control comes from the film plane (rear standard). The front board is a fixed
[pinhole disc holder](pinhole-disc-holder-report.md): a pinhole is a point aperture, so tilting the board
that holds it would not steer the image.

The mechanism, its movement envelope (±<!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt, ±<!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing) and the corner depths
of each pose are in the [Film Plane Mechanism report §5](film-plane-mechanism-report.md). The container
geometry is in the [Container report](container-report.md).

---

## 2. Projection Geometry

Every scene point projects through the pinhole onto the film. With the film flat at distance f from the
pinhole, a scene point at height Y and lateral offset X, at subject distance D, lands at:

```
film_x = −X · f / D        film_y = −Y · f / D
```

The image is inverted and mirror-reversed.

The plane is a fixed-size rigid rectangle, <!-- BEGIN fact:film_frame_width_mm -->4,186<!-- END fact:film_frame_width_mm --> × <!-- BEGIN fact:film_frame_height_mm -->1,997<!-- END fact:film_frame_height_mm -->mm, that rotates about its center. Take
in-plane coordinates s (across the width) and t (up the height), both measured from the plane center, and
a center at distance z₀ from the pinhole. A tilt θ and a swing φ place each film point at:

```
depth   z(s, t) = z₀ − t · sin θ + s · sin φ
height  y(t)    = t · cos θ
offset  x(s)    = s · cos φ
```

The point records the scene direction (x/z, y/z). Two effects follow:

- **The local focal length varies across the film.** Where the film is nearer the pinhole (small z), the
  same scene angle lands on less film, so the image is compressed there; where it is farther, the image is
  stretched. A tilt varies z from top to bottom, which produces keystone; a swing varies it from left to
  right.
- **The plane foreshortens.** Rotating it shortens its extent across the optical axis by cos θ (or cos φ),
  but its size never changes; the corner cross-slides take up the difference.

A compound *twist* (corners at four independent depths, a ruled surface) is not possible with a rigid
plane, so every pose is a flat tilt or swing, or a limited flat combination of the two.

---

## 3. Renders

Each render traces the film back through the pinhole to two scenes at D = 8 m: a checker grid (600mm
cells, amber rings at 1, 2, 3, 4, 5, 7 and 10 m from the center) and a cityscape with two figures drawn 2.25× life size (4,050mm), one at the center and one 6 m to
the side (37° off-axis). The figures are solid bodies, ray-traced in 3D, so they show how a real subject
changes away from the center. Renders are shown as
the film records them, inverted. Tilt poses turn about the mid-rail center; the flat poses sit at the far
end of the rail travel (R0) and at mid-rail (R1).

<!-- brochure:skip -->
<!-- BEGIN filmpose:render-table -->
| Render | Pose | Tilt | Swing | Film edges | Image |
|---|---|---|---|---|---|
| R0 | Flat — far wall | 0° | 0° | whole plane 2,238mm from the pinhole | ![R0](assets/film-plane-distortion-r0.png) |
| R1 | Flat — mid-rail | 0° | 0° | whole plane 1,156mm from the pinhole | ![R1](assets/film-plane-distortion-r1.png) |
| R2 | Mild tilt | 11° | 0° | top edge 970mm, bottom edge 1,341mm from the pinhole | ![R2](assets/film-plane-distortion-r2.png) |
| R3 | Max tilt | 40° | 0° | top edge 521mm, bottom edge 1,773mm from the pinhole | ![R3](assets/film-plane-distortion-r3.png) |
| R4 | Mild swing | 0° | 6.6° | left edge 919mm, right edge 1,394mm from the pinhole | ![R4](assets/film-plane-distortion-r4.png) |
| R5 | Max swing | 0° | 28° | left edge 181mm, right edge 2,123mm from the pinhole | ![R5](assets/film-plane-distortion-r5.png) |
| R6 | Max tilt + swing | 40° | 17° | corners TL 83, TR 946, BL 1,345, BR 2,207mm from the pinhole | ![R6](assets/film-plane-distortion-r6.png) |
<!-- END filmpose:render-table -->
<!-- brochure:endskip -->

**Summary — the checker grid in every pose:**

![Film Plane Distortion — Summary Grid](assets/film-plane-distortion-summary.png)

**Reading the renders:**

- **R0, flat at the far wall:** the reference. Verticals stay vertical and the grid is regular. The
  side figure is the same height as the center one but about 1.25× wider: a flat film records a solid
  body off-axis stretched across the field by 1/cos of its angle (cos 37° ≈ 0.8). A flat object facing
  the camera, such as the grid, is not stretched.
- **R1, flat at mid-rail:** the plane at about half the distance of R0. The image is undistorted, but
  the same scene lands smaller on the film, so the frame takes in a wider view than R0: the film plane's
  position works like a zoom.
- **R2 and R3, tilt:** the top of the film comes toward the pinhole, so the top of the image compresses and
  the bottom stretches. At the maximum tilt the grid's rows converge strongly toward the top, and the
  side figure leans while the center figure stays upright.
- **R4 and R5, swing:** the same effect across the width. The near edge compresses and the far edge
  stretches, so the side figure, on the near side, is squeezed narrower and shorter than the center figure.
- **R6, tilt + swing together** (at the rail-depth limit): both keystones at once, so the grid converges
  toward one top corner. The plane also turns a few degrees in its own plane to keep every corner on its
  slides, so the horizon line sits tilted against the film edges — level it by rotating the print, or
  account for it when composing.

The renders and the pose table come from one set of poses (`src/generators/film_plane_poses.py`),
derived from the film-plane constants and checked against the rail travel. A commit is blocked if this
page's table is stale.

---

## 4. Source References

1. [Film Plane Mechanism](film-plane-mechanism-report.md) — the rigid plane, its movement envelope and the pose table.
2. [Pinhole Optics](pinhole-optics-report.md) — the pinhole, focal length and f-number behind these projections.
3. [Container report](container-report.md) — the container geometry.
4. [Pinhole Disc Holder](pinhole-disc-holder-report.md) — the fixed front board.
