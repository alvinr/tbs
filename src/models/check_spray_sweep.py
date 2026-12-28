#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""check_spray_sweep.py — spray-bar travel clearance sweep (offline, no SketchUp).

The spray bar rides the tray floor on 4 wheels and travels in Yd under the walkway arms and beams, so ANY change to the
tray floor, the gutter, the walkway soffit or the beam is limited by this clearance. This moves the spray-bar assembly
(the overview model's regenerated .rb) through its whole travel — wheels on the pan sheet (tray_sheet_z: slope, gutter,
seam laps; the gutter bridges at the wheel tracks) — and reports, for each case of the beam's pre-camber, the closest
approach to every other part (walkway, rims, film-plane parts, plumbing) and to the pan sheet.

Camber cases (net mid-span rise, parabolic between the carriage stations, from the bench spec):
  wet   — full manifold: SPRAY_BEAM_BENCH_RISE + TOL − (SAG_WET − SAG_DRY)   (the in-service case, whole travel)
  dry   — empty: SPRAY_BEAM_BENCH_RISE + TOL, checked where the empty beam parks (the near, pinhole end)
  dry@full — the empty beam run the whole travel (informative)

    python3 src/models/check_spray_sweep.py            # regenerates overview.rb first
    python3 src/models/check_spray_sweep.py --no-regen
    python3 src/models/check_spray_sweep.py --inject    # also fills the <!-- BEGIN sweep:KEY --> blocks in processing-tray §3.4
AABB-based per leaf group (the beam and other long parts are cut into 50mm X slices so each takes its own camber rise).
The feed arm + hose are excluded: their pose depends on where the operator stands.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "generators")]
import check_interference as ci  # noqa: E402
import tbs_constants as k  # noqa: E402

ARM = re.compile(r"Arm|Pole|Ball-Joint Stud|Hose|Clamp Collar|Adapter|Jam Nut|Zip", re.I)
CARRIAGE = re.compile(r"Wheel|Axle|Saddle|Wing|Cheek|Crush|Carriage", re.I)
XL, XR, YN, YF = k.PROC_TRAY_X_L, k.PROC_TRAY_X_R, k.PROC_TRAY_YD_NEAR, k.PROC_TRAY_YD_FAR
YG = YN + k.PROC_TRAY_GUTTER_W
T = k.PROC_TRAY_SHEET_T
SEAM_HEAD_H = 4.0          # M6 hex head height on top of the lap
STEP = 5
BX0, BX1 = k.SPRAY_BEAM_X_L, k.SPRAY_BEAM_X_R


def sheet_top(x, y):
    """Top of whatever the wheels / low parts meet at (x, y): the pan sheet, a seam lap + bolt head, or a gutter bridge."""
    if y < YN + 2:
        return 1e9
    for wx in (k.SPRAY_WHEEL_X_L, k.SPRAY_WHEEL_X_R):
        if abs(x - wx) <= k.PROC_TRAY_BRIDGE_W / 2 and y <= YN + 2 + k.PROC_TRAY_BRIDGE_L:
            return k.tray_floor_z(wx, YG) + T
    if any(a <= x <= b for a, b in k.PROC_TRAY_SEAMS_X):
        return k.tray_sheet_z(x, y, True) + T + k.PROC_TRAY_SEAM_BED + SEAM_HEAD_H
    return k.tray_sheet_z(x, y)


