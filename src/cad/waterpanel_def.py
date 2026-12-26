# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""waterpanel_def.py — the two plumbing panels' plywood, brackets and fasteners, defined once: the corridor panel (rear panel, pump
shirt, spacer blocks, drain-riser spines, mouth spine, side support boards with their L-brackets) and the pinhole-wall filter
skid (backing, standoff and mounting blocks, rest rails). Pumps, filters, valves, pipes, clips and switches are the 3D
model's own, borrowed as they stand.

Container coordinates: X along the container toward the sealed end, Yd from the pinhole wall, Z up. corridor() and skid() build
one panel each; build() is the corridor panel, which the 3D view swaps in here, and waterpanel_skid_def swaps in the skid.
"""
import borrow                                               # first: it records what the model builders below draw
import generate_corridor_water_panel as cp
import generate_pinhole_water_panel as pw
import kernel as K
import part as P
import tbs_constants as t
import water_clips_def
from part import CATALOG, PLY, RHO, ST, Joint, Part         # noqa: F401  (the viewer reads RHO here)

E, L, A = cp.EQT, t.SIDE_ANGLE_LEG, t.STEEL_ANGLE_T
YN, YB = cp.YD_NEAR + cp.S, t.CPANEL_YD_FAR                  # both panel boards' Yd edges
BLOCK, OFFCUT = "#E2C79A", "#D8B682"
SP1_HOLE = 6.6                                               # M6 clearance in the bracket's landing leg (IBC frame Plate 6)
EAR_SCREW_X = 60                                             # filter bracket screws ± from the housing center: the bracket publishes no drawing
RAIL_SCREWS, RAIL_END = 5, 25                                # rest-rail screws per rail, first one from the rail's end
HOSE_D = 2 * cp.RP + 3                                       # braided jumper over its ½in barbs: nominal

CATALOG.setdefault("90031A201", dict(kind="flat", d=t.WS8_D, L=t.WS8_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))
CATALOG.setdefault("92485A705", dict(kind="flat", d=t.SP2_SCREW_D, L=t.SP2_SCREW_L, head_d=t.SP2_SCREW_HEAD_D, head_h=t.SP2_SCREW_HEAD_H, key=4))
CATALOG.setdefault("90031A205", dict(kind="flat", d=t.WS8_D, L=pw.SKID_BLOCK_SCREW_L, head_d=t.WS8_HEAD_D, head_h=2.5, key=3))
CATALOG.setdefault("92005A444", dict(kind="pan", d=6, L=t.FILTER_SCREW_L, head_d=12, head_h=4.6))
CATALOG.setdefault("91100A150", dict(od=18, id=6.4, t=(t.FILTER_WASHER_T, t.FILTER_WASHER_T)))


def adder(out):
    def add(key, name, solid, reg, color=PLY, mat="plywood", **k):
        out.append(Part(key, name, solid, mat, reg, color, **k))
    return add


def corner_cut(y, s):
    """A bottom corner of the rear panel, off at 45° over the frame's weld there. s: +1 at the near corner."""
    c, z = t.CPANEL_CORNER_CUT, cp.CPANEL_Z0
    return K.bar([(cp.BACK_X - 1, y - s, z - 1), (cp.BACK_X - 1, y + s * (c + 1), z - 1), (cp.BACK_X - 1, y - s, z + c + 1)], (E + 2, 0, 0))


def block_screws(out, J, *names):
    """The clips' plywood blocks: glued, and one flat head each from the back of the board they stand on."""
    for at, n, spec, L in water_clips_def.screws(*names):
        back = tuple(p - E * q for p, q in zip(at, n))
        mid = tuple(p - E / 2 * q for p, q in zip(at, n))
        board = next(p.key for p in out if p.mat == "plywood" and all(a < m < b for m, a, b in zip(mid, *K.bounds(p.solid))))
        J.append(Joint("Clip block screw", spec, "wood-screw-8x2" if L == t.SKID_BLOCK_SCREW_L else "wood-screw-8x1-25", back, n, [board], E, hole=t.WS8_D + 0.3))


