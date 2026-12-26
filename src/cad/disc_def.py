# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_def.py — the pinhole disc holder, defined once: plates, gasket, washer, carrier, ring, wall-frame adapter and the wall it
is welded to, plus the lens board with a Copal shutter in it.

The optical axis is +Yd from the scene to the camera; Yd = 0 is the scene face of the aperture plate, as in the 3D model.
"""
import math

import kernel as K
import tbs_constants as t
from part import AL, RHO, ST, Joint, Part, build as _drilled                 # noqa: F401  (the viewer reads RHO here)

PT, PB, GT = t.PDH_PLATE_T, t.PDH_PLATE_B_T, t.PDH_GASKET_T_INST
CAR0 = PB + t.PDH_WASHER_T                                # carrier's scene face
CAR1 = CAR0 + t.PDH_DISC_T                                # its camera face, where the shim is and the ring bears
AD0 = -GT - t.PDH_ADAPT_T                                 # adapter's face on the wall
RUBBER = "#5A3020"


def disk(y, h, od, bore=0):
    body = K.rod((0, y, 0), (0, 1, 0), od / 2, h)
    return K.cut(body, K.rod((0, y - 1, 0), (0, 1, 0), bore / 2, h + 2)) if bore else body


def wall(half=139):
    """The corrugated sheet around the cut: the adapter lies on the inner flats, one of them centered on the pinhole."""
    s, d, web, out = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY
    a = t.CONTAINER_CORR_CREST / 2
    face = [(-half, AD0 - d + s), (-a - web, AD0 - d + s), (-a, AD0), (a, AD0), (a + web, AD0 - d + s), (half, AD0 - d + s)]
    skin = K.prism(face + [(x, y - s) for x, y in reversed(face)], -half, 2 * half)
    return K.cut(skin, K.rod((0, AD0 - d - 5, 0), (0, 1, 0), t.PDH_WALL_APT / 2, d + 10))


def holder(on_wall=True):
    P = []
    add = lambda *a, **k: P.append(Part(*a, **k))
    add("plate-b", "ICP-01B Aperture plate", disk(0, PB, t.PDH_PLATE_OD, t.PDH_APERTURE), "6061", "pdh-plate-stock", AL)
    add("plate-a", "ICP-01A Seat plate", disk(PB, t.PDH_PLATE_A_T, t.PDH_PLATE_OD, t.PDH_DISC_SEAT_D), "6061", "pdh-ring-stock", "#BAC4CE")
    add("gasket", "Adapter gasket", disk(-GT, GT, t.PDH_PLATE_OD, t.PDH_GASKET_ID), "neoprene", "pdh-gasket", RUBBER)
    add("washer", "Neoprene light-seal washer", disk(PB, t.PDH_WASHER_T, t.PDH_WASHER_OD, t.PDH_WASHER_ID), "neoprene", "pdh-washer", RUBBER)
    csk = K.cone((0, CAR0, 0), (0, 1, 0), t.PDH_CARRIER_CSK_D / 2, t.PDH_CARRIER_BORE / 2, t.PDH_DISC_T)
    add("carrier", "ICP-02 Pinhole carrier", K.cut(disk(CAR0, t.PDH_DISC_T, t.PDH_DISC_OD), csk), "6061", "pdh-pinhole-discs", "#9AA0A8")
    add("shim", "Pinhole shim", disk(CAR1, t.PDH_SHIM_T, t.PDH_SHIM_OD, t.PDH_PINHOLE_D), "stainless", "pdh-pinhole-discs", "#2A2A2A")
    add("ring", "ICP-03 Retaining ring", disk(CAR1, t.PDH_RING_T, t.PDH_RING_OD, t.PDH_RING_ID), "6061", "pdh-ring-stock", "#BFC6D0", moves=True)
    if on_wall:
        add("adapter", "Wall-frame adapter", disk(AD0, t.PDH_ADAPT_T, t.PDH_ADAPT_OD, t.PDH_ADAPT_APT), "steel", "", ST, make="context")
        add("wall", "Container wall", wall(), "steel", "", "#C9C9C9", make="context")
    return P


def lens():
    """A lens board with a Copal 1 shutter: barrel with its flange on the subject face, retaining ring from the film side.
    The shutter is an outline; its board hole and flange are the sizes that matter here."""
    r, wall_t, fl = t.PDH_LENS_COPAL1 / 2, 2.5, t.PDH_LENS_COPAL1 / 2 + 13
    y0, y1 = CAR0 - 26, CAR1 + 11
    barrel = K.join(disk(y0, y1 - y0, 2 * r, 2 * (r - wall_t)), disk(CAR0 - 3, 3, 2 * fl, 2 * r - 1))

    def glass(y, half, bulge):
        n = 12
        edge = [(half * math.sin(math.pi / 2 * k / n), bulge * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
        return K.laid(K.turned([(a, y - b) for a, b in edge] + [(a, y + b) for a, b in reversed(edge[:-1])]))
    return [Part("board", "Lens board", disk(CAR0, t.PDH_DISC_T, t.PDH_DISC_OD, t.PDH_LENS_COPAL1), "6061", "pdh-lens-board", "#E4E7EA"),
            Part("barrel", "Lens barrel", barrel, None, "", "#C7CCD2", make="bought"),
            Part("lens-ring", "Shutter retaining ring", disk(CAR1, 1.5, 2 * fl, 2 * r), None, "", "#7A8088", make="bought"),
            Part("front-glass", "Front element", glass(y0 + 4, r - wall_t, 3.2), None, "", "#BFE0FF", make="bought", alpha=0.75),
            Part("rear-glass", "Rear element", glass(y1 - 1, r - wall_t, 2.6), None, "", "#BFE0FF", make="bought", alpha=0.75)]


def joints(turn=45, on_wall=True):
    J = []
    for k in range(4):
        a = math.radians(turn + 90 * k)
        c, s = math.cos(a), math.sin(a)
        p, q = t.PDH_TS_PCD / 2, t.PDH_MOUNT_BC / 2
        J.append(Joint("Star knob", "2907T56", "fp-tr-brake-knob", (p * c, CAR1 + t.PDH_RING_T, p * s), (0, -1, 0), ["ring"], t.PDH_RING_T + t.PDH_DISC_PROUD,
                       "plate-a", hole=t.PDH_TS_D + 1, wall=t.PDH_PLATE_A_T))
        J.append(Joint("Mount screw", "92005A430", "panel-machine-screws", (q * c, PT, q * s), (0, -1, 0), ["plate-a", "plate-b", "gasket"], PT + GT,
                       "adapter" if on_wall else None, hole=t.PDH_MOUNT_D, under=("93475A250",), moves=False))
    return J


def build(turn=45, on_wall=True):
    """`turn` = angle of the first fastener: 45° as built; 90° puts a row of each kind in the plane X = 0 for the section."""
    P, J = holder(on_wall), joints(turn, on_wall)
    b = next(p for p in P if p.key == "plate-b")              # the stud tails' clearance holes: no fastener grips here
    b.solid = K.cut(b.solid, *(K.rod((j.at[0], -1, j.at[2]), (0, 1, 0), t.PDH_TS_B_CLR / 2, PB + 2) for j in J if j.name == "Star knob"))
    return _drilled(P, J)


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"ICP-0|Wall-frame adapter|M6×\d+ mount bolt|M6 mount hole|M6 tapped hole|Stud clearance hole|Adapter gasket|Neoprene light-seal|Pinhole aperture|Star knob",
        "anchor": ("ICP-01B Aperture plate (3/8in)", "plate-b"), "skip": ("wall",), "skip_in": {"pinhole-disc-holder": ("adapter",)},
        "like": {"adapter": "Wall-frame adapter", "Mount": "M6×25 mount bolt 1", "plate-a": "ICP-01A", "gasket": "Adapter gasket", "washer": "Neoprene light-seal", "carrier": "ICP-02", "shim": "ICP-02", "ring": "ICP-03", "Star knob": "Star knob 1"}}
