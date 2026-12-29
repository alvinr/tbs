# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""spraybar_web.py — the spray bar's 3D model: the bar with its two wheel carriages, feed line and push pole, over the processing tray."""
import kernel as K
import spray_def as S
import spray_tray_def as TR
import tbs_constants as t
from part import Part
from webmodel import Model, pick

TAGS = ["Beam", "Carriage L", "Carriage R", "Tray Ref", "Feed & Pole", "Tray", "Labels"]
GHOST = 0.35                                                  # the tray, so the bar reads inside it
PATCH = (60, 60, 2)                                           # strip of tray floor under the wheels alone: past the bar's ends, past the wheels, thickness


def floor_strip():
    x, y, h = PATCH
    half = t.SPRAY_BAR_WHEEL_SP / 2 + y
    return Part("floor-strip", "Tray Floor (ref)", K.box(t.SPRAY_BEAM_X_L - x, S.GY - half, S.FLOOR - h, t.SPRAY_BEAM_X_R - t.SPRAY_BEAM_X_L + 2 * x, 2 * half, h),
                None, "", "#9FB8C8", make="context", alpha=0.25)


def model():
    m = Model("Spraybar Model", TAGS)
    P, J = S.parked()
    m.add("Spray Beam", "Beam", *pick(P, J, r"beam|manifold|water|clamp-|jet-|tie-|feed-tee"), S.P.RHO)
    m.add("Wheel Carriage L", "Carriage L", *pick(P, J, r"cl-"), S.P.RHO)
    m.add("Wheel Carriage R", "Carriage R", *pick(P, J, r"cr-"), S.P.RHO)
    m.add("Tray Floor Ref", "Tray Ref", [floor_strip()])
    m.add("Feed & Push Pole", "Feed & Pole", *pick(P, J, r"joint-|arm-|feed(?!-tee)"), S.P.RHO)
    P, J = TR.build()
    m.add("Processing Tray", "Tray", [TR.bath(GHOST), *P], J, TR.P.RHO, alpha=GHOST)

    whole = [q for q in TAGS if q not in ("Tray Ref", "Labels")]
    eye, at = m.iso((0.5, -0.78, 0.38))
    for name, on in (("Overview", whole), ("Beam", ["Beam"]), ("Carriage Assembly", ["Beam", "Carriage L", "Carriage R", "Tray Ref"])):
        m.scene(name, on, eye, at, fit="all", zoom=0.92)
    end = [t.SPRAY_BEAM_X_L, S.GY, 55.0]
    d = (0.18, -0.88, 0.44)                                   # nearly square to the bar, or the bar hides the carriage
    m.scene("One Carriage", ["Carriage L"], [c + 480 * q / sum(v * v for v in d) ** 0.5 for c, q in zip(end, d)], end)
    for name, on in (("Pole & Ball Joint", ["Beam", "Feed & Pole"]), ("Processing Tray", ["Tray", "Beam", "Carriage L", "Carriage R"])):
        m.scene(name, on, eye, at, fit="all", zoom=0.92)
    m.scene("Labeled", whole + ["Labels"], eye, at, fit="all", zoom=0.8)

    labels(m)
    return m.done()


def labels(m, tag="Labels"):
    say = lambda at, text, lead: m.label(at, text, lead, tag)                # noqa: E731
    x, y = (S.CX + t.SPRAY_BEAM_X_R) / 2, (S.GY + t.PROC_TRAY_YD_FAR) / 2                       # on the open floor, clear of the bar
    say((x, y, t.tray_floor_z(x, y)), "PROCESSING TRAY", (500, -700, 700))
    say((1400, S.GY, S.ZT), "SPRAY BEAM\n(38 sq RHS, open ends + side 3/4-in LDPE manifold)", (0, -900, 650))
    say((t.SPRAY_BEAM_X_L, S.GY, 60), "WHEEL CARRIAGE\n(saddle clamp + 2 wheels)", (-750, -350, 600))
    say((t.SPRAY_BEAM_X_R, S.GY, 60), "WHEEL CARRIAGE", (700, -350, 600))
    jet = [(a + b) / 2 for a, b in zip(*K.bounds(S.jet(S.JETS[6])))]
    say((jet[0], jet[1] + S.bow(jet[0]), t.tray_floor_z(S.CX, S.GY) - S.FLOOR + jet[2]), f"SPRAY NOZZLES\n({t.SPRAY_BAR_N_NOZZLES} half-circle jets @ {t.SPRAY_BAR_NOZZLE_PITCH}mm)", (250, -950, 380))
    say(m.middle_of("Ball joint housing"), "FEED POLE + BALL JOINT\n(igus GFSM-10, M10)", (700, -250, 800))
    say(m.middle_of("Center feed barbed tee"), "CENTER FEED\n(barbed tee, branch up)", (-600, -700, 650))
    say(m.middle_of("Manifold cable tie"), f"MANIFOLD TIES\n({t.SPRAY_MANIFOLD_TIES} nylon, {t.SPRAY_MANIFOLD_TIE_PITCH}mm apart, closer at the tee and the ends)", (-300, -600, 500))
    say(m.middle_of("Figure-8 end clamp"), "FOLD-BACK END\n(figure-8 clamp)", (300, 500, 400))
    say((t.PROC_TRAY_DRAIN_X, t.PROC_TRAY_YD_NEAR + t.PROC_TRAY_SUMP_D / 2, t.PROC_TRAY_SHEET_T), "DRAIN SUMP", (200, -600, 450))
