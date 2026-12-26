#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""ibc_frame_load.py — IBC stacking-frame transport-restraint load case (FMCSA 49 CFR 393.102).

Phase A of the IBC-frame blueprint (see ibc-frame-blueprint-spec.md). Computes the US cargo-securement
design forces on the restraint frame for BOTH transport fill states (drained = tare only, and
loaded = top-tier Blue totes full) and checks each restraint element demand-vs-capacity with a
safety factor. Driftproof: reads member/geometry constants from tbs_constants.

FMCSA 49 CFR 393.102 method (https://www.law.cornell.edu/cfr/text/49/393.102):
  • (a)(1) breaking strength: 0.8 g forward / 0.5 g rearward / 0.5 g lateral, applied separately,
    must not exceed the device's breaking strength (checked here against YIELD for steel members and
    ultimate shear for bolts — conservative for a breaking-strength criterion).
  • (a)(2) working load limit: 0.435 g forward / 0.5 g rearward / 0.25 g lateral must not exceed WLL.
  • no safety factor is applied on top — the margin is the capacity/demand ratio reported.
  • friction: Part 393 credits none, except a friction mat, which resists 50% of the weight on it
    when unrated (393.108(g)).  Bare = mu 0; with mat = 0.5.
  • tiedowns: aggregate WLL >= one-half the cargo weight (393.106(d)).

Run:  python3 src/generators/ibc_frame_load.py                 # print the validation table
      python3 src/generators/ibc_frame_load.py --png           # the load-case sheet (ibc-frame-load-case.png)
      python3 src/generators/ibc_frame_load.py --inject        # fill the ibcload blocks in ibc-stacking-report.md
      python3 src/generators/ibc_frame_load.py --check-blocks  # exit 1 if any ibcload block is stale/missing
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tbs_constants import SP1_HOLE_IN, STEEL_ANGLE_T, IBC_FRONT_RAIL_H  # noqa: E402
from ibc_frame_cutlist import SIDE_BRK_H, SCREW_YD_U  # noqa: E402
from tbs_constants import (STRAP_WLL_LB, STRAP_ASSY_WLL_LB, DIAGRAM_DPI, C_STEEL, IBC_FRAME_RHS, IBC_FRAME_T, IBC_FOOT_PLATE, IBC_FOOT_PLATE_T,  # noqa: E402
                           CONTAINER_CORRUGATION_DEPTH,
                           IBC_FRONT_BAR_D, IBC_FRONT_BAR_W, IBC_FRONT_BAR_T,
                           IBC_FRONT_BAR_N_PER_TIER, IBC_WELD_LEG, IBC_BC_SCREW_N, IBC_BC_SCREW_D, IBC_BC_CLEAT_T, IBC_BC_CLEAT_LEN, IBC_BU_N, IBC_BU_ROWS,
                           RWK_ARM_W, RWK_AH, RWK_X_UP, RWK_X_L, RWK_BEARER_W,
                           RWK_BEARER_XS, RWK_UP_YDS, RWK_ARM_BOT, RWK_ARM_TOP, RWK_HL_TIP, RWK_HL_POST,
                           RWK_J6_BOLT_ZS, C_WID, IBC_ENDWALL_PLATE_W, IBC_ENDWALL_PLATE_T, IBC_ENDWALL_BOLT_DZ,
                           LT_STAY_RING_BASE_L)
try:
    from tbs_drawing import fmt_mm, fmt_num, fmt_tube, fmt_in  # noqa: E402
except ImportError:                          # dependency-free gate path (ImportError, not ModuleNotFoundError)
    def fmt_num(v): return f"{v:g}"
    def fmt_mm(v): return f"{v:g}mm"
    def fmt_tube(*d): return " × ".join(f"{v:g}" for v in d) + "mm"
    def fmt_in(mm): return f"{mm / 25.4:g}in"

# ── FMCSA 49 CFR 393.102 load basis ──────────────────────────────────────────
G       = 9.81
CX_FWD  = 0.8      # forward / braking — breaking-strength criterion (a)(1)
CX_REAR = 0.5      # rearward
CY_LAT  = 0.5      # lateral
CX_FWD_WLL = 0.435 # forward — working-load-limit criterion (a)(2)
CY_LAT_WLL = 0.25  # lateral — WLL criterion
MU      = 0.0      # bare: Part 393 credits no friction
MU_MAT  = 0.5      # unrated friction mat: resists 50% of the weight on it (393.108(g))
TIEDOWN_FRAC = 0.5 # aggregate tiedown WLL >= 1/2 the cargo weight (393.106(d))

# ── Design masses (kg) — the frame restrains the TOTES ───────────────────────
TOTE_TARE   = 65      # 1000L caged composite tare (weight-distribution-report.md)
TOTE_FILL_L = 900     # camera-ready standard Blue fill per top tote (L) -> kg at 1000 kg/m^3
M_DRAINED   = TOTE_TARE                    # return trip: Blue totes drained
M_LOADED    = TOTE_TARE + TOTE_FILL_L      # deployment trip: a full top-tier Blue tote (965 kg) — governs

# ── Member / fastener properties ─────────────────────────────────────────────
# Front retaining bar 2 × 1 × 0.120in RHS, oriented 1in-deep in the -X (forward) load direction
# (2in vertical, gap-constrained by the slot in front of the tote face) -> bends about its WEAK axis.
BAR_H_LOAD = float(IBC_FRONT_BAR_D)   # section depth in the forward (bending) direction (mm)
BAR_W      = float(IBC_FRONT_BAR_W)   # section width (vertical) (mm)
BAR_T      = float(IBC_FRONT_BAR_T)   # wall (mm)
BAR_SPAN   = 1046.0   # wall-hanger -> upright-cleat span (mm)
FY_A500B   = 317.0    # A500 Gr.B square tube min yield (46 ksi, MPa)
FU_MILD    = 400.0    # mild-steel Fu for bearing (58 ksi, MPa)
WALL_T     = 1.6      # container corrugated side-wall sheet thickness (mm)

# M12 fasteners (coarse 1.75): tensile stress area
AS_M12   = 84.3       # mm^2
N_HANGER_BOLTS = 2    # M12x75 Gr.8.8 per wall hanger (one identical hanger per bar)
# Bar -> upright (BC-U): the bar bows and bears on the wall end of the L-cleat's front plate, CLEAT_LEN out from the
# upright, so the plate pries about the upright's corridor edge and the screw column nearest the bar pulls hardest.
# Pull-out of one self-driller in the upright's wall: 0.85·t·d·Fu (AISI S100 J4.4.1).
BU_COLS = sorted(IBC_FRAME_RHS - y for y in SCREW_YD_U)          # the two screw columns, from the edge the plate pries about
BU_PULL_PER_N = (IBC_FRAME_RHS + IBC_BC_CLEAT_LEN) * BU_COLS[-1] / (IBC_BU_ROWS * sum(d * d for d in BU_COLS))
BU_CAP = 0.85 * IBC_FRAME_T * IBC_BC_SCREW_D * 400.0
FUB_88   = 800.0      # Gr.8.8 ultimate (MPa)

