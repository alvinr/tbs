# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""part.py — what every system's definition is made of: parts, joints, and the fastener catalog.

A part is a solid plus its material and registry key. A joint is one fastener: the catalog number, where its head bears,
which way it points and what it passes through; build() cuts the holes in the parts from it, so a hole cannot be without its
fastener. Nothing here draws threads: the sheets draw a joint's internals from the same record.
"""
import math
import os
import sys
from dataclasses import dataclass, field, replace

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "generators"))

import kernel as K                                                          # noqa: E402
import tbs_constants as t                                                   # noqa: E402

IN = 25.4
RHO = {"6061": 2700, "6063": 2700, "5052": 2680, "aluminum": 2710, "steel": 7850, "stainless": 7930, "HDPE": 950, "plywood": 550, "PVC": 1400, "acetal": 1410, "neoprene": 1230, "SBR": 1500, "felt": 200}     # kg/m³
AL, ST, SS, FOAM, PLY = "#C8D8E8", "#B0B0B8", "#C9CCD2", "#3A3A3A", "#C8A060"

# Fasteners not yet in tbs_constants.FASTENERS, read off the drawings in eng-specs/
CATALOG = t.FASTENERS | {
    "91294A337": dict(kind="flat", d=10, L=50, head_d=20, head_h=5.5, key=6),
    "91294A336": dict(kind="flat", d=10, L=45, head_d=20, head_h=5.5, key=6),
    "92314A787": dict(kind="hex", d=10, L=25, head_af=17, head_h=6.4),
    "92605A127": dict(kind="set", d=6, L=8, key=3),
    "97525A425": dict(kind="rivet", d=0.125 * IN, L=0.400 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.188 * IN, 0.250 * IN)),
    "97525A430": dict(kind="rivet", d=0.125 * IN, L=0.462 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.251 * IN, 0.312 * IN)),
    "97525A435": dict(kind="rivet", d=0.125 * IN, L=0.500 * IN, head_d=0.262 * IN, head_h=0.036 * IN, mandrel=0.076 * IN, grip=(0.313 * IN, 0.375 * IN)),
    "97525A440": dict(kind="rivet", d=0.125 * IN, L=0.650 * IN, head_d=0.250 * IN, head_h=0.040 * IN, mandrel=0.076 * IN, grip=(0.376 * IN, 0.500 * IN)),
    "95105A183": dict(kind="rivnut", d=6, L=14.7, flange_d=12.7, flange_t=0.8, body_d=9.9, set_L=9.7, drill=10, grip=(0.7, 4.2)),
}
CATALOG |= {
    "91287A113": dict(kind="hex", d=4, L=12, head_af=7, head_h=2.8),
    "96016A501": dict(kind="knob", d=6, L=10, head_d=38, head_h=12.2, hub_d=16, hub_h=1, color="#2A2A2A"),
    "91247A722": dict(kind="hex", d=12.7, L=63.5, head_af=19.05, head_h=7.95),
    "90101A252": dict(kind="nyloc", d=12.7, af=19.05, h=7.94),
    "6267T43": dict(kind="pan", d=6, L=t.FP_LOCK_STUD_L, head_d=t.FP_LOCK_LEVER_HUB_D, head_h=t.FP_LOCK_LEVER_HUB_H, color="#C0202A"),
}
_EYE = dict(kind="eye", d=8, L=32, head_d=42, bore=25, collar_d=18, head_h=51)      # 32mm of thread as bought
CATALOG["2907T56"] = dict(kind="knob", d=6, L=t.FP_TR_BRAKE_STUD, head_d=t.FP_TR_BRAKE_KNOB_D, head_h=t.FP_TR_BRAKE_KNOB_H, hub_d=t.FP_TR_BRAKE_HUB_D, hub_h=t.FP_TR_BRAKE_HUB_H, color="#5A5A62")
CATALOG["92235A238"] = dict(kind="cap", d=t.PDH_RS_D, L=t.PDH_RS_L, head_d=t.PDH_RS_HEAD_D, head_h=t.PDH_RS_HEAD_H, flange_d=t.PDH_RS_FLANGE_D, flange_t=t.PDH_RS_FLANGE_T, color="#2A2A2A")
CATALOG |= {
    "91287A136": dict(kind="hex", d=6, L=16, head_af=10, head_h=4),
    "91280A526": dict(kind="hex", d=8, L=16, head_af=13, head_h=5.3),
    "98965A320": dict(kind="teenut", d=6, L=12.1, flange_d=19, flange_t=1.2, body_d=7.5, drill=8),
    "98965A106": dict(kind="teenut", d=8, L=17.3, flange_d=22, flange_t=1.4, body_d=9.4, drill=9.5),
    "4843T13": _EYE, f"4843T13 cut {t.SHELF_EYE_CUT_BOARD}mm": _EYE | dict(L=t.SHELF_EYE_CUT_BOARD), f"4843T13 cut {t.SHELF_EYE_CUT_WALL}mm": _EYE | dict(L=t.SHELF_EYE_CUT_WALL),
    "91070A252": dict(kind="pan", d=0.138 * IN, L=0.625 * IN, head_d=0.270 * IN, head_h=0.090 * IN),
}
CATALOG |= {
    "31-MBI-5-12": dict(kind="pan", d=5, L=12, head_d=t.PSH_SCREW_HEAD[0], head_h=t.PSH_SCREW_HEAD[1]),
    "DIN 929 M5": dict(kind="weldnut", d=5, af=t.PSH_WELD_NUT[0], h=t.PSH_WELD_NUT[1]),
}
PITCH = {3: 0.5, 4: 0.7, 5: 0.8, 6: 1.0, 8: 1.25, 10: 1.5, 12: 1.75, 12.7: 1.95, 16: 2.0, 19: 2.54}
TAP_DRILL = {3: 2.5, 4: 3.3, 5: 4.2, 6: 5.0, 8: 6.8, 10: 8.5, 12: 10.2, 16: 14.0}
CLEAR = {3: 3.4, 4: 4.5, 5: 5.5, 6: 6.35, 8: 9.0, 10: 11.0, 12: 13.0, 16: 17.0}
THREAD = {                    # screws whose thread is not a metric one, or stops short of the head: (threads per inch, inches of thread), None where the data sheet gives none
    "90031A199": (None, 0.667), "90031A201": (None, 1.0), "90031A205": (None, 1.333), "90190A313": (10, None), "91070A252": (18, None),
    "90822A580": (14, None), "12-14x1-1/4": (14, None), "90822A536": (14, None), "90415A129": (16, None), "92485A705": (20, None),
}
SELF_DRILL = ("flange_hex", "wood")                       # kinds that cut their own hole in the last part
POINT = {                     # screws with a point, inside their length: inches from its start to the tip · for a drill point its diameter and the cone on its end · for a blunt one the end's
    "90031A199": (0.14,), "90031A201": (0.14,), "90031A205": (0.14,), "91070A252": (0.125,), "90190A313": (0.18,),
    "#10x1in": (0.152,),                                  # as 90294A245, the #10 wood screw on file: this one is any brand's
    "90822A580": (0.281, 0.122, 0.043), "12-14x1-1/4": (0.281, 0.122, 0.043), "90822A536": (0.313, 0.151, 0.052), "90415A129": (0.3, 0.108, 0.038),
    "92485A705": (0.176, 0.176),
}


@dataclass
class Part:
    key: str
    name: str
    solid: object
    mat: str
    reg: str                      # parts.py key
    color: str
    moves: bool = False           # turns or slides with the moving half of its assembly
    make: str = "made"            # made | bought | weld | context
    alpha: float = 1.0
    blank: object = None          # the solid before its joints were drilled
    plain: bool = False           # a pin or spindle: sections show it whole, without hatching
    tag: str = ""                 # the tag that switches it in the 3D view
    held: tuple = ()              # a clip's block: the point of its board behind the pipe, the way out from it, and its screw (catalog number, length)
    own: str = ""                 # the definition it comes from, where the whole container is put together
    line: object = None           # the pipe, hose or cable it is a piece of


def numbered(parts):
    """The parts with their names for keys, the second of a name marked " #2" and so on, so that a drawing can pick them."""
    out, seen = [], {}
    for p in parts:
        seen[p.name] = n = seen.get(p.name, 0) + 1
        p.key = p.name + (f" #{n}" if n > 1 else "")
        out.append(p)
    return out


@dataclass
class Joint:
    name: str                     # the pattern it belongs to
    spec: str
    reg: str
    at: tuple                     # face of the first part under the head (flat head: center of the flush face)
    d: tuple                      # unit vector, head → tip
    through: list                 # part keys, head side first
    grip: float                   # that face → far face of the last part it passes through
    into: str = None              # tapped part, or the wall a rivet nut sits in
    tap: float = 0                # full-thread depth in `into`; 0 = tapped right through
    lead: float = 2               # how much deeper than the full thread a blind hole is drilled
    nut: str = None               # rivet nut set in `into`
    washer: float = 0             # backup washer under a formed rivet tail, part of the grip
    moves: bool = True
    solid: object = field(default=None, repr=False)
    under: tuple = ()             # catalog numbers between the head and the first part
    back: tuple = ()              # catalog numbers after the last part, in order: washers, then the nut
    hole: float = 0               # clearance hole, where it is not the standard one
    sink: float = 0               # tee-nut in `into`: how deep its flange is let into the far face
    wall: float = 0               # thickness of `into` where the fastener goes in, when it is tapped or riveted through
    own: str = ""

    @property
    def cat(self):
        return CATALOG[self.spec]

    @property
    def az(self):
        return math.degrees(math.atan2(self.at[1], self.at[0])) % 360


def beside(made, *keys, prefix="wk-"):
    """(parts, joints) of a neighbor system for a drawing's context, `prefix` before their keys: the parts whose key starts with one of `keys`, welds left out."""
    parts = [replace(p, key=prefix + p.key, mat=p.mat or "steel", make="context", plain=True) for p in made[0] if p.key.startswith(keys or "") and p.make != "weld"]
    here = {p.key for p in parts}
    J = [replace(j, through=[prefix + q for q in j.through]) for j in made[1]]
    return parts, [j for j in J if here & set(j.through)]


