#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_electrical_diagram.py
TBS-001 Electrical & Systems — five engineering drawing sheets.

Sheet 1: System one-line diagram (power flow, components, fuse ratings)
Sheet 2: Container floor plan with wiring layout  (scale 1:500)
Sheet 3: Pinhole-wall interior elevation
Sheet 4: Plumbing-panel pump power (Circuit C1 — corridor)
Sheet 5: Main panel layout + fuse schedule
"""

import sys as _sys
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle
import os
from tbs_constants import C_PV_POS, MSW_DX, MSW_BOX_ZC, SOLAR_ARRAY_ISC_TXT, SOLAR_ARRAY_TXT, SOLAR_N
from tbs_constants import (CONTAINER_CORRUGATION_DEPTH, PV_HOOD_HOLE, PV_HOOD_HOLE_UP, PV_HOOD_HOLE_YD, M5_PAN_HEAD_D, OUTLET_L, OUTLET_SCREW_PITCH, OUTLET_SCREW_TAP, OUTLET_STRAP_L, OUTLET_STRAP_W, OUTLET_W, PP_BLANK_FOAM_W, PP_BLANK_GAP, PP_BLANK_HOLE, PP_BLANK_T, PP_DUPLEX_COVER, PP_DUPLEX_COVER_D, PP_PV_BUS, PV_BUS_BODY_L, PV_BUS_BOLT_HOLE, PV_BUS_MOUNT)
from tbs_constants import (PWR_HOOD_CAP_AF, PWR_HOOD_CAP_H, PWR_HOOD_CAP_IN, PWR_HOOD_ROD_D, PWR_HOOD_ROD_HOLE, PWR_HOOD_ROD_IN, PWR_HOOD_ROD_L,
                           PWR_HOOD_SEAL_OD, PWR_HOOD_SEAL_T, PWR_HOOD_NUT_H, PWR_HOOD_WASHER_T)
from tbs_constants import ESTOP_BTN_D, ESTOP_BODY_D, ESTOP_HOLE_D, ESTOP_PLATE_W, ESTOP_PLATE_H, EP_ESTOP_DX, EP_ESTOP_Z, IBC_COL_X, C_BLUE_IBC, C_EVAP, C_ELEC, C_BATT, C_PUMP, DIAGRAMS_DIR, PWR_PANEL_W, PWR_PANEL_H, PWR_PANEL_D, PWR_PANEL_SHROUD_T, PWR_PANEL_FLANGE, PWR_PANEL_CLOSURE_T, PWR_PANEL_FACE_Y, PWR_PANEL_PROUD, PWR_PANEL_SKIN_CLR, PWR_PANEL_BOX_D, PWR_PANEL_COVER_D, PWR_PANEL_COVER_T, PP_MC4_XS, PP_MC4_ZS, PP_ESTOP_XY, PP_INLET, PP_DUPLEX, PWR_PANEL_CUTOUT_W, PWR_PANEL_CUTOUT_H, EVAP_COOLER_W_AC, EVAP_COOLER_W_BUS, C_CCT_C1, C_CCT_C2, C_CCT_C_DK
from tbs_title_block import title_block
from tbs_drawing import mirror_view, draw_dim_h, draw_dim_v, leader, draw_notes, draw_notes_panel, draw_rect, draw_circle, LBL_BG, fmt_mm, fmt_dia, fmt_num, fmt_in, fmt_stock
from component_glyphs import (draw_mc4_bulkhead, draw_nema_inlet,
                              draw_wr_duplex_outlet)
from tbs_constants import PUMP_YD_SPAN, PUMP_DRAW_W, PUMP_DRAW_A, SAFELIGHT_W, SAFE_XS, FAN_DRAW_W, FAN_SUPPLY_V, FAN_FRAME_W, FAN_FRAME_H
from tbs_constants import AC_BOX, AC_BOX_SCREW_PITCH, PH_FNO, PP_BLANK_HOLE, PP_INLET_BODY, PP_INLET_COVER, PP_INLET_HOLE, PP_INLET_SCREWS  # noqa: E402
from tbs_constants import WHITE_LED_TRAY_X, WHITE_LED_TRAY_YD, WHITE_LED_TRAY_L, WHITE_LED_CORR_YD, WHITE_LED_CORR_L  # noqa: E402
WL_TRAY_N, WL_CORR_N = len(WHITE_LED_TRAY_X), len(WHITE_LED_CORR_YD)
WL_TRAY_XS = '/'.join(str(x) for x in WHITE_LED_TRAY_X)
from tbs_constants import PULL_SW_X, PULL_SW_YD, DIAGRAM_DPI, FONT, C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL, C_WALL

# ── Palette ───────────────────────────────────────────────────────────────────
# All shared palette names (C_OUT/C_CL/C_DIM/C_STEEL/C_ALUM/C_GASKT/C_WALL + equipment
# colors C_ELEC/C_BATT/…) come from tbs_constants — single source, no local overrides.
C_SOLAR = "#D4EDDA"       # solar array schematic fill (not an equipment constant)
C_WARN  = "#F8D7DA"
C_GND   = "#2C5F2E"
C_PIPE  = "#6C757D"
TITLE_COL = "#0F2D5E"

# Light tints of unified equipment colors for Sheet 1 schematic blocks
# where bold fills would overpower wiring labels and text
C_ELEC_TINT  = "#FFF3CC"   # pale yellow tint for electrical panel schematic boxes
C_BATT_TINT  = "#CCE5FF"   # pale blue tint for battery schematic boxes
C_EVAP_TINT  = "#D4EDDA"   # pale green tint for evap cooler schematic boxes
C_PUMP_TINT  = "#FFDEC8"   # pale orange tint for pump schematic boxes


# ── Shared helpers ────────────────────────────────────────────────────────────

def rbox(ax, x, y, w, h, title, subtitle="", fc=C_ELEC_TINT, ec=C_OUT, lw=1.4,
         ts=9.0, ss=7.5, bold=True):
    """Rounded rectangle with title + optional subtitle."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.0",
                                fc=fc, ec=ec, lw=lw, zorder=3))
    ty = y + h / 2 + (2.75 if subtitle else 0)
    ax.text(x + w / 2, ty, title, ha="center", va="center",
            fontsize=ts, fontweight="bold" if bold else "normal",
            color=C_OUT, zorder=4)
    if subtitle:
        ax.text(x + w / 2, y + h / 2 - 3.25, subtitle,
                ha="center", va="center", fontsize=ss, color=C_DIM, zorder=4)


def varrow(ax, x, y1, y2, col=C_CL, lw=2.0):
    ax.annotate("", xy=(x, y2), xytext=(x, y1),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw), zorder=5)


def wlabel(ax, x, y, text, ha="left", size=7.5):
    """Wire label with white background."""
    ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=C_DIM,
            bbox=dict(fc="white", ec="none", pad=1.5), zorder=6)






# ─────────────────────────────────────────────────────────────────────────────
# SHEET 1 — System One-Line Diagram
# Layout:
#   Left column  (x=0.7–7.0):  power chain top-to-bottom
#   Center-right (x=7.5–13.0): shore charger branch + ground + legend + summary
#   Right column (x=8.5–20.0): 6 circuits fanning off vertical spine
# ─────────────────────────────────────────────────────────────────────────────

