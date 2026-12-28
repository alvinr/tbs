# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""walkway_sheets_i.py — the four pump-run support boards: elevations, mounting details and the P-clip setting-out. The boards, their
brackets and screws come from waterpanel_def.py; pipes, valves, clips and switches are the 3D model's. Every board is seen from the
corridor, the face the clips are screwed to, so on the near boards X runs right to left."""
import functools

import corridor_at as cp
import ibc_def as I
import kernel as K
import sheet as S
import tbs_constants as t
import walkway_notes as N
import water_parts as WL
import waterpanel_def as WP
import water_clips_def as WC
from part import CATALOG, PLY, ST, Joint, Part, build as drilled
from tbs_constants import C_DIM, C_OUT, C_PIPE_FRESH, C_PIPE_RECYCLE, C_PIPE_WASTE
from tbs_drawing import fmt_in, fmt_mm, fmt_num, fmt_stock

ORDER = ("far", "far-upper", "near", "near-upper")
FLUID = {"blue": C_PIPE_FRESH, "brown": C_PIPE_RECYCLE, "waste": C_PIPE_WASTE}
BOX = dict(bbox=dict(fc="white", ec="none", pad=1))
CLAMP = t.LC_3225T27
PLY_INK = "#8A6420"
S.HATCH.setdefault("EPDM", "xxxx")
VALVES = {"near": ("BV-14", "BV-01", "BV-03"), "near-upper": ("BV-02", "BV-15", "BV-07"), "far-upper": ("BV-12", "BV-13", "BV-16", "BV-17"), "far": ()}
SKIP = ("Pump", "ACC", "Cct", "Mouth", "Drain", "X4", "X3")


class Sheet(S.Sheet):
    SHEETS, TITLE, DOC = 3, "PUMP-RUN SUPPORT DETAIL", "TBS-001 · IBC Plumbing Corridor · #29"


def clips(b):
    return b["clips"] + b["extra_clips"] + b["run_clips"] + b["valve_clips"]


@functools.lru_cache(1)
def corridor():
    """The defined boards with their brackets and screws, and what the corridor carries on them."""
    P, J = WP.corridor()
    keep = lambda key: key.startswith(("board-", "brk-"))
    P = [p for p in P if keep(p.key)]
    return P, [j for j in J if any(keep(k) for k in j.through)], WL.corridor_fit()


def fitted(b):
    """The pipes, valves, clips and switches in front of a board, near enough to belong to it."""
    f, d = b["face_yd"], b["ddir"]
    lo, hi = sorted((f, f + d * 130))
    out = []
    for p in corridor()[2]:
        a, c = K.bounds(p.solid)
        if a[1] > lo - 6 and c[1] < hi + 6 and c[0] > b["x"][0] and a[0] < b["x"][1] and c[2] > b["z"][0] and a[2] < b["z"][1] + 40 and not p.key.startswith(SKIP):
            out.append(p)
    return out


def board_view(s, b, x, y, k, low=8, high=14, side=10):
    """A board's window on the page with `side` mm of paper left and right. → (view, page X of a coordinate, page Y, +1 or -1 along the page)"""
    (x0, x1), (z0, z1) = b["x"], b["z"]
    look, dirn = ("far", 1) if b["ddir"] < 0 else ("near", -1)
    left = (x0 - side / k) if dirn > 0 else (x1 + side / k)
    v = s.view(x - side, y - low, (x1 - x0) * k + 2 * side, (z1 - z0) * k + low + high, k, left, z0 - low / k, look=look)
    X = (lambda q: x + (q - x0) * k) if dirn > 0 else (lambda q: x + (x1 - q) * k)
    return v, X, lambda q: y + (q - z0) * k, dirn


def spread(vals, gap):
    """The values pushed apart to at least `gap`, each group staying centered on its own."""
    groups = []
    for q in vals:
        groups.append([q])
        while len(groups) > 1:
            a, b = groups[-2], groups[-1]
            ca, cb = sum(a) / len(a), sum(b) / len(b)
            if cb - ca >= gap * (len(a) + len(b)) / 2:
                break
            groups[-2:] = [a + b]
    return [sum(g) / len(g) + gap * (i - (len(g) - 1) / 2) for g in groups for i in range(len(g))]


