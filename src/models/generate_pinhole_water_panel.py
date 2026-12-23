#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_pinhole_water_panel.py — EXPLORATORY massing (pinhole-wall-mount branch).

Block massing of the wet end (pumps + ACC + filters) wall-mounted on the PINHOLE
WALL (Yd=0) in the clear band X2700-4674, arranged by the RAKE-BY-DEPTH principle:
the deepest items (Big Blue filters) ride HIGH, the shallow items (pumps, ACC) sit
LOW, keeping the torso band clear.  Includes the (widened) near-walkway deck and a
1750mm person for scale.  No plumbing yet — geometry feasibility only.

    python3 src/models/generate_pinhole_water_panel.py --send          # build in the live SketchUp doc
    python3 src/models/generate_pinhole_water_panel.py --save          # write src/models/water.rb (offline, verifiable)
    python3 src/models/generate_pinhole_water_panel.py --send --save   # build the live doc + write water.rb (ALVIN saves the .skp)
"""
import sys, os, argparse
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))   # repo root (src/models -> src -> root)
sys.path.insert(0, _HERE)
import generate_sketchup_model as ov
import generate_walkway_model as wm   # walkway builders (Phase 1)
import tbs_draw as draw                          # shared drawing/material primitives
import generate_corridor_water_panel as cp
import generate_spraybar_model as sb        # owns spray_bar() (Phase 1)
from tbs_constants import IBC_H_STK_1000
from tbs_constants import ACC_BODY_H, ACC_CAP_H, CABLE_CLIP_STRAP
from tbs_constants import SKID_BLOCK_SCREW_L, SKID_BLOCK_SCREW_D, SKID_BLOCK_SCREW_IN, SKID_BLOCK_SCREW_BITE, ACC_CRADLE_W, ACC_CRADLE_H
from tbs_constants import BB_CAP_OD, PROC_TRAY_PICKUP_YD, FILTER_STANDOFF_T, FILTER_EAR_T, FILTER_STANDOFF_H, FILTER_EAR_H, FILTER_BRACKET_W
from tbs_constants import PROC_TRAY_GUTTER_W, PROC_TRAY_SUMP_W, tray_gutter_floor_z, tray_rim_top_z
from tbs_constants import (PROC_TRAY_GUTTER_OFFSET, PROC_TRAY_DIP_BLEND, PROC_TRAY_SEAMS_X, PROC_TRAY_SEAM_BOLT_YDS,
                           PROC_TRAY_SEAM_BOLT_EDGE, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, SPRAY_WHEEL_X_L, SPRAY_WHEEL_X_R, tray_sheet_z)
from tbs_constants import PRINTS_NO_RECYCLE, PRINTS_PER_RESUPPLY, RECYCLE_SUPPLY_GAIN_PCT, PWP_SV02_Z, STEEL_ANGLE_LEG, STEEL_ANGLE_T
import generate_ibc_model as ib                 # owns ibc_stack() (Phase 1)        # the new corridor plumbing panel (same connected system)

# ── Sketchfab upload metadata (stamped onto the model on every --send) ────────
#    Read from the live water.skp 2026-07-03 (the model's own current title/description).
SF_TITLE = "TBS-001 Water Model"
SF_TAGS  = "sketchup"
SF_DESC  = (
    "The camera operates in remote locations with no municipal water or drainage. "
    "A self-contained three-circuit water system: "
    f"stores clean water for ~{PRINTS_NO_RECYCLE} full-size prints per resupply run on fresh Blue alone, "
    f"or ~{PRINTS_PER_RESUPPLY} with Brown wash-1 recycling; "
    f"recycles used wash water through a three-stage filter train, extending usable supply by ~{RECYCLE_SUPPLY_GAIN_PCT}%; "
    "contains all waste water in a closed, transportable IBC for off-site disposal; "
    "runs entirely on 12V DC from the solar/battery system."
)

# ── band + wall ──────────────────────────────────────────────────────────────
X0, X1 = 2700, 4674            # wet-end clear mounting band on the pinhole wall (Yd0)
WALL_X0, WALL_X1 = 0, ov.C_LEN # 0..5893 — the FULL pinhole wall (context spans the whole length)
C_HGT, C_WID = ov.C_HGT, ov.C_WID
DECK_Z = ov.WALKWAY_H          # 130
DECK_W = ov.WALKWAY_W          # 300 — standard near walkway (evaluate whether it fits)
VIEW_DEPTH = DECK_W + 300      # 600 — show from the wall out to 300mm PAST the walkway, then stop

C_PERSON = "#806040"
C_DECK   = "#9C7B4D"


def context():
    """Pinhole wall + a FULL-depth floor/ceiling (so the full IBC tanks sit on it), with
    a faint marker line at the 300mm-past-walkway depth for reference."""
    bx, bw = WALL_X0, WALL_X1 - WALL_X0          # the FULL pinhole wall length
    p = []
    p.append(draw.ruby_box("Pinhole wall", bx, -ov.WALL_T, 0, bw, ov.WALL_T, C_HGT,
                         color=draw.C_SHELL, alpha=0.30))
    p.append(draw.ruby_box("Floor", bx, 0, -ov.WALL_T, bw, C_WID, ov.WALL_T,
                         color=draw.C_SHELL, alpha=0.16))
    import generate_electrical_model as em
    p.append(em.near_top_rail())                  # the filter heads and the skid ply top pass under it
    # (container ceiling omitted in this view)
    # (depth-reference plane at Yd=VIEW_DEPTH removed 2026-08-15 — it read as a stray blue rectangle in the
    #  plumbing deliverable; it was only a viewing scaffold, not a real part.)
    return "\n".join(p)


# Cascade hint: walkway_full() reuses wm.walkways(), which draws the near-wide bump-out and the
# muslin-drop notches — so water.skp inherits WALKWAY_NEAR_WIDE_X_R, WALKWAY_MUSLIN_NOTCH_L_X0,
# WALKWAY_MUSLIN_NOTCH_R_X0. Named here so the grep-based missing-cascade check flags water.skp
# when any of them change (the deps are indirect via ov.*, which the import scan can't see).
def walkway_full():
    """Real walkway geometry so the cantilevers + brackets read: perimeter decks
    (near with punch-out, stopping at the IBC; left; right — FAR deck erased post-build),
    the wall gusset brackets, and the IBC-end cantilever arms."""
    p = []
    for fn in ("walkways", "walkway_brackets", "ibc_cantilever_arms"):
        try:
            r = getattr(wm, fn)()      # walkway builders now owned by the walkway model (Phase 1)
            p.append("\n".join(r) if isinstance(r, (list, tuple)) else r)
        except Exception as e:
            print(f"  (skip {fn}: {e})", file=sys.stderr)
    return "\n".join(p)


def film_plane_beams():
    """The RIGHT-side (IBC-end) film-plane corners (BR + TR) — the REAL detailed mechanism reused verbatim
    from the dedicated model (fpm.corner()): web-vertical 3×1.5 U-channel rails (flanged, end-flanges) +
    skate/rollers + carriage plate + rail brake + cross-slides + U-joint + 304 corner plate. ONE source with
    overview/walkway. The LEFT-side (cargo-door end) corners are omitted in this view to keep the wet end
    readable. Late import breaks the fpm→ov cycle; fpm.corner() emits ov.ruby_* at the shared coords."""
    import generate_film_plane_mechanism_model as fpm
    return "\n".join([
        fpm.corner("BR", fpm.X_R, fpm.PZ0, fpm.PZ_HB_BOT, -1, "R"),
        fpm.corner("TR", fpm.X_R, fpm.PZ1, fpm.PZ_HB_TOP, -1, "R"),
    ])


def deck():
    """Near walkway along the pinhole wall — STOPS at the IBC (does not pass it), with
    its punch-out (widened to WALKWAY_NEAR_WIDE_W over X1155-2629)."""
    p = []
    p.append(draw.ruby_box("Near walkway (stops at IBC)", WALL_X0, 0, DECK_Z - 15,
                         ov.IBC_COL_X - WALL_X0, DECK_W, 15, color=C_DECK, alpha=0.9))
    p.append(draw.ruby_box("Near walkway punch-out", ov.WALKWAY_NEAR_WIDE_X_L, DECK_W, DECK_Z - 15,
                         ov.WALKWAY_NEAR_WIDE_X_R - ov.WALKWAY_NEAR_WIDE_X_L,
                         ov.WALKWAY_NEAR_WIDE_W - DECK_W, 15, color=C_DECK, alpha=0.9))
    return "\n".join(p)


def ibc_slice():
    """A thin slice of the near IBC column at its front face (X=IBC_COL_X) — shows the
    space to the LEFT (high X) is taken, so the wet end can't extend past it."""
    return draw.ruby_box("IBC slice (space taken)", ov.IBC_COL_X, ov.BLUE_IBC_Y, 0,
                       120, VIEW_DEPTH - ov.BLUE_IBC_Y, IBC_H_STK_1000,
                       color=draw.C_IBC_BLUE, alpha=0.30)


# Other equipment ALREADY mounted on the pinhole wall (Yd0) — the wet-end layout has to
# coexist with these.  electrical() = panel + inverter + batteries.
OTHER_WALL_EQUIP = [("Electrical (panel/inverter/batteries)", "electrical")]

# Context-muting parameters — ONE place so every muted system matches: the IBC tanks
# (built muted via ib.ibc_stack(mute=)) and the in-place-muted context tags below all use
# these.  Desaturate the color this fraction toward draw.MUTE_NEUTRAL, at this alpha.
MUTE_DESAT, MUTE_ALPHA = 0.65, 0.18
# Context systems shown as a quiet faded backdrop (NOT the key plumbing/kit/supply) — desaturated
# in place keeping a faint tint.  Everything that is enclosure/structure rather than a water
# component is muted, so in EVERY scene only the plumbing reads boldly (easier to validate).
# NB: "Corridor Panel" is NOT muted — the equipment panel (shirt + backing) is drawn SOLID in every
# scene (a solid backdrop behind the pumps reads better than the faint ghost; 2026-08-14).
MUTE_TAGS = ["Pinhole Equipment", "Processing Tray", "IBC Frame", "Corridor Frame",
             "Walkway", "Film Plane", "Pinhole", "Backing"]


def other_equipment():
    # The whole interior EP as pinhole-wall context — em.ep_interior() (the one EP list the overview + construction use, so
    # every fascia switch and the Cct-E branch appear here too) + the PV disconnect. The external power panel AND the evap
    # cooler (em.external_panel()) are DROPPED from the water model (cleanup 2026-07-07).
    import generate_electrical_model as em
    return "\n".join([em.ep_interior(external_links=False), em.pv_disconnect()])


# spray_bar() moved to generate_spraybar_model.py (sb.spray_bar()) — the single owner.


