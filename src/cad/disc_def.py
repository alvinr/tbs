# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""disc_def.py — the pinhole disc holder, defined once: plates, gasket, washer, carrier, ring, wall-frame adapter and the wall it
is welded to, the shutter on the outside of that wall, plus the lens board with a Copal shutter in it.

The optical axis is +Yd from the scene to the camera; Yd = 0 is the scene face of the aperture plate, as in the 3D model.
"""
import math

import kernel as K
import tbs_constants as t
from part import AL, CATALOG, RHO, ST, Joint, Part, build as _drilled                 # noqa: F401  (the viewer reads RHO here)

PT, PB, GT = t.PDH_PLATE_T, t.PDH_PLATE_B_T, t.PDH_GASKET_T_INST
CAR0 = PB + t.PDH_WASHER_T                                # carrier's scene face
CAR1 = CAR0 + t.PDH_DISC_T                                # its camera face, where the shim is and the ring bears
AD0 = -GT - t.PDH_ADAPT_T                                 # adapter's face on the wall
RUBBER = "#5A3020"
END = AD0 - t.PSH_PIPE_L                                  # outer end of the shutter's pipe, level with the outer skin
BACK, FRONT, SKIN = END - t.PSH_SHEET_T, END - t.PSH_SHEET_T - t.PSH_GROOVE, END - t.PSH_PROUD     # faces: back sheet, groove, frame
WELD, WELD_LEG = "#6E6A66", 4                                              # the adapter's weld on the wall


def disk(y, h, od, bore=0):
    body = K.rod((0, y, 0), (0, 1, 0), od / 2, h)
    return K.cut(body, K.rod((0, y - 1, 0), (0, 1, 0), bore / 2, h + 2)) if bore else body


def wall(half=170, z0=-190, z1=250, hole=t.PDH_WALL_APT):
    """The corrugated sheet around the cut: the adapter lies on the inner flats, one of them centered on the pinhole."""
    s, d, web, out = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY
    a = t.CONTAINER_CORR_CREST / 2
    face = [(-half, AD0 - d + s), (-a - web, AD0 - d + s), (-a, AD0), (a, AD0), (a + web, AD0 - d + s), (half, AD0 - d + s)]
    skin = K.prism(face + [(x, y - s) for x, y in reversed(face)], z0, z1 - z0)
    return K.cut(skin, K.rod((0, AD0 - d - 5, 0), (0, 1, 0), hole / 2, d + 10)) if hole else skin


def between(x0, x1, y0, y1, z0, z1):
    return K.box(min(x0, x1), min(y0, y1), min(z0, z1), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def welds():
    """Pipe to adapter (inside the pipe), adapter to the wall's flat, pipe to the edge of the wall cut, back sheet to the pipe's end, frame edges."""
    r, a, q, w = t.PSH_PIPE_ID / 2, t.PDH_ADAPT_OD / 2, t.PSH_PIPE_WELD, WELD_LEG
    inner = K.cut(K.rod((0, AD0 - q, 0), (0, 1, 0), r, q), K.cone((0, AD0 - q, 0), (0, 1, 0), r, r - q, q))
    rim = K.cut(K.cone((0, AD0, 0), (0, 1, 0), a + w, a, w), K.rod((0, AD0 - 1, 0), (0, 1, 0), a, w + 2))
    flat = t.CONTAINER_CORR_CREST / 2
    rim = K.common_body(rim, between(-flat, flat, AD0, AD0 + w, -a - w, a + w))
    # outside: the gap filled, and a fillet on the pipe that dies out where the sheet comes up level with the pipe's end
    sheet, whole, o, n = wall(), wall(hole=0), t.PSH_PIPE_OD / 2, 12
    seam = [K.common_body(whole, disk(END, t.PSH_PIPE_L, t.PDH_WALL_APT, 2 * o))]
    for k in range(n):
        seam.append(K.common_body(K.shift(whole, (0, -q * (k + 1) / n, 0)), disk(END, t.PSH_PIPE_L, 2 * (o + q * (1 - k / n) + 1), 2 * o)))
    seam = K.cut(K.join(*seam), sheet)
    step = K.cut(K.rod((0, BACK, 0), (0, 1, 0), t.PSH_BACK_D / 2, t.PSH_SHEET_T), K.cone((0, BACK, 0), (0, 1, 0), t.PSH_BACK_D / 2, r, t.PSH_SHEET_T),
                 between(-t.PSH_TONGUE_W / 2, t.PSH_TONGUE_W / 2, BACK, END, 0, t.PSH_BACK_D))
    h, z0, z1, b = t.PSH_FRAME_W / 2, t.PSH_FRAME_Z0, t.PSH_FRAME_Z1, 1.5
    beads = [K.bar([(s * h, END, z), (s * (h + b), END - b, z), (s * (h + b), SKIN + b, z), (s * h, SKIN, z)], (0, 0, 25)) for s in (-1, 1) for z in (z0 + 10, -12.5, z1 - 35)]
    beads += [K.bar([(x, END, z0), (x, END - b, z0 - b), (x, SKIN + b, z0 - b), (x, SKIN, z0)], (25, 0, 0)) for x in (-h + 10, -12.5, h - 35)]
    return [("pipe", "Weld: shutter pipe to adapter", inner), ("rim", "Weld: adapter to wall", rim), ("seam", "Weld: shutter pipe to wall", seam),
            ("step", "Weld: shutter frame to pipe", step), ("frame", "Weld: shutter frame edges", K.join(*beads))]


def shutter(lift=0):
    """The pipe through the wall, the frame on its end, the felt and the dark slide, raised by `lift`; None leaves the slide and its screw out."""
    P = []
    add = lambda key, *a, **k: P.append(Part("shutter-" + key, *a, **k))
    hole = lambda d: K.rod((0, SKIN - 5, 0), (0, 1, 0), d / 2, 60)
    w, s, z0, z1 = t.PSH_FRAME_W / 2, t.PSH_SLIDE_W / 2, t.PSH_FRAME_Z0, t.PSH_FRAME_Z1
    low, slot = t.PSH_SLIDE_Z0, t.PSH_SLOT_W / 2
    add("pipe", "Shutter pipe", disk(END, t.PSH_PIPE_L, t.PSH_PIPE_OD, t.PSH_PIPE_ID), "steel", "shutter-pipe", "#8F96A0")
    tongue = between(-t.PSH_TONGUE_W / 2, t.PSH_TONGUE_W / 2, BACK, END, t.PSH_SCREW_Z - 7, t.PSH_BACK_D / 2 + 1)
    back = K.join(K.cut(between(-w, w, BACK, END, z0, z1), hole(t.PSH_BACK_D)), tongue)
    add("back", "Shutter back sheet", K.cut(back, K.rod((0, SKIN, t.PSH_SCREW_Z), (0, 1, 0), t.PSH_NUT_HOLE / 2, 20)), "steel", "shutter-sheet", "#AEB6C0")
    for n, x in (("left", -w), ("right", slot)):
        add("spacer-" + n, f"Shutter side spacer, {n}", between(x, x + t.PSH_SPACER_W, FRONT, BACK, z0, z1), "steel", "shutter-spacer", "#7F8794")
    foot = slot - t.PSH_DRAIN
    add("spacer-bottom", "Shutter bottom spacer", between(-foot, foot, FRONT, BACK, z0, low), "steel", "shutter-spacer", "#7F8794")
    add("front", "Shutter front sheet", K.cut(between(-w, w, SKIN, FRONT, z0, z1), hole(t.PSH_OPEN_D)), "steel", "shutter-sheet", "#C3CAD3")
    add("felt", "Shutter felt", K.cut(between(-s, s, BACK - t.PSH_FELT_SET, BACK, low, z1), hole(t.PSH_OPEN_D)), "felt", "shutter-felt", "#3A2A20")
    add("nut", "Shutter weld nut M5", K.hexagon((0, END, t.PSH_SCREW_Z), (0, 1, 0), CATALOG["DIN 929 M5"]["af"], CATALOG["DIN 929 M5"]["h"]), "steel", "shutter-weld-nut", "#D0D3D8", make="bought")
    if lift is not None:
        top, half = t.PSH_SLIDE_Z1 - t.PSH_HAND_TOP, (t.PSH_HAND_W - t.PSH_HAND_H) / 2
        mid = top - t.PSH_HAND_H / 2
        hand = [between(-half, half, SKIN, END, top - t.PSH_HAND_H, top), *(K.rod((x, SKIN, mid), (0, 1, 0), t.PSH_HAND_H / 2, END - SKIN) for x in (-half, half))]
        c, y1, hi = t.PSH_SLIDE_R, FRONT + t.PSH_SLIDE_T, t.PSH_SLIDE_Z1
        plate = K.join(between(c - s, s - c, FRONT, y1, low, hi), between(-s, s, FRONT, y1, low + c, hi - c),
                       *(K.rod((x, FRONT, z), (0, 1, 0), c, t.PSH_SLIDE_T) for x in (c - s, s - c) for z in (low + c, hi - c)))
        slide = K.cut(plate, *hand)
        add("slide", "Dark slide", K.shift(slide, (0, 0, lift)), "5052", "shutter-slide", "#2B2B2E", moves=True)
    for key, name, body in welds():
        add("weld-" + key, name, body, "steel", "", WELD, make="weld")
    return P


def holder(on_wall=True, lift=0):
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
        P += shutter(lift)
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


def joints(turn=45, on_wall=True, shut=True):
    J = []
    for k in range(4):
        a = math.radians(turn + 90 * k)
        c, s = math.cos(a), math.sin(a)
        p, q = t.PDH_TS_PCD / 2, t.PDH_MOUNT_BC / 2
        J.append(Joint("Star knob", "2907T56", "fp-tr-brake-knob", (p * c, CAR1 + t.PDH_RING_T, p * s), (0, -1, 0), ["ring"], t.PDH_RING_T + t.PDH_DISC_PROUD,
                       "plate-a", hole=t.PDH_TS_D + 1, wall=t.PDH_PLATE_A_T))
        J.append(Joint("Mount screw", "92005A430", "panel-machine-screws", (q * c, PT, q * s), (0, -1, 0), ["plate-a", "plate-b", "gasket"], PT + GT,
                       "adapter" if on_wall else None, hole=t.PDH_MOUNT_D, under=("93475A250",), moves=False))
    if on_wall and shut:
        J.append(Joint("Shutter transport screw", "31-MBI-5-12", "shutter-screw", (0, FRONT, t.PSH_SCREW_Z), (0, 1, 0), ["shutter-slide", "shutter-back"], END - FRONT, "shutter-nut",
                       hole=t.PSH_SCREW_CLR, wall=CATALOG["DIN 929 M5"]["h"]))
    return J


def build(turn=45, on_wall=True, lift=0):
    """`turn` = angle of the first fastener: 45° as built; 90° puts a row of each kind in the plane X = 0 for the section. `lift` = how far the
    dark slide is raised, its transport screw out; None = slide taken away."""
    P, J = holder(on_wall, lift), joints(turn, on_wall, lift == 0)
    b = next(p for p in P if p.key == "plate-b")              # the stud tails' clearance holes: no fastener grips here
    b.solid = K.cut(b.solid, *(K.rod((j.at[0], -1, j.at[2]), (0, 1, 0), t.PDH_TS_B_CLR / 2, PB + 2) for j in J if j.name == "Star knob"))
    return _drilled(P, J)


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"ICP-0|Wall-frame adapter|M6×\d+ mount bolt|M6 mount hole|M6 tapped hole|Stud clearance hole|Adapter gasket|Neoprene light-seal|Pinhole aperture|Star knob",
        "anchor": ("ICP-01B Aperture plate (3/8in)", "plate-b"), "skip": ("wall",), "skip_in": {"pinhole-disc-holder": ("adapter",)},
        "like": {"adapter": "Wall-frame adapter", "Mount": "M6×25 mount bolt 1", "plate-a": "ICP-01A", "gasket": "Adapter gasket", "washer": "Neoprene light-seal", "carrier": "ICP-02", "shim": "ICP-02", "ring": "ICP-03", "Star knob": "Star knob 1"}}