def head(s, title, sub):
    s.title(279, 411, title, fs=10.5)
    s.text(279, 408, sub, fs=6.8, ha="center", color=C_DIM)


def caption(s, x, y, b, line):
    s.title(x, y, f"{b['name'].upper()} BOARD")
    s.text(x, y - 1.6, line, fs=6.4, ha="center", color=C_DIM)


def sheet1():
    P, J, _ = corridor()
    s = Sheet(1, "Board elevations (" + " / ".join(N.BOARD[q]["name"] for q in ORDER) + ")", "1:4.4 · ALL BOARDS ONE SCALE", P, J)
    head(s, "PUMP-RUN SUPPORT BOARDS — BOARD ELEVATIONS", f"Face-on, seen from the corridor · {len(ORDER)} boards, each 18mm ply · X–Z · on the near boards X runs right to left")
    k, y = 1 / 4.4, 136
    for side, x in zip(ORDER, (36, 164, 296, 420)):
        b = N.BOARD[side]
        (x0, x1), (z0, z1) = b["x"], b["z"]
        v, X, Z, d = board_view(s, b, x, y, k)
        board = [p.key for p in P if p.key in (f"board-{side}",)]
        v.see(board, solids=[(p.solid, p.color) for p in fitted(b)])
        v.hidden(f"brk-{side}")
        for xb, xdir, bz in b["brackets"]:                   # the screw leg's end, standing in the gap beside the ply
            a = xb if xdir > 0 else xb - t.STEEL_ANGLE_T
            v.rect(a, bz - cp.SB_BRK_H / 2, t.STEEL_ANGLE_T, cp.SB_BRK_H, fc="#B8BCC4", lw=0.8, zorder=6)
        c = dict(fs=6, **BOX)
        lines, level = {}, {}
        for q in clips(b):
            row = lines.setdefault((q["line"], q["vertical"]), [])
            row.append(q)
        ups = sorted(((X(r[0]["x"]), name, r) for (name, vert), r in lines.items() if vert), key=lambda q: q[0])
        if side == "near-upper":
            low_riser = next(q for q in ups if q[1].startswith("BV-02"))
            ups.remove(low_riser)
            v.lead(low_riser[2][0]["x"] + 10, z0 + 38, X(low_riser[2][0]["x"] + 45), Z(z0 + 38), low_riser[1].replace(" (", "\n("), color=FLUID["brown"], ha="right", va="center", relpos=(1, 0.5), **c)
        for i, ((px, name, r), tx) in enumerate(zip(ups, spread([q[0] for q in ups], 15.5))):
            top = max(r, key=lambda q: q["z"])
            word = name.replace(" riser (", "\nriser\n(")
            v.lead(top["x"], min(top["z"] + 22, z1 - 4), tx, Z(z1) + (22 if i % 2 else 34), word.replace(" → ", " →\n"), color=FLUID[top["fluid"]], ha="center", va="bottom", relpos=(0.5, 0), **c)
        edge = x - 4
        for (name, vert), r in lines.items():
            if not vert:
                if side == "far-upper":
                    v.lead(x1 - 20, r[0]["z"] + 8, X(x1) + 2, Z(z1) + 16, name, color=FLUID[r[0]["fluid"]], ha="center", va="bottom", relpos=(0.5, 0), **c)
                    continue
                v.lead(max(q["x"] for q in r) + 6, r[0]["z"], edge - 4, Z(r[0]["z"]) + 3, name.replace(" ", "\n"), color=FLUID[r[0]["fluid"]], ha="right", va="center", relpos=(1, 0.5), **c)
        for tag in VALVES[side]:
            body = next((p for p in fitted(b) if p.key.startswith(tag) and "body block" in p.key), None)
            if body is None:
                continue
            lo, hi = K.bounds(body.solid)
            cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
            v.text(cx, lo[2] - (9 if tag == "BV-15" else 17), tag, fs=5.4, bg=True, bold=True)
        for a0, a1, c0, c1 in b["cutouts"]:
            covered = side == "near" and c0 <= z0
            beside = {"near-upper": 57, "near": -37}.get(side, 0) if a1 - a0 < c1 - c0 < 200 else 0      # a riser runs on below these
            v.text((a0 + a1) / 2 + beside, (c0 + 14 if covered or c0 <= z0 + 1 else c0 - 12) if c1 - c0 < 300 else (c0 + c1) / 2, f"{fmt_num(a1 - a0)}×{fmt_mm(c1 - c0)}", fs=5, color=C_OUT, bg=True,
                   rotation=0 if c1 - c0 < 300 else 90)
        right = x + (x1 - x0) * k
        v.dv(x - 24 if side in ("far-upper", "near-upper") else x - 14, z0, z1, fmt_mm(z1 - z0), ref=x0 if d > 0 else x1, right=False)
        ref = x1 if d > 0 else x0
        zs = [q["z"] for q in clips(b) if q["vertical"]]
        v.dv(right + (17 if side == "near-upper" else 9), min(zs), max(zs), fmt_mm(max(zs) - min(zs)) + " · clip rows", ref=ref)
        low = y - 8
        if side == "near-upper":
            for i, pump in enumerate(("P-05", "P-03")):
                zb = cp.DSW_Z0[pump]
                sw = f"S-{pump[2:]}"
                if pump == "P-05":
                    v.lead(cp.DSW_X + cp.DSW_W * 0.6, zb + t.DSW_BOX_H, X(x1 - 58), Z(zb + t.DSW_BOX_H + 100), f"{sw}\n({pump} drain switch)", ha="center", relpos=(1, 0.5), **c)
                else:
                    v.lead(cp.DSW_X, zb + t.DSW_BOX_H * 0.75, right + 14, Z(zb + t.DSW_BOX_H) + 12, f"{sw}\n({pump} drain\nswitch)", relpos=(0, 0.3), **c)
                v.dv(right + 9 + 16 * i, z0, zb, fmt_mm(zb - z0), ref=cp.DSW_X, fs=6)
            v.dh(x0, cp.DSW_X, low, fmt_mm(cp.DSW_X - x0), above=False, ref=z0, fs=6)
            v.dh(cp.DSW_X, cp.DSW_X + cp.DSW_W, low, fmt_mm(cp.DSW_W), above=False, ref=cp.DSW_Z0["P-05"], fs=6)
            low -= 8
        v.dh(x0, x1, low, fmt_mm(x1 - x0), above=False, ref=z0)
        ends = ("−X (walkway) →", "← +X (end wall)") if d < 0 else ("← −X (walkway)", "+X (end wall) →")
        s.text(x - 6 if d > 0 else right + 6, y - 4.5, ends[0], fs=5.6, ha="left" if d > 0 else "right", color=C_DIM, style="italic") if side != "near-upper" else None
        wall = "film-plane wall" if b["ddir"] < 0 else "walkway wall"
        caption(s, x + (x1 - x0) * k / 2, 106, b, f"{wall} · {len(b['brackets'])} L-brackets · {len(clips(b))} P-clips")
    s.notes(N.b1(), fs=6)
    return s


