#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_film_plane_motion.py — does the film-plane corner mechanism actually TILT and SWING?

The static clash audit (check_interference.py) only tests the parked pose. The rigid film plane turns about
each corner's U-joint, so anything that does not rotate with the frame but sits inside the frame's sweep is
hit as soon as the plane moves (the 2026-10-21 corner rebuild put both cross-slide bars behind the frame and
nothing noticed). This reads the LIVE film-plane-mechanism (or overview) model and, for each installed corner,
steps the plane through tilt × swing about that corner's U-joint centre, testing every moving/static pair with
an oriented-box separating-axis test.

Each part near a corner is put in one group by its name:
  FRAME  — rotates with the plane: film frame angles, ACM, muslin, corner plate, output stub + U-joint output yoke, frame bolts
  JOINT  — rides the U-joint, no rotation: U-joint input yoke, input stub, spin bushing, collar, X-carriage hanger, X carriage
  ZCAR   — rides the joint in Z only: Z (tilt) carriage, X (purple) bar
  FIXED  — stays with the depth rail / walls: everything else (Z bar + spacer, skate, carriage plate, rail, saddles)

Two take-up cases:
  worst — the joint does not slide (nothing centres the plane), so the frame turns about a fixed point
  even  — the plane stays centred: each joint slides inboard by its share of the foreshortening

    python3 src/models/check_film_plane_motion.py            # worst + even, all four corners
    python3 src/models/check_film_plane_motion.py --json F   # read a saved model dump instead of SketchUp