def processing_tray(alpha=None):
    """Processing tray — RAISED 304 SS pan (3 panels, 2 bolted shingle laps) on tapered HDPE shims, holding a translucent
    chemistry bath. The floor falls 1:200 in Yd only (far rim high → near rim low, level across X; ov.tray_floor_z). A
    near-rim GUTTER — a constant press-brake offset (PROC_TRAY_GUTTER_OFFSET) — collects that fall and falls inward on its
    tapered shim (tray_gutter_floor_z) to a shallow well pressed at X=PROC_TRAY_DRAIN_X, bottom on the container floor (Z0).
    The sheet follows the gutter, so the floor edge dips toward the pickup and blends back to the Yd slope (tray_sheet_z).
    A loose 16 ga bridge carries each carriage's wheels across the gutter at the tray ends.

    SINGLE OWNER of the tray geometry — the spray-bar model calls this with `alpha` set to draw
    the SAME pan as a faint CONTEXT ghost (so the gantry reads inside the real tray)."""
    xl, xr = ov.PROC_TRAY_X_L, ov.PROC_TRAY_X_R
    yn, yf = ov.PROC_TRAY_YD_NEAR, ov.PROC_TRAY_YD_FAR
    tray_w, tray_d = xr - xl, yf - yn
    t, rim_t = ov.SPRAY_BAR_TRAY_FLOOR, 2
    cx = ov.PROC_TRAY_DRAIN_X
    yg = yn + PROC_TRAY_GUTTER_W                       # gutter inboard edge — the floor starts here
    yb = yg + PROC_TRAY_DIP_BLEND                      # the floor edge's dip has blended out by here
    edge = lambda x: tray_gutter_floor_z(x) + PROC_TRAY_GUTTER_OFFSET   # floor top along the gutter edge (follows the offset)
    w0, w1 = cx - PROC_TRAY_SUMP_W / 2, cx + PROC_TRAY_SUMP_W / 2
    gz = tray_gutter_floor_z
    a_shim = 0.9 if alpha is None else alpha         # ghost mode fades every part uniformly
    a_bath = 0.45 if alpha is None else alpha
    # gutter sheet along X (x, z): its top falls to the well, the well floor sits on Z0; `under` = its underside
    top = [(xl, gz(xl)), (w0, gz(w0)), (w0, t), (w1, t), (w1, gz(w1)), (xr, gz(xr))]
    under = [(xr, gz(xr) - t), (w1 + t, gz(w1 + t) - t), (w1 + t, 0), (w0 - t, 0), (w0 - t, gz(w0 - t) - t), (xl, gz(xl) - t)]

    parts = []
    # Tapered HDPE shims — under the floor (the blend band follows the dipped edge), and the gutter wedges either side of the well
    parts.append(draw.ruby_box("Tray Shim Base", xl, yb, 0, tray_w, yf - yb, ov.tray_floor_z(xl, yb) - t, color="#D8CFBC", alpha=a_shim))
    parts.append(draw.ruby_prism("Tray Shim Base (blend)", [(xl, 0), (xr, 0), (xr, edge(xr) - t), (cx, edge(cx) - t), (xl, edge(xl) - t)],
                                 yg, PROC_TRAY_DIP_BLEND, color="#D8CFBC", alpha=a_shim, axis="y"))
    parts.append(draw.ruby_prism("Tray Shim Base (gutter, left)", [(xl, 0), (w0 - t, 0), under[4], under[5]], yn,
                                 PROC_TRAY_GUTTER_W, color="#D8CFBC", alpha=a_shim, axis="y"))
    parts.append(draw.ruby_prism("Tray Shim Base (gutter, right)", [(w1 + t, 0), (xr, 0), under[0], under[1]], yn,
                                 PROC_TRAY_GUTTER_W, color="#D8CFBC", alpha=a_shim, axis="y"))
    # Pan FLOOR — the blend band (edge dips toward the pickup, level by yb) then the Yd-sloped plane to the far rim
    zb = ov.tray_floor_z(xl, yb)
    n_l, n_c, n_r = [xl, yg, edge(xl)], [cx, yg, edge(cx)], [xr, yg, edge(xr)]
    b_l, b_c, b_r = [xl, yb, zb], [cx, yb, zb], [xr, yb, zb]
    for i, (p1, p2, p3) in enumerate(((n_l, n_c, b_c), (n_l, b_c, b_l), (n_c, n_r, b_r), (n_c, b_r, b_c))):
        parts.append(draw.ruby_tri(f"Processing Tray Floor (blend {i + 1})", p1, p2, p3, -t, color=draw.C_TRAY, alpha=alpha))
    c_fr = [xr, yf, ov.tray_floor_z(xr, yf)]
    c_fl = [xl, yf, ov.tray_floor_z(xl, yf)]
    parts.append(draw.ruby_tri("Processing Tray Floor A", b_l, b_r, c_fr, -t, color=draw.C_TRAY, alpha=alpha))
    parts.append(draw.ruby_tri("Processing Tray Floor B", b_l, c_fr, c_fl, -t, color=draw.C_TRAY, alpha=alpha))
    # Near-rim gutter: its floor + the pressed pickup well, and the offset step up to the floor
    parts.append(draw.ruby_prism("Processing Tray Gutter", top + under, yn + rim_t, PROC_TRAY_GUTTER_W - rim_t - t,
                                 color=draw.C_TRAY, alpha=alpha, axis="y"))
    parts.append(draw.ruby_prism("Processing Tray Gutter Step", [(xl, edge(xl)), (cx, edge(cx)), (xr, edge(xr))] + under, yg - t, t,
                                 color=draw.C_TRAY, alpha=alpha, axis="y"))
    # Seam laps (the over-panel edge, one sheet proud) + the M6 seam-bolt heads along each
    for k_, (sx0, sx1) in enumerate(PROC_TRAY_SEAMS_X, 1):
        ys = [yn + rim_t, yg - 8, yg + 8] + [yg + PROC_TRAY_DIP_BLEND * f for f in (0.25, 0.5, 0.75, 1.0)] + [yf - rim_t]
        prof = [(y, tray_sheet_z(sx0, y)) for y in ys]
        prof = [(y, z) for y, z in prof] + [(y, z + t) for y, z in reversed(prof)]
        parts.append(draw.ruby_prism(f"Tray Seam Lap {k_}", prof, sx0, sx1 - sx0, color=draw.C_TRAY, alpha=alpha, axis="x"))
        bx = (sx1 - PROC_TRAY_SEAM_BOLT_EDGE) if sx0 + (sx1 - sx0) / 2 > cx else (sx0 + PROC_TRAY_SEAM_BOLT_EDGE)
        for j, byd in enumerate(PROC_TRAY_SEAM_BOLT_YDS):
            y = yn + byd
            parts.append(draw.ruby_cylinder(f"Tray Seam {k_} bolt head M6 {j + 1}", bx, y, tray_sheet_z(bx, y) + t, 5, 4,
                                            color=draw.C_STEEL, alpha=alpha, n=6))
    # Gutter wheel bridges — top on the floor past the offset, one leg in the gutter against the near rim
    for nm, wx in (("Left", SPRAY_WHEEL_X_L), ("Right", SPRAY_WHEEL_X_R)):
        bx0, zt = wx - PROC_TRAY_BRIDGE_W / 2, tray_sheet_z(wx, yg + 0.01)   # on the dipped floor edge: leg = the gutter offset
        parts.append(draw.ruby_box(f"Gutter Wheel Bridge {nm} top", bx0, yn + rim_t, zt, PROC_TRAY_BRIDGE_W, PROC_TRAY_BRIDGE_L, t,
                                   color=draw.C_STEEL, alpha=alpha))
        parts.append(draw.ruby_box(f"Gutter Wheel Bridge {nm} leg", bx0, yn + rim_t, gz(wx), PROC_TRAY_BRIDGE_W, t, zt - gz(wx),
                                   color=draw.C_STEEL, alpha=alpha))
    # Rims — walls on the raised pan, riding the sloped floor; the near + side rims drop to the gutter floor
    rim_top = tray_rim_top_z
    parts.append(draw.ruby_prism("Tray Rim Near", [(xl, rim_top(xl, yn)), (xr, rim_top(xr, yn))] + under, yn, rim_t,
                                 color=draw.C_TRAY, alpha=alpha, axis="y"))
    zfr = ov.tray_floor_z((xl + xr) / 2, yf)
    parts.append(draw.ruby_box("Tray Rim Far", xl, yf - rim_t, zfr, tray_w, rim_t, ov.PROC_TRAY_RIM, color=draw.C_TRAY, alpha=alpha))
    for nm, rx in (("Left", xl), ("Right", xr - rim_t)):
        ze = gz(rx) - t
        parts.append(draw.ruby_prism(f"Tray Rim {nm}", [(yn, ze), (yg, ze), (yg, edge(rx) - t), (yf, ov.tray_floor_z(rx, yf) - t),
                                                        (yf, rim_top(rx, yf)), (yn, rim_top(rx, yn))], rx, rim_t,
                                     color=draw.C_TRAY, alpha=alpha, axis="x"))
    # Translucent chemistry bath inside the rims (at the raised level)
    zbath = ov.tray_floor_z((xl + xr) / 2, (yn + yf) / 2)
    parts.append(draw.ruby_box("Chemistry Bath",
                          xl + rim_t, yn + rim_t, zbath,
                          tray_w - 2 * rim_t, tray_d - 2 * rim_t,
                          ov.PROC_TRAY_RIM - t - 8, color=draw.C_BATH, alpha=a_bath))
    return '\n'.join(parts)


# Flat-T red-handle 3-way diverter — shared with the corridor module (DV-01 on the wall,
# DV-02 on the corridor panel) and kept there to avoid a circular import.
C_HANDLE = cp.C_HANDLE
diverter = cp.diverter

# 3W-DV-01 center — single source for the geometry (kit()) AND the label anchor, so the
# callout can never drift off the diverter again when DV-01 is relocated.
DV01_CX, DV01_CY, DV01_CZ = 4775, cp.CTR_Y + 60, cp.MOUTH_WASTE_Z   # nudged 25mm −X toward the walkway; still +X enough that the port turns run square (DCY drives the filtered-line ribbon notch — don't nudge in Yd without decoupling it)