def clip_parts(b, c):
    """A cushioned loop clamp on its pipe, as the maker draws it: band, EPDM lining and a tab of two thicknesses on its spacer washer."""
    f, d = b["face_yd"], b["ddir"]
    T, ro, w, z = CLAMP["T"], CLAMP["H"] / 2, CLAMP["W"], c["z"] - CLAMP["W"] / 2
    hx, _ = cp.sb_clip_hole(c)
    gap = abs(c["pipe"] - f) - ro                            # between the board and the tab
    x, y = c["x"], c["pipe"]
    ring = lambda a, r: K.cut(K.rod((x, y, z), (0, 0, 1), a, w), K.rod((x, y, z - 1), (0, 0, 1), r, w + 2))
    tip = x + (1 if hx > x else -1) * (CLAMP["L"] - ro)
    tab = K.cut(K.box(min(x, tip), min(f + d * gap, f + d * (gap + 2 * T)), z, abs(tip - x), 2 * T, w), K.rod((x, y, z - 1), (0, 0, 1), ro - T, w + 2))
    out = [Part("clip-band", "Loop clamp band and tab", K.join(ring(ro, ro - T), tab), "steel", "pipe-support-clips", "#8A8E98", make="bought"),
           Part("clip-lining", "Loop clamp EPDM lining", ring(ro - T, CLAMP["ID"] / 2), "EPDM", "pipe-support-clips", "#4A4A52", make="bought"),
           Part("riser", "Ø21 riser", K.cut(K.rod((x, y, z - 30), (0, 0, 1), cp.RP, 90), K.rod((x, y, z - 31), (0, 0, 1), cp.RP - 2.5, 92)), None, "", C_PIPE_RECYCLE, make="context"),
           Part("clip-washer", "Nylon spacer washer", K.rod((hx, f, c["z"]), (0, d, 0), t.WASHER_90295A218["OD"] / 2, gap), "HDPE", "clip-spacer-washer", "#EDE8DA", make="bought")]
    t_len = CATALOG["90190A313"]["L"]
    J = Joint("P-clip screw", "90190A313", "pclip-screws", (hx, f + d * (gap + 2 * T), c["z"]), (0, -d, 0), ["clip-band", "clip-washer"], gap + 2 * T, f"board-{b['side']}", tap=t_len - gap - 2 * CLAMP["T"], hole=CLAMP["HOLE"])
    return out, J, gap