def thick(spec):
    """How much of the stack a washer or nut takes."""
    c = CATALOG[spec]
    return sum(c["t"]) / 2 if "t" in c else c["h"]


def polar(r, az, z):
    return r * math.cos(math.radians(az)), r * math.sin(math.radians(az)), z


def rect(r0, r1, z0, z1):
    return [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]


def tube(x, y, z, L, w, h, wall, axis):
    """Hollow rectangular stock with its corner at (x, y, z), running L along `axis`; w and h are its outer sizes."""
    if axis == "z":
        return K.cut(K.box(x, y, z, w, h, L), K.box(x + wall, y + wall, z - 1, w - 2 * wall, h - 2 * wall, L + 2))
    if axis == "y":
        return K.cut(K.box(x, y, z, w, L, h), K.box(x + wall, y - 1, z + wall, w - 2 * wall, L + 2, h - 2 * wall))
    return K.cut(K.box(x, y, z, L, w, h), K.box(x - 1, y + wall, z + wall, L + 2, w - 2 * wall, h - 2 * wall))


def cap_weld(x, y, lx, ly, z, q, up=1):
    """The bevel weld round a plate let into a tube's open end at height z, flush with it: four three-sided bars of leg q along the opening's edges."""
    runs = [(a, y, d, 0, (0, ly, 0)) for a, d in ((x, 1), (x + lx, -1))] + [(x, b, 0, d, (lx, 0, 0)) for b, d in ((y, 1), (y + ly, -1))]
    return [K.bar([(a, b, z), (a + q * u, b + q * v, z), (a, b, z - up * q)], run) for a, b, u, v, run in runs]


