#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""First-principles weight breakdown of the MOVABLE (swinging) part of the
cargo-door hinged panel — TBS-001 rev 10.

The panel + light-trap drum SWING ~56° about the vertical Ø89 pivot post for
transport. "Movable" here means everything that rotates about that pivot. The two
FIXED strips (Yd 0–PANEL_CUT_YD and PIVOT_YD–C_WID) and the FIXED pivot post are
EXCLUDED; transport-only lock hardware (wall stays) is reported
separately because it is engaged only when the leaf is swung in.

This is the companion analysis to generate_weight_analysis.py (which carries the
whole-camera inventory). The two reconcile: this file isolates the swing zone and
deducts the personnel opening from the center skins, so its sandwich figure is
lower than the whole-panel _panel_weight() there.

Run:
    python3 src/generators/generate_movable_panel_weight.py                 # console breakdown
    python3 src/generators/generate_movable_panel_weight.py --inject        # fill hinged-panel-report §2.4
    python3 src/generators/generate_movable_panel_weight.py --check-blocks
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import tbs_constants as k

# ── Material densities (kg/m³) — same set as generate_weight_analysis.py ──
RHO_STEEL = 7850      # mild / Corten steel
RHO_ALUM  = 2700      # 5052 aluminum
RHO_PLY   = 600       # exterior plywood
RHO_HDPE  = 950       # HDPE — ALL light-lock plastic (housing 3/16", drum/skins/bay 1/8"; 2026-07-22)
RHO_EPDM  = 140       # closed-cell EPDM/neoprene compression foam (typ.)

# 2×2×0.120in steel SHS (#26: was 50×50×3 nominal): 50.8² − 44.7² = 582 mm² → 4.57 kg/m
RHS_KG_PER_M = (50.8**2 - 44.7**2) * 1e-6 * RHO_STEEL
# Bottom axle beam: 2 × 1-1/2 × 0.120in RHS (LT_BBEAM_H deep)
BBEAM_KG_PER_M = (k.LT_AXLE_BEAM_W * k.LT_BBEAM_H
                  - (k.LT_AXLE_BEAM_W - 2 * k.LT_AXLE_BEAM_T) * (k.LT_BBEAM_H - 2 * k.LT_AXLE_BEAM_T)) * 1e-6 * RHO_STEEL
G = 9.81
PIVOT_MOMENT_DESIGN_KNM = 3.6     # Ø89 post (3.500in OD × 0.250in wall) — SF ≈ 3.1 at this moment (report §5.5)
THRUST_DESIGN_KG = 330            # 51118 thrust-bearing design load (report §5.5)
M12_PROOF_KN = 84.3 * 600 / 1000  # tensile stress area × 8.8 proof stress
M10_PROOF_KN = 58.0 * 600 / 1000
RAIL_FY = 345                     # container top side rail, Corten (MPa)
ROAD_G = {"x": 0.8, "yd": 0.5}    # CTU Code road accelerations: longitudinal / transverse (report §5.2)

CTU_URL = "https://www.imo.org/en/OurWork/Safety/Pages/CTU-Code.aspx"
_REPORT = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "hinged-panel-report.md")

H = k.C_HGT / 1000.0          # panel height 2.388 m (matches whole-camera model)


