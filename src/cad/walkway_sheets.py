# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets.py — the walkway's sheets, by the names of today's PNGs.

plywood-cutsheets-sheet1 is a schedule table with no part drawn on it, so its authored version stays."""
import walkway_sheets_a as a
import walkway_sheets_b as b
import walkway_sheets_c as c
import walkway_sheets_d as d
import walkway_sheets_e as e
import walkway_sheets_f as f
import walkway_sheets_g as g
import walkway_sheets_h as h
import walkway_sheets_i as i
import walkway_sheets_j as j
import walkway_sheets_k as k

GENERATOR = ["generate_walkway_diagram.py", "generate_walkway_sections.py", "generate_grp_cutplan.py", "generate_support_detail.py", "generate_plywood_cutsheets.py"]
SHEETS = {"walkway-sheet1.png": a.sheet1, "walkway-sheet2.png": a.sheet2, "walkway-sheet3.png": b.sheet3, "walkway-sheet4.png": b.sheet4,
          "walkway-sheet5.png": b.sheet5, "walkway-sheet6.png": c.sheet6, "walkway-sheet7.png": c.sheet7, "walkway-sheet8.png": d.sheet8,
          "walkway-sheet9.png": d.sheet9, "walkway-sheet10.png": e.sheet10, "walkway-sheet11.png": j.sheet11, "walkway-sheet12.png": j.sheet12,
          "walkway-sections-sheet1.png": f.sheet1, "walkway-sections-sheet2.png": f.sheet2, "walkway-sections-sheet3.png": f.sheet3, "walkway-sections-sheet4.png": g.sheet4,
          "walkway-sections-sheet5.png": f.sheet5, "walkway-sections-sheet6.png": g.sheet6,
          "grp-cutplan.png": h.cutplan, "plywood-cutsheets-sheet2.png": h.ply2, "plywood-cutsheets-sheet3.png": h.ply3,
          "support-detail-sheet1.png": i.sheet1, "support-detail-sheet2.png": i.sheet2, "support-detail-sheet3.png": i.sheet3, "support-detail-sheet4.png": k.sheet4, "support-detail-sheet5.png": k.sheet5}
