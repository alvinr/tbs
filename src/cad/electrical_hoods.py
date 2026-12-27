# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""electrical_hoods.py — the five sheet-aluminum hoods that keep the electrical panel's lights off the film: three pockets, a collar and a screen.
Each is given as boxes in container coordinates (both 3D builders place them) and as the flat blank it is folded from (the sheet draws it).

A folded length is measured over the outside of its bends; a blank is those lengths less HOOD_BEND_OFF at each bend.
"""
import tbs_constants as t

T, PAD, OFF = t.HOOD_T, t.HOOD_TAPE_T, t.HOOD_BEND_OFF
W, D, DOWN, UP = t.HOOD_POCKET
LIP = t.HOOD_LIP
FRONT = t.EP_CTRL_FACE_YD
_INV_TOP = t.INVERTER_Z + t.INVERTER_H

LIGHTS = {"solar charger": [(t.MPPT_X + t.MPPT_LED[0] + s * t.MPPT_LED_PITCH, FRONT + t.MPPT_PLATE_T + t.MPPT_D, t.MPPT_Z + t.MPPT_LED[1]) for s in (-1, 0, 1)],
          **{f"fan {c} converter": [(t.FAN_CONV_X[c] + t.FAN_CONV_LED[0], FRONT + t.FAN_CONV_D, t.FAN_CONV_Z + t.FAN_CONV_LED[1])] for c in "AB"},
          "inverter": [(t.INVERTER_X + dx, t.EP_FACE_YD + t.INV_LED_YD, _INV_TOP) for dx in t.INV_LED_DX]}
POCKETS = ("solar charger", "fan A converter", "fan B converter")


def pocket(unit):
    """Open at the top, closed at the front, both sides and the bottom; one lip, on its +X side, stands on the tape, which runs in
    under that side's edge and shuts the gap."""
    x, y, z = LIGHTS[unit][len(LIGHTS[unit]) // 2]
    x0, x1, z0, h = x - W / 2, x + W / 2, z - DOWN, DOWN + UP
    return ([(x0, y + D - T, z0, W, T, h), (x0 + T, y, z0, W - 2 * T, D - T, T), (x0, y, z0, T, D - T, h), (x1 - T, y + PAD, z0, T, D - PAD - T, h), (x1, y + PAD, z0, LIP, T, h)],
            [(x1 - T, y, z0, t.HOOD_TAPE_W, PAD, h)])


def collar():
    """Round the inverter's two lights, on its top end; one lip on the −X side, and its lap taped shut on the +X side."""
    (x0, x1), (y0, y1), z, h = t.HOOD_COLLAR_X, t.HOOD_COLLAR_YD, _INV_TOP, t.HOOD_COLLAR_H
    d, lap = y1 - y0, x1 + PAD
    return ([(x0, y0, z, lap + T - x0, T, h), (x0, y1 - T, z, x1 - x0, T, h), (x1 - T, y0 + T, z, T, d - 2 * T, h), (x0, y0 + T, z + PAD, T, d - 2 * T, h - PAD),
             (x0 - LIP, y0 + T, z + PAD, LIP, d - 2 * T, T), (lap, y0 + T, z, T, LIP - T, h)],
            [(x0 + T - t.HOOD_TAPE_W, y0 + T, z, t.HOOD_TAPE_W, d - 2 * T, PAD), (x1, y0 + T, z, PAD, t.HOOD_TAPE_W, h)])


def screen():
    """In front of the shore charger, hung behind the fascia's lower edge; its +X side is bent back."""
    x, w = t.HOOD_SCREEN_X
    z0, z1 = t.HOOD_SCREEN_Z
    y1 = FRONT - t.EP_FACE_YD
    return [(x, y1 - T, z0, w, T, z1 - z0), (x + w - T, y1 - t.HOOD_SCREEN_BACK, z0, T, t.HOOD_SCREEN_BACK - T, z1 - z0)], []


HOODS = {**{u: pocket(u) for u in POCKETS}, "inverter": collar(), "shore charger": screen()}
SCREWS = [(x, t.HOOD_SCREW_Z) for x in t.HOOD_SCREW_X]


def pocket_blank():
    """(outline, bend lines): u along the wrap from the far side, v up from the floor's outside."""
    a = D - OFF / 2
    b = a + W - OFF
    c = b + D - PAD - OFF
    end, h, fold, half = c + LIP + T - OFF / 2, DOWN + UP, OFF / 2, W / 2 - T - 0.2
    p, q = (a + b) / 2 - half, (a + b) / 2 + half
    return [(0, 0), (p, 0), (p, OFF - D), (q, OFF - D), (q, 0), (end, 0), (end, h), (0, h)], [((a, 0), (a, h)), ((b, 0), (b, h)), ((c, 0), (c, h)), ((p, fold), (q, fold))]


def collar_blank():
    """u along the wrap, starting at the +X side; v up from the case. The lip hangs from the −X side."""
    (x0, x1), (y0, y1), h = t.HOOD_COLLAR_X, t.HOOD_COLLAR_YD, t.HOOD_COLLAR_H
    d, w = y1 - y0, x1 - x0
    a = d - OFF / 2
    b = a + w - OFF
    c = b + d - OFF
    e = c + w + PAD + T - OFF
    end, low, fold, half = e + LIP - OFF / 2, PAD - (LIP + T - OFF), PAD + OFF / 2, d / 2 - T
    p, q = (b + c) / 2 - half, (b + c) / 2 + half
    return [(0, 0), (p, 0), (p, low), (q, low), (q, 0), (end, 0), (end, h), (0, h)], [((a, 0), (a, h)), ((b, 0), (b, h)), ((c, 0), (c, h)), ((e, 0), (e, h)), ((p, fold), (q, fold))]


def screen_blank():
    """u from the fascia's shelf side, v up."""
    (_, w), (z0, z1) = t.HOOD_SCREEN_X, t.HOOD_SCREEN_Z
    a, h = w - OFF / 2, z1 - z0
    end = a + t.HOOD_SCREEN_BACK - OFF / 2
    return [(0, 0), (end, 0), (end, h), (0, h)], [((a, 0), (a, h))]