def _rows():
    """Return [(group, item, detail, kg), ...] for the movable assembly."""
    rows = []
    panel_mid = (0.0, (k.PANEL_CUT_YD + k.PIVOT_YD) / 2)
    drum_c = (float(k.DRUM_CX), float(k.DRUM_CY))
    cage_c = ((k.DRUM_CAGE_X0 + k.DRUM_CAGE_X1) / 2, (k.DRUM_CAGE_YD_L + k.DRUM_CAGE_YD_R) / 2)
    def add(g, item, detail, kg, at=panel_mid): rows.append((g, item, detail, kg, at))

    # Swing-zone widths (Yd, m), split by the stepped-profile zones
    w_near = (k.PANEL_CORNER_YD_L - k.PANEL_CUT_YD) / 1000.0   # 180→653
    w_ctr  = k.PANEL_CENTER_W / 1000.0                          # 653→1709
    w_far  = (k.PIVOT_YD - k.PANEL_CORNER_YD_R) / 1000.0        # 1709→2287
    aperture = math.pi * (k.LT_HOUSING_R / 1000.0) ** 2         # Ø800 opening

    # ── A. Stepped framed panel (swing zone only) — rev11: 1/8" HDPE skins + Fan ply band ──
    ts = k.PANEL_SKIN_T / 1000.0                                # 0.00318 m HDPE skin
    band = (k.PANEL_FAN_BAND_Z - k.PANEL_FLOOR_GAP) / 1000.0    # ply band height ≈ 0.995 m
    bw, bh = k.FAN_B_BAND_W_CUT / 1000.0, k.FAN_B_BAND_H_CUT / 1000.0
    add("A Skins + frame", "Fan ply band (18mm)", f"Fan B corner, {bw:.3f}m × {bh:.2f}m, set into the bay",
        bw * bh * k.PANEL_FAN_PLY_T / 1000.0 * RHO_PLY, (0.0, k.FAN_B_BAND_YC))
    add("A Skins + frame", "HDPE corner skins (1/8\")", f"near above band + far, 2 faces",
        2 * (w_near * (H - band) + w_far * H) * ts * RHO_HDPE)
    # Corner-zone ribs (hingepanel Sheet 20): one vertical 1"×1"×1/8" 6061 Al angle per skin, 2 skins per corner.
    angle_kg_per_m = (25.4 * 3.175 + (25.4 - 3.175) * 3.175) * 1e-6 * RHO_ALUM
    rib_len = sum(2 * (top - bot - k.HP_RIB_TOP_GAP) for _, _, _, bot, top in k.HP_CORNER_BAYS) / 1000.0
    add("A Skins + frame", "Corner Al stiffener ribs", f"1×1×1/8in 6061 angle, 4 vertical, {rib_len:.2f}m",
        rib_len * angle_kg_per_m)
    frame_len = 2 * (w_ctr + H) + 4 * w_ctr
    add("A Skins + frame", "Center RHS frame", f"2×2×0.120in SHS, {frame_len:.1f}m total",
        frame_len * RHS_KG_PER_M, (0.0, float(k.DRUM_CY)))
    a = (k.BRACE_RHS - 2 * k.LT_FRAME_T) / 1000.0
    add("A Skins + frame", "Pivot-stile end plates (2)", f"{a * 1000:.1f}mm square, 1/4in steel", 2 * a * a * k.HP_STILE_CAP_T / 1000.0 * RHO_STEEL, (0.0, float(k.PIVOT_YD)))
    ext, inn = k.HP_FACE_SKIN_EXT_YD, k.HP_FACE_SKIN_INT_YD
    skins = ((ext[1] - ext[0]) * (k.HP_FACE_SKIN_EXT_Z1 - k.PANEL_FLOOR_GAP) - 2 * k.HP_FACE_SKIN_NOTCH ** 2
             + (inn[1] - inn[0]) * (k.PANEL_Z_TOP - k.PANEL_FLOOR_GAP) - 2 * k.HP_FACE_OPEN_W * (k.HP_FACE_OPEN_Z[1] - k.HP_FACE_OPEN_Z[0])
             + sum((b - a) * (k.HP_SLOT_STRIP_Z[1] - (k.HP_SLOT_STRIP_CAP_Z if i == 1 else k.HP_SLOT_STRIP_Z[0])) for i, (a, b) in enumerate(k.HP_SLOT_STRIP_YDS))) / 1e6
    add("A Skins + frame", "HDPE center skins (1/8\")", "2×1/8\" HDPE + the slot strip, personnel opening deducted",
        skins * ts * RHO_HDPE, (0.0, float(k.DRUM_CY)))

    # ── B. Fixed Ø800 housing (bolts into panel, swings with it) ──
    open_frac = k.LT_OPENING_DEG / 360.0
    Hd = (k.DRUM_H_LT - k.LT_DRUM_Z_BOT) / 1000.0            # suspended height ≈ 2.12 m
    house_circ = math.pi * (2 * k.LT_HOUSING_R / 1000.0)
    add("B Housing", "HDPE housing shell", f"Ø{k.DRUM_D}×3/16\", two {k.LT_OPENING_DEG}° openings",
        house_circ * (1 - 2 * open_frac) * Hd * (k.LT_HOUSING_T / 1000.0) * RHO_HDPE, drum_c)
    add("B Housing", "Steel flange/hub inserts", "bolt inserts, isolation", 6.0, drum_c)

    # ── C. Rotating drum ──
    drum_circ = math.pi * (2 * k.LT_DRUM_OR / 1000.0)
    td = k.LT_DRUM_T / 1000.0
    cap_area = math.pi * (k.LT_CAP_OD / 2 / 1000.0) ** 2      # FULL metal disc
    add("C Drum", "HDPE C-shell", f"Ø{2 * k.LT_DRUM_OR}×1/8\", one {k.LT_OPENING_DEG}° opening",
        drum_circ * (1 - open_frac) * Hd * td * RHO_HDPE, drum_c)
    add("C Drum", "Al end caps (2)", f"Ø{k.LT_CAP_OD}×{k.LT_CAP_TOP_T:.0f}mm 6061-T6 (bolted hubs)",
        cap_area * ((k.LT_CAP_TOP_T + k.LT_CAP_BOT_T) / 1000.0) * RHO_ALUM, drum_c)
    rim_area = (k.LT_RIM_LEG * k.LT_RIM_T + (k.LT_RIM_LEG - k.LT_RIM_T) * k.LT_RIM_T) * 1e-6
    add("C Drum", "Rim-angle arcs (2)",
        f"{k.LT_RIM_LEG}×{k.LT_RIM_LEG}×{k.LT_RIM_T} rolled R{k.LT_CAP_OD / 2:.0f}, 6061-T6 Al, 2 × {k.LT_RIM_SEG_DEG:.0f}° segments",
        2 * (2 * k.LT_RIM_SEG_DEG / 360) * math.pi * (k.LT_CAP_OD / 1000.0) * rim_area * RHO_ALUM, drum_c)
    add("C Drum", "Steel stub shafts (2)", f"Ø75×{k.LT_STUB_SHAFT_L}",
        2 * math.pi * (0.0375 ** 2) * (k.LT_STUB_SHAFT_L / 1000.0) * RHO_STEEL, drum_c)
    add("C Drum", "SKF 6215 bearings (2)", "sealed deep-groove", 2 * 1.3, drum_c)
    add("C Drum", "HDPE edge stiffeners (2)", "~0.30 kg/m", 2 * Hd * 0.30, drum_c)
    add("C Drum", "Grab rail + misc", "interior pull rail, fasteners", 4.0, drum_c)

    # ── D. B2 punch-out bay (1/8" HDPE 4-wall tube + front face) ──
    bay_depth = (k.BAY_BACK_X - k.BAY_FRONT_X) / 1000.0
    bay_w = (k.DRUM_CAGE_YD_R - k.DRUM_CAGE_YD_L) / 1000.0
    bay_area = (2 * bay_depth * Hd + 2 * bay_depth * bay_w
                + max(bay_w * Hd - aperture, 0))
    add("D Bay", "Punch-out bay walls", f"1/8\" HDPE, {bay_area:.2f}m² ({bay_depth:.2f}m deep)",
        bay_area * ts * RHO_HDPE, cage_c)

    # ── E. Drum support cage — welded 2×2×0.120 RHS box: 4 posts + 8 perimeter rails + 2 axle beams ──
    cage_depth = (k.DRUM_CAGE_X1 - k.DRUM_CAGE_X0) / 1000.0
    cage_post = (k.LT_CAGE_TOP - k.LT_CAGE_BOT) / 1000.0
    rhs_len = 4 * cage_post + 4 * cage_depth + 4 * bay_w + bay_w
    add("E Cage", "Cage posts + rails + top axle beam", f"2×2×0.120in steel SHS, {rhs_len:.1f}m",
        rhs_len * RHS_KG_PER_M, cage_c)
    add("E Cage", "Bottom axle beam", f"2×1-1/2×0.120in steel RHS, {bay_w:.2f}m",
        bay_w * BBEAM_KG_PER_M, drum_c)
    plate = math.pi * (k.LT_BRG_PLATE_OD / 2000.0) ** 2 * (k.LT_BRG_PLATE_T / 1000.0) * RHO_STEEL
    add("E Cage", "Bearing mount plates (2)", f"Ø{k.LT_BRG_PLATE_OD}×{k.LT_BRG_PLATE_T} steel", 2 * plate, drum_c)

    # ── F. Seals on the moving leaf ──
    xsec = (k.HP_EPDM_W / 1000.0) * (k.HP_EPDM_T / 1000.0)
    perim = 2 * H + 2 * (w_near + w_ctr + w_far)
    add("F Seals", "Perimeter EPDM gasket", f"{k.HP_EPDM_W:g} × {k.HP_EPDM_T:g}mm, {perim:.1f}m", perim * xsec * RHO_EPDM)
    add("F Seals", "Drum wipers + felt/brush", "top/bottom + opening edges", 2.0)

    # ── G. Latches ──
    add("G Latches", "Cam latches (2)", "~0.5 kg each", 2 * 0.5)

    # ── H. Pivot interface (rotates with the leaf, on the axis) ──
    on_axis = (float(k.PIVOT_X), float(k.PIVOT_YD))
    add("H Pivot (rotating)", "Thrust + journal bearings", "carry leaf at pivot", 8.0, on_axis)
    add("H Pivot (rotating)", "Pivot collar / hub", "clamps to leaf", 5.0, on_axis)
    return rows


