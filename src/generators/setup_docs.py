#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# © 2026 Alvin Richards
"""
setup_docs.py — One-time setup for the Giant Pinhole Camera MkDocs site.

Run once from the project root:
    python3 setup_docs.py

What it does:
  1. Checks / installs mkdocs and mkdocs-material
  2. Creates the published/ directory structure
  3. Copies .md files and images into published/
  4. Writes mkdocs.yml
  5. Writes a published/index.md landing page
  6. Prints next steps

After running, use scripts/publish.sh for subsequent refreshes.
"""

import subprocess
import sys
import shutil
from pathlib import Path

# ── Configuration ────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DOCS_DIR = PROJECT_ROOT / "published"
ASSETS_DIR = DOCS_DIR / "assets"

SITE_NAME = "The Big Shoebox — Research & Build"
SITE_DESCRIPTION = (
    "A rigorous, source-backed design and build guide for a pinhole camera built in a 20 ft × 8 ft shipping container."
)
# Public site URL (custom domain; the alvinr.github.io/tbs Pages URL redirects here).
SITE_URL = "https://thebigshoebox.org"

# Map source filename → (docs subdirectory, nav title)
# Order here controls the sidebar navigation order.
MD_FILES = [
    ("funding-proposal.md",              (".",           "Proposal")),
    ("project-cost-breakdown.md",        (".",           "Cost Breakdown")),
    ("cost-analysis-report.md",          (".",           "Cost Analysis")),
    ("tray-research.md",                 (".",           "Tray Material Research")),
    ("container-report.md",              (".",           "Container")),
    ("pinhole-optics-report.md",         (".",           "Optics Report")),
    ("lens-vs-pinhole-exposure.md",      (".",           "Lens vs Pinhole")),
    ("lens-options.md",                  (".",           "Lens Options")),
    ("container-transport-options.md",   (".",           "Transportation")),
    ("pinhole-report.md",                (".",           "Pinhole Report")),
    ("photosensitive-plane-options.md",  (".",           "Photosensitive Materials")),
    ("water-system-report.md",           (".",           "Processing System")),
    ("film-plane-mechanism-report.md",   (".",           "Film Plane Mechanism")),
    ("film-clamp-mechanism-report.md",   (".",           "Muslin Magnetic Mount")),
    ("pinhole-disc-holder-report.md",    (".",           "Pinhole Disc Holder")),
    ("chemistry-shopping-list.md",       (".",           "Chem Shopping List")),
    ("sensitizer-trials.md",             (".",           "Sensitizer Trials")),
    ("wash-water-classification.md",     (".",           "Wash-Water Classification")),
    ("chemistry-toxicology-report.md",   (".",           "Chemistry & Toxicology")),
    ("alternative-process.md",           (".",           "Alternative Process")),
    ("operating-manual.md",             (".",           "Operating Manual")),
    ("subject-composition-report.md",   (".",           "Subject Composition")),
    ("electrical-report.md",            (".",           "Electrical & Systems")),
    ("electrical-safety-report.md",     (".",           "Electrical Safety")),
    ("daily-consumption-report.md",          (".",           "Daily Consumption")),
    ("master-shopping-list.md",         (".",           "Master Shopping List")),
    ("licensing.md",                      (".",           "License")),
    ("light-trap-selection.md",           (".",           "Light Trap Selection")),
    ("engineering-diagrams.md",           (".",           "Engineering Diagrams")),
    ("distortion-renders.md",      (".",           "Film Plane Distortion")),
    ("equipment-layout-report.md",        (".",           "Equipment Layout")),
    ("component-dependency-map.md",       (".",           "Component Dependency Map")),
    ("component-dimension-audit.md",      (".",           "Component Dimension Audit")),
    ("weight-distribution-report.md",    (".",           "Weight Distribution")),
    ("chemistry-prep-shelves.md",         (".",           "Chemistry Prep Shelves")),
    ("fab-film-plane.md",                  (".",           "Film Plane — Fabrication")),
    ("fab-pinhole-disc-holder.md",         (".",           "Pinhole Disc Holder — Fabrication")),
    ("fab-hinged-panel.md",                (".",           "Hinged Panel — Fabrication")),
    ("fab-light-trap.md",                  (".",           "Light Trap — Fabrication")),
    ("fab-ibc-frame.md",                   (".",           "IBC Frame — Fabrication")),
    ("fab-walkway.md",                     (".",           "Walkway — Fabrication")),
    ("fab-tray-spray-bar.md",              (".",           "Tray & Spray Bar — Fabrication")),
    ("fab-plumbing.md",                    (".",           "Plumbing — Fabrication")),
    ("fab-electrical.md",                  (".",           "Electrical — Fabrication")),
    ("fab-ventilation.md",                 (".",           "Ventilation — Fabrication")),
    ("fab-prep-shelves.md",                (".",           "Prep Shelves — Fabrication")),
    ("plywood-cut-sheets.md",             (".",           "Plywood Cut Sheets")),
    ("processing-tray-and-spray-bar.md",  (".",           "Processing Tray & Spray Bar")),
    ("hinged-panel-report.md",            (".",           "Hinged Light-Trap Panel")),
    ("ibc-stacking-report.md",            (".",           "IBC Stacking System")),
    ("ventilation-report.md",             (".",           "Ventilation & Cooling")),
    ("walkway-report.md",                 (".",           "Walkway")),
    ("process-comparison.md",            (".",           "Process Comparison (alt processes)")),
    ("plumbing-report.md",              (".",           "Plumbing")),
    ("walkway-routing-sections.md",     (".",           "Walkway Pipe Routing")),
    ("all-diagrams.md",                   (".",           "All Diagrams")),
    ("construction-report.md",            (".",           "Construction Sequence")),
    ("build-checkpoints.md",              (".",           "Build Checkpoints")),
    ("mini-tbs/mini-tbs.md",          ("mini-tbs",    "Mini-TBS")),
    ("mini-tbs/mini-tbs-shopping-list.md",("mini-tbs",    "Mini-TBS Shopping List")),
]

