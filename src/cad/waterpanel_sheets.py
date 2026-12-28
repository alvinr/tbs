# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""waterpanel_sheets.py — the plumbing panels' four sheets, from waterpanel_def.py and the 3D model's own pumps, valves and pipes."""
import functools

import corridor_at as cp
import skid_at as pw
import ibc_def as I
import kernel as K
import sheet as S
import tbs_constants as t
import water_parts as WP
import waterpanel_def as D
from part import CATALOG
from tbs_constants import C_DIM, C_OUT
from tbs_drawing import fmt_dia, fmt_mm, fmt_num

GENERATOR = "generate_panel_layout.py"
BLUE, BROWN, WASTE, GREY = "#2060A0", t.C_PIPE_RECYCLE, "#1E1E1E", "#5A6066"
PLYC, GOLD, PURPLE, CCT = "#7A5A20", "#8A6D08", "#7A20C0", "#B0126A"
S.HATCH.setdefault("spruce", "////")
SHOWN = {"P-01": "P-01", "P-02": "P-04", "P-05": "P-05", "P-03": "P-03"}         # pump → its slot in cp.PSTACK
FRAME = ("up-nb", "up-fb", "rail-top-y", "rail-bot-y")


class Sheet(S.Sheet):
    SHEETS, TITLE = 4, "PLUMBING PANELS"
    DOC = "TBS-001 · Plumbing Panel"


@functools.lru_cache(1)
def corridor():
    """The corridor boards with everything they carry, and the frame uprights and rails they stand between."""
    parts, J = D.corridor()
    frame = [p for p in I.build(with_arms=False)[0] if p.key.startswith(("up-", "rail-", "sub"))]
    return [*parts, *WP.corridor_fit(), *frame], J


@functools.lru_cache(1)
def skid():
    parts, J = D.skid()
    return [*parts, *WP.skid_fit()], J


def column(v, px, rows, ha="left", fs=6.2, top=None, low=None, gap=2.4):
    """Labels down one side of a view, each as near its own height as the ones above it allow: rows are (across, up, text, color)."""
    page = lambda z: v.y + (z - v.z0) * v.sz * v.k
    rows = sorted(rows, key=lambda r: -page(r[1]))
    tall = [(r[2].count("\n") + 1) * fs * 0.46 + gap for r in rows]
    top, low = top or v.y + v.h, low or v.y
    at, y = [], top
    for r, h in zip(rows, tall):
        y = min(y - h / 2, page(r[1]))
        at.append(y)
        y -= h / 2
    floor = low
    for i in range(len(rows) - 1, -1, -1):
        at[i] = max(at[i], floor + tall[i] / 2)
        floor = at[i] + tall[i] / 2
    for (x, z, s, c), y in zip(rows, at):
        v.lead(x, z, px, y, s, ha=ha, color=c, fs=fs, va="center")


def key(s, x, y):
    """What the colors and bodies of the borrowed parts mean."""
    s.text(x, y, "KEY", fs=7.4, bold=True)
    rows = ((t.C_PIPE_FRESH, "Blue circuit: fresh water"), (t.C_PIPE_RECYCLE, "Brown circuit: used, filtered and recycled"), (t.C_PIPE_WASTE, "Waste"), ("#FFD500", "hose, 5/8in, clamped on barbs"),
            ("#9AA0A6", "fitting, port, adapter"), ("#80808A", "BALL VALVE, red lever"), ("#B8B840", "3-WAY DIVERTER or sample valve"), ("#8A2BE2", "CHECK VALVE (CV)"), ("#55575E", "P-clip on its ply block or washers"),
            ("#D81B7A", "Circuit C cable"))
    for i, (c, q) in enumerate(rows, 1):
        s.ax.add_patch(S.plt.Rectangle((x, y - 1.4 - i * 4.6), 6, 2.8, fc=c, ec=C_OUT, lw=0.5, zorder=20))
        s.text(x + 8, y - i * 4.6, q, fs=6.2, va="center")


def pump_names(v, x, skip=(), over={}, upright=()):
    for name, z in [(q, cp.PSTACK[slot] + cp.PVB_H / 2) for q, slot in SHOWN.items()] + [("ACC-01", cp.ACC_Z0 + cp.ACC_BODY_H * 0.3)]:
        if v.z0 < z < v.z1 and name not in skip:
            v.text(x + over.get(name, 0), z, name, fs=7.4, bold=True, bg=True, rotation=90 if name in upright else 0)


