# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""optics_tables.py — the subject-distance optics (Young 1972 resolution model, magnification, framing)
computed from tbs_constants and injected into the reports as `<!-- BEGIN optics:KEY -->` blocks, so a change
to the focal length, pinhole or film plane cascades through every table and figure.

  python3 src/generators/optics_tables.py            # check (exit 1 if any block is stale)
  python3 src/generators/optics_tables.py --inject   # rewrite the blocks
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbs_constants import (PH_F, PH_D, PH_FNO, FP_W, FP_H, YOUNG_R_MIN, PAPER_ISO, SCHWARZ_P,  # noqa: E402
                           C_LEN, C_HGT)

_DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs")
LAMBDA_MM = 550e-6
ARCMIN = 3438                 # a viewer resolves ~1 arcminute: a feature of D / 3,438 at distance D
INF = float("inf")
S = PH_D / 2                  # pinhole radius
ZONE_F = S * S / LAMBDA_MM    # s²/λ


def young_r(phi: float) -> float:
    """Young 1972, Fig. 7: measured two-point resolution limit in units of the pinhole radius."""
    if phi <= 0.6:
        return 1.5
    if phi <= 1.0:
        return 1.5 - (phi - 0.6) / 0.4 * (1.5 - YOUNG_R_MIN)
    return max(YOUNG_R_MIN, 0.61 * phi)


def res_limit(u: float, f: float = PH_F) -> float:
    """Image-plane resolution limit (mm) for a subject at u (mm), per subject-composition-report §3.2."""
    if u == INF:
        return S * young_r(f / ZONE_F)
    fe = u * f / (u + f)
    return (1 + f / u) * S * young_r(fe / ZONE_F)


def view_m(u: float) -> float:
    return res_limit(u) * ARCMIN / 1000


def _solve(target: float) -> float:
    lo, hi = 50.0, 1e9
    for _ in range(200):
        mid = (lo * hi) ** 0.5
        lo, hi = (mid, hi) if res_limit(mid) > target else (lo, mid)
    return hi / 1000


def u_near(view_dist_m: float):
    """Nearest subject (m) that reads sharp to a viewer at view_dist_m, or None if none does."""
    c = view_dist_m * 1000 / ARCMIN
    return None if res_limit(INF) > c else _solve(c)


def u_at(ratio: float) -> float:
    return _solve(ratio * res_limit(INF))


def ft(m: float) -> str:
    return f"{m / 0.3048:.0f} ft"


def ceil_m(x: float) -> int:
    return math.ceil(x - 1e-9)


# ── Subject Composition ─────────────────────────────────────────────────────────
def sc_res():
    rows = ["| Subject distance (u) | Resolution limit | vs ∞ | Sharp to viewers beyond |", "|---|---|---|---|"]
    for u in [500, 1000, 2000, 3000, 5000, 7000, 10000, 20000, 50000, 100000]:
        rows.append(f"| {u / 1000:g} m | **{res_limit(u):.2f}mm** | {res_limit(u) / res_limit(INF):.1f}× | {view_m(u):.1f} m |")
    rows.append(f"| ∞ | **{res_limit(INF):.2f}mm** | 1.0× | {view_m(INF):.1f} m |")
    rows += ["", f"*Resolution limit per §3.2 with R(φ) from [Young (1972)](https://doi.org/10.1119/1.1986624), Fig. 7; "
                 f"f = {PH_F:,.1f}mm, s = {S:.3f}mm, λ = 550nm.*"]
    return "\n".join(rows)


VIEWS = [2, 3, 4, 5, 8, 10, 15, 20]


def _near_cell(v):
    un = u_near(v)
    if un is None:
        return f"**never sharp to this viewer** (c < {res_limit(INF):.2f}mm)"
    if un > 100:
        return f"only very distant subjects (beyond ~{un:.0f} m)"
    return f"**{un:.1f} m ({ft(un)})**"


def sc_dof():
    rows = ["| Viewing distance | c | Nearest sharp subject |", "|---|---|---|"]
    for v in VIEWS:
        rows.append(f"| {v} m | {v * 1000 / ARCMIN:.2f}mm | {_near_cell(v)} |")
    return "\n".join(rows)


