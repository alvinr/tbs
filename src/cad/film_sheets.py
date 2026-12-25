# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""film_sheets.py — the film-plane sheets, by the names of today's PNGs.

E4 (movement tables), E10 (the bar's load case, a force diagram) and F1 (build sequence + fastener schedule) draw no part, so
their authored versions stay."""
import film_sheets_a as a
import film_sheets_b as b
import film_sheets_c as c
import film_sheets_d as d
import film_sheets_e as e

GENERATOR = "generate_film_plane_mechanism.py"
SHEETS = {f"film-plane-{n}.png": getattr(m, n) for m, ns in ((e, "e1 e2 e3"), (a, "e7 e8 e9"), (b, "e5 e6"), (c, "f2 f3 f4"), (d, "f5 f6 f7 f8 f9 f10 f11 f12")) for n in ns.split()}
SHEETS["film-plane-muslin-magnet-layout.png"] = a.magnet_layout
