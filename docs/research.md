<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Working/internal tracker for the `research` branch — NOT published (not registered in publish.sh). -->
# Research — TBS-001

The tracker for work on the `research` branch (folder `tbs-research`). It holds that branch's open
questions, findings and follow-ups; `docs/TODO.md` stays the `tidy-up` branch's tracker. When a research
thread merges to `main`, move any follow-up actions into `docs/TODO.md` and delete them here.

---

## Open

- [ ] **build123d in place of SketchUp: decide whether to go past the PoC.** Findings below. If yes, the next piece is the
  Dynamic Components (the click-to-build steps and the moving panels), which the water model does not exercise.
- [ ] **Wall-hanger Detail A (IBC frame drawing) disagrees with the 3D model.** The bolt line is at X −4.6mm from the bar's
  front face, so a section there cuts the L-cleat's front plate (X −7.94 to 0) and misses the bar (X 0 to 25.4).
  `_detail_wall_hanger` draws the bar cut and the front plate dashed. Found by cutting the section from solids.

## Findings

### build123d PoC: the water model (2026-12-24)

Code: `src/models/poc_build123d/`, a throwaway spike. It is not registered in `dependencies.yml` and changes no generator.
[build123d](https://github.com/build123d/build123d) is an Apache-2.0 Python CAD library on the Open Cascade kernel.

**How it works.** Every model generator draws through the primitives in `tbs_draw.py`. `backend.py` wraps those so each call
also records a solid. The water generators run unmodified and still emit a byte-identical `water.rb`.

| Measured on build123d 0.15.0 | Result |
|---|---|
| Parts built | 4,387 of 4,387; all valid, positive-volume solids |
| Position and size against the SketchUp Ruby | 3,772 boxes within 0.01mm; 611 differ for known reasons in the `.rb` reader (hexagons boxed as circles, padded gussets and boots, 16-sided pipes); 4 dome screw heads have no box to compare |
| Build time | about 1 s |
| STEP export | 2 s, 80 MB; names, tree and volume survive a re-import, but 1 solid (`Arm Tube (25 OD Al)`) then fails validation |
| GLB export | 2 s, 35 MB, with names and tree |
| Browser viewer | one 4.6 MB offline HTML file: the 5 scenes, tags, labels, part picking, section cut; about 55 s to mesh |
| Exact interference, 6,013 box-overlapping pairs | 5 s; 837 are box-only false alarms |

**What it adds.** `hanger.py` builds one IBC wall hanger natively: hollow bar, drilled plates, the W5 fillet as a solid,
threaded M12 bolts placed by joints. Fit, weights and the 2D section all come off the same solids. The fit check reports
nothing as built and 10 overlaps when one bolt is moved 3mm.

**What counts against it.**

- **Exact interference is not useful on today's geometry.** 5,176 pairs truly overlap because the models draw bolts through
  undrilled plates, pipes as solid rods and contents inside tanks. Each part needs real holes and bores first.
- **`bd_warehouse` 0.4.0 (threads, fasteners) requires build123d below 0.14** and silently downgrades it to 0.13.0. That
  version got a sphere intersection 8% low (11,960mm³; 0.15.0 gives 13,055, a Monte Carlo check 13,040 ± 98).
- **Not tried:** the Dynamic Components in the light-trap, construction, film-plane, mini-TBS and pinhole-holder models; in-model
  editing by hand; the 11 report pages with Sketchfab embeds, which would need the viewer hosted on the site.
- The kernel deadlocked in forked worker processes; `clash.py` uses spawned ones.
- The install is about 590 MB, so it stays out of the shared `.venv`.

**Run it** (`$OUT` is any folder outside the repo):

```bash
uv venv --python 3.14 $OUT/v15 && uv pip install --python $OUT/v15/bin/python build123d==0.15.0 numpy matplotlib pyyaml
$OUT/v15/bin/python src/models/poc_build123d/water_b3d.py --out $OUT --check --step --glb
$OUT/v15/bin/python src/models/poc_build123d/clash.py --out $OUT
# hanger.py needs bd_warehouse, so it gets its own environment (build123d 0.13.0)
uv venv --python 3.14 $OUT/v13 && uv pip install --python $OUT/v13/bin/python bd_warehouse==0.4.0 numpy matplotlib pyyaml
$OUT/v13/bin/python src/models/poc_build123d/hanger.py --out $OUT
# viewer.py also needs a three.js bundle
(cd $OUT && npm i --ignore-scripts three esbuild && echo 'export * as THREE from "three"; export {OrbitControls} from "three/examples/jsm/controls/OrbitControls.js";' > in.js \
  && node_modules/.bin/esbuild in.js --bundle --minify --format=iife --global-name=T3 --outfile=three-bundle.js)
$OUT/v15/bin/python src/models/poc_build123d/viewer.py --out $OUT --bundle $OUT/three-bundle.js
```