def sheet1():
    parts, J = corridor()
    s = Sheet(1, "CORRIDOR PANEL — FRONT ELEVATION + PIPE ROUTING + SECTIONS", "ELEVATION 1:5.5 · SECTIONS 1:6", parts, J)
    k, w, y = 1 / 5.5, 61, 178
    left = cp.YD_FAR + 31
    halves = []
    for x, z0, z1, title in ((104, -10, 1240, "LOWER HALF"), (372, 1200, 2450, "UPPER HALF")):
        v = s.view(x, y, w, (z1 - z0) * k, k, left, z0, None, look="right")
        s.title(x + w / 2, y + (z1 - z0) * k + 9, f"FRONT ELEVATION, {title} (1:5.5)")
        s.text(x + w / 2, y + (z1 - z0) * k + 6.5, f"from the walkway, looking into the corridor (+X) · Z{z0 if z0 > 0 else 0}–{min(z1, 2390)}", fs=6.2, color=C_DIM, ha="center")
        v.see(past=4726, skip=("up-nf", "up-ff", "strap"), depth=420, fasteners=True)
        pump_names(v, cp.CTR_Y)
        halves.append(v)
    lo, up = halves
    pz = lambda q: cp._piz(q)
    column(lo, 94, [
        (cp.YD_FAR - 9, 640, "FAR SIDE SUPPORT\nBOARD (edge-on, on\nscrewed L-brackets)", PLYC),
        (1283, 860, "P-02 OUT: TO ACC-02 (skid),\ndown the far board to the\nunder-walkway ribbon", BROWN),
        (1296, 500, "P-01 OUT: hose down to ACC-01 IN\nthrough the slit in the far board", BLUE),
        (cp.DV01_CX and 1241, 236, "3W-DV-01, at the\ncorridor mouth", GOLD),
        (cp.CTR_Y + 40, 1010, "PUMP ×4, Shurflo 2088-554-144\n12V · 3.5 GPM open, off at 45 PSI\n½in-14 NPSM ports, 127mm across the tips", GREY),
        (1290, 1160, "DEEP-BOX FRAME: rear\nupright, 2in SHS", GREY),
        (1240, 45, "bottom frame rail; the rear\npanel stands on it", GREY)], ha="right")
    column(lo, 176, [
        (1075, cp.BV14_Z, "BV-14 (IBC-3 draw)", BROWN),
        (1149, cp.BV01_Z, "BV-01 (P-01 IN)\nFROM IBC-1 / IBC-2 (BLUE)", BLUE),
        (1080, cp.BV03_Z, "BV-03 (P-02 IN)\nFROM IBC-3 (BROWN)", BROWN),
        (cp.YD_NEAR + 9, 780, "NEAR SIDE SUPPORT\nBOARD (edge-on)", PLYC),
        (cp.CTR_Y - 60, 470, f"ACC-01: 0.75L ACCUM.\n{fmt_dia(127)} × {fmt_mm(t.ACC_BODY_H + 26)}, held by a\nband clamp through two\n{fmt_num(cp.ACC_SHIRT_SLOTS[0][1] - cp.ACC_SHIRT_SLOTS[0][0])} × {fmt_mm(t.ACC_SLOT_H)} slots in the shirt", BLUE),
        (1152, 235, "DV-01 WASTE to the\nIBC-4 merge", WASTE),
        (1152, 200, "ACC-01 OUT: TO SPRAY BAR\nand TAP-01, under-walkway ribbon", BLUE),
        (1177, 150, "MOUTH SPINE (edge-on)", PLYC)])
    column(up, 368, [
        (cp.YD_FAR - 9, 1500, "FAR SIDE SUPPORT\nBOARD (edge-on)", PLYC),
        (1240, 1340, "BV-12 / BV-13 (Blue draws) and\nBV-16 / BV-17 (Blue fills):\nthe corridor-front valve station", BLUE),
        (1262, 1502, "P-05 OUT: TO X3 PORT,\n+X behind the panel", BROWN),
        (1270, 1902, "P-03 OUT: TO X4 PORT,\n+X behind the panel", WASTE),
        (1190, 2050, "12V DISTRIBUTION BLOCK (Cct C1)\non the rear panel's face,\ncables down the chase", CCT),
        (1225, 2150, f"REAR PANEL — {fmt_mm(D.E)} exterior ply\n{fmt_mm(cp.YW_CUT)} × {fmt_mm(cp.PH_CUT)}, face X={fmt_num(cp.BACK_X)}", PLYC),
        (1250, 2210, "X1 FILL: hose over\nthe rear panel", BLUE),
        (1290, 2255, f"DEEP-BOX FRAME, top\nZ={fmt_mm(t.IBC_FRAME_TOP_Z)}", GREY)], ha="right")
    column(up, 450, [
        (1110, 1425, "S-05 SWITCH BOX (P-05)", GREY),
        (1110, 1810, "S-03 SWITCH BOX (P-03)", GREY),
        (1085, cp.BV02_Z, "BV-02 (P-05 IN)\nFROM IBC-3 (BROWN)", BROWN),
        (1085, cp.BV07_Z, "BV-07 (P-03 IN)\nFROM IBC-4 (WASTE)", WASTE),
        (1085, 1640, "BV-15 (IBC-4 draw)", WASTE),
        (1080, 1240, "P-05 suction, along the\nnear-upper board", BROWN),
        (cp.YD_NEAR + 9, 1560, "NEAR SIDE SUPPORT\nBOARD (edge-on)", PLYC),
        (1181, 1620, f"PUMP SHIRT — {fmt_mm(D.E)} exterior ply\n{fmt_mm(cp.YW_CUT)} × {fmt_mm(t.CPANEL_SHIRT_H)}, face X={fmt_num(cp.SHIRT_X)}\n(pumps + ACC-01 mount to it)", PLYC)])
    lo.dv(16, t.CPANEL_Z0, 1240, f"{fmt_mm(cp.PH_CUT)} REAR PANEL →", ref=(1262, 1262))
    lo.dv(24, cp.SHIRT_Z0, 1240, f"{fmt_mm(t.CPANEL_SHIRT_H)} SHIRT →", ref=(1262, 1262))
    up.dv(288, 1200, t.CPANEL_Z1, f"→ Z{fmt_num(t.CPANEL_Z1)}", ref=(1262, 1262))
    up.dv(296, 1200, t.CPANEL_SHIRT_Z1, f"→ Z{fmt_num(t.CPANEL_SHIRT_Z1)}", ref=(1262, 1262))
    up.dv(536, cp.PSTACK["P-05"], cp.PSTACK["P-05"] + cp.PVB_H, fmt_mm(cp.PVB_H), ref=(1130, 1130), right=True)
    lo.dh(cp.YD_NEAR, cp.YD_FAR, y - 13, f"{fmt_num(t.CORRIDOR_W)}mm CORRIDOR", ref=0, above=False)
    lo.dh(D.YN, D.YB, y - 6, f"{fmt_mm(cp.YW_CUT)} BOARDS", ref=t.CPANEL_Z0, above=False)
    tips = (cp.CTR_Y - cp.PUMP_YD_SPAN / 2, cp.CTR_Y + cp.PUMP_YD_SPAN / 2)
    up.dh(*tips, y - 6, f"{fmt_mm(cp.PUMP_YD_SPAN)} PORT TIPS", ref=pz("P-05"), above=False)
    up.dh(cp.SB_RISER_YD_NEAR, tips[0], y - 13, f"≈{round(tips[0] - cp.SB_RISER_YD_NEAR)}mm", ref=pz("P-05"), above=False)
    k, y = 1 / 6, 92
    for x, wide, z, names in ((60, 160, 700, [(5003, cp.CTR_Y, "P-01", 7)]), (300, 190, 1590, [])):
        v = s.view(x, y, wide, 53, k, 4650, 1022, f"PLAN SECTION AT Z{z} (1:6), LOOKING DOWN", look="top")
        v.see(past=z, depth=300, fasteners=False, faint=True)
        v.cut(z)
        for a, b, q, f in names:
            v.text(a, b, q, fs=f, bg=True)
        for a, b, py, q, ha in ((4760, 1307, 50, "far board" if z < 1000 else "far-upper board", "right"), (4760, 1055, 6, "near board" if z < 1000 else "near-upper board", "right")):
            v.lead(a, b, x - 4, y + py, q, ha=ha, color=PLYC, fs=6)
        front = cp.PXC - cp.PVB_R
        if z < 1000:
            v.lead(cp.SHIRT_X + 9, 1110, x + 86, y - 5, "PUMP SHIRT", color=PLYC, fs=6)
            v.lead(cp.BACK_X + 9, 1235, x + 98, y + 46, "REAR PANEL", color=PLYC, fs=6)
            v.dh(front, cp.SHIRT_X, y - 4, fmt_mm(cp.SHIRT_X - front), ref=1150, above=False)
        else:
            v.lead(5105, 1110, x + 86, y - 5, "SPACER BLOCK, 2 plies", color=PLYC, fs=6)
            v.lead(5300, 1215, x + 122, y + 9, "DRAIN-RISER UPPER SPINE", color=PLYC, fs=6)
    v.lead(5480, 1128, x + 168, y + 2, "LOWER SPINE", color=PLYC, fs=6)
    s.notes(["CORRIDOR PLUMBING PANEL — IBC PLUMBING CORRIDOR:",
             f"1. Rear panel: {fmt_mm(D.E)} exterior ply, {fmt_mm(cp.YW_CUT)} × {fmt_mm(cp.PH_CUT)}, recessed between the deep-box frame's rear uprights — front face X={fmt_num(cp.BACK_X)}, Yd={fmt_num(D.YN)}–{fmt_num(D.YB)}, Z={fmt_num(t.CPANEL_Z0)}–{fmt_num(t.CPANEL_Z1)} AFF; screwed to the frame's six angle brackets. Both bottom corners cut {fmt_mm(t.CPANEL_CORNER_CUT)} × 45°, clear of the frame's welds.",
             f"2. Pump shirt: {fmt_mm(D.E)} exterior ply, {fmt_mm(cp.YW_CUT)} × {fmt_mm(t.CPANEL_SHIRT_H)}, front face X={fmt_num(cp.SHIRT_X)}, Z={fmt_num(cp.SHIRT_Z0)}–{fmt_num(t.CPANEL_SHIRT_Z1)}; tied to the rear panel by {cp.SHIRT_CLEAT_PLIES}-ply spacer blocks ({fmt_mm(cp.BACK_X - cp.SHIRT_X - D.E)} cable chase), two #8 × 1-1/4in screws into each face. Its top stops under Fan A's baffle duct.",
             f"3. Equipment hangs toward the walkway (−X): pump axis X={fmt_num(cp.PXC)}, body front X={fmt_num(cp.PXC - cp.PVB_R)} ({fmt_mm(cp.SHIRT_X - cp.PXC + cp.PVB_R)} proud of the shirt). The Cct C1 12V distribution block sits on the rear panel face above the shirt; its bus and pump taps run down the chase.",
             "4. SINGLE vertical pump column, 4 transfer pumps upright and in line (bottom→top): ACC-01, P-01 (Blue supply), P-02 (Brown recycle), P-05 (Brown drain), P-03 (Waste drain).",
             "5. ACC-01: 0.75L bladder accumulator on the Blue supply, a dead-leg below P-01.",
             "6. Each pump port and each ACC-01 port takes a swivel elbow with a hose barb, and a 5/8in hose to its pipe or valve: the INs (−Yd) on the near side, the OUTs (+Yd) on the far side. The suction risers share the near lane at different X depths, so full routes are on Spine Views A/B."],
            ["7. BV-01 (P-01 suction), BV-02 (P-05 suction), BV-03 (P-02 suction), BV-07 (P-03 suction) — manual ball valves.",
             "8. P-02 pulls IBC-3 (Brown buffer) and discharges to ACC-02 (recycle-spray damper on the pinhole-wall skid) → BV-05 → spray bar.",
             "9. The tray-drain skid (P-04 · SV-02 · DV-02) is on the PINHOLE WALL panel, not here.",
             "10. Side support boards (edge-on here) carry the suction/discharge risers and the S-05 / S-03 drain-pump switch boxes; each stands on four 1-1/4×1-1/4×3/16in L-brackets, M6 × 20 flat heads into tee-nuts seated from the corridor face, two ¼in thread-cutting screws into the post.",
             "11. PIPE: 1/2in PVC Sch-40 pump runs (solvent-weld) + threaded adapters at the valves; a 5/8in clear PVC hose with a steel wire inside (yellow) at every pump, ACC-01, end-wall pipe and tote cap, a clamp on each barb, no bend tighter than 33mm. Pumps screw to the shirt through their built-in rubber feet (4 × Ø5).",
             f"12. Pump-base Z (AFF): ACC-01 {cp.ACC_Z0} · P-01 {cp.PSTACK['P-01']} · P-02 {cp.PSTACK['P-04']} · P-05 {cp.PSTACK['P-05']} · P-03 {cp.PSTACK['P-03']}.",
             "13. Seen from the walkway the pinhole wall is on the right: IN ports right, OUT ports left."])
    return s