BLOCK_X, BLOCK_Z = {"ply": 4400, "wall": t.CONTAINER_FLAT_X}, 1200             # where the two typical blocks are cut


def block_details():
    """A clip on its block, on the filter board and on the bare wall, with what holds the block: the parts Details C and D cut."""
    out, J, h = [], [], CLAMP["HOLE_C"]
    for key, x in BLOCK_X.items():
        face, pipe = (cp.EQT, WC.pw.DROP_YD) if key == "ply" else (0, WC.water_routes.WALL_YD)
        P = WC.on_wall(f"{key} typical", x, BLOCK_Z, face, pipe, True)
        for i, p in enumerate(P):
            p.key = f"{key}-{'block' if 'shim' in p.name else 'clip' if p.name.endswith('typical') else 'nut' if 'nut' in p.name else 'stud'}"
        block = next(p for p in P if p.key == f"{key}-block")
        clip = next(p for p in P if p.key == f"{key}-clip")
        clip.solid = K.cut(clip.solid, K.rod((x, pipe, BLOCK_Z - 30), (0, 0, 1), cp.RP, 60))
        front = K.bounds(block.solid)[1][1]
        out += P + [Part(f"{key}-pipe", "Pipe", K.cut(K.rod((x, pipe, BLOCK_Z - 30), (0, 0, 1), cp.RP, 60), K.rod((x, pipe, BLOCK_Z - 31), (0, 0, 1), cp.RP - 2.8, 62)), None, "", C_PIPE_FRESH, make="context")]
        J.append(Joint("P-clip screw", "90190A313", "pclip-screws", (x + h, front + 2 * CLAMP["T"], BLOCK_Z), (0, -1, 0), [], 2 * CLAMP["T"], f"{key}-block", tap=CATALOG["90190A313"]["L"] - 2 * CLAMP["T"]))
        if key == "ply":
            out.append(Part("ply-board", "18mm ply", K.box(x - 50, 0, BLOCK_Z - 40, 110, cp.EQT, 80), "plywood", "", PLY))
            at, n, spec, L = block.held
            J.append(Joint("Clip block screw", spec, "wood-screw-8x2", (at[0], 0, at[2]), n, ["ply-board"], cp.EQT, hole=t.WS8_D + 0.3))
        else:
            a, w, dip = t.CONTAINER_CORR_VALLEY / 2, t.CONTAINER_CORR_WEB * 0.35, (t.CONTAINER_CORRUGATION_DEPTH - t.CONTAINER_WALL_SHEET_T) * 0.35
            top = [(x - a - w, -dip), (x - a, 0), (x + a, 0), (x + a + w, -dip)]
            out.append(Part("wall-sheet", "Container wall", K.prism(top + [(q, y - t.CONTAINER_WALL_SHEET_T) for q, y in reversed(top)], BLOCK_Z - 40, 80), "steel", "", ST, make="context"))
    return drilled(out, J)


