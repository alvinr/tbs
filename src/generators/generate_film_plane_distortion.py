#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_film_plane_distortion.py
Simulates pinhole projection onto the tilted or swung film plane.

The plane is the fixed-size rigid rectangle (FP_W × FP_H) rotating about its center; the poses come from
film_plane_poses.RENDERS, which derives them from tbs_constants and checks them against the rail travel.
For each pixel on the plane this ray-traces back through the pinhole to the scene, so the render shows
what the film records, laid flat.

Outputs: film-plane-distortion-r0.png … film-plane-distortion-r5.png
         film-plane-distortion-summary.png
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from tbs_constants import FP_IMAGE_W, FP_IMAGE_H, DIAGRAMS_DIR
from tbs_title_block import title_block
from tbs_constants import DISTORTION_DPI
from tbs_constants import PH_F  # noqa: E402
from film_plane_poses import RENDERS, corners, pinhole_distance, render_edges, pose  # noqa: E402

FILM_L = FP_IMAGE_W   # the image is the muslin inside the frame
FILM_H = FP_IMAGE_H
F_NOM  = PH_F

# Cyanotype palette for renders
PRU_INK   = np.array([0.031, 0.102, 0.196])
PRU_DEEP  = np.array([0.059, 0.176, 0.369])
PRU_MID   = np.array([0.090, 0.333, 0.627])
PRU_LIGHT = np.array([0.180, 0.510, 0.831])
CYAN_MID  = np.array([0.271, 0.690, 0.910])
CYAN_LITE = np.array([0.494, 0.831, 0.949])
PAPER_W   = np.array([0.941, 0.980, 1.000])
RING_RADII = (1000, 2000, 3000, 4000, 5000, 7000, 10000)   # checker-scene distance rings, mm
RING_AMBER = np.array([1.000, 0.620, 0.106])   # Pantone 1375 C, the warm complement to the Prussian blues

# ═══════════════════════════════════════════════════════════════════════════════
# Scene generators — return RGB arrays (H, W, 3) for scene points (P_X, P_Y)
# P_X: world horizontal (mm, +right), P_Y: world vertical (mm, +up)
# ═══════════════════════════════════════════════════════════════════════════════

def checker_scene(P_X, P_Y, D, cell_mm=600):
    """Alternating checker pattern with center cross."""
    cx = (np.floor(P_X / cell_mm) % 2).astype(int)
    cy = (np.floor(P_Y / cell_mm) % 2).astype(int)
    checker = (cx ^ cy).astype(float)

    img = np.zeros((*P_X.shape, 3), dtype=np.float32)
    # Dark squares: PRU_INK, light squares: CYAN_LITE
    for c in range(3):
        img[..., c] = checker * CYAN_LITE[c] + (1-checker) * PRU_INK[c]

    # Grid lines every cell_mm
    lx = (P_X % cell_mm) / cell_mm
    ly = (P_Y % cell_mm) / cell_mm
    line_mask = (lx < 0.04) | (ly < 0.04)
    img[line_mask] = PRU_MID

    # Horizon line (Y=0) and vertical center (X=0)
    h_line = np.abs(P_Y) < 80
    v_line = np.abs(P_X) < 80
    img[h_line] = PAPER_W
    img[v_line] = PAPER_W

    # Concentric rings from center for scale reference
    r = np.sqrt(P_X**2 + P_Y**2)
    for ring_r in RING_RADII:
        ring_mask = np.abs(r - ring_r) < 60
        img[ring_mask] = RING_AMBER

    return np.clip(img, 0, 1)


# Solid figures standing on the subject plane, ray-traced in 3D. A flat cut-out parallel to the film
# would project undistorted anywhere in the field; a solid body off-axis is seen from the side and
# stretches across the field by 1/cos of its off-axis angle.
PERSON_H     = 4050
PERSON_FEET  = -1500                  # camera height above the ground
PERSON_SIDE  = 6000                   # off-axis figure: lateral offset at the subject plane
PERSON_XS    = (0, PERSON_SIDE)
_HIP, _SHOULDER = PERSON_FEET + 0.47 * PERSON_H, PERSON_FEET + 0.82 * PERSON_H
PERSON_K = PERSON_H / 1800             # body widths scale with height
_HEAD_R = 115 * PERSON_K
# (dx, a, b, y0, y1): elliptic cylinders, semi-axis a across, b in depth
_PERSON_CYLS = [(dx * PERSON_K, a * PERSON_K, b * PERSON_K, y0, y1) for dx, a, b, y0, y1 in [
    (-100, 75, 75, PERSON_FEET, _HIP),
    ( 100, 75, 75, PERSON_FEET, _HIP),
    (   0, 180, 110, _HIP, _SHOULDER),
    (   0, 55, 55, _SHOULDER, PERSON_FEET + PERSON_H - 2 * _HEAD_R + 30),
    (-240, 50, 50, PERSON_FEET + 0.38 * PERSON_H, _SHOULDER - 30),
    ( 240, 50, 50, PERSON_FEET + 0.38 * PERSON_H, _SHOULDER - 30),
]]