# Root-only images (none — all images live in docs/assets/)
ROOT_IMAGE_FILES = [
]

# Static images (logo / favicon) — live in docs/assets/ alongside the generated diagrams.
ASSET_IMAGE_FILES = [
    "logo-final.png",
    "favicon.png",
]

# Generated diagram images (all live in docs/assets/)
DIAG_IMAGE_FILES = [
    "portrait-camera-schematic.png",
    "portrait-scale-comparison.png",
    "water-system-sheet1.png",
    "water-system-sheet2.png",
    "water-system-sheet3.png",
    "water-system-sheet4.png",
    "film-plane-e1.png",
    "film-plane-e3.png",
    "film-plane-e5.png",
    "film-plane-e7.png",
    "film-plane-e4.png",
    "film-plane-e9.png",
    "film-plane-muslin-magnet-layout.png",
    "film-plane-e2.png",
    "film-plane-e6.png",
    "film-plane-e10.png",
    "film-plane-e8.png",
    "film-plane-f1.png",
    "film-plane-f2.png",
    "film-plane-f3.png",
    "film-plane-f4.png",
    "film-plane-f5.png",
    "film-plane-f6.png",
    "film-plane-f7.png",
    "film-plane-f8.png",
    "film-plane-f9.png",
    "film-plane-f10.png",
    "film-plane-f11.png",
    "film-plane-f12.png",
    "film-joint-options.png",
    "film-joint-study-gimbal.png",
    "film-joint-study-ujoint.png",
    "film-plane-distortion-r0.png",
    "film-plane-distortion-r1.png",
    "film-plane-distortion-r2.png",
    "film-plane-distortion-r3.png",
    "film-plane-distortion-r4.png",
    "film-plane-distortion-r5.png",
    "film-plane-distortion-r6.png",
    "film-plane-distortion-summary.png",
    "pinhole-disc-holder-sheet1.png",
    "pinhole-disc-holder-sheet2.png",
    "pinhole-disc-holder-sheet3.png",
    "pinhole-disc-holder-sheet4.png",    "pinhole-disc-holder-sheet5.png",    "electrical-sheet1.png",
    "electrical-sheet2.png",
    "electrical-sheet3.png",
    "electrical-sheet4.png",
    "electrical-sheet5.png",
    "electrical-sheet6.png",
    "electrical-sheet7.png",
    "electrical-sheet8.png",
    "electrical-sheet9.png",
    "electrical-sheet10.png",
    "electrical-sheet11.png",
    "electrical-sheet12.png",
    "electrical-sheet13.png",
    "electrical-sheet14.png",
    "ventilation-sheet1.png",
    "ventilation-sheet2.png",
    "ventilation-sheet3.png",
    "ventilation-sheet4.png",
    "ventilation-sheet5.png",
    "ventilation-sheet6.png",
    "ventilation-sheet7.png",
    "lighttrap-sheet1.png",
    "lighttrap-sheet2.png",
    "lighttrap-sheet3.png",
    "lighttrap-sheet4.png",
    "lighttrap-sheet5.png",
    "lighttrap-sheet6.png",
    "lighttrap-sheet7.png",
    "lighttrap-sheet8.png",
    "lighttrap-sheet9.png",
    "lighttrap-sheet10.png",
    "lighttrap-sheet11.png",
    "lighttrap-sheet12.png",
    "lighttrap-sheet13.png",
    "lighttrap-sheet14.png",
    "hingepanel-sheet1.png",
    "hingepanel-sheet2.png",
    "hingepanel-sheet3.png",
    "hingepanel-sheet4.png",
    "hingepanel-sheet5.png",
    "hingepanel-sheet6.png",
    "hingepanel-sheet7.png",
    "hingepanel-sheet8.png",
    "hingepanel-sheet9.png",
    "hingepanel-sheet10.png",
    "hingepanel-sheet11.png",
    "hingepanel-sheet12.png",
    "hingepanel-sheet13.png",
    "hingepanel-sheet14.png",
    "hingepanel-sheet15.png",
    "hingepanel-sheet16.png",
    "hingepanel-sheet17.png",
    "hingepanel-sheet18.png",
    "hingepanel-sheet19.png",
    "hingepanel-sheet20.png",
    "hingepanel-sheet21.png",
    "hingepanel-sheet22.png",
    "hingepanel-sheet23.png",
    "container-floorplan.png",
    "assembly-overview.png",
    "assembly-overview-fp.png",
    "assembly-overview-plan.png",
    "assembly-fab-sheet1.png",
    "assembly-fab-sheet2.png",
    "line-of-sight.png",
    "image-coverage.png",
    "walkway-sheet1.png",
    "grp-cutplan.png",
    "walkway-sheet2.png",
    "walkway-sheet3.png",
    "walkway-sheet4.png",
    "walkway-sheet5.png",
    "walkway-sheet6.png",
    "walkway-sheet7.png",
    "walkway-sheet8.png",
    "walkway-sheet9.png",
    "walkway-sheet10.png",
    "walkway-sheet11.png",
    "walkway-sheet12.png",
    "ibc-stacking-sheet1.png",
    "ibc-stacking-sheet2.png",
    "ibc-stacking-sheet3.png",
    "ibc-stacking-sheet4.png",
    "ibc-stacking-sheet5.png",
    "ibc-stacking-sheet6.png",
    "ibc-stacking-sheet7.png",
    "floor-anchor-map.png",
    "ibc-frame-sheet1.png",
    "ibc-frame-sheet2.png",
    "ibc-frame-sheet3.png",
    "ibc-frame-sheet4.png",
    "ibc-frame-sheet5.png",
    "ibc-frame-sheet6.png",
    "ibc-frame-sheet7.png",
    "ibc-frame-sheet8.png",
    "ibc-frame-sheet9.png",
    "ibc-frame-load-case.png",
    "ibc-plate-schedule-sheet1.png",
    "ibc-plate-schedule-sheet2.png",
    "ibc-plate-schedule-sheet3.png",
    "mini-tbs-sheet1.png",
    "weight-analysis-sheet1.png",
    "weight-analysis-sheet2.png",
    "weight-analysis-sheet3.png",
    "weight-analysis-sheet4.png",
    "weight-analysis-sheet5.png",
    "shelf-sheet1.png",
    "shelf-sheet2.png",
    "shelf-sheet3.png",
    "shelf-sheet4.png",
    "shelf-sheet5.png",
    "plywood-cutsheets-sheet1.png",
    "plywood-cutsheets-sheet2.png",
    "plywood-cutsheets-sheet3.png",
    "pinhole-wall-elevation.png",
    "panel-layout.png",
    "support-detail-sheet1.png",
    "support-detail-sheet2.png",
    "support-detail-sheet3.png",
    "support-detail-sheet4.png",
    "support-detail-sheet5.png",
    "pinhole-panel.png",
    "panel-spine-view-a.png",
    "panel-spine-view-b.png",
    "walkway-sections-sheet1.png",
    "walkway-sections-sheet2.png",
    "walkway-sections-sheet3.png",
    "walkway-sections-sheet4.png",
    "walkway-sections-sheet5.png",
    "walkway-sections-sheet6.png",
    "tray-research-sheet1.png",
    "tray-research-sheet2.png",
    "tray-slope-sheet1.png",
    "tray-slope-sheet2.png",
    "tray-slope-sheet3.png",
    "tray-slope-sheet4.png",
    "spray-bar-sheet1.png",
    "spray-bar-sheet2.png",
    "spray-bar-sheet3.png",
    "spray-bar-sheet4.png",
    "spray-bar-sheet5.png",
    "spray-bar-sheet6.png",
    "spray-bar-sheet7.png",
    "spray-bar-sheet8.png",
    "spray-bar-sheet9.png",
    "spray-bar-sheet10.png",
    "spray-bar-sheet11.png",
    "spray-bar-sheet12.png",
    "spray-bar-sheet13.png",
    "spray-bar-sheet14.png",
]

