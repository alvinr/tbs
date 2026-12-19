#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_frame_cutlist.py — IBC stacking-frame MEMBER CUT LIST (Phase D fab-detail package).

Computes every cut member of the deep-4-leg restraint frame and the plumbing-corridor metal it carries from
the SAME constants and expressions the 3D builders use (`generate_corridor_water_panel.frame()`,
`tote_restraint()`, `support_boards()`, `ribbon_supports()`), and `check_against_model()` builds those
builders in-process and compares every member's size + quantity against what the 3D actually draws.
Emits a markdown table + a stock-ordering summary (linear length per section, so the shop can buy sticks).
Run:

    python3 src/generators/ibc_frame_cutlist.py            # print the cut list + stock summary
    python3 src/generators/ibc_frame_cutlist.py --inject   # write it into ibc-stacking-report.md
    python3 src/generators/ibc_frame_cutlist.py --check    # exit 1 if the cut list disagrees with the 3D

Lengths are the fabrication CUT sizes (member-to-member butt lengths); add saw kerf per shop practice.
"""
import inspect
import os
import re
import sys
from collections import Counter, namedtuple

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "models"))
sys.path.insert(0, os.path.dirname(__file__))
import generate_corridor_water_panel as cp   # noqa: E402  (frame geometry: FRONT_X/BACK_X/YD_*/TOP_Z/FRAME_BASE_Z/RIBBON_SUP_YD)
import generate_sketchup_model as ov          # noqa: E402  (IBC_FOOT_*/IBC_FRONT_*/FLOOR_PLATE_T/RWK_X_*/C_WID)
import tbs_constants as k                      # noqa: E402
try:
    from tbs_drawing import fmt_num           # noqa: E402
except ImportError:                            # dependency-free weight-gate path: only the masses are read there
    def fmt_num(v): return f"{v:g}"

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT = os.path.join(_ROOT, "docs", "ibc-stacking-report.md")

MM_PER_FT = 304.8
HOLE_CLR = 14            # Ø14 clearance for every M12 through-hole

# Literals that live in the 3D builders (tote_restraint / frame / support_boards) — mirrored here and
# policed by check_against_model(), so a 3D edit that changes one fails the check instead of drifting.
HANGER_T = 4             # wall-hanger inside plate thickness (Yd)
WH_PLATE_W = 60          # inside plate + exterior backing plate width (X)
EXT_PLATE_T = 8          # exterior backing plate thickness
WH_BOLT_BELOW = 61       # lower WH bolt below the bar seat
WH_BOLT_ABOVE = 58       # upper WH bolt above the bar top
WH_EDGE = 18             # WH hole centre from each plate end
CLEAT_T = 8              # bar-end L-cleat plate thickness
CLEAT_LEN_C = 90         # corridor-end (BC-C) L-cleat length along the bar
WH_SEAT_END = 70         # wall-end L-cleat's corridor end, from the wall face
WH_BOLT_YD = 28          # BC-W bolt, from the wall face
CLEAT_LEN_W = WH_SEAT_END - HANGER_T   # wall-end (BC-W) L-cleat length: from the inside plate's face (welded W5)
CLEAT_BOLT_C = 45        # BC-C bolt from the upright end of the L
CLEAT_BOLT_W = WH_BOLT_YD - HANGER_T   # BC-W bolt from the plate (welded) end of the L
SPREADER = (50, 40)      # L-cleat nut backing plate (Yd × Z), CLEAT_T thick
SPREADER_Z0 = 5          # spreader bottom above the bar seat
SUBPLATE_TAIL = 30       # sub-plate run past the back feet' +X edge
REAR_BRK_H = 60          # rear-panel bracket height (angle length)
SIDE_BRK_H = 50          # side-panel L-bracket height (angle length)
RIBBON_BAR = cp.RIBBON_SUP_BAR   # ribbon cross-beam flat bar width × thickness
N_LASH_RINGS = 8         # weld-on lashing rings (4 Yd stations × 2 tiers)
RHO_STEEL = 7850         # kg/m³


def geometry():
    """Every member dimension, from the 3D builders' constants/expressions."""
    S, ft, fp, fd = ov.IBC_FRAME_RHS, ov.IBC_FOOT_PLATE_T, ov.IBC_FOOT_PLATE, ov.IBC_FOOT_PLATE_D
    bar_d = ov.IBC_FRONT_BAR_D
    feet_x0 = [ux + S / 2 + (ov.IBC_FRONT_FOOT_DX if ux == cp.FRONT_X else 0.0) - fp / 2 for ux in (cp.FRONT_X, cp.BACK_X)]
    sub_x0, sub_x1 = min(feet_x0), max(feet_x0) + fp + SUBPLATE_TAIL
    boards = inspect.signature(cp.support_boards).parameters["sides"].default
    g = {
        "S": S, "bar_d": bar_d,
        "upright_L": cp.TOP_Z - cp.FRAME_BASE_Z,                   # uprights stand on the foot plate, which sits on the sub-plate
        "rail_yd_L": cp.RAIL_YD_L,                                # Yd ring rail (butts between uprights; whole-mm cut)
        "rail_x_L": cp.RAIL_X_L,                                  # X ring rail
        "front_rail": (ov.IBC_FRONT_RAIL_W, ov.IBC_FRONT_RAIL_H),  # narrowed FRONT bottom Yd rail (X × Z)
        "near_bar_L": cp.YD_NEAR - HANGER_T,                      # near-column bar: inside plate → upright
        "far_bar_L": (ov.C_WID - HANGER_T) - cp.YD_FAR,            # far-column bar
        "n_bars": 2 * 2 * k.IBC_FRONT_BAR_N_PER_TIER,             # 2 columns × 2 tiers × bars per tier
        "foot": (fp, fd, ft),
        "sub_plate": (sub_x1 - sub_x0, cp.YD_FAR - cp.YD_NEAR, ov.FLOOR_PLATE_T),
        "sub_x0": sub_x0,
        "feet_x0": feet_x0,
        "wh_plate_h": k.IBC_FRONT_BAR_W + WH_BOLT_BELOW + WH_BOLT_ABOVE + 2 * WH_EDGE,   # bolts straddle the 50mm bar
        "cleat_legs": (bar_d + CLEAT_T, k.IBC_FRONT_BAR_W + CLEAT_T),   # horizontal leg (incl. upstand) × upstand height (covers the bar front)
        "foot_bolts": [(round(x0 + fp / 2 + sx * k.IBC_FOOT_BOLT_PCD / 2 - sub_x0, 1), round(yb, 1))
                       for x0 in feet_x0 for sx in (-1, 1)
                       for yb in (fd - k.IBC_FOOT_BOLT_EDGE, (cp.YD_FAR - cp.YD_NEAR) - fd + k.IBC_FOOT_BOLT_EDGE)],   # sub-plate-local FA2 holes
        "n_rear_brk": len(cp.SHIRT_CLEAT_Z) + len(cp.SHIRT_CLEAT_Z_FAR),
        "n_side_brk": len(boards) * 2 * 2,                         # boards × 2 posts × 2 heights
        "ribbon_L": round(cp.RIBBON_SUP_X[1] - cp.RIBBON_SUP_X[0], 1),   # butts between the long beams' inner faces
        "n_ribbon": len(cp.RIBBON_SUP_YD),
        "angle": (k.STEEL_ANGLE_LEG, k.STEEL_ANGLE_T),
    }
    return g