def corridor():
    out, J = [], []
    add = adder(out)
    hx = lambda board_x, holes: [K.rod((board_x - 1, y, z), (1, 0, 0), r, E + 2) for y, z, r in holes]
    ply = "corridor-panel-ply-18"
    add("rear", "Rear panel (18mm exterior ply)", K.cut(K.prism(cp.REAR_OUTLINE, cp.CPANEL_Z0, cp.PH_CUT), *hx(cp.BACK_X, cp.REAR_HOLES),
                                                        *(corner_cut(y, s) for y, s in ((YN, 1), (YN + cp.YW_CUT, -1)))), ply)
    add("shirt", "Pump-mount ply shirt (18mm)", K.cut(K.box(cp.SHIRT_X, YN, cp.SHIRT_Z0, E, cp.YW_CUT, cp.PANEL_TOP_Z - cp.SHIRT_Z0), *hx(cp.SHIRT_X, cp.SHIRT_HOLES),
                                                    *(K.box(cp.SHIRT_X - 1, a, c, E + 2, b - a, d - c) for a, b, c, d in cp.ACC_SHIRT_SLOTS)),
        "corridor-panel-shirt-ply", "#D2AC6C")
    for side, y, s, zs in (("n", YN, 1, cp.SHIRT_CLEAT_Z), ("f", cp.YD_FAR - cp.S, -1, cp.SHIRT_CLEAT_Z_FAR)):
        for i, z in enumerate(zs, 1):
            for k in range(cp.SHIRT_CLEAT_PLIES):
                add(f"block-{side}{i}-{k + 1}", f"Shirt-to-panel spacer block, ply {k + 1}",
                    K.box(cp.SHIRT_X + E + k * E, min(y, y + s * cp.SHIRT_CLEAT_W), z, E, cp.SHIRT_CLEAT_W, cp.SHIRT_CLEAT_H), "corridor-panel-shirt-ply", BLOCK)
            y1 = y + s * cp.SHIRT_SCREW_YD
            for q in (-1, 1):
                zq = z + cp.SHIRT_CLEAT_H / 2 + q * cp.SHIRT_SCREW_DZ
                for x, d, board, block in ((cp.SHIRT_X, 1, "shirt", 1), (cp.BACK_X + E, -1, "rear", cp.SHIRT_CLEAT_PLIES)):
                    J.append(Joint("RP3 screw", "90031A201", "wood-screw-8x1-25", (x, y1, zq), (d, 0, 0), [board], E, f"block-{side}{i}-{block}", hole=t.WS8_D + 0.3, tap=cp.SHIRT_SCREW_BITE))
    top = cp.spine_profile()
    add("spine-up", "Drain-riser upper spine (18mm ply)", K.bar([(x, cp.SPINE_FACE_NEAR, z) for x, z in top], (0, E, 0)), ply, "#CDA762")
    (x0, x1), (z0, z1), y0 = cp.LOW_SPINE_X, cp.LOW_SPINE_Z, cp.LOW_SPINE_YD0
    add("spine-low", "Drain-riser lower spine (18mm ply)", K.box(x0, y0, z0, x1 - x0, E, z1 - z0), ply, "#CDA762")
    (x0, x1), (z0, z1), y0 = cp.MOUTH_SPINE_X, cp.MOUTH_SPINE_Z, cp.MOUTH_SPINE_YD0
    add("mouth", "Mouth spine board (18mm ply)", K.cut(K.box(x0, y0, z0, x1 - x0, E, z1 - z0), K.rod((cp.MOUTH_RECYCLE_X, y0 - 1, cp.MOUTH_RECYCLE_Z), (0, 1, 0), cp.RPH, E + 2)), ply, "#CDA762")
    boards = {"upper": ("spine-up", "Drain-riser upper spine cleat (18mm ply)"), "lower": ("spine-low", "Drain-riser lower spine cleat (18mm ply)"), "mouth": ("mouth", "Mouth spine rear cleat (18mm ply)")}
    for i, (which, box, panel, dx, board, dy) in enumerate(cp.spine_cleats(), 1):
        on, name = boards[which]
        cleat = "mouth-cleat" if which == "mouth" else f"spine-cleat-{i}"
        add(cleat, name, K.box(*box), ply, BLOCK)
        P.bolt_row(J, panel, "Spine cleat screw, rear panel", "90031A205", "wood-screw-8x2", (dx, 0, 0), ["rear"], E, cleat, hole=t.WS8_D + 0.3, tap=t.SKID_BLOCK_SCREW_L - E)
        P.bolt_row(J, board, "Spine cleat screw, spine", "90031A201", "wood-screw-8x1-25", (0, dy, 0), [on], E, cleat, hole=t.WS8_D + 0.3, tap=t.WS8_L - E)
    for s in cp.support_board_specs():
        side_board(add, J, s)
    block_screws(out, J, "Station riser", "Riser P-clip", "Blue trunk")
    return P.build(out, J)