MKDOCS_YML = """\
site_name: "{site_name}"
docs_dir: published
site_description: "{site_description}"
site_url: "{site_url}"

theme:
  name: material
  custom_dir: src/overrides
  favicon: assets/favicon.png
  logo: assets/favicon.png
  palette:
    - scheme: default
      primary: black
      accent: deep orange
      toggle:
        icon: material/brightness-7
        name: Switch to dark mode
    - scheme: slate
      primary: black
      accent: deep orange
      toggle:
        icon: material/brightness-4
        name: Switch to light mode
  font:
    text: IBM Plex Sans
    code: IBM Plex Mono
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.top
    - search.suggest
    - search.highlight
    - content.code.copy
    - toc.integrate

markdown_extensions:
  - tables
  - toc:
      permalink: true
  - admonition
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.arithmatex:
      generic: true
      inline_syntax: [round]
      block_syntax: [square, begin]
  - attr_list
  - md_in_html
  - pymdownx.tasklist:
      custom_checkbox: true

extra_javascript:
  - https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js
  - https://cdn.jsdelivr.net/npm/tablesort@5.3.0/dist/tablesort.min.js
  - javascripts/tablesort.js?v=6

nav:
  - Home: index.md
  - Proposal: funding-proposal.md
  - "Costing": project-cost-breakdown.md
  - Construction:
    - "Overview": engineering-diagrams.md
    - "Equipment Layout": equipment-layout-report.md
    - Water System:
      - "Processing System": water-system-report.md
      - "Plumbing": plumbing-report.md
      - "Walkway Pipe Routing": walkway-routing-sections.md
      - "IBC Stacking System": ibc-stacking-report.md
      - "Processing Tray & Spray Bar": processing-tray-and-spray-bar.md
    - Electrical Systems:
      - "Electrical": electrical-report.md
      - "Electrical Safety": electrical-safety-report.md
      - "Ventilation & Cooling": ventilation-report.md
    - Film Plane & Pinhole:
      - "Pinhole Report": pinhole-report.md
      - "Film Plane Mechanism": film-plane-mechanism-report.md
      - "Muslin Magnetic Mount": film-clamp-mechanism-report.md
      - "Pinhole Disc Holder": pinhole-disc-holder-report.md
    - Misc:
      - "Walkway": walkway-report.md
      - "Hinged Light-Trap Panel": hinged-panel-report.md
      - "Chemistry Prep Shelves": chemistry-prep-shelves.md
    - Construction:
      - "Construction Sequence": construction-report.md
      - "Build Checkpoints": build-checkpoints.md
    - Fabrication Drawings:
      - "Film Plane": fab-film-plane.md
      - "Pinhole Disc Holder": fab-pinhole-disc-holder.md
      - "Hinged Panel": fab-hinged-panel.md
      - "Light Trap": fab-light-trap.md
      - "IBC Frame": fab-ibc-frame.md
      - "Walkway": fab-walkway.md
      - "Tray & Spray Bar": fab-tray-spray-bar.md
      - "Plumbing": fab-plumbing.md
      - "Electrical": fab-electrical.md
      - "Ventilation": fab-ventilation.md
      - "Prep Shelves": fab-prep-shelves.md
      - "Plywood Cut Sheets": plywood-cut-sheets.md
  - Shopping:
    - "Master Shopping List": master-shopping-list.md
    - "Chem Shopping List": chemistry-shopping-list.md
  - "Transportation":
    - "Options": container-transport-options.md
    - "Weight Distribution": weight-distribution-report.md
  - "Operating Manual":
    - "Operating Manual": operating-manual.md
    - "Subject Composition": subject-composition-report.md
  - Research:
    - "Daily Consumption": daily-consumption-report.md
    - "Container Basics": container-report.md
    - "Optics Report": pinhole-optics-report.md
    - "Lens vs Pinhole": lens-vs-pinhole-exposure.md
    - "Lens Options": lens-options.md
    - "Photosensitive Materials": photosensitive-plane-options.md
    - "Sensitizer Trials": sensitizer-trials.md
    - "Wash-Water Classification": wash-water-classification.md
    - "Chemistry & Toxicology": chemistry-toxicology-report.md
    - "Alternative Process": alternative-process.md
    - "Film Plane Distortion": distortion-renders.md
    - "Light Trap Selection": light-trap-selection.md
    - "Cost Analysis": cost-analysis-report.md
    - "Process Comparison (alt processes)": process-comparison.md
  - "Educational Program":
    - "TBS-002 Design": mini-tbs/mini-tbs.md
    - "TBS-002 Shopping List": mini-tbs/mini-tbs-shopping-list.md
    - "Printable Instructions": assets/tbs-002-brochure.pdf
  - Appendix:
    - License: licensing.md
    - "All Diagrams": all-diagrams.md
    - Dependencies: component-dependency-map.md
    - Dimension Audit: component-dimension-audit.md

# Derive the released version from RELEASE.md at build time (single source — no stored copy)
hooks:
  - src/generators/mkdocs_version_hook.py

extra:
  social:
    - icon: fontawesome/brands/github
      link: https://github.com/alvinr/tbs

copyright: "© 2026-2027 Alvin Richards — Released under <a href=\\"../licensing/\\">GNU AGPLv3</a>"
"""