def _material_of(item):
    s = item.lower()
    if "ply" in s: return "Plywood"               # fan ply band only
    if "al core" in s or "aluminum" in s or "al stiffener" in s: return "Aluminum"
    if "hdpe" in s or "bay" in s: return "HDPE"   # all light-lock plastic is HDPE (skins, drum, bay)
    if "epdm" in s or "wiper" in s: return "EPDM/other"
    return "Steel"


LOCKS = [("Top + bottom wall stays", 6.0)]


def summary(rows):
    """Totals, by-material split and the swing moment the movable mass puts on the pivot post."""
    total = sum(r[3] for r in rows)
    mats = {}
    for _, item, _, kg, _ in rows:
        mats[_material_of(item)] = mats.get(_material_of(item), 0.0) + kg
    mx = sum(kg * (at[0] - k.PIVOT_X) for *_, kg, at in rows)
    my = sum(kg * (at[1] - k.PIVOT_YD) for *_, kg, at in rows)
    lever_mm = math.hypot(mx, my) / total
    moment_knm = total * G * lever_mm / 1e6
    zb = _bush_z()
    F = moment_knm * 1e6 / (zb[1] - zb[0])                              # N — the hub's two bushings react the moment as a pair
    base_v, base_m, roof = _post_ends({"x": (0.0, 0.0), "yd": (F, -F)})
    return dict(total=total, locks=sum(v for _, v in LOCKS), mats=mats, cg=(mx / total, my / total),
                lever_mm=lever_mm, moment_knm=moment_knm, bush_f_kn=F / 1e3,
                base_m_knm=base_m / 1e6, base_v_kn=base_v / 1e3, roof_v_kn=math.hypot(*roof.values()) / 1e3)


