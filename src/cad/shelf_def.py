# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""shelf_def.py — the fold-down chemistry shelf, defined once: board, spill lip, piano hinge, wall cleat, backing plate, anchor bar,
the two chain stays and the transport latch, plus the corrugated pinhole wall that the other pinhole-wall systems also stand on.

Container coordinates, shelf deployed. The hinge hangs off the wall on its backing plate and cleat, so the board's back edge is on
the pin line at Yd = PIN_Y and not on the wall.
"""
import math
from dataclasses import replace

import bought
import kernel as K
import part as P
import tbs_constants as t
from part import AL, RHO, SS, ST, Joint, Part                               # noqa: F401  (the viewer reads RHO here)

# sizes that only today's shelf generator holds
CLEAT_H, CLEAT_M8_Z, CLEAT_M8_D = 60, t.SHELF_CLEAT_M8_UP, 9               # cleat height · its M8 row above the bottom edge · clearance hole
HB_H, ANCHOR = 60, t.SHELF_ANCHOR_H                       # hinge-backing plate height · anchor bar height
HINGE_N, HINGE_IN = 4, 75                                 # hinge screws along the edge · first one in from the side
GAUGE, GAUGE_WALL = t.SHELF_HINGE_GAUGE, t.SHELF_HINGE_GAUGE_WALL      # off the pin line: shelf leaf · wall leaf
EYE_IN = t.SHELF_EYE_IN                                   # corner eye bolt from the board's side and front edge
BARREL, OPEN, KNUCKLE = t.SHELF_HINGE_BARREL, 3 * P.IN, 1 * P.IN  # 14835A33: barrel, open width, knuckle length
LEAF_HOLE, RELIEF = 6.6, 7                                # M6 clearance in the leaves · hole behind each wall-leaf screw
LINK, WIRE, LINK_W = 12 * P.IN / 13, 0.2 * P.IN, 0.95 * P.IN   # 3392T51: link pitch, wire, link width
QL_L, QL_W, QL_D = 1.563 * P.IN, (0.5 + 2 * 0.188) * P.IN, 0.188 * P.IN   # 8947T25 quick link

BT, CT, LT = t.SHELF_BACKING_T, t.SHELF_CLEAT_T, t.SHELF_HINGE_LEAF_T
X0, X1, W = t.SHELF_X_L, t.SHELF_X_R, t.SHELF_W
TOP, BOT, D = t.SHELF_H, t.SHELF_H - t.SHELF_T, t.SHELF_DEPTH
LEAF = t.SHELF_HINGE_LEAF
PIN_Y, PIN_Z = t.SHELF_YD_NEAR, TOP + BARREL / 2
FRONT = PIN_Y + D                                         # the board's front edge, deployed
CLEAT_Z = PIN_Z - CLEAT_H
M8_Z, M6_Z = CLEAT_Z + CLEAT_M8_Z, PIN_Z - GAUGE_WALL
HB_Z = M8_Z - HB_H / 2
PITCH = (W - 2 * HINGE_IN) / (HINGE_N - 1)
XS = [X0 + HINGE_IN + k * PITCH for k in range(HINGE_N)]
EYE_X, EYE_Y, STAY_Z = (X0 + EYE_IN[0], X1 - EYE_IN[0]), FRONT - EYE_IN[1], TOP + t.SHELF_STAY_RISE
BAR_X0 = (X0 + X1 - t.SHELF_ANCHOR_L) / 2
EYE_UP = P.CATALOG["4843T13"]["head_h"] - P.CATALOG["4843T13"]["head_d"] / 2     # seat → center of the eye
P.CATALOG.setdefault("90031A201", dict(kind="flat", d=t.WS8_D, L=t.WS8_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))
PLY, HDPE, STEEL, WELD = "#E9DFC4", "#D9DDE2", "#9AA0A8", "#C04040"
SX = P.CATALOG["91070A252"]["d"]
assert M6_Z + P.CATALOG["91287A136"]["head_af"] / math.sqrt(3) <= BOT - 1, "wall-leaf screw heads: 1mm clear of the board's back edge"
assert M8_Z + P.CATALOG["91166A270"]["od"] / 2 <= PIN_Z - LEAF - 1, "cleat bolt washers: 1mm clear of the wall leaf"

# transport latch, folded: the keeper on its block, the lever on the board's underside
LX, KB = t.SHELF_LATCH_X, t.DRAW_LATCH
UNDER = PIN_Y + PIN_Z - BOT                                # the folded board's underside, off the wall
LB_W, LB_H, LB_Z = *t.SHELF_LATCH_BLOCK, t.SHELF_LATCH_BLOCK_Z
KEEP_Z = LB_Z + t.SHELF_LATCH_KEEPER_UP                    # the keeper's screws
LATCH_Z0 = KEEP_Z + KB["keep_hole"]                        # the latch's upper end
LATCH_Y0 = PIN_Y + LATCH_Z0 - PIN_Z                        # the same, with the board down
LM_X, LM_Z = (LX - LB_W / 2 + t.SHELF_LATCH_SCREW_IN, LX + LB_W / 2 - t.SHELF_LATCH_SCREW_IN), LB_Z + LB_H / 2      # the block's two M6 screws
MOVING = ("board", "lip", "leaf-shelf", "latch-lever", "latch-bail")

STOWED = PIN_Z + D + t.SHELF_LIP_T                         # top of the folded board, its front lip on it
_EYE = P.CATALOG["4843T13"]["head_d"] / 2
assert STAY_Z - _EYE >= STOWED + 20, "folded board: 20mm under the wall eye bolts"
assert STAY_Z - ANCHOR / 2 - t.SHELF_WELD_LEG >= PIN_Z + EYE_Y - PIN_Y + _EYE + 5, "folded board: its corner eye bolts 5mm under the anchor bar's welds"
assert BAR_X0 + 1.25 * P.CATALOG["4843T13"]["d"] <= EYE_X[0], "anchor bar: 1.25d of steel beside its end taps"


def pinhole_wall(x0, x1, z0, z1, crest=t.CONTAINER_FLAT_X, holes=()):
    """The container's corrugated pinhole-side wall between x0 and x1; its inner flats lie on Yd = 0, one of them centered on `crest`.
    holes: (x, z, radius)."""
    s, d, a, w, v = t.CONTAINER_WALL_SHEET_T, t.CONTAINER_CORRUGATION_DEPTH, t.CONTAINER_CORR_CREST / 2, t.CONTAINER_CORR_WEB, t.CONTAINER_CORR_VALLEY
    n0, n1 = math.floor((x0 - crest) / t.CONTAINER_CORR_PITCH) - 1, math.ceil((x1 - crest) / t.CONTAINER_CORR_PITCH) + 1
    face = [(crest + k * t.CONTAINER_CORR_PITCH + dx, y) for k in range(n0, n1 + 1) for dx, y in ((-a, 0), (a, 0), (a + w, s - d), (a + w + v, s - d))]
    sheet = K.prism(face + [(x, y - s) for x, y in reversed(face)], z0, z1 - z0)
    far = 4 * t.CONTAINER_CORR_PITCH
    return K.cut(sheet, K.box(x0 - far, -100, z0 - 1, far, 200, z1 - z0 + 2), K.box(x1, -100, z0 - 1, far, 200, z1 - z0 + 2),
                 *(K.rod((x, -100, z), (0, 1, 0), r, 200) for x, z, r in holes))


def lip_xs(a, b):
    """Lip screw stations along a lip from a to b."""
    n, e = t.lip_screw_n(b - a), t.SHELF_LIP_SCREW_END
    return [a + e + k * (b - a - 2 * e) / (n - 1) for k in range(n)]


def _hinge():
    """→ (wall leaf, shelf leaf, pin) of the piano hinge, its knuckles alternating along the pin."""
    n = round(W / KNUCKLE)
    p = W / n
    out = []
    for own, leaf in ((0, K.box(X0, PIN_Y - BARREL / 2, PIN_Z - LEAF, W, LT, LEAF)), (1, K.box(X0, PIN_Y, TOP, W, LEAF, LT))):
        slots = [K.rod((X0 + k * p - 0.3, PIN_Y, PIN_Z), (1, 0, 0), BARREL / 2 + 0.3, p + 0.6) for k in range(n) if k % 2 != own]
        tubes = [K.rod((X0 + k * p, PIN_Y, PIN_Z), (1, 0, 0), BARREL / 2, p) for k in range(own, n, 2)]
        out.append(K.cut(K.join(K.cut(leaf, *slots), *tubes), K.rod((X0 - 1, PIN_Y, PIN_Z), (1, 0, 0), P.IN / 8 + 0.1, W + 2)))
    return *out, K.rod((X0, PIN_Y, PIN_Z), (1, 0, 0), P.IN / 8, W)


def _link(x, a, b, w, d, flat):
    """One closed link of wire d in the plane X = x from a to b (Yd, Z), outer width w; `flat` turns it a quarter about its length."""
    L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    r = (w - d) / 2
    q = lambda s, e: (x + e, a[0] + s * u[0], a[1] + s * u[1]) if flat else (x, a[0] + s * u[0] - e * u[1], a[1] + s * u[1] + e * u[0])
    m = L / 2
    half = lambda s0, e0: K.hose([q(m, -r), q(s0, -r), q(s0, r), q(m, r)], d / 2, r * 0.98)
    return K.join(half(d / 2, 0), half(L - d / 2, 0))


def _stay(x):
    """Chain from the wall eye to the corner eye with a quick link at each end; the last link's slack is shared along the run."""
    a, b = (BT + EYE_UP, STAY_Z), (EYE_Y, TOP + EYE_UP)
    L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    at = lambda s: (a[0] + s * u[0], a[1] + s * u[1])
    grab = 12.5 - QL_D                                     # the quick link hangs in the eye's 25mm bore
    s0, s1 = grab, L - grab
    body = [_link(x, at(s0), at(s0 + QL_L), QL_W, QL_D, True), _link(x, at(s1 - QL_L), at(s1), QL_W, QL_D, True)]
    c0, c1 = s0 + QL_L - QL_D - WIRE, s1 - QL_L + QL_D + WIRE
    n = 2 * round((c1 - c0 - 2 * WIRE) / LINK / 2 - 0.5) + 1
    p = (c1 - c0 - 2 * WIRE) / n
    body += [_link(x, at(c0 + k * p), at(c0 + k * p + p + 2 * WIRE), LINK_W, WIRE, k % 2 == 1) for k in range(n)]
    return K.join(*body)


