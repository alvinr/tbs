#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Corridor plumbing panel mass, summed from its parts.

The panel's ply pieces come from the same cut dimensions the plywood cut sheet uses; the pipe runs,
P-clips and valves come from the container's own definitions (src/cad/water_lines_def, water_clips_def,
water_kit_def), clipped to the corridor box (the rear panel, shirt, side boards and drain-riser spine).
Only names, points and centers are read, so it needs no 3D library. Consumers: the IBC-frame service-load check
(`ibc_frame_load.M_PANEL_KG`) and the weight analysis (`Plumbing — Corridor panel`).

Run:  python3 plumbing_panel_mass.py   (prints the breakdown)
"""
import math
import os
import re
import sys
import types

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.append(os.path.join(_HERE, "..", "cad"))

from tbs_constants import PUMP_KG, PLY_RHO_KG_M3, ACC_KG, ACC_L, PROC_TRAY_X_R  # noqa: E402

# 1/2" / 1" Sch-40 PVC (Bell Plastics Sch-40 spec sheet: 0.16 / 0.32 lb/ft), water-filled at the
# Sch-40 bore (0.622" / 1.049").
LB_FT_TO_KG_M = 0.45359237 / 0.3048
PIPE_KG_M = {
    "half": 0.16 * LB_FT_TO_KG_M + math.pi * (0.622 * 25.4 / 2000) ** 2 * 1000,
    "one":  0.32 * LB_FT_TO_KG_M + math.pi * (1.049 * 25.4 / 2000) ** 2 * 1000,
}
VALVE_KG = 0.15        # est. — ½" PVC ball / check valve body (each)
CLIP_KG = 0.03         # est. — cushioned P-clip + screws (the ply block is counted as ply)
FITTINGS_FRAC = 0.10   # est. — elbows / tees / adapters, as a share of the pipe mass
BOX_X0 = PROC_TRAY_X_R + 12   # 4641 — the corridor starts past the tray's right edge
CORRIDOR_PUMPS = 4     # P-01 / P-02 / P-03 / P-05 (P-04 is on the pinhole-wall skid)

_CACHE = None


_VALVE = re.compile(r"^(BV-\d+|CV-\d+|X1 one-way valve)")


def _points_only():
    """Stands in for src/cad/kernel.py: a box is its two corners, a bought item the point it is placed at, anything else its first box or nothing."""
    k = types.ModuleType("kernel")
    k.box = lambda x, y, z, w, d, h: ((x, y, z), (x + w, y + d, z + h))
    k.place = lambda body, m, about, to: (to, to)
    k.bounds = lambda body: body
    k.__getattr__ = lambda name: lambda *a, **kw: a[0] if a and isinstance(a[0], tuple) and len(a[0]) == 2 else None
    return k


def _capture():
    """→ (the corridor's sizes, [(line, points, radius)], [(clip, x, yd)], [(valve, x, yd)])."""
    ours = lambda: [n for n, m in list(sys.modules.items()) if n == "kernel" or os.path.basename(os.path.dirname(os.path.abspath(getattr(m, "__file__", None) or ""))) == "cad"]
    aside = {n: sys.modules.pop(n) for n in ours()}      # the caller may have them loaded on the real kernel
    sys.modules["kernel"] = _points_only()
    try:
        import corridor_at
        import water_clips_def
        import water_kit_def
        import water_lines_def
        lines = {id(p.line): p.line for p in water_lines_def.build() if p.line}.values()
        clips = [(p.name, *p.solid[0][:2]) for p in water_clips_def.build() if p.reg.startswith("pipe-support-clips")]
        valves = {m[1]: p.solid[0] for p in water_kit_def.build() if p.solid and (m := _VALVE.match(p.name))}
    finally:                                             # nothing built on the stand-in stays loaded
        for n in ours():
            del sys.modules[n]
        sys.modules.update(aside)
    return corridor_at, [(q.name, q.pts, q.od / 2) for q in lines], clips, [(n, *at[:2]) for n, at in valves.items()]


def _in_box(cwp, x, yd):
    return x >= BOX_X0 and cwp.YD_NEAR - 60 <= yd <= cwp.YD_FAR + 60


def _clipped_len(cwp, a, b):
    """Length of segment a→b inside the corridor box (X ≥ BOX_X0, Yd in the corridor ± a clip lane)."""
    n = 40
    inside = 0
    for i in range(n):
        t = (i + 0.5) / n
        x, yd = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        inside += _in_box(cwp, x, yd)
    return math.dist(a, b) * inside / n


def corridor_panel_mass() -> dict:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    cwp, runs, clips, valves = _capture()
    t = cwp.EQT / 1000.0
    rho = PLY_RHO_KG_M3

    def board(w, h):
        return w * h * 1e-6 * t * rho

    prof = cwp.spine_profile()
    spine_a = abs(sum(prof[i][0] * prof[i - 1][1] - prof[i - 1][0] * prof[i][1]
                      for i in range(len(prof)))) / 2
    ply = {
        "rear backing board": board(cwp.YW_CUT, cwp.PH_CUT),
        "drain-riser spines": spine_a * 1e-6 * t * rho
                              + board(cwp.LOW_SPINE_X[1] - cwp.LOW_SPINE_X[0], cwp.LOW_SPINE_Z[1] - cwp.LOW_SPINE_Z[0])
                              + len(cwp.LOW_SPINE_CLEAT_Z + cwp.UP_SPINE_CLEAT_Z) * board(cwp.SPINE_CLEAT_W, 100),
        "pump-mount shirt": board(cwp.YW_CUT, cwp.PANEL_TOP_Z - cwp.SHIRT_Z0),
        "shirt standoff cleats": board(cwp.SHIRT_CLEAT_W, cwp.SHIRT_CLEAT_N * cwp.SHIRT_CLEAT_H),
        "pump-run side boards": sum(board(cwp.BW_CUT, z1 - z0) for z0, z1 in
                                    (cwp.SB_FAR_Z, cwp.SB_NEAR_Z, cwp.SB_NEAR_UP_Z))
                                - board(cwp.SB_NEAR_NOTCH[1] - cwp.SB_NEAR_NOTCH[0], cwp.SB_NEAR_NOTCH[3] - cwp.SB_NEAR_NOTCH[2])
                                - board(cwp.SB_FAR_NOTCH[1] - cwp.SB_FAR_NOTCH[0], cwp.SB_FAR_NOTCH[3] - cwp.SB_FAR_NOTCH[2]),
        "mouth spine + cleat": board(cwp.MOUTH_SPINE_X[1] - cwp.MOUTH_SPINE_X[0], cwp.MOUTH_SPINE_Z[1] - cwp.MOUTH_SPINE_Z[0])
                               + board(*cwp.MOUTH_CLEAT),
    }
    pipe_m = {"half": 0.0, "one": 0.0}
    for _, wps, r in runs:
        size = "one" if r >= 14 else "half"
        pipe_m[size] += sum(_clipped_len(cwp, a, b) for a, b in zip(wps, wps[1:])) / 1000.0
    pipe = sum(PIPE_KG_M[s] * m for s, m in pipe_m.items())
    n_clip = sum(_in_box(cwp, x, y) for _, x, y in clips)
    n_valve = sum(_in_box(cwp, x, y) for _, x, y in valves)
    parts = {
        **{f"ply — {k}": v for k, v in ply.items()},
        f"pumps ({CORRIDOR_PUMPS}× Shurflo 2088, {PUMP_KG}kg)": CORRIDOR_PUMPS * PUMP_KG,
        "ACC-01 accumulator + water": ACC_KG + ACC_L,
        f"pipe, water-filled (½\" {pipe_m['half']:.1f}m, 1\" {pipe_m['one']:.1f}m)": pipe,
        f"fittings (est. {FITTINGS_FRAC:.0%} of pipe)": FITTINGS_FRAC * pipe,
        f"valves ({n_valve}× est. {VALVE_KG}kg)": n_valve * VALVE_KG,
        f"P-clips ({n_clip}× est. {CLIP_KG}kg)": n_clip * CLIP_KG,
    }
    _CACHE = {"parts": parts, "total": sum(parts.values())}
    return _CACHE


if __name__ == "__main__":
    m = corridor_panel_mass()
    for k, v in m["parts"].items():
        print(f"  {k:<52s} {v:6.2f} kg")
    print(f"  {'TOTAL':<52s} {m['total']:6.2f} kg")
