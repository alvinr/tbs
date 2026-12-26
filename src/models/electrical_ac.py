# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_ac.py — the 120V side's boxes and devices, as plain boxes and rods: the shore inlet and its box, the box behind the cooler
outlet, the shore charger's outlet box, and the inverter's inlet box with its short cord. The old model builder and the build123d
definitions both draw THESE; the cables between the boxes are generate_electrical_model.EP_WIRES.

A shape is ("box", (x, yd, z), (w, d, h), axis, cutouts, holes) — cutouts (a0, a1, b0, b1) and holes (a, b, radius) go right through along
`axis`, in the other two axes' order — or ("rod", (x, yd, z), axis, radius, length)."""
import tbs_constants as t

L, W, D, WALL = *t.AC_BOX, t.AC_BOX_WALL
SCREW = 15.9                                                       # #6 x 5/8in
GRAY, CLEAR, IVORY, STEEL, BLACK = "#9AA0A6", "#D6E6F5", "#FFF0CC", "#B0B0B8", "#2B2B30"
PLATE_IN = t.PWR_PANEL_FACE_Y + t.PWR_PANEL_D                      # the face plate's inner side, which closes both boxes behind it
AT = {k: (t.PWR_PANEL_X + p[0], PLATE_IN, t.PWR_PANEL_Z + p[1]) for k, p in (("shore inlet", t.PP_INLET), ("cooler outlet", t.PP_DUPLEX))}
# center of each box's open front · the way it opens · the way its long side runs
FRONT = {"shore inlet": (AT["shore inlet"], "-y", "x"), "cooler outlet": (AT["cooler outlet"], "-y", "x"),
         "charger outlet": ((t.EP_X - t.EP_PLY_MARGIN + t.EQPANEL_T + D, *t.AC_CHARGER_AT), "+x", "z"),
         "inverter inlet": ((t.EP_X + t.EP_COL_W + t.EP_PLY_MARGIN - t.EQPANEL_T - W / 2, *t.AC_INVERTER_AT), "-z", "y")}
NAME = {"shore inlet": "NEMA inlet box", "cooler outlet": "Cooler outlet box", "charger outlet": "Shore charger outlet box", "inverter inlet": "Cct E inlet box"}
# where each box's cable enters: center of the hole on the box's outside, and whether the cable goes up or down from it
HUB = {"shore inlet": ((AT["shore inlet"][0] + t.AC_INLET_HUB_DX, t.AC_HUB_YD, AT["shore inlet"][2] - W / 2), -1),
       "cooler outlet": ((AT["cooler outlet"][0], t.AC_HUB_YD, AT["cooler outlet"][2] - W / 2), -1),
       "charger outlet": ((FRONT["charger outlet"][0][0] - D / 2, t.AC_CHARGER_AT[0], t.AC_CHARGER_AT[1] + L / 2), 1),
       "inverter inlet": ((FRONT["inverter inlet"][0][0], t.AC_INVERTER_AT[0], t.AC_INVERTER_AT[1] + D), 1)}


def cable_end(box):
    """Where the fixed cable comes out of the connector on this box."""
    (x, y, z), s = HUB[box]
    return x, y, z + s * t.AC_HUB_L


def _on_face(at, face, long):
    """Builders of shapes on a face: slab(out from, out to, along the long side, across it), `off` = (long offset, cross offset) from `at`, and rod(long offset, cross
    offset, radius, out from, out to). `out` counts away from the face."""
    n, a, s = "xyz".index(face[1]), "xyz".index(long), 1 if face[0] == "+" else -1
    b = 3 - n - a

    def slab(o0, o1, la, lb, off=(0, 0), holes=()):
        lo, size = [0, 0, 0], [0, 0, 0]
        lo[n], size[n] = at[n] + min(s * o0, s * o1), o1 - o0
        lo[a], size[a], lo[b], size[b] = at[a] + off[0] - la / 2, la, at[b] + off[1] - lb / 2, lb
        order = lambda p, q: (p, q) if a < b else (q, p)                                         # noqa: E731
        return "box", tuple(lo), tuple(size), face[1], [], [(*order(at[a] + p, at[b] + q), r) for p, q, r in holes]

    def rod(da, db, r, o0, o1):
        lo = [0, 0, 0]
        lo[n], lo[a], lo[b] = at[n] + min(s * o0, s * o1), at[a] + da, at[b] + db
        return "rod", tuple(lo), face[1], r, o1 - o0
    return slab, rod