def sc_dof_read():
    return (f"from 5 m a viewer resolves {5000 / ARCMIN:.2f}mm, so subjects from ~{u_near(5):.1f} m out read as sharp "
            f"as infinity")


def sc_thumb():
    u3, u10 = 3 * PH_F, 10 * PH_F
    return "\n".join([
        f"- **3 × f = {u3 / 1000:.1f} m:** resolution limit {res_limit(u3):.2f}mm — "
        f"{res_limit(u3) / res_limit(INF):.1f}× its best; softness shows",
        f"- **10 × f = {u10 / 1000:.1f} m:** {res_limit(u10):.2f}mm — within "
        f"{(res_limit(u10) / res_limit(INF) - 1) * 100:.0f}% of its best"])


def zone_edges():
    return round(u_at(4)), round(u_at(2)), round(u_at(1.1))


def sc_zones():
    z1, z2, z3 = zone_edges()
    return "\n".join([
        "| Zone | Subject distance | Resolution limit vs ∞ | Sharpness |",
        "|------|------------------|-----------------------|-----------|",
        f"| 1 | 0–{z1} m | over 4× | Severe blur; impressionistic |",
        f"| 2 | {z1}–{z2} m | 2–4× | Noticeably soft; painterly |",
        f"| 3 | {z2}–{z3} m | 1.1–2× | Slightly soft; detail present |",
        f"| 4 | {z3} m–∞ | within 10% | **Effectively sharp** |",
        "",
        f"> **For this project:** a subject beyond ~{z3} m renders effectively sharp. For a fixed outdoor camera —",
        "> landscape and architecture — buildings, horizons and skylines all fall in Zone 4, so \"infinite depth of",
        "> field\" holds for most real use."])


def sc_mag():
    rows = ["| Subject distance (u) | Magnification (M) | Image vs subject |", "|---|---|---|"]
    for u in [500, 1000]:
        m = PH_F / u
        rows.append(f"| {u / 1000:g} m | {m:.2f}× | {m:.2f}× larger |")
    rows.append(f"| **{PH_F / 1000:.2f} m (= f)** | 1× | **1:1 — life-size** |")
    for u in [3000, 5000, 10000, 20000, 50000, 100000]:
        m = PH_F / u
        rows.append(f"| {u / 1000:g} m | {m:.3g}× | {m * 100:.2g}% of subject size |")
    return "\n".join(rows)


def sc_scene():
    rows = ["| Subject distance | Scene width in frame | Scene height in frame |", "|---|---|---|"]
    for u in [2, 5, 10, 20, 50, 100]:
        w, h = FP_W * u / PH_F, FP_H * u / PH_F
        rows.append(f"| {u} m | {w:.1f} m ({ft(w)}) | {h:.1f} m ({ft(h)}) |")
    b = 15000 * PH_F / 50000
    p = 1800 * PH_F / 5000
    rows += ["",
             f"**Example — a 15 m building at 50 m:** image height = 15,000 × ({PH_F:,.1f} / 50,000) = **{b:,.0f}mm**,",
             f"{b / FP_H:.0%} of the image height.",
             "",
             f"**Example — a 1.8 m person at 5 m:** image height = 1,800 × ({PH_F:,.1f} / 5,000) = **{p:,.0f}mm**,",
             f"{p / FP_H:.0%} of the image height."]
    return "\n".join(rows)


def _ftin(mm: float) -> str:
    inches = mm / 25.4
    return f"{int(inches // 12)} ft {round(inches % 12)} in"


def sc_one_to_one():
    return f"about **{_ftin(PH_F)}**"


def sc_physical():
    return f"M ≈ {PH_F / 50:.0f}×"


def sc_recog():
    return "\n".join([
        f"- **2 m:** resolution limit {res_limit(2000):.1f}mm, M = {PH_F / 2000:.2f}×. A soft but recognizable image of a person or object.",
        f"- **1 m:** {res_limit(1000):.1f}mm, M = {PH_F / 1000:.2f}×. Heavily soft; impressionistic but recognizable."])


