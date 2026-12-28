# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""container_def.py — the 20ft container: corrugated walls with the openings this project cuts in them, floor on its cross-members,
frame, roof and cargo doors; and the sample cross-members the floor-anchor drawing is made against.

A bought part. Its outer shape is ISO 668 type 1CC, its corrugation and floor are the constants'; the frame sections marked
"assumed" are nominal constants until the container is measured. X runs from the cargo doors, Yd from the pinhole wall, Z from the floor.
"""
import math

import ibc_def
import kernel as K
import tbs_constants as t
from ibc_layout import XPORT_BOX_Y0, XPORT_BOX_Y1
from part import Joint, Part, build as drilled, tube

RHO = {"steel": 7850, "plywood": 550}
L, W, H = t.C_LEN, t.C_WID, t.C_HGT
EXT_L, EXT_W, EXT_H = t.CONTAINER_EXT_L, t.CONTAINER_EXT_W, t.CONTAINER_EXT_H
CAST_L, CAST_W, CAST_H = t.CONTAINER_CAST_L, t.CONTAINER_CAST_W, t.CONTAINER_CAST_H
EX0, EX1 = t.CONTAINER_DOOR_END_X, t.CONTAINER_DOOR_END_X + EXT_L
EY0, EY1 = (W - EXT_W) / 2, (W + EXT_W) / 2
EZ1 = H + t.CONTAINER_ROOF_CORR_DEPTH + t.CONTAINER_CAST_PROUD
EZ0 = EZ1 - EXT_H
MEMBER_P, MEMBER_W, MEMBER_H, MEMBER_T = t.CONTAINER_MEMBER_PITCH, t.CONTAINER_MEMBER_W, t.CONTAINER_MEMBER_H, t.CONTAINER_MEMBER_T
MEMBERS = tuple(k * MEMBER_P for k in range(int(L / MEMBER_P) + 1))
PLY = t.CONTAINER_FLOOR_PLY_T
D, SH, SHE, DE = t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_WALL_SHEET_T, t.CONTAINER_END_WALL_SHEET_T, t.CONTAINER_END_CORRUGATION_DEPTH
SHELL, FRAME, DOOR, WOOD = "#D9DCDD", "#B9C0C4", "#9CA0A8", "#D8C49A"
RAIL_H, POST = t.CONTAINER_LOW_RAIL_H, t.CONTAINER_POST_W


def folded(a0, a1, center, z0, z1, d, sheet, flat):
    """Trapezoidal sheet along x from a0 to a1: inner flats (`flat` wide) on y 0 with one centered at `center`, outer flats at y −d."""
    p, w = t.CONTAINER_CORR_PITCH, t.CONTAINER_CORR_WEB
    out = p - 2 * w - flat
    face = [(center + k * p + dx, y) for k in range(math.floor((a0 - center) / p) - 1, math.ceil((a1 - center) / p) + 2)
            for dx, y in ((-flat / 2, 0), (flat / 2, 0), (flat / 2 + w, sheet - d), (flat / 2 + w + out, sheet - d))]
    body = K.prism(face + [(x, y - sheet) for x, y in reversed(face)], z0, z1 - z0)
    far = 4 * p
    return K.cut(body, K.box(a0 - far, -d - 9, z0 - 1, far, d + 18, z1 - z0 + 2), K.box(a1, -d - 9, z0 - 1, far, d + 18, z1 - z0 + 2))


def quarter(body, n):
    """Turned n quarter turns about the vertical axis."""
    return K.spin(body, 90 * n)


def walls(add):
    side = dict(mat="steel", reg="", color=SHELL, make="bought")
    x0, x1 = 0, L
    near = folded(x0, x1, t.PH_X, 0, t.TOP_RAIL_Z0, D, SH, t.CONTAINER_CORR_CREST)
    cx, cz = t.PWR_PANEL_X + t.PWR_PANEL_W / 2, t.PWR_PANEL_Z + t.PWR_PANEL_H / 2
    near = K.cut(near, K.rod((t.PH_X, -100, t.PH_H), (0, 1, 0), t.PDH_WALL_APT / 2, 200),
                 K.rod((t.EVAP_DUCT_X, -100, t.EVAP_DUCT_Z), (0, 1, 0), t.EVAP_WALL_HOLE_D / 2, 200),
                 K.box(cx - t.PWR_PANEL_CUTOUT_W / 2, -100, cz - t.PWR_PANEL_CUTOUT_H / 2, t.PWR_PANEL_CUTOUT_W, 200, t.PWR_PANEL_CUTOUT_H))
    add("near", "Container near side wall, corrugated 1.6mm Corten", near, **side)
    far = folded(-x1, -x0, -t.PH_X, 0, t.TOP_RAIL_Z0, D, SH, t.CONTAINER_CORR_CREST)
    add("far", "Container far side wall, corrugated 1.6mm Corten", K.shift(quarter(far, 2), (0, W, 0)), **side)
    # the sealed end: an outer flat centered on Fan A
    end = folded(0, W, t.FAN_A_YD + t.CONTAINER_CORR_PITCH / 2, 0, H, DE, SHE, t.CONTAINER_CORR_CREST)
    end = K.shift(quarter(end, 1), (L, 0, 0))
    g = t.XPORT_BOX_T
    end = K.cut(end, K.rod((L - 50, t.FAN_A_YD, t.FAN_A_H), (1, 0, 0), t.FAN_DIAM / 2, 200),
                K.box(L - 50, XPORT_BOX_Y0 - g, t.XPORT_BOX_Z0 - g, 200, XPORT_BOX_Y1 - XPORT_BOX_Y0 + 2 * g, t.XPORT_BOX_Z1 - t.XPORT_BOX_Z0 + 2 * g))
    add("end", "Container sealed end wall, corrugated 2mm Corten", end, **side)


def relief_holes():
    """(x, yd, diameter, depth) of every hole the project drills in the floor ply before the sub-plates are laid."""
    out = [(t.PIVOT_X + a * t.PIVOT_PLATE_BOLT_DX, t.PIVOT_YD + b * t.PIVOT_PLATE_BOLT_DY, t.PIVOT_CBORE_D, t.PIVOT_CBORE_DEPTH) for a in (-1, 1) for b in (-1, 1)]
    r = (t.FLOOR_RELIEF_D, t.FLOOR_RELIEF_DEPTH)
    out += [(cx + a * t.IBC_FOOT_BOLT_PCD / 2, by, *r) for cx, _, by in ibc_def.FEET.values() for a in (-1, 1)]
    return out + [(t.LEFT_WK_CANT_FOOT_X0 + dx, y + b * t.LEFT_WK_CANT_FOOT_BOLT_DY, *r)
                  for y in t.LEFT_WK_CANT_LEG_YDS for dx in t.LEFT_WK_CANT_FOOT_BOLT_DX for b in (-1, 1)]


def door_screws():
    """(x, yd) of the walkway plate's self-drilling screws, which go into the assumed cross-member at FLOOR_PLATE_MEMBER_X."""
    return [(t.FLOOR_PLATE_MEMBER_X, y) for y in t.LEFT_SUBPLATE_SCREW_YDS]


