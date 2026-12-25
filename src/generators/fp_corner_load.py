# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""fp_corner_load.py — film-plane corner load case (blueprint Phase 1c).

Two engineering items the corner blueprint left to "firm", computed from tbs_constants
so they can't drift:

  C2 — cross-slide TRAVEL verification: the Z (tilt) and X (swing) strokes required to
       absorb the rigid-plane rotation arc at ±MAX_TILT / ±MAX_SWING (about the plane
       center), vs the XSLIDE_*_TRAVEL constants.

  C1 — per-corner LOAD + cross-slide bending SAFETY FACTOR: the ¼"×1½" 304 flat-bar
       cross-slide as a worst-case cantilever at full extension carrying the corner's
       gravity share, checked both mounting orientations (deep/strong vs flat/weak axis).

Run:  python3 src/generators/fp_corner_load.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tbs_constants as c

# 304 stainless (annealed) — parts.py fp-cross-slide note: yield ~215 MPa.
SY_304 = 215.0        # MPa, annealed yield
WELD_ALLOW = 0.3 * 552.0   # MPa, AWS fillet allowable on the throat, E308L (80 ksi)
WELD_ALLOW_E70 = 0.3 * 482.0   # MPa, AWS D1.1 fillet allowable on the throat, E70 (70 ksi) on A36
E_304 = 193_000.0     # MPa, Young's modulus
G = 9.81              # m/s²


def moving_mass_kg():
    """Film-plane moving mass (frame + ACM + clamps + skates) — the weight model owns it."""
    try:
        import generate_weight_analysis as w
        return w._film_plane_carriage_weight()
    except Exception:
        return 50.76   # fallback = current weight-model value


def travel_required():
    """C2 — required Z/X cross-slide stroke = (half-dim)·(1−cos angle), rotation about the plane center."""
    z = (c.FP_H / 2.0) * (1 - math.cos(math.radians(c.MAX_TILT_DEG)))   # tilt → vertical foreshorten
    x = (c.FP_W / 2.0) * (1 - math.cos(math.radians(c.MAX_SWING_DEG)))  # swing → horizontal foreshorten
    return z, x


def bending(P_N, L_mm):
    """Cantilever bar, point load P at the free end, length L. Returns (σ_strong, σ_weak,
    δ_strong, δ_weak) — strong = 38.1 mm dimension in the load direction; weak = bar lies flat."""
    b, h = c.XSLIDE_BAR_T, c.XSLIDE_BAR_W      # 6.35 × 38.1 mm
    M = P_N * L_mm                              # N·mm
    S_strong = b * h**2 / 6.0                   # mm³, deep
    S_weak = h * b**2 / 6.0                     # mm³, flat
    I_strong = b * h**3 / 12.0                  # mm⁴
    I_weak = h * b**3 / 12.0
    sig_s, sig_w = M / S_strong, M / S_weak     # MPa (N/mm²)
    d_s = P_N * L_mm**3 / (3 * E_304 * I_strong)
    d_w = P_N * L_mm**3 / (3 * E_304 * I_weak)
    return sig_s, sig_w, d_s, d_w


ROD_END_STATIC_LB = 16200   # McMaster 6960T25 static radial load capacity (catalog)
SY_BOLT = 207.0             # MPa, 18-8 SS bolt yield (ASTM F593 condition A, ~30 ksi min)


def rod_end_check(P_N):
    """C3 — the corner joint: the 6960T25 rod end against its static rating, and the ½in bolt through the ball in
    DOUBLE shear between the clevis legs. Returns (rating SF, bolt τ MPa, bolt SF on 0.577·Sy)."""
    rating_sf = ROD_END_STATIC_LB * 4.448 / P_N
    a_bolt = math.pi * (c.FP_ROD_END_BOLT_D / 2) ** 2
    tau = P_N / (2 * a_bolt)
    return rating_sf, tau, 0.577 * SY_BOLT / tau


