# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""drum_sheets.py — the light trap's 13 sheets, from drum_def.py."""
import drum_def as D
import drum_sheets_a as A
import drum_sheets_b as B

GENERATOR = "generate_lighttrap_diagram.py"
SHEETS = {f"lighttrap-sheet{n}.png": lambda f=f: f(*D.build()) for n, f in sorted((A.SHEETS | B.SHEETS).items())}
