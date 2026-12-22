# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""door_end_load.py — cargo-door-end checks (hinged-panel-report §5.2 and §7), computed from tbs_constants.

  D1 — TRANSPORT STAY: one jaw-jaw stay holding the swung panel alone, pushing or pulling: buckling, pin eccentricity,
       both eyes and their welds, the bay-beam wall, the wall anchor and the corrugated sheet.
  D2 — FIXED DOOR FRAME: the cam-latch pull into the two wall tabs, the header-plate tie bolt and the sill screws; how far
       the fixed left box moves, with the tabs and with no help from them.

Every margin is asserted. Run:  python3 src/generators/door_end_load.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tbs_constants as c
import generate_movable_panel_weight as mw

E = 200_000.0                 # MPa, steel
G_STEEL = 80_000.0            # MPa
FY_A36, FY_A500B, FY_CORTEN, FY_ROD = 250.0, 317.0, 345.0, 250.0   # MPa
FU_A36 = 400.0                # MPa, ASTM A36 minimum tensile
WELD_70 = 0.3 * 482.0         # MPa, fillet allowable on the throat (E70)
JAW_PIN_D = 15.875            # mm, 5/8in jaw pin (3001T514/714)
ROOT_34_10 = 0.6273 * 25.4    # mm, 3/4in-10 root diameter
JAW_PIN_TO_END = 13.6         # in, jaw pin → thread end (3001T514/714: half the 27.2in closed span)
BODY_L = 14.25                # in, 2996T533
JAW_EAR_R = 17.5              # mm, ear reach behind the pin and half its width (scaled from the 3001T514 drawing)
STAY_CAP_KN = 23.1            # 5,200 lb, 2996T533
RIB_W = 280.0                 # mm of side wall taken to bend with a wall anchor — less than one rib pitch (MEASURE, docs/TODO.md)


def stay_geometry():
    """Per stay (bottom, top): pin-to-pin length, arm about the pivot, angle between the stay and the panel eye's axis."""
    a = math.radians(c.SWING_LOCK_DEG)
    dx, dy = -c.LT_STAY_EYE_PIN - c.PIVOT_X, c.LT_STAY_PANEL_YD - c.PIVOT_YD
    b = (c.PIVOT_X + dx * math.cos(a) - dy * math.sin(a), c.PIVOT_YD + dx * math.sin(a) + dy * math.cos(a))
    e = (c.LT_STAY_ANCHOR_X, c.LT_STAY_PLATE_T + c.LT_STAY_EYE_PIN)
    out = []
    for zb, ze in zip(c.LT_STAY_Z, c.LT_STAY_ANCHOR_Z):
        d = (e[0] - b[0], e[1] - b[1], ze - zb)
        h = math.hypot(d[0], d[1])
        arm = abs((b[0] - c.PIVOT_X) * d[1] - (b[1] - c.PIVOT_YD) * d[0]) / h
        off = math.degrees(math.acos((-d[0] * math.cos(a) - d[1] * math.sin(a)) / h))
        out.append(dict(L=math.sqrt(h * h + d[2] ** 2), arm=arm, off=off, plan=math.degrees(math.atan2(abs(d[0]), -d[1]))))
    return out


