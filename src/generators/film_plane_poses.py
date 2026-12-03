# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_plane_poses.py — the film plane's poses, derived from tbs_constants, as the single source for the
mechanism-report pose table, the distortion renders, and the distortion page's render table.

The plane is a fixed-size rigid rectangle (FP_W × FP_H) that rotates about its center. A pose is a center
depth plus a tilt or a swing; each corner then sits at center ∓ (half-dimension)·sin(angle). Every pose is
checked against the rail travel (FP_Y_MIN..FP_Y), so a constant change that makes a pose unreachable fails
here instead of drawing an impossible render.

  python3 src/generators/film_plane_poses.py            # check the doc tables (exit 1 if stale)
  python3 src/generators/film_plane_poses.py --inject   # rewrite them
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbs_constants import (FP_W, FP_H, FP_Y, FP_Y_MIN, FP_X_L, FP_X_R, PH_INBOARD,  # noqa: E402
                           MAX_TILT_DEG, MAX_SWING_DEG, PH_F, PH_D)

_DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs")
MID_DEPTH = (FP_Y + FP_Y_MIN) / 2          # mid-rail center, measured from the pinhole wall

# Mechanism poses about the mid-rail center: (config, name, tilt °, swing °). The mild/strong angles are
# illustrative stops; the max stops are the design envelope.
POSES = [
    ("C0", "Flat", 0.0, 0.0),
    ("C1", "Mild tilt", 11.0, 0.0),
    ("C2", "Strong tilt", 31.5, 0.0),
    ("C3", "Max tilt", MAX_TILT_DEG, 0.0),
    ("C4", "Mild swing", 0.0, 6.6),
    ("C5", "Strong swing", 0.0, 20.0),
    ("C6", "Max swing", 0.0, MAX_SWING_DEG),
]

# Distortion renders: (label, name, center depth from the pinhole wall, tilt °, swing °, what it shows)
RENDERS = [
    ("R0", "Flat — far wall", FP_Y, 0.0, 0.0, "Reference: the plane flat at the far end of its rails"),
    ("R1", "Flat — mid-rail", MID_DEPTH, 0.0, 0.0, "The plane flat at mid-rail: a wider view of the same scene"),
    ("R2", "Mild tilt", MID_DEPTH, 11.0, 0.0, "Gentle keystone, top to bottom"),
    ("R3", "Max tilt", MID_DEPTH, MAX_TILT_DEG, 0.0, "The design maximum tilt"),
    ("R4", "Mild swing", MID_DEPTH, 0.0, 6.6, "Gentle keystone, left to right"),
    ("R5", "Max swing", MID_DEPTH, 0.0, MAX_SWING_DEG, "The design maximum swing"),
]


class PoseError(Exception):
    pass


def corners(center: float, tilt: float, swing: float) -> dict:
    """Corner depths from the pinhole wall. Positive tilt brings the top closer; positive swing the left."""
    dt = (FP_H / 2) * math.sin(math.radians(tilt))
    ds = (FP_W / 2) * math.sin(math.radians(swing))
    c = {"TL": center - dt - ds, "TR": center - dt + ds, "BL": center + dt - ds, "BR": center + dt + ds}
    for k, v in c.items():
        if not FP_Y_MIN - 0.5 <= v <= FP_Y + 0.5:
            raise PoseError(f"pose (center {center:.0f}, tilt {tilt}°, swing {swing}°) puts {k} at {v:.0f}mm, "
                            f"outside the rail travel {FP_Y_MIN}–{FP_Y}mm")
    return c


def pinhole_distance(depth: float) -> float:
    """Distance from the pinhole to a film point at this depth from the pinhole wall."""
    return depth - PH_INBOARD


def emit_pose_table() -> str:
    rows = ["| Config | Name | TL | TR | BL | BR | Tilt | Swing | Film Height |",
            "|--------|------|----|----|----|----|------|-------|-------------|"]
    for cfg, name, tilt, swing in POSES:
        c = corners(MID_DEPTH, tilt, swing)
        rows.append(f"| {cfg} | {name} | {c['TL']:.0f} | {c['TR']:.0f} | {c['BL']:.0f} | {c['BR']:.0f} | "
                    f"{tilt:g}° | {swing:g}° | {FP_H:,}mm |")
    rows.append("")
    rows.append(f"*Depths in mm from the pinhole wall, about the mid-rail center ({MID_DEPTH:,.0f}mm). Each corner "
                f"sits at {MID_DEPTH:,.0f} ∓ (FP_H/2)·sin(tilt) for tilt, or {MID_DEPTH:,.0f} ∓ (FP_W/2)·sin(swing) for "
                f"swing (FP_H = {FP_H:,}, FP_W = {FP_W:,}): a rigid rotation about the plane center. Rail positions: "
                f"left X={FP_X_L}mm, right X={FP_X_R:,}mm.*")
    return "\n".join(rows)