def member(x):
    """C-section open toward the sealed end, its top flange centered on x."""
    a, z = x - MEMBER_W / 2, -PLY
    return K.cut(K.box(a, 0, z - MEMBER_H, MEMBER_W, W, MEMBER_H), K.box(a + MEMBER_T, -1, z - MEMBER_H + MEMBER_T, MEMBER_W, W + 2, MEMBER_H - 2 * MEMBER_T))


def floor(add):
    kind = dict(mat="steel", reg="", color=FRAME, make="bought")
    holes = [K.rod((x, y, -deep), (0, 0, 1), d / 2, deep + 1) for x, y, d, deep in relief_holes()]
    holes += [K.rod((x, y, -PLY - 1), (0, 0, 1), t.LEFT_SUBPLATE_SCREW_HOLE_D / 2, PLY + 2) for x, y in door_screws()]
    add("ply", "Container floor, 28mm plywood", K.cut(K.box(0, 0, -PLY, L, W, PLY), *holes), "plywood", "", WOOD, make="bought")
    for k, x in enumerate(MEMBERS[1:-1], 1):
        add(f"member-{k}", "Container floor cross-member (nominal station)", member(x), **kind)
    pilots = [K.rod((x, y, -PLY - MEMBER_T - 1), (0, 0, 1), t.FASTENERS["90822A536"]["d"] / 2, MEMBER_T + 2) for x, y in door_screws()]
    add("member-door", "Container floor cross-member under the walkway plate (assumed)", K.cut(member(t.FLOOR_PLATE_MEMBER_X), *pilots), **kind)
    for k, y in (("near", EY0), ("far", W)):
        add(f"rail-low-{k}", "Container bottom side rail (assumed)", tube(EX0 + CAST_L, y, -PLY - RAIL_H + 28, EXT_L - 2 * CAST_L, -EY0, RAIL_H, t.CONTAINER_LOW_RAIL_T, "x"), **kind)