def move(p, d, s):
    return tuple(a + b * s for a, b in zip(p, d))


def shank(spec):
    """Outline of a screw under its head: [(mm from the seat, radius)], its point included."""
    c, p = CATALOG[spec], [q * IN for q in POINT.get(spec, ())]
    L, r = c["L"], c["d"] / 2
    if not p:
        return [(0, r), (L, r)]
    body = [(0, r), (L - p[0], r)]
    if len(p) == 3:
        return [*body, (L - p[0], p[1] / 2), (L - p[2], p[1] / 2), (L, 0)]
    return [*body, (L, p[1] / 2 if len(p) == 2 else 0)]


def turned_along(p, d, rows):
    """The solid of an outline [(distance, radius)] turned about the line from p along d."""
    return K.join(*(K.rod(move(p, d, a), d, r, b - a) if abs(r - s) < 1e-6 else K.cone(move(p, d, a), d, r, s, b - a) for (a, r), (b, s) in zip(rows, rows[1:]) if b - a > 1e-6))


def pilot(spec, at, d, grip):
    """The hole a pointed wood screw leaves in the part it bites into: its own shape at the thread's root."""
    rows = [(u, 0.8 * r) for u, r in shank(spec)[1:]]
    return turned_along(at, d, [(grip - 0.5, rows[0][1]), *rows])