def _bush_z():
    """Hub bushing centers above the post's foot (the sub-plate top)."""
    return [z + k.PIVOT_BUSH_L / 2 - k.FLOOR_PLATE_T for z in k.PIVOT_BUSH_Z]


def _post_ends(loads):
    """Post FIXED at the floor plate, PINNED at the roof bracket's bolt line, carrying (bottom, top) bushing loads per
    axis (N): floor shear, floor moment, and the force the post puts into the container's top rail per axis."""
    L = k.PIVOT_ROOF_BOLT_Z - k.FLOOR_PLATE_T
    zb = _bush_z()
    roof = {ax: sum(P * a * a * (3 * L - a) / (2 * L ** 3) for P, a in zip(ps, zb)) for ax, ps in loads.items()}
    v = [sum(ps) - roof[ax] for ax, ps in loads.items()]
    m = [sum(P * a for P, a in zip(ps, zb)) - roof[ax] * L for ax, ps in loads.items()]
    return math.hypot(*v), math.hypot(*m), roof


def transport_cases(sm):
    """Panel swung and stayed on the road: gravity plus one CTU Code acceleration at a time. The stays lie along Yd, pinned at
    both ends, so they take the torque about the pivot either way: pulling (−Yd) or pushing (+Yd)."""
    zb = _bush_z()
    a = math.radians(k.SWING_LOCK_DEG)
    ox, oy = sm["cg"]
    cg = {"x": ox * math.cos(a) - oy * math.sin(a), "yd": ox * math.sin(a) + oy * math.cos(a)}    # swung CG from the pivot
    W = (sm["total"] + sm["locks"]) * G
    z_cg = (k.LT_CAGE_BOT + k.PANEL_Z_TOP) / 2 - k.FLOOR_PLATE_T          # mid-height of the swinging assembly
    z_stay = sum(k.LT_STAY_ANCHOR_Z) / 2 - k.FLOOR_PLATE_T
    out = []
    for ax, g in ROAD_G.items():
        for sgn in (1, -1):
            f = {"x": 0.0, "yd": 0.0}
            f[ax] = sgn * g * W
            torque = cg["x"] * f["yd"] - cg["yd"] * f["x"]
            stay = -torque / (k.LT_STAY_ANCHOR_X - k.PIVOT_X)
            loads = {}
            for u in ("x", "yd"):
                fs = stay if u == "yd" else 0.0
                top = (z_cg * f[u] + z_stay * fs + W * cg[u] - zb[0] * (f[u] + fs)) / (zb[1] - zb[0])
                loads[u] = (f[u] + fs - top, top)
            v, m, roof = _post_ends(loads)
            out.append(dict(ax=ax, g=sgn * g, stay=stay, v=v, m=m, roof=roof, roof_v=math.hypot(*roof.values()),
                            bolt_t=m / (2 * k.PIVOT_PLATE_BOLT_DY) / 2))     # 2 bolts per row, weak axis
    return out