def _plate_welds(x, z0, z1, length):
    """3mm fillets along a wall plate's bottom and top edges, centered on x: one leg on the plate's edge, one on the wall."""
    g = t.SHELF_WELD_LEG
    return K.join(*(K.bar([(x - length / 2, 0, z), (x - length / 2, g, z), (x - length / 2, 0, z + s * g)], (length, 0, 0)) for z, s in ((z0, -1), (z1, 1))))


def latch(what, at, along, off, **k):
    return bought.put("panel-apron-draw-latch", f"latch-{what}", f"Shelf transport latch, {what}", at, y=along, z=off, what=what, **k)


def shelf(on_wall=True):
    out = []
    add = lambda *a, **k: out.append(Part(*a, **k))
    lt, lip0 = t.SHELF_LIP_T, PIN_Y + LEAF
    add("board", "Shelf board", K.box(X0, PIN_Y, BOT, W, D, t.SHELF_T), "plywood", "ep-backing-panel", PLY, moves=True)
    add("lip-front", "Spill lip, front strip", K.box(X0 - lt, FRONT, BOT, t.SHELF_FRONT_LIP_L, lt, t.SHELF_LIP_EDGE_H), "HDPE", "ll-hdpe-housing", HDPE, moves=True)
    for key, x in (("lip-left", X0 - lt), ("lip-right", X1)):
        add(key, "Spill lip, end strip", K.box(x, lip0, BOT, lt, t.SHELF_END_LIP_L, t.SHELF_LIP_EDGE_H), "HDPE", "ll-hdpe-housing", HDPE, moves=True)
    add("lip-back", "Spill lip, back", K.box(X0, lip0, TOP, W, t.SHELF_BACK_LIP_T, t.SHELF_LIP_H), "HDPE", "tray-gutter-shim", "#CBD0D6", moves=True)
    wall, board, pin = _hinge()
    add("leaf-wall", "Piano hinge, wall leaf", wall, "stainless", "shelf-piano-hinge", SS)
    add("leaf-shelf", "Piano hinge, shelf leaf", board, "stainless", "shelf-piano-hinge", "#B7BCC4", moves=True)
    add("pin", "Piano hinge pin", pin, "stainless", "shelf-piano-hinge", "#8C929A", make="bought", plain=True)
    add("cleat", "Hinge cleat", K.box(X0, BT, CLEAT_Z, W, CT, CLEAT_H), "steel", "shelf-wall-cleat", ST)
    add("backing", "Hinge-backing plate", K.box(X0, 0, HB_Z, W, BT, HB_H), "steel", "shelf-wall-backing", STEEL)
    for k, x in enumerate(t.SHELF_FLATS_X):
        add(f"weld-hinge-{k + 1}", "Hinge-backing plate weld", _plate_welds(x, HB_Z, HB_Z + HB_H, t.SHELF_WELD_HINGE_L), "steel", "", WELD, make="weld")
        add(f"weld-anchor-{k + 1}", "Chain-anchor bar weld", _plate_welds(x, STAY_Z - ANCHOR / 2, STAY_Z + ANCHOR / 2, t.SHELF_WELD_HINGE_L), "steel", "", WELD, make="weld")
    add("anchor", "Chain-anchor bar", K.box(BAR_X0, 0, STAY_Z - ANCHOR / 2, t.SHELF_ANCHOR_L, BT, ANCHOR), "steel", "shelf-wall-backing", STEEL)
    for k, x in enumerate(EYE_X):
        add(f"stay-{k + 1}", "Chain stay with quick links", _stay(x), None, "shelf-chain", "#A9AEB6", make="bought")
    block = K.box(LX - LB_W / 2, BT, LB_Z, LB_W, UNDER - BT, LB_H)
    bore, deep = t.SHELF_LATCH_BORE
    block = K.cut(block, *(K.rod((x, UNDER - deep, LM_Z), (0, 1, 0), bore / 2, deep + 1) for x in LM_X))
    add("latch-block", "Latch keeper block", block, "plywood", "shelf-phenolic-ply", PLY)
    out += latch("keeper", (LX, UNDER, LATCH_Z0), (0, 0, -1), (0, 1, 0))
    for q in latch("lever", (LX, LATCH_Y0, BOT), (0, -1, 0), (0, 0, -1)) + latch("bail", (LX, LATCH_Y0, BOT), (0, -1, 0), (0, 0, -1), hang=True):
        q.moves = True
        out.append(q)
    if on_wall:
        add("wall", "Container wall", pinhole_wall(t.WALKWAY_NEAR_WIDE_X_L - 420, 2560, 0, t.C_HGT), "steel", "", "#C9C9C9", make="context")
    return out