def drill(j):
    """[(part key, cutting tool)] for one joint."""
    c, out = j.cat, []
    dia = j.hole or (t.LT_RIVET_HOLE if c["kind"] == "rivet" else CLEAR.get(c["d"], c["d"] + 0.5))
    if c["kind"] == "set":
        dia = TAP_DRILL[c["d"]]
    for i, key in enumerate(j.through):
        tool = K.rod(move(j.at, j.d, -2), j.d, dia / 2, j.grip + 2.5)
        if i == 0 and c["kind"] == "flat":
            r = (c["head_d"] + 0.5) / 2                                # as LT_SEAT_CSK_D: the head seats flush
            tool = K.join(tool, K.cone(move(j.at, j.d, -1), j.d, r + 1, dia / 2, r + 1 - dia / 2))
        out.append((key, tool))
    if j.nut and CATALOG[j.nut]["kind"] == "teenut":
        n, far = CATALOG[j.nut], move(j.at, j.d, j.grip + j.wall)
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 1), j.d, n["drill"] / 2, j.wall + 2)))
        if j.sink:
            out.append((j.into, K.rod(move(far, j.d, -j.sink), j.d, (n["flange_d"] + 1) / 2, j.sink + 1)))
    elif j.nut:
        n = CATALOG[j.nut]
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 1), j.d, n["drill"] / 2, n["flange_t"] + n["grip"][1] + 1)))
    elif c["kind"] == "set" and j.into:
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 1), j.d, TAP_DRILL[c["d"]] / 2, c["L"] - j.grip + 1)))
    elif j.into and len(POINT.get(j.spec, ())) == 1:
        out.append((j.into, pilot(j.spec, j.at, j.d, j.grip)))
    elif j.into:
        core = TAP_DRILL.get(c["d"], c["d"] * 0.8)
        out.append((j.into, K.rod(move(j.at, j.d, j.grip - 0.5), j.d, core / 2, (j.tap + j.lead if j.tap else 40) + 0.5)))
    return out


def tail(j):
    """Set rivet: drawn length and diameter of the formed tail (schematic: the datasheet gives no set size)."""
    return max(1.5, (j.cat["L"] - j.grip) * 0.6), 1.5 * j.cat["d"]


def _teenut(j):
    n, far, back = CATALOG[j.nut], move(j.at, j.d, j.grip + j.wall - j.sink), tuple(-v for v in j.d)
    return K.rod(far, j.d, n["flange_d"] / 2, n["flange_t"]), K.rod(far, back, n["body_d"] / 2, n["L"] - n["flange_t"])