def kit(part="all", p02_on_corridor=False, ibc3_cap_split=False):
    """Pinhole-wall FILTER SKID (Phase-2 topology).  The tray drain feeds the filters:
    tray sump → P-04 → SV-02 (sample) → DV-02 → F1 → F2 → F3 → SV-01 (sample) → DV-01 →
    IBC-3 recycle / IBC-4 waste.  Separately, P-02 (corridor) recirculates the clean IBC-3
    buffer to the spray bar: IBC-3 → P-02 → ACC-02 → BV-05 → spray.
    Filters mounted HIGH so the walkway stays clear; the tray-drain skid row (P-04·SV-02·DV-02)
    sits under them; SV-01 raised beside F-3; ACC-02 center-bottom.  Plumbing orthogonal.

    Construction-model splits (default "all" = the full skid, byte-identical):
      • "recycle"       — ONLY the brown DV-01→IBC-3 recycle line (corridor run to the IBC panel; Phase 1)
      • "waste"         — ONLY the grey DV-01→IBC-4 merge line (corridor run to the IBC panel; Phase 1)
      • "brown_ribbon"  — ONLY the brown IBC-3→P-02 suction's under-grate RIBBON portion (Phase 3, 3.2)
      • "skid"          — the skid bodies + on-panel plumbing + the short brown RISE to P-02, but NOT
                          the three lines above (they install earlier)."""
    p = []
    fr = ov.BB_OD / 2          # 92
    BB_H, cap_h = ov.BB_H, 78
    f_top = ov.PWP_FILTER_TOP_Z
    f_bot = f_top - BB_H       # 1726 — the high tier
    fcy = ov.PWP_FILTER_YD     # 147 — filter center Yd (ply → standoff → bracket ear → head)
    cap_z = f_bot + BB_H - cap_h / 2   # 2281 — filter cap port centerline
    tie = cap_z                # ports are STRAIGHT/horizontal (in-line filter) — no down-elbow
    rp = ov.PUMP_PIPE_OD / 2   # 10.5
    rp1 = cp.PVC40_OD["1"] / 2  # the filter-skid inter-stage (F1 -> F2 -> F3) stays 1in at the Big Blue ports
    yW = SKID_CLIP_YD          # wall plane — pipes/valves one clip block off the plywood backing
    waist = ov.PWP_WAIST_Z     # SV-01 + DV-01 reach height
    cdk = "#222228"

    FX = {"F1": ov.PWP_FILTER_X1, "F2": ov.PWP_FILTER_X2, "F3": ov.PWP_FILTER_X3}   # single-source (tbs_constants)
    def f_in(nm):  return (FX[nm] - (fr + 30), fcy, tie)           # IN  port (−X)
    def f_out(nm): return (FX[nm] + (fr + 30), fcy, tie)           # OUT port (+X)

    # ── 3 Big Blue filters — F1 50µm / F2 KDF-55 / F3 GAC; STRAIGHT in-line ±X ports ──
    for nm, fx in FX.items():
        p.append(draw.ruby_cylinder(f"Filter {nm} sump", fx, fcy, f_bot, fr, BB_H - cap_h, color=draw.C_FILTER))
        p.append(draw.ruby_cylinder(f"Filter {nm} cap", fx, fcy, f_bot + BB_H - cap_h, BB_CAP_OD / 2, cap_h, color=cdk))
        # FM25W-KIT mount: the head's back sits on the bracket ear, which screws through a ply-offcut standoff to the skid ply
        p.append(draw.ruby_box(f"Filter {nm} standoff block (ply offcut)", fx - FILTER_BRACKET_W / 2, SKID_FACE_YD, cap_z - FILTER_STANDOFF_H / 2,
                               FILTER_BRACKET_W, FILTER_STANDOFF_T, FILTER_STANDOFF_H, color=draw.C_PLY))
        p.append(draw.ruby_box(f"Filter {nm} bracket ear (FM25W-KIT)", fx - FILTER_BRACKET_W / 2, SKID_FACE_YD + FILTER_STANDOFF_T, cap_z - FILTER_EAR_H / 2,
                               FILTER_BRACKET_W, FILTER_EAR_T, FILTER_EAR_H, color=draw.C_STEEL))
        for tag, sd in (("in", -1), ("out", +1)):
            if nm == "F3" and tag == "out":
                continue        # F3 OUT stub drawn separately below — it TURNS the collection elbow
            p.append(cp.pvc_run(f"Filter {nm} {tag} port",
                [(fx + sd * (fr - 6), fcy, cap_z), (fx + sd * (fr + 30), fcy, cap_z)], rp1, color=draw.C_PIPE_FITTING))
        p.append(draw.ruby_cylinder(f"Filter {nm} PR button", fx, fcy, f_bot + BB_H, 6, 9, color=draw.C_STEEL))

    # ── P-02 — UPRIGHT, IN/OUT on OPPOSITE sides along X (same pattern as the filters): OUT (+X)
    #    feeds straight into F1; IN (−X) takes the suction from the shared Brown tap. ──
    p2cx  = ov.PWP_P02_X                                          # body center: OUT tip 40mm before F1
    p2cy  = fcy                                                    # same Yd lane as the filters
    p2cz0 = cap_z - (cp.PVB_H - 18)                               # OUT/IN port height at the cap level
    if not p02_on_corridor:                                      # P-02 relocated to the corridor column (water.skp)
        p += cp.pump_unit("Pump P-02 (Brown)", p2cx, p2cy, p2cz0, axis="x", color=draw.C_PUMP)
    p2_out = cp.pump_out(p2cx, p2cy, p2cz0, "x")                  # OUT port — exits +X (→ F1)
    p2_in  = cp.pump_in(p2cx, p2cy, p2cz0, "x")                   # IN port — exits −X (suction)

    # ── SV-01 sample tap stays on the plywood at the wall (sample cup access at waist).  3W-DV-01 is
    #    RELOCATED into the rear corridor so the filtered line runs as ONE pipe and only splits there ──
    svx = SV01_X               # relocated: centered under DV-02 (X3976)
    svz = SV01_CZ              # raised: valve center = filtered-line in-line height (Z1145)
    sv_y = SV01_Y              # SV-01 projects only 75mm forward of the wall (cup access)
    p.append(cp.sampling_valve("SV-01 sample valve", svx, sv_y, svz, run="x", outlet="-z", handle="+y"))   # spout straight down to the cup, lever toward the operator
    sv_th = cp.SV_3525N13["L"] / 2
    ra_m, sv_pin = cp.female_adapter("SV-01 sample valve female adapter -X", (svx - sv_th, sv_y, svz), "x", -1)
    ra_p, sv_pout = cp.female_adapter("SV-01 sample valve female adapter +X", (svx + sv_th, sv_y, svz), "x", +1)
    p += [ra_m, ra_p]
    tipd = cp.DV_REACH                  # 33 — diverter port-stub tip reach
    DCX, DCY, DCZ = DV01_CX, DV01_CY, DV01_CZ   # DV-01 at the CORRIDOR-ENTRY TURN (just inside the mouth,
    #   reachable from the right walkway), shifted +60mm AWAY from the pinhole wall (+Yd) — the practical
    #   max at the mouth before the front-far frame upright (Yd1266+).  The single filtered line turns in
    #   here and splits; blue + waste legs run back across the corridor (low lane, under the ACC)
    p.append(diverter("3W-DV-01", DCX, DCY, DCZ, run="x", branch="z-", handle="y-", color=draw.C_VALVE))   # filtered line up into the BOTTOM (inlet) port; recycle +X, waste −X
    # each FNPT port takes a 4880K61 male adapter (the filtered line is already 1/2in here — it steps down after SV-01)
    _dv = cp.DV_SMC639
    ma_in, ma_in_mouth, dv_in_pe = cp.male_adapter("3W-DV-01 inlet male adapter", (DCX, DCY, DCZ - _dv["BR_L"]), (0, 0, -1))
    ma_rc, ma_rc_mouth, dv_rc_pe = cp.male_adapter("3W-DV-01 recycle male adapter", (DCX + _dv["RUN_L"] / 2, DCY, DCZ), (1, 0, 0))
    ma_ws, ma_ws_mouth, dv_ws_pe = cp.male_adapter("3W-DV-01 waste male adapter", (DCX - _dv["RUN_L"] / 2, DCY, DCZ), (-1, 0, 0))
    p += [ma_in, ma_rc, ma_ws]


    # ── PLUMBING ──
    def pipe(nm, wp, col, r=rp): p.append(cp.pvc_run(nm, wp, r, color=col, ))
    # 1. IBC-3 (Brown) suction → P-02 inlet, drawn FROM the shared bottom tap (cp.BROWN_TAP — a
    #    T also feeding P-05, so IBC-3 has ONE bottom penetration).  Down to the floor, along the
    #    wall base (Yd80, clear of the grey DV-01 waste drop at yW=35), up to P-02's +Yd IN port.
    yB = 80
    tx, ty, tz = cp.BROWN_TAP
    # UNDER-WALKWAY RIBBON (lane 0): IBC-3 tap (corridor) → loop UP over the first cantilever →
    # down into the ribbon channel → −Yd to the near-rim strip → rise up the wall to P-02's IN port.
    # split for the construction model: the under-grate RIBBON portion lays with the other ribbons
    # (Phase 3, step 3.2, before the grate); the short RISE to P-02 stays with the skid (3.5).
    brown_pre = ([(tx - 30, ty, tz), (4720, ty, tz), (4720, ty, cp.RIBBON_Z)]       # tap → −X → to the FLUSH ribbon Z (no dip)
                 + cp.ribbon_run(0, (4720, ov.RWK_RIBBON_NOTCH_YDS[0], cp.RIBBON_Z), (2960, 55, 25), up_yd=cp.RIBBON_YD_DOWN))  # FLUSH entry: straight through the NOTCHED beam (lane-0 Yd); crest at the SHARED line-1 Yd
    brown_rise_wps = [(2960, 55, p2_in[2]), (2960, p2cy, p2_in[2]), p2_in]         # rise to P-02 IN
    brown_full_pipe = cp.pvc_run("IBC-3 (Brown) tap -> P-02 inlet", brown_pre + brown_rise_wps, rp, color=draw.C_IBC_BROWN)
    if not p02_on_corridor:                                      # this wall suction is replaced by a corridor IBC-3→P-02 run
        p.append(brown_full_pipe)
    brown_ribbon_pipe = cp.pvc_run("IBC-3 (Brown) tap -> ribbon (under-grate, to P-02)", brown_pre, rp, color=draw.C_IBC_BROWN)
    brown_rise_pipe = cp.pvc_run("Brown ribbon -> P-02 inlet (rise)", [brown_pre[-1]] + brown_rise_wps, rp, color=draw.C_IBC_BROWN)
    # ^ OFF the tee's −X end; descent OFFSET from the blue trunk (Yd1170 not 1150); −Yd at z25 OVER the
    #   corridor foot-plate, then step DOWN to z10 (2 elbows) to pass UNDER the blue trunk; strip z10 to P-02.
    #   At x2960 the riser is nudged back to Yd43 (off the strip's Yd56) so it clears the Yd69 supply trunk
    #   it would otherwise rise straight through (grey lane Yd24–45 is x≥4269, so x2960 is clear at Yd43).
    if not p02_on_corridor:
        p.append(cp.ball_valve("BV-03 (P-02 suction)", 2960, 43, waist, "z"))   # at SV-01 reach height (moves to the corridor with P-02)
    # 2. (Phase 2) F1 is now fed by DV-02's recycle branch (see skid_plumbing); P-02 OUT → ACC-02 instead.
    # 3. filter-skid jumpers F1→F2→F3 — straight pipe between the adjacent in-line ports
    #    (combo unit; the ports face each other in the gap, so no around-the-body routing)
    for a, b in (("F1", "F2"), ("F2", "F3")):
        pipe(f"{a} out -> {b} in", [f_out(a), f_in(b)], draw.C_IBC_BROWN, rp1)
    # 4. F3 outlet → SV-01: the BLACK OUT-port extension turns the 90° "collection" elbow itself
    #    (elbow rendered INSIDE the black fitting, at the extension's end), then the filter-colored
    #    line picks up at the handoff and drops DOWN the wall (yW) to waist → SV-01.
    #    Why draw the elbow in the black run: ruby_pipe_run insets its fillet along the INCOMING leg,
    #    so an elbow at f_out always eats ~one radius back into whatever precedes it — keeping that
    #    leg the same fitting-grey means nothing fluid-colored is intruded and the elbow sits at the
    #    grey extension's end (endpoints get no fitting, so f_out must be an interior vertex).
    yW1 = yW                   # the filtered line's wall lane (1/2in from F3's outlet bushing on)
    f3_hand = (f_out("F3")[0], yW1 + 25, tie)           # handoff on the -Y exit leg, leaving both elbows (port turn + wall turn) a full leg
    p.append(cp.pvc_run("Filter F3 out port",           # 1in port stub; a 1in x 1/2in bushing (bushing-reducer) in it steps the line down
             [(FX["F3"] + (fr - 6), fcy, tie), (f_out("F3")[0] - 2 * rp, fcy, tie)], rp1, color=draw.C_PIPE_FITTING))
    p.append(cp.pvc_run("Filter F3 out port (1/2in)",
             [(f_out("F3")[0] - 2 * rp, fcy, tie), f_out("F3"), f3_hand], rp, color=draw.C_PIPE_FITTING))
    # F3 -> SV-01: drop down the wall, then dog-leg IN through SV-01's −X face — the filtered line runs
    # HORIZONTALLY through the valve body (in-line, matching SV-02), box over the through-segment.
    pipe("F3 -> SV-01 (wall-mounted drop)",
         [f3_hand, (f_out("F3")[0], yW1, tie), (svx - SV01_DROP_DX, yW1, tie),          # −Yd to the wall, +X to just −X of SV-01
          (svx - SV01_DROP_DX, yW1, svz),                            # DOWN the wall to the SV-01 in-line height
          (svx - SV01_DROP_DX, sv_y, svz),                           # +Yd forward to the valve lane
          sv_pin], draw.C_IBC_BROWN)                                 # +X into the −X female adapter
    # after SV-01 the run returns to the plywood (yW) BEFORE routing on to DV-01 — keeps the
    # narrow walkway clear (only SV-01's sample spout projects forward)
    # 4b. SV-01 -> DV-01: ONE filtered line follows the shared surface-perimeter route across the
    #     corridor (the path the blue+waste legs used to BOTH take, stacked) to the relocated DV-01 —
    #     which now SPLITS in the rear corridor, collapsing the old pair of parallel runs into one.
    sz    = cp.SUCT_SURF_Z + 30                   # 235 — surface perimeter lane
    xdrop = ov.RAIL_X_R - 17                      # 4632 — turn DOWN the wall clear of the IBC hanger
    # UNDER-WALKWAY RIBBON (lane 3): SV-01 → down the wall → −Yd along the ribbon → grate slot
    # → across the corridor to DV-01's IN port.
    # Drop SV-01 straight down the wall to a LOW strip level and run under the walkway beams (like the
    # other three lines).  On the corridor side it comes back DOWN just past the cantilever (like the
    # sump), runs under the grate to DV-01's Yd, then rises into DV-01's IN port.
    # At the pinhole-wall end the filtered line mirrors the grey (DV-02→IBC-4): from SV-01 it hops +X at
    # Z1010 OVER the inner beam to its own lane X, then DROPS straight down into the ribbon lane — turning
    # north (90° at the bottom) with NO under-walkway crossing.  Ribbon + DV-01 corridor end are unchanged.
    blane = cp.RIBBON_LANE_X[3]
    _sv_dv = ([sv_pout,                                                        # leave SV-01's +X female adapter
          (svx + 50, sv_y, svz),                                               # +X out (dog-leg)
          (blane, sv_y, svz),                                                  # +X at Z1010 OVER the inner beam to the lane X (over the walkway, not under)
          (blane, DROP_YD, svz)]                                                     # −Yd to the ribbon near-rim Yd (still Z1010) — top of the drop
         + cp.ribbon_run(3, (DCX, DCY, cp.RIBBON_Z), (blane, DROP_YD, svz), up_yd=cp.RIBBON_YD_DOWN)[::-1][1:]  # FLUSH entry on the corridor end (no dip) + under-walkway ribbon (lane 3)
         + [dv_in_pe])[::-1]                                                            # rise straight up into the bottom-port male adapter
    pipe("SV-01 -> DV-01 (single filtered line)", _sv_dv, draw.C_IBC_BROWN)
    # 5. DV-01 RECYCLE (run+, +X) → IBC-3 BUFFER tote — the recycle loop's buffer; P-02 pulls from IBC-3.
    #    Blue is fill-only fresh water, so the filtered recycle stays isolated in IBC-3.  Brown-circuit color:
    #    it carries filtered USED water, even though it climbs the far board beside IBC-4.
    r_ex = 4748                                          # corridor crossing X, just −X of DV-01 (clear of the tap 4880 + pump column 4934) and 1in-clear of the IBC-3 draw riser (X4790)
    rc_x = ma_rc_mouth[0] + 2 * rp + 1                   # recycle riser X: the 1/2in elbow clears the male adapter's socket
    _rec0 = len(p)                                        # capture the recycle-leg elements _cap_inflow is about to append (part='recycle')
    recycle_cap = cp._cap_inflow(p, "DV-01 recycle -> IBC-3 top cap", ib.BROWN_IBC_Y,
        [dv_rc_pe,                                       # out of the +X recycle port's male adapter (z235)
         (rc_x, DCY, DCZ),                               # +X OUT of the port — 90° #1 clear of the adapter socket
         (rc_x, cp.SB_RISER_YD_FAR, DCZ),                # +Yd onto the FAR support-board riser plane (#29)
         (rc_x, cp.SB_RISER_YD_FAR, cp.STACK_IN_Z),      # RISE up the board face to the cap-inflow crossing level
         (r_ex, cp.SB_RISER_YD_FAR, cp.STACK_IN_Z)],     # −X along the far board, then −Yd across the corridor into IBC-3
        draw.C_IBC_BROWN, split=ibc3_cap_split)
    recycle_elems = list(p[_rec0:])                      # the DV-01 recycle→IBC-3 pieces, captured by identity (material names leak across pipes — don't match by substring)
    # 6. DV-01 WASTE (branch, z+) → the shared IBC-4 merge tee's z− branch (DV-02's waste also lands here,
    #    on the tee run, so the two legs make ONE tote entry).
    mx, my, mz = cp.MERGE4
    waste_pipe = cp.pvc_run("DV-01 -> IBC-4 merge",
         [dv_ws_pe, (ma_ws_mouth[0] - cp.EL_H - 2, DCY, DCZ),   # −X out of the waste port's male adapter
          (ma_ws_mouth[0] - cp.EL_H - 2, cp.DV01_WASTE_YD, DCZ),  # −Yd to the waste lane
          (mx, my, mz)], rp, color=draw.C_PIPE_WASTE)    # +X STRAIGHT across the corridor on the mouth-spine lane (shared with the
          #   ACC-01 Blue outlet 35mm below), clipped to the mouth spine, through the rear panel, into the low merge tee's −X branch
    waste_pipe += "\n" + cp.check_valve("CV-2 (DV-01 reject, one-way into the IBC-4 merge)", mx - cp.MERGE_CV_DX, my, mz, "x")
    p.append(waste_pipe)
    if part == "all":
        return "\n".join(p)
    # Part slices for the construction build-sequence, matched by ELEMENT IDENTITY (a pipe's material
    # name is shared/leaked across every same-color pipe, so substring matching over-selects — see
    # recycle_elems capture above).  recycle+waste+brown_ribbon+skid == all in BOTH P-02 modes:
    #   • P-02 on wall  (Phase-1): brown_full is in `p`; split into brown_ribbon (→3.2) + brown_rise (→skid).
    #   • P-02 on corridor (Phase-2): no wall suction — brown_ribbon is empty, recycle+waste+skid == all.
    if part == "recycle":     # with ibc3_cap_split, less the IBC-3 cap end (part="ibc3-cap", installed with the tote)
        return "\n".join(x for x in recycle_elems if not (ibc3_cap_split and any(x is c for c in recycle_cap)))
    if part == "ibc3-cap":
        return "\n".join(recycle_cap)
    if part == "waste":
        return waste_pipe
    if part == "brown_ribbon":
        return "" if p02_on_corridor else brown_ribbon_pipe
    if part == "skid":
        drop = set(recycle_elems) | {waste_pipe} | (set() if p02_on_corridor else {brown_full_pipe})
        keep = [x for x in p if x not in drop]
        return "\n".join(keep + ([] if p02_on_corridor else [brown_rise_pipe]))
    return "\n".join(p)


DIST_BLOCK_Z = cp.PANEL_TOP_Z + 150   # Cct-C busbar center: on the rear panel's FRONT face above the pump shirt (top Z1900),
#   facing the operator; its cables run down the shirt/rear-panel chase
DIST_BLOCK_X = cp.BACK_X - 24          # busbar center X (48 deep off the rear panel's front face)


def dist_block_box():
    """(x0, y0, z0, dx, dy, dz) of the Cct-C 12V distribution block on the rear panel's front face: it spans
    every cable lane leaving its bottom face (the bus drop at the corridor center + the S-05 / S-03 line leads)."""
    ys = [cp.CTR_Y] + [cp.DSW_LINE_YD[k] for k in ("P-05", "P-03")]
    y0, y1 = min(ys) - 25, max(ys) + 12
    return DIST_BLOCK_X - 24, y0, DIST_BLOCK_Z - 45, 48, y1 - y0, 90
P04_DROP_X = ov.PWP_PANEL_X0 + 20       # P-04's Cct-C2 branch drops at the skid backing's pinhole-side edge, clear of the filters
P04_BODY_X = ov.PWP_FILTER_X1 + 30      # P-04 body-center X on the filter skid
TAP_YD = ov.PROC_TRAY_YD_NEAR - 11     # 69 — blue trunk / TAP-01 / BV-04 lane: butts the tray near rim (Yd80)
BV04_Z = 1010                          # BV-04 (TAP-01 isolation) center Z