def side_board(add, J, s):
    """One pump-run support board on its four L-brackets: flat heads through each landing leg into tee-nuts seated from the corridor
    face, and two countersunk thread-cutting screws through the other leg into the post."""
    side, dd, (z0, z1) = s["side"], s["ddir"], s["z"]
    key = f"board-{side}"
    wins = [K.box(a, s["by"] - 1, c, b - a, s["t"] + 2, d - c) for a, b, c, d in s["cutouts"]]
    add(key, f"Pump-run support board ({side}, 18mm ply)", K.cut(K.box(s["x"][0], s["by"], z0, s["w"], s["t"], z1 - z0), *wins), "corridor-panel-ply-18", "#D6B27A")
    yw = s["back_yd"]
    for i, (px, q, bz) in enumerate(s["brackets"], 1):
        yc = yw - dd * A
        prof = [(px, yc), (px + q * L, yc), (px + q * L, yc + dd * A), (px + q * A, yc + dd * A), (px + q * A, yc + dd * L), (px, yc + dd * L)]
        brk = f"brk-{side}-{i}"
        add(brk, f"Support L-bracket ({side}, 1-1/4×1-1/4×3/16 angle)", K.prism(prof, bz - cp.SB_BRK_H / 2, cp.SB_BRK_H), "pump-support-brackets", ST, "steel")
        J.append(Joint("SP1 screw", "92125A240", "fp-clevis-screw", (px + q * t.SP1_HOLE_IN, yc, bz), (0, dd, 0), [brk], A, key, hole=SP1_HOLE, nut="98965A320", wall=E))
        for w in (-1, 1):
            J.append(Joint("SP2 screw", "92485A705", "bracket-tek-screws", (px + q * A, yc + dd * (A + L) / 2, bz + w * cp.SB_BRK_H / 4), (-q, 0, 0), [brk], A, hole=t.SP2_CLEAR_D))


def skid():
    out, J = [], []
    add = adder(out)
    x0, x1, z0, h = t.PWP_PANEL_X0, t.PWP_PANEL_X1, t.PWP_PANEL_Z0, t.PWP_PANEL_H
    for k, (a, b) in enumerate(((x0, t.PWP_JOINT_X), (t.PWP_JOINT_X, x1)), 1):
        add(f"back-{k}", f"Wall backing (18mm ply), half {k}", K.box(a, 0, z0, b - a, E, h), "pinhole-panel-ply-18")
    half = lambda x: "back-1" if x < t.PWP_JOINT_X else "back-2"
    for i, (x, z) in enumerate(((x, z) for x in t.PWP_STUD_X for z in t.PWP_STUD_Z), 1):
        P.wall_stud(out, f"wall-stud-{i}", "Filter board", x, z, E, half(x))
    sf, r0 = t.FILTER_STANDOFF_T, t.FILTER_BRACKET_W / 2
    zc = t.PWP_FILTER_CAP_Z
    for n, fx in enumerate((t.PWP_FILTER_X1, t.PWP_FILTER_X2, t.PWP_FILTER_X3), 1):
        add(f"standoff-{n}", f"Filter F{n} standoff block (ply offcut)", K.box(fx - r0, E, zc - t.FILTER_STANDOFF_H / 2, 2 * r0, sf, t.FILTER_STANDOFF_H), "filter-hdpe-spacer", BLOCK)
        add(f"ear-{n}", f"Filter F{n} bracket ear (FM25W-KIT)", K.box(fx - r0, E + sf, zc - t.FILTER_EAR_H / 2, 2 * r0, t.FILTER_EAR_T, t.FILTER_EAR_H), "filter-skid-frame", ST, None, make="bought")
        for q in (-1, 1):
            x = fx + q * EAR_SCREW_X
            J.append(Joint("Filter screw", "92005A444", "filter-machine-screws", (x, E + sf + t.FILTER_EAR_T, zc), (0, -1, 0), [f"ear-{n}", f"standoff-{n}"], t.FILTER_EAR_T + sf, half(x), nut="98965A320",
                           under=("91100A150",), sink=t.TEENUT_M6_CBORE_DEPTH, wall=E, hole=SP1_HOLE))
    for n, (name, bx, bz, w, d, bh) in enumerate(pw.skid_blocks(), 1):
        block = K.box(bx, E, bz, w, d, bh)
        if "cradle" in name:
            a, b, c, e = pw.ACC_CRADLE_SLOT
            block = K.cut(block, K.box(bx - 1, a, c, w + 2, b - a, e - c))
        add(f"mount-{n}", name, block, "pinhole-panel-ply-18", BLOCK)
        for z in (bz + pw.SKID_BLOCK_SCREW_IN, bz + bh - pw.SKID_BLOCK_SCREW_IN):
            J.append(Joint("Skid block screw", "90031A205", "wood-screw-8x2", (bx + w / 2, 0, z), (0, 1, 0), [half(bx + w / 2)], E, f"mount-{n}", hole=t.WS8_D + 0.3, tap=pw.SKID_BLOCK_SCREW_L - E))
    a, b = t.SOLAR_REST_LOW_X0, t.SOLAR_STOW_X0 + t.SOLAR_PANEL_L + t.SOLAR_REST_RAIL_OVER
    for n, z in enumerate(t.SOLAR_REST_RAIL_Z, 1):
        add(f"rail-{n}", "Solar rest rail (2x4)", K.box(a, E, z - t.SOLAR_REST_RAIL_H / 2, b - a, t.SOLAR_REST_RAIL_T, t.SOLAR_REST_RAIL_H), "solar-stow-kit", OFFCUT, "spruce")
        for i in range(RAIL_SCREWS):
            x = a + RAIL_END + i * (b - a - 2 * RAIL_END) / (RAIL_SCREWS - 1)
            J.append(Joint("Rest-rail screw", "90031A201", "wood-screw-8x1-25", (x, 0, z), (0, 1, 0), [half(x)], E, f"rail-{n}", hole=t.WS8_D + 0.3, tap=t.WS8_L - E))
    block_screws(out, J, "Skid")
    return P.build(out, J)


