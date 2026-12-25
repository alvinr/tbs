# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spray_sheets.py — every sheet of the spray bar and the processing tray, by today's file names.

generate_tray_research.py's two sheets stay as authored: they document a welded polypropylene tray that was evaluated and not
adopted, so no part of the built tray is drawn on them.
"""
import spray_sheets_a as A
import spray_sheets_b as B
import spray_sheets_c as C

GENERATOR = ["generate_spray_bar_diagram.py", "generate_tray_slope_diagram.py"]
SHEETS = A.SHEETS | B.SHEETS | C.SHEETS