# Lashing (per stack)
STRAP_WLL_N = STRAP_WLL_LB * 4.4482        # 2" ratchet strap WLL (lb -> N) = 14,826 N — the weld/plate design pull (conservative: above the ring)
ASSY_WLL_N  = STRAP_ASSY_WLL_LB * 4.4482   # tie-down assembly WLL = the 2,000 lb D-ring (8,896 N) — the restraint capacity


def z_rhs(h_load, w, t):
    """Elastic section modulus (mm^3) of a rectangular hollow section bending about the axis
    whose depth-in-load-direction is h_load (width w)."""
    i = (w * h_load**3 - (w - 2*t) * (h_load - 2*t)**3) / 12.0
    return i / (h_load / 2.0)


def bolt_shear_cap(fub, n):
    """Ultimate shear capacity of n M12 bolts through the threads (N)."""
    return n * 0.6 * fub * AS_M12


def blocking_force_mu(m, c, mu):
    """Net horizontal force a blocking device must resist (N): inertia less the friction-mat credit."""
    return m * G * max(c - mu, 0.0)


def compute(m, label, mu=MU, bar=(BAR_H_LOAD, BAR_W, BAR_T), n_bars_per_tote=1, n_straps=1, cx=CX_FWD):
    """All element checks for one per-tote design mass m.

    mu               friction credit (0 bare; 0.5 unrated friction mat, 393.108(g))
    cx               forward acceleration (0.8 g breaking-strength case; 0.435 g WLL case)
    bar              (depth-in-load, width, wall) mm of the front retaining bar section
    n_bars_per_tote  bars sharing one tote face (2 = upper+lower, each takes half the face load)
    n_straps         ratchet straps per stack (vertical tie-down share)
    """
    bc_fwd = blocking_force_mu(m, cx, mu)               # forward thrust the front bar must block
    bc_lat = blocking_force_mu(m, CY_LAT, mu)           # lateral (side-wall-trapped; hanger secondary)

    # 1. Front retaining bar(s) — UDL bending; load shared across n_bars_per_tote, weak axis
    z = z_rhs(bar[0], bar[1], bar[2])
    m_cap = z * FY_A500B / 1e3                       # N.m per bar
    m_dem = (bc_fwd / n_bars_per_tote) * (BAR_SPAN / 1e3) / 8.0   # UDL: BC*L/8 per bar (N.m)
    sf_bar = m_cap / m_dem if m_dem else float("inf")

    # 2. Wall-hanger bolt group — PER-BAR reaction: each bar carries BC/n_bars and is simply
    # supported (wall + upright ends), so each bar's wall-end = BC/(2*n_bars), into a 2-bolt hanger
    r_wall = bc_fwd / (2.0 * n_bars_per_tote)
    sf_hanger_bolt = bolt_shear_cap(FUB_88, N_HANGER_BOLTS) / r_wall if r_wall else float("inf")
    # wall bearing / tear-out at the 2 holes in the 1.6mm corrugated wall (backing plate spreads it)
    bear_cap = N_HANGER_BOLTS * FU_MILD * 12.0 * WALL_T
    sf_wall_bear = bear_cap / r_wall if r_wall else float("inf")

    # 3. Front-bar -> upright cleat: the worst BC-U screw in pull-out, and the front plate bending at the upright's edge
    r_upr = bc_fwd / (2.0 * n_bars_per_tote)
    pull = r_upr * BU_PULL_PER_N
    z_fp = (bar[1] + IBC_BC_CLEAT_T) * IBC_BC_CLEAT_T ** 2 / 6      # the front plate's own section; the leg under the bar is not counted
    m_fp = r_upr * IBC_BC_CLEAT_LEN

    # 4. Tiedown straps over the stack, side to side: aggregate WLL vs 1/2 the tote weight (393.106(d))
    sf_strap = (n_straps * ASSY_WLL_N) / (TIEDOWN_FRAC * m * G)

    return {
        "label": label, "m": m, "cx": cx, "bc_fwd": bc_fwd, "bc_lat": bc_lat, "mu": mu, "bar_sec": bar,
        "bar": (m_dem, m_cap, sf_bar),
        "hanger_bolt": (r_wall, bolt_shear_cap(FUB_88, N_HANGER_BOLTS), sf_hanger_bolt),
        "wall_bear": (r_wall, bear_cap, sf_wall_bear),
        "cleat": (pull, BU_CAP, BU_CAP / pull if pull else float("inf")),
        "plate": (m_fp / 1e3, z_fp * 1.5 * FU_MILD / 1e3, z_fp * 1.5 * FU_MILD / m_fp if m_fp else float("inf")),
        "plate_yield_sf": z_fp * FY_A36 / m_fp if m_fp else float("inf"),
        "strap": (TIEDOWN_FRAC * m * G, n_straps * ASSY_WLL_N, sf_strap),
    }


def _fmt(r):
    bs = r["bar_sec"]
    z = z_rhs(*bs)
    lines = [
        f"\n=== {r['label']}  (per-tote m = {r['m']:.0f} kg) ===",
        f"  bar {fmt_tube(bs[1], bs[0], bs[2])} RHS  mu={r['mu']:.2f}",
        f"  49 CFR 393.102 forward blocking force BC = m*g*(c_x - mu_mat)"
        f" = {r['m']:.0f}*9.81*({r['cx']:.3g}-{r['mu']:.2f}) = {r['bc_fwd']:.0f} N",
        f"  {'element':<34}{'demand':>12}{'capacity':>12}{'SF':>8}",
        f"  {'-'*66}",
    ]
    def row(name, tup, unit):
        d, c, sf = tup
        flag = "  <-- GOVERNS / FAIL" if sf < 1.0 else ("  <-- marginal" if sf < 1.5 else "")
        lines.append(f"  {name:<34}{d:>9.0f}{unit:<3}{c:>9.0f}{unit:<3}{sf:>7.2f}{flag}")
    row(f"front bar bending (Z={z:.0f}mm3, wk)", r["bar"], "Nm")
    row("wall-hanger bolts (2x M12x75 8.8)", r["hanger_bolt"], "N")
    row("wall bearing (1.6mm, 2 holes)", r["wall_bear"], "N")
    row(f"bar->upright cleat, worst of {IBC_BU_N} BC-U", r["cleat"], "N")
    row("cleat front plate, breaking", r["plate"], "Nm")
    row("tiedown straps (393.106(d))", r["strap"], "N")
    return "\n".join(lines)


# ── Weld schedule (Phase B) ──────────────────────────────────────────────────
# Fillet-weld shear capacity = throat (0.707·leg) × length × 0.6·Fu_electrode. The frame welds carry
# tiny restraint loads, so they are set by the AWS D1.1 minimum practical fillet for the material
# (≥3mm for ≤6mm plate); only the LASHING-RING weld sees a real load (the strap WLL).
FU_WELD = 480.0   # E70xx electrode ultimate (MPa)


def fillet_cap(leg_mm, length_mm):
    return 0.707 * leg_mm * length_mm * 0.6 * FU_WELD   # N


def weld_results():
    """W4 lashing ring -> front bar (one strap's WLL; ~110mm fillet around the ring base): (demand N, capacity N)."""
    return {"W4": (STRAP_WLL_N, fillet_cap(IBC_WELD_LEG["W4"], 110))}