# model = ((3D part name, as-built bbox dims or None for count-only, count), ...); a name ending in "*" is a prefix.
# kg = mass of one piece (section × length × RHO_STEEL; None = purchased); frame = counted in the frame weight.
Member = namedtuple("Member", "item sec mat size qty note model kg frame", defaults=(None, True))


def _kg(area_mm2, length_mm):
    return area_mm2 * length_mm * 1e-9 * RHO_STEEL


def members():
    g = geometry()
    S, bar_d = g["S"], g["bar_d"]
    fp, fd, ft = g["foot"]
    spL, spW, spT = g["sub_plate"]
    whh = g["wh_plate_h"]
    lh, lv = g["cleat_legs"]
    aL, aT = g["angle"]
    rw, rt = RIBBON_BAR
    frw, frh = g["front_rail"]
    sw, sh = SPREADER
    bw, bt = k.IBC_FRONT_BAR_W, k.IBC_FRONT_BAR_T
    A_SHS = S ** 2 - (S - 2 * k.IBC_FRAME_T) ** 2
    A_BAR = bw * bar_d - (bw - 2 * bt) * (bar_d - 2 * bt)
    A_L = lh * CLEAT_T + (lv - CLEAT_T) * CLEAT_T
    A_ANG = (2 * aL - aT) * aT
    RHS = f"{fmt_num(S)}×{fmt_num(S)}×3 SHS (2×2×0.120in)"
    BAR = f"{k.IBC_FRONT_BAR_W}×{bar_d}×{k.IBC_FRONT_BAR_T} RHS"
    ANG = f"1×1×3/16 angle ({fmt_num(aL)}×{fmt_num(aL)}×{fmt_num(aT)})"
    LSEC = f"{CLEAT_T} mm plate L ({fmt_num(lh)}×{fmt_num(lv)})"
    A500, A36 = "A500 Gr.B", "A36"
    n_up = 4
    return [
        Member("Corner upright", RHS, A500, f"{g['upright_L']:,.0f} mm", n_up,
               "full height; stands on the foot plate (which sits on the floor sub-plate)",
               (("Frame upright", (S, S, g["upright_L"]), n_up),), _kg(A_SHS, g["upright_L"])),
        Member("Ring rail — Yd (cross)", RHS, A500, f"{fmt_num(g['rail_yd_L'])} mm", 3,
               "top ring ×2 + back bottom rail; butts between uprights",
               (("Frame rail (Yd)", (S, g["rail_yd_L"], S), 3),), _kg(A_SHS, g["rail_yd_L"])),
        Member("Front bottom rail — Yd (narrowed)", f"{frw}×{frh} bar", A36, f"{fmt_num(g['rail_yd_L'])} mm", 1,
               f"{frw} mm wide × {frh} mm tall, flush with the front uprights' +X face — runs between the front foot bolts",
               (("Frame rail (Yd)", (frw, g["rail_yd_L"], frh), 1),), _kg(frw * frh, g["rail_yd_L"])),
        Member("Ring rail — X (deep)", RHS, A500, f"{fmt_num(g['rail_x_L'])} mm", 4,
               "2 rings × 2 Yd-faces; ties front↔back uprights",
               (("Frame rail (X)", (g["rail_x_L"], S, S), 4),), _kg(A_SHS, g["rail_x_L"])),
        Member("Front retaining bar", BAR, A500, f"{g['near_bar_L']:,.0f} mm", g["n_bars"],
               "2 per tote face; inside wall plate → upright (near + far columns identical length)",
               (("Front Retaining Bar", (bar_d, g["near_bar_L"], bw), g["n_bars"]),), _kg(A_BAR, g["near_bar_L"])),
        Member("Foot plate", f"{ft} mm plate", A36, f"{fp}×{fmt_num(fd)}×{ft} mm", 4,
               f"{k.IBC_FOOT_BOLT_N}× Ø{HOLE_CLR} holes, {k.IBC_FOOT_BOLT_PCD}mm apart, {k.IBC_FOOT_BOLT_EDGE}mm in from the "
               f"corridor-side edge (Plate 1)",
               (("Foot plate", (fp, fd, ft), 4),), _kg(fp * fd, ft)),
        Member("Floor-anchor sub-plate", f"{spT} mm plate", A36, f"{fmt_num(spL)}×{fmt_num(spW)}×{spT} mm", 1,
               f"{4 * k.IBC_FOOT_BOLT_N}× M12 tapped (FA2); TEK holes drilled to the surveyed cross-members (FA1, Plate 8)",
               (("Floor-anchor sub-plate", (spL, spW, spT), 1),), _kg(spL * spW, spT)),
        Member("Exterior wall backing plate", f"{EXT_PLATE_T} mm plate", A36, f"{WH_PLATE_W}×{fmt_num(whh)}×{EXT_PLATE_T} mm", g["n_bars"],
               "one per wall hanger, outside the side wall; spreads the M12×70 (WH) load into the corrugated wall (Plate 2)",
               (("IBC Wall Backing Plate (ext)", (WH_PLATE_W, EXT_PLATE_T, whh), g["n_bars"]),), _kg(WH_PLATE_W * whh, EXT_PLATE_T)),
        Member("Wall-hanger inside plate", f"{HANGER_T} mm plate", A36, f"{WH_PLATE_W}×{fmt_num(whh)}×{HANGER_T} mm", g["n_bars"],
               "inside the side wall; the wall-end L-cleat is welded to it (W5) (Plate 3)",
               (("Wall Hanger Plate", (WH_PLATE_W, HANGER_T, whh), g["n_bars"]),), _kg(WH_PLATE_W * whh, HANGER_T)),
        Member("Bar-end L-cleat — corridor (BC-C)", LSEC, A36, f"{CLEAT_LEN_C} mm long", g["n_bars"],
               f"bar drops into the L; 1× Ø{HOLE_CLR} at {CLEAT_BOLT_C} mm; upstand welded to the upright (W3) (Plate 4)",
               (("Bar cleat leg (BC-C)", (bar_d, CLEAT_LEN_C, CLEAT_T), g["n_bars"]),
                ("Bar cleat upstand (BC-C/W3)", (CLEAT_T, CLEAT_LEN_C, lv), g["n_bars"])), _kg(A_L, CLEAT_LEN_C)),
        Member("Bar-end L-cleat — wall (BC-W)", LSEC, A36, f"{CLEAT_LEN_W} mm long", g["n_bars"],
               f"starts at the inside plate's face; bar drops into the L; 1× Ø{HOLE_CLR} at {CLEAT_BOLT_W} mm from the plate end; welded to the inside plate (W5) (Plate 7)",
               (("Wall Hanger L-leg (BC-W)", (bar_d, CLEAT_LEN_W, CLEAT_T), g["n_bars"]),
                ("Wall Hanger L-upstand (BC-W/W)", (CLEAT_T, CLEAT_LEN_W, lv), g["n_bars"])), _kg(A_L, CLEAT_LEN_W)),
        Member("L-cleat nut backing plate", f"{CLEAT_T} mm plate", A36, f"{sw}×{sh}×{CLEAT_T} mm", 2 * g["n_bars"],
               f"1 per L-cleat (BC-C + BC-W) on the bar's far web, 1× Ø{HOLE_CLR} (Plate 10)",
               (("Bar cleat backing plate (BC-C)", (CLEAT_T, sw, sh), g["n_bars"]),
                ("Wall Hanger backing plate (BC-W)", (CLEAT_T, sw, sh), g["n_bars"])), _kg(sw * sh, CLEAT_T)),
        Member("Rear-panel bracket (RP)", ANG, A36, f"{REAR_BRK_H} mm long", g["n_rear_brk"],
               "leg welded to the back upright (RP2 / W7), upstand drilled Ø5.5 for the RP1 screw (Plate 5)",
               (("Rear-panel bracket (1×1×3/16 angle)", (aL, aL, REAR_BRK_H), g["n_rear_brk"]),), _kg(A_ANG, REAR_BRK_H)),
        Member("Side-panel L-bracket (SP)", ANG, A36, f"{SIDE_BRK_H} mm long", g["n_side_brk"],
               "2 per post per side board; screwed to the post with 2× 1/4in flat-head thread-cutting screws (SP2, 92485A705), board bolts to the landing leg (SP1) (Plate 6)",
               (("Support L-bracket (*", (aL, aL, SIDE_BRK_H), g["n_side_brk"]),), _kg(A_ANG, SIDE_BRK_H)),
        Member("Ribbon cross-beam", f"{rw}×{rt} flat bar", A36, f"{fmt_num(g['ribbon_L'])} mm", g["n_ribbon"],
               "butts between the right-walkway long beams' inner faces under the pipe ribbon (the lines rest on it), welded W6 both ends (Plate 9)",
               ((f"Ribbon support cross-beam (welded {rw}x{rt} flat bar)", (g["ribbon_L"], rw, rt), g["n_ribbon"]),),
               _kg(rw * rt, g["ribbon_L"]), False),
        Member("Weld-on lashing ring", "forged ring + base", "—", "purchased", N_LASH_RINGS,
               "not a cut member — on the lower front bar of each tier, W4",
               (("D-Ring Holder", None, N_LASH_RINGS),), None, False),
    ]