def render_edges(center: float, tilt: float, swing: float) -> str:
    c = corners(center, tilt, swing)
    if tilt:
        return (f"top edge {pinhole_distance(c['TL']):,.0f}mm, bottom edge {pinhole_distance(c['BL']):,.0f}mm "
                f"from the pinhole")
    if swing:
        return (f"left edge {pinhole_distance(c['TL']):,.0f}mm, right edge {pinhole_distance(c['TR']):,.0f}mm "
                f"from the pinhole")
    return f"whole plane {pinhole_distance(center):,.0f}mm from the pinhole"


def emit_render_table() -> str:
    rows = ["| Render | Pose | Tilt | Swing | Film edges | Image |", "|---|---|---|---|---|---|"]
    for lab, name, center, tilt, swing, what in RENDERS:
        rows.append(f"| {lab} | {name} | {tilt:g}° | {swing:g}° | {render_edges(center, tilt, swing)} | "
                    f"![{lab}](assets/film-plane-distortion-{lab.lower()}.png) |")
    return "\n".join(rows)


# ── Film distance → exposure and sharpness ────────────────────────────────────
# The pinhole stays 2.15mm wherever the film sits, so moving the film forward changes the f-number (exposure)
# and Young's normalized focal length φ (sharpness). Distances are fractions of the focal length with the
# film racked fully back to the far rail limit (PH_F).
FOCUS_FRACTIONS = [1.0, 0.75, 0.5, 0.25]
LAMBDA_MM = 550e-6


def young_r(phi: float) -> float:
    """Young 1972 measured two-point resolution limit, in units of the pinhole radius
    (the curve used in subject-composition-report.md §3.1)."""
    if phi <= 0.6:
        return 1.5
    if phi <= 1.0:
        return 1.5 - (phi - 0.6) / 0.4 * 0.7
    return max(0.8, 0.61 * phi)


def focus_row(frac: float) -> dict:
    f = PH_F * frac
    s = PH_D / 2
    limit = young_r(f * LAMBDA_MM / s ** 2) * s
    return {"f": f, "frac": frac, "N": f / PH_D, "exp": frac ** 2, "limit": limit,
            "view_m": limit * 3438 / 1000, "detail": (limit / f) / (young_r(PH_F * LAMBDA_MM / s ** 2) * s / PH_F)}


def _pos(r) -> str:
    return "Racked fully back" if r["frac"] == 1.0 else f"{r['frac']:.0%} of that distance"


def emit_focus_exposure() -> str:
    rows = ["| Film position (pinhole to film) | f-number | Multiply baseline by |", "|---|---|---|"]
    for frac in FOCUS_FRACTIONS:
        r = focus_row(frac)
        rows.append(f"| {_pos(r)}: {r['f']:,.0f}mm | f/{r['N']:.0f} | × {r['exp']:.2f} |")
    return "\n".join(rows)


def emit_focus_sharpness() -> str:
    rows = ["| Pinhole to film | f-number | Exposure | Resolution limit on the film | Sharp to a viewer from | Scene detail vs racked fully back |",
            "|---|---|---|---|---|---|"]
    for frac in FOCUS_FRACTIONS:
        r = focus_row(frac)
        rows.append(f"| {r['f']:,.0f}mm ({_pos(r).lower()}) | f/{r['N']:.0f} | × {r['exp']:.2f} | {r['limit']:.2f}mm | "
                    f"{r['view_m']:.1f} m | {'1× (reference)' if frac == 1.0 else f'{r['detail']:.1f}× coarser'} |")
    return "\n".join(rows)


BLOCKS = {
    "focus-exposure": ("operating-manual.md", emit_focus_exposure),
    "focus-sharpness": ("subject-composition-report.md", emit_focus_sharpness),
    "pose-table": ("film-plane-mechanism-report.md", emit_pose_table),
    "render-table": ("distortion-renders.md", emit_render_table),
}


def _pat(key):
    return re.compile(r"(<!-- BEGIN filmpose:" + key + r" -->\n)(.*?)(\n<!-- END filmpose:" + key + r" -->)",
                      re.DOTALL)


def run(write: bool) -> list:
    errs = []
    for key, (doc, fn) in BLOCKS.items():
        try:
            body = fn()
        except PoseError as e:
            return [str(e)]
        path = os.path.join(_DOCS, doc)
        text = open(path, encoding="utf-8").read()
        m = _pat(key).search(text)
        if not m:
            errs.append(f"{doc} is missing the filmpose:{key} block")
            continue
        if m.group(2) != body:
            if write:
                text = _pat(key).sub(lambda mm, b=body: mm.group(1) + b + mm.group(3), text)
                open(path, "w", encoding="utf-8").write(text)
            else:
                errs.append(f"{doc} filmpose:{key} is stale — run film_plane_poses.py --inject")
    return errs


if __name__ == "__main__":
    problems = run(write="--inject" in sys.argv)
    for p in problems:
        print("✗", p)
    if not problems:
        print("✓ film-plane pose tables match the constants")
    sys.exit(1 if problems else 0)
