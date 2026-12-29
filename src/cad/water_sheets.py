# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""water_sheets.py — the water system's scale drawings: where the equipment stands, how the tray drains, the pickup and its pipe to P-04.

Sheet 1, the schematic, has no geometry and stays as authored (generate_water_system.py).
"""
import re
from dataclasses import replace

import container_all as A
import container_draw as M
import kernel as K
import part as P
import spray_tray_def as T
import tbs_constants as t
import water_clips_def
import water_routes
from container_draw import BLUE, L, W, WHITE
from sheet import C_OUT, symbol
from spray_sheets_a import GRAY, WARN, WATER, arrow
from tbs_drawing import fmt_mm, fmt_num

SKID, SUCTION, FLOOR = "#C05000", "#5A3A1E", "#8B6A2F"
WET = ("Spray Bar/", "Plumbing Panel/", "Water Plumbing/", "Water Hookups/", "IBC Stack/")
YD_FALL = t.PROC_TRAY_FLOOR_Z_HIGH - t.tray_floor_z(T.WX, T.YN)
GUTTER_FALL = t.PROC_TRAY_GUTTER_Z_END - t.PROC_TRAY_LAP_DROP - t.PROC_TRAY_GUTTER_Z_CENTER
SLOPE, GUTTER_SLOPE = round(1 / t.PROC_TRAY_SLOPE), round(1 / t.PROC_TRAY_GUTTER_SLOPE)
WELL = f"{t.PROC_TRAY_SUMP_W} × {fmt_mm(t.PROC_TRAY_SUMP_D)}"
LIFT = t.LG_R441008["SPIGOT_L"] + 1                          # clears the strainer's spigot out of its coupling
HALF = t.PUMP_PIPE_OD / 2
FLOOD = 6                                                    # mm of water on the floor, drawn on the pickup detail


def sheet(n, title, subtitle, scale, parts, js):
    return M.Sheet(n, 4, title, "Water System", subtitle, scale, parts, js)


def middle(gear, *names):
    """Center of the parts whose names start with any of these."""
    got = [K.bounds(p.solid) for p in gear if p.name.startswith(names)]
    return [(min(lo[i] for lo, _ in got) + max(hi[i] for _, hi in got)) / 2 for i in range(3)]


def layout():
    box, js = A.container()
    coil = "Spray-bar supply hose"                                # drawn in short lengths, which contents() leaves out as small parts
    gear = [p for p in M.contents() if p.key.startswith(WET + ("Processing Tray/", "IBC Rack/")) and coil not in p.name] + [p for p in M.contents(0) if coil in p.name]
    gear = [p for p in gear if not p.name.startswith(("Ratchet strap", "Lash ring", "End-wall D-ring", "Clip weld"))]
    s = sheet(2, "WATER SYSTEM EQUIPMENT LAYOUT", "Plan view (inside the container), roof and walkways taken away", "PLAN 1:15", [*box, *gear], js)
    k, x, y = 1 / 15, 74, 120
    v = s.view(x, y, 6120 * k, 2560 * k, k, -110, -100, look="top")
    s.title(x + 3060 * k, y + 2560 * k + 30, f"CONTAINER INTERIOR — PLAN VIEW ({fmt_num(L)} × {fmt_mm(W)}), WATER EQUIPMENT ONLY")
    v.see(["c-near", "c-far", "c-end", "c-ply", "Processing Tray/", "IBC Rack/", *WET], past=2385, lw=0.35, fasteners=False)
    px, py = lambda q: x + (q + 110) * k, lambda q: y + (q + 100) * k
    M.zones(v, py(W) + 8, extra=("(light trap only)", "", "(4 totes, 2 × 2)"))
    cx = t.IBC_COL_X + t.IBC_W / 2
    for yd, name in ((t.BLUE_IBC_Y + 245, "IBC-1 BLUE\n(top, ~900L clean)\nIBC-3 BROWN\n(bottom, recycle)"), (t.IBC_FAR_Y + 170, "IBC-2 BLUE\n(top, ~900L clean)\nIBC-4 WASTE\n(bottom)")):
        v.text(cx + 250, yd, name, color="white", bold=True)
    for a, b in T.SEAMS:
        v.poly([(a, T.YN), (b, T.YN), (b, T.YF), (a, T.YF)], fc="none", ec="#2E7D32", hatch="////", lw=0.5, zorder=6)
    for nm, a, w in zip("ABC", t.PROC_TRAY_PANEL_X0, t.PROC_TRAY_PANEL_WS):
        v.text(a + w / 2 + (150 if nm == "B" else 0), 1560, f"TRAY PANEL {nm}\n{fmt_num(w)} (REF) × {fmt_mm(t.PROC_TRAY_D)}", color="#1B5E20", **WHITE)
    v.text(1000, 2110, f"PROCESSING TRAY: 304 SS, {fmt_mm(t.PROC_TRAY_RIM)} rim, {t.PROC_TRAY_PANEL_N} panels, the end panels lap over the middle", color="#1B5E20", ha="left", **WHITE)
    yd = middle(gear, "Spray beam")[1]
    v.text(620, yd + 150, f"SPRAY BAR: 3/4in LDPE manifold on a\n{fmt_mm(t.SPRAY_BEAM_TUBE_L)} beam, one feed at the center", color=BLUE, ha="left", **WHITE)
    for to in (T.YN + 330, T.YF - 330):
        arrow(v, 520, yd + (110 if to > yd else -110), 520, to, color="#FFD54F", lw=2.4)
    v.text(560, 700, "slides in Yd,\nnear rim to far rim", color=BLUE, ha="left", **WHITE)

    low = y - 12
    v.lead(t.TAP_X, middle(gear, "TAP-01")[1], px(700), low, "TAP-01 with BV-04\n(chemistry water)", color=BLUE)
    v.lead(t.BV05_X, 70, px(1500), low, "BV-05 selector, BV-06\n(water for the spray bar)", color=BLUE)
    v.lead(T.WX, t.PROC_TRAY_PICKUP_YD, px(2230), low, f"PICKUP WELL, P-04 draws here\nX={fmt_mm(T.WX)}, Yd={fmt_mm(t.PROC_TRAY_PICKUP_YD)}", color="#1B5E20")
    v.lead(t.PWP_FILTER_X2, t.PWP_FILTER_YD, px(3230), low, "FILTER BOARD on the pinhole wall, above the tray\nF1, F2, F3 · P-04 · SV-02 · DV-02 · ACC-02 · SV-01", color=SKID)
    vx = t.IBC_COL_X - 25
    v.lead(vx, t.IBC_FAR_Y + t.IBC_D / 2, px(3650), py(1960), "TOTE OUTLETS (walkway side)\nIBC-4 (clean-out) and IBC-2:\nvalve shut + capped", color="white")
    v.lead(vx, t.BLUE_IBC_Y + t.IBC_D / 2, px(3500), py(720), "TOTE OUTLETS (walkway side)\nIBC-3 (clean-out) and IBC-1:\nvalve shut + capped", color="white")
    side = px(L) + 12
    v.lead(t.ZONE_R_START + 370, 1181, side, py(620), f"PUMP PANEL in the {fmt_mm(t.CORRIDOR_W)}\ncorridor between the totes:\nP-01, P-02, P-03, P-05,\nACC-01, DV-01, BV-01,\nBV-02, BV-03, BV-07", color=SKID)
    v.lead(L + 40, 1181, side, py(1700), "END-WALL PORTS\nX1 fill, X3 and X4\npump-out", color=GRAY)
    v.dh(0, L, y - 32, f"{fmt_mm(L)} (CONTAINER INTERIOR)", ref=0, above=False)
    v.dh(0, t.ZONE_L_END, y - 24, f"{fmt_mm(t.ZONE_L_END)}", ref=0, color=M.LEFT)
    v.dh(t.ZONE_R_START, L, y - 24, f"RIGHT END ZONE {fmt_mm(L - t.ZONE_R_START)}", ref=0, color=M.RIGHT)
    v.dh(t.IBC_COL_X, t.IBC_COL_X + t.IBC_W, py(W) + 20, f"totes {fmt_mm(t.IBC_W)}", ref=W)
    v.dv(x - 6, 0, W, fmt_mm(W), ref=0)
    v.dv(side + 14, t.CORRIDOR_YD_NEAR, t.CORRIDOR_YD_FAR, fmt_mm(t.CORRIDOR_W), ref=t.IBC_COL_X + t.IBC_W, right=True)
    s.text(px(1600), y - 3, "PINHOLE WALL (Yd=0)", ha="center", va="center", bold=True)
    s.notes(["EQUIPMENT", "1. Every pipe, pump, valve and filter is drawn where it is fitted. Each run is named on the pipe schematic, Sheet 1; the boards are dimensioned on the plumbing panel sheets."],
            ["LEFT OFF", "2. The walkways, the film plane, the wiring and the electrical panel. They are on the container floor plan.", "3. The tote tie-downs: straps, lash rings and end-wall rings. They are on IBC stacking Sheet 2."])
    return s


def drainage():
    pan, js = T.build()
    gear = [p for p in M.contents(5) if p.key.startswith("Plumbing Panel/") and p.name.startswith(("Tray sump", "Pump P-04", "P-04 suction"))]
    deck = [p for p in M.contents() if p.key.startswith("Walkways/") and ("deck" in p.name.lower() or "grate" in p.name.lower())]
    s = sheet(3, "PROCESSING TRAY DRAINAGE PLAN", "Plan view (water flow direction)", "PLAN 1:10 — TO SCALE", [*pan, *gear, *deck], js)
    k, x, y = 0.1, 66, 96
    v = s.view(x, y, 446, 238, k, 230, -10, look="top")
    s.title(x + 223, y + 258, "WHERE THE WATER GOES: down the floor to the near rim, along the gutter to the well, up the suction pipe to P-04")
    v.see(["panel", "bridge"], fasteners=False, zorder=1)
    v.rect(T.XL + T.TS, T.YG, T.XR - T.XL - 2 * T.TS, T.YF - T.YG - T.TS, fc="#C8E6C9", ec="none", alpha=0.45, zorder=3)
    v.rect(T.XL + T.TS, T.YN + T.TS, T.XR - T.XL - 2 * T.TS, T.YG - T.YN - T.TS, fc="#9CC3E8", ec="none", alpha=0.6, zorder=3)
    v.rect(T.W0, T.YN + T.TS, T.W1 - T.W0, T.YG - T.YN - T.TS, fc="#123E66", zorder=4)
    for a, b in T.SEAMS:
        v.poly([(a, T.YN), (b, T.YN), (b, T.YF), (a, T.YF)], fc="none", ec="#2E7D32", hatch="////", lw=0.6, zorder=5)
    for p in deck:
        lo, hi = K.bounds(p.solid)
        for loops in K.section_level(p.solid, (lo[2] + hi[2]) / 2):
            q = max(loops, key=lambda c: max(a for a, _ in c) - min(a for a, _ in c))
            v.poly(q, fc="#8D6E63", ec="#6D4C41", alpha=0.16, lw=0.9, ls="--", zorder=6)
    v.see(["Plumbing Panel/"], fasteners=False, zorder=8)
    for i in range(9):
        q = T.XL + (T.XR - T.XL) * (i + 0.5) / 9
        for yd in (760, 1180, 1600, 2020):
            arrow(v, q, yd, q, yd - 170, color="#1976D2", lw=1.6)
        if abs(q - T.WX) > 200:
            g = 170 if q < T.WX else -170
            arrow(v, q - g / 2, T.YN + 50, q + g / 2, T.YN + 50, color="#0F3D66", lw=1.8)
    v.text((T.XL + T.XR) / 2, T.YF - 60, "FAR RIM (HIGH)", color="#1565C0", bold=True, fs=8, bg=True)
    v.text(1250, 250, "NEAR-RIM GUTTER (LOW)", color=WARN, bold=True, fs=8, bg=True)
    v.text((T.XL + T.XR) / 2, 1305, f"FLOOR FALLS 1:{SLOPE}, far rim to near rim\n({fmt_mm(YD_FALL)} over {fmt_mm(T.YF - T.YN)}), level across X", color="#0D47A1", bold=True, fs=7.5, bg=True)
    v.text(1250, 390, f"GUTTER ({fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} below the floor's edge) falls 1:{GUTTER_SLOPE} to the well\n({fmt_mm(GUTTER_FALL)} over the longer side, {fmt_mm(max(T.WX - T.XL, T.XR - T.WX))}, plus {fmt_mm(t.PROC_TRAY_LAP_DROP)} at the seam)", color="#0D47A1", bg=True)
    v.lead(T.W1 - 20, T.YG - 20, x + 236, y + 53, f"PICKUP WELL {WELL},\n{fmt_mm(t.PROC_TRAY_WELL_DEPTH)} below the gutter: the low point", color=WARN, lbl_bg=True)
    v.lead(2800, 47, x + 262, y - 12, "P-04 SUCTION, 1/2in PVC: straight up from the well through the walkway,\nthen along the pinhole wall and up to P-04", color=SUCTION)
    v.lead(3300, 110, x + 330, y + 40, f"PUMP P-04 on the\nfilter board, {fmt_num(t.PWP_SROW_Z0)}mm up", color=SKID, lbl_bg=True)
    for (a, b), at in zip(T.SEAMS, (x + 172, x + 318)):
        v.lead(b, 800, at, y + 89, "SEAM LAP\n(end panel over middle)", color="#1B5E20", lbl_bg=True)
    R = x + 450
    v.text(v.X(R), 2200, f"FAR WALKWAY\n({fmt_mm(t.WALKWAY_W)}, dashed)", ha="left", color="#6D4C41")
    v.text(v.X(R), 350, f"NEAR WALKWAY\n({fmt_mm(t.WALKWAY_W)}, wider\nat the middle, dashed)", ha="left", color="#6D4C41")
    v.lead(T.WHEELS[1] + 25, T.YN + 90, R, y + 22, "GUTTER WHEEL\nBRIDGE, one at\neach end", color="#333333")
    v.dh(T.XL, T.XR, y + 246, fmt_mm(T.XR - T.XL), ref=T.YF)
    v.dh(T.XL, T.WX, y - 6, f"{fmt_mm(T.WX - T.XL)} from the left edge", ref=T.YN, above=False)
    v.dv(x - 6, T.YN, T.YF, fmt_mm(T.YF - T.YN), ref=T.XL)
    s.notes(["FALL", f"1. The floor falls only toward the near rim. The gutter, a {fmt_mm(t.PROC_TRAY_GUTTER_OFFSET)} press-brake step, carries the water from both ends to the one well at X={fmt_mm(T.WX)}, Yd={fmt_mm(t.PROC_TRAY_PICKUP_YD)}.",
             f"2. The longest way falls {fmt_mm(YD_FALL)} down the floor, {fmt_mm(GUTTER_FALL)} along the gutter and {fmt_mm(t.PROC_TRAY_LAP_DROP)} at the seam."],
            ["PICKUP", f"3. The well's bottom rests on the container floor. The suction leaves upward: nothing goes through the tray's floor.",
             "4. The walkway hangs from the wall, so no leg stands in the tray near the pickup."],
            ["TRAY", f"5. 304 SS, {fmt_mm(t.PROC_TRAY_RIM)} rim, {t.PROC_TRAY_PANEL_N} panels bolted at {t.PROC_TRAY_PANEL_N - 1} seam laps, on tapered HDPE strips.",
             f"6. Two loose {fmt_mm(t.PROC_TRAY_BRIDGE_W)} wide 16 ga bridges carry the spray bar's wheels over the gutter. Falls in section: tray drainage Sheets 2 to 4."])
    return s


def bore(v, yd, z):
    """The bore of a 1/2in pipe cut across, which the model draws solid."""
    v.circle(yd, z, t.PVC40_BORE_HALF / 2, fill=True, fc="white", ec=C_OUT, lw=0.8, zorder=9)


def snap_detail(s, x, y):
    c, lane, pipe, X = t.SNAP_CLIP, water_clips_def.WALL, t.SUMP_SUCTION_WALL_RUN_Z, t.CONTAINER_FLAT_X
    top, a, R = pipe - c["B"], t.SNAP_LEDGE_YD, x + 98
    z0 = top - t.EQPANEL_T - 14
    v = s.view(x, y, 92, 100, 1.0, -8, z0, look="left")
    s.title(x + 50, y + 106, f"DETAIL D — THE SNAP CLIP (cut at X={fmt_mm(X)}, looking toward the doors)")
    held = [p.key for p in s.parts if re.search(r"snap clip (ledge )?screw", p.name)]
    v.cut(X, ["clip-", "c-near", "Plumbing Panel/Tray sump", "Spray Bar/Wall-standoff pipe"], skip=held, fasteners=False)
    bore(v, lane, pipe)
    edge, _, foot = water_clips_def.snap_ledge()[1]
    symbol(v, foot, foot.at[1:], foot.d[1:])
    v.hidden(held[0])
    n, r = edge.cat["L"], edge.cat["d"] / 2
    for q in (-0.8 * r, 0.8 * r):                             # its thread, hidden: the root lines
        v.line([n - P.THREAD[edge.spec][1] * 25.4, n - P.POINT[edge.spec][0] * 25.4], [edge.at[2] + q] * 2, color="#555555", lw=0.4, ls=(0, (4, 2.5)), zorder=8)
    Z = lambda q: y + q - z0        # noqa: E731
    v.lead(lane + 5, pipe + c["C"] - c["B"] - 2, R, Z(pipe + 27), "CATCH: open it with a screwdriver,\nthe pipe lifts straight up", color=GRAY)
    v.lead(lane + 9, pipe + 2, R, Z(pipe + 10), "SUCTION, 1/2in Sch 40 PVC", color=SUCTION)
    v.lead(lane + 13, pipe - 14, R, Z(pipe - 3), "SNAP CLIP, Spears CLIC-005", color=GRAY)
    v.lead(lane + 5, top + c["F"] + 3, R, Z(pipe - 15), "#14 × 3/4in rounded-head screw", color=GRAY)
    v.lead(a - 3, top - 5, R, Z(top - 6), "LEDGE, 18mm plywood, glued on", color="#5C4A28")
    v.lead(a - 16, top - 9, R, Z(top - 22), f"2 × #8 × 2in screws from behind,\n{fmt_mm(t.SNAP_LEDGE_SCREW)} each side of the middle", color=GRAY)
    v.lead(14, pipe, x + 14, Z(pipe + 37), "M5 × 16 weld stud\nand flange nut", color=GRAY, ha="left")
    v.dv(x - 6, top, pipe, fmt_mm(round(c["B"], 1)), ref=lane, right=False)
    v.dv(x - 6, top - t.EQPANEL_T, top, fmt_mm(t.EQPANEL_T), ref=0, right=False)
    v.dv(x - 14, top - t.EQPANEL_T, pipe + t.SNAP_LEDGE_W / 2, f"{fmt_mm(round(c['B'] + t.EQPANEL_T + t.SNAP_LEDGE_W / 2, 1))} BACK LAYER", ref=0, right=False)
    v.dh(0, t.EQPANEL_T, y + 3, fmt_mm(t.EQPANEL_T), ref=top - t.EQPANEL_T, above=False)
    v.dh(0, lane, y - 5, fmt_mm(round(lane, 1)), ref=top, above=False)
    v.dh(0, a, y - 13, f"{fmt_mm(a)}, ledge and layer {fmt_num(t.SNAP_LEDGE_W)}mm wide", ref=top - t.EQPANEL_T, above=False)


def pickup():
    box, bj = A.container()
    pan, js = T.build()
    near = [p for p in M.contents(5) if p.key.startswith(("Plumbing Panel/", "Walkways/", "Spray Bar/Blue", "Spray Bar/Wall-standoff pipe"))]
    pipes = [K.bounds(p.solid) for p in near if p.name == "Tray sump -> P-04 suction"]
    along, up = (max(pipes, key=lambda b: b[1][i] - b[0][i]) for i in (0, 2))
    holds = lambda q, b: all(q[0][i] - 1 < b[1][i] and b[0][i] < q[1][i] + 1 for i in range(3))      # noqa: E731
    own = lambda p: re.search("P-clip|snap clip", p.name) and any(holds(K.bounds(p.solid), b) for b in (along, up))        # noqa: E731 — a clip or its block on this pipe
    near = [replace(p, key=f"clip-{i}") if own(p) else p for i, p in enumerate(near)]
    clips = sum(p.key.startswith("clip-") and p.name.endswith("P-clip") for p in near)
    s = sheet(4, "PROCESSING TRAY DRAIN — PICKUP AND SUCTION TO P-04", f"Section at X={fmt_mm(T.WX)} through the well · elevation and plan of the suction pipe", "DETAIL A 1:1.5 · ELEVATION B 1:10 · PLAN C 1:5 · DETAIL D 1:1", [*pan, *near, *box], js)
    k, x, y = 1 / 1.5, 70, 196
    v = s.view(x, y, 300, 186, k, -34, -12, look="left")
    s.title(x + 150, y + 196, f"DETAIL A — THE WELL AND THE PICKUP (cut at X={fmt_mm(T.WX)}, looking toward the doors)")
    v.see(["shim-slope-2"], fasteners=False, faint=True)
    gz, e = T.gutter(T.WX, 0), T.floor(T.WX, T.YG)
    v.rect(T.YN + T.TS, T.TS, T.YG - T.YN - T.TS, e + FLOOD - T.TS, fc="#BBDDF5", ec="none", alpha=0.8, zorder=1)
    v.poly([(T.YG, e), (420, T.floor(T.WX, 420)), (420, T.floor(T.WX, 420) + FLOOD), (T.YG, e + FLOOD)], fc="#BBDDF5", ec="none", alpha=0.8, zorder=1)
    v.see(["Plumbing Panel/Tray sump"], past=T.WX + 30, fasteners=False, zorder=3)
    v.cut(T.WX, ["panel", "c-near", "c-ply", "Walkways/", "Spray Bar/"], fasteners=False)
    bore(v, t.TRUNK_WALL_YD, water_routes.TRUNK_Z)
    deck = t.WALKWAY_H
    v.dv(x + 30, 0, T.rim_z(T.WX, T.YN), f"{fmt_num(round(T.rim_z(T.WX, T.YN), 1))}mm RIM", ref=T.YN)
    v.dv(x + 286, 0, deck, f"{fmt_mm(deck)} DECK", right=True)
    v.dh(0, T.YN, y - 4, fmt_mm(T.YN), ref=0, above=False)
    v.dh(T.YN, T.YG, y - 4, f"{fmt_mm(T.YG - T.YN)} WELL", ref=0, above=False)
    R = x + 312
    v.lead(t.PROC_TRAY_PICKUP_YD + HALF, 172, R, y + 160, f"SUCTION, 1/2in Sch 40 PVC, up through\nits Ø{2 * t.NEAR_GRATE_HOLES[0][2]} hole in the walkway", color=SUCTION)
    v.lead(70, t.SUMP_SUCTION_WALL_RUN_Z + HALF, R, y + 178, "turns to the wall lane, then along\nthe wall to P-04 (Elevation B)", color=SUCTION)
    v.lead(300, 130, R, y + 128, "WALKWAY GRATING, hung from the wall", color="#6D4C41")
    v.lead(t.TRUNK_WALL_YD + 6, t.SPRAY_BAR_FEED_Z + 6, x - 58, y + 82, "Blue supply trunk\n(1/2in PVC)", color=BLUE)
    v.lead(t.PROC_TRAY_PICKUP_YD + t.COUPLING_HALF["D"] / 2, 30, R, y + 106, "1/2in SLIP COUPLING", color=GRAY)
    v.lead(126, 7, R, y + 78, f"STRAINER, Lifegard R441008,\nface down, {t.PICKUP_STRAINER_GAP:g}mm off the well's\nbottom; measure it at receipt", color=GRAY)
    v.lead(330, T.floor(T.WX, 330) + FLOOD, R, y + 56, f"WATER, {FLOOD}mm on the floor", color=WATER)
    v.lead(260, T.floor(T.WX, 260), R, y + 42, f"FLOOR falls 1:{SLOPE}. Its edge dips to Z{e:.1f}\nbeside the well (Z{t.PROC_TRAY_SUMP_Z:g} at the tray's ends)", color=FLOOR)
    v.lead(370, 8, R, y + 22, f"HDPE STRIP, {fmt_mm(t.PROC_TRAY_SHIM_W)} wide, tapered", color=GRAY)
    v.lead(166, 3, x + 168, y - 16, f"WELL {WELL}, {fmt_mm(t.PROC_TRAY_WELL_DEPTH)} below\nthe gutter, bottom on the container floor", color="#0D47A1")

    x, y = 60, 36
    run = ["clip-", "Plumbing Panel/Tray sump", "Plumbing Panel/Pump P-04", "Plumbing Panel/P-04"]
    b = s.view(x, y, 126, 140, 0.1, 3500, -20, look="near")
    s.title(x + 63, y + 144, "ELEVATION B — WELL TO P-04 (from inside, facing the pinhole wall)")
    b.see([*run, "Plumbing Panel/Wall", "Plumbing Panel/Filter"], fasteners=False, zorder=3)
    b.cut(T.YN + 55, ["panel", "bed", "c-ply"], fasteners=False)       # beside the seam bolts, not through them
    b.cut(t.PROC_TRAY_PICKUP_YD, ["Walkways/"], fasteners=False)
    q = x + 131
    b.lead(t.PWP_FILTER_X1 + 50, 1240, x - 4, y + 132, "P-04", color=SKID, ha="right")
    b.lead(2850, 1000, q, y + 104, "FILTER BOARD,\n18mm plywood", color=GRAY)
    b.lead(up[0][0], 700, q, y + 74, "SUCTION up the board\n(1/2in PVC)", color=SUCTION)
    b.lead(2700, t.SUMP_SUCTION_WALL_RUN_Z + HALF, q, y + 44, "along the wall, over\nthe walkway's brackets", color=SUCTION)
    b.lead(up[0][0] - 8, 600, q, y + 56, f"{clips} P-CLIPS and a snap clip\nhold it, on plywood blocks", color=GRAY)
    b.lead(2440, t.SUMP_SUCTION_WALL_RUN_Z + 14, q, y + 36, "SNAP CLIP: open it to take\nthe strainer out (Detail D)", color=GRAY)
    b.lead(2262, 128, q, y + 22, "WALKWAY", color="#6D4C41")
    b.lead(t.SPRAY_BAR_SLIT_X + t.SPRAY_BAR_SLIT_W / 2 + 4, 123, x + 75, y + 9.5, "the spray arm's slit", color="#6D4C41", fs=6)
    b.lead(2376, 40, q, y + 8, "PICKUP in the well", color=GRAY)
    b.dv(x - 8, 0, t.SUMP_SUCTION_WALL_RUN_Z, fmt_mm(t.SUMP_SUCTION_WALL_RUN_Z), ref=3400)
    b.dv(x - 18, 0, t.PWP_SROW_Z0, f"{fmt_num(t.PWP_SROW_Z0)}mm TO P-04", ref=3350)
    x, y = 262, 66
    c = s.view(x, y, 250, 60, 0.2, 2260, -20, look="top")
    s.title(x + 125, y + 74, "PLAN C — THE SAME PIPE FROM ABOVE")
    c.see(["panel", "c-near"], fasteners=False, faint=True, zorder=1)
    c.see(run, fasteners=False, zorder=3)
    c.dh(T.WX, t.PWP_FILTER_X1, y + 66, fmt_mm(t.PWP_FILTER_X1 - T.WX), ref=t.PROC_TRAY_PICKUP_YD)
    c.dv(x - 6, 0, t.PROC_TRAY_PICKUP_YD, fmt_mm(t.PROC_TRAY_PICKUP_YD), ref=T.WX)
    c.lead(T.WX + 24, t.PROC_TRAY_PICKUP_YD - 10, x + 44, y + 44, "PICKUP in the well", color=GRAY, lbl_bg=True)
    c.lead(2800, along[1][1], x + 96, y + 32, "SUCTION in the wall lane, outside the tray's rim", color=SUCTION, lbl_bg=True)
    c.lead(t.PWP_FILTER_X1 + 30, 150, x + 206, y + 52, "P-04", color=SKID)
    s.text(x + 125, y - 4, "PINHOLE WALL (Yd=0)", ha="center", bold=True)
    snap_detail(s, 408, 236)
    s.notes(["PICKUP", f"1. The well's bottom sits on the container floor (Z0), {fmt_mm(t.PROC_TRAY_WELL_DEPTH)} below the gutter. To take the strainer out: open the snap clip beside the top elbow (Detail D), lift the pipe about {fmt_mm(LIFT)}, pull the strainer down out of its coupling. To close: press the pipe down until the clip clicks. The pipe stays: it is glued from the coupling to the barb of the hose at P-04. A tapered strip under the gutter sets the gutter's fall.",
             "2. P-04 is a Shurflo 2088, 12V DC, self-priming, on the filter board."],
            ["FLOW", "3. Tray → well → P-04 → SV-02 sample tap → DV-02. From DV-02 to the filters F1, F2, F3 → SV-01 → DV-01, or to waste.",
             "4. DV-01 sends the filtered water to IBC-3 (recycle) or to IBC-4 (waste)."])
    return s


GENERATOR = "generate_water_system.py"
SHEETS = {"water-system-sheet2.png": layout, "water-system-sheet3.png": drainage, "water-system-sheet4.png": pickup}