def stay_check():
    sm = mw.summary(mw._rows())
    g = max(stay_geometry(), key=lambda q: q["L"])
    M = (sm["total"] + sm["locks"]) * mw.G * mw.ROAD_G["x"] * sm["lever_mm"]      # N·mm about the pivot, whole lever arm
    P = M / g["arm"]
    # rod: pinned ends, the 3/4-10 root all the way (the body is far stiffer)
    I = math.pi * ROOT_34_10 ** 4 / 64
    A = math.pi * ROOT_34_10 ** 2 / 4
    Pe = math.pi ** 2 * E * I / g["L"] ** 2
    ecc = g["L"] / 500 + (c.LT_STAY_EYE_HOLE - 15.9) / 2                          # bow + pin slack
    s_rod = P / A + P * ecc / (1 - P / Pe) * (ROOT_34_10 / 2) / I
    L_in = g["L"] / 25.4
    engage = (BODY_L - (L_in - 2 * JAW_PIN_TO_END)) / 2 * 25.4
    # panel eye: the stay stands g["off"] off its axis, so the pin load bends it in its own plane
    t, w, a = c.LT_STAY_EYE_T, c.LT_STAY_EYE_W, c.LT_STAY_EYE_PIN
    Pa, Pt = P * math.cos(math.radians(g["off"])), P * math.sin(math.radians(g["off"]))
    play = (23.8 - t - 2 * 6.35) / 2                                              # eye off the jaw's center line, out of plane
    s_eye = Pa / (w * t) + 6 * Pt * a / (t * w ** 2) + 6 * Pa * play / (w * t ** 2)
    th = 0.707 * c.LT_STAY_EYE_WELD_PANEL
    Aw = 2 * (w + t) * th
    Iw = 2 * w ** 3 / 12 * th + 2 * t * (w / 2) ** 2 * th
    s_weld = math.hypot(Pa / Aw + Pt * a * (w / 2) / Iw, Pt / Aw)
    # beam wall (AISC 360 Table K1.2, longitudinal plate on an HSS face, β = 0); the bending as a couple on the plate's halves
    tb, B = c.LT_FRAME_T, c.BRACE_RHS
    Rn = FY_A500B * tb ** 2 * (2 * w / B + 4)
    Rn_half = FY_A500B * tb ** 2 * (2 * (w / 2) / B + 4)
    wall = Pa / Rn + (Pt * a / (w / 2)) / Rn_half
    bay = c.HP_FRAME_NEAR_L
    xb = c.LT_STAY_PANEL_YD - (c.HP_STILE_YD0 + B)
    Zs = (B ** 4 - (B - 2 * tb) ** 4) / 12 / (B / 2)
    s_beam = P * xb * (bay - xb) / bay / Zs
    # near wall: push or pull reaches the sheet through the clamped plate pair; one rib (RIB_W, taken narrow) spans floor rail → top rail
    hc = c.WALL_SLEEVE_L / 2
    S = c.CONTAINER_WALL_SHEET_T * hc * (0.5 + 0.5 / 3) * RIB_W
    s_sheet = P * max(z * (c.TOP_RAIL_Z0 - z) for z in c.LT_STAY_ANCHOR_Z) / c.TOP_RAIL_Z0 / S
    s_plate = 6 * P * (c.LT_STAY_BOLT_OFF - w / 2) / 2 / (2 * c.LT_STAY_PLATE_HW * c.LT_STAY_PLATE_T ** 2)
    # eye as a pin-connected member, AISC 360-16 §D5 / §J7 (A36): tension rupture, shear rupture, pin bearing
    hole = c.LT_STAY_EYE_HOLE
    b_e = min(2 * t + 16, (w - hole) / 2)
    eye_rt = FU_A36 * 2 * t * b_e
    eye_rs = 0.6 * FU_A36 * 2 * t * (c.LT_STAY_EYE_TIP - hole / 2 + JAW_PIN_D / 2)
    eye_rb = 1.8 * FY_A36 * t * JAW_PIN_D
    ear = math.hypot(JAW_EAR_R, JAW_EAR_R) * math.cos(math.radians(45 - g["off"]))
    r = dict(M_kNm=M / 1e6, P=P, Pe=Pe, **g, L_in=L_in, engage=engage, sf_buckle=Pe / P, sf_rod=FY_ROD / s_rod, sf_cap=STAY_CAP_KN * 1e3 / P,
             s_eye=s_eye, sf_eye=FY_A36 / s_eye, eye_rt=eye_rt, eye_rs=eye_rs, eye_rb=eye_rb, s_weld=s_weld, sf_weld=WELD_70 / s_weld, sf_wall=1 / wall, s_beam=s_beam, s_sheet=s_sheet,
             sf_sheet=FY_CORTEN / s_sheet, s_plate=s_plate, ear_clr=a - ear)
    assert 27.2 + 1 <= L_in <= 39.2 - 1.5 and engage >= 1.5 * 19.05, f"stay length outside the jaw-jaw span: {r}"
    assert r["sf_buckle"] >= 3 and min(r["sf_rod"], r["sf_eye"], r["sf_weld"], r["sf_wall"], r["sf_sheet"]) >= 2.5, f"stay margin: {r}"
    assert min(eye_rt, eye_rs) > eye_rb and eye_rb / 2.0 >= STAY_CAP_KN * 1e3, f"stay eye no longer governed by bearing above the turnbuckle rating: {r}"
    assert r["ear_clr"] >= c.LT_STAY_EYE_WELD + 5, f"jaw ears too near the welded face: {r}"
    return r


