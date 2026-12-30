# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_sheets_c.py — the layout drawings of the whole container: electrical Sheet 2 (floor plan and wiring), Sheet 3 (pinhole wall
from inside) and the pinhole-wall elevation with its walkway-access plan."""
import functools
import math
import re

import electrical_kit_def as KIT
import electrical_parts as EP
import electrical_wall as Q
import electrical_wires_def as WIRES
import electrical_at as em
import corridor_at as cp
import film_def as F
import ibc_def as I
import kernel as K
import panel_def as LT
import part as P
import sheet as S
import skid_at as pw
import spray_tray_def as TRAY
import tbs_constants as t
import tote_def as TOTE
import vent_sheets as VS
import vent_def as V
import walkway_def as WK
import water_parts as WP
import waterpanel_def as W
import waterpanel_sheets as WS
from electrical_sheets_b import Sheet
from matplotlib.patches import Rectangle
from tbs_constants import C_BATT, C_DIM, C_ELEC, C_EVAP, C_OUT, C_PINHOLE_EQ
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

GREY, BLUE, BROWN, RED = "#5A6066", "#1A5A8A", "#7A4A22", "#B02A1E"
LED, SAFE, PURPLE, GREEN, TEAL = "#707000", "#9A6A00", "#5A48B0", "#1F7A1F", "#127A66"
FANS = f"{t.FAN_DRAW_W:g}W"
SPAN = lambda a, b: f"X{fmt_num(a)}–{fmt_mm(b)}"                                           # noqa: E731
SWITCH_X = [x + t.MSW_BOX_H / 2 - 6 for x in t.PULL_SW_X]
OVERHEAD = r"line:(Container near top|White LED|Safelight)"
COOLER_X = K.bounds(next(p for p in KIT.cooler() if p.name.startswith("Evap Cooler")).solid)[0][0]
STACK_TOP = t.BA_STACK_Z2 + t.BA_H_HI - t.BA_H_LO


OUT = re.compile(r"strap-|ty-|[BT]L-rl-(removable|lip-\w+-0)")                              # the totes' straps, the transport stay, and the lift-out rails over fan B's cord


def in_plan(p):
    """The floor plan leaves out what the 3D model shows only as a hole or a ghost."""
    return p.alpha > 0.3


@functools.lru_cache(1)
def container():
    parts, J = Q.gear()
    own = lambda made: [p for p in made if p.make != "context" and not OUT.match(p.key)]                              # noqa: E731
    systems = {"deck": WK.build()[0], "tray": TRAY.build()[0], "film": F.build()[0], "panel": LT.build()[0], "ibc": I.build(with_arms=False)[0], "corr": W.corridor()[0]}
    more = [Q.group("shell", Q.shell("far", "end", "ply"))[0], *(Q.group(tag, own(made))[0] for tag, made in systems.items()), Q.group("ibc", TOTE.totes())[0],
            Q.group("corr", WP.lines("Corridor equipment"))[0], Q.group("cooler", V.flex_duct() + WIRES.cooler_cord())[0], Q.group("solar", EP.fitted("Solar Array"))[0]]
    for p in more[-1]:
        p.alpha = 1.0
    fans = [Q.group(f"fan-{w}", *Q.V.assembly(w, on_wall=False)) for w in "ab"]
    return [*parts, *(p for g in more for p in g), *(p for g in fans for p in g[0])], [*J, *(j for g in fans for j in g[1])]


def cone(v, up, lo, hi, color="#E0B040"):
    """The light from the pinhole to the ends of the film plane, in plan."""
    v.poly([up, (lo, t.FP_Y), (hi, t.FP_Y)], fc=color, ec="none", alpha=0.16, zorder=3)
    for x in (lo, hi):
        v.line([up[0], x], [up[1], t.FP_Y], color="#A07A10", lw=0.7, ls=(0, (6, 2, 1, 2)), zorder=7)


def key(s, x, y, rows, cols, pitch, fs=6.2):
    """Component key: a colored tag, the name, and what it is; `cols`: (rows per column, column pitch)."""
    s.text(x, y + 4, "COMPONENT KEY", fs=7.6, bold=True, va="bottom")
    n, across = cols
    for i, (tag, fc, name, what) in enumerate(rows):
        px, py = x + i // n * across, y - (i % n) * pitch
        s.ax.add_patch(Rectangle((px, py - 5.6), 11, 6.6, fc=fc, ec=C_OUT, lw=0.8, zorder=12))
        s.text(px + 5.5, py - 2.3, tag, fs=5.4 if len(tag) > 3 else 6.2, bold=True, ha="center", va="center", bbox=S.td.LBL_BG if tag else None)
        s.text(px + 13, py + 0.7, name, fs=fs + 0.2, bold=True)
        s.text(px + 13, py - 2.3, what, fs=fs - 0.4, color=C_DIM, linespacing=1.12)


def sheet2():
    parts, J = container()
    s = Sheet(2, "CONTAINER FLOOR PLAN & WIRING LAYOUT", "PLAN 1:14", [p for p in parts if in_plan(p)], J)
    k, x, y, x0, y0 = 1 / 14, 44, 66, -930, -2060
    v = s.view(x, y, 490, 4500 * k, k, x0, y0, None, look="top")
    s.title(x + 245, y + 4500 * k + 22, "CONTAINER FLOOR PLAN & WIRING LAYOUT")
    s.text(x + 245, y + 4500 * k + 18.5, "from above, roof off; the camera as it stands when exposing, film plane racked fully back; pinhole on the bottom long wall, optical axis across the width",
           fs=6.4, color=C_DIM, ha="center")
    under = ("shell:ply", "deck:", "tray:")
    v.see(only=[p.key for p in parts if p.key.startswith(under)], fasteners=False, faint=True, mono=True, zorder=1)
    v.see(skip=[p.key for p in parts if re.match(OVERHEAD, p.key) or p.key.startswith((*under, "water:Spray-bar supply hose"))], fasteners=False)
    v.see(only=[p.key for p in parts if re.match(r"line:(White LED|Safelight)", p.key)], fasteners=False, zorder=5)
    v.see(only=[p.key for p in parts if p.key.startswith("solar:")], fasteners=False)
    for p in parts:
        if re.match(r"line:(White LED|Safelight)", p.key):
            lo, hi = K.bounds(p.solid)
            v.rect(lo[0], lo[1], hi[0] - lo[0], hi[1] - lo[1], fc="#FFFFE8" if "White" in p.key else "#FFC400", ec=C_OUT, lw=0.7, zorder=6)
    for n in ("near", "far", "end"):
        v.hidden(f"shell:{n}", color=C_OUT, lw=0.8, ls="-", zorder=7)
    cone(v, (t.PH_X, t.PH_INBOARD), t.FP_X_L, t.FP_X_R)
    v.circle(t.PH_X, 0, 26, fill=True, fc="black", zorder=20)
    a = math.radians(t.SWING_LOCK_DEG)
    dx, dy = t.DRUM_CX - t.PIVOT_X, t.FAN_A_YD - t.PIVOT_YD
    sx, sy = t.PIVOT_X + dx * math.cos(a) - dy * math.sin(a), t.PIVOT_YD + dx * math.sin(a) + dy * math.cos(a)
    v.circle(sx, sy, t.DRUM_D / 2, color="#777777", lw=0.9, ls=(0, (5, 3)), zorder=8)
    ends = [(-t.PIVOT_X, -t.PIVOT_YD + 60), (-t.PIVOT_X, 40)]
    ends = [(t.PIVOT_X + p * math.cos(a) - q * math.sin(a), t.PIVOT_YD + p * math.sin(a) + q * math.cos(a)) for p, q in ends]
    v.line([p[0] for p in ends], [p[1] for p in ends], color="#777777", lw=0.9, ls=(0, (5, 3)), zorder=8)
    v.text(sx, sy, f"panel + drum swung in\nfor transport ({t.SWING_LOCK_DEG}°)", fs=6, color=C_DIM, bg=True)

    v.text(t.DRUM_CX, t.FAN_A_YD, f"LIGHT TRAP\nDRUM\n{fmt_dia(t.DRUM_D)}, vertical\naxis X{fmt_num(t.DRUM_CX)},\nYd{fmt_num(t.FAN_A_YD - t.DRUM_D / 2)}–{fmt_mm(t.FAN_A_YD + t.DRUM_D / 2)}", bold=True, bg=True, fs=6.4)
    for yd, q in ((1819, f"IBC-2 BLUE over\nIBC-4 WASTE\nYd{fmt_num(t.CORRIDOR_YD_NEAR + t.CORRIDOR_W)}–{fmt_mm(t.CORRIDOR_YD_NEAR + t.CORRIDOR_W + t.IBC_D)}"), (560, f"IBC-1 BLUE over\nIBC-3 BROWN\nYd{fmt_num(t.CORRIDOR_YD_NEAR - t.IBC_D)}–{fmt_mm(t.CORRIDOR_YD_NEAR)}")):
        v.text(5290, yd, q, fs=7.4, bold=True, bg=True)
    v.text(2500, 1640, "OPTICAL CONE — keep clear", fs=8, color="#80600A", bg=True, bold=True)
    for e in (0, 1):
        v.line([(t.FP_X_L, t.FP_X_R)[e]] * 2, [0, t.C_WID], color=C_DIM, lw=0.7, ls=(0, (8, 4)), zorder=9)
    top = y + (t.C_WID + 60 - y0) * k
    for q, xx, c in ((f"LEFT END ZONE\nX0–{fmt_mm(t.FP_X_L)}", 130, "#7B4A00"), ("OPTICAL ZONE (film plane only)", t.PH_X, "#0A5A0A"), (f"RIGHT END ZONE\n{SPAN(t.FP_X_R, t.C_LEN)}", 5270, "#0A3A8A")):
        s.text(v.x + (xx - x0) * k, top + 2, q, fs=6.8, bold=True, color=c, ha="center", va="bottom")

    px, py = lambda q: x + (q - x0) * k, lambda q: y + (q - y0) * k                     # noqa: E731
    v.lead(1500, t.FP_Y - 40, px(1240), py(1960), f"FILM PLANE {SPAN(t.FP_X_L, t.FP_X_R)}\n({fmt_mm(t.FP_X_R - t.FP_X_L)} between the rails)", bbox=S.td.LBL_BG, color="#1A4A8A")
    v.lead(5940, t.FAN_A_YD, px(4760), py(1500), f"EXHAUST FAN (A)\nOD172SAP, {FANS}", bbox=S.td.LBL_BG)
    v.lead(-20, t.FAN_B_YD, x + 2, py(60), f"INTAKE FAN (B)\nOD172SAP, {FANS},\nin the hinged panel", bbox=S.td.LBL_BG)
    v.lead(em._FANB_BOX_X, 40, x + 2, py(-330), "Fan B wall box + coiled cord\nto the fan (Cct B)", color=em.CCT["B"][0])
    v.lead(1100, -300, px(-100), py(-620), f"EVAP COOLER (E): 120V AC, {t.EVAP_COOLER_W_AC}W via the\ninverter, outside, on the duct at X{fmt_num(t.EVAP_DUCT_X)}", color=TEAL)
    v.lead(1480, -28, px(1900), py(-230), "EXTERNAL POWER PANEL: 3× MC4,\nshore inlet, cooler outlet, E-stop;\na pan through the wall", color="#806030")
    v.lead(1690, -330, px(1900), py(-560), "PV cable 10 AWG, MC4 ends,\nto the external power panel", color=t.C_PV_POS)
    v.lead(SWITCH_X[0], 115, px(640), py(520), "PULL-CORD SWITCHES\nD = safelight, F = white", color="#50508A", bbox=S.td.LBL_BG)
    v.lead(2160, 90, px(1600), py(960), "ELECTRICAL PANEL (EP):\nMPPT + fuse block", color="#806000", bbox=S.td.LBL_BG)
    v.lead(1880, 190, px(1180), py(740), "BATTERY BANK (BAT): 1×100Ah\nLiFePO4 + 2nd-pack slot", color=PURPLE, bbox=S.td.LBL_BG)
    v.lead(t.PH_X, 0, px(2640), py(-330), f"PINHOLE Ø{t.PH_D}, X={fmt_mm(t.PH_X)}, f/{round(t.PH_F / t.PH_D)}", color="#A04000")
    v.lead(t.WHITE_LED_TRAY_X[0] + 20, 1330, px(740), py(1330), f"LED STRIPS (F): {len(t.WHITE_LED_TRAY_X) + len(t.WHITE_LED_CORR_YD)}× COB\n4000K white, {len(t.WHITE_LED_TRAY_X)} over the tray +\n{len(t.WHITE_LED_CORR_YD)} along the corridor",
           color=LED, bbox=S.td.LBL_BG)
    v.lead(2270, 1250, px(1500), py(1130), "SAFELIGHT (D): 3× red LED\nstrips, across the ceiling", color=SAFE, bbox=S.td.LBL_BG)
    v.lead(3338, 130, px(3180), py(640), "P-04 tray drain\n(Cct C2), filter skid", color="#B01060", bbox=S.td.LBL_BG)
    v.lead(5000, 1181, px(3490), py(1000), "WATER PUMPS (C1), 12V DC:\nP-01, 02, 03, 05 in the corridor", color="#A84A10", bbox=S.td.LBL_BG)
    v.lead(3700, 42, px(3560), py(-330), f"40×25mm PVC cable trunk under the roof, on the near top side rail\n(Yd{t.CEIL_TRUNK_YD0}–{fmt_mm(t.CEIL_TRUNK_YD1)}), outside the optical cone", color=GREY)
    s.text(px(-930), py(1850), "CARGO DOOR END (X=0)", fs=6.8, bold=True)
    s.text(px(5960), py(-60), "FAR END\n" + f"(X={fmt_mm(t.C_LEN)})", fs=6.8, bold=True, ha="right")
    v.text(1180, -1500, "SOLAR PANELS\n(3×200W)\nOUTSIDE,\nSOUTH-FACING", bold=True, fs=8, bg=True)
    v.dh(0, t.C_LEN, top + 10.5, f"{fmt_mm(t.C_LEN)} (container interior length)", ref=t.C_WID)
    v.dv(x + 499, 0, t.C_WID, f"{fmt_mm(t.C_WID)} (interior width = optical depth)", ref=t.C_LEN)
    for q, xx, yd in (("A", 5760, 1181), ("B", 200, 416), ("D", 520, 1000), ("D", 2270, 760), ("D", 4170, 1700), ("F", 620, 1560),
                      ("F", 2370, 1900), ("F", 5290, 1330), ("F", 5290, 1010)):
        v.tag(xx, yd, q, fs=7)
    rows = [("EP", C_ELEC, "ELECTRICAL PANEL (EP)", f"MPPT + fuse block | pinhole-wall face,\nX={fmt_mm(t.EP_X)}"),
            ("BAT", C_BATT, "BATTERY BANK (BAT)", f"1×100Ah LiFePO4 12V (std; busbar wired for a\n2nd pack) | pinhole-wall face, X={fmt_mm(t.BA_X)}"),
            ("A", "#D8E2EA", "EXHAUST FAN — Cct A", f"Orion OD172SAP axial | 10A / 12 AWG / {FANS} |\nsealed end wall, above X1 | Yd={fmt_mm(t.FAN_A_YD)}"),
            ("B", "#D8E2EA", "INTAKE FAN — Cct B", f"Orion OD172SAP axial | 10A / 12 AWG / {FANS} |\ncargo-door panel (X=0), low | Yd={fmt_mm(t.FAN_B_YD)}"),
            ("C1/C2", "#F0A070", "PUMPS — Cct C1 + C2", "P-01/02/03/05 corridor (C1, 15A/14 AWG) + P-04\ntray drain (C2, 10A/14 AWG) | 2-pole master switch"),
            ("D", "#FFD700", "SAFELIGHT — Cct D", f"3× red LED strips | 5A / 12 AWG / {t.SAFELIGHT_W}W |\nacross the ceiling at X≈500, 2250, 4150mm"),
            ("E", C_EVAP, "EVAP COOLER — Cct E", f"120V AC {t.EVAP_COOLER_W_AC}W via inverter ({t.EVAP_COOLER_W_BUS}W on 12V bus) |\n40A / 8 AWG DC + GFCI | duct at X={fmt_mm(t.EVAP_DUCT_X)}"),
            ("F", "#FFFFE8", "WHITE LED STRIPS — Cct F", f"4× COB | 15A / 12 AWG / {t.WHITE_LIGHT_W}W | pull-cord\nswitch, non-operational only"),
            ("D/F", "#E0E0FF", "PULL-CORD SWITCHES", f"Pull-chain switches (relay coils) | D = safelight,\nF = white light | left of the EP, X≈{fmt_mm(round(sum(SWITCH_X) / 2))}"),
            ("EXT\nPWR", "#C8D8E8", "EXTERNAL POWER PANEL", "3× MC4 PV + shore inlet + NEMA 5-15R + E-stop |\nfabricated penetration box | pinhole wall")]
    key(s, px(2560), py(-620), rows, (5, 120), 16, fs=6.8)
    s.notes(["DRAWING NOTES",
             f"1. Pinhole at X={fmt_mm(t.PH_X)} on the bottom long wall, centered on the image. Film plane {SPAN(t.FP_X_L, t.FP_X_R)} ({fmt_mm(t.FP_X_R - t.FP_X_L)} wide) at Yd={fmt_mm(t.FP_Y)} (racked back). f/{round(t.PH_F / t.PH_D)}.",
             f"2. Shadow-free end zones: left X0–{fmt_mm(t.FP_X_L)} (light trap), right {SPAN(t.FP_X_R, t.C_LEN)} (IBCs only). Evap cooler external via {fmt_dia(t.EVAP_DUCT_D)} duct at X={fmt_mm(t.EVAP_DUCT_X)}. Amber cone: keep entirely clear.",
             "3. Cable trunk (40×25mm PVC) on the near top side rail's inner face, outside the optical cone. Drops (10mm corrugated loom) to each device."],
            ["DRAWING NOTES, CONTINUED",
             f"4. Light trap (housed revolving door, {fmt_dia(t.DRUM_D)}, vertical axis) at the left end, integral to the cargo-door hinged panel; it stands outside the door plane until the panel swings in. See the Hinged Panel drawings.",
             "5. Circuit F (white LED strips) and Circuit D (safelight) are independently switched via pull-cord ceiling switches on the pinhole wall. White light must be off during operation."])
    return s


def on_wall():
    """The pinhole wall's own gear: nothing that stands further than the filters' reach into the room."""
    parts, J = Q.gear()
    keep = [p for p in parts if K.bounds(p.solid)[0][1] < 330 and p.alpha > 0.3 and not p.key.startswith("evap:") or p.key.startswith(("ep:box", "line:Battery 2"))]
    return keep, J


def facing(s, x, y, k, z1=2400):
    """The wall seen from inside: X runs right to left. → (view, paper x of X, paper y of Z)."""
    x0 = t.C_LEN + 14
    v = s.view(x, y, (x0 + 14) * k, (z1 + 8) * k, k, x0, -8, None, look="near")
    v.line([0, t.C_LEN], [0, 0], lw=1.6, zorder=9)
    for a in (0, t.C_LEN):
        v.line([a, a], [0, t.C_HGT], lw=1.6, zorder=9)
    v.line([0, t.C_LEN], [t.C_HGT, t.C_HGT], lw=1.6, zorder=9)
    for a, b, h, c in ((t.WALKWAY_LEFT_X + t.WALKWAY_W, t.PROC_TRAY_X_R, t.WALKWAY_H, "#606060"), (t.PROC_TRAY_X_L, t.PROC_TRAY_X_R, t.PROC_TRAY_RIM, "#3A6A8A")):
        v.line([a, a, b, b], [0, h, h, 0], color=c, lw=0.8, ls=(0, (5, 3)), zorder=9)
    return v, lambda q: x + (x0 - q) * k, lambda q: y + (q + 8) * k


CALM = ("water:", "skid:", "shelf:", "cooler:", "disc:", "shell:")


def stud(v, y, z, length, zo):
    """An M5 weld stud out of the wall at height z, with its thread."""
    r, pitch = t.CD_STUD_M5_D / 2, P.PITCH[5]
    v.rect(y, z - r, length, 2 * r, fc="#D7DADF", ec=C_OUT, lw=0.8, zorder=zo)
    S.on_rod(v, lambda u, w: (y + u, z + w), (r, r - 0.6134 * pitch), pitch, 0, length, zo)


def corner(s, x, y, k):
    """DETAIL A: the section through the ceiling corner at the EP riser."""
    a0, z0 = -62, t.EP_RISER_Z1 - 46
    v = s.view(x, y, 310 * k, 158 * k, k, a0, z0, None, look="left")
    s.text(x, y + 158 * k + 5, f"DETAIL A — CEILING CORNER, SECTION AT THE EP RISER (X{fmt_num(t.EP_RISER_X)}) (1:2)", fs=7, bold=True)
    v.see(only=("line:Pull Switch",), past=t.EP_RISER_X, depth=900, fasteners=False, faint=True)
    v.rect(t.TOP_RAIL_NEAR_YD0, t.TOP_RAIL_Z0, t.CONTAINER_TOP_RAIL, t.CONTAINER_TOP_RAIL, fc="#C8C8CE", ec=C_OUT, lw=0.9, hatch="////", zorder=5)
    w = t.CONTAINER_TOP_RAIL_T
    v.rect(t.TOP_RAIL_NEAR_YD0 + w, t.TOP_RAIL_Z0 + w, t.CONTAINER_TOP_RAIL - 2 * w, t.CONTAINER_TOP_RAIL - 2 * w, fc="white", ec=C_OUT, lw=0.7, zorder=6)
    v.rect(t.TOP_RAIL_NEAR_YD0, t.C_HGT, 400, t.CONTAINER_ROOF_SHEET_T, fc="#C8C8CE", ec=C_OUT, lw=0.8, zorder=5)
    v.rect(-t.CONTAINER_CORRUGATION_DEPTH, z0 - 10, t.CONTAINER_WALL_SHEET_T, t.TOP_RAIL_Z0 - z0 + 10, fc="#C8C8CE", ec=C_OUT, lw=0.8, zorder=5)
    v.line([0] * 2, [z0, t.TOP_RAIL_Z0], color=C_DIM, lw=0.6, ls=(0, (3, 2)))
    for a, b, c, d in ((t.CEIL_TRUNK_YD0, t.CEIL_TRUNK_Z0, t.CEIL_TRUNK_YD1, t.CEIL_TRUNK_Z1), (0, z0 - 10, t.EP_RISER_D, t.EP_RISER_Z1)):
        v.rect(a, b, c - a, d - b, fc="#E4E8EC", ec=C_OUT, lw=0.9, zorder=5)
    fix, back, sleeve = em.riser_fix_zs()[-1], -t.WALL_SLEEVE_L, t.RISER_SLEEVE_OD / 2
    for side in (-1, 1):
        a, b = sorted((side * sleeve, side * t.RISER_SLEEVE_ID / 2))
        v.rect(back, fix + a, t.WALL_SLEEVE_L, b - a, fc="#F4F2E8", ec=C_OUT, lw=0.7, hatch="////", zorder=6)
    stud(v, back, fix, t.CD_STUD_M5_LONG_L, 7)
    v.rect(0, z0 - 10, 1.5, t.EP_RISER_Z1 - z0 + 10, fc="#E4E8EC", ec=C_OUT, lw=0.6, zorder=6)
    v.rect(1.5, fix - t.CD_NUT_M5_FLANGE_D / 2, t.CD_NUT_M5_H, t.CD_NUT_M5_FLANGE_D, fc="#B8BCC4", ec=C_OUT, lw=0.7, zorder=8)
    head = t.CEIL_TRUNK_YD0 + 1.5
    S.symbol(v, P.Joint("Trunk screw", "90822A580", "ibcf-bc-screws", (0, head, t.CEIL_TRUNK_SCREW_Z), (0, -1, 0), [], 1.5), (head, t.CEIL_TRUNK_SCREW_Z), (-1, 0), z=6)
    for c in ("C1", "F", "B", "D", "A"):
        q = em.riser_top(c, z0)
        v.line([p[1] for p in q], [p[2] for p in q], color=em.CCT[c][0], lw=1.6, zorder=8)
    for c, yd in em.CCT_TRUNK_YD.items():
        v.circle(yd, em.CCT_TRUNK_Z[c], em.PUMP_FEED_R if c == "C1" else em.CCT_WIRE_R, fill=True, fc=em.CCT[c][0], ec=C_OUT, lw=0.4, zorder=9)
    front = t.PWP_FILTER_YD - t.BB_OD / 2
    v.line([front, front, 400], [z0, t.PWP_FILTER_TOP_Z, t.PWP_FILTER_TOP_Z], color=C_DIM, lw=0.8, ls=(0, (4, 2)))
    v.dv(x + (-46 - a0) * k, t.TOP_RAIL_Z0, t.C_HGT, fmt_mm(t.CONTAINER_TOP_RAIL))
    v.dv(x + (63 - a0) * k, t.CEIL_TRUNK_Z0, t.CEIL_TRUNK_Z1, fmt_mm(t.CEIL_TRUNK_Z1 - t.CEIL_TRUNK_Z0), right=True)
    v.dh(t.CEIL_TRUNK_YD0, t.CEIL_TRUNK_YD1, y + 158 * k - 4, fmt_mm(t.CEIL_TRUNK_YD1 - t.CEIL_TRUNK_YD0), ref=t.CEIL_TRUNK_Z1)
    v.dv(x + (190 - a0) * k, t.PWP_FILTER_TOP_Z, t.TOP_RAIL_Z0, "", ref=(front, 30))
    v.text(206, t.TOP_RAIL_Z0 - 4, fmt_mm(t.PWP_FILTER_RAIL_CLR), fs=6)
    WS.column(v, x + 310 * k + 4, [
        (t.TOP_RAIL_NEAR_YD0 + w + 40, t.C_HGT - 2, f"NEAR TOP SIDE RAIL {fmt_num(t.CONTAINER_TOP_RAIL)}×{fmt_num(t.CONTAINER_TOP_RAIL)}×{fmt_mm(w)} RHS\n(assumed: measure)", C_OUT),
        (130, t.C_HGT - 25, f"PULL-SWITCH BOX (X{t.PULL_SW_X[0]}–{fmt_mm(t.PULL_SW_X[1] + t.MSW_BOX_H)}, beyond)\non 2 CD-welded M4 studs on a roof flat, washer +\nnut under each ear", C_OUT),
        (t.CEIL_TRUNK_YD1, t.CEIL_TRUNK_Z0 + 5, f"40×25 PVC TRUNK, base on the rail face: #12 410 SS\ndrilling screw through the base into the rail, about\n{fmt_mm(t.CEIL_TRUNK_SCREW_SP)} apart; no saddle straps", C_OUT),
        (front, t.PWP_FILTER_TOP_Z - 30, f"FILTER HEADS (X3300–3976mm): top Z{fmt_mm(t.PWP_FILTER_TOP_Z)},\n{fmt_mm(t.PWP_FILTER_RAIL_CLR)} under the rail", C_OUT),
        (back + 8, fix - sleeve + 1.5, f"M5 × {fmt_mm(t.CD_STUD_M5_LONG_L)} CD weld stud on the bottom of the hollow,\n{fmt_mm(round(t.WALL_SLEEVE_L))} acetal sleeve under the riser's base (cut to the\nmeasured hollow), M5 flange nut inside", C_OUT),
        (t.EP_RISER_D, t.EP_RISER_Z1 - 12, f"WALL RISER stops {fmt_mm(t.TOP_RAIL_Z0 - t.EP_RISER_Z1)} under the rail; each circuit\nsteps forward under the rail at its own Z into the trunk", C_OUT)], fs=6)


def clip(s, x, y, k):
    """DETAIL B: a cable clip on a stud welded to the wall's inner flat."""
    r, wall = em.CCT_WIRE_R, t.CONTAINER_WALL_SHEET_T
    loop, at = r + 3, 2 * r + 3 + t.CD_NUT_M5_FLANGE_D / 2
    v = s.view(x, y, 34 * k, 48 * k, k, -8, -14, None, look="left")
    s.text(x, y + 48 * k + 8, "DETAIL B — CABLE P-CLIP ON A\nCD-WELDED STUD (2:1)", fs=7, bold=True, linespacing=1.1)
    v.rect(-wall, -14, wall, 60, fc="#C8C8CE", ec=C_OUT, lw=0.8, hatch="////")
    stud(v, 0, at, t.CD_STUD_M5_L, 4)
    v.rect(0, 0, 1, at + t.CD_NUT_M5_FLANGE_D / 2, fc="#55575E", ec=C_OUT, lw=0.5, zorder=5)
    v.rect(1, at - t.CD_NUT_M5_FLANGE_D / 2, 1.2, t.CD_NUT_M5_FLANGE_D, fc="#B8BCC4", ec=C_OUT, lw=0.7, zorder=6)
    v.rect(2.2, at - 4, t.CD_NUT_M5_H - 1.2, 8, fc="#B8BCC4", ec=C_OUT, lw=0.7, zorder=6)
    v.circle(em.CCT_WALL_YD, 0, loop, fill=True, fc="#3A3A3A", ec=C_OUT, lw=0.6, zorder=5)
    v.circle(em.CCT_WALL_YD, 0, r, fill=True, fc=em.CCT["B"][0], ec=C_OUT, lw=0.5, zorder=6)
    WS.column(v, x + 34 * k + 3, [
        (t.CD_STUD_M5_L - 1, at, "M5×16 CD weld stud, ISO 13918 PT,\non the inner flat: no hole", C_OUT),
        (1 + t.CD_NUT_M5_H, at - 3, "M5 serrated flange nut, zinc", C_OUT),
        (em.CCT_WALL_YD + loop, 0, "cushioned (EPDM) P-clip\nround the cable / loom", C_OUT),
        (-wall / 2, -12, f"wall sheet {fmt_mm(wall)} (roof {fmt_mm(t.CONTAINER_ROOF_SHEET_T)}: stud hangs)", C_OUT)], fs=6)