def draw_block_details(s, P):
    e = dict(fs=6.2, **BOX)
    lay = dict(color="#8A6420", lw=0.7, zorder=14)
    for key, px, head in (("ply", 352, "DETAIL C — A CLIP'S BLOCK ON PLY"), ("wall", 478, "DETAIL D — ON THE CONTAINER WALL")):
        x, py = BLOCK_X[key], 128
        v = s.view(px - 62, py - 16, 124, 104, 1.0, x - 62, -16, look="top")
        X, Y = (lambda q: px + q - x), (lambda q: py + q)
        s.title(px, py + 98, head, fs=8)
        v.cut(BLOCK_Z, only=[f"{key}-", "wall-sheet"] if key == "wall" else ["ply-"])
        face = cp.EQT if key == "ply" else 0
        front = next(K.bounds(p.solid)[1][1] for p in P if p.key == f"{key}-block")
        for q in range(int(face) + 18, int(front), 18):
            v.line([x - 20, x + 29.6], [q, q], **lay)
        top = K.bounds(next(p for p in P if p.key == f"{key}-block").solid)[1][1] + 33
        v.dh(x - 20, x, Y(top), fmt_mm(20), ref=front)
        v.dh(x, x + CLAMP["HOLE_C"], Y(top), fmt_mm(CLAMP["HOLE_C"]), ref=front)
        v.dv(X(x + 44), face, front, fmt_mm(round(front - face, 1)), ref=x + 30)
        if key == "ply":
            v.text(x - 36, 9, "18mm ply", fs=6.2, color="#5C4A28", bg=True)
            v.lead(x + 1, 2, X(x - 30), Y(-12), "#8 × 2in flat-head from the back,\nbefore the board is hung", ha="right", relpos=(1, 0.5), **e)
            v.lead(x - 16, 30, X(x - 34), Y(40), "block, 18mm layers\nglued to depth\nand to the board", ha="right", relpos=(1, 0.5), color=PLY_INK, **e)
        else:
            v.dv(X(x - 26), 0, t.CLIP_STUD_SEAT, fmt_mm(t.CLIP_STUD_SEAT), ref=x - 8, right=False)
            v.lead(x + 5, t.CLIP_STUD_SEAT + 3, X(x - 34), Y(32), f"M5 flange nut in a\nØ{t.CLIP_STUD_POCKET_D} pocket", ha="right", relpos=(1, 0.5), **e)
            v.lead(x - 1, 2, X(x - 34), Y(-13), f"M5 × {t.CD_STUD_M5_L} weld stud\non an inner flat", ha="right", relpos=(1, 0.5), **e)
            v.lead(x - 14, 44, X(x - 34), Y(56), "upper layers glued\non over the nut", ha="right", relpos=(1, 0.5), color=PLY_INK, **e)