Exit status 1 when any pose clashes.
"""
import argparse, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "generators"))
from tbs_constants import MAX_TILT_DEG, MAX_SWING_DEG, FP_W, FP_H, UJOINT_ANGLE

RUBY = r'''
require 'json'
m = Sketchup.active_model
out = []
demo_tags = ["Movement", "Shell", "Plane Tilt", "Plane Swing", "Plane Combo", "Corner Display", "Labels"]
walk = lambda { |ents, t|
  ents.each { |e|
    next unless e.is_a?(Sketchup::Group) || e.is_a?(Sketchup::ComponentInstance)
    next if e.respond_to?(:hidden?) && e.hidden?
    next if demo_tags.include?(e.layer.name)          # demo copies (whole-plane DCs may sit posed) — not the real corners
    tt = t * e.transformation
    sub = e.is_a?(Sketchup::Group) ? e.entities : e.definition.entities
    pts = []
    sub.grep(Sketchup::Face).each { |f| f.vertices.each { |v| p = tt * v.position; pts << [p.x.to_mm, p.y.to_mm, p.z.to_mm] } }
    unless pts.empty? || e.name.to_s.empty?
      xs = pts.map { |p| p[0] }; ys = pts.map { |p| p[1] }; zs = pts.map { |p| p[2] }
      out << {n: e.name.to_s, mn: [xs.min, ys.min, zs.min], mx: [xs.max, ys.max, zs.max]}
    end
    walk.call(sub, tt)
  }
}
walk.call(m.entities, Geom::Transformation.new)
({title: m.title.to_s, g: out}).to_json
'''

TAGS = ("TL", "TR", "BL", "BR")
DEMO = re.compile(r"Movement|whole plane|\(\d+,\d+\)|LABEL|Labels|Rod end boot", re.I)
FRAME_SHARED = re.compile(r"^(Film frame 2x2|Film-plane ACM|Film Plane Screen)")
FRAME_CORNER = re.compile(r"^(Corner plate|Output stub|Frame-corner bolt|U-joint output yoke|Rod end (ball|spacer|bolt|clevis))")
JOINT = re.compile(r"^(U-joint|Input stub|Spin bushing|Shaft collar|X-carriage hanger|Hanger bolt|X \(swing\) carriage|Rod end (body|shank|jam))")
ZCAR = re.compile(r"^(Z \(tilt\) carriage|Horizontal X|X-way stop)")
DESIGNED = [("Output stub", "U-joint"),        # the U-joint flexes about the output stub by design
            ("Corner plate", "U-joint"),       # its output yoke turns WITH the plate (1mm gap); only the input half stays put
            ("U-joint output yoke", "U-joint input yoke"),   # the two yokes flex about the joint centre
            ("Z (tilt) carriage", "Vertical Z"), ("Z (tilt) carriage", "Z-bar spacer"),   # the Z carriage rides its way
            ("Z (tilt) carriage", "Z-bar screw"),
            ("Horizontal X", "X-way stop"), ("Vertical Z", "Z-way stop"),   # the end-stop set screws thread through their own ways
            ("Rod end ball", "Rod end body"), ("Rod end bolt", "Rod end body"), ("Rod end ball race", "Rod end body"),   # the ball turns inside its housing (the ±32.5° cone is checked analytically)
            ("Rod end spacer", "Rod end body"), ("Rod end bolt", "X-carriage hanger"),
            ("Rod end clevis U", "Rod end body"), ("Rod end clevis U", "Rod end shank neck"),   # one U prism: its BOX encloses the rod end by design; legs vs housing/neck checked analytically (≥6.8mm at 28° swing, neck starts beyond the legs)
            ("Rod end ball", "Rod end shank")]   # a Ø28.6 sphere spinning on its own bolt axis; the neck starts 19.05 off-centre (4.75mm clear) — the box test can't see round   # flush flat-heads in the bar face it rides over (the box test ignores its open U)
REGION = 450                                   # mm around the U-joint centre that can meet this corner's frame


def tag_of(name):
    m = re.search(r" (TL|TR|BL|BR)( \d+| far| near)?$", name)
    return m.group(1) if m else None


def load(path=None):
    if path:
        return json.load(open(path))
    from sketchup_client import send_ruby
    return json.loads(send_ruby(RUBY))


def clip(b, c, r):
    lo = [max(b[0][i], c[i] - r) for i in range(3)]
    hi = [min(b[1][i], c[i] + r) for i in range(3)]
    return (lo, hi) if all(h > l for l, h in zip(lo, hi)) else None


def rot(tilt, swing):
    a, b = math.radians(tilt), math.radians(swing)
    rx = [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]
    rz = [[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]
    return [[sum(rz[i][k] * rx[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def obb(box, R=None, pivot=(0, 0, 0), shift=(0, 0, 0)):
    """(centre, axes, half-extents) of an AABB optionally rotated by R about `pivot`, then shifted."""
    lo, hi = box
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    h = [(hi[i] - lo[i]) / 2 for i in range(3)]
    if R is None:
        return [c[i] + shift[i] for i in range(3)], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], h
    d = [c[i] - pivot[i] for i in range(3)]
    c2 = [pivot[i] + sum(R[i][k] * d[k] for k in range(3)) + shift[i] for i in range(3)]
    axes = [[R[0][j], R[1][j], R[2][j]] for j in range(3)]
    return c2, axes, h


def penetration(A, B):
    """Smallest overlap along the 15 separating axes; <= 0 means the boxes are apart."""
    ca, ua, ea = A
    cb, ub, eb = B
    t = [cb[i] - ca[i] for i in range(3)]
    dot = lambda p, q: p[0] * q[0] + p[1] * q[1] + p[2] * q[2]
    cross = lambda p, q: [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
    best = float("inf")
    for L in ua + ub + [cross(a, b) for a in ua for b in ub]:
        n = math.sqrt(dot(L, L))
        if n < 1e-9:
            continue
        L = [x / n for x in L]
        ra = sum(ea[i] * abs(dot(ua[i], L)) for i in range(3))
        rb = sum(eb[i] * abs(dot(ub[i], L)) for i in range(3))
        best = min(best, ra + rb - abs(dot(t, L)))
        if best <= 0:
            return best
    return best


def designed(a, b):
    return any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p, q in DESIGNED)


def check_corner(parts, tag, mode, tol, poses):
    uj = [p for p in parts if (p["n"].startswith("U-joint") or p["n"].startswith("Rod end ball")) and tag_of(p["n"]) == tag and "boot" not in p["n"]]
    if not uj:
        return None
    C = [(min(p["mn"][i] for p in uj) + max(p["mx"][i] for p in uj)) / 2 for i in range(3)]
    cin = 1 if tag[1] == "L" else -1
    sz = 1 if tag[0] == "B" else -1
    groups = {"FRAME": [], "JOINT": [], "ZCAR": [], "FIXED": []}
    for p in parts:
        n, t = p["n"], tag_of(p["n"])
        if DEMO.search(n):
            continue
        box = clip((p["mn"], p["mx"]), C, REGION)
        if box is None:
            continue
        if FRAME_SHARED.match(n) or (t == tag and FRAME_CORNER.match(n)):
            groups["FRAME"].append((n, box))
        elif t == tag and JOINT.match(n):
            groups["JOINT"].append((n, box))
        elif t == tag and ZCAR.match(n):
            groups["ZCAR"].append((n, box))
        elif FRAME_CORNER.match(n) or JOINT.match(n) or ZCAR.match(n):
            continue                                   # another corner's moving parts
        else:
            groups["FIXED"].append((n, box))
    hits = {}
    for tilt, swing in poses:
        R = rot(tilt, swing)
        dx = dz = 0.0
        if mode == "even":
            dx = cin * (FP_W / 2) * (1 - math.cos(math.radians(swing)))
            dz = sz * (FP_H / 2) * (1 - math.cos(math.radians(tilt)))
        moved = {
            "FRAME": [(n, obb(bx, R, C, (dx, 0, dz))) for n, bx in groups["FRAME"]],
            "JOINT": [(n, obb(bx, shift=(dx, 0, dz))) for n, bx in groups["JOINT"]],
            "ZCAR": [(n, obb(bx, shift=(0, 0, dz))) for n, bx in groups["ZCAR"]],
            "FIXED": [(n, obb(bx)) for n, bx in groups["FIXED"]],
        }
        pairs = [("FRAME", "JOINT"), ("FRAME", "ZCAR"), ("FRAME", "FIXED"), ("JOINT", "FIXED"), ("ZCAR", "FIXED")]
        for ga, gb in pairs:
            for na, A in moved[ga]:
                for nb, B in moved[gb]:
                    if designed(na, nb):
                        continue
                    d = penetration(A, B)
                    if d > tol:
                        key = (na, nb)
                        if key not in hits or abs(tilt) + abs(swing) < abs(hits[key][0]) + abs(hits[key][1]):
                            hits[key] = (tilt, swing, d)
    return C, hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", help="read a saved model dump instead of the live SketchUp model")
    ap.add_argument("--dump", help="write the live model dump to this file")
    ap.add_argument("--tol", type=float, default=0.5, help="ignore overlaps shallower than this (mm)")
    ap.add_argument("--step", type=float, default=10, help="angle step (deg)")
    a = ap.parse_args()
    data = load(a.json)
    if a.dump:
        json.dump(data, open(a.dump, "w"))
    parts = data["g"]
    ang = lambda mx: sorted({round(mx * k / max(1, math.ceil(mx / a.step)), 1) for k in range(-math.ceil(mx / a.step), math.ceil(mx / a.step) + 1)})
    from film_plane_poses import on_rails
    poses = [(t, s) for t in ang(MAX_TILT_DEG) for s in ang(MAX_SWING_DEG)          # inside the published combined limit:
             if on_rails(abs(t), abs(s))                                             # every skate on its rail (rail depth)
             and math.cos(math.radians(t)) * math.cos(math.radians(s)) >= math.cos(math.radians(UJOINT_ANGLE)) - 1e-9]
    print(f"model={data['title']}  poses={len(poses)} (tilt ±{MAX_TILT_DEG}°, swing ±{MAX_SWING_DEG}°, inside the rail-depth combined limit)")
    bad = 0
    for mode in ("worst", "even"):
        for tag in TAGS:
            r = check_corner(parts, tag, mode, a.tol, poses)
            if r is None:
                print(f"  [{mode}] {tag}: no U-joint found")
                continue
            C, hits = r
            bad += len(hits)
            print(f"  [{mode}] {tag} (U-joint centre X{C[0]:.0f} Y{C[1]:.0f} Z{C[2]:.0f}): {len(hits)} clashing pairs")
            for (na, nb), (t, s, d) in sorted(hits.items(), key=lambda kv: abs(kv[1][0]) + abs(kv[1][1])):
                print(f"      tilt {t:+5.1f}° swing {s:+5.1f}°  {d:5.1f}mm  {na[:58]}  ×  {nb[:58]}")
    print("PASS" if bad == 0 else f"FAIL — {bad} clashing pairs")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
