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
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbs_constants import FP_Y, FP_Y_MIN, FP_X_L, FP_X_R, PH_INBOARD, MAX_TILT_DEG, MAX_SWING_DEG, MAX_SWING_AT_FULL_TILT, MAX_TILT_AT_FULL_SWING, PH_F, PH_D, FP_LEFT_FWD_SWING, FP_RIGHT_FWD_SWING, FP_FRAME_X_L, FP_FRAME_X_R, FP_FRAME_Z0, FP_FRAME_Z1
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
import generate_film_plane_mechanism_model as _fpm  # noqa: E402 — the same exact pose the 3D demos use

_CX, _CZ = (FP_FRAME_X_L + FP_FRAME_X_R) / 2, (FP_FRAME_Z0 + FP_FRAME_Z1) / 2


def pose(tilt: float, swing: float):
    """(twist °, X shift, Z shift, R) for the rigid plane — shared with the 3D model (plane_pose)."""
    return _fpm.plane_pose(tilt, swing, _CX, _CZ)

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
    ("C7", "Max tilt + swing", MAX_TILT_DEG, MAX_SWING_AT_FULL_TILT),
    ("C8", "Max swing + tilt", MAX_TILT_AT_FULL_SWING, MAX_SWING_DEG),
]

# Distortion renders: (label, name, center depth from the pinhole wall, tilt °, swing °, what it shows)
RENDERS = [
    ("R0", "Flat — far wall", FP_Y, 0.0, 0.0, "Reference: the plane flat at the far end of its rails"),
    ("R1", "Flat — mid-rail", MID_DEPTH, 0.0, 0.0, "The plane flat at mid-rail: a wider view of the same scene"),
    ("R2", "Mild tilt", MID_DEPTH, 11.0, 0.0, "Gentle keystone, top to bottom"),
    ("R3", "Max tilt", MID_DEPTH, MAX_TILT_DEG, 0.0, "The design maximum tilt"),
    ("R4", "Mild swing", MID_DEPTH, 0.0, 6.6, "Gentle keystone, left to right"),
    ("R5", "Max swing", MID_DEPTH, 0.0, MAX_SWING_DEG, "The design maximum swing"),
    ("R6", "Max tilt + swing", MID_DEPTH, MAX_TILT_DEG, MAX_SWING_AT_FULL_TILT,
     "Tilt and swing together at the rail-depth limit; the plane also turns a few degrees in its own plane"),
]


class PoseError(Exception):
    pass


def corners(center: float, tilt: float, swing: float) -> dict:
    """Corner-joint depths from the pinhole wall (where each skate sits on its rail). Positive tilt brings the top
    closer; positive swing the left. Exact rigid pose of the U-joint centres, incl. the in-plane twist a combined
    pose needs."""
    twist, p, q, R = pose(tilt, swing)
    c = {}
    for e in _fpm.plane_joint_offsets(_CX, _CZ):
        dy = sum(R[1][k] * e[k] for k in range(3)) - e[1]
        c[("T" if e[2] > 0 else "B") + ("L" if e[0] < 0 else "R")] = center + dy
    for k, v in c.items():
        if not FP_Y_MIN - 0.5 <= v <= FP_Y + 0.5:
            raise PoseError(f"pose (center {center:.0f}, tilt {tilt}°, swing {swing}°) puts {k} at {v:.0f}mm, "
                            f"outside the rail travel {FP_Y_MIN}–{FP_Y}mm")
    return c


def on_rails(tilt: float, swing: float) -> bool:
    """True when every corner skate stays on its rail with the plane centered at mid-rail."""
    try:
        corners(MID_DEPTH, tilt, swing)
        return True
    except PoseError:
        return False


def max_take_up() -> tuple:
    """Largest in-plane (X, Z) travel any U-joint centre needs over every pose inside the rail-depth limit
    (tilt 1° × swing 0.5° grid) — what the X and Z ways must absorb."""
    mx = mz = 0.0
    t = 0.0
    while t <= MAX_TILT_DEG:
        sw = 0.0
        while sw <= MAX_SWING_DEG and on_rails(t, sw):
            _, p, q, R = pose(t, sw)
            for e in _fpm.plane_joint_offsets(_CX, _CZ):
                mx = max(mx, abs(sum(R[0][k] * e[k] for k in range(3)) + p - e[0]))
                mz = max(mz, abs(sum(R[2][k] * e[k] for k in range(3)) + q - e[2]))
            sw += 0.5
        t += 1.0
    return mx, mz


def max_swing_at(tilt: float) -> float:
    """Largest swing (0.5° grid, ≤ MAX_SWING_DEG) reachable on the rails at this tilt."""
    s = 0.0
    while s + 0.5 <= MAX_SWING_DEG and on_rails(tilt, s + 0.5):
        s += 0.5
    return s


def max_tilt_at(swing: float) -> float:
    s = 0.0
    while s + 0.5 <= MAX_TILT_DEG and on_rails(s + 0.5, swing):
        s += 0.5
    return s


