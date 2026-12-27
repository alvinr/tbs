# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""lighttrap_labels.py — the light trap model's labels."""
from tbs_constants import (CARGO_DOOR_FOLD_YD, CARGO_DOOR_LEAF_T, CONTAINER_DOOR_END_X, C_HGT, DOOR_OPENING_W)

# ── "Labeled" scene callouts (project rule: every .skp gets a Labeled scene) ──
# (top-level component instance name, text, leader Δx, Δy, Δz mm). Δy pulls a
# callout OUT toward the viewer (camera looks from −X/−Y); keep Δz modest.
LIGHTTRAP_LABELS = [
    ("Fixed Door Frame",                "DOOR FRAME",                    -500, -200,  800),
    ("Panel Swing",                     "HINGE PANEL\n(swings 56° for transport)", 550, -100, 1250),
    ("Processing Tray (partial)",       "PROCESSING TRAY",                950,  500,  300),
]

# Point-anchored (x,y,z,text,Δx,Δy,Δz), or (part name,text,Δx,Δy,Δz) for a tip on that part. Used for parts nested in a DC (drum, Fan B)
# AND for components whose bounds-CENTRE lands between paired parts (walkways) or off
# the rail (film-plane rails) — anchor on the actual near member.
LIGHTTRAP_POINT_LABELS = [
    (-400, 1181, 1700, "LIGHT-TRAP DRUM\n(revolving door)", -750,    0,  650),
    ( 150,  365,  700, "FAN B (intake)",                    -200, -650, 1000),
    ( 175, 2287, 1600, "PIVOT POST Ø89 CHS\n(= film far-left post)", 550, -200, 700),  # the swing axis
    (CONTAINER_DOOR_END_X + DOOR_OPENING_W / 4, CARGO_DOOR_FOLD_YD - CARGO_DOOR_LEAF_T, C_HGT / 2, "CARGO DOORS",     -100, -1000,  150),   # mid open near leaf (the DC swings it open after the labels are drawn)
    ("Walkway Near (partial)", "WALKWAYS",                   250, -750,  900),
    ("U-rail REMOVABLE (out for transport) web TL", "FILM-PLANE RAILS\n(left pair removable)", 1400, 0, 300),
    ("Stay inside plate", "TRANSPORT STAY anchor\n(bolted plates; rod→wall when swung)", 300, -300, 700),
]