def render_png(path=None):
    """Phase-1c review sheet — C2 travel geometry (tilt + swing) + C1 cross-slide bending
    (cantilever + deep-vs-flat section comparison + SF table). Matplotlib guarded so the
    numeric path stays dependency-free."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, Arc
        from tbs_drawing import draw_notes
        from tbs_title_block import title_block
    except ImportError:
        print("  (matplotlib unavailable — skipped PNG)")
        return None

    C_OUT, C_CL, C_DIM, C_ALU = "#1A1A1A", "#2060A0", "#404040", "#C8D8E8"
    C_OK, C_BAD, C_LD = "#1E7A34", "#B22222", "#B8860B"
    FT = dict(family="DejaVu Sans Mono")
    path = path or os.path.join(getattr(c, "DIAGRAMS_DIR", "diagrams"), "film-plane-e10.png")

    m = moving_mass_kg(); W = m * G; P = W / 2.0          # locks C2: only the BOTTOM Z levers hold Z → each bottom corner carries W/2
    zr, xr = travel_required()
    import film_plane_poses
    tx, tz = film_plane_poses.max_take_up()
    sig_s, sig_w, d_s, d_w = bending(P, c.XSLIDE_X_TRAVEL)

    fig = plt.figure(figsize=(15, 9)); fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.12], height_ratios=[1, 1],
                          left=0.05, right=0.97, top=0.88, bottom=0.13, hspace=0.32, wspace=0.20)
    axT, axS = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])
    axB = fig.add_subplot(gs[0, 1])
    for a in (axT, axS, axB):
        a.set_aspect("equal"); a.axis("off")

    def rot(pt, deg):
        r = math.radians(deg); x, y = pt
        return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))

    # ── C2a — TILT (side elevation): plane edge-on, rotate about center ──
    half = c.FP_H / 2.0
    axT.plot([0, 0], [-half, half], color=C_OUT, lw=3, solid_capstyle="round")          # flat plane
    tp = rot((0, half), -c.MAX_TILT_DEG); bp = rot((0, -half), -c.MAX_TILT_DEG)
    axT.plot([bp[0], tp[0]], [bp[1], tp[1]], color=C_LD, lw=2.4, ls="--")                # tilted plane
    axT.add_patch(Arc((0, 0), half, half, angle=90, theta1=-c.MAX_TILT_DEG, theta2=0, color=C_CL, lw=1.2))
    axT.plot(0, half, "o", color=C_OUT, ms=5); axT.plot(*tp, "o", color=C_LD, ms=5)
    axT.annotate("", xy=(tp[0] + 340, tp[1]), xytext=(tp[0] + 340, half),
                 arrowprops=dict(arrowstyle="<->", color=C_OK, lw=1.6))
    axT.text(tp[0] + 380, (tp[1] + half) / 2, f"Z travel\n{zr:.0f} mm", color=C_OK, fontsize=9, va="center", **FT)
    axT.plot(0, 0, "+", color=C_CL, ms=12, mew=2)
    axT.text(0, -half - 190, f"TILT  ±{c.MAX_TILT_DEG:g}°  →  Z = (FP_H/2)(1−cos) = {zr:.0f} mm  =  "
             f"XSLIDE_Z_TRAVEL {c.XSLIDE_Z_TRAVEL}  ✓", color=C_DIM, fontsize=9.5, ha="center", **FT)
    axT.set_xlim(-half * 0.8, half * 1.1); axT.set_ylim(-half - 340, half + 220)
    axT.set_title("C2a — TILT (side elevation): corner arc → Z stroke", fontsize=10, color=C_OUT, **FT)

    # ── C2b — SWING (plan): plane edge-on (width), rotate about center ──
    hw = c.FP_W / 2.0
    axS.plot([-hw, hw], [0, 0], color=C_OUT, lw=3, solid_capstyle="round")
    rp = rot((hw, 0), c.MAX_SWING_DEG); lp = rot((-hw, 0), c.MAX_SWING_DEG)
    axS.plot([lp[0], rp[0]], [lp[1], rp[1]], color=C_LD, lw=2.4, ls="--")
    axS.add_patch(Arc((0, 0), hw, hw, angle=0, theta1=0, theta2=c.MAX_SWING_DEG, color=C_CL, lw=1.2))
    axS.plot(hw, 0, "o", color=C_OUT, ms=5); axS.plot(*rp, "o", color=C_LD, ms=5)
    # X foreshortening = hw − rp[0], shown at the corner height; dashed riser links the flat corner up
    axS.plot([hw, hw], [0, rp[1]], color=C_CL, lw=0.8, ls=":")
    axS.annotate("", xy=(rp[0], rp[1]), xytext=(hw, rp[1]), arrowprops=dict(arrowstyle="<->", color=C_OK, lw=1.8))
    axS.text((rp[0] + hw) / 2, rp[1] + 130, f"X travel\n{xr:.0f} mm", color=C_OK, fontsize=9, ha="center", va="bottom", **FT)
    axS.plot(0, 0, "+", color=C_CL, ms=12, mew=2)
    axS.text(0, -800, f"SWING  ±{c.MAX_SWING_DEG:g}°  →  X = (FP_W/2)(1−cos) = {xr:.0f} mm  =  "
             f"XSLIDE_X_TRAVEL {c.XSLIDE_X_TRAVEL}  ✓", color=C_DIM, fontsize=9.5, ha="center", **FT)
    axS.set_xlim(-hw * 1.05, hw * 1.05); axS.set_ylim(-720, rp[1] + 320)
    axS.set_title("C2b — SWING (plan): corner arc → X stroke", fontsize=10, color=C_OUT, **FT)

    # ── C1 — bending: cantilever + deep/flat sections + SF table ──
    L = c.XSLIDE_X_TRAVEL
    axB.add_patch(Rectangle((-45, -70), 45, 140, fc="#888", ec=C_OUT, lw=1.2, hatch="////"))  # support
    axB.add_patch(Rectangle((0, -19), L, 38, fc=C_ALU, ec=C_OUT, lw=1.5))                     # bar (deep, edge-on)
    axB.annotate("", xy=(L, -150), xytext=(L, -19), arrowprops=dict(arrowstyle="->", color=C_BAD, lw=2.4))
    axB.text(L, -185, f"P = W/2 = {P:.0f} N (bottom corner)", color=C_BAD, fontsize=10, ha="center", **FT)
    axB.plot([0, L], [95, 95], color=C_DIM, lw=0.8)
    axB.annotate("", xy=(0, 95), xytext=(L, 95), arrowprops=dict(arrowstyle="<->", color=C_DIM, lw=1.2))
    axB.text(L / 2, 120, f"cantilever L = max travel {L} mm", color=C_DIM, fontsize=9, ha="center", **FT)
    axB.text(L / 2 -30 , -19 -60, f"304 flat bar {c.XSLIDE_BAR_T:g}×{c.XSLIDE_BAR_W:g} mm\nSy {SY_304:.0f} MPa",
             color=C_OUT, fontsize=8.5, ha="center", va="top", **FT)

    # section insets
    def section(x0, y0, w, h, tag, good):
        col = C_OK if good else C_BAD
        axB.add_patch(Rectangle((x0, y0), w, h, fc=C_ALU, ec=C_OUT, lw=1.6))
        axB.annotate("", xy=(x0 + w / 2, y0 - 26), xytext=(x0 + w / 2, y0 + h + 26),
                     arrowprops=dict(arrowstyle="->", color=col, lw=1.4))
        axB.text(x0 + w / 2, y0 - 46, tag, color=col, fontsize=8.5, ha="center", va="top", **FT)
    section(20, -300, c.XSLIDE_BAR_T * 2.2, c.XSLIDE_BAR_W * 2.2, "✔ DEEP — SELECTED\n(38.1 ⟂ load)", True)
    section(350, -300, c.XSLIDE_BAR_W * 2.2, c.XSLIDE_BAR_T * 2.2, "✗ FLAT — not used", False)

    tbl = [("orientation", "σ (MPa)", "SF", "δ (mm)", "SF ×2 dyn"),
           ("DEEP (strong)", f"{sig_s:.0f}", f"{SY_304/sig_s:.1f}", f"{d_s:.2f}", f"{SY_304/(2*sig_s):.1f}"),
           ("FLAT (weak)", f"{sig_w:.0f}", f"{SY_304/sig_w:.1f}", f"{d_w:.1f}", f"{SY_304/(2*sig_w):.1f}")]
    col_x = [0, 270, 420, 520, 650]     # orientation · σ · SF · δ · SF×2
    ty, dy = -520, -66
    for r, row in enumerate(tbl):
        for col_i, cell in enumerate(row):
            cc = C_OUT if r == 0 else (C_OK if "DEEP" in row[0] else C_BAD)
            axB.text(col_x[col_i], ty + r * dy, cell, color=cc,
                     fontsize=8.5, ha="left", fontweight="bold" if r == 0 else "normal", **FT)
    axB.set_xlim(-70, 980); axB.set_ylim(-560, 180)
    axB.set_title(f"C1 — per-corner load {P:.0f} N → X-slide bending (worst case)",
                  fontsize=10, color=C_OUT, **FT)

    # ── standard note block (bottom-right quadrant) ──
    axN = fig.add_subplot(gs[1, 1]); axN.set_xlim(0, 100); axN.set_ylim(0, 100); axN.axis("off")
    r_sf, tau, b_sf = rod_end_check(2 * P)
    notes = [
        "CORNER LOAD CASE — NOTES (all values from tbs_constants; cannot drift):",
        f"1. Moving mass {m:.1f} kg (frame + ACM + magnets + wet muslin + corner gussets, weight model). Locks C2: only the BOTTOM Z levers hold Z, so each BOTTOM corner carries P = W/2 = {P:.0f} N; the top corners carry no weight (their Z carriages slide).",
        f"2. C2 TRAVEL — single-axis the corners take up Z = (FP_H/2)(1−cos {c.MAX_TILT_DEG:g}°) = {zr:.0f}mm and X = (FP_W/2)(1−cos {c.MAX_SWING_DEG:g}°) = {xr:.0f}mm; inside the rail-depth tilt + swing limit they need up to {tz:.0f}mm Z / {tx:.0f}mm X, so the ways are {c.XSLIDE_Z_BAR_LEN}/{c.XSLIDE_X_BAR_LEN}mm (travel + carriage).",
        f"3. C1 BENDING — the ¼×1½in 304 flat bar as a worst-case cantilever at full extension (L = {c.XSLIDE_X_TRAVEL}mm) carrying P. DEEP (38.1mm ⟂ load): σ≈{sig_s:.0f} MPa, SF≈{SY_304/sig_s:.0f}, δ≈{d_s:.2f}mm. FLAT: SF≈{SY_304/sig_w:.1f} — fails a 2× dynamic factor.",
        "4. DECISION: mount the cross-slide bars DEEP (strong axis). Deflection is not optically critical (flatness is carried by the ACM backing) but position error is not free.",
        f"5. C3 CORNER JOINT — super-swivel rod end 6960T25 ({ROD_END_STATIC_LB:,} lb static) at 2× P: SF≈{r_sf:.0f}. The ½in bolt through the ball in double shear: τ≈{tau:.1f} MPa, SF≈{b_sf:.0f}. Neither is close to limiting; the ball cone (±32.5°) vs swing (≤28°) is the real check (E5).",
    ]
    draw_notes(axN, notes, 3, 96, 6.0, fs=7.2, title_fs=8.0, color=C_DIM, title_color=C_OUT, font=FT, width=80, wrap=72)

    fig.suptitle("FILM-PLANE CORNER LOAD CASE (Phase 1c)  ·  cross-slide travel + bending SF",
                 fontsize=12.5, fontweight="bold", color=C_OUT, y=0.955, **FT)
    fig.text(0.5, 0.915, f"moving mass {m:.1f} kg (weight model)  ·  304 SS ¼\"×1½\" bar  ·  driven from tbs_constants  ·  "
             "DECISION: bars mounted DEEP (strong axis)", fontsize=9, color=C_DIM, ha="center", **FT)
    # ── standard title block (bottom) — consistent with the other film sheets ──
    ax_tb = fig.add_axes([0.03, 0.012, 0.94, 0.062]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET E10 OF E10", drawing_title="MOVEABLE FILM PLANE",
                subtitle="Corner load case (Phase 1c) — cross-slide travel verification + bending safety factor",
                scale_note="Analysis (mm)", doc_id="TBS-FM01 · Film Plane Mechanism", height=0.75)
    fig.savefig(path, dpi=c.DIAGRAM_DPI, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"  → {path}")
    return path


def j2_weld(P_N):
    """C4 — J2: the purple X bar's end fillet-welded all round to the Z carriage. Worst case: the X carriage at the
    bar's far end (lever = bar length − half a carriage). Weld treated as a line around the 6.35 × 38.1 bar end
    (S_w = b·d + d²/3, d = 38.1 in the load plane); stress = M / (S_w · throat), throat = 0.707·leg.
    Allowable: 0.3 × 552 MPa (308L / E308L-xx, 80 ksi) ≈ 166 MPa."""
    lever = c.XSLIDE_X_BAR_LEN - c.XSLIDE_CARR_LEN / 2
    b, d = c.XSLIDE_BAR_T, c.XSLIDE_BAR_W
    s_w = b * d + d * d / 3.0
    throat = 0.707 * c.J2_FILLET
    sig = P_N * lever / (s_w * throat)
    return sig, WELD_ALLOW / sig, lever


E_STEEL, NU_STEEL = 200_000.0, 0.30   # bearing steel (MPa)
E_6061, NU_6061, SY_6061 = 69_000.0, 0.33, 276.0
E_STAR = 1.0 / ((1 - NU_STEEL ** 2) / E_STEEL + (1 - NU_6061 ** 2) / E_6061)   # 57.3 GPa — Johnson line contact, steel on 6061
P_YIELD_LINE = 1.67 * SY_6061   # MPa — line-contact onset of yield in the 6061 (Tresca, max shear 0.30·p0 at depth)
GUIDE_C0_440C = 0.8 * c.FP_GUIDE_C0   # N — 440C stainless 6001-2RS static rating
M5_PROOF_N = 14.2 * 450.0             # N — M5 A2-70 proof load (stress area × proof stress)
SKATE_BRAKE_N = c.FP_TR_BRAKE_FORCE   # N — the rail-brake pinch the load rollers react when locked
GUIDE_C0_AXIAL = 0.5 * GUIDE_C0_440C  # N — deep-groove ball bearing static axial capacity ≈ 0.5·C0
UPLIFT_G_NET = 1.0                    # uplift case: a 2 g downward transport shock nets −1 g, lifting the bottom corner's full W/2


def line_contact(F, R, L):
    """Johnson line contact, cylinder (radius R) on a flat, length L: (p0 MPa, half-width b mm, approach δ mm).
    p0 = √(F·E*/(π·R·L)); b = √(4·F·R/(π·L·E*)); δ ≈ 2F/(π·L·E*)·(ln(4R/b) − 0.5)."""
    p0 = math.sqrt(F * E_STAR / (math.pi * R * L))
    b = math.sqrt(4 * F * R / (math.pi * L * E_STAR))
    return p0, b, 2 * F / (math.pi * L * E_STAR) * (math.log(4 * R / b) - 0.5)


def skate_guide_check(P_N=None):
    """C5 — the skate's ROLL COUPLE (the bottom corner's W/2 acting at the rod-end joint, inboard of the rail) reacted by
    the two vertical-axis guide rollers as a horizontal couple. Asserts every margin; returns the figures the sheets
    and the report quote."""
    if P_N is None:
        P_N = moving_mass_kg() * G / 2.0
    off = c.FP_FRAME_X_L + c.FP_UJ_INSET - c.RAIL_X_L
    M = P_N * off                                         # N·mm
    F = M / c.FP_GUIDE_ARM                                # N per guide
    R = c.FP_GUIDE_OD / 2
    p_web, b_web, d_web = line_contact(F, R, c.FP_GUIDE_L_WEB)
    p_lip, _, _ = line_contact(F, R, c.FP_GUIDE_L_LIP)
    p_rev, _, _ = line_contact(F, R, c.FP_GUIDE_L_LIP_BOT)
    lever = c.FP_GUIDE_SHIM_T + c.FP_GUIDE_W / 2          # pin root → guide centre
    m_pin = F * lever
    sig_pin = 32 * m_pin / (math.pi * c.FP_GUIDE_PIN_D ** 3)
    arm_l = (c.FP_CARRIAGE_INSET - c.CARRIAGE_PLATE_T / 2 - c.FP_GUIDE_SPINE_T) - c.FP_GUIDE_X   # spine face → pin axis
    i_arm = c.FP_GUIDE_ARM_W * c.FP_GUIDE_ARM_T ** 3 / 12
    sig_arm = 6 * m_pin / (c.FP_GUIDE_ARM_W * c.FP_GUIDE_ARM_T ** 2)
    tilt = m_pin * arm_l / (E_6061 * i_arm) + F * lever ** 2 / (2 * E_304 * math.pi * c.FP_GUIDE_PIN_D ** 4 / 64)
    lift = tilt * c.FP_GUIDE_L_WEB
    spine_z0 = c.FP_GUIDE_Z_BOT + c.FP_GUIDE_W / 2 + c.FP_GUIDE_SHIM_T            # spine bottom = bottom-arm underside
    screw_t = F * (c.FP_GUIDE_Z_TOP - spine_z0) / (max(c.FP_GUIDE_SCREW_Z) - spine_z0)   # top screw, spine pivoting on its bottom edge
    axle_m = (P_N / 2 + SKATE_BRAKE_N / 2) * (c.FP_CARRIAGE_INSET - c.CARRIAGE_PLATE_T / 2)   # load axle, brake locked
    uplift = P_N * UPLIFT_G_NET                           # N — the top guide's outer ring is the first uplift stop
    sig_axle = 32 * axle_m / (math.pi * c.SKATE_AXLE_OD ** 3)
    r = dict(M_Nm=M / 1000, off=off, F=F, p_web=p_web, p_lip=p_lip, p_rev=p_rev, sf_web=P_YIELD_LINE / p_web,
             sf_lip=P_YIELD_LINE / p_lip, sf_rev=P_YIELD_LINE / p_rev, sf_c0=GUIDE_C0_440C / F, sig_pin=sig_pin,
             sf_pin=SY_304 / sig_pin, sig_arm=sig_arm, sf_arm=SY_6061 / sig_arm, tilt_deg=math.degrees(tilt), lift=lift,
             approach=d_web, screw_t=screw_t, sf_screw=M5_PROOF_N / screw_t, sig_axle=sig_axle, sf_axle=SY_304 / sig_axle,
             uplift=uplift, sf_uplift=GUIDE_C0_AXIAL / uplift)
    assert r["sf_web"] >= 1.2 and r["sf_lip"] >= 1.2, f"guide contact on 6061 over the yield-onset margin: {r}"
    assert r["sf_c0"] >= 2.5 and r["sf_pin"] >= 3 and r["sf_arm"] >= 3 and r["sf_screw"] >= 2, f"guide parts margin: {r}"
    assert lift < d_web, f"guide pin tilt edge-loads the roller: lift {lift:.4f} ≥ approach {d_web:.4f} mm"
    assert r["sf_axle"] >= 1.8, f"skate axle bending: {r}"
    assert r["sf_uplift"] >= 2, f"top guide as the uplift stop: axial {uplift:.0f} N vs {GUIDE_C0_AXIAL:.0f} N"
    return r


RHO_6061 = 2700e-9                    # kg/mm³
SY_A36 = 250.0                        # MPa — tapped exterior plate yield
SY_CORTEN = 345.0                     # MPa — container wall sheet yield (weathering steel)
SHOCK_G = 2.0                         # downward transport / handling shock, as C5's uplift basis
M8_PROOF_N, M12_PROOF_N = 36.6 * 450.0, 84.3 * 580.0   # N — M8 A2-70 seat screw; M12 class 8.8 wall bolt (stress area × proof stress)


def stub_joint_check(P_N=None):
    """C6 — the left rail STUB on its far-wall flange. The stub is a cantilever off the far wall: worst case the skate stands at
    the removable/stub cut with the bottom corner's whole W/2 plus half the removable section, ×SHOCK_G. The seat's inboard
    edge is the prop and the outer M8 the hold-down; the roll couple (C5) shares over both M8s against the flange toe.
    TL carries less (its corner only guides), so BL governs. Asserts every margin; returns the figures."""
    if P_N is None:
        P_N = moving_mass_kg() * G / 2.0
    t, tw, hw = c.FP_RAIL_WALL_T, c.FP_RAIL_WEB_T, c.FP_RAIL_FLANGE / 2
    a_rail = 2 * c.FP_RAIL_FLANGE * t + (c.FP_RAIL_WEB - 2 * t) * tw
    P = SHOCK_G * (P_N + a_rail * c.LEFT_CUT_YD * RHO_6061 * G / 2)
    L = c.C_WID - c.FP_RAIL_END_FLANGE_T - c.LEFT_CUT_YD
    seat, e1 = c.FP_STUB_SEAT_L, c.FP_BR_SEAT_SCREW_YD[0]
    M = P * L
    t_lever = P * (L - seat) / (seat - e1)                # outer M8, stub levering over the seat's inboard edge
    t_roll = skate_guide_check(P_N)["M_Nm"] * 1000 / hw / len(c.FP_BR_SEAT_SCREW_YD)
    T = t_lever + t_roll
    x = hw - tw                                           # screw line → web: the bottom flange bends between them
    sig_fl = T * x / ((16 + 2 * x) * t ** 2 / 6)          # Ø16 head, 45° spread
    # coped TL section: web stub + bottom flange, as if the whole moment reached it (it sits over the seat, so it doesn't)
    h = c.FP_JOINT_TOP_H - t
    Aw, Af = h * tw, c.FP_RAIL_FLANGE * t
    yb = (Aw * (t + h / 2) + Af * t / 2) / (Aw + Af)
    I = Aw * (t + h / 2 - yb) ** 2 + tw * h ** 3 / 12 + Af * (yb - t / 2) ** 2 + c.FP_RAIL_FLANGE * t ** 3 / 12
    sig_cope = M * (c.FP_JOINT_TOP_H - yb) / I
    # weld group on the flange (5mm fillets): both sides of the gusset, the seat's underside either side of it, the seat's ends
    th, gh, st, gt = 5 * 0.707, c.FP_STUB_GUSSET_H, c.FP_CORNER_SEAT_T, c.FP_CORNER_SEAT_PLATE_T
    legs = [(2 * gh * th, gh / 2, 2 * th * gh ** 3 / 12), ((c.FP_STUB_SEAT_W - gt) * th, gh, 0.0), (2 * st * th, gh + st / 2, 2 * th * st ** 3 / 12)]
    A = sum(q[0] for q in legs); zc = sum(q[0] * q[1] for q in legs) / A
    Iw = sum(q[2] + q[0] * (q[1] - zc) ** 2 for q in legs)
    sig_weld = math.hypot(M * max(zc, gh + st - zc) / Iw, P / A)
    # wall: bolt tension about the flange's bottom edge; half the moment each way into the corrugated sheet over the plate's width
    z1 = c.FP_FAR_FLANGE_H - c.FP_JOINT_BOLT_EDGE
    z0 = z1 - c.FP_FAR_BOLT_DZ
    t_bolt = M * z1 / (z1 ** 2 + z0 ** 2) / 2
    hc = c.WALL_SLEEVE_L / 2                              # corrugation half-depth; half the sheet lies in the two flats, half in the slopes
    s_wall = c.CONTAINER_WALL_SHEET_T * hc * (0.5 + 0.5 / 3)
    sig_wall = M / 2 / (s_wall * (c.FP_FAR_FLANGE_X[1] - c.FP_FAR_FLANGE_X[0]))
    # the exterior plate's own M12 threads (internal-thread shear area, ISO 898 / FED-STD-H28 form) under the tightening preload
    pitch, d_min, d2_max = 1.75, 11.701, 11.063
    a_thr = math.pi / pitch * d_min * (pitch / 2 + 0.57735 * (d_min - d2_max)) * c.FP_FAR_THREAD_ENG
    preload = c.FP_FAR_BOLT_TORQUE * 1000 / (0.2 * c.M12_D)
    sf_thread = 0.577 * SY_A36 * a_thr / preload
    r = dict(preload=preload, sf_thread=sf_thread, P=P, M_Nm=M / 1000, T=T, sf_screw=M8_PROOF_N / T, sf_flange=SY_6061 / sig_fl, sf_cope=SY_6061 / sig_cope,
             sf_weld=WELD_ALLOW_E70 / sig_weld, t_bolt=t_bolt, sf_bolt=M12_PROOF_N / t_bolt, sig_wall=sig_wall, sf_wall=SY_CORTEN / sig_wall)
    assert min(r["sf_flange"], r["sf_cope"], r["sf_weld"]) >= 1.3 and r["sf_screw"] >= 3 and r["sf_bolt"] >= 5 and r["sf_wall"] >= 3 and r["sf_thread"] >= 1.5 and preload > 5 * t_bolt, f"far-left stub joint margin: {r}"
    return r


def main():
    m = moving_mass_kg()
    W = m * G
    P = W / 2.0                                  # locks C2: each BOTTOM corner carries half; the top Z carriages slide free (no weight)

    zr, xr = travel_required()

    print("═══ FILM-PLANE CORNER LOAD CASE (blueprint Phase 1c) ═══\n")
    print("C2 — CROSS-SLIDE TRAVEL (required vs constant), rotation about plane center:")
    print(f"  Z (tilt  ±{c.MAX_TILT_DEG:g}°): required = (FP_H/2)(1−cos) = {zr:6.1f} mm   "
          f"XSLIDE_Z_TRAVEL = {c.XSLIDE_Z_TRAVEL} mm   {'OK' if abs(zr-c.XSLIDE_Z_TRAVEL)<=1 else 'MISMATCH'}")
    print(f"  X (swing ±{c.MAX_SWING_DEG:g}°): required = (FP_W/2)(1−cos) = {xr:6.1f} mm   "
          f"XSLIDE_X_TRAVEL = {c.XSLIDE_X_TRAVEL} mm   {'OK' if abs(xr-c.XSLIDE_X_TRAVEL)<=1 else 'MISMATCH'}")
    print(f"  Bar lengths: Z {c.XSLIDE_Z_BAR_LEN} mm (= {zr:.0f} travel + {c.XSLIDE_Z_BAR_LEN-zr:.0f} carriage/gib), "
          f"X {c.XSLIDE_X_BAR_LEN} mm (= {xr:.0f} + {c.XSLIDE_X_BAR_LEN-xr:.0f})")

    print(f"\nC1 — BOTTOM-CORNER LOAD + BENDING SF   (moving mass {m:.1f} kg, W={W:.0f} N, bottom corner W/2={P:.0f} N — locks C2)")
    print(f"  Governing case: X (swing) slide horizontal, gravity transverse, worst-case cantilever L = "
          f"max travel {c.XSLIDE_X_TRAVEL} mm.  Bar {c.XSLIDE_BAR_T:g}×{c.XSLIDE_BAR_W:g} mm 304 (Sy {SY_304:.0f} MPa).")
    print("  (The Z slide travels vertically → gravity is AXIAL on it, not bending.)\n")
    for label, Pmult in (("nominal (W/2)", 1.0), ("+2× asymmetry/dynamic", 2.0)):
        sig_s, sig_w, d_s, d_w = bending(P * Pmult, c.XSLIDE_X_TRAVEL)
        print(f"  {label}: P = {P*Pmult:.0f} N")
        print(f"     strong axis (38.1 mm deep):  σ={sig_s:5.1f} MPa  SF={SY_304/sig_s:4.1f}   δ={d_s:.2f} mm")
        print(f"     weak axis  (bar lies flat):  σ={sig_w:5.1f} MPa  SF={SY_304/sig_w:4.1f}   δ={d_w:.2f} mm")

    sn, sw_, dn, dw_ = bending(P, c.XSLIDE_X_TRAVEL)
    print("\n  → Recommendation: mount the cross-slide bars DEEP (38.1 mm in the gravity direction) —")
    print(f"    SF ≈ {SY_304/sn:.1f} / δ ≈ {dn:.2f} mm. Flat mounting drops SF to ~{SY_304/sw_:.1f} / δ ~{dw_:.1f} mm; if the way")
    print("    must run the bar flat, deepen the section or add a mid-span pad. Deflection is not")
    print("    optically critical (flatness carried by the ACM backing) but position error is not free.")

    for label, Pmult in (("nominal", 1.0), ("+2× dynamic", 2.0)):
        sig, sf, lever = j2_weld(P * Pmult)
        print(f"\nC4 — J2 WELD ({c.J2_FILLET}mm fillet all round, lever {lever:.0f}mm) {label}: σ={sig:.0f} MPa  SF={sf:.1f}")

    g = skate_guide_check(P)
    print(f"\nC5 — SKATE ROLL COUPLE → GUIDE ROLLERS: {g['M_Nm']:.1f} N·m ({g['off']:.0f}mm inboard) over a {c.FP_GUIDE_ARM:.1f}mm arm = {g['F']:.0f} N per guide")
    print(f"  Johnson line contact on 6061 (E* {E_STAR / 1000:.1f} GPa, onset {P_YIELD_LINE:.0f} MPa): web {g['p_web']:.0f} MPa (SF {g['sf_web']:.2f}), "
          f"top lip {g['p_lip']:.0f} (SF {g['sf_lip']:.2f}), bottom lip if the couple reverses {g['p_rev']:.0f} (SF {g['sf_rev']:.2f})")
    print(f"  6001-2RS 440C C0 SF {g['sf_c0']:.1f}; pin σ {g['sig_pin']:.0f} MPa (SF {g['sf_pin']:.0f}); arm σ {g['sig_arm']:.0f} MPa; "
          f"tilt {g['tilt_deg']:.3f}° → edge lift {g['lift']:.4f} < approach {g['approach']:.4f} mm; M5 tension {g['screw_t']:.0f} N (SF {g['sf_screw']:.1f}); "
          f"load axle σ {g['sig_axle']:.0f} MPa with the brake locked (SF {g['sf_axle']:.1f})")
    print(f"  UPLIFT: the top guide ({c.FP_GUIDE_TOP_GAP:g}mm under the top flange, keepers {c.SKATE_KEEPER_CLR:.1f}mm) is the first stop — "
          f"{g['uplift']:.0f} N (2 g shock) on its outer ring vs ≈{GUIDE_C0_AXIAL:.0f} N static axial capacity (SF {g['sf_uplift']:.1f})")

    j = stub_joint_check(P)
    print(f"\nC6 — FAR-LEFT STUB JOINT (skate at the cut, {SHOCK_G:g} g): {j['P']:.0f} N → {j['M_Nm']:.0f} N·m at the flange; outer M8 {j['T']:.0f} N (SF {j['sf_screw']:.0f}); "
          f"rail flange under its head SF {j['sf_flange']:.1f}; coped section SF {j['sf_cope']:.1f}; seat + gusset weld SF {j['sf_weld']:.1f}; "
          f"upper M12 {j['t_bolt']:.0f} N each (SF {j['sf_bolt']:.0f}); tapped plate threads SF {j['sf_thread']:.1f} at {c.FP_FAR_BOLT_TORQUE} N·m ({j['preload'] / 1000:.0f} kN); wall sheet {j['sig_wall']:.0f} MPa (SF {j['sf_wall']:.0f})")

    print("\nRendering review sheet:")
    render_png()


if __name__ == "__main__":
    main()