def joints():
    J = []
    row = lambda *a, **k: P.bolt_row(J, *a, **k)
    row([(x, PIN_Y + GAUGE, TOP + LT) for x in XS], "Shelf-leaf screw", "91287A136", "bolt-m6x16-ss", (0, 0, -1), ["leaf-shelf"], LT, "board",
        nut="98965A320", wall=t.SHELF_T, hole=LEAF_HOLE)
    row([(x, BT + CT + LT, M6_Z) for x in XS], "Wall-leaf screw", "91287A136", "bolt-m6x16-ss", (0, -1, 0), ["leaf-wall"], LT, "cleat", tap=CT, hole=LEAF_HOLE, moves=False)
    row([(x, BT + CT, M8_Z) for x in XS], "Cleat bolt", "91280A526", "bolt-m8x16-zinc", (0, -1, 0), ["cleat"], CT, "backing", wall=BT, hole=CLEAT_M8_D,
        under=("91166A270",) * t.SHELF_CLEAT_WASHER_N, moves=False)
    row([(x, BT, STAY_Z) for x in EYE_X], "Wall eye bolt", "4843T13 cut 7mm", "shelf-wall-eye-bolt", (0, -1, 0), [], 0, "anchor", wall=BT, moves=False)
    row([(x, EYE_Y, TOP) for x in EYE_X], "Corner eye bolt", "4843T13 cut 18mm", "shelf-eye-bolt", (0, 0, -1), [], 0, "board", nut="98965A106", wall=t.SHELF_T)
    row([(x, UNDER - t.SHELF_LATCH_BORE[1], LM_Z) for x in LM_X], "Latch block screw", "91280A342", "walkway-clip-screw", (0, -1, 0), ["latch-block"], UNDER - BT - t.SHELF_LATCH_BORE[1],
        "anchor", wall=BT, under=("93475A250",), moves=False)
    six = lambda ends, d, key, th: row(ends, "Latch screw", "91070A252", "panel-apron-latch-screws", d, [key], th, "board" if key == "latch-lever" else "latch-block", hole=KB["hole"],
                                       tap=t.WS6_L - th, moves=key == "latch-lever")
    six([(LX + q * KB["keep_x"], UNDER + KB["keep_t"], KEEP_Z) for q in (-1, 1)], (0, -1, 0), "latch-keeper", KB["keep_t"])
    six([(LX, LATCH_Y0 - q, BOT - KB["base_t"]) for q in KB["base_holes"]], (0, 0, 1), "latch-lever", KB["base_t"])
    lt, mid = t.SHELF_LIP_T, BOT + t.SHELF_T / 2
    lip = lambda ends, d, key: row(ends, "Edge-lip screw", "91070A252", "panel-apron-latch-screws", d, [key], lt, "board", hole=4, tap=t.SHELF_EDGE_LIP_BITE)
    lip([(x, FRONT + lt, mid) for x in lip_xs(X0 - lt, X1 + lt)], (0, -1, 0), "lip-front")
    ys = lip_xs(PIN_Y + LEAF, FRONT)
    lip([(X0 - lt, y, mid) for y in ys], (1, 0, 0), "lip-left")
    lip([(X1 + lt, y, mid) for y in ys], (-1, 0, 0), "lip-right")
    row([(x, PIN_Y + LEAF + t.SHELF_BACK_LIP_T / 2, BOT) for x in lip_xs(X0, X1)], "Back-lip screw", "90031A201", "wood-screw-8x1-25", (0, 0, 1), ["board"], t.SHELF_T,
        "lip-back", tap=t.SHELF_BACK_LIP_BITE)
    return J