def _solve(A, b):
    n = len(b)
    A = [row[:] + [v] for row, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p] = A[p], A[i]
        for k in range(i + 1, n):
            f = A[k][i] / A[i][i]
            for j in range(i, n + 1):
                A[k][j] -= f * A[i][j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (A[i][n] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x


def _strip(loads, springs, Is, Ib, step=25):
    """Near stile + fixed left box as one strip bending in X between the sill screws (threshold mid-depth) and the tie bolt:
    deflections (mm) at each node and peak moment (N·mm). Not composite: the bolts and spacers only tie them side by side."""
    z0, z1 = c.DOOR_FRAME_FACE / 2, c.DOOR_TIE_Z
    zs = sorted({z0, z1, *[z for z, _ in loads], *[z for z, _ in springs], *[float(z) for z in range(int(z0) + step, int(z1), step)]})
    n = len(zs)
    K = [[0.0] * (2 * n) for _ in range(2 * n)]
    for i in range(n - 1):
        L = zs[i + 1] - zs[i]
        EI = E * (Is + (Ib if zs[i] >= c.PANEL_FLOOR_GAP_SIDE else 0))
        k = [[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]]
        for a in range(4):
            for b in range(4):
                K[2 * i + a][2 * i + b] += k[a][b] * EI / L ** 3
    f = [0.0] * (2 * n)
    for z, p in loads:
        f[2 * zs.index(z)] += p
    for z, k in springs:
        K[2 * zs.index(z)][2 * zs.index(z)] += k
    K0 = [row[:] for row in K]
    for d in (0, 2 * (n - 1)):
        K[d][d] += 1e9
    u = _solve(K, f)
    R0 = sum(K0[0][j] * u[j] for j in range(2 * n))
    R1 = sum(K0[2 * (n - 1)][j] * u[j] for j in range(2 * n))
    M, peak = 0.0, 0.0
    for z in zs:                                                       # moment from the left-hand forces
        M = R0 * (z - z0) + sum((p - dict(springs).get(q, 0) * u[2 * zs.index(q)]) * (z - q) for q, p in loads if q < z)
        peak = max(peak, abs(M))
    return {z: u[2 * i] for i, z in enumerate(zs)}, peak, R0, R1


def frame_check():
    F = float(c.LATCH_PULL_N)
    t, W, H = c.LT_FRAME_T, c.DOOR_FRAME_FACE, c.DOOR_FRAME_DEPTH
    Is = (W * H ** 3 - (W - 2 * t) * (H - 2 * t) ** 3) / 12
    bw, bd, bt = c.HP_FIXED_BOX_YD1, c.HP_FAR_BOX_D, c.HP_FIXED_BOX_T
    Ib = (bw * bd ** 3 - (bw - 2 * bt) * (bd - 2 * bt) ** 3) / 12
    loads = [(float(z), F) for z in c.DOOR_TAB_ZS]
    # tab on the wall: the corrugated sheet gives like an accordion between the tab and the corner post (one fold, 150mm of sheet) — an estimate
    b_eff = c.DOOR_TAB_H + 2 * c.DOOR_TAB_BOLT_X_RANGE[0]
    k_tab = 12 * E * (b_eff * c.CONTAINER_WALL_SHEET_T ** 3 / 12) / (c.CONTAINER_CORRUGATION_DEPTH ** 2 * 150)
    u_t, m_t, r0_t, r1_t = _strip(loads, [(z, k_tab) for z, _ in loads], Is, Ib)
    u_0, m_0, r0_0, r1_0 = _strip(loads, [], Is, Ib)
    mv = lambda u: max(abs(u[z]) for z, _ in loads)
    s_box = m_0 * Ib / (Is + Ib) / (Ib / (bd / 2))
    s_stile = m_0 * Is / (Is + Ib) / (Is / (H / 2))
    # twist: the cam pulls at its reach's middle; the closed box carries it up to the tie bolt
    y_cam = c.HP_LATCH_YD - c.HP_LATCH_CAM_REACH / 2
    T = F * (y_cam - c.DOOR_TAB_T / 2)
    Am = (bw - bt) * (bd - bt)
    J = 4 * Am ** 2 * bt / (2 * (bw + bd - 2 * bt))
    twist = sum(T * (c.DOOR_TIE_Z - z) for z, _ in loads) / (G_STEEL * J)
    tau = 2 * T / (2 * Am * bt)
    tie = 2 * T / (c.DOOR_TIE_YD - c.HP_BOX_BOLT_YD)
    off = c.HEADER_PLATE_BOLT_Z - c.DOOR_TIE_Z                         # header plate bends from the tie bolt up to the header bolts
    s_header = 6 * tie * off / ((2 * off + c.LT_FRAME_WASHER_OD) * c.HEADER_PLATE_T ** 2)
    # tab: the whole latch pull, in its own plane
    s_tab_weld = F / (c.DOOR_TAB_H * 0.707 * c.DOOR_TAB_WELD)
    e = c.DOOR_TAB_BOLT_X_RANGE[1] - c.DOOR_TAB_X0
    v_bolt = F / 2
    s_bolt_bend = v_bolt * c.WALL_SLEEVE_L / 2 / (math.pi * 10.36 ** 3 / 32)  # sleeve in the hollow between tab and sheet (outer flat)
    s_bear = v_bolt / (c.M12_D * c.CONTAINER_WALL_SHEET_T)
    s_tab = F / (c.DOOR_TAB_T * (c.DOOR_TAB_H - 2 * 13.5))
    slip = 2 * 0.2 * 90e3 / (0.2 * c.M12_D)                            # 2 bolts at 90 N·m, µ 0.2
    # sill screw: threshold end reaction on the end screw alone, bearing in the assumed sill
    sill = abs(r0_0)
    s_sill = sill / (c.DOOR_SILL_SCREW_D * c.DOOR_SILL_T)
    # far side: nothing pulls on it; a 500 N lean at mid-height on the far stile + far box between the header plate and the sill
    fbw = c.C_WID - c.HP_FAR_BOX_YD0
    Ifb = (fbw * bd ** 3 - (fbw - 2 * bt) * (bd - 2 * bt) ** 3) / 12
    Lf = c.HEADER_PLATE_Z0 - c.DOOR_FRAME_FACE / 2
    far_mv = 500 * Lf ** 3 / (48 * E * (Is + Ifb))
    far_s = 500 * Lf / 4 * (bd / 2) / (Is + Ifb)
    r = dict(Is=Is, Ib=Ib, k_tab=k_tab, move=mv(u_t), move0=mv(u_0), tab_share=k_tab * mv(u_t) / F, s_box=s_box, s_stile=s_stile, T=T,
             twist_mm=twist * y_cam, tau=tau, tie=tie, s_header=s_header, s_tab_weld=s_tab_weld, s_bolt_bend=s_bolt_bend, s_bear=s_bear, s_tab=s_tab,
             slip=slip, e=e, sill=sill, s_sill=s_sill, far_mv=far_mv, far_s=far_s)
    assert max(s_box, s_stile) <= FY_A36 / 3 and s_header <= FY_A36 / 1.5 and tau <= 0.4 * FY_A36, f"door frame: {r}"
    assert s_tab_weld <= WELD_70 / 3 and s_bolt_bend <= 640 / 3 and s_bear <= FY_CORTEN / 3 and slip >= 3 * F, f"tabs: {r}"
    assert r["move0"] + r["twist_mm"] <= 8 and r["move"] <= 2, f"latch strike moves too far: {r}"
    return r


def main():
    s = stay_check()
    print(f"D1 — STAY, one alone at {mw.ROAD_G['x']:g} g, push or pull: {s['M_kNm']:.2f} kN·m / {s['arm'] / 1e3:.2f} m = {s['P'] / 1e3:.2f} kN")
    print(f"  pin to pin {s['L']:.0f} mm ({s['L_in']:.1f} in of 27.2–39.2), {s['engage']:.0f} mm of thread each end; {s['plan']:.1f}° off square to the wall, "
          f"{s['off']:.1f}° off the panel eye's axis, jaw ears {s['ear_clr']:.0f} mm off the beam")
    print(f"  Euler {s['Pe'] / 1e3:.1f} kN (SF {s['sf_buckle']:.1f}); rod with its eccentricity SF {s['sf_rod']:.0f}; 5,200 lb rating SF {s['sf_cap']:.0f}")
    print(f"  panel eye {s['s_eye']:.0f} MPa (SF {s['sf_eye']:.0f}), 3mm weld {s['s_weld']:.0f} MPa (SF {s['sf_weld']:.0f}), beam wall SF {s['sf_wall']:.0f}, beam {s['s_beam']:.0f} MPa")
    print(f"  wall anchor plate {s['s_plate']:.0f} MPa, wall sheet {s['s_sheet']:.0f} MPa (SF {s['sf_sheet']:.1f})")
    f = frame_check()
    print(f"\nD2 — FRAME, {c.LATCH_PULL_N} N per latch (assumed)")
    print(f"  strike moves {f['move']:.1f} mm with the tabs taking {f['tab_share'] * 100:.0f}% (wall {f['k_tab'] / 1e3:.1f} kN/mm), {f['move0']:.1f} mm if they took nothing; "
          f"+ {f['twist_mm']:.1f} mm of twist; box {f['s_box']:.0f} / stile {f['s_stile']:.0f} MPa")
    print(f"  tie bolt {f['tie'] / 1e3:.1f} kN, header plate {f['s_header']:.0f} MPa; tab weld {f['s_tab_weld']:.0f} MPa, M12 {f['s_bolt_bend']:.0f} MPa, sheet bearing {f['s_bear']:.0f} MPa, "
          f"friction {f['slip'] / 1e3:.0f} kN")
    print(f"  sill screw {f['sill'] / 1e3:.2f} kN, {f['s_sill']:.0f} MPa bearing; far stile + box, 500 N lean: {f['far_mv']:.1f} mm, {f['far_s']:.0f} MPa")


if __name__ == "__main__":
    main()