def draw_sheet1():
    SW, SH = 550, 375          # sheet-mm (one-line schematic, not to scale; ≈ 1:1 on the 22×15in sheet)
    fig, ax = plt.subplots(figsize=(22.0, 15.0), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, SW)
    ax.set_ylim(0, SH)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    # Page title
    ax.text(SW / 2, SH - 9.5, "SYSTEM ONE-LINE DIAGRAM — 12V DC OFF-GRID",
            ha="center", va="center", fontsize=15, fontweight="bold", color=TITLE_COL)
    ax.text(SW / 2, SH - 18,
            "TBS-001  ·  The Big Shoebox Project  ·  "
            "All loads 12V DC  ·  Negative-grounded system",
            ha="center", va="center", fontsize=8.5, color=C_DIM)

    # ── LEFT COLUMN: power chain ──────────────────────────────────────────────
    LX, LW = 17.5, 155
    CX = LX + LW / 2   # centerline

    # 1. Solar array  y=12.0–13.1
    rbox(ax, LX, 319.5, LW, 23.75,
         "SOLAR ARRAY",
         f"{SOLAR_ARRAY_TXT}, in parallel  |  {SOLAR_ARRAY_ISC_TXT} combined",
         fc=C_SOLAR, ts=9.5, ss=8.0)

    # 2. MPPT  y=10.3–11.2
    rbox(ax, LX, 271.5, LW, 22.5,
         "MPPT CHARGE CONTROLLER",
         "Victron SmartSolar MPPT 100/50  |  Max PV: 100V OC / 50A charge",
         fc=C_ELEC_TINT, ts=9.5, ss=8.0)
    # 1b. PV array disconnect — load-break isolator between array and MPPT (NEC 690.13)
    rbox(ax, LX + 30, 301, LW - 60, 11.5,
         "PV ARRAY DISCONNECT  (load-break)",
         "Blue Sea 6006  300A / 48V DC  |  array → MPPT, on the EP fascia (NEC 690.13)",
         fc=C_WARN, ts=8.3, ss=6.4)
    varrow(ax, CX, 319.5, 312.5, col=C_PV_POS)
    wlabel(ax, CX + 4.5, 316, "10 AWG PV  |  via power panel", size=6.8)

    # 3. Battery bank  y=8.4–9.5
    rbox(ax, LX, 223.25, LW, 23.75,
         "BATTERY — 100Ah / 1,200Wh (standard, 1 pack)",
         "1× 100Ah 12V LiFePO4  |  busbar wired for a 2nd pack (plug-in → 200Ah / 2,400Wh)  |  100% DoD",
         fc=C_BATT_TINT, ts=9.5, ss=8.0)
    # 2b. MPPT charge-line fuse — protects the MPPT→battery conductor (6 AWG)
    rbox(ax, LX + 30, 254, LW - 60, 10.5,
         "60A CHARGE-LINE FUSE  (MPPT → battery)",
         "At the contactor's battery stud  |  6 AWG charge conductor",
         fc=C_WARN, ts=8.3, ss=6.4)
    varrow(ax, CX, 271.5, 264.5, col=C_CL)
    wlabel(ax, CX + 4.5, 268, "6 AWG  |  Charge +", size=6.8)

    # Negative busbar (dashed, right side of column)
    nb_x = LX + LW - 8.75
    ax.plot([nb_x, nb_x], [223.25, 140],
            color=C_STEEL, lw=1.5, linestyle="--", zorder=3)
    wlabel(ax, nb_x + 3, 206.5, "NEG busbar  2/0 AWG", size=6.8)

    # 4. MRBF terminal fuse — on the battery (+) post, ≤180mm  y=7.82–8.29
    bx = LX + 30
    bw = LW - 60
    rbox(ax, bx, 204.5, bw, 11.75,
         "200A MRBF TERMINAL FUSE",
         "Terminal-mount on battery (+) post, ≤180mm (ABYC E-11)",
         fc=C_WARN, ts=9.0, ss=6.8)
    varrow(ax, CX, 223.25, 216.25, col=C_OUT)
    wlabel(ax, CX + 4.5, 219.75, "2/0 AWG  |  Battery positive")

    # 4b. Remote battery switch (contactor) — tripped by the external E-stop  y=7.24–7.71
    rbox(ax, bx, 185.75, bw, 11.75,
         "REMOTE BATTERY SWITCH  (contactor)",
         "Blue Sea ML-RBS 500A magnetic-latch  |  either E-stop (in/out) opens it",
         fc=C_WARN, ts=9.0, ss=6.8)
    varrow(ax, CX, 204.5, 197.5, col=C_OUT)

    # 4c. Internal main disconnect switch — maintenance/service  y=6.66–7.13
    rbox(ax, bx, 167, bw, 11.75,
         "MAIN DISCONNECT SWITCH  (internal)",
         "Blue Sea m-Series 300A manual isolator  |  maintenance / service",
         fc=C_WARN, ts=9.0, ss=6.8)
    varrow(ax, CX, 185.75, 178.75, col=C_OUT)

    # 5. Fuse block  y=5.4–6.55
    rbox(ax, LX, 135, LW, 25,
         "BLUE SEA 5026 FUSE BLOCK",
         "12-circuit ST-blade  |  Positive + negative busbars  |  In IP65 enclosure on the plywood",
         fc=C_WARN, ts=10.0, ss=8.0)
    varrow(ax, CX, 167, 160, col=C_OUT)
    wlabel(ax, CX + 4.5, 163.5, "2/0 AWG", size=6.8)

    # Ground symbol below fuse block
    gx = LX + 17.5
    gy0 = 127.5
    ax.plot([gx, gx], [135, gy0], color=C_GND, lw=1.5, zorder=4)
    for i, hw in enumerate([10, 7, 4]):
        yg = gy0 - i * 3.5
        ax.plot([gx - hw, gx + hw], [yg, yg],
                color=C_GND, lw=1.6 - i * 0.3, zorder=4)
    ax.text(gx + 13.75, gy0 - 6.25,
            "CHASSIS BOND\n4 AWG shell + chassis bond to (−) bus\n+ optional 8ft earth stake (soil sites)",
            ha="left", va="center", fontsize=7.5, color=C_GND, zorder=5)

    # ── SHORE CHARGER BRANCH (center-top, same row as battery) ───────────────
    SC_X = LX + LW + 25
    SC_W = 145
    SC_Y = 210

    rbox(ax, SC_X, SC_Y, SC_W, 27.5,
         "SHORE CHARGER  (optional backup)",
         "Victron Blue Smart IP65 12/15  |  100–240V AC in  |  15A DC / 12V out",
         fc="#F5EDD0", ts=9.0, ss=8.0, bold=False)

    # Horizontal arrow: battery right → shore charger left
    mid_y = SC_Y + 13.75
    ax.annotate("", xy=(LX + LW, mid_y), xytext=(SC_X, mid_y),
                arrowprops=dict(arrowstyle="-|>", color="#A07820", lw=2.0), zorder=5)
    wlabel(ax, (LX + LW + SC_X) / 2, mid_y + 8, "Factory leads\n20A fuse", ha="center", size=6.4)

    # NEMA 5-15P inlet below shore charger
    rbox(ax, SC_X, SC_Y - 33.75, SC_W, 20,
         "NEMA 5-15P INLET  (external penetration box — pinhole wall)",
         "Weatherproof  |  Shore power input when grid power available",
         fc="white", ec=C_OUT, lw=1.0, ts=8.5, ss=7.5, bold=False)
    varrow(ax, SC_X + SC_W / 2, SC_Y - 13.75, SC_Y, col="#A07820")
    wlabel(ax, SC_X + SC_W / 2 + 3.75, SC_Y - 7, "Shore AC →", size=7.0)

    # ── EXTERNAL EMERGENCY CUT-OFF (E-stop on the external power panel) ────────
    # Sits above the distribution bus (y≈5.98) and below the NEMA inlet (y=7.05).
    es_y, es_h = 158, 15
    rbox(ax, SC_X, es_y, SC_W, es_h,
         "EMERGENCY CUT-OFF  (E-STOP) — external panel",
         "8382K265, push to make, on the power panel  →  opens the contactor (1 of 2)",
         fc=C_WARN, ts=9.0, ss=7.0)
    # low-current control loop: contactor (left chain) → external E-stop
    ax.annotate("", xy=(SC_X, es_y + es_h / 2), xytext=(bx + bw, 193),
                arrowprops=dict(arrowstyle="-|>", color="#6A3DA8",
                                lw=1.6, linestyle=(0, (4, 2))), zorder=7)
    wlabel(ax, (bx + bw + SC_X) / 2 - 2.5, 197.25,
           "14/2 marine cable, 2A fuse\n(contactor's supply: 10A)\nside by side: either opens it", ha="center", size=6.8)
    # interior E-stop on the EP face — side by side with the exterior one (cut off from inside too).
    # Sits BELOW the distribution bus (y≈5.98) — the external E-stop is above it — so the bus runs
    # cleanly in the gap between the two E-stop boxes instead of straight through this one.
    ies_y = 129.5
    rbox(ax, SC_X, ies_y, SC_W, es_h,
         "EMERGENCY CUT-OFF  (E-STOP) — interior EP",
         "8382K265, push to make, on the EP face  →  opens the contactor (2 of 2)",
         fc=C_WARN, ts=9.0, ss=7.0)
    ax.annotate("", xy=(SC_X, ies_y + es_h / 2), xytext=(bx + bw, 187.5),
                arrowprops=dict(arrowstyle="-|>", color="#6A3DA8",
                                lw=1.6, linestyle=(0, (4, 2))), zorder=7)

    # ── LEGEND ────────────────────────────────────────────────────────────────
    lx, ly = SC_X, 35
    LEG_H = 94.5
    ax.add_patch(FancyBboxPatch((lx - 2.5, ly - 3.75), SC_W + 5, LEG_H,
                 boxstyle="round,pad=1.25", fc="#F8F9FA", ec=C_DIM, lw=0.8, zorder=2))
    ax.text(lx + SC_W / 2, ly + LEG_H - 8, "LEGEND",
            ha="center", va="center", fontsize=9.5,
            fontweight="bold", color=C_OUT)
    ax.plot([lx + 2.5, lx + SC_W - 2.5], [ly + LEG_H - 13.75, ly + LEG_H - 13.75],
            color=C_DIM, lw=0.7)
    legend_items = [
        (C_SOLAR,      "Solar / generation"),
        (C_BATT_TINT,  "Battery / storage"),
        (C_ELEC_TINT,  "Controller / charger"),
        (C_WARN,       "Fuse / protection device"),
        (C_ALUM,       "Ventilation loads"),
        (C_EVAP_TINT,  "Cooling loads"),
        ("#FFFFF0",    "Lighting loads"),
        ("#F5EDD0",    "Shore power (backup only)"),
        (C_GND,        "Earth / chassis ground"),
    ]
    for j, (col, txt) in enumerate(legend_items):
        yl = ly + LEG_H - 22 - j * 9
        ax.add_patch(mpatches.Rectangle((lx + 3.75, yl - 2.75), 11.25, 7,
                     fc=col, ec=C_OUT, lw=0.7, zorder=4))
        ax.text(lx + 18.75, yl + 0.75, txt,
                ha="left", va="center", fontsize=8.0, color=C_DIM)

    # ── ENERGY SUMMARY ────────────────────────────────────────────────────────
    ex = lx + SC_W + 20
    ey, ew, eh = 35, 170, 94.5
    ax.add_patch(FancyBboxPatch((ex - 2.5, ey - 3.75), ew + 5, eh,
                 boxstyle="round,pad=1.25", fc="#F8F9FA", ec=C_DIM, lw=0.8, zorder=2))
    ax.text(ex + ew / 2, ey + eh - 7, "ENERGY SUMMARY",
            ha="center", va="center", fontsize=9.5,
            fontweight="bold", color=TITLE_COL)
    ax.plot([ex + 2.5, ex + ew - 2.5], [ey + eh - 13.75, ey + eh - 13.75],
            color=C_DIM, lw=0.7)
    import calculate_energy_budget as _eb
    from tbs_constants import C_LEN, FAN_A_YD, FAN_B_YD, CORRIDOR_YD_NEAR, CORRIDOR_YD_FAR, EVAP_DUCT_D
    ev = _eb._energy_values()
    summary = [
        ("Battery capacity",    f"100Ah × 12V = {ev['battery-wh-1pack']}Wh  (standard, 1 pack; +2nd → {ev['battery-wh-2pack']}Wh)"),
        ("Energy per session",  f"{ev['wh-session']} Wh  — continuous fans/cooler + pumps"),
        ("Sessions per charge", f"{ev['sessions-1pack']} standard  ({ev['sessions-2pack']} with the 2nd pack)"),
        ("Solar yield",         f"{_eb.SOLAR_W}W: {ev['solar-wh-day']} Wh/day avg, {ev['solar-wh-day-min']} Dec  (PVWatts)"),
        ("Solar sessions/day",  f"{ev['solar-sessions-day']} prints/day from solar alone"),
        ("Shore recharge",      "~7h standard  (~14h with the 2nd pack)"),
        ("Peak load",           f"{ev['peak-w']}W peak  (all circuits on, not simultaneous)"),
    ]
    for k, (param, val) in enumerate(summary):
        yk = ey + eh - 20 - k * 9.25
        ax.text(ex + 5, yk, param + ":",
                ha="left", va="center", fontsize=7.8,
                fontweight="bold", color=C_OUT)
        ax.text(ex + ew - 5, yk, val,
                ha="right", va="center", fontsize=7.8, color=C_DIM)

    # ── CIRCUITS — right column ───────────────────────────────────────────────
    circuits = [
        # letter, name, fuse, wire, load, note, color
        ("A", f"VENTILATION FAN\nEXHAUST  ({fmt_num(FAN_FRAME_W)}×{fmt_mm(FAN_FRAME_H)})",  "10A",  "12 AWG", f"{FAN_DRAW_W:g}W",
         f"Sealed end wall (X={fmt_mm(C_LEN)})  |  Yd={fmt_mm(FAN_A_YD)}  |  its own {FAN_SUPPLY_V}V converter, 10A output fuse and switch", C_ALUM),
        ("B", f"VENTILATION FAN\nINTAKE  ({fmt_num(FAN_FRAME_W)}×{fmt_mm(FAN_FRAME_H)})",   "10A",  "12 AWG", f"{FAN_DRAW_W:g}W",
         f"Cargo door panel (X=0)  |  Yd={fmt_mm(FAN_B_YD)}  |  its own {FAN_SUPPLY_V}V converter, 10A output fuse and switch", C_ALUM),
        ("C1", "WATER PUMPS\n(corridor)",       "15A", "14 AWG", f"{PUMP_DRAW_W}W",
         f"P-01/02/03/05, corridor panel (Yd={CORRIDOR_YD_NEAR}–{fmt_mm(CORRIDOR_YD_FAR)})  |  one at a time  |  P-03/05 local sw S-03/05", C_PUMP_TINT),
        ("C2", "TRAY-DRAIN PUMP\n(P-04)",       "10A", "14 AWG", f"{PUMP_DRAW_W}W",
         "P-04, filter skid  |  own fuse  |  2-pole master switch gangs C1+C2", C_PUMP_TINT),
        ("D", "SAFELIGHT\ninterior + drum",  "5A",  "12 AWG", f"{SAFELIGHT_W}W",
         "3× red LED strips (ceiling, N–S) + drum  |  pull-cord switch", "#FFEEDD"),
        ("E", "EVAP COOLER\n(120V AC via inverter)",  "40A", "8 AWG", f"{EVAP_COOLER_W_BUS}W",
         f"Inverter→AC unit  |  GFCI  |  {fmt_dia(EVAP_DUCT_D)} duct (see §7.6)", C_EVAP_TINT),
        ("F", "WHITE LED STRIPS ×4\n(general lighting)",  "15A", "12 AWG", f"{_eb.WHITE_LIGHT_W}W",
         f"{WL_TRAY_N} over tray (X={WL_TRAY_XS}) + {WL_CORR_N} along the corridor, COB strips  |  pull-cord switch  |  non-operational only", "#FFFFF0"),
    ]

    SP_X  = ex - 12.5      # spine x
    CB_X  = SP_X + 16.25   # circuit boxes left edge
    CB_W  = SW - CB_X - 10
    CB_H  = 19.5
    CB_GAP = 26.25
    CB_Y_TOP = 327.5       # top circuit box y

    # Vertical distribution spine
    spine_bot = 135 + 25 / 2   # mid-height of fuse block
    spine_top = CB_Y_TOP + CB_H + 2.5
    ax.plot([SP_X, SP_X], [spine_bot, spine_top],
            color=C_CL, lw=3.0, solid_capstyle="butt", zorder=3)

    # Horizontal bus: fuse block right edge → spine
    bus_y = spine_bot
    ax.annotate("", xy=(SP_X, bus_y), xytext=(LX + LW, bus_y),
                arrowprops=dict(arrowstyle="-|>", color=C_CL, lw=3.0), zorder=5)
    wlabel(ax, (LX + LW + SP_X) / 2, bus_y + 5.5,
           "Distribution bus  |  4 AWG jumper", ha="center")

    # Column offsets — spec columns shrunk to give more room to LOCATION / NOTE
    NOTE_OFF = 123.75   # note column starts at CB_X + NOTE_OFF
    col_defs = [
        # (x_start, width, header_text)
        (CB_X,        55,             "CIRCUIT / DEVICE"),
        (CB_X + 56.25, 17.5,            "FUSE"),
        (CB_X + 76.25, 22.5,            "WIRE\nGAUGE"),
        (CB_X + 101.25, 20,            "MAX\nLOAD"),
        (CB_X + NOTE_OFF, CB_W - NOTE_OFF, "LOCATION / NOTE"),
    ]
    hdr_y = CB_Y_TOP + CB_H + 12
    for cx0, cw, htxt in col_defs:
        ax.text(cx0 + cw / 2, hdr_y, htxt,
                ha="center", va="center", fontsize=8.5,
                fontweight="bold", color=C_OUT)
    ax.plot([CB_X, CB_X + CB_W], [hdr_y - 6, hdr_y - 6],
            color=C_OUT, lw=1.0)

    for i, (letter, name, fuse, wire, load, note, fc_c) in enumerate(circuits):
        cy = CB_Y_TOP - i * CB_GAP
        tap_y = cy + CB_H / 2

        # Tap line from spine to circuit
        ax.plot([SP_X, CB_X - 1.25], [tap_y, tap_y],
                color=C_CL, lw=1.8, zorder=3)

        # Fuse symbol on tap line
        fc_cx = SP_X + 8.25
        ax.add_patch(mpatches.Rectangle(
            (fc_cx - 4, tap_y - 3), 8, 6,
            fc=C_WARN, ec=C_OUT, lw=1.0, zorder=5))
        ax.text(fc_cx, tap_y, fuse,
                ha="center", va="center", fontsize=7.0,
                fontweight="bold", color=C_OUT, zorder=6)

        # Circuit letter badge
        ax.add_patch(mpatches.Rectangle((CB_X, cy), 15, CB_H,
                     fc=fc_c, ec=C_OUT, lw=1.2, zorder=3))
        ax.text(CB_X + 7.5, tap_y, letter,
                ha="center", va="center", fontsize=13,
                fontweight="bold", color=C_OUT, zorder=4)

        # Device name cell
        ax.add_patch(FancyBboxPatch((CB_X + 15, cy), 40, CB_H,
                     boxstyle="round,pad=0.5",
                     fc=fc_c, ec=C_OUT, lw=1.0, zorder=3))
        ax.text(CB_X + 15 + 20, tap_y, name,
                ha="center", va="center", fontsize=8.0,
                fontweight="bold", color=C_OUT, zorder=4)

        # Spec cells: fuse, wire, load
        for xi, cw, txt in [
            (CB_X + 56.25, 17.5, fuse),
            (CB_X + 76.25, 22.5, wire),
            (CB_X + 101.25, 20, load),
        ]:
            ax.add_patch(mpatches.Rectangle((xi, cy), cw, CB_H,
                         fc="white", ec=C_OUT, lw=0.8, zorder=3))
            ax.text(xi + cw / 2, tap_y, txt,
                    ha="center", va="center", fontsize=8.0,
                    color=C_OUT, zorder=4)

        # Note cell
        nx = CB_X + NOTE_OFF
        nw = CB_W - NOTE_OFF
        ax.add_patch(mpatches.Rectangle((nx, cy), nw, CB_H,
                     fc="white", ec=C_OUT, lw=0.8, zorder=3))
        wrapped = textwrap.fill(note, width=34)
        ax.text(nx + nw / 2, tap_y, wrapped,
                ha="center", va="center", fontsize=7.2, color=C_DIM,
                linespacing=1.25, zorder=4)

    # ── Title block ──────────────────────────────────────────────────────────
    title_block(ax, "SHEET 1 OF 9",
                drawing_title="SYSTEM ONE-LINE DIAGRAM",
                subtitle="Power flow  ·  Component specifications  ·  Circuit fuse ratings  ·  Wire gauges",
                scale_note="Not to scale",
                doc_id="TBS-ELEC · Electrical & Systems")

    plt.savefig(os.path.join(DIAGRAMS_DIR, "electrical-sheet1.png"), dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet1.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────
# SHEET 2 — Container Floor Plan + Wiring Layout  (scale 1:500)
#
# ORIENTATION:
#   Container long axis (5893mm) = HORIZONTAL (left–right in plan)
#   Optical depth (2362mm)       = VERTICAL (bottom–top in plan)
#   LEFT short wall  = X=0   = CARGO DOOR end (hinged panel / light trap)
#   RIGHT short wall = X=5893= FAR END
#   BOTTOM long wall = Y=0   = PINHOLE WALL  (Yd=0)
#   TOP long wall    = Y=2362= IMAGE PLANE WALL
#   Pinhole: on BOTTOM long wall at X=2399mm (centered on film plane)
#   Image plane: on TOP long wall
#   NO vestibule shown — light trap is part of hinged-panel drawing
#   EP + BAT on pinhole wall (Yd=0); pumps on plumbing panel (Yd=1046)
# ─────────────────────────────────────────────────────────────────────────────

def draw_sheet2():
    from matplotlib.patches import Polygon as MplPolygon
    from tbs_constants import C_LEN as TBS_C_LEN, C_WID as TBS_C_WID, FP_H, PH_X as TBS_PH_X, PH_D, PH_FNO, FP_X_L, FP_X_R, ZONE_L_END, ZONE_R_START, EVAP_DUCT_X, EVAP_DUCT_D, EP_X, EP_W, BA_X, BA_W, CORRIDOR_YD_NEAR, CORRIDOR_W, PUMP_X, CPANEL_ZONE_W, IBC_COL_X, IBC_W, IBC_D, BLUE_IBC_Y, IBC_FAR_Y, DRUM_D, DRUM_R, FAN_A_YD, FAN_B_YD, FP_Y, DIAGRAMS_DIR
    from calculate_energy_budget import WHITE_LIGHT_W

    # ── mm-first coordinate system ───────────────────────────────────────────
    # Axes show mm directly.  Interior: X 0→C_LEN, Yd 0→C_WID.
    # Adapter variables let existing expressions (OX+wt, OY+cwid-wt, ix(),
    # x*S_xi, etc.) evaluate to correct mm values without rewriting every line.
    C_LEN   = TBS_C_LEN    # 5893mm
    C_WID   = TBS_C_WID    # 2362mm
    WT_MM   = 120           # mm schematic wall thickness
    PH_X_MM = TBS_PH_X     # 2399mm
    ZONE_L  = ZONE_L_END
    ZONE_R  = ZONE_R_START

    OX   = -WT_MM
    OY   = -WT_MM
    wt   = WT_MM
    clen = C_LEN + 2 * WT_MM
    cwid = C_WID + 2 * WT_MM
    S_yd = (cwid - 2 * wt) / C_WID   # = 1.0
    S_xi = (clen - 2 * wt) / C_LEN   # = 1.0
    def ix(x_mm):
        return OX + wt + x_mm * S_xi  # = x_mm

    PAD_X_L   = 1500
    PAD_X_R   = 4800
    PAD_Y_BOT = 1800
    PAD_Y_TOP = 1350
    X_LO = OX - PAD_X_L
    X_HI = OX + clen + PAD_X_R
    Y_LO = OY - PAD_Y_BOT
    Y_HI = OY + cwid + PAD_Y_TOP
    FIG_CX = (X_LO + X_HI) / 2

    FW, FH = 24.0, 12.0
    fig, ax = plt.subplots(figsize=(FW, FH), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Y_LO, Y_HI)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    # ── Page title — positioned above container ─────────────────────────────
    title_y = OY + cwid + 550
    ax.text(FIG_CX, title_y,
            "CONTAINER FLOOR PLAN & WIRING LAYOUT — TBS-001",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=TITLE_COL)
    ax.text(FIG_CX, title_y - 170,
            "Top-down plan view  ·  All dimensions in mm  "
            f"·  Pinhole on bottom long wall — optical axis crosses container width ({fmt_mm(C_WID)})",
            ha="center", va="center", fontsize=8.0, color=C_DIM)

    ph_x     = PH_X_MM
    zone_l_x = ZONE_L
    zone_r_x = ZONE_R
    fp_l_x   = FP_X_L
    fp_r_x   = FP_X_R

    # ── Container shell ───────────────────────────────────────────────────────
    ax.add_patch(mpatches.Rectangle((OX, OY), clen, cwid,
                 fc="#F8F8F4", ec=C_OUT, lw=2.5, zorder=2))
    for rx, ry, rw, rh in [
        (OX,          OY,          clen, wt),          # BOTTOM  — PINHOLE WALL
        (OX,          OY+cwid-wt,  clen, wt),          # TOP     — IMAGE PLANE WALL
        (OX,          OY+wt,       wt,   cwid-2*wt),   # LEFT    — CARGO DOOR end
        (OX+clen-wt,  OY+wt,       wt,   cwid-2*wt),   # RIGHT   — far end
    ]:
        ax.add_patch(mpatches.Rectangle((rx, ry), rw, rh,
                     fc=C_STEEL, ec=C_OUT, lw=0.5, zorder=3))

    # Wall labels on exterior faces
    ax.text(OX - 60, OY + cwid * 0.86,
            "CARGO DOOR\n(X=0)",
            fontsize=7.0, color=C_OUT, ha="right", va="center",
            fontweight="bold")
    ax.text(OX + clen + 60, OY + cwid/2,
            f"FAR END\n(X={fmt_mm(C_LEN)})",
            fontsize=7.0, color=C_DIM, ha="left", va="center")
    ax.text(OX + clen/2, OY + cwid - wt + 410,
            "20FT ISO CONTAINER  —  INTERIOR  (top-down plan)",
            fontsize=8.0, ha="center", va="top", color=C_DIM, style="italic")

    # ── Zone fills (shadow-free end zones + optical zone) ────────────────────
    int_left  = OX + wt   # drawing x of interior left face
    int_right = OX + clen - wt   # drawing x of interior right face
    int_w     = int_right - int_left   # interior drawing width
    ax.add_patch(mpatches.Rectangle(
                 (int_left, OY+wt), zone_l_x - int_left, cwid-2*wt,
                 fc="#FFF0E0", ec="none", alpha=0.55, zorder=4))   # left end zone
    ax.add_patch(mpatches.Rectangle(
                 (zone_l_x, OY+wt), zone_r_x - zone_l_x, cwid-2*wt,
                 fc="#F0FFF0", ec="none", alpha=0.45, zorder=4))   # optical zone
    ax.add_patch(mpatches.Rectangle(
                 (zone_r_x, OY+wt), int_right - zone_r_x, cwid-2*wt,
                 fc="#E8F0FF", ec="none", alpha=0.55, zorder=4))   # right end zone

    # Zone boundary lines
    for zx, zlabel in [(zone_l_x, f"X={fmt_mm(ZONE_L)}"), (zone_r_x, f"X={fmt_mm(ZONE_R)}")]:
        ax.plot([zx, zx], [OY+wt, OY+cwid-wt], color=C_DIM, lw=1.2, ls="--",
                zorder=7)
        ax.text(zx, OY+cwid-wt+40, zlabel, ha="center", va="bottom",
                fontsize=6.5, color=C_DIM)

    ax.text((int_left + zone_l_x)/2, OY + cwid - wt + 260,
            "LEFT\nEND ZONE", ha="center", va="top", fontsize=7.0,
            color="#805000", fontweight="bold", zorder=5)
    ax.text((zone_l_x + zone_r_x)/2, OY + cwid - wt + 260,
            "OPTICAL ZONE\n(film plane only)", ha="center", va="top", fontsize=7.0,
            color="#006000", fontweight="bold", zorder=5)
    ax.text((zone_r_x + int_right)/2, OY + cwid - wt + 260,
            "RIGHT\nEND ZONE", ha="center", va="top", fontsize=7.0,
            color="#004080", fontweight="bold", zorder=5)

    # ── Optical cone — pinhole to new film plane edges ────────────────────────
    cone_verts = [
        (ph_x,    OY + wt),          # pinhole on bottom long wall
        (fp_l_x,  OY + cwid - wt),   # film plane left edge
        (fp_r_x,  OY + cwid - wt),   # film plane right edge
    ]
    ax.add_patch(MplPolygon(cone_verts, closed=True,
                fc="#FFE8C0", ec="none", alpha=0.40, zorder=5))
    bbox=dict(
        boxstyle="round,pad=0.3",
        facecolor="white",
        edgecolor="none",              # "#1A1A1A" if you want a visible border
        alpha=1.0,                     # fully opaque so it masks what's under it
    )
    ax.text(ph_x, OY + cwid * 0.60,
            "OPTICAL CONE — keep clear",
            ha="center", va="center", fontsize=8.0,
            color="#8B5A00", style="italic", bbox=bbox, alpha=0.85, zorder=6)

    # ── Image plane strip — X=260–4649mm ────────────────────────────────────
    ax.add_patch(mpatches.Rectangle(
                 (fp_l_x, OY+cwid-wt-75), fp_r_x - fp_l_x, 75,
                 fc="#A8C8E8", ec=C_CL, lw=1.5, zorder=6))
    ax.text((fp_l_x+fp_r_x)/2, OY + cwid - wt - 38,
            f"FILM PLANE  X={FP_X_L}–{fmt_mm(FP_X_R)}  ({fmt_mm(FP_X_R-FP_X_L)} wide × {fmt_mm(FP_H)} H)",
            ha="center", va="center", fontsize=7.5, color=TITLE_COL,
            fontweight="bold", zorder=7)

    # ── Pinhole — bottom long wall at X=2874mm (recenterd on new film plane) ─
    ax.add_patch(plt.Circle((ph_x, OY + wt/2), 60,
                 fc="black", ec=C_OUT, lw=1.0, zorder=8))
    leader(ax, ph_x, OY + wt/2, ph_x + 520, OY - 175,
           f"PINHOLE  Ø{PH_D}\nX={fmt_mm(TBS_PH_X)}  f/{PH_FNO}",
           fs=7.5, ha="center")

    # ── NEMA inlet — positioned after EP is drawn (see below) ───────────────

    # ── Colonnade equipment ───────────────────────────────────────────────────
    # x_mm  = TBS X along long axis (0 = cargo door end = LEFT in plan)
    #          TBS coords run 0–5893mm interior-to-interior.
    #          Map to drawing interior: ex = OX + wt + x_mm * S_x.
    # yd_mm = depth from pinhole wall (0 = pinhole wall = BOTTOM in plan)
    def equip(x_mm, yd_mm, w_mm, d_mm, label, col, sublabel=""):
        ex = ix(x_mm)                  # TBS X=0 maps to interior face of left wall
        ey = OY + wt + yd_mm * S_yd   # depth from interior face of pinhole wall
        ew = w_mm * S_xi
        ed = d_mm * S_yd
        ax.add_patch(mpatches.Rectangle((ex, ey), ew, ed,
                     fc=col, ec=C_OUT, lw=1.0, zorder=5, alpha=0.88))
        cy_e = ey + ed / 2
        ax.text(ex+ew/2, cy_e + (50 if sublabel else 0), label,
                ha="center", va="center", fontsize=6.5, fontweight="bold",
                color=C_OUT, zorder=6)
        if sublabel:
            ax.text(ex+ew/2, cy_e - 60, sublabel,
                    ha="center", va="center", fontsize=5.5, color=C_DIM, zorder=6)

    # LEFT END — the light-trap drum stands outside the door plane, in its bay
    from tbs_constants import C_LT_DRUM, DRUM_CX
    drum_x, drum_y = ix(DRUM_CX), OY + wt + C_WID / 2 * S_yd
    ax.add_patch(plt.Circle((drum_x, drum_y), DRUM_R * S_xi, fc=C_LT_DRUM, ec=C_OUT, lw=1.0, zorder=5, alpha=0.88))
    ax.text(drum_x, drum_y, f"LT DRUM\n{fmt_dia(DRUM_D)}, axis X{fmt_num(DRUM_CX)}", ha="center", va="center", fontsize=6.0, fontweight="bold", color=C_OUT, zorder=6)

    # ── Ghost: hinged panel + drum in TRANSPORT position (SWUNG ~56°) ────────
    # rev10: the panel + drum REVOLVE ~56° about the Ø89 pivot (PIVOT_X, PIVOT_YD)
    # for transport — they no longer slide. Drawn as a faint swung ghost.
    import numpy as _np
    from tbs_constants import (
        PIVOT_X, PIVOT_YD, SWING_LOCK_DEG, PANEL_CENTER_T,
        PANEL_CORNER_YD_L, PANEL_CORNER_YD_R, HP_CORNER_X0, HP_CORNER_X1, HP_STILE_YD0, FAR_STRIP_YD0,
    )
    GHOST_ALPHA = 0.18
    GHOST_EC = "#808080"
    GHOST_LS = (0, (4, 3))   # dashed

    def _sw(X, Yd):
        t = _np.radians(SWING_LOCK_DEG); c, s = _np.cos(t), _np.sin(t)
        return (PIVOT_X + (X - PIVOT_X) * c - (Yd - PIVOT_YD) * s,
                PIVOT_YD + (X - PIVOT_X) * s + (Yd - PIVOT_YD) * c)
    def _pt(X, Yd):                      # physical (X, Yd) -> draw pixel
        Xs, Yds = _sw(X, Yd)
        return (ix(Xs), OY + wt + Yds * S_yd)

    # Swinging leaf — stepped profile rotated about the pivot (each zone a swung polygon); the fixed
    # left box and the fixed far box stay at the door plane
    for (yd_lo, yd_hi, x_lo, x_hi) in [
        (HP_STILE_YD0, PANEL_CORNER_YD_L, HP_CORNER_X0, HP_CORNER_X1),
        (PANEL_CORNER_YD_L, PANEL_CORNER_YD_R, 0, PANEL_CENTER_T),
        (PANEL_CORNER_YD_R, FAR_STRIP_YD0, HP_CORNER_X0, HP_CORNER_X1),
    ]:
        poly = [_pt(x_lo, yd_lo), _pt(x_hi, yd_lo), _pt(x_hi, yd_hi), _pt(x_lo, yd_hi)]
        ax.add_patch(mpatches.Polygon(poly, closed=True,
                     fc="#B0A090", ec=GHOST_EC, lw=1.0, ls=GHOST_LS,
                     alpha=GHOST_ALPHA, zorder=4))

    # Drum — swung center
    gd_cx, gd_cy = _pt(DRUM_CX, C_WID / 2)
    gd_r = DRUM_R * S_xi
    ax.add_patch(plt.Circle((gd_cx, gd_cy), gd_r,
                 fc=C_LT_DRUM, ec=GHOST_EC, lw=1.0, ls=GHOST_LS,
                 alpha=GHOST_ALPHA, zorder=4))

    # Label
    ax.text(gd_cx + 110, gd_cy + 60, f"Panel + drum\n(swung {SWING_LOCK_DEG}°, transport)",
            ha="center", va="center", fontsize=6.0, color="#808080",
            style="italic", zorder=5)

    # PINHOLE WALL — duct penetration (evap cooler now external)
    duct_cx = ix(EVAP_DUCT_X)
    duct_cy = OY + wt / 2
    duct_r = EVAP_DUCT_D / 2
    ax.add_patch(plt.Circle((duct_cx, duct_cy), duct_r,
                 fc=C_EVAP, ec=C_OUT, lw=1.2, zorder=7))
    ax.text(duct_cx, duct_cy, "E",
            ha="center", va="center", fontsize=6.5, fontweight="bold",
            color=C_OUT, zorder=8)

    # CORRIDOR PUMPS (Yd=1046) — P-01/02/03/05 + ACC (P-04 + the filters are on the pinhole wall)
    equip(PUMP_X, CORRIDOR_YD_NEAR, CPANEL_ZONE_W, CORRIDOR_W,
          "C", C_PUMP)
    ax.text(ix(PUMP_X + CPANEL_ZONE_W) + 40, OY + wt + (CORRIDOR_YD_NEAR + CORRIDOR_W / 2) * S_yd, "Corridor pumps",
            ha="left", va="center", fontsize=5.5, color=C_DIM, zorder=6)

    # RIGHT END ZONE — 4× IBC in 2×2 stack
    # Near column: Blue #1 on top, Brown on bottom
    equip(IBC_COL_X, BLUE_IBC_Y, IBC_W, IBC_D, "IBC-1 BLUE\n+ IBC-3 BROWN",
          C_BLUE_IBC, f"Near column  Yd={BLUE_IBC_Y}–{BLUE_IBC_Y + IBC_D}")
    # Far column: Blue #2 on top, Waste on bottom — 270mm plumbing corridor between columns
    # Plan view sees top tier (Blue #2)
    equip(IBC_COL_X, IBC_FAR_Y, IBC_W, IBC_D, "IBC-2 BLUE\n+ IBC-4 WASTE",
          C_BLUE_IBC, f"Far column  Yd={IBC_FAR_Y}–{IBC_FAR_Y + IBC_D}")

    # ── EP + BAT wall-mounted on interior face of pinhole wall (Yd=0) ────────
    WALL_MOUNT_H = wt * 0.55   # shallow depth for wall-mounted box
    EP_DX = ix(EP_X)
    EP_DW = EP_W * S_xi
    ax.add_patch(mpatches.Rectangle((EP_DX, OY + wt), EP_DW, WALL_MOUNT_H,
                 fc=C_ELEC, ec=C_OUT, lw=1.0, zorder=7))

    BA_DX = ix(BA_X)
    BA_DW = BA_W * S_xi
    ax.add_patch(mpatches.Rectangle((BA_DX, OY + wt), BA_DW, WALL_MOUNT_H,
                 fc=C_BATT, ec=C_OUT, lw=1.0, zorder=7))

    # ── External power panel — fabricated penetration box in the pinhole wall ──
    from tbs_constants import PWR_PANEL_X, PWR_PANEL_W
    PP_DX = ix(PWR_PANEL_X)
    PP_DW = PWR_PANEL_W * S_xi
    PP_DH = wt                             # box front-face at the wall face
    PP_DY = OY                             # sits in the wall itself
    ax.add_patch(mpatches.Rectangle((PP_DX, PP_DY), PP_DW, PP_DH,
                 fc=C_ALUM, ec=C_OUT, lw=1.2, zorder=7))
    ax.text(PP_DX + PP_DW / 2, PP_DY + PP_DH / 2, "EXT\nPWR",
            ha="center", va="center", fontsize=6.5,
            fontweight="bold", color=C_OUT, zorder=8)
    # Cable routing from panel to EP (interior)
    ax.plot([PP_DX + PP_DW / 2, PP_DX + PP_DW / 2],
            [PP_DY + PP_DH, OY + wt + WALL_MOUNT_H],
            color="#808080", lw=1.2, ls=":", zorder=4)

    # ── Fans ──────────────────────────────────────────────────────────────────
    # Fan A — EXHAUST: RIGHT short wall = sealed end (X=C_LEN), Yd=FAN_A_YD (above the X1 fill port, in the plumbing corridor)
    FA_X = OX + clen - wt/2
    FA_Y = OY + wt + FAN_A_YD * S_yd
    ax.add_patch(plt.Circle((FA_X, FA_Y), 110,
                 fc=C_ALUM, ec=C_OUT, lw=1.2, zorder=5))
    ax.text(FA_X, FA_Y, "A",
            ha="center", va="center", fontsize=9, fontweight="bold",
            color=C_OUT, zorder=6)

    # Fan B — INTAKE: LEFT short wall = cargo door panel (X=0), Yd=FAN_B_YD (centered on the swinging Fan-B panel), near corner, LOW
    FB_X = OX + wt/2
    FB_Y = OY + wt + FAN_B_YD * S_yd
    ax.add_patch(plt.Circle((FB_X, FB_Y), 110,
                 fc=C_ALUM, ec=C_OUT, lw=1.2, zorder=5))
    ax.text(FB_X, FB_Y, "B",
            ha="center", va="center", fontsize=9, fontweight="bold",
            color=C_OUT, zorder=6)

    # Safelight D — three ceiling-mounted N–S strips at SAFE_XS
    # Offset ~100mm from the white tray strips (600/2350) to avoid visual overlap
    # Each shortened to stay clear of optical cone at its X position
    SL_STRIPS = [
        (SAFE_XS[0], 1800),   # near cargo door — cone limit at Yd≈1889, stop at 1800
        (SAFE_XS[1], 2100),   # near pinhole — cone limit at Yd≈2174, stop at 2100
        (SAFE_XS[2], 2100),   # far end — cone limit at Yd≈2730, stop at 2100
    ]
    SL_STRIP_W = 20    # strip width along X (mm)
    SL_POSITIONS = [s[0] for s in SL_STRIPS]   # for component key reference
    for sl_x_mm, sl_yd_max in SL_STRIPS:
        sl_dx = ix(sl_x_mm)
        sl_dw = max(SL_STRIP_W * S_xi, 40)
        sl_dy1 = OY + wt + 25
        sl_dy2 = OY + wt + sl_yd_max * S_yd
        ax.add_patch(mpatches.Rectangle((sl_dx, sl_dy1), sl_dw, sl_dy2 - sl_dy1,
                     fc="#FFD700", ec=C_OUT, lw=0.8, zorder=5))
        ax.text(sl_dx - 30, (sl_dy1 + sl_dy2) / 2, "D",
                ha="right", va="center", fontsize=6.5, fontweight="bold", color=C_OUT)

    # ── White LED strips (Circuit F) — 4× COB runs: 2 over the tray + 2 bracketing the corridor ──
    C_LED = "#FFFFF0"
    WL_STRIP_W = 20          # strip width (mm)
    WL_CORR_X0, WL_CORR_X1 = IBC_COL_X, IBC_COL_X + WHITE_LED_CORR_L   # E–W IBC/plumbing-corridor runs
    # tray strips — thin N–S rectangles
    wl_ty1 = OY + wt + WHITE_LED_TRAY_YD * S_yd
    wl_ty2 = OY + wt + (WHITE_LED_TRAY_YD + WHITE_LED_TRAY_L) * S_yd
    for wl_x in WHITE_LED_TRAY_X:
        wl_dx = ix(wl_x)
        wl_dw = max(WL_STRIP_W * S_xi, 40)
        ax.add_patch(mpatches.Rectangle((wl_dx, wl_ty1), wl_dw, wl_ty2 - wl_ty1,
                     fc=C_LED, ec=C_OUT, lw=0.8, zorder=5, alpha=0.9))
        ax.text(wl_dx + wl_dw + 30, wl_ty1 + 60, "F",
                ha="left", va="center", fontsize=6.5, fontweight="bold",
                color=C_OUT, zorder=6)
    # 2 corridor strips — thin E–W rectangles either side of the plumbing panel
    wl_cx0, wl_cx1 = ix(WL_CORR_X0), ix(WL_CORR_X1)
    wl_cd = max(WL_STRIP_W * S_yd, 40)
    for wl_yd in WHITE_LED_CORR_YD:
        wl_cy = OY + wt + wl_yd * S_yd
        ax.add_patch(mpatches.Rectangle((min(wl_cx0, wl_cx1), wl_cy), abs(wl_cx1 - wl_cx0), wl_cd,
                     fc=C_LED, ec=C_OUT, lw=0.8, zorder=5, alpha=0.9))
    ax.text((wl_cx0 + wl_cx1) / 2, wl_cy - 15, "F",
            ha="center", va="top", fontsize=6.5, fontweight="bold",
            color=C_OUT, zorder=6)

    # ── Pull-cord switches — pinhole wall side, near EP ────────────────────
    PS_X_MM = (PULL_SW_X[0] + PULL_SW_X[1]) / 2 + 20   # pair center (cords at switch X + 20)
    PS_YD   = PULL_SW_YD     # just off pinhole wall
    PS_SZ   = 55     # symbol radius (mm)
    C_SWITCH = "#E0E0FF"
    for si, (sw_label, sw_x_off) in enumerate([("D", -40), ("F", 40)]):
        sx = ix(PS_X_MM + sw_x_off)
        sy = OY + wt + PS_YD * S_yd
        ax.add_patch(mpatches.Circle((sx, sy), PS_SZ,
                     fc=C_SWITCH, ec=C_OUT, lw=1.0, zorder=7))
        ax.text(sx, sy, sw_label,
                ha="center", va="center", fontsize=6.0, fontweight="bold",
                color=C_OUT, zorder=8)
    # Pull switch leader
    ps_mid_x = ix(PS_X_MM)
    leader(ax, ps_mid_x, OY + wt + PS_YD * S_yd,
           ps_mid_x - 420, OY + cwid * 0.22,
           "Pull-cord switches\nD=safelight\nF=white",
           fs=6.5, color="#606080")

    # ── Cable trunk — on the near top side rail's inner face, outside the optical cone ──
    from tbs_constants import CEIL_TRUNK_YD0, CEIL_TRUNK_YD1
    TK_Y  = OY + wt + (CEIL_TRUNK_YD0 + CEIL_TRUNK_YD1) / 2
    TK_X1 = OX + wt + 25
    TK_X2 = OX + clen - wt - 25
    ax.plot([TK_X1, TK_X2], [TK_Y, TK_Y],
            color=C_PIPE, lw=4.5, solid_capstyle="round", zorder=6)
    TK_LBL_X = (TK_X1 + TK_X2) / 2 + 1400          # below the wall, right of the pinhole callout
    leader(ax, TK_LBL_X, TK_Y, TK_LBL_X, OY - 40,
           f"40×25mm PVC cable trunk — on the near top side rail (Yd{CEIL_TRUNK_YD0:g}–{CEIL_TRUNK_YD1:g})\noutside optical cone",
           fs=7.0, color=C_PIPE, ha="center", va="top")

    # ── Circuit runs off the trunk, in their circuit colors, from the 3D model's own route points (plan = X, Yd) ──
    DUCT_CX = ix(EVAP_DUCT_X)
    PUMP_CX = ix(PUMP_X + CPANEL_ZONE_W / 2)
    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
    import generate_electrical_model as em
    import generate_pinhole_water_panel as pw
    import generate_corridor_water_panel as cwp

    def plan_run(pts, col, ls="-", lw=1.8, z=5):
        ax.plot([ix(p[0]) for p in pts], [OY + wt + p[1] * S_yd for p in pts], color=col, lw=lw, ls=ls,
                solid_capstyle="round", zorder=z)

    for cct in ("A", "B"):                                   # fans: fuse → trunk → across the ceiling → down onto the load
        _pts = em._run_points(cct, em.LOADS[cct])
        plan_run(_pts[next(k for k, q in enumerate(_pts) if q[2] == em.CCT_TRUNK_Z[cct]):], em.CCT[cct][0])
    plan_run([(FA_X - ix(0) - 110, FAN_A_YD), (em.LOADS["A"][0], FAN_A_YD)], em.CCT["A"][0])   # Fan A body → the wall symbol
    bx = em._FANB_BOX_X                                      # Fan B: wall box + coiled cord out to the fan on the swinging panel
    ax.add_patch(mpatches.Rectangle((ix(bx - 40), OY + wt), 80, 60, fc=em.CCT["B"][0], ec=C_OUT, lw=0.8, zorder=6))
    plan_run([q[:2] for q in em.fan_b_flex_points()], em.CCT["B"][0], ls="--")
    leader(ax, ix(bx), OY + wt + 30, OX - 1240, OY + wt + 230, "Fan B wall box\n+ coiled cord (Cct B)", fs=6.0, color=em.CCT["B"][0])
    plan_run([(pw.DIST_BLOCK_X, em.CCT_TRUNK_YD["C1"]), (pw.DIST_BLOCK_X, cwp.CTR_Y)], C_CCT_C1, lw=2.2)   # C1: trunk → across to the corridor block
    plan_run([(pw.P04_DROP_X, 20), (pw.P04_DROP_X, 60), (pw.P04_BODY_X, 60), (pw.P04_BODY_X, pw.SROW_YD)], C_CCT_C2, lw=2.2)   # C2: P-04 branch
    ax.add_patch(mpatches.Rectangle((ix(pw.P04_BODY_X - 50), OY + wt + pw.SROW_YD - 30), 100, 60, fc=C_CCT_C2, ec=C_OUT, lw=0.8, zorder=6))
    leader(ax, ix(pw.P04_BODY_X), OY + wt + pw.SROW_YD + 30, ix(pw.P04_BODY_X) + 200, OY + wt + 760,
           "P-04 tray drain (Cct C2)\nfilter skid", fs=6.0, color=C_CCT_C2)
    plan_run([(p[0], p[1]) for p in em.wire_points("120V")], "#E8884A", lw=1.6)   # E: inverter AC line → external-panel GFCI
    ax.plot([ix(em.wire_points("120V")[-1][0]), DUCT_CX], [OY + wt / 2, OY + wt / 2], color="#E8884A", lw=1.6, ls="--", zorder=5)   # GFCI → cooler cord (outside)
    for x_end, yd_end, _ in em.SAFE_ENDS:                    # D / F fixtures: a drop off the trunk to each
        plan_run([(x_end, em.CCT_TRUNK_YD["D"]), (x_end, yd_end)], em.CCT["D"][0], lw=1.4)
    for x_end, yd_end, _ in em.LED_ENDS:
        plan_run([(x_end, em.CCT_TRUNK_YD["F"]), (x_end, yd_end)], em.CCT["F"][0], lw=1.4)
    ax.plot([ix(PS_X_MM), ix(PS_X_MM)], [TK_Y, OY + wt + PS_YD * S_yd], color=C_PIPE, lw=1.0, ls=":", zorder=4)   # pull-cord switches

    # ── Component leaders — label every key item on the diagram ────────────────
    # EP — Electrical panel
    leader(ax, EP_DX + 50, OY + wt + WALL_MOUNT_H,
           EP_DX - EP_DW - 75, OY + cwid * 0.32,
           "Electrical panel (EP)\nMPPT + fuse block\nPinhole wall face",
           fs=6.5, color=C_ELEC)
    # BAT — Battery bank
    leader(ax, BA_DX + BA_DW * 0.9, OY + wt + WALL_MOUNT_H,
           BA_DX - BA_DW * 0.1, OY + cwid * 0.25,
           "Battery bank (BAT)\n1×100Ah LiFePO4 + 2nd-pack slot",
           fs=6.5, color=C_BATT)
    # Fan A — Exhaust (far end wall)
    leader(ax, FA_X + 50, FA_Y + 50,
           FA_X + 600, FA_Y + 250,
           f"Exhaust fan (A)\nOD172SAP  {FAN_DRAW_W:g}W",
           fs=6.5, ha="right")
    # Fan B — Intake (cargo door panel)
    leader(ax, FB_X - 50, FB_Y + 50,
           FB_X - 480, FB_Y + 220,
           f"Intake fan (B)\nOD172SAP  {FAN_DRAW_W:g}W",
           fs=6.5)
    # Pump — Cct C1 (corridor pumps on the plumbing panel)
    leader(ax, PUMP_CX, OY + wt + (CORRIDOR_YD_NEAR + CORRIDOR_W/2) * S_yd,
           PUMP_CX + 275, OY + cwid * 0.60,
           "Water pumps (C)\n12V DC  100W\ncorridor + P-04 (skid)",
           fs=6.5, lbl_bg=True, color=C_PUMP)
    # Safelight — Cct D (label middle strip)
    sl_ldr_x = ix(SL_POSITIONS[1] + SL_STRIP_W / 2)
    sl_ldr_y = OY + cwid * 0.5
    leader(ax, sl_ldr_x, sl_ldr_y,
           sl_ldr_x * 0.7, OY + cwid * 0.55,
           "Safelight (D)\n3× red LED strips\nceiling, N–S",
           fs=6.5, color="#B8960A")
    # Evap cooler — Cct E (external, duct penetration)
    leader(ax, DUCT_CX, OY + wt / 2,
           DUCT_CX * 0.1 - 260, OY - 200,
           f"Evap cooler (E)\n120V AC {EVAP_COOLER_W_AC}W via inverter\nExternal + duct",
           fs=6.5, color=C_EVAP)
    # LED strips — Cct F (label the middle tray strip)
    led_mid_cx = ix(WHITE_LED_TRAY_X[-1])
    led_mid_cy = OY + wt + ((WHITE_LED_TRAY_YD + WHITE_LED_TRAY_L) * 0.5) * S_yd
    leader(ax, ix(WHITE_LED_TRAY_X[0]), led_mid_cy,
           ix(WHITE_LED_TRAY_X[0]) + 100, OY + cwid * 0.40,
           f"LED strips (F)\n{WL_TRAY_N + WL_CORR_N}× COB  4000K white\n{WL_TRAY_N} tray + {WL_CORR_N} corridor",
           fs=6.5, color="#808000")
    # External power panel
    leader(ax, PP_DX + PP_DW * 4/5, PP_DY + (PP_DH * 0.5),
           PP_DX + PP_DW * 1.75, PP_DY - 175,
           "External power panel\n3×MC4 + shore/cooler NEMA\nPenetration box (face-mounted)",
           fs=6.5, color="#806030", ha="center")

    # ── Solar panels — exterior (below container in plan) ─────────────────────
    SP_X2 = OX + clen * 0.25
    SP_Y2 = OY - 575
    SP_W2 = clen * 0.50
    SP_H2 = 250
    ax.add_patch(FancyBboxPatch((SP_X2, SP_Y2), SP_W2, SP_H2,
                 boxstyle="round,pad=20", fc=C_SOLAR, ec=C_OUT, lw=1.8, zorder=3))
    ax.text(SP_X2+SP_W2/2, SP_Y2+SP_H2/2,
            "SOLAR PANELS  (3×200W)  —  EXTERIOR, SOUTH-FACING",
            ha="center", va="center", fontsize=8.5, fontweight="bold",
            color=C_OUT, zorder=4)
    ax.annotate("", xy=(PP_DX + PP_DW / 2, PP_DY + PP_DH),
                xytext=(SP_X2, SP_Y2+SP_H2),
                arrowprops=dict(arrowstyle="-|>", color=C_PV_POS, lw=1.8,
                                connectionstyle="arc3,rad=-0.15"), zorder=4)
    ax.text(SP_X2 - 100, (SP_Y2+SP_H2 + PP_DY)/2,
            "PV cable  10 AWG / MC4\nvia ext. power panel",
            fontsize=7.0, color=C_PV_POS, ha="right", va="center")

    # ── Dimension lines ───────────────────────────────────────────────────────
    DIM_Y = OY - 300
    DIM_X = OX - 210

    draw_dim_h(ax, OX, OX+clen, DIM_Y-600, f"{fmt_mm(C_LEN)}  (container interior length)",
               above=False, fs=7.5)
    draw_dim_h(ax, fp_l_x, fp_r_x, DIM_Y - 425,
               f"Film plane  {fmt_mm(FP_X_R-FP_X_L)}",
               above=False, fs=7.5)
    draw_dim_v(ax, ix(DRUM_CX - DRUM_R) - 590, OY, OY+cwid,  f"{fmt_mm(C_WID)}  (optical depth / interior width)", fs=7.5)

    # ── Component key (right of container) ───────────────────────────────────
    KX = C_LEN + WT_MM + 1550
    KY = OY + cwid + 250
    ax.text(KX, KY + 140, "COMPONENT KEY",
            ha="left", va="center", fontsize=9.5, fontweight="bold", color=C_OUT)
    ax.plot([KX, KX + 2900], [KY + 25, KY + 25], color=C_OUT, lw=1.0)

    key_rows = [
        ("EP",    C_ELEC,    "ELECTRICAL PANEL (EP)",
         f"EP panel  |  MPPT + fuse block  |  Pinhole wall face, X={fmt_mm(EP_X)}"),
        ("BAT",   C_BATT,    "BATTERY BANK (BAT)",
         f"1×100Ah LiFePO4 12V (std; busbar wired for a 2nd pack)  |  Pinhole wall face, X={fmt_mm(BA_X)}"),
        ("A",     C_ALUM,    "EXHAUST FAN — Cct A",
         f"Orion OD172SAP axial  |  10A / 12 AWG / {FAN_DRAW_W:g}W  |  Sealed end wall (X={fmt_mm(C_LEN)}), above X1  |  Yd={fmt_mm(FAN_A_YD)}"),
        ("B",     C_ALUM,    "INTAKE FAN — Cct B",
         f"Orion OD172SAP axial  |  10A / 12 AWG / {FAN_DRAW_W:g}W  |  Cargo door panel (X=0), low  |  Yd={fmt_mm(FAN_B_YD)}"),
        ("C1/C2", C_PUMP,    "PUMPS — Cct C1 + C2",
         f"P-01/02/03/05 corridor (C1, 15A/14 AWG) + P-04 tray drain (C2, 10A/14 AWG)  |  12V DC  |  2-pole master switch"),
        ("D",     "#FFD700", "SAFELIGHT — Cct D",
         f"3× red LED strips  |  5A / 12 AWG / {SAFELIGHT_W}W  |  Ceiling N–S at X≈{', '.join(str(x) for x in SL_POSITIONS)}"),
        ("E",     C_EVAP,    "EVAP COOLER — Cct E",
         f"120V AC {EVAP_COOLER_W_AC}W via inverter ({EVAP_COOLER_W_BUS}W on 12V bus)  |  40A / 8 AWG DC + GFCI  |  duct at X={fmt_mm(EVAP_DUCT_X)}"),
        ("F",     C_LED,     "WHITE LED STRIPS — Cct F",
         f"{WL_TRAY_N + WL_CORR_N}× COB strips ({WL_TRAY_N} tray + {WL_CORR_N} corridor)  |  15A / 12 AWG / {WHITE_LIGHT_W}W  |  Pull-cord switch, non-operational only"),
        ("D/F",   C_SWITCH,  "PULL-CORD SWITCHES",
         f"Pull-chain switches (relay coils)  |  D=safelight, F=white light  |  Left of EP (cleared), X≈{round(PS_X_MM)}mm"),
        ("EXT\nPWR",C_ALUM,"EXTERNAL POWER PANEL",
         "3×MC4 PV + shore inlet + NEMA 5-15R + E-stop  |  Fabricated penetration box  |  Pinhole wall"),
    ]
    for j, (badge, bc, title_k, spec) in enumerate(key_rows):
        ky = KY - 140 - j * 250
        ax.add_patch(mpatches.Rectangle((KX, ky-100), 250, 220,
                     fc=bc, ec=C_OUT, lw=0.9, zorder=4))
        ax.text(KX+125, ky+5, badge,
                ha="center", va="center", fontsize=8.0,
                fontweight="bold", color=C_OUT, zorder=5)
        ax.text(KX+325, ky+20, title_k,
                ha="left", va="center", fontsize=8.5,
                fontweight="bold", color=C_OUT)
        ax.text(KX+325, ky-60, spec,
                ha="left", va="center", fontsize=7.5, color=C_DIM)

    # ── Drawing notes ──────────────────────────────────────────────────────────
    notes = [
        "DRAWING NOTES:",
        f"1. Pinhole at X={fmt_mm(TBS_PH_X)} on bottom long wall (recentered on new film plane). "
        f"Film plane X={FP_X_L}\u2013{fmt_mm(FP_X_R)} ({fmt_mm(FP_X_R-FP_X_L)} wide) at Yd={fmt_mm(FP_Y)} (racked back). f/{PH_FNO}.",
        f"2. Shadow-free end zones: Left X=0\u2013{fmt_mm(FP_X_L)} (light trap), "
        f"Right X={FP_X_R}\u2013{fmt_mm(C_LEN)} (IBCs only). Evap cooler external via "
        f"{fmt_dia(EVAP_DUCT_D)} duct at X={fmt_mm(EVAP_DUCT_X)}. Amber cone \u2014 keep entirely clear.",
        "3. Cable trunk (40\u00d725mm PVC) on the near top side rail's inner face \u2014 outside "
        "the optical cone. Drops (10mm corrugated loom) to each device.",
        f"4. Light trap (housed revolving door, {fmt_dia(DRUM_D)} vertical axis) in left end zone \u2014 "
        "integral to cargo-door hinged panel. See Hinged Panel drawings (\u00a712).",
        "5. Circuit F (white LED strips) and Circuit D (safelight) are independently switched "
        "via pull-cord ceiling switches on the pinhole wall. White light must be off during operation.",
    ]
    draw_notes(ax, notes, 6200, Y_LO + 1250, spacing=80,
               fs=7, width=4250, font={"fontfamily": "monospace"})

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 2 OF 9",
                drawing_title="CONTAINER FLOOR PLAN & WIRING LAYOUT",
                subtitle="Top-down plan  ·  End-zone layout  ·  Optical cone clear",
                scale_note="Axes in mm  (approx 1:500)",
                doc_id="TBS-ELEC · Electrical & Systems")

    plt.savefig(f"{DIAGRAMS_DIR}/electrical-sheet2.png", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet2.png  Done.")



# ─────────────────────────────────────────────────────────────────────────────
# SHEET 3 — Pinhole Wall Interior Elevation
#
# ORIENTATION:
#   Viewer stands inside container looking toward the pinhole wall (Yd=0).
#   Horizontal axis = container X mirrored (0=cargo door RIGHT, 5893=far end LEFT).
#   Vertical axis = Z (0=floor, 2388=ceiling).
#   Equipment mounted on the wall face is drawn at actual X and Z positions.
# ─────────────────────────────────────────────────────────────────────────────

def _ceiling_fixing_details(ax, x0, ztop, width, zbot):
    """Sheet 3 insets — DETAIL A: section through the pinhole-wall ceiling corner at the EP riser (the trunk on the near top
    side rail, the riser cables stepping under the rail into it, a pull-switch box and the filter heads beyond); DETAIL B: a
    cable P-clip on a CD-welded stud on the wall's inner flat. mm throughout, to scale."""
    import generate_electrical_model as em
    from tbs_constants import (TOP_RAIL_Z0, TOP_RAIL_NEAR_YD0, TOP_RAIL_NEAR_YD1, CONTAINER_TOP_RAIL_T, CONTAINER_ROOF_SHEET_T,
                               CONTAINER_WALL_SHEET_T, CEIL_TRUNK_YD0, CEIL_TRUNK_YD1, CEIL_TRUNK_Z0, CEIL_TRUNK_Z1,
                               CEIL_TRUNK_SCREW_Z, CEIL_TRUNK_SCREW_SP, IBC_BC_SCREW_L, IBC_BC_SCREW_HEAD_D, IBC_BC_SCREW_HEAD_H,
                               EP_RISER_D, EP_RISER_Z1, MSW_BOX_H, MSW_BOX_D, MSW_BOX_EAR_SPAN, MSW_BOX_EAR_T,
                               CD_STUD_M4_D, CD_STUD_M4_L, CD_STUD_M5_D, CD_STUD_M5_L, CD_STUD_M5_LONG_L, CD_NUT_M5_FLANGE_D, CD_NUT_M5_H,
                               CONTAINER_CORRUGATION_DEPTH, RISER_SLEEVE_OD, WALL_SLEEVE_L,
                               PWP_FILTER_TOP_Z, PWP_FILTER_YD, PWP_FILTER_RAIL_CLR, BB_OD, PULL_SW_X, C_HGT)
    fs, steel, pvc, ghost = 5.4, "#C8C8CE", "#9AA3AD", (0, (3, 2))
    roof = C_HGT
    # ── DETAIL A ──
    wa = width * 0.42
    axa = ax.inset_axes([x0, zbot, wa, ztop - zbot], transform=ax.transData)
    axa.set_aspect("equal"); axa.axis("off")
    ylo, yhi = TOP_RAIL_NEAR_YD0 - 30, PULL_SW_YD + 20 + MSW_BOX_EAR_SPAN / 2 + 40
    zlo, zhi = EP_RISER_Z1 - 40, roof + 30
    axa.set_xlim(ylo, yhi); axa.set_ylim(zlo, zhi)
    rt, wt_, st = CONTAINER_TOP_RAIL_T, CONTAINER_WALL_SHEET_T, CONTAINER_ROOF_SHEET_T
    axa.add_patch(mpatches.Rectangle((-CONTAINER_CORRUGATION_DEPTH, zlo), wt_, TOP_RAIL_Z0 - zlo, fc=steel, ec=C_OUT, lw=0.8))   # the riser stands over a hollow
    axa.plot([0, 0], [zlo, TOP_RAIL_Z0], color=C_DIM, lw=0.6, ls=ghost)                                          # inner flat, beyond
    axa.add_patch(mpatches.Rectangle((TOP_RAIL_NEAR_YD0, TOP_RAIL_Z0), TOP_RAIL_NEAR_YD1 - TOP_RAIL_NEAR_YD0, roof - TOP_RAIL_Z0,
                                     fc=steel, ec=C_OUT, lw=1.0, hatch="////"))
    axa.add_patch(mpatches.Rectangle((TOP_RAIL_NEAR_YD0 + rt, TOP_RAIL_Z0 + rt), TOP_RAIL_NEAR_YD1 - TOP_RAIL_NEAR_YD0 - 2 * rt,
                                     roof - TOP_RAIL_Z0 - 2 * rt, fc="white", ec=C_OUT, lw=0.6))
    axa.add_patch(mpatches.Rectangle((TOP_RAIL_NEAR_YD0, roof), yhi - TOP_RAIL_NEAR_YD0, st, fc=steel, ec=C_OUT, lw=0.8))   # roof sheet
    axa.add_patch(mpatches.Rectangle((CEIL_TRUNK_YD0, CEIL_TRUNK_Z0), CEIL_TRUNK_YD1 - CEIL_TRUNK_YD0, CEIL_TRUNK_Z1 - CEIL_TRUNK_Z0,
                                     fc="#E4E8EC", ec=C_OUT, lw=1.0))
    sh = CEIL_TRUNK_YD0 + 1.5
    axa.plot([sh - IBC_BC_SCREW_L, sh], [CEIL_TRUNK_SCREW_Z] * 2, color=C_OUT, lw=1.6, solid_capstyle="butt")
    axa.add_patch(mpatches.Rectangle((sh, CEIL_TRUNK_SCREW_Z - IBC_BC_SCREW_HEAD_D / 2), IBC_BC_SCREW_HEAD_H, IBC_BC_SCREW_HEAD_D,
                                     fc=C_OUT, ec=C_OUT))
    axa.add_patch(mpatches.Rectangle((0, zlo), EP_RISER_D, EP_RISER_Z1 - zlo, fc="#E4E8EC", ec=C_OUT, lw=1.0))   # wall riser top
    fix = em.riser_fix_zs()[-1]
    axa.add_patch(mpatches.Rectangle((-WALL_SLEEVE_L, fix - RISER_SLEEVE_OD / 2), WALL_SLEEVE_L, RISER_SLEEVE_OD, fc="#F4F2E8", ec=C_OUT, lw=0.7))
    axa.add_patch(mpatches.Rectangle((-WALL_SLEEVE_L, fix - CD_STUD_M5_D / 2), CD_STUD_M5_LONG_L, CD_STUD_M5_D, fc=steel, ec=C_OUT, lw=0.8))
    axa.add_patch(mpatches.Rectangle((1.5, fix - CD_NUT_M5_FLANGE_D / 2), CD_NUT_M5_H, CD_NUT_M5_FLANGE_D, fc=C_OUT, ec=C_OUT))
    for c in ("C1", "F", "B", "D", "A"):
        q = em.riser_top(c, zlo)
        axa.plot([p[1] for p in q], [p[2] for p in q], color=em.CCT[c][0], lw=1.4, solid_joinstyle="round", zorder=4)
    for c, ty in em.CCT_TRUNK_YD.items():
        axa.add_patch(mpatches.Circle((ty, em.CCT_TRUNK_Z[c]), em.PUMP_FEED_R if c == "C1" else em.CCT_WIRE_R, fc=em.CCT[c][0], ec=C_OUT, lw=0.3, zorder=5))
    cy = PULL_SW_YD + 20                                                                         # a pull-switch box, beyond
    axa.add_patch(mpatches.Rectangle((cy - MSW_BOX_H / 2, roof - MSW_BOX_D), MSW_BOX_H, MSW_BOX_D, fc="none", ec=C_OUT, lw=0.8, ls=ghost))
    axa.add_patch(mpatches.Rectangle((cy - MSW_BOX_EAR_SPAN / 2, roof - MSW_BOX_EAR_T), MSW_BOX_EAR_SPAN, MSW_BOX_EAR_T, fc="none",
                                     ec=C_OUT, lw=0.8, ls=ghost))
    for sgn in (-1, 1):
        sy = cy + sgn * (MSW_BOX_H + MSW_BOX_EAR_SPAN) / 4
        axa.plot([sy, sy], [roof, roof - CD_STUD_M4_L], color=C_OUT, lw=CD_STUD_M4_D / 3)
    fy0 = PWP_FILTER_YD - BB_OD / 2                                                              # the filter heads, beyond
    axa.plot([fy0, fy0, yhi], [zlo, PWP_FILTER_TOP_Z, PWP_FILTER_TOP_Z], color=C_DIM, lw=0.8, ls=ghost)
    draw_dim_v(axa, ylo + 8, TOP_RAIL_Z0, roof, fmt_mm(roof - TOP_RAIL_Z0), fs=fs)
    draw_dim_v(axa, CEIL_TRUNK_YD1 + 6, CEIL_TRUNK_Z0, CEIL_TRUNK_Z1, fmt_mm(CEIL_TRUNK_Z1 - CEIL_TRUNK_Z0), fs=fs, right=True)
    draw_dim_h(axa, CEIL_TRUNK_YD0, CEIL_TRUNK_YD1, roof + st + 8, fmt_mm(CEIL_TRUNK_YD1 - CEIL_TRUNK_YD0), fs=fs, above=True)
    fdx = CEIL_TRUNK_YD1 + 20
    axa.plot([TOP_RAIL_NEAR_YD1, fdx + 4], [TOP_RAIL_Z0] * 2, color=C_DIM, lw=0.5, ls=(0, (1, 2)))
    draw_dim_v(axa, fdx, PWP_FILTER_TOP_Z, TOP_RAIL_Z0, fmt_mm(PWP_FILTER_RAIL_CLR), fs=fs, right=True)
    tx, lz = yhi + 6, [zhi - 8 - k * (zhi - zlo - 24) / 4 for k in range(5)]
    for tip, ty_, txt in (((TOP_RAIL_NEAR_YD0 + rt, roof - rt), lz[0], "NEAR TOP SIDE RAIL 60×60×3 RHS (assumed — measure)"),
                          ((CEIL_TRUNK_YD1, CEIL_TRUNK_Z1 - 6), lz[1],
                           f"40×25 PVC TRUNK, base on the rail face — #12 410 SS drilling screw\nthrough the base into the rail, ~{CEIL_TRUNK_SCREW_SP}mm apart; no saddle straps"),
                          ((EP_RISER_D, EP_RISER_Z1 - 10), lz[4],
                           f"WALL RISER stops {fmt_mm(TOP_RAIL_Z0 - EP_RISER_Z1)} under the rail; each circuit\nsteps forward under the rail at its own Z into the trunk;\nfixed by M5 × {fmt_mm(CD_STUD_M5_LONG_L)} CD studs on the bottom of the hollow,\nthrough {fmt_mm(round(WALL_SLEEVE_L))} acetal sleeves"),
                          ((cy + MSW_BOX_H / 2, roof - MSW_BOX_D / 2), lz[2],
                           f"PULL-SWITCH BOX (X{PULL_SW_X[0]}–{PULL_SW_X[1] + MSW_BOX_H}, beyond) on 2 CD-welded\nM4 studs on a roof flat, washer + nut under each ear"),
                          ((yhi - 4, PWP_FILTER_TOP_Z), lz[3],
                           f"FILTER HEADS (X3300–3976, beyond): top Z{fmt_mm(PWP_FILTER_TOP_Z)},\n{fmt_mm(PWP_FILTER_RAIL_CLR)} under the rail")):
        leader(axa, *tip, tx, ty_, txt, fs=fs, color=C_OUT)
    axa.text(ylo, zhi + 4, f"DETAIL A — CEILING CORNER, SECTION AT THE EP RISER (X{em.EP_RISER_X}), to scale",
             ha="left", va="bottom", fontsize=6.6, fontweight="bold", color=C_OUT)
    # ── DETAIL B ──
    wb = width * 0.2
    axb = ax.inset_axes([x0 + width - wb * 1.7, zbot + (ztop - zbot) * 0.3, wb, (ztop - zbot) * 0.62], transform=ax.transData)
    axb.set_aspect("equal"); axb.axis("off")
    r = em.CCT_WIRE_R
    loop_r, band_t, pad = r + 3, 1.0, 10
    zc, zs = 0.0, r + loop_r + CD_NUT_M5_FLANGE_D / 2
    zb0, zb1 = zc - loop_r - pad, zs + CD_NUT_M5_FLANGE_D + pad
    axb.set_xlim(-wt_ - pad, CD_STUD_M5_L + pad); axb.set_ylim(zb0, zb1)
    axb.add_patch(mpatches.Rectangle((-wt_, zb0), wt_, zb1 - zb0, fc=steel, ec=C_OUT, lw=0.8))
    axb.add_patch(mpatches.Rectangle((0, zs - CD_STUD_M5_D / 2), CD_STUD_M5_L, CD_STUD_M5_D, fc=steel, ec=C_OUT, lw=0.8))
    axb.add_patch(mpatches.Rectangle((0, zc), band_t, zs + CD_NUT_M5_FLANGE_D / 2 - zc, fc="#55575E", ec=C_OUT, lw=0.5))
    axb.add_patch(mpatches.Rectangle((band_t, zs - CD_NUT_M5_FLANGE_D / 2), CD_NUT_M5_H, CD_NUT_M5_FLANGE_D, fc=C_OUT, ec=C_OUT))
    axb.add_patch(mpatches.Circle((em.CCT_WALL_YD, zc), loop_r, fc="#3A3A3A", ec=C_OUT, lw=0.5))
    axb.add_patch(mpatches.Circle((em.CCT_WALL_YD, zc), r, fc=em.CCT["B"][0], ec=C_OUT, lw=0.4))
    tx = CD_STUD_M5_L + 3
    for tip, ty_, txt in (((CD_STUD_M5_L, zs), zs + 6, "M5×16 CD weld stud, ISO 13918 PT,\non the inner flat — no hole"),
                          ((band_t + CD_NUT_M5_H, zs - 3), zs - 3, "M5 serrated flange nut, zinc"),
                          ((em.CCT_WALL_YD + loop_r, zc), zc - 4, "cushioned (EPDM) P-clip\nround the cable / loom"),
                          ((-wt_, zc - loop_r - 6), zc - loop_r - 8, f"wall sheet {fmt_mm(wt_)} (roof {fmt_mm(st)}: stud hangs)")):
        leader(axb, *tip, tx, ty_, txt, fs=fs, color=C_OUT)
    axb.text(-wt_ - pad, zb1, "DETAIL B — CABLE P-CLIP ON A\nCD-WELDED STUD (enlarged)", ha="left", va="bottom",
             fontsize=6.6, fontweight="bold", color=C_OUT)


def draw_sheet3():
    from tbs_constants import (
        C_LEN as TBS_C_LEN, C_HGT as TBS_C_HGT,
        PH_X as TBS_PH_X, PH_H, PH_D,
        EP_X, EP_W, EP_H_LO, EP_LIP_TOP_R,
        BA_X, BA_W, BA_H_LO, BA_H_HI, BA_STACK_TOP,
        EVAP_DUCT_X, EVAP_DUCT_D, EVAP_DUCT_Z,
        CORRIDOR_YD_NEAR, CORRIDOR_W,
        PWR_PANEL_X, PWR_PANEL_W, PWR_PANEL_H, PWR_PANEL_Z,
        INVERTER_X, INVERTER_Z, INVERTER_W, INVERTER_H, FAN_B_H,
        PROC_TRAY_X_L, PROC_TRAY_X_R, PROC_TRAY_RIM,
        PWP_FILTER_X1, PWP_SROW_Z0,
        WALKWAY_W, WALKWAY_H, WALKWAY_LEFT_X,
        DIAGRAMS_DIR,  C_LT_DRUM, PULL_CORD_BOTTOM_Z,
    )

    # ── mm-first coordinate system ───────────────────────────────────────────
    # All coordinates are in mm. wx() mirrors X for interior-view convention.
    C_LEN = TBS_C_LEN   # 5893mm
    C_HGT = TBS_C_HGT   # 2388mm
    OX = 0
    OY = 0
    wlen = C_LEN
    whgt = C_HGT

    def wx(x_mm):
        return C_LEN - x_mm

    PAD_X_L = 800
    PAD_X_R = 4600
    PAD_Z_BOT = 600
    PAD_Z_TOP = 950
    X_LO = OX - PAD_X_L
    X_HI = OX + wlen + PAD_X_R
    Z_LO = OY - PAD_Z_BOT
    Z_HI = OY + whgt + PAD_Z_TOP
    FIG_CX = (X_LO + X_HI) / 2

    FW, FH = 28.0, 10.0
    fig, ax = plt.subplots(figsize=(FW, FH), dpi=DIAGRAM_DPI)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(X_LO, X_HI)
    ax.set_ylim(Z_LO, Z_HI)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    # ── Page title (positioned above top dimension lines) ───────────────────
    TITLE_Y = OY + whgt + 520
    ax.text(FIG_CX, TITLE_Y,
            "PINHOLE WALL INTERIOR ELEVATION — TBS-001",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=TITLE_COL)
    ax.text(FIG_CX, TITLE_Y - 136,
            "View looking toward pinhole wall (Yd=0) from inside  "
            "·  All dimensions in mm",
            ha="center", va="center", fontsize=8.0, color=C_DIM)

    # ── Wall rectangle ────────────────────────────────────────────────────────
    ax.add_patch(mpatches.Rectangle((OX, OY), wlen, whgt,
                 fc="#F8F8F4", ec=C_OUT, lw=2.5, zorder=2))

    # Floor line
    ax.plot([OX - 120, OX + wlen + 120], [OY, OY],
            color=C_OUT, lw=3.0, zorder=3)
    ax.text(OX + wlen / 2, OY - 80, "FLOOR (Z=0)",
            ha="center", va="top", fontsize=7.5, color=C_DIM)

    # Ceiling line
    ax.plot([OX - 120, OX + wlen + 120], [OY + whgt, OY + whgt],
            color=C_OUT, lw=3.0, zorder=3)
    ax.text(OX + wlen / 2, OY + whgt + 48, f"CEILING (Z={fmt_mm(C_HGT)})",
            ha="center", va="bottom", fontsize=7.5, color=C_DIM)

    # Wall labels
    ax.text(OX - 60, OY + whgt / 2, f"FAR\nEND\n(X={fmt_mm(C_LEN)})",
            ha="right", va="center", fontsize=7.0, color=C_DIM)
    ax.text(OX + wlen + 60, OY + whgt / 2, "CARGO\nDOOR\nEND\n(X=0)",
            ha="left", va="center", fontsize=7.0, color=C_OUT,
            fontweight="bold")

    # ── Ghost: processing tray rim ──────────────────────────────────────────
    GHOST_ALPHA = 0.22
    GHOST_EC = "#808080"
    GHOST_LS = (0, (4, 3))
    # Tray rim: X=280–4629, Z=0–50mm
    tray_x_l = wx(PROC_TRAY_X_L)    # mirrored: right in drawing
    tray_x_r = wx(PROC_TRAY_X_R)    # mirrored: left in drawing
    tray_w = tray_x_l - tray_x_r    # positive because mirrored
    tray_h = PROC_TRAY_RIM
    ax.add_patch(mpatches.Rectangle((tray_x_r, OY), tray_w, tray_h,
                 fc="#D0E8D0", ec=GHOST_EC, lw=1.0, ls=GHOST_LS,
                 alpha=GHOST_ALPHA, zorder=3))
    ax.text((tray_x_l + tray_x_r) / 3, OY + tray_h / 2,
            f"PROCESSING TRAY RIM  (Z=0–{fmt_mm(PROC_TRAY_RIM)},  X={PROC_TRAY_X_L}–{fmt_mm(PROC_TRAY_X_R)})",
            ha="center", va="center", fontsize=5.5, color="#606060",
            style="italic", zorder=4)

    # ── Ghost: near walkway deck ─────────────────────────────────────────────
    # Near walkway runs along pinhole wall, X=580–4629, deck at Z=100mm
    wk_x_l = wx(WALKWAY_LEFT_X + WALKWAY_W)   # walkway starts at X=580 (left butt joint)
    wk_x_r = wx(PROC_TRAY_X_R)                # ends at tray right edge
    wk_w = wk_x_l - wk_x_r
    wk_h = WALKWAY_H
    ax.add_patch(mpatches.Rectangle((wk_x_r, OY), wk_w, wk_h,
                 fc="#E0D8C8", ec=GHOST_EC, lw=1.0, ls=GHOST_LS,
                 alpha=GHOST_ALPHA, zorder=3))
    ax.text((wk_x_l + wk_x_r) / 2.5, OY + wk_h / 1.5,
            f"NEAR WALKWAY DECK  (Z=0–{fmt_mm(WALKWAY_H)},  X={WALKWAY_LEFT_X + WALKWAY_W}–{fmt_mm(PROC_TRAY_X_R)})",
            ha="center", va="center", fontsize=5.5, color="#606060",
            style="italic", zorder=4)

    # ── Near top side rail + the cable trunk on its inner face ────────────────
    from tbs_constants import TOP_RAIL_Z0, CEIL_TRUNK_Z0, CEIL_TRUNK_Z1
    TK_H_MM = CEIL_TRUNK_Z1 - CEIL_TRUNK_Z0   # the 40mm face of the 40×25 trunk, on the rail
    TK_Z = CEIL_TRUNK_Z0
    tk_y = (TK_Z)
    tk_h = TK_H_MM
    ax.add_patch(mpatches.Rectangle((OX, TOP_RAIL_Z0), wlen, C_HGT - TOP_RAIL_Z0,
                 fc="#D8D8DC", ec=C_OUT, lw=0.6, hatch="////", zorder=5.5))
    ax.add_patch(mpatches.Rectangle((OX + 8, tk_y), wlen - 16, tk_h,
                 fc=C_PIPE, ec=C_OUT, lw=1.2, zorder=6, alpha=0.85))
    ax.text(OX + wlen / 2, tk_y + tk_h / 2,
            "40×25mm PVC CABLE TRUNK — SCREWED TO THE TOP SIDE RAIL'S INNER FACE",
            ha="center", va="center", fontsize=6.0, fontweight="bold",
            color="white", zorder=7)

    # ── Helper: wall-mount equipment box ──────────────────────────────────────
    def wall_equip(x_mm, z_lo, z_hi, w_mm, label, sublabel, fc, badge=""):
        ex = wx(x_mm + w_mm)   # mirrored: right edge of component maps to left in drawing
        ey = (z_lo)
        ew = w_mm
        eh = z_hi - z_lo
        ax.add_patch(mpatches.Rectangle((ex, ey), ew, eh,
                     fc=fc, ec=C_OUT, lw=1.2, zorder=5, alpha=0.88))
        cx = ex + ew / 2
        cy = ey + eh / 2
        ax.text(cx, cy + 32, label,
                ha="center", va="center", fontsize=7.5, fontweight="bold",
                color=C_OUT, zorder=6)
        if sublabel:
            ax.text(cx, cy - 40, sublabel,
                    ha="center", va="center", fontsize=6.0, color=C_DIM, zorder=6)
        # Drop conduit from trunking
        ax.plot([cx, cx], [tk_y, ey + eh],
                color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)
        return ex, ey, ew, eh

    # ── Fan B wall box (Cct B) — the coiled cord runs from here out to Fan B on the swinging panel ──
    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
    import generate_electrical_model as em
    import generate_pinhole_water_panel as pw
    wall_equip(em._FANB_BOX_X - 40, FAN_B_H - 45, FAN_B_H + 45, 80, "", "", em.CCT["B"][0])
    ax.text(wx(em._FANB_BOX_X), FAN_B_H, "B", ha="center", va="center", fontsize=7.5, fontweight="bold", color=C_OUT, zorder=6)
    ax.text(wx(em._FANB_BOX_X), FAN_B_H - 75, "Fan B wall box\n(Cct B → coiled\ncord to the fan)",
            ha="center", va="top", fontsize=6.0, color=em.CCT["B"][0], zorder=6)

    # ── Cct E inverter + its 120V AC line to the external panel's GFCI (the 3D route, projected X–Z) ──
    ax.add_patch(mpatches.Rectangle((wx(INVERTER_X + INVERTER_W), INVERTER_Z), INVERTER_W, INVERTER_H,
                 fc="#404848", ec=C_OUT, lw=1.0, zorder=6))
    ax.text(wx(INVERTER_X + INVERTER_W / 2), INVERTER_Z + INVERTER_H / 2, "INV\n(Cct E)", ha="center", va="center",
            fontsize=5.5, color="white", fontweight="bold", zorder=7)
    _ac = em.wire_points("120V")
    ax.plot([wx(q[0]) for q in _ac], [q[2] for q in _ac], color="#E8884A", lw=1.8, zorder=7)
    ax.text(wx(_ac[-1][0]) + 25, PWR_PANEL_Z - 20, "120V AC cable\n→ cooler outlet", ha="left", va="top", fontsize=5.5, color="#E8884A", zorder=7)

    # ── Where circuits leave the trunk to cross the ceiling (into the page): A → Fan A, C1 → the corridor block ──
    for x_off, txt, col in ((em.LOADS["A"][0], "Cct A ⊗ across the ceiling\nto Fan A (end wall)", em.CCT["A"][0]),
                            (pw.DIST_BLOCK_X, "Cct C1 ⊗ across the ceiling\nto the corridor block", em.CCT["C1"][0])):
        ax.add_patch(plt.Circle((wx(x_off), tk_y - 45), 22, fc="white", ec=col, lw=1.6, zorder=8))
        ax.plot([wx(x_off) - 15, wx(x_off) + 15], [tk_y - 60, tk_y - 30], color=col, lw=1.2, zorder=9)
        ax.plot([wx(x_off) - 15, wx(x_off) + 15], [tk_y - 30, tk_y - 60], color=col, lw=1.2, zorder=9)
        ax.text(wx(x_off), tk_y - 80, txt, ha="center", va="top", fontsize=5.5, color=col, zorder=8)

    # ── P-04 (tray-drain pump) on the pinhole-wall FILTER SKID — its own Cct-C drop from the trunk ──
    # P-04 relocated to the skid (Phase-2), so it is a pinhole-wall load like the others and gets a drop.
    wall_equip(PWP_FILTER_X1 - 50, PWP_SROW_Z0, PWP_SROW_Z0 + 180, 100, "", "", C_PUMP_TINT)
    ax.text(wx(PWP_FILTER_X1 - 50) + 25, PWP_SROW_Z0 + 90, "P-04\ntray drain (Cct C2 · filter skid)",   # beside the box: too narrow to hold it
            ha="left", va="center", fontsize=6.0, color=C_OUT, zorder=6)

    # ── External power panel (penetration box in wall) ────────────────────────
    # Centered vertically at ~EP mounting height
    PP_Z_LO = PWR_PANEL_Z   # its real height on the wall (the 3D penetration box)
    PP_Z_HI = PP_Z_LO + PWR_PANEL_H
    pp_x = wx(PWR_PANEL_X + PWR_PANEL_W)   # mirrored
    pp_y = (PP_Z_LO)
    pp_w = PWR_PANEL_W
    pp_h = PWR_PANEL_H
    ax.add_patch(mpatches.Rectangle((pp_x, pp_y), pp_w, pp_h,
                 fc=C_ALUM, ec=C_OUT, lw=1.5, zorder=5))
    ax.text(pp_x + pp_w / 2, pp_y + pp_h / 2 + 24,
            "EXT POWER\nPANEL", ha="center", va="center",
            fontsize=6.5, fontweight="bold", color=C_OUT, zorder=6)
    ax.text(pp_x + pp_w / 2, pp_y + pp_h / 2 - 56,
            "3×MC4 + NEMA", ha="center", va="center",
            fontsize=5.5, color=C_DIM, zorder=6)
    # Cable route from panel up to trunking
    ax.plot([pp_x + pp_w / 2, pp_x + pp_w / 2], [pp_y + pp_h, tk_y],
            color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)

    # ── Duct penetration (evap cooler now external) ────────────────────────────
    duct_cx = wx(EVAP_DUCT_X)
    duct_cz = (EVAP_DUCT_Z)
    duct_r = EVAP_DUCT_D / 2
    ax.add_patch(plt.Circle((duct_cx, duct_cz), duct_r,
                 fc=C_EVAP, ec=C_OUT, lw=1.5, zorder=6))
    ax.text(duct_cx, duct_cz, "E",
            ha="center", va="center", fontsize=7.0, fontweight="bold",
            color=C_OUT, zorder=7)
    # Conduit from duct to trunking
    ax.plot([duct_cx, duct_cx], [duct_cz + duct_r, tk_y],
            color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)
    leader(ax, duct_cx + duct_r, duct_cz,
           duct_cx + 400, duct_cz - 200,
           f"DUCT PENETRATION\n{fmt_dia(EVAP_DUCT_D)}mm  (Cct E)\nEvap cooler\nexternal",
           fs=6.5, color=C_EVAP)

    # ── Electrical panel (wall-mounted) ───────────────────────────────────────
    wall_equip(EP_X, EP_H_LO, EP_LIP_TOP_R, EP_W,
               "ELECTRICAL\nPANEL (EP)", "MPPT + fuse block", C_ELEC)

    # ── Battery bank (wall-mounted) ───────────────────────────────────────────
    wall_equip(BA_X, BA_H_LO, BA_STACK_TOP, BA_W, "", "", C_BATT)
    ax.text(wx(BA_X) + 170, (BA_H_LO + BA_STACK_TOP) / 2, "BATTERY BANK\n1×100Ah LiFePO4\n(+ 2nd-pack slot)",   # past its height dims
            ha="left", va="center", fontsize=6.5, fontweight="bold", color=C_OUT, zorder=6)

    # (Pump manifold removed from pinhole wall — now on plumbing panel in IBC corridor)

    # ── Pinhole ───────────────────────────────────────────────────────────────
    ph_x = wx(TBS_PH_X)
    ph_z = (PH_H)
    ax.add_patch(plt.Circle((ph_x, ph_z), 48,
                 fc="black", ec=C_OUT, lw=1.0, zorder=8))
    leader(ax, ph_x, ph_z, ph_x - 120, ph_z + 320,
           f"PINHOLE  Ø{PH_D}\nX={TBS_PH_X}  Z={fmt_mm(PH_H)}",
           fs=7.0, ha="center")

    # ── Pull-cord switches ────────────────────────────────────────────────────
    PS_X_MM = (PULL_SW_X[0] + PULL_SW_X[1]) / 2 + 20   # pair center (cords at switch X + 20)
    PS_Z_MM = C_HGT - 60   # just below trunking
    CORD_HANG_Z = PULL_CORD_BOTTOM_Z  # 1180mm AFF — cord bottom clears the deployed chem shelf

    C_SWITCH = "#E0E0FF"
    for si, (sw_label, sw_color, sw_x_off) in enumerate([
        ("D", "#FFD700", -40), ("F", "#FFFFF0", 40)
    ]):
        sx = wx(PS_X_MM + sw_x_off)
        sz = (PS_Z_MM)
        # Switch body
        sw_sz = 80
        ax.add_patch(mpatches.Rectangle((sx - sw_sz/2, sz - sw_sz/2), sw_sz, sw_sz,
                     fc=sw_color, ec=C_OUT, lw=1.2, zorder=7))
        ax.text(sx, sz, sw_label,
                ha="center", va="center", fontsize=7.0, fontweight="bold",
                color=C_OUT, zorder=8)
        # Pull cord hanging down — parallel lines with repeating slash marks
        cord_bot = (CORD_HANG_Z)
        cord_top = sz - sw_sz/2
        cord_w = 11.2  # half-width of cord (mm)
        # Two parallel lines
        ax.plot([sx - cord_w, sx - cord_w], [cord_top, cord_bot],
                color=C_OUT, lw=0.9, zorder=5)
        ax.plot([sx + cord_w, sx + cord_w], [cord_top, cord_bot],
                color=C_OUT, lw=0.9, zorder=5)
        # Repeating diagonal slash marks between the parallel lines
        slash_spacing = 48  # spacing between slashes (mm)
        slash_ext = cord_w * 0.3  # how far slash extends beyond cord edges
        n_slashes = int((cord_top - cord_bot) / slash_spacing)
        for j in range(n_slashes):
            y_mid = cord_top - (j + 0.5) * slash_spacing
            ax.plot([sx - cord_w - slash_ext, sx + cord_w + slash_ext],
                    [y_mid - slash_spacing * 0.3, y_mid + slash_spacing * 0.3],
                    color=C_OUT, lw=0.7, zorder=5)
        # Small circle at cord end (pull handle)
        ax.add_patch(plt.Circle((sx, cord_bot), 24,
                     fc="white", ec=C_OUT, lw=0.8, zorder=6))
        # Conduit from switch to trunking
        ax.plot([sx, sx], [sz + sw_sz/2, tk_y],
                color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)

    # Pull switch label
    leader(ax, wx(PS_X_MM - sw_x_off), (CORD_HANG_Z),
           wx(PS_X_MM) + 107, (CORD_HANG_Z) - 240,
           f"Pull-cord switches\nD = safelight (red)\nF = white light\nCords end ~{fmt_mm(PULL_CORD_BOTTOM_Z)} AFF\n(above the deployed shelf)",
           fs=6.5, color="#606080")

    # ── LED strips (ceiling-mounted) — 2 tray runs end-on + 2 corridor runs in-plane ──
    # The tray strips run N–S (perpendicular to this X–Z elevation) → shown end-on as
    # small marks; the corridor strips run E–W (in-plane, one behind the other) → a thin horizontal strip.
    LED_H_MM = 20    # strip thickness shown in elevation
    LED_Z = C_HGT - TK_H_MM - LED_H_MM - 10   # just below trunking
    LED3_TRAY_X = WHITE_LED_TRAY_X
    LED3_CORR_X0, LED3_CORR_X1 = IBC_COL_X, IBC_COL_X + WHITE_LED_CORR_L
    LED3_MARK_MM = 70   # end-on mark width (mm)
    C_LED = "#FFFFF0"
    for lp_x in LED3_TRAY_X:
        lx = wx(lp_x) - LED3_MARK_MM / 2   # mirrored, centered on the strip
        ax.add_patch(mpatches.Rectangle((lx, LED_Z), LED3_MARK_MM, LED_H_MM,
                     fc=C_LED, ec=C_OUT, lw=1.0, zorder=5))
        ax.text(lx + LED3_MARK_MM / 2, LED_Z + LED_H_MM / 2, "F",
                ha="center", va="center", fontsize=5.0, fontweight="bold",
                color=C_OUT, zorder=6)
        ax.plot([lx + LED3_MARK_MM / 2, lx + LED3_MARK_MM / 2], [LED_Z + LED_H_MM, tk_y],
                color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)
    # Corridor strips — in-plane at ceiling Z
    cx0, cx1 = wx(LED3_CORR_X0), wx(LED3_CORR_X1)   # mirrored
    corr_lx, corr_lw = min(cx0, cx1), abs(cx1 - cx0)
    ax.add_patch(mpatches.Rectangle((corr_lx, LED_Z), corr_lw, LED_H_MM,
                 fc=C_LED, ec=C_OUT, lw=1.0, zorder=5))
    ax.text(corr_lx + corr_lw / 2, LED_Z + LED_H_MM / 2, "F",
            ha="center", va="center", fontsize=5.0, fontweight="bold",
            color=C_OUT, zorder=6)
    ax.plot([corr_lx + corr_lw / 2, corr_lx + corr_lw / 2], [LED_Z + LED_H_MM, tk_y],
            color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)

    # LED strip leader (label the middle tray strip)
    mid_led_cx = wx(LED3_TRAY_X[-1])
    mid_led_cz = (LED_Z + LED_H_MM)
    leader(ax, mid_led_cx, mid_led_cz - 40,
           mid_led_cx - 600, mid_led_cz - 200,
           f"LED strips (F)\n{WL_TRAY_N + WL_CORR_N}× COB 4000K\n{WL_TRAY_N} tray + {WL_CORR_N} corridor",
           fs=6.5, color="#808000")

    # ── Safelight strips — three ceiling-mounted N–S strips ───
    # Circuit D: 3× red LED strips at SAFE_XS
    # Shown in elevation as short rectangles at ceiling height (they run N–S, perpendicular to this view)
    SL3_POSITIONS = SAFE_XS
    SL3_W_MM = 20     # strip width along X
    SL3_H_MM = 20     # strip thickness in elevation
    SL3_Z = C_HGT - TK_H_MM - LED_H_MM - 10 - SL3_H_MM - 10  # below the white LED strips
    for sl3_x in SL3_POSITIONS:
        s3x = wx(sl3_x + SL3_W_MM)   # mirrored
        s3z = (SL3_Z)
        s3w = max(SL3_W_MM, 32)
        s3h = SL3_H_MM
        ax.add_patch(mpatches.Rectangle((s3x, s3z), s3w, s3h,
                     fc="#FFD700", ec=C_OUT, lw=0.8, zorder=5))
        ax.text(s3x + s3w / 2, s3z + s3h / 2, "D",
                ha="center", va="center", fontsize=5.0, fontweight="bold",
                color=C_OUT, zorder=6)
        # Conduit up to trunking
        ax.plot([s3x + s3w / 2, s3x + s3w / 2], [s3z + s3h, tk_y],
                color=C_PIPE, lw=2.0, solid_capstyle="round", zorder=4)
    # Leader on near-pinhole strip
    s3_ldr_x = wx(SL3_POSITIONS[0] + SL3_W_MM / 2)
    s3_ldr_z = (SL3_Z)
    leader(ax, s3_ldr_x, s3_ldr_z,
           s3_ldr_x - 60, s3_ldr_z - 120,
           f"Safelight (D)\n3× red LED strips\nceiling N–S\nX≈{', '.join(str(x) for x in SL3_POSITIONS)}",
           fs=6.5, color="#B8960A", ha="right")

    # ── Dimension lines ───────────────────────────────────────────────────────
    # Overall wall width
    draw_dim_h(ax, OX, OX + wlen, OY - 280,
               f"{fmt_mm(C_LEN)}  (interior length)",
               above=False, fs=7.5)
    # Overall wall height
    draw_dim_v(ax, OX - 360, OY, OY + whgt,
               f"{fmt_mm(TBS_C_HGT)}", fs=7.5)

    # EP height dimensions — dim line to the left of EP (mirrored)
    ep_dim_x = wx(EP_X + EP_W) - 60  # chained just left of the EP (mirrored), clear of the battery below it
    draw_dim_v(ax, ep_dim_x, OY, (EP_H_LO),
               f"{fmt_mm(EP_H_LO)}", fs=6.5)
    draw_dim_v(ax, ep_dim_x, (EP_H_LO), (EP_LIP_TOP_R),
               f"{fmt_mm(EP_LIP_TOP_R - EP_H_LO)}", fs=6.5)

    # Battery height dimensions — dim line to the left of BAT (mirrored)
    ba_x_l = wx(BA_X)  # right edge in drawing (mirrored)
    draw_dim_v(ax, ba_x_l + 60, OY, (BA_H_LO),
               f"{fmt_mm(BA_H_LO)}", fs=6.5, right=True)
    draw_dim_v(ax, ba_x_l + 60, (BA_H_LO), (BA_STACK_TOP),
               f"{fmt_mm(BA_STACK_TOP - BA_H_LO)}", fs=6.5, right=True)

    # Pinhole height
    draw_dim_v(ax, ph_x - 80, OY, (PH_H),
               f"{fmt_mm(PH_H)}", fs=6.5, right=True)

    # Trunking height callout
    draw_dim_v(ax, OX - 200, TOP_RAIL_Z0, OY + whgt,
               f"Top side rail\n{fmt_mm(C_HGT - TOP_RAIL_Z0)}", fs=6.0)

    # Pull switch cord length
    ps_dim_x = wx(PS_X_MM) + 107
    draw_dim_v(ax, ps_dim_x, (CORD_HANG_Z), (PS_Z_MM),
               f"Cord {fmt_mm(PS_Z_MM - CORD_HANG_Z)}", fs=6.0, right=True)

    # ── Horizontal X dimensions for key equipment ─────────────────────────────
    DIM_Z_TOP = OY + whgt + 160
    draw_dim_h(ax, wx(EP_X + EP_W), wx(EP_X), DIM_Z_TOP + 140,
               f"EP  X={EP_X}–{EP_X+EP_W}",
               above=True, fs=6.0)
    draw_dim_h(ax, wx(BA_X + BA_W), wx(BA_X), DIM_Z_TOP,
               f"BAT  X={BA_X}–{BA_X+BA_W}",
               above=True, fs=6.0)
    # Duct penetration position
    draw_dim_v(ax, duct_cx + 57, OY, duct_cz,
               f"Duct Z={fmt_mm(EVAP_DUCT_Z)}", fs=6.0, right=True)

    # ── Component key (right of elevation) ────────────────────────────────────
    KX = OX + wlen + 480
    KY = OY + whgt + 480
    ax.text(KX, KY + 100, "COMPONENT KEY",
            ha="left", va="center", fontsize=9.0, fontweight="bold", color=C_OUT)
    ax.plot([KX, KX + 2400], [KY + 20, KY + 20], color=C_OUT, lw=1.0)

    key_items = [
        (C_PIPE,    "CABLE TRUNKING",    f"40×25mm PVC  |  On the near top side rail  |  Z={fmt_mm(CEIL_TRUNK_Z0)}–{fmt_mm(CEIL_TRUNK_Z1)}  |  Detail A"),
        (C_ELEC,    "ELECTRICAL PANEL",  f"EP  |  X={EP_X}–{EP_X+EP_W}  |  Z={EP_H_LO}–{fmt_mm(EP_LIP_TOP_R)}"),
        (C_BATT,    "BATTERY BANK",      f"BAT  |  X={BA_X}–{BA_X+BA_W}  |  Z={BA_H_LO}–{fmt_mm(BA_STACK_TOP)} (2 stacked)"),
        ("#F5C8A0", "WATER PUMPS",   f"Cct C1/C2  |  P-01/02/03/05 corridor (C1, Yd={CORRIDOR_YD_NEAR}–{CORRIDOR_YD_NEAR + CORRIDOR_W}) + P-04 tray drain (C2, filter skid)"),
        (C_EVAP,    "DUCT PENETRATION",  f"Cct E  |  {fmt_dia(EVAP_DUCT_D)}mm at X={EVAP_DUCT_X}, Z={fmt_mm(EVAP_DUCT_Z)}  |  Evap cooler external"),
        (C_ALUM,    "EXT POWER PANEL",   f"Penetration box  |  X={PWR_PANEL_X}–{PWR_PANEL_X+PWR_PANEL_W}  |  3×MC4 + NEMA"),
        ("#FFFFF0", "LED STRIPS (F)",    f"{WL_TRAY_N + WL_CORR_N}× COB 4000K  |  Ceiling-mount  |  {WL_TRAY_N} tray (X={WL_TRAY_XS}) + {WL_CORR_N} corridor"),
        ("#E0E0FF", "PULL SWITCHES",     f"Ccts D & F  |  SPST 6A  |  X≈{round(PS_X_MM)}mm  |  Cord to ~{fmt_mm(PULL_CORD_BOTTOM_Z)} AFF"),
        ("#FFD700", "SAFELIGHT (D)",     f"3× red LED strips  |  Ceiling N–S  |  X≈{', '.join(str(x) for x in SL3_POSITIONS)}"),
    ]
    for j, (fc, title_k, spec) in enumerate(key_items):
        ky = KY - 100 - j * 220
        ax.add_patch(mpatches.Rectangle((KX, ky - 64), 180, 152,
                     fc=fc, ec=C_OUT, lw=0.8, zorder=4))
        ax.text(KX + 240, ky + 16, title_k,
                ha="left", va="center", fontsize=7.5,
                fontweight="bold", color=C_OUT)
        ax.text(KX + 240, ky - 48, spec,
                ha="left", va="center", fontsize=6.5, color=C_DIM)

    # ── Drawing notes ─────────────────────────────────────────────────────────
    notes = [
        "DRAWING NOTES:",
        "1. Elevation looking toward pinhole wall (Yd=0) from inside the container. EP and battery wall-mounted; corridor pumps (P-01/02/03/05+ACC) "
        f"in the IBC corridor (Yd={CORRIDOR_YD_NEAR}), P-04 + the 3-stage filters on the pinhole wall; evap cooler external via duct.",
        f"2. Cable trunk on the near top side rail (Z={fmt_mm(CEIL_TRUNK_Z0)}–{fmt_mm(CEIL_TRUNK_Z1)}, Detail A); drops in 10mm loom; wall/roof clips on CD studs (Detail B).",
        f"3. Pull-cord switches at ceiling height, cords hang to ~{fmt_mm(PULL_CORD_BOTTOM_Z)} AFF (clear above the deployed shelf). D=safelight (red), F=white light.",
        f"4. LED strips (Circuit F) are ceiling-mounted — {WL_TRAY_N} over the processing tray + {WL_CORR_N} along the IBC/plumbing corridor. Connected to Circuit F via trunking. Non-operational only.",
    ]
    key_bottom = KY - 100 - (len(key_items) - 1) * 220 - 120
    notes_y_top = key_bottom - 120
    draw_notes(ax, notes, OX, OY - 440, spacing=60,
               fs=7, wrap=150, width=wlen, font={"fontfamily": "monospace"})

    _ceiling_fixing_details(ax, KX, KY - 100 - len(key_items) * 220 - 40, X_HI - KX, Z_LO + 80)

    # ── Title block ───────────────────────────────────────────────────────────
    title_block(ax, "SHEET 3 OF 9",
                drawing_title="PINHOLE WALL INTERIOR ELEVATION",
                subtitle="Equipment mounting  ·  Cable trunking & drop conduits  ·  Pull-cord switches  ·  LED strips",
                scale_note="Axes in mm  (approx 1:40)",
                doc_id="TBS-ELEC · Electrical & Systems")

    plt.savefig(f"{DIAGRAMS_DIR}/electrical-sheet3.png", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet3.png  Done.")


# ─────────────────────────────────────────────────────────────────────────────

def draw_sheet4():
    """SHEET 4 — Corridor Plumbing-Panel Pump Power (Circuit C1 — corridor), scale elevation.

    Engineering elevation of the corridor plumbing panel as built in 3D (matches panel-layout.png):
    the rear panel + pump shirt and the single vertical pump column (ACC-01 + P-01/P-02/P-05/P-03)
    drawn to scale, powered from the 12V distribution block on the rear panel's face above the
    shirt, fed from the MASTER pump switch on the EP via the ceiling trunk. The Cct-C runs are
    projected from the live 3D build: the bus drops down the shirt/rear-panel chase and taps
    into each pump's back; the drain pumps' leads (P-05, P-03) loop out through the shirt to
    S-05 / S-03 on the near-upper side board, so they are off during a wash. P-04 (Tray drain)
    is on its own circuit C2 to the pinhole-wall filter skid (not drawn here).
    """
    from tbs_constants import DIAGRAMS_DIR
    import generate_panel_layout as pl
    R = mpatches.Rectangle
    CC, CDK = C_CCT_C1, C_CCT_C_DK                       # Circuit-C magenta + darker edge

    fig, ax = plt.subplots(figsize=(7.6, 12.4))
    ax.set_aspect("equal")
    ax.axis("off")

    import generate_corridor_water_panel as cwp
    import generate_pinhole_water_panel as pw
    import generate_electrical_model as em
    from water_3d import water_3d
    from tbs_constants import CORRIDOR_W, CPANEL_Z0, CPANEL_Z1, CPANEL_SHIRT_Z0, CPANEL_SHIRT_Z1, CPANEL_SHIRT_X, CPANEL_X, IBC_FRAME_RHS, IBC_FRAME_TOP_Z, EQPANEL_T
    PW, PH = pl.PANEL_W, pl.PANEL_H                       # rear panel + shirt board width × rear-panel height (to scale)
    Y0 = pl.PANEL_YD                                      # corridor near edge = drawing Yd origin; vertical = Z AFF
    pcx, pw_, ph = pl.PUMP_COL_C, PUMP_YD_SPAN, pl.PUMP_H  # column center · 127 across the port tips (datasheet envelope) × body + head
    p_left = pcx - pw_ / 2                                # pump envelope left edge

    # ── Deep-box frame uprights (ghost) + rear panel + pump shirt (to scale, from the 3D) ──
    S = IBC_FRAME_RHS
    for y0 in (0, CORRIDOR_W - S):
        ax.add_patch(R((y0, pl.FRAME_BASE_Z), S, IBC_FRAME_TOP_Z - pl.FRAME_BASE_Z, fc="#D8D8DE", ec="#9A9AA2", lw=0.6, zorder=1))
    ax.add_patch(R((pl.BOARD_Y0, CPANEL_Z0), PW, PH, fc="#EFE6CC", ec=C_OUT, lw=1.4, zorder=2))
    ax.add_patch(R((pl.BOARD_Y0, CPANEL_SHIRT_Z0), PW, pl.SHIRT_H, fc="#E4D8B4", ec=C_OUT, lw=1.1, zorder=2.5))
    ax.plot([0, CORRIDOR_W], [0, 0], color=C_OUT, lw=1.4, zorder=2)
    leader(ax, pl.BOARD_Y0, CPANEL_Z1 - 40, -95, CPANEL_Z1 + 60,
           f"REAR PANEL — {fmt_mm(pl.PANEL_T)} ply\n{fmt_num(PW)} × {fmt_mm(PH)}, face X={fmt_num(CPANEL_X)}", fs=6.0, color=C_OUT, ha="right")
    leader(ax, pl.BOARD_Y0, CPANEL_SHIRT_Z0 + 60, -95, CPANEL_SHIRT_Z0 + 60,
           f"PUMP SHIRT — {fmt_mm(pl.PANEL_T)} ply\n{fmt_num(PW)} × {fmt_mm(pl.SHIRT_H)}, face X={fmt_num(CPANEL_SHIRT_X)}\n"
           f"(the pump cables run in the {fmt_mm(CPANEL_X - CPANEL_SHIRT_X - EQPANEL_T)} chase behind it)", fs=5.6, color=C_OUT, ha="right")
    sb0, sb1 = cwp.SB_NEAR_UP_Z
    ax.add_patch(R((0, sb0), EQPANEL_T, sb1 - sb0, fc="#E4D8B4", ec="#A09060", lw=0.8, zorder=3))

    # ── ACC-01 (passive accumulator — unpowered, drawn for context) ──
    ax.add_patch(mpatches.FancyBboxPatch((pl.ACC_YD - pl.ACC_OD / 2, pl.ACC_Z), pl.ACC_OD, pl.ACC_LEN,
                 boxstyle="round,pad=0,rounding_size=16", fc="#AEB6BE", ec=C_OUT, lw=1.1, zorder=6))
    ax.text(pl.ACC_YD, pl.ACC_Z + pl.ACC_LEN / 2, "ACC-01", ha="center", va="center",
            fontsize=5.6, fontweight="bold", zorder=8)

    # ── Pumps (single vertical column, real Z) ──
    pumps = [("P-01", pl.P01_Z, "Blue\nsupply"), ("P-02", pl.P04_Z, "Brown\nrecycle"),
             ("P-05", pl.P05_Z, "Brown\ndrain"), ("P-03", pl.P03_Z, "Waste\ndrain")]
    lbl_x = (EQPANEL_T + cwp.DSW_D + p_left + pw_) / 2   # centered on the body right of the S-05 / S-03 boxes, one column for all
    for nm, zb, sub in pumps:
        ax.add_patch(R((p_left, zb), pw_, ph, fc="#B4B4BC", ec=C_OUT, lw=1.3, zorder=6))
        ax.text(lbl_x, zb + ph / 2 + 14, nm, ha="center", va="center", fontsize=7, fontweight="bold", zorder=8)
        ax.text(lbl_x + 8, zb + 45, sub, ha="center", va="center", fontsize=5.0, color="#444", zorder=8)   # low, clear of the back tap

    # ── 12V distribution block on the rear panel's front face, above the shirt ──
    _bx, by0, bz0, _bdx, bdy, bdz = pw.dist_block_box()
    ax.add_patch(R((by0 - Y0, bz0), bdy, bdz, fc="#5A5A64", ec=C_OUT, lw=1.2, zorder=7))
    leader(ax, by0 - Y0, bz0 + bdz / 2, -95, bz0 + bdz / 2 + 20,
           "12V DIST. BLOCK\non the rear panel face", fs=6.0, color=C_OUT, ha="right")

    # ── Circuit-C wiring, projected from the 3D (water_3d): solid in front of the shirt, dashed where it runs in
    #    the chase behind it; a dot where a run turns along X (end-on) into a pump back or a switch gland. ──
    W = water_3d()
    chase_x = CPANEL_SHIRT_X + EQPANEL_T - 1
    for name, wps in W["runs"].items():
        if not name.startswith("Cct C"):
            continue
        for a, b in zip(wps, wps[1:]):
            if min(a[0], b[0]) < cwp.FRONT_X - 300:       # the EP / skid end of a run is off this elevation
                continue
            ya, yb = max(a[1] - Y0, -80), max(b[1] - Y0, -80)
            if abs(ya - yb) < 0.5 and abs(a[2] - b[2]) < 0.5:
                ax.add_patch(Circle((yb, b[2]), 6, fc=CC, ec=CDK, lw=0.6, zorder=11))
                continue
            za, zb_ = a[2], b[2]
            cuts = [za, CPANEL_SHIRT_Z1, zb_] if min(za, zb_) < CPANEL_SHIRT_Z1 < max(za, zb_) else [za, zb_]
            for z0, z1 in zip(cuts, cuts[1:]):                # behind the shirt only up to its top
                hidden = min(a[0], b[0]) > chase_x and max(z0, z1) <= CPANEL_SHIRT_Z1
                ax.plot([ya, yb], [z0, z1], color=CC, lw=2.0, ls=(0, (3, 2)) if hidden else "-",
                        solid_capstyle="round", zorder=10 if not hidden else 5.5)
    ax.text(pcx, em.TRUNK_Z + 40, "CIRCUIT C1 · 14 AWG · 15A\n(switched at the EP 2-pole master switch,\nvia the ceiling trunk)",
            ha="center", va="bottom", fontsize=6.4, color=CC, fontweight="bold")
    _bus_z = (pl.P05_Z + ph + pl.P03_Z) / 2
    leader(ax, pcx, _bus_z, CORRIDOR_W + 70, _bus_z + 250,
           "One cable per pump, down the chase\n(dashed: behind the shirt);\n● = into the pump back",
           fs=5.8, color=CC, ha="left")

    # ── Drain-pump switches S-05 / S-03 on the near-upper side board (edge-on here) ──
    for nm, sw, side in (("P-05", "S-05", "BV-02"), ("P-03", "S-03", "BV-07")):
        z0 = cwp.DSW_Z0[nm]
        ax.add_patch(R((EQPANEL_T, z0), cwp.DSW_D, cwp.DSW_H, fc="#8A8F94", ec=C_OUT, lw=0.9, zorder=9, alpha=0.85))
        ax.add_patch(Circle((EQPANEL_T + cwp.DSW_D / 2, z0 + cwp.DSW_H / 2), cwp.TOGGLE_D, fc="#C0392B", ec="none", zorder=12))
        leader(ax, EQPANEL_T, z0 + cwp.DSW_H / 2, -95, z0 + cwp.DSW_H / 2 + 30,
               f"{sw} — {nm} drain switch\n(near-upper side board,\nbeside {side})", fs=5.6, color=C_OUT, ha="right")

    mirror_view(ax, CORRIDOR_W / 2)                      # drawn along Yd; seen from the walkway, Yd runs right to left

    # ── Left-side callouts ──
    draw_notes(ax, [
        "12V DIST. BLOCK",
        "The switched Circuit-C feed lands here. The MASTER pump switch (one manual cutoff for the whole "
        "circuit) is on the EP — see Sheet 5. P-01 / P-02 run on their internal pressure switches; the spray "
        "selector BV-05 picks which one delivers. The drain pumps P-05 / P-03 are switched locally "
        "(S-05 / S-03), ON only for a pump-out.",
        "",
        "14 AWG marine-duplex branches: the bus drops down the chase behind the shirt and taps "
        "straight into each pump's back; the P-05 / P-03 leads loop out through the shirt to their switch.",
        "",
        "P-04 (Tray drain) is on its own circuit C2, on the pinhole-wall filter skid. C1 and C2 share one 4-core cable; C2's two cores leave it in the ceiling trunk above P-04.",
        "",
        "ACC-01 is a passive accumulator — unpowered.",
    ], -90 - 740, 1450, spacing=32, fs=6.2, width=740, wrap=44)

    # xlim encompasses ALL content — the notes block (left) and the pump-shirt leader (right) — so the
    # transAxes title block spans the full page width (and its left cell is wide enough for the © line).
    ax.set_xlim(CORRIDOR_W - 1433, CORRIDOR_W + 431)
    ax.set_ylim(-820, em.TRUNK_Z + 300)

    # ── Notes + title block (clear band below the panel) ──
    draw_notes(ax, [
        "CIRCUIT C1 — PUMP POWER:",
        "The 14 AWG / 15A Circuit-C feed is switched at the MASTER pump switch on the EP (Sheet 5),",
        "runs the ceiling trunk down onto the 12V distribution block on the rear panel, then a 14 AWG",
        "marine bus down the shirt chase to each pump. The four pumps stack in a single column",
        "(bottom→top: ACC-01, P-01, P-02, P-05, P-03); P-04 (Tray drain) is on its own C2 feed",
        "(pole 2) to the pinhole-wall filter skid. The EP master switch is the circuit cutoff; the drain",
        "pumps also have local switches S-05 / S-03 (IP68 toggles in sealed boxes on the near-upper",
        f"side board) so they stay off during a wash. C1 runs one pump at a time ({PUMP_DRAW_A}A) on its 15A fuse;",
        "C2 carries P-04 alone. Wet zone: sealed, above the spill line.",
        "See Plumbing Report §2.2 / Electrical §7.3.",
    ], CORRIDOR_W - 1400, -80, spacing=44, fs=6.6, width=1600)

    title_block(ax, "SHEET 4 OF 9",
                drawing_title="PUMP POWER",
                subtitle="Circuit C1 (corridor) · scale elevation",
                scale_note="1:8 · mm",
                doc_id="TBS-ELEC", height=0.075, portrait=True)

    plt.savefig(f"{DIAGRAMS_DIR}/electrical-sheet4.png", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet4.png  Done.")


def _mirror_panel(ax, x0, x1):
    """Mirror everything drawn inside the panel band [x0, x1] about its center so the elevation reads as seen from INSIDE,
    facing the board (the operator's view). Callout labels and the schedule outside the band stay put; a leader keeps its
    label and only its tip moves; in-band text keeps its glyphs (only its anchor moves, ha swapped)."""
    import matplotlib.transforms as mtrans
    M = x0 + x1
    inb = lambda x: x0 <= x <= x1
    flip = mtrans.Affine2D().scale(-1, 1).translate(M, 0) + ax.transData
    for ln in ax.lines:
        xs = list(ln.get_xdata())
        if any(inb(x) for x in xs):
            ln.set_xdata([M - x if inb(x) else x for x in xs])
    for pa in ax.patches:
        ext = pa.get_path().get_extents(pa.get_patch_transform())
        if inb((ext.x0 + ext.x1) / 2):
            pa.set_transform(flip)
    swap = {"left": "right", "right": "left"}
    for t in ax.texts:
        if hasattr(t, "xy"):                                    # annotation: tip + (optional) text anchor
            tip_in = inb(t.xy[0])
            if tip_in:
                t.xy = (M - t.xy[0], t.xy[1])
            tx, ty = t.xyann
            if inb(tx) or (tip_in and tx < x0):                 # a callout of a panel part moves to the right of the panel with it
                t.xyann = (M - tx, ty)
                t.set_ha(swap.get(t.get_ha(), t.get_ha()))
        else:
            x, y = t.get_position()
            if inb(x):
                t.set_position((M - x, y))
                t.set_ha(swap.get(t.get_ha(), t.get_ha()))


def draw_sheet5():
    """SHEET 5 — Main Panel Layout + Fuse Schedule.

    TRUE-SCALE front elevation (mm, equal aspect) of the EP panel (plywood backboard; DC terminals in an IP65 enclosure) —
    mirrors the 3D model's `power_core` arrangement (MPPT, the A-G blade-fuse stack,
    +/- busbars, rotary main disconnect, Circuit-C master pump switch) — with the
    internal feed one-line and a fuse schedule. BOTH axes are real mm: panel-relative X (0 = EP_X), Z = real height; drawn
    in world X, then mirrored (_mirror_panel) so it reads as the operator sees it from inside. Component sizes/positions read from tbs_constants (same as the 3D).
    """
    from tbs_constants import (EP_STUDS, EP_LIP_SCREW_LOW, EP_LIP_SCREW_Z, EP_LIP_SCREW_Z_R, EP_CLIP_L, EP_XM_CLIP_Z, BA_SHELF_SIDE, BA_SHELF_BACK, WALL_STUD_HOLE_D, WALL_STUD_WASHER_OD)
    from tbs_constants import BA_STRAP_W, BA_STRAP_Z, BA_STRAP_SLOTS, BA_STRAP_SLOT_H, BA_STRAP_GROOVE, INV_SCREWS, MPPT_SCREWS, MPPT_Z, MPPT_XC, MPPT_PLATE, MPPT_COVER, SMS14_HEAD_D
    from tbs_constants import EP_RISER_X, EP_RISER_W, EP_RISER_JOG_Z
    from tbs_constants import (EP_LIP_TOP_L, EP_LIP_TOP_R, FAN_CONV_H, HOOD_LIP, HOOD_POCKET, FAN_CONV_LED, FAN_CONV_W, FAN_CONV_X, FAN_CONV_Z, FAN_HOLD_AT, FAN_HOLD_L, FAN_HOLD_W,
                               FAN_SUPPLY_V, FAN_SW_AT, FAN_SW_DX, FAN_SW_PLATE_H, FAN_SW_PLATE_W, FAN_XM_CLIP_Z, FAN_XM_CUT_X, FAN_XM_H, FAN_XM_Z0, TOGGLE_BUSH_D)
    import calculate_energy_budget as _eb
    from tbs_constants import IP65_ENCL_W, IP65_ENCL_H, IP65_ENCL_D, IP65_ENCL_X, IP65_ENCL_Z0, EP_H_HI, EP_COL_W, EP_X, MPPT_W, MPPT_H, FUSEBLK_W, BUSBAR_L, BUSBAR_H, DISCONNECT_D, M6006_DIAL_D, M6006_PADDLE_W, C_BATT, BA_H_LO, BA_H_HI, BA_W, BA_X, BA_PACK_W, BA_STACK_Z2, BA_SHELF_T, SHORE_CHG_X, SHORE_CHG_Z, SHORE_CHG_W, SHORE_CHG_H, CONTACTOR_X, INVERTER_X, INVERTER_W, INVERTER_H, INVERTER_Z, EP_POST_Z, PV_DISC_X, PV_DISC_Z, EP_DISC_Z, CONTACTOR_W, CONTACTOR_H, CONTACTOR_BLOCK, BA_SHELF_FUSE_SLOT, IP65_SCREWS, IP65_WASHER_N, M6006_HOLE_D, M6006_SCREW_P, MRBF_POST_IN, MRBF_STUD_IN, EP_FASCIA_SCREW_Z, EQPANEL_T, SKID_BLOCK_SCREW_L, WS8_HEAD_D, BUSBAR_SCREW_L_POS, BUSBAR_POS_SPACER
    import generate_electrical_model as em
    R = mpatches.Rectangle
    # letter, circuit name, fuse, wire, load, color (= 3D model CCT color)
    CIRCUITS5 = [
        ("A", "Vent fan — exhaust",  "10A",  "12 AWG", f"{FAN_DRAW_W:g} W",   "#C0392B"),
        ("B", "Vent fan — intake",   "10A",  "12 AWG", f"{FAN_DRAW_W:g} W",   "#E67E22"),
        ("C1", "Corridor pumps",     "15A", "14 AWG", f"{PUMP_DRAW_W} W",   C_CCT_C1),
        ("C2", "Tray-drain P-04",    "10A", "14 AWG", f"{PUMP_DRAW_W} W",   C_CCT_C2),
        ("D", "Safelight",           "5A",  "12 AWG", f"{SAFELIGHT_W} W",   "#8E44AD"),
        ("E", "Evap cooler (inv.)",  "40A", "8 AWG", f"{EVAP_COOLER_W_BUS} W",   "#16A085"),
        ("F", "White LED strip ×4",  "15A", "12 AWG", f"{_eb.WHITE_LIGHT_W} W",  "#F1C40F"),
    ]
    BATTERY_FUSES = [
        ("5005", "MPPT charge line",  "60A", "6 AWG",   "", "#2060A0"),
        ("5045", "Shore charger",     "20A", "factory", "180 W", "#2E7D5A"),
        ("5045", "Contactor supply",  "10A", "its own", "", "#C42B1C"),
        ("5045", "E-stops",           "2A",  "14 AWG",  "", "#6A3DA8"),
    ]

    fig, ax = plt.subplots(figsize=(16.5, 10.0))
    ax.set_aspect("equal")        # ← true scale: 1 mm in X == 1 mm in Z
    ax.axis("off")
    LCX = -60                     # right edge of the left callout column (leaders tip here; text extends left)

    eh1, top5 = EP_H_HI, EP_LIP_TOP_R                    # top of the solar charger · top of the panel
    # ── Panel outline — plywood backboard, dimensioned ──
    ax.add_patch(FancyBboxPatch((0, BA_H_LO - 12), EP_COL_W, (eh1 + 12) - (BA_H_LO - 12), boxstyle="round,pad=2",
                                fc="#F4F6F8", ec=C_OUT, lw=1.8, zorder=2))
    ax.text(EP_COL_W / 2, top5 + 95, "EP PANEL — FRONT ELEVATION\n(reach-optimized · plywood backboard)",
            ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=TITLE_COL)
    draw_dim_v(ax, -48, BA_H_LO - 12, top5, f"{fmt_mm(top5 - BA_H_LO + 12)}", right=False)   # left of the panel: the callouts sit right of it
    draw_dim_h(ax, 0, EP_COL_W, BA_H_LO - 45, f"{fmt_mm(EP_COL_W)}", above=False)

    # ── Above the backboard: both side lips run on, with the fans' converters on their own cross-member between them ──
    ax.add_patch(R((em.EP_PLY_X0 - EP_X, eh1 + 12), EQPANEL_T, EP_LIP_TOP_L - eh1 - 12, fc="#D9B77E", ec=C_OUT, lw=0.8, zorder=2))
    ax.add_patch(R((em.EP_PLY_X1 - EQPANEL_T - EP_X, eh1 + 12), EQPANEL_T, top5 - eh1 - 12, fc="#D9B77E", ec=C_OUT, lw=0.8, zorder=2))
    _x0, _x1, _xc = em.EP_PLY_X0 + EQPANEL_T / 2 - EP_X, em.EP_PLY_X1 - EQPANEL_T / 2 - EP_X, FAN_XM_CUT_X - EP_X
    ax.add_patch(mpatches.Polygon([(_x0, FAN_XM_Z0), (_x1, FAN_XM_Z0), (_x1, FAN_XM_Z0 + FAN_XM_H), (_xc, FAN_XM_Z0 + FAN_XM_H), (_xc, EP_LIP_TOP_L), (_x0, EP_LIP_TOP_L)], fc="#EFE0C2", ec=C_OUT, lw=0.9, zorder=3.9))
    for c in "AB":
        _cx = FAN_CONV_X[c] - EP_X
        ax.add_patch(R((_cx, FAN_CONV_Z), FAN_CONV_W, FAN_CONV_H, fc="#2E6DB4", ec=C_OUT, lw=0.9, zorder=7.2))
        ax.text(_cx + FAN_CONV_W / 2, FAN_CONV_Z + FAN_CONV_H * 0.62, f"FAN {c}\n12→{FAN_SUPPLY_V:g}V", ha="center", va="center", fontsize=4.4, color="white", fontweight="bold", zorder=7.4)
        ax.add_patch(R((_cx + FAN_CONV_LED[0] - HOOD_POCKET[0] / 2, FAN_CONV_Z + FAN_CONV_LED[1] - HOOD_POCKET[2]), HOOD_POCKET[0] + HOOD_LIP, HOOD_POCKET[2] + HOOD_POCKET[3], fc="#202020", ec="none", zorder=7.4))
        ax.add_patch(R((FAN_HOLD_AT[c][0] - EP_X - FAN_HOLD_W / 2, FAN_HOLD_AT[c][2]), FAN_HOLD_W, FAN_HOLD_L, fc="#222222", ec=C_OUT, lw=0.6, zorder=7.5))
        ax.add_patch(mpatches.Circle((FAN_SW_AT[0] - EP_X + (FAN_SW_DX if c == "A" else -FAN_SW_DX), FAN_SW_AT[1]), TOGGLE_BUSH_D / 2, fc="#C0202A", ec=C_OUT, lw=0.5, zorder=6.2))
    ax.add_patch(R((FAN_SW_AT[0] - EP_X - FAN_SW_PLATE_W / 2, FAN_SW_AT[1] - FAN_SW_PLATE_H / 2), FAN_SW_PLATE_W, FAN_SW_PLATE_H, fc="#B0B0B8", ec=C_OUT, lw=0.8, zorder=5))
    leader(ax, FAN_CONV_X["B"] - EP_X + FAN_CONV_LED[0], FAN_CONV_Z + FAN_CONV_LED[1], LCX, FAN_CONV_Z + 70, f"Fan converters A and B (Orion-Tr 12/12-9, set to {FAN_SUPPLY_V:g}V)\nand a 10A output fuse each, on their own cross-member;\nblack hoods over their green lights", fs=5.6, color=C_DIM, ha="right")
    leader(ax, FAN_SW_AT[0] - EP_X - FAN_SW_PLATE_W / 2 + 4, FAN_SW_AT[1] - 5, LCX, FAN_SW_AT[1] - 95, "Switches FAN A and FAN B", fs=5.6, color=C_DIM, ha="right")

    # ── Battery stack (bottom-left, set-and-forget): pack 1 on the pad, optional pack 2 on a ply shelf ──
    _bx = BA_X - EP_X
    for _z, _lb, _a in [(BA_H_LO, "BAT 1", 1), (BA_STACK_Z2, "BAT 2\n(opt.)", 0.45)]:
        ax.add_patch(R((_bx, _z), BA_PACK_W, BA_H_HI - BA_H_LO, fc=C_BATT, ec=C_OUT, lw=1.0, zorder=4, alpha=_a))
        ax.text(_bx + BA_PACK_W / 2, _z + (BA_H_HI - BA_H_LO) * 0.8, _lb, ha="center", va="center",
                fontsize=5.2, color="white", fontweight="bold", zorder=5)
    ax.add_patch(R((_bx, BA_STACK_Z2 - BA_SHELF_T), BA_PACK_W, BA_SHELF_T, fc="#D9B77E", ec=C_OUT, lw=0.7, zorder=4))
    leader(ax, _bx + 5, (BA_H_LO + BA_H_HI) / 2, LCX, 330, "2× 100Ah Mini packs, stacked\n(pack 2 on a ply shelf)", fs=5.6, color=C_DIM, ha="right")
    # ── Shore charger over the stack ──
    ax.add_patch(R((SHORE_CHG_X - EP_X, SHORE_CHG_Z), SHORE_CHG_W, SHORE_CHG_H, fc="#2E7D5A", ec=C_OUT, lw=0.9, zorder=4))
    ax.text(SHORE_CHG_X - EP_X + SHORE_CHG_W / 2, SHORE_CHG_Z + SHORE_CHG_H * 0.8, "SHORE CHARGER\n12/15", ha="center", va="center", fontsize=3.5, color="white", fontweight="bold", zorder=5)
    import electrical_ac as ac
    # ── 120V boxes on the side lips: the shore charger's outlet, the inverter cord's inlet ──
    for _nm, _, _c, _al, (_k, _at, *_how) in ac.box("inverter inlet") + [q for q in ac.inverter_inlet() if "inlet box" not in q[0]] + [q for q in ac.charger_outlet() if "screw" not in q[0]]:
        if _k == "box":
            _w, _h = _how[0][0], _how[0][2]
        else:
            _w, _h = (2 * _how[1], _how[2]) if _how[0] == "z" else (_how[2], 2 * _how[1])
            _at = (_at[0] - (_how[1] if _how[0] == "z" else 0), 0, _at[2] - (_how[1] if _how[0] != "z" else 0))
        ax.add_patch(R((_at[0] - EP_X, _at[2]), _w, _h, fc=_c, ec=C_OUT, lw=0.5, alpha=_al or 1, zorder=4.7))
    for _q, _lb in ((ac.FRONT["charger outlet"][0], "120V\nOUT"), (ac.FRONT["inverter inlet"][0], "120V\nIN")):
        ax.text(_q[0] - EP_X + (15 - AC_BOX[2] if _lb.endswith("OUT") else 0), _q[2] + (0 if _lb.endswith("OUT") else 42), _lb, ha="center", va="center", fontsize=4, fontweight="bold", zorder=9, bbox=dict(fc="white", ec="none", pad=0.4))
    ax.plot(*zip(*((q[0] - EP_X, q[2]) for q in em.wire_points("AC cord"))), color="#2B2B30", lw=2.4, zorder=4.6)
    # ── Contactor on its ply block (over the inverter) + the main fuse on battery 1's + post ──
    _cx = CONTACTOR_X - EP_X
    _kx, _kz, _kw, _kh = CONTACTOR_BLOCK
    ax.add_patch(R((_kx - EP_X, _kz), _kw, _kh, fc="#D9B77E", ec=C_OUT, lw=0.7, zorder=3.8))
    ax.add_patch(R((_cx, EP_POST_Z), CONTACTOR_W, CONTACTOR_H, fc="#C42B1C", ec=C_OUT, lw=0.9, zorder=4))
    ax.text(_cx + CONTACTOR_W / 2, EP_POST_Z + CONTACTOR_H / 2, "CONT.", ha="center", va="center", fontsize=4.5, color="white", fontweight="bold", zorder=5)
    leader(ax, _kx - EP_X + 3, _kz + _kh - 3, LCX, 640, "Contactor on an 18mm ply block: 4× M6×25 into tee-nuts;\nblock 4× #8 × 1-1/4in from the board's back", fs=5.6, color=C_DIM, ha="right")
    _fx, _, _fz = em.FUSE_STUD
    _s0, _s1 = BA_SHELF_FUSE_SLOT[:2]
    ax.add_patch(R((em.BATTERY_POS[0] - EP_X - MRBF_POST_IN, BA_H_HI), _fx - em.BATTERY_POS[0] + MRBF_POST_IN + MRBF_STUD_IN, _fz - BA_H_HI - 8, fc="#222222", ec=C_OUT, lw=0.8, zorder=4.6))
    ax.add_patch(R((_s0 - EP_X, BA_STACK_Z2 - BA_SHELF_T), _s1 - _s0, BA_SHELF_T, fc="white", ec=C_OUT, lw=0.6, ls=(0, (3, 1.5)), zorder=4.3))
    leader(ax, em.BATTERY_POS[0] - EP_X, BA_H_HI + 8, LCX, 385, "200A MRBF main fuse, on the battery + post;\nit lifts out through the slot in the shelf", fs=5.6, color="#8B1A1A", ha="right")
    # ── Inverter beside the stack, terminals up ──
    _ix = INVERTER_X - EP_X
    ax.add_patch(R((_ix, INVERTER_Z), INVERTER_W, INVERTER_H, fc="#404848", ec=C_OUT, lw=1.0, zorder=4))
    ax.text(_ix + INVERTER_W / 2, INVERTER_Z + INVERTER_H / 2, "INVERTER\n12->120V\n(terminals up)", ha="center", va="center", fontsize=5.0, color="white", fontweight="bold", zorder=5)

    # ── Fascia switch row (EP_DISC_Z) — start-up order 1-4 facing the board: main · PV · Cct-E · pumps; E-stop below ──
    from tbs_constants import EP_MAIN_DX, CCTE_DISC_DX
    dz = EP_DISC_Z
    _h6 = DISCONNECT_D / 2                                # Blue Sea 6006: square body + rotary knob (dial + paddle)
    ax.add_patch(R((em.EP_FASCIA_X0 - EP_X, em.EP_FASCIA_Z0), em.EP_FASCIA_W, em.EP_FASCIA_H, fc="#EFE0C2", ec=C_OUT, lw=0.8, zorder=3.9, alpha=0.6))
    _fx = em.EP_PLY_X1 - EQPANEL_T / 2 - EP_X              # the fascia laps the far lip; its other two screws come through the splash wall
    for _z in EP_FASCIA_SCREW_Z:
        ax.add_patch(mpatches.Circle((_fx, _z), WS8_HEAD_D / 2, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=6.5))
        ax.plot([em.EP_PLY_X0 - EP_X, em.EP_PLY_X0 + SKID_BLOCK_SCREW_L - EP_X], [_z, _z], color=C_OUT, lw=1.0, ls=(0, (3, 1.5)), zorder=6.5)
    leader(ax, em.EP_PLY_X0 + 30 - EP_X, EP_FASCIA_SCREW_Z[0], LCX, 835, "Fascia: 4 #8 × 2in, Z{} and {}:\n2 from the room into the far lip,\n2 through the splash wall, from under the chem shelf".format(*EP_FASCIA_SCREW_Z), fs=5.6, color=C_DIM, ha="right")

    def _m6006(cx, cz):
        ax.add_patch(R((cx - _h6, cz - _h6), DISCONNECT_D, DISCONNECT_D, fc="#D43A2F", ec=C_OUT, lw=1.1, zorder=5))
        ax.add_patch(mpatches.Circle((cx, cz), M6006_HOLE_D / 2, fc="none", ec=C_OUT, lw=0.5, ls=(0, (3, 1.5)), zorder=5.7))
        for a in (-1, 1):
            for b in (-1, 1):
                ax.add_patch(mpatches.Circle((cx + a * M6006_SCREW_P / 2, cz + b * M6006_SCREW_P / 2), 3.5, fc="#D8D8D8", ec=C_OUT, lw=0.4, zorder=5.8))
        ax.add_patch(mpatches.Circle((cx, cz), M6006_DIAL_D / 2, fc="#C0202A", ec=C_OUT, lw=0.7, zorder=5.5))
        ax.add_patch(R((cx - M6006_PADDLE_W / 2, cz - M6006_DIAL_D / 2), M6006_PADDLE_W, M6006_DIAL_D, fc="#A81A22", ec=C_OUT, lw=0.5, zorder=5.6))
    _m6006(EP_MAIN_DX, dz)
    ax.text(EP_MAIN_DX, dz - _h6 - 4, "MAIN DISC.", ha="center", va="top", fontsize=4.2, fontweight="bold", color="#D43A2F", zorder=8, bbox=LBL_BG)
    _m6006(MSW_DX, MSW_BOX_ZC)                            # master pump switch: Blue Sea 6010 dual circuit (same m-Series body)
    ax.text(MSW_DX, MSW_BOX_ZC - _h6 - 4, "PUMPS", ha="center", va="top", fontsize=4.2, fontweight="bold", color="#D43A2F", zorder=8, bbox=LBL_BG)
    _pvx = PV_DISC_X - EP_X
    _m6006(_pvx, PV_DISC_Z + 35)
    ax.text(_pvx, PV_DISC_Z + 35 - _h6 - 4, "PV DISC.", ha="center", va="top", fontsize=4.4, color="#D43A2F", fontweight="bold", zorder=6)
    ax.add_patch(R((EP_ESTOP_DX - ESTOP_PLATE_W / 2, EP_ESTOP_Z - ESTOP_PLATE_H / 2), ESTOP_PLATE_W, ESTOP_PLATE_H,
                   fc="#B0B0B8", ec=C_OUT, lw=0.8, zorder=5))
    ax.add_patch(mpatches.Circle((EP_ESTOP_DX, EP_ESTOP_Z), ESTOP_BTN_D / 2, fc="#C42B1C", ec=C_OUT, lw=1.0, zorder=6))
    ax.text(EP_ESTOP_DX, EP_ESTOP_Z, "E", ha="center", va="center", fontsize=4.6, color="white", fontweight="bold", zorder=7)
    for n, sx in enumerate((EP_MAIN_DX, _pvx, CCTE_DISC_DX, MSW_DX), 1):     # start-up order, engraved on the fascia
        ax.text(sx, dz + 48, str(n), ha="center", va="bottom", fontsize=6, fontweight="bold", color=C_OUT, zorder=6)
    leader(ax, MSW_DX - 25, dz + 20, LCX, 1020, "Fascia switch row in start-up order\n1 main · 2 PV · 3 Cct-E · 4 pumps (shut down 4→1)", fs=5.6, color=C_DIM, ha="right")

    # ── IP65 enclosure (fuse block 5026 + busbars) at chest height ──
    ax.add_patch(R((IP65_ENCL_X, IP65_ENCL_Z0), IP65_ENCL_W, IP65_ENCL_H, fc="none", ec="#8A9AA8", lw=1.0, ls=(0, (4, 2)), zorder=3))
    leader(ax, IP65_ENCL_X, IP65_ENCL_Z0 + IP65_ENCL_H, LCX, 1410, f"IP65 enclosure (DC terminals)\n{IP65_ENCL_W}×{fmt_num(IP65_ENCL_H)}×{fmt_mm(IP65_ENCL_D)} stainless,\n4× M6×25 into tee-nuts, {IP65_WASHER_N} washers behind each corner", fs=5.6, color=C_DIM, ha="right")
    for _x, _z in IP65_SCREWS:
        ax.add_patch(mpatches.Circle((_x - EP_X, _z), 6, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=7))
    # ── Blue Sea 5026, COVER OFF — same geometry + terminal routes as the 3D model (em): negative bus (12 screws +
    #    stud) at the left end, 12 ATO slots, an output screw per slot on its edge, one + stud at the right ──
    from tbs_constants import FUSE4_L, FUSE4_W, FUSEBLK_SLOT, FUSEBLK_H, FUSEBLK_FUSE_IN, RELAY_MOD_W, RELAY_MOD_H, ANL_BLK_W, ANL_BLK_L
    from tbs_constants import RELAY_CX, RELAY_TAB_W, RELAY_TAB_L, RELAY_TAB_HOLE_IN, RELAY_PACKER_N, M5_WASHER_OD, M5_PAN_HEAD_D, BUSBAR_HOLE_INSET, BUSBAR_HOLE_PITCH, BUSBAR_SCREW_L
    ox = -EP_X                                            # sheet X = world X − EP_X
    fb_x0, base_z = em._FBLK_X0 + ox, em._FBLK_Z0
    ax.add_patch(R((fb_x0, base_z), FUSEBLK_W, FUSEBLK_H, fc="#4A4A52", ec=C_OUT, lw=0.9, zorder=4))
    zmid = base_z + FUSEBLK_H / 2
    ax.add_patch(R((em._slot_xz(1)[0] + ox - 6, zmid - 4), em.POS_STUD[0] - em._slot_xz(1)[0] + 12, 8, fc="#C0392B", ec="none", zorder=4.5))
    used = {n: c for c, n in FUSEBLK_SLOT.items()}
    ccol = {lt: col for lt, nm, fz, wr, ld, col in CIRCUITS5}
    for n in range(1, 13):
        x, zs = em._slot_xz(n)
        zf = em._FBLK_Z1 - FUSEBLK_FUSE_IN if n % 2 else em._FBLK_Z0 + FUSEBLK_FUSE_IN
        c = used.get(n)
        ax.add_patch(R((x + ox - 2.3, zf - 8.5), 4.6, 17, fc=ccol[c] if c else "#9A9A9A", ec=C_OUT, lw=0.4, zorder=5))
        ax.add_patch(Circle((x + ox, zs), 2.4, fc="#D8D8D8", ec=C_OUT, lw=0.4, zorder=6))
        if c:
            ax.text(x + ox, zf, c, ha="center", va="center", rotation=90, fontsize=4.0, fontweight="bold", color="white", zorder=7)
    for col_ in range(3):
        for row in range(4):
            x, _, z = em.neg_screw(col_, row)
            ax.add_patch(Circle((x + ox, z), 2.4, fc="#202020", ec=C_OUT, lw=0.4, zorder=6))
    ax.add_patch(Circle((em.NEG_STUD[0] + ox, em.NEG_STUD[2]), 3.2, fc="#202020", ec=C_OUT, lw=0.6, zorder=6))
    ax.add_patch(Circle((em.POS_STUD[0] + ox, em.POS_STUD[2]), 3.2, fc="#C0392B", ec=C_OUT, lw=0.6, zorder=6))
    top = IP65_ENCL_Z0 + IP65_ENCL_H
    for _nm, (_side, _size, _x, _) in em.EP_GLANDS.items():   # one gland per cable: floor and top
        _r, _, _h = em.GLAND_SIZE[_size]
        ax.add_patch(R((_x + ox - _r, IP65_ENCL_Z0 - _h if _side == "floor" else top), 2 * _r, _h, fc="#5A5A5A", ec=C_OUT, lw=0.4, zorder=6.8, alpha=0.8))

    def wire(key, lw=0.9, zorder=7, **kw):                # a cable exactly as the 3D model routes it
        pts = em.wire_points(key)
        ax.plot([q[0] + ox for q in pts], [q[2] for q in pts], color=kw.pop("color", em.EP_WIRES[key][4]), lw=lw, zorder=zorder, **kw)
    for c in "ABDF":                                      # + to the riser (D and F by way of the relays), − returns dashed onto the − bus
        wire(c, color=ccol[c], lw=1.0)
        wire(c + " -", color="#202020", lw=0.6, ls=(0, (3, 1)))
    for c in "DF":
        wire(c + " feed", color=ccol[c], lw=1.0)
    for c in "AB":                                        # converter → output fuse → riser
        for k in (" fuse +", " out"):
            wire(c + k, color=ccol[c], lw=1.0)
        for k in (" in -", " link", " out -"):
            wire(c + k, color="#202020", lw=0.8)
    wire("fan switches", lw=0.8, zorder=4.8)
    wire("fan B switch", lw=0.8, zorder=4.8)
    for c in ("shore +", "shore -", "5026 -", "5026 +", "charge +", "charge link", "fuse feed", "control", "coil ground", "charge -", "bond", "relay ground"):
        wire(c)
    ax.add_patch(R((em.INV_FUSE_X0 + ox, em.INV_FUSE_Z0), ANL_BLK_W, ANL_BLK_L, fc="#222222", ec=C_OUT, lw=0.7, zorder=5))   # Cct E: 5005 below the fascia, 6006 on it
    _m6006(em.INV_DISC_CX + ox, em.INV_DISC_CZ)
    for c in ("inverter +", "inverter link", "inverter out", "inverter -"):
        wire(c, color="#202020" if c.endswith("-") else ccol["E"], lw=1.1, zorder=4.8)
    leader(ax, em.INV_DISC_CX + ox, em.INV_DISC_CZ, LCX, em.INV_DISC_CZ - 125, "Cct E: 6006 disconnect (3rd in the row)\n+ 40A 5005 ANL below the fascia → inverter, 8 AWG", fs=5.6, color=C_DIM, ha="right")
    ax.add_patch(R((em.RM_X0 + ox, em.RM_Z0), RELAY_MOD_W, RELAY_MOD_H, fc="#3A3F48", ec=C_OUT, lw=0.8, alpha=0.85, zorder=7.6))
    ax.text(em.RM_X0 + ox + RELAY_MOD_W / 2, em.RM_Z0 + RELAY_MOD_H / 2, "RELAYS\nD·F", ha="center", va="center", fontsize=4.0,
            color="white", fontweight="bold", zorder=7.7)
    for dx in RELAY_CX:                                   # each relay's one tab above the block, screwed to the cross-member
        tcx = em.RM_X0 + ox + dx
        ax.add_patch(R((tcx - RELAY_TAB_W / 2, em.RM_TOP), RELAY_TAB_W, RELAY_TAB_L, fc="#B8B8B8", ec=C_OUT, lw=0.5, zorder=7.6))
        ax.add_patch(Circle((tcx, em.RM_TOP + RELAY_TAB_L - RELAY_TAB_HOLE_IN), M5_WASHER_OD / 2, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=7.7))
    leader(ax, em.RM_X0 + ox + RELAY_CX[1], em.RM_TOP + RELAY_TAB_L - RELAY_TAB_HOLE_IN, LCX, 1578,
           "Relays D·F: one tab each, #6 × 5/8in screw + M5 washer\ninto the MPPT cross-member ({} M5 washers pack it out)".format(RELAY_PACKER_N),
           fs=5.6, color=C_DIM, ha="right")
    leader(ax, fb_x0 + 3, em._FBLK_Z1 - 30, LCX, 1235, f"Blue Sea 5026, cover off: − bus (12 screws + stud)\n· 12 ATO slots ({len(FUSEBLK_SLOT)} used) · 1× + stud", fs=5.6, color=C_DIM, ha="right")
    leader(ax, em.EP_GLANDS["B +"][2] + ox, top + 9, LCX, 1500, f"{sum(g[0] == 'top' for g in em.EP_GLANDS.values())} glands in the top: A·B + and all − returns, relay feeds,\npump cable, relay ground, bonding wire", fs=5.6, color=C_DIM, ha="right")
    leader(ax, em.EP_GLANDS["shore -"][2] + ox, IP65_ENCL_Z0 - 9, LCX, 1135, f"{sum(g[0] == 'floor' for g in em.EP_GLANDS.values())} glands in the floor: main feed, battery −, inverter ±,\ncharger −, shore −, contactor ground,\nC1 · C2 and the pump cable", fs=5.6, color=C_DIM, ha="right")
    for tag, col in (("+", "#C0392B"), ("-", "#2C2C2C")):  # the busbars stand upright
        bx = em.BUS_AT[tag][0] + ox
        ax.add_patch(R((bx - BUSBAR_H / 2, em.BUS_Z0), BUSBAR_H, BUSBAR_L, fc=col, ec=C_OUT, lw=0.7, zorder=4))
        ax.text(bx, em.BUS_Z0 + BUSBAR_L / 2, {"+": "+", "-": "−"}[tag], ha="center", va="center", fontsize=6, color="white", fontweight="bold", zorder=5)
        for hz in (BUSBAR_HOLE_INSET, BUSBAR_L - BUSBAR_HOLE_INSET):      # M5 pan heads in the #10 mounting holes
            ax.add_patch(Circle((bx, em.BUS_Z0 + hz), M5_PAN_HEAD_D / 2, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=5))
        for z_ in em.BUS_STUD_Z[tag]:                                     # 1/4in studs
            ax.add_patch(Circle((bx, z_), 3.2, fc="#B0B0B0", ec=C_OUT, lw=0.4, zorder=5))
    leader(ax, em.BUS_AT["-"][0] + ox, em.BUS_Z0 + BUSBAR_L - BUSBAR_HOLE_INSET, LCX, 1320,
           f"+ / − busbars (2301 / 2303), upright, 2 screws each:\nM5×{BUSBAR_SCREW_L_POS} on {fmt_mm(BUSBAR_POS_SPACER)} spacers (+), M5×{BUSBAR_SCREW_L} (−)", fs=5.6, color=C_DIM, ha="right")
    ax.add_patch(R((em.CHG_FUSE_X0 - EP_X, em.CHG_FUSE_Z0), ANL_BLK_W, ANL_BLK_L, fc="#222222", ec=C_OUT, lw=0.7, zorder=5))
    ax.add_patch(R((em.FUSE4_X0 - EP_X, em.FUSE4_Z0), FUSE4_L, FUSE4_W, fc="#222222", ec=C_OUT, lw=0.7, zorder=5))
    leader(ax, em.FUSE4_X0 - EP_X + FUSE4_L - 8, em.FUSE4_Z0 + 8, LCX, 745, "Blue Sea 5045, battery side of the contactor:\nshore 20A · contactor 10A · E-stops 2A", fs=5.6, color=C_DIM, ha="right")
    leader(ax, em.CHG_FUSE_X0 - EP_X + ANL_BLK_W / 2, em.CHG_FUSE_Z0 + 10, LCX, 500, "60A charge fuse, Blue Sea 5005 (MPPT →\nbattery side of the contactor)", fs=5.6, color=C_DIM, ha="right")

    # ── MPPT (top of the reachable stack — was ~1970) ──
    mz = MPPT_Z
    ax.add_patch(R((MPPT_PLATE[0] + ox, MPPT_PLATE[1]), *MPPT_PLATE[2:], fc=C_ALUM, ec=C_OUT, lw=0.8, zorder=3.9))
    ax.add_patch(R((15, mz), MPPT_W, MPPT_H, fc="#3A5BA0", ec=C_OUT, lw=1.1, zorder=4))
    ax.add_patch(R((MPPT_XC - MPPT_COVER[0] / 2 + ox, mz - MPPT_COVER[1]), MPPT_COVER[0], MPPT_COVER[1], fc="#2A2A2E", ec=C_OUT, lw=0.8, zorder=4))
    ax.text(15 + MPPT_W / 2 + 50, mz + MPPT_H / 2, "MPPT\n100/50",   # off the C1 riser that crosses its face
            ha="center", va="center", fontsize=5.4, fontweight="bold", color="white", zorder=5)
    ax.text(next(q[0] for q in em.wire_points("PV + in")[::-1] if q[2] > top5) + ox, top5 + 8, "PV IN · 10 AWG", ha="center", va="bottom", fontsize=5.6, color=C_PV_POS, fontweight="bold")

    # ── ceiling-circuit wall riser: out the IP65 box-top glands, back across the box top, up a 40×25 PVC trunk
    # ── Cable riser: on the wall (behind the MPPT, hidden) to the ceiling trunk ──
    _rx0, _rz0 = EP_RISER_X - EP_X - EP_RISER_W / 2, EP_RISER_JOG_Z + 10
    ax.add_patch(R((_rx0, _rz0), EP_RISER_W, top5 + 20 - _rz0, fc="#E8E8E8", ec=C_OUT, lw=0.8, ls=(0, (4, 2)), zorder=2.5))
    varrow(ax, _rx0 + EP_RISER_W / 2, top5 + 22, top5 + 60, col=C_OUT, lw=1.0)
    ax.text(_rx0 + EP_RISER_W + 8, top5 + 62, "40×25 PVC riser trunk\n→ Cct A, B, C, D, F", ha="left", va="center",
            fontsize=4.4, color=C_DIM, zorder=6, bbox=dict(fc="white", ec="none", pad=0.5))

    # ── backboard → wall: weld-stud positions (behind the gear) ──
    for sx_, sz_ in EP_STUDS:
        ax.add_patch(Circle((sx_ + ox, sz_), WALL_STUD_WASHER_OD / 2, fc="none", ec="#C02020", lw=0.9, ls=(0, (3, 1.5)), zorder=9))
        ax.add_patch(Circle((sx_ + ox, sz_), 3, fc="#C02020", ec="none", zorder=9))
    leader(ax, EP_STUDS[1][0] + ox, EP_STUDS[1][1], LCX, EP_STUDS[1][1], f"{len(EP_STUDS)}× M6 weld stud, board → wall (behind the gear)", fs=5.6, color="#C02020", ha="right")

    # ── battery straps, inverter + MPPT foot screws ──
    for zc in BA_STRAP_Z:
        ax.add_patch(R((_bx - 2, zc - BA_STRAP_W / 2), BA_PACK_W + 4, BA_STRAP_W, fc="#2F5D8A", ec=C_OUT, lw=0.6, zorder=5.5))
        ax.add_patch(R((_bx + BA_PACK_W / 2 - 22, zc - BA_STRAP_W / 2 - 3), 44, BA_STRAP_W + 6, fc="#B0B0B8", ec=C_OUT, lw=0.6, zorder=5.6))
    leader(ax, _bx + 5, BA_STRAP_Z[1], LCX, 590, "1in cam-buckle strap round each pack", fs=5.6, color="#2F5D8A", ha="right")
    for sx_, sz_, r_ in [(*q, M5_WASHER_OD / 2) for q in INV_SCREWS] + [(*q, SMS14_HEAD_D / 2) for q in MPPT_SCREWS]:
        ax.add_patch(Circle((sx_ + ox, sz_), r_, fc="#D8D8D8", ec=C_OUT, lw=0.5, zorder=9))

    # ── feed one-line ──
    for c, lw in (("battery +", 2.2), ("contactor out", 2.2), ("main feed", 2.2)):   # battery + post fuse → contactor → main disconnect → (+) busbar
        wire(c, color="#8B1A1A", lw=lw, zorder=5.2)
    wire("battery -", color="#202020", lw=2.2, zorder=3.7)
    for c in ("C1", "C2", "C2 out", "pump feed"):          # fuses C1/C2 → master switch → up through the box to the riser
        wire(c, color=C_CCT_C2 if c.startswith("C2") else C_CCT_C1, lw=1.2, zorder=4.9)
    for c in ("120V", "shore AC", "estop trip", "estop link", "PV + in", "PV + out", "PV -"):
        q = [(x + ox, z) for x, _, z in em.wire_points(c) if z < top5 + 20]
        ax.plot(*zip(*q), color=em.EP_WIRES[c][4], lw=0.9, zorder=3.6, ls=(0, (6, 2)))
    ax.text(EP_RISER_X - EP_X - EP_RISER_W / 2 - 6, top5 + 46, "→ ceiling → pumps (Sheet 4)", ha="right", va="bottom", fontsize=5.0, color=C_CCT_C1, fontweight="bold")

    # ── Fuse schedule table (right, same mm coordinate space) ──
    tx = EP_COL_W + 640                                  # right of the callout column
    th = top5 - 50                                        # header Z
    ax.text(tx, top5 + 80, "FUSE SCHEDULE", ha="left",
            va="bottom", fontsize=8.5, fontweight="bold", color=TITLE_COL)
    cols = [(tx + 55, "POS", "center"), (tx + 100, "CIRCUIT", "left"),
            (tx + 400, "FUSE", "center"), (tx + 540, "WIRE", "center"), (tx + 700, "LOAD", "center")]
    for cxt, label, hh in cols:
        ax.text(cxt, th, label, ha=hh, va="center", fontsize=7.0, fontweight="bold", color=C_OUT)
    ax.plot([tx - 20, tx + 790], [th - 28, th - 28], color=C_OUT, lw=1.0)
    rows5 = CIRCUITS5 + BATTERY_FUSES
    row_h = 576 / len(rows5)
    for i, (lt, nm, fz, wr, ld, col) in enumerate(rows5):
        ry = th - 60 - i * row_h
        ax.add_patch(R((tx - 5, ry - 16), 34, 32, fc=col, ec=C_OUT, lw=0.7))
        ax.text(tx + 62, ry, lt, ha="center", va="center", fontsize=7.0 if len(lt) < 3 else 5.8, fontweight="bold")
        ax.text(tx + 100, ry, nm, ha="left", va="center", fontsize=6.6)
        ax.text(tx + 400, ry, fz, ha="center", va="center", fontsize=6.8, fontweight="bold")
        ax.text(tx + 540, ry, wr, ha="center", va="center", fontsize=6.4)
        ax.text(tx + 700, ry, ld, ha="center", va="center", fontsize=6.4)
    botline = th - 60 - (len(rows5) - 1) * row_h - 26
    ax.plot([tx - 20, tx + 790], [botline, botline], color=C_OUT, lw=0.8)
    draw_notes(ax, [
        "NOTES",
        "· Feed: Battery (+) post fuse, 200A MRBF → contactor → main disconnect (Blue Sea m-Series) → (+) busbar → fuse block.",
        f"· Circuits A/B: each fan runs from its own converter, set to {FAN_SUPPLY_V:g}V, with a 10A fuse before and after it; switches FAN A and FAN B sit in the fascia below switch 4.",
        "· Circuits C1/C2 are switched at the on-panel 2-POLE MASTER PUMP SWITCH (one throw kills both) before they leave for the pumps (Sheet 4).",
        "· 120V: the shore charger plugs into its own outlet box on the side lip; the inverter's whole 2ft cord plugs up into an inlet box on the other lip, open at the bottom. Four one-gang PVC boxes, 14/2 UF-B between them, ground on every device; the inlet's steel plate is piece 9 of Sheet 9.",
        "· Charge: the MPPT and the shore charger join the battery on the contactor's battery stud, each through its own fuse there, so switch 1 and the E-stops do not stop them. 6 AWG link and feed in a sleeve.",
        "· E-stops: two push-to-make contacts side by side (Sheet 7). Label beside each button: battery fire: switch 2 off and shore cord out.",
        f"· Inside the IP65 box everything mounts on its removable back plate, nothing through the box wall: each busbar by 2 zinc M5 pan heads through its #10 holes ({fmt_in(BUSBAR_HOLE_PITCH)} c/c) and the plate, M5 washer + nyloc behind.",
        f"· Backboard on the wall's inner flats: {len(EP_STUDS)}× M6 × 30 CD weld studs (X{EP_STUDS[0][0]}: Z{', '.join(str(z) for x, z in EP_STUDS if x == EP_STUDS[0][0])}; X{EP_STUDS[-1][0]}: Z{', '.join(str(z) for x, z in EP_STUDS if x == EP_STUDS[-1][0])}), {fmt_dia(WALL_STUD_HOLE_D)} board holes, Ø18 washer + nyloc each.",
        f"· Side lips: {len(EP_LIP_SCREW_Z)}× #8 × 2in each, from the board's back into the lip's edge, Z{fmt_num(EP_LIP_SCREW_Z[0])} up at {fmt_mm(EP_LIP_SCREW_Z[1] - EP_LIP_SCREW_Z[0])}, but the far lip's third at Z{fmt_num(EP_LIP_SCREW_Z_R[EP_LIP_SCREW_LOW[0]])}; drive them before the board is hung.",
        f"· Cross-members: 4 clips behind the MPPT's, at Z{EP_XM_CLIP_Z[0]} and {EP_XM_CLIP_Z[1]}, and 3 behind the fan converters' (Z{FAN_XM_CLIP_Z['right'][0]} both sides, Z{FAN_XM_CLIP_Z['right'][1]} far side), 1 × 1 × 3/16in angle × {fmt_mm(EP_CLIP_L)}; #14 × 3/4in through the steel into the ply, 2 to the lip + 1 to the cross-member.",
        f"· 2/0 cables: no bend under {fmt_mm(em.CABLE_2_0_BEND)}. The switches sit in Ø{M6006_HOLE_D} holes, 4 #10 × 1in screws each on {M6006_SCREW_P}mm centers; pilot the holes.",
        f"· +X side lip: front edge cut back {fmt_mm(EQPANEL_T)} where the fascia laps it; Ø3mm pilots for its 4 screws. Bonding wire: lug on bare wall steel at X{fmt_num(em.BOND_LUG[0])}, Z{fmt_num(em.BOND_LUG[2])}.",
        f"· Battery shelf on two angles of the same stock: {fmt_mm(BA_SHELF_SIDE[1])} on the side lip, {fmt_mm(BA_SHELF_BACK[1])} on the backboard; #14 × 3/4in, 10 in all.",
        f"· Battery straps: one 1in cam-buckle strap round each pack at Z{' and '.join(fmt_num(z) for z in BA_STRAP_Z)}, through 2 slots in the backboard (X{fmt_num(BA_STRAP_SLOTS[0][0])}–{fmt_num(BA_STRAP_SLOTS[0][1])} and X{fmt_num(BA_STRAP_SLOTS[1][0])}–{fmt_num(BA_STRAP_SLOTS[1][1])}, {fmt_mm(BA_STRAP_SLOT_H)} tall); {fmt_mm(BA_STRAP_GROOVE)} deep grooves in the lip and across the board's back take the strap. Buckle in front.",
        "· Inverter: 4 #6 × 5/8in + M5 washers into the backboard, 166 × 166mm centers. MPPT: 4 #14 × 3/4in through its slots and its 1/8in aluminum sheet into the cross-member; mark the holes from the unit.",
    ], tx, botline - 40, spacing=26, fs=6, wrap=66, width=760)

    _mirror_panel(ax, -20, EP_COL_W + 20)                 # operator's view: from inside, facing the board
    ax.set_xlim(-130, tx + 830)
    ax.set_ylim(-60, top5 + 170)   # headroom below the panel (bottom at BA_H_LO-12=148) for the title block

    title_block(ax, "SHEET 5 OF 9",
                drawing_title="MAIN PANEL — LAYOUT",
                subtitle="True-scale front elevation, viewed from inside facing the board · feed one-line · fuse schedule",
                scale_note="True scale · mm (equal aspect)",
                doc_id="TBS-ELEC", height=0.07)

    plt.savefig(f"{DIAGRAMS_DIR}/electrical-sheet5.png", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.10, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet5.png  Done.")




def draw_sheet6():
    """External Power Panel — folded in from the retired generate_power_panel_diagram.py
    (2026-06). Shared palette colors come from tbs_constants (single source); only the
    panel-specific fills below are local."""
    C_BOX   = "#E8E0C8"      # panel face plate fill
    C_NEMA  = "#FFF0CC"       # NEMA inlet fill
    C_AC    = "#A07820"       # AC shore power color
    C_INT   = "#F0FFF0"       # interior zone

    # ── Panel dimensions (mm) ───────────────────────────────────────────────────
    PLATE_W  = PWR_PANEL_W         # 300mm face plate
    PLATE_H  = PWR_PANEL_H         # 200mm face plate
    PLATE_T  = PWR_PANEL_D         # 3mm steel face plate
    CUT_W    = PWR_PANEL_CUTOUT_W  # wall cutout = the pan's outside
    CUT_H    = PWR_PANEL_CUTOUT_H
    PAN_T, PAN_FL = PWR_PANEL_SHROUD_T, PWR_PANEL_FLANGE
    GASKET_T = 3                   # neoprene gasket thickness
    MOUNT_HOLE_D = PWR_HOOD_ROD_HOLE   # cover-hood rod holes
    MOUNT_INSET  = PWR_HOOD_ROD_IN              # mounting hole inset from plate edge

    # MC4 connector layout
    MC4_R    = 8              # MC4 bulkhead connector radius
    MC4_X    = sum(PP_MC4_XS) / 2          # MC4 column X from panel left edge
    MC4_GAP  = PP_MC4_XS[1] - PP_MC4_XS[0]  # gap between + and - in a pair
    MC4_DEPTH = 40            # MC4 bulkhead protrusion behind plate (mm)

    # NEMA inlet
    NEMA_X, NEMA_Y = PP_INLET   # shore-inlet center

    # AC outlet position (Circuit E — evap cooler, 120V) — repurposed DT_* anchors
    DT_R     = 10             # connector body radius (mm)
    DT_X, DT_Y = PP_DUPLEX[0], PP_DUPLEX[1]   # duplex center
    DT_DEPTH = 30             # body protrusion behind plate (mm)
    C_DT     = "#E8884A"      # orange — matches pump/cooler circuit color

    # Emergency cut-off (E-stop) — external battery kill; trips the battery contactor
    ESTOP_X, ESTOP_Y = PP_ESTOP_XY   # E-stop center
    ESTOP_R      = ESTOP_BTN_D / 2   # 8382K265 button
    ESTOP_DEPTH  = ESTOP_BODY_D      # contact body behind the plate (mm)
    C_ESTOP      = "#C42B1C"  # emergency red

    fig = plt.figure(figsize=(22, 15))
    fig.patch.set_facecolor("white")

    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1], height_ratios=[3, 1.2],
                          hspace=0.25, wspace=0.3,
                          left=0.05, right=0.95, top=0.92, bottom=0.08)

    # ═════════════════════════════════════════════════════════════════════════
    # VIEW A — Front Elevation (panel face, exterior view)
    # ═════════════════════════════════════════════════════════════════════════
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.set_aspect("equal")
    ax_a.axis("off")


    pad = 80
    ax_a.set_xlim((-pad), (PLATE_W + pad))
    ax_a.set_ylim((-pad), (PLATE_H + pad))

    # Box front-face outline (the exterior face the components mount to)
    draw_rect(ax_a, (0), (0), (PLATE_W), (PLATE_H),
              fc=C_ALUM, color=C_OUT, lw=2.0, zorder=3)

    # The face plate sits at the back of a recessed pan: pan walls round its edge + the flange lapping the skin
    ax_a.add_patch(mpatches.Rectangle((-PAN_T - PAN_FL, -PAN_T - PAN_FL), PLATE_W + 2 * (PAN_T + PAN_FL),
                                      PLATE_H + 2 * (PAN_T + PAN_FL), fc=C_STEEL, ec=C_OUT, lw=1.2, alpha=0.35, zorder=2))
    ax_a.add_patch(mpatches.Rectangle((-PAN_T, -PAN_T), PLATE_W + 2 * PAN_T, PLATE_H + 2 * PAN_T,
                                      fc="none", ec=C_OUT, lw=1.0, zorder=2.5))
    ax_a.text(-PAN_T - PAN_FL + 4, -PAN_T - PAN_FL + 4, f"PAN FLANGE {fmt_mm(PAN_FL)} (on the wall skin)",
              ha="left", va="bottom", fontsize=5.5, color=C_DIM, style="italic", **FONT, zorder=4)

    # Mounting holes (4 corners)
    for mx, my in [(MOUNT_INSET, MOUNT_INSET),
                   (PLATE_W - MOUNT_INSET, MOUNT_INSET),
                   (MOUNT_INSET, PLATE_H - MOUNT_INSET),
                   (PLATE_W - MOUNT_INSET, PLATE_H - MOUNT_INSET)]:
        draw_circle(ax_a, (mx), (my), (MOUNT_HOLE_D / 2),
                     lw=0.8, color=C_DIM, zorder=5)

    # MC4 bulkhead connectors — 3 pairs on left side
    for i, cy in enumerate(PP_MC4_ZS):
        draw_mc4_bulkhead(ax_a, MC4_X - MC4_GAP / 2, cy, r=MC4_R, positive=True)
        draw_mc4_bulkhead(ax_a, MC4_X + MC4_GAP / 2, cy, r=MC4_R, positive=False)
        ax_a.text((MC4_X + MC4_GAP / 2 + MC4_R + 8), (cy),
                  f"PV{i + 1}", ha="left", va="center",
                  fontsize=7, color=C_PV_POS, fontweight="bold", **FONT, zorder=6)

    # NEMA 5-15 weatherproof inlet (male) — right side, shore-power feed in
    draw_nema_inlet(ax_a, NEMA_X, NEMA_Y, PP_INLET_COVER, PP_INLET_BODY[0], PP_INLET_SCREWS)

    # Weatherproof AC outlet — Circuit E (evap cooler, 120V):
    # Leviton W5320 WR duplex under a 5981-UCL bubble in-use cover
    draw_wr_duplex_outlet(ax_a, DT_X, DT_Y, (OUTLET_L, OUTLET_W), (OUTLET_STRAP_L, OUTLET_STRAP_W), PP_DUPLEX_COVER, OUTLET_SCREW_PITCH)
    # solar busbar screws, through the plate from outside, a sealing washer under each head
    for bx, bz in PP_PV_BUS:
        for s_ in (-1, 1):
            draw_circle(ax_a, bx, bz + s_ * PV_BUS_MOUNT / 2, PWR_HOOD_SEAL_OD / 2, lw=0.8, color=C_DIM, zorder=5)
            draw_circle(ax_a, bx, bz + s_ * PV_BUS_MOUNT / 2, M5_PAN_HEAD_D / 2, lw=0.8, color=C_DIM, zorder=5)

    # Emergency cut-off (E-stop) — McMaster 8382K265, 22mm mount
    ax_a.add_patch(mpatches.Circle((ESTOP_X, ESTOP_Y), ESTOP_R, fc=C_ESTOP, ec="#7A1810", lw=1.4, zorder=6))
    ax_a.text(ESTOP_X, ESTOP_Y - ESTOP_R - 4, "STOP", ha="center", va="top", fontsize=6.5, fontweight="bold",
              color=C_ESTOP, zorder=7, **FONT)

    # Title
    ax_a.text((PLATE_W / 2), (PLATE_H + 55),
              "VIEW A — FRONT ELEVATION (EXTERIOR FACE)",
              ha="center", va="bottom", fontsize=9, fontweight="bold",
              color=C_OUT, **FONT)

    # Dimensions
    PLATE_DIM_OFF = -PAN_T - PAN_FL - 15            # outside the pan flange, traced back to the plate corners
    draw_dim_h(ax_a, (0), (PLATE_W), PLATE_DIM_OFF,
               f"{fmt_mm(PLATE_W)}", fs=7, above=False, font=FONT)
    draw_dim_v(ax_a, PLATE_DIM_OFF, (0), (PLATE_H),
               f"{fmt_mm(PLATE_H)}", fs=7, font=FONT)
    _wit = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    for _xe in (0, PLATE_W):
        ax_a.plot([_xe, _xe], [0, PLATE_DIM_OFF], **_wit)
    for _ye in (0, PLATE_H):
        ax_a.plot([0, PLATE_DIM_OFF], [_ye, _ye], **_wit)

    # Leaders
    FLANGE_MID_Z = PLATE_H + PAN_T + PAN_FL / 2      # the flange band above the plate: clear of the plate and the view title
    leader(ax_a, (MC4_X), (PP_MC4_ZS[-1] + MC4_R + 5),
           -PAN_T - PAN_FL + 4, FLANGE_MID_Z,
           "SOLAR PV INPUTS (×3 PAIRS)\n3×200W array (parallel) → MPPT\nIP67 MC4 bulkheads",
           fs=6.5, color=C_PV_POS, ha="left", arrow_style="-|>", font=FONT)

    leader(ax_a, NEMA_X + PP_INLET_COVER[0] / 2, NEMA_Y,
           (PLATE_W + 40), (NEMA_Y + 10),
           "NEMA 5-15P INLET, on its side\n(Leviton 5278-CWP, flip cover)\n120V AC SHORE POWER",
           fs=6.5, color=C_AC, ha="left", arrow_style="-|>", font=FONT)

    leader(ax_a, (DT_X + PP_DUPLEX_COVER[0] / 2), (DT_Y),
           (PLATE_W + 40), (DT_Y - 25),
           "WEATHERPROOF AC OUTLET, on its side\n(120V WR duplex; GFCI at inverter) — CIRCUIT E COOLER,\nunder its clear in-use cover (cover off + travel plate\non for transport)",
           fs=6, color=C_AC, ha="left", arrow_style="-|>", font=FONT)

    leader(ax_a, (ESTOP_X), (ESTOP_Y + ESTOP_R + 3),
           ESTOP_X + 40, FLANGE_MID_Z,
           f"EMERGENCY CUT-OFF (E-STOP)\nMcMaster 8382K265 · 22mm mount · {fmt_in(ESTOP_BTN_D)} button · OPENS BATTERY CONTACTOR",
           fs=6.5, color=C_ESTOP, ha="center", arrow_style="-|>", font=FONT)

    leader(ax_a, (PLATE_W - MOUNT_INSET + MOUNT_HOLE_D),
           (PLATE_H - MOUNT_INSET),
           (PLATE_W + 40), (PLATE_H + 30),
           f"M{PWR_HOOD_ROD_D} COVER-HOOD\nRODS (×4), CAP NUT\n+ SEALING WASHER",
           fs=6, color=C_DIM, arrow_style="-|>", font=FONT)

    # ═════════════════════════════════════════════════════════════════════════
    # VIEW B — Cross-Section Through the Corrugated Wall (penetration-box detail)
    # ═════════════════════════════════════════════════════════════════════════
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.set_aspect("equal")
    ax_b.axis("off")

    mm_v         = 0.7                      # drawing units per real mm (height axis)
    plate_h_draw = PLATE_H * mm_v           # face plate height
    pan_t_draw   = PAN_T * mm_v * 2         # pan wall (drawn 2× for legibility)
    fl_draw      = PAN_FL * mm_v            # flange overhang

    # Depth (horizontal) axis — exaggerated for readability; real values in the leaders
    flange_t = 5                     # flange plate (drawn)
    corr_d   = CONTAINER_CORRUGATION_DEPTH * mm_v     # crest to valley, at the height axis's scale
    sheet_t  = 7                     # steel sheet thickness
    crest_x  = 0                     # wall skin (corrugation crests) — the flange seats here
    valley_x = crest_x + corr_d
    wall_int = valley_x + sheet_t    # wall interior face
    face_x0  = wall_int + 5          # face plate EXTERIOR surface — just inside the room
    face_t   = 8
    face_x1  = face_x0 + face_t      # face plate inner surface
    conn_out = (face_x0 - crest_x) * PWR_PANEL_PROUD / PWR_PANEL_BOX_D   # deepest device ends inside the skin
    conn_in  = 30                    # device body depth behind the plate
    hood_d   = 62                    # interior cover hood depth (drawn)

    sec_h   = plate_h_draw
    ext_pad = 120
    int_pad = 230
    ax_b.set_xlim(-ext_pad, face_x1 + int_pad)
    ax_b.set_ylim(-48, sec_h + 92)
    ax_b.add_patch(mpatches.Rectangle((wall_int, -28), face_x1 + int_pad - wall_int, sec_h + 100,
                   fc=C_INT, ec="none", alpha=0.3, zorder=1))

    # ── Corrugated wall bands above + below the pan (trapezoid flutes, crests at crest_x) ──
    CRv, WBv, VLv = 13.0, 12.0, 13.0
    def corr_band(y0, y1, up=True):
        steps = [(CRv, crest_x), (WBv, valley_x), (VLv, valley_x), (WBv, crest_x)]
        s_ = 1 if up else -1
        start, end = (y0, y1) if up else (y1, y0)
        pts, y, i = [(crest_x, start)], start, 0
        while (y < end) if up else (y > end):
            dy, xend = steps[i % 4]
            x0 = pts[-1][0]
            if (y + s_ * dy <= end) if up else (y + s_ * dy >= end):
                pts.append((xend, y + s_ * dy))
            else:
                frac = abs(end - y) / dy
                pts.append((x0 + (xend - x0) * frac, end))
                break
            y += s_ * dy; i += 1
        pts += [(wall_int, end), (wall_int, start)]
        ax_b.add_patch(mpatches.Polygon(pts, closed=True, fc=C_WALL, ec=C_OUT, lw=1.3, zorder=3))
    cut_top, cut_bot = sec_h + pan_t_draw, -pan_t_draw
    corr_band(cut_top, sec_h + 24 + fl_draw, up=True)
    corr_band(-24 - fl_draw, cut_bot, up=False)

    # ── Flange (on the crests) + a steel closure welded into each valley at the flange's outer edge ──
    clo_draw = PWR_PANEL_CLOSURE_T * mm_v * 2               # drawn 2× like the pan walls
    for yy0 in (cut_top + fl_draw - clo_draw, cut_bot - fl_draw):
        draw_rect(ax_b, crest_x, yy0, valley_x - crest_x, clo_draw, fc=C_STEEL, color=C_OUT, lw=0.9, zorder=3.5)
    draw_rect(ax_b, crest_x - flange_t, cut_bot - fl_draw, flange_t, sec_h + 2 * (pan_t_draw + fl_draw),
              fc=C_STEEL, color=C_OUT, lw=1.3, zorder=6)
    # ── Pan walls (top + bottom) from the flange to the face plate, and the face plate ──
    for yy in (sec_h, -pan_t_draw):
        draw_rect(ax_b, crest_x, yy, face_x0 - crest_x, pan_t_draw, fc=C_STEEL, color=C_OUT, lw=1.0, zorder=6)
    draw_rect(ax_b, face_x0, 0, face_t, plate_h_draw, fc=C_BOX, color=C_OUT, lw=1.8, zorder=6)
    # ── Interior cover hood: back + top, OPEN at the bottom (cables enter from below) ──
    draw_rect(ax_b, face_x1 + hood_d - 3, 0, 3, plate_h_draw, fc=C_STEEL, color=C_OUT, lw=1.0, zorder=6)
    draw_rect(ax_b, face_x1, plate_h_draw - 3, hood_d, 3, fc=C_STEEL, color=C_OUT, lw=1.0, zorder=6)
    # hood rod: cap nut + sealing washer outside, washer + nyloc at the plate and at the hood's back
    ry, rh = plate_h_draw - PWR_HOOD_ROD_IN * mm_v, PWR_HOOD_ROD_D * mm_v
    xh, seal, cap, nut = face_x1 + hood_d, PWR_HOOD_SEAL_T, PWR_HOOD_CAP_H, PWR_HOOD_WASHER_T + PWR_HOOD_NUT_H
    draw_rect(ax_b, face_x0 - seal - PWR_HOOD_CAP_IN, ry - rh / 2, xh + nut + 4 - (face_x0 - seal - PWR_HOOD_CAP_IN), rh, fc="#D8DCE0", color=C_OUT, lw=0.7, zorder=7)
    for x_, w_, h_, c_ in ((face_x0 - seal, seal, PWR_HOOD_SEAL_OD, "#3A3A3A"), (face_x0 - seal - cap, cap, PWR_HOOD_CAP_AF, "#C4C8CC"),
                           (face_x1, nut, PWR_HOOD_CAP_AF, "#C4C8CC"), (xh, nut, PWR_HOOD_CAP_AF, "#C4C8CC")):
        draw_rect(ax_b, x_, ry - h_ * mm_v / 2, w_, h_ * mm_v, fc=c_, color=C_OUT, lw=0.7, zorder=8)
    leader(ax_b, xh + nut, ry, xh + 40, sec_h + 14, f"M{PWR_HOOD_ROD_D} × {fmt_mm(PWR_HOOD_ROD_L)} rod: cap nut + sealing\nwasher outside, washer + nyloc inside",
           fs=5.5, color=C_DIM, ha="left", font=FONT)

    # ── Face-mounted devices: mate face OUT into the recess, body + wiring INTO the hood ──
    lab_x = face_x1 + hood_d + 34                 # interior label column, right of the hood
    def face_conn(cy, hh, body_fc, body_ec, lead_col, lead_ls="-", cover=False, out=conn_out, body_out=None, lead_dx=10, lead_y=-14, lead_lbl=""):
        body_out = body_out or out * (0.7 if cover else 1.0)
        draw_rect(ax_b, face_x0 - body_out, cy - hh / 2, body_out, hh,
                  fc=body_fc, color=body_ec, lw=1.0, zorder=5)
        draw_rect(ax_b, face_x1, cy - hh * 0.42, conn_in, hh * 0.84, fc=body_fc, color=body_ec, lw=0.8, zorder=4.5)
        if cover:
            ax_b.add_patch(mpatches.FancyBboxPatch((face_x0 - out, cy - hh * 0.72), out * 0.3, hh * 1.44,
                boxstyle="round,pad=1,rounding_size=4", fc="#EAF4FF", ec="#5A7A9A", lw=1.2, alpha=0.6, zorder=5.6))
        ax_b.plot([face_x1 + conn_in, face_x1 + conn_in + lead_dx, face_x1 + conn_in + lead_dx, lab_x - 4],
                  [cy, cy, lead_y, lead_y], color=lead_col, lw=2.4, ls=lead_ls, zorder=5)   # down out the hood's open bottom
        ax_b.text(lab_x, lead_y, lead_lbl, color=lead_col, fontsize=7, fontweight="bold", va="center", ha="left", **FONT, zorder=7)

    q = sec_h / 4
    mc4_cy = q * 1
    mc4_dz = 11 * mm_v
    for k in (-1, 0, 1):
        scy = mc4_cy + k * mc4_dz
        draw_rect(ax_b, face_x0 - conn_out * 0.5, scy - 3 * mm_v, conn_out * 0.5, 6 * mm_v, fc="#F0CFCF", color=C_PV_POS, lw=0.9, zorder=5)
        draw_rect(ax_b, face_x1, scy - 2.5 * mm_v, conn_in, 5 * mm_v, fc="#F0CFCF", color=C_PV_POS, lw=0.7, zorder=4.5)
    bus_x = face_x1 + conn_in + 14                  # solar busbars: the 3 pairs land on them, one feed each out
    for k in (-1, 0, 1):
        ax_b.plot([face_x1 + conn_in, bus_x], [mc4_cy + k * mc4_dz] * 2, color=C_PV_POS, lw=1.3, zorder=5)
    draw_rect(ax_b, bus_x, mc4_cy - PV_BUS_BODY_L * mm_v / 4, 8, PV_BUS_BODY_L * mm_v / 2, fc="#F2F2EE", color=C_OUT, lw=0.9, zorder=6)
    leader(ax_b, bus_x + 8, mc4_cy + 4, face_x1 + hood_d + 40, mc4_cy + 10, "SOLAR BUSBARS: Blue Sea 2314, one + and one −,\non the plate's inner face (drawn away from it)", fs=5.5, color=C_PV_POS, ha="left", font=FONT)
    ax_b.plot([bus_x, bus_x, lab_x - 4], [mc4_cy, -36, -36], color=C_PV_POS, lw=1.8, zorder=5)
    ax_b.text(lab_x, -36, "→ MPPT", color=C_PV_POS, fontsize=7, fontweight="bold", va="center", ha="left", **FONT, zorder=7)
    C_SHORE, C_SHORE_BODY   = C_AC, "#EBD494"
    C_OUTLET, C_OUTLET_BODY = "#E8884A", "#F6C79E"
    inlet_cy, outlet_cy = q * 3.1, q * 2.1
    face_conn(inlet_cy, 11 * mm_v, C_SHORE_BODY, C_SHORE, C_SHORE, cover=True, lead_dx=8, lead_y=-14, lead_lbl="→ CHARGER")
    face_conn(outlet_cy, 11 * mm_v, C_OUTLET_BODY, C_OUTLET, C_OUTLET, lead_ls="--", cover=True, out=(face_x0 - crest_x) * PP_DUPLEX_COVER_D / PWR_PANEL_BOX_D, body_out=conn_out * 0.25, lead_dx=15, lead_y=-25, lead_lbl="← CCT E (inverter)")
    es_cy = q * 0.4
    draw_rect(ax_b, face_x0 - conn_out * 0.85, es_cy - 4 * mm_v, conn_out * 0.85, 8 * mm_v, fc=C_ESTOP, color=C_OUT, lw=0.8, zorder=5.4)
    ax_b.add_patch(mpatches.Circle((face_x0 - conn_out * 0.85, es_cy), 5.5 * mm_v, fc=C_ESTOP, ec=C_OUT, lw=1.0, zorder=5.6))
    draw_rect(ax_b, face_x1, es_cy - 3 * mm_v, conn_in * 0.7, 6 * mm_v, fc=C_ESTOP, color=C_OUT, lw=0.7, zorder=4.4)

    # ── Labels ──
    ax_b.text(-ext_pad + 12, sec_h + 62, "EXTERIOR", fontsize=9, fontweight="bold", color=C_DIM, ha="left", va="bottom", **FONT)
    ax_b.text(face_x1 + int_pad / 2, sec_h + 62, "INTERIOR", fontsize=9, fontweight="bold", color=C_DIM, ha="center", va="bottom", **FONT)
    ax_b.text((crest_x + face_x1 + hood_d) / 2, sec_h + 80, "VIEW B — CROSS-SECTION (RECESSED PAN)",
              ha="center", va="bottom", fontsize=9, fontweight="bold", color=C_OUT, **FONT)
    ax_b.text(face_x0 - conn_out - 14, es_cy, "E-STOP", color=C_ESTOP, fontsize=6.5, fontweight="bold", va="center", ha="right", **FONT, zorder=7)
    ax_b.text(face_x1 + 2, -44, "cables enter the hood from below; PV + through its side", color=C_DIM, fontsize=6, va="top", ha="left", **FONT, zorder=7)
    leader(ax_b, face_x0 + face_t / 2, plate_h_draw * 0.82, face_x1 + hood_d + 40, sec_h + 40,
           f"FACE PLATE {fmt_mm(PLATE_T)} — {fmt_mm(PWR_PANEL_FACE_Y)} inside the wall\n(devices surface-mounted + gasketed)",
           fs=6, color=C_OUT, ha="left", arrow_style="-|>", font=FONT)
    leader(ax_b, (crest_x + face_x0) / 2, sec_h + pan_t_draw / 2, -ext_pad + 20, sec_h + 40,
           f"PAN WALLS {fmt_mm(PAN_T)} × {fmt_mm(PWR_PANEL_BOX_D)} deep\nwelded round the plate edge;\nFLANGE {fmt_mm(PAN_FL)} on the crests",
           fs=6, color=C_OUT, ha="left", arrow_style="-|>", font=FONT)
    leader(ax_b, face_x1 + hood_d - 1.5, plate_h_draw * 0.55, face_x1 + hood_d + 40, plate_h_draw * 0.62,
           f"COVER HOOD {fmt_mm(PWR_PANEL_COVER_T)}, {fmt_mm(PWR_PANEL_COVER_D)} deep\n(back + top + sides; open bottom)",
           fs=6, color=C_OUT, ha="left", arrow_style="-|>", font=FONT)
    leader(ax_b, (crest_x + valley_x) / 2, cut_bot - fl_draw + clo_draw / 2, -ext_pad + 20, cut_bot - fl_draw - 2,
           f"VALLEY CLOSURES {fmt_mm(PWR_PANEL_CLOSURE_T)} steel,\nwelded in at the flange edge;\nSikaflex-1a at the weld toes\n(water- + light-tight)",
           fs=6, color=C_OUT, ha="left", va="top", arrow_style="-|>", font=FONT)
    draw_dim_v(ax_b, face_x1 + hood_d + 12, 0, plate_h_draw, f"{fmt_mm(PLATE_H)} PLATE", fs=6, right=True, font=FONT)
    ax_b.text(-ext_pad + 12, -60, f"In transport the deepest device (the E-stop's head, {fmt_mm(PWR_PANEL_PROUD)}) ends {fmt_mm(PWR_PANEL_SKIN_CLR)} inside the skin — within the ISO envelope;\nthe outlet's cover ({fmt_mm(round(PP_DUPLEX_COVER_D))} deep) comes off and the travel plate goes on. Depth axis not to scale.",
              fontsize=5.6, color=C_DIM, ha="left", va="top", **FONT)

    # ═════════════════════════════════════════════════════════════════════════
    # VIEW C — Simplified Wiring Schematic
    # ═════════════════════════════════════════════════════════════════════════
    ax_c = fig.add_subplot(gs[1, :])
    ax_c.set_aspect("equal")
    ax_c.axis("off")
    ax_c.set_xlim(0, 220)            # sheet-mm (schematic, not to scale)
    ax_c.set_ylim(-37, 45)

    ax_c.text(87.5, 46, "VIEW C — WIRING SCHEMATIC",
              ha="center", va="bottom", fontsize=9, fontweight="bold",
              color=C_OUT, **FONT)

    def sbox(ax, x, y, w, h, label, sublabel="", fc="white", tc=C_OUT):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                     boxstyle="round,pad=0.6", fc=fc, ec=C_OUT, lw=1.2, zorder=3))
        ax.text(x + w / 2, y + h / 2 + (1.2 if sublabel else 0), label,
                ha="center", va="center", fontsize=7.5, fontweight="bold",
                color=tc, **FONT, zorder=4)
        if sublabel:
            ax.text(x + w / 2, y + h / 2 - 1.5, sublabel,
                    ha="center", va="center", fontsize=6, color=C_DIM,
                    **FONT, zorder=4)

    def sarrow(ax, x1, y, x2, col=C_OUT, lw=1.8):
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw), zorder=3)

    row_bot = 8
    row_top = 28

    # Solar path (top row)
    sbox(ax_c, 5, row_top, 28, 9,
         "SOLAR PANELS", SOLAR_ARRAY_TXT, fc="#E8F5E8", tc=C_PV_POS)
    sarrow(ax_c, 33, row_top + 4.5, 45, col=C_PV_POS)
    ax_c.text(39, row_top + 6.5, "MC4", fontsize=6, color=C_PV_POS,
              ha="center", **FONT)
    ax_c.text(39, row_top + 9.6, "15A fuse / string · 3 strings to the wall", fontsize=4.6,
              color=C_PV_POS, ha="center", va="bottom", **FONT)

    sbox(ax_c, 45, row_top, 30, 9,
         "PENETRATION BOX", "MC4 bulkhead ×3", fc=C_ALUM)
    sarrow(ax_c, 75, row_top + 4.5, 100, col=C_PV_POS)
    ax_c.text(87.5, row_top + 6.5, "10 AWG PV", fontsize=6, color=C_PV_POS,
              ha="center", **FONT)

    sbox(ax_c, 100, row_top, 32, 9,
         "MPPT CONTROLLER", "Victron 100/50", fc="#FFF3CC")
    sarrow(ax_c, 132, row_top + 4.5, 145, col=C_CL)
    sbox(ax_c, 145, row_top - 3, 34, 15,
         "BATTERY 1×100Ah", "std · 2nd pack: plug-in", fc="#E0E8F8")

    # Shore power path (bottom row)
    sbox(ax_c, 5, row_bot, 28, 9,
         "SHORE POWER", "120V AC grid", fc=C_NEMA, tc=C_AC)
    sarrow(ax_c, 33, row_bot + 4.5, 45, col=C_AC)
    ax_c.text(87.5, row_bot + 6.5, "14/2 UF-B", fontsize=6, color=C_AC, ha="center", **FONT)
    ax_c.text(39, row_bot + 6.5, "GFCI, cord", fontsize=6, color=C_AC,
              ha="center", **FONT)

    sbox(ax_c, 45, row_bot, 30, 9,
         "PENETRATION BOX", "NEMA 5-15P inlet", fc=C_ALUM)
    sarrow(ax_c, 75, row_bot + 4.5, 100, col=C_AC)

    sbox(ax_c, 100, row_bot, 32, 9,
         "SHORE CHARGER", "Victron IP65 12/15", fc="#F5EDD0", tc=C_AC)
    # Continuous line from shore charger to battery bank
    bat_cx = 160
    ax_c.plot([132, bat_cx], [row_bot + 4.5, row_bot + 4.5],
              color=C_AC, lw=1.8, zorder=3)
    ax_c.annotate("", xy=(bat_cx, row_top - 3), xytext=(bat_cx, row_bot + 4.5),
                  arrowprops=dict(arrowstyle="-|>", color=C_AC, lw=1.8,
                                  connectionstyle="arc3,rad=0"), zorder=3)
    ax_c.text(bat_cx - 1.5, (row_top + row_bot) / 2 + 3, "12V DC\ncharge",
              fontsize=6, color=C_AC, ha="right", va="center", **FONT)

    # Cooler AC output path (bottom row — reverse direction: interior → exterior)
    row_cool = -4
    sbox(ax_c, 5, row_cool, 28, 9,
         "EVAP COOLER", f"120V AC  {EVAP_COOLER_W_AC}W", fc="#FFE0C0", tc=C_DT)
    sarrow(ax_c, 45, row_cool + 4.5, 33, col=C_DT)
    ax_c.text(39, row_cool + 6.5, "AC cord", fontsize=6, color=C_DT,
              ha="center", **FONT)

    sbox(ax_c, 45, row_cool, 30, 9,
         "PENETRATION BOX", "120V AC WR outlet", fc=C_ALUM)
    sarrow(ax_c, 100, row_cool + 4.5, 75, col=C_DT)
    ax_c.text(87.5, row_cool + 6.5, "14/2 UF-B", fontsize=6, color=C_DT,
              ha="center", **FONT)

    sbox(ax_c, 100, row_cool, 32, 9,
         "INVERTER + FUSE", "12→120V · Cct E 40A DC", fc="#FFF3CC", tc=C_DT)
    sarrow(ax_c, 145, row_cool + 4.5, 132, col=C_DT)
    ax_c.plot([145, bat_cx], [row_cool + 4.5, row_cool + 4.5],
              color=C_DT, lw=1.8, zorder=3)
    ax_c.annotate("", xy=(bat_cx, row_top - 3), xytext=(bat_cx, row_cool + 4.5),
                  arrowprops=dict(arrowstyle="-|>", color=C_DT, lw=1.0,
                                  connectionstyle="arc3,rad=0"), zorder=2)

    # Emergency cut-off control path (E-stop → contactor at the battery)
    row_es = -17
    C_CTRL = "#6A3DA8"

    def carrow(ax, x1, y, x2, col=C_CTRL, lw=1.5):
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                    linestyle=(0, (4, 2))), zorder=3)

    sbox(ax_c, 5, row_es, 28, 9,
         "EMERGENCY E-STOP", "McMaster 8382K265", fc="#F6D6D2", tc=C_ESTOP)
    carrow(ax_c, 33, row_es + 4.5, 45)
    sbox(ax_c, 45, row_es, 30, 9,
         "PENETRATION BOX", "E-stop button", fc=C_ALUM)
    carrow(ax_c, 75, row_es + 4.5, 100)
    ax_c.text(87.5, row_es + 6.5, "14/2 marine, 2A", fontsize=6, color=C_CTRL,
              ha="center", **FONT)
    sbox(ax_c, 100, row_es, 34, 9,
         "BATTERY CONTACTOR", "ML-RBS · in battery + feed", fc="#F6D6D2", tc=C_ESTOP)
    # contactor is in the main battery (+) feed — solid power link up to the bank
    ax_c.plot([132, bat_cx + 3], [row_es + 4.5, row_es + 4.5],
              color=C_OUT, lw=1.8, zorder=3)
    ax_c.annotate("", xy=(bat_cx + 3, row_top - 3), xytext=(bat_cx + 3, row_es + 4.5),
                  arrowprops=dict(arrowstyle="-|>", color=C_OUT, lw=1.4), zorder=2)
    ax_c.text(bat_cx + 4.5, row_es + 9, "main +", fontsize=5.5, color=C_OUT,
              ha="left", va="center", **FONT)

    # Container wall indicator — the box opens to the interior
    wall_x_sch = 74.5
    ax_c.plot([wall_x_sch, wall_x_sch],
              [row_es - 5, row_top + 10],
              color=C_WALL, lw=4, zorder=1)
    ax_c.text(wall_x_sch, row_es - 7, "CONTAINER WALL\n(penetration box)",
              ha="center", va="top", fontsize=6, color=C_WALL,
              fontweight="bold", **FONT)

    # Zone labels
    ax_c.text(wall_x_sch / 2, row_top + 13.5, "EXTERIOR",
              ha="center", va="bottom", fontsize=8, fontweight="bold",
              color=C_DIM, **FONT)
    ax_c.text((wall_x_sch + 220) / 2, row_top + 13.5, "CONTAINER INTERIOR",
              ha="center", va="bottom", fontsize=8, fontweight="bold",
              color=C_DIM, **FONT)

    # ═════════════════════════════════════════════════════════════════════════
    # Title block
    # ═════════════════════════════════════════════════════════════════════════
    ax_tb = fig.add_axes([0.05, 0.0, 0.9, 0.08])
    ax_tb.set_xlim(0, 1)
    ax_tb.set_ylim(0, 1)
    ax_tb.axis("off")
    title_block(ax_tb, "SHEET 6 OF 9",
                drawing_title="EXTERNAL POWER PANEL — PENETRATION BOX",
                subtitle="SOLAR + SHORE INPUT · COOLER DC OUTPUT · WIRING SCHEMATIC",
                scale_note="AXES IN mm",
                height=0.85)

    fig.savefig(f"{DIAGRAMS_DIR}/electrical-sheet6.png",
                dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet6.png  Done.")


def draw_sheet7():
    """SHEET 7 — Symbol-based system schematic (traditional EE wiring diagram).

    Complements the Sheet-1 block one-line with a standard-symbol schematic of the
    whole 12V DC system: PV → disconnect → MPPT → 60A fuse → contactor's battery stud;
    battery → 200A MRBF → contactor → main disconnect → fuse block → the six load circuits (A–F, each a
    fuse + load symbol) → negative bus → battery. The contactor (K1) latches; either
    E-stop (two push-to-make contacts side by side, 2A fuse) opens it; a shore charger joins on the battery side; the negative
    bus is bonded to chassis earth. Not to scale — a connection schematic.
    """
    from tbs_constants import DIAGRAMS_DIR
    FT = {"fontfamily": "monospace"}
    LN, RED, BLU, GRN = "#1A1A1A", "#C0392B", "#2471A3", "#2E7D32"
    fig, ax = plt.subplots(figsize=(18, 11))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(0, 2060); ax.set_ylim(-60, 1340)
    R = mpatches.Rectangle

    def wire(pts, c=LN, lw=1.7, z=3):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, zorder=z,
                solid_capstyle="round", solid_joinstyle="round")
    def dot(x, y, c=LN):
        ax.add_patch(mpatches.Circle((x, y), 6.5, fc=c, ec=c, zorder=6))
    def txt(x, y, t, fs=7, ha="center", va="center", c=LN, w="normal", lbl_bg=False):
        extra = {"bbox": LBL_BG} if lbl_bg else {}
        ax.text(x, y, t, ha=ha, va=va, fontsize=fs, color=c, zorder=8, fontweight=w, **extra, **FT)
    def box(x, y, w, h, label, sub="", fc="white", fs=7.5):
        ax.add_patch(mpatches.FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                     boxstyle="round,pad=0,rounding_size=7", fc=fc, ec=LN, lw=1.6, zorder=4))
        txt(x, y + (11 if sub else 0), label, fs=fs, w="bold")
        if sub:
            txt(x, y - 13, sub, fs=5.5, c="#444")

    # ── symbols ──────────────────────────────────────────────────────────────
    def fuse(x, y, rating, vert=True, lab_side="right"):
        if vert:
            ax.add_patch(R((x - 13, y - 26), 26, 52, fc="white", ec=LN, lw=1.6, zorder=5))
            ax.plot([x, x], [y - 26, y + 26], color=LN, lw=1.1, zorder=6)
            dx = 20 if lab_side == "right" else -20
            txt(x + dx, y, rating, fs=6.4, ha=("left" if lab_side == "right" else "right"), w="bold", c=RED)
        else:
            ax.add_patch(R((x - 26, y - 13), 52, 26, fc="white", ec=LN, lw=1.6, zorder=5))
            ax.plot([x - 26, x + 26], [y, y], color=LN, lw=1.1, zorder=6)
            txt(x, y + 22, rating, fs=6.4, w="bold", c=RED)
    def disconnect(x, y, label="", vert=True):            # open-able isolator
        if vert:                                          # terminals top/bottom, blade lifts up-left
            dot(x, y - 22); ax.plot([x, x - 18], [y - 22, y + 20], color=LN, lw=2.0, zorder=5); dot(x, y + 22)
            if label:
                txt(x - 28, y, label, fs=6, ha="right")
        else:                                             # terminals left/right, blade lifts up-right (matches the run)
            dot(x - 22, y); ax.plot([x - 22, x + 14], [y, y + 14], color=LN, lw=2.0, zorder=5); dot(x + 22, y)
            if label:
                txt(x, y - 16, label, fs=6, ha="center", va="top")
    def contactor(x, y, vert=True, label="K1"):           # NO power contact of K1 (or a lighting relay)
        if vert:
            dot(x, y - 22); ax.plot([x, x - 18], [y - 22, y + 20], color=LN, lw=2.0, zorder=5); dot(x, y + 22)
            ax.plot([x - 9, x - 9], [y - 4, y + 8], color=LN, lw=0.9, ls=(0, (2, 2)), zorder=5)  # actuation tie
            txt(x - 30, y + 26, label, fs=6.3, ha="right", w="bold")
        else:                                             # horizontal: terminals left/right, blade lifts up-right
            dot(x - 22, y); ax.plot([x - 22, x + 14], [y, y + 14], color=LN, lw=2.0, zorder=5); dot(x + 22, y)
            ax.plot([x - 4, x + 6], [y + 8, y + 8], color=LN, lw=0.9, ls=(0, (2, 2)), zorder=5)  # actuation tie
            txt(x, y + 26, "K1", fs=6.3, ha="center", w="bold")
    def battery(x, y):
        yy = y + 34
        for w, lw in [(38, 1.2), (18, 3.2), (38, 1.2), (18, 3.2)]:
            ax.plot([x - w / 2, x + w / 2], [yy, yy], color=LN, lw=lw, zorder=5); yy -= 19
        wire([(x, y + 34), (x, y + 60)]); wire([(x, y - 40), (x, y - 62)])
        txt(x + 34, y + 50, "+", fs=11, w="bold"); txt(x + 34, y - 52, "−", fs=11, w="bold")
        txt(x + 14, y - 96, "BATTERY", fs=7, ha="left", w="bold"); txt(x + 14, y - 114, "100Ah LiFePO₄", fs=5.6, ha="left", c="#444")   # right of the − lead
    def estop(x, y):                                      # push-to-make button (horizontal contact)
        dot(x - 22, y); dot(x + 22, y)
        ax.plot([x - 24, x + 24], [y + 14, y + 14], color=LN, lw=2.0, zorder=5)   # bridge, held clear of both dots until pressed
        ax.plot([x, x], [y + 14, y + 30], color=RED, lw=1.7, zorder=5)        # actuator stem
        ax.add_patch(mpatches.FancyBboxPatch((x - 17, y + 30), 34, 11, boxstyle="round,pad=0,rounding_size=5",
                     fc=RED, ec=LN, lw=1.0, zorder=6))
    def motor(x, y, letter="M", fc="white"):
        ax.add_patch(mpatches.Circle((x, y), 27, fc=fc, ec=LN, lw=1.6, zorder=5)); txt(x, y, letter, fs=9.5, w="bold")
    def lamp(x, y):
        ax.add_patch(mpatches.Circle((x, y), 27, fc="#FFF6C8", ec=LN, lw=1.6, zorder=5))
        ax.plot([x - 19, x + 19], [y - 19, y + 19], color=LN, lw=1.2, zorder=6)
        ax.plot([x - 19, x + 19], [y + 19, y - 19], color=LN, lw=1.2, zorder=6)
    def ground(x, y):
        wire([(x, y), (x, y - 20)])
        for i, w in enumerate([30, 19, 9]):
            ax.plot([x - w / 2, x + w / 2], [y - 20 - i * 7, y - 20 - i * 7], color=LN, lw=2.0, zorder=5)

    # ── title ──────────────────────────────────────────────────────────────
    txt(1030, 1305, "SYSTEM SCHEMATIC — 12V DC OFF-GRID (SYMBOL DIAGRAM)", fs=13, w="bold", c=BLU)
    txt(1030, 1275, "TBS-001 · negative-grounded · one battery bank shown · all loads 12V DC (Circuit E via inverter)", fs=7, c="#444")

    # ═══ GENERATION + CHARGE CHAIN (left, vertical) ═══
    GX = 210
    box(GX, 1150, 150, 74, "PV ARRAY", f"{SOLAR_N}×200W · {SOLAR_ARRAY_ISC_TXT}", fc="#DFF0D8")
    wire([(GX, 1113), (GX, 1076)]); disconnect(GX, 1054, "PV\nDISC")
    txt(GX + 26, 1054, "300A", fs=6, ha="left", c=RED)
    wire([(GX, 1032), (GX, 992)]); box(GX, 950, 150, 66, "MPPT", "Victron 100/50", fc="#FCF3CF")

    # ═══ BATTERY + PROTECTION (center) ═══
    BX, BY = 470, 640
    battery(BX, BY)
    # discharge / protection chain along the top of the battery + (horizontal)
    PY = 700
    wire([(BX, PY), (610, PY)]); fuse(636, PY, "200A", vert=False)
    txt(636, PY + 40, "MRBF", fs=5.6, c="#666")
    wire([(662, PY), (746, PY)]); contactor(768, PY, vert=False)
    wire([(790, PY), (878, PY)]); disconnect(900, PY, "MAIN", vert=False)
    wire([(922, PY), (1000, PY)]); dot(1000, PY)
    wire([(1000, PY), (1000, 1150)])                        # rise to the positive bus
    # negative return
    wire([(BX, BY - 62), (BX, 250)]); dot(BX, 250)
    ground(BX + 130, 250); wire([(BX, 250), (BX + 130, 250)]); dot(BX + 130, 250)
    txt(BX + 150, 232, "CHASSIS BOND (4 AWG)\n+ optional 8ft stake", fs=5.6, ha="left", va="top")

    # ═══ BATTERY SIDE OF K1: both charge lines, the contactor's own supply and the E-stops, each on its fuse ═══
    SX, F4_Y, FY = 704, 640, 600                            # K1's battery stud · the 5045's feed bar · its fuses
    dot(SX, PY)
    wire([(GX, 917), (GX, 830), (SX, 830), (SX, 808)]); fuse(SX, 782, "60A"); wire([(SX, 756), (SX, PY)])
    txt(450, 844, "6 AWG", fs=5.6, c="#666")
    SHORE_X, STOP_X, OPEN_X, SUPPLY_X = 620, 740, 900, 980
    wire([(SX, PY), (SX, F4_Y)]); wire([(SHORE_X, F4_Y), (SUPPLY_X, F4_Y)], lw=2.4); dot(SX, F4_Y)
    txt(SUPPLY_X + 8, F4_Y + 16, "BLUE SEA 5045", fs=6.2, ha="right", w="bold")
    txt(SX + 10, 672, "6 AWG, sleeved", fs=5.2, ha="left", c="#666")
    for x_, amps in ((SHORE_X, "20A"), (STOP_X, "2A"), (SUPPLY_X, "10A")):
        wire([(x_, F4_Y), (x_, FY + 26)]); fuse(x_, FY, amps)
    box(230, 470, 190, 66, "SHORE CHARGER", "Victron IP65 12/15", fc="#F5E9C8")
    txt(120, 470, "AC~", fs=8, ha="right", w="bold"); dot(135, 470)
    wire([(SHORE_X, FY - 26), (SHORE_X, 470), (325, 470)])
    KY, STOP_YS = 365, (520, 440)
    wire([(STOP_X, FY - 26), (STOP_X, STOP_YS[1])]); wire([(OPEN_X, STOP_YS[0]), (OPEN_X, KY + 30)]); dot(STOP_X, STOP_YS[0]); dot(OPEN_X, STOP_YS[1])
    SM = (STOP_X + OPEN_X) / 2
    for y_, where in zip(STOP_YS, ("EXTERIOR E-STOP", "INTERIOR E-STOP")):
        wire([(STOP_X, y_), (SM - 22, y_)]); wire([(SM + 22, y_), (OPEN_X, y_)]); estop(SM, y_)
        txt(SM, y_ - 17, where, fs=5.4, w="bold", c=RED)
    wire([(SUPPLY_X, FY - 26), (SUPPLY_X, KY + 30)])
    box((OPEN_X + SUPPLY_X) / 2, KY, 190, 60, "K1 CONTROL", "ML-RBS, latching", fs=7)
    txt(OPEN_X + 8, KY + 42, "orange", fs=5.2, ha="left", c="#666"); txt(SUPPLY_X + 8, KY + 42, "red", fs=5.2, ha="left", c="#666")
    wire([((OPEN_X + SUPPLY_X) / 2, KY - 30), ((OPEN_X + SUPPLY_X) / 2, 250)]); dot((OPEN_X + SUPPLY_X) / 2, 250)
    txt((OPEN_X + SUPPLY_X) / 2 + 8, 300, "black", fs=5.2, ha="left", c="#666")
    txt(490, 412, "E-STOPS: TWO PUSH-TO-MAKE CONTACTS\nSIDE BY SIDE. A press puts 12V on K1's\nopen wire; K1 opens and stays open.\nPush-to-break contacts, brown and\nyellow wires: not used.\nSTILL LIVE AFTER A PRESS: K1's battery\nside and both charge lines.\nRESET: release the button, then push\nK1's knob in.",
        fs=5.6, c=RED, w="bold", ha="left", va="top")

    # ═══ POSITIVE BUS + FUSE BLOCK + 7 LOAD CIRCUITS (right) ═══
    BUS_Y, NEG_Y = 1150, 250
    BUS_X0, BUS_X1 = 1000, 1980
    wire([(BUS_X0, BUS_Y), (BUS_X1, BUS_Y)], lw=2.4)        # positive bus
    wire([(BX + 130, NEG_Y), (BUS_X1, NEG_Y)], lw=2.4)      # negative bus
    txt(BUS_X0 + 6, BUS_Y + 20, "BLUE SEA 5026 FUSE BLOCK  (+ bus)", fs=6.4, ha="left", w="bold")
    txt(BUS_X1, NEG_Y - 20, "NEGATIVE BUS  (− return)", fs=6.4, ha="right")
    circuits = [
        ("A", "10A", "12", "EXHAUST\nFAN", "FAN"),
        ("B", "10A", "12", "INTAKE\nFAN", "FAN"),
        ("C1", "15A", "14", "CORRIDOR\nPUMPS\n(S-03/05 on\ndrain pumps)", "M"),
        ("C2", "10A", "14", "TRAY\nDRAIN\nP-04", "M"),
        ("D", "5A", "12", "SAFELIGHT", "L"),
        ("E", "40A", "8", "EVAP\nCOOLER", "INV"),
        ("F", "15A", "12", "WHITE\nLED", "L"),
    ]
    xs = [1110, 1225, 1340, 1455, 1570, 1685, 1800]
    for (c, fu, awg, name, kind), x in zip(circuits, xs):
        dot(x, BUS_Y)
        wire([(x, BUS_Y), (x, 1090)]); fuse(x, 1064, fu)
        txt(x+15, 1112, c, fs=9, w="bold", c=BLU)
        if kind == "L":                                     # lighting: relay-switched — the pull switch drives the relay coil
            wire([(x, 1038), (x, 892)]); contactor(x, 870, label=f"K{c}"); wire([(x, 848), (x, 640)])
            txt(x + 8, 826, "relay —\npull sw\n→ coil", fs=4.6, ha="left", va="top", c="#666")
        elif kind == "FAN":                                 # its own converter, switched on its on/off terminals, then its output fuse
            wire([(x, 1038), (x, 930)]); wire([(x, 890), (x, 860)]); fuse(x, 834, "10A"); wire([(x, 808), (x, 640)])
            box(x, 910, 84, 40, "DC-DC", f"{FAN_SUPPLY_V}V", fc="#EBF5FB", fs=5.6)
            wire([(x + 6, 930), (x + 6, 962)], lw=0.9); wire([(x + 30, 930), (x + 30, 962)], lw=0.9)      # the on/off terminals' own switch
            dot(x + 6, 962); dot(x + 30, 962); wire([(x + 6, 962), (x + 24, 978)], lw=1.4)
            txt(x + 38, 970, "switch", fs=4.6, ha="left", c="#666")
        else:
            wire([(x, 1038), (x, 640)])
        txt(x + 16, 1006, f"{awg} AWG", fs=5.2, ha="left", c="#666")
        if kind in ("M", "FAN"):
            motor(x, 640); nb = 613
        elif kind == "L":
            lamp(x, 640); nb = 613
        else:                                               # inverter → AC load
            box(x, 700, 96, 50, "INV", "12→120V", fc="#EBF5FB", fs=6); motor(x, 590, "M", fc="#EBF5FB"); nb = 563
            wire([(x, 678), (x, 617)])
        wire([(x, 640 if kind != "INV" else 590), (x, 640 if kind != "INV" else 590)])
        wire([(x, nb), (x, NEG_Y)]); dot(x, NEG_Y)
        txt(x, 740, name, fs=5.4, va="bottom", lbl_bg=True)

    # ── legend of symbols ──
    lx, ly = 70, 150
    ax.add_patch(R((lx - 20, ly - 130), 500, 150, fc="#FBFBFB", ec="#BBB", lw=1.0, zorder=2))
    txt(lx - 10, ly + 2, "SYMBOLS:", fs=6.6, ha="left", w="bold")
    fuse(lx + 20, ly - 34, "", vert=True); txt(lx + 44, ly - 34, "fuse", fs=6, ha="left")
    disconnect(lx + 150, ly - 34); txt(lx + 172, ly - 34, "isolator", fs=6, ha="left")
    contactor(lx + 300, ly - 34); txt(lx + 322, ly - 34, "contactor K1", fs=6, ha="left")
    motor(lx + 30, ly - 96, "M"); txt(lx + 66, ly - 96, "motor (fan/pump)", fs=6, ha="left")
    lamp(lx + 260, ly - 96); txt(lx + 296, ly - 96, "lamp (LED/safelight)", fs=6, ha="left")

    # title block
    ax_tb = fig.add_axes([0.05, -0.02, 0.9, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET 7 OF 9", drawing_title="SYSTEM SCHEMATIC (SYMBOL DIAGRAM)",
                subtitle="Full-system EE schematic · protection · E-stops · 7 load circuits",
                scale_note="Not to scale", height=0.85)
    fig.savefig(f"{DIAGRAMS_DIR}/electrical-sheet7.png", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.12, facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet7.png  Done.")


_BOX_W, _BOX_H = PWR_PANEL_W, PWR_PANEL_H                 # 340 × 240 face
_BOX_CW, _BOX_CH = PWR_PANEL_CUTOUT_W, PWR_PANEL_CUTOUT_H  # 280 × 180 wall cutout
_BOX_FL = (PWR_PANEL_W - PWR_PANEL_CUTOUT_W) // 2          # 30mm flange overlap / side
# face cut layout (single source — MIRRORS draw_sheet6 View A; used by sheets 8 + 9)
_BOX_MI, _BOX_MD = PWR_HOOD_ROD_IN, PWR_HOOD_ROD_HOLE       # 4× M6 hood-rod holes, corner inset / Ø
_MC4_X, _MC4_GAP, _MC4_D = sum(PP_MC4_XS) / 2, PP_MC4_XS[1] - PP_MC4_XS[0], 17
_MC4_Y0, _MC4_Y1, _MC4_Y2 = PP_MC4_ZS                     # the 3 string-pair rows (bottom · mid · top)
_NEMA_X, _NEMA_Y = PP_INLET
_DUP_X, _DUP_Y, _DUP_W, _DUP_H = PP_DUPLEX
_EST_X, _EST_Y, _EST_D = *PP_ESTOP_XY, ESTOP_HOLE_D


def draw_sheet8():
    """External Power Panel — FACE PLATE FABRICATION (monochrome single-part fab sheet).
    Front-face cut layout with a dim_h (X) + dim_v (Y) locating EVERY hole/cutout/bolt from
    the lower-left datum. Box pieces + the wall-securing detail are on Sheet 9."""
    C_HID = "#8A8A8A"
    W, H, CW, CH, FL = _BOX_W, _BOX_H, _BOX_CW, _BOX_CH, _BOX_FL
    MI, MD = _BOX_MI, _BOX_MD
    mc4L, mc4R = PP_MC4_XS

    fig = plt.figure(figsize=(15, 11)); fig.patch.set_facecolor("white")
    ax = fig.add_axes([0.11, 0.15, 0.85, 0.78]); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-244, W + 168); ax.set_ylim(-236, H + 74)

    draw_rect(ax, 0, 0, W, H, fc="white", color=C_OUT, lw=2.0, zorder=3)
    ax.add_patch(mpatches.Rectangle((FL, FL), CW, CH, fc="none", ec=C_HID, lw=1.0, ls=(0, (6, 4)), zorder=3))
    ax.text(W / 2, H - FL - 6, "WALL CUTOUT (HIDDEN)", ha="center", va="top", fontsize=5.5, color=C_HID, style="italic", **FONT)
    for mx, my in [(MI, MI), (W - MI, MI), (MI, H - MI), (W - MI, H - MI)]:
        draw_circle(ax, mx, my, MD / 2, lw=1.0, color=C_OUT, zorder=5)
    for cy in PP_MC4_ZS:
        draw_circle(ax, mc4L, cy, _MC4_D / 2, lw=1.2, color=C_OUT, zorder=5)
        draw_circle(ax, mc4R, cy, _MC4_D / 2, lw=1.2, color=C_OUT, zorder=5)
    draw_circle(ax, _EST_X, _EST_Y, _EST_D / 2, lw=1.4, color=C_OUT, zorder=5)
    draw_circle(ax, _NEMA_X, _NEMA_Y, PP_INLET_HOLE / 2, lw=1.2, color=C_OUT, zorder=5)
    inl_w, inl_h = PP_INLET_SCREWS
    for i_ in (-1, 1):
        draw_circle(ax, _NEMA_X + i_ * AC_BOX_SCREW_PITCH / 2, _NEMA_Y, PP_BLANK_HOLE / 2, lw=1.0, color=C_OUT, zorder=5)
        for j_ in (-1, 1):
            draw_circle(ax, _NEMA_X + i_ * inl_w / 2, _NEMA_Y + j_ * inl_h / 2, OUTLET_SCREW_TAP / 2, lw=1.0, color=C_OUT, zorder=5)
    draw_rect(ax, _DUP_X - _DUP_W / 2, _DUP_Y - _DUP_H / 2, _DUP_W, _DUP_H, fc="white", color=C_OUT, lw=1.2, zorder=5)
    ax.plot(0, 0, marker="s", ms=6, mfc="white", mec=C_OUT, zorder=6)
    ax.text(7, -7, "DATUM (0,0)", ha="left", va="top", fontsize=5.5, color=C_OUT, **FONT)

    # cutout near-edge (datum-side) coords — a rectangle is located by an EDGE, not a centre
    dup_xL, dup_yB = _DUP_X - _DUP_W / 2, _DUP_Y - _DUP_H / 2
    scr_L, scr_R = _DUP_X - OUTLET_SCREW_PITCH / 2, _DUP_X + OUTLET_SCREW_PITCH / 2     # the outlet's #6-32 screws
    (b1x, b1y), (b2x, b2y), bh = *PP_PV_BUS, PV_BUS_MOUNT / 2                          # solar busbar screws
    for bx, by in PP_PV_BUS:
        for s_ in (-1, 1):
            draw_circle(ax, bx, by + s_ * bh, PV_BUS_BOLT_HOLE / 2, lw=1.0, color=C_OUT, zorder=5)
    for xs_ in (scr_L, scr_R):
        draw_circle(ax, xs_, _DUP_Y, PP_BLANK_HOLE / 2, lw=1.0, color=C_OUT, zorder=5)
    # ── baseline dim_h (X) stacked below · circles by centre, cutouts by their LEFT + shared RIGHT edge ──
    x_feat = [(MI, MI), (mc4L, _MC4_Y0), (mc4R, _MC4_Y0), (b2x, b2y - bh), (_EST_X, _EST_Y), (scr_L, _DUP_Y), (dup_xL, dup_yB), (_NEMA_X, _NEMA_Y), (scr_R, _DUP_Y), (W - MI, MI)]
    for k, (xv, _) in enumerate(x_feat):
        draw_dim_h(ax, 0, xv, -30 - k * 18.4, fmt_mm(round(xv, 1)), fs=5.2, above=False, font=FONT)
    draw_dim_h(ax, 0, W, -30 - 10 * 18.4, f"{fmt_mm(W)} OVERALL", fs=6.4, above=False, font=FONT)
    # ── baseline dim_v (Y) stacked left · circles by centre, cutouts by their BOTTOM edge ──
    y_feat = [(MI, MI), (dup_yB, dup_xL), (b1y - bh, b1x), (_DUP_Y, scr_L), (_MC4_Y0, mc4L), (_EST_Y, _EST_X), (b2y - bh, b2x), (_MC4_Y1, mc4L),
              (_MC4_Y2, mc4L), (b1y + bh, b1x), (b2y + bh, b2x), (_NEMA_Y, _NEMA_X), (H - MI, MI)]
    for k, (yv, _) in enumerate(y_feat):
        draw_dim_v(ax, -30 - k * 15.4, 0, yv, fmt_mm(round(yv, 1)), fs=5.2, font=FONT)
    draw_dim_v(ax, -30 - 13 * 15.4, 0, H, f"{fmt_mm(H)} OVERALL", fs=6.4, font=FONT)
    # ── internal cutout dimensions: width (dim_h, below the cutout) + height (dim_v, left of it) ──
    draw_dim_h(ax, _NEMA_X - inl_w / 2, _NEMA_X + inl_w / 2, _NEMA_Y - inl_h / 2 - 12, fmt_mm(inl_w), fs=5.2, above=False, font=FONT)
    draw_dim_v(ax, _NEMA_X - inl_w / 2 - 11, _NEMA_Y - inl_h / 2, _NEMA_Y + inl_h / 2, fmt_mm(inl_h), fs=5.2, font=FONT)
    draw_dim_h(ax, dup_xL, dup_xL + _DUP_W, dup_yB - 11, f"{fmt_mm(_DUP_W)}", fs=5.2, above=False, font=FONT)
    draw_dim_v(ax, dup_xL + 14, dup_yB, dup_yB + _DUP_H, f"{fmt_mm(_DUP_H)}", fs=5.2, font=FONT)
    # wall-cutout size (top)
    draw_dim_h(ax, FL, W - FL, H + 20, f"{fmt_mm(CW)} WALL CUTOUT (⌀ opening) · {fmt_mm(CH)} tall", fs=6, above=True, font=FONT)

    # ── faint dotted projection (witness) lines — trace each baseline dim to its feature ──
    proj = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4)
    for k, (xv, at) in enumerate(x_feat):
        ax.plot([xv, xv], [-30 - k * 18.4, at], **proj)
    for k, (yv, at) in enumerate(y_feat):
        ax.plot([-30 - k * 15.4, at], [yv, yv], **proj)

    # ── size leaders (right) ──
    leader(ax, mc4L - _MC4_D / 2, _MC4_Y2, -10, H + 22, f"6× {fmt_dia(_MC4_D)} MC4 PANEL HOLE ({fmt_mm(_MC4_GAP)} pitch)", fs=6, color=C_DIM, ha="right", arrow_style="-|>", font=FONT)
    leader(ax, _EST_X, _EST_Y + _EST_D / 2, _EST_X, _EST_Y + 34, f"{fmt_dia(_EST_D)} E-STOP\n(22mm mount)", fs=6, color=C_DIM, ha="center", arrow_style="-|>", font=FONT)
    leader(ax, _NEMA_X + PP_INLET_HOLE / 2 - 1, _NEMA_Y + 8, W + 22, _NEMA_Y + 24, f"SHORE INLET: {fmt_dia(PP_INLET_HOLE)} hole,\n4× {fmt_dia(OUTLET_SCREW_TAP)}, tap #6-32", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, _NEMA_X + AC_BOX_SCREW_PITCH / 2 + 2, _NEMA_Y, W + 22, _NEMA_Y - 14, f"2× {fmt_dia(PP_BLANK_HOLE)}, countersunk, {fmt_mm(AC_BOX_SCREW_PITCH)} apart:\nthe box behind the inlet", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, _DUP_X + _DUP_W / 2, _DUP_Y + _DUP_H / 2 - 4, W + 22, _DUP_Y + 44, f"COOLER OUTLET, on its side:\n{fmt_mm(_DUP_W)} × {fmt_mm(_DUP_H)}", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, scr_R + 1.5, _DUP_Y, W + 22, _DUP_Y - 12, f"2× {fmt_dia(PP_BLANK_HOLE)}, {fmt_mm(OUTLET_SCREW_PITCH)} apart: one pair\nof screws holds cover, outlet\nand the box behind", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, b2x + 2, b2y + bh + 2, W * 0.62, H + 38, f"4× {fmt_dia(PV_BUS_BOLT_HOLE)} SOLAR BUSBAR SCREW (M5), {fmt_mm(round(PV_BUS_MOUNT, 1))} apart in each pair", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(ax, W - MI, MI, W + 22, 6, f"4× {fmt_dia(MD)} HOOD ROD HOLE (M{PWR_HOOD_ROD_D}) · {fmt_mm(MI)} inset TYP", fs=6, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    ax.text(W / 2, -230, f"Before cutting, get Leviton's drawing of the outlet's cover (5981-UCL, about {fmt_mm(round(PP_DUPLEX_COVER[0]))} × {fmt_mm(round(PP_DUPLEX_COVER[1]))} × {fmt_mm(round(PP_DUPLEX_COVER_D))}): it must clear the inlet's cover and share the outlet's two screws.",
            ha="center", fontsize=6, color=C_DIM, **FONT)
    ax.text(W / 2, H + 50, "FACE PLATE — FRONT (EXTERIOR) · every hole/cutout/bolt located X + Y from the datum", ha="center", fontsize=8, fontweight="bold", color=C_OUT, **FONT)

    ax_tb = fig.add_axes([0.055, 0.025, 0.91, 0.085]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET 8 OF 9",
                drawing_title="EXTERNAL POWER PANEL — FACE PLATE FABRICATION",
                subtitle="Front-face cut layout · dim_h (X) + dim_v (Y) on every feature from the datum · monochrome",
                scale_note="1:1 · mm · pan, flange + hood pieces on Sheet 9", height=0.85)
    fig.savefig(f"{DIAGRAMS_DIR}/electrical-sheet8.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet8.png  Done.")


def draw_sheet9():
    """External Power Panel — RECESSED PAN & WALL MOUNT (monochrome fab sheet).
    Panel A: the pan, flange and hood as separate pieces, each dimensioned.
    Panel B: a section at a pan side wall showing the pan through the corrugated wall."""
    W, H = _BOX_W, _BOX_H
    FT, T, FL = PWR_PANEL_D, PWR_PANEL_SHROUD_T, PWR_PANEL_FLANGE
    BD, CD, CT = PWR_PANEL_BOX_D, PWR_PANEL_COVER_D, PWR_PANEL_COVER_T
    MI, MD = _BOX_MI, _BOX_MD

    fig = plt.figure(figsize=(16, 8)); fig.patch.set_facecolor("white")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1], wspace=0.12, left=0.05, right=0.965, top=0.9, bottom=0.30)

    # ══ PANEL A — pan, flange + hood pieces (cut list), each dimensioned ══
    ax = fig.add_subplot(gs[0, 0]); ax.set_aspect("equal"); ax.axis("off")
    s_ = 0.42
    ax.set_xlim(-30, 560); ax.set_ylim(-40, 470)

    def piece(x, y, w, h, title, hole=None):
        draw_rect(ax, x, y, w * s_, h * s_, fc="white", color=C_OUT, lw=1.6, zorder=3)
        if hole:
            hx, hy, hw, hh = hole
            draw_rect(ax, x + hx * s_, y + hy * s_, hw * s_, hh * s_, fc="#F4F4F4", color=C_OUT, lw=1.0, zorder=4)
        draw_dim_h(ax, x, x + w * s_, y - 13, fmt_mm(w), fs=5.6, above=False, font=FONT)
        draw_dim_v(ax, x - 13, y, y + h * s_, fmt_mm(h), fs=5.6, font=FONT)
        ax.text(x, y + h * s_ + 10, title, ha="left", fontsize=6.1, fontweight="bold", color=C_OUT, **FONT)

    piece(0, 300, W, H, f"1) FACE PLATE — {W}×{fmt_num(H)}×{fmt_mm(FT)}\n(cutouts: Sheet 8)")
    piece(200, 300, W + 2 * (T + FL), H + 2 * (T + FL), f"2) FLANGE — {fmt_mm(T)}, {fmt_mm(FL)} wide",
          hole=(FL, FL, W + 2 * T, H + 2 * T))
    piece(0, 175, W, BD, f"3) PAN TOP + BOTTOM — {W}×{BD} (×2)")
    piece(200, 175, H + 2 * T, BD, f"4) PAN SIDE — {H + 2 * T}×{BD} (×2)")
    piece(0, 30, W, H, f"5) HOOD BACK — {W}×{fmt_num(H)}×{fmt_mm(CT)}")
    piece(170, 30, W, CD - CT, f"6) HOOD TOP — {fmt_num(W)}×{fmt_num(CD - CT)}")
    piece(345, 30, H - CT, CD - CT, f"7) HOOD SIDE (×2)\n{fmt_num(H - CT)}×{fmt_mm(CD - CT)}")
    hole_at = (345 + PV_HOOD_HOLE_UP * s_, 30 + (PV_HOOD_HOLE_YD - PWR_PANEL_FACE_Y - PWR_PANEL_SHROUD_T) * s_)
    draw_circle(ax, *hole_at, PV_HOOD_HOLE / 2 * s_, lw=0.9, color=C_OUT, zorder=5)
    leader(ax, hole_at[0], hole_at[1] - 2, 336, -20, f"{fmt_dia(PV_HOOD_HOLE)} for PV +, in the pinhole-side one only; rubber grommet", fs=5.4, color=C_DIM, ha="right", font=FONT)
    (cw, ch), x8, y8 = PP_DUPLEX_COVER, 488, 30 + PP_DUPLEX_COVER[1] / 2 * s_
    piece(x8, 30, round(cw), round(ch), f"8) TRAVEL PLATE\n{fmt_mm(PP_BLANK_T)}")
    for s8 in (-1, 1):
        draw_circle(ax, x8 + (cw / 2 + s8 * OUTLET_SCREW_PITCH / 2) * s_, y8, PP_BLANK_HOLE / 2 * s_, lw=0.9, color=C_OUT, zorder=5)
    leader(ax, x8 + (cw / 2 - OUTLET_SCREW_PITCH / 2) * s_, y8 - 1, 482, -20, f"2× {fmt_dia(PP_BLANK_HOLE)}, {fmt_mm(OUTLET_SCREW_PITCH)} apart", fs=5.4, color=C_DIM, ha="right", font=FONT)
    x9, y9, (iw, ih) = 440, 345, PP_INLET_SCREWS
    piece(x9, y9, *map(round, AC_BOX[:2]), f"9) CCT E INLET\nPLATE, {fmt_mm(FT)}")
    cx9, cy9 = x9 + AC_BOX[0] / 2 * s_, y9 + AC_BOX[1] / 2 * s_
    draw_circle(ax, cx9, cy9, PP_INLET_HOLE / 2 * s_, lw=0.9, color=C_OUT, zorder=5)
    for i9 in (-1, 1):
        draw_circle(ax, cx9 + i9 * AC_BOX_SCREW_PITCH / 2 * s_, cy9, PP_BLANK_HOLE / 2 * s_, lw=0.9, color=C_OUT, zorder=5)
        for j9 in (-1, 1):
            draw_circle(ax, cx9 + i9 * iw / 2 * s_, cy9 + j9 * ih / 2 * s_, OUTLET_SCREW_TAP / 2 * s_, lw=0.9, color=C_OUT, zorder=5)
    ax.text(x9 - 14, y9 - 36, f"{fmt_dia(PP_INLET_HOLE)} hole; 4× {fmt_dia(OUTLET_SCREW_TAP)}, tap #6-32,\n{fmt_mm(iw)} × {fmt_mm(ih)}; 2× {fmt_dia(PP_BLANK_HOLE)},\n{fmt_mm(AC_BOX_SCREW_PITCH)} apart; all centered", ha="left", va="top", fontsize=5.4, color=C_DIM, **FONT)
    ax.text(342, 175, f"Pan = face plate + 4 walls ({fmt_mm(T)}, {fmt_mm(BD)} deep) welded\nround its EDGE, out to the wall skin; flange welded\nto the pan mouth. Hood ({fmt_mm(CT)}) hangs on 4× M{PWR_HOOD_ROD_D} rods through\nthe plate ({fmt_mm(MI)} inset); bottom left OPEN.",
            ha="left", va="bottom", fontsize=6.0, color=C_DIM, **FONT)
    ax.text(265, 458, "PANEL A — PAN, FLANGE + HOOD PIECES (CUT LIST)", ha="center", fontsize=8.5, fontweight="bold", color=C_OUT, **FONT)

    # ══ PANEL B — the pan through the corrugated wall (horizontal section at a pan side wall) ══
    # The flange seats on the corrugation CRESTS and is welded there; where its top and bottom runs bridge a valley, a steel
    # closure cut to this profile is welded in at the flange edge. The pan wall passes through the wall cutout to the face
    # plate, just inside the room.
    axb = fig.add_subplot(gs[0, 1]); axb.set_aspect("equal"); axb.axis("off")
    ts, fex = 4.0, 2.0
    CDp = CONTAINER_CORRUGATION_DEPTH
    CR, WB, VL = 72.0, 68.0, 70.0
    YV = 150.0
    axb.set_xlim(-40, 150); axb.set_ylim(-95, YV + 50)
    half, yq, i = [(0.0, 0.0)], 0.0, 0
    while yq < YV:
        length, xend = [(CR, 0.0), (WB, CDp), (VL, CDp), (WB, 0.0)][i % 4]
        yq += length; half.append((xend, min(yq, YV))); i += 1
    axb.add_patch(mpatches.Polygon(half + [(x + ts, y) for (x, y) in half][::-1], closed=True,
                                   fc=C_STEEL, ec=C_OUT, lw=0.9, hatch="xx", zorder=3))
    axb.add_patch(mpatches.Polygon([(0, CR)] + [(x, y) for (x, y) in half if y > CR] + [(0, YV)], closed=True,
                                   fc=C_STEEL, ec=C_OUT, lw=0.8, ls=(0, (3, 2)), alpha=0.45, zorder=2))   # closure template, beyond the section
    axb.add_patch(mpatches.Rectangle((-T * fex, -T * fex), T * fex, FL + T * fex, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=5))   # flange
    axb.add_patch(mpatches.Polygon([(0, FL), (0, FL + 6), (6, FL)], closed=True, fc=C_OUT, ec=C_OUT, zorder=6))                 # fillet weld
    axb.add_patch(mpatches.Rectangle((-T * fex, -T * fex), BD + T * fex, T * fex, fc=C_STEEL, ec=C_OUT, lw=1.0, zorder=5))   # pan wall
    axb.add_patch(mpatches.Rectangle((BD, -90), FT * fex, 90 - T * fex, fc=C_STEEL, ec=C_OUT, lw=1.2, hatch="///", zorder=5))  # face plate
    axb.text(-36, YV + 32, "EXTERIOR", ha="left", fontsize=6.5, color=C_DIM, **FONT)
    axb.text(146, YV + 32, "INTERIOR", ha="right", fontsize=6.5, color=C_DIM, **FONT)
    leader(axb, -T * fex, FL * 0.6, -38, -40, f"{fmt_mm(FL)} FLANGE\non the crests,\nfillet-welded", fs=5.8, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(axb, CDp * 0.25, (CR + YV) / 2 + 10, 60, FL + 40, f"VALLEY CLOSURE (beyond): {fmt_mm(PWR_PANEL_CLOSURE_T)} plate cut to\nthe valley profile, welded in at the flange's\ntop + bottom edges; Sikaflex-1a at the toes", fs=5.8, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(axb, BD * 0.5, -T * fex / 2, 60, -40, f"PAN WALL {fmt_mm(T)} through the wall cutout\n({fmt_mm(BD)}: skin → face plate)", fs=5.8, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(axb, BD + FT * fex / 2, -70, 75, -82, f"FACE PLATE — {fmt_mm(PWR_PANEL_FACE_Y)} inside the\nwall's interior face", fs=5.8, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    leader(axb, CDp * (YV * 0.75 - CR) / WB + ts / 2, YV * 0.75, 70, YV + 12, f"CORRUGATED WALL — crest 72 · web 68 · valley 70\n(depth {fmt_mm(CDp)}, to scale)", fs=5.5, color=C_DIM, ha="left", arrow_style="-|>", font=FONT)
    axb.text(55, YV + 44, "PANEL B — PAN THROUGH THE WALL (section at a pan side wall)", ha="center", fontsize=7.4, fontweight="bold", color=C_OUT, **FONT)

    # ══ notes ══
    notes = [
        "GENERAL TOLERANCES (unless noted)",
        "Linear ±0.5mm · hole positions ±0.4mm · deburr all cut edges",
        f"Material: mild steel — {fmt_mm(FT)} face plate, {fmt_mm(T)} pan walls + flange, {fmt_mm(CT)} hood · pan welds continuous",
        f"Recess: the face plate sits {fmt_mm(PWR_PANEL_FACE_Y)} inside the room; the deepest device ({fmt_mm(PWR_PANEL_PROUD)}) stops {fmt_mm(PWR_PANEL_SKIN_CLR)} inside the wall skin (ISO envelope)",
        f"Wall: cut a {fmt_num(W + 2 * T)}×{fmt_mm(H + 2 * T)} opening; flange welded to the crests; a {fmt_mm(PWR_PANEL_CLOSURE_T)} steel closure, cut to the measured corrugation profile, welded into every valley the flange's top and bottom runs bridge, at the flange edge; Sikaflex-1a bead along every weld toe — water- AND light-tight, all steel",
        "Finish: matte-black, LIGHT-TIGHT inside and out (pinhole camera — any leak fogs the print); paint the exterior to match",
        "Every device gasketed to the face plate with an opaque light-baffle behind its cavity; the hood closes the back.",
        f"Travel plate (8): on in place of the cooler outlet's cover for transport, on the outlet's own two screws; {fmt_stock(PP_BLANK_FOAM_W)}-wide EPDM foam strips round its edge and across the ends of the outlet's strap, squeezed to about {fmt_mm(PP_BLANK_GAP)}",
    ]
    draw_notes_panel(fig, [0.05, 0.10, 0.915, 0.17], notes, fs=6.7, font=FONT)

    ax_tb = fig.add_axes([0.05, 0.0, 0.915, 0.085]); ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET 9 OF 9",
                drawing_title="EXTERNAL POWER PANEL — RECESSED PAN & WALL MOUNT",
                subtitle="Pan, flange + hood pieces (cut list) · the pan through the corrugated wall · monochrome",
                scale_note="PANEL A 1:2.4 · PANEL B 1:1 corrugation (plate thickness ×2) · mm", height=0.85)
    fig.savefig(f"{DIAGRAMS_DIR}/electrical-sheet9.png", dpi=DIAGRAM_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  → electrical-sheet9.png  Done.")


if __name__ == "__main__":
    print("Generating TBS-001 Electrical & Systems diagrams...")
    draw_sheet1()
    draw_sheet2()
    draw_sheet3()
    draw_sheet4()
    draw_sheet5()
    draw_sheet6()
    draw_sheet7()
    draw_sheet8()
    draw_sheet9()
    print("Done.")