def table_md():
    rows = _rows()
    sm = summary(rows)
    groups = {}
    for g, item, detail, kg, _ in rows:
        groups.setdefault(g, []).append((item, detail, kg))
    out = ["| Group | Component | Construction | kg |", "|-------|-----------|-------------|---:|"]
    for g in sorted(groups):
        letter, name = g.split(" ", 1)
        items = groups[g]
        for i, (item, detail, kg) in enumerate(items):
            label = f"**{letter} · {name}**" if i == 0 else ""
            out.append(f"| {label} | {item} | {detail} | {kg:.1f} |")
        if len(items) > 1:
            out.append(f"| | **{letter} subtotal** | | **{sum(r[2] for r in items):.1f}** |")
    out.append(f"| | **MOVABLE TOTAL (carried-rotating)** | | **≈{sm['total']:.0f}** |")
    out.append(f"| | *+ transport-only locks (stays + 4 saddles)* | engaged only when swung | +{sm['locks']:.0f} |")
    cases = transport_cases(sm)
    worst, fm = max(cases, key=lambda c: c["roof_v"]), max(cases, key=lambda c: c["m"])
    n = len(k.PIVOT_ROOF_BOLT_DXS)
    wall = 4 * math.pi * RAIL_FY * k.CONTAINER_TOP_RAIL_T ** 2 / 4 / 1e3      # circular yield-line fan about one nut, kN
    mat_txt = ", ".join(f"{m if m.split('/')[0].isupper() else m.lower()} {kg:.0f} kg ({kg / sm['total'] * 100:.0f}%)"
                        for m, kg in sorted(sm["mats"].items(), key=lambda x: -x[1]))
    t, v = abs(worst["roof"]["yd"]) / n / 1e3, abs(worst["roof"]["x"]) / n / 1e3
    out += ["", f"**By material:** {mat_txt}.", "",
            f"**Pivot loads.** The movable mass sits {sm['lever_mm'] / 1000:.2f}m from the swing axis "
            f"(mass-weighted plan centroid), so it puts **{sm['moment_knm']:.1f} kN·m** on the pivot post "
            f"against the {PIVOT_MOMENT_DESIGN_KNM} kN·m the post is sized for, and "
            f"**{sm['total']:.0f} kg** on the thrust bearing against its {THRUST_DESIGN_KG} kg design load (§5.5). "
            f"The hub reacts that moment through its two bushings as a {sm['bush_f_kn']:.1f} kN force pair. "
            f"The post is fixed at its floor plate and pinned at the roof bracket (§5.5): standing, each end takes "
            f"{sm['roof_v_kn']:.1f} kN of shear and the floor moment is negligible.",
            "",
            f"**Road loads.** Swung and stayed, the panel is checked with the [CTU Code]({CTU_URL}) road accelerations, "
            f"{ROAD_G['x']:g} g along the container and {ROAD_G['yd']:g} g across it, one at a time with gravity; the stays "
            f"push or pull as each load needs. The post pulls the roof bracket with up to "
            f"**{worst['roof_v'] / 1e3:.1f} kN** ({abs(worst['roof']['yd']) / 1e3:.1f} kN away from the far wall, "
            f"{abs(worst['roof']['x']) / 1e3:.1f} kN along it), so each of its {n} M10 carries {t:.1f} kN of tension and "
            f"{v:.1f} kN of shear (M10 Gr.8.8 proof load {M10_PROOF_KN:.1f} kN). The assumed {k.CONTAINER_TOP_RAIL_T}mm rail wall is the "
            f"weak link: it starts to bend at about {wall:.1f} kN (yield line, 4π·Fy·t²/4 with Fy {RAIL_FY} MPa), SF "
            f"{wall / (abs(worst['roof']['yd']) / 1e3):.1f} with the whole pull on one nut. The floor plate sees up to "
            f"{max(c['v'] for c in cases) / 1e3:.1f} kN of shear and {fm['m'] / 1e6:.2f} kN·m; the moment loads each M12 to {fm['bolt_t'] / 1e3:.1f} kN "
            f"(M12 Gr.8.8 proof load {M12_PROOF_KN:.1f} kN)."]
    return "\n".join(out)