def sc_sharp():
    rows = ["| Viewing distance | Max acceptable c | Minimum subject distance |", "|---|---|---|"]
    for v, what in [(3, "close inspection"), (5, "gallery"), (8, "large gallery"), (10, "outdoor display"),
                    (15, "across a plaza")]:
        un = u_near(v)
        cell = "only very distant subjects" if (un is None or un > 100) else f"**{un:.1f} m ({ft(un)})**"
        rows.append(f"| {v} m ({what}) | {v * 1000 / ARCMIN:.2f}mm | {cell} |")
    return "\n".join(rows)


FIT = [("Person", 1.8), ("Truck or bus", 4.5), ("Building", 10)]


def fit_m(h_m: float) -> float:
    return h_m * PH_F / FP_H


def sc_fit():
    rows = ["| Subject | Height | Minimum distance to fit |", "|---|---|---|"]
    for name, h in FIT:
        rows.append(f"| {name} | {h:g} m | **{fit_m(h):.2f} m ({fit_m(h) / 0.3048:.1f} ft)** |")
    return "\n".join(rows)


def op_min_m() -> int:
    return ceil_m(u_near(5))


def sc_summary():
    u8, u5, z3 = u_near(8), u_near(5), zone_edges()[2]
    return "\n".join([
        "| Criterion | Minimum distance | Notes |",
        "|-----------|------------------|-------|",
        "| Physical | ~50mm (2 in) | Subject against the exterior wall |",
        "| Recognizable image | **~1 m (3.3 ft)** | Heavily soft but identifiable |",
        f"| Person fits in frame (1.8 m) | **{fit_m(1.8):.1f} m ({fit_m(1.8) / 0.3048:.1f} ft)** | Image ≤ active height |",
        f"| Sharp to a viewer at 8 m | **{u8:.1f} m ({ft(u8)})** | Resolution limit ≤ {8000 / ARCMIN:.2f}mm |",
        f"| Sharp to a viewer at 5 m | **{u5:.1f} m ({ft(u5)})** | Resolution limit ≤ {5000 / ARCMIN:.2f}mm |",
        f"| Sharp by any standard | **~{z3} m ({ft(z3)})** | Within 10% of the best |",
        "",
        "**Operating minimum:** for a primary subject meant to read sharp from a normal 5 m gallery viewing distance,",
        f"place it **at least {op_min_m()} m from the pinhole wall** (~{ceil_m(u8)} m if the print is seen from 8 m or more).",
        "Nearer subjects are a deliberate soft foreground."])


def sc_visual():
    u8, u5, z3 = u_near(8), u_near(5), zone_edges()[2]
    lines = [
        "```",
        f"TBS-001 — SHARPNESS BY SUBJECT DISTANCE (f = {PH_F:,.1f}mm, d = {PH_D}mm; resolution limit per §3.2)",
        "",
        "Distance from pinhole:",
        "│",
        "0 m ──── PHYSICAL MINIMUM (subject at the wall)",
        "│",
        f"1 m ──── Recognizable image              resolution limit {res_limit(1000):.1f}mm",
        "│",
        f"{fit_m(1.8):.1f} m ── Person (1.8 m) fits the frame   {res_limit(fit_m(1.8) * 1000):.1f}mm",
        "│",
        f"{PH_F / 1000:.2f} m ─ 1:1 MAGNIFICATION (life-size)  {res_limit(PH_F):.1f}mm",
        "│",
        f"{u8:.1f} m ── Sharp to a viewer at 8 m       {8000 / ARCMIN:.2f}mm",
        "│",
        f"{u5:.1f} m ── Sharp to a viewer at 5 m       {5000 / ARCMIN:.2f}mm",
        "│",
        f"{z3} m ─── EFFECTIVELY SHARP (within 10%)  {res_limit(z3 * 1000):.2f}mm",
        "│",
        f"∞ ────── Best                            {res_limit(INF):.2f}mm — sharp to viewers beyond {view_m(INF):.1f} m",
        "```"]
    return "\n".join(lines)


def manual_op_min():
    return f"{op_min_m()}m"


