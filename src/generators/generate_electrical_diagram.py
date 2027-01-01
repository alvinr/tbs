#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""generate_electrical_diagram.py — the two electrical sheets without part geometry.

Sheet 1: System one-line diagram (power flow, components, fuse ratings)
Sheet 7: Full-system symbol schematic (protection, E-stops, load circuits), and the same drawing with larger text for
         the proposal brochure's A4 page (docs/assets/proposal/)

Every other electrical sheet is cut from the part definitions: src/cad/electrical_sheets.py.
"""

import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import os
from tbs_constants import C_PV_POS, SOLAR_ARRAY_ISC_TXT, SOLAR_ARRAY_TXT, SOLAR_N
from tbs_constants import DIAGRAMS_DIR, EVAP_COOLER_W_BUS
from tbs_title_block import title_block
from tbs_drawing import LBL_BG, fmt_mm, fmt_dia, fmt_num
from tbs_constants import PUMP_DRAW_W, SAFELIGHT_W, FAN_DRAW_W, FAN_SUPPLY_V, FAN_FRAME_W, FAN_FRAME_H
from tbs_constants import WHITE_LED_TRAY_X, WHITE_LED_CORR_YD
WL_TRAY_N, WL_CORR_N = len(WHITE_LED_TRAY_X), len(WHITE_LED_CORR_YD)
WL_TRAY_XS = '/'.join(str(x) for x in WHITE_LED_TRAY_X)
from tbs_constants import DIAGRAM_DPI, C_OUT, C_CL, C_DIM, C_ALUM, C_STEEL

# ── Palette ───────────────────────────────────────────────────────────────────
# All shared palette names (C_OUT/C_CL/C_DIM/C_STEEL/C_ALUM/C_GASKT/C_WALL + equipment
# colors C_ELEC/C_BATT/…) come from tbs_constants — single source, no local overrides.
C_SOLAR = "#D4EDDA"       # solar array schematic fill (not an equipment constant)
C_WARN  = "#F8D7DA"
C_GND   = "#2C5F2E"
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
    title_block(ax, "SHEET 1 OF 14",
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


# ─────────────────────────────────────────────────────────────────────────────
# SHEET 3 — Pinhole Wall Interior Elevation
#
# ORIENTATION:
#   Viewer stands inside container looking toward the pinhole wall (Yd=0).
#   Horizontal axis = container X mirrored (0=cargo door RIGHT, 5893=far end LEFT).
#   Vertical axis = Z (0=floor, 2388=ceiling).
#   Equipment mounted on the wall face is drawn at actual X and Z positions.
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────


BROCHURE_MIN_FS = 7        # the brochure prints its sheet near 1:1, so this is the smallest type on the page, in points


def draw_sheet7(brochure=False):
    """SHEET 7 — Symbol-based system schematic (traditional EE wiring diagram).

    Complements the Sheet-1 block one-line with a standard-symbol schematic of the
    whole 12V DC system: PV → disconnect → MPPT → 60A fuse → contactor's battery stud;
    battery → 200A MRBF → contactor → main disconnect → fuse block → the seven load circuits (A–F, C in two; each a
    fuse + load symbol) → negative bus → battery. The contactor (K1) latches; either
    E-stop (two push-to-make contacts side by side, 2A fuse) opens it; a shore charger joins on the battery side; the negative
    bus is bonded to chassis earth. Not to scale — a connection schematic.

    brochure=True draws the same circuit for an A4 page: no type under BROCHURE_MIN_FS, the title and the symbol key
    moved into the empty area beside the solar chain so the drawing fills the sheet, and a shorter E-stop note.
    """
    from tbs_constants import DIAGRAMS_DIR
    FT = {"fontfamily": "monospace"}
    LN, RED, BLU, GRN = "#1A1A1A", "#C0392B", "#2471A3", "#2E7D32"
    if brochure:
        (x0, x1), (y0, y1), pt = (88, 1888), (180, 1200), 0.436          # pt: points of paper per drawing unit, as on Sheet 7
        fig = plt.figure(figsize=((x1 - x0) * pt / 72, (y1 - y0) * pt / 72))
        ax = fig.add_axes([0, 0, 1, 1])
    else:
        (x0, x1), (y0, y1) = (0, 2060), (-60, 1340)
        fig, ax = plt.subplots(figsize=(18, 11))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    R = mpatches.Rectangle

    def wire(pts, c=LN, lw=1.7, z=3):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, zorder=z,
                solid_capstyle="round", solid_joinstyle="round")
    def dot(x, y, c=LN):
        ax.add_patch(mpatches.Circle((x, y), 6.5, fc=c, ec=c, zorder=6))
    def txt(x, y, t, fs=7, ha="center", va="center", c=LN, w="normal", lbl_bg=False):
        extra = {"bbox": LBL_BG} if lbl_bg else {}
        ax.text(x, y, t, ha=ha, va=va, fontsize=max(fs, BROCHURE_MIN_FS) if brochure else fs, color=c, zorder=8, fontweight=w, **extra, **FT)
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
    if brochure:
        txt(650, 1150, "SYSTEM SCHEMATIC\n12V DC OFF-GRID", fs=13, w="bold", c=BLU)
        txt(650, 1082, "negative-grounded · one battery bank shown\nall loads 12V DC (Circuit E via inverter)", fs=7, c="#444")
    else:
        txt(1030, 1305, "SYSTEM SCHEMATIC — 12V DC OFF-GRID (SYMBOL DIAGRAM)", fs=13, w="bold", c=BLU)
        txt(1030, 1275, "TBS-001 · negative-grounded · one battery bank shown · all loads 12V DC (Circuit E via inverter)", fs=7, c="#444")

    # ═══ GENERATION + CHARGE CHAIN (left, vertical) ═══
    GX = 210
    box(GX, 1150, 190 if brochure else 150, 74, "PV ARRAY", f"{SOLAR_N}×200W · {SOLAR_ARRAY_ISC_TXT}", fc="#DFF0D8")
    wire([(GX, 1113), (GX, 1076)]); disconnect(GX, 1054, "PV\nDISC")
    txt(GX + 26, 1054, "300A", fs=6, ha="left", c=RED)
    wire([(GX, 1032), (GX, 983)]); box(GX, 950, 150, 66, "MPPT", "Victron 100/50", fc="#FCF3CF")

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
    if brochure:
        txt(490, 396, "EITHER E-STOP OPENS K1 AND CUTS\nEVERY CIRCUIT. K1 stays open until\nits knob is pushed back in.\nSTILL LIVE: K1's battery side and\nboth charge lines.",
            c=RED, w="bold", ha="left", va="top")
    else:
        txt(490, 412, "E-STOPS: TWO PUSH-TO-MAKE CONTACTS\nSIDE BY SIDE. A press puts 12V on K1's\nopen wire; K1 opens and stays open.\nPush-to-break contacts, brown and\nyellow wires: not used.\nSTILL LIVE AFTER A PRESS: K1's battery\nside and both charge lines.\nRESET: release the button, then push\nK1's knob in.",
            fs=5.6, c=RED, w="bold", ha="left", va="top")

    # ═══ POSITIVE BUS + FUSE BLOCK + 7 LOAD CIRCUITS (right) ═══
    BUS_Y, NEG_Y = 1150, 250
    BUS_X0, BUS_X1 = 1000, 1880 if brochure else 1980
    wire([(BUS_X0, BUS_Y), (BUS_X1, BUS_Y)], lw=2.4)        # positive bus
    wire([(BX + 130, NEG_Y), (BUS_X1, NEG_Y)], lw=2.4)      # negative bus
    txt(BUS_X0 + 6, BUS_Y + 20, "BLUE SEA 5026 FUSE BLOCK  (+ bus)", fs=6.4, ha="left", w="bold")
    txt(BUS_X1, NEG_Y - 20, "NEGATIVE BUS  (− return)", fs=6.4, ha="right")
    circuits = [
        ("A", "10A", "12", "EXHAUST\nFAN", "FAN"),
        ("B", "10A", "12", "INTAKE\nFAN", "FAN"),
        ("C1", "15A", "14", "CORRIDOR\nPUMPS" if brochure else "CORRIDOR\nPUMPS\n(S-03/05 on\ndrain pumps)", "M"),
        ("C2", "10A", "14", "TRAY\nDRAIN\nP-04", "M"),
        ("D", "5A", "12", "SAFELIGHT", "L"),
        ("E", "40A", "8", "EVAP\nCOOLER", "INV"),
        ("F", "15A", "12", "WHITE\nLED", "L"),
    ]
    xs = [1110, 1225, 1340, 1455, 1570, 1685, 1800]
    for (c, fu, awg, name, kind), x in zip(circuits, xs):
        dot(x, BUS_Y)
        wire([(x, BUS_Y), (x, 1090)]); fuse(x, 1064, fu)
        txt(x + 15 + 8 * (len(c) - 1), 1112, c, fs=9, w="bold", c=BLU)
        if kind == "L":                                     # lighting: relay-switched — the pull switch drives the relay coil
            wire([(x, 1038), (x, 892)]); contactor(x, 870, label=f"K{c}"); wire([(x, 848), (x, 640)])
            txt(x + 8, 826, "relay —\npull sw\n→ coil", fs=4.6, ha="left", va="top", c="#666")
        elif kind == "FAN":                                 # its own converter, switched on its on/off terminals, then its output fuse
            wire([(x, 1038), (x, 930)]); wire([(x, 890), (x, 860)]); fuse(x, 834, "10A"); wire([(x, 808), (x, 640)])
            box(x, 910, 84, 50 if brochure else 40, "DC-DC", f"{FAN_SUPPLY_V}V", fc="#EBF5FB", fs=5.6)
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
        txt(x, 700 if brochure and kind != "INV" else 740, name, fs=5.4, va="bottom", lbl_bg=True)

    # ── legend of symbols ──
    lx, ly = (410, 1010) if brochure else (70, 150)
    ax.add_patch(R((lx - 20, ly - 130), 520 if brochure else 500, 150, fc="#FBFBFB", ec="#BBB", lw=1.0, zorder=2))
    txt(lx - 10, ly + 2, "SYMBOLS:", fs=6.6, ha="left", w="bold")
    fuse(lx + 20, ly - 34, "", vert=True); txt(lx + 44, ly - 34, "fuse", fs=6, ha="left")
    disconnect(lx + 150, ly - 34); txt(lx + 172, ly - 34, "isolator", fs=6, ha="left")
    contactor(lx + 300, ly - 34); txt(lx + 322, ly - 34, "contactor K1", fs=6, ha="left")
    motor(lx + 30, ly - 96, "M"); txt(lx + 66, ly - 96, "motor (fan/pump)", fs=6, ha="left")
    lamp(lx + 260, ly - 96); txt(lx + 296, ly - 96, "lamp (LED/safelight)", fs=6, ha="left")

    # title block
    ax_tb = fig.add_axes([0, -0.11, 1, 0.1] if brochure else [0.05, -0.02, 0.9, 0.06])
    ax_tb.set_xlim(0, 1); ax_tb.set_ylim(0, 1); ax_tb.axis("off")
    title_block(ax_tb, "SHEET 7 OF 14", drawing_title="SYSTEM SCHEMATIC (SYMBOL DIAGRAM)",
                subtitle="Full-system EE schematic · protection · E-stops · 7 load circuits",
                scale_note="Not to scale", height=0.85)
    name = "proposal/proposal-electrical-schematic.png" if brochure else "electrical-sheet7.png"
    os.makedirs(os.path.dirname(f"{DIAGRAMS_DIR}/{name}"), exist_ok=True)
    fig.savefig(f"{DIAGRAMS_DIR}/{name}", dpi=DIAGRAM_DPI, bbox_inches="tight",
                pad_inches=0.12, facecolor="white")
    plt.close(fig)
    print(f"  → {name}  Done.")


if __name__ == "__main__":
    print("Generating TBS-001 Electrical & Systems diagrams...")
    draw_sheet1()
    draw_sheet7()
    draw_sheet7(brochure=True)
    print("Done.")