def _draw_people(img, P_X, P_Y, D):
    """Ray-trace each figure along the ray pinhole → (P_X, P_Y, D); shade by surface facing."""
    n = np.sqrt(P_X**2 + P_Y**2 + D**2)
    t_best = np.full(P_X.shape, np.inf)
    shade = np.zeros(P_X.shape)
    for x0 in PERSON_XS:
        for dx, a, b, y0, y1 in _PERSON_CYLS:
            cx = x0 + dx
            A = P_X**2 / a**2 + D**2 / b**2
            B = -2 * (P_X * cx / a**2 + D * D / b**2)
            C = cx**2 / a**2 + D**2 / b**2 - 1
            disc = B**2 - 4 * A * C
            t = (-B - np.sqrt(np.maximum(disc, 0))) / (2 * A)
            hit = (disc >= 0) & (t * P_Y >= y0) & (t * P_Y <= y1) & (t < t_best)
            nx, nz = (t * P_X - cx) / a**2, (t * D - D) / b**2
            cos_i = -(nx * P_X + nz * D) / (np.sqrt(nx**2 + nz**2) * n + 1e-12)
            t_best = np.where(hit, t, t_best)
            shade = np.where(hit, cos_i, shade)
        hy = PERSON_FEET + PERSON_H - _HEAD_R
        ox, oy, oz = -x0, -hy, -D
        B = 2 * (P_X * ox + P_Y * oy + D * oz)
        C = ox**2 + oy**2 + oz**2 - _HEAD_R**2
        A = P_X**2 + P_Y**2 + D**2
        disc = B**2 - 4 * A * C
        t = (-B - np.sqrt(np.maximum(disc, 0))) / (2 * A)
        hit = (disc >= 0) & (t < t_best)
        nx, ny, nz = t * P_X - x0, t * P_Y - hy, t * D - D
        cos_i = -(nx * P_X + ny * P_Y + nz * D) / (_HEAD_R * n)
        t_best = np.where(hit, t, t_best)
        shade = np.where(hit, cos_i, shade)
    body = np.isfinite(t_best)
    img[body] = PAPER_W * (0.55 + 0.4 * np.clip(shade[body], 0, 1))[:, None]


def landscape_scene(P_X, P_Y, D):
    """
    Cityscape + person silhouette scene.
    Sky above horizon (Y>0), ground below (Y<0).
    Several buildings, a solid figure at center and one off to the side.
    """
    img = np.zeros((*P_X.shape, 3), dtype=np.float32)

    # Sky gradient
    sky_mask = P_Y >= 0
    sky_t = np.clip(P_Y / 8000, 0, 1)
    for c in range(3):
        sky_col = PRU_DEEP[c] + sky_t * (PRU_MID[c] - PRU_DEEP[c])
        img[..., c] = np.where(sky_mask, sky_col, img[..., c])

    # Ground gradient
    gnd_mask = P_Y < 0
    gnd_t = np.clip(-P_Y / 5000, 0, 1)
    for c in range(3):
        gnd_col = PRU_INK[c] + gnd_t * (PRU_DEEP[c] - PRU_INK[c])
        img[..., c] = np.where(gnd_mask, gnd_col, img[..., c])

    # Horizon stripe
    hor_mask = np.abs(P_Y) < 120
    img[hor_mask] = CYAN_MID * 0.6

    # Buildings (defined as x_center, width, height, each in mm)
    buildings = [
        (-8000, 2800, 6500),
        (-4500, 2000, 8000),
        (-1500, 3000, 5500),
        (2500,  2200, 7000),
        (5500,  2600, 4500),
        (8500,  1800, 9000),
        (-11000, 3500, 5000),
        (11000, 2000, 6000),
    ]
    for bx, bw, bh in buildings:
        bmask = (P_X >= bx - bw/2) & (P_X <= bx + bw/2) & (P_Y >= 0) & (P_Y <= bh)
        # Building fill — slightly lighter than sky
        for c in range(3):
            bld_col = PRU_DEEP[c] * 0.7
            img[..., c] = np.where(bmask, bld_col, img[..., c])
        # Window pattern
        for wy in np.arange(400, bh - 400, 700):
            for wx in np.arange(bx - bw/2 + 350, bx + bw/2 - 200, 500):
                wmask = (np.abs(P_X - wx) < 120) & (np.abs(P_Y - wy) < 150) & bmask
                img[wmask] = CYAN_LITE * 0.8
        # Building outline
        outl = ((np.abs(P_X - (bx-bw/2)) < 60) | (np.abs(P_X - (bx+bw/2)) < 60)) & \
               (P_Y >= 0) & (P_Y <= bh)
        img[outl] = CYAN_MID * 0.5
        top_outl = (P_X >= bx-bw/2) & (P_X <= bx+bw/2) & (np.abs(P_Y - bh) < 60)
        img[top_outl] = CYAN_MID * 0.5

    # Ground grid lines
    for gx in np.arange(-15000, 15001, 1500):
        gline = (np.abs(P_X - gx) < 50) & (P_Y < 0)
        img[gline] = PRU_MID * 0.8

    # Ground perspective lines converging to horizon
    for ang in np.radians(np.arange(-75, 76, 15)):
        # Lines radiating from center of horizon
        dist = P_X - P_Y * np.tan(ang) if np.cos(ang) != 0 else np.inf
        pline = (np.abs(dist) < 60) & (P_Y < 0)
        img[pline] = PRU_MID * 0.8

    _draw_people(img, P_X, P_Y, D)

    return np.clip(img, 0, 1)


