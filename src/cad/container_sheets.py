# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_sheets.py — the drawings of the whole container, as views of the assembled parts (container_all.py)."""
from container_sheets_a import far_side, film_side, door_end
from container_sheets_b import end_view, floor_plan, long_section, sight
from container_sheets_c import anchor_map                   

GENERATOR = ["generate_assembly_overview.py", "generate_assembly_fabrication.py", "generate_floorplan_diagram.py", "generate_floor_anchor_map.py", "generate_line_of_sight.py"]
SHEETS = {"assembly-overview.png": far_side, "assembly-overview-fp.png": film_side, "assembly-overview-plan.png": door_end,
          "assembly-fab-sheet1.png": long_section, "assembly-fab-sheet2.png": end_view, "container-floorplan.png": floor_plan,
          "floor-anchor-map.png": anchor_map, "line-of-sight.png": sight}