RHO.setdefault("spruce", 450)


def build():
    return corridor()


def joined(ruby):
    return ruby if isinstance(ruby, str) else "\n".join(ruby)


COVERED = ("Rear panel (18mm", "Pump-mount ply shirt", "Shirt-to-panel spacer block", "Drain-riser upper spine", "Drain-riser lower spine", "Mouth spine board",
           "Mouth spine rear cleat", "Drain-riser upper spine cleat", "Spine cleat screw", "Clip block back screw", "Filter board wall stud", "Pump-run support board", "Support L-bracket", "Wall backing (18mm ply), half 1", "Wall backing (18mm ply), half 2", "Solar rest rail", "Skid block back screw", "SV-02 mounting block",
           "3W-DV-02 mounting block", "ACC-02 cradle block", *(f"Filter F{n} {q}" for n in (1, 2, 3) for q in ("standoff block", "bracket ear")))
GHOST = ("arrow (ghost)", "handle swing")


def fitted(*builders):
    """The borrowed parts of these builders, less the ones defined here and the swing envelopes of the valve handles."""
    got, seen, hoses = [], {}, {}
    for b in builders:
        for p in borrow.parts(joined(b()), skip=COVERED):
            if any(q in p.name for q in GHOST):
                continue
            if p.name.endswith("flex jumper"):                   # drawn there as ribs flush with the pipe it covers
                hoses.setdefault(p.name, []).append(p)
                continue
            seen[p.name] = n = seen.get(p.name, 0) + 1
            p.key = p.name + (f" #{n}" if n > 1 else "")
            got.append(p)
    for name, ribs in hoses.items():
        ends = [K.bounds(q.solid) for q in ribs]
        lo, hi = [min(e[0][k] for e in ends) for k in range(3)], [max(e[1][k] for e in ends) for k in range(3)]
        n = max(range(3), key=lambda k: hi[k] - lo[k])
        at = [lo[k] if k == n else (lo[k] + hi[k]) / 2 for k in range(3)]
        body = K.rod(at, tuple(float(k == n) for k in range(3)), HOSE_D / 2, hi[n] - lo[n])
        got.append(Part(name, name, body, None, "", ribs[0].color, make="bought"))
    return got


def corridor_fit():
    """Everything the corridor boards carry, up to the X-port box in the end wall."""
    return fitted(cp.rear_panel, cp.equipment, cp.plumbing, cp.drains_ports, cp.drain_pump_switches, pw.kit, pw.skid_plumbing, pw.tap01_supply, pw.panel_power)


def skid_fit():
    return fitted(pw.kit, pw.skid_row, pw.skid_plumbing, pw.panel_power, pw.tap01_supply)


SWAP = {"old": r"Rear panel \(18mm|Pump-mount ply shirt|Shirt-to-panel spacer block|Drain-riser (upper|lower) spine|Mouth spine (board|rear cleat)|Pump-run support board|Support L-bracket|Spine cleat screw|Clip block back screw .*\((Station|Riser|Blue)",
        "anchor": ("Rear panel (18mm", "rear"),
        "like": {"shirt": "Pump-mount ply shirt", "block": "Shirt-to-panel spacer block", "spine-up": "Drain-riser upper spine", "spine-low": "Drain-riser lower spine (", "spine-cleat": "Drain-riser lower spine cleat",
                 "mouth-cleat": "Mouth spine rear cleat", "mouth": "Mouth spine board", "board-": "Pump-run support board", "brk-": "Support L-bracket", "SP1": "Support L-bracket", "SP2": "Support L-bracket",
                 "RP3": "Shirt-to-panel spacer block", "Spine cleat screw, rear": "Spine cleat screw #8 × 2in", "Spine cleat screw, spine": "Spine cleat screw #8 × 1-1/4in", "Clip block": "Clip block back screw #8 × 2in (Station"}}