def neighbors():
    """What stands around the shelf: the deck, TAP-01's pipe, the battery bank, the electrical panel, and the cooler's transport place."""
    import electrical_def as E
    import walkway_def as W
    import water_clips_def
    import water_routes
    out = []

    def show(key, parts):
        for k, p in enumerate(parts):
            p.key, p.alpha, p.make = f"{key}-{k}", 1.0, "context"
            p.color = "#E4E4E0" if key == "deck" else p.color
            out.append(p)
    W.decks(lambda *a: out.append(Part(*a)) if a[0].startswith("deck-near") else None)
    show("deck", [out.pop() for _ in out[:]][::-1])
    near = [(p, *K.bounds(p.solid)) for p in water_routes.tap(swing=True)]
    riser = [p for p in water_clips_def.bare_wall() if K.bounds(p.solid)[1][0] < t.SHELF_X_R]
    show("tap", [p for p, lo, hi in near if hi[0] < X0 and lo[0] > X0 - 150] + riser)
    next(p for p in out if p.name.endswith("lever swing")).alpha = 0.2
    board, screws = E.panel()
    keep = {p.key: p for p in board if p.key in ("shelf", "shelf-side", "shelf-back", "back", "lip-l")}
    bank = [q for n, z in enumerate((t.BA_H_LO, t.BA_STACK_Z2), 1) for q in bought.put("lifepo4-100ah", f"pack-{n}", f"Battery {n} (12V 100Ah LiFePO4)", (t.BA_X, t.EP_FACE_YD, z))]
    bank += [q for n, z in enumerate(t.BA_STRAP_Z, 1) for q in bought.put("solar-stow-straps", f"strap-{n}", f"Battery {n} strap 1in", (t.BA_X, 0, z))]
    show("ba", bank + [keep[k] for k in ("shelf", "shelf-side", "shelf-back")]
         + [Part("", j.name, j.solid, "steel", j.reg, ST) for j in screws if j.name == "Shelf angle screw"])
    show("ep", [keep["back"], keep["lip-l"]])
    out += bought.put("evap-cooler-mc18m", "evap", "Evaporative cooler, transport place", (t.EVAP_STOW_X, t.EVAP_STOW_YD, t.EVAP_STOW_Z), make="context")
    return out