# ── Lens vs Pinhole Exposure (portrait at 3.4 m, lens at f/16) ─────────────────────
LVP_U = 3400.0                      # portrait subject distance (mm)
LVP_N = 16                          # lens aperture
CYAN_FIELD_MIN = (30, 45)           # cyanotype field baseline in full sun (Pinhole Optics §7.4)
N_PIN = PH_F / PH_D                 # pinhole f-number, unrounded
M_LVP = PH_F / LVP_U                # magnification at the portrait distance
F_L = 1 / (1 / PH_F + 1 / LVP_U)    # lens focal length that focuses 3.4 m onto the film


def n_work(n):
    return n * (1 + M_LVP)


def paper_calc_s(n):
    return (n / 16) ** 2 / 100 * 100 / PAPER_ISO


def paper_corr_s(n):
    t = paper_calc_s(n)
    return t ** (1 / SCHWARZ_P) if t > 1 else t


def ratio(n):
    return (N_PIN / n_work(n)) ** 2


def _secs(t):
    if t < 1:
        return f"{t * 1000:.0f} ms" if t < 0.1 else f"{t:.2f} sec"
    return f"{t:.1f} sec" if t < 60 else f"{t / 60:.1f} min"


def lvp_result():
    r = ratio(LVP_N)
    lo, hi = (m * 60 / r for m in CYAN_FIELD_MIN)
    prac = paper_corr_s(N_PIN) / paper_corr_s(n_work(LVP_N))
    return "\n".join([
        f"| | Pinhole f/{PH_FNO} | Lens f/16 at 3.4 m | Lens advantage |",
        "|---|---|---|---|",
        f"| Silver-gelatin paper (ISO 6) | ~{paper_corr_s(N_PIN) / 60:.0f} min | {_secs(paper_corr_s(n_work(LVP_N)))} | **~{prac:,.0f}×** (light × reciprocity) |",
        f"| Cyanotype on muslin (TBS-001) | ~{CYAN_FIELD_MIN[0]}–{CYAN_FIELD_MIN[1]} min | ~{lo:.1f}–{hi:.1f} sec | **~{r:,.0f}×** (light only) |"])


def lvp_lens():
    D = F_L / LVP_N
    area = math.pi * (D / 2) ** 2
    Dinf = PH_F / LVP_N
    return (f"u = 3.4 m, its focal length is f_L = 1 / (1/{PH_F:,.1f} + 1/3400) = {F_L:,.0f}mm, so at f/16 its aperture is\n"
            f"{D:.1f}mm across and {area:,.0f}mm² in area — {area / (math.pi * S * S):,.0f}× the pinhole's. (Focused at infinity the\n"
            f"same lens would be {PH_F:,.1f}mm, aperture {Dinf:.1f}mm.)")


def lvp_ratio():
    nw = n_work(LVP_N)
    return "\n".join([
        f"close works at N × (1 + M), with magnification M = f / u = {M_LVP:.3f} here:",
        "",
        "```",
        f"Lens f/16 working f-number  = 16 × (1 + {M_LVP:.3f}) = f/{nw:.1f}        (bellows factor (1 + M)² = {(1 + M_LVP) ** 2:.2f}×)",
        f"Light ratio, portrait       = ({N_PIN:,.0f} / {nw:.1f})² ≈ {ratio(LVP_N):,.0f}×",
        f"Light ratio, at infinity    = ({N_PIN:,.0f} / 16)² ≈ {(N_PIN / 16) ** 2:,.0f}×",
        "```",
        "",
        f"At the portrait distance the lens delivers **~{ratio(LVP_N):,.0f}× more light** to each image point; focused at",
        f"infinity, {(N_PIN / 16) ** 2:,.0f}×."])


def lvp_practical():
    r = ratio(LVP_N)
    recip = paper_corr_s(N_PIN) / paper_calc_s(N_PIN)
    return f"Practical ratio = {r:,.0f} (light) × {recip:.2f} (reciprocity) ≈ {r * recip:,.0f}"


