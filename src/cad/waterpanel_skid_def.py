# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""waterpanel_skid_def.py — the pinhole-wall filter skid as the 3D view swaps it in; the parts are waterpanel_def's."""
import waterpanel_def as W
from part import RHO                                                        # noqa: F401  (the viewer reads RHO here)


def build():
    return W.skid()


SWAP = {"old": r"Wall backing \(18mm ply\)|Solar rest rail|Skid block back screw|Clip block back screw .*\(Skid|(SV-02 mounting|3W-DV-02 mounting|ACC-02 cradle) block|Filter F\d (standoff block|bracket ear)|Filter board wall stud",
        "anchor": ("Wall backing (18mm ply), half 1", "back-1"),
        "like": {"rail": "Solar rest rail", "Rest-rail": "Solar rest rail", "standoff-1": "Filter F1 standoff", "standoff-2": "Filter F2 standoff", "standoff-3": "Filter F3 standoff", "ear-1": "Filter F1 bracket ear",
                 "ear-2": "Filter F2 bracket ear", "ear-3": "Filter F3 bracket ear", "mount-1": "SV-02 mounting block", "mount-2": "3W-DV-02 mounting block", "mount-3": "ACC-02 cradle block",
                 "Skid block": "Skid block back screw", "Clip block": "Clip block back screw #8 × 2in (Skid", "Filter screw": "Filter F1 bracket ear"}}