M12_KG = 0.10            # one M12 bolt + nut + washers
N_MATS, MAT_KG = 4, 3.0  # rubber friction mats under the tote interfaces
WELD_ALLOW = 1.08        # weld metal + primer on the steel


def frame_steel_kg():
    """Cut-member steel in the restraint frame: Σ qty × section × length × RHO_STEEL (ribbon cross-beams and the
    purchased lashing rings excluded)."""
    return sum(m.qty * m.kg for m in members() if m.frame and m.kg)


def frame_weight_kg():
    """IBC restraint-frame weight: the cut-list steel + its M12 hardware (FA2 foot, WH wall, BC-C + BC-W bar bolts),
    plus the weld/primer allowance, plus the friction mats. The weight analysis and frame Sheet 7 both read this."""
    g = geometry()
    n_m12 = len(g["foot_bolts"]) + 2 * g["n_bars"] + 2 * g["n_bars"]
    return (frame_steel_kg() + n_m12 * M12_KG) * WELD_ALLOW + N_MATS * MAT_KG


def cut_list():
    """Return the cut members as rows: (item, section/plate, material, cut_size, qty, note)."""
    return [m[:6] for m in members()]


def stock_summary():
    """(section, total cut length mm, stick length ft) per linear section, for ordering."""
    g = geometry()
    L50 = 4 * g["upright_L"] + 3 * g["rail_yd_L"] + 4 * g["rail_x_L"]
    Lbar = g["n_bars"] // 2 * (g["near_bar_L"] + g["far_bar_L"])
    Lang = g["n_rear_brk"] * REAR_BRK_H + g["n_side_brk"] * SIDE_BRK_H
    return [
        (f"{fmt_num(g['S'])}×{fmt_num(g['S'])}×3 SHS (uprights + rings)", L50, 24),
        (f"{k.IBC_FRONT_BAR_W}×{g['bar_d']}×{k.IBC_FRONT_BAR_T} RHS (front bars)", Lbar, 24),
        ("1×1×3/16 angle (rear-panel + side-panel brackets; bracket-angle-stock)", Lang, 5),
        (f"{RIBBON_BAR[0]}×{RIBBON_BAR[1]} flat bar (ribbon cross-beams)", g["n_ribbon"] * g["ribbon_L"], 3),
    ]