def spine(n, side):
    near = side == "a"
    parts, J = corridor()
    face = "−Yd INTAKE FACE (suctions · waste · fills)" if near else "+Yd DISCHARGE FACE (pump discharges)"
    s = Sheet(n, f"CORRIDOR PANEL, SPINE VIEW {side.upper()} · {face}", "SIDE ELEVATION 1:7.5", parts, J)
    k, y, z0 = 1 / 7.5, 85, -60
    wide, x = 1420, 178
    x0 = 4560 if near else 4560 + wide
    v = s.view(x, y, wide * k, 2480 * k, k, x0, z0, f"SPINE VIEW {side.upper()} (1:7.5): THE CORRIDOR FROM ITS {'NEAR' if near else 'FAR'} SIDE", look="far" if near else "near")
    gone = ("board-near", "brk-near", "SP1") if near else ("board-far", "brk-far")
    v.see(skip=("up-", "rail-", *(("spine-low",) if near else ()), *gone), past=cp.YD_NEAR if near else cp.YD_FAR, fasteners=False)
    v.rect(4560, -36, 5933 - 4560, 36, fc="#D8D4CC", hatch="////", lw=0.6, zorder=1)
    v.rect(t.C_LEN, 0, t.END_WALL_T, t.C_HGT, fc="#D8D4CC", hatch="\\\\\\\\", lw=0.6, zorder=1)
    v.line([4560, t.C_LEN], [t.C_HGT] * 2, color="#777777", ls=(0, (6, 4)))
    v.hidden(*("up-n" if near else "up-f",), color="#808890")
    v.hidden(*("board-near" if near else "board-far",), color=PLYC, lw=0.8)
    (a, b), (c, d) = cp.LOW_SPINE_X, cp.LOW_SPINE_Z
    if near:
        v.rect(a, c, b - a, d - c, fc="#C8A060", ec=PLYC, lw=1.0, alpha=0.35, zorder=8)
    pump_names(v, cp.PXC, **{} if near else dict(skip=("P-01", "ACC-01"), over={"P-05": 14, "P-03": 32, "P-02": 32}, upright=("P-03", "P-02")))   # View B: a riser or a hose covers the middle of these
    L, R = (x - 6, x + wide * k + 8)
    away, inner = (L, R) if near else (R, L)                 # page side of the walkway, and of the end wall
    ha = {L: "right", R: "left"}
    mx, _, mz = cp.MERGE4
    chk = {q.key: q for q in s.parts}
    mid = lambda name: [(p + q) / 2 for p, q in zip(*K.bounds(chk[name].solid))]
    P = lambda name, *r: (mid(name)[0], mid(name)[2], *r)
    if near:
        rows_w = [P("BV-01 (P-01 suction)", "BV-01 (P-01 suction)", BLUE), P("BV-03 (P-02 suction)", "BV-03 (P-02 suction)", BROWN), P("BV-02 (P-05 suction)", "BV-02 (P-05 suction)", BROWN),
                  P("BV-07 (P-03 suction)", "BV-07 (P-03 suction)", WASTE), P("BV-14 (IBC-3 draw)", "BV-14 (IBC-3 draw)", BROWN), P("BV-15 (IBC-4 draw)", "BV-15 (IBC-4 draw)", WASTE),
                  P("IBC-3 draw tee (P-02 / P-05) run", "IBC-3 draw tee (dip tube via BV-14)\n→ P-02 (up) · P-05 (+X, shirt riser)", BROWN), (4760, 235, "DV-01 WASTE → merge (the pH-gated 3W-DV-01\nstands behind the mouth spine)", WASTE),
                  (4640, cp.RIBBON_Z, "UNDER-WALKWAY RIBBON: from SV-01 (filtered)\nand from DV-02 (skid) waste", BROWN), (4690, cp.MOUTH_BLUE_Z, "Blue supply → spray bar / TAP-01", BLUE),
                  P("X1 fill tee run", "X1 FILL TEE, and the BLUE DRAW TEE\nbelow it (BV-12 / BV-13 above)", BLUE), P("BV-16 (IBC-1 fill)", "BV-16 (IBC-1 fill) ·\nBV-17 (IBC-2 fill)", BLUE),
                  (cp.PXC - 53, cp.PSTACK["P-03"] + 200, "PUMP COLUMN + ACC-01\n(P-01/P-02/P-05/P-03, as on\nthe front elevation)", GREY), (4760, 2040, "FAR-UPPER SUPPORT BOARD", PLYC),
                  (4900, 1950, "near side boards, taken off\n(dashed)", PLYC)]
        rows_e = [(cp.X1_CV_X, 1822, "X1 one-way valve CV-1", PURPLE), (5400, 1600, f"DRAIN-RISER UPPER SPINE\n18mm ply, teed perpendicular off the rear panel\nX={fmt_num(cp.SPINE_X0)}–{fmt_num(cp.SPINE_X_END)}, Z={fmt_num(cp.SPINE_Z0)}–{fmt_num(cp.SPINE_Z1)}, tab by the panel to Z{fmt_num(cp.X1_TAB_Z1)};\nX1 / X3 / X4 P-clip to its far face", PLYC),
                  (b - 40, 1000, f"DRAIN-RISER LOWER SPINE (see-through here)\n18mm ply on the near side of the risers, cleated\nto the rear panel — X={fmt_num(a)}–{fmt_num(b)}, Z={fmt_num(c)}–{fmt_num(d)}", PLYC),
                  (mx, 700, "waste riser: merge → IBC-4 top cap,\nhose in under the cage rail", WASTE), (cp.IBC4_DRAW_X, 1300, "IBC-4 draw riser, from the hose off\nthe cap → BV-15 → BV-07 → P-03", WASTE),
                  (mx, mz, "IBC-4 MERGE TEE (DV-01 + DV-02 waste,\none-way legs: CV-2 / CV-3)", WASTE), P("CV-2 (DV-01 reject, one-way into the IBC-4 merge)", "CV-2", PURPLE), P("CV-3 (DV-02 waste, one-way into the IBC-4 merge)", "CV-3", PURPLE),
                  (5293, 420, "dip tubes stand in the totes\nbeyond (totes left out)", GREY), (5840, 1900, "RECESS BOX in the end wall for\nthe X1, X3 and X4 ports", GREY)]
    else:
        rows_w = [P("BV-12 (IBC-1 draw)", "BV-12 (IBC-1 draw)", BLUE), P("BV-13 (IBC-2 draw)", "BV-13 (IBC-2 draw)", BLUE), P("BV-16 (IBC-1 fill)", "BV-16 (IBC-1 fill)", BLUE), P("BV-17 (IBC-2 fill)", "BV-17 (IBC-2 fill)", BLUE),
                  P("X1 fill tee run", "X1 fill tee", BLUE), P("Blue draw tee run", "BLUE DRAW TEE → P-01 suction", BLUE), P("3W-DV-01 body", "3W-DV-01, at the corridor mouth", GOLD),
                  (cp.DV01_RECYCLE_X, 760, "DV-01 RECYCLE → IBC-3 top cap (Brown buffer),\nhose in under the cage rail", BROWN), (4900, 560, "P-02 discharge → ACC-02 (skid),\nunder-walkway ribbon", BROWN), (5003, 660, "P-01 → ACC-01 IN", BLUE),
                  (cp.PXC - 38, cp.PSTACK["P-01"] + 130, "P-01", GREY), (cp.PXC - 45, cp.ACC_Z0 + 60, "ACC-01", GREY),
                  (4800, 2210, "far side boards, taken off\n(dashed)", PLYC), (4640, cp.RIBBON_Z, "UNDER-WALKWAY RIBBON", BROWN)]
        rows_e = [(5500, 1502, "P-05 → X3 (Brown), along the spine's far face", BROWN), (5500, 1662, "P-03 → X4 (Waste), along\nthe spine's far face", WASTE), (5600, 1822, "X1 FILL, from the end wall to the valve station", BLUE),
                  (cp.X1_CV_X, 1840, "X1 one-way valve CV-1, in the\nspine's top notch", PURPLE), (5400, 1600, f"DRAIN-RISER UPPER SPINE\n18mm ply, X={fmt_num(cp.SPINE_X0)}–{fmt_num(cp.SPINE_X_END)}, Z={fmt_num(cp.SPINE_Z0)}–{fmt_num(cp.SPINE_Z1)}, tab by the panel to Z{fmt_num(cp.X1_TAB_Z1)}", PLYC),
                  (b - 60, 900, f"DRAIN-RISER LOWER SPINE\nX={fmt_num(a)}–{fmt_num(b)}, Z={fmt_num(c)}–{fmt_num(d)}; the IBC-4 draw\nand waste risers P-clip flush to this face", PLYC), (mx, mz, "IBC-4 MERGE TEE", WASTE),
                  (5293, 195, "dip tubes stand in the totes\nbeyond (totes left out)", GREY), (5860, 1420, "RECESS BOX in the end wall", GREY)]
    rows_e += [(cp.BACK_X + 9, 2000, f"18mm REAR PANEL (edge-on), X={fmt_num(cp.BACK_X)}–{fmt_num(cp.BACK_X + D.E)}\nZ={fmt_num(t.CPANEL_Z0)}–{fmt_num(t.CPANEL_Z1)}", PLYC),
               (cp.SHIRT_X + 9, 1220, "18mm PUMP-MOUNT SHIRT", PLYC), (cp.SHIRT_X + 36, cp.SHIRT_CLEAT_Z[1] + 60, "6× SPACER BLOCKS across the\n36mm chase", PLYC)]
    column(v, away, rows_w, ha=ha[away])
    column(v, inner, rows_e, ha=ha[inner])
    for name, q in (("X1", "X1 fill"), ("X3", "X3 Brown drain"), ("X4", "X4 Waste drain")):
        v.text(5872, mid(f"{q} dust cap")[2] + 58, name, bg=True, fs=7, bold=True, color={"X1": BLUE, "X3": BROWN, "X4": WASTE}[name])
    v.text(5913, 2170, f"SEALED END WALL (X={fmt_num(t.C_LEN)})", rotation=90, fs=6.2, bg=True, color=C_DIM)
    v.text(5380, -18, "CONTAINER FLOOR", fs=6.2, bg=True, color=C_DIM)
    v.text(5650, t.C_HGT + 16, f"CEILING (Z={fmt_num(t.C_HGT)})", fs=6.2, color=C_DIM)
    v.dh(cp.BACK_X, cp.SPINE_X_END, y - 7, f"{fmt_num(cp.SPINE_X_END - cp.BACK_X)}mm spine depth", ref=(0, cp.SPINE_Z0), above=False)
    v.dh(cp.SHIRT_X + D.E, cp.BACK_X, y - 7, f"{fmt_mm(cp.BACK_X - cp.SHIRT_X - D.E)} chase", ref=cp.SHIRT_Z0, above=False)
    key(s, 14, y + 58)
    zs = {q: fmt_num(mid(f"{r} dust cap")[2]) for q, r in (("X1", "X1 fill"), ("X3", "X3 Brown drain"), ("X4", "X4 Waste drain"))}
    s.notes(["CORRIDOR PLUMBING PANEL — SPINE SIDE VIEW (looking along Yd):",
             "Pump discharges, the DV-01 recycle + the IBC-2 fill are on Spine View B (+Yd face)." if near else "Suctions, waste legs, fills + merge are on Spine View A (−Yd face).",
             f"1. Pumps + ACC-01 mount on the FRONT (−X) of the rear panel, screwed through their built-in rubber feet (4 × Ø5) to a {fmt_mm(D.E)} pump-mount shirt that backs the bodies (X={fmt_num(cp.SHIRT_X)}–{fmt_num(cp.SHIRT_X + D.E)}, Z={fmt_num(cp.SHIRT_Z0)}–{fmt_num(t.CPANEL_SHIRT_Z1)}).",
             f"2. A {fmt_mm(cp.BACK_X - cp.SHIRT_X - D.E)} chase gap separates the shirt back (X={fmt_num(cp.SHIRT_X + D.E)}) and the rear-panel front (X={fmt_num(cp.BACK_X)}); six ply spacer blocks bridge it.",
             f"3. The drain-riser spine is two 18mm ply pieces behind the rear panel in the rear corridor: the upper fin teed perpendicular off it, and the lower board on the near side of the risers. Six ply cleats ({fmt_num(cp.SPINE_CLEAT_W)} × 18 × {fmt_mm(cp.SPINE_CLEAT_H)}; 3 upper, 2 lower, 1 mouth spine) tie the spine boards to the panel, each on 2× #8 × 2in through the panel and 2× #8 × 1-1/4in through the spine, staggered in Z.",
             "4. View A (−Yd intake face): the four pump suctions (BV-01/03/02/07), the IBC-4 draw riser up the spine (BV-15 on its wrap), DV-01 + DV-02 waste → IBC-4 merge, the IBC-1 fill and the Blue supply trunk.",
             f"5. View B (+Yd discharge face): P-05 → X3 (Z={zs['X3']}) and P-03 → X4 (Z={zs['X4']}) along the spine to the end-wall ports, P-01 → ACC-01, P-02 → ACC-02 (skid), and the DV-01 recycle → IBC-3 (Brown buffer)."],
            ["NOTES, CONTINUED",
             f"6. IBC-4 merge tee, low at the foot of the spine (Z{fmt_num(mz)}, on the DV-01 lane): DV-01 waste runs straight into its branch through CV-2, DV-02 waste (from the skid, under the walkway) rises into its bottom through CV-3, so one leg cannot back-feed the other; ONE riser climbs from it to IBC-4.",
             "7. Circuit C1 (15A, pole 1 of the 2-pole EP master pump switch) feeds the four corridor pumps from the distribution block on the rear panel's front face (above the pump shirt); they run one at a time by valve selection. The tray-drain P-04 (pinhole skid) has its own fuse on Cct C2, pole 2 of the switch.",
             f"8. Spine riser X-lanes: IBC-4 draw {fmt_num(cp.IBC4_DRAW_X)}, waste merge + riser {fmt_num(mx)}, X1 station drop {fmt_num(cp.STN_X['X1 drop'])}. End-wall ports: X1 fill Z{zs['X1']}, X3 Z{zs['X3']}, X4 Z{zs['X4']}.",
             "9. X1 fill runs 2in DC camlock → CV-1 → over the rear frame rail → the corridor-front valve station → fill tee → BV-16 (IBC-1) / BV-17 (IBC-2) → both Blue top caps. Every cap takes two hoses on threaded elbows: the lower totes' run in between bottle top and cage rail, the upper totes' between their cage rail and the frame's top rail.",
             "10. PIPE: 1/2in PVC Sch-40, threaded at the valves; yellow hoses at pumps, ACC-01, ports and caps. The IBC-4 draw riser and the waste riser P-clip flush (tabs on nylon washers) to the lower spine; the X3 / X4 lines to the upper spine's far face.",
             "11. The side boards nearest the viewer and the frame's uprights are drawn dashed. The totes are left out: the dip tubes and cap runs beyond the corridor are seen in their places."])
    return s