def _slices(items):
    out = []
    for it in items:
        L = it["mx"][0] - it["mn"][0]
        if L <= 400:
            out.append(it)
            continue
        n = int(L // 50) + 1
        for i in range(n):
            a, b = it["mn"][0] + L * i / n, it["mn"][0] + L * (i + 1) / n
            out.append(dict(it, n=f'{it["n"]} @X{(a + b) / 2:.0f}', mn=[a, it["mn"][1], it["mn"][2]], mx=[b, it["mx"][1], it["mx"][2]]))
    return out


def _fit(pts):
    n = len(pts)
    cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    a = sum(p[2] for p in pts) / n
    syy, sxx = sum((p[1] - cy) ** 2 for p in pts), sum((p[0] - cx) ** 2 for p in pts)
    b = sum((p[1] - cy) * (p[2] - a) for p in pts) / syy if syy else 0
    c = sum((p[0] - cx) * (p[2] - a) for p in pts) / sxx if sxx else 0
    return a, b, c, cx, cy


def _gap(a0, a1, b0, b1):
    return [max(b0[i] - a1[i], a0[i] - b1[i]) for i in range(3)]


class Sweep:
    def __init__(self, regen=True):
        g = ci._load_offline("overview", regen=regen)["g"]
        moving = [it for it in g if it["p"] == "Spray Bar" and not it["hidden"] and "Tray" not in it["n"]]
        self.mov = _slices([it for it in moving if not ARM.search(it["n"])])
        self.wheels = [it for it in self.mov if "Wheel" in it["n"] and "Axle" not in it["n"]]
        self.wc = [((w["mn"][0] + w["mx"][0]) / 2, (w["mn"][1] + w["mx"][1]) / 2, w["mn"][2]) for w in self.wheels]
        self.cl0 = sum(c[1] for c in self.wc) / len(self.wc)
        self.ref = _fit(self.wc)
        skip_p = {"Spray Bar", "Image Cone", "Container Floor", "Processing Tray"}
        self.statics = [it for it in g if not it["hidden"] and it["p"] not in skip_p and it["mn"][2] < 260
                        and it["mx"][0] > XL - 40 and it["mn"][0] < XR + 40 and it["mx"][1] > YN - 40 and it["mn"][1] < YF + 120
                        and not re.search(r"hose|label|Bath", it["n"], re.I)]
        self.statics += [it for it in g if it["p"] == "Processing Tray" and it["n"].startswith("Tray Rim")]
        self.rims = [it for it in self.statics if it["n"].startswith(("Tray Rim Near", "Tray Rim Far"))]
        if not self.rims:
            sys.exit("no near or far tray rim in the overview model: the travel has no stops")

    def pose(self, cl):
        dy = cl - self.cl0
        pts = []
        for (x, y, _z), w in zip(self.wc, self.wheels):
            yy, r = y + dy, (w["mx"][2] - w["mn"][2]) / 2
            zt = max(sheet_top(xx, yy + f * r * 0.7) for xx in (w["mn"][0], x, w["mx"][0]) for f in (-1, 0, 1))
            pts.append((x, yy, zt))
        a, b, c, cx, cy = _fit(pts)
        return dy, a - self.ref[0], b - self.ref[1], c - self.ref[2], cx, cy

    @staticmethod
    def _rise(it, camber):
        if not camber or CARRIAGE.search(it["n"]):
            return 0.0
        x0, x1 = max(it["mn"][0], BX0), min(it["mx"][0], BX1)
        if x1 < x0:
            return 0.0
        xm, h = (BX0 + BX1) / 2, (BX1 - BX0) / 2
        xs = min(max(xm, x0), x1)
        return camber * (1 - ((xs - xm) / h) ** 2)

    def moved(self, it, P, camber):
        dy, da, db, dc, cx, cy = P
        yc, xc = (it["mn"][1] + it["mx"][1]) / 2 + dy, (it["mn"][0] + it["mx"][0]) / 2
        dz = da + db * (yc - cy) + dc * (xc - cx) + self._rise(it, camber)
        return [it["mn"][0], it["mn"][1] + dy, it["mn"][2] + dz], [it["mx"][0], it["mx"][1] + dy, it["mx"][2] + dz]

    def travel(self):
        def hit(cl):
            P = self.pose(cl)
            for it in self.mov:
                m0, m1 = self.moved(it, P, 0)
                if any(all(v < 0 for v in _gap(m0, m1, s["mn"], s["mx"])) for s in self.rims):
                    return True
            return False
        lo = hi = int((YN + YF) / 2)
        while not hit(lo - 1):
            lo -= 1
        while not hit(hi + 1):
            hi += 1
        return lo, hi

    def run(self, cls, camber):
        best, floor = {}, (1e9, None, None)
        for cl in cls:
            P = self.pose(cl)
            boxes = [(it, *self.moved(it, P, camber)) for it in self.mov]
            for it, m0, m1 in boxes:
                if "Wheel" in it["n"] and "Axle" not in it["n"]:
                    continue
                xs, ys = (m0[0], (m0[0] + m1[0]) / 2, m1[0]), (m0[1], (m0[1] + m1[1]) / 2, m1[1])
                c = m0[2] - max(sheet_top(x, y) for x in xs for y in ys)
                if c < floor[0]:
                    floor = (c, cl, it["n"])
            for s in self.statics:
                for it, m0, m1 in boxes:
                    gx, gy, gz = _gap(m0, m1, s["mn"], s["mx"])
                    if gx < 0 and gy < 0:
                        c, ax = gz, "Z"
                    elif gx < 0 and gz < 0:
                        c, ax = gy, "Yd"
                    elif gy < 0 and gz < 0:
                        c, ax = gx, "X"
                    else:
                        continue
                    if s["n"] not in best or c < best[s["n"]][0]:
                        best[s["n"]] = (c, cl, it["n"], ax)
        return best, floor


def cases():
    tol, d_wet = k.SPRAY_BEAM_CAMBER_TOL, k.SPRAY_BEAM_SAG_WET - k.SPRAY_BEAM_SAG_DRY
    return {"wet": k.SPRAY_BEAM_BENCH_RISE + tol - d_wet, "dry": k.SPRAY_BEAM_BENCH_RISE + tol}


def results(regen=True):
    """Sweep every case; returns (travel, {case: (best, floor, camber)})."""
    sw = Sweep(regen=regen)
    lo, hi = sw.travel()
    full = list(range(lo, hi + 1, STEP)) + [hi]
    park = list(range(lo, lo + 101, STEP))
    cs = cases()
    out = {}
    for key, camber, cls in (("wet", cs["wet"], full), ("dry_park", cs["dry"], park), ("dry_full", cs["dry"], full)):
        best, floor = sw.run(cls, camber)
        out[key] = (best, floor, camber)
    return (lo, hi), out


def _min(best, skip_rims=False):
    items = [(v, s_) for s_, v in best.items() if not (skip_rims and s_.startswith("Tray Rim"))]
    v, s_ = min(items, key=lambda t: t[0][0])
    return v[0], s_, v[2]


def report_values(travel, res):
    lo, hi = travel
    vals = {"travel_mm": f"{hi - lo:,}", "travel_cl": f"Yd{lo}–{hi}"}
    for key in ("wet", "dry_park", "dry_full"):
        best, floor, camber = res[key]
        c, s_, m = _min(best, skip_rims=True)
        vals[f"{key}_rise_mm"] = f"{camber:+.1f}"
        vals[f"{key}_min_mm"] = f"{c:.1f}"
        vals[f"{key}_min_what"] = f"{m.split(' @X')[0].split(' 38×')[0].lower()} under the {s_.split(' arm')[0].lower()} arm" if " arm" in s_ else f"{m.split(' @X')[0].lower()} to {s_.lower()}"
        vals[f"{key}_floor_mm"] = f"{floor[0]:.1f}"
    vals["rim_mm"] = f"{min(v[0] for s_, v in res['wet'][0].items() if s_.startswith('Tray Rim')):.1f}"
    return vals


REPORT = os.path.join(HERE, "..", "..", "docs", "processing-tray-and-spray-bar.md")


def inject(vals, write=True):
    txt = open(REPORT, encoding="utf-8").read()
    pat = re.compile(r"(<!-- BEGIN sweep:(\w+) -->)(.*?)(<!-- END sweep:\2 -->)", re.S)
    stale = []

    def sub(m):
        new = vals.get(m.group(2))
        if new is None:
            stale.append((m.group(2), "UNKNOWN"))
            return m.group(0)
        if m.group(3) != new:
            stale.append((m.group(2), "STALE"))
        return m.group(1) + new + m.group(4)
    out = pat.sub(sub, txt)
    if write and out != txt:
        open(REPORT, "w", encoding="utf-8").write(out)
    return stale


def main():
    travel, res = results(regen="--no-regen" not in sys.argv)
    lo, hi = travel
    print(f"spray-bar travel: CL Yd{lo}–{hi} ({hi - lo}mm) — the carriages stop at the rims")
    names = {"wet": "wet (in service, whole travel)", "dry_park": "dry (empty, parked at the near end)",
             "dry_full": "dry, run the whole travel (informative)"}
    for key, (best, floor, camber) in res.items():
        print(f"\n== {names[key]}: mid-span rise {camber:+.1f}mm ==")
        for s_, (c, cl, m, ax) in sorted(best.items(), key=lambda kv: kv[1][0])[:8]:
            print(f"  {c:6.1f}mm {ax:2s} @CL Yd{cl:<5} {s_[:46]:46s} ← {m[:44]}")
        print(f"  floor: {floor[0]:.1f}mm @CL Yd{floor[1]} ← {floor[2]}")
    worst = min(min(v[0] for v in res[k][0].values()) for k in ("wet", "dry_park"))
    print(f"\nminimum clearance (wet + empty-parked cases): {worst:.1f}mm")
    if "--inject" in sys.argv or "--check-blocks" in sys.argv:
        st = inject(report_values(travel, res), write="--inject" in sys.argv)
        for k_, why in st:
            print(f"  sweep:{k_}: {why}")
        if "--check-blocks" in sys.argv and st:
            return 1
    return 0 if worst > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