def sheet3():
    parts, J = on_wall()
    s = Sheet(3, "PINHOLE WALL INTERIOR ELEVATION", "ELEVATION 1:12 · DETAIL A 1:2 · DETAIL B 2:1", parts, J)
    k, x, y = 1 / 12, 38, 196
    v, px, py = facing(s, x, y, k)
    s.title(x + 246, y + 217, "PINHOLE WALL INTERIOR ELEVATION")
    s.text(x + 246, y + 214, "from inside, facing the pinhole wall (Yd=0): cargo-door end at the right, far end at the left; the water skid, shelf and duct box are shown pale", fs=6.4, color=C_DIM, ha="center")
    v.see(only=CALM, fasteners=False, faint=True, zorder=1)
    v.see(skip=CALM, fasteners=False, glass=[f"line:{q}" for q in EP.COVERS])
    v.hidden("ep:box", color="#4A6A86")
    v.hidden("line:Battery 2", color=PURPLE)
    v.circle(t.EVAP_DUCT_X, t.EVAP_DUCT_Z, t.EVAP_DUCT_D / 2, color=TEAL, lw=1.0, ls=(0, (4, 2)), zorder=12)
    v.circle(t.PH_X, t.PH_H, 14, fill=True, fc="black", zorder=12)
    v.line([COOLER_X + q for q in (0, 0, t.EVAP_STOW_L, t.EVAP_STOW_L)], [0, t.EVAP_H, t.EVAP_H, 0], color=TEAL, lw=0.9, ls=(0, (4, 2)), zorder=9)
    v.text(1000, 640, "evap cooler,\noutside", fs=6, color=TEAL, bg=True)
    v.text(t.EVAP_DUCT_X, t.EVAP_DUCT_Z, "E", bold=True, fs=8, color=TEAL, bg=True)
    for xx in t.WHITE_LED_TRAY_X:
        v.rect(xx, t.C_HGT - 14, 40, 14, fc="#FFFFE8", ec=C_OUT, lw=0.7, zorder=11)
        v.tag(xx + 20, t.C_HGT - 74, "F")
    for xx in (520, 2270, 4170):
        v.rect(xx - 20, t.C_HGT - 14, 40, 14, fc="#FFC400", ec=C_OUT, lw=0.7, zorder=11)
        v.tag(xx, t.C_HGT - 74, "D")
    for xx, q in zip(SWITCH_X, "DF"):
        v.line([xx, xx], [t.PULL_CORD_BOTTOM_Z, t.C_HGT - t.MSW_BOX_D], color="#50508A", lw=0.9, zorder=12)
        v.circle(xx, t.PULL_CORD_BOTTOM_Z, 14, fill=True, fc="white", ec="#50508A", lw=0.9, zorder=13)
        v.tag(xx, t.C_HGT - 74, q)
    v.text(2152, 936, "ELECTRICAL\nPANEL (EP)", bold=True, fs=5.6)
    v.lead(1771, 1772, px(1735), py(1665), "120V AC cable\n→ cooler outlet", color="#B4561A", bbox=S.td.LBL_BG)
    v.lead(1890, 1490, px(1760), py(1490), "MPPT +\nfuse block", color=C_OUT, bbox=S.td.LBL_BG)
    v.text(1905, 350, "BAT", bold=True, fs=6.6, bg=True)
    v.text(2130, 330, "INV\n(Cct E)", bold=True, fs=6, bg=True)
    v.text(1697, 1951, "EXT POWER\nPANEL", bold=True, fs=6.2, bg=True)
    v.tag(em._FANB_BOX_X, t.FAN_B_H, "B", fs=6.6)
    for xx, c, q in ((em.LOADS["A"][0], "A", "Cct A ⊗ across the ceiling\nto Fan A (end wall)"), (pw.DIST_BLOCK_X, "C1", "Cct C1 ⊗ across the ceiling\nto the corridor block")):
        v.circle(xx, t.C_HGT - 110, 20, fill=True, fc="white", ec=em.CCT[c][0], lw=1.2, zorder=12)
        v.line([xx - 14, xx + 14], [t.C_HGT - 124, t.C_HGT - 96], color=em.CCT[c][0], lw=1.0, zorder=13)
        v.line([xx - 14, xx + 14], [t.C_HGT - 96, t.C_HGT - 124], color=em.CCT[c][0], lw=1.0, zorder=13)
        v.text(xx, t.C_HGT - 145, q, color=em.CCT[c][0], fs=6, va="top", bg=True)
    v.lead(4400, t.CEIL_TRUNK_Z0 + 8, px(4560), py(2040), "40×25mm PVC CABLE TRUNK, screwed to\nthe top side rail's inner face", ha="right", color=GREY)
    v.lead(t.WHITE_LED_TRAY_X[1] + 20, t.C_HGT - 8, px(2700), py(2190), "LED STRIPS (F): 4× COB 4000K,\n2 tray + 2 corridor", color=LED, bbox=S.td.LBL_BG)
    v.lead(500, t.C_HGT - 8, px(440), py(2200), "SAFELIGHT (D): 3× red\nLED strips across the\nceiling, X≈500, 2250,\n4150mm", color=SAFE, bbox=S.td.LBL_BG)
    v.lead(t.PH_X, t.PH_H, px(2600), py(1590), f"PINHOLE Ø{t.PH_D}\nX={fmt_mm(t.PH_X)}, Z={fmt_mm(t.PH_H)}", color="#A04000", bbox=S.td.LBL_BG)
    v.lead(1130, 1520, px(760), py(1470), f"DUCT PENETRATION {fmt_dia(t.EVAP_DUCT_D)}\n(Cct E) behind its baffle box;\nevap cooler external", color=TEAL, bbox=S.td.LBL_BG)
    v.lead(SWITCH_X[0], t.PULL_CORD_BOTTOM_Z + 4, px(760), py(1190), f"PULL-CORD SWITCHES: D = safelight\n(red), F = white light; cords end\n~{fmt_mm(t.PULL_CORD_BOTTOM_Z)} AFF, above the deployed shelf", color="#50508A", bbox=S.td.LBL_BG)
    v.lead(em._FANB_BOX_X, t.FAN_B_H - 45, px(760), py(500), "FAN B WALL BOX (Cct B →\ncoiled cord to the fan)", color=em.CCT["B"][0], bbox=S.td.LBL_BG)
    v.lead(t.BA_X, 560, px(1640), py(385), "BATTERY BANK 1×100Ah LiFePO4\n(+ 2nd-pack slot, dashed)", color=PURPLE, bbox=S.td.LBL_BG)
    v.lead(3376, 1290, px(4560), py(1390), "P-04 tray drain (Cct C2),\non the filter skid", ha="right", color="#B01060")
    v.lead(3900, t.WALKWAY_H, px(4560), py(420), f"NEAR WALKWAY DECK (dashed), Z0–{fmt_mm(t.WALKWAY_H)},\n{SPAN(t.WALKWAY_LEFT_X + t.WALKWAY_W, t.PROC_TRAY_X_R)} (with the right-hand deck)", ha="right", color="#606060", bbox=S.td.LBL_BG)
    v.lead(4500, t.PROC_TRAY_RIM, px(4760), py(230), f"PROCESSING TRAY RIM (dashed),\n{SPAN(t.PROC_TRAY_X_L, t.PROC_TRAY_X_R)}", ha="right", color="#3A6A8A", bbox=S.td.LBL_BG)
    s.text(px(5893) - 2, py(1200), "FAR\nEND", fs=7, bold=True, ha="right", va="center")
    s.text(px(0) + 2, py(1000), "CARGO\nDOOR\nEND\n(X=0)", fs=7, bold=True, va="center")
    v.dh(0, t.C_LEN, y - 8, f"{fmt_mm(t.C_LEN)} (interior length)", ref=0, above=False)
    v.dh(t.EP_X, t.EP_X + t.EP_W, y - 3.5, f"EP {SPAN(t.EP_X, t.EP_X + t.EP_W)}", ref=0, above=False)
    v.dv(px(5700), 0, t.C_HGT, fmt_mm(t.C_HGT))
    v.dv(px(2960), 0, t.PH_H, fmt_mm(t.PH_H), ref=t.PH_X)
    v.dv(px(2660), t.BA_H_LO, STACK_TOP, fmt_mm(STACK_TOP - t.BA_H_LO), ref=t.BA_X + t.BA_PACK_W, lbl_bg=True)
    v.dv(px(2660), 0, t.BA_H_LO, fmt_mm(t.BA_H_LO), ref=t.BA_X + t.BA_PACK_W, shift=2.5, lbl_bg=True)
    v.dv(px(5480), t.TOP_RAIL_Z0, t.C_HGT, f"rail {fmt_mm(t.CONTAINER_TOP_RAIL)}", ref=t.C_LEN, lbl_bg=True)
    v.dv(px(2728), 0, t.EP_H_LO, fmt_mm(t.EP_H_LO), ref=2241, lbl_bg=True)
    v.dv(px(2660), t.EP_H_LO, t.EP_LIP_TOP_R, fmt_mm(t.EP_LIP_TOP_R - t.EP_H_LO), ref=2241, lbl_bg=True)
    v.dv(px(190), 0, t.EVAP_DUCT_Z, f"duct Z={fmt_mm(t.EVAP_DUCT_Z)}", ref=t.EVAP_DUCT_X - 100)
    v.dv(px(1080), t.PULL_CORD_BOTTOM_Z, t.C_HGT - t.MSW_BOX_D, f"cord {fmt_mm(t.C_HGT - t.MSW_BOX_D - t.PULL_CORD_BOTTOM_Z)}", ref=SWITCH_X[0], lbl_bg=True)

    corner(s, 46, 88, 0.5)
    clip(s, 296, 72, 2)
    rows = [("", "#8A9098", "CABLE TRUNKING", f"40×25mm PVC on the near top side rail | Z={fmt_num(t.CEIL_TRUNK_Z0)}–{fmt_mm(t.CEIL_TRUNK_Z1)} | Detail A"),
            ("EP", C_ELEC, "ELECTRICAL PANEL", f"{SPAN(t.EP_X, t.EP_X + t.EP_W)} | gear Z={fmt_num(t.EP_H_LO)}–{fmt_mm(t.EP_LIP_TOP_R)}"),
            ("BAT", C_BATT, "BATTERY BANK", f"{SPAN(t.BA_X, t.BA_X + t.BA_PACK_W)} | Z={fmt_num(t.BA_H_LO)}–{fmt_mm(STACK_TOP)} (2 stacked)"),
            ("C", "#F5C8A0", "WATER PUMPS", f"Cct C1/C2 | P-01/02/03/05 corridor (C1, Yd={fmt_num(t.CORRIDOR_YD_NEAR)}–{fmt_mm(t.CORRIDOR_YD_NEAR + t.CORRIDOR_W)})\n+ P-04 tray drain (C2, filter skid)"),
            ("E", C_EVAP, "DUCT PENETRATION", f"Cct E | {fmt_dia(t.EVAP_DUCT_D)} at X={fmt_mm(t.EVAP_DUCT_X)}, Z={fmt_mm(t.EVAP_DUCT_Z)} | evap cooler external"),
            ("EXT", "#C8D8E8", "EXT POWER PANEL", f"Penetration box | {SPAN(t.PWR_PANEL_X, t.PWR_PANEL_X + t.PWR_PANEL_W)} | 3× MC4 + NEMA"),
            ("F", "#FFFFE8", "LED STRIPS (F)", "4× COB 4000K | ceiling-mount | 2 tray (X=600 / 2350mm) + 2 corridor"),
            ("D/F", "#E0E0FF", "PULL SWITCHES", f"Ccts D & F | SPST 6A | X≈{fmt_mm(round(sum(SWITCH_X) / 2))} | cord to ~{fmt_mm(t.PULL_CORD_BOTTOM_Z)} AFF"),
            ("D", "#FFD700", "SAFELIGHT (D)", "3× red LED strips | across the ceiling | X≈500, 2250, 4150mm")]
    key(s, 446, 170, rows, (9, 0), 11.2)
    s.notes(["DRAWING NOTES",
             f"1. Elevation looking toward the pinhole wall from inside the container. EP and battery wall-mounted; corridor pumps (P-01/02/03/05 + ACC) in the IBC corridor (Yd={fmt_mm(t.CORRIDOR_YD_NEAR)}), P-04 + the 3-stage filters on the pinhole wall; evap cooler external via duct.",
             f"2. Cable trunk on the near top side rail (Detail A); drops in 10mm loom; wall and roof clips on CD studs (Detail B)."],
            ["DRAWING NOTES, CONTINUED",
             f"3. Pull-cord switches at ceiling height, cords hang to ~{fmt_mm(t.PULL_CORD_BOTTOM_Z)} AFF. D = safelight (red), F = white light.",
             "4. LED strips (Circuit F) are ceiling-mounted: 2 over the processing tray + 2 along the IBC / plumbing corridor, connected to Circuit F via the trunk. Non-operational only."])
    return s