def frame(add):
    kind = dict(mat="steel", reg="", color=FRAME, make="bought")
    q, z, rt = t.CONTAINER_TOP_RAIL, t.TOP_RAIL_Z0, t.CONTAINER_TOP_RAIL_T
    for k, y in (("near", t.TOP_RAIL_NEAR_YD0), ("far", t.TOP_RAIL_YD0)):
        add(f"rail-top-{k}", "Container top side rail", tube(EX0 + CAST_L, y, z, EXT_L - 2 * CAST_L, q, q, rt, "x"), **kind)
    top = H - t.DOOR_OPENING_H
    add("header", "Container door header (assumed)", tube(t.DOOR_HEADER_X_MAX - 60, EY0 + POST, t.DOOR_OPENING_H, EXT_W - 2 * POST, 60, top, rt, "y"), **kind)
    add("sill", "Container door sill (assumed)", K.cut(K.box(EX0, 0, EZ0 + 20, -EX0, W, -EZ0 - 20), K.box(EX0 - 1, -1, EZ0 + 20 + t.DOOR_SILL_T, -EX0 - t.DOOR_SILL_T + 1, W + 2, -EZ0 - 20 - 2 * t.DOOR_SILL_T)), **kind)
    add("sill-end", "Container sealed-end sill (assumed)", tube(L, 0, EZ0 + 20, W, EX1 - L, -EZ0 - 20, t.DOOR_SILL_T, "y"), **kind)
    add("header-end", "Container sealed-end header (assumed)", tube(L + DE, EY0 + POST, z, EXT_W - 2 * POST, EX1 - L - DE, q, rt, "y"), **kind)
    # the door posts' inner faces stand at the door opening's edges; the sealed end's outside the end wall
    x1 = t.DOOR_POST_X_MAX - 6
    for k, x, dx, dy in (("door", EX0, x1 - EX0, t.DOOR_REVEAL - EY0), ("end", L, EX1 - L, -EY0)):
        for s, y in (("near", EY0), ("far", EY1 - dy)):
            add(f"post-{k}-{s}", "Container corner post (assumed)", tube(x, y, EZ0 + CAST_H, EXT_H - 2 * CAST_H, dx, dy, t.CONTAINER_POST_T, "z"), **kind)
    rd = t.CONTAINER_ROOF_CORR_DEPTH
    ribs = [K.box(x, 0, H + t.CONTAINER_ROOF_SHEET_T, 100, W, rd - t.CONTAINER_ROOF_SHEET_T) for x in range(120, L - 150, 209)]
    add("roof", "Container roof, 2mm corrugated sheet (ribs assumed)", K.join(K.box(0, 0, H, L, W, t.CONTAINER_ROOF_SHEET_T), *ribs), **kind)
    for i, (x, sx) in enumerate(((EX0, 1), (EX1 - CAST_L, -1))):
        for j, (y, sy) in enumerate(((EY0, 1), (EY1 - CAST_W, -1))):
            for zz, z in enumerate((EZ0, EZ1 - CAST_H)):
                w = t.CONTAINER_CAST_WALL
                hollow = K.box(x + w if sx > 0 else x - 1, y + w if sy > 0 else y - 1, z + w if zz else z + w, CAST_L - w + 1, CAST_W - w + 1, CAST_H - 2 * w)
                mx, my = x + CAST_L / 2, y + CAST_W / 2
                slot = [K.box(mx - 62, my - 31.5, z - 1 if not zz else z + CAST_H - w - 1, 124, 63, w + 2),
                        K.box(x - 1 if sx > 0 else x + CAST_L - w - 1, my - 25, z + 20, w + 2, 50, CAST_H - 40),
                        K.box(mx - 39, y - 1 if sy > 0 else y + CAST_W - w - 1, z + 25, 78, w + 2, CAST_H - 50)]
                add(f"cast-{i}{j}{zz}", "ISO 1161 corner casting", K.cut(K.box(x, y, z, CAST_L, CAST_W, CAST_H), hollow, *slot), **kind)