def corner_weld_results():
    """W1 / W2 / W9 where a rail or foot plate meets an upright: only the edges that make a corner take a fillet, the flush
    ones a flare-groove weld that is not counted. Each is checked on ONE corner fillet alone against the whole forward
    reaction of a front upright (its 2 bars per tier × 2 tiers, one end each): {mark: (demand N, capacity N)}."""
    dem = blocking_force_mu(M_LOADED, CX_FWD, MU)      # 2 × bars per tier × a quarter of the tote's thrust each
    return {m: (dem, fillet_cap(IBC_WELD_LEG[m], L)) for m, L in (("W1", IBC_FRAME_RHS), ("W2", IBC_FRAME_RHS), ("W9", IBC_FRONT_RAIL_H))}


def side_bracket_results():
    """Side-board bracket: the WHOLE corridor panel's mass at 3 g on one board's 4 brackets (one board carries a fraction
    of it), pulling the landing leg off at SP1: (load N, leg bending MPa, SF on A36 yield, SP2 shear N per screw)."""
    f = 3 * 9.81 * corridor_panel_mass()["total"] / 4
    s = f * (SP1_HOLE_IN - STEEL_ANGLE_T) / (SIDE_BRK_H * STEEL_ANGLE_T ** 2 / 6)
    return f, s, FY_A36 / s, f / 2


def weld_schedule():
    lines = ["\n########## WELD SCHEDULE (Phase B) ##########",
             f"  {'weld':<40}{'leg':>6}{'demand':>10}{'cap':>10}{'SF':>7}"]
    w = weld_results()
    ring_dem, ring_cap = w["W4"]
    w4 = IBC_WELD_LEG["W4"]
    lines.append(f"  {f'W4 lashing ring->bar ({w4}mm, all-around)':<40}{f'{w4}mm':>6}{ring_dem:>9.0f}{ring_cap:>9.0f}{ring_cap/ring_dem:>7.1f}")
    lines.append(f"  BC-C/BC-W: {IBC_BC_SCREW_N}x #12-14 self-drillers per joint hold the bar in the L (no thrust path).")
    L = IBC_WELD_LEG
    for m, (d, c) in corner_weld_results().items():
        lines.append(f"  {f'{m} one corner fillet alone':<40}{f'{L[m]}mm':>6}{d:>9.0f}{c:>9.0f}{c/d:>7.1f}")
    lines.append("  (W1/W2/W9: fillet where there is a corner, flush flare-groove weld where faces line up — the groove is not counted)")
    lines.append(f"  W5 hanger seat<->pocket ({L['W5']}mm) — minimum practical fillet; restraint load << capacity.")
    f, sig, sf, v = side_bracket_results()
    lines.append(f"  side-board bracket (whole panel mass, 3 g, 4 brackets): {f:.0f} N, leg {sig:.0f} MPa -> SF {sf:.1f}; SP2 {v:.0f} N/screw")
    return "\n".join(lines)


# ── Service + walkway load cases (scope extension: full corridor metal) ───────
# The same deep-box frame also carries the plumbing panel + pumps (rear-panel brackets, back uprights)
# and the right-walkway cantilever arms (front uprights). These are STATIC/SERVICE loads, checked here
# to confirm they are non-governing vs the transport restraint case. (Arm CONNECTION only — the arm's
# own bending is the walkway blueprint's scope.)
from plumbing_panel_mass import corridor_panel_mass  # noqa: E402
M_PANEL_KG   = corridor_panel_mass()["total"]   # corridor plumbing panel summed from its parts — all of it taken on the 6 rear-panel brackets (conservative: the spine and side boards also tie to the frame rings / side posts)
N_PANEL_BRK  = 6
M_WK_ARM_KG  = 22.0    # right-walkway dead per arm (44 kg / 2 center arms)
P_PERSON_N   = 1000.0  # one-person point live load (worst case on one arm)
ARM_REACH_M  = (RWK_X_UP - RWK_X_L) / 1000.0   # front-upright face -> deck left edge (the arm's full reach)
# Bearing-type end-plate lever: the tension-bolt group centroid down to the compression at the arm underside.
ARM_LEVER_M  = (sum(RWK_J6_BOLT_ZS) / len(RWK_J6_BOLT_ZS) - RWK_ARM_BOT) / 1000.0


FY_A36 = 250.0   # MPa


def endwall_plate_results():
    """End-wall D-ring joint under one strap's WLL, per ring height (side-gap / corridor), along the strap's actual pull
    (ibc_strap_path): the off-wall part Fn loads the bolts in tension, the along-wall part Fp in shear AND, acting at the
    ring's far rod (offset e off the plate face), as a couple the bolt pair reacts. Above 45° the strap rides to the
    ring's upper corner, so Fn acts zc above the clip center. The upper bolt is the worst; the plate bends between it
    and the end of the welded clip. Returns {label: dict}."""
    from tbs_constants import (IBC_STRAP_PAIRS, ibc_strap_path, ibc_strap_pull_deg, ibc_endwall_ring_z,
                               LT_STAY_RING_BASE_H, LT_STAY_RING_H, LT_STAY_RING_ROD, LT_STAY_RING_W)
    dz, bl = IBC_ENDWALL_BOLT_DZ, LT_STAY_RING_BASE_L
    e = LT_STAY_RING_BASE_H + LT_STAY_RING_H - LT_STAY_RING_ROD / 2        # far rod off the plate face
    z_pl = IBC_ENDWALL_PLATE_W * IBC_ENDWALL_PLATE_T ** 2 / 6
    t_cap, v_cap = 0.9 * FUB_88 * AS_M12, bolt_shear_cap(FUB_88, 1)
    out = {}
    for fyd, ryd in IBC_STRAP_PAIRS:
        lab = f"Z{ibc_endwall_ring_z(ryd):.0f}"
        if lab in out:
            continue
        th = ibc_strap_pull_deg(ibc_strap_path(fyd, ryd))
        fn, fp = STRAP_WLL_N * math.cos(math.radians(th)), STRAP_WLL_N * math.sin(math.radians(th))
        zc = (LT_STAY_RING_W - LT_STAY_RING_ROD) / 2 if th > 45 else 0.0
        t_up = fn * (dz + zc) / (2 * dz) + fp * e / (2 * dz)
        v = fp / 2
        sig = t_up * (dz - bl / 2) / z_pl
        inter = (t_up / t_cap) ** 2 + (v / v_cap) ** 2
        out[lab] = dict(angle=th, fn=fn, fp=fp, t=t_up, v=v, sig=sig, sf_plate=FY_A36 / sig, sf_bolt=1 / math.sqrt(inter))
    return out