def check_limits() -> list:
    errs = [f"{side} allows {max(v)}° of swing at {t}° of tilt but the rails only {max_swing_at(t)}°"
            for side, table in (("FP_RIGHT_FWD_SWING", FP_RIGHT_FWD_SWING), ("FP_LEFT_FWD_SWING", FP_LEFT_FWD_SWING))
            for t, v in table.items() if max(v) > max_swing_at(t)]
    if max_swing_at(MAX_TILT_DEG) != MAX_SWING_AT_FULL_TILT:
        errs.append(f"MAX_SWING_AT_FULL_TILT is {MAX_SWING_AT_FULL_TILT}° but the rails allow {max_swing_at(MAX_TILT_DEG)}°")
    if max_tilt_at(MAX_SWING_DEG) != MAX_TILT_AT_FULL_SWING:
        errs.append(f"MAX_TILT_AT_FULL_SWING is {MAX_TILT_AT_FULL_SWING}° but the rails allow {max_tilt_at(MAX_SWING_DEG)}°")
    return errs


LIMIT_TILTS = [0, 10, 20, 30, MAX_TILT_DEG]
LIMIT_SWINGS = [MAX_SWING_DEG, 25, 20, 15, 10]


def emit_combined_limit() -> str:
    rows = ["| Tilt | Max swing | | Swing | Max tilt |", "|---|---|---|---|---|"]
    for t, sw in zip(LIMIT_TILTS, LIMIT_SWINGS):
        rows.append(f"| {t:g}° | {max_swing_at(t):g}° | | {sw:g}° | {max_tilt_at(sw):g}° |")
    rows.append("")
    rows.append(f"*Plane centered at mid-rail ({MID_DEPTH:,.0f}mm), corners following the corner joints exactly (incl. the in-plane "
                f"twist). Rail travel {FP_Y_MIN}–{FP_Y:,}mm sets the limit; the rod end's ball cone (swing ≤ {MAX_SWING_DEG:g}° of ±32.5°) never binds.*")
    return "\n".join(rows)


def emit_side_limits() -> str:
    rows = ["| Tilt | Right side and top | Right side and bottom | Left side and top | Left side and bottom |", "|---|---|---|---|---|"]
    rows += [f"| {t}° | {a}° | {b}° | {c}° | {d}° |" for (t, (a, b)), (c, d) in zip(FP_RIGHT_FWD_SWING.items(), FP_LEFT_FWD_SWING.values())]
    rows += ["", f"*Largest swing at each tilt, by which side and edge are toward the pinhole; plane centered at mid-rail ({MID_DEPTH:,.0f}mm).*"]
    return "\n".join(rows)


def pinhole_distance(depth: float) -> float:
    """Distance from the pinhole to a film point at this depth from the pinhole wall."""
    return depth - PH_INBOARD


def emit_pose_table() -> str:
    rows = ["| Config | Name | TL | TR | BL | BR | Tilt | Swing | In-plane twist |",
            "|--------|------|----|----|----|----|------|-------|----------------|"]
    for cfg, name, tilt, swing in POSES:
        c = corners(MID_DEPTH, tilt, swing)
        rows.append(f"| {cfg} | {name} | {c['TL']:.0f} | {c['TR']:.0f} | {c['BL']:.0f} | {c['BR']:.0f} | "
                    f"{tilt:g}° | {swing:g}° | {pose(tilt, swing)[0]:+.1f}° |")
    rows.append("")
    rows.append(f"*Skate depths in mm from the pinhole wall, about the mid-rail center ({MID_DEPTH:,.0f}mm): the depth of "
                f"each corner joint for the rigid plane turned about its center. A combined pose (C7, C8) also turns "
                f"the plane a few degrees in its own plane so every corner moves inward on its cross-slides; the spinning "
                f"rod-end balls allow it. Combined poses stay inside the rail-depth limit (§5). Rail "
                f"positions: left X={FP_X_L}mm, right X={FP_X_R:,}mm.*")
    return "\n".join(rows)


def render_edges(center: float, tilt: float, swing: float) -> str:
    c = corners(center, tilt, swing)
    if tilt and swing:
        return ("corners " + ", ".join(f"{k} {pinhole_distance(c[k]):,.0f}" for k in ("TL", "TR", "BL", "BR"))
                + "mm from the pinhole")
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
    "combined-limit": ("film-plane-mechanism-report.md", emit_combined_limit),
    "side-limits": ("film-plane-mechanism-report.md", emit_side_limits),
    "side-limits-manual": ("operating-manual.md", emit_side_limits),
}


def _pat(key):
    return re.compile(r"(<!-- BEGIN filmpose:" + key + r" -->\n)(.*?)(\n<!-- END filmpose:" + key + r" -->)",
                      re.DOTALL)


def run(write: bool) -> list:
    errs = check_limits()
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
