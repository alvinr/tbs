# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_web.py — the pinhole disc holder's 3D model: every part on its own tag, and the retaining ring, which pulls out on a click."""
import disc_def as D
import tbs_constants as t
from webmodel import Model, pick

TAGS = ["Plate", "Gasket", "Washer", "Disc", "Ring", "Star knobs", "Labels"]
PULL = 250.0                                                  # how far the ring pulls out
FACE = D.CAR1 + t.PDH_RING_T                                  # the ring's camera face


def model():
    m = Model("Pinhole Disc Holder", TAGS)
    P, J = D.build()
    P = [p for p in P if p.key not in ("wall", "adapter")]
    for comp, tag, keys in (("ICP-01 Front plate", "Plate", "plate-"), ("Adapter gasket", "Gasket", "gasket"), ("Neoprene washer", "Washer", "washer"), ("ICP-02 Disc", "Disc", "carrier|shim")):
        m.add(comp, tag, *pick(P, J, keys), D.RHO)
    ring = "ICP-03 Retainer (double-click: pull out)"
    m.hinge(ring, (0, 0, 0), {"_name": "RetainerPull", "pull": 0.0, "onclick": 'ANIMATE("pull", 0, 1)'})
    m.hinge("Retainer slider", (0, 0, 0), {"_name": "RetainerSlider", "drive": 0.0, "y": 0.0, "_drive_formula": "RetainerPull!pull", "_y_formula": f"drive * {PULL}"}, ring)
    m.add("Retainer slider", "Ring", *pick(P, J, "ring"), D.RHO, top=ring)
    eye, at = m.iso((-0.5, 0.8, 0.35))
    for name, on, zoom in (("Assembled", TAGS[:-1], 0.92), ("Labeled", TAGS, 0.8)):
        m.scene(name, on, eye, at, fit="all", zoom=zoom)
    edge = t.PDH_RING_OD / 2
    m.label((edge, FACE, 0), f"DOUBLE-CLICK the ring — pulls out to reveal the Ø{t.PDH_DISC_OD} pinhole carrier, again to re-seat", (75, 45, -30), "", full=True)
    for at, text, lead in (((t.PDH_PLATE_OD / 2 - 15, 0, 0), "ICP-01 FRONT PLATE — Ø7in waterjet\nB 3/8in aperture + A 1/4in seat", (55, -20, 40)),
                           ((edge, FACE, 0), "ICP-03 RETAINING RING\n+ 4 star knobs", (60, 30, 40)),
                           ((0, D.CAR1, t.PDH_RING_ID / 2 - 4), "ICP-02 DISC — pinhole / lens\n(quick-change)", (0, 45, 70)),
                           ((0, 0, -t.PDH_APERTURE / 2), "Ø72 LIGHT APERTURE", (-70, -20, -50)),
                           ((0, -D.GT, -(t.PDH_GASKET_ID + t.PDH_PLATE_OD) / 4), "3/32in NEOPRENE GASKET\n(seals the plate to the wall adapter)", (-60, -30, -60))):
        m.label(at, text, lead, "Labels")
    return m.done()