def box(key):
    """One one-gang box: its four sides, its back, and the cable connector."""
    slab, _ = _on_face(*FRONT[key])
    inside, name, ((x, y, z), way) = (L - 2 * WALL, W - 2 * WALL), NAME[key], HUB[key]
    sides = [slab(-D, 0, L, WALL, (0, s * (W - WALL) / 2)) for s in (-1, 1)] + [slab(-D, 0, WALL, inside[1], (s * (L - WALL) / 2, 0)) for s in (-1, 1)]
    return [*((f"{name} side", "ac-box", GRAY, None, q) for q in sides), (f"{name} back", "ac-box", GRAY, None, slab(-D, WALL - D, *inside)),
            (f"{name} cable connector", "ac-cable-connector", BLACK, None, ("rod", (x, y, z if way > 0 else z - t.AC_HUB_L), "z", t.AC_HUB_D / 2, t.AC_HUB_L))]


def inlet(name, cover, at, face, long, lid=None):
    """Leviton 5278-CWP on a plate whose outer face is at `at`: body behind the plate, flange and flip cover in front, its four screws. `lid`
    = which end of the long side the open cover stands on (-1, 1); None = shut."""
    slab, rod = _on_face(at, face, long)
    (cl, cw), (bd, bl), (pl, pw), deep, rim = t.PP_INLET_COVER, t.PP_INLET_BODY, t.PP_INLET_SCREWS, t.PP_INLET_COVER_D, t.PP_INLET_FLANGE_T
    out = [(name, "nema-inlet", IVORY, None, rod(0, 0, bd / 2, -bl, 0)), (cover, "nema-inlet", CLEAR, 0.5, slab(0, rim if lid else deep, cl, cw))]
    if lid:
        end = [q + lid * (cl / 2 - 12) * (k == "xyz".index(long)) for k, q in enumerate(at)]
        out.append((f"{cover} lid, open", "nema-inlet", CLEAR, 0.5, _on_face(end, face, long)[0](rim, rim + t.PP_INLET_LID_L, 5, cw)))
    return out + [(f"{cover} screw #6-32", "nema-inlet", STEEL, None, rod(i * pl / 2, j * pw / 2, 1.75, -8, 0)) for i in (-1, 1) for j in (-1, 1)]


def shore_inlet():
    """The inlet on the outside panel, lying on its side, and the box behind it with the two screws that hold it to the plate."""
    x, _, z = AT["shore inlet"]
    y = t.PWR_PANEL_FACE_Y
    return [*inlet("NEMA 5-15 shore inlet", "NEMA inlet weatherproof cover", (x, y, z), "-y", "x"), *box("shore inlet"),
            *(("NEMA inlet box screw #6-32", "ac-box-screws", STEEL, None, ("rod", (x + s * t.AC_BOX_SCREW_PITCH / 2, y, z), "y", 1.75, 12.7)) for s in (-1, 1))]