def hardware(j):
    """The fastener's outer shape for the 3D view."""
    c, back = j.cat, tuple(-v for v in j.d)
    r = c["d"] / 2
    seat = move(j.at, back, sum(thick(q) for q in j.under))
    rows = []
    p = seat
    for q in reversed(j.under):
        rows.append(K.rod(p, j.d, CATALOG[q]["od"] / 2, thick(q)))
        p = move(p, j.d, thick(q))
    p = move(j.at, j.d, j.grip)
    for q in j.back:
        w = CATALOG[q]
        rows.append(K.rod(p, j.d, w["od"] / 2, thick(q)) if "od" in w else K.hexagon(p, j.d, w["af"], w["h"]))
        p = move(p, j.d, thick(q))
    if c["kind"] == "flat":
        n = c["head_d"] / 2 - r
        return K.join(turned_along(j.at, j.d, shank(j.spec)), K.cone(j.at, j.d, c["head_d"] / 2, r, n), *rows)
    if c["kind"] == "set":
        return K.rod(j.at, j.d, r, c["L"])
    if c["kind"] == "rivet":
        n, w = tail(j)
        return K.join(K.rod(j.at, j.d, r, j.grip), K.cone(j.at, back, c["head_d"] / 2, c["head_d"] / 4, c["head_h"]), K.rod(move(j.at, j.d, j.grip), j.d, w / 2, n))
    if c["kind"] == "knob":
        u = (0, 0, 1) if abs(j.d[2]) < 0.9 else (1, 0, 0)
        w = (back[1] * u[2] - back[2] * u[1], back[2] * u[0] - back[0] * u[2], back[0] * u[1] - back[1] * u[0])
        rim = [(c["head_d"] / 2 - (5 if k % 2 else 0), math.radians(k * 360 / 14)) for k in range(14)]
        star = [move(move(move(j.at, back, c["hub_h"]), w, q * math.cos(a)), u, q * math.sin(a)) for q, a in rim]
        return K.join(K.rod(j.at, j.d, r, c["L"]), K.rod(j.at, back, c["hub_d"] / 2, c["hub_h"]), K.bar(star, [q * (c["head_h"] - c["hub_h"]) for q in back]))
    if c["kind"] == "eye":
        u, rod = [(0, 0, 1), (0, 1, 0)][abs(j.d[2]) > 0.9], (c["head_d"] - c["bore"]) / 4
        w = (u[1] * back[2] - u[2] * back[1], u[2] * back[0] - u[0] * back[2], u[0] * back[1] - u[1] * back[0])
        torus = K.turned([(c["bore"] / 2 + rod * (1 + math.cos(math.pi * k / 14)), rod * math.sin(math.pi * k / 14)) for k in range(28)])
        body = K.join(K.rod(j.at, j.d, r, c["L"]), K.rod(j.at, back, c["collar_d"] / 2, c["head_h"] - c["head_d"] + rod),
                      K.place(torus, list(zip(u, back, w)), (0, 0, 0), move(j.at, back, c["head_h"] - c["head_d"] / 2)))
        return K.join(body, *_teenut(j)) if j.nut else body
    head = K.hexagon(seat, back, c["head_af"], c["head_h"]) if "head_af" in c else K.rod(seat, back, c["head_d"] / 2, c["head_h"])
    body = K.join(turned_along(seat, j.d, shank(j.spec)), head, *([K.rod(seat, back, c["flange_d"] / 2, c.get("flange_t", c["head_h"] / 4))] if "flange_d" in c else []), *rows)
    if j.nut and CATALOG[j.nut]["kind"] == "teenut":
        return K.join(body, *_teenut(j))
    if j.nut:
        n = CATALOG[j.nut]
        p = move(j.at, j.d, j.grip)
        body = K.join(body, K.rod(p, j.d, n["flange_d"] / 2, n["flange_t"]), K.rod(p, j.d, n["body_d"] / 2, n["flange_t"] + n["set_L"]))
    return body


def wall_stud(out, key, tag, x, z, face, board):
    """An M6 CD weld stud on the wall's inner flat (Yd 0), its washer and nyloc nut on the board's room face, and the board's hole."""
    y = (0, 1, 0)
    row = [("stud", "wall stud M6", K.rod((x, 0, z), y, t.WALL_STUD_D / 2, t.WALL_STUD_L), "wall-stud-m6"),
           ("washer", "wall stud washer", K.cut(K.rod((x, face, z), y, t.WALL_STUD_WASHER_OD / 2, t.FILTER_WASHER_T), K.rod((x, face - 1, z), y, 3.2, t.FILTER_WASHER_T + 2)), "filter-washer"),
           ("nut", "wall stud nut M6", K.cut(K.hexagon((x, face + t.FILTER_WASHER_T, z), y, t.WALL_STUD_NUT_AF, t.WALL_STUD_NUT_H), K.rod((x, face, z), y, 3, t.WALL_STUD_NUT_H + 5)), "nut-m6-nyloc")]
    out += [Part(f"{key}-{k}", f"{tag} {name}", solid, "steel", reg, ST, make="bought", plain=True) for k, name, solid, reg in row]
    b = next(p for p in out if p.key == board)
    b.solid = K.cut(b.solid, K.rod((x, -1, z), y, t.WALL_STUD_HOLE_D / 2, face + 2))


def build(parts, js):
    """→ (parts, joints): every joint's holes cut in the parts it holds."""
    tools = {}
    for j in js:
        for key, tool in drill(j):
            tools.setdefault(key, []).append(tool)
        j.solid = hardware(j)
    unknown = set(tools) - {p.key for p in parts}
    if unknown:
        raise RuntimeError(f"joints name parts that do not exist: {unknown}")
    for p in parts:
        p.blank = p.solid
        p.solid = K.cut(p.solid, *tools.get(p.key, []))
    return parts, js


def bolt_row(js, ends, *a, **k):
    """One Joint per point of `ends`, otherwise alike."""
    js += [Joint(a[0], a[1], a[2], p, *a[3:], **k) for p in ends]