INDEX_MD = """\
# The Big Shoebox — Project Summary

<div style="text-align:center;">
  <img src="assets/logo-final.png" alt="The Big Shoebox Project" style="width:40%">
</div>

---

## What Is It

A fully operational pinhole camera built inside a standard 20-foot ISO shipping container. It makes photographs — real, large-format photographs — on contact-scale cyanotype prints measuring nearly 20 feet wide by 8 feet tall. It is transportable, deployable in remote locations, and self-sufficient for water and processing. It is not an installation that resembles a camera. It is a camera.

---

## The Scale

| Parameter | Value |
|-----------|-------|
| Image plane | 5893 × 2388mm (~19'4" × 7'10") |
| Image area | ~101 sq ft |
| Focal length | 2,238mm (pinhole to the film, racked fully back) |
| Optimal pinhole | Ø2.15mm (Lord Rayleigh formula, λ = 550 nm) |
| f-number | f/1041 |
| Baseline exposure | ~43 min (ISO 6 paper, full sun, Schwarzschild-corrected) |
| Process | Cyanotype — water-based, non-toxic, no silver |
| Per-print cost | ~$57 |
| 50-print run | ~$2,842 |

---

## The Technology

Two independent movement systems work in series, stacking their effects non-linearly:

**Front board — tilt and swing (±5°)**
The pinhole itself pivots on a spherical plain bearing, steering the image cone across the film plane. Every 5° of tilt shifts the projected image 207mm. Used for compositional placement — not correction, not distortion, but deliberate image steering.

**Film plane — 4-corner independent actuation (±42° tilt, ±20° swing)**
Four corners of the image plane move independently via handwheels, enabling view-camera-style geometric control at pinhole focal lengths. Scheimpflug-equivalent movements, compound twisted-plane projections, convergence manipulation — the full vocabulary of large-format photography, applied to a pinhole.

**Combined:** the two systems interact non-linearly. Their compound optical projections produce images that no other camera type can make.

Every specification traces to a peer-reviewed source or manufacturer datasheet. The optics are not approximated.

**Off-grid capable:** a self-contained three-circuit water system supports 8–10 full-size prints between resupply runs, with 40% water recycling. 12V DC operation. Deployable without a municipal connection.

---

## The Process

Cyanotype on cotton muslin. The sensitizer (ferric ammonium oxalate + potassium ferricyanide) is coated onto the fabric, exposed in the camera, and developed in plain cold water. No silver, no hazardous chemistry, no darkroom registration required.

The container travels by commercial hire truck. No CDL required for the operator. No oversize permits required for an empty 20ft standard container on Interstate highways.

---

## Documents

| Document | Description |
|----------|-------------|
| [Proposal](funding-proposal.md) | Structured pitch outline for arts foundations, MFA boards, residency programs |
| [Pinhole Optics Report](pinhole-optics-report.md) | Lord Rayleigh formula, f-numbers, exposure calculations |
| [Subject Composition](subject-composition-report.md) | Where to place a subject: depth of field, magnification, framing and minimum distance |
| [Lens vs Pinhole](lens-vs-pinhole-exposure.md) | Why the exposure difference is ~5,500× — full derivation |
| [Lens Options](lens-options.md) | Coverage problem, thin lens equations, DoF, distortion, recommendations |
| [Lens vs Pinhole](lens-vs-pinhole-exposure.md) | Why the exposure difference is ~5,500× — full derivation |
| [Photosensitive Materials](photosensitive-plane-options.md) | All process options, ISO equivalents, spectral response, per-image costs |
| [Processing System](water-system-report.md) | Off-grid three-circuit water system design and Bill of Materials |
| [Film Plane Mechanism](film-plane-mechanism-report.md) | 4-corner independent actuation — design, drawings, shopping list |
| [Muslin Magnetic Mount](film-clamp-mechanism-report.md) | Magnetic muslin mount — 78 threaded encased magnets at 150mm on a receptive strip, all four edges, parts list |
| [Pinhole Disc Holder (Front Board)](pinhole-disc-holder-report.md) | Quick-change pinhole disc holder — retaining ring, thumb screws, interchangeable discs/lens, drawings |
| [Pinhole Report](pinhole-report.md) | Pinhole wall interface — the wall aperture and the adapter the front board bolts to |
| [Container Selection & Construction](container-report.md) | Container options, US transport compliance, interior conversion, light-sealing |
| [Cost Breakdown](project-cost-breakdown.md) | Full itemized build cost — three scenarios, all sources cited |
| [Cost Analysis](cost-analysis-report.md) | Where the cost sits by system, capital vs consumable, and the ranked savings levers |
| [Tray Material Research](tray-research.md) | Why the processing tray stays 304 SS — welded-PP and liner options evaluated, cost + construction, and the 2B-finish trim |
| [Chem Shopping List](chemistry-shopping-list.md) | 50-print quantities with supplier URLs and confirmed prices |
| [Sensitizer Trials](sensitizer-trials.md) | OPEN cyanotype coating-solution trials — coverage, concentration, coats, wash water; impacts the chemistry order/print count |
| [Wash-Water Classification](wash-water-classification.md) | Regulatory basis for disposing of the wash water — non-hazardous, confirmed once |
| [Chemistry & Toxicology](chemistry-toxicology-report.md) | Every process compound: how it transforms from coating to waste, its toxicology and exposure limits, and the controls each task needs |
| [Alternative Process](alternative-process.md) | The added-contrast (ammonium dichromate) variant the design leaves out: its hazards and every change needed to run it |
| [Transportation](container-transport-options.md) | Commercial hire vs. self-haul analysis |
| [Operating Manual](operating-manual.md) | Single-operator step-by-step workflow — coating, exposure, development, cleanup |
| [Electrical & Systems](electrical-report.md) | Power architecture, lighting, wiring diagrams |
| [Electrical Safety](electrical-safety-report.md) | 12V DC hazard assessment — fire/arc/corrosion risks, existing controls, and the protective measures added |
| [Daily Consumption](daily-consumption-report.md) | One day of printing: power by month (solar/battery balance) and the clean-water and waste limits that bound a deployment |
| [Ventilation & Cooling](ventilation-report.md) | Fan system, evaporative cooler, light-safe baffle ducts, shade canopy, and operating modes |
| [Master Shopping List](master-shopping-list.md) | All components consolidated by build area — electrical, water, chemistry, light trap, cooling |
| [License](licensing.md) | GNU AGPLv3 — © 2026-2027 Alvin Richards |
| [Light Trap Selection](light-trap-selection.md) | Revolving light trap requirements and the commercial-vs-custom comparison |
| [Engineering Diagrams](engineering-diagrams.md) | All TBS-001 construction drawings — assembly overview, fabrication, subsystems |
| [Film Plane Distortion](distortion-renders.md) | How tilt and swing change the image: projection geometry and ray-traced renders |
| [Equipment Layout](equipment-layout-report.md) | Shadow-free end-zone layout — optical clearance proof, IBC Y-stacking, new rail positions |
| [Component Dependency Map](component-dependency-map.md) | System component registry, diagram index, and change propagation guide |
| [Component Dimension Audit](component-dimension-audit.md) | Purchased-part dimensional reconciliation — real product sizes vs as-drawn, with datasheet links |
| [Weight Distribution](weight-distribution-report.md) | Container weight analysis — dry, camera ready, materials exhausted — CG positions and ISO compliance |
| [Chemistry Prep Shelves](chemistry-prep-shelves.md) | A fold-down shelf on the pinhole wall for cyanotype chemistry mixing and materials staging |
| [Film Plane — Fabrication Drawings](fab-film-plane.md) | Rails, skates, cross-slides, carriages, frame weldment, saddles and corner clevis |
| [Pinhole Disc Holder — Fabrication Drawings](fab-pinhole-disc-holder.md) | Waterjet plates, retaining ring, carrier, gasket, wall adapter and lens board |
| [Hinged Panel — Fabrication Drawings](fab-hinged-panel.md) | Steel frame, HDPE skins, door frame, pivot post, plywood band and corner apron |
| [Light Trap — Fabrication Drawings](fab-light-trap.md) | Housing, drum shell, bearings, support cage and small parts |
| [IBC Frame — Fabrication Drawings](fab-ibc-frame.md) | Joints, walkway arm, weld map, cut list and plate schedule |
| [Walkway — Fabrication Drawings](fab-walkway.md) | Grate cut plans, bracket, foot, floor and exterior plates, beams and posts |
| [Tray & Spray Bar — Fabrication Drawings](fab-tray-spray-bar.md) | Tray pan, spray beam and manifold, carriages and spray arm |
| [Plumbing — Fabrication Drawings](fab-plumbing.md) | Pump-run support boards |
| [Electrical — Fabrication Drawings](fab-electrical.md) | External power panel, main panel boards, small plates and light hoods |
| [Ventilation — Fabrication Drawings](fab-ventilation.md) | Louver frame, baffle box, adapter plates and fan ducts |
| [Prep Shelves — Fabrication Drawings](fab-prep-shelves.md) | Shelf board, wall plates and hinge |
| [Plywood Cut Sheets](plywood-cut-sheets.md) | Single plywood schedule + nesting layout for every subsystem — one buyer/fabricator cut sheet, grouped by grade and thickness |
| [Processing Tray & Spray Bar](processing-tray-and-spray-bar.md) | 304 SS processing tray and telescoping spray bar gantry — construction, operation, and parts list |
| [Hinged Light-Trap Panel](hinged-panel-report.md) | Stepped cargo-door panel with revolving drum light trap, ~56° transport swing about the pivot, and light seal design |
| [IBC Stacking System](ibc-stacking-report.md) | 2×2 IBC stack with welded stacking frame, external bulkhead ports, and internal pipe routing |
| [Perimeter Walkway](walkway-report.md) | 4-section walkway system — wall-cantilevered, right-end cantilever rectangle, and lift-out designs with zero tray contact |
| [Process Comparison (alt processes)](process-comparison.md) | Cost comparison of the alternative photographic processes considered and rejected (gum bichromate, Van Dyke Brown, salt, Ilford RC, Liquid Light) vs the chosen cyanotype — the procurement is in the [Chemistry Shopping List](chemistry-shopping-list.md). |
| [Plumbing](plumbing-report.md) | Two plumbing panels &mdash; the Corridor Plumbing Panel (pumps, accumulator, diverters, valves in the IBC corridor) and the Pinhole Wall Plumbing Panel (wet-end 3-stage filter loop), with pipe routing and the interactive 3D water model |
| [Walkway Pipe Routing](walkway-routing-sections.md) | Five cross-sections scanning pinhole wall &rarr; corridor, showing the pipe-routing envelope under and around the right walkway and the clearance/interference points they surface |
| [All Diagrams](all-diagrams.md) | Complete visual gallery of every TBS-001 engineering diagram on a single page |
| [Construction Sequence](construction-report.md) | The build order of record — the phased install sequence for TBS-001 (5 phases, IBC set-out through the photo system), each step gated and validated by a phased 3D construction model |
| [Build Checkpoints](build-checkpoints.md) | What to measure and when: before buying the container, after delivery, as parts arrive, and after each construction phase, with what changes if a size differs |

"""