def charger_outlet():
    """The outlet box beside the shore charger: a second W5320 under a second 5981-UCL cover, open at the bottom."""
    (x, y, z), _, _ = FRONT["charger outlet"]
    st, fw, od, (w, h), d, i = t.OUTLET_STRAP_T, t.OUTLET_FACE, t.OUTLET_D, t.PP_DUPLEX_COVER, t.PP_DUPLEX_COVER_D, t.PP_DUPLEX_COVER_T
    hole = (y - t.OUTLET_W / 2, y + t.OUTLET_W / 2, z - t.OUTLET_L / 2, z + t.OUTLET_L / 2)
    side = lambda y0: ("box", (x, y0, z - h / 2), (d - i, i, h - i), "y", [], [])               # noqa: E731
    cover = [("", ("box", (x + d - i, y - w / 2, z - h / 2), (i, w, h), "x", [], [])), (" top", ("box", (x, y - w / 2, z + h / 2 - i), (d - i, w, i), "z", [], [])),
             (" left", side(y - w / 2)), (" right", side(y + w / 2 - i))]
    wood = [("Shore charger outlet box screw #6", "panel-apron-latch-screws", STEEL, None, ("rod", (x - D + WALL - SCREW, y + i * 22, z + j * 40), "x", 1.75, SCREW)) for i in (-1, 1) for j in (-1, 1)]
    return [*box("charger outlet"), *wood,
            ("Shore charger outlet (WR duplex)", "cooler-ac-outlet", IVORY, None, ("box", (x + st + fw - od, hole[0], hole[2]), (od, t.OUTLET_W, t.OUTLET_L), "x", [], [])),
            ("Shore charger outlet strap", "cooler-ac-outlet", STEEL, None, ("box", (x, y - t.OUTLET_STRAP_W / 2, z - t.OUTLET_STRAP_L / 2), (st, t.OUTLET_STRAP_W, t.OUTLET_STRAP_L), "x", [hole], [])),
            *((f"Shore charger outlet cover{n}", "cooler-ac-cover", CLEAR, 0.35, shape) for n, shape in cover)]


def inverter_inlet():
    """The inlet box on the board's right side, over the inverter, open at the bottom so the cord's socket goes in from below. Its inlet stands
    on a steel plate, since the inlet's four screws miss the box's own two. Both ends of the cord from the inverter are drawn here; the cord
    itself is a cable."""
    slab, rod = _on_face(*FRONT["inverter inlet"])
    (at, face, long), p, (sl, sw), pt = FRONT["inverter inlet"], t.AC_BOX_SCREW_PITCH / 2, t.PP_INLET_SCREWS, t.PWR_PANEL_D
    holes = [(0, 0, t.PP_INLET_HOLE / 2), *((s * p, 0, t.PP_BLANK_HOLE / 2) for s in (-1, 1)), *((i * sl / 2, j * sw / 2, t.OUTLET_SCREW_TAP / 2) for i in (-1, 1) for j in (-1, 1))]
    (sd, sn), (cx, cy, cz) = t.AC_CORD_SOCKET, t.AC_CORD_PLUG
    wood = [("Inverter inlet box screw #6", "panel-apron-latch-screws", STEEL, None, ("rod", (at[0] + W / 2 - WALL, at[1] + i * 40, at[2] + D / 2 + j * 16), "x", 1.75, SCREW)) for i in (-1, 1) for j in (-1, 1)]
    return [*box("inverter inlet"), *wood, ("Cct E inlet plate (3mm steel)", "power-panel-box", STEEL, None, slab(0, pt, L, W, holes=holes)),
            *(("Cct E inlet box screw #6-32", "ac-box-screws", STEEL, None, rod(s * p, 0, 1.75, pt - 12.7, pt)) for s in (-1, 1)),
            *inlet("Cct E inlet (NEMA 5-15)", "Cct E inlet cover", (at[0], at[1], at[2] - pt), face, long, lid=1),
            ("Cct E AC cord plug (flat, 5-15P)", "inverter-cord", BLACK, None, ("box", (cx - 20, cy - 15, cz), (40, 30, t.INVERTER_Z - cz), "z", [], [])),
            ("Cct E AC cord socket (5-15R)", "inverter-cord", BLACK, None, rod(0, 0, sd / 2, pt + t.PP_INLET_FLANGE_T, pt + t.PP_INLET_FLANGE_T + sn))]


def cord_ends():
    """(where the inverter's short cord leaves its flat plug, where it enters its socket)."""
    (x, y, z), _, _ = FRONT["inverter inlet"]
    cx, cy, cz = t.AC_CORD_PLUG
    return (cx + 20, cy, (cz + t.INVERTER_Z) / 2), (x, y, z - t.PWR_PANEL_D - t.PP_INLET_FLANGE_T - t.AC_CORD_SOCKET[1])