def tap01_supply():
    """Blue supply trunk along the pinhole wall → spray-bar tap (BV-05) + TAP-01 chem tap (BV-04).
    Based on overview.skp's spray_bar_plumbing, but the wall trunk runs at the TRAY-RIM edge (Yd69,
    butted to the near rim) so it tucks UNDER the triangular near-walkway cantilever brackets — the
    Yd12-against-the-wall path ran straight through the bracket plates/bolts.  BV-04/BV-05 off-panel."""
    yd, fz = TAP_YD, ov.SPRAY_BAR_FEED_Z   # butt the tray near rim (Yd80), under the triangle
    pr, tr = ov.PUMP_PIPE_OD / 2, ov.TAP_PIPE_OD / 2
    bvx = ov.BV05_X         # BV-05 / BV-06 riser — 150mm −X of the pinhole centerline, clear of the tray-sump suction
    p = []
    # UNDER-WALKWAY RIBBON (lane 1): the corridor blue trunk (dropped clear of the FP rail at X4670, Yd~1132,
    # z60) rises to FLUSH in the tray-edge slot, crosses the notched outer beam, runs −Yd along the ribbon to
    # the outside-rim strip, where the wall trunk continues.  (Moved from lane 2 → lane 1: the middle two lanes
    # swapped so the blue TAP-01 trunk and the brown tray-sump alternate, and the blue/brown no longer cross.)
    p.append(cp.pvc_run("Blue trunk: corridor -> ribbon -> outside-rim strip",
        [(cp.BLUE_TRUNK_HANDOFF_X, cp.GAP_CORR_Y, cp.BLUE_TRUNK_HANDOFF_Z)] +   # picks up the corridor trunk's drop so the corner gets its elbow
        cp.ribbon_run(1, (cp.BLUE_TRUNK_HANDOFF_X, cp.GAP_CORR_Y, cp.RIBBON_Z), (cp.BLUE_TRUNK_LANE_X, yd, fz), up_yd=cp.RIBBON_YD_DOWN, lane_x=cp.BLUE_TRUNK_LANE_X)
        + [(cp.BLUE_TRUNK_LANE_X - 50, yd, fz)], pr, color=draw.C_BLUE))   # hands off 50mm along the wall leg so the corner gets its elbow  # FLUSH entry; nudged +X toward the brown lane (lane_x) — STRAIGHT back (no U)
    p.append(cp.pvc_run("Blue Supply Trunk (1/2in PVC)",   # along the wall from the ribbon, elbow up into TAP-01
        [(cp.BLUE_TRUNK_LANE_X - 50, yd, fz), (ov.TAP_X, yd, fz), (ov.TAP_X, yd, fz + 50)], pr, color=draw.C_BLUE))
    # BV-05 3W SELECTOR (fresh ↔ recycled → spray bar) — relocated FORWARD (Yd) + UP (Z) onto a bracket off
    # the pinhole wall, close to the spray-bar pole-top feed (2420,633,1303) so the delivery coil is short.
    #   run = fresh (−Yd, up from the trunk) ↔ spray (+Yd, to the coil); branch = recycled IN (+X, from ACC-02).
    b5x, b5y, b5z = bvx, yd, ov.BV05_Z                 # ON the pinhole wall (Yd69); DROPPED so it + its routing clear the pinhole assembly (Z1024-1364, aperture Z1194)
    dvt = cp.DV_REACH                          # diverter port-tip reach
    p.append(cp.diverter("3W-BV-05 (Blue/Brown selector)", b5x, b5y, b5z, run="z", branch="x+", handle="y+", color=draw.C_VALVE))
    # Fresh supply: tap the trunk, rise straight into the −Z fresh port
    p.append(cp.pvc_run("BV-05 fresh supply (trunk -> selector)",
        [(b5x, b5y, fz),                              # tap the blue trunk (Yd69, Z41)
         (b5x, b5y, b5z - dvt)], pr, color=draw.C_BLUE))  # UP into the −Z fresh port
    # Spray delivery: BV-05 +Z selected port → BV-06 (2-way ON/OFF, WALL-MOUNTED just above the
    # selector — a fixed mount, not on the moving spray-bar pole) → coiled hose forward to the beam.
    hose_out = (b5x, b5y + 4 * pr, 1000)              # elbow at the riser top turns +Yd (off the wall); the coiled hose barbs into its outlet
    p.append(draw.ruby_mixed_pipe_run("BV-05 -> BV-06 (up the pinhole wall)",
        [(b5x, b5y, b5z + dvt),                        # off the BV-05 +Z selected port
         (b5x, b5y, 1000),                             # MIXED (Blue or Brown per BV-05) — UP the pinhole wall to BV-06 (stays below the pinhole Z1024)
         hose_out], pr))
    p.append(cp.ball_valve("BV-06 (spray on/off)", b5x, b5y, ov.BV06_Z, "z", hdir="+y"))   # 2-way ON/OFF — WALL-mounted, reach height
    p.append(draw.ruby_coil_cord("Spray-bar supply hose (BV-06 -> spray bar, coiled)",
        [hose_out,                                     # out of the riser-top elbow
         (2380, 480, 720),                             # FORWARD-low to the pole area (below the pinhole Z1024)
         (2410, 660, 440),                             # LONG service loop — droop down for slack (forward of the pinhole)
         (2420, 633, 1303)], r=7, color=draw.C_PIPE_FRESH, color2=draw.C_PIPE_RECYCLE))    # MIXED stripe — UP alongside the pole to the pole-top feed
    # TAP-01 chem branch (3/4in) up over the shelf + BV-04 isolation (overview path)
    p.append(cp.pvc_run("TAP-01 Branch (3/4in)",
        [(ov.TAP_X, yd, fz + 50), (ov.TAP_X, yd, ov.SHELF_STOW_TOP_Z),
         (ov.TAP_X, yd + 100, ov.SHELF_STOW_TOP_Z), (ov.TAP_X, yd + 100, ov.TAP_Z)], tr, color=draw.C_BLUE))
    p.append(cp.ball_valve("BV-04 (chem tap isolation)", ov.TAP_X, yd, BV04_Z, "z", close_dir=-1))   # closes toward −X, away from the deployed chem shelf
    # WALL-STANDOFF P-clips — the blue supply trunk + the TAP-01/BV-05 risers run below the ply panel
    # (Z<920) along the BARE pinhole wall at Yd69; they clamp to the wall (Yd0) on ~55mm standoff blocks.
    for tx in TRUNK_CLIP_XS:                                  # Blue Supply Trunk (horizontal, Z=fz): band ⊥ the pipe
        p.append(wall_clip(tx, int(fz), yd, False, pr))
    for tz in (250, 550, 850, 1150):                         # TAP-01 riser (vertical, X=TAP_X): thin-Z band, ~300mm
        p.append(wall_clip(ov.TAP_X, tz, yd, True, tr))
    for bz in (250, 500, ov.BV06_Z - cp.VALVE_CLIP_OFF_H):   # BV-05 fresh-supply riser (vertical, X=bvx); top clip clear of BV-06
        p.append(wall_clip(bvx, bz, yd, True, pr))
    return "\n".join(p)


def solar_rest_rails():
    """Two timber rest rails on the filter-skid ply backing: the stowed solar panels (transport) lean against them, not
    the skid pipes. Each is a 2×4 on edge screwed straight to the ply, its face at SOLAR_REST_FACE_YD."""
    from tbs_constants import (SOLAR_STOW_X0, SOLAR_PANEL_L, SOLAR_REST_RAIL_Z, SOLAR_REST_RAIL_T,
                               SOLAR_REST_RAIL_H, SOLAR_REST_FACE_YD, SOLAR_REST_RAIL_OVER, SOLAR_REST_LOW_X0)
    t = ov.EQPANEL_T
    x0, x1 = SOLAR_STOW_X0 - SOLAR_REST_RAIL_OVER, SOLAR_STOW_X0 + SOLAR_PANEL_L + SOLAR_REST_RAIL_OVER
    y_rail = SOLAR_REST_FACE_YD - SOLAR_REST_RAIL_T
    p = []
    for zc in SOLAR_REST_RAIL_Z:
        z0 = zc - SOLAR_REST_RAIL_H / 2
        xa = SOLAR_REST_LOW_X0                                        # stops short of the skid risers at X2960 / X3196
        p.append(draw.ruby_box("Solar rest rail (2x4)", xa, y_rail, z0, x1 - xa, SOLAR_REST_RAIL_T, SOLAR_REST_RAIL_H, color=draw.C_PLY))
    return "\n".join(p)


def backing():
    """18mm exterior-grade ply (BC/ACX) backing for the whole wall sub-loop — secured to the
    container wall; the pump, filters and valves mount on it and the pipes clamp to it for support
    (so the sub-loop installs as one panel, mirroring the corridor rear panel).  Dry mounting
    backboard — exterior grade, NOT marine (no water-immersion load)."""
    # extents single-sourced from PWP_PANEL_* (= the plywood cut-sheet backing)
    x0, x1, z0, t = ov.PWP_PANEL_X0, ov.PWP_PANEL_X1, ov.PWP_PANEL_Z0, ov.EQPANEL_T
    return draw.ruby_box("Wall backing (18mm ply)", x0, 0, z0, x1 - x0, t, ov.PWP_PANEL_H, color=draw.C_PLY)


def person():
    # 1.75m scale figure standing ON the near walkway, FACING the IBC totes (+X):
    # depth (front-back) along X, shoulders along Yd.
    px, py = 3050, 200          # on the near walkway deck — nudged out so the back clears the ply
    z = DECK_Z
    pp = []
    pp.append(draw.ruby_box("Person legs", px - 100, py - 80, z, 200, 160, 850, color=C_PERSON, alpha=0.28))
    pp.append(draw.ruby_box("Person torso", px - 90, py - 150, z + 850, 180, 300, 600, color=C_PERSON, alpha=0.28))
    pp.append(draw.ruby_cylinder("Person head (scale 1.75m)", px, py, z + 1450, 100, 230, color=C_PERSON, alpha=0.32))
    return "\n".join(pp)


def right_walkway():
    """Partial view of the RIGHT walkway (runs in Yd across the container at X≈4329-4629)
    — only the slice within the limited depth (Yd0..VIEW_DEPTH), for spatial context where
    it passes the wet-end's IBC end."""
    return draw.ruby_box("Right walkway (partial)", ov.WALKWAY_RIGHT_X, 0, DECK_Z - 15,
                       ov.WALKWAY_RIGHT_W, VIEW_DEPTH, 15, color=draw.C_WALKWAY, alpha=0.9)


# ── "Labeled" scene callouts (point-anchored on the kit; instance-anchored on pinhole/elec) ──
_FILT_FCY = ov.PWP_FILTER_YD               # 147 — filter body center Yd
_FILT_CZ  = ov.PWP_FILTER_TOP_Z - ov.BB_H / 2    # 2023 — Big-Blue filter body center Z
# Phase-2 skid row (P-04 · SV-02 · DV-02, under the filters) — single-sourced for skid_row/plumbing/labels
SROW_YD, SROW_Z0 = PROC_TRAY_PICKUP_YD, ov.PWP_SROW_Z0   # Yd104 — the skid-row lane (surface-mounted on the ply), straight above the sump pickup
SKID_FACE_YD = 18                          # skid-panel ply front face
SKID_CLIP_YD = SKID_FACE_YD + cp.CLIP_SHIM + cp.RP   # 46.5 — skid riser/run plane: one clip block off the ply (= the F3→SV-01 wall lane)
SV01_Y = SKID_CLIP_YD + 75                         # SV-01 valve lane: 75mm forward of the wall lane (cup access)
DROP_YD = SKID_CLIP_YD + 2 * cp.RP + 1.5     # 69 — the three corridor drops (SV-01→DV-01, DV-02 waste, P-02→ACC-02):
#   just clear of the skid lane, still inside the tray near-rim strip (rim Yd80)
EDGE_CLIP_FOOT = 2 * (ov.PWP_PANEL_X1 - cp.RIBBON_LANE_X[0])   # 34 — the lane-0 drop clip block ends flush with the ply edge
# ── Panel reorg (2026-08-04): declutter the skid so the lane-1 brown rises up the wall and runs the panel
#    bottom to ACC-02 (like lanes 3 & 4).  Component X/Z decoupled from the shared filter/pump constants. ──
PANEL_X0, PANEL_X1, PANEL_Z0 = ov.PWP_PANEL_X0, ov.PWP_PANEL_X1, ov.PWP_PANEL_Z0   # 18mm-ply extents (single-sourced)


# Blue-trunk wall clips sit midway between the near-walkway cantilever stations (one per rib bay), so no clip
# block lands on a cantilever wall plate.
_CANT_X0 = ov.WALKWAY_LEFT_X + ov.WALKWAY_W                     # stations at _CANT_X0 + RIB/2 + k*RIB
TRUNK_CLIP_XS = tuple(x for x in (_CANT_X0 + k * ov.CONTAINER_RIB_SPACING for k in range(12)) if ov.TAP_X + 40 <= x <= cp.BLUE_TRUNK_LANE_X - 90)   # off the end elbows


def wall_clip(x, z, pipe_y, vertical, rp):
    """A pinhole-wall P-clip: ONE rule — on the skid ply where the clip lands inside the panel, else on
    the bare container wall (the few runs outside the panel: Blue trunk, TAP-01, BV-05, the sump start)."""
    on_ply = PANEL_X0 + 20 <= x <= PANEL_X1 - 20 and PANEL_Z0 + 20 <= z <= PANEL_Z0 + ov.PWP_PANEL_H - 20
    kind = ("Skid riser P-clip" if vertical else "Skid pipe P-clip") if on_ply else \
           ("Wall-standoff riser P-clip" if vertical else "Wall-standoff pipe P-clip")
    return cp.clip_on_block(kind, x, z, SKID_FACE_YD if on_ply else 0, pipe_y, vertical, rp=rp)