# ═══════════════════════════════════════════════════════════════════════════════
# Core projection engine
# ═══════════════════════════════════════════════════════════════════════════════

def project_onto_tilted_plane(center, tilt_deg, swing_deg, scene_func, D,
                               out_w=900, out_h=600):
    """
    Backward ray-trace: for each pixel on the rigid film plane, compute the scene point seen through
    the pinhole.

    center: plane-center depth from the pinhole wall (mm); tilt_deg / swing_deg: rigid rotation about
    the plane center (positive tilt brings the top closer, positive swing the left); D: subject distance.
    The plane keeps its size: rotating it shortens its extent across the axis by cos(angle).
    """
    corners(center, tilt_deg, swing_deg)      # raises if the pose is outside the rail travel
    u = np.linspace(0, 1, out_w)[np.newaxis, :]   # (1, W) — 0=left
    v = np.linspace(0, 1, out_h)[:, np.newaxis]   # (H, 1) — 0=bottom
    v_img = v[::-1, :]                             # flip: row 0 = top of image

    s_in = (u - 0.5) * FILM_L                  # in-plane coordinates on the rigid plane
    t_in = (v_img - 0.5) * FILM_H
    _twist, p, q, R = pose(tilt_deg, swing_deg)   # exact rigid pose, incl. a combined pose's in-plane twist + shift
    F_X = R[0][0] * s_in + R[0][2] * t_in + p
    F_Y = R[2][0] * s_in + R[2][2] * t_in + q
    F_Z = pinhole_distance(center) + R[1][0] * s_in + R[1][2] * t_in

    # Broadcast all grids to full (out_h, out_w) before projection
    F_X = np.broadcast_to(F_X, (out_h, out_w)).copy()
    F_Y = np.broadcast_to(F_Y, (out_h, out_w)).copy()
    F_Z = np.broadcast_to(F_Z, (out_h, out_w)).copy()

    # Backward ray: film point (F_X, F_Y, F_Z) → pinhole (0,0,0) → scene
    valid = F_Z > 10

    with np.errstate(divide="ignore", invalid="ignore"):
        P_X = np.where(valid, -F_X * D / F_Z, 0.0)
        P_Y = np.where(valid, -F_Y * D / F_Z, 0.0)

    img = scene_func(P_X, P_Y, D)

    # Mask invalid regions
    img[~valid] = PRU_INK

    # Subtle vignette: nearer film → slightly elevated brightness at image center
    mag = np.where(valid, F_NOM / np.maximum(F_Z, 1), 0)
    vig = np.clip(1.0 - (mag - 1.0) * 0.06, 0.3, 1.0)
    img = img * vig[..., np.newaxis]

    return np.clip(img, 0, 1)