class Wall(Sheet):
    SHEETS, TITLE, DOC = 1, "PINHOLE WALL — COMBINED ELEVATION + PLAN VIEW", "TBS-001 · Pinhole Wall"


def reach(parts, *keys):
    return max(K.bounds(p.solid)[1][1] for p in parts if p.key.startswith(keys))


def wall_elevation():
    parts, J = on_wall()
    s = Wall(1, "ALL SYSTEMS · INTERFERENCE CHECK · WALKWAY ACCESS", "ELEVATION + PLAN 1:12", parts, J)
    k, x, y = 1 / 12, 38, 180
    v, px, py = facing(s, x, y, k)
    s.title(x + 246, y + 224, "PINHOLE WALL — ALL SYSTEMS, INTERIOR ELEVATION (1:12)")
    s.text(x + 246, y + 220.5, "from inside, facing the pinhole wall: cargo-door end at the right, IBC end at the left; dashed: walkway deck, tray rim, and the evap cooler where it travels", fs=6.4, color=C_DIM, ha="center")
    v.see(only=("shell:",), fasteners=False, faint=True, zorder=1)
    v.see(skip=("shell:", "disc:shutter-", "line:White", "line:Safelight"), fasteners=False, glass=[f"line:{q}" for q in EP.COVERS])
    v.circle(t.EVAP_DUCT_X, t.EVAP_DUCT_Z, t.EVAP_DUCT_D / 2, color=TEAL, lw=1.0, ls=(0, (4, 2)), zorder=12)
    v.circle(t.PH_X, t.PH_H, 14, fill=True, fc="black", zorder=12)
    v.line([t.EVAP_STOW_X + q for q in (0, 0, t.EVAP_STOW_L, t.EVAP_STOW_L, 0)], [t.EVAP_STOW_Z + q for q in (0, t.EVAP_H, t.EVAP_H, 0, 0)], color=TEAL, lw=1.0, ls=(0, (5, 3)), zorder=12)
    v.line([t.SHELF_X_L, t.SHELF_X_L, t.SHELF_X_R, t.SHELF_X_R], [t.SHELF_H, t.SHELF_STOW_TOP_Z, t.SHELF_STOW_TOP_Z, t.SHELF_H], color="#8A6A20", lw=0.8, ls=(0, (5, 3)), zorder=12)
    sump = t.PROC_TRAY_DRAIN_X
    v.line([sump - t.PROC_TRAY_SUMP_W / 2, sump + t.PROC_TRAY_SUMP_W / 2], [4, 4], color="#0D47A1", lw=2, zorder=12)
    for x_, z_, q, c in ((t.PWP_FILTER_X1, 2000, f"F-01\n5µm SED", BLUE), (t.PWP_FILTER_X2, 2000, "F-02\nKDF-55", BLUE), (t.PWP_FILTER_X3, 2000, "F-03\nCARBON", BLUE),
                         (1905, 205, "BATTERY\nBANK", C_OUT), (1697, 1951, "EXT. POWER\nPANEL", C_OUT)):
        v.text(x_, z_, q, fs=6.2, bold=True, color=c, bg=True)
    v.text(2152, 936, "ELECTRICAL\nPANEL (EP)", fs=5.6, bold=True)
    bg = {"bbox": S.td.LBL_BG}
    v.text(5230, 1500, "IBC STACK ZONE\n(totes stand in front)", fs=6.4, color=C_DIM, style="italic", bg=True)
    v.text(200, 1250, "CARGO-DOOR\nEND (HINGED\nPANEL)", fs=6.4, color=C_DIM, style="italic", bg=True)
    v.lead(4000, t.CEIL_TRUNK_Z0 + 8, px(4650), py(2130), "CABLE TRUNK (40×25mm PVC)\non the near top side rail", ha="right", color=GREY, **bg)
    v.lead(4245, t.PWP_SV01_Z, px(4650), py(1660), "SV-01 pH sample", ha="right", color=RED, **bg)
    v.lead(4404, t.PWP_SV01_Z - 60, px(4650), py(1450), "to DV-01 (corridor)", ha="right", color=BROWN, **bg)
    v.lead(4350, 1000, px(4650), py(1080), "from P-02 (corridor)", ha="right", color=BROWN, **bg)
    v.lead(4100, 330, px(4650), py(640), "PINHOLE-WALL FILTER SKID\n(18mm ply); flow path in note 3", ha="right", color="#7A5A20", **bg)
    v.lead(4200, t.SPRAY_BAR_FEED_Z, px(4650), py(330), f"BLUE SUPPLY to the spray bar,\nZ={fmt_mm(t.SPRAY_BAR_FEED_Z)}, below the grating", ha="right", color=BLUE, **bg)
    v.lead(3975, t.PWP_DV02_Z - 40, px(4025), py(1180), "DV-02, 3-way", ha="right", color="#6A5A00", **bg)
    v.lead(3638, t.PWP_SV02_Z - 50, px(3780), py(860), "SV-02 pH sample", color=RED, **bg)
    v.lead(3338, 1150, px(3465), py(860), "P-04 tray drain", color="#3A5A7A", **bg)
    v.lead(t.PWP_ACC2_X, t.PWP_ACC2_Z0, px(4020), py(720), "ACC-02 recycle-spray damper", color="#3A5A7A", **bg)
    v.lead(sump + 10, 110, px(3200), py(130), "SUMP PICKUP TUBE: up through\nthe walkway to P-04", color=BROWN, **bg)
    v.lead(sump + 60, 8, px(2950), py(-60), f"SUMP WELL (X={fmt_mm(sump)})", color="#0D47A1", **bg)
    v.lead(t.PH_X, t.PH_H, px(2760), py(1620), f"PINHOLE Ø{t.PH_D}", color="#A04000", **bg)
    v.lead(t.BV05_X + 14, t.BV06_Z, px(2765), py(1090), "BV-06 spray\non/off", color=BLUE, **bg)
    v.lead(t.BV05_X + 14, t.BV05_Z, px(2755), py(600), "3W-BV-05\nspray selector", color=BROWN, **bg)
    v.lead(t.BV05_X + 60, t.BV06_Z - 60, px(2755), py(820), "flex hose to\nthe spray bar\n(blue or brown)", color=BLUE, **bg)
    v.lead(1500, t.SHELF_H - 9, px(1760), py(950), "CHEM SHELF (fold-down, deployed;\ndashed: folded up for transport)", color="#7A5A20", **bg)
    v.lead(t.TAP_X, t.TAP_Z + 60, px(800), py(1330), "TAP-01", color=BLUE, **bg)
    v.lead(t.TAP_X, 1010, px(800), py(1010), "BV-04", color=BLUE, **bg)
    v.lead(t.EVAP_DUCT_X - 98, t.EVAP_DUCT_Z - 20, px(700), py(1640), f"EVAP COOLER DUCT {fmt_dia(t.EVAP_DUCT_D)} (dashed)\nbehind its baffle box; the\ncooler stands outside", color=TEAL, **bg)
    v.lead(t.EVAP_STOW_X + 40, 700, px(1080), py(760), "EVAP COOLER\n(transport\nposition only)", color=TEAL, **bg)
    v.lead(em._FANB_BOX_X, t.FAN_B_H - 45, px(800), py(500), "Fan B wall box", color=em.CCT["B"][0], **bg)
    v.lead(1240, t.WALKWAY_H, px(1005), py(215), f"NEAR WALKWAY DECK (Z={fmt_mm(t.WALKWAY_H)})", color="#505050", **bg)
    v.lead(420, t.PROC_TRAY_RIM, px(735), py(330), f"PROCESSING TRAY (304 SS, {fmt_mm(t.PROC_TRAY_RIM)} RIM)", color="#3A6A8A", **bg)
    top = py(t.C_HGT)
    for xx, q in ((t.PH_X, "PH"), (t.EP_X, "EP / BAT"), (t.TAP_X, "TAP"), (t.EVAP_DUCT_X, "DUCT")):
        v.line([xx, xx], [t.C_HGT, t.C_HGT + 40], color="#8A8A8A", lw=0.6, clip=False)
        s.text(px(xx) + (0 if q != "TAP" else -5), top + 4, f"{q}\nX={fmt_mm(xx)}" + (f" / {fmt_mm(t.BA_X)}" if xx == t.EP_X else ""), fs=6, color=C_DIM, ha="center", va="bottom", linespacing=1.05)
    v.dh(t.EVAP_DUCT_X, t.EP_X, y - 4, fmt_mm(t.EP_X - t.EVAP_DUCT_X), ref=0, above=False)
    v.dh(t.BA_X + t.BA_PACK_W, t.PH_X, y - 4, fmt_mm(t.PH_X - t.BA_X - t.BA_PACK_W), ref=0, above=False)
    v.dh(0, t.C_LEN, y - 9.5, fmt_mm(t.C_LEN), ref=0, above=False)
    r = px(0) + 6
    v.dv(r, 0, t.WALKWAY_H, fmt_mm(t.WALKWAY_H), ref=580, right=True)
    v.dv(r, t.EP_H_LO, t.EP_LIP_TOP_R, f"{fmt_mm(t.EP_LIP_TOP_R - t.EP_H_LO)} EP gear", ref=1817, right=True)
    v.dv(r, t.EP_LIP_TOP_R, t.C_HGT, f"{fmt_mm(t.C_HGT - t.EP_LIP_TOP_R)} EP to ceiling", ref=(1817, 0), right=True)
    v.dv(r + 9, 0, t.C_HGT, fmt_mm(t.C_HGT), ref=0, right=True)
    v.dv(px(t.C_LEN) - 6, 0, t.PH_H, f"{fmt_mm(t.PH_H)} container floor to pinhole", ref=t.PH_X)

    yp, deep = 88, 640
    w = s.view(x, yp, v.w, deep * k, k, v.x0, deep - 60, None, look="over")
    s.title(x + 246, yp + deep * k + 7, "PLAN VIEW — NEAR WALKWAY ACCESS ANALYSIS (1:12)")
    s.text(x + 246, yp + deep * k + 4, "looking down on the pinhole wall, same X as above; everything mounted, at its real depth", fs=6.2, color=C_DIM, ha="center")
    w.see(skip=("line:White", "line:Safelight", "line:Container near", "line:Cable Trunk"), fasteners=False)
    std, wide = t.PROC_OPEN_YD_N, t.WALKWAY_GRATE_WALL_GAP + t.WALKWAY_NEAR_WIDE_W
    xa, xb = t.WALKWAY_NEAR_WIDE_X_L, t.WALKWAY_NEAR_WIDE_X_R
    w.line([t.WALKWAY_LEFT_X + t.WALKWAY_W] * 2 + [xa, xa, xb, xb] + [t.WALKWAY_RIGHT_X] * 2, [560, std, std, wide, wide, std, std, 560], lw=1.2, ls=(0, (6, 3)), zorder=9)
    w.line([t.PROC_TRAY_X_L, t.PROC_TRAY_X_R], [t.PROC_TRAY_YD_NEAR] * 2, color="#3A6A8A", lw=0.9, ls=":", zorder=9)
    w.line([t.EVAP_STOW_X + q for q in (0, 0, t.EVAP_STOW_L, t.EVAP_STOW_L)], [t.EVAP_STOW_YD, t.EVAP_STOW_YD + t.EVAP_STOW_W, t.EVAP_STOW_YD + t.EVAP_STOW_W, t.EVAP_STOW_YD], color=TEAL, lw=1.0, ls=(0, (5, 3)), zorder=12)
    w.line([t.cone_left(q) for q in (t.PH_INBOARD, 560)], [t.PH_INBOARD, 560], color="#A07A10", lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=9)
    w.line([t.cone_right(q) for q in (t.PH_INBOARD, 560)], [t.PH_INBOARD, 560], color="#A07A10", lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=9)
    qy = lambda q: yp + (deep - 60 - q) * k                                               # noqa: E731
    w.text(1600, 468, f"WALKWAY WIDENED TO {fmt_mm(t.WALKWAY_NEAR_WIDE_W)}", fs=6.4, bold=True, color=GREEN)
    w.text(3900, 430, f"walkway outer edge, Yd={fmt_mm(std)} ({fmt_mm(t.WALKWAY_W)} deck + {fmt_mm(t.WALKWAY_GRATE_WALL_GAP)} wall gap)", fs=6)
    w.text(2442, 470, "optical cone", fs=6, color="#80600A")
    w.text(900, 260, f"NEAR WALKWAY\n({fmt_mm(t.WALKWAY_W)})", fs=6, color=C_DIM, bg=True)
    w.lead(4550, t.PROC_TRAY_YD_NEAR, px(4760), qy(200), f"tray near rim\n(Yd={fmt_mm(t.PROC_TRAY_YD_NEAR)})", ha="right", color="#3A6A8A", bbox=S.td.LBL_BG)
    w.text(1480, 160, f"CHEMISTRY SHELF\nZ={fmt_mm(t.SHELF_H)}", fs=6, bold=True, bg=True)
    w.lead(1905, 225, px(2190), qy(370), f"BATTERY BANK Z={fmt_num(t.BA_H_LO)}–{fmt_mm(STACK_TOP)};\nELECTRICAL PANEL gear Z={fmt_num(t.EP_H_LO)}–{fmt_mm(t.EP_LIP_TOP_R)}", color=PURPLE)
    w.lead(1470, 252, px(1175), qy(430), "evap cooler, transport position only", ha="left", color=TEAL)
    for q, a, b, xx in (("battery", 0, t.BA_FRONT_YD, 2440), ("shelf", 0, reach(parts, "shelf:lip-front", "shelf:lip"), 1130), ("filters", 0, reach(parts, "water:F"), 3010)):
        w.dv(px(xx), a, b, "", ref=None)
        w.text(xx, b + 26, fmt_mm(b), color=C_DIM)
    s.notes(["NOTES",
             f"1. Blue supply pipe: ½in PVC Sch-40 (OD {fmt_mm(t.PUMP_PIPE_OD)}) at Z={fmt_mm(t.SPRAY_BAR_FEED_Z)} (below the walkway grating), from the IBC zone to the spray bar. BV-05 selector at Z={fmt_mm(t.BV05_Z)}, BV-06 on/off above it at Z={fmt_mm(t.BV06_Z)} (waist height), {fmt_mm(t.PH_X - t.BV05_X)} toward the EP of the pinhole centerline. The chemistry tap branch rises to the shelf.",
             f"2. Evap cooler is EXTERNAL: its only presence on this wall is the {fmt_dia(t.EVAP_DUCT_D)} duct penetration at X={fmt_mm(t.EVAP_DUCT_X)}, Z={fmt_mm(t.EVAP_DUCT_Z)}, with its baffle box.",
             "3. Pinhole wall carries the FILTER SKID: tray-drain P-04 + SV-02 + DV-02 (skid row under the filters), the 3-stage Big Blue bank (F-01/F-02/F-03) high under the ceiling, SV-01 (raised beside F-03), and the recycle-spray damper ACC-02. Corridor pumps P-01/P-02/P-03/P-05 + ACC-01 + DV-01 are in the IBC corridor: see the plumbing panel sheets.",
             "4. Ext. power panel is a pan through the wall: its face stands 17mm inside, its cover hood 110mm."],
            ["NOTES, CONTINUED",
             f"5. Chemistry shelf is wall-hinged and hung on two chain stays; deployed it projects {fmt_mm(reach(parts, 'shelf:lip'))} into the near walkway zone.",
             f"6. Cable trunk screwed to the near top side rail's inner face (rail underside Z={fmt_mm(t.TOP_RAIL_Z0)}, assumed: measure); every wall/roof clip sits on a CD-welded stud, no hole through the sheet.",
             f"7. Battery bank: 1×100Ah LiFePO4 (2nd-pack slot stacked above), {fmt_mm(t.BA_D)} deep. Its edge (X={fmt_mm(t.BA_X + t.BA_PACK_W)}) clears the pinhole cone's edge (X={fmt_mm(round(t.cone_left(t.BA_FRONT_YD)))} at the pack face, Yd={fmt_mm(t.BA_FRONT_YD)}) by {fmt_mm(round(t.cone_left(t.BA_FRONT_YD)) - t.BA_X - t.BA_PACK_W)}.",
             f"8. EP gear mounted high (Z={fmt_num(t.EP_H_LO)}–{fmt_mm(t.EP_LIP_TOP_R)}) to clear the {fmt_mm(t.WALKWAY_NEAR_WIDE_W)} widened walkway below.",
             f"9. Processing tray sump at the center pickup (X={fmt_mm(sump)}), floor sloped to the center drain."])
    return s


SHEETS = {"electrical-sheet2.png": sheet2, "electrical-sheet3.png": sheet3, "pinhole-wall-elevation.png": wall_elevation}