def endwall_plate_check():
    lines = ["\n########## END-WALL D-RING JOINT (one strap WLL along its pull) ##########",
             f"  inside plate {IBC_ENDWALL_PLATE_W:g} x {IBC_ENDWALL_PLATE_T:g} mm, 2x M12 8.8 at +/-{IBC_ENDWALL_BOLT_DZ} mm"]
    for lab, r in endwall_plate_results().items():
        lines.append(f"  ring {lab}: pull {r['angle']:.1f} deg off the wall normal -> Fn {r['fn']:.0f} N, Fp {r['fp']:.0f} N; "
                     f"upper bolt T {r['t']:.0f} N + V {r['v']:.0f} N -> SF {r['sf_bolt']:.1f}; "
                     f"plate {r['sig']:.0f} MPa -> SF {r['sf_plate']:.2f} on A36 yield")
    return "\n".join(lines)


def service_results():
    """Walkway-arm service case at the front upright: the arm tip load x the full reach, the upright's
    bending SF and the end-plate tension-bolt SF (2 bolts share the tension over ARM_LEVER_M)."""
    p_arm = M_WK_ARM_KG * G + P_PERSON_N
    m_conn = p_arm * ARM_REACH_M
    m_cap_upr = z_rhs(IBC_FRAME_RHS, IBC_FRAME_RHS, IBC_FRAME_T) * FY_A500B / 1e3
    f_bolt = m_conn / ARM_LEVER_M / 2.0
    bolt_cap = 0.9 * FUB_88 * AS_M12   # M12 8.8 tensile (proof) capacity per bolt (N)
    return {"p_arm": p_arm, "m_conn": m_conn, "m_cap_upr": m_cap_upr, "sf_upr": m_cap_upr / m_conn,
            "f_bolt": f_bolt, "bolt_cap": bolt_cap, "sf_bolt": bolt_cap / f_bolt}


def service_loads():
    lines = ["\n########## SERVICE + WALKWAY LOAD CASES (full corridor frame) ##########"]
    # Plumbing panel + pumps, hung on 6 rear-panel brackets
    panel_per = M_PANEL_KG * G / N_PANEL_BRK
    lines.append(f"  plumbing panel + pumps ~{M_PANEL_KG:.0f} kg / {N_PANEL_BRK} rear-panel brackets"
                 f" = {panel_per:.0f} N/bracket (static — trivial, SF >> 10)")
    # Walkway cantilever arm: dead + person, moment into the FRONT upright at the connection.
    # arm->upright connection = a BOLTED END-PLATE (plate welded to the arm end, bolted through the upright to
    # a rear backing plate, per ibc_cantilever_arms). BEARING-TYPE: BOTH M12 sit ABOVE the arm (a tension bolt
    # group); the plate bears compression at the arm's lower face; the 2 bolts SHARE the tension.
    r = service_results()
    lines.append(f"  walkway arm tip {r['p_arm']:.0f} N (22kg dead + 1kN person) x {ARM_REACH_M*1000:.0f}mm"
                 f" = {r['m_conn']:.0f} N.m at the upright")
    lines.append(f"  front upright bending ({fmt_num(IBC_FRAME_RHS)} RHS): cap {r['m_cap_upr']:.0f} N.m  SF {r['sf_upr']:.1f}")
    lines.append(f"  arm->upright END-PLATE (2x M12 ABOVE arm, bearing-type, {ARM_LEVER_M*1000:.0f}mm lever): {r['f_bolt']:.0f} N/bolt tension,"
                 f" cap {r['bolt_cap']:.0f} N  SF {r['sf_bolt']:.1f}")
    gov = compute(M_LOADED, "loaded", n_bars_per_tote=IBC_FRONT_BAR_N_PER_TIER, n_straps=2)["bar"][2]
    lines.append(f"  Both non-governing vs the 49 CFR 393.102 transport case (bar SF {gov:.2f}). Arm NOTCH check below; fab on Sheet 5.")
    return "\n".join(lines)


# ── Walkway cantilever ARM — half-lap notch check (solid-bar redesign) ────────
# The arm is a cantilever off the front upright; the two long beams half-lap it. Its OWN section at the
# notches was unchecked above (connection-only). Worst case = the whole arm load at the TIP, so the moment
# at a section = P_arm * (lever from the tip load to that section). Switching the arm to a SOLID bar
# (Z = w*h^2/6 on the kept depth) and REBALANCING the split per crossing — deep ARM notch only where the
# moment ~0 (the tip); deep BEAM notch at the POST END where the arm moment peaks — keeps the arm strong
# with no position change.
# Arm/beam geometry = the promoted RWK_* constants from tbs_constants (imported above; single-sourced
# since Phase 1.1 — was a stale hand-copy here, incl. a pre-F1 RWK_BEARER_XS outer edge 4578.2 → 4523.2).
FY_A36 = 250.0   # solid mild-steel flat-bar min yield (MPa, A36)


def _z_solid(w, h):
    """Elastic section modulus (mm^3) of a SOLID rectangle, depth h in the bending direction."""
    return w * h * h / 6.0


C_WID_MM = float(C_WID)   # container interior width (Yd) — the long-beam end supports


def _z_hollow_upper(h, b=None, t=3.05):
    """Elastic modulus (mm^3) of the kept-UPPER portion of a laid-flat RHS after a half-lap removes the
    lower part — an open channel (top flange + two short webs), extreme fiber at the cut. Much weaker than
    a solid bar of the same depth, which is why the arm (not the beam) keeps the deep side at the post."""
    if b is None:
        b = RWK_BEARER_W
    a_f, z_f = b * t, h - t / 2.0            # top flange
    a_w, z_w = 2 * t * h, h / 2.0            # two webs
    a = a_f + a_w
    zc = (a_f * z_f + a_w * z_w) / a
    i = (b * t**3 / 12 + a_f * (z_f - zc)**2) + (2 * (t * h**3 / 12) + a_w * (z_w - zc)**2)
    return i / max(zc, h - zc)


KEEP_POST = RWK_HL_POST - RWK_ARM_BOT   # arm kept (lower, solid) depth at the post-end half-lap
KEEP_TIP  = RWK_HL_TIP - RWK_ARM_BOT    # arm kept (lower, solid) depth at the tip half-lap


def notch_results():
    """Moments at the two half-lap notches (whole arm load at the tip = worst case for each notch) and the
    solid-bar SF at the post notch."""
    p_arm = M_WK_ARM_KG * G + P_PERSON_N
    L = RWK_X_UP - RWK_X_L
    xs = sorted(RWK_BEARER_XS)
    d_inner = RWK_X_UP - (xs[0] + RWK_BEARER_W / 2.0)    # inner beam centre (near the tip)
    d_outer = RWK_X_UP - (xs[1] + RWK_BEARER_W / 2.0)    # outer beam centre (near the post)
    m_inner = p_arm * (L - d_inner) / 1e3
    m_outer = p_arm * (L - d_outer) / 1e3
    return {"p_arm": p_arm, "L": L, "d_inner": d_inner, "d_outer": d_outer, "m_inner": m_inner, "m_outer": m_outer,
            "sf_post": _z_solid(RWK_ARM_W, KEEP_POST) * FY_A36 / 1e3 / m_outer}