_BLOCKS = {"movable:table": table_md}


def _block_pat(key):
    return re.compile(r"(<!-- BEGIN " + re.escape(key) + r" -->)(.*?)(<!-- END " + re.escape(key) + r" -->)", re.DOTALL)


def inject_blocks(write=True):
    if not os.path.exists(_REPORT):
        return [("movable:*", "NO-REPORT")]
    text = open(_REPORT, encoding="utf-8").read()
    new, results = text, []
    for key, fn in _BLOCKS.items():
        body = "\n" + fn() + "\n"
        pat = _block_pat(key)
        found = False
        for m in pat.finditer(text):
            found = True
            results.append((key, "ok" if m.group(2) == body else "STALE"))
        if not found:
            results.append((key, "MISSING"))
        new = pat.sub(lambda m, body=body: m.group(1) + body + m.group(3), new)
    if write and new != text:
        open(_REPORT, "w", encoding="utf-8").write(new)
    return results


def main():
    rows = _rows()
    groups = {}
    for g, item, detail, kg, _ in rows:
        groups.setdefault(g, []).append((item, detail, kg))

    print("=" * 74)
    print("  MOVABLE (SWINGING) PANEL ASSEMBLY — first-principles weight breakdown")
    print(f"  Swing zone Yd {k.PANEL_CUT_YD}-{k.PIVOT_YD} mm  |  "
          f"{k.SWING_LOCK_DEG} deg swing about Ø{k.PIVOT_POST_OD} pivot")
    print("=" * 74)
    grand = 0.0
    for g in sorted(groups):
        sub = sum(r[2] for r in groups[g])
        grand += sub
        print(f"\n  {g}   —   subtotal {sub:6.1f} kg")
        for item, detail, kg in groups[g]:
            print(f"      {kg:7.2f} kg   {item:32s} {detail}")
    print("\n" + "-" * 74)
    print(f"  MOVABLE ASSEMBLY TOTAL (carried-rotating):   {grand:6.1f} kg")

    sm = summary(rows)
    print("\n  Transport-only lock hardware (engaged only when swung):")
    for item, kg in LOCKS:
        print(f"      {kg:7.2f} kg   {item}")
    print(f"  MOVABLE + transport locks:                   {grand + sm['locks']:6.1f} kg")
    print(f"\n  Swing moment on pivot post: {sm['moment_knm']:.2f} kN·m at {sm['lever_mm']:.0f} mm "
          f"(design {PIVOT_MOMENT_DESIGN_KNM} kN·m)")
    print(f"  Post ends, standing: roof {sm['roof_v_kn']:.2f} kN; floor {sm['base_v_kn']:.2f} kN, {sm['base_m_knm']:.3f} kN·m")
    print("  Post ends, road (swung + stayed; roof = force into the top rail):")
    for c in transport_cases(sm):
        print(f"      {c['g']:+.1f} g {c['ax']:2s}  roof {c['roof_v'] / 1e3:.2f} kN (x {c['roof']['x'] / 1e3:+.2f}, yd {c['roof']['yd'] / 1e3:+.2f})"
              f"  floor {c['v'] / 1e3:.2f} kN, {c['m'] / 1e6:.2f} kN·m, {c['bolt_t'] / 1e3:.2f} kN/bolt  stays {c['stay'] / 1e3:+.2f} kN")

    print("\n  By material (movable assembly):")
    for m, kg in sorted(sm["mats"].items(), key=lambda x: -x[1]):
        print(f"      {kg:7.1f} kg ({kg/grand*100:4.1f}%)   {m}")
    print("=" * 74)


if __name__ == "__main__":
    if "--inject" in sys.argv:
        for key, st in inject_blocks(True):
            print(f"  {key}: {st}")
    elif "--check-blocks" in sys.argv:
        bad = [f"{k_}: {st}" for k_, st in inject_blocks(write=False) if st != "ok"]
        if bad:
            print("✗ movable-panel weight block out of sync (run: generate_movable_panel_weight.py --inject):")
            for b in bad:
                print("   " + b)
            sys.exit(1)
        print("✓ movable-panel weight block in sync")
    else:
        main()