def build(on_wall=False, datum=False):
    """`datum` adds the corner where today's 3D models put the board, so that the viewer can find the shelf's place."""
    parts, J = shelf(on_wall), joints()
    if datum:
        parts.append(Part("datum", "datum", K.box(X0, t.SHELF_YD_NEAR, BOT, 1, 1, 1), None, "", ST, make="context"))
    b = next(p for p in parts if p.key == "backing")          # relief for the wall-leaf screw tips: no fastener grips here
    b.solid = K.cut(b.solid, *(K.rod((x, -1, M6_Z), (0, 1, 0), RELIEF / 2, BT + 2) for x in XS))
    return P.build(parts, J)


def stowed(parts, J, keys=MOVING):
    """→ (parts, joints) of the shelf folded up about the hinge pin and latched."""
    m = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
    pin = (X0, PIN_Y, PIN_Z)
    turn = lambda q: (q[0], PIN_Y - (q[2] - PIN_Z), PIN_Z + q[1] - PIN_Y)
    shut = latch("bail", (LX, LATCH_Y0, BOT), (0, -1, 0), (0, 0, -1))[0].solid
    held = {p.key for p in parts if p.key.startswith(keys)}
    ups = lambda j: held & {*j.through, j.into} and j.name != "Wall-leaf screw"
    return ([replace(p, solid=K.place(shut if p.key == "latch-bail" else p.solid, m, pin, pin)) if p.key in held else p for p in parts],
            [replace(j, solid=K.place(j.solid, m, pin, pin), at=turn(j.at), d=(j.d[0], -j.d[2], j.d[1])) if ups(j) else j for j in J])


def folded(parts, J, keys=MOVING):
    """The moving half of stowed(), for the views that show it by itself: [(solid, color)]."""
    P1, J1 = stowed(parts, J, keys)
    return [(q.solid, q.color) for p, q in zip(parts, P1) if p is not q] + [(q.solid, "#B9BDC4") for j, q in zip(J, J1) if j is not q]


# The parts of today's 3D models this definition replaces, and which old part's place each new one takes (tag, node).
SWAP = {"old": r"Chem Shelf", "anchor": ("Chem Shelf (board, deployed)", "datum"), "build": {"datum": True}, "skip": ("datum",), "like": {}}
