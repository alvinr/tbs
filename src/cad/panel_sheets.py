# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""panel_sheets.py — the hinged panel's sheets, from panel_def.py; panel_sheets_a to _d draw them."""
import panel_sheets_a as A
import panel_sheets_b as B
import panel_sheets_c as C
import panel_sheets_d as E

GENERATOR = "generate_hingepanel_diagram.py"
SHEETS = {f"hingepanel-sheet{n}.png": getattr(m, f"sheet{n}") for m in (A, B, C, E) for n in range(1, 24) if hasattr(m, f"sheet{n}")}
