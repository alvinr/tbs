# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_web.py — the pinhole disc holder's 3D model: every part on its own tag, and the parts that move on a click: the
retaining ring, which pulls out, and outside the wall the shutter's transport screw and the dark slide, which lifts out of its frame."""
import disc_def as D
import tbs_constants as t
from webmodel import Model, pick

TAGS = ["Plate", "Gasket", "Washer", "Disc", "Ring", "Ring screws", "Wall", "Shutter", "Dark slide", "Labels", "Ring label", "Shutter labels"]
HOLDER, OUTSIDE = TAGS[:6], TAGS[6:9]
LIFT = t.PSH_LIFT + 60.0                                     # how far the dark slide lifts: clear of its frame
OUT, SCREW = 60.0, "Shutter transport screw"
PULL = 250.0                                                  # how far the ring pulls out
FACE = D.CAR1 + t.PDH_RING_T                                  # the ring's camera face


def model():
    m = Model("Pinhole Disc Holder", TAGS)
    P, J = D.build()
    for comp, tag, keys in (("ICP-01 Front plate", "Plate", "plate-"), ("Adapter gasket", "Gasket", "gasket"), ("Neoprene washer", "Washer", "washer"), ("ICP-02 Disc", "Disc", "carrier|shim")):
        m.add(comp, tag, *pick(P, J, keys), D.RHO)
    ring = "ICP-03 Retainer (double-click: pull out)"
    m.hinge(ring, (0, 0, 0), {"_name": "RetainerPull", "pull": 0.0, "onclick": 'ANIMATE("pull", 0, 1)'})
    m.hinge("Retainer slider", (0, 0, 0), {"_name": "RetainerSlider", "drive": 0.0, "y": 0.0, "_drive_formula": "RetainerPull!pull", "_y_formula": f"drive * {PULL}"}, ring)
    m.add("Retainer slider", "Ring", *pick(P, J, "ring"), D.RHO, top=ring)
    eye, at = m.iso((-0.5, 0.8, 0.35))
    m.add("Container wall", "Wall", *pick(P, J, "wall$"), D.RHO)
    m.add("Wall adapter and shutter frame", "Shutter", *pick(P, J, "adapter$|shutter-(?!slide)"), D.RHO)
    slide = "Dark slide (double-click: lift out)"
    m.hinge(slide, (0, 0, 0), {"_name": "SlideLift", "lift": 0.0, "onclick": 'ANIMATE("lift", 0, 1)'})
    m.hinge("Dark slide in its groove", (0, 0, 0), {"_name": "SlideRun", "drive": 0.0, "z": 0.0, "_drive_formula": "SlideLift!lift", "_z_formula": f"drive * {LIFT}"}, slide)
    m.add("Dark slide in its groove", "Dark slide", *pick(P, [j for j in J if j.name != SCREW], "shutter-slide"), D.RHO, top=slide)
    screw = "Transport screw (double-click: take out)"
    m.hinge(screw, (0, 0, 0), {"_name": "ScrewOut", "out": 0.0, "onclick": 'ANIMATE("out", 0, 1)'})
    m.hinge("Transport screw run", (0, 0, 0), {"_name": "ScrewRun", "drive": 0.0, "y": 0.0, "_drive_formula": "ScrewOut!out", "_y_formula": f"drive * {-OUT}"}, screw)
    m.add("Transport screw run", "Dark slide", [], [j for j in J if j.name == SCREW], D.RHO, top=screw)
    for name, on, zoom in (("Assembled", [*HOLDER, "Ring label"], 0.92), ("Labeled", [*HOLDER, "Ring label", "Labels"], 0.8)):
        m.scene(name, on, eye, at, fit="all", zoom=zoom)
    out, mid = m.iso((-0.55, -0.8, 0.35))
    m.scene("Shutter from outside", [*HOLDER, *OUTSIDE, "Shutter labels"], out, mid, fit="all", zoom=0.8)
    m.scene("Shutter without the wall", [*HOLDER, *OUTSIDE[1:]], out, mid, fit="all", zoom=0.85)
    edge = t.PDH_RING_OD / 2
    m.label((edge, FACE, 0), f"DOUBLE-CLICK the ring — pulls out to reveal the Ø{t.PDH_DISC_OD} pinhole carrier, again to re-seat", (75, 45, -30), "Ring label", full=True)
    for at, text, lead in (((t.PDH_PLATE_OD / 2 - 15, 0, 0), "ICP-01 FRONT PLATE — Ø7in waterjet\nB 3/8in aperture + A 1/4in seat", (55, -20, 40)),
                           ((edge, FACE, 0), "ICP-03 RETAINING RING\n+ 4 flanged socket head screws", (60, 30, 40)),
                           ((0, D.CAR1, t.PDH_RING_ID / 2 - 4), "ICP-02 DISC — pinhole / lens\n(quick-change)", (0, 45, 70)),
                           ((0, 0, -t.PDH_APERTURE / 2), "Ø72 LIGHT APERTURE", (-70, -20, -50)),
                           ((0, -D.GT, -(t.PDH_GASKET_ID + t.PDH_PLATE_OD) / 4), "3/32in NEOPRENE GASKET\n(seals the plate to the wall adapter)", (-60, -30, -60))):
        m.label(at, text, lead, "Labels")
    for at, text, lead in (((t.PSH_SLIDE_W / 2 - 20, D.FRONT, t.PSH_SLIDE_Z1 - 20), "DOUBLE-CLICK the dark slide — lifts out to expose, again to close", (70, -60, 60)),
                           ((-t.PSH_FRAME_W / 2 + 8, D.FRONT, -60), "SHUTTER FRAME — two steel sheets,\ngroove between, felt behind the slide", (-60, -60, -40)),
                           ((0, D.FRONT, t.PSH_SCREW_Z), "TRANSPORT SCREW — double-click:\nout before the slide lifts", (-90, -60, 70))):
        m.label(at, text, lead, "Shutter labels")
    return m.done()
