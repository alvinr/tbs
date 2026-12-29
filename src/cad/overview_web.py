# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""overview_web.py — the 3D model of the whole camera: every system in the container on its own tag, one scene for each group of systems, and
the light's way from the pinhole to the film."""
import math

import electrical_at as em
import electrical_web
import film_web
import ibc_web
import lighttrap_web
import scenery_def as SC
import spraybar_web
import tbs_constants as t
import walkway_def as W
import walkway_web
import water_web
from container_parts import RHO, WATER, shown
from water_labels import LABEL_CONTEXT_POINTS, LABEL_POINTS
from webmodel import Model

# component → tag
SHOWN = {"Container Shell": "Shell", "Container Floor": "Shell Floor", "Container Far Wall": "Shell Far", "Walkways": "Walkways", "FP Combined Corner Plates": "Combined Plate", "Processing Tray": "Processing Tray",
         "Pinhole Assembly": "Pinhole", "Film Plane Mechanism": "Film Plane", "Panel & Pivot Axle": "Pivot Axle", "Light-Trap Door Frame": "Light Seal", "Light-Trap Bay": "Light Trap", "Light-Trap Cage": "Light Trap",
         "Light-Trap Drum": "Light Trap", "Cargo Doors": "Cargo Doors", "Spray Bar": "Spray Bar", "IBC Stack": "IBC Stack", "IBC Top Caps": "IBC Stack", "Corridor Frame (deep box)": "IBC Rack", "IBC Tote Restraint": "IBC Rack",
         **dict.fromkeys(WATER, "Plumbing Panel"), "Wall backing (ply)": "Plumbing Panel", "Corridor Plumbing": "Water Plumbing", "Ribbon Support Cross-beams": "Water Plumbing", "Corridor Drains + X-ports": "Water Hookups",
         "TAP-01 + Spray Supply": "Spray Bar", "Electrical": "Electrical", "EP External Wiring (PV + E-stop)": "EP Ext Wiring", "Corridor Pump Wiring (Cct C)": "Lighting", "Lighting & Wiring": "Lighting", "Fan Wiring": "Fan Wiring",
         "Solar Array": "Solar Array", "Evap Cooler & Duct": "Evap Cooler", "Fans A & B": "Fans", "Chemistry Shelf": "Shelf"}
GROUPS = {"Film Plane & Pinhole": ["Pinhole", "Optical Cone", "Image Cone", "Film Plane", "Combined Plate"],
          "Water Systems": ["Processing Tray", "Spray Bar", "Plumbing Panel", "IBC Stack", "IBC Rack", "Shelf", "Water Hookups", "Water Plumbing"],
          "Electrical Systems": ["Electrical", "Lighting", "Solar Array", "Fan Wiring", "EP Ext Wiring"],
          "Hinge Panel & Drum": ["Pivot Axle", "Light Trap", "Light Seal"],
          "Ventilation": ["Electrical", "Evap Cooler", "Fans", "Fan Wiring"],
          "Walkways": ["Walkways", "Combined Plate"]}
SYSTEMS = ["Shell", "Shell Floor", "Shell Far", "Walkways", "Processing Tray", "Pinhole", "Optical Cone", "Image Cone", "Film Plane", "Combined Plate", "Pivot Axle", "Spray Bar", "Plumbing Panel", "IBC Stack", "IBC Rack", "Light Trap",
           "Electrical", "Shelf", "Light Seal", "Lighting", "Evap Cooler", "Water Hookups", "Fans", "Water Plumbing", "Solar Array", "Fan Wiring", "EP Ext Wiring", "Cargo Doors"]
CLEAR = {"Container Shell": 0.2, "Container Far Wall": 0.2, "Cargo Doors": 0.25}      # what stands in the way of the view
own = "Labels {}".format                                      # a grouped scene's labels have a tag of their own, so that it names only what it shows
TAGS = [*SYSTEMS, "Labels", *map(own, GROUPS)]


def model(get=shown):
    m = Model("Overview", TAGS)
    for comp, tag in SHOWN.items():
        m.add(comp, tag, *get(comp), RHO, {W.REINF: "#B0B0B8"}, CLEAR.get(comp, 1.0))
    m.add("Optical Cone", "Optical Cone", SC.optical_cone())
    m.add("Image Cone", "Image Cone", SC.image_cone())

    size = (t.C_LEN, t.C_WID, t.C_HGT)
    at, d = [q / 2 for q in size], (-0.72, 0.7, 0.5)          # from the far wall's side, looking into the container
    eye = [c + 1.55 * math.hypot(*size) * q / math.hypot(*d) for c, q in zip(at, d)]
    whole = [q for q in SYSTEMS if q != "Image Cone"]
    m.scene("Overview", whole, eye, at)
    for name, tags in GROUPS.items():
        m.scene(name, [*tags, own(name)], eye, at)
    m.scene("Labeled", [*whole, "Labels"], eye, at)
    labels(m)
    return m.done()