def sheet2():
    b = N.BOARD["near"]
    P, J = WP.corridor()
    P = [p for p in P if p.key in ("board-near", "brk-near-1", "brk-near-2")]
    J = [j for j in J if any(q.startswith(("brk-near-1", "brk-near-2")) for q in j.through)]
    post = next(p for p in I.build(with_arms=False)[0] if p.key == "up-nf")
    c = next(q for q in b["clips"] if q["line"] == "P-02 suction")
    extra, screw, gap = clip_parts(b, c)
    board = P[[p.key for p in P].index("board-near")]
    Q, L = drilled([Part(board.key, board.name, board.solid, board.mat, "", board.color), *extra], [screw])
    P = [p for p in P if p.key != "board-near"] + [Part(post.key, post.name, post.solid, post.mat, "", post.color, make="context")] + Q
    J = [Joint(j.name, j.spec, j.reg, j.at, j.d, j.through, j.grip, "up-nf", hole=j.hole, tap=j.tap, wall=t.IBC_FRAME_T) if j.spec == "92485A705" else j for j in J]
    Q2, J2 = block_details()
    s = Sheet(2, "Flush-mount section + P-clip + clip blocks + schedule", "DETAIL A 1.6:1 · DETAIL B 2:1 · DETAILS C, D 1:1", P + Q2, J + L + J2)
    head(s, "PUMP-RUN SUPPORT BOARDS — MOUNTING DETAILS", "Detail A: flush-mount L-bracket section · Detail B: P-clip · Details C, D: a clip's block on ply and on the container wall · fabrication schedule")
    k = 1.6
    bz = b["brackets"][0][2]
    xp, yw, face, a, leg = cp.SB_X0, b["back_yd"], b["face_yd"], t.STEEL_ANGLE_T, t.SIDE_ANGLE_LEG
    v = s.view(76, 262, 122 * k, 74 * k, k, xp - 56, yw - 14, look="top")
    X, Y = (lambda q: 76 + (q - xp + 56) * k), (lambda q: 262 + (q - yw + 14) * k)
    s.title(X(xp + 5), 398, "DETAIL A — L-BRACKET FLUSH-MOUNT — PLAN SECTION (near wall; far wall mirrored)")
    v.cut(bz, only=["up-nf", "brk-near", "board-near"], pull=14)
    e = dict(fs=6.6, **BOX)
    v.text(xp - 25, yw + 25, f"post\n{fmt_mm(cp.S)}", fs=6.6)
    v.text(xp + 50, yw + 12.5, "18mm ply", fs=7, color="#5C4A28", bg=True)
    v.lead(xp + 3, yw + 17, X(xp + 22), Y(yw + 50), f"screw leg {fmt_in(a)} thick — 2× 1/4in flat-head\nthread-cutting to the post, CSK flush (SP2)", relpos=(0, 0.4), **e)
    v.lead(xp + t.SP1_HOLE_IN + 8, face + 1, X(xp + 40), Y(yw + 36), "pronged tee-nut\n(captive in ply)", relpos=(0, 0.4), color="#5A5E68", **e)
    v.lead(xp + leg - 3, yw - a / 2, X(xp + 40), Y(yw - 24), f"landing leg {fmt_in(leg)}\n(ply bolts here, SP1)", relpos=(0, 0.6), **e)
    v.lead(xp + t.SP1_HOLE_IN, yw - a - 0.5, X(xp - 12), Y(yw - 24), f"M6 × {t.SP1_SCREW_L} flat-head screw\n(countersunk in leg, SP1)", ha="right", relpos=(1, 0.6), **e)
    v.lead(xp - 1, yw + 0.3, X(xp - 58), Y(yw - 6), "ply back face FLUSH\nwith post wall-side face", ha="right", relpos=(1, 0.5), color=PLY_INK, **e)
    v.line([xp - 54, xp + 64], [yw, yw], color=PLY_INK, lw=0.7, ls=(0, (6, 3)), zorder=12)
    v.dv(X(xp + 78), yw, face, fmt_mm(cp.EQT), ref=xp + 66)
    v.dh(xp, xp + leg, Y(yw - a) - 7, "", above=False, ref=yw - a)
    s.text(X(xp) - 2, Y(yw - a) - 7, fmt_stock(leg), fs=6.6, ha="right", va="center", color=C_DIM)
    k = 2.0
    hx, hz = cp.sb_clip_hole(c)
    v = s.view(338, 280, 78 * k, 52 * k, k, c["x"] - 24, b["back_yd"] - 3, look="top")
    X, Y = (lambda q: 338 + (q - c["x"] + 24) * k), (lambda q: 280 + (q - b["back_yd"] + 3) * k)
    s.title(416, 398, "DETAIL B — P-CLIP, MOUNTED AT RIGHT ANGLES TO THE BOARD")
    v.cut(hz, only=["board-near", "clip", "riser"])
    top = face + gap + 2 * CLAMP["T"]
    cy = c["pipe"]
    v.text(c["x"] - 12, b["back_yd"] + 7, "18mm ply", fs=7, color="#5C4A28", bg=True)
    v.lead(c["x"] + 4, cy + 9.4, X(c["x"] + 26), Y(cy + 12), "Ø21 riser", relpos=(0, 0.5), color=C_PIPE_RECYCLE, **e)
    v.lead(c["x"] - 11.8, cy + 5, X(c["x"] - 30), Y(cy + 12), "EPDM\ncushion", ha="right", relpos=(1, 0.5), **e)
    v.lead(hx - 5, top - 0.4, X(c["x"] + 26), Y(cy + 1), "1/2\" loop clamp (3225T27), its tab flat on the board", relpos=(0, 0.5), **e)
    v.lead(hx + 4.4, face + gap / 2, X(c["x"] + 48), Y(face + 12), f"nylon spacer washer where the pipe\nstands off the face ({fmt_mm(round(gap, 1))} here);\na ply block where it stands further", relpos=(0, 0.5), color=C_DIM, **e)
    v.lead(hx + 2, face - 10, X(hx + 2), Y(b["back_yd"]) - 14, "#14 × 3/4in zinc rounded-head sheet-metal screw\nin the 0.266in tab hole, no washer under its head\n(pipe restraint only — no tee-nut)", ha="center", va="top", relpos=(0.5, 1), **e)
    v.dh(c["x"], hx, Y(cy + CLAMP["H"] / 2) + 7, fmt_mm(CLAMP["HOLE_C"]), ref=(cy, top + 4))
    v.dv(X(c["x"] - 20), cy - CLAMP["H"] / 2, cy + CLAMP["H"] / 2, fmt_mm(CLAMP["H"]), ref=c["x"], right=False)
    n = sum(len(q["brackets"]) for q in N.BOARDS)
    rows = []
    for q in N.BOARDS:
        w = len(q["cutouts"])
        rows.append((f"Support board — {q['name']}", "1", f"18mm exterior BC/ACX ply, {fmt_mm(q['w'])} × {fmt_mm(q['z'][1] - q['z'][0])}; {len(q['brackets'])} L-brackets, {len(clips(q))} P-clips" + (f", {w} routed window{'s' if w != 1 else ''}" if w else "")))
    inch = fmt_in(leg).removesuffix("in")
    rows += [("L-bracket", str(n), f"{inch}×{inch}×{fmt_in(a)} steel angle, {fmt_mm(cp.SB_BRK_H)} long"),
             ("Bracket screw", str(2 * n), "1/4in-20 × 3/4in 82° flat-head thread-cutting (Type F), 410 SS, 2 per bracket (SP2)"),
             ("Board mount screw", str(n), f"M6 × {t.SP1_SCREW_L} ISO 10642 flat-head, 18-8 (film-pack share) + captive M6 pronged tee-nut (SP1, board->bracket)"),
             ("P-clip (cushioned)", str(N.CLIPS), "1/2\" loop clamp, EPDM-lined (McMaster 3225T27)"),
             ("P-clip screw", str(N.CLIPS), "#14 × 3/4in zinc rounded-head sheet-metal screw, one per clip, no washer"),
             ("Clip block", str(N.BLOCKS), "18mm ply offcuts glued to depth, one #8 × 2in flat-head each (90031A205)"),
             *((who, str(n), text) for who, n, text in cp.wall_strip_schedule())]
    s.title(26, 200, "FABRICATION SCHEDULE", ha="left")
    s.table(26, 194, (0, 78, 96), ("ITEM", "QTY", "SIZE / MATERIAL"), rows, pitch=7.2, fs=6.8, w=240)
    draw_block_details(s, Q2)
    for key in BLOCK_X:                                    # Details C and D: the holes stand on the block's mid-height
        s.given[f"{key}-block", 2] = {BLOCK_Z}
    s.notes(N.b2(), fs=6.4)
    return s