def lvp_cyan():
    r = ratio(LVP_N)
    lo, hi = (m * 60 / r for m in CYAN_FIELD_MIN)
    return f"**{lo:.1f}–{hi:.1f} seconds**"


def lvp_stops():
    inf = (N_PIN / 16) ** 2
    return (f"The pinhole sits {math.log2(inf):.1f} stops beyond f/16 at\ninfinity (2^{math.log2(inf):.1f} ≈ {inf:,.0f}), "
            f"and {math.log2(ratio(LVP_N)):.1f} stops beyond the lens's working f/{n_work(LVP_N):.0f} at the\nportrait distance.")


def lvp_table_intro():
    return (f"ISO 6 silver-gelatin paper, Sunny-16 full sun, portrait at 3.4 m (M = {M_LVP:.3f}). Lens times include the\n"
            f"bellows factor ({(1 + M_LVP) ** 2:.2f}×) and the reciprocity correction (p = {SCHWARZ_P}) where the calculated "
            f"time exceeds 1 second.")


_USE = {8: "Requires a mechanical shutter", 11: "Requires a mechanical shutter", 16: "Requires a mechanical shutter",
        22: "Hand shutter (card/hat) just possible", 32: "Hand-operated shutter", 45: "Comfortable hand operation",
        64: "Subject holds still reliably", 90: "Subject holds still", 128: "Manageable; subject briefed",
        180: "Challenging; needs a stillness aid", 256: "Borderline practical", 512: "Near-pinhole conditions"}


def lvp_table():
    rows = ["| Lens aperture | Working f-number | Light vs pinhole | Calculated | Corrected | Subject movement |",
            "|---|---|---|---|---|---|"]
    for n, use in _USE.items():
        nw = n_work(n)
        rows.append(f"| f/{n} | f/{nw:.0f} | {ratio(n):,.0f}× | {_secs(paper_calc_s(nw))} | **{_secs(paper_corr_s(nw))}** | {use} |")
    rows.append(f"| **Pinhole** | **f/{PH_FNO}** | **1×** | **{paper_calc_s(N_PIN):.0f} sec** | "
                f"**~{paper_corr_s(N_PIN) / 60:.0f} min** | **No subject movement possible** |")
    return "\n".join(rows)


def lvp_xray():
    iso = 400

    def calc(n):
        return (n / 16) ** 2 / 100 * 100 / iso

    rows = ["| Aperture | Calculated at ISO 400 | Corrected |", "|---|---|---|"]
    for n in [8, 32, 64, 128, 256]:
        t = calc(n_work(n))
        rows.append(f"| f/{n} | {_secs(t)} | {'—' if t <= 1 else '~' + _secs(t ** (1 / SCHWARZ_P))} |")
    t = calc(N_PIN)
    rows.append(f"| Pinhole f/{PH_FNO} | {_secs(t)} | ~{t ** (1 / SCHWARZ_P):.0f} sec |")
    rows += ["", f"Even the pinhole alone on X-ray film needs only ~{t ** (1 / SCHWARZ_P):.0f} seconds — the speed of the "
                 "material, not the\noptics."]
    return "\n".join(rows)


def lvp_f32_64():
    return f"{_secs(paper_corr_s(n_work(32)))} to {_secs(paper_corr_s(n_work(64)))}"


# ── Lens Options (lens in the pinhole carrier; film plane racked fully back = PH_F) ──
LENS_FL = 1200.0                   # the selected lens (Nikkor-T*ED 1200mm)
LO_U = 3400.0                      # portrait distance


def d_o(f_l, d_i=PH_F):
    return 1 / (1 / f_l - 1 / d_i)


def d_i_for(f_l, u):
    return 1 / (1 / f_l - 1 / u)


def lo_focus():
    rows = ["| Lens focal length (f_L) | Nearest sharp subject (film plane racked fully back) |", "|---|---|"]
    for u in [2500, 3000, 3500, 4200, 5000, 7800, 13900]:
        fl = 1 / (1 / PH_F + 1 / u)
        rows.append(f"| {fl:,.0f}mm | {u / 1000:.1f} m |")
    rows.append(f"| {PH_F:,.0f}mm | ∞ |")
    return "\n".join(rows)