def render_md():
    lines = ["| Member | Section / plate | Material | Cut size | Qty | Note |",
             "|--------|-----------------|----------|----------|-----|------|"]
    for item, sec, mat, size, qty, note in cut_list():
        lines.append(f"| {item} | {sec} | {mat} | {size} | {qty} | {note} |")
    lines.append("")
    lines.append("**Stock (buy sticks; add saw kerf + ~10% drop):**")
    lines.append("")
    lines.append("| Section | Total cut length | ≈ sticks |")
    lines.append("|---------|------------------|----------|")
    for sec, L, stick in stock_summary():
        ftlen = L / MM_PER_FT
        lines.append(f"| {sec} | {L / 1000:.2f} m ({ftlen:.1f} ft) | {int(-(-ftlen // stick))} × {stick} ft |")
    return "\n".join(lines)


def _model_inventory():
    """Build the 3D frame + corridor metal in-process and count every drawn part as
    (name, sorted bbox dims rounded to 0.1 mm, is_steel)."""
    import tbs_draw as draw
    inv = Counter()
    inv.pos = {"sub_plate": [], "foot_bolts": []}     # as-built locations the plate schedule dimensions
    orig = {n: getattr(draw, n) for n in ("ruby_box", "ruby_prism", "ruby_cylinder")}

    def _key(name, dims, color):
        return (name, tuple(sorted(round(d, 1) for d in dims)) if dims else None, color == draw.C_STEEL)

    def box(name, x, y, z, w, d, h, *a, **kw):
        inv[_key(name, (w, d, h), kw.get("color"))] += 1
        if name == "Floor-anchor sub-plate":
            inv.pos["sub_plate"].append((x, y))
        return orig["ruby_box"](name, x, y, z, w, d, h, *a, **kw)

    def prism(name, pts, z, h, *a, **kw):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        inv[_key(name, (max(xs) - min(xs), max(ys) - min(ys), h), kw.get("color"))] += 1
        return orig["ruby_prism"](name, pts, z, h, *a, **kw)

    def cyl(name, cx, cy, cz, radius, height, *a, **kw):
        inv[_key(name, None, kw.get("color"))] += 1
        if name == "Foot→plate bolt M12":
            inv.pos["foot_bolts"].append((cx, cy))
        return orig["ruby_cylinder"](name, cx, cy, cz, radius, height, *a, **kw)

    draw.ruby_box, draw.ruby_prism, draw.ruby_cylinder = box, prism, cyl
    try:
        cp.frame()
        cp.tote_restraint()
        cp.support_boards()
        cp.ribbon_supports()
    finally:
        for n, f in orig.items():
            setattr(draw, n, f)
    return inv