def labels(m):
    """One label for each system in the labeled scene; in a grouped scene, the labels of that system's own model."""
    fans = {"FAN A\n(exhaust, IBC end)": ((em.LOADS["A"][0], t.FAN_A_YD, t.FAN_A_H), (400, 0, 450)), "FAN B\n(intake, door end)": ((275, t.FAN_B_YD, t.FAN_B_H - 20), (-820, -200, 80)),
            "EVAP COOLER": (m.middle_of("Evap Cooler"), (-300, -500, 500)), "CCT-E INVERTER\n12->120V AC (cooler)": (m.middle_of("Cct E Inverter"), (-430, -820, 480))}
    film = {f"PINHOLE  Ø{t.PH_D}mm": (m.middle_of("Pinhole shim"), (-140, -1120, 630)), "FILM PLANE\ntilt / swing": ((2399, t.FP_Y, 1200), (0, 600, 400))}
    every = film | fans | {
        "PROCESSING TRAY": (m.top_of("Processing Tray"), (-250, 0, 650)),
        "CORRIDOR PLUMBING PANEL": (m.middle_of("Pump P-02"), (520, 0, 820)),
        "IBC WATER STORAGE\n4x tote": (m.middle_of("IBC Blue #1 bottle"), (600, 0, 1300)),
        "LIGHT-TRAP DRUM\n(entry)": (m.middle_of("Top cap"), (-650, 0, 1050)),
        "ELECTRICAL PANEL": (m.middle_of("EP access panel"), (500, 0, 560)),
        "CHEMISTRY SHELF": (m.middle_of("Shelf board"), (-200, -850, 700)),
        "3-STAGE FILTER SKID": (m.middle_of("Filter F2 sump"), (-300, -750, 350)),
        "SOLAR ARRAY\n3× 200W (30° tilt)": (m.middle_of("Solar Panel 2"), (-200, -700, 700)),
        "BATTERY 1× 100Ah\n(2nd pack ghosted = plug-in)": (m.middle_of("Battery 1"), (-300, -600, 900)),
        "EMERGENCY E-STOP\n(external panel — kills all DC)": (m.middle_of("E-stop button"), (-550, -450, 350)),
        "INTERIOR E-STOP\n(EP face — parallel)": (m.middle_of("Interior E-stop button"), (360, -500, -180)),
        "WALKWAYS": ((2400, t.WALKWAY_W / 2, t.WALKWAY_H), (-200, -850, 750)),
        "SPRAY BAR": (m.middle_of("Spray beam"), (315, -1890, 910)),
        "PIVOT POST Ø89\n(panel swing axis)": ((t.PIVOT_X, t.PIVOT_YD, 1700), (500, -200, 600)),
        "12V DIST BLOCK\n(Cct C)": (m.middle_of("12V distribution block"), (300, 0, 450))}
    for rows, tag in ((every, "Labels"), (film, own("Film Plane & Pinhole")), (fans, own("Ventilation"))):
        for text, (at, lead) in rows.items():
            m.label(at, text, lead, tag)
    r = SC.CIRCLE_R
    m.label((t.PH_X, t.FP_Y, t.PH_H + r), f"IMAGE CIRCLE (cone) — Ø{2 * r:.0f}mm\ncircumscribes the film; the pinhole's full\nimage circle is larger + fades at its edge", (0, -300, 350), own("Film Plane & Pinhole"))
    film_web.labels(m, own("Film Plane & Pinhole"), less=("PINHOLE", "UPPER rails", "HORIZONTAL slide"))
    water_web.labels(m, own("Water Systems"), LABEL_POINTS + LABEL_CONTEXT_POINTS, less=("TO SPRAY BAR", "IBC-3 citric-acid", "S-03", "S-05", "12V DIST"))
    ibc_web.tote_labels(m, own("Water Systems"))
    spraybar_web.labels(m, own("Water Systems"))
    electrical_web.labels(m, own("Electrical Systems"), less=("EVAP COOLER",))
    lighttrap_web.labels(m, own("Hinge Panel & Drum"), less=("PROCESSING", "CARGO", "WALKWAYS", "FAN B", "FILM-PLANE RAILS"))
    walkway_web.labels(m, own("Walkways"), less=("PROCESSING",))
