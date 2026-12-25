#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_sheets.py — the light-trap sheets generated from drum_def.py.

    python drum_sheets.py --out DIR [--only 1,4,9]

Prints every label that overlaps another, sits on the drawing without a backing, or leaves the page.
"""
import argparse
import os
import time
from concurrent.futures import ProcessPoolExecutor

import drum_def as D
import drum_sheets_a as A
import drum_sheets_b as B

SHEETS = A.SHEETS | B.SHEETS


def make(job):
    n, out = job
    t0 = time.time()
    s = SHEETS[n](*D.build())
    path = os.path.join(out, f"lighttrap-sheet{n}.png")
    bad = s.save(path)
    return n, time.time() - t0, path, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    todo = [int(q) for q in a.only.split(",") if q] or sorted(SHEETS)
    with ProcessPoolExecutor(4) as pool:
        for n, dt, path, bad in pool.map(make, [(n, a.out) for n in todo]):
            print(f"{path}  {dt:.0f}s  {len(bad)} label faults")
            for q in bad:
                print("   ", q)


if __name__ == "__main__":
    main()