def lo_focus_note():
    di = d_i_for(LENS_FL, LO_U)
    sens = (LO_U / di) ** 2
    return (f"portrait with a 1,200mm lens, moving the film plane 1mm moves the focus about {sens:.1f}mm. To focus the\n"
            f"1,200mm lens at 3.4 m, the film plane sits {di:,.0f}mm from the lens — {PH_F - di:,.0f}mm short of its "
            f"racked-fully-back position, within its travel.")


def lo_mag():
    di = d_i_for(LENS_FL, LO_U)
    return f"at 3.4 m, M = {di / LO_U:.3f} with the 1,200mm lens against\n{PH_F / LO_U:.3f} for the pinhole."


def lo_ext():
    rows = ["| Subject distance | Lens | Image distance | Magnification M | Exposure factor (1+M)² | Stops |",
            "|---|---|---|---|---|---|"]
    for u, fl in [(3000, LENS_FL), (3400, LENS_FL), (5000, LENS_FL), (7600, LENS_FL)]:
        di = d_i_for(fl, u)
        m = di / u
        rows.append(f"| {u / 1000:.1f} m | {fl:,.0f}mm | {di:,.0f}mm | {m:.3f} | {(1 + m) ** 2:.2f}× | +{math.log2((1 + m) ** 2):.1f} |")
    u = 3500.0
    fl = 1 / (1 / PH_F + 1 / u)
    m = PH_F / u
    rows.append(f"| {u / 1000:.1f} m | {fl:,.0f}mm | {PH_F:,.0f}mm | {m:.3f} | {(1 + m) ** 2:.2f}× | +{math.log2((1 + m) ** 2):.1f} |")
    return "\n".join(rows)


_LO_USE = {18: "Needs the Copal shutter", 22: "Shutter, or a fast hand cap", 32: "Hand-operated cap",
           45: "Comfortable hand timing", 64: "Subject holds still reliably", 128: "Manageable; subject briefed",
           256: "Long; approaching pinhole territory"}


def _dur(sec_lo, sec_hi):
    if sec_hi < 60:
        return f"{sec_lo:.1f}–{sec_hi:.1f} sec"
    return f"{sec_lo / 60:.1f}–{sec_hi / 60:.1f} min"


def lo_exposure():
    di = d_i_for(LENS_FL, LO_U)
    ext = (1 + di / LO_U)
    rows = [f"t = (30–45 min) × (N_working / {PH_FNO})². For the 1,200mm lens at 3.4 m (×{ext:.2f} extension):", "",
            "| Aperture | Working f-number | Cyanotype (Ware, ISO ~2–4) | Practical description |", "|---|---|---|---|"]
    for n, use in _LO_USE.items():
        nw = n * ext
        lo, hi = (m * 60 * (nw / N_PIN) ** 2 for m in CYAN_FIELD_MIN)
        rows.append(f"| f/{n} | f/{nw:.0f} | **{_dur(lo, hi)}** | {use} |")
    rows.append(f"| Pinhole | f/{PH_FNO} | **~{CYAN_FIELD_MIN[0]}–{CYAN_FIELD_MIN[1]} min** | No subject movement possible |")
    return "\n".join(rows)


# ── Container report ───────────────────────────────────────────────────────────
C_LEN_40 = 12032                   # 40 ft ISO container interior length (mm), for the comparison only
ORIENT_A_FNO = 2467                # 40 ft Orientation A (focal length = 12,013mm, 4.87mm pinhole)


def _fov(w):
    return 2 * math.degrees(math.atan((w / 2) / PH_F))


def ct_f_ftin():
    return _ftin(PH_F)


def ct_wall_fov():
    return f"{_fov(C_LEN):.0f}° horizontal across the full 20 ft wall ({_fov(C_LEN_40):.0f}° for 40 ft)"


def ct_wall_fov_h():
    return f"{_fov(C_LEN):.0f}°"


def ct_fov_40():
    return f"{_fov(C_LEN_40):.0f}°"


def ct_wall_fov_v():
    return f"{_fov(C_HGT):.0f}°"


