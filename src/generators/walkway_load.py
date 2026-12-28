#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Structural validation of the TBS-001 perimeter walkway (Phase A of the walkway blueprint).

US IBC/OSHA load basis — IBC-2021 Table 1607.1 (walkways / elevated platforms &
"stairs and exitways"): a 60 psf (2.87 kPa) uniform live load AND a 300 lbf (1.33 kN)
concentrated load applied over a small area at the location producing maximum stress.
Per IBC 1607.1 the concentrated load need NOT be combined with the uniform load — each
member is designed for the worse of the two. For a cantilever the concentrated load at
the free tip governs every arm here.

Sources (every capacity/coefficient cited):
  - IBC-2021 Table 1607.1 minimum live loads
    https://codes.iccsafe.org/content/IBC2021P2/chapter-16-structural-design#IBC2021P2_Ch16_Sec1607
  - OSHA 29 CFR 1910.28/1917 walking-working surfaces (workplace overlay of the same case)
  - Fibergrate molded FRP grating load tables (1" deep, 1"x4" mesh)
    https://www.fibergrate.com/Docs/ProductFiles/load_tables/fgload.pdf
  - Steel A36 / A500B mild steel Fy = 250 MPa; M12 Gr.8.8 Fub = 800 MPa (shared with ibc_frame_load)

Reuses the right-walkway ARM + long-BEAM checks from ibc_frame_load.py — the arm->IBC-upright
connection (joint CJ) is IBC-frame-owned (drawn on IBC-frame Sheet 5), so it is CROSS-REFERENCED
here, not re-validated.

Run:  python3 src/generators/walkway_load.py              # print the full validation report
      python3 src/generators/walkway_load.py --inject     # fill the §9 table in walkway-report.md
      python3 src/generators/walkway_load.py --check-blocks
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tbs_constants as k  # noqa: E402
from tbs_drawing import fmt_dia, fmt_in, fmt_num  # noqa: E402
from ibc_frame_load import (z_rhs, AS_M12, FUB_88, arm_notch_check, outer_beam_frame_check, service_loads,  # noqa: E402
                            service_results, notch_results, beam_results)

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_REPORT = os.path.join(_ROOT, "docs", "walkway-report.md")

# ── Load basis (US IBC/OSHA — IBC Table 1607.1) ──────────────────────────────
PSF = 47.880259           # 1 lbf/ft^2 -> Pa
LBF = 4.4482216           # 1 lbf -> N
LL_PSF = 60.0             # uniform live load (psf)
LL = LL_PSF * PSF / 1e6   # -> N/mm^2  (2.873e-3)
P_CONC = 300.0 * LBF      # concentrated live load -> 1334 N

FY = 250.0                # A36 / A500B mild-steel yield (MPa)
FY_CORTEN = 345.0         # Corten A (ASTM A606-4) yield (MPa)
TORQUE_WALL = 90.0        # M12 8.8 wall-bolt torque (N·m), dry
E = 200000.0              # steel modulus (MPa)
SF_TARGET = 2.0           # design target on yield (conservative vs code ASD Ω=1.67)

# ── FRP grate (Fibergrate 1" deep, 1-1/2" square mesh molded, the deck's own mesh — fgload.pdf) ──
# Read at the 24" (610 mm) row, the next tabulated span above the longest one between wall brackets.
GRATE_TAB_SPAN = 24 * 25.4
GRATE_MAXREC_PSF = 390.0
GRATE_CONC_DEFL_MM = 0.08 * 25.4   # 300 lb at midspan
GRATE_ULT_PSF = 1780.0
assert k.WALKWAY_BRACKET_SPAN <= GRATE_TAB_SPAN, "the grate spans further than its tabulated row"


def _z_solid(w, h):
    """Elastic section modulus (mm^3) of a solid rectangle, depth h in the bending direction."""
    return w * h * h / 6.0


def _i_rhs(w, h, t):
    """Second moment (mm^4) of a rectangular hollow section, bending about the axis ⟂ depth h."""
    return z_rhs(h, w, t) * h / 2.0


# Each check appends a row (element, demand, capacity, SF, note) and returns a printable block.
ROWS = []


def _row(elem, demand, cap, sf, note):
    ROWS.append((elem, demand, cap, sf, note))


def _cant_arm(reach_mm, w, h, t, label):
    """Cantilever tube arm under the 300 lbf tip point load: moment, capacity, SF, tip deflection."""
    m = P_CONC * reach_mm / 1e3                        # N·m
    z = z_rhs(h, w, t)
    mcap = z * FY / 1e3                                # N·m at yield
    sf = mcap / m
    d = P_CONC * reach_mm ** 3 / (3 * E * _i_rhs(w, h, t))
    return m, mcap, sf, d, f"{label} ({fmt_in(w).removesuffix('in')}×{fmt_in(h).removesuffix('in')}×{t / 25.4:.3f}in tube, {fmt_num(reach_mm)} mm cant.)"


# ── 1. Grate span ────────────────────────────────────────────────────────────
def grate_check():
    span, sf = k.WALKWAY_BRACKET_SPAN, GRATE_MAXREC_PSF / LL_PSF
    _row("Grate — uniform", f"{LL_PSF:.0f} psf", f"{GRATE_MAXREC_PSF:.0f} psf max-rec", f"{sf:.1f}",
         f"Fibergrate 1\" deep, 1-1/2\" mesh, 24\" row; longest span {span} mm")
    _row("Grate — concentrated", "300 lbf", f"{GRATE_CONC_DEFL_MM:.1f} mm defl", "—", f"midspan, 24\" row (L/{GRATE_TAB_SPAN / GRATE_CONC_DEFL_MM:.0f})")
    # the slit cuts the deck between two brackets: each side cantilevers from its bracket over the deck depth left inboard of the tray lip
    reach = max(min(abs(k.SPRAY_BAR_SLIT_X - x) for x in k.WALKWAY_BRACKET_XS if (x < k.SPRAY_BAR_SLIT_X) == left) for left in (True, False)) - k.SPRAY_BAR_SLIT_W / 2
    depth = k.WALKWAY_ARM_REACH - k.PROC_TRAY_YD_NEAR
    ult = GRATE_ULT_PSF * PSF / 1e6 * GRATE_TAB_SPAN ** 2 / 8            # N·mm per mm of width
    dem = P_CONC * reach / depth
    _row("Grate — beside the pole slit", f"{dem:.0f} N·mm/mm", f"{ult:.0f} N·mm/mm ultimate", f"{ult / dem:.1f}",
         f"300 lbf at the slit edge, {reach:.0f} mm past its bracket, on the 300 mm deck; SF on ultimate")
    return ("\n## 1. GRATE — molded FRP 1\", 1-1/2\" mesh (Fibergrate load tables, 24\" row) ##\n"
            f"  longest span between brackets {span} mm\n"
            f"  uniform: {LL_PSF:.0f} psf demand vs {GRATE_MAXREC_PSF:.0f} psf max-recommended -> SF {sf:.1f}\n"
            f"  concentrated: 300 lbf at midspan -> {GRATE_CONC_DEFL_MM:.1f} mm\n"
            f"  beside the pole slit: 300 lbf {reach:.0f} mm past the bracket -> {dem:.0f} vs {ult:.0f} N·mm/mm ultimate, SF {ult / dem:.1f}")


def end_seat_check():
    """The seats under the near/far deck ends. Left: the end floor-leg arm carries the seat past its tip, with torsion from a load
    at the seat's wall end. Right: the seat hangs off the side of the inner long beam."""
    w, h, t = k.LEFT_WK_CANT_ARM_W, k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T
    root = k.LEFT_WK_CANT_LEG_X + k.LEFT_WK_CANT_POST / 2
    reach = k.LEFT_WK_CANT_STD_REACH + k.WALKWAY_END_SEAT_W - root
    off = k.LEFT_WK_CANT_LEG_YDS[0] - k.WALKWAY_END_SEAT_YD_L
    sb = P_CONC * reach / z_rhs(h, w, t)
    tau = P_CONC * off / (2 * (w - t) * (h - t) * t)
    svm = math.sqrt(sb ** 2 + 3 * tau ** 2)
    _row("Deck end seat, on the floor-leg arm", f"{svm:.0f} MPa", f"{FY:.0f} MPa", f"{FY / svm:.2f}", f"300 lbf at the seat's far corner: {reach:.0f} mm bending + {off:.0f} mm torsion")
    leg, L = 5.0, k.WALKWAY_END_SEAT_L
    f = P_CONC * k.WALKWAY_END_SEAT_W / (L * h)                          # N/mm on the two long welds, top + bottom
    cap = _fillet_cap_permm(leg)
    _row("Deck end seat → inner long beam", f"{f:.0f} N/mm", f"{cap:.0f} N/mm", f"{cap / f:.0f}", f"5 mm flare-bevel along {L} mm, top + bottom")
    return ("\n## DECK END SEATS (2×1 tube, 4 off) ##\n"
            f"  on the floor-leg arm: bending {sb:.0f} + torsion {tau:.0f} -> {svm:.0f} MPa, SF {FY / svm:.2f}\n"
            f"  on the inner long beam: {f:.0f} N/mm of weld vs {cap:.0f}, SF {cap / f:.0f}")


# ── 2-3. Wall-cantilever bracket ARMS (redesigned to IBC/OSHA) ───────────────
def wall_bracket_check():
    ms, mcs, sfs, ds, ls = _cant_arm(k.WALKWAY_ARM_REACH, k.WALKWAY_BRACKET_ARM_W,
                                     k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T, "STD arm")
    mw, mcw, sfw, dw, lw = _cant_arm(k.WALKWAY_ARM_REACH_WIDE, k.WALKWAY_BRACKET_ARM_W_WIDE,
                                     k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T, "WIDE arm")
    _row("Wall bracket STD arm", f"{ms:.0f} N·m", f"{mcs:.0f} N·m", f"{sfs:.2f}",
         f"2×1×0.120 tube, {k.WALKWAY_ARM_REACH} mm; tip defl {ds:.1f} mm (L/{k.WALKWAY_ARM_REACH/ds:.0f})")
    _row("Wall bracket WIDE arm", f"{mw:.0f} N·m", f"{mcw:.0f} N·m", f"{sfw:.2f}",
         f"3×1×0.120 tube, {k.WALKWAY_ARM_REACH_WIDE} mm; deflection-governed, tip L/{k.WALKWAY_ARM_REACH_WIDE/dw:.0f}")
    return ("\n## 2-3. WALL-CANTILEVER BRACKET ARMS (arm depth spray-bar-capped at 25.4 mm) ##\n"
            f"  {ls}: 300 lbf tip -> M {ms:.0f} N·m  cap {mcs:.0f} N·m  SF {sfs:.2f}  |  tip defl {ds:.1f} mm (L/{k.WALKWAY_ARM_REACH/ds:.0f})\n"
            f"  {lw}: 300 lbf tip -> M {mw:.0f} N·m  cap {mcw:.0f} N·m  SF {sfw:.2f}  |  tip defl {dw:.1f} mm (L/{k.WALKWAY_ARM_REACH_WIDE/dw:.0f} — governs the widened bracket)")


# ── Exterior plate bending: safety factors on yield from src/cad/plate_bending.py (a thin-plate finite-element model;
# it needs scipy, so it is not run here). Key: what the plate backs, its thickness, its height, the crest pitch it was run at.
REINF_SF = {
    ("standard bracket, 3/8 × 8in", 3/8 * 25.4, 8 * 25.4, 278): 2.7,
    ("far pair behind the folded door, 3/8 × 8in", 3/8 * 25.4, 8 * 25.4, 278): 2.7,
    ("widened bracket, 1/2 × 8in", 1/2 * 25.4, 8 * 25.4, 278): 3.9,
    ("near pair behind the folded door, 3/8 × 10in", 3/8 * 25.4, 10 * 25.4, 278): 3.2,
}
assert ({(t, h) for *_, t, h in k.walkway_reinf_plates()} == {(t, h) for _, t, h, _ in REINF_SF}
        and {p for *_, p in REINF_SF} == {k.CONTAINER_CORR_PITCH}), "exterior plates changed: re-run src/cad/plate_bending.py and update REINF_SF"


# ── 4-5. Wall bolt group + corrugated-wall pull-through ──────────────────────
def wall_bolt_check():
    # Root moment (concentrated, standard bracket) reacted as a tension-compression couple on the
    # wall bolts: upper bolt(s) tension at Z175, lower bear/compress at Z42 -> lever ~133 mm.
    lever = k.WALKWAY_BRACKET_UPPER_BOLT_Z - k.WALKWAY_BRACKET_BOLT_Z_LO   # 113
    m_std = P_CONC * k.WALKWAY_ARM_REACH / 1e3
    t_up = m_std * 1e3 / lever                       # 1 upper bolt (std triangular pattern)
    t_cap = 0.9 * FUB_88 * AS_M12                     # M12 8.8 tensile (proof) capacity, N
    sf_bolt = t_cap / t_up
    # With the exterior plate bridging the corrugation, the bolt tension does not punch the sheet:
    # the plate carries it into the outer crests through its WW4 stitch welds. The crush sleeve
    # carries the bolt preload across the hollow, bearing on the 1.6 mm sheet.
    ww4_len = k.WALKWAY_WW4_CRESTS * k.WALKWAY_WW4_STITCHES * k.WALKWAY_WW4_STITCH_L
    cap_ww4 = _fillet_cap_permm(5) * ww4_len
    sf_ww4 = cap_ww4 / t_up
    preload = TORQUE_WALL * 1e3 / (0.2 * 12.0)          # T = K·F·d, K≈0.2 (dry zinc)
    a_sleeve = 3.14159 / 4 * (k.WALL_SLEEVE_OD ** 2 - k.WALL_SLEEVE_ID ** 2)
    s_sleeve = preload / a_sleeve
    sf_sleeve = FY / s_sleeve
    sf_sheet = FY_CORTEN / s_sleeve
    _row("Wall bolt tension (M12 8.8)", f"{t_up:.0f} N", f"{t_cap:.0f} N", f"{sf_bolt:.0f}",
         f"root-moment couple, {lever:.0f} mm lever")
    _row("Reinforcing plate → outer crests (WW4)", f"{t_up:.0f} N", f"{cap_ww4:.0f} N", f"{sf_ww4:.0f}",
         f"5 mm stitch welds, {ww4_len:.0f} mm ({k.WALKWAY_WW4_STITCHES} × {k.WALKWAY_WW4_STITCH_L} mm on each of the "
         f"{k.WALKWAY_WW4_CRESTS} bridged crests)")
    for (what, *_), sf in REINF_SF.items():
        _row(f"Reinforcing plate bending — {what}", f"{FY / sf:.0f} MPa", f"{FY:.0f} MPa", f"{sf:.1f}", "the upper bolts pull it in between two wall crests; plate model, see below the table")
    _row("Crush sleeve under preload", f"{s_sleeve:.0f} MPa", f"{FY:.0f} MPa", f"{sf_sleeve:.2f}",
         f"Ø{k.WALL_SLEEVE_OD}/Ø{k.WALL_SLEEVE_ID} tube, {preload / 1e3:.1f} kN at {TORQUE_WALL:.0f} N·m; "
         f"bears on the 1.6 mm sheet at SF {sf_sheet:.2f} (Corten {FY_CORTEN:.0f} MPa)")
    return ("\n## 4-5. WALL BOLT GROUP + PLATE WELDS + CRUSH SLEEVE ##\n"
            f"  root moment {m_std:.0f} N·m -> upper-bolt tension {t_up:.0f} N (lever {lever:.0f} mm)\n"
            f"  M12 8.8 tension cap {t_cap:.0f} N  SF {sf_bolt:.0f}   |   WW4 plate→crest welds cap {cap_ww4:.0f} N  SF {sf_ww4:.0f}\n"
            f"  crush sleeve {s_sleeve:.0f} MPa under {preload / 1e3:.1f} kN preload: SF {sf_sleeve:.2f} (sleeve), {sf_sheet:.2f} (sheet bearing)")


# ── Wall-bolt length: grip through ONE corrugated sheet ──────────────────────
M12_WASHER_T, M12_SPLIT_T, M12_NUT_M, M12_PITCH = 2.5, 2.5, 10.8, 1.75   # ISO 7089 / DIN 127 / ISO 4032
WALL_BOLT_L = k.IBC_WH_BOLT_L   # M12×75 91280A734 — the one wall-bolt length (2026-12-20)
WALL_BOLT_SHIMS = k.WALL_BOLT_HEAD_SHIMS   # shim washers under the head on the std/widened brackets (exterior), so the inside tail matches the M12×70's
WF3_CORNER_BOLT_L = k.IBC_WH_BOLT_L   # combined corner plates: 10 + 30 + 10 grip — no shims


def wall_bolt_grip_check():
    """Grip = exterior reinforcing plate + the corrugation depth (the single 1.6 mm wall sheet lies
    inside it, the bolt bridging the trough) + the bracket leg. Length must also take a flat washer
    each end, the split-lock, the nut and ≥2 pitches of protrusion."""
    out = []
    for label, leg, ext in (("std", k.WALKWAY_BRACKET_T, k.WALKWAY_REINF_T), ("widened", k.WALKWAY_WIDE_BRACKET_T, k.WALKWAY_REINF_T_WIDE)):
        grip = ext + k.CONTAINER_CORRUGATION_DEPTH + leg
        stack = grip + (2 + k.walkway_head_shims(ext)) * M12_WASHER_T + M12_SPLIT_T + M12_NUT_M
        out.append((label, leg, grip, stack + 2 * M12_PITCH, WALL_BOLT_L - stack, ext))
    cgrip = 2 * k.WALKWAY_WIDE_BRACKET_T + k.CONTAINER_CORRUGATION_DEPTH          # WF3 combined corner plate: interior + exterior plates
    cneed = cgrip + 2 * M12_WASHER_T + M12_SPLIT_T + M12_NUT_M + 2 * M12_PITCH
    out_corner = (cgrip, cneed, WF3_CORNER_BOLT_L - (cgrip + 2 * M12_WASHER_T + M12_SPLIT_T + M12_NUT_M))
    assert WF3_CORNER_BOLT_L >= cneed, out_corner
    worst = max(out, key=lambda r: r[3])
    flush_tail = k.FASTENERS["91263A945"]["L"] - (k.WALKWAY_REINF_T + k.CONTAINER_CORRUGATION_DEPTH + k.WALKWAY_WIDE_BRACKET_T + M12_WASHER_T + M12_SPLIT_T + M12_NUT_M)
    assert flush_tail >= 2 * M12_PITCH, flush_tail
    assert k.WALKWAY_REINF_T - k.FASTENERS["91263A945"]["head_h"] >= 1, "the countersink runs through the outside plate"
    assert WALL_BOLT_L >= worst[3], worst
    _row(f"Wall-bolt length (M12×{WALL_BOLT_L}; {WALL_BOLT_SHIMS} head shims std, none widened)", f"needs {worst[3]:.0f} mm", f"{WALL_BOLT_L} mm", "—",
         f"grip {out[0][2]:.0f} mm std / {out[1][2]:.0f} mm widened = {fmt_num(out[0][5])}/{fmt_num(out[1][5])} plate + "
         f"{k.CONTAINER_CORRUGATION_DEPTH} corrugation (one 1.6 mm sheet) + {fmt_num(out[0][1])}/{fmt_num(out[1][1])} leg; "
         f"protrudes {min(o[4] for o in out):.1f}–{max(o[4] for o in out):.1f} mm past the nut")
    return ("\n## WALL-BOLT LENGTH (single corrugated sheet) ##\n" + "\n".join(
        f"  {lab}: grip {g:.0f} mm -> needs {n:.1f} mm of M12×{WALL_BOLT_L}; protrusion {pr:.1f} mm"
        for lab, _, g, n, pr, _e in out) +
        f"\n  WF3 corner plate: grip {out_corner[0]:.0f} mm -> needs {out_corner[1]:.1f} mm of M12×{WF3_CORNER_BOLT_L}; protrusion {out_corner[2]:.1f} mm")


def arm_sfs():
    """SF on yield of every cantilever arm under the 300 lbf tip load — the drawing labels read these."""
    arm_x0 = k.LEFT_WK_CANT_LEG_X + k.LEFT_WK_CANT_POST / 2
    h, t = k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T
    return {"wall_std": _cant_arm(k.WALKWAY_ARM_REACH, k.WALKWAY_BRACKET_ARM_W, h, t, "")[2],
            "wall_wide": _cant_arm(k.WALKWAY_ARM_REACH_WIDE, k.WALKWAY_BRACKET_ARM_W_WIDE, h, t, "")[2],
            "leg_std": _cant_arm(k.LEFT_WK_CANT_STD_REACH - arm_x0, k.LEFT_WK_CANT_ARM_W, h, t, "")[2],
            "leg_wide": _cant_arm(k.LEFT_WK_CANT_WIDE_REACH - arm_x0, k.LEFT_WK_CANT_ARM_W_WIDE, h, t, "")[2]}


# ── Floor-leg foot, rib, sub-plate and its screws ────────────────────────────
TEK_SF = 3.0        # ICC-ES ESR-1976 Table 2's own factor on screw pull-out
FU_MEMBER = 310.0   # 45 ksi, the table's base steel: the container's members are at least that


def foot_check(wide=True):
    """300 lbf on the end of a punch-out arm, or of a standard one. The foot tips on its tray edge, the sub-plate on its own; the 4 bolts share the first in
    proportion to their distance from that edge, the screws opposite the leg take the second."""
    fl, _, ft = k.LEFT_WK_CANT_FOOT
    leg = next(y for y in k.LEFT_WK_CANT_LEG_YDS if wide == (k.WALKWAY_LEFT_WIDE_YD_L <= y <= k.WALKWAY_LEFT_WIDE_YD_R))
    b, fw = k.left_wk_leg(leg)
    rl, rh, rt = k.LEFT_WK_CANT_RIB
    x0, toe, tip = k.LEFT_WK_CANT_FOOT_X0, k.LEFT_WK_CANT_FOOT_X0 + fl, k.LEFT_WK_CANT_WIDE_REACH if wide else k.LEFT_WK_CANT_STD_REACH
    post, bolts = k.LEFT_WK_CANT_LEG_X - k.LEFT_WK_CANT_POST / 2, [x0 + d for d in k.LEFT_WK_CANT_FOOT_BOLT_DX]
    lever = [toe - b for b in bolts]
    T = [P_CONC * (tip - toe) * q / (2 * sum(p * p for p in lever)) for q in lever]            # N per bolt, two in each row

    def tee(h):
        a1, a2 = fw * ft, rt * h
        y = (a1 * ft / 2 + a2 * (ft + h / 2)) / (a1 + a2)
        return y, fw * ft**3 / 12 + a1 * (y - ft / 2)**2 + rt * h**3 / 12 + a2 * (ft + h / 2 - y)**2
    stress = []
    for x in (*bolts[1:], post):
        m = sum(2 * q * max(x - b, 0) for q, b in zip(T, bolts))
        h = rh - (rh - k.LEFT_WK_CANT_RIB_TIP_H) * (post - x) / rl
        y, i = tee(h)
        stress.append(m * (ft + h - y) / i)
    top = ft + rh - y
    pull = stress[-1] / 2 * top * rt                                                            # the rib's tension at the post
    tw = k.LEFT_WK_CANT_POST_T
    wall = FY * tw**2 / (1 - rt / b) * (2 * top / b + 4 * math.sqrt(1 - rt / b))
    xs, edge = k.FLOOR_PLATE_MEMBER_X, k.PROC_TRAY_X_L
    mine = [y for y in k.LEFT_SUBPLATE_SCREW_YDS if abs(y - leg) <= 120]
    up = P_CONC * (tip - edge) / (edge - xs)
    bent = []
    for x in bolts:
        span = max(mine) - min(mine) + 2 * (x - xs) * math.tan(math.radians(30))
        bent.append((up * (x - xs) - sum(2 * q * max(x - b, 0) for q, b in zip(T, bolts))) / _z_solid(span, k.FLOOR_PLATE_T))
    hold = 0.85 * k.CONTAINER_MEMBER_T * k.FASTENERS["90822A536"]["d"] * FU_MEMBER
    return dict(fw=fw, foot=max(stress), bare=m / _z_solid(fw, ft), bolt=T[0], pull=pull, wall=wall, up=up, n=len(mine), screw=up / len(mine), hold=hold,
                plate=max(bent), far=edge - P_CONC * (tip - edge) / (len(mine) * hold / TEK_SF))


TUBE_T = 0.120 * 25.4
# The arm on the post's top end, limit load over 300 lbf at the arm's end: a finite-element sum of the joint in 1/16in cubes of
# perfectly plastic 250 MPa steel, for exactly these sizes (post wall and top plate 1/4in).
TOP_JOINT_MODEL = {True: 2.4, False: 2.6}


def top_joint_check(wide):
    """The same joint by CIDECT Design Guide 3, eqs 5.3 and 5.5 (equal-width tubes in bending): the post's side walls, or the arm
    itself. Its full value holds at the post's end because a plate closes it. Returns (demand, post walls, arm) in N·m."""
    b = k.LEFT_WK_CANT_ARM_W_WIDE if wide else k.LEFT_WK_CANT_ARM_W
    h, t0, t1 = k.WALKWAY_BRACKET_ARM_H, k.LEFT_WK_CANT_POST_T, TUBE_T
    assert (b, round(t0, 2), round(k.LEFT_WK_CANT_CAP_T, 2)) == (k.LEFT_WK_CANT_POST_WIDE if wide else k.LEFT_WK_CANT_POST, 6.35, 6.35), "redo TOP_JOINT_MODEL"
    reach = (k.LEFT_WK_CANT_WIDE_REACH if wide else k.LEFT_WK_CANT_STD_REACH) - k.LEFT_WK_CANT_LEG_X - k.LEFT_WK_CANT_POST / 2
    return P_CONC * reach / 1e3, 0.5 * FY * t0 * (h + 5 * t0)**2 / 1e3, FY * (b * h * h - (b - 2 * t1) * (h - 2 * t1)**2) / 4e3


# ── 6-9. Left-walkway FLOOR-LEG cantilever (arm + post + foot anchors) ────────
def floor_leg_check():
    arm_x0 = k.LEFT_WK_CANT_LEG_X + k.LEFT_WK_CANT_POST / 2
    l_std = k.LEFT_WK_CANT_STD_REACH - arm_x0
    l_wide = k.LEFT_WK_CANT_WIDE_REACH - arm_x0
    ms, mcs, sfs, ds, _ = _cant_arm(l_std, k.LEFT_WK_CANT_ARM_W,
                                    k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T, "std")
    mw, mcw, sfw, dw, _ = _cant_arm(l_wide, k.LEFT_WK_CANT_ARM_W_WIDE,
                                    k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_T, "wide")
    # Post — the moment at its base is the arm's; the short legs' post is half as wide and sees half the load
    posts = [(m, z_rhs(k.LEFT_WK_CANT_POST, w, k.LEFT_WK_CANT_POST_T) * FY / 1e3) for m, w in ((mw, k.LEFT_WK_CANT_POST_WIDE), (ms, k.LEFT_WK_CANT_POST))]
    m_post, cap_post = min(posts, key=lambda q: q[1] / q[0])
    sf_post = cap_post / m_post
    _row("Floor-leg STD arm", f"{ms:.0f} N·m", f"{mcs:.0f} N·m", f"{sfs:.2f}",
         f"2×1×0.120, {l_std:.0f} mm cant.")
    _row("Floor-leg punch-out arm", f"{mw:.0f} N·m", f"{mcw:.0f} N·m", f"{sfw:.2f}",
         f"4×1×0.120, {l_wide:.0f} mm cant.")
    _row("Floor-leg post", f"{m_post:.0f} N·m", f"{cap_post:.0f} N·m", f"{sf_post:.1f}",
         f"4 × 2 × 1/4in on the punch-out legs, 2 × 2 × 1/4in on the standard ones; the {'standard' if m_post == ms else 'punch-out'} one governs")
    for name, wide in (("punch-out", True), ("STD", False)):
        m, walls, arm = top_joint_check(wide)
        _row(f"Floor-leg {name} arm on the post's top", f"{m:.0f} N·m", f"{min(walls, arm):.0f} N·m", f"{min(walls, arm) / m:.1f}",
             f"at the limit load, 250 MPa: CIDECT Design Guide 3, eqs 5.3 and 5.5, where the arm gives way before the post's walls ({walls:.0f} N·m). "
             f"A finite-element sum of the joint gives {TOP_JOINT_MODEL[wide]}. Both count on the post's 1/4in top plate")
    f, fs = foot_check(), foot_check(False)
    if fs["foot"] > f["foot"]:
        f = {**f, **{q: fs[q] for q in ("fw", "foot", "bare")}}
    _row("Floor-leg foot plate + rib", f"{f['foot']:.0f} MPa", f"{FY:.0f} MPa", f"{FY / f['foot']:.1f}",
         f"{fmt_num(f['fw'])} mm foot with the {fmt_num(k.LEFT_WK_CANT_RIB[0])}×{fmt_num(k.LEFT_WK_CANT_RIB[1])} mm × {fmt_in(k.LEFT_WK_CANT_RIB[2])} rib as one section; the foot alone would see {f['bare']:.0f} MPa")
    if fs["wall"] / fs["pull"] < f["wall"] / f["pull"]:
        f = {**f, "wall": fs["wall"], "pull": fs["pull"]}
    _row("Floor-leg post wall at the rib", f"{f['pull'] / 1e3:.1f} kN", f"{f['wall'] / 1e3:.1f} kN", f"{f['wall'] / f['pull']:.2f}",
         "the rib's top pulls on the 1/4in tube wall: yield line at 250 MPa. The post's base weld is given no share")
    _row("Floor-leg bolts (WF4b)", f"{f['bolt'] / 1e3:.1f} kN/bolt", f"{0.6 * FUB_88 * AS_M12 / 1e3:.1f} kN", f"{0.6 * FUB_88 * AS_M12 / f['bolt']:.0f}", "M12 Gr.8.8 in tension, the door-side pair")
    f = {**f, "plate": max(f["plate"], fs["plate"])}
    _row("Floor sub-plate, at the leg bolts", f"{f['plate']:.0f} MPa", f"{FY:.0f} MPa", f"{FY / f['plate']:.1f}",
         f"{fmt_in(k.FLOOR_PLATE_T)} plate bent between the screw line and the foot, over the width the screws reach at 30°")
    _row("Floor sub-plate screws (WF4a)", f"{f['screw']:.0f} N/screw", f"{f['hold']:.0f} N", f"{f['hold'] / f['screw']:.1f}",
         f"#14 in the assumed cross-member at X{k.FLOOR_PLATE_MEMBER_X}, {k.PROC_TRAY_X_L - k.FLOOR_PLATE_MEMBER_X} mm from the plate's tray edge; {f['n']} screws to a long arm. Pull-out in {k.CONTAINER_MEMBER_T} mm steel, 0.85·t·d·Fu")
    return ("\n## 6-9. LEFT-WALKWAY FLOOR-LEG CANTILEVER (arm + post + foot anchors) ##\n"
            f"  STD arm 2×1 {l_std:.0f} mm: M {ms:.0f} N·m cap {mcs:.0f} SF {sfs:.2f}\n"
            f"  PUNCH-OUT arm 4×1 {l_wide:.0f} mm: M {mw:.0f} N·m cap {mcw:.0f} SF {sfw:.2f}\n"
            f"  post, 1/4in wall: M_base {m_post:.0f} N·m cap {cap_post:.0f} SF {sf_post:.1f}\n"
            f"  foot + rib {f['foot']:.0f} MPa (bare foot {f['bare']:.0f}); post wall at the rib {f['pull']:.0f} vs {f['wall']:.0f} N, SF {f['wall'] / f['pull']:.2f}; sub-plate {f['plate']:.0f} MPa\n"
            f"  hold-down {f['up']:.0f} N per long leg over {f['n']} screws = {f['screw']:.0f} N each vs {f['hold']:.0f} N pull-out, SF {f['hold'] / f['screw']:.1f}\n"
            f"  furthest cross-member that holds at SF {TEK_SF:.0f}: X{f['far']:.0f}")


# ── 10. Combined corner plate (shared walkway beam + film rail) ──────────────
def _corner_reaction():
    # The RWK closed rectangle sheds its deck load to 4 corners + 2 mid-span arms. A conservative
    # corner reaction = a person (300 lbf) standing at a corner + the corner's share of the deck.
    deck_uniform = LL * k.WALKWAY_RIGHT_W * k.C_WID  # N (whole deck)
    return P_CONC + deck_uniform / 6.0            # person + 1/6 of the deck (4 corners + 2 arms)


def corner_plate_check():
    r_corner = _corner_reaction()
    # combined corner plate on 4× M12 to the wall: bolt shear governs; group cap is huge.
    bolt_cap = 4 * 0.6 * FUB_88 * AS_M12
    sf = bolt_cap / r_corner
    _row("Combined corner plate", f"{r_corner:.0f} N", f"{bolt_cap:.0f} N", f"{sf:.0f}",
         f"{fmt_in(k.WALKWAY_WIDE_BRACKET_T)} plate, 4× M12; shared with the BR film rail")
    return ("\n## 10. COMBINED CORNER PLATE (right corners — shared with the bottom film rail) ##\n"
            f"  corner reaction ~{r_corner:.0f} N (person + deck share) vs 4× M12 shear {bolt_cap:.0f} N  SF {sf:.0f}\n"
            f"  {fmt_in(k.WALKWAY_WIDE_BRACKET_T)} plate, permanently bolted; non-governing.")


# ── Cranked inner long beam — mitered butt welds at the 4 bends (WW10) ─────────
def _crank_weld():
    """The inner beam spans the far arm → far wall cleat; the 300 lbf point at the bend nearest midspan gives the
    worst bend moment (simply supported — conservative vs the continuous beam). At a 45° bend the moment resolves
    into bending + torsion on the ramp; the full-penetration miter butt weld develops the tube, so the check is
    the tube section at the joint (von Mises on Fy)."""
    y0, y1 = k.RWK_UP_YDS[1] + k.RWK_ARM_W / 2, k.C_WID - k.WALKWAY_BRACKET_T
    span = y1 - y0
    a = min(k.RWK_CRANK_BENDS, key=lambda y: abs(y - (y0 + y1) / 2)) - y0
    m = P_CONC * a * (span - a) / span / 1e3
    w, h, t = k.RWK_BEARER_W, k.RWK_AH, k.WALKWAY_BRACKET_ARM_T
    th = math.radians(k.RWK_CRANK_DEG)
    sig = m * 1e3 * math.cos(th) / z_rhs(h, w, t)
    tau = m * 1e3 * math.sin(th) / (2 * (w - t) * (h - t) * t)
    svm = math.hypot(sig, math.sqrt(3) * tau)
    return m, span, svm, FY / svm


def crank_weld_check():
    m, span, svm, sf = _crank_weld()
    _row("Cranked inner beam — miter welds (WW10)", f"{m:.0f} N·m", f"{FY:.0f} MPa", f"{sf:.1f}",
         f"300 lbf at the bend nearest midspan of the {span:,.0f} mm far-arm → cleat span; {k.RWK_CRANK_DEG:.0f}° bend = bending + torsion, "
         f"{svm:.0f} MPa von Mises in the tube; CJP miter butt develops the tube")
    return ("\n## CRANKED INNER BEAM — MITER BUTT WELDS (WW10) ##\n"
            f"  bend moment {m:.0f} N·m (span {span:.0f} mm) -> {svm:.0f} MPa von Mises at the {k.RWK_CRANK_DEG:.0f}° miter: SF {sf:.1f} on Fy {FY:.0f} MPa")


def cleat_check():
    """The right walkway's wall cleat: 300 lbf at the shelf's tip. The weld on top of the shelf reaches from the plate's edge to the beam only."""
    w, t, s = k.RWK_CLEAT_X[1] - k.RWK_CLEAT_X[0], k.WALKWAY_BRACKET_T, k.RWK_SHELF_T
    m = P_CONC * (55 - t) / 1e3
    shelf, plate = m * 1e3 / _z_solid(w, s), m * 1e3 / _z_solid(w - k.M12_CLR_D, t)
    d, c, sf = _moment_weld(m, s, k.RWK_X_L - k.RWK_CLEAT_X[0], 5)
    _row("Right-walkway wall cleat", f"{plate:.0f} MPa", f"{FY:.0f} MPa", f"{FY / plate:.1f}", f"300 lbf at the shelf's tip: plate at a bolt hole; shelf {shelf:.0f} MPa; weld WW8 {d:.0f} vs {c:.0f} N/mm, SF {sf:.1f}")
    return ("\n## RIGHT-WALKWAY WALL CLEAT ##\n"
            f"  {m:.0f} N·m: plate {plate:.0f} MPa (SF {FY / plate:.1f}), shelf {shelf:.0f} MPa (SF {FY / shelf:.1f}), WW8 SF {sf:.1f}; cut edge {k.RWK_CLEAT_X[1] - k.RWK_CLEAT_CX:.1f} mm from the bolts")


# ── 11-12. Right cantilever rectangle + arm->upright CJ (cross-referenced) ────
def soffit_clearance_check():
    """Arm / beam soffit vs the tray rim and the traveling spray beam over the whole 1:200 tray
    profile. Every walkway arm and right-rectangle beam shares the Z soffit; the rim and the beam
    both ride the Yd-sloped floor, so the minimum is at the far (high) rim."""
    soffit = k.WALKWAY_BRACKET_ARM_Z0
    yds = [k.PROC_TRAY_YD_NEAR + i for i in range(0, k.PROC_TRAY_D + 1, 10)]
    rim = {yd: k.tray_rim_top_z(0, yd) for yd in yds}
    beam = {yd: k.spray_beam_top_z(0, yd) for yd in yds}
    rim_yd = max(rim, key=rim.get)
    beam_yd = max(beam, key=beam.get)
    c_rim, c_beam = soffit - rim[rim_yd], soffit - beam[beam_yd]
    c_near = soffit - rim[k.PROC_TRAY_YD_NEAR]
    _row("Soffit clearance — tray rim", f"rim Z{rim[k.PROC_TRAY_YD_NEAR]:.0f}–{rim[rim_yd]:.0f}", f"soffit Z{soffit:.1f}",
         "—", f"min {c_rim:.1f} mm at the far rim (Yd{rim_yd}); {c_near:.1f} mm at the near rim")
    _row("Soffit clearance — spray beam", f"beam top Z{beam[k.PROC_TRAY_YD_NEAR]:.0f}–{beam[beam_yd]:.0f}", f"soffit Z{soffit:.1f}",
         "—", f"min {c_beam:.1f} mm at the far end of travel (Yd{beam_yd})")
    return ("\n## SOFFIT CLEARANCE over the 1:200 tray profile ##\n"
            f"  tray rim: min {c_rim:.1f} mm (far rim Yd{rim_yd}), {c_near:.1f} mm at the near rim\n"
            f"  spray beam: min {c_beam:.1f} mm (Yd{beam_yd})")


def cross_refs():
    bm, nt, svc = beam_results(), notch_results(), service_results()
    _row("RWK long beam (cross-ref)", "person + grate", f"SF {bm['sf']:.1f}", f"{bm['sf']:.1f}",
         "ibc_frame_load.outer_beam_frame_check — two SS segments (open corridor bay), full section")
    _row("RWK arm half-lap notch (cross-ref)", f"{nt['m_outer']:.0f} N·m", f"SF {nt['sf_post']:.2f}", f"{nt['sf_post']:.2f}",
         "ibc_frame_load.arm_notch_check — solid-bar rebalanced split")
    _row("Arm→upright CJ (IBC-owned)", f"{svc['m_conn']:.0f} N·m", f"SF {svc['sf_bolt']:.0f}", f"{svc['sf_bolt']:.0f}",
         "ibc_frame_load.service_loads — drawn on IBC-frame Sheet 5, cross-ref only")
    return ("\n## 11-12. RIGHT CANTILEVER RECTANGLE + ARM→UPRIGHT CJ (cross-referenced) ##\n"
            "  The right-walkway long/end beams + the arm half-lap notch are validated in\n"
            "  ibc_frame_load.py (outer_beam_frame_check / arm_notch_check); the arm→IBC-upright\n"
            "  connection (joint CJ) is IBC-frame-owned (IBC-frame Sheet 5) — cross-referenced, not re-checked here.")


# ── Phase B: fastener schedule (WF#) ─────────────────────────────────────────
# Walkway-scoped marks (WF/WW) so they can't collide with the IBC-frame joint marks
# (FA/BC/WH/CJ/RP/SP) or welds W1–W6.
# Torque for M12 Gr.8.8 through the (dry) corrugated wall ~90 N·m (matches the IBC WH/CJ wall bolts).
N_WIDE_BRK = sum(k.WALKWAY_NEAR_WIDE_X_L <= x <= k.WALKWAY_NEAR_WIDE_X_R for x in k.WALKWAY_BRACKET_XS)
N_STD_BRK = 2 * len(k.WALKWAY_BRACKET_XS) - N_WIDE_BRK
WF1_BOLTS, WF2_BOLTS = 3 * N_STD_BRK, 4 * N_WIDE_BRK
_BEHIND = [x for x in k.WALKWAY_BRACKET_XS if k.behind_folded_door(x)]
_wide = sum(k.WALKWAY_NEAR_WIDE_X_L <= x <= k.WALKWAY_NEAR_WIDE_X_R for x in _BEHIND)
WF1_FLUSH, WF2_FLUSH = 3 * (2 * len(_BEHIND) - _wide), 4 * _wide      # countersunk: behind the folded cargo doors
FLUSH_BOLT = f"M12×{k.FASTENERS['91263A945']['L']} countersunk, [91263A945](https://www.mcmaster.com/91263A945/), behind the folded cargo doors"
FASTENERS = [
    ("WF1", "Standard bracket → wall rib", f"{WF1_BOLTS - WF1_FLUSH} × M12×{WALL_BOLT_L} hex, [91280A734](https://www.mcmaster.com/91280A734/); {WF1_FLUSH} × {FLUSH_BOLT}",
     "Gr.8.8 zinc; countersunk 10.9 zinc", f"3/brkt × {N_STD_BRK} = {WF1_BOLTS}", "~90 N·m", f"hex: flat both ends + {WALL_BOLT_SHIMS} shims under the head; countersunk: flat under the nut only", "plain nut + split-lock"),
    ("WF2", "Widened bracket → wall rib", f"{WF2_BOLTS - WF2_FLUSH} × M12×{WALL_BOLT_L} hex, [91280A734](https://www.mcmaster.com/91280A734/); {WF2_FLUSH} × {FLUSH_BOLT}",
     "Gr.8.8 zinc; countersunk 10.9 zinc", f"4/brkt × {N_WIDE_BRK} = {WF2_BOLTS}", "~90 N·m", "flat both ends, no shims; countersunk: flat under the nut only", "plain nut + split-lock"),
    ("WF3", "Right-walkway wall cleat + combined corner plate → wall", f"M12×{WALL_BOLT_L} hex, [91280A734](https://www.mcmaster.com/91280A734/) (cleats + corner plates)",
     "Gr.8.8 zinc", f"{k.RWK_CLEAT_WALL_BOLTS}/cleat × 2 + {k.FP_BR_PLATE_WALL_BOLTS}/plate × 2 = {k.WF3_WALL_BOLTS}", "~90 N·m", f"flat both ends (+ {WALL_BOLT_SHIMS} head shims on the cleats)", "plain nut + split-lock"),
    ("WF6", "Crush sleeve in the corrugation, every wall bolt (WF1–WF3)", f"Ø{k.WALL_SLEEVE_OD}/Ø{k.WALL_SLEEVE_ID} DOM steel tube × {k.WALL_SLEEVE_L} mm, cut to measured depth",
     "1020 DOM", f"{WF1_BOLTS + WF2_BOLTS + k.WF3_WALL_BOLTS}", "—", "—", "—"),
    ("WF4a", "Floor-anchor sub-plate → floor cross-member under its door side (§5.2; its place is assumed)", "#14×3½″ flanged-hex self-driller",
     "410 stainless", f"{len(k.LEFT_SUBPLATE_SCREW_YDS)}, in one row at X{k.FLOOR_PLATE_MEMBER_X}", "driven to seat (no torque spec)", "none: flanged head", "thread-forming (self-locking)"),
    ("WF4b", "Floor-leg foot plate → sub-plate (tapped boss)", "M12×30 into tapped boss (tip into a floor-ply relief hole)",
     "Gr.8.8 zinc", "4/foot × 5 = 20", "snug + locker", "split-lock under head", "thread-locker (tapped boss)"),
    ("WF5", "Grating hold-down clip → bracket arm / long beam (closed tube)",
     f"Type M saddle clip + M{k.WALKWAY_CLIP_SCREW_D}×{k.WALKWAY_CLIP_SCREW_L} zinc 8.8 hex screw into an M{k.WALKWAY_CLIP_SCREW_D} rivet nut "
     f"([95105A183](https://www.mcmaster.com/95105A183/), Ø{k.WALKWAY_CLIP_RIVNUT_DRILL} drill) in the tube top wall; tapped M{k.WALKWAY_CLIP_SCREW_D} in a solid flat-bar arm",
     "316 SS clip; zinc 8.8 screw + zinc steel rivet nut", f"{k.WALKWAY_GRATE_CLIP_N}: one at each corner of every clipped piece but the {k.RWK_COVER_SCREW_N} under the pipe cover", "snug (~5 N·m)", "—", "—"),
    ("WF7", "Right-walkway beam locks — inner beam → wall-cleat shelf · outer beam → corner-plate upstand",
     f"M6×{k.RWK_LOCK_TOP_L} hex ([91280A342](https://www.mcmaster.com/91280A342/)) down into an M6 tap in the shelf, {k.RWK_LOCK_YD_CLEAT}mm from the wall; its head stands in a pocket in the grating's underside, Ø{k.RWK_LOCK_POCKET_D} × {k.RWK_LOCK_POCKET_DEPTH}mm deep · M6×{k.RWK_LOCK_SIDE_L} hex "
     f"([91287A137](https://www.mcmaster.com/91287A137/)) from outboard into an M6 rivet nut in the beam wall",
     "zinc 8.8 · 18-8", "1/cleat × 2 + 1/plate × 2 = 4", "snug (~5 N·m)", "—", "Loctite 243"),
]


def fastener_table_md():
    lines = ["| Mark | Joint | Fastener | Grade | Qty | Torque | Washer | Locker |",
             "|------|-------|----------|-------|-----|--------|--------|--------|"]
    for r in FASTENERS:
        lines.append("| " + " | ".join(r) + " |")
    lines.append(f"| CJ (IBC-owned) | Center-arm end-plate → IBC upright + half-lap hold-down | "
                 f"M12×{k.IBC_CJ_BOLT_L} + M{k.RWK_HL_SCREW_D}×{k.RWK_HL_SCREW_L} flat-head | Gr.8.8 / 18-8 SS | cross-ref | — | — | see IBC-frame Sheet 5 |")
    return "\n".join(lines)


# ── Phase B: weld schedule (WW#) ─────────────────────────────────────────────
FU_WELD = 480.0   # E70xx electrode ultimate (MPa)


def _fillet_cap_permm(leg):
    """Fillet-weld capacity per mm of length (N/mm) at throat = 0.707·leg, shear 0.6·Fu."""
    return 0.707 * leg * 0.6 * FU_WELD


def _moment_weld(m_nm, depth_mm, weld_len_mm, leg):
    """A root moment carried as a tension/compression couple over the section depth: the flange
    weld (weld_len long) sees force M/depth. Returns (demand N/mm, cap N/mm, SF)."""
    dem = (m_nm * 1e3 / depth_mm) / weld_len_mm
    cap = _fillet_cap_permm(leg)
    return dem, cap, cap / dem


def _beam_seat_weld():
    """WW9: the walkway-beam cleat on the corner plate as a line weld — its underside, less the gap at the washer,
    plus the outboard end, seat to upstand top. Corner reaction at mid-seat, elastic. Returns (reaction N, demand N/mm, SF)."""
    r = _corner_reaction()
    b = k.RWK_X_R + k.RWK_UPSTAND_T - (k.RAIL_X_R + k.FP_CORNER_SEAT_PLATE_W / 2 - k.FP_BR_PLATE_W) - k.FP_BR_SEAT_WELD_GAP
    v = k.FP_BR_BEAM_SEAT_T + k.FP_BR_CLEAT_UP_H
    zc = v * v / 2 / (b + v)
    i = b * zc**2 + v**3 / 12 + v * (v / 2 - zc)**2
    dem = math.hypot(r * k.FP_BR_SEAT_D / 2 * (v - zc) / i, r / (b + v))
    return r, dem, _fillet_cap_permm(k.FP_BR_SEAT_FILLET) / dem


def weld_rows():
    """(mark, joint, leg, note-with-SF). Governing throats load-checked; the rest AWS D1.1 minimums."""
    # WW1 std bracket ARM(2×1)→leg: root moment 400 N·m over the tube depth 25.4, top weld 50.8 long.
    d1, c1, sf1 = _moment_weld(P_CONC * k.WALKWAY_ARM_REACH / 1e3, k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_W, 5)
    # WW2 widened ARM(3×1)→leg: 667 N·m, top weld 76.2 long.
    d2, c2, sf2 = _moment_weld(P_CONC * k.WALKWAY_ARM_REACH_WIDE / 1e3, k.WALKWAY_BRACKET_ARM_H, k.WALKWAY_BRACKET_ARM_W_WIDE, 5)
    # WW6 floor-leg punch-out ARM(4×1)→post: the arm's top wall pulls on a full-depth bevel weld as wide as the arm.
    arm_x0 = k.LEFT_WK_CANT_LEG_X + k.LEFT_WK_CANT_POST / 2
    m_fl = P_CONC * (k.LEFT_WK_CANT_WIDE_REACH - arm_x0) / 1e3
    pull = m_fl * 1e3 / (k.WALKWAY_BRACKET_ARM_H - k.WALKWAY_BRACKET_ARM_T)
    hold = 0.6 * FU_WELD * k.WALKWAY_BRACKET_ARM_T * k.LEFT_WK_CANT_ARM_W_WIDE
    # WW7 floor-leg post→foot: same base moment over the 50.8 post depth, door-side weld as long as the post is wide.
    d7, c7, sf7 = _moment_weld(m_fl, k.LEFT_WK_CANT_POST, k.LEFT_WK_CANT_POST_WIDE, 5)
    # WW13 top plate→post: half the arm's pull down each of the two side walls the arm bends.
    side = 0.6 * FU_WELD * k.LEFT_WK_CANT_CAP_WELD * (k.LEFT_WK_CANT_POST - 2 * k.LEFT_WK_CANT_POST_T)
    ww9 = _beam_seat_weld()
    return [
        ("WW1", f"Std bracket 2×1 arm → {fmt_in(k.WALKWAY_BRACKET_T)} leg (GOVERNING)", "5mm all-round",
         f"root M {P_CONC*k.WALKWAY_ARM_REACH/1e3:.0f} N·m → {d1:.0f} N/mm vs {c1:.0f} N/mm, SF {sf1:.1f}"),
        ("WW2", f"Widened 3×1 arm → {fmt_in(k.WALKWAY_WIDE_BRACKET_T)} leg (GOVERNING)", "5mm all-round",
         f"root M {P_CONC*k.WALKWAY_ARM_REACH_WIDE/1e3:.0f} N·m → SF {sf2:.1f}"),
        ("WW3", "Gusset → leg + gusset → arm", "5mm", f"braces the arm root; AWS D1.1 min for {fmt_in(k.WALKWAY_BRACKET_T)[:-2]} / {fmt_in(k.WALKWAY_WIDE_BRACKET_T)} plate"),
        ("WW4", "Reinforcing plate → outer corrugation crests", f"5mm stitched, {k.WALKWAY_WW4_STITCHES} × {k.WALKWAY_WW4_STITCH_L}mm on each of {k.WALKWAY_WW4_CRESTS} crests", "carries the wall-bolt tension into the wall (§9)"),
        ("WW5", "Rectangle long ↔ end-beam corners (right walkway)", "5mm", "closed-frame corners; AWS D1.1 min (tube ≤6mm)"),
        ("WW6", "Floor-leg arm → post, each as wide as the other (GOVERNING)", "5mm fillet underneath; on top + both sides a bevel through the wall, ground flush",
         f"4×1 arm: root M {m_fl:.0f} N·m → {pull / 1e3:.0f} kN on the top weld vs {hold / 1e3:.0f} kN, SF {hold / pull:.1f}. The post behind it: §9"),
        ("WW7", "Floor-leg post → foot plate (GOVERNING)", "5mm on 3 sides, 5mm bevel flush on the tray side",
         f"base M {m_fl:.0f} N·m → SF {sf7:.1f}; also carries the {P_CONC:.0f} N vertical in shear"),
        ("WW8", "Wall cleat — back-plate + shelf", "5mm", "along the underside, and on top beside the long beam. The long beam bears on the shelf, locked by an M6 screw (WF7)"),
        ("WW9", "Combined corner plate — walkway beam seat + upstand, and the BR film-rail seat", f"{k.FP_BR_SEAT_FILLET}mm",
         f"under each seat and up its open ends, the full height of the upstand; none on top, where the beam and the rail lie. Under the beam seat it stops for {k.FP_BR_SEAT_WELD_GAP}mm at the bolt's washer. Beam seat: {ww9[0]:.0f} N at mid-seat → {ww9[1]:.0f} N/mm, SF {ww9[2]:.1f}. Film-plane Sheet F11"),
        ("WW10", f"Cranked inner long beam — {k.RWK_CRANK_MITER_DEG:g}° miter butt joints at the 4 bends (right walkway)",
         "CJP all-round (0.120in wall)", f"bend moment {_crank_weld()[0]:.0f} N·m → SF {_crank_weld()[3]:.1f} (tube developed)"),
        ("WW11", "Deck end seat → end floor-leg arm tip / inner long beam side; deck seat → near cantilever arm, beside the pipe opening", "5mm", "all-round at the arm tip; flare-bevel along the top (ground flush) + bottom edges at the beam (§9)"),
        ("WW12", "Floor-leg rib → foot plate + post", "5mm both sides", f"along the foot and up the post; the corner clipped {k.LEFT_WK_CANT_RIB_SNIPE}mm over WW7. The rib pulls {foot_check()['pull'] / 1e3:.1f} kN on the post → SF {2 * (k.LEFT_WK_CANT_RIB[1] - k.LEFT_WK_CANT_RIB_SNIPE) * _fillet_cap_permm(5) / foot_check()['pull']:.0f}"),
        ("WW13", "Floor-leg top plate → post, inside its open top", f"{k.LEFT_WK_CANT_CAP_WELD}mm bevel all round, ground flush", f"{pull / 2e3:.0f} kN along each of the two sides beside the arm vs {side / 1e3:.0f} kN, SF {2 * side / pull:.1f}"),
        ("CJ/W (IBC-owned)", "Half-lap seat + arm end-plate welds", "5mm", "IBC-frame schedule — cross-ref, not scheduled here"),
    ]


# ── Phase C: datum + tolerance scheme ────────────────────────────────────────
# Datums registered to the container + the film plane so the walkway lands in the same frame as the
# subsystems it interfaces (the spray bar, the film-plane rail).  General weldment tolerance = ISO 13920
# Class B; welds = AWS D1.1.  Functional (tighter) tolerances are listed per critical feature.
def datums_md():
    return "\n".join([
        "| Datum | Definition | References |",
        "|-------|-----------|------------|",
        f"| **A** | Floor plane — the container floor / floor-anchor sub-plate underside (Z0; the leg posts are trimmed by the plate thickness so deck + clearances hold) | all heights: deck Z{int(k.WALKWAY_H)}, arm top Z{int(k.RWK_ARM_TOP)}, bolt Z{int(k.WALKWAY_BRACKET_BOLT_Z_LO)}/Z{int(k.WALKWAY_BRACKET_UPPER_BOLT_Z)}; the 1in-deep arms/beams are dimensioned from their top (soffit Z{fmt_num(k.WALKWAY_BRACKET_ARM_Z0)}, reference) |",
        f"| **B** | The two long wall faces — pinhole wall (Yd0) + film-plane wall (Yd{int(k.C_WID)}) interior faces the brackets bolt to | all Yd bracket/deck positions, bracket stations (one per wall flat used, §2) |",
        f"| **C** | Rail datum — film-plane rail X{int(k.RAIL_X_L)} (left) / X{int(k.RAIL_X_R)} (right) | the right-walkway outer edge (X{int(k.WALKWAY_RIGHT_X_R)}) + combined corner plate register to C (shared with the film plane) |",
    ])


def tolerances_md():
    dx = k.WALKWAY_BRACKET_BOLT_DX
    rows = [
        ("Deck coplanarity — grate-bearing tops, all 4 sections", "A", "±2 mm", "level walking surface"),
        ("Bracket arm reach (tip X)", "B", "±2 mm", "grate-edge bearing only"),
        (f"Wall-bolt pattern (±{dx}/±{k.WALKWAY_BRACKET_BOLT_DX} X, Z{k.WALKWAY_BRACKET_BOLT_Z_LO}/Z{k.WALKWAY_BRACKET_UPPER_BOLT_Z})", "B", "±0.5 mm", "must align reinf-plate + wall holes"),
        (f"Foot-anchor pattern (X +{k.LEFT_WK_CANT_FOOT_BOLT_DX[0]}/+{k.LEFT_WK_CANT_FOOT_BOLT_DX[1]}, ±{k.LEFT_WK_CANT_FOOT_BOLT_DY} Yd)", "A", "±1 mm", f"M12 in {fmt_dia(k.M12_CLR_D)} holes over the sub-plate's tapped bosses"),
        (f"Spray-bar slit position (X{int(k.SPRAY_BAR_SLIT_X)})", "C", "±2 mm", "align to the traveling spray bar"),
        ("Muslin notch / drum-exit punch-out position", "B/C", "±3 mm", "clearance features"),
        ("Combined corner-plate seat Z (walkway beam + film rail)", "A+C", "±1 mm", "shared level interface with the film plane"),
        (f"Arm / rectangle-beam top Z{fmt_num(k.RWK_ARM_TOP)} (soffit Z{fmt_num(k.WALKWAY_BRACKET_ARM_Z0)} sets the spray-bar clearance)", "A", "+2 / −0 mm", "the soffit must NOT drop below the spray-bar clearance"),
    ]
    lines = ["| Feature | Datum | Tolerance | Why |", "|---------|-------|-----------|-----|"]
    for f, d, tol, why in rows:
        lines.append(f"| {f} | {d} | {tol} | {why} |")
    lines.append("| *General (all else)* | — | **ISO 13920 Class B** | weldment linear/angular; welds per **AWS D1.1** |")
    return "\n".join(lines)


# ── Phase D: member cut list + stock linear-feet summary ─────────────────────
def _mm_ft(mm):
    return f"{mm/304.8:.1f} ft"


def crank_pieces():
    """[(piece, long-point length, short-point length)] — the cranked inner long beam (Yd RWK_CLEAT_T..C_WID−RWK_CLEAT_T)
    sawn as 5 pieces with RWK_CRANK_MITER_DEG miters (k.rwk_crank_corners), lengths measured along the tube edges."""
    y0, y1 = k.WALKWAY_BRACKET_T, k.C_WID - k.WALKWAY_BRACKET_T
    c = k.rwk_crank_corners(k.RWK_X_L)
    edge = lambda p, q: math.hypot(q[0] - p[0], q[1] - p[1])
    runs = [("near run", (k.RWK_X_L, y0), (k.RWK_X_L + k.RWK_BEARER_W, y0), c[0][0], c[0][1])]
    runs += [(nm, c[i][0], c[i][1], c[i + 1][0], c[i + 1][1]) for i, nm in enumerate(("ramp-out", "jog", "ramp-in"))]
    runs += [("far run", c[3][0], c[3][1], (k.RWK_X_L, y1), (k.RWK_X_L + k.RWK_BEARER_W, y1))]
    out = []
    for nm, li, ri, lo, ro in runs:
        a, b = edge(li, lo), edge(ri, ro)
        out.append((nm, max(a, b), min(a, b)))
    return out


def _miter_note(lp, sp):
    m = f"{k.RWK_CRANK_MITER_DEG:g}°"
    return (f"{m} miter both ends, parallel; {sp:.0f} mm each edge" if abs(lp - sp) < 0.5 else
            f"{m} miter; long point {lp:,.0f} / short point {sp:,.0f} mm")


def cut_list_md():
    arm_x0 = k.LEFT_WK_CANT_LEG_X + k.LEFT_WK_CANT_POST / 2
    fl_std = round(k.LEFT_WK_CANT_STD_REACH - arm_x0)
    fl_wide = round(k.LEFT_WK_CANT_WIDE_REACH - arm_x0)
    end_beam = round(k.RWK_BEARER_XS[1] - (k.RWK_X_L + k.RWK_BEARER_W))
    post_h = round(k.WALKWAY_H - k.WALKWAY_GRATE_T - k.FLOOR_PLATE_T - k.LEFT_WK_CANT_FOOT[2])   # 99 — foot-plate top → grate bottom (3D)
    inner = crank_pieces()
    outer_near = k.RWK_UP_YDS[0] + k.RWK_ARM_W - 10                    # outer run: combined plate (Yd10) → near arm
    outer_far = (k.C_WID - 10) - k.RWK_UP_YDS[1]                        # far arm → combined plate
    arm_std = k.WALKWAY_ARM_REACH - k.WALKWAY_BRACKET_T                 # tube as cut: plate face → arm tip
    arm_wide = k.WALKWAY_ARM_REACH_WIDE - k.WALKWAY_WIDE_BRACKET_T
    # (member, stock section, length mm, qty)
    members = [
        ("Near/far bracket arm — standard", "2×1×0.120in tube", arm_std, N_STD_BRK),
        ("Near/far bracket arm — widened", "3×1×0.120in tube", arm_wide, N_WIDE_BRK),
        ("Near/far deck end seat", "2×1×0.120in tube", k.WALKWAY_END_SEAT_L, 4),
    ] + [(f"Right-rectangle inner long beam — {name} ({_miter_note(lp, sp)})", "2×1×0.120in tube", lp, 1)
         for name, lp, sp in inner] + [
        ("Right-rectangle outer long beam — near run", "2×1×0.120in tube", outer_near, 1),
        ("Right-rectangle outer long beam — far run", "2×1×0.120in tube", outer_far, 1),
        ("Right-rectangle end beam", "2×1×0.120in tube", end_beam, 2),
        ("Floor-leg post — standard", "2×2×1/4in SHS", post_h, 2),
        ("Floor-leg post — drum-exit punch-out", "4×2×1/4in tube", post_h, 3),
        ("Floor-leg arm — standard", "2×1×0.120in tube", fl_std, 2),
        ("Floor-leg arm — drum-exit punch-out", "4×1×0.120in tube", fl_wide, 3),
    ]
    lines = ["| Member | Stock | Length (mm) | Qty |", "|--------|-------|-------------|-----|"]
    for name, stock, ln, qty in members:
        lines.append(f"| {name} | {stock} | {ln:.0f} | {qty} |")
    # stock linear-feet (net; add cut/kerf waste at the shop)
    tube_2x1 = N_STD_BRK * arm_std + 4 * k.WALKWAY_END_SEAT_L + 2 * fl_std + sum(lp for _, lp, _ in inner) + outer_near + outer_far + 2 * end_beam
    tube_3x1 = 5 * arm_wide
    tube_4x1 = 3 * fl_wide
    shs_2x2, tube_4x2 = 2 * post_h, 3 * post_h
    lines += [
        "| **Stock summary (net, add kerf/waste)** | | | |",
        f"| 2×1×0.120in tube | — | {tube_2x1:.0f} = {_mm_ft(tube_2x1)} | — |",
        f"| 3×1×0.120in tube | — | {tube_3x1:.0f} = {_mm_ft(tube_3x1)} | — |",
        f"| 4×1×0.120in tube | — | {tube_4x1:.0f} = {_mm_ft(tube_4x1)} | — |",
        f"| 2×2×1/4in SHS | — | {shs_2x2:.0f} = {_mm_ft(shs_2x2)} | — |",
        f"| 4×2×1/4in tube | — | {tube_4x2:.0f} = {_mm_ft(tube_4x2)} | — |",
    ]
    lines.append("| *IBC-post center arms (×2, solid 2×1 bar)* | | | *IBC-frame cut list* |")
    return "\n".join(lines)


# ── Phase D: plate fabrication schedule (holes / PCD) ─────────────────────────
def plate_schedule_md():
    dx = k.WALKWAY_BRACKET_BOLT_DX
    zlo, zlow, zhi = k.WALKWAY_BRACKET_BOLT_Z_LO, k.WALKWAY_BRACKET_BOLT_Z_LO_WIDE, k.WALKWAY_BRACKET_UPPER_BOLT_Z
    ext = [(round(x1 - x0), t, h, k.behind_folded_door(x0 + k.WALKWAY_REINF_W / 2)) for _, x0, x1, t, h in k.walkway_reinf_plates()]
    own = f"{fmt_dia(k.M12_CLR_D)} (M12), the bracket's own"
    csk = f"both brackets' patterns, {k.CONTAINER_CORR_PITCH} apart; countersunk Ø{k.FASTENERS['91263A945']['head_d']} × 90° outside"
    kinds = [("standard bracket", k.WALKWAY_REINF_W, k.WALKWAY_REINF_T, k.WALKWAY_REINF_H, False, own, f"±{dx} X @ Z{zlo}; 0 @ Z{zhi} (triangular)"),
             ("widened bracket", k.WALKWAY_REINF_W, k.WALKWAY_REINF_T_WIDE, k.WALKWAY_REINF_H, False, own, f"±{dx} X @ Z{zlow} & Z{zhi} (rectangular)"),
             ("right-hand end pair", k.WALKWAY_REINF_PAIR_W, k.WALKWAY_REINF_T, k.WALKWAY_REINF_H, False, own, f"both brackets' patterns, {k.CONTAINER_CORR_PITCH} apart"),
             ("far pair behind the cargo door", k.WALKWAY_REINF_PAIR_W, k.WALKWAY_REINF_T, k.WALKWAY_REINF_H, True, own, csk),
             ("near pair behind the cargo door", k.WALKWAY_REINF_PAIR_W, k.WALKWAY_REINF_T, k.WALKWAY_REINF_H_TALL, True, own, csk)]
    assert sum(ext.count((w, t, h, f)) for _, w, t, h, f, *_ in kinds) == len(ext), ext
    fdx = k.LEFT_WK_CANT_FOOT_BOLT_DX
    fdy = k.LEFT_WK_CANT_FOOT_BOLT_DY
    fl, fw, ft = k.LEFT_WK_CANT_FOOT
    rows = [
        *((f"Foot plate — {name}", f"{fl:.0f}×{w:.0f}", f"{ft:.0f}", f"4× {fmt_dia(k.M12_CLR_D)} (M12)",
           f"X +{fdx[0]}/+{fdx[1]} from left edge × Yd ±{fdy} about the middle", n) for name, w, n in (("standard leg", fw, "2"), ("punch-out leg", k.LEFT_WK_CANT_FOOT_W_WIDE, "3"))),
        *((f"Top plate — {name}", f"{fmt_num(k.LEFT_WK_CANT_POST - 2 * k.LEFT_WK_CANT_POST_T)}×{fmt_num(w - 2 * k.LEFT_WK_CANT_POST_T)}, all four top edges beveled {k.LEFT_WK_CANT_CAP_WELD} × 45°; corners to suit the tube", fmt_num(round(k.LEFT_WK_CANT_CAP_T, 1)), "none", "—", n)
          for name, w, n in (("standard leg", k.LEFT_WK_CANT_POST, "2"), ("punch-out leg", k.LEFT_WK_CANT_POST_WIDE, "3"))),
        ("Floor-leg rib", f"{fmt_num(k.LEFT_WK_CANT_RIB[0])}×{fmt_num(k.LEFT_WK_CANT_RIB[1])}, tapering to {k.LEFT_WK_CANT_RIB_TIP_H}; {k.LEFT_WK_CANT_RIB_SNIPE}mm clipped off the inside corner", f"{k.LEFT_WK_CANT_RIB[2]:.0f}", "none", "—", "5"),
        *((f"Reinforcing plate — {name}", f"{w}×{fmt_num(h)} ({h / 25.4:.0f}in bar), bottom edge at Z{k.WALKWAY_REINF_Z0}", fmt_num(t), holes, where, str(ext.count((w, t, h, f))))
          for name, w, t, h, f, holes, where in kinds),
        ("Bracket vertical leg — std / widened", f"{k.WALKWAY_BRACKET_PLATE_W}×{k.WALKWAY_BRACKET_H} / {k.WALKWAY_BRACKET_PLATE_W_WIDE}×{k.WALKWAY_WIDE_BRACKET_H}", "8 / 10", "same holes as the reinf plate",
         "same bolt pattern; arm + gusset welded on", f"{N_STD_BRK} / {N_WIDE_BRK}"),
        ("Combined corner plate (interior + exterior pair)", f"{k.FP_CORNER_SEAT_PLATE_W + k.RWK_BEARER_W:.0f}×~271", f"{k.FP_CORNER_SEAT_PLATE_T + 2:.0f}", f"4× {fmt_dia(k.M12_CLR_D)} corner",
         "shared with the BR film rail (fp_combined_corner_plate); the exterior plate sandwiches the wall", "4"),
        ("Wall cleat (back + ext + shelf)", f"{fmt_num(k.RWK_CLEAT_X[1] - k.RWK_CLEAT_X[0])} (back, shelf) / {k.RWK_CLEAT_EXT_W} (ext)×(bolt span)", "8", f"2× {fmt_dia(k.M12_CLR_D)} horizontal",
         "below-shelf + above-beam, clear of the beam edge", "2"),
        ("Transition bearing plate", f"{k.WALKWAY_TRANSITION_PLATE_W}×{k.WALKWAY_ARM_REACH_WIDE - k.WALKWAY_WIDE_BRACKET_T:.0f}", "5", f"4× M{k.WALKWAY_CLIP_SCREW_D} tapped through plate + arm wall",
         f"±{k.WALKWAY_JOINT_CLIP_X} X from the joint; Yd as Sheet 7; welded to the arm top at each 300↔500 width step", "2"),
    ]
    lines = ["| Plate | Blank (mm) | Thk (mm) | Holes | Positions / PCD | Qty |",
             "|-------|-----------|----------|-------|-----------------|-----|"]
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    lines.append(f"| *CJ arm end + backing plates (×4)* | 65×190 end · 50.8×155.6 back | 8 | 2× {fmt_dia(k.M12_CLR_D)} (M12) | *IBC-frame plate schedule* | — |")
    return "\n".join(lines)


def weld_table_md():
    lines = ["| Mark | Weld | Leg | Basis / check |",
             "|------|------|-----|---------------|"]
    for mark, joint, leg, note in weld_rows():
        lines.append(f"| {mark} | {joint} | {leg} | {note} |")
    return "\n".join(lines)


def schedules_report():
    out = ["\n########## FASTENER SCHEDULE (WF#) ##########"]
    for r in FASTENERS:
        out.append(f"  {r[0]}: {r[1]} — {r[2]} {r[3]}, {r[4]}, {r[5]}")
    out.append("\n########## WELD SCHEDULE (WW#) — governing throats load-checked ##########")
    for mark, joint, leg, note in weld_rows():
        out.append(f"  {mark}: {joint} — {leg} — {note}")
    out.append("\n########## DATUMS + TOLERANCES (Phase C) ##########")
    out.append("  A = floor plane · B = wall faces · C = film-plane rail datum (X260/X4649)")
    out.append("  general = ISO 13920 Class B; welds = AWS D1.1; functional tolerances per feature (see report §10.3)")
    out.append("\n########## MEMBER CUT LIST + STOCK SUMMARY (Phase D) ##########")
    out.append("  " + cut_list_md().replace("\n", "\n  "))
    out.append("\n########## PLATE FABRICATION SCHEDULE (Phase D) ##########")
    out.append("  " + plate_schedule_md().replace("\n", "\n  "))
    return "\n".join(out)


# ── Report + table ───────────────────────────────────────────────────────────
def full_report():
    ROWS.clear()
    blocks = [
        f"WALKWAY STRUCTURAL VALIDATION — US IBC/OSHA (IBC Table 1607.1: {LL_PSF:.0f} psf + 300 lbf concentrated)",
        f"  concentrated 300 lbf ({P_CONC:.0f} N) at the tip governs every cantilever; SF on yield (target {SF_TARGET:.1f})",
        grate_check(),
        end_seat_check(),
        wall_bracket_check(),
        wall_bolt_check(),
        wall_bolt_grip_check(),
        floor_leg_check(),
        corner_plate_check(),
        soffit_clearance_check(),
        crank_weld_check(),
        cleat_check(),
        cross_refs(),
        # reuse the detailed IBC-frame blocks verbatim (single source):
        arm_notch_check(),
        outer_beam_frame_check(),
        service_loads(),
        schedules_report(),
    ]
    return "\n".join(blocks)


def table_md():
    """The §9 validation table (markdown). Regenerates ROWS first."""
    full_report()
    lines = ["| Element | Design demand | Capacity | SF | Basis |",
             "|---------|---------------|----------|----|-------|"]
    for elem, dem, cap, sf, note in ROWS:
        lines.append(f"| {elem} | {dem} | {cap} | {sf} | {note} |")
    return "\n".join(lines)


# All injected report blocks: key -> function returning the markdown body.
_BLOCKS = {
    "load:validation": table_md,
    "load:fasteners": fastener_table_md,
    "load:welds": weld_table_md,
    "load:datums": datums_md,
    "load:tolerances": tolerances_md,
    "load:cutlist": cut_list_md,
    "load:plates": plate_schedule_md,
}


def _block_pat(key):
    return re.compile(r"(<!-- BEGIN " + re.escape(key) + r" -->)(.*?)(<!-- END " + re.escape(key) + r" -->)", re.DOTALL)


def inject_blocks(write=True):
    if not os.path.exists(_REPORT):
        return [("load:*", "NO-REPORT")]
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


def check_blocks():
    return [f"{k_}: {st}" for k_, st in inject_blocks(write=False) if st != "ok"]


def main():
    if "--inject" in sys.argv:
        for key, st in inject_blocks(True):
            print(f"  {key}: {st}")
    elif "--check-blocks" in sys.argv:
        bad = check_blocks()
        if bad:
            print("✗ walkway load/schedule blocks out of sync (run: walkway_load.py --inject):")
            for b in bad:
                print("   " + b)
            sys.exit(1)
        print("✓ walkway load + fastener/weld blocks in sync")
    else:
        print(full_report())


if __name__ == "__main__":
    main()