def sheet3():
    P, J, _ = corridor()
    s = Sheet(3, "P-clip setting-out (" + " / ".join(N.BOARD[q]["name"] for q in ORDER) + ")", "1:4.4 · ALL BOARDS ONE SCALE", P, J)
    s.MONO = True
    head(s, "PUMP-RUN SUPPORT BOARDS — P-CLIP SETTING-OUT", f"Face-on, seen from the corridor, as Sheet 1 · {N.CLIPS} P-clip screw holes on {len(ORDER)} boards · ordinates from each board's bottom corner at the front (−X) posts")
    k, y = 1 / 4.4, 146
    for side, x in zip(ORDER, (42, 172, 298, 430)):
        b = N.BOARD[side]
        (x0, x1), (z0, z1) = b["x"], b["z"]
        v, X, Z, d = board_view(s, b, x, y, k, low=2, high=6, side=3)
        v.see([f"board-{side}"], fasteners=False, mono=True, lw=1.6)
        for j in J:
            if j.into == f"board-{side}":
                v.circle(j.at[0], j.at[2], CATALOG["98965A320"]["drill"] / 2, fc="white", ec=C_DIM, lw=0.8, zorder=8)
        holes = []
        for c in clips(b):
            hx, hz = cp.sb_clip_hole(c)
            holes.append((hx, hz))
            lo, w = min(c["x"], hx) - 4, abs(hx - c["x"]) + 8
            if c["vertical"]:
                v.rect(lo, c["z"] - CLAMP["W"] / 2, w, CLAMP["W"], fc="none", ec=C_DIM, lw=0.6, zorder=6)
            else:
                v.rect(c["x"] - CLAMP["W"] / 2, min(c["z"], hz) - 4, CLAMP["W"], abs(hz - c["z"]) + 8, fc="none", ec=C_DIM, lw=0.6, zorder=6)
            v.circle(hx, hz, CLAMP["HOLE"] / 2, fc="white", lw=0.9, zorder=8)
            v.line([hx - 6, hx + 6], [hz, hz], lw=0.4, zorder=9)
            v.line([hx, hx], [hz - 6, hz + 6], lw=0.4, zorder=9)
        solid = s.by[f"board-{side}"].solid
        holes += [(c[0], c[2]) for c, _ in K.holes(solid, 1) if not any(abs(c[0] - a) + abs(c[2] - z) < 0.2 for a, z in holes)]
        for axis in (0, 2):
            s.given[f"board-{side}", axis] = {round(q[axis // 2], 1) for q in holes}
        for u0, u1, w0, w1 in (c["kw"]["block"] for c in clips(b) if c["kw"].get("block")):
            v.rect(u0, w0, u1 - u0, w1 - w0, fc="none", ec=C_DIM, lw=0.7, ls=(0, (4, 2)), zorder=5)
        for at in filter(None, map(cp.sb_block_screw, clips(b))):
            v.circle(*at, t.WS8_HEAD_D / 2, fc="none", lw=0.7, ls=(0, (2, 1.5)), zorder=8)
        faint = dict(color="#AEAEAE", lw=0.5, ls=(0, (1, 3)), zorder=4, clip=False)
        tick = dict(color=C_DIM, lw=0.5, zorder=7, clip=False)
        xs = sorted({round(h[0], 1) for h in holes}, key=X)
        base = y - 7
        for q, at in zip(xs, spread([X(q) for q in xs], 3.1)):
            v.line([q, q], [max(h[1] for h in holes if round(h[0], 1) == q), v.Z(base)], **faint)
            v.line([q, v.X(at)], [v.Z(base), v.Z(base - 3)], **tick)
            s.text(at, base - 3.6, fmt_mm(round(q - x0, 1)), fs=5.8, rotation=90, ha="center", va="top")
        far = x + (x1 - x0) * k + 7 if d > 0 else x - 7        # the Z ordinates stand away from the datum
        zs = sorted({round(h[1], 1) for h in holes})
        for q, at in zip(zs, spread([Z(q) for q in zs], 3.1)):
            row = [h[0] for h in holes if round(h[1], 1) == q]
            v.line([min(row) if d > 0 else min(row), v.X(far)], [q, q], **faint)
            v.line([v.X(far), v.X(far + d * 3)], [q, v.Z(at)], **tick)
            s.text(far + d * 3.6, at, fmt_mm(round(q - z0, 1)), fs=5.8, ha="left" if d > 0 else "right", va="center")
        px = X(x0)
        s.ax.add_patch(S.plt.Polygon([(px, y), (px - d * 6, y + 3), (px - d * 6, y - 3)], fc=C_OUT, ec="none", zorder=20))
        s.text(px - d * 7.5, y, "DATUM\n0, 0", fs=5.6, bold=True, ha="right" if d > 0 else "left", va="center")
        v.dh(x0, x1, y - 29, fmt_mm(x1 - x0), above=False, ref=z0)
        tall = px - d * 21
        v.dv(tall, z0, z1, fmt_mm(z1 - z0), ref=x0, right=d < 0)
        caption(s, x + (x1 - x0) * k / 2, 106, b, f"{len(clips(b))} P-clip screw holes · plain circles = the {len(b['brackets'])} bracket screw holes")
    s.notes(N.b3(), fs=6)
    return s