def ct_film():
    t = (N_PIN / 16) ** 2 / 100
    c = t ** (1 / SCHWARZ_P)
    return f"**{t:.0f} sec** | ~{int(c // 60)} min {c % 60:.0f} sec"


def ct_orient_a_cyan():
    lo, hi = (m * (ORIENT_A_FNO / N_PIN) ** 2 / 60 for m in CYAN_FIELD_MIN)
    return f"~{lo:.1f}–{hi:.1f} hr"


_SC = "subject-composition-report.md"
_LVP = "lens-vs-pinhole-exposure.md"
_LO = "lens-options.md"
_CT = "container-report.md"
BLOCKS = {
    "sc-res": (_SC, sc_res, True), "sc-dof": (_SC, sc_dof, True), "sc-dof-read": (_SC, sc_dof_read, False),
    "sc-thumb": (_SC, sc_thumb, True), "sc-zones": (_SC, sc_zones, True), "sc-mag": (_SC, sc_mag, True),
    "sc-scene": (_SC, sc_scene, True), "sc-1to1": (_SC, sc_one_to_one, False),
    "sc-physical": (_SC, sc_physical, False), "sc-recog": (_SC, sc_recog, True), "sc-sharp": (_SC, sc_sharp, True),
    "sc-fit": (_SC, sc_fit, True), "sc-summary": (_SC, sc_summary, True), "sc-visual": (_SC, sc_visual, True),
    "op-min": ("operating-manual.md", manual_op_min, False),
    "lvp-result": (_LVP, lvp_result, True), "lvp-lens": (_LVP, lvp_lens, False), "lvp-ratio": (_LVP, lvp_ratio, False),
    "lvp-practical": (_LVP, lvp_practical, False), "lvp-cyan": (_LVP, lvp_cyan, False),
    "lvp-stops": (_LVP, lvp_stops, False), "lvp-table-intro": (_LVP, lvp_table_intro, False),
    "lvp-table": (_LVP, lvp_table, True), "lvp-xray": (_LVP, lvp_xray, True), "lvp-f32-64": (_LVP, lvp_f32_64, False),
    "lo-focus": (_LO, lo_focus, True), "lo-focus-note": (_LO, lo_focus_note, False), "lo-mag": (_LO, lo_mag, False),
    "lo-ext": (_LO, lo_ext, True), "lo-exposure": (_LO, lo_exposure, True),
    "ct-f-ftin": (_CT, ct_f_ftin, False), "ct-wall-fov": (_CT, ct_wall_fov, False),
    "ct-wall-fov-h": (_CT, ct_wall_fov_h, False), "ct-fov-40": (_CT, ct_fov_40, False), "ct-wall-fov-v": (_CT, ct_wall_fov_v, False),
    "ct-film": (_CT, ct_film, False), "ct-orient-a-cyan": (_CT, ct_orient_a_cyan, False),
}


def run(write: bool) -> list:
    errs, texts = [], {}
    for key, (doc, fn, block) in BLOCKS.items():
        path = os.path.join(_DOCS, doc)
        text = texts.get(path) or open(path, encoding="utf-8").read()
        body = ("\n" + fn() + "\n") if block else fn()
        pat = re.compile(r"(<!-- BEGIN optics:" + re.escape(key) + r" -->)(.*?)(<!-- END optics:" + re.escape(key) + r" -->)",
                         re.DOTALL)
        ms = list(pat.finditer(text))
        if not ms:
            errs.append(f"{doc} is missing the optics:{key} block")
            continue
        if any(m.group(2) != body for m in ms):
            if write:
                text = pat.sub(lambda m, b=body: m.group(1) + b + m.group(3), text)
            else:
                errs.append(f"{doc} optics:{key} is stale — run optics_tables.py --inject")
        texts[path] = text
    if write:
        for path, text in texts.items():
            open(path, "w", encoding="utf-8").write(text)
    return errs


if __name__ == "__main__":
    problems = run(write="--inject" in sys.argv)
    for p in problems:
        print("✗", p)
    if not problems:
        print("✓ optics tables match the constants")
    sys.exit(1 if problems else 0)