ACC2_X  = ov.PWP_ACC2_X                          # 3857 — panel center + 180 toward the IBCs (clears SV-02)
ACC2_Z0 = ov.PWP_ACC2_Z0                         # ACC-02 base (Z970 — clear of the stowed solar panels)
SV01_DROP_DX = 95                                  # F3 wall drop −X of SV-01: clear of the −X reducing adapter's socket (−65)
SV01_X  = ov.PWP_SV01_X                            # 4250 — SV-01: 300mm left toward F-3, then 300mm back toward the IBC totes
SV01_CZ = ov.PWP_SV01_Z                            # 1610 — valve center = filtered-line in-line height (single-sourced)
SV01_ZB = SV01_CZ - 35                            # 1575 — sample-valve base (valve center − h/2)
LABEL_POINTS = [  # (x, y, z, text, leader dx,dy,dz) — (x,y,z) is the arrow TIP = component CENTER
    # ── pinhole-wall FILTER sub-loop (leaders point +Yd, out toward the operator) ──
    (ACC2_X, ov.PWP_FILTER_YD, ACC2_Z0 + 87, "ACC-02\n(recycle spray)", 0, 470, 330),   # relocated to panel center-bottom
    (3300, _FILT_FCY, _FILT_CZ, "F1 (5um)",   0, 560, 215),
    (3638, _FILT_FCY, _FILT_CZ, "F2 (KDF-55)", 0, 560, 215),
    (3976, _FILT_FCY, _FILT_CZ, "F3 (GAC)",    0, 560, 215),
    (SV01_X, 110, SV01_CZ, "SV-01\n(sample)", -430, 430, 250),   # relocated under DV-02, raised
    (DV01_CX, DV01_CY, DV01_CZ, "DV-01\n(3-way)",  -700, 0, 650),   # relocated to the corridor mouth (see kit())
    ((cp.MOUTH_SPINE_X[0] + cp.MOUTH_SPINE_X[1]) / 2, cp.MOUTH_SPINE_YD0 + cp.EQT / 2, 60, "Mouth spine", -900, 0, -40),   # low on the board, under the two mouth crossings
    # ── plywood boards (tip on the board's open face) ──
    ((ov.PWP_PANEL_X0 + ov.PWP_PANEL_X1) / 2, SKID_FACE_YD, ov.PWP_PANEL_Z0 + 120, "Wall backing\n(filter skid)", 0, 500, -150),   # low strip, under the skid row
    (cp.BACK_X, cp.YD_NEAR + cp.S + cp.YW_CUT / 2, cp.PANEL_TOP_Z + 150, "Rear panel", -700, 0, 350),   # above the pump shirt, the panel's only open face
    (cp.SHIRT_X, cp.YD_NEAR + cp.S + 20, (cp.SHIRT_Z0 + cp.PANEL_TOP_Z) / 2, "Pump-mount shirt", -900, 0, 0),   # near edge, beside the pump column
    ((cp.BACK_X + cp.SPINE_X_END) / 2, cp.SPINE_FACE_NEAR, (cp.SPINE_Z0 + cp.SPINE_Z1) / 2, "Drain-riser\nupper spine", 300, 0, 450),
    ((cp.LOW_SPINE_X[0] + cp.LOW_SPINE_X[1]) / 2, cp.LOW_SPINE_YD0, sum(cp.LOW_SPINE_Z) / 2, "Drain-riser\nlower spine", 300, 0, 400),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_NEAR + cp.EQT, sum(cp.SB_NEAR_Z) / 2, "Pump-run board\n(near)", -700, 0, -250),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_NEAR + cp.EQT, sum(cp.SB_NEAR_UP_Z) / 2, "Pump-run board\n(near-upper)", -700, 0, 250),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_FAR - cp.EQT, sum(cp.SB_FAR_Z) / 2, "Pump-run board\n(far)", -800, 0, -200),
    (cp.SB_BX0 + cp.BW_CUT / 2, cp.YD_FAR - cp.EQT, sum(cp.SB_FAR_UP_Z) / 2, "Pump-run board\n(far-upper)", -800, 0, 300),
    # ── steel L-brackets (tip on the bracket) ──
    (cp.BACK_X + cp.EQT + STEEL_ANGLE_LEG / 2, cp.YD_NEAR + cp.S + STEEL_ANGLE_T / 2, cp.SHIRT_CLEAT_Z[0] + cp.SHIRT_CLEAT_H / 2, "Rear-panel L-bracket\n(RP1-3, x6)", 300, 0, -400),
    (cp.SB_X0 + STEEL_ANGLE_LEG / 2, cp.YD_NEAR - STEEL_ANGLE_T / 2, cp.SB_NEAR_Z[0] + 35, "Support L-bracket\n(SP1/SP2, x16)", -600, 0, -300),
    # ── Phase-2 skid row under the filters (P-04 · SV-02 · DV-02, relocated from the corridor) — leaders +Yd ──
    (ov.PWP_FILTER_X1, SROW_YD, SROW_Z0 + cp.PVB_H / 2, "P-04\n(tray drain)", 0, 470, -180),
    (ov.PWP_FILTER_X2, SROW_YD, SROW_Z0 + 162, "SV-02\n(sample)", 0, 470, -120),
    (ov.PWP_FILTER_X3, SROW_YD, SROW_Z0 + 162, "DV-02 (3-way)", 0, 470, -180),
    # ── corridor plumbing panel: single-column pumps + ACCs (leaders point −X, out the mouth) ──
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-01"] + cp.PVB_H / 2, "P-01 (Blue supply)", -700, 0, -150),
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-04"] + cp.PVB_H / 2, "P-02 (recycle pump)", -800, 0, -150),   # relocated into P-04's vacated slot
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-05"] + cp.PVB_H / 2, "P-05 (Brown drain)", -900, 0,  150),
    (cp.PXC, cp.CTR_Y, cp.PSTACK["P-03"] + cp.PVB_H / 2, "P-03 (Waste drain)", -1000, 0, 150),
    (cp.PXC, cp.CTR_Y, cp.ACC_Z0 + ACC_BODY_H / 2, "ACC-01\n(accumulator)", -700, 0, 250),   # + acc_h/2 (body 174)
    (DIST_BLOCK_X, cp.CTR_Y, DIST_BLOCK_Z, "12V DIST BLOCK\n(Cct C)", 300, 0, 400),   # rear-of-panel Circuit-C distribution block (behind the pump column; feed lands here, bus fans out to the pumps)
    # ── ball valves (in-panel pump-suction isolation; BV-01/02 on the BACK-of-panel risers) ──
    (cp.FRONT_X + 221, cp.VALVE_STANDOFF_YD, cp.BV01_Z, "BV-01", -600, 0, 250),   # tip = BV-01 valve center, on its stand-off lane
    (cp.BV_FWD_X, cp.BV02_YD, cp.BV02_Z, "BV-02", -350, 0, 200),   # tip = BV-02 valve center (walkway-edge loop); text on the −X operator side
    (cp.IBC3_TEE[0], cp.VALVE_STANDOFF_YD, cp.BV03_Z, "BV-03", -600, 0, 250),   # tip = BV-03 valve center, on its stand-off jog
    (cp.BV_FWD_X, cp.BV02_YD, cp.BV07_Z, "BV-07", -350, 0, 150),    # tip = BV-07 valve center (walkway-edge loop); text on the −X operator side
    (cp.IBC3_DRAW_X, cp.IBC3_TEE[1], cp.BV14_Z, "BV-14\n(IBC-3 draw)", -450, 0, -350),
    (cp.BV15_X, cp.BV02_YD, cp.X4_WRAP_Z, "BV-15\n(IBC-4 draw)", -500, 0, 250),
    # ── Blue valve station (one plane, far-upper board) — leaders −X out the mouth, staggered in Z ──
    (cp.STN_X["fill IBC-1"], cp.STN_FILL_YD, cp.STN_VALVE_ZS["fill IBC-1"], "BV-16\n(IBC-1 fill)", -600, 0, -250),
    (cp.STN_X["fill IBC-2"], cp.STN_FILL_YD, cp.STN_VALVE_ZS["fill IBC-2"], "BV-17\n(IBC-2 fill)", -750, 0, -80),
    (cp.STN_X["draw IBC-1"], cp.STN_DRAW_YD, cp.STN_VALVE_ZS["draw IBC-1"], "BV-12\n(IBC-1 draw)", -500, 0, 120),
    (cp.STN_X["draw IBC-2"], cp.STN_DRAW_YD, cp.STN_VALVE_ZS["draw IBC-2"], "BV-13\n(IBC-2 draw)", -850, 0, 300),
    (cp.DSW_X + cp.DSW_W / 2, cp.YD_NEAR + cp.EQT + cp.DSW_D, cp.DSW_Z0["P-05"] + cp.DSW_H / 2, "S-05\n(P-05 drain sw)", -450, 0, -150),
    (cp.DSW_X + cp.DSW_W / 2, cp.YD_NEAR + cp.EQT + cp.DSW_D, cp.DSW_Z0["P-03"] + cp.DSW_H / 2, "S-03\n(P-03 drain sw)", -450, 0, 150),
    # ── per-tank anti-siphon check valves ──
    (ov.C_LEN - 200, cp.X1_TEE_Y, cp.X1_TEE_Z, "CV-1\n(X1 fill)", -600, 300, 0),   # only CV-1 — pumps' integral checks cover the returns
    # ── end-wall bulkhead ports (tip at the port-body center, 30mm in from the wall) ──
    (cp.XPORT_CAP_X, cp.X1_TEE_Y, cp.X1_TEE_Z, "X1\n(fresh fill)", -550, 250, 0),
    (cp.XPORT_CAP_X, cp.COL_R, cp.EXT_DRAIN_3_H, "X3\n(brown drain out)", -550, 0, -250),   # tip = the X3 end-wall port, stacked under X4
    (cp.XPORT_CAP_X, cp.COL_R, cp.EXT_DRAIN_4_H, "X4\n(waste drain out)", -550, 0, 250),
    (ov.BV05_X, ov.PROC_TRAY_YD_NEAR - 11, ov.BV05_Z, "3W-BV-05\n(Blue/Brown selector)", 0, 380, 250),   # the wall-mounted spray-bar source selector
    (ov.BV05_X, ov.PROC_TRAY_YD_NEAR - 11, ov.BV06_Z, "BV-06\n(spray on/off)", 0, 300, 200),   # the 2-way on/off, WALL-mounted above the selector
]
# Off-panel / context labels — shown ONLY in the full "Labeled" scene (Labels Context tag), kept
# OUT of the "Plumbing (labeled)" scene so their leaders don't clutter the plumbing view.
LABEL_CONTEXT_POINTS = [
    (ov.TAP_X, TAP_YD + 100, ov.TAP_Z, "TAP-01\n(chem tap)", 0, 450, 300),   # tip = the tap outlet
    (ov.TAP_X, TAP_YD, BV04_Z, "BV-04", -450, 0, 250),   # tip = BV-04 valve center
    (cp.IBC3_DOSE_HOLE[0], cp.IBC3_DOSE_HOLE[1], cp.IBC3_DOSE_HOLE[2] + 13, "IBC-3 citric-acid\ndosing plug", -450, -300, 250),
]
LABEL_INSTANCES = [
    ("Pinhole Assembly", "PINHOLE\n(optical ref)", 0, 700, 350),
    ("Other pinhole-wall equipment", "ELECTRICAL\n(panel/inverter/batteries)", 0, 850, 500),
    ("IBC Tanks (full)", "IBCs\n(space NOT available)", -300, 900, 300),
]


