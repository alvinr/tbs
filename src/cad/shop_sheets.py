# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""shop_sheets.py — which 2D sheets are black and white. The test, view by view: a view or a section of one part or one weldment to be made, with its
dimensions, is black and white; a section that cuts through two or more parts to show how they fit (bolts, screws, sleeves, seals, mating parts) is in
color, hatched, so it still reads in a black and white print. A sheet of shop views only is in SHOP, one with none in COLOR, one with both in MIXED with
its black and white views named. A section that does both, with a part's own cutting dimensions on it, stays black and white. Every sheet stands in one
of the three groups, or `sheets.py` faults it.
"""

SHOP = """
pinhole-disc-holder-sheet2 pinhole-disc-holder-sheet5 pinhole-disc-holder-sheet7
film-plane-f4 film-plane-f5 film-plane-f6 film-plane-f7 film-plane-f9 film-plane-f10 film-plane-f11 film-plane-f12
shelf-sheet5
lighttrap-sheet2 lighttrap-sheet14
hingepanel-sheet6 hingepanel-sheet8 hingepanel-sheet9 hingepanel-sheet21 hingepanel-sheet22 hingepanel-sheet23
walkway-sheet9 walkway-sheet11 walkway-sheet12 plywood-cutsheets-sheet2 plywood-cutsheets-sheet3 support-detail-sheet3 support-detail-sheet4 support-detail-sheet5 grp-cutplan
spray-bar-sheet10 spray-bar-sheet12 spray-bar-sheet13
ibc-frame-sheet6 ibc-frame-sheet9 ibc-plate-schedule-sheet1 ibc-stacking-sheet7
electrical-sheet8 electrical-sheet13 electrical-sheet14
ventilation-sheet4 ventilation-sheet6 ventilation-sheet7
""".split()

MIXED = {                                                   # sheet: its black and white views, by the name in s.view(shop=…)
    "film-plane-f2": {"BR rail", "TR rail", "TL removable", "TL stub", "detail N", "detail F", "detail K", "stop face", "stop plan"},
    "film-plane-f3": {"LOAD axle", "KEEPER axle", "LOAD roller", "KEEPER roller", "C1", "C2", "C3 end", "C3 face", "carriage plate", "guide bracket"},
    "film-plane-f8": {"frame", "corner", "member section"},
    "shelf-sheet4": {"top view"},
    "lighttrap-sheet3": {"flat pattern"},
    "lighttrap-sheet6": {"ring-seat", "ring-seat section", "collar", "collar section", "cap-top", "cap-bot", "stub-top section", "stub-top face",
                         "stub-bot section"},
    "hingepanel-sheet11": {"board", "nut pocket"},
    "hingepanel-sheet18": {"detail A", "detail B face", "detail B plan", "detail C", "detail C edge", "detail D", "detail D side", "detail F elevation",
                           "detail F cap"},
    "hingepanel-sheet19": {"elevation", "top corner"},
    "hingepanel-sheet20": {"NEAR corner", "FAR corner", "fitting 1 to 3", "fitting 4 and 5"},
    "walkway-sheet10": {"standard plate", "wide plate", "foot plates", "top plates", "gusset blanks", "rib blank", "cleat plate"},
    "spray-bar-sheet11": {"plan", "section A-A"},
    "spray-bar-sheet14": {"arm tube", "arm tube end", "adapter"},
    "ibc-frame-sheet5": {"view A", "plan", "end plate"},
    "ibc-frame-sheet8": {"detail A", "near bar", "detail B"},
    "ibc-plate-schedule-sheet2": {"bc-fp-n-3 right", "plate 5 end", "rpb-n-2 left", "plate 6 end", "sp-angle far", "sp-angle left"},
    "ibc-plate-schedule-sheet3": {"plate 7 end", "wh-fp-f-3 right", "ribbon top", "ribbon far", "sub top", "dr-plate-1 right", "dr-back-1 right"},
    "ventilation-sheet5": {"section A-A", "front"},
    "lighttrap-sheet4": {"developed rim"},
    "lighttrap-sheet8": {"elevation", "plan", "frame member", "mount plate"},
    "hingepanel-sheet14": {"elevation", "bracket and welds", "end plate", "bracket block"},
    "spray-bar-sheet9": {"stations", "left end"},
    "walkway-sheet3": {"cranked beam"},
    "electrical-sheet9": {"face", "flange", "wall-top", "pan side", "hood-back", "hood-top", "hood-left", "hood-right", "inlet plate", "blank"},
    "electrical-sheet10": {"fascia", "far lip", "box floor", "box top", "contactor block", "battery shelf", "box back"},
    "electrical-sheet11": {"cross-member", "shelf-side lip", "far lip"},
    "electrical-sheet12": {"pocket blank", "collar blank", "screen blank"},
}

COLOR = """
image-coverage
pinhole-disc-holder-sheet1 pinhole-disc-holder-sheet3 pinhole-disc-holder-sheet4 pinhole-disc-holder-sheet6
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
electrical-sheet2 electrical-sheet3 electrical-sheet4 electrical-sheet5 electrical-sheet6 pinhole-wall-elevation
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