# ── Helpers ──────────────────────────────────────────────────────────────────

def run(cmd, check=True):
    print(f"  $ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"  ERROR: {result.stderr.strip()}")
        sys.exit(1)
    return result


def pip_install(package):
    run([sys.executable, "-m", "pip", "install", "--quiet", "--upgrade", package])


def check_package(package):
    result = subprocess.run(
        [sys.executable, "-m", "pip", "show", package],
        capture_output=True, text=True
    )
    return result.returncode == 0


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Giant Pinhole Camera — MkDocs Setup")
    print("=" * 60)

    # 1. Install dependencies
    print("\n[1/5] Checking Python dependencies...")
    for pkg in ("mkdocs", "mkdocs-material"):
        if check_package(pkg):
            print(f"  {pkg} already installed — OK")
        else:
            print(f"  Installing {pkg}...")
            pip_install(pkg)
            print(f"  {pkg} installed.")

    # 2. Create directory structure
    print("\n[2/5] Creating published/ directory structure...")
    DOCS_DIR.mkdir(exist_ok=True)
    ASSETS_DIR.mkdir(exist_ok=True)
    print(f"  {DOCS_DIR}")
    print(f"  {ASSETS_DIR}")

    # 3. Copy markdown files
    print("\n[3/5] Copying markdown files...")
    for src_name, (subdir, _title) in MD_FILES:
        src = PROJECT_ROOT / "docs" / src_name
        if subdir == ".":
            dst = DOCS_DIR / src_name
        else:
            target_dir = DOCS_DIR / subdir
            target_dir.mkdir(parents=True, exist_ok=True)
            dst = target_dir / src_name
        if src.exists():
            shutil.copy2(src, dst)
            print(f"  {src_name} → published/{dst.relative_to(DOCS_DIR)}")
        else:
            print(f"  WARNING: {src_name} not found — skipping")

    # 4. Copy image assets
    print("\n[4/5] Copying image assets...")
    for img_name in ASSET_IMAGE_FILES + DIAG_IMAGE_FILES:
        src = PROJECT_ROOT / "docs" / "assets" / img_name
        if src.exists():
            shutil.copy2(src, ASSETS_DIR / img_name)
            print(f"  docs/assets/{img_name} → published/assets/{img_name}")
        else:
            print(f"  WARNING: docs/assets/{img_name} not found — skipping")

    # 5. Write mkdocs.yml
    print("\n[5/5] Writing mkdocs.yml and published/index.md...")

    # The nav is authored literally in the MKDOCS_YML template (nested + hand-curated
    # — sections, sub-sections, and the non-md "Printable Instructions" PDF link),
    # which a flat MD_FILES list cannot express. MD_FILES still drives the doc-copy
    # step above; when the nav changes, edit the template's nav block directly.
    yml_content = MKDOCS_YML.format(
        site_name=SITE_NAME,
        site_description=SITE_DESCRIPTION,
        site_url=SITE_URL,
    )
    (PROJECT_ROOT / "mkdocs.yml").write_text(yml_content)
    print("  mkdocs.yml written")

    (DOCS_DIR / "index.md").write_text(INDEX_MD)
    print("  published/index.md written")

    # Done
    print("\n" + "=" * 60)
    print("  Setup complete.")
    print("=" * 60)
    print("""
Next steps:

  Preview locally (hot-reload):
    mkdocs serve
    → open http://127.0.0.1:8000

  Build static site:
    mkdocs build
    → output goes to site/

  Deploy to GitHub Pages (requires git remote set up):
    mkdocs gh-deploy
    → pushes to gh-pages branch; live at your SITE_URL

  Refresh after editing .md files:
    bash scripts/publish.sh

  Edit SITE_URL in this script once your GitHub repo is created.
""")


if __name__ == "__main__":
    main()
