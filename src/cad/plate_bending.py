#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""plate_bending.py — the walkway's exterior plates in bending between two folds of the wall. Needs scipy; about 20 seconds.

    python src/cad/plate_bending.py [--between 246]          # the clear distance between the folds, if the wall measures differently

300 lbf on a bracket's arm tip pulls the plate in at the upper bolts. The plate alone carries it (thin-plate elements); it rests on the flat
outer crests, which push but do not pull, and is held there by its WW4 stitches. Bolt holes and countersinks are cut out. The stress is the
von Mises mean over a patch one plate thickness across. walkway_load.REINF_SF carries the results.
"""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generators"))
import tbs_constants as t  # noqa: E402
import walkway_load as W  # noqa: E402

E, NU, STIFF = 200e3, 0.3, 1e7
TERMS = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (3, 1), (1, 3)]
BEND = E / 12 / (1 - NU ** 2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
P, HI, DX = t.CONTAINER_CORR_PITCH, t.WALKWAY_BRACKET_UPPER_BOLT_Z, t.WALKWAY_BRACKET_BOLT_DX
HOLE = 7.0                                                 # the M12 clearance hole on the grid (mm radius)
WASHER = 12.0                                              # the pull is spread over a ring out to here


def curvature(a, b):
    """The 12-term plate element a × b: its curvatures from its corner deflections and slopes, as a function of the point."""
    rows = []
    for x, y in ((0, 0), (a, 0), (a, b), (0, b)):
        rows += [[x ** i * y ** j for i, j in TERMS], [i * x ** max(i - 1, 0) * y ** j for i, j in TERMS], [j * x ** i * y ** max(j - 1, 0) for i, j in TERMS]]
    inv = np.linalg.inv(np.array(rows, float))
    return lambda x, y: np.array([[i * (i - 1) * x ** max(i - 2, 0) * y ** j for i, j in TERMS], [j * (j - 1) * x ** i * y ** max(j - 2, 0) for i, j in TERMS],
                                  [2 * i * j * x ** max(i - 1, 0) * y ** max(j - 1, 0) for i, j in TERMS]], float) @ inv


def stress(half, z0, z1, thick, bolts, crests, csk=0.0, h=2.5):
    """Highest patch stress (MPa) in a plate −half..half × z0..z1. bolts: (x, z, pull N); crests: (from, to) where it lies on the wall."""
    nx, nz = round(2 * half / h), round((z1 - z0) / h)
    X, Z = np.linspace(-half, half, nx + 1), np.linspace(z0, z1, nz + 1)
    hx, hz = X[1] - X[0], Z[1] - Z[0]
    B, g, w = curvature(hx, hz), np.array([-0.6 ** 0.5, 0, 0.6 ** 0.5]), np.array([5, 8, 5]) / 9
    one = sum(a * b * hx * hz / 4 * (lambda q: q.T @ BEND @ q)(B(hx * (p + 1) / 2, hz * (r + 1) / 2)) for p, a in zip(g, w) for r, b in zip(g, w))
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nx), np.arange(nz), indexing="ij"))
    node = lambda a, b: a * (nz + 1) + b
    quad = np.stack([node(i, j), node(i + 1, j), node(i + 1, j + 1), node(i, j + 1)], -1)
    cx, cz = (X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
    te, live = np.full(len(quad), float(thick)), np.ones(len(quad), bool)
    for x, z, _ in bolts:
        r = np.hypot(cx - x, cz - z)
        live &= r > HOLE
        if csk:
            te = np.where(r < csk / 2, np.maximum(thick - (csk / 2 - r), 1.0), te)
    dof, te, cx, cz = (3 * quad[:, :, None] + np.arange(3)).reshape(-1, 12)[live], te[live], cx[live], cz[live]
    N = 3 * (nx + 1) * (nz + 1)
    K = coo_matrix(((te[:, None, None] ** 3 * one).ravel(), (np.repeat(dof, 12, 1).ravel(), np.tile(dof, (1, 12)).ravel())), shape=(N, N)).tocsr()
    XX, ZZ, f = np.repeat(X, nz + 1), np.tile(Z, nx + 1), np.zeros(N)
    for x, z, pull in bolts:
        r = np.hypot(XX - x, ZZ - z)
        ring = np.flatnonzero((r >= HOLE - 0.1) & (r <= WASHER + 0.1))
        f[3 * ring] += pull / len(ring)
    rests, weld = np.zeros(len(XX), bool), np.zeros(len(XX), bool)
    for a, b in crests:
        rests |= (XX >= a - 0.01) & (XX <= b + 0.01)
        weld |= (abs(XX - (a + b) / 2) <= t.WALKWAY_WW4_STITCH_L / 2 + 0.1) & ((ZZ == Z[0]) | (ZZ == Z[-1]))
    free = np.zeros(N, bool)
    free[dof] = True
    free, touching = np.flatnonzero(free), rests.copy()
    for _ in range(60):
        spring, u = np.zeros(N), np.zeros(N)
        spring[3 * np.flatnonzero(touching | weld)] = STIFF
        u[free] = spsolve((K + diags(spring))[free][:, free].tocsc(), f[free])
        now = rests & (u[::3] > 0)
        if (now == touching).mean() > 0.9995:
            break
        touching = now
    s = -6 * te[:, None] * (u[dof] @ (BEND @ B(hx / 2, hz / 2)).T)
    vm = np.sqrt(s[:, 0] ** 2 + s[:, 1] ** 2 - s[:, 0] * s[:, 1] + 3 * s[:, 2] ** 2)
    return max(vm[(abs(cx - cx[q]) <= thick / 2) & (abs(cz - cz[q]) <= thick / 2)].mean() for q in np.argsort(vm)[-60:])


def case(name, thick, high, kinds, csk, between):
    lever = lambda lo: HI - lo
    pull = {"std": W.P_CONC * t.WALKWAY_ARM_REACH / lever(t.WALKWAY_BRACKET_BOLT_Z_LO),
            "wide": W.P_CONC * t.WALKWAY_ARM_REACH_WIDE / lever(t.WALKWAY_BRACKET_BOLT_Z_LO_WIDE)}
    late, n = (between - (P - t.CONTAINER_CORR_CREST)) / 2, len(kinds)       # how much further out each fold starts than drawn; the plate stays as cut
    half, c = (n * P + t.CONTAINER_CORR_CREST) / 2, t.CONTAINER_CORR_CREST / 2 - late
    crests = [(max(q - c, -half), min(q + c, half)) for q in ((i - n / 2) * P for i in range(n + 1))]
    crests[0], crests[-1] = (-half, crests[0][1]), (crests[-1][0], half)
    bolts = [(c + d, HI, pull[kd] / len(ds)) for i, kd in enumerate(kinds) for c in ((i - (n - 1) / 2) * P,)
             for ds in ((0,) if kd == "std" else (-DX, DX),) for d in ds]
    return name, W.FY / stress(half, t.WALKWAY_REINF_Z0, t.WALKWAY_REINF_Z0 + high, thick, bolts, crests, csk)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--between", type=float, default=P - t.CONTAINER_CORR_CREST, help="clear distance between two outer crests (mm)")
    between, csk = ap.parse_args().between, t.FASTENERS["91263A945"]["head_d"]
    kinds = (("std",), ("std", "std"), ("wide",), ("std", "wide"))
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(case, *key[:3], kd, csk if "door" in key[0] else 0, between) for key, kd in zip(W.REINF_SF, kinds)]
        for (key, listed), job in zip(W.REINF_SF.items(), jobs):
            name, sf = job.result()
            print(f"{name:48} safety factor {sf:.2f} on yield (walkway_load lists {listed})")


if __name__ == "__main__":
    main()