def doors(add, stand="closed"):
    """The two cargo-door leaves: closed across the opening, or folded back along the side walls."""
    leaf, T = t.DOOR_OPENING_W / 2 - 3, t.CARGO_DOOR_LEAF_T
    kind = dict(mat="steel", reg="", color=DOOR, make="bought")
    x = t.DOOR_HINGE_X - T / 2
    for k in ("near", "far"):
        if stand == "closed":
            body = K.box(x, t.DOOR_REVEAL if k == "near" else W - t.DOOR_REVEAL - leaf, 0, T, leaf, t.DOOR_OPENING_H)
        else:
            body = K.box(EX0, t.CARGO_DOOR_FOLD_YD - T if k == "near" else W - t.CARGO_DOOR_FOLD_YD, 0, leaf, T, t.DOOR_OPENING_H)
        add(f"door-{k}", "Cargo door leaf", body, **kind)


def anchors():
    """The self-drilling screws of the IBC sub-plate on the sample cross-members it crosses, two in each. The walkway plate crosses
    no steel on the nominal grid; its member is drawn where the plate needs one (member-door), and walkway_def owns its screws.
    The stations are set on the container that is bought."""
    top, grip = t.FLOOR_PLATE_T, t.FLOOR_PLATE_T + PLY
    mid = (ibc_def.YN + ibc_def.YF) / 2
    return [Joint("Sub-plate screw (FA1)", "90822A536", "ibcf-floor-tek", (x, mid + q, top), (0, 0, -1), ["sub", "ply"], grip, f"member-{MEMBERS.index(x)}", hole=7, wall=MEMBER_T)
            for x in MEMBERS[1:-1] if ibc_def.SUB_X0 + 20 < x < ibc_def.SUB_X1 - 20 for q in (-20, 20)]


def build(stand="closed", frames=True):
    P = []
    add = lambda *a, **k: P.append(Part(*a, **k))                                   # noqa: E731
    walls(add)
    floor(add)
    if frames:
        frame(add)
        doors(add, stand)
    return drilled(P, [])


# The overview shows the container as an open shell: floor and three walls, no roof, frame or doors.
SWAP = {"old": r"Pinhole Wall \(Yd=0\)|Film Plane Wall|Far End Wall|Container Floor", "anchor": ("Pinhole Wall", "near"),
        "build": {"frames": False}, "skip": ("member", "rail-low"),
        "like": {"near": "Pinhole Wall", "far": "Film Plane Wall", "end": "Far End Wall", "ply": "Container Floor"}}
