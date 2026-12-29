# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""mini_web.py — the TBS-002 classroom camera's 3D model: two see-through boxes, three flaps that turn on a click, and the light cone.
The boxes' side walls are left out, so the inside shows."""
import kernel as K
import mini_def as D
import mini_tbs_constants as m
from part import Part
from webmodel import Model, pick

TAGS = ["Boxes", "Pinhole", "Shutter", "Film Panel", "Prep Top Flaps", "Light Cone", "Labels"]
WALL, INNER, TOP = 0.16, 0.45, 0.144                          # how far each kind of cardboard is see-through
CONE_GAP = 6                                                  # the light cone's edge stays this far inside the floor and the top


def light():
    """What the pinhole throws on the paper, and a dot that shows where the pinhole is."""
    far, r = m.BOX_D - m.WALL_T - 1, m.BOX_H / 2 - CONE_GAP
    at = lambda x: (x, D.CY, D.PZ)                            # noqa: E731
    return (Part("pinhole-dot", f"Pinhole Ø{m.PH_D}mm", K.rod(at(-2), (1, 0, 0), 3, 6), None, "", "#CC6600", make="context"),
            Part("light-cone", "Light cone", K.cone(at(0), (1, 0, 0), 0, r, far), None, "", "#4A90D9", make="context", alpha=0.18))


def model():
    M = Model("TBS-002", TAGS)
    P, _ = D.build(local=True)
    of = lambda keys: pick(P, (), keys)[0]                    # noqa: E731
    dot, cone = light()
    boxes = "Cardboard boxes (ghost)"
    M.add(boxes, "Boxes", of("cam-floor|prep-floor|cam-front"), alpha=WALL)
    M.add(boxes, "Boxes", of("liner"))
    M.add("Junction walls (panel frame)", "Boxes", of("cam-back|prep-front"), alpha=INNER)
    M.add("Camera-box top (taped shut)", "Boxes", of("cam-top"), alpha=TOP)
    M.add("Camera-box top (taped shut)", "Boxes", of("seam-tape"), alpha=0.85)
    M.add("End wall + arm sleeves", "Boxes", of("prep-end"), alpha=WALL)
    M.add("End wall + arm sleeves", "Boxes", of("sleeve-|arm-tape|band-"), alpha=0.9)
    M.add("Box-join tape", "Boxes", of("join-|hinge-tape"), alpha=0.9)
    M.add("Pinhole", "Pinhole", [*of("plate"), dot])

    (shutter, _, up), (fold, _, down), (near, _, turn), (far, _, back) = (D.HINGE[k] for k in ("shutter", "panel", "top-near", "top-far"))
    M.hinge("Shutter", shutter, {"_name": "Shutter", "lift": 1.0, "roty": 0.0, "_roty_formula": f"{up}*lift", "onclick": 'ANIMATE("lift", 0, 1)'})
    M.add("Shutter", "Shutter", of("shutter"))
    M.hinge("Film-plane panel", fold, {"_name": "FilmPanel", "fold": 0.0, "roty": 0.0, "_roty_formula": f"{down}*fold", "onclick": 'ANIMATE("fold", 0, 1)'})
    M.add("Film-plane panel", "Film Panel", of("panel-"))
    flaps = "Prep top flaps"
    M.hinge(flaps, near, {"_name": "PrepTopFlaps", "open": 0.0, "onclick": 'ANIMATE("open", 0, 1)'})
    for side, key, at, deg in (("near", "Near", near, turn), ("far", "Far", far, back)):
        name = f"Prep top flap ({side})"
        M.hinge(name, [a - b for a, b in zip(at, near)], {"_name": f"PrepTopFlap{key}", "rotx": 0.0, "_rotx_formula": f"{deg}*PrepTopFlaps!open"}, flaps)
        M.add(name, "Prep Top Flaps", of(f"top-{side}"), top=flaps)
    M.add("Light cone", "Light Cone", [cone])

    whole = [q for q in TAGS if q != "Labels"]
    eye, at = M.iso((-0.4, -0.8, 0.45))
    M.scene("Assembled", whole, eye, at, fit="all", zoom=0.92)
    M.scene("No light cone", [q for q in whole if q != "Light Cone"], eye, at, fit="all", zoom=0.92)
    M.scene("Labeled", TAGS, eye, at, fit="all", zoom=0.8)

    say = lambda at, text, lead: M.label(at, text, lead, "Labels")                # noqa: E731
    say((1, D.CY, D.PZ + 25), f"PINHOLE  Ø{m.PH_D}mm  (f/{m.F_NO})", (-70, -110, 80))
    say((shutter[0] + 1, *shutter[1:]), "SHUTTER\n(double-click: lift to expose)", (-110, -140, 130))
    say((fold[0] - 2.5, fold[1], fold[2] + m.PANEL_H), "FILM-PLANE PANEL\n(double-click: fold down / up)", (40, -150, 120))
    say((m.BOX_D + m.PREP_D / 2, D.CY, m.BOX_H), "PREP-BOX TOP FLAPS\n(flaps-up; double-click: open to extract)", (110, -120, 140))
    say(((m.TOTAL_D - m.WALL_T) / 2, D.CY, m.BOX_H), "TWO CARDBOARD BOXES\n(joined with grey tape)", (-90, 150, 190))
    say((m.TOTAL_D + D.SLEEVE_L, D.ARMS[0], m.BOX_H / 2), "ARM SLEEVES\n(coat in the dark)", (130, -90, 90))
    say((m.BOX_D / 2, D.CY, D.PZ), "LIGHT CONE\n(pinhole → paper)", (-40, -150, 60))
    say((m.BOX_D, D.CY, -m.WALL_T), "GREY TAPE\n(joins the boxes)", (-50, 130, -80))
    return M.done()