def sheet2():
    parts, J = skid()
    s = Sheet(2, "PINHOLE WALL PANEL — WALL ELEVATION (X × Z) + FILTER TRAIN ROUTING", "WALL ELEVATION 1:7.5 · DETAIL 1:1.25", parts, J)
    k, x, y, x0, z0 = 1 / 7.5, 84, 88, 4700, 0
    w = (4700 - 2700) * k
    v = s.view(x, y, w, 2400 * k, k, x0, z0, "WALL ELEVATION — PINHOLE WALL PLUMBING PANEL (1:7.5)\nfrom inside the container", look="near")
    v.see(past=330, fasteners=False, skip=("Spray-bar", "Blue supply", "BV-05", "3W-BV-05"))
    v.line([2700, 4700], [0, 0], lw=1.2)
    f = {n: q for n, q in ((1, t.PWP_FILTER_X1), (2, t.PWP_FILTER_X2), (3, t.PWP_FILTER_X3))}
    for n, q in ((1, "5µm\nSEDIMENT"), (2, "KDF-55"), (3, "CARBON\n(GAC)")):
        v.text(f[n], 2040, f"F-0{n}", fs=8, bold=True, bg=True)
        v.text(f[n], 1910, q, fs=6, bg=True)
    v.text(f[1], 1240, "P-04", fs=7, bold=True, bg=True)
    v.text(t.PWP_ACC2_X, 1100, "ACC-02", fs=6.6, bold=True, bg=True)
    v.text(3050, 2050, f"{fmt_num(t.PWP_PANEL_X1 - t.PWP_PANEL_X0)} × {fmt_mm(t.PWP_PANEL_H)}\n18mm EXTERIOR PLY", color=PLYC, bg=True)
    v.line([t.PWP_JOINT_X] * 2, [t.PWP_PANEL_Z0, 1720], color=PLYC, lw=0.7, ls=(0, (6, 3)), zorder=3)
    L, R = x - 5, x + w + 6
    column(v, L, [
        (4104, 1900, "F-03 OUT → SV-01, hose\ndown the wall", BROWN), (4250, t.PWP_SV01_Z, "SV-01 — pH sample tap\n(filtered line, before DV-01)", GOLD), (4387, 700, "→ DV-01 (corridor mouth,\nunder-walkway ribbon)", BROWN),
        (4250, 1048, "DV-02 waste → IBC-4\n(ribbon, CV-3 at the merge)", WASTE), (4500, 400, "FROM P-02 (corridor,\nunder-walkway ribbon)", BROWN), (4500, cp.RIBBON_Z, "UNDER-WALKWAY RIBBON", BROWN), (4620, 2374, "Circuit C1 feed to the corridor", CCT)], ha="right", fs=6)
    column(v, R, [
        (f[1] - 60, 2281, f"HEAD Z={fmt_mm(t.PWP_FILTER_CAP_Z)} AFF (port line)", GREY), (f[1] - 60, 1760, f"Big Blue 4.5in×20in housing: {fmt_dia(t.BB_OD)}\nsump to Z{t.PWP_FILTER_BOT_Z}, head Z{t.PWP_FILTER_HEAD_Z}–{t.PWP_FILTER_TOP_Z}", GREY),
        (2830, 1530, "DV-02 feed → F-01 (recycle)", BROWN), (2850, t.PWP_GAUGE_Z, "PRESSURE GAUGE 0–60 PSI:\nchange F-01 at 12 PSI", GREY), (3196, 560, "Tray sump → P-04 suction", BROWN), (f[1] - 30, 1200, "P-04 Shurflo 2088, 12V · 3.5 GPM\nopen, off at 45 PSI (tray-drain pump)", GREY),
        (3240, t.SOLAR_REST_RAIL_Z[1], "SOLAR REST RAILS (2×4), for\nthe stowed panels", PLYC), (2790, 240, "ply left edge X2780, bottom Z200", PLYC), (2790, t.SUMP_SUCTION_WALL_RUN_Z, f"FROM TRAY SUMP\n(along the wall at Z{t.SUMP_SUCTION_WALL_RUN_Z})", BROWN),
        (2860, 998, "ACC-02 → BV-05 spray selector", BROWN), (2799, 1850, "Circuit C2 cable to P-04", CCT), (3000, 55, "BLUE TRUNK, on wall clips,\nto BV-05 and TAP-01", BLUE)], fs=6)
    v.lead(f[2], t.PWP_SV02_Z, x + 140, y + 200, "SV-02 (pH sample)", color=GOLD, bbox=dict(fc="white", ec="none", pad=0.6))
    v.lead(f[3], t.PWP_DV02_Z, x + 62, y + 200, "3W-DV-02", color=GOLD, bbox=dict(fc="white", ec="none", pad=0.6))
    v.dh(t.PWP_PANEL_X0, t.PWP_PANEL_X1, y - 8, fmt_mm(t.PWP_PANEL_X1 - t.PWP_PANEL_X0), ref=t.PWP_PANEL_Z0, above=False)
    v.dv(14, t.PWP_PANEL_Z0, t.PWP_PANEL_Z0 + t.PWP_PANEL_H, fmt_mm(t.PWP_PANEL_H), ref=4520)
    v.dh(f[1], f[2], y + 2400 * k, fmt_mm(t.PWP_FILTER_PITCH), ref=2329)
    v.dh(f[2], f[3], y + 2400 * k, fmt_mm(t.PWP_FILTER_PITCH), ref=2329)
    kd = 1 / 1.25
    dx, dy = 440, 270
    q = s.view(dx, dy, 100, 116, kd, -6, 2208, "HOUSING MOUNT (1:1.25)\nsection through a bracket screw", look="left")
    q.see(["Filter F1 cap", "Filter F1 sump"], fasteners=False, faint=True, zorder=1)
    q.cut(f[1] - D.EAR_SCREW_X, ["back", "standoff", "ear"])
    q.text(9, 2216, "18mm\nply", fs=6, bg=True, color=PLYC)
    q.text(90, 2225, f"{fmt_dia(t.BB_OD)}\nsump", fs=6.4, bg=True)
    q.text(90, 2285, "head", fs=6.4, bg=True)
    c = t.PWP_FILTER_CAP_Z
    nut = CATALOG["98965A320"]
    q.lead(30, c + 2, dx + 34, dy + 112, f"M6 × {fmt_mm(t.FILTER_SCREW_L)} pan head + {fmt_dia(18)} washer into a back-face\nM6 tee-nut", fs=6, bbox=dict(fc="white", ec="none", pad=0.6))
    q.lead(1, c - nut["flange_d"] / 2 + 1, dx - 4, dy + 38, f"flange counterbored\n{fmt_dia(t.TEENUT_M6_CBORE_D)} × {fmt_mm(t.TEENUT_M6_CBORE_DEPTH)}, flush;\nscrew tip {fmt_mm(t.FILTER_SCREW_TIP_IN)}\ninside the ply", ha="right", fs=6)
    q.lead(27, c - 25, dx + 22, dy + 22, f"{fmt_mm(t.FILTER_STANDOFF_T)} ply\nstandoff", fs=6, color=PLYC, bbox=dict(fc="white", ec="none", pad=0.6))
    q.lead(41, c - 16, dx + 44, dy + 32, "FM25W-KIT bracket ear", fs=6, bbox=dict(fc="white", ec="none", pad=0.6))
    q.dh(D.E, D.E + t.FILTER_WRENCH_GAP, dy - 5, f"{fmt_mm(t.FILTER_WRENCH_GAP)} wrench gap", ref=2212, above=False)
    key(s, 446, 232)
    s.notes(["PINHOLE WALL FILTER SKID — TRAY-DRAIN RECYCLE + FILTER TRAIN:",
             f"1. Wide 18mm exterior-ply backing board on the pinhole wall (Yd0), X={t.PWP_PANEL_X0}–{t.PWP_PANEL_X1}, Z={t.PWP_PANEL_Z0}–{fmt_mm(t.PWP_PANEL_Z0 + t.PWP_PANEL_H)} AFF (extended down so the low runs clip to the ply). It is cut as two pieces, butt-jointed at X{fmt_num(t.PWP_JOINT_X)}, and hung on {len(t.PWP_STUD_X) * len(t.PWP_STUD_Z)}× M6 × {fmt_num(t.WALL_STUD_L)} weld studs on the wall's inner flats ({fmt_dia(t.WALL_STUD_HOLE_D)} holes, {fmt_dia(t.WALL_STUD_WASHER_OD)} washer + nyloc nut, rows at Z{'/'.join(str(z) for z in t.PWP_STUD_Z)}), drilled after the flats are measured.",
             "2. Tray-drain skid row UNDER the filters: P-04 (tray-sump pump) → SV-02 (pH sample) → 3W-DV-02, on the row line Z≈1312.",
             "3. HORIZONTAL filter bank high on the wall: F-01 (5µm sediment) → F-02 (KDF-55) → F-03 (carbon/GAC); Big Blue 4.5in×20in housings.",
             "4. DV-02 recycle branch feeds F-01; its waste branch drops down the wall to the under-walkway ribbon → corridor → CV-3 → the IBC-4 merge tee.",
             "5. SV-01: pH sample tap on the filtered line, RAISED beside F-03 (Z≈1610), before DV-01."],
            ["6. 3W-DV-01 is at the corridor mouth (off this wall): the filtered line drops down the wall from SV-01 to the under-walkway ribbon and splits there, pH-gated to recycle (IBC-3) or Waste (IBC-4).",
             f"7. ACC-02 (recycle-spray pulsation damper, center-bottom) is fed from P-02 in the corridor and feeds BV-05 → the spray bar. It sits in a cradle block, held by a band clamp through a {fmt_num(t.ACC_CRADLE_SLOT_D)} × {fmt_mm(t.ACC_SLOT_H)} slot cut across the block {fmt_mm(t.ACC_CRADLE_SLOT_IN)} behind its face.",
             "8. Flow: sump → P-04 → SV-02 → DV-02 → F-01 → F-02 → F-03 → SV-01 → DV-01.",
             f"9. Filters at {fmt_mm(t.PWP_FILTER_PITCH)} centers (X{f[1]}/{f[2]}/{f[3]}); heads Z≈{round(t.PWP_FILTER_CAP_Z)}, sump bottoms Z≈{t.PWP_FILTER_BOT_Z} AFF (4.5×20).",
             f"10. PIPE: 1in PVC Sch-40 between the filters, ½in elsewhere, 5/8in hose (yellow) at P-04, F-01, F-03, SV-01 and ACC-02; housings in FM25W-KIT brackets, machine-screwed to the ply (detail). Every pipe clips to the ply on an {fmt_mm(cp.CLIP_SHIM)} offcut block, incl. the Z{t.SUMP_SUCTION_WALL_RUN_Z} tray-suction run and the three corridor drops (SV-01→DV-01, DV-02 waste, P-02→ACC-02) on the extended board. Each block is glued and held by one #8 flat-head from the ply's back, driven before the board is hung (Support Detail Sheet 2, Detail C)."])
    return s


SHEETS = {"panel-layout.png": sheet1, "pinhole-panel.png": sheet2, "panel-spine-view-a.png": lambda: spine(3, "a"), "panel-spine-view-b.png": lambda: spine(4, "b")}