def arm_notch_check(sf_target=2.0):
    lines = ["\n########## WALKWAY ARM — HALF-LAP NOTCH CHECK (solid-bar redesign) ##########"]
    n = notch_results()
    p_arm, L, d_inner, d_outer, m_inner, m_outer = (n[k] for k in ("p_arm", "L", "d_inner", "d_outer", "m_inner", "m_outer"))
    lines.append(f"  arm load (worst case at tip) P = {p_arm:.0f} N  ·  length {L:.0f} mm  ·  SOLID {fmt_num(RWK_ARM_W)}x{fmt_num(RWK_AH)} bar (Fy {FY_A36:.0f})")
    lines.append(f"  {'crossing':<26}{'from post':>10}{'moment':>9}{'arm keep*':>12}")
    lines.append(f"  {'-'*57}")
    for name, d, m in (("outer notch (post end)", d_outer, m_outer),
                       ("inner notch (tip)", d_inner, m_inner)):
        z_req = sf_target * m * 1e3 / FY_A36
        h_req = (6.0 * z_req / RWK_ARM_W) ** 0.5
        lines.append(f"  {name:<26}{fmt_mm(d):>9}{m:>7.0f}Nm{fmt_mm(h_req):>11}")
    lines.append(f"  *arm kept (lower) depth for SF {sf_target:.1f} as a solid bar; envelope = {fmt_mm(RWK_AH)}")
    keep_post, sf_post = KEEP_POST, n["sf_post"]
    lines.append(f"  ADOPTED split — POST (post end): arm keeps {fmt_mm(keep_post)} solid, SF_arm {sf_post:.2f}; the OUTER")
    lines.append(f"    BEAM takes the remaining {fmt_mm(RWK_ARM_TOP - RWK_HL_POST)} as a BEARING SEAT (carries the vertical")
    lines.append("    reaction, not hogging — see the continuous-beam check below).")
    lines.append(f"  INNER (tip): arm keeps {fmt_mm(KEEP_TIP)} (M~{m_inner:.0f} Nm, SF~2 solid); the inner beam keeps {fmt_mm(RWK_ARM_TOP - RWK_HL_TIP)}.")
    return "\n".join(lines)


def beam_results(pn=500.0):
    """Outer long beam, worst simply-supported segment (the corridor bay between the arms is open): bending SF
    and midspan deflection under the grate load + a person share pn at midspan."""
    E = 200000.0
    z_full = z_rhs(RWK_AH, RWK_BEARER_W, 3.05)
    i_full = z_full * RWK_AH / 2.0
    a0, a1 = sorted(float(y) for y in RWK_UP_YDS)
    lmax = max(a0, C_WID_MM - a1)
    w = 0.063                                                 # N/mm — GRP grate (half the 300mm deck) + self-weight (light)
    m_ss = (w * lmax**2 / 8.0 + pn * lmax / 4.0) / 1e3
    d = 5 * w * lmax**4 / (384 * E * i_full) + pn * lmax**3 / (48 * E * i_full)
    return {"lmax": lmax, "m": m_ss, "sf": z_full * FY_A500B / 1e3 / m_ss, "defl": d}


def outer_beam_frame_check():
    """The outer long beam runs in TWO simply-supported segments — each from a corner bearing (combined
    plate) to a cantilever-arm half-lap — with the IBC-corridor bay between the two arms left OPEN (no
    beam), so the under-walkway ribbon pipes cross in the clear rather than through a notched beam. Each
    segment bears on its arm through the half-lap (the beam's upper 9.4 rests on the arm's lower 16), i.e.
    a PINNED / BEARING-SEAT support, so each segment is genuinely simply-supported on the FULL 25.4 section
    — the open bay carries no span at all, and the worst segment governs bending + deflection."""
    lines = ["\n########## OUTER WALKWAY LONG BEAM — TWO-SEGMENT FRAME CHECK ##########"]
    E = 200000.0
    z_full = z_rhs(RWK_AH, RWK_BEARER_W, 3.05)
    i_full = z_full * RWK_AH / 2.0
    a0, a1 = sorted(float(y) for y in RWK_UP_YDS)                      # the 2 cantilever-arm supports
    spans = [a0 - 0.0, C_WID_MM - a1]   # near segment (plate->near arm) + far segment (far arm->plate); bay a0..a1 OPEN
    lmax = max(spans)
    w = 0.063                                                 # N/mm — GRP grate (half the 300mm deck) + self-weight (light)
    lines.append(f"  2 SS segments: near plate(0)->arm({a0:.0f}) span {spans[0]:.0f} mm, far arm({a1:.0f})->plate({C_WID_MM:.0f}) span {spans[1]:.0f} mm; corridor bay {a0:.0f}-{a1:.0f} OPEN; worst {lmax:.0f} mm")
    lines.append(f"  full section Z={z_full:.0f} mm3  I={i_full:.0f} mm4  (2x1x0.120 RHS)")
    for pn in (500.0, 1000.0):                                # person share on one of the 2 close long beams (worst-on-one = 1000)
        m_ss = (w * lmax**2 / 8.0 + pn * lmax / 4.0) / 1e3
        sf = z_full * FY_A500B / 1e3 / m_ss
        d = 5 * w * lmax**4 / (384 * E * i_full) + pn * lmax**3 / (48 * E * i_full)
        lines.append(f"  span SS, person {pn:.0f}N mid: M {m_ss:.0f} Nm  SF {sf:.1f}  |  deflection {d:.1f} mm (L/{lmax/d:.0f})")
    z_notch = _z_hollow_upper(RWK_ARM_TOP - RWK_HL_POST)      # kept-upper channel
    m_cap_notch = z_notch * FY_A500B / 1e3
    m_hog = 3 * 500.0 * lmax / 16.0 / 1e3                     # ~propped-cantilever hogging (person mid long span)
    lines.append(f"  notch ({fmt_mm(RWK_ARM_TOP - RWK_HL_POST)} kept, Z={z_notch:.0f}) cap {m_cap_notch:.0f} Nm << elastic hogging ~{m_hog:.0f} Nm")
    lines.append("    => the half-lap is a BEARING SEAT / pin, NOT a moment joint: notch carries the vertical")
    lines.append("       reaction only (~0.2 MPa bearing over 50.8x50.8); each segment spans SS on the FULL section.")
    return "\n".join(lines)


