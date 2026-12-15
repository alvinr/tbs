#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""Generate the TBS-001 Spray-Bar Gantry SketchUp model (logical model: spraybar).

A focused model of the spray-bar gantry: the 38×38×1.6mm (1½in sq) 304-SS RHS beam (its
side-mounted 3/4" LDPE manifold carries the wash water), the two wheel carriages
that roll on the tray floor, the spray jets, the feed hose, and the telescoping
push pole. REUSES the ruby helpers from the Overview generator
(generate_sketchup_model.py). Three scenes:
    1. Beam               (the SHS beam + spray jets + end caps)
    2. Carriage Assembly  (beam + the two wheel carriages, on a tray-floor patch)
    3. Combined           (everything + feed hose + push pole)

Usage (build into a SketchUp document — open a NEW blank doc first):
    python3 src/models/generate_spraybar_model.py --save        # write spraybar.rb
    python3 src/models/generate_spraybar_model.py --save --send # + send to the ACTIVE doc
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import generate_sketchup_model as ov          # ruby helpers + component()
import tbs_draw as draw                          # shared drawing/material primitives

from tbs_constants import SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_HOLE_PITCH, SPRAY_JOINT_STUD_D, SPRAY_JOINT_DOME_D, SPRAY_JOINT_BALL_Z
from tbs_constants import (SPRAY_CARRIAGE_PLATE_T, SPRAY_CARRIAGE_PLATE_RISE, SPRAY_CLAMP_PLATE_T, SPRAY_CLAMP_PLATE_W,
                           SPRAY_CLAMP_PLATE_L, SPRAY_CLAMP_EDGE, SPRAY_CLAMP_BOLT_DY, SPRAY_CLAMP_BOLT_XP,
                           SPRAY_CLAMP_SCREW_D, SPRAY_CLAMP_HEAD_D, SPRAY_CLAMP_CSK_RECESS, SPRAY_CLAMP_SCREW_L,
                           SPRAY_CLAMP_SPACER_W, SPRAY_CLAMP_SPACER_LO_H, SPRAY_CLAMP_SPACER_HI_H, PROC_TRAY_FLOOR_Z_LOW)
from tbs_constants import SPRAY_BAR_BEAM, SPRAY_BAR_BEAM_H, SPRAY_BAR_POLY_OD, SPRAY_BAR_POLY_ID, SPRAY_BAR_Z_BOT, SPRAY_BAR_Z_TOP, SPRAY_BAR_WHEEL_DIA, SPRAY_BAR_WHEEL_W, SPRAY_BAR_WHEEL_SP, SPRAY_BAR_AXLE_Z, SPRAY_BAR_N_NOZZLES, SPRAY_BAR_NOZZLE_PITCH, SPRAY_BEAM_X_L, SPRAY_BEAM_X_R, PROC_TRAY_YD_NEAR, PROC_TRAY_YD_FAR, C_ALUM, C_STEEL

TAGS = ["Beam", "Carriage L", "Carriage R", "Tray Ref", "Feed & Pole", "Tray", "Labels"]

# Representative gantry Yd position (it travels in Yd; park it mid-tray).
GY = (PROC_TRAY_YD_NEAR + PROC_TRAY_YD_FAR) // 2        # 1180

# Colors
C_NYLON  = "#33343A"   # acetal (Delrin) wheels
C_TRAY   = "#9FB8C8"   # tray-floor reference patch
C_POLY   = "#2A2A2A"   # LDPE irrigation poly pipe (side-mounted manifold)
C_NOZZLE = "#3B7A3B"   # flat-fan spray nozzles
C_SS     = "#B8BCC4"   # 304 stainless RHS beam
C_CLAMP  = "#C0C0C8"   # saddle / U-clamps
C_BOLT   = "#80808A"   # axle + bolts

# Beam / carriages / poly-pipe AND the nozzles span the FULL TRAY width (matching the
# 2D set, generate_spray_bar_diagram.py — Sheet 9), so coverage is edge-to-edge: the
# 90° down-jets fire down onto the print and the overhead grate is no obstruction.
# (2026-06-06: fixed the beam falling 300mm short each side; 2026-10-10: the nozzles
# followed the beam to full width — they had still been restricted to the old open zone.)
XL, XR = SPRAY_BEAM_X_L, SPRAY_BEAM_X_R                  # beam span = tray width (310..4598)
NXL, NXR = XL, XR                                        # nozzle span = full beam width
S = SPRAY_BAR_BEAM                                       # 38.1 (Yd width — 1½in sq)
ZB, ZT = SPRAY_BAR_Z_BOT, SPRAY_BAR_Z_TOP               # 29 .. 67.1 (@ low corner)


def ruby_saddle(name, xc, sw, cy, cz, ri, t, a0_deg, a1_deg, color, n=24):
    """Curved saddle / conduit-style clamp: an annular band (inner radius `ri`,
    thickness `t`) wrapping from `a0_deg` to `a1_deg` around a Yd-Z circle centerd
    at (cy, cz), extruded along X by `sw` (centerd on `xc`). Cradles under the
    axle and rises up both sides toward the plate where the bolts pass through."""
    ro = ri + t
    x0 = xc - sw / 2.0
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
    pts = []
    for i in range(n + 1):                       # outer arc forward
        a = a0 + (a1 - a0) * i / n
        pts.append((cy + ro * math.cos(a), cz + ro * math.sin(a)))
    for i in range(n, -1, -1):                   # inner arc back
        a = a0 + (a1 - a0) * i / n
        pts.append((cy + ri * math.cos(a), cz + ri * math.sin(a)))
    pts_ruby = ', '.join(
        f'[{draw.mm(round(x0, 2))},{draw.mm(round(y, 2))},{draw.mm(round(z, 2))}]'
        for y, z in pts)
    r_, g_, b_ = draw.hex_to_rgb(color)
    mat_nm = draw.shared_mat_name(name, color, None)
    return '\n'.join([
        f'  # {name}',
        f'  grp = ents.add_group',
        f'  grp.name = "{name}"',
        f'  ge = grp.entities',
        f'  face = ge.add_face([{pts_ruby}])',
        f'  face.reverse! if face.normal.x < 0',
        f'  face.pushpull({draw.mm(sw)})',
        f'  mat = model.materials["{mat_nm}"] || model.materials.add("{mat_nm}")',
        f'  mat.color = Sketchup::Color.new({r_}, {g_}, {b_})',
        f'  mat.alpha = 1.0',
        f'  grp.material = mat',
        '',
    ])


def build_beam():
    parts = []
    BH = SPRAY_BAR_BEAM_H                       # 38.1 — beam height in Z (1½in sq)
    poly_cy = GY + S / 2 + SPRAY_BAR_POLY_OD / 2   # poly on the beam's inboard (+Yd) side face
    poly_cz = ZB + BH / 2                          # poly center at beam mid-height
    # 38×38×1.6 (1½in sq) 304-SS RHS beam (deep square section — holds the full-width span to ~11mm sag)
    parts.append(draw.ruby_box("Spray Beam 38×38×1.6 304-SS SQ RHS",
                             XL, GY - S / 2, ZB, XR - XL, S, BH, color=C_SS))
    # end caps (left = feed end)
    parts.append(draw.ruby_box("Beam End Cap (feed)",
                             XL - 4, GY - S / 2, ZB, 4, S, BH, color=C_SS))
    parts.append(draw.ruby_box("Beam End Cap",
                             XR, GY - S / 2, ZB, 4, S, BH, color=C_SS))
    # 3/4" LDPE poly manifold — SIDE-mounted on the beam's inboard face (+ water core)
    parts.append(draw.ruby_cylinder("Side Poly Manifold (3/4 LDPE)",
                                  XL, poly_cy, poly_cz, SPRAY_BAR_POLY_OD / 2, XR - XL,
                                  color=C_POLY, axis="x"))
    parts.append(draw.ruby_cylinder("Water in Manifold",
                                  XL, poly_cy, poly_cz, SPRAY_BAR_POLY_ID / 2, XR - XL,
                                  color=draw.C_PIPE_FRESH, axis="x", alpha=0.55))
    # 90° down-jet nozzles — side-tapped (saddle-tee) into the poly manifold, spray straight
    # down. Pitch keys off the constant (was a stale hardcoded 150 — with N=39 that overshot
    # the beam by ~1.2m, flinging nozzles into the corridor; SPRAY_BAR_NOZZLE_PITCH is 100).
    sp = SPRAY_BAR_NOZZLE_PITCH
    margin = ((NXR - NXL) - (SPRAY_BAR_N_NOZZLES - 1) * sp) / 2
    for i in range(SPRAY_BAR_N_NOZZLES):
        nx = NXL + margin + i * sp
        # saddle-tee barb into the poly + nozzle body hanging below it
        parts.append(draw.ruby_cylinder("Nozzle Body", nx, poly_cy, poly_cz - 12, 4, 12,
                                      color=C_NOZZLE, axis="z"))
        parts.append(draw.ruby_cylinder("Nozzle Tip", nx, poly_cy, poly_cz - 18, 6.5, 6,
                                      color=C_NOZZLE, axis="z"))
    return '\n'.join(parts)


def _csk_head(name, cx, cy, z0, z1, r0, r1, color, n=12):
    """A countersunk flat-head frustum: wide flush face (r0) at z0 tapering to the shank (r1) at z1 —
    the 3D analogue of the 2D chamfered CSK head that sits flush in the clamp underside."""
    ring = lambda z, r: [(cx + r * math.cos(2 * math.pi * i / n),
                          cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    bot, top = ring(z0, r0), ring(z1, r1)
    P = lambda p: f'[{draw.mm(p[0])},{draw.mm(p[1])},{draw.mm(p[2])}]'
    L = [f'  # {name}', '  grp = ents.add_group', f'  grp.name = "{name}"', '  ge = grp.entities']
    for i in range(n):                                   # tapered skirt (quads)
        j = (i + 1) % n
        L.append(f'  ge.add_face({P(bot[i])}, {P(bot[j])}, {P(top[j])}, {P(top[i])})')
    L.append('  ge.add_face(' + ', '.join(P(p) for p in bot) + ')')   # flush bottom cap
    r, g, b = draw.hex_to_rgb(color)
    L += [f'  mat = model.materials["{name}"] || model.materials.add("{name}")',
          f'  mat.color = Sketchup::Color.new({r}, {g}, {b})',
          '  grp.material = mat', '']
    return '\n'.join(L)


def _carriage(xend, side, din):
    """One wheel carriage (2D Detail C/D). The carriage is the full beam width in
    X with its OUTER edge flush with the beam end (`din` = +1 left end, -1 right).
    Notched Al plate (two wings) + two Ø32 acetal wheels on Ø10 through-axles
    (saddle clamps + M5 bolts); the beam is sandwiched by a bottom + top clamp plate
    screwed together through spacers and the wings (SPRAY_CLAMP_*)."""
    parts = []
    ww, wd, az = SPRAY_BAR_WHEEL_W, SPRAY_BAR_WHEEL_DIA, SPRAY_BAR_AXLE_Z  # 20, 32, 36
    half = SPRAY_BAR_WHEEL_SP / 2          # 100 — wheel offset in Yd
    plate_z = PROC_TRAY_FLOOR_Z_LOW + SPRAY_CARRIAGE_PLATE_RISE   # plate underside (2mm above the axle CL)
    plate_t = SPRAY_CARRIAGE_PLATE_T
    plate_top = plate_z + plate_t
    CW = S                                  # carriage width in X (= beam width, 40)
    cx0 = xend if din > 0 else xend - CW    # outer X edge flush with the beam end
    cxc = cx0 + CW / 2                       # carriage / wheel center X
    notch = S / 2                            # 20 — wings extend in to meet the beam faces

    # ── notched 5mm Al carriage plate — two wings either side of the beam ──
    parts.append(draw.ruby_box(f"Carriage Plate L {side}",
                             cx0, GY - half - 18, plate_z,
                             CW, (GY - notch) - (GY - half - 18), plate_t, color=C_ALUM))
    parts.append(draw.ruby_box(f"Carriage Plate R {side}",
                             cx0, GY + notch, plate_z,
                             CW, (GY + half + 18) - (GY + notch), plate_t, color=C_ALUM))

    # ── each wheel: Ø32 acetal on a Ø10 through-axle (centerd on the wing). The
    # axle is retained by a curved saddle clamp on EACH side of the wheel (like a
    # conduit/pipe saddle), each bolted down through the plate with two bolts
    # straddling the axle — two bolts either side of the wheel. ──
    sw = 19                                   # saddle width along the axle — 3/4" (19mm) flat bar
    sgap = ww / 2 + 11.5                      # saddle offset from wheel center — 3/4" strap
    #                                           moved out to clear the wheel by 2mm
    for dy in (-half, half):
        cy = GY + dy
        parts.append(draw.ruby_cylinder(f"Wheel {side}",
                                      cxc - ww / 2, cy, az, wd / 2, ww,
                                      color=C_NYLON, axis="x"))
        parts.append(draw.ruby_cylinder(f"Axle Pin 10mm {side}",
                                      cxc - ww / 2 - 23, cy, az, 5, ww + 46,
                                      color=C_BOLT, axis="x"))
        for sx_ in (cxc - sgap, cxc + sgap):  # a saddle clamp either side of the wheel
            # curved hump cradling under the axle — 1/8" (3.18mm) 304 SS flat bar
            parts.append(ruby_saddle(f"Axle Saddle {side}",
                                     sx_, sw, cy, az, 6, 3.18, 180, 360, C_CLAMP))
            for sgn in (-1, 1):               # a flat 12mm foot each side + M5 bolt through it
                foot_y0 = cy + 6 if sgn > 0 else cy - 18
                parts.append(draw.ruby_box(f"Axle Saddle Foot {side}",
                                         sx_ - sw / 2, foot_y0, plate_z - 3.18, sw, 12, 3.18,
                                         color=C_CLAMP))
                parts.append(draw.ruby_cylinder(f"Axle Bolt {side}",
                                              sx_, cy + sgn * 12, plate_z - 4, 2.5,
                                              (plate_top + 3) - (plate_z - 4), color=C_BOLT, axis="z"))

    # ── beam clamp (Sheet 12): bottom + top plate sandwich the beam, outer edge flush with the beam
    # end; beside each beam face a LOWER and an UPPER spacer per screw capture the carriage-plate wing.
    # M5 flat heads come up through the countersunk bottom plate and thread into the tapped top plate,
    # so nothing stands proud below (tray) or above (walkway arms). ──
    ct, cw, cl = SPRAY_CLAMP_PLATE_T, SPRAY_CLAMP_PLATE_W, SPRAY_CLAMP_PLATE_L
    clx0 = xend if din > 0 else xend - cw
    parts.append(draw.ruby_box(f"Bottom Clamp {side}",
                             clx0, GY - cl / 2, ZB - ct, cw, cl, ct, color=C_CLAMP))
    parts.append(draw.ruby_box(f"Top Clamp {side}",
                             clx0, GY - cl / 2, ZT, cw, cl, ct, color=C_CLAMP))
    sw_, sr, hr = SPRAY_CLAMP_SPACER_W, SPRAY_CLAMP_SCREW_D / 2, SPRAY_CLAMP_HEAD_D / 2
    head_z = ZB - ct + SPRAY_CLAMP_CSK_RECESS
    bxs = [xend + din * (SPRAY_CLAMP_EDGE + k * SPRAY_CLAMP_BOLT_XP) for k in (0, 1)]
    for by_ in (GY - SPRAY_CLAMP_BOLT_DY, GY + SPRAY_CLAMP_BOLT_DY):   # near + far beam faces
        for bx_ in bxs:
            parts.append(draw.ruby_box(f"Clamp Spacer Lower {side}",
                                     bx_ - sw_ / 2, by_ - sw_ / 2, ZB, sw_, sw_,
                                     SPRAY_CLAMP_SPACER_LO_H, color=C_ALUM))
            parts.append(draw.ruby_box(f"Clamp Spacer Upper {side}",
                                     bx_ - sw_ / 2, by_ - sw_ / 2, plate_top, sw_, sw_,
                                     SPRAY_CLAMP_SPACER_HI_H, color=C_ALUM))
            parts.append(draw.ruby_cylinder(f"Clamp Screw M5 {side}",
                                          bx_, by_, head_z, sr, SPRAY_CLAMP_SCREW_L,
                                          color=C_BOLT, axis="z"))
            parts.append(_csk_head(f"Clamp Screw CSK Head {side}", bx_, by_,
                                   head_z, head_z + hr - sr, hr, sr, C_BOLT))
    return parts


def build_carriages(include_floor=True):
    parts = []
    parts += _carriage(XL, "L", 1)
    parts += _carriage(XR, "R", -1)
    if include_floor:
        # tray-floor reference patch (the wheels roll on this 2mm SS tray floor).
        # Omitted when embedded in the overview, which has its own processing tray.
        parts.append(draw.ruby_box("Tray Floor (ref)",
                                 XL - 60, GY - half_band(), 0,
                                 (XR - XL) + 120, 2 * half_band(), 2,
                                 color=C_TRAY, alpha=0.25))
    return '\n'.join(parts)


def half_band():
    return SPRAY_BAR_WHEEL_SP / 2 + 60                    # 160 — patch half-width in Yd


def build_carriage_one(xend, side, din):
    """One wheel carriage on its own tag (so a scene can show just one)."""
    return '\n'.join(_carriage(xend, side, din))


def tray_ref_patch():
    """The small tray-floor reference patch the wheels roll on — its OWN tag, shown
    only in the carriage-only scenes (the Combined / Processing Tray scenes have the
    REAL tray, so the ref patch would double up under the beam)."""
    return draw.ruby_box("Tray Floor (ref)",
                       XL - 60, GY - half_band(), ov.PROC_TRAY_FLOOR_Z_LOW - 2,
                       (XR - XL) + 120, 2 * half_band(), 2,
                       color=C_TRAY, alpha=0.25)


# ── "Labeled" scene callouts (project rule: every .skp gets a Labeled scene) ──
SPRAYBAR_LABELS = [   # (instance name, text, leader Δx,Δy,Δz mm)
    ("Processing Tray", "PROCESSING TRAY", 500, -700, 700),
]
SPRAYBAR_POINT_LABELS = [   # (x,y,z,text,Δx,Δy,Δz), or (part name,text,Δx,Δy,Δz) for a tip on that part
    (1400, 1180,  60, "SPRAY BEAM\n(38 sq RHS + 3/4-in LDPE bore)", 0, -900,  650),
    (  XL, 1180,  60, "WHEEL CARRIAGE\n(saddle clamp + 2 wheels)", -750, -350, 600),
    (  XR, 1180,  60, "WHEEL CARRIAGE",                          700, -350,  600),  # 2nd (right) carriage
    ( 950, 1180,  18, "SPRAY NOZZLES\n(39 90-deg down-jets @ 100mm)", 250, -950,  380),
    ("Ball-Joint Housing (igus GFSM-10)", "FEED POLE + BALL JOINT\n(igus GFSM-10, M10)",     700, -250,  800),
    ("Feed Flex Connector", "CENTER FEED\n(single inlet tee)", -600, -700,  650),   # where the feed enters the manifold
    (4550,   80,   0, "DRAIN SUMP",                             200, -600,  450),  # tray drain sump (near-right corner)
]


def spraybar_labels():
    """Ruby that adds in-model text callouts (with leaders) on the major parts, on
    the 'Labels' tag — instance-anchored at bounds top-centre + point-anchored."""
    rows = []
    for name, text, dx, dy, dz in SPRAYBAR_LABELS:
        rows.append(
            f'inst = entities.grep(Sketchup::ComponentInstance).find {{ |i| i.name == "{name}" }}\n'
            f'if inst\n'
            f'  bb = inst.bounds\n'
            f'  anc = Geom::Point3d.new(bb.center.x, bb.center.y, bb.max.z)\n'
            f'  txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'  txt.layer = model.layers["Labels"] rescue nil\n'
            f'end')
    for row in SPRAYBAR_POINT_LABELS:
        if isinstance(row[0], str):
            rows.append(draw.ruby_part_label(*row))
            continue
        x, y, z, text, dx, dy, dz = row
        rows.append(
            f'anc = Geom::Point3d.new({draw.mm(x)}, {draw.mm(y)}, {draw.mm(z)})\n'
            f'txt = entities.add_text("{text}", anc, Geom::Vector3d.new({draw.leader_vec(dx, dy, dz)}))\n'
            f'txt.layer = model.layers["Labels"] rescue nil')
    return '\n'.join(rows)


def build_feed_pole():
    parts = []
    cx = (XL + XR) / 2          # pole/joint X — beam center (POLE_X)
    by = GY                      # gantry Yd
    c_bolt = "#50505A"           # bolts / U-bolt
    c_ss = "#D8D0BC"             # SS ball + M12 stud

    # ── pole connection: igus igubal GFSM-10-AG-ES flange ball joint on the beam TOP face ──
    # 38mm square flange (= the beam width), 4 #10 self-drilling screws on a 26mm square into the beam top wall (no
    # internal beam access for nuts); M10 stainless ball stud, 40° pivot — nothing overhangs the ball.
    fw, ft, hp = SPRAY_JOINT_FLANGE, SPRAY_JOINT_FLANGE_T, SPRAY_JOINT_HOLE_PITCH / 2
    parts.append(draw.ruby_box("Pole Mount Flange (igus GFSM-10)",
                             cx - fw / 2, by - fw / 2, ZT, fw, fw, ft, color="#3A3A40"))
    for sxx in (cx - hp, cx + hp):
        for syy in (by - hp, by + hp):
            parts.append(draw.ruby_cylinder("Flange Self-Drilling Screw",
                                          sxx, syy, ZT - 4, 1.8, 4 + ft, color=c_bolt, axis="z"))
            parts.append(draw.ruby_cylinder("Flange Screw Head",
                                          sxx, syy, ZT + ft, 3, 2.5, color=c_bolt, axis="z"))
    # housing dome around the ball (igumid G)
    parts.append(draw.ruby_cylinder("Ball-Joint Housing (igus GFSM-10)",
                                  cx, by, ZT + ft, SPRAY_JOINT_DOME_D / 2, SPRAY_JOINT_BALL_Z + 8 - ft, color="#3A3A40", axis="z"))

    # ── articulated stud + arm tube + telescoping pole to the operator ──
    op_y, op_z = 640, 1300             # operator hand — pole raised ~25° steeper (toward vertical) for coil separation
    ball_z = ZT + SPRAY_JOINT_BALL_Z    # ball center inside the housing
    mid_y, mid_z = (by + op_y) / 2, (ball_z + op_z) / 2
    # M10 stud emerging from the housing, angled toward the operator (articulated)
    parts.append(draw.ruby_pipe("Ball-Joint Stud (M10)",
                              (cx, by, ball_z), (cx, by - 28, ball_z + 24), SPRAY_JOINT_STUD_D / 2, color=c_ss))
    # Ø25.4 aluminum arm tube clamped onto the stud
    parts.append(draw.ruby_pipe("Arm Tube (25 OD Al)",
                              (cx, by - 24, ball_z + 20), (cx, mid_y, mid_z), 12.7, color=C_ALUM))
    # pinch bolt clamping the arm onto the stud
    parts.append(draw.ruby_cylinder("Pinch Bolt",
                                  cx - 18, by - 26, ball_z + 26, 3, 36, color=c_bolt, axis="x"))
    # telescoping pole (thinner) continuing to the operator's hand
    parts.append(draw.ruby_pipe("Telescoping Pole",
                              (cx, mid_y, mid_z), (cx, op_y, op_z), 11, color=C_ALUM))
    # T-handle at the operator end
    parts.append(draw.ruby_cylinder("Pole Handle",
                                  cx - 90, op_y, op_z, 9, 180, color=C_STEEL, axis="x"))

    # ── water feed: the blue hose runs down the pole and makes a SINGLE center feed
    #    into the side poly manifold at the beam center (Option 1 — the ¾" manifold is
    #    over-bored for the 3.5 GPM flow, so pressure holds uniform end-to-end from one
    #    feed; no distribution manifold or feed-tube fan needed). ──
    BH = SPRAY_BAR_BEAM_H
    poly_cy = GY + S / 2 + SPRAY_BAR_POLY_OD / 2     # side manifold Yd (inboard face)
    poly_cz = ZB + BH / 2                            # side manifold Z (beam mid-height)
    # hose down the pole, then a CORRUGATED FLEX CONNECTOR (right-angle) dropping onto
    # the single center inlet tee on the side manifold. The flex absorbs the handle's
    # articulation; zip-tie loops bind the hose to the pole.
    O = (cx, op_y, op_z)
    M = (cx, mid_y, mid_z)
    A = (cx, by - 24, ball_z + 20)          # arm base, near the ball joint
    hoff = 20                                # pole radius + hose radius — tangent
    parts.append(draw.ruby_mixed_pipe_run("Feed Hose (upper)",
                              [(cx + hoff, O[1], O[2]), (cx + hoff, M[1], M[2])], 8))
    parts.append(draw.ruby_mixed_pipe_run("Feed Hose (lower)",
                              [(cx + hoff, M[1], M[2]), (cx + hoff, A[1], A[2])], 8))
    parts.append(draw.ruby_flex_run("Feed Flex Connector",
                                  [(cx + hoff, A[1], A[2]), (cx + hoff, poly_cy, A[2]),
                                   (cx + hoff, poly_cy, poly_cz + 18),
                                   (cx, poly_cy, poly_cz + 18)],
                                  7, color=draw.C_FLEX, elbow_r=10))
    # grey zip-tie loops binding the hose to the pole at ~200mm intervals (report §3.12)
    for q1, q2 in ((O, M), (M, A)):
        dd = (0.0, q2[1] - q1[1], q2[2] - q1[2])
        seg_l = math.sqrt(dd[1] ** 2 + dd[2] ** 2)
        vl = math.sqrt(dd[2] ** 2 + dd[1] ** 2)
        vh = (0.0, dd[2] / vl, -dd[1] / vl)          # in-plane axis ⟂ to pole and to X
        nt = max(1, int(round(seg_l / 200)))
        for s in range(nt):
            t = (s + 0.5) / nt
            # loop centerd on the combined bundle (shifted toward the larger pole),
            # with enough perpendicular radius to clear the Ø25 arm tube
            cyz = (cx + 8, q1[1] + t * dd[1], q1[2] + t * dd[2])
            loop = []
            for k in range(10):
                th = 2 * math.pi * k / 10
                ca, sb = 23 * math.cos(th), 16.5 * math.sin(th)
                loop.append((cyz[0] + ca, cyz[1] + sb * vh[1], cyz[2] + sb * vh[2]))
            for k in range(10):
                parts.append(draw.ruby_pipe("Zip Tie", loop[k], loop[(k + 1) % 10], 1.2,
                                          color="#888888", n=6))
    # single center-feed barbed inlet tee into the SIDE poly manifold at the beam center
    parts.append(draw.ruby_cylinder("Center Feed Barb Tee", cx, poly_cy, poly_cz - 2, 5, 18,
                 color=C_NOZZLE, axis="z"))
    return '\n'.join(parts)


def build_tray():
    """The 304 SS processing tray the gantry rolls in, drawn as a faint CONTEXT ghost so the
    spray bar reads inside it. OWNED by overview (ov.processing_tray) — call it ghosted so the
    spray-bar model shows the SAME dual-axis-sloped pan the overview does (was a flat simplified
    copy here, which drifted from the real sloped tray)."""
    import generate_pinhole_water_panel as pw   # late import breaks the sb<->pw cycle (pw imports sb)
    return pw.processing_tray(alpha=0.35)


def spray_bar():
    """The spray-bar gantry as ONE context blob (beam + carriages + feed pole). SINGLE OWNER —
    overview, water (pw), and construction all draw it via sb.spray_bar() (was duplicated as
    identical ov.spray_bar / pw.spray_bar wrappers). This model's own generate_ruby() draws the
    pieces as separate tagged components for the focused spray-bar view."""
    return '\n'.join([build_beam(), build_carriages(include_floor=False), build_feed_pole()])


def generate_ruby():
    comps = [
        draw.component("Spray Beam", "Beam", build_beam()),
        draw.component("Wheel Carriage L", "Carriage L", build_carriage_one(XL, "L", 1)),
        draw.component("Wheel Carriage R", "Carriage R", build_carriage_one(XR, "R", -1)),
        draw.component("Tray Floor Ref", "Tray Ref", tray_ref_patch()),
        draw.component("Feed & Push Pole", "Feed & Pole", build_feed_pole()),
        draw.component("Processing Tray", "Tray", build_tray()),
    ]
    body = '\n'.join(comps)
    tags_ruby = '\n'.join(
        f'  model.layers.add("{t}") unless model.layers["{t}"]' for t in TAGS)
    keep_tags_ruby = '[' + ', '.join(f'"{t}"' for t in TAGS) + ']'
    full = ["Beam", "Carriage L", "Carriage R", "Feed & Pole", "Tray"]  # no Tray Ref
    # (name, visible tags, optional close-up target [x,y,z,standoff] mm or None)
    scenes = [
        ("Overview", full, None),   # full assembly — listed first (was "Combined")
        ("Beam", ["Beam"], None),
        ("Carriage Assembly", ["Beam", "Carriage L", "Carriage R", "Tray Ref"], None),
        ("One Carriage", ["Carriage L"], (XL, GY, 55, 480)),
        ("Pole & Ball Joint", ["Beam", "Feed & Pole"], None),
        ("Processing Tray", ["Tray", "Beam", "Carriage L", "Carriage R"], None),
        ("Labeled", full + ["Labels"], None),
    ]

    def scene_lit(n, tags, tgt):
        tg = '[' + ', '.join(f'"{t}"' for t in tags) + ']'
        cam = 'nil' if tgt is None else \
            f'[{draw.mm(tgt[0])}, {draw.mm(tgt[1])}, {draw.mm(tgt[2])}, {draw.mm(tgt[3])}]'
        return f'["{n}", {tg}, {cam}]'
    scenes_ruby = '[' + ', '.join(scene_lit(*s) for s in scenes) + ']'

    sf_meta = draw.sketchfab_meta_ruby(
        "TBS-001 Spraybar Model",
        "The processing tray provides the containment surface and the spray bar delivers even "
        "water distribution across the full print width.",
        draw.model_uid("spraybar"), "sketchup")

    return f'''# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
# Generated from src/models/ — do not edit this .rb directly.
model = Sketchup.active_model
model.start_operation("TBS-001 Spray-Bar Gantry", true)
entities = model.active_entities

opts = model.options["UnitsOptions"]
opts["LengthUnit"] = 2
opts["LengthFormat"] = 0
opts["LengthPrecision"] = 1

# Idempotent rebuild: erase all prior groups/instances.
to_erase = entities.to_a.select {{ |e|
  e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance) || e.is_a?(Sketchup::Text)
}}
entities.erase_entities(to_erase) unless to_erase.empty?
model.definitions.purge_unused
model.pages.to_a.each {{ |p| model.pages.erase(p) }}

{sf_meta}
{tags_ruby}

{body}

# ── "Labeled" scene callouts (Labels tag — shown only in the "Labeled" scene) ──
{spraybar_labels()}

{draw.license_note()}

model.definitions.purge_unused
model.materials.purge_unused

keep_tags = {keep_tags_ruby}
default_layer = model.layers[0]
model.layers.to_a.each {{ |l|
  next if l == default_layer || keep_tags.include?(l.name)
  model.layers.remove(l, true) rescue nil
}}

dir = Geom::Vector3d.new(0.5, -0.78, 0.38); dir.normalize!

{scenes_ruby}.each {{ |name, tags, tgt|
  model.layers.each {{ |l| l.visible = (l == default_layer || tags.include?(l.name)) }}
  if tgt
    # close-up: aim at the target with a tight standoff (no zoom_extents); use a
    # direction nearly PERPENDICULAR to the beam (mostly −Y) so the carriage reads
    # rather than the beam vanishing down the line of sight.
    t = Geom::Point3d.new(tgt[0], tgt[1], tgt[2])
    cdir = Geom::Vector3d.new(0.18, -0.88, 0.44); cdir.normalize!
    model.active_view.camera = Sketchup::Camera.new(t.offset(cdir, tgt[3]), t, Z_AXIS)
  else
    # frame just this scene's visible geometry (the tray is much larger than the bar)
    ctr = model.bounds.center
    eye = ctr.offset(dir, model.bounds.diagonal * 1.4)
    model.active_view.camera = Sketchup::Camera.new(eye, ctr, Z_AXIS)
    model.active_view.zoom_extents
  end
  page = model.pages.add(name)
  page.use_camera = true
}}
model.layers.each {{ |l| l.visible = true }}

model.commit_operation
{{ success: true, model: "Spray-Bar Gantry",
   components: model.entities.grep(Sketchup::ComponentInstance).length,
   tags: model.layers.count, scenes: model.pages.count }}.to_json
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the TBS-001 Spray-Bar Gantry SketchUp model")
    parser.add_argument("--save", action="store_true",
                        help="Write Ruby to src/models/spraybar.rb")
    parser.add_argument("--send", action="store_true",
                        help="Send the Ruby to the ACTIVE SketchUp document "
                             "(clears it first - open a NEW doc before sending)")
    args = parser.parse_args()

    ruby = generate_ruby()
    if args.save:
        out = os.path.join(os.path.dirname(__file__), "spraybar.rb")
        with open(out, "w") as f:
            f.write(ruby)
        print(f"  {out} saved ({len(ruby)} bytes)")
    if args.send:
        from sketchup_client import send_model, SketchupError
        try:
            print(f"  SketchUp: {send_model(ruby)}")
        except SketchupError as e:
            print(f"  error: {e}", file=sys.stderr)
            sys.exit(1)
    if not args.save and not args.send:
        print(ruby)