def labels_ruby():
    rows = []
    for x, y, z, text, dx, dy, dz in LABEL_POINTS:
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)},{draw.mm(y)},{draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    for x, y, z, text, dx, dy, dz in LABEL_CONTEXT_POINTS:   # off-panel labels → Labels Context tag
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)},{draw.mm(y)},{draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels Context"] rescue nil')
    for name, text, dx, dy, dz in LABEL_INSTANCES:
        rows.append(
            f'inst = entities.grep(Sketchup::ComponentInstance).find {{ |i| i.name == "{name}" }}\n'
            f'if inst\n'
            f'  bb = inst.bounds\n'
            f'  anc = Geom::Point3d.new(bb.center.x, bb.min.y, bb.center.z)\n'
            f'  txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'  txt.layer = model.layers["Labels Context"] rescue nil\n'   # context labels (PINHOLE/ELEC/IBC) — full scene only
            f'end')
    return '\n'.join(rows)


def panel_power(include_switch=True, part="all"):
    """Circuit-C power + cabling to the TWO plumbing panels ONLY (no other electrical shown).
    Routed to NEVER cross a pipe (plumbing-skill rule): the corridor run lives in the CHASE
    between the pump-mount shirt and the rear panel — a clear vertical channel behind the pump
    bodies. Ceiling feed → master switch + 12V distribution block in the chase → vertical bus
    down the chase → short back-taps to each pump (behind the body). One branch runs along the
    ceiling (in the tote-free corridor lane) to the Pinhole-Wall panel → P-02.

    part="corridor" = everything EXCEPT the final EP drop (the dist block, bus, pump taps, P-02
    branch + the ceiling feed run STOPPING at the pinhole-wall trunk above the EP) — the
    construction model installs this in Phase 1, wired to the pinhole wall. part="ep_link" = just
    the EP-drop segment (+ master switch), connected in Phase 4. "all" (default) = the original
    single feed run + everything, byte-identical."""
    do_corr = part in ("all", "corridor")
    do_link = part in ("all", "ep_link")
    from tbs_constants import C_CCT_C1
    import generate_electrical_model as em
    PWR = C_CCT_C1                                  # Cct-C color (magenta) — matches fuse C; distinct from every water color
    cr = 4                                          # thin 16 AWG conductor (was 7 — too fat; crowded the fuse-D feed + battery − riser)
    p = []
    TY, TZ = em.CCT_TRUNK_YD["C1"], em.TRUNK_Z      # pinhole-wall ceiling trunking line — the Cct C lane of electrical.skp's trunk
    ptop = cp.PSTACK['P-03'] + cp.PVB_H              # 1920 — top of the pump column
    BKX = (cp.SHIRT_X + cp.EQT + cp.BACK_X) / 2       # bus lane: the middle of the shirt / rear-panel chase
    by  = cp.CTR_Y                                    # 1181 — corridor center (tote-free, between back uprights)
    fr = ov.BB_OD / 2
    pwr_edge_x = P04_DROP_X
    p04_body_x = P04_BODY_X
    epx = 1979                                       # EP fuse-block C X (electrical.skp)
    swx = epx + 200                                  # 2179 — master switch 200mm toward the IBC end (clear of the EP kit)
    z_lo = cp.PSTACK['P-01'] + 90                     # 705  — lowest pump tap
    z_hi = cp.PSTACK['P-03'] + 90                     # 1830 — highest pump tap
    zc   = DIST_BLOCK_Z
    # ── MASTER SWITCH on the ELECTRICAL PANEL — one cutoff upstream of EVERYTHING (avoids a
    #    corridor switch + its through-panel wiring; puts BOTH P-02 and the corridor pumps
    #    downstream of it).  Red disconnect lever like the DV handles. ──
    if include_switch:   # standalone: draw the REAL EP master switch (owned by em) + feed off it
        import generate_electrical_model as em
        if do_link:
            p.append(em.master_switch())
        fx, fy, fz = em.MASTER_SW_POS
    else:                # EP present (overview + water): feed off the EP panel's OWN master switch, ON the panel
        import generate_electrical_model as em
        fx, fy, fz = em.MASTER_SW_POS
    # ── feed: EP master switch → Yd20 ceiling trunk (per electrical.skp, clear of the center
    #    LEDs) → down to the corridor 12V DISTRIBUTION BLOCK.  Split at index 2 = (fx,TY,TZ), the
    #    pinhole-wall ceiling trunk above the EP: corridor side (Phase 1) vs EP drop (Phase 4). ──
    # The busbar sits on the rear panel's FRONT face above the pump shirt, facing the corridor.  The feed crosses at
    # the ceiling, passes UNDER the frame's top ring rail at the busbar Yd, and drops straight onto the busbar top.
    cx_clear = DIST_BLOCK_X                           # drop lane: over the busbar, just −X of the rear uprights (5104+)
    urz      = cp.TOP_Z - ov.IBC_FRAME_RHS - 60       # 2185 — under the top ring rail (bottom 2245), above the panel/pumps
    # The X4 waste pickup (P-03 suction) crosses the back of the panel at Z1700 on the spine lane (Yd1167-1188),
    # right through the BKX/by cable drop: the feed + bus jog +Yd around it, between that pipe and the spine face (Yd1206).
    x4z = cp.X4_WRAP_Z
    jog_yd = cp.IBC4_DRAW_YD - cp.RP - 8              # the bus passes the X4 leg on its −Yd side (the S-05 / S-03 lines hold the +Yd side)
    def _jog(top, bot):                               # a vertical drop at (BKX, by) from top to bot, dog-legged around the X4 leg if it is in the way
        hit = bot < x4z < top and abs(by - cp.IBC4_DRAW_YD) < cp.RP + 8
        return [(BKX, by, x4z + 40), (BKX, jog_yd, x4z + 40), (BKX, jog_yd, x4z - 40), (BKX, by, x4z - 40)] if hit else []
    head = [(fx, fy, fz), (fx, em.C_FEED_YD, fz), (em.C_FEED_X, em.C_FEED_YD, fz),
            *em.riser_points(em.C_FEED_X, em.C_FEED_YD, "C1", em.C_FEED_JZ)]   # straight back off the switch LOAD terminal through its fascia hole to Yd60 (behind the C1/C2 line lane at Yd75), jog −X, up through the IP65 box top and the wall riser into the ceiling trunk
    nh = len(head)
    feed = head + [(pwr_edge_x, TY, TZ),
            (cx_clear, TY, TZ), (cx_clear, by, TZ), (cx_clear, by, urz),   # along the trunk to the clear drop lane, +Yd to the block Yd, DROP to under the rail
            (cx_clear, by, zc + 45)]                       # straight down the chase onto the busbar top
    if part == "all":
        p.append(draw.ruby_pipe_run("Cct C feed (EP master sw -> corridor dist block)", feed, cr, color=PWR))
    else:
        mid = ((feed[nh - 1][0] + feed[nh][0]) / 2, TY, TZ)     # hand off mid-span on the ceiling, not at the corner (no butt corner)
        if do_link:
            p.append(draw.ruby_pipe_run("Cct C feed (EP master sw -> pinhole-wall ceiling)", feed[:nh] + [mid], cr, color=PWR))
        if do_corr:
            p.append(draw.ruby_pipe_run("Cct C feed (pinhole-wall ceiling -> corridor dist block)", [mid] + feed[nh:], cr, color=PWR))
    if part == "all" or do_corr:
        # P-clip supports on the corridor-exposed part of the feed (the Yd-traverse + the drop onto the
        # dist block, out past the ceiling trunk) — mirrors the plumbing pipe-support-clips.
        p.append(draw.ruby_clip_run("Cct C feed", feed[nh + 1:], r=cr))
    # ── P-04 (tray-drain pump, relocated to the filter skid) taps the trunk off the master-switch
    #    feed → drops down the pinhole wall (Yd20, behind the skid) → into P-04's body from the wall
    #    side.  (P-02 is now a corridor-column pump — wired off the corridor bus below.) ──
    p4z  = SROW_Z0 + cp.PVB_R                         # P-04 body-center Z on the skid
    p4ty = SROW_YD - 14                               # just behind the surface-mounted P-04 body (wall side; clears the Yd104 skid plumbing in front)
    if do_corr:
        # Route AROUND the filters: down out of the ceiling trunk at the pinhole-side plywood edge, back under the top side
        # rail onto the ply face, DROP the edge (clear of F-1/F-2/F-3 at X3161+), run +X below the filter sumps to under
        # P-04, then tap +Yd into P-04's body.  Never passes through a filter or the Yd104 skid-plumbing plane.
        fy04 = ov.EQPANEL_T + cr + CABLE_CLIP_STRAP   # on its P-clips on the backing's face (the strap stands it off)
        _p04br = [(pwr_edge_x, TY, TZ), (pwr_edge_x, TY, em.WALL_DROP_Z), (pwr_edge_x, fy04, em.WALL_DROP_Z),
                  (pwr_edge_x, fy04, p4z), (p04_body_x, fy04, p4z), (p04_body_x, p4ty, p4z)]
        p.append(draw.ruby_pipe_run("Cct C branch P-04 (filter skid)", _p04br, cr, color=PWR))
        p.append(draw.ruby_clip_run("Cct C branch P-04", _p04br[2:], avoid=draw.run_boxes(p04_suction_pts(), cp.RP), r=cr))
        # ── 12V DISTRIBUTION BLOCK on the REVERSE of the corridor panel + bus + back-taps to pumps ──
        p.append(draw.ruby_box("12V distribution block (Cct C, rear)", *dist_block_box(), color="#3A3A42"))   # on the rear panel's front face, facing the corridor
        # power bus down the back, with SMOOTH elbows turning into the TOP (P-03) and BOTTOM (P-01)
        # pumps as one continuous run; the two middle pumps tee off the bus.
        xin = cp.PXC + cp.PVB_R - 10                      # 5024 — tap tip, 10mm into each pump back
        bus_pts = [(BKX, by, zc)] + _jog(zc, z_lo) + [(BKX, by, z_lo), (xin, by, z_lo)]   # block → down the chase (around the X4 crossing) to P-01 (P-02 tees off below)
        p.append(draw.ruby_pipe_run("Cct C bus + P-01 elbow tap (rear)", bus_pts, cr, color=PWR))
        # P-clips carrying the pump-feed bus down the rear of the corridor plumbing panel.
        p.append(draw.ruby_clip_run("Cct C pump bus", bus_pts, r=cr))
        # Drain pumps P-05 / P-03 are switched locally: bus → through the panel + shirt → the S-05 / S-03
        # switch on the near-upper board (line) → back behind the pump → pump tap (load).
        p += cp.drain_pump_switches()
        pump_bodies = [((cp.PXC - cp.PVB_R, cp.CTR_Y - cp.PVB_R, z0), (cp.PXC + cp.PVB_R, cp.CTR_Y + cp.PVB_R, z0 + cp.PVB_H + cp.PCAP_H))
                       for z0 in cp.PSTACK.values()]          # clip keep-outs: the pump bodies the switch cables run beside
        for pump in ("P-05", "P-03"):
            ly = cp.DSW_LINE_YD[pump]                     # own riser lane off the block, clear of the feed drop (by)
            zg = cp.DSW_Z0[pump] - cp.DSW_GLAND_L          # gland mouths, under the box
            zrun = {c: zg - cp.DSW_RUN_DZ[0 if cp.DSW_UPPER[pump] == c else 1] for c in ("line", "load")}
            zl, zd = zrun["line"], zrun["load"]
            ztap = cp.PSTACK[pump] + 90
            zp = cp.DSW_PANEL_Z[pump]
            gl, gd = cp.dsw_gland_x(pump, "line"), cp.dsw_gland_x(pump, "load")
            line = [(BKX, ly, zc - 45), (BKX, ly, zp), (cp.DSW_CABLE_X, ly, zp), (cp.DSW_CABLE_X, cp.DSW_CABLE_YD, zp)]
            if zl != zp:
                line.append((cp.DSW_CABLE_X, cp.DSW_CABLE_YD, zl))
            line += [(gl, cp.DSW_CABLE_YD, zl), (gl, cp.DSW_CABLE_YD, zg)]
            load = [(gd, cp.DSW_CABLE_YD, zg), (gd, cp.DSW_CABLE_YD, zd), (cp.DSW_CABLE_X, cp.DSW_CABLE_YD, zd), (cp.DSW_CABLE_X, cp.DSW_LOAD_YD, zd)]
            if ztap != zd:
                load.append((cp.DSW_CABLE_X, cp.DSW_LOAD_YD, ztap))
            load.append((xin, cp.DSW_LOAD_YD, ztap))
            p.append(draw.ruby_pipe_run(f"Cct C {pump} switch line (bus -> {pump.replace('P', 'S')})", line, cr, color=PWR))
            p.append(draw.ruby_pipe_run(f"Cct C {pump} switch load ({pump.replace('P', 'S')} -> {pump})", load, cr, color=PWR))
            p.append(draw.ruby_clip_run(f"Cct C {pump} switch line", line, avoid=pump_bodies, r=cr))
            p.append(draw.ruby_clip_run(f"Cct C {pump} switch load", load, avoid=pump_bodies, r=cr))
        # corridor branch tap: P-02 (in P-04's vacated slot)
        for label, key in (("P-02", "P-04"),):
            z = cp.PSTACK[key] + 90
            _br = [(BKX, by, z), (xin, by, z)]
            p.append(draw.ruby_pipe_run(f"Cct C branch {label}", _br, cr, color=PWR))
            p.append(draw.ruby_clip_run(f"Cct C branch {label}", _br, r=cr))
    return "\n".join(p)


# ── Phase 2: relocated tray-sump processing ROW, mounted on the FILTER SKID under the filters ──
# P-04 (sump pump) · SV-02 (sample tap) · 3W-DV-02 diverter, in a row under F1 / F2 / F3.
# Facing the pinhole wall, right→left = P-04 (low X, beside F1) → SV-02 → DV-02 (high X).
# The sump pickup feeds P-04 directly here.  SROW_YD/SROW_Z0 single-sourced above (near LABEL_POINTS).
def p04_suction_pts():
    """Tray sump → P-04 IN route (1/2in Sch40) — the run and the clip keep-outs both use THIS."""
    fv_top = cp.sump_strainer()[1]
    p04_in = cp.pump_in(ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, "x", face=+1)
    wall_run_z = ov.SUMP_SUCTION_WALL_RUN_Z              # along-wall run ABOVE the near-walkway cantilever wall-plates
    return [fv_top,                                      # out of the strainer coupling in the sump
            (ov.PROC_TRAY_DRAIN_X, SROW_YD, wall_run_z),  # straight up out of the sump to the wall-run height
            (ov.PROC_TRAY_DRAIN_X, SKID_CLIP_YD, wall_run_z),  # −Yd onto the wall lane
            (p04_in[0] - 40, SKID_CLIP_YD, wall_run_z),
            (p04_in[0] - 40, SKID_CLIP_YD, p04_in[2]),
            (p04_in[0] - 40, SROW_YD, p04_in[2]),
            p04_in]


def skid_row():
    """The relocated tray-sump processing row on the filter skid (P-04 · SV-02 · 3W-DV-02).
    Bodies only for now — plumbing (sump→P-04→SV-02→DV-02→F1 / waste) follows in Increment 2."""
    p = []
    p += cp.pump_unit("Pump P-04 (Tray drain)", ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, axis="x", face=+1)
    _p4i = cp.pump_in(ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, axis="x", face=+1)
    cp._flex_jumper(p, "P-04 suction jumper", _p4i, (_p4i[0] - 40, _p4i[1], _p4i[2]), draw.C_IBC_BROWN, start=2, maxlen=24)
    _p4o = cp.pump_out(ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, axis="x", face=+1)
    cp._flex_jumper(p, "P-04 discharge jumper", _p4o, (_p4o[0] + 40, _p4o[1], _p4o[2]), draw.C_IBC_BROWN, start=2, maxlen=24)
    p.append(cp.sampling_valve("SV-02 sample valve", ov.PWP_FILTER_X2, SROW_YD, PWP_SV02_Z, run="x", outlet="-z", handle="+y"))   # IN-LINE: row line runs THROUGH the body (center Z1312 = P-04 OUT), spout straight down to the cup, lever toward the operator
    p.append(cp.diverter("3W-DV-02", ov.PWP_FILTER_X3, SROW_YD, SROW_Z0 + 162,
                         run="z", branch="x-", handle="y+", color=draw.C_VALVE))   # IN −X into the BOTTOM (inlet) port · feed +Z (F1) · waste −Z (corridor); center Z1312 = P-04 OUT (straight run)
    # SV-02 + DV-02 sit proud of the ply in the filter lane — a ply-offcut MOUNTING BLOCK fills from the panel
    # face to the back of each valve body, backing it against the handle; the valves are held by the P-clips on
    # their own pipes beside them (SV-02: the row-line clips at X3560 / X3820; DV-02: skid_block_clips()).
    # (P-04 has its own integral mounting clip and surface-mounts — no block.)
    for nm, x0, z0, w, d, h in skid_blocks():
        p.append(draw.ruby_box(nm, x0, SKID_FACE_YD, z0, w, d, h, color=draw.C_PLY))
        p += skid_block_screws(nm, x0, z0, w, h)
    # ACC-02 (recycled-spray accumulator) — on the filter skid, in P-02's vacated spot (X=PWP_P02_X); Ø127 × 200 (= ACC-01)
    p.append(draw.ruby_cylinder("ACC-02 Accumulator", ACC2_X, ov.PWP_FILTER_YD, ACC2_Z0, cp.ACC_R, ACC_BODY_H, color=draw.C_ACC))
    p.append(draw.ruby_cylinder("ACC-02 head", ACC2_X, ov.PWP_FILTER_YD, ACC2_Z0 + ACC_BODY_H, cp.ACC_R + 2, ACC_CAP_H, color="#222228", axis="z"))
    p.append(cp.acc_band_clamp("ACC-02 band clamp (worm-drive, through the cradle block)", ACC2_X, ov.PWP_FILTER_YD,
                            ACC2_Z0 + ACC_BODY_H / 2, toward_deg=270))
    # ACC-02 IN/OUT ports — ACC-01 style (horizontal, opposite sides at the body BOTTOM); on ±X here since
    # the −Yd side faces the wall.  IN +X (from the P-02 discharge), OUT −X (to BV-05 / the spray bar).
    acc2z = ACC2_Z0 + 28                                 # port Z at the body bottom (= ACC-01's ACC_PZ offset)
    for tag, sd in (("in", +1), ("out", -1)):
        x0 = (ACC2_X + cp.ACC_R) if sd > 0 else (ACC2_X - cp.ACC_R - 30)
        p.append(draw.ruby_cylinder(f"ACC-02 {tag} port", x0, ov.PWP_FILTER_YD, acc2z, cp.RP, 30, color=draw.C_PIPE_FITTING, axis="x"))
    return "\n".join(p)


def skid_blocks():
    """(name, x0, z0, width X, depth Yd off the skid face, height Z) of every block glued + screwed to the skid ply
    from its back: the SV-02 and 3W-DV-02 mounting blocks (face = the valve body's back) and the ACC-02 cradle
    (face = the accumulator body's back, its band clamp threaded through a slot behind the body)."""
    sv, dvb, dvd = cp.SV_3525N13, cp.DVB, cp.DV_SMC639["HUB_D"]
    acc_back = ov.PWP_FILTER_YD - cp.ACC_R
    return [("SV-02 mounting block (ply offcut)", ov.PWP_FILTER_X2 - sv["BODY_W"] / 2, PWP_SV02_Z - sv["BACK"] - sv["BODY_H"] / 2,
             sv["BODY_W"], (SROW_YD - sv["BODY_H"] / 2) - SKID_FACE_YD, 2 * sv["BACK"] + sv["BODY_H"] / 2),
            ("3W-DV-02 mounting block (ply offcut)", ov.PWP_FILTER_X3 - dvb / 2, SROW_Z0 + 162 - dvb / 2,
             dvb, (SROW_YD - dvd / 2) - SKID_FACE_YD, dvb),
            ("ACC-02 cradle block (ply offcut)", ACC2_X - ACC_CRADLE_W / 2, ACC2_Z0 + ACC_BODY_H / 2 - ACC_CRADLE_H / 2,
             ACC_CRADLE_W, acc_back - SKID_FACE_YD, ACC_CRADLE_H)]


assert all(SKID_BLOCK_SCREW_BITE < d for *_, d, _h in skid_blocks()), "a skid block screw would run out of its block's face"


def skid_block_screws(nm, x0, z0, w, h):
    """The block's #8 × 2in flat heads, driven from the skid ply's back face (countersunk flush, Yd0) into the block."""
    cx = x0 + w / 2
    return [draw.ruby_flat_head(f"Skid block back screw #8 × 2in ({nm.split(' (')[0]})", cx, SKID_FACE_YD - ov.EQPANEL_T, zc,
                                SKID_BLOCK_SCREW_D / 2, SKID_BLOCK_SCREW_L, axis="y", head_end=-1, color=draw.C_STEEL)
            for zc in (z0 + SKID_BLOCK_SCREW_IN, z0 + h - SKID_BLOCK_SCREW_IN)]


def skid_block_clips():
    """DV-02's own pipes clipped beside it (the vertical waste run below, the feed riser above): (cz) stations."""
    dvz = SROW_Z0 + 162
    return (dvz - cp.DVB / 2 - 21 - 30, dvz + cp.DVB / 2 + 21 + 30)


def skid_plumbing(part="all"):
    """Phase 2 — relocated tray-sump plumbing on the filter skid.  Legs are tagged by the
    construction-model phase they install in — 'skid' (3.5: row + recycle-feed + spray) or
    'ribbon' (3.2/1.3: sump suction + waste + P-02 feed, the under-walkway/corridor runs).
    part='all' (default) returns every leg in build order (byte-identical to the water.skp build)."""
    p = []
    rp = ov.PUMP_PIPE_OD / 2
    lz = SROW_Z0 + 162                                   # 1312 — row line AT P-04's OUT-port height (straight run, no dog-leg)
    # ── Leg 1: tray sump pickup → P-04 IN  (DIRECT — deletes the long corridor ribbon) ──
    p04_in = cp.pump_in(ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, "x", face=+1)   # (3220,130,1312)
    p.append(cp.pvc_run("Tray sump -> P-04 suction", p04_suction_pts(), rp, color=draw.C_IBC_BROWN))
    p.append(cp.sump_strainer()[0])
    # ── Leg 2: P-04 OUT → (SV-02 tap) → DV-02 IN, along the row at lz ──
    p04_out = cp.pump_out(ov.PWP_FILTER_X1, SROW_YD, SROW_Z0, "x", face=+1)   # (3380,130,1312)
    dv_in = (ov.PWP_FILTER_X3 - cp.DV_REACH, SROW_YD, lz)     # DV-02 −X bottom (inlet) port
    # the line runs THROUGH SV-02's in-line body at X2 on a 4880K81 female adapter each side (straight, lz = P-04 OUT Z)
    sv_th = cp.SV_3525N13["L"] / 2
    fa_m, sv2_in = cp.female_adapter("SV-02 sample valve female adapter -X", (ov.PWP_FILTER_X2 - sv_th, SROW_YD, lz), "x", -1)
    fa_p, sv2_out = cp.female_adapter("SV-02 sample valve female adapter +X", (ov.PWP_FILTER_X2 + sv_th, SROW_YD, lz), "x", +1)
    p.append("\n".join([fa_m, fa_p, cp.pvc_run("P-04 -> SV-02", [p04_out, sv2_in], rp, color=draw.C_IBC_BROWN),
                        cp.pvc_run("SV-02 -> DV-02", [sv2_out, (dv_in[0], SROW_YD, lz)], rp, color=draw.C_IBC_BROWN)]))
    # ── Leg 3a: DV-02 feed (z+ branch) → F1 IN — the RECYCLE leg into the filter train ──
    fr = ov.BB_OD / 2
    f1_in = (ov.PWP_FILTER_X1 - (fr + 30), ov.PWP_FILTER_YD, ov.PWP_FILTER_TOP_Z - 39)   # matches f_in("F1")
    dv_feed = (ov.PWP_FILTER_X3, SROW_YD, lz + cp.DV_REACH)               # DV-02 +Z side port (feed to F1)
    edge_x = 2830        # near the panel's low-X (pinhole) edge
    p.append(cp.pvc_run("DV-02 feed -> F1 (recycle)",
        [dv_feed,
         (ov.PWP_FILTER_X3, SROW_YD, 1450),               # up just clear of the skid-row tops (~1360), on the row lane
         (edge_x, SROW_YD, 1450),                         # −X to the pinhole edge
         (edge_x, ov.PWP_FILTER_YD, 1450),                # +Yd out to the filter lane (the heads stand off the ply on their brackets)
         (edge_x, ov.PWP_FILTER_YD, f1_in[2]),            # VERTICAL UP on the filter lane (standoff clips) to F1-IN height
         f1_in], rp, color=draw.C_IBC_BROWN))               # +X into F1's −X IN port
    # ── Leg 3b: DV-02 waste (+X port) → IBC-4 (corridor), UNDER THE WALKWAY via the ribbon ──
    # Mirrors the (now-freed) tray-sump ribbon path: out to the near-rim lane FIRST (clear of the tray
    # basin), drop, +X under the walkway to lane 2, up-and-over the cantilever, down into the corridor,
    # then rise onto the IBC-4 merge tee.
    RZ, OVZ = cp.RIBBON_Z, cp.RIBBON_OVER_Z
    wlx   = cp.RIBBON_LANE_X[2]                           # lane 2 — freed now the sump goes direct to P-04
    gapyd = ov.RWK_RIBBON_NOTCH_YDS[2]                    # lane-2 outer-beam notch Yd (single-sourced)
    CLIPY = SKID_CLIP_YD                                  # clip plane — one block off the ply (= the F3→SV-01 filtered-line Yd)
    dv_waste = (ov.PWP_FILTER_X3, SROW_YD, lz - cp.DV_REACH)   # DV-02 −Z waste side port
    mx4, my4, mz4 = cp.MERGE4                             # the LOW merge tee (DV-02 rises into its bottom port)
    _dvw = [dv_waste,
         (dv_waste[0], SROW_YD, 1050),                    # straight DOWN off the −Z waste port to the raised panel-bottom grey lane (Z1050 — 100mm above the brown bottom run Z948)
         (dv_waste[0], CLIPY, 1050),                      # −Yd onto the clip plane (clamped to the ply)
         (wlx, CLIPY, 1050),                              # +X along the ply to lane 2 (clear of the relocated SV-01 at X3976)
         (wlx, DROP_YD, 1050),                                 # +Yd clear of the RWk end beam (Yd0) before dropping
         (wlx, DROP_YD, RZ),                                   # DROP between the walkway beams into the ribbon (past the end beam, in front of the tray box)
         (wlx, cp.RIBBON_YD_UP, RZ),                      # +Yd along the lane (under the grate) to before the cantilever
         (wlx, cp.RIBBON_YD_UP, OVZ),                     # UP over the cantilever (Rule 5)
         (wlx, cp.RIBBON_YD_DOWN, OVZ),                   # +Yd past the cantilever
         (wlx, cp.RIBBON_YD_DOWN, RZ),                    # DOWN through the grate into the corridor
         (wlx, gapyd, RZ),                                # +Yd to the notch Yd (flush under the grate)
         (mx4, gapyd, cp.WASTE_PANEL_Z),                  # +X STRAIGHT at the flush Z, over the rear ring-rail and THROUGH the rear-panel hole, to the merge X (the front rail is already low at Z49 and clears)
         (mx4, my4, cp.WASTE_PANEL_Z),                    # −Yd 50mm onto the merge lane, still above the ring-rail
         cp.MERGE4]                                       # short RISE into the tee's bottom port
    if part == "all":
        p.append(cp.pvc_run("DV-02 waste -> IBC-4", _dvw, rp, color=draw.C_PIPE_WASTE))
    else:    # construction: the in-frame end (mouth-spine clips, rear panel, CV-3, rise into the tee) goes in with the tee (1.4)
        hx = cp.FRONT_X - 40
        k = next(i for i in range(len(_dvw) - 1) if _dvw[i][0] < hx < _dvw[i + 1][0])
        hp = (hx, _dvw[k][1], _dvw[k][2])
        p.append(cp.pvc_run("DV-02 waste -> IBC-4", _dvw[:k + 1] + [hp], rp, color=draw.C_PIPE_WASTE))
        merge_stub = [cp.pvc_run("DV-02 waste -> IBC-4 (merge stub)", [hp] + _dvw[k + 1:], rp, color=draw.C_PIPE_WASTE)]
    cv3 = cp.check_valve("CV-3 (DV-02 waste, one-way into the IBC-4 merge)", mx4, my4, cp.MERGE_CV3_Z, "z")
    if part == "all":
        p.append(cv3)
    else:
        merge_stub.append(cv3)
    # ── Leg 4: P-02 discharge (corridor) → ACC-02 (skid) — the recycle-spray feed, UNDER THE WALKWAY ──
    # Reverse of the waste leg: off P-02's +Yd OUT, drop into the corridor, ribbon lane 0 back under the
    # walkway to the near rim, then −X along the near rim to the skid and up into ACC-02's bottom IN.
    p2o = cp.pump_out(cp.PXC, cp.CTR_Y, cp.PSTACK["P-04"], "y", 1)      # P-02 OUT (+Yd) (4984,1261,1102)
    L0  = cp.RIBBON_LANE_X[0]                                           # lane 0
    g0  = ov.RWK_RIBBON_NOTCH_YDS[0]                                    # lane-0 outer-beam notch Yd (1110)
    acc2_in = (ACC2_X + cp.ACC_R + 30, ov.PWP_FILTER_YD, ACC2_Z0 + 28)   # ACC-02 +X IN-port tip
    exitX = cp.MOUTH_RECYCLE_X                                          # −X of the ACC-01/P-01 column (bodies X≥4921) so the drop clears them
    cpt = (4616, g0 + 13, RZ)                                           # ribbon entry at flush Z (flush branch); Yd1123 — nudged +Yd toward the film-plane wall so the flush run + hump-rise clear the cantilever +Yd edge (Yd1097) by ~15mm; X pulled −X to clear the CJ end-plate (−X face X4646)
    npt = (L0, DROP_YD, RZ)                                                  # near-rim junction (Yd65, clear of the end beam)
    rpy = cp.SB_RISER_YD_FAR                                            # 1285 — P-02 discharge riser on the FAR support board (flush)
    midz = RZ                                                          # flush ribbon Z
    lead  = [p2o, (p2o[0], rpy, p2o[2]),                                # +Yd OUT of the +Yd OUT port onto the board riser plane
             (exitX, rpy, p2o[2]),                                      # −X OUT of the pump column (+Yd side, above P-01/ACC-01)
             (exitX, rpy, cp.MOUTH_RECYCLE_Z),                          # DROP to the mouth crossing Z (over the DV-02 waste run)
             (exitX, cpt[1], cp.MOUTH_RECYCLE_Z),                       # −Yd through the mouth spine's hole to the ribbon-entry Yd (1123)
             (exitX, cpt[1], midz),                                     # DROP to the flush ribbon Z
             cpt]                                                       # −X STRAIGHT back to the 90° ribbon-entry turn — no duck (the lowered blue trunk at z210 clears it)
    cross = cp.ribbon_run(0, cpt, npt)                                  # cpt → over the cantilever → npt
    cp.port_jumper(p, "P-02 discharge jumper", lead)
    tail  = [npt, (L0, DROP_YD, acc2_in[2]), (L0, ov.PWP_FILTER_YD, acc2_in[2]),   # up the drop, then +Yd onto ACC-02's own (filter) lane
             acc2_in]                                                             # −X straight into the IN port (standoff clips, in front of the corridor drops)
    p.append(cp.pvc_run("P-02 -> ACC-02 (recycle spray)",
        lead[:-1] + cross + tail[1:], rp, color=draw.C_IBC_BROWN))
    # ── Leg 5: ACC-02 OUT (−X) → 3W-BV-05 recycled port — closes the recycle-spray loop ──
    acc2_out = (ACC2_X - cp.ACC_R - 30, ov.PWP_FILTER_YD, ACC2_Z0 + 28)   # ACC-02 −X OUT tip
    b5rx = ov.BV05_X + cp.DV_REACH                             # BV-05 +X recycled port tip X (2282)
    zb = acc2_out[2]                                        # 998 — panel-bottom run height (= ACC-02 OUT)
    b5_drop_x = b5rx + 138                                  # 2420 — on the filter lane the drop must clear BV-06's handle sweep (to X2371)
    p.append(cp.pvc_run("ACC-02 -> BV-05 (recycled spray)",
        [acc2_out,                                          # off ACC-02's −X OUT port (collinear −X)
         (b5_drop_x, ov.PWP_FILTER_YD, zb),                 # −X straight along ACC-02's own (filter) lane, in front of the P-04 suction riser (standoff clips)
         (b5_drop_x, ov.PWP_FILTER_YD, 700),                # DROP to the BV-05 recycled-port height
         (b5_drop_x, 69, 700),                              # −Yd to the BV-05 lane (Yd69)
         (b5rx, 69, 700)], rp, color=draw.C_IBC_BROWN))       # −X into the +X recycled port
    # ── #29: skid-panel riser P-clips — hold the nudged vertical runs flush to the ply (face Yd18) ──
    skid_face = SKID_FACE_YD
    for rx, cz_lo, cz_hi, r, ryd in ((edge_x, 1520, 1820, rp, ov.PWP_FILTER_YD), (edge_x, 2120, 2120, rp, ov.PWP_FILTER_YD),   # DV-02 feed → F1 riser (X2830, filter lane) — 300mm pitch
                                     (p04_in[0] - 40, 600, 1080, rp, SKID_CLIP_YD),   # tray sump → P-04 riser (X3180)
                                     (ov.PWP_SV01_X - SV01_DROP_DX, 1780, 2160, rp, SKID_CLIP_YD)):  # F3 → SV-01 wall drop
        for cz in sorted({cz_lo, cz_hi}):
            p.append(cp.clip_on_block("Skid riser P-clip", rx, cz, skid_face, ryd, True, rp=r))
    # horizontal-run clamps flagged in review — brown ± ACC-02 (on the panel-bottom lane), blue ±
    # SV-01, and the brown row line → DV-02.  Same clip, bridging each run back to the ply face.
    fy = ov.PWP_FILTER_YD                                   # the ACC-02 lines run on its own (filter) lane — deep standoff blocks
    for rx, ryd, cz, *rr in ((acc2_out[0] - 95, fy, zb), (acc2_in[0] + 95, fy, zb),   # brown ± ACC-02, just past its ports
                        (2500, fy, zb), (2800, fy, zb), (3100, fy, zb),   # ACC-02→BV-05 recycle run (−X toward BV-05, ~300mm)
                        (3370, fy, zb),                                      # ACC-02→BV-05 run, +X of the P-04 riser
                        (4150, fy, zb), (4300, fy, zb),                     # P-02→ACC-02 recycle run (block −X of the SV-01→DV-01 drop at X4400)
                        (4150, SKID_CLIP_YD, 1050), (4350, SKID_CLIP_YD, 1050),                   # DV-02 waste → IBC-4 run (higher lane, Z1050)
                        (3050, SROW_YD, 1450), (3350, SROW_YD, 1450), (3650, SROW_YD, 1450), (3900, SROW_YD, 1450),  # DV-02 feed → F1 recycle run (Z1450, row lane — 1104mm, ~300mm)
                        (3000, fy, ov.PWP_FILTER_TOP_Z - 39),   # DV-02 feed → F1: the top run +X into F1's IN port
                        (4370, SV01_Y, 1610),  # +X of SV-01 (forward valve lane, 1/2in past the reducer — standoff); its −X side is the wall-drop elbow off the valve, held by the riser clips
                        (3560, SROW_YD, 1312), (3820, SROW_YD, 1312)): # brown row line → DV-02 (kit-row lane — standoff)
        p.append(cp.clip_on_block("Skid pipe P-clip", rx, cz, skid_face, ryd, False, rp=rr[0] if rr else rp))   # horizontal run
    for cz in skid_block_clips():                           # 3W-DV-02 held by its own vertical pipes, one clip each side
        p.append(cp.clip_on_block("Skid riser P-clip", ov.PWP_FILTER_X3, cz, skid_face, SROW_YD, True, rp=rp))
    # Tray-sump suction supports (relocated routing): standard P-clips on the new along-wall
    # horizontal (Yd35, at the walkway deck level) + a low clip on the X3180 panel climb (it now
    # starts at the deck).  Each bridges the run back to its backing face — the bare container wall
    # (Yd0) left of the ply panel edge (PWP_PANEL_X0=2780), the ply face (Yd18) on the panel.
    # clips sit in the clear gaps BETWEEN the near-walkway cantilevers (Near 5 X2576-2696,
    # Near 6 X3033-3153) so no support bracket lands on a cantilever arm/plate.
    for rx in (2520, 2830, 2980):                         # along-wall horizontal run (at wall_run_z)
        p.append(wall_clip(rx, ov.SUMP_SUCTION_WALL_RUN_Z, SKID_CLIP_YD, False, rp))
    p.append(cp.clip_on_block("Skid riser P-clip", p04_in[0] - 40, 340, skid_face, SKID_CLIP_YD, True, rp=rp))   # P-04 climb, low (joins the 600/1080 clips)
    # Corridor-drop riser clips (SV-01→DV-01, DV-02 waste, P-02→ACC-02) — on the extended skid ply.
    for rx, ryd, r in ((cp.RIBBON_LANE_X[3], DROP_YD, rp), (cp.RIBBON_LANE_X[2], DROP_YD, rp)):   # SV-01→DV-01, DV-02 waste
        for cz in (300, 550, 800):                    # ~300mm down the drop, all below the panel bottom (Z920)
            p.append(wall_clip(rx, cz, ryd, True, r))
    for cz in (300, 550, 800):                        # P-02→ACC-02 drop (lane 0), 17mm in from the ply edge: tab −X, short block
        p.append(cp.clip_on_block("Skid riser P-clip", L0, cz, SKID_FACE_YD, DROP_YD, True, rp=rp, tab=-1, foot=EDGE_CLIP_FOOT))
    for cz in (1200, 1420):                           # SV-01→DV-01 riser above the Z948/Z1050 crossings behind it, up to the SV-01 turn
        p.append(wall_clip(cp.RIBBON_LANE_X[3], cz, DROP_YD, True, rp))
    if part == "all":
        return "\n".join(p)
    # Partition legs by the construction-model phase they install in, matched on each pipe's own
    # embedded name (no re-ordering — keeps the 'all' path byte-identical to water.skp).
    #   'skid'   (3.5): the on-panel skid-side legs — P-04->SV-02->DV-02, DV-02 recycle-feed->F1, ACC-02->BV-05
    #   'ribbon' (3.2): the under-walkway / corridor legs — tray-sump suction (+strainer), DV-02 waste, P-02->ACC-02
    #   'merge'  (1.4): the DV-02 waste's corridor end + CV-3, plumbed into the IBC-4 merge tee with it
    if part == "merge":
        return "\n".join(merge_stub)
    SKID_LEGS = ("P-04 -> SV-02", "DV-02 feed -> F1", "ACC-02 -> BV-05")
    def _is_skid(s): return any(k in s for k in SKID_LEGS)
    return "\n".join(s for s in p if (part == "skid") == _is_skid(s))


def build():
    # Limited-depth view of the FULL pinhole wall: the wet-end kit + the OTHER wall-mounted
    # equipment (own layer/scene) + a shallow context slice (wall + floor/ceiling out to
    # 300mm past the walkway) + scale figure.  Two scenes: wet end / other equipment.
    import generate_electrical_model as em
    comps, tags = [], set()
    # (name, tag, builder) — builders whose tag is in MUTE_TAGS build muted at source via draw.muted().
    for name, tag, builder in [("Context", "Context", context),
                         ("Walkways + cantilevers + brackets", "Walkway", walkway_full),
                         ("Film-plane support beams", "Film Plane", film_plane_beams),
                         ("Processing tray (ghost)", "Processing Tray", processing_tray),
                         ("Spray Bar", "Spray Bar", sb.spray_bar),
                         ("IBC Tanks (full)", "IBC", lambda: ib.ibc_stack(alpha=MUTE_ALPHA, mute=MUTE_DESAT)),
                         ("IBC outlet adapters (Uline H-12034)", "IBC Outlet Adapters", lambda: ib.outlet_adapters(plugged=cp.CAP_DRILLED)),
                         ("IBC top caps (Cary 26WA34)", "IBC Top Caps", lambda: ib.top_caps(fitted=cp.CAP_FITTED, fitted_out=cp.CAP_FITTED_OUT)),
                         ("IBC-3 dosing plug (9277K33)", "IBC Top Caps", cp.dosing_plug),
                         ("IBC restraint (bars + wall anchors)", "IBC Frame", cp.tote_restraint),
                         ("End wall (context)", "Context", cp.end_wall),
                         ("Pinhole Assembly", "Pinhole", ov.pinhole_assembly),
                         ("Wall backing (ply)", "Backing", backing),
                         ("Solar-panel rest rails (filter skid)", "Backing", solar_rest_rails),
                         ("TAP-01 + spray-bar supply", "Supply", tap01_supply),
                         ("Wet-end kit (raked)", "Kit", lambda: kit(p02_on_corridor=True)),
                         ("Skid row (P-04 · SV-02 · DV-02)", "Kit", skid_row),
                         ("Skid plumbing", "Kit", skid_plumbing),
                         ("Person (scale)", "Scale", person),
                         ("Other pinhole-wall equipment", "Pinhole Equipment", other_equipment),
                         ("Corridor frame (deep box)", "Corridor Frame", lambda: cp.frame(brackets=False)),
                         ("Corridor rear panel", "Corridor Panel", cp.rear_panel),
                         ("Corridor rear-panel brackets", "Corridor Panel", cp.rear_panel_brackets),
                         ("Corridor equipment", "Corridor Equipment", lambda: cp.equipment(sump_on_skid=True)),
                         ("Corridor plumbing", "Corridor Plumbing", lambda: cp.plumbing(sump_on_skid=True)),
                         ("Corridor drains + X-ports", "Corridor Drains", lambda: cp.drains_ports(sump_on_skid=True)),
                         ("Circuit-C power + cabling (both panels)", "Power", lambda: panel_power(include_switch=False)),
                         ("Ceiling cable trunk + wall riser (Cct C runs in it)", "Power", em.cable_trunking),
                         ("Ribbon support cross-beams", "Ribbon Supports", cp.ribbon_supports),
                         # SOLID (non-ghost) copy of the wall backing, on its own tag — shown only in the
                         # "Plumbing (labeled)" scene so it reads full-color there while the overview scenes
                         # keep the muted "Backing" version. (The corridor panel is now solid in EVERY scene,
                         # so its former solid duplicate was dropped — see MUTE_TAGS.)
                         ("Wall backing (solid)", "Backing Solid", backing)]:
        if tag in MUTE_TAGS:
            with draw.muted(MUTE_DESAT, MUTE_ALPHA):
                b = builder()
        else:
            b = builder()
        comps.append(draw.component(name, tag, b)); tags.add(tag)
    tags.add("Labels"); tags.add("Labels Context")
    body = "\n".join(comps)
    tags_ruby = "".join(f'  model.layers.add({t!r}) unless model.layers[{t!r}]\n' for t in sorted(tags))
    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("Pinhole-wall layout", true)
entities = model.active_entities
to_erase = entities.to_a.select {{ |e| e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text) || e.is_a?(Sketchup::ConstructionLine) || e.is_a?(Sketchup::ConstructionPoint) || e.is_a?(Sketchup::Edge) }}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.materials.purge_unused
model.layers.purge_unused   # drop orphan tags (e.g. the retired "Corridor Panel Solid") so they don't linger
model.pages.to_a.each {{ |pg| model.pages.erase(pg) }}
opts = model.options["UnitsOptions"]; opts["LengthUnit"]=2; opts["LengthFormat"]=0
{draw.sketchfab_meta_ruby(SF_TITLE, SF_DESC, draw.model_uid("water"), SF_TAGS, force_name=True)}
{tags_ruby}{body}
# remove the FAR walkway deck AND its cantilever brackets (not wanted in this view)
model.definitions.each {{ |d| d.entities.grep(Sketchup::Group).each {{ |g| g.erase! if g.valid? && g.name =~ /^Walkway Far/ }} }}
# near / far / left walkway decks + their cantilevers on their own tag, so the plumbing scenes can keep
# just the right (IBC-end) walkway that the corridor plumbing passes under
perim = model.layers["Walkway Perimeter"] || model.layers.add("Walkway Perimeter")
model.definitions.each {{ |d| d.entities.grep(Sketchup::Group).each {{ |g| g.layer = perim if g.valid? && g.name =~ /^(Cantilever (Near|Far)|Left cantilever|Left floor-anchor|Walkway (Near|Left))/ }} }}
# every plywood part (corridor rear panel, pump shirt, spine, support boards, skid backing, standoff / spacer /
# mounting blocks) on its own tag, so the "Plumbing" scene can show the routing without the ply in front of it; the steel
# L-brackets stay on their component tags so that scene still shows what holds the ply
ply = model.layers["Plywood"] || model.layers.add("Plywood")
model.definitions.each {{ |d| d.entities.grep(Sketchup::Group).each {{ |g| g.layer = ply if g.valid? && g.name =~ /\\(\\d+mm( exterior)? ply|ply offcut|ply shirt|Shirt-to-panel spacer block|Pump-run support board|backing spine/ }} }}
# in-model callout labels on the 'Labels' tag (shown only in the Labeled scene)
{labels_ruby()}
v = model.active_view
v.camera = Sketchup::Camera.new(Geom::Point3d.new(800.mm, 6000.mm, 2300.mm), Geom::Point3d.new(2950.mm, 200.mm, 1100.mm), Geom::Vector3d.new(0,0,1), false, 52)
# Context/backdrop is built muted AT SOURCE (ov.muted() wraps the MUTE_TAGS builders above), so no
# post-build re-coloring pass is needed.  Keep ModelTransparency OFF so the per-material alpha renders
# as translucency (not a global X-ray that would leak across scenes).
model.rendering_options["ModelTransparency"] = false
def scene(model, name, on)
  model.layers.each {{ |l| l.visible = (l.name == "Layer0" || l == model.layers[0] || on.include?(l.name)) }}
  pg = model.pages.add(name, 4095)
  pg.use_hidden_layers = true rescue nil
  pg
end
scene(model, "Overview", ["Plywood","Context","Walkway","Walkway Perimeter","IBC Outlet Adapters","IBC Top Caps","Film Plane","Processing Tray","Spray Bar","IBC","IBC Frame","Pinhole","Backing","Supply","Kit","Scale","Pinhole Equipment","Corridor Frame","Corridor Panel","Corridor Equipment","Corridor Plumbing","Corridor Drains","Power"])
scene(model, "Plumbing", ["Kit","Supply","Corridor Equipment","Corridor Plumbing","Corridor Drains","Power","Corridor Panel"])
scene(model, "Plumbing (labeled)", ["Plywood","Kit","Supply","Corridor Equipment","Corridor Plumbing","Corridor Drains","Power","Labels","Corridor Panel","Backing Solid"])
scene(model, "Plumbing + IBC", ["Plywood","IBC Outlet Adapters","IBC Top Caps","Kit","Supply","Corridor Equipment","Corridor Plumbing","Corridor Drains","Power","IBC","IBC Frame","Corridor Frame","Corridor Panel","Walkway"])
scene(model, "Labeled", ["Plywood","Context","Walkway","Walkway Perimeter","IBC Outlet Adapters","IBC Top Caps","Film Plane","Processing Tray","Spray Bar","IBC","IBC Frame","Pinhole","Backing","Supply","Kit","Scale","Pinhole Equipment","Corridor Frame","Corridor Panel","Corridor Equipment","Corridor Plumbing","Corridor Drains","Power","Labels","Labels Context"])
model.layers.each {{ |l| l.visible = true }}
model.commit_operation
{{ ok: true }}.to_json
'''


RB_PATH = os.path.join(_HERE, "water.rb")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="build into the ACTIVE SketchUp doc (open a blank doc first!)")
    ap.add_argument("--save", action="store_true",
                    help="write src/models/water.rb (deterministic, byte-verifiable by lint --verify-all). "
                         "Does NOT save the .skp — ALVIN saves the live doc after --send (single-writer protocol).")
    a = ap.parse_args()
    ruby = build()
    if a.save:
        with open(RB_PATH, "w") as f:
            f.write(ruby)
        print(f"  {RB_PATH} saved ({len(ruby)} bytes)")
    if a.send:
        from sketchup_client import send_model
        print(send_model(ruby))
        # NEVER Sketchup.active_model.save() the .skp via MCP — single-writer protocol. `--send` only
        # rebuilds the live doc; ALVIN saves the .skp (File>Save) + re-uploads to Sketchfab. A direct
        # save here overwrote water.skp under ALVIN's open doc (2026-08-13, "file on disk changed"
        # conflict) — every other model leaves saving to ALVIN, and so must this one. Do not re-add it.
    if not a.send and not a.save:
        print(ruby[:400])