def check_against_model():
    """Compare every cut-list member's size + quantity with the 3D builders (built in-process).
    Returns a list of problem strings — empty when the cut list matches the model."""
    inv = _model_inventory()
    problems, claimed = [], Counter()
    g = geometry()
    if abs(g["near_bar_L"] - g["far_bar_L"]) > 0.05:
        problems.append(f"front bars: near {g['near_bar_L']:g} ≠ far {g['far_bar_L']:g} — the cut list carries one length")
    for m in members():
        for name, dims, n in m.model:
            want = tuple(sorted(round(d, 1) for d in dims)) if dims else None
            hits = [(key, c) for key, c in inv.items()
                    if (key[0].startswith(name[:-1]) if name.endswith("*") else key[0] == name)]
            got = sum(c for key, c in hits if dims is None or key[1] == want)
            for key, c in hits:
                if dims is None or key[1] == want:
                    claimed[key] += c
            if got != n:
                seen = ", ".join(f"{c}× {key[1]}" for key, c in hits) or "none"
                problems.append(f"{m.item}: cut list {n}× {name} {want or ''} — 3D has {got} matching (3D: {seen})")
    if len(inv.pos["sub_plate"]) == 1:
        ox, oy = inv.pos["sub_plate"][0]
        built = sorted((round(x - ox, 1), round(y - oy, 1)) for x, y in inv.pos["foot_bolts"])
        if built != sorted(g["foot_bolts"]):
            problems.append(f"sub-plate FA2 holes: cut list {sorted(g['foot_bolts'])} ≠ 3D {built}")
    for key, c in inv.items():
        if key[2] and claimed[key] < c:
            problems.append(f"3D steel part not in the cut list: {c - claimed[key]}× {key[0]} {key[1]}")
    return problems


def inject():
    md = render_md()
    with open(REPORT, encoding="utf-8") as fh:
        txt = fh.read()
    block = f"<!-- BEGIN cutlist -->\n{md}\n<!-- END cutlist -->"
    if "<!-- BEGIN cutlist -->" not in txt:
        print("no <!-- BEGIN cutlist --> marker in the report — add the section first")
        return 1
    txt = re.sub(r"<!-- BEGIN cutlist -->.*?<!-- END cutlist -->", lambda _m: block, txt, flags=re.S)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"injected cut list into {os.path.relpath(REPORT)}")
    return 0


if __name__ == "__main__":
    if "--inject" in sys.argv:
        sys.exit(inject())
    if "--check" in sys.argv:
        probs = check_against_model()
        for p in probs:
            print("  ✗ " + p)
        print("✓ IBC cut list matches the 3D model" if not probs else f"✗ {len(probs)} cut-list ↔ 3D mismatch(es)")
        sys.exit(1 if probs else 0)
    print(render_md())
