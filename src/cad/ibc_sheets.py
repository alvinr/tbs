# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_sheets.py — the IBC tote frame's drawings: nine frame sheets, three plate sheets and five stacking sheets, less the cut list."""
import ibc_sheets_a as A
import ibc_sheets_b as B
import ibc_sheets_p as P
import ibc_sheets_s as T

GENERATOR = ["generate_ibc_frame_drawing.py", "generate_ibc_plate_schedule.py", "generate_ibc_stacking_diagram.py"]
SHEETS = {f"ibc-frame-sheet{n}.png": getattr(m, f"sheet{n}") for m, ns in ((A, (1, 2, 3, 4, 5)), (B, (6, 8, 9))) for n in ns}
SHEETS |= {f"ibc-plate-schedule-sheet{n}.png": getattr(P, f"sheet{n}") for n in (1, 2, 3)}
SHEETS |= {f"ibc-stacking-sheet{n}.png": getattr(T, f"sheet{n}") for n in (1, 2, 3, 4, 5) if hasattr(T, f"sheet{n}")}
