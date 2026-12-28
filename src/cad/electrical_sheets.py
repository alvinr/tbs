# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets.py — the electrical system's sheets that show made parts and where they mount, from electrical_def.py."""
import electrical_sheets_a as A
import electrical_sheets_b as B
import electrical_sheets_c as C
import electrical_sheets_d as F
import electrical_sheets_e as G
import electrical_sheets_h as H
import electrical_sheets_k as K

GENERATOR = ["generate_electrical_diagram.py", "generate_pinhole_wall_elevation.py"]
SHEETS = {**A.SHEETS, **B.SHEETS, **C.SHEETS, **F.SHEETS, **G.SHEETS, **H.SHEETS, **K.SHEETS}
