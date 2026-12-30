#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
generate_proposal_images.py — the 3D pictures in the proposal brochure (docs/assets/proposal/*.jpg).

The geometry comes from two of the site's 3D models, docs/models3d/overview.bin and film-plane-mechanism.bin. The script
is not registered in dependencies.yml, as it needs pyvista: `lint.py --cascade` will not list it, so re-run it by hand
after a design change that shows in the pictures, once those models are rebuilt.

Labels use the macOS Helvetica and Menlo fonts.

    python3 src/generators/generate_proposal_images.py                 # all brochure pictures
    python3 src/generators/generate_proposal_images.py view-light      # some of them
    python3 src/generators/generate_proposal_images.py --a3 <folder>   # + 300 dpi A3 PNGs and PDF
    python3 src/generators/generate_proposal_images.py systems --out <folder>   # held draft, by name only
"""
import argparse
import gzip
import importlib.util
import json
import math
import multiprocessing
import os
import random
import struct
import sys
import tempfile
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from tbs_constants import (C_WID, DIAGRAMS_DIR, FP_FRAME_H, FP_FRAME_W, FP_IMAGE_H, FP_IMAGE_W, IBC_NOMINAL_GAL,
                           MAX_SWING_AT_FULL_TILT, MAX_SWING_DEG, MAX_TILT_DEG, PH_D, PH_H, PH_INBOARD, PH_X)
from tbs_version import current_version

OUT_DIR = os.path.join(DIAGRAMS_DIR, "proposal")
MODELS_DIR = os.path.join(os.path.dirname(DIAGRAMS_DIR), "models3d")
A3_W, A3_H, DPI = 4961, 3508, 300
HELVETICA, MENLO = "/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Menlo.ttc"
INK, PINK = "#111111", "#C0005F"

PIN = np.array([PH_X, PH_INBOARD, PH_H])
HALF_W, HALF_H = FP_IMAGE_W / 2, FP_IMAGE_H / 2
FRAME_HALF_W, FRAME_HALF_H = FP_FRAME_W / 2, FP_FRAME_H / 2
MID_Y = C_WID / 2
FILM_FACE_Y = 2231.0      # film face in the exported model with the plane racked fully back
FILM_FACE_DY = -8.0       # film face, measured from the model's plane frame toward the pinhole
JOINT_INSET = 26.0        # corner joint inboard of the film-frame edge
SCENE_W, SCENE_H = 14400.0, 7200.0      # the painted landscape on the flat film plane, mm (2mm per pixel)


# -- 3D models -------------------------------------------------------------------
class Model:
    """One of the site's 3D models. A part is [name, parent, tags, node, color, opacity, first vertex, vertices, first index, indices]."""

    def __init__(self, folder, name):
        path = os.path.join(folder, name + ".bin")
        if not os.path.exists(path):
            sys.exit(f"{path} not found: --models must hold the site's 3D models")
        with gzip.open(path) as f:
            data = f.read()
        n = struct.unpack("<I", data[:4])[0]
        head = json.loads(data[4:4 + n])
        self.parts, self.nodes, self.calc = head["parts"], head.get("nodes", []), head.get("calc", {})
        self.v = np.frombuffer(data, "<f4", head["nv"] * 3, 4 + n).reshape(-1, 3)
        self.i = np.frombuffer(data, "<u4", offset=4 + n + head["nv"] * 12)

    def verts(self, p):
        return self.v[p[6]:p[6] + p[7]]

    def tris(self, p):
        return self.i[p[8]:p[8] + p[9]].reshape(-1, 3).astype(np.int64)

    def box_key(self, p):
        v = self.verts(p)
        return tuple(np.r_[v.min(0), v.max(0)].round(-1).astype(int))

    def node(self, name):
        hits = [k for k, x in enumerate(self.nodes) if x["name"] == name]
        if len(hits) != 1:
            sys.exit(f"model node '{name}': {len(hits)} found, expected 1 (the export has changed)")
        return hits[0]


def tag_of(p):
    return p[2][0] if p[2] else ""


class FilmPlane:
    """Poses the whole film plane with the exported model's own motion formulas."""
    MATH = {"__builtins__": {}, "SIN": lambda a: np.sin(np.radians(a)), "COS": lambda a: np.cos(np.radians(a)), "ABS": abs}
    JOINTS = np.array([(sx * (FRAME_HALF_W - JOINT_INSET), 0, sz * (FRAME_HALF_H - JOINT_INSET))
                       for sx in (-1, 1) for sz in (-1, 1)])

    def __init__(self, folder):
        self.m = Model(folder, "film-plane-mechanism")
        still = {self.m.node("Corners"), self.m.node("Film Plane")}
        self.moving = {self.m.box_key(p) for p in self.m.parts if p[3] in still}

    def _matrix(self, i, at):
        x, T, rot = self.m.nodes[i], np.eye(4), None
        T[:3] = x["T"]
        o = T[:3, 3].copy()
        for k in ("x", "y", "z", "rotx", "roty", "rotz"):
            if k not in x:
                continue
            a = eval(x[k].replace("true", "True"), {"at": at, **self.MATH})
            if len(k) == 1:
                o["xyz".index(k)] = a
            else:
                c, s = self.MATH["COS"](a), self.MATH["SIN"](a)
                j = [(1, 2), (2, 0), (0, 1)]["xyz".index(k[3])]
                rot = np.eye(4)
                rot[j[0], j[0]] = rot[j[1], j[1]] = c
                rot[j[0], j[1]], rot[j[1], j[0]] = -s, s
        if rot is not None:
            T = rot
        T[:3, 3] = o
        return T if x["parent"] is None else self._matrix(x["parent"], at) @ T

    def _under(self, i, root):
        while i is not None:
            if i == root:
                return True
            i = self.m.nodes[i]["parent"]
        return False

    def posed(self, kind, move):
        """-> [(part, vertices, triangles)], film matrix. kind = Tilt | Swing | Combo; move = fraction (-1..1) of that
        motion's limit. The plane is pushed as far back as the rails allow."""
        def at(k):
            if k == f"WholePlane{kind}.move":
                return move
            return eval(self.m.calc[k], {"at": at, **self.MATH}) if k in self.m.calc else 0.0
        root = self.m.node(f"Whole plane {kind}")
        frame = self._matrix(self.m.node(f"Plane frame {kind}"), at)
        back = np.eye(4)
        back[1, 3] = (FILM_FACE_Y - MID_Y) - (self.JOINTS @ frame[:3, :3].T)[:, 1].max()
        ids = {i for i in range(len(self.m.nodes)) if self._under(i, root)}
        cache, out = {}, []
        for p in self.m.parts:
            if p[3] not in ids:
                continue
            if p[3] not in cache:
                shift = np.eye(4)
                shift[:3] = self.m.nodes[p[3]]["shift"]
                cache[p[3]] = back @ self._matrix(p[3], at) @ shift
            M = cache[p[3]]
            out.append((p, self.m.verts(p) @ M[:3, :3].T + M[:3, 3], self.m.tris(p)))
        return out, back @ frame


def tilt_swing(M):
    """(tilt, swing) in degrees of a posed film matrix, unsigned."""
    nx, ny, nz = M[:3, 1]
    return abs(math.degrees(math.asin(nz))), abs(math.degrees(math.atan2(nx, ny)))


def feet_inches(mm):
    ft, inch = divmod(round(mm / 25.4), 12)
    return f"{ft}'{inch}\""


# -- The invented landscape --------------------------------------------------------
def paint_scene(path):
    rng = random.Random(11)
    w, h = round(SCENE_W / 2), round(SCENE_H / 2)
    horizon, ox = h // 2, 900
    im = Image.new("RGB", (w, h))
    px = ImageDraw.Draw(im)
    for y in range(h):
        t = max(0, min(1, (y - horizon + 900) / 1000))
        px.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((10, 34, 88), (70, 122, 182))))

    def ridge(base, amp, col, f, ph):
        crest = [(x, horizon + base - amp * (math.sin((x - ox) * f + ph) + .5 * math.sin((x - ox) * f * 2.7 + ph * 2)
                                             + .2 * math.sin((x - ox) * f * 7 + ph))) for x in range(0, w + 8, 8)]
        px.polygon([(0, h)] + crest + [(w, h)], fill=col)
    ridge(-60, 60, (118, 158, 204), .0062, .6)
    ridge(0, 38, (158, 190, 222), .0094, 2.1)
    ridge(60, 12, (204, 221, 237), .012, 4)
    ridge(260, 16, (216, 230, 243), .005, 1)

    def tree(x, y, size):
        x, y = x + ox, y + horizon
        px.polygon([(x - size * .035, y), (x + size * .035, y), (x + size * .015, y - size * .5),
                    (x - size * .015, y - size * .5)], fill=(242, 247, 251))
        for _ in range(170):
            a, r = rng.random() * 6.28, rng.random() ** .5 * size * .3
            s = size * (.025 + .03 * rng.random())
            cx, cy = x + math.cos(a) * r, y - size * .64 + math.sin(a) * r * 1.05
            leaf = rng.choice([(246, 250, 252), (230, 240, 247), (208, 225, 239), (186, 210, 231)])
            px.ellipse([cx - s, cy - s, cx + s, cy + s], fill=leaf)
    for x, y, size in ((2050, 190, 520), (3330, 210, 600), (2420, 130, 170), (2900, 125, 150), (3010, 130, 200),
                       (1500, 260, 700), (900, 170, 330), (4100, 250, 640), (4650, 160, 300), (400, 260, 760),
                       (5050, 280, 800), (-350, 230, 560), (5750, 210, 520)):
        tree(x, y, size)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(path)


# -- What each picture shows ---------------------------------------------------------
UP, SHELL = (0, 0, 1), (203, 202, 197)


def cut_x(x, s=1): return ((x, 0, 0), (s, 0, 0))
def cut_y(y, s=1): return ((0, y, 0), (0, s, 0))
def cut_z(z, s=1): return ((0, 0, z), (0, 0, s))


# The model stands with its shutter closed; the pictures show an exposure, with the slide out.
SHUTTER_SHUT = ("Dark slide", "Shutter transport screw")


def shown(p, planes=(), hide=()):
    """-> (color, opacity, cutting planes), or None to leave the part out."""
    tag = tag_of(p)
    if tag in {"Image Cone", "Optical Cone", "Cargo Doors"} or tag in hide or "turn arrow" in p[0] or p[0] == "Muslin" or p[0].startswith(SHUTTER_SHUT):
        return None
    col, al = p[4], p[5]
    if tag in ("Shell", "Shell Far"):
        col, al = SHELL, 1.0
    if p[0].startswith("ACM backing"):
        al = 1.0
    return col, al, planes


def pick_front_board(p, v):
    """The front board from inside, with the shutter closed behind it so that the hole shows dark."""
    return (p[4], p[5], ()) if p[0] == "Dark slide" else pick_tags({"Pinhole"}, wall=True)(p, v)


def pick_whole(p, v):
    near = v[:, 1].max() < 420 and v[:, 0].min() > -5 and (v[:, 0].max() < 4640 or v[:, 2].min() > 2300)
    if tag_of(p) in ("Evap Cooler", "Solar Array"):
        near = False
    side = "near side wall" in p[0] or "near top side rail" in p[0]
    return shown(p, (cut_z(1420),) if near or side else ())


def pick_lengthwise(p, v):
    if tag_of(p) == "Spray Bar":
        return shown(p, (), {"Solar Array"})
    return shown(p, (cut_y(1262 if v[:, 0].min() > 4600 else 1180),), {"Solar Array"})


def pick_through_pinhole(p, v):
    if "coil" in (p[0] + p[1]).lower():
        return None
    return shown(p, (cut_x(PH_X, -1),), {"Solar Array"})


def pick_corner(p, v):
    return shown(p, (), {"Solar Array", "Electrical", "Plumbing Panel", "Light Trap", "IBC Stack"})


def pick_system(tags, water=False):
    def f(p, v):
        tag = tag_of(p)
        if tag in ("Shell", "Shell Far"):
            return (150, 156, 162), .10, ()
        if tag == "Shell Floor":
            return (214, 214, 210), 1.0, ()
        if tag not in tags:
            return None
        if water and v[:, 1].max() < 60 and np.ptp(v[:, 0]) > 250 and np.ptp(v[:, 2]) > 800:
            return p[4], .22, ()
        return shown(p)
    return f


def pick_tags(tags, ghost=("Shell", "Shell Far"), wall=False, extra=lambda p, v: True):
    """Only these tags, inside a faint container, or against the solid pinhole wall (wall=True)."""
    def f(p, v):
        tag = tag_of(p)
        if tag in ghost:
            if wall:
                return (SHELL, 1.0, ()) if "near side wall" in p[0] else None
            return (150, 156, 162), .09, ()
        if tag == "Shell Floor":
            return (222, 222, 218), 1.0, ()
        return shown(p) if tag in tags and extra(p, v) else None
    return f


def phase_of(p, v):
    """The building phase (docs/proposal-brochure.md, The order of building) that puts this part in."""
    tag = tag_of(p)
    if tag == "Light Trap" and v[:, 0].min() <= -120:
        return 5
    if p[0].startswith(("Depth rail", "Rail lip")):
        return 3
    return next((n for n, tags in PHASES.items() if tag in tags), None)


def pick_phase(now):
    """The container after phase `now`: that phase's parts in color, what was there already in gray."""
    def f(p, v):
        tag = tag_of(p)
        if tag == "Shell Far":
            return None
        if tag == "Shell":
            return (150, 156, 162), .12, ()
        if tag == "Shell Floor":
            return (222, 222, 218), 1.0, ()
        phase, style = phase_of(p, v), shown(p)
        if phase is None or phase > now or style is None:
            return None
        col, al, planes = style
        if p[0].startswith("ACM backing"):
            return (70, 122, 182), .16, planes
        if phase < now:
            gray = sum(col) / 3
            col = tuple(round(.12 * c + .28 * gray + .60 * 214) for c in col)
        return col, al, planes
    return f


# View keys: cam = (position, look-at, up, view angle); marks = (text, model point or (x, z) on the film, Top/Bottom row);
# pose = (Tilt|Swing|Combo, fraction of the limit); film / light = cutting planes for the picture on the film and for the light cone;
# people = (x, y, z, turn); ghost = arrows from the flat position; fs = label scale; top / bot = label row offsets.
INDOOR = [((-1000, 8000, 7000), .7), ((8000, 6000, 4000), .4), ((3000, 1200, 12000), .3)]
PIN_CUT = (cut_x(PH_X, -1),)
SECTION = dict(pick=pick_through_pinhole, film=PIN_CUT, light=PIN_CUT, size=(1640, 1900), fs=1.6, top=12, bot=12,
               cam=((-2100, 700, 1950), (3000, 1180, 1190), UP, 37))
VIEW = dict(size=(2000, 1250), fs=1.0)
BUILD = dict(VIEW, cam=((7800, 10360, 5600), (2550, 1360, 850), UP, 32),
             lights=[((8100, 9400, 9000), .55), ((-3900, 6400, 6000), .32), ((3000, 1200, 12000), .2)])
SYSTEM = dict(size=(1500, 940), cam=((-3100, -8300, 6100), (2020, -150, 760), UP, 30))
PHASES = {1: {"IBC Rack", "IBC Stack", "Light Trap", "Pivot Axle", "Light Seal"},
          3: {"Walkways", "Combined Plate", "Processing Tray", "Plumbing Panel", "Water Plumbing", "Water Hookups"},
          4: {"Electrical", "Lighting", "Fans", "Fan Wiring", "EP Ext Wiring", "Shelf", "Evap Cooler"},
          5: {"Film Plane", "Pinhole", "Spray Bar"}}

VIEWS = {
    "whole": dict(
        sheet_title="1  The whole camera, opened up", pick=pick_whole, pose=("Tilt", 0), film=(), light=(),
        people=[(-700, 150, 0, 30)], cam=((-2600, -9200, 6900), (1980, 60, 930), UP, 32), fs=1.85, top=105, bot=30,
        marks=[("Revolving light-trap\ndoor", (-420, 1181, 2200), "T"),
               (f"Image on {feet_inches(FP_IMAGE_W)} × {feet_inches(FP_IMAGE_H)}\nof cotton muslin", (-900, 600), "T"),
               (f"Four {IBC_NOMINAL_GAL}-gallon\nprocessing tanks", (5300, 1816, 2150), "T"),
               ("600W solar array", (1174, -1439, 423), "B"), ("Evaporative cooler", (1330, -384, 500), "B"),
               (f"Pinhole, Ø{PH_D}mm", (2442, 0, 1253), "B")]),
    "lengthwise": dict(
        sheet_title="2  Cut lengthwise, looking at the pinhole wall", pick=pick_lengthwise, lights=INDOOR,
        people=[(820, 420, 140, 180)], cam=((2560, 9200, 2700), (2560, 600, 1130), UP, 32.6), fs=1.85, top=215, bot=205,
        marks=[("Processing tanks\nand pump corridor", (5300, 546, 1900), "T"),
               ("Three-stage\nwater recycling", (3638, 200, 2100), "T"),
               ("Solar charging, battery\nand controls", (2030, 180, 1500), "T"),
               ("Cooled air inlet", (1330, 180, 1900), "T"), ("Revolving light-trap\ndoor", (-420, 1170, 2050), "T"),
               ("Pumps", (5003, 1170, 1030), "B"), ("Spray bar, rolls\nacross the tray", (3350, 1200, 62), "B"),
               ("Pinhole", (2442, 60, 1253), "B"),
               ("Folding chemistry\nshelf", (1480, 240, 1060), "B"), ("Walkway", (350, 900, 140), "B")]),
    "tilt": dict(
        SECTION, pose=("Tilt", -30 / MAX_TILT_DEG), ghost=[((2470, 2200, 330), (2470, 1800, 200), (2470, 1330, 380))],
        marks=[("The image forms\nupside down", (700, 300), "T"),
               ("Water filters", (3230, 170, 2000), "T"),
               (f"Film tilts up to {MAX_TILT_DEG:.0f}°\neach way", (2470, 1790, 278), "B"),
               ("Light from\nthe pinhole", (2442, 800, 1000), "B"), ("Pinhole", (2442, 24, 1253), "B")]),
    "swing": dict(
        SECTION, pose=("Swing", -20 / MAX_SWING_DEG), ghost=[((4529, 2180, 2420), (4600, 1500, 2470), (4400, 880, 2420))],
        marks=[(f"Film swings up to {MAX_SWING_DEG:.0f}°\neach way", (4550, 1700, 2446), "T"),
               ("Processing tanks", (4693, 500, 2150), "T"), ("Walkway", (2700, 2130, 140), "B"),
               ("Developing tray", (2700, 1100, 40), "B"), ("Spray bar, parked", (2442, 322, 62), "B")]),
    "combo": dict(
        SECTION, pose=("Combo", -.7),
        ghost=[((2470, 2200, 330), (2470, 1800, 200), (2470, 1330, 380)),
               ((4529, 2180, 2420), (4600, 1700, 2470), (4500, 1300, 2420))],
        marks=[(f"Both at once: up to {MAX_TILT_DEG:.0f}° of tilt\nwith {MAX_SWING_AT_FULL_TILT:.0f}° of swing", (4560, 1720, 2446), "T"),
               ("Each corner slides\non its own rail", (4640, 1500, 240), "B")]),
    "view-pinhole": dict(VIEW, pick=pick_front_board, lights=INDOOR,
                         cam=((2000, 1000, 1560), (2442, 20, 1253), UP, 21.5)),
    "view-film": dict(VIEW, pick=pick_tags({"Film Plane"}), film=(), light=(),
                      cam=((-900, -5200, 3300), (2480, 1300, 1150), UP, 31)),
    "view-corner": dict(VIEW, pick=pick_corner, film=(), cam=((3500, 1150, 900), (4530, 2270, 330), UP, 30)),
    "view-light": dict(
        VIEW, pick=pick_tags({"Light Trap", "Pivot Axle", "Light Seal"}, ghost=()), people=[(-1250, 250, 0, 60)],
        cam=((-5600, -2300, 2900), (-250, 1050, 1080), UP, 30), top=30, bot=20,
        marks=[("Punch-out bay", (-890, 1300, 2200), "T"), ("Revolving drum", (-700, 1050, 1500), "T"),
               ("Hinged panel", (-35, 480, 1900), "T"), ("Fan inlet", (-35, 420, 760), "T")]),
    "view-tanks": dict(
        VIEW, pick=pick_tags({"IBC Rack", "IBC Stack", "Water Hookups", "Water Plumbing"}), people=[(3700, 1500, 0, 90)],
        cam=((900, -3300, 3300), (4900, 1150, 1120), UP, 33), top=20, bot=20,
        marks=[("Clean water, two tanks", (5200, 1800, 2330), "T"), ("Plumbing corridor", (4800, 1181, 2000), "T"),
               ("Used water", (5293, 60, 600), "B"), ("Waste", (4700, 1850, 600), "B")]),
    "view-tray": dict(
        VIEW, pick=pick_tags({"Processing Tray", "Spray Bar", "Walkways", "Combined Plate"},
                             extra=lambda p, v: not (v[:, 1].max() < 200 and v[:, 2].max() > 400)),
        people=[(2700, 170, 140, 180)], cam=((-700, 6200, 3500), (2450, 1100, 330), UP, 33)),
    "view-filters": dict(VIEW, pick=pick_tags({"Plumbing Panel", "Pinhole"}, wall=True, extra=lambda p, v: v[:, 0].max() < 4700),
                         lights=INDOOR, cam=((3300, 4600, 1700), (3480, 0, 1180), UP, 32)),
    "view-power": dict(VIEW, pick=pick_tags({"Electrical", "Shelf", "Pinhole", "Evap Cooler"}, wall=True,
                                            extra=lambda p, v: v[:, 1].min() > -70),
                       lights=INDOOR, cam=((2300, 3700, 1650), (1790, 0, 1180), UP, 36)),
    "view-air": dict(
        VIEW, pick=pick_tags({"Fans", "Evap Cooler", "Solar Array", "Fan Wiring", "EP Ext Wiring", "Lighting", "Electrical"}),
        people=[(-900, -900, 0, 40)], cam=((-3000, -8300, 5200), (2500, -100, 900), UP, 33), top=20, bot=20,
        marks=[("Red safelight strips", (2270, 900, 2381), "T"), ("Power panel", (1950, 100, 1700), "T"),
               ("Exhaust fan", (5700, 1181, 2200), "T"), ("Intake fan", (200, 330, 650), "B"),
               ("Evaporative cooler", (1330, -384, 500), "B"), ("600W solar array", (1174, -1439, 423), "B")]),
    "view-walk": dict(VIEW, pick=pick_tags({"Walkways", "Combined Plate"}),
                      cam=((-1300, -4300, 3900), (2450, 1180, 0), UP, 33)),
    **{f"build-{n}": dict(BUILD, pick=pick_phase(n)) for n in PHASES},
    "system-camera": dict(SYSTEM, title="Camera and light trap", film=(), light=(), pick=pick_system(
        {"Pinhole", "Film Plane", "Combined Plate", "Light Trap", "Pivot Axle", "Light Seal"})),
    "system-water": dict(SYSTEM, title="Water", pick=pick_system(
        {"Processing Tray", "Spray Bar", "Plumbing Panel", "IBC Stack", "Water Hookups", "Water Plumbing"}, water=True)),
    "system-power": dict(SYSTEM, title="Power and light", pick=pick_system(
        {"Electrical", "Lighting", "Solar Array", "Fan Wiring", "EP Ext Wiring"})),
    "system-body": dict(SYSTEM, title="Structure, walkways and air", pick=pick_system(
        {"Walkways", "Combined Plate", "IBC Rack", "Evap Cooler", "Fans", "Shelf"})),
}

# Output name -> the views it is made of. The A3 sheets are (sheet, view, title-block title, subtitle).
SHEETS = {
    "1-whole-camera": (1, ("whole",), "The whole camera, opened up", "3D CUTAWAY FROM THE PINHOLE SIDE"),
    "2-lengthwise-section": (2, ("lengthwise",), "Cut lengthwise", "3D SECTION, LOOKING AT THE PINHOLE WALL"),
    "3-swing-and-tilt": (3, ("swing", "tilt", "combo"), "Film swing and tilt",
                         "3D SECTION THROUGH THE PINHOLE, WITH SIMULATED PICTURES"),
}
# A3 sheets that go into the brochure as a plain picture: no title block, under this title.
PLAIN = {"1-whole-camera": "Camera Overview", "2-lengthwise-section": "Sectional View"}
PICTURES = {**{k: s[1] for k, s in SHEETS.items()}, **{k: (k,) for k in VIEWS if k.startswith(("view-", "build-"))}}
DRAFTS = {"systems": tuple(k for k in VIEWS if k.startswith("system-"))}


# -- Rendering -------------------------------------------------------------------------
# Spray-bar parts left out of the posed sections: drawn at mid-tray, they would stand in the light cone.
SPRAY_LOOSE = ("Arm ", "pole", "Pole", "cable tie spray", "Hose cable", "Feed hose", "supply hose", "Clamp collar",
               "jam nut", "Ball stud")
SPRAY_PARK_DY = -860
LIGHTEN = .16


def helvetica(size, bold=True):
    return ImageFont.truetype(HELVETICA, size, index=1 if bold else 0)


def posed_items(model, film_plane, pose):
    """The overview with its film plane swapped for the posed one, and the spray bar rolled to its parked end."""
    moved, M = film_plane.posed(*pose)
    items = []
    for p in model.parts:
        v = model.verts(p)
        if tag_of(p) == "Film Plane" and model.box_key(p) in film_plane.moving:
            continue
        if tag_of(p) == "Spray Bar":
            if any(w in p[0] for w in SPRAY_LOOSE):
                continue
            if v[:, 1].min() > 1000 and v[:, 2].max() < 130 and "trunk" not in p[0].lower():
                v = v + np.array([0, SPRAY_PARK_DY, 0], "f4")
        items.append((p, v, model.tris(p)))
    return items + [((p[0], p[1], ["Film Plane", "moved"], *p[3:]), v, t) for p, v, t in moved], M


def render(key, models, work):
    """Draw one view -> work/<key>.png."""
    import pyvista as pv
    view, t0 = VIEWS[key], time.time()
    w, h = view.get("size", (A3_W, 3260))
    model, M = Model(models, "overview"), None
    if "pose" in view:
        items, M = posed_items(model, FilmPlane(models), view["pose"])
    else:
        items = [(p, model.verts(p), model.tris(p)) for p in model.parts]

    def clip(m, planes):
        for o, n in planes:
            if m.n_cells:
                m = m.clip(normal=n, origin=o, invert=True)
        return m if isinstance(m, pv.PolyData) else m.extract_surface()

    def merged(parts):
        vs, fs, first = [], [], 0
        for v, t in parts:
            vs.append(v)
            fs.append(np.c_[np.full(len(t), 3), t + first])
            first += len(v)
        return pv.PolyData(np.vstack(vs), np.vstack(fs).ravel())

    def person(x, y, z, turn=0):
        def limb(a, b, r):
            a, b = np.array(a, float), np.array(b, float)
            return pv.Capsule(center=(a + b) / 2, direction=b - a + 1e-6, radius=r,
                              cylinder_length=float(np.linalg.norm(b - a)), resolution=24)
        body = [pv.Sphere(radius=105, center=(0, 0, 1640)), limb([0, 0, 950], [0, 0, 1330], 135)]
        for s in (-1, 1):
            body += [limb([s * 85, 0, 70], [s * 75, 0, 860], 68), limb([s * 195, 0, 1370], [s * 225, -40, 850], 45),
                     limb([s * 85, 0, 50], [s * 85, -110, 45], 45)]
        return body[0].merge(body[1:]).extract_surface(algorithm="dataset_surface").rotate_z(turn).translate((x, y, z))

    groups = {}
    for p, v, t in items:
        style = view["pick"](p, v)
        if style:
            groups.setdefault((tuple(style[0]), style[1], tuple(style[2])), []).append((v, t))
    pl = pv.Plotter(off_screen=True, window_size=(w, h), lighting="none")
    pl.set_background("white")
    eye, look, up, angle = view["cam"]
    outdoor = [((-3000, -7000, 9000), .7), ((9000, -4000, 6000), .35), ((3000, 1200, 12000), .35)]
    for pos, power in view.get("lights", outdoor):
        pl.add_light(pv.Light(position=pos, focal_point=look, intensity=power, light_type="scene light"))
    pl.add_light(pv.Light(light_type="headlight", intensity=.28))
    for (col, al, planes), parts in groups.items():
        m, edges = merged(parts), None
        if al >= .99:
            edges = m.clean(tolerance=1e-7).extract_feature_edges(30, boundary_edges=False, non_manifold_edges=False,
                                                                   manifold_edges=False)
        m = clip(m, planes)
        if not m.n_cells:
            continue
        kw = dict(color=[(x + (255 - x) * LIGHTEN) / 255 for x in col], opacity=al, ambient=.36, diffuse=.8, specular=.05)
        if planes and al >= .99:
            kw["backface_params"] = dict(color="#E2654B", ambient=1.0, diffuse=0.0, specular=0)
        pl.add_mesh(m, **kw)
        if edges is not None and edges.n_cells:
            for o, n in planes:
                if edges.n_cells:
                    edges = edges.clip(normal=n, origin=o, invert=True)
            if edges.n_cells:
                pl.add_mesh(edges, color="#1c1c1c", line_width=w / 2400, opacity=.45, lighting=False)

    if M is None:
        M = np.eye(4)
        M[:3, 3] = (PH_X, FILM_FACE_Y + 5, PH_H)

    def on_film(x, z):
        return M[:3, :3] @ np.array([x, FILM_FACE_DY, z]) + M[:3, 3]
    if "film" in view:
        gx, gz = np.meshgrid(np.linspace(-HALF_W, HALF_W, 121), np.linspace(-HALF_H, HALF_H, 61))
        flat = np.c_[gx.ravel(), np.full(gx.size, FILM_FACE_DY), gz.ravel()] @ M[:3, :3].T + M[:3, 3]
        q = pv.StructuredGrid(*[c.reshape(61, 121, 1) for c in flat.T]).extract_surface(algorithm="dataset_surface").triangulate()
        q = clip(q, view["film"])
        dx, dz = project(np.asarray(q.points, float))
        q.active_texture_coordinates = np.c_[.5 + dx / SCENE_W, .5 - dz / SCENE_H]
        tc = q.active_texture_coordinates
        assert tc.min() >= 0 and tc.max() <= 1, "the film sees past the edge of the painted scene"
        pl.add_mesh(q, texture=pv.read_texture(os.path.join(work, "scene.png")), ambient=.78, diffuse=.26)
    if "light" in view:
        cone = np.array([PIN, *(on_film(x, z) for x, z in ((-HALF_W, -HALF_H), (HALF_W, -HALF_H), (HALF_W, HALF_H),
                                                           (-HALF_W, HALF_H)))])
        for f in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)):
            m = clip(pv.PolyData(cone, [3, *f]), view["light"])
            if m.n_cells:
                pl.add_mesh(m, color="#FFD24A", opacity=.13, lighting=False)
        for i in range(1, 5):
            if all((cone[i] - np.array(o)) @ np.array(n) <= 0 for o, n in view["light"]):
                pl.add_mesh(pv.Line(cone[0], cone[i]), color="#E8A800", line_width=3, lighting=False)
    if "ghost" in view:
        flat = [np.array([PH_X + x, FILM_FACE_Y - 2, PH_H + z]) for x, z in (
            (-FRAME_HALF_W, -FRAME_HALF_H), (FRAME_HALF_W, -FRAME_HALF_H), (FRAME_HALF_W, FRAME_HALF_H),
            (-FRAME_HALF_W, FRAME_HALF_H))]
        for i in range(4):
            a, b = flat[i], flat[(i + 1) % 4]
            dashes = int(np.linalg.norm(b - a) // 130)
            for j in range(dashes):
                m = clip(pv.Cylinder(center=a + (b - a) * (j + .3) / dashes, direction=b - a, radius=9, height=78,
                                     resolution=10), view["film"])
                if m.n_cells:
                    pl.add_mesh(m, color="#D4006E", lighting=False)
        for a, mid, b in view["ghost"]:
            a, mid, b = (np.array(q, float) for q in (a, mid, b))
            t = np.linspace(0, .86, 30)[:, None]
            arc = (1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t ** 2 * b
            tip = b - arc[-1]
            pl.add_mesh(pv.Spline(arc, 60).tube(radius=16), color="#D4006E", ambient=.6)
            pl.add_mesh(pv.Cone(center=arc[-1] + tip * .5, direction=tip, height=float(np.linalg.norm(tip)), radius=50,
                                resolution=30), color="#D4006E", ambient=.6)
    for q in view.get("people", []):
        pl.add_mesh(person(*q), color="#5a6570", ambient=.4, diffuse=.75, smooth_shading=True)

    pl.camera.position, pl.camera.focal_point, pl.camera.up, pl.camera.view_angle = eye, look, up, angle
    pl.enable_depth_peeling(8)
    pl.enable_anti_aliasing("ssaa")
    pl.enable_ssao(radius=160, bias=8, kernel_size=64, blur=True)
    pl.camera.reset_clipping_range()
    im = Image.fromarray(pl.screenshot(return_img=True)).convert("RGB")

    def to_pixel(q):
        r = pl.renderer
        r.SetWorldPoint(*q, 1.0)
        r.WorldToDisplay()
        x, y, _ = r.GetDisplayPoint()
        return x * im.width / w, im.height - y * im.height / h
    marks = [(*to_pixel(on_film(*q) if len(q) == 2 else q), text, side) for text, q, side in view.get("marks", [])]
    draw_labels(im, view, marks)
    im.save(os.path.join(work, key + ".png"), dpi=(DPI, DPI))
    return f"{key}: {time.time() - t0:.0f}s"


def draw_labels(im, view, marks):
    dr, s = ImageDraw.Draw(im), view.get("fs", im.width / 2400)
    gap = int(10 * s)
    font = helvetica(int(30 * s))
    for side in "TB":
        row = sorted(m[:3] for m in marks if m[3] == side)
        for i, (x, y, text) in enumerate(row):
            slot = im.width * (i + .5) / len(row)
            box = dr.multiline_textbbox((0, 0), text, font=font, align="center", spacing=gap)
            tw, th = box[2] - box[0], box[3] - box[1]
            lx = min(max(slot * .45 + x * .55 if len(row) < 5 else slot, tw / 2 + 20), im.width - tw / 2 - 20)
            ty = view.get("top", 120) * s if side == "T" else im.height - view.get("bot", 40) * s - th
            dr.line([(lx, ty + th + 14 * s if side == "T" else ty - 10 * s), (x, y)], fill="#222222", width=max(2, int(2 * s)))
            dr.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill="#222222", outline="white", width=2)
            dr.multiline_text((lx, ty), text, font=font, fill=INK, anchor="ma", align="center", spacing=gap)
    if view.get("title"):
        dr.text((40 * s, 34 * s), view["title"], font=helvetica(int(44 * s)), fill=INK)


# -- The picture the film records ---------------------------------------------------------
def project(points):
    """Points on the film -> where the same ray meets the flat film plane, mm from its center."""
    k = (FILM_FACE_Y - PIN[1]) / (points[..., 1] - PIN[1])
    return (points[..., 0] - PIN[0]) * k, (points[..., 2] - PIN[2]) * k


def recorded(M, scene, width, over=3):
    """What the muslin records in this pose, laid flat and turned the right way up."""
    n = width * over
    x, z = np.meshgrid(np.linspace(HALF_W, -HALF_W, n), np.linspace(-HALF_H, HALF_H, round(n * FP_IMAGE_H / FP_IMAGE_W)))
    dx, dz = project(np.stack([x, np.full_like(x, FILM_FACE_DY), z], -1) @ M[:3, :3].T + M[:3, 3])
    sh, sw = scene.shape[:2]
    c, r = sw / 2 + dx / 2, sh / 2 + dz / 2
    assert c.min() >= 0 and c.max() < sw - 1 and r.min() >= 0 and r.max() < sh - 1, "the film sees past the painted scene"
    a, b = c.astype(int), r.astype(int)
    fx, fy = (c - a)[..., None], (r - b)[..., None]
    im = (scene[b, a] * (1 - fx) + scene[b, a + 1] * fx) * (1 - fy) + (scene[b + 1, a] * (1 - fx) + scene[b + 1, a + 1] * fx) * fy
    return Image.fromarray(im.round().astype("uint8")).resize((width, round(width * FP_IMAGE_H / FP_IMAGE_W)), Image.LANCZOS)


# -- A3 sheets -------------------------------------------------------------------------------
def title_block(d, sheet, title, sub):
    """The three-column block of tbs_title_block.py, drawn in pixels along the foot of the page."""
    x0, x1, y0, y1 = 60, A3_W - 60, 3278, 3458
    a, b = x0 + .298 * (x1 - x0), x0 + .7525 * (x1 - x0)
    rows = [y0 + (y1 - y0) * k for k in (.22, .52, .81)]
    d.rectangle([x0, y0, x1, y1], fill="white", outline="#1A1A1A", width=5)
    for x in (a, b):
        d.line([(x, y0), (x, y1)], fill="#1A1A1A", width=3)
    bold, plain, italic = 1, 0, 2
    for cx, lines in (
            ((x0 + a) / 2, (("THE BIG SHOEBOX PROJECT", 40, bold), (f"TBS-001  ·  v{current_version()}", 34, plain),
                            ("© 2026-2027 Alvin Richards — GNU AGPLv3", 34, italic))),
            ((a + b) / 2, ((title.upper(), 42, bold), (sub, 34, plain),
                           ("Released under GNU AGPLv3 · thebigshoebox.org/licensing", 34, plain))),
            ((b + x1) / 2, ((f"SHEET {sheet} OF {len(SHEETS)}", 40, bold), None, ("NOT TO SCALE", 34, plain)))):
        for y, line in zip(rows, lines):
            if line:
                text, size, face = line
                d.text((cx, y), text, font=ImageFont.truetype(MENLO, size, index=face),
                       fill="#1A1A1A" if face == bold else "#404040", anchor="mm")


def sheet_title(d, text):
    d.text((74, 63), text, font=helvetica(81), fill=INK)


def plain_picture(name, work):
    o = Image.open(os.path.join(work, SHEETS[name][1][0] + ".png")).convert("RGB")
    sheet_title(ImageDraw.Draw(o), PLAIN[name])
    return o


def a3_sheet(name, models, work):
    n, views, title, sub = SHEETS[name]
    o = Image.new("RGB", (A3_W, A3_H), "white")
    d = ImageDraw.Draw(o)
    if len(views) == 1:
        o.paste(Image.open(os.path.join(work, views[0] + ".png")), (0, 0))
        if "sheet_title" in VIEWS[views[0]]:
            sheet_title(d, VIEWS[views[0]]["sheet_title"])
    else:
        scene, film_plane = np.asarray(Image.open(os.path.join(work, "scene.png"))).astype(float), FilmPlane(models)
        sheet_title(d, f"{n}  Cut through the pinhole: the film swings and tilts to shape the picture")
        col = A3_W // len(views)
        for x, v in zip((0, col, 2 * col), views):
            M = film_plane.posed(*VIEWS[v]["pose"])[1]
            tilt, swing = (f"{a:.0f}°" for a in tilt_swing(M))
            head, how = {"swing": ("Swing", f"film swung {swing}"), "tilt": ("Tilt", f"film tilted {tilt}"),
                         "combo": ("Tilt and swing", f"film tilted {tilt} and swung {swing}")}[v]
            mid = x + col // 2
            if x:
                d.line([(x, 215), (x, 3215)], fill="#C8C8C8", width=4)
            d.text((mid, 205), head, font=helvetica(84), fill=PINK, anchor="ma")
            view = Image.open(os.path.join(work, v + ".png")).crop((4, 0, 1636, 1900))
            o.paste(view, (mid - view.width // 2, 330))
            d.text((mid, 2300), f"The picture it makes,\n{how}", font=helvetica(54), fill=INK, anchor="ma", align="center",
                   spacing=18)
            p = recorded(M, scene, 1540)
            left, top = mid - p.width // 2, 2460
            o.paste(p, (left, top))
            d.rectangle([left - 3, top - 3, left + p.width + 2, top + p.height + 2], outline="#777777", width=3)
    title_block(d, n, title, sub)
    return o


def systems_sheet(work):
    o = Image.new("RGB", (3000, 1980), "white")
    ImageDraw.Draw(o).text((40, 28), "4  The systems, one at a time", font=helvetica(55), fill=INK)
    for i, k in enumerate(DRAFTS["systems"]):
        o.paste(Image.open(os.path.join(work, k + ".png")), ((i % 2) * 1500, 100 + (i // 2) * 940))
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*", help=f"pictures to draw (default: all). {', '.join([*PICTURES, *DRAFTS])}")
    ap.add_argument("--models", default=MODELS_DIR, help="folder holding overview.bin and film-plane-mechanism.bin (default: docs/models3d)")
    ap.add_argument("--out", default=OUT_DIR, help="where the JPEGs go (default: docs/assets/proposal)")
    ap.add_argument("--a3", help="also write the A3 sheets here, as 300 dpi PNGs and one PDF")
    ap.add_argument("--jobs", type=int, default=4, help="views drawn at once (default 4; each needs about 1 GB)")
    args = ap.parse_args()
    known = {**PICTURES, **DRAFTS}
    if bad := [n for n in args.names if n not in known]:
        ap.error(f"unknown picture: {', '.join(bad)}")
    if importlib.util.find_spec("pyvista") is None:
        sys.exit("pyvista is not installed: pip install -r requirements.txt")
    names = args.names or list(PICTURES)
    views = list(dict.fromkeys(v for n in names for v in known[n]))
    sheets = []
    with tempfile.TemporaryDirectory() as work:
        paint_scene(os.path.join(work, "scene.png"))
        with multiprocessing.get_context("spawn").Pool(min(args.jobs, len(views)), maxtasksperchild=1) as pool:
            for done in [pool.apply_async(render, (v, args.models, work)) for v in views]:
                print(done.get(), flush=True)
        for n in names:
            if n in SHEETS:
                im, extra = a3_sheet(n, args.models, work), dict(dpi=(DPI, DPI))
                sheets.append((n, im))
                if n in PLAIN:
                    im = plain_picture(n, work)
            elif n in DRAFTS:
                im, extra = systems_sheet(work), {}
            else:
                im, extra = Image.open(os.path.join(work, n + ".png")).convert("RGB"), {}
                if n.startswith("build-"):
                    w, h = im.size
                    im = im.crop((int(.08 * w), int(.12 * h), int(.84 * w), int(.93 * h)))
            os.makedirs(args.out, exist_ok=True)
            im.save(os.path.join(args.out, f"proposal-{n}.jpg"), quality=92, **extra)
    if args.a3 and sheets:
        os.makedirs(args.a3, exist_ok=True)
        for n, im in sheets:
            im.save(os.path.join(args.a3, f"proposal-{n}.png"), dpi=(DPI, DPI))
        first, *rest = [im for _, im in sheets]
        first.save(os.path.join(args.a3, "proposal-images-A3.pdf"), save_all=True, append_images=rest, resolution=DPI, quality=95)
    print(f"{len(names)} pictures -> {args.out}")


if __name__ == "__main__":
    main()