def render_png(path=None):
    """Blueprint load-case SHEET (ibc-frame-load-case.png): frame elevation with the 49 CFR 393.102
    load arrows + a demand/capacity/SF matrix for every restraint element, driven from the same
    compute() the validation table uses. Matplotlib guarded (except ImportError) so the module stays
    import-safe for the dependency-free gates."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, FancyArrow
    except ImportError:
        return None
    if path is None:
        from tbs_constants import DIAGRAMS_DIR
        path = os.path.join(DIAGRAMS_DIR, "ibc-frame-load-case.png")

    n = IBC_FRONT_BAR_N_PER_TIER
    rL  = compute(M_LOADED,  "loaded",     n_bars_per_tote=n, n_straps=2)                 # governing: 0.8 g, no mat
    rLm = compute(M_LOADED,  "loaded+mat", mu=MU_MAT, n_bars_per_tote=n, n_straps=2)     # friction mat credited
    rLw = compute(M_LOADED,  "loaded WLL", n_bars_per_tote=n, n_straps=2, cx=CX_FWD_WLL) # 0.435 g WLL case
    rD  = compute(M_DRAINED, "drained",    n_bars_per_tote=n, n_straps=2)
    def _min_sf(r):
        return min(r[k][2] for k in ("bar", "hanger_bolt", "wall_bear", "cleat", "strap"))
    def _min_down(r):
        return min(r[k][2] for k in ("hanger_bolt", "wall_bear", "cleat", "strap"))
    svc = service_results()
    m_conn, sf_upr, endplate_cap, sf_endplate = svc["m_conn"], svc["sf_upr"], svc["bolt_cap"], svc["sf_bolt"]

    C_TOTE = "#c9d4e4"; C_LOAD = "#c0392b"; C_OK = "#1f7a3d"; C_WARN = "#b8860b"

    fig = plt.figure(figsize=(15.5, 9)); fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.28], height_ratios=[1.05, 1],
                          left=0.045, right=0.975, top=0.88, bottom=0.06, wspace=0.16, hspace=0.24)
    axE = fig.add_subplot(gs[0, 0]); axM = fig.add_subplot(gs[1, 0]); axT = fig.add_subplot(gs[:, 1])
    for ax in (axE, axM, axT):
        ax.axis("off")

    # ── axE — frame elevation + EN load arrows (schematic, forward = −X to the left) ──
    axE.set_xlim(0, 100); axE.set_ylim(0, 100); axE.set_aspect("auto")
    axE.text(50, 97, "LOAD PATH (transport)", ha="center", fontsize=10, fontweight="bold")
    axE.add_patch(Rectangle((8, 6), 84, 4, fc=C_STEEL, ec="#333"))            # container floor
    axE.text(50, 3, "container floor  ·  4 foot anchors (datum A)", ha="center", fontsize=7, color="#555")
    axE.add_patch(Rectangle((26, 10), 52, 62, fc=C_TOTE, ec="#333"))          # tote stack (2 high)
    axE.plot([26, 78], [41, 41], color="#333", lw=0.7, ls=(0, (4, 2)))
    axE.text(52, 40, "direct-stack junction", ha="center", va="center", fontsize=6.5, color="#555")
    axE.text(52, 60, "4× 275-gal totes\n(2×2, restraint-only)", ha="center", va="center", fontsize=8)
    axE.add_patch(Rectangle((22, 12), 4, 58, fc=C_STEEL, ec="#333"))          # front retaining bars (at the −X face)
    axE.text(16, 55, "front\nbars", ha="center", fontsize=7); axE.plot([20,24],[45,45],color="#333",lw=0.5)
    axE.add_patch(Rectangle((10, 12), 4, 58, fc="#5a6270", ec="#333"))        # wall hanger / side wall
    axE.text(9, 34, "wall\nhanger", ha="right", fontsize=7)
    axE.add_patch(Rectangle((80, 10), 5, 64, fc="#5a6270", ec="#333"))        # corridor upright (cleat end)
    axE.text(86, 40, "upright\n+ cleat", ha="left", fontsize=7)
    # load arrows on the tote CG
    axE.add_patch(FancyArrow(52, 46, -20, 0, width=1.3, head_width=4, head_length=4, fc=C_LOAD, ec=C_LOAD))
    axE.text(40, 51, "0.8 g fwd", color=C_LOAD, fontsize=8, ha="center", fontweight="bold")
    axE.add_patch(FancyArrow(52, 46, 0, -20, width=1.3, head_width=4, head_length=4, fc=C_LOAD, ec=C_LOAD))
    axE.text(58, 34, "1 g ↓ (weight)", color=C_LOAD, fontsize=8, ha="left", fontweight="bold")
    axE.add_patch(FancyArrow(52, 68, 14, 0, width=0.9, head_width=3, head_length=3, fc="#e08e0b", ec="#e08e0b"))
    axE.text(60, 72, "0.5 g lat", color="#b8860b", fontsize=7.5, ha="center")
    axE.text(50, 0.5, "forward thrust → front bars → (wall hanger WH  +  corridor cleat BC-C) → frame → floor anchors",
             ha="center", fontsize=6.6, color="#333")

    # ── axM — 49 CFR 393.102 method + states ──
    axM.set_xlim(0, 100); axM.set_ylim(0, 100)
    axM.text(0, 96, "FMCSA 49 CFR 393.102 — METHOD", fontsize=10, fontweight="bold")
    method = [
        ("Breaking strength (a)(1)", ""),
        (f"   {CX_FWD} g fwd / {CX_REAR} g rear / {CY_LAT} g lateral", ""),
        ("Working load limit (a)(2)", ""),
        (f"   {CX_FWD_WLL} g fwd / {CX_REAR} g rear / {CY_LAT_WLL} g lateral", ""),
        (f"Friction  none credited bare; mat = {MU_MAT:.0%} of weight", ""),
        (f"Tiedowns  aggregate WLL ≥ {TIEDOWN_FRAC:.0%} of weight", ""),
        ("Positive blocking:", ""),
        ("   BC ≥ m · g · (c − mat credit)", ""),
    ]
    for i, (a, _) in enumerate(method):
        axM.text(0, 88 - i*6.2, a, fontsize=8.4, family="monospace",
                 fontweight="bold" if a.endswith(":") or a[0].isupper() and "≥" not in a else "normal")
    axM.text(0, 32, "DESIGN STATES (per top-tier tote):", fontsize=8.6, fontweight="bold")
    axM.text(0, 24, f"   DRAINED (return trip): tare {M_DRAINED:.0f} kg  → every element SF ≥ {int(_min_sf(rD))}",
             fontsize=8.2, family="monospace", color=C_OK)
    axM.text(0, 17, f"   LOADED (deployment trip, Blue full): {M_LOADED:.0f} kg  → the governing case",
             fontsize=8.2, family="monospace", color=C_WARN)
    axM.text(0, 7, "The camera deploys with the Blue totes full (LOADED) and returns\nwith them drained (DRAINED).",
             fontsize=7.2, color="#555")

    # ── axT — SF matrix (governing LOADED case) ──
    axT.set_xlim(0, 100); axT.set_ylim(0, 100)
    axT.text(50, 97, f"RESTRAINT ELEMENT SAFETY FACTORS — LOADED CASE ({M_LOADED:.0f} kg/tote)",
             ha="center", fontsize=10, fontweight="bold")
    cols = [1, 63, 80, 94]   # element · demand · capacity · SF
    axT.text(cols[0], 90, "element", fontsize=8.5, fontweight="bold")
    axT.text(cols[1], 90, "demand", fontsize=8.5, fontweight="bold", ha="right")
    axT.text(cols[2], 90, "capacity", fontsize=8.5, fontweight="bold", ha="right")
    axT.text(cols[3], 90, "SF", fontsize=8.5, fontweight="bold", ha="right")
    axT.plot([0, 100], [87.5, 87.5], color="#333", lw=1)

    rows = [
        (f"Front retaining bars ×2/face ({CX_FWD} g, no mat)", f"{rL['bar'][0]:,.0f} N·m", f"{rL['bar'][1]:,.0f} N·m", rL['bar'][2], "gov"),
        (f"   … same bars + friction mat ({MU_MAT:.0%} credit)", f"{rLm['bar'][0]:,.0f} N·m", f"{rLm['bar'][1]:,.0f} N·m", rLm['bar'][2], ""),
        (f"   … same bars, WLL case ({CX_FWD_WLL} g, no mat)", f"{rLw['bar'][0]:,.0f} N·m", f"{rLw['bar'][1]:,.0f} N·m", rLw['bar'][2], ""),
        ("Wall-hanger bolts WH (2× M12×75, shear)",      f"{rL['hanger_bolt'][0]:,.0f} N", f"{rL['hanger_bolt'][1]:,.0f} N", rL['hanger_bolt'][2], ""),
        ("Corrugated-wall bearing (backing plate)",      f"{rL['wall_bear'][0]:,.0f} N", f"{rL['wall_bear'][1]:,.0f} N", rL['wall_bear'][2], ""),
        (f"Corridor cleat BC-U (worst of {IBC_BU_N} screws, pull-out)",   f"{rL['cleat'][0]:,.0f} N", f"{rL['cleat'][1]:,.0f} N", rL['cleat'][2], ""),
        ("2× 2\" straps vs ½ tote weight (393.106(d))",   f"{rL['strap'][0]:,.0f} N", f"{rL['strap'][1]:,.0f} N", rL['strap'][2], ""),
        ("Walkway-arm end-plate CJ (service, +1 kN)",    f"{m_conn:,.0f} N·m", f"{endplate_cap:,.0f} N", sf_endplate, "svc"),
        ("Front upright bending (service)",              f"{m_conn:,.0f} N·m", "—", sf_upr, "svc"),
    ]
    y = 82
    for label, d, c, sf, tag in rows:
        col = C_WARN if sf < 2 else (C_OK if sf >= 4 else "#333")
        axT.text(cols[0], y, label, fontsize=7.6, family="monospace")
        axT.text(cols[1], y, d, fontsize=8, ha="right", family="monospace", color="#555")
        axT.text(cols[2], y, c, fontsize=8, ha="right", family="monospace", color="#555")
        axT.text(cols[3], y, f"{sf:.2f}", fontsize=8.6, ha="right", fontweight="bold", color=col)
        if tag == "gov":
            axT.text(cols[3]+1.5, y, "◀ governs", fontsize=6.6, color=C_WARN, ha="left", va="center")
        elif tag == "svc":
            axT.text(cols[3]+1.5, y, "svc", fontsize=6.2, color="#888", ha="left", va="center")
        y -= 6.6
    axT.plot([0, 100], [y+3, y+3], color="#333", lw=1)
    axT.text(cols[0], y-3, f"Defense in depth: the bars pass on positive blocking ALONE (SF {rL['bar'][2]:.2f}, mat absent);",
             fontsize=7.6, color="#333")
    axT.text(cols[0], y-9, f"the friction mat lifts it to SF {rLm['bar'][2]:.2f}. Everything downstream clears SF ≥ {int(_min_down(rL))};",
             fontsize=7.6, color="#333")
    axT.text(cols[0], y-15, f"on the DRAINED return trip every element clears SF ≥ {int(_min_sf(rD))}. Service loads non-governing.",
             fontsize=7.6, color="#333")

    fig.suptitle("IBC STACKING FRAME — TRANSPORT RESTRAINT LOAD CASE  ·  FMCSA 49 CFR 393.102",
                 fontsize=14, fontweight="bold", y=0.965)
    fig.text(0.5, 0.925, f"driven from tbs_constants + ibc_frame_load.py  ·  restraint-only deep 4-leg box  ·  {IBC_FRONT_BAR_N_PER_TIER}× {fmt_tube(IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T)} bars/tote + friction mat + 2 straps/stack",
             ha="center", fontsize=9, color="#555")
    fig.text(0.5, 0.018, "IBC FRAME — LOAD CASE  ·  TBS-001  ·  see report §3.4  ·  © 2026 Alvin Richards",
             ha="center", fontsize=8, color="#777")
    fig.savefig(path, dpi=DIAGRAM_DPI, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"  {os.path.relpath(path)} saved")
    return path


# ── Report blocks (ibc-stacking-report.md §3.4/§3.5) ──────────────────────────
# The report never types a result of this module: each figure is an `<!-- BEGIN ibcload:KEY -->` block
# regenerated by `--inject` (`--check-blocks` exits 1 when any is stale or missing).
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_REPORT = os.path.join(_ROOT, "docs", "ibc-stacking-report.md")


def _sig(v, n=3):
    """Round to n significant figures, comma-grouped (prose style)."""
    from math import floor, log10
    if v == 0:
        return "0"
    return f"{round(v, -int(floor(log10(abs(v)))) + (n - 1)):,.0f}"


def _sf(v):
    return f"{v:.0f}" if v >= 10 else f"{v:.1f}"


def _transport_table():
    n = IBC_FRONT_BAR_N_PER_TIER
    rL = compute(M_LOADED, "loaded", n_bars_per_tote=n, n_straps=2)
    rLm = compute(M_LOADED, "loaded+mat", mu=MU_MAT, n_bars_per_tote=n, n_straps=2)
    rLw = compute(M_LOADED, "loaded WLL", n_bars_per_tote=n, n_straps=2, cx=CX_FWD_WLL)
    bar = f"{n} × {fmt_tube(IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T)}"
    import ibc_frame_cutlist as cl
    wh_plate = f"{fmt_in(cl.EXT_PLATE_T)} × {fmt_in(cl.k.IBC_WH_BACKING_W)} × {fmt_num(cl.geometry()['wh_plate_h'])}mm"
    rows = [
        "| Element | Demand (loaded, 0.8 g) | Capacity | SF (bar-alone) | SF (+ friction mat) |",
        "|---|---|---|---|---|",
        f"| Front retaining bar — bending ({bar}, weak-axis) | {rL['bar'][0]:,.0f} N·m | {rL['bar'][1]:,.0f} N·m | **{rL['bar'][2]:.2f}** | **{rLm['bar'][2]:.2f}** |",
        f"| Front retaining bar — WLL case ({CX_FWD_WLL} g) | {rLw['bar'][0]:,.0f} N·m | {rLw['bar'][1]:,.0f} N·m | {rLw['bar'][2]:.2f} | — |",
        f"| Wall-hanger bolts ({N_HANGER_BOLTS} × M12×75 Gr.8.8 per bar) | {rL['hanger_bolt'][0]:,.0f} N | {_sig(rL['hanger_bolt'][1])} N | {_sf(rL['hanger_bolt'][2])} | — |",
        f"| Wall bearing ({wh_plate} plate, {WALL_T}mm wall, {N_HANGER_BOLTS} holes) | {rL['wall_bear'][0]:,.0f} N | {_sig(rL['wall_bear'][1])} N | {_sf(rL['wall_bear'][2])} | — |",
        f"| Bar → upright cleat (worst of {IBC_BU_N} screws BC-U, pull-out of the {IBC_FRAME_T:.0f}mm wall) | {rL['cleat'][0]:,.0f} N | {_sig(rL['cleat'][1])} N | {_sf(rL['cleat'][2])} | {_sf(rLm['cleat'][2])} |",
        f"| Cleat front plate — bending at the upright's edge, breaking | {rL['plate'][0]:,.0f} N·m | {rL['plate'][1]:,.0f} N·m | {_sf(rL['plate'][2])} | {_sf(rLm['plate'][2])} |",
        f"| Tiedown straps — aggregate WLL vs ½ tote weight (2 straps/stack) | {rL['strap'][0]:,.0f} N | {_sig(rL['strap'][1])} N | {_sf(rL['strap'][2])} | — |",
    ]
    return "\n".join(rows)


def report_values():
    """KEY -> text for every ibcload block in the report."""
    n = IBC_FRONT_BAR_N_PER_TIER
    rL = compute(M_LOADED, "loaded", n_bars_per_tote=n, n_straps=2)
    rLm = compute(M_LOADED, "loaded+mat", mu=MU_MAT, n_bars_per_tote=n, n_straps=2)
    rD = compute(M_DRAINED, "drained", n_bars_per_tote=n, n_straps=2)
    r1 = compute(M_LOADED, "one bar", n_bars_per_tote=1)
    down = ("hanger_bolt", "wall_bear", "cleat", "plate", "strap")
    svc, nt, bm, w = service_results(), notch_results(), beam_results(), weld_results()
    return {
        "transport_table": "\n" + _transport_table() + "\n",
        "single_bar_sf": f"{r1['bar'][2]:.2f}",
        "bar_sf": f"{rL['bar'][2]:.2f}",
        "bar_mat_sf": f"{rLm['bar'][2]:.2f}",
        "downstream_min_sf": f"{int(min(rL[k][2] for k in down))}",
        "drained_min_sf": f"{int(min(rD[k][2] for k in ('bar',) + down))}",
        "arm_reach_mm": f"{ARM_REACH_M * 1000:.0f}",
        "arm_moment_nm": f"{svc['m_conn']:.0f}",
        "upright_sf": f"{svc['sf_upr']:.1f}",
        "endplate_lever_mm": f"{ARM_LEVER_M * 1000:.0f}",
        "endplate_bolt_kn": f"{svc['f_bolt'] / 1000:.1f}",
        "endplate_sf": f"{svc['sf_bolt']:.0f}",
        "notch_tip_nm": f"{nt['m_inner']:.0f}",
        "notch_post_nm": f"{nt['m_outer']:.0f}",
        "notch_post_sf": f"{nt['sf_post']:.1f}",
        "beam_sf": f"{bm['sf']:.1f}",
        "beam_defl_mm": f"{bm['defl']:.1f}",
        "bar_end_n": f"{rL['hanger_bolt'][0]:,.0f}",
        "plate_yield_sf": f"{rL['plate_yield_sf']:.1f}",
        "plate_yield_mat_sf": f"{rLm['plate_yield_sf']:.1f}",
        **{f"{m.lower()}_sf": f"{c / d:.1f}" for m, (d, c) in corner_weld_results().items()},
        "corner_weld_demand_kn": f"{corner_weld_results()['W1'][0] / 1000:.1f}",
        "side_brk_sf": f"{side_bracket_results()[2]:.1f}",
        "w4_demand_kn": f"{w['W4'][0] / 1000:.1f}",
        "w4_sf": f"{w['W4'][1] / w['W4'][0]:.1f}",
        **{f"{k.lower()}_leg": f"{leg} mm" for k, leg in IBC_WELD_LEG.items()},
    }


def inject_blocks(write=True):
    """Fill every `<!-- BEGIN ibcload:KEY -->` block; returns [(key, ok|STALE|MISSING|UNKNOWN)]."""
    import re
    text = open(_REPORT, encoding="utf-8").read()
    vals = report_values()
    pat = re.compile(r"(<!-- BEGIN ibcload:([\w]+) -->)(.*?)(<!-- END ibcload:\2 -->)", re.S)
    results = []

    def _sub(m):
        key = m.group(2)
        if key not in vals:
            results.append((key, "UNKNOWN"))
            return m.group(0)
        results.append((key, "ok" if m.group(3) == vals[key] else "STALE"))
        return m.group(1) + vals[key] + m.group(4)
    new = pat.sub(_sub, text)
    seen = {k for k, _ in results}
    results += [(k, "MISSING") for k in vals if k not in seen]
    if write and new != text:
        open(_REPORT, "w", encoding="utf-8").write(new)
    return results


def main():
    if "--png" in sys.argv:
        render_png()
        return
    if "--inject" in sys.argv or "--check-blocks" in sys.argv:
        res = inject_blocks(write="--inject" in sys.argv)
        bad = [f"{k}: {st}" for k, st in res if st != "ok"]
        if "--inject" in sys.argv:
            print(f"  ibcload blocks: {len(res)} checked, {len(bad)} updated/flagged")
            for b in bad:
                print("   " + b)
            return
        if bad:
            print("✗ ibc-stacking-report ibcload blocks out of sync (run: ibc_frame_load.py --inject):")
            for b in bad:
                print("   " + b)
            sys.exit(1)
        print("✓ ibc-stacking-report ibcload blocks in sync")
        return
    print("IBC STACKING-FRAME TRANSPORT RESTRAINT — FMCSA 49 CFR 393.102")
    print(f"  corrugation={CONTAINER_CORRUGATION_DEPTH}mm  "
          f"frame RHS={IBC_FRAME_RHS}mm  foot={IBC_FOOT_PLATE}x{IBC_FOOT_PLATE}x{IBC_FOOT_PLATE_T}")

    n = IBC_FRONT_BAR_N_PER_TIER   # 2 — adopted design (R5)
    print(f"\n########## AS-DESIGNED — {n} x {fmt_tube(IBC_FRONT_BAR_W, IBC_FRONT_BAR_D, IBC_FRONT_BAR_T)} bars/tote + friction mat + 2 straps/stack ##########")
    # Bar-alone (mat degraded/absent, no friction credit) is the positive-blocking floor;
    # the friction mat credits 50% of the tote weight against the forward thrust.
    print(_fmt(compute(M_DRAINED, "DRAINED (return trip — Blue drained), bar-alone",
                       n_bars_per_tote=n, n_straps=2)))
    print(_fmt(compute(M_LOADED,  "LOADED — bar-alone, 0.8 g breaking-strength case (no mat)",
                       n_bars_per_tote=n, n_straps=2)))
    print(_fmt(compute(M_LOADED,  "LOADED — with friction mat (50% credit), 0.8 g",
                       mu=MU_MAT, n_bars_per_tote=n, n_straps=2)))
    print(_fmt(compute(M_LOADED,  "LOADED — bar-alone, 0.435 g working-load-limit case",
                       n_bars_per_tote=n, n_straps=2, cx=CX_FWD_WLL)))

    print("\n########## WHY DOUBLED — a single bar per tote fails the loaded case ##########")
    print(_fmt(compute(M_LOADED,  "LOADED — as-was 1 bar/tote, no mat (SUPERSEDED)",
                       n_bars_per_tote=1)))

    print(service_loads())
    print(arm_notch_check())
    print(outer_beam_frame_check())
    print(weld_schedule())
    print(endwall_plate_check())


if __name__ == "__main__":
    main()