def annotate_render(ax, label, name, center, tilt, swing, desc, D):
    """Add annotation overlay to a rendered image axis."""
    ax.text(0.01, 0.99, f"{label}  ·  {name}",
            transform=ax.transAxes, color=PAPER_W, fontsize=9,
            va="top", fontfamily="monospace", fontweight="bold",
            bbox=dict(fc=PRU_INK*0.8, ec="none", alpha=0.8, pad=3))

    spec = (f"film center {pinhole_distance(center):,.0f}mm from pinhole  ·  tilt {tilt:g}°  swing {swing:g}°\n"
            f"{render_edges(center, tilt, swing)}  ·  subject D={D//1000}m")
    ax.text(0.01, 0.93, spec,
            transform=ax.transAxes, color=CYAN_LITE, fontsize=7.5,
            va="top", fontfamily="monospace",
            bbox=dict(fc=PRU_INK*0.8, ec="none", alpha=0.8, pad=2))

    ax.text(0.99, 0.01, desc,
            transform=ax.transAxes, color=PAPER_W * 0.7, fontsize=7,
            va="bottom", ha="right", fontfamily="monospace",
            bbox=dict(fc=PRU_INK*0.6, ec="none", alpha=0.75, pad=2))

    ax.axis("off")


# ═══════════════════════════════════════════════════════════════════════════════
# Render each configuration
# ═══════════════════════════════════════════════════════════════════════════════

def render_config(label, name, center, tilt, swing, desc, D_scene=8000):
    """Render a single config — two scenes side by side."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 5))
    fig.patch.set_facecolor("white")

    scenes = [
        (checker_scene, f"CHECKER GRID  ·  600mm cells  ·  rings at {', '.join(f'{r/1000:g}' for r in RING_RADII)} m"),
        (landscape_scene, f"CITYSCAPE SCENE  ·  {PERSON_H}mm figures at center and {PERSON_SIDE/1000:g}m off-axis"),
    ]

    for ax, (sfunc, scene_name) in zip(axes, scenes):
        img = project_onto_tilted_plane(center, tilt, swing, sfunc, D_scene,
                                        out_w=840, out_h=560)
        ax.imshow(img, origin="upper", aspect="auto",
                  extent=[-FILM_L/2, FILM_L/2, -FILM_H/2, FILM_H/2])
        annotate_render(ax, label, name, center, tilt, swing, desc, D_scene)
        ax.set_title(scene_name, color="#222222", fontsize=8,
                     fontfamily="monospace", pad=4)

    fig.tight_layout(pad=0.6)
    ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax_tb.axis("off")
    title_block(ax_tb, f"{label}",
                drawing_title="FILM PLANE DISTORTION",
                subtitle=f"{name} — {desc}",
                scale_note="Ray-traced projection",
                doc_id="TBS-FM01 · Distortion Renders")
    fname = os.path.join(DIAGRAMS_DIR, f"film-plane-distortion-{label.lower()}.png")
    fig.savefig(fname, dpi=DISTORTION_DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print(f"  → {fname}")


def render_summary():
    """Grid comparing every render pose on the checker scene."""
    n = len(RENDERS)
    ncols = 3
    nrows = -(-n // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(16, 4 * nrows))
    fig.patch.set_facecolor("white")

    for i, (label, name, center, tilt, swing, desc) in enumerate(RENDERS):
        row, col = divmod(i, ncols)
        ax = axes[row][col]
        img = project_onto_tilted_plane(center, tilt, swing, checker_scene, 8000,
                                        out_w=560, out_h=373)
        ax.imshow(img, origin="upper", aspect="auto")
        ax.set_title(f"{label} · {name}", color="#111111",
                     fontsize=8.5, fontfamily="monospace", pad=3)
        ax.text(0.01, 0.97, f"film {pinhole_distance(center):,.0f}mm from pinhole  ·  tilt {tilt:g}°  swing {swing:g}°", va="top",
                transform=ax.transAxes, color=PAPER_W * 0.8,
                fontsize=7, fontfamily="monospace",
                bbox=dict(fc=PRU_INK*0.8, ec="none", pad=2))
        ax.axis("off")

    # Hide spare axes
    for j in range(n, nrows * ncols):
        r, c = divmod(j, ncols)
        axes[r][c].axis("off")
        axes[r][c].set_facecolor("white")

    fig.tight_layout(pad=0.5)
    ax_tb = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax_tb.axis("off")
    title_block(ax_tb, "SUMMARY",
                drawing_title="FILM PLANE DISTORTION",
                subtitle="All configurations — checker scene — D = 8000mm",
                scale_note="Ray-traced projection",
                doc_id="TBS-FM01 · Distortion Renders")
    fig.savefig(os.path.join(DIAGRAMS_DIR, "film-plane-distortion-summary.png"), dpi=DISTORTION_DPI,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  → docs/assets/film-plane-distortion-summary.png")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Rendering film plane distortion configurations...")
    for label, name, center, tilt, swing, desc in RENDERS:
        render_config(label, name, center, tilt, swing, desc, D_scene=8000)
    render_summary()
    print("Done.")
