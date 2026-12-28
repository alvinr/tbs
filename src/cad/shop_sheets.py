# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""shop_sheets.py — which 2D sheets are black and white. A sheet a shop makes a part or a weldment from is; a sheet that shows how parts fit together
(section, arrangement, elevation) is in color; a mixed sheet goes view by view. Every sheet stands in one of the three groups, or `sheets.py` faults it.
"""

SHOP = """
pinhole-disc-holder-sheet1 pinhole-disc-holder-sheet2 pinhole-disc-holder-sheet3 pinhole-disc-holder-sheet4 pinhole-disc-holder-sheet5
film-plane-f2 film-plane-f3 film-plane-f4 film-plane-f5 film-plane-f6 film-plane-f7 film-plane-f8 film-plane-f9 film-plane-f10 film-plane-f11 film-plane-f12
shelf-sheet4 shelf-sheet5
lighttrap-sheet2 lighttrap-sheet3 lighttrap-sheet6
hingepanel-sheet6 hingepanel-sheet8 hingepanel-sheet9 hingepanel-sheet11 hingepanel-sheet18 hingepanel-sheet19 hingepanel-sheet20
walkway-sheet9 walkway-sheet10 plywood-cutsheets-sheet2 plywood-cutsheets-sheet3 support-detail-sheet3 grp-cutplan
spray-bar-sheet10 spray-bar-sheet11 spray-bar-sheet12 spray-bar-sheet13 spray-bar-sheet14
ibc-frame-sheet5 ibc-frame-sheet6 ibc-frame-sheet8 ibc-frame-sheet9 ibc-plate-schedule-sheet1 ibc-plate-schedule-sheet2 ibc-plate-schedule-sheet3
electrical-sheet13 electrical-sheet14
ventilation-sheet4 ventilation-sheet5 ventilation-sheet6
""".split()

MIXED = {                                                   # sheet: its black and white views, by the name in s.view(shop=…)
    "lighttrap-sheet4": {"developed rim"},
    "lighttrap-sheet8": {"elevation", "plan", "frame member", "mount plate"},
    "hingepanel-sheet14": {"elevation", "bracket and welds", "end plate"},
    "spray-bar-sheet9": {"stations", "left end"},
    "walkway-sheet3": {"cranked beam"},
    "electrical-sheet10": {"fascia", "far lip", "box floor", "box top", "contactor block", "battery shelf", "box back"},
    "electrical-sheet11": {"cross-member", "shelf-side lip", "far lip"},
    "electrical-sheet12": {"pocket blank", "collar blank", "screen blank"},
}

COLOR = """
image-coverage
film-plane-e1 film-plane-e2 film-plane-e3 film-plane-e5 film-plane-e6 film-plane-e7 film-plane-e8 film-plane-e9 film-plane-muslin-magnet-layout
shelf-sheet1 shelf-sheet2 shelf-sheet3
lighttrap-sheet1 lighttrap-sheet5 lighttrap-sheet7 lighttrap-sheet9 lighttrap-sheet10 lighttrap-sheet11 lighttrap-sheet12 lighttrap-sheet13
hingepanel-sheet1 hingepanel-sheet2 hingepanel-sheet3 hingepanel-sheet4 hingepanel-sheet5 hingepanel-sheet7 hingepanel-sheet10 hingepanel-sheet12
hingepanel-sheet13 hingepanel-sheet15 hingepanel-sheet16 hingepanel-sheet17
walkway-sheet1 walkway-sheet2 walkway-sheet4 walkway-sheet5 walkway-sheet6 walkway-sheet7 walkway-sheet8
walkway-sections-sheet1 walkway-sections-sheet2 walkway-sections-sheet3 walkway-sections-sheet4 walkway-sections-sheet5 walkway-sections-sheet6
support-detail-sheet1 support-detail-sheet2
spray-bar-sheet1 spray-bar-sheet2 spray-bar-sheet3 spray-bar-sheet4 spray-bar-sheet5 spray-bar-sheet6 spray-bar-sheet7 spray-bar-sheet8
tray-slope-sheet1 tray-slope-sheet2 tray-slope-sheet3 tray-slope-sheet4
ibc-frame-sheet1 ibc-frame-sheet2 ibc-frame-sheet3 ibc-frame-sheet4
ibc-stacking-sheet1 ibc-stacking-sheet2 ibc-stacking-sheet3 ibc-stacking-sheet4 ibc-stacking-sheet5 ibc-stacking-sheet6
electrical-sheet2 electrical-sheet3 electrical-sheet4 electrical-sheet5 electrical-sheet6 electrical-sheet8 electrical-sheet9 pinhole-wall-elevation
ventilation-sheet1 ventilation-sheet2 ventilation-sheet3
assembly-fab-sheet1 assembly-fab-sheet2 assembly-overview-fp assembly-overview-plan assembly-overview container-floorplan floor-anchor-map line-of-sight
mini-tbs-sheet1 water-system-sheet2 water-system-sheet3 water-system-sheet4 panel-layout panel-spine-view-a panel-spine-view-b pinhole-panel
""".split()


def faults(png, s):
    n = png.removesuffix(".png")
    if sum(n in g for g in (SHOP, MIXED, COLOR)) != 1:
        return [f"{n}: black and white or color? It has to stand in one group of shop_sheets.py"]
    want, got = MIXED.get(n, set()), {v.shop for v in s.views if v.shop}
    if s.MONO != (n in SHOP):
        return ["a shop's sheet in color" if n in SHOP else "an assembly sheet in black and white"]
    return [f"view '{q}' should be black and white" for q in want - got] + [f"view '{q}' is black and white, and not in shop_sheets.py" for q in got - want]
